# Page: Headroom Overview

# Headroom Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [.release-please-manifest.json](.release-please-manifest.json)
- [.releasemetadata](.releasemetadata)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/app/layout.tsx](docs/app/layout.tsx)
- [docs/content/docs/hermes.mdx](docs/content/docs/hermes.mdx)
- [docs/content/docs/meta.json](docs/content/docs/meta.json)
- [docs/content/docs/opencode-deepseek.mdx](docs/content/docs/opencode-deepseek.mdx)
- [docs/content/docs/proxy.mdx](docs/content/docs/proxy.mdx)
- [docs/content/docs/teams.mdx](docs/content/docs/teams.mdx)
- [docs/lib/layout.shared.ts](docs/lib/layout.shared.ts)
- [headroom/__init__.py](headroom/__init__.py)
- [headroom/cli/proxy.py](headroom/cli/proxy.py)
- [headroom/proxy/handlers/anthropic.py](headroom/proxy/handlers/anthropic.py)
- [headroom/proxy/handlers/gemini.py](headroom/proxy/handlers/gemini.py)
- [headroom/proxy/handlers/openai.py](headroom/proxy/handlers/openai.py)
- [headroom/proxy/handlers/streaming.py](headroom/proxy/handlers/streaming.py)
- [headroom/proxy/helpers.py](headroom/proxy/helpers.py)
- [headroom/proxy/models.py](headroom/proxy/models.py)
- [headroom/proxy/server.py](headroom/proxy/server.py)
- [llms.txt](llms.txt)
- [plugins/headroom-agent-hooks/.claude-plugin/plugin.json](plugins/headroom-agent-hooks/.claude-plugin/plugin.json)
- [plugins/headroom-agent-hooks/.github/plugin/plugin.json](plugins/headroom-agent-hooks/.github/plugin/plugin.json)
- [plugins/openclaw/package.json](plugins/openclaw/package.json)
- [plugins/opencode/package.json](plugins/opencode/package.json)
- [pyproject.toml](pyproject.toml)
- [sdk/typescript/package.json](sdk/typescript/package.json)
- [server.json](server.json)
- [tests/test_anthropic_pre_upstream_backpressure.py](tests/test_anthropic_pre_upstream_backpressure.py)
- [tests/test_cli_proxy_env.py](tests/test_cli_proxy_env.py)
- [tests/test_dashboard_teams_perk.py](tests/test_dashboard_teams_perk.py)
- [tests/test_gemini_ccr_continuation_usage.py](tests/test_gemini_ccr_continuation_usage.py)
- [tests/test_proxy/test_gemini_savings_profile.py](tests/test_proxy/test_gemini_savings_profile.py)
- [uv.lock](uv.lock)

</details>



Headroom is a high-performance context optimization layer designed to sit between AI agents/applications and LLM providers. Its primary purpose is to reduce token consumption—and therefore operational costs and latency—by 50–90% without sacrificing the accuracy of the model's responses [pyproject.toml:6-8]().

Headroom achieves these savings through a multi-stage compression pipeline that targets the "Live Zone" of a conversation (tool outputs, logs, RAG results, and files) while preserving the "Frozen Prefix" to maximize provider-side KV cache hits [CHANGELOG.md:19]().

### Key Capabilities

*   **Multi-Algorithmic Compression**: Uses specialized compressors like `SmartCrusher` (JSON), `CodeCompressor` (AST-aware), and `Kompress` (ML-based prose compression) [pyproject.toml:47-81](), [pyproject.toml:106-112]().
*   **Reversible Architecture (CCR)**: Implements "Compress-Cache-Retrieve," where compressed content is stored locally and can be re-inflated by the LLM using a retrieval tool (`headroom_retrieve`) if details are missing [CHANGELOG.md:19]().
*   **Byte-Faithful Proxying**: Intercepts traffic via a FastAPI server (`HeadroomProxy`) in `headroom/proxy/server.py` or a high-performance Rust core, providing transparent optimization for any language or framework [headroom/proxy/server.py:1-22]().
*   **Agent Integration**: Native "wrapping" for popular coding agents including Claude Code, GitHub Copilot CLI, Cursor, Aider, and OpenClaw [README.md:53-55]().
*   **Output Shaping**: Reduces costs on the model's response side by trimming preambles and redundant code restatements via the `RTK` (Rust Token Killer) and `OutputShaper` tools [CHANGELOG.md:11-12]().

---

### System Architecture

The following diagram illustrates how Headroom bridges the gap between high-level agent requests and the low-level optimization logic defined in the codebase, connecting Natural Language Space concepts to specific code entities.

#### Diagram: Request Flow & Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space / Agent"
        A["Agent (Claude/Codex)"] -- "HTTP Request" --> B["HeadroomProxy (headroom/proxy/server.py)"]
    end

    subgraph "Proxy Subsystem"
        B -- "Request" --> C["classify_auth_mode (headroom/proxy/auth_mode.py)"]
        C -- "AuthMode" --> D["classify_client (headroom/proxy/auth_mode.py)"]
        D -- "ClientType" --> E["classify_project (headroom/proxy/project_context.py)"]
        E -- "ProjectContext" --> F["TransformPipeline.apply() (headroom/pipeline.py)"]
    end

    subgraph "Code Entity Space / Compressors"
        F -- "Messages" --> G["ContentRouter"]
        G -- "JSON" --> H["SmartCrusher (headroom-core)"]
        G -- "Code" --> I["CodeCompressor (headroom/transforms/code_compressor.py)"]
        G -- "Prose" --> J["Kompress (headroom/transforms/kompress.py)"]
    end

    subgraph "Storage and Retrieval"
        H & I & J -- "Compressed Content" --> K["CCRToolInjector"]
        K -- "CCR Markers" --> L["CompressionStore (headroom/cache/compression_store.py)"]
    end

    L -- "Optimized Body" --> M["Forward to Provider (httpx)"]
```
**Sources:** [headroom/proxy/server.py:1-22](), [headroom/proxy/handlers/openai.py:103-107](), [headroom/proxy/project_context.py:90]().

---

### Major Subsystems and Child Pages

Headroom's architecture is organized into several key child pages and subsystems:

1. **[Getting Started](#1.1)** — Installation paths (`pip`, `npm`, `Docker`), quick-start examples for proxy mode, Python SDK (`HeadroomClient`), and coding-agent wrapping (`headroom wrap`) [README.md:92-110]().
2. **[Core Concepts and Terminology](#1.2)** — Foundational vocabulary definitions including Live Zone, Frozen Prefix, CCR, SmartCrusher, Kompress, CacheAligner, AuthMode, TOIN, and byte-faithful forwarding [CHANGELOG.md:19](), [README.md:61-87]().
3. **Proxy Server** — Architecture of the `HeadroomProxy` FastAPI server, startup lifecycle, provider routing (`register_provider_routes`), authentication, and observability dashboards [headroom/proxy/server.py:1-120](), [CHANGELOG.md:12]().
4. **Compression Pipeline** — Multi-stage transformation pipeline (`TransformPipeline`), ContentRouter, SmartCrusher, Specialized Compressors, CacheAligner, and CCR [README.md:61-87]().
5. **CLI and Agent Integration** — Overview of `headroom wrap`, `headroom init`, RTK output shaping, and `headroom learn` session analysis [CHANGELOG.md:11-15](), [README.md:53-57]().
6. **Memory System** — Hierarchical persistent memory (`HierarchicalMemory`), vector backends, memory proxy integration, and traffic learning [CHANGELOG.md:17-18](), [headroom/__init__.py:175-181]().
7. **SDK and Integrations** — Python and TypeScript SDKs (`HeadroomClient`, `compress`), framework integrations (LangChain, Agno, LiteLLM), and OpenClaw plugin [README.md:50-56](), [headroom/__init__.py:18-35]().
8. **Infrastructure and CI/CD** — Build pipelines, CI workflows, release management, maturin wheel builds, and benchmarks [pyproject.toml:1-3]().
9. **Realignment Architecture Plan** — 9-phase migration plan to a pure Rust implementation and live-zone-only compression [README.md:1-22]().
10. **Glossary** — Complete definitions of all codebase-specific terms and domain concepts with code pointers [README.md:1-22]().

---

### Capability to Code Entity Mapping

The following diagram maps functional system capabilities directly to their implementing classes and modules within the codebase.

#### Diagram: Capability to Code Entity Mapping
```mermaid
graph LR
    subgraph "System Capabilities"
        TS["Token Savings"]
        REL["Reliability"]
        OBS["Observability"]
        AGI["Agent Integration"]
        MEM["Memory & Learning"]
    end

    subgraph "Code Entity Space"
        TS --- SC["SmartCrusher (headroom-core)"]
        TS --- CA["CacheAligner (headroom/config/base.py)"]
        TS --- KOM["Kompress (headroom/proxy/server.py)"]
        TS --- CC["CodeCompressor (pyproject.toml)"]
        
        REL --- CCRH["CCRResponseHandler (headroom/proxy/handlers/openai.py)"]
        REL --- RO["RequestOutcome (headroom/proxy/models.py)"]
        REL --- BFP["byte-faithful forwarding (headroom/proxy/helpers.py)"]
        
        OBS --- PM["PrometheusMetrics (headroom/proxy/prometheus_metrics.py)"]
        OBS --- RL["RequestLogger (headroom/proxy/models.py)"]
        OBS --- DB["Dashboard (headroom/dashboard/__init__.py)"]
        
        AGI --- HW["headroom wrap (headroom/cli/proxy.py)"]
        AGI --- HI["headroom init (pyproject.toml)"]
        AGI --- RTK["RTK Output Shaper (headroom/proxy/output_shaper.py)"]

        MEM --- HM["HierarchicalMemory (headroom/__init__.py)"]
        MEM --- HL["headroom learn (CHANGELOG.md)"]
    end
```
**Sources:** [pyproject.toml:6-8](), [headroom/proxy/server.py:180-185](), [headroom/proxy/models.py:60-125](), [headroom/__init__.py:175-181]().

---

### Further Reading

*   **[Getting Started](#1.1)**: Installation via `pip`, `npm`, or `uv`, and running your first optimized session [README.md:92-110]().
*   **[Core Concepts and Terminology](#1.2)**: Deep dive into the "Live Zone," "Frozen Prefix," and the mechanics of CCR [CHANGELOG.md:19](), [README.md:61-87]().
*   **Proxy Server**: Detailed breakdown of the FastAPI server and the Rust-based high-performance core [headroom/proxy/server.py:1-120]().
*   **Compression Pipeline**: Technical specifics of `SmartCrusher`, `Kompress`, and AST-aware code compression [README.md:61-87]().

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker-compose.native.yml](docker/docker-compose.native.yml)
- [docs/content/docs/configuration.mdx](docs/content/docs/configuration.mdx)
- [docs/content/docs/docker-install.mdx](docs/content/docs/docker-install.mdx)
- [docs/content/docs/filesystem-contract.mdx](docs/content/docs/filesystem-contract.mdx)
- [docs/content/docs/installation.mdx](docs/content/docs/installation.mdx)
- [e2e/docker-native-install.sh](e2e/docker-native-install.sh)
- [headroom/cli/evals.py](headroom/cli/evals.py)
- [headroom/integrations/__init__.py](headroom/integrations/__init__.py)
- [headroom/integrations/langchain/__init__.py](headroom/integrations/langchain/__init__.py)
- [headroom/integrations/langchain/agents.py](headroom/integrations/langchain/agents.py)
- [headroom/integrations/langchain/chat_model.py](headroom/integrations/langchain/chat_model.py)
- [headroom/integrations/langchain/langgraph.py](headroom/integrations/langchain/langgraph.py)
- [headroom/integrations/langchain/langsmith.py](headroom/integrations/langchain/langsmith.py)
- [headroom/integrations/langchain/memory.py](headroom/integrations/langchain/memory.py)
- [headroom/integrations/langchain/retriever.py](headroom/integrations/langchain/retriever.py)
- [headroom/integrations/langchain/streaming.py](headroom/integrations/langchain/streaming.py)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [tests/test_install/test_native_installers.py](tests/test_install/test_native_installers.py)
- [tests/test_integrations/langchain/test_chat_model.py](tests/test_integrations/langchain/test_chat_model.py)
- [wiki/cli.md](wiki/cli.md)
- [wiki/configuration.md](wiki/configuration.md)
- [wiki/docker-install.md](wiki/docker-install.md)
- [wiki/metrics.md](wiki/metrics.md)
- [wiki/proxy.md](wiki/proxy.md)

</details>



## Purpose and Scope

This document provides the installation, configuration, and quick-start reference for Headroom across all supported runtimes [docs/content/docs/installation.mdx:1-4](). It details installation paths (`uv tool`, `pip`, `npm`, and Docker) [docs/content/docs/installation.mdx:8-15](), first-run commands, environment variables [docs/content/docs/configuration.mdx:13-19](), quick-start guides for proxy mode [wiki/proxy.md:7-22](), the Python SDK [docs/content/docs/configuration.mdx:58-83](), and coding-agent wrapping [wiki/cli.md:44-50]().

---

## Installation Paths

Headroom is distributed across multiple packaging ecosystems. Choose the path that matches your target runtime:

### 1. Python & CLI (`uv tool` / `pip`)
Headroom requires **Python 3.10+** and is published on PyPI as `headroom-ai` [docs/content/docs/installation.mdx:18](). The distribution name is `headroom-ai`, while the console script and package import remain `headroom` [docs/content/docs/installation.mdx:27-29]().

For a host-level isolated CLI installation on macOS Apple Silicon or Linux, use `uv tool` [docs/content/docs/installation.mdx:42-44]():

```bash
uv tool install --python 3.13 "headroom-ai[all]"
headroom --version
```

For basic Python SDK usage without heavy extras:
```bash
pip install headroom-ai
```

Extras can be combined depending on your required integrations and compression backends [docs/content/docs/installation.mdx:90-133]():
* `[proxy]` — FastAPI server, HTTP API, MCP runtime, and ONNX Kompress backend [docs/content/docs/installation.mdx:98]()
* `[code]` — AST-aware `CodeCompressor` via tree-sitter [docs/content/docs/installation.mdx:101]()
* `[ml]` — PyTorch/Hugging Face Kompress backend [docs/content/docs/installation.mdx:100]()
* `[memory]` — Persistent memory backends (`sqlite-vec`, sentence-transformers) [docs/content/docs/installation.mdx:102]()
* `[langchain]` — LangChain `HeadroomChatModel` and retriever wrappers [docs/content/docs/installation.mdx:112]()

### 2. Node.js / TypeScript (`npm`)
For TypeScript applications, the `headroom-ai` npm package provides SDK bindings that communicate with a running Headroom proxy [docs/content/docs/installation.mdx:177-178](). It requires Node.js 18+ [docs/content/docs/installation.mdx:177]().

```bash
npm install headroom-ai
```

### 3. Docker (`ghcr.io`)
Headroom provides multi-arch Docker images containing both the Python execution environment and the native `headroom-proxy` Rust binary [wiki/proxy.md:3-5]() [scripts/install.sh:5-6]():

```bash
docker pull ghcr.io/headroomlabs-ai/headroom:latest
docker run -p 127.0.0.1:8787:8787 ghcr.io/headroomlabs-ai/headroom:latest headroom proxy --host 0.0.0.0 --port 8787
```

Title: Natural Language Space to Code Entity Space - Installation & PyO3 Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLS1["Python pip install headroom-ai[all]"]
        NLS2["Rust Extension Module"]
    end

    subgraph "CodeEntitySpace"
        CES1["headroom-ai package metadata"] --> CES2["headroom._core PyO3 Extension"]
        CES2 --> CES3["headroom-proxy Axum Server"]
        CES3 --> CES4["TransformPipeline.apply()"]
    end

    NLS1 --> CES1
    NLS2 --> CES2
```
**Sources:** [docs/content/docs/installation.mdx:18-38](), [docs/content/docs/installation.mdx:80-94](), [scripts/install.sh:5-6]()

---

## Quick Start: Proxy Mode

Proxy mode intercepts standard LLM API requests and applies token optimization and prefix caching transparently [wiki/proxy.md:3-5]().

### 1. Start the Proxy
Run the proxy via the CLI [wiki/proxy.md:11]():
```bash
headroom proxy --port 8787
```

### 2. Configure Client Base URLs
Point your LLM clients to the local proxy:
```bash
# Claude Code / Anthropic
ANTHROPIC_BASE_URL=http://localhost:8787 claude

# OpenAI-compatible clients
OPENAI_BASE_URL=http://localhost:8787/v1 python -c "..."
```

Title: Proxy Request Lifecycle
```mermaid
graph TD
    subgraph "ClientSpace"
        A["SDK / Agent Client"] -- "POST /v1/chat/completions" --> B["HeadroomProxy (FastAPI/Axum)"]
    end

    subgraph "HeadroomProxy"
        B --> C{"classify_client()"}
        C -- "Authorized" --> D["TransformPipeline.apply()"]
        D --> E["SmartCrusher (JSON Arrays)"]
        D --> F["CacheAligner (Prefix Stabilization)"]
        E & F --> G["Forward HTTP Request"]
    end

    subgraph "LLMProviderSpace"
        G --> H["OpenAI / Anthropic Provider API"]
        H -- "Stream / Response" --> I["CCR Response Handler"]
    end

    I -- "Byte-faithful Passthrough" --> A
```
**Sources:** [wiki/proxy.md:7-35](), [docs/content/docs/configuration.mdx:127-141]()

---

## Quick Start: Python SDK

To integrate Headroom directly into Python applications without a sidecar proxy process, use `HeadroomClient` [docs/content/docs/configuration.mdx:58-83]().

```python
from headroom import HeadroomClient, OpenAIProvider
from openai import OpenAI

client = HeadroomClient(
    original_client=OpenAI(),
    provider=OpenAIProvider(),
    default_mode="optimize",
    enable_cache_optimizer=True,
    model_context_limits={
        "gpt-4o": 128000,
    },
)

response = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Analyze trace logs..."}]
)
```

Title: Python SDK Data Flow
```mermaid
graph TD
    A["ApplicationCode"] --> B["HeadroomClient.chat.completions.create()"]
    B --> C{"headroom_mode / default_mode"}
    C -- "optimize" --> D["TransformPipeline.apply()"]
    C -- "audit / simulate" --> E["SimulationResult / Passthrough"]
    D --> F["OpenAIProvider / BaseClient"]
    F -- "Upstream Response" --> G["HeadroomClient get_stats()"]
    G --> H["OptimizationMetrics Storage"]
```
**Sources:** [docs/content/docs/configuration.mdx:58-83](), [headroom/integrations/langchain/chat_model.py:105-156]()

---

## Quick Start: Coding-Agent Wrapping

Headroom provides CLI wrappers to launch coding agents with pre-configured proxy routing and persistent state management [wiki/cli.md:44-50]().

### Ephemeral Wrapping (`headroom wrap`)
```bash
# Wrap Claude Code
headroom wrap claude

# Wrap Aider with project attribution
headroom wrap aider --project web-app
```

Title: Natural Language Space to Code Entity Space - Agent Wrapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["headroom wrap claude"]
        NL2["Persistent Agent Config (.claude.json)"]
    end

    subgraph "CodeEntitySpace"
        NL1 --> CE1["headroom.cli.main.wrap()"]
        CE1 --> CE2["ProxyManager lifecycle"]
        CE1 --> CE3["ConfigInjector mutation"]
        CE3 --> NL2
        CE2 --> CE4["HeadroomProxy background listener"]
        CE4 --> CE5["RTK (Rust Token Killer) hooks"]
    end
```
**Sources:** [wiki/cli.md:44-50](), [scripts/install.sh:53-142](), [scripts/install.ps1:101-175]()

---

## Environment Variables Reference

| Variable | Purpose | Default | Source |
| :--- | :--- | :--- | :--- |
| `HEADROOM_HOST` | Proxy bind host address | `127.0.0.1` | [wiki/proxy.md:69]() |
| `HEADROOM_PORT` | Proxy bind network port | `8787` | [wiki/proxy.md:70]() |
| `HEADROOM_MODE` | Proxy optimization run mode (`token` or `cache`) | `cache` | [wiki/proxy.md:71]() |
| `HEADROOM_ROLLOUT_CHANNEL` | Feature rollout channel (`stable`, `beta`, `canary`, `dev`) | `stable` | [docs/content/docs/configuration.mdx:15]() |
| `HEADROOM_TELEMETRY` | Enable local usage telemetry | `false` | [wiki/proxy.md:39]() |
| `HEADROOM_STATELESS` | Disable filesystem state persistence | `false` | [wiki/proxy.md:68]() |
| `HEADROOM_UPSTREAM_ALLOWED_HOSTS` | Allowed hosts for `x-headroom-base-url` forwarding secrets | unset | [docs/content/docs/configuration.mdx:161]() |

**Sources:** [docs/content/docs/configuration.mdx:13-19](), [docs/content/docs/proxy.mdx:67-82](), [wiki/proxy.md:37-40]()

---

# Page: Core Concepts and Terminology

# Core Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/headroom-core/benches/auth_mode.rs](crates/headroom-core/benches/auth_mode.rs)
- [crates/headroom-core/src/auth_mode.rs](crates/headroom-core/src/auth_mode.rs)
- [crates/headroom-core/tests/auth_mode.rs](crates/headroom-core/tests/auth_mode.rs)
- [headroom/client.py](headroom/client.py)
- [headroom/compress.py](headroom/compress.py)
- [headroom/config.py](headroom/config.py)
- [headroom/proxy/auth_mode.py](headroom/proxy/auth_mode.py)
- [headroom/telemetry/backends/__init__.py](headroom/telemetry/backends/__init__.py)
- [headroom/telemetry/backends/base.py](headroom/telemetry/backends/base.py)
- [headroom/telemetry/backends/filesystem.py](headroom/telemetry/backends/filesystem.py)
- [headroom/telemetry/models.py](headroom/telemetry/models.py)
- [headroom/telemetry/toin.py](headroom/telemetry/toin.py)
- [headroom/transforms/content_detector.py](headroom/transforms/content_detector.py)
- [headroom/transforms/content_router.py](headroom/transforms/content_router.py)
- [headroom/transforms/pipeline.py](headroom/transforms/pipeline.py)
- [tests/test_auth_mode.py](tests/test_auth_mode.py)
- [tests/test_cache/test_client_integration.py](tests/test_cache/test_client_integration.py)
- [tests/test_compress_api.py](tests/test_compress_api.py)
- [tests/test_compression_safety_rails.py](tests/test_compression_safety_rails.py)
- [tests/test_content_router_exclude_tools.py](tests/test_content_router_exclude_tools.py)
- [tests/test_gemini_nonjson_status.py](tests/test_gemini_nonjson_status.py)
- [tests/test_gemini_prefix_freeze.py](tests/test_gemini_prefix_freeze.py)
- [tests/test_mid_turn_steering.py](tests/test_mid_turn_steering.py)
- [tests/test_proxy_ccr.py](tests/test_proxy_ccr.py)
- [tests/test_toin_retention.py](tests/test_toin_retention.py)
- [tests/test_transforms/test_content_router.py](tests/test_transforms/test_content_router.py)
- [tests/test_transforms_content_detection.py](tests/test_transforms_content_detection.py)
- [tests/test_transforms_content_router.py](tests/test_transforms_content_router.py)

</details>



## Purpose and Scope
This page defines the foundational vocabulary and technical concepts used throughout the Headroom codebase. Headroom operates as a context optimization layer, sitting between LLM clients (or coding agents) and model providers to reduce token consumption while maintaining execution accuracy and provider-side KV cache hit rates.

---

## Request Segmentation: Live Zone and Frozen Prefix

Headroom conceptualizes LLM conversation transcripts into two distinct segments to maximize provider-side KV (Key-Value) cache reuse:

*   **Frozen Prefix**: The initial immutable portion of a conversation transcript (system instructions, initial tool definitions, early history) that remains static across turn iterations. Headroom enforces byte-faithful preservation here.
*   **Live Zone**: The volatile tail of a conversation (recent user prompts, active tool outputs, intermediary reasoning) where dynamic compression and token pruning occur.

The `partition_messages` function in the Rust core module splits incoming transcripts into these segments before passing the Live Zone through the transform pipeline [crates/headroom-core/src/transforms/live_zone.rs:55-60]().

```mermaid
graph TD
    InboundRequest["InboundRequest (/v1/chat/completions)"] --> PartitionFn["partition_messages()"]
    PartitionFn --> FrozenPrefix["Frozen Prefix (Static Segment)"]
    PartitionFn --> LiveZone["Live Zone (Volatile Tail)"]
    FrozenPrefix --> Assembler["ByteFaithfulAssembler"]
    LiveZone --> PipelineApply["TransformPipeline::apply()"]
    PipelineApply --> Assembler
    Assembler --> OutboundRequest["Outbound Request to Provider API"]
```
*Figure 1: Bridging natural language request segmentation to Rust core partitioning functions (`partition_messages`).*

Sources: `crates/headroom-core/src/transforms/live_zone.rs:55-60` [], `headroom/config.py:27-55` []

---

## CCR: Compress-Cache-Retrieve

**CCR** is a reversible compression architecture allowing Headroom to strip massive data blocks from the prompt while retaining full recoverability via retrieval markers.

1.  **Compress**: Large payloads (JSON arrays, build logs, code blocks) are transformed or offloaded.
2.  **Cache**: The original byte sequence is persisted in a `CompressionStore` backend (SQLite, InMemory, or Redis) indexed by content hash.
3.  **Retrieve**: A structured retrieval marker (e.g., `<<ccr:HASH,KIND,SIZE>>` or `Retrieve more: hash=...`) is injected into the prompt [headroom/transforms/content_router.py:133-154](). If the model needs the raw bytes, it invokes the `headroom_retrieve` tool.

The `ContentRouter` guards against recursive compression loops by scanning for existing markers via `_is_already_compressed` [headroom/transforms/content_router.py:141-154]().

Sources: `headroom/transforms/content_router.py:126-154` [], `crates/headroom-core/Cargo.toml:114-121` []

---

## SmartCrusher

**SmartCrusher** is a specialized compression engine targeting JSON arrays, which typically account for the highest volume of token waste in agentic loops (e.g., file listings, tool-output collections, database rows).

*   **Implementation**: Offloaded to high-performance Rust bindings via `headroom._core.SmartCrusher`.
*   **Anchors**: Preserves structural boundaries (front, back, middle slots) via `AnchorConfig` to maintain positional context [headroom/config.py:165-171]().
*   **Relevance Scoring**: Evaluates item significance against the active prompt context using BM25, embeddings, or a hybrid tier defined in `RelevanceScorerConfig` [headroom/config.py:107-148]().

### SmartCrusher Entity Mapping

| Conceptual Subsystem | Code Entity | File Path |
| :--- | :--- | :--- |
| Configuration Schema | `SmartCrusherConfig` | `headroom/config.py:142-161` [] |
| Anchor Allocation | `AnchorConfig` | `headroom/config.py:165-171` [] |
| Relevance Scorer | `RelevanceScorerConfig` | `headroom/config.py:107-148` [] |
| Rust Core Module | `crates::headroom_core::transforms::smart_crusher` | `crates/headroom-core/src/transforms/mod.rs:34` [] |

Sources: `headroom/config.py:107-180` [], `crates/headroom-core/src/transforms/mod.rs:34-34` []

---

## ContentRouter and Specialized Compressors

The `ContentRouter` functions as the routing controller for multi-format text and tool outputs [headroom/transforms/content_router.py:3-5](). It delegates detection to `_detect_content` (backed by Magika and pattern heuristics) to categorize payloads into distinct `ContentType` enums [tests/test_transforms_content_router.py:126-161]().

*   **Kompress**: ML-based prose compression utilizing ModernBERT models (`KompressCompressor`) [headroom/transforms/content_router.py:12-13]().
*   **CodeCompressor**: AST-aware code transformation preserving function/class signatures while eliding redundant bodies [headroom/transforms/content_router.py:8-8]().
*   **LogCompressor**: Collapses repetitive compiler, build, and test output traces [headroom/transforms/content_router.py:11-11]().
*   **SearchCompressor**: Optimizes grep and ripgrep text blocks (`file:line:content`) [headroom/transforms/content_router.py:10-10]().

```mermaid
graph LR
    InputContent["ContentRouter.compress()"] --> DetectFn["_detect_content()"]
    DetectFn -- "json_array" --> SmartCrusherEngine["SmartCrusher"]
    DetectFn -- "source_code" --> CodeCompressorEngine["CodeAwareCompressor"]
    DetectFn -- "build/log" --> LogCompressorEngine["LogCompressor"]
    DetectFn -- "search" --> SearchCompressorEngine["SearchCompressor"]
    DetectFn -- "plain_text" --> KompressEngine["KompressCompressor"]
    
    subgraph "Rust Native Layer"
    DetectFn -.-> RustDetect["headroom._core.detect_content_type()"]
    RustDetect --> MagikaEngine["magika_detect()"]
    end
```
*Figure 2: Mapping abstract content routing decisions to concrete Python classes and Rust FFI bindings (`_detect_content`, `detect_content_type`).*

Sources: `headroom/transforms/content_router.py:1-33` [], `headroom/transforms/content_router.py:12-13` [], `tests/test_transforms_content_router.py:126-161` [], `crates/headroom-core/src/transforms/mod.rs:43-46` []

---

## Key Technical Terms

| Term | Definition & Code Pointer |
| :--- | :--- |
| **Byte-Faithful Forwarding** | The invariant ensuring the proxy never mutates a single byte of the Frozen Prefix, preventing KV cache invalidation on provider endpoints. |
| **CacheAligner** | A transform that normalizes system prompt headers and pushes volatile metadata (dates, UUIDs, trace tokens) past a separator. Configured via `CacheAlignerConfig` [headroom/config.py:32-104](). |
| **AuthMode** | Classification of client credentials (PAYG, OAuth, Subscription) driving proxy compression policies and header rules. Evaluated via `classify_auth_mode` [headroom/proxy/auth_mode.py:89-122](). |
| **TOIN (Tool Output Intelligence Network)** | An observation framework recording compression metrics offline into aggregation schema without request-time mutation [headroom/telemetry/toin.py:1-12](). |
| **RTK (Rust Token Killer)** | A binary wrapper rewriting shell command outputs before ingestion by coding agent loops. |
| **Output Shaper** | A response interceptor steering LLM verbosity and reducing output token counts by stripping redundant explanations. |
| **DriftState** | A session-scoped structural-hash LRU tracking prompt divergence across conversation turns [crates/headroom-proxy/src/proxy.rs:63-68](). |

Sources: `headroom/config.py:32-104` [], `headroom/proxy/auth_mode.py:89-122` [], `headroom/telemetry/toin.py:1-12` [], `crates/headroom-proxy/src/proxy.rs:63-68` []

---

# Page: Proxy Server

# Proxy Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/content/docs/proxy.mdx](docs/content/docs/proxy.mdx)
- [headroom/cli/proxy.py](headroom/cli/proxy.py)
- [headroom/proxy/debug_introspection.py](headroom/proxy/debug_introspection.py)
- [headroom/proxy/handlers/anthropic.py](headroom/proxy/handlers/anthropic.py)
- [headroom/proxy/handlers/gemini.py](headroom/proxy/handlers/gemini.py)
- [headroom/proxy/handlers/openai.py](headroom/proxy/handlers/openai.py)
- [headroom/proxy/handlers/streaming.py](headroom/proxy/handlers/streaming.py)
- [headroom/proxy/helpers.py](headroom/proxy/helpers.py)
- [headroom/proxy/loopback_guard.py](headroom/proxy/loopback_guard.py)
- [headroom/proxy/models.py](headroom/proxy/models.py)
- [headroom/proxy/server.py](headroom/proxy/server.py)
- [headroom/proxy/stage_timer.py](headroom/proxy/stage_timer.py)
- [headroom/proxy/warmup.py](headroom/proxy/warmup.py)
- [headroom/proxy/ws_session_registry.py](headroom/proxy/ws_session_registry.py)
- [scripts/repro_codex_replay.py](scripts/repro_codex_replay.py)
- [tests/test_anthropic_pre_upstream_backpressure.py](tests/test_anthropic_pre_upstream_backpressure.py)
- [tests/test_backend_nonstreaming_cache_metrics.py](tests/test_backend_nonstreaming_cache_metrics.py)
- [tests/test_backend_streaming_cache_metrics.py](tests/test_backend_streaming_cache_metrics.py)
- [tests/test_cli_proxy_env.py](tests/test_cli_proxy_env.py)
- [tests/test_gemini_ccr_continuation_usage.py](tests/test_gemini_ccr_continuation_usage.py)
- [tests/test_perf_per_port_logs.py](tests/test_perf_per_port_logs.py)
- [tests/test_proxy/test_gemini_savings_profile.py](tests/test_proxy/test_gemini_savings_profile.py)
- [tests/test_proxy_debug_endpoints.py](tests/test_proxy_debug_endpoints.py)
- [tests/test_proxy_eager_preload_bind.py](tests/test_proxy_eager_preload_bind.py)
- [tests/test_proxy_health.py](tests/test_proxy_health.py)
- [tests/test_scripts/test_repro_codex_replay_smoke.py](tests/test_scripts/test_repro_codex_replay_smoke.py)

</details>



The `HeadroomProxy` is a high-performance LLM interceptor built on FastAPI and Uvicorn. It acts as a transparent gateway between LLM clients (like coding agents, SDKs, or CLI tools) and model providers (Anthropic, OpenAI, Gemini, etc.). Its primary role is to intercept outgoing requests, apply the compression pipeline to reduce token counts, and manage memory injection before forwarding traffic to the upstream API.

As a PARENT page, this document provides a high-level overview of the proxy architecture, startup lifecycle, and interception mechanisms. For detailed technical specifications, refer to the child pages:
- [Provider Routing and Request Lifecycle](#2.1) — Route registration, byte-faithful passthrough/streaming, Codex WebSockets, and Responses API aliasing.
- [Authentication and Client Classification](#2.2) — `AuthMode` definitions (`PAYG`, `OAuth`, `Subscription`), client identification, and compression policy drivers.
- [Rust Proxy Core (headroom-proxy crate)](#2.3) — High-performance Rust axum-based proxy components (`AppState`, `build_app`, `forward_http`, Bedrock SigV4).
- [Observability: Dashboard, Metrics, and Perf Analyzer](#2.4) — `SavingsTracker`, Prometheus export, stats endpoints, web dashboard, and CLI log analysis.

---

### High-Level Architecture

The proxy is designed for "byte-faithful" passthrough, ensuring that unless a compression transform is explicitly applied, the request and response remain identical to a direct provider connection. It utilizes a mixin-based architecture where specific provider logic is isolated into handler classes.

#### Core Components
*   **`HeadroomProxy`**: The central FastAPI application that manages the server lifecycle, shared state (cache, metrics, rate limiters), and route registration [headroom/proxy/server.py:1-22]().
*   **Provider Mixins**: Dedicated logic for protocol-specific handling (e.g., `AnthropicHandlerMixin`, `OpenAIHandlerMixin`, `GeminiHandlerMixin`) [headroom/proxy/handlers/anthropic.py:1-4](), [headroom/proxy/handlers/openai.py:1-4](), [headroom/proxy/handlers/gemini.py:1-4]().
*   **Outcome Engine**: A unified reporting system that standardizes metrics across different provider response formats using the `RequestOutcome` model [headroom/proxy/outcome.py:37-46]().

#### System Entity Mapping (Natural Language to Code)

**Diagram: Proxy Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Proxy Server"]
        B["Request Outcome"]
        C["Compression Pipeline"]
        D["Metrics & Observability"]
    end

    subgraph "Code Entity Space"
        A_C["class HeadroomProxy"]
        B_C["class RequestOutcome"]
        C_C["class TransformPipeline"]
        D_C["class PrometheusMetrics"]
        
        A_F["headroom/proxy/server.py"]
        B_F["headroom/proxy/outcome.py"]
        C_F["headroom/pipeline.py"]
        D_F["headroom/proxy/prometheus_metrics.py"]
    end

    A --- A_C
    A_C --- A_F
    
    B --- B_C
    B_C --- B_F
    
    C --- C_C
    C_C --- C_F
    
    D --- D_C
    D_C --- D_F
```
Sources: [headroom/proxy/server.py:1-22](), [headroom/proxy/outcome.py:37-46](), [headroom/pipeline.py:101-107]()

---

### Startup and Lifecycle

The proxy is typically launched via the CLI command `headroom proxy` [headroom/cli/proxy.py:1-25](). During startup, it validates proxy dependencies, parses configuration, registers provider routes, and spawns worker processes via Uvicorn.

#### Startup Sequence Mapping (Natural Language to Code)

**Diagram: Proxy Startup Sequence**
```mermaid
sequenceDiagram
    participant CLI as "headroom proxy <headroom/cli/proxy.py>"
    participant PC as "ProxyConfig <headroom/proxy/models.py>"
    participant HP as "HeadroomProxy <headroom/proxy/server.py>"
    participant PR as "register_provider_routes() <headroom/providers/proxy_routes.py>"
    participant UV as "Uvicorn <uvicorn>"

    CLI->>PC: "Parse flags/env"
    PC->>HP: "Initialize AppState"
    HP->>PR: "register_provider_routes(app, proxy)"
    PR->>HP: "Mount FastAPI Routes"
    HP->>UV: "run_server()"
    UV->>HP: "Lifecycle: startup"
```
Sources: [headroom/cli/proxy.py:1-25](), [headroom/proxy/models.py:147-177](), [headroom/proxy/server.py:1-22](), [headroom/providers/proxy_routes.py:101-119]()

---

### Request Interception Logic

When a request hits a provider endpoint (e.g., `/v1/messages`), the proxy executes a standardized pipeline:
1.  **Classification**: Identifies the client and project context [headroom/proxy/handlers/anthropic.py:35-57]().
2.  **Optimization**: Dispatches the request body to the transform pipeline [headroom/proxy/server.py:1-22]().
3.  **Forwarding**: Sends the optimized request upstream using `httpx` [headroom/proxy/handlers/anthropic.py:189-200]().
4.  **Outcome Recording**: Captures token counts, latency, and cache hits into a `RequestOutcome` [headroom/proxy/outcome.py:37-46]().

For complete implementation details, see [Provider Routing and Request Lifecycle](#2.1).

---

### Key Subsystems

#### Authentication and Client Classification
The proxy uses `classify_auth_mode` and `classify_client` to detect driving tools and apply appropriate optimization profiles [headroom/proxy/handlers/openai.py:103-107]().
For details, see [Authentication and Client Classification](#2.2).

#### Rust Proxy Core
Performance-critical components such as upstream routing, live-zone compression dispatch, and Bedrock SigV4 signing are implemented in Rust within the `crates/headroom-proxy` crate [headroom/proxy/server.py:150-194]().
For details, see [Rust Proxy Core (headroom-proxy crate)](#2.3).

#### Observability
The proxy exports real-time metrics and tracks savings statistics via `SavingsTracker` and `PrometheusMetrics` [headroom/proxy/server.py:180]().
For details, see [Observability: Dashboard, Metrics, and Perf Analyzer](#2.4).

Sources: [headroom/proxy/server.py:1-22](), [headroom/proxy/handlers/anthropic.py:35-57](), [headroom/proxy/handlers/openai.py:103-107](), [headroom/proxy/outcome.py:37-46]()

---

# Page: Provider Routing and Request Lifecycle

# Provider Routing and Request Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/ccr.mdx](docs/content/docs/ccr.mdx)
- [headroom/ccr/batch_processor.py](headroom/ccr/batch_processor.py)
- [headroom/log_safety.py](headroom/log_safety.py)
- [headroom/providers/codex/project_context.py](headroom/providers/codex/project_context.py)
- [headroom/providers/proxy_routes.py](headroom/providers/proxy_routes.py)
- [headroom/providers/proxy_targets.py](headroom/providers/proxy_targets.py)
- [headroom/providers/registry.py](headroom/providers/registry.py)
- [headroom/providers/route_specs.py](headroom/providers/route_specs.py)
- [headroom/providers/wrap_registry.py](headroom/providers/wrap_registry.py)
- [headroom/proxy/body_forwarding.py](headroom/proxy/body_forwarding.py)
- [headroom/proxy/forwarded_headers.py](headroom/proxy/forwarded_headers.py)
- [headroom/proxy/forwarded_policy.py](headroom/proxy/forwarded_policy.py)
- [headroom/proxy/handlers/__init__.py](headroom/proxy/handlers/__init__.py)
- [headroom/proxy/handlers/_failure_logging.py](headroom/proxy/handlers/_failure_logging.py)
- [headroom/proxy/handlers/batch.py](headroom/proxy/handlers/batch.py)
- [headroom/proxy/handlers/bedrock.py](headroom/proxy/handlers/bedrock.py)
- [headroom/proxy/internal_header_policy.py](headroom/proxy/internal_header_policy.py)
- [headroom/proxy/persistent_metrics.py](headroom/proxy/persistent_metrics.py)
- [headroom/proxy/python_forwarder_mode_policy.py](headroom/proxy/python_forwarder_mode_policy.py)
- [headroom/proxy/request_body_limit.py](headroom/proxy/request_body_limit.py)
- [headroom/proxy/tool_injection_logging.py](headroom/proxy/tool_injection_logging.py)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [tests/fixtures/issues/headroom_issue_2059.json](tests/fixtures/issues/headroom_issue_2059.json)
- [tests/test_anthropic_hello_probe_routing.py](tests/test_anthropic_hello_probe_routing.py)
- [tests/test_buffered_ccr_upstream_stream.py](tests/test_buffered_ccr_upstream_stream.py)
- [tests/test_ccr_batch_processor.py](tests/test_ccr_batch_processor.py)
- [tests/test_cli/test_wrap_bob.py](tests/test_cli/test_wrap_bob.py)
- [tests/test_cli/test_wrap_registry.py](tests/test_cli/test_wrap_registry.py)
- [tests/test_codex_project_context.py](tests/test_codex_project_context.py)
- [tests/test_codex_ws_per_frame_memory.py](tests/test_codex_ws_per_frame_memory.py)
- [tests/test_compression_observability.py](tests/test_compression_observability.py)
- [tests/test_forwarded_headers.py](tests/test_forwarded_headers.py)
- [tests/test_forwarded_policy.py](tests/test_forwarded_policy.py)
- [tests/test_hook_failure_logging.py](tests/test_hook_failure_logging.py)
- [tests/test_internal_header_policy.py](tests/test_internal_header_policy.py)
- [tests/test_memory_tool_session_sticky.py](tests/test_memory_tool_session_sticky.py)
- [tests/test_openai_codex_routing.py](tests/test_openai_codex_routing.py)
- [tests/test_openai_codex_ws_lifecycle.py](tests/test_openai_codex_ws_lifecycle.py)
- [tests/test_outcome_records_5xx_as_failed.py](tests/test_outcome_records_5xx_as_failed.py)
- [tests/test_persistent_metrics.py](tests/test_persistent_metrics.py)
- [tests/test_persistent_metrics_integration.py](tests/test_persistent_metrics_integration.py)
- [tests/test_persistent_metrics_persistence.py](tests/test_persistent_metrics_persistence.py)
- [tests/test_provider_proxy_routes.py](tests/test_provider_proxy_routes.py)
- [tests/test_provider_proxy_targets.py](tests/test_provider_proxy_targets.py)
- [tests/test_provider_registry.py](tests/test_provider_registry.py)
- [tests/test_provider_route_specs.py](tests/test_provider_route_specs.py)
- [tests/test_proxy/test_bedrock_passthrough.py](tests/test_proxy/test_bedrock_passthrough.py)
- [tests/test_proxy_anthropic_compression_diagnostics.py](tests/test_proxy_anthropic_compression_diagnostics.py)
- [tests/test_proxy_byte_faithful_forwarding.py](tests/test_proxy_byte_faithful_forwarding.py)
- [tests/test_proxy_codex_route_aliases.py](tests/test_proxy_codex_route_aliases.py)
- [tests/test_proxy_copilot_auth_hooks.py](tests/test_proxy_copilot_auth_hooks.py)
- [tests/test_proxy_extension_ordering.py](tests/test_proxy_extension_ordering.py)
- [tests/test_proxy_google_cloudcode_route_aliases.py](tests/test_proxy_google_cloudcode_route_aliases.py)
- [tests/test_proxy_handlers_batch.py](tests/test_proxy_handlers_batch.py)
- [tests/test_proxy_loopback_gating.py](tests/test_proxy_loopback_gating.py)
- [tests/test_proxy_openai_responses_bypass.py](tests/test_proxy_openai_responses_bypass.py)
- [tests/test_proxy_streaming_ratelimit_headers.py](tests/test_proxy_streaming_ratelimit_headers.py)
- [tests/test_python_forwarder_mode_policy.py](tests/test_python_forwarder_mode_policy.py)
- [tests/test_request_body_decompression_limits.py](tests/test_request_body_decompression_limits.py)
- [tests/test_thinking_signature_scope_live.py](tests/test_thinking_signature_scope_live.py)
- [tests/test_tool_injection_logging.py](tests/test_tool_injection_logging.py)
- [tests/test_vertex_claude_compression.py](tests/test_vertex_claude_compression.py)

</details>



The Headroom proxy acts as a high-performance interceptor for LLM traffic, normalizing requests from various providers (`anthropic`, `openai`, `gemini`, `vertex`, and `bedrock`) into a common internal representation for optimization. This page details how FastAPI registers provider routes, the end-to-end request lifecycle, byte-faithful forwarding invariants, streaming mechanics, Codex WebSocket lifecycles, Responses API aliasing, and Google Cloud Code aliases.

---

## 1. Route Registration and Provider Mapping

Headroom hosts its proxy endpoints using FastAPI, registering routes dynamically based on provider API structures to serve as a drop-in replacement for official SDKs.

### Provider Endpoint Registration
Route registration is driven by specifications defined in `headroom/providers/route_specs.py` and executed via `headroom/providers/proxy_routes.py` [headroom/providers/proxy_routes.py:51-56](). The helper `_register_provider_passthrough_route` sets up catch-all passthrough routes [headroom/providers/proxy_routes.py:105-122](), while `_register_provider_handler_route` binds specialized handlers like `handle_anthropic_messages` and `handle_openai_responses` [headroom/providers/proxy_routes.py:129-161]().

| Provider | Path Patterns | Internal Handler / Mechanism |
| :--- | :--- | :--- |
| **Anthropic** | `/v1/messages`, `/v1/complete` | `handle_anthropic_messages` [headroom/providers/proxy_routes.py:51-56]() |
| **OpenAI** | `/v1/chat/completions`, `/v1/responses` | `handle_openai_responses` [headroom/providers/proxy_routes.py:32-38]() |
| **Gemini** | `/v1beta/models/{model}:generateContent` | `handle_gemini_generate_content` [headroom/providers/proxy_routes.py:57-64]() |
| **Vertex AI** | `/v1/projects/{p}/locations/{l}/publishers/{pub}/models/{m}:generateContent` | `handle_gemini_generate_content` or `handle_passthrough` [headroom/providers/proxy_routes.py:57-69]() |
| **AWS Bedrock** | `/model/{model_id}/invoke-with-response-stream` | `handle_passthrough` with SigV4 signing [headroom/providers/proxy_routes.py:39-41]() |

Sources: [headroom/providers/proxy_routes.py:51-161](), [headroom/providers/route_specs.py]()

### Aliasing and Passthrough Safeguards
* **Codex Aliases**: Codex clients route through custom paths such as `/v1/codex/responses`, `/backend-api/responses`, and `/backend-api/codex/responses` [tests/test_proxy_codex_route_aliases.py:30-34](). These are aliased to delegate to `handle_openai_responses` or `handle_openai_responses_ws` [tests/test_proxy_codex_route_aliases.py:23-49](). Subpaths use `handle_chatgpt_codex_responses_subpath` [headroom/providers/proxy_routes.py:20-20]().
* **Google Cloud Code Aliases**: Pi and OpenClaw traffic targeting Google Cloud Code endpoints are normalized via `normalize_cloudcode_passthrough_path` [headroom/providers/proxy_routes.py:12-12]().
* **SSRF & Upstream Guards**: Custom upstream base URLs passed via headers like `x-headroom-base-url` are validated against `is_safe_upstream_url_async` before forwarding [headroom/providers/proxy_routes.py:138-143]().

Sources: [headroom/providers/proxy_routes.py:12-21](), [headroom/providers/proxy_routes.py:138-143](), [tests/test_proxy_codex_route_aliases.py:23-49]()

---

## 2. Request Lifecycle Data Flow

When a client sends a request to the proxy server (`headroom/proxy/server.py`), it flows through classification, optimization, forwarding, and response handling.

### Diagram: End-to-End Request Lifecycle
This diagram associates natural language processing stages with specific code entities in the codebase.

```mermaid
graph TD
    Client["ClientSDKOrCLI"] -- "POST /v1/messages" --> FastAPIApp["FastAPIApp (server.py:create_app)"]
    
    subgraph "Phase1Classification"
        FastAPIApp --> AuthMode["classify_auth_mode (auth_mode.py)"]
        AuthMode --> ClientClass["classify_client (auth_mode.py)"]
        ClientClass --> ProjectCtx["get_current_project (project_context.py)"]
    end

    subgraph "Phase2OptimizationPipeline"
        ProjectCtx --> Decision["CompressionDecision (compression_decision.py)"]
        Decision --> Pipeline["TransformPipeline.apply (pipeline.py)"]
        Pipeline --> ContentRtr["ContentRouter (pipeline.py)"]
        ContentRtr --> SmartCrush["SmartCrusher (headroom-core)"]
    end

    subgraph "Phase3UpstreamForwarding"
        Pipeline --> Runtime["ProxyProviderRuntime (registry.py)"]
        Runtime --> TargetResolver["select_passthrough_base_url (proxy_targets.py)"]
        TargetResolver --> BodyPrep["prepare_outbound_body_bytes (body_forwarding.py)"]
        BodyPrep --> HttpClient["httpx.AsyncClient.request"]
    end

    subgraph "Phase4ResponseAndCCR"
        HttpClient --> Streaming["StreamingMixin (streaming.py)"]
        Streaming --> CCRHandler["CCRResponseHandler (ccr.py)"]
        CCRHandler --> ResponseOut["JSONResponse / StreamingResponse"]
    end

    ResponseOut --> Client
```
Sources: [headroom/proxy/server.py](), [headroom/proxy/auth_mode.py](), [headroom/proxy/project_context.py](), [headroom/proxy/compression_decision.py](), [headroom/pipeline.py](), [headroom/providers/registry.py](), [headroom/proxy/body_forwarding.py](), [headroom/proxy/handlers/streaming.py](), [headroom/ccr/response_handler.py]()

---

## 3. Provider-Specific Handlers

### Anthropic Messages API
Managed by `AnthropicHandlerMixin`, Claude requests undergo image compression and memory injection restricted to the *Live Zone* (the latest non-frozen user turn) to prevent provider-side KV cache invalidation.
* **Tool Sorting**: `_tool_sort_key` guarantees deterministic tool-definition order [headroom/proxy/handlers/anthropic.py]().
* **CCR Workspace Scoping**: `_resolve_ccr_workspace` coordinates with `ProjectResolver` to isolate memory stores per project [headroom/proxy/handlers/anthropic.py]().

Sources: [headroom/providers/anthropic.py](), [headroom/proxy/handlers/anthropic.py]()

### OpenAI & Codex Handlers
Managed by `OpenAIHandlerMixin` in `headroom/proxy/handlers/openai.py`:
* **WebSocket Relay**: `handle_codex_live_websocket` handles bidirectional streaming frames for Codex clients, tracked via `WebSocketSessionRegistry` [headroom/providers/proxy_routes.py:15-19](), [tests/test_openai_codex_ws_lifecycle.py:22-25]().
* **Model Metadata Adaptation**: `_resolve_codex_routing_headers` and model metadata endpoints handle ChatGPT OAuth token JWT claims to extract `chatgpt_account_id` [tests/test_openai_codex_routing.py:46-63]().

Sources: [headroom/providers/proxy_routes.py:15-19](), [headroom/proxy/handlers/openai.py](), [tests/test_openai_codex_ws_lifecycle.py:22-25](), [tests/test_openai_codex_routing.py:46-63]()

### Gemini & Vertex AI Handlers
Managed by `GeminiHandlerMixin` in `headroom/proxy/handlers/gemini.py`:
* **Publisher Routing**: Identifies publisher namespaces (`vertex:google`, `vertex:anthropic`) using `is_vertex_google_publisher` and `is_vertex_anthropic_publisher` [headroom/providers/proxy_routes.py:65-69]().
* **Content Translation**: `_gemini_contents_to_messages` and `_messages_to_gemini_contents` convert between Gemini structural content objects and OpenAI/Anthropic message arrays [headroom/proxy/handlers/gemini.py]().

Sources: [headroom/providers/proxy_routes.py:57-69](), [headroom/proxy/handlers/gemini.py]()

---

## 4. Streaming, Byte-Faithful Forwarding, and Real-Time Handling

### Byte-Faithful Forwarding Invariant
Historically, proxy re-serialization via default JSON encoders shifted whitespace separators (e.g., `, ` vs `,`) and ASCII-escaped Unicode characters, destroying upstream prefix cache hit rates [tests/test_proxy_byte_faithful_forwarding.py:1-17](). 
* **Unmutated Bodies**: Forwarded verbatim via `await request.body()` [tests/test_proxy_byte_faithful_forwarding.py:7-12]().
* **Mutated Bodies**: Re-serialized exactly once via `serialize_body_canonical` (compact separators, `ensure_ascii=False`, preserving insertion order) [tests/test_proxy_byte_faithful_forwarding.py:33-41]().
* **Bypass Control**: Respects `_headroom_bypass_enabled` headers to bypass transformation entirely [headroom/proxy/handlers/batch.py:112-117]().

Sources: [tests/test_proxy_byte_faithful_forwarding.py:1-17], [headroom/proxy/body_forwarding.py](), [headroom/proxy/handlers/batch.py:112-117]()

### Streaming & Ratelimit Header Propagation
Streaming responses handled by `StreamingMixin` (`headroom/proxy/handlers/streaming.py`) preserve upstream provider rate-limit headers (e.g., `anthropic-ratelimit-*`) across Server-Sent Events (SSE) connections [tests/test_proxy_streaming_ratelimit_headers.py:1-9]().

Sources: [tests/test_proxy_streaming_ratelimit_headers.py:1-9](), [headroom/proxy/handlers/streaming.py]()

### Diagram: Provider Routing & Handler Dispatch Map
This diagram links incoming route endpoints to their respective handler functions and upstream transport targets.

```mermaid
graph LR
    subgraph "RouteRegistration (proxy_routes.py)"
        RouteAnthropic["/v1/messages (Anthropic)"]
        RouteOpenAI["/v1/chat/completions (OpenAI)"]
        RouteGemini["/v1beta/models/...:generateContent (Gemini)"]
        RouteCodex["/backend-api/responses (CodexAlias)"]
        RouteVertexG["/v1/projects/.../publishers/google/... (VertexGoogle)"]
        RouteBedrock["/model/{model_id}/invoke (Bedrock)"]
    end

    subgraph "HandlerMixins (proxy/handlers/)"
        HAnthropic["handle_anthropic_messages"]
        HOpenAI["handle_openai_responses"]
        HGemini["handle_gemini_generate_content"]
        HPassthrough["handle_passthrough"]
    end

    subgraph "RuntimeTargets (registry.py)"
        TAnthropic["AnthropicAPI (api.anthropic.com)"]
        TOpenAI["OpenAIAPI (api.openai.com)"]
        TGemini["GeminiAPI (generativelanguage.googleapis.com)"]
        TVertex["VertexAIAPI (aiplatform.googleapis.com)"]
        TBedrock["BedrockAPI (bedrock-runtime.amazonaws.com)"]
    end

    RouteAnthropic --> HAnthropic
    RouteOpenAI --> HOpenAI
    RouteGemini --> HGemini
    RouteCodex --> HOpenAI
    RouteVertexG --> HGemini
    RouteBedrock --> HPassthrough

    HAnthropic --> TAnthropic
    HOpenAI --> TOpenAI
    HGemini --> TGemini
    HGemini --> TVertex
    HPassthrough --> TVertex
    HPassthrough --> TBedrock
```
Sources: [headroom/providers/proxy_routes.py:101-161](), [headroom/providers/proxy_targets.py](), [headroom/providers/registry.py]()

---

## 5. Implementation Summary Table

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Route Binding** | `_register_provider_passthrough_route`, `_register_provider_handler_route` | Maps FastAPI path specifications to proxy handler methods [headroom/providers/proxy_routes.py:105-161]() |
| **Client Classification** | `classify_auth_mode`, `classify_client` | Identifies client type (`PAYG`, `Subscription`, `OAuth`) and agent identity [headroom/proxy/auth_mode.py:17-17]() |
| **Project Context** | `ProjectResolver` | Determines working directory and project boundaries for memory scoping |
| **Byte-Faithful Forwarding** | `prepare_outbound_body_bytes`, `serialize_body_canonical` | Ensures unmutated request bodies are sent raw, preserving KV-cache hashes [headroom/proxy/body_forwarding.py:33-40]() |
| **Upstream Resolution** | `ProxyProviderRuntime`, `resolve_api_targets` | Resolves regional URLs and custom provider overrides [headroom/providers/registry.py:40-70]() |
| **WebSocket Lifecycle** | `WebSocketSessionRegistry`, `handle_codex_live_websocket` | Manages active bidirectional WebSocket connections and frame logs [tests/test_openai_codex_ws_lifecycle.py:22-25]() |

Sources: [headroom/providers/proxy_routes.py:105-161](), [headroom/proxy/auth_mode.py:17-17](), [headroom/proxy/body_forwarding.py:33-40](), [headroom/providers/registry.py:40-70](), [tests/test_openai_codex_ws_lifecycle.py:22-25]()

---

# Page: Authentication and Client Classification

# Authentication And Client Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/copilot-subscription-test-report.md](.github/ISSUE_TEMPLATE/copilot-subscription-test-report.md)
- [TESTING-copilot-subscription.md](TESTING-copilot-subscription.md)
- [crates/headroom-core/benches/auth_mode.rs](crates/headroom-core/benches/auth_mode.rs)
- [crates/headroom-core/src/auth_mode.rs](crates/headroom-core/src/auth_mode.rs)
- [crates/headroom-core/tests/auth_mode.rs](crates/headroom-core/tests/auth_mode.rs)
- [docs/content/docs/corporate-networks.mdx](docs/content/docs/corporate-networks.mdx)
- [docs/content/docs/vscode-copilot.mdx](docs/content/docs/vscode-copilot.mdx)
- [docs/screenshots/subscription_window_active.png](docs/screenshots/subscription_window_active.png)
- [docs/screenshots/subscription_window_inactive.png](docs/screenshots/subscription_window_inactive.png)
- [headroom/cache_economics.py](headroom/cache_economics.py)
- [headroom/copilot_auth.py](headroom/copilot_auth.py)
- [headroom/install/state.py](headroom/install/state.py)
- [headroom/providers/copilot/__init__.py](headroom/providers/copilot/__init__.py)
- [headroom/providers/copilot/vscode.py](headroom/providers/copilot/vscode.py)
- [headroom/proxy/auth_mode.py](headroom/proxy/auth_mode.py)
- [headroom/proxy/auth_policy.py](headroom/proxy/auth_policy.py)
- [headroom/proxy/passthrough.py](headroom/proxy/passthrough.py)
- [headroom/subscription/__init__.py](headroom/subscription/__init__.py)
- [headroom/subscription/base.py](headroom/subscription/base.py)
- [headroom/subscription/client.py](headroom/subscription/client.py)
- [headroom/subscription/codex_rate_limits.py](headroom/subscription/codex_rate_limits.py)
- [headroom/subscription/copilot_quota.py](headroom/subscription/copilot_quota.py)
- [headroom/subscription/credential_policy.py](headroom/subscription/credential_policy.py)
- [headroom/subscription/models.py](headroom/subscription/models.py)
- [headroom/subscription/session_tracking.py](headroom/subscription/session_tracking.py)
- [headroom/subscription/tracker.py](headroom/subscription/tracker.py)
- [tests/test_auth_mode.py](tests/test_auth_mode.py)
- [tests/test_auth_policy.py](tests/test_auth_policy.py)
- [tests/test_cli/test_wrap_copilot.py](tests/test_cli/test_wrap_copilot.py)
- [tests/test_cli/test_wrap_vscode.py](tests/test_cli/test_wrap_vscode.py)
- [tests/test_codex_client_stamp.py](tests/test_codex_client_stamp.py)
- [tests/test_codex_rate_limits.py](tests/test_codex_rate_limits.py)
- [tests/test_copilot_auth.py](tests/test_copilot_auth.py)
- [tests/test_copilot_integration_id_hmac.py](tests/test_copilot_integration_id_hmac.py)
- [tests/test_copilot_quota.py](tests/test_copilot_quota.py)
- [tests/test_copilot_subscription_smoke.py](tests/test_copilot_subscription_smoke.py)
- [tests/test_copilot_vscode_completions_routing.py](tests/test_copilot_vscode_completions_routing.py)
- [tests/test_gemini_nonjson_status.py](tests/test_gemini_nonjson_status.py)
- [tests/test_gemini_prefix_freeze.py](tests/test_gemini_prefix_freeze.py)
- [tests/test_install/test_state.py](tests/test_install/test_state.py)
- [tests/test_mcp_registry/test_antigravity_registrar.py](tests/test_mcp_registry/test_antigravity_registrar.py)
- [tests/test_mid_turn_steering.py](tests/test_mid_turn_steering.py)
- [tests/test_onnx_dependency_contract.py](tests/test_onnx_dependency_contract.py)
- [tests/test_provider_copilot_vscode_config.py](tests/test_provider_copilot_vscode_config.py)
- [tests/test_proxy_openai_cache_stability.py](tests/test_proxy_openai_cache_stability.py)
- [tests/test_proxy_passthrough.py](tests/test_proxy_passthrough.py)
- [tests/test_quota_registry.py](tests/test_quota_registry.py)
- [tests/test_subscription_contribution.py](tests/test_subscription_contribution.py)
- [tests/test_subscription_poll_credential_policy.py](tests/test_subscription_poll_credential_policy.py)
- [tests/test_subscription_session_tracking.py](tests/test_subscription_session_tracking.py)
- [tests/test_subscription_tracker.py](tests/test_subscription_tracker.py)
- [tests/test_subscription_window_render.py](tests/test_subscription_window_render.py)
- [tests/test_transforms/test_detect_fallback_1123.py](tests/test_transforms/test_detect_fallback_1123.py)
- [tests/test_xai_cache_economics.py](tests/test_xai_cache_economics.py)

</details>



The Headroom proxy employs a multi-tiered authentication and classification system to determine how a request should be routed, which credentials to apply, and which compression policies to enforce. This system distinguishes between Pay-As-You-Go (PAYG) users, OAuth-authenticated clients, and enterprise Subscription users (specifically GitHub Copilot and Anthropic Claude Code).

Sources: `[headroom/proxy/auth_policy.py:9-15]()`, `[headroom/proxy/auth_mode.py:89-121]()`

## AuthMode Classification

Every inbound request is classified into an `AuthMode` enum defined in `headroom.proxy.auth_policy` and implemented in `headroom.proxy.auth_mode`. This classification is the primary driver for downstream optimization behavior, particularly regarding cache stability and compression aggressiveness.

### Classification Logic

The proxy identifies the client by inspecting headers and tokens in `classify_auth_mode()` [headroom/proxy/auth_mode.py:89-121]():
- **PAYG**: Standard API key usage (e.g., `sk-...` for OpenAI/Anthropic, `x-api-key`, or `x-goog-api-key`) [headroom/proxy/auth_policy.py:100-104]().
- **OAuth**: Requests carrying bearer tokens typically used by third-party integrations, including JWTs with 3 segments or AWS SigV4 signatures [headroom/proxy/auth_policy.py:88-98]().
- **Subscription**: Specifically identifies GitHub Copilot or Anthropic Claude Code users. This mode is detected by looking for specific User-Agent prefixes defined in `SUBSCRIPTION_UA_PREFIXES` (e.g., `claude-code/`, `github-copilot/`) [headroom/proxy/auth_policy.py:17-26]().

### Natural Language to Code Entity Space: Auth Classification

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_REQ["Inbound HTTP Request"]
        NL_SUB["Subscription Client (Claude Code / Copilot)"]
        NL_OAUTH["OAuth Bearer Token / JWT"]
        NL_PAYG["Standard API Key / PAYG"]
    end

    subgraph "CodeEntitySpace"
        CE_SIG["AuthSignals class\nheadroom/proxy/auth_policy.py:60"]
        CE_MODE["classify_auth_mode()\nheadroom/proxy/auth_mode.py:89"]
        CE_PREFIX["SUBSCRIPTION_UA_PREFIXES\nheadroom/proxy/auth_policy.py:17"]
        CE_ENUM["AuthMode enum\nheadroom/proxy/auth_policy.py:9"]
    end

    NL_REQ --> CE_SIG
    CE_SIG --> CE_MODE
    NL_SUB --> CE_PREFIX
    CE_PREFIX --> CE_ENUM
    NL_OAUTH --> CE_MODE
    NL_PAYG --> CE_MODE
    CE_MODE --> CE_ENUM
```

Sources: `[headroom/proxy/auth_policy.py:9-68]`, `[headroom/proxy/auth_mode.py:89-121]()`

### Code Entity Space: AuthMode Summary

| Entity | Role | Source |
| :--- | :--- | :--- |
| `AuthMode` | Enum defining `PAYG`, `OAUTH`, and `SUBSCRIPTION`. | `[headroom/proxy/auth_policy.py:9-15]()` |
| `classify_auth_mode` | Function mapping request headers/tokens to an `AuthMode`. | `[headroom/proxy/auth_mode.py:89-121]()` |
| `classify_client` | Identifies the specific harness (e.g., `aider`, `cursor`, `claude-code`). | `[headroom/proxy/auth_mode.py:124-146]()` |
| `AuthSignals` | Dataclass containing UA, Authorization, and API keys for classification. | `[headroom/proxy/auth_policy.py:60-68]()` |

Sources: `[headroom/proxy/auth_mode.py:89-146]()`, `[headroom/proxy/auth_policy.py:29-51]()`

## Compression Policy and Gates

The `AuthMode` drives a compression policy structure. This policy defines "gates" that enable or disable specific transformations to protect cache stability for sensitive subscription clients.

### Policy Field Semantics
- **`live_zone_only`**: When `True`, transforms must not modify bytes outside the post-cache-marker "Live Zone". This is mandatory for `SUBSCRIPTION` mode to prevent cache-busting on provider-side KV caches.
- **`cache_aligner_enabled`**: Specifically gates the `CacheAligner` transform. It is disabled for `SUBSCRIPTION` to avoid mutating cached prefixes [headroom/proxy/auth_mode.py:8-10]().
- **`toin_read_only`**: A gate for Traffic Observation & Injection. In `SUBSCRIPTION` mode, the proxy will serve cached patterns but won't write new observations from the current request.

### Policy Mapping Table

| AuthMode | `live_zone_only` | `cache_aligner_enabled` | `toin_read_only` | `max_lossy_ratio` |
| :--- | :--- | :--- | :--- | :--- |
| **PAYG** | `False` | `True` | `False` | `0.45` |
| **OAUTH** | `False` | `True` | `False` | `0.45` |
| **SUBSCRIPTION** | `True` | `False` | `True` | `0.25` |

Sources: `[crates/headroom-core/src/auth_mode.rs:1-20]()`, `[headroom/proxy/auth_mode.py:1-17]()`

## Copilot Authentication and Token Exchange

For clients classified as `SUBSCRIPTION` (specifically GitHub Copilot), Headroom performs complex credential management to facilitate seamless proxying.

### OAuth Discovery and Token Exchange
The `headroom.copilot_auth` module handles the discovery of GitHub OAuth tokens from local environments [headroom/copilot_auth.py:1-27]().

1.  **Discovery**: `read_cached_oauth_token()` scans environment variables (e.g., `GITHUB_COPILOT_TOKEN`), macOS Keychain, and Linux Secret Service [headroom/copilot_auth.py:57-67]() (also `tests/test_copilot_auth.py`).
2.  **Exchange**: Short-lived `CopilotAPIToken` objects are obtained by exchanging the OAuth token via the GitHub token exchange endpoint (`/copilot_internal/v2/token`) [headroom/copilot_auth.py:46](), `[headroom/copilot_auth.py:103-116]()`.
3.  **Resolution**: `CopilotSubscriptionTokenResolution` stores the resulting token along with safe routing metadata and enterprise-specific API URLs [headroom/copilot_auth.py:129-139]().

### Device Flow
If no token is found, Headroom supports the GitHub Device Flow via `start_copilot_device_authorization()` and `poll_copilot_device_authorization()`, allowing users to authenticate via a browser code `[tests/test_copilot_auth.py:17-51]()`.

Sources: `[headroom/copilot_auth.py:1-139]()`, `[tests/test_copilot_auth.py:17-51]()`

## Subscription Tracking and Quotas

Headroom tracks real-time usage and remaining quotas for both Anthropic (Claude Code) and GitHub Copilot.

### Anthropic Subscription Tracker
The `SubscriptionTracker` background task polls the Anthropic OAuth usage API (`/api/oauth/usage`) `[headroom/subscription/tracker.py:1-10]()`.
- **Window Management**: It tracks `five_hour` and `seven_day` rolling windows `[headroom/subscription/tracker.py:64-65]()`.
- **Efficiency Metrics**: It calculates tokens saved by comparing raw request sizes to what the proxy actually sent `[headroom/subscription/tracker.py:15-18]()`.
- **Rollover Handling**: It detects window resets by monitoring the `resets_at` timestamp, ignoring second-level jitter to prevent premature counter resets `[headroom/subscription/tracker.py:67-74]()`.

### Copilot Quota Tracking
The quota tracker polls `GET /copilot_internal/user` to retrieve monthly allocations for `chat`, `completions`, and `premium_interactions` `[headroom/subscription/copilot_quota.py:1-5]()`.
- **Token Discovery**: It automatically finds GitHub tokens in the environment to authenticate these background polls `[headroom/subscription/copilot_quota.py:50-55]()`.
- **Snapshot Logic**: `CopilotQuotaSnapshot` stores the entitlement, remaining uses, and overage status per category `[headroom/subscription/copilot_quota.py:110-130]()`.

Sources: `[headroom/subscription/tracker.py:1-74]`, `[headroom/subscription/copilot_quota.py:1-130]()`

## Auth and Subscription Data Flow

```mermaid
graph TD
    subgraph "RequestEntry"
        REQ["Inbound HTTP Request"] --> CLASS["classify_auth_mode()\nheadroom/proxy/auth_mode.py:89"]
    end

    subgraph "ClassificationLogic"
        CLASS -->|User-Agent in SUBSCRIPTION_UA_PREFIXES| SUB["AuthMode.SUBSCRIPTION\nheadroom/proxy/auth_policy.py:77"]
        CLASS -->|Bearer sk-ant-oat* or JWT| OA["AuthMode.OAUTH\nheadroom/proxy/auth_policy.py:91"]
        CLASS -->|Bearer sk-* or x-api-key| PAYG["AuthMode.PAYG\nheadroom/proxy/auth_policy.py:93"]
    end

    subgraph "QuotaTrackingSubsystem"
        SUB --> TRK["SubscriptionTracker\nheadroom/subscription/tracker.py:89"]
        SUB --> CQT["CopilotQuotaTracker\nheadroom/subscription/copilot_quota.py:45"]
        TRK --> STATS["/stats Endpoint"]
        CQT --> STATS
    end

    subgraph "CopilotAuthSubsystem"
        SUB --> DISCO["read_cached_oauth_token()\nheadroom/copilot_auth.py"]
        DISCO --> EXCH["GitHub Token Exchange\nheadroom/copilot_auth.py:46"]
        EXCH --> API_TOKEN["CopilotAPIToken\nheadroom/copilot_auth.py:103"]
    end

    subgraph "PolicyEnforcement"
        SUB --> POL_S["CompressionPolicy: live_zone_only=True"]
        OA --> POL_O["CompressionPolicy: live_zone_only=False"]
        PAYG --> POL_P["CompressionPolicy: live_zone_only=False"]
    end

    API_TOKEN --> FWD["Forward with New Bearer Token"]
    POL_S & POL_O & POL_P --> PIPE["TransformPipeline.apply()"]
```

Sources: `[headroom/proxy/auth_mode.py:89-121]`, `[headroom/subscription/tracker.py:89-137]`, `[headroom/subscription/copilot_quota.py:45-130]`, `[headroom/copilot_auth.py:46-116]()`

## Client Classification and Stamping

Headroom identifies specific client applications to apply tailored optimization logic via `classify_client()` `[headroom/proxy/auth_mode.py:124-146]()`.

### Identification Logic
1. **`X-Client` Header**: Explicit identification by the client (e.g., `X-Client: aider`). Trimmed and lowercased. Wins over UA matching `[headroom/proxy/auth_mode.py:129-131]()`.
2. **User-Agent Mapping**: Substring matches against `CLIENT_UA_MAP` (e.g., `claude-code/` maps to `claude-code`, `cursor/` to `cursor`) `[headroom/proxy/auth_policy.py:29-49]()`.

### Codex Fail-Open Stamping
For the Codex `Responses` endpoint, Headroom may inject `X-Client: codex` via `should_stamp_codex_client()` `[headroom/proxy/auth_mode.py:149-163]()`. This ensures the backend takes a fail-open branch if compression times out, preventing hard connection failures in the Codex Desktop client `[tests/test_mid_turn_steering.py:45-54]()`.

Sources: `[headroom/proxy/auth_mode.py:124-163]`, `[headroom/proxy/auth_policy.py:29-49]`, `[tests/test_mid_turn_steering.py:45-54]()`

---

# Page: Rust Proxy Core (headroom-proxy crate)

# Rust Proxy Core (headroom-proxy crate)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/headroom-core/Cargo.toml](crates/headroom-core/Cargo.toml)
- [crates/headroom-core/src/transforms/mod.rs](crates/headroom-core/src/transforms/mod.rs)
- [crates/headroom-proxy/Cargo.toml](crates/headroom-proxy/Cargo.toml)
- [crates/headroom-proxy/src/bedrock/invoke.rs](crates/headroom-proxy/src/bedrock/invoke.rs)
- [crates/headroom-proxy/src/bedrock/invoke_streaming.rs](crates/headroom-proxy/src/bedrock/invoke_streaming.rs)
- [crates/headroom-proxy/src/bedrock/mod.rs](crates/headroom-proxy/src/bedrock/mod.rs)
- [crates/headroom-proxy/src/bedrock/vendor.rs](crates/headroom-proxy/src/bedrock/vendor.rs)
- [crates/headroom-proxy/src/cache_stabilization/beta_sticky.rs](crates/headroom-proxy/src/cache_stabilization/beta_sticky.rs)
- [crates/headroom-proxy/src/cache_stabilization/drift_detector.rs](crates/headroom-proxy/src/cache_stabilization/drift_detector.rs)
- [crates/headroom-proxy/src/cache_stabilization/mod.rs](crates/headroom-proxy/src/cache_stabilization/mod.rs)
- [crates/headroom-proxy/src/cache_stabilization/tool_def_normalize.rs](crates/headroom-proxy/src/cache_stabilization/tool_def_normalize.rs)
- [crates/headroom-proxy/src/compression/live_zone_anthropic.rs](crates/headroom-proxy/src/compression/live_zone_anthropic.rs)
- [crates/headroom-proxy/src/compression/live_zone_openai.rs](crates/headroom-proxy/src/compression/live_zone_openai.rs)
- [crates/headroom-proxy/src/compression/live_zone_responses.rs](crates/headroom-proxy/src/compression/live_zone_responses.rs)
- [crates/headroom-proxy/src/config.rs](crates/headroom-proxy/src/config.rs)
- [crates/headroom-proxy/src/error.rs](crates/headroom-proxy/src/error.rs)
- [crates/headroom-proxy/src/lib.rs](crates/headroom-proxy/src/lib.rs)
- [crates/headroom-proxy/src/main.rs](crates/headroom-proxy/src/main.rs)
- [crates/headroom-proxy/src/proxy.rs](crates/headroom-proxy/src/proxy.rs)
- [crates/headroom-proxy/src/tls.rs](crates/headroom-proxy/src/tls.rs)
- [crates/headroom-proxy/src/websocket.rs](crates/headroom-proxy/src/websocket.rs)
- [crates/headroom-proxy/tests/integration_beta_header_sticky.rs](crates/headroom-proxy/tests/integration_beta_header_sticky.rs)
- [crates/headroom-proxy/tests/integration_metrics_loopback.rs](crates/headroom-proxy/tests/integration_metrics_loopback.rs)
- [crates/headroom-proxy/tests/integration_schema_sort.rs](crates/headroom-proxy/tests/integration_schema_sort.rs)

</details>



The `headroom-proxy` crate implements a high-performance, asynchronous reverse proxy using the [axum](https://github.com/tokio-rs/axum) framework. It serves as the primary data plane for Headroom, intercepting LLM provider traffic (Anthropic, OpenAI, Bedrock, Vertex) to apply live-zone compression and cache stabilization while maintaining byte-faithful passthrough for unmutated content `[crates/headroom-proxy/Cargo.toml:8-12]()`.

Sources: `[crates/headroom-proxy/Cargo.toml:8-12]()`

---

## Architecture and State Management

The proxy is built around a shared `AppState` struct which is injected into every request handler via axum's `State` extractor `[crates/headroom-proxy/src/proxy.rs:52-91]()`. 

### AppState Components
| Component | Type | Purpose |
| :--- | :--- | :--- |
| `config` | `Arc<Config>` | Centralized CLI and environment configuration `[crates/headroom-proxy/src/proxy.rs:55-55]()`. |
| `client` | `reqwest::Client` | Connection-pooled HTTP client with HTTP/2 and ALPN support `[crates/headroom-proxy/src/proxy.rs:56-56]()`. |
| `bedrock_credentials` | `Option<Arc<...>>` | AWS SigV4 credentials resolved at startup via the `aws-config` default chain `[crates/headroom-proxy/src/proxy.rs:64-64]()`. |
| `drift_state` | `DriftState` | LRU-bounded cache (1000 sessions) for structural-hash drift detection `[crates/headroom-proxy/src/proxy.rs:70-70]()`. |
| `beta_sticky` | `BetaStickyState` | Per-session LRU for `anthropic-beta` and `openai-beta` headers to prevent cache key rotation `[crates/headroom-proxy/src/proxy.rs:77-77]()`. |
| `vertex_token_source` | `Arc<dyn TokenSource>` | Lazy-initialized GCP ADC provider for Vertex AI `[crates/headroom-proxy/src/proxy.rs:83-83]()`. |
| `stats` | `Arc<ledger::Ledger>` | Native savings ledger tracking metrics and token reductions `[crates/headroom-proxy/src/proxy.rs:90-90]()`. |

Sources: `[crates/headroom-proxy/src/proxy.rs:52-91]()`

### Application Initialization and Routing Diagram

```mermaid
graph TD
    subgraph "Initialization"
        M["src/main.rs"] --> C["Config::parse"]
        C --> S["AppState::new"]
        S --> B["build_app"]
    end

    subgraph "Routing Table Code Entities"
        B --> HZ["/healthz -> healthz"]
        B --> HU["/healthz/upstream -> healthz_upstream"]
        B --> ME["/metrics -> handle_metrics"]
        B --> CA["/* -> catch_all"]
    end

    CA --> WS{"WebSocketUpgrade"}
    WS -- "Yes" --> WSH["ws_handler"]
    WS -- "No" --> FH["forward_http"]
```
Sources: `[crates/headroom-proxy/src/proxy.rs:52-140]`, `[crates/headroom-proxy/src/lib.rs:21-25]()`

---

## Request Lifecycle and HTTP Forwarding

The core forwarding logic is managed inside `forward_http` `[crates/headroom-proxy/src/proxy.rs:360-440]()`, orchestrating inbound requests to upstream providers.

### Forwarding Pipeline Steps
1.  **Auth Classification**: Calls `classify_auth_mode` to resolve the `AuthMode` (`Payg`, `OAuth`, `Subscription`) `[crates/headroom-proxy/src/proxy.rs:33-36]()`.
2.  **Header Sanitization**: Applies `build_forward_request_headers` to filter internal `x-headroom-*` headers based on the active `StripInternalHeaders` policy `[crates/headroom-proxy/src/headers.rs:26-30]()`.
3.  **Path Resolution**: Joins the incoming request path against the configured upstream base URL `[crates/headroom-proxy/src/proxy.rs:365-375]()`.
4.  **Body Dispatch**:
    *   **Buffered Path**: For compressible endpoints like `/v1/messages`, the body is buffered into `Bytes` to allow structural transformations `[crates/headroom-proxy/src/proxy.rs:152-160]()`.
    *   **Streaming Path**: For generic or unrecognized routes, the body streams directly from client to upstream `[crates/headroom-proxy/src/proxy.rs:380-400]()`.
5.  **Response Filtering**: Upstream response headers pass through `filter_response_headers` before returning to the client `[crates/headroom-proxy/src/headers.rs:26-30]()`.

Sources: `[crates/headroom-proxy/src/proxy.rs:360-440]`, `[crates/headroom-proxy/src/headers.rs:1-30]()`

---

## Live-Zone Compression Dispatch

Headroom applies "Live-Zone" compression, mutating only the most recent user message or tool output while maintaining byte-fidelity for the frozen prefix to maximize provider-side KV cache hit rates `[crates/headroom-core/src/transforms/live_zone.rs:3-10]()`.

### Dispatcher Implementation (`compress_anthropic_request`)
The dispatcher `[crates/headroom-proxy/src/compression/live_zone_anthropic.rs:149-161]()` performs:
1.  **Frozen Count Resolution**: Evaluates `resolve_frozen_count` using customer `cache_control` markers `[crates/headroom-proxy/src/compression/live_zone_anthropic.rs:17-20]()`.
2.  **Core Transformation**: Invokes `headroom_core::transforms::compress_anthropic_live_zone` for structural surgery `[crates/headroom-core/src/transforms/live_zone.rs:55-60]()`.
3.  **Auth-Mode Gating**: Normalization steps (such as tool-array sorting and schema key sorting) execute only for `Payg` requests to avoid cache-evasion side effects for `Subscription` users `[crates/headroom-proxy/src/compression/live_zone_anthropic.rs:140-147]()`.

### Live-Zone Processing Code Entity Diagram

```mermaid
graph LR
    subgraph "Proxy Data Plane"
        IN["Inbound Request Body Bytes"] --> RFC["resolve_frozen_count"]
        RFC --> LZD["compress_anthropic_request"]
    end

    subgraph "Core Compression Engine"
        LZD --> CORE["compress_anthropic_live_zone"]
        CORE --> SC["SmartCrusher"]
        CORE --> LC["LogCompressor"]
        CORE --> DC["DiffCompressor"]
        CORE --> SR["SearchCompressor"]
    end

    SC --> MB["Modified Bytes"]
    LC --> MB
    DC --> MB
    SR --> MB
    MB --> FWD["forward_http"]
```
Sources: `[crates/headroom-proxy/src/compression/live_zone_anthropic.rs:149-200]`, `[crates/headroom-core/src/transforms/live_zone.rs:55-60]()`

---

## Cache Stabilization and Normalization

The `cache_stabilization` module encapsulates cache-warmth optimization strategies `[crates/headroom-proxy/src/cache_stabilization/mod.rs:3-23]()`:

*   **Normalization (`tool_def_normalize`)**: PAYG-only routines that sort `tools[]` alphabetically and recursively sort JSON Schema object keys to guarantee deterministic cache keys `[crates/headroom-proxy/src/cache_stabilization/mod.rs:31-43]()`.
*   **Drift Detection (`drift_detector`)**: Computes session-scoped SHA-256 fingerprints over the cache hot zone (system instructions, tools, early messages) to emit telemetry warnings on unexpected structural shifts `[crates/headroom-proxy/src/cache_stabilization/mod.rs:30-36]()`.
*   **Volatile Detection (`volatile_detector`)**: Scans inbound payloads for ISO 8601 timestamps, UUID v4s, and volatile ID fields that cause cache invalidations `[crates/headroom-proxy/src/cache_stabilization/mod.rs:26-29]()`.
*   **Beta Sticky Tracking (`beta_sticky`)**: Session-sticky LRU caching of `anthropic-beta` and `openai-beta` headers to prevent mid-conversation token drops from rotating upstream prefix caches `[crates/headroom-proxy/src/cache_stabilization/mod.rs:57-66]()`.

Sources: `[crates/headroom-proxy/src/cache_stabilization/mod.rs:1-79]`, `[crates/headroom-proxy/src/proxy.rs:19-23]()`

---

## Provider-Specific Pipelines

### AWS Bedrock SigV4 Pipeline
Bedrock routes require AWS SigV4 signing. Credentials are resolved at startup and attached to `AppState` `[crates/headroom-proxy/src/proxy.rs:62-65]()`.
1.  **Envelope Compression**: Parses Bedrock JSON envelopes (`anthropic.claude-*`) and routes them through the live-zone Anthropic compressor `[crates/headroom-proxy/src/bedrock/invoke.rs:5-15]()`.
2.  **Request Signing**: Uses `aws-sigv4` to sign canonical request attributes (`host`, `x-amz-date`, payload hash) prior to transmission `[crates/headroom-proxy/src/bedrock/invoke.rs:17-20]()`. Implemented in `bedrock::invoke` and `bedrock::invoke_streaming` `[crates/headroom-proxy/src/bedrock/invoke.rs]`, `[crates/headroom-proxy/src/bedrock/invoke_streaming.rs]()`.

### Vertex AI ADC Pipeline
Vertex handlers rely on `GcpAdcTokenSource` for dynamic Google Cloud Application Default Credentials resolution `[crates/headroom-proxy/src/proxy.rs:130-136]()`.
1.  **Lazy Resolution**: Token source initialization is deferred until the first downstream bearer token request `[crates/headroom-proxy/src/proxy.rs:133-136]()`.
2.  **Managed Refresh**: Manages token lifetime with background refresh-ahead-of-expiry logic `[crates/headroom-proxy/src/proxy.rs:48-52]()`.

Sources: `[crates/headroom-proxy/src/proxy.rs:52-136]`, `[crates/headroom-proxy/src/bedrock/invoke.rs:1-40]`, `[crates/headroom-proxy/src/bedrock/invoke_streaming.rs:1-45]()`

---

## WebSocket Relay

Headroom supports full-duplex WebSocket proxying for agentic workflows and interactive coding extensions `[crates/headroom-proxy/src/proxy.rs:28-30]()`.

### WebSocket Relay Flow (`ws_handler`)
1.  **Upgrade Interception**: The catch-all router detects the `Upgrade: websocket` HTTP header and branches to `ws_handler` `[crates/headroom-proxy/src/proxy.rs:140-144]()`.
2.  **Upstream Connection**: Establishes a TLS-secured client WebSocket session to the upstream provider via `tokio-tungstenite` `[crates/headroom-proxy/Cargo.toml:26-29]()`.
3.  **Bidirectional Relay**: Copies binary and text frames concurrently between client and upstream sockets with minimal overhead `[crates/headroom-proxy/src/websocket.rs]()`.

Sources: `[crates/headroom-proxy/src/proxy.rs:140-144]`, `[crates/headroom-proxy/src/websocket.rs]()`

---

## Observability and Metrics

The proxy exposes Prometheus metrics via the `/metrics` endpoint `[crates/headroom-proxy/src/lib.rs:21]()`.

### Key Metrics Tracked
*   **Compression Efficiency**: `proxy_compression_ratio_by_strategy` reports token reduction efficiency segmented by strategy name (`smart_crusher`, `log_compressor`, etc.) `[crates/headroom-proxy/src/compression/live_zone_anthropic.rs:58-70]()`.
*   **Cache Drift Telemetry**: Records structural drift events (`cache_drift_observed`) when prefix modifications occur across consecutive conversation turns `[crates/headroom-proxy/src/cache_stabilization/mod.rs:30-36]()`.

Sources: `[crates/headroom-proxy/src/lib.rs:21]`, `[crates/headroom-proxy/src/compression/live_zone_anthropic.rs:58-72]`, `[crates/headroom-proxy/src/cache_stabilization/mod.rs:30-36]()`

---

# Page: Observability: Dashboard, Metrics, and Perf Analyzer

# Observability: Dashboard, Metrics, and Perf Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [docs/assets/pr-screenshots/pr-1369-co2-card.png](docs/assets/pr-screenshots/pr-1369-co2-card.png)
- [docs/content/docs/limitations.mdx](docs/content/docs/limitations.mdx)
- [docs/content/docs/security-model.mdx](docs/content/docs/security-model.mdx)
- [docs/content/docs/vscode-claude-code.mdx](docs/content/docs/vscode-claude-code.mdx)
- [headroom/cli/doctor.py](headroom/cli/doctor.py)
- [headroom/cli/perf.py](headroom/cli/perf.py)
- [headroom/cli/telemetry.py](headroom/cli/telemetry.py)
- [headroom/dashboard/__init__.py](headroom/dashboard/__init__.py)
- [headroom/dashboard/static/alpine.min.js](headroom/dashboard/static/alpine.min.js)
- [headroom/dashboard/static/tailwind.min.js](headroom/dashboard/static/tailwind.min.js)
- [headroom/dashboard/templates/dashboard.html](headroom/dashboard/templates/dashboard.html)
- [headroom/dashboard/templates/settings.html](headroom/dashboard/templates/settings.html)
- [headroom/observability/__init__.py](headroom/observability/__init__.py)
- [headroom/observability/metrics.py](headroom/observability/metrics.py)
- [headroom/perf/analyzer.py](headroom/perf/analyzer.py)
- [headroom/providers/claude/__init__.py](headroom/providers/claude/__init__.py)
- [headroom/providers/claude/runtime.py](headroom/providers/claude/runtime.py)
- [headroom/providers/claude/vscode.py](headroom/providers/claude/vscode.py)
- [headroom/proxy/cost.py](headroom/proxy/cost.py)
- [headroom/proxy/malloc_trim.py](headroom/proxy/malloc_trim.py)
- [headroom/proxy/outcome.py](headroom/proxy/outcome.py)
- [headroom/proxy/prometheus_metrics.py](headroom/proxy/prometheus_metrics.py)
- [headroom/proxy/request_log_redaction_policy.py](headroom/proxy/request_log_redaction_policy.py)
- [headroom/proxy/request_logger.py](headroom/proxy/request_logger.py)
- [headroom/proxy/savings_attribution.py](headroom/proxy/savings_attribution.py)
- [headroom/proxy/savings_tracker.py](headroom/proxy/savings_tracker.py)
- [headroom/proxy/session_affinity.py](headroom/proxy/session_affinity.py)
- [headroom/telemetry/beacon.py](headroom/telemetry/beacon.py)
- [headroom/telemetry/session.py](headroom/telemetry/session.py)
- [tests/test_cli/test_wrap_claude.py](tests/test_cli/test_wrap_claude.py)
- [tests/test_cli/test_wrap_claude_base_url.py](tests/test_cli/test_wrap_claude_base_url.py)
- [tests/test_cli/test_wrap_claude_finally_unbound.py](tests/test_cli/test_wrap_claude_finally_unbound.py)
- [tests/test_cli/test_wrap_claude_vertex_proxy_env.py](tests/test_cli/test_wrap_claude_vertex_proxy_env.py)
- [tests/test_cli/test_wrap_vscode_claude.py](tests/test_cli/test_wrap_vscode_claude.py)
- [tests/test_cli_doctor.py](tests/test_cli_doctor.py)
- [tests/test_cli_perf_format.py](tests/test_cli_perf_format.py)
- [tests/test_cli_proxy_malloc_reexec_guard.py](tests/test_cli_proxy_malloc_reexec_guard.py)
- [tests/test_co2_estimation.py](tests/test_co2_estimation.py)
- [tests/test_dashboard_accessibility.py](tests/test_dashboard_accessibility.py)
- [tests/test_dashboard_cache_lifetime_playwright.py](tests/test_dashboard_cache_lifetime_playwright.py)
- [tests/test_dashboard_cache_net_playwright.py](tests/test_dashboard_cache_net_playwright.py)
- [tests/test_dashboard_cache_ttl_playwright.py](tests/test_dashboard_cache_ttl_playwright.py)
- [tests/test_dashboard_co2_playwright.py](tests/test_dashboard_co2_playwright.py)
- [tests/test_dashboard_poll_guard_playwright.py](tests/test_dashboard_poll_guard_playwright.py)
- [tests/test_dashboard_settings_select_playwright.py](tests/test_dashboard_settings_select_playwright.py)
- [tests/test_dashboard_static_assets.py](tests/test_dashboard_static_assets.py)
- [tests/test_dashboard_static_mime_types.py](tests/test_dashboard_static_mime_types.py)
- [tests/test_extension_attribution.py](tests/test_extension_attribution.py)
- [tests/test_issue_1601_remote_control_gate.py](tests/test_issue_1601_remote_control_gate.py)
- [tests/test_issue_1779_remote_control_gate.py](tests/test_issue_1779_remote_control_gate.py)
- [tests/test_malloc_tuning.py](tests/test_malloc_tuning.py)
- [tests/test_observability_metrics.py](tests/test_observability_metrics.py)
- [tests/test_provider_claude_vscode_config.py](tests/test_provider_claude_vscode_config.py)
- [tests/test_proxy/test_request_logger.py](tests/test_proxy/test_request_logger.py)
- [tests/test_proxy/test_transformations_feed.py](tests/test_proxy/test_transformations_feed.py)
- [tests/test_proxy_cache_ttl_metrics.py](tests/test_proxy_cache_ttl_metrics.py)
- [tests/test_proxy_cors.py](tests/test_proxy_cors.py)
- [tests/test_proxy_dashboard_stats_cache.py](tests/test_proxy_dashboard_stats_cache.py)
- [tests/test_proxy_openai.py](tests/test_proxy_openai.py)
- [tests/test_proxy_project_savings.py](tests/test_proxy_project_savings.py)
- [tests/test_proxy_savings_history.py](tests/test_proxy_savings_history.py)
- [tests/test_proxy_streaming_request_logger.py](tests/test_proxy_streaming_request_logger.py)
- [tests/test_request_log_redaction_policy.py](tests/test_request_log_redaction_policy.py)
- [tests/test_request_outcome.py](tests/test_request_outcome.py)
- [tests/test_savings_ledger_before_forwarded.py](tests/test_savings_ledger_before_forwarded.py)
- [tests/test_savings_tracker_zero_price.py](tests/test_savings_tracker_zero_price.py)
- [tests/test_session_affinity.py](tests/test_session_affinity.py)
- [tests/test_telemetry_warning.py](tests/test_telemetry_warning.py)
- [tests/test_turn_hooks.py](tests/test_turn_hooks.py)

</details>



This page documents the Headroom observability stack, which provides real-time and historical visibility into proxy performance, token savings, and system health. The stack consists of durable persistence via `SavingsTracker`, Prometheus-compatible metrics through `PrometheusMetrics`, a web-based dashboard, and the `headroom perf` CLI log analyzer.

## System Architecture

The observability system follows a collection, persistence, and exposition pattern. Metrics are gathered in-memory during the request lifecycle, persisted to disk for durability across restarts, and exposed via HTTP endpoints for the dashboard and external scrapers.

### Observability Data Flow

```mermaid
graph TD
    subgraph "Request Lifecycle"
        RequestOutcome["RequestOutcome (headroom/proxy/outcome.py)"] --> PrometheusMetrics["PrometheusMetrics (headroom/proxy/prometheus_metrics.py)"]
        PrometheusMetrics --> SavingsTracker["SavingsTracker (headroom/proxy/savings_tracker.py)"]
    end

    subgraph "Persistence"
        SavingsTracker --> ProxySavingsFile[("proxy_savings.json")]
    end

    subgraph "Exposition"
        PrometheusMetrics --> StatsEndpoint["/stats Endpoint"]
        PrometheusMetrics --> MetricsEndpoint["/metrics Endpoint"]
        ProxySavingsFile --> StatsHistoryEndpoint["/stats-history Endpoint"]
    end

    subgraph "Visualization"
        StatsEndpoint & StatsHistoryEndpoint --> WebDashboard["Web Dashboard (headroom/dashboard/templates/dashboard.html)"]
        ProxyLogFile["proxy.log"] --> PerfCLI["headroom perf (headroom/perf/analyzer.py)"]
    end

    subgraph "Telemetry"
        StatsEndpoint --> TelemetryCollector["TelemetryCollector"]
        TelemetryCollector --> Beacon["Aggregate Beacon (headroom/telemetry/beacon.py)"]
    end
```
**Title: Observability Data Flow to Code Entities**
Sources: [headroom/proxy/prometheus_metrics.py:117-157](), [headroom/proxy/savings_tracker.py:1-6](), [headroom/proxy/outcome.py:45-56](), [headroom/perf/analyzer.py:27-42](), [headroom/telemetry/beacon.py:1-14]()

## Metrics Collection: PrometheusMetrics

The `PrometheusMetrics` class [headroom/proxy/prometheus_metrics.py:117-126]() is the central repository for in-memory counters and gauges. It tracks request counts, token usage, latency, and provider-specific cache statistics.

### Request Outcomes
To ensure consistency across provider handlers (Anthropic, OpenAI, Gemini, etc.), all request data is unified into a `RequestOutcome` dataclass [headroom/proxy/outcome.py:45-56]() before being recorded. This object acts as the single source of truth for downstream effects, including Prometheus counters, cost tracking, and logging.

### Key Metrics Tracked
*   **Token Usage:** `tokens_input_total`, `tokens_output_total`, and `tokens_saved_total`.
*   **Active Savings:** `attempted_input_tokens_total` tracks the denominator for active compression ratio — the fraction of compressible tokens actually saved [headroom/proxy/prometheus_metrics.py:130-145]().
*   **Timing:** Tracks latency, overhead, and Time To First Byte (TTFB).
*   **WebSocket (Codex):** Specific tracking for Codex WebSocket units, modifications, and token savings [tests/test_proxy_dashboard_stats_cache.py:94-116]().

### Cache Economics
Headroom calculates dollar savings using provider-aware multipliers [headroom/proxy/cost.py:112-133](). `build_session_summary` aggregates these values for the dashboard by identifying the most-used model for a provider and applying the correct pricing rule [headroom/proxy/cost.py:172-179]().

Sources: [headroom/proxy/prometheus_metrics.py:117-157](), [headroom/proxy/cost.py:112-179](), [headroom/proxy/outcome.py:45-136]()

## Durable Persistence: SavingsTracker

The `SavingsTracker` class ensures that compression stats survive proxy restarts by persisting them to a JSON file (`proxy_savings.json`) [headroom/proxy/savings_tracker.py:1-70]().

### Data Structure and Retention
The tracker maintains three primary data segments:
1.  **Lifetime:** Cumulative totals since the first run, including total requests and dollar savings.
2.  **History:** Time-series buckets for chart rendering.
3.  **Display Session:** A sliding window of recent requests for the dashboard live feed.

Retention is managed via `max_history_points` (default 5000) and `max_history_age_days` (default 365) [headroom/proxy/savings_tracker.py:86-88]().

Sources: [headroom/proxy/savings_tracker.py:1-90](), [tests/test_proxy_savings_history.py:96-180]()

## Web Dashboard

The dashboard is built with Tailwind CSS, HTMX, and Alpine.js, served directly from the proxy [headroom/dashboard/templates/dashboard.html:1-9]().

### Components
*   **View Modes:** Users toggle between `Session`, `Lifetime`, and `Historical` views [tests/test_proxy_dashboard_stats_cache.py:186]().
*   **Live Feed:** Displays individual request cards showing before/after token counts and applied transforms [headroom/dashboard/templates/dashboard.html:69-87]().
*   **Theme Support:** Supports light and dark modes, persisting the choice in `localStorage` [headroom/dashboard/templates/dashboard.html:10-19]().

### Data Exposition Endpoints
*   **`/stats`**: Returns current session metrics. Supports `?cached=1` to reuse a short-TTL snapshot (5 seconds) to reduce processing overhead [tests/test_proxy_dashboard_stats_cache.py:31-78]().
*   **`/stats-history`**: Returns historical buckets from `SavingsTracker`.
*   **`/stats/reset`**: Clears runtime proxy counters [tests/test_proxy_dashboard_stats_cache.py:119-170]().

Sources: [headroom/dashboard/templates/dashboard.html:1-124](), [tests/test_proxy_dashboard_stats_cache.py:31-174]()

## Performance Analyzer (CLI)

The `headroom perf` command analyzes proxy logs offline. It parses `PERF` and `STAGE_TIMINGS` log lines from worker and per-port log files (`~/.headroom/logs/`) to generate reports [headroom/perf/analyzer.py:1-42]().

### Log Parsing Logic
The analyzer uses regular expressions to extract structured data:
*   `_PERF_RE`: Extracts request ID, model, token counts, and transforms [headroom/perf/analyzer.py:39-41]().
*   `_TRANSFORM_RE`: Measures effectiveness of specific compressors [headroom/perf/analyzer.py:47-49]().
*   `_STAGE_TIMINGS_RE`: Parses JSON blobs containing fine-grained pipeline stage timing [headroom/perf/analyzer.py:64-66]().

### Cache-Aware Pricing
The analyzer uses `litellm` via `_get_list_price()` to calculate dollar savings, accounting for prompt caching by valuing saved tokens at `cache_read` price [headroom/perf/analyzer.py:76-92]().

Sources: [headroom/perf/analyzer.py:1-92](), [tests/test_cli_perf_format.py:32-169]()

## System Diagnostics: headroom doctor

The `headroom doctor` command diagnoses silent configuration failures where clients bypass the proxy or run stale code [headroom/cli/doctor.py:1-10]().

### Checks Performed
1.  **Proxy Liveness:** Probes `/livez` to verify proxy reachability, reporting uptime and version [headroom/cli/doctor.py:109-125]().
2.  **Version Drift:** Compares the running proxy version against the installed package [tests/test_cli_doctor.py:103-134]().
3.  **Agent Routing:** Inspects configuration files (e.g., `~/.claude/settings.json`) to verify environment variables route traffic through the correct port [tests/test_cli_doctor.py:136-187]().
4.  **Readiness Probes:** Validates `/readyz` component status including compressors like `kompress` [tests/test_cli_doctor.py:51-81]().

### Diagnostic Class and Function Mapping

```mermaid
classDiagram
    class CheckResult {
        +name: str
        +status: str
        +summary: str
        +hint: str
    }
    class DoctorModule {
        +check_proxy_liveness(livez, base_url) CheckResult
        +check_proxy_readiness(livez, readyz, base_url) CheckResult
        +check_version_drift(livez, installed_version) CheckResult
        +note_live_proxy_elsewhere(check, live_port) CheckResult
    }
    class PerfReport {
        +perf_records: list
        +transform_records: list
        +log_files_read: int
    }
    class PerfAnalyzerModule {
        +_parse_kv(kv_str) dict
        +build_perf_summary(report) dict
        +build_overhead_summary(report) dict
    }

    DoctorModule --> CheckResult : produces
    PerfAnalyzerModule --> PerfReport : outputs
```
**Title: Diagnostic and Perf Analyzer Code Entities**
Sources: [headroom/cli/doctor.py:71-125](), [tests/test_cli_doctor.py:103-134](), [headroom/perf/analyzer.py:131-165](), [tests/test_cli_perf_format.py:32-104]()

## Endpoints Summary

| Endpoint | Function | Access |
| :--- | :--- | :--- |
| `/stats` | Returns current in-memory metrics as JSON [tests/test_proxy_dashboard_stats_cache.py:74-78]() | Public |
| `/stats-history` | Returns historical buckets from `SavingsTracker` | Public |
| `/metrics` | Prometheus-formatted text for scraping [headroom/proxy/prometheus_metrics.py:92-108]() | Public |
| `/livez` | Health probe (uptime, version) [tests/test_cli_doctor.py:34-40]() | Public |
| `/debug/*` | Task and memory introspection | **Loopback Only** |

### Security: Loopback Guard
Sensitive debug and management endpoints are protected by loopback verification to prevent DNS rebinding attacks.

Sources: [headroom/proxy/prometheus_metrics.py:92-108](), [tests/test_cli_doctor.py:34-40](), [tests/test_proxy_dashboard_stats_cache.py:74-78]()

---

# Page: Compression Pipeline

# Compression Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/cache/__init__.py](headroom/cache/__init__.py)
- [headroom/cache/base.py](headroom/cache/base.py)
- [headroom/compress.py](headroom/compress.py)
- [headroom/config.py](headroom/config.py)
- [headroom/models/__init__.py](headroom/models/__init__.py)
- [headroom/providers/__init__.py](headroom/providers/__init__.py)
- [headroom/transforms/__init__.py](headroom/transforms/__init__.py)
- [headroom/transforms/anchor_selector.py](headroom/transforms/anchor_selector.py)
- [headroom/transforms/content_detector.py](headroom/transforms/content_detector.py)
- [headroom/transforms/content_router.py](headroom/transforms/content_router.py)
- [headroom/transforms/pipeline.py](headroom/transforms/pipeline.py)
- [tests/test_compress_api.py](tests/test_compress_api.py)
- [tests/test_compression_safety_rails.py](tests/test_compression_safety_rails.py)
- [tests/test_content_router_exclude_tools.py](tests/test_content_router_exclude_tools.py)
- [tests/test_transforms/test_content_router.py](tests/test_transforms/test_content_router.py)
- [tests/test_transforms_content_detection.py](tests/test_transforms_content_detection.py)
- [tests/test_transforms_content_router.py](tests/test_transforms_content_router.py)
- [tests/test_transforms_package.py](tests/test_transforms_package.py)

</details>



The Headroom Compression Pipeline is a multi-stage transformation engine designed to reduce token consumption while preserving the semantic integrity of LLM conversations. It operates by analyzing message content, detecting its structural type, and routing it to specialized compressors optimized for that specific data format.

The pipeline is primarily orchestrated by the `TransformPipeline` class [headroom/transforms/pipeline.py:105-118](), which sequences transformations such as prefix stabilization, tool interception, and content-aware routing.

## Pipeline Orchestration

The `TransformPipeline` manages the execution flow of multiple `Transform` objects [headroom/transforms/pipeline.py:105-118](). It initializes the default suite of compressors and handles the lifecycle of a compression request via `TransformPipeline.apply()` [headroom/transforms/pipeline.py:105-118]().

### Transformation Sequence
1. **Tool-result Interceptors**: Optional stage running via `ToolResultInterceptorTransform` to shrink content such as `ast-grep` outlines before downstream compressors execute [headroom/transforms/pipeline.py:162-167]().
2. **Cache Aligner**: Stabilizes the "Frozen Prefix" via `CacheAligner` by normalizing dynamic content to maximize provider-side KV cache hit rates [headroom/transforms/pipeline.py:169-171]().
3. **Content Router**: The primary dispatching engine (`ContentRouter`) that analyzes content types and delegates to specialized compressors [headroom/transforms/pipeline.py:105-118]().

### Circuit Breaker
The `TransformPipeline` implements a safety-net circuit breaker pattern [headroom/transforms/pipeline.py:142-151](). After a configurable number of consecutive failures (`HEADROOM_PIPELINE_BREAKER_THRESHOLD`), the pipeline passes messages through untouched for a cooldown period (`HEADROOM_PIPELINE_BREAKER_COOLDOWN_S`) instead of re-running failing transforms on every request [headroom/transforms/pipeline.py:142-151]().

For details and deep dives into the pipeline, circuit breakers, and compressor registry, see [TransformPipeline and ContentRouter](#3.1).

Sources: [headroom/transforms/pipeline.py:105-171]()

## Content Detection and Routing

The `ContentRouter` is the intelligent routing engine of the pipeline. It uses a multi-stage detection process to classify content using both Rust-based native inspection and Python regex fallbacks [headroom/transforms/content_router.py:77-89]().

### Detection Logic & Content Types
The router classifies content into several categories defined by `ContentType` [headroom/transforms/content_detector.py:27-39]():
* **JSON Arrays**: Routed to `SmartCrusher` [headroom/transforms/content_router.py:9]()
* **Source Code**: Routed to `CodeAwareCompressor` [headroom/transforms/content_router.py:8]()
* **Search Results**: Routed to `SearchCompressor` [headroom/transforms/content_router.py:10]()
* **Build/Test Logs**: Routed to `LogCompressor` [headroom/transforms/content_router.py:11]()
* **Unified Diffs**: Routed to `DiffCompressor` [headroom/transforms/content_detector.py:34]()
* **Plain Text / ML Prose**: Routed to `Kompress` [headroom/transforms/content_router.py:12-13]()

### System Entity Mapping: Detection to Code
The following diagram illustrates how natural language structures map to concrete code entities during content routing.

Title: Content Routing Logic
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Message Content"]
        JSON["JSON Data Structures"]
        Code["Source Code"]
        Logs["Build/Test Logs"]
        Diffs["Unified Diffs"]
        Prose["Plain Text / Prose"]
    end

    subgraph "Code Entity Space"
        CR_compress["ContentRouter.compress()"]
        CD_detect["_detect_content()"]
        SC_crusher["SmartCrusher"]
        CAC_compressor["CodeAwareCompressor"]
        LC_compressor["LogCompressor"]
        DC_compressor["DiffCompressor"]
        KC_compressor["KompressCompressor"]
    end

    Input --> CR_compress
    CR_compress --> CD_detect
    CD_detect -- "ContentType.JSON_ARRAY" --> SC_crusher
    CD_detect -- "ContentType.SOURCE_CODE" --> CAC_compressor
    CD_detect -- "ContentType.BUILD_OUTPUT" --> LC_compressor
    CD_detect -- "ContentType.GIT_DIFF" --> DC_compressor
    CD_detect -- "ContentType.PLAIN_TEXT" --> KC_compressor
```
Sources: [headroom/transforms/content_router.py:7-20](), [headroom/transforms/content_router.py:77-89](), [headroom/transforms/content_detector.py:27-39]()

## SmartCrusher: JSON Array Compression

`SmartCrusher` is a specialized compressor for large JSON arrays commonly found in tool outputs. It balances token reduction with information preservation.

### Core Mechanisms
* **Lossless vs. Lossy Paths**: Converts structured payloads or drops low-relevance array items based on configuration [headroom/config.py:107-148]().
* **Relevance Scoring**: Uses `RelevanceScorerConfig` supporting BM25 or Hybrid embeddings to rank data importance [headroom/config.py:107-148]().
* **Anchor Allocation**: Uses `AnchorConfig` to preserve boundary positions (front, middle, back anchors) based on data patterns [headroom/config.py:150-180]().

For details, see [SmartCrusher: JSON Array Compression](#3.2).

Sources: [headroom/config.py:107-180](), [headroom/transforms/content_router.py:9]()

## Specialized Compressors

Headroom provides a suite of content-type-specific compressors managed via the `CompressorRegistry` [headroom/transforms/content_router.py:75-80]():
* **Kompress**: ML-based prose compression [headroom/transforms/content_router.py:12-13]().
* **CodeCompressor**: AST-aware source code pruner using `tree-sitter` [headroom/transforms/content_router.py:8]().
* **LogCompressor & SearchCompressor**: Extract critical error traces and grep/ripgrep matches [headroom/transforms/content_router.py:10-11]().
* **DiffCompressor, HTML/Tabular Extractors**: Handle structured git diffs, web pages, and tabular dumps [headroom/transforms/content_detector.py:34-36]().

For details, see [Specialized Compressors](#3.3).

Sources: [headroom/transforms/content_router.py:7-13](), [headroom/transforms/content_detector.py:27-39]()

## CacheAligner and Prefix Stability

The `CacheAligner` maximizes provider-side KV cache hit rates by stabilizing the frozen prefix [headroom/config.py:31-60]().

### Key Capabilities
* **Dynamic Content Detection**: Integrates `CacheAlignerConfig` and `DynamicContentDetector` to identify dates, UUIDs, API keys, and timestamps [headroom/config.py:31-60]().
* **Dynamic Tail Separation**: Shifts unstable values past a `dynamic_tail_separator` [headroom/config.py:101-103]().
* **Whitespace Normalization**: Collapses blank lines and normalizes indentation without altering semantic meaning [headroom/config.py:97-99]().

For details, see [CacheAligner and Prefix Stability](#3.4).

Sources: [headroom/config.py:31-103]()

## CCR: Compress-Cache-Retrieve

The Compress-Cache-Retrieve (CCR) architecture enables reversible lossy compression by stashing original payloads and injecting retrieval markers into the prompt [headroom/transforms/content_router.py:129-154]().

### The CCR Lifecycle
1. **Marker Generation**: Compressors output placeholders containing cryptographic hashes of the pruned content (`<<ccr:HASH>>`) [headroom/transforms/content_router.py:129-138]().
2. **Re-compression Guard**: `_is_already_compressed()` verifies text payloads to prevent recursive hashing and data loss [headroom/transforms/content_router.py:141-154]().
3. **Retrieval Store**: Backends store original payloads for dynamic re-fetching via MCP tools or response handlers.

### System Entity Mapping: CCR Flow
The following diagram bridges the conceptual CCR lifecycle with its corresponding codebase symbols and classes.

Title: CCR Architecture Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        Dropped["'Dropped rows' message"]
        ToolCall["'Retrieve more' request"]
    end

    subgraph "Code Entity Space"
        SC_crusher["SmartCrusher.crush()"]
        CS_store["CompressionStore"]
        PM_parser["parse_message_to_blocks()"]
        CRM_regex["CCR_RETRIEVAL_MARKER_RE"]
        CR_router["ContentRouter._is_already_compressed()"]
    end

    SC_crusher -- "Injects Marker" --> Dropped
    SC_crusher -- "Saves Original" --> CS_store
    Dropped --> PM_parser
    PM_parser -- "Identifies Marker" --> CRM_regex
    CRM_regex -- "Prevents Re-compression" --> CR_router
    ToolCall -- "Queries Hash" --> CS_store
```
Sources: [headroom/transforms/content_router.py:129-154](), [headroom/parser.py:62]()

For details, see [CCR: Compress-Cache-Retrieve](#3.5).

## Python-Rust Bridge (headroom-core and headroom-py)

Heavy compression algorithms, token estimators, and parsers are implemented in Rust within `crates/headroom-core` and exposed to Python via PyO3 bindings in `headroom-py` [headroom/transforms/anchor_selector.py:3-6](). 

For details on GIL release patterns, offloads, and parity tests, see [Python-Rust Bridge (headroom-core and headroom-py)](#3.6).

Sources: [headroom/transforms/anchor_selector.py:3-6]()

---

# Page: TransformPipeline and ContentRouter

# TransformPipeline and ContentRouter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/headroom-core/src/compression_policy.rs](crates/headroom-core/src/compression_policy.rs)
- [headroom/cache/compression_cache.py](headroom/cache/compression_cache.py)
- [headroom/compress.py](headroom/compress.py)
- [headroom/config.py](headroom/config.py)
- [headroom/transforms/compression_policy.py](headroom/transforms/compression_policy.py)
- [headroom/transforms/compression_units.py](headroom/transforms/compression_units.py)
- [headroom/transforms/compressor_registry.py](headroom/transforms/compressor_registry.py)
- [headroom/transforms/content_detector.py](headroom/transforms/content_detector.py)
- [headroom/transforms/content_router.py](headroom/transforms/content_router.py)
- [headroom/transforms/pipeline.py](headroom/transforms/pipeline.py)
- [headroom/transforms/read_maturation.py](headroom/transforms/read_maturation.py)
- [tests/test_builtin_compressor_adapters.py](tests/test_builtin_compressor_adapters.py)
- [tests/test_cache_ttl_preserved.py](tests/test_cache_ttl_preserved.py)
- [tests/test_code_aware_regressions.py](tests/test_code_aware_regressions.py)
- [tests/test_compress_api.py](tests/test_compress_api.py)
- [tests/test_compression_batches.py](tests/test_compression_batches.py)
- [tests/test_compression_cache.py](tests/test_compression_cache.py)
- [tests/test_compression_policy.py](tests/test_compression_policy.py)
- [tests/test_compression_safety_rails.py](tests/test_compression_safety_rails.py)
- [tests/test_compression_units.py](tests/test_compression_units.py)
- [tests/test_compressor_registry.py](tests/test_compressor_registry.py)
- [tests/test_compressor_selection.py](tests/test_compressor_selection.py)
- [tests/test_content_router_exclude_tools.py](tests/test_content_router_exclude_tools.py)
- [tests/test_content_router_token_units.py](tests/test_content_router_token_units.py)
- [tests/test_live/test_live_maturation.py](tests/test_live/test_live_maturation.py)
- [tests/test_netcost_gate.py](tests/test_netcost_gate.py)
- [tests/test_netcost_suffix_image_tokens.py](tests/test_netcost_suffix_image_tokens.py)
- [tests/test_openai_chat_turn_hooks.py](tests/test_openai_chat_turn_hooks.py)
- [tests/test_openai_codex_ws_timings.py](tests/test_openai_codex_ws_timings.py)
- [tests/test_openai_responses_compression_units.py](tests/test_openai_responses_compression_units.py)
- [tests/test_openai_responses_context_compaction.py](tests/test_openai_responses_context_compaction.py)
- [tests/test_openai_responses_read_protection.py](tests/test_openai_responses_read_protection.py)
- [tests/test_openai_responses_t3_replay_regression.py](tests/test_openai_responses_t3_replay_regression.py)
- [tests/test_read_maturation.py](tests/test_read_maturation.py)
- [tests/test_read_maturation_handler_nobust.py](tests/test_read_maturation_handler_nobust.py)
- [tests/test_router_registry_dispatch.py](tests/test_router_registry_dispatch.py)
- [tests/test_router_registry_smartcrusher.py](tests/test_router_registry_smartcrusher.py)
- [tests/test_token_headroom_mode.py](tests/test_token_headroom_mode.py)
- [tests/test_transforms/test_content_router.py](tests/test_transforms/test_content_router.py)
- [tests/test_transforms_content_detection.py](tests/test_transforms_content_detection.py)
- [tests/test_transforms_content_router.py](tests/test_transforms_content_router.py)

</details>



The purpose and scope of this page is to detail the architecture and implementation of Headroom's central transformation orchestration engine (`TransformPipeline`) and its primary intelligence layer (`ContentRouter`). This covers how content is routed across multi-stage detection backends, how the `CompressionCache` prevents redundant work, how the circuit-breaker pattern protects the hot path from cascading failures, and how the net-cost gate policy ensures compression yields positive ROI relative to provider-side KV cache invalidation costs.

Sources: [headroom/transforms/pipeline.py:105-118](), [headroom/transforms/content_router.py:1-21](), [headroom/cache/compression_cache.py:1-5]()

## TransformPipeline

The `TransformPipeline` class orchestrates multiple transforms in a specific sequence to optimize conversation history while maintaining cache stability in the Live Zone [headroom/transforms/pipeline.py:105-118]().

### Execution Sequence
1. **Tool-result Interceptors**: Runs tool-result transformations (such as `ast-grep` outlines) early so downstream compressors operate on already-shrunk content [headroom/transforms/pipeline.py:158-166]().
2. **CacheAligner**: Normalizes system prompts and detects dynamic parameters (timestamps, UUIDs) to stabilize the Frozen Prefix [headroom/transforms/pipeline.py:168-170]().
3. **ContentRouter**: Dispatches text blocks, JSON arrays, search results, build logs, and source code to specialized compressors [headroom/transforms/pipeline.py:109-113]().

### Circuit-Breaker Pattern
To prevent cascading proxy failures, the pipeline implements a thread-safe circuit breaker [headroom/transforms/pipeline.py:142-151](). If transformation fails consecutively past `HEADROOM_PIPELINE_BREAKER_THRESHOLD` (default: 3), the breaker opens for a cooldown window defined by `HEADROOM_PIPELINE_BREAKER_COOLDOWN_S` (default: 60.0s), bypassing transforms to ensure the proxy remains responsive [headroom/transforms/pipeline.py:142-151]().

### Data Flow Diagram: Pipeline Execution and Breaker

```mermaid
graph TD
    subgraph "TransformPipeline.apply()"
        A["Input Messages"] --> B["threading.Lock Check"]
        B -- "Breaker Open" --> C["Passthrough Verbatim"]
        B -- "Breaker Closed" --> D["ToolResultInterceptorTransform"]
        D --> E["CacheAligner.apply()"]
        E --> F["ContentRouter.apply()"]
        F --> G["CompressionCache Integration"]
        G --> H["Output Transformed Messages"]
    end

    subgraph "Circuit Breaker State Machine"
        F -- "Exception Caught" --> I["_breaker_failures++"]
        I -- "Exceeds Threshold" --> J["Set _breaker_open_until Timestamp"]
        J --> C
    end
```
Sources: [headroom/transforms/pipeline.py:105-151](), [headroom/transforms/pipeline.py:152-171]()

## ContentRouter and Multi-Stage Detection

The `ContentRouter` analyzes raw content, splits mixed content into sections, routes each section to its designated compressor, and reassembles the result [headroom/transforms/content_router.py:1-20]().

### Detection Backends
Content detection utilizes a multi-stage approach via `_detect_content`:
* **Rust Native**: Delegates to `headroom._core.detect_content_type` using Magika and `unidiff` [tests/test_transforms_content_router.py:126-156]().
* **Python Fallback**: Regex-based heuristic detection (`_try_detect_search`, `_try_detect_log`, etc.) used when native acceleration is bypassed or unavailable [headroom/transforms/content_router.py:81-89]().

### Routing Strategy Matrix

| Content Type | Compression Strategy | Target Compressor |
| :--- | :--- | :--- |
| `JSON_ARRAY` | `SMART_CRUSHER` | `SmartCrusher` (Registry-dispatched) [tests/test_router_registry_dispatch.py:13-20]() |
| `SOURCE_CODE` | `CODE_AWARE` | `CodeAwareCompressor` [headroom/transforms/content_router.py:8]() |
| `SEARCH_RESULTS` | `SEARCH` | `SearchCompressor` [tests/test_router_registry_dispatch.py:105-119]() |
| `BUILD_OUTPUT` | `LOG` | `LogCompressor` [tests/test_router_registry_dispatch.py:121-132]() |
| `PLAIN_TEXT` | `KOMPRESS` | `Kompress` / ML Prose Compressor [headroom/transforms/content_router.py:12-13]() |

Sources: [headroom/transforms/content_router.py:1-20](), [headroom/transforms/content_detector.py:27-39](), [tests/test_transforms_content_router.py:126-156]()

## Compressor Registry and Net-Cost Gate Policy

Compressors are decoupled from the router via `CompressorRegistry`, which manages registration and dispatch [headroom/transforms/compressor_registry.py:1-80]().

### Net-Cost Gate Policy
To prevent cache-busting penalties from erasing token savings, the `ContentRouter` consults the net-cost gate policy [headroom/transforms/compression_policy.py:1-5](). 
* **Cache Economics**: Multipliers for cache writes scale with time-to-live (`cache_write_multiplier_for_ttl`), whereas cache reads are discounted at 0.1x raw input tokens [headroom/transforms/compression_policy.py:67-88]().
* **Net Mutation Gain**: `net_mutation_gain()` evaluates token deltas against suffix length and persistence probability ($p_{\text{alive}}$) to determine if compression is economically viable [headroom/transforms/compression_policy.py:148-157]().

Sources: [headroom/transforms/compression_policy.py:1-157](), [tests/test_netcost_gate.py:52-74]()

## CompressionCache

The `CompressionCache` provides thread-safe, content-addressed LRU caching to eliminate redundant compression passes across multi-turn sessions [headroom/cache/compression_cache.py:1-5]().

### Key Mechanisms
* **Thread Safety**: Guarded by a reentrant lock (`threading.RLock`) to safely handle concurrent asynchronous requests from agent backgrounds [headroom/cache/compression_cache.py:112-125]().
* **LRU Eviction**: Built on `collections.OrderedDict` to evict the oldest entries once `max_entries` is exceeded [headroom/cache/compression_cache.py:105-110]().
* **Stable Tracking**: `_stable_hashes` tracks inputs verified to be uncompressible, avoiding repetitive analysis [headroom/cache/compression_cache.py:127-146]().

Sources: [headroom/cache/compression_cache.py:1-162]()

## Architectural Mapping: Natural Language to Code Entity Space

The following diagrams bridge high-level system functions to their concrete class and module definitions in the codebase.

### Diagram: Pipeline and Router Orchestration Map
```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Pipeline Execution"
        NL_REQ["Incoming LLM Conversation Request"] --> NL_PIPE["Pipeline Orchestration"]
        NL_PIPE --> NL_ROUTE["Content-Aware Routing & Detection"]
    end

    subgraph "CodeEntitySpace: Python & Rust Modules"
        NL_REQ --> PIPE_CLS["TransformPipeline class in headroom/transforms/pipeline.py:105"]
        PIPE_CLS --> ALIGN_CLS["CacheAligner class in headroom/transforms/cache_aligner.py"]
        PIPE_CLS --> ROUTER_CLS["ContentRouter class in headroom/transforms/content_router.py:3"]
        ROUTER_CLS --> DETECT_FN["_detect_content() in headroom/transforms/content_router.py"]
        DETECT_FN --> RUST_CORE["headroom._core.detect_content_type()"]
    end
```
Sources: [headroom/transforms/pipeline.py:105-171](), [headroom/transforms/content_router.py:1-105]()

### Diagram: Compression Registry and Caching Topology
```mermaid
classDiagram
    class TransformPipeline {
        +HeadroomConfig config
        +list[Transform] transforms
        +apply(messages, tokenizer)
        -_build_default_transforms()
    }
    class ContentRouter {
        +ContentRouterConfig config
        +apply(messages, tokenizer)
        +compress(content, **kwargs)
        -_detect_content(content)
    }
    class CompressorRegistry {
        +register(name, descriptor)
        +get_compressor(name)
        +compress(name, input)
    }
    class CompressionCache {
        +int max_entries
        +get_compressed(hash)
        +put(hash, compressed, saved, strategy)
        +clear()
    }

    TransformPipeline --> ContentRouter : "orchestrates"
    ContentRouter --> CompressorRegistry : "dispatches strategy"
    ContentRouter --> CompressionCache : "content-addressable lookup"
    CompressorRegistry --> SmartCrusher : "invokes JSON crushing"
    CompressorRegistry --> LogCompressor : "invokes build logs"
```
Sources: [headroom/transforms/pipeline.py:105-141](), [headroom/transforms/content_router.py:1-33](), [headroom/cache/compression_cache.py:105-162](), [headroom/transforms/compressor_registry.py:1-80]()

---

# Page: SmartCrusher: JSON Array Compression

# SmartCrusher: JSON Array Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RUST_DEV.md](RUST_DEV.md)
- [crates/headroom-core/src/ccr/backends/in_memory.rs](crates/headroom-core/src/ccr/backends/in_memory.rs)
- [crates/headroom-core/src/ccr/backends/mod.rs](crates/headroom-core/src/ccr/backends/mod.rs)
- [crates/headroom-core/src/ccr/backends/redis.rs](crates/headroom-core/src/ccr/backends/redis.rs)
- [crates/headroom-core/src/ccr/backends/sqlite.rs](crates/headroom-core/src/ccr/backends/sqlite.rs)
- [crates/headroom-core/src/ccr/mod.rs](crates/headroom-core/src/ccr/mod.rs)
- [crates/headroom-core/src/transforms/anchor_selector.rs](crates/headroom-core/src/transforms/anchor_selector.rs)
- [crates/headroom-core/src/transforms/smart_crusher/analyzer.rs](crates/headroom-core/src/transforms/smart_crusher/analyzer.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/classifier.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/classifier.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/walker.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/walker.rs)
- [crates/headroom-core/src/transforms/smart_crusher/config.rs](crates/headroom-core/src/transforms/smart_crusher/config.rs)
- [crates/headroom-core/src/transforms/smart_crusher/crusher.rs](crates/headroom-core/src/transforms/smart_crusher/crusher.rs)
- [crates/headroom-core/src/transforms/smart_crusher/crushers.rs](crates/headroom-core/src/transforms/smart_crusher/crushers.rs)
- [crates/headroom-core/src/transforms/smart_crusher/mod.rs](crates/headroom-core/src/transforms/smart_crusher/mod.rs)
- [crates/headroom-core/src/transforms/smart_crusher/orchestration.rs](crates/headroom-core/src/transforms/smart_crusher/orchestration.rs)
- [crates/headroom-core/src/transforms/smart_crusher/planning.rs](crates/headroom-core/src/transforms/smart_crusher/planning.rs)
- [crates/headroom-core/src/transforms/smart_crusher/stats_math.rs](crates/headroom-core/src/transforms/smart_crusher/stats_math.rs)
- [crates/headroom-core/tests/ccr_backends.rs](crates/headroom-core/tests/ccr_backends.rs)
- [crates/headroom-core/tests/live_zone_ccr.rs](crates/headroom-core/tests/live_zone_ccr.rs)
- [crates/headroom-parity/examples/diff_fixture.rs](crates/headroom-parity/examples/diff_fixture.rs)
- [crates/headroom-py/src/lib.rs](crates/headroom-py/src/lib.rs)
- [headroom/compression/handlers/code_handler.py](headroom/compression/handlers/code_handler.py)
- [headroom/compression/handlers/json_handler.py](headroom/compression/handlers/json_handler.py)
- [headroom/transforms/smart_crusher.py](headroom/transforms/smart_crusher.py)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/test_compression/test_code_handler.py](tests/test_compression/test_code_handler.py)
- [tests/test_compression/test_json_handler.py](tests/test_compression/test_json_handler.py)
- [tests/test_content_router_compact_json.py](tests/test_content_router_compact_json.py)
- [tests/test_lossless_then_lossy.py](tests/test_lossless_then_lossy.py)
- [tests/test_smart_crusher_toin_attachment.py](tests/test_smart_crusher_toin_attachment.py)
- [tests/test_transforms/test_smart_crusher_bugs.py](tests/test_transforms/test_smart_crusher_bugs.py)
- [tests/test_transforms/test_smart_crusher_ccr_roundtrip.py](tests/test_transforms/test_smart_crusher_ccr_roundtrip.py)
- [tests/test_transforms/test_text_crusher_routing.py](tests/test_transforms/test_text_crusher_routing.py)

</details>



SmartCrusher is a specialized compression engine designed to handle large JSON arrays, commonly found in tool outputs (e.g., database query results, file listings, or log exports). It employs a hybrid strategy that combines **lossless compaction** (reformatting data into denser representations) and **lossy row-dropping** (sampling the most relevant items while preserving structural context) [headroom/transforms/smart_crusher.py:1-42]().

The implementation is primarily written in Rust within `crates/headroom-core` for performance and safety, and exposed to the Python-based proxy via PyO3 bindings in `headroom._core` [headroom/transforms/smart_crusher.py:1-19]().

### Purpose and Scope
SmartCrusher operates on the principle of information preservation over aggressive compression [crates/headroom-core/src/transforms/smart_crusher/mod.rs:1-11](). When an array is processed, it follows a multi-stage dispatch:
1. **Lossless Path**: Attempts to compact the input into a smaller inline form (e.g., CSV+schema). If the savings ratio meets the `lossless_min_savings_ratio` (default `0.15`), it returns the compacted string [crates/headroom-core/src/transforms/smart_crusher/config.rs:52-67](), [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:77-105]().
2. **Lossy Path**: If lossless compaction is insufficient or disabled, it drops rows based on relevance scoring and anchor allocation. The full original data is offloaded to the **CCR (Compress-Cache-Retrieve)** store, and a retrieval marker is injected into the prompt [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:77-105](), [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:118-140]().

Sources: [headroom/transforms/smart_crusher.py:1-42](), [crates/headroom-core/src/transforms/smart_crusher/mod.rs:1-11](), [crates/headroom-core/src/transforms/smart_crusher/config.rs:52-67](), [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:77-140]()

---

### Implementation Architecture

The core logic resides in the `SmartCrusher` struct, which orchestrates several sub-components to analyze and transform JSON data.

#### Component Interaction Diagram
This diagram maps high-level Natural Language concepts to the specific Code Entities in `headroom-core`.

"SmartCrusher Component Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["JSON Input"]
        B["Content Analysis"]
        C["Compression Choice"]
        D["Result Generation"]
    end

    subgraph "Code Entity Space (crates/headroom-core)"
        A --> E["SmartCrusher::crush_array"]
        E --> F["classify_array"]
        F --> G["SmartAnalyzer"]
        G --> H["CompactionStage"]
        H --> I["SmartCrusherPlanner"]
        I --> J["AnchorSelector"]
        I --> K["RelevanceScorer"]
        I --> L["CrushArrayResult"]
        K --> L
    end

    style E stroke-width:2px
    style L stroke-width:2px
```
Sources: [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:36-56](), [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:118-140](), [crates/headroom-core/src/transforms/smart_crusher/mod.rs:56-81]()

---

### The Two Compression Paths

#### 1. Lossless Compaction
The lossless path transforms JSON into denser formats without losing any records. The `CompactionStage` manages this via a pipeline of compaction heuristics and formatters [crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs:3-11](). Supported formats include:
* `csv-schema`: Flattens objects into a token-efficient declaration + schema header + CSV rows.
* `markdown-kv`: Converts small objects or key-value pairs into a compact Markdown representation.
* `json`: Re-canonicalizes and minifies the JSON.

Sources: [crates/headroom-core/src/transforms/smart_crusher/mod.rs:39-46](), [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:98-105]()

#### 2. Lossy Row-Dropping
When the array is too large for lossless compaction, SmartCrusher selects a subset of items to keep based on:
* **Anchors**: Fixed positions (Front, Back, Middle) to maintain the shape of the data [crates/headroom-core/src/transforms/smart_crusher/crushers.rs:41-49](). The `AnchorSelector` dynamically allocates position-based anchor slots.
* **Relevance Scoring**: Identifies critical records based on conversation context and scorer configurations [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:118-125]().
* **Constraints**: Must-keep rules, such as `KeepErrorsConstraint` and `KeepStructuralOutliersConstraint` [crates/headroom-core/src/transforms/smart_crusher/constraints.rs:1-63](), [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:118-125]().

Sources: [crates/headroom-core/src/transforms/smart_crusher/crushers.rs:41-49](), [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:118-125](), [crates/headroom-core/src/transforms/smart_crusher/constraints.rs:1-63]()

---

### Statistical Analysis (SmartAnalyzer)

The `SmartAnalyzer` serves as the statistical engine that analyzes array distributions [crates/headroom-core/src/transforms/smart_crusher/analyzer.rs:1-2](). It performs:
* **Field Analysis**: Calculates uniqueness ratios, constant values, and variance.
* **Pattern Detection**: Classifies arrays into structural types (`ArrayType`) [crates/headroom-core/src/transforms/smart_crusher/classifier.rs:1-50]().
* **Adaptive Sizing**: The `compute_optimal_k` function determines the optimal number of items to keep by evaluating entropy and information coverage bounds [crates/headroom-core/src/transforms/smart_crusher/crushers.rs:75-99]().

Sources: [crates/headroom-core/src/transforms/smart_crusher/analyzer.rs:1-2](), [crates/headroom-core/src/transforms/smart_crusher/classifier.rs:1-50](), [crates/headroom-core/src/transforms/smart_crusher/crushers.rs:75-99]()

---

### CCR Hash Generation and Retrieval

When rows are dropped, SmartCrusher generates a **CCR Hash** (a 12-character SHA-256 hex prefix of the original input) [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:77-105]().

1. **Storage**: The full original array is stored in the `CcrStore` keyed by the hash [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:130-140]().
2. **Marker Injection**: A sentinel object is appended to the kept-items array: `{"_ccr_dropped": "<<ccr:HASH N_rows_offloaded>>"}` [headroom/transforms/smart_crusher.py:73-81]().
3. **Retrieval**: If the LLM needs the missing data, it uses a tool (e.g., `headroom_retrieve`) to fetch the original content using the hash [headroom/transforms/smart_crusher.py:54-57]().
4. **Lossless-Only Mode**: If `lossless_only` is enabled in `SmartCrusherConfig`, any path that would require a CCR marker will instead leave the content uncompacted, ensuring marker-free and byte-recoverable output [crates/headroom-core/src/transforms/smart_crusher/config.rs:83-91]().

Sources: [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:77-140](), [headroom/transforms/smart_crusher.py:54-81](), [crates/headroom-core/src/transforms/smart_crusher/config.rs:83-91]()

---

### Data Flow: Python to Rust Bridge

The Python `SmartCrusher` class delegates execution to the `headroom._core.SmartCrusher` Rust implementation via PyO3 [headroom/transforms/smart_crusher.py:1-19]().

"SmartCrusher Request Flow"
```mermaid
sequenceDiagram
    participant P as TransformPipeline
    participant CR as ContentRouter
    participant SC_PY as SmartCrusher (Python)
    participant SC_RS as SmartCrusher (Rust Core)
    participant CCR as CcrStore

    P->>CR: apply(messages)
    CR->>CR: detect_content_type(JSON_ARRAY)
    CR->>SC_PY: crush(content)
    SC_PY->>SC_RS: crush_array_json(payload)
    
    alt Lossless Path Won
        SC_RS-->>SC_PY: CrushResult(compacted, strategy="lossless:...")
    else Lossy Path Taken
        SC_RS->>SC_RS: analyze_array()
        SC_RS->>SC_RS: compute_k_split()
        SC_RS->>CCR: put(original_data)
        SC_RS-->>SC_PY: CrushResult(items, ccr_hash, dropped_summary)
    end
    
    SC_PY->>SC_PY: record_compression(TOIN)
    SC_PY-->>CR: TransformResult
```
Sources: [headroom/transforms/smart_crusher.py:1-42](), [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:77-140]()

### Key Classes and Functions

* **`SmartCrusher` (Rust)**: The main entry point in `crates/headroom-core/src/transforms/smart_crusher/crusher.rs` [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:118-140]().
* **`CrushArrayResult`**: Struct returned by array crushing containing kept items, strategies, CCR hashes, and compaction details [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:77-105]().
* **`SmartCrusherConfig`**: Configuration dataclass defining thresholds like `min_tokens_to_crush` (default 200) and `max_items_after_crush` (default 15) [crates/headroom-core/src/transforms/smart_crusher/config.rs:13-113]().
* **`is_ccr_sentinel` / `strip_ccr_sentinels`**: Utilities to identify and filter retrieval markers in JSON arrays [headroom/transforms/smart_crusher.py:92-127]().

Sources: [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:77-140](), [crates/headroom-core/src/transforms/smart_crusher/config.rs:13-113](), [headroom/transforms/smart_crusher.py:92-127]()

---

# Page: Specialized Compressors

# Specialized Compressors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/headroom-core/src/transforms/content_detector.rs](crates/headroom-core/src/transforms/content_detector.rs)
- [crates/headroom-core/src/transforms/live_zone.rs](crates/headroom-core/src/transforms/live_zone.rs)
- [crates/headroom-core/src/transforms/log_compressor.rs](crates/headroom-core/src/transforms/log_compressor.rs)
- [crates/headroom-core/src/transforms/search_compressor.rs](crates/headroom-core/src/transforms/search_compressor.rs)
- [docs/content/docs/agent-orchestration.mdx](docs/content/docs/agent-orchestration.mdx)
- [docs/content/docs/architecture.mdx](docs/content/docs/architecture.mdx)
- [docs/content/docs/benchmarks.mdx](docs/content/docs/benchmarks.mdx)
- [docs/content/docs/code-compression.mdx](docs/content/docs/code-compression.mdx)
- [docs/content/docs/how-compression-works.mdx](docs/content/docs/how-compression-works.mdx)
- [docs/content/docs/local-llm-prefill.mdx](docs/content/docs/local-llm-prefill.mdx)
- [docs/content/docs/text-and-logs.mdx](docs/content/docs/text-and-logs.mdx)
- [examples/tabular_compression_demo.py](examples/tabular_compression_demo.py)
- [headroom/image/compressor.py](headroom/image/compressor.py)
- [headroom/image/image_types.py](headroom/image/image_types.py)
- [headroom/image/onnx_router.py](headroom/image/onnx_router.py)
- [headroom/image/trained_router.py](headroom/image/trained_router.py)
- [headroom/memory/models.py](headroom/memory/models.py)
- [headroom/models/ml_models.py](headroom/models/ml_models.py)
- [headroom/onnx_runtime.py](headroom/onnx_runtime.py)
- [headroom/proxy/ccr_marker_policy.py](headroom/proxy/ccr_marker_policy.py)
- [headroom/proxy/image_isolation.py](headroom/proxy/image_isolation.py)
- [headroom/relevance/__init__.py](headroom/relevance/__init__.py)
- [headroom/relevance/embedding.py](headroom/relevance/embedding.py)
- [headroom/reporting/generator.py](headroom/reporting/generator.py)
- [headroom/transforms/base.py](headroom/transforms/base.py)
- [headroom/transforms/code_compressor.py](headroom/transforms/code_compressor.py)
- [headroom/transforms/cold_prefix.py](headroom/transforms/cold_prefix.py)
- [headroom/transforms/compression_batches.py](headroom/transforms/compression_batches.py)
- [headroom/transforms/cross_turn_dedup.py](headroom/transforms/cross_turn_dedup.py)
- [headroom/transforms/diff_compressor.py](headroom/transforms/diff_compressor.py)
- [headroom/transforms/kompress_compressor.py](headroom/transforms/kompress_compressor.py)
- [headroom/transforms/kompress_remote.py](headroom/transforms/kompress_remote.py)
- [headroom/transforms/log_compressor.py](headroom/transforms/log_compressor.py)
- [headroom/transforms/lossless_compaction.py](headroom/transforms/lossless_compaction.py)
- [headroom/transforms/mixed_content.py](headroom/transforms/mixed_content.py)
- [headroom/transforms/search_compressor.py](headroom/transforms/search_compressor.py)
- [headroom/transforms/spreadsheet_ingest.py](headroom/transforms/spreadsheet_ingest.py)
- [headroom/transforms/tabular_ingest.py](headroom/transforms/tabular_ingest.py)
- [tests/test_ccr_marker_policy.py](tests/test_ccr_marker_policy.py)
- [tests/test_ccr_rust_marker_hash_bridge.py](tests/test_ccr_rust_marker_hash_bridge.py)
- [tests/test_ccr_tag_placeholder_regression.py](tests/test_ccr_tag_placeholder_regression.py)
- [tests/test_code_aware_brace_comment_regressions.py](tests/test_code_aware_brace_comment_regressions.py)
- [tests/test_code_compressor_language_alias.py](tests/test_code_compressor_language_alias.py)
- [tests/test_codex_ws_compression_scheduler.py](tests/test_codex_ws_compression_scheduler.py)
- [tests/test_cold_prefix.py](tests/test_cold_prefix.py)
- [tests/test_content_router_kompress_not_ready_log.py](tests/test_content_router_kompress_not_ready_log.py)
- [tests/test_content_router_ml_stage_deadline.py](tests/test_content_router_ml_stage_deadline.py)
- [tests/test_cross_turn_dedup.py](tests/test_cross_turn_dedup.py)
- [tests/test_fastembed_pinned_snapshot.py](tests/test_fastembed_pinned_snapshot.py)
- [tests/test_image_compression.py](tests/test_image_compression.py)
- [tests/test_image_compression_isolation.py](tests/test_image_compression_isolation.py)
- [tests/test_image_compression_offload.py](tests/test_image_compression_offload.py)
- [tests/test_image_compressor.py](tests/test_image_compressor.py)
- [tests/test_image_compressor_singleton_reuse.py](tests/test_image_compressor_singleton_reuse.py)
- [tests/test_image_memo.py](tests/test_image_memo.py)
- [tests/test_image_types_torch_decoupling.py](tests/test_image_types_torch_decoupling.py)
- [tests/test_kompress_download_backoff.py](tests/test_kompress_download_backoff.py)
- [tests/test_kompress_failsafe.py](tests/test_kompress_failsafe.py)
- [tests/test_kompress_marker_gate.py](tests/test_kompress_marker_gate.py)
- [tests/test_kompress_preload_deferral.py](tests/test_kompress_preload_deferral.py)
- [tests/test_kompress_remote_endpoint.py](tests/test_kompress_remote_endpoint.py)
- [tests/test_kompress_request_nonblocking.py](tests/test_kompress_request_nonblocking.py)
- [tests/test_log_compressor.py](tests/test_log_compressor.py)
- [tests/test_lossless_mode.py](tests/test_lossless_mode.py)
- [tests/test_memory/test_entity_ref_sanitization.py](tests/test_memory/test_entity_ref_sanitization.py)
- [tests/test_mixed_content_sections.py](tests/test_mixed_content_sections.py)
- [tests/test_multiline_regex_blank_runs.py](tests/test_multiline_regex_blank_runs.py)
- [tests/test_offline_egress_chokepoint.py](tests/test_offline_egress_chokepoint.py)
- [tests/test_onnx_router_threads.py](tests/test_onnx_router_threads.py)
- [tests/test_onnx_runtime.py](tests/test_onnx_runtime.py)
- [tests/test_openai_chat_dedup_recoverability.py](tests/test_openai_chat_dedup_recoverability.py)
- [tests/test_prometheus_obs_counters.py](tests/test_prometheus_obs_counters.py)
- [tests/test_proxy/test_ccr_frozen_prefix_coupling.py](tests/test_proxy/test_ccr_frozen_prefix_coupling.py)
- [tests/test_proxy/test_kompress_background_warmup.py](tests/test_proxy/test_kompress_background_warmup.py)
- [tests/test_proxy_compression_executor.py](tests/test_proxy_compression_executor.py)
- [tests/test_remote_kompress_dropin.py](tests/test_remote_kompress_dropin.py)
- [tests/test_reporting.py](tests/test_reporting.py)
- [tests/test_responses_cross_turn_dedup.py](tests/test_responses_cross_turn_dedup.py)
- [tests/test_router_external_dispatch.py](tests/test_router_external_dispatch.py)
- [tests/test_search_compressor.py](tests/test_search_compressor.py)
- [tests/test_search_compressor_cjk.py](tests/test_search_compressor_cjk.py)
- [tests/test_stateless_writers.py](tests/test_stateless_writers.py)
- [tests/test_streaming_sse_malformed_events.py](tests/test_streaming_sse_malformed_events.py)
- [tests/test_subprocess_encoding.py](tests/test_subprocess_encoding.py)
- [tests/test_tokenizer_count_offload.py](tests/test_tokenizer_count_offload.py)
- [tests/test_transforms/test_code_compressor.py](tests/test_transforms/test_code_compressor.py)
- [tests/test_transforms/test_content_detector_cmtrace.py](tests/test_transforms/test_content_detector_cmtrace.py)
- [tests/test_transforms/test_diff_compressor.py](tests/test_transforms/test_diff_compressor.py)
- [tests/test_transforms/test_kompress_compressor.py](tests/test_transforms/test_kompress_compressor.py)
- [tests/test_transforms/test_kompress_deadline.py](tests/test_transforms/test_kompress_deadline.py)
- [tests/test_transforms/test_kompress_remote.py](tests/test_transforms/test_kompress_remote.py)
- [tests/test_transforms_failure_logging.py](tests/test_transforms_failure_logging.py)
- [tests/test_transforms_log_compressor.py](tests/test_transforms_log_compressor.py)
- [tests/test_transforms_search_compressor.py](tests/test_transforms_search_compressor.py)
- [tests/test_transforms_stack_traces.py](tests/test_transforms_stack_traces.py)
- [tests/test_transforms_tabular.py](tests/test_transforms_tabular.py)
- [tests/test_websearch_tool_result_protection.py](tests/test_websearch_tool_result_protection.py)

</details>



Headroom employs a suite of content-aware compressors designed to handle specific data formats that generic token-level compression often mangles. These compressors use structural analysis, AST parsing, regex state machines, and ML models to identify which parts of a payload are semantically critical and which can be safely elided or summarized.

## Purpose and Scope

This section covers the content-type-specific compressors integrated within Headroom's pipeline (`headroom/transforms/`) and Rust core (`crates/headroom-core/`). Each specialized compressor targets a distinct content domain—such as prose, source code, git diffs, build logs, grep search results, tabular data, and images—ensuring that syntactic validity, error traces, and execution-critical identifiers are preserved.

---

## Kompress (ML Prose)

`Kompress` is a specialized transformer based on the ModernBERT architecture implemented in `headroom/transforms/kompress_compressor.py` [headroom/transforms/kompress_compressor.py:1-3](). It provides high-fidelity compression of structured tool outputs and natural language prose.

### Implementation and Backends

The compressor supports execution backends including ONNX (CPU/CoreML) and PyTorch (CPU/MPS) [tests/test_transforms/test_kompress_compressor.py:121-134](). It evaluates ONNX artifacts, prioritizing `kompress-int8-wo.onnx` (weight-only int8) for a balance of memory reduction and near-lossless performance [headroom/transforms/kompress_compressor.py:157-163]().

Key mechanisms include:
- **Semantic Safety Rails**: A `_KOMPRESS_MUST_KEEP_RE` regex ensures semantically fragile tokens—such as hex addresses (`0x...`), standalone numbers, ALLCAPS identifiers, dotted paths, unix paths, CLI flags (`--verbose`), and CamelCase exception names—are never dropped [headroom/transforms/kompress_compressor.py:51-88]().
- **Tabular Protection**: The `_tabular_protected_line_ids` heuristic flags lines in runs of fixed-width column blocks (`ls -l`, `ps`, `kubectl`) so compression keeps each row whole [headroom/transforms/kompress_compressor.py:137-155]().
- **Remote Offloading**: `RemoteKompressCompressor` allows a sandboxed proxy without the `[ml]` extra to offload inference to a hosted `/compress` endpoint over HTTP [headroom/transforms/kompress_remote.py:1-52]().
- **Resource Management**: Uses `create_cpu_session_options` to disable the ONNX memory arena on Linux/Darwin to lower RSS, while keeping it enabled on Windows to avoid performance degradation [headroom/onnx_runtime.py:35-50]().

**Diagram: Natural Language Space to Code Entity Space: Kompress Dispatch**

```mermaid
graph LR
    subgraph "Natural Language Space"
        NLP["User Prompt / Prose Output"]
        NLR["Compressed Text Result"]
    end

    subgraph "Code Entity Space"
        TP["TransformPipeline"]
        KC["KompressCompressor (headroom/transforms/kompress_compressor.py)"]
        CACHE["_kompress_cache"]
        LOAD["_load_kompress()"]
        BACKEND["_selected_backend()"]
        ONNX_LOAD["_load_kompress_onnx()"]
        HF_DL["hf_hub_download_local_first()"]
        MUST_KEEP["_add_kompress_must_keep_words()"]
    end

    NLP --> TP
    TP --> KC
    KC --> CACHE
    CACHE -- "Miss" --> LOAD
    LOAD --> BACKEND
    BACKEND -- "ONNX" --> ONNX_LOAD
    ONNX_LOAD --> HF_DL
    KC --> MUST_KEEP
    MUST_KEEP --> NLR
```
Sources: [headroom/transforms/kompress_compressor.py:1-135](), [headroom/onnx_runtime.py:35-123](), [headroom/transforms/kompress_remote.py:1-72]()

---

## CodeCompressor (AST-Aware)

The `CodeAwareCompressor` uses `tree-sitter` to parse source code into an Abstract Syntax Tree (AST), guaranteeing that the compressed output remains syntactically valid [headroom/transforms/code_compressor.py:1-8]().

### Compression Strategy and Safety

1. **Structural Extraction**: Identifies and preserves imports, function signatures, type annotations, and error handlers [headroom/transforms/code_compressor.py:7-10]().
2. **Language Support**: Supports Tier 1 (Python, JavaScript, TypeScript) and Tier 2 (Go, Rust, Java, C, C++, C#, PHP, Bash) [headroom/transforms/code_compressor.py:15-21]().
3. **Thread Safety**: Storing one parser per thread and language in `_tree_sitter_local` fulfills the PyO3 unsendable contract, preventing thread-safety panics in the execution pool [headroom/transforms/code_compressor.py:64-66]().
4. **Syntax Breaker Circuit**: The process-global syntax breaker (`_syntax_breaker_open`) pauses AST compression for a language if it repeatedly fails validation, preventing wasted latency on broken grammars [headroom/transforms/code_compressor.py:112-181]().

**Diagram: Natural Language Space to Code Entity Space: CodeAwareCompressor Pipeline**

```mermaid
graph LR
    subgraph "Natural Language Space"
        P["Raw Code Payload"]
        R["Syntactically Valid Output Code"]
    end

    subgraph "Code Entity Space"
        CAC["CodeAwareCompressor (headroom/transforms/code_compressor.py)"]
        CHECK["_check_tree_sitter_available()"]
        PARSER["_get_parser(language)"]
        LANG_PACK["tree_sitter_language_pack"]
        BREAKER["_syntax_breaker_open(language)"]
        LOCAL_STATE["_tree_sitter_local (threading.local)"]
    end

    P --> CAC
    CAC --> CHECK
    CHECK --> PARSER
    PARSER --> LANG_PACK
    PARSER --> LOCAL_STATE
    CAC --> BREAKER
    BREAKER -- "Circuit Open" --> P
    BREAKER -- "Circuit Closed" --> R
```
Sources: [headroom/transforms/code_compressor.py:63-181](), [headroom/transforms/code_compressor.py:1-42]()

---

## DiffCompressor

The `DiffCompressor` is a Rust-backed implementation via PyO3 (`headroom._core`), replacing legacy Python logic with native performance [headroom/transforms/diff_compressor.py:1-19]().

| Feature | Behavior |
| :--- | :--- |
| **Context Trimming** | Limits surrounding context lines around hunks (default 2) [headroom/transforms/diff_compressor.py:30-34](). |
| **Hunk Capping** | Limits hunks per file (default 10) and total files (default 20) [headroom/transforms/diff_compressor.py:35-36](). |
| **Addition/Deletion Preservation** | Retains additions and deletions by default (`always_keep_additions=True`) [headroom/transforms/diff_compressor.py:37-38](). |
| **CCR Integration** | Persists original payloads to Python's `CompressionStore` when a `cache_key` is emitted [headroom/transforms/diff_compressor.py:107-116](). |

Sources: [headroom/transforms/diff_compressor.py:1-128](), [crates/headroom-core/src/transforms/diff_compressor.rs:1-18]()

---

## LogCompressor

The `LogCompressor` uses a Rust-backed state machine in `crates/headroom-core/src/transforms/log_compressor.rs` exposed via `headroom/transforms/log_compressor.py` [headroom/transforms/log_compressor.py:1-36]().

- **Format Detection**: Recognizes `pytest`, `npm`, `cargo`, `make`, and `jest` formats [headroom/transforms/log_compressor.py:47-56]().
- **Stack Trace Preservation**: Dispatches per language flavor so blank lines are retained inside tracebacks (e.g., Python chained exceptions) [headroom/transforms/log_compressor.py:16-25]().
- **Conservative Warning Deduplication**: Splits on the first `:` or `=` and normalizes only the trailing region, keeping distinct error categories separate [headroom/transforms/log_compressor.py:21-25]().

Sources: [headroom/transforms/log_compressor.py:1-199](), [crates/headroom-core/src/transforms/log_compressor.rs:1-15]()

---

## SearchCompressor

The `SearchCompressor` handles grep and ripgrep outputs via a Rust core parser [headroom/transforms/search_compressor.py:1-38]().

- **Path Resilience**: Correctly parses Windows drive-letter paths (`C:\...`) and filenames containing dashes (`-`) by anchoring on the earliest line-number marker [headroom/transforms/search_compressor.py:16-26]().
- **Grouping**: Supports `group_by_file` (ripgrep `--heading` style) to output the file path once and list `line:content` rows below it [headroom/transforms/search_compressor.py:89-94]().
- **CCR Mirroring**: Automatically persists original search results to the Python `CompressionStore` using the Rust-emitted `cache_key` [headroom/transforms/search_compressor.py:173-179]().

Sources: [headroom/transforms/search_compressor.py:1-183](), [crates/headroom-core/src/transforms/search_compressor.rs:1-12]()

---

## HTML and Tabular Extractors

The `ContentRouter` incorporates extraction utilities for semi-structured text formats:
- **HTML Extractor**: Identifies HTML markup by structural tags or `<!DOCTYPE html>`, stripping boilerplate while preserving semantic tags [tests/test_transforms_tabular.py:1-40]().
- **Tabular Extractor**: Parses CSV, TSV, markdown tables, and fixed-width command outputs (`ls -l`, `kubectl`, `ps aux`, `df -h`) into structured records or compressed representations [tests/test_transforms_tabular.py:45-153]().

Sources: [tests/test_transforms_tabular.py:1-182](), [headroom/transforms/tabular_ingest.py:1-40]()

---

## Image Compression

The `ImageCompressor` provides optimization for multimodal LLM requests by processing images alongside user queries [headroom/image/compressor.py:1-20]().

### Architecture
- **Trained Router**: Uses a fine-tuned MiniLM classifier for query intent and SigLIP for image property analysis [headroom/image/trained_router.py:1-9]().
- **OCR Backends**: Supports `rapidocr-onnxruntime` and `rapidocr` for Optical Character Recognition, caching inference outputs to minimize redundant compute [headroom/image/compressor.py:41-91]().
- **Lazy Loading**: Models are lazy-loaded on demand to prevent memory bloat in long-running daemon processes [headroom/image/compressor.py:144-155]().

Sources: [headroom/image/compressor.py:1-176](), [headroom/image/trained_router.py:1-129]()

---

## Cross-Turn Deduplication

The `CrossTurnDeduplicator` identifies and removes redundant context across conversation turns, specifically targeting repeated tool outputs [headroom/transforms/cross_turn_dedup.py:1-10]().
- **Hashing**: Computes content hashes to detect duplicate blocks [headroom/transforms/cross_turn_dedup.py:11-11]().
- **Marker Replacement**: Replaces duplicate blocks with `<<dedup:hash>>` markers, which are expanded upon retrieval via the `CompressionStore` [headroom/transforms/cross_turn_dedup.py:12-12]().

Sources: [headroom/transforms/cross_turn_dedup.py:1-23]()

---

## Error Detection Safety Rails

Headroom incorporates defensive safety rails across its compressor suite to prevent pipeline failures:
- **Syntax Breaker**: Pauses AST compression if a grammar consistently outputs invalid syntax [headroom/transforms/code_compressor.py:112-181]().
- **Inference Latch**: Latches ML prose models to passthrough mode on consecutive inference errors [headroom/transforms/kompress_compressor.py:99-104]().
- **Explicit Storage Error Logging**: Storage failures in CCR-backed compressors log warnings instead of failing silently [headroom/transforms/search_compressor.py:27-29]().

Sources: [headroom/transforms/code_compressor.py:112-181](), [headroom/transforms/kompress_compressor.py:99-104](), [headroom/transforms/search_compressor.py:27-29]()

---

# Page: CacheAligner and Prefix Stability

# CacheAligner and Prefix Stability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/cache-optimization.mdx](docs/content/docs/cache-optimization.mdx)
- [headroom/_version.py](headroom/_version.py)
- [headroom/cache/dynamic_detector.py](headroom/cache/dynamic_detector.py)
- [headroom/cache/prefix_tracker.py](headroom/cache/prefix_tracker.py)
- [headroom/cache/ttl_observations.py](headroom/cache/ttl_observations.py)
- [headroom/evals/README.md](headroom/evals/README.md)
- [headroom/evals/__init__.py](headroom/evals/__init__.py)
- [headroom/evals/__main__.py](headroom/evals/__main__.py)
- [headroom/evals/batch_compression_eval.py](headroom/evals/batch_compression_eval.py)
- [headroom/evals/core.py](headroom/evals/core.py)
- [headroom/evals/html_extraction.py](headroom/evals/html_extraction.py)
- [headroom/evals/html_oss_benchmarks.py](headroom/evals/html_oss_benchmarks.py)
- [headroom/evals/reports/__init__.py](headroom/evals/reports/__init__.py)
- [headroom/evals/runners/__init__.py](headroom/evals/runners/__init__.py)
- [headroom/evals/runners/before_after.py](headroom/evals/runners/before_after.py)
- [headroom/proxy/identity.py](headroom/proxy/identity.py)
- [headroom/proxy/semantic_cache.py](headroom/proxy/semantic_cache.py)
- [headroom/proxy/semantic_cache_key_policy.py](headroom/proxy/semantic_cache_key_policy.py)
- [headroom/transforms/cache_aligner.py](headroom/transforms/cache_aligner.py)
- [headroom/transforms/html_extractor.py](headroom/transforms/html_extractor.py)
- [headroom/transforms/thinking_compactor.py](headroom/transforms/thinking_compactor.py)
- [tests/test_anthropic_fork_lineage_cache.py](tests/test_anthropic_fork_lineage_cache.py)
- [tests/test_cache/test_dynamic_detector.py](tests/test_cache/test_dynamic_detector.py)
- [tests/test_cache/test_prefix_tracker.py](tests/test_cache/test_prefix_tracker.py)
- [tests/test_cache_aligner_detector_only.py](tests/test_cache_aligner_detector_only.py)
- [tests/test_cache_aligner_prefix_stability.py](tests/test_cache_aligner_prefix_stability.py)
- [tests/test_evals/test_html_extraction_eval.py](tests/test_evals/test_html_extraction_eval.py)
- [tests/test_evals/test_html_oss_benchmarks.py](tests/test_evals/test_html_oss_benchmarks.py)
- [tests/test_evals_cjk_tokenization.py](tests/test_evals_cjk_tokenization.py)
- [tests/test_evals_core_deprecations.py](tests/test_evals_core_deprecations.py)
- [tests/test_header_isolation.py](tests/test_header_isolation.py)
- [tests/test_openai_message_level_cache_control.py](tests/test_openai_message_level_cache_control.py)
- [tests/test_package_init_lazy.py](tests/test_package_init_lazy.py)
- [tests/test_prefix_tracker_restart.py](tests/test_prefix_tracker_restart.py)
- [tests/test_proxy/test_anthropic_buffered_timeout.py](tests/test_proxy/test_anthropic_buffered_timeout.py)
- [tests/test_proxy/test_anthropic_ccr_deferred_injection.py](tests/test_proxy/test_anthropic_ccr_deferred_injection.py)
- [tests/test_proxy_anthropic_cache_stability.py](tests/test_proxy_anthropic_cache_stability.py)
- [tests/test_proxy_response_cache_partition.py](tests/test_proxy_response_cache_partition.py)
- [tests/test_proxy_response_cache_store_guard.py](tests/test_proxy_response_cache_store_guard.py)
- [tests/test_proxy_semantic_cache_key.py](tests/test_proxy_semantic_cache_key.py)
- [tests/test_proxy_semantic_cache_key_policy.py](tests/test_proxy_semantic_cache_key_policy.py)
- [tests/test_proxy_system_prompt_immutable.py](tests/test_proxy_system_prompt_immutable.py)
- [tests/test_semantic_cache_key_policy.py](tests/test_semantic_cache_key_policy.py)
- [tests/test_thinking_compactor_version_gate.py](tests/test_thinking_compactor_version_gate.py)
- [tests/test_transforms/test_diff_compressor_rust_parity.py](tests/test_transforms/test_diff_compressor_rust_parity.py)
- [tests/test_transforms/test_html_extractor.py](tests/test_transforms/test_html_extractor.py)

</details>



The `CacheAligner` and its supporting infrastructure ensure that the **Frozen Prefix** of a conversation remains byte-identical across turns. This stability is critical for maximizing provider-side KV cache hit rates (e.g., Anthropic Prompt Caching or OpenAI Prefix Caching), where even a single character change in the prefix can invalidate the entire cache.

## Architectural Purpose and Scope

`CacheAligner` serves two primary roles depending on the user's `AuthMode`:
1.  **Detection and Warning**: Identifying "cache-busting" volatile content (dates, UUIDs, timestamps) in system prompts and alerting developers.
2.  **Prefix Stabilization**: Enforcing the **Byte-Faithful Forwarding Invariant**, ensuring that Headroom's own compression logic does not inadvertently mutate segments of the prompt that the LLM provider has already cached.

### The Byte-Faithful Forwarding Invariant
Headroom guarantees that for any message index $i < \text{frozen\_count}$, the bytes forwarded to the provider are identical to the bytes received from the client. Mutations (compression) are restricted to the **Live Zone** (the latest user turn and any new tool results). This invariant is crucial for maintaining provider-side cache stability. The `prepare_outbound_body_bytes` helper function ensures this by either forwarding the original bytes verbatim if the body was not mutated, or re-serializing it canonically if it was [headroom/proxy/helpers.py:336-369](). The `BodyMutationTracker` tracks whether the body has been altered and for what reasons (e.g., `memory_injection`, `compression_smart_crusher`) [headroom/proxy/helpers.py:280-289]().

Sources: `[headroom/proxy/helpers.py:280-289]`, `[headroom/proxy/helpers.py:336-369]()`.

## Dynamic Content Detection

The `DynamicContentDetector` provides a multi-tiered approach to identifying volatile strings that frequently change between requests, such as session IDs or current timestamps [headroom/cache/dynamic_detector.py:21-31]().

### Detection Tiers
| Tier | Mechanism | Latency | Target Content |
| :--- | :--- | :--- | :--- |
| **Tier 1** | Regex & Entropy | ~0ms | ISO 8601, UUIDs, Unix Timestamps, `Label: Value` patterns. |
| **Tier 2** | NER (spaCy) | 5-10ms | Names, Money, Organizations. |
| **Tier 3** | Semantic | 20-50ms | Embeddings for volatile semantic patterns. |

### Entropy-Based Detection
To detect random identifiers (hashes, tokens) without hardcoded patterns, Headroom calculates normalized Shannon entropy [headroom/cache/dynamic_detector.py:227-238](). Higher entropy values (typically above `0.7`) indicate more random and likely dynamic strings, which are then flagged as `DynamicCategory.IDENTIFIER` [headroom/cache/dynamic_detector.py:65-66](). The `DetectorConfig` allows configuring the `entropy_threshold` and `min_entropy_length` [headroom/cache/dynamic_detector.py:128-225]().

### Source Entities: Dynamic Content Detection
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input[""Current Time: 2024-05-20T12:00Z, Session ID: 550e8400-e29b-41d4-a716-446655440000""]
    end

    subgraph "Code Entity Space"
        DCD["DynamicContentDetector"]
        CalculateEntropy["calculate_entropy"]
        DynamicCategory["DynamicCategory"]
        DynamicSpan["DynamicSpan"]
        
        DCD -->|"uses"| CalculateEntropy
        DCD -->|"produces"| DynamicSpan
        DynamicSpan -->|"category"| DynamicCategory
        DynamicSpan -->|"text"| SpanText1[""2024-05-20T12:00Z""]
        DynamicSpan -->|"text"| SpanText2[""550e8400-e29b-41d4-a716-446655440000""]
    end

    Input --> DCD
```
Sources: `[headroom/cache/dynamic_detector.py:52-103]`, `[headroom/cache/dynamic_detector.py:128-225]`, `[tests/test_cache/test_dynamic_detector.py:45-50]()`.

## CacheAligner Implementation

`CacheAligner` is a transform within the `TransformPipeline`. Following the Phase F realignment, it operates primarily as a **detector-only** component to prevent unexpected cache misses [headroom/transforms/cache_aligner.py:1-24]().

### Key Functions and Classifiers
- `_classify_token`: Dispatches tokens to specific structural detectors for UUIDs, ISO 8601, JWTs, and Hex Hashes [headroom/transforms/cache_aligner.py:184-202]().
- `_is_uuid`: Uses the `uuid` stdlib module to validate canonical 36-char forms with dashes [headroom/transforms/cache_aligner.py:105-122]().
- `_is_iso8601`: Uses `datetime.fromisoformat` to validate timestamps [headroom/transforms/cache_aligner.py:125-141]().
- `_is_jwt_shape`: Checks for three base64url-encoded segments joined by dots [headroom/transforms/cache_aligner.py:144-165]().
- `_is_hex_hash`: Validates MD5 (32), SHA1 (40), or SHA256 (64) hex digests [headroom/transforms/cache_aligner.py:168-181]().

The `CacheAligner` no longer mutates messages; its `apply` method is effectively a no-op for conversation bytes but populates `warnings` and `cache_metrics` [headroom/transforms/cache_aligner.py:22-24]().

Sources: `[headroom/transforms/cache_aligner.py:1-24]`, `[headroom/transforms/cache_aligner.py:105-202]()`.

## Semantic Cache Keys and Partitioning

To maximize reuse without crossing tenant boundaries, the proxy uses semantic cache keys [headroom/proxy/semantic_cache.py:51-108]() combined with strict credential partitioning [headroom/proxy/semantic_cache_key_policy.py:50-79]().

### Semantic Cache Key Computation
The `compute_semantic_cache_key` function generates a SHA-256 hash over the normalized request body components, model name, and caller partition [headroom/proxy/semantic_cache_key_policy.py:128-159](). Crucially, `cache_control` directives are stripped via `strip_cache_control` from both messages and shaping fields so that a shifted cache breakpoint does not fracture cache keys [tests/test_proxy_semantic_cache_key_policy.py:23-48]().

### Credential Partitioning
`compute_cache_partition` inspects incoming request headers against credential patterns (`authorization`, `x-api-key`, account IDs) and builds an HMAC-SHA256 digest using a process-local random key (`_PARTITION_KEY`) [headroom/proxy/semantic_cache_key_policy.py:18-79](). Unauthenticated or shared client requests fall back to `ANONYMOUS_PARTITION` (`"anon"`) [headroom/proxy/semantic_cache_key_policy.py:37-74]().

Sources: `[headroom/proxy/semantic_cache.py:51-108]`, `[headroom/proxy/semantic_cache_key_policy.py:18-160]`, `[tests/test_proxy_semantic_cache_key_policy.py:23-48]()`.

## Cache TTL Observations and Miss Attribution

The `PrefixCacheTracker` tracks provider prefix cache state across conversation turns and attributes cache misses to diagnose whether a miss stems from content mutation versus an idle timeout [headroom/cache/prefix_tracker.py:1-15]().

### Miss Attribution Verdicts
- `MISS_TTL_EXPIRY`: The idle gap between requests exceeded the provider's prompt cache TTL [headroom/cache/prefix_tracker.py:140]().
- `MISS_PREFIX_CHANGE`: The content of the prefix changed between turns [headroom/cache/prefix_tracker.py:141]().
- `MISS_COLD_START`: No prior cached prefix existed to miss against [headroom/cache/prefix_tracker.py:142]().
- `MISS_UNKNOWN`: Expected a hit, content remained stable, and idle time was within TTL limits [headroom/cache/prefix_tracker.py:143]().

Provider default cache lifetimes are defined in `_PROVIDER_CACHE_TTL_SECONDS` (defaulting to 300 seconds for Anthropic, OpenAI, Gemini, and Bedrock), and can be overridden via `PrefixFreezeConfig.cache_ttl_seconds` [headroom/cache/prefix_tracker.py:59-64]().

Sources: `[headroom/cache/prefix_tracker.py:1-64]`, `[headroom/cache/prefix_tracker.py:140-144]()`.

## Prefix Stability and AuthMode

The stability behavior is governed by the `CompressionPolicy`, which differentiates between aggressive optimization (PAYG) and maximum stability (Subscription) [headroom/transforms/compression_policy.py:77-96]().

### Policy Configuration Matrix
| Field | PAYG / OAuth | Subscription |
| :--- | :--- | :--- |
| `live_zone_only` | `False` | `True` |
| `cache_aligner_enabled` | `True` | `False` |
| `volatile_token_threshold` | 128 tokens | 32 tokens |
| `max_lossy_ratio` | 0.45 | 0.25 |
| `toin_read_only` | `False` | `True` |

The `live_zone_only` flag is the primary gate: when `True`, transforms MUST NOT modify bytes outside the post-cache-marker live zone [headroom/transforms/compression_policy.py:98-103](). For `AuthMode.SUBSCRIPTION`, `cache_aligner_enabled` is set to `False` to prevent cache instability issues [headroom/transforms/compression_policy.py:105-108]().

Sources: `[headroom/transforms/compression_policy.py:77-131]`, `[tests/test_compression_policy.py:141-159]()`.

## Provider-Specific Stability & Forwarding Flow

### Anthropic Tool Determinism
To prevent cache busts caused by tool definition reordering, the proxy ensures deterministic tool ordering. This is verified by checking if tool names match expected orders based on optimization modes [tests/test_proxy_anthropic_cache_stability.py:89-155]().

### Image Compression Safety
When `image_optimize` is enabled, Headroom only compresses images in the **latest non-frozen user turn**. Images in previous turns are left untouched to avoid invalidating the prefix [tests/test_proxy_anthropic_cache_stability.py:156-184](). This is handled by `AnthropicHandlerMixin._compress_latest_user_turn_images_cache_safe` [tests/test_proxy_anthropic_cache_stability.py:173-177]().

### Forwarding Flow and Prefix Tracking
```mermaid
sequenceDiagram
    participant Client
    participant Proxy as "ProxyServer"
    participant Tracker as "PrefixCacheTracker"
    participant SemanticCache as "SemanticCache"
    participant Detector as "DynamicContentDetector"
    participant Provider as "LLMProvider"

    Client->>Proxy: POST /v1/messages (Turn N)
    Proxy->>Tracker: get_or_create(session_id, provider)
    Tracker-->>Proxy: frozen_count (N-1 messages)

    Proxy->>SemanticCache: get(messages, model, partition)
    alt Semantic Cache Hit
        SemanticCache-->>Proxy: CacheEntry
        Proxy-->>Client: Replayed Response
    else Semantic Cache Miss
        Proxy->>Detector: detect(system_message)
        Detector-->>Proxy: DynamicSpan[]
        Note over Proxy: Apply transforms only to Live Zone
        Proxy->>Proxy: prepare_outbound_body_bytes()
        Proxy->>Provider: Forwarded Request (Frozen Prefix Byte-Identical)
        Provider-->>Proxy: 200 OK (usage.cache_read_input_tokens > 0)
        Proxy->>Tracker: update_from_response(usage)
        Proxy->>SemanticCache: set(messages, model, response_body)
        Proxy-->>Client: Response
    end
```
Sources: `[headroom/proxy/semantic_cache.py:51-108]`, `[headroom/cache/prefix_tracker.py:1-53]`, `[headroom/cache/dynamic_detector.py:21-31]`, `[tests/test_proxy_anthropic_cache_stability.py:156-184]()`.

---

# Page: CCR: Compress-Cache-Retrieve

# CCR: Compress-Cache-Retrieve

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/ccr_retrieval_history_benchmark.py](benchmarks/ccr_retrieval_history_benchmark.py)
- [headroom/cache/backends/sqlite.py](headroom/cache/backends/sqlite.py)
- [headroom/cache/compression_store.py](headroom/cache/compression_store.py)
- [headroom/ccr/__init__.py](headroom/ccr/__init__.py)
- [headroom/ccr/batch_store.py](headroom/ccr/batch_store.py)
- [headroom/ccr/context_tracker.py](headroom/ccr/context_tracker.py)
- [headroom/ccr/mcp_server.py](headroom/ccr/mcp_server.py)
- [headroom/ccr/response_handler.py](headroom/ccr/response_handler.py)
- [headroom/ccr/tool_calls.py](headroom/ccr/tool_calls.py)
- [headroom/ccr/tool_injection.py](headroom/ccr/tool_injection.py)
- [headroom/cli/savings.py](headroom/cli/savings.py)
- [headroom/evals/comprehensive_benchmark.py](headroom/evals/comprehensive_benchmark.py)
- [headroom/evals/datasets.py](headroom/evals/datasets.py)
- [headroom/evals/memory/judge.py](headroom/evals/memory/judge.py)
- [headroom/evals/metrics.py](headroom/evals/metrics.py)
- [headroom/learn/registry.py](headroom/learn/registry.py)
- [headroom/memory/backends/direct_mem0.py](headroom/memory/backends/direct_mem0.py)
- [headroom/memory/traffic_learner.py](headroom/memory/traffic_learner.py)
- [headroom/paths.py](headroom/paths.py)
- [headroom/proxy/anthropic_wire.py](headroom/proxy/anthropic_wire.py)
- [headroom/proxy/buffered_ccr_response.py](headroom/proxy/buffered_ccr_response.py)
- [headroom/proxy/provider_usage.py](headroom/proxy/provider_usage.py)
- [headroom/proxy/runtime_env.py](headroom/proxy/runtime_env.py)
- [headroom/savings_ledger.py](headroom/savings_ledger.py)
- [headroom/storage/__init__.py](headroom/storage/__init__.py)
- [tests/test_adapter_hooks.py](tests/test_adapter_hooks.py)
- [tests/test_anthropic_buffered_ccr_usage.py](tests/test_anthropic_buffered_ccr_usage.py)
- [tests/test_buffered_ccr_accept_header.py](tests/test_buffered_ccr_accept_header.py)
- [tests/test_ccr_batch_store.py](tests/test_ccr_batch_store.py)
- [tests/test_ccr_buffered_stream_signed_thinking.py](tests/test_ccr_buffered_stream_signed_thinking.py)
- [tests/test_ccr_context_tracker.py](tests/test_ccr_context_tracker.py)
- [tests/test_ccr_expansion_conversation_scope.py](tests/test_ccr_expansion_conversation_scope.py)
- [tests/test_ccr_mcp_server.py](tests/test_ccr_mcp_server.py)
- [tests/test_ccr_response_handler.py](tests/test_ccr_response_handler.py)
- [tests/test_ccr_response_handler_extra.py](tests/test_ccr_response_handler_extra.py)
- [tests/test_ccr_sqlite_backend.py](tests/test_ccr_sqlite_backend.py)
- [tests/test_ccr_tool_calls.py](tests/test_ccr_tool_calls.py)
- [tests/test_ccr_tool_injection.py](tests/test_ccr_tool_injection.py)
- [tests/test_cli_proxy_improvements.py](tests/test_cli_proxy_improvements.py)
- [tests/test_compression_store.py](tests/test_compression_store.py)
- [tests/test_evals_datasets.py](tests/test_evals_datasets.py)
- [tests/test_evals_metrics.py](tests/test_evals_metrics.py)
- [tests/test_evals_multilingual.py](tests/test_evals_multilingual.py)
- [tests/test_exceptions.py](tests/test_exceptions.py)
- [tests/test_learn/test_registry.py](tests/test_learn/test_registry.py)
- [tests/test_litellm_optional.py](tests/test_litellm_optional.py)
- [tests/test_memory/test_direct_mem0.py](tests/test_memory/test_direct_mem0.py)
- [tests/test_memory/test_traffic_learner.py](tests/test_memory/test_traffic_learner.py)
- [tests/test_memory_eval.py](tests/test_memory_eval.py)
- [tests/test_no_ccr_disables_response_handling.py](tests/test_no_ccr_disables_response_handling.py)
- [tests/test_openai_responses_traffic_learner.py](tests/test_openai_responses_traffic_learner.py)
- [tests/test_paths.py](tests/test_paths.py)
- [tests/test_provider_billed_input.py](tests/test_provider_billed_input.py)
- [tests/test_proxy/test_anthropic_streaming_ccr_retrieve.py](tests/test_proxy/test_anthropic_streaming_ccr_retrieve.py)
- [tests/test_proxy_response_cache_replay.py](tests/test_proxy_response_cache_replay.py)
- [tests/test_savings_ledger.py](tests/test_savings_ledger.py)
- [tests/test_sse_thinking_blocks.py](tests/test_sse_thinking_blocks.py)
- [tests/test_thinking_tokens.py](tests/test_thinking_tokens.py)

</details>



The **Compress-Cache-Retrieve (CCR)** architecture is Headroom's framework for reversible context compression [headroom/cache/compression_store.py:1-8](). It solves the fundamental limitation of destructive lossy text reduction: if an LLM requires data that was compressed away to preserve context, it has an immediate, transparent mechanism to retrieve the original uncompressed content without human intervention [headroom/cache/compression_store.py:6-8]().

---

## Purpose and Scope

This page details the implementation of the CCR subsystem across Headroom. It covers:
* The core data structures and storage backends (`CompressionStore`, `CompressionEntry`, `SQLiteBackend`) [headroom/cache/compression_store.py:163-189](), [headroom/cache/backends/sqlite.py:72-85]()
* Marker generation, tool injection (`CCRToolInjector`), and system instruction creation [headroom/ccr/tool_injection.py:37-169]()
* Response interception and recursive multi-round resolution (`CCRResponseHandler`) [headroom/ccr/response_handler.py:85-114]()
* The proxy-aware MCP server implementation (`HeadroomMCPServer`) [tests/test_ccr_mcp_server.py:56-74]()
* Feedback integration with the Tool Output Intelligence Network (TOIN) [headroom/cache/compression_store.py:180-188]()

Sources: [headroom/cache/compression_store.py:1-8](), [headroom/ccr/tool_injection.py:1-12](), [headroom/ccr/response_handler.py:1-12]()

---

## 1. Architecture Overview and CCR Lifecycle

CCR operates by replacing bulky blocks of text (such as raw JSON database dumps or long terminal outputs) with a compact **CCR Marker**. This marker encodes a cryptographic hash key that the model can reference via tool calls [headroom/ccr/tool_injection.py:58-62]().

### The CCR Lifecycle Flow
1. **Compression**: Compressors (such as `SmartCrusher` or `CodeCompressor`) analyze content, strip redundant payloads, and save the original content into the `CompressionStore` [headroom/cache/compression_store.py:18-25]()
2. **Marker Injection**: A structured marker string (e.g., `[100 items compressed... hash=abc123def456]`) is embedded into the prompt or tool result [headroom/ccr/tool_injection.py:61-62]()
3. **Capability Injection**: The `headroom_retrieve` tool schema is injected into the model request's tools array so the LLM is aware of the retrieval capability [headroom/ccr/tool_injection.py:37-52]()
4. **Retrieval Interception**: When the LLM emits a tool call to `headroom_retrieve(hash="abc123def456")`, the `CCRResponseHandler` intercepts the request [headroom/ccr/response_handler.py:85-114]()
5. **Transparency & Continuation**: The handler queries the `CompressionStore`, fetches the original uncompressed payload, feeds it back as a tool response, and resumes the conversation loop [headroom/ccr/response_handler.py:85-114]()

**Title: CCR Natural Language Space to Code Entity Space Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Context Window"]
        B["Compressed Marker in Prompt"]
        C["LLM Tool Call Request"]
    end

    subgraph "Code Entity Space"
        D["CCRToolInjector.scan_for_markers()"] --> E["create_ccr_tool_definition()"]
        F["CCRResponseHandler.has_ccr_tool_calls()"] --> G["CCRResponseHandler._parse_ccr_tool_calls()"]
        G --> H["CompressionStore.retrieve()"]
        H --> I["SQLiteBackend / InMemoryBackend"]
    end

    A --> B
    B --> C
    C --> F
```
Sources: [headroom/ccr/tool_injection.py:37-74](), [headroom/ccr/response_handler.py:121-185](), [headroom/cache/compression_store.py:18-28]()

---

## 2. CompressionStore and Persistence Backends

The `CompressionStore` acts as the repository for all compressed payloads. It guarantees thread-safety and manages expiration TTLs [headroom/cache/compression_store.py:10-14]().

### Key Data Classes
* `CompressionEntry`: A dataclass storing the `hash`, `original_content`, `compressed_content`, token counts, item counts, tool name, tool call ID, and access metadata [headroom/cache/compression_store.py:164-189]().
* `RetrievalEvent`: Tracks access patterns to measure compression effectiveness and trigger downstream TOIN learning [headroom/cache/compression_store.py:183-188]().

### Storage Backends
1. **InMemoryBackend**: A thread-safe dictionary-based store suitable for ephemeral runs [tests/test_compression_store.py:29-30]().
2. **SQLiteBackend**: The default persistent backend. It implements WAL mode (`PRAGMA journal_mode=WAL`), custom busy timeouts, and file permissions enforcement via `ensure_private_file()` to protect sensitive tool outputs on disk [headroom/cache/backends/sqlite.py:1-12](), [headroom/cache/backends/sqlite.py:98-120]().

**Title: Storage Backend Interaction Flow**
```mermaid
sequenceDiagram
    participant CS as "CompressionStore"
    participant SB as "SQLiteBackend"
    participant DB as "ccr_store.db (WAL)"

    CS->>SB: store(hash, entry_json, created_at, ttl)
    SB->>DB: INSERT OR REPLACE INTO ccr_entries
    Note over SB, DB: Enforces 0600 file permissions and 5s busy timeout
    DB-->>SB: commit success
    SB-->>CS: return hash_key
    CS->>SB: retrieve(hash_key)
    SB->>DB: SELECT entry_json FROM ccr_entries WHERE hash = ?
    DB-->>SB: row data
    SB-->>CS: deserialized CompressionEntry
```
Sources: [headroom/cache/compression_store.py:18-28](), [headroom/cache/backends/sqlite.py:72-139]()

---

## 3. Tool Injection and Response Handling

To ensure the LLM can resolve markers, Headroom dynamically injects tool definitions and intercepts response streams [headroom/ccr/tool_injection.py:1-12](), [headroom/ccr/response_handler.py:1-12]().

### Tool Injection (`CCRToolInjector`)
The injector scans message lists for regex patterns matching compression markers (such as `hash=...`) and verifies store ownership [tests/test_ccr_tool_injection.py:62-78](). It provides provider-specific JSON schemas for Anthropic (`input_schema`), OpenAI (`parameters`), OpenAI Responses API (flat function schema), and Google Gemini [headroom/ccr/tool_injection.py:37-148]().

### Response Handler (`CCRResponseHandler`)
The `CCRResponseHandler` manages recursive resolution loops when an LLM emits `headroom_retrieve` tool calls [headroom/ccr/response_handler.py:85-114](). It classifies residual states (`RESIDUAL_CCR_RESOLVED`, `RESIDUAL_CCR_SKIPPED_MIXED`, `RESIDUAL_CCR_ERROR`) to safeguard against malformed mix-tool invocations (#839) [headroom/ccr/response_handler.py:37-54]().

**Title: CCR Response Handler Processing Loop**
```mermaid
graph TD
    A["Incoming LLM Response"] --> B{"CCRResponseHandler.has_ccr_tool_calls()"}
    B -- "False" --> C["Pass-through / Return Response"]
    B -- "True" --> D["CCRResponseHandler.residual_ccr_status()"]
    D --> E{"Mixed Client Tools?"}
    E -- "Yes (#839)" --> F["RESIDUAL_CCR_SKIPPED_MIXED (Pass to Client)"]
    E -- "No" --> G["_parse_ccr_tool_calls()"]
    G --> H["_execute_retrieval() via CompressionStore"]
    H --> I["Append Tool Result to Messages Array"]
    I --> J{"Max Retrieval Rounds Exceeded?"}
    J -- "Yes" --> K["Return Error / Terminate Loop"]
    J -- "No" --> L["Re-invoke LLM API Client"]
    L --> A
```
Sources: [headroom/ccr/response_handler.py:85-163](), [tests/test_proxy/test_anthropic_streaming_ccr_retrieve.py:107-164]()

---

## 4. MCP Server Tools

Headroom exposes its compression capabilities directly to coding agents via an MCP server (`headroom.ccr.mcp_server`) [headroom/ccr/mcp_server.py:1-9]().

### Exposed Tools
* `headroom_compress`: Compresses arbitrary text or code payloads on-demand [headroom/ccr/mcp_server.py:7-74]()
* `headroom_retrieve`: Retrieves original text by hash, bridging local in-memory storage or fallback proxy endpoints [headroom/ccr/mcp_server.py:8-19]()
* `headroom_stats`: Reports session-wide compression savings and cost metrics [headroom/ccr/mcp_server.py:9-75]()

**Title: MCP Server Architecture and Proxy Integration**
```mermaid
graph TD
    subgraph "MCP Client / Host"
        A["Claude Code / Cursor"]
    end

    subgraph "Headroom MCP Server (mcp_server.py)"
        B["HeadroomMCPServer"]
        C["_handle_compress()"]
        D["_retrieve_content()"]
        E["_handle_stats()"]
    end

    subgraph "Shared Storage & Proxy"
        F["CompressionStore Singleton"]
        G["Proxy HTTP Endpoint (/v1/retrieve)"]
    end

    A -- "stdio JSON-RPC" --> B
    B --> C --> F
    B --> D
    D -- "Local Hit" --> F
    D -- "Local Miss" --> G
    B --> E --> F
```
Sources: [headroom/ccr/mcp_server.py:1-21](), [tests/test_ccr_mcp_server.py:56-74]()

---

## 5. Feedback Loop (TOIN Integration)

CCR serves as an operational feedback sensor for the **Tool Output Intelligence Network (TOIN)** [headroom/telemetry/toin.py:1-10]().

* **Failure Detection**: When an LLM executes a `headroom_retrieve` call, it indicates that the automated compression policy was overly aggressive or omitted critical sections [headroom/cache/compression_store.py:6-8]()
* **Access Metrics**: Every retrieval increments `retrieval_count` on the `CompressionEntry` and logs structured `RetrievalEvent` instances [headroom/cache/compression_store.py:183-188]()
* **Observation-Only Policy**: TOIN records these access patterns to refine future compression strategies without altering active prompt cache safety rules [headroom/telemetry/toin.py:3-18]()

Sources: [headroom/cache/compression_store.py:180-189](), [headroom/telemetry/toin.py:1-18]()

---

# Page: Python-Rust Bridge (headroom-core and headroom-py)

# Python-Rust Bridge (headroom-core and headroom-py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RUST_DEV.md](RUST_DEV.md)
- [crates/headroom-core/src/ccr/backends/in_memory.rs](crates/headroom-core/src/ccr/backends/in_memory.rs)
- [crates/headroom-core/src/ccr/backends/mod.rs](crates/headroom-core/src/ccr/backends/mod.rs)
- [crates/headroom-core/src/ccr/backends/redis.rs](crates/headroom-core/src/ccr/backends/redis.rs)
- [crates/headroom-core/src/ccr/backends/sqlite.rs](crates/headroom-core/src/ccr/backends/sqlite.rs)
- [crates/headroom-core/src/ccr/mod.rs](crates/headroom-core/src/ccr/mod.rs)
- [crates/headroom-core/src/lib.rs](crates/headroom-core/src/lib.rs)
- [crates/headroom-core/src/transforms/anchor_selector.rs](crates/headroom-core/src/transforms/anchor_selector.rs)
- [crates/headroom-core/src/transforms/diff_compressor.rs](crates/headroom-core/src/transforms/diff_compressor.rs)
- [crates/headroom-core/src/transforms/pipeline/offloads/diff_offload.rs](crates/headroom-core/src/transforms/pipeline/offloads/diff_offload.rs)
- [crates/headroom-core/src/transforms/smart_crusher/analyzer.rs](crates/headroom-core/src/transforms/smart_crusher/analyzer.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/classifier.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/classifier.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/walker.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/walker.rs)
- [crates/headroom-core/src/transforms/smart_crusher/config.rs](crates/headroom-core/src/transforms/smart_crusher/config.rs)
- [crates/headroom-core/src/transforms/smart_crusher/crusher.rs](crates/headroom-core/src/transforms/smart_crusher/crusher.rs)
- [crates/headroom-core/src/transforms/smart_crusher/crushers.rs](crates/headroom-core/src/transforms/smart_crusher/crushers.rs)
- [crates/headroom-core/src/transforms/smart_crusher/mod.rs](crates/headroom-core/src/transforms/smart_crusher/mod.rs)
- [crates/headroom-core/src/transforms/smart_crusher/orchestration.rs](crates/headroom-core/src/transforms/smart_crusher/orchestration.rs)
- [crates/headroom-core/src/transforms/smart_crusher/planning.rs](crates/headroom-core/src/transforms/smart_crusher/planning.rs)
- [crates/headroom-core/src/transforms/smart_crusher/stats_math.rs](crates/headroom-core/src/transforms/smart_crusher/stats_math.rs)
- [crates/headroom-core/tests/ccr_backends.rs](crates/headroom-core/tests/ccr_backends.rs)
- [crates/headroom-core/tests/live_zone_ccr.rs](crates/headroom-core/tests/live_zone_ccr.rs)
- [crates/headroom-parity/examples/diff_fixture.rs](crates/headroom-parity/examples/diff_fixture.rs)
- [crates/headroom-parity/src/lib.rs](crates/headroom-parity/src/lib.rs)
- [crates/headroom-py/src/lib.rs](crates/headroom-py/src/lib.rs)
- [headroom/transforms/smart_crusher.py](headroom/transforms/smart_crusher.py)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/parity/fixtures/diff_compressor/066bc82007dc2dd4.json](tests/parity/fixtures/diff_compressor/066bc82007dc2dd4.json)
- [tests/parity/fixtures/diff_compressor/2eb4b13b37f376d6.json](tests/parity/fixtures/diff_compressor/2eb4b13b37f376d6.json)
- [tests/parity/fixtures/diff_compressor/5d950a94b8c22480.json](tests/parity/fixtures/diff_compressor/5d950a94b8c22480.json)
- [tests/parity/fixtures/diff_compressor/66c86f64baebfc3f.json](tests/parity/fixtures/diff_compressor/66c86f64baebfc3f.json)
- [tests/parity/fixtures/diff_compressor/88b4d4a7e93014e5.json](tests/parity/fixtures/diff_compressor/88b4d4a7e93014e5.json)
- [tests/parity/fixtures/diff_compressor/97bde326d96a1165.json](tests/parity/fixtures/diff_compressor/97bde326d96a1165.json)
- [tests/parity/fixtures/diff_compressor/da9afe00e9846ce4.json](tests/parity/fixtures/diff_compressor/da9afe00e9846ce4.json)
- [tests/parity/recorder.py](tests/parity/recorder.py)
- [tests/test_content_router_compact_json.py](tests/test_content_router_compact_json.py)
- [tests/test_lossless_then_lossy.py](tests/test_lossless_then_lossy.py)
- [tests/test_smart_crusher_toin_attachment.py](tests/test_smart_crusher_toin_attachment.py)
- [tests/test_transforms/test_smart_crusher_bugs.py](tests/test_transforms/test_smart_crusher_bugs.py)
- [tests/test_transforms/test_smart_crusher_ccr_roundtrip.py](tests/test_transforms/test_smart_crusher_ccr_roundtrip.py)
- [tests/test_transforms/test_text_crusher_routing.py](tests/test_transforms/test_text_crusher_routing.py)

</details>



The Headroom project utilizes a hybrid architecture where high-level orchestration, provider routing, and SDK interfaces are written in Python, while the performance-critical compression logic resides in Rust. This bridge is facilitated by **PyO3**, which exposes the `headroom-core` Rust crate to Python as the `headroom._core` module [crates/headroom-py/src/lib.rs:1-10]().

## Architecture and Data Flow

The bridge serves as an in-process execution layer. By staying in-process, Headroom avoids the latency overhead of IPC, subprocesses, or RPC, which would otherwise negate the performance gains of Rust compression during the proxy's hot path [crates/headroom-py/src/lib.rs:12-14]().

### Natural Language to Code Entity Space: Bridge Overview

The following diagram maps the high-level concepts of the bridge to specific code entities and files.

**Bridge Entity Map**
```mermaid
graph TD
    subgraph "Python Space (headroom-py)"
        PY_COMP["DiffCompressor"] -- "delegates to" --> RU_WRAP["_RustDiffCompressor"]
        PY_CFG["DiffCompressorConfig"] -- "mirrors" --> RU_CFG["_RustDiffCompressorConfig"]
        PY_CORE["headroom._core"] -- "compiled from" --> LIB_RS["crates/headroom-py/src/lib.rs"]
    end

    subgraph "Rust Space (headroom-core)"
        RU_WRAP -- "calls" --> RU_CORE["DiffCompressor"]
        RU_CFG -- "wraps" --> RU_CORE_CFG["DiffCompressorConfig"]
        RU_CORE -- "defined in" --> DIFF_RS["crates/headroom-core/src/transforms/diff_compressor.rs"]
    end

    style PY_CORE stroke-dasharray: 5 5
    style RU_WRAP stroke-dasharray: 5 5
```
Sources: [headroom/transforms/smart_crusher.py:1-16](), [crates/headroom-py/src/lib.rs:1-10](), [crates/headroom-core/src/transforms/diff_compressor.rs:1-10]()

## The headroom._core Module

The `headroom._core` module is the compiled output of the `headroom-py` crate. It provides Python-compatible wrappers for the core transformation logic.

### Key Exposed Components

| Component | Rust Entity | Python Wrapper | Purpose |
| :--- | :--- | :--- | :--- |
| **SmartCrusher** | `RustSmartCrusher` | `SmartCrusher` | JSON array and mixed-content compression [crates/headroom-py/src/lib.rs:24-27]() |
| **DiffCompressor** | `DiffCompressor` | `PyDiffCompressor` | AST-aware and line-based Git diff reduction [crates/headroom-py/src/lib.rs:37-38]() |
| **LogCompressor** | `RustLogCompressor` | `PyLogCompressor` | Build log and terminal output filtering [crates/headroom-py/src/lib.rs:39-41]() |
| **SearchCompressor** | `RustSearchCompressor` | `PySearchCompressor` | Grep/ripgrep output compression [crates/headroom-py/src/lib.rs:42-44]() |
| **TextCrusher** | `RustTextCrusher` | `PyTextCrusher` | Generic text summarization [crates/headroom-py/src/lib.rs:45-48]() |
| **OpenAI Responses** | `rust_compress_openai_responses_live_zone` | `compress_openai_responses_live_zone` | Live zone optimization for OpenAI [crates/headroom-py/src/lib.rs:33-36]() |

Sources: [crates/headroom-py/src/lib.rs:21-48](), [headroom/transforms/smart_crusher.py:1-16]()

### Implementation Detail: SmartCrusher Bridge

The Python implementation of `SmartCrusher` has been retired in favor of the Rust-backed version via PyO3 [headroom/transforms/smart_crusher.py:1-10](). The public dataclass surface is retained in Python for drop-in compatibility, but execution delegates to `headroom._core.SmartCrusher` [headroom/transforms/smart_crusher.py:11-15](). 

The bridge handles complex JSON structures by converting Python objects to `serde_json::Value`, executing the Rust logic, and reconstructing Python dictionaries containing results such as `ccr_hash`, `strategy_info`, and `compacted` data [crates/headroom-py/src/lib.rs:69-92](). Furthermore, the bridge bridges external Python systems like **TOIN** (cross-user pattern learning) by invoking `toin.record_compression()` following real compression events [headroom/transforms/smart_crusher.py:23-27](), and honors CCR marker configuration flags [headroom/transforms/smart_crusher.py:28-34]().

Sources: [headroom/transforms/smart_crusher.py:1-42](), [crates/headroom-py/src/lib.rs:69-92](), [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:118-140]()

## GIL Release and Performance

To ensure that heavy compression tasks do not block the Python interpreter's Global Interpreter Lock (GIL), long-running Rust operations execute within thread release boundaries, allowing the FastAPI proxy server to continue servicing other I/O-bound requests concurrently.

**Request Lifecycle and GIL State**
```mermaid
sequenceDiagram
    participant P as "PythonFastAPI"
    participant B as "PyO3Bridge"
    participant R as "RustCore"

    P->>B: "Call compress(content)"
    Note over B: "Convert PyObject to serde_json::Value"
    B->>R: "Release GIL / Invoke Rust Logic"
    Note right of R: "SmartCrusher / DiffCompressor Execution"
    R-->>B: "Return Result Struct"
    Note over B: "Re-acquire GIL"
    B->>P: "Return Python Dataclass"
```
Sources: [crates/headroom-py/src/lib.rs:12-15](), [headroom/transforms/smart_crusher.py:11-15]()

## Rust Pipeline Orchestrator and Offloads

The `headroom-core` crate contains the Rust implementation of various compression transforms, offloading CPU-bound tasks from the Python main thread.

### DiffCompressor Offload

The `DiffCompressor` in Python delegates its `compress` execution directly to `headroom._core.DiffCompressor` [crates/headroom-py/src/lib.rs:37-38](). The Rust implementation handles parsing unified diffs, capping files and hunks, trimming context lines, and generating CCR cache keys [crates/headroom-core/src/transforms/diff_compressor.rs:1-14]().

Sources: [crates/headroom-py/src/lib.rs:37-38](), [crates/headroom-core/src/transforms/diff_compressor.rs:1-14]()

### Relevance Scoring

Relevance scoring is critical for lossy compression algorithms like `SmartCrusher` and `DiffCompressor` when determining which parts of content to preserve.

**Hybrid Relevance Scorer**
```mermaid
graph TD
    A["InputContentAndContext"] --> B["HybridScorer"]
    B --> C["EmbeddingScorer"]
    B --> D["BM25Scorer"]
    C -- "SemanticSimilarity" --> E["RelevanceScore"]
    D -- "KeywordOverlap" --> E
    E --> F["CompressionDecision"]
```
The `HybridScorer` combines semantic relevance and keyword-based relevance [crates/headroom-core/src/relevance/hybrid.rs:1-10]().

*   **EmbeddingScorer**: Computes cosine similarity between content snippets and user query context using fastembed-rs and ONNX Runtime [crates/headroom-core/src/relevance/embedding.rs:1-28]().
*   **BM25Scorer**: Provides a fast, dependency-light keyword overlap scoring fallback [crates/headroom-core/src/relevance/bm25.rs:1-10]().

Sources: [crates/headroom-core/src/relevance/mod.rs:1-10](), [crates/headroom-core/src/relevance/embedding.rs:1-28](), [crates/headroom-core/src/relevance/bm25.rs:1-10](), [crates/headroom-core/src/relevance/hybrid.rs:1-10]()

## Parity Test Framework

The `headroom-parity` crate ensures that the Rust implementation remains byte-faithful to the original Python logic, safeguarding provider-side cache stability [crates/headroom-parity/src/lib.rs:1-8]().

### Fixture System and Comparators

1.  **Recording**: Python tests record inputs, configurations, and outputs using `recorder.py` [crates/headroom-parity/src/lib.rs:16-28]().
2.  **Execution**: The Rust `TransformComparator` trait executes recorded inputs against the Rust port [crates/headroom-parity/src/lib.rs:38-48]().
3.  **Validation**: `compare_fixture` validates Rust outputs against Python fixtures, applying `f64` normalization to account for serialization precision differences [crates/headroom-parity/src/lib.rs:50-83]().

The framework supports comparators for `log_compressor`, `diff_compressor`, `smart_crusher`, `tokenizer`, `content_detector`, and `text_crusher`, using stub macros for unported modules [crates/headroom-parity/src/lib.rs:1-8, 163-183]().

Sources: [crates/headroom-parity/src/lib.rs:1-183]()

## Build and CI Integration

The bridge is built using `maturin`. Developers can use local build scripts or `Makefile` targets to compile the Rust extension [RUST_DEV.md:30-43]().

### CI Gating

Workflows enforce code quality via:
*   **Cargo Clippy & Test**: Static analysis and unit testing for `headroom-core` [RUST_DEV.md:36-42]().
*   **Parity Checks**: Running `headroom-parity` suites to prevent behavioral drift [RUST_DEV.md:37]().

Sources: [RUST_DEV.md:30-43](), [Makefile:1-145]()

---

# Page: CLI and Agent Integration

# CLI and Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/install-native-e2e.yml](.github/workflows/install-native-e2e.yml)
- [.github/workflows/merge-conflicts.yml](.github/workflows/merge-conflicts.yml)
- [.github/workflows/wrap-native-e2e.yml](.github/workflows/wrap-native-e2e.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/content/docs/mcp.mdx](docs/content/docs/mcp.mdx)
- [headroom/cli/__init__.py](headroom/cli/__init__.py)
- [headroom/cli/inspect.py](headroom/cli/inspect.py)
- [headroom/cli/main.py](headroom/cli/main.py)
- [headroom/cli/mcp.py](headroom/cli/mcp.py)
- [headroom/providers/kimi/__init__.py](headroom/providers/kimi/__init__.py)
- [headroom/providers/kimi/runtime.py](headroom/providers/kimi/runtime.py)
- [headroom/proxy/__init__.py](headroom/proxy/__init__.py)
- [scripts/sync-plugin-versions.py](scripts/sync-plugin-versions.py)
- [tests/fixtures/headroom-issue-3054.json](tests/fixtures/headroom-issue-3054.json)
- [tests/fixtures/headroom-issue-3570.json](tests/fixtures/headroom-issue-3570.json)
- [tests/test_cli/test_mcp.py](tests/test_cli/test_mcp.py)
- [tests/test_cli/test_mcp_reconcile.py](tests/test_cli/test_mcp_reconcile.py)
- [tests/test_cli/test_serena_reconcile.py](tests/test_cli/test_serena_reconcile.py)
- [tests/test_cli/test_wrap_dead_marker_selfheal.py](tests/test_cli/test_wrap_dead_marker_selfheal.py)
- [tests/test_cli/test_wrap_foreign_listener.py](tests/test_cli/test_wrap_foreign_listener.py)
- [tests/test_cli/test_wrap_kimi.py](tests/test_cli/test_wrap_kimi.py)
- [tests/test_cli/test_wrap_openclaw.py](tests/test_cli/test_wrap_openclaw.py)
- [tests/test_cli_inspect.py](tests/test_cli_inspect.py)
- [tests/test_proxy_package_init.py](tests/test_proxy_package_init.py)
- [tests/test_proxy_scalability.py](tests/test_proxy_scalability.py)

</details>



The `headroom` CLI provides a suite of tools for integrating context optimization into existing AI agent workflows. It handles proxy lifecycle management, persistent configuration of third-party coding agents, and offline learning from agent sessions [headroom/cli/main.py:51-64]().

### Overview of Integration Patterns

Headroom integrates with agents using two primary patterns:
1. **Ephemeral Wrapping (Pattern-A/B):** Launching an agent within a managed proxy session using `headroom wrap` [headroom/cli/wrap.py:1-15]().
2. **Persistent Configuration:** Permanently modifying agent configuration files to point to a Headroom proxy using `headroom init` or `headroom install` [headroom/cli/main.py:101-125]().

### Agent Integration Architecture

The diagram below illustrates how the CLI bridges the gap between high-level agent commands and the underlying proxy and memory systems.

**CLI-to-Proxy Integration**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent Interface)"
        A["'headroom wrap claude'"]
        B["'headroom learn'"]
    end

    subgraph "Code EntitySpace (headroom-ai)"
        direction TB
        C["headroom.cli.wrap.main"]
        D["headroom.cli.learn.Scanner"]
        E["headroom.proxy.server.create_app"]
        F["headroom.agent_savings.get_profile"]
        G["headroom.providers.codex.recovery.recover_codex_state"]
    end

    A --> C
    C --> F
    F --> E
    B --> D
    D --> G
```
Sources: [headroom/cli/wrap.py:1-15](), [headroom/cli/main.py:51-64](), [headroom/cli/__init__.py:15-32]()

---

## Subsystems

### headroom wrap: Ephemeral Agent Proxying
The `wrap` command provides a zero-config way to run coding agents through Headroom. It manages a temporary proxy instance, injects necessary environment variables (e.g., `ANTHROPIC_BASE_URL` for Claude Code), and handles signal forwarding to ensure the proxy shuts down when the agent exits. The `headroom wrap` command supports a wide array of agents including Claude, Codex, Copilot, Aider, Cursor, and OpenClaw [headroom/cli/main.py:101-125]().

* **Pattern-A:** Headroom launches the agent as a subprocess (e.g., `headroom wrap aider`).
* **Pattern-B:** Headroom runs as a watcher while the user configures the agent manually (e.g., `headroom wrap cursor`).

For details, see [headroom wrap: Ephemeral Agent Proxying](#4.1).

Sources: [headroom/cli/wrap.py:1-15](), [headroom/cli/main.py:101-125]()

### headroom init: Persistent Agent Configuration
For users who prefer a permanent setup, `headroom init` and `headroom install` detect installed agents and perform idempotent mutations on their configuration files [headroom/cli/main.py:101-125](). This includes setting up custom model providers or modifying local agent settings. It also manages the lifecycle of the Headroom MCP server, which can be installed into agent configs via `headroom mcp install` [headroom/cli/mcp.py:58-75]().

For details, see [headroom init: Persistent Agent Configuration](#4.2).

Sources: [headroom/cli/main.py:101-125](), [headroom/cli/mcp.py:58-75]()

### RTK (Rust Token Killer) and Output Shaping
Headroom includes specialized tools to control agent verbosity and token consumption. **RTK** is a high-performance utility that rewrites CLI command outputs before the agent sees them. The **Output Shaper** steers the LLM to provide concise responses, reducing output token costs by trimming ceremony or restated code. These are often injected as part of the agent's tool environment during a `wrap` session [headroom/cli/main.py:101-125]().

For details, see [RTK (Rust Token Killer) and Output Shaping](#4.3).

Sources: [headroom/cli/main.py:101-125]()

### headroom learn: Session Analysis and Failure Learning
The `learn` subsystem analyzes historical agent conversation logs to identify patterns of failure or inefficiency [headroom/cli/main.py:101-125](). It mines failed sessions and writes corrections to project-level files to prevent future errors.

For details, see [headroom learn: Session Analysis and Failure Learning](#4.4).

Sources: [headroom/cli/main.py:101-125]()

---

## CLI Command Summary

| Command | Purpose | Key Entry Point |
| :--- | :--- | :--- |
| `headroom wrap` | Launch agent with ephemeral proxy | [headroom/cli/wrap.py:1-15]() |
| `headroom proxy` | Start the optimization proxy server | [headroom/cli/main.py:101-125]() |
| `headroom learn` | Analyze logs for failure learning | [headroom/cli/main.py:101-125]() |
| `headroom perf` | Analyze proxy performance and savings | [headroom/cli/main.py:101-125]() |
| `headroom doctor` | Health check for routing and setup | [headroom/cli/main.py:101-125]() |
| `headroom mcp` | Manage MCP server for agent integration | [headroom/cli/mcp.py:18-55]() |

Sources: [headroom/cli/main.py:101-125](), [headroom/cli/mcp.py:18-55]()

### Self-Update and Environment Setup
The CLI includes an update checker that detects the installation method and provides upgrade guidance [headroom/cli/main.py:88-97](). It also applies file-backed settings from `settings.json` to the process environment at startup [headroom/cli/main.py:65-76]().

**Install Method and Update Flow**
```mermaid
graph TD
    A["headroom.cli.main.main"] --> B["headroom.settings_store.apply_to_environ"]
    A --> C["headroom.update_check.maybe_check_async"]
    C --> D{"Update Available?"}
    D -- Yes --> E["Prompt: 'headroom update'"]
    E --> F["headroom.cli.update.main"]
```
Sources: [headroom/cli/main.py:65-97](), [headroom/cli/__init__.py:15-32]()

---
**Child Pages:**
* [headroom wrap: Ephemeral Agent Proxying](#4.1)
* [headroom init: Persistent Agent Configuration](#4.2)
* [RTK (Rust Token Killer) and Output Shaping](#4.3)
* [headroom learn: Session Analysis and Failure Learning](#4.4)

---

# Page: headroom wrap: Ephemeral Agent Proxying

# headroom wrap: Ephemeral Agent Proxying

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/codex-recovery.mdx](docs/content/docs/codex-recovery.mdx)
- [docs/content/docs/opencode.mdx](docs/content/docs/opencode.mdx)
- [e2e/wrap/run.py](e2e/wrap/run.py)
- [headroom/cli/init.py](headroom/cli/init.py)
- [headroom/cli/port_discovery.py](headroom/cli/port_discovery.py)
- [headroom/cli/recover.py](headroom/cli/recover.py)
- [headroom/cli/wrap.py](headroom/cli/wrap.py)
- [headroom/pipeline.py](headroom/pipeline.py)
- [headroom/providers/aider/runtime.py](headroom/providers/aider/runtime.py)
- [headroom/providers/codex/install.py](headroom/providers/codex/install.py)
- [headroom/providers/codex/recovery.py](headroom/providers/codex/recovery.py)
- [headroom/providers/copilot/wrap.py](headroom/providers/copilot/wrap.py)
- [headroom/providers/opencode/config.py](headroom/providers/opencode/config.py)
- [headroom/providers/opencode/runtime.py](headroom/providers/opencode/runtime.py)
- [headroom/proxy/conversation_savings.py](headroom/proxy/conversation_savings.py)
- [headroom/proxy/hard_watchdog.py](headroom/proxy/hard_watchdog.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_canonical_pipeline.py](tests/test_canonical_pipeline.py)
- [tests/test_cli/test_init_cli.py](tests/test_cli/test_init_cli.py)
- [tests/test_cli/test_port_alignment.py](tests/test_cli/test_port_alignment.py)
- [tests/test_cli/test_proxy_port_preflight.py](tests/test_cli/test_proxy_port_preflight.py)
- [tests/test_cli/test_recover_codex.py](tests/test_cli/test_recover_codex.py)
- [tests/test_cli/test_wrap_aider.py](tests/test_cli/test_wrap_aider.py)
- [tests/test_cli/test_wrap_codex.py](tests/test_cli/test_wrap_codex.py)
- [tests/test_cli/test_wrap_helpers.py](tests/test_cli/test_wrap_helpers.py)
- [tests/test_cli/test_wrap_opencode.py](tests/test_cli/test_wrap_opencode.py)
- [tests/test_cli/test_wrap_persistent.py](tests/test_cli/test_wrap_persistent.py)
- [tests/test_copilot_native_mode.py](tests/test_copilot_native_mode.py)
- [tests/test_hard_watchdog.py](tests/test_hard_watchdog.py)
- [tests/test_install/test_codex_install.py](tests/test_install/test_codex_install.py)
- [tests/test_install/test_providers.py](tests/test_install/test_providers.py)
- [tests/test_provider_aider.py](tests/test_provider_aider.py)
- [tests/test_provider_claude.py](tests/test_provider_claude.py)
- [tests/test_provider_codex_install.py](tests/test_provider_codex_install.py)
- [tests/test_provider_copilot_wrap.py](tests/test_provider_copilot_wrap.py)
- [tests/test_provider_cursor.py](tests/test_provider_cursor.py)
- [tests/test_provider_openclaw_wrap.py](tests/test_provider_openclaw_wrap.py)
- [tests/test_provider_package_init.py](tests/test_provider_package_init.py)
- [tests/test_provider_registry_extended.py](tests/test_provider_registry_extended.py)
- [tests/test_providers_opencode_config.py](tests/test_providers_opencode_config.py)
- [tests/test_providers_opencode_install.py](tests/test_providers_opencode_install.py)
- [tests/test_proxy/test_conversation_savings.py](tests/test_proxy/test_conversation_savings.py)
- [tests/test_proxy_healthchecks.py](tests/test_proxy_healthchecks.py)

</details>



The `headroom wrap` command provides a zero-config mechanism to run AI coding agents through the Headroom context optimization layer. It manages the lifecycle of a local proxy, injects the necessary environment variables or configuration files into the agent's process, and ensures that all LLM traffic is compressed and attributed to the correct project [headroom/cli/wrap.py:1-18]().

## Execution Patterns

Headroom supports two primary patterns for wrapping agents:

### Pattern A: Subprocess Wrapping
In this pattern, Headroom launches the agent as a child process. It sets up the proxy first, then executes the agent with modified environment variables (e.g., `ANTHROPIC_BASE_URL` or `OPENAI_BASE_URL`) pointing to the local proxy [headroom/cli/wrap.py:1-18](). This is the default for agents like `claude`, `aider`, `mistral-vibe`, and `opencode` [headroom/cli/wrap.py:72-111]().

### Pattern B: Proxy Watcher (Plugin/Config Injection)
For agents that cannot be easily launched as a subprocess or require persistent configuration (like Cursor, VS Code, or OpenClaw), `headroom wrap` performs "idempotent config injection." It modifies the agent's configuration files to point to Headroom and may start a background proxy watcher to maintain the session [headroom/cli/wrap.py:6-15](), [headroom/cli/wrap.py:132-153]().

Sources: [headroom/cli/wrap.py:1-18](), [headroom/cli/wrap.py:72-111](), [headroom/cli/wrap.py:132-153]()

## Proxy Lifecycle Management

The `_ensure_proxy` function is responsible for ensuring a Headroom proxy is available before the agent starts [headroom/cli/wrap.py:114]().

1. **Detection**: It checks if a proxy is already running on the target port using `_check_proxy` [tests/test_cli/test_wrap_persistent.py:43]().
2. **Recovery**: If a persistent deployment (installed via `headroom init`) is detected but unhealthy, `_ensure_proxy` attempts to recover it. This involves checking for a `DeploymentManifest` and restarting the associated supervisor [tests/test_cli/test_wrap_persistent.py:29-55]().
3. **Ephemeral Launch**: If no proxy exists or a persistent one cannot be recovered, `_ensure_proxy` starts a new ephemeral proxy process using `_start_proxy` [headroom/cli/wrap.py:114]().
4. **Signal Handling**: The `wrap` command registers signal handlers for `SIGINT` and `SIGTERM` to gracefully shut down the ephemeral proxy and restore any mutated configuration files [headroom/cli/wrap.py:29](), [tests/test_cli/test_wrap_helpers.py:18-19]().

### Data Flow: Agent Launch

The following diagram illustrates the initialization and execution flow when wrapping a subprocess-based agent, bridging natural language concepts to explicit code entities like `_ensure_proxy` and `TransformPipeline.apply()`.

**Agent Subprocess Wrapping Flow**
```mermaid
sequenceDiagram
    participant CLI as "headroom.cli.wrap"
    participant Proxy as "HeadroomProxy (Ephemeral)"
    participant Agent as "Coding Agent (Claude/Codex)"
    participant LLM as "LLM Provider (Anthropic/OpenAI)"

    CLI->>CLI: "_ensure_proxy(port, project_id)"
    activate CLI
    CLI->>Proxy: "_start_proxy(port, project_id)"
    activate Proxy
    Proxy-->>CLI: "Proxy Ready (http://127.0.0.1:port)"
    CLI->>CLI: "_build_launch_env(agent_type, proxy_url)"
    Note over CLI: "Sets ANTHROPIC_BASE_URL=http://127.0.0.1:port/p/<project_id>"
    CLI->>Agent: "subprocess.Popen(agent_cmd, env=launch_env)"
    activate Agent
    Agent->>Proxy: "POST /v1/messages (Full Context)"
    activate Proxy
    Proxy->>Proxy: "TransformPipeline.apply() (Compression)"
    Proxy->>LLM: "POST /v1/messages (Compressed)"
    activate LLM
    LLM-->>Proxy: "LLM Response"
    deactivate LLM
    Proxy-->>Agent: "Proxy Response"
    deactivate Proxy
    Agent->>CLI: "Agent Exits"
    deactivate Agent
    CLI->>Proxy: "SIGTERM (Cleanup ephemeral proxy)"
    deactivate Proxy
    deactivate CLI
```
Sources: [headroom/cli/wrap.py:1-18](), [headroom/cli/wrap.py:31-33](), [headroom/cli/wrap.py:114](), [tests/test_cli/test_wrap_helpers.py:18-19](), [tests/test_cli/test_wrap_persistent.py:29-55]()

## Idempotent Config Injection

For agents with file-based configuration, `headroom wrap` uses markers to safely inject and remove settings.

### OpenAI Codex Example
For the Codex CLI, Headroom modifies `~/.codex/config.toml`. It uses specific markers like `_CODEX_TOP_LEVEL_MARKER` and `_CODEX_END_MARKER` to wrap the `model_provider` and `base_url` overrides [tests/test_cli/test_wrap_codex.py:62-69]().
* **Backup**: Before the first modification, `_snapshot_codex_config_if_unwrapped` creates a `.headroom-backup` of the config [tests/test_cli/test_wrap_codex.py:160-171]().
* **Restoration**: Upon exit or `headroom unwrap`, the `_strip_codex_headroom_blocks` function uses regex to remove only the Headroom-injected sections, preserving user settings [tests/test_cli/test_wrap_codex.py:66-78]().

### OpenCode Example
For OpenCode, configuration is managed via `inject_opencode_provider_config` modifying `opencode.json` to add a `headroom` provider [tests/test_providers_opencode_config.py:10-18](). It uses structured markers for idempotent injection [tests/test_providers_opencode_config.py:113-117]().
* **Attribution**: The injected provider includes a `baseURL` pointing to the local proxy and a pre-defined map of supported models [tests/test_providers_opencode_config.py:123-137]().

### Claude Code & Remote Control
When wrapping `claude`, Headroom handles the "Remote Control" gate introduced in Claude Code [headroom/providers/claude/runtime.py:80-86](). If required, Headroom detects if a `/rc` suffix is needed in the `ANTHROPIC_BASE_URL` to maintain functionality [headroom/cli/wrap.py:89-113]().

Sources: [tests/test_cli/test_wrap_codex.py:62-171](), [tests/test_providers_opencode_config.py:10-18](), [headroom/providers/claude/runtime.py:80-86](), [headroom/cli/wrap.py:89-113]()

## Per-Project Attribution and Savings

Headroom uses project-level attribution to track token savings per directory.
* **Project Prefixing**: The project resolution utilities ensure that requests flowing through the proxy are tagged with a unique hash derived from the current working directory [tests/test_cli/test_wrap_helpers.py:31]().
* **Agent Savings Profiles**: Specific agents are assigned default savings targets to optimize the compression-to-latency ratio via environment defaults [headroom/agent_savings.py:68-70]().

Sources: [tests/test_cli/test_wrap_helpers.py:31](), [headroom/agent_savings.py:68-70]()

## Code Entity Map

The following diagram maps logical wrapping components to their implementation classes and functions across the codebase.

**Wrapping Entity Map**
```mermaid
graph TD
    subgraph "CLI Layer [headroom/cli/wrap.py]"
        WrapMain["wrap (Click Command)"]
        EnsureProxy["_ensure_proxy"]
        BuildLaunchEnv["_build_launch_env"]
        SignalHandler["_handle_signal"]
    end

    subgraph "Provider-Specific Logic"
        CodexWrap["headroom.providers.codex"]
        CopilotWrap["headroom.providers.copilot"]
        OpenClawWrap["headroom.providers.openclaw"]
        ClaudeWrap["headroom.providers.claude"]
        OpenCodeWrap["headroom.providers.opencode"]
    end

    subgraph "Configuration Management"
        InjectOpenCode["inject_opencode_provider_config"]
        StripOpenCode["strip_opencode_headroom_blocks"]
        SnapshotOpenCode["snapshot_opencode_config_if_unwrapped"]
        RetagCodex["retag_to_headroom"]
        RestoreCodex["retag_to_native"]
        ResolveCopilot["resolve_subscription_bearer_token_details"]
    end

    WrapMain --> EnsureProxy
    WrapMain --> BuildLaunchEnv
    WrapMain --> SignalHandler

    BuildLaunchEnv --> ClaudeWrap
    BuildLaunchEnv --> CodexWrap
    BuildLaunchEnv --> CopilotWrap
    BuildLaunchEnv --> OpenCodeWrap

    CodexWrap --> RetagCodex
    CodexWrap --> RestoreCodex

    CopilotWrap --> ResolveCopilot

    OpenCodeWrap --> InjectOpenCode
    OpenCodeWrap --> StripOpenCode
    OpenCodeWrap --> SnapshotOpenCode
```
Sources: [headroom/cli/wrap.py:72-160](), [headroom/providers/codex/threads.py:24-25](), [headroom/providers/opencode/config.py:10-18](), [headroom/copilot_auth.py:83]()

## Technical Reference

| Function/Class | File | Description |
| :--- | :--- | :--- |
| `_ensure_proxy` | [headroom/cli/wrap.py:114]() | Orchestrates proxy startup or recovery of persistent services. |
| `_build_launch_env` | [headroom/cli/wrap.py:72-141]() | Generates environment variables for agents (e.g., Aider, Codex, Grok). |
| `inject_opencode_provider_config` | [headroom/providers/opencode/config.py:14]() | Injects Headroom proxy configuration into `opencode.json`. |
| `strip_opencode_headroom_blocks` | [headroom/providers/opencode/config.py:17]() | Removes Headroom-specific blocks from `opencode.json` during unwrap. |
| `retag_to_headroom` | [headroom/providers/codex/threads.py:24]() | Updates Codex SQLite database to attribute threads to Headroom. |
| `resolve_subscription_bearer_token_details` | [headroom/copilot_auth.py:83]() | Resolves GitHub Copilot authentication tokens and API URLs. |
| `_run_proxy_only_watcher` | [tests/test_cli/test_wrap_helpers.py:146-148]() | Background loop for agents that require an external proxy (e.g., Cursor). |

Sources: [headroom/cli/wrap.py:72-141](), [headroom/copilot_auth.py:83](), [headroom/providers/codex/threads.py:24-25](), [headroom/providers/opencode/config.py:10-18](), [tests/test_cli/test_wrap_helpers.py:146-148]()

---

# Page: headroom init: Persistent Agent Configuration

# headroom init: Persistent Agent Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.serena/.gitignore](.serena/.gitignore)
- [.serena/project.yml](.serena/project.yml)
- [docs/content/docs/persistent-installs.mdx](docs/content/docs/persistent-installs.mdx)
- [headroom/cli/install.py](headroom/cli/install.py)
- [headroom/install/models.py](headroom/install/models.py)
- [headroom/install/paths.py](headroom/install/paths.py)
- [headroom/install/planner.py](headroom/install/planner.py)
- [headroom/install/providers.py](headroom/install/providers.py)
- [headroom/install/runtime.py](headroom/install/runtime.py)
- [headroom/install/supervisors.py](headroom/install/supervisors.py)
- [headroom/integrations/strands/__init__.py](headroom/integrations/strands/__init__.py)
- [headroom/integrations/strands/bundle.py](headroom/integrations/strands/bundle.py)
- [headroom/mcp_registry/__init__.py](headroom/mcp_registry/__init__.py)
- [headroom/mcp_registry/antigravity.py](headroom/mcp_registry/antigravity.py)
- [headroom/mcp_registry/base.py](headroom/mcp_registry/base.py)
- [headroom/mcp_registry/claude.py](headroom/mcp_registry/claude.py)
- [headroom/mcp_registry/codex.py](headroom/mcp_registry/codex.py)
- [headroom/mcp_registry/grok.py](headroom/mcp_registry/grok.py)
- [headroom/mcp_registry/install.py](headroom/mcp_registry/install.py)
- [headroom/mcp_registry/ledger.py](headroom/mcp_registry/ledger.py)
- [headroom/mcp_registry/opencode.py](headroom/mcp_registry/opencode.py)
- [headroom/providers/install_registry.py](headroom/providers/install_registry.py)
- [headroom/providers/opencode/install.py](headroom/providers/opencode/install.py)
- [tests/test_cli/conftest.py](tests/test_cli/conftest.py)
- [tests/test_cli/test_install_cli.py](tests/test_cli/test_install_cli.py)
- [tests/test_cli/test_serena_disable.py](tests/test_cli/test_serena_disable.py)
- [tests/test_cli/test_serena_migrate.py](tests/test_cli/test_serena_migrate.py)
- [tests/test_cli/test_wrap_serena_boost.py](tests/test_cli/test_wrap_serena_boost.py)
- [tests/test_install/test_paths.py](tests/test_install/test_paths.py)
- [tests/test_install/test_planner.py](tests/test_install/test_planner.py)
- [tests/test_install/test_runtime.py](tests/test_install/test_runtime.py)
- [tests/test_install/test_supervisors.py](tests/test_install/test_supervisors.py)
- [tests/test_mcp_registry/test_claude_registrar.py](tests/test_mcp_registry/test_claude_registrar.py)
- [tests/test_mcp_registry/test_codex_registrar.py](tests/test_mcp_registry/test_codex_registrar.py)
- [tests/test_mcp_registry/test_grok_registrar.py](tests/test_mcp_registry/test_grok_registrar.py)
- [tests/test_mcp_registry/test_install.py](tests/test_mcp_registry/test_install.py)
- [tests/test_mcp_registry/test_ledger.py](tests/test_mcp_registry/test_ledger.py)
- [tests/test_mcp_registry/test_removal_failures.py](tests/test_mcp_registry/test_removal_failures.py)
- [tests/test_mcp_registry_opencode.py](tests/test_mcp_registry_opencode.py)
- [tests/test_wrap_code_memory.py](tests/test_wrap_code_memory.py)

</details>



The `headroom init` and underlying install subsystem provide a durable, multi-session integration of Headroom into coding agents and local environments. Unlike ephemeral execution wrappers (`headroom wrap`), persistent installation modifies agent configuration files, registers model providers, injects lifecycle hooks, and configures OS-level runtime supervisors (`systemd`, `launchd`, or Windows Task Scheduler) or container engines (`Docker` / `Podman`) to ensure automated proxy availability [headroom/cli/install.py:1-41](), [headroom/install/planner.py:139-188]().

---

## 1. Initialization Lifecycle and Target Detection

Persistent deployments are driven by a `DeploymentManifest` object that records configuration scopes, runtime kinds, target binaries, and environment variables [headroom/install/models.py](), [headroom/install/planner.py:139-188]().

### 1.1. Automated Target Probing
When provisioning a deployment, Headroom automatically scans the host environment for installed coding agents using `detect_targets()` [headroom/install/planner.py:54-70](). This function iterates through `SUPPORTED_TARGETS`—including Claude Code, Copilot, Codex, Aider, Cursor, OpenCode, and OpenClaw—checking binary existence via `shutil.which()` [headroom/install/planner.py:28-70](). Special targets like Antigravity are detected via registrar-specific markers [headroom/install/planner.py:73-86]().

Resolved targets are filtered against requested parameters using `resolve_targets()`, which enforces scope constraints (e.g., restricting provider-scope deployments to supported subsets) [headroom/install/planner.py:88-131]().

### 1.2. Scoping and Manifest Building
The planner constructs a normalized `DeploymentManifest` via `build_manifest()`, determining the execution runtime (Python vs. Docker), supervisor tier, and per-tool environment variable blocks (`build_tool_envs`) [headroom/install/planner.py:134-188]().

### Data Flow: Initialization Detection and Manifest Planning

**Diagram: Init Target Resolution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["headroom_init_command"]
    end

    subgraph "Code Entity Space"
        Planner["headroom.install.planner:build_manifest"]
        Prober["headroom.install.planner:detect_targets"]
        Resolver["headroom.install.planner:resolve_targets"]
        Manifest["headroom.install.models:DeploymentManifest"]
        ClaudeReg["headroom.mcp_registry.claude:ClaudeRegistrar"]
        CodexReg["headroom.mcp_registry.codex:_TomlMarkerRegistrar"]
        
        UserCmd --> Planner
        Planner --> Prober
        Prober -->|shutil.which| ClaudeReg
        Prober -->|shutil.which| CodexReg
        Planner --> Resolver
        Resolver --> Manifest
    end
```
**Sources:**
- [headroom/install/planner.py:28-70]()
- [headroom/install/planner.py:88-131]()
- [headroom/install/planner.py:139-188]()

---

## 2. Per-Agent Configuration Injection and MCP Registrars

Headroom integrates with coding agents by managing MCP (Model Context Protocol) servers and configuration files through dedicated registrars [headroom/mcp_registry/claude.py:66-125](), [headroom/mcp_registry/codex.py:130-157]().

### 2.1. Claude Code Integration
Managed via `ClaudeRegistrar`, Headroom interacts with modern configurations (`~/.claude.json`) and legacy files (`~/.claude/mcp.json`) [headroom/mcp_registry/claude.py:66-118](). It supports both `user` scope (machine-wide) and `local` scope (project-specific) [headroom/mcp_registry/claude.py:72-100](). The registrar can delegate writes directly to the `claude mcp add` CLI when available or fall back to direct JSON tree manipulation [headroom/mcp_registry/claude.py:130-205]().

### 2.2. Codex (OpenAI) Integration
Codex stores MCP server specifications and configuration tables inside `config.toml` under `$CODEX_HOME` or `~/.codex/` [headroom/mcp_registry/codex.py:1-11](). `_TomlMarkerRegistrar` uses strict marker blocks (`# --- Headroom MCP server ---`) to inject and update configurations idempotently [headroom/mcp_registry/codex.py:39-53](), [headroom/mcp_registry/codex.py:130-157](). It features an `_evict_foreign_tables` safety mechanism that relocates unowned TOML blocks outside the marker span to prevent accidental data loss [headroom/mcp_registry/codex.py:75-105](), supported by a fail-closed validator (`_only_server_changed`) [headroom/mcp_registry/codex.py:116-128]().

### 2.3. Codex SQLite Thread Retagger
When switching a Codex installation to route through Headroom, existing conversation history files can become orphaned due to provider ID discrepancies. Headroom executes SQLite database migrations via `retag_to_headroom` to transparently re-associate historical threads with the Headroom provider [headroom/cli/install.py:46]().

**Sources:**
- [headroom/mcp_registry/claude.py:66-125]()
- [headroom/mcp_registry/codex.py:39-128]()
- [headroom/mcp_registry/codex.py:130-157]()

---

## 3. The Mutation Engine, Runtime Supervisors, and Hook Lifecycle

Headroom maintains proxy durability across reboots by coupling agent configuration mutations with OS-level runtime supervisors or container engines [headroom/install/runtime.py:138-195](), [headroom/install/supervisors.py:141-175]().

### 3.1. Runtime Launchers and Container Policies
The runtime builder `build_runtime_command()` generates execution strings for native Python execution or Docker/Podman environments [headroom/install/runtime.py:138-195](). For containerized deployments, it maps standard filesystem paths (`~/.headroom`, `~/.claude`, `~/.codex`, etc.), configures loopback binding policies (`0.0.0.0` inside container published to `127.0.0.1`), and applies container runtime detection (such as `--userns=keep-id` for rootless Podman) [headroom/install/runtime.py:68-195]().

### 3.2. Supervisor Scripts and Self-Healing Bootstrapping
`render_runner_scripts()` generates OS-specific watchdog and execution scripts (`install agent run` and `install agent ensure`) [headroom/install/supervisors.py:141-175](). For macOS `launchd`, supervisor installation includes robust bootstrapping logic (`_bootstrap_with_retry`) that rides out asynchronous file-descriptor release delays (`EIO` error windows) [headroom/install/supervisors.py:60-84]().

### Data Flow: Hook Execution Lifecycle

**Diagram: Agent Hook Lifecycle**
```mermaid
sequenceDiagram
    participant Agent as "CodingAgent"
    participant Hook as "EnsureHook"
    participant Runtime as "headroom.install.runtime"
    participant Proxy as "HeadroomProxy"

    Agent->>Hook: Trigger SessionStart
    Hook->>Runtime: runtime_status(manifest)
    alt Proxy is Stopped
        Runtime->>Proxy: start_detached_agent()
        Runtime->>Proxy: wait_ready(timeout)
    else Proxy is Running
        Runtime-->>Hook: Status OK
    end
    Hook-->>Agent: Exit 0 (Continue)
    Agent->>Proxy: Forward LLM Traffic
```
**Sources:**
- [headroom/install/runtime.py:138-195]()
- [headroom/install/supervisors.py:60-84]()
- [headroom/install/supervisors.py:141-175]()

---

## 4. Install Planner, Runtime Supervisors, and Provider Registry

Persistent deployments are parameterized via deployment presets and supervisor configurations.

### 4.1. Provider Install Registry
Environment variables injected into target tools are generated by provider-specific builders registered in `build_install_target_envs` [headroom/install/planner.py:134-137](), [headroom/providers/install_registry.py]().

| Feature | Claude Integration | Codex Integration | Copilot Integration |
| :--- | :--- | :--- | :--- |
| **Primary Env** | `ANTHROPIC_BASE_URL` | `OPENAI_BASE_URL` | `COPILOT_PROVIDER_BASE_URL` |
| **Config Path** | `~/.claude.json` | `~/.codex/config.toml` | `~/.copilot/config.json` |
| **Supervisor Kind** | `service` / `task` / `none` | `service` / `task` / `none` | `service` / `task` / `none` |
| **Runtime Target** | Python or Docker | Python or Docker | Python or Docker |

**Sources:**
- [headroom/install/planner.py:134-137]()
- [headroom/install/supervisors.py:141-175]()
- [headroom/providers/install_registry.py]()

---

# Page: RTK (Rust Token Killer) and Output Shaping

# RTK (Rust Token Killer) and Output Shaping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/binaries.py](headroom/binaries.py)
- [headroom/cli/tools.py](headroom/cli/tools.py)
- [headroom/proxy/compress_turn.py](headroom/proxy/compress_turn.py)
- [headroom/proxy/extensions.py](headroom/proxy/extensions.py)
- [headroom/proxy/gateway_extension.py](headroom/proxy/gateway_extension.py)
- [headroom/proxy/gateway_turn.py](headroom/proxy/gateway_turn.py)
- [headroom/proxy/interceptors/__init__.py](headroom/proxy/interceptors/__init__.py)
- [headroom/proxy/interceptors/astgrep.py](headroom/proxy/interceptors/astgrep.py)
- [headroom/proxy/interceptors/base.py](headroom/proxy/interceptors/base.py)
- [headroom/proxy/output_savings.py](headroom/proxy/output_savings.py)
- [headroom/proxy/output_savings_policy.py](headroom/proxy/output_savings_policy.py)
- [headroom/proxy/output_shaper.py](headroom/proxy/output_shaper.py)
- [headroom/proxy/output_steering.py](headroom/proxy/output_steering.py)
- [headroom/proxy/output_verbosity_policy.py](headroom/proxy/output_verbosity_policy.py)
- [headroom/proxy/ssl_context.py](headroom/proxy/ssl_context.py)
- [headroom/proxy/tool_schema_savings_policy.py](headroom/proxy/tool_schema_savings_policy.py)
- [headroom/proxy/turn_hooks.py](headroom/proxy/turn_hooks.py)
- [headroom/tools.json](headroom/tools.json)
- [headroom/update_check.py](headroom/update_check.py)
- [tests/gateway/deferral_hook.py](tests/gateway/deferral_hook.py)
- [tests/gateway/test_cache_breakpoint_budget.py](tests/gateway/test_cache_breakpoint_budget.py)
- [tests/gateway/test_contract_response_half.py](tests/gateway/test_contract_response_half.py)
- [tests/gateway/test_hook_tool_growth.py](tests/gateway/test_hook_tool_growth.py)
- [tests/gateway/test_output_steering.py](tests/gateway/test_output_steering.py)
- [tests/gateway/test_redrive_loop.py](tests/gateway/test_redrive_loop.py)
- [tests/test_anthropic_stage_timings.py](tests/test_anthropic_stage_timings.py)
- [tests/test_binaries.py](tests/test_binaries.py)
- [tests/test_cache_breakpoint_diagnostics.py](tests/test_cache_breakpoint_diagnostics.py)
- [tests/test_cache_mode_cold_start.py](tests/test_cache_mode_cold_start.py)
- [tests/test_codex_responses_passthrough_bytes.py](tests/test_codex_responses_passthrough_bytes.py)
- [tests/test_cold_start_fast_pass.py](tests/test_cold_start_fast_pass.py)
- [tests/test_compress_session_mode.py](tests/test_compress_session_mode.py)
- [tests/test_cost_cache_prices.py](tests/test_cost_cache_prices.py)
- [tests/test_cost_pricing_warning_dedup.py](tests/test_cost_pricing_warning_dedup.py)
- [tests/test_hook_net_tool_additions.py](tests/test_hook_net_tool_additions.py)
- [tests/test_issue_746_tool_search.py](tests/test_issue_746_tool_search.py)
- [tests/test_openai_responses_output_shaper.py](tests/test_openai_responses_output_shaper.py)
- [tests/test_openai_tool_search_deferral.py](tests/test_openai_tool_search_deferral.py)
- [tests/test_output_savings.py](tests/test_output_savings.py)
- [tests/test_output_savings_cli.py](tests/test_output_savings_cli.py)
- [tests/test_output_savings_policy.py](tests/test_output_savings_policy.py)
- [tests/test_output_shaper.py](tests/test_output_shaper.py)
- [tests/test_output_shaper_conversation_label.py](tests/test_output_shaper_conversation_label.py)
- [tests/test_output_shaper_responses.py](tests/test_output_shaper_responses.py)
- [tests/test_output_steering.py](tests/test_output_steering.py)
- [tests/test_output_verbosity_policy.py](tests/test_output_verbosity_policy.py)
- [tests/test_proxy/test_compression_timeout_config.py](tests/test_proxy/test_compression_timeout_config.py)
- [tests/test_proxy_extensions.py](tests/test_proxy_extensions.py)
- [tests/test_responses_create_hooks.py](tests/test_responses_create_hooks.py)
- [tests/test_ssl_context.py](tests/test_ssl_context.py)
- [tests/test_stats_output_reduction_gate.py](tests/test_stats_output_reduction_gate.py)
- [tests/test_stats_tool_schema_savings_are_honest.py](tests/test_stats_tool_schema_savings_are_honest.py)
- [tests/test_system_compaction_handler.py](tests/test_system_compaction_handler.py)
- [tests/test_tool_result_interceptors.py](tests/test_tool_result_interceptors.py)
- [tests/test_tool_search_client_deferral.py](tests/test_tool_search_client_deferral.py)

</details>



RTK (Rust Token Killer) and the Output Shaper are specialized subsystems designed to reduce **output token** consumption and steer LLM response verbosity. While most Headroom compressors focus on the input context (Live Zone), RTK intercepts and rewrites the results of CLI commands executed by agents, and the Output Shaper manages the verbosity and reasoning effort of the LLM's own responses.

## RTK (Rust Token Killer)

RTK is a high-performance binary utility, typically injected into agent tool-execution hooks, that rewrites verbose command outputs into "lean" representations before they reach the LLM.

### Installation and Injection
The `headroom` CLI manages the lifecycle of the RTK binary, including platform-specific downloads and global hook registration.

*   **Binary Management**: The `headroom tools` command group manages bundled binaries like `ast-grep` (sg), `difftastic` (diff), and `scc` (loc) [headroom/cli/tools.py:1-15](). These tools are defined in `headroom/tools.json` [headroom/tools.json:1-149]().
*   **Platform Detection**: The system detects the runtime target triple (e.g., `linux-x86_64-gnu`, `darwin-aarch64`) to fetch the correct binary assets [headroom/binaries.py:86-97](). The `detect_platform` function uses `sys.platform` and `platform.machine()` to determine the OS and architecture, and `_is_musl()` for Linux libc detection [headroom/binaries.py:135-143]().
*   **Passthrough Execution**: Commands like `headroom sg` or `headroom diff` use `os.execv` on POSIX to replace the current process with the underlying tool, ensuring correct signal handling and fd/pty passthrough [headroom/cli/tools.py:59-66]().
*   **Caching**: Binaries are cached in a user-specific directory, which can be overridden by `HEADROOM_BINARIES_CACHE` [headroom/binaries.py:167-178]().

### RTK Implementation Flow
RTK operates as a middleware for shell commands. It analyzes the output of tools and applies transformations that preserve semantic meaning while reducing token count.

| Component | Responsibility | Source |
| :--- | :--- | :--- |
| `binaries.py` | Fetcher for bundled binaries, handles SHA256 verification and caching. | [headroom/binaries.py:1-16]() |
| `headroom sg` | Passthrough for `ast-grep`, used for AST-aware structural search. | [headroom/cli/tools.py:72-82]() |
| `headroom diff` | Passthrough for `difftastic`, providing structural diffs. | [headroom/cli/tools.py:84-93]() |
| `headroom tools install` | Pre-fetches all bundled binaries into the per-user cache. | [headroom/cli/tools.py:181-194]() |

Sources: [headroom/binaries.py:1-142](), [headroom/cli/tools.py:1-212](), [headroom/tools.json:1-149]()

## Output Shaping and Interceptors

Headroom utilizes **Interceptors** within the proxy to perform "Output Shaping." These components catch specific tool outputs (like file reads) and rewrite them to be more token-efficient.

### AstGrep Interceptor
The `AstGrepReadOutline` interceptor replaces verbose file `Read` outputs with function-level outlines using `ast-grep`.

*   **Matching**: It triggers on tools like `Read`, `read_file`, `view`, or `cat` if the output exceeds a character threshold (default 500, configurable via `HEADROOM_INTERCEPT_READ_MIN_CHARS`) and no explicit line range is requested [headroom/proxy/interceptors/astgrep.py:97-110](). The `_RANGE_KEYS` tuple defines the keys that indicate an explicit line range [headroom/proxy/interceptors/astgrep.py:46-51]().
*   **Transformation**: It invokes `ast-grep` to locate top-level function and class definitions based on language-specific patterns (`_PATTERNS`) and emits a compact outline where bodies are replaced by `OUTLINE_MARKER` [headroom/proxy/interceptors/astgrep.py:88-135](). The `_EXT_TO_LANG` mapping determines the language based on file extension [headroom/proxy/interceptors/astgrep.py:55-70](). The `_run_ast_grep` function executes the `ast-grep` binary [headroom/proxy/interceptors/astgrep.py:172-188]().
*   **Progressive Disclosure**: It keys transformations by `file_path` (or similar keys like `path`, `filePath`, `filename` via `_path_from_input`). If an agent reads the same file again, the interceptor allows the full content through, preventing the agent from being stuck in an outline loop [headroom/proxy/interceptors/astgrep.py:137-153]().
*   **Failure Handling**: If `ast-grep` is unavailable (e.g., `PlatformNotSupported`, `OfflineError`), the interceptor passes through the original content [headroom/proxy/interceptors/astgrep.py:122-128]().

**Diagram: Tool Output Rewriting**
```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        A["AgentToolCall"] --> B["AstGrepReadOutline.matches"]
        B --> C["binaries.resolve"]
        C --> D["_run_ast_grep"]
        D --> E["_build_outline"]
        E --> F["ShapedToolResult"]
    end

    subgraph NaturalLanguageSpace["Natural Language Space"]
        F --> G["LLMContext"]
        G --> H["LowerInputCosts"]
    end
```
Sources: [headroom/proxy/interceptors/astgrep.py:92-153](), [headroom/binaries.py:186-199](), [headroom/proxy/interceptors/astgrep.py:46-70](), [headroom/proxy/interceptors/astgrep.py:172-188]()

## Output Shaper: Response Steering

The `OutputShaper` reshapes LLM *requests* to influence what comes *out* of the model. It uses two primary levers: **Verbosity Steering** and **Effort Routing**. The `OutputShaperSettings` dataclass holds the configuration for these features, including `enabled`, `verbosity_level`, and `steering_enabled` [headroom/proxy/output_shaper.py:83-95](). These settings can be resolved from environment variables [headroom/proxy/output_shaper.py:96-121]().

### Verbosity Steering
This appends deterministic instruction blocks to the system prompt to control response length.
*   **Anthropic/OpenAI Chat**: The `apply_verbosity_steering` function appends the steering block to the tail of the last system block in Anthropic requests, preserving any `cache_control` breakpoint [headroom/proxy/output_steering.py:16-51](). For OpenAI chat, `apply_openai_chat_verbosity_steering` appends to the last system/developer message, inserting one if absent [headroom/proxy/output_steering.py:54-113]().
*   **OpenAI Responses**: `apply_openai_responses_verbosity_steering` appends to the `instructions` string [headroom/proxy/output_steering.py:116-135]().
*   **Levels**: Supports five levels of verbosity, from "no ceremony" to full "caveman" [headroom/proxy/output_shaper.py:7-10](). The `steering_text` function generates the specific instruction block for a given level [headroom/proxy/output_steering.py:12-13]().
*   **Idempotency**: The steering block is applied idempotently, meaning repeated applications with the same level result in no change, and changing the level replaces the existing block [tests/test_output_steering.py:13-22](), [tests/test_output_steering.py:81-96]().

### Effort Routing
For mechanical turns (e.g., the last message was a successful tool result), the shaper lowers the reasoning effort to save output tokens.
*   **Classification**: `classify_turn` and `classify_openai_responses_input` (from `headroom.proxy.output_turn_policy`) identify `MECHANICAL_CONTINUATION` vs `NEW_USER_ASK` [headroom/proxy/output_shaper.py:56-59]().
*   **Policy**: On mechanical turns, it lowers `output_config.effort` (Anthropic) or `reasoning.effort` (OpenAI) to a floor like `low` [headroom/proxy/output_shaper.py:201-208]().
*   **Safety Rules**: The shaper never injects `output_config.effort` if the client didn't send it, and never toggles `thinking.type` to avoid cache busting [headroom/proxy/output_shaper.py:20-28]().

### Output Savings Estimation
Because output savings are counterfactual, Headroom uses a `BaselineModel` to estimate reduction [headroom/proxy/output_savings.py:3-9]().
*   **Stratification**: Requests are stratified by `model_family`, `turn_kind`, `input_bucket`, and `has_tools` [headroom/proxy/output_savings.py:33-34](). The `stratum_key` function generates a unique key for each stratum [headroom/proxy/output_savings_policy.py:67-70]().
*   **Holdout**: A small holdout fraction of conversations is left unshaped (assigned to a `control` arm) to provide a measured causal estimate. Assignment is `conversation-stable` [headroom/proxy/output_savings.py:20-27](). The `assign_arm` function determines if a conversation is in the control or treatment group [headroom/proxy/output_savings_policy.py:47-49]().
*   **BaselineModel**: Stores `_Accum` objects (running count, sum, sum-of-squares) for each stratum to calculate mean and variance of unshaped output tokens [headroom/proxy/output_savings.py:75-132](). The `lookup` method provides hierarchical back-off for strata not seen during training [headroom/proxy/output_savings.py:150-167]().

**Diagram: Output Shaper Request Flow**
```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        A["shape_request"] --> B["classify_turn"]
        B --> C["route_effort"]
        A --> D["resolve_verbosity_level"]
        D --> E["apply_verbosity_steering"]
        C --> F["ModifiedRequestBody"]
        E --> F
    end

    subgraph NaturalLanguageSpace["Natural Language Space"]
        F --> G["stratum_key"]
        G --> H["BaselineModel.lookup"]
        H --> I["SavingsLedger"]
    end
```
Sources: [headroom/proxy/output_shaper.py:1-40](), [headroom/proxy/output_steering.py:16-135](), [headroom/proxy/output_savings.py:1-70](), [headroom/proxy/output_turn_policy.py:67-71](), [headroom/proxy/output_shaper.py:83-121](), [headroom/proxy/output_savings.py:75-167](), [headroom/proxy/output_savings_policy.py:47-70]()

## Key Configuration and Metrics

The Output Shaper is controlled by environment variables and tracks performance via the `SavingsTracker`.

| Env Var | Description | Default |
| :--- | :--- | :--- |
| `HEADROOM_OUTPUT_SHAPER` | Enables the output shaper subsystem. | `false` |
| `HEADROOM_VERBOSITY_LEVEL` | Explicit verbosity level (0-4). | `2` |
| `HEADROOM_EFFORT_ROUTER` | Enables lowering effort on mechanical turns. | `true` |
| `HEADROOM_MECHANICAL_EFFORT` | The effort level to use for mechanical turns. | `low` |

### Metrics and Policy
*   **Echo Ratio**: Measures n-gram overlap between a response and its context to identify restated "waste" [headroom/proxy/output_savings.py:28-31](). The `echo_ratio` function calculates this metric [headroom/proxy/output_savings.py:600-626]().
*   **Safety Rails**: The shaper never injects `effort` if the client didn't send it, and it never toggles `thinking.type` mid-conversation to avoid cache busting [headroom/proxy/output_shaper.py:20-28]().
*   **Attribution**: Extensions can record their own savings and timing using `record_scope_savings` and `record_scope_timing` to attribute their impact on the overall token and cost savings [headroom/proxy/extensions.py:29-51]().

Sources: [headroom/proxy/output_shaper.py:99-136](), [headroom/proxy/output_savings.py:118-164](), [headroom/proxy/output_shaper.py:41-71](), [headroom/proxy/output_savings.py:600-626](), [headroom/proxy/extensions.py:29-51]()

---

# Page: headroom learn: Session Analysis and Failure Learning

# headroom learn: Session Analysis and Failure Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/cli/learn.py](headroom/cli/learn.py)
- [headroom/learn/__init__.py](headroom/learn/__init__.py)
- [headroom/learn/_shared.py](headroom/learn/_shared.py)
- [headroom/learn/analyzer.py](headroom/learn/analyzer.py)
- [headroom/learn/base.py](headroom/learn/base.py)
- [headroom/learn/fixtures.py](headroom/learn/fixtures.py)
- [headroom/learn/loops.py](headroom/learn/loops.py)
- [headroom/learn/models.py](headroom/learn/models.py)
- [headroom/learn/plugins/_paths.py](headroom/learn/plugins/_paths.py)
- [headroom/learn/plugins/claude.py](headroom/learn/plugins/claude.py)
- [headroom/learn/plugins/codex.py](headroom/learn/plugins/codex.py)
- [headroom/learn/plugins/gemini.py](headroom/learn/plugins/gemini.py)
- [headroom/learn/plugins/grok.py](headroom/learn/plugins/grok.py)
- [headroom/learn/plugins/opencode.py](headroom/learn/plugins/opencode.py)
- [headroom/learn/scanner.py](headroom/learn/scanner.py)
- [headroom/learn/writer.py](headroom/learn/writer.py)
- [tests/test_cli_learn.py](tests/test_cli_learn.py)
- [tests/test_graceful_shutdown.py](tests/test_graceful_shutdown.py)
- [tests/test_learn/test_analyzer.py](tests/test_learn/test_analyzer.py)
- [tests/test_learn/test_claude_config_dir.py](tests/test_learn/test_claude_config_dir.py)
- [tests/test_learn/test_error_classification.py](tests/test_learn/test_error_classification.py)
- [tests/test_learn/test_gemini_scanner.py](tests/test_learn/test_gemini_scanner.py)
- [tests/test_learn/test_integration.py](tests/test_learn/test_integration.py)
- [tests/test_learn/test_loop_weighting.py](tests/test_learn/test_loop_weighting.py)
- [tests/test_learn/test_opencode_scanner.py](tests/test_learn/test_opencode_scanner.py)
- [tests/test_learn/test_plugin_encoding.py](tests/test_learn/test_plugin_encoding.py)
- [tests/test_learn/test_plugin_permission_errors.py](tests/test_learn/test_plugin_permission_errors.py)
- [tests/test_learn/test_scanner.py](tests/test_learn/test_scanner.py)
- [tests/test_learn/test_section_lifecycle.py](tests/test_learn/test_section_lifecycle.py)
- [tests/test_learn/test_subagent_scanning.py](tests/test_learn/test_subagent_scanning.py)
- [tests/test_learn/test_writer.py](tests/test_learn/test_writer.py)
- [tests/test_learn_grok_plugin.py](tests/test_learn_grok_plugin.py)
- [wiki/learn.md](wiki/learn.md)

</details>



`headroom learn` is an offline analysis subsystem designed to mine coding agent conversation logs for recurring failure patterns, re-fetch loops, and behavioral signals. By extracting these insights, Headroom automatically updates project-level context files (`CLAUDE.md`, `CLAUDE.local.md`, `MEMORY.md`, `AGENTS.md`) to prevent future errors and steer agent behavior toward efficient patterns [headroom/learn/analyzer.py:1-7](), [headroom/learn/writer.py:1-5]().

The subsystem implements an automated **Scanner → Digest → LLM Analyzer → ContextWriter** pipeline that avoids static lookback windows or hardcoded regular expressions, using LLM-backed reasoning over normalized session transcripts [headroom/learn/analyzer.py:1-7]().

## System Architecture and Data Flow

The pipeline transforms raw conversation logs residing in file systems or databases into structured project recommendations.

### Pipeline Diagram: Code Entity Space to Natural Language Space

This diagram maps system components across the boundary between raw storage structures (Code Entity Space) and persisted project instructions (Natural Language Space).

```mermaid
graph TD
    subgraph "Code Entity Space"
        A1["ClaudeCodePlugin<br/>(~/.claude/projects/*.jsonl)"]
        A2["CodexPlugin<br/>(~/.codex/sessions/*.json)"]
        A3["OpenCodePlugin<br/>(opencode.db)"]
        A4["GeminiPlugin<br/>(~/.gemini/tmp/)"]
    end

    subgraph "Pipeline Orchestration"
        B["ConversationScanner<br/>discover_projects() / scan_project()"]
        C["_build_digest<br/>(_MAX_DIGEST_TOKENS = 80000)"]
        D["SessionAnalyzer.analyze<br/>(_call_llm / _call_cli_llm)"]
    end

    subgraph "Natural Language Space"
        E["Recommendation<br/>(target, section, content)"]
        F["ContextWriter<br/>(_merge_markdown_items / _build_section)"]
        G1["CLAUDE.local.md"]
        G2["MEMORY.md"]
        G3["AGENTS.md"]
    end

    A1 --> B
    A2 --> B
    A3 --> B
    A4 --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G1
    F --> G2
    F --> G3
```
Sources: [headroom/learn/analyzer.py:1-40](), [headroom/learn/plugins/claude.py:29-35](), [headroom/learn/writer.py:1-68]()

## Scanner and Plugin Architecture

Headroom discovers and scans agent sessions through the `LearnPlugin` and `ConversationScanner` base classes [headroom/learn/base.py:1-20](). Concrete implementations normalize disparate agent logs into tool-agnostic `SessionData` and `ToolCall` models [headroom/learn/models.py:45-127]().

### Supported Agent Plugins
| Agent | Plugin Class | Data Source | Default Target File |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `ClaudeCodePlugin` | `~/.claude/projects/` | `CLAUDE.local.md` |
| **OpenAI Codex** | `CodexPlugin` | `~/.codex/sessions/` | `AGENTS.md` |
| **OpenCode** | `OpenCodePlugin` | `opencode.db` (SQLite) | `AGENTS.md` |
| **Gemini CLI** | `GeminiPlugin` | `~/.gemini/tmp/` | `GEMINI.md` |

### Path Decoding and Worktree Folding
For Claude Code, project directory names encode filesystem paths using flattened separator encoding. The scanner uses `_greedy_path_decode` to accurately resolve targets containing dots, spaces, hyphens, and underscores [headroom/learn/plugins/claude.py:71-83](), [tests/test_learn/test_scanner.py:36-142](). Furthermore, `_merge_worktrees` folds linked git worktrees (`.claude/worktrees/*`) into the primary repository checkout so that distributed session transcripts share a unified project analysis context [headroom/learn/plugins/claude.py:121-170]().

Sources: [headroom/learn/plugins/claude.py:29-170](), [tests/test_learn/test_scanner.py:36-142]()

## LLM Analysis and Digest Pipeline

The analysis engine (`SessionAnalyzer`) compiles session telemetry into a structured text digest before invoking an LLM backend [headroom/learn/analyzer.py:1-13]().

### Digest Generation and Loop Detection
`_build_digest` aggregates project metadata, user messages, subagent summaries, and tool failures [tests/test_learn/test_analyzer.py:68-135](). Before prompting, `detect_loops` identifies behavioral anomalies such as error loops and re-fetch loops (repeated successful but insufficient calls) [headroom/learn/loops.py:1-35](), [tests/test_learn/test_loop_weighting.py:59-138](). These loops are weighted by measured waste tokens (`wasted_tokens`) via `apply_loop_weighting` to ensure guardrails outrank one-off recommendations [tests/test_learn/test_loop_weighting.py:1-34]().

The digest size is bounded by `_MAX_DIGEST_TOKENS` (80,000 tokens) to fit within LLM context windows, scaling down gracefully on token overflow errors down to `_MIN_DIGEST_TOKENS` (10,000 tokens) [headroom/learn/analyzer.py:50-54]().

### Backend Dispatching: API vs. CLI
The analyzer automatically selects an analysis mechanism based on available configuration:
1. **API Backends:** Uses LiteLLM to query providers (`anthropic`, `openai`, `gemini`), resolving defaults via `_MODEL_DEFAULTS` [headroom/learn/analyzer.py:9-12](), [headroom/learn/analyzer.py:43-48]().
2. **CLI Backends:** If no API keys are present, it invokes CLI binaries (`claude`, `gemini`, `codex`, `agy`) defined in `_CLI_BACKENDS` [headroom/learn/analyzer.py:56-98](). For `claude-cli`, it uses stream-json output parsing with strict idle timeouts (`_CLI_IDLE_TIMEOUT = 60s`) and tool disabling flags (`--tools ""`, `--strict-mcp-config`, `--settings '{"disableAllHooks":true}'`) to ensure safe, headless execution [headroom/learn/analyzer.py:56-98]().

Sources: [headroom/learn/analyzer.py:1-164](), [headroom/learn/loops.py:1-35](), [tests/test_learn/test_analyzer.py:68-185](), [tests/test_learn/test_loop_weighting.py:59-175]()

## Context Writing and Marker-Delimited Merging

`ContextWriter` implementations persist recommendations into target files using strict HTML-comment boundary markers (`_MARKER_START` and `_MARKER_END`) [headroom/learn/writer.py:1-33]().

### Marker Structure and Sanitization
To prevent prompt injection or premature block closure from raw transcript strings, all dynamic content passes through `sanitize_block_text` [headroom/learn/writer.py:27-32]().

```markdown
<!-- headroom:learn:start -->
## Headroom Learned Patterns
*Auto-generated by headroom learn on 2026-03-30 — do not edit manually*

### Environment
*~15,000 tokens/session saved*
- Use `uv run python` <!-- headroom:pattern-id:uv-run -->
<!-- headroom:learn:end -->
```

### Merging and Lifecycle Tracking
1. **Tolerant File Reading:** `_read_text_tolerant` decodes existing context files using UTF-8 with replacement fallback (`errors="replace"`) to prevent abrupt crashes on stray non-UTF-8 bytes [headroom/learn/writer.py:35-51]().
2. **Section Merging:** `_merge_markdown_items` reconciles newly generated recommendations with prior blocks [headroom/learn/writer.py:140-160](). Using `_tagged_pattern_id`, expired or tombstoned patterns are pruned while stable items are preserved [headroom/learn/writer.py:128-160]().
3. **Carry-Forward Preservation:** Prior sections not referenced in the current run are preserved to prevent regression of historical project guidance [tests/test_learn/test_writer.py:104-139]().

Sources: [headroom/learn/writer.py:1-193](), [tests/test_learn/test_writer.py:104-174]()

## CLI Integration (`headroom learn`)

The `headroom learn` Click command coordinates plugin detection, analysis execution, and file persistence [headroom/cli/learn.py:70-153]().

### Subsystem Mapping: CLI Interface to Pipeline Components

The following diagram maps CLI invocation options to their underlying Python control flow and object methods.

```mermaid
graph LR
    subgraph "CLI Layer (headroom/cli/learn.py)"
        CLI["main.command() learn"]
        C_APPLY["--apply"]
        C_AGENT["--agent _AgentChoice"]
        C_VERB["--verbosity"]
        C_MODEL["--model"]
    end

    subgraph "Core Logic (headroom/learn/)"
        REG["get_registry() / auto_detect_plugins()"]
        SA["SessionAnalyzer.analyze()"]
        VL["_run_verbosity()"]
        DM["_detect_default_model()"]
    end

    subgraph "Persistence Layer (headroom/learn/)"
        SC["ConversationScanner.discover_projects()"]
        CW["ContextWriter.write()"]
    end

    CLI --> REG
    CLI --> DM
    CLI --> SA
    C_AGENT --> REG
    C_APPLY --> CW
    C_VERB --> VL
    REG --> SC
    SA --> SC
    SA --> CW
```
Sources: [headroom/cli/learn.py:70-209](), [headroom/learn/analyzer.py:159-174](), [headroom/learn/writer.py:58-67]()

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/evals/memory/runner_v2.py](headroom/evals/memory/runner_v2.py)
- [headroom/memory/adapters/embedders.py](headroom/memory/adapters/embedders.py)
- [headroom/memory/backends/local.py](headroom/memory/backends/local.py)
- [headroom/memory/config.py](headroom/memory/config.py)
- [headroom/memory/core.py](headroom/memory/core.py)
- [headroom/memory/extraction.py](headroom/memory/extraction.py)
- [headroom/memory/factory.py](headroom/memory/factory.py)
- [tests/test_local_backend_init_race.py](tests/test_local_backend_init_race.py)
- [tests/test_memory/test_core_operations.py](tests/test_memory/test_core_operations.py)
- [tests/test_memory/test_easy.py](tests/test_memory/test_easy.py)
- [tests/test_memory/test_embedder_mps_serialization.py](tests/test_memory/test_embedder_mps_serialization.py)
- [tests/test_memory/test_embedder_thread_cap.py](tests/test_memory/test_embedder_thread_cap.py)
- [tests/test_memory/test_extraction.py](tests/test_memory/test_extraction.py)
- [tests/test_memory/test_factory.py](tests/test_memory/test_factory.py)
- [tests/test_memory/test_factory_embedder_cache.py](tests/test_memory/test_factory_embedder_cache.py)
- [tests/test_memory/test_factory_external.py](tests/test_memory/test_factory_external.py)
- [tests/test_memory/test_local_backend_search.py](tests/test_memory/test_local_backend_search.py)
- [tests/test_memory_integration.py](tests/test_memory_integration.py)

</details>



This page provides an overview of Headroom's hierarchical persistent memory system for LLM applications. The memory system enables applications to maintain long-term context across sessions, manage project-specific knowledge, and implement proactive context retrieval without disrupting provider-side KV caches (Frozen Prefix).

## System Overview

Headroom's memory architecture is centered around the `MemoryHandler` [headroom/proxy/memory_handler.py:166-183](), which bridges proxy traffic with various storage backends. The following diagram illustrates how natural language interactions translate into code-level memory management entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User Prompt (e.g., 'How do I use the auth module?')"]
        AgentResponse["LLM Response (with memory tool calls)"]
    end

    subgraph "Code Entity Space"
        MemoryHandler["MemoryHandler (headroom/proxy/memory_handler.py)"]
        MemoryConfig["MemoryConfig (headroom/memory/config.py)"]
        HierarchicalMemory["HierarchicalMemory (headroom/memory/core.py)"]
        LocalBackend["LocalBackend (headroom/memory/backends/local.py)"]
        SQLiteMemoryStore["SQLiteMemoryStore (headroom/memory/adapters/sqlite.py)"]
    end

    UserRequest -->|"intercepted by"| MemoryHandler
    MemoryHandler -->|"uses"| MemoryConfig
    MemoryHandler -->|"orchestrates via"| HierarchicalMemory
    HierarchicalMemory -->|"persists via"| LocalBackend
    LocalBackend -->|"writes to"| SQLiteMemoryStore
    
    AgentResponse -->|"parsed by"| MemoryHandler
```
Sources: [headroom/proxy/memory_handler.py:166-183](), [headroom/memory/config.py:1-10](), [headroom/memory/core.py:34-72](), [headroom/memory/backends/local.py:1-12]()

## Key Components

### MemoryHandler
The `MemoryHandler` coordinates memory operations during proxy request handling. It manages tool injection, context retrieval, and response parsing. For details on proxy integration, see [Memory Proxy Integration and Traffic Learner](#5.2).
Sources: [headroom/proxy/memory_handler.py:1-25]()

### Hierarchical Storage and Backends
Headroom supports modular storage strategies through `HierarchicalMemory` and pluggable backends. 
* **Local Backend**: `LocalBackend` provides zero-network embedded persistence using SQLite, SQLite-vec, HNSW, and FTS5 [headroom/memory/backends/local.py:1-12]().
* **Mem0 Integration**: `Mem0Backend` and `DirectMem0Adapter` integrate with Mem0 graph and vector memory systems [headroom/memory/backends/mem0.py:1-10](), [headroom/memory/backends/direct_mem0.py:1-10]().
* **Factory and Configuration**: Components are instantiated via `create_memory_system` in `headroom/memory/factory.py` using configuration defined in `MemoryConfig` [headroom/memory/config.py:1-10](), [headroom/memory/factory.py:66-114]().

For detailed specifications on storage backends, embedder adapters, and per-project partitioning, see [Memory Architecture and Backends](#5.1).
Sources: [headroom/memory/core.py:34-72](), [headroom/memory/config.py:1-10](), [headroom/memory/factory.py:66-114]()

### Injection Modes
The memory system operates under strict caching rules, injecting memories exclusively into the mutable Live Zone. It supports two primary operational modes:
1. `AUTO_TAIL`: Automatically retrieves relevant memories and appends them to the latest user message.
2. `TOOL`: Relies on explicit LLM tool calls (`memory_search` / `memory_save`) to query or store memories.

Sources: [headroom/proxy/memory_handler.py:53-70]()

## Memory MCP Server

Headroom includes a Model Context Protocol (MCP) server in `headroom/memory/mcp_server.py` that exposes memory tools directly to compatible coding agents and IDE extensions. The server handles warm-up initialization, embedder loading, and backend routing.

```mermaid
graph LR
    subgraph "Natural Language Space"
        ClientPrompt["Agent Tool Call (memory_search)"]
    end

    subgraph "Code Entity Space"
        MCPServer["MCPServer (headroom/memory/mcp_server.py)"]
        LocalBackend["LocalBackend (headroom/memory/backends/local.py)"]
        LocalEmbedder["LocalEmbedder (headroom/memory/adapters/embedders.py)"]
    end

    ClientPrompt -->|"invokes"| MCPServer
    MCPServer -->|"encodes query"| LocalEmbedder
    MCPServer -->|"queries index"| LocalBackend
```
Sources: [headroom/memory/mcp_server.py:1-25](), [headroom/memory/backends/local.py:1-12](), [headroom/memory/adapters/embedders.py:1-10]()

## Child Pages

For deeper technical details, refer to the following sub-pages:

* **[Memory Architecture and Backends](#5.1)** — HierarchicalMemory design, storage backends (SQLite-vec, HNSW, FTS5, Qdrant, Neo4j, Mem0), the MemoryFactory, embedder adapters, and per-project partitioning. Covers the memory MCP server and CLI commands.
* **[Memory Proxy Integration and Traffic Learner](#5.2)** — How MemoryHandler integrates with the proxy (auto_tail and tool modes), memory injection into the Live Zone, the TrafficLearner for passive extraction, sync adapters, memory writers, storage router, and memory query policy.

Sources:
* [headroom/proxy/memory_handler.py:1-183]()
* [headroom/memory/core.py:34-72]()
* [headroom/memory/config.py:1-10]()
* [headroom/memory/factory.py:66-114]()
* [headroom/memory/backends/local.py:1-12]()
* [headroom/memory/mcp_server.py:1-25]()

---

# Page: Memory Architecture and Backends

# Memory Architecture and Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/evals/memory/runner_v2.py](headroom/evals/memory/runner_v2.py)
- [headroom/fileperms.py](headroom/fileperms.py)
- [headroom/memory/adapters/__init__.py](headroom/memory/adapters/__init__.py)
- [headroom/memory/adapters/embedders.py](headroom/memory/adapters/embedders.py)
- [headroom/memory/adapters/fts5.py](headroom/memory/adapters/fts5.py)
- [headroom/memory/adapters/hnsw.py](headroom/memory/adapters/hnsw.py)
- [headroom/memory/adapters/sqlite.py](headroom/memory/adapters/sqlite.py)
- [headroom/memory/adapters/sqlite_graph.py](headroom/memory/adapters/sqlite_graph.py)
- [headroom/memory/adapters/sqlite_vector.py](headroom/memory/adapters/sqlite_vector.py)
- [headroom/memory/backends/local.py](headroom/memory/backends/local.py)
- [headroom/memory/config.py](headroom/memory/config.py)
- [headroom/memory/core.py](headroom/memory/core.py)
- [headroom/memory/extraction.py](headroom/memory/extraction.py)
- [headroom/memory/factory.py](headroom/memory/factory.py)
- [headroom/memory/mcp_server.py](headroom/memory/mcp_server.py)
- [headroom/memory/ports.py](headroom/memory/ports.py)
- [tests/test_hnsw_only.py](tests/test_hnsw_only.py)
- [tests/test_local_backend_init_race.py](tests/test_local_backend_init_race.py)
- [tests/test_memory/test_adapter_deprecations.py](tests/test_memory/test_adapter_deprecations.py)
- [tests/test_memory/test_adapters_connection_leak.py](tests/test_memory/test_adapters_connection_leak.py)
- [tests/test_memory/test_core_operations.py](tests/test_memory/test_core_operations.py)
- [tests/test_memory/test_easy.py](tests/test_memory/test_easy.py)
- [tests/test_memory/test_embedder_mps_serialization.py](tests/test_memory/test_embedder_mps_serialization.py)
- [tests/test_memory/test_embedder_thread_cap.py](tests/test_memory/test_embedder_thread_cap.py)
- [tests/test_memory/test_extraction.py](tests/test_memory/test_extraction.py)
- [tests/test_memory/test_factory.py](tests/test_memory/test_factory.py)
- [tests/test_memory/test_factory_embedder_cache.py](tests/test_memory/test_factory_embedder_cache.py)
- [tests/test_memory/test_factory_external.py](tests/test_memory/test_factory_external.py)
- [tests/test_memory/test_hierarchical.py](tests/test_memory/test_hierarchical.py)
- [tests/test_memory/test_hnsw_batch_capacity.py](tests/test_memory/test_hnsw_batch_capacity.py)
- [tests/test_memory/test_local_backend_search.py](tests/test_memory/test_local_backend_search.py)
- [tests/test_memory/test_mcp_server.py](tests/test_memory/test_mcp_server.py)
- [tests/test_memory/test_query_conditions.py](tests/test_memory/test_query_conditions.py)
- [tests/test_memory/test_supersession_repair.py](tests/test_memory/test_supersession_repair.py)
- [tests/test_memory_integration.py](tests/test_memory_integration.py)
- [tests/test_private_state_files.py](tests/test_private_state_files.py)
- [tests/test_sqlite_graph_store.py](tests/test_sqlite_graph_store.py)
- [tests/test_sqlite_vector_index.py](tests/test_sqlite_vector_index.py)

</details>



The Headroom Memory system provides a hierarchical, persistent memory layer for LLM applications. It is designed to store, retrieve, and manage long-term context through a multi-layered architecture that combines traditional relational storage, vector similarity search, and knowledge graph relationships. The system supports multiple backends and is partitioned per-project to ensure data isolation and performance.

## Hierarchical Architecture

The core of the memory system is the `HierarchicalMemory` class, which orchestrates the flow of data between various storage and indexing ports [headroom/memory/core.py:1-20](). It manages the lifecycle of a `Memory` object across four hierarchical scopes: `USER`, `SESSION`, `AGENT`, and `TURN` [tests/test_memory/test_hierarchical.py:87-110]().

### Data Flow and Components

The memory system is built on a "Ports and Adapters" architecture, where core logic interacts with abstract interfaces (Ports) implemented by specific storage technologies (Adapters).

1.  **MemoryStore**: Persistent storage for the `Memory` objects, handling CRUD operations and temporal versioning [headroom/memory/adapters/sqlite.py:52-70]().
2.  **VectorIndex**: Handles semantic similarity searches using embedding vectors [headroom/memory/adapters/hnsw.py:1-12]().
3.  **TextIndex**: Provides full-text search (FTS) capabilities for keyword-based retrieval [headroom/memory/adapters/fts5.py:1-10]().
4.  **GraphStore**: Manages entities and relationships to allow for graph-based context expansion [headroom/memory/adapters/sqlite_graph.py:1-12]().
5.  **Embedder**: Generates vector representations of text for the `VectorIndex` [headroom/memory/adapters/embedders.py:1-9]().

### System Architecture Diagram

This diagram illustrates how the `HierarchicalMemory` orchestrator bridges Natural Language inputs to specific Code Entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputNL["User Message / Query"]
    end

    subgraph "Code Entity Space: HierarchicalMemory"
        HM["HierarchicalMemory (headroom/memory/core.py)"]
        Store["MemoryStore (headroom/memory/ports.py)"]
        VIndex["VectorIndex (headroom/memory/ports.py)"]
        TIndex["TextIndex (headroom/memory/ports.py)"]
        GStore["GraphStore (headroom/memory/ports.py)"]
        Embed["Embedder (headroom/memory/ports.py)"]

        HM -- "Uses" --> Store
        HM -- "Uses" --> VIndex
        HM -- "Uses" --> TIndex
        HM -- "Uses" --> GStore
        HM -- "Uses" --> Embed
    end

    subgraph "Code Entity Space: Backends/Adapters"
        SQLiteStore["SQLiteMemoryStore (headroom/memory/adapters/sqlite.py)"]
        SQLiteVec["SQLiteVectorIndex (headroom/memory/adapters/sqlite_vector.py)"]
        HNSW["HNSWVectorIndex (headroom/memory/adapters/hnsw.py)"]
        FTS5["FTS5TextIndex (headroom/memory/adapters/fts5.py)"]
        SQLiteGraph["SQLiteGraphStore (headroom/memory/adapters/sqlite_graph.py)"]
        LocalEmbed["LocalEmbedder (headroom/memory/adapters/embedders.py)"]
    end

    InputNL --> HM

    Store --> SQLiteStore
    VIndex --> SQLiteVec
    VIndex --> HNSW
    TIndex --> FTS5
    GStore --> SQLiteGraph
    Embed --> LocalEmbed

    SQLiteStore -.-> DBMem[("headroom_memory.db")]
    SQLiteVec -.-> DBVec[("headroom_memory.db")]
    HNSW -.-> DBHNSW[("headroom_memory.hnsw")]
    FTS5 -.-> DBFTS5[("headroom_memory.db")]
    SQLiteGraph -.-> DBGraph[("memory_graph.db")]
```
Sources: [headroom/memory/core.py:1-20](), [headroom/memory/adapters/sqlite.py:52-70](), [headroom/memory/adapters/sqlite_graph.py:1-12](), [headroom/memory/factory.py:66-114](), [headroom/memory/adapters/sqlite_vector.py:1-16](), [headroom/memory/adapters/hnsw.py:1-12](), [headroom/memory/adapters/fts5.py:1-10](), [headroom/memory/adapters/embedders.py:1-9]()

---

## Storage Backends

Headroom supports a variety of backends to balance performance, persistence, and deployment complexity.

### SQLite and SQLite-vec
The preferred local backend is **SQLite**, used for both relational data and vector search.
*   **Relational**: `SQLiteMemoryStore` manages the `memories` table, supporting hierarchical scope filtering (e.g., `user_id`, `session_id`) and temporal supersession [headroom/memory/adapters/sqlite.py:102-141]().
*   **Vector**: `SQLiteVectorIndex` (via the `sqlite-vec` extension) provides bounded, persistent vector storage directly within SQLite [headroom/memory/adapters/sqlite_vector.py:1-16]().

### HNSW (hnswlib)
As a fallback or alternative for high-performance approximate nearest neighbor search, Headroom implements `HNSWVectorIndex` [headroom/memory/adapters/hnsw.py:1-12]().
*   **Safety**: Uses a subprocess probe to detect AVX instructions before importing `hnswlib` to prevent `SIGILL` crashes on older CPUs [headroom/memory/adapters/hnsw.py:39-92]().

### FTS5 (Full-Text Search)
The `FTS5TextIndex` utilizes SQLite's built-in FTS5 module to index memory content for keyword searches, allowing the system to combine semantic (vector) and exact (text) retrieval [headroom/memory/adapters/fts5.py:1-10]().

### Qdrant, Neo4j, and Mem0
While the default is local, the system is designed to support external backends like **Neo4j** (for graphs) and **Qdrant** (for vectors) through the `EXTERNAL` backend type in `MemoryConfig` [headroom/memory/config.py:15-21]().

Sources: [headroom/memory/adapters/sqlite.py:102-141](), [headroom/memory/adapters/hnsw.py:39-92](), [headroom/memory/adapters/fts5.py:1-10](), [headroom/memory/config.py:15-21](), [headroom/memory/adapters/sqlite_vector.py:1-16]()

---

## Embedder Adapters

Embedders transform text into normalized float32 vectors for cosine similarity [headroom/memory/adapters/embedders.py:1-9]().

| Embedder | Backend | Key Characteristics |
| :--- | :--- | :--- |
| `LocalEmbedder` | `sentence-transformers` | Runs locally; supports CUDA/MPS/CPU [headroom/memory/adapters/embedders.py:4-5](). |
| `OpenAIEmbedder` | OpenAI API | Cloud-based; requires `openai_api_key` [headroom/memory/adapters/embedders.py:5](). |
| `OllamaEmbedder` | Ollama | Local server-based embeddings via Ollama API [headroom/memory/adapters/embedders.py:6](). |

### Thread Safety and Performance
*   **CPU Thread Cap**: To prevent CPU oversubscription and event loop starvation (Issue #198), Headroom caps intra-op parallelism for CPU encodes using `HEADROOM_EMBED_NUM_THREADS` [headroom/memory/adapters/embedders.py:47-80]().
*   **Caching**: The `_create_embedder` factory function maintains a process-wide `_EMBEDDER_CACHE` to avoid reloading heavy models when multiple project backends are opened [headroom/memory/factory.py:32-38]().

Sources: [headroom/memory/adapters/embedders.py:1-9](), [headroom/memory/adapters/embedders.py:47-80](), [headroom/memory/factory.py:32-38]()

---

## MemoryFactory and Project Partitioning

The `MemoryFactory` (via `create_memory_system`) is the central entry point for instantiating the memory stack. It ensures that components are created in dependency order [headroom/memory/factory.py:66-114]().

### Project Isolation via LocalBackendConfig
The `LocalBackend` uses a `LocalBackendConfig` to define distinct database paths (`db_path` and `graph_db_path`) [headroom/memory/backends/local.py:36-55](). This allows Headroom to partition memory by project. The backend initializes lazily on first use [headroom/memory/backends/local.py:110-126](). An `_init_lock` ensures that concurrent first-callers do not race to initialize the same project database [headroom/memory/backends/local.py:128-148]().

### Component Instantiation Diagram

```mermaid
sequenceDiagram
    participant App as "Client Application"
    participant Fact as "MemoryFactory (headroom/memory/factory.py)"
    participant EmbedCache as "_EMBEDDER_CACHE"
    participant Store as "MemoryStore (headroom/memory/ports.py)"
    participant Embed as "Embedder (headroom/memory/ports.py)"
    participant VIndex as "VectorIndex (headroom/memory/ports.py)"
    participant TIndex as "TextIndex (headroom/memory/ports.py)"

    App->>Fact: create_memory_system(config: MemoryConfig)
    Fact->>Fact: _create_store(config)
    Fact->>Store: Instantiate SQLiteMemoryStore(config.db_path)
    Fact->>Fact: _create_embedder(config)
    Fact->>EmbedCache: Check cache for (backend, model, ollama_base_url) [headroom/memory/factory.py:171-184]()
    alt Cache Hit
        EmbedCache-->>Fact: Return Cached Embedder
    else Cache Miss
        Fact->>Embed: Instantiate Embedder (e.g., LocalEmbedder) [headroom/memory/factory.py:192-200]()
        Embed->>EmbedCache: Store Embedder [headroom/memory/factory.py:186-190]()
    end
    Fact->>Fact: _create_vector_index(config)
    Fact->>VIndex: Instantiate SQLiteVectorIndex or HNSWVectorIndex
    Fact->>Fact: _create_text_index(config)
    Fact->>TIndex: Instantiate FTS5TextIndex
    Fact-->>App: Return (Store, VIndex, TIndex, Embed, Cache)
```
Sources: [headroom/memory/factory.py:66-114](), [headroom/memory/backends/local.py:36-55](), [headroom/memory/backends/local.py:110-148](), [headroom/memory/factory.py:32-38](), [headroom/memory/factory.py:171-190](), [headroom/memory/factory.py:192-200]()

---

## MCP Server and CLI

Headroom exposes memory capabilities through a Model Context Protocol (MCP) server, allowing agents to call memory tools natively.

### Memory MCP Tools
*   `memory_search`: Semantic search across stored memories [headroom/memory/mcp_server.py:51-73]().
*   `memory_save`: Persists atomic facts with importance scores [headroom/memory/mcp_server.py:75-110]().

### Warm-up and Re-indexing
On startup, the MCP server performs a "warm-up" phase via `_warm_up_backend`. It pre-loads the embedder and scans for memories missing vector embeddings (e.g., those saved via direct SQL). It generates missing embeddings in batch and indexes them into the vector store to ensure retrieval parity across different access paths [headroom/memory/mcp_server.py:118-151](). The MCP server ensures that tool calls wait for this handshake warm-up to complete before processing requests [tests/test_memory/test_mcp_server.py:86-124](). If the warm-up fails, the backend is discarded and retried on the next call [tests/test_memory/test_mcp_server.py:127-175]().

Sources: [headroom/memory/mcp_server.py:51-110](), [headroom/memory/mcp_server.py:118-151](), [tests/test_memory/test_mcp_server.py:86-124](), [tests/test_memory/test_mcp_server.py:127-175]()

---

# Page: Memory Proxy Integration and Traffic Learner

# Memory Proxy Integration and Traffic Learner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/ccr_retrieval_history_benchmark.py](benchmarks/ccr_retrieval_history_benchmark.py)
- [headroom/cache/backends/sqlite.py](headroom/cache/backends/sqlite.py)
- [headroom/cache/compression_feedback.py](headroom/cache/compression_feedback.py)
- [headroom/cache/compression_store.py](headroom/cache/compression_store.py)
- [headroom/cache/compression_strategy_outcomes.py](headroom/cache/compression_strategy_outcomes.py)
- [headroom/learn/registry.py](headroom/learn/registry.py)
- [headroom/memory/backends/direct_mem0.py](headroom/memory/backends/direct_mem0.py)
- [headroom/memory/inline_extractor.py](headroom/memory/inline_extractor.py)
- [headroom/memory/storage_router.py](headroom/memory/storage_router.py)
- [headroom/memory/sync.py](headroom/memory/sync.py)
- [headroom/memory/sync_adapters/claude_code.py](headroom/memory/sync_adapters/claude_code.py)
- [headroom/memory/sync_adapters/codex_agent.py](headroom/memory/sync_adapters/codex_agent.py)
- [headroom/memory/tools.py](headroom/memory/tools.py)
- [headroom/memory/traffic_learner.py](headroom/memory/traffic_learner.py)
- [headroom/memory/writers/__init__.py](headroom/memory/writers/__init__.py)
- [headroom/memory/writers/base.py](headroom/memory/writers/base.py)
- [headroom/memory/writers/claude_writer.py](headroom/memory/writers/claude_writer.py)
- [headroom/memory/writers/codex_writer.py](headroom/memory/writers/codex_writer.py)
- [headroom/memory/writers/cursor_writer.py](headroom/memory/writers/cursor_writer.py)
- [headroom/memory/writers/generic_writer.py](headroom/memory/writers/generic_writer.py)
- [headroom/proxy/memory_handler.py](headroom/proxy/memory_handler.py)
- [headroom/storage/__init__.py](headroom/storage/__init__.py)
- [headroom/telemetry/reporter.py](headroom/telemetry/reporter.py)
- [tests/fixtures/memory_tool_definitions/anthropic.json](tests/fixtures/memory_tool_definitions/anthropic.json)
- [tests/fixtures/memory_tool_definitions/openai.json](tests/fixtures/memory_tool_definitions/openai.json)
- [tests/test_adapter_hooks.py](tests/test_adapter_hooks.py)
- [tests/test_ccr_feedback.py](tests/test_ccr_feedback.py)
- [tests/test_ccr_sqlite_backend.py](tests/test_ccr_sqlite_backend.py)
- [tests/test_cli_tools.py](tests/test_cli_tools.py)
- [tests/test_compression_store.py](tests/test_compression_store.py)
- [tests/test_compression_strategy_outcomes.py](tests/test_compression_strategy_outcomes.py)
- [tests/test_inline_extractor_inject.py](tests/test_inline_extractor_inject.py)
- [tests/test_learn/test_registry.py](tests/test_learn/test_registry.py)
- [tests/test_memory/test_direct_mem0.py](tests/test_memory/test_direct_mem0.py)
- [tests/test_memory/test_traffic_learner.py](tests/test_memory/test_traffic_learner.py)
- [tests/test_memory/test_writers.py](tests/test_memory/test_writers.py)
- [tests/test_memory_auto_tail.py](tests/test_memory_auto_tail.py)
- [tests/test_memory_handler_native_ops.py](tests/test_memory_handler_native_ops.py)
- [tests/test_memory_handler_project_isolation.py](tests/test_memory_handler_project_isolation.py)
- [tests/test_memory_storage_router.py](tests/test_memory_storage_router.py)
- [tests/test_memory_sync.py](tests/test_memory_sync.py)
- [tests/test_memory_wrapper.py](tests/test_memory_wrapper.py)
- [tests/test_openai_responses_traffic_learner.py](tests/test_openai_responses_traffic_learner.py)
- [tests/test_pipeline.py](tests/test_pipeline.py)
- [tests/test_proxy_handler_helpers.py](tests/test_proxy_handler_helpers.py)
- [tests/test_proxy_memory_integration.py](tests/test_proxy_memory_integration.py)
- [tests/test_relevance_extra.py](tests/test_relevance_extra.py)
- [tests/test_usage_reporter_snapshot.py](tests/test_usage_reporter_snapshot.py)
- [tests/test_ws_memory_relay.py](tests/test_ws_memory_relay.py)

</details>



This page covers Headroom's memory subsystem integration with the FastAPI proxy server and the passive background traffic learning pipeline. It details how the `MemoryHandler` manages memory injection into the Live Zone versus tool-driven modes, how the `TrafficLearner` extracts architectural facts and error-recovery patterns from proxy traffic without LLM overhead, how projects are isolated via storage routing, and how memories synchronize bidirectionally with native agent files.

## Memory Proxy Integration

The `MemoryHandler` [headroom/proxy/memory_handler.py:167]() coordinates the injection of long-term memory into the **Live Zone** (the non-cached, most recent part of the prompt) and manages memory tools within the proxy request/response lifecycle.

### Operational Modes
The proxy supports two primary integration patterns for memory, defined by `MemoryMode` [headroom/proxy/memory_handler.py:53-72]():

1.  **Auto-Tail Mode (`MemoryMode.AUTO_TAIL`)**: Memory retrieval runs at request entry. Results are appended to the latest user message tail (the live zone). The cache hot zone (system prompt, instructions, and frozen prefix) is never mutated, preserving provider-side KV cache hit rates [headroom/proxy/memory_handler.py:57-60]().
2.  **Tool Mode (`MemoryMode.TOOL`)**: Auto-injection is disabled entirely. The model explicitly calls `memory_search` [headroom/proxy/memory_handler.py:76]() or other custom memory tools when it needs context. Retrieval runs in the tool execution path rather than the prompt-construction path [headroom/proxy/memory_handler.py:61-66]().

Additionally, the handler supports Anthropic's built-in `memory_20250818` native tool (`use_native_tool=True`) [headroom/proxy/memory_handler.py:89](), which requires the `context-management-2025-06-27` beta header [headroom/proxy/memory_handler.py:86]().

### Data Flow: Memory Injection and Tool Routing
The following diagram maps the integration between client requests, `MemoryHandler` [headroom/proxy/memory_handler.py:167](), `BackendRouter` [headroom/memory/storage_router.py:40](), and local vector storage backends [headroom/memory/backends/local.py]().

**MemoryHandler Request Lifecycle and Tool Dispatch**
```mermaid
sequenceDiagram
    participant C as "Client (Claude/Codex)"
    participant P as "HeadroomProxy"
    participant MH as "MemoryHandler"
    participant BR as "BackendRouter"
    participant B as "LocalBackend"

    C->>P: "POST /v1/messages (x-headroom-user-id)"
    P->>MH: "_ensure_initialized()"
    activate MH
    MH->>BR: "_init_backend_locked()"
    activate BR
    BR->>B: "Initialize SQLite-vec Backend"
    deactivate BR
    MH->>P: "Backend Ready"
    deactivate MH

    alt "AUTO_TAIL Mode"
        P->>MH: "search_and_format_context(user_id, messages)"
        activate MH
        MH->>BR: "resolve(RequestContext)"
        BR->>B: "search_memories(query)"
        B-->>MH: "Relevant Memories"
        deactivate MH
        P->>P: "Inject into Live Zone tail"
        P->>Provider: "Forwarded Request"
    else "TOOL Mode"
        P->>MH: "inject_tools(existing_tools)"
        MH-->>P: "Augmented Tools (memory_search, memory_save)"
        P->>Provider: "Forwarded Request"
        Provider-->>P: "Response (Tool Call: memory_save)"
        P->>MH: "handle_memory_tool_calls(response)"
        MH->>B: "save_memory(content)"
    end
    P-->>C: "Response"
```
Sources: [headroom/proxy/memory_handler.py:53-72](), [headroom/proxy/memory_handler.py:166-185](), [headroom/memory/storage_router.py:39-45]()

---

## Traffic Learner: Passive Extraction

The `TrafficLearner` [headroom/memory/traffic_learner.py:1-17]() implements a zero-latency, rule-based background worker that observes proxy request and response traffic to extract project-level patterns without incurring additional LLM inference costs [headroom/memory/traffic_learner.py:3-16]().

### Extraction Categories
`TrafficLearner` classifies observed interactions into four core categories defined in `PatternCategory` [headroom/memory/traffic_learner.py:121-128]():
*   **`ERROR_RECOVERY`**: Tool failures (e.g., `FileNotFoundError`, nonzero shell exit codes) followed by a successful retry on a subsequent turn [headroom/memory/traffic_learner.py:124]().
*   **`ENVIRONMENT`**: Working shell commands, verified paths, and tool availability [headroom/memory/traffic_learner.py:125]().
*   **`PREFERENCE`**: Repeated architectural choices or explicit user corrections [headroom/memory/traffic_learner.py:126]().
*   **`ARCHITECTURE`**: File structures, dependencies, and project conventions [headroom/memory/traffic_learner.py:127]().

### Error Recovery Heuristics
To prevent storing noisy duplicates, the learner normalizes bash command outputs, strips volatile suffixes (such as tail limits and redirection wrappers) via `_BASH_VOLATILE_SUFFIX_RE` [headroom/memory/traffic_learner.py:61-65](), and applies Levenshtein distance calculations [tests/test_memory/test_traffic_learner.py:23]() to correlate failed tool invocations with successful resolutions.

**Traffic Learner Observation and Extraction Pipeline**
```mermaid
graph TD
    subgraph "Proxy Pipeline"
        Req[("Incoming Request / Messages")] --> ProxyCore[("HeadroomProxy")]
        ProxyCore --> Resp[("Tool Outputs & Assistant Responses")]
    end

    subgraph "TrafficLearner [headroom/memory/traffic_learner.py]"
        Resp --> OnTool[("on_tool_result()")]
        OnTool --> Classify[("classify_error() / PatternCategory")]
        Classify --> Norm[("_canonicalize_user_text() / _normalize_hash_key()")]
        Norm --> Dedup[("Evidence Counter & Decay Engine")]
        Dedup --> Store[("Persist ExtractedPattern")]
    end

    style Req fill:#ace,stroke:#333,stroke-width:2px
    style Resp fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [headroom/memory/traffic_learner.py:1-140](), [tests/test_memory/test_traffic_learner.py:40-143]()

---

## Memory Query and Storage Routing

Headroom enforces strict project boundaries using a `BackendRouter` [headroom/memory/storage_router.py:40]() to prevent memory cross-contamination across different workspaces (GH #462) [headroom/memory/storage_router.py:135-142]().

### Storage Modes
The `MemoryStorageMode` configuration option [headroom/memory/storage_router.py:42]() determines how storage backends are partitioned:
*   **`PROJECT` (Default)**: Each resolved workspace project is assigned its own isolated storage database (e.g., SQLite file), making cross-project memory bleed structurally impossible [headroom/memory/storage_router.py:135-141]().
*   **`USER`**: Partitions storage strictly by `x-headroom-user-id`.
*   **`GLOBAL`**: Consolidates all memories into a single shared database instance.

### Query Construction
When auto-tail mode queries the backend, the query string is synthesized from the latest user message text combined with recent tool outputs and assistant turns. Query policy helpers extract these sources cleanly while stripping system reminders and harness boilerplate [headroom/proxy/memory_handler.py:166]().

**Storage Routing and Query Resolution Architecture**
```mermaid
graph TD
    subgraph "RequestContext"
        RC[("RequestContext")] --> PR[("ProjectResolver.resolve()")]
    end

    subgraph "Storage Routing [headroom/memory/storage_router.py]"
        PR --> BMode{{"MemoryStorageMode"}}
        BMode -->|PROJECT| ProjDB[("Project SQLite / Vector DB")]
        BMode -->|USER| UserDB[("User-scoped DB")]
        BMode -->|GLOBAL| GlobalDB[("Global Shared DB")]
    end

    subgraph "MemoryHandler [headroom/proxy/memory_handler.py]"
        MH[("MemoryHandler.search_and_format_context()")] --> BR[("BackendRouter")]
        BR --> ProjDB
    end

    style RC fill:#ace,stroke:#333,stroke-width:2px
    style MH fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [headroom/memory/storage_router.py:39-45](), [headroom/memory/storage_router.py:140-185](), [headroom/proxy/memory_handler.py:166-185]()

---

## Universal Memory Sync

Headroom provides bidirectional synchronization between its internal memory store and native agent file structures via dedicated sync adapters [tests/test_memory_sync.py:1-11]().

### Sync Adapters
Adapters translate between `AgentMemory` records and local agent formats:
*   **`ClaudeCodeAdapter`**: Manages Markdown files with YAML frontmatter located in Claude workspace memory directories [headroom/memory/sync_adapters/claude_code.py:3-37](). It handles collisions by appending content-hash suffixes to filenames.
*   **`CodexAdapter`**: Manages dedicated `## Headroom Shared Memory` sections embedded inside `AGENTS.md` files [headroom/memory/sync_adapters/codex_agent.py:1-16]().

### Synchronization Lifecycle
The synchronization process operates in two directions:
1.  **Import (`sync_import`)**: Reads agent markdown files into the internal vector backend, stamping lineage metadata (`source_agent`, `source_file`, `content_hash`) to ensure idempotency [tests/test_memory_sync.py:104-171]().
2.  **Export (`sync_export`)**: Writes newly saved database memories out to agent files while avoiding redundant echo loops [tests/test_memory_sync.py:173-215]().

**Bidirectional Memory Sync Architecture**
```mermaid
graph LR
    subgraph "Agent File Space"
        ClaudeMD[(".claude/memory/*.md")]
        CodexMD["AGENTS.md"]
    end

    subgraph "Headroom Sync Engine [headroom/memory/sync.py]"
        Sync[("sync() / sync_import() / sync_export()")]
        DB[("LocalBackend / SQLite-vec")]
    end

    ClaudeMD <-->|ClaudeCodeAdapter| Sync
    CodexMD <-->|CodexAdapter| Sync
    Sync <--> DB

    style Sync fill:#ace,stroke:#333,stroke-width:2px
    style DB fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [headroom/memory/sync.py:1-31](), [headroom/memory/sync_adapters/claude_code.py:32-37](), [headroom/memory/sync_adapters/codex_agent.py:1-16](), [tests/test_memory_sync.py:103-215]()

---

# Page: SDK and Integrations

# SDK and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [.release-please-manifest.json](.release-please-manifest.json)
- [.releasemetadata](.releasemetadata)
- [CHANGELOG.md](CHANGELOG.md)
- [headroom/__init__.py](headroom/__init__.py)
- [headroom/parser.py](headroom/parser.py)
- [headroom/utils.py](headroom/utils.py)
- [plugins/headroom-agent-hooks/.claude-plugin/plugin.json](plugins/headroom-agent-hooks/.claude-plugin/plugin.json)
- [plugins/headroom-agent-hooks/.github/plugin/plugin.json](plugins/headroom-agent-hooks/.github/plugin/plugin.json)
- [plugins/openclaw/package.json](plugins/openclaw/package.json)
- [plugins/opencode/package.json](plugins/opencode/package.json)
- [pyproject.toml](pyproject.toml)
- [sdk/typescript/package.json](sdk/typescript/package.json)
- [server.json](server.json)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_parser.py](tests/test_parser.py)
- [tests/test_utils.py](tests/test_utils.py)
- [uv.lock](uv.lock)

</details>



The Headroom ecosystem provides a multi-layered integration strategy designed to fit into any LLM application stack. Whether building a new Python application via `HeadroomClient` [headroom/__init__.py:197](), a TypeScript-based web service using `headroom-ai` [sdk/typescript/package.json:2-3](), or integrating with orchestration frameworks like Agno via `HeadroomAgnoModel` [headroom/integrations/agno/model.py:68](), Headroom offers native SDKs and adapters to optimize context consumption.

The following diagram illustrates the relationship between client spaces and code entities within the codebase.

### SDK and Integration Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PythonApp["Python Application"] --> |"wraps client"| HeadroomPythonSDK["Headroom Python SDK"]
        TSApp["TypeScript Service"] --> |"npm package"| HeadroomTSSDK["Headroom TypeScript SDK"]
        AgentFrameworks["Agent Frameworks"] --> |"adapters"| HeadroomPythonSDK
    end

    subgraph "CodeEntitySpace"
        HeadroomPythonSDK --> HeadroomClientPy["headroom.client:HeadroomClient"]
        HeadroomTSSDK --> SDKTypeScriptIndex["sdk/typescript/package.json"]
        AgentFrameworks --> HeadroomIntegrations["headroom/integrations/"]
    end

    subgraph "CoreLogic"
        HeadroomClientPy --> |"calls"| HeadroomCompressPy["headroom.compress:compress"]
        HeadroomCompressPy --> TransformPipelinePy["headroom.transforms.pipeline:TransformPipeline"]
    end

    SDKTypeScriptIndex -.-> |"HTTP POST /v1/compress"| HeadroomProxy["Headroom Proxy Server"]
```
Sources: [headroom/__init__.py:197-198](), [headroom/compress.py:171-179](), [sdk/typescript/package.json:2-3]()

---

## Python SDK

The Python SDK is the primary interface for programmatically interacting with Headroom's compression engine without using the standalone proxy server. The core of the SDK is the `HeadroomClient` [headroom/__init__.py:197](), which wraps existing LLM clients (`OpenAI`, `Anthropic`) to provide transparent optimization.

For simpler use cases, the SDK exposes a "one-function" API: `compress()` [headroom/__init__.py:86]() and `compress_spreadsheet()` [headroom/__init__.py:86](). These functions accept a list of messages or spreadsheet data and return a `CompressResult` [headroom/__init__.py:86]() containing optimized content and savings metrics.

### Key Capabilities:
*   **Transparent Wrapping**: Wrap an existing LLM client using `HeadroomClient` [headroom/__init__.py:197]() to intercept API calls.
*   **Simulation**: Use `client.chat.completions.simulate()` [headroom/__init__.py:50-53]() to calculate potential savings and view planned transforms before sending a request, returning a `SimulationResult` [headroom/__init__.py:121]().
*   **Provider Adapters**: Native support for `OpenAIProvider` [headroom/__init__.py:97]() and `AnthropicProvider` [headroom/__init__.py:98](). The SDK also supports `LiteLLM` [pyproject.toml:56]() for broader compatibility with various LLM APIs.
*   **Backends Layer**: The SDK leverages a backends layer for pricing and model resolution, along with a tokenizer registry [headroom/client.py:28]().
*   **Universal Compression Handler**: The `TransformPipeline` [headroom/transforms/__init__.py:135]() orchestrates the various compression stages.

For details, see [Python SDK](#6.1).

Sources: [headroom/__init__.py:50-53](), [headroom/__init__.py:86](), [headroom/__init__.py:97-98](), [headroom/__init__.py:121](), [headroom/__init__.py:197](), [headroom/client.py:28](), [headroom/transforms/__init__.py:135](), [pyproject.toml:56]()

---

## TypeScript SDK

The TypeScript SDK (`headroom-ai` on npm) provides a lightweight bridge for Node.js and browser-based applications [sdk/typescript/package.json:2-3](). It exports adapters for popular libraries including OpenAI, Anthropic, Gemini, and the Vercel AI SDK [sdk/typescript/package.json:14-65]().

### Integration Points:
*   **`compress()` API**: A direct function to perform context compression.
*   **Provider Adapters**: Native exports for `@ai-sdk/provider`, `@anthropic-ai/sdk`, and `openai` [sdk/typescript/package.json:75-80]().
*   **Path Utilities**: Includes utilities for handling file paths and other common operations.
*   **Delegation to Proxy**: The TypeScript SDK delegates compression requests to the Headroom proxy's HTTP endpoint for processing.
*   **Modular Exports**: Supports both ESM and CommonJS with dedicated entry points for each provider [sdk/typescript/package.json:14-65]().

For details, see [TypeScript SDK](#6.2).

Sources: [sdk/typescript/package.json:2-3](), [sdk/typescript/package.json:14-65](), [sdk/typescript/package.json:75-80]()

---

## Framework Integrations

Headroom provides first-class support for popular LLM orchestration frameworks. These integrations allow developers to add context optimization to complex agentic workflows with minimal code changes.

### Supported Frameworks:
| Framework | Integration Type | Code Pointer |
| :--- | :--- | :--- |
| **LangChain** | Chat Model & Retriever | `headroom.integrations.langchain` |
| **Agno** | Model Adapter | `headroom.integrations.agno.HeadroomAgnoModel` [headroom/integrations/agno/model.py:68]() |
| **LiteLLM** | Callback Hook | `litellm` [pyproject.toml:56]() |
| **ASGI** | Middleware | `headroom.integrations.asgi` |
| **AutoGen/CrewAI** | Integrations | `headroom.integrations.autogen`, `headroom.integrations.crewai` |
| **MCP** | Server Tools | `mcp` [pyproject.toml:81]() |

The Agno integration, specifically `HeadroomAgnoModel` [headroom/integrations/agno/model.py:68](), wraps any Agno model to apply Headroom context optimization before API calls [headroom/integrations/agno/model.py:70-74](). The MCP (Model Context Protocol) integration exposes `headroom_compress`, `headroom_retrieve`, and `stats` as tools that can be called by any MCP-compliant agent [pyproject.toml:81]().

For details, see [Framework Integrations](#6.3).

Sources: [headroom/integrations/agno/model.py:68](), [headroom/integrations/agno/model.py:70-74](), [pyproject.toml:56](), [pyproject.toml:81](), [uv.lock:53-54]()

---

## OpenClaw Plugin

The `headroom-openclaw` plugin [plugins/openclaw/package.json:2]() is a specialized integration for the OpenClaw agent ecosystem. It provides an automated lifecycle for proxy management and engine normalization.

### System Mapping: Code to Plugin Logic

```mermaid
graph LR
    subgraph "NaturalLanguagePluginSpace"
        OC_Hook["OpenClaw Hook"] --> PluginShim["plugins/openclaw/hook-shim"]
        OC_Ext["OpenClaw Extension"] --> DistIndexJS["plugins/openclaw/dist/index.js"]
    end

    subgraph "CodeEntitySpace"
        DistIndexJS --> HeadroomAINPM["headroom-ai (npm)"]
        HeadroomAINPM --> |"delegates to HTTP endpoint"| HeadroomProxy["Headroom Proxy Server"]
    end
```
Sources: [plugins/openclaw/package.json:40-55](), [sdk/typescript/package.json:2-3]()

The plugin utilizes a `ProxyManager` to handle the lifecycle of the optimization layer, ensuring that agent traffic is routed through the `headroom-proxy` while maintaining compatibility with the `headroom-agent-hooks` marketplace [plugins/headroom-agent-hooks/.claude-plugin/plugin.json:1-17](). It also includes utilities for engine normalization and gateway configuration, and integrates with the `headroom-agent-hooks` marketplace plugin. The `OpenCode` plugin and the transport layer are also part of this integration.

For details, see [OpenClaw Plugin](#6.4).

Sources: [plugins/headroom-agent-hooks/.claude-plugin/plugin.json:1-17](), [plugins/openclaw/package.json:2](), [plugins/openclaw/package.json:40-55]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/headroom-proxy/data/model_prices_and_context_window.json](crates/headroom-proxy/data/model_prices_and_context_window.json)
- [crates/headroom-proxy/src/compression/model_limits.rs](crates/headroom-proxy/src/compression/model_limits.rs)
- [dashboard-cache-ttl-main.png](dashboard-cache-ttl-main.png)
- [headroom/backends/anyllm.py](headroom/backends/anyllm.py)
- [headroom/backends/litellm.py](headroom/backends/litellm.py)
- [headroom/models/registry.py](headroom/models/registry.py)
- [headroom/pricing/__init__.py](headroom/pricing/__init__.py)
- [headroom/pricing/counterfactual.py](headroom/pricing/counterfactual.py)
- [headroom/pricing/deepseek_prices.py](headroom/pricing/deepseek_prices.py)
- [headroom/pricing/deepseek_tiers.py](headroom/pricing/deepseek_tiers.py)
- [headroom/pricing/litellm_model_resolution.py](headroom/pricing/litellm_model_resolution.py)
- [headroom/pricing/litellm_pricing.py](headroom/pricing/litellm_pricing.py)
- [headroom/pricing/registry.py](headroom/pricing/registry.py)
- [headroom/providers/anthropic.py](headroom/providers/anthropic.py)
- [headroom/providers/cohere.py](headroom/providers/cohere.py)
- [headroom/providers/google.py](headroom/providers/google.py)
- [headroom/providers/openai.py](headroom/providers/openai.py)
- [headroom/providers/openai_compatible.py](headroom/providers/openai_compatible.py)
- [headroom/proxy/savings.py](headroom/proxy/savings.py)
- [headroom/tokenizers/base.py](headroom/tokenizers/base.py)
- [headroom/tokenizers/estimator.py](headroom/tokenizers/estimator.py)
- [headroom/tokenizers/huggingface.py](headroom/tokenizers/huggingface.py)
- [headroom/tokenizers/registry.py](headroom/tokenizers/registry.py)
- [headroom/tokenizers/tiktoken_counter.py](headroom/tokenizers/tiktoken_counter.py)
- [tests/_dotenv.py](tests/_dotenv.py)
- [tests/_pricing_models.py](tests/_pricing_models.py)
- [tests/test_backend_anyllm.py](tests/test_backend_anyllm.py)
- [tests/test_backend_bugs.py](tests/test_backend_bugs.py)
- [tests/test_bedrock_region.py](tests/test_bedrock_region.py)
- [tests/test_bedrock_tool_result_cache_and_streaming_stats.py](tests/test_bedrock_tool_result_cache_and_streaming_stats.py)
- [tests/test_bundled_tools_savings.py](tests/test_bundled_tools_savings.py)
- [tests/test_cost_budget_basis.py](tests/test_cost_budget_basis.py)
- [tests/test_cost_card_attribution.py](tests/test_cost_card_attribution.py)
- [tests/test_cost_tracker_counterfactual.py](tests/test_cost_tracker_counterfactual.py)
- [tests/test_counterfactual_pricing.py](tests/test_counterfactual_pricing.py)
- [tests/test_huggingface_tokenizer_timeout.py](tests/test_huggingface_tokenizer_timeout.py)
- [tests/test_litellm_caller_key.py](tests/test_litellm_caller_key.py)
- [tests/test_litellm_nonstream_cache_usage.py](tests/test_litellm_nonstream_cache_usage.py)
- [tests/test_litellm_openai_passthrough.py](tests/test_litellm_openai_passthrough.py)
- [tests/test_litellm_probe_fallback_logs.py](tests/test_litellm_probe_fallback_logs.py)
- [tests/test_litellm_thinking_fidelity.py](tests/test_litellm_thinking_fidelity.py)
- [tests/test_litellm_transport_errors.py](tests/test_litellm_transport_errors.py)
- [tests/test_memory_tracker_integration.py](tests/test_memory_tracker_integration.py)
- [tests/test_memory_usage_integration.py](tests/test_memory_usage_integration.py)
- [tests/test_model_alias_targets_are_priced.py](tests/test_model_alias_targets_are_priced.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_openai_model_table_resolution.py](tests/test_openai_model_table_resolution.py)
- [tests/test_original_snapshot_in_place_hook.py](tests/test_original_snapshot_in_place_hook.py)
- [tests/test_output_only_request_blocks.py](tests/test_output_only_request_blocks.py)
- [tests/test_pricing.py](tests/test_pricing.py)
- [tests/test_pricing_from_litellm.py](tests/test_pricing_from_litellm.py)
- [tests/test_pricing_litellm.py](tests/test_pricing_litellm.py)
- [tests/test_pricing_litellm_model_resolution.py](tests/test_pricing_litellm_model_resolution.py)
- [tests/test_provider_model_fallback.py](tests/test_provider_model_fallback.py)
- [tests/test_providers/test_anthropic.py](tests/test_providers/test_anthropic.py)
- [tests/test_providers/test_cohere.py](tests/test_providers/test_cohere.py)
- [tests/test_providers/test_deepseek.py](tests/test_providers/test_deepseek.py)
- [tests/test_providers/test_google.py](tests/test_providers/test_google.py)
- [tests/test_providers/test_openai.py](tests/test_providers/test_openai.py)
- [tests/test_providers/test_universal.py](tests/test_providers/test_universal.py)
- [tests/test_proxy_anthropic_model_sanitization.py](tests/test_proxy_anthropic_model_sanitization.py)
- [tests/test_proxy_streaming_resilience.py](tests/test_proxy_streaming_resilience.py)
- [tests/test_savings_items.py](tests/test_savings_items.py)
- [tests/test_savings_provider_matrix.py](tests/test_savings_provider_matrix.py)
- [tests/test_savings_record.py](tests/test_savings_record.py)
- [tests/test_strands_tokenizer.py](tests/test_strands_tokenizer.py)
- [tests/test_token_count_cache.py](tests/test_token_count_cache.py)
- [tests/test_tokenizer_encoding_resolution.py](tests/test_tokenizer_encoding_resolution.py)
- [tests/test_tokenizer_selection_coverage.py](tests/test_tokenizer_selection_coverage.py)
- [tests/test_tokenizers.py](tests/test_tokenizers.py)
- [tests/test_tokenizers/test_tiktoken_load_timeout.py](tests/test_tokenizers/test_tiktoken_load_timeout.py)

</details>



The Headroom Python SDK provides a high-level programmatic interface for integrating Headroom's compression and optimization capabilities directly into Python applications. It centers around `HeadroomClient` [headroom/client.py:1-50](), which orchestrates content-aware transformations, token counting, and provider-specific adaptations.

## HeadroomClient API

`HeadroomClient` serves as the primary entry point for SDK users. It manages the lifecycle of compression requests and provides methods to execute optimized LLM calls or simulate savings.

### Key Methods

*   **`compress()`**: The core functional API that applies `TransformPipeline` to a list of messages. It uses a lazy-initialized singleton pipeline to detect content types and apply compression strategies [headroom/client.py:100-102](), [headroom/client.py:171-193]().
*   **`simulate()`**: Runs the compression pipeline and returns a `SimulationResult` containing expected token savings, cost reductions, and a list of applied transforms without executing an LLM call [headroom/client.py:151-168]().
*   **`validate_setup()`**: A diagnostic method to verify configuration, check provider connectivity, and ensure tokenizers load correctly [headroom/client.py:204-206]().

### Data Flow: Compression Orchestration

The diagram below maps natural language inputs and LLM messages to the core classes and modules executing the transformation pipeline.

**Diagram: HeadroomClient Request Lifecycle from Natural Language to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMessages["User Chat Messages & Prompts"]
        ModelConfig["Model Identifier e.g. gpt-4o"]
    end

    subgraph "Code Entity Space"
        HeadroomClient["HeadroomClient (headroom/client.py)"]
        TokenizerRegistry["TokenizerRegistry (headroom/tokenizers/registry.py)"]
        TransformPipeline["TransformPipeline (headroom/transforms/pipeline.py)"]
        ContentRouter["ContentRouter (headroom/transforms/content_router.py)"]
        CompressionCache["CompressionCache (headroom/cache/compression_cache.py)"]
        RustCore["RustCore (_core.detect_content_type)"]
        Backend["Backend (headroom/backends/base.py)"]
    end

    UserMessages --> HeadroomClient
    ModelConfig --> HeadroomClient
    HeadroomClient -- "get_tokenizer(model)" --> TokenizerRegistry
    HeadroomClient -- "apply(messages)" --> TransformPipeline
    TransformPipeline -- "route(section)" --> ContentRouter
    ContentRouter -- "lookup(hash)" --> CompressionCache
    ContentRouter -- "detect(content)" --> RustCore
    TransformPipeline -- "optimized_messages" --> Backend
```
Sources: [headroom/client.py:1-50](), [headroom/client.py:100-102](), [headroom/client.py:151-168](), [headroom/client.py:171-193](), [headroom/client.py:204-206](), [headroom/transforms/pipeline.py:1-25](), [headroom/tokenizers/registry.py:1-20]().

---

## Provider Adapters

Headroom uses a provider abstraction layer to handle variations in tokenization, context limits, and pricing models across different LLM vendors.

| Provider | Implementation | Token Counting | Features |
| :--- | :--- | :--- | :--- |
| **Anthropic** | `AnthropicProvider` | Official Token Count API | Precise counting for tools/JSON; handles 1M context models [headroom/providers/anthropic.py:88-102]() |
| **OpenAI** | `OpenAIProvider` | `tiktoken` | Accurate BPE counting; supports `o200k_base` for GPT-4o/o1 [headroom/providers/openai.py:58-72]() |
| **Bedrock** | `LiteLLMBackend` | Provider-specific | Cross-region inference profiles e.g. `us.anthropic...` [headroom/backends/litellm.py:104-121]() |
| **LiteLLM** | `LiteLLMBackend` | Provider-specific | Supports 100+ providers via `litellm.acompletion` [headroom/backends/litellm.py:59-60]() |
| **AnyLLM** | `AnyLLMBackend` | Provider-specific | Unified interface to 38+ providers [headroom/backends/anyllm.py:1-5]() |

### Model Capabilities and Pricing
The SDK maintains a registry of model metadata, including context windows and pricing per 1M tokens. Every entry is verified against `litellm` pricing metadata [headroom/providers/openai.py:25-27](). Users can override these defaults via the `HEADROOM_MODEL_LIMITS` environment variable or a `models.json` file [headroom/providers/openai.py:183-207](), [headroom/providers/anthropic.py:154-170]().

Sources: [headroom/providers/anthropic.py:85-109](), [headroom/providers/openai.py:73-105](), [headroom/providers/openai_compatible.py:1-30]().

---

## Backends Layer

The backends layer abstracts the transport mechanism for sending optimized requests to providers.

### LiteLLM Integration
*   **`LiteLLMBackend`**: Leverages `litellm` to support over 100 providers while Headroom handles compression [headroom/backends/litellm.py:1-11](). 
*   **Environment Safety**: It snapshots `os.environ` before importing `litellm` and restores it afterward to prevent `dotenv.load_dotenv()` from leaking keys into the active process environment [headroom/backends/litellm.py:55-64]().

### AWS Bedrock Inference Profiles
The SDK includes specialized logic for AWS Bedrock cross-region inference profiles.
*   **`_bedrock_region_prefix`**: Maps AWS regions to inference-profile tags like `us`, `eu`, `apac`, or `au` [headroom/backends/litellm.py:104-122]().
*   **`_fetch_bedrock_inference_profiles`**: Dynamically discovers available profiles using `boto3.list_inference_profiles()`. If the API call fails, it falls back to a static map of GA Claude models [headroom/backends/litellm.py:124-161](), [headroom/backends/litellm.py:175-195]().

Sources: [headroom/backends/litellm.py:1-65](), [headroom/backends/anyllm.py:28-63]().

---

## Tokenizer Registry

Accurate token counting is critical for maintaining the "Live Zone" and calculating savings. The SDK uses a `TokenCounter` protocol that wraps various tokenizer backends.

### Tiktoken (OpenAI)
`TiktokenCounter` implements `BaseTokenizer` for OpenAI models. 
*   **Bounded Loading**: To prevent requests from hanging if the BPE vocabulary download stalls, it uses a worker thread with a timeout governed by `HEADROOM_TIKTOKEN_LOAD_TIMEOUT_SECONDS` [headroom/tokenizers/tiktoken_counter.py:38-42](), [headroom/tokenizers/tiktoken_counter.py:130-146]().
*   **Encoding Selection**: Correctly handles versioned models using prefix matching, ensuring `gpt-4.1` uses `o200k_base` while `gpt-4-0613` uses `cl100k_base` [headroom/tokenizers/tiktoken_counter.py:185-190](), [tests/test_tokenizers.py:54-69]().

### Tokenizer Logic and Safety
*   **Coercion**: `coerce_countable_text` ensures that non-string tool-call fields such as `None` or raw dicts are serialized to JSON before counting, preventing `TypeError` crashes [headroom/tokenizers/base.py:83-108]().
*   **Oversized Blobs**: For serialized strings larger than 50,000 characters, the tokenizer samples the string instead of performing a full count to avoid blocking the event loop [headroom/tokenizers/base.py:159-162]().
*   **Memoization**: `TokenCountCache` provides an exact memo for `count_text`, capped at 4,096 entries or 8MB of text to bound memory usage [headroom/tokenizers/base.py:24-26](), [headroom/tokenizers/base.py:49-62]().

**Diagram: Tokenizer and Provider Association Bridging Natural Language to Code Entities**
```mermaid
graph LR
    subgraph "Natural Language Space"
        RawUserText["Raw User Text & Strings"]
        ChatTurns["Chat Turn Array Messages"]
    end

    subgraph "Code Entity Space"
        TokenizerRegistry["TokenizerRegistry (headroom/tokenizers/registry.py)"]
        TokenCounterInterface["TokenCounter Protocol (headroom/tokenizers/base.py)"]
        TiktokenCounter["TiktokenCounter (headroom/tokenizers/tiktoken_counter.py)"]
        AnthropicProvider["AnthropicProvider (headroom/providers/anthropic.py)"]
        EstimatingCounter["EstimatingTokenCounter (headroom/tokenizers/estimator.py)"]
        CharCounter["CharacterCounter (headroom/tokenizers/character_counter.py)"]
    end

    RawUserText --> TokenizerRegistry
    ChatTurns --> TokenizerRegistry
    TokenizerRegistry -- "returns" --> TokenCounterInterface
    TokenCounterInterface <|-- TiktokenCounter
    TokenCounterInterface <|-- AnthropicProvider
    TokenCounterInterface <|-- EstimatingCounter
    TokenCounterInterface <|-- CharCounter
```

Sources: [headroom/tokenizers/base.py:46-124](), [headroom/tokenizers/tiktoken_counter.py:107-160](), [headroom/tokenizers/registry.py:1-20]().

---

## Universal Compression Handler

The `headroom/parser.py` module provides utilities for detecting waste signals and extracting content from various message formats.

### Waste Signal Detection
`detect_waste_signals` analyzes text for patterns indicating token waste:
*   **HTML Noise**: Identifies tags and comments [headroom/parser.py:17-18]().
*   **Base64 Blobs**: Detects long alphanumeric strings [headroom/parser.py:19]().
*   **Whitespace**: Measures tokens that could be saved by normalizing excessive spaces or newlines [headroom/parser.py:20](), [headroom/parser.py:178-187]().
*   **JSON Bloat**: Identifies large JSON blocks exceeding 500 tokens [headroom/parser.py:21](), [headroom/parser.py:189-194]().

### Tool Result Extraction
The parser includes specialized logic to extract text from complex tool payloads:
*   **`_extract_tool_result_text`**: Handles Anthropic `tool_result` blocks and Bedrock `toolResult` items, extracting text while skipping non-text blocks like images [headroom/parser.py:118-147]().
*   **`_coerce_tool_call_to_dict`**: Normalizes streaming `ChoiceDeltaToolCall` objects into canonical OpenAI-style dicts to ensure the parser can process them correctly [headroom/parser.py:56-76]().

Sources: [headroom/parser.py:1-50](), [headroom/parser.py:150-195](), [headroom/client.py:64-67]().

---

# Page: TypeScript SDK

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/bun.lock](docs/bun.lock)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [e2e/wrap/tools/package-lock.json](e2e/wrap/tools/package-lock.json)
- [e2e/wrap/tools/package.json](e2e/wrap/tools/package.json)
- [plugins/openclaw/package-lock.json](plugins/openclaw/package-lock.json)
- [plugins/openclaw/src/tools/headroom-retrieve.ts](plugins/openclaw/src/tools/headroom-retrieve.ts)
- [plugins/openclaw/tsconfig.json](plugins/openclaw/tsconfig.json)
- [plugins/opencode/package-lock.json](plugins/opencode/package-lock.json)
- [plugins/opencode/src/entry.opencode.ts](plugins/opencode/src/entry.opencode.ts)
- [plugins/opencode/src/provider.ts](plugins/opencode/src/provider.ts)
- [plugins/opencode/src/retrieve.test.ts](plugins/opencode/src/retrieve.test.ts)
- [plugins/opencode/src/retrieve.ts](plugins/opencode/src/retrieve.ts)
- [sdk/typescript/package-lock.json](sdk/typescript/package-lock.json)
- [sdk/typescript/src/adapters/anthropic.ts](sdk/typescript/src/adapters/anthropic.ts)
- [sdk/typescript/src/adapters/gemini.ts](sdk/typescript/src/adapters/gemini.ts)
- [sdk/typescript/src/adapters/openai.ts](sdk/typescript/src/adapters/openai.ts)
- [sdk/typescript/src/adapters/vercel-ai.ts](sdk/typescript/src/adapters/vercel-ai.ts)
- [sdk/typescript/src/client.ts](sdk/typescript/src/client.ts)
- [sdk/typescript/src/compress.ts](sdk/typescript/src/compress.ts)
- [sdk/typescript/src/index.ts](sdk/typescript/src/index.ts)
- [sdk/typescript/src/paths.ts](sdk/typescript/src/paths.ts)
- [sdk/typescript/src/types.ts](sdk/typescript/src/types.ts)
- [sdk/typescript/src/types/config.ts](sdk/typescript/src/types/config.ts)
- [sdk/typescript/src/utils/format.ts](sdk/typescript/src/utils/format.ts)
- [sdk/typescript/test/adapters/anthropic.test.ts](sdk/typescript/test/adapters/anthropic.test.ts)
- [sdk/typescript/test/adapters/gemini.test.ts](sdk/typescript/test/adapters/gemini.test.ts)
- [sdk/typescript/test/adapters/vercel-ai.test.ts](sdk/typescript/test/adapters/vercel-ai.test.ts)
- [sdk/typescript/test/client-expanded.test.ts](sdk/typescript/test/client-expanded.test.ts)
- [sdk/typescript/test/client.test.ts](sdk/typescript/test/client.test.ts)
- [sdk/typescript/test/compress.test.ts](sdk/typescript/test/compress.test.ts)
- [sdk/typescript/test/mdx-examples.test.ts](sdk/typescript/test/mdx-examples.test.ts)
- [sdk/typescript/test/paths.test.ts](sdk/typescript/test/paths.test.ts)
- [sdk/typescript/test/types.test-d.ts](sdk/typescript/test/types.test-d.ts)
- [sdk/typescript/test/utils/format.test.ts](sdk/typescript/test/utils/format.test.ts)
- [sdk/typescript/tsconfig.typecheck.json](sdk/typescript/tsconfig.typecheck.json)
- [sdk/typescript/vitest.config.ts](sdk/typescript/vitest.config.ts)

</details>



The `headroom-ai` npm package provides a high-level TypeScript interface for interacting with the Headroom optimization proxy [sdk/typescript/package-lock.json:2-3](). It serves as a JavaScript/TypeScript parity shell for the backend proxy and Python SDK, offering native support for the Node.js ecosystem, specialized provider adapters, and seamless Vercel AI SDK integration [sdk/typescript/package.json:11-26]().

## Core API: `compress()` and `HeadroomClient`

The SDK exposes its capabilities through `HeadroomClient` and functional wrappers like `compress()`. `HeadroomClient` manages network calls to the Headroom proxy, handling connection timeouts, payload serialization, and sub-clients for OpenAI-style chat completions (`chat.completions`) and Anthropic-style messages (`messages`) [sdk/typescript/src/client.ts:1-197]().

When executing compression or routing requests through the proxy, the client serializes conversation histories and applies custom headroom parameters (`headroomMode`, `headroomCachePrefixTokens`, `headroomOutputBufferTokens`, `headroomKeepTurns`, and `headroomToolProfiles`) via custom HTTP headers or request bodies [sdk/typescript/src/client.ts:70-120]().

Title: Headroom SDK Request Lifecycle
```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Client as "HeadroomClient"
    participant Chat as "ChatCompletions"
    participant Utils as "detectFormat()"
    participant Proxy as "Headroom Proxy Endpoint"

    App->>Client: compress(messages, options)
    Client->>Utils: detectFormat(messages)
    Utils-->>Client: MessageFormat
    Client->>Proxy: POST /v1/compress
    Proxy-->>Client: ProxyCompressResponse
    Client-->>App: CompressResult
    
    App->>Chat: chat.completions.create(params)
    Chat->>Proxy: POST /v1/chat/completions
    Proxy-->>Chat: HTTP Response / SSE Stream
    Chat-->>App: Completion Result
```
Sources: [sdk/typescript/src/client.ts:1-181](), [sdk/typescript/src/utils/format.ts:33-62]()

## Universal Message Format Detection & Conversion

To support diverse client libraries, the SDK includes a structural message format detector and bidirectional converters in `sdk/typescript/src/utils/format.ts` [sdk/typescript/src/utils/format.ts:1-63](). 

The `detectFormat()` function inspects conversation arrays structurally (looking for keys like `parts` for Gemini, hyphenated types like `tool-call` for Vercel, underscored types like `tool_use` for Anthropic, or `tool_calls` for OpenAI) [sdk/typescript/src/utils/format.ts:33-62](). Once identified, messages are translated into OpenAI's schema (the proxy's lingua franca) before dispatch, and converted back upon receipt [sdk/typescript/src/utils/format.ts:71-180]().

Title: Format Conversion and Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language & Client Formats"
        VercelMsg["Vercel CoreMessage"]
        AnthropicMsg["Anthropic ContentBlock"]
        GeminiMsg["Gemini Parts List"]
        OpenAIMsg["OpenAI Message Format"]
    end

    subgraph "Code Entity Space"
        Detect["detectFormat()"]
        V2O["vercelToOpenAI()"]
        A2O["anthropicToOpenAI()"]
        G2O["geminiToOpenAI()"]
        ProxyInput["OpenAI Lingua Franca Payload"]
    end

    VercelMsg --> Detect
    AnthropicMsg --> Detect
    GeminiMsg --> Detect
    OpenAIMsg --> Detect

    Detect -->|vercel| V2O
    Detect -->|anthropic| A2O
    Detect -->|gemini| G2O
    Detect -->|openai| ProxyInput

    V2O --> ProxyInput
    A2O --> ProxyInput
    G2O --> ProxyInput
```
Sources: [sdk/typescript/src/utils/format.ts:1-180](), [sdk/typescript/test/utils/format.test.ts:1-210]()

## Provider Adapters & Vercel AI Integration

The SDK offers specialized middleware and adapters for framework-level integration [sdk/typescript/package-lock.json:11-32](). 

### Vercel AI SDK Integration
The Vercel adapter (`sdk/typescript/src/adapters/vercel-ai.ts`) exports `headroomMiddleware`, `compressVercelMessages`, and `withHeadroom` [sdk/typescript/test/adapters/vercel-ai.test.ts:1-7](). `headroomMiddleware` intercepts prompt generation parameters (`transformParams`), automatically compressing input prompts before they reach the language model provider [sdk/typescript/test/adapters/vercel-ai.test.ts:42-70]().

| Adapter Function | Target Framework | Description |
| :--- | :--- | :--- |
| `headroomMiddleware` | Vercel AI SDK (`ai`) | Intercepts model parameters and applies transparent prompt compression. |
| `compressVercelMessages` | Vercel AI SDK (`ai`) | Directly compresses Vercel `CoreMessage` arrays. |
| `withHeadroom` | Vercel AI SDK (`ai`) | Wraps a `LanguageModelV3/V4` instance to route completions via Headroom. |

Sources: [sdk/typescript/test/adapters/vercel-ai.test.ts:1-228](), [sdk/typescript/package-lock.json:11-46]()

## Configuration, Environment, and Path Utilities

The SDK initializes its base URL, request timeouts, and fallbacks using explicit constructor options or environment variables [sdk/typescript/src/client.ts:44-53](). By default, it communicates with a local proxy instance at `http://localhost:8787` [sdk/typescript/src/client.ts:44]().

Error management maps proxy HTTP status codes to typed exceptions (`HeadroomConnectionError`, `HeadroomAuthError`, `HeadroomCompressError`) via `mapProxyError()` [sdk/typescript/src/client.ts:19](). Path utilities (`sdk/typescript/src/paths.ts`) handle locating local configuration files within the `.headroom` directory workspace.

Sources: [sdk/typescript/src/client.ts:1-53](), [sdk/typescript/src/paths.ts:1-50]()

---

# Page: Framework Integrations

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/installation.mdx](docs/content/docs/installation.mdx)
- [docs/content/docs/mcp.mdx](docs/content/docs/mcp.mdx)
- [headroom/cli/evals.py](headroom/cli/evals.py)
- [headroom/cli/mcp.py](headroom/cli/mcp.py)
- [headroom/integrations/__init__.py](headroom/integrations/__init__.py)
- [headroom/integrations/_compress_backend.py](headroom/integrations/_compress_backend.py)
- [headroom/integrations/_metrics.py](headroom/integrations/_metrics.py)
- [headroom/integrations/agno/model.py](headroom/integrations/agno/model.py)
- [headroom/integrations/asgi.py](headroom/integrations/asgi.py)
- [headroom/integrations/autogen/agents.py](headroom/integrations/autogen/agents.py)
- [headroom/integrations/crewai/agents.py](headroom/integrations/crewai/agents.py)
- [headroom/integrations/langchain/__init__.py](headroom/integrations/langchain/__init__.py)
- [headroom/integrations/langchain/agents.py](headroom/integrations/langchain/agents.py)
- [headroom/integrations/langchain/chat_model.py](headroom/integrations/langchain/chat_model.py)
- [headroom/integrations/langchain/langgraph.py](headroom/integrations/langchain/langgraph.py)
- [headroom/integrations/langchain/langsmith.py](headroom/integrations/langchain/langsmith.py)
- [headroom/integrations/langchain/memory.py](headroom/integrations/langchain/memory.py)
- [headroom/integrations/langchain/retriever.py](headroom/integrations/langchain/retriever.py)
- [headroom/integrations/langchain/streaming.py](headroom/integrations/langchain/streaming.py)
- [headroom/integrations/litellm_callback.py](headroom/integrations/litellm_callback.py)
- [headroom/integrations/strands/model.py](headroom/integrations/strands/model.py)
- [headroom/providers/kimi/__init__.py](headroom/providers/kimi/__init__.py)
- [headroom/providers/kimi/runtime.py](headroom/providers/kimi/runtime.py)
- [headroom/proxy/output_turn_policy.py](headroom/proxy/output_turn_policy.py)
- [tests/fixtures/headroom-issue-3054.json](tests/fixtures/headroom-issue-3054.json)
- [tests/fixtures/headroom-issue-3570.json](tests/fixtures/headroom-issue-3570.json)
- [tests/test_cli/test_mcp.py](tests/test_cli/test_mcp.py)
- [tests/test_cli/test_mcp_reconcile.py](tests/test_cli/test_mcp_reconcile.py)
- [tests/test_cli/test_serena_reconcile.py](tests/test_cli/test_serena_reconcile.py)
- [tests/test_cli/test_wrap_dead_marker_selfheal.py](tests/test_cli/test_wrap_dead_marker_selfheal.py)
- [tests/test_cli/test_wrap_foreign_listener.py](tests/test_cli/test_wrap_foreign_listener.py)
- [tests/test_cli/test_wrap_kimi.py](tests/test_cli/test_wrap_kimi.py)
- [tests/test_cli/test_wrap_openclaw.py](tests/test_cli/test_wrap_openclaw.py)
- [tests/test_integration_metric_timestamps_utc.py](tests/test_integration_metric_timestamps_utc.py)
- [tests/test_integrations/agno/test_model.py](tests/test_integrations/agno/test_model.py)
- [tests/test_integrations/autogen/test_agents.py](tests/test_integrations/autogen/test_agents.py)
- [tests/test_integrations/crewai/test_agents.py](tests/test_integrations/crewai/test_agents.py)
- [tests/test_integrations/langchain/test_agents.py](tests/test_integrations/langchain/test_agents.py)
- [tests/test_integrations/langchain/test_chat_model.py](tests/test_integrations/langchain/test_chat_model.py)
- [tests/test_integrations/langchain/test_extended.py](tests/test_integrations/langchain/test_extended.py)
- [tests/test_integrations/langchain/test_memory.py](tests/test_integrations/langchain/test_memory.py)
- [tests/test_integrations/langchain/test_retriever.py](tests/test_integrations/langchain/test_retriever.py)
- [tests/test_integrations/langchain/test_streaming.py](tests/test_integrations/langchain/test_streaming.py)
- [tests/test_integrations/test_compress_backend.py](tests/test_integrations/test_compress_backend.py)
- [tests/test_integrations/test_litellm_callback.py](tests/test_integrations/test_litellm_callback.py)
- [tests/test_litellm_callback.py](tests/test_litellm_callback.py)
- [tests/test_output_turn_policy.py](tests/test_output_turn_policy.py)

</details>



## Purpose and Scope

The Headroom framework provides native integrations for popular LLM orchestration libraries, agent frameworks, and HTTP routing runtimes. These integrations simplify the adoption of context optimization by wrapping standard model interfaces, providing standalone helpers for tool outputs, implementing callbacks for proxy frameworks, and exposing Model Context Protocol (MCP) server tools.

Sources: [headroom/integrations/__init__.py:1-45](), [docs/content/docs/installation.mdx:111-116]()

---

## LangChain and LangGraph Integration

Headroom integrates with LangChain by wrapping `BaseChatModel` [headroom/integrations/langchain/chat_model.py:42-42](), providing agent tool wrappers [headroom/integrations/langchain/agents.py:76-77](), message history management [headroom/integrations/langchain/memory.py:61-68](), and specialized retriever compressors.

### HeadroomChatModel
The `HeadroomChatModel` class [headroom/integrations/langchain/chat_model.py:105-152]() extends LangChain's `BaseChatModel` [headroom/integrations/langchain/chat_model.py:42-42](). It intercepts model generation calls to apply the `TransformPipeline` [headroom/integrations/langchain/chat_model.py:67-67]() before forwarding the payload to the underlying provider model.

*   **Provider Detection:** Automatically identifies the underlying model provider (OpenAI, Anthropic, Google) via `get_model_name_from_langchain` [headroom/integrations/langchain/chat_model.py:69-69]() to ensure accurate token counting.
*   **Message Normalization:** Converts LangChain `BaseMessage` objects [headroom/integrations/langchain/chat_model.py:43-49]() into standardized format dictionaries for optimization.
*   **Streaming Support:** Transparently handles streaming token generation while maintaining optimization metrics [headroom/integrations/langchain/chat_model.py:341-361]().
*   **Optimization Metrics:** Tracks `tokens_before`, `tokens_after`, `tokens_saved`, and `compression_ratio` for each invocation.

### HeadroomToolWrapper
The `HeadroomToolWrapper` class [headroom/integrations/langchain/agents.py:76-77]() wraps any LangChain `BaseTool` [headroom/integrations/langchain/agents.py:31-31]() to automatically compress tool outputs exceeding `min_chars_to_compress` [headroom/integrations/langchain/agents.py:103-122]() using `compress_tool_result` [headroom/integrations/langchain/agents.py:46-46](). It tracks per-tool compression metrics via `ToolMetricsCollector` [headroom/integrations/langchain/agents.py:43-43]().

**Diagram: Framework to Code Entity Mapping for Model Wrappers**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LangChainChatModelInvocation"] --> B["HeadroomChatModel"]
        C["AgnoAgentRun"] --> D["HeadroomAgnoModel"]
    end

    subgraph "CodeEntitySpace"
        B --> E["headroom.integrations.langchain.chat_model.HeadroomChatModel"]
        D --> F["headroom.integrations.agno.model.HeadroomAgnoModel"]
        E --> G["headroom.transforms.pipeline.TransformPipeline"]
        F --> G
    end
```

Sources: [headroom/integrations/langchain/chat_model.py:40-160](), [headroom/integrations/langchain/agents.py:30-125](), [headroom/integrations/__init__.py:47-82]()

---

## Agno and AutoGen/CrewAI Integration

Headroom provides framework adapters for agent architectures that rely on model-wrapping or tool-interception patterns.

### HeadroomAgnoModel
The `HeadroomAgnoModel` dataclass [headroom/integrations/agno/model.py:54-55]() extends Agno's `Model` [headroom/integrations/agno/model.py:21-21]() to intercept and optimize context prior to dispatching model requests. It forwards capability attributes from the underlying wrapped model [headroom/integrations/agno/model.py:153-156]() to preserve framework introspection (such as Agno's reasoning detection).

### AutoGen and CrewAI
AutoGen and CrewAI integrations provide tool-wrapping utilities (`wrap_tools_with_headroom`) [headroom/integrations/__init__.py:132-157]() that intercept tool executions and compress bulky JSON or text results before they re-enter agent conversation histories.

Sources: [headroom/integrations/agno/model.py:20-170](), [headroom/integrations/__init__.py:114-162]()

---

## Strands Integration

Headroom integrates with AWS Strands Agents to optimize tool outputs and conversation history dynamically.

*   **Hook Provider:** Intercepts tool execution events via event hooks to compress large tool results using `SmartCrusher` [headroom/integrations/strands/hooks.py:204-240]().
*   **Relevance Scoring:** Preserves items that match the user's active query context [headroom/integrations/strands/hooks.py:100-106]().
*   **Error Preservation:** Retains results containing failure indicators so agent reasoning loops can react appropriately [headroom/integrations/strands/hooks.py:130-130]().

Sources: [headroom/integrations/strands/model.py:1-50](), [docs/content/docs/installation.mdx:114-114]()

---

## LiteLLM Callback Hook

The `HeadroomCallback` class [headroom/integrations/litellm_callback.py:38-38]() inherits from LiteLLM's `CustomLogger` [headroom/integrations/litellm_callback.py:33-45]() to provide one-line integration: `litellm.callbacks = [HeadroomCallback()]` [headroom/integrations/litellm_callback.py:7-7]().

*   **Local vs. Cloud Modes:** Supports in-process compression via `headroom.compress()` (default) or managed cloud compression when an `api_key` is provided [headroom/integrations/litellm_callback.py:49-53]().
*   **Pre-Call Interception:** Implements `async_pre_call_hook` to inspect and compress messages across OpenAI, Anthropic, and proxy routes prior to dispatch [headroom/integrations/litellm_callback.py:100-126]().
*   **Attribute Safety:** Inherits from `CustomLogger` to ensure future LiteLLM hook additions default to no-ops without raising `AttributeError` [headroom/integrations/litellm_callback.py:45-48]().

Sources: [headroom/integrations/litellm_callback.py:1-177](), [tests/test_integrations/test_litellm_callback.py:1-90]()

---

## ASGI Middleware

The `CompressionMiddleware` class [headroom/integrations/asgi.py:54-54]() is a drop-in ASGI middleware for FastAPI, Starlette, or LiteLLM proxy servers [headroom/integrations/asgi.py:1-15]().

*   **Request Interception:** Inspects incoming `POST` requests targeted at LLM endpoint paths (`/v1/messages`, `/v1/chat/completions`, `/v1/responses`, `/chat/completions`) [headroom/integrations/asgi.py:46-51]().
*   **Payload Transformation:** Buffers the request body [headroom/integrations/asgi.py:103-121](), parses messages [headroom/integrations/asgi.py:128-131](), executes local or cloud compression [headroom/integrations/asgi.py:133-136](), and rewrites the request body payload [headroom/integrations/asgi.py:138-140]().
*   **Metrics Headers:** Injects telemetry headers (`x-headroom-compressed`, `x-headroom-tokens-before`, `x-headroom-tokens-after`, `x-headroom-tokens-saved`) into HTTP response headers [headroom/integrations/asgi.py:169-178]().

**Diagram: Traffic Routing to Middleware Code Entities**

```mermaid
graph TD
    subgraph "TrafficRoutingSpace"
        H["LiteLLMProxyRequest"] --> I["HeadroomCallback"]
        J["ASGIAppRequest"] --> K["CompressionMiddleware"]
    end

    subgraph "CodeEntitySpace"
        I --> L["headroom.integrations.litellm_callback.HeadroomCallback"]
        K --> M["headroom.integrations.asgi.CompressionMiddleware"]
        L --> N["headroom.integrations._compress_backend.CompressBackend"]
        M --> N
    end
```

Sources: [headroom/integrations/asgi.py:1-179]()

---

## MCP (Model Context Protocol) Integration and Server Tools

Headroom provides an MCP server and command-line management interface to support agent environments like Claude Code and Cursor.

### CLI and Server Commands
The `headroom mcp` CLI group [headroom/cli/mcp.py:18-19]() manages MCP server configurations across detected coding agents (`headroom mcp install`, `uninstall`, `reconcile`) [headroom/cli/mcp.py:58-195](). 

### CCR and Tool Execution
The MCP server exposes tools such as `headroom_retrieve` and `headroom_compress` [headroom/cli/mcp.py:47-50](), enabling Compress-Cache-Retrieve (CCR) workflows for subscription users without direct API key access [headroom/cli/mcp.py:20-25](). When agents receive compressed summaries with hash markers, they invoke `headroom_retrieve` to fetch original content from the proxy storage backend [headroom/cli/mcp.py:40-45]().

Sources: [headroom/cli/mcp.py:1-195](), [tests/test_cli/test_mcp.py:1-190]()

---

# Page: OpenClaw Plugin

# OpenClaw Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/opencode-plugin.yml](.github/workflows/opencode-plugin.yml)
- [headroom/providers/opencode/_dist/index.js](headroom/providers/opencode/_dist/index.js)
- [headroom/providers/opencode/hook-shim/handler.js](headroom/providers/opencode/hook-shim/handler.js)
- [plugins/headroom-agent-hooks/README.md](plugins/headroom-agent-hooks/README.md)
- [plugins/headroom-agent-hooks/bin/headroom-hook.sh](plugins/headroom-agent-hooks/bin/headroom-hook.sh)
- [plugins/headroom-agent-hooks/hooks/hooks.json](plugins/headroom-agent-hooks/hooks/hooks.json)
- [plugins/openclaw/README.md](plugins/openclaw/README.md)
- [plugins/openclaw/openclaw.plugin.json](plugins/openclaw/openclaw.plugin.json)
- [plugins/openclaw/src/convert.ts](plugins/openclaw/src/convert.ts)
- [plugins/openclaw/src/engine.ts](plugins/openclaw/src/engine.ts)
- [plugins/openclaw/src/gateway-config.ts](plugins/openclaw/src/gateway-config.ts)
- [plugins/openclaw/src/index.ts](plugins/openclaw/src/index.ts)
- [plugins/openclaw/src/openclaw-compaction.ts](plugins/openclaw/src/openclaw-compaction.ts)
- [plugins/openclaw/src/plugin/index.ts](plugins/openclaw/src/plugin/index.ts)
- [plugins/openclaw/src/proxy-manager.ts](plugins/openclaw/src/proxy-manager.ts)
- [plugins/openclaw/test/assemble-cache-stability.test.ts](plugins/openclaw/test/assemble-cache-stability.test.ts)
- [plugins/openclaw/test/convert.test.ts](plugins/openclaw/test/convert.test.ts)
- [plugins/openclaw/test/engine-normalization.test.ts](plugins/openclaw/test/engine-normalization.test.ts)
- [plugins/openclaw/test/engine.test.ts](plugins/openclaw/test/engine.test.ts)
- [plugins/openclaw/test/gateway-config.test.ts](plugins/openclaw/test/gateway-config.test.ts)
- [plugins/openclaw/test/plugin-runtime-routing.test.ts](plugins/openclaw/test/plugin-runtime-routing.test.ts)
- [plugins/openclaw/test/proxy-manager.test.ts](plugins/openclaw/test/proxy-manager.test.ts)
- [plugins/opencode/README.md](plugins/opencode/README.md)
- [plugins/opencode/src/hook-shim.ts](plugins/opencode/src/hook-shim.ts)
- [plugins/opencode/src/index.ts](plugins/opencode/src/index.ts)
- [plugins/opencode/src/plugin.test.ts](plugins/opencode/src/plugin.test.ts)
- [plugins/opencode/src/plugin.ts](plugins/opencode/src/plugin.ts)
- [plugins/opencode/src/transport.test.ts](plugins/opencode/src/transport.test.ts)
- [plugins/opencode/src/transport.ts](plugins/opencode/src/transport.ts)
- [plugins/opencode/tsup.standalone.config.ts](plugins/opencode/tsup.standalone.config.ts)
- [scripts/tests/test_version_sync.py](scripts/tests/test_version_sync.py)
- [scripts/verify-versions.py](scripts/verify-versions.py)
- [scripts/version-sync.py](scripts/version-sync.py)
- [tests/fixtures/headroom-issue-3039.json](tests/fixtures/headroom-issue-3039.json)
- [tests/test_custom_base_passthrough_telemetry.py](tests/test_custom_base_passthrough_telemetry.py)
- [tests/test_plugin_hook_launcher.py](tests/test_plugin_hook_launcher.py)
- [tests/test_plugin_manifests.py](tests/test_plugin_manifests.py)
- [tests/test_providers_opencode_plugin_path.py](tests/test_providers_opencode_plugin_path.py)
- [tests/test_proxy/test_openai_transport_path_prefix.py](tests/test_proxy/test_openai_transport_path_prefix.py)

</details>



The **OpenClaw Plugin** (`@headroom-ai/openclaw`) is a TypeScript-based extension for the [OpenClaw](https://github.com/openclaw/openclaw) agent framework [plugins/openclaw/README.md:1-3](). It implements OpenClaw's context engine slot (`ContextEngine`) to compress tool outputs, logs, code, and structured data with zero LLM calls, while managing the lifecycle of a local or remote Headroom proxy [plugins/openclaw/README.md:1-4](), [plugins/openclaw/openclaw.plugin.json:1-3]().

Sources: [plugins/openclaw/README.md:1-4](), [plugins/openclaw/openclaw.plugin.json:1-3]()

---

## ProxyManager Lifecycle

The `ProxyManager` class manages connectivity to a Headroom proxy, supporting both automatic local process spawning and remote connect-only validation [plugins/openclaw/src/proxy-manager.ts:1-8]().

### Launch Detection and Selection
When an explicit `proxyUrl` is omitted or points to a local address, `ProxyManager.start()` evaluates a candidate list (`http://127.0.0.1:<port>` and `http://localhost:<port>`) using `probeHeadroomProxy()` [plugins/openclaw/src/proxy-manager.ts:73-95](). If no proxy is running and `autoStart: true` is configured, it sequentially builds launch specifications across potential binary locations [plugins/openclaw/src/proxy-manager.ts:114-126]():
1. **PATH**: Standard `headroom` executable on system `PATH`.
2. **Local NPM**: `node_modules/.bin/headroom` relative to the package checkout [plugins/openclaw/README.md:147-151]().
3. **Global NPM**: Globally registered npm bin path.
4. **Python**: Fallback execution via `python -m headroom.cli proxy` [plugins/openclaw/README.md:147-151]().

### Security and Remote Isolation
- **Local Proxies**: URLs matching `127.0.0.1` or `localhost` permit detached subprocess spawning via `node:child_process.spawn()` with `unref()` [plugins/openclaw/src/proxy-manager.ts:5-10](), [plugins/openclaw/src/proxy-manager.ts:194-199]().
- **Remote Proxies**: External URLs (e.g., `https://headroom.example.com`) are strictly **connect-only**. The manager probes the endpoint once and throws an error if unreachable, preventing any subprocess creation for remote endpoints [plugins/openclaw/src/proxy-manager.ts:106-111]().

Title: "ProxyManager Startup Sequence"
```mermaid
sequenceDiagram
    participant OC as "HeadroomContextEngine"
    participant PM as "ProxyManager"
    participant FS as "NodeFileSystem"
    participant HP as "HeadroomProxyProcess"

    OC->>PM: "start()"
    PM->>PM: "probeHeadroomProxy(url)"
    alt Proxy Running
        PM-->>OC: "return url"
    else Proxy Missing & Local
        PM->>FS: "buildLaunchSpecs(host, port)"
        FS-->>PM: "LaunchSpec[] (PATH, npm, python)"
        PM->>HP: "spawn(spec.command, spec.args)"
        PM->>PM: "waitForHeadroomProxy(startupUrl)"
        PM-->>OC: "return startupUrl"
    else Proxy Missing & Remote
        PM-->>OC: "throw Error('Remote proxy unreachable')"
    end
```
Sources: [plugins/openclaw/src/proxy-manager.ts:60-152](), [plugins/openclaw/src/proxy-manager.ts:180-199]()

---

## Engine Normalization and Context Compression

The `HeadroomContextEngine` implements OpenClaw's context engine interface, intercepting conversation turns during model assembly and offloading context compression to the proxy [plugins/openclaw/src/engine.ts:1-10](), [plugins/openclaw/src/engine.ts:46-56]().

### Convert Utilities
Because OpenClaw uses an internal `AgentMessage` structure (`role: "user" | "assistant" | "toolResult"`) while the Headroom proxy expects standard OpenAI/Anthropic schemas, the plugin utilizes conversion functions in `src/convert.ts` [plugins/openclaw/src/convert.ts:1-15](). 
- `agentToOpenAI()` transforms incoming `AgentMessage[]` into standard `OpenAIMessage[]`, preserving non-standard metadata inside `_headroomMeta` [plugins/openclaw/src/convert.ts:29-53]().
- `openAIToAgent()` reconstitutes compressed OpenAI messages back into OpenClaw's expected `AgentMessage` blocks, retaining tool-call linkages and block-level type safety [plugins/openclaw/src/convert.ts:155-210]().

### Data Flow and Execution
1. **Assembly**: OpenClaw invokes `HeadroomContextEngine.assemble()` with conversation messages and an optional `tokenBudget` [plugins/openclaw/src/engine.ts:130-137]().
2. **Normalization**: Messages are translated via `agentToOpenAIIndexed()` [plugins/openclaw/src/engine.ts:162]().
3. **Compression**: The engine dispatches an HTTP request via the SDK's `compress()` function to the proxy URL [plugins/openclaw/src/engine.ts:165-171]().
4. **Restoration**: Returned messages are mapped back via `openAIToAgent()`, ensuring that uncompressed historical turns remain untouched to protect downstream provider KV cache hit rates [plugins/openclaw/src/engine.ts:124-129]().

Title: "Context Transformation Architecture"
```mermaid
graph TD
    subgraph "OpenClaw Plugin Space"
        HCE["HeadroomContextEngine.assemble()"]
        ConvA["agentToOpenAI()"]
        ConvB["openAIToAgent()"]
        MsgIn["AgentMessage[]"]
        MsgOut["AgentMessage[]"]
    end

    subgraph "Headroom SDK & Proxy"
        SDKComp["headroom-ai::compress()"]
        ProxyEP["POST /compress (Rust Core)"]
    end

    MsgIn --> HCE
    HCE --> ConvA
    ConvA --> SDKComp
    SDKComp --> ProxyEP
    ProxyEP --> SDKComp
    SDKComp --> ConvB
    ConvB --> MsgOut
```
Sources: [plugins/openclaw/src/engine.ts:46-184](), [plugins/openclaw/src/convert.ts:29-150]()

---

## Gateway Configuration

The plugin supports dynamic in-memory rewriting of OpenClaw's provider configurations so that upstream LLM requests route through the Headroom proxy [plugins/openclaw/README.md:85-89]().

### Provider Base URL Rewriting
Configured via `gatewayProviderIds` (or friendly aliases like `codex`, `claude`, `copilot`, `gemini`), `gateway-config.ts` modifies OpenClaw's runtime configuration object in place without persisting modifications back to disk [plugins/openclaw/README.md:91-127](), [plugins/openclaw/src/gateway-config.ts:1-20](). 

| Provider Family Alias | Target Provider ID | Preserved Path Segment |
| :--- | :--- | :--- |
| `codex` | `openai-codex` | `/backend-api` [plugins/openclaw/README.md:111-117]() |
| `claude` | `anthropic` | `/v1` [plugins/openclaw/README.md:111-117]() |
| `copilot` | `github-copilot` | `/anthropic` or `/v1` [plugins/openclaw/README.md:111-122]() |
| `gemini` | `google` | `/v1beta` [plugins/openclaw/README.md:111-117]() |

Sources: [plugins/openclaw/README.md:85-128](), [plugins/openclaw/src/gateway-config.ts:1-35]()

---

## Marketplace and Hook Integration

The OpenClaw plugin registers its components with the OpenClaw plugin loader and participates in the broader agent ecosystem [plugins/openclaw/src/plugin/index.ts:1-33]().

### Plugin Registration (`registerHeadroomPlugin`)
- **Context Engine Slot**: Registers `HeadroomContextEngine` under the identifier `"headroom"` [plugins/openclaw/src/plugin/index.ts:125-126]().
- **CCR Tooling**: Registers the `headroom_retrieve` tool via `createHeadroomRetrieveTool()` once the proxy URL is verified, enabling agents to fetch uncompressed payloads on demand [plugins/openclaw/src/plugin/index.ts:128-133](), [plugins/openclaw/openclaw.plugin.json:128-132]().
- **Gateway Lifecycle**: Listens to `gateway_start` events to apply in-memory provider routing rules [plugins/openclaw/src/plugin/index.ts:135-139]().

Title: "Plugin Registration Map"
```mermaid
graph LR
    subgraph "OpenClaw Plugin"
        Reg["registerHeadroomPlugin()"]
        Engine["HeadroomContextEngine"]
        Tool["createHeadroomRetrieveTool()"]
    end

    subgraph "OpenClaw Runtime API"
        Loader["OpenClaw Plugin Loader"]
        Slot["api.registerContextEngine()"]
        ToolReg["api.registerTool()"]
    end

    Loader --> Reg
    Reg --> Engine
    Reg --> Tool
    Engine --> Slot
    Tool --> ToolReg
```
Sources: [plugins/openclaw/src/plugin/index.ts:35-142](), [plugins/openclaw/openclaw.plugin.json:128-133]()

---

## OpenCode and Transport Layer

In addition to OpenClaw, the Headroom ecosystem provides an **OpenCode** plugin and transport layer (`plugins/opencode`) to handle communication between proxy infrastructure and editor extensions [plugins/opencode/src/transport.ts:1-17]().

### Transport Interception
The OpenCode transport layer injects proxy routing headers (`x-headroom-base-url`, `x-headroom-original-path`, `x-headroom-project`) across Node.js networking primitives (`fetch`, `http`, `https`, `http2`) and process spawn routines (`child_process.spawn`, `child_process.exec`) [plugins/opencode/src/transport.ts:10-14](), [plugins/opencode/src/transport.ts:157-190](). This redirects outbound LLM calls through the local proxy while transparently preserving non-LLM traffic [plugins/opencode/src/transport.test.ts:110-152]().

Sources: [plugins/opencode/src/transport.ts:1-55](), [plugins/opencode/src/transport.test.ts:110-171]()

---

# Page: Infrastructure and CI/CD

# Infrastructure and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/audit.toml](.cargo/audit.toml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/eval.yml](.github/workflows/eval.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [.release-please-config.json](.release-please-config.json)
- [crates/headroom-proxy/tests/e2e_real.rs](crates/headroom-proxy/tests/e2e_real.rs)
- [docs/content/docs/releases.mdx](docs/content/docs/releases.mdx)
- [tests/test_google_multimodal_e2e.py](tests/test_google_multimodal_e2e.py)
- [tests/test_mcp_dependency_contract.py](tests/test_mcp_dependency_contract.py)
- [tests/test_release_workflows.py](tests/test_release_workflows.py)

</details>



This section provides an overview of the build, test, and release infrastructure that powers Headroom. The system is designed to handle a multi-language monorepo containing Rust cores, Python bindings, and TypeScript SDKs, ensuring cross-platform compatibility and high-performance delivery through automated pipelines [.github/workflows/ci.yml:1-12](), [docs/content/docs/releases.mdx:6-10]().

## CI/CD Architecture Overview

Headroom's infrastructure is built primarily on GitHub Actions, utilizing a matrix of specialized workflows to handle linting, cross-platform compilation, and multi-registry publishing [.github/workflows/ci.yml:1-12](), [.github/workflows/release.yml:28-36]().

### Core Workflow Relationships

The following diagram illustrates how the primary workflows interact to move code from a Pull Request to a multi-platform release.

**CI/CD Pipeline Flow**
```mermaid
graph TD
    subgraph "Verification Phase"
        PR["Pull Request"] --> CI["ci.yml"]
        PR --> RUST_CI["rust.yml"]
        PR --> EVAL["eval.yml"]
        PR --> PR_HEALTH["pr-health.yml"]
    end

    subgraph "Build & Test Phase"
        CI --> LINT["lint (ruff/mypy)"]
        CI --> BW["build-wheel (maturin)"]
        BW --> TEST["test (pytest-split shards)"]
        RUST_CI --> RTEST["cargo test"]
        EVAL --> SMOKE["smoke-test (CCR round-trip)"]
    end

    subgraph "Release Phase"
        MERGE["Merge to main"] --> RP["release-please (bot)"]
        RP --> REL["release.yml"]
        REL --> BWH["build-wheels (matrix)"]
        BWH --> SIG["smoke-import-wheels (gate)"]
        SIG --> PUB["Publishing Jobs"]
    end

    LINT & TEST & RTEST & SMOKE --> MERGE
    PUB --> PYPI["PyPI (headroom-ai)"]
    PUB --> NPM["npm (headroom-ai/openclaw)"]
    PUB --> DOCKER["GHCR (headroom Docker)"]
```
Sources: [.github/workflows/ci.yml:1-12](), [.github/workflows/release.yml:28-36](), [docs/content/docs/releases.mdx:67-74]()

---

## CI Workflows and Testing

The CI suite is optimized for speed and parallel execution. It utilizes `pytest-split` to shard tests across multiple runners and caches heavy dependencies like HuggingFace embedding models and Rust build artifacts to minimize turnaround time [.github/workflows/ci.yml:1-10]().

Key components include:
*   **Intelligent Path Filtering**: Skips heavy Rust builds or E2E tests for documentation-only changes using `dorny/paths-filter` [.github/workflows/ci.yml:52-102](). The `rust.yml` workflow also uses path filtering to determine if Rust-specific jobs should run, ensuring that non-Rust changes do not trigger unnecessary builds [.github/workflows/rust.yml:49-57]().
*   **PR Health & Governance**: Validates PR template compliance and handles commit linting. The `commitlint` job ensures all PRs follow the conventional commit specification required for automated versioning [docs/content/docs/releases.mdx:60-61]().
*   **E2E Test Harness**: Includes specialized Docker-based E2E tests for the `headroom init` flow and native wrapper tests. The `simulator-e2e` job in `rust.yml` runs end-to-end tests for the simulator-backed proxy across Ubuntu, macOS, and Windows [.github/workflows/rust.yml:148-157]().
*   **SBOM/Security Scanning**: The `publish.yml` workflow includes a step to generate a Software Bill of Materials (SBOM) using `cyclonedx-bom` [.github/workflows/publish.yml:45-49](), which is then uploaded to the release [.github/workflows/publish.yml:51-53]().

For details, see [CI Workflows and Testing](#7.1).

Sources: [.github/workflows/ci.yml:3-15](), [.github/workflows/rust.yml:49-57](), [.github/workflows/rust.yml:148-157](), [docs/content/docs/releases.mdx:60-61](), [.github/workflows/publish.yml:45-49](), [.github/workflows/publish.yml:51-53]()

---

## Release Pipeline and Versioning

Headroom uses `release-please` to manage semantic versioning based on Conventional Commits. A single source of truth version is synchronized across all sub-packages during the release process using specialized scripts [docs/content/docs/releases.mdx:6-10](), [docs/content/docs/releases.mdx:30-48]().

### Version Synchronization and Multi-Platform Wheels

The release pipeline ensures that the Rust extension is compiled for multiple architectures and that the resulting Python wheels are verified before they are published [docs/content/docs/releases.mdx:96-104]().

**Release Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        PYP["pyproject.toml"]
        TSK["sdk/typescript/package.json"]
        OCL["plugins/openclaw/package.json"]
        OPC["plugins/opencode/package.json"]
        VER_PY["headroom/_version.py"]
    end

    subgraph "Automation Scripts"
        VSYNC["scripts/version-sync.py"]
        VVER["scripts/verify-versions.py"]
        REL_VER["headroom/release_version.py"]
    end

    REL_VER -- "computes version" --> VSYNC
    PYP -- "source of truth" --> VSYNC
    VSYNC -- "updates" --> TSK
    VSYNC -- "updates" --> OCL
    VSYNC -- "updates" --> OPC
    VSYNC -- "updates" --> VER_PY
    VVER -- "validates" --> PYP & TSK & OCL & OPC & VER_PY
```
Sources: [.github/workflows/release.yml:145-152](), [docs/content/docs/releases.mdx:37-46](), [.release-please-config.json:16-30]()

The `release.yml` workflow manages:
*   **Version Detection**: `headroom/release_version.py` computes the next version by analyzing git tags and conventional commits [.github/workflows/release.yml:117-123](). The `detect-version` job resolves the version from the release tag or manual input [.github/workflows/release.yml:79-123]().
*   **Maturin Build Matrix**: The `build-wheels` job builds Python wheels for various platforms, including Linux x86_64, Linux arm64, Apple Silicon macOS, Intel macOS, and Windows x86_64 [docs/content/docs/releases.mdx:96-97]().
*   **Glibc Compatibility Shim**: Linux wheels are audited for `glibc` symbol compatibility to ensure broad system compatibility [docs/content/docs/releases.mdx:97]().
*   **Smoke Import Gates**: The `smoke-import-wheels` job installs the built wheels into representative environments and attempts to import `headroom._core` to catch ABI or `glibc` mismatches before publishing [docs/content/docs/releases.mdx:102-104]().
*   **Multi-Registry Dispatch**: Concurrent publishing to PyPI, npmjs.org, and GitHub Packages [docs/content/docs/releases.mdx:106-118]().

For details, see [Release Pipeline and Versioning](#7.2).

Sources: [.github/workflows/release.yml:145-152](), [docs/content/docs/releases.mdx:37-46](), [docs/content/docs/releases.mdx:96-97](), [docs/content/docs/releases.mdx:102-104](), [docs/content/docs/releases.mdx:106-118](), [.github/workflows/release.yml:79-123]()

---

## Docker and Deployment

Docker images are built using `docker-bake.hcl` to support multi-arch manifests (`linux/amd64` and `linux/arm64`) natively [.github/workflows/docker.yml:41-50]().

*   **Native Runners**: The `docker.yml` workflow uses native `ubuntu-24.04-arm` runners to avoid the overhead of QEMU emulation, significantly reducing build times [.github/workflows/docker.yml:41-50]().
*   **Image Variants**: Headroom publishes several image variants, including `runtime`, `nonroot`, `code`, and `slim` versions [.github/workflows/docker.yml:61-69]().
*   **Registry Hygiene**: Image names are normalized to lowercase to ensure compatibility with GitHub Container Registry (GHCR) [.github/workflows/docker.yml:77-81](). The `test_public_docker_instructions_use_the_current_organization_package` test ensures that public documentation refers to the correct GHCR package [tests/test_release_workflows.py:159-176]().
*   **Latest Tag Promotion**: The `:latest` tag is carefully managed to ensure only the root image variant promotes to it, preventing unintended variants from becoming the default [.github/workflows/docker.yml:61-69]().

For details, see [Release Pipeline and Versioning](#7.2).

Sources: [.github/workflows/docker.yml:41-50](), [.github/workflows/docker.yml:61-69](), [.github/workflows/docker.yml:77-81](), [tests/test_release_workflows.py:159-176]()

---

## Benchmarks and Evaluation Framework

The `eval.yml` workflow runs a suite of compression quality and performance benchmarks [.github/workflows/eval.yml:1-12]().

*   **CCR Round-trip**: A zero-cost integrity check using `CompressionOnlyRunner` to ensure lossless reconstruction of compressed data [.github/workflows/eval.yml:52-61]().
*   **Tool Schema Compaction**: Evaluates the `SmartCrusher`'s ability to reduce token counts in tool definitions while maintaining structural integrity [.github/workflows/eval.yml:63-71]().
*   **Tier 1 Suite**: A weekly job that runs live evals against models like `gpt-4o-mini` to track real-world compression performance [.github/workflows/eval.yml:90-136](). This job is skipped if `OPENAI_API_KEY` is not configured [.github/workflows/eval.yml:123-131]().
*   **Information Retention**: Measures the recall of specific facts (e.g., ground-truth answers in HotpotQA) after context compression [.github/workflows/eval.yml:142-152]().

For details, see [Benchmarks and Evaluation Framework](#7.3).

Sources: [.github/workflows/eval.yml:52-61](), [.github/workflows/eval.yml:63-71](), [.github/workflows/eval.yml:90-136](), [.github/workflows/eval.yml:123-131](), [.github/workflows/eval.yml:142-152]()

---

# Page: CI Workflows and Testing

# CI Workflows and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/headroom-e2e-setup/action.yml](.github/actions/headroom-e2e-setup/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/scripts/pr-health-labels.py](.github/scripts/pr-health-labels.py)
- [.github/workflows/devcontainers.yml](.github/workflows/devcontainers.yml)
- [.github/workflows/init-e2e.yml](.github/workflows/init-e2e.yml)
- [.github/workflows/init-native-e2e.yml](.github/workflows/init-native-e2e.yml)
- [.github/workflows/pr-health.yml](.github/workflows/pr-health.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/wrap-e2e.yml](.github/workflows/wrap-e2e.yml)
- [SECURITY.md](SECURITY.md)
- [docs/claude-code-bedrock-headroom.md](docs/claude-code-bedrock-headroom.md)
- [docs/content/docs/claude-code-vertex.mdx](docs/content/docs/claude-code-vertex.mdx)
- [docs/content/docs/codex-recovery.mdx](docs/content/docs/codex-recovery.mdx)
- [docs/content/docs/litellm.mdx](docs/content/docs/litellm.mdx)
- [docs/content/docs/metrics.mdx](docs/content/docs/metrics.mdx)
- [docs/metrics-technical-guide.md](docs/metrics-technical-guide.md)
- [examples/grafana/headroom-dashboard.json](examples/grafana/headroom-dashboard.json)
- [headroom/cli/port_discovery.py](headroom/cli/port_discovery.py)
- [headroom/cli/recover.py](headroom/cli/recover.py)
- [headroom/graph/__init__.py](headroom/graph/__init__.py)
- [headroom/graph/installer.py](headroom/graph/installer.py)
- [headroom/graph/watcher.py](headroom/graph/watcher.py)
- [headroom/offline.py](headroom/offline.py)
- [headroom/providers/codex/recovery.py](headroom/providers/codex/recovery.py)
- [headroom/proxy/audit.py](headroom/proxy/audit.py)
- [headroom/proxy/hard_watchdog.py](headroom/proxy/hard_watchdog.py)
- [scripts/ci/verify_hf_model_cache.py](scripts/ci/verify_hf_model_cache.py)
- [scripts/pr-governance.py](scripts/pr-governance.py)
- [scripts/tests/test_ci_workflow.py](scripts/tests/test_ci_workflow.py)
- [scripts/tests/test_pr_governance.py](scripts/tests/test_pr_governance.py)
- [scripts/tests/test_pr_health_labels.py](scripts/tests/test_pr_health_labels.py)
- [scripts/tests/test_pr_health_workflow.py](scripts/tests/test_pr_health_workflow.py)
- [tests/_mcp_stub.py](tests/_mcp_stub.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/anthropic/claude_code_auto_mode_nested_extensions.sse](tests/fixtures/anthropic/claude_code_auto_mode_nested_extensions.sse)
- [tests/fixtures/anthropic/claude_code_auto_mode_request.json](tests/fixtures/anthropic/claude_code_auto_mode_request.json)
- [tests/fixtures/anthropic/claude_code_auto_mode_response.json](tests/fixtures/anthropic/claude_code_auto_mode_response.json)
- [tests/fixtures/anthropic/claude_code_auto_mode_stream.sse](tests/fixtures/anthropic/claude_code_auto_mode_stream.sse)
- [tests/test_binaries_refusal_reaches_callers.py](tests/test_binaries_refusal_reaches_callers.py)
- [tests/test_cli/test_proxy_port_preflight.py](tests/test_cli/test_proxy_port_preflight.py)
- [tests/test_cli/test_recover_codex.py](tests/test_cli/test_recover_codex.py)
- [tests/test_graph.py](tests/test_graph.py)
- [tests/test_graph_installer.py](tests/test_graph_installer.py)
- [tests/test_hard_watchdog.py](tests/test_hard_watchdog.py)
- [tests/test_mcp_stub.py](tests/test_mcp_stub.py)
- [tests/test_proxy_hardening.py](tests/test_proxy_hardening.py)
- [wiki/filesystem-contract.md](wiki/filesystem-contract.md)
- [wiki/getting-started.md](wiki/getting-started.md)
- [wiki/index.md](wiki/index.md)
- [wiki/macos-deployment.md](wiki/macos-deployment.md)
- [wiki/mcp.md](wiki/mcp.md)
- [wiki/quickstart.md](wiki/quickstart.md)

</details>



## Purpose and Scope

This page documents the GitHub Actions continuous integration (CI) pipeline, pull request health governance, end-to-end (E2E) testing harnesses, parity validation frameworks, evaluation suites, and local verification tooling used across Headroom's hybrid Python and Rust codebase.

Sources: `[.github/workflows/ci.yml:1-204](), [.github/workflows/pr-health.yml:1-228](), [tests/conftest.py:1-158]()`

## GitHub Actions CI Pipeline

The primary CI pipeline is defined in `.github/workflows/ci.yml` and is designed for high parallelism and intelligent caching to manage the overhead of compiling Rust extensions and downloading large ML models.

### Intelligent Pipeline Orchestration
The pipeline uses `dorny/paths-filter` to skip heavy computation for documentation-only changes `[.github/workflows/ci.yml:41-102]`. It follows a specific dependency graph:
1. **Build Wheel**: Compiles the Rust extension (`headroom-py`) once using the `ci` profile for speed `[.github/workflows/ci.yml:130-153]()`. A separate job builds the Windows wheel to handle `win_amd64` artifacts `[.github/workflows/ci.yml:154-178]`.
2. **Prefetch Model**: Downloads the `all-MiniLM-L6-v2` embedding model once and warms a shared cache `[.github/workflows/ci.yml:179-204]`.
3. **Sharded Testing**: Runs `pytest` across parallel shards using `pytest-split`. Each shard restores the prebuilt wheel and the warmed model cache to run in an offline environment (`HF_HUB_OFFLINE=1`) `[.github/workflows/ci.yml:8-11]()`.

### Rust-Specific Validation
A dedicated `rust.yml` workflow handles workspace-wide validation for the `crates/` directory `[.github/workflows/rust.yml:1-12]()`.
* **Linting**: Executes `cargo fmt --check` and `cargo clippy --workspace -- -D warnings` `[.github/workflows/rust.yml:141-144]()`.
* **Simulator E2E**: Runs `cargo test -p headroom-proxy --test e2e_simulators` across Ubuntu, macOS, and Windows to verify the proxy core against simulated backends `[.github/workflows/rust.yml:148-168]()`.
* **Dynamic Linking**: Specifically handles `onnxruntime` for `headroom-core` by ensuring `ORT_DYLIB_PATH` is correctly set and verifying version compatibility (>= 1.24) to prevent deadlocks in the `ort` crate `[.github/workflows/rust.yml:90-140]()`.

### Pipeline Data Flow
The following diagram illustrates how artifacts and caches flow through the main CI pipeline, bridging natural language concepts to system code entities.

**CI Artifact and Cache Flow**
```mermaid
graph TD
    subgraph "SetupPhase"
        CHANGES["dorny/paths-filter"]
        LINT["ruff/mypy"]
    end

    subgraph "BuildPhase"
        WHEEL_JOB["build-wheel (maturin)"]
        MODEL_JOB["prefetch-model (huggingface_hub)"]
    end

    subgraph "ExecutionPhase"
        SHARD_1["pytest shard 1"]
        SHARD_2["pytest shard 2"]
        SHARD_3["pytest shard 3"]
        SHARD_4["pytest shard 4"]
    end

    CHANGES --> WHEEL_JOB
    CHANGES --> MODEL_JOB
    WHEEL_JOB -- "upload: headroom-wheel" --> SHARD_1 & SHARD_2 & SHARD_3 & SHARD_4
    MODEL_JOB -- "cache: all-MiniLM-L6-v2" --> SHARD_1 & SHARD_2 & SHARD_3 & SHARD_4
    LINT -.-> SHARD_1
```
Sources: `[.github/workflows/ci.yml:41-204](), [.github/workflows/rust.yml:1-168]()`

## PR Health and Governance

Headroom enforces strict PR standards through automated governance checks defined in `.github/workflows/pr-health.yml`.

* **Template Validation**: `scripts/pr-governance.py` validates that the PR body adheres to the template, specifically checking for required sections `[.github/workflows/pr-health.yml:40-43]`. The validation logic is implemented in functions like `validate_pull_request` `[scripts/pr-governance.py:171-380]()`.
* **Automated Labeling**: A Python script (`.github/scripts/pr-health-labels.py`) automatically applies labels such as `status: needs rebase`, `status: ci failing`, or `status: ready for review` based on the PR's merge state and check results `[.github/workflows/pr-health.yml:162-186]()`. The `pr-health.yml` workflow also ensures necessary labels exist in the repository `[.github/workflows/pr-health.yml:57-74]()`.
* **Status Syncing**: The `Sync governance comment and labels` step uses `actions/github-script` to post a bot comment detailing missing template fields and update PR labels dynamically `[.github/workflows/pr-health.yml:75-141]()`.
* **Stale Triage**: The `stale.yml` workflow automatically marks issues and pull requests as stale and closes them after inactivity `[.github/workflows/stale.yml:1-59]()`.

Sources: `[.github/workflows/pr-health.yml:1-228](), [scripts/pr-governance.py:1-380](), [scripts/tests/test_pr_governance.py:1-133](), [.github/workflows/stale.yml:1-59]()`

## End-to-End (E2E) Test Harness

The E2E suite verifies CLI and proxy behavior across operating systems and containerized environments.

### Native Install and Wrap Flows
* **Init Native E2E**: Cross-platform (`ubuntu-latest`, `macos-latest`) smoke tests for `headroom init -g <target>` flows defined in `.github/workflows/init-native-e2e.yml:1-144](). Shims agent binaries onto `PATH` and asserts correct settings files and hooks are generated `[.github/workflows/init-native-e2e.yml:1-143]()`.
* **Docker E2E**: Containerized E2E test workflows (`.github/workflows/init-e2e.yml`, `.github/workflows/wrap-e2e.yml`) build isolated runner images to validate deeper functional wrapping and initialization behavior `[.github/workflows/init-e2e.yml:1-49](), [.github/workflows/wrap-e2e.yml:1-48]()`.

### DevContainer Validation
Headroom provides DevContainer configurations validated via `.github/workflows/devcontainers.yml` [.github/workflows/devcontainers.yml:1-122]():
* **Freeing Runner Disk**: Reclaiming ~14 GB of runner space (`jlumbroso/free-disk-space`) to accommodate large ML wheel sets and sidecar images `[.github/workflows/devcontainers.yml:48-58]()`.
* **Smoke Testing**: Running container exec checks verifying `uv`, `node`, `gh`, and sidecar connectivity (`Qdrant` on 6333, `Neo4j` on 7687) `[.github/workflows/devcontainers.yml:70-80]()`.
* **Worktree Validation**: The `validate-worktree` job ensures git worktree mounting works correctly with devcontainers `[.github/workflows/devcontainers.yml:82-122]()`.

Sources: `[.github/workflows/init-native-e2e.yml:1-143](), [.github/workflows/init-e2e.yml:1-49](), [.github/workflows/wrap-e2e.yml:1-48](), [.github/workflows/devcontainers.yml:1-122]()`

## Parity Fixture Framework

The `headroom-parity` crate provides a harness to ensure the Rust port of the compression logic remains bit-faithful to the legacy Python implementation `[crates/headroom-parity/src/lib.rs:1-110]()`.

### Implementation and Fixtures
The framework uses JSON fixtures recorded from the Python implementation. Each `Fixture` includes the transform name, input, config, and expected output `[crates/headroom-parity/src/lib.rs:15-26]()`.
* **Comparators**: Traits like `TransformComparator` are implemented for `log_compressor`, `diff_compressor`, `smart_crusher`, and others `[crates/headroom-parity/src/lib.rs:4-46]()`.
* **Normalization**: To handle floating-point precision differences between Python and Rust, the harness round-trips Rust output through `serde_json` serialization before comparison `[crates/headroom-parity/src/lib.rs:48-81]()`.
* **Makefile Integration**: The `make test-parity` command runs the `headroom-parity` crate against the fixtures `[Makefile:43-45]()`.

### Code Entity Association
The following diagram maps the parity testing concepts to specific code entities across Python and Rust spaces.

**Parity Test Mapping**
```mermaid
graph LR
    subgraph "PythonSpace"
        PY_SC["headroom.transforms.smart_crusher.SmartCrusher"]
        RECORDER["tests/parity/recorder.py"]
    end

    subgraph "RustSpace"
        RS_SC["headroom_core::smart_crusher::SmartCrusher"]
        PARITY_LIB["crates/headroom-parity/src/lib.rs"]
    end

    subgraph "TestData"
        FIXTURES["tests/parity/*.json"]
    end

    PY_SC -- "captured by" --> RECORDER
    RECORDER -- "writes" --> FIXTURES
    FIXTURES -- "loaded by" --> PARITY_LIB
    PARITY_LIB -- "compares against" --> RS_SC
```
Sources: `[crates/headroom-parity/src/lib.rs:1-110](), [Makefile:43-45]()`

## Pytest Fixtures and Test Environment Management

The `tests/conftest.py` file defines shared pytest fixtures that manage the test environment to ensure hermeticity and prevent side effects from leaking between tests `[tests/conftest.py:1-158]()`.

* **`_scrub_developer_headroom_env`**: Automatically deletes all `HEADROOM_*` environment variables and `ANTHROPIC_CUSTOM_HEADERS` before each test run, preventing a developer's local configuration from interfering with tests `[tests/conftest.py:83-97]()`.
* **`_disable_telemetry_beacon`**: Explicitly sets `HEADROOM_BEACON="off"` to ensure telemetry is disabled for hermetic test execution `[tests/conftest.py:109-111]()`.
* **`_isolate_mcp_ledger`**: Redirects the MCP install ledger path to a temporary directory per test `[tests/conftest.py:134-147]()`.

**Pytest Fixture Interaction**
```mermaid
graph TD
    A["TestExecution"] --> B["_scrub_developer_headroom_env"]
    B --> C["_disable_telemetry_beacon"]
    C --> D["_isolate_mcp_ledger"]
    D --> E["TestBody"]
```
Sources: `[tests/conftest.py:1-158]()`

## Pre-push Verification and Tooling

The `Makefile` includes `ci-precheck` targets designed to run local checks matching GitHub Actions:
* **`ci-precheck`**: Meta-target running Rust, Python, and commitlint checks `[Makefile:96-99]()`.
* **`ci-precheck-rust`**: Executes `cargo fmt --check`, `cargo clippy`, and `cargo test --workspace` `[Makefile:101-105]()`.
* **`ci-precheck-python`**: Builds the Rust extension via `scripts/build_rust_extension.sh` and runs test subsets `[Makefile:109-127]()`.

Sources: `[Makefile:96-145](), [scripts/install-git-hooks.sh:1-20]()`

---

# Page: Release Pipeline and Versioning

# Release Pipeline and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/audit.toml](.cargo/audit.toml)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql-triage.yml](.github/workflows/codeql-triage.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/eval.yml](.github/workflows/eval.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [.release-please-config.json](.release-please-config.json)
- [Dockerfile](Dockerfile)
- [crates/headroom-proxy/tests/e2e_real.rs](crates/headroom-proxy/tests/e2e_real.rs)
- [deploy/beacon/sample-event.json](deploy/beacon/sample-event.json)
- [deploy/beacon/test-rollup.mjs](deploy/beacon/test-rollup.mjs)
- [deploy/beacon/worker.js](deploy/beacon/worker.js)
- [deploy/beacon/wrangler.toml](deploy/beacon/wrangler.toml)
- [docker-compose.yml](docker-compose.yml)
- [docs/content/docs/releases.mdx](docs/content/docs/releases.mdx)
- [e2e/init/Dockerfile](e2e/init/Dockerfile)
- [e2e/init/run.py](e2e/init/run.py)
- [e2e/wrap/Dockerfile](e2e/wrap/Dockerfile)
- [headroom/release_version.py](headroom/release_version.py)
- [plugins/headroom-agent-hooks/README.md](plugins/headroom-agent-hooks/README.md)
- [plugins/headroom-agent-hooks/bin/headroom-hook.sh](plugins/headroom-agent-hooks/bin/headroom-hook.sh)
- [plugins/headroom-agent-hooks/hooks/hooks.json](plugins/headroom-agent-hooks/hooks/hooks.json)
- [scripts/changelog-gen.py](scripts/changelog-gen.py)
- [scripts/codeql_triage.sh](scripts/codeql_triage.sh)
- [scripts/tests/test_changelog_gen.py](scripts/tests/test_changelog_gen.py)
- [scripts/tests/test_version_sync.py](scripts/tests/test_version_sync.py)
- [scripts/verify-versions.py](scripts/verify-versions.py)
- [scripts/version-sync.py](scripts/version-sync.py)
- [tests/fixtures/headroom-issue-3039.json](tests/fixtures/headroom-issue-3039.json)
- [tests/test_beacon_gzip.py](tests/test_beacon_gzip.py)
- [tests/test_codeql_triage_script.py](tests/test_codeql_triage_script.py)
- [tests/test_docker_compose_persistence.py](tests/test_docker_compose_persistence.py)
- [tests/test_docker_healthcheck_port.py](tests/test_docker_healthcheck_port.py)
- [tests/test_google_multimodal_e2e.py](tests/test_google_multimodal_e2e.py)
- [tests/test_mcp_dependency_contract.py](tests/test_mcp_dependency_contract.py)
- [tests/test_plugin_hook_launcher.py](tests/test_plugin_hook_launcher.py)
- [tests/test_plugin_manifests.py](tests/test_plugin_manifests.py)
- [tests/test_release_version.py](tests/test_release_version.py)
- [tests/test_release_workflows.py](tests/test_release_workflows.py)

</details>



## Purpose and Scope

This document details the Headroom release pipeline, orchestration via GitHub Actions and `release-please`, semantic versioning, multi-platform Python wheel compilation via `maturin` and PyO3, glibc compatibility controls, smoke-import verification gates, multi-registry publishing (PyPI, npm, GitHub Packages, GHCR), version-synchronization scripts, and the Cloudflare Worker telemetry beacon.

---

## Release Lifecycle and Release-Please

Headroom uses `release-please` to maintain a release PR from conventional commits on `main`. Merging that release PR creates the release tag and GitHub Release, firing `.github/workflows/release.yml` to publish all packages, build version-matched Docker images, and attach release assets [docs/content/docs/releases.mdx:8-12]().

### Versioning Strategy and Commit Classification

The release system implements version calculation through `headroom/release_version.py`, which parses conventional commits (`feat`, `fix`, `BREAKING CHANGE`) to determine the required SemVer bump level [headroom/release_version.py:37-191]().

| Commit Type | SemVer Bump | Description | Sources |
|:---|:---|:---|:---|
| `fix:` | Patch | Bug fixes and minor corrections | [docs/content/docs/releases.mdx:54-56]() |
| `feat:` | Minor | New feature additions | [docs/content/docs/releases.mdx:54-56]() |
| `!` or `BREAKING CHANGE:` | Major | Breaking API or architectural changes | [docs/content/docs/releases.mdx:54-56]() |
| `docs:`, `ci:`, `chore:`, `refactor:` | None | Documentation, CI, and maintenance tasks | [docs/content/docs/releases.mdx:59-60]() |

The `detect-version` job invokes `compute_release_version` in `headroom/release_version.py` to output workflow variables [headroom/release_version.py:193-219]().

Sources: [docs/content/docs/releases.mdx:8-12](), [docs/content/docs/releases.mdx:54-60](), [headroom/release_version.py:37-219]()

---

## Multi-Platform Wheel Builds (Maturin/PyO3)

Headroom's performance-critical components are written in Rust and exposed to Python via PyO3. The release workflow builds a matrix of platform-specific wheels using `maturin` [docs/content/docs/releases.mdx:96-98]().

### Single-Wheel Architecture and Compilation

The project uses a single-wheel architecture where `headroom-ai` packages the compiled `headroom._core` binary extension [Dockerfile:30-33](). During the `builder` stage in `Dockerfile`, `uv` installs project dependencies and triggers `maturin` via `pyproject.toml` [Dockerfile:30-59]().

### Glibc Compatibility and Rustls

To prevent runtime linking errors across Linux distributions:
1. **Manylinux Baseline**: Wheels are built against `manylinux_2_28` targets.
2. **Rustls-Everywhere**: TLS operations rely entirely on `rustls` (`hf-hub-rustls-tls`), eliminating `openssl-sys` dynamic library dependencies from the build graph [Dockerfile:13-18]().

**Title: Wheel Compilation and Code Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        PYP["pyproject.toml"]
        CARGO["Cargo.toml"]
        SRC_CORE["crates/headroom-py"]
        SRC_PY["headroom/"]
    end

    subgraph "Build Process (Dockerfile)"
        BUILDER["builder [Dockerfile:7-158]"]
        MATURIN["maturin build --profile ci"]
        SMOKE["python -c from headroom._core import SmartCrusher [Dockerfile:144-146]"]
    end

    subgraph "Output Artifacts"
        WHL["headroom_ai-*.whl"]
        SO["_core.so"]
    end

    PYP & CARGO & SRC_CORE & SRC_PY --> BUILDER
    BUILDER --> MATURIN
    MATURIN --> WHL
    MATURIN --> SO
    SO --> SMOKE
```
Sources: [Dockerfile:7-158](), [docs/content/docs/releases.mdx:96-98]()

---

## Smoke-Import Gates

Before publishing artifacts to PyPI or npm, the workflow runs an automated smoke-import gate to ensure native extensions load correctly in target runtime environments [docs/content/docs/releases.mdx:102-104]().

* **Build-Stage Check**: The `Dockerfile` validates the extension immediately after compilation:
  ```python
  from headroom._core import DiffCompressor, SmartCrusher
  ```
  [Dockerfile:144-146]()
* **Workflow Gate**: The `smoke-import-wheels` job installs built wheels into clean Python environments, blocking downstream publishing (`publish-pypi`, `publish-docker`) if imports fail [docs/content/docs/releases.mdx:102-104]().

Sources: [Dockerfile:144-146](), [docs/content/docs/releases.mdx:102-104]()

---

## Publishing and Registry Configuration

The release workflow pushes artifacts to multiple registries governed by environment flags and token secrets [.github/workflows/release.yml:3-27]().

| Registry | Package Name | Target Path / Format | Sources |
|:---|:---|:---|:---|
| **PyPI** | `headroom-ai` | Python Wheel / sdist | [docs/content/docs/releases.mdx:18-24]() |
| **npm** | `headroom-ai`, `headroom-openclaw`, `headroom-opencode` | TypeScript SDK & Plugins | [docs/content/docs/releases.mdx:19-21]() |
| **GitHub Packages** | `@{owner}/headroom-ai`, `@{owner}/headroom-openclaw` | Scoped npm registry | [docs/content/docs/releases.mdx:22-23]() |
| **GitHub Container Registry** | `ghcr.io/{owner}/headroom` | Multi-arch Docker images | [docs/content/docs/releases.mdx:26-26]() |

Sources: [.github/workflows/release.yml:3-27](), [docs/content/docs/releases.mdx:14-27]()

---

## Docker Multi-Arch Builds

Docker images are compiled natively via per-architecture runners (`linux/amd64` on `ubuntu-24.04`, `linux/arm64` on `ubuntu-24.04-arm`) [.github/workflows/docker.yml:55-73]().

### Bake Configuration and Manifest Stitching
The `docker-bake.hcl` configuration defines targets such as `runtime`, `runtime-nonroot`, `runtime-code`, and `runtime-slim` [.github/workflows/docker.yml:61-69](). The `docker-build` job pushes individual platform manifests by digest, and the container workflow subsequently combines them into a tagged multi-arch index [.github/workflows/docker.yml:53-152]().

**Title: Docker Release Data Flow**
```mermaid
graph TD
    subgraph "Workflow Trigger"
        REL["release.yml [release:published]"] --> DOCKER_CALL["docker.yml (workflow_call)"]
    end

    subgraph "Per-Arch Fan-out (.github/workflows/docker.yml)"
        DOCKER_CALL --> AMD["docker-build (linux/amd64)"]
        DOCKER_CALL --> ARM["docker-build (linux/arm64)"]
        AMD --> BAKE_AMD["docker-bake.hcl [target: runtime]"]
        ARM --> BAKE_ARM["docker-bake.hcl [target: runtime]"]
    end

    subgraph "Registry Destination"
        BAKE_AMD --> DIGEST_AMD["Push by Digest (GHCR)"]
        BAKE_ARM --> DIGEST_ARM["Push by Digest (GHCR)"]
        DIGEST_AMD & DIGEST_ARM --> MANIFEST["docker-manifest (Multi-Arch Tagged Index)"]
    end
```
Sources: [.github/workflows/docker.yml:1-171](), [.github/workflows/release.yml:1-37]()

---

## Version-Sync Scripts and Metadata Generation

The script `scripts/version-sync.py` ensures all workspace packages and metadata files stay synchronized during a release [scripts/version-sync.py:1-10]().

### Key Functions and Data Propagation
* `get_version_from_pyproject(root)`: Reads the base version from `pyproject.toml` [scripts/version-sync.py:17-23]().
* `update_package_json(file_path, version)`: Updates `package.json` for SDK and plugins [scripts/version-sync.py:40-47]().
* `update_server_json(file_path, version)`: Synchronizes MCP server descriptors (`server.json`) [scripts/version-sync.py:77-96]().
* `write_release_metadata(root, version)`: Emits `.releasemetadata` JSON containing package version mappings [scripts/version-sync.py:158-174]().

Sources: [scripts/version-sync.py:1-174]()

---

## Telemetry Beacon (Cloudflare Worker)

The release and operational infrastructure includes a Cloudflare Worker located at `deploy/beacon/worker.js` for lightweight telemetry and usage aggregation.

* **Worker Handler**: `deploy/beacon/worker.js` parses incoming requests to `/v1/beacon`, extracting non-sensitive telemetry metrics and storing records in Cloudflare KV and Analytics Engine.
* **Rollup Validation**: `deploy/beacon/test-rollup.mjs` processes analytical rollups from KV storage to verify event integrity.

Sources: [deploy/beacon/worker.js:1-100](), [deploy/beacon/test-rollup.mjs:1-100]()

---

# Page: Benchmarks and Evaluation Framework

# Benchmarks and Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/cache_bust_trace_report.py](benchmarks/cache_bust_trace_report.py)
- [benchmarks/cache_validation_bundle.py](benchmarks/cache_validation_bundle.py)
- [benchmarks/claude_session_branch_compare.py](benchmarks/claude_session_branch_compare.py)
- [benchmarks/claude_session_mode_benchmark.py](benchmarks/claude_session_mode_benchmark.py)
- [benchmarks/synthetic_long_cache_suite_report.py](benchmarks/synthetic_long_cache_suite_report.py)
- [benchmarks/synthetic_token_cache_bust_report.py](benchmarks/synthetic_token_cache_bust_report.py)
- [docs/platform-feature-matrix.json](docs/platform-feature-matrix.json)
- [docs/platform-stabilization.md](docs/platform-stabilization.md)
- [headroom/_version.py](headroom/_version.py)
- [headroom/cache/dynamic_detector.py](headroom/cache/dynamic_detector.py)
- [headroom/ccr/batch_store.py](headroom/ccr/batch_store.py)
- [headroom/evals/README.md](headroom/evals/README.md)
- [headroom/evals/__init__.py](headroom/evals/__init__.py)
- [headroom/evals/__main__.py](headroom/evals/__main__.py)
- [headroom/evals/batch_compression_eval.py](headroom/evals/batch_compression_eval.py)
- [headroom/evals/comprehensive_benchmark.py](headroom/evals/comprehensive_benchmark.py)
- [headroom/evals/core.py](headroom/evals/core.py)
- [headroom/evals/datasets.py](headroom/evals/datasets.py)
- [headroom/evals/memory/judge.py](headroom/evals/memory/judge.py)
- [headroom/evals/metrics.py](headroom/evals/metrics.py)
- [headroom/evals/reports/__init__.py](headroom/evals/reports/__init__.py)
- [headroom/evals/runners/__init__.py](headroom/evals/runners/__init__.py)
- [headroom/evals/runners/before_after.py](headroom/evals/runners/before_after.py)
- [headroom/transforms/lossless_provider.py](headroom/transforms/lossless_provider.py)
- [tests/test_bash_search_lossless_fold.py](tests/test_bash_search_lossless_fold.py)
- [tests/test_cache/test_dynamic_detector.py](tests/test_cache/test_dynamic_detector.py)
- [tests/test_ccr_batch_store.py](tests/test_ccr_batch_store.py)
- [tests/test_ccr_row_drop_store_bridge.py](tests/test_ccr_row_drop_store_bridge.py)
- [tests/test_claude_session_mode_benchmark.py](tests/test_claude_session_mode_benchmark.py)
- [tests/test_evals_cjk_tokenization.py](tests/test_evals_cjk_tokenization.py)
- [tests/test_evals_core_deprecations.py](tests/test_evals_core_deprecations.py)
- [tests/test_evals_datasets.py](tests/test_evals_datasets.py)
- [tests/test_evals_metrics.py](tests/test_evals_metrics.py)
- [tests/test_evals_multilingual.py](tests/test_evals_multilingual.py)
- [tests/test_exceptions.py](tests/test_exceptions.py)
- [tests/test_lossless_excluded_compaction.py](tests/test_lossless_excluded_compaction.py)
- [tests/test_lossless_first_dispatch.py](tests/test_lossless_first_dispatch.py)
- [tests/test_memory_eval.py](tests/test_memory_eval.py)
- [tests/test_package_init_lazy.py](tests/test_package_init_lazy.py)
- [tests/test_platform_feature_matrix.py](tests/test_platform_feature_matrix.py)
- [tests/test_platform_stabilization_functional.py](tests/test_platform_stabilization_functional.py)
- [tests/test_proxy_compress_endpoint.py](tests/test_proxy_compress_endpoint.py)
- [tests/test_tokenizer.py](tests/test_tokenizer.py)

</details>



The Benchmarks and Evaluation Framework provides a multi-layered suite for measuring compression efficiency, cache stability, latency, and accuracy across LLM applications. It spans from high-level session replays of real-world agent traffic in `benchmarks/` to granular unit and integration tests for ML-driven components like the dynamic content detector, SmartCrusher, and downstream evals.

---

## Session Replay and Proxy Simulation

The primary tool for measuring real-world impact on agentic workflows is `benchmarks/claude_session_mode_benchmark.py` [benchmarks/claude_session_mode_benchmark.py:1-4](). This script replays historical Claude Code sessions through Headroom proxy logic to compare operational modes: `baseline` (raw traffic), `token` (compression-focused), and `cache` (KV-cache stability-focused) [benchmarks/claude_session_mode_benchmark.py:27-31]().

### Data Flow and Mode Simulation

The benchmark simulates `HeadroomProxy` behavior without requiring live LLM API calls by leveraging `PrefixCacheTracker` and `CompressionCache` to calculate token consumption and cache hit rates.

```mermaid
graph TD
    InputSpace["Natural Language & Session Logs (.jsonl)"] --> LoadReplay["load_session_replay()"]
    
    subgraph "Code Entity Space (headroom-py)"
        LoadReplay --> ReplayClass["SessionReplay Class"]
        ReplayClass --> SimReplays["simulate_replays()"]
        
        SimReplays --> AnthropicMixin["AnthropicHandlerMixin"]
        SimReplays --> CacheTracker["PrefixCacheTracker"]
        SimReplays --> CompCache["CompressionCache"]
        
        AnthropicMixin --> CompressTurn["_compress_latest_user_turn_images_cache_safe"]
        CacheTracker --> ResolveFrozen["get_frozen_message_count"]
    end
    
    subgraph "Results Space"
        ResolveFrozen --> ModeSum["ModeSummary"]
        ModeSum --> JsonOut["claude_session_mode_simulation.json"]
        ModeSum --> MdOut["claude_session_mode_simulation.md"]
    end
```
Sources: [benchmarks/claude_session_mode_benchmark.py:59-65](), [benchmarks/claude_session_mode_benchmark.py:157-171](), [benchmarks/claude_session_mode_benchmark.py:18-19]()

### Key Metrics Tracked

The framework evaluates performance using critical metrics defined in `ModeSummary` [benchmarks/claude_session_mode_benchmark.py:86-110]():
* **Prompt Window Efficiency:** Compares `prompt_window_with_cache` against `prompt_window_without_cache_reads` [benchmarks/claude_session_mode_benchmark.py:121-127]().
* **Cache Health:** Tracks `cache_bust_turns`, `ttl_expiry_turns`, and `stable_replay_rewrite_turns` [benchmarks/claude_session_mode_benchmark.py:102-105]().
* **Cost Analysis:** Calculates `total_cost_usd` using integrated pricing models [benchmarks/claude_session_mode_benchmark.py:100-100]().

Sources: [benchmarks/claude_session_mode_benchmark.py:86-110](), [benchmarks/claude_session_mode_benchmark.py:121-127](), [benchmarks/claude_session_mode_benchmark.py:102-105](), [benchmarks/claude_session_mode_benchmark.py:100-100]()

---

## Cache Stability Benchmarks and Dynamic Content Detection

Cache stability is tested via adversarial traces that attempt to invalidate the provider's KV cache. Benchmarks verify that `CacheAligner` and `DynamicContentDetector` successfully isolate volatile content.

### Dynamic Content Detection (Tiered Approach)

`DynamicContentDetector` [headroom/cache/dynamic_detector.py:21-31]() uses a three-tier system to identify content that breaks cache prefixes (timestamps, UUIDs, session IDs):

| Tier | Method | Implementation | Latency Target |
| :--- | :--- | :--- | :--- |
| **Tier 1** | Regex / Structural | `RegexDetector` [headroom/cache/dynamic_detector.py:300-300]() | ~0ms |
| **Tier 2** | NER | `spacy` entity recognition | 5-10ms |
| **Tier 3** | Semantic | `sentence_transformers` similarity | 20-50ms |

Sources: [headroom/cache/dynamic_detector.py:15-19](), [headroom/cache/dynamic_detector.py:52-79]()

`DetectorConfig` [headroom/cache/dynamic_detector.py:129-225]() controls enabled tiers, custom regex patterns, entropy thresholds, and NER entity types. Entropy evaluation identifies high-entropy strings acting as dynamic identifiers [headroom/cache/dynamic_detector.py:205-211]().

Sources: [headroom/cache/dynamic_detector.py:129-225](), [tests/test_cache/test_dynamic_detector.py:15-123]()

---

## Compression Quality Measurement and Evals Framework

The `evals` framework (`headroom/evals/`) proves that compression preserves LLM accuracy through rigorous before-and-after A/B testing and ground-truth evaluation [headroom/evals/core.py:1-5]().

```mermaid
graph TD
    NLInput["Natural Language & Context (EvalCase)"] --> Runner["EvalSuite / BeforeAfterRunner"]
    
    subgraph "Code Entity Space (headroom.evals)"
        Runner --> OrigPath["Original Response API Call"]
        Runner --> CompPath["Compressed Response via SmartCrusher"]
        
        OrigPath --> Metrics["headroom.evals.metrics"]
        CompPath --> Metrics
        
        Metrics --> ExactMatch["compute_exact_match()"]
        Metrics --> TokenF1["compute_f1()"]
        Metrics --> RougeL["compute_rouge_l()"]
        Metrics --> SemSim["compute_semantic_similarity()"]
    end
    
    subgraph "Verdict Space"
        ExactMatch --> EvalRes["EvalResult & EvalSuiteResult"]
        TokenF1 --> EvalRes
        RougeL --> EvalRes
        SemSim --> EvalRes
        EvalRes --> SaveJson["EvalSuite.save()"]
    end
```
Sources: [headroom/evals/core.py:31-105](), [headroom/evals/metrics.py:47-157]()

### Accuracy and Retrieval Metrics

`headroom/evals/metrics.py` implements standardized scoring functions:
* **Exact Match:** `compute_exact_match()` after text normalization [headroom/evals/metrics.py:13-49]().
* **Token-Level F1:** `compute_f1()` with CJK-aware bigram tokenization [headroom/evals/metrics.py:32-79]().
* **ROUGE-L:** `compute_rouge_l()` via dynamic programming longest common subsequence calculation [headroom/evals/metrics.py:82-113]().
* **Semantic Similarity:** `compute_semantic_similarity()` utilizing sentence embeddings [headroom/evals/metrics.py:115-157]().
* **LLM-as-Judge:** `headroom/evals/memory/judge.py` evaluates answers on a 1–5 scale using OpenAI, Anthropic, or LiteLLM backends [headroom/evals/memory/judge.py:1-46]().

Sources: [headroom/evals/metrics.py:1-157](), [headroom/evals/memory/judge.py:1-46]()

---

## Evaluation Datasets

`headroom/evals/datasets.py` integrates established benchmarking corpora for comprehensive evaluation [headroom/evals/datasets.py:1-26]():

| Category | Datasets | Implementation |
| :--- | :--- | :--- |
| **RAG / Retrieval** | HotpotQA, Natural Questions, TriviaQA | `load_hotpotqa` [headroom/evals/datasets.py:87-135](), `load_natural_questions` [headroom/evals/datasets.py:138-203]() |
| **Long Context** | LongBench, NarrativeQA | `headroom.evals.datasets` |
| **Tool Use** | BFCL, ToolBench | `headroom.evals.datasets` |
| **Code** | HumanEval, CodeSearchNet | `headroom.evals.datasets` |

Sources: [headroom/evals/datasets.py:1-203]()

---

## CCR Batch Processing Evaluation

The `BatchContextStore` and `BatchResultProcessor` manage CCR post-processing for asynchronous batch API submissions across Anthropic, OpenAI, and Google providers [headroom/ccr/batch_store.py:1-10]().

```mermaid
graph TD
    BatchResults["Raw Batch Results from Provider"] --> HasCCR{"Contains CCR Tool Calls?"}
    HasCCR -- "No" --> PassThrough["Pass Through Result"]
    HasCCR -- "Yes" --> ProcResults["BatchResultProcessor.process_results()"]
    
    ProcResults --> LookupCtx["BatchContextStore.get(batch_id)"]
    LookupCtx --> CheckCCR["CCRResponseHandler.has_ccr_tool_calls()"]
    CheckCCR -- "True" --> RetrieveOriginal["Execute Retrieval from CompressionStore"]
    RetrieveOriginal --> Continuation["Make Continuation API Call"]
    Continuation --> FinalResp["Return Final Completed Response"]
    PassThrough --> FinalResult["ProcessedBatchResult"]
    FinalResp --> FinalResult
```
Sources: [headroom/ccr/batch_store.py:86-118]()

---

## Sources

- `benchmarks/claude_session_mode_benchmark.py`: [benchmarks/claude_session_mode_benchmark.py:1-171]()
- `headroom/cache/dynamic_detector.py`: [headroom/cache/dynamic_detector.py:1-225]()
- `tests/test_cache/test_dynamic_detector.py`: [tests/test_cache/test_dynamic_detector.py:1-123]()
- `headroom/evals/core.py`: [headroom/evals/core.py:1-171]()
- `headroom/evals/metrics.py`: [headroom/evals/metrics.py:1-216]()
- `headroom/evals/datasets.py`: [headroom/evals/datasets.py:1-203]()
- `headroom/ccr/batch_store.py`: [headroom/ccr/batch_store.py:1-172]()
- `headroom/evals/memory/judge.py`: [headroom/evals/memory/judge.py:1-98]()

---

# Page: Realignment Architecture Plan

# Realignment Architecture Plan

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/headroom-core/Cargo.toml](crates/headroom-core/Cargo.toml)
- [crates/headroom-core/src/transforms/mod.rs](crates/headroom-core/src/transforms/mod.rs)
- [crates/headroom-proxy/Cargo.toml](crates/headroom-proxy/Cargo.toml)
- [crates/headroom-proxy/src/bedrock/invoke.rs](crates/headroom-proxy/src/bedrock/invoke.rs)
- [crates/headroom-proxy/src/bedrock/invoke_streaming.rs](crates/headroom-proxy/src/bedrock/invoke_streaming.rs)
- [crates/headroom-proxy/src/bedrock/mod.rs](crates/headroom-proxy/src/bedrock/mod.rs)
- [crates/headroom-proxy/src/bedrock/vendor.rs](crates/headroom-proxy/src/bedrock/vendor.rs)
- [crates/headroom-proxy/src/config.rs](crates/headroom-proxy/src/config.rs)
- [crates/headroom-proxy/src/error.rs](crates/headroom-proxy/src/error.rs)
- [crates/headroom-proxy/src/lib.rs](crates/headroom-proxy/src/lib.rs)
- [crates/headroom-proxy/src/main.rs](crates/headroom-proxy/src/main.rs)
- [crates/headroom-proxy/src/proxy.rs](crates/headroom-proxy/src/proxy.rs)
- [crates/headroom-proxy/src/tls.rs](crates/headroom-proxy/src/tls.rs)
- [crates/headroom-proxy/src/websocket.rs](crates/headroom-proxy/src/websocket.rs)
- [crates/headroom-proxy/tests/integration_metrics_loopback.rs](crates/headroom-proxy/tests/integration_metrics_loopback.rs)

</details>



The **Realignment Architecture Plan** documents the 9-phase strategic migration of the Headroom proxy from a Python-based FastAPI implementation to a high-performance, pure Rust implementation. This plan addresses critical architectural goals: fixing provider-side cache-busting bugs, implementing the "Live Zone" invariant for compression, and unifying the observability stack under Rust.

## Overview and Objectives

The realignment was motivated by the discovery that aggressive compression of historical conversation turns (the "Frozen Prefix") was frequently causing cache misses on provider side (e.g., Anthropic Prompt Caching), leading to higher costs despite lower token counts. The Python proxy's `IntelligentContextManager` was responsible for this behavior, which has since been removed [crates/headroom-proxy/src/proxy.rs:37-43]().

The new architecture enforces the **Live Zone Invariant**: compression and memory injection are restricted to the latest user message and the current model response, leaving the system prompt and historical turns byte-faithful to maximize cache hits.

### Core Components
*   **`headroom-proxy` Crate**: The new Axum-based Rust proxy core [crates/headroom-proxy/src/proxy.rs:1-12]().
*   **Live Zone Dispatchers**: Specialized Rust logic for Anthropic, OpenAI, and Bedrock that identifies the "hot" part of the request [crates/headroom-core/src/transforms/live_zone.rs:55-60](), [crates/headroom-proxy/src/bedrock/invoke.rs:1-12]().
*   **Drift Detector**: A structural-hash LRU that monitors if client SDKs are mutating history, which would otherwise bust the cache [crates/headroom-proxy/src/proxy.rs:65-70]().
*   **Cache Stabilization**: Normalization passes to ensure byte-fidelity for cache keys [crates/headroom-proxy/src/cache_stabilization/mod.rs:1-17]().

Sources: [crates/headroom-proxy/src/proxy.rs:1-43](), [crates/headroom-core/src/transforms/live_zone.rs:55-60](), [crates/headroom-proxy/src/bedrock/invoke.rs:1-12]()

---

## Realignment Phases

The plan is divided into nine logical phases, grouped into two major execution blocks.

### Phase A–D: Lockdown, Live Zone, Rust Port, and Bedrock/Vertex
These phases focus on locking down the current Python implementation and building the high-performance Rust core, including disabling prefix compression, introducing block dispatchers, porting HTTP/SSE pipelines, and implementing native AWS Bedrock SigV4 and Vertex ADC wrappers.

For details, see [Phase A–D: Lockdown, Live Zone, Rust Port, and Bedrock/Vertex](#8.1).

Sources: [crates/headroom-proxy/src/proxy.rs:44-90](), [crates/headroom-proxy/src/config.rs:23-35]()

### Phase E–I: Cache Stabilization, Auth Policy, RTK, and Python Retirement
These phases focus on production-grade features, stabilizing prompt cache keys against dynamic values, enforcing authentication-mode compression gates, integrating Rust Token Killer (RTK) observability, retiring the Python proxy core, and solidifying the parity test harness.

For details, see [Phase E–I: Cache Stabilization, Auth Policy, RTK, and Python Retirement](#8.2).

Sources: [crates/headroom-proxy/src/config.rs:145-169](), [Cargo.toml:1-20]()

---

## System Architecture Transition

The following diagram illustrates the transition from the Python-centric architecture to the Rust-centric Realignment architecture.

### Proxy Request Flow (Post-Realignment)

```mermaid
graph TD
    Client["Client"] -->|"HTTP POST"| Axum["AxumRouter crates/headroom-proxy/src/proxy.rs"]
    Axum --> Auth["AuthClassifier headroom_core::auth_mode::classify"]
    Auth --> Dispatcher["LiveZoneDispatcher crates/headroom-core/src/transforms/live_zone.rs"]
    
    subgraph "Rust Core"
        Dispatcher --> Drift["DriftState crates/headroom-proxy/src/proxy.rs"]
        Dispatcher --> Compressor["SmartCrusher headroom_core::transforms::smart_crusher"]
        Dispatcher --> ToolNormalize["ToolNormalize crates/headroom-proxy/src/cache_stabilization/tool_def_normalize.rs"]
        Dispatcher --> CacheControl["CacheControlAutoFrozen crates/headroom-proxy/src/config.rs"]
    end
    
    Drift --> Cache["ProviderPrefixCache"]
    Compressor --> Forwarder["HTTPForwarder crates/headroom-proxy/src/proxy.rs"]
    ToolNormalize --> Forwarder
    CacheControl --> Forwarder
    
    Forwarder --> Provider["ProviderUpstream"]
```

Sources: [crates/headroom-proxy/src/proxy.rs:1-150](), [crates/headroom-core/src/transforms/live_zone.rs:55-60](), [crates/headroom-proxy/src/config.rs:90-125]()

---

## Code Entity Mapping

This table maps high-level realignment concepts to their specific implementation entities in the codebase.

| Concept | Python Entity (Legacy) | Rust Entity (Realignment) |
| :--- | :--- | :--- |
| **Proxy Server** | `headroom.proxy.server.FastAPI` | `crates/headroom-proxy/src/proxy.rs:build_app` |
| **Auth Mode** | `headroom.proxy.auth_mode.classify_auth_mode` | `headroom_core::auth_mode::classify` |
| **Live Zone (Anthropic)** | `headroom.proxy.handlers.anthropic` | `crates/headroom-core/src/transforms/live_zone.rs:compress_anthropic_live_zone` |
| **Drift Detection** | N/A | `crates/headroom-proxy/src/proxy.rs:AppState::drift_state` |
| **AWS Bedrock Invoke** | `headroom.providers.bedrock` | `crates/headroom-proxy/src/bedrock/invoke.rs:handle_invoke` |
| **AWS Bedrock Streaming** | `headroom.providers.bedrock` | `crates/headroom-proxy/src/bedrock/invoke_streaming.rs:handle_invoke_streaming` |
| **Vertex AI Invoke** | `headroom.providers.vertex` | `crates/headroom-proxy/src/vertex/` |
| **Metrics** | `headroom.proxy.prometheus_metrics` | `crates/headroom-proxy/src/observability/` |

### Code Entity Space Bridge

```mermaid
graph LR
    subgraph "Python Space"
        PY_SVR["headroom.proxy.server"]
        PY_HND["headroom.proxy.handlers"]
        PY_AUTH["headroom.proxy.auth_mode"]
        PY_BEDROCK["headroom.providers.bedrock"]
    end

    subgraph "Rust Space"
        RS_SVR["crates/headroom-proxy/src/proxy.rs::build_app"]
        RS_LZ["crates/headroom-core/src/transforms/live_zone.rs::compress_anthropic_live_zone"]
        RS_AUTH["headroom_core::auth_mode::classify"]
        RS_BEDROCK["crates/headroom-proxy/src/bedrock/invoke.rs::handle_invoke"]
    end

    PY_SVR -->|"Migrates to"| RS_SVR
    PY_HND -->|"Migrates to"| RS_LZ
    PY_AUTH -->|"Migrates to"| RS_AUTH
    PY_BEDROCK -->|"Migrates to"| RS_BEDROCK
```

Sources: [crates/headroom-proxy/src/proxy.rs:30-90](), [crates/headroom-core/src/transforms/live_zone.rs:55-60](), [crates/headroom-proxy/src/bedrock/invoke.rs:133-145]()

---

# Page: Phase A–D: Lockdown, Live Zone, Rust Port, and Bedrock/Vertex

# Phase A–D: Lockdown, Live Zone, Rust Port, and Bedrock/Vertex

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/headroom-core/Cargo.toml](crates/headroom-core/Cargo.toml)
- [crates/headroom-core/src/transforms/mod.rs](crates/headroom-core/src/transforms/mod.rs)
- [crates/headroom-proxy/Cargo.toml](crates/headroom-proxy/Cargo.toml)
- [crates/headroom-proxy/src/bedrock/invoke.rs](crates/headroom-proxy/src/bedrock/invoke.rs)
- [crates/headroom-proxy/src/bedrock/invoke_streaming.rs](crates/headroom-proxy/src/bedrock/invoke_streaming.rs)
- [crates/headroom-proxy/src/bedrock/mod.rs](crates/headroom-proxy/src/bedrock/mod.rs)
- [crates/headroom-proxy/src/bedrock/vendor.rs](crates/headroom-proxy/src/bedrock/vendor.rs)
- [crates/headroom-proxy/src/cache_stabilization/beta_sticky.rs](crates/headroom-proxy/src/cache_stabilization/beta_sticky.rs)
- [crates/headroom-proxy/src/cache_stabilization/drift_detector.rs](crates/headroom-proxy/src/cache_stabilization/drift_detector.rs)
- [crates/headroom-proxy/src/cache_stabilization/mod.rs](crates/headroom-proxy/src/cache_stabilization/mod.rs)
- [crates/headroom-proxy/src/cache_stabilization/tool_def_normalize.rs](crates/headroom-proxy/src/cache_stabilization/tool_def_normalize.rs)
- [crates/headroom-proxy/src/compression/live_zone_anthropic.rs](crates/headroom-proxy/src/compression/live_zone_anthropic.rs)
- [crates/headroom-proxy/src/compression/live_zone_openai.rs](crates/headroom-proxy/src/compression/live_zone_openai.rs)
- [crates/headroom-proxy/src/compression/live_zone_responses.rs](crates/headroom-proxy/src/compression/live_zone_responses.rs)
- [crates/headroom-proxy/src/config.rs](crates/headroom-proxy/src/config.rs)
- [crates/headroom-proxy/src/error.rs](crates/headroom-proxy/src/error.rs)
- [crates/headroom-proxy/src/lib.rs](crates/headroom-proxy/src/lib.rs)
- [crates/headroom-proxy/src/main.rs](crates/headroom-proxy/src/main.rs)
- [crates/headroom-proxy/src/proxy.rs](crates/headroom-proxy/src/proxy.rs)
- [crates/headroom-proxy/src/tls.rs](crates/headroom-proxy/src/tls.rs)
- [crates/headroom-proxy/src/websocket.rs](crates/headroom-proxy/src/websocket.rs)
- [crates/headroom-proxy/tests/integration_beta_header_sticky.rs](crates/headroom-proxy/tests/integration_beta_header_sticky.rs)
- [crates/headroom-proxy/tests/integration_metrics_loopback.rs](crates/headroom-proxy/tests/integration_metrics_loopback.rs)
- [crates/headroom-proxy/tests/integration_schema_sort.rs](crates/headroom-proxy/tests/integration_schema_sort.rs)
- [headroom/proxy/handlers/__init__.py](headroom/proxy/handlers/__init__.py)
- [headroom/proxy/handlers/bedrock.py](headroom/proxy/handlers/bedrock.py)
- [headroom/proxy/internal_header_policy.py](headroom/proxy/internal_header_policy.py)
- [headroom/proxy/request_body_limit.py](headroom/proxy/request_body_limit.py)
- [tests/test_internal_header_policy.py](tests/test_internal_header_policy.py)
- [tests/test_proxy/test_bedrock_passthrough.py](tests/test_proxy/test_bedrock_passthrough.py)
- [tests/test_proxy_extension_ordering.py](tests/test_proxy_extension_ordering.py)
- [tests/test_request_body_decompression_limits.py](tests/test_request_body_decompression_limits.py)

</details>



## Purpose and Scope
This page covers the first four realignment phases of the Headroom proxy codebase: stopping cache bleeding and guaranteeing byte-faithful forwarding (Phase A), building the live-zone-only block dispatcher (Phase B), porting core handlers and content routing to Rust (Phase C), and implementing native Bedrock/Vertex authentication and framing envelopes (Phase D).

---

## Phase A: Lockdown and Cache Safety

Phase A establishes a strict "lockdown" on proxy behavior to prevent cache bleeding. Unintentional payload mutations—such as dictionary key reordering, floating-point string conversions, or whitespace shifts—destroy provider-side KV cache hit rates. Phase A enforces byte-faithful forwarding invariants across the network boundary [Cargo.toml:31-50](), [crates/headroom-proxy/src/proxy.rs:114-129]().

### Key Implementation Details
- **Byte-Faithful Upstream Client**: The proxy constructs an upstream `reqwest::Client` configured with explicit timeouts, connection pools, and disabled automatic redirect following to preserve exact request byte sequences [crates/headroom-proxy/src/proxy.rs:114-129]().
- **Internal Header Stripping**: To prevent downstream tracing exposure and subscriber fingerprinting, internal `x-headroom-*` headers are filtered out by default via the `StripInternalHeaders` policy enum [crates/headroom-proxy/src/config.rs:51-60]().
- **Precision Preserving JSON Parsing**: `serde_json` is pinned workspace-wide with `preserve_order`, `arbitrary_precision`, and `raw_value` features enabled, guaranteeing structural fidelity during round-trips [Cargo.toml:31-50]().

### Natural Language to Code Entity Space: Phase A
| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Upstream Client Builder** | `AppState::new` | Instantiates `reqwest::Client` with strict redirect and idle configuration [crates/headroom-proxy/src/proxy.rs:106-130](). |
| **Header Purge Policy** | `StripInternalHeaders` | Controls whether `x-headroom-*` headers are stripped or forwarded [crates/headroom-proxy/src/config.rs:51-75](). |
| **JSON Parser Fidelity** | `serde_json` features | Workspace dependency flags ensuring precision and key-order persistence [Cargo.toml:31-50](). |

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Byte-Faithful Forwarding"]
        NL2["Internal Header Stripping"]
        NL3["JSON Order Preservation"]
    end

    subgraph "Code Entity Space"
        CE1["AppState::new"] -->|Configures| REQ["reqwest::Client"]
        CE2["StripInternalHeaders"] -->|Filters| HEAD["HeaderMap"]
        CE3["serde_json"] -->|Enables| FEAT["preserve_order & arbitrary_precision"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```

Sources: [Cargo.toml:31-50](), [crates/headroom-proxy/src/proxy.rs:106-130](), [crates/headroom-proxy/src/config.rs:51-75]()

---

## Phase B: Live Zone Block Dispatcher

Phase B introduces the `LiveZone` compression mode. Rather than compressing historical turns, the dispatcher targets only the live zone (the latest user message and active tool outputs).

### Data Flow and Execution
1. **Request Ingestion**: An inbound POST request hits the Anthropic `/v1/messages` endpoint handler [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:149-165]().
2. **Frozen Count Resolution**: The engine resolves `frozen_message_count` by inspecting explicit `cache_control` markers [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:55-56]().
3. **Dispatcher Invocation**: Blocks outside the frozen boundary are passed to `compress_anthropic_live_zone` [crates/headroom-core/src/transforms/mod.rs:55-60]().
4. **Content Routing & Surgery**: Content blocks are classified via `detect_content_type` and spliced back into the original buffer via zero-copy byte-range references [crates/headroom-core/src/transforms/mod.rs:43-45]().

### Architecture: Live Zone Dispatcher
```mermaid
graph TD
    subgraph "Proxy Router"
        A["compress_anthropic_request"] --> B{"CompressionMode"}
        B -- "Off" --> C["Outcome::NoCompression"]
        B -- "LiveZone" --> D["resolve_frozen_count"]
    end

    subgraph "Core Transforms"
        D --> E["compress_anthropic_live_zone"]
        E --> F["detect_content_type"]
        F --> G["SmartCrusher"]
        F --> H["LogCompressor"]
        F --> I["DiffCompressor"]
    end

    G & H & I --> J["Byte-Range Surgery"]
    J --> K["Outcome::Compressed"]
```

Sources: [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:55-165](), [crates/headroom-core/src/transforms/mod.rs:43-60]()

---

## Phase C: Rust Port of Handlers

Phase C ports primary provider request handlers and transform routines from Python into high-performance Rust components inside `headroom-core` and `headroom-proxy`.

### Key Components
- **Content Detection Engine**: `detect_content_type` inspects arbitrary text or JSON payloads to determine if they represent JSON arrays, code, diffs, or search results [crates/headroom-core/src/transforms/mod.rs:43-45]().
- **Authentication Classification**: `classify_auth_mode` inspects request context to categorize client traffic into `Payg`, `OAuth`, or `Subscription` tiers [crates/headroom-proxy/src/proxy.rs:35-36]().
- **SSE Streaming Infrastructure**: Event streams are processed using dedicated asynchronous parsers that track token deltas without breaking connection framing [crates/headroom-proxy/src/lib.rs:17-17]().

### Natural Language to Code Entity Space: Phase C
| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Content Router** | `detect_content_type` | Identifies content structure for downstream compressors [crates/headroom-core/src/transforms/mod.rs:43-45](). |
| **Auth Classifier** | `classify_auth_mode` | Resolves authorization tiers to drive policy gates [crates/headroom-proxy/src/proxy.rs:35-36](). |
| **SSE Parser** | `crate::sse` | Handles event-stream framing and chunk transformation [crates/headroom-proxy/src/lib.rs:17-17](). |

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_CR["Content Router"]
        NL_AC["Auth Classifier"]
        NL_SP["Stream Parser"]
    end

    subgraph "Code Entity Space"
        CE_CR["detect_content_type"] -->|Inspects| PAY["Payload Bytes"]
        CE_AC["classify_auth_mode"] -->|Returns| AM["AuthMode"]
        CE_SP["crate::sse"] -->|Drives| SSE["Server-Sent Events"]
    end

    NL_CR --> CE_CR
    NL_AC --> CE_AC
    NL_SP --> CE_SP
```

Sources: [crates/headroom-core/src/transforms/mod.rs:43-45](), [crates/headroom-proxy/src/proxy.rs:35-36](), [crates/headroom-proxy/src/lib.rs:17-17]()

---

## Phase D: Native Bedrock and Vertex Envelopes

Phase D integrates enterprise inference providers by implementing native HTTP signing (AWS SigV4) and GCP Application Default Credentials (ADC) token generation directly into the proxy.

### AWS Bedrock Integration
- **SigV4 Signing Pipeline**: Incoming requests to `/model/{model_id}/invoke` and streaming endpoints are compressed, then cryptographically signed over canonical requests using `aws-sigv4` [Cargo.toml:68-75](), [crates/headroom-proxy/src/bedrock/invoke.rs:133-142]().
- **EventStream Parsing**: Binary chunks returned by Bedrock are parsed using `crc32fast` validations before being translated back into standard SSE if requested [crates/headroom-proxy/Cargo.toml:50-58]().

### Google Vertex AI Integration
- **ADC Bearer Generation**: `GcpAdcTokenSource` manages lazy resolution and background refresh of GCP bearer tokens for Vertex `:rawPredict` requests [crates/headroom-proxy/src/proxy.rs:78-84]().

### Code Entity Map: Phase D
| Provider | Auth Mechanism | Code Entity | Role |
| :--- | :--- | :--- | :--- |
| **AWS Bedrock** | SigV4 Signing | `sign_request` | Signs transformed payloads before upstream dispatch [crates/headroom-proxy/src/bedrock/invoke.rs:53-53](). |
| **AWS Bedrock** | Credential Store | `bedrock_credentials` | Stores resolved IAM credentials in `AppState` [crates/headroom-proxy/src/proxy.rs:64-64](). |
| **Google Vertex** | ADC Token Source | `GcpAdcTokenSource` | Resolves GCP bearer tokens lazily for Vertex routes [crates/headroom-proxy/src/proxy.rs:134-136](). |

```mermaid
graph TD
    subgraph "AppState"
        BC["bedrock_credentials"]
        VTS["vertex_token_source"]
    end

    subgraph "Handlers"
        HI["handle_invoke"] --> SIG["aws-sigv4 Signer"]
        HIS["handle_invoke_streaming"] --> SIG
        VTX["Vertex Handlers"] --> ADC["GcpAdcTokenSource"]
    end

    BC --> SIG
    VTS --> ADC

    SIG --> UP_B["AWS Bedrock Upstream"]
    ADC --> UP_V["Google Vertex Upstream"]
```

Sources: [Cargo.toml:68-86](), [crates/headroom-proxy/src/proxy.rs:64-136](), [crates/headroom-proxy/src/bedrock/invoke.rs:53-142]()

---

# Page: Phase E–I: Cache Stabilization, Auth Policy, RTK, and Python Retirement

# Phase E–I: Cache Stabilization, Auth Policy, RTK, and Python Retirement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/headroom-core/benches/auth_mode.rs](crates/headroom-core/benches/auth_mode.rs)
- [crates/headroom-core/src/auth_mode.rs](crates/headroom-core/src/auth_mode.rs)
- [crates/headroom-core/tests/auth_mode.rs](crates/headroom-core/tests/auth_mode.rs)
- [headroom/providers/wrap_registry.py](headroom/providers/wrap_registry.py)
- [headroom/proxy/auth_mode.py](headroom/proxy/auth_mode.py)
- [headroom/proxy/body_forwarding.py](headroom/proxy/body_forwarding.py)
- [headroom/proxy/forwarded_headers.py](headroom/proxy/forwarded_headers.py)
- [headroom/proxy/forwarded_policy.py](headroom/proxy/forwarded_policy.py)
- [headroom/proxy/output_savings.py](headroom/proxy/output_savings.py)
- [headroom/proxy/output_savings_policy.py](headroom/proxy/output_savings_policy.py)
- [headroom/proxy/output_shaper.py](headroom/proxy/output_shaper.py)
- [headroom/proxy/output_steering.py](headroom/proxy/output_steering.py)
- [headroom/proxy/output_verbosity_policy.py](headroom/proxy/output_verbosity_policy.py)
- [headroom/proxy/persistent_metrics.py](headroom/proxy/persistent_metrics.py)
- [headroom/proxy/python_forwarder_mode_policy.py](headroom/proxy/python_forwarder_mode_policy.py)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [tests/gateway/test_output_steering.py](tests/gateway/test_output_steering.py)
- [tests/test_auth_mode.py](tests/test_auth_mode.py)
- [tests/test_cli/test_wrap_bob.py](tests/test_cli/test_wrap_bob.py)
- [tests/test_cli/test_wrap_registry.py](tests/test_cli/test_wrap_registry.py)
- [tests/test_codex_responses_passthrough_bytes.py](tests/test_codex_responses_passthrough_bytes.py)
- [tests/test_forwarded_headers.py](tests/test_forwarded_headers.py)
- [tests/test_forwarded_policy.py](tests/test_forwarded_policy.py)
- [tests/test_gemini_nonjson_status.py](tests/test_gemini_nonjson_status.py)
- [tests/test_gemini_prefix_freeze.py](tests/test_gemini_prefix_freeze.py)
- [tests/test_mid_turn_steering.py](tests/test_mid_turn_steering.py)
- [tests/test_openai_responses_output_shaper.py](tests/test_openai_responses_output_shaper.py)
- [tests/test_output_savings.py](tests/test_output_savings.py)
- [tests/test_output_savings_cli.py](tests/test_output_savings_cli.py)
- [tests/test_output_savings_policy.py](tests/test_output_savings_policy.py)
- [tests/test_output_shaper.py](tests/test_output_shaper.py)
- [tests/test_output_shaper_conversation_label.py](tests/test_output_shaper_conversation_label.py)
- [tests/test_output_shaper_responses.py](tests/test_output_shaper_responses.py)
- [tests/test_output_steering.py](tests/test_output_steering.py)
- [tests/test_output_verbosity_policy.py](tests/test_output_verbosity_policy.py)
- [tests/test_persistent_metrics.py](tests/test_persistent_metrics.py)
- [tests/test_persistent_metrics_integration.py](tests/test_persistent_metrics_integration.py)
- [tests/test_persistent_metrics_persistence.py](tests/test_persistent_metrics_persistence.py)
- [tests/test_proxy_byte_faithful_forwarding.py](tests/test_proxy_byte_faithful_forwarding.py)
- [tests/test_proxy_loopback_gating.py](tests/test_proxy_loopback_gating.py)
- [tests/test_python_forwarder_mode_policy.py](tests/test_python_forwarder_mode_policy.py)
- [tests/test_stats_output_reduction_gate.py](tests/test_stats_output_reduction_gate.py)
- [tests/test_thinking_signature_scope_live.py](tests/test_thinking_signature_scope_live.py)

</details>



This page covers the final five realignment phases of the Headroom architecture plan: cache stabilization (Phase E), auth-mode policy gates and proxy security (Phase F), RTK observability breadth and output shaping (Phase G), Python proxy retirement (Phase H), and test infrastructure (Phase I).

## Phase E: Cache Stabilization

Phase E focuses on eliminating cache bleeding—where non-functional changes in prompts (such as dynamic timestamps, random UUIDs, or shifting tool definitions) cause LLM providers to discard their key-value (KV) cache.

### Volatile Content Detection and Byte-Faithful Forwarding
The `CacheAligner` acts as a detector-only transform [headroom/transforms/cache_aligner.py:3-8](). It identifies volatile patterns that destabilize caches without mutating the underlying request bytes, preserving the byte-faithful forwarding invariant [headroom/transforms/cache_aligner.py:6-7](). 

To ensure unmutated request bodies never drift in formatting (which would otherwise invalidate prompt caches via JSON re-serialization differences), the proxy enforces strict byte-faithful forwarding:
*   Unmutated bodies are forwarded verbatim as raw client bytes [headroom/proxy/body_forwarding.py:6-7]().
*   Signed thinking blocks (Anthropic `thinking` and `redacted_thinking` tokens) bypass aggressive transforms and preserve their original signatures [headroom/proxy/body_forwarding.py:7-8]().
*   Mutated bodies are re-serialized once via a canonical JSON serializer (`serialize_body_canonical`) using compact separators and `ensure_ascii=False` [headroom/proxy/body_forwarding.py:56-81]().

```mermaid
graph TD
    subgraph "Natural Language Space"
    IN["Inbound Agent Request with Volatile UUID"]
    end

    subgraph "Code Entity Space"
    CB["headroom/proxy/body_forwarding.py::prepare_outbound_body_bytes()"]
    BM["headroom/proxy/body_forwarding.py::has_signed_thinking_blocks()"]
    SC["headroom/proxy/body_forwarding.py::serialize_body_canonical()"]
    OB["headroom/proxy/body_forwarding.py::OutboundBody"]
    
    IN --> CB
    CB --> BM
    BM -- "No Thinking / Unmutated" --> OB
    BM -- "Mutated Body" --> SC
    SC --> OB
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [headroom/proxy/body_forwarding.py:1-120](), [tests/test_proxy_byte_faithful_forwarding.py:1-45]()

### Rust-Based Cache Stabilization and Drift Detection
The Rust proxy core (`crates/headroom-proxy`) implements cache stabilization mechanisms inside `cache_stabilization` [crates/headroom-proxy/src/cache_stabilization/mod.rs:1-15]():
*   **Volatile Detector**: Scans inbound payloads for ISO 8601 timestamps, UUID v4s, and ephemeral tokens, emitting structured logs.
*   **Drift Detector**: Computes per-session SHA-256 fingerprints of hot zones (system prompts, tools, early turns) to log `cache_drift_observed`.
*   **Tool Definition Normalization**: Recursively sorts `tools[]` alphabetically by name and sorts object keys within `input_schema` to maintain stable byte representations across independent agent invocations [crates/headroom-proxy/src/cache_stabilization/mod.rs:37-44]().
*   **Sticky Beta Tracking**: Unions `anthropic-beta` and `openai-beta` headers across turns to prevent upstream cache eviction caused by transient client header drops [crates/headroom-proxy/src/cache_stabilization/mod.rs:58-65]().

Sources: [crates/headroom-proxy/src/cache_stabilization/mod.rs:1-78](), [headroom/proxy/body_forwarding.py:1-85]()

## Phase F: Auth-Mode Policy Gates

Phase F introduces centralized policy gating based on user authentication mode (`AuthMode`), alongside robust security controls for gateway forwarding and endpoint loopback isolation.

### Policy Tiering and Classification
Requests are classified into three tiers (`PAYG`, `OAuth`, `Subscription`) via `classify_auth_mode` [headroom/proxy/auth_mode.py:89-121](). This classification drives compression aggressiveness, TOIN participation, and header forwarding rules.

| Auth Mode | Live Zone Only | Volatile Threshold | Max Lossy Ratio | TOIN Read/Write |
| :--- | :--- | :--- | :--- | :--- |
| **PAYG** | `false` | 128 tokens | 0.45 | Read/Write |
| **OAuth** | `false` | 64 tokens | 0.35 | Read-Only |
| **Subscription** | `true` | 32 tokens | 0.25 | Read-Only |

### Trusted Gateway and Loopback Controls
To prevent header spoofing and unauthorized extraction of agent session data, Phase F incorporates strict perimeter security measures:
*   **Trusted Gateway CIDRs**: `X-Forwarded-For`, `X-Forwarded-Proto`, and `X-Forwarded-Host` are strictly ignored unless the connecting peer's IP address matches a configured CIDR allow-list (`HEADROOM_PROXY_TRUSTED_GATEWAY_CIDRS`) [headroom/proxy/forwarded_headers.py:1-51]().
*   **Loopback Guard**: State-mutating or content-leaking endpoints (such as `/transformations/feed`, `/cache/clear`, and `/v1/toin/patterns`) are strictly gated to the loopback interface using `require_loopback` checks to prevent exposure on `0.0.0.0` Docker bindings [tests/test_proxy_loopback_gating.py:1-39]().

```mermaid
graph TD
    subgraph "Natural Language Space"
    REQ["Incoming HTTP Request with Headers"]
    end

    subgraph "Code Entity Space"
    AM["headroom/proxy/auth_mode.py::classify_auth_mode()"]
    FH["headroom/proxy/forwarded_headers.py::trusted_forwarded_headers()"]
    LG["tests/test_proxy_loopback_gating.py::_loopback_client()"]
    CP["headroom/transforms/compression_policy.py::CompressionPolicy"]
    
    REQ --> AM
    REQ --> FH
    REQ --> LG
    AM -- "AuthMode" --> CP
    FH -- "Validated Peer IP" --> AM
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [headroom/proxy/auth_mode.py:1-125](), [headroom/proxy/forwarded_headers.py:1-55](), [tests/test_proxy_loopback_gating.py:1-45]()

## Phase G: RTK Observability Breadth and Output Shaping

Phase G expands Rust Token Killer (RTK) capabilities, integrating deterministic output verbosity steering, counterfactual output savings estimation, declarative wrap targets, and mid-turn streaming queues.

### Output Shaper and Verbosity Steering
The `OutputShaper` provides request-side levers to control model response verbosity without altering input compression parameters [headroom/proxy/output_shaper.py:1-38](). 
*   **Verbosity Steering**: Appends a byte-stable instruction block to the system prompt or developer messages (`apply_verbosity_steering`, `apply_openai_chat_verbosity_steering`, `apply_openai_responses_verbosity_steering`) [headroom/proxy/output_steering.py:16-135]().
*   **Effort Routing**: Dynamically scales down model thinking budgets or effort configuration values (`output_config.effort`) on mechanical agent turns (e.g., tool result continuations) [headroom/proxy/output_shaper.py:12-19]().
*   **Mid-Turn Streaming Queues**: Manages concurrent user follow-ups during active LLM token streams via session-scoped queues (`StreamingMixin`) [tests/test_mid_turn_steering.py:1-35]().

### Counterfactual Output Savings Estimation
Because output token savings are counterfactual (unshaped output token counts are never observed when shaping is active), `output_savings.py` implements an estimation framework using three tiers [headroom/proxy/output_savings.py:1-37]():
1.  **Estimated (Synthetic Control)**: Evaluates observed outputs against pre-computed per-stratum baselines managed by `BaselineModel` [headroom/proxy/output_savings.py:11-16]().
2.  **Measured (A/B Holdout)**: Uses conversation-stable assignment (`assign_arm`) to split traffic into treatment and control arms, preventing prompt cache invalidation mid-session [headroom/proxy/output_savings.py:18-26]().
3.  **Direct Waste**: Computes static n-gram overlap metrics (echo ratio) independently of counterfactual baselines [headroom/proxy/output_savings.py:28-31]().

Additionally, the declarative wrap target registry (`WRAP_TARGETS`) standardizes proxy injection for coding agents like Aider, Goose, OpenHands, and OpenClaude [headroom/providers/wrap_registry.py:1-70]().

Sources: [headroom/proxy/output_shaper.py:1-140](), [headroom/proxy/output_steering.py:1-135](), [headroom/proxy/output_savings.py:1-50](), [headroom/providers/wrap_registry.py:1-75](), [tests/test_mid_turn_steering.py:1-40]()

## Phase H: Python Proxy Retirement

Phase H marks the complete transition from the legacy Python proxy implementation to the high-performance Rust axum core (`crates/headroom-proxy`), supported by PyO3 bindings (`headroom-core`).

### The Rust Bridge and Verification
Python integration points now rely entirely on the PyO3 bridge exported by `headroom-core` [crates/headroom-core/src/lib.rs:1-15](). Build scripts and validation targets ensure that native extensions compile correctly without falling back to slow interpreted proxy logic [Makefile:50-70]().

Sources: [crates/headroom-core/src/lib.rs:1-25](), [Makefile:50-70]()

## Phase I: Test Infrastructure

Phase I solidifies the CI/CD test harness to prevent regressions in byte-faithful forwarding, auth-mode policy gating, and streaming proxy behaviors.

### CI Workflows and Network Diff Capture
*   **Path-Gated Rust Workflows**: GitHub Actions pipelines (`.github/workflows/rust.yml`) run `cargo test`, `cargo clippy`, and parity checks conditionally based on file changes.
*   **Network Diff Capture**: Automated regression tests compare proxy outputs against direct upstream provider calls using sidecar `mitmproxy` instances and containerized test harnesses (`.github/workflows/network-diff-capture.yml`) [tests/test_proxy_byte_faithful_forwarding.py:1-20]().

Sources: [.github/workflows/rust.yml:1-160](), [.github/workflows/network-diff-capture.yml:1-120](), [tests/test_proxy_byte_faithful_forwarding.py:1-25]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [.release-please-manifest.json](.release-please-manifest.json)
- [.releasemetadata](.releasemetadata)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/content/docs/proxy.mdx](docs/content/docs/proxy.mdx)
- [headroom/__init__.py](headroom/__init__.py)
- [headroom/cli/proxy.py](headroom/cli/proxy.py)
- [headroom/compress.py](headroom/compress.py)
- [headroom/config.py](headroom/config.py)
- [headroom/proxy/handlers/anthropic.py](headroom/proxy/handlers/anthropic.py)
- [headroom/proxy/handlers/gemini.py](headroom/proxy/handlers/gemini.py)
- [headroom/proxy/handlers/openai.py](headroom/proxy/handlers/openai.py)
- [headroom/proxy/handlers/streaming.py](headroom/proxy/handlers/streaming.py)
- [headroom/proxy/helpers.py](headroom/proxy/helpers.py)
- [headroom/proxy/models.py](headroom/proxy/models.py)
- [headroom/proxy/server.py](headroom/proxy/server.py)
- [headroom/transforms/content_detector.py](headroom/transforms/content_detector.py)
- [headroom/transforms/content_router.py](headroom/transforms/content_router.py)
- [headroom/transforms/pipeline.py](headroom/transforms/pipeline.py)
- [plugins/headroom-agent-hooks/.claude-plugin/plugin.json](plugins/headroom-agent-hooks/.claude-plugin/plugin.json)
- [plugins/headroom-agent-hooks/.github/plugin/plugin.json](plugins/headroom-agent-hooks/.github/plugin/plugin.json)
- [plugins/openclaw/package.json](plugins/openclaw/package.json)
- [plugins/opencode/package.json](plugins/opencode/package.json)
- [pyproject.toml](pyproject.toml)
- [sdk/typescript/package.json](sdk/typescript/package.json)
- [server.json](server.json)
- [tests/test_anthropic_pre_upstream_backpressure.py](tests/test_anthropic_pre_upstream_backpressure.py)
- [tests/test_cli_proxy_env.py](tests/test_cli_proxy_env.py)
- [tests/test_compress_api.py](tests/test_compress_api.py)
- [tests/test_compression_safety_rails.py](tests/test_compression_safety_rails.py)
- [tests/test_content_router_exclude_tools.py](tests/test_content_router_exclude_tools.py)
- [tests/test_gemini_ccr_continuation_usage.py](tests/test_gemini_ccr_continuation_usage.py)
- [tests/test_proxy/test_gemini_savings_profile.py](tests/test_proxy/test_gemini_savings_profile.py)
- [tests/test_transforms/test_content_router.py](tests/test_transforms/test_content_router.py)
- [tests/test_transforms_content_detection.py](tests/test_transforms_content_detection.py)
- [tests/test_transforms_content_router.py](tests/test_transforms_content_router.py)
- [uv.lock](uv.lock)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout Headroom. It serves as a technical reference for engineers to understand the mapping between conceptual optimization strategies and their implementation in the code.

## Core Optimization Concepts

### Live Zone
The "Live Zone" refers to the suffix of an LLM conversation—typically the latest user message and recent tool outputs—that has not yet been "frozen" into the provider's prefix cache [headroom/proxy/server.py:7-7](). In the current architecture, compression is primarily targeted at the Live Zone to avoid "cache bleeding" (invalidating the provider's KV cache by changing historical bytes) [headroom/proxy/handlers/anthropic.py:20-22]().

### Frozen Prefix
The stable, leading portion of a conversation history. Headroom's `CacheAligner` ensures that this prefix remains byte-faithful to maximize the hit rate of provider-side features like Anthropic's Prompt Caching or OpenAI's prefix caching [headroom/proxy/server.py:184-184]().

### CCR (Compress-Cache-Retrieve)
A reversible compression architecture. Instead of just deleting data, Headroom replaces large content (like tool outputs) with a short unique hash (a CCR marker). The original content is stored in a `CompressionStore` [headroom/proxy/server.py:71-72](). If the LLM needs the full data, it can call the `headroom_retrieve` tool, which is automatically injected into the request [headroom/proxy/server.py:72-76]().

### SmartCrusher
The primary algorithm for compressing structured JSON arrays. It uses relevance scoring to keep "interesting" items (errors, matches, unique entries) while aggressively sub-sampling repetitive or low-signal data [headroom/transforms/content_router.py:9-9](). It is implemented in both Python [headroom/transforms/content_router.py:9-9]() and high-performance Rust in `headroom-core`.

### Kompress
An ML-based compressor used for prose and plain text. It identifies and retains high-information tokens while removing redundant ones [headroom/transforms/content_router.py:12-13](). The model is auto-downloaded from HuggingFace (`chopratejas/kompress-v2-base`) on first use.

Sources: [headroom/proxy/server.py:7-184](), [headroom/proxy/handlers/anthropic.py:20-22](), [headroom/transforms/content_router.py:9-13]()

## System Architecture Mapping

The following diagram bridges the gap between natural language concepts and the specific classes/functions in the codebase.

**Diagram 1: Request Transformation Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IncomingLLMRequest"]
        B["OptimizationDecision"]
        C["CompressionPipeline"]
    end

    subgraph "CodeEntitySpace"
        A --> R["headroom.proxy.server"]
        R --> D["headroom.proxy.compression_decision.CompressionDecision"]
        D --> P["headroom.pipeline.TransformPipeline.apply()"]
        P --> CR["headroom.transforms.content_router.ContentRouter"]
        CR --> SC["headroom.transforms.content_router.CompressorRegistry"]
        CR --> K["headroom.transforms.kompress_compressor.KompressCompressor"]
    end
```
Sources: [headroom/proxy/server.py:1-22](), [headroom/transforms/content_router.py:74-80]()

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **AuthMode** | Classification of client credentials (PAYG, OAuth, Subscription). | [headroom/proxy/handlers/openai.py:103-107]() |
| **CacheAligner** | Ensures message blocks are ordered and formatted to match provider cache boundaries. | [headroom/proxy/server.py:184-184]() |
| **ContentRouter** | Multi-stage detector (Magika, Regex) that selects the best compressor for a block. | [headroom/transforms/content_router.py:1-33]() |
| **RTK** | Rust Token Killer: A tool for rewriting CLI output before it reaches the agent. | [headroom/cli/proxy.py:67-70]() |
| **TOIN** | Token Optimization Information Network: Telemetry for tracking compression efficacy. | [headroom/__init__.py:1-12]() |
| **Byte-Faithful** | The invariant that Headroom will not change a single byte of "frozen" content. | [headroom/proxy/handlers/anthropic.py:19-20]() |
| **RequestLog** | A dataclass representing the complete log of a single request, including tokens, latency, and transforms applied. | [headroom/proxy/server.py:180-185]() |
| **CacheEntry** | A dataclass representing a cached response entry, including body, headers, creation time, and TTL. | [headroom/proxy/server.py:185-188]() |
| **ProxyConfig** | A dataclass holding the entire configuration for the Headroom proxy server. | [headroom/proxy/models.py:158-160]() |

Sources: [headroom/proxy/handlers/openai.py:103-107](), [headroom/transforms/content_router.py:1-33](), [headroom/cli/proxy.py:67-70](), [headroom/__init__.py:1-12](), [headroom/proxy/server.py:180-188]()

## Data Flow: Proxy to Provider

This diagram illustrates how a request moves through the proxy's internal handlers to the upstream AI providers, bridging natural language requests to specific route registration and handler entities.

**Diagram 2: Provider Routing & Passthrough**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Req["UserLLMRequest"]
    end

    subgraph "CodeEntitySpace"
        Req --> App["headroom.proxy.server.FastAPI"]
        App --> Router["headroom.providers.proxy_routes.register_provider_routes()"]
        Router --> Anthropic["headroom.proxy.handlers.anthropic"]
        Router --> OpenAI["headroom.proxy.handlers.openai"]
        Router --> Gemini["headroom.proxy.handlers.gemini"]
    end

    Anthropic --> UpstreamAnthropic["AnthropicMessagesAPI"]
    OpenAI --> UpstreamOpenAI["OpenAICompletionAPI"]
    Gemini --> UpstreamGemini["GeminiAPI"]
```
Sources: [headroom/proxy/server.py:100-119](), [headroom/proxy/handlers/anthropic.py:1-4](), [headroom/proxy/handlers/openai.py:1-4]()

## Implementation Details

### Proxy Modes
Headroom operates in two primary modes via the `--mode` flag [headroom/cli/proxy.py:23-24]():
1. **Token Mode (`token`)**: Prioritizes maximum compression, even if it means rewriting parts of the history that might have been cached [headroom/proxy/modes.py:52]().
2. **Cache Mode (`cache`)**: Prioritizes prefix stability. It freezes prior turns to maximize the provider's KV cache hit rate, only compressing the "Live Zone" [headroom/proxy/modes.py:52]().

These are distinct from the SDK modes (`audit`, `optimize`, `simulate`) which apply to `HeadroomClient` usage [headroom/__init__.py:18-22]().

### Project Scoping
To prevent cross-project "leaks" (e.g., seeing code from Project A while working on Project B), Headroom uses project context resolvers. It resolves workspace keys based on headers (`x-headroom-project-id`), the current working directory, or system prompt hints [headroom/proxy/project_context.py:90]().

### Savings Tracking
Headroom persists cumulative savings and session statistics to local storage via the `SavingsTracker` [headroom/proxy/server.py:184-184](). This includes per-provider and per-model attribution [headroom/proxy/cost.py:130-135](), allowing the web dashboard and CLI analytics to display historical performance [headroom/proxy/server.py:88-88]().

Sources: [headroom/cli/proxy.py:23-24](), [headroom/proxy/modes.py:52](), [headroom/__init__.py:18-22](), [headroom/proxy/project_context.py:90](), [headroom/proxy/server.py:88-184](), [headroom/proxy/cost.py:130-135]()
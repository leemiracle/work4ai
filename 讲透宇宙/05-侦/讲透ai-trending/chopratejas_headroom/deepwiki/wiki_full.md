# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/content/docs/api-reference.mdx](docs/content/docs/api-reference.mdx)
- [docs/content/docs/ccr.mdx](docs/content/docs/ccr.mdx)
- [docs/content/docs/context-management.mdx](docs/content/docs/context-management.mdx)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/installation.mdx](docs/content/docs/installation.mdx)
- [docs/content/docs/memory.mdx](docs/content/docs/memory.mdx)
- [headroom/__init__.py](headroom/__init__.py)
- [headroom/cache/__init__.py](headroom/cache/__init__.py)
- [headroom/compress.py](headroom/compress.py)
- [headroom/models/__init__.py](headroom/models/__init__.py)
- [headroom/providers/__init__.py](headroom/providers/__init__.py)
- [headroom/telemetry/beacon.py](headroom/telemetry/beacon.py)
- [headroom/transforms/__init__.py](headroom/transforms/__init__.py)
- [llms.txt](llms.txt)
- [pyproject.toml](pyproject.toml)
- [sql/create_proxy_telemetry_v2.sql](sql/create_proxy_telemetry_v2.sql)
- [tests/test_compress_api.py](tests/test_compress_api.py)
- [tests/test_issue_746_tool_search.py](tests/test_issue_746_tool_search.py)
- [tests/test_openai_tool_search_deferral.py](tests/test_openai_tool_search_deferral.py)
- [uv.lock](uv.lock)

</details>



Headroom is a context optimization layer for LLM applications that reduces token usage by 50-90% through intelligent compression, caching, and context management. It operates as middleware between your application and LLM providers (OpenAI, Anthropic, Google, Bedrock, etc.), transforming message content to minimize tokens while preserving semantic meaning and ensuring reversible compression.

## Purpose and Scope

Every tool call, log line, DB read, RAG chunk, and file injected into a prompt contains significant boilerplate. Headroom strips this noise locally and losslessly.

**Core Value Proposition:**
- **Cost Reduction**: 50-90% token savings on real workloads [README.md:11-11](), [README.md:39-40]().
- **Zero Code Changes**: Works as a transparent proxy or drop-in wrapper for popular agents like Claude Code, Cursor, and Codex [README.md:49-50]().
- **Reversible Compression**: LLMs can retrieve original data via CCR (Compress-Cache-Retrieve) [README.md:55-55]().
- **Accuracy Preserving**: Designed for agentic workflows with zero accuracy loss [headroom/__init__.py:10-10]().
- **Output Token Reduction**: Trims ceremony, restated code, and deep "thinking" in model responses [README.md:54-54]().

Sources: [pyproject.toml:5-8](), [README.md:1-55](), [headroom/__init__.py:1-10]()

---

## System Architecture

Headroom consists of several layers ranging from user-facing integrations to high-performance Rust-backed compression engines.

### System Components and Code Entities
The following diagram bridges the high-level architecture to specific code entities within the repository.

```mermaid
graph TB
    subgraph "Entry Layer [Natural Language Space]"
        CLI["CLI: headroom.cli.main"]
        SDK["SDK: HeadroomClient"]
        Proxy["Proxy: headroom.proxy.server"]
        MCP["MCP Server: headroom_mcp"]
    end
    
    subgraph "Orchestration [Code Entity Space]"
        Pipeline["TransformPipeline<br/>headroom.transforms.pipeline.TransformPipeline"]
        Router["ContentRouter<br/>headroom.transforms.content_router.ContentRouter"]
    end
    
    subgraph "Compression Engines [Rust & Python]"
        SmartCrusher["SmartCrusher (Rust-backed)<br/>headroom.transforms.smart_crusher.SmartCrusher"]
        Kompress["Kompress (ML-based)<br/>headroom.transforms.kompress"]
        CodeAware["CodeAwareCompressor<br/>headroom.transforms.code_compressor.CodeAwareCompressor"]
        SearchCompressor["SearchCompressor<br/>headroom.transforms.search_compressor.SearchCompressor"]
        LogCompressor["LogCompressor<br/>headroom.transforms.log_compressor.LogCompressor"]
        ImageCompressor["ImageCompressor<br/>headroom.image.compressor.ImageCompressor"]
    end
    
    subgraph "Memory & Learning"
        CCRStore["CompressionCache<br/>headroom.cache.compression_cache.CompressionCache"]
        TOIN["ToolIntelligenceNetwork<br/>headroom.toin"]
        Memory["HierarchicalMemory<br/>headroom.memory.hierarchical.HierarchicalMemory"]
    end
    
    subgraph "Provider Layer"
        OpenAI["OpenAIProvider<br/>headroom.providers.openai.OpenAIProvider"]
        Anthropic["AnthropicProvider<br/>headroom.providers.anthropic.AnthropicProvider"]
        LiteLLM["LiteLLMProvider<br/>headroom.providers.litellm.LiteLLMProvider"]
        Google["GoogleProvider<br/>headroom.providers.google.GoogleProvider"]
    end
    
    CLI --> Pipeline
    SDK --> Pipeline
    Proxy --> Pipeline
    MCP --> Pipeline
    
    Pipeline --> Router
    Router --> SmartCrusher
    Router --> Kompress
    Router --> CodeAware
    Router --> SearchCompressor
    Router --> LogCompressor
    Router --> ImageCompressor
    
    SmartCrusher -.-> CCRStore
    SmartCrusher -.-> TOIN
    
    Pipeline --> OpenAI
    Pipeline --> Anthropic
    Pipeline --> LiteLLM
    Pipeline --> Google
    
    Memory -- manages --> CCRStore
    Memory -- manages --> TOIN
```

Sources: [headroom/__init__.py:126-191](), [headroom/transforms/__init__.py:72-119](), [headroom/providers/__init__.py:45-68](), [README.md:64-73](), [pyproject.toml:66-79]()

---

## Integration Modes

Headroom supports multiple integration modes to fit different developer workflows:

| Mode | Implementation | Best For |
| :--- | :--- | :--- |
| **Transparent Proxy** | `headroom proxy` | Existing CLI tools (Claude Code, Aider, Cursor) [README.md:49-49]() |
| **Direct SDK** | `HeadroomClient` | Custom Python/TS applications [headroom/__init__.py:18-30]() |
| **One-Function API** | `headroom.compress.compress` | Stateless, low-config compression [headroom/compress.py:162-201]() |
| **Framework Wrappers** | `HeadroomAgnoModel` | Agno agentic workflows [pyproject.toml:109-109]() |
| **MCP Server** | `headroom_mcp` | MCP-compatible clients like Cursor or Claude [README.md:51-51]() |
| **Agent Wrap** | `headroom wrap <agent>` | One-command wrapping for specific agents [README.md:50-50]() |

### Proxy Data Flow
When running as a proxy, Headroom intercepts LLM requests, applies the `TransformPipeline`, and forwards optimized payloads to the provider.

```mermaid
sequenceDiagram
    participant Agent as "Agent (e.g. Claude Code)"
    participant Proxy as "headroom.proxy.server"
    participant Pipeline as "TransformPipeline"
    participant LLM as "LLM Provider (Anthropic/OpenAI)"

    Agent->>Proxy: POST /v1/chat/completions (Full Context)
    Proxy->>Pipeline: apply(messages)
    Pipeline->>Pipeline: Route & Compress
    Pipeline-->>Proxy: Optimized Messages
    Proxy->>LLM: POST /v1/chat/completions (Compressed)
    LLM-->>Proxy: Response
    Proxy-->>Agent: Response
```

Sources: [README.md:49-51](), [headroom/__init__.py:128-128](), [headroom/compress.py:162-201]()

---

## The Transform Pipeline

The `TransformPipeline` is the central orchestration engine. It executes transforms in a specific, deterministic order to maximize both compression and cache stability.

1.  **CacheAligner**: Normalizes prefixes (e.g., dates, UUIDs) in messages to maximize provider-level cache hits [headroom/__init__.py:127-127]().
2.  **ContentRouter**: Analyzes message content (JSON, Code, Logs, Text, Images) and routes each segment to the most efficient compressor [README.md:79-79]().
3.  **Specialized Compressors**:
    *   **SmartCrusher**: A Rust-backed engine that uses statistical analysis to compress JSON arrays while preserving errors and anomalies [headroom/__init__.py:126-126]().
    *   **Kompress**: An ML-based text compressor (ModernBERT) fine-tuned for agentic traces [README.md:70-70](), [pyproject.toml:98-109]().
    *   **CodeAwareCompressor**: Uses AST-aware slicing via `tree-sitter` to shrink source code [pyproject.toml:94-97](), [headroom/transforms/__init__.py:103-105]().
    *   **ImageCompressor**: Optimizes image tokens using ML-based routing and OCR [pyproject.toml:149-163]().
4.  **Intelligent Context Management**: Enforces token limits and rolling window management for long conversations [headroom/__init__.py:9-9]().

Sources: [headroom/__init__.py:126-128](), [README.md:79-82](), [pyproject.toml:48-62](), [headroom/transforms/__init__.py:72-119]()

---

## CCR: Compress-Cache-Retrieve

Compression in Headroom is not just "deletion." The **CCR (Compress-Cache-Retrieve)** system ensures that if an LLM needs the original, uncompressed data, it can retrieve it.

*   **CompressionCache**: A local cache that stores original content for retrieval [headroom/cache/__init__.py:90-90]().
*   **Retrieval Markers**: Headroom injects a tool definition (`headroom_retrieve`) into the system prompt, allowing the model to call back for original bytes [README.md:55-55]().
*   **Reversibility**: Originals are cached locally so the model can ask for them whenever needed [README.md:82-82]().

Sources: [README.md:55-55](), [README.md:82-82](), [headroom/cache/__init__.py:90-90]()

---

## Performance & Observability

Headroom is designed for high-performance agentic workflows:
*   **Latency**: Core compression adds minimal overhead to the request path [README.md:11-11]().
*   **Local-First**: Execution happens locally; your data stays on your machine [README.md:65-65]().
*   **Telemetry**: Headroom collects only local, aggregate telemetry (tokens saved, ratios) for the `/stats` endpoint. **Nothing is sent to Headroom Labs** unless explicitly configured via OTel [headroom/telemetry/beacon.py:1-12]().
*   **Dashboard**: A live savings dashboard is available to monitor performance when the proxy is running [README.md:102-102]().

Sources: [README.md:11-11](), [headroom/telemetry/beacon.py:1-12](), [README.md:102-102]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/content/docs/api-reference.mdx](docs/content/docs/api-reference.mdx)
- [docs/content/docs/ccr.mdx](docs/content/docs/ccr.mdx)
- [docs/content/docs/context-management.mdx](docs/content/docs/context-management.mdx)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/installation.mdx](docs/content/docs/installation.mdx)
- [docs/content/docs/memory.mdx](docs/content/docs/memory.mdx)
- [headroom/__init__.py](headroom/__init__.py)
- [headroom/_version.py](headroom/_version.py)
- [headroom/cache/__init__.py](headroom/cache/__init__.py)
- [headroom/cli/doctor.py](headroom/cli/doctor.py)
- [headroom/compress.py](headroom/compress.py)
- [headroom/models/__init__.py](headroom/models/__init__.py)
- [headroom/observability/metrics.py](headroom/observability/metrics.py)
- [headroom/providers/__init__.py](headroom/providers/__init__.py)
- [headroom/telemetry/beacon.py](headroom/telemetry/beacon.py)
- [headroom/transforms/__init__.py](headroom/transforms/__init__.py)
- [llms.txt](llms.txt)
- [pyproject.toml](pyproject.toml)
- [sql/create_proxy_telemetry_v2.sql](sql/create_proxy_telemetry_v2.sql)
- [tests/test_cli_doctor.py](tests/test_cli_doctor.py)
- [tests/test_compress_api.py](tests/test_compress_api.py)
- [tests/test_docker_compose_persistence.py](tests/test_docker_compose_persistence.py)
- [tests/test_issue_746_tool_search.py](tests/test_issue_746_tool_search.py)
- [tests/test_openai_tool_search_deferral.py](tests/test_openai_tool_search_deferral.py)
- [tests/test_package_init_lazy.py](tests/test_package_init_lazy.py)
- [tests/test_proxy_healthchecks.py](tests/test_proxy_healthchecks.py)
- [uv.lock](uv.lock)

</details>



This page guides you through initial setup, installation options, and basic usage patterns for Headroom. Headroom acts as a context optimization layer that sits between your LLM application and the provider, reducing costs by 50-90% through intelligent compression and cache management [[pyproject.toml:8](), [headroom/__init__.py:2-4]()].

For detailed installation instructions including optional extras, see [Installation & Dependencies](#2.1). For a comprehensive comparison of integration modes and decision criteria, see [Integration Modes](#2.2).

---

## Installation Overview

Headroom is distributed via PyPI as `headroom-ai` [[pyproject.toml:6-7]()] and via npm as `headroom-ai` [[README.md:92]()]. It requires **Python 3.10+** [[pyproject.toml:11]()].

### Quick Start: Coding Agents
You can wrap popular coding agents with a single command to immediately benefit from compression. The `headroom` CLI is provided by the Python package [[README.md:107]()]:

```bash
# Recommended: Install CLI via uv
uv tool install "headroom-ai[all]"

headroom wrap claude      # Claude Code
headroom wrap cursor      # Cursor
headroom wrap aider       # Aider
headroom wrap codex       # Codex
```
Sources: [README.md:89-105](), [docs/content/docs/installation.mdx:10-12]()

### Installation Profiles
Headroom uses optional dependencies ("extras") to keep the core package lightweight [[pyproject.toml:48-62]()]. Common profiles include:

| Profile | Command | Purpose |
| :--- | :--- | :--- |
| `proxy` | `pip install "headroom-ai[proxy]"` | Proxy server, MCP tools, HTTP API [[pyproject.toml:66-79]()] |
| `ml` | `pip install "headroom-ai[ml]"` | Kompress (ModernBERT) text compression [[pyproject.toml:101-109]()] |
| `code` | `pip install "headroom-ai[code]"` | AST-based code compression (tree-sitter) [[pyproject.toml:94-97]()] |
| `memory` | `pip install "headroom-ai[memory]"` | Persistent memory (sqlite-vec) [[pyproject.toml:115-118]()] |
| `relevance` | `pip install "headroom-ai[relevance]"` | `fastembed`-based relevance scoring [[pyproject.toml:145-148]()] |
| `agno` | `pip install "headroom-ai[agno]"` | Agno agent framework integration [[docs/content/docs/installation.mdx:55]()] |
| `all` | `pip install "headroom-ai[all]"` | Installs most optional dependencies [[README.md:90]()] |

**Sources:** [pyproject.toml:64-150](), [docs/content/docs/installation.mdx:41-58]()

---

## Integration Entry Points

Headroom provides multiple entry points to accommodate different application architectures. All entry points converge on the `TransformPipeline` to perform optimization [[headroom/__init__.py:128](), [headroom/__init__.py:188]()].

### Diagram: Natural Language Space to Code Entity Space (Entry Points)

```mermaid
graph TB
    subgraph "User-Application-Space"
        UserApp["LLM Application<br/>(Python/TS)"]
        CLI_User["CLI User<br/>(Terminal)"]
    end

    subgraph "Headroom-Entry-Points"
        Proxy["'headroom proxy'<br/>[headroom.proxy.server:create_app]"]
        SDK_Client["Python SDK<br/>[headroom.client:HeadroomClient]"]
        Agno_Wrapper["Agno Wrapper<br/>[headroom.integrations.agno:HeadroomAgnoModel]"]
        Simple_API["One-function API<br/>[headroom.compress:compress]"]
        TS_SDK["TypeScript SDK<br/>headroom-ai npm package"]
    end

    subgraph "Core-Orchestration"
        Pipeline["Transform Pipeline<br/>[headroom.transforms.pipeline:TransformPipeline]"]
    end

    CLI_User --> Proxy
    UserApp --> SDK_Client
    UserApp --> Agno_Wrapper
    UserApp --> Simple_API
    UserApp --> TS_SDK

    Proxy --> Pipeline
    SDK_Client --> Pipeline
    Agno_Wrapper --> Pipeline
    Simple_API --> Pipeline
    TS_SDK --> Proxy
```
**Sources:** [headroom/__init__.py:91-191](), [headroom/compress.py:162-170](), [headroom/proxy/server.py:11](), [README.md:57-77]()

---

## Basic Usage Patterns

### 1. Simple Function Call
For one-off compression of message lists without state management [[headroom/compress.py:1-13]()]:
```python
from headroom import compress

result = compress(messages, model="claude-sonnet-4-5-20250929")
print(f"Saved {result.tokens_saved} tokens")
# result.messages contains the optimized content
```
**Sources:** [headroom/compress.py:5-10](), [headroom/compress.py:162-170]()

### 2. HeadroomClient (SDK)
The `HeadroomClient` provides a stateful wrapper around LLM clients, supporting simulation and statistics tracking [[headroom/__init__.py:18-34]()].
```python
from headroom import HeadroomClient, OpenAIProvider
from openai import OpenAI

client = HeadroomClient(
    original_client=OpenAI(),
    provider=OpenAIProvider(),
    default_mode="optimize"
)

# Use exactly like the original client
response = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "..."}]
)
```
**Sources:** [headroom/__init__.py:14-35]()

### 3. Transparent Proxy
Run Headroom as a local proxy to optimize traffic from any language or tool without code changes [[README.md:49](), [README.md:96]()].
```bash
headroom proxy --port 8787
# In your app:
export ANTHROPIC_BASE_URL=http://localhost:8787
```
**Sources:** [README.md:49](), [README.md:96]()

---

## The Optimization Lifecycle

When a request enters Headroom, it passes through the `TransformPipeline`. The `ContentRouter` detects the payload type and selects specialized compressors [[README.md:79-82]()].

### Diagram: Context Optimization Pipeline

```mermaid
sequenceDiagram
    participant App as "LLM Application"
    participant HP as "Headroom Proxy<br/>[headroom.proxy.server:ProxyConfig]"
    participant TP as "Transform Pipeline<br/>[headroom.transforms.pipeline:TransformPipeline]"
    participant CR as "Content Router<br/>[headroom.transforms.content_router:ContentRouter]"
    participant SC as "SmartCrusher<br/>[headroom.transforms.smart_crusher:SmartCrusher]"
    participant LLM as "LLM Provider API"

    App->>HP: POST /v1/chat/completions
    HP->>TP: apply_transforms(messages)
    TP->>CR: route_content(blocks)
    CR->>SC: compress(json_data)
    SC-->>CR: compacted_json
    CR-->>TP: optimized_blocks
    TP-->>HP: compressed_messages
    HP->>LLM: Forward Optimized Request
    LLM-->>HP: Response
    HP-->>App: Response + Savings Metadata
```
**Sources:** [headroom/__init__.py:128](), [headroom/transforms/__init__.py:135](), [headroom/transforms/__init__.py:195](), [README.md:57-77]()

---

## Deployment & Health

Headroom includes a `doctor` command to verify that your environment and routing are correctly configured [[headroom/cli/doctor.py:1-10]()]. For containerized environments, a `Dockerfile` and `docker-compose.yml` are provided for persistent deployments [[Dockerfile:1-54](), [docker-compose.yml:1-30]()].

### Diagram: Persistent Deployment Runtime

```mermaid
graph LR
    subgraph "Host-OS"
        Wrapper["'headroom' binary<br/>[headroom.cli.main:main]"]
        ConfigDir["Config Directory<br/>~/.headroom/config"]
        WorkspaceDir["Workspace Directory<br/>~/.headroom"]
    end

    subgraph "Runtime-Container"
        ProxyProc["Headroom Proxy<br/>[headroom.proxy.server:create_app]"]
        CoreLib["Rust Core<br/>[headroom._core]"]
    end

    Wrapper -- "Starts" --> ProxyProc
    ProxyProc -- "Uses" --> CoreLib
    ProxyProc -- "Reads" --> ConfigDir
    ProxyProc -- "Writes" --> WorkspaceDir
```
**Sources:** [headroom/cli/main.py:36](), [headroom/cli/doctor.py:25-29](), [docker-compose.yml:8-20](), [Dockerfile:141-142]()

---

## Next Steps

- **Installation & Dependencies**: Learn about `HEADROOM_TELEMETRY` opt-outs and specific package extras [[headroom/telemetry/beacon.py:22-36](), [pyproject.toml:64-150]()]. See [Installation & Dependencies](#2.1).
- **Integration Modes**: Deep dive into choosing between the Proxy, SDK, or framework-specific wrappers [[headroom/compress.py:16-55](), [README.md:46-55]()]. See [Integration Modes](#2.2).
- **Architecture**: Understand how `SmartCrusher` and `CCR` (Compress-Cache-Retrieve) preserve accuracy [[README.md:79-84](), [headroom/__init__.py:126-128]()]. See [Core Architecture](#3).

**Sources:** [headroom/telemetry/beacon.py:1-12](), [headroom/compress.py:1-55](), [README.md:46-85]()

---

# Page: Installation & Dependencies

# Installation & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.release-please-config.json](.release-please-config.json)
- [Dockerfile](Dockerfile)
- [crates/headroom-py/Cargo.toml](crates/headroom-py/Cargo.toml)
- [docker-bake.hcl](docker-bake.hcl)
- [docker-compose.yml](docker-compose.yml)
- [docs/content/docs/releases.mdx](docs/content/docs/releases.mdx)
- [headroom/__init__.py](headroom/__init__.py)
- [headroom/_version.py](headroom/_version.py)
- [headroom/cache/__init__.py](headroom/cache/__init__.py)
- [headroom/cli/doctor.py](headroom/cli/doctor.py)
- [headroom/compress.py](headroom/compress.py)
- [headroom/models/__init__.py](headroom/models/__init__.py)
- [headroom/observability/metrics.py](headroom/observability/metrics.py)
- [headroom/providers/__init__.py](headroom/providers/__init__.py)
- [headroom/release_version.py](headroom/release_version.py)
- [headroom/telemetry/beacon.py](headroom/telemetry/beacon.py)
- [headroom/transforms/__init__.py](headroom/transforms/__init__.py)
- [pyproject.toml](pyproject.toml)
- [scripts/changelog-gen.py](scripts/changelog-gen.py)
- [scripts/tests/test_changelog_gen.py](scripts/tests/test_changelog_gen.py)
- [sql/create_proxy_telemetry_v2.sql](sql/create_proxy_telemetry_v2.sql)
- [tests/test_cli_doctor.py](tests/test_cli_doctor.py)
- [tests/test_compress_api.py](tests/test_compress_api.py)
- [tests/test_docker_compose_persistence.py](tests/test_docker_compose_persistence.py)
- [tests/test_install/test_paths.py](tests/test_install/test_paths.py)
- [tests/test_issue_746_tool_search.py](tests/test_issue_746_tool_search.py)
- [tests/test_openai_tool_search_deferral.py](tests/test_openai_tool_search_deferral.py)
- [tests/test_package_init_lazy.py](tests/test_package_init_lazy.py)
- [tests/test_proxy_healthchecks.py](tests/test_proxy_healthchecks.py)
- [tests/test_release_version.py](tests/test_release_version.py)
- [tests/test_release_workflows.py](tests/test_release_workflows.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document covers the installation process for Headroom, including core dependencies, optional extras, Python version requirements, and initial configuration. Headroom is designed as a modular system where core compression logic (SmartCrusher, CCR, TOIN) is lightweight, while heavy ML-based compressors and framework integrations are available as optional extras.

---

## Python Version Requirements

Headroom requires Python 3.10 or higher [pyproject.toml:11](). This requirement is enforced to leverage modern language features such as structural pattern matching and improved typing annotations.

| Version | Status | Notes |
|---------|--------|-------|
| 3.10 | ✅ Supported | Minimum required version [pyproject.toml:11]() |
| 3.11 | ✅ Supported | Tested in CI [pyproject.toml:40]() |
| 3.12 | ✅ Supported | Primary development version [pyproject.toml:41]() |
| 3.13 | ✅ Supported | Tested in CI [pyproject.toml:42]() |
| 3.14 | ⚠️ Experimental | Core logic supported; `litellm` dependencies lazily excluded via markers [pyproject.toml:52-56]() |

Sources: [pyproject.toml:11](), [pyproject.toml:39-43](), [pyproject.toml:52-56]()

---

## Package Installation

### Basic Installation
The core package provides the `compress()` function [headroom/compress.py:162](), `SmartCrusher`, `CCR`, and `TOIN`. It is designed to be lightweight with minimal dependencies [pyproject.toml:48-49]().

```bash
pip install headroom-ai
```

### Optional Extras
Headroom uses optional dependency groups to keep the base installation lean. These extras are defined in `pyproject.toml` [pyproject.toml:64]().

| Extra | Purpose | Key Dependencies | Install Command |
|-------|---------|------------------|-----------------|
| `proxy` | Proxy server, MCP tools, HTTP API | `fastapi`, `uvicorn`, `httpx`, `mcp`, `magika`, `onnxruntime` | `pip install "headroom-ai[proxy]"` [pyproject.toml:66-79]() |
| `proxy-prod` | Production ASGI/WSGI server | `headroom-ai[proxy]`, `gunicorn` (Unix-only) | `pip install "headroom-ai[proxy-prod]"` [pyproject.toml:84-87]() |
| `code` | AST-aware code compression | `tree-sitter-language-pack`, `tree-sitter` | `pip install "headroom-ai[code]"` [pyproject.toml:94-97]() |
| `ml` | ModernBERT ML text compression | `torch`, `transformers`, `huggingface-hub` | `pip install "headroom-ai[ml]"` [pyproject.toml:101-109]() |
| `memory` | Persistent hierarchical memory | `sqlite-vec`, `sentence-transformers` | `pip install "headroom-ai[memory]"` [pyproject.toml:115-118]() |
| `vector` | HNSW vector backend (needs C++) | `hnswlib` | `pip install "headroom-ai[vector]"` [pyproject.toml:123-125]() |
| `relevance` | fastembed relevance scoring | `fastembed`, `numpy` | `pip install "headroom-ai[relevance]"` [pyproject.toml:145-148]() |
| `image` | Image optimization + OCR | `pillow`, `sentencepiece`, `onnxruntime` | `pip install "headroom-ai[image]"` [pyproject.toml:162-164]() |
| `agno` | Agno agent integration | `agno` | `pip install "headroom-ai[agno]"` [uv.lock:58-60]() |

Sources: [pyproject.toml:64-165](), [uv.lock:58-60]()

---

## Core Dependencies

The following libraries form the backbone of the optimization engine and are installed by default:

| Dependency | Role | Implementation Detail |
|------------|------|-----------------------|
| `tiktoken` | Tokenization | Primary tokenizer for all compressors [pyproject.toml:50]() |
| `pydantic` | Data Models | Powers configuration and data validation [pyproject.toml:51]() |
| `litellm` | Model Registry | Provides pricing and context limits (lazily imported) [pyproject.toml:56]() |
| `click` | CLI Framework | Entry point for the `headroom` command [pyproject.toml:57]() |
| `rich` | Terminal UI | Powers progress bars and formatted CLI logs [pyproject.toml:58]() |
| `ast-grep-cli` | Code Slicing | Binary for AST-aware code compression [pyproject.toml:60]() |

Sources: [pyproject.toml:48-62]()

---

## TypeScript SDK Installation

The TypeScript SDK is published as `headroom-ai` on npm and requires Node.js 20+ for development [sdk/typescript/package.json:13]().

```bash
npm install headroom-ai
```

The SDK provides the `HeadroomClient` for interacting with a running Headroom proxy or direct compression via the `compress()` function in the Node environment.

Sources: [.github/workflows/release.yml:13](), [.github/workflows/release.yml:141]()

---

## Docker Installation

Pre-built multi-arch Docker images (linux/amd64 and linux/arm64) are available on GitHub Container Registry [docker.yml:63-64]().

```bash
docker pull ghcr.io/chopratejas/headroom:latest
docker run -p 8787:8787 ghcr.io/chopratejas/headroom:latest
```

### Image Variants
| Variant | Target | Description |
|---|---|---|
| `latest` | `runtime` | Default Python-slim based image [docker.yml:54]() |
| `code` | `runtime-code` | Includes tree-sitter for source code optimization [docker.yml:56]() |
| `slim` | `runtime-slim` | Minimal Distroless image [docker.yml:58]() |
| `nonroot` | `runtime-nonroot` | Runs as a non-privileged user [docker.yml:55]() |

Sources: [Dockerfile:156-182](), [docker.yml:53-61]()

---

## Architecture: Build & Deployment

Headroom uses a single-wheel architecture where the Rust core (`headroom-core`) is built and linked during the Python package installation process via `maturin` [Dockerfile:30-33]().

### Build and Smoke Test Pipeline
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Dev["Developer"]
        CI["CI/CD Pipeline"]
    end

    subgraph "Code_Entity_Space"
        Maturin["maturin (build-backend)"]
        HCore["headroom._core (Rust Extension)"]
        SmokeTest["smoke-import-wheels (GHA Job)"]
        Verify["headroom._core.SmartCrusher"]
    end

    Dev -->|"pip install"| Maturin
    Maturin -->|"compiles"| HCore
    CI --> SmokeTest
    SmokeTest -->|"python -c import"| Verify
```
Sources: [pyproject.toml:1-3](), [Dockerfile:141-142](), [.github/workflows/release.yml:68]()

---

## Configuration & Environment

Headroom is configured via environment variables.

### Key Environment Variables
| Variable | Purpose | Default |
|----------|---------|---------|
| `HEADROOM_TELEMETRY` | Opt-in to local aggregate stats | `off` [headroom/telemetry/beacon.py:25-36]() |
| `HEADROOM_TELEMETRY_WARN` | Suppress startup/wrap notices | `on` [headroom/telemetry/beacon.py:46]() |
| `HEADROOM_HOST` | Proxy bind address | `0.0.0.0` (Docker) [Dockerfile:184]() |
| `PYTHONUNBUFFERED` | Stream logs immediately | `1` [Dockerfile:185]() |

Sources: [headroom/telemetry/beacon.py:18-47](), [Dockerfile:184-185]()

### Local Telemetry Opt-in
Headroom collects local aggregate telemetry (tokens saved, ratios) for the `/stats` endpoint. **Nothing is sent to external servers** [headroom/telemetry/beacon.py:5-6]().

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        User["User Environment"]
    end

    subgraph "Code_Entity_Space"
        EnvVar["HEADROOM_TELEMETRY"]
        Predicate["headroom.telemetry.beacon.is_telemetry_enabled"]
        Stats["/stats Endpoint"]
    end

    User --> EnvVar
    EnvVar --> Predicate
    Predicate -->|"if true"| Stats
```
Sources: [headroom/telemetry/beacon.py:22-36]()

---

## Dependency Management Invariants

The build pipeline enforces a critical invariant: **No system OpenSSL dependency**. The Rust core and all transitive HTTP/TLS consumers are switched to `rustls` to ensure wheels are portable across Linux distributions without requiring system libraries like `openssl-sys` [tests/test_release_workflows.py:81-97]().

Sources: [tests/test_release_workflows.py:81-104](), [Dockerfile:16-18]()

---

# Page: Integration Modes

# Integration Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/content/docs/api-reference.mdx](docs/content/docs/api-reference.mdx)
- [docs/content/docs/ccr.mdx](docs/content/docs/ccr.mdx)
- [docs/content/docs/context-management.mdx](docs/content/docs/context-management.mdx)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/installation.mdx](docs/content/docs/installation.mdx)
- [docs/content/docs/memory.mdx](docs/content/docs/memory.mdx)
- [headroom/__init__.py](headroom/__init__.py)
- [headroom/cache/__init__.py](headroom/cache/__init__.py)
- [headroom/compress.py](headroom/compress.py)
- [headroom/compression/handlers/code_handler.py](headroom/compression/handlers/code_handler.py)
- [headroom/compression/handlers/json_handler.py](headroom/compression/handlers/json_handler.py)
- [headroom/integrations/langchain/chat_model.py](headroom/integrations/langchain/chat_model.py)
- [headroom/integrations/langchain/memory.py](headroom/integrations/langchain/memory.py)
- [headroom/models/__init__.py](headroom/models/__init__.py)
- [headroom/providers/__init__.py](headroom/providers/__init__.py)
- [headroom/telemetry/beacon.py](headroom/telemetry/beacon.py)
- [headroom/transforms/__init__.py](headroom/transforms/__init__.py)
- [headroom/transforms/code_compressor.py](headroom/transforms/code_compressor.py)
- [llms.txt](llms.txt)
- [pyproject.toml](pyproject.toml)
- [sql/create_proxy_telemetry_v2.sql](sql/create_proxy_telemetry_v2.sql)
- [tests/test_code_aware_regressions.py](tests/test_code_aware_regressions.py)
- [tests/test_compress_api.py](tests/test_compress_api.py)
- [tests/test_compression/test_code_handler.py](tests/test_compression/test_code_handler.py)
- [tests/test_compression/test_json_handler.py](tests/test_compression/test_json_handler.py)
- [tests/test_integrations/langchain/test_chat_model.py](tests/test_integrations/langchain/test_chat_model.py)
- [tests/test_integrations/langchain/test_langchain_live.py](tests/test_integrations/langchain/test_langchain_live.py)
- [tests/test_issue_746_tool_search.py](tests/test_issue_746_tool_search.py)
- [tests/test_openai_tool_search_deferral.py](tests/test_openai_tool_search_deferral.py)
- [tests/test_transforms/test_code_compressor.py](tests/test_transforms/test_code_compressor.py)
- [tests/test_transforms/test_code_compressor_cjk.py](tests/test_transforms/test_code_compressor_cjk.py)
- [uv.lock](uv.lock)

</details>



This page describes the four primary integration approaches for incorporating Headroom into your LLM application: **Transparent Proxy**, **Direct SDK Usage**, **LangChain Integration**, and **Agno Integration**. Each mode offers different trade-offs between ease of integration, configuration granularity, and framework compatibility.

## Integration Mode Comparison

The following table summarizes the key characteristics of each integration mode:

| Aspect | Proxy Mode | Direct SDK | LangChain | Agno |
|--------|-----------|------------|-----------|------|
| **Code Changes** | None | Moderate | Minimal | Minimal |
| **Entry Point** | CLI: `headroom proxy` | `compress()` / `HeadroomClient` | `HeadroomChatModel` | `HeadroomAgnoModel` |
| **Configuration** | CLI flags / env vars | `CompressConfig` / `HeadroomConfig` | `HeadroomConfig` | `HeadroomConfig` |
| **Middleware Features**| Yes (caching, rate limiting, budgets) | No | No | No |
| **Framework Dependency**| None | None | LangChain | Agno |
| **Observability** | Built-in stats & dashboard | `CompressResult` metadata | Callbacks | Hooks |
| **Streaming** | Yes | Yes | Yes | Yes |

Sources: [README.md:46-55](), [headroom/compress.py:78-160](), [pyproject.toml:66-79]()

---

## Mode 1: Transparent Proxy

### Architecture

```mermaid
graph TD
    subgraph "Client_Application"
        App["Application Code<br/>(Claude Code, Cursor, Aider)"]
    end
    
    subgraph "Headroom_Proxy_Server"
        FastAPI["FastAPI / uvicorn<br/>headroom.proxy.server:create_app"]
        
        subgraph "Request_Pipeline"
            Cache["CompressionCache<br/>headroom.transforms.content_router:CompressionCache"]
            Pipeline["TransformPipeline<br/>headroom.transforms.pipeline:TransformPipeline"]
        end
        
        subgraph "Monitoring_and_Persistence"
            Metrics["PrometheusMetrics<br/>headroom.proxy.prometheus_metrics"]
            CostTrack["CostTracker<br/>headroom.proxy.cost"]
        end
        
        HTTPClient["httpx.AsyncClient<br/>headroom.providers.proxy_routes:handle_passthrough"]
    end
    
    subgraph "LLM_Provider"
        API["OpenAI / Anthropic / Gemini<br/>API Endpoints"]
    end
    
    App -->|"HTTP Request"| FastAPI
    FastAPI --> Cache
    Cache -->|"Cache miss"| Pipeline
    Pipeline --> HTTPClient
    HTTPClient -->|"Optimized request"| API
    API -->|"Response"| HTTPClient
    HTTPClient --> Metrics
    HTTPClient --> CostTrack
    HTTPClient --> App
```

**Diagram: Proxy Mode Request Flow**

The proxy mode intercepts HTTP requests at the transport layer, applies optimization via `TransformPipeline` [headroom/transforms/pipeline.py:52-65](), and forwards them to the LLM API. It implements compatible handlers for OpenAI, Anthropic, and Gemini protocols.

### Starting the Proxy

The proxy is typically started via the CLI:

```bash
# Start on default port 8787
headroom proxy

# Enable traffic learning and persistent memory
headroom proxy --learn --memory
```

The `headroom wrap` command is a specialized way to launch the proxy and configure specific agents (like `claude`, `codex`, `copilot`, `cursor`, `aider`) to use it [README.md:50-50](). It handles setting environment variables (e.g., `ANTHROPIC_BASE_URL`) and launching the agent with the correct proxy configuration. 

Sources: [README.md:87-99](), [headroom/cli/main.py:50-52](), [pyproject.toml:66-79]()

---

## Mode 2: Direct SDK Usage

### Architecture

```mermaid
graph TD
    subgraph "Application_Code"
        App["Your Python/TS Code"]
    end
    
    subgraph "Headroom_SDK_Layer"
        CompressFn["compress()<br/>headroom.compress:compress"]
        Pipeline["TransformPipeline<br/>headroom.transforms.pipeline:TransformPipeline"]
        
        subgraph "Transforms_Pipeline"
            CAlign["CacheAligner<br/>headroom.transforms.cache_aligner:CacheAligner"]
            Router["ContentRouter<br/>headroom.transforms.content_router:ContentRouter"]
        end
    end
    
    subgraph "LLM_Client"
        Client["OpenAI / Anthropic SDK"]
    end
    
    App -->|"messages, model"| CompressFn
    CompressFn --> Pipeline
    Pipeline --> CAlign
    CAlign --> Router
    Router -->|"CompressResult"| App
    App -->|"optimized messages"| Client
    Client -->|"API Call"| LLM["LLM Provider"]
```

**Diagram: Direct SDK Integration**

In direct SDK mode, you invoke `compress()` before sending messages to your LLM client. The `compress` function internally constructs and runs a `TransformPipeline` [headroom/compress.py:162-170]().

### Basic Usage Pattern

```python
from headroom import compress

# Optimize messages before the API call
result = compress(
    messages=messages, 
    model="gpt-4o",
    target_ratio=0.5  # Keep 50% of tokens
)

# Use the optimized messages in your existing client
response = client.chat.completions.create(
    model="gpt-4o",
    messages=result.messages
)
```

Sources: [headroom/compress.py:5-10](), [headroom/compress.py:162-170](), [headroom/transforms/pipeline.py:52-65]()

### Configuration (CompressConfig)

The `CompressConfig` class allows fine-grained control over what gets compressed:
- `compress_user_messages`: Whether to compress user turns (default: False) [headroom/compress.py:101-104]().
- `protect_recent`: Number of recent turns to keep uncompressed (default: 4) [headroom/compress.py:111-113]().
- `target_ratio`: Target retention for text compression (Kompress) [headroom/compress.py:119-123]().
- `kompress_model`: Specifies the ML model ID for text compression [headroom/compress.py:131-135]().

Sources: [headroom/compress.py:78-140](), [headroom/compress.py:101-104](), [headroom/compress.py:111-113](), [headroom/compress.py:119-123]()

---

## Mode 3: LangChain Integration

The LangChain integration provides a wrapper that intercepts calls to standard LangChain chat models.

### Basic Usage Pattern

```python
from langchain_openai import ChatOpenAI
from headroom.integrations.langchain import HeadroomChatModel

base_model = ChatOpenAI(model="gpt-4o")
# Wrap the model
optimized_model = HeadroomChatModel(base_model)

# Use in any LangChain LCEL chain
response = optimized_model.invoke("Hello, optimize this...")
```

The `HeadroomChatModel` wraps any `BaseChatModel` from LangChain. It intercepts calls to apply Headroom optimizations to the messages before they reach the underlying LLM.

Sources: [pyproject.toml:54-54](), [headroom/integrations/langchain/chat_model.py:1-50]()

---

## Mode 4: Agno Integration

Agno agents can be optimized using the `HeadroomAgnoModel` wrapper.

### Architecture

```mermaid
graph TD
    subgraph "Agno_Application"
        AgnoAgent["Agno Agent"]
        AgnoModel["Agno Model<br/>(e.g., OpenAIChat)"]
    end

    subgraph "Headroom_Agno_Wrapper"
        HeadroomAgnoModel["HeadroomAgnoModel<br/>headroom.integrations.agno.model:HeadroomAgnoModel"]
        TransformPipeline["TransformPipeline<br/>headroom.transforms.pipeline:TransformPipeline"]
    end

    subgraph "LLM_Provider"
        LLMAPI["LLM API"]
    end

    AgnoAgent -->|"response()"| HeadroomAgnoModel
    HeadroomAgnoModel -->|"_optimize_messages()"| TransformPipeline
    TransformPipeline -->|"optimized messages"| AgnoModel
    AgnoModel -->|"API Call"| LLMAPI
```

**Diagram: Agno Integration Flow**

The `HeadroomAgnoModel` wrapper intercepts the `response()` and `response_stream()` calls to apply `TransformPipeline` optimizations before forwarding to the underlying model.

### Basic Usage Pattern

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from headroom.integrations.agno import HeadroomAgnoModel

# Wrap the Agno model
model = HeadroomAgnoModel(wrapped_model=OpenAIChat(id="gpt-4o"))

agent = Agent(model=model)
agent.run("Process these logs: ...")
```

Sources: [pyproject.toml:55-55](), [headroom/integrations/agno/model.py:67-125]()

---

## Decision Matrix: Choosing a Mode

| Scenario | Recommended Mode | Why? |
|----------|------------------|------|
| **CLI Tools** (Claude Code, Cursor, Aider) | **Proxy (`headroom wrap`)** | Zero code changes. Automatically injects environment variables and MCP tools [README.md:50-51](). |
| **Legacy Codebase** | **Proxy** | Drop-in integration by redirecting API base URLs to the local proxy [README.md:96-96](). |
| **New Agent Development** | **Direct SDK** | Maximum control over `CompressConfig` and immediate access to `CompressResult` metadata [headroom/compress.py:162-170](). |
| **LangChain / Agno Apps** | **Framework Wrapper** | Native integration with agent lifecycles and existing framework observability. |
| **High Throughput / Production** | **Proxy** | Built-in rate limiting, semantic caching, and Prometheus monitoring [pyproject.toml:66-79](). |

Sources: [README.md:46-55](), [headroom/compress.py:162-170](), [headroom/transforms/pipeline.py:99-135]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/agent-orchestration.mdx](docs/content/docs/agent-orchestration.mdx)
- [docs/content/docs/architecture.mdx](docs/content/docs/architecture.mdx)
- [docs/content/docs/cache-optimization.mdx](docs/content/docs/cache-optimization.mdx)
- [docs/content/docs/how-compression-works.mdx](docs/content/docs/how-compression-works.mdx)
- [docs/content/docs/meta.json](docs/content/docs/meta.json)
- [docs/content/docs/pipeline-extensions.mdx](docs/content/docs/pipeline-extensions.mdx)
- [docs/content/docs/savings.mdx](docs/content/docs/savings.mdx)
- [headroom/__init__.py](headroom/__init__.py)
- [headroom/cache/__init__.py](headroom/cache/__init__.py)
- [headroom/cli/savings.py](headroom/cli/savings.py)
- [headroom/compress.py](headroom/compress.py)
- [headroom/config.py](headroom/config.py)
- [headroom/models/__init__.py](headroom/models/__init__.py)
- [headroom/providers/__init__.py](headroom/providers/__init__.py)
- [headroom/savings_ledger.py](headroom/savings_ledger.py)
- [headroom/telemetry/beacon.py](headroom/telemetry/beacon.py)
- [headroom/transforms/__init__.py](headroom/transforms/__init__.py)
- [headroom/transforms/content_router.py](headroom/transforms/content_router.py)
- [headroom/transforms/pipeline.py](headroom/transforms/pipeline.py)
- [headroom/transforms/read_lifecycle.py](headroom/transforms/read_lifecycle.py)
- [headroom/transforms/smart_crusher.py](headroom/transforms/smart_crusher.py)
- [pyproject.toml](pyproject.toml)
- [sql/create_proxy_telemetry_v2.sql](sql/create_proxy_telemetry_v2.sql)
- [tests/test_compress_api.py](tests/test_compress_api.py)
- [tests/test_issue_746_tool_search.py](tests/test_issue_746_tool_search.py)
- [tests/test_openai_tool_search_deferral.py](tests/test_openai_tool_search_deferral.py)
- [tests/test_proxy/test_header_safe_transforms.py](tests/test_proxy/test_header_safe_transforms.py)
- [tests/test_savings_ledger.py](tests/test_savings_ledger.py)
- [tests/test_streaming_usage_parser.py](tests/test_streaming_usage_parser.py)
- [tests/test_transforms/test_pipeline_waste_signal_limit.py](tests/test_transforms/test_pipeline_waste_signal_limit.py)
- [tests/test_transforms/test_read_lifecycle.py](tests/test_transforms/test_read_lifecycle.py)
- [tests/test_transforms/test_smart_crusher_attribution.py](tests/test_transforms/test_smart_crusher_attribution.py)
- [tests/test_transforms_content_router.py](tests/test_transforms_content_router.py)
- [uv.lock](uv.lock)

</details>



This document provides a technical deep dive into Headroom's internal architecture, explaining how the transform pipeline, compression strategies, and supporting systems work together to achieve 50-90% token reduction. This covers the core optimization engine that processes LLM requests.

**Scope:** This page covers the architectural design, data flow, and component interactions. For detailed implementation of specific components, see:
- Transform pipeline mechanics: [Transform Pipeline](#3.1)
- Individual compression strategies: [Compression Strategies](#3.2)
- CCR reversible compression: [CCR: Compress-Cache-Retrieve System](#3.3)
- Context management algorithms: [Intelligent Context Management](#3.4)

For integration patterns and usage, see [Getting Started](#2) and [Integration Modes](#2.2).

---

## System Overview

Headroom's architecture is built around a **transform pipeline** that applies a sequence of optimization transforms to LLM messages. The core principle is **safe, reversible, content-aware compression** that preserves semantic meaning while dramatically reducing token count.

### Architecture Diagram: Core Components

```mermaid
graph TB
    subgraph "Entry Layer"
        HeadroomClient["HeadroomClient<br/>(headroom/client.py)"]
        CompressAPI["compress()<br/>(headroom/compress.py)"]
        ProxyServer["Proxy Server<br/>(headroom/proxy/server.py)"]
    end
    
    subgraph "Core Transform Pipeline"
        Pipeline["TransformPipeline<br/>(headroom/transforms/pipeline.py)"]
        
        subgraph "Stage 1: Prefix Stability"
            CacheAligner["CacheAligner<br/>(headroom/transforms/cache_aligner.py)"]
        end

        subgraph "Stage 2: Content-Aware Compression"
            Router["ContentRouter<br/>(headroom/transforms/content_router.py)"]
            
            SmartCrusher["SmartCrusher<br/>(headroom/transforms/smart_crusher.py)"]
            CodeCompressor["CodeAwareCompressor<br/>(headroom/transforms/code_compressor.py)"]
            SearchComp["SearchCompressor<br/>(headroom/transforms/search_compressor.py)"]
            LogComp["LogCompressor<br/>(headroom/transforms/log_compressor.py)"]
        end
    end
    
    subgraph "Supporting Systems"
        CCRStore["CompressionCache<br/>(headroom/cache/compression_cache.py)"]
        TOIN["ToolIntelligenceNetwork<br/>(headroom/telemetry/toin.py)"]
        Providers["Provider System<br/>(headroom/providers/)"]
        Tokenizer["Tokenizer Registry<br/>(headroom/tokenizers/)"]
    end
    
    HeadroomClient --> Pipeline
    CompressAPI --> Pipeline
    ProxyServer --> Pipeline
    
    Pipeline --> CacheAligner
    Pipeline --> Router
    
    Router --> SmartCrusher
    Router --> CodeCompressor
    Router --> SearchComp
    Router --> LogComp
    
    SmartCrusher --> CCRStore
    CodeCompressor --> CCRStore
    
    SmartCrusher --> TOIN
    Pipeline --> Providers
    Pipeline --> Tokenizer
```

**Sources:** [headroom/transforms/pipeline.py:64-77](), [headroom/transforms/content_router.py:1-33](), [headroom/compress.py:162-201](), [headroom/client.py:41-90]()

### Data Flow Through the Architecture

The following diagram shows how a request flows through Headroom's architecture, from entry to LLM API call. Note that the high-performance `SmartCrusher` is now implemented in Rust.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Entry as "headroom.compress() / Proxy"
    participant Pipeline as "TransformPipeline"
    participant Router as "ContentRouter"
    participant Compressor as "SmartCrusher (headroom._core)"
    participant CCR as "CompressionCache"
    participant CacheAlign as "CacheAligner"
    participant Provider as "LLM Provider API"
    
    Client->>Entry: messages + model
    Entry->>Pipeline: apply(messages, model)
    
    Note over Pipeline: Stage 1: Cache Optimization
    Pipeline->>CacheAlign: apply(messages)
    CacheAlign-->>Pipeline: aligned messages
    
    Note over Pipeline: Stage 2: Content-Aware Compression
    Pipeline->>Router: apply(messages)
    Router->>Router: _detect_content()
    Router->>Compressor: crush(json_content)
    Note right of Compressor: Rust-backed via PyO3
    Compressor->>CCR: get/set (Two-tier)
    Compressor-->>Router: CrushResult
    Router-->>Pipeline: TransformResult
    
    Pipeline-->>Entry: TransformResult
    Entry->>Provider: forward optimized messages
    Provider-->>Entry: LLM response
    Entry-->>Client: response + headroom metrics
```

**Sources:** [headroom/transforms/pipeline.py:111-147](), [headroom/transforms/content_router.py:116-168](), [headroom/transforms/smart_crusher.py:1-42](), [headroom/config.py:15-20]()

---

## Transform Pipeline Architecture

The `TransformPipeline` class orchestrates multiple transforms in sequence. Each transform implements the `Transform` interface, providing a unified protocol for message modification [headroom/transforms/base.py:1-40]().

### Pipeline Execution Flow

The pipeline executes transforms in a specific order to ensure prefix stability before content compression [headroom/transforms/pipeline.py:111-147]().

1.  **Tool Interceptors**: Optional interceptors like `ToolResultInterceptorTransform` run first to shrink content before main compression [headroom/transforms/pipeline.py:124-130]().
2.  **Cache Aligner**: Normalizes prefixes (dates, UUIDs, whitespace) to maximize provider-side KV cache hits [headroom/config.py:29-57]().
3.  **Content Router**: Intelligently routes content to specialized compressors (SmartCrusher for JSON, CodeAwareCompressor for code, etc.) [headroom/transforms/content_router.py:1-20]().

**Note:** The pipeline prioritizes "live-zone-only" compression; message-list mutation (dropping history) has been retired as a core pipeline stage [headroom/transforms/pipeline.py:73-77]().

For details on the pipeline's stages and how transforms are orchestrated, see [Transform Pipeline](#3.1).

**Sources:** [headroom/transforms/pipeline.py:64-147](), [headroom/config.py:29-101](), [headroom/transforms/base.py:1-40]()

---

## Content-Aware Compression Layer

The compression layer uses **intelligent content routing** to select the optimal compression strategy for each content type.

### ContentRouter: Strategy Selection

The `ContentRouter` analyzes content using a backend that delegates to Rust for high-performance detection [headroom/transforms/content_router.py:116-121](). It handles mixed content by splitting messages into sections, routing each to the appropriate compressor, and reassembling the results [headroom/transforms/content_router.py:3-5]().

**Routing Strategy:**
- **Content Type Detection**: Detects `JSON_ARRAY`, `SOURCE_CODE`, `SEARCH_RESULTS`, `LOGS`, etc. [headroom/transforms/content_detector.py:62-63]().
- **Specialized Compressors**: Routes to `SmartCrusher`, `CodeAwareCompressor`, `LogCompressor`, or `SearchCompressor` [headroom/transforms/content_router.py:7-13]().
- **Read-Protection**: Detects shell commands like `cat` or `sed` to protect critical file reads from lossy compression [headroom/transforms/content_router.py:173-182]().

For a detailed breakdown of content routing and the three-stage optimization process, see [Transform Pipeline](#3.1).

**Sources:** [headroom/transforms/content_router.py:1-33](), [headroom/transforms/content_router.py:116-121](), [headroom/transforms/content_router.py:173-182]()

---

## Specialized Compressor Implementations

Headroom employs a suite of specialized compressors, each tailored to a specific content type to maximize compression efficiency and preserve semantic integrity.

### SmartCrusher: JSON Compression

`SmartCrusher` is the primary engine for JSON array compression. The Python implementation has been retired in favor of a Rust-backed version via PyO3 for maximum performance [headroom/transforms/smart_crusher.py:1-15]().

- **Relevance Scoring**: Uses hybrid BM25 and embedding-based scoring to determine which items to keep [headroom/config.py:104-125]().
- **Anchor Selection**: Dynamically preserves items at specific positions (front, back, middle) based on content patterns like logs or search results [headroom/config.py:148-179]().
- **CCR Sentinels**: When rows are dropped, a sentinel `_ccr_dropped` is injected to allow the LLM to request original data [headroom/transforms/smart_crusher.py:70-78]().

For an in-depth look at `SmartCrusher` and its statistical analysis approach, see [SmartCrusher: JSON & Tool Output Compression](#3.2.1).

**Sources:** [headroom/config.py:104-179](), [headroom/transforms/smart_crusher.py:1-42](), [headroom/transforms/smart_crusher.py:70-98]()

### Code & Text Utilities

- **CodeAwareCompressor**: Handles source code by preserving AST structure [headroom/transforms/__init__.py:181-186]().
- **SearchCompressor**: Specialized for `grep/ripgrep` results [headroom/transforms/__init__.py:153-161]().
- **LogCompressor**: Optimized for build/test logs [headroom/transforms/__init__.py:162-164]().

For more details on these and other specialized compressors, refer to [Compression Strategies](#3.2).

**Sources:** [headroom/transforms/__init__.py:132-194](), [headroom/transforms/content_router.py:7-13]()

---

## CCR: Compress-Cache-Retrieve System

Headroom implements a reversible compression mechanism through the `CompressionCache`.

- **Content-Addressed Cache**: Maps content hashes to compressed versions to avoid re-compressing identical messages across turns [headroom/transforms/content_router.py:38-46]().
- **TTL and Eviction**: Supports TTL-based expiration and manual clearing of the cache [tests/test_transforms_content_router.py:38-70]().
- **Retrieval Markers**: Injects markers into compressed output that the LLM can use to trigger the `headroom_retrieve` tool [headroom/transforms/smart_crusher.py:28-34]().

For a complete explanation of the reversible compression mechanism, including retrieval marker injection and BM25 search, see [CCR: Compress-Cache-Retrieve System](#3.3).

**Sources:** [headroom/transforms/content_router.py:38-46](), [headroom/transforms/smart_crusher.py:28-34](), [tests/test_transforms_content_router.py:38-70]()

---

## Provider System

The `Provider` abstraction layer encapsulates model-specific behaviors like tokenization and context limits [headroom/transforms/pipeline.py:83-84]().

- **Token Counting**: The pipeline fetches a `Tokenizer` calibrated for specific models (e.g., `tiktoken` for OpenAI, estimation for Anthropic) [headroom/transforms/pipeline.py:149-168]().
- **Context Limits**: Uses model-specific limits to guide compression aggressiveness [headroom/config.py:23-25]().

For more information on the provider abstraction layer and how it enables token counting and cost estimation, refer to [Provider System](#7).

**Sources:** [headroom/transforms/pipeline.py:149-168](), [headroom/config.py:23-25](), [headroom/providers/__init__.py]()

---

# Page: Transform Pipeline

# Transform Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/headroom-core/src/compression_policy.rs](crates/headroom-core/src/compression_policy.rs)
- [crates/headroom-core/tests/live_zone_dispatch.rs](crates/headroom-core/tests/live_zone_dispatch.rs)
- [crates/headroom-core/tests/live_zone_thresholds.rs](crates/headroom-core/tests/live_zone_thresholds.rs)
- [crates/headroom-core/tests/live_zone_token_validation.rs](crates/headroom-core/tests/live_zone_token_validation.rs)
- [headroom/config.py](headroom/config.py)
- [headroom/transforms/cache_aligner.py](headroom/transforms/cache_aligner.py)
- [headroom/transforms/compression_policy.py](headroom/transforms/compression_policy.py)
- [headroom/transforms/compression_units.py](headroom/transforms/compression_units.py)
- [headroom/transforms/content_router.py](headroom/transforms/content_router.py)
- [headroom/transforms/pipeline.py](headroom/transforms/pipeline.py)
- [headroom/transforms/read_lifecycle.py](headroom/transforms/read_lifecycle.py)
- [headroom/transforms/smart_crusher.py](headroom/transforms/smart_crusher.py)
- [tests/test_cache_aligner_detector_only.py](tests/test_cache_aligner_detector_only.py)
- [tests/test_compression_determinism.py](tests/test_compression_determinism.py)
- [tests/test_compression_policy.py](tests/test_compression_policy.py)
- [tests/test_compression_units.py](tests/test_compression_units.py)
- [tests/test_proxy/test_header_safe_transforms.py](tests/test_proxy/test_header_safe_transforms.py)
- [tests/test_streaming_usage_parser.py](tests/test_streaming_usage_parser.py)
- [tests/test_transforms/test_pipeline_waste_signal_limit.py](tests/test_transforms/test_pipeline_waste_signal_limit.py)
- [tests/test_transforms/test_read_lifecycle.py](tests/test_transforms/test_read_lifecycle.py)
- [tests/test_transforms/test_smart_crusher_attribution.py](tests/test_transforms/test_smart_crusher_attribution.py)
- [tests/test_transforms_content_router.py](tests/test_transforms_content_router.py)

</details>



The Transform Pipeline is the core orchestration engine in Headroom that applies a sequence of optimization transforms to messages before they reach the LLM. It coordinates a multi-stage process: content-aware compression via `ContentRouter`, cache alignment via `CacheAligner`, and tool-result interception. Following the Phase B architecture update, the pipeline focuses on **live-zone-only compression**, meaning message-list mutation (dropping historical messages) has been retired in favor of high-fidelity compression [headroom/transforms/pipeline.py:61-65]().

---

## Core Components

### Transform Interface

All transforms implement the `Transform` base class, which defines a standard interface for processing messages:

```python
class Transform:
    name: str
    
    def apply(
        self,
        messages: list[dict[str, Any]],
        tokenizer: Tokenizer,
        **kwargs: Any,
    ) -> TransformResult:
        ...
```

The `apply()` method performs the transformation, returning a `TransformResult` with the transformed messages and metadata [headroom/config.py:150-180](). Transforms are designed to be composable and order-dependent.

**Sources:** [headroom/transforms/base.py:1-52](), [headroom/transforms/pipeline.py:17-26]()

### TransformPipeline Orchestration

`TransformPipeline` chains multiple transforms together, applying them sequentially and tracking cumulative token savings [headroom/transforms/pipeline.py:52-65](). It includes a safety circuit breaker that passes messages through untouched after consecutive failures [headroom/transforms/pipeline.py:101-110]().

| Method | Purpose |
|--------|---------|
| `apply()` | Apply all transforms in sequence, accumulating metadata and tracking latency [headroom/transforms/pipeline.py:212-290]() |
| `_build_default_transforms()` | Constructs the default order: Interceptors → Aligner → ContentRouter [headroom/transforms/pipeline.py:111-147]() |
| `_get_tokenizer()` | Retrieves a model-specific tokenizer (e.g., `tiktoken` for OpenAI) [headroom/transforms/pipeline.py:149-169]() |

The pipeline maintains a `TransformResult` that aggregates:
- **Messages**: The final transformed message list [headroom/config.py:150]().
- **Tokens Before/After**: Exact counts using the `Tokenizer` [headroom/transforms/pipeline.py:246-248]().
- **Timing**: Latency breakdown per transform stage [headroom/transforms/pipeline.py:280-285]().

**Sources:** [headroom/transforms/pipeline.py:52-290](), [headroom/config.py:13-20]()

---

## The Three-Stage Optimization Process

The pipeline operates in three logical stages to maximize efficiency [headroom/transforms/pipeline.py:111-147]():

### Diagram: Transform Pipeline Execution Flow

```mermaid
graph TB
    Input["Input Messages<br/>(headroom.compress.compress)"]
    
    subgraph Stage1["Stage 1: Interception"]
        ToolIntercept["ToolResultInterceptorTransform<br/>(headroom.proxy.interceptors)"]
    end
    
    subgraph Stage2["Stage 2: Cache Optimization"]
        CacheAligner["CacheAligner<br/>(headroom.transforms.cache_aligner)"]
    end
    
    subgraph Stage3["Stage 3: Intelligent Compression"]
        ContentRouter["ContentRouter<br/>(headroom.transforms.content_router)"]
        SmartCrusher["SmartCrusher (Rust Core)<br/>(headroom._core.SmartCrusher)"]
        CodeAware["CodeAwareCompressor<br/>(headroom.transforms.code_aware)"]
        LogComp["LogCompressor<br/>(headroom.transforms.log_compressor)"]
        ReadLife["ReadLifecycleManager<br/>(headroom.transforms.read_lifecycle)"]
        
        ContentRouter -->|"_detect_content()"| SmartCrusher
        ContentRouter -->|"_detect_content()"| CodeAware
        ContentRouter -->|"_detect_content()"| LogComp
        Stage2 --> ReadLife
    end
    
    Output["TransformResult<br/>(Optimized Messages)"]
    
    Input --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Output
```

**Sources:** [headroom/transforms/pipeline.py:111-147](), [headroom/transforms/content_router.py:1-33](), [headroom/transforms/read_lifecycle.py:99-104]()

### Stage 1: Interception
Optional interceptors like `ToolResultInterceptorTransform` run first. These operate on raw tool outputs (e.g., `ast-grep` results) to shrink them before they reach the general-purpose compressors [headroom/transforms/pipeline.py:117-131]().

### Stage 2: Cache Optimization
`CacheAligner` stabilizes message prefixes to maximize provider-side cache hits [headroom/config.py:29-57](). It identifies dynamic content (UUIDs, timestamps, API keys) using the `DynamicContentDetector` [headroom/config.py:62-98]().

Additionally, the `ReadLifecycleManager` identifies stale or superseded `Read` tool outputs. If a file is edited after being read, the previous read output is marked as `STALE` and replaced with a compact CCR hash [headroom/transforms/read_lifecycle.py:1-13]().

### Stage 3: Intelligent Content Routing
The `ContentRouter` analyzes content types to select the optimal compressor [headroom/transforms/content_router.py:1-20]().

#### ContentRouter Implementation
The router uses a Rust-backed detection chain (`headroom._core.detect_content_type`) to identify formats including `JSON_ARRAY`, `SOURCE_CODE`, `SEARCH_RESULTS`, and `LOGS` [headroom/transforms/content_router.py:124-167](). For `PLAIN_TEXT` content, it falls back to regex-based detection [headroom/transforms/content_router.py:159-162]().

The `ContentRouter` handles mixed content by splitting it into sections, routing each to the appropriate compressor, and reassembling them [headroom/transforms/content_router.py:4-5]().

### Diagram: Content Routing Logic

```mermaid
graph TB
    Content["Message Content String"]
    
    Detect["_detect_content()<br/>(headroom._core.detect_content_type)"]
    
    Content --> Detect
    
    Detect -->|"json_array"| SmartCrusher["SmartCrusher (Rust)"]
    Detect -->|"source_code"| CodeAware["CodeAwareCompressor"]
    Detect -->|"search"| SearchComp["SearchCompressor"]
    Detect -->|"log"| LogComp["LogCompressor"]
    Detect -->|"plain_text"| Kompress["Kompress (ML-based)"]
    
    SmartCrusher --> Result["RouterCompressionResult"]
    CodeAware --> Result
    SearchComp --> Result
    LogComp --> Result
    Kompress --> Result
```

**Sources:** [headroom/transforms/content_router.py:124-167](), [headroom/transforms/content_router.py:4-5](), [tests/test_transforms_content_router.py:117-154]()

---

## Specialized Compression: SmartCrusher (Rust)

For JSON arrays, the pipeline delegates to `SmartCrusher`. The Python implementation has been retired in favor of a high-performance Rust core (`headroom._core.SmartCrusher`) [headroom/transforms/smart_crusher.py:1-9]().

### Features:
- **Relevance Scoring**: Uses a `hybrid` tier combining BM25 keyword matching with embedding-based semantic similarity [headroom/config.py:104-143]().
- **Anchor Selection**: Preserves specific positions (front/back/middle) based on data patterns [headroom/config.py:148-180]().
- **TOIN Integration**: Compression events fuel the Tool Intelligence Network learning loop unless the `toin_read_only` policy gate is active [headroom/transforms/smart_crusher.py:21-27]().

**Sources:** [headroom/config.py:104-180](), [headroom/transforms/smart_crusher.py:1-42]()

---

## Net-Cost Mutation Policy

The pipeline implements a net-cost mutation formula to ensure that compression only applies if the token savings outweigh the cost of busting the provider's prompt cache [headroom/transforms/compression_policy.py:126-160]().

- **Formula**: `gain = dT * (w + r*(R - 1)) - P_alive * (w - r) * (S + dT)` [headroom/transforms/compression_policy.py:140]().
- **Variables**: `dT` (tokens saved), `S` (suffix tokens), `w` (write multiplier), `r` (read multiplier), `R` (expected reads), and `P_alive` (probability cache is warm) [headroom/transforms/compression_policy.py:152-160]().

The `CompressionPolicy` varies by `AuthMode`. For example, `SUBSCRIPTION` mode is conservative, prioritizing cache stability over savings [headroom/transforms/compression_policy.rs:47-56]().

**Sources:** [headroom/transforms/compression_policy.py:126-160](), [crates/headroom-core/src/compression_policy.rs:47-86]()

---

# Page: Compression Strategies

# Compression Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/__init__.py](benchmarks/__init__.py)
- [benchmarks/bench_latency.py](benchmarks/bench_latency.py)
- [benchmarks/scenarios/conversations.py](benchmarks/scenarios/conversations.py)
- [crates/headroom-core/src/transforms/search_compressor.rs](crates/headroom-core/src/transforms/search_compressor.rs)
- [docs/content/docs/benchmarks.mdx](docs/content/docs/benchmarks.mdx)
- [headroom/config.py](headroom/config.py)
- [headroom/transforms/content_detector.py](headroom/transforms/content_detector.py)
- [headroom/transforms/content_router.py](headroom/transforms/content_router.py)
- [headroom/transforms/error_detection.py](headroom/transforms/error_detection.py)
- [headroom/transforms/log_compressor.py](headroom/transforms/log_compressor.py)
- [headroom/transforms/pipeline.py](headroom/transforms/pipeline.py)
- [headroom/transforms/read_lifecycle.py](headroom/transforms/read_lifecycle.py)
- [headroom/transforms/search_compressor.py](headroom/transforms/search_compressor.py)
- [headroom/transforms/smart_crusher.py](headroom/transforms/smart_crusher.py)
- [tests/test_ccr_rust_marker_hash_bridge.py](tests/test_ccr_rust_marker_hash_bridge.py)
- [tests/test_compression_safety_rails.py](tests/test_compression_safety_rails.py)
- [tests/test_proxy/test_header_safe_transforms.py](tests/test_proxy/test_header_safe_transforms.py)
- [tests/test_signals_keyword_parity.py](tests/test_signals_keyword_parity.py)
- [tests/test_streaming_usage_parser.py](tests/test_streaming_usage_parser.py)
- [tests/test_text_compressors.py](tests/test_text_compressors.py)
- [tests/test_transforms/test_pipeline_waste_signal_limit.py](tests/test_transforms/test_pipeline_waste_signal_limit.py)
- [tests/test_transforms/test_read_lifecycle.py](tests/test_transforms/test_read_lifecycle.py)
- [tests/test_transforms/test_smart_crusher_attribution.py](tests/test_transforms/test_smart_crusher_attribution.py)
- [tests/test_transforms_content_detection.py](tests/test_transforms_content_detection.py)
- [tests/test_transforms_content_router.py](tests/test_transforms_content_router.py)
- [tests/test_transforms_search_compressor.py](tests/test_transforms_search_compressor.py)

</details>



## Purpose and Scope

This page documents Headroom's compression strategy system, which selects and applies optimal compression algorithms based on content type. Headroom provides specialized compressors coordinated by `ContentRouter` to achieve 50-90% token reduction while maintaining semantic fidelity.

For implementation details of the transform orchestration layer, see [Transform Pipeline](#3.1). For deep dives into specific compressors, see [SmartCrusher: JSON & Tool Output Compression](#3.2.1), [ML & Code-Aware Compression](#3.2.2), and [Text Compression Utilities](#3.2.3).

---

## Overview of Compression Strategies

Headroom's compression strategies are content-aware transformations that preserve semantics while drastically reducing token count. The system has transitioned significantly toward Rust-backed implementations for performance and correctness.

| Strategy | Content Type | Typical Compression | Approach | Class |
|----------|--------------|---------------------|----------|-------|
| **SmartCrusher** | JSON arrays, tool outputs | 80-95% | Rust-backed statistical analysis | `SmartCrusher` |
| **CodeAware** | Source code | 80-90% | AST-preserving (tree-sitter) | `CodeAwareCompressor` |
| **Search** | grep/ripgrep results | 90-95% | Rust-backed sampling & Windows-path aware parsing | `SearchCompressor` |
| **Log** | Build/test output | 95-98% | Rust-backed stack-trace state machine | `LogCompressor` |
| **Kompress** | Plain text, prose | 70-80% | ML-based (ModernBERT) | `KompressCompressor` |

**Key Design Principles:**

1. **Schema Preservation**: Output contains only items/lines from the original (no generated text or metadata keys) [headroom/transforms/smart_crusher.py:160-161]().
2. **Reversibility**: Original content is persisted for retrieval via CCR (Compress-Cache-Retrieve) [headroom/transforms/smart_crusher.py:75-76]().
3. **No Silent Fallbacks**: If a required backend (like the Rust extension) is missing, the system fails loudly rather than degrading silently [headroom/transforms/search_compressor.py:140-143]().
4. **Safety First**: Preserves critical structural elements such as imports and signatures in code [headroom/transforms/content_detector.py:73-103]().
5. **Read Lifecycle Awareness**: Identifies and replaces stale or superseded file reads (where content is factually wrong or redundant) before routing to general compressors [headroom/transforms/read_lifecycle.py:3-13]().

Sources: [headroom/transforms/smart_crusher.py:1-42](), [headroom/transforms/search_compressor.py:1-42](), [headroom/transforms/read_lifecycle.py:1-20]()

---

## ContentRouter: Intelligent Strategy Selection

The `ContentRouter` class analyzes content to route it to the optimal compressor [headroom/transforms/content_router.py:3-5](). It handles mixed content by splitting strings into sections (e.g., Markdown with embedded code blocks), routing each, and reassembling them [headroom/transforms/content_router.py:15-20]().

### Routing Logic

```mermaid
graph TB
    Input["Content String"]
    
    subgraph "ContentRouter.compress()"
        Detect["_detect_content()<br/>headroom._core.detect_content_type"]
        Mixed["is_mixed_content()<br/>Regex Check for Fences/JSON"]
        
        subgraph "Strategy Mapping"
            JSON["ContentType.JSON_ARRAY"] --> SC["SmartCrusher"]
            Code["ContentType.SOURCE_CODE"] --> CA["CodeAwareCompressor"]
            Search["ContentType.SEARCH_RESULTS"] --> SRC["SearchCompressor"]
            Log["ContentType.BUILD_OUTPUT"] --> LC["LogCompressor"]
            Text["ContentType.PLAIN_TEXT"] --> KP["KompressCompressor"]
        end
    end
    
    Input --> Mixed
    Mixed -->|Mixed| Split["split_into_sections()"]
    Mixed -->|Single| Detect
    Split --> Detect
    Detect --> JSON
    Detect --> Code
    Detect --> Search
    Detect --> Log
    Detect --> Text
```

**ContentRouter's Role in Bridging Natural Language and Code Entities**
```mermaid
graph TD
    NL_Input["Natural Language Input"] --> ContentRouter["ContentRouter"]

    subgraph "Routing to Code Entities"
        DetectContentType["_detect_content()"]
        RouteToCompressor["Route to Specific Compressor"]
    end

    ContentRouter --> DetectContentType
    DetectContentType --> |"ContentType.SOURCE_CODE"| CodeAwareCompressor["CodeAwareCompressor"]
    DetectContentType --> |"ContentType.JSON_ARRAY"| SmartCrusher["SmartCrusher"]
    DetectContentType --> |"ContentType.SEARCH_RESULTS"| SearchCompressor["SearchCompressor"]
    DetectContentType --> |"ContentType.BUILD_OUTPUT"| LogCompressor["LogCompressor"]

    CodeAwareCompressor --> AST_Parsing["AST Parsing (tree-sitter)"]
    AST_Parsing --> Code_Entities["Code Entities (imports, signatures, types)"]
    
    SmartCrusher --> Rust_Core["headroom._core.SmartCrusher"]
    Rust_Core --> JSON_Entities["JSON Entities (records, fields)"]

    SearchCompressor --> Rust_Search["headroom._core.SearchCompressor"]
    Rust_Search --> Search_Entities["Search Entities (file paths, line numbers)"]

    Code_Entities --> Compressed_Output["Compressed Output"]
    JSON_Entities --> Compressed_Output
    Search_Entities --> Compressed_Output
```

**Routing Priority:**
1. **Source Hint**: Uses explicit metadata if available (highest confidence).
2. **Rust Detection**: Uses `headroom._core.detect_content_type` (Magika/Unidiff chain) [tests/test_transforms_content_router.py:117-126]().
3. **Regex Fallback**: Python-side regex checks for plain text [headroom/transforms/content_detector.py:46-120]().

Sources: [headroom/transforms/content_router.py:1-33](), [headroom/transforms/content_detector.py:121-182](), [tests/test_transforms_content_router.py:155-192]()

---

## Strategy Implementations

### SmartCrusher (JSON & Tool Outputs)

`SmartCrusher` is the primary engine for compressing tool results. The Python implementation has been retired in favor of a high-performance Rust core via `headroom._core.SmartCrusher` [headroom/transforms/smart_crusher.py:1-4](). For details, see [SmartCrusher: JSON & Tool Output Compression](#3.2.1).

- **Lossy row-drop**: Drops less relevant rows while inserting a `_ccr_dropped` sentinel object [headroom/transforms/smart_crusher.py:75-76]().
- **TOIN learning**: Re-attached to the Rust core to record compression patterns and field semantics via `toin.record_compression()` [headroom/transforms/smart_crusher.py:23-27]().
- **Lossless Compaction**: Supports `csv-schema`, `json`, and `markdown-kv` renderers in Rust [headroom/transforms/smart_crusher.py:62-65]().

### Code-Aware Compression (AST-Preserving)

`CodeAwareCompressor` uses `tree-sitter` to parse code into an AST. It maintains a data-driven approach for Python, JS, TS, Go, Rust, Java, and others [headroom/transforms/content_detector.py:73-103](). For details, see [ML & Code-Aware Compression](#3.2.2).

- **AST-Aware Routing**: Detected via `ContentType.SOURCE_CODE` with language-specific metadata [headroom/transforms/content_detector.py:38-44]().

### KompressCompressor (ML-based Text)

The `KompressCompressor` (often referred to as `Kompress`) uses ML-based text compression for structured tool outputs and general plain text [headroom/transforms/content_router.py:12-13](). For details, see [ML & Code-Aware Compression](#3.2.2).

### Text Compression Utilities

#### SearchCompressor
Specifically handles grep/ripgrep output. The Rust-backed version fixed critical bugs regarding Windows drive letters and filenames containing dashes [headroom/transforms/search_compressor.py:19-30](). It supports grouping by file to remove per-match path repetition [headroom/transforms/search_compressor.py:95-99](). For details, see [Text Compression Utilities](#3.2.3).

#### LogCompressor
Optimized for build/test logs. It uses a Rust-backed `LogCompressor` to handle stack traces and log levels, with a state machine to prevent dropping mid-trace lines [headroom/transforms/log_compressor.py:20-25](). For details, see [Text Compression Utilities](#3.2.3).

#### TextCompressor
A generic plain text compressor that applies basic whitespace normalization and anchor preservation. For details, see [Text Compression Utilities](#3.2.3).

Sources: [headroom/transforms/smart_crusher.py:1-42](), [headroom/transforms/search_compressor.py:1-42](), [headroom/transforms/log_compressor.py:1-41]()

---

## Integration with Transform Pipeline

Compressors are orchestrated within the `TransformPipeline`, which applies them in a specific sequence to maximize cache efficiency and token reduction.

```mermaid
graph LR
    subgraph "TransformPipeline._build_default_transforms()"
        Interceptor["ToolResultInterceptor"]
        Aligner["CacheAligner"]
        Router["ContentRouter"]
        
        subgraph "Specialized Components"
            SC["SmartCrusher"]
            CA["CodeAwareCompressor"]
            LC["LogCompressor"]
            SRC["SearchCompressor"]
            KP["KompressCompressor"]
        end
    end
    
    Messages["list[dict]"] --> Interceptor
    Interceptor --> Aligner
    Aligner --> Router
    Router --> SC
    Router --> CA
    Router --> LC
    Router --> SRC
    Router --> KP
    SC --> Result["TransformResult"]
    CA --> Result
    LC --> Result
    SRC --> Result
    KP --> Result
```

Sources: [headroom/transforms/pipeline.py:111-147](), [headroom/transforms/content_router.py:29-33]()

---

# Page: SmartCrusher: JSON & Tool Output Compression

# SmartCrusher: JSON & Tool Output Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [crates/headroom-core/src/transforms/live_zone.rs](crates/headroom-core/src/transforms/live_zone.rs)
- [crates/headroom-core/src/transforms/mod.rs](crates/headroom-core/src/transforms/mod.rs)
- [crates/headroom-core/src/transforms/smart_crusher/analyzer.rs](crates/headroom-core/src/transforms/smart_crusher/analyzer.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/classifier.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/classifier.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/compactor.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/compactor.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/formatter.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/formatter.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/ir.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/ir.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/walker.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/walker.rs)
- [crates/headroom-core/src/transforms/smart_crusher/config.rs](crates/headroom-core/src/transforms/smart_crusher/config.rs)
- [crates/headroom-core/src/transforms/smart_crusher/constraints.rs](crates/headroom-core/src/transforms/smart_crusher/constraints.rs)
- [crates/headroom-core/src/transforms/smart_crusher/crusher.rs](crates/headroom-core/src/transforms/smart_crusher/crusher.rs)
- [crates/headroom-core/src/transforms/smart_crusher/crushers.rs](crates/headroom-core/src/transforms/smart_crusher/crushers.rs)
- [crates/headroom-core/src/transforms/smart_crusher/mod.rs](crates/headroom-core/src/transforms/smart_crusher/mod.rs)
- [crates/headroom-core/src/transforms/smart_crusher/observer.rs](crates/headroom-core/src/transforms/smart_crusher/observer.rs)
- [crates/headroom-core/src/transforms/smart_crusher/orchestration.rs](crates/headroom-core/src/transforms/smart_crusher/orchestration.rs)
- [crates/headroom-core/src/transforms/smart_crusher/planning.rs](crates/headroom-core/src/transforms/smart_crusher/planning.rs)
- [crates/headroom-core/src/transforms/smart_crusher/stats_math.rs](crates/headroom-core/src/transforms/smart_crusher/stats_math.rs)
- [crates/headroom-core/src/transforms/smart_crusher/traits.rs](crates/headroom-core/src/transforms/smart_crusher/traits.rs)
- [crates/headroom-core/tests/ccr_roundtrip.rs](crates/headroom-core/tests/ccr_roundtrip.rs)
- [crates/headroom-py/src/lib.rs](crates/headroom-py/src/lib.rs)
- [plugins/headroom-agent-hooks/.claude-plugin/plugin.json](plugins/headroom-agent-hooks/.claude-plugin/plugin.json)
- [plugins/headroom-agent-hooks/.github/plugin/plugin.json](plugins/headroom-agent-hooks/.github/plugin/plugin.json)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/parity/fixtures/smart_crusher/dict_array_100_sequential_b91d1fff5ba3.json](tests/parity/fixtures/smart_crusher/dict_array_100_sequential_b91d1fff5ba3.json)
- [tests/parity/fixtures/smart_crusher/dict_array_30_b0ba1d26fd03.json](tests/parity/fixtures/smart_crusher/dict_array_30_b0ba1d26fd03.json)
- [tests/parity/fixtures/smart_crusher/dict_array_30_bias_high_dc3b36e60560.json](tests/parity/fixtures/smart_crusher/dict_array_30_bias_high_dc3b36e60560.json)
- [tests/parity/fixtures/smart_crusher/dict_array_30_bias_low_a850512901bd.json](tests/parity/fixtures/smart_crusher/dict_array_30_bias_low_a850512901bd.json)
- [tests/parity/fixtures/smart_crusher/duplicate_dicts_40_40a0670dec17.json](tests/parity/fixtures/smart_crusher/duplicate_dicts_40_40a0670dec17.json)
- [tests/test_compaction_markdown_kv.py](tests/test_compaction_markdown_kv.py)
- [tests/test_smart_crusher_toin_attachment.py](tests/test_smart_crusher_toin_attachment.py)
- [tests/test_transforms/test_smart_crusher_bugs.py](tests/test_transforms/test_smart_crusher_bugs.py)
- [tests/test_transforms/test_smart_crusher_ccr_roundtrip.py](tests/test_transforms/test_smart_crusher_ccr_roundtrip.py)

</details>



## Purpose and Scope

`SmartCrusher` is a high-performance statistical compression engine designed to reduce the token footprint of JSON arrays—common in tool outputs, API responses, and database queries—by 50-90% while preserving semantic integrity. 

The core compression logic is implemented in **Rust** (within `headroom-core`) and is integrated into the Python SDK using **PyO3** for maximum performance and memory safety [crates/headroom-core/src/transforms/smart_crusher/mod.rs:1-11](). The Python implementation delegates all array compression to the `headroom._core.SmartCrusher` extension, ensuring that performance-critical transformations happen in-process without IPC overhead [crates/headroom-py/src/lib.rs:3-15]().

**Key Innovation**: SmartCrusher avoids hardcoded field name patterns. It uses statistical analysis to infer field semantics (identifiers, scores, status codes) and integrates with the **Tool Intelligence Network (TOIN)** to learn which data points are critical based on historical usage patterns [crates/headroom-core/src/transforms/smart_crusher/analyzer.rs:1-18]().

---

## Core Architecture

SmartCrusher operates as a specialized transform within the optimization pipeline. It delegates structural analysis and item selection to the Rust-backed core while maintaining orchestration for message walking and CCR (Compress-Cache-Retrieve) marker injection.

### SmartCrusher Class Structure

```mermaid
graph TB
    subgraph "Python SDK Space (headroom/transforms/smart_crusher.py)"
        SC["SmartCrusher (Python Class)"]
        SCConfig["SmartCrusherConfig (Dataclass)"]
        CrushResultPy["CrushResult (Dataclass)"]
        
        SC --- SCConfig
        SC -->|delegates to| RSC_Bind["headroom._core.SmartCrusher (PyO3)"]
        RSC_Bind -- returns --> CrushResultPy
    end
    
    subgraph "Rust Core Entity Space (crates/headroom-core/src/transforms/smart_crusher/)"
        RSC["SmartCrusher (Rust Struct)"]
        RSCConfig["SmartCrusherConfig (Rust Struct)"]
        CrushArrayResultRust["CrushArrayResult (Rust Struct)"]
        
        RSC --- RSCConfig
        RSC -->|analyzes| Analyzer["SmartAnalyzer (analyzer.rs)"]
        RSC -->|plans| Planner["SmartCrusherPlanner (planning.rs)"]
        RSC -->|executes| Crusher["crusher.rs::SmartCrusher::crush_array"]
        
        Analyzer -->|detects| FD["field_detect.rs (ID/Score detection)"]
        Analyzer -->|classifies| Classifier["classifier.rs (ArrayType)"]
        
        Crusher -->|applies| Constraints["traits.rs::Constraint"]
        Crusher -->|compresses| Compaction["compaction/mod.rs::CompactionStage"]
        Crusher -->|observes| Observer["observer.rs::Observer"]
        Crusher -->|scores| Scorer["relevance::RelevanceScorer"]
        
        Constraints --> KE["KeepErrorsConstraint"]
        Constraints --> KSO["KeepStructuralOutliersConstraint"]
        
        Crusher -- returns --> CrushArrayResultRust
    end
```

**Sources**: [crates/headroom-core/src/transforms/smart_crusher/mod.rs:35-54](), [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:109-138](), [crates/headroom-core/src/transforms/smart_crusher/builder.rs:41-50](), [crates/headroom-py/src/lib.rs:21-27]()

---

### Data Flow & Execution Pipeline

The compression process follows a **Lossless-First** strategy. If the input can be compacted without losing data (e.g., converting a tabular array to a CSV-like string with a schema) and achieves a savings ratio ≥ `lossless_min_savings_ratio` (default 0.15), it short-circuits the lossy path [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:140-153](), [crates/headroom-core/src/transforms/smart_crusher/config.rs:52-59]().

```mermaid
sequenceDiagram
    participant P as TransformPipeline (Python)
    participant SC_Py as SmartCrusher (Python)
    participant SC_Rust as SmartCrusher (Rust Core)
    participant SA as SmartAnalyzer (Rust)
    participant CS as CcrStore (Rust)
    participant CP as CompactionStage (Rust)
    participant SP as SmartCrusherPlanner (Rust)
    
    P->>SC_Py: apply(messages)
    SC_Py->>SC_Rust: crush_array(json_array_content, config, ccr_config, observer)
    
    SC_Rust->>SA: analyze_array(items)
    SA-->>SC_Rust: ArrayAnalysis (Pattern, Strategy, Crushability)
    
    rect gray
    Note over SC_Rust,CP: Stage 1: Lossless Compaction Attempt
    SC_Rust->>CP: run_with_store(items, store)
    CP-->>SC_Rust: (CompactionResult, rendered_string)
    end
    
    alt Compaction successful AND savings >= lossless_min_savings_ratio
        SC_Rust-->>SC_Py: CrushArrayResult (compacted: rendered_string, ccr_hash: None)
    else Fallback to Lossy Path (Row Dropping)
        SC_Rust->>SP: create_plan(analysis, items, config, scorer, constraints)
        SP->>SP: apply_constraints()
        SP-->>SC_Rust: CompressionPlan (keep_indices, dropped_indices)
        
        alt ccr_config.enabled and ccr_config.inject_retrieval_marker
            SC_Rust->>CS: put(ccr_hash, full_original_items)
            SC_Rust->>SC_Rust: generate_ccr_marker(ccr_hash, dropped_count)
        end
        
        SC_Rust-->>SC_Py: CrushArrayResult (items: kept_subset, ccr_hash, dropped_summary)
    end
    SC_Py->>P: TransformResult (compressed_messages, metrics)
```

**Sources**: [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:57-103](), [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:140-154](), [crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs:127-135](), [crates/headroom-core/src/transforms/smart_crusher/config.rs:52-67]()

---

## Statistical Field Detection

SmartCrusher detects field roles by analyzing the distribution and format of values rather than relying on key names. This is handled by the `SmartAnalyzer` and specialized detection modules.

### Detection Mechanisms

| Feature | Detection Method | Code Entity |
| :--- | :--- | :--- |
| **Identifiers** | High uniqueness (>0.9), UUID patterns, or sequential numeric increments. | `detect_id_field_statistically` [crates/headroom-core/src/transforms/smart_crusher/field_detect.rs:67-67]() |
| **Scores** | Bounded numeric range (e.g., 0-1 or 0-100), non-sequential, often sorted. | `detect_score_field_statistically` [crates/headroom-core/src/transforms/smart_crusher/field_detect.rs:67-67]() |
| **Errors** | Keyword matching against `ERROR_KEYWORDS` (e.g., "failed", "exception"). | `ERROR_KEYWORDS` [crates/headroom-core/src/transforms/smart_crusher/error_keywords.rs:66-66]() |
| **Anomalies** | Values >2σ from the mean or rare categorical status values. | `detect_structural_outliers` [crates/headroom-core/src/transforms/smart_crusher/outliers.rs:72-72]() |
| **UUIDs** | Regex-free format validation for UUID/GUID structures. | `is_uuid_format` [crates/headroom-core/src/transforms/smart_crusher/statistics.rs:75-75]() |

**Sources**: [crates/headroom-core/src/transforms/smart_crusher/mod.rs:66-76](), [crates/headroom-core/src/transforms/smart_crusher/config.rs:15-26](), [crates/headroom-core/src/transforms/smart_crusher/statistics.rs:75-76]()

---

## Compression Strategies

The system selects a strategy based on the `ArrayType` and `detected_pattern` determined during analysis [crates/headroom-core/src/transforms/smart_crusher/mod.rs:59-59]().

### Strategy Selection

| Strategy | Pattern/Condition | Behavior |
| :--- | :--- | :--- |
| **TopN** | Score field detected | Keeps items with the highest statistical "importance" or relevance scores [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:81-85](). |
| **TimeSeries** | Temporal field detected | Preserves change points (mean shifts) and boundary items [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:81-85](). |
| **ClusterSample** | High redundancy | Groups items by content similarity and keeps representatives [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:81-85](). |
| **SmartSample** | Generic/Fallback | Uses `compute_k_split` for start/end items + all critical outliers [crates/headroom-core/src/transforms/smart_crusher/crushers.rs:65-65](). |
| **Lossless** | Uniform structure | Compresses the entire array into dense formats like `csv-schema` or `markdown-kv` [crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs:18-22](). |

**Sources**: [crates/headroom-core/src/transforms/smart_crusher/types.rs:78-81](), [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:57-103](), [crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs:34-35]()

---

## Preservation & Safety

SmartCrusher follows a "Safety First" principle to ensure that critical information is never lost during compression.

1.  **Error Guarantee**: Any item containing keywords from `ERROR_KEYWORDS` is automatically added to the "keep" set via `KeepErrorsConstraint` [crates/headroom-core/src/transforms/smart_crusher/constraints.rs:61-63]().
2.  **Structural Integrity**: Items that deviate from the common schema (structural outliers) are preserved via `KeepStructuralOutliersConstraint` [crates/headroom-core/src/transforms/smart_crusher/constraints.rs:61-63]().
3.  **Boundary Preservation**: `compute_k_split` ensures `first_fraction` and `last_fraction` items are retained to provide context for sequences [crates/headroom-core/src/transforms/smart_crusher/config.rs:44-47]().
4.  **CCR Fallback**: For lossy sampling, the full original content is stored in the `CcrStore`. A 12-character SHA-256 hash (the `ccr_hash`) is injected into the prompt as a marker (e.g., `<<ccr:abc123def456 42_rows_offloaded>>`), allowing the LLM to retrieve the full data [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:86-95]().
5.  **Recursive Walker**: The `DocumentCompactor` can find compactable spots deeply nested within JSON objects and strings, replacing bulky leaves with CCR markers or sub-tables while preserving the overall document shape [crates/headroom-core/src/transforms/smart_crusher/compaction/walker.rs:36-38]().
6.  **TOIN Learning Loop**: `SmartCrusher` records compression events into TOIN (filtered on non-passthrough strategies) to fuel the learning loop for field semantics and confidence thresholds [tests/test_smart_crusher_toin_attachment.py:1-24]().

**Sources**: [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:75-103](), [crates/headroom-core/src/transforms/smart_crusher/config.rs:44-47](), [crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs:127-135](), [tests/test_smart_crusher_toin_attachment.py:71-81]()

---

# Page: ML & Code-Aware Compression

# ML & Code-Aware Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/headroom-core/src/transforms/search_compressor.rs](crates/headroom-core/src/transforms/search_compressor.rs)
- [headroom/compression/handlers/code_handler.py](headroom/compression/handlers/code_handler.py)
- [headroom/compression/handlers/json_handler.py](headroom/compression/handlers/json_handler.py)
- [headroom/dashboard/__init__.py](headroom/dashboard/__init__.py)
- [headroom/integrations/langchain/chat_model.py](headroom/integrations/langchain/chat_model.py)
- [headroom/integrations/langchain/memory.py](headroom/integrations/langchain/memory.py)
- [headroom/memory/sync.py](headroom/memory/sync.py)
- [headroom/telemetry/reporter.py](headroom/telemetry/reporter.py)
- [headroom/transforms/code_compressor.py](headroom/transforms/code_compressor.py)
- [headroom/transforms/content_detector.py](headroom/transforms/content_detector.py)
- [headroom/transforms/kompress_compressor.py](headroom/transforms/kompress_compressor.py)
- [headroom/transforms/log_compressor.py](headroom/transforms/log_compressor.py)
- [headroom/transforms/search_compressor.py](headroom/transforms/search_compressor.py)
- [tests/test_ccr_rust_marker_hash_bridge.py](tests/test_ccr_rust_marker_hash_bridge.py)
- [tests/test_code_aware_regressions.py](tests/test_code_aware_regressions.py)
- [tests/test_compression/test_code_handler.py](tests/test_compression/test_code_handler.py)
- [tests/test_compression/test_json_handler.py](tests/test_compression/test_json_handler.py)
- [tests/test_integrations/langchain/test_chat_model.py](tests/test_integrations/langchain/test_chat_model.py)
- [tests/test_integrations/langchain/test_langchain_live.py](tests/test_integrations/langchain/test_langchain_live.py)
- [tests/test_kompress_must_keep.py](tests/test_kompress_must_keep.py)
- [tests/test_kompress_preload_deferral.py](tests/test_kompress_preload_deferral.py)
- [tests/test_kompress_request_nonblocking.py](tests/test_kompress_request_nonblocking.py)
- [tests/test_memory_sync.py](tests/test_memory_sync.py)
- [tests/test_owned_asset_encoding.py](tests/test_owned_asset_encoding.py)
- [tests/test_transforms/test_code_compressor.py](tests/test_transforms/test_code_compressor.py)
- [tests/test_transforms/test_code_compressor_cjk.py](tests/test_transforms/test_code_compressor_cjk.py)
- [tests/test_transforms/test_kompress_compressor.py](tests/test_transforms/test_kompress_compressor.py)
- [tests/test_transforms_content_detection.py](tests/test_transforms_content_detection.py)
- [tests/test_transforms_search_compressor.py](tests/test_transforms_search_compressor.py)
- [tests/test_ws_memory_relay.py](tests/test_ws_memory_relay.py)

</details>



This page documents Headroom's specialized compressors for machine learning-based text compression and syntax-preserving code compression. These compressors handle content types that benefit from domain-specific approaches rather than generic statistical compression.

**Scope:** This document covers `KompressCompressor` (ML-based token classification), `CodeAwareCompressor` (AST-preserving code compression), and `ContentRouter` (intelligent strategy selection). For JSON/tool output compression, see [SmartCrusher: JSON & Tool Output Compression](). For search results, logs, and plain text, see [Text Compression Utilities]().

---

## Overview: Specialized Approaches

Headroom provides advanced compression strategies for content that requires more than statistical sampling:

| Compressor | Method | Use Case | Compression Ratio | Overhead |
|------------|--------|----------|-------------------|----------|
| **KompressCompressor** | ModernBERT (token classification + span importance) | Plain text, mixed content, unknown types | 3-5x (up to 20x) | 50-200ms + 600MB RAM |
| **CodeAwareCompressor** | Tree-sitter AST parsing | Source code (8 languages) | 5-8x | 20-50ms + 50MB |
| **ContentRouter** | Intelligent Routing | All content types | Variable | <5ms routing |

Both compressors integrate with the CCR (Compress-Cache-Retrieve) system for reversible compression and are automatically selected by `ContentRouter` based on content type detection.

**Sources:** [headroom/transforms/code_compressor.py:1-41](), [headroom/transforms/kompress_compressor.py:1-13](), [headroom/transforms/content_detector.py:121-181]()

---

## KompressCompressor: ML-Based Compression

`KompressCompressor` uses a specialized ModernBERT model (`chopratejas/kompress-v2-base`) to perform token-level importance classification [headroom/transforms/kompress_compressor.py:39-40](). This model is optimized for structured tool outputs and plain text, requiring the `[ml]` extra.

### Architecture and Model

```mermaid
graph TD
    Input["Input Content [str]"]
    
    subgraph "KompressCompressor [headroom/transforms/kompress_compressor.py]"
        Config["KompressConfig<br/>device<br/>backend<br/>enable_ccr"]
        
        subgraph "Execution Backend [_selected_backend]"
            ONNX["ONNX Runtime<br/>(CPU/CoreML)"]
            Torch["PyTorch<br/>(CUDA/MPS/CPU)"]
        end
        
        Model["ModernBERT Model<br/>(chopratejas/kompress-v2-base)"]
        
        Decision["_KOMPRESS_MUST_KEEP_RE<br/>Semantic Preservation"]
    end
    
    Output["TransformResult<br/>compressed<br/>original_tokens<br/>compressed_tokens"]
    
    Input --> Config
    Config --> Decision
    Decision --> ONNX
    Decision --> Torch
    ONNX --> Model
    Torch --> Model
    Model --> Output
```
**Diagram: KompressCompressor Architecture**
Sources: [headroom/transforms/kompress_compressor.py:39-65](), [headroom/transforms/kompress_compressor.py:101-112](), [headroom/transforms/kompress_compressor.py:128-138]()

**Implementation Details:**
- **Backend Selection:** Supports `onnx_cpu`, `onnx_coreml`, `pytorch`, and `pytorch_mps`. Defaults to `auto` which prefers ONNX for performance [headroom/transforms/kompress_compressor.py:101-112]().
- **Semantic Preservation:** Uses `_KOMPRESS_MUST_KEEP_RE` to ensure hex addresses, standalone numbers, ALLCAPS identifiers, and unix paths are never dropped by the model [headroom/transforms/kompress_compressor.py:47-56]().
- **Concurrency Control:** Uses `threading.BoundedSemaphore` to limit concurrent model execution, preventing memory pressure during high-traffic proxy operations [headroom/transforms/kompress_compressor.py:129-138]().
- **Execution Budget:** Implements `_execution_wait_budget_seconds` (default 25ms) to fail-open if a model execution slot cannot be acquired within the timeout [headroom/transforms/kompress_compressor.py:141-162]().

**Sources:** [headroom/transforms/kompress_compressor.py:47-56](), [headroom/transforms/kompress_compressor.py:101-112](), [headroom/transforms/kompress_compressor.py:129-138](), [headroom/transforms/kompress_compressor.py:141-162]()

---

## CodeAwareCompressor: AST-Preserving Compression

`CodeAwareCompressor` uses `tree-sitter` to parse source code into an Abstract Syntax Tree (AST), allowing it to selectively compress function bodies while preserving structural elements like signatures and imports [headroom/transforms/code_compressor.py:21-26]().

### Architecture and Extraction

```mermaid
graph TD
    Input["Source Code"]
    
    subgraph "CodeAwareCompressor [headroom/transforms/code_compressor.py]"
        Lang["CodeLanguage Enum<br/>(PYTHON, JS, TS, GO, etc.)"]
        
        subgraph "CodeStructureHandler [headroom/compression/handlers/code_handler.py]"
            Nodes["_STRUCTURAL_NODE_TYPES<br/>import_statement<br/>function_definition<br/>class_definition"]
            Regex["_SIGNATURE_PATTERNS<br/>Fallback Regex"]
        end
        
        Parser["_get_parser(language)<br/>Thread-Local Storage"]
        
        Logic["AST Traversal<br/>(Signature Preservation)"]
    end
    
    Output["CodeCompressionResult<br/>compressed (syntax valid)<br/>original_tokens<br/>compressed_tokens"]
    
    Input --> Lang
    Lang --> Nodes
    Nodes --> Parser
    Parser --> Logic
    Logic --> Output
```
**Diagram: CodeAwareCompressor Architecture**
Sources: [headroom/transforms/code_compressor.py:105-131](), [headroom/compression/handlers/code_handler.py:48-70](), [headroom/compression/handlers/code_handler.py:128-185]()

**Key Features:**
- **Thread Safety:** Uses `threading.local()` to store `tree_sitter.Parser` instances. This is critical because `tree-sitter` parsers are `unsendable` and would crash if accessed from multiple threads in the Headroom proxy [headroom/transforms/code_compressor.py:105-120]().
- **Structural Masking:** `CodeStructureHandler` identifies structural spans (imports, signatures) to be preserved while marking function bodies as compressible [headroom/compression/handlers/code_handler.py:1-15]().
- **Multi-Language Support:** Tier 1 support for Python, JS, TS; Tier 2 for Go, Rust, Java, C, C++, and Perl [headroom/transforms/code_compressor.py:15-19]().
- **Robust Parsing:** Uses a compatibility shim (`_ts_parse`, `_ts_kind`, etc.) to handle API differences between classic `tree-sitter` and modern Rust-bound versions [headroom/compression/handlers/code_handler.py:81-114]().

**Sources:** [headroom/transforms/code_compressor.py:105-120](), [headroom/compression/handlers/code_handler.py:81-114](), [headroom/compression/handlers/code_handler.py:128-185]()

---

## Content Detection & Routing

The `ContentRouter` uses `detect_content_type` to analyze content and select the best compressor. It handles structured data, code, and logs by routing them to specialized implementations [headroom/transforms/content_detector.py:1-14]().

### Detection Logic

The detection engine follows a priority-based sequence [headroom/transforms/content_detector.py:121-181]:
1. **JSON Array:** Detected via `_try_detect_json`, requiring a minimum bulk fraction of 0.6 to avoid claiming prose containing small JSON fragments [headroom/transforms/content_detector.py:143-145](), [headroom/transforms/content_detector.py:191]().
2. **Git Diff:** Recognizes unified and combined diff formats via `_DIFF_HEADER_PATTERN` [headroom/transforms/content_detector.py:60-69]().
3. **Search Results:** Detects `file:line:content` patterns (grep/ripgrep) with a confidence threshold of 0.6 [headroom/transforms/content_detector.py:158-160]().
4. **Build Output:** Identifies compiler/test logs using patterns for `ERROR`, `FAIL`, and stack traces [headroom/transforms/content_detector.py:106-118]().
5. **Source Code:** Uses language-specific regex patterns (e.g., `def` for Python, `func` for Go) to detect programming languages [headroom/transforms/content_detector.py:74-103]().

### Content-to-Compressor Mapping

```mermaid
graph TD
    InputContent["Input Content"]
    
    subgraph "ContentDetector [headroom/transforms/content_detector.py]"
        JSONDetect["_try_detect_json()"]
        DiffDetect["_try_detect_diff()"]
        CodeDetect["_try_detect_code()"]
        LogDetect["_try_detect_log()"]
    end
    
    subgraph "Compressors"
        SmartCrusher["SmartCrusher<br/>(JSON_ARRAY)"]
        CodeAwareCompressor["CodeAwareCompressor<br/>(SOURCE_CODE)"]
        LogCompressor["LogCompressor<br/>(BUILD_OUTPUT)"]
        SearchCompressor["SearchCompressor<br/>(SEARCH_RESULTS)"]
        KompressCompressor["KompressCompressor<br/>(PLAIN_TEXT/ML)"]
    end
    
    InputContent --> JSONDetect
    InputContent --> DiffDetect
    InputContent --> CodeDetect
    InputContent --> LogDetect
    
    JSONDetect -- "ContentType.JSON_ARRAY" --> SmartCrusher
    CodeDetect -- "ContentType.SOURCE_CODE" --> CodeAwareCompressor
    LogDetect -- "ContentType.BUILD_OUTPUT" --> LogCompressor
    InputContent -- "SEARCH_RESULTS" --> SearchCompressor
    InputContent -- "Fallback" --> KompressCompressor
```
**Diagram: Content Detection Decision Flow**
Sources: [headroom/transforms/content_detector.py:24-34](), [headroom/transforms/content_detector.py:121-181](), [headroom/transforms/search_compressor.py:129-137]()

**Sources:** [headroom/transforms/content_detector.py:24-34](), [headroom/transforms/content_detector.py:60-69](), [headroom/transforms/content_detector.py:121-181](), [headroom/transforms/search_compressor.py:129-137]()

---

## Rust-Backed Performance

For high-volume content like search results and logs, Headroom delegates to high-performance Rust implementations via `headroom-core`:

- **SearchCompressor:** A thin Python shim that routes `compress()` calls to the Rust `_RustSearchCompressor`, providing significant speedups for large ripgrep outputs [headroom/transforms/search_compressor.py:1-13](), [headroom/transforms/search_compressor.py:129-171]().
- **LogCompressor:** Routes to `_RustLogCompressor`, which includes a specialized stack-trace state machine that handles chained-exception traces more accurately than regex-based approaches [headroom/transforms/log_compressor.py:20-25](), [headroom/transforms/log_compressor.py:150-190]().

**Sources:** [headroom/transforms/search_compressor.py:1-13](), [headroom/transforms/log_compressor.py:20-25](), [headroom/transforms/log_compressor.py:150-190]()

---

# Page: Text Compression Utilities

# Text Compression Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/__init__.py](benchmarks/__init__.py)
- [benchmarks/bench_latency.py](benchmarks/bench_latency.py)
- [benchmarks/scenarios/conversations.py](benchmarks/scenarios/conversations.py)
- [crates/headroom-core/src/transforms/diff_compressor.rs](crates/headroom-core/src/transforms/diff_compressor.rs)
- [crates/headroom-core/src/transforms/pipeline/offloads/diff_offload.rs](crates/headroom-core/src/transforms/pipeline/offloads/diff_offload.rs)
- [crates/headroom-core/src/transforms/search_compressor.rs](crates/headroom-core/src/transforms/search_compressor.rs)
- [crates/headroom-parity/src/lib.rs](crates/headroom-parity/src/lib.rs)
- [docs/content/docs/benchmarks.mdx](docs/content/docs/benchmarks.mdx)
- [headroom/transforms/content_detector.py](headroom/transforms/content_detector.py)
- [headroom/transforms/diff_compressor.py](headroom/transforms/diff_compressor.py)
- [headroom/transforms/error_detection.py](headroom/transforms/error_detection.py)
- [headroom/transforms/log_compressor.py](headroom/transforms/log_compressor.py)
- [headroom/transforms/search_compressor.py](headroom/transforms/search_compressor.py)
- [scripts/build_rust_extension.sh](scripts/build_rust_extension.sh)
- [tests/parity/fixtures/diff_compressor/066bc82007dc2dd4.json](tests/parity/fixtures/diff_compressor/066bc82007dc2dd4.json)
- [tests/parity/fixtures/diff_compressor/5d950a94b8c22480.json](tests/parity/fixtures/diff_compressor/5d950a94b8c22480.json)
- [tests/parity/fixtures/diff_compressor/66c86f64baebfc3f.json](tests/parity/fixtures/diff_compressor/66c86f64baebfc3f.json)
- [tests/parity/recorder.py](tests/parity/recorder.py)
- [tests/test_ccr_rust_marker_hash_bridge.py](tests/test_ccr_rust_marker_hash_bridge.py)
- [tests/test_compression_safety_rails.py](tests/test_compression_safety_rails.py)
- [tests/test_rust_core_smoke.py](tests/test_rust_core_smoke.py)
- [tests/test_signals_keyword_parity.py](tests/test_signals_keyword_parity.py)
- [tests/test_text_compressors.py](tests/test_text_compressors.py)
- [tests/test_transforms/test_content_router.py](tests/test_transforms/test_content_router.py)
- [tests/test_transforms/test_diff_compressor.py](tests/test_transforms/test_diff_compressor.py)
- [tests/test_transforms/test_diff_compressor_rust_parity.py](tests/test_transforms/test_diff_compressor_rust_parity.py)
- [tests/test_transforms_content_detection.py](tests/test_transforms_content_detection.py)
- [tests/test_transforms_search_compressor.py](tests/test_transforms_search_compressor.py)

</details>



## Purpose and Scope

This page documents specialized text compression utilities for handling non-JSON content types: search results (grep/ripgrep output), build/test logs, and generic plain text. These utilities are high-performance, **Rust-backed components** [headroom/transforms/search_compressor.py:1-13]() [headroom/transforms/log_compressor.py:1-13]() that reduce token bloat while preserving critical information like error indicators and stack traces.

While **SmartCrusher** handles structured JSON data, these utilities focus on line-based content common in developer workflows. They utilize the `signals` architecture in the Rust core for unified importance detection [headroom/transforms/error_detection.py:1-17]().

Sources: [headroom/transforms/search_compressor.py:1-42](), [headroom/transforms/log_compressor.py:1-41](), [headroom/transforms/error_detection.py:1-34]()

---

## Content Type Detection System

The system uses `detect_content_type()` [headroom/transforms/content_detector.py:121-138]() to analyze raw strings and return a `DetectionResult` [headroom/transforms/content_detector.py:38-43]() with confidence scores and metadata.

### ContentType Enum

```mermaid
graph TB
    subgraph "ContentType Enumeration"
        JSON["JSON_ARRAY<br/>(SmartCrusher)"]
        CODE["SOURCE_CODE<br/>(CodeAwareCompressor)"]
        SEARCH["SEARCH_RESULTS<br/>(SearchCompressor)"]
        BUILD["BUILD_OUTPUT<br/>(LogCompressor)"]
        DIFF["GIT_DIFF<br/>(DiffCompressor)"]
        TEXT["PLAIN_TEXT<br/>(TextCompressor)"]
    end
    
    subgraph "Detection Logic"
        Input["Raw Content String"]
        Detector["detect_content_type()"]
        Result["DetectionResult"]
    end
    
    Input --> Detector
    Detector --> Result
    
    Result -.->|content_type| JSON
    Result -.->|content_type| CODE
    Result -.->|content_type| SEARCH
    Result -.->|content_type| BUILD
    Result -.->|content_type| DIFF
    Result -.->|content_type| TEXT
```

### Detection Heuristics

| Content Type | Patterns & Logic | File Reference |
| :--- | :--- | :--- |
| `JSON_ARRAY` | Starts with `[` or is concatenated `{}`. Gated by `_JSON_MIN_BULK_FRACTION`. | [headroom/transforms/content_detector.py:184-191]() |
| `SEARCH_RESULTS` | Detects `file:line:content` format. Uses `_SEARCH_RESULT_PATTERN`. | [headroom/transforms/content_detector.py:47-49]() |
| `BUILD_OUTPUT` | Matches `_LOG_PATTERNS` (ERROR, FAIL, Traceback, stack traces). | [headroom/transforms/content_detector.py:106-118]() |
| `SOURCE_CODE` | Identifies language-specific keywords via `_CODE_PATTERNS`. | [headroom/transforms/content_detector.py:74-103]() |
| `GIT_DIFF` | Matches `_DIFF_HEADER_PATTERN` (including merge-commits). | [headroom/transforms/content_detector.py:60-69]() |

Sources: [headroom/transforms/content_detector.py:24-34](), [headroom/transforms/content_detector.py:47-120](), [tests/test_transforms_content_detection.py:33-185]()

---

## SearchCompressor: grep/ripgrep Results

The `SearchCompressor` [headroom/transforms/search_compressor.py:129-137]() delegates to a Rust implementation [headroom/transforms/search_compressor.py:144-150]() to parse search tool output into structured matches for relevance-based filtering.

### Data Model and Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        Query["User Context: 'find auth error'"]
    end

    subgraph "Code Entity Space"
        SC["SearchCompressor"]
        RS["_RustSearchCompressor"]
        SM["SearchMatch Class"]
        FM["FileMatches Class"]
        CS["CompressionStore (Python)"]
    end

    Query -->|context| SC
    SC -->|delegates| RS
    RS -->|Parses| SM
    SM -->|Groups| FM
    RS -->|If ratio < 0.8| CS
```

### Configuration: SearchCompressorConfig
[headroom/transforms/search_compressor.py:83-101]()

*   `max_matches_per_file` (Default: 5): Limits matches per individual file.
*   `max_total_matches` (Default: 30): Global cap on returned matches.
*   `boost_errors` (Default: True): Prioritizes lines matching error indicators.
*   `enable_ccr` (Default: True): Enables reversible compression via retrieval markers.
*   `group_by_file` (Default: False): Emits path once per file to remove repetition [headroom/transforms/search_compressor.py:95-99]().

Sources: [headroom/transforms/search_compressor.py:129-171](), [tests/test_transforms_search_compressor.py:16-40]()

---

## LogCompressor: Build & Test Logs

`LogCompressor` [headroom/transforms/log_compressor.py:150-157]() is optimized for developer logs. It uses a Rust-backed state machine to handle complex multi-line logs and chained exceptions.

### Compression Strategy

1.  **Format Detection**: Identifies `PYTEST`, `NPM`, `CARGO`, `MAKE`, or `JEST` [headroom/transforms/log_compressor.py:53-62]().
2.  **Stack Trace State Machine**: Rust dispatches per language flavor so blank lines stay inside tracebacks, preventing truncation of chained exceptions [headroom/transforms/log_compressor.py:21-25]().
3.  **Conservative Deduplication**: Normalizes trailing variable regions (hex, digits) while keeping distinct message identifiers [headroom/transforms/log_compressor.py:26-29]().

### Configuration: LogCompressorConfig
[headroom/transforms/log_compressor.py:97-112]()

*   `max_errors` (Default: 10): Total number of errors to preserve.
*   `error_context_lines` (Default: 3): Context lines kept around an error.
*   `max_stack_traces` (Default: 3): Limits preserved full traces.
*   `keep_summary_lines` (Default: True): Protects "Test Summary" sections.

Sources: [headroom/transforms/log_compressor.py:1-41](), [headroom/transforms/log_compressor.py:150-190](), [tests/test_text_compressors.py:178-210]()

---

## TextCompressor: Generic Plain Text

The generic text compression pipeline is designed for plain text content that doesn't fit specialized formats. Its primary function is to preserve "anchors" or important lines within the text while compressing less relevant sections.

### Implementation Details

Generic text handling is orchestrated by the `ContentRouter` and leverages the `tag_protector`. When `detect_content_type()` identifies `ContentType.PLAIN_TEXT`, the system uses generic line-scoring logic derived from the Rust `score_line` implementation [headroom/transforms/error_detection.py:52-68]().

### Importance Scoring

The system identifies important lines using a unified registry of keywords (Error, Warning, Importance, Security) [headroom/transforms/error_detection.py:85-108]().

| Context | Priority Patterns |
| :--- | :--- |
| `SEARCH` | Error, Warning, Importance patterns [headroom/transforms/error_detection.py:112-116]() |
| `DIFF` | Error, Importance, Security patterns [headroom/transforms/error_detection.py:118-122]() |
| `TEXT` | Error, Importance, and Markdown structural prefixes (`#`, `##`, etc.) [headroom/transforms/error_detection.py:126-130]() |

Sources: [headroom/transforms/error_detection.py:52-130](), [headroom/transforms/content_detector.py:181]()

---

## DiffCompressor: Git Diffs

The `DiffCompressor` [headroom/transforms/diff_compressor.py:70-77]() manages verbose `git diff` output. It is a Rust-backed utility that ensures byte-identical parity with the original Python implementation [crates/headroom-core/src/transforms/diff_compressor.rs:15-18]().

### Configuration: DiffCompressorConfig
[headroom/transforms/diff_compressor.py:31-41]() [crates/headroom-core/src/transforms/diff_compressor.rs:77-112]()

*   `max_context_lines` (Default: 2): Trims context lines around `+`/`-` changes.
*   `max_hunks_per_file` (Default: 10): Keeps first, last, and top-scored middle hunks.
*   `max_files` (Default: 20): Limits total files, sorting by change density.
*   `min_lines_for_ccr` (Default: 50): Threshold for attempting compression [crates/headroom-core/src/transforms/diff_compressor.rs:99-105]().

Sources: [headroom/transforms/diff_compressor.py:1-19](), [crates/headroom-core/src/transforms/diff_compressor.rs:1-36](), [tests/test_transforms/test_diff_compressor.py:51-87]()

---

## CCR Integration (Reversible Compression)

All text utilities integrate with the **CCR (Compress-Cache-Retrieve)** system. When the Rust core emits a `cache_key`, the Python shim persists the original payload to the production `CompressionStore` [headroom/transforms/search_compressor.py:181-188]() [headroom/transforms/log_compressor.py:199-201]().

### CCR Persistence Flow

```mermaid
graph TB
    subgraph "Rust Core"
        RC["_RustCompressor.compress()"]
        RK["cache_key (MD5)"]
    end

    subgraph "Python Shim"
        PS["_persist_to_python_ccr()"]
        ST["get_compression_store()"]
    end

    RC -->|returns| RK
    RK --> PS
    PS --> ST
```

### Retrieval Thresholds

| Utility | Min Content Size | Ratio Threshold |
| :--- | :--- | :--- |
| `SearchCompressor` | 10 matches [headroom/transforms/search_compressor.py:94]() | < 0.8 [headroom/transforms/search_compressor.py:168]() |
| `LogCompressor` | 50 lines [headroom/transforms/log_compressor.py:111]() | < 0.5 [headroom/transforms/log_compressor.py:188]() |
| `DiffCompressor` | 50 lines [crates/headroom-core/src/transforms/diff_compressor.rs:105]() | < 0.8 [crates/headroom-core/src/transforms/diff_compressor.rs:111]() |

Sources: [headroom/transforms/search_compressor.py:35-41](), [headroom/transforms/log_compressor.py:35-40](), [headroom/transforms/diff_compressor.py:105-116](), [crates/headroom-core/src/transforms/diff_compressor.rs:99-111]()

---

# Page: CCR: Compress-Cache-Retrieve System

# CCR: Compress-Cache-Retrieve System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/cache/backends/__init__.py](headroom/cache/backends/__init__.py)
- [headroom/cache/backends/base.py](headroom/cache/backends/base.py)
- [headroom/cache/backends/memory.py](headroom/cache/backends/memory.py)
- [headroom/cache/backends/sqlite.py](headroom/cache/backends/sqlite.py)
- [headroom/cache/compression_store.py](headroom/cache/compression_store.py)
- [headroom/ccr/__init__.py](headroom/ccr/__init__.py)
- [headroom/ccr/batch_store.py](headroom/ccr/batch_store.py)
- [headroom/ccr/context_tracker.py](headroom/ccr/context_tracker.py)
- [headroom/ccr/response_handler.py](headroom/ccr/response_handler.py)
- [headroom/ccr/tool_injection.py](headroom/ccr/tool_injection.py)
- [headroom/telemetry/__init__.py](headroom/telemetry/__init__.py)
- [headroom/telemetry/models.py](headroom/telemetry/models.py)
- [headroom/telemetry/toin.py](headroom/telemetry/toin.py)
- [tests/test_cache/test_backends.py](tests/test_cache/test_backends.py)
- [tests/test_cache/test_client_integration.py](tests/test_cache/test_client_integration.py)
- [tests/test_ccr.py](tests/test_ccr.py)
- [tests/test_ccr_context_tracker.py](tests/test_ccr_context_tracker.py)
- [tests/test_ccr_response_handler.py](tests/test_ccr_response_handler.py)
- [tests/test_ccr_response_handler_extra.py](tests/test_ccr_response_handler_extra.py)
- [tests/test_ccr_sqlite_backend.py](tests/test_ccr_sqlite_backend.py)
- [tests/test_ccr_tool_always_on.py](tests/test_ccr_tool_always_on.py)
- [tests/test_ccr_tool_injection.py](tests/test_ccr_tool_injection.py)
- [tests/test_critical_fixes.py](tests/test_critical_fixes.py)
- [tests/test_critical_gaps.py](tests/test_critical_gaps.py)
- [tests/test_proxy/test_anthropic_streaming_ccr_retrieve.py](tests/test_proxy/test_anthropic_streaming_ccr_retrieve.py)
- [tests/test_proxy_ccr.py](tests/test_proxy_ccr.py)
- [tests/test_security_validations.py](tests/test_security_validations.py)
- [tests/test_sse_thinking_blocks.py](tests/test_sse_thinking_blocks.py)
- [tests/test_toin.py](tests/test_toin.py)
- [tests/test_toin_feedback.py](tests/test_toin_feedback.py)
- [tests/test_toin_fixes.py](tests/test_toin_fixes.py)
- [tests/test_toin_full_integration.py](tests/test_toin_full_integration.py)
- [tests/test_toin_integration.py](tests/test_toin_integration.py)
- [tests/test_toin_observation_only.py](tests/test_toin_observation_only.py)

</details>



## Purpose and Scope

This document describes the CCR (Compress-Cache-Retrieve) system, which enables **reversible compression** by caching original content and allowing on-demand retrieval. When `SmartCrusher` or other specialized compressors reduce content, the original data is stored in `CompressionStore` (typically for 30 minutes by default), and the LLM can retrieve it using the `headroom_retrieve` tool. [headroom/cache/compression_store.py:1-8](), [headroom/cache/compression_store.py:51-52]()

This document covers:
- The three-phase CCR architecture (compress, cache, retrieve). [headroom/cache/compression_store.py:192-203]()
- `CompressionStore` implementation and TTL-based eviction. [headroom/cache/compression_store.py:136-177]()
- Tool injection via `CCRToolInjector` and automatic response handling via `CCRResponseHandler`. [headroom/ccr/tool_injection.py:148-167](), [headroom/ccr/response_handler.py:63-75]()
- Multi-turn awareness with `ContextTracker` and proactive expansion. [headroom/ccr/context_tracker.py:93-121]()
- Retrieval endpoints in the proxy server (`/v1/retrieve`). [tests/test_proxy_ccr.py:57-58]()
- The feedback loop that updates TOIN patterns based on retrieval rates. [headroom/cache/compression_store.py:11-13](), [headroom/telemetry/toin.py:46-54]()

**Sources:** [headroom/cache/compression_store.py:1-52](), [headroom/ccr/tool_injection.py:1-12](), [headroom/ccr/response_handler.py:1-12]()

---

## Three-Phase Architecture

CCR operates in three distinct phases that enable aggressive compression without losing information.

### Architecture Diagram

```mermaid
graph TB
    subgraph "Phase 1: Compression [headroom/transforms/]"
        ToolOutput["Tool Output<br/>(JSON/Text/Logs)"]
        Compressor["SmartCrusher (Rust/Python)"]
        Analyze["Relevance Analysis<br/>- Field importance<br/>- Error detection<br/>- Anchor extraction"]
        
        ToolOutput --> Compressor
        Compressor --> Analyze
    end
    
    subgraph "Phase 2: Cache [headroom/cache/]"
        CompStore["CompressionStore.store()"]
        HashGen["Hash Generation<br/>hashlib.sha256"]
        CacheEntry["CompressionEntry<br/>- original_content<br/>- tool_signature_hash<br/>- ttl=1800s"]
        
        Analyze --> CompStore
        CompStore --> HashGen
        HashGen --> CacheEntry
    end
    
    subgraph "Phase 3: Retrieve [headroom/ccr/]"
        LLM["LLM receives<br/>compressed + marker"]
        Decision{"Needs more<br/>detail?"}
        RetrieveTool["headroom_retrieve<br/>(hash)"]
        ResponseHandler["CCRResponseHandler<br/>intercepts tool call"]
        StoreRetrieve["CompressionStore.retrieve()"]
        
        CacheEntry --> LLM
        LLM --> Decision
        Decision -->|Yes| RetrieveTool
        RetrieveTool --> ResponseHandler
        ResponseHandler --> StoreRetrieve
        StoreRetrieve --> CacheEntry
    end
    
    subgraph "Feedback Loop [headroom/telemetry/]"
        RecordAccess["record_access()<br/>Track retrieval event"]
        TOIN["TOIN<br/>record_retrieval()"]
        
        StoreRetrieve --> RecordAccess
        RecordAccess --> TOIN
    end
    
    Marker["Retrieval Marker<br/>[Retrieve more: hash=abc123]"]
    Analyze --> Marker
    Marker --> LLM
```

**Sources:** [headroom/cache/compression_store.py:1-32](), [headroom/ccr/tool_injection.py:1-12](), [headroom/ccr/response_handler.py:63-75](), [headroom/telemetry/toin.py:46-54]()

---

## CompressionStore: The Caching Layer

`CompressionStore` is the core of the CCR architecture. It provides thread-safe storage with TTL-based expiration and LRU-style eviction. [headroom/cache/compression_store.py:192-203]()

### Core Data Model

The store uses `CompressionEntry` to represent cached content:

| Field | Type | Purpose |
|-------|------|---------|
| `hash` | `str` | SHA-256 derived hash of original content. [headroom/cache/compression_store.py:140]() |
| `original_content` | `str` | Full uncompressed data. [headroom/cache/compression_store.py:141]() |
| `compressed_content` | `str` | Compressed version sent to LLM. [headroom/cache/compression_store.py:142]() |
| `original_tokens` | `int` | Token count before compression. [headroom/cache/compression_store.py:143]() |
| `compressed_tokens` | `int` | Token count after compression. [headroom/cache/compression_store.py:144]() |
| `tool_signature_hash` | `str` | Links to TOIN pattern for this tool structure. [headroom/cache/compression_store.py:155]() |
| `compression_strategy` | `str` | Strategy used (e.g., "smart_crusher"). [headroom/cache/compression_store.py:156]() |
| `ttl` | `int` | Time-to-live in seconds (default: 1800). [headroom/cache/compression_store.py:151]() |
| `retrieval_count` | `int` | How many times this entry was retrieved. [headroom/cache/compression_store.py:159]() |
| `search_queries` | `list[str]` | Queries used during retrieval (max 10). [headroom/cache/compression_store.py:160]() |

**Sources:** [headroom/cache/compression_store.py:137-161]()

### Storage Backends

CCR supports pluggable storage backends. The proxy defaults to `SQLiteBackend` for persistence across restarts, while direct SDK usage defaults to `InMemoryBackend`. [headroom/cache/backends/__init__.py:1-10]()

- **SQLiteBackend**: Thread-safe, restart-safe, shared across worker processes. [headroom/cache/backends/__init__.py:5-6]()
- **InMemoryBackend**: High performance, ephemeral. [headroom/cache/backends/__init__.py:9-10]()

**Sources:** [headroom/cache/backends/__init__.py:1-27]()

---

## Context Tracking and Proactive Expansion

`ContextTracker` maintains awareness of compressed content across multiple conversation turns to prevent "context amnesia." [headroom/ccr/context_tracker.py:1-11]()

### Multi-Turn Relevance Analysis
When a new user query arrives, the tracker analyzes it against cached content using BM25-based relevance matching. [headroom/ccr/context_tracker.py:190-204]()

```mermaid
graph LR
    UserQuery["User Query<br/>'What about auth?'"]
    Tracker["ContextTracker.analyze_query()"]
    WorkspaceCheck["Workspace Key Validation<br/>(Security Isolation)"]
    BM25["BM25 Matcher<br/>(against sample_content)"]
    Recommend["ExpansionRecommendation<br/>hash_key=abc123"]
    
    UserQuery --> Tracker
    Tracker --> WorkspaceCheck
    WorkspaceCheck --> BM25
    BM25 --> Recommend
```

- **Security Isolation**: Every `CompressedContext` is tied to a `workspace_key`. Proactive expansion is strictly gated to the current project/CWD to prevent cross-project data leaks. [headroom/ccr/context_tracker.py:38-48](), [headroom/ccr/context_tracker.py:195-204]()
- **Proactive Expansion**: If a query highly matches compressed content (exceeding `relevance_threshold`), the system can expand the context before the LLM even asks. [headroom/ccr/context_tracker.py:80-87]()

**Sources:** [headroom/ccr/context_tracker.py:35-59](), [headroom/ccr/context_tracker.py:71-91](), [headroom/ccr/context_tracker.py:190-204]()

---

## Tool Injection and Markers

When compression occurs, `CCRToolInjector` informs the LLM that more data is available via retrieval markers and tool definitions. [headroom/ccr/tool_injection.py:1-12]()

### Retrieval Markers
Markers are injected into the text stream to signal compressed content.
- **Format**: `[N items compressed to M. Retrieve more: hash=abc123def456...]`. [headroom/ccr/tool_injection.py:49](), [headroom/ccr/tool_injection.py:192]()
- **Parsing**: `CCRToolInjector.scan_for_markers` extracts these hashes from message content blocks. [headroom/ccr/tool_injection.py:160-161]()

### Tool Definitions
The `headroom_retrieve` tool is injected into the request's tools array. It accepts a `hash` parameter. [headroom/ccr/tool_injection.py:25-33]()
- **Anthropic**: Uses `input_schema`. [headroom/ccr/tool_injection.py:67-86]()
- **OpenAI**: Uses `function` and `parameters`. [headroom/ccr/tool_injection.py:42-62]()
- **Google**: Uses `parameters` for Gemini. [headroom/ccr/tool_injection.py:88-106]()

**Sources:** [headroom/ccr/tool_injection.py:25-111](), [headroom/ccr/tool_injection.py:148-192]()

---

## Response Handling and Continuation

The `CCRResponseHandler` intercepts responses, detects `headroom_retrieve` calls, and automatically continues the conversation with the retrieved content. [headroom/ccr/response_handler.py:1-12]()

### Continuation Flow
1. **Detection**: `has_ccr_tool_calls` checks if the LLM emitted a CCR tool call. [headroom/ccr/response_handler.py:99-119]()
2. **Retrieval**: `_execute_retrieval` fetches the original content from the store. [headroom/ccr/response_handler.py:190-199]()
3. **Continuation**: The handler makes a recursive API call to the provider with the tool result, allowing the LLM to complete its response with the full data. [headroom/ccr/response_handler.py:70-75]()
4. **Stripping**: By default, `strip_ccr_from_response` removes the intermediate CCR tool calls from the final response seen by the user. [headroom/ccr/response_handler.py:57]()

**Sources:** [headroom/ccr/response_handler.py:47-61](), [headroom/ccr/response_handler.py:99-119](), [headroom/ccr/response_handler.py:190-204]()

---

## Proxy Endpoints Reference

The `headroom proxy` exposes endpoints for manual or programmatic retrieval. [tests/test_proxy_ccr.py:1-4]()

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/v1/retrieve` | POST | Retrieve by hash. [tests/test_proxy_ccr.py:57-58]() |
| `/v1/retrieve/{hash_key}` | GET | Path-based retrieval. [tests/test_proxy_ccr.py:130-131]() |
| `/v1/retrieve/stats` | GET | Returns store metrics (TTL, entry count, etc.). [tests/test_proxy_ccr.py:159-160]() |

**Error Handling**:
- **CCR_MISS_MESSAGE**: A standard message returned on 404s explaining how to recover (e.g., re-running a command or re-reading a file). [headroom/cache/compression_store.py:127-133]()
- **Expiration**: If an entry exists but is expired, the response includes the age and TTL detail. [headroom/cache/compression_store.py:91-102]()

**Sources:** [tests/test_proxy_ccr.py:57-182](), [headroom/cache/compression_store.py:91-133]()

---

# Page: Intelligent Context Management

# Intelligent Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/cache/prefix_tracker.py](headroom/cache/prefix_tracker.py)
- [headroom/config.py](headroom/config.py)
- [headroom/transforms/content_router.py](headroom/transforms/content_router.py)
- [headroom/transforms/cross_turn_dedup.py](headroom/transforms/cross_turn_dedup.py)
- [headroom/transforms/pipeline.py](headroom/transforms/pipeline.py)
- [headroom/transforms/read_lifecycle.py](headroom/transforms/read_lifecycle.py)
- [headroom/transforms/relevance_split.py](headroom/transforms/relevance_split.py)
- [headroom/transforms/smart_crusher.py](headroom/transforms/smart_crusher.py)
- [tests/test_cache/test_prefix_tracker.py](tests/test_cache/test_prefix_tracker.py)
- [tests/test_cache_control_move_bust.py](tests/test_cache_control_move_bust.py)
- [tests/test_cache_prefix_overlay.py](tests/test_cache_prefix_overlay.py)
- [tests/test_cross_turn_cache_safety.py](tests/test_cross_turn_cache_safety.py)
- [tests/test_cross_turn_dedup.py](tests/test_cross_turn_dedup.py)
- [tests/test_lossless_first_dispatch.py](tests/test_lossless_first_dispatch.py)
- [tests/test_lossless_then_lossy.py](tests/test_lossless_then_lossy.py)
- [tests/test_no_ccr_lossy.py](tests/test_no_ccr_lossy.py)
- [tests/test_proxy/test_anthropic_ccr_deferred_injection.py](tests/test_proxy/test_anthropic_ccr_deferred_injection.py)
- [tests/test_proxy/test_header_safe_transforms.py](tests/test_proxy/test_header_safe_transforms.py)
- [tests/test_proxy_handler_helpers.py](tests/test_proxy_handler_helpers.py)
- [tests/test_proxy_openai_cache_stability.py](tests/test_proxy_openai_cache_stability.py)
- [tests/test_proxy_pipeline_lifecycle.py](tests/test_proxy_pipeline_lifecycle.py)
- [tests/test_proxy_retry_429.py](tests/test_proxy_retry_429.py)
- [tests/test_relevance_split.py](tests/test_relevance_split.py)
- [tests/test_streaming_usage_parser.py](tests/test_streaming_usage_parser.py)
- [tests/test_transforms/test_pipeline_waste_signal_limit.py](tests/test_transforms/test_pipeline_waste_signal_limit.py)
- [tests/test_transforms/test_read_lifecycle.py](tests/test_transforms/test_read_lifecycle.py)
- [tests/test_transforms/test_smart_crusher_attribution.py](tests/test_transforms/test_smart_crusher_attribution.py)
- [tests/test_transforms_content_router.py](tests/test_transforms_content_router.py)

</details>



## Purpose and Scope

This document explains the context management architecture in Headroom. The architecture focuses on **Live-Zone-Only Compression** and **Read Lifecycle Management**. The system optimizes content within the "live zone" (the volatile suffix of a conversation) to maximize token savings while ensuring provider prefix cache stability. It manages the trade-off between aggressive compression and the cost of cache-busting mutations.

**Sources:** [headroom/transforms/pipeline.py:73-77](), [headroom/transforms/read_lifecycle.py:3-13]()

---

## Overview

The context management system operates through the `TransformPipeline`, which orchestrates content optimization while adhering to provider-specific constraints.

### Key Features
1.  **Score-Based Live-Zone Compression**: Uses `ContentRouter` to intelligently select compressors (SmartCrusher, CodeAware, etc.) for content in the volatile part of the prompt. [headroom/transforms/content_router.py:7-20]()
2.  **Read Lifecycle Management**: Detects stale (file edited after read) and superseded (file re-read later) tool outputs, replacing them with compact CCR markers. [headroom/transforms/read_lifecycle.py:3-13]()
3.  **Prefix Stability (Cache Tracking)**: The `PrefixCacheTracker` records provider cache state between turns to freeze already-cached messages and skip redundant compression. [headroom/cache/prefix_tracker.py:12-15]()
4.  **Net-Cost Mutation Gating**: The system ensures that compression only occurs if the token savings outweigh the write penalty or read-discount loss of busting a provider's prefix cache. [headroom/cache/prefix_tracker.py:29-42]()

**Sources:** [headroom/transforms/pipeline.py:64-77](), [headroom/transforms/content_router.py:1-33]()

---

## Core Architecture

### Pipeline Orchestration
The `TransformPipeline` is the central coordinator. It processes messages through a sequence of transforms, ensuring that prefix stabilization and lifecycle management happen before lossy compression.

```mermaid
graph TB
    subgraph "TransformPipeline [headroom/transforms/pipeline.py]"
        TP["TransformPipeline.apply()"]
        TI["ToolResultInterceptor (Stage 0)"]
        CA["CacheAligner (Stage 1)"]
        RL["ReadLifecycleManager (Stage 1.5)"]
        CR["ContentRouter (Stage 2)"]
    end

    subgraph "Context Tracking [headroom/cache/prefix_tracker.py]"
        PT["PrefixCacheTracker"]
        FMC["frozen_message_count"]
    end

    TP --> TI
    TI --> CA
    CA --> RL
    RL --> CR
    
    PT -.->|"Informs"| FMC
    FMC -.->|"Protects"| RL
    FMC -.->|"Protects"| CR
```

**Sources:** [headroom/transforms/pipeline.py:64-77](), [headroom/transforms/pipeline.py:111-147](), [headroom/transforms/read_lifecycle.py:114-128]()

### Implementation Entities

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Orchestrator** | `TransformPipeline` | Manages execution order and circuit-breaker logic. [headroom/transforms/pipeline.py:64]() |
| **Lifecycle Manager** | `ReadLifecycleManager` | Identifies stale/superseded reads to replace with CCR hashes. [headroom/transforms/read_lifecycle.py:99]() |
| **Router** | `ContentRouter` | Analyzes content and selects optimal compressor. [headroom/transforms/content_router.py:24]() |
| **Alignment Manager** | `CacheAligner` | Normalizes system messages for prefix stability. [headroom/transforms/cache_aligner.py:25]() |
| **Cache Tracker** | `PrefixCacheTracker` | Tracks session-scoped provider cache state to prevent cache-busting. [headroom/cache/prefix_tracker.py:16]() |

**Sources:** [headroom/transforms/pipeline.py:64-110](), [headroom/transforms/read_lifecycle.py:99-112](), [headroom/cache/prefix_tracker.py:1-15]()

---

## Context Management Strategies

### Read Lifecycle Management
The `ReadLifecycleManager` performs event-driven analysis of the conversation to identify "dead" context. It classifies tool outputs into three states:
*   **STALE**: The file was edited after the read; the content is factually incorrect. [headroom/transforms/read_lifecycle.py:45]()
*   **SUPERSEDED**: The file was re-read later; the earlier output is redundant. [headroom/transforms/read_lifecycle.py:46]()
*   **FRESH**: The latest read of an untouched file; these are preserved. [headroom/transforms/read_lifecycle.py:44]()

### Strategy Selection (ContentRouter)
The `ContentRouter` acts as the manager for live-zone content blocks. It analyzes content via a Rust-backed detection chain and routes it to specialized compressors.

```mermaid
graph TD
    Start["ContentRouter.compress()"]
    Detect["_detect_content() [Rust-backed]"]
    Strategy{"Strategy Selection"}
    
    Detect --> Strategy
    Strategy -->|"json_array"| SC["SmartCrusher"]
    Strategy -->|"source_code"| CAC["CodeAwareCompressor"]
    Strategy -->|"log"| LC["LogCompressor"]
    Strategy -->|"search_results"| SEC["SearchCompressor"]
    Strategy -->|"plain_text"| KC["KompressCompressor"]
    
    SC --> Result["RouterCompressionResult"]
    CAC --> Result
    LC --> Result
    SEC --> Result
    KC --> Result
```

**Sources:** [headroom/transforms/content_router.py:7-20](), [headroom/transforms/content_router.py:149-153](), [headroom/transforms/smart_crusher.py:145-156]()

---

## Protection Rules

To maintain conversation safety and tool execution integrity, Headroom enforces strict protection rules:

1.  **Prefix Freezing**: Using `PrefixCacheTracker`, Headroom identifies how many messages are already cached by the provider. These messages are "frozen" and skipped by the compression pipeline to avoid cache-busting. [headroom/cache/prefix_tracker.py:12-15](), [headroom/transforms/read_lifecycle.py:143-160]()
2.  **Read-Command Protection**: Commands like `cat`, `head`, or `tail` are identified by `_is_read_command`. Their outputs are protected from lossy compression because the agent needs exact bytes for patching. [headroom/transforms/content_router.py:173-182]()
3.  **Lockfile Protection**: Machine-generated dependency lockfiles (e.g., `package-lock.json`, `Cargo.lock`) are identified by regex and kept compressible while ensuring they don't trigger read-protection logic. [headroom/transforms/content_router.py:138-146]()
4.  **Circuit Breaker**: The `TransformPipeline` monitors for consecutive failures. If a threshold is met, it opens the breaker and passes messages through untouched for a cooldown window. [headroom/transforms/pipeline.py:101-109]()

**Sources:** [headroom/transforms/content_router.py:173-182](), [headroom/cache/prefix_tracker.py:6-15](), [headroom/transforms/pipeline.py:101-109]()

---

## TOIN Integration

The context management logic is augmented by the **Tool Intelligence Network (TOIN)**, which provides learned hints for compression.

*   **Learning Loop**: `SmartCrusher` records successful compression events to TOIN via `toin.record_compression()`, fueling future decision-making for similar tool outputs. [headroom/transforms/smart_crusher.py:23-27]()
*   **Field Semantics**: TOIN helps identify which fields in a JSON array are critical (e.g., error indicators, status codes) vs. those that can be safely dropped during lossy compression. [headroom/transforms/smart_crusher.py:179-180]()
*   **Relevance Scoring**: For JSON arrays, the system uses a `RelevanceScorerConfig` (BM25, Embedding, or Hybrid) to determine which items are most relevant to the current conversation context. [headroom/config.py:104-125]()

**Sources:** [headroom/transforms/smart_crusher.py:23-27](), [headroom/config.py:104-144]()

---

## Source Files

| File | Purpose |
| :--- | :--- |
| [headroom/transforms/pipeline.py]() | Orchestrates the sequence of transforms and implements the circuit breaker. |
| [headroom/transforms/content_router.py]() | Implements intelligent routing between specialized compressors. |
| [headroom/transforms/read_lifecycle.py]() | Manages stale/superseded read detection and replacement. |
| [headroom/cache/prefix_tracker.py]() | Tracks provider prefix cache state to enable cache-aware freezing. |
| [headroom/transforms/smart_crusher.py]() | Rust-backed JSON array compressor with TOIN integration. |
| [headroom/config.py]() | Configuration for relevance scoring and cache alignment. |

**Sources:** [headroom/transforms/pipeline.py:64-77](), [headroom/transforms/content_router.py:1-33](), [headroom/transforms/read_lifecycle.py:1-20](), [headroom/cache/prefix_tracker.py:1-15]()

---

# Page: Proxy Server

# Proxy Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/content/docs/configuration.mdx](docs/content/docs/configuration.mdx)
- [headroom/cli/proxy.py](headroom/cli/proxy.py)
- [headroom/providers/proxy_routes.py](headroom/providers/proxy_routes.py)
- [headroom/proxy/handlers/anthropic.py](headroom/proxy/handlers/anthropic.py)
- [headroom/proxy/handlers/gemini.py](headroom/proxy/handlers/gemini.py)
- [headroom/proxy/handlers/openai.py](headroom/proxy/handlers/openai.py)
- [headroom/proxy/handlers/streaming.py](headroom/proxy/handlers/streaming.py)
- [headroom/proxy/helpers.py](headroom/proxy/helpers.py)
- [headroom/proxy/models.py](headroom/proxy/models.py)
- [headroom/proxy/outcome.py](headroom/proxy/outcome.py)
- [headroom/proxy/server.py](headroom/proxy/server.py)
- [tests/e2e_ws_codex_usage_headers.py](tests/e2e_ws_codex_usage_headers.py)
- [tests/parity/fixtures/codex_openai_contracts/codex-openai-interaction.schema.json](tests/parity/fixtures/codex_openai_contracts/codex-openai-interaction.schema.json)
- [tests/test_cli_proxy_env.py](tests/test_cli_proxy_env.py)
- [tests/test_codex_openai_contract_parity.py](tests/test_codex_openai_contract_parity.py)
- [tests/test_openai_codex_ws_timings.py](tests/test_openai_codex_ws_timings.py)
- [tests/test_provider_proxy_routes.py](tests/test_provider_proxy_routes.py)
- [tests/test_proxy_codex_route_aliases.py](tests/test_proxy_codex_route_aliases.py)
- [tests/test_proxy_google_cloudcode_route_aliases.py](tests/test_proxy_google_cloudcode_route_aliases.py)
- [tests/test_proxy_streaming_ratelimit_headers.py](tests/test_proxy_streaming_ratelimit_headers.py)
- [tests/test_request_outcome.py](tests/test_request_outcome.py)
- [tests/test_ws_http_fallback.py](tests/test_ws_http_fallback.py)
- [wiki/cli.md](wiki/cli.md)
- [wiki/configuration.md](wiki/configuration.md)
- [wiki/macos-deployment.md](wiki/macos-deployment.md)
- [wiki/metrics.md](wiki/metrics.md)
- [wiki/proxy.md](wiki/proxy.md)

</details>



The Proxy Server provides a production-ready, transparent optimization layer that sits between LLM clients and provider APIs. It enables zero-code-change integration by acting as a drop-in replacement for Anthropic, OpenAI, and Gemini API endpoints, automatically applying context optimization transforms to all requests.

**Scope**: This document covers proxy server deployment, configuration, middleware components, and production features. For details on configuration settings, see [Proxy Configuration & Deployment](#4.1). For details on internal middleware, see [Proxy Features & Middleware](#4.2). For proxy-specific CCR features, see [CCR Endpoints & Tool Injection](#4.3). For protocol-specific implementation details, see [Provider Protocol Handlers](#4.4). For authentication and subscription management, see [Auth Mode & Subscription Tracking](#4.5).

---

## Architecture Overview

The proxy server is built on FastAPI and orchestrates multiple optimization and observability components through the `HeadroomProxy` class [headroom/proxy/server.py:204-212](). It uses a mixin-based architecture to handle multiple provider protocols simultaneously, including specialized support for Google Cloud Code and Vertex AI [headroom/proxy/handlers/gemini.py:34-44]().

### Component Hierarchy

```mermaid
graph TB
    CLI["CLI Entry Point<br/>'headroom proxy'"]
    RunServer["run_server()<br/>server.py"]
    
    FastAPI["FastAPI Application<br/>'app'"]
    HeadroomProxy["HeadroomProxy<br/>server.py:204"]
    
    subgraph "Transform Layer"
        TransformPipeline["TransformPipeline<br/>headroom/pipeline.py"]
        ContentRouter["ContentRouter<br/>headroom/transforms.py"]
        SmartCrusher["SmartCrusher<br/>headroom/transforms.py"]
    end
    
    subgraph "Middleware & State"
        SemanticCache["SemanticCache<br/>headroom/proxy/semantic_cache.py"]
        TokenBucketRateLimiter["TokenBucketRateLimiter<br/>headroom/proxy/rate_limiter.py"]
        CostTracker["CostTracker<br/>headroom/proxy/cost.py"]
        PrometheusMetrics["PrometheusMetrics<br/>headroom/proxy/prometheus_metrics.py"]
        RequestLogger["RequestLogger<br/>headroom/proxy/request_logger.py"]
        SavingsTracker["SavingsTracker<br/>headroom/proxy/cost.py"]
    end
    
    subgraph "CCR Components"
        CCRToolInjector["CCRToolInjector<br/>headroom/ccr.py"]
        CCRResponseHandler["CCRResponseHandler<br/>headroom/ccr.py"]
        ContextTracker["ContextTracker<br/>headroom/ccr.py"]
    end
    
    subgraph "Provider Handlers"
        AnthropicHandler["AnthropicHandlerMixin<br/>headroom/proxy/handlers/anthropic.py"]
        OpenAIHandler["OpenAIHandlerMixin<br/>headroom/proxy/handlers/openai.py"]
        GeminiHandler["GeminiHandlerMixin<br/>headroom/proxy/handlers/gemini.py"]
        StreamingMixin["StreamingMixin<br/>headroom/proxy/handlers/streaming.py"]
    end
    
    CLI --> RunServer
    RunServer --> FastAPI
    FastAPI --> HeadroomProxy
    
    HeadroomProxy --> TransformPipeline
    TransformPipeline --> ContentRouter
    
    HeadroomProxy --> SemanticCache
    HeadroomProxy --> TokenBucketRateLimiter
    HeadroomProxy --> CostTracker
    HeadroomProxy --> PrometheusMetrics
    HeadroomProxy --> RequestLogger
    HeadroomProxy --> SavingsTracker
    
    HeadroomProxy --> CCRToolInjector
    HeadroomProxy --> CCRResponseHandler
    HeadroomProxy --> ContextTracker
    
    HeadroomProxy -.-> AnthropicHandler
    HeadroomProxy -.-> OpenAIHandler
    HeadroomProxy -.-> GeminiHandler
    HeadroomProxy -.-> StreamingMixin
```

**Sources**: [headroom/proxy/server.py:204-220](), [headroom/proxy/server.py:107-164](), [headroom/cli/proxy.py:143-213]()

---

## Request Flow

The proxy processes requests through a multi-stage pipeline. A key distinction is the **Optimization Mode** defined in `ProxyConfig.mode` [headroom/proxy/models.py:122]():
- `token`: Prioritize maximum compression; prior turns may be rewritten for max savings [headroom/cli/proxy.py:13]().
- `cache`: Freeze prior turns to maximize provider prefix-cache stability [headroom/proxy/models.py:121]().

```mermaid
sequenceDiagram
    participant Client as "LLM Client<br/>(Claude Code, Cursor)"
    participant Proxy as "HeadroomProxy<br/>handle_openai_chat"
    participant Cache as "SemanticCache"
    participant Pipeline as "TransformPipeline"
    participant Provider as "Upstream Provider<br/>(Anthropic/OpenAI)"
    participant CostTracker as "CostTracker"
    
    Client->>Proxy: POST /v1/chat/completions
    Proxy->>Proxy: Check Rate Limits & Budget
    Proxy->>Cache: get(messages, model)
    alt Cache Hit
        Cache-->>Proxy: CacheEntry
        Proxy-->>Client: Cached Response
    end
    
    Proxy->>Pipeline: apply(messages)
    Note over Pipeline: SmartCrusher, CodeAware,<br/>IntelligentContextManager
    Pipeline-->>Proxy: TransformResult
    
    Proxy->>Provider: Forward Optimized Request
    Provider-->>Proxy: SSE Stream / JSON Response
    
    Proxy->>CostTracker: record_request_outcome()
    Proxy->>Proxy: Log RequestLog
    Proxy-->>Client: Final Response
```

**Sources**: [headroom/proxy/handlers/openai.py:85-110](), [headroom/proxy/handlers/anthropic.py:68-112](), [headroom/proxy/models.py:22-71]()

---

## Configuration System

### ProxyConfig Dataclass
The `ProxyConfig` class consolidates server, optimization, and observability settings [headroom/proxy/models.py:94-218]().

| Category | Parameter | Type | Default | Description |
|----------|-----------|------|---------|-------------|
| **Server** | `port` | `int` | `8787` | Bind port [headroom/proxy/models.py:99]() |
| **Mode** | `mode` | `str` | `"token"` | `token` (compression) or `cache` (stability) [headroom/proxy/models.py:122]() |
| **Optimization**| `optimize`| `bool` | `True` | Enable compression pipeline [headroom/proxy/models.py:125]() |
| **Memory** | `memory_enabled` | `bool` | `False` | Enable persistent user memory [headroom/proxy/models.py:210]() |
| **CCR** | `ccr_inject_tool` | `bool` | `True` | Inject `headroom_retrieve` tool [headroom/proxy/models.py:133]() |
| **Savings** | `savings_profile` | `str` | `None` | Named savings policy (e.g., `agent-90`) [headroom/proxy/models.py:172]() |

### CLI Interface
The `headroom proxy` command exposes these settings via flags [headroom/cli/proxy.py:143-213](). It supports advanced options like `--intercept-tool-results` to opt-in to experimental AST-based outliners [headroom/cli/proxy.py:168-174]().

For details on all available configuration options and deployment patterns, see [Proxy Configuration & Deployment](#4.1).

**Sources**: [headroom/proxy/models.py:94-218](), [headroom/cli/proxy.py:143-213]()

---

## Key Middleware Components

### Durable Savings Tracking
The `CostTracker` persists cumulative proxy compression savings to `proxy_savings.json` [headroom/proxy/server.py:117-124](). It computes savings based on the difference between `input_tokens_original` and `input_tokens_optimized` [headroom/proxy/models.py:31-35]().

### Semantic Caching
`SemanticCache` provides an LRU-based response cache [headroom/proxy/server.py:164](). It compute keys using hashes of normalized request payloads. For details, see [Proxy Features & Middleware](#4.2).

### Memory Integration
`MemoryHandler` provides persistent memory capabilities [headroom/proxy/server.py:144](). It supports different injection modes, notably `live_zone_tail`, which appends retrieved context to the latest user message to preserve provider prefix-cache stability [headroom/proxy/helpers.py:214-224]().

For a comprehensive overview of all proxy features and middleware, see [Proxy Features & Middleware](#4.2).

**Sources**: [headroom/proxy/cost.py:117-124](), [headroom/proxy/helpers.py:214-224](), [headroom/proxy/models.py:22-62]()

---

## CCR Endpoints & Tool Injection

The proxy integrates with the Compress-Cache-Retrieve (CCR) system:
- **Tool Injection**: `CCRToolInjector` adds the `headroom_retrieve` tool to requests [headroom/proxy/server.py:72]().
- **Response Handling**: `CCRResponseHandler` automatically expands retrieval markers in model outputs [headroom/proxy/server.py:72]().
- **Context Tracking**: `ContextTracker` maintains multi-turn awareness for proactive expansion [headroom/proxy/server.py:74]().

For detailed information on these components, see [CCR Endpoints & Tool Injection](#4.3).

**Sources**: [headroom/proxy/server.py:67-78]()

---

## Provider Protocol Handlers

`HeadroomProxy` uses a mixin-based architecture to handle diverse provider protocols:
- **OpenAI**: `OpenAIHandlerMixin` manages Chat Completions and Responses API [headroom/proxy/handlers/openai.py:1-4](). It includes specialized handling for Codex ChatGPT-subscription auth, synthesizing OpenAI-compatible responses for `/v1/models` [headroom/providers/proxy_routes.py:76-88]().
- **Anthropic**: `AnthropicHandlerMixin` handles Messages API and deterministic tool sorting to preserve cache stability [headroom/proxy/handlers/anthropic.py:172-175]().
- **Gemini**: `GeminiHandlerMixin` manages Google Gemini API, including conversion from Gemini's `contents[]` format to internal OpenAI-style `messages[]` [headroom/proxy/handlers/gemini.py:110-136]().
- **Streaming**: `StreamingMixin` provides SSE parsing and online usage tracking for all providers [headroom/proxy/handlers/streaming.py:63-68]().

For a detailed explanation of each provider's handler, see [Provider Protocol Handlers](#4.4).

**Sources**: [headroom/proxy/handlers/openai.py:1-4](), [headroom/proxy/handlers/anthropic.py:1-4](), [headroom/proxy/handlers/gemini.py:1-4](), [headroom/proxy/handlers/streaming.py:63-68]()

---

## Auth Mode & Subscription Tracking

The proxy implements a tiered authentication system handled via `AuthMode` [headroom/proxy/handlers/openai.py:54-58]().
- **Copilot Auth**: Supports GitHub Copilot API auth and upstream URL building [headroom/proxy/handlers/openai.py:47-51]().
- **Codex Auth**: Handles ChatGPT-subscription OAuth, specifically intercepting `/v1/models` to avoid 403 errors from upstream [headroom/providers/proxy_routes.py:76-88]().
- **Subscription Tracking**: Tracks quota management for GitHub Copilot and Anthropic OAuth accounts [headroom/proxy/server.py:168-174]().

For a detailed explanation of the authentication modes, see [Auth Mode & Subscription Tracking](#4.5).

**Sources**: [headroom/proxy/server.py:168-174](), [headroom/providers/proxy_routes.py:76-88](), [headroom/proxy/handlers/openai.py:47-58]()

---

## Observability & Dashboard

The proxy includes a built-in dashboard [headroom/proxy/server.py:84](). It provides real-time visualization of:
- **Compression Savings**: Tracks tokens saved per request and cumulative session totals [headroom/proxy/models.py:34-35]().
- **Latency**: Measures `optimization_latency_ms` and `total_latency_ms` [headroom/proxy/models.py:38-39]().
- **Prometheus**: Exports counters and histograms for monitoring [headroom/proxy/server.py:160]().

**Sources**: [headroom/proxy/server.py:84](), [headroom/proxy/models.py:22-71](), [headroom/proxy/prometheus_metrics.py:1-10]()

---

## Production Considerations

### Performance & Limits
The proxy enforces strict safety limits to ensure stability [headroom/proxy/server.py:125-132]():
- `MAX_REQUEST_BODY_SIZE`: Limits incoming payload size [headroom/proxy/server.py:130]().
- `MAX_SSE_BUFFER_SIZE`: Caps memory usage for streaming response parsing [headroom/proxy/server.py:131]().
- `COMPRESSION_TIMEOUT_SECONDS`: Prevents optimization from blocking the request indefinitely [headroom/proxy/server.py:126]().

### Backpressure
The CLI supports `--limit-concurrency` and `--max-connections` to manage upstream load [headroom/cli/proxy.py:166-181](). For Anthropic, it can enforce pre-upstream backpressure to prevent cold-start storms [headroom/cli/proxy.py:202-210]().

**Sources**: [headroom/proxy/server.py:125-132](), [headroom/cli/proxy.py:166-210]()

---

# Page: Proxy Configuration & Deployment

# Proxy Configuration & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [docs/content/docs/configuration.mdx](docs/content/docs/configuration.mdx)
- [headroom/_version.py](headroom/_version.py)
- [headroom/cli/doctor.py](headroom/cli/doctor.py)
- [headroom/cli/proxy.py](headroom/cli/proxy.py)
- [headroom/observability/metrics.py](headroom/observability/metrics.py)
- [headroom/proxy/handlers/anthropic.py](headroom/proxy/handlers/anthropic.py)
- [headroom/proxy/handlers/gemini.py](headroom/proxy/handlers/gemini.py)
- [headroom/proxy/handlers/openai.py](headroom/proxy/handlers/openai.py)
- [headroom/proxy/handlers/streaming.py](headroom/proxy/handlers/streaming.py)
- [headroom/proxy/helpers.py](headroom/proxy/helpers.py)
- [headroom/proxy/models.py](headroom/proxy/models.py)
- [headroom/proxy/outcome.py](headroom/proxy/outcome.py)
- [headroom/proxy/server.py](headroom/proxy/server.py)
- [tests/test_cli_doctor.py](tests/test_cli_doctor.py)
- [tests/test_cli_proxy_env.py](tests/test_cli_proxy_env.py)
- [tests/test_docker_compose_persistence.py](tests/test_docker_compose_persistence.py)
- [tests/test_package_init_lazy.py](tests/test_package_init_lazy.py)
- [tests/test_proxy_healthchecks.py](tests/test_proxy_healthchecks.py)
- [tests/test_request_outcome.py](tests/test_request_outcome.py)
- [wiki/cli.md](wiki/cli.md)
- [wiki/configuration.md](wiki/configuration.md)
- [wiki/macos-deployment.md](wiki/macos-deployment.md)
- [wiki/metrics.md](wiki/metrics.md)
- [wiki/proxy.md](wiki/proxy.md)

</details>



## Purpose and Scope

This page details the configuration and deployment of the Headroom proxy server, a production-ready FastAPI application that provides transparent LLM optimization as an HTTP proxy. The proxy intercepts requests to LLM APIs (OpenAI, Anthropic, Gemini, and Cloud Code), applies the transform pipeline, and forwards optimized requests.

The proxy is designed for high reliability, featuring a "fail-loud" startup check for the Rust core extension, bounded concurrency for pre-upstream work to prevent replay storms, and comprehensive health monitoring.

**Sources:** [headroom/proxy/server.py:1-22](), [headroom/proxy/server.py:190-204]()

---

## ProxyConfig Dataclass

The `ProxyConfig` dataclass [headroom/proxy/models.py:94-219]() controls all aspects of proxy behavior. It uses sensible defaults for immediate productivity while allowing fine-grained customization of backends, optimization strategies, and observability.

### Configuration Structure

```mermaid
graph TB
    ProxyConfig["ProxyConfig dataclass<br/>(headroom/proxy/models.py:94)"]
    
    subgraph "Server & Backend"
        ServerHost["host: str = '127.0.0.1'"]
        ServerPort["port: int = 8787"]
        AnthropicURL["anthropic_api_url: str | None"]
        OpenAIURL["openai_api_url: str | None"]
        GeminiURL["gemini_api_url: str | None"]
        CloudCodeURL["cloudcode_api_url: str | None"]
        BackendType["backend: 'anthropic'|'litellm-*'|'anyllm'"]
        BedrockRegion["bedrock_region: str = 'us-west-2'"]
        AnyLLMProvider["anyllm_provider: str = 'openai'"]
    end
    
    subgraph "Optimization Settings"
        Optimize["optimize: bool = True"]
        ImageOptimize["image_optimize: bool = True"]
        MinTokens["min_tokens_to_crush: int = 500"]
        MaxItemsAfterCrush["max_items_after_crush: int = 50"]
        KeepTurns["keep_last_turns: int = 4"]
        Mode["mode: 'token'|'cache'"]
        CodeAwareEnabled["code_aware_enabled: bool = False"]
        DisableKompress["disable_kompress: bool = False"]
        ForceKompressAll["force_kompress_all: bool = False"]
        Lossless["lossless: bool = False"]
    end
    
    subgraph "CCR Settings"
        CCRInjectTool["ccr_inject_tool: bool = True"]
        CCRInjectSystemInstructions["ccr_inject_system_instructions: bool = False"]
        CCRHandleResponses["ccr_handle_responses: bool = True"]
        CCRMaxRetrievalRounds["ccr_max_retrieval_rounds: int = 3"]
        CCRContextTracking["ccr_context_tracking: bool = True"]
        CCRProactiveExpansion["ccr_proactive_expansion: bool = True"]
        CCRMaxProactiveExpansions["ccr_max_proactive_expansions: int = 2"]
    end
    
    subgraph "Memory System"
        MemEnabled["memory_enabled: bool = False"]
        MemBackend["memory_backend: 'local'|'qdrant-neo4j'"]
        MemDBPath["memory_db_path: str = ''"]
        MemInjectTools["inject_tools: bool = True"]
        MemInjectContext["inject_context: bool = True"]
        MemTopK["top_k: int = 10"]
        MemMinSimilarity["min_similarity: float = 0.3"]
        MemStorageMode["storage_mode: MemoryStorageMode = PROJECT"]
        MemStorageRoot["storage_root: str = ''"]
        MemQdrantURL["qdrant_url: str | None"]
        MemQdrantHost["qdrant_host: str"]
        MemQdrantPort["qdrant_port: int"]
        MemQdrantAPIKey["qdrant_api_key: str | None"]
        MemNeo4jURI["neo4j_uri: str = 'neo4j://localhost:7687'"]
    end

    ProxyConfig --> ServerHost
    ProxyConfig --> AnthropicURL
    ProxyConfig --> Optimize
    ProxyConfig --> CCRInjectTool
    ProxyConfig --> MemEnabled
```

**Sources:** [headroom/proxy/models.py:94-219](), [headroom/proxy/memory_handler.py:119-165]()

### Configuration Categories

| Category | Fields | Default | Description |
|----------|--------|---------|-------------|
| **Server** | `host`, `port`, `anthropic_api_url`, `openai_api_url`, `gemini_api_url`, `cloudcode_api_url` | `127.0.0.1:8787` | Network binding and custom upstream API URLs [headroom/proxy/models.py:98-105](). |
| **Backend** | `backend`, `bedrock_region`, `bedrock_profile`, `anyllm_provider` | `anthropic`, `us-west-2`, `None`, `openai` | Upstream LLM routing and provider-specific settings [headroom/proxy/models.py:107-118](). |
| **Optimization** | `optimize`, `image_optimize`, `min_tokens_to_crush`, `max_items_after_crush`, `keep_last_turns`, `mode`, `code_aware_enabled`, `disable_kompress`, `force_kompress_all`, `lossless` | Enabled | `token` (max savings) vs `cache` (prefix stability), image optimization, and lossy/lossless toggles [headroom/proxy/models.py:125-185](). |
| **CCR** | `ccr_inject_tool`, `ccr_inject_system_instructions`, `ccr_handle_responses`, `ccr_max_retrieval_rounds`, `ccr_context_tracking`, `ccr_proactive_expansion`, `ccr_max_proactive_expansions` | Enabled | Compress-Cache-Retrieve system for tool injection and response handling [headroom/proxy/models.py:133-147](). |
| **Memory** | `enabled`, `backend`, `db_path`, `inject_tools`, `inject_context`, `top_k`, `min_similarity`, `storage_mode`, `qdrant_url`, `qdrant_host`, `qdrant_port`, `qdrant_api_key`, `neo4j_uri` | Disabled | Persistent memory configuration, including backend selection (local SQLite, Qdrant+Neo4j) and injection modes [headroom/proxy/memory_handler.py:119-165](). |

**Sources:** [headroom/proxy/models.py:94-219](), [headroom/proxy/memory_handler.py:119-165]()

---

## CLI Usage

The `headroom proxy` command [headroom/cli/proxy.py:143-219]() starts the proxy server. It maps CLI flags directly to `ProxyConfig` attributes.

### Basic Usage

```bash
# Start on default port (8787)
headroom proxy

# Custom port and optimization mode
headroom proxy --port 8080 --mode cache

# Disable ML-based compression (Kompress) but keep structural compressors
headroom proxy --disable-kompress
```

**Sources:** [headroom/cli/proxy.py:143-219]()

### Environment Variables

The CLI and proxy runtime support several environment variables for configuration:
- `HEADROOM_HOST` / `HEADROOM_PORT`: Binding configuration [headroom/cli/proxy.py:147-156]().
- `HEADROOM_MODE`: Optimization mode (`token` or `cache`) [headroom/proxy/models.py:122]().
- `HEADROOM_CONTEXT_TOOL`: Selects the context tool (`rtk` or `lean-ctx`) [headroom/cli/proxy.py:105]().
- `HEADROOM_MEMORY_INJECTION_MODE`: Controls how memory context is injected (`live_zone_tail` or `disabled`) [headroom/proxy/helpers.py:215-224]().
- `HEADROOM_BACKGROUND_COMPRESSION`: Enables off-path background compression for large contexts [CHANGELOG.md:31]().
- `HEADROOM_HTTP_PROXY`: Sets provider-only HTTP proxy routing [CHANGELOG.md:26]().

**Sources:** [headroom/cli/proxy.py:105-156](), [headroom/proxy/helpers.py:215-224](), [CHANGELOG.md:26-31]()

---

## HeadroomProxy Initialization

The `HeadroomProxy` class [headroom/proxy/server.py:218-245]() is the core orchestration layer. It inherits from multiple mixins (`OpenAIHandlerMixin`, `AnthropicHandlerMixin`, `GeminiHandlerMixin`, `StreamingMixin`) to handle different provider protocols.

### Initialization Flow

```mermaid
graph TD
    A["CLI headroom proxy command"] --> B["FastAPI create_app(config)"]
    B --> C["HeadroomProxy.__init__ (headroom/proxy/server.py:218)"]
    C --> D["_check_rust_core() (headroom/proxy/server.py:207)"]
    D -- "Rust Core OK" --> E["Initialize Provider Runtime (build_proxy_provider_runtime)"]
    E --> G["Initialize TransformPipeline (headroom/transforms/pipeline.py)"]
    E --> I["Initialize MemoryHandler (headroom/proxy/memory_handler.py)"]
    E --> J["Initialize CCR Components (CCRToolInjector, CCRResponseHandler, ContextTracker)"]
    
    subgraph Handlers["Provider Handlers"]
        Q["OpenAIHandlerMixin (headroom/proxy/handlers/openai.py)"]
        R["AnthropicHandlerMixin (headroom/proxy/handlers/anthropic.py)"]
        S["GeminiHandlerMixin (headroom/proxy/handlers/gemini.py)"]
    end

    C --> Handlers
```

**Sources:** [headroom/proxy/server.py:204-245](), [headroom/proxy/memory_handler.py:166-185](), [headroom/proxy/handlers/openai.py:1-4](), [headroom/proxy/handlers/anthropic.py:68](), [headroom/proxy/handlers/gemini.py:31-32]()

---

## Startup Process

The startup process involves verifying native extensions and binding the port. A critical safety check [headroom/proxy/server.py:207-215]() ensures `headroom._core` (the Rust extension) is loadable. If not, the proxy fails to start to prevent silent performance degradation.

### Startup Sequence

```mermaid
sequenceDiagram
    participant CLI as "headroom proxy"
    participant FastAPI as "FastAPI App"
    participant Proxy as "HeadroomProxy"
    participant Rust as "Rust Core (_core)"
    
    CLI->>FastAPI: create_app(config)
    FastAPI->>Proxy: __init__()
    Proxy->>Rust: _check_rust_core()
    Note over Rust: Verify .so/.pyd loadability
    alt Rust Missing
        Rust-->>Proxy: ImportError
        Proxy-->>CLI: sys.exit(78)
        Note over CLI: "Fail-loud" exit (EX_CONFIG)
    else Rust OK
        Rust-->>Proxy: Success
        Proxy->>Proxy: Initialize Subsystems
        CLI->>FastAPI: uvicorn.run()
    end
```

**Sources:** [headroom/proxy/server.py:204-215]()

---

## Production Deployment

### Docker Deployment

The official `Dockerfile` [Dockerfile:1-185]() uses a multi-stage build to compile Rust extensions and produce a slim runtime image.

1.  **Build Stage**: Installs Rust toolchain and `uv`, then compiles the `headroom._core` extension and the native `headroom-proxy` binary [Dockerfile:7-154]().
2.  **Runtime Stage (`runtime-slim-base`)**: A `python-slim` base containing the site-packages, the `headroom` CLI, and the native Rust proxy [Dockerfile:156-185]().

```bash
# Example Docker run command
docker run -p 8787:8787 \
  -e ANTHROPIC_API_KEY=sk-... \
  -e HEADROOM_HOST=0.0.0.0 \
  headroom-ai/proxy
```

**Sources:** [Dockerfile:7-185]()

### Backpressure & Resilience

To prevent "replay storms" from exhausting resources, the proxy implements an `anthropic_pre_upstream_sem` [headroom/proxy/server.py:230-245](). This semaphore limits the number of requests performing heavy local work (parsing, compression, memory lookup) concurrently.

**Sources:** [headroom/proxy/server.py:230-245]()

### Health and Stats Endpoints

The proxy exposes several diagnostic and observability endpoints:
- `/readyz`: Liveness and readiness check.
- `/stats`: Returns current session and lifetime savings metrics [CHANGELOG.md:22]().
- `/stats-history`: Returns historical savings data [CHANGELOG.md:34]().
- `/dashboard`: An HTML dashboard (Alpine.js + HTMX) for visual monitoring [headroom/proxy/server.py:84]().

**Sources:** [headroom/proxy/server.py:84](), [CHANGELOG.md:22-34]()

---

# Page: Proxy Features & Middleware

# Proxy Features & Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [headroom/cli/perf.py](headroom/cli/perf.py)
- [headroom/cli/proxy.py](headroom/cli/proxy.py)
- [headroom/dashboard/templates/dashboard.html](headroom/dashboard/templates/dashboard.html)
- [headroom/perf/__init__.py](headroom/perf/__init__.py)
- [headroom/perf/analyzer.py](headroom/perf/analyzer.py)
- [headroom/pricing/litellm_pricing.py](headroom/pricing/litellm_pricing.py)
- [headroom/proxy/cost.py](headroom/proxy/cost.py)
- [headroom/proxy/handlers/anthropic.py](headroom/proxy/handlers/anthropic.py)
- [headroom/proxy/handlers/gemini.py](headroom/proxy/handlers/gemini.py)
- [headroom/proxy/handlers/openai.py](headroom/proxy/handlers/openai.py)
- [headroom/proxy/handlers/streaming.py](headroom/proxy/handlers/streaming.py)
- [headroom/proxy/helpers.py](headroom/proxy/helpers.py)
- [headroom/proxy/models.py](headroom/proxy/models.py)
- [headroom/proxy/outcome.py](headroom/proxy/outcome.py)
- [headroom/proxy/prometheus_metrics.py](headroom/proxy/prometheus_metrics.py)
- [headroom/proxy/rate_limiter.py](headroom/proxy/rate_limiter.py)
- [headroom/proxy/savings_tracker.py](headroom/proxy/savings_tracker.py)
- [headroom/proxy/server.py](headroom/proxy/server.py)
- [tests/test_cli_perf_format.py](tests/test_cli_perf_format.py)
- [tests/test_cli_proxy_env.py](tests/test_cli_proxy_env.py)
- [tests/test_cost_tracker_counterfactual.py](tests/test_cost_tracker_counterfactual.py)
- [tests/test_dashboard_cache_lifetime_playwright.py](tests/test_dashboard_cache_lifetime_playwright.py)
- [tests/test_dashboard_cache_ttl_playwright.py](tests/test_dashboard_cache_ttl_playwright.py)
- [tests/test_pricing_litellm.py](tests/test_pricing_litellm.py)
- [tests/test_proxy_cache_ttl_metrics.py](tests/test_proxy_cache_ttl_metrics.py)
- [tests/test_proxy_dashboard_stats_cache.py](tests/test_proxy_dashboard_stats_cache.py)
- [tests/test_proxy_project_savings.py](tests/test_proxy_project_savings.py)
- [tests/test_proxy_savings_history.py](tests/test_proxy_savings_history.py)
- [tests/test_proxy_streaming_resilience.py](tests/test_proxy_streaming_resilience.py)
- [tests/test_request_outcome.py](tests/test_request_outcome.py)

</details>



This document details the middleware-level features that the Headroom proxy provides to ensure production-ready operation: semantic caching with LRU eviction, token bucket rate limiting, cost tracking with budget enforcement, request logging, and observability via Prometheus metrics. These features wrap around the core optimization pipeline to provide a complete LLM proxy solution.

For information about proxy configuration and deployment, see section 4.1. For CCR-specific endpoints and tool injection, see section 4.3.

---

## Middleware Architecture Overview

The proxy implements a layered middleware architecture where each layer handles a specific cross-cutting concern. All requests flow through these layers before reaching the optimization pipeline and the upstream LLM provider.

### Middleware Request Flow

```mermaid
flowchart TD
    Request["Incoming Request<br/>/v1/messages or<br/>/v1/chat/completions"]
    
    RequestSize["Request Size Check<br/>MAX_REQUEST_BODY_SIZE<br/>10MB limit"]
    
    RateLimit["Rate Limiter<br/>TokenBucketRateLimiter<br/>check_request()<br/>check_tokens()"]
    
    Budget["Budget Check<br/>CostTracker<br/>check_budget()"]
    
    Cache["Semantic Cache<br/>SemanticCache<br/>get()"]
    
    CacheHit{"Cache<br/>Hit?"}
    
    Optimization["Transform Pipeline<br/>(See section 3.1)"]
    
    UpstreamAPI["Upstream LLM API<br/>Anthropic/OpenAI"]
    
    CostRecord["Cost Recording<br/>record_tokens()<br/>record_compression_savings()"]
    
    CacheStore["Cache Storage<br/>SemanticCache<br/>set()"]
    
    Metrics["Metrics Recording<br/>PrometheusMetrics<br/>record_request()"]
    
    Logger["Request Logging<br/>RequestLogger<br/>log()"]
    
    Response["Response to Client"]
    
    Request --> RequestSize
    RequestSize -->|"≤ 10MB"| RateLimit
    RequestSize -->|"> 10MB"| Error413["413 Request Too Large"]
    
    RateLimit -->|Allowed| Budget
    RateLimit -->|"Rate Limited"| Error429["429 Too Many Requests"]
    
    Budget -->|"Within Budget"| Cache
    Budget -->|"Budget Exceeded"| Error429Budget["429 Budget Exceeded"]
    
    Cache --> CacheHit
    
    CacheHit -->|Yes| Metrics
    CacheHit -->|No| Optimization
    
    Optimization --> UpstreamAPI
    
    UpstreamAPI --> CostRecord
    CostRecord --> CacheStore
    CacheStore --> Metrics
    
    Metrics --> Logger
    Logger --> Response
```

Sources: `[headroom/proxy/server.py:1139-1586]()`, `[headroom/proxy/rate_limiter.py:65-92]()`, `[headroom/proxy/cost.py:187-217]()`

---

## Semantic Cache

The `SemanticCache` `[headroom/proxy/semantic_cache.py:24-143]()` provides content-based caching with LRU eviction to avoid redundant LLM calls. Cache keys are computed from message content and model name, allowing exact-match retrieval of previous responses.

### Cache Implementation Details

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Data Structure | `OrderedDict[str, CacheEntry]` | O(1) LRU operations via `move_to_end()` and `popitem()` `[headroom/proxy/semantic_cache.py:34-35]()` |
| Key Generation | SHA256 hash of normalized messages + model | Content-addressable caching `[headroom/proxy/semantic_cache.py:37-47]()` |
| Eviction Strategy | LRU with TTL expiration | Remove oldest entries when at capacity `[headroom/proxy/semantic_cache.py:85-87]()` |
| Max Entries | Configurable (default: 1,000) | Prevent unbounded memory growth `[headroom/proxy/models.py:163-164]()` |
| TTL | Configurable (default: 3,600s = 1 hour) | Expire stale responses `[headroom/proxy/models.py:162-163]()` |
| Concurrency | `asyncio.Lock` | Thread-safe operations `[headroom/proxy/semantic_cache.py:35]()` |

### Cache Key Computation

```mermaid
flowchart LR
    Messages["messages: list[dict]<br/>model: str"]
    
    Normalize["Normalize to JSON<br/>json.dumps(<br/>  sort_keys=True)"]
    
    Hash["SHA256 Hash<br/>hashlib.sha256()"]
    
    Key["Cache Key<br/>(32-char hex)"]
    
    Messages --> Normalize
    Normalize --> Hash
    Hash --> Key
```

The cache key is deterministic and includes both the messages and model name to ensure that different models don't share cache entries, even for identical prompts `[headroom/proxy/semantic_cache.py:37-47]()`.

### Cache Operations

**Get Operation** (with automatic expiration):
1. Compute cache key from messages + model.
2. Acquire lock for thread safety `[headroom/proxy/semantic_cache.py:52]()`.
3. Check if entry exists.
4. Validate TTL: `age = (datetime.now() - entry.created_at).total_seconds()` `[headroom/proxy/semantic_cache.py:59-60]()`.
5. If expired: delete entry and return `None` `[headroom/proxy/semantic_cache.py:61-62]()`.
6. If valid: increment `hit_count`, move to end (LRU), return entry `[headroom/proxy/semantic_cache.py:64-67]()`.

**Set Operation** (with LRU eviction):
1. Compute cache key.
2. Acquire lock `[headroom/proxy/semantic_cache.py:80]()`.
3. If key exists: remove it first to update position `[headroom/proxy/semantic_cache.py:82-83]()`.
4. While at capacity: `popitem(last=False)` to remove oldest `[headroom/proxy/semantic_cache.py:86-87]()`.
5. Insert new entry at end `[headroom/proxy/semantic_cache.py:89-95]()`.

Sources: `[headroom/proxy/semantic_cache.py:49-95]()`

---

## Token Bucket Rate Limiter

The `TokenBucketRateLimiter` `[headroom/proxy/rate_limiter.py:23-102]()` implements a token bucket algorithm to enforce both request-level and token-level rate limits on a per-key basis (typically per API key or IP address).

### Rate Limiter Architecture

```mermaid
classDiagram
    class RateLimitState {
        +float tokens
        +float last_update
    }
    
    class TokenBucketRateLimiter {
        +int requests_per_minute
        +int tokens_per_minute
        +dict~str, RateLimitState~ _request_buckets
        +dict~str, RateLimitState~ _token_buckets
        +asyncio.Lock _lock
        +check_request(key) tuple[bool, float]
        +check_tokens(key, token_count) tuple[bool, float]
        +stats() dict
        -_refill(state, rate_per_minute) float
    }
    
    TokenBucketRateLimiter --> RateLimitState : maintains per-key
```

Sources: `[headroom/proxy/rate_limiter.py:23-41]()`

### Token Bucket Algorithm

The token bucket algorithm allows bursts while enforcing long-term rate limits:

1.  **Refill**: Tokens are added continuously based on elapsed time `[headroom/proxy/rate_limiter.py:56-63]()`.
2.  **Consumption**: Each request consumes tokens.
3.  **Rejection**: Requests are rejected if insufficient tokens available, returning a wait time `[headroom/proxy/rate_limiter.py:78-79]()`.
4.  **Cleanup**: To prevent DoS via spoofed keys, the limiter cleans up stale buckets (unused for 10 mins) when `MAX_RATE_LIMITER_BUCKETS` (1000) is exceeded `[headroom/proxy/rate_limiter.py:43-54]()`, `[headroom/proxy/rate_limiter.py:69-70]()`.

Sources: `[headroom/proxy/rate_limiter.py:43-92]()`

---

## Cost Tracking & Budget Enforcement

The `CostTracker` `[headroom/proxy/cost.py:1-217]()` and `SavingsTracker` `[headroom/proxy/savings_tracker.py:112-215]()` estimate costs in USD and track cumulative savings.

### Cost Tracking & Economics

Headroom tracks provider-specific cache economics to calculate dollar savings from prefix caching.

| Provider | Read Multiplier | Write Multiplier | Logic |
|----------|-----------------|------------------|-------|
| Anthropic | 0.1x | 1.25x | Explicit breakpoints, 5-min TTL `[headroom/proxy/cost.py:49-53]()` |
| OpenAI | 0.5x | 1.0x | Automatic, no TTL control `[headroom/proxy/cost.py:54-58]()` |
| Gemini | 0.1x | 1.0x | Explicit cachedContent `[headroom/proxy/cost.py:59-63]()` |
| Bedrock | 0.1x | 1.25x | Same as Anthropic (Bedrock) `[headroom/proxy/cost.py:64-68]()` |

### Pricing Data Sources

Headroom uses `litellm` (if available) to resolve model pricing dynamically `[headroom/proxy/savings_tracker.py:40-60]()`.

1.  **Model Resolution**: Resolves model names (e.g., `gpt-4o`) to provider-prefixed names (e.g., `openai/gpt-4o`) for LiteLLM compatibility `[headroom/proxy/savings_tracker.py:162-196]()`.
2.  **Cost Estimation**: Estimates input spend using provider cache pricing when breakdown is available `[headroom/proxy/cost.py:149-155]()`.
3.  **Caching**: Resolved model names are used to fetch list prices via `litellm.model_cost` `[headroom/proxy/savings_tracker.py:208-209]()`.

Sources: `[headroom/proxy/savings_tracker.py:40-60]()`, `[headroom/proxy/cost.py:48-69]()`, `[headroom/proxy/cost.py:149-155]()`, `[headroom/proxy/savings_tracker.py:162-196]()`

### Durable Savings Tracking

The `SavingsTracker` persists cumulative savings to a local JSON file (`proxy_savings.json`) so data survives restarts `[headroom/proxy/savings_tracker.py:1-6]()`.

-   **Schema Versioning**: Currently uses version 4 `[headroom/proxy/savings_tracker.py:31]()`.
-   **History Retention**: Configurable max points (default 5000) and age (default 365 days) `[headroom/proxy/savings_tracker.py:32-35]()`.
-   **Normalization**: Handles local timestamps and ensures UTC normalization `[headroom/proxy/savings_tracker.py:81-94]()`.
-   **Atomic Writes**: Uses atomic renames and `fsync` on POSIX to ensure durability `[CHANGELOG.md:12-17]()`.

Sources: `[headroom/proxy/savings_tracker.py:28-38]()`, `[headroom/proxy/savings_tracker.py:112-215]()`, `[CHANGELOG.md:12-17]()`

---

## Prometheus Metrics

The `PrometheusMetrics` class `[headroom/proxy/prometheus_metrics.py:62-183]()` provides observability through industry-standard Prometheus metrics.

### Key Metrics and Concurrency

| Metric Category | Features |
|-----------------|----------|
| **Request Tracking** | Counts by provider, model, and stack (via `X-Headroom-Stack`) `[headroom/proxy/prometheus_metrics.py:71-78]()`. |
| **Performance** | Latency, TTFB (Time to First Byte), and Headroom overhead `[headroom/proxy/prometheus_metrics.py:139-155]()`. |
| **Cache Metrics** | Tracks cache hits, busts, and tokens lost due to compression-induced busts `[headroom/proxy/prometheus_metrics.py:187-210]()`. |
| **Strategy Metrics** | Counts compressions and tokens saved by specific strategy tags (e.g. `smart_crusher`) `[headroom/proxy/prometheus_metrics.py:98-107]()`. |
| **Throughput** | Surface rolling and current token throughput (active/wall-clock input, effective forward) `[CHANGELOG.md:32-32]()`. |

**Concurrency Control**:
The metrics collector maintains internal counters and histograms that are updated on every request finalization. It supports both standard LLM requests and Codex WebSocket frames `[headroom/proxy/prometheus_metrics.py:112-137]()`.

Sources: `[headroom/proxy/prometheus_metrics.py:62-183]()`, `[CHANGELOG.md:32-32]()`

---

## Request Logging & Redaction

The `RequestLogger` `[headroom/proxy/request_logger.py:1-20]()` logs requests to an in-memory deque and optionally to a JSONL file. To ensure privacy and keep log sizes manageable, it implements automatic base64 image redaction.

### Redaction Logic

The redactor `[headroom/proxy/request_logger.py:133-171]()` only fires inside known image-bearing JSON paths or against strings that carry an explicit `data:image/` prefix.

| Pattern | Logic |
|---------|-------|
| **Path-based** | Triggers if field name is in `IMAGE_BEARING_FIELD_NAMES` (e.g., `data`, `url`, `image_url`) `[headroom/proxy/request_logger.py:62-78]()`. |
| **Prefix-based** | Triggers if string starts with `data:image/` `[headroom/proxy/request_logger.py:84]()`. |
| **Threshold** | Only redacts if length exceeds `IMAGE_BASE64_REDACT_THRESHOLD_BYTES` (1024 bytes) `[headroom/proxy/request_logger.py:48]()`. |

Sources: `[headroom/proxy/request_logger.py:41-84]()`, `[headroom/proxy/request_logger.py:133-171]()`

---

## Dashboard and Observability

The proxy includes a built-in dashboard `[headroom/dashboard/templates/dashboard.html:1-102]()` that visualizes these metrics in real-time.

### Dashboard Hero Metrics
-   **Proxy $ Saved**: USD saved based on model list price `[headroom/proxy/savings_tracker.py:198-215]()`.
-   **Token Savings**: Percentage and raw count of tokens eliminated, including active compression ratio `[headroom/proxy/prometheus_metrics.py:86-96]()`.
-   **Live Feed**: A real-time view of transformations and request flows, powered by HTMX and Alpine.js `[headroom/dashboard/templates/dashboard.html:65-78]()`.
-   **Per-Project Savings**: Dashboard table showing savings aggregated by `X-Headroom-Project` or URL prefix `[CHANGELOG.md:34-34]()`.

Sources: `[headroom/dashboard/templates/dashboard.html:105-136]()`, `[headroom/proxy/savings_tracker.py:198-215]()`, `[CHANGELOG.md:34-34]()`

---

# Page: CCR Endpoints & Tool Injection

# CCR Endpoints & Tool Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/claude-code-bedrock-headroom.md](docs/claude-code-bedrock-headroom.md)
- [headroom/ccr/__init__.py](headroom/ccr/__init__.py)
- [headroom/ccr/batch_store.py](headroom/ccr/batch_store.py)
- [headroom/ccr/context_tracker.py](headroom/ccr/context_tracker.py)
- [headroom/ccr/mcp_server.py](headroom/ccr/mcp_server.py)
- [headroom/ccr/response_handler.py](headroom/ccr/response_handler.py)
- [headroom/ccr/tool_injection.py](headroom/ccr/tool_injection.py)
- [headroom/providers/registry.py](headroom/providers/registry.py)
- [tests/test_bedrock_region.py](tests/test_bedrock_region.py)
- [tests/test_ccr_context_tracker.py](tests/test_ccr_context_tracker.py)
- [tests/test_ccr_mcp_server.py](tests/test_ccr_mcp_server.py)
- [tests/test_ccr_response_handler.py](tests/test_ccr_response_handler.py)
- [tests/test_ccr_response_handler_extra.py](tests/test_ccr_response_handler_extra.py)
- [tests/test_ccr_tool_always_on.py](tests/test_ccr_tool_always_on.py)
- [tests/test_ccr_tool_injection.py](tests/test_ccr_tool_injection.py)
- [tests/test_provider_registry.py](tests/test_provider_registry.py)
- [tests/test_provider_registry_extended.py](tests/test_provider_registry_extended.py)
- [tests/test_proxy/test_anthropic_streaming_ccr_retrieve.py](tests/test_proxy/test_anthropic_streaming_ccr_retrieve.py)
- [tests/test_security_validations.py](tests/test_security_validations.py)
- [tests/test_sse_thinking_blocks.py](tests/test_sse_thinking_blocks.py)
- [tests/test_vertex_claude_compression.py](tests/test_vertex_claude_compression.py)

</details>



This page documents the HTTP endpoints and automatic tool injection mechanisms that enable the CCR (Compress-Cache-Retrieve) architecture in Headroom. These components make reversible compression transparent to LLMs by providing retrieval tools and handling their invocations automatically.

**Scope**: This page covers the `/v1/retrieve` REST API endpoints, automatic tool injection via `CCRToolInjector`, response interception via `CCRResponseHandler`, and multi-turn context tracking via `ContextTracker`.

---

## CCR Request/Response Flow

The CCR system operates transparently during LLM conversations, injecting retrieval capabilities and handling retrieval requests automatically:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Proxy as "headroom.proxy.server.HeadroomProxy"
    participant Injector as "headroom.ccr.tool_injection.CCRToolInjector"
    participant Pipeline as "headroom.transform.pipeline.TransformPipeline"
    participant Store as "headroom.cache.compression_store.CompressionStore"
    participant Handler as "headroom.ccr.response_handler.CCRResponseHandler"
    participant LLM as "LLM API (OpenAI/Anthropic/Vertex)"
    
    Client->>Proxy: "POST /v1/chat/completions"
    Note over Proxy: "handle_openai_chat"
    
    Proxy->>Injector: "scan_for_markers(messages)"
    Proxy->>Injector: "inject_tool(tools)"
    Note over Injector: "Check for compression markers from previous turns"
    
    Proxy->>Pipeline: "apply(messages)"
    Pipeline->>Store: "store(original, compressed)"
    Note over Pipeline: "Injects retrieval marker [...compressed. Retrieve: hash=abc123]"
    Pipeline-->>Proxy: "Optimized messages"
    
    Proxy->>LLM: "Forward optimized request"
    LLM-->>Proxy: "Response with tool_use"
    Note over LLM: "LLM calls headroom_retrieve"
    
    Proxy->>Handler: "handle_response(response, messages)"
    alt "Tool call is headroom_retrieve"
        Handler->>Store: "retrieve(hash_key, query)"
        Store-->>Handler: "Original content"
        Handler->>LLM: "Continue with expanded content"
        LLM-->>Handler: "Final response"
    end
    Handler-->>Proxy: "Final response"
    
    Proxy-->>Client: "Return response"
```

**Sources**: [headroom/ccr/tool_injection.py:148-167](), [headroom/ccr/response_handler.py:63-92](), [headroom/proxy/server.py:1-100]()

---

## Retrieval Endpoints

The proxy server exposes endpoints for CCR retrieval operations. These are primarily called by the `headroom_retrieve` tool injected into the LLM's context.

### POST /v1/retrieve

Primary retrieval endpoint used by the `headroom_retrieve` tool.

**Request Body** (JSON):

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `hash` | string | Yes | Hash key from compression marker (e.g., `abc123`) |
| `query` | string | No | Optional search query to filter results |

**Implementation**: The logic for this endpoint is handled by the `headroom_retrieve` tool definition which maps to `CompressionStore.retrieve`.

**Sources**: [headroom/ccr/tool_injection.py:42-62](), [headroom/ccr/mcp_server.py:71-74](), [headroom/cache/compression_store.py:197-210]()

---

## Automatic Tool Injection

The `CCRToolInjector` class manages the injection of retrieval capabilities into LLM requests. It detects when content has been compressed and provides the LLM with the means to undo that compression.

### CCRToolInjector Architecture

```mermaid
graph TB
    subgraph "CCRToolInjector"
        Scan["scan_for_markers(messages)"]
        InjectTool["inject_tool(tools)"]
        InjectSys["inject_system_instructions(messages)"]
    end

    Messages["Request Messages"] --> Scan
    Scan -->|"Regex: hash=([a-f0-9]+)"| DetectedHashes["_detected_hashes"]
    
    Tools["Request Tools"] --> InjectTool
    DetectedHashes --> InjectTool
    InjectTool -->|"Add headroom_retrieve"| NewTools["Optimized Tools"]
    
    Messages --> InjectSys
    DetectedHashes --> InjectSys
    InjectSys -->|"Append Instructions"| NewMessages["Optimized Messages"]
```

**Sources**: [headroom/ccr/tool_injection.py:148-182]()

### Tool Definition Formats

The injector supports multiple provider formats to ensure compatibility with OpenAI, Anthropic, and Google Gemini.

| Provider | Format | Key Function |
|----------|--------|--------------|
| **Anthropic** | `input_schema` | `create_ccr_tool_definition(provider="anthropic")` |
| **OpenAI** | `function` | `create_ccr_tool_definition(provider="openai")` |
| **Google** | `parameters` | `create_ccr_tool_definition(provider="google")` |

**Sources**: [headroom/ccr/tool_injection.py:25-111]()

---

## Response Handling & Auto-Expansion

The `CCRResponseHandler` is responsible for intercepting LLM responses that contain calls to the `headroom_retrieve` tool. It automatically performs the retrieval and continues the conversation without exposing the intermediate tool call to the client.

### Expansion Logic
1.  **Detection**: `has_ccr_tool_calls` checks if `headroom_retrieve` is present in the response [headroom/ccr/response_handler.py:99-119]().
2.  **Retrieval**: `_execute_retrieval` fetches original content from `CompressionStore` [headroom/ccr/response_handler.py:190-210](). It handles both full content retrieval and entry status checking [headroom/ccr/response_handler.py:202-206]().
3.  **Recursion Control**: `max_retrieval_rounds` (default: 3) prevents infinite retrieval loops [headroom/ccr/response_handler.py:54-54]().

**Sources**: [headroom/ccr/response_handler.py:1-92](), [headroom/cache/compression_store.py:197-210]()

---

## MCP Server Integration

Headroom provides a Model Context Protocol (MCP) server that exposes CCR capabilities as tools to MCP-compatible hosts like Claude Code or Cursor.

### MCP Tools

| Tool Name | Implementation | Purpose |
|-----------|----------------|---------|
| `headroom_retrieve` | `CCR_TOOL_NAME` | Retrieves original uncompressed content by hash |
| `headroom_compress` | `COMPRESS_TOOL_NAME` | Compresses content on demand (no proxy needed) |
| `headroom_stats` | `STATS_TOOL_NAME` | Provides session compression statistics |

**Implementation**: [headroom/ccr/mcp_server.py:71-74]()

### MCP Deployment Flow

```mermaid
graph LR
    CLI["headroom mcp install"] --> Registrar["headroom.mcp_registry.claude.ClaudeRegistrar"]
    Registrar --> ClaudeConfig["~/.claude/mcp.json"]
    ClaudeConfig --> ClaudeCode["Claude Code / Cursor"]
    ClaudeCode -->|"stdio transport"| MCPServer["headroom.ccr.mcp_server.HeadroomMCPServer"]
    MCPServer -->|"Shared Singleton Store"| Store["headroom.cache.compression_store.get_compression_store()"]
```

**Sources**: [headroom/ccr/mcp_server.py:1-21](), [tests/test_ccr_mcp_server.py:51-54]()

---

## Multi-Turn Awareness & Batch Processing

Headroom tracks compressed context across turns and handles asynchronous batch operations.

### Context Tracking
The `ContextTracker` maintains a list of `CompressedContext` objects to track what content is available for retrieval across multiple conversation turns [headroom/ccr/context_tracker.py:35-59](). It uses a `workspace_key` to prevent cross-project context leakage [headroom/ccr/context_tracker.py:58-59](). The `analyze_query` method can proactively recommend expansions based on relevance to new user queries [headroom/ccr/context_tracker.py:190-205]().

**Sources**: [headroom/ccr/context_tracker.py:1-184]()

### Batch Context Storage
When submitting batches (e.g., OpenAI/Anthropic Batch APIs), the `BatchContextStore` saves the request context (messages, tools) with a TTL (default: 24 hours) [headroom/ccr/batch_store.py:25-27](). This allows Headroom to handle CCR tool calls when batch results are eventually processed [headroom/ccr/batch_store.py:49-67]().

**Sources**: [headroom/ccr/batch_store.py:1-118]()

---

## Summary of Key Constants

| Constant | Value | File |
|----------|-------|------|
| `CCR_TOOL_NAME` | `"headroom_retrieve"` | [headroom/ccr/tool_injection.py:22]() |
| `MCP_SESSION_TTL` | `3600` seconds | [headroom/ccr/mcp_server.py:189]() |
| `SESSION_WINDOW_SECONDS` | `7200` seconds | [headroom/ccr/mcp_server.py:196]() |
| `DEFAULT_BATCH_CONTEXT_TTL`| `86400` seconds | [headroom/ccr/batch_store.py:26]() |
| `DEFAULT_CCR_TTL_SECONDS` | `1800` seconds | [headroom/cache/compression_store.py:56]() |

**Sources**: [headroom/ccr/tool_injection.py:22-22](), [headroom/ccr/mcp_server.py:189-196](), [headroom/ccr/batch_store.py:26-26](), [headroom/cache/compression_store.py:56-56]()

---

# Page: Provider Protocol Handlers

# Provider Protocol Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [headroom/cli/proxy.py](headroom/cli/proxy.py)
- [headroom/providers/proxy_routes.py](headroom/providers/proxy_routes.py)
- [headroom/proxy/handlers/anthropic.py](headroom/proxy/handlers/anthropic.py)
- [headroom/proxy/handlers/batch.py](headroom/proxy/handlers/batch.py)
- [headroom/proxy/handlers/gemini.py](headroom/proxy/handlers/gemini.py)
- [headroom/proxy/handlers/openai.py](headroom/proxy/handlers/openai.py)
- [headroom/proxy/handlers/streaming.py](headroom/proxy/handlers/streaming.py)
- [headroom/proxy/helpers.py](headroom/proxy/helpers.py)
- [headroom/proxy/models.py](headroom/proxy/models.py)
- [headroom/proxy/outcome.py](headroom/proxy/outcome.py)
- [headroom/proxy/output_savings.py](headroom/proxy/output_savings.py)
- [headroom/proxy/output_shaper.py](headroom/proxy/output_shaper.py)
- [headroom/proxy/server.py](headroom/proxy/server.py)
- [headroom/tokenizers/huggingface.py](headroom/tokenizers/huggingface.py)
- [tests/e2e_ws_codex_usage_headers.py](tests/e2e_ws_codex_usage_headers.py)
- [tests/parity/fixtures/codex_openai_contracts/codex-openai-interaction.schema.json](tests/parity/fixtures/codex_openai_contracts/codex-openai-interaction.schema.json)
- [tests/test_cli_proxy_env.py](tests/test_cli_proxy_env.py)
- [tests/test_codex_openai_contract_parity.py](tests/test_codex_openai_contract_parity.py)
- [tests/test_codex_responses_passthrough_bytes.py](tests/test_codex_responses_passthrough_bytes.py)
- [tests/test_huggingface_tokenizer_timeout.py](tests/test_huggingface_tokenizer_timeout.py)
- [tests/test_openai_codex_ws_lifecycle.py](tests/test_openai_codex_ws_lifecycle.py)
- [tests/test_openai_codex_ws_timings.py](tests/test_openai_codex_ws_timings.py)
- [tests/test_openai_responses_output_shaper.py](tests/test_openai_responses_output_shaper.py)
- [tests/test_output_savings.py](tests/test_output_savings.py)
- [tests/test_output_shaper.py](tests/test_output_shaper.py)
- [tests/test_provider_proxy_routes.py](tests/test_provider_proxy_routes.py)
- [tests/test_proxy_codex_route_aliases.py](tests/test_proxy_codex_route_aliases.py)
- [tests/test_proxy_google_cloudcode_route_aliases.py](tests/test_proxy_google_cloudcode_route_aliases.py)
- [tests/test_proxy_handlers_batch.py](tests/test_proxy_handlers_batch.py)
- [tests/test_proxy_streaming_ratelimit_headers.py](tests/test_proxy_streaming_ratelimit_headers.py)
- [tests/test_request_outcome.py](tests/test_request_outcome.py)
- [tests/test_tokenizer_count_offload.py](tests/test_tokenizer_count_offload.py)
- [tests/test_ws_http_fallback.py](tests/test_ws_http_fallback.py)

</details>



The **Provider Protocol Handlers** in Headroom are implemented as a series of mixin classes that extend the `HeadroomProxy`. These handlers provide the necessary logic to bridge the gap between various LLM provider protocols (OpenAI, Anthropic, Gemini) and Headroom's internal `TransformPipeline`. They handle protocol-specific authentication, request/response transformation, and stream parsing while maintaining prefix cache stability.

## Architecture Overview

The handler architecture uses a mixin-based design to inject provider-specific capabilities into the main `HeadroomProxy` class [headroom/proxy/server.py:185](). This allows the proxy to support multiple APIs (like `/v1/chat/completions` and `/v1/messages`) within a single server instance by registering specific routes to these handler methods [headroom/providers/proxy_routes.py:22-73]().

### Key Components

| Component | File Path | Role |
| :--- | :--- | :--- |
| `OpenAIHandlerMixin` | [headroom/proxy/handlers/openai.py:20-20]() | Handles OpenAI Chat Completions, Responses API, and WebSocket/Codex routing. |
| `AnthropicHandlerMixin` | [headroom/proxy/handlers/anthropic.py:68-68]() | Manages Anthropic Messages API, including deterministic tool sorting and cache-stable rewrites. |
| `GeminiHandlerMixin` | [headroom/proxy/handlers/gemini.py:31-31]() | Handles Google Gemini native API and Cloud Code Assist protocol conversion. |
| `StreamingMixin` | [headroom/proxy/handlers/streaming.py:63-63]() | Provides shared logic for SSE parsing, usage extraction, and mid-turn message queuing. |

### Data Flow: Request Handling

The following diagram illustrates how a request flows through a protocol handler to the core pipeline and out to the upstream provider.

**Provider Request Lifecycle**
```mermaid
sequenceDiagram
    participant C as Client
    participant H as ProviderHandler (Mixin)
    participant P as TransformPipeline
    participant U as Upstream Provider (e.g. Anthropic)

    C->>H: POST /v1/messages (JSON)
    H->>H: _resolve_ccr_workspace() [headroom/proxy/handlers/anthropic.py:114]()
    H->>H: _tool_sort_key() [headroom/proxy/handlers/anthropic.py:172]()
    H->>P: apply(messages)
    P-->>H: Optimized Messages
    H->>H: _strip_streaming_only_content_fields() [headroom/proxy/handlers/anthropic.py:41]()
    H->>U: Forward Optimized Request
    U-->>H: SSE Stream / JSON Response
    H->>C: Streamed Response with Usage
```
**Sources:** [headroom/proxy/handlers/anthropic.py:41-56](), [headroom/proxy/handlers/anthropic.py:114-170](), [headroom/proxy/handlers/anthropic.py:172-180]()

---

## Prefix Cache Stability

A core requirement for the handlers is ensuring that optimizations do not "bust" the provider's prefix cache (e.g., Anthropic Prompt Caching or OpenAI Context Caching).

### Frozen Message Logic
Handlers implement logic to ensure that only the most recent turn is modified in certain modes. The `ProxyConfig` defines a `mode` (either `token` or `cache`) [headroom/proxy/models.py:120-122](). In `cache` mode, the proxy prioritizes prefix-cache stability by freezing prior turns.

### Deterministic Tool Sorting
To prevent cache misses caused by tools appearing in different orders across requests, handlers provide deterministic sort keys for tool definitions. The `_tool_sort_key` method generates a stable identifier based on tool name and description [headroom/proxy/handlers/anthropic.py:172-180]().

### Token Counting Offload
Counting tokens for large conversations (like those in Claude Code) is CPU-bound and can freeze the event loop. Handlers offload this work to a dedicated compression executor with a timeout governed by `COMPRESSION_TIMEOUT_SECONDS` [headroom/proxy/handlers/anthropic.py:71-112]().

---

## Streaming and SSE Parsing

Headroom intercepts Server-Sent Events (SSE) to track real-time token usage and savings without buffering the entire response, which would increase latency.

### Usage Extraction
The `StreamingMixin` parses SSE chunks to find usage metadata across different providers:
*   **Anthropic:** Extracts `input_tokens` and `cache_read_input_tokens` from `message_start` events and `output_tokens` from `message_delta` [headroom/proxy/handlers/streaming.py:158-185]().
*   **OpenAI:** Utilizes `_parse_completion_tokens_from_sse_chunk` to extract `usage.completion_tokens` when the request includes `stream_options.include_usage=true` [headroom/proxy/handlers/streaming.py:33-60]().
*   **Gemini:** Identifies `usageMetadata` in chunks to track `totalTokenCount` [headroom/proxy/handlers/streaming.py:124-157]().

### SSE Parsing Stability
To prevent corruption from multi-byte characters split across TCP reads, `_parse_sse_usage` utilizes a bytes-buffer SSE splitter [headroom/proxy/handlers/streaming.py:141-143](). Only complete events are decoded to ensure JSON parsing integrity.

---

## OpenAI & Codex Specializations

The `OpenAIHandlerMixin` includes specialized logic for the OpenAI ecosystem, including the Responses API and Codex.

### Responses API and Parallelism
For the OpenAI Responses API, the handler supports parallel tool output compression. This is governed by the `HEADROOM_TOOL_OUTPUT_COMPRESSION_PARALLELISM` environment variable, which defaults to 4 and is capped at 16 [headroom/proxy/handlers/openai.py:67-74]().

### WebSocket Handling
The proxy supports Codex WebSocket sessions. It manages the lifecycle through a `WebSocketSessionRegistry`, tracking active sessions and relay tasks [headroom/proxy/handlers/openai.py:34-38](). It also implements `TerminationCause` tracking to distinguish between normal client disconnects and server-side errors [headroom/proxy/handlers/openai.py:35]().

---

## Diagnostic Dump on Errors

In the event of a transformation or upstream error, the handlers are designed to fail safely and provide diagnostic data for debugging.

1.  **Safety Limits**: Handlers enforce constants like `MAX_REQUEST_BODY_SIZE` (100MB) and `MAX_SSE_BUFFER_SIZE` (1MB) to prevent memory exhaustion [headroom/proxy/helpers.py:129-131]().
2.  **Wire Debugging**: If `HEADROOM_CODEX_WIRE_DEBUG` is enabled, the proxy captures redacted request/response snapshots to disk for offline analysis [headroom/proxy/helpers.py:56-64](), [headroom/proxy/helpers.py:134-212]().
3.  **Outcome Tracking**: Handlers emit `RequestOutcome` objects containing `input_tokens_optimized`, `tokens_saved`, and any `error` messages [headroom/proxy/models.py:22-57]().

**Entity Mapping: Handler Logic to Code**
```mermaid
graph TD
    subgraph "Protocol Handlers"
        OH["OpenAIHandlerMixin [headroom/proxy/handlers/openai.py]"]
        AH["AnthropicHandlerMixin [headroom/proxy/handlers/anthropic.py]"]
        GH["GeminiHandlerMixin [headroom/proxy/handlers/gemini.py]"]
    end

    subgraph "Core Entities"
        TP["TransformPipeline [headroom/transforms/__init__.py]"]
        SM["StreamingMixin [headroom/proxy/handlers/streaming.py]"]
        RL["RequestLog [headroom/proxy/models.py]"]
    end

    OH -->|calls| TP
    AH -->|calls| TP
    GH -->|calls| TP

    OH -.->|uses| SM
    AH -.->|uses| SM
    GH -.->|uses| SM

    OH -->|records| RL
    AH -->|records| RL
    GH -->|records| RL
```
**Sources:** [headroom/proxy/handlers/openai.py:20-20](), [headroom/proxy/handlers/anthropic.py:68-68](), [headroom/proxy/handlers/gemini.py:31-31](), [headroom/proxy/handlers/streaming.py:63-63](), [headroom/proxy/models.py:22-57]()

---

# Page: Auth Mode & Subscription Tracking

# Auth Mode & Subscription Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitguardian.yaml](.gitguardian.yaml)
- [crates/headroom-core/benches/auth_mode.rs](crates/headroom-core/benches/auth_mode.rs)
- [crates/headroom-core/src/auth_mode.rs](crates/headroom-core/src/auth_mode.rs)
- [crates/headroom-core/tests/auth_mode.rs](crates/headroom-core/tests/auth_mode.rs)
- [docs/screenshots/subscription_window_active.png](docs/screenshots/subscription_window_active.png)
- [docs/screenshots/subscription_window_inactive.png](docs/screenshots/subscription_window_inactive.png)
- [headroom/copilot_auth.py](headroom/copilot_auth.py)
- [headroom/copilot_linux_secret.py](headroom/copilot_linux_secret.py)
- [headroom/copilot_macos_keychain.py](headroom/copilot_macos_keychain.py)
- [headroom/proxy/auth_mode.py](headroom/proxy/auth_mode.py)
- [headroom/subscription/__init__.py](headroom/subscription/__init__.py)
- [headroom/subscription/base.py](headroom/subscription/base.py)
- [headroom/subscription/codex_rate_limits.py](headroom/subscription/codex_rate_limits.py)
- [headroom/subscription/copilot_quota.py](headroom/subscription/copilot_quota.py)
- [headroom/subscription/models.py](headroom/subscription/models.py)
- [headroom/subscription/tracker.py](headroom/subscription/tracker.py)
- [tests/test_auth_mode.py](tests/test_auth_mode.py)
- [tests/test_cli/test_wrap_copilot.py](tests/test_cli/test_wrap_copilot.py)
- [tests/test_cli/test_wrap_persistent.py](tests/test_cli/test_wrap_persistent.py)
- [tests/test_codex_client_stamp.py](tests/test_codex_client_stamp.py)
- [tests/test_codex_rate_limits.py](tests/test_codex_rate_limits.py)
- [tests/test_copilot_auth.py](tests/test_copilot_auth.py)
- [tests/test_copilot_linux_secret.py](tests/test_copilot_linux_secret.py)
- [tests/test_copilot_macos_keychain.py](tests/test_copilot_macos_keychain.py)
- [tests/test_copilot_quota.py](tests/test_copilot_quota.py)
- [tests/test_copilot_subscription_smoke.py](tests/test_copilot_subscription_smoke.py)
- [tests/test_perf_cli_filtering.py](tests/test_perf_cli_filtering.py)
- [tests/test_proxy_copilot_auth_hooks.py](tests/test_proxy_copilot_auth_hooks.py)
- [tests/test_quota_registry.py](tests/test_quota_registry.py)
- [tests/test_realignment_live_multi_turn.py](tests/test_realignment_live_multi_turn.py)
- [tests/test_rtk_session_savings.py](tests/test_rtk_session_savings.py)
- [tests/test_subscription_tracker.py](tests/test_subscription_tracker.py)
- [tests/test_subscription_tracker_rtk_wired.py](tests/test_subscription_tracker_rtk_wired.py)
- [tests/test_subscription_window_render.py](tests/test_subscription_window_render.py)

</details>



This page documents Headroom's three-tier authentication classification system and its integrated subscription and quota tracking mechanisms. These systems regulate compression policies based on client identity and enable usage monitoring for managed services like GitHub Copilot and Anthropic Claude Code.

---

## Auth Mode Classification

Headroom implements a high-performance pure-function classifier that assigns each inbound request into one of three `AuthMode` tiers. This classification gates compression policies (e.g., controlling whether lossy compression is allowed) and ensures stealth behavior is enforced for sensitive subscription-bound CLI tools. The logic resides in `headroom/proxy/auth_mode.py` [headroom/proxy/auth_mode.py:1-17]().

### The Three-Tier System

| Mode          | Identifier       | Policy Implications                                                                                                             |
| ------------- | ---------------- | --------------------------------------------------------------------------------------------------------------------------------|
| **PAYG**      | `payg`           | Standard API keys enable aggressive live-zone compression and lossy optimizations to maximize savings.                         |
| **OAuth**     | `oauth`          | Bearer tokens (JWT) or Cloud IAM (e.g., Bedrock/Vertex). Enables lossless-only compression path; disables auto-cache control. |
| **Subscription** | `subscription` | Managed CLIs like Claude Code and Copilot run in stealth mode: preserves `accept-encoding` and avoids header injection.                 |

### Classification Logic

The `classify_auth_mode` function implements a precedence hierarchy to determine the auth mode from request headers [headroom/proxy/auth_mode.py:111-142]():

1. **User-Agent Match**:  
   If the `User-Agent` contains any string in `SUBSCRIPTION_UA_PREFIXES` (e.g., `claude-code/`, `cursor/`, `github-copilot/`), it is classified as `SUBSCRIPTION` [headroom/proxy/auth_mode.py:60-69]().

2. **Token Prefix**:  
   - Tokens starting with `sk-ant-oat` → `OAUTH` (Anthropic OAuth tokens) [headroom/proxy/auth_mode.py:160-161]().
   - Tokens starting with `sk-ant-api` or `sk-` → `PAYG` (Standard API keys) [headroom/proxy/auth_mode.py:162-163]().

3. **JWT Bearer Token Detection**:  
   Authorization Bearer tokens with three or more dot-separated segments (e.g., JWTs) are classified as `OAUTH`. This matches tokens typically used by Codex, Cursor, and Copilot clients [headroom/proxy/auth_mode.py:167-168]().

4. **Signature Schemes**:  
   Non-Bearer `Authorization` header values (such as AWS SigV4 signatures for Bedrock) are treated as `OAUTH` [headroom/proxy/auth_mode.py:170-174]().

**Sources:**
- [headroom/proxy/auth_mode.py:29-174]()

---

## Subscription Window Tracking (Anthropic OAuth)

Headroom includes a background `SubscriptionTracker` for Anthropic Claude Code OAuth accounts that monitors 5-hour and 7-day rolling rate-limit windows from the subscription usage API.

### Implementation & Data Flow

The `SubscriptionTracker` is a singleton running an `asyncio` polling loop. It queries `GET https://api.anthropic.com/api/oauth/usage` while there is active proxy usage from an OAuth session [headroom/subscription/tracker.py:1-19]().

- **RTK Integration (Realignment Phase G)**: The tracker polls RTK stats via `_get_rtk_stats()` to track "Rust Token Killer" savings [headroom/subscription/tracker.py:56-61](). It reads the `session.tokens_saved` field to calculate deltas accurately [tests/test_subscription_tracker_rtk_wired.py:107-117]().
- **Multi-Worker Coordination**: To prevent redundant polling in uvicorn multi-worker setups, workers attempt to acquire a non-blocking `flock` on `HEADROOM_RTK_POLL_LOCK`. Only the lock holder polls; non-owners return 0 from `_poll_rtk_delta` and delegate to the shared state [headroom/subscription/tracker.py:69-82]().
- **Persistence**: State is written to `subscription_state.json` using atomic `os.replace()` via `tempfile` to ensure data integrity [headroom/subscription/tracker.py:11-12]().

### Entity Mapping: Subscription Tracking
```mermaid
graph TD
  subgraph "Natural Language Space"
    OAuthSession["OAuth Session"]
    UsageQuota["Usage Quota"]
    RTKSavings["RTK Token Savings"]
  end

  subgraph "Code Entity Space"
    SubscriptionTracker["SubscriptionTracker"]
    SubscriptionClient["SubscriptionClient"]
    SubscriptionState["SubscriptionState"]
    HeadroomContribution["HeadroomContribution"]
    RTKStats["_get_rtk_stats()"]
  end

  OAuthSession -->|notifies| SubscriptionTracker
  SubscriptionTracker -->|polls usage API| SubscriptionClient
  SubscriptionTracker -->|polls local stats| RTKStats
  RTKStats -->|delta| HeadroomContribution
  SubscriptionTracker --> SubscriptionState
  SubscriptionState --> HeadroomContribution
  UsageQuota --> SubscriptionState
```

**Sources:**
- [headroom/subscription/tracker.py:1-164]()
- [headroom/subscription/models.py:69-105]()
- [tests/test_subscription_tracker_rtk_wired.py:1-140]()

---

## GitHub Copilot Quota Management

Headroom monitors GitHub Copilot’s monthly quota usage through the internal API endpoint at `GET https://api.github.com/copilot_internal/user` [headroom/subscription/copilot_quota.py:1-6]().

### Quota Categories
Headroom tracks three specific usage categories defined in `QUOTA_CATEGORIES` [headroom/subscription/copilot_quota.py:57]():
- `chat`: Chat-based interactions.
- `completions`: Inline code completions.
- `premium_interactions`: High-resource model usage.

### Token Discovery
Tokens are discovered in the following order: `GITHUB_COPILOT_GITHUB_TOKEN`, `GITHUB_TOKEN`, `COPILOT_GITHUB_TOKEN`, and finally `GITHUB_COPILOT_API_TOKEN` [headroom/subscription/copilot_quota.py:49-54]().

### Entity Mapping: Copilot Quota Logic

```mermaid
graph LR
  subgraph "API Response (JSON)"
    API["/copilot_internal/user"]
  end

  subgraph "Logic Entities"
    Parser["parse_copilot_quota()"]
    Snapshot["CopilotQuotaSnapshot"]
    Category["CopilotQuotaCategory"]
    Tracker["CopilotQuotaTracker"]
  end

  API --> Parser
  Parser --> Snapshot
  Snapshot -->|contains| Category
  Tracker -->|updates| Snapshot
  Category -->|calculates| UsagePercent["used_percent"]
```

**Sources:**
- [headroom/subscription/copilot_quota.py:33-179]()

---

## Copilot Token Exchange & Auth Hooks

The `headroom/copilot_auth.py` module handles the complex process of discovering and exchanging GitHub OAuth tokens for short-lived Copilot API tokens [headroom/copilot_auth.py:1-12]().

### Discovery Mechanisms
Headroom searches for OAuth tokens in:
- **OS Keychains**: macOS Keychain via `read_macos_keychain_token` [headroom/copilot_auth.py:24]() and Linux Secret Service via `read_linux_secret_token` [headroom/copilot_auth.py:23]().
- **CLI Configs**: Standard Copilot CLI and GitHub CLI paths [headroom/copilot_auth.py:226-230]().
- **Environment**: Standard variables like `GITHUB_TOKEN` and `GITHUB_COPILOT_TOKEN` [headroom/copilot_auth.py:44-52]().

### Token Exchange Flow
1. **Discovery**: `iter_oauth_token_candidates()` finds potential GitHub tokens [headroom/copilot_auth.py:84-90]().
2. **Exchange**: `_subscription_resolution_from_token_exchange()` sends the OAuth token to `https://api.github.com/copilot_internal/v2/token` [headroom/copilot_auth.py:29-30]().
3. **Resolution**: Returns a `CopilotSubscriptionTokenResolution` containing the bearer token and routing metadata [headroom/copilot_auth.py:89-96]().

### Proxy Integration
Proxy handlers (e.g., `OpenAIHandlerMixin`) use `apply_copilot_api_auth` to dynamically inject these exchanged tokens into upstream requests [tests/test_proxy_copilot_auth_hooks.py:89-94](). This ensures that even when a user provides a standard GitHub token, the proxy communicates with Copilot using the required internal API token.

**Sources:**
- [headroom/copilot_auth.py:1-230]()
- [tests/test_copilot_auth.py:129-188]()
- [tests/test_proxy_copilot_auth_hooks.py:80-162]()

---

# Page: Framework Integrations

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/strands_bedrock_demo.py](examples/strands_bedrock_demo.py)
- [examples/strands_bundle_demo.py](examples/strands_bundle_demo.py)
- [examples/strands_mcp_dispatch_test.py](examples/strands_mcp_dispatch_test.py)
- [examples/strands_via_proxy_demo.py](examples/strands_via_proxy_demo.py)
- [headroom/compression/handlers/code_handler.py](headroom/compression/handlers/code_handler.py)
- [headroom/compression/handlers/json_handler.py](headroom/compression/handlers/json_handler.py)
- [headroom/graph/tokensave_installer.py](headroom/graph/tokensave_installer.py)
- [headroom/integrations/langchain/chat_model.py](headroom/integrations/langchain/chat_model.py)
- [headroom/integrations/langchain/memory.py](headroom/integrations/langchain/memory.py)
- [headroom/integrations/mcp/server.py](headroom/integrations/mcp/server.py)
- [headroom/integrations/strands/__init__.py](headroom/integrations/strands/__init__.py)
- [headroom/integrations/strands/bundle.py](headroom/integrations/strands/bundle.py)
- [headroom/integrations/strands/hooks.py](headroom/integrations/strands/hooks.py)
- [headroom/integrations/strands/model.py](headroom/integrations/strands/model.py)
- [headroom/integrations/strands/providers.py](headroom/integrations/strands/providers.py)
- [headroom/transforms/code_compressor.py](headroom/transforms/code_compressor.py)
- [tests/integrations/test_strands/__init__.py](tests/integrations/test_strands/__init__.py)
- [tests/integrations/test_strands/test_hooks.py](tests/integrations/test_strands/test_hooks.py)
- [tests/integrations/test_strands/test_hooks_unit.py](tests/integrations/test_strands/test_hooks_unit.py)
- [tests/integrations/test_strands/test_model.py](tests/integrations/test_strands/test_model.py)
- [tests/test_cli/conftest.py](tests/test_cli/conftest.py)
- [tests/test_cli/test_tokensave_helpers.py](tests/test_cli/test_tokensave_helpers.py)
- [tests/test_code_aware_regressions.py](tests/test_code_aware_regressions.py)
- [tests/test_compression/test_code_handler.py](tests/test_compression/test_code_handler.py)
- [tests/test_compression/test_json_handler.py](tests/test_compression/test_json_handler.py)
- [tests/test_integrations/langchain/test_chat_model.py](tests/test_integrations/langchain/test_chat_model.py)
- [tests/test_integrations/langchain/test_evals.py](tests/test_integrations/langchain/test_evals.py)
- [tests/test_integrations/langchain/test_langchain_live.py](tests/test_integrations/langchain/test_langchain_live.py)
- [tests/test_integrations/mcp/test_server.py](tests/test_integrations/mcp/test_server.py)
- [tests/test_transforms/test_code_compressor.py](tests/test_transforms/test_code_compressor.py)
- [tests/test_transforms/test_code_compressor_cjk.py](tests/test_transforms/test_code_compressor_cjk.py)

</details>



This page documents Headroom's integration layer, which provides multiple ways to incorporate context optimization into AI applications. It covers primary integration approaches: Agno agent framework integration, LangChain chat model wrapping, Strands (AWS Bedrock) integration, direct SDK usage via `HeadroomClient`, and the Model Context Protocol (MCP) server. All approaches converge on the same underlying `TransformPipeline`, differing only in their interface design and framework-specific conveniences.

For proxy server deployment (zero-code transparent integration), see [Proxy Server](#4). For details on the underlying transform pipeline that all integrations use, see [Transform Pipeline](#3.1).

**Scope**: This page focuses on the integration layer—how to wrap models, convert messages, and track metrics across Python and TypeScript ecosystems.

---

## Integration Architecture Overview

All Headroom integrations follow a common pattern: wrap an existing model/client, intercept messages before they reach the LLM, apply `TransformPipeline` optimizations, then forward optimized messages to the underlying provider.

### From Natural Language to Code Entities

The following diagram maps high-level framework concepts to the specific code entities that implement them within the Headroom integration layer.

**Framework Integration Map**
```mermaid
graph TB
    subgraph "Natural Language Space (Framework Concepts)"
        AgnoConcept["Agno Agent Optimization"]
        LangChainConcept["LangChain Context Management"]
        StrandsConcept["Bedrock Tool Compression"]
        LiteLLMConcept["LiteLLM Callback Compression"]
        MCPConcept["Model Context Protocol"]
        TypeScriptSDKConcept["TypeScript SDK Usage"]
        CodeAwareConcept["AST-Based Code Compression"]
    end

    subgraph "Code Entity Space (Implementation)"
        AgnoWrapper["HeadroomAgnoModel<br/>(headroom/integrations/agno/model.py)"]
        LangChainWrapper["HeadroomChatModel<br/>(headroom/integrations/langchain/chat_model.py)"]
        StrandsWrapper["HeadroomStrandsModel<br/>(headroom/integrations/strands/model.py)"]
        MCPServer["HeadroomMCPCompressor<br/>(headroom/integrations/mcp/server.py)"]
        TypeScriptClient["HeadroomClient<br/>(sdk/typescript/src/client.ts)"]
        CodeCompressor["CodeAwareCompressor<br/>(headroom/transforms/code_compressor.py)"]
        
        CorePipeline["TransformPipeline<br/>(headroom/transforms/pipeline.py)"]
    end

    AgnoConcept -.-> AgnoWrapper
    LangChainConcept -.-> LangChainWrapper
    StrandsConcept -.-> StrandsWrapper
    MCPConcept -.-> MCPServer
    TypeScriptSDKConcept -.-> TypeScriptClient
    CodeAwareConcept -.-> CodeCompressor

    AgnoWrapper --> CorePipeline
    LangChainWrapper --> CorePipeline
    StrandsWrapper --> CorePipeline
    MCPServer --> CorePipeline
    TypeScriptClient --> CorePipeline
    CodeCompressor --> CorePipeline
```

**Key Observations**:
- All integrations converge on `TransformPipeline.apply()` using OpenAI-format messages [headroom/transforms/pipeline.py:50-100]().
- The `CodeAwareCompressor` provides language-specific AST parsing for Tier 1 (Python, JS, TS) and Tier 2 (Go, Rust, Java, C, C++) languages to ensure syntax-valid output [headroom/transforms/code_compressor.py:15-26]().
- Provider detection happens at initialization time to ensure accurate token counting for specific models like `gpt-4o` [headroom/integrations/langchain/chat_model.py:157-160]().

Sources: [headroom/integrations/agno/model.py:1-50](), [headroom/integrations/langchain/chat_model.py:1-150](), [headroom/transforms/code_compressor.py:1-41](), [headroom/transforms/pipeline.py:1-100]()

---

## Agno Integration

The Agno integration wraps any `agno.models.base.Model` with `HeadroomAgnoModel`, maintaining full compatibility with Agno's agent framework.

For details, see [Agno Integration](#5.1).

### Key Features
- **Provider Detection**: Automatically maps Agno models to Headroom providers for accurate token counting.
- **Capability Forwarding**: Forwards attributes like `thinking` and `reasoning_effort` to the underlying model, crucial for Claude's extended thinking modes.
- **Metrics Tracking**: Maintains `OptimizationMetrics` including `tokens_saved` and `savings_percent`.

Sources: [headroom/integrations/agno/model.py:52-64](), [headroom/integrations/agno/providers.py:1-50]()

---

## LangChain Integration

Headroom provides a specialized `HeadroomChatModel` for LangChain. This wrapper is necessary because LangChain callbacks cannot modify messages by design [headroom/integrations/langchain/chat_model.py:6-9]().

For details, see [Direct SDK Usage](#5.2).

### Key Components
- **`HeadroomChatModel`**: Intercepts `invoke`, `stream`, `ainvoke`, and `astream` calls to apply optimization [headroom/integrations/langchain/chat_model.py:118-151]().
- **Tool Handling**: Uses `_tool_call_args_to_json` to normalize tool call arguments for compression [headroom/integrations/langchain/chat_model.py:83-96]().
- **Metrics**: Exposes `total_tokens_saved` and `metrics_history` for observability [headroom/integrations/langchain/chat_model.py:143-151]().

Sources: [headroom/integrations/langchain/chat_model.py:1-150](), [tests/test_integrations/langchain/test_chat_model.py:101-136]()

---

## Direct SDK Usage

For applications that don't use a specific framework, Headroom provides direct SDK access via the `TransformPipeline` and specialized compressors.

For details, see [Direct SDK Usage](#5.2).

### Specialized Compressors
- **`CodeAwareCompressor`**: Uses `tree-sitter` for syntax-preserving compression. It preserves imports, signatures, and type annotations while compressing function bodies [headroom/transforms/code_compressor.py:7-12]().
- **`SmartCrusher`**: Handles JSON and tool outputs, preserving high-entropy identifiers and errors while crushing redundant array items [headroom/integrations/mcp/server.py:59-60]().

Sources: [headroom/transforms/code_compressor.py:1-41](), [headroom/transforms/pipeline.py:1-100]()

---

## TypeScript SDK

The `headroom-ai` npm package provides TypeScript bindings for Headroom optimization, including framework adapters for the Vercel AI SDK, Anthropic, and OpenAI.

For details, see [TypeScript SDK](#5.3).

---

## Strands & LiteLLM Integrations

Headroom provides specialized support for AWS Bedrock via the Strands framework and LiteLLM callbacks.

For details, see [Strands & LiteLLM Integrations](#5.4).

### Strands Support
- **`HeadroomStrandsModel`**: A wrapper for Bedrock agents that applies compression to incoming message sequences [headroom/integrations/strands/model.py:1-50]().
- **`HeadroomHookProvider`**: Intercepts tool execution events to compress large JSON outputs before they are returned to the LLM [headroom/integrations/strands/hooks.py:1-40]().

Sources: [headroom/integrations/strands/model.py:1-50](), [headroom/integrations/strands/hooks.py:1-40]()

---

## MCP Server

Headroom integrates with the Model Context Protocol (MCP) to provide optimization tools to modern IDE agents (Claude Code, Cursor).

For details, see [MCP Server](#5.5).

### Compression Profiles
The `HeadroomMCPCompressor` uses `MCPToolProfile` to apply specific strategies based on the tool name (e.g., Slack, Database, Logs, or File System) [headroom/integrations/mcp/server.py:81-137]().

**MCP Integration Flow**
```mermaid
graph LR
    subgraph "MCP Client (e.g. Cursor)"
        Agent["Agent"]
        Client["MCP Client"]
    end

    subgraph "Headroom MCP Logic"
        Compressor["HeadroomMCPCompressor<br/>(headroom/integrations/mcp/server.py)"]
        Profiles["DEFAULT_MCP_PROFILES<br/>(headroom/integrations/mcp/server.py)"]
        Crusher["SmartCrusher<br/>(headroom/transforms/smart_crusher.py)"]
    end

    subgraph "External Tool"
        Tool["Tool Output (Large JSON)"]
    end

    Agent --> Client
    Client --> Tool
    Tool -- "Raw Result" --> Compressor
    Compressor -- "Match Profile" --> Profiles
    Profiles -- "Strategy" --> Crusher
    Crusher -- "Compressed Result" --> Agent
```

Sources: [headroom/integrations/mcp/server.py:140-209](), [tests/test_integrations/mcp/test_server.py:1-50]()

---

## Integration Comparison

| Feature | Agno | LangChain | MCP Server |
| :--- | :--- | :--- | :--- |
| **Primary Class** | `HeadroomAgnoModel` | `HeadroomChatModel` | `HeadroomMCPCompressor` |
| **Target** | Agents | Chat LLMs | Tool Outputs |
| **Detection** | Auto-detect provider | `get_headroom_provider` | `MCPToolProfile` |
| **Format** | Agno Messages | LangChain Messages | JSON / Text |
| **Source File** | [headroom/integrations/agno/model.py:67]() | [headroom/integrations/langchain/chat_model.py:118]() | [headroom/integrations/mcp/server.py:140]() |

Sources: [headroom/integrations/agno/model.py:1-100](), [headroom/integrations/langchain/chat_model.py:1-150](), [headroom/integrations/mcp/server.py:1-150]()

---

# Page: Agno Integration

# Agno Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/client.py](headroom/client.py)
- [headroom/compression/handlers/code_handler.py](headroom/compression/handlers/code_handler.py)
- [headroom/compression/handlers/json_handler.py](headroom/compression/handlers/json_handler.py)
- [headroom/integrations/agno/model.py](headroom/integrations/agno/model.py)
- [headroom/integrations/langchain/chat_model.py](headroom/integrations/langchain/chat_model.py)
- [headroom/integrations/langchain/memory.py](headroom/integrations/langchain/memory.py)
- [headroom/parser.py](headroom/parser.py)
- [headroom/reporting/generator.py](headroom/reporting/generator.py)
- [headroom/transforms/code_compressor.py](headroom/transforms/code_compressor.py)
- [tests/test_code_aware_regressions.py](tests/test_code_aware_regressions.py)
- [tests/test_compression/test_code_handler.py](tests/test_compression/test_code_handler.py)
- [tests/test_compression/test_json_handler.py](tests/test_compression/test_json_handler.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_integrations/agno/test_model.py](tests/test_integrations/agno/test_model.py)
- [tests/test_integrations/langchain/test_chat_model.py](tests/test_integrations/langchain/test_chat_model.py)
- [tests/test_integrations/langchain/test_langchain_live.py](tests/test_integrations/langchain/test_langchain_live.py)
- [tests/test_parser.py](tests/test_parser.py)
- [tests/test_reporting.py](tests/test_reporting.py)
- [tests/test_reread_attribution.py](tests/test_reread_attribution.py)
- [tests/test_transforms/test_code_compressor.py](tests/test_transforms/test_code_compressor.py)
- [tests/test_transforms/test_code_compressor_cjk.py](tests/test_transforms/test_code_compressor_cjk.py)

</details>



## Purpose and Scope

This page documents the Agno framework integration, which provides automatic context optimization for AI agents built with [Agno](https://github.com/agno-agi/agno) (formerly Phidata). The integration wraps any Agno model to apply Headroom transforms before each API call, achieving 50-90% token reduction while maintaining full compatibility with Agno's Agent system.

For direct SDK usage without frameworks, see [Direct SDK Usage](5.2). For general framework integration concepts, see [Framework Integrations](5).

---

## Architecture Overview

### Integration Position

```mermaid
graph TB
    subgraph "User Application"
        AgentCode["Agent Code<br/>agent.run(message)"]
    end
    
    subgraph "Agno Framework"
        AgnoAgent["agno.agent.Agent"]
        ModelInterface["agno.models.base.Model"]
    end
    
    subgraph "Headroom Integration Layer"
        HeadroomAgnoModel["HeadroomAgnoModel<br/>(extends Model)"]
        OptimizationMetrics["OptimizationMetrics"]
        MessageConversion["Message Conversion<br/>_convert_messages_to_openai()"]
    end
    
    subgraph "Headroom Core"
        TransformPipeline["TransformPipeline"]
        ProviderDetection["get_headroom_provider()<br/>get_model_name_from_agno()"]
    end
    
    subgraph "Wrapped Agno Models"
        OpenAIChat["agno.models.openai.OpenAIChat"]
        Claude["agno.models.anthropic.Claude"]
        Gemini["agno.models.google.Gemini"]
        Ollama["agno.models.ollama.Ollama"]
    end
    
    subgraph "LLM Providers"
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
        Google["Google API"]
        LocalLLM["Local LLMs"]
    end
    
    AgentCode --> AgnoAgent
    AgnoAgent --> ModelInterface
    ModelInterface --> HeadroomAgnoModel
    
    HeadroomAgnoModel --> MessageConversion
    HeadroomAgnoModel --> OptimizationMetrics
    MessageConversion --> TransformPipeline
    HeadroomAgnoModel --> ProviderDetection
    ProviderDetection --> TransformPipeline
    
    HeadroomAgnoModel --> OpenAIChat
    HeadroomAgnoModel --> Claude
    HeadroomAgnoModel --> Gemini
    HeadroomAgnoModel --> Ollama
    
    OpenAIChat --> OpenAI
    Claude --> Anthropic
    Gemini --> Google
    Ollama --> LocalLLM
```

**System Position**: `HeadroomAgnoModel` sits between Agno's `Agent` and the underlying model provider, intercepting messages at the model boundary. It extends `agno.models.base.Model` to maintain full compatibility with Agno's validation and agent system [headroom/integrations/agno/model.py:68-74]().

Sources: [headroom/integrations/agno/model.py:68-157](), [tests/test_integrations/agno/test_model.py:590-702]()

---

## HeadroomAgnoModel Class

### Class Structure and Dataclass Fields

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +id: str
        +name: str
        +provider: str
        +invoke()
        +ainvoke()
        +invoke_stream()
        +ainvoke_stream()
    }
    
    class HeadroomAgnoModel {
        +id: str
        +name: str
        +provider: str
        +wrapped_model: Any
        +headroom_config: HeadroomConfig
        +headroom_mode: HeadroomMode
        +auto_detect_provider: bool
        -_metrics_history: list[OptimizationMetrics]
        -_total_tokens_saved: int
        -_pipeline: TransformPipeline
        -_headroom_provider: Any
        -_lock: threading.Lock
        -_initialized: bool
        +__post_init__()
        +pipeline: TransformPipeline
        +total_tokens_saved: int
        +metrics_history: list
        +_forward_capability_attributes()
        +_convert_messages_to_openai()
        +_optimize_messages()
        +response()
        +response_stream()
        +aresponse()
        +aresponse_stream()
        +invoke()
        +ainvoke()
        +invoke_stream()
        +ainvoke_stream()
    }
    
    class OptimizationMetrics {
        +request_id: str
        +timestamp: datetime
        +tokens_before: int
        +tokens_after: int
        +tokens_saved: int
        +savings_percent: float
        +transforms_applied: list[str]
        +model: str
    }
    
    class TransformPipeline {
        +apply()
    }
    
    Model <|-- HeadroomAgnoModel
    HeadroomAgnoModel --> OptimizationMetrics
    HeadroomAgnoModel --> TransformPipeline
```

**Dataclass Architecture**: `HeadroomAgnoModel` is implemented as a dataclass extending `Model` [headroom/integrations/agno/model.py:68](). The dataclass uses `field()` with `repr=False` and `compare=False` for internal state fields to avoid pollution of the dataclass comparison and string representation [headroom/integrations/agno/model.py:140-147]().

**Required Fields**:
- `id`: Model identifier, set to `"headroom:{wrapped_model.id}"` [headroom/integrations/agno/model.py:158]()
- `name`: Model name, forwarded from wrapped model [headroom/integrations/agno/model.py:162]()
- `provider`: Provider name, forwarded from wrapped model [headroom/integrations/agno/model.py:164]()

**Configuration Fields**:
- `wrapped_model`: The underlying Agno model being wrapped (required) [headroom/integrations/agno/model.py:134]()
- `headroom_config`: Optional `HeadroomConfig` for customization [headroom/integrations/agno/model.py:135]()
- `headroom_mode`: Deprecated mode parameter (use `HeadroomConfig.default_mode`) [headroom/integrations/agno/model.py:136, 175-180]()
- `auto_detect_provider`: Enable automatic provider detection (default: `True`) [headroom/integrations/agno/model.py:137]()

**Internal State**:
- `_metrics_history`: Rolling buffer of `OptimizationMetrics` [headroom/integrations/agno/model.py:140-142]()
- `_total_tokens_saved`: Cumulative token savings counter [headroom/integrations/agno/model.py:143]()
- `_pipeline`: Lazy-initialized `TransformPipeline` [headroom/integrations/agno/model.py:144]()
- `_headroom_provider`: Detected provider instance [headroom/integrations/agno/model.py:145]()
- `_lock`: Thread-safety lock for shared state [headroom/integrations/agno/model.py:146]()
- `_initialized`: Initialization guard flag [headroom/integrations/agno/model.py:147]()

Sources: [headroom/integrations/agno/model.py:53-182]()

### Reasoning Modes and Compatibility

A critical aspect of the Agno integration is the handling of reasoning/thinking blocks. Claude's native extended thinking and Agno's framework-level reasoning flow are incompatible [headroom/integrations/agno/model.py:76-79]().

1.  **Claude Extended Thinking**: Native structured blocks via `thinking` config on the model. Do NOT use `reasoning=True` on the Agent [headroom/integrations/agno/model.py:80-83]().
2.  **Agno Reasoning Flow**: Framework-level CoT using `<thinking>` tags. Set `reasoning=True` on the Agent and use `wrapped.underlying_model` for proper detection [headroom/integrations/agno/model.py:85-89, 112-119]().

The `_forward_capability_attributes()` method ensures framework introspection (like reasoning detection) can access capabilities like `thinking` or `reasoning_effort` through the wrapper [headroom/integrations/agno/model.py:188-199]().

Sources: [headroom/integrations/agno/model.py:76-119](), [headroom/integrations/agno/model.py:188-199]()

### Initialization Process

```mermaid
sequenceDiagram
    participant User
    participant HeadroomAgnoModel
    participant WrappedModel as "Wrapped Agno Model"
    participant Config as "HeadroomConfig"
    
    User->>HeadroomAgnoModel: HeadroomAgnoModel(wrapped_model=model)
    
    HeadroomAgnoModel->>HeadroomAgnoModel: __post_init__()
    HeadroomAgnoModel->>HeadroomAgnoModel: _check_agno_available()
    
    alt wrapped_model is None
        HeadroomAgnoModel-->>User: ValueError
    end
    
    HeadroomAgnoModel->>WrappedModel: hasattr(id)
    WrappedModel-->>HeadroomAgnoModel: id value
    HeadroomAgnoModel->>HeadroomAgnoModel: Set id = "headroom:{wrapped_id}"
    
    HeadroomAgnoModel->>HeadroomAgnoModel: _forward_capability_attributes()
    
    alt headroom_config is None
        HeadroomAgnoModel->>Config: HeadroomConfig()
        Config-->>HeadroomAgnoModel: Default config
    end
    
    HeadroomAgnoModel->>HeadroomAgnoModel: Set _initialized = True
    
    HeadroomAgnoModel-->>User: Initialized model
```

**Initialization Steps**:

1.  **Availability Check**: Verifies Agno is installed via `_check_agno_available()` [headroom/integrations/agno/model.py:151]().
2.  **Null Validation**: Raises `ValueError` if `wrapped_model` is `None` [headroom/integrations/agno/model.py:153-154]().
3.  **ID Derivation**: Sets `id` to `"headroom:{wrapped_model.id}"` if available [headroom/integrations/agno/model.py:157-158]().
4.  **Attribute Forwarding**: Copies `name` and `provider` from wrapped model [headroom/integrations/agno/model.py:161-164]().
5.  **Capability Forwarding**: Maps reasoning-related attributes from the wrapped model to the wrapper [headroom/integrations/agno/model.py:168, 188-199]().
6.  **Config Initialization**: Creates default `HeadroomConfig` if not provided [headroom/integrations/agno/model.py:171-172]().
7.  **Initialization Flag**: Sets `_initialized` to guard against recursion in `__getattr__` [headroom/integrations/agno/model.py:182]().

Sources: [headroom/integrations/agno/model.py:149-187](), [tests/test_integrations/agno/test_model.py:152-184]()

### Provider Detection

The `pipeline` property lazily initializes the `TransformPipeline` and detects the appropriate Headroom provider.

```mermaid
graph TD
    A[HeadroomAgnoModel.pipeline] --> B{_pipeline is None?};
    B -- Yes --> C[Acquire _lock];
    C --> D{_pipeline is still None?};
    D -- Yes --> E{auto_detect_provider?};
    E -- Yes --> F[get_headroom_provider(wrapped_model)];
    F --> G[Set _headroom_provider];
    E -- No --> H[Set _headroom_provider = OpenAIProvider()];
    G --> I[Create TransformPipeline(config, _headroom_provider)];
    H --> I;
    I --> J[Set _pipeline];
    J --> K[Release _lock];
    K --> L[Return _pipeline];
    B -- No --> L;
```

The `get_headroom_provider()` function in `headroom.integrations.agno.providers` determines the correct Headroom provider (e.g., `OpenAIProvider`, `AnthropicProvider`, `GoogleProvider`) based on the `wrapped_model`'s class name, module path, or model ID [headroom/integrations/agno/model.py:228-234](). This ensures accurate token counting and context limit handling.

Sources: [headroom/integrations/agno/model.py:222-241](), [headroom/integrations/agno/providers.py:19-99]()

---

## Message Optimization Flow

### Core Optimization Process

```mermaid
sequenceDiagram
    participant HeadroomAgnoModel
    participant AgnoMessages as "Agno Messages"
    participant OpenAIMessages as "OpenAI Messages"
    participant TransformPipeline
    participant HeadroomProvider
    participant OptimizationMetrics
    
    HeadroomAgnoModel->>AgnoMessages: _optimize_messages(messages, model_name)
    
    AgnoMessages->>OpenAIMessages: _convert_messages_to_openai()
    
    HeadroomAgnoModel->>HeadroomProvider: get_context_limit(model_name)
    HeadroomProvider-->>HeadroomAgnoModel: context_limit
    
    HeadroomAgnoModel->>TransformPipeline: apply(openai_messages, context_limit, model_name)
    TransformPipeline-->>HeadroomAgnoModel: TransformResult
    
    alt Optimization Failed
        HeadroomAgnoModel->>HeadroomAgnoModel: Log warning, fallback to original messages
        HeadroomAgnoModel->>HeadroomAgnoModel: Estimate tokens (len(content) // 4)
    end
    
    HeadroomAgnoModel->>OptimizationMetrics: Record metrics
    HeadroomAgnoModel->>HeadroomAgnoModel: Update _total_tokens_saved
    
    HeadroomAgnoModel-->>OpenAIMessages: Return optimized messages and metrics
```

**Optimization Pipeline Phases**:

1.  **Message Conversion**: Convert Agno `Message` objects or dicts to OpenAI format using `_convert_messages_to_openai()` [headroom/integrations/agno/model.py:303-304, 253-284]().
2.  **Model Identification**: Extract model name from wrapped model via `get_model_name_from_agno()` [headroom/integrations/agno/model.py:321]().
3.  **Pipeline Initialization**: Ensure `TransformPipeline` is ready with the correct provider via the `pipeline` property [headroom/integrations/agno/model.py:324, 222-241]().
4.  **Context Limit Resolution**: Get model's token limit via `_headroom_provider.get_context_limit()` [headroom/integrations/agno/model.py:327-329]().
5.  **Optimization**: Apply `TransformPipeline.apply()` to the messages [headroom/integrations/agno/model.py:332-337]().
6.  **Error Handling**: Fallback to original messages on failure, estimating tokens at 1 per 4 chars [headroom/integrations/agno/model.py:342-362]().
7.  **Metrics Recording**: Track results in `_metrics_history` and `_total_tokens_saved` [headroom/integrations/agno/model.py:365-384]().
8.  **Delegation**: Call the wrapped model's `response` or `invoke` methods with optimized messages [headroom/integrations/agno/model.py:405, 515]().

Sources: [headroom/integrations/agno/model.py:296-389](), [headroom/integrations/agno/model.py:391-405]()

---

## Response Method Implementations

### Sync and Async Support

| Method | Type | Streaming | Implementation |
| :--- | :--- | :--- | :--- |
| `response()` | Sync | No | Primary entry point for Agno Agents [headroom/integrations/agno/model.py:391-405]() |
| `response_stream()` | Sync | Yes | Yields from wrapped model's stream [headroom/integrations/agno/model.py:407-418]() |
| `aresponse()` | Async | No | Runs optimization in executor [headroom/integrations/agno/model.py:420-440]() |
| `aresponse_stream()` | Async | Yes | Async generator for streaming [headroom/integrations/agno/model.py:442-467]() |

The class also implements the Agno `invoke` interface (`invoke`, `ainvoke`, `invoke_stream`, `ainvoke_stream`) which internally call the `response` methods after optimization [headroom/integrations/agno/model.py:498-586]().

Sources: [headroom/integrations/agno/model.py:391-467](), [headroom/integrations/agno/model.py:498-586]()

---

## Metrics and Observability

### Tracking and Summary

**OptimizationMetrics Structure** [headroom/integrations/agno/model.py:54-65]():
Includes `request_id`, `timestamp`, `tokens_before`, `tokens_after`, `tokens_saved`, `savings_percent`, `transforms_applied`, and `model`.

**Observability Methods**:
- `get_savings_summary()`: Returns a dictionary with `total_saved`, `avg_savings_percent`, and `requests_optimized` [headroom/integrations/agno/model.py:469-485]().
- `reset()`: Clears metrics history and resets the savings counter [headroom/integrations/agno/model.py:487-495]().

Sources: [headroom/integrations/agno/model.py:53-65](), [headroom/integrations/agno/model.py:469-495]()

---

## Standalone Optimization Function

### optimize_messages()

A utility function for one-off optimization without the model wrapper [headroom/integrations/agno/model.py:603-632]().

```python
from headroom.integrations.agno import optimize_messages

messages = [{"role": "user", "content": "..."}]
optimized, metrics = optimize_messages(messages, model="gpt-4o")
```

It initializes a temporary `TransformPipeline` using the `OpenAIProvider` by default and applies the optimization logic used by the class wrapper [headroom/integrations/agno/model.py:633-676]().

Sources: [headroom/integrations/agno/model.py:603-676](), [tests/test_integrations/agno/test_model.py:476-528]()

---

## Limitations

1.  **CPU Overhead**: Optimization is CPU-bound. For high-throughput async applications, this may increase latency if not handled in a separate process or optimized executor [headroom/integrations/agno/model.py:423-426]().
2.  **Provider Specifics**: While `auto_detect_provider` is robust, unknown custom models default to `OpenAIProvider`, which might result in inaccurate token counting for non-OpenAI-compatible models [headroom/integrations/agno/model.py:228-234]().
3.  **Metrics History**: The internal history is limited to the last 100 requests to prevent memory leaks [headroom/integrations/agno/model.py:384]().

Sources: [headroom/integrations/agno/model.py:228-426]()

---

# Page: Direct SDK Usage

# Direct SDK Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/__init__.py](headroom/__init__.py)
- [headroom/cache/__init__.py](headroom/cache/__init__.py)
- [headroom/client.py](headroom/client.py)
- [headroom/compress.py](headroom/compress.py)
- [headroom/compression/__init__.py](headroom/compression/__init__.py)
- [headroom/compression/handlers/__init__.py](headroom/compression/handlers/__init__.py)
- [headroom/compression/handlers/base.py](headroom/compression/handlers/base.py)
- [headroom/compression/masks.py](headroom/compression/masks.py)
- [headroom/compression/universal.py](headroom/compression/universal.py)
- [headroom/integrations/agno/model.py](headroom/integrations/agno/model.py)
- [headroom/models/__init__.py](headroom/models/__init__.py)
- [headroom/parser.py](headroom/parser.py)
- [headroom/providers/__init__.py](headroom/providers/__init__.py)
- [headroom/reporting/generator.py](headroom/reporting/generator.py)
- [headroom/telemetry/beacon.py](headroom/telemetry/beacon.py)
- [headroom/transforms/__init__.py](headroom/transforms/__init__.py)
- [pyproject.toml](pyproject.toml)
- [sql/create_proxy_telemetry_v2.sql](sql/create_proxy_telemetry_v2.sql)
- [tests/test_compress_api.py](tests/test_compress_api.py)
- [tests/test_compression/test_evals.py](tests/test_compression/test_evals.py)
- [tests/test_compression/test_llm_eval.py](tests/test_compression/test_llm_eval.py)
- [tests/test_compression/test_masks.py](tests/test_compression/test_masks.py)
- [tests/test_compression/test_universal.py](tests/test_compression/test_universal.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_integrations/agno/test_model.py](tests/test_integrations/agno/test_model.py)
- [tests/test_issue_746_tool_search.py](tests/test_issue_746_tool_search.py)
- [tests/test_openai_tool_search_deferral.py](tests/test_openai_tool_search_deferral.py)
- [tests/test_parser.py](tests/test_parser.py)
- [tests/test_reporting.py](tests/test_reporting.py)
- [tests/test_reread_attribution.py](tests/test_reread_attribution.py)
- [uv.lock](uv.lock)

</details>



This page documents the direct SDK integration path for Headroom, which provides programmatic control over the transform pipeline without framework-specific wrappers. Direct SDK usage is appropriate when you need fine-grained control over optimization, custom integration with existing LLM clients, or auditing/simulation modes for testing.

---

## Core Components

Direct SDK usage centers on three main classes: `HeadroomClient` for high-level operations, `TransformPipeline` for direct pipeline construction, and `HeadroomConfig` for configuration.

### Component Hierarchy

```mermaid
graph TB
    User["Application Code"]
    
    subgraph "SDK Entry Points"
        Client["HeadroomClient<br/>headroom/client.py"]
        Pipeline["TransformPipeline<br/>headroom/transforms/pipeline.py"]
        CompressFn["compress()<br/>headroom/compress.py"]
    end
    
    subgraph "Configuration"
        Config["HeadroomConfig<br/>headroom/config.py"]
        Mode["HeadroomMode<br/>OPTIMIZE/AUDIT/SIMULATE"]
    end
    
    subgraph "Core Pipeline"
        Router["ContentRouter<br/>headroom/transforms/content_router.py"]
        Transforms["Transform Instances<br/>SmartCrusher, CacheAligner, etc"]
    end
    
    subgraph "Results"
        Result["TransformResult / CompressResult<br/>headroom/config.py"]
        Metrics["RequestMetrics<br/>tokens_saved, transforms_applied"]
    end
    
    User --> Client
    User --> Pipeline
    User --> CompressFn
    
    Client --> Config
    Client --> Pipeline
    
    Pipeline --> Router
    Router --> Transforms
    
    Transforms --> Result
    Result --> Metrics
    
    Config --> Mode
    Mode --> Pipeline
```

**Sources:** [headroom/client.py:1-35](), [headroom/transforms/pipeline.py:1-35](), [headroom/compress.py:1-157]()

---

## HeadroomClient

`HeadroomClient` is the high-level SDK interface that wraps `TransformPipeline` with convenience methods and automatic provider detection. It supports both OpenAI-style (`chat.completions`) and Anthropic-style (`messages`) API patterns [headroom/client.py:41-205]().

### Initialization

The client is typically initialized by wrapping an existing LLM provider client and specifying a default mode [headroom/__init__.py:14-22]().

```python
from headroom import HeadroomClient, OpenAIProvider
from openai import OpenAI

# Wrap your existing client
client = HeadroomClient(
    original_client=OpenAI(),
    provider=OpenAIProvider(),
    default_mode="optimize",
)
```

### Message Optimization

The client provides a `create` method that mimics the underlying LLM provider while applying Headroom transforms [headroom/client.py:47-90]():

```python
response = client.chat.completions.create(
    model="gpt-4o",
    messages=[
        {"role": "user", "content": "Hello!"},
    ],
    # Headroom-specific overrides
    headroom_mode="optimize",
    headroom_keep_turns=2
)
```

**Sources:** [headroom/client.py:38-205](), [headroom/__init__.py:14-22]()

---

## TransformPipeline

`TransformPipeline` is the core orchestration class that applies transforms in sequence [headroom/transforms/pipeline.py:52-65](). It is responsible for the multi-stage optimization process including compression, cache alignment, and context management.

### Pipeline Execution Flow

```mermaid
graph LR
    subgraph "TransformPipeline Execution"
        Messages["Input Messages"]
        Stage1["Stage 1: Cache Aligner<br/>headroom.transforms.cache_aligner.CacheAligner"]
        Stage2["Stage 2: Content Router<br/>headroom.transforms.content_router.ContentRouter"]
        Output["TransformResult"]
    end
    
    Messages --> Stage1
    Stage1 --> Stage2
    Stage2 --> Output
```

### Transform Order

The pipeline executes transforms in a specific order to maximize efficiency:
1.  **Cache Aligner**: Normalizes prefixes and handles dynamic content to maximize provider cache hits [headroom/cache/__init__.py:1-10]().
2.  **Content Router**: Intelligently routes content to specialized compressors based on detected type [headroom/transforms/content_router.py:1-21]().

The pipeline supports a canonical set of stages defined in `CANONICAL_PIPELINE_STAGES`, allowing for modular extensions [headroom/__init__.py:185-188]().

**Sources:** [headroom/transforms/pipeline.py:52-135](), [headroom/transforms/content_router.py:1-33](), [headroom/__init__.py:185-188]()

---

## HeadroomConfig and Modes

`HeadroomConfig` controls pipeline behavior through operational modes and feature flags [headroom/config.py:13-19]().

### HeadroomMode Enum

The system operates in three primary modes:
*   **`OPTIMIZE`**: The default production mode. Applies deterministic transforms and modifies messages to reduce token count [headroom/client.py:19]().
*   **`AUDIT`**: Observe and count potential savings without modifying the content sent to the LLM [headroom/client.py:54]().
*   **`SIMULATE`**: Returns a transform plan and projected savings without making an actual API call [headroom/client.py:92-122]().

### Simulation Usage

The SDK allows simulating optimization to inspect the plan before execution via `HeadroomClient.simulate()` [headroom/client.py:92-122]():

```python
plan = client.chat.completions.simulate(
    model="gpt-4o",
    messages=large_messages,
)
print(f"Would save {plan.tokens_saved} tokens")
```

**Sources:** [headroom/client.py:19-122](), [headroom/config.py:13-19]()

---

## Simple One-Function API: `compress()`

For stateless integrations where a full client object is not desired, Headroom provides a single-function `compress()` API in `headroom/compress.py` [headroom/compress.py:162-201]().

```python
from headroom import compress

result = compress(
    messages, 
    model="claude-sonnet-4-5-20250929",
    target_ratio=0.5,  # Keep 50% for text compression
    protect_recent=4   # Don't touch last 4 turns
)

# Use result.messages in your LLM call
print(f"Saved {result.tokens_saved} tokens")
```

### CompressConfig Options

The `CompressConfig` dataclass controls the behavior of the `compress()` function [headroom/compress.py:78-140]():
*   **`compress_user_messages`**: Whether to optimize user-role content. Defaults to `False` for coding agents to preserve intent [headroom/compress.py:101-104]().
*   **`protect_recent`**: Number of recent messages to exclude from compression to maintain active conversation context (default: `4`) [headroom/compress.py:111-113]().
*   **`target_ratio`**: Keep ratio for text compression (ML-based). `None` lets the model decide [headroom/compress.py:119-123]().
*   **`min_tokens_to_compress`**: Minimum token threshold to trigger optimization (default: `250`) [headroom/compress.py:125-128]().

**Sources:** [headroom/compress.py:78-201]()

---

## TransformResult Metadata

Both `HeadroomClient` and the `compress()` function return metadata describing the optimization results via `TransformResult` or `CompressResult` [headroom/compress.py:142-160]().

### Metadata Fields

| Field | Type | Description |
|-------|------|-------------|
| `tokens_before` | `int` | Token count before compression [headroom/compress.py:155](). |
| `tokens_after` | `int` | Token count after compression [headroom/compress.py:156](). |
| `tokens_saved` | `int` | Total tokens removed [headroom/compress.py:157](). |
| `compression_ratio`| `float`| Ratio of tokens saved (0.0 to 1.0) [headroom/compress.py:158](). |
| `transforms_applied`| `list[str]`| Names of transforms that modified content [headroom/compress.py:159](). |

**Sources:** [headroom/compress.py:142-160]()

---

## Specialized Transformers

### ContentRouter
The `ContentRouter` uses ML-based detection (via Magika) or regex fallbacks to identify content types like JSON, Code, or Logs [headroom/compression/universal.py:1-18](). It then delegates to specific structure handlers [headroom/compression/universal.py:152-157]().

### SmartCrusher (JSON)
`SmartCrusher` specializes in JSON compression by identifying repetitive structures and preserving anomalies or errors [headroom/__init__.py:7-9](). It is routed via `JSONStructureHandler` [headroom/compression/universal.py:154]().

### UniversalCompressor
The `UniversalCompressor` acts as a high-level entry point that combines content detection, structure preservation, and ML-based text compression (Kompress) [headroom/compression/universal.py:114-128]().

**Sources:** [headroom/compression/universal.py:1-157](), [headroom/__init__.py:7-9]()

---

# Page: TypeScript SDK

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [plugins/openclaw/package-lock.json](plugins/openclaw/package-lock.json)
- [plugins/openclaw/package.json](plugins/openclaw/package.json)
- [plugins/openclaw/src/tools/headroom-retrieve.ts](plugins/openclaw/src/tools/headroom-retrieve.ts)
- [plugins/openclaw/tsconfig.json](plugins/openclaw/tsconfig.json)
- [sdk/typescript/package-lock.json](sdk/typescript/package-lock.json)
- [sdk/typescript/package.json](sdk/typescript/package.json)
- [sdk/typescript/src/index.ts](sdk/typescript/src/index.ts)
- [sdk/typescript/src/paths.ts](sdk/typescript/src/paths.ts)
- [sdk/typescript/src/utils/format.ts](sdk/typescript/src/utils/format.ts)
- [sdk/typescript/test/format-integration.test.ts](sdk/typescript/test/format-integration.test.ts)
- [sdk/typescript/test/mdx-examples.test.ts](sdk/typescript/test/mdx-examples.test.ts)
- [sdk/typescript/test/paths.test.ts](sdk/typescript/test/paths.test.ts)
- [sdk/typescript/test/utils/detect-format.test.ts](sdk/typescript/test/utils/detect-format.test.ts)
- [sdk/typescript/test/utils/format.test.ts](sdk/typescript/test/utils/format.test.ts)
- [sdk/typescript/test/vercel-ai-e2e.test.ts](sdk/typescript/test/vercel-ai-e2e.test.ts)

</details>



The `headroom-ai` npm package provides a high-performance TypeScript client for Headroom, enabling context optimization and cost reduction in LLM applications. It supports direct message compression, framework-specific adapters, and a "shared context" mechanism for multi-agent coordination. The package version is `0.29.0` [sdk/typescript/package.json:3]().

## Core Components

The SDK is structured around the `HeadroomClient`, which communicates with a Headroom proxy instance (defaulting to `http://localhost:8787`) [sdk/typescript/src/index.ts:113-140]().

### HeadroomClient
The `HeadroomClient` is the primary interface for interacting with the Headroom Proxy. It provides specialized sub-clients for OpenAI and Anthropic protocol compatibility.

*   **`chat.completions.create()`**: A passthrough for OpenAI-style requests that applies automatic compression by routing through the proxy's `/v1/chat/completions` endpoint.
*   **`messages.create()`**: A passthrough for Anthropic-style requests routing through `/v1/messages`.
*   **`compress()`**: Direct access to the `/v1/compress` endpoint for optimizing message arrays without immediate LLM execution [sdk/typescript/src/index.ts:2]().

### The `compress()` Function
The standalone `compress()` function provides a universal entry point that handles format detection, hook execution, and normalization [sdk/typescript/src/index.ts:2]().

#### Data Flow: Universal Compression
The following diagram illustrates how the SDK bridges diverse framework formats into the internal Headroom protocol.

**Format Normalization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Messages (Any Format)"]
    end

    subgraph "Code Entity Space (headroom-ai)"
        B["compress() (compress.js)"]
        C["detectFormat() (format.ts)"]
        D["toOpenAI() (format.ts)"]
        E["HeadroomClient.compress() (client.js)"]
        F["fromOpenAI() (format.ts)"]
    end

    subgraph "Remote Space"
        G["Headroom Proxy (/v1/compress)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> G
    G --> E
    E --> F
    F --> B
```
Sources: [sdk/typescript/src/index.ts:2-9](), [sdk/typescript/src/utils/format.ts:33-62]()

## Framework Adapters

Headroom provides first-class adapters for popular TypeScript AI frameworks, ensuring that context optimization can be added with minimal code changes. These are exposed via sub-exports in `package.json` [sdk/typescript/package.json:14-65]().

| Adapter | Export Path | Target Framework |
| :--- | :--- | :--- |
| **Vercel AI SDK** | `headroom-ai/vercel-ai` | `ai` package (Core SDK) |
| **OpenAI** | `headroom-ai/openai` | `openai` official SDK |
| **Anthropic** | `headroom-ai/anthropic` | `@anthropic-ai/sdk` |
| **Gemini** | `headroom-ai/gemini` | Google Generative AI |

### Universal Format Detection
The SDK uses structural markers to detect message formats without requiring manual configuration [sdk/typescript/src/utils/format.ts:33-62]():
*   **Gemini**: Detected by the presence of a `parts` field instead of `content`, or the "model" role [sdk/typescript/src/utils/format.ts:36-39]().
*   **Vercel AI SDK**: Detected by hyphenated content types like `tool-call` or `tool-result` [sdk/typescript/src/utils/format.ts:51]().
*   **Anthropic**: Detected by underscored content types like `tool_use` or `tool_result` [sdk/typescript/src/utils/format.ts:53]().
*   **OpenAI**: Detected by `tool_calls` on assistant messages or `tool_call_id` in tool messages [sdk/typescript/src/utils/format.ts:42-45]().

## SharedContext for Multi-Agent Workflows

The `SharedContext` class enables agents to share a compressed, persistent memory space [sdk/typescript/src/index.ts:105-110](). This is particularly useful for hand-offs where one agent needs the context of a previous agent's work without inflating the token count of every message.

**Multi-Agent Context Handoff**
```mermaid
sequenceDiagram
    participant A as Agent Alpha
    participant SC as "SharedContext (shared-context.ts)"
    participant P as "Headroom Proxy (/v1/compress)"
    participant B as Agent Beta

    A->>SC: "put('task_results', large_data)"
    SC->>P: "POST /v1/compress"
    P-->>SC: "Compressed Artifact"
    SC->>SC: "Store in Local Cache"
    
    B->>SC: "get('task_results')"
    SC->>B: "Return Optimized Context"
```
Sources: [sdk/typescript/src/index.ts:104-110](), [sdk/typescript/src/shared-context.ts:1-110]()

## Configuration & Environment

The SDK mirrors the Python implementation's filesystem contract, using environment variables to locate configuration and state files [sdk/typescript/src/paths.ts:11-37]().

| Variable | Purpose | Default |
| :--- | :--- | :--- |
| `HEADROOM_WORKSPACE_DIR` | Root for all Headroom data [sdk/typescript/src/paths.ts:15]() | `~/.headroom` |
| `HEADROOM_CONFIG_DIR` | Location of configuration [sdk/typescript/src/paths.ts:11]() | `~/.headroom/config` |
| `HEADROOM_SAVINGS_PATH` | Persistence for token savings [sdk/typescript/src/paths.ts:12]() | `~/.headroom/proxy_savings.json` |
| `HEADROOM_TOIN_PATH` | TOIN learning pattern storage [sdk/typescript/src/paths.ts:14]() | `~/.headroom/toin.json` |

Sources: [sdk/typescript/src/index.ts:113-140](), [sdk/typescript/test/paths.test.ts:83-116]()

## Error Handling

The SDK defines a comprehensive error hierarchy to distinguish between network issues, authentication failures, and compression-specific logic errors [sdk/typescript/src/index.ts:36-49]().

| Error Class | Triggering Condition |
| :--- | :--- |
| `HeadroomConnectionError` | Proxy is unreachable or timed out [sdk/typescript/src/index.ts:38](). |
| `HeadroomAuthError` | Invalid `HEADROOM_API_KEY` [sdk/typescript/src/index.ts:39](). |
| `HeadroomCompressError` | Proxy returned a 4xx/5xx during compression [sdk/typescript/src/index.ts:40](). |
| `TokenizationError` | Local token estimation failed [sdk/typescript/src/index.ts:44](). |
| `ValidationError` | Invalid message format or parameters [sdk/typescript/src/index.ts:46](). |

Sources: [sdk/typescript/src/index.ts:36-49](), [sdk/typescript/src/errors.ts:1-50]()

---

# Page: Strands & LiteLLM Integrations

# Strands & LiteLLM Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/strands_bedrock_demo.py](examples/strands_bedrock_demo.py)
- [examples/strands_bundle_demo.py](examples/strands_bundle_demo.py)
- [examples/strands_mcp_dispatch_test.py](examples/strands_mcp_dispatch_test.py)
- [examples/strands_via_proxy_demo.py](examples/strands_via_proxy_demo.py)
- [headroom/backends/__init__.py](headroom/backends/__init__.py)
- [headroom/backends/anyllm.py](headroom/backends/anyllm.py)
- [headroom/backends/base.py](headroom/backends/base.py)
- [headroom/backends/litellm.py](headroom/backends/litellm.py)
- [headroom/cache/dynamic_detector.py](headroom/cache/dynamic_detector.py)
- [headroom/cache/openai.py](headroom/cache/openai.py)
- [headroom/cache/semantic.py](headroom/cache/semantic.py)
- [headroom/ccr/batch_processor.py](headroom/ccr/batch_processor.py)
- [headroom/evals/README.md](headroom/evals/README.md)
- [headroom/evals/__init__.py](headroom/evals/__init__.py)
- [headroom/evals/__main__.py](headroom/evals/__main__.py)
- [headroom/evals/batch_compression_eval.py](headroom/evals/batch_compression_eval.py)
- [headroom/evals/core.py](headroom/evals/core.py)
- [headroom/evals/datasets.py](headroom/evals/datasets.py)
- [headroom/evals/metrics.py](headroom/evals/metrics.py)
- [headroom/evals/reports/__init__.py](headroom/evals/reports/__init__.py)
- [headroom/evals/runners/__init__.py](headroom/evals/runners/__init__.py)
- [headroom/evals/runners/before_after.py](headroom/evals/runners/before_after.py)
- [headroom/graph/tokensave_installer.py](headroom/graph/tokensave_installer.py)
- [headroom/integrations/asgi.py](headroom/integrations/asgi.py)
- [headroom/integrations/litellm_callback.py](headroom/integrations/litellm_callback.py)
- [headroom/integrations/strands/__init__.py](headroom/integrations/strands/__init__.py)
- [headroom/integrations/strands/bundle.py](headroom/integrations/strands/bundle.py)
- [tests/_dotenv.py](tests/_dotenv.py)
- [tests/test_backend_bugs.py](tests/test_backend_bugs.py)
- [tests/test_backends/test_bedrock_botocore_preflight.py](tests/test_backends/test_bedrock_botocore_preflight.py)
- [tests/test_bundled_tools_savings.py](tests/test_bundled_tools_savings.py)
- [tests/test_cache/test_dynamic_detector.py](tests/test_cache/test_dynamic_detector.py)
- [tests/test_cli/conftest.py](tests/test_cli/conftest.py)
- [tests/test_cli/test_tokensave_helpers.py](tests/test_cli/test_tokensave_helpers.py)
- [tests/test_compression_summary_hard_eval.py](tests/test_compression_summary_hard_eval.py)
- [tests/test_compression_summary_integration.py](tests/test_compression_summary_integration.py)
- [tests/test_compression_summary_tool_eval.py](tests/test_compression_summary_tool_eval.py)
- [tests/test_evals_cjk_tokenization.py](tests/test_evals_cjk_tokenization.py)
- [tests/test_memory_tracker_integration.py](tests/test_memory_tracker_integration.py)
- [tests/test_memory_usage_integration.py](tests/test_memory_usage_integration.py)
- [tests/test_openai_streaming_backend.py](tests/test_openai_streaming_backend.py)

</details>



Headroom provides first-class integrations for AWS Bedrock via the Strands framework, universal provider support through LiteLLM, and a drop-in ASGI middleware for existing Python web applications. These integrations allow developers to apply context optimization, image compression, and Compress-Cache-Retrieve (CCR) capabilities with minimal code changes.

## AWS Bedrock & Strands Integration

The Strands integration provides specialized tools for AWS Bedrock agents, enabling them to handle massive tool outputs (such as large database queries or AWS resource listings) by compressing them before they reach the LLM's context window.

### HeadroomStrandsModel

`HeadroomStrandsModel` is a wrapper class that implements the `StrandsModel` interface. It intercepts outgoing requests to AWS Bedrock to apply the Headroom optimization pipeline.

*   **Implementation:** It wraps an underlying Strands model (e.g., `BedrockModel`) and applies `optimize_messages` to the message history and tool results before calling the provider [headroom/integrations/strands/model.py:17-23]().
*   **Key Behavior:** It allows developers to turn any existing Strands agent into a context-optimized agent by simply wrapping the model [headroom/integrations/strands/model.py:17-23]().

### HeadroomHookProvider for Tool Compression

For complex agentic workflows, the `HeadroomHookProvider` allows Headroom to act as a middleware specifically for tool outputs. This is particularly useful for "chatty" tools that return large JSON blobs.

*   **Implementation:** It provides a hook provider for Strands agents [headroom/integrations/strands/hooks.py:8-53]().
*   **Data Flow:** It compresses tool outputs in-place via an `AfterToolCallEvent`, ensuring verbose JSON, logs, or search outputs are shrunk before they pollute the agent's context [headroom/integrations/strands/hooks.py:30-33]().

### HeadroomBundle

The `HeadroomBundle` is a single helper class that wires together multiple Headroom components for a Strands agent.

*   **Components:** It includes the `HeadroomHookProvider` for in-place compression and automatically configures MCP clients for `headroom_retrieve`, `headroom_compress`, and `headroom_stats` [headroom/integrations/strands/bundle.py:7-20]().
*   **Lifecycle:** The bundle is stateless regarding subprocess management; the Strands `Agent` owns the MCP subprocess lifecycle when `load_tools` is called [headroom/integrations/strands/bundle.py:44-58]().

**Strands Integration Architecture**
```mermaid
graph TD
    subgraph "Strands Framework"
        A["Agent"] --> B["HeadroomStrandsModel"]
        A --> H["HeadroomHookProvider"]
    end

    subgraph "Headroom Core Entities"
        B --> C["optimize_messages()"]
        H --> D["SmartCrusher"]
        C --> E["CompressionStore"]
    end

    subgraph "External Services"
        F["Bedrock API"]
        G["headroom mcp serve"]
    end

    B -- "Optimized Payload" --> F
    A -- "Tool Dispatch" --> G
    D -- "Markers" --> E
```
Sources: [headroom/integrations/strands/model.py:1-96](), [headroom/integrations/strands/bundle.py:1-173](), [examples/strands_bedrock_demo.py:1-24]()

---

## LiteLLM Integration

Headroom leverages LiteLLM as a backend to support over 100 LLM providers and as a callback system for existing LiteLLM-based applications.

### LiteLLM Backend (`LiteLLMBackend`)

The `LiteLLMBackend` translates between the canonical Anthropic Messages API format used by Headroom and the 100+ providers supported by LiteLLM.

*   **Provider Support:** Supports AWS Bedrock, Azure OpenAI, Google Vertex, and OpenRouter [headroom/backends/litellm.py:1-11]().
*   **Bedrock Discovery:** It includes logic to dynamically fetch AWS Bedrock inference profiles using `boto3` or fall back to a static model map [headroom/backends/litellm.py:142-164](). The `_fetch_bedrock_inference_profiles` function handles this, caching results and providing a fallback if `boto3` is not installed or the API call fails [headroom/backends/litellm.py:169-183]().
*   **Tool Handling:** It performs complex conversion of Anthropic tool schemas and `tool_choice` parameters into OpenAI-compatible formats required by many LiteLLM providers [tests/test_backend_bugs.py:30-88](). The `_convert_anthropic_tool` and `_convert_tool_choice` functions are key to this conversion [tests/test_backend_bugs.py:33-55](), [tests/test_backend_bugs.py:73-82]().

### LiteLLM Callback (`HeadroomCallback`)

The `HeadroomCallback` allows developers to add Headroom compression to any application using the `litellm` library.

*   **Class:** `HeadroomCallback` [headroom/integrations/litellm_callback.py:27-49]()
*   **Integration:** It implements the `async_pre_call_hook` which LiteLLM executes before sending data to any provider [headroom/integrations/litellm_callback.py:84-92]().
*   **Modes:**
    *   **Local Mode:** Compresses in-process using `headroom.compress()` [headroom/integrations/litellm_callback.py:124-140]().
    *   **Cloud Mode:** Forwards the request to the Headroom Cloud API for managed CCR and TOIN learning [headroom/integrations/litellm_callback.py:142-175]().

**LiteLLM Callback Sequence**
```mermaid
sequenceDiagram
    participant App as "Python App"
    participant LLM as "litellm.acompletion"
    participant CB as "HeadroomCallback"
    participant HDR as "headroom.compress()"
    participant Prov as "LiteLLMBackend"

    App->>LLM: Request
    LLM->>CB: async_pre_call_hook()
    CB->>HDR: _local_compress()
    HDR-->>CB: Result
    CB-->>LLM: Modified Data
    LLM->>Prov: send_message()
    Prov-->>LLM: Response
    LLM-->>App: Final Result
```
Sources: [headroom/integrations/litellm_callback.py:1-188](), [headroom/backends/litellm.py:1-135]()

---

## ASGI Middleware

For existing Python web applications (FastAPI, Starlette, or LiteLLM Proxy), Headroom provides an ASGI middleware that transparently compresses LLM requests.

### CompressionMiddleware

The `CompressionMiddleware` intercepts HTTP POST requests to known LLM endpoints like `/v1/chat/completions`, `/v1/messages`, or LiteLLM's `/chat/completions` [headroom/integrations/asgi.py:42-47]().

*   **Logic:**
    1.  Buffers the incoming request body [headroom/integrations/asgi.py:110-128]().
    2.  Parses the JSON to extract `messages` and `model` [headroom/integrations/asgi.py:135-137]().
    3.  Applies compression (Local or Cloud) [headroom/integrations/asgi.py:140-143]().
    4.  Injects custom headers into the response: `x-headroom-tokens-saved`, `x-headroom-compressed`, `x-headroom-tokens-before`, and `x-headroom-tokens-after` [headroom/integrations/asgi.py:176-183]().

### Auth Mode Classification

The middleware and proxy use `classify_auth_mode` to determine the compression policy based on request headers.

*   **AuthMode.SUBSCRIPTION:** Identified by User-Agent prefixes like `claude-code/` or `cursor/` [headroom/proxy/auth_mode.py:60-69]().
*   **AuthMode.OAUTH:** Identified by `sk-ant-oat-` tokens or AWS SigV4 headers [headroom/proxy/auth_mode.py:156-171]().
*   **AuthMode.PAYG:** The default mode for standard API keys [headroom/proxy/auth_mode.py:158-159]().

**Middleware Component Interaction**
```mermaid
graph LR
    subgraph "ASGI Server"
        M["CompressionMiddleware"]
    end

    subgraph "Classification Logic"
        M --> C["classify_auth_mode()"]
        C --> AM["AuthMode Enum"]
    end

    subgraph "Compression Engine"
        M --> L["_local_compress()"]
        M --> CL["_cloud_compress()"]
    end

    AM -- "Policy Gate" --> L
```
Sources: [headroom/integrations/asgi.py:50-186](), [headroom/proxy/auth_mode.py:29-141]()

---

## Image Optimization in Integrations

Headroom integrations automatically leverage `ImageCompressor` when images are detected in the message stream [headroom/image/compressor.py:174-190]().

*   **Technique Selection:** The `TrainedRouter` uses a fine-tuned MiniLM classifier and SigLIP image analysis to choose between `TRANSCODE`, `CROP`, `PRESERVE`, or `FULL_LOW` [headroom/image/trained_router.py:58-65](), [headroom/image/trained_router.py:89-96]().
*   **Provider Optimization:** For OpenAI and Anthropic, Headroom performs tile-boundary optimization to minimize token costs while maintaining quality [tests/test_image_compression.py:39-73]().

**Image Compression Pipeline**
```mermaid
graph TD
    subgraph "Input Detection"
        A["messages"] --> B["ImageCompressor.has_images()"]
    end

    subgraph "ML Routing"
        B -- "True" --> C["TrainedRouter.classify()"]
        C --> D["MiniLM (Intent)"]
        C --> E["SigLIP (Properties)"]
    end

    subgraph "Execution"
        D & E --> F["RouteDecision"]
        F -- "CROP/TRANSCODE" --> G["Image Processing"]
        F -- "FULL_LOW" --> H["Tile Optimizer"]
    end

    subgraph "Output"
        G & H --> I["Compressed Message"]
    end
```
Sources: [headroom/image/compressor.py:116-164](), [headroom/image/trained_router.py:131-157](), [headroom/image/tile_optimizer.py:15-21]()

---

## Summary of Integration Components

| Component | Target Framework | Primary Class/Function | Key Benefit |
| :--- | :--- | :--- | :--- |
| **Strands Wrapper** | AWS Bedrock / Strands | `HeadroomStrandsModel` | Seamless context optimization |
| **Strands Bundle** | Strands Agents | `HeadroomBundle` | One-helper MCP + hook wiring |
| **LiteLLM Backend** | LiteLLM SDK | `LiteLLMBackend` | Support for 100+ model providers |
| **LiteLLM Callback** | LiteLLM SDK / Proxy | `HeadroomCallback` | Single-line SDK integration |
| **ASGI Middleware** | FastAPI / Starlette | `CompressionMiddleware` | Transparent proxy-level compression |

Sources: [headroom/integrations/strands/model.py:17-23](), [headroom/integrations/litellm_callback.py:27-50](), [headroom/integrations/asgi.py:50-63](), [headroom/backends/litellm.py:56-65]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/claude-code-bedrock-headroom.md](docs/claude-code-bedrock-headroom.md)
- [docs/content/docs/opencode.mdx](docs/content/docs/opencode.mdx)
- [headroom/ccr/mcp_server.py](headroom/ccr/mcp_server.py)
- [headroom/cli/mcp.py](headroom/cli/mcp.py)
- [headroom/cli/memory.py](headroom/cli/memory.py)
- [headroom/fsutil.py](headroom/fsutil.py)
- [headroom/install/providers.py](headroom/install/providers.py)
- [headroom/mcp_registry/__init__.py](headroom/mcp_registry/__init__.py)
- [headroom/mcp_registry/claude.py](headroom/mcp_registry/claude.py)
- [headroom/mcp_registry/codex.py](headroom/mcp_registry/codex.py)
- [headroom/mcp_registry/install.py](headroom/mcp_registry/install.py)
- [headroom/mcp_registry/ledger.py](headroom/mcp_registry/ledger.py)
- [headroom/mcp_registry/opencode.py](headroom/mcp_registry/opencode.py)
- [headroom/providers/opencode/config.py](headroom/providers/opencode/config.py)
- [headroom/providers/opencode/install.py](headroom/providers/opencode/install.py)
- [headroom/providers/opencode/runtime.py](headroom/providers/opencode/runtime.py)
- [headroom/providers/registry.py](headroom/providers/registry.py)
- [plugins/opencode/package-lock.json](plugins/opencode/package-lock.json)
- [plugins/opencode/src/entry.opencode.ts](plugins/opencode/src/entry.opencode.ts)
- [plugins/opencode/src/provider.ts](plugins/opencode/src/provider.ts)
- [plugins/opencode/tsup.config.ts](plugins/opencode/tsup.config.ts)
- [tests/test_bedrock_region.py](tests/test_bedrock_region.py)
- [tests/test_ccr_mcp_server.py](tests/test_ccr_mcp_server.py)
- [tests/test_cli/test_mcp.py](tests/test_cli/test_mcp.py)
- [tests/test_cli/test_serena_disable.py](tests/test_cli/test_serena_disable.py)
- [tests/test_cli/test_wrap_opencode.py](tests/test_cli/test_wrap_opencode.py)
- [tests/test_mcp_registry/test_claude_registrar.py](tests/test_mcp_registry/test_claude_registrar.py)
- [tests/test_mcp_registry/test_codex_registrar.py](tests/test_mcp_registry/test_codex_registrar.py)
- [tests/test_mcp_registry/test_install.py](tests/test_mcp_registry/test_install.py)
- [tests/test_mcp_registry/test_ledger.py](tests/test_mcp_registry/test_ledger.py)
- [tests/test_mcp_registry_opencode.py](tests/test_mcp_registry_opencode.py)
- [tests/test_provider_registry.py](tests/test_provider_registry.py)
- [tests/test_provider_registry_extended.py](tests/test_provider_registry_extended.py)
- [tests/test_providers_opencode_config.py](tests/test_providers_opencode_config.py)
- [tests/test_providers_opencode_install.py](tests/test_providers_opencode_install.py)
- [tests/test_vertex_claude_compression.py](tests/test_vertex_claude_compression.py)

</details>



The Headroom MCP Server implements the [Model Context Protocol](https://modelcontextprotocol.io) to expose context engineering tools directly to AI coding environments like Claude Code, Cursor, and Codex. It allows these tools to perform on-demand compression, retrieve original content via hashes, and view session-wide optimization statistics [headroom/ccr/mcp_server.py:1-9]().

## Overview

The MCP server acts as a bridge between the Headroom optimization engine and the LLM's tool-calling interface. It exposes specific tools that allow agents to interact with the Compress-Cache-Retrieve (CCR) system [headroom/cli/mcp.py:73-78]().

### Core Tools

The server exposes the following tools to the host application [headroom/ccr/mcp_server.py:71-74]():

| Tool Name | Purpose |
| :--- | :--- |
| `headroom_compress` | Compresses provided content on-demand without requiring the transparent proxy. |
| `headroom_retrieve` | Retrieves original uncompressed content by its hash, enabling the CCR flow. |
| `headroom_stats` | Provides a formatted summary of session compression statistics and cost savings. |
| `headroom_read` | Optional tool for file read caching via CCR (enabled via `HEADROOM_MCP_READ`). |

**Sources:** [headroom/ccr/mcp_server.py:1-21](), [headroom/ccr/mcp_server.py:71-86](), [headroom/cli/mcp.py:53-88]()

## Installation and Multi-Agent Registration

The `headroom mcp` CLI group manages the registration of the server across different coding agents using a registrar-based architecture [headroom/cli/mcp.py:90-107]().

### Automatic Installation
Running `headroom mcp install` triggers the `install_everywhere` orchestrator. It detects and configures agents via the `MCPRegistrar` interface [headroom/mcp_registry/base.py:22-22]():
1.  **Claude Code**: Managed by `ClaudeRegistrar`. It prefers the `claude mcp add` CLI command but falls back to direct JSON modification of `~/.claude/.claude.json` or `~/.claude/mcp.json` [headroom/mcp_registry/claude.py:3-9]().
2.  **OpenAI Codex**: Managed by `CodexRegistrar`. It performs marker-delimited TOML injection into `~/.codex/config.toml` (or `$CODEX_HOME/config.toml`) [headroom/mcp_registry/codex.py:1-12]().
3.  **OpenCode**: Integration via `headroom wrap opencode` which injects a `headroom` provider and MCP tools into `opencode.json` [headroom/providers/opencode/config.py:187-195]().

### Operational Flow: MCP + Proxy
For the most effective setup, the MCP server is coupled with the Headroom proxy:
1.  **Routing**: Set `ANTHROPIC_BASE_URL=http://127.0.0.1:8787` to route all traffic through the proxy [headroom/cli/mcp.py:62-63]().
2.  **Compression**: The proxy automatically compresses large tool outputs (e.g., file listings, search results) and injects hash markers [headroom/cli/mcp.py:74-75]().
3.  **Retrieval**: When the LLM needs full details, it calls `headroom_retrieve` [headroom/cli/mcp.py:76-77]().
4.  **Fetch**: The MCP server fetches the original content from the proxy's store [headroom/cli/mcp.py:78-78]().

**Sources:** [headroom/cli/mcp.py:90-157](), [headroom/mcp_registry/claude.py:77-92](), [headroom/providers/opencode/config.py:187-201]()

## Implementation Detail

### Session Statistics
The `headroom_stats` tool aggregates data from two sources: the local MCP process and the shared session ledger [headroom/ccr/mcp_server.py:194-196]().

**MCP Statistics Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'How much have I saved?'"]
    end

    subgraph "Code Entity Space"
        StatsTool["headroom_stats (mcp_server.py)"]
        Summary["_format_session_summary (mcp_server.py)"]
        Ledger["SavingsLedger (savings_ledger.py)"]
        SharedFile["session_stats.jsonl (paths.py)"]
        
        UserQuery --> StatsTool
        StatsTool --> Summary
        Summary --> Ledger
        StatsTool -- "reads" --> SharedFile
        SharedFile -- "aggregated by" --> _read_shared_events["_read_shared_events()"]
    end
```
*   **Shared Events**: Multiple sub-agents can append events to `session_stats.jsonl` using `_append_shared_event` [headroom/ccr/mcp_server.py:191-196]().
*   **Proxy Integration**: If a proxy is reachable at `DEFAULT_PROXY_URL`, the stats tool fetches live metrics from the proxy's `/stats` endpoint [headroom/ccr/mcp_server.py:88-89]().

### Data Retrieval Sequence
The retrieval process bridges the agent's tool-calling interface to the proxy's storage.

**CCR Retrieval Sequence**
```mermaid
sequenceDiagram
    participant Agent as "Coding Agent (Claude/Codex)"
    participant MCPSrv as "HeadroomMCPServer (ccr/mcp_server.py)"
    participant Store as "CompressionStore (cache/compression_store.py)"
    participant Proxy as "Headroom Proxy (:8787)"

    Note over Agent, Proxy: CCR Flow Initiation
    Agent->>MCPSrv: headroom_retrieve(hash="abc...")
    MCPSrv->>Store: get_compression_store().get("abc...")
    alt Local Hit
        Store-->>MCPSrv: Original Content
    else Local Miss
        MCPSrv->>Proxy: GET /v1/retrieve?hash=abc...
        Proxy-->>MCPSrv: Original Content
    end
    MCPSrv-->>Agent: Uncompressed Text Content
```

**Sources:** [headroom/ccr/mcp_server.py:18-20](), [headroom/ccr/mcp_server.py:191-200](), [headroom/cli/mcp.py:73-87](), [tests/test_ccr_mcp_server.py:57-69]()

## Registrar Architecture

To support diverse configuration formats, Headroom uses registrars that implement the `MCPRegistrar` base class [headroom/mcp_registry/base.py:22-22]().

| Agent | Registrar Class | Config File | Strategy |
| :--- | :--- | :--- | :--- |
| Claude Code | `ClaudeRegistrar` | `.claude.json` | Prefers CLI `claude mcp add` [headroom/mcp_registry/claude.py:90-92](). |
| OpenAI Codex | `CodexRegistrar` | `config.toml` | Marker-delimited TOML injection [headroom/mcp_registry/codex.py:152-166](). |
| OpenCode | `OpencodeRegistrar` | `opencode.json` | JSON key injection with `headroom-opencode` plugin [headroom/providers/opencode/config.py:187-195](). |

### Idempotent Injection
Registrars for file-based agents (Codex, OpenCode) use marker comments (e.g., `// --- Headroom MCP server ---`) to ensure that re-running the installation command updates existing blocks rather than duplicating them [headroom/providers/opencode/config.py:20-21](), [headroom/mcp_registry/codex.py:29-30]().

**Sources:** [headroom/mcp_registry/claude.py:27-32](), [headroom/mcp_registry/codex.py:11-12](), [headroom/providers/opencode/config.py:17-32](), [headroom/mcp_registry/base.py:22-22]()

---

# Page: OpenCode & Hermes Integrations

# OpenCode & Hermes Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/opencode.mdx](docs/content/docs/opencode.mdx)
- [headroom/ccr/__init__.py](headroom/ccr/__init__.py)
- [headroom/ccr/batch_store.py](headroom/ccr/batch_store.py)
- [headroom/ccr/context_tracker.py](headroom/ccr/context_tracker.py)
- [headroom/ccr/tool_injection.py](headroom/ccr/tool_injection.py)
- [headroom/cli/mcp.py](headroom/cli/mcp.py)
- [headroom/providers/opencode/config.py](headroom/providers/opencode/config.py)
- [headroom/providers/opencode/runtime.py](headroom/providers/opencode/runtime.py)
- [headroom/providers/proxy_routes.py](headroom/providers/proxy_routes.py)
- [plugins/opencode/package-lock.json](plugins/opencode/package-lock.json)
- [plugins/opencode/src/entry.opencode.ts](plugins/opencode/src/entry.opencode.ts)
- [plugins/opencode/src/provider.ts](plugins/opencode/src/provider.ts)
- [plugins/opencode/tsup.config.ts](plugins/opencode/tsup.config.ts)
- [tests/e2e_ws_codex_usage_headers.py](tests/e2e_ws_codex_usage_headers.py)
- [tests/parity/fixtures/codex_openai_contracts/codex-openai-interaction.schema.json](tests/parity/fixtures/codex_openai_contracts/codex-openai-interaction.schema.json)
- [tests/test_ccr_context_tracker.py](tests/test_ccr_context_tracker.py)
- [tests/test_ccr_response_handler.py](tests/test_ccr_response_handler.py)
- [tests/test_ccr_tool_always_on.py](tests/test_ccr_tool_always_on.py)
- [tests/test_ccr_tool_injection.py](tests/test_ccr_tool_injection.py)
- [tests/test_cli/test_mcp.py](tests/test_cli/test_mcp.py)
- [tests/test_cli/test_wrap_opencode.py](tests/test_cli/test_wrap_opencode.py)
- [tests/test_codex_openai_contract_parity.py](tests/test_codex_openai_contract_parity.py)
- [tests/test_mcp_registry_opencode.py](tests/test_mcp_registry_opencode.py)
- [tests/test_openai_codex_ws_timings.py](tests/test_openai_codex_ws_timings.py)
- [tests/test_provider_proxy_routes.py](tests/test_provider_proxy_routes.py)
- [tests/test_providers_opencode_config.py](tests/test_providers_opencode_config.py)
- [tests/test_providers_opencode_install.py](tests/test_providers_opencode_install.py)
- [tests/test_proxy_codex_route_aliases.py](tests/test_proxy_codex_route_aliases.py)
- [tests/test_proxy_google_cloudcode_route_aliases.py](tests/test_proxy_google_cloudcode_route_aliases.py)
- [tests/test_proxy_streaming_ratelimit_headers.py](tests/test_proxy_streaming_ratelimit_headers.py)
- [tests/test_security_validations.py](tests/test_security_validations.py)
- [tests/test_ws_http_fallback.py](tests/test_ws_http_fallback.py)

</details>



Headroom provides specialized integrations for the **OpenCode** agent framework and the **Hermes** agent ecosystem. These integrations enable native transport interception, automated provider configuration, and advanced Compress-Cache-Retrieve (CCR) marker resolution.

## 1. OpenCode Integration

Headroom integrates with OpenCode through two primary mechanisms: a native transport plugin (`headroom-opencode`) and a CLI-driven wrapping system. This allows OpenCode to benefit from token compression and CCR tools with minimal configuration.

### 1.1 Architecture & Data Flow

The integration routes OpenCode's LLM traffic through the Headroom proxy. It utilizes the `OPENCODE_CONFIG_CONTENT` environment variable to inject configuration dynamically at runtime without permanently altering the user's base configuration unless requested via `headroom install`.

**OpenCode Integration Flow:**

```mermaid
graph TD
    subgraph "OpenCode Process"
        OC["OpenCode Core"]
        HP["headroom-opencode Plugin"]
        OC_CFG["Runtime Config (OPENCODE_CONFIG_CONTENT)"]
    end

    subgraph "Headroom System"
        PROXY["Headroom Proxy (Port 8787)"]
        MCP["Headroom MCP Server"]
    end

    subgraph "Upstream Providers"
        ANTH["Anthropic API"]
        OAI["OpenAI API"]
    end

    OC -->|1. Load Config| OC_CFG
    OC -->|2. Intercept Fetch| HP
    HP -->|3. Route Request| PROXY
    PROXY -->|4. Compress/Optimize| ANTH
    PROXY -->|4. Compress/Optimize| OAI
    OC -->|5. Resolve Marker| MCP
    MCP -->|6. Fetch Original| PROXY
```

**Sources:**
- [headroom/providers/opencode/runtime.py:43-98]()
- [docs/content/docs/opencode.mdx:137-144]()

### 1.2 The `headroom-opencode` Plugin

The native plugin (exported as `HeadroomPlugin`) performs in-process transport interception. It patches standard networking calls to reroute traffic to the Headroom proxy while tagging the original upstream via the `x-headroom-base-url` header.

- **Transport Interception**: Reroutes `anthropic` and `openai` providers by overriding their `baseURL` in the OpenCode config [headroom/providers/opencode/runtime.py:72-79]().
- **Provider Injection**: Defines a custom `headroom` provider using `@ai-sdk/openai-compatible` [headroom/providers/opencode/config.py:63-70]().
- **Model Mapping**: Exposes a set of optimized model aliases (e.g., `headroom/claude-sonnet-4-6`) with pre-defined context and output limits [headroom/providers/opencode/config.py:39-60]().

### 1.3 Configuration Helpers

Headroom provides Python utilities to manage OpenCode's JSON configuration, ensuring idempotent injection of provider and MCP blocks.

| Function | Role |
| :--- | :--- |
| `inject_opencode_provider_config` | Injects the `headroom` provider into `opencode.json` [headroom/providers/opencode/config.py:187-195](). |
| `build_opencode_config_content` | Generates the JSON payload for the `OPENCODE_CONFIG_CONTENT` env var [headroom/providers/opencode/runtime.py:43-48](). |
| `strip_opencode_headroom_blocks` | Removes Headroom-managed blocks to restore original config [headroom/providers/opencode/config.py:108-118](). |
| `snapshot_opencode_config_if_unwrapped` | Creates a `.headroom-backup` of the config before the first modification [headroom/providers/opencode/config.py:88-106](). |

**Sources:**
- [headroom/providers/opencode/config.py:17-31]()
- [headroom/providers/opencode/runtime.py:101-133]()

---

## 2. Hermes Integration & CCR Resolution

For agents built on Nous Research's **Hermes** framework, Headroom provides a specialized `headroom_retrieve` plugin. This is critical for resolving CCR (Compress-Cache-Retrieve) markers in multi-turn conversations.

### 2.1 Context Tracking & Proactive Expansion

The `ContextTracker` maintains a history of compressed content hashes across turns. This prevents "context amnesia" by allowing the agent to detect when a new user query refers to information that was previously compressed into a hash marker.

**Key Components:**
- **`CompressedContext`**: Stores the hash key, turn number, and a `sample_content` preview for relevance matching [headroom/ccr/context_tracker.py:35-59]().
- **`ExpansionRecommendation`**: Generated when `analyze_query` detects a high relevance score between a new query and a cached compression [headroom/ccr/context_tracker.py:62-68]().
- **Workspace Isolation**: The `workspace_key` ensures that proactive expansion does not leak context between different projects/directories [headroom/ccr/context_tracker.py:149-153]().

### 2.2 The MCP Server Bridge

The Hermes agent interacts with Headroom primarily through the Model Context Protocol (MCP).

```mermaid
sequenceDiagram
    participant Agent as Hermes Agent
    participant MCP as Headroom MCP Server
    participant Proxy as Headroom Proxy
    participant Store as CompressionStore

    Agent->>Proxy: Tool Output (Large JSON)
    Proxy->>Store: Save Original
    Proxy-->>Agent: Return CCR Marker (e.g., [headroom_retrieve:abc123])
    Note over Agent: Several turns later...
    Agent->>Agent: Analyzes Query
    Agent->>MCP: call tool: headroom_retrieve(hash="abc123")
    MCP->>Proxy: GET /v1/retrieve/abc123
    Proxy->>Store: Fetch Content
    Store-->>Agent: Return Full Original Content
```

**Sources:**
- [headroom/cli/mcp.py:71-85]()
- [headroom/ccr/context_tracker.py:93-121]()

### 2.3 Key Functions for Hermes/MCP

| Code Entity | File | Description |
| :--- | :--- | :--- |
| `ContextTracker.track_compression` | [headroom/ccr/context_tracker.py:129-140]() | Records a compression event and associates it with a workspace and turn. |
| `ContextTracker.analyze_query` | [headroom/ccr/context_tracker.py:190-196]() | Scans new queries for relevance to existing CCR hashes. |
| `mcp_install` | [headroom/cli/mcp.py:90-107]() | Registers the Headroom MCP tools (`headroom_retrieve`, `headroom_compress`) into the agent's configuration. |
| `get_headroom_command` | [headroom/cli/mcp.py:22-27]() | Returns the CLI invocation used by the agent to spawn the MCP server. |

**Sources:**
- [headroom/ccr/context_tracker.py:157-188]()
- [headroom/cli/mcp.py:50-87]()

---

# Page: TOIN: Tool Intelligence Network

# TOIN: Tool Intelligence Network

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/headroom-core/src/transforms/recommendations.rs](crates/headroom-core/src/transforms/recommendations.rs)
- [crates/headroom-core/tests/recommendations_loader.rs](crates/headroom-core/tests/recommendations_loader.rs)
- [headroom/cli/toin_publish.py](headroom/cli/toin_publish.py)
- [headroom/telemetry/__init__.py](headroom/telemetry/__init__.py)
- [headroom/telemetry/models.py](headroom/telemetry/models.py)
- [headroom/telemetry/toin.py](headroom/telemetry/toin.py)
- [tests/test_adapter_hooks.py](tests/test_adapter_hooks.py)
- [tests/test_cache/test_client_integration.py](tests/test_cache/test_client_integration.py)
- [tests/test_ccr.py](tests/test_ccr.py)
- [tests/test_critical_fixes.py](tests/test_critical_fixes.py)
- [tests/test_critical_gaps.py](tests/test_critical_gaps.py)
- [tests/test_proxy_ccr.py](tests/test_proxy_ccr.py)
- [tests/test_toin.py](tests/test_toin.py)
- [tests/test_toin_feedback.py](tests/test_toin_feedback.py)
- [tests/test_toin_fixes.py](tests/test_toin_fixes.py)
- [tests/test_toin_full_integration.py](tests/test_toin_full_integration.py)
- [tests/test_toin_integration.py](tests/test_toin_integration.py)
- [tests/test_toin_observation_only.py](tests/test_toin_observation_only.py)
- [tests/test_toin_publish.py](tests/test_toin_publish.py)

</details>



**Purpose:** This document describes the Tool Intelligence Network (TOIN), a privacy-preserving learning system that continuously improves compression decisions based on usage patterns. TOIN aggregates anonymized compression and retrieval events to build cross-user intelligence about optimal compression strategies for different tool output types.

**Scope:** This page covers TOIN's architecture, data models, learning algorithms, and integration with other Headroom components. For details on how TOIN integrates with specific compression strategies, see [SmartCrusher: JSON & Tool Output Compression](#3.2.1). For information on the CCR system that provides retrieval feedback to TOIN, see [CCR: Compress-Cache-Retrieve System](#3.3).

## Overview

TOIN operates on a core principle: **compression quality improves through observing retrieval behavior**. Since the "Phase B" realignment, TOIN follows an **observation-only contract**: it records events during the request path but never mutates compression decisions in real-time [headroom/telemetry/toin.py:3-10](). This ensures deterministic outputs and prompt cache stability. Recommendations are instead promoted offline into a `recommendations.toml` file used by the high-performance proxy [headroom/telemetry/toin.py:56-59]().

**Key Properties:**
- **Privacy-first:** All identifiable data (tool names, field names, values) are SHA256-hashed before storage [headroom/telemetry/toin.py:30-34]().
- **Deterministic:** The request path is decoupled from TOIN's mutable state to prevent "flaky" prompt caching [headroom/telemetry/toin.py:12-15]().
- **Continuous learning:** Every compression and retrieval event updates the pattern database [headroom/telemetry/toin.py:19-21]().
- **Federated capability:** Patterns can be exported and merged across instances for network effects [headroom/telemetry/toin.py:40-41]().

Sources: [headroom/telemetry/toin.py:1-59]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Data Collection Layer (Request Time)"
        SmartCrusher["SmartCrusher<br/>(headroom.transforms.smart_crusher.SmartCrusher)"]
        ContentRouter["ContentRouter<br/>(headroom.transforms.content_router.ContentRouter)"]
        KompressCompressor["KompressCompressor<br/>(headroom.transforms.kompress_compressor.KompressCompressor)"]
        CompStore["CompressionStore<br/>(headroom.cache.compression_store.CompressionStore)"]
    end
    
    subgraph "TOIN Core (Observation & Storage)"
        TOIN_Instance["ToolIntelligenceNetwork<br/>(headroom.telemetry.toin.ToolIntelligenceNetwork)"]
        RecordComp["record_compression()<br/>Track compression events"]
        RecordRetr["record_retrieval()<br/>Track retrieval events"]
        
        PatternDB[("Pattern Database<br/>toin.json")]
    end
    
    subgraph "Offline Aggregation (Publishing)"
        ToinPublish["toin_publish CLI<br/>(headroom.cli.toin_publish)"]
        RecToml["recommendations.toml<br/>(Static Hints)"]
    end
    
    subgraph "Proxy Execution"
        RustProxy["Rust Proxy<br/>(crates/headroom-core/src/transforms/recommendations.rs)"]
    end
    
    SmartCrusher -- "Records JSON compression" --> RecordComp
    ContentRouter -- "Records non-JSON compression" --> RecordComp
    KompressCompressor -- "Records text compression" --> RecordComp
    CompStore -- "Records retrieval events" --> RecordRetr
    
    RecordComp --> TOIN_Instance
    RecordRetr --> TOIN_Instance
    TOIN_Instance --> PatternDB
    
    PatternDB --> ToinPublish
    ToinPublish --> RecToml
    RecToml -->|"Load at Startup"| RustProxy
```

**TOIN Architecture: Data flows from observations to offline aggregation and back to the proxy**

The architecture consists of three main stages:

1.  **Observation Layer:** `SmartCrusher`, `ContentRouter`, `KompressCompressor`, and `CompressionStore` record events without waiting for feedback [headroom/telemetry/toin.py:46-54](). 
2.  **Persistence:** `ToolPattern` data is stored in `toin.json`, keyed by `(auth_mode, model_family, structure_hash)` [headroom/telemetry/toin.py:24-28]().
3.  **Publishing:** The `toin_publish` CLI promotes patterns with sufficient observations (default 50) into production-ready hints [headroom/telemetry/toin.py:93-98]().

Sources: [headroom/telemetry/toin.py:1-108](), [headroom/cli/toin_publish.py:1-40](), [crates/headroom-core/src/transforms/recommendations.rs:1-43]()

## Core Data Models

For a detailed explanation of TOIN's data models, see [TOIN Data Models & Privacy](#6.1).

### ToolSignature: Structure-Based Identification

`ToolSignature` represents the structural fingerprint of a tool's output. Two tools with identical field structures produce the same signature, enabling pattern sharing across semantically similar tools.

**Structure Hash Computation:**
```mermaid
graph LR
    Items["Sample Items<br/>(ToolSignature.from_items)"]
    Extract["Extract field info<br/>(name, type) pairs"]
    Sort["Sort by field name"]
    Hash["SHA256 hash<br/>→ [:24] (96 bits)"]
    
    Items --> Extract
    Extract --> Sort
    Sort --> Hash
    
    Hash --> SigHash["structure_hash<br/>(ToolSignature.structure_hash)"]
    
    Extract --> Patterns["Pattern Detection<br/>has_id_like_field<br/>has_error_like_field"]
```

**ToolSignature Generation: Field types and names determine structural identity**

| Field | Type | Purpose |
|-------|------|---------|
| `structure_hash` | `str` | SHA256[:24] of sorted field names + types [headroom/telemetry/models.py:93-93]() |
| `field_count` | `int` | Total number of fields [headroom/telemetry/models.py:96-96]() |
| `has_nested_objects` | `bool` | Contains nested dict structures [headroom/telemetry/models.py:97-97]() |
| `has_id_like_field` | `bool` | Pattern detection: fields matching id/uuid patterns [headroom/telemetry/models.py:109-109]() |
| `has_error_like_field` | `bool` | Pattern detection: error/exception patterns [headroom/telemetry/models.py:113-113]() |

Sources: [headroom/telemetry/models.py:84-135]()

### ToolPattern: Aggregated Intelligence

`ToolPattern` accumulates learned knowledge about a specific tool structure. It tracks compression statistics, retrieval rates, and strategy success.

| Category | Fields | Purpose |
|----------|--------|---------|
| **Compression Stats** | `total_compressions`, `avg_compression_ratio` | Track overall effectiveness [headroom/telemetry/toin.py:195-199]() |
| **Retrieval Stats** | `total_retrievals`, `retrieval_rate` | Measure compression aggressiveness [headroom/telemetry/toin.py:202-212]() |
| **Strategy Success** | `strategy_success_rates` | Track which strategies work best [headroom/telemetry/toin.py:231-231]() |
| **User Tracking** | `user_count`, `_all_seen_instances` | Assess reliability and prevent double-counting [headroom/telemetry/toin.py:248-251]() |

Sources: [headroom/telemetry/toin.py:181-255]()

## Privacy Architecture

TOIN's privacy design ensures that no actual data values or identifiable information leaves the user's machine. For more details, see [TOIN Data Models & Privacy](#6.1).

**Hashing Scheme:**
-   **Tool structure:** SHA256[:24] (96 bits) for `structure_hash` [headroom/telemetry/models.py:92-93]().
-   **Field names:** SHA256[:8] (32 bits) hashes for `FieldDistribution` [headroom/telemetry/models.py:33-33]().
-   **User IDs:** Instance IDs are hashed and stored in a capped set `_all_seen_instances` (max 10,000) to prevent OOM [tests/test_critical_gaps.py:73-74]().

Sources: [headroom/telemetry/toin.py:30-34](), [headroom/telemetry/models.py:1-40](), [tests/test_critical_gaps.py:55-95]()

## Learning Loop

TOIN continuously learns from compression and retrieval events. For a deep dive into the learning algorithms, see [Learning Loop & Field Inference](#6.2).

### Compression Event Recording

When a compressor optimizes data, it records the outcome via `record_compression` [headroom/telemetry/toin.py:46-54]().

1.  **Pattern Lookup:** Get or create `ToolPattern` by the aggregation key `(auth_mode, model_family, structure_hash)` [headroom/telemetry/toin.py:24-28]().
2.  **Stats Update:** Rolling averages for compression ratio and token reduction are calculated [headroom/telemetry/toin.py:195-200]().
3.  **User Tracking:** Track unique instance hashes to calculate `user_count`, which provides a "network effect" boost to confidence [tests/test_critical_fixes.py:29-59]().

Sources: [headroom/telemetry/toin.py:113-128](), [tests/test_critical_fixes.py:29-59]()

### Retrieval Event Recording

When an LLM retrieves compressed data from `CompressionStore`, TOIN tracks what was needed.

1.  **Retrieval Type:** Track if it was a `full` (failed compression) or `search` (partial retrieval) event [tests/test_toin_feedback.py:196-197]().
2.  **Field Frequency:** Track which fields were queried to infer semantic importance [tests/test_toin_feedback.py:176-208]().
3.  **Offline Penalty:** High retrieval rates for a specific tool pattern result in more conservative recommendations during the next `publish` cycle [headroom/cli/toin_publish.py:37-39]().

Sources: [tests/test_toin_feedback.py:53-83](), [headroom/cli/toin_publish.py:37-39]()

## Federated Learning & Pattern Export

TOIN supports exporting anonymized patterns for cross-instance learning. For more details, see [Federated Learning & Pattern Export](#6.3).

-   **Pattern Export:** Patterns are serialized to JSON for sharing [headroom/telemetry/toin.py:131-133]().
-   **Merging Algorithm:** `import_patterns` merges external patterns using weighted averaging based on sample sizes.
-   **Double-Counting Protection:** Uses `_all_seen_instances` to ensure users aren't counted twice during merging, even if the storage cap for specific IDs is hit [tests/test_critical_gaps.py:137-162]().

Sources: [headroom/telemetry/toin.py:40-41](), [tests/test_critical_gaps.py:125-162]()

## Child Pages
- [TOIN Data Models & Privacy](#6.1) — Explain ToolSignature (structural fingerprinting), FieldSemantics (field-level learning), CompressionHint (recommendations), and the privacy architecture using SHA256 hashing for all identifiable data
- [Learning Loop & Field Inference](#6.2) — Detail how TOIN learns from compression events and retrieval feedback, the field type inference algorithm (identifier, error_indicator, status, score, temporal, content), and how retrieval rates penalize strategies
- [Federated Learning & Pattern Export](#6.3) — Explain the pattern export/import mechanism for cross-instance learning, the merging algorithm with weighted averaging, user counting across instances, and building a central learning service

---

# Page: TOIN Data Models & Privacy

# TOIN Data Models & Privacy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/telemetry/__init__.py](headroom/telemetry/__init__.py)
- [headroom/telemetry/models.py](headroom/telemetry/models.py)
- [headroom/telemetry/toin.py](headroom/telemetry/toin.py)
- [tests/test_cache/test_client_integration.py](tests/test_cache/test_client_integration.py)
- [tests/test_ccr.py](tests/test_ccr.py)
- [tests/test_critical_fixes.py](tests/test_critical_fixes.py)
- [tests/test_critical_gaps.py](tests/test_critical_gaps.py)
- [tests/test_proxy_ccr.py](tests/test_proxy_ccr.py)
- [tests/test_toin.py](tests/test_toin.py)
- [tests/test_toin_feedback.py](tests/test_toin_feedback.py)
- [tests/test_toin_fixes.py](tests/test_toin_fixes.py)
- [tests/test_toin_full_integration.py](tests/test_toin_full_integration.py)
- [tests/test_toin_integration.py](tests/test_toin_integration.py)
- [tests/test_toin_observation_only.py](tests/test_toin_observation_only.py)

</details>



**Purpose**: This document details the data models that power TOIN (Tool Intelligence Network) and explains the privacy-preserving architecture that enables cross-user learning without sharing actual data. It covers structural fingerprinting via `ToolSignature`, behavioral field learning via `FieldSemantics`, and the SHA256-based hashing system that anonymizes all identifiable information.

For information about how TOIN learns from compression and retrieval events, see [6.2 Learning Loop & Field Inference](). For cross-instance pattern sharing, see [6.3 Federated Learning & Pattern Export]().

---

## Overview of TOIN Data Models

TOIN uses a layered data model where each layer captures patterns without storing actual data values, field names, or tool names. The system maintains statistical signatures and behavioral patterns that can be safely aggregated across users. 

**Observation-Only Contract**: Since the Phase B realignment (PR-B5), TOIN follows an observation-only contract. It records what happened (`record_compression`, `record_retrieval`) so an offline aggregator (`headroom.cli.toin_publish`) can emit a `recommendations.toml` file for the proxy. It never mutates request-time compression decisions to ensure deterministic outputs and prompt cache stability [headroom/telemetry/toin.py:1-21]().

**Core Data Models: Relationships**

```mermaid
graph TB
    subgraph "Structural Fingerprinting"
        ToolSig["ToolSignature"]
        FieldDist["FieldDistribution"]
        ToolSig -->|"contains list of"| FieldDist
    end
    
    subgraph "Behavioral Learning"
        FieldSem["FieldSemantics"]
        InferredType["inferred_type:<br/>FieldSemanticType"]
        ValueHashes["important_value_hashes:<br/>list[str]"]
        QueryOps["query_operator_frequency:<br/>dict[str, int]"]
        FieldSem -->|"has"| InferredType
        FieldSem -->|"tracks"| ValueHashes
        FieldSem -->|"learns from"| QueryOps
    end
    
    subgraph "Event Recording"
        CompEvent["CompressionEvent"]
        RetrievalStats["RetrievalStats"]
        CompEvent -->|"references"| ToolSig
        CompEvent -->|"contains"| FieldDist
        RetrievalStats -->|"references"| ToolSig
    end
    
    subgraph "Aggregated Intelligence"
        ToolPattern["ToolPattern"]
        CompHint["CompressionHint"]
        AnonymizedStats["AnonymizedToolStats"]
        ToolPattern -->|"contains"| FieldSem
        ToolPattern -->|"generates"| CompHint
        CompHint -->|"includes"| FieldSem
        AnonymizedStats -->|"references"| ToolSig
        AnonymizedStats -->|"contains"| RetrievalStats
    end
    
    ToolSig -.->|"structure_hash used by"| ToolPattern
    ToolSig -.->|"structure_hash used by"| AnonymizedStats
```

Sources: [headroom/telemetry/models.py:1-135](), [headroom/telemetry/toin.py:180-244]()

---

## ToolSignature: Structural Fingerprinting

`ToolSignature` creates an anonymized fingerprint of a tool's output structure without revealing the tool name or field names. Two tools with identical field structures produce the same signature, enabling pattern aggregation across different tool types.

**ToolSignature Components**

| Field | Type | Purpose | Privacy Level |
|-------|------|---------|---------------|
| `structure_hash` | `str` | SHA256[:24] of sorted field names + types | 96-bit anonymized |
| `field_count` | `int` | Number of fields in structure | Statistical |
| `has_nested_objects` | `bool` | Contains nested objects | Structural |
| `has_arrays` | `bool` | Contains array fields | Structural |
| `max_depth` | `int` | Maximum nesting level | Structural |
| `*_field_count` | `int` | Counts by type (string, numeric, etc.) | Statistical |
| `has_*_like_field` | `bool` | Heuristic pattern indicators | Behavioral |

Sources: [headroom/telemetry/models.py:84-135]()

**ToolSignature Generation Process**

```mermaid
graph TB
    Items["items: list[dict[str, Any]]"]
    
    Items --> Sample["Sample up to 5 items<br/>from_items()"]
    
    Sample --> Analyze["Analyze Field Structure"]
    
    Analyze --> CollectTypes["Collect field types:<br/>string, numeric, boolean,<br/>array, object, null"]
    Analyze --> CalcDepth["Calculate max_depth<br/>_calculate_depth()"]
    Analyze --> DetectPatterns["Detect patterns:<br/>_matches_pattern()"]
    
    CollectTypes --> BuildInfo["field_info:<br/>list[(name, type)]"]
    
    BuildInfo --> Sort["Sort fields<br/>alphabetically"]
    
    Sort --> Hash["SHA256 hash<br/>json.dumps(sorted_fields)"]
    
    Hash --> Truncate["Truncate to 24 chars<br/>(96 bits)"]
    
    Truncate --> StructHash["structure_hash"]
    
    CalcDepth --> MaxDepth["max_depth"]
    DetectPatterns --> Indicators["has_id_like_field<br/>has_error_like_field<br/>etc."]
    
    StructHash --> Signature["ToolSignature"]
    MaxDepth --> Signature
    Indicators --> Signature
    BuildInfo --> Signature
```

Sources: [headroom/telemetry/models.py:213-373]()

**Structural Details**:
*   **Max Depth**: The system recursively calculates the depth of nested structures, sampling the first few items in arrays to avoid O(n) traversal [headroom/telemetry/models.py:138-164]().
*   **Collision Resistance**: Uses SHA256[:24] (96 bits) for better collision resistance than simple 8-character hashes [headroom/telemetry/models.py:92-93]().
*   **Pattern Detection**: Field name patterns are detected using word-boundary matching to prevent false positives (e.g., "hidden" will not match "id") [headroom/telemetry/models.py:166-211]().

---

## FieldSemantics: Behavioral Learning

`FieldSemantics` learns what fields mean from how users retrieve them, without any hardcoded field name patterns.

**FieldSemantics Data Model**

```mermaid
graph LR
    subgraph "Identity"
        FieldHash["field_hash:<br/>SHA256[:8] of field name"]
    end
    
    subgraph "Inferred Semantics"
        InferredType["inferred_type:<br/>FieldSemanticType"]
        Confidence["confidence: float<br/>(0.0 to 1.0)"]
    end
    
    subgraph "Value Patterns (Hashed)"
        ImportantVals["important_value_hashes:<br/>list[str]<br/>(SHA256[:8])"]
        DefaultVal["default_value_hash:<br/>str | None"]
        ValFreq["value_retrieval_frequency:<br/>dict[str, int]"]
    end
    
    subgraph "Value Statistics"
        UniqueVals["total_unique_values_seen: int"]
        TotalVals["total_values_seen: int"]
        CommonFreq["most_common_value_frequency:<br/>float"]
    end
    
    subgraph "Query Patterns"
        QueryOps["query_operator_frequency:<br/>dict[str, int]<br/>(=, !=, >, <, contains)"]
    end
    
    subgraph "Learning Metadata"
        RetrievalCount["retrieval_count: int"]
        CompressionCount["compression_count: int"]
        LastUpdated["last_updated: float"]
    end
    
    FieldHash --> InferredType
    InferredType --> Confidence
    ImportantVals --> InferredType
    QueryOps --> InferredType
    UniqueVals --> InferredType
    ValFreq --> ImportantVals
```

Sources: [headroom/telemetry/models.py:382-667]()

**FieldSemanticType Categories**: Categories include `identifier`, `error_indicator`, `score`, `status`, `temporal`, and `content`. These are inferred purely from data, such as uniqueness ratios and query operator frequencies [headroom/telemetry/models.py:15-23, 556-635]().

---

## ToolPattern: Aggregated Intelligence

`ToolPattern` is the core TOIN data structure representing everything learned about a tool with a specific structure across all users.

**Aggregation Key**: Patterns are keyed by a tuple of `(auth_mode, model_family, structure_hash)`. This ensures that each tenant slice (PAYG vs OAuth) and model family (Claude vs GPT) learns independently [headroom/telemetry/toin.py:24-28, 110-128]().

**Key Logic**:
*   **User Counting**: Tracks unique users using `_all_seen_instances` (capped at 10,000 for OOM prevention) and `_seen_instance_hashes` (capped at 100 for storage) [tests/test_critical_gaps.py:55-95]().
*   **Confidence Math**: Confidence is calculated using a sample size component and a user boost. A critical fix ensures that 10 users hit the 0.3 boost cap [tests/test_critical_fixes.py:15-88]().
*   **Retrieval Rates**: Tracks `full_retrievals` vs `search_retrievals` to determine if a strategy is too aggressive [headroom/telemetry/toin.py:119-146]().

---

## Privacy Architecture: SHA256 Hashing

Headroom uses a strict privacy architecture where no actual data values, tool names, or user identifiers are stored.

**Privacy Implementation**:
*   **Tool Names**: Represented by structure hashes [headroom/telemetry/toin.py:32]().
*   **Field Names**: SHA256[:8] hashes [headroom/telemetry/toin.py:33]().
*   **Instance IDs**: Generated by hashing the machine info or storage path [headroom/telemetry/toin.py:345-370]().
*   **Queries**: Search queries are anonymized to patterns (e.g., `field:value` becomes `field:*`) [headroom/telemetry/toin.py:1145-1167]().

**Hashing Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["'Find error in logs'"]
        ToolName["'get_build_logs'"]
    end

    subgraph "Code Entity Space"
        ToinObj["ToolIntelligenceNetwork"]
        RecordComp["record_compression()"]
        RecordRetr["record_retrieval()"]
        ToolSig["ToolSignature"]
    end

    subgraph "Anonymized Storage"
        ToinJson["toin.json"]
        Pattern["ToolPattern"]
        StructHash["structure_hash (SHA256[:24])"]
    end

    UserQuery -->|"anonymized"| RecordRetr
    ToolName -->|"hashed structure"| ToolSig
    ToolSig -->|"identifies"| RecordComp
    RecordComp -->|"updates"| Pattern
    RecordRetr -->|"updates"| Pattern
    Pattern -->|"persists to"| ToinJson
    StructHash -->|"keys"| Pattern
```

Sources: [headroom/telemetry/toin.py:1-59, 411-445, 1088-1167](), [headroom/telemetry/models.py:213-373]()

**Storage Paths**: By default, TOIN data is stored at `~/.headroom/toin.json`. This can be overridden via the `HEADROOM_TOIN_PATH` environment variable [headroom/telemetry/toin.py:152-173]().

Sources: [headroom/telemetry/toin.py:1-173](), [headroom/telemetry/models.py:1-373](), [tests/test_critical_fixes.py:15-146](), [tests/test_critical_gaps.py:55-162]()

---

# Page: Learning Loop & Field Inference

# Learning Loop & Field Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/headroom-core/src/transforms/smart_crusher/analyzer.rs](crates/headroom-core/src/transforms/smart_crusher/analyzer.rs)
- [crates/headroom-core/src/transforms/smart_crusher/config.rs](crates/headroom-core/src/transforms/smart_crusher/config.rs)
- [crates/headroom-core/src/transforms/smart_crusher/constraints.rs](crates/headroom-core/src/transforms/smart_crusher/constraints.rs)
- [crates/headroom-core/src/transforms/smart_crusher/crushers.rs](crates/headroom-core/src/transforms/smart_crusher/crushers.rs)
- [crates/headroom-core/src/transforms/smart_crusher/mod.rs](crates/headroom-core/src/transforms/smart_crusher/mod.rs)
- [crates/headroom-core/src/transforms/smart_crusher/observer.rs](crates/headroom-core/src/transforms/smart_crusher/observer.rs)
- [crates/headroom-core/src/transforms/smart_crusher/orchestration.rs](crates/headroom-core/src/transforms/smart_crusher/orchestration.rs)
- [crates/headroom-core/src/transforms/smart_crusher/planning.rs](crates/headroom-core/src/transforms/smart_crusher/planning.rs)
- [crates/headroom-core/src/transforms/smart_crusher/stats_math.rs](crates/headroom-core/src/transforms/smart_crusher/stats_math.rs)
- [crates/headroom-core/src/transforms/smart_crusher/traits.rs](crates/headroom-core/src/transforms/smart_crusher/traits.rs)
- [headroom/telemetry/__init__.py](headroom/telemetry/__init__.py)
- [headroom/telemetry/models.py](headroom/telemetry/models.py)
- [headroom/telemetry/toin.py](headroom/telemetry/toin.py)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/test_cache/test_client_integration.py](tests/test_cache/test_client_integration.py)
- [tests/test_ccr.py](tests/test_ccr.py)
- [tests/test_critical_fixes.py](tests/test_critical_fixes.py)
- [tests/test_critical_gaps.py](tests/test_critical_gaps.py)
- [tests/test_proxy_ccr.py](tests/test_proxy_ccr.py)
- [tests/test_toin.py](tests/test_toin.py)
- [tests/test_toin_feedback.py](tests/test_toin_feedback.py)
- [tests/test_toin_fixes.py](tests/test_toin_fixes.py)
- [tests/test_toin_full_integration.py](tests/test_toin_full_integration.py)
- [tests/test_toin_integration.py](tests/test_toin_integration.py)
- [tests/test_toin_observation_only.py](tests/test_toin_observation_only.py)
- [tests/test_transforms/test_smart_crusher_bugs.py](tests/test_transforms/test_smart_crusher_bugs.py)

</details>



## Purpose and Scope

This document explains how TOIN (Tool Intelligence Network) learns from compression events and retrieval feedback to continuously improve context optimization decisions. The learning system operates through a feedback loop: compression strategies are applied, usage patterns are observed, and retrieval events signal when compression was too aggressive. TOIN then uses this data to infer semantic field types (identifier, error_indicator, status, score, temporal, content) and generate recommendations for future compressions.

The learning loop was significantly updated in **Phase B (PR-B5)** to an **observation-only contract** [headroom/telemetry/toin.py:3-18](). TOIN no longer mutates request-time compression decisions directly; instead, it records data for offline aggregation via `headroom learn` or `toin publish` to produce static `recommendations.toml` files [headroom/telemetry/toin.py:5-10]().

---

## Learning Loop Architecture

TOIN implements a continuous learning cycle that operates across three phases: **event recording**, **pattern analysis**, and **recommendation generation**. Each compression and retrieval creates feedback that directly influences future compression decisions.

### System-to-Code Mapping: The TOIN Feedback Loop
This diagram bridges the conceptual learning loop with the specific classes and methods implemented in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserAction["LLM needs more data"]
        Decision["Static Recommendation Update"]
    end

    subgraph "Code Entity Space (headroom/telemetry/)"
        TOIN["ToolIntelligenceNetwork"]
        Pattern["ToolPattern"]
        Semantics["FieldSemantics"]
        
        RecordComp["record_compression()<br/>toin.py:388-444"]
        RecordRet["record_retrieval()<br/>toin.py:632-680"]
        InferType["infer_type()<br/>models.py:556-634"]
    end

    subgraph "Code Entity Space (headroom/cache/)"
        Store["CompressionStore"]
        Retrieve["retrieve()<br/>compression_store.py:255-279"]
    end

    subgraph "CLI Space"
        Publish["toin publish<br/>toin.py:56-59"]
    end

    UserAction --> Retrieve
    Retrieve --> RecordRet
    RecordRet --> Semantics
    Semantics --> InferType
    InferType --> Pattern
    Pattern --> Publish
    Publish --> Decision
    RecordComp --> Pattern
    
    style TOIN stroke-width:2px
    style Store stroke-width:2px
```
**Sources:** [headroom/telemetry/toin.py:3-59](), [headroom/telemetry/toin.py:388-632](), [headroom/telemetry/models.py:556-634](), [headroom/cache/compression_store.py:255-279]()

---

## Recording Compression Events

The learning loop begins when `ToolIntelligenceNetwork.record_compression()` is called after each compression operation [headroom/telemetry/toin.py:388-444](). This method updates compression statistics, tracks strategy usage, and captures field-level distributions for semantic learning.

### Aggregation Keys (PR-B5)
Patterns are now keyed by a tuple of `(auth_mode, model_family, structure_hash)` [headroom/telemetry/toin.py:24-28](). This ensures that each tenant slice (PAYG vs OAuth) and model family learns independently, preventing cross-tenant leakage and accounting for different model behaviors [headroom/telemetry/toin.py:113-128]().

### Compression Statistics Update
When a compression event is recorded, TOIN updates rolling averages using weighted calculations [headroom/telemetry/toin.py:459-464]().

| Metric | Code Reference | Calculation Detail |
| :--- | :--- | :--- |
| **Token Reduction** | [headroom/telemetry/toin.py:463]() | `(avg * (n-1) + new) / n` |
| **User Count** | [headroom/telemetry/toin.py:492-510]() | Tracks unique hashed instance IDs in `_all_seen_instances` (capped at 10,000 for memory safety) [headroom/telemetry/toin.py:492-510]() |
| **Strategy Success** | [headroom/telemetry/toin.py:475-476]() | Increments by `0.02` per successful compression (no retrieval) |

**Sources:** [headroom/telemetry/toin.py:388-630](), [headroom/telemetry/toin.py:113-128]()

---

## Retrieval Feedback Mechanism

Retrieval events create negative feedback: they signal that compression was too aggressive. The `record_retrieval()` method tracks these events and penalizes the strategies that caused them [headroom/telemetry/toin.py:632-680]().

### Strategy Penalization Logic
When a retrieval occurs, TOIN decreases the success rate of the strategy used during compression [headroom/telemetry/toin.py:688-695]().

*   **Full Retrieval Penalty (-0.15):** Occurs when the LLM needs the entire original content. This indicates the compression strategy was fundamentally too aggressive for this tool type [headroom/telemetry/toin.py:690]().
*   **Search Retrieval Penalty (-0.05):** Occurs when the LLM uses a filtered search (e.g., BM25) to find specific items. This indicates missing context but validates the retrieval mechanism [headroom/telemetry/toin.py:693]().

### Field-Level Learning from Retrievals
When `retrieved_items` are provided, TOIN learns which specific fields and values triggered the retrieval via `FieldSemantics.record_retrieval_value()` [headroom/telemetry/models.py:482-521]().

**Sources:** [headroom/telemetry/toin.py:632-797](), [headroom/telemetry/models.py:482-521]()

---

## Field Type Inference Algorithm

The `FieldSemantics.infer_type()` method implements a purely data-driven algorithm that learns field semantic types from observed retrieval patterns [headroom/telemetry/models.py:556-634]().

### Inference Decision Matrix
The algorithm evaluates metrics such as `uniqueness_ratio`, `equals_ratio`, and `range_ratio` to categorize fields.

| Semantic Type | Criteria (Code Logic) | Preservation Strategy |
| :--- | :--- | :--- |
| **identifier** | `uniqueness > 0.8` & `equals > 0.7` [headroom/telemetry/models.py:581]() | High preservation for exact matches |
| **error_indicator** | `default_freq > 0.7` & `non_default_retrieval > 0.7` [headroom/telemetry/models.py:590]() | Always preserve non-default values |
| **status** | `uniqueness < 0.2` & `diversity < 0.5` [headroom/telemetry/models.py:600]() | Preserve specific enum values |
| **score** | `range_ratio > 0.5` [headroom/telemetry/models.py:610]() | Preserve values at range boundaries |
| **temporal** | `range_ratio > 0.3` & `uniqueness > 0.7` [headroom/telemetry/models.py:617]() | Preserve recent timestamps |
| **content** | `contains_ratio > 0.5` [headroom/telemetry/models.py:625]() | Preserve lines with high keyword density |

### System-to-Code Mapping: Inference Pipeline
This diagram illustrates how raw field data transforms into semantic intelligence.

```mermaid
graph LR
    subgraph "Data Input"
        Items["Raw JSON Items"]
        Query["LLM Retrieval Query"]
    end

    subgraph "headroom/telemetry/models.py"
        Stats["FieldSemantics.record_compression_stats()<br/>models.py:396-479"]
        Ret["FieldSemantics.record_retrieval_value()<br/>models.py:482-521"]
        Infer["FieldSemantics.infer_type()<br/>models.py:556-634"]
    end

    subgraph "Inferred Semantics"
        Type["inferred_type:<br/>error_indicator | status | score"]
        Imp["is_value_important()<br/>models.py:637-666"]
    end

    Items --> Stats
    Query --> Ret
    Stats --> Infer
    Ret --> Infer
    Infer --> Type
    Type --> Imp
```
**Sources:** [headroom/telemetry/models.py:482-666]()

---

## Statistical Analysis in SmartCrusher

The Rust implementation of `SmartAnalyzer` performs field-level analysis to detect patterns such as time-series or logs, which informs the learning loop's strategy selection [crates/headroom-core/src/transforms/smart_crusher/analyzer.rs:7-18]().

### Statistical Helpers
The system relies on sample-based statistics to mirror Python's `statistics` module, ensuring parity in decision thresholds [crates/headroom-core/src/transforms/smart_crusher/stats_math.rs:1-8]().

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `mean` | Arithmetic average | Returns `None` on empty/non-finite [crates/headroom-core/src/transforms/smart_crusher/stats_math.rs:18-29]() |
| `sample_variance` | Variance (n-1) | Requires n >= 2 [crates/headroom-core/src/transforms/smart_crusher/stats_math.rs:35-47]() |
| `median` | Middle value | Sorted via `total_cmp` [crates/headroom-core/src/transforms/smart_crusher/stats_math.rs:63-78]() |

**Sources:** [crates/headroom-core/src/transforms/smart_crusher/analyzer.rs:1-128](), [crates/headroom-core/src/transforms/smart_crusher/stats_math.rs:1-78]()

---

## Aggregation & Publishing

Under the **observation-only contract**, the real-time `get_recommendation()` API is deprecated [headroom/telemetry/toin.py:16-18](). Instead, learning is finalized through an offline aggregation step.

### toin publish CLI
The `headroom.cli.toin_publish` module (invoked via `python -m headroom.cli.toin_publish`) aggregates patterns across the local `toin.json` store [headroom/telemetry/toin.py:56-59](). It only publishes patterns that have met the `DEFAULT_MIN_OBSERVATIONS_TO_PUBLISH` threshold (default: 50) [headroom/telemetry/toin.py:98-99]().

### Recommendation Logic
The aggregation process evaluates retrieval rates to set static limits:
1.  **Skip Compression:** If `retrieval_rate > 0.5` and `full_retrieval_rate > 0.8`, the pattern is flagged to skip compression entirely [headroom/telemetry/toin.py:892-896]().
2.  **Conservative:** High retrieval rates trigger larger `max_items` allocations [headroom/telemetry/toin.py:898-901]().
3.  **Aggressive:** Low retrieval rates (`< 0.2`) allow for aggressive item dropping to save tokens [headroom/telemetry/toin.py:909-912]().

**Sources:** [headroom/telemetry/toin.py:56-106](), [headroom/telemetry/toin.py:871-915]()

---

# Page: Federated Learning & Pattern Export

# Federated Learning & Pattern Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/headroom-core/src/transforms/recommendations.rs](crates/headroom-core/src/transforms/recommendations.rs)
- [crates/headroom-core/tests/recommendations_loader.rs](crates/headroom-core/tests/recommendations_loader.rs)
- [headroom/cli/toin_publish.py](headroom/cli/toin_publish.py)
- [headroom/telemetry/__init__.py](headroom/telemetry/__init__.py)
- [headroom/telemetry/models.py](headroom/telemetry/models.py)
- [headroom/telemetry/toin.py](headroom/telemetry/toin.py)
- [tests/test_adapter_hooks.py](tests/test_adapter_hooks.py)
- [tests/test_cache/test_client_integration.py](tests/test_cache/test_client_integration.py)
- [tests/test_ccr.py](tests/test_ccr.py)
- [tests/test_critical_fixes.py](tests/test_critical_fixes.py)
- [tests/test_critical_gaps.py](tests/test_critical_gaps.py)
- [tests/test_proxy_ccr.py](tests/test_proxy_ccr.py)
- [tests/test_toin.py](tests/test_toin.py)
- [tests/test_toin_feedback.py](tests/test_toin_feedback.py)
- [tests/test_toin_fixes.py](tests/test_toin_fixes.py)
- [tests/test_toin_full_integration.py](tests/test_toin_full_integration.py)
- [tests/test_toin_integration.py](tests/test_toin_integration.py)
- [tests/test_toin_observation_only.py](tests/test_toin_observation_only.py)
- [tests/test_toin_publish.py](tests/test_toin_publish.py)

</details>



This page documents TOIN's federated learning system, which enables cross-instance knowledge sharing through pattern export, import, and merging. For information about TOIN's local learning mechanisms and field inference, see [6.2](). For TOIN data models and privacy architecture, see [6.1]().

The federated learning system allows multiple Headroom instances to share learned compression patterns without exchanging actual data. Each instance exports anonymized patterns as JSON, which can be aggregated at a central service and redistributed. This creates a network effect where all users benefit from collective learning while maintaining complete privacy.

## Export/Import Architecture

The pattern export/import mechanism is implemented through core methods in `ToolIntelligenceNetwork` [headroom/telemetry/toin.py:182-187]().

**Export Flow**: `export_patterns()` [headroom/telemetry/toin.py:1203-1213]() serializes all learned patterns to a JSON structure containing version metadata, export timestamp, instance ID, and pattern data. Each `ToolPattern` [headroom/telemetry/toin.py:181-188]() is converted to a dictionary representation with all statistics, field semantics, and learned recommendations.

**Import Flow**: `import_patterns()` [headroom/telemetry/toin.py:1215-1252]() accepts exported pattern data and merges it with local patterns. For existing patterns (matching the canonical key), it performs weighted merging. For new patterns, it adds them to the local database and tracks the source instance.

**Merge Algorithm**: `_merge_patterns()` [headroom/telemetry/toin.py:1254-1435]() combines two patterns using weighted averaging for continuous metrics (compression ratios, token reduction), count aggregation for discrete metrics (total compressions, retrievals), and union operations for field lists. The algorithm includes bounds checking to prevent unbounded growth of dictionaries and lists.

```mermaid
graph TB
    subgraph "Instance A (Local)"
        PatternA["ToolPattern<br/>structure_hash: abc123<br/>compressions: 100<br/>retrievals: 15<br/>user_count: 5"]
        TOIN_A["ToolIntelligenceNetwork"]
        Export_A["export_patterns()"]
        
        PatternA --> TOIN_A
        TOIN_A --> Export_A
    end
    
    subgraph "Instance B (Remote)"
        PatternB["ToolPattern<br/>structure_hash: abc123<br/>compressions: 50<br/>retrievals: 8<br/>user_count: 3"]
        TOIN_B["ToolIntelligenceNetwork"]
        Export_B["export_patterns()"]
        
        PatternB --> TOIN_B
        TOIN_B --> Export_B
    end
    
    subgraph "Export Format"
        JSON["JSON Data:<br/>{<br/>version: '1.0',<br/>export_timestamp: time,<br/>instance_id: hash,<br/>patterns: {...}<br/>}"]
        
        Export_A --> JSON
        Export_B --> JSON
    end
    
    subgraph "Aggregation"
        Central["Central Service<br/>or Direct Peer"]
        
        JSON --> Central
    end
    
    subgraph "Import & Merge"
        Import_A["import_patterns()<br/>on Instance A"]
        Import_B["import_patterns()<br/>on Instance B"]
        Merge["_merge_patterns()<br/>Weighted averaging<br/>Count aggregation<br/>Deduplication"]
        
        Central --> Import_A
        Central --> Import_B
        Import_A --> Merge
        Import_B --> Merge
    end
    
    subgraph "Result"
        MergedA["Merged Pattern on A:<br/>compressions: 150<br/>retrievals: 23<br/>user_count: 8<br/>avg_compression: weighted avg"]
        MergedB["Merged Pattern on B:<br/>compressions: 150<br/>retrievals: 23<br/>user_count: 8<br/>avg_compression: weighted avg"]
        
        Merge --> MergedA
        Merge --> MergedB
    end
```
**Diagram: Pattern Export, Aggregation, and Import Flow**

Sources: [headroom/telemetry/toin.py:1203-1213](), [headroom/telemetry/toin.py:1215-1252](), [headroom/telemetry/toin.py:1254-1435]()

### Export Format

The `export_patterns()` method returns a dictionary with the following structure [headroom/telemetry/toin.py:1203-1213]():

| Field | Type | Description |
|-------|------|-------------|
| `version` | string | Format version (currently "1.0") |
| `export_timestamp` | float | Unix timestamp of export |
| `instance_id` | string | SHA256[:16] hash of instance (stable across restarts) |
| `patterns` | dict | Map of `(auth_mode, model_family, sig_hash)` → serialized `ToolPattern` |

Each `ToolPattern` in the `patterns` dictionary contains [headroom/telemetry/toin.py:148-186]():

| Field | Type | Description |
|-------|------|-------------|
| `tool_signature_hash` | string | Structure hash identifying tool type |
| `total_compressions` | int | Total number of compression events |
| `total_retrievals` | int | Total retrieval events (feedback signal) |
| `avg_compression_ratio` | float | Rolling average of compression ratios |
| `avg_token_reduction` | float | Rolling average of token reduction |
| `strategy_success_rates` | dict | Strategy → success rate mapping |
| `field_semantics` | dict | Field hash → `FieldSemantics` mapping |
| `commonly_retrieved_fields` | list | Field hashes frequently queried |
| `user_count` | int | Number of unique users contributing to pattern |
| `_seen_instance_hashes` | list | First 100 instance IDs (for deduplication) |

Sources: [headroom/telemetry/toin.py:1203-1213](), [headroom/telemetry/toin.py:148-186]()

### Import and Merge Process

The `import_patterns()` method processes imported data in three steps [headroom/telemetry/toin.py:1215-1252]():

1.  **Pattern Lookup**: For each pattern in the imported data, check if a local pattern exists with the same canonical key [headroom/telemetry/toin.py:1229-1230]().
2.  **Merge or Add**: If pattern exists locally, call `_merge_patterns()` to combine statistics [headroom/telemetry/toin.py:1232](). If pattern is new, add it to local database.
3.  **Instance Tracking**: Track the source instance ID to prevent double-counting users across merged datasets [headroom/telemetry/toin.py:1247]().

The merge algorithm uses weighted averaging to combine patterns fairly [headroom/telemetry/toin.py:1256-1275]():

```python
# weight_existing = existing.sample_size / (existing.sample_size + imported.sample_size)
# weight_imported = imported.sample_size / (existing.sample_size + imported.sample_size)
# merged_ratio = (existing.avg_ratio * weight_existing) + (imported.avg_ratio * weight_imported)
```

This ensures that patterns with more samples have proportionally more influence on the merged result.

Sources: [headroom/telemetry/toin.py:1215-1252](), [headroom/telemetry/toin.py:1254-1275]()

## Privacy-Preserving Data Model

All exported data is anonymized using one-way cryptographic hashing. No actual data values, tool names, or field names are ever stored or transmitted [headroom/telemetry/toin.py:30-34]().

### Hash Functions

| Entity | Hash Length | Collision Probability | Purpose |
|--------|-------------|----------------------|---------|
| Tool structure | SHA256[:24] (96 bits) | 50% at ~4B structures | Identify tool types by schema [headroom/telemetry/models.py:92-93]() |
| Field name | SHA256[:8] (32 bits) | 50% at ~65K fields | Anonymize field names [headroom/telemetry/models.py:33]() |
| Field value | SHA256[:8] (32 bits) | 50% at ~65K values per field | Anonymize specific values |
| Instance ID | SHA256[:16] (64 bits) | 50% at ~4B instances | Stable machine identification [headroom/telemetry/toin.py:164-165]() |

The hash lengths are chosen to balance collision resistance with storage efficiency. Structure hashes use 96 bits to support large-scale deployments with millions of unique tool types [headroom/telemetry/models.py:92-93]().

```mermaid
graph LR
    subgraph "Original Data"
        Tool["Tool Output:<br/>my_search_tool"]
        Fields["Fields:<br/>user_id, status, score"]
        Values["Values:<br/>user_id: 'abc123'<br/>status: 'error'<br/>score: 0.95"]
    end
    
    subgraph "Hashing (Privacy Layer)"
        StructHash["_hash_field_name()<br/>SHA256(.encode())[:8]"]
        ValHash["_hash_value()<br/>SHA256(.encode())[:8]"]
        SigHash["ToolSignature.from_items()<br/>SHA256(JSON)[:24]"]
    end
    
    subgraph "Anonymized Data"
        ToolSig["structure_hash:<br/>'a1b2c3d4e5f6g7h8i9j0k1l2'<br/>(96 bits)"]
        FieldHashes["field_hashes:<br/>'d4e5f6g7' (user_id)<br/>'a8b9c0d1' (status)<br/>'e2f3g4h5' (score)"]
        ValueHashes["value_hashes:<br/>'f6g7h8i9' (abc123)<br/>'j0k1l2m3' (error)<br/>'n4o5p6q7' (0.95)"]
    end
    
    subgraph "Learning"
        Semantics["FieldSemantics:<br/>field_hash: 'd4e5f6g7'<br/>inferred_type: identifier<br/>important_value_hashes: ['f6g7h8i9']"]
        Pattern["ToolPattern:<br/>structure_hash: 'a1b2...'<br/>field_semantics: {...}<br/>NO ORIGINAL VALUES"]
    end
    
    Tool --> SigHash
    Fields --> StructHash
    Values --> ValHash
    
    SigHash --> ToolSig
    StructHash --> FieldHashes
    ValHash --> ValueHashes
    
    ToolSig --> Pattern
    FieldHashes --> Semantics
    ValueHashes --> Semantics
    Semantics --> Pattern
```
**Diagram: Privacy-Preserving Hash Architecture**

Sources: [headroom/telemetry/models.py:33](), [headroom/telemetry/models.py:92-93](), [headroom/telemetry/toin.py:30-34]()

### Hash Stability

Hash functions in TOIN are designed for stability across instances:

-   **Field names**: SHA256[:8] hash of the field name string. Same field name always produces the same hash [headroom/telemetry/models.py:33]().
-   **Tool structures**: `ToolSignature` [headroom/telemetry/models.py:84]() uses sorted field names and types to generate a `structure_hash` [headroom/telemetry/models.py:93](). Order-independent to ensure structural equivalence.

This stability is critical for federated learning—two instances seeing the same tool structure must generate the same `structure_hash` to enable pattern aggregation.

Sources: [headroom/telemetry/models.py:33](), [headroom/telemetry/models.py:93](), [headroom/telemetry/models.py:182-192]()

## Merging Algorithm

The `_merge_patterns()` method combines imported and existing patterns using different strategies for different metric types [headroom/telemetry/toin.py:1254]().

### Weighted Averaging for Continuous Metrics

Continuous metrics (compression ratios, token reduction) use weighted averages where the weight is proportional to sample size [headroom/telemetry/toin.py:1256-1278]():

```mermaid
graph TB
    subgraph "Input Patterns"
        Existing["Existing Pattern:<br/>sample_size: 100<br/>avg_compression: 0.30<br/>avg_token_reduction: 0.75"]
        Imported["Imported Pattern:<br/>sample_size: 50<br/>avg_compression: 0.45<br/>avg_token_reduction: 0.80"]
    end
    
    subgraph "Weight Calculation"
        Weights["total = 150<br/>weight_existing = 100/150 = 0.67<br/>weight_imported = 50/150 = 0.33"]
    end
    
    subgraph "Weighted Average"
        Compression["merged_compression =<br/>(0.30 × 0.67) + (0.45 × 0.33)<br/>= 0.201 + 0.149 = 0.35"]
        TokenRed["merged_token_reduction =<br/>(0.75 × 0.67) + (0.80 × 0.33)<br/>= 0.503 + 0.264 = 0.77"]
    end
    
    subgraph "Result"
        Merged["Merged Pattern:<br/>sample_size: 150<br/>avg_compression: 0.35<br/>avg_token_reduction: 0.77"]
    end
    
    Existing --> Weights
    Imported --> Weights
    Weights --> Compression
    Weights --> TokenRed
    Compression --> Merged
    TokenRed --> Merged
```
**Diagram: Weighted Average Merging for Continuous Metrics**

Sources: [headroom/telemetry/toin.py:1256-1278]()

### Count Aggregation for Discrete Metrics

Discrete counters are simply summed [headroom/telemetry/toin.py:1264-1269]():

```python
existing.total_compressions += imported.total_compressions
existing.total_retrievals += imported.total_retrievals
existing.full_retrievals += imported.full_retrievals
existing.search_retrievals += imported.search_retrievals
existing.total_items_seen += imported.total_items_seen
existing.total_items_kept += imported.total_items_kept
```

Sources: [headroom/telemetry/toin.py:1264-1269]()

### Dictionary Merging with Bounds

Frequency dictionaries are merged by adding counts and then truncating to prevent unbounded growth:

-   `field_retrieval_frequency` (capped at 100 fields) [headroom/telemetry/toin.py:1280-1293]().
-   `query_pattern_frequency` (capped at 100 patterns) [headroom/telemetry/toin.py:1312-1334]().
-   `strategy_success_rates` (capped at 20 strategies) [headroom/telemetry/toin.py:1345-1352]().

Sources: [headroom/telemetry/toin.py:1280-1293](), [headroom/telemetry/toin.py:1312-1334](), [headroom/telemetry/toin.py:1345-1352]()

## User Counting & Deduplication

Accurate user counting across merged patterns is handled by tracking instance hashes [headroom/telemetry/toin.py:164-172]().

1.  **Instance ID**: Stable hash (SHA256[:16]) of machine fingerprint [headroom/telemetry/toin.py:164-165]().
2.  **Seen Instance Hashes List**: Stores first 100 unique instance IDs for serialization [headroom/telemetry/toin.py:167]().
3.  **All Seen Instances Set**: In-memory set capped at 10,000 instances to prevent OOM [headroom/telemetry/toin.py:180](). This cap is defined by `ToolPattern.MAX_SEEN_INSTANCES` [tests/test_critical_gaps.py:74]().
4.  **User Count**: Authoritative count of contributing users [headroom/telemetry/toin.py:160](). This count is preserved across serialization even if the `_all_seen_instances` set is truncated [tests/test_critical_gaps.py:157-160]().

```mermaid
graph TB
    subgraph "Instance Identification"
        Machine["hostname fingerprint"]
        Generate["hashlib.sha256()[:16]"]
        InstanceID["instance_id<br/>SHA256[:16]"]
        
        Machine --> Generate
        Generate --> InstanceID
    end
    
    subgraph "Tracking Structures"
        List["_seen_instance_hashes<br/>list[str]<br/>Cap: 100"]
        Set["_all_seen_instances<br/>set[str]<br/>Cap: 10,000"]
        Count["user_count<br/>int"]
    end
    
    subgraph "Deduplication Logic"
        Check{"instance_id not in<br/>_all_seen_instances?"}
        CanTrack{"len(_all_seen_instances)<br/>< MAX_SEEN_INSTANCES?"}
        AddToSet["Add to _all_seen_instances"]
        AddToList["Add to list if < 100"]
        IncrCount["user_count += 1"]
        
        Check -->|Yes| CanTrack
        CanTrack -->|Yes| AddToSet
        AddToSet --> AddToList
        AddToList --> IncrCount
        CanTrack -->|No| IncrCount
        Check -->|No| NoOp["No-op (already seen)"]
    end
    
    InstanceID --> Check
    List --> AddToList
    Set --> CanTrack
    Count --> IncrCount
```
**Diagram: User Counting and Deduplication Architecture**

Sources: [headroom/telemetry/toin.py:164-180](), [headroom/telemetry/toin.py:1401-1430](), [tests/test_critical_gaps.py:74](), [tests/test_critical_gaps.py:157-160]()

### Deduplication During Merge

When merging patterns during `import_patterns()`, TOIN deduplicates instance IDs across both patterns [headroom/telemetry/toin.py:1401-1430]():

```python
new_users_found = 0
for instance_hash in imported._seen_instance_hashes:
    if instance_hash not in existing._all_seen_instances:
        if len(existing._all_seen_instances) < ToolPattern.MAX_SEEN_INSTANCES:
            existing._all_seen_instances.add(instance_hash)
        if len(existing._seen_instance_hashes) < 100:
            existing._seen_instance_hashes.append(instance_hash)
        new_users_found += 1
```

This ensures that users contributing to multiple instances are not double-counted when patterns are merged.

Sources: [headroom/telemetry/toin.py:1401-1430]()

## Pattern Export CLI & Startup Loading

PR-B5 introduced an offline aggregation model to ensure request-time determinism. Instead of mutating decisions live, TOIN patterns are published to a static TOML file that the Rust core loads at startup.

### toin_publish CLI

The `headroom.cli.toin_publish` module aggregates the live TOIN store into a `recommendations.toml` file [headroom/cli/toin_publish.py:1-9]().

1.  **Aggregation**: Walks the on-disk TOIN store and filters for patterns with at least `--min-observations` [headroom/cli/toin_publish.py:52]().
2.  **Strategy Selection**: Selects the `optimal_strategy` or the one with the highest success rate [headroom/cli/toin_publish.py:72-88]().
3.  **Deterministic Output**: Rows are sorted by `(auth_mode, model_family, structure_hash)` to ensure stable diffs [headroom/cli/toin_publish.py:158-161]().

### Rust Recommendation Loader

The Rust proxy loads this TOML at startup into a `RecommendationStore` [crates/headroom-core/src/transforms/recommendations.rs:1-22]().

-   **Process-wide Cache**: The store is exposed via a `OnceLock` [crates/headroom-core/src/transforms/recommendations.rs:17]().
-   **Lookup**: The dispatcher performs a `lookup` using the tenant slice and structure hash to retrieve the recommended strategy [crates/headroom-core/src/transforms/recommendations.rs:124-140]().

Sources: [headroom/cli/toin_publish.py:1-40](), [crates/headroom-core/src/transforms/recommendations.rs:1-101]()

## Storage & Serialization

TOIN patterns are persisted to disk as JSON files with atomic write semantics [headroom/telemetry/toin.py:1437-1490]().

### Save Process

The `save()` method implements an atomic write pattern to prevent corruption [headroom/telemetry/toin.py:1437-1490]():

1.  **Serialize under lock**: The patterns are exported to a dictionary [headroom/telemetry/toin.py:1443]().
2.  **Write to temporary file**: Data is written to a temporary file in the same directory [headroom/telemetry/toin.py:1463]().
3.  **Atomic Replace**: The temporary file replaces the target storage path [headroom/telemetry/toin.py:1473]().

This design ensures that even if the process crashes during a save, the previous version of the TOIN database remains intact.

Sources: [headroom/telemetry/toin.py:1437-1490]()

### Auto-Save

TOIN automatically saves patterns at regular intervals (default 10 minutes) if changes have occurred [headroom/telemetry/toin.py:1509-1528]():

```python
def _maybe_auto_save(self) -> None:
    with self._lock:
        if not self._dirty:
            return
        elapsed = time.time() - self._last_save_time
        if elapsed >= self._config.auto_save_interval:
            self.save()
```

Sources: [headroom/telemetry/toin.py:1509-1528](), [headroom/telemetry/toin.py:160]()

## Building a Central Learning Service

A central learning service can aggregate patterns from multiple Headroom instances using the existing `import_patterns` and `export_patterns` methods.

### Service Architecture

```mermaid
graph TB
    subgraph "Headroom Instances"
        Inst1["Instance 1"]
        Inst2["Instance 2"]
    end
    
    subgraph "Central Service"
        API["API Server"]
        Aggregator["ToolIntelligenceNetwork"]
        Storage["toin.json"]
        
        API --> Aggregator
        Aggregator --> Storage
    end
    
    Inst1 -->|POST /patterns| API
    Inst2 -->|POST /patterns| API
    API -->|GET /patterns| Inst1
    API -->|GET /patterns| Inst2
```
**Diagram: Central Learning Service Architecture**

Sources: [headroom/telemetry/toin.py:1203-1252](), [headroom/telemetry/toin.py:1437-1490]()

This federated learning system enables Headroom to improve compression quality through collective intelligence while maintaining complete privacy. As more users contribute patterns, the recommendations become more accurate and the network effect grows stronger.

---

# Page: Provider System

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/claude-code-bedrock-headroom.md](docs/claude-code-bedrock-headroom.md)
- [headroom/ccr/mcp_server.py](headroom/ccr/mcp_server.py)
- [headroom/models/registry.py](headroom/models/registry.py)
- [headroom/providers/anthropic.py](headroom/providers/anthropic.py)
- [headroom/providers/cohere.py](headroom/providers/cohere.py)
- [headroom/providers/google.py](headroom/providers/google.py)
- [headroom/providers/litellm.py](headroom/providers/litellm.py)
- [headroom/providers/openai.py](headroom/providers/openai.py)
- [headroom/providers/openai_compatible.py](headroom/providers/openai_compatible.py)
- [headroom/providers/registry.py](headroom/providers/registry.py)
- [headroom/tokenizers/base.py](headroom/tokenizers/base.py)
- [headroom/tokenizers/estimator.py](headroom/tokenizers/estimator.py)
- [headroom/tokenizers/registry.py](headroom/tokenizers/registry.py)
- [headroom/tokenizers/tiktoken_counter.py](headroom/tokenizers/tiktoken_counter.py)
- [headroom/transforms/html_extractor.py](headroom/transforms/html_extractor.py)
- [tests/test_bedrock_region.py](tests/test_bedrock_region.py)
- [tests/test_ccr_mcp_server.py](tests/test_ccr_mcp_server.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_provider_aider.py](tests/test_provider_aider.py)
- [tests/test_provider_claude.py](tests/test_provider_claude.py)
- [tests/test_provider_cursor.py](tests/test_provider_cursor.py)
- [tests/test_provider_model_fallback.py](tests/test_provider_model_fallback.py)
- [tests/test_provider_openclaw_wrap.py](tests/test_provider_openclaw_wrap.py)
- [tests/test_provider_package_init.py](tests/test_provider_package_init.py)
- [tests/test_provider_registry.py](tests/test_provider_registry.py)
- [tests/test_provider_registry_extended.py](tests/test_provider_registry_extended.py)
- [tests/test_providers/test_anthropic.py](tests/test_providers/test_anthropic.py)
- [tests/test_providers/test_openai.py](tests/test_providers/test_openai.py)
- [tests/test_providers/test_universal.py](tests/test_providers/test_universal.py)
- [tests/test_proxy_anthropic_model_sanitization.py](tests/test_proxy_anthropic_model_sanitization.py)
- [tests/test_startup_log_noise.py](tests/test_startup_log_noise.py)
- [tests/test_strands_tokenizer.py](tests/test_strands_tokenizer.py)
- [tests/test_tokenizers.py](tests/test_tokenizers.py)
- [tests/test_tokenizers/test_tiktoken_load_timeout.py](tests/test_tokenizers/test_tiktoken_load_timeout.py)
- [tests/test_vertex_claude_compression.py](tests/test_vertex_claude_compression.py)

</details>



## Purpose and Scope

The Provider System is Headroom's abstraction layer for working with diverse LLM services. It provides three core capabilities across all supported providers:

1.  **Accurate token counting** - Uses provider-specific tokenizers (`tiktoken`, official APIs, or estimators).
2.  **Context limit detection** - Resolves model context windows from multiple configuration sources.
3.  **Cost estimation** - Calculates approximate API costs based on token usage.

This system enables Headroom's optimization engine to make informed decisions about compression ratios, context management, and cost savings.

Sources: [headroom/providers/base.py:1-30](), [headroom/providers/openai.py:1-20]()

---

## System Architecture

The Provider System sits between Headroom's core optimization logic and external LLM services. It provides a unified interface while delegating to provider-specific implementations.

### Provider Runtime Mapping

```mermaid
graph TB
    subgraph "Code Entity Space (headroom/providers/registry.py)"
        PR["ProxyProviderRuntime"]
        PAT["ProviderApiTargets"]
        BPR["build_proxy_provider_runtime()"]
    end
    
    subgraph "Natural Language Space"
        API["Upstream API Endpoints"]
        PP["Pipeline Providers"]
    end
    
    BPR --> PR
    PR -->|"api_target()"| PAT
    PAT -->|"resolves to"| API
    PR -->|"pipeline_provider()"| PP
    
    subgraph "Provider Implementations"
        OA["OpenAIProvider"]
        AP["AnthropicProvider"]
    end
    
    PP --> OA
    PP --> AP
```

Sources: [headroom/providers/registry.py:49-67](), [headroom/providers/registry.py:129-143]()

### Provider System Overview

```mermaid
graph TB
    subgraph "Headroom Core"
        Pipeline["TransformPipeline"]
        Client["HeadroomClient"]
        Proxy["ProxyProviderRuntime"]
    end
    
    subgraph "Provider Abstraction"
        Registry["registry.py<br/>build_proxy_provider_runtime()"]
        Interface["Provider Protocol<br/>name, supports_model(),<br/>get_token_counter(),<br/>get_context_limit()"]
    end
    
    subgraph "Provider Implementations"
        OpenAI["OpenAIProvider<br/>tiktoken counting"]
        Anthropic["AnthropicProvider<br/>Official API counting"]
        LiteLLM["LiteLLMProvider<br/>100+ models"]
        Google["GoogleProvider<br/>Gemini family"]
    end
    
    subgraph "Configuration Resolution"
        EnvVar["HEADROOM_MODEL_LIMITS"]
        ConfigFile["~/.headroom/models.json"]
        LiteLLMDB["litellm.get_model_info()"]
        BuiltIn["Internal _PRICING / _CONTEXT_LIMITS"]
    end
    
    Pipeline --> Registry
    Client --> Registry
    Proxy --> Registry
    
    Registry --> Interface
    
    Interface --> OpenAI
    Interface --> Anthropic
    Interface --> LiteLLM
    Interface --> Google
    
    OpenAI -.-> EnvVar
    OpenAI -.-> ConfigFile
    OpenAI -.-> LiteLLMDB
    OpenAI -.-> BuiltIn
    
    Anthropic -.-> EnvVar
    Anthropic -.-> ConfigFile
    
    style Registry fill:#ffe1e1
    style Interface fill:#fff4e1
    style LiteLLMDB fill:#e1f5ff
```

Sources: [headroom/providers/registry.py:67-94](), [headroom/providers/openai.py:142-205](), [headroom/providers/anthropic.py:154-185](), [headroom/providers/google.py:1-40]()

---

## Provider Interface

All providers implement a common protocol defined by the `Provider` base class [headroom/providers/base.py:28-30](). This interface ensures consistent behavior across different LLM services.

### Core Provider Methods

| Method | Purpose | Returns |
| :--- | :--- | :--- |
| `name` | Provider identifier | `str` (e.g., "openai", "anthropic") |
| `supports_model(model)` | Check if provider handles this model | `bool` |
| `get_token_counter(model)` | Get token counter for model | `TokenCounter` |
| `get_context_limit(model)` | Get context window size | `int` (token count) |
| `estimate_cost(...)` | Estimate API cost | `float \| None` (USD) |

### TokenCounter Protocol

The `TokenCounter` interface provides methods for counting tokens at different granularities [headroom/tokenizers/base.py:15-43](). Subclasses like `TiktokenCounter` handle exact counting for specific model families [headroom/tokenizers/tiktoken_counter.py:1-20]().

```python
# From provider usage patterns
counter = provider.get_token_counter("gpt-4o")

# Single text string
tokens = counter.count_text("Hello, world!")

# Full conversation (includes overhead)
tokens = counter.count_messages([
    {"role": "system", "content": "You are helpful."},
    {"role": "user", "content": "Hi!"}
])
```

Sources: [headroom/providers/base.py:28-30](), [headroom/tokenizers/base.py:15-43](), [headroom/providers/openai.py:255-333]()

---

## Provider Implementations

### OpenAI Provider
Uses `tiktoken` for exact token counting. It maps models to specific encodings, such as `o200k_base` for GPT-4o and `cl100k_base` for GPT-4 [headroom/providers/openai.py:56-70](). It supports reasoning models like `o1` and `o3` with context windows up to 200k tokens [headroom/providers/openai.py:90-96]().

### Anthropic Provider
Prefers Anthropic's official Token Count API when a client is provided [headroom/providers/anthropic.py:2-5](). If no client is provided, it falls back to a `tiktoken` approximation [headroom/providers/anthropic.py:14-16](). It handles Claude 3, 3.5, and 4 series models, including future models like `claude-fable-5` with 1M token windows [headroom/providers/anthropic.py:83-117]().

### Google Provider
Supports the Gemini family of models. It includes legacy context limits for Gemini 1.0 (32k) while supporting newer 1.5 and future 2.0/3.0 models with up to 2M tokens [headroom/providers/google.py:1-50](), [tests/test_provider_model_fallback.py:51-58]().

### OpenAI-Compatible Provider
The `OpenAICompatibleProvider` enables support for services like Groq, Together, Ollama, and vLLM [tests/test_providers/test_universal.py:14-23](). It defaults to a 128k context window unless a specific model like DeepSeek V3 (1M) is detected [tests/test_providers/test_universal.py:84-96]().

Sources: [headroom/providers/openai.py:56-113](), [headroom/providers/anthropic.py:83-117](), [headroom/providers/google.py:1-40](), [headroom/providers/openai_compatible.py:1-50]()

---

## Configuration & Customization

Headroom resolves model limits and pricing through a priority hierarchy. This allows users to override defaults without changing code.

### Configuration Resolution Logic

```mermaid
graph TD
    Start["Request Context Limit / Pricing"]
    
    subgraph "Resolution Hierarchy"
        L1["1. Constructor Arguments<br/>Provider(context_limits={...})"]
        L2["2. HEADROOM_MODEL_LIMITS<br/>Env var (JSON or File)"]
        L3["3. ~/.headroom/models.json<br/>User config file"]
        L4["4. LiteLLM Metadata<br/>litellm.get_model_info()"]
        L5["5. Built-in Defaults<br/>_CONTEXT_LIMITS / _PRICING"]
    end
    
    Result["Resolved Value"]
    
    Start --> L1
    L1 -->|Not Provided| L2
    L2 -->|Not Set| L3
    L3 -->|Not Found| L4
    L4 -->|Not Available| L5
    
    L1 -->|Found| Result
    L2 -->|Found| Result
    L3 -->|Found| Result
    L4 -->|Found| Result
    L5 --> Result
```

Sources: [headroom/providers/openai.py:142-205](), [headroom/providers/anthropic.py:154-185]()

### Custom Model Configuration
Users can define custom models via the `HEADROOM_MODEL_LIMITS` environment variable (as a JSON string or file path) or in the `~/.headroom/models.json` config file [headroom/providers/openai.py:142-152](). Headroom also checks for a legacy `models.json` in the workspace root for backward compatibility [headroom/providers/openai.py:180-185]().

Sources: [headroom/providers/openai.py:142-205](), [headroom/providers/anthropic.py:154-185]()

---

## Child Pages

For deeper technical details on specific provider components, see the following child pages:

*   **[Provider Abstraction & Detection](#7.1)** — Detail the `Provider` interface, automatic detection from model strings, and the configuration hierarchy.
*   **[LiteLLM Integration](#7.2)** — Explain how Headroom leverages LiteLLM for 100+ model support and up-to-date metadata.
*   **[Custom Model Configuration](#7.3)** — Document environment variables and JSON config files for registering custom/local models.

Sources: [headroom/providers/openai.py:142-152](), [headroom/providers/litellm.py:1-20]()

---

# Page: Provider Abstraction & Detection

# Provider Abstraction & Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/models/registry.py](headroom/models/registry.py)
- [headroom/providers/anthropic.py](headroom/providers/anthropic.py)
- [headroom/providers/cohere.py](headroom/providers/cohere.py)
- [headroom/providers/google.py](headroom/providers/google.py)
- [headroom/providers/litellm.py](headroom/providers/litellm.py)
- [headroom/providers/openai.py](headroom/providers/openai.py)
- [headroom/providers/openai_compatible.py](headroom/providers/openai_compatible.py)
- [headroom/tokenizers/base.py](headroom/tokenizers/base.py)
- [headroom/tokenizers/estimator.py](headroom/tokenizers/estimator.py)
- [headroom/tokenizers/registry.py](headroom/tokenizers/registry.py)
- [headroom/tokenizers/tiktoken_counter.py](headroom/tokenizers/tiktoken_counter.py)
- [headroom/transforms/html_extractor.py](headroom/transforms/html_extractor.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_provider_aider.py](tests/test_provider_aider.py)
- [tests/test_provider_claude.py](tests/test_provider_claude.py)
- [tests/test_provider_cursor.py](tests/test_provider_cursor.py)
- [tests/test_provider_model_fallback.py](tests/test_provider_model_fallback.py)
- [tests/test_provider_openclaw_wrap.py](tests/test_provider_openclaw_wrap.py)
- [tests/test_provider_package_init.py](tests/test_provider_package_init.py)
- [tests/test_providers/test_anthropic.py](tests/test_providers/test_anthropic.py)
- [tests/test_providers/test_openai.py](tests/test_providers/test_openai.py)
- [tests/test_providers/test_universal.py](tests/test_providers/test_universal.py)
- [tests/test_proxy_anthropic_model_sanitization.py](tests/test_proxy_anthropic_model_sanitization.py)
- [tests/test_startup_log_noise.py](tests/test_startup_log_noise.py)
- [tests/test_strands_tokenizer.py](tests/test_strands_tokenizer.py)
- [tests/test_tokenizers.py](tests/test_tokenizers.py)
- [tests/test_tokenizers/test_tiktoken_load_timeout.py](tests/test_tokenizers/test_tiktoken_load_timeout.py)

</details>



This page details the provider abstraction layer that enables Headroom to work accurately with any LLM service. It covers the core `Provider` interface, automatic model-to-provider detection, token counting strategies (tiktoken, official APIs, estimation), and the configuration hierarchy for context limits and pricing.

For information about LiteLLM's dual role as both a provider and enhancement layer, see **Section 7.2**. For configuring custom models and pricing, see **Section 7.3**.

---

## Provider Interface Architecture

The provider system is built around two core abstractions: `Provider` and `TokenCounter`. Every provider implements these interfaces to provide accurate token counting, context limits, and cost estimation for their respective LLM services.

**Provider Interface Structure**

```mermaid
classDiagram
    class Provider {
        <<abstract>>
        +name: str
        +supports_model(model: str) bool
        +get_token_counter(model: str) TokenCounter
        +get_context_limit(model: str) int
        +estimate_cost(input_tokens, output_tokens, model) float
    }
    
    class TokenCounter {
        <<protocol>>
        +count_text(text: str) int
        +count_message(message: dict) int
        +count_messages(messages: list) int
    }
    
    class OpenAIProvider {
        -_CONTEXT_LIMITS: dict
        -_PRICING: dict
        -_MODEL_ENCODINGS: dict
        +name = "openai"
        +get_token_counter(model) TiktokenCounter
    }
    
    class AnthropicProvider {
        -_client: Any
        +ANTHROPIC_CONTEXT_LIMITS: dict
        +ANTHROPIC_PRICING: dict
        +name = "anthropic"
        +get_token_counter(model) TokenCounter
    }
    
    class GoogleProvider {
        +name = "google"
        +get_token_counter(model) GeminiTokenCounter
    }
    
    Provider <|-- OpenAIProvider
    Provider <|-- AnthropicProvider
    Provider <|-- GoogleProvider
    TokenCounter <|.. TiktokenCounter
    TokenCounter <|.. GeminiTokenCounter
    
    OpenAIProvider --> TiktokenCounter
    AnthropicProvider --> TokenCounter
    GoogleProvider --> GeminiTokenCounter
```
Sources: [headroom/providers/base.py:1-50](), [headroom/providers/openai.py:20-22](), [headroom/providers/anthropic.py:28-29](), [headroom/tokenizers/base.py:15-45](), [headroom/providers/google.py:18-40]()

---

## Automatic Provider Detection

Headroom automatically detects the appropriate provider based on model name patterns. The detection system uses regex-based matching to route models to their respective tokenizers and limit definitions.

**Natural Language to Code Entity Mapping: Detection**

```mermaid
graph TD
    UserString["User Model String (e.g. 'claude-3-5-sonnet')"] --> Detector["TokenizerRegistry.get()"]
    Detector -->|Match '^claude-'| AP["Anthropic Factory"]
    Detector -->|Match '^gpt-4o'| OP["Tiktoken Factory"]
    Detector -->|Match '^gemini'| GP["Google Factory"]
    
    subgraph "Code Entities"
    AP -- "defined in" --> F1["headroom/tokenizers/registry.py"]
    OP -- "defined in" --> F1
    GP -- "defined in" --> F1
    end
```

**Model Pattern Recognition**

The `TokenizerRegistry` maintains a list of `MODEL_PATTERNS` to map model names to specific backends.

| Provider | Detection Patterns | Examples |
|----------|-------------------|----------|
| `OpenAIProvider` | `^gpt-*`, `^o1*`, `^o3*` | `gpt-4o`, `o1-mini`, `gpt-3.5-turbo` |
| `AnthropicProvider` | `^claude-*` | `claude-3-5-sonnet-20241022`, `claude-3-opus-latest` |
| `GoogleProvider` | `^gemini-*`, `^palm-*` | `gemini-1.5-pro`, `gemini-3-pro-preview` |
| `HuggingFace` | `^llama`, `^deepseek`, `^qwen` | `llama-3-8b`, `deepseek-v3` |

Sources: [headroom/tokenizers/registry.py:25-72](), [headroom/providers/openai.py:73-105](), [headroom/providers/anthropic.py:83-117](), [tests/test_provider_model_fallback.py:31-67]()

---

## Token Counting Strategies

Headroom implements multiple strategies to ensure token counts are as accurate as possible, ranging from local `tiktoken` execution to official provider APIs.

**Natural Language to Code Entity Mapping: Tokenization**

```mermaid
graph LR
    Req["Token Count Request"] --> BC["BaseTokenizer.count_messages()"]
    BC -->|Local BPE| TK["TiktokenCounter"]
    BC -->|Remote API| API["Anthropic Count API"]
    BC -->|Fallback| EST["EstimatingTokenCounter"]
    
    BC -- "method in" --> F1["headroom/tokenizers/base.py"]
    TK -- "defined in" --> F2["headroom/tokenizers/tiktoken_counter.py"]
    EST -- "defined in" --> F3["headroom/tokenizers/estimator.py"]
```

**Token Counting Method Comparison**

| Strategy | Implementation | Accuracy | Notes |
|----------|----------------|----------|-------|
| **tiktoken** | `TiktokenCounter` | Exact | Supports `o200k_base` and `cl100k_base` with bounded load timeouts. [headroom/tokenizers/tiktoken_counter.py:158-188]() |
| **Official API** | `AnthropicProvider` | Exact | Uses official Token Count API if a client is provided. [headroom/providers/anthropic.py:3-5]() |
| **Estimation** | `EstimatingTokenCounter` | High | Uses character-to-token ratios (default 4.0) with specialized JSON detection. [headroom/tokenizers/estimator.py:20-50]() |
| **Multimedia** | `_count_content_parts` | Fixed | Images estimated at 1600 tokens; audio at 200 tokens. [headroom/tokenizers/base.py:141-157]() |

**Large Blob Estimation**
To prevent blocking the event loop, `BaseTokenizer` samples serialized strings above 50,000 characters rather than tokenizing the entire blob. [headroom/tokenizers/base.py:62-64]()

Sources: [headroom/tokenizers/base.py:46-132](), [headroom/tokenizers/tiktoken_counter.py:191-207](), [headroom/tokenizers/estimator.py:11-25](), [headroom/providers/anthropic.py:1-16]()

---

## Configuration Hierarchy & Fallbacks

Headroom resolves model limits and pricing through a multi-tier hierarchy, supporting environment variables, local config files, and dynamic discovery.

**Configuration Resolution Flow**

```mermaid
flowchart TD
    Start["Request Limit for Model"] --> Env["1. HEADROOM_MODEL_LIMITS (Env Var)"]
    Env -->|Not Found| ConfigFile["2. ~/.headroom/models.json"]
    ConfigFile -->|Not Found| LiteLLM["3. LiteLLM get_model_info()"]
    LiteLLM -->|Not Found| BuiltIn["4. Provider Built-in Dicts"]
    BuiltIn -->|Not Found| Pattern["5. Pattern-based Inference"]
    
    Env -- "checked in" --> F1["headroom/providers/openai.py:155-177"]
    ConfigFile -- "checked in" --> F2["headroom/providers/openai.py:180-204"]
    Pattern -- "logic in" --> F3["headroom/providers/anthropic.py:154-161"]
```

**Resolution Tiers:**
1.  **Environment Variable**: `HEADROOM_MODEL_LIMITS` can contain a JSON string or a file path. [headroom/providers/openai.py:155-164]()
2.  **Config File**: Headroom checks `~/.headroom/models.json` for custom `context_limits`, `pricing`, and `encodings`. [headroom/providers/openai.py:180-204]()
3.  **LiteLLM**: If installed, LiteLLM's `get_model_info` is used for dynamic context window discovery. [headroom/providers/litellm.py:195-206]()
4.  **Pattern Inference**: For unknown models, Headroom infers limits based on keywords (e.g., `opus` → 200k, `sonnet` → 200k). [headroom/providers/anthropic.py:154-161]()

**Sanitization**
Anthropic model IDs are sanitized to remove ANSI escape sequences or terminal styling artifacts (e.g., `[1m]`) before lookup. [headroom/providers/anthropic.py:59-79]()

Sources: [headroom/providers/openai.py:142-215](), [headroom/providers/anthropic.py:59-79](), [headroom/providers/anthropic.py:154-167](), [headroom/providers/litellm.py:172-206]()

---

# Page: LiteLLM Integration

# LiteLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/backends/__init__.py](headroom/backends/__init__.py)
- [headroom/backends/anyllm.py](headroom/backends/anyllm.py)
- [headroom/backends/base.py](headroom/backends/base.py)
- [headroom/backends/litellm.py](headroom/backends/litellm.py)
- [headroom/models/registry.py](headroom/models/registry.py)
- [headroom/providers/cohere.py](headroom/providers/cohere.py)
- [headroom/providers/google.py](headroom/providers/google.py)
- [headroom/providers/litellm.py](headroom/providers/litellm.py)
- [headroom/providers/openai_compatible.py](headroom/providers/openai_compatible.py)
- [headroom/transforms/html_extractor.py](headroom/transforms/html_extractor.py)
- [tests/_dotenv.py](tests/_dotenv.py)
- [tests/test_backend_bugs.py](tests/test_backend_bugs.py)
- [tests/test_backends/test_bedrock_botocore_preflight.py](tests/test_backends/test_bedrock_botocore_preflight.py)
- [tests/test_bundled_tools_savings.py](tests/test_bundled_tools_savings.py)
- [tests/test_compression_summary_hard_eval.py](tests/test_compression_summary_hard_eval.py)
- [tests/test_compression_summary_integration.py](tests/test_compression_summary_integration.py)
- [tests/test_compression_summary_tool_eval.py](tests/test_compression_summary_tool_eval.py)
- [tests/test_memory_tracker_integration.py](tests/test_memory_tracker_integration.py)
- [tests/test_memory_usage_integration.py](tests/test_memory_usage_integration.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_openai_streaming_backend.py](tests/test_openai_streaming_backend.py)
- [tests/test_provider_aider.py](tests/test_provider_aider.py)
- [tests/test_provider_claude.py](tests/test_provider_claude.py)
- [tests/test_provider_cursor.py](tests/test_provider_cursor.py)
- [tests/test_provider_openclaw_wrap.py](tests/test_provider_openclaw_wrap.py)
- [tests/test_provider_package_init.py](tests/test_provider_package_init.py)
- [tests/test_providers/test_universal.py](tests/test_providers/test_universal.py)
- [tests/test_startup_log_noise.py](tests/test_startup_log_noise.py)

</details>



## Purpose and Scope

LiteLLM plays a dual role in Headroom: it serves as a **first-class provider** (`LiteLLMProvider`) supporting over 100+ model providers through a unified interface, and as an **enhancement layer** for pricing, context window metadata, and token counting for other providers. This integration allows Headroom to support services like AWS Bedrock, Azure OpenAI, and Google Vertex AI with minimal configuration while maintaining accurate cost tracking and token counting.

## Dual Role Architecture

LiteLLM is integrated into both the request execution path (Backends) and the metadata/counting path (Providers/Pricing).

### System Entity Mapping
The following diagram bridges the high-level functional components to their specific code entities in the "Code Entity Space".

```mermaid
graph TB
    subgraph "Execution_Layer:_Backends"
        LiteLLMBackend["LiteLLMBackend<br/>(headroom/backends/litellm.py)"]
        AnyLLMBackend["AnyLLMBackend<br/>(headroom/backends/anyllm.py)"]
        
        LiteLLMBackend -->|"acompletion()"| LiteLLM_Lib["litellm library"]
    end
    
    subgraph "Metadata_Layer:_Providers_&_Pricing"
        LiteLLMProvider["LiteLLMProvider<br/>(headroom/providers/litellm.py)"]
        LiteLLMTokenCounter["LiteLLMTokenCounter<br/>(headroom/providers/litellm.py)"]
        
        LiteLLMProvider --> LiteLLMTokenCounter
        LiteLLMProvider -->|"litellm.get_model_info"| LiteLLM_Lib
    end
    
    subgraph "Supported_Infrastructure"
        Bedrock["AWS Bedrock"]
        Azure["Azure OpenAI"]
        Vertex["Google Vertex"]
        Ollama["Ollama"]
    end
    
    LiteLLM_Lib --> Bedrock
    LiteLLM_Lib --> Azure
    LiteLLM_Lib --> Vertex
    LiteLLM_Lib --> Ollama
```
**Sources**: [headroom/backends/litellm.py:1-11](), [headroom/providers/litellm.py:138-170](), [headroom/backends/anyllm.py:1-5]()

## LiteLLM as a Provider (`LiteLLMProvider`)

The `LiteLLMProvider` (defined in [headroom/providers/litellm.py:138-170]()) implements the universal `Provider` interface [headroom/providers/base.py:30-31](). Its primary responsibility is providing accurate token counting and context limit detection for the 100+ models supported by LiteLLM.

### Token Counting Logic
Headroom uses `LiteLLMTokenCounter` [headroom/providers/litellm.py:69-75]() to ensure that compression decisions are based on the exact tokenization used by the target model.

- **Method**: It wraps text or messages and calls `litellm_token_counter()` [headroom/providers/litellm.py:97-100]().
- **Fallback**: If LiteLLM counting fails, it degrades gracefully to `EstimatingTokenCounter` [headroom/providers/litellm.py:88-103]().
- **Overhead**: It accounts for base message overhead (e.g., 4 tokens per message) and priming tokens (3 tokens) when estimating manually [headroom/providers/litellm.py:115-135]().

### Context Limit Detection
`LiteLLMProvider.get_context_limit` queries the LiteLLM model database to find constraints:
1.  It checks `max_input_tokens` from `litellm_get_model_info()` [headroom/providers/litellm.py:198-202]().
2.  It falls back to `max_tokens` if input limits are not explicitly defined [headroom/providers/litellm.py:203-205]().
3.  It defaults to a safe `128,000` tokens if no metadata is found [headroom/providers/litellm.py:202-205]().

**Sources**: [headroom/providers/litellm.py:69-135](), [headroom/providers/litellm.py:195-205]()

## LiteLLMBackend Implementation

The `LiteLLMBackend` handles the actual API communication. It translates Headroom's internal Anthropic-style message format into provider-neutral payloads.

### Request Flow and Data Conversion
1.  **Tool Conversion**: Anthropic-style tool definitions are converted to OpenAI-style "function" tools using `_convert_anthropic_tool` [tests/test_backend_bugs.py:33-55]().
2.  **Tool Choice Mapping**: `auto` maps to `auto`, while `any` maps to `required` via `_convert_tool_choice` [tests/test_backend_bugs.py:74-78]().
3.  **Argument Parsing**: LiteLLM returns tool arguments as JSON strings; Headroom ensures these are parsed into dictionaries via `_parse_tool_arguments` [tests/test_backend_bugs.py:97-104]().
4.  **Execution**: Calls `litellm.acompletion()` for asynchronous handling [headroom/backends/litellm.py:38-39]().

### AWS Bedrock Special Handling
For AWS Bedrock, Headroom implements dynamic inference profile discovery to support cross-region routing.

```mermaid
graph TD
    Start["_fetch_bedrock_inference_profiles(region)"]
    CacheCheck{"In _bedrock_profiles_cache?"}
    Boto3Check{"boto3 installed?"}
    FetchAPI["boto3.list_inference_profiles()"]
    Fallback["_build_bedrock_fallback_map()"]
    PrefixMap["_bedrock_region_prefix()"]
    
    Start --> CacheCheck
    CacheCheck -- "No" --> Boto3Check
    Boto3Check -- "No" --> Fallback
    Boto3Check -- "Yes" --> FetchAPI
    FetchAPI -- "Success" --> UpdateCache["Update _bedrock_profiles_cache"]
    FetchAPI -- "Failure" --> Fallback
    Fallback --> PrefixMap
    PrefixMap --> UpdateCache
    UpdateCache --> Final["Return model_map"]
    CacheCheck -- "Yes" --> Final
```
**Sources**: [headroom/backends/litellm.py:142-184](), [headroom/backends/litellm.py:102-140](), [headroom/backends/litellm.py:82-99]()

## Log Suppression and Privacy

LiteLLM can be noisy during startup, printing provider lists and debug info. Headroom explicitly silences this behavior to maintain a clean proxy CLI experience.

### Suppression Mechanism
Upon import in `headroom/providers/litellm.py`:
- Sets `os.environ.setdefault("LITELLM_SUPPRESS_DEBUG_INFO", "True")` [headroom/providers/litellm.py:38]().
- Sets `litellm.suppress_debug_info = True` [headroom/providers/litellm.py:44]().
- Sets `litellm.set_verbose = False` [headroom/providers/litellm.py:45]().

### Environment Leak Guard
LiteLLM calls `dotenv.load_dotenv()` internally, which can leak keys from a local `.env` into the process environment. Headroom implements a snapshot guard:
1.  Snapshots `os.environ` before import [headroom/backends/litellm.py:34-36]().
2.  Imports `litellm` [headroom/backends/litellm.py:37]().
3.  Deletes any new keys added by the import [headroom/backends/litellm.py:40-41]().

**Sources**: [headroom/providers/litellm.py:35-45](), [headroom/backends/litellm.py:28-42]()

## Integration Evaluation

Headroom includes integration tests that verify LiteLLM's ability to handle tool forwarding and provider-specific quirks.

| Component | Evaluation Metric | Source |
| :--- | :--- | :--- |
| **Tool Format** | Anthropic -> OpenAI tool format conversion | [tests/test_backend_bugs.py:30-55]() |
| **Tool Arguments** | JSON string parsing to dict for tool inputs | [tests/test_backend_bugs.py:94-118]() |
| **Bedrock Preflight** | Fails fast with actionable message if botocore is missing for session tokens | [tests/test_backends/test_bedrock_botocore_preflight.py:20-33]() |
| **Context Limits** | Accurate retrieval of context windows for 100+ models | [headroom/providers/litellm.py:195-210]() |

**Sources**: [tests/test_backend_bugs.py:30-118](), [tests/test_backends/test_bedrock_botocore_preflight.py:1-33](), [headroom/providers/litellm.py:195-210]()

---

# Page: Custom Model Configuration

# Custom Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/models/registry.py](headroom/models/registry.py)
- [headroom/providers/anthropic.py](headroom/providers/anthropic.py)
- [headroom/providers/cohere.py](headroom/providers/cohere.py)
- [headroom/providers/google.py](headroom/providers/google.py)
- [headroom/providers/litellm.py](headroom/providers/litellm.py)
- [headroom/providers/openai.py](headroom/providers/openai.py)
- [headroom/providers/openai_compatible.py](headroom/providers/openai_compatible.py)
- [headroom/tokenizers/base.py](headroom/tokenizers/base.py)
- [headroom/tokenizers/estimator.py](headroom/tokenizers/estimator.py)
- [headroom/tokenizers/registry.py](headroom/tokenizers/registry.py)
- [headroom/tokenizers/tiktoken_counter.py](headroom/tokenizers/tiktoken_counter.py)
- [headroom/transforms/html_extractor.py](headroom/transforms/html_extractor.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_provider_aider.py](tests/test_provider_aider.py)
- [tests/test_provider_claude.py](tests/test_provider_claude.py)
- [tests/test_provider_cursor.py](tests/test_provider_cursor.py)
- [tests/test_provider_model_fallback.py](tests/test_provider_model_fallback.py)
- [tests/test_provider_openclaw_wrap.py](tests/test_provider_openclaw_wrap.py)
- [tests/test_provider_package_init.py](tests/test_provider_package_init.py)
- [tests/test_providers/test_anthropic.py](tests/test_providers/test_anthropic.py)
- [tests/test_providers/test_openai.py](tests/test_providers/test_openai.py)
- [tests/test_providers/test_universal.py](tests/test_providers/test_universal.py)
- [tests/test_proxy_anthropic_model_sanitization.py](tests/test_proxy_anthropic_model_sanitization.py)
- [tests/test_startup_log_noise.py](tests/test_startup_log_noise.py)
- [tests/test_strands_tokenizer.py](tests/test_strands_tokenizer.py)
- [tests/test_tokenizers.py](tests/test_tokenizers.py)
- [tests/test_tokenizers/test_tiktoken_load_timeout.py](tests/test_tokenizers/test_tiktoken_load_timeout.py)

</details>



This document explains how to configure custom models in Headroom through environment variables, configuration files, and programmatic registration. Custom model configuration allows you to define context limits, pricing, token encodings, and other capabilities for models that are not built into Headroom's provider implementations.

For information about how providers are detected and selected, see **7.1 Provider Abstraction & Detection**. For details on LiteLLM's universal model support, see **7.2 LiteLLM Integration**.

---

## Configuration Resolution Flow

Headroom resolves model configuration from multiple sources in a hierarchy. Higher-priority sources override lower-priority ones. This ensures that per-request or per-environment settings take precedence over global defaults.

### Model Metadata Resolution

```mermaid
graph TB
    subgraph "Model_Resolution_Logic [headroom.providers.openai]"
        Request["Model Request<br/>(e.g., 'my-custom-gpt-4')"]
        
        Request --> L1["1. Explicit Constructor Args<br/>Provider(context_limits={'model': 128000})"]
        L1 --> Check1{Found?}
        Check1 -->|Yes| Return1[Use Value]
        Check1 -->|No| L2
        
        L2["2. HEADROOM_MODEL_LIMITS<br/>Environment Variable"]
        L2 --> Check2{Found?}
        Check2 -->|Yes| Return2[Use Value]
        Check2 -->|No| L3
        
        L3["3. ~/.headroom/models.json<br/>Config File"]
        L3 --> Check3{Found?}
        Check3 -->|Yes| Return3[Use Value]
        Check3 -->|No| L4
        
        L4["4. LiteLLM Database<br/>litellm.get_model_info()"]
        L4 --> Check4{Found?}
        Check4 -->|Yes| Return4[Use Value]
        Check4 -->|No| L5
        
        L5["5. Built-in Dicts<br/>_CONTEXT_LIMITS, _PRICING"]
        L5 --> Check5{Found?}
        Check5 -->|Yes| Return5[Use Value]
        Check5 -->|No| L6
        
        L6["6. Pattern Inference<br/>_infer_model_family()"]
        L6 --> Check6{Found?}
        Check6 -->|Yes| Return6[Use Value]
        Check6 -->|No| L7
        
        L7["7. Sensible Defaults<br/>_UNKNOWN_OPENAI_DEFAULT"]
        L7 --> Return7[Use Default]
    end
```

Sources: `[headroom/providers/openai.py:142-206]()`, `[headroom/providers/openai.py:209-246]()`, `[headroom/providers/anthropic.py:202-248]()`

---

## Configuration Sources

### Environment Variable: HEADROOM_MODEL_LIMITS
The `HEADROOM_MODEL_LIMITS` environment variable is the primary way to inject custom model data. It is processed by `_load_custom_model_config` in the provider modules. It accepts:
1.  **JSON String**: A raw JSON string containing model definitions.
2.  **File Path**: A path to a `.json` file on disk.

In `headroom/providers/openai.py`, the loader checks for `openai` specific keys within this JSON object to update `context_limits`, `pricing`, and `encodings` [headroom/providers/openai.py:155-176]().

### Configuration File: models.json
Headroom looks for a persistent configuration file at `~/.headroom/models.json`. The location is resolved using `_paths.models_config_path()` [headroom/providers/openai.py:180-185](). 

**File Structure Example:**
```json
{
  "openai": {
    "context_limits": {
      "gpt-4o-custom": 128000
    },
    "pricing": {
      "gpt-4o-custom": [2.50, 10.00]
    },
    "encodings": {
      "gpt-4o-custom": "o200k_base"
    }
  }
}
```
Sources: `[headroom/providers/openai.py:180-204]()`, `[headroom/providers/anthropic.py:202-248]()`

---

## Tokenizer Registration

For custom models, selecting the correct tokenizer is critical for accurate context management. The `TokenizerRegistry` handles this selection via `MODEL_PATTERNS` [headroom/tokenizers/registry.py:25-72]().

### Registering Custom Tokenizers Programmatically
You can register a custom tokenizer or a factory function directly with the registry:

```python
from headroom.tokenizers import TokenizerRegistry

# Register a specific instance
TokenizerRegistry.register("my-custom-model", my_tokenizer_instance)

# Register a factory for a backend
TokenizerRegistry.register_backend("custom_backend", my_factory_fn)
```
Sources: `[headroom/tokenizers/registry.py:176-201]()`, `[headroom/tokenizers/registry.py:208-212]()`

### Tokenizer Selection Logic
The `get_tokenizer` function (and `TokenizerRegistry.get`) follows this order:
1.  Check for explicitly registered instances for the model name [headroom/tokenizers/registry.py:152-153]().
2.  Check the cache for previously resolved tokenizers [headroom/tokenizers/registry.py:156-158]().
3.  Match the model name against `MODEL_PATTERNS` to find a backend (e.g., `tiktoken`, `huggingface`) [headroom/tokenizers/registry.py:25-72]().
4.  Fall back to `EstimatingTokenCounter` if no match is found or loading fails [headroom/tokenizers/registry.py:166-172]().

---

## Registering Custom Models with OpenAICompatibleProvider

The `OpenAICompatibleProvider` is designed for variants like Ollama, Together, and Groq. It allows for manual registration of model capabilities.

### Capability Registration
The `register_model` method accepts a `ModelCapabilities` object or individual parameters:

```python
from headroom.providers import OpenAICompatibleProvider, ModelCapabilities

provider = OpenAICompatibleProvider()
provider.register_model(
    "llama-3-custom",
    context_window=32768,
    tokenizer_backend="huggingface"
)
```
Sources: `[headroom/providers/openai_compatible.py:101-135]()`, `[tests/test_providers/test_universal.py:98-109]()`

### Custom Provider Data Flow

```mermaid
graph TD
    subgraph "Provider_Interface [headroom.providers.base]"
        Base["Provider (ABC)"]
    end

    subgraph "OpenAI_Compatible_Space [headroom.providers.openai_compatible]"
        CompProvider["OpenAICompatibleProvider"]
        CompProvider -- "registers" --> ModelCaps["ModelCapabilities"]
        CompProvider -- "uses" --> Registry["TokenizerRegistry"]
    end

    subgraph "Tokenization_System [headroom.tokenizers.registry]"
        Registry -- "returns" --> Tiktoken["TiktokenCounter"]
        Registry -- "returns" --> HF["HuggingFace (via Factory)"]
        Registry -- "returns" --> Estimator["EstimatingTokenCounter"]
    end

    Base <|-- CompProvider
    CompProvider -- "get_token_counter()" --> Registry
```

Sources: `[headroom/providers/openai_compatible.py:34-70]()`, `[headroom/tokenizers/registry.py:75-112]()`

---

## Pattern-Based Inference

When a model is not explicitly configured, Headroom attempts to infer its capabilities based on naming conventions.

*   **Anthropic**: Uses `_infer_model_tier` to detect "opus", "sonnet", or "haiku" in the string and applies standard tier pricing/limits [headroom/providers/anthropic.py:251-267]().
*   **OpenAI**: Uses `_infer_model_family` to detect "gpt-4o", "gpt-4", "gpt-3.5", "o1", or "o3" [headroom/providers/openai.py:249-269]().
*   **Tiktoken**: `get_encoding_for_model` uses prefix matching to map unknown snapshots (e.g., `gpt-4o-2024-11-20`) to the correct encoding like `o200k_base` [headroom/tokenizers/tiktoken_counter.py:158-188]().

Sources: `[headroom/providers/openai.py:249-269]()`, `[headroom/providers/anthropic.py:251-267]()`, `[headroom/tokenizers/tiktoken_counter.py:158-188]()`

---

# Page: Memory & Learning Systems

# Memory & Learning Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/cli.py](headroom/cli.py)
- [headroom/cli/learn.py](headroom/cli/learn.py)
- [headroom/evals/memory/runner.py](headroom/evals/memory/runner.py)
- [headroom/evals/memory/runner_v2.py](headroom/evals/memory/runner_v2.py)
- [headroom/evals/memory/runner_v3.py](headroom/evals/memory/runner_v3.py)
- [headroom/learn/__init__.py](headroom/learn/__init__.py)
- [headroom/learn/_shared.py](headroom/learn/_shared.py)
- [headroom/learn/analyzer.py](headroom/learn/analyzer.py)
- [headroom/learn/base.py](headroom/learn/base.py)
- [headroom/learn/models.py](headroom/learn/models.py)
- [headroom/learn/plugins/__init__.py](headroom/learn/plugins/__init__.py)
- [headroom/learn/plugins/claude.py](headroom/learn/plugins/claude.py)
- [headroom/learn/plugins/codex.py](headroom/learn/plugins/codex.py)
- [headroom/learn/plugins/gemini.py](headroom/learn/plugins/gemini.py)
- [headroom/learn/registry.py](headroom/learn/registry.py)
- [headroom/learn/scanner.py](headroom/learn/scanner.py)
- [headroom/learn/writer.py](headroom/learn/writer.py)
- [headroom/memory/__init__.py](headroom/memory/__init__.py)
- [headroom/memory/adapters/sqlite.py](headroom/memory/adapters/sqlite.py)
- [headroom/memory/backends/direct_mem0.py](headroom/memory/backends/direct_mem0.py)
- [headroom/memory/backends/mem0.py](headroom/memory/backends/mem0.py)
- [headroom/memory/easy.py](headroom/memory/easy.py)
- [headroom/memory/ports.py](headroom/memory/ports.py)
- [headroom/memory/sync_adapters/claude_code.py](headroom/memory/sync_adapters/claude_code.py)
- [headroom/memory/sync_adapters/codex_agent.py](headroom/memory/sync_adapters/codex_agent.py)
- [headroom/memory/system.py](headroom/memory/system.py)
- [headroom/memory/traffic_learner.py](headroom/memory/traffic_learner.py)
- [headroom/memory/wrapper_tools.py](headroom/memory/wrapper_tools.py)
- [headroom/memory/writers/base.py](headroom/memory/writers/base.py)
- [headroom/memory/writers/claude_writer.py](headroom/memory/writers/claude_writer.py)
- [headroom/memory/writers/cursor_writer.py](headroom/memory/writers/cursor_writer.py)
- [headroom/prediction/feature_extractor.py](headroom/prediction/feature_extractor.py)
- [tests/test_cli_learn.py](tests/test_cli_learn.py)
- [tests/test_learn/test_analyzer.py](tests/test_learn/test_analyzer.py)
- [tests/test_learn/test_claude_config_dir.py](tests/test_learn/test_claude_config_dir.py)
- [tests/test_learn/test_integration.py](tests/test_learn/test_integration.py)
- [tests/test_learn/test_plugin_encoding.py](tests/test_learn/test_plugin_encoding.py)
- [tests/test_learn/test_scanner.py](tests/test_learn/test_scanner.py)
- [tests/test_learn/test_subagent_scanning.py](tests/test_learn/test_subagent_scanning.py)
- [tests/test_learn/test_writer.py](tests/test_learn/test_writer.py)
- [tests/test_memory/test_budget.py](tests/test_memory/test_budget.py)
- [tests/test_memory/test_learn_flag.py](tests/test_memory/test_learn_flag.py)
- [tests/test_memory/test_traffic_learner.py](tests/test_memory/test_traffic_learner.py)
- [tests/test_memory/test_writers.py](tests/test_memory/test_writers.py)
- [tests/test_memory_system.py](tests/test_memory_system.py)

</details>



Headroom features a multi-layered memory and learning system designed to optimize large language model (LLM) interactions through persistent state and automated pattern extraction. This system spans from real-time traffic observation and rule extraction to deep offline session analysis, enabling agents to retain knowledge across sessions and improve context management.

## Memory System Architecture

Headroom implements a hierarchical persistent memory system that supports multiple interchangeable backends for storage, vector similarity search, and full-text indexing. These components combine to provide cross-agent memory sharing and content retrieval optimized for relevance and latency.

The system is centrally orchestrated through a factory function, which assembles all components from a unified configuration object (`MemoryConfig`). This factory handles initialization and wiring of storage layers including SQLite stores, vector indexes via HNSW or `sqlite-vec`, full-text indices using FTS5, and text embedding providers.

### Core Components

- **MemoryFactory**: Provides the `create_memory_system()` async factory function that returns a tuple of memory store, vector index, text index, embedder, and optionally a cache. It abstracts various backend implementations behind a unified interface [headroom/memory/factory.py:66-113]().
- **LocalBackend**: A fully local implementation using embedded databases:
  - SQLite for base persistence (`SQLiteMemoryStore`) [headroom/memory/adapters/sqlite.py:25-30]()
  - `sqlite-vec` (recommended) or HNSW (fallback) for vector similarity [headroom/memory/config.py:28-34]()
  - FTS5 for full-text search [headroom/memory/config.py:37-41]()
- **Embedder Adapters**: Supports multiple embedding approaches:
  - `LocalEmbedder`: `sentence-transformers` local models [headroom/memory/adapters/embedders.py:83-105]()
  - `OnnxLocalEmbedder`: ONNX runtime based local embeddings [headroom/memory/factory.py:188-191]()
  - `OpenAIEmbedder`: Embeddings via OpenAI API [headroom/memory/adapters/embedders.py:5-6]()
- **Cross-Agent Synchronization Adapters**: Specialized adapters like `ClaudeCodeAdapter` and `CodexAdapter` enable synchronizing learned memories bidirectionally between the central persistent memory and agent-native files (e.g., `MEMORY.md`, `AGENTS.md`) [headroom/memory/sync_adapters/claude_code.py:87-94](), [headroom/memory/sync_adapters/codex_agent.py:35-41]().

### Memory System Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt"]
        AgentResponse["Agent Response"]
    end

    subgraph "Code Entity Space"
        MF["MemoryFactory"]
        LB["LocalBackend"]
        SQLiteStore["SQLiteMemoryStore"]
        VecIndex["HNSWVectorIndex / sqlite-vec"]
        TextIndex["FTS5TextIndex"]
        Embedder["EmbedderAdapter"]
    end

    UserPrompt --> MF
    AgentResponse --> MF
    MF --> LB
    LB --> SQLiteStore
    LB --> VecIndex
    LB --> TextIndex
    LB --> Embedder
```
Sources: [headroom/memory/factory.py:66-113](), [headroom/memory/backends/local.py:68-107](), [headroom/memory/config.py:54-96]()

For details, refer to [Memory System Architecture](#8.1).

---

## Traffic Learner & headroom learn

Headroom implements dual learning mechanisms: a zero-latency real-time traffic analyzer and an offline session analyzer.

### TrafficLearner (Real-time)

The `TrafficLearner` monitors live proxy traffic to identify patterns without LLM calls. It hooks into the request/response pipeline to extract rules based on observed behaviors [headroom/memory/traffic_learner.py:1-17]().

- **Pattern Categories**: `ERROR_RECOVERY` (failed tool followed by success), `ENVIRONMENT` (working paths/commands), `PREFERENCE` (repeated choices), and `ARCHITECTURE` (dependencies/conventions) [headroom/memory/traffic_learner.py:70-77]().
- **Heuristics**: Uses Levenshtein distance and regex-based classification in `_classify_error` to identify typos in paths or retried commands [headroom/memory/traffic_learner.py:166-187](), [headroom/memory/traffic_learner.py:27-31]().
- **Persistence**: Periodically flushes patterns to files using a debounced worker to prevent disk thrash [headroom/memory/traffic_learner.py:41-44]().

### headroom learn (Offline)

The `headroom learn` CLI performs batch analysis over recorded tool call sessions using an LLM to extract actionable recommendations [headroom/cli/learn.py:143-161]().

- **SessionAnalyzer**: The core logic that builds a session digest and calls an LLM (via LiteLLM or CLI backends like `claude-cli`) to produce `Recommendation` objects [headroom/learn/analyzer.py:141-161]().
- **Agent Writers**: Specialized writers like `ClaudeCodeWriter` format and inject recommendations into agent-specific files using marker delimiters (`<!-- headroom:learn:start -->`) [headroom/learn/writer.py:21-27](), [headroom/learn/plugins/claude.py:56-57]().

### Learning Architecture Diagram

```mermaid
graph LR
    subgraph "Traffic & Session Space"
        Traffic["Live Proxy Traffic"]
        Sessions["JSONL Session Logs"]
    end

    subgraph "Code Entity Space"
        TL["TrafficLearner"]
        SA["SessionAnalyzer"]
        CCW["ClaudeCodeWriter"]
        CMW["CodexWriter"]
        MP["LearnPlugin Registry"]
    end

    subgraph "Agent Persistence"
        ClaudeMD["CLAUDE.local.md"]
        MemoryMD["MEMORY.md"]
    end

    Traffic --> TL
    TL -- "flush_to_file()" --> ClaudeMD
    Sessions --> SA
    SA --> MP
    MP --> CCW
    MP --> CMW
    CCW -- "_merge_into_file()" --> ClaudeMD
    CCW -- "write()" --> MemoryMD
```
Sources: [headroom/memory/traffic_learner.py:1-17](), [headroom/learn/analyzer.py:141-181](), [headroom/learn/writer.py:184-194](), [headroom/learn/plugins/claude.py:27-58]()

For details, see [Traffic Learner & headroom learn](#8.2).

---

## SharedContext & Multi-Agent Workflows

`SharedContext` facilitates compressed and efficient inter-agent coordination by enabling agents to exchange context objects while staying within token limits.

- **CCR Context Tracking**: The `ContextTracker` maintains awareness of what has been compressed across turns. It analyzes new queries to detect if they need expanded context based on relevance scores.
- **Shared Storage**: Agents can `put` and `get` context snippets from a shared pool, allowing a "planner" agent to pass a compressed summary of a large codebase to an "executor" agent.
- **Universal Sync**: The system allows bidirectional movement of memories between backends and agent adapters, enabling one agent to find what another saved [headroom/memory/sync_adapters/claude_code.py:1-19]().

For detailed usage and implementation, see [SharedContext & Multi-Agent Workflows](#8.3).

---

## Summary Table: Memory & Learning Layers

| Aspect | TrafficLearner | headroom learn | Memory System |
| :--- | :--- | :--- | :--- |
| **Latency** | Zero (Background) | Offline (Batch) | Low (<50ms) |
| **Logic** | Heuristics/Rules [headroom/memory/traffic_learner.py:166-180]() | LLM-driven analysis [headroom/learn/analyzer.py:179-181]() | Vector/Text indexing [headroom/memory/config.py:28-41]() |
| **Goal** | Immediate error recovery | Long-term pattern extraction | Cross-session knowledge |
| **Persistence** | Agent files & SQLite | Agent context files (CLAUDE.md) | SQLite & Vector indices |

Sources: [headroom/memory/traffic_learner.py:15-17](), [headroom/memory/factory.py:66-113](), [headroom/learn/analyzer.py:1-13](), [headroom/learn/writer.py:1-5]()

---

This page serves as a high-level overview. For detailed technical documentation, refer to:

- [Memory System Architecture](#8.1) — Detailed architecture of backends, embedders, and cross-agent sharing.
- [Traffic Learner & headroom learn](#8.2) — In-depth coverage of real-time and offline analysis workflows.
- [SharedContext & Multi-Agent Workflows](#8.3) — Explanation of SharedContext and inter-agent context handoff patterns.

---

# Page: Memory System Architecture

# Memory System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/evals/memory/locomo.py](headroom/evals/memory/locomo.py)
- [headroom/memory/adapters/__init__.py](headroom/memory/adapters/__init__.py)
- [headroom/memory/adapters/embedders.py](headroom/memory/adapters/embedders.py)
- [headroom/memory/adapters/fts5.py](headroom/memory/adapters/fts5.py)
- [headroom/memory/adapters/graph.py](headroom/memory/adapters/graph.py)
- [headroom/memory/adapters/hnsw.py](headroom/memory/adapters/hnsw.py)
- [headroom/memory/adapters/sqlite_graph.py](headroom/memory/adapters/sqlite_graph.py)
- [headroom/memory/adapters/sqlite_vector.py](headroom/memory/adapters/sqlite_vector.py)
- [headroom/memory/backends/local.py](headroom/memory/backends/local.py)
- [headroom/memory/config.py](headroom/memory/config.py)
- [headroom/memory/factory.py](headroom/memory/factory.py)
- [headroom/memory/storage_router.py](headroom/memory/storage_router.py)
- [headroom/memory/tools.py](headroom/memory/tools.py)
- [headroom/memory/tracker.py](headroom/memory/tracker.py)
- [headroom/storage/sqlite.py](headroom/storage/sqlite.py)
- [tests/fixtures/memory_tool_definitions/anthropic.json](tests/fixtures/memory_tool_definitions/anthropic.json)
- [tests/fixtures/memory_tool_definitions/openai.json](tests/fixtures/memory_tool_definitions/openai.json)
- [tests/test_hnsw_only.py](tests/test_hnsw_only.py)
- [tests/test_local_backend_init_race.py](tests/test_local_backend_init_race.py)
- [tests/test_memory/test_embedder_mps_serialization.py](tests/test_memory/test_embedder_mps_serialization.py)
- [tests/test_memory/test_embedder_thread_cap.py](tests/test_memory/test_embedder_thread_cap.py)
- [tests/test_memory/test_factory_external.py](tests/test_memory/test_factory_external.py)
- [tests/test_memory/test_hierarchical.py](tests/test_memory/test_hierarchical.py)
- [tests/test_memory_auto_tail.py](tests/test_memory_auto_tail.py)
- [tests/test_memory_handler_project_isolation.py](tests/test_memory_handler_project_isolation.py)
- [tests/test_memory_storage_router.py](tests/test_memory_storage_router.py)
- [tests/test_memory_tool_session_sticky.py](tests/test_memory_tool_session_sticky.py)
- [tests/test_memory_tracker.py](tests/test_memory_tracker.py)
- [tests/test_proxy_memory_integration.py](tests/test_proxy_memory_integration.py)
- [tests/test_sqlite_graph_store.py](tests/test_sqlite_graph_store.py)
- [tests/test_sqlite_vector_index.py](tests/test_sqlite_vector_index.py)

</details>



Headroom features a hierarchical, multi-backend memory system designed for storing, indexing, and retrieving memories across different scoping levels and agents. This architecture provides flexible persistence options and cross-agent sharing capabilities through a modular design comprising storage backends, vector and text indices, embedding generators, and a unified factory for orchestrating these components.

## Hierarchical Memory Core

The memory system in Headroom is structured around a hierarchy of scopes: `USER`, `SESSION`, `AGENT`, and `TURN`. Each scope level enables increasingly fine-grained memory filtering and retrieval [headroom/memory/models.py:25-35](). This allows agents to access memories relevant to the entire user, a specific session, an agent instance, or a particular turn within that session [headroom/memory/adapters/sqlite.py:197-208]().

Central to the memory system is the `create_memory_system` factory function defined in `headroom/memory/factory.py`. This asynchronous factory method creates and wires together the core memory subsystems based on a `MemoryConfig` configuration object [headroom/memory/factory.py:66-113](). The key components created are:

- **MemoryStore**: Persistent backing store for `Memory` objects, storing raw content and metadata. Default backend is SQLite-based (`SQLiteMemoryStore`) [headroom/memory/factory.py:128-131]().
- **VectorIndex**: Embedding-based semantic similarity search index. Default preferences favor `SQLiteVectorIndex` (via `sqlite-vec`) for persistence, falling back to HNSW-based in-memory index (`HNSWVectorIndex`) if necessary [headroom/memory/config.py:28-34](), [headroom/memory/adapters/hnsw.py:186-210]().
- **TextIndex**: Full-text keyword search index leveraging FTS5 in SQLite (`FTS5TextIndex`) [headroom/memory/adapters/fts5.py:1-10]().
- **Embedder**: Model adapter producing vector embeddings from text content. Supports multiple backends including local models (`LocalEmbedder`), ONNX-based, OpenAI, and Ollama [headroom/memory/adapters/embedders.py:3-9]().

The factory also manages an embedder cache `_EMBEDDER_CACHE` keyed by `(backend, model)` to ensure single instantiation per process, avoiding redundant model-load costs for potentially heavy sentence-transformers or ONNX models [headroom/memory/factory.py:32-38, 144-182]().

### Context-to-Code Mapping

The following diagram bridges the natural language requirements of memory (storage and search) to the specific code entities in the `headroom.memory` module.

```mermaid
graph TD
    subgraph "Code Entity Space (headroom/memory/)"
        MF["factory.py: create_memory_system()"]
        MC["config.py: MemoryConfig"]
        HM["core.py: HierarchicalMemory"]
        SMS["adapters/sqlite.py: SQLiteMemoryStore"]
        VIDX["adapters/hnsw.py: HNSWVectorIndex"]
        FTS["adapters/fts5.py: FTS5TextIndex"]
        EMB["adapters/embedders.py: LocalEmbedder"]
    end

    subgraph "Natural Language Space"
        UserText["User Query: 'What were the previous build errors?'"]
    end

    UserText --> HM
    MC --> MF
    MF -->|Initializes| HM
    HM -->|Generate Embedding| EMB
    HM -->|Persist Memory| SMS
    HM -->|Index Vector| VIDX
    HM -->|Index Text| FTS
    SMS -.->|Stored in| DB[("headroom_memory.db (SQLite)")]
```

**Sources:** [headroom/memory/factory.py:66-113](), [headroom/memory/models.py:25-35](), [headroom/memory/adapters/sqlite.py:128-131](), [headroom/memory/config.py:28-34]()

---

## Storage and Indexing Backends

The memory system supports multiple backends for storing raw memories, indexing embeddings, and text search. These choices balance latency, persistence, and scalability.

### SQLite, HNSW, and FTS5 Backends

- **SQLiteMemoryStore**: Implements the `MemoryStore` protocol using SQLite. It stores full `Memory` objects with hierarchical scope filtering and supports temporal versioning through supersession chains (`supersedes` and `superseded_by` fields) [headroom/memory/adapters/sqlite.py:47-65, 154-185]().
- **FTS5TextIndex**: Provides keyword full-text search indexing using SQLite's FTS5 extension. It allows for rapid keyword lookups within the memory content [headroom/memory/adapters/fts5.py:1-10]().
- **HNSWVectorIndex**: An approximate nearest neighbor graph using `hnswlib`. It offers fast vector similarity search with cosine distance. Crucially, it supports **bounded memory with LRU eviction**, where low-importance memories are evicted first when `max_entries` is reached [headroom/memory/adapters/hnsw.py:186-210, 83-141]().

### Local Backend and Graph Support

The `LocalBackend` class in `headroom/memory/backends/local.py` aggregates these components into a single interface. It also optionally integrates knowledge graph capabilities [headroom/memory/backends/local.py:69-108]():

- **SQLiteGraphStore**: A persistent graph store backed by SQLite, used when `graph_persist=True`. It stores entities and relationships with a bounded page cache [headroom/memory/backends/local.py:46-49, 134-148]().
- **InMemoryGraphStore**: A volatile in-memory graph useful for ephemeral sessions or testing [headroom/memory/adapters/graph.py:9-10]().

### External and Advanced Backends

Headroom supports external memory extensions via setuptools entry points for `StoreBackend.EXTERNAL`, `VectorBackend.EXTERNAL`, and `TextBackend.EXTERNAL` [headroom/memory/factory.py:41-63](). This enables integration with:
- **Mem0**: A managed memory system providing sophisticated extraction and graph features.
- **Qdrant**: A high-performance hosted vector similarity service.

| Backend Category | Implementation Class(s) | Characteristics | Ideal Use Case |
|------------------|------------------------|-----------------|----------------|
| Memory Storage   | `SQLiteMemoryStore`     | Persistent, local, hierarchical scope, temporal versioning | Default local persistence |
| Text Indexing    | `FTS5TextIndex`         | SQLite FTS5 full-text keyword search | Keyword-based retrieval |
| Vector Indexing  | `SQLiteVectorIndex`, `HNSWVectorIndex` | Persistent (SQLite) or fast approximate (HNSW) with bounded memory | Semantic similarity search |
| Graph Storage    | `SQLiteGraphStore`, `InMemoryGraphStore` | Knowledge graph support (entities/relationships) | Relationship-heavy reasoning |
| External Storage | Entry point plugins    | Cloud-native, scalable, shared backends | Multi-process deployments |

**Sources:** [headroom/memory/adapters/sqlite.py:47-65](), [headroom/memory/adapters/hnsw.py:186-210](), [headroom/memory/backends/local.py:69-108](), [headroom/memory/factory.py:41-63]()

---

## Embedder Adapters

Embedders generate vector representations from text content. Headroom provides several adapters to support different performance and dependency requirements:

- **LocalEmbedder**: Uses `sentence-transformers` (typically `all-MiniLM-L6-v2`). It supports lazy model loading and automatic device detection (CUDA > MPS > CPU). It is thread-safe on MPS via a single-worker executor to prevent command buffer crashes [headroom/memory/adapters/embedders.py:179-210, 48-67]().
- **OnnxLocalEmbedder**: A lightweight alternative using ONNX Runtime, avoiding heavy PyTorch dependencies [headroom/memory/factory.py:188-191]().
- **OpenAIEmbedder / OllamaEmbedder**: API-based adapters for cloud (OpenAI) or local server (Ollama) embedding generation [headroom/memory/adapters/embedders.py:5-6, 193-204]().

### Thread Management
To prevent CPU oversubscription in async environments, `LocalEmbedder` caps intra-op parallelism. It uses a dedicated `ThreadPoolExecutor` where total threads are bounded by `HEADROOM_EMBED_CONCURRENCY x HEADROOM_EMBED_NUM_THREADS` [headroom/memory/adapters/embedders.py:61-71]().

```mermaid
graph LR
    subgraph "MemoryFactory (headroom/memory/factory.py)"
        ECache["_EMBEDDER_CACHE"]
        CMS["create_memory_system()"]
    end

    subgraph "Embedder Adapters (headroom/memory/adapters/embedders.py)"
        LE["LocalEmbedder (sentence-transformers)"]
        OE["OpenAIEmbedder (API)"]
        OL["OllamaEmbedder (Local API)"]
    end

    CMS -->|Checks Cache| ECache
    ECache -->|Instantiates| LE
    ECache -->|Instantiates| OE
    ECache -->|Instantiates| OL
```

**Sources:** [headroom/memory/factory.py:144-182](), [headroom/memory/adapters/embedders.py:48-71, 179-210]()

---

## Cross-Agent Sharing via Proxy

The `BackendRouter` in `headroom/memory/storage_router.py` manages memory isolation across different projects to prevent "memory bleed" [headroom/memory/storage_router.py:1-22]().

### Project Isolation
The `ProjectResolver` identifies the current workspace by checking request signals in priority order:
1. Explicit `x-headroom-project-id` header [headroom/memory/storage_router.py:158-163]().
2. Explicit `x-headroom-cwd` header [headroom/memory/storage_router.py:165-170]().
3. CLI-level project root override [headroom/memory/storage_router.py:172-176]().
4. Parsing the system prompt for `<env>` blocks containing working directory information [headroom/memory/storage_router.py:178-183]().

### Memory Storage Modes
- **PROJECT**: One isolated SQLite DB per resolved project [headroom/memory/storage_router.py:63]().
- **USER**: One DB per user ID, ignoring project boundaries [headroom/memory/storage_router.py:64]().
- **GLOBAL**: A single shared DB for all traffic [headroom/memory/storage_router.py:65]().

```mermaid
sequenceDiagram
    participant Agent as Agent/LLM
    participant Router as BackendRouter
    participant Resolver as ProjectResolver
    participant DB as SQLite Backend

    Agent->>Router: Request (with system prompt/headers)
    Router->>Resolver: resolve(RequestContext)
    Resolver-->>Router: ResolvedScope (project-a)
    Router->>Router: Get/Create LocalBackend for project-a
    Router->>DB: Save/Search in project-a.db
    DB-->>Agent: Project-specific memories
```

**Sources:** [headroom/memory/storage_router.py:1-22, 60-66, 140-186, 98-137]()

---

# Page: Traffic Learner & headroom learn

# Traffic Learner & headroom learn

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/cli/learn.py](headroom/cli/learn.py)
- [headroom/learn/__init__.py](headroom/learn/__init__.py)
- [headroom/learn/_shared.py](headroom/learn/_shared.py)
- [headroom/learn/analyzer.py](headroom/learn/analyzer.py)
- [headroom/learn/base.py](headroom/learn/base.py)
- [headroom/learn/models.py](headroom/learn/models.py)
- [headroom/learn/plugins/__init__.py](headroom/learn/plugins/__init__.py)
- [headroom/learn/plugins/claude.py](headroom/learn/plugins/claude.py)
- [headroom/learn/plugins/codex.py](headroom/learn/plugins/codex.py)
- [headroom/learn/plugins/gemini.py](headroom/learn/plugins/gemini.py)
- [headroom/learn/registry.py](headroom/learn/registry.py)
- [headroom/learn/scanner.py](headroom/learn/scanner.py)
- [headroom/learn/writer.py](headroom/learn/writer.py)
- [headroom/memory/sync_adapters/claude_code.py](headroom/memory/sync_adapters/claude_code.py)
- [headroom/memory/sync_adapters/codex_agent.py](headroom/memory/sync_adapters/codex_agent.py)
- [headroom/memory/traffic_learner.py](headroom/memory/traffic_learner.py)
- [headroom/memory/writers/base.py](headroom/memory/writers/base.py)
- [headroom/memory/writers/claude_writer.py](headroom/memory/writers/claude_writer.py)
- [headroom/memory/writers/cursor_writer.py](headroom/memory/writers/cursor_writer.py)
- [tests/test_cli_learn.py](tests/test_cli_learn.py)
- [tests/test_learn/test_analyzer.py](tests/test_learn/test_analyzer.py)
- [tests/test_learn/test_claude_config_dir.py](tests/test_learn/test_claude_config_dir.py)
- [tests/test_learn/test_integration.py](tests/test_learn/test_integration.py)
- [tests/test_learn/test_plugin_encoding.py](tests/test_learn/test_plugin_encoding.py)
- [tests/test_learn/test_scanner.py](tests/test_learn/test_scanner.py)
- [tests/test_learn/test_subagent_scanning.py](tests/test_learn/test_subagent_scanning.py)
- [tests/test_learn/test_writer.py](tests/test_learn/test_writer.py)
- [tests/test_memory/test_budget.py](tests/test_memory/test_budget.py)
- [tests/test_memory/test_learn_flag.py](tests/test_memory/test_learn_flag.py)
- [tests/test_memory/test_traffic_learner.py](tests/test_memory/test_traffic_learner.py)
- [tests/test_memory/test_writers.py](tests/test_memory/test_writers.py)

</details>



Headroom provides a dual-layer learning system designed to optimize LLM context and prevent recurring tool failures. This system consists of the **Traffic Learner**, which extracts patterns in real-time from proxy traffic, and **headroom learn**, an offline CLI tool that performs deep batch analysis of coding agent session histories using an LLM.

---

## Traffic Learner (Real-time Extraction)

The `TrafficLearner` is a zero-latency background process integrated into the Headroom Proxy pipeline. It extracts "memories" by observing the sequence of tool calls and user interactions **without any additional LLM calls**. This rule-based engine analyzes proxy traffic for patterns related to error recovery, environment, user preferences, and architectural decisions [headroom/memory/traffic_learner.py:1-17]().

### Extraction Categories

The extracted patterns are classified into four main categories, supporting multiple coding agent types:

| Category          | Description                                                                | Enum              |
|-------------------|----------------------------------------------------------------------------|-------------------|
| `ERROR_RECOVERY`  | Tool failure followed by a successful retry, capturing error-fix patterns  | `"error_recovery"` |
| `ENVIRONMENT`      | Stable environment facts such as working commands, paths, and tool avail.  | `"environment"`    |
| `PREFERENCE`       | Repeated usage patterns and user correction signals                        | `"preference"`     |
| `ARCHITECTURE`     | File structures, dependency usage, and coding conventions                  | `"architecture"`   |

Supported agents are enumerated by `AgentType` with built-in support for `claude`, `cursor`, `codex`, `aider`, and `gemini`, among others [headroom/memory/traffic_learner.py:70-87]().

### Core Data Model: ExtractedPattern

Patterns are instances of `ExtractedPattern`, a dataclass capturing:

- `category`: `PatternCategory` enum [headroom/memory/traffic_learner.py:99]().
- `content`: Human-readable string summary [headroom/memory/traffic_learner.py:100]().
- `importance`: Relevance score (0.0 to 1.0) [headroom/memory/traffic_learner.py:101]().
- `evidence_count`: Number of times observed (used to promote persistence) [headroom/memory/traffic_learner.py:102]().
- `content_hash`: A stable SHA256 hash for deduplication computed from normalized content [headroom/memory/traffic_learner.py:105-112]().

The `content_hash` includes normalization that collapses minor differences, especially for `ERROR_RECOVERY` patterns involving `Read` or `Bash` tools. For example, `_normalize_bash_for_hash` strips volatile suffixes like paging (`| head`) and redirections (`2>&1`) so near-duplicate patterns unify under one key [headroom/memory/traffic_learner.py:115-160]().

### Pattern Extraction Logic & Error Classification

- The learner applies pre-defined error category regex patterns in `_ERROR_PATTERNS` such as `file_not_found`, `command_not_found`, `module_not_found`, etc., to classify error messages emitted by tool calls [headroom/memory/traffic_learner.py:166-180]().
- It employs heuristics to identify related retry commands and paths. `_paths_related_as_typo` uses Levenshtein distance to detect if a failed path was likely a typo for a subsequent successful one [headroom/memory/traffic_learner.py:440-465]().
- `_drop_contradictions` filters inverse recovery pairs to ensure only the most robust rules are kept [headroom/memory/traffic_learner.py:488-510]().

### Usage & Data Flow

The common usage pattern involves instantiating `TrafficLearner` with a memory backend and asynchronously invoking its hooks on proxy messages:

```python
learner = TrafficLearner(memory_backend)
await learner.on_request(messages, agent_type="claude")
await learner.on_response(response, messages, agent_type="claude")
```
[headroom/memory/traffic_learner.py:11-13]()

The learner processes patterns in the background and employs a debounced flush worker (`FLUSH_DEBOUNCE_SECONDS = 10.0`) to avoid excessive file writes to `CLAUDE.md` or `MEMORY.md` [headroom/memory/traffic_learner.py:15-16](), [headroom/memory/traffic_learner.py:44]().

### Real-time Pattern Extraction Flow

```mermaid
sequenceDiagram
    participant Proxy as "Proxy Pipeline"
    participant Learner as "TrafficLearner"
    participant DB as "SQLite Backend"
    participant Writer as "Agent Writer (e.g. ClaudeCodeWriter)"

    Proxy->>Learner: "on_request(messages, agent_type)"
    Proxy->>Learner: "on_response(response, messages, agent_type)"
    Note over Learner: "_classify_error() & _refine_error_recovery()"
    Learner->>DB: "Persist patterns via _load_persisted_patterns_from_sqlite()"
    loop "Flush Debounce Worker (every ~10s)"
        Learner->>Writer: "flush_to_file()"
        Note over Writer: "Update CLAUDE.md / MEMORY.md"
    end
```
Sources: [headroom/memory/traffic_learner.py:11-16](), [headroom/memory/traffic_learner.py:183-195](), [headroom/memory/traffic_learner.py:512-535]().

---

## headroom learn (Offline CLI Batch Analysis)

The `headroom learn` CLI is an offline batch analysis tool designed for deeper "failure pattern mining" across conversation logs. It uses LLMs to semantically analyze historical failures and generate actionable **recommendations** [headroom/cli/learn.py:143-161](), [headroom/learn/analyzer.py:1-13]().

### Architecture: Scanner & Plugin System

Headroom employs a pluggable `LearnPlugin` architecture. Each plugin implements a `ConversationScanner` to read logs from specific agent directories [headroom/learn/base.py:14-25]().

| Plugin            | Data Source                          | Format / Location                              |
|-------------------|------------------------------------|-----------------------------------------------|
| `ClaudeCodePlugin`| `~/.claude/projects/*.jsonl`       | JSONL logs with tool_use/tool_result [headroom/learn/plugins/claude.py:3-33]() |
| `CodexPlugin`     | `~/.codex/sessions/`               | JSON/JSONL conversation logs [headroom/learn/plugins/codex.py:1-10]() |
| `GeminiPlugin`    | `~/.gemini/`                       | CLI command output logs [headroom/learn/plugins/gemini.py:1-10]() |

### Analysis Pipeline

1. **Project Discovery**: `discover_projects()` scans agent directories to find project roots and associated context files [headroom/learn/plugins/claude.py:61-107]().
2. **Session Scanning**: `scan_project()` reads conversation files, extracting `ToolCall` and `SessionEvent` data [headroom/learn/plugins/claude.py:109-147]().
3. **Digest Building**: `_build_digest()` creates a compact text representation of sessions, including **Prior Learned Patterns** extracted from existing marker blocks to allow incremental learning [headroom/learn/analyzer.py:163-188](), [headroom/learn/writer.py:114-123]().
4. **LLM Analysis**: `_call_llm()` sends the digest to a model (auto-detected or specified via `--model`). If no API key is found, it can use local CLI backends like `claude-cli` or `gemini-cli` [headroom/learn/analyzer.py:52-63](), [headroom/learn/analyzer.py:170-180]().
5. **Recommendation Generation**: The LLM output is parsed into `Recommendation` objects targeting either the `CONTEXT_FILE` (e.g., `CLAUDE.md`) or `MEMORY.md` [headroom/learn/models.py:30-38]().

### CLI Components to Code Entities

```mermaid
graph TD
    subgraph "CLI_Space [headroom/cli/learn.py]"
        Command["learn command"] --> Registry["auto_detect_plugins()"]
    end

    subgraph "Analysis_Space [headroom/learn/analyzer.py]"
        Registry --> Plugin["ClaudeCodePlugin"]
        Plugin --> Scanner["ClaudeCodeScanner"]
        Scanner --> Analyzer["SessionAnalyzer"]
        Analyzer --> LLM["_call_llm()"]
    end

    subgraph "Writer_Space [headroom/learn/writer.py]"
        LLM --> Parser["_parse_llm_response()"]
        Parser --> Writer["ClaudeCodeWriter"]
        Writer --> File["CLAUDE.md / MEMORY.md"]
    end
```
Sources: [headroom/cli/learn.py:164-212](), [headroom/learn/analyzer.py:141-181](), [headroom/learn/plugins/claude.py:27-58]().

---

## Agent-Specific Writers

Writers handle the persistent storage of learned patterns into agent-specific context files using standardized marker blocks [headroom/learn/writer.py:1-5]().

### Marker Blocks
Writers embed content within delimiters to isolate Headroom-managed sections from manual edits:
- Start: `<!-- headroom:learn:start -->`
- End: `<!-- headroom:learn:end -->`
[headroom/learn/writer.py:21-27]()

### Merging Logic
Writing is additive and authoritative. `_merge_recommendations` ensures that:
1. New recommendations replace prior ones with the same section heading.
2. Prior sections not re-surfaced in the current run are carried forward to prevent data loss [headroom/learn/writer.py:162-181]().

### Supported Writers

| Writer Class | Target Files | Logic |
| :--- | :--- | :--- |
| `ClaudeCodeWriter` | `CLAUDE.md`, `MEMORY.md` | Uses `_merge_into_file` to update project and session context [headroom/learn/writer.py:184-193](). |
| `CodexMemoryWriter` | `AGENTS.md` | Manages Codex-specific agent instructions [headroom/learn/plugins/codex.py:25](). |
| `CursorMemoryWriter`| `.cursorrules` | Injects rules directly into Cursor's configuration [headroom/memory/writers/cursor_writer.py:1-10](). |

### Writing Workflow Diagram

```mermaid
graph LR
    R["Recommendation List"] --> M["_merge_into_file()"]
    F["Existing File Content"] -- "extract_marker_block()" --> P["Prior Recommendations"]
    P --> M
    M -- "replaces _MARKER_PATTERN" --> F
```
Sources: [headroom/learn/writer.py:24-27](), [headroom/learn/writer.py:114-123](), [headroom/learn/writer.py:184-193]().

---

# Sources
- [headroom/memory/traffic_learner.py:1-160]()
- [headroom/memory/traffic_learner.py:166-180]()
- [headroom/memory/traffic_learner.py:440-535]()
- [headroom/cli/learn.py:60-212]()
- [headroom/learn/analyzer.py:1-188]()
- [headroom/learn/writer.py:1-212]()
- [headroom/learn/plugins/claude.py:1-178]()
- [headroom/learn/models.py:27-38]()
- [headroom/learn/base.py:14-25]()
- [headroom/learn/plugins/codex.py:1-25]()
- [headroom/learn/plugins/gemini.py:1-10]()

---

# Page: SharedContext & Multi-Agent Workflows

# SharedContext & Multi-Agent Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/memory/storage_router.py](headroom/memory/storage_router.py)
- [headroom/memory/tools.py](headroom/memory/tools.py)
- [headroom/proxy/memory_handler.py](headroom/proxy/memory_handler.py)
- [tests/_skip_helpers.py](tests/_skip_helpers.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/memory_tool_definitions/anthropic.json](tests/fixtures/memory_tool_definitions/anthropic.json)
- [tests/fixtures/memory_tool_definitions/openai.json](tests/fixtures/memory_tool_definitions/openai.json)
- [tests/test_memory/conftest.py](tests/test_memory/conftest.py)
- [tests/test_memory/test_skip_helpers.py](tests/test_memory/test_skip_helpers.py)
- [tests/test_memory_auto_tail.py](tests/test_memory_auto_tail.py)
- [tests/test_memory_bridge.py](tests/test_memory_bridge.py)
- [tests/test_memory_handler_concurrent_init.py](tests/test_memory_handler_concurrent_init.py)
- [tests/test_memory_handler_project_isolation.py](tests/test_memory_handler_project_isolation.py)
- [tests/test_memory_storage_router.py](tests/test_memory_storage_router.py)
- [tests/test_memory_tool_session_sticky.py](tests/test_memory_tool_session_sticky.py)
- [tests/test_proxy_memory_integration.py](tests/test_proxy_memory_integration.py)
- [tests/test_proxy_warmup.py](tests/test_proxy_warmup.py)

</details>



Headroom provides a specialized **SharedContext** system designed for multi-agent orchestration. In complex workflows where multiple agents hand off tasks, context window saturation occurs rapidly as each agent inherits the conversation history of its predecessors. SharedContext solves this by providing a compressed, persistent memory layer that agents can `put` into and `get` from, ensuring that inter-agent context passing is token-efficient and semantically dense.

## SharedContext Overview

The SharedContext system operates as a cross-agent memory bus. Instead of passing raw, uncompressed message histories between agents, workflows use a "Compress-Cache-Retrieve" (CCR) pattern. This allows an agent to offload large context blocks (like tool outputs or logs) into a shared store and pass only a lightweight reference to the next agent.

### Data Flow and Orchestration

The following diagram illustrates the flow of context between two agents using the SharedContext API.

**Multi-Agent Context Handoff Flow**
```mermaid
sequenceDiagram
    participant A1 as "Agent_1 (Producer)"
    participant SC as "SharedContext (Storage)"
    participant TP as "TransformPipeline"
    participant A2 as "Agent_2 (Consumer)"

    A1->>TP: "apply(large_context)"
    Note over TP: "[headroom/transforms/pipeline.py:175-180]()"
    TP->>TP: "compress(SmartCrusher/Kompress)"
    TP-->>A1: "CompressResult (with ccr_hashes)"
    
    A1->>SC: "put(key, context_metadata)"
    Note over SC: "[sdk/typescript/src/client.ts:232-240]()"
    
    A2->>SC: "get(key)"
    SC-->>A2: "compressed_context + ccr_markers"
    
    A2->>A2: "prompt(context_reference)"
```
Sources: [headroom/transforms/pipeline.py:175-180](), [sdk/typescript/src/client.ts:232-240]()

## Hierarchical Memory & Agent Sharing

In addition to ephemeral context passing, Headroom implements a persistent **Hierarchical Memory** system that allows agents to share long-term insights, preferences, and facts. This system uses a multi-backend approach to ensure agents can recall relevant information from past sessions or other agents in the same workflow.

### Memory System Components
The memory system is managed via the `MemoryHandler` [headroom/proxy/memory_handler.py:166-178]() and supports several backends:
*   **Storage:** `LocalBackend` for persistent memory records using SQLite [headroom/proxy/memory_handler.py:187-190]().
*   **Vector Search:** HNSW for semantic similarity [headroom/proxy/memory_handler.py:35-43]().
*   **Embedders:** Initialized during proxy startup with a dedicated warmup slot [headroom/proxy/warmup.py:97-98]().

**Memory Entity & Code Association**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'What language do I prefer?'"]
        Fact["'User prefers Python'"]
    end

    subgraph "Code Entity Space"
        MH["MemoryHandler [headroom/proxy/memory_handler.py]"]
        MS["memory_save (Tool) [headroom/proxy/memory_handler.py:75]"]
        MQ["memory_search (Tool) [headroom/proxy/memory_handler.py:76]"]
        BR["BackendRouter [headroom/memory/storage_router.py]"]
        LB["LocalBackend [headroom/memory/backends/local.py]"]
    end

    UserQuery --> MQ
    Fact --> MS
    MS --> MH
    MQ --> MH
    MH --> BR
    BR --> LB
```
Sources: [headroom/proxy/memory_handler.py:73-80](), [headroom/proxy/memory_handler.py:166-178](), [headroom/memory/storage_router.py:140-141](), [headroom/memory/backends/local.py:37-37]()

## The put/get API

The SharedContext functionality is exposed primarily through the `HeadroomClient` in the TypeScript SDK and the `MemoryHandler` in Python. It leverages the underlying storage to manage the persistence and retrieval of memories.

### Key API Entities

| Entity | Role | Implementation |
| :--- | :--- | :--- |
| `memory_save` | Stores a memory with importance and facts. | [tests/fixtures/memory_tool_definitions/anthropic.json:5-114]() |
| `memory_search` | Retrieves context by semantic search. | [tests/fixtures/memory_tool_definitions/anthropic.json:116-140]() |
| `MemoryConfig` | Configures backends, paths, and injection modes. | [headroom/proxy/memory_handler.py:119-164]() |
| `MemoryMode` | Defines injection strategies (e.g., `AUTO_TAIL`). | [headroom/proxy/memory_handler.py:53-70]() |

### Implementation Detail: AutoTail Injection
In multi-agent coding workflows, the `AUTO_TAIL` mode ensures that retrieved memories are appended only to the **latest user message tail** [tests/test_memory_auto_tail.py:5-8](). This preserves the "cache-hot" system prompt and tool definitions, ensuring high prompt cache hit rates even as agents recall context [tests/test_memory_auto_tail.py:15-18]().

Sources: [headroom/proxy/memory_handler.py:53-70](), [tests/test_memory_auto_tail.py:1-25](), [headroom/proxy/memory_handler.py:119-164]()

## Compression Pipeline Integration

Multi-agent workflows typically utilize the `TransformPipeline` to ensure that context passed between agents is optimized. During proxy startup, a `WarmupRegistry` [headroom/proxy/warmup.py:21-22]() is used to eager-load compressors like `SmartCrusher` [headroom/proxy/warmup.py:68-68]() to minimize latency during the first inter-agent handoff.

**Context Routing Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Agent Messages"]
    end

    subgraph "Code Entity Space"
        TP["TransformPipeline [headroom/transforms/pipeline.py]"]
        WR["WarmupRegistry [headroom/proxy/warmup.py]"]
        MH["MemoryHandler [headroom/proxy/memory_handler.py]"]
    end

    Input --> TP
    WR -- "eager_load" --> TP
    TP -- "compressed_output" --> MH
```
Sources: [headroom/proxy/warmup.py:107-128](), [headroom/proxy/memory_handler.py:166-178]()

## Multi-Agent Orchestration Patterns

### Pattern 1: Tool-Based Memory Interaction
Agents use the `memory_search` and `memory_save` tools to interact with the shared context explicitly when `MemoryMode.TOOL` is active [headroom/proxy/memory_handler.py:60-66](). This makes memory opt-in and visible to the model.

### Pattern 2: Project-Scoped Memory Isolation
The `BackendRouter` [headroom/memory/storage_router.py:98-138]() provides per-project memory isolation, preventing "memory bleed" across different coding projects. This is crucial for multi-agent systems working on distinct codebases. The `ProjectResolver` [headroom/memory/storage_router.py:140-141]() determines the project scope based on request headers (`x-headroom-project-id`, `x-headroom-cwd`), CLI overrides, or by parsing the system prompt for working directory information [headroom/memory/storage_router.py:158-183]().

**Project Resolution Flow**
```mermaid
graph TD
    subgraph "Request Context"
        ReqHeaders["Request Headers"]
        SysPrompt["System Prompt"]
        CLIOvr["CLI Override"]
    end

    subgraph "Memory System"
        PR["ProjectResolver [headroom/memory/storage_router.py]"]
        BR["BackendRouter [headroom/memory/storage_router.py]"]
        LB["LocalBackend [headroom/memory/backends/local.py]"]
    end

    ReqHeaders -- "x-headroom-project-id" --> PR
    ReqHeaders -- "x-headroom-cwd" --> PR
    CLIOvr -- "project_root_override" --> PR
    SysPrompt -- "extract_cwd_from_system_prompt" --> PR

    PR -- "ResolvedScope" --> BR
    BR -- "backend_for(RequestContext)" --> LB
```
Sources: [headroom/memory/storage_router.py:140-141](), [headroom/memory/storage_router.py:158-183](), [headroom/memory/storage_router.py:18-21](), [headroom/memory/backends/local.py:37-37]()

### Pattern 3: User Isolation in Proxy
When running via the Headroom Proxy, agents specify a `x-headroom-user-id` header to access their specific shared memory pool [tests/test_proxy_memory_integration.py:111-121](). If missing, the proxy defaults to a `"default"` user to simplify developer experience [tests/test_proxy_memory_integration.py:90-110]().

### Pattern 4: Concurrency-Safe Initialization
The `MemoryHandler` uses a singleflight pattern via `asyncio.Lock` to ensure that concurrent requests triggering the first backend initialization do not result in redundant loads [tests/test_memory_handler_concurrent_init.py:1-10](). If initialization exceeds `STARTUP_INIT_TIMEOUT_SECONDS` (30s), the system fails-open, logging an error but allowing the request to proceed without memory [headroom/proxy/memory_handler.py:91-95]().

Sources: [headroom/proxy/memory_handler.py:91-95](), [tests/test_memory_handler_concurrent_init.py:1-10](), [tests/test_proxy_memory_integration.py:87-110]()

---

# Page: OpenClaw Plugin

# OpenClaw Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [plugins/openclaw/README.md](plugins/openclaw/README.md)
- [plugins/openclaw/openclaw.plugin.json](plugins/openclaw/openclaw.plugin.json)
- [plugins/openclaw/package-lock.json](plugins/openclaw/package-lock.json)
- [plugins/openclaw/package.json](plugins/openclaw/package.json)
- [plugins/openclaw/src/convert.ts](plugins/openclaw/src/convert.ts)
- [plugins/openclaw/src/engine.ts](plugins/openclaw/src/engine.ts)
- [plugins/openclaw/src/gateway-config.ts](plugins/openclaw/src/gateway-config.ts)
- [plugins/openclaw/src/index.ts](plugins/openclaw/src/index.ts)
- [plugins/openclaw/src/plugin/index.ts](plugins/openclaw/src/plugin/index.ts)
- [plugins/openclaw/src/proxy-manager.ts](plugins/openclaw/src/proxy-manager.ts)
- [plugins/openclaw/src/tools/headroom-retrieve.ts](plugins/openclaw/src/tools/headroom-retrieve.ts)
- [plugins/openclaw/test/convert.test.ts](plugins/openclaw/test/convert.test.ts)
- [plugins/openclaw/test/engine-normalization.test.ts](plugins/openclaw/test/engine-normalization.test.ts)
- [plugins/openclaw/test/engine.test.ts](plugins/openclaw/test/engine.test.ts)
- [plugins/openclaw/test/gateway-config.test.ts](plugins/openclaw/test/gateway-config.test.ts)
- [plugins/openclaw/test/plugin-runtime-routing.test.ts](plugins/openclaw/test/plugin-runtime-routing.test.ts)
- [plugins/openclaw/test/proxy-manager.test.ts](plugins/openclaw/test/proxy-manager.test.ts)
- [plugins/openclaw/tsconfig.json](plugins/openclaw/tsconfig.json)
- [sdk/typescript/package-lock.json](sdk/typescript/package-lock.json)
- [sdk/typescript/package.json](sdk/typescript/package.json)

</details>



The `@headroom-ai/openclaw` TypeScript plugin integrates Headroom's context optimization capabilities directly into the [OpenClaw](https://github.com/openclaw/openclaw) agent framework. It serves as a specialized `ContextEngine` that compresses tool outputs, source code, and structured data by 70-90% without requiring additional LLM calls [plugins/openclaw/README.md:1-3]().

The plugin operates by intercepting OpenClaw's context assembly process, routing it through a Headroom proxy (local or remote), and applying algorithmic compression strategies like **SmartCrusher** and **CCR** (Compress-Cache-Retrieve) [plugins/openclaw/src/engine.ts:145-155]().

### Plugin Integration Overview

The plugin registers two primary components within the OpenClaw environment:
1.  **HeadroomContextEngine**: A `context-engine` implementation that manages the lifecycle of message assembly and compaction [plugins/openclaw/src/engine.ts:18-24]().
2.  **CCR Retrieval Tool**: An automatically registered tool that allows agents to retrieve the original, uncompressed content of any message via its unique hash [plugins/openclaw/src/plugin/index.ts:128-133]().

### System Component Architecture

The following diagram illustrates how the OpenClaw plugin bridges the agent framework's message space with the Headroom optimization pipeline.

**Diagram: OpenClaw to Headroom Integration Flow**
```mermaid
graph TD
    subgraph "OpenClaw_Space"
        A["OpenClaw_Agent"] -- "Assembles Context" --> B["HeadroomContextEngine"]
        B -- "agentToOpenAI()" --> C["OpenAI_Message_Format"]
    end

    subgraph "Headroom_Code_Space"
        C -- "compress()" --> D["TransformPipeline"]
        D -- "SmartCrusher / CCR" --> E["Optimization_Engine"]
        E -- "openAIToAgent()" --> F["Compressed_AgentMessages"]
    end

    F -- "Returns Context" --> A
    A -- "headroom_retrieve(hash)" --> G["headroom_retrieve_tool"]
    G -- "fetch(/v1/retrieve)" --> E
```
**Sources:** [plugins/openclaw/src/engine.ts:78-92](), [plugins/openclaw/src/convert.ts:1-20](), [plugins/openclaw/src/plugin/index.ts:128-133]()

---

## Installation & Setup

The plugin can be installed using the OpenClaw CLI. Because it possesses the capability to launch a local proxy subprocess, it requires the `--dangerously-force-unsafe-install` flag [plugins/openclaw/README.md:13-20]().

```bash
# Recommended one-command setup
headroom wrap openclaw

# Manual installation
pip install "headroom-ai[proxy]"
openclaw plugins install --dangerously-force-unsafe-install headroom-ai/openclaw
```

### Configuration
Configuration is managed via the `openclaw.json` config file under the `plugins.entries.headroom` key [plugins/openclaw/README.md:58-74]().

| Property | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `enabled` | `boolean` | `true` | Enables or disables the plugin. |
| `proxyUrl` | `string` | `undefined` | URL of the Headroom proxy. If omitted, auto-detects on localhost. |
| `proxyPort` | `number` | `8787` | Port for local auto-detection/auto-start. |
| `autoStart` | `boolean` | `false` | Whether to launch a local `headroom proxy` if none is detected. |
| `gatewayProviderIds` | `string[]` | `[]` | List of provider IDs to route through the proxy in memory. |

**Sources:** [plugins/openclaw/openclaw.plugin.json:34-84](), [plugins/openclaw/src/gateway-config.ts:3-14]()

---

## Core Components

### [Plugin Architecture & Context Engine](#9.1)
The `HeadroomContextEngine` implements the standard OpenClaw `ContextEngine` interface [plugins/openclaw/src/engine.ts:18-24](). It handles the `assemble()` hook, which is the core entry point for context optimization. During assembly, it converts OpenClaw's internal `AgentMessage` format to OpenAI format using `agentToOpenAI`, calls the `compress()` utility from the `headroom-ai` SDK, and then converts the results back using `openAIToAgent` [plugins/openclaw/src/engine.ts:78-120]().

For more details on message conversion and the assembly lifecycle, see [Plugin Architecture & Context Engine](#9.1).

### [ProxyManager & Gateway Routing](#9.2)
The `ProxyManager` is responsible for ensuring a Headroom proxy is available [plugins/openclaw/src/proxy-manager.ts:60-68](). It follows a "probe-then-launch" sequence:
1.  **Probe**: Checks if a proxy is already running at the configured `proxyUrl` or default local candidates [plugins/openclaw/src/proxy-manager.ts:87-95]().
2.  **Launch**: If `autoStart` is enabled and the URL is local, it attempts to launch the proxy using a prioritized list of launchers (PATH, local npm, global npm, or Python) [plugins/openclaw/src/proxy-manager.ts:180-205]().

Additionally, the plugin performs **In-Memory Gateway Routing**. It rewrites the `baseUrl` of specified providers (like `openai-codex` or `anthropic`) to point to the Headroom proxy origin while preserving protocol-specific path segments (e.g., `/v1`, `/backend-api`) [plugins/openclaw/src/gateway-config.ts:123-143]().

For details on the launcher detection order and URL rewriting logic, see [ProxyManager & Gateway Routing](#9.2).

---

## Runtime Proxy Discovery

The following diagram details the internal logic of `ProxyManager` when attempting to resolve a functional Headroom backend.

**Diagram: Proxy Discovery & Lifecycle**
```mermaid
graph TD
    Start["ProxyManager.start()"] --> Probe["probeHeadroomProxy(url)"]
    Probe -- "Success" --> Ready["Set_proxyUrl"]
    Probe -- "Fail_&_Local" --> AutoStart["startHeadroomProxy()"]
    
    subgraph "Launcher_Search_Order"
        AutoStart --> L1["PATH_headroom"]
        L1 -- "Missing" --> L2["Local_npm_bin"]
        L2 -- "Missing" --> L3["Global_npm_bin"]
        L3 -- "Missing" --> L4["Python_module_headroom"]
    end

    L1 & L2 & L3 & L4 -- "spawn()" --> Wait["waitForHeadroomProxy()"]
    Wait --> Ready
    
    subgraph "In-Memory_Routing"
        Ready --> Route["applyGatewayProviderBaseUrlsInPlace()"]
        Route --> Update["Update_api.config"]
    end
```
**Sources:** [plugins/openclaw/src/proxy-manager.ts:72-139](), [plugins/openclaw/src/proxy-manager.ts:180-205](), [plugins/openclaw/src/gateway-config.ts:67-121]()

---

# Page: Plugin Architecture & Context Engine

# Plugin Architecture & Context Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [crates/headroom-core/src/transforms/live_zone.rs](crates/headroom-core/src/transforms/live_zone.rs)
- [crates/headroom-core/src/transforms/mod.rs](crates/headroom-core/src/transforms/mod.rs)
- [crates/headroom-py/src/lib.rs](crates/headroom-py/src/lib.rs)
- [plugins/headroom-agent-hooks/.claude-plugin/plugin.json](plugins/headroom-agent-hooks/.claude-plugin/plugin.json)
- [plugins/headroom-agent-hooks/.github/plugin/plugin.json](plugins/headroom-agent-hooks/.github/plugin/plugin.json)
- [plugins/openclaw/README.md](plugins/openclaw/README.md)
- [plugins/openclaw/openclaw.plugin.json](plugins/openclaw/openclaw.plugin.json)
- [plugins/openclaw/src/convert.ts](plugins/openclaw/src/convert.ts)
- [plugins/openclaw/src/engine.ts](plugins/openclaw/src/engine.ts)
- [plugins/openclaw/src/gateway-config.ts](plugins/openclaw/src/gateway-config.ts)
- [plugins/openclaw/src/index.ts](plugins/openclaw/src/index.ts)
- [plugins/openclaw/src/plugin/index.ts](plugins/openclaw/src/plugin/index.ts)
- [plugins/openclaw/src/proxy-manager.ts](plugins/openclaw/src/proxy-manager.ts)
- [plugins/openclaw/test/convert.test.ts](plugins/openclaw/test/convert.test.ts)
- [plugins/openclaw/test/engine-normalization.test.ts](plugins/openclaw/test/engine-normalization.test.ts)
- [plugins/openclaw/test/engine.test.ts](plugins/openclaw/test/engine.test.ts)
- [plugins/openclaw/test/gateway-config.test.ts](plugins/openclaw/test/gateway-config.test.ts)
- [plugins/openclaw/test/plugin-runtime-routing.test.ts](plugins/openclaw/test/plugin-runtime-routing.test.ts)
- [plugins/openclaw/test/proxy-manager.test.ts](plugins/openclaw/test/proxy-manager.test.ts)

</details>



The Headroom OpenClaw plugin provides a high-performance context optimization layer for the [OpenClaw](https://github.com/openclaw/openclaw) agent framework. It implements the `ContextEngine` interface to provide algorithmic compression (70-90% savings) for tool outputs, logs, and code without requiring additional LLM calls [plugins/openclaw/README.md:1-4]().

## HeadroomContextEngine Architecture

The `HeadroomContextEngine` is the core class implementing the OpenClaw `ContextEngine` interface. It acts as a bridge between OpenClaw's internal message representation and the Headroom compression pipeline [plugins/openclaw/src/engine.ts:18-24]().

### Context Lifecycle & Hooks

The engine manages context through four primary lifecycle methods:

1.  **`bootstrap`**: Initializes the engine and schedules the asynchronous startup of the Headroom proxy if enabled [plugins/openclaw/src/engine.ts:47-58]().
2.  **`assemble`**: The primary hook called before every LLM request. It converts OpenClaw messages to OpenAI format, sends them to the proxy for compression, and converts the results back [plugins/openclaw/src/engine.ts:82-143]().
3.  **`compact`**: Triggered when context exceeds limits. In Headroom, this is handled during the next `assemble` call via the `tokenBudget` parameter, utilizing SmartCrusher and RollingWindow strategies [plugins/openclaw/src/engine.ts:156-193]().
4.  **`dispose`**: Shuts down the `ProxyManager` and cleans up listeners [plugins/openclaw/src/engine.ts:220-223]().

### Message Conversion Logic

Because OpenClaw uses an internal `AgentMessage` format, the plugin performs bidirectional conversion to interact with the Headroom Proxy's OpenAI-compatible API:

| Direction | Function | Purpose |
| :--- | :--- | :--- |
| **Outbound** | `agentToOpenAI` | Maps OpenClaw roles and content (including tool calls/results) to OpenAI Chat Completion format [plugins/openclaw/src/convert.ts:29-150](). |
| **Inbound** | `openAIToAgent` | Reconstructs OpenClaw messages from the compressed OpenAI-formatted response [plugins/openclaw/src/convert.ts:155-250](). |

Sources: [plugins/openclaw/src/engine.ts:18-223](), [plugins/openclaw/src/convert.ts:29-250]()

## Context Compression Flow

The following diagram illustrates how the `HeadroomContextEngine` bridges the "Natural Language Space" (Agent Context) to the "Code Entity Space" (Compression Engine).

### System Data Flow: OpenClaw to Headroom Core

```mermaid
graph TD
    subgraph "OpenClaw_Space"
        OC_SESSION["Session_Context"]
        OC_MSG["AgentMessage[]"]
    end

    subgraph "Plugin_Entity_Space_(src/engine.ts)"
        HCE["HeadroomContextEngine.assemble()"]
        CONV_OUT["agentToOpenAI()"]
        CONV_IN["openAIToAgent()"]
    end

    subgraph "Headroom_Proxy_Space"
        HP["headroom_proxy"]
        LCZ["live_zone.rs"]
        SC["SmartCrusher_(Rust_Core)"]
        CS["CcrStore"]
    end

    OC_SESSION -->|Trigger| HCE
    OC_MSG --> HCE
    HCE -->|Map| CONV_OUT
    CONV_OUT -->|POST_/v1/chat/completions| HP
    HP --> LCZ
    LCZ --> SC
    SC -->|Cache_Original| CS
    HP -->|Compressed_OpenAI_JSON| CONV_IN
    CONV_IN -->|Reconstructed_AgentMessage[]| OC_SESSION
```

Sources: [plugins/openclaw/src/engine.ts:82-143](), [plugins/openclaw/src/convert.ts:29-250](), [crates/headroom-core/src/transforms/live_zone.rs:5-10]()

## CCR & System Prompt Injection

When Headroom compresses content significantly, it utilizes the **Compress-Cache-Retrieve (CCR)** system. The `HeadroomContextEngine` injects a specific marker into the `systemPromptAddition` field of the assembly result [plugins/openclaw/src/engine.ts:133-137]().

### CCR Mechanism
- **Marker Injection**: The engine adds a prompt: `[Context compressed by Headroom: X tokens saved. Use headroom_retrieve with the hash to get full details.]` [plugins/openclaw/src/engine.ts:135]().
- **Tool Registration**: The plugin automatically registers the `headroom_retrieve` tool via `api.registerTool` [plugins/openclaw/src/plugin/index.ts:129-133]().
- **Retrieval**: If the LLM needs the original data, it calls the `headroom_retrieve` tool, which queries the proxy's `/v1/retrieve` endpoint using the hash provided in the compressed message [plugins/openclaw/src/plugin/index.ts:129-133]().

### SmartCrusher Implementation
The actual row-dropping and CCR marker generation is performed by the Rust-backed `SmartCrusher` [crates/headroom-core/src/transforms/smart_crusher/mod.rs:30](). When blocks are identified in the "live zone", the `compress_anthropic_live_zone` or similar dispatchers route to `SmartCrusher` [crates/headroom-core/src/transforms/live_zone.rs:108-115]().

Sources: [plugins/openclaw/src/engine.ts:130-137](), [plugins/openclaw/src/plugin/index.ts:129-133](), [crates/headroom-core/src/transforms/live_zone.rs:104-121]()

## Proxy Management & Gateway Routing

The plugin includes a `ProxyManager` to handle the lifecycle of the underlying Headroom service. It supports both local auto-start and remote connection modes [plugins/openclaw/src/proxy-manager.ts:1-8]().

### Launcher Detection Order
If no proxy is detected at the configured `proxyUrl`, the `ProxyManager` attempts to launch one using the following priority [plugins/openclaw/src/proxy-manager.ts:187-204]():
1.  `headroom` on system `PATH`.
2.  Local npm binary: `node_modules/.bin/headroom`.
3.  Global npm binary.
4.  Python module: `python -m headroom.cli proxy`.

### Gateway URL Rewriting
To ensure that all provider traffic (OpenAI, Anthropic, etc.) is visible to Headroom for cost tracking and semantic caching, the plugin rewrites OpenClaw's in-memory provider configurations [plugins/openclaw/src/plugin/index.ts:54-74]().

```mermaid
graph LR
    subgraph "OpenClaw_Config"
        CFG["api.config.plugins.entries.headroom"]
    end

    subgraph "Gateway_Logic_(src/proxy-manager.ts)"
        PM["ProxyManager.start()"]
        PROBE["probeHeadroomProxy()"]
    end

    subgraph "Plugin_Runtime_(src/plugin/index.ts)"
        AGR["applyGatewayRouting()"]
        EGR["ensureGatewayRouting()"]
    end

    PM -->|Provides_URL| AGR
    PROBE -->|Validates| AGR
    CFG --> EGR
    EGR --> AGR
    AGR -->|Rewrite_In-Memory| CFG
    
    style CFG stroke-dasharray: 5 5
```

### Provider Path Preservation
When rewriting URLs, the plugin preserves protocol-specific path segments to maintain compatibility with different LLM backends [plugins/openclaw/README.md:114-121]():
- **Codex / ChatGPT backend**: `/backend-api`
- **OpenAI-compatible**: `/v1` or `/api/v1`
- **GitHub Copilot**: `/v1` or `/anthropic`
- **Gemini**: `/v1beta`

Sources: [plugins/openclaw/src/proxy-manager.ts:180-204](), [plugins/openclaw/src/plugin/index.ts:35-142](), [plugins/openclaw/README.md:83-121]()

---

# Page: ProxyManager & Gateway Routing

# ProxyManager & Gateway Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [plugins/openclaw/README.md](plugins/openclaw/README.md)
- [plugins/openclaw/openclaw.plugin.json](plugins/openclaw/openclaw.plugin.json)
- [plugins/openclaw/package-lock.json](plugins/openclaw/package-lock.json)
- [plugins/openclaw/package.json](plugins/openclaw/package.json)
- [plugins/openclaw/src/convert.ts](plugins/openclaw/src/convert.ts)
- [plugins/openclaw/src/engine.ts](plugins/openclaw/src/engine.ts)
- [plugins/openclaw/src/gateway-config.ts](plugins/openclaw/src/gateway-config.ts)
- [plugins/openclaw/src/index.ts](plugins/openclaw/src/index.ts)
- [plugins/openclaw/src/plugin/index.ts](plugins/openclaw/src/plugin/index.ts)
- [plugins/openclaw/src/proxy-manager.ts](plugins/openclaw/src/proxy-manager.ts)
- [plugins/openclaw/src/tools/headroom-retrieve.ts](plugins/openclaw/src/tools/headroom-retrieve.ts)
- [plugins/openclaw/test/convert.test.ts](plugins/openclaw/test/convert.test.ts)
- [plugins/openclaw/test/engine-normalization.test.ts](plugins/openclaw/test/engine-normalization.test.ts)
- [plugins/openclaw/test/engine.test.ts](plugins/openclaw/test/engine.test.ts)
- [plugins/openclaw/test/gateway-config.test.ts](plugins/openclaw/test/gateway-config.test.ts)
- [plugins/openclaw/test/plugin-runtime-routing.test.ts](plugins/openclaw/test/plugin-runtime-routing.test.ts)
- [plugins/openclaw/test/proxy-manager.test.ts](plugins/openclaw/test/proxy-manager.test.ts)
- [plugins/openclaw/tsconfig.json](plugins/openclaw/tsconfig.json)
- [sdk/typescript/package-lock.json](sdk/typescript/package-lock.json)
- [sdk/typescript/package.json](sdk/typescript/package.json)

</details>



The `ProxyManager` and associated gateway routing logic form the connectivity backbone of the Headroom OpenClaw plugin. It is responsible for the "probe-then-launch" lifecycle of the Headroom proxy and the in-memory redirection of provider traffic to ensure observability and optimization.

## ProxyManager: Connectivity Lifecycle

The `ProxyManager` class [[plugins/openclaw/src/proxy-manager.ts:60-60]]() manages the state and availability of the Headroom proxy. It follows a strict security model where local proxies (`127.0.0.1` / `localhost`) can be auto-started via subprocess, but remote proxies are strictly connect-only: the plugin probes and uses them but never attempts to launch them [[plugins/openclaw/src/proxy-manager.ts:4-8]]().

### Probe-then-Launch Sequence
When `start()` is called [[plugins/openclaw/src/proxy-manager.ts:73-73]](), the manager executes a prioritized sequence to find an active proxy before attempting to launch a new one:

1.  **Normalization**: The `proxyUrl` is validated to ensure it uses `http/https` and contains no path segments [[plugins/openclaw/src/proxy-manager.ts:75-78]]().
2.  **Probing**: The manager probes candidates. If an explicit URL is provided, it probes that; otherwise, it checks default candidates `127.0.0.1:8787` and `localhost:8787` [[plugins/openclaw/src/proxy-manager.ts:83-84]]().
3.  **Validation**: A probe is successful only if the endpoint is reachable AND identifies as Headroom. The `probeHeadroomProxy` function checks multiple endpoints, prioritizing `/v1/retrieve/stats` and falling back to `/stats` to verify the Headroom identity [[plugins/openclaw/src/proxy-manager.ts:41-45]](), [[plugins/openclaw/test/proxy-manager.test.ts:115-123]]().
4.  **Auto-Start**: If no proxy is found and the URL is local, and `autoStart` is enabled in `ProxyManagerConfig`, the manager attempts to launch the proxy subprocess [[plugins/openclaw/src/proxy-manager.ts:114-126]]().

### Launcher Detection Order
If auto-start is required, `ProxyManager` searches for a usable Headroom binary in the following order [[plugins/openclaw/src/proxy-manager.ts:187-205]]():

| Order | Launcher Type | Implementation Detail |
| :--- | :--- | :--- |
| 1 | **PATH** | Searches for `headroom` executable in the system environment [[plugins/openclaw/README.md:147-147]](). |
| 2 | **Local NPM** | Looks for `node_modules/.bin/headroom` relative to the plugin checkout [[plugins/openclaw/README.md:48-49]](). |
| 3 | **Global NPM** | Attempts to find the globally installed npm package [[plugins/openclaw/README.md:149-149]](). |
| 4 | **Python Module** | Executes `python -m headroom.cli proxy`. Uses `pythonPath` if configured [[plugins/openclaw/src/proxy-manager.ts:150-150]]().

**Sources:** [[plugins/openclaw/src/proxy-manager.ts:60-205]](), [[plugins/openclaw/README.md:146-155]](), [[plugins/openclaw/test/proxy-manager.test.ts:80-188]]()

## Gateway Routing

Gateway routing allows OpenClaw to redirect LLM provider traffic through the Headroom proxy in-memory. This enables Headroom to provide `/stats` observability and perform response-side optimizations even for providers that OpenClaw manages directly.

### In-Memory URL Rewriting
The plugin intercepts the OpenClaw configuration during the `gateway_start` event [[plugins/openclaw/src/plugin/index.ts:135-137]](). It identifies providers listed in `gatewayProviderIds` and swaps their `baseUrl` with the active Headroom proxy URL using `applyGatewayProviderBaseUrlsInPlace` [[plugins/openclaw/src/gateway-config.ts:38-50]]().

*   **Preservation**: The plugin preserves protocol-specific path segments (e.g., `/v1`, `/backend-api`, `/v1beta`, `/anthropic`) while swapping only the origin to keep provider families on the correct proxy route [[plugins/openclaw/README.md:114-121]]().
*   **Volatility**: These changes are made **in-memory only**. The plugin does not persist provider `baseUrl` changes back to `openclaw.json` [[plugins/openclaw/README.md:123-124]]().
*   **Trigger**: Routing is applied once the proxy is ready, either immediately if already running or via the `onProxyReady` callback [[plugins/openclaw/src/plugin/index.ts:121-123]]().

### Provider Aliases
The routing system supports family aliases for easier configuration in `openclaw.json` [[plugins/openclaw/src/gateway-config.ts:10-23]]():
*   `codex` → `openai-codex` [[plugins/openclaw/README.md:109-109]]()
*   `claude` → `anthropic` [[plugins/openclaw/README.md:110-110]]()
*   `copilot` → `github-copilot` [[plugins/openclaw/README.md:111-111]]()
*   `gemini` → `google` [[plugins/openclaw/README.md:112-112]]()

**Sources:** [[plugins/openclaw/src/gateway-config.ts:1-60]](), [[plugins/openclaw/src/plugin/index.ts:35-142]](), [[plugins/openclaw/README.md:83-126]]()

## System Architecture Diagrams

### Connectivity Logic Space
This diagram bridges the high-level "Auto-start" logic to the specific TypeScript entities that implement the probe and launch sequence.

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        A["User-Configures-Plugin"]
        B["Auto-detect-Proxy"]
        C["Launch-Subprocess"]
    end

    subgraph "Code-Entity-Space-TypeScript"
        A --> Config["ProxyManagerConfig"]
        Config --> PM["ProxyManager.start()"]
        PM --> Probe["probeHeadroomProxy()"]
        Probe --> Health["fetch-/health"]
        Probe --> Stats["fetch-/v1/retrieve/stats"]
        
        PM -- "Not-Found-And-Local" --> Launch["ProxyManager.startHeadroomProxy()"]
        Launch --> Specs["buildLaunchSpecs()"]
        Specs --> Spawn["node:child_process.spawn()"]
    end
```
**Sources:** [[plugins/openclaw/src/proxy-manager.ts:73-152]](), [[plugins/openclaw/src/proxy-manager.ts:180-205]]()

### Gateway Redirection Data Flow
This diagram illustrates how provider traffic is diverted from direct upstream paths to the Headroom proxy via the `applyGatewayProviderBaseUrlsInPlace` utility.

```mermaid
graph LR
    subgraph "OpenClaw-Process"
        OC_Config["api.config"]
        OC_Gateway["gateway_start-event"]
    end

    subgraph "Headroom-Plugin"
        Router["applyGatewayProviderBaseUrlsInPlace()"]
        IDS["resolveGatewayProviderIds()"]
    end

    subgraph "Network-Flow"
        LLM_Direct["Direct-Upstream-e.g.-api.anthropic.com"]
        HP["Headroom-Proxy-localhost:8787"]
        LLM_Proxied["Upstream-via-Proxy"]
    end

    OC_Gateway --> IDS
    IDS --> Router
    Router -- "Modifies-Origin-In-Place" --> OC_Config
    OC_Config -- "Redirected-Traffic" --> HP
    HP --> LLM_Proxied
    OC_Config -. "Original-if-disabled" .-> LLM_Direct
```
**Sources:** [[plugins/openclaw/src/gateway-config.ts:38-60]](), [[plugins/openclaw/src/plugin/index.ts:54-74]](), [[plugins/openclaw/src/gateway-config.ts:10-36]]()

## Configuration Reference

The following configuration properties in `openclaw.json` (under `plugins.entries.headroom.config`) control the `ProxyManager` behavior and gateway routing [[plugins/openclaw/openclaw.plugin.json:34-84]]():

| Property | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `proxyUrl` | `string` | `undefined` | Explicit URL of the proxy. If omitted, uses localhost [[plugins/openclaw/openclaw.plugin.json:41-43]](). |
| `proxyPort` | `number` | `8787` | Port used for auto-detection and auto-start [[plugins/openclaw/openclaw.plugin.json:45-50]](). |
| `autoStart` | `boolean` | `false` | Whether to attempt launching a local proxy if none is found [[plugins/openclaw/openclaw.plugin.json:54-57]](). |
| `gatewayProviderIds` | `string[]` | `[]` | List of provider IDs or aliases to route through the proxy [[plugins/openclaw/openclaw.plugin.json:76-82]](). |
| `routeCodexViaProxy`| `boolean` | `true` | Default toggle to route `openai-codex` through the proxy [[plugins/openclaw/openclaw.plugin.json:72-75]](). |
| `pythonPath` | `string` | `undefined` | Optional explicit python executable for the python fallback launcher [[plugins/openclaw/openclaw.plugin.json:51-53]](). |
| `startupTimeoutMs` | `number` | `20000` | Timeout for the proxy to become healthy after auto-start [[plugins/openclaw/openclaw.plugin.json:58-63]](). |

**Sources:** [[plugins/openclaw/openclaw.plugin.json:34-84]](), [[plugins/openclaw/src/proxy-manager.ts:16-24]](), [[plugins/openclaw/src/gateway-config.ts:10-23]]()

---

# Page: Rust Core (headroom-core)

# Rust Core (headroom-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.commitlintrc.json](.commitlintrc.json)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [RUST_DEV.md](RUST_DEV.md)
- [crates/headroom-core/Cargo.toml](crates/headroom-core/Cargo.toml)
- [crates/headroom-core/src/lib.rs](crates/headroom-core/src/lib.rs)
- [crates/headroom-core/src/onnx_cpu.rs](crates/headroom-core/src/onnx_cpu.rs)
- [crates/headroom-core/src/relevance/base.rs](crates/headroom-core/src/relevance/base.rs)
- [crates/headroom-core/src/relevance/bm25.rs](crates/headroom-core/src/relevance/bm25.rs)
- [crates/headroom-core/src/relevance/embedding.rs](crates/headroom-core/src/relevance/embedding.rs)
- [crates/headroom-core/src/relevance/hybrid.rs](crates/headroom-core/src/relevance/hybrid.rs)
- [crates/headroom-core/src/relevance/mod.rs](crates/headroom-core/src/relevance/mod.rs)
- [crates/headroom-core/src/transforms/detection.rs](crates/headroom-core/src/transforms/detection.rs)
- [crates/headroom-core/src/transforms/live_zone.rs](crates/headroom-core/src/transforms/live_zone.rs)
- [crates/headroom-core/src/transforms/magika_detector.rs](crates/headroom-core/src/transforms/magika_detector.rs)
- [crates/headroom-core/src/transforms/mod.rs](crates/headroom-core/src/transforms/mod.rs)
- [crates/headroom-proxy/Cargo.toml](crates/headroom-proxy/Cargo.toml)
- [crates/headroom-proxy/src/bedrock/invoke.rs](crates/headroom-proxy/src/bedrock/invoke.rs)
- [crates/headroom-proxy/src/bedrock/invoke_streaming.rs](crates/headroom-proxy/src/bedrock/invoke_streaming.rs)
- [crates/headroom-proxy/src/bedrock/mod.rs](crates/headroom-proxy/src/bedrock/mod.rs)
- [crates/headroom-proxy/src/config.rs](crates/headroom-proxy/src/config.rs)
- [crates/headroom-proxy/src/lib.rs](crates/headroom-proxy/src/lib.rs)
- [crates/headroom-proxy/src/proxy.rs](crates/headroom-proxy/src/proxy.rs)
- [crates/headroom-proxy/tests/common/mod.rs](crates/headroom-proxy/tests/common/mod.rs)
- [crates/headroom-py/src/lib.rs](crates/headroom-py/src/lib.rs)
- [plugins/headroom-agent-hooks/.claude-plugin/plugin.json](plugins/headroom-agent-hooks/.claude-plugin/plugin.json)
- [plugins/headroom-agent-hooks/.github/plugin/plugin.json](plugins/headroom-agent-hooks/.github/plugin/plugin.json)
- [wiki/troubleshooting.md](wiki/troubleshooting.md)

</details>



The `headroom-core` crate is the high-performance engine of the Headroom project. It provides Rust implementations of the core compression algorithms, tokenization logic, and relevance scoring that power the Python extension module and the standalone proxy server.

The primary design goal of the Rust core is **byte-equal parity** with the original Python implementation while providing significant performance gains for hot-path operations like diff compression and tool-output crushing [crates/headroom-core/src/transforms/mod.rs:3-10]().

## System Architecture

The Rust core is structured as a library crate (`headroom-core`) that is consumed by both the Python bridge (`headroom-py`) via PyO3 and the standalone proxy (`headroom-proxy`) [crates/headroom-core/Cargo.toml:1-8]().

### Code Entity Mapping
The following diagram illustrates how high-level system concepts map to specific Rust modules and structures.

**High-Level Logic to Rust Entity Mapping**
```mermaid
graph TD
    subgraph "Compression Transforms"
        SC["SmartCrusher"] --> SC_MOD["crates/headroom-core/src/transforms/smart_crusher/mod.rs"]
        DC["DiffCompressor"] --> DC_MOD["crates/headroom-core/src/transforms/diff_compressor.rs"]
        LC["LogCompressor"] --> LC_MOD["crates/headroom-core/src/transforms/log_compressor.rs"]
        LZ["LiveZone Dispatcher"] --> LZ_MOD["crates/headroom-core/src/transforms/live_zone.rs"]
    end

    subgraph "Infrastructure"
        TOK["Tokenizer Registry"] --> TOK_REG["crates/headroom-core/src/lib.rs"]
        DET["Content Detector"] --> DET_MOD["crates/headroom-core/src/transforms/content_detector.rs"]
        CCR["CCR Storage"] --> CCR_MOD["crates/headroom-core/src/transforms/mod.rs"]
    end

    subgraph "Integration"
        PYO3["Python Bridge"] --> PY_LIB["crates/headroom-py/src/lib.rs"]
        PROXY["Rust Proxy"] --> PROXY_SRC["crates/headroom-proxy/src/proxy.rs"]
    end

    SC_MOD -.-> PYO3
    DC_MOD -.-> PYO3
    LZ_MOD -.-> PROXY_SRC
    TOK_REG -.-> LZ_MOD
```
Sources: [crates/headroom-core/src/transforms/mod.rs:18-32](), [crates/headroom-py/src/lib.rs:1-15](), [crates/headroom-proxy/src/proxy.rs:23-34]()

## Key Components

### SmartCrusher Implementation
`SmartCrusher` is a statistical compression engine for JSON and tool outputs. It analyzes arrays of objects to identify patterns and select relevant items within a token budget.

The Rust implementation of `SmartCrusher` aims for byte-equal output parity with its Python counterpart [crates/headroom-py/src/lib.rs:24-27](). It includes a statistical analysis pipeline and the `DocumentCompactor` which handles structural rewriting and is part of the compaction IR [crates/headroom-py/src/lib.rs:21-23]().

For details, see [SmartCrusher Rust Implementation](#10.1).

### Live-Zone Dispatcher
The `LiveZone` dispatcher is responsible for identifying which parts of an LLM request can be safely compressed without breaking provider prompt caches [crates/headroom-core/src/transforms/mod.rs:42-47]().

*   **Cache Safety**: It operates on the principle of information preservation, ensuring that only the "live" parts of the conversation (latest turns) are compressed [crates/headroom-core/src/transforms/mod.rs:3-10]().
*   **Provider Support**: Includes specific walkers for Anthropic (`compress_anthropic_live_zone`) and OpenAI Chat/Responses [crates/headroom-core/src/transforms/mod.rs:42-44]().
*   **Auth Gates**: Integrates with `AuthMode` to determine if compression should be bypassed for specific tiers [crates/headroom-proxy/src/proxy.rs:29-34]().

### Tokenization & Relevance
High-performance tokenization is achieved through `tiktoken-rs` and the HuggingFace `tokenizers` crate [crates/headroom-core/Cargo.toml:16-20]().

*   **Relevance Scoring**: Uses `fastembed` for semantic embeddings and `aho-corasick` for high-speed keyword detection [crates/headroom-core/Cargo.toml:49-55](), [crates/headroom-core/Cargo.toml:79-85]().
*   **Detection**: Uses `magika` for ONNX-backed content classification and `unidiff` for diff detection [crates/headroom-core/Cargo.toml:64-78]().

For details, see [Rust Tokenizer & Relevance Engine](#10.2).

## Performance & Safety

The Rust core is designed for sub-50ms latency on the proxy's hot path.

| Feature | Implementation | Performance Goal |
| :--- | :--- | :--- |
| **Bridge** | PyO3 (In-process) | Microseconds overhead [crates/headroom-py/src/lib.rs:12-14]() |
| **Hashing** | BLAKE3 / MD5 / SHA2 | High-speed CCR keying and parity [crates/headroom-core/Cargo.toml:28-31](), [crates/headroom-core/Cargo.toml:98-105]() |
| **Parallelism** | `rayon` | Parallel reformat-vs-bloat evaluation [crates/headroom-core/Cargo.toml:86-92]() |
| **Persistence** | `rusqlite` | Bundled SQLite for CCR storage [crates/headroom-core/Cargo.toml:106-112]() |

### Parity Testing
The workspace includes a dedicated `headroom-parity` crate to verify that the Rust port produces identical results to the Python reference [Cargo.toml:7-8]().

**Parity Verification Flow**
```mermaid
sequenceDiagram
    participant P as Python Reference
    participant F as JSON Fixture
    participant R as Rust Core (headroom-core)
    
    P->>F: Record input, config, and output
    F->>R: Load via headroom-py/headroom-parity
    R->>R: Run Rust transform
    R->>F: Compare actual vs expected
    Note over R: Must match byte-for-byte
```
Sources: [crates/headroom-py/src/lib.rs:3-10](), [crates/headroom-core/src/transforms/mod.rs:5-10]()

## Migration Roadmap
The **REALIGNMENT** initiative is currently migrating the remaining Python proxy logic to this Rust core to eliminate Python dependency on the hot path.

*   **Phase A (Lockdown)**: Establishes passthrough-sacred invariants where unmutated bytes must remain identical [crates/headroom-proxy/src/proxy.rs:38-42]().
*   **Phase B (Live-zone)**: Introduces the dispatcher to compress only latest turns [crates/headroom-proxy/src/config.rs:26-31]().
*   **Phase D (Native Cloud)**: Implements native AWS Bedrock and GCP Vertex handlers in Rust with SigV4 and ADC signing [crates/headroom-proxy/src/proxy.rs:43-50](), [crates/headroom-proxy/Cargo.toml:44-49]().
*   **Phase F (Auth Mode)**: Gates compression policy based on subscription status (PAYG vs Subscription) [crates/headroom-proxy/src/proxy.rs:29-33](), [crates/headroom-proxy/src/config.rs:122-140]().

For details, see [Realignment: Rust Migration Roadmap](#10.3).

---

# Page: SmartCrusher Rust Implementation

# SmartCrusher Rust Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [crates/headroom-core/src/transforms/live_zone.rs](crates/headroom-core/src/transforms/live_zone.rs)
- [crates/headroom-core/src/transforms/mod.rs](crates/headroom-core/src/transforms/mod.rs)
- [crates/headroom-core/src/transforms/smart_crusher/analyzer.rs](crates/headroom-core/src/transforms/smart_crusher/analyzer.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/classifier.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/classifier.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/compactor.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/compactor.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/formatter.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/formatter.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/ir.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/ir.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/walker.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/walker.rs)
- [crates/headroom-core/src/transforms/smart_crusher/config.rs](crates/headroom-core/src/transforms/smart_crusher/config.rs)
- [crates/headroom-core/src/transforms/smart_crusher/constraints.rs](crates/headroom-core/src/transforms/smart_crusher/constraints.rs)
- [crates/headroom-core/src/transforms/smart_crusher/crusher.rs](crates/headroom-core/src/transforms/smart_crusher/crusher.rs)
- [crates/headroom-core/src/transforms/smart_crusher/crushers.rs](crates/headroom-core/src/transforms/smart_crusher/crushers.rs)
- [crates/headroom-core/src/transforms/smart_crusher/mod.rs](crates/headroom-core/src/transforms/smart_crusher/mod.rs)
- [crates/headroom-core/src/transforms/smart_crusher/observer.rs](crates/headroom-core/src/transforms/smart_crusher/observer.rs)
- [crates/headroom-core/src/transforms/smart_crusher/orchestration.rs](crates/headroom-core/src/transforms/smart_crusher/orchestration.rs)
- [crates/headroom-core/src/transforms/smart_crusher/planning.rs](crates/headroom-core/src/transforms/smart_crusher/planning.rs)
- [crates/headroom-core/src/transforms/smart_crusher/stats_math.rs](crates/headroom-core/src/transforms/smart_crusher/stats_math.rs)
- [crates/headroom-core/src/transforms/smart_crusher/traits.rs](crates/headroom-core/src/transforms/smart_crusher/traits.rs)
- [crates/headroom-core/tests/ccr_roundtrip.rs](crates/headroom-core/tests/ccr_roundtrip.rs)
- [crates/headroom-py/src/lib.rs](crates/headroom-py/src/lib.rs)
- [plugins/headroom-agent-hooks/.claude-plugin/plugin.json](plugins/headroom-agent-hooks/.claude-plugin/plugin.json)
- [plugins/headroom-agent-hooks/.github/plugin/plugin.json](plugins/headroom-agent-hooks/.github/plugin/plugin.json)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/parity/fixtures/smart_crusher/dict_array_100_sequential_b91d1fff5ba3.json](tests/parity/fixtures/smart_crusher/dict_array_100_sequential_b91d1fff5ba3.json)
- [tests/parity/fixtures/smart_crusher/dict_array_30_b0ba1d26fd03.json](tests/parity/fixtures/smart_crusher/dict_array_30_b0ba1d26fd03.json)
- [tests/parity/fixtures/smart_crusher/dict_array_30_bias_high_dc3b36e60560.json](tests/parity/fixtures/smart_crusher/dict_array_30_bias_high_dc3b36e60560.json)
- [tests/parity/fixtures/smart_crusher/dict_array_30_bias_low_a850512901bd.json](tests/parity/fixtures/smart_crusher/dict_array_30_bias_low_a850512901bd.json)
- [tests/parity/fixtures/smart_crusher/duplicate_dicts_40_40a0670dec17.json](tests/parity/fixtures/smart_crusher/duplicate_dicts_40_40a0670dec17.json)
- [tests/test_compaction_markdown_kv.py](tests/test_compaction_markdown_kv.py)
- [tests/test_smart_crusher_toin_attachment.py](tests/test_smart_crusher_toin_attachment.py)
- [tests/test_transforms/test_smart_crusher_bugs.py](tests/test_transforms/test_smart_crusher_bugs.py)
- [tests/test_transforms/test_smart_crusher_ccr_roundtrip.py](tests/test_transforms/test_smart_crusher_ccr_roundtrip.py)

</details>



The Rust implementation of SmartCrusher within the `headroom-core` crate is a performance-optimized, byte-for-byte parity port of the original Python SmartCrusher compression algorithm. It is targeted for integration in the hot path of the Headroom proxy, providing fast, statistically-driven compression of JSON tool outputs with extremely low latency overhead [crates/headroom-core/src/transforms/smart_crusher/mod.rs:1-11]().

This page provides a detailed technical breakdown of the Rust `SmartCrusher`: its multi-stage pipeline from classification through execution, Python parity requirements, and the compaction IR.

---

## Pipeline Architecture

`SmartCrusher`'s core processing pipeline is encapsulated by the `SmartCrusher` struct, defined in [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:116](). It orchestrates the transformation of high-volume JSON arrays into compressed or compacted forms.

### Stages Overview

1.  **Statistical Analysis & Classification**
    The pipeline begins by analyzing JSON arrays via `classify_array`, determining if the input is a uniform array of dicts, a mixed array, or simple primitives [crates/headroom-core/src/transforms/smart_crusher/classifier.rs:42](). The `SmartAnalyzer` then computes detailed field statistics, detecting value and pattern distributions [crates/headroom-core/src/transforms/smart_crusher/analyzer.rs:35]().
2.  **Pattern Detection & Anchor Extraction**
    Using the statistics, the system detects temporal, sequential, and rare-value patterns [crates/headroom-core/src/transforms/smart_crusher/outliers.rs:71-73](). Important data "anchors" are extracted—entries most relevant to user queries—using functions like `extract_query_anchors` [crates/headroom-core/src/transforms/smart_crusher/anchors.rs:57]().
3.  **Compression Planning**
    `SmartCrusherPlanner` constructs a `CompressionPlan`, selecting among strategies like `TimeSeries`, `TopN`, or `ClusterSample` based on detected signals [crates/headroom-core/src/transforms/smart_crusher/planning.rs:49-74]().
4.  **Execution: Lossless or Lossy Paths**
    The `SmartCrusher::crush_array` method first attempts a lossless `CompactionStage` [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:143-152](). If the savings ratio is below `lossless_min_savings_ratio`, it falls back to the lossy path which drops rows and emits a `ccr_hash` for the original payload [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:83-91]().

### SmartCrusher Pipeline Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query / Context"]
    end

    subgraph "Code Entity Space: headroom-core"
        Input["JSON Array (serde_json::Value)"] --> SA["SmartAnalyzer::analyze_array()"]
        SA --> FS["FieldStats (stats per key)"]
        FS --> PD["SmartAnalyzer::detect_pattern()"]
        
        PD --> SCP["SmartCrusherPlanner::create_plan()"]
        UserQuery -.-> AS["extract_query_anchors()"]
        AS --> SCP
        
        SCP --> CP["CompressionPlan"]
        CP --> SC["SmartCrusher::crush_array()"]
        
        SC --> LC{"Lossless Possible?"}
        LC -- "Yes" --> Comp["DocumentCompactor::compact()"]
        LC -- "No" --> LD["CrushResult (Lossy)"]
        
        LD --> CCR["CcrStore::put(hash, original)"]
        Comp --> Output["CrushArrayResult"]
        CCR --> Output
    end
```

**Sources:** [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:116-152](), [crates/headroom-core/src/transforms/smart_crusher/analyzer.rs:35-56](), [crates/headroom-core/src/transforms/smart_crusher/anchors.rs:57](), [crates/headroom-core/src/transforms/smart_crusher/planning.rs:49-74](), [crates/headroom-core/src/transforms/smart_crusher/compaction/walker.rs:36-38](), [crates/headroom-core/src/transforms/smart_crusher/types.rs:78-81]()

---

## Python Parity & Bug Compatibility

The Rust core is exposed to Python via PyO3 in `headroom._core` [crates/headroom-py/src/lib.rs:1-2](). A fundamental constraint is **exact byte-equal parity** with the legacy Python implementation for every fixture [crates/headroom-core/src/transforms/smart_crusher/mod.rs:7-11]().

### Statistical Parity Details

*   **Sample Variance**: Rust mimics Python's `statistics` module by using the `n-1` denominator in `sample_variance` and `sample_stdev` [crates/headroom-core/src/transforms/smart_crusher/stats_math.rs:31-54]().
*   **None Propagation**: Functions like `mean` and `median` return `Option::None` for empty data to reproduce Python’s `StatisticsError` behavior [crates/headroom-core/src/transforms/smart_crusher/stats_math.rs:18-29]().
*   **Python Serialization**: The `python_repr` logic (used in planning) replicates Python's `str(dict)` formatting, specifically handling single quotes and capitalized `True`/`False`/`None` [crates/headroom-core/src/transforms/smart_crusher/planning.rs:74]().
*   **Floating Point**: `format_g` replicates Python’s `f"{x:.4g}"` general-purpose float format for debug strings [crates/headroom-core/src/transforms/smart_crusher/stats_math.rs:76]().

### Bug Fixes Synchronized Between Python & Rust

Several defects in the original Python source were caught during porting and fixed in both languages to maintain parity [crates/headroom-core/src/transforms/smart_crusher/mod.rs:13-30]():

| Bug | Description | Reference |
| :--- | :--- | :--- |
| **k-split overshoot** | `_compute_k_split` could keep 2 items when `k_total = 1`, violating budgets | [crates/headroom-core/src/transforms/smart_crusher/crushers.rs:65]() |
| **sequential-pattern FP** | Zero-padded string IDs (e.g., "001") were misclassified as numeric | [crates/headroom-core/src/transforms/smart_crusher/statistics.rs:75]() |
| **rare-status short-circuit** | Detection exited early at >10 distinct values, losing error preservation | [crates/headroom-core/src/transforms/smart_crusher/outliers.rs:72]() |
| **percentile off-by-one** | Integer-division indices for `len < 8` were slightly off | [crates/headroom-core/src/transforms/smart_crusher/stats_math.rs:76]() |

**Sources:** [crates/headroom-core/src/transforms/smart_crusher/mod.rs:1-34](), [crates/headroom-core/src/transforms/smart_crusher/stats_math.rs:1-77](), [crates/headroom-py/src/lib.rs:1-50](), [crates/headroom-core/src/transforms/smart_crusher/statistics.rs:75]()

---

## Compaction IR and Formatter

The compaction subsystem provides a "lossless-first" path that converts JSON into a token-efficient IR (Intermediate Representation) before formatting [crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs:1-25]().

### Compaction Workflow

1.  **Classification**: `classify_cell` determines the data type (Null, Bool, Number, String, Blob, JSON) [crates/headroom-core/src/transforms/smart_crusher/compaction/classifier.rs:32]().
2.  **IR Generation**: `compact` builds a `Compaction` tree, which can express multi-level compression like nested-uniform objects or heterogeneous buckets [crates/headroom-core/src/transforms/smart_crusher/compaction/ir.rs:35]().
3.  **Formatting**: The IR is consumed by a `Formatter` (e.g., `CsvSchemaFormatter`, `JsonFormatter`, or `MarkdownKvFormatter`) to produce final bytes [crates/headroom-core/src/transforms/smart_crusher/compaction/formatter.rs:34]().

### Compaction Flow Diagram

```mermaid
graph TD
    subgraph "headroom-core::transforms::smart_crusher::compaction"
        Input[JSON Value] --> Walk["DocumentCompactor::walk()"]
        Walk --> Object["walk_object()"]
        Walk --> Array["walk_array()"]
        
        Array --> Comp["compactor::compact()"]
        Comp --> IR["ir::Compaction (Recursive Tree)"]
        
        IR --> CSV["CsvSchemaFormatter::format()"]
        IR --> JSON["JsonFormatter::format()"]
        IR --> MKV["MarkdownKvFormatter::format()"]
        
        CSV --> Output[Final String]
        JSON --> Output
        MKV --> Output
    end
```

**Sources:** [crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs:1-50](), [crates/headroom-core/src/transforms/smart_crusher/compaction/walker.rs:36-38](), [crates/headroom-core/src/transforms/smart_crusher/compaction/ir.rs:35](), [crates/headroom-core/src/transforms/smart_crusher/compaction/formatter.rs:34-106]()

---

## CCR and TOIN Integration

SmartCrusher integrates with the broader Headroom ecosystem for persistent caching and learning.

*   **CCR (Compress-Cache-Retrieve)**: When rows are dropped in the lossy path, the original array is stashed in `ccr_store` and a `ccr_hash` is returned [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:83-91](). The `dropped_summary` contains the marker text (e.g., `<<ccr:abc123def456 42_rows_offloaded>>`) [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:92-95]().
*   **TOIN (Tool Intelligence Network)**: Although the Rust core is privacy-preserving and pattern-agnostic, the Python shim bridges the gap by recording compression events to TOIN [tests/test_smart_crusher_toin_attachment.py:1-24](). This ensures the learning loop continues to optimize field-level semantics based on real-world usage [tests/test_smart_crusher_toin_attachment.py:71-81]().

**Sources:** [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:75-103](), [tests/test_smart_crusher_toin_attachment.py:1-81](), [crates/headroom-core/src/transforms/smart_crusher/config.rs:13-111]()

---

# Page: Rust Tokenizer & Relevance Engine

# Rust Tokenizer & Relevance Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.commitlintrc.json](.commitlintrc.json)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [RUST_DEV.md](RUST_DEV.md)
- [crates/headroom-core/Cargo.toml](crates/headroom-core/Cargo.toml)
- [crates/headroom-core/src/lib.rs](crates/headroom-core/src/lib.rs)
- [crates/headroom-core/src/onnx_cpu.rs](crates/headroom-core/src/onnx_cpu.rs)
- [crates/headroom-core/src/relevance/base.rs](crates/headroom-core/src/relevance/base.rs)
- [crates/headroom-core/src/relevance/bm25.rs](crates/headroom-core/src/relevance/bm25.rs)
- [crates/headroom-core/src/relevance/embedding.rs](crates/headroom-core/src/relevance/embedding.rs)
- [crates/headroom-core/src/relevance/hybrid.rs](crates/headroom-core/src/relevance/hybrid.rs)
- [crates/headroom-core/src/relevance/mod.rs](crates/headroom-core/src/relevance/mod.rs)
- [crates/headroom-core/src/transforms/detection.rs](crates/headroom-core/src/transforms/detection.rs)
- [crates/headroom-core/src/transforms/magika_detector.rs](crates/headroom-core/src/transforms/magika_detector.rs)
- [crates/headroom-proxy/Cargo.toml](crates/headroom-proxy/Cargo.toml)
- [crates/headroom-proxy/src/bedrock/invoke.rs](crates/headroom-proxy/src/bedrock/invoke.rs)
- [crates/headroom-proxy/src/bedrock/invoke_streaming.rs](crates/headroom-proxy/src/bedrock/invoke_streaming.rs)
- [crates/headroom-proxy/src/bedrock/mod.rs](crates/headroom-proxy/src/bedrock/mod.rs)
- [crates/headroom-proxy/src/cache_stabilization/mod.rs](crates/headroom-proxy/src/cache_stabilization/mod.rs)
- [crates/headroom-proxy/src/cache_stabilization/tool_def_normalize.rs](crates/headroom-proxy/src/cache_stabilization/tool_def_normalize.rs)
- [crates/headroom-proxy/src/compression/live_zone_anthropic.rs](crates/headroom-proxy/src/compression/live_zone_anthropic.rs)
- [crates/headroom-proxy/src/compression/live_zone_openai.rs](crates/headroom-proxy/src/compression/live_zone_openai.rs)
- [crates/headroom-proxy/src/compression/live_zone_responses.rs](crates/headroom-proxy/src/compression/live_zone_responses.rs)
- [crates/headroom-proxy/src/config.rs](crates/headroom-proxy/src/config.rs)
- [crates/headroom-proxy/src/lib.rs](crates/headroom-proxy/src/lib.rs)
- [crates/headroom-proxy/src/proxy.rs](crates/headroom-proxy/src/proxy.rs)
- [crates/headroom-proxy/tests/common/mod.rs](crates/headroom-proxy/tests/common/mod.rs)
- [crates/headroom-proxy/tests/integration_schema_sort.rs](crates/headroom-proxy/tests/integration_schema_sort.rs)
- [wiki/troubleshooting.md](wiki/troubleshooting.md)

</details>



This page documents the high-performance Rust implementations underpinning Headroom’s tokenization and relevance scoring systems. These core components reside primarily in the `headroom-core` crate and serve as computational backbones for Headroom's context optimization layer. They provide accurate token counting with sub-millisecond latency and robust relevance scoring using BM25 and semantic embeddings. Additionally, the `headroom-proxy` Rust crate offers a performant transparent reverse proxy fronting the Python proxy with advanced routing and live-zone compression support.

---

## Rust Tokenizer Registry

The Rust tokenizer registry unifies token counting across various LLM providers with exactness aligned to their specific tokenizers or fallback heuristic approximations.

### Architecture and Implementations

- **Registry Pattern**: The registry maintains tokenizer instances keyed by model names, providing lookup and caching to minimize startup overhead.
- **`tiktoken` Integration**: Implemented via `tiktoken-rs`, this provides precise token counting matching OpenAI GPT models. It guarantees byte-exact parity with upstream tokenization behavior [crates/headroom-core/Cargo.toml:16]().
- **HuggingFace Tokenizers**: Supports models like Llama and Mistral by loading HF tokenizer JSON files via the `tokenizers` crate [crates/headroom-core/Cargo.toml:20](). It uses the `hf-hub` crate with `rustls` for secure, static-linkable model fetching [crates/headroom-core/Cargo.toml:21-25]().
- **Estimator Fallback**: A heuristic tokenizer fallback computes approximate token counts when no direct tokenizer is available, preventing system failures for unknown models.

### Tokenization Resolution Data Flow

```mermaid
graph TD
    A["Request: count_tokens(text, model)"] --> B{"Registry Lookup"}
    B -- "Match Found" --> C["Cached Tokenizer"]
    B -- "Miss" --> D{"Model Type?"}
    
    D -- "openai/*" --> E["tiktoken-rs Loader"]
    D -- "hf/*" --> F["tokenizers (HF) Loader"]
    D -- "Unknown" --> G["Estimator Fallback"]
    
    E --> H["TokenCount Result"]
    F --> H
    G --> H
    C --> H
```
**Sources:** [crates/headroom-core/Cargo.toml:16-25](), [crates/headroom-core/src/lib.rs:10]()

---

## Relevance Engine

The relevance engine scores how pertinent snippets or documents are relative to a given context. It supports traditional fuzzy keyword matching and advanced semantic embedding-based similarity.

### Supported Scorers

| Scorer            | Implementation & Characteristics                                                     | Usage Context                                    |
|-------------------|-------------------------------------------------------------------------------------|-------------------------------------------------|
| **BM25**          | `BM25Scorer` — efficient keyword matching with TF-IDF and length normalization. | Exact text matches, identifiers, UUIDs. [crates/headroom-core/src/relevance/bm25.rs:1-10]() |
| **Embedding**     | `EmbeddingScorer` — uses BAAI/bge-small-en-v1.5 via `fastembed-rs`. | Semantic similarity beyond exact keywords. [crates/headroom-core/src/relevance/embedding.rs:35-42]() |
| **Hybrid**        | `HybridScorer` — fuses BM25 and Embedding signals with adaptive weighting. | Best-of-both-worlds for diverse snippets. [crates/headroom-core/src/relevance/hybrid.rs:1-10]() |

### Embeddings Implementation Details

The `EmbeddingScorer` uses the `BAAI/bge-small-en-v1.5` model by default [crates/headroom-core/src/relevance/embedding.rs:71-75](). It wraps the `TextEmbedding` struct from `fastembed` (the Rust port of the Python library) [crates/headroom-core/Cargo.toml:49-55](). To ensure thread safety and handle the underlying ONNX session, it is managed within a `Mutex` [crates/headroom-core/src/relevance/embedding.rs:49-55]().

The `score_batch` function optimizes performance by encoding items and context in a single batch, saving model dispatch overhead [crates/headroom-core/src/relevance/embedding.rs:159-162](). The system includes an `onnx_cpu` guard to verify AVX2 support on x86 platforms before initializing the ONNX Runtime, falling back to non-ML detection if instructions are missing [crates/headroom-core/src/onnx_cpu.rs:1-20](), [crates/headroom-core/src/transforms/magika_detector.rs:60-62]().

**Sources:** [crates/headroom-core/src/relevance/mod.rs:1-65](), [crates/headroom-core/src/relevance/embedding.rs:1-175](), [crates/headroom-core/src/relevance/bm25.rs:1-10](), [crates/headroom-core/Cargo.toml:49-55]()

---

## High-Performance Proxy (`headroom-proxy` crate)

The `headroom-proxy` is a transparent reverse proxy implemented using `axum` [crates/headroom-proxy/src/proxy.rs:7-12](). It handles LLM-shaped requests, applying live-zone compression before forwarding to upstreams like Anthropic, OpenAI, or AWS Bedrock.

### Core Architecture & State

The proxy maintains an `AppState` which includes:
- **`Config`**: Shared proxy configuration including timeouts and upstream URLs [crates/headroom-proxy/src/proxy.rs:53]().
- **`reqwest::Client`**: Optimized client with specific timeouts and redirect policies [crates/headroom-proxy/src/proxy.rs:87-96]().
- **`DriftState`**: An LRU-based detector that tracks structural hashes of requests to detect cache-busting drift [crates/headroom-proxy/src/proxy.rs:63-68](). It has a capacity of 1000 sessions [crates/headroom-proxy/src/proxy.rs:83]().
- **`vertex_token_source`**: An `Arc<dyn TokenSource>` used by Vertex routes to resolve GCP ADC bearer tokens [crates/headroom-proxy/src/proxy.rs:69-75]().

### Request Processing & Compression

The proxy classifies request paths to determine if they are compressible. Supported endpoints include:
- `POST /v1/messages` (Anthropic) [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:7-8]()
- `POST /v1/chat/completions` (OpenAI) [crates/headroom-proxy/src/proxy.rs:152-154]()

For Anthropic requests, the `compress_anthropic_request` function checks the `CompressionMode` [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:149-155](). If set to `LiveZone`, it invokes the `headroom_core` dispatcher to perform byte-range surgery on the live zone of the request, ensuring that bytes outside the rewritten block round-trip byte-equal [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:22-28]().

### Proxy Component Mapping

```mermaid
graph TD
    subgraph "headroom-proxy (Rust Crate)"
        A["build_app() [crates/headroom-proxy/src/proxy.rs:140]"] --> B["Router"]
        B --> C["healthz [crates/headroom-proxy/src/proxy.rs:142]"]
        B --> D["handle_metrics [crates/headroom-proxy/src/proxy.rs:151]"]
        B --> E["catch_all / forward_http [crates/headroom-proxy/src/proxy.rs:157]"]
    end

    subgraph "Compression Pipeline"
        E --> F["compress_anthropic_request() [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:149]"]
        F -- "LiveZone Mode" --> G["compress_anthropic_live_zone() [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:22]"]
    end

    subgraph "headroom-core (Logic)"
        G
        H["classify_auth_mode() [crates/headroom-proxy/src/proxy.rs:33]"]
    end
    
    E -.-> H
```

### Proxy Data Flow Sequence

```mermaid
sequenceDiagram
    participant C as "Client"
    participant P as "headroom-proxy::proxy"
    participant L as "live_zone_anthropic"
    participant U as "Upstream (Anthropic/Bedrock)"

    C->>P: "POST /v1/messages"
    P->>P: "classify_auth_mode()"
    P->>L: "compress_anthropic_request(body)"
    L->>L: "resolve_frozen_count()"
    L-->>P: "Outcome::Compressed { body, ... }"
    P->>P: "build_forward_request_headers()"
    P->>U: "Forwarded Request (SigV4 if Bedrock)"
    U-->>P: "200 OK"
    P->>C: "Streamed Response"
```

**Sources:** [crates/headroom-proxy/src/proxy.rs:1-160](), [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:1-170](), [crates/headroom-proxy/src/config.rs:1-170](), [crates/headroom-proxy/src/bedrock/invoke_streaming.rs:117-152]()

---

## Cache Stabilization & Normalization

To maximize prompt cache hit rates, the proxy performs "Cache Stabilization" logic before forwarding requests [crates/headroom-proxy/src/cache_stabilization/mod.rs:1-17]().

- **`tool_def_normalize`**: Deterministically sorts tool definitions and JSON schema keys using MD5 of canonical JSON as a fallback sort key for unnamed tools [crates/headroom-proxy/src/cache_stabilization/tool_def_normalize.rs:52-54]().
- **`anthropic_cache_control`**: Auto-inserts `cache_control` markers for PAYG requests to enable upstream caching without manual client configuration [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:49-51]().
- **`drift_detector`**: Uses SHA-256 fingerprints of the "hot zone" (system prompts, tools, early messages) to alert when consecutive requests in a session change these static elements [crates/headroom-proxy/src/proxy.rs:20-22](), [crates/headroom-proxy/src/proxy.rs:71-72]().

**Sources:** [crates/headroom-proxy/src/cache_stabilization/mod.rs:1-62](), [crates/headroom-proxy/src/proxy.rs:63-68](), [crates/headroom-proxy/src/cache_stabilization/tool_def_normalize.rs:1-60]()

---

## Summary

The Rust tokenizer registry, relevance scoring engine, and transparent proxy enhance Headroom’s real-time optimization capabilities by:
- Providing consistent, precise tokenizer implementations with `tiktoken-rs` and `tokenizers`.
- Offering a hybrid relevance ranking that balances exact keyword matches and semantic similarity via `fastembed`.
- Operating a high-performance reverse proxy using `axum` and `tokio` that performs live-zone compression, SigV4 signing for Bedrock [crates/headroom-proxy/src/bedrock/invoke_streaming.rs:63](), and cache stabilization.
- Ensuring safety via a "passthrough-on-error" contract where any compression failure results in forwarding the original body [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:79-81]().

**Sources:** [crates/headroom-proxy/Cargo.toml:1-120](), [crates/headroom-core/Cargo.toml:1-120](), [crates/headroom-proxy/src/proxy.rs:1-134]()

---

# Page: Realignment: Rust Migration Roadmap

# Realignment: Rust Migration Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [RUST_DEV.md](RUST_DEV.md)
- [benchmarks/bench_transforms.py](benchmarks/bench_transforms.py)
- [benchmarks/conftest.py](benchmarks/conftest.py)
- [benchmarks/proxy_mode_benchmark.py](benchmarks/proxy_mode_benchmark.py)
- [benchmarks/run_benchmarks.py](benchmarks/run_benchmarks.py)
- [crates/headroom-core/Cargo.toml](crates/headroom-core/Cargo.toml)
- [crates/headroom-proxy/Cargo.toml](crates/headroom-proxy/Cargo.toml)
- [crates/headroom-proxy/src/bedrock/invoke.rs](crates/headroom-proxy/src/bedrock/invoke.rs)
- [crates/headroom-proxy/src/bedrock/invoke_streaming.rs](crates/headroom-proxy/src/bedrock/invoke_streaming.rs)
- [crates/headroom-proxy/src/bedrock/mod.rs](crates/headroom-proxy/src/bedrock/mod.rs)
- [crates/headroom-proxy/src/cache_stabilization/mod.rs](crates/headroom-proxy/src/cache_stabilization/mod.rs)
- [crates/headroom-proxy/src/cache_stabilization/tool_def_normalize.rs](crates/headroom-proxy/src/cache_stabilization/tool_def_normalize.rs)
- [crates/headroom-proxy/src/compression/anthropic.rs](crates/headroom-proxy/src/compression/anthropic.rs)
- [crates/headroom-proxy/src/compression/live_zone_anthropic.rs](crates/headroom-proxy/src/compression/live_zone_anthropic.rs)
- [crates/headroom-proxy/src/compression/live_zone_openai.rs](crates/headroom-proxy/src/compression/live_zone_openai.rs)
- [crates/headroom-proxy/src/compression/live_zone_responses.rs](crates/headroom-proxy/src/compression/live_zone_responses.rs)
- [crates/headroom-proxy/src/compression/mod.rs](crates/headroom-proxy/src/compression/mod.rs)
- [crates/headroom-proxy/src/config.rs](crates/headroom-proxy/src/config.rs)
- [crates/headroom-proxy/src/lib.rs](crates/headroom-proxy/src/lib.rs)
- [crates/headroom-proxy/src/proxy.rs](crates/headroom-proxy/src/proxy.rs)
- [crates/headroom-proxy/tests/common/mod.rs](crates/headroom-proxy/tests/common/mod.rs)
- [crates/headroom-proxy/tests/integration_compression.rs](crates/headroom-proxy/tests/integration_compression.rs)
- [crates/headroom-proxy/tests/integration_schema_sort.rs](crates/headroom-proxy/tests/integration_schema_sort.rs)

</details>



The **REALIGNMENT** initiative represents a major architectural shift in Headroom, moving from the Python-based Intelligent Context Manager (ICM) to a high-performance Rust transparent proxy. This migration is designed to significantly improve throughput, memory safety, and cache hit stability by applying compression exclusively to the "live zone" — the mutable, recent parts of an LLM request — while preserving the "sacred" stable parts byte-for-byte for compatibility with upstream prompt caches.

## Purpose and Scope

This page documents the REALIGNMENT plan encompassing:

- The nine-phase migration roadmap from a Python proxy to a Rust-native proxy.
- The core architectural invariants that govern compression and byte fidelity.
- The key implementation components in Rust proxy and compression dispatchers.
- The current progress and the forthcoming migration milestones.

The replacement of the Python `IntelligentContextManager` (ICM) with a Rust proxy component performing selective "byte-range surgery" on requests enables a far leaner, faster, and error-safe service with fidelity guarantees to upstream prompt caches.

## Architectural Invariants

Three fundamental invariants underpin the REALIGNMENT architecture:

1. **Passthrough-Sacred**  
   All non-live-zone data ("sacred" prefix/suffix) is forwarded byte-identical to upstream. The proxy does not re-serialize this content; instead, it uses `serde_json::value::RawValue` to capture the original byte slice. This preserves whitespace, key order, and Unicode escape preferences, which are crucial for prompt cache stability [Cargo.toml:42-48]().

2. **Live-Zone-Only Compression**  
   Compression mutations are strictly limited to the "live zone" — the latest user message and outputs from tools/function calls. Historical messages and system/tool definitions are frozen and never mutated once upstream-cached [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:15-18]().

3. **Auth-Mode Policy Gates**  
   The compression and normalization transforms are gated by `AuthMode` classification (PAYG, OAuth, Subscription). For example, Subscription and OAuth modes bypass certain byte-mutating cache alignment passes (like tool-array sorting) to avoid looking like cache-evasion to upstream providers [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:140-147]().

Sources: [Cargo.toml:42-48](), [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:15-18](), [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:140-147]().

## Nine-Phase Migration Roadmap

The migration is broken down into distinct phases, each building on the last for incremental delivery and verification.

| Phase | Name | Description |
| :--- | :--- | :--- |
| 1 | **Lockdown** | Rust proxy introduced as a transparent pass-through fronting the existing Python proxy. No compression applied; behaves as a pure HTTP proxy [crates/headroom-proxy/Cargo.toml:8-9](). |
| 2 | **Live-zone** | Live-zone compression dispatcher enabled for Anthropic `/v1/messages`. Compression limited to latest mutable blocks only [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:21-28](). |
| 3 | **Rust proxy** | Implementation of native Rust core types and compression transform traits [crates/headroom-core/Cargo.toml:1-8](). |
| 4 | **Bedrock/Vertex** | Support for AWS Bedrock and Google Vertex AI: native SigV4 signing, event-stream translation, and ADC token source injection [crates/headroom-proxy/src/bedrock/invoke.rs:1-20](), [crates/headroom-proxy/src/bedrock/invoke_streaming.rs:1-10](). |
| 5 | **Cache stabilization** | Deterministic sorting of tool definitions and schema keys to stabilize prompt caches [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:52-54](). |
| 6 | **Auth-mode** | Deployment of `AuthMode` policy enforcement gates with per-mode compression policies [crates/headroom-proxy/src/config.rs:122-156](). |
| 7 | **RTK** | Real-Time Tracking: Integration of feedback loops to dynamically improve compression via runtime telemetry. |
| 8 | **Python Retirement** | Decommission Python proxy; Rust proxy runs fully standalone. |
| 9 | **Test infra** | Parity testing and validation of byte-for-byte output equivalence using `headroom-parity` [RUST_DEV.md:168-175](). |

### Phases and Dependencies Diagram

```mermaid
graph TD
    Lockdown["Phase 1: Lockdown (Passthrough Proxy)"]
    LiveZone["Phase 2: Live-Zone Compression"]
    RustProxy["Phase 3: Rust Native Core"]
    BedrockVertex["Phase 4: Bedrock/Vertex Support"]
    CacheStab["Phase 5: Cache Stabilization"]
    AuthMode["Phase 6: AuthMode Enforcement"]
    RTK["Phase 7: Real-Time Tracking (RTK)"]
    PyRetire["Phase 8: Python Proxy Retirement"]
    TestInfra["Phase 9: Test Infrastructure"]

    Lockdown --> LiveZone --> RustProxy --> BedrockVertex --> CacheStab --> AuthMode --> RTK --> PyRetire --> TestInfra
```

Sources: [crates/headroom-proxy/src/proxy.rs:29-33](), [crates/headroom-proxy/src/bedrock/invoke.rs:1-70](), [RUST_DEV.md:168-175]().

## Implementation Details

### Request Flow and Data Path

The Rust proxy, built with the `axum` web framework, intercepts incoming HTTP requests. LLM requests to compressible paths (e.g., `/v1/messages` for Anthropic) get routed to specialized live-zone dispatchers.

#### Components and Their Roles

```mermaid
graph TD
    Client["Client Request"] --> Router["axum::Router (build_app)"]
    Router -->|"/healthz"| Health["health.rs"]
    Router -->|"/v1/messages"| AnthropicDispatcher["compression/live_zone_anthropic.rs"]
    Router -->|"/model/{id}/invoke"| BedrockDispatcher["bedrock/invoke.rs"]
    
    subgraph "Compression Pipeline"
        AnthropicDispatcher --> FrozenCount["resolve_frozen_count()"]
        AnthropicDispatcher --> LiveZoneDispatch["compress_anthropic_request()"]
    end
    
    subgraph "Bedrock Logic"
        BedrockDispatcher --> SigV4["sign_request()"]
        BedrockDispatcher --> Credentials["bedrock_credentials"]
    end
    
    LiveZoneDispatch --> Forwarder["reqwest::Client"]
    SigV4 --> Forwarder
```

Sources: [crates/headroom-proxy/src/proxy.rs:140-160](), [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:149-170](), [crates/headroom-proxy/src/bedrock/invoke.rs:53-56]().

### Byte-Range Surgery for Passthrough-Sacred

To maintain byte-fidelity of the sacred parts of the request, the Rust proxy utilizes `serde_json` with `arbitrary_precision` and `raw_value` features enabled [Cargo.toml:35-48](). This ensures that unmutated JSON fragments, such as historical messages, are forwarded to the upstream exactly as received, preventing prompt cache misses caused by re-serialization differences [Cargo.toml:42-48]().

### Auth-Mode Policy Enforcement

The proxy classifies every request into an `AuthMode` (Payg, OAuth, or Subscription) using `classify_auth_mode` [crates/headroom-proxy/src/proxy.rs:33](). This classification is stored in the request extensions and used by handlers to enforce `CompressionPolicy` [crates/headroom-proxy/src/config.rs:122-144]().

- **Policy Enforcement Flag**: The `AuthModePolicyEnforcement` config allows operators to toggle whether per-mode policies are strictly enforced [crates/headroom-proxy/src/config.rs:145-169]().
- **Drift Detection**: The proxy maintains a `DriftState` using an LRU cache to track structural hashes of sessions, allowing it to observe and log cache-bust drift [crates/headroom-proxy/src/proxy.rs:63-75]().

### Current Progress and Upcoming Work

- **Completed**: Phase 1 (Lockdown), Phase 2 (Live-zone skeleton), Phase 3 (Rust core library).
- **In Progress**: Phase 4 (Bedrock/Vertex support). The `handle_invoke` and `handle_invoke_streaming` handlers are implemented for Bedrock, supporting SigV4 signing and EventStream parsing [crates/headroom-proxy/src/bedrock/invoke.rs:129-138](), [crates/headroom-proxy/src/bedrock/invoke_streaming.rs:117-126]().
- **Upcoming**: Phase 6 (Full AuthMode enforcement) and Phase 8 (Python retirement).

---

### Mapping System Concepts to Code Entities

```mermaid
graph TD
    Concept_AuthMode["AuthMode Policy"] --- Code_AuthMode["headroom_core::auth_mode::AuthMode"]
    Concept_Surgery["Byte-Range Surgery"] --- Code_RawValue["serde_json::value::RawValue"]
    Concept_Config["Proxy Configuration"] --- Code_Config["headroom_proxy::config::Config"]
    Concept_Bedrock["Bedrock Handler"] --- Code_Bedrock["headroom_proxy::bedrock::invoke::handle_invoke"]
    Concept_AppState["Shared State"] --- Code_AppState["headroom_proxy::proxy::AppState"]
```

Sources: [crates/headroom-proxy/src/proxy.rs:33](), [Cargo.toml:42-48](), [crates/headroom-proxy/src/config.rs:1](), [crates/headroom-proxy/src/bedrock/invoke.rs:129](), [crates/headroom-proxy/src/proxy.rs:52]().

---

## Summary

The REALIGNMENT initiative establishes a robust and modular roadmap to shift Headroom's core request compression and forwarding infrastructure from Python to Rust. By preserving sacred data exactly, restricting compression to the live zone, and gating transforms with auth-mode policies, the migration ensures feature parity with better performance and reliability.

Sources: [crates/headroom-proxy/src/proxy.rs:29-75](), [crates/headroom-proxy/src/compression/live_zone_anthropic.rs:126-171](), [crates/headroom-proxy/src/bedrock/invoke.rs:1-75](), [crates/headroom-proxy/src/bedrock/invoke_streaming.rs:1-50](), [crates/headroom-proxy/src/config.rs:120-170]().

---

# Page: Development & Contributing

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/act/docker-version.json](.github/act/docker-version.json)
- [.github/act/pr-governance-invalid.json](.github/act/pr-governance-invalid.json)
- [.github/act/pr-governance-valid.json](.github/act/pr-governance-valid.json)
- [.github/act/release-published.json](.github/act/release-published.json)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/eval.yml](.github/workflows/eval.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.release-please-config.json](.release-please-config.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [codecov.yml](codecov.yml)
- [crates/headroom-proxy/tests/e2e_real.rs](crates/headroom-proxy/tests/e2e_real.rs)
- [crates/headroom-py/Cargo.toml](crates/headroom-py/Cargo.toml)
- [docker-bake.hcl](docker-bake.hcl)
- [docs/README.md](docs/README.md)
- [docs/content/docs/releases.mdx](docs/content/docs/releases.mdx)
- [headroom/_ort.py](headroom/_ort.py)
- [headroom/cli/copilot_auth.py](headroom/cli/copilot_auth.py)
- [headroom/release_version.py](headroom/release_version.py)
- [scripts/changelog-gen.py](scripts/changelog-gen.py)
- [scripts/install-git-hooks.sh](scripts/install-git-hooks.sh)
- [scripts/tests/test_changelog_gen.py](scripts/tests/test_changelog_gen.py)
- [scripts/validate-workflows.sh](scripts/validate-workflows.sh)
- [tests/test_cli/test_copilot_auth.py](tests/test_cli/test_copilot_auth.py)
- [tests/test_install/test_paths.py](tests/test_install/test_paths.py)
- [tests/test_release_version.py](tests/test_release_version.py)
- [tests/test_release_workflows.py](tests/test_release_workflows.py)
- [tests/test_transforms/test_ort_dylib.py](tests/test_transforms/test_ort_dylib.py)

</details>



This page provides technical guidance for developers contributing to Headroom. It covers development environment setup, testing workflows, CI/CD pipelines, and architectural principles that guide design decisions. Headroom is a high-performance system combining a Python frontend with a Rust core, necessitating a setup that handles both ecosystems.

---

## Development Environment Setup

### Requirements & Tooling
Headroom supports Python 3.10 through 3.13 [.github/workflows/ci.yml:34](). Development requires **Node 18+** for commitlint hooks [CONTRIBUTING.md:95]() and the **Rust toolchain** (specifically version 1.95.0 or 1.96.0) to compile the performance-critical extension modules [.github/workflows/rust.yml:53](), [.github/workflows/ci.yml:107]().

### Local Setup Workflow
The recommended workflow uses `uv` for dependency management or a standard `venv`. Running `scripts/install-git-hooks.sh` is mandatory for contributors to ensure local checks match CI gates [CONTRIBUTING.md:76]().

```bash
git clone https://github.com/chopratejas/headroom.git
cd headroom
python -m venv .venv && source .venv/bin/activate
python -m pip install --upgrade pip
# Builds the Rust extension 'headroom._core' via maturin
python -m pip install -e ".[dev,relevance,proxy]"
# Install pre-commit, commit-msg, and pre-push hooks
./scripts/install-git-hooks.sh
```

The `install-git-hooks.sh` script sets up a `pre-push` hook that runs `make ci-precheck`, catching failures like `cargo fmt` drift or lint violations before they reach GitHub.

For detailed instructions on multi-version testing and coverage requirements, see [Development Setup & Testing](#11.1).

**Sources:** [CONTRIBUTING.md:89-104](), [.github/workflows/ci.yml:1-119](), [.github/workflows/rust.yml:45-63]()

---

## Testing & Evaluation Strategy

### Test Suites
Headroom employs a multi-tiered testing strategy:
- **Core Tests**: Unit and integration tests for transformation logic and CLI [CONTRIBUTING.md:98]().
- **Rust Parity Tests**: Nightly jobs ensuring the Rust implementation of `SmartCrusher` behaves identically to the Python reference [.github/workflows/rust.yml:125-150]().
- **Evaluation Suite**: A specialized suite in `headroom/evals/` that measures compression ratios and CCR (Compress-Cache-Retrieve) lossless integrity [.github/workflows/eval.yml:47-56]().
- **Release Smoke Tests**: Runtime gates that install built wheels into representative customer environments to verify `headroom._core` imports before publishing [.github/workflows/release.yml:51-55]().

### Contribution Requirements
Every bug fix must include a reproduction and a test that fails before the fix [CONTRIBUTING.md:27-31](). PRs require a **"Real behavior proof"**—terminal output or logs proving the change works in a live environment, not just in mocks [CONTRIBUTING.md:34-46]().

**Sources:** [CONTRIBUTING.md:25-46](), [.github/workflows/eval.yml:1-135](), [tests/test_release_workflows.py:51-64]()

---

## CI/CD Pipeline

The CI/CD architecture is designed for speed and safety, using parallel shards and a "build-once" philosophy for the Rust extension.

### Pipeline Architecture
1. **Lint & Change Detection**: Skips heavy work for docs-only changes [.github/workflows/ci.yml:39-72]().
2. **Build Wheel**: Compiles the Rust extension once using a fast `ci` profile and shares it as an artifact [.github/workflows/ci.yml:97-120]().
3. **Parallel Sharding**: Tests are split into 4 parallel shards using `pytest-split` to minimize wall-clock time [.github/workflows/ci.yml:154-157]().
4. **Automated Releases**: Managed via `release-please` and `release.yml`. Merging a release PR triggers a multi-package publish to PyPI, npm, and GHCR [.github/workflows/release.yml:28-36]().

### High-Level CI/CD Flow
```mermaid
graph TD
    subgraph "Local Checks"
        [scripts/install-git-hooks.sh] --> GitHooks["pre-commit / pre-push"]
    end

    subgraph "GitHub Actions CI (.github/workflows/ci.yml)"
        Changes["changes (paths-filter)"] --> BuildWheel["build-wheel (maturin)"]
        BuildWheel --> TestShards["test (4 shards)"]
        BuildWheel --> Lint["lint (ruff/mypy)"]
    end

    subgraph "Release Pipeline (.github/workflows/release.yml)"
        ReleaseTrigger["release: published"] --> DetectVer["detect-version"]
        DetectVer --> BuildWheels["build-wheels (cross-platform)"]
        BuildWheels --> SmokeTest["smoke-import-wheels"]
        SmokeTest --> Publish["publish-pypi / publish-npm"]
    end

    GitHooks -->|git push| Changes
    TestShards -->|Merge Release PR| ReleaseTrigger
```

For detailed workflow definitions and gate requirements, see [CI/CD Pipeline](#11.2).

**Sources:** [.github/workflows/ci.yml:1-196](), [.github/workflows/release.yml:1-122](), [docs/content/docs/releases.mdx:63-76]()

---

## Architecture & Design Principles

### Core Invariants
- **Safety First**: Never drop user/assistant content. Prefer false negatives (no compression) over data loss [CONTRIBUTING.md:129]().
- **Performance**: P99 latency for transforms must remain under 50ms [CONTRIBUTING.md:131]().
- **No OpenSSL Dependency**: To ensure cross-platform wheel portability, the build tree is gated to prevent `openssl-sys` from being pulled, favoring `rustls` [tests/test_release_workflows.py:80-97]().

### Mapping Values to Code
The following diagram bridges high-level architectural goals to the specific code entities responsible for them.

```mermaid
graph LR
    subgraph "Natural Language Goals"
        LowLatency["'Low Latency (<50ms)'"]
        Safety["'Safety: No Data Loss'"]
        Portability["'Cross-Platform Portability'"]
    end

    subgraph "Code Entity Space"
        RustSC["SmartCrusher (crates/headroom-py)"]
        TransPipe["TransformPipeline (headroom/transforms/pipeline.py)"]
        NoSSL["test_no_openssl_sys (tests/test_release_workflows.py)"]
        Maturin["pyproject.toml (maturin build)"]
    end

    LowLatency --> RustSC
    Safety --> TransPipe
    Portability --> NoSSL
    Portability --> Maturin
```

For a deep dive into the "Safety First" implementation and performance benchmarks, see [Architecture & Design Principles](#11.3).

**Sources:** [CONTRIBUTING.md:127-132](), [tests/test_release_workflows.py:80-104](), [.github/workflows/rust.yml:88-93]()

---

## Coding Standards

| Standard | Requirement | Tooling |
| :--- | :--- | :--- |
| **Linting** | PEP 8, 100 char line limit | `ruff==0.15.17` [.github/workflows/ci.yml:89-91]() |
| **Typing** | Strict type hints for public APIs | `mypy==1.20.2` [.github/workflows/ci.yml:89-95]() |
| **Commits** | Conventional Commits | `commitlint` [CONTRIBUTING.md:85]() |
| **Documentation** | Google-style docstrings | Manual Review [CONTRIBUTING.md:123]() |

**Sources:** [CONTRIBUTING.md:121-126](), [.github/workflows/ci.yml:89-95]()

---

## Child Pages
- [Development Setup & Testing](#11.1) — Detailed local environment and test execution guide.
- [CI/CD Pipeline](#11.2) — Deep dive into GitHub Actions and release automation.
- [Architecture & Design Principles](#11.3) — Core philosophies and system invariants.

---

# Page: Development Setup & Testing

# Development Setup & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.memory.yml](.devcontainer/docker-compose.memory.yml)
- [.devcontainer/memory-stack/devcontainer.json](.devcontainer/memory-stack/devcontainer.json)
- [.devcontainer/post-create.sh](.devcontainer/post-create.sh)
- [.gitattributes](.gitattributes)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/act/docker-version.json](.github/act/docker-version.json)
- [.github/act/pr-governance-invalid.json](.github/act/pr-governance-invalid.json)
- [.github/act/pr-governance-valid.json](.github/act/pr-governance-valid.json)
- [.github/act/release-published.json](.github/act/release-published.json)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/devcontainers.yml](.github/workflows/devcontainers.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/eval.yml](.github/workflows/eval.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [codecov.yml](codecov.yml)
- [crates/headroom-proxy/tests/e2e_real.rs](crates/headroom-proxy/tests/e2e_real.rs)
- [docs/README.md](docs/README.md)
- [headroom/_ort.py](headroom/_ort.py)
- [headroom/cli/copilot_auth.py](headroom/cli/copilot_auth.py)
- [scripts/install-git-hooks.sh](scripts/install-git-hooks.sh)
- [scripts/validate-workflows.sh](scripts/validate-workflows.sh)
- [tests/test_cli/test_copilot_auth.py](tests/test_cli/test_copilot_auth.py)
- [tests/test_transforms/test_ort_dylib.py](tests/test_transforms/test_ort_dylib.py)
- [tests/test_transforms/test_tree_sitter_thread_safety.py](tests/test_transforms/test_tree_sitter_thread_safety.py)

</details>



This document covers the local development environment setup, testing strategy, and quality assurance processes for contributing to Headroom. It explains how to install dependencies, run tests across Python versions, and use the evaluation framework to validate compression quality.

---

## Overview

Headroom is a context optimization layer that supports Python 3.10 through 3.13 [.github/workflows/ci.yml:12](). It utilizes a modular dependency structure with optional extras for specialized features like proxying, relevance scoring, and framework integrations. The testing strategy combines fast-running unit tests, Rust/Python parity checks, and a comprehensive agent-evals framework for validating compression quality against real LLM benchmarks.

---

## Development Environment Setup

### Initial Setup Workflow

The local development setup ensures a fully working environment with Rust extensions, Python dependencies, and development tooling.

```mermaid
graph TB
    Clone["git clone headroom"]
    VEnv["Create venv<br/>`python -m venv .venv`"]
    Activate["Activate venv<br/>`source .venv/bin/activate`"]
    InstallRust["Install Rust Toolchain v1.96.0"]
    InstallDeps["`pip install -e '.[dev,relevance,proxy]'`"]
    Verify["`make verify-rust-core`"]

    Clone --> VEnv
    VEnv --> Activate
    Activate --> InstallRust
    InstallRust --> InstallDeps
    InstallDeps --> Verify
```

This workflow ensures the Rust-based core extension (`headroom._core`) is built and linked properly as part of the editable Python package installation.

**Sources:** [CONTRIBUTING.md:91-99](), [Makefile:65-71](), [.github/workflows/ci.yml:107-115]()

### Rust Core Extension (`headroom._core`)

Headroom’s compression logic relies on a Rust extension for performance. 
- The Rust toolchain version is pinned to 1.96.0 [.github/workflows/ci.yml:107]().
- The extension is compiled via `maturin` during package installation [.github/workflows/ci.yml:113-114]().
- **Verification:** Run `make verify-rust-core` to execute a one-liner that builds the extension and verifies the Python import `from headroom._core import SmartCrusher` [Makefile:65-71]().

**Sources:** [Makefile:65-71](), [.github/workflows/rust.yml:88-97](), [.github/workflows/eval.yml:42-45]()

---

## Test Organization & Strategy

### Testing Layers

Headroom employs a layered testing strategy addressing Python, Rust, and integration aspects:

| Test Suite | Command | Description |
|------------|---------|-------------|
| **Core Python** | `uv run pytest` | Validates transforms and core logic [CONTRIBUTING.md:79](). |
| **Rust Workspace** | `make test` | Runs unit tests for all Rust crates [Makefile:36-37](). |
| **Parity Harness** | `make test-parity` | Ensures Python and Rust implementations of `SmartCrusher` behave identically [Makefile:39-45](). |
| **Agent Evals** | `python -m headroom.evals` | Validates compression quality/accuracy using LLM-as-a-judge [.github/workflows/eval.yml:82](). |
| **Real E2E** | `HEADROOM_E2E=1 cargo test` | Full chain: Rust Proxy → Python Proxy → Real LLM API [crates/headroom-proxy/tests/e2e_real.rs:1-10](). |

### Agent-Evals Accuracy A/B Framework

Headroom includes a specialized evaluation framework to validate that compression does not degrade LLM performance.

- **CCR Round-trip:** A zero-cost gate that ensures data can be compressed and retrieved without loss [.github/workflows/eval.yml:47-56]().
- **Tier 1 Suite:** A comprehensive benchmark (~$3-5 cost) that tests information retention and tool-calling accuracy across providers like OpenAI and Anthropic [.github/workflows/eval.yml:85-129]().
- **Fidelity Recall:** A synthetic report measuring the average compression ratio vs. information retention recall [.github/workflows/eval.yml:135-145]().

**Sources:** [.github/workflows/eval.yml:1-153](), [Makefile:109-127]()

---

## Local Development Workflow

### Pre-push Verification

To minimize CI failures, developers should run the `ci-precheck` target before pushing code. This mirrors the GitHub Actions environment locally.

```bash
make ci-precheck
```
This command executes:
1. `ci-precheck-rust`: Formatting, clippy, and crate tests [Makefile:100-104]().
2. `ci-precheck-python`: Tests for `SmartCrusher`, `CCR`, and `TOIN` integration [Makefile:109-127]().
3. `ci-precheck-commitlint`: Validates commit messages against conventional commit standards [Makefile:130-141]().

### Dev Containers

Headroom provides two Dev Container configurations for isolated development:
1. **Default:** Python 3.12, `uv`, and Node.js [.devcontainer/devcontainer.json]().
2. **Memory Stack:** Adds sidecar containers for `Qdrant` and `Neo4j` to test advanced memory features [.devcontainer/memory-stack/devcontainer.json]().

**Sources:** [CONTRIBUTING.md:105-113](), [.devcontainer/post-create.sh:1-84]()

---

## Code Quality & Standards

### Quality Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        Linting["Linting & Formatting"]
        Types["Type Safety"]
        Safety["Safety Principles"]
    end
    
    subgraph "Code Entity Space"
        RUFF["Ruff (Python)"]
        MYPY["Mypy (Python)"]
        CLIPPY["Clippy (Rust)"]
        CONTRIB["CONTRIBUTING.md"]
    end

    Linting -- "Line length 100" --> RUFF
    Types -- "Public API hints" --> MYPY
    Linting -- "Workspace warnings" --> CLIPPY
    Safety -- "Safety First Policy" --> CONTRIB
```

- **Ruff:** Enforces PEP 8 and a 100-character line limit [CONTRIBUTING.md:122]().
- **Mypy:** Static type checking for the `headroom` package [.github/workflows/ci.yml:94-95]().
- **Safety First:** Core principle requiring that malformed content passes through unchanged and tool call/response pairs are never broken [CONTRIBUTING.md:129-130]().
- **Real Behavior Proof:** Every external PR must include evidence (logs/recordings) of the feature working against a live LLM provider [CONTRIBUTING.md:34-46]().

**Sources:** [CONTRIBUTING.md:1-134](), [.github/workflows/ci.yml:89-95](), [.github/workflows/rust.yml:57-62]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/act/docker-version.json](.github/act/docker-version.json)
- [.github/act/release-published.json](.github/act/release-published.json)
- [.github/scripts/pr-health-labels.py](.github/scripts/pr-health-labels.py)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/eval.yml](.github/workflows/eval.yml)
- [.github/workflows/pr-health.yml](.github/workflows/pr-health.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.release-please-config.json](.release-please-config.json)
- [crates/headroom-proxy/tests/e2e_real.rs](crates/headroom-proxy/tests/e2e_real.rs)
- [crates/headroom-py/Cargo.toml](crates/headroom-py/Cargo.toml)
- [docker-bake.hcl](docker-bake.hcl)
- [docs/README.md](docs/README.md)
- [docs/content/docs/releases.mdx](docs/content/docs/releases.mdx)
- [headroom/_ort.py](headroom/_ort.py)
- [headroom/release_version.py](headroom/release_version.py)
- [scripts/changelog-gen.py](scripts/changelog-gen.py)
- [scripts/ci/verify_hf_model_cache.py](scripts/ci/verify_hf_model_cache.py)
- [scripts/pr-governance.py](scripts/pr-governance.py)
- [scripts/tests/test_changelog_gen.py](scripts/tests/test_changelog_gen.py)
- [scripts/tests/test_ci_workflow.py](scripts/tests/test_ci_workflow.py)
- [scripts/tests/test_pr_governance.py](scripts/tests/test_pr_governance.py)
- [scripts/tests/test_pr_health_labels.py](scripts/tests/test_pr_health_labels.py)
- [scripts/tests/test_pr_health_workflow.py](scripts/tests/test_pr_health_workflow.py)
- [scripts/validate-workflows.sh](scripts/validate-workflows.sh)
- [tests/test_install/test_paths.py](tests/test_install/test_paths.py)
- [tests/test_release_version.py](tests/test_release_version.py)
- [tests/test_release_workflows.py](tests/test_release_workflows.py)
- [tests/test_transforms/test_ort_dylib.py](tests/test_transforms/test_ort_dylib.py)

</details>



## Purpose and Scope

This document details the CI/CD automation for Headroom, centered on GitHub Actions workflows that enforce code quality, validate multi-version compatibility, and coordinate building and publishing artifacts. The pipeline covers:

- Testing the core system and optional extras across Python versions 3.10–3.13.
- Specialized validation jobs for Agno and integration extras.
- Linting and type checking as quality gates.
- Building distributable wheels and npm packages.
- Coordinated versioning across Python SDK, TypeScript SDK, and Docker images.
- Publishing to PyPI, npm, GitHub Packages, and GHCR.
- Structural checks to ensure reproducible builds (e.g., no `openssl-sys` dependency).

**Sources:** [`.github/workflows/ci.yml:1-12`](), [`.github/workflows/release.yml:1-34`](), [`tests/test_release_workflows.py:43-66`]()

---

## Overview of Workflows

Headroom's CI/CD is divided into several specialized GitHub Actions workflows:

| Workflow | Trigger | Main Roles |
| :--- | :--- | :--- |
| **CI** | Push/PR to `main` | Linting, type checks, Rust extension build, parallelized pytest shards (Python 3.10-3.13). [`.github/workflows/ci.yml:14-23`]() |
| **Release** | `release: published` | Version calculation, artifact building (Python/npm), PyPI/npm publishing. [`.github/workflows/release.yml:27-36`]() |
| **Docker** | Workflow call / Release | Multi-arch (amd64/arm64) builds for 8 image variants including `slim` and `nonroot`. [`.github/workflows/docker.yml:47-64`]() |
| **Rust** | Push/PR to `crates/` | Cargo fmt, clippy, workspace tests, and cross-platform wheel builds via maturin. [`.github/workflows/rust.yml:3-22`]() |
| **Evaluation Suite** | Weekly / Manual | Cost-aware LLM evaluation, CCR round-trip losslessness, and tool schema compaction integrity. [`.github/workflows/eval.yml:3-12`]() |

**Sources:** [`.github/workflows/ci.yml:1-12`](), [`.github/workflows/release.yml:27-55`](), [`.github/workflows/docker.yml:3-24`](), [`.github/workflows/rust.yml:1-25`](), [`.github/workflows/eval.yml:1-12`]()

---

## CI Workflow: Testing Matrix and Gates

The CI workflow uses an intelligent parallel pipeline to minimize latency while maintaining high coverage.

### Key Implementation Details
- **Rust Compilation:** The Rust extension is compiled once using the `ci` cargo profile and shared via `actions/upload-artifact` to avoid redundant builds in test shards. [`.github/workflows/ci.yml:96-119`]()
- **Parallel Sharding:** Tests are split into 4 parallel shards using `pytest-split` across fresh runner VMs. [`.github/workflows/ci.yml:148-156`]()
- **Model Prefetching:** The `all-MiniLM-L6-v2` embedding model is downloaded once and cached to allow test shards to run in `HF_HUB_OFFLINE` mode. [`.github/workflows/ci.yml:120-147`]()
- **CPU-Only Torch:** To reduce runner load and artifact size (~2.5 GB vs ~100 MB), CI uses the CPU-only PyTorch index. [`.github/workflows/ci.yml:35-36`]()

### Quality Gate Hierarchy
```mermaid
graph TD
    subgraph "Phase 1: Validation"
        Changes["dorny/paths-filter"]
        Lint["ruff & mypy"]
    end

    subgraph "Phase 2: Build"
        Wheel["maturin build --profile ci"]
        Model["huggingface_hub snapshot_download"]
    end

    subgraph "Phase 3: Execution"
        Test1["pytest shard 1/4"]
        Test2["pytest shard 2/4"]
        Test3["pytest shard 3/4"]
        Test4["pytest shard 4/4"]
    end

    Changes --> Lint
    Changes --> Wheel
    Changes --> Model
    Wheel --> Test1 & Test2 & Test3 & Test4
    Model --> Test1 & Test2 & Test3 & Test4
```
**Sources:** [`.github/workflows/ci.yml:39-160`]()

---

## Release Workflow: Versioning and Publishing

The release pipeline implements a semantic versioning system managed by `headroom/release_version.py`.

### Versioning Logic
The system derives the next version based on:
1. **Canonical Version:** Read from `pyproject.toml`. [`headroom/release_version.py:212-217`]()
2. **Commit Classification:** Conventional commits (`feat!`, `feat`, `fix`) determine if the bump is `major`, `minor`, or `patch`. [`headroom/release_version.py:158-180`]()
3. **Manual Override:** Supports `MANUAL_VER` for specific release targets. [`headroom/release_version.py:201-210`]()

### Release Sequence
```mermaid
sequenceDiagram
    participant G as GitHub Event
    participant DV as detect-version
    participant B as build (npm/docs)
    participant BW as build-wheels (maturin)
    participant SIW as smoke-import-wheels
    participant P as publish (PyPI/NPM/GHCR)

    G->>DV: release: published
    DV->>B: version info
    B->>BW: sync manifests (scripts/version-sync.py)
    BW->>SIW: upload .whl
    SIW->>SIW: python -c "import headroom"
    SIW->>P: success gate
```
**Sources:** [`.github/workflows/release.yml:75-240`](), [`headroom/release_version.py:11-204`]()

---

## Docker Build Strategy

Headroom uses a fan-out strategy to build 16 distinct image combinations (8 variants × 2 architectures) natively.

### Image Matrix
- **Variants:** `runtime`, `nonroot`, `code`, `slim`, and their combinations. [`.github/workflows/docker.yml:53-61`]()
- **Architectures:** `linux/amd64` (ubuntu-24.04) and `linux/arm64` (ubuntu-24.04-arm). [`.github/workflows/docker.yml:62-64`]()

### Digest-Based Multi-Arch Manifests
The workflow builds each architecture in parallel and pushes by **digest** only. A final `docker-manifest` job stitches these digests into a single multi-arch tag. This avoids the overhead of QEMU emulation.
**Sources:** [`.github/workflows/docker.yml:34-46`](), [`.github/workflows/docker.yml:116-143`]()

---

## Structural Invariants and Security

The pipeline enforces several technical invariants to ensure stability and security:

1. **No OpenSSL Dependency:** A structural test ensures `openssl-sys` is not in the Rust dependency graph. This is achieved by forcing `rustls` for all TLS operations in `headroom-core`. [`tests/test_release_workflows.py:80-149`]()
2. **Glibc Compatibility:** The build process includes an audit of glibc symbol compatibility for Linux wheels to ensure they remain compatible with older `manylinux` environments. [`docs/content/docs/releases.mdx:88-89`]()
3. **Cosign Signing:** Docker images are signed using keyless Sigstore OIDC via `cosign`. [`.github/workflows/docker.yml:31`]()
4. **Permissions Pinning:** Workflows use explicit `permissions: contents: read` to mitigate token leakage risks. [`.github/workflows/rust.yml:31-36`]()

### Code Entity Association
| System Component | Code Entity / Path | Role in CI/CD |
| :--- | :--- | :--- |
| Version Sync | `scripts/version-sync.py` | Updates `pyproject.toml` and `package.json`. |
| Version Logic | `headroom/release_version.py` | Computes SemVer from Git history. |
| Build System | `maturin` | Compiles Rust `headroom-py` into Python wheels. |
| Test Runner | `pytest-split` | Shards tests across GitHub runners. |
| Docker Engine | `docker-bake.hcl` | Defines the multi-variant image matrix. |

**Sources:** [`scripts/version-sync.py:1-149`](), [`headroom/release_version.py:11-50`](), [`.github/workflows/ci.yml:113-117`](), [`.github/workflows/docker.yml:118-121`]()

---

# Page: Architecture & Design Principles

# Architecture & Design Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/act/pr-governance-invalid.json](.github/act/pr-governance-invalid.json)
- [.github/act/pr-governance-valid.json](.github/act/pr-governance-valid.json)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [codecov.yml](codecov.yml)
- [crates/headroom-core/src/compression_policy.rs](crates/headroom-core/src/compression_policy.rs)
- [docs/content/docs/agent-orchestration.mdx](docs/content/docs/agent-orchestration.mdx)
- [docs/content/docs/architecture.mdx](docs/content/docs/architecture.mdx)
- [docs/content/docs/cache-optimization.mdx](docs/content/docs/cache-optimization.mdx)
- [docs/content/docs/how-compression-works.mdx](docs/content/docs/how-compression-works.mdx)
- [docs/content/docs/meta.json](docs/content/docs/meta.json)
- [docs/content/docs/pipeline-extensions.mdx](docs/content/docs/pipeline-extensions.mdx)
- [docs/content/docs/savings.mdx](docs/content/docs/savings.mdx)
- [headroom/cli/copilot_auth.py](headroom/cli/copilot_auth.py)
- [headroom/cli/savings.py](headroom/cli/savings.py)
- [headroom/savings_ledger.py](headroom/savings_ledger.py)
- [headroom/transforms/cache_aligner.py](headroom/transforms/cache_aligner.py)
- [headroom/transforms/compression_policy.py](headroom/transforms/compression_policy.py)
- [scripts/install-git-hooks.sh](scripts/install-git-hooks.sh)
- [tests/test_cache_aligner_detector_only.py](tests/test_cache_aligner_detector_only.py)
- [tests/test_cli/test_copilot_auth.py](tests/test_cli/test_copilot_auth.py)
- [tests/test_compression_policy.py](tests/test_compression_policy.py)
- [tests/test_savings_ledger.py](tests/test_savings_ledger.py)

</details>



## Purpose and Scope

This document explains the core architectural principles and design patterns that guide Headroom's implementation as a context optimization layer for LLM applications. It covers three foundational pillars:

- **Safety First:** Never drop user content, preserve tool pairs, and maintain fail-safe behavior to ensure zero accuracy loss.
- **Performance:** Deliver sub-50ms latency via a high-performance Rust core (`headroom-core`) and aggressive lazy loading of optional Python dependencies.
- **Compatibility:** Support Python 3.10+ and a wide array of providers (OpenAI, Anthropic, Gemini, Bedrock) with optional feature sets to suit various integration needs.

This page is a leaf node and provides deep technical detail on these principles, including data flow, key classes, and implementation notes.

---

## Design Philosophy Overview

Headroom is architected around three non-negotiable design principles:

| Principle         | Guarantee                              | Implementation Pattern                             |
|-------------------|--------------------------------------|--------------------------------------------------|
| **Safety First**  | _Never lose user data or break tool pairs_ | Defensive validation, fail-safe defaults, content preservation policies, and explicit tool-pair preservation [CONTRIBUTING.md:127-130](), [headroom/transforms/cache_aligner.py:1-24]() |
| **Performance**   | _<50ms P99 latency, minimal overhead_      | Rust-backed `SmartCrusher` for JSON, lazy loading architectures, and concurrent-safe native compression [headroom/transforms/compression_policy.py:1-17](), [Makefile:50-55]() |
| **Compatibility** | _Works with all popular LLM providers, requires Python 3.10+_ | Provider abstraction layer, feature flags for optional modules, and graceful degradation [headroom/transforms/compression_policy.py:19-40](), [CONTRIBUTING.md:120-125]() |

---

## Safety First Principle

### Content Preservation Rules

Headroom enforces a strict content preservation hierarchy at the pipeline level to ensure conversation consistency, correctness, and tool integration stability.

**Natural Language to Code Entity Space: Preservation Logic**
```mermaid
graph TD
    subgraph "Content Protection Hierarchy"
        UserContent["User Messages<br/>(role=user)"]
        AssistantContent["Assistant Messages<br/>(role=assistant)"]
        SystemContent["System Messages<br/>(role=system)"]
        ToolPairs["Tool Call/Response Pairs"]
        RecentTurns["Recent Conversation Turns (last N)"]
        ToolContent["Tool Output Content"]
    end
    
    UserContent -->|"Always Preserve"| Protected[Protected Content]
    AssistantContent -->|"Always Preserve"| Protected
    SystemContent -->|"Preserve Unless Explicitly Configured"| Protected
    ToolPairs -->|"Preserve Pairing Order"| Protected
    RecentTurns -->|"Preserve Last N Turns"| MayCompress[May Compress with Care]
    ToolContent -->|"Lossy Compression Allowed"| MayCompress
    
    Protected -->|"Pass Through"| Output[Final Messages]
    MayCompress -->|"Transform + Cache"| Output
    
    style Protected stroke-width:4px
```
*Sources: [CONTRIBUTING.md:127-130](), [docs/content/docs/agent-orchestration.mdx:80-95]()*

- **User and Assistant Messages** are never dropped.
- **System Messages** are treated as the "cache hot zone" and are never mutated by the `CacheAligner` [headroom/transforms/cache_aligner.py:3-8]().
- **Tool Call/Response Messages (pairs)** are preserved atomically to avoid "dangling" tool calls that crash providers.
- **Recent conversation turns** are preserved fully to maintain immediate context.
- Only older tool output content is eligible for lossy compression, governed by the `CompressionPolicy` [headroom/transforms/compression_policy.py:111-117]().

### Fail-Safe Behavior

To avoid failures disrupting user workflows, every transform is designed to fail gracefully by passing through the original content on error.

```mermaid
flowchart TD
    Input["Input: Message Content"]
    Parse["Attempt to Parse Content"]
    ParseSuccess{"Parse Success?"}
    Transform["Apply Compression Transform"]
    TransformSuccess{"Transform Success?"}
    Output["Return Transformed Content"]
    Passthrough["Return Original Content Unchanged"]

    Input --> Parse
    Parse --> ParseSuccess
    ParseSuccess -->|Yes| Transform
    ParseSuccess -->|No| Passthrough
    Transform --> TransformSuccess
    TransformSuccess -->|Yes| Output
    TransformSuccess -->|No| Passthrough
```
*Sources: [CONTRIBUTING.md:127-130](), [headroom/transforms/cache_aligner.py:156-168]()*

The fail-open approach is key in components such as the `CacheAligner`, which never mutates the input messages even when detecting volatile content [headroom/transforms/cache_aligner.py:156-168]().

---

## Performance Principles

### Rust-Core Acceleration

A principal performance enabler is the offload of costly logic to the Rust crate `headroom-core`. This includes high-performance JSON crushing and statistical analysis [headroom/transforms/compression_policy.py:1-17]().

**Natural Language to Code Entity Space: Performance Offloading**
```mermaid
graph LR
    subgraph "Python Layer (headroom)"
        HeadroomClient["HeadroomClient"]
        TransformPipeline["TransformPipeline"]
        CompressionPolicyPy["CompressionPolicy (Python Mirror)"]
    end
    subgraph "Rust Core Layer (headroom-core)"
        CompressionPolicyRS["headroom_core::compression_policy::CompressionPolicy"]
        RustDispatcher["Rust Live-Zone Dispatcher"]
    end
    
    HeadroomClient --> TransformPipeline
    TransformPipeline --> CompressionPolicyPy
    CompressionPolicyPy -- "Parity Sync" --> CompressionPolicyRS
    TransformPipeline -- "F2.1 Live Zone" --> RustDispatcher
```
*Sources: [headroom/transforms/compression_policy.py:1-17](), [crates/headroom-core/src/compression_policy.rs:1-26](), [Makefile:65-71]()*

- **Native Speed:** The `headroom-proxy` binary is built in release mode and stripped to minimize footprint while maximizing throughput [Makefile:50-55]().
- **Deterministic Latency:** By mirroring the Rust `CompressionPolicy` in Python, the system ensures that both layers agree on performance gates without redundant PyO3 overhead for simple flag checks [headroom/transforms/compression_policy.py:1-17]().

### Lazy Loading and Cache Alignment

To minimize startup time and runtime overhead, Headroom uses a three-stage pipeline where the first stage is a lightweight detector [docs/content/docs/how-compression-works.mdx:8-24]().

| Feature                    | Implementation                | Performance Impact                       |
|----------------------------|---------------------------|-------------------------------------|
| **CacheAligner**           | Detector-only (no regex)  | <1ms overhead; prevents prefix drift [headroom/transforms/cache_aligner.py:3-19]() |
| **CompressionPolicy**      | Frozen Dataclasses/Structs | Zero-allocation per-request policy lookups [headroom/transforms/compression_policy.py:69-70]() |
| **Rust Extension**         | Maturing Build            | 10-100x speedup for structured data [Makefile:15-19]() |

---

## Compatibility & Modularity

### Provider Abstraction Layer

Headroom supports diverse LLM providers by surfacing provider-specific metrics like Anthropic's `cache_control` costs or OpenAI's automatic prefix caching [docs/content/docs/cache-optimization.mdx:25-64]().

```mermaid
classDiagram
    class CompressionPolicy {
        +bool live_zone_only
        +bool cache_aligner_enabled
        +int volatile_token_threshold
        +float max_lossy_ratio
        +net_mutation_gain() float
    }
    class AuthMode {
        <<enumeration>>
        PAYG
        OAUTH
        SUBSCRIPTION
    }
    
    CompressionPolicy --> AuthMode : determined by
```
*Sources: [headroom/transforms/compression_policy.py:69-125](), [crates/headroom-core/src/compression_policy.rs:80-87]()*

### Compression Policy & Auth Modes

Headroom implements a `CompressionPolicy` that varies based on the `AuthMode`. This ensures that conservative traffic (Subscription) prioritizes cache stability over aggressive savings [headroom/transforms/compression_policy.py:70-125]().

- **Subscription:** Conservative caps (`max_lossy_ratio=0.25`), `live_zone_only=True` mutation, and `toin_read_only=True` to maintain prefix cache stability [headroom/transforms/compression_policy.py:55-56](), [tests/test_compression_policy.py:68-90]().
- **PAYG:** Aggressive caps (`max_lossy_ratio=0.45`) and write-enabled learning (TOIN) to maximize savings [headroom/transforms/compression_policy.py:51-53](), [tests/test_compression_policy.py:32-50]().

---

## Summary Table of Key Design Constraints

| Constraint         | Implementation Detail                                                           | Code Pointer                       |
|--------------------|---------------------------------------------------------------------------------|----------------------------------|
| **Python Version** | Requires Python 3.10+ for type safety and modern language features               | [CONTRIBUTING.md:125]()             |
| **Content Safety** | `CacheAligner` is detector-only; never mutates the system prompt hot-zone       | [headroom/transforms/cache_aligner.py:3-8]() |
| **Fail-Safe Design** | malformed content passes through unchanged, prefer false negatives              | [CONTRIBUTING.md:129]() |
| **Performance**    | Rust parity tests ensure zero-drift between high-speed core and Python shims    | [tests/test_compression_policy.py:132-140]() |
| **Configuration**  | "No hardcoded values": per-mode defaults are centralized and tunable            | [headroom/transforms/compression_policy.py:35-40]() |

Sources:  
[headroom/transforms/compression_policy.py:1-165](), [headroom/transforms/cache_aligner.py:1-191](), [crates/headroom-core/src/compression_policy.rs:1-135](), [tests/test_compression_policy.py:1-160](), [CONTRIBUTING.md:120-134](), [docs/content/docs/how-compression-works.mdx:8-38](), [docs/content/docs/cache-optimization.mdx:1-70](), [Makefile:1-110]()

---

# Page: Agent Wrapping & Persistent Install

# Agent Wrapping & Persistent Install

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/init/run.py](e2e/init/run.py)
- [e2e/wrap/run.py](e2e/wrap/run.py)
- [headroom/cli/init.py](headroom/cli/init.py)
- [headroom/cli/memory.py](headroom/cli/memory.py)
- [headroom/cli/wrap.py](headroom/cli/wrap.py)
- [headroom/fsutil.py](headroom/fsutil.py)
- [headroom/install/providers.py](headroom/install/providers.py)
- [headroom/mcp_registry/__init__.py](headroom/mcp_registry/__init__.py)
- [headroom/mcp_registry/claude.py](headroom/mcp_registry/claude.py)
- [headroom/mcp_registry/codex.py](headroom/mcp_registry/codex.py)
- [headroom/mcp_registry/install.py](headroom/mcp_registry/install.py)
- [headroom/mcp_registry/ledger.py](headroom/mcp_registry/ledger.py)
- [headroom/mcp_registry/opencode.py](headroom/mcp_registry/opencode.py)
- [headroom/providers/codex/install.py](headroom/providers/codex/install.py)
- [headroom/providers/opencode/install.py](headroom/providers/opencode/install.py)
- [tests/test_cli/test_init_cli.py](tests/test_cli/test_init_cli.py)
- [tests/test_cli/test_main_help_version.py](tests/test_cli/test_main_help_version.py)
- [tests/test_cli/test_serena_disable.py](tests/test_cli/test_serena_disable.py)
- [tests/test_cli/test_unwrap_claude.py](tests/test_cli/test_unwrap_claude.py)
- [tests/test_cli/test_wrap_claude_base_url.py](tests/test_cli/test_wrap_claude_base_url.py)
- [tests/test_cli/test_wrap_claude_vertex_proxy_env.py](tests/test_cli/test_wrap_claude_vertex_proxy_env.py)
- [tests/test_cli/test_wrap_codex.py](tests/test_cli/test_wrap_codex.py)
- [tests/test_cli/test_wrap_helpers.py](tests/test_cli/test_wrap_helpers.py)
- [tests/test_cli/test_wrap_openclaw.py](tests/test_cli/test_wrap_openclaw.py)
- [tests/test_cli/test_wrap_stale_marker.py](tests/test_cli/test_wrap_stale_marker.py)
- [tests/test_compress_failure.py](tests/test_compress_failure.py)
- [tests/test_install/test_providers.py](tests/test_install/test_providers.py)
- [tests/test_mcp_registry/test_claude_registrar.py](tests/test_mcp_registry/test_claude_registrar.py)
- [tests/test_mcp_registry/test_codex_registrar.py](tests/test_mcp_registry/test_codex_registrar.py)
- [tests/test_mcp_registry/test_install.py](tests/test_mcp_registry/test_install.py)
- [tests/test_mcp_registry/test_ledger.py](tests/test_mcp_registry/test_ledger.py)
- [tests/test_provider_codex_install.py](tests/test_provider_codex_install.py)
- [tests/test_provider_codex_runtime.py](tests/test_provider_codex_runtime.py)

</details>



Headroom provides a robust system for integrating context optimization into existing AI coding agents. This integration is achieved through two primary mechanisms:

- **Ephemeral Wrapping** (`headroom wrap`): Launches a temporary proxy session running Headroom with the target agent command, enabling compression and context tooling for that session.
- **Persistent Deployment** (`headroom init`): Configures Headroom as a durable, system-level service with supervised startup and persistent tooling injection.

Together, these approaches automate the setup of Headroom for popular coding agents such as Claude Code, OpenAI Codex, GitHub Copilot CLI, Cursor, Aider, and OpenClaw. They manage proxy lifecycles, configuration patching, MCP tool registration, and environment injection transparently for the end user.

---

## Integration Lifecycle Overview

The following diagram shows the high-level interaction between the core commands, runtime components, and provider-specific integration layers that enable Headroom wrapping and initialization.

**Headroom Agent Integration Flow**
```mermaid
graph TD
    subgraph "CLI Entry Points"
        Wrap["`headroom wrap`"]
        Init["`headroom init`"]
    end

    subgraph "Lifecycle Management"
        Wrap -->|Spawns| ProxyProc["HeadroomProxy Process"]
        Init -->|Builds| Manifest["DeploymentManifest"]
        Init -->|Starts| Supervisor["Supervisor (launchd/systemd/Docker)"]
    end

    subgraph "Provider Integration Space"
        Wrap -->|Patches| CodexCfg["~/.codex/config.toml (Codex)"]
        Wrap -->|Patches| ClaudeCfg["~/.claude/settings.local.json (Claude Code)"]
        Manifest -->|Injects| EnvVars["Env vars (ANTHROPIC_BASE_URL, OPENAI_BASE_URL)"]
    end

    ProxyProc -->|Coordinates| Pipeline["TransformPipeline (Compression)"]
    Pipeline -->|Queries| TOIN["Tool Intelligence Network (TOIN)"]
```

This architecture bridges the "Natural Language Space" of agent commands (e.g., `headroom wrap claude`) to the "Code Entity Space" including internal components such as proxy processes, deployment manifests, and supervisor systems.

Sources: [headroom/cli/wrap.py:4-14](), [headroom/cli/init.py:28-40](), [headroom/providers/codex/install.py:95-126]()

---

## headroom wrap: Ephemeral Agent Wrapping

The `headroom wrap` command enables developers and users to quickly enable Headroom compression and CCR capabilities for a single invocation of an agent. It works by:

- **Starting a local Headroom Proxy** on an ephemeral port if not already running. This proxy transparently compresses context and injects tool support.
- **Registering MCP tools**: For specific agents (e.g., Codex, Claude), Headroom ensures the agent can call the `headroom_retrieve` and `headroom_compress` tools via the Model Context Protocol. This is managed by `MCPRegistrar` implementations like `ClaudeRegistrar` [headroom/mcp_registry/claude.py:27-31]().
- **Injecting Agent-Specific Environment Configuration**: Settings like `ANTHROPIC_BASE_URL` or `OPENAI_BASE_URL` are set so that all LLM requests travel through the local Headroom proxy [headroom/cli/wrap.py:163-167]().
- **Tool Injection**: Supports CLI-enhancement tools like `rtk` (Rust Token Killer) or `lean-ctx` which improve compression and code graph awareness [headroom/cli/wrap.py:150-153]().
- **Safe Restoration**: For agents like Codex that require file-based configuration changes (e.g., `config.toml`), Headroom uses snapshots and markers to ensure the environment is restored to its original state upon `unwrap` [headroom/cli/wrap.py:1115-1160]().

This wrapping system supports a variety of agents out of the box:
- **Claude Code**: Configures `TOOL_SEARCH_ENV` to maintain native tool deferral behavior [headroom/cli/wrap.py:160-169]().
- **OpenAI Codex**: Modifies `model_provider` and `base_url` in `config.toml` via `apply_provider_scope` [headroom/providers/codex/install.py:95-113]().
- **GitHub Copilot CLI**: Handles OAuth token exchange and provider redirection [headroom/cli/wrap.py:52-57]().
- **OpenClaw**: Automatically installs and configures the `@headroom-ai/openclaw` plugin [headroom/cli/wrap.py:107-118]().

For full technical details on the wrapping lifecycle, process management, and agent-specific configuration injection, see the dedicated child page: [headroom wrap: Ephemeral Agent Wrapping](#12.1).

Sources: [headroom/cli/wrap.py:4-14](), [headroom/providers/codex/install.py:95-126](), [headroom/mcp_registry/claude.py:27-31](), [headroom/cli/wrap.py:1115-1160]()

---

## headroom init: Persistent Deployment

The `headroom init` command provides a means to deploy Headroom as a persistent, durable optimization layer. Unlike ephemeral wrapping, this approach installs Headroom as a supervised system service that runs continuously.

Key components include:

- **DeploymentManifest**: A model describing the desired deployment state—target agents, port, backend, and configuration scope [headroom/install/models.py:28-30]().
- **Supervisor Integration**: Integrates with system supervisors such as `launchd`, `systemd`, or Docker to auto-launch and monitor the Headroom proxy via `start_supervisor` [headroom/cli/init.py:32-42]().
- **Provider Scope Configuration**: Applies persistent patches to agent configuration files. For example, it updates `ANTHROPIC_BASE_URL` in Claude's `settings.local.json` [headroom/cli/init.py:163-167]().
- **Init Hooks Lifecycle**: Uses `headroom init hook ensure` to register startup-time hooks that verify environment state and MCP registrations every time a new agent session launches [headroom/cli/init.py:86-87]().
- **Automatic Detection**: Probes the system `PATH` via `detect_init_targets` to identify which agents are installed and suggests appropriate initialization targets [headroom/cli/init.py:61-63]().

**Persistent Service Architecture**
```mermaid
graph LR
    subgraph "Persistent Layer"
        InitCmd["`headroom init`"]
        Manifest["DeploymentManifest"]
        Preset["InstallPreset"]
    end

    subgraph "Service Runtime"
        Supervisor["SupervisorKind (systemd/launchd)"]
        Proxy["HeadroomProxy"]
    end

    subgraph "Agent Hooks & Config"
        Hook["`headroom init hook ensure`"]
        Claude["Claude settings.json"]
        Codex["Codex config.toml"]
    end

    InitCmd --> Manifest
    Manifest --> Preset
    Preset --> Supervisor
    Supervisor --> Proxy
    InitCmd --> Hook
    Hook --> Claude
    Hook --> Codex
```

For full technical details on manifest generation, supervisor integration, and lifecycle hooks, see the child page: [headroom init: Persistent Deployment](#12.2).

Sources: [headroom/cli/init.py:1-42](), [headroom/install/models.py:28-30](), [headroom/providers/codex/install.py:95-126]()

---

## Supported Agents & Integration Strategies

Headroom supports a range of popular coding agents with tailored approaches for each.

| Agent          | Integration Strategy                    | Primary Configuration or Injection Point                 |
| -------------- | ------------------------------------- | -------------------------------------------------------- |
| **Claude Code**| MCP registration + env var patch      | `.claude/settings.local.json` [headroom/cli/init.py:135-139]() |
| **OpenAI Codex**| Config.toml provider redirection      | `.codex/config.toml` [headroom/providers/codex/install.py:100-113]() |
| **GitHub Copilot CLI** | Env var injection + OAuth handling  | `.copilot/config.json` [headroom/cli/init.py:127-128]() |
| **Aider**      | Wrap + proxy launch + env var patch   | `build_launch_env` [headroom/providers/aider.py:58]() |
| **OpenClaw**   | Plugin install + config patch         | `openclaw.plugin.json` [headroom/cli/wrap.py:107-118]() |

Sources: [headroom/cli/wrap.py:4-14](), [headroom/cli/init.py:61-63](), [headroom/providers/codex/install.py:95-126]()

---

# Summary

The Headroom wrapping and persistent install system offers flexible integration modes to optimize token usage for AI coding agents. Use `headroom wrap` for temporary, on-demand compression, and `headroom init` for durable system-level integration that ensures Headroom runs continuously as a transparent optimization layer.

For detailed information on ephemeral wrapping and persistent deployment, please see the child pages:

- [headroom wrap: Ephemeral Agent Wrapping](#12.1)  
- [headroom init: Persistent Deployment](#12.2)

---

# Page: headroom wrap: Ephemeral Agent Wrapping

# headroom wrap: Ephemeral Agent Wrapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/docker-native-install.sh](e2e/docker-native-install.sh)
- [headroom/cli/memory.py](headroom/cli/memory.py)
- [headroom/cli/wrap.py](headroom/cli/wrap.py)
- [headroom/fsutil.py](headroom/fsutil.py)
- [headroom/install/providers.py](headroom/install/providers.py)
- [headroom/mcp_registry/__init__.py](headroom/mcp_registry/__init__.py)
- [headroom/mcp_registry/claude.py](headroom/mcp_registry/claude.py)
- [headroom/mcp_registry/codex.py](headroom/mcp_registry/codex.py)
- [headroom/mcp_registry/install.py](headroom/mcp_registry/install.py)
- [headroom/mcp_registry/ledger.py](headroom/mcp_registry/ledger.py)
- [headroom/mcp_registry/opencode.py](headroom/mcp_registry/opencode.py)
- [headroom/providers/opencode/install.py](headroom/providers/opencode/install.py)
- [headroom/rtk/__init__.py](headroom/rtk/__init__.py)
- [headroom/rtk/installer.py](headroom/rtk/installer.py)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [tests/test_cli/test_main_help_version.py](tests/test_cli/test_main_help_version.py)
- [tests/test_cli/test_serena_disable.py](tests/test_cli/test_serena_disable.py)
- [tests/test_cli/test_unwrap_claude.py](tests/test_cli/test_unwrap_claude.py)
- [tests/test_cli/test_wrap_bridge.py](tests/test_cli/test_wrap_bridge.py)
- [tests/test_cli/test_wrap_claude_base_url.py](tests/test_cli/test_wrap_claude_base_url.py)
- [tests/test_cli/test_wrap_claude_vertex_proxy_env.py](tests/test_cli/test_wrap_claude_vertex_proxy_env.py)
- [tests/test_cli/test_wrap_codex.py](tests/test_cli/test_wrap_codex.py)
- [tests/test_cli/test_wrap_helpers.py](tests/test_cli/test_wrap_helpers.py)
- [tests/test_cli/test_wrap_openclaw.py](tests/test_cli/test_wrap_openclaw.py)
- [tests/test_cli/test_wrap_stale_marker.py](tests/test_cli/test_wrap_stale_marker.py)
- [tests/test_install/test_native_installers.py](tests/test_install/test_native_installers.py)
- [tests/test_mcp_registry/test_claude_registrar.py](tests/test_mcp_registry/test_claude_registrar.py)
- [tests/test_mcp_registry/test_codex_registrar.py](tests/test_mcp_registry/test_codex_registrar.py)
- [tests/test_mcp_registry/test_install.py](tests/test_mcp_registry/test_install.py)
- [tests/test_mcp_registry/test_ledger.py](tests/test_mcp_registry/test_ledger.py)
- [tests/test_rtk_installer.py](tests/test_rtk_installer.py)

</details>



The `headroom wrap` command provides a non-destructive, ephemeral way to run AI coding agents through the Headroom optimization proxy. It orchestrates the lifecycle of starting the proxy, injecting specialized configurations into the agent's environment, registering Model Context Protocol (MCP) tools, and ensuring safe restoration of original states after use.

---

## Overview and Lifecycle

The `headroom wrap` command enables seamless, ephemeral agent wrapping by coordinating several subsystems to transparently route agent traffic through a local Headroom proxy for efficient context compression.

### Wrap Lifecycle Steps

1.  **Proxy Initialization**
    Starts a background `headroom proxy` process bound to a local port (default 8787) and verifies its health. This is managed by `_ensure_proxy()` and `_start_proxy()` functions [headroom/cli/wrap.py:155-210]().

2.  **Agent-Specific Configuration Injection**
    Modifies the agent's configuration or environment to route API traffic via `http://127.0.0.1:[PORT]`. This injection is idempotent and reversible, often marker-delimited. Supported agents include:
    *   **Claude Code**: Injects `ANTHROPIC_BASE_URL` and `ENABLE_TOOL_SEARCH` [headroom/cli/wrap.py:168-178]().
    *   **OpenAI Codex CLI**: Edits `~/.codex/config.toml` using regex-based cleanup and snapshots [tests/test_cli/test_wrap_codex.py:43-115]().
    *   **GitHub Copilot**: Injects `COPILOT_PROVIDER_BASE_URL` and `COPILOT_PROVIDER_TYPE` [headroom/cli/wrap.py:72-104]().
    *   **Cursor**: Renders setup lines for manual configuration [headroom/cli/wrap.py:105]().
    *   **Aider**: Configures environment for the Aider CLI [headroom/cli/wrap.py:58]().
    *   **OpenClaw**: Installs the `@headroom-ai/openclaw` plugin and restarts the gateway [tests/test_cli/test_wrap_openclaw.py:42-108]().

3.  **MCP Registration**
    The `MCPRegistrar` manages registering Headroom's MCP retrieval servers. For example, `ClaudeRegistrar` manages `~/.claude/.claude.json` via the `claude mcp` CLI or direct file writes [headroom/mcp_registry/claude.py:27-110]().

4.  **Agent Execution**
    The wrapped agent process is launched as a subprocess, inheriting the modified environment [headroom/cli/wrap.py:27-36]().

5.  **Safe Unwrapping via Ledger System**
    Before changes, original states are snapshotted. `headroom unwrap` uses markers like `_CODEX_TOP_LEVEL_MARKER` to safely strip injected blocks [tests/test_cli/test_wrap_codex.py:56-64](). The `ledger.py` system tracks which MCP servers were installed by Headroom to avoid removing user-installed tools [headroom/mcp_registry/ledger.py:1-20]().

---

### Wrap Command Data Flow Diagram

This diagram illustrates the flow from user CLI command to internal code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CMD["headroom wrap copilot --model gpt-4o"]
    end

    subgraph "CLI Entry (headroom/cli/wrap.py)"
        WRAP_FN["wrap()"]
        BUILD_ENV["build_launch_env()"]
        RESOLVE_AUTH["resolve_subscription_bearer_token_details()"]
        ENSURE_RTK["_ensure_rtk_binary()"]
        LAUNCH["_launch_tool()"]
    end

    subgraph "Auth & Tools Space"
        AUTH_MOD["headroom/copilot_auth.py"]
        RTK_MOD["headroom/rtk/installer.py"]
    end

    CMD --> WRAP_FN
    WRAP_FN --> RESOLVE_AUTH
    RESOLVE_AUTH --> AUTH_MOD
    WRAP_FN --> BUILD_ENV
    WRAP_FN --> ENSURE_RTK
    ENSURE_RTK --> RTK_MOD
    WRAP_FN --> LAUNCH
```

Sources: [headroom/cli/wrap.py:4-14](), [headroom/copilot_auth.py:52-57](), [headroom/rtk/installer.py:75-90]().

---

## Agent-Specific Configuration Injection

### 1. Claude Code & RTK Integration
*   **RTK (Rust Token Killer)**: Headroom ensures the `rtk` binary is present and registers hooks in `~/.claude/settings.json` via `rtk init --global --auto-patch` [headroom/rtk/installer.py:172-191]().
*   **Tool Deferral**: Sets `ENABLE_TOOL_SEARCH=true` to ensure Claude Code keeps deferring tools when using a custom `ANTHROPIC_BASE_URL`, preventing context inflation [headroom/cli/wrap.py:160-169]().
*   **Vertex Handoff**: When `CLAUDE_CODE_USE_VERTEX` is detected, Headroom redirects the `ANTHROPIC_VERTEX_BASE_URL` to the proxy [tests/test_cli/test_wrap_claude_vertex_proxy_env.py:112-135]().

### 2. GitHub Copilot CLI & Auth Mode
*   **Provider Config**: Sets `COPILOT_PROVIDER_TYPE` (anthropic/openai) and `COPILOT_PROVIDER_BASE_URL` pointing to the proxy [headroom/cli/wrap.py:72-104]().
*   **Subscription Mode**: Resolves seat tokens from local credential stores. It exchanges OAuth tokens for short-lived API tokens via `resolve_subscription_bearer_token_details` [headroom/copilot_auth.py:56-57]().
*   **Project Context**: Uses `with_project_prefix` to embed project metadata in the proxy routing [headroom/cli/wrap.py:130]().

### 3. OpenClaw Integration
*   Installs the plugin using `openclaw plugins install --dangerously-force-unsafe-install` [tests/test_cli/test_wrap_openclaw.py:59-65]().
*   Configures the OpenClaw gateway via `openclaw config set plugins.entries.headroom` with `proxyPort` and `pythonPath` [tests/test_cli/test_wrap_openclaw.py:95-107]().

---

## Tool Injection: RTK and MCP

Headroom injects advanced tools to enhance the agent's capabilities:

*   **RTK Binary**: Detected via `_detect_runtime_target_triple()` to download the correct architecture (e.g., `aarch64-apple-darwin`) [headroom/rtk/installer.py:26-41]().
*   **MCP Servers**: The `install_everywhere` orchestrator registers the `headroom` MCP server across all detected agents (Claude, Codex, OpenCode) [headroom/mcp_registry/install.py:90-126]().
*   **Serena Integration**: Optionally installs the Serena MCP server for project-aware context, using the `--open-web-dashboard False` flag to minimize disruption [headroom/mcp_registry/install.py:44-71]().

### Agent Injection Environment Variables Overview

| Environment Var | Purpose | Source |
| :--- | :--- | :--- |
| `ANTHROPIC_BASE_URL` | Routes Claude traffic to proxy | [headroom/cli/wrap.py:67]() |
| `ENABLE_TOOL_SEARCH` | Controls tool deferral in Claude Code | [headroom/cli/wrap.py:168]() |
| `HEADROOM_CONTEXT_TOOL` | Selects injection tool (rtk/lean-ctx) | [headroom/cli/wrap.py:150]() |
| `ANTHROPIC_MODEL` | Forces 1M context suffix `[1m]` | [headroom/cli/wrap.py:177]() |

---

### Tool & Auth Entity Relationship Diagram

```mermaid
classDiagram
    class CopilotAuth {
        +resolve_client_bearer_token()
        +resolve_subscription_bearer_token_details()
    }
    class RTKInstaller {
        +download_rtk()
        +register_agent_hooks()
    }
    class MCPRegistrar {
        +register_server(spec)
        +unregister_server(name)
    }
    class WrapCLI {
        +wrap()
        +_setup_context_tool_for_agent()
    }

    WrapCLI ..> CopilotAuth : uses for --subscription
    WrapCLI ..> RTKInstaller : uses for --rtk
    WrapCLI ..> MCPRegistrar : manages tool registration
```

Sources: [headroom/cli/wrap.py:52-57](), [headroom/rtk/installer.py:183-195](), [headroom/mcp_registry/base.py:22-23]().

---

## Safe Unwrapping and the Ledger System

Headroom ensures that all configuration changes made during `wrap` are reversible. For Codex, it uses specific markers:
*   `_CODEX_TOP_LEVEL_MARKER`: `# --- Headroom model provider ---` [tests/test_cli/test_wrap_codex.py:58]().
*   `_CODEX_MCP_MARKER`: `# --- Headroom MCP server ---` [tests/test_cli/test_wrap_codex.py:94]().

The `_strip_codex_headroom_blocks` function uses these markers to clean `config.toml` without touching user-defined content [tests/test_cli/test_wrap_codex.py:43-84](). Before any modification, `_snapshot_codex_config_if_unwrapped` creates a `.headroom-backup` file [tests/test_cli/test_wrap_codex.py:140-148](). 

The **Ledger System** (`ledger.py`) provides an additional safety layer by recording which MCP servers were installed by Headroom. During `unwrap`, Headroom only removes servers present in the ledger, preventing the accidental deletion of user-configured tools that happen to share the same name [headroom/mcp_registry/ledger.py:1-20](), [tests/test_cli/test_unwrap_claude.py:153-192]().

---

# References and Source Citations

*   `headroom/cli/wrap.py` — Main CLI entry point for wrapping logic.
*   `headroom/mcp_registry/claude.py` — Claude-specific MCP registration.
*   `headroom/copilot_auth.py` — OAuth discovery and API token exchange.
*   `headroom/rtk/installer.py` — RTK binary management and hook registration.
*   `headroom/mcp_registry/ledger.py` — Tracking system for installed MCP tools.
*   `tests/test_cli/test_wrap_codex.py` — Codex configuration injection and cleanup tests.
*   `tests/test_cli/test_wrap_openclaw.py` — OpenClaw plugin lifecycle tests.

---

# Page: headroom init: Persistent Deployment

# headroom init: Persistent Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e/init/run.py](e2e/init/run.py)
- [e2e/wrap/run.py](e2e/wrap/run.py)
- [headroom/_subprocess.py](headroom/_subprocess.py)
- [headroom/cli/init.py](headroom/cli/init.py)
- [headroom/cli/install.py](headroom/cli/install.py)
- [headroom/install/paths.py](headroom/install/paths.py)
- [headroom/install/planner.py](headroom/install/planner.py)
- [headroom/install/runtime.py](headroom/install/runtime.py)
- [headroom/install/supervisors.py](headroom/install/supervisors.py)
- [headroom/providers/codex/install.py](headroom/providers/codex/install.py)
- [tests/test_cli/test_init_cli.py](tests/test_cli/test_init_cli.py)
- [tests/test_cli/test_install_cli.py](tests/test_cli/test_install_cli.py)
- [tests/test_compress_failure.py](tests/test_compress_failure.py)
- [tests/test_install/test_health.py](tests/test_install/test_health.py)
- [tests/test_install/test_planner.py](tests/test_install/test_planner.py)
- [tests/test_install/test_providers.py](tests/test_install/test_providers.py)
- [tests/test_install/test_runtime.py](tests/test_install/test_runtime.py)
- [tests/test_install/test_state.py](tests/test_install/test_state.py)
- [tests/test_install/test_supervisors.py](tests/test_install/test_supervisors.py)
- [tests/test_pid_alive.py](tests/test_pid_alive.py)
- [tests/test_provider_codex_install.py](tests/test_provider_codex_install.py)
- [tests/test_provider_codex_runtime.py](tests/test_provider_codex_runtime.py)

</details>



The `headroom init` command provides a durable, supervisor-based installation of the Headroom proxy. Unlike the ephemeral `headroom wrap`, which manages a proxy for the lifespan of a single process, `headroom init` configures Headroom as a persistent background service (daemon) and modifies AI agent configurations to route traffic indefinitely through this local proxy [headroom/cli/init.py:1-2]().

---

## Overview and Deployment Lifecycle

`headroom init` transforms a normal AI agent environment by:

- Generating a **DeploymentManifest** that captures the entire persistent installation state [headroom/install/planner.py:30-30]().
- Selecting an **InstallPreset** such as `persistent-service` (native supervisor) or `persistent-docker` [headroom/install/models.py:28-28]().
- Launching the Headroom proxy under a **supervisor** (systemd, launchd, or Docker container) [headroom/install/supervisors.py:19-20]().
- Mutating agent configuration files or environment scope to redirect provider API requests through the proxy [headroom/install/providers.py:21-21]().
- Injecting lifecycle hooks into agents to ensure proxy availability on startup [headroom/cli/init.py:86-87]().

### Initialization to Persistent Proxy Data Flow

```mermaid
graph TD
    subgraph "CLI Space"
        CMD["headroom init <targets>"] --> Planner["build_manifest()"]
    end

    subgraph "Deployment Logic"
        Planner --> Manifest["DeploymentManifest"]
        Manifest --> Runtime["start_runtime(manifest)"]
        Manifest --> ProviderScope["apply_provider_scope(manifest)"]
    end

    subgraph "Persistent Layer"
        Runtime --> Supervisor["SupervisorKind (systemd/launchd/Docker)"]
        Supervisor --> Proxy["headroom proxy process"]
        ProviderScope --> AgentConfig["Agent Config Files (config.toml/settings.json)"]
    end

    Proxy -.->|Intercepts API Calls| AgentConfig
```

**Explanation:**
- The CLI triggers manifest construction via `build_manifest` [headroom/install/planner.py:30-30]().
- The runtime is started under a supervisor according to `SupervisorKind` [headroom/install/runtime.py:19-20]().
- Provider-scope configuration modifies agent files or environment variables [headroom/providers/codex/install.py:95-126]().

Sources: [headroom/cli/init.py:1-40](), [headroom/install/planner.py:30-30](), [headroom/install/runtime.py:1-40]()

---

## DeploymentManifest and InstallPresets

### DeploymentManifest

The `DeploymentManifest` is a central data model describing the persistent deployment [headroom/install/models.py:10-45]():

| Field           | Description                                                                                   |
|-----------------|-----------------------------------------------------------------------------------------------|
| `profile`       | Unique identifier for the deployment, e.g. `"init-user"` or a repo-specific slug [headroom/cli/init.py:114-120]() |
| `preset`        | Deployment strategy, currently `persistent-service` or `persistent-docker` [headroom/install/models.py:28-28]() |
| `runtime_kind`  | Execution environment: `"python"` or `"docker"` [headroom/install/models.py:28-28]() |
| `supervisor_kind` | Supervisor type: `"service"`, `"task"`, `"docker"`, or `"none"` [headroom/install/models.py:28-28]() |
| `scope`         | Configuration scope: `"user"`, `"system"`, or `"provider"` [headroom/install/models.py:28-28]() |
| `targets`       | List of agent targets (e.g. `claude`, `codex`, `copilot`, `openclaw`) [headroom/cli/init.py:61-61]() |

### InstallPresets

- `persistent-service`: Runs proxy as native supervised service using OS facilities [headroom/install/models.py:28-28]().
- `persistent-docker`: Runs proxy as a persistent Docker container with restart policy [headroom/install/runtime.py:37-37]().

Sources: [headroom/install/models.py:10-45](), [headroom/cli/init.py:114-120]()

---

## Provider Scope Configuration

Provider scope configuration applies durable mutations to agent-specific config files or environment to redirect traffic via Headroom [headroom/install/providers.py:21-21]().

### Codex (OpenAI / Aider / Cursor)

- Modifies `config.toml` to inject a custom `model_provider` pointing to the Headroom proxy URL [headroom/providers/codex/install.py:95-113]().
- Wraps configuration in marker blocks (`# --- Headroom persistent provider ---`) for idempotency [headroom/providers/codex/install.py:15-16]().
- Bug fix (#406): explicitly omits `requires_openai_auth` for API-key users to avoid forcing OAuth login [headroom/providers/codex/install.py:35-57]().
- **Key Functions:**
  - `build_provider_section()`: Constructs the TOML block [headroom/providers/codex/install.py:60-86]().
  - `apply_provider_scope()`: Inserts or updates the marker block [headroom/providers/codex/install.py:95-126]().
  - `revert_provider_scope()`: Removes the inserted block [headroom/providers/codex/install.py:129-149]().

### Claude (Anthropic CLI)

- Updates `settings.json` or `settings.local.json` [headroom/cli/init.py:135-138]().
- Injects environment variable `ANTHROPIC_BASE_URL` pointing to the proxy [headroom/cli/init.py:167-167]().
- Adds startup `hooks` to ensure Headroom proxy is ready [headroom/cli/init.py:176-181]().
- Uses `_ensure_claude_hooks()` to patch JSON config while preserving other settings [headroom/cli/init.py:163-214]().

---

### Mapping of Provider Scope Implementations

```mermaid
classDiagram
    class DeploymentManifest {
        +string profile
        +string scope
        +list targets
    }

    class CodexInstaller {
        +apply_provider_scope(manifest) ManagedMutation
        +revert_provider_scope(mutation, manifest)
        +build_provider_section(port, name)
    }

    class ClaudeInstaller {
        +_ensure_claude_hooks(path, profile, port)
        +apply_provider_scope(manifest)
    }

    DeploymentManifest --> CodexInstaller : "target == 'codex'"
    DeploymentManifest --> ClaudeInstaller : "target == 'claude'"

    note for CodexInstaller "headroom/providers/codex/install.py"
    note for ClaudeInstaller "headroom/cli/init.py"
```

Sources: [headroom/providers/codex/install.py:35-149](), [headroom/cli/init.py:135-214](), [tests/test_install/test_providers.py:48-126]()

---

## Supervisor-based Startup

Persistent deployments keep the Headroom proxy alive continuously using different supervisor backends [headroom/install/supervisors.py:19-20]().

### Supported Supervisor Kinds

| SupervisorKind | Description | Implementation |
| -------------- | ----------- | -------------- |
| `service` | Native OS service (systemd/launchd) | Generates unit/plist files [headroom/install/supervisors.py:110-165](). |
| `docker` | Persistent container | Runs `docker run` with specific volume mounts [headroom/install/runtime.py:95-157](). |
| `task` | Scheduled task | Uses crontab on Linux or StartInterval on macOS [headroom/install/supervisors.py:168-179](). |
| `none` | Manual run | Generates runner scripts [headroom/install/supervisors.py:77-108](). |

### Docker Deployment Detail

For `persistent-docker`, Headroom runs with:
- **Port Forwarding**: Maps host port to container port [headroom/install/runtime.py:111-111]().
- **Bind Mounts**: Mounts `.headroom`, `.claude`, `.codex`, and `.gemini` folders for state persistence [headroom/install/runtime.py:123-132]().
- **Environment Forwarding**: Passes user API keys (e.g., `ANTHROPIC_API_KEY`) into the container via `PASSTHROUGH_ENV_PREFIXES` [headroom/install/runtime.py:29-51]().

Sources: [headroom/install/supervisors.py:1-200](), [headroom/install/runtime.py:95-157]()

---

## The `headroom init` Hook Ensure Lifecycle

To guarantee the persistent proxy is available when an agent starts up, `headroom init` injects **startup hooks** [headroom/cli/init.py:163-214]().

### Purpose and Mechanism

The injected command runs:
```bash
headroom init hook ensure --profile <profile>
```
The hook performs:
1. **Health Check**: Probes the ready status [headroom/install/runtime.py:18-18]().
2. **Self-Healing**: If the proxy is not responding, the hook triggers recovery logic for the service or container [headroom/cli/init.py:32-40]().

### Hook Injection Example: Claude
- Modifies `$HOME/.claude/settings.local.json` or global settings [headroom/cli/init.py:135-138]().
- Adds commands under `SessionStart` and `PreToolUse` events [headroom/cli/init.py:178-181]().
- Uses marker `headroom-init-claude` for identification [headroom/cli/init.py:54-54]().

Sources: [headroom/cli/init.py:54-87](), [headroom/cli/init.py:163-214](), [headroom/install/runtime.py:18-18]()

---

# Page: Observability & Telemetry

# Observability & Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [SECURITY.md](SECURITY.md)
- [docs/content/docs/claude-code-vertex.mdx](docs/content/docs/claude-code-vertex.mdx)
- [headroom/dashboard/templates/dashboard.html](headroom/dashboard/templates/dashboard.html)
- [headroom/proxy/cost.py](headroom/proxy/cost.py)
- [headroom/proxy/prometheus_metrics.py](headroom/proxy/prometheus_metrics.py)
- [headroom/proxy/savings_tracker.py](headroom/proxy/savings_tracker.py)
- [headroom/telemetry/collector.py](headroom/telemetry/collector.py)
- [headroom/telemetry/context.py](headroom/telemetry/context.py)
- [tests/test_compression_observability.py](tests/test_compression_observability.py)
- [tests/test_dashboard_cache_lifetime_playwright.py](tests/test_dashboard_cache_lifetime_playwright.py)
- [tests/test_dashboard_cache_ttl_playwright.py](tests/test_dashboard_cache_ttl_playwright.py)
- [tests/test_proxy_cache_ttl_metrics.py](tests/test_proxy_cache_ttl_metrics.py)
- [tests/test_proxy_dashboard_stats_cache.py](tests/test_proxy_dashboard_stats_cache.py)
- [tests/test_proxy_project_savings.py](tests/test_proxy_project_savings.py)
- [tests/test_proxy_savings_history.py](tests/test_proxy_savings_history.py)
- [tests/test_proxy_telemetry_env.py](tests/test_proxy_telemetry_env.py)
- [tests/test_telemetry.py](tests/test_telemetry.py)
- [tests/test_telemetry_context.py](tests/test_telemetry_context.py)
- [tests/test_telemetry_warning.py](tests/test_telemetry_warning.py)
- [wiki/getting-started.md](wiki/getting-started.md)

</details>



Headroom provides a comprehensive observability stack designed to track token savings, monitor system performance, and offer deep visibility into the LLM transformation pipeline. This system is composed of several integrated components that operate within the proxy server and transform pipeline, capturing rich telemetry that can be consumed locally or exported to external monitoring and tracing solutions.

## High-Level Architecture

The observability subsystem in Headroom centers around four main pillars located primarily within the proxy process and the transformation layer. These components collaboratively gather metrics, track savings, and enable tracing for both real-time and historical analysis. They also enable anonymous aggregate telemetry reporting to improve Headroom as a product.

### Observability Data Flow

```mermaid
graph TD
    subgraph "Headroom Proxy Process [headroom/proxy/server.py]"
        P_SRV["Proxy Server (FastAPI)"]
        P_MET["PrometheusMetrics [headroom/proxy/prometheus_metrics.py]"]
        P_SAV["SavingsTracker [headroom/proxy/savings_tracker.py]"]
        P_BEA["TelemetryBeacon [headroom/telemetry/beacon.py]"]
        P_CST["CostTracker [headroom/proxy/cost.py]"]
    end

    subgraph "Transformation Layer"
        T_PIP["TransformPipeline [headroom/core.py]"]
        T_CTR["ContentRouter [headroom/transforms/content_router.py]"]
        T_OTEL["HeadroomOtelMetrics [headroom/observability.py]"]
    end

    subgraph "External Sinks"
        E_PROM["Prometheus / Grafana"]
        E_LF["Langfuse (Tracing)"]
        E_OTLP["OTLP Collector"]
        E_SUPA["Supabase (Anon Telemetry)"]
    end

    T_PIP -->|"record_request()"| P_MET
    T_PIP -->|"span events"| E_LF
    T_CTR -->|"strategy usage"| P_MET
    P_MET -->|"/metrics"| E_PROM
    P_MET -->|"record_compression_savings()"| P_SAV
    P_MET -->|"export"| T_OTEL
    T_OTEL -->|"gRPC/HTTP"| E_OTLP
    P_SAV -->|"JSON persistence"| P_DISK[(".headroom/proxy_savings.json")]
    P_BEA -->|"POST /rest/v1/proxy_telemetry_v2"| E_SUPA
    P_CST -->|"pricing metadata"| P_SAV
```

This architecture ensures that metrics and logs about request counts, token efficiency, latency, and compression strategies flow from the `TransformPipeline` through to Prometheus and OpenTelemetry exporters, while savings data persist locally and anonymized telemetry data is securely sent to a central analytics service.

**Sources:**
[headroom/proxy/prometheus_metrics.py:69-78](), [headroom/proxy/savings_tracker.py:1-6](), [headroom/proxy/prometheus_metrics.py:109-118](), [headroom/proxy/cost.py:1-7]()

---

## Dashboard & Savings Tracker

Headroom includes a native web dashboard accessible via the proxy server for visualizing token savings and transformation activities in near real-time.

- **SavingsTracker**: Maintains durable records of cumulative proxy compression savings plus a canonical display session window [headroom/proxy/savings_tracker.py:1-6](). It persists data to a local JSON file, typically `.headroom/proxy_savings.json` [headroom/proxy/savings_tracker.py:28-30](). It handles multiple rollups including lifetime totals, session statistics, and historical aggregates [headroom/proxy/savings_tracker.py:112-145]().
- **Cost Estimation**: Integrates with the `litellm` package to resolve model names to pricing metadata and estimate cost savings in USD based on input tokens saved [headroom/proxy/savings_tracker.py:198-215](). It also calculates savings from prefix caching based on provider-specific discount multipliers [headroom/proxy/cost.py:48-69]().
- **Live Transformation Feed**: Provides a dynamic feed of compression operations rendered with Alpine.js and HTMX [headroom/dashboard/templates/dashboard.html:8-9](). The dashboard supports "Session" and "Historical" view modes to track efficiency over time [headroom/dashboard/templates/dashboard.html:115-126]().
- **Project Attribution**: Supports per-project savings tracking using the `X-Headroom-Project` header, allowing the `SavingsTracker` to aggregate statistics for different repositories or applications [headroom/proxy/project_context.py:57-61](), [headroom/proxy/savings_tracker.py:101-110]().

For detailed information on the dashboard features, configuration, and persistence mechanisms, see [Dashboard & Savings Tracker](#13.1).

**Sources:**
[headroom/proxy/savings_tracker.py:1-40](), [headroom/proxy/cost.py:112-132](), [headroom/dashboard/templates/dashboard.html:1-126](), [headroom/proxy/project_context.py:57-61]()

---

## Prometheus, OTel & Langfuse

Headroom is designed to fit seamlessly into modern DevOps environments by exposing comprehensive instrumentation and tracing interfaces.

### Metrics & Tracing Systems

| System | Implementation | Purpose |
| :--- | :--- | :--- |
| **Prometheus** | `PrometheusMetrics` | Collects rich metrics including request counts by provider/model, token usage, latency (min/max/avg), TTFB, and per-strategy compression success [headroom/proxy/prometheus_metrics.py:82-165](). |
| **OpenTelemetry** | `HeadroomOtelMetrics` | Exports counters and histograms in OTLP format [headroom/proxy/prometheus_metrics.py:19-25](). |
| **Langfuse** | `LangfuseTracingConfig` | Implements distributed tracing for the `TransformPipeline` to provide detailed insight into transformation states. |

### Anonymous Telemetry Beacon

The `TelemetryBeacon` is a privacy-conscious client that periodically reports anonymized aggregate statistics. It derives deployment context such as:
- **install_mode**: Classifies deployment as `persistent`, `on_demand`, or `wrapped` (spawned by `headroom wrap`) [headroom/telemetry/context.py:67-78]().
- **headroom_stack**: Identifies how Headroom is invoked (e.g., `wrap_claude`, `proxy`) [headroom/telemetry/context.py:102-114]().

The beacon respects the `HEADROOM_TELEMETRY=off` environment variable and displays a warning in the dashboard when enabled [headroom/dashboard/templates/dashboard.html:127-138]().

For full implementation details, configuration options, and opt-out instructions, see [Prometheus, OTel & Langfuse](#13.2).

**Sources:**
[headroom/proxy/prometheus_metrics.py:69-172](), [headroom/telemetry/context.py:1-114](), [headroom/dashboard/templates/dashboard.html:127-138]()

---

## Code Entity Mapping

The following diagram aligns the natural language observability components to their implementing classes and logic in the codebase:

```mermaid
classDiagram
    class PrometheusMetrics {
        +requests_total: int
        +tokens_saved_total: int
        +compressions_by_strategy: dict
        +record_request()
        +record_stack(stack_name)
    }
    class SavingsTracker {
        +path: str
        +record_compression_savings()
        +snapshot()
        +record_request(model, tokens_saved, project)
    }
    class TelemetryContext {
        +detect_install_mode()
        +detect_stack()
        +normalize_stack()
    }
    class CostTracker {
        +record_tokens(model, tokens_saved, tokens_sent)
        +stats()
    }

    PrometheusMetrics --> SavingsTracker : updates durable savings [headroom/proxy/prometheus_metrics.py:74]
    PrometheusMetrics --> CostTracker : uses for pricing metadata [headroom/proxy/prometheus_metrics.py:75]
    PrometheusMetrics --> TelemetryContext : uses for labeling [headroom/telemetry/context.py:102]
    CostTracker --> SavingsTracker : provides cost estimation [headroom/proxy/cost.py:144-155]
```

**Sources:**
[headroom/proxy/prometheus_metrics.py:69-99](), [headroom/proxy/savings_tracker.py:112-145](), [headroom/telemetry/context.py:102-114](), [headroom/proxy/cost.py:141-159]()

---

For in-depth technical documentation covering the specifics of each observability component, refer to the following child pages:

- [Dashboard & Savings Tracker](#13.1) — Details on the web dashboard UI implementation, session and history rollups, API endpoints, CSV export, and the live transformation feed.
- [Prometheus, OTel & Langfuse](#13.2) — Comprehensive coverage of Prometheus metrics counters and histograms, OpenTelemetry OTLP export paths, Langfuse distributed tracing integration, and the TelemetryBeacon configuration and behavior.

---

# Page: Dashboard & Savings Tracker

# Dashboard & Savings Tracker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/cli/perf.py](headroom/cli/perf.py)
- [headroom/dashboard/templates/dashboard.html](headroom/dashboard/templates/dashboard.html)
- [headroom/perf/__init__.py](headroom/perf/__init__.py)
- [headroom/perf/analyzer.py](headroom/perf/analyzer.py)
- [headroom/pricing/litellm_pricing.py](headroom/pricing/litellm_pricing.py)
- [headroom/proxy/cost.py](headroom/proxy/cost.py)
- [headroom/proxy/prometheus_metrics.py](headroom/proxy/prometheus_metrics.py)
- [headroom/proxy/rate_limiter.py](headroom/proxy/rate_limiter.py)
- [headroom/proxy/savings_tracker.py](headroom/proxy/savings_tracker.py)
- [tests/test_cli_perf_format.py](tests/test_cli_perf_format.py)
- [tests/test_cost_tracker_counterfactual.py](tests/test_cost_tracker_counterfactual.py)
- [tests/test_dashboard_cache_lifetime_playwright.py](tests/test_dashboard_cache_lifetime_playwright.py)
- [tests/test_dashboard_cache_ttl_playwright.py](tests/test_dashboard_cache_ttl_playwright.py)
- [tests/test_pricing_litellm.py](tests/test_pricing_litellm.py)
- [tests/test_proxy_cache_ttl_metrics.py](tests/test_proxy_cache_ttl_metrics.py)
- [tests/test_proxy_dashboard_stats_cache.py](tests/test_proxy_dashboard_stats_cache.py)
- [tests/test_proxy_project_savings.py](tests/test_proxy_project_savings.py)
- [tests/test_proxy_savings_history.py](tests/test_proxy_savings_history.py)
- [tests/test_proxy_streaming_resilience.py](tests/test_proxy_streaming_resilience.py)

</details>



The Headroom Dashboard is a real-time observability interface that visualizes token savings, cost reductions, and the live transformation pipeline. It is powered by a high-performance metrics engine and a persistent tracking system that ensures historical data survives proxy restarts and serves multiple dashboard instances.

---

## Dashboard Architecture

The dashboard is implemented as a single-page application (SPA) using a lightweight stack that places minimal overhead on the proxy server. The key technologies powering it are:

- **Alpine.js**: Lightweight reactive state management for interactivity and UI logic [headroom/dashboard/templates/dashboard.html:9]().
- **HTMX**: Simplifies server-driven content updates and dynamic partial page reloads [headroom/dashboard/templates/dashboard.html:8]().

The dashboard HTML template `dashboard.html` embeds Alpine.js and HTMX, as well as Tailwind CSS for styling. It is found at `headroom/dashboard/templates/dashboard.html`.

### Key UI Components & Data Flow

1. **Hero Metrics Panel**  
   Shows proxy savings in USD, token savings counts, and overhead metrics that update live. This area reflects aggregate stats like lifetime savings, session savings, and compression ratios [headroom/dashboard/templates/dashboard.html:103-150]().

2. **View Modes Toggle**  
   Allows switching between `session` view (stats since proxy start or current session) and `history` view (long-term durable rollups) [headroom/dashboard/templates/dashboard.html:112-123]().

3. **Live Transformation Feed**  
   A collapsible feed panel showing individual compression/transformation events streaming in near real-time. This feed updates via periodic polling and leverages HTMX to update the DOM fragments dynamically [headroom/dashboard/templates/dashboard.html:65-71]().

4. **Status Indicators**  
   Live health status, version number, and anonymous telemetry status are shown in the header bar [headroom/dashboard/templates/dashboard.html:106-135]().

### Dashboard Entity Mapping

A conceptual overview illustrating how the browser UI components interact with backend entities such as API endpoints and persisted JSON files:

Title: Dashboard Interaction Flow
```mermaid
graph TD
    subgraph "Browser (Natural Language Space)"
        UI["Web Dashboard"]
        Feed["Live Feed Drawer"]
        Toggle["Session/History Toggle"]
    end

    subgraph "Proxy Server (Code Entity Space)"
        API_Stats["/stats Endpoint"]
        API_History["/stats-history Endpoint"]
        API_Feed["/transformations/feed Endpoint"]
        
        ST["SavingsTracker Class"]
        PM["PrometheusMetrics Class"]
        
        JSON[".headroom/proxy_savings.json"]
    end

    UI -- "GET" --> API_Stats
    Toggle -- "GET" --> API_History
    Feed -- "GET" --> API_Feed
    
    API_Stats -- "reads" --> PM
    API_History -- "reads" --> ST
    
    ST -- "persists to" --> JSON
    PM -- "updates" --> ST
```

This diagram clarifies how the web dashboard queries proxy endpoints to fetch aggregated stats and history rollups, which are backed by the `PrometheusMetrics` and `SavingsTracker` classes on the server. The `SavingsTracker` persists to a JSON file for durability across restarts.

Sources:  
[headroom/dashboard/templates/dashboard.html:1-150](),  
[headroom/proxy/savings_tracker.py:3-6](),  
[headroom/proxy/prometheus_metrics.py:62-108]()

---

## SavingsTracker Persistence

The `SavingsTracker` class manages durable aggregation of the proxy's token savings, compression statistics, and cost estimates. It writes data to a local JSON file (default `~/.headroom/proxy_savings.json`) to survive process restarts [headroom/proxy/savings_tracker.py:27-28]().

### Aggregation Levels

- **Lifetime Stats** — cumulative totals aggregated since the first Headroom installation [headroom/proxy/savings_tracker.py:307-313]().
- **Display Session** — aggregation scoped to the current proxy process uptime, which expires after 60 minutes of inactivity [headroom/proxy/savings_tracker.py:35]().
- **History Rollups** — time-bucketed summaries (hour, day, week, month) which enable trend graphs and historical analysis [headroom/proxy/savings_tracker.py:93-103]().

The tracker implements retention logic to prune old history based on `max_history_points` and `max_history_age_days` [headroom/proxy/savings_tracker.py:30-33]().

### Cost & Token Savings Estimation

The tracker estimates token savings in USD using **LiteLLM** if available, leveraging real model cost data [headroom/proxy/savings_tracker.py:37-56](). It uses provider-specific multipliers to account for prefix cache discounts (e.g., Anthropic's 90% read discount) [headroom/proxy/cost.py:48-69]().

| Function | Description |
|---|---|
| `_estimate_compression_savings_usd` | Multiplies tokens saved on input by model's input cost per token [headroom/proxy/savings_tracker.py:198-216](). |
| `_estimate_cache_savings_usd` | Estimates cache-read savings in USD — the discount delta vs list price [headroom/proxy/savings_tracker.py:217-247](). |
| `record_compression_savings` | Primary API to record a compression event, updating lifetime/session/history aggregates and persisting to disk [headroom/proxy/savings_tracker.py:292-340](). |

### CSV Export

The tracker provides a `to_csv()` method that converts history data into a CSV string using `DictWriter`. This is utilized by the proxy to provide downloadable reports [headroom/proxy/savings_tracker.py:461-480]().

Sources:  
[headroom/proxy/savings_tracker.py:25-480](),  
[headroom/proxy/cost.py:48-69](),
[tests/test_proxy_savings_history.py:44-210]()

---

## Statistics Endpoints

The proxy server serves several JSON endpoints used by the dashboard and CLI.

### `/stats`

Returns a comprehensive snapshot encompassing:
- **Token metrics**: input, output, and saved totals [headroom/proxy/prometheus_metrics.py:97-99]().
- **Strategy breakdown**: Success rates and tokens saved per compressor (e.g., `smart_crusher`) [headroom/proxy/prometheus_metrics.py:117-118]().
- **Prefix Cache Stats**: Provider-aware prefix cache statistics including observed TTL buckets (5m, 1h) and net savings [headroom/proxy/cost.py:112-180]().

### `/stats-history`

Exposes the durable history rollups from `SavingsTracker`. It supports CSV format via `?format=csv`, allowing users to export historical performance data [headroom/proxy/savings_tracker.py:461-480]().

---

## Data Flow: From Request to Dashboard

Title: Telemetry and Persistence Pipeline
```mermaid
sequenceDiagram
    participant LLM as "LLM Provider"
    participant Proxy as "Proxy Handler"
    participant PM as "PrometheusMetrics"
    participant ST as "SavingsTracker"
    participant DB as "Dashboard UI"

    Proxy->>LLM: POST /v1/chat/completions
    LLM-->>Proxy: 200 OK (Usage Data)
    Proxy->>PM: record_request(tokens_saved, input_tokens)
    PM->>ST: record_compression_savings(model, tokens_saved)
    Note over ST: Update JSON File
    DB->>Proxy: GET /stats
    Proxy->>PM: get_snapshot()
    PM-->>DB: JSON Stats
```

This sequence illustrates how token usage returned from providers is captured by the `PrometheusMetrics` system and immediately persisted by `SavingsTracker` before being served to the Dashboard UI.

Sources:  
[headroom/proxy/prometheus_metrics.py:315-360](),  
[headroom/proxy/savings_tracker.py:292-340](),  
[headroom/proxy/cost.py:112-132]()

---

## Summary

The Headroom Dashboard and SavingsTracker provide a robust observability stack for monitoring context optimization. By combining real-time metrics in `PrometheusMetrics` with durable file-based persistence in `SavingsTracker`, the system ensures that users have access to both immediate performance data and long-term ROI trends.

Sources:  
[headroom/dashboard/templates/dashboard.html:1-150](),  
[headroom/proxy/savings_tracker.py:1-480](),  
[headroom/proxy/prometheus_metrics.py:62-200](),  
[headroom/proxy/cost.py:112-200]()

---

# Page: Prometheus, OTel & Langfuse

# Prometheus, OTel & Langfuse

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [SECURITY.md](SECURITY.md)
- [crates/headroom-proxy/src/handlers/responses.rs](crates/headroom-proxy/src/handlers/responses.rs)
- [crates/headroom-proxy/src/observability/cache_hit_rate.rs](crates/headroom-proxy/src/observability/cache_hit_rate.rs)
- [crates/headroom-proxy/src/observability/metric_names.rs](crates/headroom-proxy/src/observability/metric_names.rs)
- [crates/headroom-proxy/src/observability/mod.rs](crates/headroom-proxy/src/observability/mod.rs)
- [crates/headroom-proxy/src/observability/prometheus.rs](crates/headroom-proxy/src/observability/prometheus.rs)
- [crates/headroom-proxy/src/observability/proxy_metrics.rs](crates/headroom-proxy/src/observability/proxy_metrics.rs)
- [crates/headroom-proxy/tests/integration_metrics.rs](crates/headroom-proxy/tests/integration_metrics.rs)
- [docs/content/docs/claude-code-vertex.mdx](docs/content/docs/claude-code-vertex.mdx)
- [docs/observability.md](docs/observability.md)
- [headroom/dashboard/templates/dashboard.html](headroom/dashboard/templates/dashboard.html)
- [headroom/proxy/cost.py](headroom/proxy/cost.py)
- [headroom/proxy/prometheus_metrics.py](headroom/proxy/prometheus_metrics.py)
- [headroom/proxy/request_logger.py](headroom/proxy/request_logger.py)
- [headroom/proxy/savings_tracker.py](headroom/proxy/savings_tracker.py)
- [headroom/telemetry/collector.py](headroom/telemetry/collector.py)
- [headroom/telemetry/context.py](headroom/telemetry/context.py)
- [tests/test_compression_observability.py](tests/test_compression_observability.py)
- [tests/test_dashboard_cache_lifetime_playwright.py](tests/test_dashboard_cache_lifetime_playwright.py)
- [tests/test_dashboard_cache_ttl_playwright.py](tests/test_dashboard_cache_ttl_playwright.py)
- [tests/test_image_log_redaction.py](tests/test_image_log_redaction.py)
- [tests/test_proxy_cache_ttl_metrics.py](tests/test_proxy_cache_ttl_metrics.py)
- [tests/test_proxy_dashboard_stats_cache.py](tests/test_proxy_dashboard_stats_cache.py)
- [tests/test_proxy_project_savings.py](tests/test_proxy_project_savings.py)
- [tests/test_proxy_savings_history.py](tests/test_proxy_savings_history.py)
- [tests/test_proxy_telemetry_env.py](tests/test_proxy_telemetry_env.py)
- [tests/test_telemetry.py](tests/test_telemetry.py)
- [tests/test_telemetry_context.py](tests/test_telemetry_context.py)
- [tests/test_telemetry_warning.py](tests/test_telemetry_warning.py)
- [wiki/getting-started.md](wiki/getting-started.md)

</details>



This page documents the observability stack in Headroom for monitoring performance, tracing requests, and reporting anonymous usage. It covers the internal `PrometheusMetrics` system, OpenTelemetry (OTel) export, Langfuse distributed tracing, and the `TelemetryBeacon` anonymous usage reporting to Supabase.

---

## Prometheus Metrics

Headroom’s `PrometheusMetrics` class is the primary collector for operational telemetry within the proxy. It tracks request counts, token usage, compression efficiency, latencies, and cache performance in a format compatible with Prometheus scrapers.

### Key Metrics and Implementation

The `PrometheusMetrics` instance maintains internal counters and histograms, populated via the `record_request` method [headroom/proxy/prometheus_metrics.py:182-211]().

| Metric Name | Type | Description |
| :--- | :--- | :--- |
| `headroom_requests_total` | Counter | Total LLM requests processed [headroom/proxy/prometheus_metrics.py:82](). |
| `headroom_tokens_saved_total` | Counter | Cumulative tokens saved via compression [headroom/proxy/prometheus_metrics.py:99](). |
| `headroom_attempted_input_tokens_total` | Counter | Denominator for active compression ratio [headroom/proxy/prometheus_metrics.py:107](). |
| `headroom_latency_ms` | Histogram | Full request processing time [headroom/proxy/prometheus_metrics.py:150](). |
| `headroom_overhead_ms` | Histogram | Time spent purely on Headroom optimizations [headroom/proxy/prometheus_metrics.py:156](). |
| `headroom_ttfb_ms` | Histogram | Time-to-first-byte from the upstream provider [headroom/proxy/prometheus_metrics.py:162](). |

### Per-Strategy Observability
To prevent silent regressions in compression quality, the system tracks events by strategy (e.g., `smart_crusher`, `code_aware`) [headroom/proxy/prometheus_metrics.py:117-118](). These are updated via the `CompressionObserver` protocol [tests/test_compression_observability.py:84-95]().

### Prefix Cache Statistics
The proxy tracks provider-specific cache performance (Anthropic, OpenAI, Gemini). It calculates `savings_usd` by applying multipliers to the list price of the model [headroom/proxy/cost.py:48-69](). For Anthropic, it specifically tracks observed TTL buckets (5m vs 1h) [headroom/proxy/cost.py:164-169]().

Sources: [headroom/proxy/prometheus_metrics.py:69-179](), [headroom/proxy/cost.py:112-185](), [tests/test_compression_observability.py:1-31]()

---

## OpenTelemetry (OTel) Metrics & Tracing

Headroom integrates with OpenTelemetry to export metrics and traces to standard collectors (e.g., Jaeger, Honeycomb, or OTel Collector).

- **Implementation**: The `HeadroomOtelMetrics` class handles the mapping of internal metrics to OTel instruments.
- **Export**: Uses the OTLP exporter over HTTP/protobuf. This is enabled by the `otel` extra in `pyproject.toml`.
- **Instrumentation**: The system uses `opentelemetry-api` for instrumentation, ensuring no-op behavior if the SDK is not installed [headroom/proxy/prometheus_metrics.py:19-20]().

Sources: [headroom/proxy/prometheus_metrics.py:19-25](), [headroom/proxy/prometheus_metrics.py:73-78]()

---

## Langfuse Distributed Tracing

Langfuse integration allows developers to trace the lifecycle of a compressed request, including the "before" and "after" state of the context.

- **Tracing Spans**: Each compression event creates a span containing the strategy used and the resulting token savings.
- **Metadata**: Traces are enriched with model names, provider info, and cost estimates derived from `CostTracker` [headroom/proxy/cost.py:41-60]().

Sources: [headroom/proxy/cost.py:1-40](), [headroom/proxy/prometheus_metrics.py:1-8]()

---

## TelemetryBeacon: Anonymous Usage Reporting

The `TelemetryBeacon` is a background process that reports aggregate, anonymous usage data to a Supabase backend.

### Identity and Privacy
- **Anonymization**: Identifiers are hashed. The `instance_id` is a SHA256 hash of the machine hostname [headroom/telemetry/context.py:1-12]().
- **No PII**: No prompts, tool outputs, or sensitive content are ever transmitted.
- **Opt-out**: Controlled via `HEADROOM_TELEMETRY=off` or the `--no-telemetry` flag.

### Context Detection
The beacon reports two key identity fields:
1. **`install_mode`**: Detected as `persistent`, `on_demand`, or `wrapped` (if spawned by `headroom wrap`) [headroom/telemetry/context.py:67-78]().
2. **`headroom_stack`**: Identifies the calling environment (e.g., `wrap_claude`, `adapter_ts_openai`) using the `X-Headroom-Stack` header or environment variables [headroom/telemetry/context.py:102-115]().

### Data Flow Diagram

Title: Telemetry Data Flow
```mermaid
flowchart TD
    subgraph "Local Environment"
        A["PrometheusMetrics"] -- "Aggregates" --> B["/stats endpoint"]
        B -- "Polls" --> C["TelemetryBeacon._report()"]
        D["Context Detection"] -- "install_mode / stack" --> C
    end
    
    subgraph "Remote Sink"
        C -- "HTTPS POST (JSON)" --> E["Supabase (proxy_telemetry_v2)"]
    end

    subgraph "Code Entities"
        C["TelemetryBeacon (headroom/telemetry/beacon.py)"]
        D["detect_stack (headroom/telemetry/context.py)"]
    end
```
Sources: [headroom/telemetry/context.py:1-139](), [headroom/proxy/prometheus_metrics.py:82-100]()

---

## Mapping Natural Language to Code Entities

### 1. Observability Mapping
This diagram maps high-level observability concepts to the specific classes and files that implement them.

Title: Natural Language to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["Operational Metrics"]
        N2["Cost & Savings Tracking"]
        N3["Usage Reporting"]
        N4["Log Redaction"]
    end

    subgraph "Code Entity Space"
        C1["PrometheusMetrics (headroom/proxy/prometheus_metrics.py)"]
        C2["SavingsTracker (headroom/proxy/savings_tracker.py)"]
        C3["TelemetryBeacon (headroom/telemetry/beacon.py)"]
        C4["RequestLogger (headroom/proxy/request_logger.py)"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    N4 --> C4
```
Sources: [headroom/proxy/prometheus_metrics.py:69-71](), [headroom/proxy/savings_tracker.py:112-116](), [headroom/proxy/request_logger.py:1-20]()

### 2. Request Logging and Redaction
Headroom redacts large base64 image payloads from logs to prevent disk saturation.

Title: Image Redaction Logic
```mermaid
flowchart TD
    A["Incoming Request/Response"] --> B["RequestLogger.redact_image_base64()"]
    B --> C["_redact_value()"]
    C -- "Check field name" --> D{"In IMAGE_BEARING_FIELD_NAMES?"}
    D -- "Yes" --> E{"Size > 1024 bytes?"}
    E -- "Yes" --> F["Replace with <image:base64-redacted>"]
    F --> G["Increment _redactions_total"]
    
    subgraph "Constants (headroom/proxy/request_logger.py)"
        D
        E
    end
```
Sources: [headroom/proxy/request_logger.py:48-78](), [headroom/proxy/request_logger.py:133-172]()

---

## Savings Persistence

To ensure metrics survive proxy restarts, the `SavingsTracker` persists data to `~/.headroom/proxy_savings.json` [headroom/proxy/savings_tracker.py:28-31]().

- **Schema Versioning**: The tracker handles migrations across schema versions (currently version 4) [headroom/proxy/savings_tracker.py:31]().
- **Batching**: To avoid blocking the event loop, file writes are batched every 25 requests [headroom/proxy/prometheus_metrics.py:66]().
- **LiteLLM Integration**: If available, LiteLLM is used to provide accurate per-model pricing for USD savings estimation [headroom/proxy/savings_tracker.py:198-215]().

Sources: [headroom/proxy/savings_tracker.py:1-40](), [headroom/proxy/prometheus_metrics.py:63-66](), [headroom/proxy/savings_tracker.py:112-145]()

---

# Page: Image Compression

# Image Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [.gitleaks.toml](.gitleaks.toml)
- [headroom/image/compressor.py](headroom/image/compressor.py)
- [headroom/image/onnx_router.py](headroom/image/onnx_router.py)
- [headroom/image/trained_router.py](headroom/image/trained_router.py)
- [headroom/memory/models.py](headroom/memory/models.py)
- [headroom/models/ml_models.py](headroom/models/ml_models.py)
- [headroom/onnx_runtime.py](headroom/onnx_runtime.py)
- [headroom/paths.py](headroom/paths.py)
- [headroom/proxy/handlers/_debug_dump.py](headroom/proxy/handlers/_debug_dump.py)
- [headroom/relevance/embedding.py](headroom/relevance/embedding.py)
- [tests/test_image_compression.py](tests/test_image_compression.py)
- [tests/test_image_compressor.py](tests/test_image_compressor.py)
- [tests/test_image_ocr_api_compat.py](tests/test_image_ocr_api_compat.py)
- [tests/test_paths.py](tests/test_paths.py)

</details>



Headroom provides a dedicated image token optimization pipeline aimed at significantly reducing the token cost of vision-based LLM requests. By detecting images embedded in chat messages, extracting the user’s query intent, and routing to an optimal compression technique using a trained ML model, Headroom achieves up to 99% token savings while maintaining semantic fidelity.

## Core Image Compression Pipeline Overview

The centerpiece of image compression in Headroom is the `ImageCompressor` class [headroom/image/compressor.py:116-164](). It performs a seamless multi-step process:

1.  **Image Detection**: Scans provider-specific message formats (OpenAI, Anthropic, Google) to identify images embedded as base64, `inlineData`, or URLs [headroom/image/compressor.py:174-190]().
2.  **Query Extraction**: Extracts the most relevant user prompt or question from message history that dictates how the image should be compressed [headroom/image/compressor.py:192-212]().
3.  **Technique Routing**: Uses the `TrainedRouter` (a fine-tuned MiniLM classifier combined with SigLIP image analysis) to determine the best compression approach for each image [headroom/image/trained_router.py:89-130]().
4.  **Transformation & Compression**: Applies the selected technique such as resizing, quality reduction, cropping, or OCR text extraction. The images are then re-encoded in formats compatible with the target LLM provider.
5.  **Savings Tracking**: Measures token savings from compression for telemetry and adaptation via the `CompressionResult` dataclass [headroom/image/compressor.py:101-114]().

Title: Image Optimization Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Text Query / Prompt"]
    end

    subgraph "Image Data Space"
        RawImage["Raw Image Data (base64, bytes, URL)"]
    end

    subgraph "Code Entity Space"
        [ImageCompressor] --> [TrainedRouter]
        [ImageCompressor] --> [TileOptimizer]
        [TrainedRouter] --> [MLModelRegistry]
        [ImageCompressor] --> [RapidOCR]
    end

    UserQuery --> [ImageCompressor]
    RawImage --> [ImageCompressor]
    [ImageCompressor] -- "classify(query, image)" --> [TrainedRouter]
    [TrainedRouter] -- "RouteDecision" --> [ImageCompressor]
    [ImageCompressor] -- "OCR Replacement" --> [RapidOCR]
    [ImageCompressor] -- "Tile snaps" --> [TileOptimizer]
    [TileOptimizer] --> OptimizedTokens["Optimized Image Tokens for Provider"]
```

**Sources:** [headroom/image/compressor.py:116-164](), [headroom/image/trained_router.py:89-130](), [headroom/image/tile_optimizer.py:15-21]()

---

## Image Compression Techniques

Headroom supports multiple specialized `Technique` strategies, each suited for particular query intents and image characteristics:

| Technique | Description | Approx. Token Savings | Implementation Overview |
| :--- | :--- | :--- | :--- |
| `TRANSCODE` | Replace image tokens entirely with OCR-extracted text description | ~99% | OCR-based text extraction and replacement [headroom/image/trained_router.py:61]() |
| `CROP` | Extract and keep only relevant image region | 50-90% | Region cropping based on query and image analysis [headroom/image/trained_router.py:62]() |
| `PRESERVE` | Keep full original image without compression | 0% | No token savings; used for fine-detail queries [headroom/image/trained_router.py:63]() |
| `FULL_LOW` | Use full image but reduce detail and quality | ~87% | Resize and lower quality [headroom/image/trained_router.py:64]() |

These techniques are represented as the `Technique` Enum in the router modules [headroom/image/trained_router.py:58-65]().

---

## Intelligent ML-Based Technique Routing

Determining the correct technique per image is driven by the `TrainedRouter`, which combines both textual and image signals for optimal decision-making.

### Signals used:

*   **Query Intent Classification**: A MiniLM transformer model fine-tuned on 1157 labeled examples predicts the compression intent based on the user's query text with 93.7% accuracy [headroom/image/trained_router.py:3-9, 89-130]().
*   **Image Property Analysis (SigLIP)**: A complementary SigLIP model extracts semantic image features like `has_text`, `is_document`, `is_complex`, and `has_small_details` to inform technique suitability [headroom/image/trained_router.py:68-75, 112-129]().

### ONNX Runtime Integration
To minimize dependencies and improve performance, Headroom provides `OnnxTechniqueRouter` [headroom/image/onnx_router.py:34-43](). This implementation uses INT8-quantized ONNX models for both the MiniLM classifier and SigLIP encoder, achieving a 15x size reduction compared to PyTorch versions [headroom/image/onnx_router.py:3-9](). Supply-chain integrity is maintained by pinning these artifacts to immutable commit SHAs [headroom/onnx_runtime.py:10-22]().

Title: Multimodal Routing Logic
```mermaid
graph TD
    subgraph "Input Processing"
        Query["query: str"]
        ImgData["image_data: bytes"]
    end

    subgraph "Model Components"
        [OnnxTechniqueRouter] -- "classify_query()" --> [MiniLM_ONNX]
        [OnnxTechniqueRouter] -- "analyze_image()" --> [SigLIP_ONNX]
    end

    subgraph "Output"
        [OnnxTechniqueRouter] -- "RouteDecision" --> Technique["Technique (Enum)"]
    end

    Query --> [OnnxTechniqueRouter]
    ImgData --> [OnnxTechniqueRouter]
```

**Sources:** [headroom/image/trained_router.py:89-130](), [headroom/image/onnx_router.py:34-181](), [headroom/onnx_runtime.py:1-22]()

---

## Provider-Specific Encoding and Token Estimation

After compression, images are encoded to formats optimized for each LLM provider. Token estimation is handled by pure-math optimizers to avoid unnecessary API calls:

*   **OpenAI**: Uses tile-based token estimation (e.g., 512x512 tiles). `find_optimal_openai_dimensions` snaps images to tile boundaries to maximize quality within a token tier [headroom/image/tile_optimizer.py:19, 82-100]().
*   **Anthropic**: Calculates tokens using `(width * height) / 750` after internal resizing to a 1.15 megapixel cap [headroom/image/tile_optimizer.py:16, 57-72]().

The token estimation logic is validated through extensive regression testing [tests/test_image_compression.py:40-110]().

---

## Integration with Headroom Proxy and SDK

Image compression is integrated through the following mechanisms:

*   **TransformPipeline**: Orchestrates the call to `ImageCompressor.compress()` as part of the broader request transformation sequence.
*   **Proxy Integration**: The proxy evaluates whether an image should be compressed based on budget, model limits, and relevance scoring.
*   **Relevance Scoring**: Semantic relevance for images can be scored using the `EmbeddingScorer`, which uses `fastembed` and `bge-small-en-v1.5` to match image content (or extracted text) against the user context [headroom/relevance/embedding.py:106-123]().

These integration details and decision rules are further explained in child pages:

*   [Image Compressor & ONNX Router](#14.1) — Detailed inner workings of `ImageCompressor`, ML technique selection using ONNX runtime, OCR backend abstraction (v1 vs v3 rapidocr), and provider-specific base64 encoding.
*   [Image Compression Decision & Proxy Integration](#14.2) — How the proxy decides to compress or skip images, relevance scoring from image memory ranker, and integration into proxy request lifecycles.

---

## Resource and Model Management

*   **Lazy Loading**: Models (MiniLM classifier, SigLIP image processor) are lazily loaded via the centralized `MLModelRegistry` to avoid redundant memory consumption and initialization overhead [headroom/models/ml_models.py:43-120](), [headroom/image/compressor.py:154-164]().
*   **OCR Compatibility**: Supports both `rapidocr-onnxruntime` (tuple-based result) and `rapidocr` 3.x (dataclass-based result) to ensure compatibility across Python 3.10-3.13 [headroom/image/compressor.py:39-88]().
*   **Memory Management**: Heavyweight models can be explicitly released using `ImageCompressor.close()` or `MLModelRegistry.unload()`. On Linux, `trim_process_heap()` is used to return unused memory to the OS [headroom/image/compressor.py:166-172](), [headroom/onnx_runtime.py:109-123]().

---

**Sources:**
- `headroom/image/compressor.py:1-212`
- `headroom/image/trained_router.py:1-130`
- `headroom/image/onnx_router.py:1-181`
- `headroom/onnx_runtime.py:1-123`
- `headroom/models/ml_models.py:43-218`
- `headroom/relevance/embedding.py:1-123`
- `headroom/image/tile_optimizer.py:1-21`
- `tests/test_image_compression.py:40-110`

---

# Page: Image Compressor & ONNX Router

# Image Compressor & ONNX Router

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [.gitleaks.toml](.gitleaks.toml)
- [headroom/image/compressor.py](headroom/image/compressor.py)
- [headroom/image/onnx_router.py](headroom/image/onnx_router.py)
- [headroom/image/trained_router.py](headroom/image/trained_router.py)
- [headroom/memory/models.py](headroom/memory/models.py)
- [headroom/models/ml_models.py](headroom/models/ml_models.py)
- [headroom/onnx_runtime.py](headroom/onnx_runtime.py)
- [headroom/paths.py](headroom/paths.py)
- [headroom/proxy/handlers/_debug_dump.py](headroom/proxy/handlers/_debug_dump.py)
- [headroom/relevance/embedding.py](headroom/relevance/embedding.py)
- [tests/test_image_compression.py](tests/test_image_compression.py)
- [tests/test_image_compressor.py](tests/test_image_compressor.py)
- [tests/test_image_ocr_api_compat.py](tests/test_image_ocr_api_compat.py)
- [tests/test_paths.py](tests/test_paths.py)

</details>



This page details the implementation and data flow of Headroom's Image Compressor system, which performs seamless image token optimization for LLM applications. It covers the `ImageCompressor` entry point, the `TrainedRouter` technique selection model, ONNX runtime integration for machine-learning based routing, provider-specific base64 encoding patterns, and the tracking of token savings.

---

## ImageCompressor Entry Point

`ImageCompressor` is the main interface in Headroom for image token compression in LLM requests. It automatically detects embedded images in messages, extracts textual queries from user inputs, routes to an appropriate image compression technique based on a trained ML model, applies provider-specific encoding optimizations, and tracks token savings. [headroom/image/compressor.py:116-129]()

### Responsibilities and Behavior

- **Image Detection:** Scans the messages list to detect images using keys associated with different providers:
  - OpenAI format: `type == "image_url"` [headroom/image/compressor.py:182-183]()
  - Anthropic format: `type == "image"` [headroom/image/compressor.py:185-186]()
  - Google format: presence of `"inlineData"` [headroom/image/compressor.py:188-189]()
  
- **Query Extraction:** Iterates the message list in reverse, looking for the latest user message which contains text (string or text blocks). This query text drives the compression routing decision. [headroom/image/compressor.py:192-212]()

- **Technique Routing:** The extracted query and image data are passed to the router (either `TrainedRouter` or `OnnxTechniqueRouter`) to predict which compression technique to apply (`TRANSCODE`, `CROP`, `PRESERVE`, or `FULL_LOW`). [headroom/image/compressor.py:154-164]()

- **Savings Tracking:** Stores the latest compression stats in a `CompressionResult` dataclass that keeps track of original vs compressed token counts and estimated savings percentages. [headroom/image/compressor.py:100-114]()

### Usage Example
```python
from headroom.image import ImageCompressor

compressor = ImageCompressor()
# Compress images in a request
compressed = compressor.compress(messages, provider="openai")
# Check savings
print(f"Saved {compressor.last_savings}% tokens")
```
Sources: [headroom/image/compressor.py:1-20](), [headroom/image/compressor.py:116-212]()

### Data Flow Diagram: Image Compression Request

```mermaid
graph TD
    A["Incoming Messages"] -->|Image detection| B["ImageCompressor.has_images()"]
    B -- "Images Found" --> C["ImageCompressor._extract_query()"]
    C --> D["TrainedRouter.classify() / OnnxTechniqueRouter.classify()"]
    D --> E["Technique Selection Result"]
    E --> F["Provider-specific compression processing"]
    F --> G["Generate CompressionResult"]
    G --> H["Return compressed messages + tracking info"]
```
Sources: [headroom/image/compressor.py:116-212](), [headroom/image/compressor.py:174-190](), [headroom/image/compressor.py:100-114]()

---

## TrainedRouter Technique Selection

`TrainedRouter` is the ML-driven selector that maps image + query signals to an appropriate image compression technique. It uses a combination of a fine-tuned MiniLM classifier for query intent and SigLIP for image property analysis. [headroom/image/trained_router.py:1-9]()

### Supported Techniques

| Technique    | Description                                       | Typical Token Savings    |
|--------------|-------------------------------------------------|-------------------------|
| `TRANSCODE`  | Replace image content by text description (OCR-replace) | ~99%                    |
| `CROP`       | Extract relevant region (e.g. focused sub-image) | 50-90%                  |
| `FULL_LOW`   | Full image, lower quality/resolution | ~87%                    |
| `PRESERVE`   | Keep full quality (no compression) | 0%                       |

Sources: [headroom/image/trained_router.py:58-65]()

### Decision Inputs

- **Query Classifier:** Fine-tuned MiniLM model (e.g., `technique-router-mini`) classifies user textual query intent (93.7% accuracy). [headroom/image/trained_router.py:3-4](), [headroom/image/trained_router.py:174-183]()
- **Image Analysis:** SigLIP model analyzes image properties such as complexity, presence of text, and document-like features using pre-defined descriptions. [headroom/image/trained_router.py:112-129]()
- **Combined Logic:** The router combines textual predictions and image signals (extracted via `ImageSignals` dataclass) to make a confident decision. [headroom/image/trained_router.py:68-87]()

Sources: [headroom/image/trained_router.py:89-100](), [headroom/image/trained_router.py:112-129]()

---

## ONNX Runtime Integration for ML Routing

To reduce dependencies and improve performance, Headroom includes `OnnxTechniqueRouter`. This variant uses ONNX INT8 models for both query classification and image analysis, matching PyTorch accuracy at 15x smaller size with no GPU requirement. [headroom/image/onnx_router.py:1-10]()

### Key Components

- **Quantized Models:** Uses `technique-router-onnx` (~32 MB) and `siglip-image-encoder-onnx` (~95 MB). [headroom/image/onnx_router.py:34-43]()
- **Session Optimization:** `create_cpu_session_options` disables the CPU memory arena and pattern caches to reduce retained anonymous RSS on small VMs. [headroom/onnx_runtime.py:81-106]()
- **Heap Management:** On Linux, `trim_process_heap` asks `glibc` to return unused heap pages to the OS. [headroom/onnx_runtime.py:109-123]()

### Advantages

- **Local-First Download:** `hf_hub_download_local_first` avoids network HEAD requests if the model is already cached, utilizing pinned revisions for supply-chain integrity. [headroom/onnx_runtime.py:10-42](), [headroom/onnx_runtime.py:35-79]()
- **Model Registry:** `MLModelRegistry` provides thread-safe, lazy-loaded access to shared model instances to prevent redundant memory consumption. [headroom/models/ml_models.py:43-50]()

---
### ONNX Routing Architecture

```mermaid
graph LR
    subgraph "Natural Language Space"
        Query["User Query Text"]
        Image["Image Bytes / Pixels"]
    end
    subgraph "ONNX Runtime (headroom/onnx_runtime.py)"
        SessOpts["create_cpu_session_options()"]
        Trim["trim_process_heap()"]
    end
    subgraph "Model Integration (headroom/image/onnx_router.py)"
        Classifier["OnnxTechniqueRouter._classifier_session"]
        SigLIP["OnnxTechniqueRouter._siglip_session"]
        Tokenizer["Tokenizer.from_file()"]
    end
    Query --> Tokenizer
    Tokenizer --> Classifier
    Image --> SigLIP
    SessOpts --> Classifier
    SessOpts --> SigLIP
    Classifier --> Decision["RouteDecision (Technique)"]
    SigLIP --> Decision
```
Sources: [headroom/onnx_runtime.py:81-106](), [headroom/image/onnx_router.py:54-88](), [headroom/image/onnx_router.py:181-200]()

---

## OCR Backend and Provider-Specific Encoding

### OCR Backend Detection

Headroom supports two versions of the OCR backend ecosystem via `_resolve_rapidocr()` to handle the split in the `rapidocr` ecosystem (v1 vs v3). [headroom/image/compressor.py:39-51]()

- **v1 (`rapidocr_onnxruntime`):** Bundled ORT, capped at Python <3.13. Returns a tuple. [headroom/image/compressor.py:42-43]()
- **v3 (`rapidocr` 3.x):** Engine-agnostic, supports 3.13+. Returns a `RapidOCROutput` dataclass. [headroom/image/compressor.py:43-46]()

### Provider-Specific Image Encoding

When encoding compressed images, formats differ by provider to ensure compatibility:

| Provider | Image Representation                                     |
|----------|----------------------------------------------------------|
| OpenAI   | Base64 data URL: `"data:{media_type};base64,{data}"`     |
| Anthropic| Source dictionary: `{ "type": "base64", "media_type": ..., "data": ... }` |
| Google   | Inline data: `{"inlineData": {"mimeType": ..., "data": ...}}` |

Sources: [headroom/image/compressor.py:174-190](), [tests/test_image_compressor.py:117-164]()

---

## Token Estimation and Savings Tracking

Headroom computes estimated token costs before and after compression to track savings.

### Estimation Strategies

- **OpenAI:** Uses a tile-based approach. 512x512 tiles cost 170 tokens each, plus a base cost of 85 tokens. [tests/test_image_compression.py:40-50]()
- **Anthropic:** Calculates tokens using the formula `(width * height) / 750` after internal resizing to limits (max 1568px or 1.15MP). [tests/test_image_compression.py:57-71]()

### CompressionResult Model

`CompressionResult` captures metrics for every transformation: [headroom/image/compressor.py:100-114]()

- `original_tokens`: Estimated tokens before optimization.
- `compressed_tokens`: Estimated tokens after optimization.
- `technique`: The `Technique` enum value selected.
- `savings_percent`: Calculated as `(1 - compressed_tokens / original_tokens) * 100`.

### Savings Calculation Diagram

```mermaid
graph TD
    subgraph "CompressionResult (headroom/image/compressor.py)"
        OT["original_tokens"]
        CT["compressed_tokens"]
        SP["savings_percent"]
    end
    OT --> SP
    CT --> SP
    SP == "formula" ==> F["(1 - CT / OT) * 100"]
```
Sources: [headroom/image/compressor.py:100-114](), [tests/test_image_compression.py:39-71]()

---

# References to Code Entities

```mermaid
graph TB
    subgraph "Natural Language Space"
        Q["User Query Text"]
        M["Message List (LLM Input)"]
        I["Embedded Image Bytes"]
    end

    subgraph "Headroom Image Compression"
        IC["ImageCompressor (headroom/image/compressor.py)"]
        TR["TrainedRouter (headroom/image/trained_router.py)"]
        OR["OnnxTechniqueRouter (headroom/image/onnx_router.py)"]
        TC["Technique (Enum)"]
        CR["CompressionResult (dataclass)"]
        ORT["onnx_runtime.py helpers"]
    end

    M -->|detect images| IC
    M -->|extract query| IC
    IC --> TR
    IC --> OR
    TR --> TC
    OR --> TC
    IC --> ORT
    TC --> CR
    IC --> CR
```
Sources: [headroom/image/compressor.py:116-212](), [headroom/image/trained_router.py:58-87](), [headroom/image/onnx_router.py:34-43](), [headroom/onnx_runtime.py:1-10]()

```mermaid
graph TD
    subgraph "Provider Protocol Handlers"
        OA["OpenAI Format"]
        AN["Anthropic Format"]
        GG["Google Format"]
    end
    subgraph "ImageCompressor Logic"
        Detect["has_images()"]
        Extract["_extract_query()"]
    end
    Detect --> OA
    Detect --> AN
    Detect --> GG
    Extract --> OA
    Extract --> AN
```
Sources: [headroom/image/compressor.py:174-212](), [tests/test_image_compressor.py:232-245]()

---

# Page: Image Compression Decision & Proxy Integration

# Image Compression Decision & Proxy Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [headroom/cli/proxy.py](headroom/cli/proxy.py)
- [headroom/image/compressor.py](headroom/image/compressor.py)
- [headroom/image/trained_router.py](headroom/image/trained_router.py)
- [headroom/memory/models.py](headroom/memory/models.py)
- [headroom/models/ml_models.py](headroom/models/ml_models.py)
- [headroom/proxy/handlers/anthropic.py](headroom/proxy/handlers/anthropic.py)
- [headroom/proxy/handlers/gemini.py](headroom/proxy/handlers/gemini.py)
- [headroom/proxy/handlers/openai.py](headroom/proxy/handlers/openai.py)
- [headroom/proxy/handlers/streaming.py](headroom/proxy/handlers/streaming.py)
- [headroom/proxy/helpers.py](headroom/proxy/helpers.py)
- [headroom/proxy/models.py](headroom/proxy/models.py)
- [headroom/proxy/outcome.py](headroom/proxy/outcome.py)
- [headroom/proxy/server.py](headroom/proxy/server.py)
- [headroom/relevance/embedding.py](headroom/relevance/embedding.py)
- [tests/test_cli_proxy_env.py](tests/test_cli_proxy_env.py)
- [tests/test_image_compression.py](tests/test_image_compression.py)
- [tests/test_image_compressor.py](tests/test_image_compressor.py)
- [tests/test_image_ocr_api_compat.py](tests/test_image_ocr_api_compat.py)
- [tests/test_request_outcome.py](tests/test_request_outcome.py)

</details>



Headroom implements a centralized, value-type based decision pipeline for image compression within the proxy server. This architecture ensures that image optimization is governed by consistent rules across different provider protocols (OpenAI, Anthropic, Gemini) while providing high observability into why specific images were or were not compressed.

---

## Image Compression Decision Logic

The proxy utilizes a decision-making framework to determine if images within a request payload should be compressed. This logic is integrated directly into the request handlers for major providers.

### Decision Precedence and Rules

The image compression decision follows a strict priority order. The proxy applies these rules sequentially to decide whether image compression should be applied on a request:

| Priority | Reason                   | Condition                                                                                   |
|----------|--------------------------|---------------------------------------------------------------------------------------------|
| 1        | `bypass_header`          | The request carries an `x-headroom-bypass` header, which disables all compression optimizations [headroom/proxy/handlers/openai.py:28-28](). |
| 2        | `image_optimize_disabled`| The operator has disabled image optimization explicitly via `ProxyConfig.image_optimize = False` [headroom/proxy/models.py:126-126](). |
| 3        | `mode_passthrough`       | The proxy is running in passthrough mode (no optimization) [headroom/proxy/server.py:175-175](). |
| 4        | **Accepted**             | If optimization is enabled and no bypass is detected, image compression proceeds. |

These rules ensure that user preferences and operator settings take strict precedence over automatic compression. Opt-out headers immediately disable compression for that request, and global feature toggles override any attempt to compress.

### Integration in Protocol Handlers

Protocol handlers for OpenAI, Anthropic, and Gemini evaluate image compression eligibility before forwarding payloads upstream.

- **Anthropic Integration**: The `AnthropicHandlerMixin` specifically implements logic to handle messages. It ensures images are only compressed in the latest non-frozen user turn to preserve provider prefix-cache stability [headroom/proxy/handlers/anthropic.py:143-179]().
- **Gemini Integration**: The `GeminiHandlerMixin` detects non-text parts (like `inlineData` for images) using `_has_non_text_parts` [headroom/proxy/handlers/gemini.py:52-75](). It preserves these indices during text optimization and interleaves them back into the final payload using `_rebuild_gemini_contents` [headroom/proxy/handlers/gemini.py:76-108]().
- **OpenAI Integration**: The `OpenAIHandlerMixin` utilizes `CompressionDecision` to evaluate whether to apply transformations, including image-specific ones, before routing to `/chat/completions` or `/responses` [headroom/proxy/handlers/openai.py:59-86]().

---

### Image Compression Decision Flow Diagram

This diagram shows how protocol handlers interact with the compression logic and the final `RequestOutcome`.

```mermaid
graph TD
    subgraph "Proxy Handlers"
        OpenAI["OpenAIHandlerMixin (openai.py)"]
        Anthropic["AnthropicHandlerMixin (anthropic.py)"]
        Gemini["GeminiHandlerMixin (gemini.py)"]
    end

    subgraph "Decision Logic"
        Config["ProxyConfig (models.py)"]
        Bypass["_headroom_bypass_enabled() (helpers.py)"]
        Decision["CompressionDecision (compression_decision.py)"]
    end

    subgraph "Execution"
        ImgComp["ImageCompressor (image/compressor.py)"]
        Outcome["RequestOutcome (outcome.py)"]
    end

    OpenAI --> Decision
    Anthropic --> Decision
    Gemini --> Decision
    Config --> Decision
    Bypass --> Decision
    
    Decision -->|Eligible| ImgComp
    ImgComp --> Outcome
    Decision -->|Skipped| Outcome
```

Sources: [headroom/proxy/handlers/openai.py:59-86](), [headroom/proxy/handlers/anthropic.py:143-179](), [headroom/proxy/handlers/gemini.py:52-108](), [headroom/proxy/models.py:94-140](), [headroom/image/compressor.py:116-136]()

---

## Memory Ranking for Image Context

Headroom leverages a relevance ranking system to surface the most pertinent context for image content during multi-turn conversations. This is critical for systems like `CCR` (Compress-Cache-Retrieve) to decide which images to pull back into context.

### Recency and Relevance

The proxy uses embedding-based relevance scoring to rank image candidates. 
- **Candidate Representation**: Images and documents are represented as candidates containing metadata and similarity scores.
- **Ranking**: The system filters and sorts these candidates to ensure the LLM receives the most relevant visual context without exceeding token budgets.
- **Project Scoping**: The `AnthropicHandlerMixin` resolves workspace keys via `_resolve_ccr_workspace` to ensure retrieval is scoped to the correct project context, preventing cross-project image/text leaks [headroom/proxy/handlers/anthropic.py:114-170]().

### Memory Ranking Integration Diagram

This diagram illustrates the flow from a request containing image references to the retrieval of ranked candidates.

```mermaid
graph LR
    subgraph "Proxy Request"
        Req["Incoming Request"]
        Target["Upstream Provider"]
    end

    subgraph "Relevance Engine"
        Embed["Embedding.py (Vectorization)"]
        Match["Similarity Scoring"]
    end

    subgraph "Ranking Layer"
        Candidates["MemoryCandidate (memory/models.py)"]
        Sorted["Ranked Results"]
    end

    Req --> Embed
    Embed --> Match
    Match --> Candidates
    Candidates --> Sorted
    Sorted -->|Injected Context| Target
```

Sources: [headroom/relevance/embedding.py:1-20](), [headroom/proxy/outcome.py:101-138](), [headroom/proxy/handlers/anthropic.py:114-170]()

---

## Integration with Proxy Request Pipeline

The proxy integrates image compression decisions tightly into its core request processing stages.

### Key Integration Points

1. **Streaming Support**: For streaming responses, the proxy tracks usage across SSE chunks. The `StreamingMixin` parses usage metadata from providers like Anthropic, OpenAI, and Gemini to account for tokens consumed by images [headroom/proxy/handlers/streaming.py:124-180]().
2. **Outcome Tracking**: Every decision is recorded in a `RequestOutcome` object. This includes `original_tokens`, `optimized_tokens`, and `transforms_applied` (e.g., "image_compression") [headroom/proxy/outcome.py:37-125]().
3. **Latency Management**: Image compression is a potentially high-latency operation. The proxy tracks `optimization_latency_ms` and `overhead_ms` to ensure that image processing does not degrade the user experience [headroom/proxy/models.py:38-39](), [headroom/proxy/outcome.py:90-99]().
4. **Error Handling**: If image compression fails or times out, the proxy is designed to "fail open," forwarding the original image to ensure the request completes successfully [headroom/proxy/handlers/openai.py:26-32]().

### Model Lifecycle Management

Machine learning models used for image analysis (like OCR or compression routers) are managed to prevent memory exhaustion.
- **Lazy Loading**: The `ImageCompressor` lazy-loads the `TrainedRouter` only when `compress()` is called [headroom/image/compressor.py:154-164]().
- **OCR Backend**: RapidOCR is resolved at runtime, supporting both legacy and v3 API shapes for compatibility across Python versions [headroom/image/compressor.py:55-88]().
- **Resource Release**: The `close()` method releases heavyweight models held by the router [headroom/image/compressor.py:166-172]().

---

## Summary

- **Centralized Decisions**: Image compression is governed by `ProxyConfig` and request-level headers, unified across OpenAI, Anthropic, and Gemini handlers.
- **Cache Safety**: The proxy prioritizes "cache-safe" compression by modifying only the "live zone" of a conversation, particularly for Anthropic prefix caching.
- **Observability**: Every image optimization is tracked via `RequestOutcome`, providing clear visibility into token savings and latency overhead.
- **Robustness**: The pipeline includes timeouts and lazy-loading mechanisms to ensure high availability and resource efficiency.

Sources: [headroom/proxy/server.py:125-130](), [headroom/proxy/outcome.py:37-68](), [headroom/proxy/handlers/streaming.py:124-180](), [headroom/proxy/models.py:94-140](), [headroom/image/compressor.py:154-172]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [RUST_DEV.md](RUST_DEV.md)
- [crates/headroom-core/Cargo.toml](crates/headroom-core/Cargo.toml)
- [crates/headroom-core/src/transforms/live_zone.rs](crates/headroom-core/src/transforms/live_zone.rs)
- [crates/headroom-core/src/transforms/mod.rs](crates/headroom-core/src/transforms/mod.rs)
- [crates/headroom-proxy/Cargo.toml](crates/headroom-proxy/Cargo.toml)
- [crates/headroom-proxy/src/bedrock/invoke.rs](crates/headroom-proxy/src/bedrock/invoke.rs)
- [crates/headroom-proxy/src/bedrock/invoke_streaming.rs](crates/headroom-proxy/src/bedrock/invoke_streaming.rs)
- [crates/headroom-proxy/src/bedrock/mod.rs](crates/headroom-proxy/src/bedrock/mod.rs)
- [crates/headroom-proxy/src/config.rs](crates/headroom-proxy/src/config.rs)
- [crates/headroom-proxy/src/lib.rs](crates/headroom-proxy/src/lib.rs)
- [crates/headroom-proxy/src/proxy.rs](crates/headroom-proxy/src/proxy.rs)
- [crates/headroom-proxy/tests/common/mod.rs](crates/headroom-proxy/tests/common/mod.rs)
- [crates/headroom-py/src/lib.rs](crates/headroom-py/src/lib.rs)
- [docs/content/docs/api-reference.mdx](docs/content/docs/api-reference.mdx)
- [docs/content/docs/ccr.mdx](docs/content/docs/ccr.mdx)
- [docs/content/docs/context-management.mdx](docs/content/docs/context-management.mdx)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/installation.mdx](docs/content/docs/installation.mdx)
- [docs/content/docs/memory.mdx](docs/content/docs/memory.mdx)
- [headroom/cli/proxy.py](headroom/cli/proxy.py)
- [headroom/config.py](headroom/config.py)
- [headroom/proxy/handlers/anthropic.py](headroom/proxy/handlers/anthropic.py)
- [headroom/proxy/handlers/gemini.py](headroom/proxy/handlers/gemini.py)
- [headroom/proxy/handlers/openai.py](headroom/proxy/handlers/openai.py)
- [headroom/proxy/handlers/streaming.py](headroom/proxy/handlers/streaming.py)
- [headroom/proxy/helpers.py](headroom/proxy/helpers.py)
- [headroom/proxy/models.py](headroom/proxy/models.py)
- [headroom/proxy/outcome.py](headroom/proxy/outcome.py)
- [headroom/proxy/server.py](headroom/proxy/server.py)
- [headroom/transforms/content_router.py](headroom/transforms/content_router.py)
- [headroom/transforms/pipeline.py](headroom/transforms/pipeline.py)
- [headroom/transforms/read_lifecycle.py](headroom/transforms/read_lifecycle.py)
- [headroom/transforms/smart_crusher.py](headroom/transforms/smart_crusher.py)
- [llms.txt](llms.txt)
- [plugins/headroom-agent-hooks/.claude-plugin/plugin.json](plugins/headroom-agent-hooks/.claude-plugin/plugin.json)
- [plugins/headroom-agent-hooks/.github/plugin/plugin.json](plugins/headroom-agent-hooks/.github/plugin/plugin.json)
- [tests/test_cli_proxy_env.py](tests/test_cli_proxy_env.py)
- [tests/test_proxy/test_header_safe_transforms.py](tests/test_proxy/test_header_safe_transforms.py)
- [tests/test_request_outcome.py](tests/test_request_outcome.py)
- [tests/test_streaming_usage_parser.py](tests/test_streaming_usage_parser.py)
- [tests/test_transforms/test_pipeline_waste_signal_limit.py](tests/test_transforms/test_pipeline_waste_signal_limit.py)
- [tests/test_transforms/test_read_lifecycle.py](tests/test_transforms/test_read_lifecycle.py)
- [tests/test_transforms/test_smart_crusher_attribution.py](tests/test_transforms/test_smart_crusher_attribution.py)
- [tests/test_transforms_content_router.py](tests/test_transforms_content_router.py)

</details>



This glossary defines the core technical terms, domain-specific jargon, and architectural concepts used within the Headroom codebase. It serves as a reference for onboarding engineers to understand how natural language optimization concepts map to specific code entities, including where key elements are implemented and how data flows through the system.

---

## Core System Concepts

### CCR (Compress-Cache-Retrieve)
A reversible compression mechanism ensuring no original data is lost during compression. When Headroom compresses content (like tool outputs or conversation history), it caches the original data in a persistent `CompressionStore`. In the compressed messages, it injects a "retrieval marker" which allows the LLM to invoke the `headroom_retrieve` retrieval tool to fetch the full original data if needed, enabling transparent lossless decompression on demand.

- **Purpose:** Preserve fidelity and enable reversible compression. [README.md:82-82]()
- **Key Components:**
  - `CCRToolInjector`: Inserts retrieval markers into compressed prompts. [headroom/proxy/server.py:73-73]()
  - `CCRResponseHandler`: Expands retrieval markers on LLM output. [headroom/proxy/server.py:72-72]()
  - `ContextTracker`: Tracks multi-turn context and compression metadata. [headroom/proxy/server.py:74-74]()
- **Storage:** Managed by `CompressionStore` (see `get_compression_store`). [headroom/proxy/server.py:68-68]()
- **File References:** Implemented mainly in `headroom/ccr.py`; integration points visible in proxy server at [headroom/proxy/server.py:69-78]().

---

### Transform Pipeline
A modular pipeline orchestrating multiple transformation steps to optimize LLM context usage. It applies a staged optimization approach to processing request messages:

1. **Compression:** Uses specialized compressors to shrink various content types.
2. **Cache Alignment:** Adjusts message prefixes to maximize prefix cache hits at the LLM provider.
3. **Context Management:** Applies intelligent dropping or memory injection to respect context length limits.

- **Key Class:** `TransformPipeline` coordinates running transforms sequentially. [headroom/transforms/content_router.py:185-185]()
- **Extension Framework:** `PipelineExtensionManager` manages plugins/extensions that can hook into pipeline stages. [headroom/proxy/server.py:96-96]()
- **File References:** Orchestration integration at [headroom/proxy/server.py:185-185]().

---

### TOIN (Tool Intelligence Network)
A privacy-aware distributed learning system that improves compression decisions based on real-world usage patterns. TOIN stores *ToolSignatures* (cryptographically hashed structural fingerprints of tool outputs) and learns semantic patterns of JSON fields or non-JSON content to recommend better compression strategies.

- **Data Models:** 
  - `ToolSignature`: Structural hash describing fields and shape.
  - `FieldSemantics`: Learned types and importance of JSON fields during compression.
  - `CompressionHint`: Recommendations for compression tweaks.
- **Privacy:** All data is SHA256 hashed to avoid exposing sensitive information. [headroom/transforms/content_router.py:38-38]()
- **Integration:** Compression routines call TOIN APIs to record feedback and receive hints. [headroom/proxy/server.py:177-177]()
- **File References:** Implementation primarily in `headroom/telemetry/toin.py` [headroom/proxy/server.py:177-177]().

---

## Natural Language Space to Code Entity Space

The following diagrams map core natural language concepts to the exact code classes, modules, and functions that implement them, aiding deeper understanding of the system architecture and data flow.

### Diagram 1: Optimization Request Flow

This diagram tracks how an input message from a user or agent enters the proxy and flows through Headroom’s internal pipeline until it yields a compressed prompt ready for the LLM provider:

```mermaid
graph TD
    User["User/Agent Request"] --> Proxy["headroom.proxy.server.HeadroomProxy"]
    Proxy --> Pipeline["headroom.transforms.TransformPipeline"]

    subgraph "Transform Pipeline"
        Pipeline --> Router["headroom.transforms.ContentRouter"]
        Router --> Detector["headroom.transforms.content_detector.detect_content_type"]

        Router -- "JSON Array" --> SC["headroom.transforms.SmartCrusher"]
        Router -- "Source Code" --> CA["headroom.transforms.CodeAwareCompressor"]
        Router -- "Text / Logs" --> KC["headroom.transforms.KompressCompressor"]
    end

    SC --> RustCore["headroom._core.SmartCrusher (Rust)"]
    CA --> TS["tree-sitter (CodeAwareCompressor)"]
    KC --> KompressModel["ML-based Text Compressor (Kompress-base)"]

    Router --> Result["headroom.config.TransformResult"]
    Result --> Proxy
```

- **Flow Details:**
  - `HeadroomProxy` in the proxy server wraps incoming requests. [headroom/proxy/server.py:1-22]()
  - `TransformPipeline` sequences multiple transforms. [headroom/proxy/server.py:185-185]()
  - `ContentRouter` detects content type and dispatches to the appropriate compressor. [headroom/transforms/content_router.py:1-20]()
  - `SmartCrusher` compresses JSON arrays using statistical and structural analysis. [headroom/transforms/content_router.py:9-9]()
  - `CodeAwareCompressor` compresses source code preserving AST structures via `tree-sitter`. [headroom/transforms/content_router.py:180-181]()
  - `Kompress-v2-base` ML model compresses plain text and logs. [headroom/transforms/content_router.py:12-13]()

**Sources:** [headroom/proxy/server.py:1-200](), [headroom/transforms/content_router.py:1-48](), [README.md:58-85]().

---

### Diagram 2: Proxy Handler & Protocol Architecture

This diagram shows protocol-specific handlers within the proxy server, how they integrate with core proxy logic, and how compression mechanisms fit into the system:

```mermaid
graph LR
    subgraph "Protocol Handlers"
        OH["headroom.proxy.handlers.openai.OpenAIHandlerMixin"]
        AH["headroom.proxy.handlers.anthropic.AnthropicHandlerMixin"]
        GH["headroom.proxy.handlers.gemini.GeminiHandlerMixin"]
    end

    subgraph "Core Proxy Server"
        OH & AH & GH --> Server["headroom.proxy.server.FastAPI App"]
        Server --> Streaming["headroom.proxy.handlers.streaming.StreamingMixin"]
    end

    subgraph "Optimization Layer"
        Streaming --> Pipeline["headroom.transforms.TransformPipeline"]
        Pipeline --> CCR["headroom.ccr.CCRToolInjector"]
        CCR --> Cache["headroom.cache.compression_store.CompressionStore"]
    end

    subgraph "Observability & Rate Limiting"
        Server --> CostTracker["headroom.proxy.cost.CostTracker"]
        Server --> RateLimiter["headroom.proxy.rate_limiter.TokenBucketRateLimiter"]
        Server --> Metrics["headroom.proxy.prometheus_metrics.PrometheusMetrics"]
    end
```

- **Key Points:**
  - Handlers support OpenAI, Anthropic, Gemini API protocols. [headroom/proxy/server.py:97-108]()
  - `StreamingMixin` manages server-sent events and streaming LLM responses. [headroom/proxy/handlers/streaming.py:63-65]()
  - Compressed content flows through the transform pipeline and CCR for reversible compression. [headroom/proxy/server.py:69-78]()
  - `TokenBucketRateLimiter` and `CostTracker` enforce usage budgets. [headroom/proxy/server.py:161-162]()
  - `PrometheusMetrics` expose operational observability. [headroom/proxy/server.py:160-160]()

**Sources:** [headroom/proxy/server.py:65-180](), [headroom/proxy/handlers/openai.py:1-10](), [headroom/proxy/handlers/anthropic.py:1-10]().

---

## Technical Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--------- | :----------- |
| **SmartCrusher** | A Rust-backed compressor for JSON arrays that identifies trivial fields and removes redundancy/errors while preserving schema integrity. | [headroom/transforms/content_router.py:9-9]() |
| **ContentRouter** | Detects content type (code, JSON, plain text, logs, search results) and routes pieces to specialized compressors accordingly. | [headroom/transforms/content_router.py:1-20]() |
| **CacheAligner** | A transform that modifies message prefixes and inserts alignment tokens to maximize LLM provider prefix-cache hits. | [headroom/proxy/server.py:179-179]() |
| **RTK / Lean-CTX** | Context tools used to rewrite shell output or tool outputs to preserve important context for compression. | [headroom/cli/proxy.py:66-68]() |
| **Live Zone** | The mutable subset of conversation history (usually the latest user turn) where compression and memory injection are safely applied. | [headroom/proxy/helpers.py:214-222]() |
| **Semantic Cache** | A cache that stores and retrieves responses based on semantic similarity rather than exact text matching. | [headroom/proxy/server.py:164-164]() |
| **CCR Marker** | A visual/textual indicator (e.g., `⎹retrieval_hash⎸`) injected into compressed content to notify the LLM of hidden data. | [headroom/proxy/models.py:138-138]() |

---

## Domain Abbreviations

| Abbreviation | Expansion | Context/Usage |
|--------------|------------|--------------|
| **AST** | Abstract Syntax Tree | Used by `CodeAwareCompressor` to preserve source code structure. [headroom/transforms/content_router.py:8-8]() |
| **BM25** | Best Matching 25 | Ranking algorithm used for relevance scoring in retrieval and text crushing. [CHANGELOG.md:31-31]() |
| **CCR** | Compress-Cache-Retrieve | Reversible compression system. [headroom/proxy/server.py:69-75]() |
| **HNSW** | Hierarchical Navigable Small World | Algorithm for vector-based similarity search in memory. [README.md:109-109]() |
| **SSE** | Server Sent Events | Protocol for streaming LLM responses. [headroom/proxy/handlers/streaming.py:3-4]() |
| **TTL** | Time To Live | Expiry duration for cached entries. [headroom/proxy/models.py:80-80]() |
| **MPS** | Metal Performance Shaders | Apple-GPU offload for embedding models. [CHANGELOG.md:35-35]() |

---

# Summary

This glossary bridges the conceptual and implementation spaces of Headroom, helping new engineers orient themselves rapidly. By combining precise definitions with the exact file and class references, and carefully designed diagrams showing data flows, it should be straightforward to locate code responsible for key system functions and understand their relation to domain terms.

**Sources:**
- [headroom/proxy/server.py:1-200]()
- [headroom/transforms/content_router.py:1-185]()
- [headroom/proxy/handlers/anthropic.py:1-100]()
- [headroom/proxy/handlers/openai.py:1-100]()
- [headroom/proxy/models.py:1-180]()
- [README.md:1-110]()
- [CHANGELOG.md:1-50]()
- [headroom/cli/proxy.py:1-120]()
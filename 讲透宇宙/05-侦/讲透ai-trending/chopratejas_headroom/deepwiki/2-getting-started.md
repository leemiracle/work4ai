<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · page 2 Getting Started · fetched 2026-11-19 -->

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


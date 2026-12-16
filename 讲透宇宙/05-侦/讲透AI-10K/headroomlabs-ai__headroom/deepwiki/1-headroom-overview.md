<!-- source: DeepWiki mcp.deepwiki.com · repo headroomlabs-ai/headroom · page 1 Headroom Overview · fetched 2026-11-19 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo JuliusBrussee/caveman · page 8 SDKs, Middleware & Integrations · fetched 2026-11-19 -->

# SDKs, Middleware & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/technical/sdks-and-packages.md](docs/technical/sdks-and-packages.md)
- [packages/middleware/python/caveman_middleware/_versions.py](packages/middleware/python/caveman_middleware/_versions.py)
- [packages/middleware/python/tests/test_versions.py](packages/middleware/python/tests/test_versions.py)
- [packages/middleware/typescript/package.json](packages/middleware/typescript/package.json)
- [packages/middleware/typescript/src/compatibility.ts](packages/middleware/typescript/src/compatibility.ts)
- [packages/middleware/typescript/src/guard.ts](packages/middleware/typescript/src/guard.ts)
- [packages/middleware/typescript/src/langchain-model.ts](packages/middleware/typescript/src/langchain-model.ts)
- [packages/middleware/typescript/src/langchain.ts](packages/middleware/typescript/src/langchain.ts)
- [packages/middleware/typescript/tests/adapters.test.mjs](packages/middleware/typescript/tests/adapters.test.mjs)
- [packages/middleware/typescript/tests/behavior.test.mjs](packages/middleware/typescript/tests/behavior.test.mjs)
- [packages/middleware/typescript/tests/consumer.mjs](packages/middleware/typescript/tests/consumer.mjs)
- [packages/middleware/typescript/tests/versions.test.mjs](packages/middleware/typescript/tests/versions.test.mjs)
- [packages/sdk/python/AGENTS.md](packages/sdk/python/AGENTS.md)
- [packages/sdk/python/CLAUDE.md](packages/sdk/python/CLAUDE.md)
- [packages/sdk/python/README.md](packages/sdk/python/README.md)
- [packages/sdk/python/caveman_cloud/middleware/__init__.py](packages/sdk/python/caveman_cloud/middleware/__init__.py)
- [packages/sdk/python/pyproject.toml](packages/sdk/python/pyproject.toml)
- [packages/sdk/python/tests/test_middleware.py](packages/sdk/python/tests/test_middleware.py)
- [packages/sdk/typescript/AGENTS.md](packages/sdk/typescript/AGENTS.md)
- [packages/sdk/typescript/CLAUDE.md](packages/sdk/typescript/CLAUDE.md)
- [packages/sdk/typescript/README.md](packages/sdk/typescript/README.md)
- [packages/sdk/typescript/src/index.ts](packages/sdk/typescript/src/index.ts)
- [packages/sdk/typescript/src/middleware/index.ts](packages/sdk/typescript/src/middleware/index.ts)

</details>



This parent wiki page provides a high-level overview of developer-facing libraries within the Caveman codebase, encompassing the TypeScript and Python SDKs, framework middleware adapters, shared contracts, and provider catalog components. These packages allow developers to integrate structural compression, token metering, and recovery mechanisms directly into their custom applications and agent runtimes.

For granular technical documentation, implementation specifics, and API references, refer to the respective child pages:
- Caveman SDKs (TypeScript & Python) [docs/README.md:51-52]()
- Framework Middleware Adapters [docs/README.md:34-36]()
- Shared Contracts & Provider Catalog [docs/README.md:51-52]()

---

## 8.1 Caveman SDKs (TypeScript & Python)

The `@caveman-ai/sdk` TypeScript package [packages/sdk/typescript/README.md:1-3]() and the `caveman-sdk` Python package [packages/sdk/python/pyproject.toml:8-10]() provide client wrappers for connecting to the Caveman compression runtime and managing downstream LLM provider requests. These libraries implement the client core, middleware runtime protocols, network transports, and parity test fixtures that ensure cross-language consistency.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["TypeScript / Python Client Application"] --> B["Cave Client Core"]
    end
    
    subgraph "Code Entity Space"
        B --> C["Cave (packages/sdk/typescript/src/index.ts)"]
        C --> D["MiddlewareRuntime (packages/sdk/python/caveman_cloud/middleware/__init__.py)"]
        D --> E["Cross-Language Parity Fixtures (packages/sdk/python/tests/test_middleware.py)"]
    end

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```

For complete implementation details, protocol specifications, and cross-language packaging guides, see [Caveman SDKs (TypeScript & Python)](#8.1).

Sources: `packages/sdk/typescript/README.md:1-15`, `packages/sdk/python/pyproject.toml:5-15`, `packages/sdk/python/tests/test_middleware.py:1-20`

---

## 8.2 Framework Middleware Adapters

The `@caveman-ai/middleware` TypeScript package [packages/middleware/typescript/package.json:2-5]() and the `caveman-middleware` Python package provide native adapters for popular AI frameworks and SDKs. These adapters intercept model execution flows, project compressed tool outputs, inject recovery handlers like `caveman_retrieve`, and execute robust version gating with fail-open hardening.

| Framework / Adapter | Package Target | Compatibility & Tier |
| :--- | :--- | :--- |
| **Vercel AI SDK** | `ai` / `@ai-sdk/provider` [packages/middleware/typescript/package.json:161-162]() | Certified (`ai-sdk`) [packages/middleware/typescript/src/compatibility.ts:48-48]() |
| **OpenAI** | `openai` [packages/middleware/typescript/package.json:163-163]() | Certified (`openai-sdk`) [packages/middleware/typescript/src/compatibility.ts:49-49]() |
| **Anthropic** | `@anthropic-ai/sdk` [packages/middleware/typescript/package.json:164-164]() | Certified (`anthropic-sdk`) [packages/middleware/typescript/src/compatibility.ts:50-50]() |
| **LangChain** | `langchain` / `@langchain/core` [packages/middleware/typescript/package.json:166-167]() | Certified (`langchain`) [packages/middleware/typescript/src/compatibility.ts:51-52]() |
| **Model Context Protocol** | `@modelcontextprotocol/sdk` [packages/middleware/typescript/package.json:171-171]() | Experimental (`mcp`) [packages/middleware/typescript/src/compatibility.ts:57-57]() |

```mermaid
graph TD
    subgraph "Natural Language Space"
        F["Framework Agent Execution"] --> G["Middleware Adapter Layer"]
    end
    
    subgraph "Code Entity Space"
        G --> H["withCavemanAgent (packages/middleware/typescript/src/langchain.ts)"]
        H --> I["frameworkGate (packages/middleware/typescript/src/compatibility.ts)"]
        I --> J["runtimeFixture (packages/middleware/typescript/tests/behavior.test.mjs)"]
    end

    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
```

For a comprehensive version compatibility matrix, adapter configuration hooks, and fail-open execution rules, see [Framework Middleware Adapters](#8.2).

Sources: `packages/middleware/typescript/package.json:157-172`, `packages/middleware/typescript/src/compatibility.ts:47-58`, `packages/middleware/typescript/src/langchain.ts:71-84`, `packages/middleware/typescript/tests/behavior.test.mjs:17-27`

---

## 8.3 Shared Contracts & Provider Catalog

The shared contract and provider catalog layers establish the structural wire schemas and pricing data utilized across the monorepo. Located under shared packages, these assets provide machine-readable validation schemas (such as `route-ask-v1`), schema validation scripts like `validate-schemas.mjs`, model pricing and context window configurations, alongside platform security helpers for SSRF protection, redaction, and AWS credentials resolution.

For details regarding schema validation pipelines, YAML provider catalogs, and runtime helper utilities, see [Shared Contracts & Provider Catalog](#8.3).

Sources: `docs/README.md:51-52`, `packages/middleware/typescript/tests/versions.test.mjs:1-16`

---


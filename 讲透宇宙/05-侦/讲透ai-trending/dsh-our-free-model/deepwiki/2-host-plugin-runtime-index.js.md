<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · page 2 Host Plugin Runtime (index.js) · fetched 2026-12-01 -->

# Host Plugin Runtime (index.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client.js](client.js)
- [index.js](index.js)
- [scripts/egress-test.mjs](scripts/egress-test.mjs)
- [scripts/pack-standalone.mjs](scripts/pack-standalone.mjs)
- [scripts/test-all.mjs](scripts/test-all.mjs)
- [src/egress.js](src/egress.js)
- [src/store.js](src/store.js)

</details>



This page provides a high-level overview of the host-side entry point for the plugin, implemented in `index.js` [index.js:1-24](). The host runtime initializes the plugin environment, registers adapters and HTTP routes under `/api/our-free-model`, manages durability through `JsonStore` [src/store.js:36-36](), and coordinates background synchronization and Server-Sent Events (SSE) dispatch via `createPushHub` [index.js:51-51]().

## Initialization and Cordis Context

The plugin entry point exports an `apply(ctx, config)` function that mounts the plugin onto the DSH host kernel [index.js:122-122](). To ensure compatibility across different kernel compositions, the plugin declares a minimal dependency requirement in `inject` [index.js:116-116](). Optional services like the web server or timer mixins are accessed opportunistically to prevent headless environments from failing initialization [index.js:98-115]().

The runtime also determines its distribution mode via `installationIsManaged()` [index.js:49-49](), separating `self`-managed plugin updates from `managed` enterprise packs where file ownership is external [index.js:124-135]().

Sources:
- [index.js:1-24]()
- [index.js:49-49]()
- [index.js:98-115]()
- [index.js:116-116]()
- [index.js:122-122]()
- [index.js:124-135]()
- [src/store.js:36-36]()

## Architectural Component Mapping

The following diagram associates natural language system roles with their concrete code entities within the host runtime.

```mermaid
graph TD
    subgraph "Natural Language Space"
        HostEntry["Host Entry Point"]
        ModelRegistry["Model Adapter"]
        DataStore["Persistent Storage"]
        EgressOutlet["Egress Proxy Relay"]
        ForwardListener["OpenAI Compatible Forwarder"]
    end

    subgraph "Code Entity Space"
        CodeIndex["index.js: apply(ctx)"]
        CodeAdapter["src/adapter.js: FreeModelAdapter"]
        CodeStore["src/store.js: JsonStore"]
        CodeEgress["src/egress.js: egressFetch"]
        CodeForward["src/forward.js: startForwardServer"]
    end

    HostEntry --> CodeIndex
    ModelRegistry --> CodeAdapter
    DataStore --> CodeStore
    EgressOutlet --> CodeEgress
    ForwardListener --> CodeForward

    style HostEntry fill:#fff,stroke:#333,stroke-width:2px
    style ModelRegistry fill:#fff,stroke:#333,stroke-width:2px
    style DataStore fill:#fff,stroke:#333,stroke-width:2px
    style EgressOutlet fill:#fff,stroke:#333,stroke-width:2px
    style ForwardListener fill:#fff,stroke:#333,stroke-width:2px
    style CodeIndex fill:#fff,stroke:#333,stroke-width:2px
    style CodeAdapter fill:#fff,stroke:#333,stroke-width:2px
    style CodeStore fill:#fff,stroke:#333,stroke-width:2px
    style CodeEgress fill:#fff,stroke:#333,stroke-width:2px
    style CodeForward fill:#fff,stroke:#333,stroke-width:2px
```

Sources:
- [index.js:1-24]()
- [src/store.js:36-36]()
- [src/egress.js:8-10]()
- [src/forward.js:37-37]()

## Sub-Topics and Child Links

The host plugin runtime delegates specialized domains to dedicated modules and child documentation pages:

- **LLM Adapter & Model Catalog**: See [LLM Adapter & Model Catalog](#2.1) for details on `FreeModelAdapter`, duck-typed `LlmAdapter` methods (`listModels`, `resolveModel`, `prepareCall`, `stream`), catalog discovery in `src/catalog.js`, and attribution handles in `adapter/kernel.js` [index.js:33-35]().
- **HTTP Transport & Stream Processing**: See [HTTP Transport & Stream Processing](#2.2) for transport helpers in `src/http.js`, SSE parsing via `src/stream.js`, wire formats in `src/upstream.js`, message projections in `src/messages.js`, and stream recovery mechanisms [index.js:39-41]().
- **Egress, Probing & Availability**: See [Egress, Probing & Availability](#2.3) for proxy routing in `src/egress.js`, availability checks in `src/probe.js`, and free-pool management [index.js:36-40]().
- **Local OpenAI/Anthropic-Compatible Forward Port**: See [Local OpenAI/Anthropic-Compatible Forward Port](#2.4) for local server routing, request diagnostics, and LAN relay handling implemented in `src/forward.js` [index.js:37-37]().
- **Persistence, Stats & Push Channel**: See [Persistence, Stats & Push Channel](#2.5) for durable state managed by `JsonStore` in `src/store.js`, usage dashboards, heatmap analytics, and SSE event streaming via `createPushHub` [index.js:34-51]().
- **Token Savers, RTK & Prompt Shaping**: See [Token Savers, RTK & Prompt Shaping](#2.6) for payload optimization pipelines, RTK tool-output compaction, and prompt family transformations located in `src/token-saver/` [index.js:57-58]().
- **Extensions, Picks & Routing Chains**: See [Extensions, Picks & Routing Chains](#2.7) for extension management in `src/extensions.js`, fallback chain execution in `src/combos.js`, and error classification in `src/route/classify.js` [index.js:48-65]().

Sources:
- [index.js:33-65]()
- [src/store.js:36-36]()

## Runtime Flow and Control Boundaries

The following sequence outlines how incoming requests interact with the core runtime components:

```mermaid
graph TD
    subgraph "Control Flow"
        ClientReq["Incoming API Request"] --> RouterCheck["HTTP Router /api/our-free-model"]
        RouterCheck --> StoreAccess["JsonStore State Read/Write"]
        RouterCheck --> EgressProxy["egressFetch Proxy Outlet"]
        EgressProxy --> UpstreamService["Upstream AI Provider"]
    end

    style ClientReq fill:#fff,stroke:#333,stroke-width:2px
    style RouterCheck fill:#fff,stroke:#333,stroke-width:2px
    style StoreAccess fill:#fff,stroke:#333,stroke-width:2px
    style EgressProxy fill:#fff,stroke:#333,stroke-width:2px
    style UpstreamService fill:#fff,stroke:#333,stroke-width:2px
```

Sources:
- [index.js:1-24]()
- [src/store.js:36-36]()
- [src/egress.js:8-10]()

---


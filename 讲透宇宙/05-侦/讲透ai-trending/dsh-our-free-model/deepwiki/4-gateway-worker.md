<!-- source: DeepWiki mcp.deepwiki.com · repo Ebony-Vinyl/dsh-our-free-model · page 4 Gateway Worker · fetched 2026-12-01 -->

# Gateway Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/gateway-disconnect-test.mjs](scripts/gateway-disconnect-test.mjs)
- [scripts/vault-test.mjs](scripts/vault-test.mjs)
- [worker/README.md](worker/README.md)
- [worker/dashboard.html](worker/dashboard.html)
- [worker/entry.js](worker/entry.js)
- [worker/gateway-node.mjs](worker/gateway-node.mjs)
- [worker/worker.js](worker/worker.js)
- [worker/wrangler.toml](worker/wrangler.toml)

</details>



The Gateway Worker component acts as a secure front-end for upstream AI services, specifically designed for the co-paid lane (EAC). It can be deployed as a Cloudflare Worker or run as a Node.js application, providing a consistent validation and forwarding layer. This component is the sole holder of the actual upstream API key, ensuring that the client-side plugin never directly exposes this sensitive credential. Instead, the plugin sends signed requests to the Gateway Worker, which then verifies the signature, applies various access controls, and forwards the request to the upstream relay with the real API key.

This page provides a high-level overview of the Gateway Worker's architecture and its deployment options. For detailed information on specific functionalities, please refer to the child pages.

## Worker Request Handling & Node Shim

The core logic for handling requests and verifying signatures resides in `worker/worker.js` [worker/worker.js:1-188](). This script implements the signature verification process, checking `x-ofm-timestamp` and `x-ofm-signature` headers against configured `SIGNING_SECRETS` [worker/worker.js:124-135](). It also enforces model allowlists via the `MODELS` environment variable [worker/worker.js:137-142]() and body size limits (`MAX_BODY_BYTES`) [worker/worker.js:118-119]().

The `worker/gateway-node.mjs` [worker/gateway-node.mjs:1-601]() file serves as a Node.js shim that adapts Node's HTTP server to the Web `fetch(request, env, ctx)` contract, allowing the same core `worker.js` logic to run in a self-hosted Node.js environment. This shim adds self-hosted-only features such as per-IP concurrency limits, rate limiting, and analytics [worker/gateway-node.mjs:9-16]().

For a detailed breakdown of the request handling flow, signature verification, environment configuration, and the specific features provided by the Node.js shim, see [Worker Request Handling & Node Shim](#4.1).

Sources:
- [worker/worker.js:1-188]()
- [worker/gateway-node.mjs:1-601]()

## Gateway Auth Gate & Dashboard

The Node.js shim (`worker/gateway-node.mjs`) includes an admin dashboard accessible via a token-gated `/stats` endpoint [worker/gateway-node.mjs:28-29](). This dashboard (`worker/dashboard.html`) [worker/README.md:29]() provides analytics such as request heatmaps, token consumption by IP and model, and concurrency peaks. These statistics are persisted to a `stats.json` file [worker/gateway-node.mjs:53]() and pruned periodically [worker/gateway-node.mjs:122-133]().

Deployment of the Cloudflare Worker can be done directly through the Cloudflare dashboard or using the `wrangler` CLI tool, as configured by `worker/wrangler.toml` [worker/wrangler.toml:1-29](). The GitHub OAuth authorization flow and user token gating are handled via `worker/auth-github.mjs`.

For an in-depth look at the dashboard features, the GitHub authorization gate, how to deploy the Cloudflare Worker, and the deployment verification process, see [Gateway Auth Gate & Dashboard](#4.2).

Sources:
- [worker/gateway-node.mjs:28-29]()
- [worker/gateway-node.mjs:53]()
- [worker/gateway-node.mjs:122-133]()
- [worker/README.md:29]()
- [worker/wrangler.toml:1-29]()

### Gateway Worker Architecture

The following diagram illustrates the high-level architecture of the Gateway Worker, showing its role between the client plugin and the upstream AI relay.

```mermaid
graph TD
    subgraph "Client Plugin (dsh-our-free-model)"
        A["Signed Request"] --> B["EAC Lane Protocol"]
    end

    subgraph "Gateway Worker (Cloudflare Worker / Node.js Shim)"
        B --> C["Request Handler (worker.js)"]
        C --> D["Signature Verification"]
        D --> E["Access Control (Models, Body Size)"]
        E --> F["Rate Limiting / Concurrency (gateway-node.mjs)"]
        F --> G["Upstream API Key Injection"]
        G --> H["Forward Request"]
    end

    subgraph "Upstream AI Relay"
        H --> I["AI Service"]
    end

    I --> J["AI Response"]
    J --> H
    H --> F
    F --> E
    E --> D
    D --> C
    C --> B
    B --> K["Streamed Response"]

    subgraph "Node.js Shim Specific Features"
        F --> L["Analytics & Stats (gateway-node.mjs)"]
        L --> M["Admin Dashboard (dashboard.html)"]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [worker/worker.js:1-188]()
- [worker/gateway-node.mjs:1-601]()
- [worker/README.md:3-7]()

### Gateway Worker Request Flow

This diagram details the internal request processing within the Gateway Worker, highlighting the interaction between `worker.js` and `gateway-node.mjs` components.

```mermaid
graph TD
    A["Client Request"] --> B["Cloudflare Worker / Node.js HTTP Server"]

    subgraph "Core Worker Logic (worker.js)"
        B --> C["fetch(request, env, ctx)"]
        C --> D["URL Parsing & Mount Prefix Handling"]
        D --> E["Route Matching (e.g., GET /v1/models, POST /v1/chat/completions)"]
        E -- "If no match" --> F["404 Not Found"]
        E -- "If match" --> G["Body Size Check (MAX_BODY_BYTES)"]
        G -- "If too large" --> H["413 Request Body Too Large"]
        G -- "If OK" --> I["Signature Verification (x-ofm-timestamp, x-ofm-signature)"]
        I -- "If invalid/expired" --> J["401 Request Signature Rejected"]
        I -- "If valid" --> K["Model Allowlist Check (MODELS)"]
        K -- "If not allowed" --> L["403 Model Not Available"]
    end

    subgraph "Node.js Shim Specific Logic (gateway-node.mjs)"
        K -- "If allowed" --> M["Rate Limiting (RATE_LIMITER)"]
        M -- "If rate limited" --> N["429 Too Many Requests"]
        M -- "If OK" --> O["Concurrency Limit (CONCURRENCY_PER_IP)"]
        O -- "If concurrent limit exceeded" --> P["429 Too Many Requests"]
        O -- "If OK" --> Q["Record Analytics (analytics.record)"]
    end

    Q --> R["Inject UPSTREAM_API_KEY"]
    R --> S["Forward Request to UPSTREAM_URL"]
    S --> T["Upstream Response"]
    T --> U["Process Upstream Response"]
    U --> V["Return Response to Client"]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#ace,stroke:#333,stroke-width:2px
    style R fill:#ace,stroke:#333,stroke-width:2px
    style S fill:#ace,stroke:#333,stroke-width:2px
    style T fill:#ace,stroke:#333,stroke-width:2px
    style U fill:#ace,stroke:#333,stroke-width:2px
    style V fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [worker/worker.js:98-146]()
- [worker/gateway-node.mjs:137-144]()
- [worker/gateway-node.mjs:17-40]()

---


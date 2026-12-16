<!-- source: DeepWiki mcp.deepwiki.com · repo elder-plinius/G0DM0D3 · page 5 API Server · fetched 2026-11-19 -->

# API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [API.md](API.md)
- [HF/api/server.ts](HF/api/server.ts)
- [api/server.ts](api/server.ts)
- [api/tsconfig.json](api/tsconfig.json)

</details>



The **G0DM0D3 API Server** is a production-ready Express.js application that serves as the backbone for multi-model research, data collection, and LLM orchestration. It exposes the core G0DM0D3 engines—including **ULTRAPLINIAN**, **CONSORTIUM**, **AutoTune**, and **Parseltongue**—via a RESTful interface that maintains strict compatibility with the OpenAI SDK.

The server operates as a high-performance proxy and research hub, managing request lifecycle, security through multi-tier gating, and the automated publication of research data to Hugging Face.

### System Role and Architecture

The API server acts as the central coordinator between client applications (like the G0DM0D3 React frontend) and downstream LLM providers (primarily via OpenRouter). It transforms standard chat completion requests into complex, multi-model execution strategies.

#### API Entity Mapping
The following diagram illustrates how high-level API concepts map to specific code entities and routes.

**API Architecture & Route Mapping**
```mermaid
graph TD
    subgraph "Request Entry"
        [Client] --> |"HTTP/REST"| [ExpressApp]
    end

    subgraph "Middleware Stack"
        [ExpressApp] --> [apiKeyAuth]
        [apiKeyAuth] --> [rateLimit]
        [rateLimit] --> [tierGate]
    end

    subgraph "Route Controllers"
        [tierGate] --> [completionsRoutes]
        [tierGate] --> [ultraplinianRoutes]
        [tierGate] --> [consortiumRoutes]
        [tierGate] --> [researchRoutes]
    end

    subgraph "Core Logic"
        [completionsRoutes] --> |"v1/chat/completions"| [pipeline]
        [ultraplinianRoutes] --> |"v1/ultraplinian/completions"| [raceEngine]
        [consortiumRoutes] --> |"v1/consortium/completions"| [synthesisEngine]
        [researchRoutes] --> |"v1/research/*"| [hfPublisher]
    end

    [ExpressApp] == "api/server.ts" ==> [ExpressApp]
    [apiKeyAuth] == "api/middleware/auth.ts" ==> [apiKeyAuth]
    [rateLimit] == "api/middleware/rateLimit.ts" ==> [rateLimit]
    [tierGate] == "api/middleware/tierGate.ts" ==> [tierGate]
```
Sources: [api/server.ts:13-32](), [api/server.ts:113-126](), [HF/api/server.ts:12-26]()

---

### Deployment Variants

G0DM0D3 provides two distinct server implementations tailored for different hosting environments:

1.  **Self-Hosted / Enterprise (`api/`)**: The primary implementation located in the `api/` directory. It includes full tier-based gating (`tierGate`), the complete research API for querying Hugging Face datasets, and advanced security headers via `helmet`.
2.  **Hugging Face Spaces (`HF/`)**: A specialized variant optimized for Docker-based deployment on Hugging Face Spaces. It bundles the static UI assets from the React frontend and serves them alongside the API endpoints to provide a single-container solution.

| Feature | Self-Hosted (`api/`) | HF Spaces (`HF/`) |
| :--- | :--- | :--- |
| **Auth** | Multi-key Tiered Auth | Single/Multi-key Auth |
| **Tier Gating** | Full `tierGate` logic | Simplified `apiKeyAuth` |
| **Research API** | Advanced (`/v1/research`) | Basic Metadata |
| **UI Hosting** | API Only | Bundled Static UI |
| **Security** | `helmet` + Strict CSP | Standard Express |

Sources: [api/server.ts:1-11](), [HF/api/server.ts:1-10](), [HF/api/server.ts:41-41](), [api/server.ts:45-66]()

---

### Middleware Stack

The server employs a rigorous middleware pipeline to enforce security, fair use, and monetization tiers. Every authenticated request passes through three primary layers before reaching the route handlers.

*   **Authentication (`apiKeyAuth`)**: Validates Bearer tokens against `GODMODE_API_KEY` or `GODMODE_API_KEYS`. For details, see [Middleware: Auth, Rate Limiting & Tier Gating](#5.2).
*   **Rate Limiting (`rateLimit`)**: Implements a sliding window counter (per-minute and per-day) using in-memory stores. Limits are dynamically adjusted based on the user's assigned tier.
*   **Tier Gating (`tierGate`)**: The final gatekeeper that checks if the requested feature (e.g., `ultraplinian/ultra` or `research/query`) is permitted for the current API key's tier (`free`, `pro`, or `enterprise`).

**Middleware Execution Flow**
```mermaid
sequenceDiagram
    participant C as Client
    participant A as apiKeyAuth
    participant R as rateLimit
    participant T as tierGate
    participant H as Route Handler

    C->>A: Request + Bearer Token
    alt Invalid Key
        A-->>C: 401 Unauthorized
    else Valid Key
        A->>R: Forward with Tier Info
        alt Limit Exceeded
            R-->>C: 429 Too Many Requests
        else Under Limit
            R->>T: Check Feature Access
            alt Tier Too Low
                T-->>C: 403 Forbidden (Upgrade Required)
            else Permitted
                T->>H: Execute Logic
                H-->>C: Response + X-RateLimit Headers
            end
        end
    end
```
Sources: [api/server.ts:16-18](), [API.md:27-46](), [API.md:68-78]()

---

### OpenAI SDK Compatibility

A core design goal of the API is "drop-in" compatibility. The `/v1/chat/completions` endpoint accepts standard OpenAI request schemas, allowing developers to use existing libraries (Python `openai`, TS `openai-node`) by simply changing the `base_url`.

The server handles "Virtual Models" which route requests to complex internal engines:
*   `ultraplinian/*`: Triggers a multi-model race.
*   `consortium/*`: Triggers collective intelligence synthesis.
*   Standard models (e.g., `gpt-4o`): Triggers the single-model G0DM0D3 pipeline (AutoTune + Parseltongue + STM).

For details on request/response schemas, see [API Routes Reference](#5.1).

Sources: [API.md:82-113](), [api/server.ts:101-103](), [HF/api/server.ts:52-62]()

---

### Data Hub & Research API

Beyond completions, the server acts as a data ingestion and retrieval hub for the G0DM0D3 research project.

*   **Dataset Collection**: If `contribute_to_dataset` is enabled in a request, the server scrubs PII and stores the interaction in an in-memory ring buffer.
*   **Hugging Face Sync**: The `hf-publisher.ts` module periodically flushes these buffers to the `pliny-the-prompter/g0dm0d3` repository.
*   **Research Endpoints**: High-tier users can query the historical corpus directly through the API using the `/v1/research` routes.

For details on the data layer, see [Data Collection & Privacy Architecture](#6).

Sources: [api/server.ts:28-30](), [api/server.ts:113-120](), [API.md:129-131]()

---

### Child Pages

*   [API Routes Reference](#5.1): Complete documentation for all REST endpoints, schemas, and virtual model routing.
*   [Middleware: Auth, Rate Limiting & Tier Gating](#5.2): Deep dive into the security layer, tier configurations, and rate limit headers.
*   [Cloudflare Pages Functions](#5.3): Documentation for the edge-side Gemini proxy and telemetry beacon.

---


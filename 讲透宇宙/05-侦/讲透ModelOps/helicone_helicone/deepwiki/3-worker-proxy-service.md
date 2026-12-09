<!-- source: DeepWiki mcp.deepwiki.com · repo helicone/helicone · page 3 Worker Proxy Service · fetched 2026-11-28 -->

# Worker Proxy Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helicone-cron/src/db/database.types.ts](helicone-cron/src/db/database.types.ts)
- [supabase/migrations/20240228041146_experiments.sql](supabase/migrations/20240228041146_experiments.sql)
- [supabase/migrations/20240412000037_legacy-prompt-removal.sql](supabase/migrations/20240412000037_legacy-prompt-removal.sql)
- [supabase/migrations/20240412000067_prompts-experiments.sql](supabase/migrations/20240412000067_prompts-experiments.sql)
- [tests/python_integration_tests.py](tests/python_integration_tests.py)
- [valhalla/jawn/src/controllers/private/logController.ts](valhalla/jawn/src/controllers/private/logController.ts)
- [valhalla/jawn/src/lib/db/database.types.ts](valhalla/jawn/src/lib/db/database.types.ts)
- [valhalla/jawn/src/lib/handlers/HandlerContext.ts](valhalla/jawn/src/lib/handlers/HandlerContext.ts)
- [worker/src/index.ts](worker/src/index.ts)
- [worker/src/lib/HeliconeProxyRequest/ProxyForwarder.ts](worker/src/lib/HeliconeProxyRequest/ProxyForwarder.ts)
- [worker/src/lib/HeliconeProxyRequest/ProxyRequestHandler.ts](worker/src/lib/HeliconeProxyRequest/ProxyRequestHandler.ts)
- [worker/src/lib/RequestWrapper.ts](worker/src/lib/RequestWrapper.ts)
- [worker/src/lib/ResponseBuilder.ts](worker/src/lib/ResponseBuilder.ts)
- [worker/src/lib/clients/PosthogClient.ts](worker/src/lib/clients/PosthogClient.ts)
- [worker/src/lib/clients/S3Client.ts](worker/src/lib/clients/S3Client.ts)
- [worker/src/lib/db/RequestResponseStore.ts](worker/src/lib/db/RequestResponseStore.ts)
- [worker/src/lib/dbLogger/DBLoggable.ts](worker/src/lib/dbLogger/DBLoggable.ts)
- [worker/src/lib/managers/AsyncLogManager.ts](worker/src/lib/managers/AsyncLogManager.ts)
- [worker/src/lib/managers/RequestResponseManager.ts](worker/src/lib/managers/RequestResponseManager.ts)
- [worker/src/lib/models/HeliconeHeaders.ts](worker/src/lib/models/HeliconeHeaders.ts)
- [worker/src/lib/models/HeliconeProxyRequest.ts](worker/src/lib/models/HeliconeProxyRequest.ts)
- [worker/src/lib/util/ReadableInterceptor.ts](worker/src/lib/util/ReadableInterceptor.ts)
- [worker/src/lib/util/cache/cacheFunctions.ts](worker/src/lib/util/cache/cacheFunctions.ts)
- [worker/src/lib/util/cache/cacheSettings.ts](worker/src/lib/util/cache/cacheSettings.ts)
- [worker/src/lib/util/constants.ts](worker/src/lib/util/constants.ts)
- [worker/src/lib/util/helpers.ts](worker/src/lib/util/helpers.ts)
- [worker/supabase/database.types.ts](worker/supabase/database.types.ts)
- [worker/wrangler.toml](worker/wrangler.toml)

</details>



The Worker Proxy Service is a Cloudflare Worker that acts as an intelligent proxy layer intercepting LLM requests from client applications. It provides transparent request/response logging, caching, rate limiting, and security features while forwarding requests to various LLM providers. The service is the primary entry point for all LLM traffic in the Helicone system.

For information about the backend data processing and storage, see [Jawn Backend Service](#4). For details about the web dashboard that displays the collected data, see [Web Frontend](#5).

## Architecture Overview

The Worker Proxy Service follows a modular architecture with clear separation between request processing, feature application, and provider communication.

**Core Architecture**

```mermaid
graph TD
    CF["Cloudflare Worker Entry Point<br/>worker/src/index.ts"]
    Router["Router System<br/>buildRouter()"]
    RequestWrapper["RequestWrapper<br/>lib/RequestWrapper.ts"]
    ProxyForwarder["ProxyForwarder<br/>lib/HeliconeProxyRequest/ProxyForwarder.ts"]
    
    subgraph "Request Processing"
        HeliconeHeaders["HeliconeHeaders<br/>lib/models/HeliconeHeaders.ts"]
        ProxyRequestMapper["HeliconeProxyRequestMapper<br/>lib/models/HeliconeProxyRequest.ts"]
        ProxyRequestHandler["ProxyRequestHandler<br/>lib/HeliconeProxyRequest/ProxyRequestHandler.ts"]
    end
    
    subgraph "Core Features"
        Cache["Cache Functions<br/>lib/util/cache/cacheFunctions.ts"]
        RateLimit["Rate Limiting<br/>lib/clients/KVRateLimiterClient.ts"]
        Security["Security Checks<br/>lib/clients/PromptSecurityClient.ts"]
    end
    
    subgraph "Logging & Storage"
        DBLoggable["DBLoggable<br/>lib/dbLogger/DBLoggable.ts"]
        Producer["HeliconeProducer<br/>lib/clients/producers/HeliconeProducer.ts"]
        S3Client["S3Client<br/>lib/clients/S3Client.ts"]
    end
    
    subgraph "External Services"
        LLMProviders["LLM Providers<br/>OpenAI, Anthropic, etc."]
        KafkaQueue["Kafka/SQS Queues"]
        CloudflareKV["Cloudflare KV<br/>CACHE_KV, RATE_LIMIT_KV"]
    end
    
    CF --> Router
    Router --> RequestWrapper
    RequestWrapper --> ProxyForwarder
    ProxyForwarder --> HeliconeHeaders
    ProxyForwarder --> ProxyRequestMapper
    ProxyRequestMapper --> ProxyRequestHandler
    
    ProxyForwarder --> Cache
    ProxyForwarder --> RateLimit
    ProxyForwarder --> Security
    
    ProxyRequestHandler --> LLMProviders
    ProxyForwarder --> DBLoggable
    DBLoggable --> Producer
    DBLoggable --> S3Client
    
    Cache --> CloudflareKV
    RateLimit --> CloudflareKV
    Producer --> KafkaQueue
```

Sources: [worker/src/index.ts:415-444](), [worker/src/lib/HeliconeProxyRequest/ProxyForwarder.ts:36-41](), [worker/src/lib/RequestWrapper.ts:43-133](), [worker/src/lib/models/HeliconeHeaders.ts:82-192]()

## Worker Types and Routing

The worker supports multiple deployment configurations through the `WORKER_TYPE` environment variable, each handling different LLM providers and use cases.

**Worker Type Routing System**

```mermaid
graph TD
    Entry["fetch() Handler<br/>index.ts:416"]
    ModifyEnv["modifyEnvBasedOnPath()<br/>index.ts:127-413"]
    BuildRouter["buildRouter()<br/>routers/routerFactory.ts"]
    
    subgraph "Worker Types"
        OpenAI["OPENAI_PROXY<br/>oai.helicone.ai"]
        Anthropic["ANTHROPIC_PROXY<br/>anthropic.helicone.ai"] 
        Gateway["GATEWAY_API<br/>gateway.helicone.ai"]
        CustomerGateway["CUSTOMER_GATEWAY<br/>custom domains"]
        HeliconeAPI["HELICONE_API<br/>api.helicone.ai"]
        GenerateAPI["GENERATE_API<br/>generate.helicone.ai"]
        VapiProxy["VAPI_PROXY<br/>VAPI integration"]
    end
    
    subgraph "Provider Gateways"
        Together["together.helicone.ai<br/>→ api.together.xyz"]
        OpenRouter["openrouter.helicone.ai<br/>→ openrouter.ai"]
        Groq["groq.helicone.ai<br/>→ api.groq.com"]
        Bedrock["bedrock.helicone.ai<br/>→ AWS Bedrock"]
        Deepinfra["deepinfra.helicone.ai<br/>→ api.deepinfra.com"]
    end
    
    Entry --> ModifyEnv
    ModifyEnv --> BuildRouter
    BuildRouter --> OpenAI
    BuildRouter --> Anthropic
    BuildRouter --> Gateway
    BuildRouter --> CustomerGateway
    BuildRouter --> HeliconeAPI
    BuildRouter --> GenerateAPI
    BuildRouter --> VapiProxy
    
    Gateway --> Together
    Gateway --> OpenRouter
    Gateway --> Groq
    Gateway --> Bedrock
    Gateway --> Deepinfra
```

Sources: [worker/src/index.ts:126-413](), [worker/wrangler.toml:47-108]()

## Request Processing Pipeline

The worker processes each request through a standardized pipeline that applies logging, security, caching, and rate limiting features before forwarding to providers.

**Request Flow Pipeline**

```mermaid
sequenceDiagram
    participant Client
    participant Worker as "Cloudflare Worker"
    participant RequestWrapper as "RequestWrapper"
    participant ProxyForwarder as "ProxyForwarder"
    participant Cache as "getCachedResponse()"
    participant Security as "checkPromptSecurity()"
    participant RateLimit as "checkRateLimit()"
    participant Provider as "LLM Provider"
    participant Logger as "DBLoggable.log()"
    
    Client->>Worker: HTTP Request
    Worker->>RequestWrapper: RequestWrapper.create()
    RequestWrapper->>RequestWrapper: modifyEnvBasedOnPath()
    RequestWrapper->>ProxyForwarder: proxyForwarder()
    
    ProxyForwarder->>Cache: Check cache if enabled
    alt Cache Hit
        Cache-->>ProxyForwarder: Return cached response
        ProxyForwarder->>Logger: Log cache hit
        ProxyForwarder-->>Client: Return cached response
    else Cache Miss
        ProxyForwarder->>Security: checkPromptSecurity() if enabled
        alt Threat Detected
            Security-->>ProxyForwarder: Block request
            ProxyForwarder-->>Client: 400 Threat Detected
        else Safe Request
            ProxyForwarder->>RateLimit: checkRateLimit() if configured
            alt Rate Limited
                RateLimit-->>ProxyForwarder: Rate limit exceeded
                ProxyForwarder-->>Client: 429 Rate Limited
            else Within Limits
                ProxyForwarder->>Provider: Forward request
                Provider-->>ProxyForwarder: Provider response
                ProxyForwarder->>Cache: saveToCache() if enabled
                ProxyForwarder->>Logger: Log request/response
                ProxyForwarder-->>Client: Return response
            end
        end
    end
```

Sources: [worker/src/lib/HeliconeProxyRequest/ProxyForwarder.ts:36-436](), [worker/src/lib/RequestWrapper.ts:185-197](), [worker/src/lib/util/cache/cacheFunctions.ts:116-184]()

## Core Features

### Response Caching

The worker implements intelligent response caching using Cloudflare KV storage with bucket-based distribution and configurable TTL.

| Feature | Implementation | Configuration Headers |
|---------|---------------|----------------------|
| Cache Key Generation | `kvKeyFromRequest()` with request hash | `Helicone-Cache-Enabled` |
| Bucket Distribution | Multiple cache entries per request | `Helicone-Cache-Bucket-Max-Size` |
| TTL Control | Configurable expiration | `Helicone-Cache-Control` |
| Cache Seeding | Deterministic cache keys | `Helicone-Cache-Seed` |

**Cache Implementation Classes:**
- `getCachedResponse()` - Cache retrieval logic
- `saveToCache()` - Cache storage with backoff retry
- `kvKeyFromRequest()` - Deterministic key generation

Sources: [worker/src/lib/util/cache/cacheFunctions.ts:18-115](), [worker/src/lib/util/cache/cacheSettings.ts]()

### Rate Limiting

Rate limiting uses Cloudflare KV and Durable Objects for distributed counter management with multiple quota types.

| Quota Type | Implementation | Storage |
|------------|---------------|---------|
| Request Count | `checkRateLimit()` | `RATE_LIMIT_KV` |
| Token Usage | Cost-based limiting | `InMemoryRateLimiter` DO |
| Time Windows | Sliding/fixed windows | KV with TTL |
| User-specific | Per-user quotas | Property-based keys |

**Rate Limit Classes:**
- `InMemoryRateLimiter` - Durable Object for counters
- `checkRateLimit()` - Quota verification
- `updateRateLimitCounter()` - Counter updates
- `RateLimitManager` - Policy management

Sources: [worker/src/lib/clients/KVRateLimiterClient.ts](), [worker/wrangler.toml:11-13]()

### Request Logging

All requests are logged asynchronously through a multi-stage pipeline supporting both real-time and batch processing.

**Logging Architecture:**

```mermaid
graph LR
    DBLoggable["DBLoggable<br/>lib/dbLogger/DBLoggable.ts"]
    Producer["HeliconeProducer<br/>lib/clients/producers/HeliconeProducer.ts"]
    S3["S3Client<br/>lib/clients/S3Client.ts"]
    
    subgraph "Message Queues"
        Kafka["Kafka<br/>UPSTASH_KAFKA_URL"]
        SQS["AWS SQS<br/>REQUEST_LOGS_QUEUE_URL"]
    end
    
    subgraph "Storage"
        S3Storage["S3/MinIO<br/>Request/Response Bodies"]
        ClickHouse["ClickHouse<br/>Analytics Data"]
        PostgreSQL["PostgreSQL<br/>Metadata"]
    end
    
    DBLoggable --> Producer
    DBLoggable --> S3
    Producer --> Kafka
    Producer --> SQS
    S3 --> S3Storage
    
    Producer -.-> ClickHouse
    Producer -.-> PostgreSQL
```

**Logging Data Flow:**
1. `DBLoggable.log()` - Initiates logging process
2. `HeliconeProducer.sendMessage()` - Queues message for processing
3. `RequestResponseManager.storeRequestResponseRaw()` - Stores raw bodies in S3
4. Asynchronous processing by [Jawn Backend Service](#4)

Sources: [worker/src/lib/dbLogger/DBLoggable.ts:522-603](), [worker/src/lib/clients/producers/HeliconeProducer.ts](), [worker/src/lib/managers/RequestResponseManager.ts:23-47]()

## Environment Configuration

The worker supports multi-region deployment with environment-specific configuration through the `Env` interface.

**Core Environment Variables:**

| Category | Variables | Purpose |
|----------|-----------|---------|
| Database | `SUPABASE_URL`, `CLICKHOUSE_HOST` | Data storage connections |
| Queue | `UPSTASH_KAFKA_URL`, `REQUEST_LOGS_QUEUE_URL` | Message queue configuration |
| Storage | `S3_ENDPOINT`, `S3_BUCKET_NAME` | Request/response body storage |
| KV | `CACHE_KV`, `RATE_LIMIT_KV`, `SECURE_CACHE` | Cloudflare KV namespaces |
| Security | `PROMPTARMOR_API_KEY`, `RESEND_API_KEY` | External service integrations |

**Multi-Region Support:**

The worker automatically switches configuration based on request region using the `isEU()` method and `EU_*` prefixed environment variables.

```mermaid
graph TD
    Request["Incoming Request"]
    EUCheck["RequestWrapper.isEU()<br/>Check host/auth token"]
    
    subgraph "US Configuration"
        USSupabase["SUPABASE_URL"]
        USClickhouse["CLICKHOUSE_HOST"] 
        USKafka["UPSTASH_KAFKA_URL"]
        USS3["S3_BUCKET_NAME"]
    end
    
    subgraph "EU Configuration"  
        EUSupabase["EU_SUPABASE_URL"]
        EUClickhouse["EU_CLICKHOUSE_HOST"]
        EUKafka["EU_UPSTASH_KAFKA_URL"] 
        EUS3["EU_S3_BUCKET_NAME"]
    end
    
    Request --> EUCheck
    EUCheck -->|"EU request"| EUSupabase
    EUCheck -->|"EU request"| EUClickhouse
    EUCheck -->|"EU request"| EUKafka
    EUCheck -->|"EU request"| EUS3
    
    EUCheck -->|"US request"| USSupabase
    EUCheck -->|"US request"| USClickhouse
    EUCheck -->|"US request"| USKafka
    EUCheck -->|"US request"| USS3
```

Sources: [worker/src/index.ts:19-105](), [worker/src/lib/RequestWrapper.ts:268-274](), [worker/src/index.ts:134-153]()

## Deployment and Scaling

### Worker Configuration

The worker is deployed using Wrangler with environment-specific bindings for KV namespaces, Durable Objects, and scheduled triggers.

**Wrangler Configuration:**
- **Durable Objects**: `InMemoryRateLimiter` for distributed rate limiting
- **KV Namespaces**: Separate namespaces for cache, rate limits, and secure storage
- **Cron Triggers**: Scheduled tasks for alerts and reports
- **Custom Domains**: Provider-specific subdomains with SSL termination

**Scheduled Functions:**

| Cron Schedule | Function | Purpose |
|---------------|----------|---------|
| `* * * * *` | `AlertManager.checkAlerts()` | Real-time alert monitoring |
| `0 * * * *` | Loop user updates | User data synchronization |
| `0 10 * * mon` | `ReportManager.sendReports()` | Weekly report generation |

Sources: [worker/wrangler.toml:1-220](), [worker/src/index.ts:451-544]()

### Provider Integration

The worker supports multiple LLM providers through a unified gateway interface with provider-specific URL mapping and authentication handling.

**Supported Providers:**
- **OpenAI**: Direct proxy with streaming support
- **Anthropic**: Native API integration
- **AWS Bedrock**: SigV4 authentication with region routing
- **Groq, Together, OpenRouter**: Gateway proxy with URL rewriting
- **Custom Providers**: Customer-specific gateway configurations

Each provider integration handles authentication, request transformation, and response processing while maintaining consistent logging and feature application across all providers.

Sources: [worker/src/index.ts:159-396](), [worker/src/lib/RequestWrapper.ts:345-436](), [worker/src/lib/models/HeliconeProxyRequest.ts:61-68]()

---


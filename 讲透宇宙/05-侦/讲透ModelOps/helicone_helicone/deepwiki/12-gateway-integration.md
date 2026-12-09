<!-- source: DeepWiki mcp.deepwiki.com · repo helicone/helicone · page 12 Gateway Integration · fetched 2026-11-28 -->

# Gateway Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting-started/integration-method/gateway.mdx](docs/getting-started/integration-method/gateway.mdx)
- [docs/integrations/azure/curl.mdx](docs/integrations/azure/curl.mdx)
- [docs/integrations/azure/javascript.mdx](docs/integrations/azure/javascript.mdx)
- [docs/integrations/azure/langchain.mdx](docs/integrations/azure/langchain.mdx)
- [docs/integrations/azure/python.mdx](docs/integrations/azure/python.mdx)
- [docs/integrations/openai/curl.mdx](docs/integrations/openai/curl.mdx)
- [docs/integrations/openai/javascript.mdx](docs/integrations/openai/javascript.mdx)
- [docs/integrations/openai/langchain.mdx](docs/integrations/openai/langchain.mdx)
- [docs/integrations/openai/llamaindex.mdx](docs/integrations/openai/llamaindex.mdx)
- [docs/integrations/openai/python.mdx](docs/integrations/openai/python.mdx)
- [docs/snippets/strings.mdx](docs/snippets/strings.mdx)

</details>



The Gateway Integration provides a unified method for routing requests to any LLM provider through Helicone's observability platform. This integration method allows applications to send requests to multiple providers through a single endpoint while maintaining full access to Helicone's monitoring, caching, rate limiting, and analytics features.

For information about alternative integration methods, see [Worker Proxy Service](#3) for direct proxy integration and [Custom Integration](/getting-started/integration-method/custom) for manual logging approaches.

## Gateway Architecture Overview

The Gateway Integration operates as a transparent proxy layer that intercepts LLM requests, applies Helicone features, and forwards them to the target provider. The system uses special HTTP headers to determine routing destinations and apply configurations.

**Gateway Request Flow**

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Gateway as "gateway.helicone.ai"
    participant Worker as "Cloudflare Worker"
    participant Provider as "LLM Provider API"
    participant Jawn as "Jawn Backend"
    
    Client->>Gateway: "POST /v1/chat/completions"
    note over Client,Gateway: "Headers: Helicone-Auth, Helicone-Target-Url"
    Gateway->>Worker: "Route to Worker Proxy"
    Worker->>Worker: "Apply rate limits, caching"
    Worker->>Provider: "Forward to target provider"
    Provider->>Worker: "Return LLM response"
    Worker->>Client: "Return response to client"
    
    par "Async Logging"
        Worker->>Jawn: "Log request/response data"
        Jawn->>Jawn: "Process and store metrics"
    end
```

Sources: [docs/getting-started/integration-method/gateway.mdx:1-376]()

## Request Routing Mechanism

The Gateway uses HTTP headers to determine where to route requests. The primary mechanism involves replacing the original provider's base URL with `gateway.helicone.ai` and specifying the target through headers.

**Header-Based Routing Configuration**

| Header | Purpose | Example Value |
|--------|---------|---------------|
| `Helicone-Auth` | Authentication | `Bearer <api-key>` |
| `Helicone-Target-Url` | Target provider URL | `https://api.openai.com` |
| `Helicone-Target-Provider` | Provider identifier | `OpenAI` |
| `Helicone-Model-Override` | Model name override | `gpt-4` |

**URL Path Transformation Examples**

The Gateway transforms provider-specific URLs to use the unified endpoint:

- `api.openai.com/v1/chat/completions` → `gateway.helicone.ai/v1/chat/completions`
- `api.anthropic.com/v1/messages` → `gateway.helicone.ai/v1/messages`  
- `api.groq.com/openai/v1/chat/completions` → `gateway.helicone.ai/openai/v1/chat/completions`

Sources: [docs/getting-started/integration-method/gateway.mdx:12-25]()

## SDK Configuration Patterns

Different SDKs require specific configuration approaches to work with the Gateway Integration. The following patterns demonstrate how to configure popular LLM SDKs.

**Gateway Integration Components**

```mermaid
graph TB
    subgraph "Client SDKs"
        OpenAI["OpenAI SDK<br/>base_url modification"]
        LangChain["LangChain<br/>baseURL override"]
        LlamaIndex["LlamaIndex<br/>Settings.llm config"]
        Curl["cURL<br/>direct HTTP calls"]
    end
    
    subgraph "Gateway Layer"
        GatewayEndpoint["gateway.helicone.ai"]
        HeaderProcessor["Header Processor<br/>Helicone-Target-Url<br/>Helicone-Auth"]
    end
    
    subgraph "Provider Routing"
        OpenAIProvider["api.openai.com"]
        AnthropicProvider["api.anthropic.com"]
        GroqProvider["api.groq.com"]
        CustomProvider["Custom Provider<br/>unapproved domains"]
    end
    
    OpenAI --> GatewayEndpoint
    LangChain --> GatewayEndpoint
    LlamaIndex --> GatewayEndpoint
    Curl --> GatewayEndpoint
    
    GatewayEndpoint --> HeaderProcessor
    HeaderProcessor --> OpenAIProvider
    HeaderProcessor --> AnthropicProvider
    HeaderProcessor --> GroqProvider
    HeaderProcessor --> CustomProvider
```

**OpenAI SDK Configuration**

For OpenAI v4+ SDK, the configuration modifies the `baseURL` and adds authentication headers:

```javascript
const openai = new OpenAI({
  baseURL: "https://gateway.helicone.ai",
  defaultHeaders: {
    "Helicone-Auth": `Bearer ${process.env.HELICONE_API_KEY}`,
    "Helicone-Target-Url": "https://api.openai.com",
  },
});
```

**LangChain Configuration**

LangChain integration follows similar patterns with framework-specific initialization:

```python
from langchain_openai import OpenAI

llm = OpenAI(
  base_url="https://gateway.helicone.ai/v1",
  default_headers={
    "Helicone-Auth": f"Bearer {os.getenv('HELICONE_API_KEY')}",
    "Helicone-Target-Url": "https://api.openai.com"
  }
)
```

Sources: [docs/getting-started/integration-method/gateway.mdx:29-199](), [docs/integrations/openai/javascript.mdx:37-46](), [docs/integrations/openai/langchain.mdx:27-54]()

## Provider Domain Management

The Gateway supports both approved and unapproved domains with different feature sets and rate limits. Approved domains receive full feature support including cost tracking and dedicated subdomains.

**Approved Provider Domains**

```mermaid
graph TB
    subgraph "Tier 1 Providers"
        OpenAI["OpenAI<br/>api.openai.com<br/>Dedicated: oai.helicone.ai"]
        Anthropic["Anthropic<br/>api.anthropic.com<br/>Dedicated: anthropic.helicone.ai"]
        Azure["Azure OpenAI<br/>*.openai.azure.com<br/>Full cost support"]
    end
    
    subgraph "Tier 2 Providers"
        TogetherAI["Together-AI<br/>api.together.xyz<br/>together.helicone.ai"]
        Groq["Groq<br/>api.groq.com<br/>groq.helicone.ai"]
        Fireworks["Fireworks<br/>api.fireworks.ai<br/>fireworks.helicone.ai"]
    end
    
    subgraph "Limited Providers"
        Unapproved["Unapproved Domains<br/>10,000 req/day<br/>1 req/second limit"]
        Bedrock["AWS Bedrock<br/>No cost support<br/>bedrock.helicone.ai"]
    end
    
    subgraph "Gateway Features"
        CostTracking["Cost Tracking"]
        RateLimit["Rate Limiting"]
        Caching["Response Caching"] 
        Analytics["Request Analytics"]
    end
    
    OpenAI --> CostTracking
    Anthropic --> CostTracking
    Azure --> CostTracking
    TogetherAI --> RateLimit
    Groq --> Caching
    Unapproved --> Analytics
```

**Provider Support Matrix**

The Gateway maintains an approved domains list with varying levels of support:

| Provider Category | Rate Limits | Cost Support | Dedicated Domain |
|------------------|-------------|--------------|------------------|
| Tier 1 (OpenAI, Anthropic) | No limits | ✅ Full | ✅ Available |
| Tier 2 (Together, Groq) | Standard | ✅ Full | ✅ Available |
| Azure/Google | Standard | ✅ Full | ❌ N/A |
| Unapproved | 10k/day, 1/sec | ❌ None | ❌ N/A |

**Domain Approval Process**

For unapproved domains, users must contact engineering@helicone.ai with domain verification:

```bash
# DNS verification requirement for personal deployments
TXT record: hconeai-verification=true
```

Sources: [docs/getting-started/integration-method/gateway.mdx:313-376]()

## Request Processing Pipeline

The Gateway processes requests through multiple stages including authentication, routing, feature application, and logging. The system uses automated model mapping for unsupported models.

**Gateway Processing Flow**

```mermaid
flowchart TD
    Request["Incoming Request<br/>gateway.helicone.ai"] --> Auth["Authentication Check<br/>Helicone-Auth header"]
    Auth --> Target["Target Resolution<br/>Helicone-Target-Url"]
    Target --> Features["Feature Application<br/>Rate Limits, Caching"]
    Features --> Forward["Forward to Provider<br/>Original request format"]
    Forward --> Response["Provider Response"]
    Response --> Log["Async Logging<br/>Request/Response data"]
    Log --> Return["Return to Client"]
    
    Target --> Mapper["Model Mapper<br/>Unsupported models"]
    Mapper --> AutoMap["Automated Mapping<br/>24hr job cycle"]
    AutoMap --> Features
    
    Auth -->|"Invalid"| Error["Return 401 Error"]
    Target -->|"Unapproved"| RateCheck["Rate Limit Check<br/>10k/day, 1/sec"]
    RateCheck -->|"Exceeded"| Error429["Return 429 Error"]
    RateCheck -->|"OK"| Features
```

**Model Mapping System**

The Gateway includes an automated model mapping system for unsupported models:

1. **Automatic Detection**: Unknown models trigger automated schema detection
2. **Mapping Job**: Runs every 24 hours to process pending mappings  
3. **Schema Intelligence**: Determines appropriate provider schema automatically
4. **Expedited Processing**: Available through engineering contact

The system displays "Model is pending mapping" during the initial mapping period while requests continue to be processed and logged.

Sources: [docs/getting-started/integration-method/gateway.mdx:354-365]()

## Advanced Configuration Features

The Gateway supports advanced configuration options for complex deployment scenarios including Azure OpenAI, Vertex AI, and multi-provider setups.

**Azure OpenAI Integration**

Azure OpenAI requires specific configuration for deployment names and API versions:

```javascript
const client = new OpenAI({
  baseURL: "https://gateway.helicone.ai/openai/deployments/[DEPLOYMENT_NAME]",
  defaultHeaders: {
    "Helicone-Auth": `Bearer ${process.env.HELICONE_API_KEY}`,
    "Helicone-OpenAI-API-Base": "https://[DOMAIN].openai.azure.com/",
    "api-key": process.env.AZURE_OPENAI_API_KEY
  },
  defaultQuery: {
    "api-version": "[API_VERSION]"
  },
});
```

**Vertex AI Configuration**

Google Vertex AI integration requires specialized endpoint configuration:

```javascript
const vertex_ai = new VertexAI({
  project: project,
  location: location,
  apiEndpoint: "gateway.helicone.ai",
});

const customHeaders = new Headers({
  "Helicone-Auth": `Bearer ${process.env.HELICONE_API_KEY}`,
  "Helicone-Target-URL": "https://[LOCATION]-aiplatform.googleapis.com",
});
```

**Integration Testing**

Gateway integration can be tested using cURL commands that demonstrate the header-based routing:

```bash
curl --request POST \
  --url https://gateway.helicone.ai/v1/chat/completions \
  --header 'Helicone-Auth: Bearer [HELICONE_KEY]' \
  --header 'Helicone-Target-Url: https://api.openai.com' \
  --header 'Content-Type: application/json' \
  --data '{"model": "gpt-3.5-turbo", "messages": [{"role": "user", "content": "test"}]}'
```

Sources: [docs/getting-started/integration-method/gateway.mdx:66-120](), [docs/integrations/azure/javascript.mdx:31-44](), [docs/getting-started/integration-method/gateway.mdx:179-198]()

---


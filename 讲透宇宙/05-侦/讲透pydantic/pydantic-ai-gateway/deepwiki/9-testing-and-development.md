<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-gateway · page 9 Testing and Development · fetched 2026-11-25 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/test/worker.ts](gateway/test/worker.ts)
- [proxy-vcr/proxy_vcr/main.py](proxy-vcr/proxy_vcr/main.py)

</details>



This document explains the testing infrastructure and development workflows for the Pydantic AI Gateway. The gateway uses a hybrid testing approach that combines mock database fixtures with a VCR-based proxy system to record and replay real AI provider interactions.

For information about the gateway's core request processing, see [Gateway Core](#4). For details on specific provider implementations, see [Provider Integrations](#6).

## Testing Architecture

The gateway's testing system consists of three main components:

1. **Test Worker** - A TypeScript test environment that provides mock database implementations and predefined API key scenarios
2. **VCR Proxy** - A Python HTTP proxy that records real AI provider interactions to YAML cassettes for deterministic replay
3. **Test Suite** - Vitest-based tests that exercise the gateway's functionality with both unit and integration tests

### Test Environment Flow

```mermaid
graph TB
    TestSuite["Test Suite<br/>(Vitest)"]
    TestWorker["buildGatewayEnv()<br/>gateway/test/worker.ts"]
    TestKeysDB["TestKeysDB<br/>Mock Database"]
    
    subgraph "Test Fixtures"
        HealthyKey["paig_healthy<br/>normal limits"]
        DisabledKey["paig_disabled<br/>disabled status"]
        TinyLimit["paig_tiny-limit<br/>$0.01 daily limit"]
        FallbackKey["paig_fallback-test<br/>multi-provider"]
    end
    
    Gateway["Gateway Code<br/>gatewayFetch()"]
    VCRProxy["VCR Proxy Server<br/>localhost:8005<br/>proxy-vcr/main.py"]
    
    subgraph "VCR System"
        VCRLib["VCR Library<br/>Record Mode: ONCE"]
        Cassettes["YAML Cassettes<br/>proxy_vcr/cassettes/"]
        HashKey["SHA256 Hash<br/>of request body"]
    end
    
    LiveAPI["Live AI Providers<br/>OpenAI, Anthropic, etc."]
    
    TestSuite --> TestWorker
    TestWorker --> TestKeysDB
    TestKeysDB --> HealthyKey
    TestKeysDB --> DisabledKey
    TestKeysDB --> TinyLimit
    TestKeysDB --> FallbackKey
    
    TestWorker --> Gateway
    Gateway --> VCRProxy
    VCRProxy --> VCRLib
    VCRLib --> HashKey
    HashKey --> Cassettes
    
    VCRLib -.->|"first request"| LiveAPI
    Cassettes -.->|"replay"| VCRLib
    
    style TestWorker fill:#f9f9f9
    style VCRProxy fill:#f9f9f9
    style Cassettes fill:#f9f9f9
```

**Sources:** [gateway/test/worker.ts:1-217](), [proxy-vcr/proxy_vcr/main.py:1-164]()

## Test Worker Environment

The test worker provides a complete gateway environment for testing through the `buildGatewayEnv()` function. This function constructs a `GatewayOptions` object with mock database implementations and test-specific configurations.

### Key Components

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `TestKeysDB` | Extends `KeysDbD1` | Provides predefined API key fixtures without database queries |
| `LimitDbD1` | Real implementation | Uses actual D1 database for spend tracking (reset between tests) |
| `subFetch` | Mock function | Allows tests to intercept and control HTTP requests |
| `kvVersion` | `"test"` | Ensures cache keys are isolated during testing |

**Sources:** [gateway/test/worker.ts:28-47]()

### API Key Fixtures

The `TestKeysDB` class defines four predefined API key scenarios accessible through string keys:

```mermaid
graph LR
    subgraph "TestKeysDB.getApiKey()"
        Switch["Switch on key"]
    end
    
    subgraph "Test Key Scenarios"
        Healthy["paig_healthy<br/>ID: 4<br/>Normal limits<br/>All providers"]
        Disabled["paig_disabled<br/>ID: 5<br/>Status: disabled<br/>All providers"]
        TinyLimit["paig_tiny-limit<br/>ID: 6<br/>$0.01 daily limit<br/>Test provider only"]
        Fallback["paig_fallback-test<br/>ID: 7<br/>Multi-provider<br/>Fallback routing"]
    end
    
    Switch --> Healthy
    Switch --> Disabled
    Switch --> TinyLimit
    Switch --> Fallback
```

**Sources:** [gateway/test/worker.ts:118-211]()

#### Fixture Details

**`paig_healthy`** - Standard test key with realistic limits:
- Key daily limit: $1
- Key total limit: $2
- User weekly limit: $3
- Project monthly limit: $4
- Access to all providers (openai, groq, anthropic, bedrock, google-vertex)
- Routing groups configured for each provider
- OpenTelemetry settings included

**`paig_disabled`** - Tests disabled key handling:
- Status: `"disabled"`
- Should reject all requests with 403 Forbidden
- Used to verify authentication enforcement

**`paig_tiny-limit`** - Tests spending limit enforcement:
- Key daily limit: $0.01 (very low)
- Used to test limit-exceeded scenarios
- Only has access to test provider

**`paig_fallback-test`** - Tests provider fallback logic:
- Two test providers configured: `test1` and `test2`
- Routing group with both providers
- Used to verify failover behavior when first provider fails

**Sources:** [gateway/test/worker.ts:122-207]()

### Provider Configuration

Each test key's providers point to the VCR proxy running on `localhost:8005`:

```typescript
{
  key: 'openai',
  baseUrl: 'http://localhost:8005/openai',
  providerId: 'openai',
  injectCost: true,
  credentials: env.OPENAI_API_KEY,
}
```

This configuration ensures all provider requests during tests are routed through the VCR proxy for recording/replay.

**Sources:** [gateway/test/worker.ts:66-116]()

### Disable Event Tracking

The test environment tracks when API keys are disabled due to spending limit violations:

```typescript
export interface DisableEvent {
  id: number
  reason: string
  newStatus: string
  expirationTtl?: number
}
```

Tests can pass a `disableEvents` array to `buildGatewayEnv()`, and the `TestKeysDB.disableKey()` method will append to this array whenever a key is disabled. This allows tests to verify that spending limits trigger the correct key disabling behavior.

**Sources:** [gateway/test/worker.ts:21-26](), [gateway/test/worker.ts:213-216]()

## VCR Proxy System

The VCR proxy is a Python-based HTTP proxy server that records real AI provider interactions and replays them deterministically in tests. This approach provides several benefits:

- **Deterministic tests** - Recorded responses are consistent across test runs
- **No API costs** - After initial recording, tests replay cached responses
- **No rate limits** - Tests don't hit provider rate limits
- **Offline testing** - Tests work without internet connectivity

### VCR Proxy Architecture

```mermaid
graph TB
    Request["HTTP Request<br/>from Gateway"]
    ProxyEndpoint["Starlette Route<br/>/{path:path}"]
    
    subgraph "VCR Decision Flow"
        SelectProvider["select_provider()<br/>Extract provider from path"]
        CalculateHash["SHA256 hash<br/>of request body"]
        BuildCassetteName["cassette_name()<br/>provider-hash.yaml"]
        CheckCassette["VCR Check"]
    end
    
    subgraph "VCR Library"
        CassetteExists{"Cassette<br/>exists?"}
        RecordMode["Record Mode: ONCE"]
    end
    
    Cassettes["YAML Cassettes<br/>proxy_vcr/cassettes/"]
    LiveProvider["Live AI Provider"]
    Response["HTTP Response<br/>to Gateway"]
    
    Request --> ProxyEndpoint
    ProxyEndpoint --> SelectProvider
    SelectProvider --> CalculateHash
    CalculateHash --> BuildCassetteName
    BuildCassetteName --> CheckCassette
    CheckCassette --> CassetteExists
    
    CassetteExists -->|"Yes"| Cassettes
    CassetteExists -->|"No"| LiveProvider
    LiveProvider --> RecordMode
    RecordMode --> Cassettes
    
    Cassettes --> Response
```

**Sources:** [proxy-vcr/proxy_vcr/main.py:43-116]()

### VCR Configuration

The VCR library is configured with the following settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| `serializer` | `"yaml"` | Human-readable cassette format |
| `cassette_library_dir` | `proxy_vcr/cassettes/` | Storage location for recordings |
| `record_mode` | `RecordMode.ONCE` | Record new interactions, replay existing |
| `match_on` | `['uri', 'method', 'query']` | How to match requests to cassettes |
| `filter_headers` | `['Authorization', 'x-api-key', ...]` | Sensitive headers to exclude from recordings |

The `ONCE` record mode means:
- If a cassette doesn't exist, the proxy forwards the request to the real provider and records the response
- If a cassette exists, the proxy replays the recorded response without contacting the provider
- To re-record a cassette, delete the YAML file and run the test again

**Sources:** [proxy-vcr/proxy_vcr/main.py:28-34]()

### Cassette Naming

Cassettes are named using a provider prefix and a unique identifier:

```python
def cassette_name(provider: str, vcr_suffix: str) -> str:
    return f'{provider}-{vcr_suffix}.yaml'
```

The `vcr_suffix` is determined by:
1. The `x-vcr-filename` header if present (for custom naming)
2. Otherwise, a SHA256 hash of the request body

This ensures each unique request gets its own cassette file, allowing tests to use different requests without collision.

**Sources:** [proxy-vcr/proxy_vcr/main.py:142-143](), [proxy-vcr/proxy_vcr/main.py:48]()

### Provider Support

The proxy supports five AI providers with provider-specific handling:

| Provider | Path Prefix | Base URL | Authentication |
|----------|------------|----------|----------------|
| OpenAI | `/openai` | `https://api.openai.com/v1` | Authorization header |
| Groq | `/groq` | `https://api.groq.com` | Authorization header |
| Anthropic | `/anthropic` | `https://api.anthropic.com` | x-api-key header |
| AWS Bedrock | `/bedrock` | `https://bedrock-runtime.us-east-1.amazonaws.com` | Authorization + x-amz-security-token |
| Google Vertex | `/google-vertex` | `https://aiplatform.googleapis.com` | Authorization header + host header |

Each provider has custom header handling to match the provider's API requirements. For example, Anthropic requires the `anthropic-version` header, and Google Vertex requires the `host` header to be set correctly.

**Sources:** [proxy-vcr/proxy_vcr/main.py:18-22](), [proxy-vcr/proxy_vcr/main.py:52-104]()

### Streaming Response Support

The proxy handles streaming responses (Server-Sent Events and AWS EventStream):

```python
content_type = response.headers.get('content-type')
if content_type and content_type.startswith(('text/event-stream', 'application/vnd.amazon.eventstream')):
    async def generator():
        async for chunk in response.aiter_bytes():
            yield chunk
    return StreamingResponse(generator(), status_code=response.status_code, headers={'content-type': content_type})
```

This ensures that streaming responses from providers are correctly proxied and recorded to cassettes.

**Sources:** [proxy-vcr/proxy_vcr/main.py:107-114]()

## Running Tests

### Prerequisites

1. **Install Dependencies**
   ```bash
   # TypeScript dependencies
   npm install
   
   # Python dependencies (for VCR proxy)
   cd proxy-vcr
   uv sync
   ```

2. **Start VCR Proxy**
   ```bash
   cd proxy-vcr
   uv run python -m proxy_vcr.main
   ```
   
   The proxy starts on `http://localhost:8005` and watches for code changes.

3. **Configure Environment Variables**
   
   Create a `.dev.vars` file with provider credentials:
   ```bash
   OPENAI_API_KEY=sk-...
   ANTHROPIC_API_KEY=sk-ant-...
   GROQ_API_KEY=gsk_...
   GOOGLE_SERVICE_ACCOUNT_KEY={"type":"service_account",...}
   AWS_BEARER_TOKEN_BEDROCK=...
   ```
   
   These are only needed when recording new cassettes. For replaying existing cassettes, dummy values work.

### Running the Test Suite

```bash
# Run all tests
npm test

# Run specific test file
npm test -- gateway/test/providers/openai.test.ts

# Watch mode for development
npm test -- --watch

# Update snapshots
npm test -- -u
```

**Sources:** Files referenced from standard npm test workflows

### Test Database Setup

The gateway tests use Cloudflare's D1 database. The test environment:

1. **Database Initialization** - Tests use a real D1 instance (configured in `wrangler.toml`)
2. **Schema Application** - The database schema is applied before tests run
3. **Isolation** - Each test should clean up its spend records to avoid interference
4. **Reset** - The `spend` table is typically cleared between test runs

The `LimitDbD1` implementation is used in tests with a real D1 database, ensuring spending limit logic is tested against actual SQL queries.

**Sources:** [gateway/test/worker.ts:39]()

## Writing Tests

### Basic Test Structure

A typical gateway test follows this pattern:

```typescript
import { expect, test } from 'vitest'
import worker, { buildGatewayEnv } from './worker'

test('description', async () => {
  const env = getMiniflareBindings()
  const disableEvents: DisableEvent[] = []
  
  const request = new Request('http://localhost/openai/chat/completions', {
    method: 'POST',
    headers: {
      'Authorization': 'Bearer paig_healthy',
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      model: 'gpt-4',
      messages: [{role: 'user', content: 'test'}],
    }),
  })
  
  const options = buildGatewayEnv(env, disableEvents, fetch)
  const response = await gatewayFetch(request, new URL(request.url), ctx, options)
  
  expect(response.status).toBe(200)
})
```

**Sources:** Inferred from test patterns in [gateway/test/worker.ts:1-217]()

### Testing Different Scenarios

**Test Disabled Key:**
```typescript
test('rejects disabled key', async () => {
  const request = new Request('http://localhost/openai/chat/completions', {
    method: 'POST',
    headers: { 'Authorization': 'Bearer paig_disabled' },
    body: JSON.stringify({...}),
  })
  
  const response = await gatewayFetch(request, url, ctx, options)
  expect(response.status).toBe(403)
})
```

**Test Spending Limits:**
```typescript
test('enforces daily spending limit', async () => {
  const disableEvents: DisableEvent[] = []
  const options = buildGatewayEnv(env, disableEvents, fetch)
  
  // Make request that exceeds tiny-limit key's $0.01 daily limit
  const request = new Request('http://localhost/openai/chat/completions', {
    method: 'POST',
    headers: { 'Authorization': 'Bearer paig_tiny-limit' },
    body: JSON.stringify({
      model: 'gpt-4',
      messages: [{role: 'user', content: 'long message...'}],
    }),
  })
  
  const response = await gatewayFetch(request, url, ctx, options)
  
  // Check that key was disabled
  expect(disableEvents).toHaveLength(1)
  expect(disableEvents[0].reason).toContain('daily')
})
```

**Test Provider Fallback:**
```typescript
test('falls back to second provider on error', async () => {
  // Use fallback-test key which has test1 and test2 providers
  const mockFetch = vi.fn()
    .mockResolvedValueOnce(new Response(null, { status: 500 })) // test1 fails
    .mockResolvedValueOnce(new Response(JSON.stringify({...}), { status: 200 })) // test2 succeeds
  
  const options = buildGatewayEnv(env, [], mockFetch)
  const request = new Request('http://localhost/test/endpoint', {
    method: 'POST',
    headers: { 'Authorization': 'Bearer paig_fallback-test' },
    body: JSON.stringify({...}),
  })
  
  const response = await gatewayFetch(request, url, ctx, options)
  expect(response.status).toBe(200)
  expect(mockFetch).toHaveBeenCalledTimes(2)
})
```

**Sources:** Inferred from test worker structure

### Custom VCR Cassette Names

For specific test scenarios, you can control the cassette filename using the `x-vcr-filename` header:

```typescript
const request = new Request('http://localhost/openai/chat/completions', {
  method: 'POST',
  headers: {
    'Authorization': 'Bearer paig_healthy',
    'x-vcr-filename': 'custom-test-scenario',
  },
  body: JSON.stringify({...}),
})
```

This creates a cassette named `openai-custom-test-scenario.yaml` instead of using the body hash.

**Sources:** [proxy-vcr/proxy_vcr/main.py:48]()

## Development Workflow

### Typical Development Cycle

```mermaid
graph TB
    Start["Start Development"]
    VCR["Start VCR Proxy<br/>uv run python -m proxy_vcr.main"]
    WriteCode["Modify Gateway Code"]
    WriteTest["Write/Update Test"]
    
    RunTest["Run Test<br/>npm test"]
    TestPasses{"Test<br/>Passes?"}
    
    RecordNew["VCR Records<br/>New Cassette"]
    ReplayExisting["VCR Replays<br/>Existing Cassette"]
    
    Commit["Commit Changes<br/>+ New Cassettes"]
    
    Start --> VCR
    VCR --> WriteCode
    WriteCode --> WriteTest
    WriteTest --> RunTest
    
    RunTest --> TestPasses
    TestPasses -->|"New Request"| RecordNew
    TestPasses -->|"Existing Request"| ReplayExisting
    TestPasses -->|"No"| WriteCode
    
    RecordNew --> TestPasses
    ReplayExisting --> TestPasses
    TestPasses -->|"Yes"| Commit
```

### Adding Provider Support

When adding a new provider:

1. **Implement Provider Class** - Create new provider class extending `DefaultProviderProxy`
2. **Add to VCR Proxy** - Add provider support in `proxy-vcr/proxy_vcr/main.py`:
   ```python
   elif provider == 'new-provider':
       client = cast(httpx.AsyncClient, request.scope['state']['httpx_client'])
       url = NEW_PROVIDER_BASE_URL + request.url.path[len('/new-provider'):]
       with vcr.use_cassette(cassette_name('new-provider', vcr_suffix)):
           headers = {'Authorization': auth_header}
           response = await client.post(url, content=body, headers=headers)
   ```
3. **Add Test Fixture** - Add provider to `TestKeysDB.allProviders` in test worker
4. **Write Tests** - Create test file in `gateway/test/providers/`
5. **Record Cassettes** - Run tests with real credentials to record interactions

**Sources:** [proxy-vcr/proxy_vcr/main.py:52-104](), [gateway/test/worker.ts:66-116]()

### Cassette Management

**View Cassette Contents:**
```bash
cat proxy-vcr/proxy_vcr/cassettes/openai-<hash>.yaml
```

Cassettes contain:
- Request details (URI, method, headers, body)
- Response details (status, headers, body)
- Metadata (version, recorded timestamp)

**Re-record a Cassette:**
```bash
# Delete the cassette
rm proxy-vcr/proxy_vcr/cassettes/openai-<hash>.yaml

# Run the test again with real credentials
npm test -- gateway/test/providers/openai.test.ts
```

**Bulk Re-record:**
```bash
# Delete all cassettes for a provider
rm proxy-vcr/proxy_vcr/cassettes/anthropic-*.yaml

# Re-run provider tests
npm test -- gateway/test/providers/anthropic.test.ts
```

### Debugging Tests

**Enable Verbose Logging:**

The VCR proxy runs with uvicorn, which logs all requests:
```
INFO:     127.0.0.1:50001 - "POST /openai/v1/chat/completions HTTP/1.1" 200 OK
```

**Inspect Gateway Traces:**

Tests can be configured with OpenTelemetry settings to export traces:
```typescript
{
  otelSettings: {
    writeToken: 'write-token',
    baseUrl: 'https://logfire.pydantic.dev',
    exporterProtocol: 'http/json',
  },
}
```

**Test Isolation Issues:**

If tests interfere with each other:
1. Check that spend records are being cleaned up
2. Verify KV cache is isolated with unique `kvVersion`
3. Ensure test keys have different IDs

**Sources:** [gateway/test/worker.ts:148-152]()

## Test Coverage Areas

The test suite covers:

| Area | What's Tested | Test Files |
|------|--------------|------------|
| Authentication | API key validation, disabled keys, missing auth | `auth.test.ts` |
| Spending Limits | Daily/weekly/monthly limits, key disabling | `limits.test.ts` |
| Provider Dispatch | Request transformation, response parsing | `providers/*.test.ts` |
| Streaming | SSE streaming, chunk parsing | `streaming.test.ts` |
| Cost Calculation | Token counting, price calculation | `cost.test.ts` |
| Routing Groups | Failover logic, weighted routing | `routing.test.ts` |
| OpenTelemetry | Span creation, attribute extraction | `otel.test.ts` |

**Sources:** Inferred from test infrastructure capabilities

## Continuous Integration

The test suite is designed to run in CI environments:

1. **No External Dependencies** - Tests replay from cassettes, no live API calls needed
2. **Deterministic** - Same inputs always produce same outputs
3. **Fast** - No network requests after initial cassette recording
4. **Isolated** - Each test run uses fresh D1 database state

CI configuration should:
- Install Node.js and Python dependencies
- Start VCR proxy in background
- Run test suite with `npm test`
- Upload coverage reports

**Sources:** Inferred from test architecture design

---


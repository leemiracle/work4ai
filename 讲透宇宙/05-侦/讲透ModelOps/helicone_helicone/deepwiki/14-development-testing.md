<!-- source: DeepWiki mcp.deepwiki.com · repo helicone/helicone · page 14 Development & Testing · fetched 2026-11-28 -->

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/python_integration_tests.py](tests/python_integration_tests.py)
- [web/components/shared/loadingAnimation.tsx](web/components/shared/loadingAnimation.tsx)
- [web/package.json](web/package.json)
- [web/pages/_app.tsx](web/pages/_app.tsx)
- [web/public/assets/chatGPT.png](web/public/assets/chatGPT.png)
- [worker/.eslintrc.json](worker/.eslintrc.json)
- [worker/.gitignore](worker/.gitignore)
- [worker/package-lock.json](worker/package-lock.json)
- [worker/package.json](worker/package.json)
- [worker/src/lib/HeliconeProxyRequest/ProxyRequestHandler.ts](worker/src/lib/HeliconeProxyRequest/ProxyRequestHandler.ts)
- [worker/src/lib/RequestWrapper.ts](worker/src/lib/RequestWrapper.ts)
- [worker/src/lib/ResponseBuilder.ts](worker/src/lib/ResponseBuilder.ts)
- [worker/src/lib/util/ReadableInterceptor.ts](worker/src/lib/util/ReadableInterceptor.ts)
- [worker/src/lib/util/cache/cacheSettings.ts](worker/src/lib/util/cache/cacheSettings.ts)

</details>



This document covers the development environment setup, testing strategies, build processes, and quality assurance workflows for the Helicone codebase. It provides guidance for developers working on the Worker proxy, Jawn backend, and Web frontend components.

For deployment and self-hosting instructions, see [Self-Hosting & Deployment](#13). For system architecture details, see [Architecture](#2).

## Development Environment Architecture

The Helicone development environment consists of three main services with distinct tooling and testing approaches.

```mermaid
graph TB
    subgraph "Development Environment"
        WebDev["Web Frontend<br/>Next.js Development"]
        WorkerDev["Worker Development<br/>Cloudflare Workers"]
        JawnDev["Jawn Backend<br/>Express.js"]
    end
    
    subgraph "Testing Infrastructure"
        IntegrationTests["Integration Tests<br/>Python test suite"]
        WorkerTests["Worker Unit Tests<br/>Jest + TypeScript"]
        WebTests["Web Tests<br/>Jest + React Testing"]
    end
    
    subgraph "Build Tools"
        NextBuild["next build"]
        WranglerBuild["wrangler publish"]
        TSCompile["tsc compilation"]
    end
    
    subgraph "Quality Tools"
        ESLint["ESLint<br/>Code Quality"]
        Prettier["Prettier<br/>Code Formatting"]
        TypeScript["TypeScript<br/>Type Safety"]
    end
    
    WebDev --> WebTests
    WorkerDev --> WorkerTests
    WebDev --> NextBuild
    WorkerDev --> WranglerBuild
    JawnDev --> TSCompile
    
    WebDev --> ESLint
    WorkerDev --> ESLint
    WebDev --> TypeScript
    WorkerDev --> TypeScript
    
    IntegrationTests --> WebDev
    IntegrationTests --> WorkerDev
    IntegrationTests --> JawnDev
```

**Sources:** [web/package.json:1-170](), [worker/package.json:1-58](), [tests/python_integration_tests.py:1-636]()

## Development Scripts and Commands

### Web Frontend Development

The Web frontend uses Next.js with multiple development environments and build configurations.

| Command | Purpose | Environment |
|---------|---------|-------------|
| `dev:local` | Local development without Vercel env | Port 3000 |
| `dev` | Development with Vercel environment | Port 3000 |
| `dev:preview` | Preview environment development | Port 3001 |
| `build` | Production build | Static export |
| `test` | Run Jest test suite | Testing |

**Sources:** [web/package.json:8-21]()

### Worker Development

The Worker uses Cloudflare's Wrangler CLI for development and deployment.

| Command | Purpose | Environment |
|---------|---------|-------------|
| `start` | Local development server | `wrangler dev` |
| `deploy` | Deploy to Cloudflare | `wrangler publish` |
| `lint` | TypeScript and ESLint checks | Development |
| `test` | Jest unit tests | Testing |

**Sources:** [worker/package.json:33-38]()

## Testing Strategy

### Integration Testing Framework

Helicone uses a comprehensive Python-based integration testing suite that validates end-to-end functionality across all services.

```mermaid
graph TD
    TestSuite["Python Integration Tests<br/>tests/python_integration_tests.py"]
    
    subgraph "Test Categories"
        Gateway["Gateway API Tests<br/>test_gateway_api"]
        Proxy["Proxy Tests<br/>test_openai_proxy"]
        Security["Security Tests<br/>test_prompt_threat"]
        Vision["Vision Tests<br/>test_gpt_vision_request"]
        Streaming["Streaming Tests<br/>test_openai_proxy_stream"]
    end
    
    subgraph "Test Infrastructure"
        PostgreSQL["PostgreSQL Database<br/>localhost:54322"]
        MinIO["MinIO Storage<br/>localhost:9000"]
        Worker["Worker Proxy<br/>HELICONE_PROXY_URL"]
        Gateway_Svc["Gateway Service<br/>HELICONE_GATEWAY_URL"]
    end
    
    TestSuite --> Gateway
    TestSuite --> Proxy
    TestSuite --> Security
    TestSuite --> Vision
    TestSuite --> Streaming
    
    Gateway --> Gateway_Svc
    Proxy --> Worker
    Security --> Worker
    Vision --> Worker
    Streaming --> Worker
    
    Gateway --> PostgreSQL
    Proxy --> PostgreSQL
    Security --> PostgreSQL
    Vision --> MinIO
    Streaming --> MinIO
```

**Sources:** [tests/python_integration_tests.py:105-148](), [tests/python_integration_tests.py:150-189](), [tests/python_integration_tests.py:347-450]()

### Test Data Flow

Integration tests validate the complete request lifecycle from proxy interception to data storage.

```mermaid
sequenceDiagram
    participant Test as "Integration Test"
    participant Worker as "Worker Proxy"
    participant Provider as "LLM Provider"
    participant DB as "PostgreSQL"
    participant Storage as "MinIO Storage"
    
    Test->>Worker: Send test request with headers
    Note over Test: Helicone-Request-Id: uuid
    Worker->>Provider: Forward request
    Provider->>Worker: Return response
    Worker->>Test: Return response
    Worker->>DB: Log request metadata
    Worker->>Storage: Store request/response bodies
    
    Test->>DB: Query request by ID
    Test->>Storage: Fetch request/response bodies
    Test->>Test: Assert data integrity
```

**Sources:** [tests/python_integration_tests.py:36-56](), [tests/python_integration_tests.py:177-188]()

### Unit Testing Infrastructure

#### Worker Unit Tests

The Worker service uses Jest with TypeScript for unit testing, focusing on request processing and response building.

**Key Test Areas:**
- `RequestWrapper` functionality for request preprocessing
- `ResponseBuilder` for HTTP response construction
- `ProxyRequestHandler` for request routing and error handling

**Sources:** [worker/src/lib/RequestWrapper.ts:1-730](), [worker/src/lib/ResponseBuilder.ts:1-76](), [worker/src/lib/HeliconeProxyRequest/ProxyRequestHandler.ts:1-256]()

#### Web Frontend Tests

The Web frontend uses Jest with React Testing Library for component and integration testing.

**Test Configuration:**
- Test runner: Jest (`"test": "jest"`)
- Component testing for shared utilities like `LoadingAnimation`
- Provider testing for context components in `_app.tsx`

**Sources:** [web/package.json:20](), [web/components/shared/loadingAnimation.tsx:1-47](), [web/pages/_app.tsx:1-150]()

## Code Quality and Linting

### ESLint Configuration

The Worker service uses a comprehensive ESLint setup with TypeScript and Prettier integration.

```json
{
  "extends": [
    "eslint:recommended",
    "@typescript-eslint/recommended", 
    "prettier"
  ],
  "plugins": ["prettier"],
  "rules": {
    "@typescript-eslint/no-unused-vars": ["warn", { "argsIgnorePattern": "^_" }],
    "prettier/prettier": ["error", { "printWidth": 80 }]
  }
}
```

**Sources:** [worker/.eslintrc.json:1-27]()

### Development Dependencies

#### Worker Dependencies
- **Testing:** `jest`, `@types/jest`, `ts-jest` for unit testing
- **Linting:** `eslint`, `@typescript-eslint/eslint-plugin`, `prettier`
- **Development:** `wrangler`, `typescript`, `dotenv`

#### Web Dependencies  
- **Build Tools:** `@next/bundle-analyzer`, `cross-env`
- **Testing:** `jest` (configured but not extensively used)
- **Code Quality:** `eslint-config-next`, `prettier`

**Sources:** [worker/package.json:7-31](), [web/package.json:133-169]()

## Build and Deployment Process

### Development Build Flow

```mermaid
graph LR
    subgraph "Source Code"
        TS["TypeScript Files"]
        React["React Components"]
        Config["Configuration Files"]
    end
    
    subgraph "Build Process"
        TSC["TypeScript Compilation"]
        NextBuild["Next.js Build"]
        WranglerBuild["Wrangler Build"]
    end
    
    subgraph "Quality Checks"
        Lint["ESLint Validation"]
        Type["Type Checking"]
        Format["Prettier Formatting"]
    end
    
    subgraph "Output"
        WebDist["Web Distribution"]
        WorkerBundle["Worker Bundle"]
        Assets["Static Assets"]
    end
    
    TS --> TSC
    React --> NextBuild
    Config --> WranglerBuild
    
    TSC --> Lint
    NextBuild --> Type
    WranglerBuild --> Format
    
    Lint --> WebDist
    Type --> WorkerBundle
    Format --> Assets
```

**Sources:** [web/package.json:13-19](), [worker/package.json:34-37]()

### Environment Management

#### Web Environment Configuration
- **Local Development:** `dev:local` bypasses Vercel environment
- **Vercel Integration:** `dev` pulls environment from Vercel
- **Preview Environment:** `dev:preview` uses preview-specific configuration

#### Worker Environment Configuration
- **Local Development:** Uses `.dev.vars` for local environment variables
- **Production Deployment:** Uses Wrangler secrets management
- **Environment Isolation:** Separate configurations for development and production

**Sources:** [web/package.json:9-12](), [worker/.gitignore:175]()

## Development Workflows

### Request Processing Development

The core request processing workflow involves several key components that developers frequently modify:

```mermaid
graph TD
    Request["Incoming Request"]
    RequestWrapper["RequestWrapper.create()"]
    ProxyHandler["ProxyRequestHandler.handleProxyRequest()"]
    ResponseBuilder["ResponseBuilder.build()"]
    
    subgraph "Request Processing Components"
        AuthValidation["Authentication Validation<br/>RequestWrapper.auth()"]
        HeaderProcessing["Header Processing<br/>HeliconeHeaders"]
        BodyProcessing["Body Processing<br/>RequestWrapper.getText()"]
    end
    
    subgraph "Response Building"
        StatusCheck["Status Validation<br/>ResponseBuilder.build()"]
        HeaderInjection["Header Injection<br/>setHeader()"]
        RateLimit["Rate Limit Headers<br/>addRateLimitHeaders()"]
    end
    
    Request --> RequestWrapper
    RequestWrapper --> AuthValidation
    RequestWrapper --> HeaderProcessing
    RequestWrapper --> BodyProcessing
    
    AuthValidation --> ProxyHandler
    HeaderProcessing --> ProxyHandler
    BodyProcessing --> ProxyHandler
    
    ProxyHandler --> ResponseBuilder
    ResponseBuilder --> StatusCheck
    ResponseBuilder --> HeaderInjection
    ResponseBuilder --> RateLimit
```

**Sources:** [worker/src/lib/RequestWrapper.ts:185-197](), [worker/src/lib/HeliconeProxyRequest/ProxyRequestHandler.ts:102-212](), [worker/src/lib/ResponseBuilder.ts:41-62]()

### Testing Development Workflow

Developers working on new features should follow this testing workflow:

1. **Write Unit Tests:** Create Jest tests for individual components
2. **Integration Test Updates:** Modify Python integration tests for end-to-end validation  
3. **Manual Testing:** Use local development environment for manual verification
4. **CI Validation:** Ensure all automated tests pass before deployment

**Key Testing Functions:**
- `test_gateway_api()` - Tests gateway functionality
- `test_openai_proxy()` - Tests proxy request handling
- `test_prompt_threat()` - Tests security features
- `fetch_from_db()` - Database validation helper
- `fetch_from_minio()` - Storage validation helper

**Sources:** [tests/python_integration_tests.py:105-148](), [tests/python_integration_tests.py:67-86](), [tests/python_integration_tests.py:36-56]()

---


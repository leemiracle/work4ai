<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-gateway · page 3 Configuration Reference · fetched 2026-11-25 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/example.config.ts](deploy/example.config.ts)
- [deploy/test.config.ts](deploy/test.config.ts)
- [deploy/test/index.spec.ts](deploy/test/index.spec.ts)
- [gateway/src/types.ts](gateway/src/types.ts)

</details>



This document provides a comprehensive reference for all configuration options in the Pydantic AI Gateway. Configuration is defined as a TypeScript object conforming to the `Config` type and exported from your configuration file (typically `config.ts` in the `deploy` workspace).

For a tutorial on creating your first configuration, see [Basic Configuration](#2.2). For details on the organizational hierarchy of projects and users, see [Projects and Users](#3.1). For provider-specific configuration details, see [Provider Configuration](#3.3).

**Sources:** [deploy/example.config.ts:1-105](), [gateway/src/types.ts:1-96]()

## Configuration Structure

The gateway configuration is organized as a hierarchical structure with four main sections: projects, providers, routing groups, and API keys. All configuration is type-safe using TypeScript generics to ensure API keys reference valid provider keys.

### Configuration Hierarchy

```mermaid
graph TB
    Config["Config&lt;ProviderKeys&gt;"]
    
    Projects["projects: Record&lt;number, Project&gt;"]
    Providers["providers: Record&lt;ProviderKeys, ProviderProxy&gt;"]
    RoutingGroups["routingGroups: Record&lt;string, RoutingGroupItem[]&gt;"]
    ApiKeys["apiKeys: Record&lt;string, ApiKeyConfig&gt;"]
    
    Project["Project"]
    ProjName["name: string"]
    ProjOtel["otel?: OtelSettings"]
    ProjUsers["users?: Record&lt;number, User&gt;"]
    ProjLimits["spendingLimit*?: number"]
    
    User["User"]
    UserName["name: string"]
    UserLimits["spendingLimit*?: number"]
    
    Provider["ProviderProxy"]
    ProviderID["providerId: ProviderID"]
    BaseUrl["baseUrl: string"]
    InjectCost["injectCost: boolean"]
    Credentials["credentials: string"]
    Profile["profile?: string"]
    DisableKey["disableKey?: boolean"]
    IsBuiltIn["isBuiltIn?: boolean"]
    
    RoutingItem["RoutingGroupItem"]
    ItemKey["key: ProviderKeys"]
    ItemPriority["priority?: number"]
    ItemWeight["weight?: number"]
    
    ApiKey["ApiKeyConfig"]
    KeyId["id: number"]
    KeyProject["project: number"]
    KeyUser["user?: number"]
    KeyProviders["providers: ProviderKeys[]"]
    KeyLimits["spendingLimit*?: number"]
    
    Config --> Projects
    Config --> Providers
    Config --> RoutingGroups
    Config --> ApiKeys
    
    Projects --> Project
    Project --> ProjName
    Project --> ProjOtel
    Project --> ProjUsers
    Project --> ProjLimits
    ProjUsers --> User
    User --> UserName
    User --> UserLimits
    
    Providers --> Provider
    Provider --> ProviderID
    Provider --> BaseUrl
    Provider --> InjectCost
    Provider --> Credentials
    Provider --> Profile
    Provider --> DisableKey
    Provider --> IsBuiltIn
    
    RoutingGroups --> RoutingItem
    RoutingItem --> ItemKey
    RoutingItem --> ItemPriority
    RoutingItem --> ItemWeight
    
    ApiKeys --> ApiKey
    ApiKey --> KeyId
    ApiKey --> KeyProject
    ApiKey --> KeyUser
    ApiKey --> KeyProviders
    ApiKey --> KeyLimits
```

**Sources:** [deploy/example.config.ts:14-105](), [gateway/src/types.ts:11-95]()

## Projects Configuration

Projects are the top-level organizational unit in the gateway. Each project is identified by a numeric ID and contains optional users, OpenTelemetry settings, and spending limits.

### Project Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | `string` | Yes | Human-readable project name |
| `otel` | `OtelSettings` | No | OpenTelemetry configuration for this project |
| `users` | `Record<number, User>` | No | Users belonging to this project |
| `spendingLimitDaily` | `number` | No | Daily spending limit in USD |
| `spendingLimitWeekly` | `number` | No | Weekly spending limit in USD |
| `spendingLimitMonthly` | `number` | No | Monthly spending limit in USD |

### Example Project Configuration

```typescript
projects: {
  1: {
    name: 'default',
    otel: {
      writeToken: 'pylf_...',
    },
    users: {
      2: {
        name: 'Samuel',
        spendingLimitDaily: 1,
        spendingLimitWeekly: 5,
        spendingLimitMonthly: 10,
      },
    },
    spendingLimitDaily: 10,
    spendingLimitWeekly: 50,
    spendingLimitMonthly: 100,
  },
}
```

**Sources:** [deploy/example.config.ts:15-36](), [deploy/test.config.ts:7-21]()

## Users Configuration

Users are defined within projects and can have their own spending limits that are enforced independently of project limits. User IDs must be unique within the configuration but can overlap with project IDs.

### User Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | `string` | Yes | Human-readable user name |
| `spendingLimitDaily` | `number` | No | Daily spending limit in USD |
| `spendingLimitWeekly` | `number` | No | Weekly spending limit in USD |
| `spendingLimitMonthly` | `number` | No | Monthly spending limit in USD |

### Example User Configuration

```typescript
users: {
  2: {
    name: 'testberto',
    spendingLimitWeekly: 2,
  },
}
```

**Sources:** [deploy/example.config.ts:23-30](), [deploy/test.config.ts:12-17]()

## Providers Configuration

Providers define the AI service backends that the gateway can proxy requests to. Each provider is identified by a user-defined key (typically a short string) that is referenced in API key configurations and routing groups.

### Provider Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `providerId` | `ProviderID` | Yes | Provider implementation type (see below) |
| `baseUrl` | `string` | Yes | Base URL for API requests to this provider |
| `injectCost` | `boolean` | Yes | Whether to inject cost estimates from `@pydantic/genai-prices` into responses |
| `credentials` | `string` | Yes | Authentication credentials (API key or service account JSON) |
| `profile` | `string` | No | Profile name for selecting between multiple providers with same `providerId` |
| `disableKey` | `boolean` | No | Whether to disable the API key on provider error (defaults to `true`) |
| `isBuiltIn` | `boolean` | No | Whether the provider is platform-managed vs user-managed |

### Supported Provider IDs

The `providerId` field must be one of the following values:

| Provider ID | Description | Authentication |
|-------------|-------------|----------------|
| `openai` | OpenAI API | API key in `Authorization: Bearer` header |
| `anthropic` | Anthropic Claude API | API key in `x-api-key` header |
| `google-vertex` | Google Vertex AI | Service account JSON with OAuth2 |
| `groq` | Groq API | API key in `Authorization: Bearer` header |
| `bedrock` | AWS Bedrock | AWS bearer token |
| `test` | Test provider for development | N/A |

### Provider Configuration Flow

```mermaid
graph LR
    ConfigFile["config.ts"]
    ProviderDef["providers: { a: {...}, b: {...} }"]
    ProviderProxy["ProviderProxy interface"]
    
    ImplOpenAI["OpenAIProvider"]
    ImplAnthropic["AnthropicProvider"]
    ImplVertex["GoogleVertexProvider"]
    ImplGroq["GroqProvider"]
    ImplBedrock["BedrockProvider"]
    
    ConfigFile --> ProviderDef
    ProviderDef --> ProviderProxy
    
    ProviderProxy -->|"providerId: 'openai'"| ImplOpenAI
    ProviderProxy -->|"providerId: 'anthropic'"| ImplAnthropic
    ProviderProxy -->|"providerId: 'google-vertex'"| ImplVertex
    ProviderProxy -->|"providerId: 'groq'"| ImplGroq
    ProviderProxy -->|"providerId: 'bedrock'"| ImplBedrock
    
    ImplOpenAI --> BaseUrl["baseUrl + credentials"]
    ImplAnthropic --> BaseUrl
    ImplVertex --> BaseUrl
    ImplGroq --> BaseUrl
    ImplBedrock --> BaseUrl
```

### Example Provider Configurations

```typescript
providers: {
  a: {
    providerId: 'openai',
    baseUrl: 'https://api.openai.com/v1',
    injectCost: true,
    credentials: env.OPENAI_API_KEY,
  },
  b: {
    providerId: 'groq',
    baseUrl: 'https://api.groq.com',
    injectCost: true,
    credentials: env.GROQ_API_KEY,
  },
  c: {
    providerId: 'google-vertex',
    baseUrl: 'https://us-central1-aiplatform.googleapis.com',
    injectCost: true,
    credentials: env.GOOGLE_SERVICE_ACCOUNT_KEY,
  },
  d: {
    providerId: 'anthropic',
    baseUrl: 'https://api.anthropic.com',
    injectCost: true,
    credentials: env.ANTHROPIC_API_KEY,
  },
  e: {
    providerId: 'bedrock',
    baseUrl: 'https://bedrock-runtime.us-east-1.amazonaws.com',
    injectCost: true,
    credentials: env.AWS_BEARER_TOKEN_BEDROCK,
  },
}
```

**Sources:** [deploy/example.config.ts:39-69](), [deploy/test.config.ts:24-62](), [gateway/src/types.ts:41-81]()

## Routing Groups Configuration

Routing groups enable sophisticated load balancing and failover strategies by grouping multiple providers with priority and weight settings. When a request uses a routing group, the gateway selects providers based on priority (higher values tried first) and weight (for load balancing within the same priority level).

### Routing Group Item Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `key` | `ProviderKeys` | Yes | Reference to a provider key |
| `priority` | `number` | No | Provider priority (higher = tried first; defaults to negative index) |
| `weight` | `number` | No | Load balancing weight (defaults to 1) |

### Routing Selection Logic

```mermaid
graph TD
    Request["API Request with routing group"]
    
    SortPriority["Sort providers by priority<br/>(descending)"]
    GroupPriority["Group providers by priority level"]
    
    HighPriority["Priority: 10"]
    MedPriority["Priority: 5"]
    LowPriority["Priority: 0 (default)"]
    
    WeightedSelect["Weighted random selection<br/>within priority group"]
    TryProvider["Try provider"]
    
    Success["Success<br/>Return response"]
    Retryable["Retryable error<br/>(429, 5xx)"]
    NonRetryable["Non-retryable error<br/>Return error"]
    
    NextPriority["Try next priority group"]
    AllFailed["All providers failed"]
    
    Request --> SortPriority
    SortPriority --> GroupPriority
    GroupPriority --> HighPriority
    GroupPriority --> MedPriority
    GroupPriority --> LowPriority
    
    HighPriority --> WeightedSelect
    WeightedSelect --> TryProvider
    
    TryProvider --> Success
    TryProvider --> Retryable
    TryProvider --> NonRetryable
    
    Retryable --> NextPriority
    NextPriority --> MedPriority
    MedPriority --> WeightedSelect
    
    Retryable --> NextPriority
    NextPriority --> LowPriority
    LowPriority --> WeightedSelect
    
    Retryable --> AllFailed
```

### Example Routing Group Configurations

```typescript
routingGroups: {
  // Priority-based failover: try OpenAI first, fall back to Groq
  'openai-with-fallback': [
    { key: 'a', priority: 10, weight: 1 },
    { key: 'b', priority: 5, weight: 1 },
  ],
  
  // Weighted load balancing: OpenAI gets 3x traffic vs Groq
  'balanced-llm': [
    { key: 'a', weight: 3 },
    { key: 'b', weight: 1 },
  ],
  
  // Simple routing group (backward compatible)
  'all-providers': [
    { key: 'a' },
    { key: 'b' },
    { key: 'c' },
    { key: 'd' },
  ],
}
```

**Sources:** [deploy/example.config.ts:71-86](), [gateway/src/types.ts:34-37]()

## API Keys Configuration

API keys are the authentication tokens that clients use to access the gateway. Each key must reference a project, can optionally reference a user, specifies which providers it can access, and can have its own spending limits.

### API Key Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | `number` | Yes | Unique numeric identifier for this key |
| `project` | `number` | Yes | Project ID this key belongs to |
| `user` | `number` | No | User ID this key is associated with |
| `providers` | `ProviderKeys[]` or `'__all__'` | Yes | Provider keys this key can access, or `'__all__'` for all providers |
| `spendingLimitDaily` | `number` | No | Daily spending limit in USD |
| `spendingLimitWeekly` | `number` | No | Weekly spending limit in USD |
| `spendingLimitMonthly` | `number` | No | Monthly spending limit in USD |
| `spendingLimitTotal` | `number` | No | Total lifetime spending limit in USD (key-level only) |

### API Key to Provider Mapping

```mermaid
graph TB
    ApiKey["API Key: healthy-key"]
    ApiKeyConfig["ApiKeyConfig"]
    
    KeyId["id: 3"]
    KeyProject["project: 1"]
    KeyUser["user: 2"]
    KeyProviders["providers: ['openai', 'groq']"]
    KeyLimits["spendingLimit*: $$"]
    
    Project1["Project 1: default"]
    User2["User 2: Samuel"]
    
    ProviderA["Provider 'openai'<br/>OpenAIProvider"]
    ProviderB["Provider 'groq'<br/>GroqProvider"]
    
    ApiKeyInfo["ApiKeyInfo (runtime)"]
    RuntimeProviders["providers: ProviderProxy[]"]
    RuntimeRouting["routingGroups: Record"]
    
    ApiKey --> ApiKeyConfig
    ApiKeyConfig --> KeyId
    ApiKeyConfig --> KeyProject
    ApiKeyConfig --> KeyUser
    ApiKeyConfig --> KeyProviders
    ApiKeyConfig --> KeyLimits
    
    KeyProject --> Project1
    KeyUser --> User2
    
    KeyProviders --> ProviderA
    KeyProviders --> ProviderB
    
    ApiKeyConfig -->|"Resolved at runtime"| ApiKeyInfo
    ApiKeyInfo --> RuntimeProviders
    ApiKeyInfo --> RuntimeRouting
    
    RuntimeProviders --> ProviderA
    RuntimeProviders --> ProviderB
```

### Spending Limits Hierarchy

API keys inherit and can override spending limits from their associated user and project. All limits are checked independently and the request is denied if any limit is exceeded.

| Scope | Time Periods | Notes |
|-------|--------------|-------|
| Key | Daily, Weekly, Monthly, **Total** | Total limit is unique to keys (useful for temporary keys) |
| User | Daily, Weekly, Monthly | Applied to all keys for that user |
| Project | Daily, Weekly, Monthly | Applied to all keys in that project |

### Example API Key Configurations

```typescript
apiKeys: {
  'healthy-key': {
    id: 3,
    project: 1,
    user: 2,
    providers: ['openai', 'groq', 'anthropic'],
    spendingLimitMonthly: 3,
    spendingLimitTotal: 4,
  },
  'low-limit-key': {
    id: 4,
    project: 1,
    providers: '__all__',
    spendingLimitDaily: 0.01,
  },
  'REPLACE ME! run `npm run generate-api-key` and copy the output here': {
    id: 5,
    project: 1,
    user: 2,
    providers: ['a', 'b'],
    spendingLimitDaily: 1,
    spendingLimitWeekly: 5,
    spendingLimitMonthly: 10,
    spendingLimitTotal: 11,
  },
}
```

**Sources:** [deploy/example.config.ts:88-104](), [deploy/test.config.ts:64-76](), [gateway/src/types.ts:11-39]()

## OpenTelemetry Settings

Projects can configure OpenTelemetry settings to export traces and metrics to an observability backend like Pydantic Logfire.

### OtelSettings Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `writeToken` | `string` | Yes | Write token for the OTel backend (e.g., from logfire.pydantic.dev) |
| `baseUrl` | `string` | No | Base URL for OTel data export (defaults to URL derived from write token) |
| `exporterProtocol` | `'http/protobuf'` or `'http/json'` | No | Protocol for exporting OTel data (defaults to `'http/protobuf'`) |

### Example OTel Configuration

```typescript
otel: {
  writeToken: 'pylf_...',
  baseUrl: 'https://logfire.pydantic.dev',
  exporterProtocol: 'http/json',
}
```

**Sources:** [gateway/src/types.ts:83-95](), [deploy/example.config.ts:18-21](), [deploy/test.config.ts:10]()

## Key Status Types

The `KeyStatus` type enum represents the various states an API key can be in. This status is tracked in the D1 database `keyStatus` table and affects whether requests using that key are allowed.

### KeyStatus Values

| Status | Description | Effect |
|--------|-------------|--------|
| `active` | Key is functioning normally | Requests allowed |
| `expired` | Key has expired | Requests denied |
| `limit-exceeded` | Key has exceeded spending limits | Requests denied |
| `disabled` | Key manually disabled by user | Requests denied |
| `blocked` | Key blocked due to uncalculable cost response | Requests denied |

### Key Status State Machine

```mermaid
stateDiagram-v2
    [*] --> active: Key created
    
    active --> expired: Expiration date reached
    active --> limit_exceeded: Spending limit exceeded
    active --> disabled: Manually disabled
    active --> blocked: Cost calculation error
    
    expired --> active: Expiration extended
    limit_exceeded --> active: Limit increased or time period reset
    disabled --> active: Manually re-enabled
    blocked --> active: Manually cleared
    
    expired --> [*]
    limit_exceeded --> [*]
    disabled --> [*]
    blocked --> [*]
```

**Sources:** [gateway/src/types.ts:3-8]()

## Type-Safe Configuration

The configuration uses TypeScript generics to ensure type safety between provider keys and API key provider references:

```typescript
type ProviderKeys = 'openai' | 'groq' | 'anthropic' | 'bedrock'

export const config: Config<ProviderKeys> = {
  providers: {
    openai: { /* ... */ },
    groq: { /* ... */ },
  },
  apiKeys: {
    'my-key': {
      // TypeScript ensures these are valid provider keys
      providers: ['openai', 'groq'],
    },
  },
}
```

This type safety prevents typos and ensures that API keys only reference providers that are actually defined in the configuration.

**Sources:** [deploy/example.config.ts:5-14](), [deploy/test.config.ts:4-6]()

---


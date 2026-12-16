<!-- source: DeepWiki mcp.deepwiki.com · repo songquanpeng/one-api · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [common/config/config.go](common/config/config.go)
- [common/database.go](common/database.go)
- [common/env/helper.go](common/env/helper.go)
- [common/init.go](common/init.go)
- [common/utils.go](common/utils.go)
- [main.go](main.go)
- [middleware/logger.go](middleware/logger.go)
- [middleware/utils.go](middleware/utils.go)
- [model/main.go](model/main.go)

</details>



This document provides a comprehensive overview of the architecture of One API, explaining its major components and how they interact with each other. This page focuses on the system's internal structure and the relationships between components. For information about deployment options, see [Deployment](#6).

## 1. Overview

One API is a unified API gateway that allows applications to access multiple large language models (LLMs) through a standardized OpenAI-compatible interface. It serves as a middleware between client applications and various AI providers, handling authentication, request routing, load balancing, quota management, and billing.

```mermaid
graph TD
    subgraph "Client Layer"
        Client["Client Applications"]
        WebUI["Web UI"]
    end

    subgraph "API Layer"
        APIServer["HTTP Server (Gin)"]
        Middleware["Middleware Layer"]
        Router["Router"]
    end

    subgraph "Core Components"
        Auth["Authentication System"]
        Relay["Relay System"]
        Channel["Channel Management"]
        Model["Model Management"]
        Quota["Quota & Billing"]
        Logger["Logging System"]
    end

    subgraph "Storage Layer"
        DB[(Database: "DB")]
        Redis[(Redis Cache)]
        OptionMap["Option Map Cache"]
        ChannelCache["Channel Cache"]
    end

    subgraph "External Services"
        LLMProviders["AI Model Providers"]
    end

    Client -- "HTTP Requests" --> APIServer
    WebUI -- "UI Requests" --> APIServer

    APIServer --> Middleware --> Router
    Router --> Auth
    Router --> Relay

    Auth --> DB
    Auth -.-> Redis

    Relay --> Channel --> Model
    Channel --> LLMProviders
    Relay --> Logger
    Relay --> Quota

    Channel --> DB
    Channel -.-> ChannelCache
    Model --> DB
    Quota --> DB
    Logger --> DB

    OptionMap <--> DB
    ChannelCache <--> DB
    Redis <--> DB
```

One API is designed with flexibility in mind, supporting:

- Multiple AI model providers through a pluggable channel system
- Different database backends (SQLite, MySQL, PostgreSQL)
- Optional Redis caching for improved performance
- Multi-node deployment with master/slave configuration

Sources: [main.go:29-124](), [model/main.go:21-237](), [common/config/config.go:15-166]()

## 2. Core Components

### 2.1 Database and Storage Architecture

One API uses a layered storage approach, combining database persistence with optional in-memory caching.

```mermaid
graph TD
    subgraph "Database Layer"
        DB[(Main Database)]
        LogDB[(Log Database)]
    end

    subgraph "Cache Layer"
        Redis[(Redis Cache)]
        MemCache["Memory Cache"]
        OptionMap["Option Map"]
        ChannelCache["Channel Cache"]
        BatchUpdater["Batch Updater"]
    end

    subgraph "Models"
        User["User Model"]
        Token["Token Model"]
        Channel["Channel Model"]
        Ability["Ability Model"]
        Log["Log Model"]
        Option["Option Model"]
        Redemption["Redemption Model"]
    end

    DB --> User
    DB --> Token
    DB --> Channel
    DB --> Ability
    DB --> Option
    DB --> Redemption
    
    LogDB --> Log
    
    MemCache --> OptionMap
    MemCache --> ChannelCache
    
    BatchUpdater --> DB
    
    User -.-> Redis
    Token -.-> Redis
    Channel -.-> Redis
```

#### 2.1.1 Database Support

One API supports three database types:
- SQLite (default for simplicity)
- MySQL (recommended for production)
- PostgreSQL (experimental support)

The system automatically determines which database to use based on the `SQL_DSN` environment variable. Table migrations are handled automatically when the application starts.

#### 2.1.2 Models and Tables

The main database tables include:
- `users`: User accounts and roles
- `tokens`: API tokens used for authentication
- `channels`: Connections to AI provider APIs
- `abilities`: Maps which channel supports which models
- `options`: System configuration options
- `redemptions`: Redemption codes for adding quota
- `logs`: API request logs (can be in a separate database)

#### 2.1.3 Caching Layer

One API implements multiple caching mechanisms:

- **Redis Cache**: Optional external Redis for distributed deployments
- **Memory Cache**: In-process caching for options and channels
- **Batch Updater**: Groups database updates to reduce load

These caching mechanisms improve performance and reduce database load, especially in high-traffic deployments.

Sources: [model/main.go:21-237](), [main.go:29-124](), [common/database.go:1-13]()

### 2.2 Configuration System

The configuration system in One API combines multiple sources to determine runtime behavior.

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        EnvVars["Environment Variables"]
        CmdArgs["Command Line Arguments"]
        DBOptions["Database Options"]
        DefaultValues["Default Values"]
    end

    subgraph "Configuration Manager"
        InitConfig["Initialization"]
        OptionMap["Option Map"]
        SyncOptions["Option Synchronization"]
    end

    subgraph "Configuration Consumers"
        RelayConfig["Relay System Configuration"]
        AuthConfig["Authentication Configuration"]
        DBConfig["Database Configuration"]
        UIConfig["UI Configuration"]
    end

    EnvVars --> InitConfig
    CmdArgs --> InitConfig
    DefaultValues --> InitConfig
    
    InitConfig --> OptionMap
    DBOptions --> OptionMap
    
    OptionMap --> SyncOptions
    SyncOptions -.-> OptionMap
    
    OptionMap --> RelayConfig
    OptionMap --> AuthConfig
    OptionMap --> DBConfig
    OptionMap --> UIConfig
```

#### 2.2.1 Configuration Sources

One API supports configuration from multiple sources, with the following precedence:

1. Environment variables
2. Command line arguments
3. Database-stored options
4. Default values

#### 2.2.2 Key Configuration Categories

- **System Settings**: Name, logo, footer, etc.
- **Authentication**: Login methods, registration settings
- **Database**: Connection settings, pooling parameters
- **Caching**: Redis connection, memory cache options
- **Performance**: Rate limits, batch update intervals
- **Security**: Session secrets, tokens
- **Integration**: External service credentials

#### 2.2.3 Dynamic Configuration

One API supports runtime configuration changes through:

- The `OptionMap` which caches configuration in memory
- Periodic synchronization from database (controlled by `SYNC_FREQUENCY`)

This allows configuration changes to be applied without restarting the service.

Sources: [common/config/config.go:15-166](), [main.go:63-78]()

### 2.3 Authentication and Authorization System

The authentication system manages user accounts, API tokens, and permission checking.

```mermaid
flowchart TD
    subgraph "Authentication Methods"
        UserPass["Username/Password"]
        APIToken["API Token"]
        OAuth["OAuth (GitHub, WeChat)"]
        OIDC["OpenID Connect"]
    end

    subgraph "User Management"
        UserModel["User Model"]
        RoleSystem["Role System"]
        QuotaSystem["Quota System"]
    end

    subgraph "Token Management"
        TokenModel["Token Model"]
        TokenCache["Token Cache"]
        TokenQuota["Token Quota"]
    end

    subgraph "Authorization Middleware"
        AuthMiddleware["Authentication Middleware"]
        RoleMiddleware["Role Middleware"]
        RateLimiter["Rate Limiter"]
    end

    UserPass --> UserModel
    APIToken --> TokenModel
    OAuth --> UserModel
    OIDC --> UserModel
    
    UserModel --> RoleSystem
    UserModel --> QuotaSystem
    
    TokenModel --> TokenCache
    TokenModel --> TokenQuota
    
    UserModel --> AuthMiddleware
    TokenModel --> AuthMiddleware
    RoleSystem --> RoleMiddleware
    
    AuthMiddleware --> RateLimiter
```

#### 2.3.1 Authentication Methods

One API supports multiple authentication methods:

- **Username/Password**: Traditional login for web UI access
- **API Tokens**: Used for programmatic API access
- **OAuth Providers**: GitHub, WeChat (requires external server)
- **OpenID Connect**: Generic OIDC support
- **Email Verification**: Optional verification process

#### 2.3.2 User and Role System

Users in One API have different permission levels:

- **Common Users**: Regular users with personal tokens and quota
- **Administrator**: Can manage users and system settings
- **Root User**: Has full system access
  
The system creates a default root user on first startup with username `root` and password `123456`.

#### 2.3.3 Token System

Tokens are used for API authentication and have several features:

- **Expiration**: Tokens can have expiration times
- **Quota Limits**: Each token can have usage quotas
- **IP Restrictions**: Tokens can be limited to specific IP ranges
- **Model Restrictions**: Tokens can be limited to specific models

Tokens can be cached for performance in Redis or memory.

Sources: [main.go:108-112](), [model/main.go:24-65](), [middleware/utils.go:12-60]()

### 2.4 Relay System

The relay system is the core component that handles API requests and forwards them to the appropriate AI provider.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Middleware as "API Middleware"
    participant Relay as "Relay Controller"
    participant Channel as "Channel Manager"
    participant Adaptor as "Model Adaptor"
    participant Provider as "AI Provider"
    participant Logger as "Logger"
    participant Billing as "Billing System"

    Client->>+Middleware: API Request
    Middleware->>Middleware: Authenticate Token
    Middleware->>Middleware: Extract Model Info
    
    alt Specific Channel Requested
        Middleware->>Channel: Get Channel by ID
    else Load Balancing
        Middleware->>Channel: Get Random Available Channel
    end
    
    Middleware->>+Relay: Forward Request with Channel
    
    Relay->>Relay: Determine Request Type
    Relay->>Billing: Pre-consume Quota
    
    Relay->>+Adaptor: Convert Request Format
    Adaptor->>+Provider: Forward to Provider API
    Provider->>-Adaptor: Response
    Adaptor->>-Relay: Convert Response Format
    
    Relay->>Billing: Calculate Final Quota
    Relay->>Logger: Log Request & Usage
    
    alt Success
        Relay->>-Middleware: Return Response
        Middleware->>-Client: Return Response
    else Error
        Relay->>Relay: Handle Error
        
        alt Should Retry
            Relay->>Channel: Get Alternative Channel
            Relay->>Adaptor: Retry with New Channel
        else No More Retries
            Relay->>-Middleware: Return Error
            Middleware->>-Client: Return Error
        end
    end
```

#### 2.4.1 Request Flow

1. Client sends request to the API endpoint
2. Middleware authenticates the token and extracts model information
3. System selects an appropriate channel (specific or load-balanced)
4. Request is converted to the format expected by the provider
5. Pre-consumption of quota is calculated and reserved
6. Request is forwarded to the AI provider
7. Response is processed and returned to the client
8. Final quota consumption is calculated and logged

#### 2.4.2 Channel Selection

Channels can be selected in two ways:

- **Explicit Selection**: Client specifies a channel ID in the token
- **Load Balancing**: System automatically selects an available channel

When load balancing, the system considers:
- Channel status (enabled/disabled)
- Channel group compatibility with user group
- Model support
- Channel priority and balance

#### 2.4.3 Retry Mechanism

The relay system supports automatic retries when a request fails:

1. If a channel returns an error, the system can attempt the request on another channel
2. The number of retries is configurable via the `RetryTimes` setting
3. Pre-consumed quota is returned if the request ultimately fails

Sources: [README.md:338-346]()

### 2.5 Channel and Model Management

Channel and model management handles connections to different AI providers and mapping of models.

```mermaid
graph TD
    subgraph "Channel Management"
        ChannelController["Channel Controller"]
        ChannelModel["Channel Model"]
        ChannelCache["Channel Cache"]
        ChannelTester["Channel Tester"]
        ChannelMonitor["Channel Monitor"]
    end

    subgraph "Model Management"
        ModelRegistry["Model Registry"]
        ModelMapping["Model Mapping"]
        AbilityModel["Ability Model"]
    end

    subgraph "Provider Adaptors"
        OpenAIAdaptor["OpenAI Adaptor"]
        AzureAdaptor["Azure Adaptor"]
        AnthropicAdaptor["Anthropic Adaptor"]
        GoogleAdaptor["Google Adaptor"]
        OtherAdaptors["Other Adaptors"]
    end

    ChannelController --> ChannelModel
    ChannelModel --> ChannelCache
    ChannelTester --> ChannelModel
    ChannelMonitor --> ChannelModel
    
    ChannelModel --> AbilityModel
    ModelRegistry --> ModelMapping
    AbilityModel --> ModelMapping
    
    ModelMapping --> OpenAIAdaptor
    ModelMapping --> AzureAdaptor
    ModelMapping --> AnthropicAdaptor
    ModelMapping --> GoogleAdaptor
    ModelMapping --> OtherAdaptors
    
    ChannelModel --> OpenAIAdaptor
    ChannelModel --> AzureAdaptor
    ChannelModel --> AnthropicAdaptor
    ChannelModel --> GoogleAdaptor
    ChannelModel --> OtherAdaptors
```

#### 2.5.1 Channel System

Channels represent connections to AI provider APIs:

- **Base URL**: The API endpoint of the provider
- **API Key**: Authentication credentials for the provider
- **Type**: Provider type (OpenAI, Azure, Anthropic, etc.)
- **Models**: Supported models through the ability system
- **Group**: Channel group for access control
- **Priority**: Used in load balancing
- **Weight**: Used in load balancing
- **Status**: Enabled/disabled status

#### 2.5.2 Model System

Models are managed through several components:

- **Model Registry**: Defines known models and their parameters
- **Ability Model**: Maps which channel supports which models
- **Model Mapping**: Allows redirection of model requests (e.g., aliasing)

#### 2.5.3 Channel Monitoring

Channels are monitored for health and availability:

- **Automatic Testing**: Periodically tests channels and disables problematic ones
- **Balance Updates**: Updates remaining balance information from providers
- **Metric Monitoring**: Tracks success/failure rates to detect issues

Sources: [main.go:84-96]()

### 2.6 Billing and Quota System

The billing system tracks usage and manages quotas for users and tokens.

```mermaid
flowchart TD
    subgraph "Billing Components"
        BillingController["Billing Controller"]
        QuotaController["Quota Controller"]
        RedemptionController["Redemption Controller"]
    end

    subgraph "Billing Factors"
        ModelRatio["Model Ratio"]
        GroupRatio["Group Ratio"]
        CompletionRatio["Completion Ratio"]
    end

    subgraph "Quota Management"
        UserQuota["User Quota"]
        TokenQuota["Token Quota"]
        QuotaConsumption["Quota Consumption"]
        RedemptionCodes["Redemption Codes"]
    end

    subgraph "Logging"
        UsageLog["Usage Logs"]
        QuotaLog["Quota Logs"]
    end

    BillingController --> ModelRatio
    BillingController --> GroupRatio
    BillingController --> CompletionRatio
    
    QuotaController --> UserQuota
    QuotaController --> TokenQuota
    RedemptionController --> RedemptionCodes
    
    ModelRatio --> QuotaConsumption
    GroupRatio --> QuotaConsumption
    CompletionRatio --> QuotaConsumption
    
    QuotaConsumption --> UserQuota
    QuotaConsumption --> TokenQuota
    RedemptionCodes --> UserQuota
    
    QuotaConsumption --> UsageLog
    BillingController --> QuotaLog
```

#### 2.6.1 Quota Calculation

Quota is calculated based on several factors:

- **Model Ratio**: Different models have different costs
- **Group Ratio**: User groups can have different pricing
- **Completion Ratio**: Input and output tokens may have different costs
- **Token Count**: Number of tokens in the request and response

The formula is:
```
Quota = GroupRatio * ModelRatio * (InputTokens + OutputTokens * CompletionRatio)
```

#### 2.6.2 Quota Management

Quota is managed at multiple levels:

- **User Quota**: Overall quota available to a user
- **Token Quota**: Quota allocated to a specific token
- **Pre-consumption**: Estimated quota is reserved before the request
- **Post-consumption**: Accurate quota is calculated after the response

#### 2.6.3 Redemption System

Users can add quota through:

- **Redemption Codes**: One-time codes that add quota
- **Invitations**: Bonuses for inviting new users
- **Admin Adjustments**: Manual adjustments by administrators

Sources: [common/utils.go:8-14](), [README.md:437-445]()

## 3. Request Flow

To provide a clear understanding of how requests flow through the system, let's trace a typical API request from start to finish.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant APIServer as "API Server"
    participant AuthMiddleware as "Auth Middleware"
    participant RelayMiddleware as "Relay Middleware"
    participant ChannelManager as "Channel Manager"
    participant RelayController as "Relay Controller"
    participant ModelAdaptor as "Model Adaptor"
    participant Provider as "AI Provider"
    participant Logger as "Logger"
    participant Billing as "Billing System"
    participant DB as "Database"

    Client->>+APIServer: POST /v1/chat/completions
    APIServer->>+AuthMiddleware: Validate Request
    
    AuthMiddleware->>DB: Validate Token
    DB-->>AuthMiddleware: Token Valid
    
    AuthMiddleware->>+RelayMiddleware: Process Request
    RelayMiddleware->>RelayMiddleware: Parse Model Name
    
    alt Token Specifies Channel
        RelayMiddleware->>ChannelManager: Get Channel by ID
    else Load Balanced
        RelayMiddleware->>ChannelManager: Get Available Channel
        ChannelManager->>DB: Query Enabled Channels
        DB-->>ChannelManager: Channel List
        ChannelManager->>ChannelManager: Select Based on Priority/Weight
    end
    
    ChannelManager-->>RelayMiddleware: Selected Channel
    
    RelayMiddleware->>+RelayController: Relay Request
    RelayController->>Billing: Pre-consume Quota
    Billing->>DB: Record Pre-consumption
    
    RelayController->>+ModelAdaptor: Adapt Request
    ModelAdaptor->>+Provider: Forward to Provider
    
    Provider->>-ModelAdaptor: Response
    ModelAdaptor->>-RelayController: Adapted Response
    
    RelayController->>Billing: Calculate Final Usage
    Billing->>DB: Update Quota
    
    RelayController->>Logger: Log Request Details
    Logger->>DB: Store Log Entry
    
    RelayController->>-RelayMiddleware: Return Response
    RelayMiddleware->>-AuthMiddleware: Pass Response
    AuthMiddleware->>-APIServer: Pass Response
    APIServer->>-Client: Return API Response
```

### 3.1 Initial Request Processing

1. Client sends a request to One API's endpoint (e.g., `/v1/chat/completions`)
2. The API server receives the request and passes it to the middleware chain
3. The request ID middleware assigns a unique ID for tracking and logging
4. The authentication middleware validates the token:
   - Checks if the token exists and is enabled
   - Verifies IP restrictions if configured
   - Confirms the token has sufficient quota
   - Validates model access permissions

### 3.2 Channel Selection and Request Relay

1. The relay middleware parses the model from the request
2. If the token includes a channel ID, that specific channel is selected
3. Otherwise, load balancing selects an appropriate channel:
   - Filters channels by status, group, and model support
   - Applies priority and weight-based selection
4. The relay controller prepares to forward the request:
   - Calculates and pre-consumes quota
   - Determines the request type (text, image, audio)
   - Selects the appropriate adaptor for the provider type

### 3.3 Provider Communication and Response Handling

1. The model adaptor converts the request to the provider-specific format
2. The request is forwarded to the AI provider's API
3. Upon receiving a response:
   - In stream mode, chunks are processed individually
   - In non-stream mode, the complete response is processed
4. The adaptor converts the response back to standard OpenAI format
5. Final quota is calculated based on actual token usage
6. Request details are logged for billing and monitoring

### 3.4 Error Handling and Retry Logic

If the provider returns an error:
1. The system evaluates if the error is retryable (e.g., rate limits, temporary failures)
2. If retries are configured, another channel is selected and the request is retried
3. Pre-consumed quota is returned if the request fails completely
4. Error details are logged for monitoring

Sources: [README.md:325-346](), [middleware/utils.go:12-60]()

## 4. Deployment Architectures

One API supports different deployment models to accommodate various use cases, from simple setups to high-availability production environments.

### 4.1 Single-Node Deployment

```mermaid
graph TD
    Client["Client Applications"] -->|"API Requests"| OneAPI["One API Server"]
    OneAPI -->|"Built-in SQLite"| SQLite[(SQLite DB)]
    OneAPI -->|"API Requests"| Providers["AI Providers"]
```

Single-node deployment is the simplest configuration:
- All components run on a single server
- Uses SQLite as the default database
- Suitable for personal use or low-traffic scenarios
- Minimal configuration required

### 4.2 Multi-Node Deployment

```mermaid
graph TD
    LB["Load Balancer"] --> Master["Master Node"]
    LB --> Slave1["Slave Node 1"]
    LB --> Slave2["Slave Node 2"]
    
    Master -->|"Read/Write"| MySQL[(MySQL Database)]
    Slave1 -->|"Read Only"| MySQL
    Slave2 -->|"Read Only"| MySQL
    
    Master -->|"Frontend Redirect"| Slave1
    Master -->|"Frontend Redirect"| Slave2
    
    Master --> Redis1[(Redis Cache 1)]
    Slave1 --> Redis2[(Redis Cache 2)]
    Slave2 --> Redis3[(Redis Cache 3)]
    
    Master --> AIProviders["AI Providers"]
    Slave1 --> AIProviders
    Slave2 --> AIProviders
```

Multi-node deployment provides higher availability and scalability:
- Master node handles database writes and admin interface
- Slave nodes focus on API request handling
- Shared MySQL database for persistence
- Local Redis instances for caching
- Load balancer distributes traffic

Key configuration requirements:
- All nodes must use the same `SESSION_SECRET`
- All nodes must connect to the same MySQL/PostgreSQL database
- Slave nodes must set `NODE_TYPE=slave`
- Setting `SYNC_FREQUENCY` ensures nodes stay in sync
- Optional `FRONTEND_BASE_URL` redirects UI requests to master

### 4.3 Caching Strategies

One API offers several caching mechanisms to optimize performance:

```mermaid
flowchart TD
    subgraph "Caching Types"
        MemoryCache["Memory Cache"]
        RedisCache["Redis Cache"]
        DBCache["Database Connection Pool"]
    end
    
    subgraph "Cached Data"
        OptionCache["System Options"]
        ChannelCache["Channel Configurations"]
        TokenCache["Token Information"]
        QuotaCache["Quota Information"]
    end
    
    subgraph "Cache Synchronization"
        SyncProcess["Sync Process"]
        BatchUpdater["Batch Updater"]
    end
    
    MemoryCache --> OptionCache
    MemoryCache --> ChannelCache
    RedisCache --> TokenCache
    RedisCache --> QuotaCache
    
    SyncProcess -->|"Periodic Updates"| OptionCache
    SyncProcess -->|"Periodic Updates"| ChannelCache
    BatchUpdater -->|"Aggregated Updates"| DBCache
```

Caching options include:
- **Memory Cache**: In-process caching for options and channels
- **Redis Cache**: Distributed caching for tokens and session data
- **Database Connection Pool**: Optimized database connections
- **Batch Updates**: Aggregates database writes to reduce load

The caching strategy can be configured based on deployment needs:
- Single-node deployments may use only memory cache
- Multi-node deployments benefit from Redis for shared state
- High-traffic deployments should use both Redis and batch updates

Sources: [README.md:228-233](), [main.go:66-90]()

## 5. Summary

One API's architecture is designed to provide a unified interface to multiple AI providers while maintaining scalability, reliability, and flexibility. Its key architectural strengths include:

1. **Modular Design**: Core components are decoupled and can be extended independently
2. **Pluggable Providers**: New AI providers can be added through the channel and adaptor system
3. **Flexible Storage**: Support for different database backends and caching strategies
4. **Scalable Deployment**: Options from single-node to distributed multi-node setups
5. **Comprehensive Monitoring**: Logging and tracking of all API usage and system status

The system's architecture allows it to serve use cases ranging from individual developers testing multiple AI models to organizations managing API access for many users with different needs and permissions.

Sources: [README.md:69-124]()

---


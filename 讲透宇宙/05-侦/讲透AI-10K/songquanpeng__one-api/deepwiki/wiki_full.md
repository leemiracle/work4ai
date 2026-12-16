# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)

</details>



One API is a unified API gateway that enables standardized access to multiple large language models (LLMs) through a consistent OpenAI API-compatible interface. This system allows users to seamlessly connect to various AI providers while managing authentication, quotas, billing, and load balancing through a centralized platform.

For detailed information about deployment configurations, see [System Architecture](#2). For usage instructions and API specifics, see [Core Functionality](#3).

## System Purpose

One API addresses several challenges in working with multiple AI providers:

1. **API Standardization**: Convert between the standardized OpenAI API format and various provider-specific formats
2. **Centralized Management**: Manage users, tokens, quotas, and channel configurations from a single dashboard
3. **Resource Optimization**: Enable load balancing and fallback mechanisms across different AI providers
4. **Cost Control**: Track and manage usage across users and providers with comprehensive billing features

## Supported AI Providers

One API supports a wide range of AI providers, including:

| Provider Category | Supported Services |
|-------------------|-------------------|
| OpenAI Compatible | OpenAI, Azure OpenAI |
| Anthropic | Claude, AWS Claude |
| Google | PaLM2, Gemini |
| Chinese Providers | Baidu Wenxin, Alibaba Tongyi Qianwen, Zhipu ChatGLM, etc. |
| Others | Mistral, Groq, Ollama, Cohere, DeepSeek, etc. |

Sources: [README.md:69-97]()

## High-Level Architecture

The system consists of several interconnected components that work together to provide a unified API experience:

```mermaid
flowchart TD
    subgraph "Client Layer"
        Client["Client Applications"]
        WebUI["Web Administration UI"]
    end
    
    subgraph "API Gateway Layer"
        Auth["Authentication System"]
        Relay["Relay System"]
        Distributor["Request Distributor"]
    end
    
    subgraph "Resource Management Layer"
        Channel["Channel Management"]
        Model["Model Management"]
        Token["Token Management"]
        User["User Management"]
        Quota["Quota System"]
    end
    
    subgraph "External Services Layer"
        OpenAI["OpenAI API"]
        Azure["Azure OpenAI"]
        Anthropic["Anthropic Claude"]
        Google["Google Models"]
        Other["Other AI Providers"]
    end
    
    Client -->|"API Requests"| Auth
    WebUI -->|"Admin Controls"| Auth
    
    Auth -->|"Authenticated Requests"| Relay
    Relay -->|"Distribute Requests"| Distributor
    Distributor -->|"Select Channel"| Channel
    
    Channel -->|"Map Models"| Model
    Channel -->|"Forward Request"| OpenAI
    Channel -->|"Forward Request"| Azure
    Channel -->|"Forward Request"| Anthropic
    Channel -->|"Forward Request"| Google
    Channel -->|"Forward Request"| Other
    
    Relay -->|"Consume Quota"| Quota
    Relay -->|"Validate Token"| Token
    Auth -->|"Authorize User"| User
```

Sources: [README.md:69-125]()

## Key Components

### Relay System
The core of One API is the relay system, which receives requests in the OpenAI API format, distributes them to appropriate channels, adapts the requests for specific providers, and handles responses and errors.

### Channel Management
Channels represent connections to specific AI providers with their credentials (API keys). The system supports grouping channels, testing their availability, and load balancing across multiple channels.

### Model Management
This component handles the mapping between standardized model names and provider-specific model identifiers, as well as tracking billing ratios for different models.

### Authentication & Authorization
The system provides comprehensive user management with support for multiple authentication methods, token-based API access, and role-based permissions.

### Quota and Billing
One API tracks resource usage, calculates costs based on token consumption, and manages user quotas with configurable rates for different user groups and model types.

## Request Flow

The following diagram illustrates how a typical request flows through the system:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Auth as "auth.Middleware"
    participant Distributor as "middleware.Distributor"
    participant Relay as "relay.Controller"
    participant Helper as "relay.Helper"
    participant Adapter as "model.Adapter"
    participant Provider as "AI Provider API"

    Client->>Auth: Request with token
    Auth->>Auth: Validate token & permissions
    Auth->>Distributor: Forward authenticated request
    
    Distributor->>Distributor: Extract model & parameters
    
    alt Specific Channel Requested
        Distributor->>Distributor: Get channel by ID
    else Load Balancing
        Distributor->>Distributor: Select satisfying channel
    end
    
    Distributor->>Relay: Forward with selected channel
    
    Relay->>Relay: Determine relay type
    Relay->>Helper: Select helper (Text/Image/Audio)
    
    Helper->>Helper: Pre-consume quota
    Helper->>Adapter: Convert to provider format
    Adapter->>Provider: Forward request
    
    alt Success
        Provider->>Adapter: Response
        Adapter->>Helper: Process response
        Helper->>Helper: Calculate final quota
        Helper->>Relay: Return response
        Relay->>Client: Deliver response
    else Error
        Provider->>Adapter: Error
        Adapter->>Helper: Process error
        Helper->>Helper: Return pre-consumed quota
        Helper->>Relay: Signal retry or fail
        
        alt Should retry
            Relay->>Distributor: Get new channel
            Relay->>Helper: Retry with new channel
        else No more retries
            Relay->>Client: Return error response
        end
    end
```

Sources: [README.md:338-346]()

## Deployment Models

One API supports both single-instance and multi-machine deployments:

1. **Single Instance**: Suitable for personal or small-scale use
2. **Multi-Machine Deployment**: 
   - Master-slave architecture where slave nodes handle API requests
   - Shared database for configuration synchronization
   - Redis caching for performance optimization
   - Load balancing across multiple nodes

Sources: [README.md:223-232]()

## Configuration System

The system supports flexible configuration through:

1. Environment variables
2. Command-line arguments 
3. Database-stored settings
4. Web interface configuration

This allows for easy adaptation to different deployment scenarios and requirements.

Sources: [README.md:315-331](), [README.md:353-416]()

## Extensibility

One API offers several mechanisms for extending functionality:

1. **System Access Tokens**: Enable programmatic management through the system's API
2. **Model Mapping**: Redirect requests to different models or providers
3. **Custom UI**: Personalize the system's appearance and content
4. **Multiple Authentication Methods**: Support for various login providers

For a complete guide to the system's API capabilities, see [Advanced Features](#7).

Sources: [README.md:115-123]()

---

The subsequent pages in this documentation will dive deeper into each component, providing detailed explanations of their functionality, configuration options, and usage patterns.

---

# Page: System Architecture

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

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/constants.go](common/constants.go)
- [model/option.go](model/option.go)

</details>



The Configuration System in One API provides a flexible, centralized way to manage application settings across various components. It supports dynamic configuration changes without application restarts and maintains settings through different persistence mechanisms.

## Purpose and Scope

This document describes the configuration architecture in One API, including configuration sources, storage mechanisms, and update processes. It details how system settings can be managed and how they affect various components of the application.

For information about specific billing configuration options, see [Quota and Billing](#3.4).

## Configuration Architecture

The Configuration System in One API uses a layered approach where settings from multiple sources are consolidated into a central cache and then accessed by various components.

```mermaid
graph TD
    subgraph "Configuration Sources"
        EnvVars["Environment Variables"]
        CmdArgs["Command Line Arguments"]
        OptionDB[(Option Database)]
    end
    
    subgraph "Configuration System"
        ConfigModule["Config Module"]
        OptionMap["OptionMap Cache"]
    end
    
    EnvVars --> ConfigModule
    CmdArgs --> ConfigModule
    OptionDB <--> OptionMap
    OptionMap <--> ConfigModule
    
    ConfigModule --> SystemComponents["System Components"]
```

Sources: [model/option.go:12-15](), [model/option.go:24-78]()

## Configuration Storage

### Database Storage

Configuration values are stored in the database using the `Option` struct, which represents a simple key-value pair:

```mermaid
classDiagram
    class Option {
        +String Key
        +String Value
    }
```

This structure allows for storage of any configuration parameter as a string value, which can be parsed into the appropriate type (boolean, integer, float, etc.) when loaded into memory.

Sources: [model/option.go:12-15]()

### In-Memory Cache

For performance reasons, One API maintains an in-memory cache of all configuration options in the `OptionMap` variable. This map is protected by a read-write mutex to ensure thread safety when updating configuration values.

## Configuration Lifecycle

The configuration system follows a specific lifecycle for initializing, synchronizing, and updating configuration values:

```mermaid
sequenceDiagram
    participant App as Application
    participant OptionMap as OptionMap Cache
    participant DB as Option Database
    
    Note over App,DB: Initialization
    App->>OptionMap: Initialize with defaults (InitOptionMap)
    OptionMap->>DB: Query options (loadOptionsFromDatabase)
    DB->>OptionMap: Return stored options
    OptionMap->>OptionMap: Update with DB values
    
    Note over App,DB: Periodic Sync
    loop SyncOptions
        App->>DB: Query options (loadOptionsFromDatabase)
        DB->>OptionMap: Return stored options
        OptionMap->>OptionMap: Update with DB values
    end
```

Sources: [model/option.go:24-78](), [model/option.go:82-93](), [model/option.go:95-101]()

### Initialization Process

1. The `InitOptionMap` function is called at application startup
2. Default values are set in the `OptionMap` cache
3. `loadOptionsFromDatabase` is called to load options from the database
4. Database values override default values in the cache

Sources: [model/option.go:24-80]()

### Synchronization Process

The `SyncOptions` function sets up a periodic synchronization process that:
1. Sleeps for a specified frequency (in seconds)
2. Logs that it's syncing options from the database
3. Calls `loadOptionsFromDatabase` to refresh configuration values

This ensures that configuration changes made outside the current instance (e.g., by another instance in a clustered deployment) are periodically applied.

Sources: [model/option.go:95-101]()

## Configuration Update Process

When a configuration option needs to be updated, the following process occurs:

```mermaid
flowchart TD
    WebUI["Web UI"] -->|"Update request"| UpdateOption["UpdateOption(key, value)"]
    UpdateOption -->|"Save"| OptionDB[(Option Database)]
    UpdateOption -->|"Update cache"| UpdateMap["updateOptionMap(key, value)"]
    UpdateMap -->|"Update"| OptionMap["OptionMap cache"]
    UpdateMap -->|"Set specific vars"| ConfigVars["Configuration Variables"]
```

1. The `UpdateOption` function is called with a key and value
2. The option is saved to the database using `FirstOrCreate` and `Save` operations
3. `updateOptionMap` is called to update the in-memory cache
4. For specific keys, `updateOptionMap` also updates dedicated configuration variables in the `config` package

This process ensures that configuration changes are both persisted to the database and immediately applied to the running application.

Sources: [model/option.go:103-117](), [model/option.go:119-244]()

## Configuration Options

The configuration system manages a wide range of options, categorized by functionality:

### Authentication Options

| Option | Type | Purpose |
|--------|------|---------|
| `PasswordLoginEnabled` | bool | Enable/disable password login |
| `PasswordRegisterEnabled` | bool | Enable/disable password registration |
| `EmailVerificationEnabled` | bool | Enable/disable email verification |
| `GitHubOAuthEnabled` | bool | Enable/disable GitHub OAuth |
| `OidcEnabled` | bool | Enable/disable OIDC authentication |
| `WeChatAuthEnabled` | bool | Enable/disable WeChat authentication |
| `TurnstileCheckEnabled` | bool | Enable/disable Turnstile CAPTCHA |

### User Management Options

| Option | Type | Purpose |
|--------|------|---------|
| `RegisterEnabled` | bool | Enable/disable user registration |
| `EmailDomainRestrictionEnabled` | bool | Enable/disable email domain restrictions |
| `EmailDomainWhitelist` | string | Comma-separated list of allowed email domains |
| `QuotaForNewUser` | int64 | Default quota for new users |
| `QuotaForInviter` | int64 | Quota bonus for inviters |
| `QuotaForInvitee` | int64 | Quota bonus for invitees |
| `QuotaRemindThreshold` | int64 | Threshold for quota reminder notifications |

### Channel Management Options

| Option | Type | Purpose |
|--------|------|---------|
| `AutomaticDisableChannelEnabled` | bool | Auto-disable problematic channels |
| `AutomaticEnableChannelEnabled` | bool | Auto-enable channels after recovery |
| `ChannelDisableThreshold` | float64 | Error rate threshold for disabling channels |
| `ApproximateTokenEnabled` | bool | Use approximate token counting |
| `RetryTimes` | int | Number of retry attempts for failed requests |

### UI Customization Options

| Option | Type | Purpose |
|--------|------|---------|
| `SystemName` | string | Application name displayed in UI |
| `Logo` | string | URL for application logo |
| `Footer` | string | Custom footer HTML |
| `Notice` | string | System notice displayed to users |
| `About` | string | Content for About page |
| `HomePageContent` | string | Content for home page |
| `Theme` | string | UI theme |

### SMTP and Notification Options

| Option | Type | Purpose |
|--------|------|---------|
| `SMTPServer` | string | SMTP server address |
| `SMTPPort` | int | SMTP server port |
| `SMTPAccount` | string | SMTP account username |
| `SMTPFrom` | string | SMTP from address |
| `SMTPToken` | string | SMTP password/token |
| `MessagePusherAddress` | string | Message notification service address |
| `MessagePusherToken` | string | Message notification service token |

Sources: [model/option.go:119-244]()

## Special Handling for Complex Options

Some configuration options require special handling during updates:

### JSON String Options

Options like `ModelRatio`, `GroupRatio`, and `CompletionRatio` are stored as JSON strings and require special processing:

```mermaid
flowchart LR
    UpdateOption["UpdateOption('ModelRatio', jsonString)"] --> updateOptionMap
    updateOptionMap --> OptionMap["Update OptionMap"]
    updateOptionMap --> ProcessJSON["billingratio.UpdateModelRatioByJSONString()"]
    ProcessJSON --> InMemoryStructs["Update in-memory ratio structures"]
```

When a JSON string option is updated, it's parsed and converted into the appropriate in-memory data structures for use by the application.

Sources: [model/option.go:70-72](), [model/option.go:226-232](), [model/option.go:86-88]()

### Type Conversion

The `updateOptionMap` function handles converting string values from the database into the appropriate types (boolean, integer, float, etc.) for use by the application:

```mermaid
flowchart TD
    updateOptionMap["updateOptionMap(key, value)"] --> CheckKeyType["Check key type pattern"]
    
    CheckKeyType -->|"Ends with 'Enabled'"| ParseBool["Parse as boolean"]
    CheckKeyType -->|"Numeric option"| ParseNum["Parse as numeric value"]
    CheckKeyType -->|"List option"| ParseList["Parse as comma-separated list"]
    CheckKeyType -->|"JSON option"| ParseJSON["Parse as JSON"]
    
    ParseBool --> UpdateConfig["Update specific config variable"]
    ParseNum --> UpdateConfig
    ParseList --> UpdateConfig
    ParseJSON --> UpdateConfig
```

Sources: [model/option.go:119-244]()

## Conclusion

The Configuration System in One API provides a flexible and dynamic way to configure the application. It supports both static configuration through environment variables and command-line arguments, as well as dynamic configuration through database-stored options that can be updated at runtime.

The combination of database storage, in-memory caching, and periodic synchronization ensures that configuration changes are both persisted and immediately applied throughout the application.

Sources: [model/option.go:1-245]()

---

# Page: Authentication & Authorization

# Authentication & Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controller/token.go](controller/token.go)
- [controller/user.go](controller/user.go)
- [middleware/auth.go](middleware/auth.go)
- [model/redemption.go](model/redemption.go)
- [model/token.go](model/token.go)
- [model/user.go](model/user.go)
- [web/default/src/components/LoginForm.js](web/default/src/components/LoginForm.js)
- [web/default/src/components/PasswordResetConfirm.js](web/default/src/components/PasswordResetConfirm.js)
- [web/default/src/components/PasswordResetForm.js](web/default/src/components/PasswordResetForm.js)
- [web/default/src/components/RegisterForm.js](web/default/src/components/RegisterForm.js)
- [web/default/src/components/utils.js](web/default/src/components/utils.js)

</details>



This document describes the authentication and authorization system in One API, covering how users authenticate to the system, how API tokens are managed, and the permission model that controls access to different features. For information about the API endpoints that use this authentication system, see [Relay System](#3.1).

## 1. Authentication Overview

One API provides multiple authentication mechanisms:

1. **User Authentication** - For accessing the web interface and admin features
2. **Token Authentication** - For API clients to access AI model services
3. **Access Token Authentication** - For programmatic management access

The system supports both traditional password-based authentication and third-party OAuth providers including GitHub, WeChat, and Lark.

```mermaid
flowchart TD
    subgraph "Authentication Methods"
        PasswordAuth["Username/Password"]
        TokenAuth["API Token"]
        OAuthAuth["OAuth (GitHub/WeChat/Lark)"]
        AccessTokenAuth["System Access Token"]
    end
    
    subgraph "Authentication Middleware"
        UserAuthMW["UserAuth()"]
        AdminAuthMW["AdminAuth()"]
        RootAuthMW["RootAuth()"]
        TokenAuthMW["TokenAuth()"]
    end
    
    subgraph "Backend Validation"
        ValidateUser["User.ValidateAndFill()"]
        ValidateToken["ValidateUserToken()"]
        ValidateAccessToken["ValidateAccessToken()"]
    end
    
    PasswordAuth --> UserAuthMW
    OAuthAuth --> UserAuthMW
    AccessTokenAuth --> UserAuthMW
    TokenAuth --> TokenAuthMW
    
    UserAuthMW --> ValidateUser
    AdminAuthMW --> ValidateUser
    RootAuthMW --> ValidateUser
    TokenAuthMW --> ValidateToken
    
    UserAuthMW -.-> |"Check Role"| AdminAuthMW
    AdminAuthMW -.-> |"Check Role"| RootAuthMW
```

Sources:
- [middleware/auth.go:15-71]()
- [middleware/auth.go:73-89]()
- [middleware/auth.go:91-151]()
- [model/user.go:195-218]()
- [model/token.go:62-104]()

## 2. User Model and Role System

### 2.1 User Model

The `User` model is the core entity for authentication and stores user credentials, role, and other attributes.

```mermaid
classDiagram
    class User {
        Id int
        Username string
        Password string
        DisplayName string
        Role int
        Status int
        Email string
        GitHubId string
        WeChatId string
        LarkId string
        OidcId string
        AccessToken string
        Quota int64
        UsedQuota int64
        Group string
        AffCode string
    }
    
    class Constants {
        RoleGuestUser = 0
        RoleCommonUser = 1
        RoleAdminUser = 10
        RoleRootUser = 100
        UserStatusEnabled = 1
        UserStatusDisabled = 2
        UserStatusDeleted = 3
    }
```

Sources:
- [model/user.go:19-31]()
- [model/user.go:33-54]()

### 2.2 Role-Based Authorization

One API implements a hierarchical role-based access control system:

| Role | Value | Description | Access Level |
|------|-------|-------------|--------------|
| Guest User | 0 | Unauthenticated users | Public pages only |
| Common User | 1 | Regular authenticated users | Own resources and tokens |
| Admin User | 10 | Administrators | User management and most settings |
| Root User | 100 | Super administrator | All features including system configuration |

The authentication middleware checks these roles to authorize access to different API endpoints and UI features.

Sources:
- [model/user.go:19-24]()
- [middleware/auth.go:15-71]()
- [controller/user.go:629-686]()

## 3. Authentication Methods

### 3.1 Password Authentication

Password authentication is the primary authentication method for the web interface. Passwords are hashed before storage using bcrypt.

The login flow:

```mermaid
sequenceDiagram
    participant Client
    participant LoginEndpoint as "POST /api/user/login"
    participant User as "User Model"
    participant Session as "Gin Session"
    
    Client->>LoginEndpoint: Submit username & password
    LoginEndpoint->>User: Call ValidateAndFill()
    User->>User: Check username exists
    User->>User: Validate password hash
    User->>User: Check user status
    User-->>LoginEndpoint: Return validated user or error
    
    alt Authentication Successful
        LoginEndpoint->>Session: Set user session data
        Session-->>LoginEndpoint: Session saved
        LoginEndpoint-->>Client: Return success & user data
    else Authentication Failed
        LoginEndpoint-->>Client: Return error message
    end
```

Sources:
- [controller/user.go:21-94]()
- [model/user.go:195-218]()
- [web/default/src/components/LoginForm.js:74-97]()

### 3.2 OAuth Authentication

One API supports third-party OAuth integration with:

1. GitHub
2. WeChat
3. Lark (Feishu)
4. OIDC providers

The GitHub OAuth flow:

```mermaid
sequenceDiagram
    participant Client
    participant GH as "GitHub OAuth"
    participant API as "One API OAuth Endpoints"
    participant User as "User Model"
    
    Client->>API: Request OAuth state
    API-->>Client: Return state token
    Client->>GH: Redirect to GitHub with client_id & state
    GH-->>Client: Authorize and redirect with code
    Client->>API: Send code to /api/oauth/github
    API->>GH: Exchange code for access token
    GH-->>API: Return access token
    API->>GH: Get user data with access token
    GH-->>API: Return GitHub user data
    
    API->>User: Check if GitHubId exists
    
    alt User Exists
        API->>User: Get existing user
    else New User
        API->>User: Create new user with GitHub ID
    end
    
    API-->>Client: Return user data & set session
```

Sources:
- [model/user.go:236-242]()
- [web/default/src/components/utils.js:14-20]()
- [web/default/src/components/LoginForm.js:185-248]()

### 3.3 API Token Authentication

API tokens are used for authenticating API requests to access AI services. Tokens support quota limits, model restrictions, and network restrictions.

```mermaid
flowchart TD
    TokenRequest["API Request with Authorization: Bearer {token}"]
    TokenMiddleware["TokenAuth() Middleware"]
    ValidateToken["ValidateUserToken(key)"]
    CheckUser["Check User Status"]
    CheckSubnet["Validate Subnet if Configured"]
    CheckModel["Validate Requested Model"]
    SetContext["Set Request Context"]
    
    TokenRequest --> TokenMiddleware
    TokenMiddleware --> |"Extract Token"| ValidateToken
    ValidateToken --> |"Get Token by Key"| CheckStatus["Check Token Status"]
    CheckStatus --> |"If Enabled"| CheckQuota["Check Remaining Quota"]
    CheckQuota --> |"If Available"| CheckUser
    CheckUser --> |"If Enabled"| CheckSubnet
    CheckSubnet --> |"If Valid"| CheckModel
    CheckModel --> |"If Allowed"| SetContext
    SetContext --> NextHandler["Request Handler"]
    
    CheckStatus --> |"If Disabled/Expired/Exhausted"| Rejected["Reject Request"]
    CheckQuota --> |"If Exhausted"| Rejected
    CheckUser --> |"If Disabled"| Rejected
    CheckSubnet --> |"If Invalid"| Rejected
    CheckModel --> |"If Not Allowed"| Rejected
```

Sources:
- [middleware/auth.go:91-151]()
- [model/token.go:62-104]()

### 3.4 System Access Token Authentication

For programmatic access to the management API, each user has an `AccessToken` that can be used for API calls instead of session-based authentication.

```mermaid
sequenceDiagram
    participant Client
    participant Middleware as "UserAuth() Middleware"
    participant Validator as "ValidateAccessToken()"
    
    Client->>Middleware: API Request with Authorization header
    Middleware->>Middleware: Check for session
    
    alt No Session
        Middleware->>Middleware: Extract access token
        Middleware->>Validator: Validate token
        
        alt Valid Token
            Validator-->>Middleware: Return user data
            Middleware->>Middleware: Set user context
            Middleware-->>Client: Continue to handler
        else Invalid Token
            Middleware-->>Client: Return 401 Unauthorized
        end
    else Session Exists
        Middleware->>Middleware: Use session data
        Middleware-->>Client: Continue to handler
    end
```

Sources:
- [middleware/auth.go:15-71]()
- [model/user.go:337-347]()
- [controller/user.go:285-319]()

## 4. Token Management

### 4.1 Token Model

The `Token` model represents API tokens used for authenticating API requests.

```mermaid
classDiagram
    class Token {
        Id int
        UserId int
        Key string
        Status int
        Name string
        CreatedTime int64
        AccessedTime int64
        ExpiredTime int64
        RemainQuota int64
        UnlimitedQuota bool
        UsedQuota int64
        Models *string
        Subnet *string
    }
    
    class Constants {
        TokenStatusEnabled = 1
        TokenStatusDisabled = 2
        TokenStatusExpired = 3
        TokenStatusExhausted = 4
    }
```

Sources:
- [model/token.go:16-21]()
- [model/token.go:23-37]()

### 4.2 Token Creation and Management

Users can create and manage multiple API tokens through the web interface. Each token can have:

1. A unique key for authentication
2. Quota limits (or unlimited quota)
3. Model restrictions
4. Network subnet restrictions
5. Expiration time

```mermaid
sequenceDiagram
    participant User
    participant TokenEndpoint as "POST /api/token"
    participant TokenModel as "Token Model"
    
    User->>TokenEndpoint: Submit token creation request
    TokenEndpoint->>TokenEndpoint: Validate token parameters
    
    alt Valid Parameters
        TokenEndpoint->>TokenModel: Create new token
        TokenModel->>TokenModel: Generate unique key
        TokenModel->>TokenModel: Set creation timestamp
        TokenModel-->>TokenEndpoint: Return created token
        TokenEndpoint-->>User: Return success & token data
    else Invalid Parameters
        TokenEndpoint-->>User: Return validation error
    end
```

Sources:
- [controller/token.go:123-168]()
- [model/token.go:126-131]()

### 4.3 Quota Management

Tokens can have quota limitations that restrict how much API usage they allow. The system tracks usage and prevents access when quotas are exhausted.

```mermaid
flowchart TD
    subgraph "Quota Management"
        PreConsume["PreConsumeTokenQuota()"]
        CheckUserQuota["Check User Quota"]
        CheckTokenQuota["Check Token Quota"]
        DecreaseQuota["Decrease Token & User Quota"]
        PostConsume["PostConsumeTokenQuota()"]
    end
    
    subgraph "API Request Flow"
        Request["API Request"]
        TokenAuth["Token Authentication"]
        RelayRequest["Relay Request to Provider"]
        Response["Process Response"]
    end
    
    Request --> TokenAuth
    TokenAuth --> PreConsume
    PreConsume --> CheckUserQuota
    CheckUserQuota --> |"If Sufficient"| CheckTokenQuota
    CheckTokenQuota --> |"If Sufficient"| DecreaseQuota
    DecreaseQuota --> RelayRequest
    RelayRequest --> Response
    Response --> PostConsume
    
    CheckUserQuota --> |"If Insufficient"| Reject["Reject Request"]
    CheckTokenQuota --> |"If Insufficient"| Reject
```

Sources:
- [model/token.go:217-303]()
- [model/user.go:349-404]()

## 5. Session Management

For web interface authentication, One API uses Gin's session middleware to maintain user sessions.

```mermaid
flowchart TD
    Login["User Login"]
    Session["Create Session"]
    Store["Store User Data:
    - id
    - username
    - role
    - status"]
    Client["Client Browser"]
    Auth["Authentication Middleware"]
    
    Login --> |"Successful"| Session
    Session --> Store
    Store --> |"Set Cookie"| Client
    Client --> |"Subsequent Requests"| Auth
    Auth --> |"Validate Session"| CheckRole["Check User Role/Status"]
    CheckRole --> |"Authorized"| Handler["Request Handler"]
    CheckRole --> |"Unauthorized"| Reject["401 Unauthorized"]
```

Sources:
- [controller/user.go:68-94]()
- [controller/user.go:96-111]()
- [middleware/auth.go:15-71]()

## 6. Password Reset Flow

The system includes a password reset mechanism that allows users to recover their accounts:

```mermaid
sequenceDiagram
    participant User
    participant ResetRequest as "GET /api/reset_password"
    participant ResetConfirm as "POST /api/user/reset"
    participant Email as "Email Service"
    participant UserModel as "User Model"
    
    User->>ResetRequest: Request password reset with email
    ResetRequest->>Email: Send verification email with token
    Email-->>User: Deliver reset link
    
    User->>ResetConfirm: Visit link with email & token
    ResetConfirm->>UserModel: Verify token and reset password
    UserModel->>UserModel: Generate new password
    UserModel-->>ResetConfirm: Return new password
    ResetConfirm-->>User: Display new password
```

Sources:
- [web/default/src/components/PasswordResetForm.js:58-79]()
- [web/default/src/components/PasswordResetConfirm.js:52-70]()
- [model/user.go:300-310]()

## 7. Security Considerations

### 7.1 Password Security

- Passwords are hashed using bcrypt before storage
- Password reset generates secure random passwords
- Password complexity requirements are enforced

### 7.2 Token Security

- API tokens are generated as random strings
- Tokens can be restricted to specific subnets
- Tokens can be limited to specific models
- Tokens can be set to expire after a specific time

### 7.3 OAuth Security

- State parameters are used to prevent CSRF attacks
- OAuth integrations follow standard security practices

Sources:
- [model/user.go:123-126]()
- [middleware/auth.go:104-107]()
- [model/token.go:82-92]()

## 8. Web Interface Components

The web interface includes several components for authentication:

1. Login Form - Username/password and OAuth login options
2. Register Form - New user registration
3. Password Reset Form - Initiating password resets
4. Token Management - Creating and managing API tokens

Sources:
- [web/default/src/components/LoginForm.js:21-292]()
- [web/default/src/components/RegisterForm.js:21-267]()
- [web/default/src/components/PasswordResetForm.js:15-157]()
- [controller/token.go:16-257]()

---

# Page: Core Functionality

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [controller/relay.go](controller/relay.go)
- [middleware/distributor.go](middleware/distributor.go)
- [middleware/recover.go](middleware/recover.go)

</details>



## Purpose and Scope

This document provides an overview of the main functional components that make up One API, a unified gateway system that allows access to various AI large language models through a standardized OpenAI-compatible API format. We'll explore the primary components and their interactions that enable request relay, model management, channel distribution, and quota tracking.

For detailed information about specific subsystems, please refer to the following pages:
- For specifics on how requests are received, routed, and relayed to backend services, see [Relay System](#3.1)
- For details on how AI models are defined and made available, see [Model Management](#3.2)
- For information about connecting to different AI providers, see [Channel Management](#3.3)
- For explanations of usage quotas and billing, see [Quota and Billing](#3.4)

Sources: [README.md:13-14](), [README.md:57-98]()

## Core Components Overview

One API consists of several key functional components working together to provide a unified interface to multiple AI service providers:

```mermaid
flowchart TB
    subgraph "Core Functional Components"
        Relay["Relay System"]
        Distributor["Request Distributor"]
        Models["Model Management"]
        Channels["Channel Management"]
        Auth["Authentication System"]
        Quota["Quota & Billing System"]
    end

    User(["Client Application"]) --"1. API Request"--> Auth
    Auth --"2. Validate Token"--> Distributor
    Distributor --"3. Select Channel"--> Channels
    Distributor --"4. Validate Model"--> Models
    Distributor --"5. Route Request"--> Relay
    Relay --"6. Convert Format"--> APIProvider(["AI Provider APIs"])
    APIProvider --"7. Return Response"--> Relay
    Relay --"8. Update Quota"--> Quota
    Relay --"9. Return Response"--> User
```

**Diagram: Core Functional Components and Request Flow**

Sources: [README.md:68-116](), [controller/relay.go:26-43](), [middleware/distributor.go:20-62]()

### Relay System

The Relay System is the central component responsible for forwarding API requests to appropriate backend services. It handles:

- Converting between the standardized OpenAI format and provider-specific formats
- Managing streaming responses for real-time interaction
- Error handling and automatic retries on failure
- Usage tracking and quota consumption

The Relay System implements different helpers for various API types:
- Text completion and chat APIs
- Image generation APIs
- Audio processing APIs
- Proxy requests

Sources: [controller/relay.go:24-42](), [README.md:98-101]()

### Request Distributor

The Request Distributor determines which channel should process an incoming request based on:

- The user's group membership
- The requested model
- Channel availability and load balancing requirements
- Specific channel requests (when a user specifically requests a channel)

It sets up the appropriate context for the selected channel including model mappings, base URLs, and authentication details.

Sources: [middleware/distributor.go:20-62](), [README.md:99]()

### Channel Management

The Channel Management system maintains connections to different AI providers (channels). It:

- Stores and manages API keys and configuration for various providers
- Groups channels for administrative purposes
- Tests channel health and availability
- Tracks channel usage and balance
- Maps between standardized models and provider-specific models

Sources: [middleware/distributor.go:64-102](), [README.md:106-107]()

### Model Management

The Model Management component:

- Maintains a registry of supported AI models
- Maps between standardized model names and provider-specific models
- Determines which models can be processed by which channels
- Sets billing ratios for different models

Sources: [README.md:111-112]()

### Quota and Billing System

The Quota and Billing system:

- Tracks API usage by user and token
- Calculates costs based on token counts and model-specific rates
- Enforces usage limits and quotas
- Records detailed usage logs

Sources: [README.md:102-108]()

## Request Processing Flow

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Auth as "Authentication System"
    participant Distributor as "Request Distributor"
    participant Relay as "Relay Controller"
    participant RelayHelper as "Relay Helper"
    participant Adaptor as "Model Adaptor"
    participant Provider as "AI Provider API"
    
    Client->>Auth: API Request
    Auth->>Auth: Validate Token & Quota
    Auth->>Distributor: Forward Request
    
    Distributor->>Distributor: Extract user group & model
    
    alt Specific Channel ID
        Distributor->>Distributor: Get channel by ID
    else No Channel ID
        Distributor->>Distributor: Get random satisfied channel
    end
    
    Distributor->>Relay: Forward with selected channel
    
    Relay->>Relay: Determine relay mode
    
    alt Text Generation
        Relay->>RelayHelper: RelayTextHelper
    else Image Generation
        Relay->>RelayHelper: RelayImageHelper
    else Audio Processing
        Relay->>RelayHelper: RelayAudioHelper
    end
    
    RelayHelper->>RelayHelper: Pre-consume quota
    RelayHelper->>Adaptor: Convert request format
    Adaptor->>Provider: Forward request to provider
    
    alt Success
        Provider->>Adaptor: Response
        Adaptor->>RelayHelper: Process response
        RelayHelper->>RelayHelper: Post-consume quota
        RelayHelper->>Relay: Return response
        Relay->>Client: Return response
    else Error
        Provider->>Adaptor: Error
        Adaptor->>RelayHelper: Process error
        RelayHelper->>RelayHelper: Return pre-consumed quota
        RelayHelper->>Relay: Return error
        
        alt Should retry
            Relay->>Distributor: Get another channel
            Relay->>RelayHelper: Retry with new channel
        else No more retries
            Relay->>Client: Return error response
        end
    end
```

**Diagram: Detailed Request Processing Flow**

Sources: [controller/relay.go:45-103](), [middleware/distributor.go:20-62]()

## Error Handling and Recovery

One API implements robust error handling mechanisms:

1. **Channel Errors**: When a channel fails to respond correctly, the system:
   - Records the error in logs
   - May disable the channel if errors are persistent
   - Attempts to retry the request with another channel if appropriate

2. **Automatic Retries**: The system will automatically retry failed requests in specific scenarios:
   - When the provider returns a rate limit (429) error
   - When the provider returns a server (5xx) error
   - Unless a specific channel was requested

3. **Panic Recovery**: A specialized middleware captures any panics during request processing to prevent crashes:
   - Logs the error and stack trace
   - Returns a user-friendly error message
   - Ensures system stability continues

Sources: [controller/relay.go:65-132](), [middleware/recover.go:12-33]()

## Channel Selection and Load Balancing

```mermaid
flowchart TD
    Start["Request Start"] --> Token{Has Channel ID?}
    
    Token -->|"Yes"| SpecificChannel["Get Channel by ID"]
    Token -->|"No"| Group["Get User Group"]
    
    Group --> CheckModel["Get Requested Model"]
    CheckModel --> RandomChannel["Get Random Satisfied Channel"]
    
    SpecificChannel --> CheckEnabled{Channel Enabled?}
    CheckEnabled -->|"No"| Error["Return Error: Channel Disabled"]
    CheckEnabled -->|"Yes"| Setup["Setup Channel Context"]
    
    RandomChannel --> Setup
    
    Setup --> Process["Process Request"]
    
    Process --> Success{Success?}
    Success -->|"Yes"| Return["Return Response"]
    Success -->|"No"| ShouldRetry{Should Retry?}
    
    ShouldRetry -->|"Yes"| Retry["Try Another Channel"]
    ShouldRetry -->|"No"| ReturnError["Return Error"]
    
    Retry --> Process
```

**Diagram: Channel Selection and Load Balancing Flow**

Sources: [middleware/distributor.go:20-62](), [controller/relay.go:104-122]()

The channel selection process is critical to the system's reliability and performance:

1. **Specific Channel Requests**: Users can specify a channel by appending the channel ID to their token (`ONE_API_KEY-CHANNEL_ID`).

2. **Load Balancing**: When no specific channel is requested, the system:
   - Identifies channels compatible with the user's group and requested model
   - Selects a random channel from the available options
   - Distributes load across multiple channels

3. **Retry Mechanism**: If a channel fails, the system:
   - Records the failure
   - May mark the channel as problematic
   - Selects a different channel and retries the request (up to a configured limit)

Sources: [README.md:348-352](), [controller/relay.go:65-121]()

## Core Component Interactions

```mermaid
flowchart LR
    subgraph "Authentication Components"
        Auth["Authentication System"]
        UserMgmt["User Management"]
        TokenMgmt["Token Management"]
    end
    
    subgraph "Core Processing Components"
        Distributor["Request Distributor"]
        Relay["Relay System"]
        ModelMgmt["Model Management"]
        ChannelMgmt["Channel Management"]
    end
    
    subgraph "Provider Adaptors"
        OpenAI["OpenAI Adaptor"]
        Azure["Azure Adaptor"]
        Claude["Claude Adaptor"]
        Others["Other Adaptors"]
    end
    
    subgraph "Resource Management"
        Quota["Quota System"]
        Logging["Logging System"]
        Monitoring["Channel Monitoring"]
    end
    
    Auth <--> UserMgmt
    Auth <--> TokenMgmt
    Auth --> Distributor
    
    Distributor --> ModelMgmt
    Distributor --> ChannelMgmt
    Distributor --> Relay
    
    Relay --> OpenAI
    Relay --> Azure
    Relay --> Claude
    Relay --> Others
    
    Relay --> Quota
    Relay --> Logging
    ChannelMgmt <--> Monitoring
    
    Monitoring --> ChannelMgmt
```

**Diagram: Core Component Interactions**

Sources: [README.md:346-345](), [controller/relay.go:45-132]()

## System Feature Matrix

The table below summarizes the key features implemented by One API's core components:

| Feature | Description | Component(s) |
|---------|-------------|--------------|
| Multi-provider support | Interface with 15+ AI providers | Relay, Channel Management |
| Load balancing | Distribute requests across channels | Distributor |
| Stream mode | Real-time streaming responses | Relay |
| Token management | Control API access and quotas | Authentication, Quota System |
| Model mapping | Redirect model requests | Model Management |
| Channel grouping | Organize channels by purpose | Channel Management |
| Automatic retries | Retry failed requests with new channels | Relay |
| Usage tracking | Monitor and log API usage | Quota, Logging |
| Health monitoring | Test and disable problematic channels | Channel Management |

Sources: [README.md:69-120]()

## Summary

The core functionality of One API is built around its ability to act as a unified gateway to multiple AI service providers. Through a combination of authentication, request distribution, model management, and channel routing, it presents a standardized interface while handling the complexities of different backend systems.

The system's error handling, load balancing, and quota management provide a robust framework that ensures reliability and proper resource allocation. By separating these concerns into distinct but cooperating components, One API achieves both functionality and maintainability.

For more detailed information about specific components, please refer to the dedicated wiki pages for each subsystem.

---

# Page: Relay System

# Relay System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controller/billing.go](controller/billing.go)
- [controller/relay.go](controller/relay.go)
- [middleware/distributor.go](middleware/distributor.go)
- [middleware/recover.go](middleware/recover.go)
- [relay/controller/audio.go](relay/controller/audio.go)
- [relay/controller/error.go](relay/controller/error.go)
- [relay/controller/helper.go](relay/controller/helper.go)
- [relay/controller/image.go](relay/controller/image.go)
- [relay/controller/text.go](relay/controller/text.go)

</details>



The Relay System is the core request-processing pipeline in One API, responsible for receiving API requests from clients and forwarding them to the appropriate AI provider services (like OpenAI, Azure, Anthropic, etc.). This document details how the Relay System routes requests, transforms data between formats, handles errors, manages quotas, and implements retry logic when providers fail.

For information about the channels that the Relay System interacts with, see [Channel Management](#3.3). For details about model mapping and billing, see [Model Management](#3.2) and [Quota and Billing](#3.4) respectively.

## Architecture Overview

The Relay System acts as the critical intermediary between client applications and various AI service providers.

```mermaid
flowchart TD
    Client["Client Application"] -->|"API Request"| RelayMW["Relay Middleware"]
    
    subgraph "Relay System"
        RelayMW -->|"Authenticate"| Distributor["Distributor Middleware"]
        Distributor -->|"Select Channel"| RelayController["Relay Controller"]
        
        RelayController -->|"Determine Mode"| RelayHelper["Relay Helper"]
        
        RelayHelper -->|"Text Request"| TextHelper["RelayTextHelper"]
        RelayHelper -->|"Image Request"| ImageHelper["RelayImageHelper"]
        RelayHelper -->|"Audio Request"| AudioHelper["RelayAudioHelper"]
        RelayHelper -->|"Proxy Request"| ProxyHelper["RelayProxyHelper"]
        
        TextHelper & ImageHelper & AudioHelper & ProxyHelper --> Adaptor["Request Adaptor"]
        
        Adaptor --> QuotaManager["Quota Pre-consumption"]
        QuotaManager -->|"Transformed Request"| ProviderClient["Provider Client"]
    end
    
    ProviderClient -->|"Forward Request"| Providers["AI Provider APIs"]
    Providers -->|"Response"| ProviderClient
    ProviderClient --> QuotaPostConsumption["Quota Post-consumption"]
    
    ProviderClient -->|"Response/Error"| RelayController
    
    RelayController -->|"Response"| Client
    RelayController -->|"Retry on Error"| Distributor
```

Sources: [controller/relay.go:26-43](), [middleware/distributor.go:20-62]()

## Request Flow

The following sequence diagram illustrates how a request flows through the Relay System:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant DistMW as "Distributor Middleware"
    participant Relay as "Relay Controller"
    participant Helper as "Relay Helper"
    participant Adaptor as "Provider Adaptor"
    participant Provider as "AI Provider"
    
    Client->>DistMW: API Request
    
    Note over DistMW: Extract user group & model
    
    alt Specific Channel Requested
        DistMW->>DistMW: Get channel by ID
    else No Channel Specified
        DistMW->>DistMW: Select random appropriate channel
    end
    
    DistMW->>Relay: Forward with selected channel
    
    Note over Relay: Determine relay mode (text/image/audio)
    
    Relay->>Helper: Process request
    
    Helper->>Helper: Pre-consume quota
    Helper->>Adaptor: Convert request format
    Helper->>Provider: Forward adapted request
    
    alt Success
        Provider->>Helper: Response
        Helper->>Helper: Post-consume quota
        Helper->>Relay: Return response
        Relay->>Client: Forward response
    else Error
        Provider->>Helper: Error response
        Helper->>Helper: Return pre-consumed quota
        Helper->>Relay: Return error
        
        alt Should Retry
            Relay->>DistMW: Get another channel
            Note over Relay: Restart request with new channel
        else No More Retries
            Relay->>Client: Return error response
        end
    end
```

Sources: [controller/relay.go:45-103](), [relay/controller/text.go:25-87]()

## Core Components

### 1. Relay Controller

The Relay Controller acts as the central coordination point for all API requests. Its responsibilities include:

- Determining the appropriate relay mode based on the request path
- Dispatching requests to specialized helpers based on the content type
- Managing the retry mechanism for failed requests
- Monitoring channel health and reporting failures

The main function `Relay()` in [controller/relay.go:45-103]() handles this logic:

```go
func Relay(c *gin.Context) {
    // Determine relay mode based on request path
    relayMode := relaymode.GetByPath(c.Request.URL.Path)
    
    // Process request through appropriate helper
    bizErr := relayHelper(c, relayMode)
    
    // If no error, return successful response
    if bizErr == nil {
        monitor.Emit(channelId, true)
        return
    }
    
    // Handle retry logic for failed requests
    for i := retryTimes; i > 0; i-- {
        // Get a new channel
        channel, err := dbmodel.CacheGetRandomSatisfiedChannel(group, originalModel, i != retryTimes)
        
        // Try again with the new channel
        bizErr = relayHelper(c, relayMode)
        if bizErr == nil {
            return
        }
    }
    
    // If all retries failed, return error to client
    if bizErr != nil {
        c.JSON(bizErr.StatusCode, gin.H{
            "error": bizErr.Error,
        })
    }
}
```

Sources: [controller/relay.go:45-103]()

### 2. Distributor Middleware

The Distributor Middleware is responsible for selecting an appropriate channel for the request. Its main functions are:

- Extracting the user group and requested model from the context
- Selecting a channel based on compatibility with the request
- Setting up the context with channel information

The implementation in [middleware/distributor.go:20-62]() contains the logic for channel selection:

```go
func Distribute() func(c *gin.Context) {
    return func(c *gin.Context) {
        userGroup, _ := model.CacheGetUserGroup(userId)
        c.Set(ctxkey.Group, userGroup)
        
        // Handle specific channel ID if provided
        if channelId, ok := c.Get(ctxkey.SpecificChannelId); ok {
            channel, err := model.GetChannelById(id, true)
            // Set up context with the selected channel
        } else {
            // Select random channel that satisfies requirements
            channel, err := model.CacheGetRandomSatisfiedChannel(userGroup, requestModel, false)
            // Set up context with the selected channel
        }
        
        SetupContextForSelectedChannel(c, channel, requestModel)
        c.Next()
    }
}
```

Sources: [middleware/distributor.go:20-62]()

### 3. Relay Helpers

The Relay System uses specialized helpers for different types of content:

#### Text Helper

Handles text-based requests like chat completions, completions, and embeddings in [relay/controller/text.go:25-87]():

```go
func RelayTextHelper(c *gin.Context) *model.ErrorWithStatusCode {
    // Get and validate text request
    textRequest, err := getAndValidateTextRequest(c, meta.Mode)
    
    // Map model name using channel's model mapping
    textRequest.Model, _ = getMappedModelName(textRequest.Model, meta.ModelMapping)
    
    // Calculate quota and pre-consume
    promptTokens := getPromptTokens(textRequest, meta.Mode)
    preConsumedQuota, bizErr := preConsumeQuota(ctx, textRequest, promptTokens, ratio, meta)
    
    // Get request adaptor and convert request format
    adaptor := relay.GetAdaptor(meta.APIType)
    requestBody, err := getRequestBody(c, meta, textRequest, adaptor)
    
    // Send request to provider
    resp, err := adaptor.DoRequest(c, meta, requestBody)
    
    // Process response and post-consume quota
    usage, respErr := adaptor.DoResponse(c, resp, meta)
    go postConsumeQuota(ctx, usage, meta, textRequest, ratio, preConsumedQuota, modelRatio, groupRatio, systemPromptReset)
    
    return nil
}
```

Sources: [relay/controller/text.go:25-87]()

#### Image Helper

Handles image generation requests in [relay/controller/image.go:106-238]():

```go
func RelayImageHelper(c *gin.Context, relayMode int) *model.ErrorWithStatusCode {
    // Get and validate image request
    imageRequest, err := getImageRequest(c, meta.Mode)
    
    // Map model name and validate request parameters
    imageRequest.Model, isModelMapped = getMappedModelName(imageRequest.Model, meta.ModelMapping)
    bizErr := validateImageRequest(imageRequest, meta)
    
    // Calculate quota based on image parameters
    imageCostRatio, err := getImageCostRatio(imageRequest)
    quota = int64(ratio*imageCostRatio*1000) * int64(imageRequest.N)
    
    // Convert request if needed for specific channel types
    // Send request to provider
    resp, err := adaptor.DoRequest(c, meta, requestBody)
    
    // Process response and consume quota
    _, respErr := adaptor.DoResponse(c, resp, meta)
    
    return nil
}
```

Sources: [relay/controller/image.go:106-238]()

#### Audio Helper

Handles audio processing requests like transcription and text-to-speech in [relay/controller/audio.go:30-236]().

Sources: [relay/controller/audio.go:30-236]()

### 4. Request Adaptors

The Relay System uses adaptors to transform requests between the standardized OpenAI-compatible format and provider-specific formats:

```mermaid
flowchart LR
    Request["Client Request"] --> Adaptor["Request Adaptor"]
    
    subgraph "Adaptor System"
        Adaptor --> ModelMapping["Model Name Mapping"]
        Adaptor --> FormatConversion["Format Conversion"]
        Adaptor --> ParameterAdjustment["Parameter Adjustment"]
    end
    
    Adaptor --> ProviderRequest["Provider-Specific Request"]
    ProviderRequest --> Provider["AI Provider API"]
    
    Provider --> ProviderResponse["Provider Response"]
    ProviderResponse --> ResponseConversion["Response Conversion"]
    ResponseConversion --> StandardResponse["Standardized Response"]
```

Sources: [relay/controller/helper.go:143-152](), [relay/controller/text.go:90-115]()

## Quota Management

The Relay System implements a two-phase quota management approach:

1. **Pre-consumption**: Estimates and reserves quota before sending the request
2. **Post-consumption**: Calculates actual usage after receiving the response and adjusts accordingly

```go
// Pre-consume quota
preConsumedQuota, bizErr := preConsumeQuota(ctx, textRequest, promptTokens, ratio, meta)

// If error occurs, return pre-consumed quota
billing.ReturnPreConsumedQuota(ctx, preConsumedQuota, meta.TokenId)

// Post-consume quota based on actual usage
go postConsumeQuota(ctx, usage, meta, textRequest, ratio, preConsumedQuota, modelRatio, groupRatio, systemPromptReset)
```

Sources: [relay/controller/helper.go:68-95](), [relay/controller/helper.go:97-141]()

## Retry Mechanism

The Retry System uses a sophisticated mechanism to handle failures from AI providers:

```mermaid
flowchart TD
    Start["Request Fails"] --> ShouldRetry{"Should Retry?"}
    
    ShouldRetry -->|"Yes"| GetNewChannel["Get New Channel"]
    ShouldRetry -->|"No"| ReturnError["Return Error to Client"]
    
    GetNewChannel --> RetryRequest["Retry Request"]
    RetryRequest --> Success{"Success?"}
    
    Success -->|"Yes"| ReturnResponse["Return Response to Client"]
    Success -->|"No"| RetryCounter["Decrease Retry Counter"]
    
    RetryCounter --> RemainRetries{"Retries Remaining?"}
    RemainRetries -->|"Yes"| GetNewChannel
    RemainRetries -->|"No"| ReturnError
    
    subgraph "Retry Decision Logic"
        SpecificChannel{"Using Specific Channel?"}
        StatusCode{"Status Code"}
        
        SpecificChannel -->|"Yes"| NoRetry["Don't Retry"]
        SpecificChannel -->|"No"| StatusCode
        
        StatusCode -->|"429 Too Many Requests"| DoRetry["Should Retry"]
        StatusCode -->|"5xx Server Error"| DoRetry
        StatusCode -->|"400 Bad Request"| NoRetry
        StatusCode -->|"2xx Success"| NoRetry
    end
```

The `shouldRetry()` function in [controller/relay.go:105-122]() determines whether a retry should be attempted:

```go
func shouldRetry(c *gin.Context, statusCode int) bool {
    // Don't retry if a specific channel was requested
    if _, ok := c.Get(ctxkey.SpecificChannelId); ok {
        return false
    }
    
    // Retry for rate limiting or server errors
    if statusCode == http.StatusTooManyRequests {
        return true
    }
    if statusCode/100 == 5 {
        return true
    }
    
    // Don't retry for client errors or successful responses
    if statusCode == http.StatusBadRequest {
        return false
    }
    if statusCode/100 == 2 {
        return false
    }
    
    return true
}
```

Sources: [controller/relay.go:64-102](), [controller/relay.go:105-122]()

## Error Handling

The Relay System includes comprehensive error handling:

1. **Error Detection**: Identifies errors from provider responses
2. **Error Processing**: Extracts error messages from different provider formats
3. **Recovery**: Returns pre-consumed quota in case of errors
4. **Monitoring**: Tracks channel failures to detect problematic services

```go
func processChannelRelayError(ctx context.Context, userId int, channelId int, channelName string, err model.ErrorWithStatusCode) {
    logger.Errorf(ctx, "relay error (channel id %d, user id: %d): %s", channelId, userId, err.Message)
    
    // Check if channel should be disabled based on error pattern
    if monitor.ShouldDisableChannel(&err.Error, err.StatusCode) {
        monitor.DisableChannel(channelId, channelName, err.Message)
    } else {
        monitor.Emit(channelId, false)
    }
}
```

The system also includes a panic recovery middleware that catches and handles unexpected errors:

```go
func RelayPanicRecover() gin.HandlerFunc {
    return func(c *gin.Context) {
        defer func() {
            if err := recover(); err != nil {
                logger.Errorf(ctx, fmt.Sprintf("panic detected: %v", err))
                logger.Errorf(ctx, fmt.Sprintf("stacktrace from panic: %s", string(debug.Stack())))
                // Return error response to client
                c.JSON(http.StatusInternalServerError, gin.H{
                    "error": gin.H{
                        "message": fmt.Sprintf("Panic detected, error: %v.", err),
                        "type":    "one_api_panic",
                    },
                })
                c.Abort()
            }
        }()
        c.Next()
    }
}
```

Sources: [controller/relay.go:124-132](), [relay/controller/error.go:55-101](), [middleware/recover.go:12-33]()

## Integration with Other Systems

The Relay System integrates with multiple other components:

1. **Channel Management**: For selecting appropriate channels for requests
2. **Model Management**: For mapping between model names and calculating costs
3. **Quota and Billing**: For tracking and charging usage
4. **Monitoring**: For tracking channel health and performance

## Conclusion

The Relay System is the central processing pipeline that enables One API to act as a unified gateway to multiple AI providers. Its modular design with specialized helpers for different request types makes it flexible and extensible, allowing for:

1. **Unified API**: Presenting a standardized OpenAI-compatible API to clients
2. **Transparent Routing**: Routing requests to appropriate AI providers
3. **Fault Tolerance**: Retrying failed requests on different channels
4. **Usage Tracking**: Pre-consuming and post-adjusting quota based on actual usage
5. **Error Handling**: Processing errors from different providers into a standardized format

This architecture allows applications to interact with multiple AI providers through a single, consistent API interface.

Sources: [controller/relay.go](), [middleware/distributor.go](), [relay/controller/text.go](), [relay/controller/image.go](), [relay/controller/audio.go](), [relay/controller/helper.go]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controller/model.go](controller/model.go)
- [relay/adaptor/openai/constants.go](relay/adaptor/openai/constants.go)
- [relay/billing/ratio/model.go](relay/billing/ratio/model.go)

</details>



The Model Management system in One API provides a centralized registry for AI models from various providers, enabling the relay system to route requests to the appropriate channels and calculate billing quotas. This document covers how models are defined, registered, mapped to channels, and how their billing ratios are configured.

For information about how channels are configured and managed to connect to external AI providers, see [Channel Management](#3.3).

## 1. Model Registry Overview

The Model Management system maintains a central registry of all supported AI models across different providers, enabling consistent model mapping, billing, and access control throughout the system.

```mermaid
flowchart TD
    subgraph "Model Registry System"
        ModelRegistry["Model Registry"]
        ModelMapping["Model Mapping"]
        ModelRatio["Model Billing Ratio"]
        ModelController["Model Controller"]
    end

    subgraph "Core Components"
        ChannelSystem["Channel System"]
        RelaySystem["Relay System"]
        BillingSystem["Billing System"]
        UserSystem["User System"]
    end

    ModelRegistry -->|"Provides available models"| ModelController
    ModelMapping -->|"Maps model names to providers"| RelaySystem
    ModelRatio -->|"Defines cost ratios"| BillingSystem
    ModelController -->|"Returns model list"| APIEndpoint

    ChannelSystem -->|"Uses compatible models"| ModelMapping
    UserSystem -->|"Access control"| ModelRegistry
    RelaySystem -->|"Checks model availability"| ModelRegistry
```

Sources: [controller/model.go:44-115](), [relay/billing/ratio/model.go:21-35]()

## 2. Model Definition and Registration

Models are defined in code and registered during system initialization. Each model is associated with a specific channel type and contains metadata about its capabilities and ownership.

### 2.1 Model Initialization

During initialization, the system builds a comprehensive registry of AI models from all supported providers:

```mermaid
sequenceDiagram
    participant init as "System Initialization"
    participant adaptor as "Channel Adaptors"
    participant registry as "Model Registry"
    participant modelsMap as "Models Map"
    participant channelMap as "Channel ID to Models Map"

    init->>adaptor: Request model list for each adaptor
    adaptor->>init: Return supported models
    init->>registry: Create OpenAIModels objects for each model
    init->>modelsMap: Populate model ID to model object mapping
    init->>channelMap: Create mapping of channel types to supported models
```

Sources: [controller/model.go:49-115]()

### 2.2 Model Structure

Models are represented with a standardized structure that follows the OpenAI model format for API compatibility:

```
OpenAIModels
│
├── Id - Model identifier (e.g., "gpt-4", "claude-2")
├── Object - Type descriptor ("model")
├── Created - Timestamp
├── OwnedBy - Provider name
├── Permission - Access permissions
├── Root - Base model identifier
└── Parent - Parent model (if applicable)
```

Sources: [controller/model.go:20-43]()

## 3. Model Billing Ratio System

A core feature of the Model Management system is the billing ratio configuration, which determines the cost of using different models.

### 3.1 Billing Ratio Definition

Each model has an assigned billing ratio that reflects its relative cost. The system maintains these ratios in a standardized format:

```mermaid
flowchart LR
    subgraph "Billing Ratio Components"
        ModelRatio["ModelRatio Map"]
        CompletionRatio["CompletionRatio Map"]
        DefaultRatios["Default Ratios"]
    end

    subgraph "Cost Calculation Flow"
        GetModelRatio["GetModelRatio()"]
        GetCompletionRatio["GetCompletionRatio()"]
        CalculateCost["Calculate Final Cost"]
    end

    ModelRatio -->|"Input token cost"| GetModelRatio
    CompletionRatio -->|"Output token modifier"| GetCompletionRatio
    DefaultRatios -->|"Fallback values"| GetModelRatio
    DefaultRatios -->|"Fallback values"| GetCompletionRatio
    
    GetModelRatio -->|"Base cost per token"| CalculateCost
    GetCompletionRatio -->|"Output cost multiplier"| CalculateCost
```

The billing ratio system uses different standardized units depending on the provider's pricing model:

| Unit | Description | Conversion |
|------|-------------|------------|
| USD | Base unit for pricing | 500 units = $1 |
| MILLI_USD | Smaller unit for fine-grained pricing | 1 MILLI_USD = 0.001 * USD |
| RMB | Chinese Yuan pricing | USD / USD2RMB |

Sources: [relay/billing/ratio/model.go:11-17](), [relay/billing/ratio/model.go:623-835]()

### 3.2 Billing Ratio Configuration

The system comes pre-configured with billing ratios for hundreds of AI models across dozens of providers:

| Provider | Sample Models | Ratio Basis |
|----------|--------------|-------------|
| OpenAI | gpt-4, gpt-3.5-turbo | USD per 1K tokens |
| Anthropic | claude-3-opus, claude-3-sonnet | USD per 1K tokens |
| Google | gemini-pro, gemini-1.5-flash | MILLI_USD per 1K tokens |
| Baidu | ERNIE-4.0, ERNIE-3.5 | RMB per 1K tokens |
| Mistral | mistral-small, mistral-medium | USD per 1K tokens |
| AWS | llama3-70b, llama3-8b | USD per 1K tokens |
| Alibaba | qwen-turbo, qwen-plus | RMB per 1K tokens |

Sources: [relay/billing/ratio/model.go:27-621]()

### 3.3 Dynamic Ratio Updates

The system supports dynamic updates to model billing ratios through JSON configuration:

```mermaid
sequenceDiagram
    participant Admin as "Administrator"
    participant API as "API Endpoint"
    participant Handler as "Update Handler"
    participant RatioMap as "ModelRatio Map"
    
    Admin->>API: Update model ratio (JSON)
    API->>Handler: UpdateModelRatioByJSONString()
    Handler->>Handler: Acquire lock
    Handler->>RatioMap: Clear existing map
    Handler->>RatioMap: Unmarshal new ratios
    Handler->>Handler: Release lock
    Handler->>API: Return success/error
```

Sources: [relay/billing/ratio/model.go:671-684](), [relay/billing/ratio/model.go:711-723]()

## 4. User Access Control for Models

Models are made available to users based on their group membership, providing a flexible way to control access to different model tiers.

### 4.1 Group-Based Model Access

The system associates model availability with user groups:

```mermaid
flowchart TD
    subgraph "User Access Flow"
        User["User Request"]
        Token["Token Authentication"]
        UserGroup["User Group Lookup"]
        GroupModels["Group Models Check"]
        ModelAccess["Available Models"]
    end

    User -->|"API Request"| Token
    Token -->|"User ID"| UserGroup
    UserGroup -->|"Group ID"| GroupModels
    GroupModels -->|"Model List"| ModelAccess
    ModelAccess -->|"Filter Response"| APIResponse["API Response"]
```

Sources: [controller/model.go:132-169](), [controller/model.go:188-213]()

### 4.2 Model Access Retrieval

When a user requests the list of available models, the system performs the following process:

1. Retrieve the user's group from cache
2. Retrieve the available models for that group from cache
3. Filter the complete model list to include only those available to the user
4. Return the filtered list in a standardized format

Sources: [controller/model.go:188-213]()

## 5. API Endpoints for Model Information

The Model Management system exposes several API endpoints for retrieving model information:

| Endpoint | Controller Function | Description |
|----------|---------------------|-------------|
| `/dashboard/models` | `DashboardListModels` | Lists all models by channel type (admin view) |
| `/v1/models` | `ListModels` | Lists models available to the current user |
| `/v1/models/{model}` | `RetrieveModel` | Retrieves details about a specific model |
| `/api/user/models` | `GetUserAvailableModels` | Gets models available to the current user |

Sources: [controller/model.go:117-213]()

## 6. Model Mapping to Providers

The system maintains a mapping between model names and their corresponding provider channels to facilitate request routing:

```mermaid
flowchart TD
    subgraph "API Request Flow"
        Request["API Request with Model"]
        ModelCheck["Model Validation"]
        ChannelSelection["Channel Selection"]
        RequestRouting["Request Routing"]
    end

    subgraph "Model Mapping System"
        ModelRegistry["Model Registry"]
        ChannelModels["Channel-to-Models Map"]
        ChannelAdaptors["Channel Adaptors"]
    end

    Request -->|"Model name"| ModelCheck
    ModelCheck -->|"Validate model"| ModelRegistry
    ModelRegistry -->|"Get compatible channels"| ChannelModels
    ChannelModels -->|"Channel IDs"| ChannelSelection
    ChannelSelection -->|"Selected channel"| RequestRouting
    ChannelAdaptors -->|"Provider-specific format"| RequestRouting
```

Sources: [controller/model.go:66-115]()

The system maps models to channels using two approaches:

1. **Adaptor-based mapping**: Each channel adaptor defines the models it supports
2. **Compatibility mapping**: Compatible channels can support models from other providers with similar APIs

This mapping ensures that requests for specific models are routed to channels that can handle them, while also allowing flexible configuration of model aliases across providers.

Sources: [controller/model.go:66-115](), [relay/adaptor/openai/constants.go:3-27]()

---

# Page: Channel Management

# Channel Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controller/channel-billing.go](controller/channel-billing.go)
- [controller/channel-test.go](controller/channel-test.go)
- [controller/channel.go](controller/channel.go)
- [model/channel.go](model/channel.go)
- [relay/adaptor/openai/adaptor.go](relay/adaptor/openai/adaptor.go)
- [relay/adaptor/openai/compatible.go](relay/adaptor/openai/compatible.go)
- [relay/adaptor/openrouter/constants.go](relay/adaptor/openrouter/constants.go)
- [relay/channeltype/define.go](relay/channeltype/define.go)
- [relay/channeltype/url.go](relay/channeltype/url.go)
- [web/air/src/constants/channel.constants.js](web/air/src/constants/channel.constants.js)
- [web/berry/src/constants/ChannelConstants.js](web/berry/src/constants/ChannelConstants.js)
- [web/default/src/components/ChannelsTable.js](web/default/src/components/ChannelsTable.js)
- [web/default/src/constants/channel.constants.js](web/default/src/constants/channel.constants.js)

</details>



This page documents the Channel Management system in One API, which is responsible for connecting to external AI service providers, testing their availability, and routing requests appropriately. For information about how models are defined and registered, see [Model Management](#3.2).

## 1. Overview

The Channel Management system is a core component of One API that enables communication with various AI service providers like OpenAI, Azure, Anthropic, Google, and many others. Each "channel" represents a configured connection to a specific AI provider, containing authentication credentials, available models, and other configuration parameters.

```mermaid
flowchart LR
    subgraph "Channel System Overview"
        direction TB
        User["Web Interface"]
        API["API Client"]
        
        subgraph "Channel Management"
            CM["Channel Manager"]
            CT["Channel Tester"]
            CBalance["Balance Monitor"]
        end
        
        subgraph "External AI Providers"
            OpenAI["OpenAI API"]
            Azure["Azure OpenAI"]
            Claude["Anthropic Claude"]
            Google["Google Models"]
            Others["Other Providers"]
        end
    end
    
    User --> CM
    API --> CM
    CM --> CT
    CM --> CBalance
    CT --> OpenAI
    CT --> Azure
    CT --> Claude
    CT --> Google
    CT --> Others
    CBalance --> OpenAI
    CBalance --> Azure
    CBalance --> Claude
    CBalance --> Google
    CBalance --> Others
```

Sources: [model/channel.go:12-41](), [controller/channel.go:1-172](), [relay/channeltype/define.go:1-57]()

## 2. Channel Data Model

The channel data model contains all necessary information to connect to an AI provider, authenticate requests, and route API calls correctly.

```mermaid
classDiagram
    class Channel {
        +int Id
        +int Type
        +string Key
        +int Status
        +string Name
        +uint Weight
        +int64 CreatedTime
        +int64 TestTime
        +int ResponseTime
        +string BaseURL
        +float64 Balance
        +int64 BalanceUpdatedTime
        +string Models
        +string Group
        +int64 UsedQuota
        +string ModelMapping
        +int64 Priority
        +string Config
        +string SystemPrompt
        +GetPriority() int64
        +GetBaseURL() string
        +GetModelMapping() map[string]string
        +LoadConfig() ChannelConfig
        +Insert() error
        +Update() error
        +Delete() error
        +UpdateResponseTime() error
        +UpdateBalance() error
    }
    
    class ChannelConfig {
        +string Region
        +string SK
        +string AK
        +string UserID
        +string APIVersion
        +string LibraryID
        +string Plugin
        +string VertexAIProjectID
        +string VertexAIADC
    }
    
    Channel -- ChannelConfig : uses >
```

Key fields in the Channel model:

| Field | Type | Description |
|-------|------|-------------|
| Id | int | Unique identifier for the channel |
| Type | int | Integer representing the provider type (OpenAI=1, Azure=3, etc.) |
| Key | string | API key or token for authentication |
| Status | int | Channel status (1=enabled, 2=manually disabled, 3=auto-disabled) |
| Models | string | Comma-separated list of supported models |
| BaseURL | string | Base URL for API requests (provider-specific) |
| Balance | float64 | Account balance with the provider (in USD) |
| Priority | int64 | Priority for channel selection (higher = selected first) |
| Weight | uint | Weight for load balancing (higher = more requests) |
| ModelMapping | string | JSON mapping from standard to provider-specific model names |

Sources: [model/channel.go:20-41](), [model/channel.go:43-53]()

## 3. Supported Channel Types

One API supports over 50 different AI providers and proxy services. Each type is assigned a unique integer identifier.

| Type ID | Provider | Description |
|---------|----------|-------------|
| 1 | OpenAI | Official OpenAI API |
| 3 | Azure | Azure OpenAI Service |
| 14 | Anthropic | Anthropic Claude models |
| 24 | Google Gemini | Google's Gemini models |
| 28 | Mistral AI | Mistral's models |
| 15 | Baidu | Baidu Wenxin/ERNIE models |
| 17 | Ali | Alibaba Tongyi models |
| 50 | OpenAI Compatible | OpenAI-compatible APIs with custom base URL |

> Note: For a complete list of supported channel types, refer to the channel constants files in the codebase.

The system also handles different base URLs for each channel type:

```mermaid
flowchart TD
    subgraph "Channel Type to Base URL Mapping"
        direction LR
        Input["Channel Type"] --> Lookup["ChannelBaseURLs[type]"]
        Lookup --> Check{"Custom BaseURL?"}
        Check -- "Yes" --> UseCustom["Use channel.BaseURL"]
        Check -- "No" --> UseDefault["Use default URL"]
        UseCustom --> Output["Final Base URL"]
        UseDefault --> Output
    end
```

Sources: [relay/channeltype/define.go:3-57](), [relay/channeltype/url.go:3-57](), [web/default/src/constants/channel.constants.js:1-108](), [web/berry/src/constants/ChannelConstants.js:1-278]()

## 4. Channel Testing System

The channel testing system ensures that channels are operational by sending test requests to providers and evaluating their responses.

```mermaid
sequenceDiagram
    participant Admin as "Admin/Scheduler"
    participant TestController as "TestController"
    participant Channel as "Channel Model"
    participant Adapter as "Channel Adapter"
    participant Provider as "AI Provider API"
    
    Admin->>TestController: Initiate test (single/all)
    TestController->>Channel: Get channel details
    TestController->>TestController: Build test request with test prompt
    
    TestController->>Adapter: Init adapter with channel config
    TestController->>Adapter: Convert request format
    
    Adapter->>Provider: Send test request
    Provider->>Adapter: Return response
    
    alt Success Response
        Adapter->>TestController: Process successful response
        TestController->>Channel: Update response time (milliseconds)
    else Error Response
        Adapter->>TestController: Return error message
        TestController->>TestController: Check error type
        alt Should disable channel
            TestController->>Channel: Update status to auto-disabled
        end
    end
    
    TestController->>Admin: Return test result
```

### 4.1 Test Process

1. A test request is created using a configurable prompt
2. The appropriate adapter for the channel type converts the request to provider format
3. The request is sent to the provider using the channel's API key
4. Response time and success/failure are recorded
5. Channels with response times exceeding the threshold can be automatically disabled

### 4.2 Automatic Testing

The system can automatically test all channels at a configurable frequency:

```go
func AutomaticallyTestChannels(frequency int) {
    ctx := context.Background()
    for {
        time.Sleep(time.Duration(frequency) * time.Minute)
        logger.SysLog("testing all channels")
        _ = testChannels(ctx, false, "all")
        logger.SysLog("channel test finished")
    }
}
```

Sources: [controller/channel-test.go:37-305]()

## 5. Channel Balance Monitoring

Channel balance monitoring retrieves and updates the remaining balance for channels, which is used for deciding channel availability and displaying usage information.

```mermaid
flowchart TB
    subgraph "Balance Monitoring System"
        direction TB
        Start[Scheduled Balance Update] --> Loop[Loop through all channels]
        Loop --> CheckType{Is supported type?}
        CheckType -- Yes --> GetBalanceURL[Determine balance API URL]
        GetBalanceURL --> FetchBalance[Fetch balance from provider]
        FetchBalance --> UpdateChannel[Update channel balance]
        UpdateChannel --> CheckBalance{Balance <= 0?}
        CheckBalance -- Yes --> DisableChannel[Disable channel]
        CheckBalance -- No --> Continue[Continue to next channel]
        CheckType -- No --> Continue
        Continue --> Loop
    end
```

Different providers have different balance checking methods:

1. **OpenAI and compatible providers**:
   - Query subscription and usage endpoints
   - Calculate available balance from limits and usage

2. **Provider-specific implementations**:
   - CloseAI, OpenAI-SB, AIProxy, DeepSeek, etc. 
   - Custom API endpoints for each service

3. **Automatic disabling**:
   - Channels with insufficient balance are automatically disabled
   - Administrators are notified of disabled channels

Sources: [controller/channel-billing.go:22-459]()

## 6. Channel Selection and Request Distribution

When a request arrives, One API must select an appropriate channel to handle it:

```mermaid
flowchart TD
    subgraph "Channel Selection Process"
        direction TB
        Start[Request arrives] --> HasChannelID{Has specific channel ID?}
        HasChannelID -- Yes --> GetChannel[Get channel by ID]
        HasChannelID -- No --> Filter[Filter channels by model support]
        Filter --> FilterEnabled[Filter enabled channels]
        FilterEnabled --> SortPriority[Sort by priority]
        SortPriority --> GroupChannels[Group by priority]
        GroupChannels --> RandomSelect[Random selection with weights]
        GetChannel --> ModelMapping{Apply model mapping}
        RandomSelect --> ModelMapping
        ModelMapping --> Use[Use channel for request]
        Use --> Fail{Request fails?}
        Fail -- Yes --> ShouldRetry{Should retry?}
        ShouldRetry -- Yes --> GetAnother[Get another channel]
        GetAnother --> ModelMapping
        ShouldRetry -- No --> Error[Return error]
        Fail -- No --> Success[Return response]
    end
```

### 6.1 Selection Factors

Several factors influence channel selection:

1. **Explicit channel selection**: API clients can request a specific channel
2. **Model support**: Channel must support the requested model
3. **Channel status**: Only enabled channels are considered
4. **Priority**: Channels with higher priority are selected first
5. **Weight**: Within the same priority, weighted random selection is used
6. **Failure handling**: If a request fails, the system can try another channel

### 6.2 Model Mapping

Channels can map standard model names to provider-specific models using the `ModelMapping` field:

```json
{
  "gpt-3.5-turbo": "gpt-35-turbo",
  "gpt-4": "provider-specific-gpt4-name"
}
```

Sources: [model/channel.go:114-125](), [controller/channel-test.go:68-167]()

## 7. Channel Management API

The API provides endpoints for managing channels:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/channel` | GET | List all channels with pagination |
| `/api/channel/search` | GET | Search channels by keyword |
| `/api/channel/:id` | GET | Get channel by ID |
| `/api/channel` | POST | Create new channel |
| `/api/channel` | PUT | Update existing channel |
| `/api/channel/:id` | DELETE | Delete channel |
| `/api/channel/test/:id` | GET | Test specific channel |
| `/api/channel/test` | GET | Test all channels |
| `/api/channel/update_balance/:id` | GET | Update channel balance |
| `/api/channel/update_balance` | GET | Update all channels balance |
| `/api/channel/disabled` | DELETE | Delete all disabled channels |

Sources: [controller/channel.go:13-172](), [controller/channel-test.go:169-295](), [controller/channel-billing.go:376-459]()

## 8. Web Interface

The web interface provides a user-friendly way to manage channels:

```mermaid
flowchart TD
    subgraph "Channel Management Web Interface"
        direction TB
        ChannelsTable[ChannelsTable Component] --> DisplayChannels[Display Channel List]
        DisplayChannels --> PaginatedView[Paginated View]
        DisplayChannels --> Sorting[Sortable Columns]
        DisplayChannels --> Searching[Search Functionality]
        
        Actions[Channel Actions] --> AddChannel[Add Channel]
        Actions --> EditChannel[Edit Channel]
        Actions --> TestChannel[Test Channel]
        Actions --> DeleteChannel[Delete Channel]
        Actions --> EnableDisable[Enable/Disable Channel]
        
        BatchActions[Batch Actions] --> TestAll[Test All Channels]
        BatchActions --> TestDisabled[Test Disabled Channels]
        BatchActions --> DeleteDisabled[Delete Disabled Channels]
        BatchActions --> UpdateAllBalance[Update All Balances]
    end
```

Key features of the web interface:

1. **Channel listing**: View all channels with pagination
2. **Search**: Find channels by ID or name
3. **Sorting**: Sort channels by various attributes
4. **Channel testing**: Test individual or all channels
5. **Balance updating**: Update channel balances
6. **Channel editing**: Modify channel configuration
7. **Status management**: Enable or disable channels

Sources: [web/default/src/components/ChannelsTable.js:1-736]()

## 9. Channel Status Management

Channels can have one of the following statuses:

| Status ID | Name | Description |
|-----------|------|-------------|
| 1 | Enabled | Channel is active and available for requests |
| 2 | Manually Disabled | Administrator has manually disabled the channel |
| 3 | Auto-Disabled | System has automatically disabled the channel due to errors |

The system can automatically disable channels based on:

1. **Excessive response time**: If response time exceeds the configured threshold
2. **Error responses**: If the channel consistently returns errors
3. **Insufficient balance**: If the balance falls below a minimum threshold

```mermaid
stateDiagram-v2
    [*] --> Enabled
    Enabled --> ManuallyDisabled: Admin disables
    Enabled --> AutoDisabled: System detects issues
    ManuallyDisabled --> Enabled: Admin enables
    AutoDisabled --> Enabled: Admin enables or Auto-test passes
```

Sources: [model/channel.go:13-18](), [controller/channel-test.go:245-259]()

## 10. Channel Adapters

The adapter system translates between One API's standard request format and provider-specific formats:

```mermaid
classDiagram
    class Adaptor {
        +Init(meta)
        +GetRequestURL(meta)
        +SetupRequestHeader(context, request, meta)
        +ConvertRequest(context, relayMode, request)
        +ConvertImageRequest(request)
        +DoRequest(context, meta, requestBody)
        +DoResponse(context, response, meta)
        +GetModelList()
        +GetChannelName()
    }
    
    Adaptor <|-- OpenAIAdaptor
    Adaptor <|-- AnthropicAdaptor
    Adaptor <|-- GeminiAdaptor
    Adaptor <|-- AzureAdaptor
    
    OpenAIAdaptor <|-- CompatibleAdaptor

    class CompatibleAdaptor {
        +int ChannelType
    }
```

Adapters handle:
1. **URL construction**: Building the appropriate API endpoint
2. **Request transformation**: Converting to provider-specific format
3. **Authentication**: Adding appropriate auth headers
4. **Response processing**: Parsing provider responses
5. **Error handling**: Standardizing error formats

Sources: [relay/adaptor/openai/adaptor.go:1-139](), [relay/adaptor/openai/compatible.go:1-92]()

## Conclusion

The Channel Management system in One API provides a flexible and robust way to connect to multiple AI providers through a unified interface. It handles the complexity of different provider APIs, authentication methods, and model names, making it easier for users to access a wide range of AI models through a standardized API.

---

# Page: Quota and Billing

# Quota and Billing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controller/token.go](controller/token.go)
- [controller/user.go](controller/user.go)
- [middleware/auth.go](middleware/auth.go)
- [model/redemption.go](model/redemption.go)
- [model/token.go](model/token.go)
- [model/user.go](model/user.go)
- [relay/adaptor/openai/constants.go](relay/adaptor/openai/constants.go)
- [relay/billing/ratio/model.go](relay/billing/ratio/model.go)

</details>



This documentation explains the quota and billing system in One API, which manages usage tracking, quota enforcement, and cost calculations across different AI providers and models. For information about model-specific configurations, please refer to [Model Management](#3.2), and for channel-specific settings, see [Channel Management](#3.3).

## 1. Quota System Overview

One API implements a dual-level quota system that operates at both the user account level and the API token level. This system allows for precise control of resource usage and billing.

```mermaid
graph TD
    User["User Account"] --"has"-->UserQuota["User Quota (Balance)"]
    User --"creates"-->Token["API Token"]
    Token --"may have"-->TokenQuota["Token Quota Limit"]
    
    ApiRequest["API Request"] --"authenticated with"-->Token
    ApiRequest --"consumes from"-->UserQuota
    ApiRequest --"limited by"-->TokenQuota
    
    Admin["Administrator"] --"can increase"-->UserQuota
    RedemptionCode["Redemption Code"] --"increases"-->UserQuota
```

### 1.1 Understanding Quota Units

Quota in One API is measured in standardized units that normalize costs across different AI models and providers:

- Base unit: 1 quota unit = $0.002 worth of API usage (or ¥0.014 at the default exchange rate)
- For text models, quota is generally consumed per 1,000 tokens
- Different models have different rates of consumption based on their cost

When a request is made, quota is deducted from both the token's remaining quota (if not unlimited) and the user's account quota.

Sources: [relay/billing/ratio/model.go:12-17](). [model/user.go:42-54](). [model/token.go:27-37]().

## 2. Quota Consumption Process

The quota consumption process occurs in two phases: pre-consumption and post-consumption.

```mermaid
sequenceDiagram
    participant Client
    participant TokenAuth as "Token Authentication"
    participant QuotaCheck as "Quota Verification"
    participant Relay as "Relay System"
    participant ModelRatio as "Billing Calculator"
    participant AIProvider as "AI Provider API"
    
    Client->>TokenAuth: Request with API token
    TokenAuth->>QuotaCheck: Validate token and quota
    
    Note over QuotaCheck: Check if token and user<br/>have sufficient quota
    
    QuotaCheck->>Relay: Pre-consume estimated quota
    
    Note over Relay,ModelRatio: Calculate estimated<br/>cost based on model ratio
    
    Relay->>AIProvider: Forward request to provider
    AIProvider->>Relay: Return response with actual usage
    
    Note over Relay,ModelRatio: Calculate actual cost<br/>based on input/output tokens
    
    Relay->>QuotaCheck: Post-consume actual quota
    QuotaCheck->>Client: Return response
    
    Note over QuotaCheck: If error occurs, refund<br/>pre-consumed quota
```

### 2.1 Pre-consumption

Before a request is processed, the system pre-consumes an estimated amount of quota:

1. The token's quota is checked (unless unlimited)
2. The user's quota is checked
3. The system temporarily deducts the estimated quota

If either the token or user has insufficient quota, the request is rejected with an appropriate error message.

Sources: [model/token.go:217-236](). [middleware/auth.go:92-151]().

### 2.2 Post-consumption

After the AI provider processes the request, the system calculates the actual usage:

1. The actual tokens consumed (input and output) are counted
2. The quota cost is calculated based on the model's ratio
3. The final quota is deducted (adjusting for the pre-consumed estimate)

If an error occurs during processing, the pre-consumed quota is refunded.

Sources: [model/token.go:282-303]().

## 3. Billing Ratio System

The billing ratio system normalizes costs across different AI models and providers.

```mermaid
graph TD
    ModelRequest["API Request for Specific Model"] --> ModelLookup["Model Lookup"]
    ModelLookup --> Ratio["Retrieve Model Ratio"]
    
    InputTokens["Input Tokens Count"] --> InputCalc["Input Cost Calculation"]
    Ratio --> InputCalc
    
    OutputTokens["Output Tokens Count"] --> OutputCalc["Output Cost Calculation"]
    Ratio --> CompletionRatio["Completion Ratio"]
    CompletionRatio --> OutputCalc
    
    InputCalc --> TotalCost["Total Cost Calculation"]
    OutputCalc --> TotalCost
    
    TotalCost --> QuotaDeduction["Deduct from User/Token Quota"]
```

### 3.1 Model Ratios

Each AI model has a defined ratio that represents its cost per 1,000 tokens. This ratio is defined in the `ModelRatio` map:

| Model Examples | Ratio | Approximate Cost |
|---------------|-------|------------------|
| gpt-3.5-turbo | 0.25  | $0.0005 per 1K tokens |
| gpt-4         | 15    | $0.03 per 1K tokens |
| gpt-4o        | 2.5   | $0.005 per 1K tokens |
| whisper-1     | 15    | $0.03 per 1K tokens |
| claude-3-opus | 15.0 / 1000 * USD | $0.03 per 1K tokens |

The system supports hundreds of models across multiple providers, each with its specific ratio.

Sources: [relay/billing/ratio/model.go:27-621]().

### 3.2 Completion Ratios

For many models, output tokens (completions) cost more than input tokens. The `CompletionRatio` map defines multipliers for output token costs:

| Model | Completion Ratio |
|-------|-----------------|
| gpt-3.5-turbo | 3 |
| gpt-4 | 2 |
| gpt-4o | 4 |
| claude-3 | 5 |

A completion ratio of 3 means output tokens cost 3 times more than input tokens.

Sources: [relay/billing/ratio/model.go:624-835]().

## 4. Quota Management

### 4.1 User Quota Management

Administrators can manage user quota through several methods:

```mermaid
graph LR
    Admin["Administrator"] -->|"AdminTopUp"| UserQuota["User Quota"]
    User["User"] -->|"Redeem Code"| RedemptionSystem["Redemption System"]
    RedemptionSystem -->|"Increase"| UserQuota
    
    subgraph "Database Operations"
        IncreaseUserQuota["IncreaseUserQuota()"]
        DecreaseUserQuota["DecreaseUserQuota()"]
        BatchUpdate["Batch Update System"]
    end
    
    UserQuota -->|"update"| IncreaseUserQuota
    UserQuota -->|"update"| DecreaseUserQuota
    IncreaseUserQuota -->|"optional"| BatchUpdate
    DecreaseUserQuota -->|"optional"| BatchUpdate
```

Users can:
- Check their current quota balance
- View their quota consumption history
- Redeem redemption codes to add quota

Administrators can:
- Directly add quota to user accounts
- Generate redemption codes
- View and manage quota usage across all users

Sources: [controller/user.go:750-816](). [model/user.go:383-404]().

### 4.2 Token Quota Management

Token quota can be managed through the token management interface:

1. Setting a specific quota limit for a token
2. Making a token have unlimited quota (though user quota still applies)
3. Setting expiration dates for tokens

Sources: [controller/token.go:67-257](). [model/token.go:173-215]().

### 4.3 Redemption System

The redemption system allows administrators to create redemption codes that users can redeem for additional quota:

1. Administrators create a code with a specific quota value
2. Users enter the code in the UI or via API
3. The system verifies the code and adds the quota to the user's account

Each redemption code can only be used once and is marked as used after redemption.

Sources: [model/redemption.go:54-90]().

## 5. Implementation Details

### 5.1 Key Data Structures

The quota and billing system is built on these key data structures:

**User Structure (Quota Fields)**
```
User {
    Quota int64        // Available quota balance
    UsedQuota int64    // Total used quota
    Group string       // User group (affects group-specific pricing)
}
```

**Token Structure (Quota Fields)**
```
Token {
    RemainQuota int64     // Remaining quota for this token
    UnlimitedQuota bool   // If true, token has no quota limit
    UsedQuota int64       // Total used quota with this token
    ExpiredTime int64     // When token expires (-1 = never)
}
```

Sources: [model/user.go:34-54](). [model/token.go:23-37]().

### 5.2 Quota Functions

Key functions for quota manipulation:

| Function | Purpose |
|----------|---------|
| `PreConsumeTokenQuota()` | Reserve estimated quota before request |
| `PostConsumeTokenQuota()` | Adjust quota after actual usage is known |
| `IncreaseUserQuota()` | Add quota to a user account |
| `DecreaseUserQuota()` | Remove quota from a user account |
| `GetModelRatio()` | Get the cost ratio for a specific model |
| `GetCompletionRatio()` | Get the completion cost multiplier |

Sources: [model/token.go:217-303](). [model/user.go:383-404](). [relay/billing/ratio/model.go:686-835]().

### 5.3 Batch Updates

For performance reasons, the system can optionally use batch updates to reduce database load:

1. Updates are queued and processed in batches
2. This is controlled by the `BatchUpdateEnabled` configuration
3. Used for both token and user quota updates

Sources: [model/token.go:173-215](). [model/user.go:383-404]().

### 5.4 Quota Alerts

The system can notify users when their quota is running low:

1. When a user's quota falls below a threshold, an email alert can be sent
2. The threshold is configured in `QuotaRemindThreshold`
3. When quota is completely exhausted, additional notifications are sent

Sources: [model/token.go:235-271]().

## 6. Usage Examples

### 6.1 API Request Quota Flow

1. A client makes a request to generate text with GPT-4
2. The system authenticates the token and checks available quota
3. Based on the input size, it pre-consumes an estimated quota amount
4. After the request completes, it calculates the actual usage
5. The final quota is deducted from both token and user quotas
6. Usage is recorded in the logging system

### 6.2 Administrators Adding Quota

Administrators can add quota to a user account through the Admin API:

1. Admin makes a POST request to `/api/user/quota`
2. Request includes user ID, quota amount, and optional remark
3. System validates the admin's permissions
4. Quota is added to the user's account
5. A record is created in the log system

Sources: [controller/user.go:786-816]().

### 6.3 Redemption Code Process

The redemption process works as follows:

1. Admin creates redemption codes with specific quota amounts
2. User enters a redemption code in the UI
3. System verifies the code is valid and unused
4. Quota is added to the user's account
5. Code is marked as used

Sources: [model/redemption.go:54-90]().

## 7. Related Configuration

The quota and billing system interacts with several configuration options:

| Configuration | Purpose |
|---------------|---------|
| `QuotaForNewUser` | Default quota for new user accounts |
| `QuotaForInvitee` | Bonus quota for users who use an invitation code |
| `QuotaForInviter` | Bonus quota for users whose invitation code is used |
| `QuotaRemindThreshold` | Threshold for sending low quota alerts |
| `BatchUpdateEnabled` | Enable batch updates for performance |

Sources: [model/user.go:121-147](). [model/token.go:235-271]().

By implementing this comprehensive quota and billing system, One API ensures accurate tracking and fair distribution of resources while providing appropriate controls for both users and administrators.

---

# Page: Dashboard

# Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/default/src/pages/Channel/index.js](web/default/src/pages/Channel/index.js)
- [web/default/src/pages/Dashboard/Dashboard.css](web/default/src/pages/Dashboard/Dashboard.css)
- [web/default/src/pages/Dashboard/index.js](web/default/src/pages/Dashboard/index.js)
- [web/default/src/pages/Home/index.js](web/default/src/pages/Home/index.js)

</details>



The Dashboard provides a visual overview of system usage statistics within the One API interface. It displays metrics related to API requests, quota consumption, and token usage through interactive charts. This page documents the Dashboard component, its data visualization, and how it processes usage data. For information about user and token management interfaces, see [User and Token Management](#4.2).

## 1. Dashboard Overview

The Dashboard component serves as the primary monitoring interface for One API, allowing users to track their API usage patterns over time. It provides:

1. Daily usage metrics across multiple dimensions (requests, quota, tokens)
2. Model-specific usage statistics over time
3. Visual trends analysis through interactive charts

Sources: [web/default/src/pages/Dashboard/index.js:56-458]()

## 2. Dashboard Architecture

The Dashboard integrates with the One API system as part of the Web UI layer. It retrieves usage data from the backend logging system and renders it using React and Recharts components.

### 2.1. Component Structure

```mermaid
flowchart TD
    subgraph "Dashboard Component"
        DashboardComponent["Dashboard Component"]
        FetchFunction["fetchDashboardData()"]
        DataProcessing["Data Processing Functions"]
        ChartComponents["Chart Components"]
    end
    
    subgraph "External Systems"
        API["API Endpoint
        /api/user/dashboard"]
        LoggingSystem["Logging System"]
        DB[(Database)]
    end
    
    DashboardComponent --> FetchFunction
    FetchFunction --> API
    API --> LoggingSystem
    LoggingSystem --> DB
    
    FetchFunction --> |"response.data"| DataProcessing
    DataProcessing --> |"processed data"| ChartComponents
    
    DataProcessing --> |"timeSeriesData"| LineCharts["Line Charts
    (requests, quota, tokens)"]
    DataProcessing --> |"modelData"| BarChart["Stacked Bar Chart
    (model usage)"]
    
    ChartComponents --> LineCharts
    ChartComponents --> BarChart
```

Sources: [web/default/src/pages/Dashboard/index.js:56-82](), [web/default/src/pages/Dashboard/index.js:235-458]()

### 2.2. Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Dashboard as "Dashboard Component"
    participant API as "API Endpoint"
    participant DB as "Database"
    
    User->>Dashboard: Access dashboard page
    activate Dashboard
    Dashboard->>API: GET /api/user/dashboard
    activate API
    API->>DB: Query usage statistics
    activate DB
    DB-->>API: Return raw usage data
    deactivate DB
    API-->>Dashboard: Return usage data
    deactivate API
    
    Dashboard->>Dashboard: Process timeSeriesData
    Dashboard->>Dashboard: Process modelData
    Dashboard->>Dashboard: Calculate summaryData
    
    Dashboard-->>User: Display usage charts
    deactivate Dashboard
    
    User->>Dashboard: Interact with charts
    Dashboard-->>User: Show tooltips with detailed info
```

Sources: [web/default/src/pages/Dashboard/index.js:65-111](), [web/default/src/pages/Dashboard/index.js:114-195]()

## 3. Dashboard Interface Components

The Dashboard UI consists of multiple visualization components organized into a responsive grid layout. The design emphasizes clarity and accessibility of usage statistics.

### 3.1. UI Layout

```mermaid
flowchart TD
    Dashboard["Dashboard Container"]
    ChartsGrid["Charts Grid (3 columns)"]
    ModelStats["Model Statistics Card"]
    
    Dashboard --> ChartsGrid
    Dashboard --> ModelStats
    
    ChartsGrid --> RequestsChart["Requests Chart
    Line chart showing request count"]
    ChartsGrid --> QuotaChart["Quota Chart
    Line chart showing quota usage"]
    ChartsGrid --> TokensChart["Tokens Chart
    Line chart showing token count"]
    
    ModelStats --> ModelBarChart["Model Usage Breakdown
    Stacked bar chart by model"]
```

Sources: [web/default/src/pages/Dashboard/index.js:235-458](), [web/default/src/pages/Dashboard/Dashboard.css:1-109]()

### 3.2. Usage Statistics Charts

The Dashboard displays three primary line charts:

1. **Requests Chart**: Shows the number of API requests over time
2. **Quota Chart**: Displays quota consumption (in dollars) over time
3. **Tokens Chart**: Visualizes total token usage (prompt + completion) over time

Each chart is interactive with tooltips showing exact values for each date.

Sources: [web/default/src/pages/Dashboard/index.js:239-403]()

### 3.3. Model Usage Breakdown

A stacked bar chart displays token usage broken down by AI model. This allows users to see which models are consuming the most tokens and how usage patterns change over time.

Sources: [web/default/src/pages/Dashboard/index.js:405-456]()

## 4. Data Processing

The Dashboard component processes raw data from the API into formats suitable for visualization. This involves several key transformations.

### 4.1. Data Retrieval

The Dashboard fetches data through an API call to `/api/user/dashboard`, which returns usage statistics from the system's logging database. The data includes:

- Day (date)
- RequestCount (number of API calls)
- Quota (consumption in millionths of a dollar)
- PromptTokens (input tokens)
- CompletionTokens (output tokens)
- ModelName (which AI model was used)

Sources: [web/default/src/pages/Dashboard/index.js:65-82]()

### 4.2. Time Series Processing

Raw data is transformed into a continuous time series, filling in missing dates and aggregating usage metrics for each day:

```mermaid
flowchart LR
    RawData["Raw API Data
    (Sparse timestamps)"]
    
    subgraph "processTimeSeriesData()"
        GetDateRange["Get date range (min/max)"]
        EnsureSevenDays["Ensure minimum 7-day range"]
        GenerateDateMap["Generate map for all dates"]
        AggregateByDate["Aggregate metrics by date"]
    end
    
    ProcessedData["Processed Time Series
    (Complete date sequence)"]
    
    RawData --> GetDateRange
    GetDateRange --> EnsureSevenDays
    EnsureSevenDays --> GenerateDateMap
    GenerateDateMap --> AggregateByDate
    AggregateByDate --> ProcessedData
```

The function `processTimeSeriesData()` transforms the raw data by:
1. Determining the date range (using the last 7 days minimum)
2. Creating entries for all dates in the range
3. Aggregating metrics for each date
4. Converting quota from millionths to dollars

Sources: [web/default/src/pages/Dashboard/index.js:114-153]()

### 4.3. Model Data Processing

For the model usage breakdown, data is processed to support the stacked bar chart format:

```mermaid
flowchart LR
    RawData["Raw API Data"]
    
    subgraph "processModelData()"
        GetDateRange["Get date range"]
        EnsureSevenDays["Ensure minimum 7-day range"]
        GenerateDateMap["Generate map with all models"]
        FillModelUsage["Fill model usage by date"]
    end
    
    ProcessedData["Model Data for Bar Chart"]
    
    RawData --> GetDateRange
    GetDateRange --> EnsureSevenDays
    EnsureSevenDays --> GenerateDateMap
    GenerateDateMap --> FillModelUsage
    FillModelUsage --> ProcessedData
```

The function `processModelData()` creates a structure where:
- Each date has entries for all models (even if they weren't used)
- Token usage (prompt + completion) is calculated for each model
- Dates are sorted chronologically

Sources: [web/default/src/pages/Dashboard/index.js:156-195]()

### 4.4. Summary Calculation

The Dashboard also calculates summary statistics for the current day:

```javascript
{
  todayRequests: Sum of all request counts for today,
  todayQuota: Sum of quota used today (in dollars),
  todayTokens: Sum of prompt and completion tokens used today
}
```

Sources: [web/default/src/pages/Dashboard/index.js:84-111]()

## 5. Chart Configuration and Styling

The Dashboard uses a consistent visual style for all charts, with responsive containers ensuring proper display on different screen sizes.

### 5.1. Chart Configuration

Charts are configured with common settings to ensure visual consistency:

| Configuration | Description |
|---------------|-------------|
| Line Chart Style | White background, rounded corners |
| Line Style | 2px width, no dots except on hover (4px radius) |
| Grid Style | Horizontal grid only, 10% opacity |
| Colors | Requests: #4318FF, Quota: #00B5D8, Tokens: #6C63FF |
| Bar Colors | Rotating palette of 10 colors for model breakdown |
| Tooltips | Custom styling with content based on chart type |
| X-Axis | Date formatting, responsive tick layout |

Sources: [web/default/src/pages/Dashboard/index.js:20-54](), [web/default/src/pages/Dashboard/index.js:220-234]()

### 5.2. Responsive Design

The Dashboard implements responsive design principles to ensure usability across different devices:

- Fluid card layouts that adapt to screen size
- Responsive chart containers with percentage-based dimensions
- Mobile-specific styles for smaller screens
- Grid system that collapses from 3 columns to 1 on mobile devices

Sources: [web/default/src/pages/Dashboard/Dashboard.css:1-85]()

## 6. Internationalization

The Dashboard supports multiple languages through the React i18next library. All text elements use translation keys instead of hardcoded strings, allowing for easy localization.

Translation keys follow a hierarchical pattern, such as:
- `dashboard.charts.requests.title`
- `dashboard.charts.quota.tooltip`
- `dashboard.statistics.title`

Sources: [web/default/src/pages/Dashboard/index.js:57](), [web/default/src/pages/Dashboard/index.js:244-356]()

## 7. Integration with Other Components

The Dashboard is integrated with the broader One API web interface. It shares styling conventions with other components like the Home and Channel pages, maintaining a consistent user experience.

Sources: [web/default/src/pages/Dashboard/Dashboard.css:1-109](), [web/default/src/pages/Home/index.js:61-279](), [web/default/src/pages/Channel/index.js:9-18]()

---

# Page: User and Token Management

# User and Token Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/default/src/components/RedemptionsTable.js](web/default/src/components/RedemptionsTable.js)
- [web/default/src/components/TokensTable.js](web/default/src/components/TokensTable.js)
- [web/default/src/components/UsersTable.js](web/default/src/components/UsersTable.js)
- [web/default/src/pages/User/AddUser.js](web/default/src/pages/User/AddUser.js)
- [web/default/src/pages/User/EditUser.js](web/default/src/pages/User/EditUser.js)

</details>



This document provides detailed information about the User and Token Management components of the One API system. It covers how to manage user accounts, API tokens, and redemption codes through the web interface. For information about the underlying authentication system, see [Authentication & Authorization](#2.2).

## Overview

The User and Token Management system allows administrators to:
1. Create and manage user accounts
2. Generate and control API tokens for accessing AI services
3. Create redemption codes for quota distribution

This system is central to controlling access to the AI services that One API provides.

```mermaid
flowchart TD
    subgraph "User & Token Management"
        UserManagement["User Management"]
        TokenManagement["Token Management"]
        RedemptionManagement["Redemption Management"]
    end
    
    subgraph "Access Control"
        UserAPI["/api/user API"]
        TokenAPI["/api/token API"]
        RedemptionAPI["/api/redemption API"]
        RoleBasedAuth["Role-Based Authorization"]
        QuotaSystem["Quota System"]
    end
    
    subgraph "Client Applications"
        WebUI["Web Interface"]
        ExternalApps["External Applications"]
    end
    
    UserManagement -->|CRUD operations| UserAPI
    TokenManagement -->|CRUD operations| TokenAPI
    RedemptionManagement -->|CRUD operations| RedemptionAPI
    
    UserAPI --> RoleBasedAuth
    UserAPI --> QuotaSystem
    TokenAPI --> QuotaSystem
    RedemptionAPI --> QuotaSystem
    
    WebUI -->|Uses| UserManagement
    WebUI -->|Uses| TokenManagement
    WebUI -->|Uses| RedemptionManagement
    ExternalApps -->|Authenticate via| TokenAPI
```

Sources: [web/default/src/components/UsersTable.js](), [web/default/src/components/TokensTable.js](), [web/default/src/components/RedemptionsTable.js]()

## User Management

### User Properties

Users in One API have the following key properties:

| Property | Description |
|----------|-------------|
| Username | Unique identifier for the user |
| Display Name | User's display name (optional) |
| Password | User's authentication password |
| Group | User group for organizing users (default: "default") |
| Quota | Available API usage quota (in system currency units) |
| Used Quota | Amount of quota consumed |
| Role | User's role in the system |
| Status | User's account status |

### User Roles

The system implements a role-based access control mechanism with the following roles:

| Role Value | Description | Permissions |
|------------|-------------|-------------|
| 1 | Normal User | Standard API access |
| 10 | Admin | User & token management, channel configuration |
| 100 | Super Admin | Full system access, cannot be demoted or deleted |

### User Status

User accounts can have the following statuses:

| Status Value | Description |
|--------------|-------------|
| 1 | Activated | Account is active and can use the system |
| 2 | Banned | Account is disabled and cannot access the system |

### Managing Users

The user management interface provides functionality to:
- View all users with filtering and sorting
- Create new users
- Edit existing users
- Delete users
- Enable/disable users
- Promote/demote users (change roles)

```mermaid
sequenceDiagram
    participant Admin as "Administrator"
    participant UI as "Web Interface"
    participant API as "User API"
    participant DB as "User Database"
    
    note over Admin, DB: User Creation Flow
    Admin->>UI: Fill user details
    UI->>API: POST /api/user
    API->>DB: Create user record
    DB-->>API: Success response
    API-->>UI: Success message
    UI-->>Admin: Confirmation
    
    note over Admin, DB: User Management Flow
    Admin->>UI: Select user action
    alt Edit User
        UI->>API: PUT /api/user
        API->>DB: Update user record
    else Delete User
        UI->>API: POST /api/user/manage (delete)
        API->>DB: Mark user as deleted
    else Change Status
        UI->>API: POST /api/user/manage (enable/disable)
        API->>DB: Update user status
    else Change Role
        UI->>API: POST /api/user/manage (promote/demote)
        API->>DB: Update user role
    end
    DB-->>API: Success response
    API-->>UI: Updated user data
    UI-->>Admin: Confirmation
```

Sources: [web/default/src/components/UsersTable.js:38-417](), [web/default/src/pages/User/AddUser.js:6-81](), [web/default/src/pages/User/EditUser.js:8-211]()

## Token Management

API tokens are the primary means of authenticating requests to the One API system. They allow external applications to access the system's AI capabilities.

### Token Properties

| Property | Description |
|----------|-------------|
| Name | Descriptive name for the token |
| Key | Unique identifier used for authentication |
| Status | Current status of the token |
| Used Quota | Amount of quota consumed through this token |
| Remain Quota | Remaining quota available for this token |
| Unlimited Quota | Boolean indicating if token has unlimited quota |
| Created Time | Token creation timestamp |
| Expired Time | Token expiration timestamp (-1 for never expire) |

### Token Status

Tokens can have the following statuses:

| Status Value | Description |
|--------------|-------------|
| 1 | Enabled | Token is active and can be used |
| 2 | Disabled | Token is inactive and cannot be used |
| 3 | Expired | Token has reached its expiration date |
| 4 | Depleted | Token has exhausted its quota |

### Managing Tokens

The token management interface provides functionality to:
- View all tokens with filtering and sorting
- Create new tokens
- Edit existing tokens
- Delete tokens
- Enable/disable tokens
- Copy tokens in different formats for various client applications

```mermaid
flowchart TD
    subgraph "Token Management System"
        Create["Create Token"]
        Edit["Edit Token"]
        Delete["Delete Token"]
        EnableDisable["Enable/Disable Token"]
        Copy["Copy Token"]
    end
    
    subgraph "Token Storage"
        TokenDB[("Token Database")]
    end
    
    subgraph "Token Usage"
        APIRelay["API Relay System"]
        ClientApps["Client Applications"]
    end
    
    Create -->|"POST /api/token"| TokenDB
    Edit -->|"PUT /api/token"| TokenDB
    Delete -->|"DELETE /api/token/{id}"| TokenDB
    EnableDisable -->|"PUT /api/token/?status_only=true"| TokenDB
    
    TokenDB -->|"Authenticate"| APIRelay
    Copy -->|"Format: sk-{key}"| ClientApps
    ClientApps -->|"Use Token"| APIRelay
    
    subgraph "Token Copy Formats"
        Raw["Raw Format"]
        Next["Next.js Client"]
        AMA["AMA Client"]
        OpenCat["OpenCat Client"]
        Lobe["LobeChat Client"]
    end
    
    Copy --> Raw
    Copy --> Next
    Copy --> AMA
    Copy --> OpenCat
    Copy --> Lobe
```

Sources: [web/default/src/components/TokensTable.js:64-544]()

### Token Integration with Client Applications

One API supports integration with various client applications through different token formats:

| Client | Format | Description |
|--------|--------|-------------|
| Raw | `sk-{key}` | Basic token format |
| Next.js | URL with settings | Configured URL with token and server address |
| AMA | `ama://set-api-key?server={server}&key=sk-{key}` | Deep link format for AMA client |
| OpenCat | `opencat://team/join?domain={server}&token=sk-{key}` | Deep link format for OpenCat client |
| LobeChat | URL with keyVaults settings | Configured URL with token and base URL |

Sources: [web/default/src/components/TokensTable.js:67-80](), [web/default/src/components/TokensTable.js:134-168]()

## Redemption Code Management

Redemption codes allow administrators to distribute quota to users. Users can redeem these codes to add quota to their accounts.

### Redemption Code Properties

| Property | Description |
|----------|-------------|
| Name | Descriptive name for the redemption code |
| Key | Unique code that users enter to redeem |
| Status | Current status of the redemption code |
| Quota | Amount of quota provided when redeemed |
| Created Time | Code creation timestamp |
| Redeemed Time | Timestamp when the code was redeemed (null if not redeemed) |

### Redemption Code Status

Redemption codes can have the following statuses:

| Status Value | Description |
|--------------|-------------|
| 1 | Unused | Code is active and available for redemption |
| 2 | Disabled | Code is inactive and cannot be redeemed |
| 3 | Used | Code has been redeemed |

### Managing Redemption Codes

The redemption code management interface provides functionality to:
- View all redemption codes with filtering and sorting
- Create new redemption codes
- Edit existing redemption codes
- Delete redemption codes
- Enable/disable redemption codes
- Copy redemption codes for distribution

```mermaid
sequenceDiagram
    participant Admin as "Administrator"
    participant User as "User"
    participant UI as "Web Interface"
    participant API as "API"
    participant DB as "Database"
    
    note over Admin, DB: Redemption Code Creation
    Admin->>UI: Create redemption code
    UI->>API: POST /api/redemption
    API->>DB: Store redemption code
    DB-->>API: Success
    API-->>UI: Code created
    UI-->>Admin: Display code
    Admin->>User: Distribute code
    
    note over User, DB: Redemption Process
    User->>UI: Enter redemption code
    UI->>API: POST /api/redemption/redeem
    API->>DB: Verify code validity
    alt Valid Code
        API->>DB: Mark code as used
        API->>DB: Add quota to user
        DB-->>API: Success
        API-->>UI: Quota added
        UI-->>User: Success message
    else Invalid Code
        DB-->>API: Invalid code
        API-->>UI: Error message
        UI-->>User: Error notification
    end
```

Sources: [web/default/src/components/RedemptionsTable.js:58-375]()

## Quota Management

Quota is the currency system within One API that limits and tracks API usage. It's a fundamental component of both user and token management.

### Quota Properties

| Entity | Quota Properties |
|--------|------------------|
| User | Total quota, Used quota |
| Token | Remaining quota, Used quota, Unlimited quota flag |
| Redemption | Quota amount |

### Quota Management Operations

- Administrators can set user quota
- Tokens draw from user quota
- Redemption codes can add quota to user accounts
- Quota is consumed based on API usage and model pricing

Sources: [web/default/src/components/UsersTable.js:270-288](), [web/default/src/components/TokensTable.js:402-408](), [web/default/src/components/RedemptionsTable.js:269]()

## Management Interface Components

The web interface provides several key components for managing users, tokens, and redemption codes:

1. **Table Components**:
   - UsersTable: Displays and manages user accounts
   - TokensTable: Displays and manages API tokens
   - RedemptionsTable: Displays and manages redemption codes

2. **Form Components**:
   - AddUser: Form for creating new users
   - EditUser: Form for editing user details
   - Similar forms exist for tokens and redemption codes

3. **Common Features**:
   - Pagination for handling large numbers of records
   - Search functionality for finding specific items
   - Sorting by various attributes
   - Action buttons for management operations

Sources: [web/default/src/components/UsersTable.js](), [web/default/src/components/TokensTable.js](), [web/default/src/components/RedemptionsTable.js](), [web/default/src/pages/User/AddUser.js](), [web/default/src/pages/User/EditUser.js]()

## Integration with Other System Components

The User and Token Management system integrates with several other components of the One API system:

1. **Authentication System**: Uses user accounts and tokens for authentication
2. **Quota System**: Manages and tracks quota consumption
3. **Relay System**: Authenticates API requests using tokens
4. **Logging System**: Records token usage and quota consumption
5. **Channel Management**: Channels are accessed through authenticated requests

For more details on how these systems integrate, see the relevant documentation sections ([Authentication & Authorization](#2.2), [Relay System](#3.1), [Quota and Billing](#3.4)).

---

# Page: Channel Configuration

# Channel Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/berry/src/views/Channel/type/Config.js](web/berry/src/views/Channel/type/Config.js)
- [web/default/src/pages/Channel/EditChannel.js](web/default/src/pages/Channel/EditChannel.js)

</details>



This page documents the process of configuring AI provider channels within One API. Channels are the connections to external AI providers (like OpenAI, Azure, Anthropic, etc.) that process API requests. For information about relay system mechanics, see [Relay System](#3.1), and for model management details, see [Model Management](#3.2).

## 1. Channel Structure Overview

Channels in One API serve as abstracted connections to different AI service providers. Each channel represents a set of configurations that determine how requests are routed to a specific external API.

```mermaid
classDiagram
    class "Channel" {
        id: int
        name: string
        type: int
        key: string
        base_url: string
        models: string[]
        groups: string[]
        model_mapping: JSON
        system_prompt: string
        other: string
        config: JSON
    }
    
    "Channel" --> "ChannelType"
    "Channel" --> "Models": supports
    "Channel" --> "UserGroups": accessible by
    
    class "ChannelType" {
        OpenAI
        Azure OpenAI
        Anthropic
        Google AI
        Baidu
        And others...
    }
```

Sources: [web/default/src/pages/Channel/EditChannel.js:41-51](), [web/berry/src/views/Channel/type/Config.js:1-39]()

## 2. Adding and Editing Channels

Channels can be created and managed through the web interface, allowing administrators to connect to various AI providers.

```mermaid
flowchart TD
    A["Start"] --> B["Navigate to Channel Management"]
    B --> C["Click 'New Channel' or Edit Existing"]
    C --> D["Select Channel Type"]
    D --> E["Enter Basic Information"]
    E --> F["Configure Provider-Specific Settings"]
    F --> G["Select Supported Models"]
    G --> H["Assign User Groups"]
    H --> I["Set Advanced Options"]
    I --> J["Save Configuration"]
    J --> K["Test Channel"]
```

Sources: [web/default/src/pages/Channel/EditChannel.js:30-230]()

## 3. Core Channel Properties

Every channel requires the following basic configuration properties:

| Property | Description | Example |
|----------|-------------|---------|
| Name | Unique identifier for the channel | "OpenAI Production" |
| Type | Provider type (numeric code) | 1 (OpenAI) |
| Key | Authentication credentials | API key or formatted credentials |
| Models | Supported AI models | ["gpt-3.5-turbo", "gpt-4"] |
| Groups | User groups with access | ["default", "premium"] |

Additional properties may be required depending on the channel type:

| Property | Description | Used by |
|----------|-------------|---------|
| Base URL | API endpoint or proxy URL | Various providers |
| Other | Provider-specific parameters | Version info, plugin params, etc. |
| Model Mapping | Request-to-actual model mapping | All providers |
| System Prompt | Default system message | All providers |
| Config | Extended configuration JSON | AWS, Google, etc. |

Sources: [web/default/src/pages/Channel/EditChannel.js:41-51](), [web/berry/src/views/Channel/type/Config.js:1-39]()

## 4. Channel Types and Provider-Specific Settings

One API supports numerous AI providers, each with unique configuration requirements.

```mermaid
graph TD
    subgraph "Channel Types"
        ChannelType1["1: OpenAI"]
        ChannelType3["3: Azure OpenAI"]
        ChannelType14["14: Anthropic"]
        ChannelType15["15: Baidu ERNIE"]
        ChannelType16["16: Zhipu GLM"]
        ChannelType17["17: Alibaba Qwen"]
        ChannelType18["18: Xunfei SparkDesk"]
        ChannelTypes["Others..."]
    end
    
    subgraph "Provider-Specific Requirements"
        AzureConfig["Azure OpenAI
        - AZURE_OPENAI_ENDPOINT
        - API Version"]
        
        BaiduConfig["Baidu ERNIE
        - APIKey|SecretKey format"]
        
        XunfeiConfig["Xunfei SparkDesk
        - APPID|APISecret|APIKey format
        - Version number"]
        
        AWSConfig["AWS Claude
        - Region
        - Access Key
        - Secret Key"]
        
        OtherConfigs["Other providers..."]
    end
    
    ChannelType3 --> AzureConfig
    ChannelType15 --> BaiduConfig
    ChannelType18 --> XunfeiConfig
    ChannelType33 --> AWSConfig
```

Sources: [web/default/src/pages/Channel/EditChannel.js:297-666](), [web/berry/src/views/Channel/type/Config.js:41-231]()

### 4.1 Key Authentication Formats

Many providers require specific authentication formats:

| Provider | Type | Key Format | Example |
|----------|------|------------|---------|
| OpenAI | 1 | API Key | sk-abcdefg123456 |
| Azure OpenAI | 3 | API Key | abc123def456 |
| Baidu ERNIE | 15 | APIKey\|SecretKey | abcdefg\|1234567 |
| Xunfei | 18 | APPID\|APISecret\|APIKey | appid\|secret\|key |
| Tencent | 23 | AppId\|SecretId\|SecretKey | appid\|secretid\|secretkey |
| AWS Claude | 33 | Uses separate configuration | - |

Sources: [web/default/src/pages/Channel/EditChannel.js:15-27](), [web/berry/src/views/Channel/type/Config.js:41-231]()

### 4.2 Azure OpenAI Specific Configuration

Azure OpenAI requires additional configuration compared to standard OpenAI:

- AZURE_OPENAI_ENDPOINT (base_url)
- API Version (other)
- Note: Model deployment names must match model names

Sources: [web/default/src/pages/Channel/EditChannel.js:301-336]()

### 4.3 Cloud Provider Configurations

Some providers like AWS and Google Vertex AI require more complex configurations:

| Provider | Type | Configuration Fields |
|----------|------|---------------------|
| AWS Claude | 33 | Region, Access Key, Secret Key |
| Google Vertex AI | 42 | Region, Project ID, Application Default Credentials |
| Cloudflare | 37 | Account ID |
| Coze | 34 | User ID |

Sources: [web/default/src/pages/Channel/EditChannel.js:524-596](), [web/berry/src/views/Channel/type/Config.js:163-227]()

## 5. Model Configuration

Each channel supports specific AI models based on its provider type. Configuring the correct models is essential for proper request routing.

### 5.1 Default Models by Provider

The system pre-populates default models for each provider type:

| Provider | Default Models |
|----------|----------------|
| Anthropic | claude-instant-1, claude-2, claude-2.0, claude-2.1 |
| Baidu | ERNIE-Bot, ERNIE-Bot-turbo, ERNIE-Bot-4, Embedding-V1 |
| Zhipu | glm-4, glm-4v, glm-3-turbo, chatglm_turbo, chatglm_pro, chatglm_std, chatglm_lite |
| Alibaba | qwen-turbo, qwen-plus, qwen-max, qwen-max-longcontext, text-embedding-v1 |
| Xunfei | SparkDesk, SparkDesk-v1.1, SparkDesk-v2.1, SparkDesk-v3.1, etc. |

Sources: [web/berry/src/views/Channel/type/Config.js:52-230]()

### 5.2 Model Selection Interface

The web interface provides multiple ways to configure models:

1. Fill with default models for the provider
2. Fill with all available models
3. Clear all models
4. Add custom models

Sources: [web/default/src/pages/Channel/EditChannel.js:417-489]()

## 6. Model Mapping

Model mapping allows you to translate between the model names requested by clients and the model names expected by the provider.

```mermaid
graph LR
    subgraph "Request"
        ClientModel["Client Requested Model
        e.g., gpt-3.5-turbo-0301"]
    end
    
    subgraph "Model Mapping"
        MappingProcess["JSON Mapping
        {'gpt-3.5-turbo-0301': 'gpt-3.5-turbo'}"]
    end
    
    subgraph "Provider"
        ProviderModel["Actual Provider Model
        e.g., gpt-3.5-turbo"]
    end
    
    ClientModel --> MappingProcess
    MappingProcess --> ProviderModel
```

Example model mapping:
```json
{
  "gpt-3.5-turbo-0301": "gpt-3.5-turbo",
  "gpt-4-0314": "gpt-4",
  "gpt-4-32k-0314": "gpt-4-32k"
}
```

This is particularly useful for:
- Mapping deprecated model versions to current ones
- Creating custom model names that map to actual models
- Supporting model names that differ between One API and the provider

Sources: [web/default/src/pages/Channel/EditChannel.js:9-13](), [web/default/src/pages/Channel/EditChannel.js:490-507]()

## 7. User Group Assignment

Channels can be assigned to specific user groups, controlling which users can access which AI providers.

### 7.1 User Group Configuration

- Each channel can be assigned to one or more groups
- Default group is "default"
- Custom groups can be created as needed
- Groups assigned to a channel determine which users can access that channel through their group membership

Sources: [web/default/src/pages/Channel/EditChannel.js:281-296]()

## 8. System Prompts

System prompts are predefined messages sent at the beginning of a conversation. They can be configured per channel to:

- Set behavior defaults for all models on that channel
- Enforce compliance policies
- Customize AI assistant personas
- Add context for specific use cases

The system prompt field supports plain text entry and is sent with every request to applicable models on the channel.

Sources: [web/default/src/pages/Channel/EditChannel.js:508-521]()

## 9. Advanced Options

### 9.1 Base URLs and Proxy Configuration

Many channel types support custom base URLs for:

- Self-hosted or private instances
- Regional endpoints
- Proxy services (like Cloudflare)
- Custom API gateways

Sources: [web/default/src/pages/Channel/EditChannel.js:651-666](), [web/default/src/pages/Channel/EditChannel.js:337-351]()

### 9.2 Batch Configuration

When creating channels (not during editing), there's an option to configure multiple channels at once by entering multiple API keys separated by newlines.

Sources: [web/default/src/pages/Channel/EditChannel.js:597-627](), [web/default/src/pages/Channel/EditChannel.js:643-650]()

## 10. Channel Management Workflow

```mermaid
stateDiagram-v2
    [*] --> Configure
    Configure --> Test
    Test --> Active
    Test --> Failed
    Failed --> Configure
    Active --> Disabled
    Disabled --> Configure
    Disabled --> Active
    Active --> [*]
    
    state Configure {
        [*] --> SetBasicInfo
        SetBasicInfo --> SetProviderSpecific
        SetProviderSpecific --> SetModels
        SetModels --> SetGroups
        SetGroups --> SetAdvanced
        SetAdvanced --> [*]
    }
```

Sources: [web/default/src/pages/Channel/EditChannel.js:30-698]()

## 11. Troubleshooting Channel Configuration

Common issues when configuring channels include:

| Issue | Solution |
|-------|----------|
| Authentication failures | Verify API key format and validity |
| Missing models | Ensure models are correctly selected for the channel |
| Invalid model mapping | Check JSON syntax and mapping correctness |
| Base URL errors | Verify URL format (remove trailing slashes) |
| Version compatibility | Check API version compatibility with selected models |

For monitoring channel performance and errors, see [Logs and Monitoring](#4.4).

Sources: [web/default/src/pages/Channel/EditChannel.js:180-207]()

---

# Page: Logs and Monitoring

# Logs and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controller/log.go](controller/log.go)
- [controller/redemption.go](controller/redemption.go)
- [model/log.go](model/log.go)
- [web/default/src/App.js](web/default/src/App.js)
- [web/default/src/components/LogsTable.js](web/default/src/components/LogsTable.js)
- [web/default/src/helpers/render.js](web/default/src/helpers/render.js)
- [web/default/src/pages/Redemption/EditRedemption.js](web/default/src/pages/Redemption/EditRedemption.js)
- [web/default/src/pages/Token/EditToken.js](web/default/src/pages/Token/EditToken.js)
- [web/default/src/pages/Token/index.js](web/default/src/pages/Token/index.js)

</details>



The One API system includes a comprehensive logging and monitoring system that tracks usage, quota consumption, administrative actions, and system events. This page explains how logs are structured, stored, retrieved, and displayed in the web interface, as well as how they support monitoring of system usage and performance.

## Log Structure and Types

The logging system captures various types of events in a structured format. Each log entry contains detailed information about the event, including user information, quota usage, timestamps, and performance metrics.

### Log Data Structure

```mermaid
classDiagram
    class "Log" {
        +int Id
        +int UserId
        +int64 CreatedAt
        +int Type
        +string Content
        +string Username
        +string TokenName
        +string ModelName
        +int Quota
        +int PromptTokens
        +int CompletionTokens
        +int ChannelId
        +string RequestId
        +int64 ElapsedTime
        +bool IsStream
        +bool SystemPromptReset
    }
    
    class "LogType" {
        +LogTypeUnknown = 0
        +LogTypeTopup = 1
        +LogTypeConsume = 2
        +LogTypeManage = 3
        +LogTypeSystem = 4
        +LogTypeTest = 5
    }
    
    "Log" --> "LogType" : has
```

Sources: [model/log.go:15-32](), [model/log.go:34-41]()

The Log model includes fields that track:

- **Basic information**: ID, user ID, creation timestamp, and log type
- **Related entities**: Username, token name, and model name
- **Quota metrics**: Consumed quota, prompt tokens, and completion tokens 
- **Performance data**: Request ID, elapsed time, and channel ID
- **Behavior flags**: Stream mode and system prompt reset indicators

### Log Types

The system categorizes logs into five main types:

| Log Type | ID | Description |
|----------|------|-------------|
| Topup | 1 | Records when quota is added to user accounts |
| Consume | 2 | Records API usage and quota consumption |
| Manage | 3 | Tracks administrative actions |
| System | 4 | System-level events and operations |
| Test | 5 | Records test operations (e.g., channel testing) |

Sources: [model/log.go:34-41]()

## Log Recording Process

The system automatically records logs during various operations, ensuring all relevant activities are captured for monitoring and analysis.

```mermaid
sequenceDiagram
    participant "API Request" as Request
    participant "Controller" as Controller
    participant "Log Recording" as Logger
    participant "Log DB" as LogDB
    
    Request->>Controller: Make API call
    Controller->>Logger: RecordLog/RecordConsumeLog
    Logger->>Logger: Prepare log data
    Logger->>LogDB: Create log record
    
    Note over Logger,LogDB: Different recording functions for<br>different log types
```

Sources: [model/log.go:43-94]()

### Log Recording Functions

The system provides specialized functions for recording different types of logs:

1. **RecordLog**: General-purpose logging for various actions
2. **RecordTopupLog**: Records quota additions with specific quota amounts
3. **RecordConsumeLog**: Records API usage with detailed token and quota consumption
4. **RecordTestLog**: Records test operations with relevant test metadata

Each function properly formats the log data and stores it in the database for later retrieval.

Sources: [model/log.go:54-94]()

## Log Retrieval and Analysis

The system provides robust capabilities for retrieving and analyzing logs through various filtering and aggregation methods.

```mermaid
flowchart TD
    A["Log Query API"] --> B{"User Role"}
    B -->|"Admin"| C["GetAllLogs()"]
    B -->|"Regular User"| D["GetUserLogs()"]
    
    C --> E["Apply Filters"]
    D --> E
    
    E --> F["Type Filter"]
    E --> G["Date Range Filter"]
    E --> H["Model Filter"]
    E --> I["User/Token Filter"]
    E --> J["Channel Filter"]
    
    F --> K["Query Database"]
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["Return Filtered Logs"]
```

Sources: [model/log.go:96-155](), [controller/log.go:12-102]()

### Log Filtering Capabilities

Logs can be filtered by:
- Log type (topup, consume, manage, etc.)
- Date range (start and end timestamps)
- Model name
- Username
- Token name
- Channel ID

These filters can be combined to narrow down the log entries to exactly what's needed for analysis.

### Usage Statistics

The system can calculate usage statistics from log data:

- **SumUsedQuota**: Calculates total quota consumed over a period
- **SumUsedToken**: Calculates total tokens used (prompts + completions)
- **SearchLogsByDayAndModel**: Groups usage statistics by day and model

These functions support monitoring usage patterns and billing requirements.

Sources: [model/log.go:158-251](), [controller/log.go:104-144]()

## Web Interface for Logs

The web interface provides a comprehensive view of system logs with powerful filtering, sorting, and analysis features.

### Log Viewing and Filtering

The LogsTable component provides:

1. **Comprehensive filtering**:
   - Date range selection
   - Model and token filtering
   - User filtering (for admins)
   - Channel filtering
   - Log type selection

2. **Advanced log display**:
   - Color-coded log types for easy identification
   - Performance indicators (response time)
   - Quota usage visualization
   - Token consumption breakdown

3. **Interactive features**:
   - Sorting by any column
   - Pagination for large result sets
   - Click-to-copy for request IDs
   - Summary statistics display

Sources: [web/default/src/components/LogsTable.js:132-611]()

### Log Table Visual Structure

```mermaid
graph TD
    subgraph "LogsTable Component"
        A["Filter Controls"] --> B["Log Type Selector"]
        A --> C["Date Range Selector"]
        A --> D["Model/Token Filter"]
        A --> E["Username Filter (admin)"]
        A --> F["Channel Filter (admin)"]
        
        G["Data Table"] --> H["Time Column"]
        G --> I["Type Column"]
        G --> J["Model Column"]
        G --> K["User/Token Columns"]
        G --> L["Quota Columns"]
        G --> M["Detail Column"]
        
        N["Summary Statistics"] --> O["Total Quota Used"]
        
        P["Table Controls"] --> Q["Refresh Button"]
        P --> R["Pagination"]
        P --> S["Sort Controls"]
    end
```

Sources: [web/default/src/components/LogsTable.js:311-608]()

## Monitoring Capabilities

The logging system enables monitoring of several critical aspects of the One API system.

### Usage Monitoring

Administrators can monitor:
- Overall system usage
- Per-user consumption
- Per-model usage patterns
- Channel utilization
- Quota consumption trends

This information helps in capacity planning and identifying potential misuse.

### Performance Monitoring

Each log entry includes performance data:
- **ElapsedTime**: Response time in milliseconds
- Color-coded performance indicators in the UI (green for fast, red for slow)

This helps identify performance bottlenecks and troubleshoot slow requests.

```mermaid
flowchart LR
    A["Log Collection"] -->|"Store"| B["Log Database"]
    B -->|"Query"| C["Web Interface"]
    
    subgraph "Monitoring Functions"
        C -->|"Filter & Display"| D["Usage Monitoring"]
        C -->|"Filter & Display"| E["Performance Monitoring"]
        C -->|"Filter & Display"| F["Error Tracking"]
        C -->|"Calculate"| G["Usage Statistics"]
    end
    
    G -->|"Show"| H["Quota Usage"]
    G -->|"Show"| I["Token Consumption"]
```

Sources: [web/default/src/components/LogsTable.js:90-128](), [model/log.go:158-184]()

## Log Maintenance

The system includes functionality to maintain the log database by removing old logs to prevent excessive growth.

### Log Deletion

The `DeleteOldLog` function allows administrators to remove logs older than a specified timestamp. This helps manage database size and maintain system performance.

Sources: [model/log.go:211-214](), [controller/log.go:146-169]()

## Integration with Other Systems

The logging system is tightly integrated with other components of One API:

1. **User Management**: Logs are associated with users and can be filtered by username
2. **Token Management**: Token usage is tracked and linked to specific tokens
3. **Channel Management**: Channel performance and usage is logged
4. **Billing System**: Quota consumption is recorded for billing purposes

This integration ensures comprehensive monitoring across the entire system.

Sources: [model/log.go:15-32](), [web/default/src/components/LogsTable.js:132-611]()

## Conclusion

The Logs and Monitoring system in One API provides comprehensive tracking and analysis capabilities. It helps administrators monitor system usage, performance, and user behavior, while also providing users with visibility into their own API usage and quota consumption.

The system's flexible filtering, detailed logging, and intuitive web interface make it a powerful tool for troubleshooting issues, analyzing usage patterns, and ensuring proper system operation.

---

# Page: API Provider Adaptors

# API Provider Adaptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [relay/adaptor/openai/adaptor.go](relay/adaptor/openai/adaptor.go)
- [relay/adaptor/openai/compatible.go](relay/adaptor/openai/compatible.go)
- [relay/adaptor/openrouter/constants.go](relay/adaptor/openrouter/constants.go)
- [relay/channeltype/define.go](relay/channeltype/define.go)
- [relay/channeltype/url.go](relay/channeltype/url.go)
- [web/air/src/constants/channel.constants.js](web/air/src/constants/channel.constants.js)
- [web/berry/src/constants/ChannelConstants.js](web/berry/src/constants/ChannelConstants.js)
- [web/default/src/constants/channel.constants.js](web/default/src/constants/channel.constants.js)

</details>



The API Provider Adaptors system in One API enables communication with a wide variety of AI service providers through a single, unified interface. This system serves as a translation layer, converting between the standardized OpenAI-compatible API format used internally and the various formats required by different AI providers.

For information about how One API relays requests to these providers, see [Relay System](#3.1). For details on how models are defined and registered, see [Model Management](#3.2).

## Architecture Overview

The adaptor system sits between the relay component and the external API providers, performing critical format conversion in both directions:

```mermaid
flowchart TB
    subgraph "One API System"
        Client[Client Applications]
        Middleware[Relay Middleware]
        Relay[Relay Controller]
        RelayHelper[Relay Helper]
        
        Client --> |API Request| Middleware
        Middleware --> |Forward Request| Relay
        Relay --> |Pre-process Request| RelayHelper
    end
    
    subgraph "Adaptor System"
        AdaptorManager["AdaptorManager (Factory)"]
        
        subgraph "Adaptors"
            OpenAIAdaptor["OpenAI Adaptor"]
            AnthropicAdaptor["Anthropic Adaptor"]
            GeminiAdaptor["Google AI Adaptor"]
            ChineseModelsAdaptor["Chinese Models Adaptor"]
            OtherAdaptors["Other Adaptors"]
        end
        
        RelayHelper --> |"Get Adaptor"| AdaptorManager
        AdaptorManager --> |"Create Appropriate Adaptor"| Adaptors
        
        OpenAIAdaptor -.-> |"Implements Interface"| AdaptorInterface["Adaptor Interface"]
        AnthropicAdaptor -.-> |"Implements Interface"| AdaptorInterface
        GeminiAdaptor -.-> |"Implements Interface"| AdaptorInterface
        ChineseModelsAdaptor -.-> |"Implements Interface"| AdaptorInterface
        OtherAdaptors -.-> |"Implements Interface"| AdaptorInterface
    end
    
    subgraph "External API Providers"
        OpenAI["OpenAI API"]
        Azure["Azure OpenAI"]
        Anthropic["Anthropic Claude"]
        Google["Google AI Models"]
        Chinese["Chinese AI Models"]
        Others["Other Providers"]
    end
    
    OpenAIAdaptor --> |"API Request"| OpenAI
    OpenAIAdaptor --> |"API Request"| Azure
    AnthropicAdaptor --> |"API Request"| Anthropic
    GeminiAdaptor --> |"API Request"| Google
    ChineseModelsAdaptor --> |"API Request"| Chinese
    OtherAdaptors --> |"API Request"| Others
    
    OpenAI --> |"API Response"| OpenAIAdaptor
    Azure --> |"API Response"| OpenAIAdaptor
    Anthropic --> |"API Response"| AnthropicAdaptor
    Google --> |"API Response"| GeminiAdaptor
    Chinese --> |"API Response"| ChineseModelsAdaptor
    Others --> |"API Response"| OtherAdaptors
    
    Adaptors --> |"Standardized Response"| RelayHelper
    RelayHelper --> |"Return Response"| Relay
    Relay --> |"Return Response"| Middleware
    Middleware --> |"API Response"| Client
```

Sources: [relay/adaptor/openai/adaptor.go:1-140]()

## Request and Response Flow

The adaptor system handles both the transformation of incoming requests to provider-specific formats and the conversion of provider responses back to the standard format:

```mermaid
sequenceDiagram
    participant Client
    participant Relay as Relay Controller
    participant Adaptor as Provider Adaptor
    participant Provider as AI Service Provider
    
    Client->>Relay: OpenAI-compatible API request
    
    Relay->>Relay: Determine target provider channel
    
    Relay->>Adaptor: Forward request for conversion
    
    Adaptor->>Adaptor: Convert URL path
    Adaptor->>Adaptor: Setup request headers
    Adaptor->>Adaptor: Transform request body
    
    Adaptor->>Provider: Send provider-specific request
    
    Provider->>Adaptor: Provider-specific response
    
    Adaptor->>Adaptor: Convert response format
    Adaptor->>Adaptor: Calculate token usage
    
    Adaptor->>Relay: Return standardized response
    
    Relay->>Client: OpenAI-compatible API response
```

Sources: [relay/adaptor/openai/adaptor.go:25-139]()

## Supported Providers

One API supports a wide range of AI service providers, classified into several categories:

1. **OpenAI and Direct Compatible**: Providers that use the OpenAI API format with minimal or no modifications
2. **OpenAI Compatible with Adaptations**: Providers that follow OpenAI API patterns but require some transformation
3. **Non-OpenAI Interface**: Providers with entirely different API structures requiring full transformation
4. **Proxy Services**: Services that already proxy OpenAI and similar APIs
5. **Knowledge Base Systems**: Specialized knowledge retrieval systems

### Provider Categories

| Category | Description | Examples |
|----------|-------------|----------|
| OpenAI Compatible | Direct OpenAI API format or minimal changes | OpenAI, Azure OpenAI, Groq, Mistral AI |
| Chinese AI Models | Major Chinese AI providers | Baidu, Alibaba, Tencent, Xunfei, Zhipu |
| Google AI | Google's AI services | PaLM2, Gemini |
| Anthropic | Anthropic's Claude models | Claude, Claude Instant |
| Other Commercial | Other commercial AI services | Cohere, DeepL, Moonshot |
| Self-hosted | Local AI deployment options | Ollama |
| Proxy Services | Services that proxy other AI providers | API2D, OpenRouter |

Sources: [web/default/src/constants/channel.constants.js:1-108](), [relay/channeltype/define.go:3-57]()

## Channel Type System

The One API channel type system uses numeric identifiers to manage the various provider integrations:

```mermaid
graph TD
    subgraph "Channel Type System"
        ChannelType["Channel Type ID (int)"]
        ChannelName["Channel Name (string)"]
        BaseURL["Base URL (string)"]
        
        ChannelType --> |"Determines"| ChannelName
        ChannelType --> |"Determines"| BaseURL
        ChannelType --> |"Creates"| Adaptor["Appropriate Adaptor"]
    end
    
    subgraph "Adaptor Implementation"
        Adaptor --> |"Implements"| GetRequestURL["GetRequestURL()"]
        Adaptor --> |"Implements"| SetupRequestHeader["SetupRequestHeader()"]
        Adaptor --> |"Implements"| ConvertRequest["ConvertRequest()"]
        Adaptor --> |"Implements"| DoRequest["DoRequest()"]
        Adaptor --> |"Implements"| DoResponse["DoResponse()"]
    end
    
    subgraph "Model Management"
        ModelRegistry["Model Registry"]
        ModelList["Provider Model List"]
        ModelMapping["Model Name Mapping"]
        
        ChannelType --> |"Associated with"| ModelList
        ModelList --> |"Registered in"| ModelRegistry
        ModelMapping --> |"Maps to"| ModelList
    end
```

Sources: [relay/channeltype/define.go:3-57](), [relay/channeltype/url.go:3-63](), [relay/adaptor/openai/adaptor.go:25-139]()

## Key Provider Adaptors

One API includes adaptors for major AI service providers:

### OpenAI and Compatible Providers

The OpenAI adaptor is the reference implementation and handles requests for OpenAI and compatible services. Many other provider adaptors extend or modify this base functionality.

Key compatible providers include:
- Azure OpenAI
- Mistral AI
- Groq
- Together.ai
- Cohere

Sources: [relay/adaptor/openai/compatible.go:26-44]()

### Anthropic Claude Adaptor

Handles communication with Anthropic's Claude models, transforming the OpenAI format to Anthropic's message format.

### Google AI Adaptors

Support for Google's AI models is implemented through dedicated adaptors:
- PaLM2 adaptor
- Gemini adaptor
- Gemini OpenAI-compatible format adaptor

### Chinese AI Model Adaptors

One API provides specialized adaptors for Chinese language models:
- Baidu (文心千帆)
- Alibaba (通义千问)
- Xunfei (星火认知)
- Zhipu (ChatGLM)
- Tencent (混元)
- Baichuan
- Minimax

Sources: [web/default/src/constants/channel.constants.js:31-71]()

## Adaptor Implementation Details

### Request URL Construction

Adaptors determine the appropriate API endpoint URL based on the channel type and model requested:

```python
# Simplified pseudocode for URL construction
def get_request_url(meta):
    if channel_type == AZURE:
        # Azure uses deployment-based URLs
        return f"{base_url}/openai/deployments/{model_name}/{task}?api-version={api_version}"
    elif channel_type == MINIMAX or channel_type == DOUBAO or other_special_cases:
        # Call specialized URL constructor
        return specialized_get_request_url(meta)
    else:
        # Standard OpenAI-compatible URL
        return f"{base_url}{request_path}"
```

Sources: [relay/adaptor/openai/adaptor.go:33-67]()

### Header Setup

Different providers require different authentication methods and headers:

```python
# Simplified pseudocode for header setup
def setup_request_header(request, meta):
    # Common headers for all providers
    request.header["Content-Type"] = "application/json"
    
    if channel_type == AZURE:
        # Azure uses api-key header
        request.header["api-key"] = meta.api_key
    else:
        # Most providers use Bearer token
        request.header["Authorization"] = f"Bearer {meta.api_key}"
    
    # Special case for OpenRouter
    if channel_type == OPENROUTER:
        request.header["HTTP-Referer"] = "https://github.com/songquanpeng/one-api"
        request.header["X-Title"] = "One API"
```

Sources: [relay/adaptor/openai/adaptor.go:70-82]()

### Request Body Conversion

Adaptors transform the standard OpenAI request format into the format expected by each provider:

```python
# Simplified pseudocode for request conversion
def convert_request(request, relay_mode):
    if request is None:
        return error("request is nil")
    
    # For streaming requests, ensure usage is included
    if request.stream:
        if request.stream_options is None:
            request.stream_options = new StreamOptions()
        request.stream_options.include_usage = True
    
    # For specialized providers, transform the request object
    if channel_type requires transformation:
        return transform_to_provider_format(request)
    
    # For OpenAI-compatible providers, return as is
    return request
```

Sources: [relay/adaptor/openai/adaptor.go:84-103]()

## Response Handling

Response handling is a critical function of adaptors, including:

1. Processing streaming responses
2. Calculating token usage
3. Error handling and retries
4. Converting provider-specific response formats to OpenAI format

```python
# Simplified pseudocode for response handling
def do_response(response, meta):
    if meta.is_stream:
        # Handle streaming response
        error, response_text, usage = stream_handler(response, mode)
        
        # Calculate usage if not provided by the API
        if usage is None or usage.total_tokens == 0:
            usage = calculate_usage(response_text, model_name, prompt_tokens)
            
        # Fill in missing fields
        if usage.total_tokens != 0 and usage.prompt_tokens == 0:
            usage.prompt_tokens = meta.prompt_tokens
            usage.completion_tokens = usage.total_tokens - meta.prompt_tokens
    else:
        # Handle non-streaming response
        if mode == IMAGE_GENERATIONS:
            error, _ = image_handler(response)
        else:
            error, usage = text_handler(response, prompt_tokens, model_name)
            
    return usage, error
```

Sources: [relay/adaptor/openai/adaptor.go:105-129]()

## Model List Management

Each adaptor provides a list of supported models for its provider:

```python
# Simplified pseudocode for model list retrieval
def get_model_list():
    channel_name, model_list = get_compatible_channel_meta(channel_type)
    return model_list

def get_channel_name():
    channel_name, _ = get_compatible_channel_meta(channel_type)
    return channel_name
```

The OpenRouter adaptor, for example, provides access to a wide range of models from different providers through a unified interface:

Sources: [relay/adaptor/openrouter/constants.go:3-235](), [relay/adaptor/openai/adaptor.go:131-139]()

## Adaptor Interface

All adaptors implement a common interface that defines the required methods for processing requests and responses:

```go
// Adaptor interface (simplified)
type Adaptor interface {
    Init(meta *meta.Meta)
    GetRequestURL(meta *meta.Meta) (string, error)
    SetupRequestHeader(c *gin.Context, req *http.Request, meta *meta.Meta) error
    ConvertRequest(c *gin.Context, relayMode int, request *model.GeneralOpenAIRequest) (any, error)
    ConvertImageRequest(request *model.ImageRequest) (any, error)
    DoRequest(c *gin.Context, meta *meta.Meta, requestBody io.Reader) (*http.Response, error)
    DoResponse(c *gin.Context, resp *http.Response, meta *meta.Meta) (usage *model.Usage, err *model.ErrorWithStatusCode)
    GetModelList() []string
    GetChannelName() string
}
```

Sources: [relay/adaptor/openai/adaptor.go:25-139]()

## Channel Registration

The system maintains a mapping of channel types to base URLs and other metadata:

| Channel ID | Provider | Base URL |
|------------|----------|----------|
| 1 | OpenAI | https://api.openai.com |
| 3 | Azure OpenAI | (Configured per channel) |
| 14 | Anthropic | https://api.anthropic.com |
| 15 | Baidu | https://aip.baidubce.com |
| 16 | Zhipu | https://open.bigmodel.cn |
| 17 | Alibaba | https://dashscope.aliyuncs.com |
| 24 | Google Gemini | https://generativelanguage.googleapis.com |
| 28 | Mistral AI | https://api.mistral.ai |
| 29 | Groq | https://api.groq.com/openai |
| 30 | Ollama | http://localhost:11434 |

Sources: [relay/channeltype/url.go:3-63](), [relay/channeltype/define.go:3-57]()

## Conclusion

The API Provider Adaptors system is a core component of One API, enabling the platform to support a diverse range of AI services through a unified interface. By implementing channel-specific adaptors, One API can translate between the standardized OpenAI-compatible API format and the various provider-specific formats, providing users with seamless access to multiple AI services.

For more information about setting up specific providers, see [OpenAI and Compatible Adaptors](#5.1) and [Other Provider Adaptors](#5.2).

---

# Page: Other Provider Adaptors

# Other Provider Adaptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [relay/adaptor/anthropic/constants.go](relay/adaptor/anthropic/constants.go)
- [relay/adaptor/aws/claude/main.go](relay/adaptor/aws/claude/main.go)
- [relay/adaptor/gemini/adaptor.go](relay/adaptor/gemini/adaptor.go)
- [relay/adaptor/gemini/constants.go](relay/adaptor/gemini/constants.go)
- [relay/adaptor/gemini/main.go](relay/adaptor/gemini/main.go)
- [relay/adaptor/gemini/model.go](relay/adaptor/gemini/model.go)
- [relay/adaptor/groq/constants.go](relay/adaptor/groq/constants.go)
- [relay/adaptor/vertexai/adaptor.go](relay/adaptor/vertexai/adaptor.go)
- [relay/adaptor/vertexai/claude/adapter.go](relay/adaptor/vertexai/claude/adapter.go)
- [relay/adaptor/vertexai/gemini/adapter.go](relay/adaptor/vertexai/gemini/adapter.go)
- [web/air/src/pages/Channel/EditChannel.js](web/air/src/pages/Channel/EditChannel.js)
- [web/default/src/helpers/utils.js](web/default/src/helpers/utils.js)

</details>



This page documents the adaptor implementations for third-party AI providers integrated with One API, excluding OpenAI and compatible providers (which are covered in [OpenAI and Compatible Adaptors](#5.1)). These adaptors enable One API to convert between OpenAI-compatible API requests and various provider-specific formats, allowing for a unified interface to multiple AI services.

## Overview of Provider Adaptors

Provider adaptors serve as translation layers between One API's standardized format and each AI provider's unique API requirements. They implement request/response conversion, authentication, and error handling specific to each provider.

```mermaid
flowchart TB
    subgraph "One API System"
        RelayController["Relay Controller"]
        AdaptorSystem["Adaptor System"]
        ChannelManager["Channel Manager"]
    end
    
    subgraph "Provider Adaptors"
        Gemini["Gemini Adaptor"]
        Claude["Anthropic Claude Adaptor"]
        VertexAI["VertexAI Adaptors"]
        Groq["Groq Adaptor"]
        AWS["AWS Bedrock Adaptor"]
    end
    
    subgraph "External AI Services"
        GoogleAPI["Google AI API"]
        AnthropicAPI["Anthropic API"]
        VertexAIService["Google VertexAI"]
        GroqAPI["Groq API"]
        AWSDedrock["AWS Bedrock"]
    end
    
    Client[("Client Applications")] --> RelayController
    RelayController --> AdaptorSystem
    AdaptorSystem --> Gemini & Claude & VertexAI & Groq & AWS
    
    Gemini --> GoogleAPI
    Claude --> AnthropicAPI
    VertexAI --> VertexAIService
    Groq --> GroqAPI
    AWS --> AWSDedrock
    
    ChannelManager --> AdaptorSystem
```

Sources: 
- [relay/adaptor/gemini/adaptor.go]()
- [relay/adaptor/anthropic/constants.go]()
- [relay/adaptor/groq/constants.go]()
- [relay/adaptor/vertexai/adaptor.go]()
- [relay/adaptor/aws/claude/main.go]()

## Common Adaptor Interface

All provider adaptors implement a common interface that defines methods for request conversion, response handling, and provider-specific operations. This design enables a plug-and-play architecture where new AI providers can be easily integrated.

```mermaid
classDiagram
    class Adaptor {
        +Init(meta *meta.Meta)
        +GetRequestURL(meta *meta.Meta) (string, error)
        +SetupRequestHeader(c *gin.Context, req *http.Request, meta *meta.Meta) error
        +ConvertRequest(c *gin.Context, relayMode int, request *model.GeneralOpenAIRequest) (any, error)
        +ConvertImageRequest(request *model.ImageRequest) (any, error)
        +DoRequest(c *gin.Context, meta *meta.Meta, requestBody io.Reader) (*http.Response, error)
        +DoResponse(c *gin.Context, resp *http.Response, meta *meta.Meta) (usage *model.Usage, err *model.ErrorWithStatusCode)
        +GetModelList() []string
        +GetChannelName() string
    }
    
    Adaptor <|-- GeminiAdaptor
    Adaptor <|-- AnthropicAdaptor
    Adaptor <|-- VertexAIAdaptor
    Adaptor <|-- GroqAdaptor
    Adaptor <|-- AWSAdaptor
```

Sources:
- [relay/adaptor/gemini/adaptor.go:20-102]()
- [relay/adaptor/vertexai/adaptor.go:22-117]()

## Request-Response Flow

The following diagram illustrates how a request flows through the adaptor system:

```mermaid
sequenceDiagram
    participant Client
    participant RelayController as "Relay Controller"
    participant Adaptor as "Provider Adaptor"
    participant AiProvider as "AI Provider API"
    
    Client->>RelayController: OpenAI-compatible request
    RelayController->>Adaptor: ConvertRequest()
    Adaptor-->>RelayController: Provider-specific request
    RelayController->>Adaptor: GetRequestURL()
    Adaptor-->>RelayController: Provider endpoint URL
    RelayController->>Adaptor: SetupRequestHeader()
    Adaptor-->>RelayController: Headers configured
    RelayController->>Adaptor: DoRequest()
    Adaptor->>AiProvider: Provider-specific API call
    AiProvider-->>Adaptor: Provider response
    Adaptor->>RelayController: DoResponse()
    Adaptor-->>RelayController: OpenAI-compatible response & usage
    RelayController-->>Client: Standardized response
```

Sources:
- [relay/adaptor/gemini/adaptor.go:55-94]()
- [relay/adaptor/vertexai/adaptor.go:27-117]()

## Implemented Provider Adaptors

### Google Gemini Adaptor

The Gemini adaptor handles translation between One API's OpenAI-compatible format and Google's Gemini API.

#### Model Support

The Gemini adaptor supports various Gemini models:

```
- gemini-pro
- gemini-pro-vision
- gemini-1.5-pro-001
- gemini-1.5-pro-002
- gemini-1.5-flash-001
- gemini-1.5-flash-002
- gemini-2.0-flash-exp
- gemini-2.0-flash-001
- gemini-2.0-flash-thinking-exp-01-21
```

Sources:
- [relay/adaptor/gemini/constants.go:9-35]()
- [relay/adaptor/vertexai/gemini/adapter.go:17-25]()

#### Key Components

1. **Request Conversion**: Transforms OpenAI-compatible requests into Gemini format
   - Maps OpenAI message roles to Gemini roles
   - Converts system messages appropriately
   - Handles multimodal content (text and images)
   - Sets safety settings and generation parameters

2. **Response Handling**: Processes Gemini responses back into OpenAI format
   - Regular responses: `Handler()` function
   - Streaming responses: `StreamHandler()` function
   - Embedding responses: `EmbeddingHandler()` function

Sources:
- [relay/adaptor/gemini/main.go:38-162]() - Request conversion
- [relay/adaptor/gemini/main.go:277-307]() - Response handling
- [relay/adaptor/gemini/main.go:309-357]() - Stream handling
- [relay/adaptor/gemini/adaptor.go:55-94]() - Adaptor implementation

#### Special Handling

The Gemini adaptor includes special handling for:

- System instructions (supported only in specific models)
- Response format specifications (JSON/text)
- Function calling
- Safety settings configuration
- Vision requests with images

Sources:
- [relay/adaptor/gemini/main.go:37-162]()
- [relay/adaptor/gemini/constants.go:14-35]()

### Anthropic Claude Adaptor

The Claude adaptor handles translation between OpenAI-compatible format and Anthropic's Claude API.

#### Model Support

The Claude adaptor supports various Claude models:

```
- claude-instant-1.2
- claude-2.0
- claude-2.1
- claude-3-haiku-20240307
- claude-3-5-haiku-20241022
- claude-3-5-haiku-latest
- claude-3-sonnet-20240229
- claude-3-opus-20240229
- claude-3-5-sonnet-20240620
- claude-3-5-sonnet-20241022
- claude-3-5-sonnet-latest
```

Sources:
- [relay/adaptor/anthropic/constants.go:3-13]()

### VertexAI Adaptors

VertexAI adaptors provide integration with Google's VertexAI platform, which hosts both Gemini and Claude models.

#### Model Support

VertexAI supports both Gemini and Claude models:

**VertexAI Gemini models**:
```
- gemini-pro
- gemini-pro-vision
- gemini-1.5-pro-001
- gemini-1.5-pro-002
- gemini-1.5-flash-001
- gemini-1.5-flash-002
- gemini-2.0-flash-exp
- gemini-2.0-flash-001
```

**VertexAI Claude models**:
```
- claude-3-haiku@20240307
- claude-3-sonnet@20240229
- claude-3-opus@20240229
- claude-3-5-sonnet@20240620
- claude-3-5-sonnet-v2@20241022
- claude-3-5-haiku@20241022
```

Sources:
- [relay/adaptor/vertexai/gemini/adapter.go:17-25]()
- [relay/adaptor/vertexai/claude/adapter.go:15-22]()

#### VertexAI Implementation

The VertexAI adaptor architecture uses a dispatcher pattern that routes to the appropriate model-specific adaptor:

```mermaid
flowchart TD
    VertexAIAdaptor["VertexAI Main Adaptor"]
    GetAdaptor["GetAdaptor(model)"]
    GeminiAdaptor["VertexAI Gemini Adaptor"]
    ClaudeAdaptor["VertexAI Claude Adaptor"]
    
    VertexAIAdaptor --> GetAdaptor
    GetAdaptor --> GeminiAdaptor
    GetAdaptor --> ClaudeAdaptor
    
    GeminiAdaptor --> VertexAIGeminiAPI["VertexAI Gemini API"]
    ClaudeAdaptor --> VertexAIClaudeAPI["VertexAI Claude API"]
```

The VertexAI adaptor handles authentication with Google Cloud using OAuth tokens and constructs appropriate URLs based on the project ID and region.

Sources:
- [relay/adaptor/vertexai/adaptor.go:22-117]()
- [relay/adaptor/vertexai/gemini/adapter.go:27-55]()
- [relay/adaptor/vertexai/claude/adapter.go:26-60]()

### AWS Bedrock Adaptor for Claude

The AWS Bedrock adaptor enables integration with Anthropic's Claude models hosted on AWS Bedrock.

#### Model Mapping

AWS Bedrock uses different model IDs for Claude models:

| One API Model ID | AWS Bedrock Model ID |
|------------------|----------------------|
| claude-instant-1.2 | anthropic.claude-instant-v1 |
| claude-2.0 | anthropic.claude-v2 |
| claude-2.1 | anthropic.claude-v2:1 |
| claude-3-haiku-20240307 | anthropic.claude-3-haiku-20240307-v1:0 |
| claude-3-sonnet-20240229 | anthropic.claude-3-sonnet-20240229-v1:0 |
| claude-3-opus-20240229 | anthropic.claude-3-opus-20240229-v1:0 |
| claude-3-5-sonnet-20240620 | anthropic.claude-3-5-sonnet-20240620-v1:0 |
| claude-3-5-sonnet-20241022 | anthropic.claude-3-5-sonnet-20241022-v2:0 |
| claude-3-5-sonnet-latest | anthropic.claude-3-5-sonnet-20241022-v2:0 |

Sources:
- [relay/adaptor/aws/claude/main.go:28-39]()

#### Implementation Details

The AWS Bedrock adaptor:
1. Converts OpenAI requests to Anthropic format
2. Maps to AWS Bedrock model IDs
3. Uses AWS SDK to make API calls
4. Handles both streaming and non-streaming responses
5. Processes responses back to OpenAI format

Sources:
- [relay/adaptor/aws/claude/main.go:49-207]()

### Groq Adaptor

The Groq adaptor provides integration with Groq's LLM APIs, which offer optimized inference for various open models.

#### Model Support

The Groq adaptor supports various Llama, Gemma, Mixtral and other models:

```
- gemma2-9b-it
- llama-3.1-70b-versatile
- llama-3.1-8b-instant
- llama-3.2-11b-text-preview
- llama-3.2-11b-vision-preview
- mixtral-8x7b-32768
- whisper-large-v3
... and more
```

Sources:
- [relay/adaptor/groq/constants.go:5-27]()

## Adding New Models to Channels

When managing channels in the web interface, administrators can select which models are available for each provider. The UI allows for both predefined model selection and custom model entry.

```mermaid
flowchart TD
    AddChannel["Add/Edit Channel"]
    SelectType["Select Provider Type"]
    SelectModels["Select Available Models"]
    CustomModel["Add Custom Model"]
    SaveChannel["Save Channel Configuration"]
    
    AddChannel --> SelectType
    SelectType --> |"Choose provider"| SelectModels
    SelectModels --> |"Predefined models"| SaveChannel
    SelectModels --> |"Need custom model"| CustomModel
    CustomModel --> SaveChannel
```

Sources:
- [web/air/src/pages/Channel/EditChannel.js:429-486]()

## Implementation Strategies

The adaptor implementations follow several common patterns:

1. **Model Conversion**: Each adaptor implements logic to convert between OpenAI's format and the provider's format
2. **Response Handling**: Special handling for different response types (completions, embeddings, stream)
3. **Error Management**: Converting provider-specific errors to standardized formats
4. **Authentication**: Provider-specific authentication mechanisms
5. **Token Counting**: Usage tracking for billing purposes

Sources:
- [relay/adaptor/gemini/main.go]()
- [relay/adaptor/aws/claude/main.go]()
- [relay/adaptor/vertexai/adaptor.go]()

## Adding a New Provider Adaptor

To implement a new provider adaptor:

1. Create a new package under `relay/adaptor/` for the provider
2. Implement the `Adaptor` interface
3. Define model conversion logic between OpenAI and the provider
4. Implement response handling for both streaming and non-streaming cases
5. Register the new adaptor in the adaptor registry
6. Update the UI to include the new provider type and its models

The most complex part is typically the request/response conversion logic, which needs to handle differences in:
- Message formatting
- Parameter naming and scaling
- Response structure
- Streaming protocol differences
- Error handling

Sources:
- [relay/adaptor/gemini/adaptor.go:20-102]()
- [relay/adaptor/vertexai/adaptor.go:22-117]()
- [web/air/src/pages/Channel/EditChannel.js:63-123]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.en.md](README.en.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This page provides a comprehensive overview of the different ways to deploy One API, a system that provides unified access to various AI models through a standardized OpenAI-compatible API. This document covers deployment methods, configuration options, and best practices to help you successfully set up One API in various environments.

For specific details about building One API from source, see [Building from Source](#6.1). For Docker deployment details, see [Docker Deployment](#6.2). For CI/CD pipeline information, see [CI/CD Pipeline](#6.3).

## Deployment Options Overview

One API can be deployed using several methods to accommodate different use cases and environments:

```mermaid
flowchart TD
    OneAPI["One API System"]
    
    OneAPI --> DockerDeploy["Docker Deployment"]
    OneAPI --> DockerCompose["Docker Compose Deployment"]
    OneAPI --> ManualDeploy["Manual Deployment"]
    OneAPI --> MultiMachine["Multi-Machine Deployment"]
    OneAPI --> ThirdParty["Third-Party Platform Deployment"]
    
    DockerDeploy --> SingleContainer["Single Container Setup"]
    DockerDeploy --> WithNginx["With Nginx Proxy"]
    
    ManualDeploy --> BuildSource["Build from Source"]
    ManualDeploy --> RunBinary["Run Binary"]
    
    MultiMachine --> MasterNode["Master Node"]
    MultiMachine --> SlaveNodes["Slave Nodes"]
    
    ThirdParty --> Sealos["Sealos"]
    ThirdParty --> Zeabur["Zeabur"]
    ThirdParty --> Render["Render"]
```

Sources: README.md

## Docker Deployment

Docker provides the simplest deployment method for One API, offering easy setup and isolation.

### Basic Docker Deployment

The following command deploys One API using Docker with SQLite:

```bash
docker run --name one-api -d --restart always -p 3000:3000 -e TZ=Asia/Shanghai -v /home/ubuntu/data/one-api:/data justsong/one-api
```

For MySQL deployment, add the SQL_DSN environment variable:

```bash
docker run --name one-api -d --restart always -p 3000:3000 -e SQL_DSN="root:123456@tcp(localhost:3306)/oneapi" -e TZ=Asia/Shanghai -v /home/ubuntu/data/one-api:/data justsong/one-api
```

Key parameters:
- `--name one-api`: Sets the container name
- `-d`: Runs container in detached mode
- `--restart always`: Automatically restarts the container
- `-p 3000:3000`: Maps port 3000 from container to host
- `-v /home/ubuntu/data/one-api:/data`: Mount point for persistent data

If the default Docker image is unavailable, use the GitHub Docker image: `ghcr.io/songquanpeng/one-api`

To update your Docker deployment:

```bash
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock containrrr/watchtower -cR
```

Sources: README.md, Dockerfile

## Docker Compose Deployment

Docker Compose simplifies deployment with multiple services. Create a docker-compose.yml file and run:

```bash
docker-compose up -d
```

This method supports MySQL by default and stores data in the `./data/mysql` folder.

To check deployment status:

```bash
docker-compose ps
```

Sources: README.md

## System Architecture in Deployment

The following diagram illustrates the main components in a typical One API deployment:

```mermaid
flowchart TB
    Client["Client Applications"] 
    
    subgraph "One API Deployment"
        OneAPIService["One API Service\n(main.go)"]
        DB[(Database\nSQLite/MySQL)]
        Redis[(Redis Cache\nOptional)]
        Config["Configuration\n(environment variables)"]
        
        OneAPIService <--> DB
        OneAPIService <--> Redis
        Config --> OneAPIService
    end
    
    subgraph "External Components"
        Nginx["Nginx Proxy\n(Optional)"]
        LetsEncrypt["Let's Encrypt\n(For HTTPS)"]
        AIProviders["AI Providers\n(OpenAI, Azure, etc.)"]
    end
    
    Client --> Nginx
    Nginx --> OneAPIService
    LetsEncrypt --> Nginx
    OneAPIService --> AIProviders
```

Sources: README.md, go.mod, Dockerfile

## Manual Deployment

For manual deployment, you need to either compile the application from source or download pre-built binaries.

### Building from Source

1. Clone the repository:
   ```bash
   git clone https://github.com/songquanpeng/one-api.git
   ```

2. Build the frontend:
   ```bash
   cd one-api/web/default
   npm install
   npm run build
   ```

3. Build the backend:
   ```bash
   cd ../..
   go mod download
   go build -ldflags "-s -w" -o one-api
   ```

### Running the Binary

After building or downloading:

```bash
chmod u+x one-api
./one-api --port 3000 --log-dir ./logs
```

Access One API at http://localhost:3000/ with initial credentials:
- Username: `root`
- Password: `123456`

Sources: README.md, go.mod

## Multi-Machine Deployment

One API supports multi-machine deployment for high availability and load balancing.

```mermaid
flowchart TB
    Clients["Client Applications"]
    
    subgraph "Master Node"
        MasterService["One API Master\n(NODE_TYPE=master)"]
        WebUI["Web Interface\n(./web)"]
    end
    
    subgraph "Slave Nodes"
        SlaveService1["One API Slave 1\n(NODE_TYPE=slave)"]
        SlaveService2["One API Slave 2\n(NODE_TYPE=slave)"]
    end
    
    subgraph "Shared Resources"
        SharedDB[(MySQL Database)]
        RedisCache1[(Redis Cache\nSlave 1)]
        RedisCache2[(Redis Cache\nSlave 2)]
    end
    
    Clients --> MasterService
    Clients --> SlaveService1
    Clients --> SlaveService2
    
    MasterService <--> SharedDB
    SlaveService1 <--> SharedDB
    SlaveService2 <--> SharedDB
    
    SlaveService1 <--> RedisCache1
    SlaveService2 <--> RedisCache2
    
    SlaveService1 -.-> MasterService
    SlaveService2 -.-> MasterService
```

### Multi-Machine Deployment Requirements

1. All servers must use the same `SESSION_SECRET` value
2. MySQL database is required (via `SQL_DSN`), not SQLite
3. All slave servers must set `NODE_TYPE=slave`
4. Set `SYNC_FREQUENCY` for periodic configuration synchronization
5. Slave servers can set `FRONTEND_BASE_URL` to redirect UI requests to master
6. Each slave server should have its own Redis instance configured with `REDIS_CONN_STRING`
7. Master server may also need Redis if database latency is high

Sources: README.md

## Deployment to Third-Party Platforms

### Sealos Deployment

Sealos provides international servers with high concurrency and dynamic scaling. Deploy by clicking the "Deploy on Sealos" button in the repository readme.

### Zeabur Deployment

To deploy on Zeabur:

1. Fork the repository
2. Create a new project in Zeabur
3. Add MySQL service and create database: `create database one-api`
4. Add your fork as a Git service
5. Configure environment variables:
   - `PORT`: 3000
   - `SQL_DSN`: MySQL connection string
6. Redeploy and configure domain settings

### Render Deployment

Render supports direct Docker image deployment without forking. Visit https://dashboard.render.com to deploy.

Sources: README.md

## Nginx Configuration

For production deployments, using Nginx as a reverse proxy is recommended:

```nginx
server{
   server_name openai.justsong.cn;  # Modify with your domain

   location / {
          client_max_body_size  64m;
          proxy_http_version 1.1;
          proxy_pass http://localhost:3000;  # Modify port if needed
          proxy_set_header Host $host;
          proxy_set_header X-Forwarded-For $remote_addr;
          proxy_cache_bypass $http_upgrade;
          proxy_set_header Accept-Encoding gzip;
          proxy_read_timeout 300s;  # Longer timeout for GPT-4
   }
}
```

### HTTPS Configuration with Let's Encrypt

After setting up Nginx, configure HTTPS using Let's Encrypt:

```bash
# Install certbot on Ubuntu
sudo snap install --classic certbot
sudo ln -s /snap/bin/certbot /usr/bin/certbot
# Generate certificate and update Nginx config
sudo certbot --nginx
# Follow prompts
sudo service nginx restart
```

Sources: README.md

## Configuration Options

### Key Environment Variables

One API supports configuration through environment variables, which can be set in a `.env` file.

| Variable | Description | Example |
|----------|-------------|---------|
| REDIS_CONN_STRING | Redis connection string | redis://default:redispw@localhost:49153 |
| SESSION_SECRET | Session encryption key | random_string |
| SQL_DSN | Database connection string | root:123456@tcp(localhost:3306)/oneapi |
| LOG_SQL_DSN | Separate database for logs | root:123456@tcp(localhost:3306)/oneapi-logs |
| NODE_TYPE | Node type (master/slave) | slave |
| SYNC_FREQUENCY | Config sync interval (seconds) | 60 |
| FRONTEND_BASE_URL | Frontend redirect URL | https://openai.justsong.cn |
| MEMORY_CACHE_ENABLED | Enable memory caching | true |
| BATCH_UPDATE_ENABLED | Enable batch DB updates | true |
| CHANNEL_UPDATE_FREQUENCY | Balance update interval (minutes) | 1440 |
| CHANNEL_TEST_FREQUENCY | Channel test interval (minutes) | 1440 |
| INITIAL_ROOT_TOKEN | Initial root user token | sk-xxxxxxxx |
| INITIAL_ROOT_ACCESS_TOKEN | Initial system access token | sk-xxxxxxxx |

### Command Line Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| --port | Server listening port | --port 3000 |
| --log-dir | Log directory | --log-dir ./logs |
| --version | Print version and exit | --version |
| --help | Show help | --help |

Sources: README.md

## Request Flow in Deployment

The following diagram shows how client requests flow through the One API system:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant Nginx as "Nginx Proxy"
    participant OneAPI as "One API Service"
    participant DB as "Database"
    participant Redis as "Redis Cache"
    participant AI as "AI Provider API"

    Client->>Nginx: API Request
    Nginx->>OneAPI: Forward Request
    
    OneAPI->>Redis: Check Token/Rate Limit
    Redis-->>OneAPI: Cache Result
    
    alt Cache Miss
        OneAPI->>DB: Query Information
        DB-->>OneAPI: Database Result
    end
    
    OneAPI->>AI: Forward to AI Provider
    AI-->>OneAPI: AI Response
    
    OneAPI->>DB: Log Request/Update Quota
    OneAPI-->>Nginx: Return Response
    Nginx-->>Client: Return Response
```

Sources: README.md

## Deployment Security Considerations

When deploying One API:

1. **Change default credentials** immediately after deployment (default: root/123456)
2. **Use HTTPS** for all production deployments
3. Configure appropriate **rate limits** using environment variables
4. Restrict access to the admin interface using firewall rules
5. Keep the system updated with security patches

## Troubleshooting Deployment Issues

| Issue | Solution |
|-------|----------|
| Docker startup failure | Add `--privileged=true` to Docker command |
| Cannot pull Docker image | Try GitHub mirror: `ghcr.io/songquanpeng/one-api` |
| Blank page after deployment | Check Nginx configuration and proxy settings |
| "Too many connections" error | Reduce `SQL_MAX_OPEN_CONNS` or enable `BATCH_UPDATE_ENABLED` |
| Database consistency error | Clean up invalid channel references in ability table |

Sources: README.md

## Monitoring Deployed Instances

For monitoring:

1. Configure `CHANNEL_UPDATE_FREQUENCY` and `CHANNEL_TEST_FREQUENCY` for health checks
2. Check logs in the configured log directory
3. Use Docker commands to view container logs: `docker logs one-api`
4. Set up [Message Pusher](https://github.com/songquanpeng/message-pusher) to receive alerts

Sources: README.md

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [common/config/config.go](common/config/config.go)
- [common/database.go](common/database.go)
- [common/env/helper.go](common/env/helper.go)
- [common/init.go](common/init.go)
- [common/utils.go](common/utils.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [main.go](main.go)
- [middleware/logger.go](middleware/logger.go)
- [middleware/utils.go](middleware/utils.go)
- [model/main.go](model/main.go)

</details>



This document provides step-by-step instructions for building One API from its source code. For Docker-based deployment, see [Docker Deployment](#6.2).

## Overview

One API is written in Go with a React-based web frontend. Building from source allows you to:

- Make customizations to the codebase
- Build for specific platforms
- Run development versions
- Enable debug features

The build process involves compiling both the frontend JavaScript application and the backend Go server, then combining them into a single executable.

```mermaid
flowchart TD
    subgraph "Source Code"
        Backend["Go Backend Code"]
        Frontend["React Frontend Code"]
        Dependencies["Dependencies"]
    end
    
    subgraph "Build Process"
        GetSource["Clone Repository"]
        InstallDeps["Install Dependencies"]
        BuildUI["Build Web UI"]
        BuildServer["Build Go Server"]
        Package["Package Application"]
    end
    
    subgraph "Output"
        Binary["one-api Executable"]
    end
    
    GetSource --> InstallDeps
    InstallDeps --> BuildUI
    InstallDeps --> BuildServer
    BuildUI --> Package
    BuildServer --> Package
    Package --> Binary

    Backend -->|Used in| BuildServer
    Frontend -->|Used in| BuildUI
    Dependencies -->|Used in| InstallDeps
```

Sources: [Dockerfile:1-47](), [main.go:1-124]()

## Prerequisites

Before building One API, ensure you have the following installed:

| Requirement | Minimum Version | Notes |
|-------------|-----------------|-------|
| Go | 1.20 | Required for backend |
| Node.js | 16.x | Required for frontend |
| Git | Any recent | For cloning the repository |
| GCC/Build tools | — | For CGO dependencies |

### Database Requirements

One API supports multiple database backends:

- SQLite (default, no additional requirements)
- MySQL 
- PostgreSQL

If building with SQLite support (default), you'll need the SQLite development libraries:

- On Ubuntu/Debian: `apt install libsqlite3-dev`
- On CentOS/RHEL: `yum install sqlite-devel`
- On macOS: Included with Xcode command line tools

Sources: [go.mod:1-110](), [model/main.go:67-109]()

## Obtaining the Source Code

Clone the repository from GitHub:

```bash
git clone https://github.com/songquanpeng/one-api.git
cd one-api
```

## Building the Web UI

The web UI must be built first. One API includes multiple themes located in the `/web` directory:

```mermaid
flowchart TD
    subgraph "Web Interface Themes"
        DefaultTheme["default"]
        BerryTheme["berry"]
        AirTheme["air"]
    end
    
    subgraph "Build Process"
        NPMInstall["npm install"]
        NPMBuild["npm run build"]
        CopyBuild["Copy build files"]
    end
    
    DefaultTheme --> NPMInstall
    BerryTheme --> NPMInstall
    AirTheme --> NPMInstall
    
    NPMInstall --> NPMBuild
    NPMBuild --> CopyBuild
    
    CopyBuild --> BuildOutput["Static files for embedding"]
```

To build the web UI:

1. Navigate to the web directory:
   ```bash
   cd web
   ```

2. Build all themes:
   ```bash
   # Install dependencies for all themes
   npm install --prefix ./default
   npm install --prefix ./berry
   npm install --prefix ./air
   
   # Build all themes (default theme will be used unless configured otherwise)
   REACT_APP_VERSION=$(cat ../VERSION) npm run build --prefix ./default
   REACT_APP_VERSION=$(cat ../VERSION) npm run build --prefix ./berry
   REACT_APP_VERSION=$(cat ../VERSION) npm run build --prefix ./air
   ```

3. Return to the root directory:
   ```bash
   cd ..
   ```

The compiled frontend files will be placed in the `web/build` directory.

Sources: [Dockerfile:3-15](), [common/config/config.go:119-124]()

## Building the Go Backend

The Go backend is built using standard Go tools. The application uses the following key Go modules:

- Web framework: Gin (gin-gonic/gin)
- Database ORM: GORM
- HTTP client for relay
- Authentication and session handling

### Basic Build

For a basic build with default options:

```bash
go build -o one-api
```

### Production Build

For a production build with optimizations:

```bash
go build -trimpath -ldflags "-s -w -X 'github.com/songquanpeng/one-api/common.Version=$(cat VERSION)'" -o one-api
```

This creates an optimized binary with the version number embedded.

Sources: [Dockerfile:37](), [main.go:29-33]()

### Cross-compilation

To build for a different platform, set the `GOOS` and `GOARCH` environment variables:

```bash
# For Windows 64-bit
GOOS=windows GOARCH=amd64 go build -o one-api.exe

# For macOS
GOOS=darwin GOARCH=amd64 go build -o one-api-macos

# For Linux ARM (e.g., Raspberry Pi)
GOOS=linux GOARCH=arm64 go build -o one-api-arm64
```

Note: CGO must be enabled for SQLite support. If cross-compiling with SQLite, you'll need appropriate cross-compilation tools for C libraries.

## Configuration

One API supports configuration through environment variables, command-line arguments, and database settings.

### Command-line Arguments

Available command-line flags:

```
--port <port>       : Specify the listening port (default: 3000)
--log-dir <dir>     : Specify the log directory (default: ./logs)
--version           : Print version and exit
--help              : Print help and exit
```

### Essential Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `SQL_DSN` | Database connection string | SQLite (one-api.db) |
| `SESSION_SECRET` | Secret for session encryption | Random UUID |
| `PORT` | HTTP listening port | 3000 |
| `LOG_SQL_DSN` | Secondary DB for logs | Same as primary DB |
| `INITIAL_ROOT_TOKEN` | Initial API token for root user | None |
| `INITIAL_ROOT_ACCESS_TOKEN` | Initial access token | None |
| `THEME` | UI theme (default, berry, air) | default |

### Database Configuration

Database is determined by the `SQL_DSN` environment variable:

- **SQLite** (default): Leave empty or use SQLite connection string
- **PostgreSQL**: Use connection string starting with `postgres://`
- **MySQL**: Use MySQL connection string format

Example PostgreSQL connection string:
```
postgres://username:password@localhost:5432/oneapi
```

Example MySQL connection string:
```
username:password@tcp(localhost:3306)/oneapi?charset=utf8mb4&parseTime=True&loc=Local
```

Sources: [model/main.go:67-109](), [common/init.go:1-64](), [common/config/config.go:1-166]()

## Complete Build Process

Here's the complete process to build One API from source:

```mermaid
flowchart TD
    subgraph "Prerequisites"
        Go["Go 1.20+"]
        Node["Node.js 16+"]
        BuildTools["Build Tools"]
        Git["Git"]
    end
    
    subgraph "Build Steps"
        Clone["git clone repository"]
        FrontendDeps["Install frontend dependencies"]
        BuildFrontend["Build frontend themes"]
        BackendDeps["go mod download"]
        BuildBackend["go build"]
    end
    
    subgraph "Output"
        Binary["one-api executable"]
        ConfigSetup["Configuration setup"]
        RunApp["Run application"]
        InitDB["Database initialization"]
    end
    
    Go --> Clone
    Node --> Clone
    BuildTools --> Clone
    Git --> Clone
    
    Clone --> FrontendDeps
    Clone --> BackendDeps
    
    FrontendDeps --> BuildFrontend
    BackendDeps --> BuildBackend
    BuildFrontend --> BuildBackend
    
    BuildBackend --> Binary
    Binary --> ConfigSetup
    ConfigSetup --> RunApp
    RunApp --> InitDB
```

### Step by Step

1. **Clone the repository**:
   ```bash
   git clone https://github.com/songquanpeng/one-api.git
   cd one-api
   ```

2. **Build the frontend**:
   ```bash
   cd web
   npm install --prefix ./default
   REACT_APP_VERSION=$(cat ../VERSION) npm run build --prefix ./default
   cd ..
   ```

3. **Download Go dependencies**:
   ```bash
   go mod download
   ```

4. **Build the application**:
   ```bash
   go build -trimpath -ldflags "-s -w -X 'github.com/songquanpeng/one-api/common.Version=$(cat VERSION)'" -o one-api
   ```

5. **Run the application**:
   ```bash
   ./one-api
   ```

6. **Access the web interface**:
   Open http://localhost:3000 in your browser (default username: root, password: 123456)

Sources: [main.go:29-124](), [model/main.go:24-65](), [Dockerfile:1-47]()

## Running Tests

One API includes test cases for key functionality. To run the tests:

```bash
go test ./...
```

## Key Components in the Build Process

```mermaid
graph TD
    subgraph "Code Structure"
        Main["main.go: Entry Point"]
        CommonInit["common/init.go: Initialization"]
        Model["model/: Database Models"]
        Router["router/: HTTP Routes"]
        Controller["controller/: Business Logic"]
        Middleware["middleware/: Request Processing"]
        Relay["relay/: API Proxying"]
        Web["web/: Frontend Source"]
    end
    
    subgraph "Build Artifacts"
        EmbeddedFS["buildFS: Embedded Frontend"]
        Binary["one-api: Executable"]
        DB["Database: SQLite/MySQL/PostgreSQL"]
    end
    
    Web -->|"npm build"| EmbeddedFS
    Main -->|"go build"| Binary
    CommonInit -->|"Initialize"| Binary
    Model -->|"Database Models"| Binary
    Router -->|"HTTP Routes"| Binary
    Controller -->|"Business Logic"| Binary
    Middleware -->|"Request Processing"| Binary
    Relay -->|"API Proxying"| Binary
    EmbeddedFS -->|"Embedded in"| Binary
    
    Binary -->|"Creates/Connects"| DB
```

Sources: [main.go:1-124](), [common/init.go:1-64]()

## Troubleshooting Build Issues

### CGO Required
SQLite support requires CGO. If you see errors about SQLite, ensure CGO is enabled:
```bash
export CGO_ENABLED=1
```

### Frontend Build Failures
If the frontend build fails, try:
1. Clear node_modules and reinstall dependencies
2. Ensure you have the correct Node.js version (16+)
3. Build only the default theme if others fail

### Go Build Errors
- Ensure Go version 1.20 or newer
- Try `go mod tidy` to fix dependency issues
- Check for incompatible OS/architecture settings

## Conclusion

Building One API from source provides maximum flexibility and the ability to customize the application. After building, you can:

- Deploy the binary to a server
- Configure it to use your preferred database backend
- Customize the theme and appearance
- Add additional AI providers as needed

For production deployment considerations, see [Docker Deployment](#6.2) and [CI/CD Pipeline](#6.3).

Sources: [main.go:1-124](), [Dockerfile:1-47]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [Dockerfile](Dockerfile)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [relay/adaptor/openai/util.go](relay/adaptor/openai/util.go)
- [relay/adaptor/replicate/adaptor.go](relay/adaptor/replicate/adaptor.go)
- [relay/adaptor/replicate/chat.go](relay/adaptor/replicate/chat.go)

</details>



This page provides detailed instructions for deploying One API using Docker. Docker is the recommended deployment method as it simplifies installation, ensures consistent environments, and makes updates straightforward. For building the application from source, see [Building from Source](#6.1).

## Official Docker Images

One API maintains official Docker images that are automatically built and published through GitHub Actions when new versions are released.

### Available Image Repositories

One API images are available from two official sources:

| Repository | Image Name | Description |
|------------|------------|-------------|
| Docker Hub | `justsong/one-api` | Primary image repository |
| GitHub Container Registry | `ghcr.io/songquanpeng/one-api` | Alternative repository |

### Image Tags

Both repositories use the same tagging system:

| Tag Format | Description |
|------------|-------------|
| `vX.Y.Z` | Specific version release (e.g., `v0.5.0`) |
| `latest` | Latest stable release |
| `vX.Y.Z-alpha` | Alpha/development releases |

Sources: [.github/workflows/docker-image.yml:57-59]()

## Quick Start

The fastest way to deploy One API is with a simple Docker run command:

```bash
docker run -d --name one-api \
  -p 3000:3000 \
  -v $PWD/one-api-data:/data \
  justsong/one-api
```

This will:
1. Run One API in detached mode (`-d`)
2. Map container port 3000 to host port 3000 (`-p 3000:3000`)
3. Create a persistent volume for your data (`-v $PWD/one-api-data:/data`)

After deployment, access the One API web interface at `http://your-server-ip:3000`.

Sources: [Dockerfile:45-47]()

## Deployment Architecture

The Docker image follows a minimal approach, containing just the compiled application and necessary dependencies:

```mermaid
flowchart TD
    subgraph "Docker Container"
        OneAPI["/one-api binary"]
        AppDir["/data directory"]
    end
    
    subgraph "Host System"
        HostDir["Local volume directory"]
        Browser["Web Browser"]
    end
    
    OneAPI -- "Stores data in" --> AppDir
    AppDir -- "Volume mounted to" --> HostDir
    Browser -- "Accesses port 3000" --> OneAPI
```

Sources: [Dockerfile:39-47]()

## Configuration

### Environment Variables

One API can be configured using environment variables. Pass these to your container using the `-e` flag:

```bash
docker run -d --name one-api \
  -p 3000:3000 \
  -v $PWD/one-api-data:/data \
  -e SQL_DSN=sqlite:/data/one-api.db \
  -e REDIS_CONN_STRING=redis://redis:6379/0 \
  -e SESSION_SECRET=your_secret_here \
  -e ROOT_ACCOUNT=admin \
  -e ROOT_PASSWORD=password \
  justsong/one-api
```

Key environment variables include:

| Variable | Default | Description |
|----------|---------|-------------|
| `SQL_DSN` | `sqlite:/data/one-api.db` | Database connection string |
| `REDIS_CONN_STRING` | none | Redis connection string (optional) |
| `SESSION_SECRET` | random string | Secret for session encryption |
| `ROOT_ACCOUNT` | none | Initial admin username |
| `ROOT_PASSWORD` | none | Initial admin password |
| `PORT` | `3000` | Port for the API and web interface |
| `TZ` | `UTC` | Timezone setting |

### Database Options

One API supports multiple database backends:

| Database | Connection String Format | Notes |
|----------|--------------------------|-------|
| SQLite | `sqlite:/data/one-api.db` | Default, stores in data volume |
| MySQL | `mysql://user:pass@host:port/dbname` | Requires external MySQL server |
| PostgreSQL | `postgres://user:pass@host:port/dbname` | Requires external PostgreSQL server |

Sources: [go.mod:31-34]()

## Docker Compose Setup

For production environments, using Docker Compose is recommended to manage One API along with its dependencies (like Redis):

```yaml
version: '3'
services:
  one-api:
    image: justsong/one-api:latest
    container_name: one-api
    restart: always
    ports:
      - "3000:3000"
    volumes:
      - ./data:/data
    environment:
      - TZ=Asia/Shanghai
      - SQL_DSN=sqlite:/data/one-api.db
      - REDIS_CONN_STRING=redis://redis:6379/0
      - SESSION_SECRET=your_secret_here
    depends_on:
      - redis

  redis:
    image: redis:alpine
    container_name: one-api-redis
    restart: always
    volumes:
      - ./redis-data:/data
```

Save this to `docker-compose.yml` and run:

```bash
docker-compose up -d
```

## Container Components and Structure

The One API Docker image is organized as follows:

```mermaid
flowchart TD
    subgraph "One API Docker Container"
        OneAPiBinary["/one-api binary"]
        DataDir["/data directory"]
        CA["CA certificates"]
        TZ["Timezone data"]
    end
    
    subgraph "Database Options"
        SQLite["SQLite (default)"]
        MySQL["MySQL"]
        PostgreSQL["PostgreSQL"]
    end
    
    subgraph "Cache Options"
        Redis["Redis"]
        InMemory["In-memory cache"]
    end
    
    OneAPiBinary -- "Core application" --> DataDir
    DataDir -- "Stores" --> DB[("Database files\nConfiguration\nLogs")]
    OneAPiBinary -- "Can connect to" --> SQLite
    OneAPiBinary -- "Can connect to" --> MySQL
    OneAPiBinary -- "Can connect to" --> PostgreSQL
    OneAPiBinary -- "Can use" --> Redis
    OneAPiBinary -- "Can use" --> InMemory
```

Sources: [Dockerfile:39-47](), [go.mod:30-34](), [go.mod:16]()

## Building Custom Docker Images

You can build your own Docker image from the source code:

```bash
git clone https://github.com/songquanpeng/one-api.git
cd one-api
docker build -t custom-one-api .
```

The build process follows these stages:

1. Build the web interface (with three themes: default, berry, and air)
2. Compile the Go application with static linking
3. Create a minimal Alpine-based final image

Sources: [Dockerfile:1-47]()

## Update Strategy

To update your Docker deployment to a newer version:

```bash
# If using docker run
docker pull justsong/one-api:latest
docker stop one-api
docker rm one-api
# Then run the docker run command again

# If using docker-compose
docker-compose pull
docker-compose up -d
```

## Deployment Considerations

### Security

- The default SQLite database is stored in the `/data` volume. Ensure this directory has appropriate permissions.
- Use a strong `SESSION_SECRET` to secure user sessions.
- Consider placing One API behind a reverse proxy like Nginx for TLS termination.
- The container runs as root by default. For increased security, consider using user namespaces or a custom Dockerfile with a non-root user.

### Performance

- For high-traffic deployments, consider using MySQL or PostgreSQL instead of SQLite.
- Enable Redis for better caching performance and session management.
- For horizontal scaling, ensure you use an external database and Redis instance shared across containers.

### Resource Requirements

Minimal requirements:
- 1 CPU core
- 512MB RAM
- 1GB disk space

Recommended for production:
- 2+ CPU cores
- 2GB+ RAM
- 10GB+ disk space

## Troubleshooting

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| Container exits immediately | Check logs with `docker logs one-api` |
| Cannot connect to web interface | Verify port mapping with `docker ps` |
| Database errors | Ensure volume is properly mounted and has write permissions |
| "Internal Server Error" | Check logs for specific error messages |

To view container logs:

```bash
docker logs one-api
```

Sources: [Dockerfile:45-47]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [relay/adaptor/openai/util.go](relay/adaptor/openai/util.go)
- [relay/adaptor/replicate/adaptor.go](relay/adaptor/replicate/adaptor.go)
- [relay/adaptor/replicate/chat.go](relay/adaptor/replicate/chat.go)

</details>



This document outlines the continuous integration and continuous deployment (CI/CD) pipeline used for the One API system. It covers the automated processes for testing, code quality verification, and deployment through Docker image publication.

For information about Docker deployment options, see [Docker Deployment](#6.2). For details on building the application from source, see [Building from Source](#6.1).

## 1. Overview

One API employs GitHub Actions as its CI/CD platform to automate workflows for testing, validating, and publishing Docker images. The pipeline consists of two primary workflows:

1. **CI Pipeline** - Validates code quality through automated tests and linting
2. **CD Pipeline** - Builds and publishes Docker images to container registries

### CI/CD Pipeline Diagram

```mermaid
flowchart TB
    subgraph "GitHub Events"
        Push["Push to main branch"] --> CI
        TagPush["Push tag (v*.*.*)"] --> CD
        Manual["Manual workflow dispatch"] --> CD
    end

    subgraph "CI Pipeline"
        CI["CI Workflow"]
        Unit["Unit Tests"]
        Lint["Commit Linting"]
        Coverage["Code Coverage"]
        
        CI --> Unit
        CI --> Lint
        Unit --> Coverage
    end

    subgraph "CD Pipeline"
        CD["Docker Image Workflow"]
        Version["Save Version Info"]
        Build["Build Docker Image"]
        Push["Push to Registries"]
        
        CD --> Version
        CD --> Build
        Build --> Push
    end

    subgraph "Registries"
        DockerHub["Docker Hub\n(justsong/one-api)"]
        GHCR["GitHub Container Registry\n(ghcr.io/songquanpeng/one-api)"]
        
        Push --> DockerHub
        Push --> GHCR
    end
```

Sources: [.github/workflows/docker-image.yml](), [.github/workflows/ci.yml]()

## 2. CI Pipeline

The Continuous Integration pipeline automatically validates code quality when changes are pushed to the main branch.

### 2.1 Workflow Trigger

The CI workflow is triggered automatically when:
- Code is pushed to the `main` branch

### 2.2 CI Components

#### 2.2.1 Unit Testing

The CI workflow runs unit tests to verify the functionality of the codebase:

- Uses Go version 1.22
- Executes `go test` with coverage reporting
- Generates a coverage profile for analysis

```mermaid
sequenceDiagram
    participant GitHub as "GitHub"
    participant Runner as "GitHub Runner"
    participant Codecov as "Codecov"
    
    GitHub->>Runner: Push to main branch
    Runner->>Runner: Checkout repository
    Runner->>Runner: Setup Go 1.22
    Runner->>Runner: Run tests with coverage
    Note over Runner: go test -cover -coverprofile=coverage.txt ./...
    Runner->>Codecov: Upload coverage report
    Codecov->>Codecov: Process coverage data
```

Sources: [.github/workflows/ci.yml:20-40]()

#### 2.2.2 Commit Linting

The CI workflow also verifies that commit messages follow consistent formatting:

- Uses the commitlint GitHub Action
- Validates all commit messages against standard conventions

Sources: [.github/workflows/ci.yml:41-46]()

## 3. CD Pipeline

The Continuous Deployment pipeline automatically builds and publishes Docker images when new versions are released.

### 3.1 Workflow Trigger

The CD workflow is triggered when:
- A tag matching the pattern `v*.*.*` is pushed (e.g., v1.2.3)
- Manually triggered through the GitHub Actions interface

### 3.2 Docker Image Workflow

```mermaid
flowchart TB
    subgraph "Docker Image Workflow"
        Checkout["Checkout Repository"]
        CheckRepo["Check Repository URL"]
        SaveVersion["Save Version Info"]
        SetupQEMU["Setup QEMU"]
        SetupBuildx["Setup Docker Buildx"]
        LoginDockerHub["Login to Docker Hub"]
        LoginGHCR["Login to GitHub Container Registry"]
        ExtractMeta["Extract Image Metadata"]
        BuildPush["Build and Push Images"]
        
        Checkout --> CheckRepo
        CheckRepo --> SaveVersion
        SaveVersion --> SetupQEMU
        SetupQEMU --> SetupBuildx
        SetupBuildx --> LoginDockerHub
        LoginDockerHub --> LoginGHCR
        LoginGHCR --> ExtractMeta
        ExtractMeta --> BuildPush
    end
```

Sources: [.github/workflows/docker-image.yml:13-68]()

#### 3.2.1 Docker Image Building Process

The workflow performs the following steps:

1. **Repository Checkout**: Pulls the repository code
2. **Repository Check**: Ensures the workflow doesn't run on repositories with "pro" in the URL
3. **Version Information**: Saves git tag information to a VERSION file
4. **QEMU Setup**: Configures QEMU for multi-architecture builds
5. **Docker Buildx Setup**: Prepares the Docker build environment
6. **Registry Authentication**: Logs into Docker Hub and GitHub Container Registry
7. **Metadata Extraction**: Prepares tags and labels for the Docker images
8. **Image Building**: Builds and pushes the Docker images to registries

The workflow handles regular and alpha releases differently:
- Alpha releases (tags containing "alpha") are only built for linux/amd64 and published under different repository names
- Regular releases are built for linux/amd64 and published to standard repositories

Sources: [.github/workflows/docker-image.yml:20-68]()

#### 3.2.2 Container Registry Publication

The workflow publishes Docker images to two container registries:

1. **Docker Hub**: `justsong/one-api` (or `justsong/one-api-alpha` for alpha builds)
2. **GitHub Container Registry**: `ghcr.io/songquanpeng/one-api` (or `ghcr.io/songquanpeng/one-api-alpha` for alpha builds)

The image tags are derived from the git tags, allowing users to pull specific versions.

Sources: [.github/workflows/docker-image.yml:53-60]()

## 4. CI/CD Code to System Mapping

The following diagram maps CI/CD workflow files to the system components they build and test:

```mermaid
graph TB
    subgraph "CI/CD Pipeline Files"
        CI[".github/workflows/ci.yml"]
        CD[".github/workflows/docker-image.yml"]
    end
    
    subgraph "System Components"
        CoreComponents["Core Components"]
        subgraph "Core Components"
            Relay["Relay System"]
            Auth["Authentication System"]
            Channels["Channel Management"]
            Models["Model Management"]
        end
        
        WebUI["Web UI"]
        
        DockerImage["Docker Image"]
    end
    
    CI -->|Tests| CoreComponents
    CI -->|Tests| WebUI
    CD -->|Builds| DockerImage
    DockerImage -->|Contains| CoreComponents
    DockerImage -->|Contains| WebUI
```

Sources: [.github/workflows/ci.yml](), [.github/workflows/docker-image.yml]()

## 5. Version Management

The system's versioning is managed through git tags, which are then used for Docker image tagging:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Repository"
    participant CI as "CI/CD Pipeline"
    participant Registry as "Container Registries"
    
    Dev->>Git: Create and push tag (v*.*.*)
    Git->>CI: Trigger CD workflow
    CI->>CI: Extract version from git tag
    Note over CI: git describe --tags > VERSION
    CI->>CI: Build Docker image with version tag
    CI->>Registry: Push image with version tag
```

Sources: [.github/workflows/docker-image.yml:30-32](), [.github/workflows/docker-image.yml:53-60]()

## 6. Customizing the CI/CD Pipeline

To customize the CI/CD pipeline for your own fork or deployment:

1. **Docker Hub Credentials**: Configure the following secrets in your GitHub repository:
   - `DOCKERHUB_USERNAME`: Your Docker Hub username
   - `DOCKERHUB_TOKEN`: Your Docker Hub access token

2. **Codecov Integration**: Configure the following secret for code coverage reporting:
   - `CODECOV_TOKEN`: Your Codecov token

3. **GitHub Container Registry**: No additional configuration is needed as it uses the built-in `GITHUB_TOKEN`

| Secret Name | Purpose | Required For |
|-------------|---------|-------------|
| DOCKERHUB_USERNAME | Docker Hub authentication | Docker image publishing |
| DOCKERHUB_TOKEN | Docker Hub authentication | Docker image publishing |
| CODECOV_TOKEN | Codecov authentication | Code coverage reporting |

Sources: [.github/workflows/docker-image.yml:40-44](), [.github/workflows/ci.yml:37-39]()

## 7. CI/CD Pipeline Development Considerations

When developing features for One API, consider the following CI/CD aspects:

1. **Test Coverage**: Ensure new code has adequate test coverage to maintain overall code quality
2. **Commit Messages**: Follow commit message conventions to pass the commit linting checks
3. **Version Tagging**: Create semantic version tags (v*.*.*)  when ready to release
4. **Docker Image Size**: Minimize the Docker image size by avoiding unnecessary dependencies

Sources: [.github/workflows/ci.yml:35-36](), [.github/workflows/docker-image.yml:3-6]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [common/utils/array.go](common/utils/array.go)
- [model/ability.go](model/ability.go)
- [model/cache.go](model/cache.go)
- [relay/adaptor/baiduv2/constants.go](relay/adaptor/baiduv2/constants.go)
- [relay/adaptor/baiduv2/main.go](relay/adaptor/baiduv2/main.go)

</details>



This document provides an overview of One API's advanced capabilities that enable enhanced performance, scalability, and flexibility. These features are designed for users who need to deploy One API in production environments with high traffic, require distributed architectures, or want to optimize system performance.

For information about basic system architecture, see [System Architecture](#2). For details about deployment options, see [Deployment](#6).

## Caching System

One API implements a sophisticated multi-level caching system to optimize performance and reduce database load. The system supports both Redis-based and in-memory caching strategies.

### Redis Caching

Redis caching provides distributed caching capabilities, allowing One API to scale across multiple machines while maintaining consistent data access. When enabled, Redis serves as the primary cache for frequently accessed data including tokens, user quotas, channel information, and more.

```mermaid
flowchart TD
    subgraph "Request Path"
        Request["API Request"]
        CacheCheck["Check Cache"]
        DBFetch["Fetch from Database"]
        Response["API Response"]
        UpdateCache["Update Cache"]
    end

    subgraph "Cache System"
        RedisCache[(Redis Cache)]
        MemCache[("Memory Cache\n(if enabled)")]
    end

    subgraph "Storage"
        DB[(Database)]
    end

    Request --> CacheCheck
    CacheCheck -->|"Cache Hit"| Response
    CacheCheck -->|"Cache Miss"| DBFetch
    DBFetch --> DB
    DB --> UpdateCache
    UpdateCache --> RedisCache
    UpdateCache -->|"If enabled"| MemCache
    UpdateCache --> Response
```

The Redis caching system caches several types of data:

1. **Tokens**: API tokens are cached to reduce authentication overhead
2. **User Quotas**: Current user quota values are cached to minimize database access during high-traffic periods
3. **Channel Information**: Available channels and their capabilities are cached for efficient routing
4. **User Groups and Statuses**: User permissions and statuses are cached for fast authorization checks
5. **Group Models**: Available models for each user group are cached to speed up compatibility checks

Redis caching is configured using environment variables:

- `REDIS_CONN_STRING`: Connection string for Redis (e.g., `redis://default:redispw@localhost:49153`)
- For Redis cluster or sentinel mode, additional configuration is available through `REDIS_PASSWORD` and `REDIS_MASTER_NAME`

Sources: [model/cache.go:28-56](model/cache.go), [README.md:355-366](README.md)

### Memory Caching

In addition to Redis, One API supports in-memory caching for ultra-fast access to frequently used data. Memory caching is particularly useful for:

1. **Channel Management**: Caching channel information in memory for immediate access during request routing
2. **Load Balancing**: Maintaining channel priority and availability information for efficient load balancing

Memory caching is enabled by setting the `MEMORY_CACHE_ENABLED` environment variable to `true`.

```mermaid
flowchart TD
    subgraph "Memory Cache System"
        direction TB
        InitCache["InitChannelCache()"]
        SyncCache["SyncChannelCache()"]
        Cache["group2model2channels Map"]
        GetChannel["CacheGetRandomSatisfiedChannel()"]
    end

    subgraph "Database" 
        ChannelDB[(Channels Table)]
        AbilityDB[(Abilities Table)]
    end

    subgraph "API Request Flow"
        Request[API Request]
        Router[Request Router]
        Response[API Response]
    end

    InitCache -->|"Load initial data"| ChannelDB
    InitCache -->|"Load initial data"| AbilityDB
    InitCache -->|"Populate"| Cache
    SyncCache -->|"Periodic sync"| InitCache
    
    Request --> Router
    Router -->|"Get channel"| GetChannel
    GetChannel -->|"Read from"| Cache
    GetChannel -->|"Return channel"| Router
    Router --> Response
```

The memory cache is synchronized with the database at a configurable interval using the `SYNC_FREQUENCY` environment variable (in seconds).

Sources: [model/cache.go:170-225](model/cache.go), [README.md:380-382](README.md)

## Load Balancing and Channel Management

One API implements a sophisticated load balancing system to distribute requests across multiple channels (API providers) based on various criteria.

### Channel Priority System

Channels can be assigned priority values to control routing preferences. Requests are preferentially routed to channels with higher priority values, with random selection among channels of equal priority to ensure even distribution.

```mermaid
flowchart TD
    subgraph "Channel Selection Process"
        Request["API Request"]
        ExtractInfo["Extract user group & model"]
        CheckChannel["Is specific channel requested?"]
        GetSpecific["Get specific channel"]
        GetRandom["Get random satisfied channel"]
        PriorityCheck["Check priorities"]
        SelectHighest["Select from highest priority"]
        SelectRandom["Random selection within priority"]
        RouteRequest["Route request to selected channel"]
    end
    
    Request --> ExtractInfo
    ExtractInfo --> CheckChannel
    CheckChannel -->|"Yes"| GetSpecific
    CheckChannel -->|"No"| GetRandom
    GetRandom --> PriorityCheck
    PriorityCheck --> SelectHighest
    SelectHighest --> SelectRandom
    SelectRandom --> RouteRequest
    GetSpecific --> RouteRequest
```

The priority-based load balancing is implemented in `CacheGetRandomSatisfiedChannel` which sorts channels by priority and selects randomly among those with the highest priority.

Sources: [model/cache.go:227-255](model/cache.go), [model/ability.go:22-51](model/ability.go)

### Channel Abilities and Model Mapping

One API uses an "Abilities" system to map which channels can handle which AI models. This system enables flexible routing based on model compatibility.

```mermaid
flowchart TD
    subgraph "Database Entities"
        Channel["Channel\n- id: int\n- models: string\n- group: string\n- priority: int\n- status: int"]
        Ability["Ability\n- group: string\n- model: string\n- channelId: int\n- enabled: bool\n- priority: int"]
        Group["User Group"]
    end

    subgraph "Runtime Data Structures"
        ModelMap["group2model2channels Map\n{group → {model → [channels]}}"]
    end

    Channel -->|"Creates"| Ability
    Ability -->|"Populates"| ModelMap
    Group -->|"Associated with"| Ability
    
    User -->|"Belongs to"| Group
    Request -->|"Specifies"| Model
    
    ModelMap -->|"Finds compatible channels"| ChannelSelection
    
    User --> Request
    Model --> Request
    Request --> ChannelSelection
    ChannelSelection --> SelectedChannel
```

When a channel is added or updated, the system automatically creates or updates "ability" records that represent which models the channel can process for which user groups.

Sources: [model/ability.go:53-112](model/ability.go)

## Multi-machine Deployment

One API supports distributed deployment across multiple machines for high availability and scalability. The system uses a master-slave architecture with Redis for synchronization.

### Master-Slave Architecture

In a multi-machine deployment, one instance serves as the master node handling administrative functions, while multiple slave nodes handle API requests.

```mermaid
flowchart TD
    subgraph "Master Node"
        MasterAPI["API Server"]
        MasterWeb["Web UI"]
        MasterAdmin["Admin Functions"]
    end
    
    subgraph "Shared Resources"
        DB[(MySQL Database)]
        Redis[(Redis Cache)]
    end
    
    subgraph "Slave Node 1"
        Slave1API["API Server"]
    end
    
    subgraph "Slave Node 2"
        Slave2API["API Server"]
    end
    
    subgraph "Slave Node N"
        SlaveNAPI["API Server"]
    end
    
    MasterAPI <-->|"Read/Write"| DB
    MasterAPI <-->|"Cache"| Redis
    
    Slave1API <-->|"Mostly Read"| DB
    Slave2API <-->|"Mostly Read"| DB
    SlaveNAPI <-->|"Mostly Read"| DB
    
    Slave1API <-->|"Cache"| Redis
    Slave2API <-->|"Cache"| Redis
    SlaveNAPI <-->|"Cache"| Redis
    
    Client1 -->|"API Requests"| LoadBalancer
    Client2 -->|"API Requests"| LoadBalancer
    Client3 -->|"Web UI"| MasterWeb
    
    LoadBalancer -->|"Route Requests"| Slave1API
    LoadBalancer -->|"Route Requests"| Slave2API
    LoadBalancer -->|"Route Requests"| SlaveNAPI
    LoadBalancer -->|"Route Requests"| MasterAPI
```

To set up multi-machine deployment:

1. Use the same `SESSION_SECRET` across all servers
2. Configure all servers to use the same MySQL database through `SQL_DSN`
3. Set `NODE_TYPE=slave` for all non-master nodes
4. Configure `SYNC_FREQUENCY` for periodic configuration synchronization
5. Optionally set `FRONTEND_BASE_URL` on slave nodes to redirect UI requests to the master

Sources: [README.md:223-228](README.md)

### Synchronization Mechanisms

One API uses several mechanisms to maintain consistency across multiple nodes:

1. **Database Synchronization**: All nodes read from the same database
2. **Redis Cache**: Shared Redis cache maintains consistent state information
3. **Periodic Sync**: Nodes periodically sync channel and configuration data 
4. **Memory Cache Updates**: In-memory caches are refreshed at configured intervals

The `SYNC_FREQUENCY` environment variable controls how often nodes synchronize their configurations with the database.

Sources: [README.md:229-232](README.md), [model/cache.go:219-225](model/cache.go)

## Quota Management System

One API features a sophisticated quota management system to track and control API usage.

### Quota Calculation

Quotas are calculated using a formula that considers:
- Group multiplier: Different user groups can have different rates
- Model multiplier: Different AI models have different costs
- Token count: The number of tokens in both request and response
- Completion multiplier: Typically higher for response tokens than request tokens

```mermaid
flowchart TB
    subgraph "Quota Calculation"
        direction LR
        PromptTokens["Prompt Tokens"]
        CompletionTokens["Completion Tokens"]
        CompletionMultiplier["Completion Multiplier"]
        ModelMultiplier["Model Multiplier"]
        GroupMultiplier["Group Multiplier"]
        TotalQuota["Total Quota"]
        
        PromptTokens -->|"Count"| PromptCost
        CompletionTokens -->|"Count"| CompletionCost
        CompletionMultiplier -->|"Apply"| CompletionCost
        
        PromptCost -->|"+"| SubtotalTokens
        CompletionCost -->|"+"| SubtotalTokens
        
        SubtotalTokens -->|"×"| WithModelMultiplier
        ModelMultiplier -->|"Apply"| WithModelMultiplier
        
        WithModelMultiplier -->|"×"| TotalQuota
        GroupMultiplier -->|"Apply"| TotalQuota
    end
```

For example, GPT-3.5 uses a completion multiplier of 1.33, while GPT-4 uses 2.0, consistent with OpenAI's official pricing.

Sources: [README.md:439-443](README.md)

### Quota Tracking and Caching

One API implements efficient quota tracking with caching to minimize database overhead:

1. **Pre-consumption**: Quotas are pre-consumed when a request is initiated
2. **Post-consumption**: Final quota adjustment occurs when the response is received
3. **Refunds**: If a request fails, pre-consumed quota is returned

Quota values are cached in Redis when available, with fallback to direct database access:

```mermaid
sequenceDiagram
    participant Client
    participant API as One API
    participant Redis
    participant DB as Database
    
    Client->>API: Request with token
    API->>Redis: Check user quota
    
    alt Redis available and has data
        Redis-->>API: Return cached quota
    else Redis unavailable or data missing
        API->>DB: Query quota
        DB-->>API: Return quota
        API->>Redis: Cache quota
    end
    
    alt Sufficient quota
        API->>Redis: Pre-consume quota
        API->>External: Forward request to AI provider
        External-->>API: Response
        API->>Redis: Post-consume quota (adjust if needed)
        API-->>Client: Return response
    else Insufficient quota
        API-->>Client: Return error (insufficient quota)
    end
```

The system maintains quota consistency through:
- Atomic operations for quota updates
- Periodic synchronization with the database
- Configurable cache expiration times

Sources: [model/cache.go:76-125](model/cache.go), [README.md:100-102](README.md)

## Multi-language Support

One API includes built-in internationalization (i18n) support, with current translations for:

- Chinese (Default)
- English
- Japanese

The system detects the user's language preference from their browser and displays the interface in the appropriate language.

All user-facing text is stored in translation files, making it easy to add support for additional languages. The web interface supports right-to-left (RTL) languages through CSS adaptations.

Sources: [README.md:1-2](README.md), [README.en.md:1-2](README.en.md), [README.ja.md:1-2](README.ja.md)

## Stream Mode

One API supports stream mode for real-time, token-by-token responses from AI models, enabling a typewriter-like effect in client applications.

When a client makes a streaming request, One API:

1. Establishes a streaming connection with the AI provider
2. Forwards each token as it's received
3. Properly tracks quota consumption for the entire stream
4. Maintains connection stability through error handling and retry mechanisms

Stream mode is particularly useful for chat applications where seeing responses as they're generated improves the user experience.

Sources: [README.md:99-100](README.md)

## Channel Testing and Monitoring

One API includes automatic channel testing and monitoring to ensure system reliability:

1. **Periodic Testing**: Channels can be automatically tested at configurable intervals
2. **Balance Checking**: The system can periodically check channel balances/quotas
3. **Failure Metrics**: The system tracks failure rates and can disable problematic channels
4. **Automatic Retry**: Requests can automatically retry on different channels when a channel fails

These features are configured through environment variables:
- `CHANNEL_TEST_FREQUENCY`: Frequency of channel testing (in minutes)
- `CHANNEL_UPDATE_FREQUENCY`: Frequency of balance updates (in minutes)
- `POLLING_INTERVAL`: Interval between requests during batch operations
- `ENABLE_METRIC`: Enable/disable channel failure monitoring
- `METRIC_QUEUE_SIZE`: Size of the failure tracking queue
- `METRIC_SUCCESS_RATE_THRESHOLD`: Threshold for disabling channels

Sources: [README.md:112-113](README.md), [README.md:387-390](README.md), [README.md:410-414](README.md)

## Conclusion

One API's advanced features provide a robust foundation for building scalable, high-performance AI API aggregation services. By leveraging the caching system, load balancing capabilities, and multi-machine deployment options, you can create a system capable of handling high volumes of requests while maintaining reliability and performance.

For information about specific caching implementations, see [Caching System](#7.1). For details about internationalization features, see [Multi-language Support](#7.2).

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/utils/array.go](common/utils/array.go)
- [model/ability.go](model/ability.go)
- [model/cache.go](model/cache.go)
- [relay/adaptor/baiduv2/constants.go](relay/adaptor/baiduv2/constants.go)
- [relay/adaptor/baiduv2/main.go](relay/adaptor/baiduv2/main.go)

</details>



The One API caching system optimizes performance by reducing database load and accelerating request processing. This document explains the multi-layered caching architecture, including both Redis-based and in-memory caching mechanisms used throughout the system.

## Overview

One API implements a two-tier caching strategy:

1. **Redis Caching** - External distributed cache for frequently accessed data like tokens, user information, and quotas
2. **In-Memory Caching** - Local memory cache primarily for channel management and routing decisions

This caching system significantly improves performance by reducing database queries, especially for authentication checks and channel selection during API request processing.

```mermaid
flowchart TD
    subgraph "API Request Path"
        Client["Client Request"] --> TokenAuth["Token Authentication"]
        TokenAuth --> QuotaCheck["Quota Verification"]
        QuotaCheck --> ChannelSelection["Channel Selection"]
        ChannelSelection --> RequestRouting["Request to AI Provider"]
    end

    subgraph "Caching System"
        RedisCache[("Redis Cache")]
        MemoryCache["In-Memory Cache"]
        
        RedisCache --> |"Tokens,\nUser Data,\nQuotas"| TokenAuth
        RedisCache --> |"Group Models"| ChannelSelection
        MemoryCache --> |"Channel Map"| ChannelSelection
    end
    
    subgraph "Database"
        DB[("Database")]
    end
    
    TokenAuth -.-> |"Cache Miss"| DB
    QuotaCheck -.-> |"Cache Miss"| DB
    ChannelSelection -.-> |"Cache Miss"| DB
    DB -.-> |"Update"| RedisCache
    DB -.-> |"Sync"| MemoryCache
```

Sources: [model/cache.go:18-255]()

## Redis Caching Implementation

Redis is used to cache several types of data with configurable expiration times. The system gracefully falls back to database queries when cache misses occur.

### Cached Data Types

| Data Type | Cache Key Pattern | Function | Purpose |
|-----------|------------------|----------|---------|
| Tokens | `token:{key}` | `CacheGetTokenByKey` | API authentication |
| User Groups | `user_group:{id}` | `CacheGetUserGroup` | Permission control |
| User Quotas | `user_quota:{id}` | `CacheGetUserQuota` | Usage tracking |
| User Status | `user_enabled:{id}` | `CacheIsUserEnabled` | Account verification |
| Group Models | `group_models:{group}` | `CacheGetGroupModels` | Model availability |

### Caching Flow

```mermaid
sequenceDiagram
    participant Client
    participant CacheFunc as "Cache Function"
    participant Redis as "Redis Cache"
    participant DB as "Database"
    
    Client->>CacheFunc: Request data
    
    alt Redis is disabled
        CacheFunc->>DB: Direct DB query
        DB-->>CacheFunc: Return data
    else Redis is enabled
        CacheFunc->>Redis: Check cache
        
        alt Cache hit
            Redis-->>CacheFunc: Return cached data
        else Cache miss
            CacheFunc->>DB: Query database
            DB-->>CacheFunc: Return data
            CacheFunc->>Redis: Update cache
            Note over CacheFunc,Redis: Set with expiration time
        end
    end
    
    CacheFunc-->>Client: Return data
```

Sources: [model/cache.go:28-168]()

### Quota Management Caching

Quota management has special caching logic to ensure accurate tracking:

1. Quotas are cached with configured expiration
2. When a user's cached quota is below the `PreConsumedQuota` threshold, the system refreshes from the database to ensure precision
3. Quota decrements are performed atomically in Redis to prevent race conditions

```mermaid
flowchart TD
    Request["API Request"] --> TokenVerify["Verify Token"]
    TokenVerify --> QuotaCheck{"Check\nCached Quota"}
    
    QuotaCheck -->|"Sufficient"| PreConsume["Pre-consume Quota\nfrom Redis"]
    QuotaCheck -->|"Below Threshold"| DBRefresh["Refresh from DB"]
    DBRefresh --> PreConsume
    
    PreConsume --> MakeRequest["Make API Request"]
    MakeRequest -->|"Success"| FinalConsume["Post-consume Final Quota"]
    MakeRequest -->|"Error"| ReturnQuota["Return Pre-consumed Quota"]
```

Sources: [model/cache.go:76-125]()

## In-Memory Channel Caching

The system uses an in-memory cache for channel management to optimize the channel selection process. This is particularly important as channel selection occurs on every API request.

### Channel Cache Structure

The channel cache uses a nested map structure to efficiently look up channels by group and model:

```
group2model2channels: map[string]map[string][]*Channel
```

This structure allows for O(1) lookup of channels that satisfy a specific group and model requirement.

### Channel Cache Synchronization

```mermaid
flowchart TD
    Start["InitChannelCache()"] --> QueryChannels["Query Enabled Channels"]
    QueryChannels --> QueryAbilities["Query Abilities"]
    QueryAbilities --> BuildMap["Build group2model2channels Map"]
    BuildMap --> SortChannels["Sort Channels by Priority"]
    SortChannels --> UpdateCache["Update Cached Reference"]
    
    PeriodicSync["SyncChannelCache()\nBackground Goroutine"] -->|"Every n seconds"| Start
```

Sources: [model/cache.go:170-225]()

### Channel Selection Process

When selecting a channel for an API request, the system:

1. First checks the in-memory cache if enabled
2. Finds all channels that can serve the requested model for the user's group
3. Sorts them by priority
4. Selects a random channel from the highest priority group (or from other priorities if specified)

This process ensures efficient load balancing while respecting channel priorities.

```mermaid
flowchart TD
    Request["Request for model"] --> CheckCache{"Memory\nCache\nEnabled?"}
    
    CheckCache -->|"No"| DBQuery["GetRandomSatisfiedChannel()\nDB Query"]
    CheckCache -->|"Yes"| CacheQuery["Get from group2model2channels Map"]
    
    CacheQuery --> CheckChannels{"Channels\nFound?"}
    CheckChannels -->|"No"| ReturnError["Return Error"]
    
    CheckChannels -->|"Yes"| GetPriority["Get Highest Priority Channels"]
    GetPriority --> RandomSelect["Random Selection within Priority"]
    
    alt ignoreFirstPriority
        GetPriority --> SelectLower["Select from Lower Priority"]
    end
    
    RandomSelect --> ReturnChannel["Return Selected Channel"]
    SelectLower --> ReturnChannel
    
    DBQuery --> ReturnChannel
```

Sources: [model/cache.go:227-255](), [model/ability.go:22-51]()

## Configuration

The caching system can be configured through several parameters:

1. **Redis Enablement**: Controlled by `common.RedisEnabled` flag
2. **In-Memory Cache Enablement**: Controlled by `config.MemoryCacheEnabled` flag
3. **Cache Durations**: Configurable through variables like `TokenCacheSeconds`
4. **Sync Frequency**: How often the in-memory cache synchronizes with the database

These configurations can be adjusted to optimize performance based on system scale and usage patterns.

Sources: [model/cache.go:20-26]()

## Interaction with Other Components

The caching system plays a central role in the One API architecture, interacting with many other components:

```mermaid
flowchart TD
    subgraph "Core Components"
        RelaySystem["Relay System"] --> |"Uses"| ChannelSelection["Channel Selection"]
        AuthSystem["Authentication System"] --> |"Uses"| TokenCache["Token Cache"]
        AuthSystem --> |"Uses"| UserCache["User Cache"]
        BillingSystem["Billing System"] --> |"Uses"| QuotaCache["Quota Cache"]
    end
    
    subgraph "Caching System"
        TokenCache -.-> Redis[("Redis Cache")]
        UserCache -.-> Redis
        QuotaCache -.-> Redis
        GroupModelCache["Group Model Cache"] -.-> Redis
        ChannelCache["Channel Cache"] -.-> Memory[("Memory Cache")]
    end
    
    subgraph "Database Layer"
        DB[("Database")]
    end
    
    Redis -.-> |"Cache Miss"| DB
    Memory -.-> |"Sync"| DB
    ChannelSelection -.-> ChannelCache
    RelaySystem -.-> GroupModelCache
```

Sources: [model/cache.go:18-255]()

## Performance Considerations

The caching system significantly improves the performance of One API in several ways:

1. **Reduced Database Load**: Most frequent operations use cached data instead of querying the database
2. **Faster Authentication**: Token verification is accelerated through Redis caching
3. **Optimized Channel Selection**: In-memory caching makes channel selection extremely fast
4. **Quota Management**: Redis atomic operations ensure accurate quota tracking with minimal database operations

For high-traffic deployments, proper Redis configuration is essential to ensure optimal caching performance.

Sources: [model/cache.go:28-255]()

---

# Page: Multi-language Support

# Multi-language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controller/log.go](controller/log.go)
- [controller/redemption.go](controller/redemption.go)
- [model/log.go](model/log.go)
- [web/default/src/pages/User/AddUser.js](web/default/src/pages/User/AddUser.js)
- [web/default/src/pages/User/EditUser.js](web/default/src/pages/User/EditUser.js)

</details>



This document describes the internationalization (i18n) and localization (l10n) system implemented in One API. It covers how user interface text is translated into different languages, the structure of translation files, and how to extend support for additional languages.

## 1. Overview

One API implements multi-language support primarily in its web interface using React's internationalization library. This allows users to interact with the system in their preferred language without changing the underlying functionality.

```mermaid
flowchart TD
    subgraph "Language System"
        I18N["Internationalization System"]
        LocaleFiles["Locale Files (JSON)"]
        LanguageDetection["Language Detection"]
        LanguageSelector["Language Selector"]
    end
    
    subgraph "User Interface"
        Components["React Components"]
        TranslationHook["useTranslation Hook"]
        TranslationFunction["Translation Function (t)"]
    end
    
    I18N -->|"provides"| TranslationFunction
    LocaleFiles -->|"loaded by"| I18N
    LanguageDetection -->|"determines"| I18N
    LanguageSelector -->|"changes"| I18N
    
    TranslationHook -->|"used in"| Components
    TranslationFunction -->|"renders text in"| Components
```

Sources: [web/default/src/pages/User/AddUser.js:1-9](), [web/default/src/pages/User/EditUser.js:1-10]()

## 2. Frontend Implementation

The frontend of One API uses the react-i18next library, which is a powerful internationalization framework for React applications.

### 2.1 Translation Hook

Each component that requires translated text imports the `useTranslation` hook from react-i18next:

```mermaid
sequenceDiagram
    participant Component as "React Component"
    participant Hook as "useTranslation()"
    participant I18next as "i18next System"
    participant Locales as "Locale Files"
    
    Component->>Hook: "import useTranslation"
    Component->>Hook: "const { t } = useTranslation()"
    Hook->>I18next: "Get translation function"
    I18next->>Locales: "Load active language"
    Locales-->>I18next: "Return translations"
    I18next-->>Hook: "Return t function"
    Hook-->>Component: "Provide t function"
    Component->>Component: "t('user.edit.title')"
    Component->>Component: "Render translated text"
```

Sources: [web/default/src/pages/User/AddUser.js:1-8](), [web/default/src/pages/User/EditUser.js:1-9]()

### 2.2 Translation Usage Pattern

Components use the translation function `t` with a key string that corresponds to entries in translation files:

```jsx
// Example from AddUser.js
<Card.Header className='header'>{t('user.add.title')}</Card.Header>
<Form.Input
  label={t('user.edit.username')}
  placeholder={t('user.edit.username_placeholder')}
  // ...
/>
```

Sources: [web/default/src/pages/User/AddUser.js:36-46]()

## 3. Translation Key Structure

Based on the usage in components, the translation keys follow a hierarchical structure. Translation files are organized by language and contain nested objects that match these hierarchical keys.

### 3.1 Key Hierarchy

The translation keys follow a pattern of `[section].[subsection].[element]`:

```mermaid
graph TD
    root["Translation Root"]
    
    user["user"]
    add["add"]
    edit["edit"]
    messages["messages"]
    
    userAddTitle["title"]
    userEditUsername["username"]
    userEditPlaceholder["username_placeholder"]
    userEditButtons["buttons"]
    
    userEditSubmit["submit"]
    userEditCancel["cancel"]
    
    root --> user
    user --> add
    user --> edit
    user --> messages
    
    add --> userAddTitle
    
    edit --> userEditUsername
    edit --> userEditPlaceholder
    edit --> userEditButtons
    
    userEditButtons --> userEditSubmit
    userEditButtons --> userEditCancel
```

Sources: [web/default/src/pages/User/AddUser.js:36-72](), [web/default/src/pages/User/EditUser.js:101-202]()

### 3.2 Common Translation Keys

From the provided code, we can identify several commonly used translation keys:

| Key Pattern | Description | Example |
|-------------|-------------|---------|
| `user.add.title` | Title for add user page | "Add User" |
| `user.edit.title` | Title for edit user page | "Edit User" |
| `user.edit.[field]` | Field labels in forms | "Username", "Password" |
| `user.edit.[field]_placeholder` | Placeholder text for form fields | "Enter username" |
| `user.edit.buttons.[action]` | Button labels | "Submit", "Cancel" |
| `user.messages.[status]` | Status messages | "Update successful" |

Sources: [web/default/src/pages/User/AddUser.js:25-36](), [web/default/src/pages/User/EditUser.js:91-203]()

## 4. Backend Integration

While the primary focus of multi-language support is in the frontend, the backend needs to handle responses appropriately. The backend API mainly returns success/failure status and raw data, with the frontend responsible for displaying localized messages.

```mermaid
sequenceDiagram
    participant Client as "Client Browser"
    participant Frontend as "Frontend (React)"
    participant API as "API Controller"
    participant Backend as "Backend Services"
    
    Client->>Frontend: Request page
    Frontend->>Frontend: Detect language preference
    Frontend->>Frontend: Load translations
    Frontend->>API: API request
    API->>Backend: Process request
    Backend->>API: Return data
    API->>Frontend: Return JSON response
    Frontend->>Frontend: Translate UI elements
    Frontend->>Frontend: Format data with localized text
    Frontend->>Client: Display localized interface
```

Sources: [controller/log.go:12-37]()

## 5. Adding New Languages

To add support for a new language:

1. Create a new translation file in the appropriate locale directory
2. Add the new language option to the language selector component
3. Test all UI components with the new language to ensure proper rendering

### 5.1 Translation File Structure

Translation files are JSON objects with nested structures that match the hierarchical keys used in the code:

```json
{
  "user": {
    "add": {
      "title": "Add User"
    },
    "edit": {
      "username": "Username",
      "password": "Password",
      "display_name": "Display Name",
      "username_placeholder": "Enter username",
      "password_placeholder": "Enter password",
      "display_name_placeholder": "Enter display name",
      "buttons": {
        "submit": "Submit",
        "cancel": "Cancel"
      }
    },
    "messages": {
      "create_success": "User created successfully",
      "update_success": "User updated successfully"
    }
  }
}
```

Sources: [web/default/src/pages/User/AddUser.js:25-72](), [web/default/src/pages/User/EditUser.js:91-202]()

## 6. Special Considerations

### 6.1 Number and Date Formatting

When displaying numeric values (like quota) or dates, the formatting should respect the language conventions:

```jsx
// From EditUser.js - showing quota with appropriate formatting
<Form.Input
  label={`${t('user.edit.quota')}${renderQuotaWithPrompt(
    quota,
    t
  )}`}
  // ...
/>
```

The `renderQuotaWithPrompt` helper function uses the translation function to properly format quota numbers according to the current language's conventions.

Sources: [web/default/src/pages/User/EditUser.js:153-164]()

### 6.2 Dynamic Content

For dynamic content that combines translated text with variables, string interpolation is used:

```jsx
// Example pattern for dynamic content
t('user.quota_display', { amount: quota })
```

This pattern ensures that sentence structure is preserved appropriately for each language, rather than concatenating translated fragments.

Sources: [web/default/src/pages/User/EditUser.js:153-157]()

## 7. Conclusion

The multi-language support in One API is primarily implemented through the frontend React application using the react-i18next library. This approach allows for a flexible, maintainable internationalization system that can be easily extended to support additional languages.

For administrators looking to customize or extend language support, focus on the translation files and ensure that all user interface elements have corresponding translation keys.
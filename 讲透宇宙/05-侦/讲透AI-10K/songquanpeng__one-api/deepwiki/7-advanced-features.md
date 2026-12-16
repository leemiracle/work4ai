<!-- source: DeepWiki mcp.deepwiki.com · repo songquanpeng/one-api · page 7 Advanced Features · fetched 2026-11-19 -->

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


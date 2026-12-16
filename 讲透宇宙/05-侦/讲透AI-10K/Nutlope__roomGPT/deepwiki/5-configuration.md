<!-- source: DeepWiki mcp.deepwiki.com · repo Nutlope/roomGPT · page 5 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.example.env](.example.env)
- [next.config.js](next.config.js)
- [utils/redis.ts](utils/redis.ts)

</details>



This document provides a comprehensive overview of the configuration options and settings for the RoomGPT system. It covers environment variables, Next.js configuration, and Redis setup required to run the application properly. For information about system architecture, see [System Architecture](#1.1), and for details on external integrations, refer to [External Integrations](#4).

## Environment Variables

RoomGPT requires several environment variables to function properly. These variables establish connections to external services and APIs that are essential for the application's operation.

### Required Environment Variables

| Variable | Purpose | Required |
|----------|---------|----------|
| `REPLICATE_API_KEY` | Authentication for Replicate AI service | Yes |
| `NEXT_PUBLIC_UPLOAD_API_KEY` | Authentication for Bytescale upload service | Yes |
| `UPSTASH_REDIS_REST_URL` | URL for Upstash Redis instance | Optional (for rate limiting) |
| `UPSTASH_REDIS_REST_TOKEN` | Authentication token for Upstash Redis | Optional (for rate limiting) |

These variables should be defined in a `.env` file at the root of the project. A template file `.example.env` is provided as a reference.

```mermaid
flowchart LR
    subgraph "Environment Configuration"
        env[".env file"]
        env_example[".example.env template"]
    end
    
    subgraph "External Services"
        replicate["Replicate AI API"]
        bytescale["Bytescale Upload"]
        redis["Upstash Redis"]
    end
    
    env --> |"REPLICATE_API_KEY"| replicate
    env --> |"NEXT_PUBLIC_UPLOAD_API_KEY"| bytescale
    env --> |"UPSTASH_REDIS_REST_URL\nUPSTASH_REDIS_REST_TOKEN"| redis
    env_example -.- |"provides template for"| env
```

Sources: [.example.env:1-7]()

## Next.js Configuration

RoomGPT uses Next.js as its framework, which requires specific configuration to handle image domains and other settings.

### Image Domains

The application needs to load images from external domains. These domains are specified in the `next.config.js` file:

```mermaid
flowchart LR
    subgraph "next.config.js"
        config["Next.js Configuration"]
    end
    
    subgraph "Image Domains"
        upcdn["upcdn.io"]
        replicate["replicate.delivery"]
    end
    
    config --> |"configures allowed domains"| upcdn
    config --> |"configures allowed domains"| replicate
```

The configuration specifies that images can be loaded from:
- `upcdn.io` - Bytescale's upload service domain
- `replicate.delivery` - Replicate AI's image delivery domain

This configuration is essential for the Next.js Image component to properly optimize and serve images from these external sources.

Sources: [next.config.js:1-7]()

## Redis Configuration

RoomGPT optionally uses Upstash Redis for rate limiting functionality. The Redis client is initialized conditionally based on the presence of required environment variables.

### Redis Client Initialization

```mermaid
flowchart TD
    env["Environment Variables"] --> check["Check for Redis Variables"]
    check -->|"Both variables present"| init["Initialize Redis Client"]
    check -->|"Variables missing"| skip["Set redis to undefined"]
    init --> client["Redis Client"]
    skip --> no_client["No Redis Client (Rate limiting disabled)"]
    
    subgraph "Redis Configuration Flow"
        check
        init
        skip
    end
```

The Redis client is created only if both `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN` environment variables are provided. If either is missing, the Redis client will be undefined, effectively disabling rate limiting functionality.

Sources: [utils/redis.ts:1-11]()

## Configuration Integration

The following diagram illustrates how configuration components integrate with the main application systems:

```mermaid
flowchart TD
    subgraph "Configuration Components"
        env[".env File"]
        next_config["next.config.js"]
        redis_config["Redis Configuration"]
    end
    
    subgraph "Application Systems"
        api["API Routes"]
        frontend["Frontend Components"]
        image_handling["Image Processing"]
    end
    
    subgraph "External Services"
        replicate_service["Replicate API"]
        bytescale_service["Bytescale Upload"]
        redis_service["Upstash Redis"]
    end
    
    env -->|"REPLICATE_API_KEY"| api
    env -->|"NEXT_PUBLIC_UPLOAD_API_KEY"| frontend
    env -->|"Redis Variables"| redis_config
    
    next_config -->|"Image Domain Config"| image_handling
    next_config -->|"React Strict Mode"| frontend
    
    redis_config -->|"Redis Client"| api
    
    api -->|"API Requests"| replicate_service
    frontend -->|"Image Upload"| bytescale_service
    api -->|"Rate Limiting"| redis_service
```

Sources: [.example.env:1-7](), [next.config.js:1-7](), [utils/redis.ts:1-11]()

## Configuration Setup Process

Setting up the RoomGPT configuration involves the following steps:

1. Create a `.env` file based on the `.example.env` template
2. Obtain API keys from Replicate and Bytescale
3. (Optional) Configure Upstash Redis for rate limiting
4. Ensure Next.js configuration is properly set up for image domains

```mermaid
sequenceDiagram
    participant Developer
    participant LocalEnv as Local Environment
    participant ReplicateAI as Replicate AI
    participant Bytescale
    participant UpstashRedis as Upstash Redis
    
    Developer->>ReplicateAI: Register and obtain API key
    Developer->>Bytescale: Register and obtain API key
    Developer->>UpstashRedis: (Optional) Create Redis instance
    
    Developer->>LocalEnv: Create .env file
    Developer->>LocalEnv: Add REPLICATE_API_KEY
    Developer->>LocalEnv: Add NEXT_PUBLIC_UPLOAD_API_KEY
    Developer->>LocalEnv: (Optional) Add Redis credentials
    
    Note over Developer,LocalEnv: Configuration complete
    
    LocalEnv->>ReplicateAI: Test connection
    LocalEnv->>Bytescale: Test connection
    LocalEnv->>UpstashRedis: (Optional) Test connection
```

Sources: [.example.env:1-7](), [utils/redis.ts:1-11]()

## Environment-Specific Configuration

RoomGPT handles different environments (development, production) through standard Next.js environment configuration methods. Environment variables can be configured differently based on the runtime environment:

| Environment | Configuration Approach |
|-------------|------------------------|
| Development | Local `.env` or `.env.local` file |
| Production | Environment variables configured in deployment platform (e.g., Vercel) |
| Testing | `.env.test` file or environment-specific variables |

This approach ensures that sensitive credentials are kept secure across different environments while maintaining the application's functionality.

Sources: [.example.env:1-7]()

---


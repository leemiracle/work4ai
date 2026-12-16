<!-- source: DeepWiki mcp.deepwiki.com · repo Nutlope/roomGPT · page 4 External Integrations · fetched 2026-11-19 -->

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.example.env](.example.env)
- [README.md](README.md)
- [utils/redis.ts](utils/redis.ts)

</details>



This page documents the third-party services integrated with RoomGPT and explains how they function within the application. RoomGPT relies on several external services to provide key functionality, including AI image generation, image storage, and rate limiting. For information about the main application architecture, see [System Architecture](#1.1).

## Integration Overview

RoomGPT integrates with three primary external services to deliver its core functionality:

```mermaid
flowchart TD
    subgraph "RoomGPT Application"
        Frontend["Frontend Components"]
        APIRoutes["API Routes"]
    end
    
    subgraph "External Services"
        Replicate["Replicate API
        (AI Image Generation)"]
        Bytescale["Bytescale
        (Image Upload & Storage)"]
        UpstashRedis["Upstash Redis
        (Rate Limiting)"]
    end
    
    Frontend -->|"Uploads images"| Bytescale
    Frontend -->|"Requests room transformation"| APIRoutes
    APIRoutes -->|"Checks rate limits"| UpstashRedis
    APIRoutes -->|"Sends image for processing"| Replicate
    Replicate -->|"Returns generated room image"| APIRoutes
    APIRoutes -->|"Returns result to user"| Frontend
```

Sources: [README.md:11-11](), [.example.env:1-6]()

## Service Integration Details

The following table provides a summary of each external integration, its purpose, and the required configuration:

| Service | Purpose | Environment Variables | Optional |
|---------|---------|------------------------|----------|
| Replicate API | AI image generation using ControlNet | `REPLICATE_API_KEY` | No |
| Bytescale | Image upload and storage | `NEXT_PUBLIC_UPLOAD_API_KEY` | No |
| Upstash Redis | Rate limiting to prevent abuse | `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN` | Yes |

Sources: [README.md:11-11](), [.example.env:1-6]()

## Data Flow Process

The following sequence diagram illustrates how data flows through the external integrations during a typical room transformation:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as RoomGPT Frontend
    participant API as Next.js API Route
    participant Redis as Upstash Redis
    participant Replicate as Replicate API
    participant Bytescale as Bytescale Storage
    
    User->>Frontend: Upload room image
    Frontend->>Bytescale: Store original image
    Bytescale->>Frontend: Return image URL
    Frontend->>API: Send image URL + room style
    
    alt Rate limiting enabled
        API->>Redis: Check rate limit for user
        Redis->>API: Return rate limit status
        
        alt Rate limit exceeded
            API->>Frontend: Return error message
            Frontend->>User: Display error
        end
    end
    
    API->>Replicate: Send image URL for transformation
    Replicate->>Replicate: Process with ControlNet model
    Replicate->>API: Return generated room image
    API->>Frontend: Return result
    Frontend->>User: Display original and generated images
```

Sources: [README.md:11-11](), [utils/redis.ts:1-11]()

## Replicate AI Integration

### Overview

Replicate hosts the ControlNet machine learning model that RoomGPT uses to generate redesigned room images. ControlNet is a neural network architecture that allows for controlled image generation while preserving the structure of the original image.

### Integration Details

The application sends the user's room image to Replicate's API, which processes it through the ControlNet model and returns a redesigned version based on the selected room style.

### Configuration

To use Replicate with RoomGPT:

1. Create an account on [Replicate](https://replicate.com/)
2. Generate an API token from your profile settings
3. Add the API token to your environment variables as `REPLICATE_API_KEY`

```mermaid
flowchart LR
    subgraph "RoomGPT"
        APIRoute["Next.js API Route
        (/generate/route.ts)"]
    end
    
    subgraph "Replicate"
        ReplicateAPI["Replicate API"]
        ControlNet["ControlNet ML Model"]
    end
    
    APIRoute -->|"1. Send room image"| ReplicateAPI
    ReplicateAPI -->|"2. Process with"| ControlNet
    ControlNet -->|"3. Generate result"| ReplicateAPI
    ReplicateAPI -->|"4. Return transformed image"| APIRoute
```

Sources: [README.md:11-11](), [README.md:21-25](), [.example.env:1-1]()

## Bytescale Upload Integration

### Overview

Bytescale (formerly known as Upload) provides image storage functionality for RoomGPT. When users upload room images, they are stored in Bytescale's cloud storage before being processed.

### Integration Details

The frontend uses Bytescale's upload widget to handle image uploads directly from the browser. Once uploaded, the image URL is passed to the API route for processing.

### Configuration

To use Bytescale with RoomGPT:

1. Create an account on [Bytescale](https://www.bytescale.com/)
2. Generate an API key
3. Add the API key to your environment variables as `NEXT_PUBLIC_UPLOAD_API_KEY`

```mermaid
flowchart LR
    subgraph "RoomGPT Frontend"
        UploadWidget["Bytescale Upload Widget"]
        DreamPage["/dream/page.tsx"]
    end
    
    subgraph "Bytescale"
        Storage["Cloud Storage"]
    end
    
    UploadWidget -->|"1. Upload room image"| Storage
    Storage -->|"2. Return image URL"| UploadWidget
    UploadWidget -->|"3. Provide image URL"| DreamPage
    DreamPage -->|"4. Send to API for processing"| APIRoute["API Route"]
```

Sources: [README.md:11-11](), [.example.env:2-2]()

## Upstash Redis Integration

### Overview

Upstash Redis is an optional integration that provides rate limiting functionality for RoomGPT. This helps prevent abuse of the system by limiting how many requests a user can make within a specific time period.

### Integration Details

The API route checks with Upstash Redis before processing a request to ensure the user hasn't exceeded their rate limit. The integration is optional - if environment variables aren't provided, rate limiting is disabled.

### Configuration

To use Upstash Redis with RoomGPT:

1. Create an account on [Upstash](https://upstash.com/)
2. Create a Redis database
3. Get the REST URL and REST token
4. Add them to your environment variables as `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN`

### Code Implementation

The Redis client is conditionally initialized based on the presence of environment variables:

```mermaid
flowchart TD
    subgraph "utils/redis.ts"
        Check["Check if environment 
        variables exist"]
        Initialize["Initialize Redis client"]
        Skip["Return undefined"]
    end
    
    subgraph "API Route"
        RateLimit["Rate limiting logic"]
        Process["Process request"]
    end
    
    Check -->|"Variables exist"| Initialize
    Check -->|"Variables don't exist"| Skip
    Initialize --> RateLimit
    Skip -->|"Skip rate limiting"| Process
    RateLimit -->|"Allow request"| Process
```

Sources: [utils/redis.ts:1-11](), [README.md:31-31](), [.example.env:4-6]()

The Redis client is initialized in [utils/redis.ts:3-9]() only if both required environment variables are present. This allows the application to run with or without rate limiting.

## Security and API Key Management

All API keys for external integrations are stored as environment variables. For local development, these are stored in a `.env` file (see [.example.env]() for the required variables). For production deployment, the environment variables are set in the hosting environment (e.g., Vercel).

Important security notes:

1. Never commit API keys to the repository
2. The `.env` file is included in `.gitignore` to prevent accidental key exposure
3. The `NEXT_PUBLIC_` prefix on the Bytescale API key indicates it's exposed to the client-side code

For more information about configuring these environment variables, see [Environment Variables](#5.1).

Sources: [.example.env:1-6](), [README.md:27-31]()

---


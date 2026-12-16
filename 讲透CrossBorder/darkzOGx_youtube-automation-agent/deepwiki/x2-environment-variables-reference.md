<!-- source: DeepWiki mcp.deepwiki.com · repo darkzOGx/youtube-automation-agent · extra page Environment Variables Reference · fetched 2026-11-17 -->

# Environment Variables Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)

</details>



This document provides a comprehensive reference for all environment variables used by the YouTube Automation Agent. Environment variables are loaded from the `.env` file at application startup and control system behavior, API integrations, content processing, and operational parameters.

For information about setting up API credentials (OAuth2 tokens and service account keys), see [API Credentials Setup](#2.2.2). For general configuration overview, see [Configuration](#2.2).

---

## Configuration Loading Architecture

The system loads environment variables at startup using a standardized process that validates required settings and applies defaults for optional parameters.

**Configuration Loading Flow**

```mermaid
graph TD
    Start["Application Startup"]
    LoadEnv["Load .env file<br/>(dotenv package)"]
    ValidateRequired["Validate Required Variables<br/>OPENAI_API_KEY"]
    ApplyDefaults["Apply Default Values<br/>NODE_ENV, PORT, LOG_LEVEL"]
    CheckOptional["Check Optional Features<br/>ENABLE_ANALYTICS, TTS_VOICE"]
    InitServices["Initialize Services<br/>OpenAI, YouTube, Database"]
    Ready["System Ready"]
    Error["Log Error & Exit"]

    Start --> LoadEnv
    LoadEnv --> ValidateRequired
    ValidateRequired -->|Missing Required| Error
    ValidateRequired -->|Valid| ApplyDefaults
    ApplyDefaults --> CheckOptional
    CheckOptional --> InitServices
    InitServices --> Ready
```

**Sources:** [.env.example:1-51]()

---

## Required vs Optional Variables

The system categorizes environment variables by their necessity for operation:

| Variable | Required | Default Value | Impact if Missing |
|----------|----------|---------------|-------------------|
| `OPENAI_API_KEY` | Yes | None | AI generation fails (GPT, DALL-E, TTS) |
| `NODE_ENV` | No | `"production"` | Logging verbosity reduced |
| `PORT` | No | `3456` | Server binds to default port |
| `CHANNEL_NAME` | No | `"YouTube Automation"` | Generic channel branding |
| `DEFAULT_AUTHOR` | No | `"AI Agent"` | Generic author attribution |
| `YOUTUBE_REGION` | No | `"US"` | US-centric trend data |
| `DEFAULT_PRIVACY_STATUS` | No | `"public"` | Videos published publicly |
| `LOG_LEVEL` | No | `"info"` | Standard logging verbosity |
| All other variables | No | Various | Feature-specific defaults applied |

**Sources:** [.env.example:4-51]()

---

## Variable Categories and Detailed Reference

### OpenAI Configuration

Variables controlling integration with OpenAI services (GPT-4, DALL-E 3, TTS).

```mermaid
graph LR
    subgraph "OpenAI Services"
        GPT["GPT-4<br/>Text Generation"]
        DALLE["DALL-E 3<br/>Image Generation"]
        TTS["TTS API<br/>Audio Narration"]
    end
    
    subgraph "Configuration"
        APIKey["OPENAI_API_KEY"]
    end
    
    subgraph "Agent Usage"
        CSA["Content Strategy Agent"]
        SWA["Script Writer Agent"]
        TDA["Thumbnail Designer Agent"]
        PMA["Production Management Agent"]
    end
    
    APIKey --> GPT
    APIKey --> DALLE
    APIKey --> TTS
    
    GPT --> CSA
    GPT --> SWA
    DALLE --> TDA
    TTS --> PMA
```

| Variable | Type | Description | Example Value |
|----------|------|-------------|---------------|
| `OPENAI_API_KEY` | String | OpenAI API authentication key | `"sk-proj-abc123..."` |

**Usage in Code:**
- Referenced during OpenAI client initialization
- Used by Script Writer Agent for GPT-4 text generation
- Used by Thumbnail Designer Agent for DALL-E 3 image generation
- Used by Production Management Agent for TTS audio generation

**Sources:** [.env.example:4-5]()

---

### Application Settings

Core application runtime configuration controlling server behavior and logging.

```mermaid
graph TB
    subgraph "Runtime Configuration"
        NodeEnv["NODE_ENV<br/>production|development"]
        Port["PORT<br/>3456"]
        LogLevel["LOG_LEVEL<br/>info|debug|warn|error"]
    end
    
    subgraph "Server Components"
        Express["Express HTTP Server<br/>dashboard/index.html"]
        Logger["Winston Logger<br/>Console + File"]
        Routes["API Routes<br/>/health /generate /schedule"]
    end
    
    Port --> Express
    NodeEnv --> Express
    NodeEnv --> Logger
    LogLevel --> Logger
    Express --> Routes
```

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `NODE_ENV` | String | `"production"` | Runtime environment mode. Controls logging verbosity and error detail exposure. |
| `PORT` | Integer | `3456` | HTTP server listening port for web dashboard and API endpoints. |
| `LOG_LEVEL` | String | `"info"` | Winston logging level: `error`, `warn`, `info`, `debug`, `verbose`. |

**Behavioral Differences:**

| Aspect | `NODE_ENV=production` | `NODE_ENV=development` |
|--------|----------------------|------------------------|
| Stack Traces | Suppressed | Full stack traces exposed |
| Logging Verbosity | INFO and above | DEBUG and above |
| Error Messages | Generic | Detailed with code context |
| Performance Optimizations | Enabled | Disabled for debugging |

**Sources:** [.env.example:7-10]()

---

### Channel Settings

Variables defining channel identity and branding used throughout content generation.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `CHANNEL_NAME` | String | `"Your Channel Name"` | YouTube channel name used in content metadata and branding. |
| `DEFAULT_AUTHOR` | String | `"Your Name"` | Default author attribution for generated content. |
| `TARGET_AUDIENCE` | String | `"Your target audience..."` | Audience description used by Content Strategy Agent for targeting. |

**Agent Integration:**

```mermaid
graph LR
    subgraph "Channel Variables"
        ChannelName["CHANNEL_NAME"]
        Author["DEFAULT_AUTHOR"]
        Audience["TARGET_AUDIENCE"]
    end
    
    subgraph "Agents"
        CSA["Content Strategy Agent<br/>uses TARGET_AUDIENCE"]
        SWA["Script Writer Agent<br/>uses CHANNEL_NAME, DEFAULT_AUTHOR"]
        SEOA["SEO Optimizer Agent<br/>uses CHANNEL_NAME"]
    end
    
    ChannelName --> SWA
    ChannelName --> SEOA
    Author --> SWA
    Audience --> CSA
    
    CSA -->|Strategy| SWA
```

**Usage Examples:**
- Content Strategy Agent queries YouTube API for `TARGET_AUDIENCE` demographics
- Script Writer Agent includes `DEFAULT_AUTHOR` in video credits
- SEO Optimizer Agent incorporates `CHANNEL_NAME` in metadata optimization

**Sources:** [.env.example:12-15]()

---

### YouTube Settings

Configuration for YouTube API interaction and default publishing parameters.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `YOUTUBE_REGION` | String | `"US"` | ISO 3166-1 alpha-2 country code for trending data and region-specific content. |
| `DEFAULT_PRIVACY_STATUS` | String | `"public"` | Default video privacy: `public`, `unlisted`, `private`. |

**Privacy Status Options:**

| Value | Behavior | Use Case |
|-------|----------|----------|
| `public` | Visible to all users, appears in search/recommendations | Standard publishing |
| `unlisted` | Accessible via direct link only, not searchable | Testing, preview |
| `private` | Only visible to authorized channel users | Draft storage |

**Regional Content Optimization:**

The `YOUTUBE_REGION` variable affects:
- Content Strategy Agent trend analysis (queries region-specific trending videos)
- SEO Optimizer Agent keyword selection (region-appropriate search terms)
- Publishing Scheduling Agent optimal timing (timezone-aware scheduling)

**Sources:** [.env.example:17-19]()

---

### Content Settings

Variables controlling automated content processing, image optimization, and formatting.

```mermaid
graph TB
    subgraph "Content Processing Pipeline"
        Input["Generated Content<br/>Script, Images, Metadata"]
        
        Shorten["AUTO_SHORTEN_CONTENT<br/>true|false"]
        Backlinks["AUTO_ADD_BACKLINKS<br/>true|false"]
        Format["PRESERVE_FORMATTING<br/>true|false"]
        Resize["AUTO_RESIZE_IMAGES<br/>true|false"]
        
        ImageOpts["MAX_IMAGE_WIDTH: 1280<br/>MAX_IMAGE_HEIGHT: 720<br/>IMAGE_QUALITY: 90"]
        
        Output["Optimized Assets<br/>Ready for Production"]
    end
    
    Input --> Shorten
    Input --> Backlinks
    Input --> Format
    Input --> Resize
    
    Resize --> ImageOpts
    
    Shorten --> Output
    Backlinks --> Output
    Format --> Output
    ImageOpts --> Output
```

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `AUTO_SHORTEN_CONTENT` | Boolean | `true` | Automatically trim verbose content to optimize engagement metrics. |
| `AUTO_ADD_BACKLINKS` | Boolean | `true` | Insert channel/website backlinks in video descriptions. |
| `PRESERVE_FORMATTING` | Boolean | `true` | Maintain markdown/HTML formatting in descriptions. |
| `AUTO_RESIZE_IMAGES` | Boolean | `true` | Automatically resize images to YouTube-optimal dimensions. |
| `MAX_IMAGE_WIDTH` | Integer | `1280` | Maximum width for generated thumbnails (YouTube standard: 1280x720). |
| `MAX_IMAGE_HEIGHT` | Integer | `720` | Maximum height for generated thumbnails (16:9 aspect ratio). |
| `IMAGE_QUALITY` | Integer | `90` | JPEG quality percentage (0-100). Higher = better quality, larger file. |

**Image Optimization Strategy:**

YouTube thumbnail requirements:
- **Resolution:** 1280x720 pixels (16:9 aspect ratio)
- **File Size:** < 2MB
- **Format:** JPG, GIF, or PNG

The system applies these transformations:
1. Resize to `MAX_IMAGE_WIDTH` × `MAX_IMAGE_HEIGHT` maintaining aspect ratio
2. Compress to `IMAGE_QUALITY` percentage
3. Validate file size < 2MB
4. Convert to JPEG if necessary

**Sources:** [.env.example:21-28]()

---

### Rate Limiting

Configuration for API request throttling and delay management to respect service quotas.

```mermaid
graph LR
    subgraph "Rate Limit Configuration"
        GlobalLimit["GLOBAL_RATE_LIMIT_PER_HOUR<br/>50 requests/hour"]
        PostDelay["DEFAULT_DELAY_BETWEEN_POSTS<br/>60000ms (1 minute)"]
    end
    
    subgraph "Protected Operations"
        YTUpload["YouTube Upload<br/>Publishing Scheduling Agent"]
        AIGen["AI Generation<br/>OpenAI API Calls"]
        Analytics["Analytics Query<br/>Analytics Optimization Agent"]
    end
    
    subgraph "Rate Limiter"
        TokenBucket["Token Bucket Algorithm<br/>Tracks request counts"]
        DelayQueue["Delay Queue<br/>Enforces minimum spacing"]
    end
    
    GlobalLimit --> TokenBucket
    PostDelay --> DelayQueue
    
    TokenBucket --> YTUpload
    TokenBucket --> AIGen
    TokenBucket --> Analytics
    
    DelayQueue --> YTUpload
```

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `GLOBAL_RATE_LIMIT_PER_HOUR` | Integer | `50` | Maximum API requests across all services per hour. |
| `DEFAULT_DELAY_BETWEEN_POSTS` | Integer | `60000` | Minimum milliseconds between YouTube publishes (60000ms = 1 minute). |

**Rate Limit Application:**

| Service | Default Quota | Enforced By | Purpose |
|---------|---------------|-------------|---------|
| YouTube Data API | 10,000 units/day | `GLOBAL_RATE_LIMIT_PER_HOUR` | Prevent quota exhaustion |
| OpenAI API | Model-dependent | `GLOBAL_RATE_LIMIT_PER_HOUR` | Cost control |
| YouTube Publishing | N/A | `DEFAULT_DELAY_BETWEEN_POSTS` | Avoid spam detection |

**Quota Considerations:**

YouTube API operation costs:
- Video upload: 1600 units
- Thumbnail set: 50 units
- Video metadata update: 50 units

With `GLOBAL_RATE_LIMIT_PER_HOUR=50`, the system can safely upload ~3 videos per hour while staying under daily quota.

**Sources:** [.env.example:30-32]()

---

### TTS Settings

Text-to-speech voice configuration for audio narration generation.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `TTS_VOICE` | String | `"en-US-JennyNeural"` | Azure TTS voice identifier or OpenAI TTS voice (`alloy`, `echo`, `fable`, `onyx`, `nova`, `shimmer`). |

**Available Voice Options:**

**OpenAI TTS Voices:**
- `alloy`: Neutral, balanced tone
- `echo`: Male, clear pronunciation
- `fable`: British accent, expressive
- `onyx`: Deep male voice
- `nova`: Female, friendly
- `shimmer`: Female, warm and engaging

**Azure Neural Voices (if using Azure TTS):**
- `en-US-JennyNeural`: Female, conversational
- `en-US-GuyNeural`: Male, professional
- `en-GB-SoniaNeural`: British female
- `en-AU-NatashaNeural`: Australian female

The Production Management Agent uses this variable when generating audio narration from scripts.

**Sources:** [.env.example:34-35]()

---

### Security

Authentication and authorization configuration for API access and dashboard security.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `JWT_SECRET` | String | `"generate-a-random-secret-here"` | Secret key for JWT token signing. **Must be changed in production.** |

**Security Requirements:**

```mermaid
graph TB
    subgraph "Authentication Flow"
        Client["API Client<br/>Dashboard / External"]
        Request["HTTP Request<br/>+ JWT Token"]
        Middleware["JWT Verification Middleware"]
        Secret["JWT_SECRET"]
        Protected["Protected Endpoint<br/>/generate /schedule"]
        Public["Public Endpoint<br/>/health"]
    end
    
    Client --> Request
    Request -->|Has Token?| Middleware
    Request -->|No Auth Required| Public
    Middleware --> Secret
    Secret -->|Valid| Protected
    Secret -->|Invalid| Reject["401 Unauthorized"]
```

**JWT Secret Generation:**

For production environments, generate a cryptographically secure secret:

```bash
# Node.js
node -e "console.log(require('crypto').randomBytes(64).toString('hex'))"

# OpenSSL
openssl rand -hex 64

# Python
python3 -c "import secrets; print(secrets.token_hex(64))"
```

The `JWT_SECRET` must be:
- Minimum 256 bits (32 bytes) for HS256
- Unique per environment
- Never committed to version control
- Rotated periodically (recommended: every 90 days)

**Sources:** [.env.example:37-38]()

---

### Analytics & Monitoring

Configuration for performance tracking, database storage, and system monitoring.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `ENABLE_ANALYTICS` | Boolean | `true` | Enable/disable analytics collection by Analytics Optimization Agent. |
| `ANALYTICS_DB_PATH` | String | `"./data/analytics.db"` | SQLite database file path for analytics storage. |

**Analytics Data Flow:**

```mermaid
graph TB
    subgraph "Analytics Pipeline"
        YT["YouTube Analytics API"]
        AOA["Analytics Optimization Agent"]
        DB[("analytics.db<br/>ANALYTICS_DB_PATH")]
        CSA["Content Strategy Agent"]
    end
    
    subgraph "Configuration"
        Enable["ENABLE_ANALYTICS<br/>true|false"]
        DBPath["ANALYTICS_DB_PATH<br/>./data/analytics.db"]
    end
    
    Enable -->|true| AOA
    Enable -->|false| Skip["Skip Collection"]
    DBPath --> DB
    
    YT -->|Performance Metrics| AOA
    AOA -->|Store| DB
    DB -->|Historical Data| CSA
    CSA -->|Informed Strategy| Next["Next Content Generation"]
```

**Analytics Database Schema:**

The database stores:
- **Video Performance:** Views, watch time, CTR, engagement rate
- **Traffic Sources:** Search, suggested, external, direct
- **Audience Demographics:** Age, gender, geography
- **SEO Performance:** Keyword rankings, impression share
- **Temporal Metrics:** Hour-by-hour, day-by-day trends

When `ENABLE_ANALYTICS=false`, the Analytics Optimization Agent skips data collection but Content Strategy Agent loses historical performance context.

**Sources:** [.env.example:40-42]()

---

### File Upload Settings

Configuration for file size limits and storage paths for asset management.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `MAX_FILE_SIZE` | Integer | `52428800` | Maximum file size in bytes (52428800 = 50MB). |
| `UPLOAD_PATH` | String | `"./uploads"` | Directory path for temporary file uploads (thumbnails, captions). |

**File Size Calculations:**

| Format | Bytes | Human-Readable |
|--------|-------|----------------|
| Default | 52428800 | 50 MB |
| YouTube Video Max | 268435456000 | 256 GB |
| YouTube Thumbnail Max | 2097152 | 2 MB |

**Storage Architecture:**

```mermaid
graph TB
    subgraph "Upload Processing"
        Upload["File Upload"]
        Validate["Size Validation<br/>MAX_FILE_SIZE"]
        Store["Temporary Storage<br/>UPLOAD_PATH"]
        Process["Asset Processing"]
        Permanent["Move to data/"]
        Cleanup["Delete from uploads/"]
    end
    
    Upload --> Validate
    Validate -->|< MAX_FILE_SIZE| Store
    Validate -->|> MAX_FILE_SIZE| Reject["413 Payload Too Large"]
    Store --> Process
    Process --> Permanent
    Process --> Cleanup
```

The `UPLOAD_PATH` directory is used for:
- Thumbnail images generated by Thumbnail Designer Agent
- Temporary audio files during TTS generation
- Caption/subtitle files before YouTube upload
- Intermediate video processing assets

Files are moved from `UPLOAD_PATH` to `data/` directories after successful processing. The upload directory is periodically cleaned to reclaim disk space.

**Sources:** [.env.example:44-46]()

---

### Error Handling

Retry mechanism configuration for transient failure resilience.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `RETRY_ATTEMPTS` | Integer | `3` | Number of retry attempts for failed operations. |
| `RETRY_DELAY` | Integer | `5000` | Milliseconds between retry attempts (5000ms = 5 seconds). |

**Retry Strategy:**

```mermaid
graph LR
    subgraph "Retry Logic"
        Operation["API Operation<br/>YouTube / OpenAI"]
        Attempt["Attempt Counter<br/>0 → RETRY_ATTEMPTS"]
        Delay["Wait RETRY_DELAY<br/>Exponential Backoff"]
        Success["Operation Success"]
        Failure["Final Failure<br/>Log & Alert"]
    end
    
    Operation --> Attempt
    Attempt -->|Success| Success
    Attempt -->|Failure| Check{"Counter <<br/>RETRY_ATTEMPTS?"}
    Check -->|Yes| Delay
    Check -->|No| Failure
    Delay --> Operation
```

**Retryable Operations:**

| Operation | Retry Conditions | Non-Retryable Errors |
|-----------|------------------|----------------------|
| YouTube Upload | Network errors, 5xx server errors | 400 Bad Request, 403 Forbidden |
| OpenAI API | Rate limit (429), timeout | 401 Unauthorized, 400 Invalid |
| Database Write | Lock timeout, connection lost | Schema errors, constraint violations |
| File I/O | EBUSY, EAGAIN | ENOENT (file not found), EACCES (permission denied) |

**Backoff Calculation:**

The actual delay increases exponentially with each attempt:
- Attempt 1: `RETRY_DELAY` ms (5000ms)
- Attempt 2: `RETRY_DELAY * 2` ms (10000ms)
- Attempt 3: `RETRY_DELAY * 4` ms (20000ms)

This exponential backoff prevents overwhelming services during outages while allowing recovery from transient failures.

**Sources:** [.env.example:48-50]()

---

## Environment Variable Validation

The system performs validation at startup to ensure operational readiness.

**Validation Process:**

```mermaid
graph TD
    Start["Load .env"]
    CheckRequired["Check OPENAI_API_KEY"]
    CheckTypes["Validate Data Types<br/>PORT → Integer<br/>ENABLE_ANALYTICS → Boolean"]
    CheckRanges["Validate Ranges<br/>PORT: 1024-65535<br/>IMAGE_QUALITY: 0-100"]
    CheckPaths["Validate Paths<br/>UPLOAD_PATH exists<br/>ANALYTICS_DB_PATH writable"]
    WarnDeprecated["Warn Deprecated Variables"]
    Ready["Validation Complete"]
    Exit["Exit with Error Code 1"]
    
    Start --> CheckRequired
    CheckRequired -->|Missing| Exit
    CheckRequired -->|Present| CheckTypes
    CheckTypes -->|Invalid| Exit
    CheckTypes -->|Valid| CheckRanges
    CheckRanges -->|Invalid| Exit
    CheckRanges -->|Valid| CheckPaths
    CheckPaths -->|Invalid| Exit
    CheckPaths -->|Valid| WarnDeprecated
    WarnDeprecated --> Ready
```

**Validation Rules:**

| Variable | Validation Rule | Error Message |
|----------|----------------|---------------|
| `OPENAI_API_KEY` | Non-empty string starting with `sk-` | "OPENAI_API_KEY must start with 'sk-'" |
| `PORT` | Integer between 1024-65535 | "PORT must be 1024-65535" |
| `LOG_LEVEL` | One of: error, warn, info, debug, verbose | "Invalid LOG_LEVEL" |
| `DEFAULT_PRIVACY_STATUS` | One of: public, unlisted, private | "Invalid privacy status" |
| `IMAGE_QUALITY` | Integer between 0-100 | "IMAGE_QUALITY must be 0-100" |
| `RETRY_ATTEMPTS` | Integer ≥ 0 | "RETRY_ATTEMPTS must be non-negative" |

**Sources:** [.env.example:1-51]()

---

## Environment-Specific Configuration

The system supports multiple environment configurations for development, staging, and production deployment.

**Configuration Strategy:**

| Environment | `.env` File | Characteristics |
|-------------|-------------|-----------------|
| Development | `.env.development` | Debug logging, relaxed rate limits, test credentials |
| Staging | `.env.staging` | Production-like, separate YouTube channel, reduced quotas |
| Production | `.env` | Production credentials, strict limits, monitoring enabled |
| Testing | `.env.test` | Mock services, in-memory database, no external API calls |

**Example: Development vs Production:**

```bash
# .env.development
NODE_ENV=development
LOG_LEVEL=debug
GLOBAL_RATE_LIMIT_PER_HOUR=100
DEFAULT_PRIVACY_STATUS=unlisted
ENABLE_ANALYTICS=false

# .env (production)
NODE_ENV=production
LOG_LEVEL=info
GLOBAL_RATE_LIMIT_PER_HOUR=50
DEFAULT_PRIVACY_STATUS=public
ENABLE_ANALYTICS=true
JWT_SECRET=<cryptographically-secure-secret>
```

**Loading Environment-Specific Configuration:**

The application can load environment-specific files using:

```bash
# Specify environment
NODE_ENV=development node index.js

# Or use dotenv-cli
dotenv -e .env.staging -- node index.js
```

**Sources:** [.env.example:7-10]()

---

## Configuration File Location

The `.env` file must be located in the project root directory (same directory as `package.json`). The `.env.example` file serves as a template with all available variables and should be copied to create the actual `.env` file:

```bash
cp .env.example .env
# Edit .env with your actual values
```

**Important:** The `.env` file is excluded from version control via `.gitignore` to prevent credential exposure. Never commit this file to the repository.

**Sources:** [.env.example:1-2]()

---


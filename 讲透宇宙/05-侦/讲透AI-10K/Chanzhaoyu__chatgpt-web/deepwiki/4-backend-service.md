<!-- source: DeepWiki mcp.deepwiki.com · repo Chanzhaoyu/chatgpt-web · page 4 Backend Service · fetched 2026-11-19 -->

# Backend Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [service/package.json](service/package.json)
- [service/pnpm-lock.yaml](service/pnpm-lock.yaml)
- [service/src/chatgpt/index.ts](service/src/chatgpt/index.ts)

</details>



## Purpose and Scope

The Backend Service is an Express.js application that serves as the middleware between the frontend user interface and the ChatGPT APIs. It handles API communication, authentication, rate limiting, proxy configuration, and efficiently streams responses back to the client.

For information about how the backend integrates with specific ChatGPT APIs, see [ChatGPT Integration](#4.2).

## Architecture

### Backend Service Architecture Diagram

```mermaid
graph TD
    Client["Frontend Client"] <-->|"HTTP Requests/Responses"| APILayer["Express API Layer"]
    
    APILayer --> Auth["Authentication & Rate Limiting"]
    Auth --> ChatProcessor["chatReplyProcess Function"]
    
    ChatProcessor --> APISelector["API Mode Selector"]
    
    APISelector -->|"OPENAI_API_KEY"| OfficialAPI["ChatGPTAPI"]
    APISelector -->|"OPENAI_ACCESS_TOKEN"| UnofficialAPI["ChatGPTUnofficialProxyAPI"]
    
    OfficialAPI --> ProxyManager["setupProxy Function"]
    UnofficialAPI --> ProxyManager
    
    ProxyManager -->|"SOCKS_PROXY_HOST/PORT"| SOCKSProxy["SOCKS Proxy"]
    ProxyManager -->|"HTTPS_PROXY"| HTTPSProxy["HTTPS Proxy"]
    
    SOCKSProxy --> OpenAI["OpenAI API"]
    HTTPSProxy --> OpenAI
    ProxyManager -->|"Direct"| OpenAI
    
    UnofficialAPI --> ReverseProxy["API_REVERSE_PROXY"]
    ReverseProxy --> ChatGPTBackend["ChatGPT Backend"]
```

The backend service is built on Node.js and Express.js framework. It processes incoming requests from the frontend, routes them to the appropriate ChatGPT API implementation, and handles streaming responses back to the client.

Key components:
- **Express API Layer**: Handles HTTP requests and responses
- **Authentication & Rate Limiting**: Validates requests and enforces usage limits
- **Chat Processing**: Formats messages and manages API interactions
- **API Mode Selector**: Chooses between official and unofficial APIs based on configuration
- **Proxy Manager**: Configures and manages proxy connections for API requests

Sources: [service/package.json](), [service/src/chatgpt/index.ts]()

## Request Processing Flow

### Chat Request Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant Express as "Express API"
    participant Auth as "Authentication"
    participant Rate as "Rate Limiter"
    participant Chat as "chatReplyProcess"
    participant API as "ChatGPT API/Proxy"
    participant OpenAI as "OpenAI API"
    
    Client->>Express: POST /chat-process
    Express->>Auth: Validate AUTH_SECRET_KEY (if configured)
    Auth->>Rate: Check MAX_REQUEST_PER_HOUR (if configured)
    Rate->>Chat: Process chat request
    
    Chat->>API: api.sendMessage(message, options)
    
    alt Official API (ChatGPTAPI)
        API->>OpenAI: Request to OpenAI API endpoint
    else Unofficial API (ChatGPTUnofficialProxyAPI)
        API->>OpenAI: Request via reverse proxy
    end
    
    loop For each chunk of response
        OpenAI-->>API: Stream response chunk
        API-->>Chat: Process chunk (onProgress callback)
        Chat-->>Express: Format response
        Express-->>Client: Stream response chunk
    end
```

When the frontend sends a chat request, it goes through the following steps:
1. Request is received by the Express API
2. Authentication is verified if `AUTH_SECRET_KEY` is configured
3. Rate limiting is applied if `MAX_REQUEST_PER_HOUR` is set
4. The `chatReplyProcess` function processes the request:
   - Formats the message with appropriate options
   - Handles system messages and temperature settings
   - Maintains conversation context
5. The message is sent to the selected ChatGPT API
6. The response is streamed back to the client in chunks
7. Error handling captures and translates API errors to user-friendly messages

Sources: [service/src/chatgpt/index.ts:105-139]()

## API Integration

The backend supports two methods for accessing ChatGPT:

### Dual API Mode Diagram

```mermaid
graph TD
    Config["Environment Variables"] --> Decision{"OPENAI_API_KEY exists?"}
    
    Decision -->|"Yes"| OfficialAPI["ChatGPTAPI Mode"]
    Decision -->|"No"| UnofficialCheck{"OPENAI_ACCESS_TOKEN exists?"}
    
    UnofficialCheck -->|"Yes"| UnofficialAPI["ChatGPTUnofficialProxyAPI Mode"]
    UnofficialCheck -->|"No"| Error["Error: Missing credentials"]
    
    OfficialAPI --> OfficialConfig["Configure with:
                                  - OPENAI_API_KEY
                                  - OPENAI_API_MODEL
                                  - OPENAI_API_BASE_URL"]
    
    UnofficialAPI --> UnofficialConfig["Configure with:
                                      - OPENAI_ACCESS_TOKEN
                                      - API_REVERSE_PROXY
                                      - OPENAI_API_MODEL"]
    
    OfficialConfig --> Usage["API Usage Tracking"]
    OfficialConfig --> Models["Model Configuration"]
    UnofficialConfig --> ProxySetup["Reverse Proxy Setup"]
```

1. **Official API Mode (ChatGPTAPI)**
   - Uses OpenAI's official API with an API key
   - More reliable and officially supported
   - Requires payment based on token usage
   - Configurable model selection (default: gpt-3.5-turbo)
   - Adjustable token limits based on model type

2. **Unofficial Proxy Mode (ChatGPTUnofficialProxyAPI)**
   - Uses an unofficial proxy with an access token
   - Free to use but less reliable
   - May break with changes to ChatGPT's frontend
   - Uses a reverse proxy to bypass Cloudflare (default: https://ai.fakeopen.com/api/conversation)

The mode selection happens in [service/src/chatgpt/index.ts:37-103]() during the initialization of the service.

Sources: [service/src/chatgpt/index.ts:30-103](), [README.md:41-66]()

## Backend API Endpoints

While the complete API routes are not visible in the provided code, the backend appears to expose the following endpoints:

1. **Chat Processing Endpoint**
   - Likely at `/chat-process`
   - Handles chat message processing
   - Uses `chatReplyProcess` function to communicate with ChatGPT APIs
   - Supports streaming responses

2. **Configuration Endpoint**
   - Likely at `/config`
   - Returns backend configuration information
   - Uses `chatConfig` function to gather and return configuration data

Sources: [service/src/chatgpt/index.ts:105-139](), [service/src/chatgpt/index.ts:191-202]()

## Environment Configuration

### Configuration System Diagram

```mermaid
graph TD
    EnvFile[".env File"] --> EnvVars["Environment Variables"]
    DockerCompose["docker-compose.yml"] --> EnvVars
    CommandLine["Command Line Arguments"] --> EnvVars
    
    EnvVars --> ApiConfig["API Configuration"]
    EnvVars --> ProxyConfig["Proxy Configuration"]
    EnvVars --> SecurityConfig["Security Configuration"]
    EnvVars --> TimeoutConfig["Timeout Configuration"]
    
    ApiConfig --> OPENAI_API_KEY["OPENAI_API_KEY: API key for official API"]
    ApiConfig --> OPENAI_ACCESS_TOKEN["OPENAI_ACCESS_TOKEN: Access token for unofficial API"]
    ApiConfig --> OPENAI_API_MODEL["OPENAI_API_MODEL: Model to use (default: gpt-3.5-turbo)"]
    ApiConfig --> OPENAI_API_BASE_URL["OPENAI_API_BASE_URL: Base URL for API requests"]
    ApiConfig --> API_REVERSE_PROXY["API_REVERSE_PROXY: URL for reverse proxy"]
    ApiConfig --> OPENAI_API_DISABLE_DEBUG["OPENAI_API_DISABLE_DEBUG: Disable debug logs"]
    
    ProxyConfig --> SOCKS_PROXY_HOST["SOCKS_PROXY_HOST: SOCKS proxy hostname"]
    ProxyConfig --> SOCKS_PROXY_PORT["SOCKS_PROXY_PORT: SOCKS proxy port"]
    ProxyConfig --> SOCKS_PROXY_USERNAME["SOCKS_PROXY_USERNAME: SOCKS proxy username"]
    ProxyConfig --> SOCKS_PROXY_PASSWORD["SOCKS_PROXY_PASSWORD: SOCKS proxy password"]
    ProxyConfig --> HTTPS_PROXY["HTTPS_PROXY: HTTPS proxy URL"]
    ProxyConfig --> ALL_PROXY["ALL_PROXY: Global proxy URL"]
    
    SecurityConfig --> AUTH_SECRET_KEY["AUTH_SECRET_KEY: Access permission key"]
    SecurityConfig --> MAX_REQUEST_PER_HOUR["MAX_REQUEST_PER_HOUR: Rate limiting"]
    
    TimeoutConfig --> TIMEOUT_MS["TIMEOUT_MS: Request timeout in milliseconds"]
```

The backend service is highly configurable through environment variables, which can be set in the `.env` file, docker-compose.yml, or via command line.

### Key Configuration Options

| Environment Variable | Purpose | Default |
|---------------------|---------|---------|
| `OPENAI_API_KEY` | API key for official OpenAI API | None |
| `OPENAI_ACCESS_TOKEN` | Access token for unofficial proxy API | None |
| `OPENAI_API_MODEL` | Model to use for requests | gpt-3.5-turbo |
| `OPENAI_API_BASE_URL` | Base URL for API requests | https://api.openai.com |
| `API_REVERSE_PROXY` | URL for reverse proxy | https://ai.fakeopen.com/api/conversation |
| `AUTH_SECRET_KEY` | Secret key for access control | None (no auth) |
| `MAX_REQUEST_PER_HOUR` | Maximum requests per hour | 0 (unlimited) |
| `TIMEOUT_MS` | Request timeout in milliseconds | 100000 (100s) |
| `SOCKS_PROXY_HOST` | SOCKS proxy hostname | None |
| `SOCKS_PROXY_PORT` | SOCKS proxy port | None |
| `HTTPS_PROXY` | HTTPS proxy URL | None |
| `ALL_PROXY` | Global proxy URL | None |

Sources: [README.md:152-175](), [service/src/chatgpt/index.ts:15-34]()

## Proxy Support

### Proxy Configuration Diagram

```mermaid
graph TD
    SetupProxy["setupProxy Function"] --> CheckSOCKS{"SOCKS Proxy Configured?"}
    
    CheckSOCKS -->|"Yes"| ConfigureSOCKS["Configure SocksProxyAgent with:
                                        - hostname
                                        - port
                                        - username (if provided)
                                        - password (if provided)"]
    
    CheckSOCKS -->|"No"| CheckHTTPS{"HTTPS or ALL_PROXY Configured?"}
    
    CheckHTTPS -->|"Yes"| ConfigureHTTPS["Configure HttpsProxyAgent with proxy URL"]
    
    CheckHTTPS -->|"No"| DirectFetch["Use direct fetch without proxy"]
    
    ConfigureSOCKS --> CustomFetch["Use custom fetch with proxy agent"]
    ConfigureHTTPS --> CustomFetch
    DirectFetch --> StandardFetch["Use standard fetch"]
    
    CustomFetch --> APIRequests["API Requests"]
    StandardFetch --> APIRequests
```

The backend supports multiple proxy configurations for making requests to the ChatGPT APIs:

1. **SOCKS Proxy**
   - Configured with `SOCKS_PROXY_HOST` and `SOCKS_PROXY_PORT`
   - Optional authentication with `SOCKS_PROXY_USERNAME` and `SOCKS_PROXY_PASSWORD`
   - Uses `socks-proxy-agent` package

2. **HTTPS Proxy**
   - Configured with `HTTPS_PROXY` or `ALL_PROXY`
   - Uses `https-proxy-agent` package
   - Supports http, https, and socks5 protocols

3. **Direct Connection**
   - Used when no proxy is configured

The proxy setup is managed by the `setupProxy` function in [service/src/chatgpt/index.ts:204-230]().

Sources: [service/src/chatgpt/index.ts:204-230](), [service/package.json:26-36]()

## Error Handling

The backend provides standardized error handling for common API errors:

### Error Codes and Messages

| Error Code | Error Message |
|------------|---------------|
| 401 | [OpenAI] 提供错误的API密钥 \| Incorrect API key provided |
| 403 | [OpenAI] 服务器拒绝访问，请稍后再试 \| Server refused to access, please try again later |
| 502 | [OpenAI] 错误的网关 \| Bad Gateway |
| 503 | [OpenAI] 服务器繁忙，请稍后再试 \| Server is busy, please try again later |
| 504 | [OpenAI] 网关超时 \| Gateway Time-out |
| 500 | [OpenAI] 服务器繁忙，请稍后再试 \| Internal Server Error |

When an error occurs during API communication, the error code is mapped to a user-friendly message and returned to the client.

Sources: [service/src/chatgpt/index.ts:17-24](), [service/src/chatgpt/index.ts:132-138]()

## Usage Tracking

The backend includes functionality to track API usage for the official OpenAI API:

### Usage Tracking Flow

```mermaid
sequenceDiagram
    participant Config as "chatConfig Function"
    participant Usage as "fetchUsage Function"
    participant FormatDate as "formatDate Function"
    participant OpenAI as "OpenAI Billing API"
    
    Config->>Usage: Request current usage
    
    Usage->>FormatDate: Get start and end dates (current month)
    FormatDate-->>Usage: Return formatted dates
    
    Usage->>OpenAI: Request usage data
    OpenAI-->>Usage: Return usage data
    
    Usage->>Usage: Calculate and format usage amount
    Usage-->>Config: Return formatted usage string
    
    Config->>Client: Return configuration with usage
```

The backend fetches API usage information from the OpenAI billing API for the current month and returns it as part of the configuration response. This allows users to monitor their API costs.

Sources: [service/src/chatgpt/index.ts:141-179](), [service/src/chatgpt/index.ts:181-189](), [service/src/chatgpt/index.ts:191-202]()

## Deployment Options

The backend service can be deployed in various ways:

1. **Docker Deployment**
   - Using the provided Dockerfile
   - Configure with environment variables
   - Example:
     ```bash
     docker run --name chatgpt-web -d -p 127.0.0.1:3002:3002 --env OPENAI_API_KEY=your_api_key chatgpt-web
     ```

2. **Railway Deployment**
   - One-click deployment with the Railway button
   - Configure environment variables in the Railway dashboard

3. **Kubernetes (Sealos) Deployment**
   - One-click deployment with the Sealos button
   - Configure environment variables in the Sealos dashboard

4. **Manual Deployment**
   - Copy the `service` folder to a server with Node.js
   - Install dependencies with `pnpm install`
   - Build with `pnpm build`
   - Run with `pnpm prod`

For more detailed deployment instructions, see [Deployment](#6).

Sources: [README.md:176-304]()

## Node.js Requirements

The backend service requires:
- Node.js version `^16 || ^18 || ^20`
- PNPM for package management

Run the following commands to start the backend in development mode:

```bash
cd service
pnpm install
pnpm start
```

For production deployment, build the service first:

```bash
cd service
pnpm install
pnpm build
pnpm prod
```

Sources: [README.md:90-104](), [service/package.json:14-24]()

---


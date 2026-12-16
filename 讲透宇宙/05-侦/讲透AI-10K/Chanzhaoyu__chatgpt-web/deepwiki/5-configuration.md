<!-- source: DeepWiki mcp.deepwiki.com · repo Chanzhaoyu/chatgpt-web · page 5 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [CONTRIBUTING.en.md](CONTRIBUTING.en.md)
- [README.md](README.md)
- [service/.env.example](service/.env.example)
- [service/src/chatgpt/index.ts](service/src/chatgpt/index.ts)
- [src/typings/env.d.ts](src/typings/env.d.ts)
- [src/utils/request/axios.ts](src/utils/request/axios.ts)
- [vite.config.ts](vite.config.ts)

</details>



This page provides a comprehensive overview of the configuration options for both the frontend and backend components of the ChatGPT Web application. It explains the various environment variables, configuration files, and deployment settings needed to properly set up and customize the application.

For information about deployment options, see [Deployment](#6). For detailed backend service configuration, see [Backend Service](#4).

## Configuration System Overview

The ChatGPT Web application uses a configuration system based primarily on environment variables. These variables control everything from API keys and endpoints to proxy settings and security features. The application supports multiple deployment methods, each with its own way of providing these configuration values.

```mermaid
graph TD
    subgraph "Configuration Sources"
        EnvFiles[".env Files"]
        DockerConfig["Docker Environment"]
        K8sConfig["Kubernetes ConfigMaps"]
        RailwayConfig["Railway Platform Config"]
    end
    
    subgraph "Runtime Configuration"
        Backend["Backend Service"]
        Frontend["Frontend Application"]
    end
    
    EnvFiles -->|Loaded at startup| Backend
    EnvFiles -->|Built into assets| Frontend
    DockerConfig -->|Container environment| Backend
    K8sConfig -->|Mounted as environment| Backend
    RailwayConfig -->|Platform variables| Backend
    
    Backend -->|API responses| Frontend
```

Sources: [service/.env.example](), [.env](), [README.md:152-177]()

## Configuration Flow

The following diagram illustrates how configuration values flow through the application and affect its behavior:

```mermaid
flowchart TD
    subgraph "Backend Config Flow"
        EnvVars["Environment Variables"]
        APISelection["API Mode Selection"]
        ProxySetup["Proxy Configuration"]
        SecuritySetup["Security Settings"]
        
        EnvVars -->|OPENAI_API_KEY exists?| APISelection
        EnvVars -->|Proxy variables| ProxySetup
        EnvVars -->|AUTH_SECRET_KEY| SecuritySetup
        
        APISelection -->|Yes| OfficialAPI["ChatGPTAPI Mode"]
        APISelection -->|No| UnofficialAPI["ChatGPTUnofficialProxyAPI Mode"]
        
        OfficialAPI -->|Configure model, timeout| APIInstance["API Instance"]
        UnofficialAPI -->|Configure reverse proxy| APIInstance
        
        ProxySetup -->|Apply to fetch requests| APIInstance
    end
    
    subgraph "Frontend Config Flow"
        FrontendEnv["Frontend .env"]
        RuntimeConfig["Runtime Configuration"]
        UISettings["User Interface Settings"]
        
        FrontendEnv -->|VITE_GLOB_API_URL| RuntimeConfig
        FrontendEnv -->|VITE_GLOB_APP_PWA| UISettings
        FrontendEnv -->|VITE_GLOB_OPEN_LONG_REPLY| UISettings
        
        RuntimeConfig -->|Configure API client| AxiosInstance["Axios Instance"]
    end
    
    APIInstance -->|Process requests| APIEndpoints["API Endpoints"]
    AxiosInstance -->|Make requests to| APIEndpoints
```

Sources: [service/src/chatgpt/index.ts:15-102](), [src/utils/request/axios.ts]()

## Backend Configuration

The backend service uses environment variables to configure its behavior. These can be set in a `.env` file in the `service` directory or through other methods depending on the deployment option.

### API Authentication

The application supports two methods of API authentication, which determines the mode of operation:

| Authentication Method | Environment Variable | Description |
|----------------------|---------------------|-------------|
| OpenAI API Key | `OPENAI_API_KEY` | Uses the official OpenAI API with API key authentication |
| OpenAI Access Token | `OPENAI_ACCESS_TOKEN` | Uses an unofficial proxy API with web access token |

**Note**: If both are provided, `OPENAI_API_KEY` takes precedence.

Sources: [service/.env.example:1-5](), [service/src/chatgpt/index.ts:32-102]()

### API Configuration

When using the official OpenAI API, these additional settings can be configured:

| Setting | Environment Variable | Default | Description |
|---------|---------------------|---------|-------------|
| API Base URL | `OPENAI_API_BASE_URL` | `https://api.openai.com` | Base URL for OpenAI API calls |
| API Model | `OPENAI_API_MODEL` | `gpt-3.5-turbo` | Model to use for generating responses |
| Disable Debug | `OPENAI_API_DISABLE_DEBUG` | `false` | Set to `true` to disable API debug logs |
| Timeout | `TIMEOUT_MS` | `100000` | Request timeout in milliseconds |

For the unofficial proxy API method:

| Setting | Environment Variable | Default | Description |
|---------|---------------------|---------|-------------|
| Reverse Proxy | `API_REVERSE_PROXY` | `https://ai.fakeopen.com/api/conversation` | URL for the reverse proxy |

Sources: [service/.env.example:7-22](), [service/src/chatgpt/index.ts:26-31](), [service/src/chatgpt/index.ts:41-102]()

### Proxy Configuration

The application supports various proxy methods for API communication:

```mermaid
flowchart TD
    Start["setupProxy()"] --> CheckSocks{"SOCKS_PROXY_HOST\nand PORT set?"}
    
    CheckSocks -->|Yes| ConfigSocks["Configure SocksProxyAgent"]
    CheckSocks -->|No| CheckHTTPS{"HTTPS_PROXY or\nALL_PROXY set?"}
    
    ConfigSocks --> SetSocksFetch["Set fetch with\nSocks Agent"]
    CheckHTTPS -->|Yes| ConfigHTTPS["Configure HttpsProxyAgent"]
    CheckHTTPS -->|No| DefaultFetch["Use default fetch"]
    
    ConfigHTTPS --> SetHTTPSFetch["Set fetch with\nHTTPS Agent"]
    
    SetSocksFetch --> End
    SetHTTPSFetch --> End
    DefaultFetch --> End
    
    End["Return options with\nconfigured fetch"]
```

Proxy settings include:

| Setting | Environment Variable | Description |
|---------|---------------------|-------------|
| SOCKS Proxy Host | `SOCKS_PROXY_HOST` | Hostname for SOCKS proxy |
| SOCKS Proxy Port | `SOCKS_PROXY_PORT` | Port for SOCKS proxy |
| SOCKS Proxy Username | `SOCKS_PROXY_USERNAME` | Optional username for SOCKS proxy |
| SOCKS Proxy Password | `SOCKS_PROXY_PASSWORD` | Optional password for SOCKS proxy |
| HTTPS Proxy | `HTTPS_PROXY` | HTTPS proxy URL (http, https, socks5) |
| ALL Proxy | `ALL_PROXY` | Fallback proxy for all protocols |

Sources: [service/.env.example:30-44](), [service/src/chatgpt/index.ts:204-230]()

### Security Settings

| Setting | Environment Variable | Description |
|---------|---------------------|-------------|
| Auth Secret Key | `AUTH_SECRET_KEY` | Secret key for API access authentication |
| Rate Limit | `MAX_REQUEST_PER_HOUR` | Maximum requests allowed per hour |

Sources: [service/.env.example:24-28](), [README.md:168-169]()

## Frontend Configuration

The frontend is configured through environment variables in the `.env` file in the project root:

| Setting | Environment Variable | Description |
|---------|---------------------|-------------|
| API URL | `VITE_GLOB_API_URL` | Path for API requests (default: `/api`) |
| API Base URL | `VITE_APP_API_BASE_URL` | Base URL for dev server proxy (default: `http://127.0.0.1:3002/`) |
| Long Reply | `VITE_GLOB_OPEN_LONG_REPLY` | Enable support for long replies (may increase API costs) |
| PWA Support | `VITE_GLOB_APP_PWA` | Enable Progressive Web App functionality |

These values are used at build time and affect how the frontend communicates with the backend and behaves in the browser.

Sources: [.env](), [src/typings/env.d.ts](), [vite.config.ts:25-45]()

## Deployment Configurations

Different deployment methods may have different ways of providing configuration:

### Docker Deployment

When using Docker, environment variables can be provided through the Docker command line or docker-compose:

```yml
services:
  app:
    image: chenzhaoyu94/chatgpt-web
    ports:
      - 127.0.0.1:3002:3002
    environment:
      OPENAI_API_KEY: sk-xxx
      OPENAI_API_BASE_URL: https://api.openai.com
      OPENAI_API_MODEL: gpt-3.5-turbo
      AUTH_SECRET_KEY: your-secret-key
      TIMEOUT_MS: 60000
      # Other environment variables as needed
```

Sources: [README.md:206-234]()

### Kubernetes Deployment

For Kubernetes, configuration is typically provided through ConfigMaps and Secrets:

```mermaid
graph TD
    subgraph "Kubernetes Resources"
        ConfigMap["ConfigMap\n(non-sensitive settings)"]
        Secrets["Secrets\n(API keys, tokens)"]
    end
    
    subgraph "ChatGPT Web Pod"
        Container["ChatGPT Web Container"]
    end
    
    ConfigMap -->|"Mounted as env vars"| Container
    Secrets -->|"Mounted as env vars"| Container
```

Sources: [README.md:280-284]()

### Railway Deployment

Railway platform allows setting environment variables through its dashboard:

| Required Environment Variables | Description |
|-------------------------------|-------------|
| `PORT` | Set to `3002` (required) |
| `OPENAI_API_KEY` or `OPENAI_ACCESS_TOKEN` | At least one is required |

Sources: [README.md:260-276]()

## Configuration Best Practices

1. **Security**: Always set `AUTH_SECRET_KEY` when deploying to public networks
2. **API Selection**: Use `OPENAI_API_KEY` (official API) when possible for greater reliability
3. **Proxy Usage**: For users in regions with restricted access, configure appropriate proxies
4. **Rate Limiting**: Set `MAX_REQUEST_PER_HOUR` to prevent abuse in shared deployments
5. **Timeout Handling**: Adjust `TIMEOUT_MS` based on expected response times and network conditions

Sources: [README.md:58-59](), [README.md:152-177]()

## Configuration Verification

To verify the current configuration, the application provides configuration details through its API. When running, you can check the `/api/config` endpoint or view the server logs at startup to confirm that environment variables were properly loaded.

Sources: [service/src/chatgpt/index.ts:191-202]()

---


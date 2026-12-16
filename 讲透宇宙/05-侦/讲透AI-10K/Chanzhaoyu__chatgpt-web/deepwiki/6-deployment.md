<!-- source: DeepWiki mcp.deepwiki.com · repo Chanzhaoyu/chatgpt-web · page 6 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package.json](package.json)
- [service/package.json](service/package.json)
- [service/pnpm-lock.yaml](service/pnpm-lock.yaml)
- [service/src/chatgpt/index.ts](service/src/chatgpt/index.ts)

</details>



This page provides an overview of the deployment options and requirements for the ChatGPT Web application. It covers the general deployment architecture, prerequisites, configuration options, and various deployment methods to help you select the most suitable approach for your environment.

For detailed instructions on specific deployment methods, please refer to:
- [Docker Deployment](#6.1)
- [Kubernetes Deployment](#6.2)
- [Manual Deployment](#6.3)

## Deployment Architecture

The ChatGPT Web application consists of two main components that need to be deployed:

```mermaid
graph TD
    subgraph "Source Code"
        Frontend["Frontend Code"]
        Backend["Backend Code"]
    end

    subgraph "Build Process"
        FrontendBuild["Frontend Build"]
        BackendBuild["Backend Build"]
    end

    subgraph "Deployment Options"
        Docker["Docker Container"]
        Kubernetes["Kubernetes Deployment"]
        Manual["Manual Deployment"]
        Railway["Railway Platform"]
    end

    Frontend --> FrontendBuild
    Backend --> BackendBuild
    
    FrontendBuild --> Docker
    BackendBuild --> Docker
    
    Docker --> Kubernetes
    Docker --> Railway
    
    FrontendBuild --> Manual
    BackendBuild --> Manual
    
    Kubernetes -->|Ingress| ExternalAccess["External Access"]
    Railway --> ExternalAccess
    Manual -->|Web Server| ExternalAccess
    Docker -->|Port Mapping| ExternalAccess
```

Sources: [README.md:175-233](), [package.json:13-24](), [service/package.json:16-24]()

## Prerequisites

Before deploying ChatGPT Web, ensure you have the following prerequisites:

### Runtime Requirements

- **Node.js**: Version `^16 || ^18 || ^20` is required
- **PNPM**: Required for package management if using manual deployment
- **Docker**: Required for container-based deployments
- **Kubernetes**: Optional, for orchestrated deployments

### API Credentials

You must have one of the following:
- **OpenAI API Key**: For using the official API (`OPENAI_API_KEY`)
- **OpenAI Access Token**: For using the unofficial proxy API (`OPENAI_ACCESS_TOKEN`)

Sources: [README.md:90-117](), [service/src/chatgpt/index.ts:31-34]()

## Configuration Options

The ChatGPT Web application is configured using environment variables. Here's a comprehensive table of the key configuration options:

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `OPENAI_API_KEY` | API key for the official OpenAI API | - | Choose one |
| `OPENAI_ACCESS_TOKEN` | Access token for the unofficial API | - | Choose one |
| `OPENAI_API_MODEL` | The model to use with OpenAI API | `gpt-3.5-turbo` | No |
| `OPENAI_API_BASE_URL` | Base URL for the OpenAI API | `https://api.openai.com` | No |
| `API_REVERSE_PROXY` | Reverse proxy for the unofficial API | `https://ai.fakeopen.com/api/conversation` | No |
| `AUTH_SECRET_KEY` | Secret key for authentication | - | No |
| `MAX_REQUEST_PER_HOUR` | Rate limit per hour | Unlimited | No |
| `TIMEOUT_MS` | Timeout in milliseconds | `100000` | No |
| `SOCKS_PROXY_HOST` | SOCKS proxy hostname | - | No |
| `SOCKS_PROXY_PORT` | SOCKS proxy port | - | No |
| `HTTPS_PROXY` | HTTPS proxy URL | - | No |
| `ALL_PROXY` | Global proxy URL | - | No |
| `VITE_GLOB_API_URL` | Frontend API URL | - | For manual frontend deployment |

Sources: [README.md:152-174](), [service/src/chatgpt/index.ts:26-31](), [service/src/chatgpt/index.ts:40-65]()

## Deployment Process Flow

The general deployment process follows these steps, regardless of the deployment method chosen:

```mermaid
sequenceDiagram
    participant Developer
    participant BuildSystem as "Build System"
    participant Deployment as "Deployment Platform"
    participant User

    Developer->>BuildSystem: Configure environment variables
    Developer->>BuildSystem: Build frontend
    Developer->>BuildSystem: Build backend
    BuildSystem->>Deployment: Deploy application
    Deployment->>Deployment: Start services
    User->>Deployment: Access application
```

Sources: [README.md:176-196](), [README.md:286-316]()

## Deployment Options

### Docker Deployment

Docker provides an easy way to package and deploy the application as a container.

**Key Features:**
- Single container that includes both frontend and backend
- Environment variables passed at runtime
- Can be deployed on any system that supports Docker
- Available on Docker Hub as `chenzhaoyu94/chatgpt-web`

**Basic Usage:**
```bash
docker run --name chatgpt-web -d -p 3002:3002 \
  --env OPENAI_API_KEY=your_api_key \
  chenzhaoyu94/chatgpt-web
```

For detailed instructions, see [Docker Deployment](#6.1).

Sources: [README.md:178-196](), [README.md:198-235]()

### Kubernetes Deployment

Kubernetes allows for orchestrated deployment of the Docker container.

**Key Features:**
- Scalability and high availability
- Resource management
- Automated deployment and updates
- Configuration management via ConfigMaps and Secrets

For detailed instructions, see [Kubernetes Deployment](#6.2).

Sources: [README.md:279-285](), [CHANGELOG.md:61-62]()

### Railway Deployment

Railway offers a simplified deployment experience with one-click deployment.

**Key Features:**
- Direct deployment from GitHub repository
- Simple environment variable configuration
- Automatic updates and deployments

**Deployment:**
- Click the "Deploy on Railway" button in the README
- Configure the required environment variables

Sources: [README.md:254-278]()

### Manual Deployment

Manual deployment gives you complete control over the build and deployment process.

**Key Steps:**
1. Build the frontend (creates static files)
2. Build the backend service
3. Deploy the backend service on a Node.js environment
4. Deploy the frontend static files on a web server
5. Configure the frontend to connect to the backend

For detailed instructions, see [Manual Deployment](#6.3).

Sources: [README.md:286-316]()

## Environment Setup for Different Deployment Methods

```mermaid
graph TD
    subgraph "Configuration Sources"
        EnvFiles[".env Files"]
        DockerCompose["docker-compose.yml"]
        K8sConfig["kubernetes/deploy.yaml"]
        RailwayConfig["Railway Config"]
    end
    
    subgraph "Runtime Configuration"
        Backend["Backend Service"]
        Frontend["Frontend Application"]
    end
    
    EnvFiles -->|Used in| Manual["Manual Deployment"]
    DockerCompose -->|Used in| Docker["Docker Deployment"]
    K8sConfig -->|Used in| K8s["Kubernetes Deployment"]
    RailwayConfig -->|Used in| Railway["Railway Deployment"]
    
    Manual --> Backend
    Manual --> Frontend
    Docker --> Backend
    Docker --> Frontend
    K8s --> Backend
    K8s --> Frontend
    Railway --> Backend
    Railway --> Frontend
    
    Backend -->|Calls| OpenAI["OpenAI API"]
    Frontend -->|Requests| Backend
```

Sources: [README.md:152-174](), [README.md:198-235](), [README.md:254-278]()

## Security Considerations

When deploying ChatGPT Web, consider these security best practices:

1. **Authentication**: Set `AUTH_SECRET_KEY` to require password authentication to access the application
2. **API Key Security**: Ensure your OpenAI API Key or Access Token is secured and not exposed
3. **Rate Limiting**: Configure `MAX_REQUEST_PER_HOUR` to prevent abuse
4. **HTTPS**: Use HTTPS to encrypt communication between clients and your application
5. **Crawler Prevention**: Implement measures to block web crawlers:

```nginx
# Nginx example
if ($http_user_agent ~* "Spider|bot|Bot|crawler") {
  return 403;
}
```

Sources: [README.md:246-252]()

## Troubleshooting Common Deployment Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Connection to backend fails | Incorrect API URL | Verify the `VITE_GLOB_API_URL` setting |
| API key errors | Invalid API key | Check your OpenAI API key validity |
| Missing typewriter effect | Nginx buffering | Add `proxy_buffering off;` to Nginx config |
| Build errors | Dependency issues | Delete `node_modules` and reinstall dependencies |
| Docker errors | Incorrect environment variables | Verify Docker environment configuration |
| Rate limiting errors | Too many requests | Adjust `MAX_REQUEST_PER_HOUR` or check API usage |

Sources: [README.md:317-332](), [CHANGELOG.md:50-51]()

## Proxy Configuration

If you're in a region with restricted access to OpenAI services, you can configure proxies:

1. **SOCKS Proxy**: Set `SOCKS_PROXY_HOST` and `SOCKS_PROXY_PORT`
2. **HTTPS Proxy**: Set `HTTPS_PROXY` or `ALL_PROXY`

The application will automatically use the configured proxy to connect to OpenAI services.

Sources: [service/src/chatgpt/index.ts:204-230](), [README.md:170-174]()

## Version Considerations

The deployment process may vary slightly between different versions of ChatGPT Web. Always refer to the latest documentation for your specific version.

For upgrading an existing deployment, check the [CHANGELOG.md]() file to understand what has changed between versions and what adjustments might be necessary.

Sources: [CHANGELOG.md]()

By following this deployment guide, you should be able to get ChatGPT Web up and running using your preferred deployment method. For more detailed instructions on specific deployment approaches, refer to the dedicated sub-pages.

---


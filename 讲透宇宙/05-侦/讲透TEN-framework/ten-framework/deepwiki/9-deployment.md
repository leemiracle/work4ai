<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-framework · page 9 Deployment · fetched 2026-11-25 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README-CN.md](docs/README-CN.md)
- [docs/README-ES.md](docs/README-ES.md)
- [docs/README-FR.md](docs/README-FR.md)
- [docs/README-IT.md](docs/README-IT.md)
- [docs/README-JP.md](docs/README-JP.md)
- [docs/README-KR.md](docs/README-KR.md)

</details>



This document describes how to deploy TEN Framework applications to production environments. It covers Docker-based deployment, cloud-native split deployments separating frontend and backend, and configuration management for production use.

For information about local development workflows using Docker Compose, see [Development Container Setup](#10.1). For configuring agents and their extensions, see [Agent Configuration](#4.3) and [Configuration System](#3.5).

---

## Overview

TEN Framework applications can be deployed using several strategies depending on infrastructure requirements:

| Deployment Strategy | Use Case | Components |
|-------------------|----------|------------|
| **Single Docker Container** | Simple self-hosted deployments | Full stack in one container on port 3000 |
| **Cloud Split Deployment** | Scalable cloud hosting | Frontend on Vercel/Netlify, backend on container platforms |
| **Local Development** | Development and testing | Docker Compose with all services |

The framework's deployment architecture separates the TEN runtime backend (handling agent processing) from the Next.js frontend (serving the user interface), allowing flexible hosting strategies.

Sources: [README.md:313-360]()

---

## Deployment Architecture

The following diagram shows how TEN applications are structured for deployment:

```mermaid
graph TB
    subgraph "Frontend Layer"
        NEXTJS["Next.js Application<br/>Port 3000<br/>ai_agents/agents/examples/*/frontend"]
        STATIC["Static Assets<br/>.next/static"]
        API_ROUTES["API Routes<br/>pages/api"]
    end
    
    subgraph "Backend Layer"
        AGENT_SERVER["TEN Agent Server<br/>Port 8080<br/>Python server.py"]
        TEN_RUNTIME["TEN Runtime<br/>Extension Graph"]
        TMAN_DESIGNER["TMAN Designer<br/>Port 49483<br/>Graph configuration"]
    end
    
    subgraph "Configuration"
        ENV_FILE[".env File<br/>API keys & secrets"]
        PROPERTY_JSON["property.json<br/>Graph definitions"]
    end
    
    subgraph "External Services"
        AGORA["Agora RTC<br/>AGORA_APP_ID"]
        LLM_API["LLM APIs<br/>OPENAI_API_KEY"]
        STT_API["STT APIs<br/>DEEPGRAM_API_KEY"]
        TTS_API["TTS APIs<br/>ELEVENLABS_TTS_KEY"]
    end
    
    NEXTJS --> API_ROUTES
    API_ROUTES --> AGENT_SERVER
    AGENT_SERVER --> TEN_RUNTIME
    TEN_RUNTIME --> TMAN_DESIGNER
    
    ENV_FILE --> NEXTJS
    ENV_FILE --> AGENT_SERVER
    PROPERTY_JSON --> TEN_RUNTIME
    
    TEN_RUNTIME --> AGORA
    TEN_RUNTIME --> LLM_API
    TEN_RUNTIME --> STT_API
    TEN_RUNTIME --> TTS_API
```

**Architecture Overview**

The deployment consists of:
- **Frontend**: Next.js application serving the UI, typically on port 3000
- **Backend**: Python-based TEN agent server on port 8080, orchestrating the runtime
- **TMAN Designer**: Optional graph configuration UI on port 49483
- **Configuration**: Environment variables and graph definitions
- **External Services**: Third-party APIs for RTC, LLM, STT, TTS

Sources: [README.md:44-45](), [README.md:258-263](), [README.md:342-353]()

---

## Docker-Based Deployment

### Building Production Images

Each example agent includes a Dockerfile for building production-ready images:

```mermaid
graph LR
    subgraph "Build Process"
        DOCKERFILE["Dockerfile<br/>agents/examples/{example}/Dockerfile"]
        BUILD["docker build<br/>-f {Dockerfile} -t {tag}"]
        IMAGE["Docker Image<br/>example-app:latest"]
    end
    
    subgraph "Runtime"
        CONTAINER["Running Container<br/>docker run --env-file .env"]
        PORT_3000["Exposed Port 3000<br/>Frontend access"]
        PORT_8080["Internal Port 8080<br/>Backend service"]
    end
    
    DOCKERFILE --> BUILD
    BUILD --> IMAGE
    IMAGE --> CONTAINER
    CONTAINER --> PORT_3000
    CONTAINER --> PORT_8080
```

**Building a Production Image**

To build a Docker image for deployment, execute the following commands outside any Docker container:

```bash
cd ai_agents
docker build -f agents/examples/<example-name>/Dockerfile -t example-app .
```

Where `<example-name>` is one of:
- `voice-assistant`
- `voice-assistant-realtime`
- `transcription`
- `doodler`
- `speaker-diarization`
- Other examples in [ai_agents/agents/examples/]()

The Dockerfile typically performs multi-stage builds to minimize image size and includes:
1. Installing system dependencies
2. Installing Python/Node.js dependencies
3. Building frontend assets
4. Configuring the TEN runtime
5. Setting up entry points

Sources: [README.md:317-329](), [README.md:323-328]()

### Running Production Containers

Once built, run the container with environment configuration:

```bash
docker run --rm -it --env-file .env -p 3000:3000 example-app
```

| Flag | Purpose |
|------|---------|
| `--rm` | Remove container after exit |
| `-it` | Interactive terminal |
| `--env-file .env` | Load environment variables from [ai_agents/.env]() |
| `-p 3000:3000` | Map container port 3000 to host port 3000 |

The container runs both the Next.js frontend and TEN backend services, with the frontend accessible at `http://localhost:3000`.

Sources: [README.md:330-334]()

### Container Architecture

```mermaid
graph TB
    subgraph "Docker Container"
        ENTRYPOINT["Container Entrypoint<br/>Start script"]
        BACKEND_PROC["Backend Process<br/>Python server on :8080"]
        FRONTEND_PROC["Frontend Process<br/>Next.js server on :3000"]
        DESIGNER_PROC["Designer Process<br/>Optional :49483"]
        
        ENTRYPOINT --> BACKEND_PROC
        ENTRYPOINT --> FRONTEND_PROC
        ENTRYPOINT --> DESIGNER_PROC
    end
    
    subgraph "Mounted Volumes"
        ENV_VARS[".env Variables<br/>Runtime configuration"]
        LOGS["Log Output<br/>stdout/stderr"]
    end
    
    subgraph "Network"
        PORT_MAP["Port Mapping<br/>Host:Container"]
        EXTERNAL_NET["External Network<br/>API calls"]
    end
    
    ENV_VARS --> ENTRYPOINT
    BACKEND_PROC --> LOGS
    FRONTEND_PROC --> LOGS
    
    FRONTEND_PROC --> PORT_MAP
    BACKEND_PROC --> EXTERNAL_NET
```

Sources: [README.md:319-334]()

---

## Cloud Split Deployment

For production deployments on cloud platforms, TEN supports separating the frontend and backend:

```mermaid
graph TB
    subgraph "Frontend Hosting - Vercel/Netlify"
        FE_BUILD["Build Process<br/>pnpm build / bun run build"]
        FE_DEPLOY["Deployed Frontend<br/>Static + SSR"]
        FE_ENV["Environment Variables<br/>AGENT_SERVER_URL<br/>NEXT_PUBLIC_*"]
    end
    
    subgraph "Backend Hosting - Container Platform"
        BE_DOCKER["Docker Container<br/>TEN Agent Server"]
        BE_PORT["Exposed Port :8080"]
        BE_ENV["Environment Variables<br/>API Keys & Secrets"]
    end
    
    subgraph "User Traffic"
        BROWSER["Browser Client"]
        API_REQ["API Requests"]
    end
    
    FE_BUILD --> FE_DEPLOY
    FE_ENV --> FE_DEPLOY
    
    BROWSER --> FE_DEPLOY
    FE_DEPLOY --> API_REQ
    API_REQ --> BE_PORT
    BE_PORT --> BE_DOCKER
    BE_ENV --> BE_DOCKER
```

**Deployment Strategy**

1. **Backend Deployment**: Run the TEN backend on any container-friendly platform
   - Docker-enabled VMs
   - Fly.io
   - Render
   - AWS ECS
   - Google Cloud Run
   - Azure Container Instances

2. **Frontend Deployment**: Deploy only the frontend to edge platforms
   - Vercel
   - Netlify
   - Cloudflare Pages

Sources: [README.md:341-353]()

### Backend Deployment Steps

**Platform Selection**

Choose a container platform and deploy the Docker image:

```bash
# Build the image
docker build -f agents/examples/voice-assistant/Dockerfile -t ten-backend .

# Tag for your registry
docker tag ten-backend registry.example.com/ten-backend:latest

# Push to container registry
docker push registry.example.com/ten-backend:latest
```

**Port Configuration**

The backend must expose port `8080` for the TEN agent server:

```bash
docker run -p 8080:8080 --env-file .env ten-backend
```

| Port | Service | Exposure |
|------|---------|----------|
| 8080 | TEN Agent Server | Must be publicly accessible |
| 49483 | TMAN Designer | Optional, for configuration UI |

Sources: [README.md:345-346]()

### Frontend Deployment Steps

**Project Configuration**

Configure the frontend for deployment to Vercel or Netlify:

| Setting | Value |
|---------|-------|
| **Project Root** | `ai_agents/agents/examples/<example>/frontend` |
| **Build Command** | `pnpm install && pnpm build` or `bun install && bun run build` |
| **Output Directory** | `.next` (default) |
| **Node Version** | 18 LTS |

**Environment Variables**

Set these environment variables in the hosting platform's dashboard:

```bash
# Required: Backend connection
AGENT_SERVER_URL=https://your-backend.example.com

# Required: Public Agora credentials (browser-accessible)
NEXT_PUBLIC_AGORA_APP_ID=your_app_id

# Optional: Additional public configuration
NEXT_PUBLIC_FEATURE_FLAGS=...
```

The `NEXT_PUBLIC_*` prefix makes variables accessible in browser code, while `AGENT_SERVER_URL` is server-side only.

Sources: [README.md:347-349]()

### CORS Configuration

Ensure the backend accepts requests from the frontend origin:

```mermaid
graph LR
    FRONTEND["Frontend Origin<br/>https://app.example.com"]
    BACKEND["Backend Server<br/>https://api.example.com:8080"]
    CORS_CHECK["CORS Validation<br/>Access-Control-Allow-Origin"]
    PROXY["Proxy Middleware<br/>Alternative to CORS"]
    
    FRONTEND -->|"Preflight OPTIONS"| CORS_CHECK
    CORS_CHECK -->|"Allowed"| BACKEND
    FRONTEND -.->|"Alternative"| PROXY
    PROXY --> BACKEND
```

**Option 1: Open CORS**

Configure the backend to allow frontend origins. This is typically done in the Python server configuration or through environment variables.

**Option 2: Proxy Middleware**

Use the built-in proxy middleware to route requests without CORS issues. The frontend forwards API requests through its own server-side API routes.

Sources: [README.md:351-353]()

---

## Environment Configuration Management

### Configuration Files

TEN applications use environment files for configuration:

```mermaid
graph TB
    subgraph "Configuration Sources"
        ENV_EXAMPLE[".env.example<br/>Template with defaults"]
        ENV_LOCAL[".env<br/>Local development"]
        ENV_PROD["Platform Secrets<br/>Production values"]
    end
    
    subgraph "Application Components"
        NEXTJS_APP["Next.js App<br/>process.env.*"]
        PYTHON_SERVER["Python Server<br/>os.environ"]
        TEN_EXTENSIONS["TEN Extensions<br/>property.json substitution"]
    end
    
    subgraph "External APIs"
        AGORA_SVC["Agora RTC"]
        LLM_SVC["LLM Services"]
        STT_SVC["STT Services"]
        TTS_SVC["TTS Services"]
    end
    
    ENV_EXAMPLE --> ENV_LOCAL
    ENV_LOCAL --> NEXTJS_APP
    ENV_LOCAL --> PYTHON_SERVER
    ENV_PROD --> NEXTJS_APP
    ENV_PROD --> PYTHON_SERVER
    
    PYTHON_SERVER --> TEN_EXTENSIONS
    
    TEN_EXTENSIONS --> AGORA_SVC
    TEN_EXTENSIONS --> LLM_SVC
    TEN_EXTENSIONS --> STT_SVC
    TEN_EXTENSIONS --> TTS_SVC
```

**Environment File Structure**

The [ai_agents/.env.example]() file provides a template:

```bash
# Agora Configuration
AGORA_APP_ID=
AGORA_APP_CERTIFICATE=

# Speech-to-Text
DEEPGRAM_API_KEY=

# Language Model
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o

# Text-to-Speech
ELEVENLABS_TTS_KEY=
```

Sources: [README.md:197-218](), [README.md:206-218]()

### Required Environment Variables

| Variable | Purpose | Example | Required For |
|----------|---------|---------|-------------|
| `AGORA_APP_ID` | Agora project identifier | `abc123...` | RTC communication |
| `AGORA_APP_CERTIFICATE` | Agora security certificate | `xyz789...` | Token generation |
| `DEEPGRAM_API_KEY` | Speech-to-text API key | `...` | ASR extensions |
| `OPENAI_API_KEY` | Language model API key | `sk-...` | LLM extensions |
| `ELEVENLABS_TTS_KEY` | Text-to-speech API key | `...` | TTS extensions |
| `AGENT_SERVER_URL` | Backend URL (frontend only) | `https://api.example.com` | Split deployment |
| `NEXT_PUBLIC_AGORA_APP_ID` | Public Agora ID | `abc123...` | Frontend RTC |

Sources: [README.md:206-218]()

### Environment Variable Flow

```mermaid
graph TB
    subgraph "Development"
        DEV_ENV["Local .env File"]
        DC["docker-compose.yml<br/>env_file: .env"]
        DEV_CONTAINER["Development Container<br/>Inherits variables"]
    end
    
    subgraph "Production - Docker"
        PROD_ENV["Production .env"]
        DOCKER_RUN["docker run --env-file<br/>Loads at runtime"]
        PROD_CONTAINER["Production Container<br/>Receives variables"]
    end
    
    subgraph "Production - Cloud"
        PLATFORM_SECRETS["Platform Secrets<br/>Vercel/Netlify/etc"]
        BUILD_TIME["Build Time<br/>NEXT_PUBLIC_* baked in"]
        RUNTIME["Runtime<br/>Server-side only"]
    end
    
    DEV_ENV --> DC
    DC --> DEV_CONTAINER
    
    PROD_ENV --> DOCKER_RUN
    DOCKER_RUN --> PROD_CONTAINER
    
    PLATFORM_SECRETS --> BUILD_TIME
    PLATFORM_SECRETS --> RUNTIME
```

**Configuration Substitution**

TEN extensions can reference environment variables in [property.json]() using the syntax:

```json
{
  "api_key": "${OPENAI_API_KEY}",
  "model": "${OPENAI_MODEL}"
}
```

The TEN runtime substitutes these placeholders at initialization time using values from the environment.

Sources: [README.md:223-224](), [README.md:330-334]()

---

## Platform-Specific Deployment Guides

### Vercel Frontend + Container Backend

```mermaid
graph LR
    subgraph "Vercel Frontend"
        VERCEL_BUILD["Vercel Build<br/>pnpm build"]
        VERCEL_DEPLOY["Edge Network<br/>Global CDN"]
    end
    
    subgraph "Backend Options"
        FLYIO["Fly.io<br/>fly deploy"]
        RENDER["Render<br/>Docker service"]
        ECS["AWS ECS<br/>Fargate task"]
        CLOUDRUN["Cloud Run<br/>Serverless container"]
    end
    
    VERCEL_DEPLOY -->|"AGENT_SERVER_URL"| FLYIO
    VERCEL_DEPLOY -->|"AGENT_SERVER_URL"| RENDER
    VERCEL_DEPLOY -->|"AGENT_SERVER_URL"| ECS
    VERCEL_DEPLOY -->|"AGENT_SERVER_URL"| CLOUDRUN
```

**Vercel Configuration**

1. Import the repository to Vercel
2. Set **Root Directory** to `ai_agents/agents/examples/voice-assistant/frontend`
3. Set **Build Command** to `pnpm install && pnpm build`
4. Configure environment variables:
   - `AGENT_SERVER_URL`: Backend URL
   - `NEXT_PUBLIC_AGORA_APP_ID`: Agora credentials

**Backend Platform Configuration**

| Platform | Configuration |
|----------|--------------|
| **Fly.io** | `fly.toml` with port 8080, `fly deploy` |
| **Render** | Dockerfile service, expose port 8080 |
| **AWS ECS** | Task definition with container port 8080 |
| **Cloud Run** | Deploy container, allow ingress on 8080 |

Sources: [README.md:341-353]()

### Netlify Frontend + Container Backend

Similar to Vercel, Netlify supports the same split deployment pattern:

1. Link repository to Netlify
2. Set **Base Directory** to `ai_agents/agents/examples/voice-assistant/frontend`
3. Set **Build Command** to `bun install && bun run build`
4. Set **Publish Directory** to `.next`
5. Configure environment variables identically to Vercel

Sources: [README.md:343-353]()

### Self-Hosted Full Stack

For self-hosted deployments on a single server:

```bash
# Build the image
cd ai_agents
docker build -f agents/examples/voice-assistant/Dockerfile -t voice-assistant .

# Run with SSL termination via reverse proxy
docker run -d \
  --name ten-agent \
  --restart unless-stopped \
  --env-file .env \
  -p 127.0.0.1:3000:3000 \
  voice-assistant

# Configure nginx/caddy to proxy https -> localhost:3000
```

Use a reverse proxy (nginx, Caddy, Traefik) to handle:
- SSL/TLS termination
- Domain routing
- Load balancing (if running multiple instances)

Sources: [README.md:319-334]()

---

## Production Considerations

### Security Best Practices

```mermaid
graph TB
    subgraph "Security Layers"
        SECRETS["Secret Management<br/>Never commit .env"]
        TLS["TLS/SSL Termination<br/>HTTPS only"]
        CORS_POLICY["CORS Policy<br/>Restrict origins"]
        API_KEYS["API Key Rotation<br/>Regular updates"]
    end
    
    subgraph "Application"
        ENV_VAR["Environment Variables<br/>Runtime injection"]
        VALIDATION["Input Validation<br/>Extension layer"]
        AUDIT["Audit Logging<br/>Security events"]
    end
    
    SECRETS --> ENV_VAR
    TLS --> ENV_VAR
    CORS_POLICY --> VALIDATION
    API_KEYS --> VALIDATION
    VALIDATION --> AUDIT
```

**Key Security Measures**

1. **Never commit secrets**: Use `.env` files locally, platform secrets in production
2. **Use HTTPS**: Always deploy with TLS/SSL termination
3. **Restrict CORS**: Limit allowed origins to known frontend domains
4. **Rotate API keys**: Regularly update third-party service credentials
5. **Monitor access**: Log API usage and failed authentication attempts

Sources: [README.md:206-218]()

### Monitoring and Logging

Production deployments should include:

| Monitoring Type | Implementation |
|----------------|----------------|
| **Application Logs** | stdout/stderr captured by container platform |
| **API Metrics** | Track LLM/STT/TTS API usage and latency |
| **Error Tracking** | Integrate error reporting (Sentry, etc.) |
| **Performance** | Monitor CPU/memory usage of containers |
| **Cost** | Track API costs for external services |

The TEN runtime outputs structured logs that can be aggregated by platform logging systems.

### Scaling Considerations

```mermaid
graph LR
    subgraph "Horizontal Scaling"
        LB["Load Balancer<br/>Distribute traffic"]
        INST1["TEN Instance 1<br/>Stateless"]
        INST2["TEN Instance 2<br/>Stateless"]
        INST3["TEN Instance 3<br/>Stateless"]
    end
    
    subgraph "State Management"
        SHARED_STORAGE["Shared Storage<br/>Session data"]
        REDIS["Redis Cache<br/>Optional"]
    end
    
    LB --> INST1
    LB --> INST2
    LB --> INST3
    
    INST1 --> SHARED_STORAGE
    INST2 --> SHARED_STORAGE
    INST3 --> SHARED_STORAGE
    
    INST1 -.-> REDIS
    INST2 -.-> REDIS
    INST3 -.-> REDIS
```

**Scaling Strategy**

TEN agent servers are designed to be stateless, enabling horizontal scaling:
- Deploy multiple container instances behind a load balancer
- Use sticky sessions if maintaining conversation state
- Consider shared storage for session persistence
- Scale based on concurrent connection count

The RTC layer (Agora) handles its own scaling independently.

---

## Deployment Checklist

Before deploying to production, verify:

- [ ] All environment variables configured correctly
- [ ] API keys valid and with sufficient quota
- [ ] CORS policy configured (if split deployment)
- [ ] HTTPS/TLS enabled
- [ ] Backend port 8080 accessible to frontend
- [ ] Frontend environment variables use `NEXT_PUBLIC_*` prefix for browser access
- [ ] Docker image built with production optimizations
- [ ] Logging configured for troubleshooting
- [ ] Monitoring set up for API usage
- [ ] Backup plan for configuration files

Sources: [README.md:313-360]()

---


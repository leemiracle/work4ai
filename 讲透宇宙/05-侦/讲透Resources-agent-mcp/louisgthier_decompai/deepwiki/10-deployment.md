<!-- source: DeepWiki mcp.deepwiki.com · repo louisgthier/decompai · page 10 Deployment · fetched 2026-11-16 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [compose.yaml](compose.yaml)

</details>



## Purpose and Scope

This page provides a comprehensive guide to deploying DecompAI in various environments. It covers the deployment architecture, container orchestration, volume management, and production considerations. 

For detailed information about specific deployment sub-topics, see:
- Docker Compose configuration details: [10.1](#10.1)
- Building container images from source: [10.2](#10.2)
- Publishing images to registries: [10.3](#10.3)
- Environment variable configuration: [10.4](#10.4)

For initial setup and configuration, see [2](#2).

---

## Deployment Architecture

DecompAI uses a multi-container architecture with Docker-in-Docker execution. The deployment consists of:

1. **App Container** (`decompai`) - Runs the Gradio web interface, LangGraph agent, and orchestration logic
2. **Runner Containers** (ephemeral) - Spawned dynamically by the app container to execute binary analysis tools in isolation

The app container requires access to the host Docker daemon via `/var/run/docker.sock` to spawn runner containers on-demand.

```mermaid
graph TB
    subgraph "Host Machine"
        DockerDaemon["Docker Daemon<br/>/var/run/docker.sock"]
        HostFS["Host Filesystem"]
    end
    
    subgraph "Docker Compose Stack"
        AppContainer["app service<br/>container: decompai<br/>image: louisgauthier/decompai:1.0.0"]
        RunnerBuild["runner service<br/>(build-only, no runtime)"]
    end
    
    subgraph "Ephemeral Containers"
        Runner1["Runner Container 1<br/>kalilinux/kali-rolling<br/>+ Ghidra + radare2"]
        Runner2["Runner Container 2"]
        RunnerN["Runner Container N"]
    end
    
    subgraph "Mounted Volumes"
        Binaries["/app/binaries"]
        SourceCode["/app/source_code"]
        Sessions["ANALYSIS_SESSIONS_ROOT<br/>/tmp/decompai_analysis_sessions"]
    end
    
    DockerDaemon -->|"manages"| AppContainer
    DockerDaemon -->|"spawns on-demand"| Runner1
    DockerDaemon -->|"spawns on-demand"| Runner2
    DockerDaemon -->|"spawns on-demand"| RunnerN
    
    AppContainer -->|"socket mount"| DockerDaemon
    AppContainer -->|"creates runner containers"| Runner1
    
    HostFS -->|"bind mount"| Binaries
    HostFS -->|"bind mount"| SourceCode
    HostFS -->|"bind mount"| Sessions
    
    AppContainer -->|"reads"| Binaries
    AppContainer -->|"reads"| SourceCode
    AppContainer -->|"reads/writes"| Sessions
    
    Runner1 -->|"mounts workspace"| Sessions
    Runner2 -->|"mounts workspace"| Sessions
    RunnerN -->|"mounts workspace"| Sessions
```

**Deployment Architecture Diagram** - Shows the relationship between host, app container, and ephemeral runner containers

**Sources:** [compose.yaml:1-30](), [README.md:60-71]()

---

## Deployment Options

DecompAI supports multiple deployment modes depending on your development or production needs.

### Docker Compose (Recommended)

The standard deployment method uses Docker Compose to orchestrate the app container:

```bash
DECOMPAI_HOST_ROOT=$PWD docker compose up -d
```

This command:
- Builds or pulls the `decompai` app image
- Ensures the `decompai-runner` image is available (builds if needed)
- Mounts necessary volumes for binaries, sessions, and Docker socket
- Exposes port 7860 for the Gradio web interface
- Sets the container to restart automatically (`restart: unless-stopped`)

On Windows PowerShell:
```powershell
DECOMPAI_HOST_ROOT=$(Get-Location) docker compose up -d
```

**Sources:** [README.md:60-67](), [compose.yaml:1-23]()

### Local Python Execution

For development or when Docker is unavailable on the host:

```bash
pip install -r requirements.txt
python run.py
```

In this mode:
- The Python application runs directly on the host
- Runner containers are still spawned via Docker for tool execution
- The app uses `docker run` commands to create isolated execution environments
- Override the runner image with: `export DECOMPAI_RUNNER_IMAGE=<custom-image>`

This hybrid approach allows rapid development iteration while maintaining execution isolation.

**Sources:** [README.md:69-71]()

### Gradio CLI with Hot Reload

For active UI development:

```bash
gradio run.py
```

This provides automatic reloading when source files change, useful for iterating on the Gradio interface.

**Sources:** [README.md:113-117]()

---

## Container Services

The Docker Compose stack defines two services in [compose.yaml:1-30]():

### app Service

| Property | Value | Purpose |
|----------|-------|---------|
| **Image** | `${DECOMPAI_APP_IMAGE:-louisgauthier/decompai:1.0.0}` | App container with Python, LangGraph, Gradio |
| **Container Name** | `decompai` | Fixed name for easy reference |
| **Platform** | `linux/amd64` | Target architecture |
| **Ports** | `7860:7860` | Gradio web interface |
| **Restart Policy** | `unless-stopped` | Automatic restart on failure |

**Key Environment Variables:**

- `DECOMPAI_RUNNER_IMAGE` - Specifies which runner image to spawn (default: `louisgauthier/decompai-runner:1.0.0`)
- `DECOMPAI_RUNNER_BUILD` - Controls automatic runner image building (`auto`, `true`, `false`)
- `DECOMPAI_HOST_ROOT` - Host path for resolving volume mounts
- `ANALYSIS_SESSIONS_ROOT` - Path for session storage (default: `/tmp/decompai_analysis_sessions`)

**Sources:** [compose.yaml:2-23]()

### runner Service

This service exists solely for building the runner image during `docker compose up`:

```yaml
runner:
  build:
    context: .
    dockerfile: Dockerfile.runner
  platform: linux/amd64
  image: ${DECOMPAI_RUNNER_IMAGE:-louisgauthier/decompai-runner:1.0.0}
```

The runner service **does not run as a persistent container**. Instead, the app service spawns ephemeral runner containers when tools need execution. This service definition ensures the runner image is built/pulled during stack initialization.

**Sources:** [compose.yaml:24-30]()

---

## Volume Mounts and Persistence

DecompAI uses several volume mounts to share data between host, app container, and runner containers:

```mermaid
graph LR
    subgraph "Host Filesystem"
        HostBinaries["./binaries"]
        HostSourceCode["./source_code"]
        HostSessions["ANALYSIS_SESSIONS_ROOT<br/>(e.g., /tmp/decompai_analysis_sessions)"]
        HostDockerSock["/var/run/docker.sock"]
    end
    
    subgraph "App Container (decompai)"
        AppBinaries["/app/binaries"]
        AppSourceCode["/app/source_code"]
        AppSessions["ANALYSIS_SESSIONS_ROOT"]
        AppDockerSock["/var/run/docker.sock"]
    end
    
    subgraph "Runner Containers (ephemeral)"
        RunnerWorkspace["Mounted session workspace<br/>/workspace"]
    end
    
    HostBinaries -->|"bind mount"| AppBinaries
    HostSourceCode -->|"bind mount"| AppSourceCode
    HostSessions -->|"bind mount"| AppSessions
    HostDockerSock -->|"socket mount"| AppDockerSock
    
    AppSessions -->|"subset mount"| RunnerWorkspace
```

**Volume Mount Architecture** - Data flow from host through app container to runners

### Volume Mount Details

| Mount | Purpose | Mode | Persistence |
|-------|---------|------|-------------|
| `./binaries:/app/binaries` | Sample binaries for testing | Read-only | Host persisted |
| `./source_code:/app/source_code` | Source code artifacts | Read-write | Host persisted |
| `ANALYSIS_SESSIONS_ROOT` | Session workspaces (SHA-256 keyed) | Read-write | Host persisted until reboot |
| `/var/run/docker.sock` | Docker daemon socket | Read-write | Runtime only |

**Important:** Sessions stored in `/tmp` are ephemeral and cleared on system reboot. For production deployments, override `ANALYSIS_SESSIONS_ROOT` to a persistent directory.

**Sources:** [compose.yaml:16-20](), [README.md:157-163]()

### Session Workspace Mounting

When the app spawns a runner container, it mounts the specific session's workspace directory:

```
Host: /tmp/decompai_analysis_sessions/<SHA256>/agent_workspace/
  ↓
Runner: /workspace/
```

This allows tools running in the runner (Ghidra, radare2, custom scripts) to access and modify session files while maintaining isolation between different analysis sessions.

**Sources:** Based on the Docker-in-Docker pattern described in architectural diagrams

---

## Network Configuration

### Port Exposure

The app container exposes port `7860` for the Gradio web interface:

```yaml
ports:
  - "7860:7860"
```

After deployment, access the interface at:
```
http://localhost:7860
```

Or from remote hosts (if firewall permits):
```
http://<host-ip>:7860
```

**Sources:** [compose.yaml:21-22](), [README.md:120-124]()

### Container Networking

Runner containers spawned by the app use Docker's default bridge network. They communicate with the host filesystem via mounted volumes rather than network calls.

The app container does not need network connectivity to runner containers - all communication happens through:
1. **Command execution** - The app sends commands via `docker exec`
2. **Filesystem** - Shared workspace volumes for input/output

---

## Image Management

DecompAI uses two container images with versioned releases.

### Prebuilt Images

Official images are published to Docker Hub for each release:

| Image | Tag | Purpose |
|-------|-----|---------|
| `louisgauthier/decompai` | `1.0.0` | App container (Python, LangGraph, Gradio) |
| `louisgauthier/decompai-runner` | `1.0.0` | Runner container (Kali, Ghidra, radare2) |

Pull the latest versions:
```bash
docker compose pull
```

**Sources:** [README.md:76-78](), [compose.yaml:9,29]()

### Image Version Alignment

Always use matching versions of app and runner images. The app image expects specific tools and directory structures in the runner image. Version mismatches may cause tool execution failures.

Set both images explicitly:
```bash
export DECOMPAI_APP_IMAGE=louisgauthier/decompai:1.0.0
export DECOMPAI_RUNNER_IMAGE=louisgauthier/decompai-runner:1.0.0
docker compose up -d
```

### Local Image Building

Override the default images to use locally built versions:

```bash
# Build custom runner
docker buildx build --platform linux/amd64 \
  -f Dockerfile.runner -t decompai-runner:dev .

# Use custom runner
export DECOMPAI_RUNNER_IMAGE=decompai-runner:dev
docker compose up -d
```

The `DECOMPAI_RUNNER_BUILD` environment variable controls automatic building:
- `auto` (default) - Build if image doesn't exist
- `true` - Always rebuild before tool execution
- `false` - Never build, fail if image missing

**Sources:** [README.md:81-89](), [compose.yaml:13]()

---

## Runtime Container Lifecycle

The following diagram shows how the app container spawns and manages runner containers during operation:

```mermaid
sequenceDiagram
    participant User
    participant Gradio as "Gradio Interface"
    participant Agent as "LangGraph Agent"
    participant Docker as "Docker Daemon"
    participant Runner as "Runner Container"
    
    User->>Gradio: "Upload binary"
    Gradio->>Agent: "Initialize session"
    Agent->>Docker: "Check runner image exists"
    
    alt Image Missing
        Docker->>Docker: "Build from Dockerfile.runner"
    end
    
    User->>Gradio: "User query (needs tool)"
    Gradio->>Agent: "Process request"
    Agent->>Docker: "docker run decompai-runner"
    Docker->>Runner: "Spawn container"
    Docker-->>Agent: "Container ID"
    
    Agent->>Runner: "Mount workspace"
    Agent->>Runner: "docker exec <command>"
    Runner->>Runner: "Execute tool (objdump, r2, ghidra)"
    Runner-->>Agent: "Command output"
    
    Agent->>Docker: "docker rm <container-id>"
    Docker->>Runner: "Destroy container"
    
    Agent-->>Gradio: "Tool results"
    Gradio-->>User: "Display response"
```

**Runtime Container Lifecycle** - How runner containers are created and destroyed during operation

Runner containers are:
- **Ephemeral** - Created for each tool execution, destroyed after completion
- **Stateless** - No persistent state between invocations (state persists via mounted workspace)
- **Isolated** - Each container provides a clean execution environment

Exception: The `SandboxedShellTool` maintains long-lived runner containers for stateful shell sessions (see [5.2](#5.2)).

**Sources:** Based on Docker-in-Docker pattern, [README.md:78-80]()

---

## Production Considerations

### Security Implications

DecompAI's Docker-in-Docker architecture has security considerations:

1. **Docker Socket Access** - The app container has full access to the Docker daemon
   - Can spawn any container on the host
   - Has root-equivalent permissions
   - **Mitigation:** Run DecompAI on dedicated hosts, use Docker socket proxies, or restrict with AppArmor/SELinux

2. **Privileged Runner Containers** - Some tools require `--privileged` flag
   - Disables container isolation features
   - Required for low-level binary analysis tools
   - **Mitigation:** Audit all tools installed in `Dockerfile.runner` before deployment

3. **Binary Upload** - Users can upload arbitrary binaries
   - Binaries are analyzed but not executed directly (unless explicitly requested via agent)
   - Tools like Ghidra and radare2 parse binary formats (potential parser vulnerabilities)
   - **Mitigation:** Network isolation, regular tool updates

**Sources:** [README.md:100-101]()

### Resource Requirements

Minimum recommended resources:

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| **CPU** | 2 cores | 4+ cores |
| **Memory** | 4 GB | 8+ GB |
| **Disk** | 10 GB | 20+ GB (for sessions) |
| **Docker Version** | 20.10+ | Latest stable |

Runner containers with Ghidra can consume significant memory during analysis of large binaries.

### Session Storage Management

Sessions in `/tmp` are ephemeral. For production:

```bash
# Create persistent session directory
mkdir -p /var/lib/decompai/sessions

# Set in environment
export ANALYSIS_SESSIONS_ROOT=/var/lib/decompai/sessions

# Deploy
docker compose up -d
```

Implement periodic cleanup:
```bash
# Delete sessions older than 30 days
find /var/lib/decompai/sessions -type d -mtime +30 -exec rm -rf {} +
```

**Sources:** [README.md:157-163](), [compose.yaml:15,19]()

### Monitoring and Logging

Monitor the app container:
```bash
# View logs
docker compose logs -f app

# Check resource usage
docker stats decompai
```

Track runner container creation:
```bash
# Watch for ephemeral containers
watch 'docker ps -a | grep kali'
```

The app logs tool execution, LLM requests, and errors. Configure external log aggregation for production deployments.

### Environment Variable Security

API keys and secrets are passed via environment variables. In production:

1. Use Docker secrets or external secret managers:
   ```yaml
   environment:
     - OPENAI_API_KEY_FILE=/run/secrets/openai_key
   secrets:
     - openai_key
   ```

2. Restrict `.env` file permissions:
   ```bash
   chmod 600 .env
   ```

3. Do not commit `.env` to version control (already in `.gitignore`)

**Sources:** [compose.yaml:3-4](), [README.md:49-58]()

### Scaling Considerations

Current architecture limitations:
- **Single-instance** - State is stored in-memory via LangGraph's `MemorySaver`
- **No load balancing** - One Gradio instance per deployment
- **Session isolation** - Each user gets isolated session workspaces

For multi-user production deployments, consider:
- Implementing persistent checkpointing (database-backed)
- Running multiple instances with shared session storage
- Adding authentication/authorization layer

---

## Deployment Verification

After deployment, verify the system is operational:

### 1. Check Container Status
```bash
docker compose ps
```

Expected output:
```
NAME       IMAGE                              STATUS
decompai   louisgauthier/decompai:1.0.0      Up X minutes
```

### 2. Test Web Interface
```bash
curl http://localhost:7860
```

Should return HTML content of the Gradio interface.

### 3. Check Runner Image
```bash
docker images | grep decompai-runner
```

Should show:
```
louisgauthier/decompai-runner   1.0.0   <image-id>   <size>
```

### 4. Verify Docker Socket Access
```bash
docker exec decompai docker ps
```

Should list running containers (proving the app can access Docker daemon).

### 5. Upload Test Binary
Navigate to `http://localhost:7860` and upload a sample binary from `./binaries/`. The agent should initialize a session and perform automatic disassembly.

**Sources:** [README.md:105-125]()

---

## Troubleshooting Deployment Issues

Common deployment problems and solutions:

| Issue | Cause | Solution |
|-------|-------|----------|
| Port 7860 already in use | Another service using port | Change port: `"7861:7860"` in compose.yaml |
| Docker socket permission denied | App can't access `/var/run/docker.sock` | Add user to `docker` group or run with `sudo` |
| Runner image build fails | Missing dependencies or network issues | Check [11.1](#11.1) for Docker troubleshooting |
| `DECOMPAI_HOST_ROOT` not set | Required for volume mounting | Set before `docker compose up` |
| Session data lost on restart | Using `/tmp` on host | Override `ANALYSIS_SESSIONS_ROOT` to persistent directory |

For comprehensive troubleshooting, see [11](#11).

**Sources:** [README.md:60-101]()

---


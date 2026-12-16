<!-- source: DeepWiki mcp.deepwiki.com · repo dzhng/deep-research · page 6 Deployment Options · fetched 2026-11-13 -->

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)

</details>



This document covers the various deployment methods available for the Deep Research system, including containerized deployment with Docker, service orchestration with Docker Compose, and cloud deployment considerations. 

For system configuration and environment variables, see [System Configuration](#5). For development environment setup and local execution, see [Development and Build System](#8).

## Containerized Deployment

The Deep Research system provides Docker-based containerization for consistent deployment across environments. The containerization strategy uses a multi-layered approach with Node.js Alpine as the base image.

### Docker Container Configuration

The primary containerization is defined through a lightweight Alpine-based Docker image:

| Configuration | Value | Location |
|---------------|-------|----------|
| Base Image | `node:18-alpine` | [Dockerfile:1]() |
| Working Directory | `/app` | [Dockerfile:3]() |
| Install Command | `npm install` | [Dockerfile:9]() |
| Execution Command | `npm run docker` | [Dockerfile:11]() |

The container build process follows this sequence:

```mermaid
flowchart TD
    BaseImage[node:18-alpine] --> SetWorkdir["/app"]
    SetWorkdir --> CopyFiles["Copy project files"]
    CopyFiles --> CopyPackage["Copy package.json"]
    CopyPackage --> CopyEnv["Copy .env.local"]
    CopyEnv --> NpmInstall["npm install"]
    NpmInstall --> SetCmd["CMD npm run docker"]
    
    CopyFiles --> ProjectFiles["All source files"]
    CopyPackage --> Dependencies["Node.js dependencies"]
    CopyEnv --> Environment["Environment variables"]
```
**Docker Build Process Flow**

The environment configuration is embedded directly into the container through the `.env.local` file copy operation at [Dockerfile:7]().

**Sources:** [Dockerfile:1-11]()

### Service Orchestration with Docker Compose

Docker Compose provides service orchestration for the Deep Research container with development-friendly configurations:

```mermaid
graph TB
    subgraph "Docker Compose Service"
        Service[deep-research]
        Container["Container: deep-research"]
        Build["Build Context: ."]
        EnvFile[".env.local"]
        VolumeMount["./:/app/"]
        Interactive["tty: true, stdin_open: true"]
    end
    
    subgraph "Host System"
        ProjectDir["Project Directory"]
        EnvLocal[".env.local file"]
    end
    
    Service --> Container
    Service --> Build
    Service --> EnvFile
    Service --> VolumeMount
    Service --> Interactive
    
    Build --> ProjectDir
    EnvFile --> EnvLocal
    VolumeMount --> ProjectDir
```
**Docker Compose Architecture**

The compose configuration enables:

- **Live Development:** Volume mounting at [docker-compose.yml:8]() allows real-time code changes
- **Environment Isolation:** Dedicated environment file loading at [docker-compose.yml:6]()
- **Interactive Mode:** TTY and STDIN configuration at [docker-compose.yml:9-10]() for CLI interaction

| Feature | Configuration | Purpose |
|---------|---------------|---------|
| Container Name | `deep-research` | Service identification |
| Build Context | `.` (current directory) | Source code inclusion |
| Volume Mount | `./:/app/` | Live code synchronization |
| Environment File | `.env.local` | Configuration injection |
| Interactive Mode | `tty: true, stdin_open: true` | CLI compatibility |

**Sources:** [docker-compose.yml:1-11]()

## Deployment Execution Modes

The system supports multiple deployment execution patterns based on the target environment:

```mermaid
flowchart LR
    subgraph "Local Development"
        DevCLI["npm start"] --> RunTS["src/run.ts"]
        DevAPI["npm run api"] --> ApiTS["src/api.ts"]
    end
    
    subgraph "Container Deployment"
        DockerRun["npm run docker"] --> ContainerCLI["Containerized CLI"]
        DockerCompose["docker-compose up"] --> OrchestrationService["Service Orchestration"]
    end
    
    subgraph "Cloud Deployment"
        VercelDeploy["Vercel Platform"] --> ServerlessAPI["Serverless Functions"]
        CustomCloud["Custom Cloud"] --> APIEndpoints["HTTP API Endpoints"]
    end
    
    ContainerCLI --> RunTS
    OrchestrationService --> RunTS
    ServerlessAPI --> ApiTS
    APIEndpoints --> ApiTS
```
**Deployment Execution Architecture**

### Container-Specific Execution

When deployed in containers, the system uses the `docker` npm script which provides containerized execution context. The container environment handles:

- Environment variable injection from `.env.local`
- Isolated filesystem access within `/app`
- Network configuration for external service access
- Interactive terminal support for CLI operations

### Development vs Production Deployment

| Aspect | Development | Container Production |
|--------|-------------|---------------------|
| File Access | Direct filesystem | Volume-mounted |
| Environment | `.env.local` direct | Container-injected |
| Networking | Host network | Container network |
| Interactivity | Full TTY | Controlled TTY |
| Persistence | Local files | Volume persistence |

**Sources:** [Dockerfile:11](), [docker-compose.yml:9-10]()

## Multi-Environment Deployment Strategy

The Deep Research system's deployment architecture supports flexible environment targeting:

```mermaid
graph TB
    subgraph "Deployment Targets"
        Development["Development Environment"]
        Staging["Staging Environment"]  
        Production["Production Environment"]
    end
    
    subgraph "Container Strategy"
        BaseContainer["node:18-alpine base"]
        AppLayer["Application layer"]
        EnvLayer["Environment layer"]
        ConfigLayer["Configuration layer"]
    end
    
    subgraph "Environment Sources"
        LocalEnv[".env.local"]
        ContainerEnv["Container variables"]
        CloudEnv["Cloud platform config"]
    end
    
    Development --> BaseContainer
    Staging --> BaseContainer
    Production --> BaseContainer
    
    BaseContainer --> AppLayer
    AppLayer --> EnvLayer
    EnvLayer --> ConfigLayer
    
    LocalEnv --> Development
    ContainerEnv --> Staging
    CloudEnv --> Production
```
**Multi-Environment Deployment Architecture**

The containerization approach provides environment-agnostic deployment through:

- **Base Image Consistency:** `node:18-alpine` ensures uniform runtime across environments
- **Configuration Flexibility:** Environment-specific variable injection
- **Volume Strategy:** Development volume mounts vs production file copying
- **Network Adaptation:** Container networking for service isolation

**Sources:** [Dockerfile:1](), [docker-compose.yml:5-6]()

---


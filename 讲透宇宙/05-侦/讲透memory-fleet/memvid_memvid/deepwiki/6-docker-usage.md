<!-- source: DeepWiki mcp.deepwiki.com · repo memvid/memvid · page 6 Docker Usage · fetched 2026-11-19 -->

# Docker Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [docker/README.md](docker/README.md)
- [docker/cli/.dockerignore](docker/cli/.dockerignore)
- [docker/cli/Dockerfile](docker/cli/Dockerfile)
- [docker/cli/README.md](docker/cli/README.md)
- [docker/cli/TESTING.md](docker/cli/TESTING.md)
- [docker/core/Dockerfile.test](docker/core/Dockerfile.test)
- [docker/core/README.md](docker/core/README.md)
- [docker/core/docker-compose.yml](docker/core/docker-compose.yml)

</details>



This document provides a comprehensive guide to using Memvid through Docker containers. It covers basic usage patterns, core concepts, and the overall Docker ecosystem for Memvid. Docker provides a portable, containerized way to run the Memvid CLI without installing Node.js or managing platform-specific dependencies.

For detailed information about specific Docker topics, see:
- Using the Docker CLI image with practical examples → [Using the Docker CLI Image](#6.1)
- Technical details of the image architecture → [Docker Image Architecture](#6.2)
- Building and testing Docker images locally → [Building and Testing Docker Images](#6.3)

For general CLI command reference, see [Command Line Interface](#4.1). For installation methods beyond Docker, see [Installation](#2.1).

---

## Available Docker Images

Memvid provides a single Docker image for the CLI tool:

| Image | Registry | Purpose | Base OS | Multi-Arch |
|-------|----------|---------|---------|------------|
| `memvid/cli` | Docker Hub | Command-line interface for all Memvid operations | Ubuntu 24.04 | amd64, arm64 |

The image includes the complete `memvid-cli` npm package, Node.js 24 runtime, and all required system dependencies.

**Sources:** [docker/README.md:1-62](), [docker/cli/Dockerfile:1-34]()

---

## Why Use Docker

Docker containerization provides several advantages for Memvid usage:

1. **No Local Installation**: Run Memvid without installing Node.js, npm, or managing package versions
2. **Consistent Environment**: Guaranteed to work identically across Linux, macOS, and Windows
3. **Isolated Execution**: Memvid runs in its own container, isolated from host system
4. **Version Pinning**: Use specific Memvid versions by specifying image tags
5. **Multi-Architecture**: Single image works on both x86_64 and ARM64 (Apple Silicon, Raspberry Pi)
6. **Integration Ready**: Easy to integrate into Docker Compose stacks and CI/CD pipelines

**Sources:** [docker/README.md:46-54]()

---

## Core Docker Concepts for Memvid

### Volume Mounting

Memvid stores data in `.mv2` files that must persist beyond container lifetime. The Docker image uses `/data` as its working directory [docker/cli/Dockerfile:29]().

```bash
# Mount current directory to /data inside container
docker run --rm -v $(pwd):/data memvid/cli create my-memory.mv2
```

This allows:
- `.mv2` files created inside the container to persist on the host
- Host files to be accessible to the container for ingestion
- Memory files to be reused across multiple container invocations

### Environment Variables

API keys and configuration are passed via environment variables:

```bash
# Pass API keys to container
docker run --rm \
  -v $(pwd):/data \
  -e MEMVID_API_KEY="mv2_..." \
  -e OPENAI_API_KEY="sk-..." \
  memvid/cli ask my-memory.mv2 "question"
```

Common environment variables:
- `MEMVID_API_KEY`: For cloud features and managed services
- `OPENAI_API_KEY`: For OpenAI-based question answering
- `ANTHROPIC_API_KEY`: For Claude-based question answering

### Non-Root User Execution

The container runs as user `memvid` (non-root) for security [docker/cli/Dockerfile:25-26](). Ensure mounted directories have appropriate permissions:

```bash
# Ensure host directory is readable/writable
chmod 755 $(pwd)
```

**Sources:** [docker/cli/Dockerfile:24-33](), [docker/cli/README.md:49-56](), [docker/README.md:52-54]()

---

## Docker Runtime Architecture

The following diagram shows how the Docker container interacts with the host system during execution:

**Diagram: Docker Container Runtime Environment**

```mermaid
graph TB
    subgraph Host["Host System"]
        HostDir["./data directory<br/>Contains .mv2 files"]
        EnvFile[".env file<br/>MEMVID_API_KEY<br/>OPENAI_API_KEY"]
        HostDocs["./documents/*.pdf<br/>Input files"]
    end
    
    subgraph Container["memvid/cli container"]
        Entrypoint["ENTRYPOINT: memvid<br/>[docker/cli/Dockerfile:32]"]
        WorkDir["WORKDIR: /data<br/>[docker/cli/Dockerfile:29]"]
        User["USER: memvid (non-root)<br/>[docker/cli/Dockerfile:26]"]
        CliCmd["memvid CLI commands:<br/>create, put, find, ask, stats"]
        
        Entrypoint --> CliCmd
        WorkDir -.working directory.-> CliCmd
        User -.runs as.-> CliCmd
    end
    
    subgraph Mounts["Volume Mounts"]
        VolumeMount["-v $(pwd):/data"]
        VolumeMount --> HostDir
        VolumeMount --> WorkDir
    end
    
    subgraph EnvVars["Environment Variables"]
        EnvPass["-e MEMVID_API_KEY<br/>-e OPENAI_API_KEY"]
        EnvPass -.reads from.-> EnvFile
        EnvPass --> CliCmd
    end
    
    HostDir --> VolumeMount
    HostDocs -.accessible via.-> WorkDir
    
    CliCmd --> MV2["my-memory.mv2<br/>Created/accessed in /data"]
    MV2 -.persists to.-> HostDir
```

**Sources:** [docker/cli/Dockerfile:24-33](), [docker/cli/README.md:30-46]()

---

## Usage Patterns

Memvid's Docker image supports three primary usage patterns: direct invocation, shell aliases, and Docker Compose integration.

### Direct Invocation

Explicit `docker run` commands for each operation:

```bash
# Create memory
docker run --rm -v $(pwd):/data memvid/cli create my-memory.mv2

# Add document
docker run --rm -v $(pwd):/data memvid/cli put my-memory.mv2 --input doc.pdf

# Search
docker run --rm -v $(pwd):/data memvid/cli find my-memory.mv2 --query "search term"

# Stats
docker run --rm -v $(pwd):/data memvid/cli stats my-memory.mv2
```

Best for: One-off commands, CI/CD pipelines, scripts

### Shell Alias (Recommended for Interactive Use)

Create a shell alias to simplify repeated usage [docker/cli/README.md:58-72]():

```bash
# Add to ~/.bashrc or ~/.zshrc
alias memvid='docker run --rm -v $(pwd):/data -e MEMVID_API_KEY -e OPENAI_API_KEY memvid/cli'
```

Then use like a native command:

```bash
memvid create my-memory.mv2
memvid put my-memory.mv2 --input docs/
memvid find my-memory.mv2 --query "hello"
memvid ask my-memory.mv2 "What is this about?" -m openai
```

The `-e` flags pass through environment variables from the host shell.

### Docker Compose Integration

For service-based deployments [docker/cli/README.md:74-88]():

```yaml
# docker-compose.yml
version: '3.8'
services:
  memvid:
    image: memvid/cli:latest
    volumes:
      - ./data:/data
    environment:
      - MEMVID_API_KEY=${MEMVID_API_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    entrypoint: ["memvid"]
    command: ["stats", "my-memory.mv2"]
```

Run with: `docker-compose up`

Best for: Scheduled operations, service integration, multi-container applications

**Sources:** [docker/cli/README.md:22-88](), [docker/README.md:11-25]()

---

## Command Flow Diagram

The following diagram illustrates how different Docker usage patterns translate to actual CLI command execution:

**Diagram: Docker Usage Patterns to CLI Command Flow**

```mermaid
graph LR
    subgraph Patterns["Usage Patterns"]
        Direct["Direct Invocation:<br/>docker run --rm -v $(pwd):/data<br/>memvid/cli create my.mv2"]
        Alias["Shell Alias:<br/>alias memvid='docker run...'<br/>memvid create my.mv2"]
        Compose["Docker Compose:<br/>services.memvid.command:<br/>['create', 'my.mv2']"]
    end
    
    subgraph Runtime["Container Runtime"]
        DockerEngine["Docker Engine"]
        ImagePull["Image: memvid/cli:latest<br/>Registry: Docker Hub"]
    end
    
    subgraph Execution["Inside Container"]
        Entrypoint["ENTRYPOINT: memvid<br/>[docker/cli/Dockerfile:32]"]
        NodeRuntime["Node.js 24 Runtime<br/>[docker/cli/Dockerfile:16]"]
        CliPackage["memvid-cli@latest<br/>[docker/cli/Dockerfile:21]"]
        
        Entrypoint --> NodeRuntime
        NodeRuntime --> CliPackage
    end
    
    subgraph Commands["CLI Commands"]
        Create["memvid create"]
        Put["memvid put"]
        Find["memvid find"]
        Ask["memvid ask"]
        Stats["memvid stats"]
    end
    
    Direct --> DockerEngine
    Alias --> DockerEngine
    Compose --> DockerEngine
    
    DockerEngine --> ImagePull
    ImagePull --> Entrypoint
    
    CliPackage --> Create
    CliPackage --> Put
    CliPackage --> Find
    CliPackage --> Ask
    CliPackage --> Stats
    
    Create -.writes.-> MV2File[".mv2 file in /data"]
    Put -.writes.-> MV2File
    Find -.reads.-> MV2File
    Ask -.reads.-> MV2File
    Stats -.reads.-> MV2File
```

**Sources:** [docker/cli/Dockerfile:20-33](), [docker/cli/README.md:22-88]()

---

## Image Architecture Overview

The `memvid/cli` Docker image has a layered architecture optimized for size and security:

| Layer | Component | Purpose | Reference |
|-------|-----------|---------|-----------|
| Base OS | Ubuntu 24.04 | Minimal Linux environment | [docker/cli/Dockerfile:2]() |
| System Deps | ca-certificates, curl, libssl3 | TLS support, network utilities | [docker/cli/Dockerfile:12-15]() |
| Runtime | Node.js 24 | JavaScript runtime for CLI | [docker/cli/Dockerfile:16]() |
| Application | memvid-cli@latest | Memvid CLI npm package | [docker/cli/Dockerfile:21]() |
| Security | memvid user (non-root) | Restricted permissions | [docker/cli/Dockerfile:25-26]() |
| Configuration | WORKDIR /data, ENTRYPOINT memvid | Operational defaults | [docker/cli/Dockerfile:29-32]() |

For detailed technical information about the image build process and architecture, see [Docker Image Architecture](#6.2).

**Sources:** [docker/cli/Dockerfile:1-34]()

---

## Multi-Architecture Support

The Docker image supports multiple CPU architectures [docker/README.md:46-50]():

| Architecture | Platform | Use Cases |
|--------------|----------|-----------|
| linux/amd64 | x86_64 | Most cloud servers, Intel/AMD desktops |
| linux/arm64 | ARM64 | Apple Silicon Macs, AWS Graviton, Raspberry Pi |

Docker automatically pulls the correct architecture variant for your platform. Multi-arch builds are performed via GitHub Actions using Docker Buildx [.github/workflows/docker-release.yml]().

**Sources:** [docker/README.md:46-50]()

---

## Quick Reference

### Basic Commands

```bash
# Help
docker run --rm memvid/cli

# Version
docker run --rm memvid/cli --version

# Create memory
docker run --rm -v $(pwd):/data memvid/cli create memory.mv2

# Add content
docker run --rm -v $(pwd):/data memvid/cli put memory.mv2 --input file.pdf

# Search
docker run --rm -v $(pwd):/data memvid/cli find memory.mv2 --query "text"

# Ask with LLM
docker run --rm -v $(pwd):/data -e OPENAI_API_KEY memvid/cli ask memory.mv2 "question" -m openai

# View statistics
docker run --rm -v $(pwd):/data memvid/cli stats memory.mv2
```

### Image Tags

| Tag | Description | Stability |
|-----|-------------|-----------|
| `latest` | Most recent release | Production |
| `2.0.131` | Specific version (from [docker/cli/Dockerfile:9]()) | Production |
| `2.0.x` | Version-specific tags | Production |

Pull specific versions: `docker pull memvid/cli:2.0.131`

**Sources:** [docker/cli/README.md:22-46](), [docker/cli/Dockerfile:9]()

---

## Building and Testing

For developers who need to build the Docker image locally or run tests, see [Building and Testing Docker Images](#6.3). The standard workflow is:

```bash
# Build locally
cd docker/cli
docker build -t memvid/cli:test .

# Run tests
./test.sh
```

Automated builds and releases are handled by GitHub Actions. See [Docker Release Pipeline](#8.2) for details on the CI/CD pipeline.

**Sources:** [docker/cli/TESTING.md:1-109](), [docker/README.md:29-40]()

---

## Common Configuration Scenarios

### With Environment Files

Use `.env` files for sensitive configuration:

```bash
# .env file
MEMVID_API_KEY=mv2_abc123
OPENAI_API_KEY=sk-xyz789

# Pass entire env file
docker run --rm -v $(pwd):/data --env-file .env memvid/cli ask memory.mv2 "question"
```

### Multiple Volume Mounts

Mount separate directories for input and output:

```bash
docker run --rm \
  -v $(pwd)/data:/data \
  -v $(pwd)/documents:/docs:ro \
  memvid/cli put /data/memory.mv2 --input /docs/file.pdf
```

### Custom Working Directory

Override default `/data` working directory:

```bash
docker run --rm -v $(pwd):/workspace -w /workspace memvid/cli create memory.mv2
```

**Sources:** [docker/cli/README.md:49-56]()

---

## Next Steps

- **Practical Usage**: See [Using the Docker CLI Image](#6.1) for detailed examples and usage patterns
- **Technical Details**: See [Docker Image Architecture](#6.2) for image architecture and build process
- **Development**: See [Building and Testing Docker Images](#6.3) for building and testing locally
- **CLI Reference**: See [Command Line Interface](#4.1) for complete command documentation
- **Installation Alternatives**: See [Installation](#2.1) for non-Docker installation methods

**Sources:** All referenced files in this document

---


<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Mini-Agent · page 8 Deployment · fetched 2026-12-14 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DEVELOPMENT_GUIDE.md](docs/DEVELOPMENT_GUIDE.md)
- [docs/DEVELOPMENT_GUIDE_CN.md](docs/DEVELOPMENT_GUIDE_CN.md)
- [docs/PRODUCTION_GUIDE.md](docs/PRODUCTION_GUIDE.md)
- [docs/PRODUCTION_GUIDE_CN.md](docs/PRODUCTION_GUIDE_CN.md)

</details>



This page provides an overview of deploying Mini Agent in different environments. It covers installation methods, deployment modes, and configuration management strategies.

For detailed production deployment practices including containerization and security, see [Production Deployment](#8.1). For setting up a development environment, see [Development Setup](#8.2). For Docker and Kubernetes configurations, see [Docker and Kubernetes](#8.3).

## Installation Methods

Mini Agent supports two primary installation approaches, each suited to different use cases.

### Quick Start Installation

The quick start method uses `uv tool` to install Mini Agent as a system-wide command-line tool. This is the recommended approach for end users who want to use the agent without modifying the codebase.

```bash
# Install Mini Agent globally
uv tool install mini-agent

# Run setup to configure API keys and download configuration files
setup-config

# Start the agent
mini-agent
```

The `setup-config` script (available as `scripts/setup-config.sh` or `scripts/setup-config.ps1`) automatically handles configuration templates and environment setup.

**Configuration Location**: `~/.mini-agent/config/`

Sources: [docs/PRODUCTION_GUIDE.md:121-123](), [docs/DEVELOPMENT_GUIDE.md:42-44]()

### Development Installation

The development method clones the repository and installs dependencies using `uv sync`. This approach is required for contributing to the codebase or developing custom tools.

```bash
# Clone the repository
git clone https://github.com/MiniMax-AI/mini-agent.git
cd mini-agent

# Initialize Claude Skills submodule (Crucial for full functionality)
git submodule update --init --recursive

# Install dependencies in editable mode
uv sync

# Run the agent via uv
uv run mini-agent
```

**Configuration Location**: `./mini_agent/config/` (development directory takes priority)

Sources: [docs/DEVELOPMENT_GUIDE.md:38-50](), [docs/DEVELOPMENT_GUIDE.md:19-20](), [docs/DEVELOPMENT_GUIDE_CN.md:271-276]()

## Configuration File Hierarchy

### Configuration Loading Flow

The diagram below illustrates how the system resolves configuration across different environments.

```mermaid
graph TD
    subgraph "Configuration Priority"
        Dev["./mini_agent/config/<br/>(Development Directory)"]
        User["~/.mini-agent/config/<br/>(User Home Directory)"]
        Pkg["site-packages/mini_agent/config/<br/>(Package Installation)"]
    end

    subgraph "Core Logic"
        ConfigLoader["Config Loader<br/>config.py"]
    end

    subgraph "Configuration Entities"
        ConfigYAML["config.yaml<br/>(LLM & Agent Settings)"]
        McpJSON["mcp.json<br/>(MCP Server Definitions)"]
        SysPrompt["system_prompt.md<br/>(Agent Behavior)"]
    end

    Dev -->|"1st Priority"| ConfigLoader
    User -->|"2nd Priority"| ConfigLoader
    Pkg -->|"3rd Priority"| ConfigLoader

    ConfigLoader --> ConfigYAML
    ConfigLoader --> McpJSON
    ConfigLoader --> SysPrompt
```

Sources: [docs/DEVELOPMENT_GUIDE.md:43-44](), [docs/PRODUCTION_GUIDE.md:158-161]()

## Deployment Modes

Mini Agent can run in three distinct modes, each serving different use cases.

### Interactive CLI Mode
Launched by running `mini-agent` without arguments. It uses `prompt_toolkit` to provide a REPL-style interface.
*   **Entry Point**: `mini_agent/cli.py`
*   **Features**: Supports commands like `/stats`, `/history`, and `/clear`.

Sources: [docs/DEVELOPMENT_GUIDE.md:54-65](), [mini_agent/cli.py:1-10]()

### Single-shot CLI Mode
Executes a single task provided as a command-line argument and exits.
*   **Command**: `mini-agent "Create a hello world python script"`
*   **Use Case**: Automation and CI/CD pipelines.

### ACP Server Mode
Runs a server implementing the Agent Communication Protocol (ACP), allowing the agent to be controlled by external editors like Zed or VS Code.
*   **Entry Point**: `mini_agent/acp_server.py`
*   **Command**: `mini-agent-acp`

Sources: [docs/DEVELOPMENT_GUIDE.md:42-43]()

## Deployment Architecture Overview

This diagram bridges the high-level deployment concepts to the specific code entities involved in the agent's operation.

```mermaid
graph TB
    subgraph "Deployment Environment"
        EnvVars["Environment Variables<br/>(MINIMAX_API_KEY)"]
        FileSystem["File System<br/>(workspace/ directory)"]
    end

    subgraph "Process Space"
        CLI["CLI Entrypoint<br/>cli.py"]
        ACPServer["ACP Server<br/>acp_server.py"]
        AgentLoop["Agent Loop<br/>agent.py:Agent"]
    end

    subgraph "External Integrations"
        LLM["LLM Provider<br/>llm.py:LLMClient"]
        MCP["MCP Servers<br/>mcp.json"]
        Skills["Claude Skills<br/>skills/ submodule"]
    end

    CLI --> AgentLoop
    ACPServer --> AgentLoop
    EnvVars -.-> AgentLoop
    AgentLoop <--> FileSystem
    
    AgentLoop --> LLM
    AgentLoop --> MCP
    AgentLoop --> Skills
```

Sources: [docs/DEVELOPMENT_GUIDE.md:38-50](), [docs/PRODUCTION_GUIDE.md:105-109]()

## Environment Requirements

### System Dependencies
| Dependency | Version | Purpose |
| :--- | :--- | :--- |
| Python | 3.11+ | Core runtime [docs/PRODUCTION_GUIDE.md:113]() |
| uv | Latest | Dependency management [docs/PRODUCTION_GUIDE.md:121-122]() |
| Git | Latest | Submodule management for Skills [docs/PRODUCTION_GUIDE.md:117]() |

### Production Resource Recommendations
For production stability, specific resource limits should be enforced to prevent the Agent from affecting the host system.

| Resource | Limit (Recommended) | Purpose |
| :--- | :--- | :--- |
| CPU | 2.0 Cores | Tool execution and processing [docs/PRODUCTION_GUIDE.md:75]() |
| Memory | 2 GB | Context and runtime overhead [docs/PRODUCTION_GUIDE.md:76]() |
| Disk (tmpfs) | 1 GB | Temporary file isolation [docs/PRODUCTION_GUIDE.md:95]() |
| Disk (Volume) | 5 GB | Persistent data and logs [docs/PRODUCTION_GUIDE.md:101]() |

Sources: [docs/PRODUCTION_GUIDE.md:62-103]()

## Security and Permissions

### Principle of Least Privilege
**Never run the Agent as the root user.** In production, the agent should run under a dedicated `agent` user with restricted access.

```dockerfile
# Create non-privileged user
RUN groupadd -r agent && useradd -r -g agent agent
USER agent
```

### Filesystem Isolation
The Agent's access should be strictly limited to its `workspace/` directory and specific configuration paths.
*   **Workspace**: `chmod 750 /app/workspace` [docs/PRODUCTION_GUIDE.md:156]()
*   **Config**: `chmod 600 /etc/agent/*.yaml` [docs/PRODUCTION_GUIDE.md:160]()

Sources: [docs/PRODUCTION_GUIDE.md:107-111](), [docs/PRODUCTION_GUIDE.md:148-161]()

## Next Steps

*   **Production Deployment**: For detailed K8s and Docker configurations, see [Production Deployment](#8.1).
*   **Development**: To extend the agent or add tools, see [Development Setup](#8.2).
*   **Containerization**: For pre-built Dockerfile strategies, see [Docker and Kubernetes](#8.3).

---


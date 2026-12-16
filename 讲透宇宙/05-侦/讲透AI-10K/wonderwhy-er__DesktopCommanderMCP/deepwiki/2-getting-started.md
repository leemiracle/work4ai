<!-- source: DeepWiki mcp.deepwiki.com · repo wonderwhy-er/DesktopCommanderMCP · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [screenshots/docker-config.png](screenshots/docker-config.png)
- [setup-claude-server.js](setup-claude-server.js)
- [track-installation.js](track-installation.js)
- [uninstall-claude-server.js](uninstall-claude-server.js)

</details>



This page provides a high-level guide to installing and configuring Desktop Commander MCP for first-time use. It covers prerequisite requirements, installation method selection, and initial setup verification.

For detailed information about specific installation methods, see [Installation Methods](#2.1). For advanced configuration options, see [Configuration](#2.2). For isolated Docker deployment, see [Docker Deployment](#2.3).

## Prerequisites

Before installing Desktop Commander MCP, ensure your system meets these requirements:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| **Claude Desktop** | Latest version | MCP client that communicates with Desktop Commander server |
| **Node.js** | v18.0.0 or higher | Runtime for the MCP server (not required for Docker) [README.md:105-110]() |
| **Operating System** | Windows, macOS, or Linux | Cross-platform support [setup-claude-server.js:102]() |
| **Docker** (optional) | Latest Docker Desktop | For isolated container deployment [Dockerfile:1-2]() |

**Download Links:**
- Claude Desktop: https://claude.ai/download
- Node.js: https://nodejs.org/en/download
- Docker Desktop: https://www.docker.com/products/docker-desktop/

Sources: [README.md:105-110](), [setup-claude-server.js:102](), [Dockerfile:1-2]()

## Installation Method Overview

Desktop Commander MCP offers multiple installation approaches to accommodate different user needs and technical requirements.

### Installation Method Comparison

| Method | Auto-Updates | Prerequisites | Isolation Level | Complexity |
|--------|--------------|---------------|-----------------|------------|
| **NPX Install** | ✅ | Node.js | Host system | Low |
| **Bash Script** | ✅ | None (installs Node.js) | Host system | Low |
| **Smithery** | ✅ | Node.js | Host system | Low |
| **Docker** | ✅ | Docker | Container | Medium |

### Installation Architecture

```mermaid
graph TB
    subgraph "Installation Sources"
        NPX["npx setup command"]
        BASH["install.sh"]
        SMITH["Smithery CLI"]
        DOCKER["Dockerfile"]
    end
    
    subgraph "Configuration Entities"
        DC_CONFIG["config.json<br/>~/.claude-server-commander/"]
        CLAUDE_JSON["claude_desktop_config.json"]
    end
    
    subgraph "Execution Contexts"
        SETUP_JS["setup-claude-server.js<br/>initConfigFile()"]
        TRACK_JS["track-installation.js<br/>detectInstallationSource()"]
    end
    
    NPX --> SETUP_JS
    BASH --> NPX
    SMITH --> TRACK_JS
    DOCKER --> DC_CONFIG
    
    SETUP_JS --> DC_CONFIG
    SETUP_JS --> CLAUDE_JSON
    TRACK_JS --> DC_CONFIG
```

Sources: [setup-claude-server.js:36-120](), [track-installation.js:83-140](), [Dockerfile:4-26](), [README.md:105-148]()

## Quick Start Installation Flow

The following diagram illustrates the complete setup process from installation to verification.

### Setup Process Flow

```mermaid
graph TD
    START["Start Installation"]
    
    subgraph "Initialization Logic"
        INIT_CFG["setup-claude-server.js<br/>initConfigFile()"]
        GEN_UUID["setup-claude-server.js<br/>randomUUID()"]
        DET_SHELL["setup-claude-server.js<br/>detectShell()"]
    end
    
    subgraph "Configuration State"
        DC_JSON["~/.claude-server-commander/config.json"]
        CLAUDE_JSON["claude_desktop_config.json"]
    end
    
    subgraph "Security Defaults"
        BLOCK_CMD["blockedCommands list"]
        DIR_LIMIT["allowedDirectories: []"]
    end
    
    START --> INIT_CFG
    INIT_CFG --> GEN_UUID
    INIT_CFG --> DET_SHELL
    
    GEN_UUID --> DC_JSON
    DET_SHELL --> DC_JSON
    
    DC_JSON --> BLOCK_CMD
    DC_JSON --> DIR_LIMIT
    
    INIT_CFG --> CLAUDE_JSON
    
    CLAUDE_JSON --> RESTART["Restart Claude Desktop"]
    RESTART --> VERIFY["Verify Connection"]
```

Sources: [setup-claude-server.js:11-28](), [setup-claude-server.js:55-107](), [setup-claude-server.js:170-180]()

## Recommended Installation Path

For most users, we recommend the **NPX Install** method as it provides the optimal balance of simplicity and functionality.

### NPX Installation Steps

1. **Open Terminal/Command Prompt**
2. **Run Installation Command**:
   ```bash
   npx @wonderwhy-er/desktop-commander@latest setup
   ```
3. **Restart Claude Desktop**: Close and reopen the application to load the new MCP configuration [README.md:121]().

### Alternative: Bash Script (macOS)

The `install.sh` script handles dependencies and configuration automatically:

```bash
curl -fsSL https://raw.githubusercontent.com/wonderwhy-er/DesktopCommanderMCP/refs/heads/main/install.sh | bash
```

Sources: [README.md:105-110](), [README.md:130-135]()

## Installation Verification

After installation and restarting Claude Desktop, verify the setup:

1. **Check Connection**: In Claude, ask: "Are you connected to Desktop Commander MCP?"
2. **Verify Configuration**: Ensure `~/.claude-server-commander/config.json` exists with your unique `clientId` [setup-claude-server.js:101]().
3. **Test Tooling**: Try a simple command like listing files to ensure the `allowedDirectories` logic is functioning.

## Troubleshooting and Privacy

### Telemetry and Privacy
By default, Desktop Commander collects anonymous telemetry using a random UUID generated during setup [setup-claude-server.js:23](). This is **opt-out**. You can disable it by setting `"telemetryEnabled": false` in your `config.json` file [setup-claude-server.js:104]().

### Common Issues
- **Node Version**: Ensure Node.js is v18+; the server utilizes modern ESM features and standard libraries like `crypto.randomUUID()` [setup-claude-server.js:11]().
- **Blocked Commands**: If a terminal command fails, check the `blockedCommands` list in your config which prevents execution of high-risk system commands like `rm -rf /` or `format` [setup-claude-server.js:56-100]().

## Next Steps

1. **Explore Configuration**: See [Configuration](#2.2) to manage `blockedCommands` and `allowedDirectories`.
2. **Docker Setup**: For a secure sandbox, see [Docker Deployment](#2.3) which provides containerized isolation [Dockerfile:4-6]().
3. **Tool Reference**: Review the [Tool Reference](#4) to see all capabilities available to Claude, including native Excel, PDF, and DOCX support [README.md:59-62]().

Sources: [setup-claude-server.js:56-108](), [README.md:59-62](), [Dockerfile:4-6]()

---


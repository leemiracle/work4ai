<!-- source: DeepWiki mcp.deepwiki.com · repo slopus/happy · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/metrics-graphana/SKILL.md](.agents/skills/metrics-graphana/SKILL.md)
- [.github/logotype-light.png](.github/logotype-light.png)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [packages/happy-agent/.release-it.json](packages/happy-agent/.release-it.json)
- [packages/happy-agent/.release-it.notes.js](packages/happy-agent/.release-it.notes.js)
- [packages/happy-agent/README.md](packages/happy-agent/README.md)
- [packages/happy-agent/package.json](packages/happy-agent/package.json)
- [packages/happy-app/sources/components/ChatList.tsx](packages/happy-app/sources/components/ChatList.tsx)
- [packages/happy-cli/package.json](packages/happy-cli/package.json)
- [packages/happy-cli/src/api/apiSession.ts](packages/happy-cli/src/api/apiSession.ts)
- [packages/happy-wire/package.json](packages/happy-wire/package.json)

</details>



This page provides step-by-step instructions for installing and setting up the Happy system components. It covers installation of `happy-cli` (published as `happy`) and `happy-agent`, authentication workflows, and basic usage examples to get you running AI coding sessions with mobile/web access.

For high-level system architecture and component overview, see [Overview](#1). For comprehensive CLI documentation, see [CLI Tool (happy-cli)](#4). For remote agent control details, see [Remote Agent CLI (happy-agent)](#6).

---

## Prerequisites

Before installing Happy, ensure you have:

| Requirement | Version | Purpose |
|------------|---------|---------|
| **Node.js** | >= 20.0.0 | Runtime for CLI tools [packages/happy-agent/README.md:168-169]() |
| **pnpm** | >= 10.11.0 | Recommended package manager [packages/happy-cli/package.json:150-150]() |
| **Claude Code** or **Codex** | Latest | AI agent to wrap (install separately) [README.md:45-53]() |
| **Mobile/Web App** | Latest | For QR authentication and remote access [README.md:26-32]() |

**Sources:** [README.md:26-53](), [packages/happy-agent/README.md:168-169](), [packages/happy-cli/package.json:150-150]()

---

## Installation

### Installing happy-cli (happy)

The `happy-cli` package is published to npm as `happy` (migrated from `happy-coder`) and provides the `happy` command wrapper for Claude Code and Codex.

```bash
# Global installation (recommended for daily use)
npm install -g happy

# Verify installation
happy --version
```

The installation creates two binaries in your global npm bin directory:
- `happy` - Main CLI wrapper [packages/happy-cli/package.json:15-15]()
- `happy-mcp` - MCP bridge command [packages/happy-cli/package.json:16-16]()

**Sources:** [README.md:34-42](), [packages/happy-cli/package.json:14-17]()

---

### Installing happy-agent

The `happy-agent` package provides remote session control capabilities without running the agent locally.

```bash
# Global installation
npm install -g happy-agent

# Verify installation
happy-agent --version
```

**Sources:** [packages/happy-agent/README.md:7-19](), [packages/happy-agent/package.json:11-13]()

---

### Installing from Source (Development)

For development or testing unreleased features, clone and build from the monorepo:

```mermaid
graph LR
    Clone["git clone<br/>slopus/happy"] --> Install["pnpm install<br/>(root)"]
    Install --> Build["pnpm build<br/>(all workspaces)"]
    Build --> LinkCLI["pnpm link:dev<br/>(creates happy-dev)"]
    Build --> LinkAgent["cd packages/happy-agent<br/>pnpm link --global"]
    
    LinkCLI --> BinCLI["/usr/local/bin/happy-dev"]
    LinkAgent --> BinAgent["/usr/local/bin/happy-agent"]
```

**Sources:** [docs/CONTRIBUTING.md:54-60](), [docs/CONTRIBUTING.md:101-105]()

```bash
# Clone repository
git clone https://github.com/slopus/happy.git
cd happy

# Install dependencies
pnpm install

# Build the CLI
pnpm --filter happy build

# Create global happy-dev command for testing local changes
cd packages/happy-cli
pnpm link:dev
```

**Sources:** [docs/CONTRIBUTING.md:54-60](), [docs/CONTRIBUTING.md:91-105]()

---

## Initial Setup

### Mobile/Web App Setup

Before authenticating the CLI tools, install the Happy mobile or web app:

```mermaid
graph TB
    subgraph "Installation Options"
        iOS["iOS App<br/>App Store"]
        Android["Android App<br/>Google Play"]
        Web["Web App<br/>app.happy.engineering"]
    end
    
    iOS --> Account["Create Account<br/>or Login"]
    Android --> Account
    Web --> Account
    
    Account --> Ready["Ready for<br/>QR Authentication"]
```

**Sources:** [README.md:17-32]()

| Platform | Installation |
|----------|--------------|
| **iOS** | [App Store](https://apps.apple.com/us/app/happy-claude-code-client/id6748571505) |
| **Android** | [Google Play](https://play.google.com/store/apps/details?id=com.ex3ndr.happy) |
| **Web** | [https://app.happy.engineering](https://app.happy.engineering) |

---

### CLI Authentication Flow

The `happy` CLI uses QR code authentication to link with your Happy account. This is a one-time setup process.

```mermaid
sequenceDiagram
    participant CLI as "happy CLI<br/>~/.happy/access.key"
    participant Server as "Happy Server<br/>api.cluster-fluster.com"
    participant App as "Happy Mobile/Web App"
    
    CLI->>CLI: "happy auth login"
    CLI->>CLI: "Generate ephemeral keypair"
    CLI->>Server: "Request session-scoped token"
    Server-->>CLI: "QR Code Data"
    CLI->>CLI: "Display QR code in terminal"
    
    Note over App: User scans QR code
    App->>Server: "Authorize CLI access"
    Server->>CLI: "Socket.IO: Auth Success"
    
    CLI->>CLI: "Store encryption keys"
    CLI->>CLI: "Save to ~/.happy/access.key"
    CLI->>CLI: "Authentication complete ✓"
```

**Sources:** [packages/happy-cli/src/api/apiSession.ts:133-145](), [packages/happy-agent/README.md:21-36]()

Run the authentication command:

```bash
# Authenticate with Happy account
happy auth login

# The CLI displays a QR code - scan it with the Happy mobile/web app
```

**Data Isolation:**
The CLI keeps stable and development data completely separate to avoid configuration conflicts.

| Mode | Data Directory | Start Command |
|------|----------------|---------------|
| **Stable** | `~/.happy/` | `npm run stable:daemon:start` |
| **Development** | `~/.happy-dev/` | `npm run dev:daemon:start` |

**Sources:** [docs/CONTRIBUTING.md:109-118]()

---

### Agent Authentication Flow

The `happy-agent` CLI uses the same QR authentication flow but stores credentials specifically for remote control use cases.

```bash
# Authenticate happy-agent
happy-agent auth login

# Credentials are stored at ~/.happy/agent.key
happy-agent auth status
```

**Sources:** [packages/happy-agent/README.md:21-36]()

---

## First Steps

### Starting an AI Session

The `happy` command wraps `claude` or `codex`, intercepting the terminal output and syncing it to your mobile device via an end-to-end encrypted WebSocket connection.

```mermaid
graph LR
    User["User Terminal"] --> HappyBin["happy<br/>(bin/happy.mjs)"]
    HappyBin --> ApiSessionClient["ApiSessionClient<br/>(src/api/apiSession.ts)"]
    ApiSessionClient --> Agent["Claude Code / Codex"]
    
    ApiSessionClient --> Socket["Socket.IO<br/>(v1/updates)"]
    Socket --> Server["Happy Server"]
    Server --> App["Mobile/Web App"]
    
    subgraph "Data Flow"
        Agent -- "Raw Output" --> ApiSessionClient
        ApiSessionClient -- "SessionEnvelope" --> Socket
    end
```

**Sources:** [packages/happy-cli/src/api/apiSession.ts:75-145](), [README.md:44-53]()

```bash
# Use happy instead of your usual agent command
happy claude
# or
happy codex
```

**Sources:** [README.md:48-53]()

---

### Remote Control via happy-agent

The `happy-agent` tool allows you to interact with existing sessions or spawn new ones on remote machines.

```bash
# List all active sessions
happy-agent list --active

# Send a message to a session (supports ID prefix matching)
happy-agent send abc123def "Refactor the authentication logic" --wait

# Wait for an agent to finish its task
happy-agent wait abc123def --timeout 60
```

**Sources:** [packages/happy-agent/README.md:40-148]()

---

## Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `HAPPY_SERVER_URL` | API server URL | `https://api.cluster-fluster.com` |
| `HAPPY_HOME_DIR` | Directory for keys and logs | `~/.happy` |

**Sources:** [packages/happy-agent/README.md:152-155](), [docs/CONTRIBUTING.md:109-118]()

---

## Next Steps

- **Architecture Details:** See [Architecture](#3) for encryption and sync protocol details.
- **CLI Commands:** See [CLI Tool (happy-cli)](#4) for full `happy` command reference.
- **Agent Integration:** See [AI Agent Integration](#5) for how Happy maps agent outputs.

**Sources:** [README.md:67-73](), [docs/CONTRIBUTING.md:132-142]()

---


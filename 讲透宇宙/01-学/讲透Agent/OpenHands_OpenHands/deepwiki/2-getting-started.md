<!-- source: DeepWiki mcp.deepwiki.com · repo OpenHands/OpenHands · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/local-stack-runtime/references/guide.md](.agents/skills/local-stack-runtime/references/guide.md)
- [config/defaults.json](config/defaults.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/check-sdk-version-sync.mjs](scripts/check-sdk-version-sync.mjs)

</details>



This guide walks through setting up and running **Agent Canvas** for the first time. It covers system prerequisites, installation paths, initial configuration, runtime modes, and agent onboarding. Agent Canvas serves as the React/TypeScript developer control center for OpenHands agents and automations [package.json:2-4]().

For detailed installation instructions across npm, Docker, Electron, and Helm, see [Installation](#2.1). For configuration files and authentication models, see [Configuration Basics](#2.2). For running scripts and runtime modes, see [Running Agent Canvas](#2.3). For configuring external ACP-compatible agents, see [.agents/skills/local-stack-runtime/references/guide.md]().

Sources: [package.json:2-4](), [config/defaults.json:1-7]()

## System Prerequisites and Overview

Agent Canvas requires specific runtime environments depending on the chosen distribution method. Node.js `>=24` is required for running the npm package or building from source [package.json:119-121](), while the Python `uv` utility manages the underlying `agent-server` and automation backends [config/defaults.json:11-14](). For sandboxed container execution, Docker or Docker Desktop is required [config/defaults.json:15-18]().

The following diagram maps the high-level system components to their respective code entities and entrypoints:

```mermaid
graph TD
    User["User Interaction"] --> CLI["bin/agent-canvas.mjs"]
    CLI --> Orchestrator["scripts/dev-safe.mjs"]
    
    subgraph "Backend Services"
        Orchestrator --> AgentServer["openhands-agent-server"]
        Orchestrator --> Automation["openhands-automation"]
    end

    subgraph "Proxy and Frontend"
        Orchestrator --> Ingress["scripts/ingress.mjs"]
        Orchestrator --> ViteServer["vite (react-router dev)"]
    end

    Ingress -- "Proxy Port 8000" --> Browser["Browser UI"]
    AgentServer -- "Port 18000" --> Ingress
    Automation -- "Port 18001" --> Ingress
    ViteServer -- "Port 3001" --> Ingress
```
Sources: [package.json:16-18](), [config/defaults.json:19-25]()

## Installation Summary

Agent Canvas can be installed via multiple channels depending on whether you want a local bare-metal setup, a secure Docker container, a native desktop application, or a Kubernetes deployment [package.json:75-116](). 

- **npm Package**: Installs globally via `npm install -g @openhands/agent-canvas` and runs via the `agent-canvas` CLI binary [package.json:65-67]().
- **Docker Image**: Runs inside an isolated container using `ghcr.io/openhands/agent-canvas` with mounted projects directories [config/defaults.json:15-18]().
- **Electron Desktop App**: Provides a native desktop application wrapper built around the frontend and bundled binaries [package.json:110-116]().
- **Helm Chart**: Deploys the stack onto Kubernetes clusters using the `helm/agent-canvas` chart [helm/agent-canvas/Chart.yaml]().

For detailed instructions, see [Installation](#2.1).

Sources: [package.json:65-67](), [package.json:110-116](), [config/defaults.json:15-18]()

## Configuration Basics

The system relies on centralized configuration defaults and environment variables to manage security tokens, encryption keys, and service ports [config/defaults.json:1-50](). 

- **Version Synchronization**: The single source of truth for version pins (`agentServer`, `agentCanvas`, and `automation`) is maintained in `config/defaults.json` [config/defaults.json:3-7]().
- **Session API Keys**: Session authentication is handled via `LOCAL_BACKEND_API_KEY` or persisted automatically in configuration paths [config/defaults.json:26-30]().
- **Encryption**: Sensitive settings and secrets are secured using configuration management parameters defined in the core workspace [config/defaults.json:35-40]().

For comprehensive configuration options, build-time `VITE_*` variables, and authentication models, see [Configuration Basics](#2.2).

Sources: [config/defaults.json:1-50]()

## Running Agent Canvas

Runtime execution is governed by specific script targets defined in `package.json` [package.json:75-96]() and orchestrated by process managers [.agents/skills/local-stack-runtime/references/guide.md](). 

The execution routing and process orchestration flow can be visualized as follows:

```mermaid
graph LR
    subgraph "Process Entrypoints"
        DevScript["package.json: scripts.dev"]
        StaticScript["package.json: scripts.dev:static"]
    end

    subgraph "Orchestration & Routing Layer"
        DevWithAuto["scripts/dev-with-automation.mjs"]
        DevSafe["scripts/dev-safe.mjs"]
        IngressProxy["scripts/ingress.mjs"]
    end

    subgraph "Runtime Backends"
        AgentSrv["openhands-agent-server"]
        AutoSrv["openhands-automation"]
    end

    DevScript --> DevWithAuto
    DevWithAuto --> DevSafe
    DevSafe --> IngressProxy
    DevSafe --> AgentSrv
    DevSafe --> AutoSrv
    StaticScript --> IngressProxy
```

- **Runtime Modes**: Supports full development (`npm run dev`), minimal bare-metal (`npm run dev:minimal`), static distribution (`npm run dev:static`), and mock data mode (`npm run dev:mock`) [package.json:75-81]().
- **Port Management**: Default ports are allocated for the ingress proxy (`8000`), agent server (`18000`), and automation backend (`18001`) [config/defaults.json:19-25]().

For detailed script workflows and environment variables, see [Running Agent Canvas](#2.3).

Sources: [package.json:75-96](), [config/defaults.json:19-25]()

## ACP Agent Setup

Agent Canvas natively supports the open-source OpenHands agent but extends its architecture to any third-party coding agent that conforms to the **Agent-Client Protocol (ACP)** [.agents/skills/local-stack-runtime/references/guide.md](). 

- **Protocol Integration**: Configures client tool mapping and authentication parameters through the agent server adapter layer [scripts/check-sdk-version-sync.mjs:103-114]().
- **Authentication Modes**: Supports provider-specific API keys, environment injections, and onboarding workflows for external containerized ACP agents [scripts/check-sdk-version-sync.mjs:76-80]().

For step-by-step onboarding, provider configuration, and Docker-based ACP examples, see [ACP Agent Setup](#2.4).

Sources: [scripts/check-sdk-version-sync.mjs:76-114](), [.agents/skills/local-stack-runtime/references/guide.md]()

---


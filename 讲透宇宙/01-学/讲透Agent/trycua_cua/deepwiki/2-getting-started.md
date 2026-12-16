<!-- source: DeepWiki mcp.deepwiki.com · repo trycua/cua · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-installers.yml](.github/workflows/ci-installers.yml)
- [.github/workflows/docs-compile-lanes.yml](.github/workflows/docs-compile-lanes.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [apps/cua-spaces/src/components/InstallerFlow.tsx](apps/cua-spaces/src/components/InstallerFlow.tsx)
- [apps/cua-spaces/src/model/onboarding.ts](apps/cua-spaces/src/model/onboarding.ts)
- [docs/code-block-policy.json](docs/code-block-policy.json)
- [docs/content/docs/cua-sdk/guides/desktop.mdx](docs/content/docs/cua-sdk/guides/desktop.mdx)
- [docs/content/docs/cua-sdk/guides/meta.json](docs/content/docs/cua-sdk/guides/meta.json)
- [docs/content/docs/cua-sdk/guides/own-harness.mdx](docs/content/docs/cua-sdk/guides/own-harness.mdx)
- [docs/content/docs/cua-sdk/index.mdx](docs/content/docs/cua-sdk/index.mdx)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/meta.json](docs/content/docs/meta.json)
- [docs/content/docs/spaces/index.mdx](docs/content/docs/spaces/index.mdx)
- [docs/public/img/cua-sdk/own-harness-screen.png](docs/public/img/cua-sdk/own-harness-screen.png)
- [libs/lume/README.md](libs/lume/README.md)
- [libs/lume/src/Server/Server.swift](libs/lume/src/Server/Server.swift)
- [libs/lumier/.dockerignore](libs/lumier/.dockerignore)
- [libs/lumier/Dockerfile](libs/lumier/Dockerfile)
- [libs/lumier/README.md](libs/lumier/README.md)
- [libs/lumier/src/bin/entry.sh](libs/lumier/src/bin/entry.sh)
- [libs/lumier/src/config/constants.sh](libs/lumier/src/config/constants.sh)
- [libs/lumier/src/hooks/on-logon.sh](libs/lumier/src/hooks/on-logon.sh)
- [libs/lumier/src/lib/utils.sh](libs/lumier/src/lib/utils.sh)
- [libs/lumier/src/lib/vm.sh](libs/lumier/src/lib/vm.sh)

</details>



This page serves as the parent section for installation and quick-start guides across the various interfaces provided by the Cua framework. Cua supports multiple pathways for interacting with computer-use agents, including command-line interfaces, Python SDKs, and TypeScript SDKs [docs/content/docs/index.mdx:12-30](), [README.md:10-66]().

For deep technical details, installation manifests, and advanced environment configurations, please refer to the dedicated child pages linked below.

---

## Setup Overview

The Cua framework bridges natural language instructions with real or virtualized machine control interfaces. Users can choose between managing machines via CLI tools or building autonomous agent loops programmatically using the Python or TypeScript SDKs. The system also integrates core components like the background automation driver (`cua-driver`) for host platforms and sandbox VM management (via Lume) [README.md:10-66]().

### Diagram: User Interfaces to Code Entity Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLIUser["Command-Line Interface User"]
        PythonDev["Python SDK Developer"]
        TSDev["TypeScript SDK Developer"]
    end

    subgraph "CodeEntitySpace"
        CLITools["libs/cua/crates/cua-cli"]
        PythonAgent["libs/python/agent/cua_agent/agent.py"]
        PythonComputer["libs/python/computer/cua_computer/computer.py"]
        TypeScriptAgent["libs/typescript/agent"]
        DriverInstaller["scripts/install/install.sh"]
    end

    CLIUser --> CLITools
    CLIUser --> DriverInstaller
    PythonDev --> PythonAgent
    PythonDev --> PythonComputer
    TSDev --> TypeScriptAgent
```

This diagram maps natural language user roles to their corresponding code artifacts, illustrating how users interact with core packages by interface type.

Sources: [docs/content/docs/index.mdx:12-30](), [README.md:10-66](), [scripts/install/install.sh:1-50]()

---

## 2.1. Installation and Setup

Getting started with Cua involves configuring your local development environment and installing necessary dependencies across platforms (macOS, Windows, Linux). The setup process typically involves:

- Installing workspace managers and package managers: `uv` for Python, `pnpm` for TypeScript, and Rust toolchains via `cargo`
- Cloning the repository to get the full workspace environment
- Setting environment variables to configure API keys such as `CUA_API_KEY`, `ANTHROPIC_API_KEY`, and `OPENAI_API_KEY`
- Following platform-specific installation scripts, such as executing `curl -fsSL https://cua.ai/install.sh | sh` or driver installation scripts (`scripts/install/install.sh`) [README.md:79-88](), [.github/workflows/ci-installers.yml:45-115]()

For detailed instructions on dependency installation, environment variable configuration, and cross-platform setup, see the dedicated child page [Installation and Setup](#2.1) which walks through all steps comprehensively.

Sources: [README.md:79-88](), [.github/workflows/ci-installers.yml:45-115]()

---

## 2.2. Quick Start: CLI

The command-line interface (CLI) is the fastest way to interact with Cua. The CLI tool (`cua` built from `libs/cua/crates/cua-cli`) enables users to:

- Authenticate with API keys or tokens
- Manage sandboxes and spaces: create, list, start, stop, and attach via streaming protocols
- Operate background computer-use agents via the `cua-driver` daemon on the host machine [README.md:93-112](), [docs/content/docs/spaces/index.mdx:42-55]()

Getting your first sandbox running, managing your agent sessions, and connecting to live desktops are all supported directly in the CLI interfaces.

Refer to the child page [Quick Start: CLI](#2.2) for a step-by-step tutorial on installation, authentication, sandbox lifecycle commands, and first agent interactions.

Sources: [README.md:93-112](), [docs/content/docs/spaces/index.mdx:42-55]()

---

## 2.3. Quick Start: Python SDK

The Python SDK offers programmatic access to Cua’s agent and sandbox components, ideal for building autonomous agents and machine interaction workflows. Key SDK classes and packages include:

- `ComputerAgent`: orchestrates agent loops and decision-making processes (`libs/python/agent/cua_agent/agent.py`)
- `Sandbox`: environment abstractions for ephemeral or persistent VM-based sandboxes (`libs/python/core/cua_core/sandbox.py`)
- Example scripts under `examples/python/`

Developers use the Python SDK to initialize agent loops, interact with vision-language grounding models, and orchestrate sandbox lifecycle events with rich APIs.

### Diagram: Python SDK Execution Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AgentTask["Agent Task Execution"]
    end

    subgraph "CodeEntitySpace"
        AgentClass["ComputerAgent (libs/python/agent/cua_agent/agent.py)"]
        SandboxClass["Sandbox (libs/python/core/cua_core/sandbox.py)"]
        ServerModule["libs/lume/src/Server/Server.swift"]
    end

    AgentTask --> AgentClass
    AgentClass --> SandboxClass
    SandboxClass --> ServerModule
```

Users build tasks that map to agent invocation patterns, interacting with sandboxes and server control mechanisms programmatically.

For detailed usage patterns, API references, and samples, refer to [Quick Start: Python SDK](#2.3).

Sources: [docs/content/docs/index.mdx:61-67](), [libs/lume/src/Server/Server.swift:126-182]()

---

## 2.4. Quick Start: TypeScript SDK

The TypeScript SDK brings Cua’s computer and agent abstractions to Node.js and TypeScript development environments, wrapping core packages for type safety and async operations. This SDK exposes:

- Agent primitives under `@trycua/agent`
- Computer control libraries via `@trycua/computer`
- CLI and transport integrations supporting sandbox management and streaming desktop control

The TypeScript SDK targets web-based and Node.js developers who need rich integration points to control Cua Sandboxes and interact with agents.

For instructions on package installation, configuration, and sample programs, see [Quick Start: TypeScript SDK](#2.4).

Sources: [docs/content/docs/index.mdx:61-67]()

---

# Summary

This "Getting Started" parent section provides the roadmap and high-level integration overview to begin working with Cua’s computer-use automation technology. The CLI, Python SDK, and TypeScript SDK form the primary user-facing interfaces for authentication, sandbox lifecycle, and agent programming.

Each child page below maps directly to one interface or setup step:

| Section                     | Description                                                                                  |
|-----------------------------|----------------------------------------------------------------------------------------------|
| 2.1 Installation and Setup  | Full guides to set up development environments, install dependencies, and configure APIs      |
| 2.2 Quick Start: CLI        | Walkthrough on using the command-line interface, auth, sandbox management, and workflows      |
| 2.3 Quick Start: Python SDK | Agent and sandbox programming with Python classes `ComputerAgent` and `Sandbox`              |
| 2.4 Quick Start: TypeScript SDK | Using the TypeScript ecosystem to manage agents and sandbox interactions                         |

This layered approach lets users pick the best interface to fit their needs, whether via terminal commands or custom agent code.

Sources: [docs/content/docs/index.mdx:12-70](), [README.md:10-112]()

---


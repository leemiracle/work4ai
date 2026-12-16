# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)
- [ts/packages/cli-keyring/package.json](ts/packages/cli-keyring/package.json)
- [ts/packages/cli/AGENTS.md](ts/packages/cli/AGENTS.md)
- [ts/packages/cli/CHANGELOG.md](ts/packages/cli/CHANGELOG.md)
- [ts/packages/cli/package.json](ts/packages/cli/package.json)
- [ts/packages/cli/src/cli-main.ts](ts/packages/cli/src/cli-main.ts)
- [ts/packages/experimental/package.json](ts/packages/experimental/package.json)
- [ts/packages/json-schema-to-zod/package.json](ts/packages/json-schema-to-zod/package.json)
- [uv.lock](uv.lock)

</details>



This document provides a high-level overview of the Composio SDK repository, its architecture, and core systems. Composio is a platform that connects AI agents to 1000+ pre-authenticated tools, providing per-user sessions, unified authentication, triggers, and sandboxed execution [README.md:25-27]().

For detailed structural information, see [Monorepo Structure & Organization](#1.1). For getting started guides and quickstarts, see [Installation & Quick Start](#1.2).

## Platform Purpose & Architecture

Composio serves as an integration bridge between AI agent frameworks and external services such as Gmail, GitHub, Slack, and hundreds of other applications [README.md:25-27](). It abstracts away schema conversion, OAuth management, and tool routing.

Diagram: "Platform Architecture Mapping to Code Entities"
```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Agent["AI Agent Tool Execution"]
        NL_Auth["User Authentication & OAuth"]
        NL_Session["Per-User Isolated Sessions"]
    end
    
    subgraph "Code Entity Space"
        CE_Composio["Composio class<br/>[README.md:49-53]()"]
        CE_Provider["OpenAIAgentsProvider<br/>[README.md:50-53]()"]
        CE_Session["Composio.create()<br/>[README.md:56-56]()"]
        CE_PythonCore["composio package<br/>[python/pyproject.toml:1-41]()"]
    end
    
    NL_Agent --> CE_Composio
    NL_Auth --> CE_Provider
    NL_Session --> CE_Session
    CE_Composio --> CE_PythonCore
```

Sources: [README.md:25-67](), [python/pyproject.toml:1-41]()

## Monorepo Layout & Ecosystem

The repository is organized as a multi-package monorepo containing a TypeScript SDK, Python SDK, CLI tool, and framework adapters [README.md:29-34](). Workspace definitions are managed via `pnpm-workspace.yaml` for TypeScript packages and `uv` workspaces for Python [pnpm-workspace.yaml:1-18](), [uv.lock:13-23]().

Diagram: "Monorepo Workspace Structure to Code Entities"
```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Workspace["Workspace Management"]
        NL_TS["TypeScript Ecosystem"]
        NL_Python["Python Ecosystem"]
        NL_CLI["Command Line Interface"]
    end
    
    subgraph "Code Entity Space"
        CE_Workspace["pnpm-workspace.yaml<br/>[pnpm-workspace.yaml:1-18]()"]
        CE_Core["ts/packages/core<br/>[README.md:31-31]()"]
        CE_Python["python/pyproject.toml<br/>[python/pyproject.toml:1-41]()"]
        CE_CLI["ts/packages/cli<br/>[ts/packages/cli/package.json:1-99]()"]
    end
    
    NL_Workspace --> CE_Workspace
    NL_TS --> CE_Core
    NL_Python --> CE_Python
    NL_CLI --> CE_CLI
```

For comprehensive details on package hierarchy, build pipelines, and workspace scripts, see [Monorepo Structure & Organization](#1.1).

Sources: [pnpm-workspace.yaml:1-18](), [README.md:29-34](), [python/pyproject.toml:1-41](), [ts/packages/cli/package.json:1-99]()

## Core Capabilities & Quick Start

Composio enables developers to instantiate a client, establish user sessions, retrieve framework-native tools, and execute workflows in either TypeScript or Python [README.md:36-98]().

For installation instructions, environment setup, and detailed code quickstarts, see [Installation & Quick Start](#1.2).

Sources: [README.md:36-98]()

---

# Page: Monorepo Structure & Organization

# Monorepo Structure & Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/cli-release/references/release-workflow.md](.agents/skills/cli-release/references/release-workflow.md)
- [.agents/skills/python-release/references/release-workflow.md](.agents/skills/python-release/references/release-workflow.md)
- [.agents/skills/repo-guidance/references/repository-workflow.md](.agents/skills/repo-guidance/references/repository-workflow.md)
- [.changeset/README.md](.changeset/README.md)
- [.github/workflows/py.audit.yml](.github/workflows/py.audit.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [mise.lock](mise.lock)
- [mise.toml](mise.toml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [python/providers/claude_agent_sdk/uv.lock](python/providers/claude_agent_sdk/uv.lock)
- [python/providers/openai/uv.lock](python/providers/openai/uv.lock)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)
- [ts/AGENTS.md](ts/AGENTS.md)
- [ts/docs/internal/release.md](ts/docs/internal/release.md)
- [ts/packages/cli-keyring/package.json](ts/packages/cli-keyring/package.json)
- [ts/packages/cli/AGENTS.md](ts/packages/cli/AGENTS.md)
- [ts/packages/cli/CHANGELOG.md](ts/packages/cli/CHANGELOG.md)
- [ts/packages/cli/package.json](ts/packages/cli/package.json)
- [ts/packages/cli/src/cli-main.ts](ts/packages/cli/src/cli-main.ts)
- [ts/packages/core/src/utils/version.ts](ts/packages/core/src/utils/version.ts)
- [ts/packages/core/test/utils/version.test.ts](ts/packages/core/test/utils/version.test.ts)
- [ts/packages/experimental/package.json](ts/packages/experimental/package.json)
- [ts/packages/json-schema-to-zod/package.json](ts/packages/json-schema-to-zod/package.json)
- [ts/scripts/create-example.sh](ts/scripts/create-example.sh)
- [ts/scripts/create-provider.sh](ts/scripts/create-provider.sh)
- [uv.lock](uv.lock)

</details>



This document describes the physical layout and organizational principles of the Composio monorepo. It covers the dual-workspace architecture (TypeScript with pnpm, Python with uv), package organization, dependency management using catalogs, and the relationships between core packages, provider packages, examples, and test suites.

---

## Repository Root Structure

The Composio repository is organized as a monorepo containing parallel TypeScript and Python ecosystems, along with shared infrastructure for documentation, CI/CD, and version management.

### Directory Layout

```mermaid
graph TB
    Root["Repository Root (/)"]
    
    TSDir["ts/ (TypeScript Ecosystem)"]
    PyDir["python/ (Python Ecosystem)"]
    ConfigRoot["Root Configuration"]
    
    TSPackages["ts/packages/ (SDK & CLI)"]
    TSExamples["ts/examples/ (TS Examples)"]
    TSE2E["ts/e2e-tests/ (E2E Suites)"]
    
    PyPackages["python/ (Core Package)"]
    
    Root --> TSDir
    Root --> PyDir
    Root --> ConfigRoot
    
    TSDir --> TSPackages
    TSDir --> TSExamples
    TSDir --> TSE2E
    
    PyDir --> PyPackages
    
    subgraph "Code Entity Space"
    ConfigRoot --- PJSON["package.json"]
    ConfigRoot --- PWS["pnpm-workspace.yaml"]
    ConfigRoot --- PLOCK["pnpm-lock.yaml"]
    ConfigRoot --- UVLOCK["uv.lock"]
    end
```
**Sources:** [package.json:1-19](), [pnpm-workspace.yaml:1-18](), [uv.lock:1-24]()

### Root-Level Configuration Files

| File | Purpose |
|------|---------|
| `package.json` | Root workspace config, defines workspace-level scripts and `devDependencies` [package.json:1-115](). |
| `pnpm-workspace.yaml` | Defines pnpm workspace packages and centralized `catalog` dependencies [pnpm-workspace.yaml:1-62](). |
| `pnpm-lock.yaml` | Lockfile for TypeScript dependencies, including catalog resolution [pnpm-lock.yaml:1-134](). |
| `python/pyproject.toml` | Python core package configuration and dependencies [python/pyproject.toml:1-41](). |
| `uv.lock` | Lockfile for Python dependencies and workspace members [uv.lock:1-24](). |

---

## TypeScript Workspace (pnpm)

The TypeScript ecosystem uses **pnpm workspaces** with a catalog-based dependency management strategy. All TypeScript code lives under the `ts/` directory.

### Package Organization

```mermaid
graph LR
    subgraph "ts/packages/"
        Core["@composio/core"]
        CLI["@composio/cli"]
        JsonSchema["@composio/json-schema-to-zod"]
        Keyring["@composio/cli-keyring"]
        Builders["@composio/ts-builders"]
        
        subgraph "providers/"
            OpenAI["@composio/openai"]
            Anthropic["@composio/anthropic"]
        end
    end
    
    CLI --> Core
    CLI --> Keyring
    CLI --> JsonSchema
    CLI --> Builders
    OpenAI --> Core
    Anthropic --> Core
```
**Sources:** [pnpm-workspace.yaml:1-18](), [ts/packages/cli/package.json:68-91]()

### Catalog-Based Dependency Management

The pnpm workspace uses a `catalog` in `pnpm-workspace.yaml` to centralize version specifications [pnpm-workspace.yaml:29-62](). This ensures that every package in the monorepo uses consistent library versions.

| Dependency | Specifier | Purpose |
|------------|-----------|---------|
| `typescript` | `^7.0.2` | Shared compiler version [pnpm-workspace.yaml:57](). |
| `zod` | `^4.5.4` | Schema validation across SDKs [pnpm-workspace.yaml:61](). |
| `openai` | `^7.39.0` | Shared OpenAI client version [pnpm-workspace.yaml:52](). |
| `@composio/client` | `2.1.0` | Internal generated API client [pnpm-workspace.yaml:37](). |
| `effect` | `^4.1.0` | Functional programming foundation for CLI [pnpm-workspace.yaml:50](). |

Packages refer to these versions using the `catalog:` protocol in their respective `package.json` files [ts/packages/cli/package.json:57-91]().

**Sources:** [pnpm-workspace.yaml:29-62](), [ts/packages/cli/package.json:57-91]()

---

## Python Workspace (uv)

The Python ecosystem uses **uv** for workspace management. The workspace is defined in `uv.lock` and manages the core package plus multiple provider packages.

### Workspace Members
The Python workspace includes the core `composio` package and several framework-specific providers [uv.lock:13-23]():
- `composio` (Core SDK) [uv.lock:15]()
- `composio-anthropic` [uv.lock:16]()
- `composio-gemini` [uv.lock:17]()
- `composio-google` [uv.lock:18]()
- `composio-google-adk` [uv.lock:19]()
- `composio-langchain` [uv.lock:20]()
- `composio-openai` [uv.lock:21]()
- `composio-openai-agents` [uv.lock:22]()

### Dependency Synchronization
Python packages maintain synchronized versions for internal stability. The core package pins internal clients such as `composio-client==2.1.0` [python/pyproject.toml:17]() and coordinates with Pydantic and provider versions [python/pyproject.toml:10-41]().

**Sources:** [uv.lock:13-24](), [python/pyproject.toml:1-41]()

---

## Examples and Tests Organization

### E2E Tests
E2E tests are organized by runtime and tool category to ensure cross-platform compatibility:
- **CLI Tests**: `ts/e2e-tests/cli/*` [pnpm-workspace.yaml:4]().
- **Runtime Tests**: Organized for `node` and `cloudflare` under `ts/e2e-tests/runtimes/*` [pnpm-workspace.yaml:6-7]().
- **Shared Utils**: `ts/e2e-tests/_utils` provides common testing helpers [pnpm-workspace.yaml:3]().

### TypeScript Examples
Located in `ts/examples/*`, these serve as both documentation and functional tests for various integrations [pnpm-workspace.yaml:8]().

**Sources:** [pnpm-workspace.yaml:3-8]()

---

## Build & Release Orchestration

### Turborepo Workflows
The monorepo uses Turborepo to manage tasks across the pnpm workspace [package.json:21-48](). Key scripts defined in the root `package.json` include:
- `build:packages`: Builds all SDK packages in `ts/packages/**` [package.json:26]().
- `build:binary`: Specifically targets the CLI binary build [package.json:22]().
- `test:e2e`: Runs end-to-end tests with specific runtime filters [package.json:40-44]().

### Versioning with Changesets
TypeScript packages use `@changesets/cli` for version management [package.json:65-69]().
- `pnpm changeset`: Generates a new intent to version [package.json:65]().
- `pnpm changeset:version`: Bumps versions based on accumulated changesets [package.json:66]().
- `pnpm changeset:release`: Performs the final build and publishes to the registry [package.json:67]().

### CLI Binary Distribution
The `@composio/cli` package includes specialized scripts for building and packaging binaries for multiple architectures using Bun [ts/packages/cli/package.json:24-29]():
- `build:binary:all`: Compiles for all supported targets [ts/packages/cli/package.json:27]().
- `build:binary:checksums`: Generates SHA checksums for release verification [ts/packages/cli/package.json:29]().

**Sources:** [package.json:21-69](), [ts/packages/cli/package.json:24-29]()

---

# Page: Installation & Quick Start

# Installation & Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-guidance/context/pipelines.md](docs/agent-guidance/context/pipelines.md)
- [docs/bun.lock](docs/bun.lock)
- [docs/content/docs/auth-configuration/connected-accounts.mdx](docs/content/docs/auth-configuration/connected-accounts.mdx)
- [docs/content/docs/auth-configuration/custom-auth-params.mdx](docs/content/docs/auth-configuration/custom-auth-params.mdx)
- [docs/content/docs/how-composio-works.mdx](docs/content/docs/how-composio-works.mdx)
- [docs/content/docs/quickstart.mdx](docs/content/docs/quickstart.mdx)
- [docs/content/docs/sandbox/remote.mdx](docs/content/docs/sandbox/remote.mdx)
- [docs/content/docs/tools-direct/executing-tools.mdx](docs/content/docs/tools-direct/executing-tools.mdx)
- [docs/content/docs/tools-direct/fetching-tools.mdx](docs/content/docs/tools-direct/fetching-tools.mdx)
- [docs/content/docs/tools-direct/modify-tool-behavior/after-execution-modifiers.mdx](docs/content/docs/tools-direct/modify-tool-behavior/after-execution-modifiers.mdx)
- [docs/content/docs/tools-direct/modify-tool-behavior/before-execution-modifiers.mdx](docs/content/docs/tools-direct/modify-tool-behavior/before-execution-modifiers.mdx)
- [docs/content/docs/tools-direct/modify-tool-behavior/schema-modifiers.mdx](docs/content/docs/tools-direct/modify-tool-behavior/schema-modifiers.mdx)
- [docs/content/docs/tools-direct/toolkit-versioning.mdx](docs/content/docs/tools-direct/toolkit-versioning.mdx)
- [docs/lib/llm-guardrails/direct-execution.ts](docs/lib/llm-guardrails/direct-execution.ts)
- [docs/lib/llm-guardrails/session.ts](docs/lib/llm-guardrails/session.ts)
- [docs/lib/llm-guardrails/terminology.ts](docs/lib/llm-guardrails/terminology.ts)
- [docs/package.json](docs/package.json)
- [docs/scripts/validate-sdk-doc-links.ts](docs/scripts/validate-sdk-doc-links.ts)
- [docs/tests/static/content.test.ts](docs/tests/static/content.test.ts)
- [docs/tests/static/execute-version.test.ts](docs/tests/static/execute-version.test.ts)
- [docs/tests/static/sdk-doc-links.test.ts](docs/tests/static/sdk-doc-links.test.ts)
- [ts/e2e-tests/runtimes/node/claude-agent-sdk/package.json](ts/e2e-tests/runtimes/node/claude-agent-sdk/package.json)
- [ts/e2e-tests/runtimes/node/mastra-tool-router-zod-v3/package.json](ts/e2e-tests/runtimes/node/mastra-tool-router-zod-v3/package.json)
- [ts/e2e-tests/runtimes/node/mastra-tool-router-zod-v4/package.json](ts/e2e-tests/runtimes/node/mastra-tool-router-zod-v4/package.json)
- [ts/examples/anthropic/package.json](ts/examples/anthropic/package.json)
- [ts/examples/cloudflare-wrangler/package.json](ts/examples/cloudflare-wrangler/package.json)
- [ts/examples/connected-accounts/package.json](ts/examples/connected-accounts/package.json)
- [ts/examples/error-handling-demo/package.json](ts/examples/error-handling-demo/package.json)
- [ts/examples/google/package.json](ts/examples/google/package.json)
- [ts/examples/json-schema-to-zod/package.json](ts/examples/json-schema-to-zod/package.json)
- [ts/examples/langchain/package.json](ts/examples/langchain/package.json)
- [ts/examples/mastra/package.json](ts/examples/mastra/package.json)
- [ts/examples/mcp/package.json](ts/examples/mcp/package.json)
- [ts/examples/modifiers/package.json](ts/examples/modifiers/package.json)
- [ts/examples/openai/package.json](ts/examples/openai/package.json)
- [ts/examples/session-management/package.json](ts/examples/session-management/package.json)
- [ts/examples/tool-router/package.json](ts/examples/tool-router/package.json)
- [ts/examples/toolkits/package.json](ts/examples/toolkits/package.json)
- [ts/examples/tools/package.json](ts/examples/tools/package.json)
- [ts/examples/triggers/package.json](ts/examples/triggers/package.json)
- [ts/examples/vercel/package.json](ts/examples/vercel/package.json)

</details>



This page provides installation instructions and quick start guides for both TypeScript and Python SDKs. It details the core workflow of initializing the SDK, creating user sessions, authenticating users via Connect Links, and executing tools with AI agent frameworks.

---

## Overview & Prerequisites

Composio SDKs are distributed as modular packages across npm (TypeScript) and PyPI (Python). Each ecosystem separates base client functionality (`@composio/core` or `composio`) from framework-specific adapters (`provider` packages).

### System Requirements

- **TypeScript SDK**: ESM-only, requires **Node.js 22.22.3 or newer**. Import via `import` syntax rather than CommonJS `require()`. [docs/content/docs/quickstart.mdx:40-40]()
- **Python SDK**: Requires **Python 3.11 through 3.15**. [docs/content/docs/quickstart.mdx:31-31]()
- **API Keys**: Requires a `COMPOSIO_API_KEY` from the Composio Dashboard and provider-specific keys (e.g., `OPENAI_API_KEY`). [docs/content/docs/quickstart.mdx:57-64]()

### Package Architecture

```mermaid
graph TB
    subgraph "TypeScript Ecosystem"
        TSCore["@composio/core\nts/packages/core"]
        TSOpenAIAgents["@composio/openai-agents\nts/packages/providers/openai-agents"]
        TSVercel["@composio/vercel\nts/packages/providers/vercel"]
    end
    
    subgraph "Python Ecosystem"
        PyCore["composio\npython/composio"]
        PyOpenAIAgents["composio-openai-agents\npython/composio-openai-agents"]
        PyOpenAI["composio-openai\npython/composio-openai"]
    end
    
    TSOpenAIAgents --> TSCore
    TSVercel --> TSCore
    PyOpenAIAgents --> PyCore
    PyOpenAI --> PyCore
```

Sources: [docs/content/docs/quickstart.mdx:31-50](), [docs/bun.lock:33-100]()

---

## Installation

### TypeScript Installation

Install the base client and your desired framework provider package using your preferred package manager (npm, pnpm, or bun):

```bash
npm install @composio/core @composio/openai-agents @openai/agents
```

### Python Installation

Install the core Python package alongside the chosen agent provider. Avoid installing legacy packages such as `composio-core` [docs/content/docs/quickstart.mdx:35-37]().

```bash
pip install python-dotenv composio composio-openai-agents openai-agents
```

Sources: [docs/content/docs/quickstart.mdx:31-50]()

---

## Core Quick Start Workflow

The core workflow bridges natural language requests to code execution by creating a scoped session (`Composio.sessions.create` or `composio.create`) for a given user identifier (`user_id`).

### Natural Language Space to Code Entity Space Bridge

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["User Task: 'Summarize my emails and list GitHub issues'"]
    end
    
    subgraph "Code Entity Space"
        Comp["Composio instance\n(Composio class)"]
        Sess["Session entity\n(sessions.create / composio.create)"]
        Tools["Tool Discovery\n(session.tools)"]
        Agent["AI Agent Runtime\n(Agent, Runner classes)"]
        Router["Tool Router API\n(/api/v3.1/tool_router/session)"]
    end
    
    NL --> Agent
    Agent --> Tools
    Tools --> Sess
    Sess --> Comp
    Comp --> Router
    Router --> Sess
    Sess --> Agent
```

Sources: [docs/content/docs/quickstart.mdx:74-177](), [docs/content/docs/how-composio-works.mdx:7-39]()

### Implementation Example: OpenAI Agents Framework

Below is the complete quick start implementation using the OpenAI Agents framework across both TypeScript and Python.

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant App as "Application Script"
    participant Comp as "Composio SDK"
    participant API as "Composio Backend"
    participant Agent as "Agent Runner"

    User->>App: "Summarize my emails"
    App->>Comp: create(userId)
    Comp->>API: POST /api/v3.1/tool_router/session
    API-->>Comp: session_id & token
    Comp-->>App: Session object
    App->>Comp: session.tools()
    Comp->>API: GET /api/v3.1/tool_router/session/{id}/tools
    API-->>App: Meta tools & tool schemas
    App->>Agent: Runner.run(agent, input, tools)
    Agent->>API: Execute tool call / tool router
    API-->>Agent: Result data
    Agent-->>User: Final Output Response
```

Sources: [docs/content/docs/quickstart.mdx:73-177](), [docs/content/docs/how-composio-works.mdx:33-40]()

---

## Core Concepts & Key SDK Entities

### 1. Sessions and User Scoping
A session isolates execution state, authentication tokens, and workbench files for a single user [docs/content/docs/how-composio-works.mdx:7-50]().
- **User ID**: Always use a stable primary key from your database (e.g., `user_id = "user_123"`), avoiding volatile identifiers like email addresses [docs/content/docs/how-composio-works.mdx:78-87]().
- **Persistence**: Store `session_id` in a database across multi-turn conversations rather than re-creating sessions on every request [docs/content/docs/quickstart.mdx:89-92]().

### 2. Authentication & Connected Accounts
When a tool call requires an authenticated integration (such as Gmail or GitHub), Composio manages OAuth flows and Connect Links [docs/content/docs/how-composio-works.mdx:92-97]().
- **Connected Accounts**: Managed under `composio.connectedAccounts` [docs/content/docs/auth-configuration/connected-accounts.mdx:19-52]() or session-level authorization workflows.
- **Credential Masking**: Sensitive tokens are redacted by default in responses [docs/content/docs/auth-configuration/connected-accounts.mdx:100-104]().

### 3. Tool Discovery & Meta Tools
By default, sessions expose a small set of meta tools (such as `COMPOSIO_SEARCH_TOOLS`), allowing agents to discover and bind app schemas dynamically at runtime rather than bloating context windows [docs/content/docs/how-composio-works.mdx:52-55]().

Sources: [docs/content/docs/quickstart.mdx:1-211](), [docs/content/docs/how-composio-works.mdx:1-125](), [docs/content/docs/auth-configuration/connected-accounts.mdx:1-105]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-overviews/webhook-events.mdx](docs/api-overviews/webhook-events.mdx)
- [docs/content/changelog/05-07-26-toolrouter-preload-direct-tools.mdx](docs/content/changelog/05-07-26-toolrouter-preload-direct-tools.mdx)
- [docs/content/docs/configuring-sessions.mdx](docs/content/docs/configuring-sessions.mdx)
- [docs/content/docs/governance/approvals.mdx](docs/content/docs/governance/approvals.mdx)
- [docs/content/docs/governance/meta.json](docs/content/docs/governance/meta.json)
- [docs/content/docs/governance/tool-hints.mdx](docs/content/docs/governance/tool-hints.mdx)
- [docs/content/docs/meta.json](docs/content/docs/meta.json)
- [docs/content/docs/production-readiness.mdx](docs/content/docs/production-readiness.mdx)
- [docs/content/docs/sessions-vs-direct-execution.mdx](docs/content/docs/sessions-vs-direct-execution.mdx)
- [docs/content/reference/api-reference/webhook-events/index.mdx](docs/content/reference/api-reference/webhook-events/index.mdx)
- [docs/content/reference/v3/api-reference/toolkits/index.mdx](docs/content/reference/v3/api-reference/toolkits/index.mdx)
- [docs/lib/home-navigation.ts](docs/lib/home-navigation.ts)
- [docs/next.config.mjs](docs/next.config.mjs)
- [docs/public/data/meta-tools.json](docs/public/data/meta-tools.json)
- [docs/public/data/toolkits-list.json](docs/public/data/toolkits-list.json)
- [docs/public/data/toolkits.json](docs/public/data/toolkits.json)
- [docs/public/openapi-v3.json](docs/public/openapi-v3.json)
- [docs/public/openapi-webhooks.json](docs/public/openapi-webhooks.json)
- [docs/public/openapi.json](docs/public/openapi.json)
- [docs/tests/integration/redirects.test.ts](docs/tests/integration/redirects.test.ts)
- [docs/tests/static/navigation.test.ts](docs/tests/static/navigation.test.ts)

</details>



This page explains the fundamental concepts shared across Composio's TypeScript and Python SDKs. Understanding these concepts is essential for connecting AI agents to external tools and services while maintaining security and user isolation.

**Scope:** This document covers core abstractions (tools, toolkits, sessions, authentication, triggers) and design patterns (providers, file handling, versioning). For implementation details, see [TypeScript SDK](#3) and [Python SDK](#4).

---

## Tools & Toolkits

**Tools** are individual API operations (e.g., `GMAIL_SEND_EMAIL`). **Toolkits** are collections of related tools for a specific service. Composio provides 1000+ toolkits across categories like CRM, developer tools, and productivity.

### Toolkit Structure
Each toolkit has a standardized structure defined in the catalog.

```mermaid
graph TB
    Toolkit["Toolkit<br/>(slug: 'gmail')"]
    Toolkit --> Meta["Metadata<br/>slug, name, logo, description"]
    Toolkit --> Tools["Tools Array<br/>(toolCount: 63)"]
    Toolkit --> Triggers["Triggers Array<br/>(triggerCount: 2)"]
    Toolkit --> Auth["Auth Schemes<br/>OAUTH2"]
    
    Tools --> Tool1["Tool<br/>GMAIL_SEND_EMAIL"]
    Tool1 --> Input["input_parameters<br/>(JSON Schema)"]
    Tool1 --> Output["output_parameters<br/>(JSON Schema)"]

    style Toolkit stroke-dasharray: 5 5
```
**Sources:** [docs/public/data/toolkits.json:1-38]()

### Tool Discovery
The `COMPOSIO_SEARCH_TOOLS` meta tool allows agents to discover tools at runtime using natural language. This prevents context window bloat by only loading relevant tools.

**Sources:** [docs/content/docs/configuring-sessions.mdx:94-101](), [docs/public/data/toolkits-list.json:227-233]()

For details, see [Tools & Toolkits](#2.1).

---

## Authentication & Connected Accounts

Composio manages authentication through **Auth Configs** (blueprints) and **Connected Accounts** (user credentials).

### The Auth Model
*   **Auth Config:** Defines the "how" (OAuth2, API Key, Scopes).
*   **Connected Account:** Stores the "who" (specific user tokens/keys).
*   **Connect Link:** A hosted UI for users to authorize the connection.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserIntent["'Connect my Gmail'"]
    end

    subgraph "Code Entity Space"
        Session["Session.authorize('gmail')"]
        ConnLink["ConnectLink (URL)"]
        CA["ConnectedAccount (ca_...)"]
        AC["AuthConfig (ac_...)"]
    end

    UserIntent --> Session
    Session --> ConnLink
    ConnLink --> CA
    CA -.-> AC
```
**Sources:** [docs/content/docs/authentication.mdx:46-74](), [docs/public/openapi.json:28-35]()

For details, see [Authentication & Connected Accounts](#2.2).

---

## Sessions & Tool Router

A **Session** is an ephemeral configuration that ties a `user_id` to a set of toolkits and authentication contexts.

### Session Isolation
Sessions ensure that tool execution is isolated. Every `composio.create(userId)` call returns a unique session instance that should be stored for multi-turn conversations.

| Feature | Description |
| :--- | :--- |
| **User Scoping** | Tools always run with the credentials of the specified `user_id`. |
| **Toolkit Filtering** | Restrict a session to specific apps (e.g., `toolkits=["github"]`). |
| **Tool Router** | The backend API (`/api/v3.1/tool_router`) that handles execution logic. |

**Sources:** [docs/content/docs/configuring-sessions.mdx:7-31](), [docs/content/docs/sessions-vs-direct-execution.mdx:33-78]()

For details, see [Sessions & Tool Router](#2.3).

---

## Triggers & Webhooks

**Triggers** enable event-driven workflows (e.g., "Run when a new email arrives"). They use a webhook subscription model.

*   **Webhook Subscriptions:** Managed via `webhook_subscriptions` endpoints.
*   **Trigger Types:** Standardized schemas for event payloads and configurations.

**Sources:** [docs/public/openapi.json:53-64](), [docs/public/data/toolkits.json:15-18]()

For details, see [Triggers & Webhooks](#2.4).

---

## Providers & Framework Integration

**Providers** translate Composio tools into the specific formats required by AI frameworks (OpenAI, Anthropic, LangChain, etc.).

```mermaid
graph TD
    subgraph "Code Entity Space"
        Composio["Composio Class"]
        Provider["OpenAIProvider"]
        Session["Session.tools()"]
    end

    subgraph "AI Framework Space"
        Agent["OpenAI Agent"]
        ToolFormat["Native OpenAI Tool Schema"]
    end

    Composio --> Provider
    Provider --> Session
    Session --> ToolFormat
    ToolFormat --> Agent
```
**Sources:** [docs/content/docs/sessions-vs-direct-execution.mdx:40-64]()

For details, see [Providers & Framework Integration](#2.5).

---

## File Handling System

Composio automatically manages file uploads and downloads. If a tool parameter is marked as `file_uploadable`, the SDK handles the S3/R2 transfer transparently before calling the tool API.

**Sources:** [docs/public/openapi.json:97-99]()

For details, see [File Handling System](#2.6).

---

## Toolkit Version Management

Every toolkit is versioned (e.g., `20261103_00`). The SDK resolves versions based on a hierarchy: explicit parameters override instance configs, which override environment variables, defaulting to `latest`.

**Sources:** [docs/public/data/toolkits.json:16](), [docs/public/openapi.json:4-6]()

For details, see [Toolkit Version Management](#2.7).

---

## Custom Tools & Modifiers

Composio supports extending functionality through:
*   **Standalone Tools:** Local logic running in-process.
*   **Extension Tools:** Wrapping remote toolkit APIs with custom business logic.
*   **Modifiers:** Pre/post-processing hooks for tool requests and responses.

**Sources:** [docs/content/docs/configuring-sessions.mdx:35-36]()

For details, see [Custom Tools, Local Tools & Modifiers](#2.8).

---

# Page: Tools & Toolkits

# Tools & Toolkits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-python-uv/action.yml](.github/actions/setup-python-uv/action.yml)
- [.github/scripts/read-mise-lock-version.sh](.github/scripts/read-mise-lock-version.sh)
- [.github/workflows/docs.changelog-notification.yml](.github/workflows/docs.changelog-notification.yml)
- [.github/workflows/security.secrets-detection.yml](.github/workflows/security.secrets-detection.yml)
- [docs/agent-guidance/context/twoslash.md](docs/agent-guidance/context/twoslash.md)
- [docs/agent-guidance/guides/changelog.md](docs/agent-guidance/guides/changelog.md)
- [docs/api-overviews/webhook-events.mdx](docs/api-overviews/webhook-events.mdx)
- [docs/components/meta-tools/meta-tool-detail.tsx](docs/components/meta-tools/meta-tool-detail.tsx)
- [docs/content/reference/api-reference/webhook-events/index.mdx](docs/content/reference/api-reference/webhook-events/index.mdx)
- [docs/content/reference/v3/api-reference/toolkits/index.mdx](docs/content/reference/v3/api-reference/toolkits/index.mdx)
- [docs/content/toolkits/meta-tools/index.mdx](docs/content/toolkits/meta-tools/index.mdx)
- [docs/content/toolkits/meta-tools/meta.json](docs/content/toolkits/meta-tools/meta.json)
- [docs/content/toolkits/meta-tools/proxy_execute.mdx](docs/content/toolkits/meta-tools/proxy_execute.mdx)
- [docs/lib/meta-tool-overrides.ts](docs/lib/meta-tool-overrides.ts)
- [docs/lib/meta-tools-data.ts](docs/lib/meta-tools-data.ts)
- [docs/public/data/meta-tools.json](docs/public/data/meta-tools.json)
- [docs/public/data/toolkits-list.json](docs/public/data/toolkits-list.json)
- [docs/public/data/toolkits.json](docs/public/data/toolkits.json)
- [docs/public/openapi-v3.json](docs/public/openapi-v3.json)
- [docs/public/openapi-webhooks.json](docs/public/openapi-webhooks.json)
- [docs/public/openapi.json](docs/public/openapi.json)
- [docs/scripts/README.md](docs/scripts/README.md)
- [docs/scripts/fetch-with-retry.ts](docs/scripts/fetch-with-retry.ts)
- [docs/scripts/generate-meta-tools.ts](docs/scripts/generate-meta-tools.ts)
- [docs/scripts/generate-sdk-release-notes.ts](docs/scripts/generate-sdk-release-notes.ts)
- [docs/tests/static/meta-tools-data.test.ts](docs/tests/static/meta-tools-data.test.ts)
- [python/composio/core/models/auth_configs.py](python/composio/core/models/auth_configs.py)
- [python/composio/core/models/toolkits.py](python/composio/core/models/toolkits.py)
- [python/composio/types.py](python/composio/types.py)
- [python/composio/utils/pydantic.py](python/composio/utils/pydantic.py)
- [python/examples/auth_configs.py](python/examples/auth_configs.py)
- [python/examples/connected_accounts.py](python/examples/connected_accounts.py)
- [python/examples/fastapi_app.py](python/examples/fastapi_app.py)
- [python/tests/test_auth_configs.py](python/tests/test_auth_configs.py)
- [python/tests/test_type_inference.py](python/tests/test_type_inference.py)

</details>



This page defines the fundamental concepts of **Tools** and **Toolkits** within the Composio platform: their architecture, data structures, catalog organization of over 1000+ integrations, schema validation models, and meta-tool discovery mechanisms via `COMPOSIO_SEARCH_TOOLS`.

For details on user authentication flows, see [Authentication & Connected Accounts](#2.2). For user-scoped session routing, see [Sessions & Tool Router](#2.3). For registering custom tool configurations, see [Custom Tools, Local Tools & Modifiers](#2.8).

---

## What is a Tool?

A **Tool** represents an individual executable operation exposed to AI agents. Every tool maps to a discrete action on an external third-party API (e.g., sending an email, creating a pull request, or fetching a calendar item).

### Tool Structure and Schema

The internal schema representation of a tool is defined by `ToolSchema` [ts/packages/core/src/types/tool.types.ts:110-127]() and exposed via the platform OpenAPI specification [docs/public/openapi.json:230-241]().

Title: "ToolEntityArchitecture"
```mermaid
graph TB
    ToolSchema["\"ToolSchema\""] --> Slug["\"slug: string\""]
    ToolSchema --> Name["\"name: string\""]
    ToolSchema --> Description["\"description: string\""]
    ToolSchema --> Toolkit["\"toolkit: ToolkitSchema\""]
    ToolSchema --> Input["\"inputParameters: ParametersSchema\""]
    ToolSchema --> Output["\"outputParameters: ParametersSchema\""]
    ToolSchema --> Version["\"version: string\""]
    ToolSchema --> Auth["\"isNoAuth: boolean\""]
    ToolSchema --> Scopes["\"scopes: string[]\""]
```
Sources: [ts/packages/core/src/types/tool.types.ts:110-127](), [docs/public/openapi.json:230-241]()

### Core Tool Properties

| Property | Type | Description |
|----------|------|-------------|
| `slug` | `string` | Unique identifier in `TOOLKIT_ACTION_TARGET` format (e.g., `GMAIL_SEND_EMAIL`) [docs/public/data/toolkits.json:19]() |
| `name` | `string` | Human-readable display name for the action [docs/public/data/toolkits.json:20]() |
| `description` | `string` | Detailed contextual description utilized by LLM function calling [docs/public/data/toolkits.json:21]() |
| `toolkit` | `object` | Parent toolkit metadata reference [ts/packages/core/src/types/tool.types.ts:11-15]() |
| `inputParameters` | `object` | JSON Schema specifying required and optional arguments [ts/packages/core/src/types/tool.types.ts:89-102]() |
| `outputParameters`| `object` | JSON Schema defining expected execution response structures |
| `version` | `string` | Toolkit-version tag (e.g., `20261103_00`) [docs/public/data/toolkits.json:16]() |
| `isNoAuth` | `boolean` | Flag indicating whether the tool executes without user authentication |
| `scopes` | `string[]` | Required OAuth permission scopes [ts/packages/core/src/types/tool.types.ts:125]() |

Sources: [ts/packages/core/src/types/tool.types.ts:110-127](), [docs/public/data/toolkits.json:16-22]()

---

## What is a Toolkit?

A **Toolkit** is a cohesive aggregation of tools bound to a single third-party provider or integration service [python/composio/core/models/toolkits.py:33-39](). 

### Toolkit Management (`Toolkits` Class)

In the Python SDK, toolkits are managed via the `Toolkits` resource class (`python/composio/core/models/toolkits.py`), which interfaces with the backend REST endpoints to retrieve catalog listings, version changelogs, and scoped permissions.

Title: "ToolkitManagementArchitecture"
```mermaid
classDiagram
    class Toolkits {
        +ConnectedAccounts connected_accounts
        +list(category, cursor, limit, sort_by, managed_by)
        +get(slug, query)
        +get_many(slugs)
        +changelog()
        +recommend_scopes(toolkit_slug, tools, auth_scheme)
        +list_grant_contexts(toolkit_slug)
    }
    class HttpClient {
        +toolkits.list()
        +toolkits.retrieve()
        +toolkits.retrieve_multi()
    }
    Toolkits --> HttpClient : uses
```
Sources: [python/composio/core/models/toolkits.py:33-180]()

---

## The Composio Catalog

Composio maintains an expansive ecosystem of over **1000+ integrations** cataloged across multiple vertical categories. This data is published via `toolkits.json` and `toolkits-list.json`.

### Representative Integration Catalog

| Toolkit Slug | Name | Category | Tool Count | Trigger Count |
|--------------|------|----------|------------|---------------|
| `github` | GitHub | developer tools | 899 | 46 |
| `slack` | Slack | team chat | 171 | 9 |
| `gmail` | Gmail | email | 63 | 2 |
| `notion` | Notion | notes | 60 | 8 |
| `outlook` | Outlook | email | 331 | 5 |

Sources: [docs/public/data/toolkits-list.json:1-73]()

---

## Tool Schemas: Input and Output Parameters

Tool inputs and outputs are strictly typed via **JSON Schema** (`ParametersSchema`) [ts/packages/core/src/types/tool.types.ts:89-102](). 

### Special Schema Annotations
- `file_uploadable`: Dictates that a property accepts a file path or stream reference, which the SDK automatically stages via remote storage [ts/packages/core/src/models/Tools.ts:177-182]().
- `file_downloadable`: Indicates that the returned payload contains a temporary downloadable file artifact URI [ts/packages/core/src/types/tool.types.ts:44]().

Sources: [ts/packages/core/src/types/tool.types.ts:31-102](), [ts/packages/core/src/models/Tools.ts:177-182]()

---

## Tool Discovery via Meta Tools (`COMPOSIO_SEARCH_TOOLS`)

To prevent LLM context-window exhaustion when dealing with thousands of tools, Composio utilizes **Meta Tools**. Instead of injecting all tool definitions into every prompt, agents are initialized with high-level discovery tools.

### Meta-Tool Discovery Flow

Title: "NaturalLanguageToToolDiscovery"
```mermaid
sequenceDiagram
    participant User as "\"User\""
    participant Agent as "\"LLMAgent\""
    participant SearchTool as "\"COMPOSIO_SEARCH_TOOLS\""
    participant SchemaTool as "\"COMPOSIO_GET_TOOL_SCHEMAS\""
    participant RouterSession as "\"ToolRouterSession\""

    User->>Agent: "Create a Gmail draft and notify Slack"
    Agent->>SearchTool: call(query="send email on gmail and post slack message")
    SearchTool->>RouterSession: queryCatalog()
    RouterSession-->>SearchTool: returns [GMAIL_CREATE_EMAIL_DRAFT, SLACK_SEND_MESSAGE], connectionStatus
    SearchTool-->>Agent: return matching slugs and active statuses
    Agent->>SchemaTool: call(tool_slugs=["GMAIL_CREATE_EMAIL_DRAFT", "SLACK_SEND_MESSAGE"])
    SchemaTool-->>Agent: returns inputParameters schemas
    Agent->>RouterSession: executeTool(slug, arguments)
```
Sources: [docs/public/data/meta-tools.json:3-122](), [docs/scripts/generate-meta-tools.ts:81-117]()

### Key Meta Tools Provided in Sessions

1. `COMPOSIO_SEARCH_TOOLS`: Searches the integration catalog based on natural language queries and returns matching tool slugs alongside connected account status [docs/public/data/meta-tools.json:3-122]().
2. `COMPOSIO_GET_TOOL_SCHEMAS`: Retrieves input and output JSON schemas for explicit tool slugs [docs/public/data/meta-tools.json:3-62]().
3. `COMPOSIO_MANAGE_CONNECTIONS`: Provisions or verifies user-authenticated integration connections at runtime [docs/public/data/meta-tools.json:157-165]().

Sources: [docs/public/data/meta-tools.json:3-165](), [docs/scripts/generate-meta-tools.ts:81-117]()

---

# Page: Authentication & Connected Accounts

# Authentication & Connected Accounts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/sdk-rate-limit-handling.md](.changeset/sdk-rate-limit-handling.md)
- [docs/components/white-label-flow.tsx](docs/components/white-label-flow.tsx)
- [docs/content/changelog/10-15-26-connect-link-languages.mdx](docs/content/changelog/10-15-26-connect-link-languages.mdx)
- [docs/content/docs/auth-configuration/custom-auth-configs.mdx](docs/content/docs/auth-configuration/custom-auth-configs.mdx)
- [docs/content/docs/auth-configuration/white-labeling.mdx](docs/content/docs/auth-configuration/white-labeling.mdx)
- [docs/content/docs/authentication/programmatic-auth-configs.mdx](docs/content/docs/authentication/programmatic-auth-configs.mdx)
- [docs/content/docs/authentication/white-labeling-authentication.mdx](docs/content/docs/authentication/white-labeling-authentication.mdx)
- [docs/content/docs/consumer-agents.mdx](docs/content/docs/consumer-agents.mdx)
- [docs/content/docs/tools-direct/authenticating-tools.mdx](docs/content/docs/tools-direct/authenticating-tools.mdx)
- [docs/content/docs/using-composio-skill.mdx](docs/content/docs/using-composio-skill.mdx)
- [docs/kb/articles/platform-google-oauth.md](docs/kb/articles/platform-google-oauth.md)
- [docs/public/images/auth-screen-theme-editor.png](docs/public/images/auth-screen-theme-editor.png)
- [python/composio/core/models/connected_accounts.py](python/composio/core/models/connected_accounts.py)
- [python/tests/test_connected_accounts.py](python/tests/test_connected_accounts.py)
- [ts/packages/core/src/errors/ConnectedAccountsErrors.ts](ts/packages/core/src/errors/ConnectedAccountsErrors.ts)
- [ts/packages/core/src/errors/ToolErrors.ts](ts/packages/core/src/errors/ToolErrors.ts)
- [ts/packages/core/src/models/AuthConfigs.ts](ts/packages/core/src/models/AuthConfigs.ts)
- [ts/packages/core/src/models/AuthScheme.ts](ts/packages/core/src/models/AuthScheme.ts)
- [ts/packages/core/src/models/ConnectedAccounts.ts](ts/packages/core/src/models/ConnectedAccounts.ts)
- [ts/packages/core/src/models/ConnectionRequest.ts](ts/packages/core/src/models/ConnectionRequest.ts)
- [ts/packages/core/src/types/authConfigs.types.ts](ts/packages/core/src/types/authConfigs.types.ts)
- [ts/packages/core/src/types/connectedAccountAuthStates.types.ts](ts/packages/core/src/types/connectedAccountAuthStates.types.ts)
- [ts/packages/core/src/types/connectedAccounts.types.ts](ts/packages/core/src/types/connectedAccounts.types.ts)
- [ts/packages/core/src/utils/rateLimit.ts](ts/packages/core/src/utils/rateLimit.ts)
- [ts/packages/core/src/utils/transformers/authConfigs.ts](ts/packages/core/src/utils/transformers/authConfigs.ts)
- [ts/packages/core/src/utils/transformers/connectedAccounts.ts](ts/packages/core/src/utils/transformers/connectedAccounts.ts)
- [ts/packages/core/test/AuthConfigs/AuthScheme.test.ts](ts/packages/core/test/AuthConfigs/AuthScheme.test.ts)
- [ts/packages/core/test/AuthConfigs/authConfigs.test.ts](ts/packages/core/test/AuthConfigs/authConfigs.test.ts)
- [ts/packages/core/test/connectedAccounts/connectedAccounts.test.ts](ts/packages/core/test/connectedAccounts/connectedAccounts.test.ts)
- [ts/packages/core/test/connectedAccounts/connectionRequest.test.ts](ts/packages/core/test/connectedAccounts/connectionRequest.test.ts)
- [ts/packages/core/test/tools/executeSchemaCache.test.ts](ts/packages/core/test/tools/executeSchemaCache.test.ts)
- [ts/packages/core/test/utils/mocks/data.mock.ts](ts/packages/core/test/utils/mocks/data.mock.ts)

</details>



This page documents the authentication system that enables users to securely connect their accounts to external services. It covers auth configs (authentication blueprints), connected accounts (credential storage), Connect Links (OAuth flow initiation), and the relationship between these components.

For information about how sessions use authenticated connections, see [Sessions & Tool Router](#2.3).

## Authentication Architecture

Composio's authentication system separates configuration from credentials. **Auth configs** define how authentication works for a toolkit across all users (OAuth app credentials, scopes, auth method) [docs/content/docs/tools-direct/authenticating-tools.mdx:13-20](). **Connected accounts** store individual user credentials (OAuth tokens, API keys) and link them to a user ID.

### Relationship: Users, Auth Configs, and Connected Accounts

```mermaid
graph TB
    subgraph "Auth Config Layer"
        AC1["AuthConfig<br/>id: ac_gmail_oauth2<br/>toolkit: gmail<br/>scheme: OAUTH2<br/>scopes: [gmail.readonly, gmail.send]"]
        AC2["AuthConfig<br/>id: ac_github_oauth2<br/>toolkit: github<br/>scheme: OAUTH2<br/>scopes: [repo, user]"]
    end
    
    subgraph "User: user_alice"
        CA1["ConnectedAccount<br/>id: ca_1a2b3c<br/>auth_config_id: ac_gmail_oauth2<br/>status: ACTIVE<br/>credentials: {access_token, refresh_token}"]
        CA2["ConnectedAccount<br/>id: ca_4d5e6f<br/>auth_config_id: ac_gmail_oauth2<br/>status: ACTIVE<br/>credentials: {access_token, refresh_token}"]
    end
    
    subgraph "User: user_bob"
        CA3["ConnectedAccount<br/>id: ca_7g8h9i<br/>auth_config_id: ac_github_oauth2<br/>status: ACTIVE<br/>credentials: {access_token, refresh_token}"]
    end
    
    AC1 --> CA1
    AC1 --> CA2
    AC2 --> CA3
    
    CA1 -.- L1["Work Gmail"]
    CA2 -.- L2["Personal Gmail"]
    CA3 -.- L3["GitHub"]
```

**Sources:** [docs/content/docs/tools-direct/authenticating-tools.mdx:12-19](), [ts/packages/core/src/types/connectedAccounts.types.ts:140-170]()

## Auth Configs

An auth config is a blueprint that defines authentication parameters for a toolkit. It specifies:

- **Authentication scheme**: OAuth2, OAuth1, API key, Basic Auth, Bearer Token, etc. [ts/packages/core/src/types/connectedAccountAuthStates.types.ts:15-18]()
- **OAuth credentials**: Client ID and secret (Composio-managed or custom). [docs/content/docs/auth-configuration/custom-auth-configs.mdx:13-24]()
- **Scopes**: Permissions requested from the user. [docs/content/docs/tools-direct/authenticating-tools.mdx:43-48]()

### Managed vs. Custom Auth Configs

| Type | Managed (Default) | Custom (Bring Your Own) |
|------|-------------------|-------------------------|
| **Branding** | "Composio wants access" | Your App Name |
| **Setup** | Zero configuration | Client ID/Secret required |
| **Use Case** | Prototyping, testing | Production, white-labeling |
| **Rate Limits** | Shared quota | Dedicated quota |

**Sources:** [docs/content/docs/auth-configuration/custom-auth-configs.mdx:13-24](), [docs/content/docs/authentication/white-labeling-authentication.mdx:9-15]()

## Connected Accounts

### ConnectedAccounts API

The `ConnectedAccounts` class (exposed via `composio.connectedAccounts` in TypeScript [`ts/packages/core/src/models/ConnectedAccounts.ts:80-86]() and `composio.connected_accounts` in Python) manages the lifecycle of user credentials.

| Method | Description |
|--------|-------------|
| `initiate()` | Start a connection flow (OAuth redirect or interactive). [docs/content/docs/auth-configuration/custom-auth-configs.mdx:111-114]() |
| `link()` | Directly link credentials for non-interactive schemes or hosted Connect Link generation. [docs/content/docs/authentication/white-labeling-authentication.mdx:24-29]() |
| `list()` | Filter connections by user ID, toolkit, or status. [ts/packages/core/src/models/ConnectedAccounts.ts:112-115]() |
| `waitForConnection()` | Poll connection request status until active or terminal. [python/composio/core/models/connected_accounts.py:104-121]() |

**Sources:** [ts/packages/core/src/models/ConnectedAccounts.ts:80-144](), [python/composio/core/models/connected_accounts.py:75-121]()

### Connection Statuses

The `ConnectionStatuses` enum defines the state of a connected account:
- `INITIALIZING`: OAuth flow started.
- `INITIATED`: Redirect URL generated.
- `ACTIVE`: Valid credentials present and usable.
- `FAILED`: Authentication error.
- `EXPIRED`: Tokens no longer valid.
- `INACTIVE`: Manually disabled.
- `REVOKED`: Connection revoked.

**Sources:** [ts/packages/core/src/types/connectedAccounts.types.ts:8-16](), [ts/packages/core/src/types/connectedAccountAuthStates.types.ts:4-12]()

## Connect Links and OAuth Flow

### OAuth Initiation Flow

```mermaid
sequenceDiagram
    participant App as Client Application
    participant SDK as Composio SDK
    participant API as Composio Backend
    participant User as End User
    participant Provider as Tool Provider (e.g. Google)
    
    App->>SDK: initiate(userId, authConfigId)
    SDK->>API: POST /api/v3.1/connected_accounts
    API-->>SDK: {id, status: "INITIATED", redirect_url: "..."}
    SDK-->>App: ConnectionRequest object
    App->>User: Redirect to redirect_url (Connect Link)
    User->>Provider: Authorize Application
    Provider-->>API: Callback with Auth Code
    API->>API: Exchange Code for Token & set status: "ACTIVE"
    App->>SDK: wait_for_connection(connectionId)
    SDK->>API: Poll GET /api/v3.1/connected_accounts/{id}
    API-->>SDK: status: "ACTIVE"
    SDK-->>App: Success
```

**Sources:** [docs/content/docs/tools-direct/authenticating-tools.mdx:107-139](), [ts/packages/core/src/types/connectedAccountAuthStates.types.ts:90-98]()

### White-labeling Connect Links
You can remove Composio branding by:
1. Customizing Logo and App Title in Project Settings. [docs/content/docs/authentication/white-labeling-authentication.mdx:74-80]()
2. Setting up your own OAuth app in the provider's developer portal. [docs/content/docs/auth-configuration/custom-auth-configs.mdx:57-74]()
3. Proxying the redirect through your own domain. [docs/content/docs/authentication/white-labeling-authentication.mdx:35-39]()

**Sources:** [docs/content/docs/authentication/white-labeling-authentication.mdx:68-115]()

## Authentication Schemes

### AuthScheme Helpers
The `AuthScheme` class (TS) [ts/packages/core/src/models/AuthScheme.ts:8-206]() or `AuthScheme` module (Python) [python/composio/core/models/connected_accounts.py:164-186]() provides static methods to format credentials for the `initiate` or `link` methods.

```mermaid
graph LR
    subgraph "AuthScheme Helpers"
        O2["AuthScheme.OAuth2()"]
        AK["AuthScheme.APIKey()"]
        BT["AuthScheme.BearerToken()"]
        BA["AuthScheme.Basic()"]
    end
    
    O2 -->|val| CR["ConnectionData"]
    AK -->|val| CR
    BT -->|val| CR
    BA -->|val| CR
    
    CR --> Link["SDK.link() / SDK.initiate()"]
```

**Implementation Details:**
- `OAuth2`: Can be used for token import (status `ACTIVE`) or redirect flow (status `INITIALIZING`). [ts/packages/core/src/models/AuthScheme.ts:17-47]()
- `APIKey`: Automatically sets status to `ACTIVE`. [ts/packages/core/src/models/AuthScheme.ts:84-94]()
- `BearerToken`: Used for bringing existing OAuth access tokens into Composio. [ts/packages/core/src/models/AuthScheme.ts:118-126]()
- `Basic`: Encapsulates username and password. [ts/packages/core/src/models/AuthScheme.ts:101-111]()

**Sources:** [ts/packages/core/src/models/AuthScheme.ts:8-206](), [python/composio/core/models/connected_accounts.py:164-186]()

## Credential Management

### Importing and Updating Connections
If your application already manages user tokens, you can pass them via `AuthScheme` helpers or PATCH them into Composio using the `connectedAccounts` update routines. This is useful for token rotation where the client handles the refresh logic.

**Sources:** [ts/packages/core/src/models/ConnectedAccounts.ts:80-144](), [python/composio/core/models/connected_accounts.py:75-186]()

Sources: [python/composio/core/models/connected_accounts.py:1-186](), [ts/packages/core/src/models/ConnectedAccounts.ts:1-144](), [ts/packages/core/src/types/connectedAccounts.types.ts:1-190](), [docs/content/docs/authentication/white-labeling-authentication.mdx:1-66](), [docs/content/docs/tools-direct/authenticating-tools.mdx:1-139](), [docs/content/docs/auth-configuration/custom-auth-configs.mdx:1-155](), [ts/packages/core/src/models/AuthScheme.ts:1-206]()

---

# Page: Sessions & Tool Router

# Sessions & Tool Router

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/changelog/05-07-26-toolrouter-preload-direct-tools.mdx](docs/content/changelog/05-07-26-toolrouter-preload-direct-tools.mdx)
- [docs/content/docs/configuring-sessions.mdx](docs/content/docs/configuring-sessions.mdx)
- [docs/content/docs/governance/approvals.mdx](docs/content/docs/governance/approvals.mdx)
- [docs/content/docs/governance/meta.json](docs/content/docs/governance/meta.json)
- [docs/content/docs/governance/tool-hints.mdx](docs/content/docs/governance/tool-hints.mdx)
- [docs/content/docs/meta.json](docs/content/docs/meta.json)
- [docs/content/docs/production-readiness.mdx](docs/content/docs/production-readiness.mdx)
- [docs/content/docs/sessions-vs-direct-execution.mdx](docs/content/docs/sessions-vs-direct-execution.mdx)
- [docs/lib/home-navigation.ts](docs/lib/home-navigation.ts)
- [docs/next.config.mjs](docs/next.config.mjs)
- [docs/tests/integration/redirects.test.ts](docs/tests/integration/redirects.test.ts)
- [docs/tests/static/navigation.test.ts](docs/tests/static/navigation.test.ts)
- [python/composio/core/models/custom_tool.py](python/composio/core/models/custom_tool.py)
- [python/composio/core/models/custom_tool_types.py](python/composio/core/models/custom_tool_types.py)
- [python/composio/core/models/session_context.py](python/composio/core/models/session_context.py)
- [python/composio/core/models/tool_router.py](python/composio/core/models/tool_router.py)
- [python/composio/core/models/tool_router_session.py](python/composio/core/models/tool_router_session.py)
- [python/docs/tool-router.md](python/docs/tool-router.md)
- [python/providers/anthropic/README.md](python/providers/anthropic/README.md)
- [python/providers/anthropic/anthropic_demo.py](python/providers/anthropic/anthropic_demo.py)
- [python/providers/anthropic/composio_anthropic/__init__.py](python/providers/anthropic/composio_anthropic/__init__.py)
- [python/providers/crewai/composio_crewai/__init__.py](python/providers/crewai/composio_crewai/__init__.py)
- [python/providers/crewai/crewai_demo.py](python/providers/crewai/crewai_demo.py)
- [python/providers/gemini/composio_gemini/__init__.py](python/providers/gemini/composio_gemini/__init__.py)
- [python/tests/test_custom_tools.py](python/tests/test_custom_tools.py)
- [python/tests/test_tool_router.py](python/tests/test_tool_router.py)
- [ts/docs/api/tool-router.md](ts/docs/api/tool-router.md)
- [ts/e2e-tests/runtimes/node/custom-tools/e2e.test.ts](ts/e2e-tests/runtimes/node/custom-tools/e2e.test.ts)
- [ts/e2e-tests/runtimes/node/custom-tools/fixtures/index.mjs](ts/e2e-tests/runtimes/node/custom-tools/fixtures/index.mjs)
- [ts/packages/core/src/experimental/index.ts](ts/packages/core/src/experimental/index.ts)
- [ts/packages/core/src/lib/toolRouterParams.ts](ts/packages/core/src/lib/toolRouterParams.ts)
- [ts/packages/core/src/models/CustomTool.ts](ts/packages/core/src/models/CustomTool.ts)
- [ts/packages/core/src/models/SessionContext.ts](ts/packages/core/src/models/SessionContext.ts)
- [ts/packages/core/src/models/ToolRouter.ts](ts/packages/core/src/models/ToolRouter.ts)
- [ts/packages/core/src/models/ToolRouterSession.ts](ts/packages/core/src/models/ToolRouterSession.ts)
- [ts/packages/core/src/types/customTool.types.ts](ts/packages/core/src/types/customTool.types.ts)
- [ts/packages/core/src/types/toolRouter.types.ts](ts/packages/core/src/types/toolRouter.types.ts)
- [ts/packages/core/src/utils/schemaPropertyKeys.ts](ts/packages/core/src/utils/schemaPropertyKeys.ts)
- [ts/packages/core/test/lib/toolRouterParams.test.ts](ts/packages/core/test/lib/toolRouterParams.test.ts)
- [ts/packages/core/test/models/customTool.test.ts](ts/packages/core/test/models/customTool.test.ts)
- [ts/packages/core/test/models/customToolRouting.test.ts](ts/packages/core/test/models/customToolRouting.test.ts)
- [ts/packages/core/test/models/toolRouter.test.ts](ts/packages/core/test/models/toolRouter.test.ts)
- [ts/packages/providers/anthropic/README.md](ts/packages/providers/anthropic/README.md)
- [ts/packages/providers/anthropic/src/index.ts](ts/packages/providers/anthropic/src/index.ts)
- [ts/packages/providers/anthropic/src/sanitize-keys.ts](ts/packages/providers/anthropic/src/sanitize-keys.ts)
- [ts/packages/providers/anthropic/test/sanitize-keys.test.ts](ts/packages/providers/anthropic/test/sanitize-keys.test.ts)

</details>



This page describes the technical architecture of user-scoped sessions and the Tool Router API in Composio. Sessions provide isolated execution contexts for tool discovery, user authorization, and execution routing, while the Tool Router backend manages session state, meta tools, and sandbox resources.

---

## Session Architecture

A **session** is a user-scoped configuration object that defines the context for tool execution. Each session receives a unique `session_id` and is instantiated via `ToolRouter.create()` in Python or `ToolRouter` in TypeScript [python/composio/core/models/tool_router.py:168-171](), [ts/packages/core/src/models/ToolRouter.ts:168-171](). 

Encapsulated session properties include:
- **`user_id`**: Scopes connections and credentials to a specific end-user [python/composio/core/models/tool_router_session.py:108]().
- **Toolkits & Tools**: Filter lists (`toolkits`, `tools`, `tags`) controlling tool discoverability [python/composio/core/models/tool_router.py:147-195]().
- **Auth Configs & Connected Accounts**: Overrides for authentication blueprints and pre-selected account bindings [python/composio/core/models/tool_router_session.py:112-113]().
- **Workbench/Sandbox**: Compute tier and proxy execution settings [python/composio/core/models/tool_router.py:133-143]().

**Natural Language to Code Space: Session Creation**

```mermaid
graph TD
    subgraph "Natural Language Space"
        User[""Create a session for user_123 with github toolkit""]
    end

    subgraph "Code Entity Space"
        TR_Create["ToolRouter.create()<br/>(python/composio/core/models/tool_router.py)"]
        Client_Post["HttpClient / ComposioClient<br/>(composio_client)"]
        API_Route["POST /api/v3.1/tool_router/session<br/>(Backend API)"]
        TRS_Obj["ToolRouterSession<br/>(ts/packages/core/src/models/ToolRouterSession.ts)"]
    end

    User --> TR_Create
    TR_Create --> Client_Post
    Client_Post --> API_Route
    API_Route --> TRS_Obj
```
Sources: [python/composio/core/models/tool_router.py:168-171](), [ts/packages/core/src/models/ToolRouter.ts:168-171](), [ts/packages/core/src/models/ToolRouterSession.ts:142-160]()

### Session Lifecycle & Persistence
Sessions persist on the backend and track configuration revisions via `config_version` [python/tests/test_tool_router.py:85](). Updating configuration fields via `session.update()` modifies session parameters in place and increments version metadata [docs/content/docs/configuring-sessions.mdx:54-57](). Sessions also expose hosted MCP endpoints via `session.mcp.url` and `session.mcp.headers` when initialized with MCP support [ts/packages/core/src/models/ToolRouterSession.ts:148]().

Sources: [ts/packages/core/src/models/ToolRouterSession.ts:98-101](), [python/composio/core/models/tool_router.py:180-192]()

---

## Tool Router API & Execution

The **Tool Router** handles execution dispatch, routing agentic meta tool calls (`COMPOSIO_SEARCH_TOOLS`, `COMPOSIO_MULTI_EXECUTE_TOOL`, `COMPOSIO_MANAGE_CONNECTIONS`) and tool executions to the correct execution target [python/composio/core/models/tool_router_session.py:91](), [ts/packages/core/src/models/ToolRouterSession.ts:101]().

### Execution Routing Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentCall[""Agent executes tool GMAIL_FETCH_EMAILS""]
    end

    subgraph "Code Entity Space"
        ExecWrapper["ToolRouterSession.execute()<br/>(python/composio/core/models/tool_router_session.py)"]
        CheckLocal{"Is Local Custom Tool?"}
        LocalExec["execute_custom_tool()<br/>(python/composio/core/models/custom_tool_execution.py)"]
        BackendExec["_tool_router_backend_execute()<br/>(composio_client)"]
    end

    AgentCall --> ExecWrapper
    ExecWrapper --> CheckLocal
    CheckLocal -- "Yes" --> LocalExec
    CheckLocal -- "No" --> BackendExec
```
Sources: [python/composio/core/models/tool_router_session.py:163-174](), [ts/packages/core/src/models/ToolRouterSession.ts:149-175]()

---

## Session Configuration

Sessions support granular configuration filters, presets, sandbox resource allocations, and multi-account mappings.

### Toolkit & Tool Filtering
Clients can restrict available tools using enable/disable lists, or tag filters [docs/content/docs/configuring-sessions.mdx:68-80](). Additionally, callers can mandate user approvals via `requireApproval` (`require_approval` in Python), causing `session.execute()` to raise `ComposioToolInputRequiredError` or `ToolInputRequiredError` when triggered [docs/content/docs/configuring-sessions.mdx:68-81]().

| Parameter | Type | Purpose |
| :--- | :--- | :--- |
| `userId` | `string` | Scopes session state to a specific user. |
| `toolkits` | `List[str] \| Object` | Enables, disables, or sets approval requirements for toolkits [python/composio/core/models/tool_router.py:147-183](). |
| `authConfigs` | `Dict[str, str]` | Maps toolkit slugs to custom auth configuration IDs. |
| `manageConnections` | `Object` | Configures connection management tools and callback behavior [ts/packages/core/src/types/toolRouter.types.ts:72-92](). |
| `sandbox` | `Object` | Configures sandbox enablement, auto-offload thresholds, and compute sizes [ts/packages/core/src/types/toolRouter.types.ts:48-69](). |

Sources: [docs/content/docs/configuring-sessions.mdx:68-80](), [ts/packages/core/src/types/toolRouter.types.ts:48-92](), [python/composio/core/models/tool_router.py:147-183]()

### Presets & Preloading
- **`SessionPreset.DIRECT_TOOLS`**: Skips dynamic tool search discovery and exposes all allowed tools directly to the agent runtime [ts/packages/core/src/types/toolRouter.types.ts:25-28]().
- **`preload`**: Preloads specific tool schemas into the initial tool collection payload to reduce discovery latency [python/composio/core/models/tool_router_session.py:99-102]().

Sources: [ts/packages/core/src/types/toolRouter.types.ts:25-28](), [python/composio/core/models/tool_router_session.py:99-102]()

### Sandbox & Compute Tiers
The session sandbox supports configurable compute tiers (`SandboxSize`) determining vCPU and RAM allocations [python/composio/core/models/tool_router.py:133-143](), [ts/packages/core/src/types/toolRouter.types.ts:33-46]():

| Tier | vCPU | RAM |
| :--- | :--- | :--- |
| `standard` | 1 | 1 GB |
| `medium` | 2 | 2 GB |
| `large` | 4 | 4 GB |
| `xlarge` | 8 | 8 GB |

Sources: [python/composio/core/models/tool_router.py:133-143](), [ts/packages/core/src/types/toolRouter.types.ts:33-46]()

### Multi-Account Management
Sessions support binding multiple connected accounts per toolkit using the `multiAccount` configuration object, enabling agents to operate across distinct accounts (e.g., separate GitHub personal and organization accounts) within a single session context [docs/content/docs/configuring-sessions.mdx:109-112](), [ts/packages/core/src/lib/toolRouterParams.ts:51-52]().

Sources: [docs/content/docs/configuring-sessions.mdx:109-112](), [ts/packages/core/src/lib/toolRouterParams.ts:51-52]()

---

## Isolated Execution Contexts & Custom Tools

Local custom tools and custom toolkits execute in-process utilizing `SessionContextImpl` (`SessionContext` in TypeScript) [python/composio/core/models/session_context.py:66-68](), [ts/packages/core/src/models/SessionContext.ts:84]().

### In-Process Execution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction[""Agent invokes local custom tool grep""]
    end

    subgraph "Code Entity Space"
        TRS_Exec["ToolRouterSession.execute()<br/>(python/composio/core/models/tool_router_session.py)"]
        CustomExec["execute_custom_tool()<br/>(python/composio/core/models/custom_tool_execution.py)"]
        CtxImpl["SessionContextImpl<br/>(python/composio/core/models/session_context.py)"]
    end

    UserAction --> TRS_Exec
    TRS_Exec --> CustomExec
    CustomExec --> CtxImpl
```
Sources: [python/composio/core/models/tool_router_session.py:45-49](), [python/composio/core/models/session_context.py:66-68]()

Through `SessionContext`, local tools can:
- Execute `proxy_execute` requests to authenticated external APIs using session-scoped credentials [python/tests/test_custom_tools.py:140-142]().
- Invoke sibling tools within the same session context for composite workflows [python/tests/test_custom_tools.py:137-138]().

Sources: [python/composio/core/models/tool_router_session.py:66-69](), [python/composio/core/models/session_context.py:66-68](), [python/tests/test_custom_tools.py:134-142]()

---

# Page: Triggers & Webhooks

# Triggers & Webhooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/figure.tsx](docs/components/figure.tsx)
- [docs/components/video.tsx](docs/components/video.tsx)
- [docs/content/changelog/02-06-26-webhook-subscriptions-api.mdx](docs/content/changelog/02-06-26-webhook-subscriptions-api.mdx)
- [docs/content/docs/setting-up-triggers/creating-triggers.mdx](docs/content/docs/setting-up-triggers/creating-triggers.mdx)
- [docs/content/docs/setting-up-triggers/managing-triggers.mdx](docs/content/docs/setting-up-triggers/managing-triggers.mdx)
- [docs/content/docs/setting-up-triggers/meta.json](docs/content/docs/setting-up-triggers/meta.json)
- [docs/content/docs/setting-up-triggers/subscribing-to-events.mdx](docs/content/docs/setting-up-triggers/subscribing-to-events.mdx)
- [docs/content/docs/setting-up-triggers/troubleshooting.mdx](docs/content/docs/setting-up-triggers/troubleshooting.mdx)
- [docs/content/docs/triggers.mdx](docs/content/docs/triggers.mdx)
- [docs/public/images/trigger-enable-disable.png](docs/public/images/trigger-enable-disable.png)
- [docs/public/images/triggers-flow-dark.svg](docs/public/images/triggers-flow-dark.svg)
- [docs/public/images/triggers-flow.svg](docs/public/images/triggers-flow.svg)
- [python/composio/core/models/triggers.py](python/composio/core/models/triggers.py)
- [python/tests/test_triggers.py](python/tests/test_triggers.py)
- [ts/docs/api/triggers.md](ts/docs/api/triggers.md)
- [ts/packages/core/src/models/Triggers.ts](ts/packages/core/src/models/Triggers.ts)
- [ts/packages/core/src/services/pusher/Pusher.ts](ts/packages/core/src/services/pusher/Pusher.ts)
- [ts/packages/core/src/types/pusher.types.ts](ts/packages/core/src/types/pusher.types.ts)
- [ts/packages/core/src/types/triggers.types.ts](ts/packages/core/src/types/triggers.types.ts)
- [ts/packages/core/src/utils/userCallback.ts](ts/packages/core/src/utils/userCallback.ts)
- [ts/packages/core/test/models/triggers.test.ts](ts/packages/core/test/models/triggers.test.ts)
- [ts/packages/core/test/models/verifyWebhook.test.ts](ts/packages/core/test/models/verifyWebhook.test.ts)
- [ts/packages/core/test/services/pusher.test.ts](ts/packages/core/test/services/pusher.test.ts)

</details>



This document describes Composio's trigger system for subscribing to external events from integrated applications and automatically initiating workflows in response. Triggers enable real-time, event-driven agent behavior by listening to changes in external services like Slack, GitHub, Gmail, and 1000+ other toolkits.

**Scope**: This page covers trigger creation, event delivery mechanisms (webhooks and SDK subscriptions), payload handling, signature verification, and integration patterns. For managing authentication required by triggers, see [Authentication & Connected Accounts](#2.2).

Sources: [docs/content/docs/triggers.mdx:7-8]()

## Overview

Triggers in Composio transform external application events into actionable signals for your AI agents. When a user receives a new Slack message, a GitHub commit is pushed, or a Notion page is updated, triggers capture these events and deliver them to your application in real-time.

**Key capabilities:**
- **1000+ event types** across integrated toolkits [docs/content/docs/triggers.mdx:7-7]().
- **Real-time Delivery**: Webhook push for services like Slack, Asana, and Notion [docs/content/docs/triggers.mdx:19-21]().
- **Scheduled Polling**: Automatic polling (15-minute minimum for managed auth) for services like Gmail and Google Calendar [docs/content/docs/triggers.mdx:19-22]().
- **User-scoped triggers**: Each trigger instance is bound to a specific user's connected account [docs/content/docs/triggers.mdx:32-34]().
- **V3 Payload Architecture**: Modern envelope format separating metadata from event data [docs/content/docs/setting-up-triggers/subscribing-to-events.mdx:129-150]().

Sources: [docs/content/docs/triggers.mdx:7-24](), [docs/content/docs/setting-up-triggers/subscribing-to-events.mdx:129-150]()

## Trigger Architecture

The trigger system bridges external events to the code space via the `Triggers` class and `WebhookSubscription` API.

Title: "Trigger Architecture and Data Flow"
```mermaid
graph TD
    subgraph "External Service Space"
        ExtService["External Service (Slack/GitHub)"]
    end

    subgraph "Composio Platform"
        Ingress["Webhook Ingress URL<br/>/api/v3.1/webhook_ingress/..."]
        TriggerEngine["Trigger Engine"]
        ManagedAuth["Composio Managed Auth"]
    end

    subgraph "Code Entity Space"
        TriggersClass["class Triggers (Triggers.ts / triggers.py)"]
        WebhookHandler["Your App Handler (POST /webhook)"]
        SDKSub["SDK .subscribe() (WebSocket/Pusher)"]
    end

    ExtService -->|Webhooks/Polling| Ingress
    Ingress -->|Signature Check| TriggerEngine
    TriggerEngine -->|Fan-out| WebhookHandler
    TriggerEngine -->|Pusher Event| SDKSub
    
    TriggersClass -->|.create()| TriggerEngine
    TriggersClass -->|.verifyWebhook()| WebhookHandler
```
Sources: [docs/content/docs/triggers.mdx:7-24](), [docs/content/docs/setting-up-triggers/creating-triggers.mdx:24-93](), [ts/packages/core/src/models/Triggers.ts:152-184](), [python/composio/core/models/triggers.py:210-213]()

## Trigger Configuration

### Trigger Types vs. Instances
- **Trigger Type**: A template defining what event to listen for (e.g., `GITHUB_COMMIT_EVENT`) and its required config (e.g., `owner`, `repo`) [docs/content/docs/triggers.mdx:30-32]().
- **Trigger Instance**: A specific activation of a type, scoped to a `userId` and `connectedAccountId` [docs/content/docs/triggers.mdx:34-34]().

### Inspecting and Creating Triggers
Before setting up a trigger, inspect its schema config using `composio.triggers.getType()` (Python/TypeScript) or the API [docs/content/docs/setting-up-triggers/creating-triggers.mdx:21-46](). Then create a trigger instance via `composio.triggers.create()` [docs/content/docs/setting-up-triggers/creating-triggers.mdx:62-83]().

Sources: [docs/content/docs/triggers.mdx:30-35](), [docs/content/docs/setting-up-triggers/creating-triggers.mdx:11-93]()

## Implementation: Receiving Events

Composio supports two primary ways to consume events: Webhook Subscriptions (Production) and SDK Subscriptions (Local/Development).

### 1. Webhook Subscriptions (V3)
This is the recommended production path. You create a subscription once per project to point Composio to your application's endpoint using `setWebhookSubscription` [docs/content/docs/setting-up-triggers/subscribing-to-events.mdx:123-152]().

**Key Event Types:**
- `composio.trigger.message`: Standard event data from integrations [docs/content/changelog/02-06-26-webhook-subscriptions-api.mdx:167-167]().
- `composio.connected_account.expired`: Notification when OAuth tokens cannot be automatically refreshed [docs/content/changelog/02-06-26-webhook-subscriptions-api.mdx:80-82]().

**Payload Structure (V3):**
The V3 payload separates the envelope from the specific event data [docs/content/docs/setting-up-triggers/subscribing-to-events.mdx:129-150]().
```json
{
  "id": "msg_abc123",
  "type": "composio.trigger.message",
  "metadata": {
    "trigger_slug": "GITHUB_COMMIT_EVENT",
    "connected_account_id": "ca_def456",
    "user_id": "user-id-123435"
  },
  "data": { "commit_sha": "a1b2c3d", "message": "fix: logic" },
  "timestamp": "2026-01-15T10:30:00Z"
}
```
Sources: [docs/content/docs/setting-up-triggers/subscribing-to-events.mdx:121-165](), [docs/content/changelog/02-06-26-webhook-subscriptions-api.mdx:80-142]()

### 2. SDK Subscriptions (Real-time)
Uses WebSockets (via Pusher) to stream events directly to the SDK process without requiring public webhook URLs [docs/content/docs/setting-up-triggers/subscribing-to-events.mdx:13-18]().

**Python & TypeScript Implementation:**
[python/composio/core/models/triggers.py:21-23]() and [ts/packages/core/src/models/Triggers.ts:41-41]() utilize `Pusher` and `PusherService` for this functionality.
```python
subscription = composio.triggers.subscribe()
@subscription.handle(trigger_id="your_trigger_id")
def handle_event(data):
    print(f"Event received: {data}")
subscription.wait_forever()
```
Sources: [docs/content/docs/setting-up-triggers/subscribing-to-events.mdx:21-52](), [python/composio/core/models/triggers.py:21-24](), [ts/packages/core/src/models/Triggers.ts:41-41]()

## Security & Signature Verification

All webhooks include an HMAC signature in the `webhook-signature` header (along with `webhook-id` and `webhook-timestamp`) to ensure authenticity [docs/content/changelog/02-06-26-webhook-subscriptions-api.mdx:39-39]().

### Verification Implementation
The SDK provides utility methods and cryptographic checks (`hmacSha256Base64`, `timingSafeEqual`) [ts/packages/core/src/models/Triggers.ts:57-57]() to validate payloads against project webhook secrets.

Sources: [docs/content/changelog/02-06-26-webhook-subscriptions-api.mdx:39-40](), [ts/packages/core/src/models/Triggers.ts:57-57]()

## Technical Reference

### Key Classes & Methods

| Class | Language | Purpose | Key Methods |
|-------|----------|---------|-------------|
| `Triggers` | TS | Main trigger interface | `create()`, `listActive()`, `getType()`, `verifyWebhook()`, `subscribe()`, `setWebhookSubscription()` [ts/packages/core/src/models/Triggers.ts:152-184]() |
| `Triggers` | Py | Main trigger interface | `create()`, `get_type()`, `verify_webhook()`, `subscribe()`, `set_webhook_subscription()` [python/composio/core/models/triggers.py:210-213]() |
| `PusherService` | TS | Real-time event streaming over WebSockets | `subscribe()`, `unsubscribe()` [ts/packages/core/src/services/pusher/Pusher.ts]() |

### Data Models
The system relies on strong validation schemas and types defined in core modules:
- **TS Trigger Types & Schemas**: `ts/packages/core/src/types/triggers.types.ts:10-130]()`
- **Py Trigger Models & Webhook Payloads**: `python/composio/core/models/triggers.py:110-197]()`

Sources: [ts/packages/core/src/models/Triggers.ts:152-184](), [ts/packages/core/src/types/triggers.types.ts:10-130](), [python/composio/core/models/triggers.py:110-197]()

---

# Page: Providers & Framework Integration

# Providers & Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-guidance/context/fumadocs.md](docs/agent-guidance/context/fumadocs.md)
- [docs/agent-guidance/context/markdown-components.md](docs/agent-guidance/context/markdown-components.md)
- [docs/components/provider-list.tsx](docs/components/provider-list.tsx)
- [docs/content/docs/extending-sessions/meta.json](docs/content/docs/extending-sessions/meta.json)
- [docs/content/docs/providers/anthropic.mdx](docs/content/docs/providers/anthropic.mdx)
- [docs/content/docs/providers/crewai.mdx](docs/content/docs/providers/crewai.mdx)
- [docs/content/docs/providers/custom-providers/index.mdx](docs/content/docs/providers/custom-providers/index.mdx)
- [docs/content/docs/providers/custom-providers/python.mdx](docs/content/docs/providers/custom-providers/python.mdx)
- [docs/content/docs/providers/custom-providers/typescript.mdx](docs/content/docs/providers/custom-providers/typescript.mdx)
- [docs/content/docs/providers/google.mdx](docs/content/docs/providers/google.mdx)
- [docs/content/docs/providers/index.mdx](docs/content/docs/providers/index.mdx)
- [docs/content/docs/providers/langchain.mdx](docs/content/docs/providers/langchain.mdx)
- [docs/content/docs/providers/llamaindex.mdx](docs/content/docs/providers/llamaindex.mdx)
- [docs/content/docs/providers/mastra.mdx](docs/content/docs/providers/mastra.mdx)
- [docs/content/docs/providers/meta.json](docs/content/docs/providers/meta.json)
- [docs/content/docs/providers/openai.mdx](docs/content/docs/providers/openai.mdx)
- [docs/content/docs/providers/vercel.mdx](docs/content/docs/providers/vercel.mdx)
- [docs/content/docs/sessions-via-mcp.mdx](docs/content/docs/sessions-via-mcp.mdx)
- [docs/lib/providers.ts](docs/lib/providers.ts)
- [docs/superpowers/plans/2026-07-29-custom-mcp-lifecycle-doc-flow.md](docs/superpowers/plans/2026-07-29-custom-mcp-lifecycle-doc-flow.md)
- [docs/superpowers/specs/2026-07-29-custom-mcp-lifecycle-doc-flow-design.md](docs/superpowers/specs/2026-07-29-custom-mcp-lifecycle-doc-flow-design.md)
- [docs/tests/integration/providers.test.ts](docs/tests/integration/providers.test.ts)
- [docs/tests/static/providers.test.ts](docs/tests/static/providers.test.ts)
- [python/composio/core/provider/_openai.py](python/composio/core/provider/_openai.py)
- [ts/packages/core/src/provider/BaseProvider.ts](ts/packages/core/src/provider/BaseProvider.ts)
- [ts/packages/core/src/provider/OpenAIProvider.ts](ts/packages/core/src/provider/OpenAIProvider.ts)
- [ts/packages/core/test/provider/openai-provider.test.ts](ts/packages/core/test/provider/openai-provider.test.ts)
- [ts/packages/providers/anthropic/test/anthropic.test.ts](ts/packages/providers/anthropic/test/anthropic.test.ts)
- [ts/packages/providers/cloudflare/src/index.ts](ts/packages/providers/cloudflare/src/index.ts)
- [ts/packages/providers/cloudflare/test/cloudflare.test.ts](ts/packages/providers/cloudflare/test/cloudflare.test.ts)
- [ts/packages/providers/google/src/index.ts](ts/packages/providers/google/src/index.ts)
- [ts/packages/providers/google/test/google.test.ts](ts/packages/providers/google/test/google.test.ts)
- [ts/packages/providers/langchain/src/index.ts](ts/packages/providers/langchain/src/index.ts)
- [ts/packages/providers/mastra/src/index.ts](ts/packages/providers/mastra/src/index.ts)
- [ts/packages/providers/mastra/test/mastra.test.ts](ts/packages/providers/mastra/test/mastra.test.ts)
- [ts/packages/providers/openai-agents/src/index.ts](ts/packages/providers/openai-agents/src/index.ts)
- [ts/packages/providers/openai-agents/test/openai-agents.test.ts](ts/packages/providers/openai-agents/test/openai-agents.test.ts)
- [ts/packages/providers/openai/src/OpenAIResponsesProvider.ts](ts/packages/providers/openai/src/OpenAIResponsesProvider.ts)
- [ts/packages/providers/openai/test/opeanai-responses.test.ts](ts/packages/providers/openai/test/opeanai-responses.test.ts)
- [ts/packages/providers/openai/test/openai.test.ts](ts/packages/providers/openai/test/openai.test.ts)

</details>



This page documents the provider abstraction pattern in Composio, explaining how unified tool definitions are adapted across 20+ AI frameworks. Providers transform Composio's tool schemas into vendor-specific formats (such as OpenAI function calling, Anthropic tool use, Vercel core tools, or LangChain `DynamicStructuredTool`) and manage the execution lifecycle for both manual chat loops and autonomous agent frameworks.

Sources: [docs/content/docs/providers/index.mdx:1-8]()

## Provider Architecture & Abstraction Layer

The provider system uses a two-tier abstraction that separates the core SDK client from framework-specific adapters. Both TypeScript and Python SDKs implement parallel class hierarchies rooted in abstract base provider classes.

**Provider Type Hierarchy**

```mermaid
graph TB
    subgraph "Core SDK"
        ComposioTS["Composio<br/>ts/packages/core/src/index.ts"]
        ToolsTS["Tools<br/>ts/packages/core/src/models/Tools.ts"]
    end
    
    subgraph "Provider Abstraction Layer"
        BaseProviderTS["BaseProvider<br/>ts/packages/core/src/provider/BaseProvider.ts"]
        NonAgenticTS["BaseNonAgenticProvider<br/>ts/packages/core/src/provider/OpenAIProvider.ts"]
        AgenticTS["BaseAgenticProvider"]
    end
    
    subgraph "Framework Providers"
        OpenAITS["OpenAIResponsesProvider<br/>ts/packages/providers/openai/src/OpenAIResponsesProvider.ts"]
        AnthropicTS["AnthropicProvider<br/>@composio/anthropic"]
        VercelTS["VercelProvider<br/>@composio/vercel"]
        LangChainTS["LangchainProvider<br/>@composio/langchain"]
        MastraTS["MastraProvider<br/>@composio/mastra"]
    end
    
    ComposioTS --> ToolsTS
    ToolsTS --> BaseProviderTS
    BaseProviderTS --> NonAgenticTS
    BaseProviderTS --> AgenticTS
    NonAgenticTS --> OpenAITS
    NonAgenticTS --> AnthropicTS
    AgenticTS --> VercelTS
    AgenticTS --> LangChainTS
    AgenticTS --> MastraTS
```

Sources: [ts/packages/core/src/provider/BaseProvider.ts:1-120](), [ts/packages/providers/openai/src/OpenAIResponsesProvider.ts:1-55]()

## Non-Agentic vs Agentic Providers

Providers are categorized based on who controls the tool execution loop.

### Non-Agentic Providers
Non-agentic providers format tools for chat completion APIs where the developer explicitly manages the interaction loop. The LLM returns structured tool calls in its response, and the developer invokes session execution handlers (e.g., `provider.handleToolCalls(session, response)`).

**Non-Agentic Execution Flow**

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Provider as OpenAIResponsesProvider
    participant LLM as OpenAI Responses API
    participant Session as ToolRouterSession
    
    Dev->>Provider: session.tools()
    Provider-->>Dev: OpenAI Function Tools
    Dev->>LLM: client.responses.create(tools, input)
    LLM-->>Dev: Response with function_call
    Dev->>Provider: provider.handleToolCalls(session, response)
    Provider->>Session: Execute tool call through session
    Session-->>Provider: Execution Result
    Provider-->>Dev: Formatted Function Call Output
    Dev->>LLM: Send function_call_output
```

Sources: [docs/content/docs/providers/openai.mdx:21-168](), [ts/packages/providers/openai/src/OpenAIResponsesProvider.ts:50-112]()

### Agentic Providers
Agentic providers (such as `@composio/vercel`, `@composio/mastra`, and `@composio/langchain`) wrap each tool with an embedded execution closure (`execute` function). The AI framework or agent loop automatically executes the tool upon selection without requiring manual handler calls by the developer.

**Agentic Execution Flow**

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Provider as VercelProvider
    participant Framework as Vercel AI SDK (generateText)
    participant Closure as Tool Execute Closure
    participant Session as ToolRouterSession
    
    Dev->>Provider: session.tools()
    Provider->>Provider: Wrap tool with execute() closure
    Provider-->>Dev: Vercel CoreTools with execute
    Dev->>Framework: generateText({ tools, prompt })
    Framework->>Framework: Model selects tool
    Framework->>Closure: Execute tool with args
    Closure->>Session: session.execute(slug, args)
    Session-->>Closure: Result
    Closure-->>Framework: Tool output
    Framework-->>Dev: Final text response
```

Sources: [docs/content/docs/providers/vercel.mdx:9-56](), [docs/content/docs/providers/mastra.mdx:9-62]()

## Native vs MCP Integration Modes

Composio framework adapters support two distinct integration modes:

1. **Native Mode**: The SDK maps JSON Schema definitions directly into framework-native types (`DynamicStructuredTool` in LangChain, `CoreTool` in Vercel, or `FunctionDeclaration` in Gemini). This provides optimal performance and compile-time type checking.
2. **Model Context Protocol (MCP) Mode**: Sessions can expose an MCP server endpoint (`session.mcp.url` and `session.mcp.headers`) which MCP-compatible clients or agent SDKs (such as Claude Agent SDK) can consume directly over HTTP/SSE without needing local wrapper packages.

Sources: [docs/content/docs/sessions-via-mcp.mdx:19-68](), [docs/content/docs/providers/anthropic.mdx:7-17]()

## Framework-Specific Transformations & Schema Handling

Different providers enforce distinct constraints on JSON Schema validation and tool serialization:

### OpenAI Strict Mode & Schema Normalization
The `OpenAIResponsesProvider` supports an optional `strict: true` mode. When enabled, it transforms tool input schemas into structured outputs compatible with OpenAI's strict validation rules (`toStrictJsonSchema`):
- All properties are marked as `required`.
- `additionalProperties: false` is enforced on object nodes.
- Optional parameters are converted into nullable unions (`{ type: ['string', 'null'] }`).

```typescript
import { Composio } from '@composio/core';
import { OpenAIResponsesProvider } from '@composio/openai';

const composio = new Composio({
  provider: new OpenAIResponsesProvider({ strict: true }),
});
```

Sources: [ts/packages/providers/openai/src/OpenAIResponsesProvider.ts:39-92](), [docs/content/docs/providers/openai.mdx:21-170]()

### Mastra Dereferencing
The `MastraProvider` resolves internal JSON Schema `$ref` pointers (such as `#/$defs/...`) prior to compilation by Mastra's schema-compat layer. If cyclic or unresolved references are encountered, it falls back to a permissive object schema to prevent initialization crashes.

Sources: [docs/content/docs/providers/mastra.mdx:65-80]()

## Session Routing & Multi-User Contexts

When tool calls are executed through a provider (e.g., `composio.provider.executeToolCall(session, functionCall)` or `provider.handleToolCalls(session, response)`), the request retains the session context. This ensures that:
- User-scoped connected accounts and OAuth tokens are correctly authenticated.
- Session-level meta tools (such as `COMPOSIO_SEARCH_TOOLS`) remain accessible.
- Local custom tools within multi-execute tool batches run in-process within the isolated session environment.

Sources: [docs/content/docs/providers/google.mdx:14-26](), [docs/content/docs/providers/anthropic.mdx:50-55]()

Sources: [docs/content/docs/providers/index.mdx:1-8](), [ts/packages/core/src/provider/BaseProvider.ts:1-120](), [ts/packages/providers/openai/src/OpenAIResponsesProvider.ts:1-112](), [docs/content/docs/providers/openai.mdx:1-170](), [docs/content/docs/providers/vercel.mdx:1-58](), [docs/content/docs/sessions-via-mcp.mdx:1-93]()

---

# Page: File Handling System

# File Handling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/composio/core/models/_files.py](python/composio/core/models/_files.py)
- [python/composio/core/models/tool_router_session_files.py](python/composio/core/models/tool_router_session_files.py)
- [python/composio/exceptions.py](python/composio/exceptions.py)
- [python/composio/utils/safe_path.py](python/composio/utils/safe_path.py)
- [python/composio/utils/url_safety.py](python/composio/utils/url_safety.py)
- [python/tests/test_file_upload_robustness.py](python/tests/test_file_upload_robustness.py)
- [python/tests/test_files.py](python/tests/test_files.py)
- [python/tests/test_lazy_cache_directory.py](python/tests/test_lazy_cache_directory.py)
- [python/tests/test_path_join_guardrail.py](python/tests/test_path_join_guardrail.py)
- [python/tests/test_safe_path.py](python/tests/test_safe_path.py)
- [python/tests/test_tool_router_session_files.py](python/tests/test_tool_router_session_files.py)
- [python/tests/test_upload_dir_allowlist.py](python/tests/test_upload_dir_allowlist.py)
- [python/tests/test_url_safety.py](python/tests/test_url_safety.py)
- [ts/packages/core/src/models/RemoteFile.ts](ts/packages/core/src/models/RemoteFile.ts)
- [ts/packages/core/src/models/ToolRouterSessionFileMount.ts](ts/packages/core/src/models/ToolRouterSessionFileMount.ts)
- [ts/packages/core/src/utils/fileUtils.node.ts](ts/packages/core/src/utils/fileUtils.node.ts)
- [ts/packages/core/src/utils/modifiers/FileToolModifier.node.ts](ts/packages/core/src/utils/modifiers/FileToolModifier.node.ts)
- [ts/packages/core/src/utils/modifiers/FileToolModifier.utils.neutral.ts](ts/packages/core/src/utils/modifiers/FileToolModifier.utils.neutral.ts)
- [ts/packages/core/src/utils/pinnedDispatcher.node.ts](ts/packages/core/src/utils/pinnedDispatcher.node.ts)
- [ts/packages/core/src/utils/safePath.ts](ts/packages/core/src/utils/safePath.ts)
- [ts/packages/core/src/utils/ssrfGuard.node.ts](ts/packages/core/src/utils/ssrfGuard.node.ts)
- [ts/packages/core/src/utils/ssrfGuard.workerd.ts](ts/packages/core/src/utils/ssrfGuard.workerd.ts)
- [ts/packages/core/test/models/RemoteFile.test.ts](ts/packages/core/test/models/RemoteFile.test.ts)
- [ts/packages/core/test/models/ToolRouterSessionFilesMount.test.ts](ts/packages/core/test/models/ToolRouterSessionFilesMount.test.ts)
- [ts/packages/core/test/tools/fileModifiers.test.ts](ts/packages/core/test/tools/fileModifiers.test.ts)
- [ts/packages/core/test/utils/fileUtils.test.ts](ts/packages/core/test/utils/fileUtils.test.ts)
- [ts/packages/core/test/utils/pinnedDispatcher.node.test.ts](ts/packages/core/test/utils/pinnedDispatcher.node.test.ts)
- [ts/packages/core/test/utils/safePath.test.ts](ts/packages/core/test/utils/safePath.test.ts)
- [ts/packages/core/test/utils/ssrfGuard.test.ts](ts/packages/core/test/utils/ssrfGuard.test.ts)
- [ts/packages/core/test/utils/ssrfGuard.workerd.test.ts](ts/packages/core/test/utils/ssrfGuard.workerd.test.ts)

</details>



## Purpose and Scope

The File Handling System provides automatic file upload and download capabilities for tool execution across both the TypeScript and Python SDKs. When tools require file parameters (such as images, documents, or arbitrary binary blobs), the SDK transparently handles uploading local files or fetching files from URLs to S3, then passes secure temporary URLs to the tool execution endpoint. Conversely, when tools return file URLs in their responses, the system automatically downloads them to the local filesystem or mounts them within a remote session workspace.

This page covers:
- Automatic file upload and download pipelines
- Schema analysis and detection via `file_uploadable` and `file_downloadable` types (including support for complex unions like `anyOf`, `oneOf`, `allOf`, and `$ref`)
- S3 integration and presigned URL management
- Remote file handling and virtual session files (`ToolRouterSessionFilesMount`, `RemoteFile`)
- Robust security boundaries including Server-Side Request Forgery (SSRF) guards and safe path/sensitive file checks

Sources: [python/composio/core/models/_files.py:1-45](), [ts/packages/core/src/utils/modifiers/FileToolModifier.node.ts:1-50](), [ts/packages/core/src/utils/ssrfGuard.node.ts:1-40]()

## Architecture & Core Components

The file handling layer interfaces between user invocation code, tool execution clients, and remote storage backends. It relies on platform-specific utilities and schema modifiers to sanitize inputs and outputs.

```mermaid
graph TB
    subgraph "Code Entity Space"
        UserApp["Tools.execute() / ToolRouterSession"]
        FileHelper["FileHelper / FileToolModifier"]
        SSRFGuard["ssrfSafeFetch() / assert_safe_fetch_target()"]
        RemoteFile["RemoteFile / ToolRouterSessionFilesMount"]
    end
    
    subgraph "External Storage & APIs"
        S3["S3 Bucket / Presigned URLs"]
        ToolRouter["Tool Router API v3"]
    end
    
    UserApp -->| "Input files / URLs" | FileHelper
    FileHelper -->| "URL Fetch & Validation" | SSRFGuard
    SSRFGuard -->| "Safe HTTP Get" | S3
    FileHelper -->| "Staged S3 Uploads" | ToolRouter
    ToolRouter -->| "Tool Response with s3url" | RemoteFile
    RemoteFile -->| "Secure Download Buffer" | SSRFGuard

    style FileHelper fill:#f9f9f9
    style SSRFGuard fill:#f0f0f0
    style RemoteFile fill:#f9f9f9
```

### Core Classes and Modules

| Component | Platform | Location | Role |
|-----------|----------|----------|------|
| `FileHelper` | Python | [python/composio/core/models/_files.py:246-895]() | Main coordinator for Python file lifecycle operations |
| `FileToolModifier` | TypeScript | [ts/packages/core/src/utils/modifiers/FileToolModifier.node.ts:36-199]() | AST and schema modifier injecting file capabilities in TS |
| `RemoteFile` | Python / TS | [python/composio/core/models/tool_router_session_files.py:159-193](), [ts/packages/core/src/models/RemoteFile.ts:1-231]() | Represents a file stored in a tool router session mount |
| `ToolRouterSessionFilesMount` | Python / TS | [python/composio/core/models/tool_router_session_files.py:1-452]() | Virtual filesystem manager for session-scoped operations |

Sources: [python/composio/core/models/_files.py:246-895](), [ts/packages/core/src/utils/modifiers/FileToolModifier.node.ts:36-199](), [python/composio/core/models/tool_router_session_files.py:159-193]()

## Schema Detection & Transformation

The SDK inspects tool input and output schemas to determine which properties represent files. Fields marked with `file_uploadable: true` or `file_downloadable: true` are intercepted.

### Union and Reference Resolution
Schemas frequently make use of advanced JSON Schema keywords (`anyOf`, `oneOf`, `allOf`, or `$ref`). The SDK uses deep schema walkers and reference resolvers to locate file flags hidden behind indirection layers:
- **TypeScript**: `resolveFileSchema` inlines internal `$ref` pointers using `dereferenceJsonSchema` with `'sentinel'` fallback mode to prevent failures on malformed or legacy schemas [ts/packages/core/src/utils/modifiers/FileToolModifier.node.ts:37-49]().
- **Python**: Schema helpers recursively traverse variant structures to ensure properties inside unions do not trigger `KeyError` exceptions [python/tests/test_files.py:105-202]().

Sources: [python/tests/test_files.py:105-202](), [ts/packages/core/src/utils/modifiers/FileToolModifier.node.ts:37-49]()

## Upload Pipeline & S3 Integration

When executing a tool with local file paths or URLs, the file upload pipeline stages the content to S3 via presigned URLs before invoking the downstream tool endpoint.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Modifier as "FileToolModifier / FileHelper"
    participant Guard as "SSRF Guard / Safe Path Check"
    participant API as "Composio API"
    participant S3 as "S3 Storage"
    
    User->>Modifier: execute(tool, {"file": "input.pdf"})
    Modifier->>Guard: validatePathOrUrl("input.pdf")
    Guard-->>Modifier: Path is safe & allowed
    Modifier->>API: POST /api/v3/files/upload/request
    API-->>Modifier: {new_presigned_url, key}
    Modifier->>S3: PUT file bytes to presigned URL
    S3-->>Modifier: 200 OK
    Modifier->>User: Modified request with s3 descriptor
```

### Key Upload Protections & Limits
- **File Size Restrictions**: Responses and downloads are bounded by `_MAX_RESPONSE_SIZE = 100 * 1024 * 1024` (100 MB) to prevent memory exhaustion attacks [python/composio/core/models/_files.py:58-62]().
- **Filename Sanitization**: Filenames exceeding `_MAX_FILENAME_LENGTH` (100 characters) or containing complex parameters are normalized with timestamped fallback names [python/composio/core/models/_files.py:50-56]().
- **MD5 Integrity Checks**: Local files are hashed via `get_md5` to satisfy backend verification requirements [python/composio/core/models/_files.py:170-190]().

Sources: [python/composio/core/models/_files.py:50-190](), [ts/packages/core/src/utils/fileUtils.node.ts:19-43]()

## Download Pipeline & Remote Files

Tools returning file references provide an `s3url` descriptor. The download pipeline retrieves these objects and materializes them into local directories or application buffers.

- **Local Cache Directory**: Managed dynamically via `get_cache_directory()` which respects `COMPOSIO_CACHE_DIR` and falls back safely without eagerly touching read-only filesystems at import time [python/composio/core/models/_files.py:97-151]().
- **Output Files Subdirectory**: Files downloaded during tool execution reside in `~/.composio/files/` [python/composio/core/models/_files.py:89-94]().
- **`RemoteFile` Abstraction**: Exposes methods such as `.buffer()`, `.text()`, and `.save()` to consume file payloads securely [ts/packages/core/test/models/RemoteFile.test.ts:89-194]().

Sources: [python/composio/core/models/_files.py:89-151](), [ts/packages/core/test/models/RemoteFile.test.ts:89-194]()

## Security: Safe Path & SSRF Guards

Because URL file inputs and remote files can be influenced by untrusted user prompts or compromised backend responses, the SDK implements strict security guards.

```mermaid
graph TB
    subgraph "Natural Language & Input Space"
        UserInput["User or LLM Tool Argument (URL / Path)"]
    end
    
    subgraph "Code Entity Space"
        SSRFCheck["assert_safe_fetch_target() / ssrfSafeFetch()"]
        IPBlock["is_blocked_ip() / IPV4_BLOCKED_CIDRS"]
        Pinning["createPinnedDispatcher() / Socket Binding"]
    end
    
    subgraph "Execution"
        Network["External HTTP / S3 Fetch"]
    end
    
    UserInput --> SSRFCheck
    SSRFCheck --> IPBlock
    IPBlock -->| "Rejects loopback / RFC1918 / Metadata" | BlockedError["BlockedInternalUrlError"]
    IPBlock -->| "Public IP verified" | Pinning
    Pinning --> Network

    style SSRFCheck fill:#f9f9f9
    style IPBlock fill:#f0f0f0
    style Pinning fill:#f9f9f9
```

### SSRF Prevention Details
- **Resolved IP Validation**: Hostnames are resolved before connection and checked against prohibited network ranges (RFC 1918 private space, loopback, link-local cloud metadata endpoints like `169.254.169.254`, and multicast blocks) [ts/packages/core/src/utils/ssrfGuard.node.ts:11-152](), [python/composio/utils/url_safety.py:50-134]().
- **DNS Rebinding Mitigation**: The IP address validated during pre-flight checks is pinned directly to the connection dispatcher (`createPinnedDispatcher`), preventing Time-of-Check to Time-of-Use (TOCTOU) DNS rebind attacks [ts/packages/core/src/utils/ssrfGuard.node.ts:24-28](), [python/composio/utils/url_safety.py:12-21]().
- **Redirect Semantics**: Redirects (301, 302, 303, 307, 308) are followed manually (`redirect: 'manual'`) so that every intermediate hop undergoes identical SSRF validation, body stripping, and credential purging (`Authorization`, `Cookie`) [ts/packages/core/src/utils/ssrfGuard.node.ts:42-120](), [python/composio/utils/url_safety.py:61-83]().

Sources: [ts/packages/core/src/utils/ssrfGuard.node.ts:11-152](), [python/composio/utils/url_safety.py:1-163]()

## Error Handling

The file handling system defines a specialized hierarchy of exceptions to communicate validation, transmission, and security violations:

| Exception Class | Description | Location |
|----------------|-------------|----------|
| `BlockedInternalUrlError` | Raised when a URL file input resolves to a non-public network address | [python/composio/exceptions.py:194-196]() |
| `SensitiveFilePathBlockedError` | Refuses local file upload from sensitive directories or credential-like names | [python/composio/exceptions.py:198-200]() |
| `FileUploadPathNotAllowedError` | Triggered when auto-upload attempts to read outside allowed directories | [python/composio/exceptions.py:202-211]() |
| `FileUploadAbortedError` | Raised when a `before_file_upload` modifier hook returns `false` | [python/composio/exceptions.py:213-214]() |
| `ResponseTooLargeError` | Triggered when an incoming file or URL response exceeds 100 MB | [python/composio/exceptions.py:256-260]() |
| `RemoteFileDownloadError` | Raised when fetching a remote file from a session mount fails | [python/composio/exceptions.py:231-254]() |

Sources: [python/composio/exceptions.py:190-260]()

---

# Page: Toolkit Version Management

# Toolkit Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/migration-guide/direct-to-sessions.mdx](docs/content/docs/migration-guide/direct-to-sessions.mdx)
- [docs/content/docs/migration-guide/index.mdx](docs/content/docs/migration-guide/index.mdx)
- [docs/content/docs/migration-guide/mcp-servers-to-sessions.mdx](docs/content/docs/migration-guide/mcp-servers-to-sessions.mdx)
- [docs/content/docs/migration-guide/meta.json](docs/content/docs/migration-guide/meta.json)
- [docs/content/docs/migration-guide/new-sdk.mdx](docs/content/docs/migration-guide/new-sdk.mdx)
- [docs/content/docs/migration-guide/tool-router-beta.mdx](docs/content/docs/migration-guide/tool-router-beta.mdx)
- [docs/content/docs/migration-guide/toolkit-versioning.mdx](docs/content/docs/migration-guide/toolkit-versioning.mdx)
- [docs/content/kb/guide/mcp-mcp-hermes.mdx](docs/content/kb/guide/mcp-mcp-hermes.mdx)
- [docs/kb/articles/mcp-mcp-hermes.md](docs/kb/articles/mcp-mcp-hermes.md)
- [docs/kb/source/mcp/mcp-hermes/public.md](docs/kb/source/mcp/mcp-hermes/public.md)
- [python/composio/client/__init__.py](python/composio/client/__init__.py)
- [python/composio/core/models/tools.py](python/composio/core/models/tools.py)
- [python/tests/conftest.py](python/tests/conftest.py)
- [python/tests/test_auto_upload_download_files.py](python/tests/test_auto_upload_download_files.py)
- [python/tests/test_client_errors.py](python/tests/test_client_errors.py)
- [python/tests/test_cross_sdk_compatibility.py](python/tests/test_cross_sdk_compatibility.py)
- [python/tests/test_no_retry_writes.py](python/tests/test_no_retry_writes.py)
- [python/tests/test_tool_execution.py](python/tests/test_tool_execution.py)
- [ts/packages/core/src/models/Tools.ts](ts/packages/core/src/models/Tools.ts)
- [ts/packages/core/src/types/tool.types.ts](ts/packages/core/src/types/tool.types.ts)
- [ts/packages/core/test/tools/tools.test.ts](ts/packages/core/test/tools/tools.test.ts)
- [ts/packages/core/test/utils/mocks/client.mock.ts](ts/packages/core/test/utils/mocks/client.mock.ts)

</details>



## Purpose and Scope

The toolkit versioning system in Composio ensures that AI agents and applications interact with stable, predictable tool schemas. As external APIs evolve, tool definitions (inputs, outputs, and descriptions) can change. Version management allows developers to pin specific snapshots of these toolkits, preventing breaking changes in production while allowing for controlled upgrades.

This system is consistent across the TypeScript and Python SDKs, providing a hierarchical resolution strategy and rigorous validation mechanisms.

Sources: [docs/content/docs/migration-guide/toolkit-versioning.mdx:1-15]()

---

## Version Resolution Hierarchy

When a tool is executed or retrieved, the SDK resolves its version using the following priority order (highest to lowest):

| Priority | Source | Implementation Detail |
|----------|--------|-----------------------|
| **1** | **Explicit Parameter** | Passed directly to `execute()` or `get()` methods. |
| **2** | **Instance Configuration** | Defined during `Composio` client initialization (`toolkitVersions`). |
| **3** | **Environment Variable** | Read from `COMPOSIO_TOOLKIT_VERSION_<TOOLKIT_NAME>`. |
| **4** | **Default Fallback** | Resolves to `"latest"`. |

### Version Resolution Flow

This diagram illustrates how the system determines which version string to send to the Composio API.

```mermaid
flowchart TD
    node_start["executeSlugCalled"] --> node_param{"IsVersionPassedAsArgument"}
    
    node_param -- "Yes" --> node_use_param["UseExplicitVersion"]
    node_param -- "No" --> node_instance{"IsToolkitInConfig"}
    
    node_instance -- "Yes" --> node_use_instance["UseInstanceVersion"]
    node_instance -- "No" --> node_env{"IsEnvVarSet"}
    
    node_env -- "Yes" --> node_use_env["UseEnvVersion"]
    node_env -- "No" --> node_use_latest["UseLatestVersion"]
    
    node_use_param --> node_check_skip
    node_use_instance --> node_check_skip
    node_use_env --> node_check_skip
    node_use_latest --> node_check_skip

    node_check_skip{"IsSkipVersionCheckSet"}
    node_check_skip -- "No" --> node_is_latest{"IsResolvedVersionLatest"}
    node_is_latest -- "Yes" --> node_error["ThrowToolVersionRequiredError"]
    node_is_latest -- "No" --> node_execute["ExecuteWithVersion"]
    node_check_skip -- "Yes" --> node_execute
    
    node_execute --> node_end["APIRequest"]
```

Sources: [ts/packages/core/src/models/Tools.ts:120-155](), [python/composio/core/models/tools.py:50-61]()

---

## Configuration Methods

### 1. Explicit Parameter
Pass the version directly to the execution call or retrieval filters. This is useful for testing a new version for a single specific action.

Sources: [ts/packages/core/src/models/Tools.ts:150-160]()

### 2. Instance Configuration
Set the versioning policy for the entire lifecycle of the Composio client instance via `toolkitVersions`.

Sources: [ts/packages/core/src/models/Tools.ts:150-155]()

### 3. Environment Variables
The SDKs look for environment variables formatted as `COMPOSIO_TOOLKIT_VERSION_<SLUG>` to override global settings dynamically.

Sources: [python/composio/core/models/tools.py:50-60]()

---

## The `dangerously_skip_version_check` Flag

To prevent accidental breakage in production, the SDKs enforce version pinning by default for manual tool execution. If the resolved version is `"latest"`, the SDK will throw a `ToolVersionRequiredError` unless `dangerously_skip_version_check` (or `dangerouslyAllowAutoUploadDownloadFiles`) is appropriately configured.

### Why Pinning Prevents Unexpected Behavior
1. **Schema Stability**: Tool inputs and parameters may be added or made mandatory in newer releases.
2. **Response Consistency**: The structure of the data returned by a tool might change, breaking downstream code that parses the response.
3. **Agent Reliability**: While LLMs are flexible, significant changes in tool descriptions can lead to hallucinations or incorrect tool selection.

Sources: [ts/packages/core/src/models/Tools.ts:121-122](), [docs/content/docs/migration-guide/toolkit-versioning.mdx:20-50]()

---

## Implementation Detail: Validation Logic

The SDKs use internal helper utilities like `getToolkitVersion` and validation checks within `Tools` [ts/packages/core/src/models/Tools.ts:54-55]() to ensure requested versions conform to expected states.

### Toolkit Version Validation Architecture

This diagram bridges natural language version validation concepts to specific code entities in `Tools.ts` and `tools.py`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        V_REQ["Request Version Validation"]
        V_CHECK["Check Toolkit Version Availability"]
        V_ERR["Report Invalid Versions"]
    end

    subgraph "Code Entity Space (@composio/core)"
        func_getversion["getToolkitVersion"]
        class_tools["Tools"]
        class_err["ComposioToolVersionRequiredError"]
        type_params["ToolkitVersionParam"]
    end

    V_REQ --> type_params
    type_params --> class_tools
    class_tools --> func_getversion
    func_getversion -- "Resolve version hierarchy" --> V_CHECK
    V_CHECK -- "Throw on unpinned latest" --> class_err
    class_err --> V_ERR
```

Sources: [ts/packages/core/src/models/Tools.ts:140-168](), [python/composio/core/models/tools.py:50-60]()

---

## Code Generation and Versions

When using the CLI or SDK build processes to generate type stubs, the resolved versions are embedded into the resulting files to ensure strict typing across generation runs.

### Data Flow during Version-Aware Tool Fetching

```mermaid
sequenceDiagram
    participant CLI as Tools.getRawComposioTools
    participant Client as ComposioClient.tools.list
    participant Resolver as getToolkitVersion
    participant Model as ToolSchema

    CLI->>Resolver: Resolve toolkit version parameter
    Resolver-->>CLI: Resolved version string
    CLI->>Client: Request tool list with toolkit_versions
    Client-->>CLI: Raw tool payload items
    CLI->>Model: Validate via ToolSchema & parameter normalization
    Model-->>CLI: Typed Tool objects
```

Sources: [ts/packages/core/test/tools/tools.test.ts:55-89](), [ts/packages/core/src/types/tool.types.ts:134-183]()

---

## Summary of Version Formats

Versions typically follow date-based or semantic versioning structures depending on the toolkit catalog metadata.

| Version Type | Description | Usage Recommendation |
|--------------|-------------|----------------------|
| `latest` | Always points to the most recent release. | Use for AI agents that adapt to schema changes. |
| `v1.0.0` or snapshot | A fixed snapshot of the toolkit. | Use for programmatic integrations with strict parsing. |

Sources: [docs/content/docs/migration-guide/toolkit-versioning.mdx:130-160]()

---

# Page: Custom Tools, Local Tools & Modifiers

# Custom Tools, Local Tools & Modifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/composio-client-update.md](.changeset/composio-client-update.md)
- [.changeset/custom-toolkit-mcp-url.md](.changeset/custom-toolkit-mcp-url.md)
- [.changeset/local-tools-rename.md](.changeset/local-tools-rename.md)
- [docs/content/docs/extending-sessions/custom-mcp.mdx](docs/content/docs/extending-sessions/custom-mcp.mdx)
- [python/composio/__init__.py](python/composio/__init__.py)
- [python/composio/core/models/__init__.py](python/composio/core/models/__init__.py)
- [python/composio/core/models/experimental.py](python/composio/core/models/experimental.py)
- [python/examples/custom_tools_agent_test.py](python/examples/custom_tools_agent_test.py)
- [python/examples/tool_router/direct_tools_preset.py](python/examples/tool_router/direct_tools_preset.py)
- [python/examples/tool_router/preload.py](python/examples/tool_router/preload.py)
- [python/tests/test_experimental_custom_toolkits.py](python/tests/test_experimental_custom_toolkits.py)
- [ts/examples/tool-router/src/custom-tools-agent.ts](ts/examples/tool-router/src/custom-tools-agent.ts)
- [ts/examples/tool-router/src/custom-tools-e2e.ts](ts/examples/tool-router/src/custom-tools-e2e.ts)
- [ts/examples/tool-router/src/custom-tools.ts](ts/examples/tool-router/src/custom-tools.ts)
- [ts/examples/tool-router/src/direct-tools-preset.ts](ts/examples/tool-router/src/direct-tools-preset.ts)
- [ts/examples/tool-router/src/preload.ts](ts/examples/tool-router/src/preload.ts)
- [ts/packages/core/src/models/CustomToolkits.ts](ts/packages/core/src/models/CustomToolkits.ts)
- [ts/packages/core/src/types/customToolkits.types.ts](ts/packages/core/src/types/customToolkits.types.ts)
- [ts/packages/core/src/utils/transformers/customToolkits.ts](ts/packages/core/src/utils/transformers/customToolkits.ts)
- [ts/packages/core/test/models/customToolkits.test.ts](ts/packages/core/test/models/customToolkits.test.ts)

</details>



This page covers the extension mechanisms in Composio for registering custom user-defined tools, local toolkits, remote Custom MCP toolkits, `SessionContext` in-process execution, and the modifier system for pre/post-processing.

## Overview

Composio provides multiple extension points for application developers:
1. **Local & Custom Tools**: In-process functions defined via decorators or factory functions that execute locally within the SDK or application process.
2. **Custom MCP Toolkits**: Remote Model Context Protocol (MCP) servers integrated into sessions with custom authentication schemes (No Auth, API Key, DCR OAuth).
3. **SessionContext**: The execution context passed to local tools enabling sibling tool calls and authenticated proxy execution (`proxy_execute`).
4. **Modifier System**: Pre/post-processing hooks (`schema_modifier`, `before_execute`, `after_execute`, `before_file_upload`) for data and schema transformation.

Sources: [python/composio/core/models/tools.py:1-155](), [docs/content/docs/extending-sessions/custom-mcp.mdx:1-30]()

---

## Custom Tools & Local Toolkits

Local tools run in-process alongside remote Composio toolkits. They can be standalone, extend an existing toolkit (inheriting auth via proxy execution), or be grouped into custom local toolkits.

### Custom Tools Architecture (Natural Language to Code Entity)

The following diagram bridges the conceptual categories of custom tools to the concrete code entities and classes implementing them.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Stand["StandaloneCustomTool"]
        Ext["ExtensionToolWithAuth"]
        LocToolkit["LocalToolkitNamespace"]
    end

    subgraph "CodeEntitySpace"
        ToolDec["composio.experimental.tool / experimental_createTool"]
        ToolkitCls["composio.experimental.Toolkit / experimental_createToolkit"]
        Sess["ToolRouterSession"]
        Ctx["SessionContext"]
    end

    Stand --> ToolDec
    Ext --> ToolDec
    LocToolkit --> ToolkitCls
    
    ToolDec -->|registers| Sess
    ToolkitCls -->|groups| Sess
    Sess -->|provides| Cts["ctx"]
    Cts -->|contains| Ctx
```
**Sources**: [python/composio/core/models/custom_tool.py:1-50](), [ts/examples/tool-router/src/custom-tools.ts:17-87](), [python/examples/custom_tools_agent_test.py:40-125]()

### Defining Local Tools

Local tools can be defined using Python decorators or TypeScript factory functions. They support three primary patterns:

1. **Standalone Tools**: Independent functions with no remote dependencies.
2. **Extension Tools**: Tools declaring an `extendsToolkit` (or `extends_toolkit`) attribute that inherit authentication and execute via proxy calls.
3. **Custom Toolkits**: Grouped collections of local tools under a shared namespace.

#### Python Definition Example
```python
@composio.experimental.tool(
    slug="GREET_V2",
    name="Greeting Generator",
    description="Generate a personalized greeting message.",
)
def greet(input: GreetInput, ctx):
    return {"message": f"Hello {input.name}!"}
```
Sources: [python/examples/custom_tools_agent_test.py:57-70]()

#### TypeScript Definition Example
```typescript
const getUser = experimental_createTool("GET_USER", {
  name: "Get user",
  description: "Look up an internal user by ID",
  inputParams: z.object({
    user_id: z.string().describe("User ID"),
  }),
  execute: async ({ user_id }, ctx) => {
    return { id: user_id, name: "Alice" };
  },
});
```
Sources: [ts/examples/tool-router/src/custom-tools.ts:20-35]()

Sources: [python/examples/custom_tools_agent_test.py:40-125](), [ts/examples/tool-router/src/custom-tools.ts:17-87]()

---

## Custom MCP Toolkits

Custom MCP allows hosting remote Model Context Protocol servers at public HTTPS URLs and registering them as toolkits inside Composio projects. These toolkits can be shared project-wide (`user_id="all"`) or scoped to a single user (`user_id="user_123"`).

### Custom MCP Architecture (Natural Language to Code Entity)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RemoteMCP["RemoteMCPServerHTTPS"]
        AuthSchemes["UserAuthenticationSchemes"]
    end

    subgraph "CodeEntitySpace"
        CustomToolkitsModel["ExperimentalCustomToolkits"]
        CreateClient["customToolkits.create()"]
        SyncClient["customToolkits.sync()"]
        Transformer["transformCustomToolkitCreateParams"]
    end

    RemoteMCP --> CreateClient
    AuthSchemes --> CreateClient
    CreateClient --> Transformer
    Transformer --> CustomToolkitsModel
    CustomToolkitsModel --> SyncClient
```
**Sources**: [docs/content/docs/extending-sessions/custom-mcp.mdx:16-38](), [ts/packages/core/src/utils/transformers/customToolkits.ts:72-81](), [python/composio/core/models/experimental.py:146-173]()

### API Operations

Custom toolkits are managed via `composio.experimental.custom_toolkits` (Python) or `composio.experimental.customToolkits` (TypeScript).

- `create()`: Registers a new custom MCP toolkit, returning its slug and optional `connect_link`.
- `update()`: Modifies toolkit metadata (name, logo, API key fields).
- `sync()`: Fetches remote tool definitions using a connected account.
- `delete()`: Removes the toolkit and cleans up associated credentials.

#### Authentication Modes
Custom MCP supports three authentication schemes via `auth_schemes`:
1. `NO_AUTH`: No credentials required.
2. `API_KEY`: User-provided API keys mapped via headers (e.g., `Authorization: Bearer {{generic_api_key}}`).
3. `DCR_OAUTH`: OAuth Dynamic Client Registration via a `discovery_url`.

Sources: [docs/content/docs/extending-sessions/custom-mcp.mdx:81-93](), [ts/packages/core/src/types/customToolkits.types.ts:13-44]()

---

## SessionContext & In-Process Execution

When local tools execute, they receive a `SessionContext` (`ctx`) instance as their second argument. This context provides access to runtime utilities, including session identification and proxy execution.

### Proxy Execution
Extension tools can proxy API requests to underlying toolkits using authenticated credentials managed by Composio:

```python
res = ctx.proxy_execute(
    toolkit="gmail",
    endpoint="https://gmail.googleapis.com/gmail/v1/users/me/drafts",
    method="POST",
    body={"message": {"raw": raw}},
)
```

In TypeScript:
```typescript
const res = await ctx.proxyExecute({
  toolkit: "gmail",
  endpoint: "https://gmail.googleapis.com/gmail/v1/users/me/drafts",
  method: "POST",
  body: { message: { raw } },
});
```

Sources: [python/examples/custom_tools_agent_test.py:89-94](), [ts/examples/tool-router/src/custom-tools.ts:56-61](), [python/composio/core/models/custom_tool_types.py:1-20]()

---

## The Modifier System

The modifier system enables pre-processing and post-processing of tool payloads, schemas, and execution responses across the SDK lifecycle.

### Modifier Types

| Type | Code Symbol | Description |
| :--- | :--- | :--- |
| **Schema Modifier** | `schema_modifier` | Transforms tool definitions before transmission to the LLM. |
| **Before Execute** | `before_execute` | Intercepts and modifies request arguments or authentication state prior to execution. |
| **After Execute** | `after_execute` | Transforms execution results or handles errors post-execution. |
| **Before File Upload** | `before_file_upload` | Intercepts local file parameters for automatic S3 synchronization. |

Sources: [python/composio/core/models/tools.py:36-45](), [python/composio/__init__.py:10-15]()

### Execution Pipeline with Modifiers

```mermaid
graph LR
    subgraph "ModifierPipeline"
        RawInput["Raw Tool Input"]
        BeforeMod["before_execute()"]
        Exec["Tool Execution"]
        AfterMod["after_execute()"]
        FinalResp["Final Response"]
    end

    RawInput --> BeforeMod
    BeforeMod -->|Modified Payload| Exec
    Exec -->|Raw Output| AfterMod
    AfterMod --> FinalResp
```
**Sources**: [python/composio/core/models/tools.py:613-695](), [python/composio/core/models/tool_router_session.py:36-36]()

---

# Page: Governance, Security & Instant Tools

# Governance, Security & Instant Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/bunfig.toml](docs/bunfig.toml)
- [docs/content/changelog/08-28-26-api-key-session-permissions.mdx](docs/content/changelog/08-28-26-api-key-session-permissions.mdx)
- [docs/content/docs/auth-configuration/meta.json](docs/content/docs/auth-configuration/meta.json)
- [docs/content/docs/auth-configuration/migrating-initiate-to-link.mdx](docs/content/docs/auth-configuration/migrating-initiate-to-link.mdx)
- [docs/content/docs/firewall.mdx](docs/content/docs/firewall.mdx)
- [docs/content/docs/instant-tools.mdx](docs/content/docs/instant-tools.mdx)
- [docs/content/docs/migration-guide/no-auth-to-instant.mdx](docs/content/docs/migration-guide/no-auth-to-instant.mdx)
- [docs/content/docs/security/data-retention.mdx](docs/content/docs/security/data-retention.mdx)
- [docs/content/docs/security/overview.mdx](docs/content/docs/security/overview.mdx)
- [docs/content/docs/security/zero-data-retention.mdx](docs/content/docs/security/zero-data-retention.mdx)
- [docs/content/kb/guide/platform-project-api-key-permissions.mdx](docs/content/kb/guide/platform-project-api-key-permissions.mdx)
- [docs/content/reference/authenticating-to-composio/project-api-key-permissions.mdx](docs/content/reference/authenticating-to-composio/project-api-key-permissions.mdx)
- [docs/content/reference/errors.mdx](docs/content/reference/errors.mdx)
- [docs/content/reference/index.mdx](docs/content/reference/index.mdx)
- [docs/content/reference/meta.json](docs/content/reference/meta.json)
- [docs/content/reference/rate-limits.mdx](docs/content/reference/rate-limits.mdx)
- [docs/content/reference/v3/index.mdx](docs/content/reference/v3/index.mdx)
- [docs/content/reference/v3/rate-limits.mdx](docs/content/reference/v3/rate-limits.mdx)
- [docs/kb/articles/platform-project-api-key-permissions.md](docs/kb/articles/platform-project-api-key-permissions.md)
- [docs/public/images/instant-tool-eligibility.png](docs/public/images/instant-tool-eligibility.png)
- [docs/public/images/instant-toolkit-filter.png](docs/public/images/instant-toolkit-filter.png)
- [docs/public/images/log-storage-dont-store-data.png](docs/public/images/log-storage-dont-store-data.png)
- [docs/scripts/preload.ts](docs/scripts/preload.ts)
- [docs/scripts/validate-links.ts](docs/scripts/validate-links.ts)
- [docs/tests/static/validate-links.test.ts](docs/tests/static/validate-links.test.ts)
- [docs/tsconfig.json](docs/tsconfig.json)
- [ts/packages/core/AGENTS.md](ts/packages/core/AGENTS.md)
- [ts/packages/core/type-tests/instant-contract.test-d.ts](ts/packages/core/type-tests/instant-contract.test-d.ts)

</details>



## Purpose and Scope
This document covers the technical architecture and operational controls for Composio's security boundaries, compliance features, rate limiting systems, API key scoping, and the Instant Tools execution model. It targets engineers designing secure agentic runtimes and managing enterprise-grade data handling.

Sources: `docs/content/docs/instant-tools.mdx:1-14()`, `docs/content/docs/security/overview.mdx:1-10()`

---

## 1. Instant Tools Execution Model

Instant Tools allow agents to execute supported actions using Composio-hosted provider accounts rather than requiring end-users to authenticate via OAuth or connect explicit credentials `[docs/content/docs/instant-tools.mdx:8-9()`. Execution costs are billed against the organization's prepaid balance `[docs/content/docs/instant-tools.mdx:8-9()]`.

### Session-Level Instant Configuration
Instant usage is governed at the session level through the `instant` parameter in `composio.sessions.create()` (Python) or `composio.create()` (TypeScript), mapped directly to the Tool Router endpoint `POST /api/v3.1/tool_router/session` `[docs/content/docs/instant-tools.mdx:35-77()]`.

```typescript
// Conceptual Session Creation payload structure for Instant Tools
const sessionPayload = {
  user_id: "user_123",
  toolkits: ["exa", "firecrawl"],
  instant: {
    toolkits: { enable: ["exa"] },
    tools: { exa: { enable: ["EXA_SEARCH"] } }
  }
};
```
*Sources: `docs/content/docs/instant-tools.mdx:35-77()`*

### Pricing Inspection and Human-in-the-Loop (HITL)
Before authorizing an Instant execution, applications can programmatically inspect the tool's published rate and pricing model via the tools endpoint `[docs/content/docs/instant-tools.mdx:116-154()]`:
- Endpoint: `GET /api/v3.1/tools/{tool_slug}?toolkit_versions=latest&include_pricing=true` `[docs/content/docs/instant-tools.mdx:126-130()]`
- Response fields: `instant.supported`, `instant.price.description`, `instant.price.discount` `[docs/content/docs/instant-tools.mdx:154-154()]`

```mermaid
title "Instant Tools Execution and Routing Data Flow"
graph TD
    subgraph "NaturalLanguageSpace"
      A["AgentToolCall"]
    end
    subgraph "CodeEntitySpace"
      B["POST_/api/v3.1/tool_router/session"] --> C["ToolRouterSession"]
      C --> D["InstantAccountExecutor"]
      D --> E["ComposioBalanceService"]
    end
    A --> B
    C --> D
    D --> E

    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
Sources: `docs/content/docs/instant-tools.mdx:64-76()`, `docs/content/docs/instant-tools.mdx:126-130()`

---

## 2. Firewall & Policy Hooks

The Composio Firewall intercepts tool requests and responses to evaluate natural language security policies via hooks `[docs/content/docs/firewall.mdx:8-15()]`.

### Hook Types and Handlers
Hooks are registered during session initialization and execute at distinct lifecycle boundaries:
- `before_execute`: Intercepts tool calls before they hit external APIs `[docs/content/docs/firewall.mdx:25-26()]`.
- `after_execute`: Intercepts tool responses before they are returned to the agent `[docs/content/docs/firewall.mdx:25-26()]`.
- `condition_check`: Evaluates natural language conditions using an AI evaluation layer, returning an `action: "block"` instruction on match `[docs/content/docs/firewall.mdx:27-45()]`.

```python
# Python session definition with Firewall condition_check hook
session = composio.create(
    user_id="user_123",
    hooks=[
        {
            "id": "no_pricing_to_customers",
            "type": "before_execute",
            "applies_to": {"toolkits": ["gmail"]},
            "handler": {
                "type": "condition_check",
                "condition": "Sharing internal pricing with anyone outside acme.com",
                "action": "block",
            },
        },
    ],
)
```
*Sources: `docs/content/docs/firewall.mdx:34-48()`*

### Blocked Execution Response Shape
When a firewall rule evaluates to `block`, the execution returns a structured block response object `[docs/content/docs/firewall.mdx:111-115()]`:

```json
{
  "resultType": "blocked",
  "data": {},
  "error": "Blocked by session policy",
  "blockReason": { "type": "request_blocked", "hookId": "no_pricing_to_customers" },
  "hookResults": [
    { "id": "no_pricing_to_customers", "status": "evaluated", "outcome": "block" }
  ]
}
```
*Sources: `docs/content/docs/firewall.mdx:131-139()`*

```mermaid
title "Firewall Hook Evaluation Pipeline"
graph TD
    subgraph "NaturalLanguageSpace"
      A["NaturalLanguageCondition"]
    end
    subgraph "CodeEntitySpace"
      B["SessionExecute_POST"] --> C["FirewallInterceptor"]
      C --> D["ConditionCheckEvaluator"]
      D -->|Block| E["BlockedExecutionResult"]
      D -->|Pass| F["ExternalProviderAPI"]
    end
    A --> D
    B --> C
    C --> D

    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
Sources: `docs/content/docs/firewall.mdx:75-92()`, `docs/content/docs/firewall.mdx:145-156()`

---

## 3. Data Retention & Zero Data Retention (ZDR)

Composio manages log persistence, payload storage, and object lifecycles according to organization plan tiers and compliance settings `[docs/content/docs/security/data-retention.mdx:7-10()]`.

### Standard Retention Limits
- **Execution Logs:** Retained for up to **one year**, including request arguments and response payloads by default `[docs/content/docs/security/data-retention.mdx:18-24()]`.
- **Deleted Organizations:** Execution logs and payloads are purged within **30 days** `[docs/content/docs/security/data-retention.mdx:25-25()]`.
- **Staged Files:** Files uploaded or downloaded via tools are stored in temporary S3 object storage with presigned URLs valid for 1 hour by default (up to 24 hours configurable) and underlying objects deleted after **24 hours** `[docs/content/docs/security/data-retention.mdx:38-41()]`.

### Zero Data Retention (ZDR) Mode
When ZDR is enabled on a project (`Organization Settings > Billing > Add-ons`), Composio refrains from storing request arguments, response data, or error text for covered executions `[docs/content/docs/security/zero-data-retention.mdx:7-11()]`.

- **Stored Metadata:** Log ID, project ID, connected account ID, auth config ID, API key ID, session ID, sandbox ID, request ID, user ID, toolkit, tool version, timing, HTTP status code `[docs/content/docs/security/zero-data-retention.mdx:19-19()]`.
- **Not Stored:** Request arguments, response payloads, provider error text `[docs/content/docs/security/zero-data-retention.mdx:20-21()]`.
- **Exclusions:** ZDR does not cover Instant Tools (third-party policies apply), triggers, sandboxes (Workbench/remote Bash), file attachments, or tool search queries unless specifically disabled `[docs/content/docs/security/zero-data-retention.mdx:50-62()]`.

Sources: `docs/content/docs/security/data-retention.mdx:15-41()`, `docs/content/docs/security/zero-data-retention.mdx:7-22()`

---

## 4. Rate Limiting Architecture

Composio enforces organization-level rate limits across a fixed one-minute sliding/fixed window for all authenticated API endpoints `[docs/content/reference/rate-limits.mdx:7-8()]`.

### Plan Quotas
- **Hobby:** 2,000 requests per minute `[docs/content/reference/rate-limits.mdx:23-23()]`.
- **Pro:** 10,000 requests per minute `[docs/content/reference/rate-limits.mdx:24-24()]`.
- **Enterprise:** Custom limits `[docs/content/reference/rate-limits.mdx:25-25()]`.

### Response Headers and Throttling
Every response provides diagnostic rate-limiting headers `[docs/content/reference/rate-limits.mdx:29-37()]`:
- `X-RateLimit`: Maximum requests permitted in the current window `[docs/content/reference/rate-limits.mdx:33-33()]`.
- `X-RateLimit-Remaining`: Remaining request budget `[docs/content/reference/rate-limits.mdx:34-34()]`.
- `X-RateLimit-Window-Size`: Window duration (e.g., `60s`) `[docs/content/reference/rate-limits.mdx:35-35()]`.
- `Retry-After`: Seconds until window reset, returned alongside `429 Too Many Requests` responses `[docs/content/reference/rate-limits.mdx:36-36()]`.

Sources: `docs/content/reference/rate-limits.mdx:7-46()`

---

## 5. Project API Key Permissions

Scoped project API keys allow fine-grained access control over specific project resources, separating administrative tasks from runtime tool execution `[docs/content/reference/authenticating-to-composio/project-api-key-permissions.mdx:10-17()]`.

### Access Levels
- `No access`: Blocks access to all routes within the permission area `[docs/content/reference/authenticating-to-composio/project-api-key-permissions.mdx:49-49()]`.
- `Read only`: Grants access to `GET` routes and lookup-based `POST` routes `[docs/content/reference/authenticating-to-composio/project-api-key-permissions.mdx:50-54()]`.
- `Write only`: Grants access to state-changing operations `[docs/content/reference/authenticating-to-composio/project-api-key-permissions.mdx:51-51()]`.
- `Read and write`: Full access to the permission area `[docs/content/reference/authenticating-to-composio/project-api-key-permissions.mdx:52-52()]`.

### Key Permission Areas
1. **Auth configs:** `/auth_configs` endpoints `[docs/content/reference/authenticating-to-composio/project-api-key-permissions.mdx:77-89()]`.
2. **Connected accounts:** `/connected_accounts` and `/connected_accounts/link` `[docs/content/reference/authenticating-to-composio/project-api-key-permissions.mdx:90-105()]`.
3. **Tools:** `/tools`, `/tools/enum`, `/tools/{tool_slug}` `[docs/content/reference/authenticating-to-composio/project-api-key-permissions.mdx:106-119()]`.
4. **Session management:** `/session_configs`, `/tool_router/session` (creation and configuration) `[docs/content/reference/authenticating-to-composio/project-api-key-permissions.mdx:120-135()]`.
5. **Session tool execution:** Write-only execution routing for active sessions `[docs/content/reference/authenticating-to-composio/project-api-key-permissions.mdx:68-68()]`.

Sources: `docs/content/reference/authenticating-to-composio/project-api-key-permissions.mdx:10-75()`

---

# Page: TypeScript SDK

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/README.md](python/README.md)
- [python/composio/core/models/_telemetry.py](python/composio/core/models/_telemetry.py)
- [python/composio/core/models/base.py](python/composio/core/models/base.py)
- [python/composio/sdk.py](python/composio/sdk.py)
- [python/config/mypy.ini](python/config/mypy.ini)
- [python/examples/tools.py](python/examples/tools.py)
- [python/providers/langchain/README.md](python/providers/langchain/README.md)
- [python/tests/test_sdk.py](python/tests/test_sdk.py)
- [ts/packages/cli/src/services/client-provenance.ts](ts/packages/cli/src/services/client-provenance.ts)
- [ts/packages/core/CHANGELOG.md](ts/packages/core/CHANGELOG.md)
- [ts/packages/core/package.json](ts/packages/core/package.json)
- [ts/packages/core/src/composio.ts](ts/packages/core/src/composio.ts)
- [ts/packages/core/src/utils/session.ts](ts/packages/core/src/utils/session.ts)
- [ts/packages/core/test/core/session.test.ts](ts/packages/core/test/core/session.test.ts)
- [ts/packages/providers/anthropic/CHANGELOG.md](ts/packages/providers/anthropic/CHANGELOG.md)
- [ts/packages/providers/anthropic/package.json](ts/packages/providers/anthropic/package.json)
- [ts/packages/providers/cloudflare/CHANGELOG.md](ts/packages/providers/cloudflare/CHANGELOG.md)
- [ts/packages/providers/cloudflare/package.json](ts/packages/providers/cloudflare/package.json)
- [ts/packages/providers/google/CHANGELOG.md](ts/packages/providers/google/CHANGELOG.md)
- [ts/packages/providers/google/package.json](ts/packages/providers/google/package.json)
- [ts/packages/providers/langchain/CHANGELOG.md](ts/packages/providers/langchain/CHANGELOG.md)
- [ts/packages/providers/langchain/package.json](ts/packages/providers/langchain/package.json)
- [ts/packages/providers/mastra/CHANGELOG.md](ts/packages/providers/mastra/CHANGELOG.md)
- [ts/packages/providers/mastra/package.json](ts/packages/providers/mastra/package.json)
- [ts/packages/providers/openai-agents/CHANGELOG.md](ts/packages/providers/openai-agents/CHANGELOG.md)
- [ts/packages/providers/openai-agents/package.json](ts/packages/providers/openai-agents/package.json)
- [ts/packages/providers/openai/CHANGELOG.md](ts/packages/providers/openai/CHANGELOG.md)
- [ts/packages/providers/openai/package.json](ts/packages/providers/openai/package.json)
- [ts/packages/providers/vercel/CHANGELOG.md](ts/packages/providers/vercel/CHANGELOG.md)
- [ts/packages/providers/vercel/package.json](ts/packages/providers/vercel/package.json)

</details>



The TypeScript SDK provides the primary interface for integrating Composio's tool execution platform with TypeScript and JavaScript applications. It consists of the `@composio/core` package managing authentication, tool management, triggers, and API communication, alongside specialized provider packages that integrate with AI frameworks like OpenAI, Anthropic, LangChain, Vercel AI SDK, Mastra, and Cloudflare Workers.

As of version 0.28.0, the SDK packages are published as ESM-only modules requiring Node.js `>=22.22.3` [ts/packages/core/package.json:3-6](). They rely on conditional exports maps and TypeScript subpath imports to support both Node.js and Edge runtimes (`workerd`), maintaining clean peer dependency boundaries with upstream framework SDKs.

This page provides a high-level overview of the TypeScript SDK architecture. For detailed information on specific components, see:
- **Core Package**: [Core Package (@composio/core)](#3.1) — Deep dive into `@composio/core` structure, `Composio` client class, platform-specific exports (`node`/`workerd`), and telemetry.
- **Provider Packages**: [Provider Packages](#3.2) — Document each TypeScript provider package (`openai`, `anthropic`, `vercel`, `langchain`, `mastra`, `openai-agents`, `cloudflare`, `google`), peer dependencies, and framework integrations.
- **Tools Management & Execution**: [Tools Management & Execution](#3.3) — TypeScript Tools API, tool retrieval with filters, execution flow, error handling, and `BaseProvider`.
- **Sessions & Authentication**: [Sessions & Authentication](#3.4) — TypeScript session creation, `ToolRouterSession`, authentication flows, Connect Link generation, and connected account management.
- **Schema Conversion Packages**: [Schema Conversion Packages](#3.5) — `json-schema-to-zod`, `json-schema-to-effect-schema`, `ts-builders`, strict JSON schema transformation, and dereferencing.
- **Build Configuration & Distribution**: [Build Configuration & Distribution](#3.6) — `tsdown` build process, ESM output, conditional exports map, slim/experimental packages, and Turborepo integration.

## SDK Architecture Overview

The TypeScript SDK architecture bridges high-level AI application requirements with low-level execution primitives through structured layers: the application layer, the core SDK module layer, provider abstraction adapters, and underlying transport clients.

### Diagram: SDK Architecture and Code Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserApp["UserAgentApplication"]
    end
    
    subgraph "CodeEntitySpace"
        ComposioClass["ComposioClass<br/>ts/packages/core/src/composio.ts"]
        CorePkg["CorePackage<br/>@composio/core"]
        ClientRes["ComposioClient<br/>@composio/client"]
        OpenAIProvider["OpenAIProvider<br/>@composio/openai"]
        VercelProvider["VercelProvider<br/>@composio/vercel"]
        MastraProvider["MastraProvider<br/>@composio/mastra"]
    end
    
    UserApp -->|init| ComposioClass
    ComposioClass -->|instantiates| CorePkg
    CorePkg -->|requests| ClientRes
    OpenAIProvider -.->|peerDependency| CorePkg
    VercelProvider -.->|peerDependency| CorePkg
    MastraProvider -.->|peerDependency| CorePkg
```
Sources: [ts/packages/core/src/composio.ts:1-270](), [ts/packages/core/package.json:1-162](), [ts/packages/providers/openai/package.json:1-54]()

## Core Package (@composio/core)

The core package `@composio/core` establishes the foundation for all SDK operations. It exposes the main `Composio` client class [ts/packages/core/src/composio.ts:121-270](), manages underlying API communication through `@composio/client` [ts/packages/core/package.json:141](), and provides runtime utilities for file handling, SSRF guards, and platform-specific exports.

For details, see [Core Package (@composio/core)](#3.1).

Sources: [ts/packages/core/package.json:1-162](), [ts/packages/core/src/composio.ts:121-270]()

## Provider Packages

Provider packages adapt Composio's tool catalog and execution layer into native primitives for major AI frameworks. Packages such as `@composio/openai` [ts/packages/providers/openai/package.json:2](), `@composio/anthropic` [ts/packages/providers/anthropic/package.json:2](), `@composio/vercel` [ts/packages/providers/vercel/package.json:2](), `@composio/langchain` [ts/packages/providers/langchain/package.json:2](), `@composio/mastra` [ts/packages/providers/mastra/package.json:2](), and `@composio/cloudflare` [ts/packages/providers/cloudflare/package.json:2]() maintain strict peer dependency models to avoid bundle bloat and version conflicts.

For details, see [Provider Packages](#3.2).

Sources: [ts/packages/providers/openai/package.json:1-54](), [ts/packages/providers/vercel/package.json:1-55](), [ts/packages/providers/mastra/package.json:1-64]()

### Diagram: Provider Integration Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AIBot["AIModelOrAgent"]
    end
    
    subgraph "CodeEntitySpace"
        ProviderAdapter["ProviderAdapter<br/>@composio/provider"]
        BaseTools["ToolsManager<br/>ts/packages/core/src/models/Tools.ts"]
        ExecEngine["ExecutionEngine<br/>session.execute()"]
    end
    
    AIBot -->|toolCall| ProviderAdapter
    ProviderAdapter -->|normalizeArgs| BaseTools
    BaseTools -->|executeTool| ExecEngine
```
Sources: [ts/packages/core/src/models/Tools.ts:72-127](), [ts/packages/providers/mastra/CHANGELOG.md:63-76]()

## Tools Management & Execution

The Tools API provides methods for searching, filtering, retrieving, and executing tools across more than 1,000 integrations. It handles JSON schema parsing, dereferencing (`dereferenceJsonSchema`), strict mode transformations (`toStrictJsonSchema`), and robust argument normalization (`normalizeToolArguments`).

For details, see [Tools Management & Execution](#3.3).

Sources: [ts/packages/core/src/models/Tools.ts:1-150](), [ts/packages/providers/mastra/CHANGELOG.md:57-76]()

## Sessions & Authentication

Sessions manage user-scoped isolated contexts, Tool Router sessions (`ToolRouterSession`), execution hooks (`before_execute`), Connect Link generation, and connected account authorizations. The SDK supports robust error handling and typed responses for completed versus blocked executions.

For details, see [Sessions & Authentication](#3.4).

Sources: [ts/packages/core/CHANGELOG.md:7-56]()

## Schema Conversion Packages

Composio includes specialized utilities and packages for converting OpenAPI/JSON schemas into runtime validation libraries like Zod (`@composio/json-schema-to-zod`) and Effect schemas, alongside TypeScript type builders (`tsbuilders`) for robust type safety and sanitization.

For details, see [Schema Conversion Packages](#3.5).

Sources: [ts/packages/core/package.json:142]()

## Build Configuration & Distribution

All TypeScript packages in the monorepo are built using `tsdown` [ts/packages/core/package.json:111](), targeting ESM-only outputs with conditional export maps for Node.js and Workerd runtimes [ts/packages/core/package.json:15-101](). Turborepo manages the build pipeline and caching across the workspace.

For details, see [Build Configuration & Distribution](#3.6).

Sources: [ts/packages/core/package.json:1-162](), [ts/packages/providers/mastra/CHANGELOG.md:47-48]()

---

# Page: Core Package (@composio/core)

# Core Package (@composio/core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/README.md](python/README.md)
- [python/composio/core/models/_telemetry.py](python/composio/core/models/_telemetry.py)
- [python/composio/core/models/base.py](python/composio/core/models/base.py)
- [python/composio/sdk.py](python/composio/sdk.py)
- [python/config/mypy.ini](python/config/mypy.ini)
- [python/examples/tools.py](python/examples/tools.py)
- [python/providers/langchain/README.md](python/providers/langchain/README.md)
- [python/tests/test_sdk.py](python/tests/test_sdk.py)
- [ts/docs/advanced/auto-upload-download.md](ts/docs/advanced/auto-upload-download.md)
- [ts/docs/advanced/telemetry.md](ts/docs/advanced/telemetry.md)
- [ts/docs/api/composio.md](ts/docs/api/composio.md)
- [ts/packages/cli/src/services/client-provenance.ts](ts/packages/cli/src/services/client-provenance.ts)
- [ts/packages/core/src/composio.ts](ts/packages/core/src/composio.ts)
- [ts/packages/core/src/models/Files.node.ts](ts/packages/core/src/models/Files.node.ts)
- [ts/packages/core/src/models/Files.workerd.ts](ts/packages/core/src/models/Files.workerd.ts)
- [ts/packages/core/src/platform/index.ts](ts/packages/core/src/platform/index.ts)
- [ts/packages/core/src/platform/node.ts](ts/packages/core/src/platform/node.ts)
- [ts/packages/core/src/platform/types.ts](ts/packages/core/src/platform/types.ts)
- [ts/packages/core/src/platform/workerd.ts](ts/packages/core/src/platform/workerd.ts)
- [ts/packages/core/src/services/telemetry/TelemetryService.ts](ts/packages/core/src/services/telemetry/TelemetryService.ts)
- [ts/packages/core/src/telemetry/BatchProcessor.ts](ts/packages/core/src/telemetry/BatchProcessor.ts)
- [ts/packages/core/src/telemetry/Telemetry.ts](ts/packages/core/src/telemetry/Telemetry.ts)
- [ts/packages/core/src/types/files.types.ts](ts/packages/core/src/types/files.types.ts)
- [ts/packages/core/src/types/telemetry.types.ts](ts/packages/core/src/types/telemetry.types.ts)
- [ts/packages/core/src/utils/buffer.ts](ts/packages/core/src/utils/buffer.ts)
- [ts/packages/core/src/utils/sensitiveFileUploadPaths.ts](ts/packages/core/src/utils/sensitiveFileUploadPaths.ts)
- [ts/packages/core/src/utils/session.ts](ts/packages/core/src/utils/session.ts)
- [ts/packages/core/test/core/session.test.ts](ts/packages/core/test/core/session.test.ts)
- [ts/packages/core/test/platform/node.test.ts](ts/packages/core/test/platform/node.test.ts)
- [ts/packages/core/test/platform/workerd.test.ts](ts/packages/core/test/platform/workerd.test.ts)
- [ts/packages/core/test/telemetry/TelemetryService.test.ts](ts/packages/core/test/telemetry/TelemetryService.test.ts)
- [ts/packages/core/test/utils/sensitiveFileUploadPaths.test.ts](ts/packages/core/test/utils/sensitiveFileUploadPaths.test.ts)

</details>



The `@composio/core` package is the foundational TypeScript SDK for the Composio platform. It provides the primary interface for initializing the SDK (`Composio`), managing tools and toolkits, handling authentication, executing tools, and integrating with AI frameworks through the provider system. This package serves as the central orchestration layer between developer applications and the Composio Backend API.

Sources: [ts/packages/core/src/composio.ts:1-728]()

## Package Structure & Platform-Specific Exports

The core package is organized into several key areas that work together to provide SDK functionality. Notably, it uses platform-specific conditional exports to support Node.js, Cloudflare Workers (`workerd`), and Edge runtimes.

```mermaid
graph TB
    subgraph "Package Entry Point"
        Index["src/index.ts<br/>Public API exports"]
    end
    
    subgraph "Core Class"
        Composio["Composio<br/>ts/packages/core/src/composio.ts<br/>Main SDK class"]
    end
    
    subgraph "Model Layer"
        Tools["Tools<br/>src/models/Tools.ts"]
        Toolkits["Toolkits<br/>src/models/Toolkits.ts"]
        Triggers["Triggers<br/>src/models/Triggers.ts"]
        ConnectedAccounts["ConnectedAccounts<br/>src/models/ConnectedAccounts.ts"]
        AuthConfigs["AuthConfigs<br/>src/models/AuthConfigs.ts"]
        Files["Files<br/>src/models/Files.ts"]
        ToolRouter["ToolRouter<br/>src/models/ToolRouter.ts"]
        Experimental["Experimental<br/>src/models/Experimental.ts"]
    end
    
    subgraph "Platform Specifics (#platform)"
        NodeExp["platform/node.ts"]
        WorkerExp["platform/workerd.ts"]
    end
    
    subgraph "Dependencies"
        Client["@composio/client"]
        Zod["zod"]
    end
    
    Index --> Composio
    Composio --> Tools
    Composio --> Toolkits
    Composio --> Triggers
    Composio --> ConnectedAccounts
    Composio --> Files
    Composio --> ToolRouter
    Composio --> Experimental
    
    Tools --> Client
    Tools --> Zod
    NodeExp --> Platform["Platform Interface<br/>src/platform/types.ts"]
    WorkerExp --> Platform
```
**Package Organization Diagram**

Sources: [ts/packages/core/src/composio.ts:1-41](), [ts/packages/core/src/platform/node.ts:1-127](), [ts/packages/core/src/platform/workerd.ts:1-115](), [ts/packages/core/src/platform/types.ts:1-96]()

### Platform-Specific Implementations

The package defines a `Platform` abstraction interface (`[ts/packages/core/src/platform/types.ts:5-96]()`) to handle environment-specific differences such as file system operations (`fs`, `os`, `path`). 

| Import Key | Node.js Implementation (`[ts/packages/core/src/platform/node.ts:1-127]()`) | Edge/Workerd Implementation (`[ts/packages/core/src/platform/workerd.ts:1-115]()`) |
|------------|------------------------------------------------------------------------|---------------------------------------------------------------------------------|
| `#platform` | Full Node.js `fs` / `os` / `path` bindings with case-sensitivity checks | Stub implementation throwing descriptive errors on filesystem access |
| `#files` | Node-specific file staging and upload/download handlers | Edge-compatible file upload handler |

Sources: [ts/packages/core/src/platform/node.ts:1-127](), [ts/packages/core/src/platform/workerd.ts:1-115](), [ts/packages/core/src/platform/types.ts:1-96]()

## Composio Client Class & Configuration (`ComposioConfig`)

The `Composio` class (defined in `[ts/packages/core/src/composio.ts:42-145]`) initializes the underlying `@composio/client` instance and mounts all feature models (`tools`, `toolkits`, `triggers`, `authConfigs`, `connectedAccounts`, `files`, etc.).

### Configuration Options (`ComposioConfig`)
- `apiKey`: The project API key sent as `x-api-key`. Falls back to `COMPOSIO_API_KEY` or CLI user config `~/.composio/user_data.json`. Passing `null` disables project-key authentication [ts/packages/core/src/composio.ts:42-61]().
- `userApiKey`: User API key (`uak_*`) for user-scoped endpoints, sent as `x-user-api-key` [ts/packages/core/src/composio.ts:71]().
- `orgApiKey`: Organization API key (`oak_*`) sent as `x-org-api-key` [ts/packages/core/src/composio.ts:82]().
- `orgId` & `projectId`: Nano IDs scoping requests via `x-org-id` and `x-project-id` headers [ts/packages/core/src/composio.ts:94-104]().
- `dangerouslyAllowAutoUploadDownloadFiles`: Opt-in flag to automatically stage/download files during tool execution [ts/packages/core/src/composio.ts:119]().
- `sensitiveFileUploadProtection`: Enables sensitive file path checks against credential-like patterns and denylists [ts/packages/core/src/composio.ts:127]().

Sources: [ts/packages/core/src/composio.ts:42-145]()

## Telemetry & Error Instrumentation

The core package includes a built-in telemetry transport (`TelemetryTransport`) that instruments SDK method calls, tracks durations, batches payloads, and dispatches metrics to the telemetry endpoint [ts/packages/core/src/telemetry/Telemetry.ts:39-169]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserAction["User invokes SDK method<br/>(e.g. composio.tools.execute())"]
    end
    
    subgraph "Code Entity Space"
        Inst["TelemetryTransport.instrument()<br/>ts/packages/core/src/telemetry/Telemetry.ts"]
        Batch["BatchProcessor<br/>ts/packages/core/src/telemetry/BatchProcessor.ts"]
        Service["TelemetryService.sendMetric()<br/>ts/packages/core/src/services/telemetry/TelemetryService.ts"]
        API["telemetry.composio.dev/v1/metrics/invocations"]
    end
    
    UserAction --> Inst
    Inst -->|"Push TelemetryPayload"| Batch
    Batch -->|"Batch flush (size/timer)"| Service
    Service -->|"POST with timeout"| API
```
**Telemetry Data Flow Diagram**

Sources: [ts/packages/core/src/telemetry/Telemetry.ts:39-169](), [ts/packages/core/src/telemetry/BatchProcessor.ts:1-77](), [ts/packages/core/src/services/telemetry/TelemetryService.ts:1-63]()

### Telemetry Classes
- `TelemetryTransport`: Instruments class instances via prototype method wrapping, recording execution duration, success/error status, and provider metadata [ts/packages/core/src/telemetry/Telemetry.ts:39-169]().
- `BatchProcessor`: Buffers telemetry items up to a maximum batch size or timeout before flushing via callback [ts/packages/core/test/telemetry/TelemetryService.test.ts:30-74]().
- `TelemetryService`: Dispatches batched payloads to `https://telemetry.composio.dev/v1` with a bounded timeout (`3_000` ms) using `AbortController` to prevent hanging edge or server processes [ts/packages/core/src/services/telemetry/TelemetryService.ts:1-63]().

Sources: [ts/packages/core/src/telemetry/Telemetry.ts:39-169](), [ts/packages/core/src/telemetry/BatchProcessor.ts:1-77](), [ts/packages/core/src/services/telemetry/TelemetryService.ts:1-63]()

## Foundations for Provider Packages

`@composio/core` defines the foundational provider type contracts and base classes (such as `BaseComposioProvider`) that framework-specific provider packages (`@composio/openai`, `@composio/anthropic`, `@composio/langchain`, etc.) extend to adapt Composio tool schemas into native framework representations.

Sources: [ts/packages/core/src/composio.ts:2-43]()

---

# Page: Provider Packages

# Provider Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/providers/claude_agent_sdk/README.md](python/providers/claude_agent_sdk/README.md)
- [python/providers/crewai/README.md](python/providers/crewai/README.md)
- [python/providers/openai_agents/README.md](python/providers/openai_agents/README.md)
- [ts/packages/core/CHANGELOG.md](ts/packages/core/CHANGELOG.md)
- [ts/packages/core/package.json](ts/packages/core/package.json)
- [ts/packages/providers/anthropic/CHANGELOG.md](ts/packages/providers/anthropic/CHANGELOG.md)
- [ts/packages/providers/anthropic/package.json](ts/packages/providers/anthropic/package.json)
- [ts/packages/providers/claude-agent-sdk/README.md](ts/packages/providers/claude-agent-sdk/README.md)
- [ts/packages/providers/claude-agent-sdk/package.json](ts/packages/providers/claude-agent-sdk/package.json)
- [ts/packages/providers/cloudflare/CHANGELOG.md](ts/packages/providers/cloudflare/CHANGELOG.md)
- [ts/packages/providers/cloudflare/package.json](ts/packages/providers/cloudflare/package.json)
- [ts/packages/providers/google/CHANGELOG.md](ts/packages/providers/google/CHANGELOG.md)
- [ts/packages/providers/google/package.json](ts/packages/providers/google/package.json)
- [ts/packages/providers/langchain/CHANGELOG.md](ts/packages/providers/langchain/CHANGELOG.md)
- [ts/packages/providers/langchain/package.json](ts/packages/providers/langchain/package.json)
- [ts/packages/providers/llamaindex/package.json](ts/packages/providers/llamaindex/package.json)
- [ts/packages/providers/mastra/CHANGELOG.md](ts/packages/providers/mastra/CHANGELOG.md)
- [ts/packages/providers/mastra/README.md](ts/packages/providers/mastra/README.md)
- [ts/packages/providers/mastra/package.json](ts/packages/providers/mastra/package.json)
- [ts/packages/providers/openai-agents/CHANGELOG.md](ts/packages/providers/openai-agents/CHANGELOG.md)
- [ts/packages/providers/openai-agents/README.md](ts/packages/providers/openai-agents/README.md)
- [ts/packages/providers/openai-agents/package.json](ts/packages/providers/openai-agents/package.json)
- [ts/packages/providers/openai/CHANGELOG.md](ts/packages/providers/openai/CHANGELOG.md)
- [ts/packages/providers/openai/README.md](ts/packages/providers/openai/README.md)
- [ts/packages/providers/openai/package.json](ts/packages/providers/openai/package.json)
- [ts/packages/providers/vercel/CHANGELOG.md](ts/packages/providers/vercel/CHANGELOG.md)
- [ts/packages/providers/vercel/README.md](ts/packages/providers/vercel/README.md)
- [ts/packages/providers/vercel/package.json](ts/packages/providers/vercel/package.json)
- [ts/packages/providers/vercel/src/index.ts](ts/packages/providers/vercel/src/index.ts)
- [ts/packages/providers/vercel/test/vercel.test.ts](ts/packages/providers/vercel/test/vercel.test.ts)

</details>



This page documents the TypeScript provider packages that integrate Composio with different AI frameworks (`openai`, `anthropic`, `vercel`, `langchain`, `mastra`, `openai-agents`, `cloudflare`, `google`, `claude-agent-sdk`, `llamaindex`). Each provider package adapts Composio tools to framework-specific formats, manages execution according to framework requirements, and is distributed as a separate npm package with synchronized versioning under the `@composio/*` namespace.

All TypeScript packages in the monorepo target Node.js `>=22.22.3` and are published as ESM-only packages [ts/packages/core/package.json:3-6](), [ts/packages/providers/mastra/CHANGELOG.md:47]().

---

## Overview & Architecture

Provider packages act as framework-specific adapters wrapping `@composio/core` functionality. They handle schema transformations, argument normalization, and execution routing.

**Provider Catalog Summary:**

| Package Name | Type | Key Framework / Target | Primary Role |
|--------------|------|------------------------|--------------|
| `@composio/openai` | Non-Agentic | `openai` | Formats static tool schemas for OpenAI API calls. |
| `@composio/anthropic` | Non-Agentic | `@anthropic-ai/sdk` | Provides schemas for Anthropic Claude, including MCP integration. |
| `@composio/google` | Non-Agentic | `@google/genai` | Google GenAI / Gemini provider integration. |
| `@composio/vercel` | Agentic | `ai` (Vercel AI SDK v6/v7) | Returns AI SDK-compatible tools for Vercel agents. |
| `@composio/langchain` | Agentic | `@langchain/core` | Returns executable `StructuredTool` instances. |
| `@composio/mastra` | Agentic | `@mastra/core` | Mastra framework integration with schema compatibility helpers. |
| `@composio/openai-agents` | Agentic | `@openai/agents` | OpenAI Agents SDK integration with strict output validation. |
| `@composio/cloudflare` | Platform | `@cloudflare/workers-types` | Cloudflare Workers edge runtime adaptation. |
| `@composio/claude-agent-sdk` | Agentic | Claude Agent SDK | Specialized agent execution bindings. |
| `@composio/llamaindex` | Agentic | LlamaIndex TS | Connects Composio tools to LlamaIndex agents. |

Sources: [ts/packages/core/package.json:1-162](), [ts/packages/providers/mastra/package.json:1-64](), [ts/packages/providers/vercel/package.json:1-55]()

---

## Package Structure & Organization

All provider packages reside in `ts/packages/providers/` and follow a standardized build layout using `tsdown` [ts/packages/providers/mastra/package.json:1-40](), [ts/packages/providers/vercel/package.json:1-38]().

```mermaid
graph TB
    subgraph "MonorepoRoot["composio/"]"
        Root["composio/"]
    end
    
    subgraph "ProvidersDir["ts/packages/providers/"]"
        ProvidersDir --> OpenAI["openai/"]
        ProvidersDir --> Vercel["vercel/"]
        ProvidersDir --> Mastra["mastra/"]
        ProvidersDir --> LangChain["langchain/"]
    end
    
    subgraph "Core["ts/packages/core/"]"
        CorePkg["@composio/core"]
    end
    
    Root --> ProvidersDir
    Root --> CorePkg
    OpenAI -.->|peerDependency| CorePkg
    Vercel -.->|peerDependency| CorePkg
    Mastra -.->|peerDependency| CorePkg
    LangChain -.->|peerDependency| CorePkg
```

Sources: [ts/packages/providers/openai/package.json:1-54](), [ts/packages/providers/mastra/package.json:1-64]()

---

## Technical Implementation & Data Flow

### Bridging Natural Language to Code Entities (Schema & Provider Resolution)

The diagram below maps natural language user inputs down to specific code entities within `@composio/core` and framework provider packages during tool discovery and schema binding.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace["Natural Language Space"]
        UserPrompt["UserPrompt: 'Send an email via Gmail'"]
    end

    subgraph "FrameworkSpace["Framework Space"]
        AgentRuntime["AI Agent / LLM Runtime"]
        FrameworkSchema["Framework Tool Schema"]
    end

    subgraph "CodeEntitySpace["Code Entity Space (Composio)"]
        OpenAIProvider["OpenAIProvider (ts/packages/providers/openai/src/index.ts)"]
        VercelProvider["VercelProvider (ts/packages/providers/vercel/src/index.ts)"]
        MastraProvider["MastraProvider (ts/packages/providers/mastra/src/index.ts)"]
        BaseProvider["BaseProvider (ts/packages/core/src/provider/BaseProvider.ts)"]
        ToolsRegistry["Tools API Client (composio.tools)"]
        ToolEntity["Tool Entity (src/types/tool.types.ts)"]
    end

    UserPrompt --> AgentRuntime
    AgentRuntime --> FrameworkSchema
    OpenAIProvider -->|extends| BaseProvider
    VercelProvider -->|extends| BaseProvider
    MastraProvider -->|extends| BaseProvider
    BaseProvider -->|fetches| ToolsRegistry
    ToolsRegistry -->|returns| ToolEntity
    OpenAIProvider -->|wrapTool()| FrameworkSchema
    VercelProvider -->|wrapTool()| FrameworkSchema
    MastraProvider -->|wrapTool()| FrameworkSchema
```

Sources: [ts/packages/providers/vercel/src/index.ts](), [ts/packages/core/package.json:1-162]()

### Argument Normalization & Schema Dereferencing Pipeline

When models invoke tools, arguments are occasionally returned as JSON strings instead of structured objects (especially in multi-execute scenarios). Provider packages route all inputs through core sanitization utilities [ts/packages/providers/mastra/CHANGELOG.md:63-76]().

```mermaid
graph TD
    subgraph "ExecutionPipeline["Tool Execution Pipeline"]
        ModelOutput["Model Tool Call Output"]
        NormalizeFn["normalizeToolArguments() (ts/packages/core/src/utils/)"]
        DereferenceFn["dereferenceJsonSchema() (ts/packages/core/src/utils/)"]
        StrictFn["toStrictJsonSchema() (ts/packages/providers/vercel/)"]
        ToolExecution["Session Tool Execution API"]
    end

    ModelOutput -->|raw payload| NormalizeFn
    NormalizeFn -->|parsed object| DereferenceFn
    DereferenceFn -->|resolved refs| StrictFn
    StrictFn -->|validated schema| ToolExecution
```

Sources: [ts/packages/providers/mastra/CHANGELOG.md:57-76](), [ts/packages/providers/vercel/CHANGELOG.md:7-33]()

---

## Detailed Provider Specifications

### 1. @composio/openai
- **Role:** Non-agentic provider formatting static tool definitions for OpenAI's `tools` parameter.
- **Peer Dependencies:** `@composio/core` (`>=0.10.0 <1.0.0`), `openai` (`^6.49.0 || ^7.0.0`) [ts/packages/providers/openai/package.json:42-45]().
- **Implementation Highlights:** Returns tool specifications matching OpenAI function calling schemas with native support for `$defs`/`$ref` validation.

Sources: [ts/packages/providers/openai/package.json:1-54]()

### 2. @composio/anthropic
- **Role:** Non-agentic provider formatting tools for Claude API integrations and Model Context Protocol (MCP) servers.
- **Peer Dependencies:** `@composio/core` (`>=0.10.0 <1.0.0`), `@anthropic-ai/sdk` [ts/packages/providers/anthropic/package.json:46-49]().

Sources: [ts/packages/providers/anthropic/package.json:1-57]()

### 3. @composio/vercel
- **Role:** Agentic provider integrating with the Vercel AI SDK (`ai` v6/v7) [ts/packages/providers/vercel/CHANGELOG.md:44]().
- **Peer Dependencies:** `@composio/core` (`>=0.10.0 <1.0.0`), `ai` (`^6.0.0 || ^7.0.0`) [ts/packages/providers/vercel/package.json:42-45]().
- **Key Features:** Passes raw JSON Schema to the AI SDK via `jsonSchema()` retaining keywords like `format: "binary"`, `default`, and `examples` [ts/packages/providers/vercel/CHANGELOG.md:7]().

Sources: [ts/packages/providers/vercel/package.json:1-55](), [ts/packages/providers/vercel/CHANGELOG.md:1-49]()

### 4. @composio/langchain
- **Role:** Agentic provider converting Composio tools into LangChain `StructuredTool` instances.
- **Peer Dependencies:** `@composio/core` (`>=0.10.0 <1.0.0`), `@langchain/core` (`^1.1.4`) [ts/packages/providers/langchain/package.json:42-45]().

Sources: [ts/packages/providers/langchain/package.json:1-55]()

### 5. @composio/mastra
- **Role:** Agentic provider for Mastra v1 workflows [ts/packages/providers/mastra/package.json:1-64]().
- **Peer Dependencies:** `@composio/core` (`>=0.10.0 <1.0.0`), `@mastra/core` (`^1.46.0`), `zod` (`^3.25 || ^4`) [ts/packages/providers/mastra/package.json:47-51]().
- **Key Implementation Details:** Includes `dereferenceJsonSchema` to resolve internal `$ref` pointers (e.g., `#/$defs/...`) and degrades unresolvable references to permissive sentinel object schemas with logging and telemetry events [ts/packages/providers/mastra/CHANGELOG.md:57-61]().

Sources: [ts/packages/providers/mastra/package.json:1-64](), [ts/packages/providers/mastra/CHANGELOG.md:1-65]()

### 6. @composio/openai-agents
- **Role:** Agentic provider for the OpenAI Agents SDK [ts/packages/providers/openai-agents/package.json:1-56]().
- **Peer Dependencies:** `@composio/core`, `@openai/agents`, `zod` [ts/packages/providers/openai-agents/package.json:42-46]().

Sources: [ts/packages/providers/openai-agents/package.json:1-56]()

### 7. @composio/cloudflare
- **Role:** Platform provider adapting Composio execution for Cloudflare Workers edge runtimes (`workerd`) [ts/packages/providers/cloudflare/package.json:1-53]().
- **Peer Dependencies:** `@cloudflare/workers-types`, `@composio/core` [ts/packages/providers/cloudflare/package.json:42-45]().

Sources: [ts/packages/providers/cloudflare/package.json:1-53]()

### 8. Additional Providers (Google, Claude Agent SDK, LlamaIndex)
- **@composio/google:** Integrates Google GenAI SDK (`@google/genai`) [ts/packages/providers/google/package.json:1-57]().
- **@composio/claude-agent-sdk:** Specialized bindings for Claude agent execution flows.
- **@composio/llamaindex:** Connects tool registries to LlamaIndex agent loops.

Sources: [ts/packages/providers/google/package.json:1-57]()

---

## Peer Dependency Management & Version Synchronization

All provider packages declare `@composio/core` as a peer dependency with synchronized version bounds and use `workspace:*` for local development references [ts/packages/providers/mastra/package.json:47-53](). This ensures identical runtime behavior across packages while permitting Turborepo monorepo caching.

Sources: [ts/packages/providers/mastra/package.json:1-64](), [ts/packages/providers/vercel/package.json:1-55]()

---

# Page: Tools Management & Execution

# Tools Management & Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/composio/client/__init__.py](python/composio/client/__init__.py)
- [python/composio/core/models/tools.py](python/composio/core/models/tools.py)
- [python/tests/conftest.py](python/tests/conftest.py)
- [python/tests/test_auto_upload_download_files.py](python/tests/test_auto_upload_download_files.py)
- [python/tests/test_client_errors.py](python/tests/test_client_errors.py)
- [python/tests/test_cross_sdk_compatibility.py](python/tests/test_cross_sdk_compatibility.py)
- [python/tests/test_mcp.py](python/tests/test_mcp.py)
- [python/tests/test_no_retry_writes.py](python/tests/test_no_retry_writes.py)
- [python/tests/test_tool_execution.py](python/tests/test_tool_execution.py)
- [ts/packages/core/src/models/MCP.ts](ts/packages/core/src/models/MCP.ts)
- [ts/packages/core/src/models/Toolkits.ts](ts/packages/core/src/models/Toolkits.ts)
- [ts/packages/core/src/models/Tools.ts](ts/packages/core/src/models/Tools.ts)
- [ts/packages/core/src/types/mcp.types.ts](ts/packages/core/src/types/mcp.types.ts)
- [ts/packages/core/src/types/tool.types.ts](ts/packages/core/src/types/tool.types.ts)
- [ts/packages/core/src/utils/transformers/mcp.ts](ts/packages/core/src/utils/transformers/mcp.ts)
- [ts/packages/core/test/models/mcp.test.ts](ts/packages/core/test/models/mcp.test.ts)
- [ts/packages/core/test/models/toolkits.test.ts](ts/packages/core/test/models/toolkits.test.ts)
- [ts/packages/core/test/tools/tools.test.ts](ts/packages/core/test/tools/tools.test.ts)
- [ts/packages/core/test/utils/mocks/client.mock.ts](ts/packages/core/test/utils/mocks/client.mock.ts)
- [ts/packages/core/test/utils/transformers/mcp.test.ts](ts/packages/core/test/utils/transformers/mcp.test.ts)

</details>



This page documents the TypeScript SDK's tool management system, covering tool discovery, retrieval with filters, schema processing, schema caching, error handling, and the execution pipeline. It details how the SDK bridges high-level AI framework requirements with the Composio backend API using the `Tools` class and the `BaseComposioProvider` generic type system.

---

## 1. Tools Management Architecture & Generic Provider Integration

The `Tools` class in `@composio/core` is the central coordinator for tool operations [ts/packages/core/src/models/Tools.ts:114-118](). It is generic over tool collections, individual tools, and provider types, tying together the `ComposioClient`, local custom tools, and framework-specific adapters.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_CLIENT["Client Initialization"]
        NL_PROVIDER["AI Framework Integration"]
    end

    subgraph "Code Entity Space"
        T_CLASS["Tools<TToolCollection, TTool, TProvider> <ts/packages/core/src/models/Tools.ts:114-118>"]
        CLIENT["ComposioClient <ts/packages/core/src/models/Tools.ts:119>"]
        PROVIDER["TProvider extends BaseComposioProvider <ts/packages/core/src/models/Tools.ts:116>"]
        EXEC_FN["createExecuteFnForProviders() <ts/packages/core/src/models/Tools.ts:167>"]
    end

    NL_CLIENT --> T_CLASS
    NL_PROVIDER --> PROVIDER
    T_CLASS --> CLIENT
    T_CLASS --> PROVIDER
    T_CLASS --> EXEC_FN
    EXEC_FN --> PROVIDER
```

**Tools Class Generic Architecture**

**Sources**: [ts/packages/core/src/models/Tools.ts:114-168]()

---

## 2. Tool Retrieval, Filtering & Schema Caching

The SDK provides methods to fetch tools based on slugs, toolkits, or search queries, normalizing snake_case API responses into camelCase TypeScript objects.

### Filtering and Parameter Normalization

The `getRawComposioTools` method maps high-level filter objects to API parameters. Raw tool parameters (such as `input_parameters` and `output_parameters`) are normalized via `normalizeRawToolParameters` to handle empty objects or null values returned by MCP-backed toolkits [ts/packages/core/src/models/Tools.ts:96-101]().

| Filter Property | API Parameter | Behavior |
|-----------------|---------------|----------|
| `tools` | `tool_slugs` | Comma-separated string of slugs [ts/packages/core/test/tools/tools.test.ts:83-83]() |
| `toolkits` | `toolkit_slug` | Filters by toolkit; defaults to `important: 'true'` [ts/packages/core/test/tools/tools.test.ts:103-106]() |
| `search` | `query` | Text search across tools [ts/packages/core/test/tools/tools.test.ts:155-155]() |
| `important` | `important` | Explicitly include/exclude important tools [ts/packages/core/test/tools/tools.test.ts:116-116]() |
| `scopes` | `scopes` | Filters by fine-grained permission scopes [ts/packages/core/test/tools/tools.test.ts:179-179]() |

**Sources**: [ts/packages/core/src/models/Tools.ts:96-101](), [ts/packages/core/test/tools/tools.test.ts:54-212]()

### TTL-Based Schema Caching

To optimize performance during execution, `Tools` maintains an in-memory cache (`executeToolSchemas`) for fetched tool schemas [ts/packages/core/src/models/Tools.ts:135-140](). It distinguishes between TTLs for `latest` versions versus pinned toolkit versions:
*   `LATEST_TOOL_SCHEMA_TTL_MS`: 5 minutes (`5 * 60 * 1000`) [ts/packages/core/src/models/Tools.ts:104-104]()
*   `PINNED_TOOL_SCHEMA_TTL_MS`: 60 minutes (`60 * 60 * 1000`) [ts/packages/core/src/models/Tools.ts:106-106]()
*   `MAX_CACHED_TOOL_SCHEMAS`: Maximum of 500 cached schemas per `Tools` instance [ts/packages/core/src/models/Tools.ts:108-108]()

**Sources**: [ts/packages/core/src/models/Tools.ts:103-108]()

---

## 3. Execution Pipeline & Error Handling

The execution pipeline handles parameter validation, file uploads, and routing between native Composio tools and local Custom Tools.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Tools as "Tools.execute() <ts/packages/core/src/models/Tools.ts:165>"
    participant Cache as "executeToolSchemas <ts/packages/core/src/models/Tools.ts:140>"
    participant Transport as "client.without_retries <python/tests/test_no_retry_writes.py:84>"
    participant API as "Composio API"

    Agent->>Tools: "execute(slug, args)"
    Tools->>Cache: "Check cached tool schemas"
    alt Schema Cache Miss
        Tools->>API: "Fetch tool schema"
    end
    Tools->>Transport: "Route write execution without retries"
    Transport->>API: "POST /tool-router/session/execute"
    API-->>Tools: "ToolExecuteResponse"
    Tools-->>Agent: "Execution Result"
```

**Tool Execution and Retry-Disabled Transport Flow**

**Sources**: [ts/packages/core/src/models/Tools.ts:140-165](), [python/tests/test_no_retry_writes.py:84-90]()

### Retry Safety and Write Operations

Tool executions and proxied write operations are strictly non-retriable. Because a POST timeout while the backend is processing can risk duplicate side effects (e.g., sending an email twice), all execution paths route through a zero-retry client instance (`client.without_retries`) [python/tests/test_no_retry_writes.py:1-11]().

### Error Handling

The execution layer maps backend status codes and validation failures into domain-specific errors [ts/packages/core/src/models/Tools.ts:44-51]():
*   `ComposioToolNotFoundError`: Thrown when a requested tool slug does not exist.
*   `ComposioToolFetchError`: Raised on network or fetch failures during schema retrieval.
*   `ComposioToolFetchRateLimitError`: Thrown when API rate limits are exceeded during tool discovery.
*   `ComposioToolVersionRequiredError`: Raised when a tool version constraint is mandatory but omitted.
*   `ValidationError`: Thrown when input arguments fail Zod schema validation.

**Sources**: [ts/packages/core/src/models/Tools.ts:43-51]()

---

## 4. Tool Router & Session Execution

When operating inside a managed session, `Tools` handles paginated tool listing through the Tool Router endpoint, enforcing a strict page limit (`TOOL_ROUTER_SESSION_TOOLS_PAGE_LIMIT = 500`) to retrieve large tool catalogs [ts/packages/core/src/models/Tools.ts:74-74]().

**Sources**: [ts/packages/core/src/models/Tools.ts:74-74]()

---

## 5. Schema Processing & Validation

The SDK uses `zod` (v3) for strict internal parameter validation and schema transformations [ts/packages/core/src/types/tool.types.ts:1-5](). 

| Schema Validator | Target | Purpose |
|------------------|--------|---------|
| `ParametersSchema` | Input/Output parameters | Preprocesses schemas via `deduplicateJsonSchemaRequiredArrays` and accepts complex types like `patternProperties` and `$defs` [ts/packages/core/src/types/tool.types.ts:134-174]() |
| `JSONSchemaPropertySchema` | Individual property nodes | Validates recursive JSON Schema definitions including `file_uploadable` and `file_downloadable` flags [ts/packages/core/src/types/tool.types.ts:77-131]() |
| `ToolSchema` | Tool metadata | Validates the complete structure of a tool definition [ts/packages/core/src/types/tool.types.ts:182-185]() |

**Sources**: [ts/packages/core/src/types/tool.types.ts:77-185]()

---

# Page: Sessions & Authentication

# Sessions & Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/composio/core/models/custom_tool.py](python/composio/core/models/custom_tool.py)
- [python/composio/core/models/custom_tool_types.py](python/composio/core/models/custom_tool_types.py)
- [python/composio/core/models/session_context.py](python/composio/core/models/session_context.py)
- [python/composio/core/models/tool_router.py](python/composio/core/models/tool_router.py)
- [python/composio/core/models/tool_router_session.py](python/composio/core/models/tool_router_session.py)
- [python/tests/test_custom_tools.py](python/tests/test_custom_tools.py)
- [python/tests/test_tool_router.py](python/tests/test_tool_router.py)
- [ts/e2e-tests/runtimes/node/custom-tools/e2e.test.ts](ts/e2e-tests/runtimes/node/custom-tools/e2e.test.ts)
- [ts/e2e-tests/runtimes/node/custom-tools/fixtures/index.mjs](ts/e2e-tests/runtimes/node/custom-tools/fixtures/index.mjs)
- [ts/packages/core/src/errors/ConnectedAccountsErrors.ts](ts/packages/core/src/errors/ConnectedAccountsErrors.ts)
- [ts/packages/core/src/experimental/index.ts](ts/packages/core/src/experimental/index.ts)
- [ts/packages/core/src/lib/toolRouterParams.ts](ts/packages/core/src/lib/toolRouterParams.ts)
- [ts/packages/core/src/models/AuthConfigs.ts](ts/packages/core/src/models/AuthConfigs.ts)
- [ts/packages/core/src/models/AuthScheme.ts](ts/packages/core/src/models/AuthScheme.ts)
- [ts/packages/core/src/models/ConnectedAccounts.ts](ts/packages/core/src/models/ConnectedAccounts.ts)
- [ts/packages/core/src/models/CustomTool.ts](ts/packages/core/src/models/CustomTool.ts)
- [ts/packages/core/src/models/SessionContext.ts](ts/packages/core/src/models/SessionContext.ts)
- [ts/packages/core/src/models/ToolRouter.ts](ts/packages/core/src/models/ToolRouter.ts)
- [ts/packages/core/src/models/ToolRouterSession.ts](ts/packages/core/src/models/ToolRouterSession.ts)
- [ts/packages/core/src/types/authConfigs.types.ts](ts/packages/core/src/types/authConfigs.types.ts)
- [ts/packages/core/src/types/connectedAccountAuthStates.types.ts](ts/packages/core/src/types/connectedAccountAuthStates.types.ts)
- [ts/packages/core/src/types/connectedAccounts.types.ts](ts/packages/core/src/types/connectedAccounts.types.ts)
- [ts/packages/core/src/types/customTool.types.ts](ts/packages/core/src/types/customTool.types.ts)
- [ts/packages/core/src/types/toolRouter.types.ts](ts/packages/core/src/types/toolRouter.types.ts)
- [ts/packages/core/src/utils/transformers/authConfigs.ts](ts/packages/core/src/utils/transformers/authConfigs.ts)
- [ts/packages/core/src/utils/transformers/connectedAccounts.ts](ts/packages/core/src/utils/transformers/connectedAccounts.ts)
- [ts/packages/core/test/AuthConfigs/AuthScheme.test.ts](ts/packages/core/test/AuthConfigs/AuthScheme.test.ts)
- [ts/packages/core/test/AuthConfigs/authConfigs.test.ts](ts/packages/core/test/AuthConfigs/authConfigs.test.ts)
- [ts/packages/core/test/connectedAccounts/connectedAccounts.test.ts](ts/packages/core/test/connectedAccounts/connectedAccounts.test.ts)
- [ts/packages/core/test/lib/toolRouterParams.test.ts](ts/packages/core/test/lib/toolRouterParams.test.ts)
- [ts/packages/core/test/models/customTool.test.ts](ts/packages/core/test/models/customTool.test.ts)
- [ts/packages/core/test/models/customToolRouting.test.ts](ts/packages/core/test/models/customToolRouting.test.ts)
- [ts/packages/core/test/models/toolRouter.test.ts](ts/packages/core/test/models/toolRouter.test.ts)
- [ts/packages/core/test/utils/mocks/data.mock.ts](ts/packages/core/test/utils/mocks/data.mock.ts)

</details>



## Purpose & Scope
This page details session management and authentication flows in the Composio TypeScript SDK (`@composio/core`) and its Python counterpart (`composio`). It explains user-scoped session creation via `ToolRouterSession`, authentication flows, Connect Link generation (`ConnectedAccounts`), connected account management, ACL-based sharing, and how credentials flow through tool execution.

---

## Session Management & `ToolRouterSession`

The Composio SDK supports user-scoped, isolated sessions via `ToolRouterSession` (created via `composio.sessions.create()` or `composio.create()`). Sessions manage sandbox execution, toolkit filtering, presets, multi-account bindings, and hosted Model Context Protocol (MCP) endpoints.

### Creating Sessions & Configuration

When creating a session, you specify user identification and policy configurations such as `toolkits`, `manageConnections`, `sandbox`, and `experimental` local tools/toolkits.

```typescript
import { Composio } from '@composio/core';

const composio = new Composio();
const session = await composio.sessions.create('user_123', {
  toolkits: ['gmail', 'slack'],
  manageConnections: { enable: true },
  sandbox: { enable: true, sandboxSize: 'standard' }
});

console.log(session.mcp.url);
```
Sources: [ts/packages/core/src/models/ToolRouter.ts:1-19](), [ts/packages/core/src/types/toolRouter.types.ts:48-92]()

**Code Entity Mapping: Session Creation Flow**

```mermaid
graph TB
    subgraph "Code Entity Space"
        ComposioClient["composio.sessions.create()"]
        ToolRouterClass["ToolRouter.create()"]
        SessionClass["ToolRouterSession"]
        MCPConfig["buildMCPServerConfig()"]
    end

    subgraph "Data & Backend"
        CreateParams["SessionCreateParams"]
        BackendAPI["composioClient.toolRouter.session.create()"]
        MCPEndpoint["ToolRouterMCPServerConfig"]
    end

    ComposioClient --> ToolRouterClass
    ToolRouterClass --> CreateParams
    CreateParams --> BackendAPI
    BackendAPI --> SessionClass
    SessionClass --> MCPConfig
    MCPConfig --> MCPEndpoint
```
Sources: [ts/packages/core/src/models/ToolRouter.ts:130-183](), [ts/packages/core/src/models/ToolRouterSession.ts:142-160]()

---

## Connected Accounts & Authentication Flows

Connected accounts represent authenticated user connections to external integrations. The `ConnectedAccounts` class (`ConnectedAccounts.ts`) and `ToolRouterSession.authorize()` manage these links.

### Connection Lifecycle & Statuses
Connections adhere to a strict state machine defined in `ConnectedAccountStatuses`:

| Status | Description |
|--------|-------------|
| `INITIALIZING` | Connection setup has started. |
| `INITIATED` | OAuth redirect URL generated; awaiting user authorization. |
| `ACTIVE` | Connection is successful and valid. |
| `FAILED` | Connection attempt failed. |
| `EXPIRED` | Credentials have expired and need a refresh. |
| `REVOKED` | User or provider has revoked access. |

Sources: [ts/packages/core/src/types/connectedAccounts.types.ts:8-25]()

### Creating Connections: `initiate` vs. `link`
1. **`initiate(userId, authConfigId, options)`**: Used for non-OAuth schemes (API Key, Basic Auth) or custom OAuth apps. 
   - *Deprecation Warning*: Deprecated for Composio-managed OAuth and throws `ComposioLegacyConnectedAccountsEndpointRetiredError` post-cutover.
2. **`link(userId, authConfigId, options)`**: The recommended method for all redirectable schemes. It returns a `ConnectionRequest` object with a `redirectUrl`.

```typescript
const connection = await composio.connectedAccounts.link('user_123', 'github_auth_id');
console.log('Auth URL:', connection.redirectUrl);
const activeAccount = await connection.waitForConnection({ timeout: 60000 });
```
Sources: [ts/packages/core/src/models/ConnectedAccounts.ts:112-250]()

**Code Entity Mapping: Connected Account Linking**

```mermaid
graph TD
    subgraph "Code Entity Space"
        ConnectedAccountsClass["ConnectedAccounts.link()"]
        ConnectionRequestClass["ConnectionRequest"]
        WaitForConnection["waitForConnection()"]
    end

    subgraph "External API & Client"
        LinkClient["client.link.create()"]
        PollEndpoint["GET /v3/connected_accounts/{id}"]
    end

    ConnectedAccountsClass --> LinkClient
    LinkClient --> ConnectionRequestClass
    ConnectionRequestClass --> WaitForConnection
    WaitForConnection --> PollEndpoint
```
Sources: [ts/packages/core/src/models/ConnectedAccounts.ts:227-260](), [ts/packages/core/src/models/ConnectionRequest.ts:1-50]()

---

## Connection Sharing & ACL (Experimental)

The SDK supports `SHARED` accounts accessible by multiple users governed by an Access Control List (`ConnectedAccountAclConfigSchema`).

**ACL Resolution Rules (Deny-Wins Hierarchy):**
1. If `userId` is present in `notAllowedUserIds` $\rightarrow$ **DENY**
2. If `allowAllUsers === true` $\rightarrow$ **ALLOW**
3. If `userId` is present in `allowedUserIds` $\rightarrow$ **ALLOW**
4. Otherwise $\rightarrow$ **DENY** (Deny-by-default)

Sources: [ts/packages/core/src/types/connectedAccounts.types.ts:31-97]()

---

## Authentication in Tool Execution

When tools are executed (`tools.execute()` or `session.execute()`), credentials are resolved via explicit or implicit mappings.

### Resolution Hierarchy
1. **`connectedAccountId`**: Binds execution to a specific pre-authenticated account ID.
2. **`customAuthParams`**: Injects raw request headers or base URLs directly (bypassing stored accounts).
3. **`userId`**: Resolves active user connections automatically via the backend.

```typescript
await composio.tools.execute('TOOL_SLUG', {
  customAuthParams: {
    parameters: [{ in: 'header', name: 'Authorization', value: 'Bearer token...' }],
    baseURL: 'https://api.custom-instance.com'
  }
});
```
Sources: [ts/packages/core/src/models/Tools.ts:756-789](), [ts/packages/core/src/types/tool.types.ts:256-318]()

**Code Entity Mapping: Tool Execution Credential Resolution**

```mermaid
graph TD
    subgraph "Code Entity Space"
        ToolsExecute["Tools.execute()"]
        ExecuteComposioTool["executeComposioTool()"]
    end

    subgraph "Auth Context"
        ConnectedId["connectedAccountId"]
        CustomAuth["customAuthParams"]
        UserId["userId"]
    end

    subgraph "Backend API"
        ClientToolsExecute["composioClient.tools.execute()"]
    end

    ToolsExecute --> ExecuteComposioTool
    ExecuteComposioTool --> ConnectedId
    ExecuteComposioTool --> CustomAuth
    ExecuteComposioTool --> UserId
    ConnectedId & CustomAuth & UserId --> ClientToolsExecute
```
Sources: [ts/packages/core/src/models/Tools.ts:756-789]()

---

## Error Handling

| Error Class | Trigger Condition |
|-------------|-------------------|
| `ComposioConnectedAccountNotFoundError` | No connection found for the given user/toolkit. |
| `ComposioMultipleConnectedAccountsError` | Multiple active accounts found when a single one was required. |
| `ComposioSharedAccessDeniedError` | User attempted to use a `SHARED` account failing ACL checks. |
| `ComposioAclOnlyForSharedError` | Attempted to configure ACL settings on a `PRIVATE` account. |

Sources: [ts/packages/core/src/errors/ConnectedAccountsErrors.ts:13-104]()

---

## Sources
- [ts/packages/core/src/models/ToolRouter.ts:1-183]()
- [ts/packages/core/src/models/ToolRouterSession.ts:1-160]()
- [ts/packages/core/src/types/toolRouter.types.ts:48-92]()
- [ts/packages/core/src/models/ConnectedAccounts.ts:112-260]()
- [ts/packages/core/src/types/connectedAccounts.types.ts:8-97]()
- [ts/packages/core/src/models/Tools.ts:756-789]()
- [ts/packages/core/src/types/tool.types.ts:256-318]()
- [ts/packages/core/src/errors/ConnectedAccountsErrors.ts:13-104]()

---

# Page: Schema Conversion Packages

# Schema Conversion Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/composio/core/provider/_openai_responses.py](python/composio/core/provider/_openai_responses.py)
- [python/composio/utils/strict_schema.py](python/composio/utils/strict_schema.py)
- [python/providers/openai/composio_openai/__init__.py](python/providers/openai/composio_openai/__init__.py)
- [python/providers/openai/composio_openai/provider.py](python/providers/openai/composio_openai/provider.py)
- [python/tests/fixtures/json-schema-conversion/strict-cases.json](python/tests/fixtures/json-schema-conversion/strict-cases.json)
- [python/tests/test_schema_pattern_redos.py](python/tests/test_schema_pattern_redos.py)
- [python/tests/test_strict_schema.py](python/tests/test_strict_schema.py)
- [python/tests/test_strict_schema_properties.py](python/tests/test_strict_schema_properties.py)
- [ts/examples/tools/src/tool-conversion.ts](ts/examples/tools/src/tool-conversion.ts)
- [ts/packages/cli/test/src/services/tool-input-validation.test.ts](ts/packages/cli/test/src/services/tool-input-validation.test.ts)
- [ts/packages/core/src/index.ts](ts/packages/core/src/index.ts)
- [ts/packages/core/src/utils/jsonSchema.ts](ts/packages/core/src/utils/jsonSchema.ts)
- [ts/packages/core/test/fixtures/json-schema-conversion/generate-strict-cases.mjs](ts/packages/core/test/fixtures/json-schema-conversion/generate-strict-cases.mjs)
- [ts/packages/core/test/fixtures/json-schema-conversion/strict-cases.json](ts/packages/core/test/fixtures/json-schema-conversion/strict-cases.json)
- [ts/packages/core/test/utils/jsonSchema.strict.property.test.ts](ts/packages/core/test/utils/jsonSchema.strict.property.test.ts)
- [ts/packages/core/test/utils/jsonSchema.strict.test.ts](ts/packages/core/test/utils/jsonSchema.strict.test.ts)
- [ts/packages/core/test/utils/jsonSchema.test.ts](ts/packages/core/test/utils/jsonSchema.test.ts)
- [ts/packages/json-schema-to-effect-schema/src/index.ts](ts/packages/json-schema-to-effect-schema/src/index.ts)
- [ts/packages/json-schema-to-effect-schema/test/json-schema-to-effect-schema.test.ts](ts/packages/json-schema-to-effect-schema/test/json-schema-to-effect-schema.test.ts)
- [ts/packages/json-schema-to-zod/src/index.ts](ts/packages/json-schema-to-zod/src/index.ts)
- [ts/packages/json-schema-to-zod/src/parsers/parse-object.ts](ts/packages/json-schema-to-zod/src/parsers/parse-object.ts)
- [ts/packages/json-schema-to-zod/src/parsers/parse-schema.ts](ts/packages/json-schema-to-zod/src/parsers/parse-schema.ts)
- [ts/packages/json-schema-to-zod/src/parsers/parse-string.ts](ts/packages/json-schema-to-zod/src/parsers/parse-string.ts)
- [ts/packages/json-schema-to-zod/src/parsers/parse-typeless-constraints.ts](ts/packages/json-schema-to-zod/src/parsers/parse-typeless-constraints.ts)
- [ts/packages/json-schema-to-zod/src/utils/compile-pattern.ts](ts/packages/json-schema-to-zod/src/utils/compile-pattern.ts)
- [ts/packages/json-schema-to-zod/src/utils/its.ts](ts/packages/json-schema-to-zod/src/utils/its.ts)
- [ts/packages/json-schema-to-zod/src/utils/linear-pattern.ts](ts/packages/json-schema-to-zod/src/utils/linear-pattern.ts)
- [ts/packages/json-schema-to-zod/src/utils/unicode-pattern.ts](ts/packages/json-schema-to-zod/src/utils/unicode-pattern.ts)
- [ts/packages/json-schema-to-zod/src/whole-schema-validation.ts](ts/packages/json-schema-to-zod/src/whole-schema-validation.ts)
- [ts/packages/json-schema-to-zod/test/__snapshots__/v3-output-fingerprint.test.ts.snap](ts/packages/json-schema-to-zod/test/__snapshots__/v3-output-fingerprint.test.ts.snap)
- [ts/packages/json-schema-to-zod/test/compile-pattern.test.ts](ts/packages/json-schema-to-zod/test/compile-pattern.test.ts)
- [ts/packages/json-schema-to-zod/test/json-to-zod.test.ts](ts/packages/json-schema-to-zod/test/json-to-zod.test.ts)
- [ts/packages/json-schema-to-zod/test/linear-pattern.test.ts](ts/packages/json-schema-to-zod/test/linear-pattern.test.ts)
- [ts/packages/json-schema-to-zod/test/property-semantics.test.ts](ts/packages/json-schema-to-zod/test/property-semantics.test.ts)
- [ts/packages/json-schema-to-zod/test/semantic-regressions.test.ts](ts/packages/json-schema-to-zod/test/semantic-regressions.test.ts)
- [ts/packages/json-schema-to-zod/test/unicode-pattern.test.ts](ts/packages/json-schema-to-zod/test/unicode-pattern.test.ts)
- [ts/packages/providers/langchain/test/langchain.test.ts](ts/packages/providers/langchain/test/langchain.test.ts)

</details>



This page details the architecture and implementation of schema conversion, dereferencing, sanitization, and strict transformation utilities within the Composio monorepo. These packages bridge raw JSON Schemas (received from tool definitions or upstream API registries) to runtime validation frameworks (such as Zod and Effect Schema) and adapt them to strict LLM provider constraints (such as OpenAI Structured Outputs).

---

## 1. JSON Schema Dereferencing & Structural Normalization

The core utility layer (`@composio/core`) provides robust JSON Schema dereferencing to resolve internal references (`$ref`) pointing to `$defs` or legacy `definitions`. External references are left untouched, and cyclic references are broken using permissive object sentinels.

```mermaid
graph TD
    sub5[""NaturalLanguageSpace:InputSchema""] --> sub6[""code:dereferenceJsonSchema""]
    sub6 --> sub7[""code:tryResolvePointer""]
    sub7 --> sub8[""code:JsonSchemaRefResolutionError""]
    sub6 --> sub9[""code:CYCLE_BREAK_SENTINEL""]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Dereference Data Flow and Error Handling*

`dereferenceJsonSchema` supports two resolution strategies (`UnresolvedRefStrategy`):
- `'throw'` (default): Throws a `JsonSchemaRefResolutionError` when an internal reference cannot be resolved, ensuring malformed custom tool schemas are caught early [ts/packages/core/src/utils/jsonSchema.ts:73-73]().
- `'sentinel'`: Replaces the unresolved node with a permissive object sentinel (`{ type: 'object', additionalProperties: true }`) for upstream APIs lacking a `$defs` block [ts/packages/core/src/utils/jsonSchema.ts:61-68]().

Sources:
- `ts/packages/core/src/utils/jsonSchema.ts` [1-169]()
- `ts/packages/core/test/utils/jsonSchema.test.ts` [28-152]()

---

## 2. Runtime Schema Generation: `json-schema-to-zod` & `json-schema-to-effect-schema`

Composio converts JSON Schemas into executable runtime validators via dedicated conversion packages: `@composio/json-schema-to-zod` and `@composio/json-schema-to-effect-schema`.

```mermaid
graph TD
    sub10[""NaturalLanguageSpace:ToolParameters""] --> sub11[""code:jsonSchemaToZodSchema""]
    sub11 --> sub12[""code:requiresWholeSchemaValidation""]
    sub12 --> sub13[""code:parseObject""]
    sub13 --> sub14[""code:applyPropertyPresence""]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Schema Conversion Pipeline to Zod ASTs*

When parsing objects, `parseObject` evaluates whether `patternProperties` or strict additional properties are present, compiling linear regex patterns via `compilePattern` and enforcing property presence rules [ts/packages/json-schema-to-zod/src/parsers/parse-object.ts:141-182](). Complex assertions that cannot be expressed in standard first-match dispatches trigger whole-schema validation guards using `@cfworker/json-schema` [ts/packages/json-schema-to-zod/src/whole-schema-validation.ts:144-183]().

Sources:
- `ts/packages/core/src/utils/jsonSchema.ts` [1-15]()
- `ts/packages/json-schema-to-zod/src/whole-schema-validation.ts` [1-183]()
- `ts/packages/json-schema-to-zod/src/parsers/parse-object.ts` [141-186]()

---

## 3. Strict JSON Schema Transformation for Structured Outputs

OpenAI Structured Outputs and similar LLM constraints require *every* object node to explicitly list all properties in `required`, set `additionalProperties: False`, and exclude unsupported annotation keywords [python/composio/utils/strict_schema.py:1-28]().

The strict transformation engine (`toStrictJsonSchema` in TypeScript, `to_strict_json_schema` in Python) automatically rewrites optional properties by keeping them in the schema, making them required, and widening their types to accept `null` [python/composio/utils/strict_schema.py:176-200]() [ts/packages/core/test/fixtures/json-schema-conversion/strict-cases.json:30-47](). 

Unsuported constructs (such as `allOf`, `prefixItems`, or arbitrary-key objects) are reported without mutating the source tree [python/composio/utils/strict_schema.py:18-27](). Corresponding utility functions like `omitNullToolArguments` reconcile model-emitted payloads before tool execution [python/composio/core/provider/_openai_responses.py:155-165]().

Sources:
- `python/composio/utils/strict_schema.py` [1-202]()
- `python/composio/core/provider/_openai_responses.py` [28-111]()
- `ts/packages/core/test/fixtures/json-schema-conversion/strict-cases.json` [1-73]()

---

## 4. Property-Key Sanitization and Restoration

Tool schemas originating from external API specifications often contain keys with characters invalid in code identifiers or strict runtime validation parsers.

The sanitization module (`schemaPropertyKeys.ts`) provides bidirectional mapping to sanitize and restore schema property keys securely:
- `sanitizeSchemaPropertyKeys`: Replaces invalid characters in property maps while retaining state for downstream execution.
- `restoreOriginalKeys`: Re-maps sanitized payload keys back to their original specification names before sending execution requests to target tools [ts/packages/core/src/index.ts:41-44]().

Sources:
- `ts/packages/core/src/index.ts` [41-45]()

---

## 5. Cross-Language Parity & Test Fixtures

To ensure semantic parity across TypeScript and Python SDKs, both environments execute against identical JSON test fixtures (`strict-cases.json`). These test suites validate edge cases including nested optional properties, nullable type arrays, stripped annotations, and regex pattern validations.

Sources:
- `python/tests/test_strict_schema.py` [1-141]()
- `ts/packages/core/test/fixtures/json-schema-conversion/generate-strict-cases.mjs` [1-127]()

---

# Page: Build Configuration & Distribution

# Build Configuration & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.husky/pre-commit](.husky/pre-commit)
- [.prettierrc](.prettierrc)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)
- [ts/examples/vercel/src/types.ts](ts/examples/vercel/src/types.ts)
- [ts/packages/cli-keyring/package.json](ts/packages/cli-keyring/package.json)
- [ts/packages/cli/AGENTS.md](ts/packages/cli/AGENTS.md)
- [ts/packages/cli/CHANGELOG.md](ts/packages/cli/CHANGELOG.md)
- [ts/packages/cli/package.json](ts/packages/cli/package.json)
- [ts/packages/cli/src/cli-main.ts](ts/packages/cli/src/cli-main.ts)
- [ts/packages/cli/tsconfig.json](ts/packages/cli/tsconfig.json)
- [ts/packages/cli/tsconfig.options.json](ts/packages/cli/tsconfig.options.json)
- [ts/packages/cli/tsconfig.src.json](ts/packages/cli/tsconfig.src.json)
- [ts/packages/cli/tsconfig.test.json](ts/packages/cli/tsconfig.test.json)
- [ts/packages/core/tsconfig.build.json](ts/packages/core/tsconfig.build.json)
- [ts/packages/experimental/CHANGELOG.md](ts/packages/experimental/CHANGELOG.md)
- [ts/packages/experimental/package.json](ts/packages/experimental/package.json)
- [ts/packages/json-schema-to-zod/package.json](ts/packages/json-schema-to-zod/package.json)
- [ts/packages/slim/CHANGELOG.md](ts/packages/slim/CHANGELOG.md)
- [ts/packages/slim/package.json](ts/packages/slim/package.json)
- [tsconfig.base.json](tsconfig.base.json)
- [uv.lock](uv.lock)

</details>



This page documents the TypeScript SDK build configuration, including the `tsdown` build process, dual ESM/CJS output generation, conditional exports map for platform-specific code, slim/experimental package distribution, and Turborepo monorepo integration. For CLI binary building and distribution, see **5.3 Binary Build & Distribution**. For Python SDK build configuration, see **4.6 Build & Distribution**.

## Overview & Purpose

The TypeScript SDK utilizes a unified build pipeline designed to support multiple output formats, execution environments (Node.js vs. Edge/Workers), and package distribution requirements. The monorepo leverages `pnpm` workspaces [pnpm-workspace.yaml:1-18]() combined with Turborepo [package.json:20-29]() to orchestrate parallel builds, dependency caching, and clean artifact separation.

### Build Data Flow

The following diagram illustrates how source code within packages like `@composio/experimental` and `@composio/json-schema-to-zod` is compiled into distributed packages.

**Diagram: Build Artifact Generation Pipeline**
```mermaid
graph TB
    subgraph "SourceCodeSpace"
        TSSrc["ts/packages/experimental/src/**/*.ts"]
        PkgJson["ts/packages/experimental/package.json"]
    end
    
    subgraph "BuildEngine"
        TSDown["tsdown CLI<br/>pnpm exec tsdown"]
    end
    
    subgraph "ArtifactSpace"
        ESM["ESM Output<br/>dist/index.mjs"]
        DTS["Type Definitions<br/>dist/index.d.mts"]
    end
    
    TSSrc --> TSDown
    PkgJson --> TSDown
    TSDown --> ESM
    TSDown --> DTS
```
**Sources:** [ts/packages/experimental/package.json:46-53](), [ts/packages/json-schema-to-zod/package.json:38-44]()

## tsdown Build Process & Dual Output Formats

Packages across the TypeScript workspace use `tsdown` as their standard build engine [ts/packages/json-schema-to-zod/package.json:40](). The build process compiles TypeScript source files into ECMAScript Modules (ESM) and CommonJS (CJS) targets where required, while generating precise TypeScript declaration maps.

### Output Configuration

Package distribution manifests define entry points via standard `exports` maps that resolve to compiled artifacts under `dist/` [ts/packages/json-schema-to-zod/package.json:24-33]().

| Package | Build Command | Main Entry Point | Exports Configuration |
| :--- | :--- | :--- | :--- |
| `@composio/json-schema-to-zod` | `tsdown` [ts/packages/json-schema-to-zod/package.json:40]() | `src/index.ts` [ts/packages/json-schema-to-zod/package.json:5]() | `./` and `./v4` [ts/packages/json-schema-to-zod/package.json:24-33]() |
| `@composio/experimental` | `pnpm exec tsdown` [ts/packages/experimental/package.json:50]() | `src/index.ts` [ts/packages/experimental/package.json:5]() | `., ./pi, ./workbench, ./eve` [ts/packages/experimental/package.json:24-41]() |
| `@composio/cli` | `tsdown` [ts/packages/cli/package.json:41]() | `./dist/bin.mjs` [ts/packages/cli/package.json:5]() | `.` [ts/packages/cli/package.json:95-98]() |

**Sources:** [ts/packages/json-schema-to-zod/package.json:5-33](), [ts/packages/experimental/package.json:5-41](), [ts/packages/cli/package.json:5-98]()

**Sources:** [ts/packages/json-schema-to-zod/package.json:24-44](), [ts/packages/experimental/package.json:24-53]()

## Conditional Exports & Platform-Specific Targeting

To accommodate different runtimes (such as standard Node.js vs. Cloudflare Workers / `workerd`), packages employ conditional exports and internal imports maps. For instance, `@composio/experimental` and `@composio/json-schema-to-zod` publish distinct export paths for version variations or modular sub-features.

### Code Entity Association: Exports Resolution

The following diagram maps logical package subpaths in `package.json` to their corresponding compiled artifacts in `dist/`.

**Diagram: Conditional Export Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        RootExport["Root Export (.)"]
        V4Export["Zod v4 Subpath (./v4)"]
        WorkbenchExport["Workbench Subpath (./workbench)"]
    end

    subgraph "CodeEntitySpace"
        DistIndexMjs["dist/index.mjs"]
        DistV4Mjs["dist/v4.mjs"]
        DistWorkbenchMjs["dist/workbench/index.mjs"]
    end

    RootExport --> DistIndexMjs
    V4Export --> DistV4Mjs
    WorkbenchExport --> DistWorkbenchMjs
```
**Sources:** [ts/packages/json-schema-to-zod/package.json:24-33](), [ts/packages/experimental/package.json:24-41]()

**Sources:** [ts/packages/json-schema-to-zod/package.json:24-33](), [ts/packages/experimental/package.json:24-41]()

## Slim & Experimental Packages

The monorepo contains specialized distribution packages designed to isolate dependencies or offer experimental capabilities:
- `@composio/slim`: A lightweight distribution package configured in the workspace [pnpm-workspace.yaml:15]() for minimalist runtimes.
- `@composio/experimental`: Houses bleeding-edge integrations, custom codegen helpers, and experimental agent harnesses (`pi`, `workbench`, `eve`) [ts/packages/experimental/package.json:2-41]().

### Experimental Package Exports Structure

```json
"exports": {
  ".": {
    "types": "./dist/index.d.mts",
    "default": "./dist/index.mjs"
  },
  "./workbench": {
    "types": "./dist/workbench/index.d.mts",
    "default": "./dist/workbench/index.mjs"
  }
}
```
**Sources:** [ts/packages/experimental/package.json:24-41]()

**Sources:** [pnpm-workspace.yaml:10-15](), [ts/packages/experimental/package.json:1-41]()

## Turborepo Integration & Monorepo Workspaces

Build orchestration across all TypeScript packages is managed by Turborepo [package.json:20-29]`, leveraging dependency graphs defined in `pnpm-workspace.yaml` [pnpm-workspace.yaml:1-18]().

### Build and Test Tasks

Turborepo coordinates task execution order based on inter-package workspace dependencies:
- `build`: Runs `tsdown` across matching packages [package.json:20-26]().
- `typecheck`: Executes `tsc --noEmit` across source and test configurations [ts/packages/cli/package.json:45-47]().
- `test`: Executes `vitest` test suites [ts/packages/json-schema-to-zod/package.json:41]().

**Sources:** [package.json:20-49](), [pnpm-workspace.yaml:1-18]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/README.md](python/README.md)
- [python/composio/core/models/_telemetry.py](python/composio/core/models/_telemetry.py)
- [python/composio/core/models/base.py](python/composio/core/models/base.py)
- [python/composio/sdk.py](python/composio/sdk.py)
- [python/config/mypy.ini](python/config/mypy.ini)
- [python/examples/tools.py](python/examples/tools.py)
- [python/providers/anthropic/pyproject.toml](python/providers/anthropic/pyproject.toml)
- [python/providers/anthropic/setup.py](python/providers/anthropic/setup.py)
- [python/providers/crewai/pyproject.toml](python/providers/crewai/pyproject.toml)
- [python/providers/crewai/setup.py](python/providers/crewai/setup.py)
- [python/providers/gemini/pyproject.toml](python/providers/gemini/pyproject.toml)
- [python/providers/gemini/setup.py](python/providers/gemini/setup.py)
- [python/providers/google/pyproject.toml](python/providers/google/pyproject.toml)
- [python/providers/google/setup.py](python/providers/google/setup.py)
- [python/providers/langchain/README.md](python/providers/langchain/README.md)
- [python/providers/langchain/pyproject.toml](python/providers/langchain/pyproject.toml)
- [python/providers/langchain/setup.py](python/providers/langchain/setup.py)
- [python/providers/openai/pyproject.toml](python/providers/openai/pyproject.toml)
- [python/providers/openai/setup.py](python/providers/openai/setup.py)
- [python/providers/openai_agents/pyproject.toml](python/providers/openai_agents/pyproject.toml)
- [python/providers/openai_agents/setup.py](python/providers/openai_agents/setup.py)
- [python/tests/test_sdk.py](python/tests/test_sdk.py)
- [ts/packages/cli/src/services/client-provenance.ts](ts/packages/cli/src/services/client-provenance.ts)
- [ts/packages/core/src/composio.ts](ts/packages/core/src/composio.ts)
- [ts/packages/core/src/utils/session.ts](ts/packages/core/src/utils/session.ts)
- [ts/packages/core/test/core/session.test.ts](ts/packages/core/test/core/session.test.ts)

</details>



The Composio Python SDK provides a unified interface for integrating AI agents with external tools and services. This page introduces the Python SDK architecture, uv workspace layout, dual build configuration, and Python compatibility.

For detailed implementation information, see the following child pages:
- [Core Package (composio)](#4.1) — Deep dive into the composio core package, SDK initialization, models layer, types, exceptions and telemetry
- [Provider Packages](#4.2) — Python provider packages (`langchain`, `openai`, `crewai`, `anthropic`, `gemini`, `google_adk`, `autogen`, `langgraph`, `llamaindex`, `typesafe`) and the agentic/non-agentic provider base classes
- [Tools Management & Execution](#4.3) — Python Tools class API, `tool.get()` filtering, `execute()`, schema conversion utilities, custom tools registration, and `proxy()`
- [Authentication & Connected Accounts](#4.4) — Python ConnectedAccounts API, `initiate()` vs `link()`, AuthScheme helpers, ConnectionRequest polling, auth configs and multi-account management
- [File Handling System](#4.5) — Python FileHelper, schema analysis for `file_uploadable` fields, S3 upload/download, safe path guardrails and session files
- [Build, Testing & Distribution](#4.6) — `uv build`, dual `pyproject.toml`/`setup.py` configuration, noxfile and Makefile tasks, provider scaffolding scripts, and PyPI publishing

---

## Package Ecosystem & Python Compatibility

The Python SDK is distributed as a core package (`composio`) alongside various provider-specific packages. All packages use synchronized versioning (`0.31.0`) and target Python `>=3.11,<3.16` as specified in their configuration files [python/providers/crewai/setup.py:9-21](), [python/providers/openai/pyproject.toml:3-6]().

### Core and Provider Packages

| Package | Purpose | Key Requirements / Dependencies |
|---------|---------|---------------------------------|
| `composio` | Core SDK functionality, models, and execution layer | `pydantic>=2.6.4`, Python `>=3.11,<3.16` |
| `composio-openai` | OpenAI integration provider | `openai>=2.48.0,<4`, `composio` [python/providers/openai/setup.py:24]() |
| `composio-anthropic` | Anthropic Claude integration provider | `anthropic>=0.120.0,<3`, `composio` [python/providers/anthropic/setup.py:24]() |
| `composio-langchain` | LangChain integration provider | `langchain>=1.3.14,<2.0.0`, `composio` [python/providers/langchain/setup.py:24]() |
| `composio-crewai` | CrewAI integration provider | `crewai>=1.15.7,<2.0.0`, `composio` [python/providers/crewai/setup.py:22]() |
| `composio-gemini` | Google Gemini integration provider | `google-genai>=2.14.0,<3`, `composio` [python/providers/gemini/setup.py:25]() |
| `composio-google` | Google Cloud Vertex AI / AI Platform | `google-cloud-aiplatform>=1.162.0,<3`, `composio` [python/providers/google/setup.py:25]() |
| `composio-openai-agents` | OpenAI Agents typed tools provider | `openai-agents>=0.18.3,<1`, `composio` [python/providers/openai_agents/setup.py:25]() |

Sources: [python/providers/crewai/setup.py:1-24](), [python/providers/openai/pyproject.toml:1-18](), [python/providers/anthropic/pyproject.toml:1-18](), [python/providers/langchain/pyproject.toml:1-18](), [python/providers/google/setup.py:1-29]()

---

## Architecture & Component Overview

The Python SDK follows a modular design pattern anchored by the main `Composio` client class, which delegates domain-specific duties to manager models such as `Tools`, `Toolkits`, `Triggers`, `AuthConfigs`, `ConnectedAccounts`, and `ToolRouter`.

Diagram: Python SDK Architecture & Manager Layout

```mermaid
graph TB
    subgraph "Python SDK Distribution"
        CORE["composio<br/>Core Package<br/>pyproject.toml"]
        PROV_OPENAI["composio-openai<br/>python/providers/openai/setup.py"]
        PROV_ANTHROPIC["composio-anthropic<br/>python/providers/anthropic/setup.py"]
        PROV_CREWAI["composio-crewai<br/>python/providers/crewai/setup.py"]
        PROV_LANGCHAIN["composio-langchain<br/>python/providers/langchain/setup.py"]
        PROV_GEMINI["composio-gemini<br/>python/providers/gemini/setup.py"]
        PROV_GOOGLE["composio-google<br/>python/providers/google/setup.py"]
    end

    subgraph "Core SDK Entities"
        SDK_CLIENT["Composio<br/>python/composio/sdk.py"]
        TOOLS_MGR["Tools<br/>python/composio/core/models/base.py"]
        TELEMETRY["Telemetry<br/>python/composio/core/models/_telemetry.py"]
    end

    PROV_OPENAI -. "depends on" .-> CORE
    PROV_ANTHROPIC -. "depends on" .-> CORE
    PROV_CREWAI -. "depends on" .-> CORE
    PROV_LANGCHAIN -. "depends on" .-> CORE
    PROV_GEMINI -. "depends on" .-> CORE
    PROV_GOOGLE -. "depends on" .-> CORE

    SDK_CLIENT --> TOOLS_MGR
    SDK_CLIENT --> TELEMETRY
```

Sources: [python/composio/sdk.py:1-1](), [python/composio/core/models/base.py:1-1](), [python/composio/core/models/_telemetry.py:1-1](), [python/providers/crewai/setup.py:1-24]()

---

## Summary of Sub-Topics

### Core Package (`composio`)
The foundational package responsible for client initialization, configuration management, HTTP transport, core models, typing, exception handling, and telemetry tracking. For details, see [Core Package (composio)](#4.1).
Sources: [python/composio/core/models/base.py:1-1](), [python/composio/core/models/_telemetry.py:1-1]()

### Provider Packages
Adapters bridging framework-specific agent architectures (e.g., LangChain, OpenAI, CrewAI, Anthropic, Gemini, Google ADK, AutoGen, LangGraph, LlamaIndex, Typesafe) to Composio's uniform tool representation. For details, see [Provider Packages](#4.2).
Sources: [python/providers/crewai/setup.py:1-24](), [python/providers/langchain/setup.py:1-24](), [python/providers/openai/setup.py:1-26]()

### Tools Management & Execution
Tools API supporting tool discovery, filtering via `tool.get()`, schema translation utilities, local/custom tool registration, and execution handling. For details, see [Tools Management & Execution](#4.3).
Sources: [python/examples/tools.py:1-1]()

### Authentication & Connected Accounts
Management of user authentication states, auth configs, OAuth flows via `initiate()` vs `link()`, and ConnectionRequest polling. For details, see [Authentication & Connected Accounts](#4.4).
Sources: [python/composio/sdk.py:1-1]()

### File Handling System
Automatic or manual schema-driven file uploads/downloads, integration with object storage (S3), and robust file protection guardrails. For details, see [File Handling System](#4.5).
Sources: [python/composio/sdk.py:1-1]()

### Build, Testing & Distribution
Dual `pyproject.toml` and `setup.py` packaging configuration, `uv build` pipelines, Nox automation, and distribution workflows. For details, see [Build, Testing & Distribution](#4.6).
Sources: [python/providers/crewai/setup.py:1-24](), [python/providers/crewai/pyproject.toml:1-21]()

---

# Page: Core Package (composio)

# Core Package (composio)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/README.md](python/README.md)
- [python/composio/core/models/_telemetry.py](python/composio/core/models/_telemetry.py)
- [python/composio/core/models/base.py](python/composio/core/models/base.py)
- [python/composio/core/models/mcp.py](python/composio/core/models/mcp.py)
- [python/composio/core/types.py](python/composio/core/types.py)
- [python/composio/sdk.py](python/composio/sdk.py)
- [python/composio/utils/toolkit_version.py](python/composio/utils/toolkit_version.py)
- [python/config/mypy.ini](python/config/mypy.ini)
- [python/examples/tools.py](python/examples/tools.py)
- [python/providers/langchain/README.md](python/providers/langchain/README.md)
- [python/tests/test_core_types.py](python/tests/test_core_types.py)
- [python/tests/test_sdk.py](python/tests/test_sdk.py)
- [python/tests/test_toolkit_version.py](python/tests/test_toolkit_version.py)
- [ts/README.md](ts/README.md)
- [ts/docs/advanced/error-handling.md](ts/docs/advanced/error-handling.md)
- [ts/docs/advanced/modifiers.md](ts/docs/advanced/modifiers.md)
- [ts/docs/api/auth-configs.md](ts/docs/api/auth-configs.md)
- [ts/docs/api/mcp.md](ts/docs/api/mcp.md)
- [ts/docs/api/providers.md](ts/docs/api/providers.md)
- [ts/docs/api/tools.md](ts/docs/api/tools.md)
- [ts/docs/core-concepts.md](ts/docs/core-concepts.md)
- [ts/docs/getting-started.md](ts/docs/getting-started.md)
- [ts/docs/providers/openai.md](ts/docs/providers/openai.md)
- [ts/packages/cli/src/services/client-provenance.ts](ts/packages/cli/src/services/client-provenance.ts)
- [ts/packages/core/src/composio.ts](ts/packages/core/src/composio.ts)
- [ts/packages/core/src/errors/ComposioError.ts](ts/packages/core/src/errors/ComposioError.ts)
- [ts/packages/core/src/utils/sdk.ts](ts/packages/core/src/utils/sdk.ts)
- [ts/packages/core/src/utils/session.ts](ts/packages/core/src/utils/session.ts)
- [ts/packages/core/src/utils/toolkitVersion.ts](ts/packages/core/src/utils/toolkitVersion.ts)
- [ts/packages/core/test/core/session.test.ts](ts/packages/core/test/core/session.test.ts)
- [ts/packages/core/test/core/versions.test.ts](ts/packages/core/test/core/versions.test.ts)

</details>



This document covers the `composio` Python package, which provides the main SDK entry point, configuration parsing, client session lifecycle, models layer, telemetry tracking, and foundational abstractions for integrating AI agents with the Composio platform.

## Overview & Scope

The `composio` core package acts as the central orchestrator for all Python SDK operations. It is responsible for:
- Initializing the authenticated HTTP transport layer (`HttpClient`) via `composio-client`.
- Managing configuration parameters through `SDKConfig` [python/composio/sdk.py:44-65]().
- Exposing resource manager classes (`Tools`, `Toolkits`, `Triggers`, `AuthConfigs`, `ConnectedAccounts`, `MCP`, `Webhooks`, `Logs`, `Keyring`) [python/composio/sdk.py:14-24]().
- Providing telemetry and tracing hooks via `ResourceMeta` and `trace_method` [python/composio/core/models/base.py:33-90]().
- Bridging natural language and JSON tool schemas into executable code entities (Pydantic models).

**Python SDK Core Architecture**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt["User Prompt & Intent"]
        ToolSchema["Remote Tool JSON Schema"]
    end

    subgraph "Code Entity Space"
        ComposioInit["Composio(provider=BaseProvider, **SDKConfig)"]
        HttpClient["HttpClient (composio-client)"]
        ManagerLayer["Resource Managers (Tools, Toolkits, Triggers, AuthConfigs, ConnectedAccounts, MCP)"]
        Telemetry["ResourceMeta / trace_method"]
    end

    UserPrompt --> ComposioInit
    ToolSchema --> ManagerLayer
    ComposioInit --> HttpClient
    HttpClient --> ManagerLayer
    ManagerLayer --> Telemetry
```
Sources: [python/composio/sdk.py:112-157](), [python/composio/core/models/base.py:82-90]()

---

## SDK Initialization & Configuration

The primary entry point is the generic `Composio` class [python/composio/sdk.py:112-157](). It accepts a provider instance and an unpacked `SDKConfig` typed dictionary [python/composio/sdk.py:44-65]().

### Configuration Parameters (`SDKConfig`)

`SDKConfig` defines the dictionary structure for configuring the SDK instance:
- `environment`: API environment selector [python/composio/sdk.py:45]().
- `api_key`: Project API key sent as `x-api-key` [python/composio/sdk.py:46]().
- `disable_api_key`: Disables project-key authentication entirely [python/composio/sdk.py:47]().
- `user_api_key` / `org_api_key`: Credentials for user-scoped or organization-owned endpoints [python/composio/sdk.py:48-49]().
- `org_id` / `project_id`: Scoping nano IDs sent as `x-org-id` and `x-project-id` headers [python/composio/sdk.py:50-51]().
- `allow_tracking`: Enables or disables usage tracking [python/composio/sdk.py:55]().
- `toolkit_versions`: Pinned toolkit version parameters [python/composio/sdk.py:57]().

```mermaid
graph LR
    subgraph "Configuration Input"
        ConfigDict["SDKConfig / Environment Vars"]
    end

    subgraph "Credential Resolution"
        CheckAPI["api_key / COMPOSIO_API_KEY"]
        CheckUser["user_api_key / COMPOSIO_USER_API_KEY"]
        CheckScope["_scope(org_id, project_id)"]
    end

    subgraph "Client Initialization"
        HttpClient["HttpClient"]
    end

    ConfigDict --> CheckAPI
    ConfigDict --> CheckUser
    ConfigDict --> CheckScope
    CheckAPI --> HttpClient
    CheckUser --> HttpClient
    CheckScope --> HttpClient
```
Sources: [python/composio/sdk.py:44-87](), [python/composio/sdk.py:153-175]()

Sources: [python/composio/sdk.py:44-175](), [python/tests/test_sdk.py:21-68]()

---

## Models Layer & Resource Mounting

The `Composio` client instantiates and exposes several resource manager classes upon initialization [python/composio/sdk.py:14-24](). Each resource manager inherits from the base `Resource` class [python/composio/core/models/base.py:92-101]().

### Mounted Resource Managers

| Attribute | Class / Model | Responsibility |
|---|---|---|
| `composio.tools` | `Tools` | Tool discovery, filtering, and direct execution [python/composio/sdk.py:21]() |
| `composio.toolkits` | `Toolkits` | Managing app toolkits and integrations [python/composio/sdk.py:19]() |
| `composio.triggers` | `Triggers` | Event-driven trigger registration and WebSocket subscriptions [python/composio/sdk.py:22]() |
| `composio.auth_configs` | `AuthConfigs` | OAuth and API key configuration management [python/composio/sdk.py:15]() |
| `composio.connected_accounts` | `ConnectedAccounts` | Connected user accounts and token lifecycle [python/composio/sdk.py:16]() |
| `composio.mcp` | `MCP` | Model Control Protocol server configuration and instance generation [python/composio/core/models/mcp.py:122-137]() |
| `composio.webhooks` | `Webhooks` | Incoming webhook verification and routing [python/composio/sdk.py:23]() |
| `composio.logs` | `Logs` | Audit log access [python/composio/sdk.py:18]() |
| `composio.keyring` | `Keyring` | Secret credential storage [python/composio/sdk.py:17]() |

Sources: [python/composio/sdk.py:14-24](), [python/composio/core/models/base.py:92-101](), [python/composio/core/models/mcp.py:122-137]()

---

## Telemetry & Tracing Layer

The core package incorporates automatic telemetry collection via `ResourceMeta` and `trace_method` [python/composio/core/models/base.py:33-90]().

### Execution Tracing Flow
When a resource method is called:
1. `ResourceMeta` intercepts method definitions during class construction [python/composio/core/models/base.py:82-90]().
2. `trace_method` wraps public methods to measure execution duration and catch unhandled exceptions [python/composio/core/models/base.py:33-79]().
3. If `allow_tracking` context variable evaluates to true, metric or error events are dispatched via `push_event()` [python/composio/core/models/base.py:42-76]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        ResourceCall["Resource Method Call"]
        TraceWrapper["trace_method() wrapper"]
    end

    subgraph "Telemetry Engine"
        CheckTracking["allow_tracking.get()?"]
        CreateEvent["create_event() (metric / error)"]
        PushEvent["push_event(event)"]
    end

    ResourceCall --> TraceWrapper
    TraceWrapper --> CheckTracking
    CheckTracking -->|True| CreateEvent
    CreateEvent --> PushEvent
    PushEvent -->|Exception Raised| TraceWrapper
```
Sources: [python/composio/core/models/base.py:33-80]()

---

## Exceptions & Error Handling

The core package defines specific exception classes in `composio.exceptions` (aligned with underlying API errors and validation failures). Key exceptions include:
- `ApiKeyNotProvidedError`: Raised when initialization lacks a project key and fallback env vars are empty [python/tests/test_sdk.py:25-34]().
- `InvalidParams`: Raised when scoping arguments (such as `org_id` and `project_id`) are malformed or partially supplied [python/composio/sdk.py:80-83]().
- `ValidationError`: Raised during schema or parameter validation [python/composio/core/models/mcp.py:18]().

Sources: [python/composio/sdk.py:80-83](), [python/composio/core/models/mcp.py:18](), [python/tests/test_sdk.py:25-34]()

---

# Page: Provider Packages

# Provider Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/changelog/10-27-26-gemini-handle-response-user.mdx](docs/content/changelog/10-27-26-gemini-handle-response-user.mdx)
- [python/composio/core/provider/__init__.py](python/composio/core/provider/__init__.py)
- [python/composio/core/provider/agentic.py](python/composio/core/provider/agentic.py)
- [python/composio/core/provider/base.py](python/composio/core/provider/base.py)
- [python/composio/core/provider/none_agentic.py](python/composio/core/provider/none_agentic.py)
- [python/providers/anthropic/pyproject.toml](python/providers/anthropic/pyproject.toml)
- [python/providers/anthropic/setup.py](python/providers/anthropic/setup.py)
- [python/providers/autogen/pyproject.toml](python/providers/autogen/pyproject.toml)
- [python/providers/autogen/setup.py](python/providers/autogen/setup.py)
- [python/providers/crewai/composio_crewai/providers.py](python/providers/crewai/composio_crewai/providers.py)
- [python/providers/crewai/pyproject.toml](python/providers/crewai/pyproject.toml)
- [python/providers/crewai/setup.py](python/providers/crewai/setup.py)
- [python/providers/gemini/README.md](python/providers/gemini/README.md)
- [python/providers/gemini/composio_gemini/provider.py](python/providers/gemini/composio_gemini/provider.py)
- [python/providers/gemini/pyproject.toml](python/providers/gemini/pyproject.toml)
- [python/providers/gemini/setup.py](python/providers/gemini/setup.py)
- [python/providers/google/pyproject.toml](python/providers/google/pyproject.toml)
- [python/providers/google/setup.py](python/providers/google/setup.py)
- [python/providers/google_adk/pyproject.toml](python/providers/google_adk/pyproject.toml)
- [python/providers/google_adk/setup.py](python/providers/google_adk/setup.py)
- [python/providers/langchain/composio_langchain/provider.py](python/providers/langchain/composio_langchain/provider.py)
- [python/providers/langchain/pyproject.toml](python/providers/langchain/pyproject.toml)
- [python/providers/langchain/setup.py](python/providers/langchain/setup.py)
- [python/providers/langgraph/composio_langgraph/provider.py](python/providers/langgraph/composio_langgraph/provider.py)
- [python/providers/langgraph/pyproject.toml](python/providers/langgraph/pyproject.toml)
- [python/providers/langgraph/setup.py](python/providers/langgraph/setup.py)
- [python/providers/llamaindex/README.md](python/providers/llamaindex/README.md)
- [python/providers/llamaindex/composio_llamaindex/__init__.py](python/providers/llamaindex/composio_llamaindex/__init__.py)
- [python/providers/llamaindex/composio_llamaindex/provider.py](python/providers/llamaindex/composio_llamaindex/provider.py)
- [python/providers/llamaindex/composio_llamaindex/py.typed](python/providers/llamaindex/composio_llamaindex/py.typed)
- [python/providers/llamaindex/pyproject.toml](python/providers/llamaindex/pyproject.toml)
- [python/providers/llamaindex/setup.py](python/providers/llamaindex/setup.py)
- [python/providers/openai/pyproject.toml](python/providers/openai/pyproject.toml)
- [python/providers/openai/setup.py](python/providers/openai/setup.py)
- [python/providers/openai_agents/pyproject.toml](python/providers/openai_agents/pyproject.toml)
- [python/providers/openai_agents/setup.py](python/providers/openai_agents/setup.py)
- [python/tests/test_crewai_provider.py](python/tests/test_crewai_provider.py)
- [python/tests/test_gemini_provider.py](python/tests/test_gemini_provider.py)

</details>



This page details the Python provider packages in the Composio SDK (`composio_langchain`, `composio_openai`, `composio_crewai`, `composio_anthropic`, `composio_gemini`, `composio_google`, `composio_autogen`, `composio_langgraph`, `composio_llamaindex`, `composio_openai_agents`), and explains the foundational agentic and non-agentic provider base classes located in `python/composio/core/provider/` [python/composio/core/provider/__init__.py:1-1]().

## Overview & Architecture

Python provider packages serve as framework-specific adapters that transform Composio tool specifications into native formats required by various AI agents and LLM frameworks. Each provider package is structured as a standalone installable package under `python/providers/` relying on the core package (`composio`) as a shared dependency.

Providers inherit from shared base classes defined in core (`BaseProvider`, `AgenticProvider`, and `NonAgenticProvider`), ensuring a consistent API surface for tool retrieval, schema translation, and execution handling across all supported frameworks.

Sources: [python/composio/core/provider/base.py:1-50](), [python/composio/core/provider/agentic.py:1-30](), [python/composio/core/provider/none_agentic.py:1-30]()

---

## Provider Base Classes (`agentic`, `none_agentic`, `base`)

The provider abstraction model differentiates between framework-controlled execution (agentic) and developer-controlled execution (non-agentic).

### Class Hierarchy and Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["UserPrompt: 'Create a pull request'"]
    end

    subgraph "Framework Execution Space"
        Agent["AI Agent / LLM Runtime"]
        ToolCall["Framework Tool Call Event"]
    end

    subgraph "Code Entity Space (composio/core/provider)"
        BaseProvider["BaseProvider\n(python/composio/core/provider/base.py)"]
        Agentic["AgenticProvider\n(python/composio/core/provider/agentic.py)"]
        NonAgentic["NonAgenticProvider\n(python/composio/core/provider/none_agentic.py)"]
        ToolExec["Tool Execution Handler"]
    end

    NL --> Agent
    Agent --> ToolCall
    ToolCall --> Agentic
    ToolCall --> NonAgentic
    Agentic -- "inherits" --> BaseProvider
    NonAgentic -- "inherits" --> BaseProvider
    Agentic --> ToolExec
    NonAgentic --> ToolExec
```

- **`BaseProvider`**: Defines common interfaces for fetching tools, managing workspace sessions, and translating schemas [python/composio/core/provider/base.py:1-80]().
- **`AgenticProvider`**: Handles frameworks where the agent runtime manages the execution loop and tool dispatch natively [python/composio/core/provider/agentic.py:1-50]().
- **`NonAgenticProvider`**: Supports environments where tool execution is explicitly invoked by application code after receiving model completion responses [python/composio/core/provider/none_agentic.py:1-31]().

Sources: [python/composio/core/provider/base.py:1-100](), [python/composio/core/provider/agentic.py:1-50](), [python/composio/core/provider/none_agentic.py:1-31]()

---

## Provider Packages Catalog

The Python SDK includes a comprehensive suite of provider packages, each configured via `setup.py` and `pyproject.toml` with strict version bounds on target frameworks.

### 1. OpenAI (`composio_openai`)
- **Package Name:** `composio-openai` [python/providers/openai/pyproject.toml:2-2]()
- **Dependencies:** `openai>=2.48.0,<4`, `composio` [python/providers/openai/setup.py:24-25]()
- **Role:** Formats tools into OpenAI function calling schemas (`tools` parameter) for direct model interactions.

### 2. LangChain (`composio_langchain`)
- **Package Name:** `composio-langchain` [python/providers/langchain/pyproject.toml:2-2]()
- **Dependencies:** `langchain>=1.3.14,<2.0.0`, `composio` [python/providers/langchain/setup.py:24-24]()
- **Role:** Wraps Composio tools into LangChain `StructuredTool` instances for agent workflows [python/providers/langchain/composio_langchain/provider.py:1-40]().

### 3. CrewAI (`composio_crewai`)
- **Package Name:** `composio-crewai` [python/providers/crewai/pyproject.toml:2-2]()
- **Dependencies:** `crewai>=1.15.7,<2.0.0`, `composio` [python/providers/crewai/setup.py:22-22]()
- **Role:** Exposes toolsets directly to CrewAI agents via integration helpers [python/providers/crewai/composio_crewai/providers.py:1-50]().

### 4. Anthropic (`composio_anthropic`)
- **Package Name:** `composio_anthropic` (setup name) [python/providers/anthropic/setup.py:10-10]()
- **Dependencies:** `anthropic>=0.120.0,<3`, `composio` [python/providers/anthropic/setup.py:24-24]()
- **Role:** Translates tools for Claude API function calling.

### 5. Gemini & Google AI (`composio_gemini` / `composio_google`)
- **Package Name:** `composio_gemini` [python/providers/gemini/setup.py:10-10](), `composio_google` [python/providers/google/setup.py:10-10]()
- **Dependencies:** `google-genai>=2.14.0,<3` [python/providers/gemini/setup.py:25-25](), `google-cloud-aiplatform>=1.162.0,<3` [python/providers/google/setup.py:25-25](), `composio`
- **Role:** Integrates with Google GenAI and Vertex AI models [python/providers/gemini/composio_gemini/provider.py:1-40]().

### 6. AutoGen (`composio_autogen`)
- **Package Name:** `composio_autogen` [python/providers/autogen/setup.py:10-10]()
- **Dependencies:** `ag2>=0.14,<1.0`, `flaml==2.7.0`, `autogen_core>=0.7.5,<1`, `composio` [python/providers/autogen/setup.py:26-29]()
- **Role:** Adapts tool arrays for multi-agent conversations using AutoGen and AG2.

### 7. LangGraph (`composio_langgraph`)
- **Package Name:** `composio-langgraph` [python/providers/langgraph/setup.py]()
- **Dependencies:** `composio` and graph runtimes [python/providers/langgraph/composio_langgraph/provider.py:1-30]()
- **Role:** Provides stateful graph-compatible tool execution nodes [python/providers/langgraph/composio_langgraph/provider.py:1-50]().

### 8. LlamaIndex (`composio_llamaindex`)
- **Package Name:** `composio-llamaindex`
- **Dependencies:** `composio` [python/providers/llamaindex/composio_llamaindex/provider.py:1-30]()
- **Role:** Converts tools into LlamaIndex-compatible function tools [python/providers/llamaindex/composio_llamaindex/provider.py:1-40]().

### 9. Typesafe & OpenAI Agents (`composio_openai_agents`)
- **Package Name:** `composio_openai_agents` [python/providers/openai_agents/setup.py:10-10]()
- **Dependencies:** `openai-agents>=0.18.3,<1`, `composio` [python/providers/openai_agents/setup.py:25-25]()
- **Role:** Generates strongly typed tools for OpenAI Agents SDK runtime.

Sources: [python/providers/openai/setup.py:1-26](), [python/providers/langchain/setup.py:1-26](), [python/providers/crewai/setup.py:1-24](), [python/providers/anthropic/setup.py:1-26](), [python/providers/gemini/setup.py:1-29](), [python/providers/google/setup.py:1-29](), [python/providers/autogen/setup.py:1-32](), [python/providers/openai_agents/setup.py:1-27]()

---

## Provider Execution Architecture

The integration between framework agents and underlying tool execution follows a structured bridge pattern.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["User Instruction: 'Fetch recent commits'"]
    end

    subgraph "Framework Provider Space"
        LangChainProv["ComposioLangChainProvider\n(python/providers/langchain/composio_langchain/provider.py)"]
        CrewAIProv["ComposioCrewAIProvider\n(python/providers/crewai/composio_crewai/providers.py)"]
        GeminiProv["ComposioGeminiProvider\n(python/providers/gemini/composio_gemini/provider.py)"]
    end

    subgraph "Core Entity Space"
        BaseClass["BaseProvider\n(python/composio/core/provider/base.py)"]
        ToolExecutor["Tool.execute()\n(python/composio/core/provider/base.py)"]
    end

    Prompt --> LangChainProv
    Prompt --> CrewAIProv
    Prompt --> GeminiProv
    LangChainProv --> BaseClass
    CrewAIProv --> BaseClass
    GeminiProv --> BaseClass
    BaseClass --> ToolExecutor
```

Sources: [python/composio/core/provider/base.py:40-90](), [python/providers/langchain/composio_langchain/provider.py:1-50](), [python/providers/crewai/composio_crewai/providers.py:1-50]()

---

# Page: Tools Management & Execution

# Tools Management & Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/composio/client/__init__.py](python/composio/client/__init__.py)
- [python/composio/core/models/tools.py](python/composio/core/models/tools.py)
- [python/composio/utils/schema_converter.py](python/composio/utils/schema_converter.py)
- [python/composio/utils/shared.py](python/composio/utils/shared.py)
- [python/tests/conftest.py](python/tests/conftest.py)
- [python/tests/fixtures/json-schema-conversion/object-cases.json](python/tests/fixtures/json-schema-conversion/object-cases.json)
- [python/tests/test_auto_upload_download_files.py](python/tests/test_auto_upload_download_files.py)
- [python/tests/test_client_errors.py](python/tests/test_client_errors.py)
- [python/tests/test_cross_sdk_compatibility.py](python/tests/test_cross_sdk_compatibility.py)
- [python/tests/test_no_retry_writes.py](python/tests/test_no_retry_writes.py)
- [python/tests/test_provider_argument_serialization.py](python/tests/test_provider_argument_serialization.py)
- [python/tests/test_schema_converter.py](python/tests/test_schema_converter.py)
- [python/tests/test_schema_parser.py](python/tests/test_schema_parser.py)
- [python/tests/test_tool_execution.py](python/tests/test_tool_execution.py)
- [ts/packages/core/src/models/Tools.ts](ts/packages/core/src/models/Tools.ts)
- [ts/packages/core/src/types/tool.types.ts](ts/packages/core/src/types/tool.types.ts)
- [ts/packages/core/test/fixtures/json-schema-conversion/object-cases.json](ts/packages/core/test/fixtures/json-schema-conversion/object-cases.json)
- [ts/packages/core/test/tools/tools.test.ts](ts/packages/core/test/tools/tools.test.ts)
- [ts/packages/core/test/utils/mocks/client.mock.ts](ts/packages/core/test/utils/mocks/client.mock.ts)

</details>



This page documents the Python SDK's tool management and execution architecture, covering the `Tools` class API, tool discovery and filtering (`get_raw_composio_tools`), execution and proxy pipelines (`execute()` and `proxy()`), JSON Schema-to-Pydantic conversion utilities, argument normalization/validation, and custom tools registration.

---

## 1. Overview & Architecture

The `Tools` class in `composio.core.models.tools` serves as the central manager for tool discovery, schema inspection, and execution within the Python SDK. It coordinates between the underlying HTTP client (`HttpClient`), schema transformers, argument serializers, and framework-specific providers (such as LangChain, CrewAI, OpenAI, etc.).

```mermaid
graph TB
    subgraph "Python SDK Tools Management"
        TOOLS["Tools (composio.core.models.tools)"]
        CLIENT["HttpClient (composio.client)"]
        NO_RETRIES["without_retries (Retry-free Client)"]
        CONVERTER["schema_converter.py"]
        SHARED["shared.py (Argument Validation)"]
    end
    
    subgraph "Execution & Proxy Targets"
        EXEC["execute() / _execute_tool()"]
        PROXY["proxy()"]
        SESSION["ToolRouterSession"]
    end

    TOOLS --> CLIENT
    CLIENT --> NO_RETRIES
    NO_RETRIES --> EXEC
    NO_RETRIES --> PROXY
    TOOLS --> CONVERTER
    TOOLS --> SHARED
    EXEC --> SESSION
```

**Python Tools Management Architecture**

**Sources**: [python/composio/core/models/tools.py:26-72](), [python/composio/utils/schema_converter.py:1-11](), [python/composio/utils/shared.py:1-32]()

---

## 2. Tool Retrieval, Filtering & Normalization

The `Tools` instance provides methods to query tools from the Composio platform using filters such as tool slugs, toolkit slugs, text search queries, and functional scopes.

### Tool Normalization (`_normalize_tool`)

API responses returned by generated client methods are normalized into the SDK's robust internal `Tool` model shape. If the toolkit payload is a dictionary or partial mapping, it is safely coerced into a `ToolkitMinimal` instance [python/composio/core/models/tools.py:77-92]().

```python
def _normalize_tool(tool: PydanticBaseModel | Mapping[str, object]) -> Tool:
    """Normalize generated-client responses to the SDK's tool model shape."""
    ...
```

**Sources**: [python/composio/core/models/tools.py:77-93]()

---

## 3. Execution & Proxy Pipelines (`execute()` and `proxy()`)

### Write-Path Retry Protection

Tool executions and proxy requests are HTTP `POST` (or write) operations. If a request times out while the backend is processing it, retrying blindly can duplicate side effects (e.g., sending an email twice). To prevent this, every execution and proxy path in the Python SDK routes through a zero-retry client sibling (`HttpClient.without_retries`), ensuring write requests hit the transport exactly once [python/tests/test_no_retry_writes.py:1-12]().

```mermaid
sequenceDiagram
    participant Caller as "Agent / User Code"
    participant Tools as "Tools.execute()"
    participant Serializer as "validate_and_serialize_tool_arguments()"
    participant Client as "HttpClient.without_retries"
    participant API as "Composio Backend API"

    Caller->>Tools: execute(slug, arguments)
    Tools->>Tools: Normalize & dereference schema
    Tools->>Serializer: validate_and_serialize_tool_arguments()
    Serializer-->>Tools: Clean JSON-safe dict
    Tools->>Client: POST /tools/execute (max_retries = 0)
    Client->>API: HTTP Request (Exactly Once)
    API-->>Client: Execution Result
    Client-->>Tools: Response
    Tools->>Tools: require_executed() / check input_required
    Tools-->>Caller: Result / Data
```

**Tool Execution and Proxy Flow**

**Sources**: [python/tests/test_no_retry_writes.py:1-12](), [python/composio/core/models/tools.py:128-180]()

### Argument Normalization and Validation

Models and certain MCP transports occasionally emit tool-call arguments as JSON strings rather than dictionaries. The SDK processes all incoming arguments through `normalize_tool_arguments()` to guarantee type safety [python/composio/utils/shared.py:64-83]():
- `None` becomes `{}`.
- Dictionaries pass through unchanged.
- Valid JSON strings are parsed into dictionaries (raising `InvalidParams` if malformed or non-object) [python/composio/utils/shared.py:84-108]().

Validated arguments are then serialized using `validate_and_serialize_tool_arguments()` to strip omitted optional fields while preserving explicit nulls, defaults, and field aliases [python/composio/utils/shared.py:110-132]().

**Sources**: [python/composio/utils/shared.py:64-132](), [python/composio/core/models/tools.py:128-138]()

### Result Narrowing (`require_executed`)

When executing tools within sessions, responses may indicate that further user input is required (`input_required`). The `require_executed()` helper function narrows execution responses and raises a `ToolInputRequiredError` if the call was blocked awaiting interactive input rather than completed [python/composio/core/models/tools.py:143-180]().

**Sources**: [python/composio/core/models/tools.py:143-180]()

---

## 4. Schema Conversion Utilities (`schema_converter.py`)

The Composio Python SDK translates JSON Schemas into Pydantic models dynamically to support framework bindings and argument validation. 

### Boolean Schema Support

JSON Schema (draft-06+) permits boolean literals (`true` for any value is valid, `false` for no value is valid). The SDK handles these via pre-filters and the `_UnsatisfiableSchema` marker [python/composio/utils/schema_converter.py:56-88](), [python/composio/utils/schema_converter.py:235-241]():
- `true` maps to an empty schema `{}` (`t.Any`).
- `false` maps to `_UnsatisfiableSchema`, which rejects all inputs with a `ValidationError`.

### Reserved Keyword Sanitization

Fields whose names conflict with Python reserved keywords (such as `validate`) are automatically renamed with a trailing underscore (e.g., `validate_`) while preserving their original serialization alias (`validate`) for backend compatibility [python/tests/test_schema_parser.py:111-127]().

**Sources**: [python/composio/utils/schema_converter.py:56-88](), [python/composio/utils/schema_converter.py:235-241](), [python/tests/test_schema_parser.py:111-127]()

---

## 5. Custom Tools Registration

Custom and local tools can be registered inline with payloads adhering to `InlineCustomToolsWirePayload` [python/composio/core/models/tools.py:36-42](). These tools integrate seamlessly into session execution loops alongside remote platform tools, allowing local functions to share authentication state and session context.

**Sources**: [python/composio/core/models/tools.py:36-42]()

---

## Sources
- [python/composio/core/models/tools.py]()
- [python/composio/utils/shared.py]()
- [python/composio/utils/schema_converter.py]()
- [python/composio/client/__init__.py]()
- [python/tests/test_tool_execution.py]()
- [python/tests/test_schema_parser.py]()
- [python/tests/test_schema_converter.py]()
- [python/tests/test_no_retry_writes.py]()
- [python/tests/test_provider_argument_serialization.py]()

---

# Page: Authentication & Connected Accounts

# Authentication & Connected Accounts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/sdk-rate-limit-handling.md](.changeset/sdk-rate-limit-handling.md)
- [docs/content/docs/tools-direct/authenticating-tools.mdx](docs/content/docs/tools-direct/authenticating-tools.mdx)
- [python/composio/core/models/auth_configs.py](python/composio/core/models/auth_configs.py)
- [python/composio/core/models/connected_accounts.py](python/composio/core/models/connected_accounts.py)
- [python/composio/core/models/toolkits.py](python/composio/core/models/toolkits.py)
- [python/composio/types.py](python/composio/types.py)
- [python/composio/utils/pydantic.py](python/composio/utils/pydantic.py)
- [python/examples/auth_configs.py](python/examples/auth_configs.py)
- [python/examples/connected_accounts.py](python/examples/connected_accounts.py)
- [python/examples/fastapi_app.py](python/examples/fastapi_app.py)
- [python/tests/test_auth_configs.py](python/tests/test_auth_configs.py)
- [python/tests/test_connected_accounts.py](python/tests/test_connected_accounts.py)
- [python/tests/test_type_inference.py](python/tests/test_type_inference.py)
- [ts/packages/core/src/errors/ToolErrors.ts](ts/packages/core/src/errors/ToolErrors.ts)
- [ts/packages/core/src/models/ConnectionRequest.ts](ts/packages/core/src/models/ConnectionRequest.ts)
- [ts/packages/core/src/utils/rateLimit.ts](ts/packages/core/src/utils/rateLimit.ts)
- [ts/packages/core/test/connectedAccounts/connectionRequest.test.ts](ts/packages/core/test/connectedAccounts/connectionRequest.test.ts)
- [ts/packages/core/test/tools/executeSchemaCache.test.ts](ts/packages/core/test/tools/executeSchemaCache.test.ts)

</details>



This page covers the authentication and credential management architecture within the Python SDK. It details the programmatic interfaces for creating and maintaining `AuthConfigs`, linking user accounts via `ConnectedAccounts`, using `AuthScheme` helpers, and handling asynchronous credential polling through `ConnectionRequest`.

---

## 1. Core Architecture & Components

The authentication system separates static configuration blueprints from dynamic user session credentials. **Auth Configs** define organizational parameters (such as scopes, authentication methods, and developer credentials) for a specific toolkit, while **Connected Accounts** store individual user tokens linked to a unique `user_id`.

```mermaid
graph TB
    subgraph "Code Entity Space: python/composio/core/models/"
        AC["AuthConfigs<br/>[python/composio/core/models/auth_configs.py:21-144]()"]
        CA["ConnectedAccounts<br/>[python/composio/core/models/connected_accounts.py]()"]
        CR["ConnectionRequest<br/>[python/composio/core/models/connected_accounts.py:75-161]()"]
        AS["AuthScheme<br/>[python/composio/core/models/connected_accounts.py:164-186]()"]
    end
    
    subgraph "Runtime Operations"
        AC -->|creates| Config["Auth Configuration Blueprint"]
        CA -->|invokes link() / initiate()| CR
        AS -->|formats payload| CA
        CR -->|polls state| Backend["Composio Backend API"]
    end
    
    Config -.->|referenced by| CA
```
*Diagram 1: Natural Language to Code Entity mapping for the Python Authentication subsystem.*

**Sources:** `python/composio/core/models/auth_configs.py:21-145`(), `python/composio/core/models/connected_accounts.py:75-186`()

---

## 2. Managing Auth Configs (`AuthConfigs`)

The `AuthConfigs` resource class provides methods to create, retrieve, update, and manage authentication blueprints programmatically [python/composio/core/models/auth_configs.py:21-24]().

### Key Operations
- **Listing**: `composio.auth_configs.list(**query)` retrieves filtered configurations based on parameters [python/composio/core/models/auth_configs.py:26-33]().
- **Creation**: `composio.auth_configs.create(toolkit, options)` provisions either managed or custom OAuth blueprints [python/composio/core/models/auth_configs.py:35-58]().
- **Lifecycle Control**: `enable(nanoid)` and `disable(nanoid)` alter the availability of a config for the tool router [python/composio/core/models/auth_configs.py:124-144]().

```mermaid
graph LR
    subgraph "AuthConfigs Class API [python/composio/core/models/auth_configs.py:21-144]()"
        C["create()"] --> L["list()"]
        L --> G["get()"]
        G --> U["update()"]
        U --> E["enable() / disable()"]
        E --> D["delete()"]
    end
```
*Diagram 2: `AuthConfigs` state transition methods.*

**Sources:** `python/composio/core/models/auth_configs.py:21-145`(), `python/examples/auth_configs.py:5-79`()

---

## 3. ConnectedAccounts API: `initiate()` vs `link()`

The `ConnectedAccounts` resource coordinates user-level token authorization. 
- `link()` is utilized for Hosted Authentication (Connect Links) where users are redirected to complete authorization, or for direct credential attachment [docs/content/docs/tools-direct/authenticating-tools.mdx:21-23]().
- `initiate()` handles legacy and custom OAuth configuration initializations [docs/content/docs/tools-direct/authenticating-tools.mdx:21-23]().

```mermaid
sequenceDiagram
    participant User as Python Caller
    participant CA as ConnectedAccounts
    participant API as HttpClient
    participant CR as ConnectionRequest
    
    User->>CA: link(user_id, auth_config_id, callback_url)
    CA->>API: POST /connected_accounts
    API-->>CA: {id, status, redirect_url}
    CA-->>CR: ConnectionRequest(id, status, redirect_url)
    CR-->>User: Return request object with redirect URL
```

**Sources:** `python/composio/core/models/connected_accounts.py:75-161`(), `docs/content/docs/tools-direct/authenticating-tools.mdx:120-139`()

---

## 4. AuthScheme Helpers

The `AuthScheme` helper class standardizes payload structures for different authentication methods (`OAUTH1`, `OAUTH2`, `API_KEY`, `BASIC`, `BEARER_TOKEN`, etc.) [python/composio/core/models/connected_accounts.py:164-186](), [python/tests/test_connected_accounts.py:42-136]().

- **OAuth2**: Automatically resolves status to `ACTIVE` if an `access_token` is present; otherwise, it defaults to `INITIALIZING` for redirect flows [python/tests/test_connected_accounts.py:43-76]().
- **API Key / Bearer / Basic**: Formats credentials and sets default status to `ACTIVE` [python/tests/test_connected_accounts.py:111-136]().

**Sources:** `python/composio/core/models/connected_accounts.py:164-186]`, `python/tests/test_connected_accounts.py:42-136`()

---

## 5. ConnectionRequest Polling & Terminal States

When initiating a connection, `ConnectionRequest` manages the polling lifecycle until the account becomes active or encounters an unrecoverable error [python/composio/core/models/connected_accounts.py:75-161]().

### Polling Mechanics
- **Backoff & Delays**: Polling intervals start at `_INITIAL_POLL_DELAY_SECONDS = 1.0` [python/composio/core/models/connected_accounts.py:41](), growing by a factor of `_POLL_DELAY_GROWTH = 1.5` [python/composio/core/models/connected_accounts.py:43()] up to `_MAX_POLL_DELAY_SECONDS = 5.0` [python/composio/core/models/connected_accounts.py:42]().
- **Rate Limit Handling**: If a `RateLimitError` (HTTP 429) occurs, `_retry_after_seconds` inspects the `Retry-After` header to pause polling accordingly without failing the request [python/composio/core/models/connected_accounts.py:61-73]().
- **Terminal States**: The poll loop aborts and throws an `SDKError` if the connection enters `_TERMINAL_CONNECTION_STATES` (`FAILED`, `EXPIRED`, `REVOKED`) [python/composio/core/models/connected_accounts.py:36-38, 133-139]().

```mermaid
graph TD
    subgraph "ConnectionRequest.wait_for_connection() [python/composio/core/models/connected_accounts.py:104-153]()"
        Start["Call wait_for_connection(timeout)"] --> Retrieve["Retrieve Connection Status via HttpClient"]
        Retrieve --> CheckActive{"Status == ACTIVE?"}
        CheckActive -- Yes --> Return[Return ConnectedAccount object]
        CheckActive -- No --> CheckTerminal{"Status in _TERMINAL_CONNECTION_STATES?"}
        CheckTerminal -- Yes --> RaiseTerminal["Raise SDKError (Terminal State)"]
        CheckTerminal -- No --> CheckRateLimit{"RateLimitError (429)?"}
        CheckRateLimit -- Yes --> WaitHeader["Delay = max(delay, Retry-After header)"]
        CheckRateLimit -- No --> GrowDelay["Grow poll_delay (* 1.5, max 5s)"]
        WaitHeader --> CheckTimeout["Deadline exceeded?"]
        GrowDelay --> CheckTimeout
        CheckTimeout -- Yes --> RaiseTimeout["Raise ComposioSDKTimeoutError"]
        CheckTimeout -- No --> Sleep["time.sleep(min(delay, remaining))"]
        Sleep --> Retrieve
    end
```
*Diagram 3: Polling flow and exception handling inside `ConnectionRequest`.*

**Sources:** `python/composio/core/models/connected_accounts.py:36-161`(), `python/tests/test_connected_accounts.py:138-189`()

---

# Page: File Handling System

# File Handling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/composio/core/models/_files.py](python/composio/core/models/_files.py)
- [python/composio/core/models/tool_router_session_files.py](python/composio/core/models/tool_router_session_files.py)
- [python/composio/exceptions.py](python/composio/exceptions.py)
- [python/composio/utils/safe_path.py](python/composio/utils/safe_path.py)
- [python/tests/test_files.py](python/tests/test_files.py)
- [python/tests/test_lazy_cache_directory.py](python/tests/test_lazy_cache_directory.py)
- [python/tests/test_path_join_guardrail.py](python/tests/test_path_join_guardrail.py)
- [python/tests/test_safe_path.py](python/tests/test_safe_path.py)
- [python/tests/test_tool_router_session_files.py](python/tests/test_tool_router_session_files.py)
- [ts/packages/core/src/models/RemoteFile.ts](ts/packages/core/src/models/RemoteFile.ts)
- [ts/packages/core/src/utils/safePath.ts](ts/packages/core/src/utils/safePath.ts)
- [ts/packages/core/test/models/RemoteFile.test.ts](ts/packages/core/test/models/RemoteFile.test.ts)
- [ts/packages/core/test/utils/safePath.test.ts](ts/packages/core/test/utils/safePath.test.ts)

</details>



## Purpose and Scope

The File Handling System provides automatic file upload and download capabilities for tool execution in Composio. When tools require file parameters (images, documents, etc.), the SDK transparently handles uploading local files or fetching files from URLs to S3, then passes secure temporary URLs to the tool execution endpoint. Similarly, when tools return file URLs in their responses, the system can automatically download them to the local filesystem while enforcing strict safe-path guardrails.

Sources: [python/composio/core/models/_files.py:1-190](), [python/composio/core/models/tool_router_session_files.py:1-193]()

## Architecture & Code Entity Mapping

The following diagram bridges the high-level natural language description of file uploads to the actual Python and TypeScript code entities implementing the upload pipeline.

```mermaid
graph TB
    Title["Natural Language to Code: File Upload Pipeline"]
    UserApp["Application Code"] --> ToolCall["Tools.execute()"]
    ToolCall --> FileHelper["FileHelper / FileToolModifier<br/>(python/composio/core/models/_files.py)"]
    FileHelper --> SchemaCheck["_substitute_file_uploads_recursively<br/>(python/tests/test_files.py)"]
    SchemaCheck --> SafePath["assert_safe_path_component / secure_join<br/>(python/composio/utils/safe_path.py)"]
    SafePath --> S3Upload["_upload_bytes_to_s3 / safe_request<br/>(python/composio/core/models/_files.py)"]
    
    style FileHelper fill:#f9f9f9
    style SafePath fill:#f0f0f0
```

Sources: [python/composio/core/models/_files.py:1-190](), [python/composio/utils/safe_path.py:1-169](), [python/tests/test_files.py:105-192]()

## Core Components & Schema Handling

The `FileHelper` class coordinates file uploads and downloads, managing local caching directories (`~/.composio/files/`) and integrity checks via MD5 hashing. 

When analyzing tool schemas, the SDK supports complex union and reference types (`anyOf`, `oneOf`, `allOf`, and `$ref`) rather than requiring direct type attributes, preventing `KeyError` exceptions when evaluating dynamic tool schemas.

```mermaid
graph TB
    Title["Natural Language to Code: Schema Analysis & Resolution"]
    SchemaInput["Tool Input Schema<br/>(JSON Schema)"] --> SchemaAnalyzer["_substitute_file_uploads_recursively<br/>(python/tests/test_files.py)"]
    SchemaAnalyzer --> UnionCheck{"Contains anyOf / oneOf / allOf / $ref?"}
    UnionCheck -->|Yes| Deref["dereference_json_schema<br/>(python/composio/utils/json_schema.py)"]
    UnionCheck -->|No| DirectField["Direct file_uploadable field"]
    Deref --> SafeProcess["FileHelper / FileToolModifier"]
    DirectField --> SafeProcess
    
    style SchemaAnalyzer fill:#f9f9f9
    style Deref fill:#f0f0f0
```

Sources: [python/composio/core/models/_files.py:97-190](), [python/tests/test_files.py:105-192]()

## Upload Flow & S3 Integration

Files involved in tool execution are shared via presigned URLs. The upload pipeline handles both local file paths and HTTP/HTTPS URLs:
1. **Validation & Hashing**: Local files are checked against upload allowlists and sensitive paths, then hashed using MD5 (`usedforsecurity=False` for FIPS compatibility).
2. **Presigned URL Request**: The SDK requests a presigned upload target from the Composio API.
3. **Secure Transfer**: Bytes are uploaded via `safe_request` or `safe_get` with strict timeout controls (`_CONNECT_TIMEOUT = 5`, `_READ_TIMEOUT = 60`) and maximum response size caps (`_MAX_RESPONSE_SIZE = 100 * 1024 * 1024`).

Sources: [python/composio/core/models/_files.py:1-190](), [python/composio/exceptions.py:190-261]()

## Download Flow & RemoteFile

When tool outputs contain files, or when interacting with tool router sessions, the `RemoteFile` model handles fetching and persistence.

```mermaid
sequenceDiagram
    participant User as User Code
    participant RF as RemoteFile
    participant Guard as ssrfSafeFetch / safe_get
    participant Storage as S3 Storage
    
    User->>RF: buffer() or text() or save(path)
    RF->>Guard: downloadUrl evaluation & SSRF check
    Guard->>Storage: GET presigned downloadUrl (stream=True)
    Storage-->>Guard: Streamed binary chunks
    Guard->>Guard: Enforce _MAX_RESPONSE_SIZE limit (100MB)
    Guard-->>RF: Validated payload bytes
    RF-->>User: Resolved data or local file path
```

Sources: [python/composio/core/models/tool_router_session_files.py:82-193](), [ts/packages/core/src/models/RemoteFile.ts:111-187]()

## Safe Path Guardrails

Every field of an API response or untrusted parameter is treated as unvalidated input. To prevent path traversal attacks (`..`), absolute path injection, or writing to reserved device names (`CON`, `NUL`, `COM1`), the SDK enforces strict containment primitives.

- **Anchor on a Constant**: Containment checks must be anchored on trusted roots (such as `get_cache_directory()`), avoiding tainted-vs-tainted comparisons.
- **Validate Before Touching**: Path validation routines like `assert_safe_path_component`, `secure_join`, and `secure_basename_join` execute before any filesystem write or directory creation.
- **Cross-Platform Safety**: Windows reserved device names and invalid characters are sanitized or prefixed on all operating systems to prevent behavioral divergence between POSIX developer machines and Windows deployments.

Sources: [python/composio/utils/safe_path.py:1-169](), [ts/packages/core/src/utils/safePath.ts:1-178](), [python/tests/test_path_join_guardrail.py:1-175]()

## Tool Router Session Files

For session-based agentic workflows, `ToolRouterSessionFilesMount` offers an interface to list, upload, download, and delete files inside a virtual filesystem mount:
- `list(path, cursor, limit)`: Lists contents of the session directory.
- `upload(content, remote_path, mimetype)`: Uploads buffers or local files.
- `download(mount_relative_path)`: Retrieves a `RemoteFile` instance.
- `delete(mount_relative_path)`: Removes a file from the session mount.

Sources: [python/composio/core/models/tool_router_session_files.py:1-193](), [python/tests/test_tool_router_session_files.py:1-172]()

## Error Handling

The file handling system raises specialized exceptions defined under `composio.exceptions`:

| Exception Class | Description |
|-----------------|-------------|
| `SDKFileNotFoundError` | Raised when a local file path specified for upload does not exist. |
| `ResponseTooLargeError` | Raised when a downloaded file or URL response exceeds the 100 MB size limit. |
| `ErrorUploadingFile` | Raised when an S3 upload request receives a non-success HTTP status. |
| `BlockedInternalUrlError` | Raised when a URL file input resolves to a non-public network address (SSRF guard). |
| `SensitiveFilePathBlockedError` | Raised when a local file path matches sensitive system directories or credential patterns. |
| `FileUploadPathNotAllowedError` | Raised when auto-upload is attempted outside allowed upload directories. |
| `UnsafePathComponentError` | Raised when untrusted input contains path traversal components or invalid characters. |
| `RemoteFileDownloadError` | Raised when fetching content for a `RemoteFile` fails. |

Sources: [python/composio/exceptions.py:121-261](), [python/composio/core/models/_files.py:22-29]()

---

# Page: Build, Testing & Distribution

# Build, Testing & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/python-testing/references/nox-make.md](.agents/skills/python-testing/references/nox-make.md)
- [.github/scripts/check-orphan-ci.sh](.github/scripts/check-orphan-ci.sh)
- [.github/workflows/dead-code.yml](.github/workflows/dead-code.yml)
- [.github/workflows/py.test.yml](.github/workflows/py.test.yml)
- [docs/content/changelog/10-20-26-python-provider-free-form-arguments.mdx](docs/content/changelog/10-20-26-python-provider-free-form-arguments.mdx)
- [knip.json](knip.json)
- [python/Makefile](python/Makefile)
- [python/config/vulture_allowlist.py](python/config/vulture_allowlist.py)
- [python/noxfile.py](python/noxfile.py)
- [python/providers/autogen/composio_autogen/provider.py](python/providers/autogen/composio_autogen/provider.py)
- [python/providers/google_adk/composio_google_adk/provider.py](python/providers/google_adk/composio_google_adk/provider.py)
- [python/providers/openai_agents/composio_openai_agents/provider.py](python/providers/openai_agents/composio_openai_agents/provider.py)
- [python/providers/openai_agents/tests/test_openai_agents_provider.py](python/providers/openai_agents/tests/test_openai_agents_provider.py)
- [python/scripts/bump.py](python/scripts/bump.py)
- [python/scripts/create-provider.sh](python/scripts/create-provider.sh)
- [python/tests/test_provider.py](python/tests/test_provider.py)
- [python/tests/test_provider_ref_contract.py](python/tests/test_provider_ref_contract.py)
- [ts/packages/core/test/providers/refContract.test.ts](ts/packages/core/test/providers/refContract.test.ts)
- [ts/packages/core/test/utils/jsonSchema.deref.property.test.ts](ts/packages/core/test/utils/jsonSchema.deref.property.test.ts)
- [ts/packages/providers/openai-agents/test/openai-agents-ref-schemas.test.ts](ts/packages/providers/openai-agents/test/openai-agents-ref-schemas.test.ts)

</details>



This page details the build, testing, scaffolding, and distribution architecture for the Python SDK within the Composio monorepo. It covers the dual `pyproject.toml`/`setup.py` configuration system, `uv` workspace build pipelines, `Makefile` and `noxfile.py` automation tasks, provider scaffolding scripts, and test suites.

---

## 1. Monorepo Workspace & Dual Configuration

The Python workspace maintains a core package (`composio`) alongside modular provider packages under `python/providers/` [python/Makefile:3](). To support both modern PEP 518/621 packaging tools and legacy build systems, every package employs a dual configuration strategy containing both `pyproject.toml` and `setup.py`.

### pyproject.toml and setup.py Setup

- **`pyproject.toml`**: The primary configuration standard used by `uv` and modern pip/build frontends [python/pyproject.toml:1-14](), [python/providers/langchain/pyproject.toml:1-18]().
- **`setup.py`**: Maintained side-by-side for backward compatibility with legacy build pipelines and older pip versions [python/scripts/create-provider.sh:74-104]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    BuildPipeline["Workspace Package Build"]
    TestingSuite["Nox & Pytest Validation"]
    Scaffolding["Provider Generation"]
    end

    subgraph "CodeEntitySpace"
    MakefileTargets["Makefile: build, build-core, sync"]
    NoxSessions["python/noxfile.py: fmt, chk, tst, snt"]
    PytestWorkflows[".github/workflows/py.test.yml"]
    Scripter["python/scripts/create-provider.sh"]
    BumpTool["python/scripts/bump.py"]
    end

    BuildPipeline --> MakefileTargets
    TestingSuite --> NoxSessions
    TestingSuite --> PytestWorkflows
    Scaffolding --> Scripter
    Scaffolding --> BumpTool
```
*Diagram 1: Natural Language Space mapped to Code Entity Space for build, testing, and distribution workflows.*

Sources: [python/pyproject.toml:1-14](), [python/providers/langchain/pyproject.toml:1-18](), [python/scripts/create-provider.sh:51-104]().

---

## 2. Build Pipeline & Makefile Tasks

The root Python build automation is driven by `python/Makefile` and managed via `uv` workspace commands [python/Makefile:1-90](). 

### Key Makefile Targets

| Target | Description | Code Entity / Script |
|---|---|---|
| `clean-build` | Cleans `dist/`, `build/`, and provider build folders | `python/Makefile:9-13` |
| `sync` | Synchronizes virtual environment and installs core in editable mode | `python/Makefile:15-18` |
| `provider` | Installs all provider workspace members locally | `python/Makefile:19-22` |
| `create-provider` | Scaffolds a new framework provider package | `python/Makefile:24-36` |
| `bump` | Executes semantic version bumping across workspace configuration files | `python/Makefile:80-82` |
| `build-core` | Builds the core `composio` distribution package | `python/Makefile:83-84` |
| `build` | Builds core and all provider packages, gathering artifacts into `dist/` | `python/Makefile:86-90` |

```mermaid
graph TD
    Start["make build"] --> Clean["clean-build"]
    Clean --> BuildCore["build-core (.venv/bin/python -m build)"]
    BuildCore --> IterProviders["Iterate PROVIDER_DIRS"]
    IterProviders --> BuildProv["python -m build provider_dir"]
    BuildProv --> CopyArtifacts["cp provider/dist/* dist/"]
    CopyArtifacts --> Done["Artifacts ready in dist/"]
```
*Diagram 2: Sequence of targets executed during `make build`.*

Sources: [python/Makefile:1-90]().

---

## 3. Testing Architecture (Nox & Pytest)

Testing is multi-layered, combining Nox sessions (`python/noxfile.py`), pytest suites, and continuous integration workflows (`.github/workflows/py.test.yml`).

### Nox Sessions

Nox uses `uv` as its default backend (`nox.options.default_venv_backend = "uv"`) [python/noxfile.py:5](). Key validation sessions include:
- `fmt`: Runs `ruff` for lint sorting and code formatting [python/noxfile.py:56-62]().
- `chk`: Runs static type checking via `mypy` alongside linter checks [python/noxfile.py:64-71]().
- `tst`: Executes the primary unit test suite and provider test directories [python/noxfile.py:118-147]().
- `tst_autogen`: Runs Autogen-specific tests within a protobuf-compatible environment [python/noxfile.py:149-161]().
- `tst_typesafe`: Runs TypeSafe provider tests [python/noxfile.py:165-176]().
- `snt`: Executes fast import and initialization sanity checks [python/noxfile.py:179-184]().

### Cross-Provider Ref Contracts

The test suite enforces structural guarantees across provider implementations, such as ensuring that schema `$ref` pointers are properly dereferenced before translation [python/tests/test_provider_ref_contract.py:1-115]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    RefValidation["Ref Resolution Validation"]
    EnvironmentTesting["Matrix Python Version Testing"]
    end

    subgraph "CodeEntitySpace"
    RefContractTest["python/tests/test_provider_ref_contract.py"]
    NoxRunner["python/noxfile.py:tst()"]
    GHWorkflow[".github/workflows/py.test.yml"]
    end

    RefValidation --> RefContractTest
    EnvironmentTesting --> NoxRunner
    EnvironmentTesting --> GHWorkflow
```
*Diagram 3: Natural Language Space to Code Entity Space mapping for testing validations.*

Sources: [python/noxfile.py:1-199](), [.github/workflows/py.test.yml:1-167](), [python/tests/test_provider_ref_contract.py:1-115]().

---

## 4. Provider Scaffolding & Version Management

### Scaffolding via Shell Scripts

New provider packages are generated using `python/scripts/create-provider.sh` (invoked via `make create-provider`) [python/scripts/create-provider.sh:1-120](), [python/Makefile:24-36](). The script accepts a provider name and flags like `--agentic`, generating:
- A directory structure under `python/providers/<provider-name>/` [python/scripts/create-provider.sh:36-48]().
- `pyproject.toml` and `setup.py` templates [python/scripts/create-provider.sh:50-104]().
- An `__init__.py` and provider class implementation extending either `AgenticProvider` or `NonAgenticProvider` [python/scripts/create-provider.sh:106-220]().

### Version Bumping

Semantic version increments across all package configuration files are automated via `python/scripts/bump.py`, which parses `pyproject.toml` and `setup.py` files across workspace members using `click` and `semver` [python/scripts/bump.py:1-164]().

Sources: [python/scripts/create-provider.sh:1-120](), [python/scripts/bump.py:1-164]().

---

# Page: CLI Tool (@composio/cli)

# CLI Tool (@composio/cli)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ts/packages/cli/README.md](ts/packages/cli/README.md)
- [ts/packages/cli/src/bin.ts](ts/packages/cli/src/bin.ts)
- [ts/packages/cli/src/commands/index.ts](ts/packages/cli/src/commands/index.ts)
- [ts/packages/cli/src/commands/root-help.ts](ts/packages/cli/src/commands/root-help.ts)
- [ts/packages/cli/src/effects/create-tool-router-session.ts](ts/packages/cli/src/effects/create-tool-router-session.ts)
- [ts/packages/cli/src/models/toolkits.ts](ts/packages/cli/src/models/toolkits.ts)
- [ts/packages/cli/src/services/composio-clients-cached.ts](ts/packages/cli/src/services/composio-clients-cached.ts)
- [ts/packages/cli/src/services/composio-clients.ts](ts/packages/cli/src/services/composio-clients.ts)
- [ts/packages/cli/src/services/tools-executor.ts](ts/packages/cli/src/services/tools-executor.ts)
- [ts/packages/cli/test/__utils__/services/test-layer.ts](ts/packages/cli/test/__utils__/services/test-layer.ts)
- [ts/packages/cli/test/__utils__/services/toolkits-repository-stub.ts](ts/packages/cli/test/__utils__/services/toolkits-repository-stub.ts)
- [ts/packages/cli/test/src/commands/$default.cmd.test.ts](ts/packages/cli/test/src/commands/$default.cmd.test.ts)
- [ts/packages/cli/test/src/commands/root-help-consistency.test.ts](ts/packages/cli/test/src/commands/root-help-consistency.test.ts)
- [ts/packages/cli/test/src/services/composio-client-singleton.test.ts](ts/packages/cli/test/src/services/composio-client-singleton.test.ts)
- [ts/packages/cli/test/src/services/composio-clients-cached.test.ts](ts/packages/cli/test/src/services/composio-clients-cached.test.ts)

</details>



## Purpose and Scope

The `@composio/cli` package provides a command-line interface for interacting with the Composio Platform. It enables developers to manage tools, toolkits, authentication, connected accounts, and triggers directly from the terminal. The CLI supports both TypeScript and Python project workflows and is distributed as pre-compiled binaries for Linux and macOS platforms.

The CLI acts as a bridge between Natural Language intent and Code Entity execution, allowing users to search for tools using semantic queries and execute them with validated JSON payloads.

For detailed command parameters and outputs, see [Commands Reference](#5.1). For internal service design and Effect-based dependency injection, see [Services Architecture](#5.2). For code generation and setup plugin details, see [Code Generation & Setup Plugins](#5.3). For binary distribution and upgrade pipelines, see [Binary Build, Distribution & Upgrade](#5.4).

Sources: [ts/packages/cli/README.md:1-167](), [ts/packages/cli/package.json:1-99](), [docs/content/docs/cli.mdx:1-15]()

---

## Installation Methods

### Binary Installation (Recommended)

The primary installation method uses a shell script that downloads pre-compiled binaries from GitHub Releases:

```bash
curl -fsSL https://composio.dev/install | bash
```

The `install.sh` script performs the following steps:

1. Detects the operating system and architecture (`uname -ms`)
2. Resolves the target artifact name based on platform:
   - `Darwin x86_64` → `composio-darwin-x64.zip`
   - `Darwin arm64` → `composio-darwin-aarch64.zip`
   - `Linux x86_64` → `composio-linux-x64.zip`
   - `Linux aarch64` → `composio-linux-aarch64.zip`
3. Downloads the appropriate `.zip` archive from the latest GitHub Release
4. Extracts the binary to `~/.composio/bin/composio`
5. Updates shell configuration files (`.bashrc`, `.zshrc`) to add `~/.composio/bin` to `PATH`

Sources: [docs/content/docs/cli.mdx:17-35](), [ts/packages/cli/package.json:29-33]()

### npm Installation (Fallback)

The CLI is also available via npm as a fallback for platforms without pre-built binaries:

```bash
npm install -g @composio/cli
```

Note that `@composio/cli` is marked as private in `package.json` and is not published to npm via the standard Changesets workflow. The npm package serves as a compatibility layer.

Sources: [ts/packages/cli/package.json:6]()

---

## CLI Architecture Overview

The CLI is built using the **Bun** runtime and leverages the **Effect** library for dependency injection, structured concurrency, and command-line parsing.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        User["UserTerminal"]
        SearchIntent["SemanticSearchQuery"]
        ExecuteIntent["ToolExecutionIntent"]
    end

    subgraph "CodeEntitySpace"
        BinEntry["bin.ts"]
        CliMain["cli-main.ts"]
        RootCmd["buildRootCommand src/commands/index.ts"]
        ToolsExec["ToolsExecutor src/services/tools-executor.ts"]
        ClientSingleton["ComposioClientSingleton src/services/composio-clients.ts"]
        ToolkitRepo["ComposioToolkitsRepositoryCached src/services/composio-clients-cached.ts"]
        UserConfig["ComposioCliUserConfig src/services/cli-user-config.ts"]
    end

    subgraph "ExternalInfrastructure"
        API["backend.composio.dev"]
        Keyring["OSKeyring"]
        FileSystem["FileSystem ~/.composio/"]
    end

    User -->|"composio execute GITHUB_ISSUE"| BinEntry
    User -->|"composio search"| BinEntry
    BinEntry --> CliMain
    CliMain --> RootCmd
    RootCmd --> ExecuteIntent
    RootCmd --> SearchIntent
    
    ExecuteIntent --> ToolsExec
    SearchIntent --> ToolkitRepo
    
    ToolsExec --> ClientSingleton
    ToolkitRepo --> ClientSingleton
    ClientSingleton --> API
    
    CliMain --> UserConfig
    UserConfig --> Keyring
    UserConfig --> FileSystem
```
*CLI Architecture Overview: Natural Language Mapping to Code Entities*

The entry point [ts/packages/cli/src/bin.ts:1-27]() handles background worker invocation and dispatches CLI execution to `cli-main.ts`, which wires up Effect layers and executes commands defined in [ts/packages/cli/src/commands/index.ts:73-102]().

Sources: [ts/packages/cli/src/bin.ts:1-27](), [ts/packages/cli/src/commands/index.ts:73-102](), [ts/packages/cli/src/services/tools-executor.ts:113-134](), [ts/packages/cli/src/services/composio-clients.ts:105-126]()

---

## Command Structure & Reference

The CLI uses a hierarchical command structure defined with `effect/cli`.

### Core Command Mapping

| CLI Command | Code Entity / Service | Purpose |
|-------------|-----------------------|---------|
| `login` | `loginCmd` (`src/commands/login/login.cmd.ts`) | Authenticates user and saves key to OS Keyring |
| `execute` | `ToolsExecutor` (`src/services/tools-executor.ts`) | Runs a tool by slug with JSON data |
| `search` | `toolsCmd$Search` (`src/commands/tools/search/tools.search.cmd.ts`) | Semantic search for tools/toolkits |
| `link` | `connectedAccountsCmd$Link` (`src/commands/connected-accounts/link/connected-accounts.link.cmd.ts`) | Connects a new external account (OAuth/API Key) |
| `listen` | `listenCmd` (`src/commands/listen.cmd.ts`) | Real-time trigger event monitoring via Pusher |
| `run` | `runCmd` (`src/commands/run/run.cmd.ts`) | Executes scripts or subagents |

For a complete list of parameters, flags, and usage patterns, see **[Commands Reference](#5.1)**.

Sources: [ts/packages/cli/src/commands/index.ts:73-102](), [ts/packages/cli/src/commands/root-help.ts:55-84](), [ts/packages/cli/README.md:27-52]()

---

## Internal Services & Design Patterns

The CLI utilizes an **Effect-based dependency injection** pattern to manage its internal services, configuration layers, and caching strategies.

### Key Services

- **ComposioClientSingleton**: Manages lazily instantiated clients (`ComposioClientShape`) configured with user API keys, project scopes, and telemetry headers [ts/packages/cli/src/services/composio-clients.ts:105-126]().
- **ToolsExecutor**: Orchestrates tool execution via the Tool Router, handling parameter normalization, permission gates, and file uploads [ts/packages/cli/src/services/tools-executor.ts:113-134]().
- **ComposioToolkitsRepositoryCached**: Provides a caching wrapper around toolkit, tool, and trigger catalogs using atomic writes [ts/packages/cli/src/services/composio-clients-cached.ts:167-173]().
- **ComposioCliUserConfig**: Manages user preferences, developer mode settings, and feature flags.

For a deep dive into the service implementations, caching logic, and Effect dependency layers, see **[Services Architecture](#5.2)**.

Sources: [ts/packages/cli/src/services/composio-clients.ts:105-172](), [ts/packages/cli/src/services/tools-executor.ts:113-134](), [ts/packages/cli/src/services/composio-clients-cached.ts:167-173]()

---

## Execution Flow: Natural Language to Tool Result

This sequence diagram bridges natural language execution intent to the specific TypeScript classes and service methods invoked during tool execution.

```mermaid
sequenceDiagram
    participant User as "UserTerminal"
    participant Cmd as "rootToolsCmd$Execute<br/>tools.execute.cmd.ts"
    participant Exec as "ToolsExecutorLive<br/>tools-executor.ts"
    participant Context as "resolveToolRouterSessionContext<br/>create-tool-router-session.ts"
    participant API as "ComposioBackendAPI<br/>backend.composio.dev"

    User->>Cmd: "composio execute GITHUB_CREATE_ISSUE -d '{}'"
    Cmd->>Exec: execute("GITHUB_CREATE_ISSUE", params)
    Note over Exec: Validate tool input definitions & setup uploadable files
    Exec->>Context: resolveToolRouterSessionContext(client, userId, options)
    Context->>API: POST /api/v1/tool-router/sessions
    API-->>Context: SessionId & Connection Details
    Context-->>Exec: ToolRouterSessionContext
    Exec->>API: POST /api/v1/tool-router/execute
    API-->>Exec: SessionExecuteResponse
    Exec-->>Cmd: ToolExecuteResponse
    Cmd->>User: Formatted JSON/Table Output
```
*Execution Flow: Command Line Invocation to Tool Router API*

Sources: [ts/packages/cli/src/services/tools-executor.ts:113-134](), [ts/packages/cli/src/effects/create-tool-router-session.ts:58-75](), [ts/packages/cli/src/commands/index.ts:97]()

---

## Code Generation & Setup Plugins

The CLI includes advanced pipeline generators that introspect remote toolkit schemas and produce typed client code and agent host integrations.

- **`generate` Pipelines**: Automatically detect project language (Python or TypeScript) and generate type stubs for toolkits, tools, and triggers using `ts-builders` [ts/packages/cli/README.md:45-47]().
- **`setup` Plugin Installation**: Installs CLI skills and agent host configurations for platforms like Claude Code, Codex, and OpenClaw [ts/packages/cli/README.md:25,49]().

For detailed implementation of generation pipelines and stub builders, see [Code Generation & Setup Plugins](#5.3).

Sources: [ts/packages/cli/README.md:25,45-49](), [ts/packages/cli/src/commands/generate/generate.cmd.ts]()

---

## Binary Build, Distribution & Upgrade

The CLI is packaged and distributed via automated release workflows targeting multiple OS platforms.

- **Bun Cross-Compilation**: Compiles self-contained binaries for `linux-x64`, `linux-arm64`, `darwin-x64`, and `darwin-arm64`.
- **Distribution & Self-Upgrade**: Integrates with GitHub Releases to provide seamless binary downloads via `install.sh` and self-upgrade checks via `composio upgrade` [ts/packages/cli/README.md:48]().

For build scripts, cross-compilation configurations, and release mechanics, see [Binary Build, Distribution & Upgrade](#5.4).

Sources: [ts/packages/cli/README.md:48](), [ts/packages/cli/package.json:29-33]()

---

## Child Pages
- [Commands Reference](#5.1) — Detailed documentation of all CLI commands, parameters, and usage patterns.
- [Services Architecture](#5.2) — Internal logic of the CLI, including Effect-based DI, caching, and client singletons.
- [Code Generation & Setup Plugins](#5.3) — Technical details of code generation pipelines, stub builders, and setup skills.
- [Binary Build, Distribution & Upgrade](#5.4) — Bun compilation targets, release workflows, and upgrade management.

---

# Page: Commands Reference

# Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ts/e2e-tests/_utils/test/image-lifecycle.test.ts](ts/e2e-tests/_utils/test/image-lifecycle.test.ts)
- [ts/e2e-tests/_utils/tsconfig.json](ts/e2e-tests/_utils/tsconfig.json)
- [ts/e2e-tests/cli/toolkits/info/README.md](ts/e2e-tests/cli/toolkits/info/README.md)
- [ts/e2e-tests/cli/toolkits/info/e2e.test.ts](ts/e2e-tests/cli/toolkits/info/e2e.test.ts)
- [ts/e2e-tests/cli/toolkits/info/package.json](ts/e2e-tests/cli/toolkits/info/package.json)
- [ts/e2e-tests/cli/toolkits/list/README.md](ts/e2e-tests/cli/toolkits/list/README.md)
- [ts/e2e-tests/cli/toolkits/list/e2e.test.ts](ts/e2e-tests/cli/toolkits/list/e2e.test.ts)
- [ts/e2e-tests/cli/toolkits/list/package.json](ts/e2e-tests/cli/toolkits/list/package.json)
- [ts/e2e-tests/cli/toolkits/search/README.md](ts/e2e-tests/cli/toolkits/search/README.md)
- [ts/e2e-tests/cli/toolkits/search/e2e.test.ts](ts/e2e-tests/cli/toolkits/search/e2e.test.ts)
- [ts/e2e-tests/runtimes/node/typescript-mjs-import-nodenext/.gitignore](ts/e2e-tests/runtimes/node/typescript-mjs-import-nodenext/.gitignore)
- [ts/e2e-tests/runtimes/node/typescript-mjs-import-nodenext/fixtures/generated/codeinterpreter.ts](ts/e2e-tests/runtimes/node/typescript-mjs-import-nodenext/fixtures/generated/codeinterpreter.ts)
- [ts/e2e-tests/runtimes/node/typescript-mjs-import-nodenext/fixtures/generated/index.ts](ts/e2e-tests/runtimes/node/typescript-mjs-import-nodenext/fixtures/generated/index.ts)
- [ts/packages/cli/CONTRIBUTING.md](ts/packages/cli/CONTRIBUTING.md)
- [ts/packages/cli/GLOSSARY.md](ts/packages/cli/GLOSSARY.md)
- [ts/packages/cli/scripts/mock-toolkits-server.ts](ts/packages/cli/scripts/mock-toolkits-server.ts)
- [ts/packages/cli/src/analytics/command-input.ts](ts/packages/cli/src/analytics/command-input.ts)
- [ts/packages/cli/src/commands/COMMANDS.md](ts/packages/cli/src/commands/COMMANDS.md)
- [ts/packages/cli/src/commands/auth-configs/auth-configs.cmd.ts](ts/packages/cli/src/commands/auth-configs/auth-configs.cmd.ts)
- [ts/packages/cli/src/commands/auth-configs/create/auth-configs.create.handler.ts](ts/packages/cli/src/commands/auth-configs/create/auth-configs.create.handler.ts)
- [ts/packages/cli/src/commands/auth-configs/info/auth-configs.info.handler.ts](ts/packages/cli/src/commands/auth-configs/info/auth-configs.info.handler.ts)
- [ts/packages/cli/src/commands/connected-accounts/connected-accounts.cmd.ts](ts/packages/cli/src/commands/connected-accounts/connected-accounts.cmd.ts)
- [ts/packages/cli/src/commands/connected-accounts/link/connected-accounts.link.handler.ts](ts/packages/cli/src/commands/connected-accounts/link/connected-accounts.link.handler.ts)
- [ts/packages/cli/src/commands/connections/list/connections.list.handler.ts](ts/packages/cli/src/commands/connections/list/connections.list.handler.ts)
- [ts/packages/cli/src/commands/connections/remove/connections.remove.handler.ts](ts/packages/cli/src/commands/connections/remove/connections.remove.handler.ts)
- [ts/packages/cli/src/commands/dev.cmd.ts](ts/packages/cli/src/commands/dev.cmd.ts)
- [ts/packages/cli/src/commands/surface.ts](ts/packages/cli/src/commands/surface.ts)
- [ts/packages/cli/src/commands/toolkits/format.ts](ts/packages/cli/src/commands/toolkits/format.ts)
- [ts/packages/cli/src/commands/toolkits/toolkits.cmd.ts](ts/packages/cli/src/commands/toolkits/toolkits.cmd.ts)
- [ts/packages/cli/src/commands/tools/execute/tools.execute.arguments.ts](ts/packages/cli/src/commands/tools/execute/tools.execute.arguments.ts)
- [ts/packages/cli/src/commands/tools/execute/tools.execute.cmd.ts](ts/packages/cli/src/commands/tools/execute/tools.execute.cmd.ts)
- [ts/packages/cli/src/commands/tools/execute/tools.execute.context.ts](ts/packages/cli/src/commands/tools/execute/tools.execute.context.ts)
- [ts/packages/cli/src/commands/tools/execute/tools.execute.debug.ts](ts/packages/cli/src/commands/tools/execute/tools.execute.debug.ts)
- [ts/packages/cli/src/commands/tools/execute/tools.execute.errors.ts](ts/packages/cli/src/commands/tools/execute/tools.execute.errors.ts)
- [ts/packages/cli/src/commands/tools/execute/tools.execute.failure.ts](ts/packages/cli/src/commands/tools/execute/tools.execute.failure.ts)
- [ts/packages/cli/src/commands/tools/execute/tools.execute.format.ts](ts/packages/cli/src/commands/tools/execute/tools.execute.format.ts)
- [ts/packages/cli/src/commands/tools/info/tools.info.handler.ts](ts/packages/cli/src/commands/tools/info/tools.info.handler.ts)
- [ts/packages/cli/src/commands/tools/search/tools.search.handler.ts](ts/packages/cli/src/commands/tools/search/tools.search.handler.ts)
- [ts/packages/cli/src/commands/triggers/commands/triggers.listen.cmd.ts](ts/packages/cli/src/commands/triggers/commands/triggers.listen.cmd.ts)
- [ts/packages/cli/src/commands/triggers/create/triggers.create.handler.ts](ts/packages/cli/src/commands/triggers/create/triggers.create.handler.ts)
- [ts/packages/cli/src/commands/triggers/enable/triggers.enable.handler.ts](ts/packages/cli/src/commands/triggers/enable/triggers.enable.handler.ts)
- [ts/packages/cli/src/commands/triggers/filter.ts](ts/packages/cli/src/commands/triggers/filter.ts)
- [ts/packages/cli/src/commands/triggers/format.ts](ts/packages/cli/src/commands/triggers/format.ts)
- [ts/packages/cli/src/commands/triggers/triggers.cmd.ts](ts/packages/cli/src/commands/triggers/triggers.cmd.ts)
- [ts/packages/cli/src/services/list-all-connected-accounts.ts](ts/packages/cli/src/services/list-all-connected-accounts.ts)
- [ts/packages/cli/src/services/triggers-realtime.ts](ts/packages/cli/src/services/triggers-realtime.ts)
- [ts/packages/cli/test/__utils__/layers/accounts.ts](ts/packages/cli/test/__utils__/layers/accounts.ts)
- [ts/packages/cli/test/__utils__/layers/connected-accounts.ts](ts/packages/cli/test/__utils__/layers/connected-accounts.ts)
- [ts/packages/cli/test/src/commands/auth-configs/create/auth-configs.create.cmd.test.ts](ts/packages/cli/test/src/commands/auth-configs/create/auth-configs.create.cmd.test.ts)
- [ts/packages/cli/test/src/commands/auth-configs/create/auth-configs.create.handler.test.ts](ts/packages/cli/test/src/commands/auth-configs/create/auth-configs.create.handler.test.ts)
- [ts/packages/cli/test/src/commands/auth-configs/info/auth-configs.info.cmd.test.ts](ts/packages/cli/test/src/commands/auth-configs/info/auth-configs.info.cmd.test.ts)
- [ts/packages/cli/test/src/commands/auth-configs/info/auth-configs.info.handler.test.ts](ts/packages/cli/test/src/commands/auth-configs/info/auth-configs.info.handler.test.ts)
- [ts/packages/cli/test/src/commands/commands-map.test.ts](ts/packages/cli/test/src/commands/commands-map.test.ts)
- [ts/packages/cli/test/src/commands/connected-accounts/link/connected-accounts.link.client.cmd.test.ts](ts/packages/cli/test/src/commands/connected-accounts/link/connected-accounts.link.client.cmd.test.ts)
- [ts/packages/cli/test/src/commands/connected-accounts/link/connected-accounts.link.handler.test.ts](ts/packages/cli/test/src/commands/connected-accounts/link/connected-accounts.link.handler.test.ts)
- [ts/packages/cli/test/src/commands/connections/list/connections.list.cmd.test.ts](ts/packages/cli/test/src/commands/connections/list/connections.list.cmd.test.ts)
- [ts/packages/cli/test/src/commands/connections/remove/connections.remove.cmd.test.ts](ts/packages/cli/test/src/commands/connections/remove/connections.remove.cmd.test.ts)
- [ts/packages/cli/test/src/commands/errors.test.ts](ts/packages/cli/test/src/commands/errors.test.ts)
- [ts/packages/cli/test/src/commands/request-failures.client.test.ts](ts/packages/cli/test/src/commands/request-failures.client.test.ts)
- [ts/packages/cli/test/src/commands/surface.test.ts](ts/packages/cli/test/src/commands/surface.test.ts)
- [ts/packages/cli/test/src/commands/tools/info/tools.info.cmd.test.ts](ts/packages/cli/test/src/commands/tools/info/tools.info.cmd.test.ts)
- [ts/packages/cli/test/src/commands/tools/info/tools.info.handler.test.ts](ts/packages/cli/test/src/commands/tools/info/tools.info.handler.test.ts)
- [ts/packages/cli/test/src/commands/tools/search/tools.search.cmd.test.ts](ts/packages/cli/test/src/commands/tools/search/tools.search.cmd.test.ts)
- [ts/packages/cli/test/src/commands/triggers/create/triggers.create.cmd.test.ts](ts/packages/cli/test/src/commands/triggers/create/triggers.create.cmd.test.ts)
- [ts/packages/cli/test/src/commands/triggers/enable/triggers.enable.cmd.test.ts](ts/packages/cli/test/src/commands/triggers/enable/triggers.enable.cmd.test.ts)
- [ts/packages/cli/test/src/commands/triggers/filter.test.ts](ts/packages/cli/test/src/commands/triggers/filter.test.ts)
- [ts/packages/cli/test/src/commands/triggers/triggers.listen.cmd.test.ts](ts/packages/cli/test/src/commands/triggers/triggers.listen.cmd.test.ts)
- [ts/packages/cli/test/src/services/triggers-realtime.test.ts](ts/packages/cli/test/src/services/triggers-realtime.test.ts)

</details>



This page documents all available commands in the Composio CLI (`@composio/cli`), detailing their parameters, options, output formatting, implementation modules, and data flow. For details on the underlying Effect-based architecture and services, see [Services Architecture](#5.2). For code generation workflows, see [Code Generation & Setup Plugins](#5.3).

---

## Overview & Command Organization

The Composio CLI is built using the Effect CLI framework and structured hierarchically into root commands, subcommands, and developer-tree (`dev`) extensions. Command aliases are normalized before execution, mapping convenience words like `search`, `execute`, `link`, and `listen` to their fully-qualified command definitions.

Sources: [ts/packages/cli/src/commands/COMMANDS.md:1-29](), [ts/packages/cli/src/commands/index.ts:26-117]()

---

## Basic & Authentication Commands

### version
- **Purpose**: Prints the current version of the Composio CLI binary and SDK packages.
- **Usage**: `composio version`
- **Output**: Semantic version string (e.g., `3.x.x`).

### whoami
- **Purpose**: Displays the currently logged-in user profile, organization ID, and active user API key context.
- **Usage**: `composio whoami`
- **Options**: None.
- **Output**: Formatted plain text or JSON user attributes.

### login
- **Purpose**: Authenticates the CLI session via browser-based OAuth or direct API keys.
- **Usage**: `composio login [--no-browser] [--user-api-key <key>] [--org <id/name>] [-y] [--agent]`
- **Parameters**:
  - `--no-browser`: Bypasses browser launch, outputting a verification link directly.
  - `--user-api-key`: Authenticates non-interactively using a raw Composio user API key.
  - `--org`: Specifies the target default organization ID or name.
  - `-y, --yes`: Skips organization picker prompts.
  - `--agent`: Authenticates using a Composio agent identity.
- **Implementation**: Primes cached consumer toolkits and stores encrypted session tokens.

Sources: [ts/packages/cli/src/commands/COMMANDS.md:16-22]()

### logout
- **Purpose**: Clears local CLI authentication state and cached credentials.
- **Usage**: `composio logout`

### init
- **Purpose**: Initializes a new Composio project configuration in the current working directory, setting up project files and environment templates.
- **Usage**: `composio init`

### setup
- **Purpose**: Installs agent-host plugins, skills, and configuration hooks required for local agent integration.
- **Usage**: `composio setup`

Sources: [ts/packages/cli/src/commands/COMMANDS.md:1-29]()

---

## Tool Commands (`tools`)

The `tools` command group supports direct discovery, schema inspection, and execution of individual tool integrations.

### tools search / search (alias)
- **Purpose**: Search for tools or toolkits by natural language query.
- **Usage**: `composio tools search <query> [--limit <n>] [--json]`

### tools info
- **Purpose**: Inspect the exact input/output JSON schemas and parameter requirements for a specific tool slug.
- **Usage**: `composio tools info <slug>`

### tools execute / execute (alias)
- **Purpose**: Executes a tool synchronously using provided JSON arguments.
- **Usage**: `composio execute <slug> [-d <json>] [--user-id <id>] [--skip-connection-check] [--get-schema]`
- **Parameters**:
  - `<slug>`: Tool slug identifier (e.g., `GITHUB_CREATE_ISSUE`).
  - `--data, -d`: JSON payload string, `@file` path, or `-` for stdin.
  - `--user-id`: Overrides the default developer project user ID.
  - `--get-schema`: Outputs validation schemas without executing the tool call.
  - `--skip-connection-check`: Bypasses active connection verification.

Sources: [ts/packages/cli/src/commands/tools/commands/tools.execute.cmd.ts:67-108]()

---

## Toolkit Commands (`toolkits`)

### toolkits list
- **Purpose**: List available toolkits, their current versions, tools count, and connection status.
- **Usage**: `composio toolkits list [--query <text>] [--limit <n>] [--connected] [--user-id <id>]`
- **Output Formats**: Human-readable table (`formatToolkitsTable`) or JSON (`formatToolkitsJson`).

### toolkits info
- **Purpose**: Display detailed metadata, available versions, and auth configuration schemas for a specific toolkit.
- **Usage**: `composio toolkits info <slug> [--user-id <id>] [--all]`

Sources: [ts/packages/cli/src/commands/toolkits/format.ts:43-183](), [ts/e2e-tests/cli/toolkits/list/e2e.test.ts:29-40]()

---

## Connected Accounts & Connections

### connected-accounts link / link (alias)
- **Purpose**: Link and authenticate a user account for a target toolkit using OAuth or API keys.
- **Usage**: `composio link [<toolkit>] [--user-id <id>] [--no-wait] [--alias <name>] [--list]`
- **Behavior**: Generates Connect Links, launches browsers, and polls `client.connectedAccounts.retrieve()` until active.

### connections list
- **Purpose**: List connection statuses as JSON, grouped by toolkit slug with account IDs, aliases, and word IDs.
- **Usage**: `composio connections list [--toolkit <slug>]`

### connections remove
- **Purpose**: Interactively remove or disconnect an existing account connection.
- **Usage**: `composio connections remove <account>`
- **Parameters**: `<account>` accepts toolkit slugs, aliases, word IDs, or connected account IDs.

Sources: [ts/packages/cli/src/commands/connections/remove/connections.remove.cmd.test.ts:16-74]()

---

## Triggers & Realtime Events (`triggers`)

The `triggers` command group manages webhook-based and polling trigger instances.

### triggers list
- **Purpose**: Lists registered trigger definitions across toolkits.
- **Usage**: `composio triggers list`

### triggers info
- **Purpose**: Displays detailed schema configuration and payload specifications for a trigger type.
- **Usage**: `composio triggers info <trigger-slug>`

### triggers status
- **Purpose**: Inspects active trigger instances and their operational state.
- **Usage**: `composio triggers status`

### triggers create
- **Purpose**: Instantiates a new trigger subscription for a connected account.
- **Usage**: `composio triggers create <trigger-slug> [--connected-account-id <id>] [--trigger-config <json>] [--user-id <id>]`

### triggers enable / triggers disable
- **Purpose**: Enables or disables an existing trigger instance.
- **Usage**: `composio triggers enable <trigger-id>` / `composio triggers disablle <trigger-id>`

### triggers listen / listen (alias)
- **Purpose**: Subscribes to realtime trigger events over Pusher websockets with optional webhook forwarding or file output logging.
- **Usage**: `composio dev triggers listen [--toolkits <slugs>] [--trigger-id <id>] [--connected-account-id <id>] [--trigger-slug <slugs>] [--json] [--table] [--max-events <n>] [--forward <url>] [--out <file>] [--fail-fast]`
- **Implementation**: Connects via `TriggersRealtime` service using `cli.realtime.credentials` and authenticates private channels via `cli.realtime.auth` [ts/packages/cli/src/services/triggers-realtime.ts:95-165](). Filters incoming payloads through `matchesTriggerListenFilters` [ts/packages/cli/src/commands/triggers/filter.ts:21-52]().

Sources: [ts/packages/cli/src/commands/triggers/commands/triggers.listen.cmd.ts:151-176](), [ts/packages/cli/src/services/triggers-realtime.ts:95-165]()

---

## Code Generation, Development & Run Commands

### generate
- **Purpose**: Generates TypeScript or Python toolkit client bindings from schemas.
- **Usage**: `composio generate [ts|py]`

### dev
- **Purpose**: Namespace for developer utilities, local mock servers, and debugging extensions.
- **Usage**: `composio dev <subcommand>`

### run
- **Purpose**: Executes automated workflows or tasks defined within the project configuration.
- **Usage**: `composio run <task>`

Sources: [ts/packages/cli/src/commands/COMMANDS.md:1-29]()

---

## Architecture to Code Mapping

### Diagram 1: Tool & Toolkit Commands Mapping
This diagram bridges the natural language commands for tool/toolkit exploration and execution to their underlying TypeScript code entities in the CLI codebase.

```mermaid
graph TB
    NL_Search[""Natural Language: Search Tools/Toolkits""] --> CmdSearch[""Command Definition: toolsSearch / toolkitsList""]
    NL_Exec[""Natural Language: Execute Tool""] --> CmdExec[""Command Module: toolsCmd$Execute<br/>ts/packages/cli/src/commands/tools/commands/tools.execute.cmd.ts""]
    NL_Info[""Natural Language: Toolkit Details""] --> CmdInfo[""Formatter Utility: formatToolkitInfo<br/>ts/packages/cli/src/commands/toolkits/format.ts""]

    CmdSearch --> Repo[""ComposioToolkitsRepository<br/>ts/packages/cli/src/services/composio-clients""]
    CmdExec --> Validator[""validateToolInputArguments<br/>ts/packages/cli/src/services/tool-input-validation""]
    CmdExec --> Executor[""ToolsExecutor<br/>ts/packages/cli/src/services/tools-executor""]
    
    Repo --> API["""Composio Client API v3.1""]
    Validator --> API
    Executor --> API

    style NL_Search fill:#f9f9f9,stroke:#333,stroke-width:2px
    style NL_Exec fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CmdExec fill:#fefefe,stroke:#333,stroke-width:2px
    style Executor fill:#fefefe,stroke:#333,stroke-width:2px
```

**Title:** Natural Language Space to Code Entity Space: Tool & Toolkit Routing

Sources: [ts/packages/cli/src/commands/tools/commands/tools.execute.cmd.ts:1-120](), [ts/packages/cli/src/commands/toolkits/format.ts:144-183]()

### Diagram 2: Triggers Realtime Subscription Mapping
This diagram maps natural language trigger subscription requests to the Effect services and pusher integration modules responsible for event handling.

```mermaid
graph TB
    NL_Listen[""Natural Language: Listen to Triggers""] --> CmdListen[""Command Definition: triggersCmd$Listen<br/>ts/packages/cli/src/commands/triggers/commands/triggers.listen.cmd.ts""]
    
    CmdListen --> Realtime[""TriggersRealtime Service<br/>ts/packages/cli/src/services/triggers-realtime.ts""]
    CmdListen --> Filter[""matchesTriggerListenFilters<br/>ts/packages/cli/src/commands/triggers/filter.ts""]
    CmdListen --> UI[""TerminalUI<br/>ts/packages/cli/src/services/terminal-ui""]

    Realtime --> Pusher[""resolvePusherConstructor<br/>ts/packages/cli/src/services/triggers-realtime.ts""]
    Pusher --> PusherSDK[""Pusher WebSocket Client""]
    
    Filter --> EventMatch[""Event Payload Matcher""]

    style NL_Listen fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CmdListen fill:#fefefe,stroke:#333,stroke-width:2px
    style Realtime fill:#fefefe,stroke:#333,stroke-width:2px
```

**Title:** Natural Language Space to Code Entity Space: Realtime Triggers Pipeline

Sources: [ts/packages/cli/src/commands/triggers/commands/triggers.listen.cmd.ts:151-207](), [ts/packages/cli/src/services/triggers-realtime.ts:78-165](), [ts/packages/cli/src/commands/triggers/filter.ts:21-52]()

---

# Page: Services Architecture

# Services Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/cli-command/SKILL.md](.agents/skills/cli-command/SKILL.md)
- [.agents/skills/cli-command/references/command-example.md](.agents/skills/cli-command/references/command-example.md)
- [.agents/skills/cli-command/references/data-and-lifecycle.md](.agents/skills/cli-command/references/data-and-lifecycle.md)
- [.agents/skills/cli-command/references/design.md](.agents/skills/cli-command/references/design.md)
- [.agents/skills/cli-command/references/implementation.md](.agents/skills/cli-command/references/implementation.md)
- [.agents/skills/effect-v4/SKILL.md](.agents/skills/effect-v4/SKILL.md)
- [.agents/skills/effect-v4/references/cli-surface.md](.agents/skills/effect-v4/references/cli-surface.md)
- [.agents/skills/effect-v4/references/core-patterns.md](.agents/skills/effect-v4/references/core-patterns.md)
- [.agents/skills/effect-v4/references/upgrade-workflow.md](.agents/skills/effect-v4/references/upgrade-workflow.md)
- [.agents/skills/effect-v4/versions.json](.agents/skills/effect-v4/versions.json)
- [.agents/skills/typescript-testing/SKILL.md](.agents/skills/typescript-testing/SKILL.md)
- [.agents/skills/typescript-testing/references/effect-v4-cli.md](.agents/skills/typescript-testing/references/effect-v4-cli.md)
- [.agents/skills/typescript-testing/references/test-commands.md](.agents/skills/typescript-testing/references/test-commands.md)
- [.gitignore](.gitignore)
- [test/cli-skills.test.ts](test/cli-skills.test.ts)
- [ts/e2e-tests/cli/README.md](ts/e2e-tests/cli/README.md)
- [ts/e2e-tests/cli/upgrade/README.md](ts/e2e-tests/cli/upgrade/README.md)
- [ts/e2e-tests/cli/upgrade/package.json](ts/e2e-tests/cli/upgrade/package.json)
- [ts/e2e-tests/cli/version/README.md](ts/e2e-tests/cli/version/README.md)
- [ts/e2e-tests/cli/version/e2e.test.ts](ts/e2e-tests/cli/version/e2e.test.ts)
- [ts/e2e-tests/cli/whoami/README.md](ts/e2e-tests/cli/whoami/README.md)
- [ts/packages/cli/README.md](ts/packages/cli/README.md)
- [ts/packages/cli/src/analytics/dispatch.ts](ts/packages/cli/src/analytics/dispatch.ts)
- [ts/packages/cli/src/commands/index.ts](ts/packages/cli/src/commands/index.ts)
- [ts/packages/cli/src/commands/init.cmd.ts](ts/packages/cli/src/commands/init.cmd.ts)
- [ts/packages/cli/src/commands/logout.cmd.ts](ts/packages/cli/src/commands/logout.cmd.ts)
- [ts/packages/cli/src/commands/root-help.ts](ts/packages/cli/src/commands/root-help.ts)
- [ts/packages/cli/src/commands/version.cmd.ts](ts/packages/cli/src/commands/version.cmd.ts)
- [ts/packages/cli/src/commands/whoami.cmd.ts](ts/packages/cli/src/commands/whoami.cmd.ts)
- [ts/packages/cli/src/constants.ts](ts/packages/cli/src/constants.ts)
- [ts/packages/cli/src/effects/create-tool-router-session.ts](ts/packages/cli/src/effects/create-tool-router-session.ts)
- [ts/packages/cli/src/effects/decode-connected-account-list.ts](ts/packages/cli/src/effects/decode-connected-account-list.ts)
- [ts/packages/cli/src/effects/handle-agent-auth-error.ts](ts/packages/cli/src/effects/handle-agent-auth-error.ts)
- [ts/packages/cli/src/models/connected-accounts.ts](ts/packages/cli/src/models/connected-accounts.ts)
- [ts/packages/cli/src/models/toolkits.ts](ts/packages/cli/src/models/toolkits.ts)
- [ts/packages/cli/src/services/agent-host-env.ts](ts/packages/cli/src/services/agent-host-env.ts)
- [ts/packages/cli/src/services/command-lifecycle-telemetry.ts](ts/packages/cli/src/services/command-lifecycle-telemetry.ts)
- [ts/packages/cli/src/services/composio-account.ts](ts/packages/cli/src/services/composio-account.ts)
- [ts/packages/cli/src/services/composio-clients-cached.ts](ts/packages/cli/src/services/composio-clients-cached.ts)
- [ts/packages/cli/src/services/composio-clients.ts](ts/packages/cli/src/services/composio-clients.ts)
- [ts/packages/cli/src/services/composio-resource-operations.ts](ts/packages/cli/src/services/composio-resource-operations.ts)
- [ts/packages/cli/src/services/connected-account-selection.ts](ts/packages/cli/src/services/connected-account-selection.ts)
- [ts/packages/cli/src/services/invocation-hook.ts](ts/packages/cli/src/services/invocation-hook.ts)
- [ts/packages/cli/src/services/plugin-hint.ts](ts/packages/cli/src/services/plugin-hint.ts)
- [ts/packages/cli/src/services/setup-command-error.ts](ts/packages/cli/src/services/setup-command-error.ts)
- [ts/packages/cli/src/services/terminal-ui.ts](ts/packages/cli/src/services/terminal-ui.ts)
- [ts/packages/cli/src/services/tool-input-validation.ts](ts/packages/cli/src/services/tool-input-validation.ts)
- [ts/packages/cli/src/services/tool-router-session-connections.ts](ts/packages/cli/src/services/tool-router-session-connections.ts)
- [ts/packages/cli/src/services/tools-executor.ts](ts/packages/cli/src/services/tools-executor.ts)
- [ts/packages/cli/src/utils/memoize-in-process.ts](ts/packages/cli/src/utils/memoize-in-process.ts)
- [ts/packages/cli/test/__utils__/layers/invocation-hooks.ts](ts/packages/cli/test/__utils__/layers/invocation-hooks.ts)
- [ts/packages/cli/test/__utils__/services/stub-composio-client.ts](ts/packages/cli/test/__utils__/services/stub-composio-client.ts)
- [ts/packages/cli/test/__utils__/services/terminal-ui-test.ts](ts/packages/cli/test/__utils__/services/terminal-ui-test.ts)
- [ts/packages/cli/test/__utils__/services/test-layer.ts](ts/packages/cli/test/__utils__/services/test-layer.ts)
- [ts/packages/cli/test/__utils__/services/toolkits-repository-stub.ts](ts/packages/cli/test/__utils__/services/toolkits-repository-stub.ts)
- [ts/packages/cli/test/__utils__/vitest.setup.ts](ts/packages/cli/test/__utils__/vitest.setup.ts)
- [ts/packages/cli/test/src/analytics.dispatch.test.ts](ts/packages/cli/test/src/analytics.dispatch.test.ts)
- [ts/packages/cli/test/src/commands/$default.cmd.test.ts](ts/packages/cli/test/src/commands/$default.cmd.test.ts)
- [ts/packages/cli/test/src/commands/config/config.experimental.cmd.test.ts](ts/packages/cli/test/src/commands/config/config.experimental.cmd.test.ts)
- [ts/packages/cli/test/src/commands/init.cmd.test.ts](ts/packages/cli/test/src/commands/init.cmd.test.ts)
- [ts/packages/cli/test/src/commands/root-help-consistency.test.ts](ts/packages/cli/test/src/commands/root-help-consistency.test.ts)
- [ts/packages/cli/test/src/commands/whoami.cmd.test.ts](ts/packages/cli/test/src/commands/whoami.cmd.test.ts)
- [ts/packages/cli/test/src/effect-errors/cause-characterization.test.ts](ts/packages/cli/test/src/effect-errors/cause-characterization.test.ts)
- [ts/packages/cli/test/src/effects/compare-semver.test.ts](ts/packages/cli/test/src/effects/compare-semver.test.ts)
- [ts/packages/cli/test/src/effects/decode-connected-account-list.test.ts](ts/packages/cli/test/src/effects/decode-connected-account-list.test.ts)
- [ts/packages/cli/test/src/effects/install-skill.test.ts](ts/packages/cli/test/src/effects/install-skill.test.ts)
- [ts/packages/cli/test/src/models/project-keys.test.ts](ts/packages/cli/test/src/models/project-keys.test.ts)
- [ts/packages/cli/test/src/services/backend-mismatch-warning.test.ts](ts/packages/cli/test/src/services/backend-mismatch-warning.test.ts)
- [ts/packages/cli/test/src/services/command-lifecycle-telemetry.test.ts](ts/packages/cli/test/src/services/command-lifecycle-telemetry.test.ts)
- [ts/packages/cli/test/src/services/composio-client-singleton.test.ts](ts/packages/cli/test/src/services/composio-client-singleton.test.ts)
- [ts/packages/cli/test/src/services/composio-clients-cached.test.ts](ts/packages/cli/test/src/services/composio-clients-cached.test.ts)
- [ts/packages/cli/test/src/services/composio-clients.test.ts](ts/packages/cli/test/src/services/composio-clients.test.ts)
- [ts/packages/cli/test/src/services/connected-account-selection.test.ts](ts/packages/cli/test/src/services/connected-account-selection.test.ts)
- [ts/packages/cli/test/src/services/invocation-hooks-test-layer.test.ts](ts/packages/cli/test/src/services/invocation-hooks-test-layer.test.ts)
- [ts/packages/cli/test/src/services/plugin-hint.test.ts](ts/packages/cli/test/src/services/plugin-hint.test.ts)
- [ts/packages/cli/test/src/services/terminal-ui.test.ts](ts/packages/cli/test/src/services/terminal-ui.test.ts)
- [ts/packages/cli/test/src/utils/memoize-in-process.test.ts](ts/packages/cli/test/src/utils/memoize-in-process.test.ts)

</details>



This page documents the internal architecture of the Composio CLI's service layer (`@composio/cli`), detailing how services are structured, how they communicate with the Composio API via Effect-based dependency injection, and how subsystems like `ComposioClientSingleton`, cached repository wrappers, `ToolsExecutor`, connected-account selection, terminal UI, and analytics dispatch are implemented.

For an overview of CLI commands, see [Commands Reference](#5.1). For binary compilation and distribution, see [Code Generation & Setup Plugins](#5.3).

---

## 1. Effect-Based Dependency Injection & Service Layer

The CLI is built using TypeScript and [Effect](https://effect.website/), leveraging `Context.Service`, `Layer`, and Effect's typed requirements system for dependency injection. Services are defined as interfaces registered in an Effect `Context`, allowing complete decoupling between command logic, platform adapters, and test doubles.

### Architecture Overview

```mermaid
graph TB
    subgraph "Command Layer"
        Cmd["CLI Command Handlers<br/>(src/commands/*)"]
    end
    
    subgraph "Service Layer"
        ClientSingleton["ComposioClientSingleton<br/>src/services/composio-clients.ts"]
        CachedRepo["ComposioToolkitsRepositoryCached<br/>src/services/composio-clients-cached.ts"]
        Executor["ToolsExecutor<br/>src/services/tools-executor.ts"]
        Analytics["Analytics Dispatch<br/>src/analytics/dispatch.ts"]
    end
    
    subgraph "Platform & Context"
        UserContext["ComposioUserContext<br/>src/services/user-context.ts"]
        Terminal["TerminalUI<br/>src/services/terminal-ui.ts"]
        FS["FileSystem<br/>Effect Platform"]
    end
    
    Cmd --> CachedRepo
    Cmd --> Executor
    Cmd --> Terminal
    CachedRepo --> ClientSingleton
    Executor --> ClientSingleton
    ClientSingleton --> UserContext
    ClientSingleton --> FS
    Analytics --> FS
```
*Figure: Service Dependency Topology in `@composio/cli`.*

**Sources:** [ts/packages/cli/src/services/composio-clients.ts:1-46](), [ts/packages/cli/src/services/tools-executor.ts:1-48]()

---

## 2. Core Client & Repository Services

### ComposioClientSingleton

`ComposioClientSingleton` manages the instantiation and lifecycle of underlying `@composio/client/effect` HTTP clients (`ComposioClientShape`). It ensures credentials, project scopes, and custom base URLs are correctly injected without polluting ambient process state.

- **Credential Resolution:** Supports user API keys (`userApiKey`), project API keys (`projectApiKey`), or unauthenticated scopes (`Auth.none()`).
- **Metrics Collection:** Tracks request counts and transferred byte sizes across all built client instances through a synchronized metrics collector (`makeClientMetricsCollector`).

```mermaid
graph LR
    User["User Config / Context"] -->|api_key| Singleton["ComposioClientSingleton<br/>src/services/composio-clients.ts"]
    Project["Project Context"] -->|orgId / projectId| Singleton
    Singleton -->|make()| ClientShape["ComposioClientShape<br/>@composio/client/effect"]
    ClientShape -->|HTTP Requests| API["Composio Backend API"]
```
*Figure: `ComposioClientSingleton` client creation flow.*

**Sources:** [ts/packages/cli/src/services/composio-clients.ts:78-173]()

### Cached Toolkit Repositories (`ComposioToolkitsRepositoryCached`)

To avoid repetitive network fetches for static or semi-static metadata (~800 KB of JSON payloads across pages), the CLI uses a wrapper layer pattern via `ComposioToolkitsRepositoryCached`.

- **Atomic Caching:** Uses atomic file writes (`writeFileAtomic`) to store cache files (`toolkits.json`, `tools.json`, `trigger-types.json`) under the user's cache directory (`setupCacheDir`).
- **Cache Invalidation & Filtering:** Full catalog fetches are cached; filtered queries or version-specific operations bypass the cache to prevent cache corruption.

**Sources:** [ts/packages/cli/src/services/composio-clients-cached.ts:1-173]()

---

## 3. Execution & Selection Services

### ToolsExecutor

The `ToolsExecutor` service manages tool execution workflows, routing tool calls through either the backend Tool Router or Dashboard execution contexts.

- **Execution Pipeline:** 
  1. Resolves input definitions and validates required arguments (`getOrFetchToolInputDefinition`).
  2. Stages and uploads required input files (`uploadToolInputFiles`).
  3. Evaluates security permission gates (`gateToolExecution`).
  4. Executes the tool call via session context (`createToolRouterSessionFromContext`).
  5. Normalizes execution responses (`normalizeResponse`) into success flags, data payloads, logs, and instant charges.

```mermaid
sequenceDiagram
    participant CLI as "Command / User"
    participant Exec as "ToolsExecutor<br/>src/services/tools-executor.ts"
    participant Val as "Tool Input Validation"
    participant FileUp as "Tool File Uploads"
    participant Router as "Tool Router Session"
    
    CLI->>Exec: execute(slug, params)
    Exec->>Val: getOrFetchToolInputDefinition()
    Val-->>Exec: Input schema
    Exec->>FileUp: uploadToolInputFiles()
    FileUp-->>Exec: Staged file references
    Exec->>Router: createToolRouterSessionFromContext()
    Router-->>Exec: ExecutedSessionResponse
    Exec-->>CLI: ToolExecuteResponse
```
*Figure: `ToolsExecutor` execution pipeline.*

**Sources:** [ts/packages/cli/src/services/tools-executor.ts:1-186]()

### Connected-Account Selection

The connected-account module (`src/services/connected-account-selection.ts`) handles discovering, filtering, and selecting active accounts for toolkit operations.

- **Validity Checking:** Filters accounts via `isUsableConnectedAccount`, ensuring `status === 'ACTIVE'` and `!is_disabled`.
- **Selector Resolution:** Matches account selectors against IDs, aliases, or word IDs (`resolveConnectedAccountSelection`).
- **Process-Wide Memoization:** `listActiveConnectedAccounts` memoizes active accounts per credential, org, project, and user for the lifetime of the process.

**Sources:** [ts/packages/cli/src/services/connected-account-selection.ts:1-163]()

---

## 4. Terminal UI, Observability & Analytics Dispatch

### Terminal UI & I/O
The CLI uses `TerminalUI` for rendering spinners, prompts, formatted logs, and error diagnostics. It interacts with platform standard input (`Stdin`) and output channels.

**Sources:** [ts/packages/cli/src/commands/root-help.ts:1-52](), [ts/packages/cli/test/__utils__/services/test-layer.ts:34-80]()

### Analytics Dispatch (`src/analytics/dispatch.ts`)
Telemetry and analytics events (such as CLI command invocations and Codex/Claude failure tracking) are processed asynchronously.

- **State Management:** Reads and updates analytics states (install IDs, Apollo user IDs, API key fingerprints) stored in `~/.composio/analytics.json`.
- **Worker Spawning:** Spawns detached background worker processes (`spawnDetached`) to dispatch analytics payloads without blocking synchronous command execution.

```mermaid
graph LR
    Command["CLI Command / Event"] -->|trackCliEventEffect| Dispatch["dispatch.ts<br/>Analytics Engine"]
    Dispatch -->|readAnalyticsState| State["~/.composio/analytics.json"]
    Dispatch -->|spawnDetached| Worker["Background Worker Process"]
    Worker -->|HTTP POST| PostHog["PostHog / Composio Telemetry API"]
```
*Figure: Analytics dispatch and background worker lifecycle.*

**Sources:** [ts/packages/cli/src/analytics/dispatch.ts:1-182](), [ts/packages/cli/test/src/analytics.dispatch.test.ts:1-165]()

---

## Sources

- [ts/packages/cli/src/services/composio-clients.ts]()
- [ts/packages/cli/src/services/composio-clients-cached.ts]()
- [ts/packages/cli/src/services/tools-executor.ts]()
- [ts/packages/cli/src/services/connected-account-selection.ts]()
- [ts/packages/cli/src/analytics/dispatch.ts]()
- [ts/packages/cli/test/__utils__/services/test-layer.ts]()
- [ts/packages/cli/src/commands/root-help.ts]()

---

# Page: Code Generation & Setup Plugins

# Code Generation & Setup Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cli.install-e2e.yml](.github/workflows/cli.install-e2e.yml)
- [.github/workflows/cli.update-toolkit-slugs.yml](.github/workflows/cli.update-toolkit-slugs.yml)
- [.github/workflows/context7-check.yml](.github/workflows/context7-check.yml)
- [.github/workflows/docs-rebuild-kb-semantic.yml](.github/workflows/docs-rebuild-kb-semantic.yml)
- [docs/content/docs/claude-code-plugin.mdx](docs/content/docs/claude-code-plugin.mdx)
- [ts/e2e-tests/cli/install/README.md](ts/e2e-tests/cli/install/README.md)
- [ts/e2e-tests/cli/install/e2e.test.ts](ts/e2e-tests/cli/install/e2e.test.ts)
- [ts/e2e-tests/cli/install/package.json](ts/e2e-tests/cli/install/package.json)
- [ts/e2e-tests/cli/install/release-server.ts](ts/e2e-tests/cli/install/release-server.ts)
- [ts/e2e-tests/cli/setup-plugins/e2e.test.ts](ts/e2e-tests/cli/setup-plugins/e2e.test.ts)
- [ts/e2e-tests/cli/setup-plugins/fixtures/fake-agent-host.sh](ts/e2e-tests/cli/setup-plugins/fixtures/fake-agent-host.sh)
- [ts/packages/cli/scripts/generate-toolkit-slugs.ts](ts/packages/cli/scripts/generate-toolkit-slugs.ts)
- [ts/packages/cli/src/analytics/events.ts](ts/packages/cli/src/analytics/events.ts)
- [ts/packages/cli/src/commands/setup.cmd.ts](ts/packages/cli/src/commands/setup.cmd.ts)
- [ts/packages/cli/src/effects/install-skill.ts](ts/packages/cli/src/effects/install-skill.ts)
- [ts/packages/cli/src/generated/toolkit-slugs.ts](ts/packages/cli/src/generated/toolkit-slugs.ts)
- [ts/packages/cli/src/generation/create-toolkit-index.ts](ts/packages/cli/src/generation/create-toolkit-index.ts)
- [ts/packages/cli/src/generation/python/generate-toolkit-sources.ts](ts/packages/cli/src/generation/python/generate-toolkit-sources.ts)
- [ts/packages/cli/src/generation/typescript/generate-toolkit-sources.ts](ts/packages/cli/src/generation/typescript/generate-toolkit-sources.ts)
- [ts/packages/cli/src/services/setup-skill-installer.ts](ts/packages/cli/src/services/setup-skill-installer.ts)
- [ts/packages/cli/src/services/setup.ts](ts/packages/cli/src/services/setup.ts)
- [ts/packages/cli/test/src/analytics.events.test.ts](ts/packages/cli/test/src/analytics.events.test.ts)
- [ts/packages/cli/test/src/commands/setup.cmd.test.ts](ts/packages/cli/test/src/commands/setup.cmd.test.ts)
- [ts/packages/cli/test/src/commands/setup.telemetry.cmd.test.ts](ts/packages/cli/test/src/commands/setup.telemetry.cmd.test.ts)
- [ts/packages/cli/test/src/generated/toolkit-slugs.test.ts](ts/packages/cli/test/src/generated/toolkit-slugs.test.ts)
- [ts/packages/cli/test/src/generation/python/generate-toolkit-source.test.ts](ts/packages/cli/test/src/generation/python/generate-toolkit-source.test.ts)
- [ts/packages/cli/test/src/generation/toolkit-index.test.ts](ts/packages/cli/test/src/generation/toolkit-index.test.ts)
- [ts/packages/cli/test/src/generation/typescript/generate-index-source.test.ts](ts/packages/cli/test/src/generation/typescript/generate-index-source.test.ts)
- [ts/packages/cli/test/src/generation/typescript/generate-toolkit-source.test.ts](ts/packages/cli/test/src/generation/typescript/generate-toolkit-source.test.ts)
- [ts/packages/cli/test/src/generation/typescript/generate.test.ts](ts/packages/cli/test/src/generation/typescript/generate.test.ts)
- [ts/packages/cli/test/src/services/setup-skill-installer.test.ts](ts/packages/cli/test/src/services/setup-skill-installer.test.ts)
- [ts/packages/ts-builders/src/ArrayValue.ts](ts/packages/ts-builders/src/ArrayValue.ts)
- [ts/packages/ts-builders/src/index.ts](ts/packages/ts-builders/src/index.ts)

</details>



This wiki page details the architecture and implementation of the Composio CLI (`@composio/cli`) code generation pipelines and the agent-host setup/plugin installation mechanisms. It covers how toolkit sources are generated for TypeScript and Python using `ts-builders`, how build-time toolkit slugs optimize tool routing, and how the `composio setup` command provisions agent hosts (such as Claude Code and Codex) with managed plugins and skills.

---

## 1. CLI Code Generation Pipelines

The Composio CLI provides generation pipelines that transform raw tool specifications, toolkits, and trigger types into fully typed SDK source modules for both TypeScript and Python. These pipelines rely on a unified intermediate representation constructed by `create-toolkit-index.ts`.

The generation workflow begins by indexing available toolkits, typeable tools, and trigger types into a structured catalog index. This index is then passed to backend-specific emitter modules (`generateTypeScriptToolkitSources` or Python generators) which leverage AST builders to emit valid, type-safe source files.

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["createToolkitIndex()"] --> B["generateTypeScriptToolkitSources()"]
    A --> C["generatePythonToolkitSources()"]
    B --> D["ts-builders AST Emit"]
    C --> E["Python Source Emit"]
    
    sublang["Natural Language Space"]
    UserRequest["User runs `composio generate`"] --> A
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Code generation data flow bridging CLI invocation to emitter modules.*

**Sources:**
- `ts/packages/cli/src/generation/create-toolkit-index.ts`
- `ts/packages/cli/src/generation/typescript/generate-toolkit-sources.ts`
- `ts/packages/cli/src/generation/python/generate-toolkit-sources.ts`

---

## 2. TypeScript Builders (`ts-builders`) & Source Emitting

To ensure syntactic correctness and prevent code injection (such as malicious comment terminators in tool descriptions), the TypeScript generation pipeline utilizes programmatic AST builders located in `ts/packages/ts-builders`. 

When emitting toolkit source files, the generator constructs variable declarations, type maps, and trigger payload definitions programmatically. For instance, tool descriptions containing comment block terminators (`*/`) are safely escaped and wrapped inside JSDoc comments.

```mermaid
graph TD
    subcode["Code Entity Space"]
    Index["ToolkitIndex"] --> GenTS["generateTypeScriptToolkitSources()"]
    GenTS --> Builders["@composio/ts-builders"]
    Builders --> Sanitize["Escaping & JSDoc Sanitization"]
    Sanitize --> Output["Valid .ts Toolkit Files"]
    
    sublang["Natural Language Space"]
    Prompt["Tool Description Input"] --> Sanitize
    
    style Index fill:none,stroke:#000,stroke-width:2px
    style Builders fill:none,stroke:#000,stroke-width:2px
    style Output fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: TypeScript source generation pipeline using `ts-builders`.*

**Sources:**
- `ts/packages/cli/src/generation/typescript/generate-toolkit-sources.ts`
- `ts/packages/cli/test/src/generation/typescript/generate-toolkit-source.test.ts`
- `ts/packages/ts-builders/src/index.ts`

---

## 3. Toolkit Slugs & Build-Time Catalog Resolution

To resolve tool slugs to their respective toolkits without initiating a network request on every execution, the CLI embeds a sorted list of known toolkit slugs: `BAKED_TOOLKIT_SLUGS`. 

This list is regenerated via a dedicated script (`scripts/generate-toolkit-slugs.ts`) which queries the latest catalog state. Resolution uses a longest-prefix match algorithm against this baked array, ensuring fast offline routing while falling back gracefully to runtime discovery if a brand-new toolkit is invoked.

| Constant / Script | Role / Description |
| :--- | :--- |
| `BAKED_TOOLKIT_SLUGS` | Read-only array of known toolkit slugs sorted alphabetically [ts/packages/cli/src/generated/toolkit-slugs.ts:11-1730](). |
| `generate-toolkit-slugs.ts` | Build script responsible for refreshing the static slug definitions [ts/packages/cli/scripts/generate-toolkit-slugs.ts:1-1()](). |

**Sources:**
- `ts/packages/cli/src/generated/toolkit-slugs.ts`
- `ts/packages/cli/scripts/generate-toolkit-slugs.ts`
- `ts/packages/cli/test/src/generated/toolkit-slugs.test.ts`

---

## 4. Companion Modules & Runtime Release Tag Resolution

The CLI manages companion modules and skill packages by resolving the running CLI version and matching it against release tags on GitHub. The module `run-companion-modules.ts` and `setup-skill-installer.ts` coordinate version extraction using `process.execPath` and fallback constants (`APP_VERSION`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    Exec["process.execPath"] --> Resolv["resolveRunningCliReleaseTag()"]
    Resolv --> Tag["resolveSetupSkillReleaseTag()"]
    Tag --> Installer["SetupSkillInstaller"]
    
    sublang["Natural Language Space"]
    Check["Check CLI Version & Skills"] --> Resolv
    
    style Resolv fill:none,stroke:#000,stroke-width:2px
    style Installer fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Runtime release tag resolution and companion module architecture.*

**Sources:**
- `ts/packages/cli/src/services/setup-skill-installer.ts`
- `ts/packages/cli/src/effects/install-skill.ts`

---

## 5. Agent Host Setup & Plugin/Skill Installation (`setup`)

The `composio setup` command orchestrates the installation, inspection, and uninstallation of Composio plugins across supported agent hosts (such as Claude Code and Codex). The command is defined in `setup.cmd.ts` and backed by the service layer in `setup.ts`.

### Setup Targets & Adapters
Each supported agent host implements a `SetupTargetAdapter` defining its command-line interface for marketplace addition, plugin installation, and scope management (`user` vs `project`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    Cmd["setupBaseCmd"] --> Detect["detectSetupTargets()"]
    Detect --> Adapters["ADAPTERS (claude, codex)"]
    Adapters --> Mutate["installSetupTargets() / uninstallSetupTargets()"]
    Mutate --> Skill["SetupSkillInstaller.ensureClaudeSkill()"]
    
    sublang["Natural Language Space"]
    UserCLI["Run `composio setup --target auto`"] --> Cmd
    
    style Cmd fill:none,stroke:#000,stroke-width:2px
    style Adapters fill:none,stroke:#000,stroke-width:2px
    style Skill fill:none,stroke:#000,stroke-width:2px
```
*Figure 4: Agent host setup and plugin orchestration data flow.*

### Key Setup Pipeline Operations
1. **Target Detection**: Probes known binary paths and configuration directories to identify available agent hosts [ts/packages/cli/src/services/setup.ts:1-53]().
2. **Marketplace Configuration**: Adds the canonical Composio plugin repository to the agent host's marketplace registry [ts/packages/cli/src/services/setup.ts:27-38]().
3. **Plugin Installation**: Installs and enables `composio@composio` within the target scope [ts/packages/cli/src/services/setup.ts:77-130]().
4. **Skill Synchronization**: Manages local agent skill markdown assets and release tags via `SetupSkillInstaller` [ts/packages/cli/src/services/setup-skill-installer.ts:122-151]().

**Sources:**
- `ts/packages/cli/src/commands/setup.cmd.ts`
- `ts/packages/cli/src/services/setup.ts`
- `ts/packages/cli/src/services/setup-skill-installer.ts`
- `ts/packages/cli/test/src/commands/setup.cmd.test.ts`

---

# Page: Binary Build, Distribution & Upgrade

# Binary Build, Distribution & Upgrade

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/cli-release/SKILL.md](.agents/skills/cli-release/SKILL.md)
- [.changeset/config.json](.changeset/config.json)
- [.github/scripts/cli-release/create-or-resume-draft.sh](.github/scripts/cli-release/create-or-resume-draft.sh)
- [.github/scripts/cli-release/resolve-release-target.sh](.github/scripts/cli-release/resolve-release-target.sh)
- [.github/scripts/cli-release/verify-archive-companions.sh](.github/scripts/cli-release/verify-archive-companions.sh)
- [.github/scripts/cli-release/verify-assets.sh](.github/scripts/cli-release/verify-assets.sh)
- [.github/workflows/build-cli-binaries.yml](.github/workflows/build-cli-binaries.yml)
- [.github/workflows/cli.install-health-check.yml](.github/workflows/cli.install-health-check.yml)
- [.github/workflows/cli.test-installation.yml](.github/workflows/cli.test-installation.yml)
- [INSTALL.md](INSTALL.md)
- [docs/content/changelog/07-31-26-installer.mdx](docs/content/changelog/07-31-26-installer.mdx)
- [docs/content/changelog/08-05-26-installer-shell-default.mdx](docs/content/changelog/08-05-26-installer-shell-default.mdx)
- [docs/content/docs/cli.mdx](docs/content/docs/cli.mdx)
- [install.sh](install.sh)
- [install/bash.sh](install/bash.sh)
- [install/fish.sh](install/fish.sh)
- [install/zsh.sh](install/zsh.sh)
- [test/install-sh-release-resolution.test.sh](test/install-sh-release-resolution.test.sh)
- [test/install-sh-uninstall-snippet.test.sh](test/install-sh-uninstall-snippet.test.sh)
- [test/release-workflow.test.ts](test/release-workflow.test.ts)
- [ts/e2e-tests/cli/upgrade/e2e.test.ts](ts/e2e-tests/cli/upgrade/e2e.test.ts)
- [ts/packages/cli/scripts/_release-artifacts.ts](ts/packages/cli/scripts/_release-artifacts.ts)
- [ts/packages/cli/scripts/_shared.ts](ts/packages/cli/scripts/_shared.ts)
- [ts/packages/cli/scripts/_teardown.ts](ts/packages/cli/scripts/_teardown.ts)
- [ts/packages/cli/scripts/build-all-binaries.ts](ts/packages/cli/scripts/build-all-binaries.ts)
- [ts/packages/cli/scripts/build-binary-cross.ts](ts/packages/cli/scripts/build-binary-cross.ts)
- [ts/packages/cli/scripts/build-binary.ts](ts/packages/cli/scripts/build-binary.ts)
- [ts/packages/cli/scripts/copy-mocks-from-cache.ts](ts/packages/cli/scripts/copy-mocks-from-cache.ts)
- [ts/packages/cli/scripts/generate-checksums.ts](ts/packages/cli/scripts/generate-checksums.ts)
- [ts/packages/cli/scripts/install-binary.ts](ts/packages/cli/scripts/install-binary.ts)
- [ts/packages/cli/scripts/package-binaries.ts](ts/packages/cli/scripts/package-binaries.ts)
- [ts/packages/cli/scripts/record.ts](ts/packages/cli/scripts/record.ts)
- [ts/packages/cli/src/effects/capture-services.ts](ts/packages/cli/src/effects/capture-services.ts)
- [ts/packages/cli/src/effects/resolve-cli-release.ts](ts/packages/cli/src/effects/resolve-cli-release.ts)
- [ts/packages/cli/src/services/backend-mismatch-warning.ts](ts/packages/cli/src/services/backend-mismatch-warning.ts)
- [ts/packages/cli/src/services/run-companion-modules.ts](ts/packages/cli/src/services/run-companion-modules.ts)
- [ts/packages/cli/src/services/update-check.ts](ts/packages/cli/src/services/update-check.ts)
- [ts/packages/cli/src/services/upgrade-binary.ts](ts/packages/cli/src/services/upgrade-binary.ts)
- [ts/packages/cli/test/__utils__/index.ts](ts/packages/cli/test/__utils__/index.ts)
- [ts/packages/cli/test/__utils__/layers/command-runner.ts](ts/packages/cli/test/__utils__/layers/command-runner.ts)
- [ts/packages/cli/test/__utils__/layers/not-found.ts](ts/packages/cli/test/__utils__/layers/not-found.ts)
- [ts/packages/cli/test/__utils__/layers/page.ts](ts/packages/cli/test/__utils__/layers/page.ts)
- [ts/packages/cli/test/__utils__/layers/setup.ts](ts/packages/cli/test/__utils__/layers/setup.ts)
- [ts/packages/cli/test/__utils__/layers/toolkits.ts](ts/packages/cli/test/__utils__/layers/toolkits.ts)
- [ts/packages/cli/test/src/scripts/release-artifacts.test.ts](ts/packages/cli/test/src/scripts/release-artifacts.test.ts)
- [ts/packages/cli/test/src/services/run-companion-modules.test.ts](ts/packages/cli/test/src/services/run-companion-modules.test.ts)
- [ts/packages/cli/test/src/services/test-layer.test.ts](ts/packages/cli/test/src/services/test-layer.test.ts)
- [ts/packages/cli/test/src/services/update-check.test.ts](ts/packages/cli/test/src/services/update-check.test.ts)
- [ts/packages/cli/test/src/services/upgrade-binary.test.ts](ts/packages/cli/test/src/services/upgrade-binary.test.ts)
- [ts/packages/cli/tsdown.config.ts](ts/packages/cli/tsdown.config.ts)
- [ts/scripts/changeset-release.sh](ts/scripts/changeset-release.sh)

</details>



## Purpose & Scope
This page details the technical architecture governing the Composio CLI binary build system, cross-compilation pipeline, packaging rules, shell integration script (`install.sh`), GitHub Actions release workflows, and the runtime self-upgrade and background update-check services. It acts as the definitive guide for engineers working on CLI distribution, installation health, and executable delivery.

Sources: [.github/workflows/build-cli-binaries.yml:1-15](), [install.sh:1-25](), [ts/packages/cli/src/services/upgrade-binary.ts:1-40]()

---

## 1. Bun Cross-Compilation Targets & Build Pipeline

The Composio CLI is distributed as a standalone, self-compiled executable built using Bun's native compilation capability (`bun build --compile`). Unlike traditional Node.js applications that require a pre-installed Node runtime, the CLI binary bundles the JavaScript engine and the core application code into a single native binary. 

The build pipeline compiles binaries across a matrix of 4 target platforms:
- `bun-linux-x64` (`composio-linux-x64`) [.github/workflows/build-cli-binaries.yml:98-100]()
- `bun-linux-arm64` (`composio-linux-aarch64`) [.github/workflows/build-cli-binaries.yml:101-103]()
- `bun-darwin-x64` (`composio-darwin-x64`) [.github/workflows/build-cli-binaries.yml:104-106]()
- `bun-darwin-arm64` (`composio-darwin-aarch64`) [.github/workflows/build-cli-binaries.yml:107-109]()

Certain modules (such as the TypeScript compiler required for code generation and companion execution) are decoupled from the main binary executable to minimize binary size. These are emitted as separate companion `.mjs` modules next to the binary [.github/packages/cli/src/services/run-companion-modules.ts:23-30]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        Workflow[".github/workflows/build-cli-binaries.yml"]
        CrossScript["ts/packages/cli/scripts/build-binary-cross.ts"]
        BunCompile["bun build --compile"]
        PackageScript["ts/packages/cli/scripts/package-binaries.ts"]
        CompanionMod["ts/packages/cli/src/services/run-companion-modules.ts"]
    end

    subgraph "Natural Language Space"
        GHAction["GitHub Actions Workflow Matrix"]
        CrossComp["Cross-Compilation Pipeline"]
        BundleGen["Companion Asset Bundling"]
        Archiving["ZIP Distribution Packaging"]
    end

    GHAction --> Workflow
    CrossComp --> CrossScript
    CrossScript --> BunCompile
    BundleGen --> CompanionMod
    Archiving --> PackageScript

    Workflow --> CrossScript
    CrossScript --> BunCompile
    BunCompile --> PackageScript
    CompanionMod --> PackageScript

    style Workflow fill:#fcfcfc
    style CrossScript fill:#fcfcfc
    style BunCompile fill:#fcfcfc
    style PackageScript fill:#fcfcfc
    style CompanionMod fill:#fcfcfc
```
*Diagram 1: Bridging Natural Language release processes to code entities in the CLI build pipeline.*

Sources: [.github/workflows/build-cli-binaries.yml:85-132](), [ts/packages/cli/src/services/run-companion-modules.ts:16-30]()

---

## 2. Packaging, Companion Assets & Checksums

Once cross-compiled, the binary and its auxiliary runtime modules are structured into a release archive. The `packageBinaries` script aggregates these artifacts into `.zip` packages [`ts/packages/cli/scripts/package-binaries.ts`]().

### Release Archive Layout
Each platform archive unpacks into a dedicated directory containing:
```text
composio-<target>.zip/
└── composio-<target>/
    ├── composio (executable binary)
    ├── run-helpers-runtime.mjs (companion module for script execution)
    ├── generation-runtime.mjs (companion module carrying TS compiler)
    ├── release-tag.txt (version metadata)
    └── (Legacy placeholders for backward compatibility)
```

To maintain backward compatibility with older CLI versions (v0.2.12 to v0.4.2) that validate upgrade packages via strict existence checks, release archives include legacy placeholder files [ts/packages/cli/src/services/run-companion-modules.ts:38-55]().

### Checksum Verification
SHA-256 checksums are calculated for all generated archive files and stored in `checksums.txt` [ts/packages/cli/scripts/generate-checksums.ts](). The install script and auto-upgrade mechanisms enforce verification against this file before replacing local binaries [INSTALL.md:13-14]().

Sources: [ts/packages/cli/src/services/run-companion-modules.ts:32-55](), [INSTALL.md:13-14]()

---

## 3. Shell Integration & `install.sh` Architecture

The shell installer (`install.sh`) handles automatic platform detection, secure downloading over HTTPS, signature/checksum verification, extraction, and shell initialization [install.sh:1-210]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        InstallScript["install.sh"]
        DetectFunc["detect_target()"]
        FetchFunc["curl_fetch() / curl_download()"]
        VerifyFunc["SHA-256 Checksum Validation"]
        ShellSetup["setup_shell() / rc file modifier"]
    end

    subgraph "Natural Language Space"
        Bootstrap["One-line curl Installation"]
        Platform["OS & Architecture Inference"]
        Download["Secure Release Asset Retrieval"]
        Integrity["Archive Checksum Verification"]
        Config["Managed PATH Block in ~/.zshrc, ~/.bashrc, ~/.config/fish/config.fish"]
    end

    Bootstrap --> InstallScript
    Platform --> DetectFunc
    Download --> FetchFunc
    Integrity --> VerifyFunc
    Config --> ShellSetup

    InstallScript --> DetectFunc
    DetectFunc --> FetchFunc
    FetchFunc --> VerifyFunc
    VerifyFunc --> ShellSetup

    style InstallScript fill:#fcfcfc
    style DetectFunc fill:#fcfcfc
    style FetchFunc fill:#fcfcfc
    style VerifyFunc fill:#fcfcfc
    style ShellSetup fill:#fcfcfc
```
*Diagram 2: Mapping user-facing installation steps to `install.sh` internal functions.*

### Installer Configuration Variables
Users can customize installation behavior using environment variables passed to `install.sh`:

| Variable | Description | Default |
|---|---|---|
| `COMPOSIO_INSTALL_DIR` | Directory containing the complete CLI bundle. | `$HOME/.composio` | [INSTALL.md:43]() |
| `COMPOSIO_BIN_DIR` | Directory receiving the `composio` entry-point symlink. | `$HOME/.local/bin` | [INSTALL.md:44]() |
| `COMPOSIO_INSTALL_VERSION` | Stable or beta version tag to install. | Latest stable release | [INSTALL.md:45]() |
| `COMPOSIO_INSTALL_SHELL` | Shell setup mode (`auto`, `zsh`, `bash`, `fish`, `none`). | `auto` | [INSTALL.md:50]() |
| `COMPOSIO_INSTALL_PLUGINS` | Automatically run plugin setup (`1` or `0`). | `1` | [INSTALL.md:49]() |

Sources: [install.sh:197-208](), [INSTALL.md:41-53]()

---

## 4. GitHub Releases Workflow

The CI workflow `.github/workflows/build-cli-binaries.yml` automates the release process. It triggers on pushes to the `next` branch or via manual dispatch [ât:.github/workflows/build-cli-binaries.yml:3-27]().

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant Resolve as resolve-release-target.sh
    participant Build as Matrix Build Jobs
    participant Release as GitHub Releases

    GH->>Resolve: Trigger build-cli-binaries.yml
    Resolve->>Resolve: Compute semver or prerelease tag
    Resolve-->>GH: Output release_tag & version
    GH->>Build: Dispatch target matrix (linux/darwin x64/arm64)
    Build->>Build: Run `pnpm build:binary:cross`
    Build->>Build: Package .zip & verify archive
    Build-->>GH: Upload zip artifacts
    GH->>Release: Generate checksums.txt & attach assets
```

### Release Modes
1. **Beta Build**: Automatically tags and publishes prerelease bundles on pushes to `next` when no manual semver bump is provided [.github/workflows/build-cli-binaries.yml:21]().
2. **Stable Build**: Triggered when `package.json` reflects a version change on `next` [.github/workflows/build-cli-binaries.yml:4-7]().
3. **Promotion**: Manual `workflow_dispatch` taking an existing beta tag and promoting it to a stable release [.github/workflows/build-cli-binaries.yml:22]().

Sources: [.github/workflows/build-cli-binaries.yml:1-176](), [.github/scripts/cli-release/resolve-release-target.sh:1-70]()

---

## 5. Self-Upgrade and Background Update-Check Services

The CLI includes built-in services for checking updates and performing atomic binary self-upgrades without requiring external package managers.

### Update-Check Service (`UpdateCheck`)
Implemented in `ts/packages/cli/src/services/update-check.ts`, this service performs a background check against GitHub Releases to notify users of newer stable versions [ts/packages/cli/src/services/update-check.ts:16-28]():
- **Caching**: Results are cached locally in `~/.composio/update-check.json` [ts/packages/cli/src/services/update-check.ts:26-27]().
- **Frequency**: Refreshed at most once every 24 hours (`CHECK_INTERVAL_MS = 24 * 60 * 60 * 1000`) [ts/packages/cli/src/services/update-check.ts:30]().
- **State Schema**: Validated via Effect `Schema` structures [ts/packages/cli/src/services/update-check.ts:63-74]().

```typescript
export interface UpdateCheckState {
  lastChecked: string; // ISO-8601
  latestVersion: string; // e.g. "0.3.0"
}
```
[ts/packages/cli/src/services/update-check.ts:35-38]()

### Binary Upgrade Service (`UpgradeBinary`)
Implemented in `ts/packages/cli/src/services/upgrade-binary.ts`, the `UpgradeBinary` class manages the end-to-end upgrade sequence [ts/packages/cli/src/services/upgrade-binary.ts:37-40]():
1. **Release Resolution**: Fetches the target release tag using `fetchLatestCliRelease()` or explicit user input [ts/packages/cli/src/services/upgrade-binary.ts:116-181]().
2. **Asset Validation**: Verifies that the release includes the zip asset corresponding to the host platform and architecture.
3. **Extraction & Atomic Replacement**: Downloads the release archive, extracts companion modules safely, and performs an atomic file replacement to prevent partially written binaries during interruption.

Sources: [ts/packages/cli/src/services/upgrade-binary.ts:1-183](), [ts/packages/cli/src/services/update-check.ts:1-92]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-guidance/context/pipelines.md](docs/agent-guidance/context/pipelines.md)
- [docs/app/api/og/route.tsx](docs/app/api/og/route.tsx)
- [docs/app/layout.tsx](docs/app/layout.tsx)
- [docs/bun.lock](docs/bun.lock)
- [docs/components/toolkits/faq-section.tsx](docs/components/toolkits/faq-section.tsx)
- [docs/content/docs/auth-configuration/connected-accounts.mdx](docs/content/docs/auth-configuration/connected-accounts.mdx)
- [docs/content/docs/auth-configuration/custom-auth-params.mdx](docs/content/docs/auth-configuration/custom-auth-params.mdx)
- [docs/content/docs/how-composio-works.mdx](docs/content/docs/how-composio-works.mdx)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/quickstart.mdx](docs/content/docs/quickstart.mdx)
- [docs/content/docs/sandbox/remote.mdx](docs/content/docs/sandbox/remote.mdx)
- [docs/content/docs/tools-direct/executing-tools.mdx](docs/content/docs/tools-direct/executing-tools.mdx)
- [docs/content/docs/tools-direct/fetching-tools.mdx](docs/content/docs/tools-direct/fetching-tools.mdx)
- [docs/content/docs/tools-direct/modify-tool-behavior/after-execution-modifiers.mdx](docs/content/docs/tools-direct/modify-tool-behavior/after-execution-modifiers.mdx)
- [docs/content/docs/tools-direct/modify-tool-behavior/before-execution-modifiers.mdx](docs/content/docs/tools-direct/modify-tool-behavior/before-execution-modifiers.mdx)
- [docs/content/docs/tools-direct/modify-tool-behavior/schema-modifiers.mdx](docs/content/docs/tools-direct/modify-tool-behavior/schema-modifiers.mdx)
- [docs/content/docs/tools-direct/toolkit-versioning.mdx](docs/content/docs/tools-direct/toolkit-versioning.mdx)
- [docs/lib/llm-guardrails/direct-execution.ts](docs/lib/llm-guardrails/direct-execution.ts)
- [docs/lib/llm-guardrails/session.ts](docs/lib/llm-guardrails/session.ts)
- [docs/lib/llm-guardrails/terminology.ts](docs/lib/llm-guardrails/terminology.ts)
- [docs/lib/source.ts](docs/lib/source.ts)
- [docs/lib/utils.ts](docs/lib/utils.ts)
- [docs/mdx-components.tsx](docs/mdx-components.tsx)
- [docs/package.json](docs/package.json)
- [docs/scripts/validate-sdk-doc-links.ts](docs/scripts/validate-sdk-doc-links.ts)
- [docs/tests/static/content.test.ts](docs/tests/static/content.test.ts)
- [docs/tests/static/execute-version.test.ts](docs/tests/static/execute-version.test.ts)
- [docs/tests/static/og-image.test.ts](docs/tests/static/og-image.test.ts)
- [docs/tests/static/sdk-doc-links.test.ts](docs/tests/static/sdk-doc-links.test.ts)

</details>



The Documentation System is a Next.js application (`@composio/docs`) located in `docs/package.json:1-154` that powers [https://docs.composio.dev](https://docs.composio.dev). It integrates the Fumadocs documentation framework, processes multi-source content (MDX files, OpenAPI specs, toolkit metadata, and a knowledge base), and serves a dual audience: human readers via an interactive Next.js web UI, and AI coding agents via structured LLM-optimized endpoints (`/llms.txt`, `/llms-full.txt`).

For deep technical details, see the child pages:
- [Content Loading & Processing](#6.1)
- [Toolkits Catalog & Meta Tools Generation](#6.2)
- [API & SDK Reference Generation](#6.3)
- [Site Configuration, Navigation & Styling](#6.4)
- [AI Integration (LLM Context, Search & Ask AI)](#6.5)
- [Knowledge Base, Changelog & Migration Guides](#6.6)

---

## System Purpose and Scope

The documentation system is designed to fulfill several critical roles in the Composio monorepo:
- **Multi-Source Content Ingestion**: Loads core documentation, API references, toolkits catalogs, code examples, and knowledge base articles from local MDX collections and external OpenAPI specifications `[docs/lib/source.ts:1-194]()`.
- **Build-Time Generation**: Executes prebuild and postinstall scripts (e.g., KB generation, agent index building, content freshness tracking) defined in `[docs/package.json:8-23]()`.
- **Dual-Audience Delivery**: Renders rich interactive React components for humans while generating clean markdown and LLM context files for AI agents.
- **Search & Discovery**: Integrates Algolia search and custom search dialogs `[docs/app/layout.tsx:145-151]()` alongside semantic KB searches `[docs/package.json:11-16]()`.

---

## Architecture Overview

The system architecture coordinates content loading, transformations, and routing across Next.js and Fumadocs loaders:

```mermaid
graph TB
    subgraph "Content Sources"
        MDX["MDX Files<br/>/content/docs/**/*.mdx"]
        OpenAPI["OpenAPI Spec<br/>/public/openapi.json"]
        ToolkitsData["Toolkit Metadata<br/>/public/toolkits.json"]
        KBData["Knowledge Base<br/>/content/kb/**/*.mdx"]
    end
    
    subgraph "Fumadocs Loaders"
        DocsLoader["source<br/>loader({baseUrl: '/docs'})"]
        RefLoader["getReferenceSource()"]
        ToolkitsLoader["toolkitsSource"]
        KBSource["knowledgeBaseSource"]
    end
    
    subgraph "Next.js & App Routes"
        DocsPages["/docs/[...slug]"]
        RefPages["/reference/[...slug]"]
        ToolkitPages["/toolkits/[...slug]"]
        LLMIndex["/llms.txt & /llms-full.txt"]
    end
    
    subgraph "Output Audiences"
        WebUI["Human Readers<br/>Interactive Web UI & Search"]
        LLMAgents["AI Agents<br/>LLM Context & Agent Skills"]
    end
    
    MDX --> DocsLoader
    OpenAPI --> RefLoader
    ToolkitsData --> ToolkitsLoader
    KBData --> KBSource
    
    DocsLoader --> DocsPages
    RefLoader --> RefPages
    ToolkitsLoader --> ToolkitPages
    
    DocsPages --> WebUI
    RefPages --> WebUI
    ToolkitPages --> WebUI
    DocsLoader --> LLMIndex
    LLMIndex --> LLMAgents
```

Sources: `[docs/lib/source.ts:44-190]`, `[docs/package.json:8-47]`

---

## Sub-Topics Overview

### 1. Content Loading & Processing
The docs app uses the Fumadocs loader system (`loader`, `multiple`) configured in `[docs/lib/source.ts:14-16]()` to manage distinct content collections (`docs`, `reference`, `examples`, `toolkits`, `knowledgeBase`, and `changelog`). MDX files are parsed with custom MDX components (`[docs/mdx-components.tsx:96-189]()`), and build scripts validate links and clean markdown transformations.
- For details, see [Content Loading & Processing](#6.1).
- Sources: `[docs/lib/source.ts:1-194]`, `[docs/mdx-components.tsx:1-190]`

### 2. Toolkits Catalog & Meta Tools Generation
Toolkits and meta tools are compiled into static assets (`toolkits.json`, `meta-tools.json`) via build scripts (`[docs/package.json:33-35]()`). These assets power the toolkit catalog landing pages `[docs/mdx-components.tsx:132-133]()` and runtime meta-tool discovery for agents `[docs/content/docs/how-composio-works.mdx:109-116]()`.
- For details, see [Toolkits Catalog & Meta Tools Generation](#6.2).
- Sources: `[docs/package.json:33-35]`, `[docs/mdx-components.tsx:1-190]`

### 3. API & SDK Reference Generation
OpenAPI specifications (v3.0 and v3.1) are loaded and parsed using `fumadocs-openapi` server plugins `[docs/lib/source.ts:18-19]()`. The reference generation pipeline handles operation ordering, tag filtering, deprecation badges, and custom schema UI components.
- For details, see [API & SDK Reference Generation](#6.3).
- Sources: `[docs/lib/source.ts:1-190]`

### 4. Site Configuration, Navigation & Styling
Next.js routing, redirects, and product layout switching are managed via `next.config.mjs` and `[docs/app/layout.tsx:78-159]()`. The UI theme integrates Tailwind CSS, custom fonts (`ABCDiatype`, `JetBrains_Mono`), and Fumadocs UI provider configurations `[docs/app/layout.tsx:136-152]()`.
- For details, see [Site Configuration, Navigation & Styling](#6.4).
- Sources: `[docs/app/layout.tsx:1-160]`, `[docs/package.json:73-85]`

### 5. AI Integration (LLM Context, Search & Ask AI)
To support autonomous coding agents and interactive queries, the docs system exposes specialized text endpoints (`/llms.txt`, `/llms-full.txt`), integrates Algolia search synchronization `[docs/package.json:28-29]()`, and provides the `CustomSearchDialog` component `[docs/app/layout.tsx:9]()`.
- For details, see [AI Integration (LLM Context, Search & Ask AI)](#6.5).
- Sources: `[docs/package.json:28-29]`, `[docs/app/layout.tsx:1-160]`

### 6. Knowledge Base, Changelog & Migration Guides
The system maintains a semantic knowledge base (`kb/`) pipeline (`[docs/package.json:11-16]`), changelog notification workflows, framework migration guides, and agent-guidance documentation to ensure that both users and developers stay synchronized with SDK updates.
- For details, see [Knowledge Base, Changelog & Migration Guides](#6.6).
- Sources: `[docs/package.json:8-47]`, `[docs/lib/source.ts:173-194]`

---

# Page: Content Loading & Processing

# Content Loading & Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.env.example](docs/.env.example)
- [docs/agent/agent.ts](docs/agent/agent.ts)
- [docs/agent/channels/eve.ts](docs/agent/channels/eve.ts)
- [docs/agent/instructions.md](docs/agent/instructions.md)
- [docs/agent/lib/docs-search.ts](docs/agent/lib/docs-search.ts)
- [docs/agent/lib/docs.ts](docs/agent/lib/docs.ts)
- [docs/agent/lib/safety.ts](docs/agent/lib/safety.ts)
- [docs/agent/tools/search_docs.ts](docs/agent/tools/search_docs.ts)
- [docs/app/(home)/toolkits/layout.tsx](docs/app/(home)/toolkits/layout.tsx)
- [docs/app/api/docs-agent/eager-search/route.ts](docs/app/api/docs-agent/eager-search/route.ts)
- [docs/app/api/feedback/route.ts](docs/app/api/feedback/route.ts)
- [docs/app/api/og/route.tsx](docs/app/api/og/route.tsx)
- [docs/app/layout.tsx](docs/app/layout.tsx)
- [docs/components/eve-chat.tsx](docs/components/eve-chat.tsx)
- [docs/components/feedback.tsx](docs/components/feedback.tsx)
- [docs/components/page-actions.tsx](docs/components/page-actions.tsx)
- [docs/components/toolkits/faq-section.tsx](docs/components/toolkits/faq-section.tsx)
- [docs/content/changelog/05-07-26-toolrouter-preload-direct-tools.mdx](docs/content/changelog/05-07-26-toolrouter-preload-direct-tools.mdx)
- [docs/content/docs/configuring-sessions.mdx](docs/content/docs/configuring-sessions.mdx)
- [docs/content/docs/governance/approvals.mdx](docs/content/docs/governance/approvals.mdx)
- [docs/content/docs/governance/meta.json](docs/content/docs/governance/meta.json)
- [docs/content/docs/governance/tool-hints.mdx](docs/content/docs/governance/tool-hints.mdx)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/meta.json](docs/content/docs/meta.json)
- [docs/content/docs/production-readiness.mdx](docs/content/docs/production-readiness.mdx)
- [docs/content/docs/sessions-vs-direct-execution.mdx](docs/content/docs/sessions-vs-direct-execution.mdx)
- [docs/lib/home-navigation.ts](docs/lib/home-navigation.ts)
- [docs/lib/source.ts](docs/lib/source.ts)
- [docs/lib/utils.ts](docs/lib/utils.ts)
- [docs/mdx-components.tsx](docs/mdx-components.tsx)
- [docs/next.config.mjs](docs/next.config.mjs)
- [docs/source.config.ts](docs/source.config.ts)
- [docs/tests/integration/redirects.test.ts](docs/tests/integration/redirects.test.ts)
- [docs/tests/static/eve-agent-fetch.test.ts](docs/tests/static/eve-agent-fetch.test.ts)
- [docs/tests/static/eve-agent-model-errors.test.ts](docs/tests/static/eve-agent-model-errors.test.ts)
- [docs/tests/static/eve-safety.test.ts](docs/tests/static/eve-safety.test.ts)
- [docs/tests/static/navigation.test.ts](docs/tests/static/navigation.test.ts)
- [docs/tests/static/og-image.test.ts](docs/tests/static/og-image.test.ts)

</details>



This page documents the technical architecture of the documentation loading, processing, and transformation system within the Composio monorepo (`https://github.com/ComposioHQ/composio`). It details how Fumadocs collections are defined in `docs/source.config.ts`, loaded via `docs/lib/source.ts`, compiled through Next.js and MDX pipelines (`docs/next.config.mjs`), transformed into LLM-readable formats, and verified using static validation tests (`docs/tests/static/navigation.test.ts`).

---

## 1. Fumadocs Loader System & Workspace Collections

The documentation content layer relies on Fumadocs collections defined in `docs/source.config.ts` and runtime loaders initialized in `docs/lib/source.ts`. Each collection maps to a specific subdirectory within `docs/content/` (such as `content/docs`, `content/reference`, `content/toolkits`, and `content/kb`) and enforces strict frontmatter validation schemas via Zod.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MDXFiles[""content/docs/**/*.mdx"<br/>"content/reference/**/*.mdx"<br/>"content/toolkits/**/*.mdx""]
    end

    subgraph "CodeEntitySpace [docs/source.config.ts]"
        DocsCol["docs = defineDocs({ dir: 'content/docs' }) [docs/source.config.ts:107-118]"]
        RefCol["reference = defineDocs({ dir: 'content/reference' }) [docs/source.config.ts:134-146]"]
        ToolkitCol["toolkits = defineDocs({ dir: 'content/toolkits' }) [docs/source.config.ts:161-173]"]
        KBCol["knowledgeBase = defineDocs({ dir: 'content/kb' }) [docs/source.config.ts:175-186]"]
    end

    subgraph "CodeEntitySpace [docs/lib/source.ts]"
        SourceLoader["source = loader({ baseUrl: '/docs', source: docs.toFumadocsSource() }) [docs/lib/source.ts:44-48]"]
        RefLoader["getReferenceSource() [docs/lib/source.ts:156-162]"]
        ToolkitLoader["toolkitsSource = loader({ baseUrl: '/toolkits' }) [docs/lib/source.ts:179-183]"]
    end

    MDXFiles --> DocsCol
    MDXFiles --> RefCol
    MDXFiles --> ToolkitCol
    MDXFiles --> KBCol

    DocsCol --> SourceLoader
    RefCol --> RefLoader
    ToolkitCol --> ToolkitLoader
```

Sources: [docs/source.config.ts:107-186](), [docs/lib/source.ts:44-183]()

### Collection Schemas & Metadata Validation

The Zod schemas defined in `docs/source.config.ts` extend `frontmatterSchema` to validate frontmatter keywords, product areas, tooling slugs, experiment statuses, and LLM guardrails [docs/source.config.ts:18-89](). 

- **`docsSchema`**: Validates standard guide attributes including `keywords`, `productAreas`, `toolkitSlugs`, `intents`, `experimental`, `isNew`, `legacy`, `llmGuardrails`, and `gallery` metadata [docs/source.config.ts:18-89]().
- **`knowledgeBaseSchema`**: Extends `docsSchema` with `sources`, `lastVerifiedAt`, `reviewAfter`, `freshness`, `topics`, and `aliases` for semantic indexing [docs/source.config.ts:91-105]().
- **`changelog` collection**: Uses `defineCollections` with strict date regex validation (`YYYY-MM-DD`) and SDK release targets [docs/source.config.ts:188-202]().

Sources: [docs/source.config.ts:18-202]()

### Loader Initialization & OpenAPI Integration

The loader system aggregates these collections into unified navigation trees and page providers. The primary `source` loader serves `/docs`, while `getReferenceSource()` asynchronously combines MDX reference pages with OpenAPI v3.1 and v3.0 specs using `openapiSource()` and the `openapiPlugin` [docs/lib/source.ts:44-162]().

| Loader Object | Base URL | Underlying Collection / Source | Plugins | Purpose |
|---------------|----------|-------------------------------|---------|---------|
| `source` | `/docs` | `docs.toFumadocsSource()` | `lucideIconsPlugin` | Core documentation and guides [docs/lib/source.ts:44-48]() |
| `referenceSource` | `/reference` | `reference.toFumadocsSource()` | `lucideIconsPlugin` | Synchronous reference docs [docs/lib/source.ts:165-169]() |
| `getReferenceSource()` | `/reference` | `multiple({ mdx, openapi, openapi-v3 })` | `lucideIconsPlugin`, `openapiPlugin` | Combined MDX and OpenAPI reference [docs/lib/source.ts:109-162]() |
| `examplesSource` | `/examples` | `examples.toFumadocsSource()` | `lucideIconsPlugin` | Example agent implementations [docs/lib/source.ts:173-177]() |
| `toolkitsSource` | `/toolkits` | `toolkits.toFumadocsSource()` | `lucideIconsPlugin` | Integration catalog pages [docs/lib/source.ts:179-183]() |
| `knowledgeBaseSource` | `/kb` | `knowledgeBase.toFumadocsSource()` | `lucideIconsPlugin` | Semantic knowledge base [docs/lib/source.ts:185-189]() |

Sources: [docs/lib/source.ts:44-189]()

---

## 2. MDX Processing Pipeline & Component Mapping

Content compilation is managed by Next.js (`docs/next.config.mjs`) and Fumadocs MDX integrations [docs/next.config.mjs:3-7](). 

```mermaid
graph TB
    subgraph "CodeEntitySpace [docs/next.config.mjs]"
        NextConfig["NextConfig [docs/next.config.mjs:14-69]"]
        CreateMDX["createMDX() [docs/next.config.mjs:3-7]"]
        Rewrites["rewrites() [docs/next.config.mjs:63-69]<br/>/:path*.md -> /llms.mdx/:path*"]
        FileTracing["outputFileTracingIncludes [docs/next.config.mjs:43-55]"]
    end

    subgraph "CodeEntitySpace [docs/mdx-components.tsx]"
        MdxComponents["getMDXComponents() [docs/mdx-components.tsx:96-189]"]
        CustomUI["Accordion, Tabs, Callout,<br/>Mermaid, ClaudeMockUI, etc."]
    end

    subgraph "Compiler & Transformers [docs/source.config.ts]"
        RemarkMermaid["remarkMdxMermaid [docs/source.config.ts:11]"]
        Twoslash["transformerTwoslash [docs/source.config.ts:9]"]
    end

    NextConfig --> CreateMDX
    CreateMDX --> RemarkMermaid
    CreateMDX --> Twoslash
    NextConfig --> Rewrites
    NextConfig --> FileTracing
    MdxComponents --> CustomUI
```

Sources: [docs/next.config.mjs:3-69](), [docs/mdx-components.tsx:96-189](), [docs/source.config.ts:9-12]()

### MDX Build Configuration & Rewrites

- **MDX Compilation Preset**: Global configuration applies `remarkMdxMermaid` for diagram rendering and `transformerTwoslash` for TypeScript type-checking within code blocks [docs/source.config.ts:205-222]().
- **AI Agent Rewrites**: Next.js URL rewriting automatically maps any `.md` or `.mdx` suffix request to the `/llms.mdx` route handler, allowing AI agents and LLM scrapers to request plain markdown representations of any documentation page [docs/next.config.mjs:63-69]().
- **Output File Tracing**: Because OpenAPI specifications (`openapi.json`, `openapi-v3.json`) and the knowledge base directory (`./kb/**`) are read dynamically at runtime, `outputFileTracingIncludes` ensures these corpora are bundled into serverless route functions like `/reference/**`, `/kb/**`, and `/llms.mdx/**` [docs/next.config.mjs:43-55]().

Sources: [docs/next.config.mjs:43-69](), [docs/source.config.ts:205-222]()

### Component Mapping

The `getMDXComponents()` function in `docs/mdx-components.tsx` merges default Fumadocs UI components with custom interactive elements (e.g., `<Tabs>`, `<Callout>`, `<Mermaid>`, `<ClaudeMockUI>`, `<ApiEndpointsTable>`) [docs/mdx-components.tsx:96-189](). Headings are automatically intercepted and rendered via custom `<Heading>` components to ensure correct slug generation and anchor linking [docs/mdx-components.tsx:99-101]().

Sources: [docs/mdx-components.tsx:96-189]()

---

## 3. Clean Markdown Transformation (`mdxToCleanMarkdown`)

To support dual-audience consumption (humans reading HTML UI and LLMs reading raw text via `/llms.txt` and `/llms.mdx`), the content processor strips JSX wrappers, transforms interactive components into readable markdown structures, and strips Twoslash compilation annotations.

### Component Conversion Rules

| Component | Raw MDX Input Pattern | Clean Markdown Output |
|-----------|------------------------|-----------------------|
| YouTube | `<YouTube id="xyz" title="Demo" />` | `[Video: Demo](https://youtube.com/watch?v=xyz)` |
| Callout | `<Callout title="Warning">Content</Callout>` | `> **Warning**: Content` |
| Card / Cards | `<Card title="Title" href="/link" />` | `- [Title](/link): description` |
| Tabs | `<Tab value="Python">Code</Tab>` | `**Python:**\nCode` |
| Accordion | `<Accordion title="FAQ">Answer</Accordion>` | `**FAQ**\nAnswer` |
| Figure | `<Figure src="img.png" alt="Alt" />` | `![Alt](img.png)` |

Sources: [docs/lib/source.ts:100-193]()

### LLM Text Generation Flow

The high-level `getLLMText()` helper extracts processed or raw MDX text, transforms Mermaid diagrams, executes `mdxToCleanMarkdown()`, and appends appropriate LLM guardrails based on the page frontmatter configuration (`llmGuardrails: 'direct-execution' | 'none'`) [docs/lib/source.ts:369-433]().

Sources: [docs/lib/source.ts:369-433]()

---

## 4. Content Validation Tests

To prevent broken links, orphaned MDX files, and missing navigation nodes during build time, the test suite in `docs/tests/static/navigation.test.ts` executes static assertions against the content tree using Bun's test runner [docs/tests/static/navigation.test.ts:7-180]().

### Key Test Suites

- **Root Navigation Separators**: Validates that root `meta.json` files contain the expected section dividers (`---Get Started---`, `---Core concepts---`, `---Governance---`, etc.) in the correct order [docs/tests/static/navigation.test.ts:51-99]().
- **Meta-to-File Resolution**: Recursively verifies that every string entry in every `meta.json` file resolves to a valid `.mdx` file or subdirectory on disk [docs/tests/static/navigation.test.ts:120-180]().
- **Orphan File Detection**: Checks that no `.mdx` files exist in content directories without being referenced in a corresponding `meta.json` file [docs/tests/static/navigation.test.ts:182-197]().

Sources: [docs/tests/static/navigation.test.ts:7-197]()

---

Sources:
- [docs/source.config.ts:1-249]()
- [docs/lib/source.ts:1-433]()
- [docs/next.config.mjs:1-69]()
- [docs/mdx-components.tsx:1-189]()
- [docs/tests/static/navigation.test.ts:1-197]()

---

# Page: Toolkits Catalog & Meta Tools Generation

# Toolkits Catalog & Meta Tools Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-python-uv/action.yml](.github/actions/setup-python-uv/action.yml)
- [.github/scripts/read-mise-lock-version.sh](.github/scripts/read-mise-lock-version.sh)
- [.github/workflows/docs.changelog-notification.yml](.github/workflows/docs.changelog-notification.yml)
- [.github/workflows/security.secrets-detection.yml](.github/workflows/security.secrets-detection.yml)
- [docs/agent-guidance/context/twoslash.md](docs/agent-guidance/context/twoslash.md)
- [docs/agent-guidance/guides/changelog.md](docs/agent-guidance/guides/changelog.md)
- [docs/api-overviews/webhook-events.mdx](docs/api-overviews/webhook-events.mdx)
- [docs/app/(home)/toolkits/[[...slug]]/page.tsx](docs/app/(home)/toolkits/[[...slug]]/page.tsx)
- [docs/app/api/tools/[slug]/route.ts](docs/app/api/tools/[slug]/route.ts)
- [docs/app/sitemap.ts](docs/app/sitemap.ts)
- [docs/components/meta-tools/meta-tool-detail.tsx](docs/components/meta-tools/meta-tool-detail.tsx)
- [docs/components/toolkits/auth-details-section.tsx](docs/components/toolkits/auth-details-section.tsx)
- [docs/components/toolkits/managed-auth-list.tsx](docs/components/toolkits/managed-auth-list.tsx)
- [docs/components/toolkits/toolkit-detail.tsx](docs/components/toolkits/toolkit-detail.tsx)
- [docs/components/toolkits/toolkits-landing.tsx](docs/components/toolkits/toolkits-landing.tsx)
- [docs/content/kb/guide/toolkits-serpapi.mdx](docs/content/kb/guide/toolkits-serpapi.mdx)
- [docs/content/reference/api-reference/webhook-events/index.mdx](docs/content/reference/api-reference/webhook-events/index.mdx)
- [docs/content/reference/v3/api-reference/toolkits/index.mdx](docs/content/reference/v3/api-reference/toolkits/index.mdx)
- [docs/content/toolkits/meta-tools/index.mdx](docs/content/toolkits/meta-tools/index.mdx)
- [docs/content/toolkits/meta-tools/meta.json](docs/content/toolkits/meta-tools/meta.json)
- [docs/content/toolkits/meta-tools/proxy_execute.mdx](docs/content/toolkits/meta-tools/proxy_execute.mdx)
- [docs/decisions/toolkit-page-availability.md](docs/decisions/toolkit-page-availability.md)
- [docs/kb/articles/toolkits-serpapi.md](docs/kb/articles/toolkits-serpapi.md)
- [docs/lib/description-links.ts](docs/lib/description-links.ts)
- [docs/lib/meta-tool-overrides.ts](docs/lib/meta-tool-overrides.ts)
- [docs/lib/meta-tools-data.ts](docs/lib/meta-tools-data.ts)
- [docs/lib/public-toolkit-policy.ts](docs/lib/public-toolkit-policy.ts)
- [docs/lib/toolkit-api.ts](docs/lib/toolkit-api.ts)
- [docs/lib/toolkit-data.ts](docs/lib/toolkit-data.ts)
- [docs/lib/toolkit-resolution.ts](docs/lib/toolkit-resolution.ts)
- [docs/lib/toolkit-schema.ts](docs/lib/toolkit-schema.ts)
- [docs/public/data/meta-tools.json](docs/public/data/meta-tools.json)
- [docs/public/data/toolkits-list.json](docs/public/data/toolkits-list.json)
- [docs/public/data/toolkits.json](docs/public/data/toolkits.json)
- [docs/public/openapi-v3.json](docs/public/openapi-v3.json)
- [docs/public/openapi-webhooks.json](docs/public/openapi-webhooks.json)
- [docs/public/openapi.json](docs/public/openapi.json)
- [docs/scripts/README.md](docs/scripts/README.md)
- [docs/scripts/fetch-with-retry.ts](docs/scripts/fetch-with-retry.ts)
- [docs/scripts/generate-meta-tools.ts](docs/scripts/generate-meta-tools.ts)
- [docs/scripts/generate-sdk-release-notes.ts](docs/scripts/generate-sdk-release-notes.ts)
- [docs/scripts/generate-toolkits.ts](docs/scripts/generate-toolkits.ts)
- [docs/tests/integration/toolkit-fallback.test.ts](docs/tests/integration/toolkit-fallback.test.ts)
- [docs/tests/static/meta-tools-data.test.ts](docs/tests/static/meta-tools-data.test.ts)
- [docs/tests/static/toolkit-api.test.ts](docs/tests/static/toolkit-api.test.ts)
- [docs/tests/static/toolkit-fallback.test.ts](docs/tests/static/toolkit-fallback.test.ts)
- [docs/types/toolkit.ts](docs/types/toolkit.ts)

</details>



This document details the build-time generation and runtime rendering of the Composio Toolkits Catalog and Meta Tools. The system handles the ingestion of 1,000+ toolkits and platform meta tools from the Composio backend, processes their schemas, and displays them via a high-performance Next.js documentation site and agentic discovery pipelines.

## Overview

The Toolkits Catalog and Meta Tools generation system combines static build-time generation for discovery with dynamic fetching for detailed tool schemas. It consists of:
1.  **Build-Time Catalog Generation**: Scripts that fetch toolkits and meta tools from the Composio API and produce optimized JSON artifacts.
2.  **Toolkit Resolution & Data Libs**: Libraries for locating, resolving, and validating toolkits and tool definitions.
3.  **Static Discovery & Dynamic Rendering**: High-performance landing pages, markdown alternates, and progressive hydration for deep tool schemas.
4.  **Auth Configuration Display**: Automated rendering of complex authentication requirements (OAuth2, API Keys, Managed Auth) directly from backend metadata.
5.  **Meta Tools Generation**: Special control-plane tools (`COMPOSIO_SEARCH_TOOLS`, `COMPOSIO_GET_TOOL_SCHEMAS`, `COMPOSIO_MANAGE_CONNECTIONS`) that enable AI agents to dynamically discover and connect toolkits at runtime.

Sources: [docs/scripts/generate-toolkits.ts:1-25](), [docs/lib/toolkit-data.ts:1-30](), [docs/public/data/meta-tools.json:1-15]()

---

## Catalog & Meta Tools Build Generation

At build time, CI scripts query the Composio production API v3 to generate static JSON artifacts stored under `docs/public/data/`. This decouples the documentation frontend from live backend latency during standard browsing while retaining on-demand fallback capabilities.

```mermaid
graph TD
    subgraph "Build Pipeline (CI/CD)"
        API["Composio API<br/>/v3/toolkits & /v3/meta-tools"]
        GenToolkits["generate-toolkits.ts"]
        GenMeta["generate-meta-tools.ts"]
        TL_JSON["toolkits-list.json"]
        T_JSON["toolkits.json"]
        Meta_JSON["meta-tools.json"]
    end

    subgraph "Next.js Build & SSR"
        Page["toolkits/[[...slug]]/page.tsx"]
        ToolkitData["toolkit-data.ts"]
        MetaToolsData["meta-tools-data.ts"]
    end

    API -->|Fetch Catalog| GenToolkits
    API -->|Fetch Meta Tools| GenMeta
    GenToolkits -->|Generate| TL_JSON
    GenToolkits -->|Generate| T_JSON
    GenMeta -->|Generate| Meta_JSON
    
    TL_JSON -->|Loaded by| ToolkitData
    T_JSON -->|Loaded by| ToolkitData
    Meta_JSON -->|Loaded by| MetaToolsData
    ToolkitData -->|Used in| Page
```

Sources: [docs/scripts/generate-toolkits.ts:1-50](), [docs/scripts/generate-meta-tools.ts:1-40](), [docs/lib/toolkit-data.ts:1-25]()

### Build Artifacts
1. **`toolkits-list.json`**: A lightweight array of summary objects (`ToolkitSummary`) containing slug, name, logo, category, tool count, and trigger count [docs/public/data/toolkits-list.json:1-9](), [docs/types/toolkit.ts:72-80]().
2. **`toolkits.json`**: A comprehensive catalog containing full descriptions, supported auth schemes, managed auth schemes, and versions [docs/public/data/toolkits.json:1-16](), [docs/types/toolkit.ts:82-91]().
3. **`meta-tools.json`**: Definitions for agent control-plane tools like schema retrieval and connection management [docs/public/data/meta-tools.json:1-20]().

Sources: [docs/public/data/toolkits-list.json:1-9](), [docs/public/data/toolkits.json:1-16](), [docs/public/data/meta-tools.json:1-20]()

---

## Toolkit API & Resolution Libraries

The documentation site relies on helper libraries under `docs/lib/` to query and resolve toolkits, validate schemas, and integrate with Fumadocs.

### Core Resolution Functions

| Function / Module | File Path | Description |
| :--- | :--- | :--- |
| `getAllToolkits` / `getAllToolkitsSync` | `docs/lib/toolkit-data.ts` | Loads and parses the full toolkit catalog from `toolkits.json`. |
| `resolveToolkit` | `docs/lib/toolkit-resolution.ts` | Resolves a toolkit by slug, falling back to live API resolution on cache misses. |
| `processSchema` | `docs/lib/toolkit-schema.ts` | Flattens raw JSON Schema inputs/outputs into a structure digestible by `TypeTable`. |
| `withInstantEligibility` | `docs/lib/instant-toolkit-filter.ts` | Injects instant account capabilities into toolkit listings. |

```mermaid
graph LR
    subgraph "Code Entity Space"
        ClientReq["User / Router Request"]
        Resolution["resolveToolkit()<br/>toolkit-resolution.ts"]
        DataLib["getAllToolkitsSync()<br/>toolkit-data.ts"]
        Disk["toolkits.json"]
    end

    ClientReq --> Resolution
    Resolution -->|Read Cache| DataLib
    DataLib --> Disk
```

Sources: [docs/lib/toolkit-data.ts:1-40](), [docs/lib/toolkit-resolution.ts:1-27](), [docs/lib/toolkit-schema.ts:1-25]()

---

## Toolkit-Detail Rendering & Progressive Hydration

The `ToolkitDetail` component (`docs/components/toolkits/toolkit-detail.tsx`) renders individual toolkit pages. It employs a progressive hydration strategy: basic metadata and summary lists are rendered via Server-Side Rendering (SSR), while deep parameter definitions and schemas are fetched on-demand when an agent or user expands a specific tool row.

```mermaid
graph TD
    subgraph "Server-Side"
        PageSSR["page.tsx"]
        FetchTools["fetchDetailedTools()"]
        FetchTriggers["fetchDetailedTriggers()"]
    end

    subgraph "Client-Side"
        ToolkitDetail["ToolkitDetail<br/>toolkit-detail.tsx"]
        ToolItem["ToolItem Component"]
        APIEndpoint["/api/tools/[slug]/route.ts"]
    end

    PageSSR -->|Pass Toolkit Props| ToolkitDetail
    ToolkitDetail -->|Render List| ToolItem
    ToolItem -->|On Expand (useEffect)| APIEndpoint
    APIEndpoint -->|JSON Schema| ToolItem
```

Sources: [docs/components/toolkits/toolkit-detail.tsx:152-181](), [docs/app/(home)/toolkits/[[...slug]]/page.tsx:28-95]()

---

## Authentication Configuration Display

Toolkits often require distinct authentication configurations. The `AuthDetailsSection` component dynamically renders required and optional credential fields based on metadata provided by the backend (`authConfigDetails`) [docs/components/toolkits/auth-details-section.tsx:1-40](), [docs/types/toolkit.ts:55-69]().

### Managed vs. User-Defined Authentication
- **Composio Managed Auth**: Composio manages OAuth application credentials on behalf of the user. Checked via `composioManagedAuthSchemes` in `toolkits.json` [docs/public/data/toolkits.json:11-13]().
- **User-Defined Auth**: Requires users to provide custom `client_id`, `client_secret`, or API keys.

### Auth Field Categories
1. **`auth_config_creation`**: Fields required to establish the integration configuration (e.g., OAuth client credentials).
2. **`connected_account_initiation`**: Fields required when linking an individual user account (e.g., custom subdomain or tenant ID).

Sources: [docs/components/toolkits/auth-details-section.tsx:40-80](), [docs/types/toolkit.ts:45-69]()

---

## Meta Tools Generation & Integration

Meta tools are specialized agent control-plane tools that allow large language models to interact with the Composio platform at runtime rather than having all 10,000+ tool schemas pre-loaded into the LLM context window.

### Key Meta Tools
1. **`COMPOSIO_SEARCH_TOOLS`**: Searches across the catalog of 1,000+ integrations to find relevant tool slugs based on natural language queries.
2. **`COMPOSIO_GET_TOOL_SCHEMAS`**: Retrieves complete input and output JSON schemas for a specified array of tool slugs [docs/public/data/meta-tools.json:3-61]().
3. **`COMPOSIO_MANAGE_CONNECTIONS`**: Generates a branded authentication Connect Link (OAuth, API keys, etc.) when an inactive connection is detected [docs/public/data/meta-tools.json:157-165]().

```mermaid
graph TD
    subgraph "Agent Runtime Space"
        Agent["LLM Agent"]
        Search["COMPOSIO_SEARCH_TOOLS"]
        GetSchemas["COMPOSIO_GET_TOOL_SCHEMAS"]
        ManageConn["COMPOSIO_MANAGE_CONNECTIONS"]
        Execute["Tool Execution Engine"]
    end

    Agent -->|1. Find Tools| Search
    Search -->|Return Slugs| Agent
    Agent -->|2. Fetch Schemas| GetSchemas
    GetSchemas -->|Return JSON Schema| Agent
    Agent -->|3. Check/Initiate Auth| ManageConn
    ManageConn -->|Active / Auth URL| Agent
    Agent -->|4. Invoke Tool| Execute
```

Sources: [docs/public/data/meta-tools.json:3-165](), [docs/lib/meta-tools-data.ts:1-30]()

---

# Page: API & SDK Reference Generation

# API & SDK Reference Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent/instructions/context.md](docs/agent/instructions/context.md)
- [docs/api-overviews/connected-accounts.mdx](docs/api-overviews/connected-accounts.mdx)
- [docs/app/(home)/reference/(v31)/[[...slug]]/page.tsx](docs/app/(home)/reference/(v31)/[[...slug]]/page.tsx)
- [docs/app/(home)/reference/v3/[[...slug]]/page.tsx](docs/app/(home)/reference/v3/[[...slug]]/page.tsx)
- [docs/app/global.css](docs/app/global.css)
- [docs/components/api-endpoints-table.tsx](docs/components/api-endpoints-table.tsx)
- [docs/components/api-page-title.tsx](docs/components/api-page-title.tsx)
- [docs/components/api-page.tsx](docs/components/api-page.tsx)
- [docs/components/custom-schema-ui.tsx](docs/components/custom-schema-ui.tsx)
- [docs/components/experimental-badge.tsx](docs/components/experimental-badge.tsx)
- [docs/components/legacy-badge.tsx](docs/components/legacy-badge.tsx)
- [docs/components/schema-generator.tsx](docs/components/schema-generator.tsx)
- [docs/content/changelog/07-30-26-oauth-connection-binding.mdx](docs/content/changelog/07-30-26-oauth-connection-binding.mdx)
- [docs/content/reference/api-reference/auth-configs/index.mdx](docs/content/reference/api-reference/auth-configs/index.mdx)
- [docs/content/reference/api-reference/connected-accounts/index.mdx](docs/content/reference/api-reference/connected-accounts/index.mdx)
- [docs/content/reference/api-reference/files/index.mdx](docs/content/reference/api-reference/files/index.mdx)
- [docs/content/reference/api-reference/mcp/index.mdx](docs/content/reference/api-reference/mcp/index.mdx)
- [docs/content/reference/api-reference/projects/index.mdx](docs/content/reference/api-reference/projects/index.mdx)
- [docs/content/reference/api-reference/tool-router/index.mdx](docs/content/reference/api-reference/tool-router/index.mdx)
- [docs/content/reference/api-reference/toolkits/index.mdx](docs/content/reference/api-reference/toolkits/index.mdx)
- [docs/content/reference/api-reference/tools/index.mdx](docs/content/reference/api-reference/tools/index.mdx)
- [docs/content/reference/api-reference/triggers/index.mdx](docs/content/reference/api-reference/triggers/index.mdx)
- [docs/content/reference/sdk-reference/python/auth-configs.mdx](docs/content/reference/sdk-reference/python/auth-configs.mdx)
- [docs/content/reference/sdk-reference/python/composio.mdx](docs/content/reference/sdk-reference/python/composio.mdx)
- [docs/content/reference/sdk-reference/python/connected-accounts.mdx](docs/content/reference/sdk-reference/python/connected-accounts.mdx)
- [docs/content/reference/sdk-reference/python/index.mdx](docs/content/reference/sdk-reference/python/index.mdx)
- [docs/content/reference/sdk-reference/python/mcp.mdx](docs/content/reference/sdk-reference/python/mcp.mdx)
- [docs/content/reference/sdk-reference/python/meta.json](docs/content/reference/sdk-reference/python/meta.json)
- [docs/content/reference/sdk-reference/python/session.mdx](docs/content/reference/sdk-reference/python/session.mdx)
- [docs/content/reference/sdk-reference/python/toolkits.mdx](docs/content/reference/sdk-reference/python/toolkits.mdx)
- [docs/content/reference/sdk-reference/python/tools.mdx](docs/content/reference/sdk-reference/python/tools.mdx)
- [docs/content/reference/sdk-reference/python/triggers.mdx](docs/content/reference/sdk-reference/python/triggers.mdx)
- [docs/content/reference/sdk-reference/typescript/auth-configs.mdx](docs/content/reference/sdk-reference/typescript/auth-configs.mdx)
- [docs/content/reference/sdk-reference/typescript/composio.mdx](docs/content/reference/sdk-reference/typescript/composio.mdx)
- [docs/content/reference/sdk-reference/typescript/connected-accounts.mdx](docs/content/reference/sdk-reference/typescript/connected-accounts.mdx)
- [docs/content/reference/sdk-reference/typescript/custom-toolkits.mdx](docs/content/reference/sdk-reference/typescript/custom-toolkits.mdx)
- [docs/content/reference/sdk-reference/typescript/experimental.mdx](docs/content/reference/sdk-reference/typescript/experimental.mdx)
- [docs/content/reference/sdk-reference/typescript/index.mdx](docs/content/reference/sdk-reference/typescript/index.mdx)
- [docs/content/reference/sdk-reference/typescript/keyring.mdx](docs/content/reference/sdk-reference/typescript/keyring.mdx)
- [docs/content/reference/sdk-reference/typescript/logs.mdx](docs/content/reference/sdk-reference/typescript/logs.mdx)
- [docs/content/reference/sdk-reference/typescript/mcp.mdx](docs/content/reference/sdk-reference/typescript/mcp.mdx)
- [docs/content/reference/sdk-reference/typescript/meta.json](docs/content/reference/sdk-reference/typescript/meta.json)
- [docs/content/reference/sdk-reference/typescript/remote-file.mdx](docs/content/reference/sdk-reference/typescript/remote-file.mdx)
- [docs/content/reference/sdk-reference/typescript/session-configs.mdx](docs/content/reference/sdk-reference/typescript/session-configs.mdx)
- [docs/content/reference/sdk-reference/typescript/session-files.mdx](docs/content/reference/sdk-reference/typescript/session-files.mdx)
- [docs/content/reference/sdk-reference/typescript/session.mdx](docs/content/reference/sdk-reference/typescript/session.mdx)
- [docs/content/reference/sdk-reference/typescript/sessions.mdx](docs/content/reference/sdk-reference/typescript/sessions.mdx)
- [docs/content/reference/sdk-reference/typescript/toolkits.mdx](docs/content/reference/sdk-reference/typescript/toolkits.mdx)
- [docs/content/reference/sdk-reference/typescript/tools.mdx](docs/content/reference/sdk-reference/typescript/tools.mdx)
- [docs/content/reference/sdk-reference/typescript/triggers.mdx](docs/content/reference/sdk-reference/typescript/triggers.mdx)
- [docs/content/reference/sdk-reference/typescript/usage.mdx](docs/content/reference/sdk-reference/typescript/usage.mdx)
- [docs/content/reference/v3/api-reference/auth-configs/index.mdx](docs/content/reference/v3/api-reference/auth-configs/index.mdx)
- [docs/content/reference/v3/api-reference/connected-accounts/index.mdx](docs/content/reference/v3/api-reference/connected-accounts/index.mdx)
- [docs/content/reference/v3/api-reference/tools/index.mdx](docs/content/reference/v3/api-reference/tools/index.mdx)
- [docs/lib/api-deprecation.ts](docs/lib/api-deprecation.ts)
- [docs/lib/deprecated-api-sidebar.tsx](docs/lib/deprecated-api-sidebar.tsx)
- [docs/lib/markdown-escaping.ts](docs/lib/markdown-escaping.ts)
- [docs/lib/openapi-deprecated.ts](docs/lib/openapi-deprecated.ts)
- [docs/lib/openapi.ts](docs/lib/openapi.ts)
- [docs/scripts/fetch-openapi.mjs](docs/scripts/fetch-openapi.mjs)
- [docs/scripts/generate-api-index.ts](docs/scripts/generate-api-index.ts)
- [docs/tests/integration/rendering.test.ts](docs/tests/integration/rendering.test.ts)
- [docs/tests/static/api-deprecation.test.tsx](docs/tests/static/api-deprecation.test.tsx)
- [docs/tests/static/api-schema-experimental.test.tsx](docs/tests/static/api-schema-experimental.test.tsx)
- [docs/tests/static/generate-toolkits.test.ts](docs/tests/static/generate-toolkits.test.ts)
- [docs/tests/static/markdown-escaping.test.ts](docs/tests/static/markdown-escaping.test.ts)
- [docs/tests/static/openapi-deprecated.test.ts](docs/tests/static/openapi-deprecated.test.ts)
- [docs/tests/static/webhook-openapi.test.ts](docs/tests/static/webhook-openapi.test.ts)
- [python/scripts/generate-docs.py](python/scripts/generate-docs.py)
- [python/tests/test_generate_docs.py](python/tests/test_generate_docs.py)
- [ts/packages/core/scripts/generate-docs.ts](ts/packages/core/scripts/generate-docs.ts)
- [ts/packages/core/test/scripts/generate-docs.test.ts](ts/packages/core/test/scripts/generate-docs.test.ts)

</details>



This page documents how the Composio documentation site generates interactive API reference pages from OpenAPI specifications and auto-generates TypeScript and Python SDK reference documentation from source code. It covers the OpenAPI fetch/filter pipeline, `fumadocs-openapi` integration, the custom schema rendering system (`CustomSchemaUI`), deprecation handling, generated API index pages, and the TypeDoc-driven TypeScript SDK documentation generator.

---

## 1. OpenAPI Spec Fetching, Filtering & Normalization

The documentation build process begins by downloading OpenAPI specifications from the backend and transforming them into clean, documentable assets. This pipeline is implemented in `docs/scripts/fetch-openapi.mjs`.

Title: OpenAPI Fetch and Filter Flow
```mermaid
flowchart TD
    Backend["Composio Backend API v3/v3.1"] -->|"fetchWithRetry()"| FetchScript["docs/scripts/fetch-openapi.mjs"]
    FetchScript -->|"parseDocument()"| RawSchema["Zod Validated OpenAPI JSON"]
    RawSchema -->|"filterPaths()"| FilteredPaths["Filtered Operations & Tags"]
    FilteredPaths -->|"writeFileSync()"| OutputFiles["public/openapi.json & public/openapi-webhooks.json"]
```
Sources: `[docs/scripts/fetch-openapi.mjs:1-198]()`

### Filtering & Normalization Rules

The script validates downloaded documents against strict Zod schemas (`OpenApiDocumentSchema`, `WebhookDocumentSchema`) and strips internal or administrative tags before saving them to the `public/` directory `[docs/scripts/fetch-openapi.mjs:41-146]()`.

| Filter Stage | Purpose | Implementation |
|-------------|---------|----------------|
| Tag filtering | Remove internal/admin endpoints (`CLI`, `Admin`, `Profiling`, `User`, `x-internal`) | `[docs/scripts/fetch-openapi.mjs:41-52]()` |
| Security filtering | Remove unneeded security schemes and `x-internal` flags | `[docs/scripts/fetch-openapi.mjs:52-85]()` |
| Webhook Validation | Ensure 3.1 webhooks conform to spec and have unique operation IDs | `[docs/scripts/fetch-openapi.mjs:109-146]()` |

Sources: `[docs/scripts/fetch-openapi.mjs:41-146]()`

---

## 2. Fumadocs-OpenAPI Integration & Custom Schema UI

The documentation site integrates OpenAPI specs using `fumadocs-openapi`, customized to render complex schemas through an expandable tree component rather than standard popovers.

Title: API Page Component Assembly
```mermaid
flowchart TD
    APIPage["createAPIPage()"]
    OpenAPI["openapi instance (lib/openapi.ts)"]
    ClientConfig["api-page.client.tsx"]
    SchemaHook["schemaUI.render hook"]
    Playground["playground: { enabled: true }"]
    
    OpenAPI --> APIPage
    ClientConfig --> APIPage
    SchemaHook --> APIPage
    Playground --> APIPage
    APIPage --> Result["APIPage Component"]
```
Sources: `[docs/components/api-page.tsx:1-11]()`

### Custom Schema Render Hook

The `schemaUI.render` hook intercepts rendering to substitute default schema presentations with `CustomSchemaUI`, omitting redundant error schemas `[docs/components/api-page.tsx:12-44]()`:

```typescript
schemaUI: {
  render: (options, ctx) => {
    const ref = typeof options.root === 'object'
          ? ctx.schema.getRawRef(options.root)
          : null;
    if (ref === '#/components/schemas/Error') return null;
    ...
  }
}
```

Sources: `[docs/components/api-page.tsx:12-44]()`

---

## 3. Deprecation Badges & Generated API Index Pages

API index pages are dynamically generated for each OpenAPI tag to maintain synchronization with backend updates.

### Index Generation (`generate-api-index.ts`)

`docs/scripts/generate-api-index.ts` reads processed OpenAPI specifications, groups operations by tag, detects deprecation flags (`deprecated: true`), and writes out MDX index pages incorporating `<ApiEndpointsTable />` `[docs/scripts/generate-api-index.ts:1-119]()`.

- **Title Overrides**: Stale or off-brand tag names are normalized via `TITLE_OVERRIDES` (e.g. `'tool-router'` becomes `Sessions (prev Tool Router)`) `[docs/scripts/generate-api-index.ts:47-50]()`.
- **Validation**: `serializeEndpoints` ensures all payloads satisfy `apiEndpointsSchema` before writing files to prevent runtime rendering failures `[docs/scripts/generate-api-index.ts:25-33]()`.

Sources: `[docs/scripts/generate-api-index.ts:1-119]()`

---

## 4. TypeScript SDK Reference Generation

The TypeScript SDK reference documentation is generated automatically from package source files using TypeDoc and custom documentation scripts.

Title: TypeScript SDK Doc Generation Pipeline
```mermaid
flowchart TD
    SourceCode["TypeScript Models ts/packages/core/src/models/"] -->|"discoverModelFiles()"| EntryPoints["TypeDoc Entry Points"]
    EntryPoints -->|"runTypeDocCommand()"| TypeDocJSON["ts/packages/core/.typedoc-output.json"]
    TypeDocJSON -->|"discoverClassesToDocument()"| ClassList["Filtered Class List (Composio, Session, etc.)"]
    ClassList -->|"Mdx Renderer"| OutputMDX["docs/content/reference/sdk-reference/typescript/*.mdx"]
```
Sources: `[ts/packages/core/scripts/generate-docs.ts:1-162]()`

### Key Functions and Configuration

- **Model Discovery**: `discoverModelFiles()` scans `src/models/` for `.ts` files while filtering out test specs and malformed names `[ts/packages/core/scripts/generate-docs.ts:69-81]()`.
- **TypeDoc Execution**: `runTypeDocCommand()` invokes TypeDoc with precise command arguments (`--excludePrivate`, `--excludeProtected`, `--excludeInternal`) to capture only public SDK signatures `[ts/packages/core/scripts/generate-docs.ts:85-130]()`.
- **Display Name and Slug Overrides**: Legacy source class names (e.g. `ToolRouterSession`) are mapped to canonical presentation names (e.g. `Session`) via `DISPLAY_NAME_OVERRIDES` and `SLUG_OVERRIDES` `[ts/packages/core/scripts/generate-docs.ts:43-61]()`.

Sources: `[ts/packages/core/scripts/generate-docs.ts:1-214]()`

---

## 5. Python SDK Reference Generation

Similarly, the Python SDK reference documentation is generated from the Python package source tree under `python/composio/`.

- **Doc Generator Script**: A specialized script parses docstrings, type annotations, and class models across core SDK modules (`tools.py`, `session.py`, `triggers.py`).
- **Output Mapping**: Generated MDX files are written directly into `docs/content/reference/sdk-reference/python/` to match the layout of the Python package structure.

Sources: `[python/scripts/generate-docs.py](), [docs/content/reference/sdk-reference/python/tools.mdx:1-186]()`

---

# Page: Site Configuration, Navigation & Styling

# Site Configuration, Navigation & Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.oxlintrc.json](docs/.oxlintrc.json)
- [docs/app/(home)/docs/layout.tsx](docs/app/(home)/docs/layout.tsx)
- [docs/app/(home)/layout.tsx](docs/app/(home)/layout.tsx)
- [docs/app/(home)/reference/(v31)/changelog/page.tsx](docs/app/(home)/reference/(v31)/changelog/page.tsx)
- [docs/app/(home)/reference/(v31)/layout.tsx](docs/app/(home)/reference/(v31)/layout.tsx)
- [docs/app/(home)/reference/v3/layout.tsx](docs/app/(home)/reference/v3/layout.tsx)
- [docs/app/global.css](docs/app/global.css)
- [docs/components/api-page.tsx](docs/components/api-page.tsx)
- [docs/components/claude-mock-ui.tsx](docs/components/claude-mock-ui.tsx)
- [docs/components/custom-schema-ui.tsx](docs/components/custom-schema-ui.tsx)
- [docs/components/docs-product-context.tsx](docs/components/docs-product-context.tsx)
- [docs/components/experimental-badge.tsx](docs/components/experimental-badge.tsx)
- [docs/components/home-surfaces.tsx](docs/components/home-surfaces.tsx)
- [docs/components/product-docs-layout.tsx](docs/components/product-docs-layout.tsx)
- [docs/components/product-lockup.tsx](docs/components/product-lockup.tsx)
- [docs/components/product-selection-link.tsx](docs/components/product-selection-link.tsx)
- [docs/components/product-switcher.tsx](docs/components/product-switcher.tsx)
- [docs/components/product-transition-loader.tsx](docs/components/product-transition-loader.tsx)
- [docs/components/schema-generator.tsx](docs/components/schema-generator.tsx)
- [docs/components/sidebar-analytics.tsx](docs/components/sidebar-analytics.tsx)
- [docs/content/changelog/03-23-26-custom-tools-and-toolkits.mdx](docs/content/changelog/03-23-26-custom-tools-and-toolkits.mdx)
- [docs/content/changelog/05-07-26-toolrouter-preload-direct-tools.mdx](docs/content/changelog/05-07-26-toolrouter-preload-direct-tools.mdx)
- [docs/content/docs/configuring-sessions.mdx](docs/content/docs/configuring-sessions.mdx)
- [docs/content/docs/governance/approvals.mdx](docs/content/docs/governance/approvals.mdx)
- [docs/content/docs/governance/meta.json](docs/content/docs/governance/meta.json)
- [docs/content/docs/governance/tool-hints.mdx](docs/content/docs/governance/tool-hints.mdx)
- [docs/content/docs/meta.json](docs/content/docs/meta.json)
- [docs/content/docs/production-readiness.mdx](docs/content/docs/production-readiness.mdx)
- [docs/content/docs/sessions-vs-direct-execution.mdx](docs/content/docs/sessions-vs-direct-execution.mdx)
- [docs/lib/create-docs-layout.tsx](docs/lib/create-docs-layout.tsx)
- [docs/lib/deprecated-api-sidebar.tsx](docs/lib/deprecated-api-sidebar.tsx)
- [docs/lib/home-navigation.ts](docs/lib/home-navigation.ts)
- [docs/lib/layout.shared.tsx](docs/lib/layout.shared.tsx)
- [docs/lib/openapi-deprecated.ts](docs/lib/openapi-deprecated.ts)
- [docs/lib/openapi.ts](docs/lib/openapi.ts)
- [docs/lib/sidebar-nav-index.ts](docs/lib/sidebar-nav-index.ts)
- [docs/next.config.mjs](docs/next.config.mjs)
- [docs/scripts/fetch-openapi.mjs](docs/scripts/fetch-openapi.mjs)
- [docs/tests/integration/redirects.test.ts](docs/tests/integration/redirects.test.ts)
- [docs/tests/static/api-schema-experimental.test.tsx](docs/tests/static/api-schema-experimental.test.tsx)
- [docs/tests/static/navigation.test.ts](docs/tests/static/navigation.test.ts)
- [docs/tests/static/openapi-deprecated.test.ts](docs/tests/static/openapi-deprecated.test.ts)
- [docs/tests/static/product-navigation.test.ts](docs/tests/static/product-navigation.test.ts)
- [docs/tests/static/sidebar-nav-index.test.ts](docs/tests/static/sidebar-nav-index.test.ts)
- [docs/tests/static/webhook-openapi.test.ts](docs/tests/static/webhook-openapi.test.ts)

</details>



This page documents the site configuration, routing behaviors, product navigation architecture, sidebar indexing, and global styling for the Composio documentation platform. It covers Next.js configuration (`docs/next.config.mjs`), dual-product navigation (`docs/lib/home-navigation.ts`), content organization (`docs/content/docs/meta.json`), global theming (`docs/app/global.css`), and validation test suites.

## Next.js Configuration, Routing & Tracing

The documentation site runs on Next.js App Router, configured via `docs/next.config.mjs`. The configuration handles Fumadocs MDX integration, compilation optimization, asset tracing for serverless environments, AI agent rewrites, and legacy redirects [docs/next.config.mjs:1-1240]().

### Rewrites for AI Agents
To support programmatic access by AI agents, the configuration defines markdown rewrites. When an agent requests any `.md` or `.mdx` path, Next.js rewrites the request to the internal `/llms.mdx/` route handler [docs/next.config.mjs:63-69]().

### File Tracing (`outputFileTracingIncludes`)
Because OpenAPI specs (`public/openapi.json`, `public/openapi-v3.json`, `public/openapi-webhooks.json`), the knowledge base directory (`kb/`), and content freshness manifests (`.generated/content-freshness.json`) are resolved dynamically via filesystem paths at runtime, Next.js's static file tracer cannot automatically bundle them into serverless functions. The configuration explicitly includes them for routes rendering reference pages, knowledge search, OpenGraph images, and LLM endpoints [docs/next.config.mjs:43-55]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["AI Agent / LLM Client"]
        MDRequest["GET /docs/quickstart.md"]
    end

    subgraph "Code Entity Space"
        Rewrite["next.config.mjs rewrites()"]
        Handler["/llms.mdx/:path* Route Handler"]
        Tracer["next.config.mjs outputFileTracingIncludes"]
        OpenAPI["public/openapi.json"]
        KB["kb/ Directory"]
    end

    Agent --> MDRequest
    MDRequest --> Rewrite
    Rewrite --> Handler
    Handler --> Tracer
    Tracer --> OpenAPI
    Tracer --> KB
```

Sources: [docs/next.config.mjs:1-69](), [docs/next.config.mjs:43-55]()

### Redirects System
A robust redirect registry handles content reorganizations, deprecated paths, and legacy documentation URLs (such as old Fern documentation paths), mapping them to their modern destinations with permanent status codes (`301`/`308`) [docs/next.config.mjs:70-1240](), verified by integration test suites [docs/tests/integration/redirects.test.ts:10-108]().

Sources: [docs/next.config.mjs:70-1240](), [docs/tests/integration/redirects.test.ts:10-108]()

## Product Navigation & Layout Architecture

The site implements a dual-product navigation model defined in `docs/lib/home-navigation.ts` and structured around `docs/content/docs/meta.json`. It supports two distinct audience tracks: **Platform** (SDK-first builders) and **For You** (CLI and agent plugin users) [docs/lib/home-navigation.ts:1-153]().

### Product Model & Audience Splitting
`DEFAULT_DOCS_PRODUCT` defaults to `'platform'`, while `DOCS_PRODUCTS` defines metadata, switcher descriptions, landing routes, theme colors (`#131211` for dark platform mode, `#ffffff` for light for-you mode), route prefixes, and product-specific sidebars [docs/lib/home-navigation.ts:34-153]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserVisitor["Documentation Visitor"]
        AudienceChoice["Choose SDK Builder vs Agent User"]
    end

    subgraph "Code Entity Space"
        HomeNav["docs/lib/home-navigation.ts"]
        PlatformConfig["DOCS_PRODUCTS.platform"]
        ForYouConfig["DOCS_PRODUCTS['for-you']"]
        RoutePrefixes["routePrefixes Filtering"]
        SidebarTree["buildProductPageTree()"]
    end

    UserVisitor --> AudienceChoice
    AudienceChoice --> HomeNav
    HomeNav --> PlatformConfig
    HomeNav --> ForYouConfig
    PlatformConfig --> RoutePrefixes
    ForYouConfig --> RoutePrefixes
    RoutePrefixes --> SidebarTree
```

Sources: [docs/lib/home-navigation.ts:1-170](), [docs/tests/static/product-navigation.test.ts:16-155]()

### Root Meta.json Structure
The root sidebar content hierarchy is governed by `docs/content/docs/meta.json`, which organizes pages using explicit category separators (`---Get Started---`, `---Core concepts---`, `---Governance---`, `---Guides---`, `---Direct execution (legacy)---`, `---Migration and security---`) [docs/content/docs/meta.json:1-42](). Static analysis test suites enforce that every entry in `meta.json` resolves correctly to an `.mdx` file or directory [docs/tests/static/navigation.test.ts:51-180]().

Sources: [docs/content/docs/meta.json:1-42](), [docs/tests/static/navigation.test.ts:51-180]()

## Global Theming & Fumadocs UI Customizations

Visual styling and brand identity are implemented in `docs/app/global.css`, combining Tailwind CSS v4 directives, Fumadocs UI neutral and preset CSS, Fumadocs OpenAPI styling, and custom syntax highlighting rules for Eve chat code blocks [docs/app/global.css:1-185]().

### Design Tokens & Theme Variables
The CSS configuration uses `@theme inline` blocks to map CSS custom properties to Tailwind utility tokens:
*   **Typography**: `--font-sans` configured with local ABC Diatype font bindings; `--font-mono` configured with JetBrains Mono [docs/app/global.css:182-189]().
*   **Border Radius**: Zero-radius design system (`--radius: 0`), creating sharp-edged cards and containers [docs/app/global.css:190]().
*   **Color Mapping**: Comprehensive mapping for sidebar rings, borders, chart palettes (`--color-chart-1` through `5`), destructive states, muted foregrounds, and background/foreground cards for both light and dark modes [docs/app/global.css:187-225]().

### Syntax Highlighting (`.eve-hljs`)
To ensure synchronous, browser-safe code blocks in chat components without heavy runtime dependencies, GitHub light and dark syntax highlighting token colors are explicitly scoped under `.eve-hljs` and `.dark .eve-hljs` for keywords, types, functions, attributes, strings, comments, and insertions/deletions [docs/app/global.css:9-173]().

Sources: [docs/app/global.css:1-185]()

## Navigation & Routing Validation Tests

Integrity across site configuration, navigation trees, and redirects is verified by automated static and integration test suites:
*   **`docs/tests/static/navigation.test.ts`**: Validates that all root and nested `meta.json` entries resolve to valid files/directories, checking separator order and orphan files [docs/tests/static/navigation.test.ts:51-238]().
*   **`docs/tests/static/product-navigation.test.ts`**: Verifies product taxonomy classifications, cookie serialization, fallback logic, and view-transition CSS animations [docs/tests/static/product-navigation.test.ts:16-259]().
*   **`docs/tests/integration/redirects.test.ts`**: Executes HTTP fetches against redirect source patterns defined in `next.config.mjs` to ensure proper `301`/`308` status codes and verify target destinations return `200 OK` [docs/tests/integration/redirects.test.ts:10-108]().

Sources: [docs/tests/static/navigation.test.ts:1-238](), [docs/tests/static/product-navigation.test.ts:1-259](), [docs/tests/integration/redirects.test.ts:1-108]()

---

# Page: AI Integration (LLM Context, Search & Ask AI)

# AI Integration (LLM Context, Search & Ask AI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs-search-sync.yml](.github/workflows/docs-search-sync.yml)
- [docs/.env.example](docs/.env.example)
- [docs/CLAUDE.md](docs/CLAUDE.md)
- [docs/README.md](docs/README.md)
- [docs/agent-guidance/context/semantic-parity.md](docs/agent-guidance/context/semantic-parity.md)
- [docs/agent/agent.ts](docs/agent/agent.ts)
- [docs/agent/channels/eve.ts](docs/agent/channels/eve.ts)
- [docs/agent/instructions.md](docs/agent/instructions.md)
- [docs/agent/lib/docs-search.ts](docs/agent/lib/docs-search.ts)
- [docs/agent/lib/docs.ts](docs/agent/lib/docs.ts)
- [docs/agent/lib/safety.ts](docs/agent/lib/safety.ts)
- [docs/agent/tools/search_docs.ts](docs/agent/tools/search_docs.ts)
- [docs/app/(home)/docs/[[...slug]]/page.tsx](docs/app/(home)/docs/[[...slug]]/page.tsx)
- [docs/app/(home)/toolkits/layout.tsx](docs/app/(home)/toolkits/layout.tsx)
- [docs/app/api/docs-agent/eager-search/route.ts](docs/app/api/docs-agent/eager-search/route.ts)
- [docs/app/api/feedback/route.ts](docs/app/api/feedback/route.ts)
- [docs/app/api/search/route.ts](docs/app/api/search/route.ts)
- [docs/app/llms-full.txt/route.ts](docs/app/llms-full.txt/route.ts)
- [docs/app/llms.mdx/[[...slug]]/route.ts](docs/app/llms.mdx/[[...slug]]/route.ts)
- [docs/app/llms.txt/route.ts](docs/app/llms.txt/route.ts)
- [docs/components/ai-tools-banner.tsx](docs/components/ai-tools-banner.tsx)
- [docs/components/ask-ai-button.tsx](docs/components/ask-ai-button.tsx)
- [docs/components/custom-search-dialog.tsx](docs/components/custom-search-dialog.tsx)
- [docs/components/docs-hero-v2.tsx](docs/components/docs-hero-v2.tsx)
- [docs/components/docs-hero.tsx](docs/components/docs-hero.tsx)
- [docs/components/eve-chat.tsx](docs/components/eve-chat.tsx)
- [docs/components/feedback.tsx](docs/components/feedback.tsx)
- [docs/components/home-auth-diagram.tsx](docs/components/home-auth-diagram.tsx)
- [docs/components/home-features.tsx](docs/components/home-features.tsx)
- [docs/components/home-resources.tsx](docs/components/home-resources.tsx)
- [docs/components/home-shared.ts](docs/components/home-shared.ts)
- [docs/components/page-actions.tsx](docs/components/page-actions.tsx)
- [docs/content/docs/authentication/custom-app-vs-managed-app.mdx](docs/content/docs/authentication/custom-app-vs-managed-app.mdx)
- [docs/content/docs/authentication/index.mdx](docs/content/docs/authentication/index.mdx)
- [docs/content/docs/authentication/managed-auth-for-custom-tools.mdx](docs/content/docs/authentication/managed-auth-for-custom-tools.mdx)
- [docs/content/docs/authentication/meta.json](docs/content/docs/authentication/meta.json)
- [docs/content/docs/b2b-agents.mdx](docs/content/docs/b2b-agents.mdx)
- [docs/content/docs/extending-sessions/custom-tools-and-toolkits.mdx](docs/content/docs/extending-sessions/custom-tools-and-toolkits.mdx)
- [docs/content/docs/extending-sessions/proxy-execute.mdx](docs/content/docs/extending-sessions/proxy-execute.mdx)
- [docs/content/kb/guide/platform-production-readiness.mdx](docs/content/kb/guide/platform-production-readiness.mdx)
- [docs/content/toolkits/managed-auth.mdx](docs/content/toolkits/managed-auth.mdx)
- [docs/lib/create-docs-page.tsx](docs/lib/create-docs-page.tsx)
- [docs/lib/search-index.ts](docs/lib/search-index.ts)
- [docs/lib/toolkit-count.ts](docs/lib/toolkit-count.ts)
- [docs/scripts/check-docs-parity.ts](docs/scripts/check-docs-parity.ts)
- [docs/scripts/sync-algolia-search.ts](docs/scripts/sync-algolia-search.ts)
- [docs/scripts/test-algolia-search.ts](docs/scripts/test-algolia-search.ts)
- [docs/source.config.ts](docs/source.config.ts)
- [docs/tests/fixtures/semantic-parity.ts](docs/tests/fixtures/semantic-parity.ts)
- [docs/tests/integration/changelog-discovery.test.ts](docs/tests/integration/changelog-discovery.test.ts)
- [docs/tests/integration/semantic-parity.test.ts](docs/tests/integration/semantic-parity.test.ts)
- [docs/tests/static/changelog-discovery.test.ts](docs/tests/static/changelog-discovery.test.ts)
- [docs/tests/static/eve-agent-fetch.test.ts](docs/tests/static/eve-agent-fetch.test.ts)
- [docs/tests/static/eve-agent-model-errors.test.ts](docs/tests/static/eve-agent-model-errors.test.ts)
- [docs/tests/static/eve-safety.test.ts](docs/tests/static/eve-safety.test.ts)
- [docs/tests/static/semantic-parity.test.ts](docs/tests/static/semantic-parity.test.ts)

</details>



## Purpose and Scope

This page documents Composio's dual-audience architecture for AI assistance within the documentation system:
1. **AI Agents & LLM Consumers** — Dedicated context routes (`/llms.txt`, `/llms-full.txt`, and `/llms.mdx/[[...slug]]/route.ts`) that serve structured, clean Markdown stripped of JSX components, tailored for automated ingestion.
2. **Human Users & Interactive Workflows** — Real-time Algolia-powered search via `CustomSearchDialog`, the embedded Ask AI chat widget (`toggleEveChat`) with keyboard shortcuts (`Cmd+I` / `Ctrl+I`), and navigation banners (`AIToolsBanner`, `PageActions`).

---

## LLM Context Endpoints & Route Handlers

The documentation site provides server-side route handlers that serialize Fumadocs MDX collections, OpenAPI specifications, and dynamic API data into raw Markdown for LLMs.

| Route Pattern | Source Handler | Purpose |
|---------------|----------------|---------|
| `/llms.txt` | [docs/app/llms.txt/route.ts:7]() | Curated routing map and entry point for LLM crawlers. |
| `/llms-full.txt` | [docs/app/llms-full.txt/route.ts:138]() | Concatenated complete text of all documentation, reference, toolkits, and knowledge base pages. |
| `/llms.mdx/[[...slug]]` | [docs/app/llms.mdx/[[...slug]]/route.ts:1]() | Dynamic route handler rendering individual documentation pages or live toolkit/API specifications into clean Markdown. |

### Route: `/llms.txt` (Curated Map)

The `/llms.txt` route exposes a structured markdown index pointing agents to key guides, provider documentation, and session SDK references without overwhelming token windows.

```mermaid
graph TB
    Agent["AI Agent / LLM Consumer"] --> Route["GET /llms.txt<br/>docs/app/llms.txt/route.ts:7"]
    Route --> Providers["PROVIDERS['ai-sdks']<br/>docs/app/llms.txt/route.ts:9"]
    Route --> Count["TOOLKIT_COUNT_LABEL<br/>docs/app/llms.txt/route.ts:1"]
    Route --> Response["text/plain Response<br/>Markdown Navigation Map"]
```

**Key Implementation Details:**
- [docs/app/llms.txt/route.ts:7-80]() — Defines the `GET` route handler, embedding curated links to quickstarts, authentication guides, B2B agents, and provider guides (`OpenAI`, `Anthropic`).
- [docs/app/llms.txt/route.ts:17]() — Enforces session-based SDK usage and distinguishes between Composio Platform vs. Composio For You workflows.

Sources: [docs/app/llms.txt/route.ts:1-81]()

### Route: `/llms-full.txt` (Complete Documentation Archive)

The `/llms-full.txt` route compiles the entire documentation repository into a single unified context stream ordered by the Fumadocs sidebar tree.

```mermaid
graph TB
    Consumer["LLM Consumer"] --> Route["GET /llms-full.txt<br/>docs/app/llms-full.txt/route.ts:138"]
    Route --> Tree["source.pageTree<br/>docs/app/llms-full.txt/route.ts:140"]
    Route --> Filter["collectLegacyUrls()<br/>docs/app/llms-full.txt/route.ts:88"]
    Route --> Order["orderDocPages()<br/>docs/app/llms-full.txt/route.ts:112"]
    Route --> Text["getTextForPages()<br/>docs/app/llms-full.txt/route.ts:123"]
    Text --> LLMText["getLLMText()<br/>docs/lib/source.ts:11"]
    LLMText --> Response["text/plain Response<br/>Full Concatenated Markdown"]
```

**Key Implementation Details:**
- [docs/app/llms-full.txt/route.ts:49-70]() — `collectPageUrls()` walks the Fumadocs page tree nodes (`PageNode`, `FolderNode`) to preserve sidebar ordering.
- [docs/app/llms-full.txt/route.ts:88-106]() — `collectLegacyUrls()` detects deprecated or legacy sections (e.g., v3.0 REST API or legacy direct execution guides) and prunes them from default agent context.
- [docs/app/llms-full.txt/route.ts:138-197]() — Gathers pages from `source`, `knowledgeBaseSource`, `examplesSource`, `referenceSource`, and `toolkitsSource`, joining them with `---` dividers and appending session guardrails [docs/app/llms-full.txt/route.ts:169]().

Sources: [docs/app/llms-full.txt/route.ts:1-197]()

---

## Algolia Search Sync & CustomSearchDialog

For human users, search is powered by Algolia with client-side insights tracking, backed by a first-party sync script that indexes MDX collections, OpenAPI endpoints, and toolkit schemas.

```mermaid
graph TB
    User["User Types Query"] --> Dialog["CustomSearchDialog<br/>docs/components/custom-search-dialog.tsx:137"]
    Dialog --> Client["liteClient<br/>docs/components/custom-search-dialog.tsx:163"]
    Client --> Algolia["Algolia Index<br/>docs_composio"]
    Algolia --> Insights["search-insights (aa)<br/>docs/components/custom-search-dialog.tsx:6"]
    Insights --> Analytics["Docs Search Results Viewed / Clicked"]
```

**Key Implementation Details:**
- [docs/components/custom-search-dialog.tsx:137-228]() — `CustomSearchDialog` initializes the Algolia `liteClient` using environment variables (`NEXT_PUBLIC_ALGOLIA_APP_ID`, `NEXT_PUBLIC_ALGOLIA_SEARCH_API_KEY`) with fallback to Fumadocs server search (`/api/search`) [docs/app/api/search/route.ts:1]().
- [docs/components/custom-search-dialog.tsx:146-155]() — `ensureAlgoliaInsights()` initializes `search-insights` (`aa`) with cookie tracking.
- [docs/components/custom-search-dialog.tsx:212-217]() — Dispatches `viewedObjectIDs` analytics events (`Docs Search Results Viewed`) on search execution.
- [docs/README.md:88-110]() — Explains the CLI sync script workflow (`bun run sync:search`) which builds records directly from content collections without requiring a remote web crawler.

Sources: [docs/components/custom-search-dialog.tsx:1-228](), [docs/app/api/search/route.ts:1-8](), [docs/README.md:88-111]()

---

## Ask AI Widget & Keyboard Shortcuts

The documentation UI features an embedded Ask AI assistant controlled via global store actions and keyboard shortcuts.

```mermaid
graph LR
    Key["Keyboard Shortcut (Cmd+I / Ctrl+I)<br/>docs/components/ask-ai-button.tsx:32"] --> Handler["handleKeyDown()<br/>docs/components/ask-ai-button.tsx:32"]
    Button["Ask AI Button<br/>docs/components/ask-ai-button.tsx:73"] --> Toggle["toggleEveChat()<br/>docs/components/eve-chat-store.ts:8"]
    Handler --> Toggle
    Toggle --> Chat["Eve AI Widget State"]
```

**Key Implementation Details:**
- [docs/components/ask-ai-button.tsx:32-37]() — `handleKeyDown()` listens for global `Cmd+I` (Mac) or `Ctrl+I` (Windows/Linux) keyboard events and prevents default browser behavior to trigger `toggleEveChat()`.
- [docs/components/ask-ai-button.tsx:10-22]() — `detectMac()` safely checks `navigator.userAgentData` or `navigator.platform` to render the correct modifier key (`⌘` vs `Ctrl`).
- [docs/components/ask-ai-button.tsx:47-88]() — `SearchAndAskAI` renders a side-by-side search trigger and an orange-accented Ask AI button with shortcut badge hints.

Sources: [docs/components/ask-ai-button.tsx:1-119]()

---

## Page Actions & AI Tools Banner

To facilitate agentic workflows and direct LLM inspection of specific documentation pages, the UI provides context action components.

```mermaid
graph TB
    User["User Interaction"] --> Actions["PageActions Component<br/>docs/components/page-actions.tsx:28"]
    Actions --> FetchMd["Fetch {path}.md<br/>docs/components/page-actions.tsx:66"]
    FetchMd --> Clipboard["navigator.clipboard.writeText()<br/>docs/components/page-actions.tsx:69"]
    Actions --> DeepLink1["Open in ChatGPT<br/>docs/components/page-actions.tsx:57"]
    Actions --> DeepLink2["Open in Claude<br/>docs/components/page-actions.tsx:60"]
    
    Banner["AIToolsBanner Component<br/>docs/components/ai-tools-banner.tsx:39"] --> SkillCmd["npx skills add ComposioHQ/composio<br/>docs/components/ai-tools-banner.tsx:71"]
    Banner --> TxtLinks["Link to /llms.txt & /llms-full.txt<br/>docs/components/ai-tools-banner.tsx:113"]
```

**Key Implementation Details:**
- [docs/components/page-actions.tsx:28-76]() — `PageActions` provides a dropdown allowing users to copy the current page as clean Markdown (`{path}.md`), view raw Markdown, or deep-link directly into ChatGPT or Claude with a prefilled prompt to read the page.
- [docs/components/ai-tools-banner.tsx:39-133]() — `AIToolsBanner` renders an MDX card displaying quick-start commands for agent skill installation (`npx skills add ComposioHQ/composio --skill composio`), CLI shell installation, and direct context links to `/llms.txt` and `/llms-full.txt`.

Sources: [docs/components/page-actions.tsx:1-147](), [docs/components/ai-tools-banner.tsx:1-133]()

---

# Page: Knowledge Base, Changelog & Migration Guides

# Knowledge Base, Changelog & Migration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs-kb-publish.yml](.github/workflows/docs-kb-publish.yml)
- [.github/workflows/docs-python-snippets.yml](.github/workflows/docs-python-snippets.yml)
- [.github/workflows/docs-update-kb.yml](.github/workflows/docs-update-kb.yml)
- [docs/agent-guidance/context/code-examples.md](docs/agent-guidance/context/code-examples.md)
- [docs/content/changelog/01-07-26.mdx](docs/content/changelog/01-07-26.mdx)
- [docs/content/changelog/01-08-26-mcp-api-key-enforcement.mdx](docs/content/changelog/01-08-26-mcp-api-key-enforcement.mdx)
- [docs/content/changelog/01-09-26.mdx](docs/content/changelog/01-09-26.mdx)
- [docs/content/changelog/01-12-26-tool-router-improvements.mdx](docs/content/changelog/01-12-26-tool-router-improvements.mdx)
- [docs/content/changelog/01-14-26-auth-config-patch-semantics.mdx](docs/content/changelog/01-14-26-auth-config-patch-semantics.mdx)
- [docs/content/changelog/01-20-26-file-modifier-anyof-support.mdx](docs/content/changelog/01-20-26-file-modifier-anyof-support.mdx)
- [docs/content/changelog/01-20-26-file-ttl.mdx](docs/content/changelog/01-20-26-file-ttl.mdx)
- [docs/content/changelog/01-21-26-initiate-active-status-filter.mdx](docs/content/changelog/01-21-26-initiate-active-status-filter.mdx)
- [docs/content/changelog/01-22-26-experimental-assistive-prompts.mdx](docs/content/changelog/01-22-26-experimental-assistive-prompts.mdx)
- [docs/content/docs/authentication/managing-multiple-connected-accounts.mdx](docs/content/docs/authentication/managing-multiple-connected-accounts.mdx)
- [docs/content/docs/authentication/manually-authenticating.mdx](docs/content/docs/authentication/manually-authenticating.mdx)
- [docs/content/docs/migration-guide/direct-to-sessions.mdx](docs/content/docs/migration-guide/direct-to-sessions.mdx)
- [docs/content/docs/migration-guide/index.mdx](docs/content/docs/migration-guide/index.mdx)
- [docs/content/docs/migration-guide/mcp-servers-to-sessions.mdx](docs/content/docs/migration-guide/mcp-servers-to-sessions.mdx)
- [docs/content/docs/migration-guide/meta.json](docs/content/docs/migration-guide/meta.json)
- [docs/content/docs/migration-guide/new-sdk.mdx](docs/content/docs/migration-guide/new-sdk.mdx)
- [docs/content/docs/migration-guide/tool-router-beta.mdx](docs/content/docs/migration-guide/tool-router-beta.mdx)
- [docs/content/docs/migration-guide/toolkit-versioning.mdx](docs/content/docs/migration-guide/toolkit-versioning.mdx)
- [docs/content/examples/csv-report-agent.mdx](docs/content/examples/csv-report-agent.mdx)
- [docs/content/examples/custom-tools.mdx](docs/content/examples/custom-tools.mdx)
- [docs/content/examples/email-triggered-agent.mdx](docs/content/examples/email-triggered-agent.mdx)
- [docs/content/examples/harness-integration.mdx](docs/content/examples/harness-integration.mdx)
- [docs/content/examples/index.mdx](docs/content/examples/index.mdx)
- [docs/content/examples/meta.json](docs/content/examples/meta.json)
- [docs/content/examples/multiple-accounts.mdx](docs/content/examples/multiple-accounts.mdx)
- [docs/content/examples/restrict-gmail-domain.mdx](docs/content/examples/restrict-gmail-domain.mdx)
- [docs/content/examples/sdk-examples.mdx](docs/content/examples/sdk-examples.mdx)
- [docs/content/kb/guide/mcp-mcp-hermes.mdx](docs/content/kb/guide/mcp-mcp-hermes.mdx)
- [docs/content/kb/guide/mcp-tool-router-sessions.mdx](docs/content/kb/guide/mcp-tool-router-sessions.mdx)
- [docs/content/kb/guide/platform-google-oauth.mdx](docs/content/kb/guide/platform-google-oauth.mdx)
- [docs/content/kb/guide/platform-session-tool-policies.mdx](docs/content/kb/guide/platform-session-tool-policies.mdx)
- [docs/content/kb/guide/toolkits-microsoft-teams.mdx](docs/content/kb/guide/toolkits-microsoft-teams.mdx)
- [docs/content/kb/guide/toolkits-sharepoint.mdx](docs/content/kb/guide/toolkits-sharepoint.mdx)
- [docs/content/toolkits/faq/notion.md](docs/content/toolkits/faq/notion.md)
- [docs/content/toolkits/faq/slack.md](docs/content/toolkits/faq/slack.md)
- [docs/kb/articles/mcp-mcp-hermes.md](docs/kb/articles/mcp-mcp-hermes.md)
- [docs/kb/articles/mcp-tool-router-sessions.md](docs/kb/articles/mcp-tool-router-sessions.md)
- [docs/kb/articles/toolkits-sharepoint.md](docs/kb/articles/toolkits-sharepoint.md)
- [docs/kb/semantic-index.json](docs/kb/semantic-index.json)
- [docs/kb/source/mcp/mcp-hermes/public.md](docs/kb/source/mcp/mcp-hermes/public.md)
- [docs/kb/source/platform/session-tool-policies/public.md](docs/kb/source/platform/session-tool-policies/public.md)
- [docs/lib/kb/support-knowledge.ts](docs/lib/kb/support-knowledge.ts)
- [docs/lib/kb/types.ts](docs/lib/kb/types.ts)
- [docs/scripts/publish-kb-guide.ts](docs/scripts/publish-kb-guide.ts)
- [docs/tests/static/gmail-domain-example.test.ts](docs/tests/static/gmail-domain-example.test.ts)
- [docs/tests/static/kb-import.test.ts](docs/tests/static/kb-import.test.ts)
- [docs/tests/static/kb-publish-workflow.test.ts](docs/tests/static/kb-publish-workflow.test.ts)
- [docs/tests/static/kb-publish.test.ts](docs/tests/static/kb-publish.test.ts)
- [docs/tests/static/kb-update-workflow.test.ts](docs/tests/static/kb-update-workflow.test.ts)
- [docs/tests/static/llms-openapi.test.ts](docs/tests/static/llms-openapi.test.ts)

</details>



## Purpose and Scope
This page details the implementation, data pipelines, and content structures supporting Composio's Knowledge Base (`kb/`), semantic indexing, changelog notification workflows, structured migration guides, example integration content, and AI/agent-guidance systems. It covers how support knowledge is ingested from upstream repositories, embedded, synchronized via GitHub Actions, and surfaced through the documentation and SDK pipelines.

---

## 1. Knowledge Base Semantic Index & Article Pipeline

Composio maintains an automated synchronization and semantic indexing pipeline for support knowledge articles, developer guides, and FAQ content. The pipeline synchronizes content from the upstream repository `ComposioHQ/support-knowledge` into the documentation corpus and constructs a vector semantic index (`docs/kb/semantic-index.json`) using OpenAI embeddings (`text-embedding-3-small`) `[docs/kb/semantic-index.json:1-3]`.

### Data Flow & Automation Workflows
The pipeline is orchestrated via GitHub Actions workflows (such as `.github/workflows/docs-update-kb.yml`) which run on a cron schedule or via `repository_dispatch` events (`support-knowledge-updated`) `[.github/workflows/docs-update-kb.yml:1-10]`.

```mermaid
flowchart TD
    subgraph "Upstream Space"
    SK[("ComposioHQ/support-knowledge")]
    end

    subgraph "CI Pipeline Space"
    WF[".github/workflows/docs-update-kb.yml"]
    RS["scripts/resolve-kb-refresh-source.sh"]
    BI["scripts/build-kb-semantic-index.ts"]
    VR["verify:kb & check:kb-semantic"]
    end

    subgraph "Artifact Space"
    SI["docs/kb/semantic-index.json"]
    CFG["docs/content/kb/"]
    end

    SK -->|repository_dispatch| WF
    WF --> RS
    RS -->|import:kb| CFG
    CFG --> BI
    BI -->|embeddings API| SI
    SI --> VR
```
*Sources: [.github/workflows/docs-update-kb.yml:1-176](), [docs/kb/semantic-index.json:1]() *

---

## 2. Migration Guides Architecture

Migration guides provide structured, step-by-step upgrade paths for developers moving across major architectural shifts in the platform. These guides are maintained as MDX collections under `docs/content/docs/migration-guide/` and managed via a metadata index `[docs/content/docs/migration-guide/meta.json:1-11]`.

### Core Migration Paths
The documentation indexes several primary migration paths:
- **No Auth to Instant**: Moving from shared-access workflows to Instant with existing agents and Sessions `[docs/content/docs/migration-guide/index.mdx:10-14]`.
- **Direct Tools to Sessions**: Transitioning manual tool fetching (`composio.tools.get`) to the unified session model (`composio.create()`), retaining existing auth configs (`ac_...`) and connected accounts (`ca_...`) without re-authentication `[docs/content/docs/migration-guide/direct-to-sessions.mdx:1-50]`.
- **MCP Servers to Sessions**: Moving from per-toolkit server configurations (`composio.mcp.create` / `composio.mcp.generate`) to unified session MCP endpoints (`session.mcp.url`) `[docs/content/docs/migration-guide/mcp-servers-to-sessions.mdx:1-51]`.
- **SDK v1 to v3 (`new-sdk.mdx`)**: Upgrading legacy SDK packages (`composio-core` on PyPI/npm) to current releases (`composio` and `@composio/core`), adopting strict namespacing, `user_id` scoping, nanoid resource prefixes (`ca_`, `ac_`, `ti_`), and framework-agnostic `providers` `[docs/content/docs/migration-guide/new-sdk.mdx:1-67]`.

```mermaid
flowchart LR
    subgraph "Legacy Space"
    D1["composio-core (v1)"]
    M1["composio.mcp.create()"]
    DT["composio.tools.get()"]
    end

    subgraph "Migration Layer"
    MG["docs/content/docs/migration-guide/meta.json"]
    end

    subgraph "Current Session Space"
    C3["composio (v3) / @composio/core"]
    SES["composio.create(user_id, authConfigs)"]
    SMCP["session.mcp.url"]
    end

    D1 --> MG
    M1 -->|mcp-servers-to-sessions| SES
    DT -->|direct-to-sessions| SES
    MG --> C3
    SES --> SMCP
```
*Sources: [docs/content/docs/migration-guide/meta.json:1-11](), [docs/content/docs/migration-guide/new-sdk.mdx:1-67](), [docs/content/docs/migration-guide/direct-to-sessions.mdx:1-50](), [docs/content/docs/migration-guide/mcp-servers-to-sessions.mdx:1-51]()*

---

## 3. Examples & Integration Harness Content

The examples collection (`docs/content/examples/`) provides complete, runnable projects demonstrating how to embed Composio into custom agent loops, orchestrators, and harnesses.

### Bring Your Own Agent Harness Pattern
The `harness-integration.mdx` example illustrates how to wire Composio underneath an existing planner and retrieval index without utilizing agentic meta tools `[docs/content/examples/harness-integration.mdx:1-23]`.

```mermaid
flowchart TD
    subgraph "Your Harness Space"
    PL[Planner]
    INX[Tool Index]
    DISP[Dispatcher]
    end

    subgraph "Composio SDK Space"
    TK["composio.toolkits.get()"]
    AUT["session.authorize(slug)"]
    SCH["tools.getRawComposioTools()"]
    EXE["session.execute(slug, args)"]
    end

    UI([User Settings UI]) -->|list toolkits| TK
    TK --> AUT
    TK --> SCH
    SCH -->|raw schemas| INX
    INX --> PL
    PL --> DISP
    DISP -->|execute tool| EXE
    EXE --> PL
```
*Sources: [docs/content/examples/harness-integration.mdx:1-49](), [docs/content/examples/meta.json:1-25]() *

---

## 4. Changelog Content & Notification Workflows

Composio maintains an immutable changelog catalog under `docs/content/changelog/` tracking SDK updates, schema expansions, tool router enhancements, security patches, and platform features. 

### Changelog Management Structure
- Changelog entries are written in MDX (e.g., `docs/content/changelog/01-20-26-file-modifier-anyof-support.mdx`, `01-14-26-auth-config-patch-semantics.mdx`, `01-08-26-mcp-api-key-enforcement.mdx`).
- Changes are verified during build and test runs to ensure proper frontmatter metadata, schema formatting, and version compatibility.
- Automated workflows check for breaking changes and coordinate notifications when stable API specifications or SDK interfaces are modified.

```mermaid
flowchart TD
    subgraph "Changelog Source Space"
    MDX["docs/content/changelog/*.mdx"]
    end

    subgraph "Verification Space"
    TST["docs/tests/static/"]
    end

    subgraph "Distribution Space"
    DOCS["Next.js Documentation Portal"]
    end

    MDX --> TST
    TST -->|validate frontmatter| DOCS
```
*Sources: [docs/content/changelog/01-20-26-file-modifier-anyof-support.mdx](), [docs/content/changelog/01-14-26-auth-config-patch-semantics.mdx]()*

---

## 5. Agent-Guidance & LLM Context Routing

To facilitate interactions with LLM coding agents and automated development assistants, the repository incorporates specific agent guidance frameworks, semantic markdown exporters, and testing validations (`docs/tests/static/llms-openapi.test.ts`).

### LLM Context Routing & Markdown Generation
- The documentation server exposes dynamic route handlers (`docs/app/llms.mdx/[[...slug]]/route.ts`) that serialize OpenAPI specifications, webhook structures, and tool definitions into clean Markdown suitable for ingestion by AI agents (`/llms.txt`, `/llms-full.txt`).
- Unit tests like `docs/tests/static/llms-openapi.test.ts` validate that OpenAPI pages, organization-level API keys (`x-org-api-key`), and webhook payload schemas are accurately transformed and preserve schema constraints.

```mermaid
flowchart TD
    subgraph "API Spec Space"
    OAS["OpenAPI Bundled Spec"]
    WHS["Webhooks Definitions"]
    end

    subgraph "Transformation Space"
    RT["docs/app/llms.mdx/[[...slug]]/route.ts"]
    TST["docs/tests/static/llms-openapi.test.ts"]
    end

    subgraph "Agent Consumption Space"
    LLM["/llms.txt & /llms-full.txt"]
    end

    OAS --> RT
    WHS --> RT
    RT --> TST
    TST --> LLM
```
*Sources: [docs/tests/static/llms-openapi.test.ts:1-74]()*

---

# Page: Development & Infrastructure

# Development & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/cli-release/references/release-workflow.md](.agents/skills/cli-release/references/release-workflow.md)
- [.agents/skills/python-release/references/release-workflow.md](.agents/skills/python-release/references/release-workflow.md)
- [.agents/skills/repo-guidance/references/repository-workflow.md](.agents/skills/repo-guidance/references/repository-workflow.md)
- [.changeset/README.md](.changeset/README.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)
- [ts/AGENTS.md](ts/AGENTS.md)
- [ts/docs/internal/release.md](ts/docs/internal/release.md)
- [ts/packages/cli-keyring/package.json](ts/packages/cli-keyring/package.json)
- [ts/packages/cli/AGENTS.md](ts/packages/cli/AGENTS.md)
- [ts/packages/cli/CHANGELOG.md](ts/packages/cli/CHANGELOG.md)
- [ts/packages/cli/package.json](ts/packages/cli/package.json)
- [ts/packages/cli/src/cli-main.ts](ts/packages/cli/src/cli-main.ts)
- [ts/packages/experimental/package.json](ts/packages/experimental/package.json)
- [ts/packages/json-schema-to-zod/package.json](ts/packages/json-schema-to-zod/package.json)
- [uv.lock](uv.lock)

</details>



This page provides an overview of the development workflow, build processes, testing strategy, and release mechanisms for the Composio monorepo. It details the tooling and automation that supports development across TypeScript packages, Python packages, and the CLI binary.

For information about the CLI tool architecture itself, see [CLI Tool (@composio/cli)](#5). For documentation system builds, see [Documentation System](#6). For package-specific build configurations, see [TypeScript SDK](#3) and [Python SDK](#4).

## Overview

The Composio repository uses a monorepo structure with parallel TypeScript and Python ecosystems. The development infrastructure supports parallel builds using Turborepo [package.json:21](), version coordination via Changesets [package.json:65](), cross-platform binary compilation using Bun [ts/packages/cli/package.json:24](), multi-runtime testing [package.json:29](), and automated release mechanisms.

```mermaid
graph TB
    subgraph "Developer Workflow [package.json]"
        Dev["Developer"]
        Changeset["pnpm changeset [package.json:65]"]
        Workspace["pnpm-workspace.yaml"]
    end
    
    subgraph "Build System [Turbo]"
        Turbo["turbo build [package.json:21]"]
        TSBuild["tsdown [ts/packages/cli/package.json:41]"]
        PyBuild["uv build [python/pyproject.toml]"]
        CLIBuild["Bun cross-compile [ts/packages/cli/package.json:26]"]
    end
    
    subgraph "Quality & Testing [package.json:29]"
        UnitTests["Vitest / Pytest [package.json:29,52]"]
        E2ETests["turbo test:e2e [package.json:40]"]
        TypeCheck["turbo typecheck [package.json:46]"]
        Lint["oxlint [package.json:49]"]
    end
    
    subgraph "Release Automation [CHANGESET]"
        ChangesetVersion["changeset version [package.json:66]"]
        ChangesetRelease["changeset-release.sh [package.json:67]"]
        BinaryRelease["CLI Binary Build [ts/packages/cli/package.json:24]"]
    end
    
    Dev --> Changeset
    Changeset --> Workspace
    Workspace --> Turbo
    
    Turbo --> TSBuild
    Turbo --> PyBuild
    Turbo --> CLIBuild
    
    TSBuild --> UnitTests
    PyBuild --> UnitTests
    CLIBuild --> E2ETests
    
    UnitTests --> TypeCheck
    E2ETests --> TypeCheck
    TypeCheck --> Lint
    
    Lint --> ChangesetVersion
    ChangesetVersion --> ChangesetRelease
    ChangesetRelease --> BinaryRelease
```
**Monorepo Build & Release Architecture**

Sources: [package.json:21-67](), [pnpm-workspace.yaml:1-25](), [ts/packages/cli/package.json:24-43]()

---

## 7.1. Monorepo Build System & Tooling

The repository is organized as a pnpm workspace for TypeScript packages and a uv workspace for Python packages [pnpm-workspace.yaml:1](), managed via Turborepo caching [package.json:21](). It enforces strict workspace boundaries, shared `tsconfig` configurations, and pre-commit hooks via Husky [package.json:54]() and `lint-staged` [package.json:116](). Toolchain runtime versions are pinned to ensure deterministic builds across developer environments and CI runners.

For details, see [Monorepo Build System & Tooling](#7.1).

Sources: [package.json:20-56](), [pnpm-workspace.yaml:1-83](), [pnpm-lock.yaml:134-232]()

---

## 7.2. Version Management & Release Automation

Release coordination across interdependent TypeScript and Python packages is managed using Changesets [package.json:65]() and automated release controllers (`scripts/sdk-release` and `changeset-release.sh` [package.json:67]()). This mechanism tracks breaking changes and patch updates at the pull request level, generating provenance, release candidates, and batched publications for npm and PyPI.

For details, see [Version Management & Release Automation](#7.2).

Sources: [package.json:65-69](), [python/pyproject.toml:1-79]()

---

## 7.3. CI/CD Pipeline

Continuous integration and deployment are driven by GitHub Actions workflows that execute automated testing, typechecking [package.json:46](), security audits, secret detection, documentation synchronization, and CLI binary packaging [package.json:22](). Additional health checks validate installer shell scripts and issue triage pipelines.

For details, see [CI/CD Pipeline](#7.3).

Sources: [package.json:29-44](), [ts/packages/cli/package.json:24-29]()

```mermaid
graph LR
    subgraph "Triggers & Workflows"
        SDKPush["Push to ts/python"]
        TagPush["Release Tag"]
    end

    subgraph "Actions & Scripts"
        SDKDocs["generate-sdk-docs.yml"]
        DataSync["docs-update-data.yml"]
        TestToolchain["test:toolchain [package.json:34]"]
    end

    subgraph "Repository Verification"
        CheckPeerDeps["check-peer-deps.ts [package.json:57]"]
        ValidateSkills["validate-agent-skills.ts [package.json:60]"]
    end

    SDKPush --> SDKDocs
    TagPush --> DataSync
    SDKDocs --> CheckPeerDeps
    DataSync --> ValidateSkills
    TestToolchain --> CheckPeerDeps
```
**CI/CD Verification and Synchronization Flow**

Sources: [package.json:34-60]()

---

## 7.4. Testing Strategy

Composio implements a multi-layered testing strategy combining Vitest for TypeScript unit tests [package.json:29](), Pytest for Python code, CLI `TestLayer` mocks, and isolated end-to-end (E2E) runtime matrices covering Node.js (ESM/CJS), Cloudflare Workers [package.json:44](), and Deno. Docker-based runners and the `harness/` parity trace tooling validate integration correctness under simulated live conditions.

For details, see [Testing Strategy](#7.4).

Sources: [package.json:29-44](), [ts/packages/cli/package.json:43]()

---

## 7.5. Agent Skills & Repository Guidance

To facilitate AI-assisted coding and automated maintenance, the repository defines strict behavioral guidelines in `AGENTS.md` [ts/packages/cli/AGENTS.md:1]() and houses modular skill packs under `.agents/skills` and `skills/composio`. These resources instruct AI coding agents on build invariants, Effect.ts patterns, required verification commands, and tool routing conventions within the workspace.

For details, see [Agent Skills & Repository Guidance](#7.5).

Sources: [ts/packages/cli/AGENTS.md:1-33](), [package.json:60]()

---

# Page: Monorepo Build System & Tooling

# Monorepo Build System & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/py.audit.yml](.github/workflows/py.audit.yml)
- [.husky/pre-commit](.husky/pre-commit)
- [.prettierrc](.prettierrc)
- [mise.lock](mise.lock)
- [mise.toml](mise.toml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [python/providers/claude_agent_sdk/uv.lock](python/providers/claude_agent_sdk/uv.lock)
- [python/providers/openai/uv.lock](python/providers/openai/uv.lock)
- [python/pyproject.toml](python/pyproject.toml)
- [python/setup.py](python/setup.py)
- [ts/examples/vercel/src/types.ts](ts/examples/vercel/src/types.ts)
- [ts/packages/cli-keyring/package.json](ts/packages/cli-keyring/package.json)
- [ts/packages/cli/AGENTS.md](ts/packages/cli/AGENTS.md)
- [ts/packages/cli/CHANGELOG.md](ts/packages/cli/CHANGELOG.md)
- [ts/packages/cli/package.json](ts/packages/cli/package.json)
- [ts/packages/cli/src/cli-main.ts](ts/packages/cli/src/cli-main.ts)
- [ts/packages/cli/tsconfig.json](ts/packages/cli/tsconfig.json)
- [ts/packages/cli/tsconfig.options.json](ts/packages/cli/tsconfig.options.json)
- [ts/packages/cli/tsconfig.src.json](ts/packages/cli/tsconfig.src.json)
- [ts/packages/cli/tsconfig.test.json](ts/packages/cli/tsconfig.test.json)
- [ts/packages/core/src/utils/version.ts](ts/packages/core/src/utils/version.ts)
- [ts/packages/core/test/utils/version.test.ts](ts/packages/core/test/utils/version.test.ts)
- [ts/packages/core/tsconfig.build.json](ts/packages/core/tsconfig.build.json)
- [ts/packages/experimental/package.json](ts/packages/experimental/package.json)
- [ts/packages/json-schema-to-zod/package.json](ts/packages/json-schema-to-zod/package.json)
- [ts/scripts/create-example.sh](ts/scripts/create-example.sh)
- [ts/scripts/create-provider.sh](ts/scripts/create-provider.sh)
- [tsconfig.base.json](tsconfig.base.json)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document details the monorepo build system, task orchestration, dependency management, toolchain pinning, and quality assurance workflows across the Composio codebase. It covers the dual-ecosystem structure (pnpm for TypeScript packages and uv for Python packages), Turborepo orchestration, mise toolchain pinning, workspace scripts, husky pre-commit hooks, and the shared TypeScript configuration layout.

---

## 1. Monorepo Structure & Workspace Configuration

The Composio repository is organized as a multi-language monorepo supporting both TypeScript (via `pnpm workspaces`) and Python (via `uv` workspace configuration). The workspace definitions and package layouts govern how dependencies are resolved, linked, and built.

```mermaid
graph TB
    subgraph Root["Monorepo Root Workspace"]
        RootPkg["package.json<br/>Root scripts & Turbo config"]
        PnpmWs["pnpm-workspace.yaml<br/>pnpm workspace packages"]
        PnpmLock["pnpm-lock.yaml<br/>Catalog & dependency lockfile"]
        UvLock["uv.lock<br/>Python workspace lockfile"]
    end
    
    subgraph TypeScriptSpace["TypeScript Packages (ts/packages/)"]
        Core["ts/packages/core<br/>@composio/core"]
        CLI["ts/packages/cli<br/>@composio/cli"]
        Builders["ts/packages/ts-builders"]
        JsonZod["ts/packages/json-schema-to-zod"]
        Providers["ts/packages/providers/*"]
    end
    
    subgraph PythonSpace["Python Packages (python/)"]
        PyCore["python/<br/>composio core SDK"]
        PyProviders["python/providers/*"]
    end
    
    RootPkg --> PnpmWs
    PnpmWs --> Core
    PnpmWs --> CLI
    PnpmWs --> Builders
    PnpmWs --> JsonZod
    PnpmWs --> Providers
    PnpmWs --> PyCore
    UvLock --> PyCore
    UvLock --> PyProviders
```

Sources: [package.json:1-19](), [pnpm-workspace.yaml:1-18](), [uv.lock:13-24]()

### Dependency Management & Catalog System

TypeScript dependency versions are strictly managed using pnpm's `catalog` feature defined at the workspace level. This ensures uniform dependency versions (such as `effect`, `zod`, `typescript`, and `tsdown`) across all packages.

| Catalog Dependency | Version Specifier | Target Purpose |
|----------------|-------------------|----------------|
| `typescript` | `^7.0.2` (with `ts6` alias) | TypeScript compiler & language tooling |
| `effect` | `^4.1.0` | Functional effect system for CLI & core services |
| `tsdown` | `^0.23.1` | Fast bundler producing ESM/CJS output |
| `zod` | `^4.5.4` | Runtime schema validation |
| `turbo` | `^2.11.9` | Monorepo build orchestrator |

Sources: [pnpm-workspace.yaml:29-62](), [pnpm-lock.yaml:7-107]()

---

## 2. Turborepo Configuration & Caching

Build orchestration across packages is managed by **Turborepo**. The root `package.json` defines pipeline tasks and filter arguments that coordinate parallel executions while maximizing cache efficiency.

```mermaid
graph LR
    subgraph TurboOrchestration["Turborepo Build Pipeline"]
        TurboBuild["turbo build<br/>Root build script"]
        TurboTest["turbo test<br/>Parallel test execution"]
        TurboType["turbo typecheck<br/>Incremental typechecking"]
    end
    
    subgraph PackageTargets["Workspace Targets"]
        CoreBuild["@composio/core<br/>tsdown build"]
        CLIBuild["@composio/cli<br/>tsdown & binaries"]
        ProviderBuild["@composio/openai<br/>Provider bundling"]
    end
    
    TurboBuild --> CoreBuild
    TurboBuild --> CLIBuild
    TurboBuild --> ProviderBuild
    TurboTest --> CoreBuild
    TurboType --> CLIBuild
```

Sources: [package.json:20-47]()

### Filter Patterns & Execution Flow

Turborepo relies on explicit filters to target specific workspace segments without redundant builds:

| Command Script | Filter Configuration | Action Performed |
|----------------|----------------------|------------------|
| `pnpm run build` | `turbo build` | Builds all packages via dependency graph |
| `pnpm run build:packages` | `turbo build --filter=./ts/packages/**` | Builds TypeScript packages exclusively |
| `pnpm run build:binary` | `turbo build:binary --filter=./ts/packages/cli` | Compiles the `@composio/cli` binary |
| `pnpm run test:e2e` | `turbo test:e2e --filter='@e2e-tests/*'` | Executes end-to-end runtime test suites |

Sources: [package.json:21-44]()

---

## 3. Toolchain Pinning & Mise

The monorepo standardizes developer environments and runtime versions using `mise` toolchain pinning, ensuring exact alignment of Node.js, Python, and package manager binaries across local machines and CI runners.

```mermaid
graph TB
    subgraph Toolchain["Mise Environment Pinning"]
        MiseConfig["mise.toml<br/>Toolchain version specifications"]
        MiseLock["mise.lock<br/>Exact checksum resolution"]
    end
    
    subgraph Runtimes["Pinned Runtimes & CLIs"]
        Node["Node.js<br/>v24.22.1+"]
        Python["Python<br/>>=3.11, <3.16"]
        Bun["Bun<br/>Runtime & test runner"]
        Pnpm["pnpm<br/>v11.8.0"]
    end
    
    MiseConfig --> MiseLock
    MiseLock --> Node
    MiseLock --> Python
    MiseLock --> Bun
    MiseLock --> Pnpm
```

Sources: [package.json:76-82](), [python/pyproject.toml:6]()

---

## 4. Workspace Scripts & Build Execution Flow

The monorepo root and individual package manifests provide specialized scripts for cleaning, building, typechecking, and testing.

```mermaid
sequenceDiagram
    participant Dev as "Developer / CI"
    participant Root as "Root package.json"
    participant Turbo as "Turbo Engine"
    participant CLI as "ts/packages/cli"
    participant Tsdown as "tsdown Bundler"
    
    Dev->>Root: "pnpm run build"
    Root->>Turbo: "turbo build"
    Turbo->>CLI: "Execute build task"
    CLI->>Tsdown: "tsdown (ESM/CJS emit)"
    Tsdown->>CLI: "Output dist/bin.mjs"
    CLI->>CLI: "bun run ./scripts/build-binary.ts"
    Turbo->>Root: "Cache artifacts & complete"
```

Sources: [package.json:20-25](), [ts/packages/cli/package.json:21-48]()

---

## 5. Quality Assurance, Linting & Husky Pre-commit Hooks

Code quality, formatting, and type safety are continuously verified through static analysis tools integrated into Git pre-commit hooks via `husky` and `lint-staged`.

```mermaid
graph TB
    subgraph GitCommit["Git Commit Action"]
        HuskyHook[".husky/pre-commit<br/>Triggers lint-staged"]
    end
    
    subgraph LintStaged["lint-staged Pipeline"]
        TSCheck["ts/packages/**/*.ts<br/>oxlint --fix"]
        PyCheck["python/**/*.py<br/>ruff check & format"]
        BaseConfig["tsdown.config.base.ts<br/>oxlint validation"]
    end
    
    HuskyHook --> LintStaged
    LintStaged --> TSCheck
    LintStaged --> PyCheck
    LintStaged --> BaseConfig
```

Sources: [package.json:116-130]()

### Effect Language Service Diagnostics

For Effect-based packages such as `@composio/cli`, typecheck workflows additionally execute strict diagnostics checking via `lint:effect` to catch unhandled floating effects (`floatingEffect`) and ensure proper runtime resource management.

```bash
# ts/packages/cli/package.json
pnpm --filter @composio/cli run lint:effect
```

Sources: [ts/packages/cli/AGENTS.md:9-10]()

---

## 6. Shared TypeScript & Build Configuration Layout

TypeScript packages share a standardized compilation layout governed by root-level and package-specific `tsconfig*.json` configurations, paired with `tsdown` build configs.

```mermaid
graph TB
    subgraph ConfigFiles["Configuration Hierarchy"]
        BaseTsConfig["tsconfig.base.json<br/>Shared compiler options"]
        SrcTsConfig["ts/packages/cli/tsconfig.src.json<br/>Source compilation"]
        TestTsConfig["ts/packages/cli/tsconfig.test.json<br/>Test suite typechecking"]
        TsdownBase["tsdown.config.base.ts<br/>Bundling configuration"]
    end
    
    subgraph Outputs["Build Outputs"]
        ESM["dist/*.mjs<br/>ESM modules"]
        Types["dist/*.d.mts<br/>TypeScript declarations"]
    end
    
    BaseTsConfig --> SrcTsConfig
    BaseTsConfig --> TestTsConfig
    SrcTsConfig --> ESM
    SrcTsConfig --> Types
    TsdownBase --> ESM
```

Sources: [ts/packages/cli/package.json:45-47](), [package.json:49]()

Sources: [package.json:1-131](), [pnpm-workspace.yaml:1-160](), [ts/packages/cli/package.json:1-99](), [ts/packages/cli/AGENTS.md:1-33]()

---

# Page: Version Management & Release Automation

# Version Management & Release Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/cli-release/references/release-workflow.md](.agents/skills/cli-release/references/release-workflow.md)
- [.agents/skills/python-release/references/release-workflow.md](.agents/skills/python-release/references/release-workflow.md)
- [.agents/skills/repo-guidance/references/repository-workflow.md](.agents/skills/repo-guidance/references/repository-workflow.md)
- [.changeset/README.md](.changeset/README.md)
- [.github/workflows/sdk.release.candidates.yml](.github/workflows/sdk.release.candidates.yml)
- [.github/workflows/sdk.release.lint.yml](.github/workflows/sdk.release.lint.yml)
- [.github/workflows/sdk.release.yml](.github/workflows/sdk.release.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GLOSSARY.md](GLOSSARY.md)
- [python/package.json](python/package.json)
- [scripts/sdk-release/approval.ts](scripts/sdk-release/approval.ts)
- [scripts/sdk-release/artifacts.ts](scripts/sdk-release/artifacts.ts)
- [scripts/sdk-release/batch.ts](scripts/sdk-release/batch.ts)
- [scripts/sdk-release/candidates.ts](scripts/sdk-release/candidates.ts)
- [scripts/sdk-release/channel.ts](scripts/sdk-release/channel.ts)
- [scripts/sdk-release/consumers.ts](scripts/sdk-release/consumers.ts)
- [scripts/sdk-release/lanes.ts](scripts/sdk-release/lanes.ts)
- [scripts/sdk-release/plan.ts](scripts/sdk-release/plan.ts)
- [scripts/sdk-release/provenance.ts](scripts/sdk-release/provenance.ts)
- [scripts/sdk-release/python-metadata.ts](scripts/sdk-release/python-metadata.ts)
- [scripts/sdk-release/registry.ts](scripts/sdk-release/registry.ts)
- [scripts/sdk-release/report.ts](scripts/sdk-release/report.ts)
- [scripts/sdk-release/runtime.ts](scripts/sdk-release/runtime.ts)
- [scripts/sdk-release/source.ts](scripts/sdk-release/source.ts)
- [scripts/sdk-release/state.ts](scripts/sdk-release/state.ts)
- [scripts/sdk-release/validate-python-candidates.py](scripts/sdk-release/validate-python-candidates.py)
- [test/sdk-release-approval.test.ts](test/sdk-release-approval.test.ts)
- [test/sdk-release-artifacts.test.ts](test/sdk-release-artifacts.test.ts)
- [test/sdk-release-batch.test.ts](test/sdk-release-batch.test.ts)
- [test/sdk-release-candidate-pin.test.ts](test/sdk-release-candidate-pin.test.ts)
- [test/sdk-release-consumers.test.ts](test/sdk-release-consumers.test.ts)
- [test/sdk-release-controller-fixture.ts](test/sdk-release-controller-fixture.ts)
- [test/sdk-release-plan.test.ts](test/sdk-release-plan.test.ts)
- [test/sdk-release-provenance.test.ts](test/sdk-release-provenance.test.ts)
- [test/sdk-release-publication.test.ts](test/sdk-release-publication.test.ts)
- [test/sdk-release-rehearsal.test.ts](test/sdk-release-rehearsal.test.ts)
- [test/sdk-release-request.test.ts](test/sdk-release-request.test.ts)
- [test/sdk-release-state.test.ts](test/sdk-release-state.test.ts)
- [ts/AGENTS.md](ts/AGENTS.md)
- [ts/docs/internal/release.md](ts/docs/internal/release.md)

</details>



This page details the implementation of version management, synchronized provider versioning, Changesets workflows, and the end-to-end automated release pipeline (`scripts/sdk-release`) governing both TypeScript and Python SDK distributions in the Composio monorepo.

Sources: [.github/workflows/sdk.release.yml:1-14](), [CONTRIBUTING.md:1-3](), [AGENTS.md:102-109]()

---

## 1. Changesets Workflow & Workspace Versioning

The TypeScript workspace uses `@changesets/cli` to track intent-to-change and coordinate version increments across `@composio/core` and provider packages (`@composio/openai`, `@composio/anthropic`, etc.).

### Changeset Rules & Python Alignment
- **Changesets Creation**: Developers include a Changeset file in `.changeset/*.md` via `pnpm changeset` whenever published SDK behavior changes [.changeset/README.md:1-6]().
- **Synchronized Python Train**: Python core and all supported providers release together [AGENTS.md:104](). Changesets track Python versioning using a private marker package (`@composio/python-sdk`) [.changeset/README.md:6-7]().
- **CLI Isolation**: The CLI (`@composio/cli`) is explicitly excluded from Changesets and uses its own independent binary release process [AGENTS.md:105]., [.changeset/README.md:8]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        DEV_INTENT["Developer submits PR with fix/feature"]
    end

    subgraph "Code Entity Space"
        CS_FILE[".changeset/*.md"]
        CLI_EXEC["pnpm changeset"]
        CORE_PKG["ts/packages/core/package.json"]
        PY_MARKER["@composio/python-sdk"]
    end

    DEV_INTENT -->|Runs| CLI_EXEC
    CLI_EXEC -->|Generates| CS_FILE
    CS_FILE -->|Consumed by| CORE_PKG
    CS_FILE -->|Tracks Python via| PY_MARKER

    style CORE_PKG stroke-width:2px
    style CS_FILE stroke-width:2px
```
Sources: [.changeset/README.md:1-8](), [AGENTS.md:104-105]()

---

## 2. The `sdk-release` Controller Architecture

Releases are fully automated through [.github/workflows/sdk.release.yml]() and controlled by the TypeScript engine under `scripts/sdk-release/`. The system operates across three strict stages: **Request**, **Review**, and **Publish** [.github/workflows/sdk.release.yml:4-14]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        USER_REQ["Maintainer opens [SDK release] issue or dispatches workflow"]
    end

    subgraph "Code Entity Space"
        WF["sdk.release.yml"]
        BATCH["scripts/sdk-release/batch.ts"]
        PREPARE["scripts/sdk-release/prepare.ts"]
        APPROVAL["scripts/sdk-release/approval.ts"]
        REGISTRY["scripts/sdk-release/registry.ts"]
    end

    USER_REQ -->|Triggers| WF
    WF -->|Executes plan| BATCH
    BATCH -->|Builds release patch| PREPARE
    PREPARE -->|Opens PR & runs gate| APPROVAL
    APPROVAL -->|Tags & publishes| REGISTRY

    style BATCH stroke-width:2px
    style APPROVAL stroke-width:2px
    style REGISTRY stroke-width:2px
```
Sources: [.github/workflows/sdk.release.yml:1-42](), [scripts/sdk-release/batch.ts:115-132](), [scripts/sdk-release/approval.ts:153-179]()

### Key Controller Modules

- `scripts/sdk-release/batch.ts`: Handles request parsing, active release detection via `activeRelease`, batch validation, and release PR creation [scripts/sdk-release/batch.ts:58-62, 115-183]().
- `scripts/sdk-release/approval.ts`: Implements `eligibleApproval`, review permissions filtering, and `verifyReleaseGate` checks [scripts/sdk-release/approval.ts:29-43, 69-98, 153-179]().
- `scripts/sdk-release/candidates.ts`: Manages TypeScript package packing (`buildTypescript`) and Python workspace builds (`buildPython`) [scripts/sdk-release/candidates.ts:58-88, 93-117]().
- `scripts/sdk-release/registry.ts`: Reconciles npm and PyPI distributions, verifies provenance via `verifyNpmProvenance` and `verifyPypiProvenance`, and guarantees byte-for-byte fidelity [scripts/sdk-release/registry.ts:39, 185-202]().
- `scripts/sdk-release/report.ts`: Updates the tracking GitHub issue in-place using `showStatus` and manages stage outcomes [scripts/sdk-release/report.ts:39-73, 84-100]().

Sources: [scripts/sdk-release/batch.ts:1-49](), [scripts/sdk-release/approval.ts:1-14](), [scripts/sdk-release/candidates.ts:1-45](), [scripts/sdk-release/registry.ts:1-53](), [scripts/sdk-release/report.ts:1-17]()

---

## 3. Candidate Generation & Smoke Testing

During the **Review** stage, the workflow executes candidate builds (`sdk.release.candidates.yml`) to ensure artifact integrity before human review.

### Build Implementation Details
- **TypeScript Packaging**: `buildTypescript` filters selected packages, runs Turborepo builds, and packs each package into tarballs via `pnpm pack --config.ignore-scripts=true` [scripts/sdk-release/candidates.ts:58-78](). Packed metadata is validated against source `package.json` [scripts/sdk-release/candidates.ts:80-87]().
- **Python Workspace Synchronization**: `buildPython` locks uv dependencies (`uv sync --locked --only-group release`), builds distributions via `make build`, and executes `validate-python-candidates.py` [scripts/sdk-release/candidates.ts:93-111]().

Sources: [scripts/sdk-release/candidates.ts:58-117](), [.github/workflows/sdk.release.candidates.yml]()

---

## 4. Approval Rules & Gate Verification

Before a release PR can be merged and tagged, `verifyReleaseGate` checks the head commit and associated reviews [scripts/sdk-release/approval.ts:153-179]().

### Approval Constraints (`eligibleApproval`)
- **Writer Permissions**: Reviewers must hold `write`, `maintain`, or `admin` repository permissions [scripts/sdk-release/approval.ts:35]().
- **Exclusions**: The PR author and the release requester cannot approve their own release [scripts/sdk-release/approval.ts:30-32]().
- **Commit Binding**: Approvals are strictly bound to the exact head commit (`review.commitId === head`) [scripts/sdk-release/approval.ts:40]().
- **No Blocking Changes**: Any pending `CHANGES_REQUESTED` review by a writer disqualifies the approval state [scripts/sdk-release/approval.ts:37]().

Sources: [scripts/sdk-release/approval.ts:15-43, 153-179]()

---

## 5. Registry Publication & Provenance

Once a release PR is merged and verified, the `tag` job triggers publication.

### Distribution Reconcile & Verification
- **Byte-for-Byte Check**: `verifyOriginalBytes` downloads existing registry artifacts if present and ensures their SHA-256 hash matches the approved candidate byte stream exactly [scripts/sdk-release/registry.ts:124-135]().
- **Provenance Validation**: `verifyNpmProvenance` and `verifyPypiProvenance` confirm that uploaded packages contain cryptographically secure artifact attestations linked directly to `sdk.release.yml` [scripts/sdk-release/registry.ts:39]().
- **Beta Releases**: Beta requests deploy with suffixes (`0.29.0-beta.<run>` on npm, `0.29.0b<run>` on PyPI) and publish to the `next` npm dist-tag, leaving `latest` untouched [ts/docs/internal/release.md:35-41]().

Sources: [scripts/sdk-release/registry.ts:124-135, 185-202](), [ts/docs/internal/release.md:35-43]()

---

## 6. Status Reporting & State Machine

The controller maps all execution outcomes to defined states handled by `scripts/sdk-release/state.ts` and reported via `scripts/sdk-release/report.ts` [scripts/sdk-release/report.ts:39-100]().

| State | Meaning | Issue Action |
| :--- | :--- | :--- |
| `in-review` | The release PR is open and awaiting reviews/checks [ts/docs/internal/release.md:16](). | open [ts/docs/internal/release.md:16]() |
| `publishing` | Merged PR tagged; upload execution in progress [ts/docs/internal/release.md:17](). | open [ts/docs/internal/release.md:17]() |
| `published` | All planned packages successfully served on registries [ts/docs/internal/release.md:18](). | closed [ts/docs/internal/release.md:18]() |
| `failed` | Job failure or cancellation encountered [ts/docs/internal/release.md:19](). | open [ts/docs/internal/release.md:19]() |
| `blocked` | Release merged to `next` but untagged [ts/docs/internal/release.md:22](). | closed [ts/docs/internal/release.md:22]() |

Sources: [ts/docs/internal/release.md:10-26](), [scripts/sdk-release/state.ts]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/cli-release/SKILL.md](.agents/skills/cli-release/SKILL.md)
- [.agents/skills/skill-maintenance/references/skill-format.md](.agents/skills/skill-maintenance/references/skill-format.md)
- [.agents/skills/verify-change/SKILL.md](.agents/skills/verify-change/SKILL.md)
- [.agents/skills/verify-change/references/verification-map.md](.agents/skills/verify-change/references/verification-map.md)
- [.changeset/config.json](.changeset/config.json)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/setup-node-pnpm-bun/action.yml](.github/actions/setup-node-pnpm-bun/action.yml)
- [.github/scripts/cli-release/create-or-resume-draft.sh](.github/scripts/cli-release/create-or-resume-draft.sh)
- [.github/scripts/cli-release/resolve-release-target.sh](.github/scripts/cli-release/resolve-release-target.sh)
- [.github/scripts/cli-release/verify-assets.sh](.github/scripts/cli-release/verify-assets.sh)
- [.github/scripts/install-mise.sh](.github/scripts/install-mise.sh)
- [.github/workflows/agent-substrate.yml](.github/workflows/agent-substrate.yml)
- [.github/workflows/build-cli-binaries.yml](.github/workflows/build-cli-binaries.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/cli.install-health-check.yml](.github/workflows/cli.install-health-check.yml)
- [.github/workflows/cli.test-installation.yml](.github/workflows/cli.test-installation.yml)
- [.github/workflows/client.update.yml](.github/workflows/client.update.yml)
- [.github/workflows/docs-agent-eval.yml](.github/workflows/docs-agent-eval.yml)
- [.github/workflows/docs-check-links.yml](.github/workflows/docs-check-links.yml)
- [.github/workflows/docs-tests.yml](.github/workflows/docs-tests.yml)
- [.github/workflows/docs-typescript-check.yml](.github/workflows/docs-typescript-check.yml)
- [.github/workflows/docs-update-data.yml](.github/workflows/docs-update-data.yml)
- [.github/workflows/docs.changelog-to-docs.yml](.github/workflows/docs.changelog-to-docs.yml)
- [.github/workflows/docs.sdk-change-sync.yml](.github/workflows/docs.sdk-change-sync.yml)
- [.github/workflows/docs.sync-connect-clients.yml](.github/workflows/docs.sync-connect-clients.yml)
- [.github/workflows/issue-triage.yml](.github/workflows/issue-triage.yml)
- [.github/workflows/py.check.yaml](.github/workflows/py.check.yaml)
- [.github/workflows/py.release.yml](.github/workflows/py.release.yml)
- [.github/workflows/ts.audit.yml](.github/workflows/ts.audit.yml)
- [.github/workflows/ts.build.yml](.github/workflows/ts.build.yml)
- [.github/workflows/ts.release.yml](.github/workflows/ts.release.yml)
- [.github/workflows/ts.test.yml](.github/workflows/ts.test.yml)
- [.github/workflows/ts.typecheck.yml](.github/workflows/ts.typecheck.yml)
- [INSTALL.md](INSTALL.md)
- [docs/content/changelog/07-31-26-installer.mdx](docs/content/changelog/07-31-26-installer.mdx)
- [docs/content/changelog/08-05-26-installer-shell-default.mdx](docs/content/changelog/08-05-26-installer-shell-default.mdx)
- [docs/content/docs/cli.mdx](docs/content/docs/cli.mdx)
- [docs/tests/static/docs-data-workflow.test.ts](docs/tests/static/docs-data-workflow.test.ts)
- [install.sh](install.sh)
- [install/bash.sh](install/bash.sh)
- [install/fish.sh](install/fish.sh)
- [install/zsh.sh](install/zsh.sh)
- [scripts/agent-profiles.json](scripts/agent-profiles.json)
- [scripts/update-composio-client.ts](scripts/update-composio-client.ts)
- [test/composio-client-update.test.ts](test/composio-client-update.test.ts)
- [test/install-sh-release-resolution.test.sh](test/install-sh-release-resolution.test.sh)
- [test/install-sh-uninstall-snippet.test.sh](test/install-sh-uninstall-snippet.test.sh)
- [test/issue-triage.test.ts](test/issue-triage.test.ts)
- [test/mise-bun-pin.test.ts](test/mise-bun-pin.test.ts)
- [test/release-workflow.test.ts](test/release-workflow.test.ts)
- [ts/scripts/changeset-release.sh](ts/scripts/changeset-release.sh)
- [tsconfig.agent-workflow.json](tsconfig.agent-workflow.json)

</details>



This document describes the GitHub Actions workflows that automate building, testing, linting, auditing, issue triage, and releasing packages in the Composio monorepo. The pipeline handles multiple operational streams: core tests and typechecking, CLI cross-compilation and install health checks, documentation sync and AI agent evals, issue triage automation, client update automation, and SDK/CLI release publishing.

For details about the build system and monorepo tooling, see page 7.1. For version management strategies, see page 7.2. For testing infrastructure details, see page 7.4.

## Overview

The CI/CD pipeline orchestrates development checks, releases, and automation via GitHub Actions workflows:

| Workflow | Purpose | Trigger | Key Actions |
|----------|---------|---------|-------------|
| `build-cli-binaries.yml` | Build and release CLI binaries | Push to `next` (CLI paths), manual dispatch | Cross-platform Bun compilation, checksums, GitHub Release creation |
| `cli.test-installation.yml` | Validate installer scripts and shell setup | Push to tags, PRs (install paths), manual dispatch | Unit tests (`test/install-sh-release-resolution.test.sh`), multi-OS/shell integration tests |
| `docs-update-data.yml` | Refresh toolkits, OpenAPI, and API index | Schedule (every 5 hours), repo dispatch, manual dispatch | Fetches production API data, updates JSON schemas and markdown indexes |
| `docs-agent-eval.yml` | Run AI agent buildability evals against docs previews | Label added (`run-docs-tests`), Vercel deployment status | Evaluates code generation and documentation usability using isolated agents |
| `docs.sdk-change-sync.yml` | Keep user guides fresh when SDK source changes | Push to `next` (SDK paths), manual dispatch | Claude Code review of SDK diffs against `docs/content/docs/` |
| `docs.sync-connect-clients.yml` | Sync AI client definitions from dashboard repo | Repository dispatch (`dashboard-production-deploy`), manual dispatch | Updates `composio-connect.mdx` and downloads client logos |
| `issue-triage.yml` | Classify and route GitHub issues | Issue opened/edited/labeled, manual dispatch | Claude Sonnet classification into categories (`ts`, `py`, `cli`, `docs`, `support`, etc.) |
| `ts.release.yml` | Publish TypeScript packages to npm | Push to `main`/`next`, manual dispatch | Changesets validation, build, npm publish, Slack notifications |
| `py.release.yml` | Publish Python packages to PyPI | Tag push (`py@*`), manual dispatch | uv build and pypa/gh-action-pypi-publish |

Sources: [.github/workflows/build-cli-binaries.yml:1-25](), [.github/workflows/cli.test-installation.yml:1-35](), [.github/workflows/docs-update-data.yml:1-15](), [.github/workflows/docs-agent-eval.yml:23-35](), [.github/workflows/docs.sdk-change-sync.yml:1-12](), [.github/workflows/issue-triage.yml:1-13](), [.github/workflows/ts.release.yml:1-8]()

## CI/CD Pipeline Architecture

```mermaid
graph TB
    subgraph "Triggers"
        PUSH["Push / PR / Schedule / Dispatch"]
    end
    
    subgraph "Workflows"
        TEST["Test & Audit<br/>ts.test.yml / py.check.yaml"]
        CLI["CLI Pipeline<br/>build-cli-binaries.yml<br/>cli.test-installation.yml"]
        DOCS["Docs & Evals<br/>docs-update-data.yml<br/>docs-agent-eval.yml<br/>docs.sdk-change-sync.yml"]
        TRIAGE["Triage & Connect<br/>issue-triage.yml<br/>docs.sync-connect-clients.yml"]
        REL["Releases<br/>ts.release.yml<br/>py.release.yml"]
    end
    
    PUSH --> TEST
    PUSH --> CLI
    PUSH --> DOCS
    PUSH --> TRIAGE
    PUSH --> REL
```

Sources: [.github/workflows/build-cli-binaries.yml:1-25](), [.github/workflows/issue-triage.yml:1-13](), [.github/workflows/docs-update-data.yml:1-15]()

---

## CLI Binary Release & Installation Health Checks

The CLI binary release workflow [`build-cli-binaries.yml`]() compiles standalone binaries for multiple architectures, packages them into zip archives, and publishes them alongside verification scripts and installation tests.

### Installation Script & Testing Architecture

The CLI installation system relies on a POSIX-compliant shell installer [`install.sh`](). It supports macOS and Linux platforms (Windows requires WSL) and handles shell configuration (`zsh`, `bash`, `fish`) [.github/workflows/build-cli-binaries.yml:197-208](), [docs/content/docs/cli.mdx:15-24]().

```mermaid
graph TD
    INSTALL_SH["install.sh"] --> DETECT["detect_target()<br/>Determine OS & Architecture"]
    DETECT --> RESOLVE["resolve_latest_cli_release()<br/>GitHub Releases API"]
    RESOLVE --> DOWNLOAD["curl_download()<br/>Fetch composio-*.zip"]
    DOWNLOAD --> EXTRACT["Extract to ~/.composio<br/>Symlink to ~/.local/bin/composio"]
    EXTRACT --> SHELL_SETUP["Configure Shell RC Files<br/>(zsh, bash, fish)"]
    SHELL_SETUP --> PLUGINS["composio setup --target auto<br/>Agent Plugin Registration"]
```

The installation test suite [`cli.test-installation.yml`]() runs unit tests against release resolution logic, atomic replacements, and uninstall snippets (`test/install-sh-release-resolution.test.sh`), followed by integration tests across a multi-OS matrix (`ubuntu-22.04`, `ubuntu-latest`, `macos-14`, `macos-15`, and ARM runners) [.github/workflows/cli.test-installation.yml:37-105]().

Sources: [install.sh:1-110](), [test/install-sh-release-resolution.test.sh:1-50](), [.github/workflows/cli.test-installation.yml:37-105]()

---

## Documentation Automation & AI Evals

Documentation maintenance is heavily automated using scheduled data syncs, AI-driven change syncs, and agent buildability evaluations.

### Data Sync & OpenAPI Generation

The `docs-update-data.yml` workflow runs on a 5-hour cron schedule or via repository dispatches (`apollo-production-deploy`, `mercury-production-deploy`) [.github/workflows/docs-update-data.yml:4-8](). It executes:
1. `bun run generate:toolkits` to refresh toolkit catalogs [docs/content/docs/cli.mdx:112-113]().
2. `bun run scripts/fetch-openapi.mjs` to fetch updated OpenAPI specs [docs/content/docs/cli.mdx:115-116]().
3. `bun run generate:api-index` and `generate:meta-tools` [docs/content/docs/cli.mdx:118-122]().
4. `bun scripts/verify-kb.ts` to check knowledge base link validity and source pinning against refreshed data [.github/workflows/docs-update-data.yml:128-145]().

### AI Agent Evals & SDK Sync

- **Docs Agent Eval (`docs-agent-eval.yml`)**: Triggered when a pull request is labeled with `run-docs-tests`. A deterministic router selects the evaluation mode (Smoke vs. Deep), and isolated agents test the documentation preview hosted on Vercel [.github/workflows/docs-agent-eval.yml:1-48]().
- **SDK Change Sync (`docs.sdk-change-sync.yml`)**: Triggered on pushes to `next` affecting core, CLI, or provider source code. It computes an SDK diff (`/tmp/sdk-diff.patch`) and invokes Claude Code via `anthropics/claude-code-action` to automatically update stale user guides, FAQs, and examples [.github/workflows/docs.sdk-change-sync.yml:1-85]().
- **Connect Clients Sync (`docs.sync-connect-clients.yml`)**: Syncs AI client definitions and metadata from `ComposioHQ/composio_dashboard` upon production deployment dispatches [.github/workflows/docs.sync-connect-clients.yml:1-80]().

Sources: [.github/workflows/docs-update-data.yml:1-145](), [.github/workflows/docs-agent-eval.yml:1-50](), [.github/workflows/docs.sdk-change-sync.yml:1-85](), [.github/workflows/docs.sync-connect-clients.yml:1-80]()

---

## Issue Triage Automation

The `issue-triage.yml` workflow automatically classifies and routes newly opened or labeled GitHub issues [.github/workflows/issue-triage.yml:1-13]().

```mermaid
graph TD
    ISSUE_EVENT["Issue Opened / Labeled"] --> AUTH["authorize job<br/>Verify maintainer write permissions"]
    AUTH -->|Allowed| CLASSIFY["classify job<br/>Claude Sonnet Analysis"]
    CLASSIFY --> SCHEMA["Strict JSON Output Schema:<br/>- category (ts, py, cli, docs, support, etc.)<br/>- is_bug (boolean)<br/>- requires_support (boolean)<br/>- reason<br/>- should_comment"]
    SCHEMA --> ROUTE["Apply Labels & Assign Teams"]
```

To prevent prompt injection, issue titles and bodies are treated as untrusted JSON data inside the Claude Sonnet system prompt, ensuring instructions within issue descriptions cannot override routing rules [.github/workflows/issue-triage.yml:60-120]().

Sources: [.github/workflows/issue-triage.yml:1-130]()

---

## SDK Release Workflows

- **TypeScript SDK Release (`ts.release.yml`)**: Runs on pushes to `main`/`next`. It validates Changesets (`pnpm validate:changesets`), builds packages (`pnpm run build:packages`), and uses `changesets/action` to create release PRs and publish packages to npm, dispatching Slack notifications upon success [.github/workflows/ts.release.yml:1-120]().
- **Python SDK Release (`py.release.yml`)**: Triggered on `py@*` tags or manual dispatches. It sets up `uv`, builds wheel distributions (`uv build`), and publishes to PyPI using `pypa/gh-action-pypi-publish`.

Sources: [.github/workflows/ts.release.yml:1-120]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/python-testing/references/nox-make.md](.agents/skills/python-testing/references/nox-make.md)
- [.github/actions/build-e2e-image/action.yml](.github/actions/build-e2e-image/action.yml)
- [.github/workflows/ci.prewarm-e2e-images.yml](.github/workflows/ci.prewarm-e2e-images.yml)
- [.github/workflows/py.test.yml](.github/workflows/py.test.yml)
- [.github/workflows/ts.test-e2e.yml](.github/workflows/ts.test-e2e.yml)
- [docs/content/changelog/10-20-26-python-provider-free-form-arguments.mdx](docs/content/changelog/10-20-26-python-provider-free-form-arguments.mdx)
- [python/noxfile.py](python/noxfile.py)
- [python/providers/autogen/composio_autogen/provider.py](python/providers/autogen/composio_autogen/provider.py)
- [python/providers/google_adk/composio_google_adk/provider.py](python/providers/google_adk/composio_google_adk/provider.py)
- [python/providers/openai_agents/composio_openai_agents/provider.py](python/providers/openai_agents/composio_openai_agents/provider.py)
- [python/providers/openai_agents/tests/test_openai_agents_provider.py](python/providers/openai_agents/tests/test_openai_agents_provider.py)
- [python/scripts/bump.py](python/scripts/bump.py)
- [python/tests/test_provider.py](python/tests/test_provider.py)
- [python/tests/test_provider_ref_contract.py](python/tests/test_provider_ref_contract.py)
- [toolchain-versions.json](toolchain-versions.json)
- [ts/e2e-tests/README.md](ts/e2e-tests/README.md)
- [ts/e2e-tests/_utils/Dockerfile.cli](ts/e2e-tests/_utils/Dockerfile.cli)
- [ts/e2e-tests/_utils/Dockerfile.install](ts/e2e-tests/_utils/Dockerfile.install)
- [ts/e2e-tests/_utils/Dockerfile.node](ts/e2e-tests/_utils/Dockerfile.node)
- [ts/e2e-tests/_utils/README.md](ts/e2e-tests/_utils/README.md)
- [ts/e2e-tests/_utils/package.json](ts/e2e-tests/_utils/package.json)
- [ts/e2e-tests/_utils/scripts/docker-build.ts](ts/e2e-tests/_utils/scripts/docker-build.ts)
- [ts/e2e-tests/_utils/src/config.ts](ts/e2e-tests/_utils/src/config.ts)
- [ts/e2e-tests/_utils/src/const.ts](ts/e2e-tests/_utils/src/const.ts)
- [ts/e2e-tests/_utils/src/e2e.ts](ts/e2e-tests/_utils/src/e2e.ts)
- [ts/e2e-tests/_utils/src/image-lifecycle.ts](ts/e2e-tests/_utils/src/image-lifecycle.ts)
- [ts/e2e-tests/_utils/src/index.ts](ts/e2e-tests/_utils/src/index.ts)
- [ts/e2e-tests/_utils/src/runner.ts](ts/e2e-tests/_utils/src/runner.ts)
- [ts/e2e-tests/_utils/src/sanitize.ts](ts/e2e-tests/_utils/src/sanitize.ts)
- [ts/e2e-tests/_utils/src/types.ts](ts/e2e-tests/_utils/src/types.ts)
- [ts/e2e-tests/_utils/src/volume.ts](ts/e2e-tests/_utils/src/volume.ts)
- [ts/e2e-tests/runtimes/node/cjs-basic/README.md](ts/e2e-tests/runtimes/node/cjs-basic/README.md)
- [ts/e2e-tests/runtimes/node/cjs-basic/e2e.test.ts](ts/e2e-tests/runtimes/node/cjs-basic/e2e.test.ts)
- [ts/e2e-tests/runtimes/node/esm-basic/README.md](ts/e2e-tests/runtimes/node/esm-basic/README.md)
- [ts/e2e-tests/runtimes/node/esm-basic/e2e.test.ts](ts/e2e-tests/runtimes/node/esm-basic/e2e.test.ts)
- [ts/e2e-tests/runtimes/node/json-schema-to-zod-v3/README.md](ts/e2e-tests/runtimes/node/json-schema-to-zod-v3/README.md)
- [ts/e2e-tests/runtimes/node/json-schema-to-zod-v3/e2e.test.ts](ts/e2e-tests/runtimes/node/json-schema-to-zod-v3/e2e.test.ts)
- [ts/e2e-tests/runtimes/node/json-schema-to-zod-v4/README.md](ts/e2e-tests/runtimes/node/json-schema-to-zod-v4/README.md)
- [ts/e2e-tests/runtimes/node/json-schema-to-zod-v4/e2e.test.ts](ts/e2e-tests/runtimes/node/json-schema-to-zod-v4/e2e.test.ts)
- [ts/e2e-tests/runtimes/node/mastra-tool-router-zod-v3/e2e.test.ts](ts/e2e-tests/runtimes/node/mastra-tool-router-zod-v3/e2e.test.ts)
- [ts/e2e-tests/runtimes/node/mastra-tool-router-zod-v4/e2e.test.ts](ts/e2e-tests/runtimes/node/mastra-tool-router-zod-v4/e2e.test.ts)
- [ts/e2e-tests/runtimes/node/openai-zod4-compat/README.md](ts/e2e-tests/runtimes/node/openai-zod4-compat/README.md)
- [ts/e2e-tests/runtimes/node/openai-zod4-compat/e2e.test.ts](ts/e2e-tests/runtimes/node/openai-zod4-compat/e2e.test.ts)
- [ts/e2e-tests/runtimes/node/openai-zod4-compat/fixtures/index.mjs](ts/e2e-tests/runtimes/node/openai-zod4-compat/fixtures/index.mjs)
- [ts/e2e-tests/runtimes/node/openai-zod4-compat/fixtures/package.json](ts/e2e-tests/runtimes/node/openai-zod4-compat/fixtures/package.json)
- [ts/e2e-tests/runtimes/node/openai-zod4-compat/package.json](ts/e2e-tests/runtimes/node/openai-zod4-compat/package.json)
- [ts/e2e-tests/runtimes/node/typescript-mjs-import-nodenext/README.md](ts/e2e-tests/runtimes/node/typescript-mjs-import-nodenext/README.md)
- [ts/e2e-tests/runtimes/node/typescript-mjs-import-nodenext/e2e.test.ts](ts/e2e-tests/runtimes/node/typescript-mjs-import-nodenext/e2e.test.ts)
- [ts/e2e-tests/runtimes/node/typescript-mjs-import-nodenext/fixtures/index.mjs](ts/e2e-tests/runtimes/node/typescript-mjs-import-nodenext/fixtures/index.mjs)
- [ts/packages/cli/README.md](ts/packages/cli/README.md)
- [ts/packages/cli/src/commands/index.ts](ts/packages/cli/src/commands/index.ts)
- [ts/packages/cli/src/commands/root-help.ts](ts/packages/cli/src/commands/root-help.ts)
- [ts/packages/cli/src/effects/create-tool-router-session.ts](ts/packages/cli/src/effects/create-tool-router-session.ts)
- [ts/packages/cli/src/models/toolkits.ts](ts/packages/cli/src/models/toolkits.ts)
- [ts/packages/cli/src/services/composio-clients-cached.ts](ts/packages/cli/src/services/composio-clients-cached.ts)
- [ts/packages/cli/src/services/composio-clients.ts](ts/packages/cli/src/services/composio-clients.ts)
- [ts/packages/cli/src/services/tools-executor.ts](ts/packages/cli/src/services/tools-executor.ts)
- [ts/packages/cli/test/__utils__/services/test-layer.ts](ts/packages/cli/test/__utils__/services/test-layer.ts)
- [ts/packages/cli/test/__utils__/services/toolkits-repository-stub.ts](ts/packages/cli/test/__utils__/services/toolkits-repository-stub.ts)
- [ts/packages/cli/test/src/commands/$default.cmd.test.ts](ts/packages/cli/test/src/commands/$default.cmd.test.ts)
- [ts/packages/cli/test/src/commands/root-help-consistency.test.ts](ts/packages/cli/test/src/commands/root-help-consistency.test.ts)
- [ts/packages/cli/test/src/services/composio-client-singleton.test.ts](ts/packages/cli/test/src/services/composio-client-singleton.test.ts)
- [ts/packages/cli/test/src/services/composio-clients-cached.test.ts](ts/packages/cli/test/src/services/composio-clients-cached.test.ts)
- [ts/packages/core/test/providers/refContract.test.ts](ts/packages/core/test/providers/refContract.test.ts)
- [ts/packages/core/test/utils/jsonSchema.deref.property.test.ts](ts/packages/core/test/utils/jsonSchema.deref.property.test.ts)
- [ts/packages/providers/openai-agents/test/openai-agents-ref-schemas.test.ts](ts/packages/providers/openai-agents/test/openai-agents-ref-schemas.test.ts)
- [turbo.jsonc](turbo.jsonc)

</details>



This page documents the multi-layered testing strategy used across the Composio monorepo. The testing architecture spans Vitest and Pytest unit tests, advanced mock layers for CLI testing (`TestLayer`), a dockerized end-to-end (E2E) runtime matrix covering Node ESM/CJS and Zod version variants, and automated Python testing workflows.

For details on the CI/CD execution pipeline, see [7.3 CI/CD Pipeline](). For information on the build systems compiling code prior to testing, see [7.1 Monorepo Build System]().

---

## Testing Architecture Overview

The Composio monorepo divides its validation suite into three distinct tiers: unit tests for individual TypeScript and Python packages, integration mock layers for CLI commands, and containerized cross-runtime E2E verification suites.

### System Mapping: Test Space to Code Entities

The following diagram maps high-level testing concepts to their concrete code entities and directories in the repository.

Title: Testing Architecture Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        UnitTests["Unit Tests"]
        E2E["E2E Tests"]
        MockSystem["Mock System"]
        RuntimeMatrix["Runtime Matrix"]
    end

    subgraph "Code Entity Space"
        VitestPytest["Vitest / Pytest"]
        E2E_Dir["ts/e2e-tests/"]
        TestLayer["TestLayer ts/packages/cli/test/__utils__/services/test-layer.ts"]
        Dockerfiles["Dockerfile.node / Dockerfile.cli ts/e2e-tests/_utils/"]
    end

    UnitTests --> VitestPytest
    E2E --> E2E_Dir
    MockSystem --> TestLayer
    RuntimeMatrix --> Dockerfiles

    E2E_Dir --> Runner["runner.ts ts/e2e-tests/_utils/src/runner.ts"]
    Runner --> ImageLifecycle["image-lifecycle.ts ts/e2e-tests/_utils/src/image-lifecycle.ts"]
```
Sources: [ts/e2e-tests/README.md:1-53](), [ts/packages/cli/test/__utils__/services/test-layer.ts:1-72]()

---

## Unit Testing with TestLayer

The TypeScript CLI package implements an Effect-based mock orchestration system named `TestLayer` [ts/packages/cli/test/__utils__/services/test-layer.ts:1-72](). This framework allows developers to test complex CLI interactions and workflows without hitting live backend services.

### TestLayer Implementation Details

`TestLayer` overrides core services like `ComposioClientSingleton`, `ComposioToolkitsRepository`, and `TerminalUI` with in-memory test doubles [ts/packages/cli/test/__utils__/services/test-layer.ts:30-58]().

Title: TestLayer Service Injection
```mermaid
graph LR
    subgraph "Production Services"
        PCS["ProjectContext"]
        CTS["ComposioToolkitsRepository"]
        TUI["TerminalUI"]
    end

    subgraph "Mock Implementations in TestLayer"
        M_CTS["MockRepositoryIn-memory"]
        M_TUI["TerminalUITestAuto-responder"]
        M_FS["BunFileSystemTemporary"]
    end

    TestLayer["TestLayer Function"] --> M_CTS
    TestLayer --> M_TUI
    TestLayer --> M_FS

    M_CTS -.-> CTS
    M_TUI -.-> TUI
```
Sources: [ts/packages/cli/test/__utils__/services/test-layer.ts:25-72](), [ts/packages/cli/test/__utils__/services/test-layer.ts:206-275]()

### TestLiveInput Configuration

The `TestLiveInput` interface governs the behavior of the test harness:

| Field | Type | Description |
|-------|------|-------------|
| `fixture` | `string` | Directory structure to initialize in temporary storage [ts/packages/cli/test/__utils__/services/test-layer.ts:121-122]() |
| `toolkitsData` | `object` | Mock toolkit, tool, and trigger definitions [ts/packages/cli/test/__utils__/services/test-layer.ts:136-139]() |
| `authConfigsData` | `object` | Mock authentication configurations [ts/packages/cli/test/__utils__/services/test-layer.ts:149-151]() |
| `stdin` | `object` | Mock standard input for interactive prompts [ts/packages/cli/test/__utils__/services/test-layer.ts:184-189]() |

Sources: [ts/packages/cli/test/__utils__/services/test-layer.ts:109-193]()

---

## E2E Testing & Runtime Matrix

End-to-end tests validate package behavior across multiple JavaScript engines, module resolutions, and dependency versions using containerized runners [.github/workflows/ts.test-e2e.yml:67-75]().

### Docker-Based E2E Runner

The E2E suite is managed by a structured runner script located at `ts/e2e-tests/_utils/src/runner.ts` [ts/e2e-tests/_utils/src/runner.ts:1-34](). It coordinates setup, execution phases, and log aggregation via a `DebugLogManager` class [ts/e2e-tests/_utils/src/runner.ts:82-123]().

- **Node.js Runtime Matrix**: Tests ESM and CJS packages against Node.js versions specified in `toolchain-versions.json` [ts/e2e-tests/README.md:28-39]().
- **Dependency Version Compatibility**: Tests specific compatibility matrix branches such as Zod v3 vs Zod v4 configurations (`json-schema-to-zod-v3`, `json-schema-to-zod-v4`) [ts/e2e-tests/runtimes/node/json-schema-to-zod-v3/e2e.test.ts]().
- **Cloudflare Workers (`workerd`)**: Simulates edge-runtime boundaries for `@composio/core` and provider modules.

Sources: [.github/workflows/ts.test-e2e.yml:67-154](), [ts/e2e-tests/_utils/src/runner.ts:82-221]()

---

## Python Testing Infrastructure

Python testing is split between standard pytest unit suites and Nox-orchestrated check sessions [.github/workflows/py.test.yml:146-161](), [python/noxfile.py:118-185]().

### Nox Sessions and Environments

The `python/noxfile.py` configuration defines isolated environments for linting, type-checking, and provider testing:

- `tst`: Runs the core Python test suite along with provider integration tests (`crewai`, `langchain`, `langgraph`, `gemini`, `openai_agents`, `anthropic`, `llamaindex`) [python/noxfile.py:118-146]().
- `tst_autogen`: Isolates Autogen tests within a compatible Protocol Buffers environment (`protobuf 5`) [python/noxfile.py:149-162]().
- `tst_typesafe`: Executes tests for the TypeSafe provider [python/noxfile.py:165-176]().
- `chk`: Runs `ruff` checks and `mypy` type validation against the codebase [python/noxfile.py:64-71]().

Sources: [.github/workflows/py.test.yml:109-161](), [python/noxfile.py:56-185]()

---

## Test Performance, Caching & Parity

To prevent rate limits and reduce test latency, metadata and toolkit definitions are cached locally.

### Cached Repository Pattern

The `ComposioToolkitsRepositoryCached` implementation intercepts metadata requests and checks a local cache directory before querying remote services [ts/packages/cli/src/services/composio-clients-cached.ts:167-173]().

Title: Cache Data Flow
```mermaid
graph LR
    API["Composio API"]
    Repo["ComposioToolkitsRepository"]
    Cache["CACHE_FILES toolkits.json, tools.json"]
    CLI["CLI Command"]

    CLI --> Repo
    Repo -->|Check| Cache
    Cache --"Hit"--> CLI
    Cache --"Miss"--> API
    API -->|Store| Cache
```
Sources: [ts/packages/cli/src/services/composio-clients-cached.ts:30-36](), [ts/packages/cli/src/services/composio-clients-cached.ts:120-134]()

Sources: [ts/packages/cli/src/services/composio-clients-cached.ts:1-173]()

---

# Page: Agent Skills & Repository Guidance

# Agent Skills & Repository Guidance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/cli-command/SKILL.md](.agents/skills/cli-command/SKILL.md)
- [.agents/skills/cli-command/references/command-example.md](.agents/skills/cli-command/references/command-example.md)
- [.agents/skills/cli-command/references/data-and-lifecycle.md](.agents/skills/cli-command/references/data-and-lifecycle.md)
- [.agents/skills/cli-command/references/design.md](.agents/skills/cli-command/references/design.md)
- [.agents/skills/cli-command/references/implementation.md](.agents/skills/cli-command/references/implementation.md)
- [.agents/skills/cli-release/references/release-workflow.md](.agents/skills/cli-release/references/release-workflow.md)
- [.agents/skills/effect-v4/SKILL.md](.agents/skills/effect-v4/SKILL.md)
- [.agents/skills/effect-v4/references/cli-surface.md](.agents/skills/effect-v4/references/cli-surface.md)
- [.agents/skills/effect-v4/references/core-patterns.md](.agents/skills/effect-v4/references/core-patterns.md)
- [.agents/skills/effect-v4/references/upgrade-workflow.md](.agents/skills/effect-v4/references/upgrade-workflow.md)
- [.agents/skills/effect-v4/versions.json](.agents/skills/effect-v4/versions.json)
- [.agents/skills/python-release/references/release-workflow.md](.agents/skills/python-release/references/release-workflow.md)
- [.agents/skills/repo-guidance/references/repository-workflow.md](.agents/skills/repo-guidance/references/repository-workflow.md)
- [.agents/skills/typescript-testing/SKILL.md](.agents/skills/typescript-testing/SKILL.md)
- [.agents/skills/typescript-testing/references/effect-v4-cli.md](.agents/skills/typescript-testing/references/effect-v4-cli.md)
- [.agents/skills/typescript-testing/references/test-commands.md](.agents/skills/typescript-testing/references/test-commands.md)
- [.changeset/README.md](.changeset/README.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [skills/composio/SKILL.md](skills/composio/SKILL.md)
- [skills/composio/references/errors.md](skills/composio/references/errors.md)
- [skills/composio/references/for-you.md](skills/composio/references/for-you.md)
- [skills/composio/references/platform.md](skills/composio/references/platform.md)
- [test/cli-skills.test.ts](test/cli-skills.test.ts)
- [ts/AGENTS.md](ts/AGENTS.md)
- [ts/docs/internal/release.md](ts/docs/internal/release.md)
- [ts/packages/cli/test/__utils__/services/stub-composio-client.ts](ts/packages/cli/test/__utils__/services/stub-composio-client.ts)

</details>



## Purpose and Scope

This page details the AI coding agent architecture, local skill packs (`.agents/skills` and `skills/composio`), repository guidance conventions (`AGENTS.md`), and automated verification frameworks used within the Composio monorepo [AGENTS.md:1-88](). It establishes the operational constraints and routing paradigms required for AI agents modifying the TypeScript SDK, Python SDK, CLI, documentation site, and release tooling [CONTRIBUTING.md:1-15]().

Sources: [AGENTS.md:1-88](), [CONTRIBUTING.md:1-15]()

---

## 1. Agent Skills Architecture (`.agents/skills` & `skills/composio`)

The repository maintains an integrated agent skill system designed to guide large language models and coding assistants (Codex, Claude Code, Cursor, `pi.dev`) through specialized domain tasks [AGENTS.md:1-4](). 

### Canonical Tree and Compatibility Links
* **Canonical Local Skill Tree**: Located at `.agents/skills/`, serving as the primary source of truth for all structured agent tasks and capability definitions [AGENTS.md:10-13]().
* **Compatibility Mirrors**: `.claude/skills` operates strictly as a compatibility symlink and must never be edited as an independent copy [AGENTS.md:10-13]().
* **User-Facing Skill Pack**: Located at `skills/composio/`, containing specialized router definitions for external interactions (Composio For You vs. Composio Platform) [skills/composio/SKILL.md:1-15]().

```mermaid
graph TD
  A["RootAGENTS.md"] --> B["CanonicalSkills(.agents/skills)"]
  B --> C["EffectV4(.agents/skills/effect-v4)"]
  B --> D["CliCommand(.agents/skills/cli-command)"]
  B --> E["RepoGuidance(.agents/skills/repo-guidance)"]
  A --> F["CompatibilitySymlink(.claude/skills)"]
  F -.->|Refers to| B
  G["UserSkillPack(skills/composio)"] --> H["PlatformReference(skills/composio/references/platform.md)"]
  G --> I["ForYouReference(skills/composio/references/for-you.md)"]

  subclassDef default stroke:#000,fill:none;
```
*Diagram 1: Agent skill structure and workspace layout mapping.*

Sources: [AGENTS.md:10-13](), [skills/composio/SKILL.md:1-15]()

---

## 2. `AGENTS.md` Conventions & Repository Guidance

Every sub-tree in the repository contains a localized `AGENTS.md` file governing development standards, test commands, and architectural boundaries [AGENTS.md:110-119]().

### Workspace-Specific Guidance Files
* **Root Guidance**: `AGENTS.md` (Monorepo overview, skill routing, common root commands) [AGENTS.md:1-119]()
* **TypeScript Workspace**: `ts/AGENTS.md` (Package structure, build requirements, Zod/Effect schema parsing rules) [ts/AGENTS.md:1-38]()
* **Core SDK**: `ts/packages/core/AGENTS.md` [AGENTS.md:110-119]()
* **CLI Workspace**: `ts/packages/cli/AGENTS.md` [.agents/skills/cli-command/references/implementation.md:1-25]()
* **Python Workspace**: `python/AGENTS.md` [AGENTS.md:110-119]()

### Generated and Vendored Path Protection
AI agents are explicitly forbidden from hand-editing generated or vendored code paths, as these are overwritten by automated builds or maintained as immutable references [AGENTS.md:60-67]().

| Protected Path | Nature | Description |
| :--- | :--- | :--- |
| `ts/vendor/**` | Vendored | Read-only snapshots of Effect and Clack (Git submodules) [AGENTS.md:60-64]() |
| `ts/packages/core/generated/**` | Generated | SDK surface wrappers produced by `composio generate` [AGENTS.md:60-65]() |
| `pnpm-lock.yaml`, `uv.lock`, `**/bun.lock` | Locked | Package manager dependency locks (modify exclusively via package managers) [AGENTS.md:60-66]() |

Sources: [AGENTS.md:60-119](), [ts/AGENTS.md:1-38]()

---

## 3. Skill Routing & Validator Substrate

To prevent context bloat and ensure precise execution, agents must load only the relevant skill domain based on the active task [AGENTS.md:27-44]().

### Skill Routing Taxonomy
* `repo-guidance`: Monorepo layout, branch/PR workflows, changesets, and maintenance [AGENTS.md:27-31]()
* `skill-maintenance`: Creating or modifying local skills and validation harnesses [AGENTS.md:27-32]()
* `verify-change`: Revision-bound verification profiles and task receipts [AGENTS.md:27-33]()
* `bug-fixing`: Defect isolation and regression test selection [AGENTS.md:27-34]()
* `cross-sdk-parity`: Alignment between TypeScript and Python behavior [AGENTS.md:27-35]()
* `typescript-sdk`, `typescript-testing`, `typescript-providers`: TypeScript SDK and provider workflows [AGENTS.md:27-40]()
* `cli-command`, `cli-e2e`, `cli-release`: CLI implementation, tests, and binary release pipelines [AGENTS.md:27-42]()
* `python-sdk`, `python-testing`, `python-providers`, `python-release`: Python ecosystem management [AGENTS.md:27-43]()

### Validation Framework
The repository employs deterministic TypeScript programs and validation workflows executed via GitHub Actions (`.github/workflows/agent-substrate.yml`) [AGENTS.md:82-88]().

```mermaid
sequenceDiagram
  participant Agent as "AI Coding Agent"
  participant Validator as "Bun Validator Scripts"
  participant Zod as "Zod Package Manifest Reader"
  participant CI as "Agent Substrate CI"

  Agent->>Validator: "bun run validate:agent-skills"
  Validator->>Zod: "Read package manifests & skill metadata"
  Zod-->>Validator: "Validation Report"
  Agent->>Validator: "bun run validate:skill-routing"
  Validator-->>Agent: "Routing Coverage Confirmed"
  Agent->>CI: "Push branch & PR to next"
  CI->>Validator: "Run stale-guidance scan"
  Validator-->>CI: "Pass / Fail Gate"
```
*Diagram 2: Agent skill validation data flow and CI gating.*

Sources: [AGENTS.md:27-88]()

---

## 4. AI Coding Agent Rules & Execution Flow

AI coding agents interacting with the codebase must adhere to strict operational guidelines to preserve code integrity [AGENTS.md:9-16]().

### Core Operating Rules
1. **Progressive Disclosure**: Inspect existing patterns, language runtimes, package managers, and tenant identifiers before introducing abstractions [skills/composio/references/platform.md:23-26]().
2. **Preserve Unrelated Work**: Do not revert, delete, or reformat files outside the requested scope [AGENTS.md:9-12]().
3. **Command Verification**: Verify every shell command against `package.json`, `Makefile`, `noxfile.py`, or workflow declarations rather than relying on memory [AGENTS.md:9-15]().
4. **Boundary Validation**: Parse external data payloads and API responses at runtime using Zod schemas (TypeScript) or Pydantic/dataclasses (Python) rather than manual type casts (`as` or `typeof` chains) [ts/AGENTS.md:31-38]().

```mermaid
graph TD
  A["Natural Language Request"] --> B["skills/composio/SKILL.md (Router)"]
  B --> C{"Product Selection"}
  C -->|Composio For You| D["skills/composio/references/for-you.md"]
  C -->|Composio Platform| E["skills/composio/references/platform.md"]
  E --> F["ts/packages/core/src/composio.ts"]
  E --> G["python/composio/composio.py"]
  F --> H["ComposioClientShape"]
  G --> I["Composio Class API"]
  
  subclassDef default stroke:#000,fill:none;
```
*Diagram 3: Bridging natural language requests to core SDK code entities (`Composio` and `ComposioClientShape`).*

Sources: [AGENTS.md:9-16](), [skills/composio/SKILL.md:1-25](), [skills/composio/references/platform.md:23-30]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-overviews/webhook-events.mdx](docs/api-overviews/webhook-events.mdx)
- [docs/content/reference/api-reference/webhook-events/index.mdx](docs/content/reference/api-reference/webhook-events/index.mdx)
- [docs/content/reference/v3/api-reference/toolkits/index.mdx](docs/content/reference/v3/api-reference/toolkits/index.mdx)
- [docs/public/data/meta-tools.json](docs/public/data/meta-tools.json)
- [docs/public/data/toolkits-list.json](docs/public/data/toolkits-list.json)
- [docs/public/data/toolkits.json](docs/public/data/toolkits.json)
- [docs/public/openapi-v3.json](docs/public/openapi-v3.json)
- [docs/public/openapi-webhooks.json](docs/public/openapi-webhooks.json)
- [docs/public/openapi.json](docs/public/openapi.json)
- [python/composio/core/models/custom_tool.py](python/composio/core/models/custom_tool.py)
- [python/composio/core/models/custom_tool_types.py](python/composio/core/models/custom_tool_types.py)
- [python/composio/core/models/session_context.py](python/composio/core/models/session_context.py)
- [python/composio/core/models/tool_router.py](python/composio/core/models/tool_router.py)
- [python/composio/core/models/tool_router_session.py](python/composio/core/models/tool_router_session.py)
- [python/tests/test_custom_tools.py](python/tests/test_custom_tools.py)
- [python/tests/test_tool_router.py](python/tests/test_tool_router.py)
- [ts/e2e-tests/runtimes/node/custom-tools/e2e.test.ts](ts/e2e-tests/runtimes/node/custom-tools/e2e.test.ts)
- [ts/e2e-tests/runtimes/node/custom-tools/fixtures/index.mjs](ts/e2e-tests/runtimes/node/custom-tools/fixtures/index.mjs)
- [ts/packages/cli/README.md](ts/packages/cli/README.md)
- [ts/packages/cli/src/commands/index.ts](ts/packages/cli/src/commands/index.ts)
- [ts/packages/cli/src/commands/root-help.ts](ts/packages/cli/src/commands/root-help.ts)
- [ts/packages/cli/src/effects/create-tool-router-session.ts](ts/packages/cli/src/effects/create-tool-router-session.ts)
- [ts/packages/cli/src/models/toolkits.ts](ts/packages/cli/src/models/toolkits.ts)
- [ts/packages/cli/src/services/composio-clients-cached.ts](ts/packages/cli/src/services/composio-clients-cached.ts)
- [ts/packages/cli/src/services/composio-clients.ts](ts/packages/cli/src/services/composio-clients.ts)
- [ts/packages/cli/src/services/tools-executor.ts](ts/packages/cli/src/services/tools-executor.ts)
- [ts/packages/cli/test/__utils__/services/test-layer.ts](ts/packages/cli/test/__utils__/services/test-layer.ts)
- [ts/packages/cli/test/__utils__/services/toolkits-repository-stub.ts](ts/packages/cli/test/__utils__/services/toolkits-repository-stub.ts)
- [ts/packages/cli/test/src/commands/$default.cmd.test.ts](ts/packages/cli/test/src/commands/$default.cmd.test.ts)
- [ts/packages/cli/test/src/commands/root-help-consistency.test.ts](ts/packages/cli/test/src/commands/root-help-consistency.test.ts)
- [ts/packages/cli/test/src/services/composio-client-singleton.test.ts](ts/packages/cli/test/src/services/composio-client-singleton.test.ts)
- [ts/packages/cli/test/src/services/composio-clients-cached.test.ts](ts/packages/cli/test/src/services/composio-clients-cached.test.ts)
- [ts/packages/core/src/experimental/index.ts](ts/packages/core/src/experimental/index.ts)
- [ts/packages/core/src/lib/toolRouterParams.ts](ts/packages/core/src/lib/toolRouterParams.ts)
- [ts/packages/core/src/models/CustomTool.ts](ts/packages/core/src/models/CustomTool.ts)
- [ts/packages/core/src/models/SessionContext.ts](ts/packages/core/src/models/SessionContext.ts)
- [ts/packages/core/src/models/ToolRouter.ts](ts/packages/core/src/models/ToolRouter.ts)
- [ts/packages/core/src/models/ToolRouterSession.ts](ts/packages/core/src/models/ToolRouterSession.ts)
- [ts/packages/core/src/types/customTool.types.ts](ts/packages/core/src/types/customTool.types.ts)
- [ts/packages/core/src/types/toolRouter.types.ts](ts/packages/core/src/types/toolRouter.types.ts)
- [ts/packages/core/test/lib/toolRouterParams.test.ts](ts/packages/core/test/lib/toolRouterParams.test.ts)
- [ts/packages/core/test/models/customTool.test.ts](ts/packages/core/test/models/customTool.test.ts)
- [ts/packages/core/test/models/customToolRouting.test.ts](ts/packages/core/test/models/customToolRouting.test.ts)
- [ts/packages/core/test/models/toolRouter.test.ts](ts/packages/core/test/models/toolRouter.test.ts)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used across the Composio monorepo. It serves as an authoritative technical reference for onboarding engineers to bridge high-level domain concepts with their concrete implementations in the TypeScript and Python SDKs, the CLI, and the backend platform API.

## Core Domain Entities

The following entities form the foundational data models of the Composio platform.

### Tool & Toolkit
*   **Tool:** An individual executable function (e.g., `GMAIL_ADD_LABEL_TO_EMAIL`) mapped to an external API endpoint with a strict JSON Schema signature [docs/public/data/toolkits.json:19-22](). Tools are versioned and scoped within toolkits [docs/public/openapi.json:230-241]().
*   **Toolkit:** A logical grouping of related tools belonging to a specific integration service or vendor (e.g., Gmail, GitHub, Slack) [docs/public/data/toolkits-list.json:3-9](). Toolkits define shared authentication schemes and global capabilities.

*   **Code Pointers:**
    *   Tool schema definition: [docs/public/openapi.json:230-241]()
    *   Toolkit list registry: [docs/public/data/toolkits-list.json:1-9]()
    *   Tools execution model (TS): [ts/packages/core/src/models/ToolRouterSession.ts:142-160]()

### Connected Account
A stateful record representing a specific user's authenticated link to an external toolkit. It tracks connection health (`ACTIVE`, `INITIALIZING`, `FAILED`) and holds encrypted credentials or OAuth tokens on behalf of the project [python/composio/core/models/tool_router.py:116-128]().

*   **Code Pointers:**
    *   Connected account statuses: [ts/packages/core/src/types/connectedAccounts.types.ts:50-54]()
    *   Toolkit connection details (Python): [python/tests/test_tool_router.py:116-128]()

### Auth Config (Blueprint)
An authentication configuration template that specifies how a toolkit handles credential exchange. It defines the `auth_scheme` (e.g., `OAUTH2`, `API_KEY`, `BASIC`) and whether the integration uses Composio-managed OAuth credentials or customer-provided keys [docs/public/openapi-v3.json:196-226]().

*   **Code Pointers:**
    *   Managed Auth Config schema: [docs/public/openapi-v3.json:196-226]()

Sources: [docs/public/data/toolkits.json:17-22](), [docs/public/openapi.json:230-241](), [docs/public/openapi-v3.json:196-226]()

---

## System Concepts

### Tool Router & Sessions
*   **Session (`ToolRouterSession`):** A temporary, user-scoped isolation context for agent interactions. Sessions govern tool availability, environment presets, file mounts, and permission policies for a specific `userId` [ts/packages/core/src/models/ToolRouterSession.ts:142-160]().
*   **Tool Router:** The routing layer that intercepts model tool calls, decides whether execution should be offloaded to remote servers, run inside an isolated sandbox, or executed locally as a custom tool [python/composio/core/models/tool_router_session.py:1-7]().

*   **Code Pointers:**
    *   `ToolRouterSession` (TS): [ts/packages/core/src/models/ToolRouterSession.ts:142-160]()
    *   `ToolRouterSession` (Python): [python/composio/core/models/tool_router_session.py:98-103]()
    *   Sandbox configuration schema: [ts/packages/core/src/types/toolRouter.types.ts:48-68]()

### Triggers & Webhook Ingress
*   **Trigger:** An event-driven mechanism configured to poll or receive webhooks from third-party services, emitting standardized agent events [docs/public/openapi.json:81-83]().
*   **Webhook Ingress:** Dedicated routing endpoints that ingest provider webhook payloads, verify cryptographic signing secrets, and translate events into real-time pub/sub streams [docs/public/openapi.json:57-59]().

*   **Code Pointers:**
    *   Webhook Endpoints API specification: [docs/public/openapi.json:57-59]()
    *   Triggers API specification: [docs/public/openapi.json:81-83]()

Sources: [docs/public/openapi.json:57-83](), [ts/packages/core/src/models/ToolRouterSession.ts:142-160](), [ts/packages/core/src/types/toolRouter.types.ts:48-68]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **ACL (Access Control List)** | Granular restriction list used in shared connections to limit which `userIds` or roles may access a connected account. | [ts/packages/core/src/models/Experimental.ts:35-55]() |
| **Connection Request** | An ephemeral polling token generated during the OAuth handshake (`initiate` flow) to track link completion. | [python/composio/core/models/connected_accounts.py:39-46]() |
| **Custom Tool** | A user-defined function registered in-process with a session, bypassing remote proxying for local execution. | [ts/packages/core/src/types/customTool.types.ts:43-55]() |
| **Instant Tools** | Dynamic tool execution mode allowing zero-setup invocation of high-speed search and scraping toolkits [docs/public/data/toolkits-list.json:137-140](). | [docs/public/openapi.json:212-229]() |
| **Managed Auth** | OAuth configuration where Composio manages application client credentials, authorization redirects, and refresh token cycles [docs/public/openapi-v3.json:196-226](). | [docs/public/data/toolkits.json:11-13]() |
| **Sandbox Tier** | Compute sizing specification (`standard`, `medium`, `large`, `xlarge`) governing the session execution environment [ts/packages/core/src/types/toolRouter.types.ts:35-46](). | [python/composio/core/models/tool_router.py:133-143]() |

Sources: [docs/public/data/toolkits.json:11-13](), [docs/public/openapi.json:212-229](), [docs/public/openapi-v3.json:196-226](), [ts/packages/core/src/types/toolRouter.types.ts:35-68](), [python/composio/core/models/tool_router.py:133-143]()

---

## Conceptual Data Flows (Natural Language to Code)

### Tool Execution Flow
The following diagram bridges natural language tool invocation requests to their concrete execution paths across the TypeScript and Python SDK layers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Execute GitHub Create Issue'"]
    end

    subgraph "Code Entity Space"
        CorePkg["@composio/core"]
        SessionClass["ToolRouterSession"]
        ExecModule["ToolsExecutor"]
        CustomExec["executeCustomTool()"]
        RemoteExec["Session.execute()"]

        UserRequest -->|1. Initialize| SessionClass
        SessionClass -->|2. Invoke method| ExecModule
        ExecModule -->|3. Route check| LocalOrRemote{Is Custom Tool?}
        LocalOrRemote -->|Yes| CustomExec
        LocalOrRemote -->|No| RemoteExec
    end

    subgraph "Source Files"
        File_SessionTS["ts/packages/core/src/models/ToolRouterSession.ts"]
        File_CustomExec["python/composio/core/models/custom_tool_execution.py"]
        File_ToolsExec["ts/packages/cli/src/services/tools-executor.ts"]
    end

    SessionClass -.-> File_SessionTS
    CustomExec -.-> File_CustomExec
    ExecModule -.-> File_ToolsExec
```
Sources: [ts/packages/core/src/models/ToolRouterSession.ts:142-160](), [ts/packages/cli/src/services/tools-executor.ts:50-58](), [python/composio/core/models/custom_tool_execution.py:45-49]()

### Authentication Flow
The following diagram maps an auth initiation request to the client handlers and polling structures in the SDKs.

```mermaid
graph TD
    subgraph "Natural Language Space"
        AuthRequest["'Connect Gmail for Alice'"]
    end

    subgraph "Code Entity Space"
        ConnectedAcc["ConnectedAccounts"]
        AuthSchemeHelper["AuthScheme"]
        ConnReq["ConnectionRequest"]
        PollLoop["waitForConnection()"]

        AuthRequest -->|1. initiate()| ConnectedAcc
        ConnectedAcc -->|2. resolve scheme| AuthSchemeHelper
        AuthSchemeHelper -->|3. instantiate| ConnReq
        ConnReq -->|4. poll status| PollLoop
    end

    subgraph "Source Files"
        File_CAType["ts/packages/core/src/types/connectedAccounts.types.ts"]
        File_PYConn["python/composio/core/models/connected_accounts.py"]
        File_TSTest["ts/packages/cli/test/__utils__/services/test-layer.ts"]
    end

    ConnectedAcc -.-> File_CAType
    ConnReq -.-> File_PYConn
    PollLoop -.-> File_TSTest
```
Sources: [ts/packages/core/src/types/connectedAccounts.types.ts:50-54](), [python/composio/core/models/connected_accounts.py:39-46](), [ts/packages/cli/test/__utils__/services/test-layer.ts:93-105]()

---

## Repository Structure Glossary

*   **`ts/packages/core`**: The primary TypeScript SDK runtime containing tool routers, session management, and type schemas [ts/packages/core/src/models/ToolRouterSession.ts:1-10]().
*   **`python/composio`**: The primary Python SDK core package containing models, exceptions, and provider bindings [python/composio/core/models/tool_router_session.py:1-10]().
*   **`@composio/client`**: Auto-generated low-level HTTP client modules communicating with the Composio platform API [ts/packages/cli/src/services/composio-clients.ts:1-12]().
*   **`@composio/cli`**: The Effect-powered command-line interface tool for project management, tool execution, and local development [ts/packages/cli/src/commands/index.ts:1-25]().
*   **`ts/packages/providers/*`**: Framework-specific integration packages (LangChain, OpenAI, Vercel, LlamaIndex, etc.) adapting Composio tools to AI frameworks.

Sources: [ts/packages/core/src/models/ToolRouterSession.ts:1-10](), [python/composio/core/models/tool_router_session.py:1-10](), [ts/packages/cli/src/services/composio-clients.ts:1-12](), [ts/packages/cli/src/commands/index.ts:1-25]()
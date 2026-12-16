# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [strands-mcp/README.md](strands-mcp/README.md)
- [strands-mcp/src/strands_mcp_server/server.py](strands-mcp/src/strands_mcp_server/server.py)
- [strands-mcp/src/strands_mcp_server/utils/cache.py](strands-mcp/src/strands_mcp_server/utils/cache.py)
- [strands-mcp/src/strands_mcp_server/utils/indexer.py](strands-mcp/src/strands_mcp_server/utils/indexer.py)
- [strands-mcp/tests/test_cache.py](strands-mcp/tests/test_cache.py)
- [strands-mcp/tests/test_indexer.py](strands-mcp/tests/test_indexer.py)
- [strands-mcp/tests/test_indexer_concurrency.py](strands-mcp/tests/test_indexer_concurrency.py)
- [strands-py/README.md](strands-py/README.md)
- [strands-py/src/strands/experimental/bidi/models/__init__.py](strands-py/src/strands/experimental/bidi/models/__init__.py)
- [strands-ts/README.md](strands-ts/README.md)
- [strands-ts/package.json](strands-ts/package.json)

</details>



Strands Agents is an open-source, model-driven SDK and harness designed for building and running AI agents in Python and TypeScript [README.md:39](). It provides a unified abstraction for conversational assistants, autonomous workflows, and multi-agent systems that run directly within your process without a hosted control plane [README.md:39]().

The project is structured as a comprehensive monorepo containing dual-language SDKs, batteries-included harness packages, a terminal CLI agent, an MCP server package, a documentation site, and AWS CDK test infrastructure [README.md:41]().

## Monorepo Architecture & Package Map

The monorepo organizes its core packages and supporting toolchains to maintain clean separation between the low-level execution engine (SDKs), the pre-assembled operational environments (Harnesses), and developer tooling.

```mermaid
graph TD
    Root[""harness-sdk (Monorepo Root)""] --> PythonSDK["""strands-py/ (Python SDK)"""]
    Root --> TypeScriptSDK["""strands-ts/ (TypeScript SDK)"""]
    Root --> PythonHarness["""harness-py/ (Python Harness)"""]
    Root --> TypeScriptHarness["""harness-ts/ (Harness TS)"""]
    Root --> CLI["""strands-cli/ (Terminal Agent)"""]
    Root --> MCPServer["""strands-mcp/ (MCP Server)"""]
    Root --> Docs["""site/ (Astro Docs Site)"""]
    Root --> TestInfra["""test-infra/ (CDK Stack)"""]
    Root --> Team["""team/ (Tenets & Decisions)"""]

    PythonSDK --> PyPI["""PyPI: strands-agents"""]
    TypeScriptSDK --> NPM1["""npm: @strands-agents/sdk"""]
    PythonHarness --> PyPIH["""PyPI: strands-harness"""]
    TypeScriptHarness --> NPM2["""npm: @strands-agents/harness"""]
    CLI --> NPM3["""npm: @strands-agents/cli"""]
    MCPServer --> PyPIMCP["""PyPI: strands-agents-mcp-server"""]
```
**Sources:** [README.md:41-51](), [AGENTS.md:9-22](), [package.json:1-10]()

### Core Sub-Projects

| Project | Directory | Role & Description |
| :--- | :--- | :--- |
| **Python SDK** | `strands-py/` | Native Python implementation of the agent loop, model adapters, and tools [README.md:48](). |
| **TypeScript SDK** | `strands-ts/` | Native TypeScript implementation for Node.js, Browser, and Edge [README.md:49](). |
| **Python Harness** | `harness-py/` | Fully assembled Python agent via `create_harness()` with benchmarked defaults [README.md:45](). |
| **TypeScript Harness** | `harness-ts/` | Fully assembled TypeScript agent via `createHarness()` [README.md:46](). |
| **Strands CLI** | `strands-cli/` | Ink-based terminal user interface (TUI) for prototyping and chatting with a harness agent [README.md:47](). |
| **Strands MCP Server** | `strands-mcp/` | Model Context Protocol server providing indexed documentation search via `llms.txt` [README.md:34](). |
| **Documentation Site** | `site/` | Astro/Starlight source code for [strandsagents.com](https://strandsagents.com) [README.md:50](). |
| **Test Infrastructure** | `test-infra/` | AWS CDK app defining integration test IAM roles, Bedrock knowledge bases, and EC2 resources [AGENTS.md:17](). |

**Sources:** [README.md:41-51](), [AGENTS.md:9-22]()

## Component Interaction Flow

The following diagram maps how user commands flow from developer entrypoints down through the harness assembly into underlying SDK loops and model providers.

```mermaid
graph LR
    User[""User Input""] --> CLI["""strands-cli/bin/strands.js""]
    CLI --> HarnessTS["""@strands-agents/harness (createHarness)""" ]
    HarnessTS --> Tssdk["""@strands-agents/sdk (Agent)"""]
    Tssdk --> Model["""Model Providers (BedrockModel/OpenAIModel)"""]
    Tssdk --> Tools["""Vended Tools (vended-tools/)"""]
    Tssdk --> MCP["""MCP Client (strands-mcp)"""]
```
**Sources:** [package.json:5-7](), [README.md:87-92](), [strands-ts/package.json:1-10]()

## Design Tenets

The Strands architecture is guided by core design principles that ensure consistency across languages and simplicity at any scale [CONTRIBUTING.md:39-47]():

1.  **Simple at any scale:** Clean abstractions that power local prototypes scale effortlessly to production workloads [CONTRIBUTING.md:42]().
2.  **Extensible by design:** Flexible configuration points for hooks, model providers, session managers, and tool registries [CONTRIBUTING.md:43]().
3.  **Composability:** Primitives are designed to act as modular building blocks that complement each other [CONTRIBUTING.md:44]().
4.  **The obvious path is the happy path:** Intuitive naming and helpful error messages guide developers toward correct usage patterns [CONTRIBUTING.md:45]().
5.  **Accessible to humans and agents:** Architected for clear developer experience while providing explicit structures for coding assistants [CONTRIBUTING.md:46]().
6.  **Embrace common standards:** Respects widely adopted standards such as the Model Context Protocol (MCP) and OpenTelemetry [CONTRIBUTING.md:47]().

For deeper architectural context and decision records, see [Design Tenets & Decision Records](#1.2).

**Sources:** [CONTRIBUTING.md:39-47](), [team/TENETS.md:1-12]()

## Major Sections & Navigation

- [Getting Started & Repository Layout](#1.1) — Monorepo structure, workspace configuration (`npm` workspaces and Hatch environments), build/test commands, and pre-commit hook setup.
- [Design Tenets & Decision Records](#1.2) — Core development principles, API bar-raising rules, architectural decision records (`DECISIONS.md`), and the `team/designs/` proposal RFCs.
- [Cross-SDK Parity Conventions](#1.3) — Guidelines for maintaining conceptual and naming parity between `strands-py` and `strands-ts`, wire field casing rules, porting guides (`docs/PORTING.md`), and developer agent instructions (`AGENTS.md`).

**Sources:** [README.md:35-52](), [AGENTS.md:9-34](), [CONTRIBUTING.md:39-61]()

---

# Page: Getting Started & Repository Layout

# Getting Started & Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/harness-py-integration-test.yml](.github/workflows/harness-py-integration-test.yml)
- [.github/workflows/harness-py-security-audit.yml](.github/workflows/harness-py-security-audit.yml)
- [.github/workflows/harness-py-test-package-build.yml](.github/workflows/harness-py-test-package-build.yml)
- [.github/workflows/release-harness-py.yml](.github/workflows/release-harness-py.yml)
- [.gitignore](.gitignore)
- [.husky/lint-python.sh](.husky/lint-python.sh)
- [.husky/pre-commit](.husky/pre-commit)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [harness-py/pyproject.toml](harness-py/pyproject.toml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [site/.gitignore](site/.gitignore)
- [site/CLAUDE.md](site/CLAUDE.md)
- [strands-py/.gitignore](strands-py/.gitignore)
- [strands-py/AGENTS.md](strands-py/AGENTS.md)
- [strands-py/CLAUDE.md](strands-py/CLAUDE.md)
- [strands-py/docs/PORTING.md](strands-py/docs/PORTING.md)
- [strands-py/docs/README.md](strands-py/docs/README.md)
- [strands-py/pyproject.toml](strands-py/pyproject.toml)
- [strands-ts/AGENTS.md](strands-ts/AGENTS.md)
- [strands-ts/CLAUDE.md](strands-ts/CLAUDE.md)
- [strands-ts/package.json](strands-ts/package.json)
- [test-infra/CLAUDE.md](test-infra/CLAUDE.md)

</details>



This page covers the technical architecture of the Strands Agents monorepo, its dual-language workspace layout (npm workspaces and Hatch environments), development bootstrapping, build/test/lint commands, pre-commit enforcement, and the hierarchical relationship between SDK, harness, and CLI packages.

## Repository Structure & Package Topology

The repository is structured as a monorepo containing core SDKs, batteries-included harnesses, command-line tooling, the MCP server implementation, and documentation [README.md:41-52](), [AGENTS.md:9-22]().

| Directory | Role | Toolchain / Configuration |
| :--- | :--- | :--- |
| `strands-py/` | Python SDK: agent loop, model provider integrations, and tool system [README.md:48](), [strands-py/AGENTS.md:25-33]() | Python (`hatch`) [CONTRIBUTING.md:59]() |
| `strands-ts/` | TypeScript SDK: agent loop, model adapters, tool factory [README.md:49](), [strands-ts/AGENTS.md:25-34]() | TypeScript (`npm workspace`) [package.json:8-10](), [CONTRIBUTING.md:60]() |
| `harness-py/` | Python Strands harness: fully assembled agent via `create_harness()` [README.md:45]() | Python (`hatch`) [harness-py/pyproject.toml:1-3()|] |
| `harness-ts/` | TypeScript Strands harness: fully assembled agent via `createHarness()` [README.md:46]() | TypeScript (`npm`) |
| `strands-cli/` | Terminal agent interface (`strands`) for interactive prototyping [README.md:47](), [package.json:6]() | Node.js / Ink [package.json:6]() |
| `strands-mcp/` | Model Context Protocol server entrypoint and tools [README.md:34]() | Python (`hatch`) [CONTRIBUTING.md:61]() |
| `site/` | Documentation site source [README.md:50]() | Astro / Starlight [CONTRIBUTING.md:62]() |
| `team/` | Governance, ADRs, tenets, compatibility guidelines, and design proposals [README.md:51](), [AGENTS.md:25-33]() | Markdown [AGENTS.md:16]() |
| `test-infra/` | AWS CDK application provisioning integration test resources [AGENTS.md:17]() | TypeScript / CDK [AGENTS.md:17]() |

**Monorepo Package Topology (Natural Language to Code Entity Space)**
```mermaid
graph TD
    subgraph "Root Workspace [package.json:8-10]()"
        ROOT["Monorepo Root package.json"]
        ROOT_TOOLS["Shared Tooling pyproject.toml [pyproject.toml:2-15]()"]
    end

    subgraph "Core SDK Packages"
        TS_SDK["TypeScript SDK @strands-agents/sdk [strands-ts/package.json:2]()"]
        PY_SDK["Python SDK strands-agents [strands-py/pyproject.toml:7]()"]
    end

    subgraph "Harness Packages"
        TS_HARNESS["TypeScript Harness @strands-agents/harness"]
        PY_HARNESS["Python Harness strands-harness [harness-py/pyproject.toml:6]()"]
    end

    subgraph "CLI & Services"
        CLI["CLI Package @strands-agents/cli [package.json:6]()"]
        MCP["MCP Server strands-agents-mcp-server [README.md:34]()"]
    end

    ROOT -->|"npm workspace"| TS_SDK
    ROOT_TOOLS -->|"ruff/pyright config"| PY_SDK
    TS_SDK --> TS_HARNESS
    PY_SDK --> PY_HARNESS
    TS_HARNESS --> CLI
    PY_SDK --> MCP
```
Sources: [package.json:1-10](), [pyproject.toml:1-15](), [README.md:41-52](), [strands-py/pyproject.toml:6-7](), [strands-ts/package.json:2]()

## Workspaces & Toolchains

The monorepo uses two primary package managers depending on the target language environment:

1. **TypeScript / Node.js Workspace**: Managed via npm workspaces rooted at the repository root [package.json:8-10](). The TypeScript SDK package lives in `strands-ts/` and is linked through workspace configuration [package.json:8-10]().
2. **Python Environments**: Managed via [Hatch](https://hatch.pypa.io/) and `hatchling` [CONTRIBUTING.md:64-66](). Root-level code linting and type-checking rules are shared across Python projects via the root `pyproject.toml` file (`ruff`, `pyright`, `pytest`) [pyproject.toml:6-15]().

Sources: [package.json:8-10](), [pyproject.toml:6-15](), [CONTRIBUTING.md:53-66]()

## Bootstrapping & Development Environment Setup

To initialize the development environment, developers configure workspace dependencies and pre-commit hooks.

### Bootstrapping Steps
1. Install root and workspace dependencies [package.json:1-12](), [CONTRIBUTING.md:74-85]():
   ```bash
   npm install
   ```
2. Configure pre-commit hooks [CONTRIBUTING.md:82-85]():
   ```bash
   pre-commit install -t pre-commit -t commit-msg
   ```
3. For Python packages, enter the Hatch environment within `strands-py/` [CONTRIBUTING.md:74-79]():
   ```bash
   cd strands-py
   hatch shell
   ```

### Common Build, Test, and Lint Commands
Root scripts in `package.json` delegate tasks to the TypeScript workspace or Python tooling [package.json:15-38](), while Python commands are invoked via `hatch` [CONTRIBUTING.md:78-110]().

| Task | Command (TypeScript / Root) | Command (Python SDK) |
| :--- | :--- | :--- |
| **Build** | `npm run build` [package.json:17]() | `hatch build` (in `strands-py/`) |
| **Test** | `npm run test` [package.json:19]() | `hatch test` [CONTRIBUTING.md:100]() |
| **Lint** | `npm run lint` [package.json:28]() | `hatch fmt --linter` [CONTRIBUTING.md:95]() |
| **Format** | `npm run format` [package.json:30]() | `hatch fmt --formatter` [CONTRIBUTING.md:90]() |
| **Type Check** | `npm run type-check` [package.json:32]() | `hatch run static-analysis:lint-check` |

Sources: [package.json:15-38](), [CONTRIBUTING.md:74-110]()

## Pre-commit Hooks

Pre-commit execution is governed by `.pre-commit-config.yaml` and enforced via `husky` at the root [package.json:12,16]() and Python pre-commit hooks [CONTRIBUTING.md:82-85](). Hooks automatically execute code formatters (`ruff`, `prettier`), static analysis (`pyright`, `tsc`), unit tests, and conventional commit message checks (`commitizen`) prior to allowing git commits [CONTRIBUTING.md:112-114]().

Developers can manually run hooks across all repository files using [CONTRIBUTING.md:122-125]():
```bash
pre-commit run --all-files
```

Sources: [package.json:12,16](), [CONTRIBUTING.md:82-86,112-126]()

## Relationship Between SDK, Harness, and CLI Packages

The codebase establishes a clear layering between low-level primitives, assembled agent harnesses, and user-facing terminal CLI tools [README.md:45-49]().

- **SDK (`strands-py`, `strands-ts`)**: Provides foundational building blocks—the agent execution loop, model provider abstractions, tool invocation decorators, conversation management, and telemetry hooks [README.md:48-49](), [strands-py/AGENTS.md:25-33](), [strands-ts/AGENTS.md:25-34]().
- **Harness (`harness-py`, `harness-ts`)**: Provides batteries-included agent assemblies via factory functions like `create_harness()` (Python) and `createHarness()` (TypeScript) [README.md:45-46,66](). It bundles benchmarked defaults for models, pre-built tools, session management, and context offloading on top of the SDK primitives [README.md:66]().
- **CLI (`strands-cli`)**: An Ink-based terminal user interface (TUI) consuming the harness and SDK to provide interactive prompt sessions, developer prototypes, and command execution [README.md:47](), [package.json:6]().

**SDK to Harness to CLI Architecture (Code Entity Space)**
```mermaid
graph TD
    subgraph "Core SDK Layer [README.md:48-49]()"
        PY_SDK_AGENT["Agent Class (strands-py/src/strands/agent/agent.py)"]
        TS_SDK_AGENT["Agent Class (strands-ts/src/agent/agent.ts)"]
    end

    subgraph "Harness Layer [README.md:45-46]()"
        PY_HARNESS_FACTORY["create_harness() (harness-py/src/strands_harness/__init__.py)"]
        TS_HARNESS_FACTORY["createHarness() (harness-ts/src/index.ts)"]
    end

    subgraph "CLI Layer [README.md:47]()"
        CLI_BIN["strands-dev Entrypoint (strands-cli/bin/strands.js)"]
        CLI_UI["Ink TUI Components (strands-cli/src/)"]
    end

    PY_SDK_AGENT -->|"Assembled by"| PY_HARNESS_FACTORY
    TS_SDK_AGENT -->|"Assembled by"| TS_HARNESS_FACTORY
    PY_HARNESS_FACTORY -->|"Embedded in"| CLI_UI
    TS_HARNESS_FACTORY -->|"Embedded in"| CLI_UI
    CLI_BIN --> CLI_UI
```
Sources: [README.md:45-49,66](), [package.json:6]()

---

# Page: Design Tenets & Decision Records

# Design Tenets & Decision Records

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/README.md](.agents/skills/README.md)
- [.agents/skills/pr-create/SKILL.md](.agents/skills/pr-create/SKILL.md)
- [.agents/skills/pr-feedback/SKILL.md](.agents/skills/pr-feedback/SKILL.md)
- [.agents/skills/pr-feedback/fetch-pr-feedback.sh](.agents/skills/pr-feedback/fetch-pr-feedback.sh)
- [.agents/skills/pr-writer/SKILL.md](.agents/skills/pr-writer/SKILL.md)
- [.agents/skills/pr-writer/get-diff.sh](.agents/skills/pr-writer/get-diff.sh)
- [.agents/skills/pre-push/SKILL.md](.agents/skills/pre-push/SKILL.md)
- [.agents/skills/pre-push/run-checks.sh](.agents/skills/pre-push/run-checks.sh)
- [.github/scripts/pr-metrics/apply-labels.mjs](.github/scripts/pr-metrics/apply-labels.mjs)
- [.github/scripts/pr-metrics/complexity-typescript.mjs](.github/scripts/pr-metrics/complexity-typescript.mjs)
- [.github/scripts/pr-metrics/pr-metrics.test.mjs](.github/scripts/pr-metrics/pr-metrics.test.mjs)
- [.github/scripts/pr-metrics/report.mjs](.github/scripts/pr-metrics/report.mjs)
- [.github/scripts/pr-metrics/run-analysis.mjs](.github/scripts/pr-metrics/run-analysis.mjs)
- [.github/scripts/pr-metrics/tools/.npmrc](.github/scripts/pr-metrics/tools/.npmrc)
- [.github/scripts/pr-metrics/tools/package-lock.json](.github/scripts/pr-metrics/tools/package-lock.json)
- [.github/scripts/pr-metrics/tools/package.json](.github/scripts/pr-metrics/tools/package.json)
- [.github/workflows/api-review-label.yml](.github/workflows/api-review-label.yml)
- [team/API_BAR_RAISING.md](team/API_BAR_RAISING.md)
- [team/COMPLEXITY.md](team/COMPLEXITY.md)
- [team/DECISIONS.md](team/DECISIONS.md)
- [team/TENETS.md](team/TENETS.md)

</details>



This page documents the core philosophy, architectural principles, cognitive complexity budgets, and formal decision-making processes that govern the development of the Strands Agents SDK. It covers the foundational tenets that guide implementation, the living record of API design decisions (`team/DECISIONS.md`), the cognitive complexity measurement model (`team/COMPLEXITY.md`), the structured lifecycle for introducing new features, and API bar-raising enforcement via GitHub workflows.

---

## Core Development Tenets

The Strands team adheres to six core principles to ensure the SDK remains high-quality, consistent, and maintainable across multiple programming languages (`strands-py`, `strands-ts`).

| Tenet | Description |
| :--- | :--- |
| **Simple at any scale** | Clean abstractions for weekend prototypes must scale to production without becoming "enterprise-complicated". Strands remains approachable at any usage tier [team/TENETS.md:5-5](). |
| **Extensible by design** | Configuration is prioritized via hooks, providers, and managers to meet customers at their specific integration points [team/TENETS.md:6-6](). |
| **Composability** | Primitives are built as complementary building blocks; features are designed with awareness of the entire ecosystem [team/TENETS.md:7-7](). |
| **The obvious path is the happy path** | Intuitive naming and helpful error messages guide developers toward correct patterns and away from common pitfalls [team/TENETS.md:8-8](). |
| **Accessible to humans and agents** | Interfaces are curated for human developer experience while ensuring coding assistants can effectively interpret and use them [team/TENETS.md:9-9](). |
| **Embrace common standards** | Respect existing, widely adopted standards (like MCP or OpenTelemetry) rather than reinventing them [team/TENETS.md:10-10](). |

Sources: [team/TENETS.md:1-12]()

---

## Architectural Decision Records (ADR)

The `team/DECISIONS.md` file serves as a persistent log of design choices and their rationales, acting as a guide for future architectural contributions.

### Key Decisions

#### 1. Hooks as Low-Level Primitives, Not High-Level Abstractions
Hooks serve as low-level extensibility primitives for the agent loop, but high-level constructs must be built on top of hooks rather than exposing `HookProvider` directly as the primary developer-facing interface [team/DECISIONS.md:9-11]().
*   **Implementation Pattern**: High-level constructs (like `RetryStrategy`) define domain-specific methods and type signatures on top of hooks [team/DECISIONS.md:28-41]().
*   **Decision Rule**: Extend `HookProvider` when a capability requires responding to multiple distinct lifecycle events, or prefer simple domain interfaces for single-responsibility components [team/DECISIONS.md:92-102]().

#### 2. Prefer Flat Namespaces Over Nested Modules
Public APIs should expose commonly-used functionality through flat, top-level namespaces rather than requiring imports from deeply nested module paths [team/DECISIONS.md:46-52]().
*   **Example**: `from strands.hooks import MultiAgentInitializedEvent` is preferred over `from strands.hooks.multiagent import MultiAgentInitializedEvent` [team/DECISIONS.md:60-70]().

#### 3. Pay for Play: Opt-In Breaking Changes Are Acceptable
Small breaking changes that follow the "pay for play" principle are acceptable without a major version bump if programs that do not adopt the new API remain completely unaffected [team/DECISIONS.md:104-111]().

#### 4. Provide Both Low-Level and High-Level APIs
When introducing new features, the SDK provides both low-level APIs for fine-grained control and high-level APIs with opinionated defaults for common workflows [team/DECISIONS.md:125-133]().

Sources: [team/DECISIONS.md:1-137]()

---

## Complexity Budget & Cognitive Metrics

Every pull request is automatically labeled with the cognitive complexity of the most complex function it touches: `complexity/low` (10 or less), `complexity/medium` (11 to 25), or `complexity/high` (above 25) [team/COMPLEXITY.md:1-5]().

### The Scoring Model
Cognitive complexity measures control flow difficulty based on two core rules:
1. Every break in linear flow costs one point (`if`, `else`, loops, `catch`/`except`, ternaries, `switch`/`match`, recursion, and mixed boolean operator runs) [team/COMPLEXITY.md:42-46]().
2. **Nesting multiplies the cost**. Each structure pays one additional point per level of nesting it sits inside [team/COMPLEXITY.md:47-49]().

To keep diffs within budget, developers apply techniques such as early returns, extracting nested logic into named helpers, and using lookup tables over branch ladders [team/COMPLEXITY.md:70-83]().

Sources: [team/COMPLEXITY.md:1-118](), [.github/scripts/pr-metrics/pr-metrics.test.mjs:1-58]()

---

## Feature Lifecycle & API Bar Raising

Significant changes to the SDK follow a formal lifecycle to ensure stability and cross-language parity.

### API Bar Raising Process
API Bar-Raising ensures the SDK maintains a consistent public contract. It involves two roles:
*   **API Proposer**: Documents expected use cases and provides end-to-end example code snippets [team/API_BAR_RAISING.md:47-54]().
*   **API Reviewer**: Actively challenges assumptions, evaluates abstraction levels, and checks alignment with SDK tenets [team/API_BAR_RAISING.md:31-44]().

PRs introducing substantial public API changes must carry the `api/needs-review` label and are blocked from merging until an API reviewer applies `api/review-complete` [team/API_BAR_RAISING.md:72-73](). This check is enforced programmatically via CI workflow rules [.github/workflows/api-review-label.yml:14-33]().

Sources: [team/API_BAR_RAISING.md:1-76](), [.github/workflows/api-review-label.yml:1-35]()

---

## Implementation Mapping: Natural Language to Code

The following diagrams illustrate how abstract principles and cross-language translation designs manifest as concrete code structures and automated workflows.

### Diagram 1: Hook-Based Abstraction Pattern
This diagram shows how the decision to use hooks as low-level primitives [team/DECISIONS.md:5-11]() is implemented in internal interfaces like `RetryStrategy`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        D1["'HooksAsPrimitives' [team/DECISIONS.md:5]"]
        D2["'InternalInterfacesExtendHookProvider' [team/DECISIONS.md:77]"]
    end

    subgraph "CodeEntitySpace"
        Agent["AgentClass [strands-py/strands-ts]"]
        HP["HookProvider [team/DECISIONS.md:11]"]
        RS["RetryStrategy [team/DECISIONS.md:29]"]
        Registry["HookRegistry"]
        
        RS -- "extends" --> HP
        RS -- "implements" --> RS_Logic["should_retry_model(e)"]
        Agent -- "uses" --> Registry
        RS -- "registersVia" --> Registry
    end

    D1 -.-> HP
    D2 -.-> RS
```
Sources: [team/DECISIONS.md:5-43](), [team/DECISIONS.md:77-82]()

### Diagram 2: Feature Lifecycle and API Bar Raising Flow
This diagram illustrates the process for introducing new features and API changes, mapping requirements from design proposals to review labels and CI gate enforcement.

```mermaid
flowchart TD
    subgraph "FeatureLifecycle"
        A[("NewFeatureIdea")] --> B{{"IsSignificantFeatureOrAPIChange"}}
        B -- "Yes" --> C["CreateDesignProposal [team/designs/]"]
        B -- "No" --> D["DirectToImplementation"]
        C --> E["DevelopFeatureAndAPI"]
        D --> E
        E --> F{{"RequiresAPIReview"}}
        F -- "Yes" --> G["AssignApiNeedsReviewLabel [team/API_BAR_RAISING.md:72]"]
        F -- "No" --> H["StandardPrReview"]
        G --> I["ApiReviewerEvaluation [team/API_BAR_RAISING.md:31]"]
        I -- "FeedbackRevisions" --> E
        I -- "Approved" --> J["AssignApiReviewCompleteLabel [team/API_BAR_RAISING.md:72]"]
        J --> H
        H --> K["MergeToMain"]
    end

    subgraph "GovernanceDocuments"
        DOC_TENETS["team/TENETS.md"]
        DOC_DECISIONS["team/DECISIONS.md"]
        DOC_API_BAR_RAISING["team/API_BAR_RAISING.md"]
        DOC_CI["api-review-label.yml [.github/workflows/api-review-label.yml:14]"]
    end

    I -- "Consults" --> DOC_TENETS
    I -- "Consults" --> DOC_DECISIONS
    I -- "EnforcedBy" --> DOC_CI
```
Sources: [team/API_BAR_RAISING.md:1-76](), [.github/workflows/api-review-label.yml:1-35]()

---

## Agentic Development Guidelines & Skills

The repository includes pre-built skills and tools under `.agents/skills/` to automate adherence to these guidelines:
*   **`pr-writer`**: Generates titles and descriptions adhering to Conventional Commits and writing guidelines [.agents/skills/pr-writer/SKILL.md:52-59]().
*   **`pre-push`**: Mirrors the CI merge gate locally via `.agents/scripts/pre-push/run-checks.sh` to validate formatting, linting, types, and tests [.agents/skills/pre-push/SKILL.md:8-13]().
*   **`pr-create`**: Orchestrates pre-flight checks and draft PR creation using the `gh` CLI [.agents/skills/pr-create/SKILL.md:28-44]().

Sources: [.agents/skills/README.md:1-48](), [.agents/skills/pr-writer/SKILL.md:1-69](), [.agents/skills/pre-push/SKILL.md:1-44]()

---

# Page: Cross-SDK Parity Conventions

# Cross-SDK Parity Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/references/code-verification.md](.agents/references/code-verification.md)
- [.agents/references/terminology.md](.agents/references/terminology.md)
- [.agents/skills/docs-planner/SKILL.md](.agents/skills/docs-planner/SKILL.md)
- [.agents/skills/strands-review/SKILL.md](.agents/skills/strands-review/SKILL.md)
- [CLAUDE.md](CLAUDE.md)
- [site/.gitignore](site/.gitignore)
- [site/AGENTS.md](site/AGENTS.md)
- [site/CLAUDE.md](site/CLAUDE.md)
- [site/src/config/tags.yml](site/src/config/tags.yml)
- [site/src/plugins/remark-mkdocs-snippets.ts](site/src/plugins/remark-mkdocs-snippets.ts)
- [strands-py/.gitignore](strands-py/.gitignore)
- [strands-py/AGENTS.md](strands-py/AGENTS.md)
- [strands-py/CLAUDE.md](strands-py/CLAUDE.md)
- [strands-py/docs/PORTING.md](strands-py/docs/PORTING.md)
- [strands-py/docs/README.md](strands-py/docs/README.md)
- [strands-ts/AGENTS.md](strands-ts/AGENTS.md)
- [strands-ts/CLAUDE.md](strands-ts/CLAUDE.md)
- [strands-ts/src/context-manager/__tests__/retrieval-tool.test.ts](strands-ts/src/context-manager/__tests__/retrieval-tool.test.ts)
- [strands-ts/src/context-manager/__tests__/stash-integration.test.ts](strands-ts/src/context-manager/__tests__/stash-integration.test.ts)
- [strands-ts/src/context-manager/__tests__/stash.test.ts](strands-ts/src/context-manager/__tests__/stash.test.ts)
- [strands-ts/src/context-manager/retrieval-tool.ts](strands-ts/src/context-manager/retrieval-tool.ts)
- [strands-ts/src/context-manager/stash.ts](strands-ts/src/context-manager/stash.ts)
- [strands-ts/src/context-manager/strategies/offload/drop.ts](strands-ts/src/context-manager/strategies/offload/drop.ts)
- [test-infra/CLAUDE.md](test-infra/CLAUDE.md)

</details>



This page details the mechanisms, conventions, and governance structures used to maintain conceptual, structural, and behavioral parity between the Python SDK (`strands-py`) and the TypeScript SDK (`strands-ts`). 

---

## 1. Conceptual Identity & Naming Conventions

The Strands framework guarantees that an agent built with `strands-py` shares identical architectural behaviors, hook lifecycles, and configuration options with an agent built in `strands-ts`. To achieve this across languages with different idioms, strict naming translation rules are enforced:

- **Python (`snake_case`) vs TypeScript (`camelCase`)**: Identifiers, configuration options, method parameters, and event properties are mapped deterministically. For example, `max_tokens` in Python corresponds to `maxTokens` in TypeScript.
- **Class and Protocol Mapping**: Core abstractions maintain identical class names where appropriate, adjusting for language typing constructs (e.g., Python `Protocol` vs TypeScript `interface`).
- **Terminology Lock**: Cross-SDK documentation and code comments adhere strictly to a single canonical term per concept (e.g., using "agent loop" instead of "reasoning cycle" or "inference loop") [,.agents/references/terminology.md:1-34]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    A["Agent Loop Design"]
    B["Session Management Concept"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    C["Agent Python event_loop_cycle"] -->|Parity| D["Agent TypeScript execution loop"]
    E["SessionManager Python interface"] -->|Parity| F["SessionManager TypeScript interface"]
    end

    A --> C
    A --> D
    B --> E
    B --> F

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Bridging conceptual design in Natural Language Space to concrete implementations in Code Entity Space.*

Sources: `[strands-py/AGENTS.md:1-40]`, `[strands-ts/AGENTS.md:1-30]`, `[.agents/references/terminology.md:1-34]`

---

## 2. Wire Field Casing and Data Serialization

When interacting with external model providers (Amazon Bedrock, Anthropic, OpenAI, etc.) and persistence layers, wire protocols often require specific casing standards (typically camelCase or snake_case depending on the API client library).

- **Serialization Boundaries**: Serialization methods such as `toJSON()` in TypeScript `[strands-ts/src/context-manager/stash.ts:109-109]()` and corresponding serialization utilities in Python serialize internal dataclasses and `TypedDict` structures `[strands-py/AGENTS.md:101-102]()` into clean JSON representations.
- **Model Payloads**: Provider adapters handle translation between internal snake_case or camelCase properties and the exact wire expectation of the upstream LLM API.

Sources: `[strands-ts/src/context-manager/stash.ts:1-187]`, `[strands-py/AGENTS.md:70-102]`

---

## 3. Porting Guide & Porting Rules (`docs/PORTING.md`)

When a feature is introduced or updated in one SDK, it must be ported to the other following strict guidelines outlined in the repository's porting documentation `[strands-py/docs/README.md:7-8]()`.

- **Source of Truth**: Typically, core agent paradigms and multi-agent protocols are specified first or mirrored concurrently. The porting guide (`docs/PORTING.md`) dictates the precise checklist for translating class hierarchies, error handling patterns, and asynchronous generators.
- **Parity Verification**: Integration and unit test suites mirror each other across `strands-py/tests/` and `strands-ts/src/**/__tests__/` to guarantee behavioral parity.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    P1["Feature Specification / Issue"]
    end

    subgraph CodeEntitySpace ["Code EntitySpace"]
    P2["strands-py Implementation"] -->|PORTING.md Rules| P3["strands-ts Implementation"]
    P2 --> P4["tests/ Integration & Unit Tests"]
    P3 --> P5["test/integ/ Parity Tests"]
    end

    P1 --> P2

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Flow of feature implementation and porting verification across language SDKs.*

Sources: `[strands-py/docs/README.md:1-13]`, `[strands-py/AGENTS.md:21-40]`, `[strands-ts/AGENTS.md:21-40]`

---

## 4. Agent Instructions & Governance (`AGENTS.md`)

Repository automation and AI coding assistants are governed by language-specific and root-level instructions:

- **Root `AGENTS.md`**: Houses universal cross-SDK rules, plugin naming standards, public/internal API markings, structured-logging requirements, and evergreen-comment rules `[strands-py/AGENTS.md:5-6]()`, `[strands-ts/AGENTS.md:5-6]()`.
- **Language-Specific Guides**: `strands-py/AGENTS.md` and `strands-ts/AGENTS.md` detail idiomatic patterns, such as Python's `%s` logger interpolation versus TypeScript's template literals, and type annotation strategies (`X | None` vs TypeScript strict interfaces) `[strands-py/AGENTS.md:70-95]`, `[strands-ts/AGENTS.md:73-120]`.

Sources: `[strands-py/AGENTS.md:1-102]`, `[strands-ts/AGENTS.md:1-122]`, `[site/AGENTS.md:1-35]`

---

## 5. Development Skills & References (`.agents/`)

The `.agents/` directory provides standardized operating procedures, skills, and reference files utilized by developer agents and human contributors alike `[site/AGENTS.md:27-45]()`.

- **Skills**: Automated routines such as `docs-writer`, `docs-reviewer`, `docs-audit`, `docs-planner`, and `strands-review` (`.agents/skills/strands-review/SKILL.md`) standardize PR reviews, documentation authoring, and quality checks `[site/AGENTS.md:35-53]`, `[.agents/skills/strands-review/SKILL.md:1-25]`.
- **References**: Canonical governance files like `terminology.md` (enforcing "one concept, one term") `[.agents/references/terminology.md:1-3]`, `voice-guide.md`, `mdx-authoring.md`, and `code-verification.md` maintain consistency across the entire monorepo `[site/AGENTS.md:40-45]()`.

Sources: `[site/AGENTS.md:27-55]`, `[.agents/skills/strands-review/SKILL.md:1-30]`, `[.agents/references/terminology.md:1-45]`

---

# Page: Core Agent Architecture

# Core Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/agent/agent.py](strands-py/src/strands/agent/agent.py)
- [strands-py/src/strands/agent/agent_result.py](strands-py/src/strands/agent/agent_result.py)
- [strands-py/src/strands/experimental/checkpoint/checkpoint.py](strands-py/src/strands/experimental/checkpoint/checkpoint.py)
- [strands-py/src/strands/telemetry/metrics.py](strands-py/src/strands/telemetry/metrics.py)
- [strands-py/src/strands/telemetry/tracer.py](strands-py/src/strands/telemetry/tracer.py)
- [strands-py/tests/strands/agent/test_agent.py](strands-py/tests/strands/agent/test_agent.py)
- [strands-py/tests/strands/agent/test_agent_result.py](strands-py/tests/strands/agent/test_agent_result.py)
- [strands-py/tests/strands/experimental/checkpoint/test_checkpoint.py](strands-py/tests/strands/experimental/checkpoint/test_checkpoint.py)
- [strands-py/tests/strands/telemetry/test_metrics.py](strands-py/tests/strands/telemetry/test_metrics.py)
- [strands-py/tests/strands/telemetry/test_tracer.py](strands-py/tests/strands/telemetry/test_tracer.py)
- [strands-ts/src/agent/__tests__/agent.hook.test.ts](strands-ts/src/agent/__tests__/agent.hook.test.ts)
- [strands-ts/src/agent/__tests__/agent.test.ts](strands-ts/src/agent/__tests__/agent.test.ts)
- [strands-ts/src/agent/agent.ts](strands-ts/src/agent/agent.ts)
- [strands-ts/src/hooks/__tests__/events.test.ts](strands-ts/src/hooks/__tests__/events.test.ts)
- [strands-ts/src/hooks/events.ts](strands-ts/src/hooks/events.ts)
- [strands-ts/src/index.ts](strands-ts/src/index.ts)
- [strands-ts/src/models/__tests__/streaming.test.ts](strands-ts/src/models/__tests__/streaming.test.ts)
- [strands-ts/src/models/streaming.ts](strands-ts/src/models/streaming.ts)
- [strands-ts/src/session/__tests__/session-manager.test.ts](strands-ts/src/session/__tests__/session-manager.test.ts)
- [strands-ts/src/session/session-manager.ts](strands-ts/src/session/session-manager.ts)
- [strands-ts/src/telemetry/__tests__/tracer.test.node.ts](strands-ts/src/telemetry/__tests__/tracer.test.node.ts)
- [strands-ts/src/telemetry/tracer.ts](strands-ts/src/telemetry/tracer.ts)
- [strands-ts/src/types/agent.ts](strands-ts/src/types/agent.ts)

</details>



This page provides a high-level overview of the `Agent` abstraction shared across both the TypeScript (`strands-ts`) and Python (`strands-py`) SDKs. The core architecture centers on a managed execution loop (ReAct pattern), a dynamic hook and event system, extensible middleware pipelines, tool execution strategies, and robust conversation and context management. 

Because this is a parent page, it covers high-level concepts and relationships. For deep technical details, refer to the language-specific and subsystem child pages:
- **TypeScript Agent & Hook System**: See [TypeScript Agent & Hook System](#2.1) (covers `Agent` class, stream/invoke API, `HookableEvent` hierarchy, `InvocationState`, `AgentResult`, `ToolCaller`, and middleware).
- **Python Agent & Event Loop**: See [Python Agent & Event Loop](#2.2) (covers `Agent.__call__`, `invoke_async`, `stream_async`, `event_loop_cycle`, `TypedEvent` hierarchy, and `_middleware`).
- **Tool System**: See [Tool System](#2.3) (covers `@tool`, `FunctionTool`, `ToolRegistry`, executors, and delegation).
- **Conversation Management**: See [Conversation Management](#2.4) (covers `SlidingWindow`, `Summarizing`, and `Null` conversation managers).
- **Context Manager & Stash**: See [Context Manager & Stash](#2.5) (covers offloading strategies, stash persistence, retrieval tool, and agentic context mode).
- **Message & Content Types**: See [Message & Content Types](#2.6) (covers text, image, document, reasoning, and citation block type systems).

Sources: [strands-ts/src/agent/agent.ts:1-158](), [strands-py/src/strands/agent/agent.py:1-115]()

---

## The Agent Loop

The `Agent` class orchestrates the interaction between user input, model reasoning, and tool execution. It follows a cyclic pattern where the model generates content or tool calls, and the agent executes those tools before returning control to the model for further reasoning.

### Execution Flow
1. **Initialization**: The agent initializes its `Model`, `ToolRegistry`, and `ConversationManager` [strands-ts/src/agent/agent.ts:33-49]().
2. **Input Processing**: User prompts are accepted via `InvokeArgs` (string, messages, or content blocks) and appended to the history [strands-ts/src/types/agent.ts:59-68]().
3. **Model Inference**: The agent calls the model, utilizing streaming to provide real-time feedback through events like `ModelStreamUpdateEvent` [strands-ts/src/hooks/events.ts:81-89]().
4. **Tool Execution**: If the model emits tool calls, the agent dispatches them via a `ToolExecutor` supporting `concurrent` or `sequential` strategies [strands-ts/src/agent/agent.ts:153-153]().
5. **Recurrence**: Results are fed back into history, and the loop repeats until a `StopReason` (such as `endTurn`, `limitTurns`, or `cancelled`) is reached [strands-ts/src/types/agent.ts:155-180]().

**Diagram: Agent Loop Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Prompt"]
        Output["Assistant Response"]
    end

    subgraph "Code Entity Space"
        Loop["event_loop_cycle"]
        AgentClass["Agent"]
        Registry["ToolRegistry"]
        ModelBase["Model"]
    end

    Input --> AgentClass
    AgentClass --> Loop
    Loop --> ModelBase
    Loop --> Registry
    ModelBase --> Output
    
    style AgentClass stroke-dasharray: 5 5
    style Loop stroke-dasharray: 5 5
```
Sources: [strands-ts/src/agent/agent.ts:130-153](), [strands-py/src/strands/agent/agent.py:145-185](), [strands-py/src/strands/event_loop/event_loop.py:30-40]()

---

## Hooks and Event System

The SDK uses a sophisticated event-driven architecture to allow developers to observe, modify, or interrupt agent behavior without subclassing the core `Agent`.

- **TypeScript Hooks**: Manages callbacks for specific `HookableEvent` types such as `BeforeToolCallEvent` or `AfterModelCallEvent` via `HookRegistry` [strands-ts/src/hooks/events.ts:75-98]().
- **Python Events**: Emits `TypedEvent` objects (e.g., `ModelMessageEvent`, `AgentResultEvent`) through an async generator in the event loop [strands-py/src/strands/types/_events.py:26-37]().

### Lifecycle Events Matrix
| Event Category | Purpose | Key Entities |
| :--- | :--- | :--- |
| **Lifecycle** | Brackets operations (Before/After) | `BeforeInvocationEvent`, `AfterInvocationEvent` [strands-ts/src/hooks/events.ts:139-164]() |
| **State-Change** | Signals mutation | `MessageAddedEvent`, `InitializedEvent` [strands-ts/src/hooks/events.ts:117-133]() |
| **Data/Update** | Wraps streaming or final data | `ModelStreamUpdateEvent`, `AgentResultEvent` [strands-ts/src/hooks/events.ts:81-89]() |

Sources: [strands-ts/src/hooks/events.ts:73-98](), [strands-py/src/strands/types/_events.py:26-37]()

---

## Tool Execution and Registration

Agents are augmented by tools registered in a `ToolRegistry`. Tools can be simple functions, Model Context Protocol (MCP) clients, or other agents wrapped as tools.

- **Registration**: Tools are gathered during initialization from decorators, modules, or explicit lists [strands-py/src/strands/agent/agent.py:189-198]().
- **Execution**: The agent manages `ToolUseBlock` objects emitted by the model, handles execution via `ToolCaller`, and returns `ToolResultBlock` entries to conversation history [strands-ts/src/agent/agent.ts:22-25]().
- **Structured Output**: A specialized `StructuredOutputTool` forces the model to return data conforming to a specific schema [strands-ts/src/agent/agent.ts:90-90]().

Sources: [strands-ts/src/agent/agent.ts:38-96](), [strands-py/src/strands/agent/agent.py:83-88]()

---

## State and Conversation Management

Managing context windows and persisting agent state is critical for long-running or durable agent workflows.

**Diagram: State Management Entity Mapping**
```mermaid
graph LR
    subgraph "Context Management"
        CM["ConversationManager"]
        SWCM["SlidingWindowConversationManager"]
    end

    subgraph "Persistence"
        SM["SessionManager"]
        CKPT["Checkpoint"]
    end

    subgraph "State Containers"
        AS["AgentState"]
        IS["InvocationState"]
    end

    CM -- implements --> SWCM
    SM -- manages --> AS
    CKPT -- pauses --> IS
```
Sources: [strands-ts/src/agent/agent.ts:47-49](), [strands-py/src/strands/agent/agent.py:108-112](), [strands-ts/src/session/session-manager.ts:124-128]()

- **Conversation Managers**: Handle history truncation or summarization when context limits are approached [strands-ts/src/agent/agent.ts:47-49]().
- **Checkpoints**: Provide pause points at cycle boundaries for durable execution, allowing agents to be rehydrated via a `SessionManager` [strands-ts/src/experimental/checkpoint.ts:8-12]().
- **Session Managers**: Handle serialization and storage of messages and agent state across executions [strands-ts/src/session/session-manager.ts:124-160]().

Sources: [strands-ts/src/agent/agent.ts:47-49](), [strands-ts/src/session/session-manager.ts:124-160]()

---

# Page: TypeScript Agent & Hook System

# TypeScript Agent & Hook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/_context_manager/modes/agentic/agentic_context.py](strands-py/src/strands/_context_manager/modes/agentic/agentic_context.py)
- [strands-ts/src/__tests__/index.test.ts](strands-ts/src/__tests__/index.test.ts)
- [strands-ts/src/agent/__tests__/agent.hook.test.ts](strands-ts/src/agent/__tests__/agent.hook.test.ts)
- [strands-ts/src/agent/__tests__/agent.model-routing.test.ts](strands-ts/src/agent/__tests__/agent.model-routing.test.ts)
- [strands-ts/src/agent/__tests__/agent.test.ts](strands-ts/src/agent/__tests__/agent.test.ts)
- [strands-ts/src/agent/__tests__/agent.tracer.test.node.ts](strands-ts/src/agent/__tests__/agent.tracer.test.node.ts)
- [strands-ts/src/agent/agent.ts](strands-ts/src/agent/agent.ts)
- [strands-ts/src/context-manager/modes/agentic/agentic-context.ts](strands-ts/src/context-manager/modes/agentic/agentic-context.ts)
- [strands-ts/src/conversation-manager/__tests__/token-usage-middleware.test.ts](strands-ts/src/conversation-manager/__tests__/token-usage-middleware.test.ts)
- [strands-ts/src/hooks/__tests__/events.test.ts](strands-ts/src/hooks/__tests__/events.test.ts)
- [strands-ts/src/hooks/events.ts](strands-ts/src/hooks/events.ts)
- [strands-ts/src/hooks/types.ts](strands-ts/src/hooks/types.ts)
- [strands-ts/src/index.ts](strands-ts/src/index.ts)
- [strands-ts/src/middleware/README.md](strands-ts/src/middleware/README.md)
- [strands-ts/src/middleware/__tests__/agent-middleware.test.ts](strands-ts/src/middleware/__tests__/agent-middleware.test.ts)
- [strands-ts/src/middleware/__tests__/copy-on-input.test.ts](strands-ts/src/middleware/__tests__/copy-on-input.test.ts)
- [strands-ts/src/middleware/stages.ts](strands-ts/src/middleware/stages.ts)
- [strands-ts/src/models/routing/__tests__/classifier-strategy.test.ts](strands-ts/src/models/routing/__tests__/classifier-strategy.test.ts)
- [strands-ts/src/models/routing/__tests__/fallback-strategy.test.ts](strands-ts/src/models/routing/__tests__/fallback-strategy.test.ts)
- [strands-ts/src/models/routing/__tests__/router.test.ts](strands-ts/src/models/routing/__tests__/router.test.ts)
- [strands-ts/src/models/routing/classifier-strategy.ts](strands-ts/src/models/routing/classifier-strategy.ts)
- [strands-ts/src/models/routing/fallback-strategy.ts](strands-ts/src/models/routing/fallback-strategy.ts)
- [strands-ts/src/models/routing/index.ts](strands-ts/src/models/routing/index.ts)
- [strands-ts/src/models/routing/router.ts](strands-ts/src/models/routing/router.ts)
- [strands-ts/src/session/__tests__/session-manager.test.ts](strands-ts/src/session/__tests__/session-manager.test.ts)
- [strands-ts/src/session/session-manager.ts](strands-ts/src/session/session-manager.ts)
- [strands-ts/src/types/agent.ts](strands-ts/src/types/agent.ts)
- [strands-ts/test/integ/models/classifier-strategy.test.ts](strands-ts/test/integ/models/classifier-strategy.test.ts)

</details>



## Purpose and Scope

This page provides a deep dive into the TypeScript `Agent` class (`[strands-ts/src/agent/agent.ts]()`) and its supporting ecosystem within the `@strands-agents/sdk` monorepo. It covers the `invoke` and `stream` APIs, the deferred-append execution loop, the `HookableEvent` type hierarchy, per-invocation ephemeral state (`InvocationState`), structural results (`AgentResult`), the `ToolCaller` execution proxy, and the middleware stages pipeline.

Sources: [strands-ts/src/agent/agent.ts:1-158](), [strands-ts/src/types/agent.ts:1-105]()

---

## Agent API: Invoke vs Stream

The `Agent` provides two primary asynchronous execution entry points: `stream` and `invoke` [strands-ts/src/agent/agent.ts:488-522]().

### `stream(args, options)`
The `stream` method is the core execution primitive of the SDK [strands-ts/src/agent/agent.ts:518-522](). It returns an `AsyncGenerator<AgentStreamEvent, AgentResult, unknown>` that yields stream events [strands-ts/src/agent/agent.ts:524-526]() and resolves to an `AgentResult` upon completion.
*   **Yields**: Lifecycle hook events (e.g., `BeforeModelCallEvent`, `AfterModelCallEvent`), granular model streaming chunks (`ModelStreamUpdateEvent`), and tool execution progress (`ToolStreamUpdateEvent`) [strands-ts/src/hooks/events.ts:10-48]().
*   **Return Value**: The generator's return value is an `AgentResult` object containing the terminal stop reason, complete message history, aggregated token metrics, and final invocation state [strands-ts/src/agent/agent.ts:555-559]().

### `invoke(args, options)`
A convenience wrapper around `stream()` that iterates through all generated events, discards intermediate updates, and returns the final `AgentResult` directly [strands-ts/src/agent/agent.ts:488-490]().

### `InvokeArgs`
The agent accepts a polymorphic input type (`InvokeArgs`) which normalizes different entry payloads into conversation messages [strands-ts/src/types/agent.ts:57-68]():
*   `string`: Wrapped into a `TextBlock` and appended as a user message.
*   `ContentBlock[]` | `ContentBlockData[]`: Structured content blocks forming a single user message.
*   `Message[]` | `MessageData[]`: Full message arrays prepended or appended to conversation history.
*   `InterruptResponseContent[]` | `InterruptResponseContentData[]`: Payloads used to resume execution from an interrupted state.
*   `CheckpointResumeContent`: Experimental resume payload for checkpointed executions.

Sources: [strands-ts/src/agent/agent.ts:488-559](), [strands-ts/src/types/agent.ts:57-68](), [strands-ts/src/hooks/events.ts:10-48]()

---

## The Deferred-Append Execution Loop & Middleware Pipeline

The agent operates on a "deferred-append" ReAct loop. Rather than modifying conversation history mid-turn, it invokes the model, streams chunks, executes requested tool calls, and commits final messages to the history manager only when an execution boundary is reached.

### Diagram: Natural Language Space to Code Entity Space (Agent Loop)
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Input"]
        Think["Model Reasoning & Generation"]
        Act["Tool Invocation & Execution"]
        Observe["Environment Observation"]
    end

    subgraph "Code Entity Space"
        Invoke["Agent.invoke() / Agent.stream()"]
        ModelCall["Model.stream()"]
        ToolProxy["ToolCaller.call()"]
        State["SlidingWindowConversationManager"]
    end

    Input --> Invoke
    Invoke --> ModelCall
    ModelCall --> Think
    Think --> ToolProxy
    ToolProxy --> Act
    Act --> Observe
    Observe --> State
    State -- "Next Turn" --> ModelCall
```
Sources: [strands-ts/src/agent/agent.ts:518-850](), [strands-ts/src/conversation-manager/sliding-window-conversation-manager.ts:1-50]()

### Middleware Stages Pipeline
The agent integrates a extensible middleware architecture built around distinct execution stages (`InvokeModelStage`, `AgentStreamStage`) [strands-ts/src/agent/agent.ts:54-70](). Middleware executes within three ordered phases: `Input`, `Wrap`, and `Output` [strands-ts/src/middleware/README.md:12-33]().

| Middleware Phase | Purpose | File Reference |
| :--- | :--- | :--- |
| **Input Phase** | Transforms request parameters and context before execution. | [strands-ts/src/middleware/README.md:27-28]() |
| **Wrap Phase** | Wraps the core operation, supporting cross-cutting concerns like retries or short-circuiting. | [strands-ts/src/middleware/README.md:29-30]() |
| **Output Phase** | Intercepts and transforms responses and results on exit. | [strands-ts/src/middleware/README.md:28-29]() |

Sources: [strands-ts/src/agent/agent.ts:54-70](), [strands-ts/src/middleware/README.md:1-110]()

---

## HookableEvent Hierarchy

The SDK employs an object-oriented event hierarchy (`HookableEvent`) for telemetry, logging, and plugin interception [strands-ts/src/hooks/events.ts:77-98]().

### Lifecycle Events
Lifecycle events bracket major execution blocks and support property mutations (such as cancellation flags or input rewriting).

| Event Class | Trigger Point | Writable / Mutable Fields |
| :--- | :--- | :--- |
| `BeforeInvocationEvent` | Start of `stream()` / `invoke()` [strands-ts/src/hooks/events.ts:139-143]() | `cancel` (`boolean \| string`) [strands-ts/src/hooks/events.ts:148]() |
| `BeforeModelCallEvent` | Prior to model inference dispatch [strands-ts/src/hooks/events.ts:210-213]() | `cancel`, `model` [strands-ts/src/hooks/events.ts:213-214]() |
| `AfterModelCallEvent` | Completion of a model response [strands-ts/src/hooks/events.ts:245-250]() | `retry` [strands-ts/src/hooks/events.ts:252]() |
| `BeforeToolCallEvent` | Before a specific tool execution [strands-ts/src/hooks/events.ts:345-350]() | `cancel`, `toolUse` (`ToolUseData`), `selectedTool` [strands-ts/src/hooks/events.ts:352-354]() |
| `AfterToolCallEvent` | After a tool returns its result [strands-ts/src/hooks/events.ts:390-395]() | `result` (`ToolResultBlock`) [strands-ts/src/hooks/events.ts:394]() |

### State-Change & Data Events
*   `InitializedEvent`: Dispatched when the agent finishes construction and component initialization [strands-ts/src/hooks/events.ts:115-118]().
*   `MessageAddedEvent`: Dispatched when a message is committed to conversation history [strands-ts/src/hooks/events.ts:180-192]().
*   `ModelStreamUpdateEvent`: Wraps transient model text/tool deltas during streaming [strands-ts/src/hooks/events.ts:275-285]().
*   `ToolStreamUpdateEvent`: Wraps incremental progress updates emitted by executing tools [strands-ts/src/hooks/events.ts:405-415]().

Sources: [strands-ts/src/hooks/events.ts:10-420](), [strands-ts/src/agent/agent.ts:74-95]()

---

## InvocationState & AgentResult

### InvocationState
`InvocationState` is a request-scoped, mutable `Record<string, unknown>` dictionary instantiated at the start of each invocation [strands-ts/src/types/agent.ts:70-75]().
*   **Purpose**: Shared by reference across lifecycle hooks, middleware, and tools for passing request context (e.g., `userId`, `traceId`, request-specific counters) [strands-ts/src/types/agent.ts:70-80]().
*   **Serialization**: Automatically omitted from `toJSON()` serialization across events and result payloads to prevent non-serializable handle leaks [strands-ts/src/types/agent.ts:83-87]().

### AgentResult
The structured result returned upon completion of an invocation [strands-ts/src/types/agent.ts:227-270](). Key properties include:
*   `stopReason`: Terminal condition (`endTurn`, `maxTokens`, `cancelled`, `interrupt`, etc.) [strands-ts/src/types/agent.ts:233]().
*   `messages`: Final conversation history array [strands-ts/src/types/agent.ts:245]().
*   `metrics`: Aggregated token usage and invocation timing metrics [strands-ts/src/types/agent.ts:251]().
*   `invocationState`: Final state of the ephemeral request dictionary [strands-ts/src/types/agent.ts:262]().
*   `checkpoint`: Durable execution state (if checkpointing is enabled) [strands-ts/src/types/agent.ts:268]().

Sources: [strands-ts/src/types/agent.ts:68-105](), [strands-ts/src/types/agent.ts:227-270]()

---

## ToolCaller Proxy

The `ToolCaller` acts as an execution proxy within the agent loop, managing tool resolution, concurrency strategies, and error trapping [strands-ts/src/agent/tool-caller.ts:1-30]().

### Diagram: Tool Execution Flow & Code Entity Mapping
```mermaid
sequenceDiagram
    participant AgentLoop as "Agent Loop (agent.ts)"
    participant ToolCallerProxy as "ToolCaller (tool-caller.ts)"
    participant HookRegistry as "HookRegistry (registry.ts)"
    participant ToolImpl as "InvokableTool (tool.ts)"

    AgentLoop->>ToolCallerProxy: call(toolUseBlocks)
    loop For each ToolUseBlock
        ToolCallerProxy->>HookRegistry: dispatch(BeforeToolCallEvent)
        Note over HookRegistry: Interventions can cancel or mutate input
        ToolCallerProxy->>ToolImpl: stream(toolContext)
        ToolImpl-->>AgentLoop: yield ToolStreamUpdateEvent
        ToolImpl->>ToolCallerProxy: return ToolResultBlock
        ToolCallerProxy->>HookRegistry: dispatch(AfterToolCallEvent)
    end
    ToolCallerProxy->>AgentLoop: return ToolResultBlock[]
```
Sources: [strands-ts/src/agent/agent.ts:790-820](), [strands-ts/src/agent/tool-caller.ts:1-50](), [strands-ts/src/tools/tool.ts:194-204]()

---

# Page: Python Agent & Event Loop

# Python Agent & Event Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/__init__.py](strands-py/src/strands/__init__.py)
- [strands-py/src/strands/_middleware/README.md](strands-py/src/strands/_middleware/README.md)
- [strands-py/src/strands/_middleware/__init__.py](strands-py/src/strands/_middleware/__init__.py)
- [strands-py/src/strands/_middleware/registry.py](strands-py/src/strands/_middleware/registry.py)
- [strands-py/src/strands/_middleware/stages.py](strands-py/src/strands/_middleware/stages.py)
- [strands-py/src/strands/_middleware/types.py](strands-py/src/strands/_middleware/types.py)
- [strands-py/src/strands/agent/_agent_as_tool.py](strands-py/src/strands/agent/_agent_as_tool.py)
- [strands-py/src/strands/agent/agent.py](strands-py/src/strands/agent/agent.py)
- [strands-py/src/strands/agent/agent_result.py](strands-py/src/strands/agent/agent_result.py)
- [strands-py/src/strands/background_tasks/__init__.py](strands-py/src/strands/background_tasks/__init__.py)
- [strands-py/src/strands/background_tasks/_types.py](strands-py/src/strands/background_tasks/_types.py)
- [strands-py/src/strands/event_loop/event_loop.py](strands-py/src/strands/event_loop/event_loop.py)
- [strands-py/src/strands/event_loop/streaming.py](strands-py/src/strands/event_loop/streaming.py)
- [strands-py/src/strands/experimental/checkpoint/checkpoint.py](strands-py/src/strands/experimental/checkpoint/checkpoint.py)
- [strands-py/src/strands/hooks/_type_inference.py](strands-py/src/strands/hooks/_type_inference.py)
- [strands-py/src/strands/hooks/events.py](strands-py/src/strands/hooks/events.py)
- [strands-py/src/strands/hooks/registry.py](strands-py/src/strands/hooks/registry.py)
- [strands-py/src/strands/interrupt.py](strands-py/src/strands/interrupt.py)
- [strands-py/src/strands/telemetry/metrics.py](strands-py/src/strands/telemetry/metrics.py)
- [strands-py/src/strands/telemetry/tracer.py](strands-py/src/strands/telemetry/tracer.py)
- [strands-py/src/strands/tools/decorator.py](strands-py/src/strands/tools/decorator.py)
- [strands-py/src/strands/tools/executors/_executor.py](strands-py/src/strands/tools/executors/_executor.py)
- [strands-py/src/strands/types/__init__.py](strands-py/src/strands/types/__init__.py)
- [strands-py/src/strands/types/_events.py](strands-py/src/strands/types/_events.py)
- [strands-py/src/strands/types/agent.py](strands-py/src/strands/types/agent.py)
- [strands-py/src/strands/types/event_loop.py](strands-py/src/strands/types/event_loop.py)
- [strands-py/src/strands/types/json_dict.py](strands-py/src/strands/types/json_dict.py)
- [strands-py/src/strands/types/streaming.py](strands-py/src/strands/types/streaming.py)
- [strands-py/src/strands/types/tools.py](strands-py/src/strands/types/tools.py)
- [strands-py/tests/fixtures/mocked_model_provider.py](strands-py/tests/fixtures/mocked_model_provider.py)
- [strands-py/tests/strands/agent/test_agent.py](strands-py/tests/strands/agent/test_agent.py)
- [strands-py/tests/strands/agent/test_agent_cancellation.py](strands-py/tests/strands/agent/test_agent_cancellation.py)
- [strands-py/tests/strands/agent/test_agent_delegation.py](strands-py/tests/strands/agent/test_agent_delegation.py)
- [strands-py/tests/strands/agent/test_agent_hooks.py](strands-py/tests/strands/agent/test_agent_hooks.py)
- [strands-py/tests/strands/agent/test_agent_limits.py](strands-py/tests/strands/agent/test_agent_limits.py)
- [strands-py/tests/strands/agent/test_agent_result.py](strands-py/tests/strands/agent/test_agent_result.py)
- [strands-py/tests/strands/event_loop/test_event_loop.py](strands-py/tests/strands/event_loop/test_event_loop.py)
- [strands-py/tests/strands/event_loop/test_event_loop_metadata.py](strands-py/tests/strands/event_loop/test_event_loop_metadata.py)
- [strands-py/tests/strands/event_loop/test_event_loop_structured_output.py](strands-py/tests/strands/event_loop/test_event_loop_structured_output.py)
- [strands-py/tests/strands/event_loop/test_streaming.py](strands-py/tests/strands/event_loop/test_streaming.py)
- [strands-py/tests/strands/event_loop/test_streaming_structured_output.py](strands-py/tests/strands/event_loop/test_streaming_structured_output.py)
- [strands-py/tests/strands/experimental/checkpoint/test_checkpoint.py](strands-py/tests/strands/experimental/checkpoint/test_checkpoint.py)
- [strands-py/tests/strands/hooks/test_registry.py](strands-py/tests/strands/hooks/test_registry.py)
- [strands-py/tests/strands/middleware/test_agent_middleware.py](strands-py/tests/strands/middleware/test_agent_middleware.py)
- [strands-py/tests/strands/middleware/test_agent_stream_middleware.py](strands-py/tests/strands/middleware/test_agent_stream_middleware.py)
- [strands-py/tests/strands/middleware/test_execute_tool_middleware.py](strands-py/tests/strands/middleware/test_execute_tool_middleware.py)
- [strands-py/tests/strands/middleware/test_middleware_interrupts.py](strands-py/tests/strands/middleware/test_middleware_interrupts.py)
- [strands-py/tests/strands/middleware/test_registry.py](strands-py/tests/strands/middleware/test_registry.py)
- [strands-py/tests/strands/telemetry/test_metrics.py](strands-py/tests/strands/telemetry/test_metrics.py)
- [strands-py/tests/strands/telemetry/test_tracer.py](strands-py/tests/strands/telemetry/test_tracer.py)
- [strands-py/tests/strands/test_interrupt.py](strands-py/tests/strands/test_interrupt.py)
- [strands-py/tests/strands/tools/executors/conftest.py](strands-py/tests/strands/tools/executors/conftest.py)
- [strands-py/tests/strands/tools/executors/test_executor.py](strands-py/tests/strands/tools/executors/test_executor.py)
- [strands-py/tests/strands/tools/test_decorator.py](strands-py/tests/strands/tools/test_decorator.py)
- [strands-ts/src/models/__tests__/streaming.test.ts](strands-ts/src/models/__tests__/streaming.test.ts)
- [strands-ts/src/models/streaming.ts](strands-ts/src/models/streaming.ts)
- [strands-ts/src/telemetry/__tests__/tracer.test.node.ts](strands-ts/src/telemetry/__tests__/tracer.test.node.ts)
- [strands-ts/src/telemetry/tracer.ts](strands-ts/src/telemetry/tracer.ts)

</details>



The Python `Agent` class serves as the primary entry point for orchestrating interactions between foundation models, tools, and conversation history in the SDK. It implements a robust ReAct (Reasoning and Acting) pattern through a central event loop, supporting asynchronous execution, streaming aggregation, hook registries, middleware interceptors, structured outputs, checkpoints, and fine-grained cancellation handling.

Sources: [strands-py/src/strands/agent/agent.py:1-182]()

---

## Agent API & Invocation

The `Agent` class provides a unified interface for both natural language conversation and direct method-style tool access [strands-py/src/strands/agent/agent.py:6-10](). It inherits from `AgentBase` and `LocalAgent` [strands-py/src/strands/agent/agent.py:171-171]() and manages internal states, tool registries, and conversation context.

### Interaction Patterns

| Method | Description |
| :--- | :--- |
| `__call__` | Convenience wrapper for `invoke_async` allowing direct invocation like `agent("Analyze this data")` [strands-py/src/strands/agent/agent.py:6-10](). |
| `invoke_async` | Executes the agent loop asynchronously and returns a final `AgentResult` object containing messages, usage metrics, and traces. |
| `stream_async` | Asynchronous generator that yields `TypedEvent` items incrementally as the agent reasons and executes tools. |
| `agent.tool.<name>` | Direct execution of registered tools via the `_ToolCaller` proxy [strands-py/src/strands/agent/agent.py:180-180](). |

### Concurrency and Idempotency
Concurrent invocations on the same agent instance are controlled via a `_ConcurrencyController` [strands-py/src/strands/agent/agent.py:104-104](). Depending on the configured `ConcurrentInvocationMode` [strands-py/src/strands/types/agent.py:90-90](), overlapping calls will either trigger a `ConcurrencyException` [strands-py/src/strands/types/exceptions.py:40-40](), queue safely using idempotency tracking, or allow unsafe reentrant execution.

### Threading and Cancellation
The agent supports cancellation via a `threading.Event` object supplied as `_cancel_signal` [strands-py/src/strands/event_loop/event_loop.py:163-163](). An internal watcher (`_link_cancel_signal`) polls external caller signals and propagates them to internal checkpoints and model streams [strands-py/src/strands/agent/agent.py:120-134]().

Sources: [strands-py/src/strands/agent/agent.py:6-182](), [strands-py/src/strands/types/agent.py:90-90]()

---

## The Event Loop Cycle & ReAct Pattern

The core execution logic is driven by `event_loop_cycle` [strands-py/src/strands/event_loop/event_loop.py:189-195](), which processes a single conversation turn involving model calls and tool executions.

Title: ReAct Execution Flow and Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Input / Prompt"]
        ModelReasoning["Model Reasoning (Thought)"]
        FinalResponse["Final Assistant Answer"]
    end

    subgraph "Code Entity Space"
        Invoke["Agent.invoke_async()"]
        Cycle["event_loop_cycle()"]
        StreamMsg["stream_messages()"]
        ModelCall["Model.stream()"]
        ToolExec["ToolExecutor._execute()"]
        CheckLimits["_check_limits()"]
    end

    UserPrompt --> Invoke
    Invoke --> Cycle
    Cycle --> CheckLimits
    CheckLimits --> StreamMsg
    StreamMsg --> ModelCall
    ModelCall --> ModelReasoning
    ModelReasoning --> ToolDecision{Tool Requested?}
    ToolDecision -- "Yes" --> ToolExec
    ToolExec --> Cycle
    ToolDecision -- "No" --> FinalResponse
    FinalResponse --> StopEvent["EventLoopStopEvent"]
```

Sources: [strands-py/src/strands/event_loop/event_loop.py:182-288](), [strands-py/src/strands/agent/agent.py:508-545]()

---

## Streaming Aggregation

Streaming responses from foundation models are processed by `stream_messages` [strands-py/src/strands/event_loop/streaming.py:1-54]() and auxiliary helper functions. As chunks stream in from `Model.stream()` [strands-py/src/strands/event_loop/streaming.py:13-13](), the event loop aggregates:
- **Text deltas**: Assembled via `TextStreamEvent` and content block accumulators.
- **Tool uses**: Handled through `handle_content_block_start` and incremental JSON argument parsing (`ToolUseStreamEvent`) [strands-py/src/strands/types/_events.py:146-146]().
- **Message normalization**: `_normalize_messages()` ensures blank text blocks are appropriately scrubbed or padded with `[blank text]` and guarantees tool use names are validated before appending to history [strands-py/src/strands/event_loop/streaming.py:48-114]().

Sources: [strands-py/src/strands/event_loop/streaming.py:1-193](), [strands-py/src/strands/types/_events.py:1-215]()

---

## Hooks Registry & Middleware Package

The agent provides two interceptor mechanisms for modifying execution behavior:

### Hook Registry
The `HookRegistry` manages callback functions attached to lifecycle events such as `BeforeInvocationEvent`, `BeforeModelCallEvent`, `AfterToolCallEvent`, and `MessageAddedEvent` [strands-py/src/strands/agent/agent.py:56-66](). Hooks can inspect state, inject messages, or request retries.

### Middleware Package (`_middleware`)
The `_middleware` package provides structured interception pipelines (`MiddlewareRegistry`) [strands-py/src/strands/_middleware/registry.py:1-50]() across three primary execution stages:
1. **`InvokeModelStage`**: Intercepts LLM calls, enabling prompt rewriting or response mocking [strands-py/src/strands/_middleware/stages.py:19-19]().
2. **`ExecuteToolStage`**: Intercepts tool execution, allowing argument sanitization or policy enforcement [strands-py/src/strands/_middleware/stages.py:17-17]().
3. **`AgentStreamStage`**: Intercepts stream generation passes [strands-py/src/strands/_middleware/stages.py:54-54]().

Sources: [strands-py/src/strands/agent/agent.py:53-67](), [strands-py/src/strands/_middleware/stages.py:1-54]()

---

## Execution Limits & Budgeting

The event loop evaluates per-invocation constraints via `_check_limits` [strands-py/src/strands/event_loop/event_loop.py:69-82]() to prevent runaway loops or excessive token consumption.

| Limit Key | Description | Priority |
| :--- | :--- | :--- |
| `turns` | Maximum number of ReAct cycles (model-tool iterations) [strands-py/src/strands/event_loop/event_loop.py:93-95](). | 1 |
| `total_tokens` | Cumulative input + output token cap for the invocation [strands-py/src/strands/event_loop/event_loop.py:96-98](). | 2 |
| `output_tokens` | Maximum generation tokens allowed across the invocation [strands-py/src/strands/event_loop/event_loop.py:99-101](). | 3 |

If a limit threshold is reached, the loop stops execution and returns a corresponding stop reason (`limit_turns`, `limit_total_tokens`, or `limit_output_tokens`).

Sources: [strands-py/src/strands/event_loop/event_loop.py:69-103]()

---

## Structured Output

The agent supports structured output via `StructuredOutputContext` [strands-py/src/strands/tools/structured_output/_structured_output_context.py:17-21](). When a Pydantic model is supplied:
1. The agent injects a specialized prompt instruction and registers a hidden parsing tool.
2. If the model returns a conversational text response instead of invoking the structured tool, the loop forces a re-prompt turn [strands-py/tests/strands/event_loop/test_event_loop_structured_output.py:144-178]().
3. Upon successful tool call execution, the final `AgentResult` populates the `structured_output` attribute with the validated Pydantic model instance [strands-py/src/strands/agent/agent_result.py:40-40]().

Sources: [strands-py/src/strands/tools/structured_output/_structured_output_context.py:1-40](), [strands-py/tests/strands/event_loop/test_event_loop_structured_output.py:144-207]()

---

## Checkpoints, Limits, Interrupts & Cancellation

Checkpoints enable durable, pause-and-resume execution across process boundaries [strands-py/src/strands/experimental/checkpoint/checkpoint.py:1-6]().

### Checkpoint Positions
- **`after_model`**: Triggered after the model requests tool calls, before tool execution runs [strands-py/src/strands/experimental/checkpoint/checkpoint.py:13-13]().
- **`after_tools`**: Triggered after tools finish executing, before the model processes results [strands-py/src/strands/experimental/checkpoint/checkpoint.py:14-14]().

Title: Checkpoint Pause-and-Resume Sequence
```mermaid
sequenceDiagram
    participant App as Application
    participant Agent as Agent Instance
    participant LLM as Model Provider

    App->>Agent: invoke_async(prompt, checkpointing=True)
    Agent->>LLM: Stream Request
    LLM-->>Agent: tool_use(name="search")
    Note over Agent: Position: after_model
    Agent-->>App: AgentResult(stop_reason="checkpoint", checkpoint=Checkpoint(position="after_model"))
    
    Note over App: App serializes state and session
    App->>Agent: invoke_async(checkpoint_resume=...)
    Agent->>Agent: Execute tools / continue loop
    Note over Agent: Position: after_tools
    Agent-->>App: AgentResult(stop_reason="checkpoint", checkpoint=Checkpoint(position="after_tools"))
```

### Interrupts & Cancellation
- **Interrupts**: Handled via `InterruptException` and `_InterruptState` when user input or approval is required mid-execution [strands-py/src/strands/interrupt.py:1-68]().
- **Cancellation**: Managed through cooperative cancellation signals (`threading.Event`), ensuring active model streams and tool executors terminate cleanly when cancelled [strands-py/src/strands/agent/agent.py:120-134]().

Sources: [strands-py/src/strands/experimental/checkpoint/checkpoint.py:1-50](), [strands-py/src/strands/interrupt.py:1-100](), [strands-py/src/strands/agent/agent.py:120-134]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/background_tasks/_background_tasks.py](strands-py/src/strands/background_tasks/_background_tasks.py)
- [strands-py/src/strands/tools/loader.py](strands-py/src/strands/tools/loader.py)
- [strands-py/src/strands/tools/registry.py](strands-py/src/strands/tools/registry.py)
- [strands-py/src/strands/tools/tools.py](strands-py/src/strands/tools/tools.py)
- [strands-py/src/strands/vended_interventions/cedar/__init__.py](strands-py/src/strands/vended_interventions/cedar/__init__.py)
- [strands-py/tests/strands/background_tasks/test_background_tasks.py](strands-py/tests/strands/background_tasks/test_background_tasks.py)
- [strands-py/tests/strands/tools/test_registry.py](strands-py/tests/strands/tools/test_registry.py)
- [strands-py/tests/strands/tools/test_tools.py](strands-py/tests/strands/tools/test_tools.py)
- [strands-py/tests/strands/vended_interventions/cedar/test_cedar_authorization.py](strands-py/tests/strands/vended_interventions/cedar/test_cedar_authorization.py)
- [strands-py/tests/strands/vended_interventions/cedar/test_cedar_integration.py](strands-py/tests/strands/vended_interventions/cedar/test_cedar_integration.py)
- [strands-py/tests/strands/vended_interventions/cedar/test_schema_generator.py](strands-py/tests/strands/vended_interventions/cedar/test_schema_generator.py)
- [strands-ts/src/__fixtures__/tool-helpers.ts](strands-ts/src/__fixtures__/tool-helpers.ts)
- [strands-ts/src/agent/__tests__/agent-as-tool.test.ts](strands-ts/src/agent/__tests__/agent-as-tool.test.ts)
- [strands-ts/src/agent/__tests__/agent-delegation.test.ts](strands-ts/src/agent/__tests__/agent-delegation.test.ts)
- [strands-ts/src/agent/__tests__/tool-caller.test.ts](strands-ts/src/agent/__tests__/tool-caller.test.ts)
- [strands-ts/src/agent/agent-as-tool.ts](strands-ts/src/agent/agent-as-tool.ts)
- [strands-ts/src/agent/agent-delegation.ts](strands-ts/src/agent/agent-delegation.ts)
- [strands-ts/src/agent/tool-caller.ts](strands-ts/src/agent/tool-caller.ts)
- [strands-ts/src/background-tasks/__tests__/background-tasks.test.ts](strands-ts/src/background-tasks/__tests__/background-tasks.test.ts)
- [strands-ts/src/background-tasks/background-tasks.ts](strands-ts/src/background-tasks/background-tasks.ts)
- [strands-ts/src/background-tasks/errors.ts](strands-ts/src/background-tasks/errors.ts)
- [strands-ts/src/background-tasks/in-process/__tests__/engine-execution.test.ts](strands-ts/src/background-tasks/in-process/__tests__/engine-execution.test.ts)
- [strands-ts/src/background-tasks/in-process/__tests__/engine-test-helpers.ts](strands-ts/src/background-tasks/in-process/__tests__/engine-test-helpers.ts)
- [strands-ts/src/background-tasks/in-process/__tests__/engine-transitions.test.ts](strands-ts/src/background-tasks/in-process/__tests__/engine-transitions.test.ts)
- [strands-ts/src/background-tasks/in-process/__tests__/manager.test.ts](strands-ts/src/background-tasks/in-process/__tests__/manager.test.ts)
- [strands-ts/src/background-tasks/in-process/engine.ts](strands-ts/src/background-tasks/in-process/engine.ts)
- [strands-ts/src/background-tasks/in-process/manager.ts](strands-ts/src/background-tasks/in-process/manager.ts)
- [strands-ts/src/background-tasks/in-process/types.ts](strands-ts/src/background-tasks/in-process/types.ts)
- [strands-ts/src/background-tasks/manager.ts](strands-ts/src/background-tasks/manager.ts)
- [strands-ts/src/background-tasks/timer.ts](strands-ts/src/background-tasks/timer.ts)
- [strands-ts/src/background-tasks/types.ts](strands-ts/src/background-tasks/types.ts)
- [strands-ts/src/registry/__tests__/tool-registry.test.ts](strands-ts/src/registry/__tests__/tool-registry.test.ts)
- [strands-ts/src/registry/tool-registry.ts](strands-ts/src/registry/tool-registry.ts)
- [strands-ts/src/tools/__tests__/tool.test.ts](strands-ts/src/tools/__tests__/tool.test.ts)
- [strands-ts/src/tools/executors/executor.ts](strands-ts/src/tools/executors/executor.ts)
- [strands-ts/src/tools/function-tool.ts](strands-ts/src/tools/function-tool.ts)
- [strands-ts/src/tools/tool.ts](strands-ts/src/tools/tool.ts)
- [strands-ts/src/vended-plugins/context-offloader/__tests__/plugin.test.node.ts](strands-ts/src/vended-plugins/context-offloader/__tests__/plugin.test.node.ts)
- [strands-ts/src/vended-plugins/skills/__tests__/agent-skills.test.node.ts](strands-ts/src/vended-plugins/skills/__tests__/agent-skills.test.node.ts)
- [strands-ts/src/vended-plugins/skills/agent-skills.ts](strands-ts/src/vended-plugins/skills/agent-skills.ts)
- [strands-ts/src/vended-plugins/skills/index.ts](strands-ts/src/vended-plugins/skills/index.ts)
- [strands-ts/src/vended-tools/bash/README.md](strands-ts/src/vended-tools/bash/README.md)
- [strands-ts/src/vended-tools/bash/__tests__/bash.test.node.ts](strands-ts/src/vended-tools/bash/__tests__/bash.test.node.ts)
- [strands-ts/src/vended-tools/file-editor/__tests__/file-editor.test.node.ts](strands-ts/src/vended-tools/file-editor/__tests__/file-editor.test.node.ts)
- [strands-ts/src/vended-tools/file-editor/file-editor.ts](strands-ts/src/vended-tools/file-editor/file-editor.ts)
- [strands-ts/test/integ/skills/agent-skills.test.node.ts](strands-ts/test/integ/skills/agent-skills.test.node.ts)

</details>



The Tool System provides a unified interface for agents to interact with external environments, execute code, perform structured data validation, delegate tasks to sub-agents, and manage background execution. It supports both synchronous and asynchronous execution, streaming progress updates, and concurrent tool invocation across both Python and TypeScript SDKs.

## Purpose and Scope

This page covers the architecture, definition, registration, execution, delegation, and background execution of tools in both `strands-py` and `strands-ts`. It details how language-specific decorators and factories translate into standard tool specifications, how registries handle lookup normalization, how execution modes (sequential vs. concurrent) operate, and how advanced patterns like agent-as-tool and background task orchestration are implemented.

Sources: [strands-ts/src/tools/tool.ts:1-200](), [strands-py/src/strands/tools/registry.py:1-159](), [strands-py/src/strands/background_tasks/_background_tasks.py:1-120]()

---

## Tool Definition and Registration

Tools are defined using language-specific constructs that abstract away JSON schema generation and execution logic.

### Python: The `@tool` Decorator
In the Python SDK, tools are defined using the `@tool` decorator [strands-py/src/strands/tools/decorator.py:20-20](). This decorator utilizes `FunctionToolMetadata` to inspect function signatures and docstrings, automatically generating a `ToolSpec` and a Pydantic `input_model` for validation [strands-py/src/strands/tools/decorator.py:79-116](). The decorator also handles the injection of `ToolContext` if specified in the function signature [strands-py/src/strands/tools/decorator.py:178-180]().

### TypeScript: `FunctionTool` and `tool()`
In TypeScript, tools are instances of the `Tool` abstract class [strands-ts/src/tools/tool.ts:104-104]().
*   **`FunctionTool`**: Wraps standard callbacks, handling conversion of return values (Promises, Generators, or sync values) into `ToolResultBlock` [strands-ts/src/tools/function-tool.ts:100-147]().
*   **`tool()` factory function**: This factory function [strands-ts/src/tools/tool-factory.ts:26-26]() is the primary way to define tools. It can accept either a `ZodSchema` or a plain `JSONSchema` for input validation. If a `ZodSchema` is provided, it internally uses `ZodTool` for enhanced validation and type inference [strands-ts/src/tools/tool-factory.ts:74-82]().

| Feature | TypeScript Entity | Python Entity |
| :--- | :--- | :--- |
| **Base Class** | `Tool` [strands-ts/src/tools/tool.ts:104-104]() | `AgentTool` [strands-py/src/strands/types/tools.py:70-70]() |
| **Registration** | `ToolRegistry` [strands-ts/src/registry/tool-registry.ts:7-7]() | `ToolRegistry` [strands-py/src/strands/tools/registry.py:30-30]() |
| **Decorator/Factory** | `tool()` [strands-ts/src/tools/tool-factory.ts:26-26]() | `@tool` [strands-py/src/strands/tools/decorator.py:20-20]() |
| **Validation** | `ZodTool` [strands-ts/src/tools/zod-tool.ts:52-52]() | `FunctionToolMetadata` [strands-py/src/strands/tools/decorator.py:79-79]() |

### Tool Registry
The `ToolRegistry` manages the lifecycle of tools within an agent. In TypeScript, it enforces strict naming conventions: alphanumeric characters, hyphens, and underscores, with a length between 1 and 64 characters [strands-ts/src/registry/tool-registry.ts:130-141]().

**Resolution Logic:**
The registry supports flexible lookup to handle variations in how models might call a tool:
1.  **Exact Match**: Direct lookup in the internal map [strands-ts/src/registry/tool-registry.ts:79-82]().
2.  **Normalization**: Converts underscores to hyphens (e.g., `my_tool` -> `my-tool`) [strands-ts/src/registry/tool-registry.ts:87-92]().
3.  **Case-Insensitivity**: Fallback to case-insensitive matching [strands-ts/src/registry/tool-registry.ts:95-99]().

Sources: [strands-ts/src/registry/tool-registry.ts:7-161](), [strands-py/src/strands/tools/registry.py:30-159](), [strands-ts/src/tools/zod-tool.ts:52-112](), [strands-py/src/strands/tools/decorator.py:20-20](), [strands-py/src/strands/tools/decorator.py:79-116](), [strands-py/src/strands/tools/decorator.py:178-180](), [strands-ts/src/tools/tool-factory.ts:26-26](), [strands-ts/src/tools/tool-factory.ts:74-82]()

---

## Tool Execution Flow

Tool execution occurs within the agent loop after a model produces a `toolUse` block.

### Execution Lifecycle Diagram
The following diagram illustrates the flow from a model's request to the execution of code within the SDK.

**Natural Language to Code Entity Space: Tool Execution**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ModelOutput: Use weather_tool"]
    end

    subgraph "CodeEntitySpace"
        B["Agent.invoke"]
        C["ToolRegistry.resolve"]
        D["ToolExecutor"]
        E["Tool.stream"]
        F["ToolResultBlock"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> B
```
Sources: [strands-ts/src/registry/tool-registry.ts:77-102](), [strands-ts/src/tools/function-tool.ts:175-206](), [strands-py/src/strands/tools/decorator.py:311-344]()

### Concurrent vs Sequential Execution
The SDK supports two modes of execution for multiple tool calls within a single model turn:
*   **Sequential**: Tools are executed one after another in the order they were requested by the model. This is handled by `SequentialToolExecutor` [strands-ts/src/tools/executors/sequential.ts:10-10](), [strands-py/src/strands/tools/executors/sequential.py:10-10]().
*   **Concurrent**: Tools are executed in parallel. This is the default behavior in both SDKs. In Python, `ConcurrentToolExecutor` uses `asyncio.create_task` and an `asyncio.Queue` to stream events from multiple running tools back to the agent loop [strands-py/src/strands/tools/executors/concurrent.py:47-86](). In TypeScript, `ConcurrentToolExecutor` manages parallel execution of tool streams [strands-ts/src/tools/executors/concurrent.ts:10-10]().

Sources: [strands-ts/src/tools/executors/sequential.ts:10-10](), [strands-py/src/strands/tools/executors/sequential.py:10-10](), [strands-py/src/strands/tools/executors/concurrent.py:47-86](), [strands-ts/src/tools/executors/concurrent.ts:10-10]()

### Tool Context and Interrupts
When a tool is executed, it receives a `ToolContext` [strands-ts/src/tools/tool.ts:13-39](), [strands-py/src/strands/types/tools.py:10-36](). This context provides access to the `toolUse` request, the `agent` instance, `invocationState`, and cancellation signals. Tools can signal a need for human intervention or pause execution by triggering interrupts [strands-ts/src/tools/tool.ts:13-39](), [strands-py/tests/strands/tools/test_decorator.py:146-169]().

Sources: [strands-ts/src/tools/tool.ts:13-39](), [strands-py/src/strands/types/tools.py:10-36](), [strands-py/tests/strands/tools/test_decorator.py:146-169]()

---

## Agent-as-Tool and Delegation

Agents can be exposed as tools to other agents, enabling multi-agent hierarchical delegation patterns (e.g., an orchestrator delegating subtasks to specialist agents).

*   **`AgentAsTool`**: Encapsulates an `Agent` instance into a standard `Tool` interface (`AgentAsTool` in TS [strands-ts/src/agent/agent-as-tool.ts:1-50](), `_AgentAsTool` in Python [strands-py/src/strands/agent/_agent_as_tool.py:1-50]()).
*   **Delegation Options**: When calling `agent.asTool({ delegate: true })`, the wrapper adapts input parameters (such as `input` strings) and manages recursive invocation lifecycles.
*   **Single-Call Enforcement & Retries**: During model turns where delegation occurs, the SDK enforces single-tool execution rules via hooks (`BeforeToolsEvent`, `AfterToolsEvent`), cancelling conflicting concurrent tool calls and triggering a model retry if necessary [strands-ts/src/agent/__tests__/agent-delegation.test.ts:96-131]().

Sources: [strands-ts/src/agent/agent-as-tool.ts:1-100](), [strands-py/src/strands/agent/_agent_as_tool.py:1-100](), [strands-ts/src/agent/__tests__/agent-delegation.test.ts:1-161]()

---

## Background Tasks

The background task system allows long-running tools to execute asynchronously outside the standard blocking foreground execution loop.

### Policy Configuration and Routing
Background execution is governed by `BackgroundTasksConfig` and managed by the `BackgroundTasks` plugin [strands-py/src/strands/background_tasks/_background_tasks.py:57-80](), [strands-ts/src/background-tasks/background-tasks.ts:48-60]().
*   **Execution Modes**: Tools can be configured with policies: `never`, `always`, or `agentic` (where the model decides via the `_background_execution` boolean property) [strands-py/src/strands/background_tasks/_background_tasks.py:47-56](), [strands-ts/src/background-tasks/background-tasks.ts:152-168]().
*   **Management Tool**: The plugin automatically registers a control tool (`strands_manage_background_task` / `_MANAGE_TOOL_NAME`) that enables the agent to list, get status, or cancel running background tasks [strands-py/src/strands/background_tasks/_background_tasks.py:124-133](), [strands-ts/src/background-tasks/background-tasks.ts:70-95]().
*   **Task Manager**: `InProcessTaskManager` handles concurrency limits, timeouts, and persistence of task states into the agent's application state [strands-py/src/strands/background_tasks/_background_tasks.py:112-117](), [strands-ts/src/background-tasks/background-tasks.ts:113-120]().

**Natural Language to Code Entity Space: Background Task Dispatch**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Model Output: Run tool with _background_execution: true"]
    end

    subgraph "CodeEntitySpace"
        B["BackgroundTasks.routeToolCall"]
        C["InProcessTaskManager.submit"]
        D["ToolExecutor._executeBackground"]
        E["strands_manage_background_task Delivery"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
```
Sources: [strands-py/src/strands/background_tasks/_background_tasks.py:57-165](), [strands-ts/src/background-tasks/background-tasks.ts:48-168](), [strands-ts/src/background-tasks/__tests__/background-tasks.test.ts:31-104]()

---

## Structured Output Tools

The SDK implements structured output by treating the desired schema as a specialized tool call.

*   **Schema Generation**: Python uses `FunctionToolMetadata` to create Pydantic models from type hints and docstrings [strands-py/src/strands/tools/decorator.py:116-116](). TypeScript's `tool()` factory converts Zod schemas to JSON Schema for tool input validation [strands-ts/src/tools/zod-tool.ts:93-93]().
*   **Validation**: `ZodTool` performs validation before executing callbacks [strands-ts/src/tools/zod-tool.ts:106-106](). Python's `@tool` decorator uses generated Pydantic models for input validation [strands-py/src/strands/tools/decorator.py:311-311]().

Sources: [strands-ts/src/tools/zod-tool.ts:80-112](), [strands-py/src/strands/tools/decorator.py:118-174]()

---

## Dynamic Tool Loading

The Python SDK includes a `loader` module to ingest tools from external sources:
*   **File Paths**: Loading `.py` files using `load_tools_from_file_path` [strands-py/src/strands/tools/loader.py:99-117]().
*   **Module Paths**: Importing specific tools via `module.path:tool_name` syntax [strands-py/src/strands/tools/loader.py:120-148]().
*   **Namespacing**: Uses `_TOOL_MODULE_PREFIX` when injecting dynamically loaded modules into `sys.modules` [strands-py/src/strands/tools/loader.py:19-61]().

Sources: [strands-py/src/strands/tools/loader.py:1-172](), [strands-py/src/strands/tools/registry.py:44-159]()

---

# Page: Conversation Management

# Conversation Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/_context_manager/modes/__init__.py](strands-py/src/strands/_context_manager/modes/__init__.py)
- [strands-py/src/strands/_context_manager/modes/agentic/__init__.py](strands-py/src/strands/_context_manager/modes/agentic/__init__.py)
- [strands-py/src/strands/agent/conversation_manager/compression/__init__.py](strands-py/src/strands/agent/conversation_manager/compression/__init__.py)
- [strands-py/src/strands/agent/conversation_manager/compression/context_compression.py](strands-py/src/strands/agent/conversation_manager/compression/context_compression.py)
- [strands-py/src/strands/agent/conversation_manager/compression/pin_message.py](strands-py/src/strands/agent/conversation_manager/compression/pin_message.py)
- [strands-py/src/strands/agent/conversation_manager/conversation_manager.py](strands-py/src/strands/agent/conversation_manager/conversation_manager.py)
- [strands-py/src/strands/agent/conversation_manager/sliding_window_conversation_manager.py](strands-py/src/strands/agent/conversation_manager/sliding_window_conversation_manager.py)
- [strands-py/src/strands/agent/conversation_manager/summarizing_conversation_manager.py](strands-py/src/strands/agent/conversation_manager/summarizing_conversation_manager.py)
- [strands-py/tests/strands/agent/conversation_manager/test_context_compression.py](strands-py/tests/strands/agent/conversation_manager/test_context_compression.py)
- [strands-py/tests/strands/agent/test_conversation_manager.py](strands-py/tests/strands/agent/test_conversation_manager.py)
- [strands-py/tests/strands/agent/test_pin_message.py](strands-py/tests/strands/agent/test_pin_message.py)
- [strands-py/tests/strands/agent/test_summarizing_conversation_manager.py](strands-py/tests/strands/agent/test_summarizing_conversation_manager.py)
- [strands-ts/src/conversation-manager/__tests__/agentic-context.test.ts](strands-ts/src/conversation-manager/__tests__/agentic-context.test.ts)
- [strands-ts/src/conversation-manager/__tests__/context-compression.test.ts](strands-ts/src/conversation-manager/__tests__/context-compression.test.ts)
- [strands-ts/src/conversation-manager/__tests__/conversation-manager.test.ts](strands-ts/src/conversation-manager/__tests__/conversation-manager.test.ts)
- [strands-ts/src/conversation-manager/__tests__/null-conversation-manager.test.ts](strands-ts/src/conversation-manager/__tests__/null-conversation-manager.test.ts)
- [strands-ts/src/conversation-manager/__tests__/pin.test.ts](strands-ts/src/conversation-manager/__tests__/pin.test.ts)
- [strands-ts/src/conversation-manager/__tests__/sliding-window-conversation-manager.test.ts](strands-ts/src/conversation-manager/__tests__/sliding-window-conversation-manager.test.ts)
- [strands-ts/src/conversation-manager/__tests__/summarizing-conversation-manager.test.ts](strands-ts/src/conversation-manager/__tests__/summarizing-conversation-manager.test.ts)
- [strands-ts/src/conversation-manager/compression/context-compression.ts](strands-ts/src/conversation-manager/compression/context-compression.ts)
- [strands-ts/src/conversation-manager/compression/pin-message.ts](strands-ts/src/conversation-manager/compression/pin-message.ts)
- [strands-ts/src/conversation-manager/conversation-manager.ts](strands-ts/src/conversation-manager/conversation-manager.ts)
- [strands-ts/src/conversation-manager/sliding-window-conversation-manager.ts](strands-ts/src/conversation-manager/sliding-window-conversation-manager.ts)
- [strands-ts/src/conversation-manager/summarizing-conversation-manager.ts](strands-ts/src/conversation-manager/summarizing-conversation-manager.ts)

</details>



Conversation Management in the Strands SDK provides strategies for maintaining a healthy conversation history. This system prevents context window overflows, manages token budgets, and ensures that the model receives the most relevant information while staying within technical and cost limits.

## Overview & Scope

The conversation management system operates through two primary mechanisms:
1.  **Reactive Overflow Recovery**: Triggered when a model provider returns a `ContextWindowOverflowError` (TS) or `ContextWindowOverflowException` (Python). The manager reduces the history and requests an immediate retry of the model call [strands-ts/src/conversation-manager/conversation-manager.ts:167-173](), [strands-py/src/strands/agent/conversation_manager/conversation_manager.py:46-55]().
2.  **Proactive Compression**: Triggered before a model call if the projected token count exceeds a configurable threshold (defaulting to 70% of the context window) [strands-ts/src/conversation-manager/conversation-manager.ts:176-182](), [strands-py/src/strands/agent/conversation_manager/conversation_manager.py:57-64]().

### Code Entity Space to Natural Language Space

The following diagram maps the logical management strategies to their specific implementation classes and the event hooks they utilize across the SDKs.

**Conversation Management Implementation Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SW["Sliding Window"]
        SUM["Summarization"]
        NULL["No-op Management"]
    end

    subgraph "Code Entity Space (TypeScript/Python)"
        SW_C["SlidingWindowConversationManager"]
        SUM_C["SummarizingConversationManager"]
        NULL_C["NullConversationManager"]
        BASE["ConversationManager"]
    end

    subgraph "Event Hooks"
        B_MODEL["BeforeModelCallEvent"]
        A_MODEL["AfterModelCallEvent"]
        A_INVOKE["AfterInvocationEvent"]
    end

    SW --> SW_C
    SUM --> SUM_C
    NULL --> NULL_C

    SW_C -- "inherits" --> BASE
    SUM_C -- "inherits" --> BASE
    NULL_C -- "inherits" --> BASE

    BASE -- "subscribes" --> B_MODEL
    BASE -- "subscribes" --> A_MODEL
    SW_C -- "subscribes" --> A_INVOKE
```
Sources: [strands-ts/src/conversation-manager/sliding-window-conversation-manager.ts:165-167](), [strands-py/src/strands/agent/conversation_manager/conversation_manager.py:32-64](), [strands-ts/src/conversation-manager/conversation-manager.ts:167-182]().

---

## Core Strategies

### NullConversationManager

The `NullConversationManager` is a simple implementation that does not modify the conversation history. It's useful for short conversations that won't exceed context limits, debugging, or when manual context management is desired [site/src/content/docs/user-guide/concepts/agents/conversation-management.mdx:46-53]().

Sources: [site/src/content/docs/user-guide/concepts/agents/conversation-management.mdx:63-71]()

### SlidingWindowConversationManager

The `SlidingWindowConversationManager` implements a sliding window strategy that maintains a fixed number of recent messages. This is the default conversation manager used by the `Agent` class when no `conversation_manager` is specified [site/src/content/docs/user-guide/concepts/agents/conversation-management.mdx:84-86]().

Key features of the `SlidingWindowConversationManager`:

*   **Maintains Window Size**: Automatically removes messages from the window if the number of messages exceeds the limit [strands-ts/src/conversation-manager/sliding-window-conversation-manager.ts:182-205]().
*   **Dangling Message Cleanup**: Removes incomplete message sequences to maintain valid conversation state [strands-ts/src/conversation-manager/sliding-window-conversation-manager.ts:182-205]().
*   **Overflow Trimming**: In case of a context window overflow, it trims the oldest messages from history until the request fits the model's context window [strands-ts/src/conversation-manager/sliding-window-conversation-manager.ts:173-174]().
*   **Configurable Tool Result Truncation**: When `shouldTruncateResults` is enabled (default: true), the oldest message with tool results is truncated first [strands-ts/src/conversation-manager/sliding-window-conversation-manager.ts:21-82]().
*   **Message Pinning**: Protects specific messages from trimming during context reduction using the `pinFirst` configuration [strands-ts/src/conversation-manager/sliding-window-conversation-manager.ts:113-113]().
*   **Proactive Compression**: Triggers context reduction before the model call when projected input tokens exceed a configurable threshold [strands-ts/src/conversation-manager/sliding-window-conversation-manager.ts:106-107]().

Sources: [strands-ts/src/conversation-manager/sliding-window-conversation-manager.ts:106-205]()

### SummarizingConversationManager

The `SummarizingConversationManager` intelligently summarizes older messages to preserve context using an LLM call [strands-py/src/strands/agent/conversation_manager/summarizing_conversation_manager.py:34-40]().

Configuration options for `SummarizingConversationManager`:

*   **`model`**: An optional model to use for summarization. If not provided, the agent's primary model is used [site/src/content/docs/user-guide/concepts/agents/conversation-management.ts:90-91]().
*   **`summaryRatio`**: The ratio of the conversation history to summarize, clamped between 0.1 and 0.8. Defaults to 0.3 [strands-ts/src/conversation-manager/summarizing-conversation-manager.ts:91-91]().
*   **`preserveRecentMessages`**: The number of most recent messages to always keep verbatim, preventing them from being summarized. Defaults to 10 [strands-ts/src/conversation-manager/summarizing-conversation-manager.ts:92-92]().
*   **`summarizationSystemPrompt`**: A custom system prompt to guide the summarization model [strands-ts/src/conversation-manager/summarizing-conversation-manager.ts:93-93]().

Sources: [strands-py/src/strands/agent/conversation_manager/summarizing_conversation_manager.py:42-81](), [strands-ts/src/conversation-manager/summarizing-conversation-manager.ts:90-93]()

---

## Data Flow: Context Reduction

The following diagram illustrates the sequence of events during a reactive context overflow recovery where the manager modifies state to allow a retry, bridging natural concepts to specific function invocations.

**Reactive Reduction Sequence**
```mermaid
sequenceDiagram
    participant M as ModelProvider
    participant A as Agent
    participant CM as ConversationManager
    
    A->>M: invoke_async() / stream_async()
    M-->>A: ContextWindowOverflowException
    A->>CM: AfterModelCallEvent
    Note over CM: reduce_context() / reduce()
    CM->>CM: Truncate Tool Results / Trim Messages
    CM-->>A: Set event.retry = true
    A->>M: invoke_async() (Retry with reduced history)
```
Sources: [strands-ts/src/conversation-manager/conversation-manager.ts:167-173](), [strands-py/src/strands/agent/conversation_manager/conversation_manager.py:46-55](), [strands-ts/src/conversation-manager/sliding-window-conversation-manager.ts:129-140]().

---

## Token Budgeting, Message Pinning, and Proactive Compression

### Context Window Limits

Language models have fixed context windows, which define the maximum number of tokens they can process in a single request. The SDK maintains a lookup table of known model IDs and their corresponding context window limits [strands-ts/src/models/defaults.ts:62-167](), [strands-py/src/strands/models/_defaults.py:33-142](). This information is used for proactive compression and to estimate token utilization.

### Message Pinning
Both `SlidingWindowConversationManager` and `SummarizingConversationManager` support pinning the first $N$ messages of a conversation using the `pinFirst` configuration. Pinned messages are protected from eviction (Sliding Window) or summarization (Summarizing) [strands-ts/src/conversation-manager/sliding-window-conversation-manager.ts:113-113](), [strands-py/src/strands/agent/conversation_manager/summarizing_conversation_manager.py:49-64]().

### Proactive Compression
Proactive compression is configured via `proactiveCompression` (TypeScript) or `proactive_compression` (Python) in the conversation manager's constructor [strands-ts/src/conversation-manager/conversation-manager.ts:67-76](), [strands-py/src/strands/agent/conversation_manager/conversation_manager.py:50-68](). When enabled, the conversation manager registers a `BeforeModelCallEvent` hook to check usage against thresholds [strands-ts/src/conversation-manager/conversation-manager.ts:176-182](), [strands-py/src/strands/agent/conversation_manager/conversation_manager.py:57-64]().

Sources: [strands-ts/src/conversation-manager/conversation-manager.ts:106-182](), [strands-py/src/strands/agent/conversation_manager/conversation_manager.py:32-68]()

---

## Implementation Details

### TypeScript Interface
The `ConversationManager` is an abstract class that implements the `Plugin` interface [strands-ts/src/conversation-manager/conversation-manager.ts:106-110]().
- `abstract readonly name: string`: A stable string identifier for the conversation manager [strands-ts/src/conversation-manager/conversation-manager.ts:110-110]().
- `abstract reduce(options: ConversationManagerReduceOptions): boolean | Promise<boolean>`: The core logic for shrinking `agent.messages` in place [strands-ts/src/conversation-manager/conversation-manager.ts:149-149]().
- `initAgent(agent: LocalAgent)`: Registers `AfterModelCallEvent` for reactive overflow recovery and `BeforeModelCallEvent` for proactive compression [strands-ts/src/conversation-manager/conversation-manager.ts:166-182]().

### Python Interface
The Python `ConversationManager` is an abstract class that implements the `HookProvider` protocol [strands-py/src/strands/agent/conversation_manager/conversation_manager.py:32-35]().
- `abstract name: str`: A stable string identifier for the conversation manager [strands-py/src/strands/agent/conversation_manager/conversation_manager.py:35-40]().
- `abstract reduce_context(agent: Agent, e: Exception | None) -> bool`: The core logic for shrinking the `agent.messages` list [strands-py/src/strands/agent/conversation_manager/conversation_manager.py:117-136]().
- `init_hook_provider(hook_registry: HookRegistry)`: Registers `AfterModelCallEvent` for reactive overflow recovery and `BeforeModelCallEvent` for proactive compression [strands-py/src/strands/agent/conversation_manager/conversation_manager.py:32-64]().

Sources: [strands-py/src/strands/agent/conversation_manager/conversation_manager.py:32-64](), [strands-ts/src/conversation-manager/conversation-manager.ts:106-165]()

---

# Page: Context Manager & Stash

# Context Manager & Stash

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/references/terminology.md](.agents/references/terminology.md)
- [site/src/config/tags.yml](site/src/config/tags.yml)
- [strands-py/src/strands/_context_manager/__init__.py](strands-py/src/strands/_context_manager/__init__.py)
- [strands-py/src/strands/_context_manager/context_manager.py](strands-py/src/strands/_context_manager/context_manager.py)
- [strands-py/src/strands/_context_manager/methods/__init__.py](strands-py/src/strands/_context_manager/methods/__init__.py)
- [strands-py/src/strands/_context_manager/retrieval_tool.py](strands-py/src/strands/_context_manager/retrieval_tool.py)
- [strands-py/src/strands/_context_manager/stash.py](strands-py/src/strands/_context_manager/stash.py)
- [strands-py/src/strands/_context_manager/strategies/__init__.py](strands-py/src/strands/_context_manager/strategies/__init__.py)
- [strands-py/src/strands/_context_manager/strategies/offload/__init__.py](strands-py/src/strands/_context_manager/strategies/offload/__init__.py)
- [strands-py/src/strands/_context_manager/strategies/offload/base.py](strands-py/src/strands/_context_manager/strategies/offload/base.py)
- [strands-py/src/strands/_context_manager/strategies/offload/drop.py](strands-py/src/strands/_context_manager/strategies/offload/drop.py)
- [strands-py/src/strands/_context_manager/strategies/offload/summarize.py](strands-py/src/strands/_context_manager/strategies/offload/summarize.py)
- [strands-py/src/strands/_context_manager/strategies/offload/truncate.py](strands-py/src/strands/_context_manager/strategies/offload/truncate.py)
- [strands-py/src/strands/_context_manager/types.py](strands-py/src/strands/_context_manager/types.py)
- [strands-py/src/strands/experimental/__init__.py](strands-py/src/strands/experimental/__init__.py)
- [strands-py/src/strands/experimental/context_manager/__init__.py](strands-py/src/strands/experimental/context_manager/__init__.py)
- [strands-py/tests/strands/_context_manager/test_context_manager.py](strands-py/tests/strands/_context_manager/test_context_manager.py)
- [strands-py/tests/strands/_context_manager/test_retrieval_tool.py](strands-py/tests/strands/_context_manager/test_retrieval_tool.py)
- [strands-py/tests/strands/_context_manager/test_stash.py](strands-py/tests/strands/_context_manager/test_stash.py)
- [strands-py/tests/strands/_context_manager/test_stash_integration.py](strands-py/tests/strands/_context_manager/test_stash_integration.py)
- [strands-py/tests/strands/agent/test_agent_context_manager.py](strands-py/tests/strands/agent/test_agent_context_manager.py)
- [strands-ts/src/agent/__tests__/agent.context-manager.test.ts](strands-ts/src/agent/__tests__/agent.context-manager.test.ts)
- [strands-ts/src/agent/__tests__/agent.storage.test.ts](strands-ts/src/agent/__tests__/agent.storage.test.ts)
- [strands-ts/src/context-manager/__tests__/context-manager.test.ts](strands-ts/src/context-manager/__tests__/context-manager.test.ts)
- [strands-ts/src/context-manager/__tests__/presets.test.ts](strands-ts/src/context-manager/__tests__/presets.test.ts)
- [strands-ts/src/context-manager/__tests__/retrieval-tool.test.ts](strands-ts/src/context-manager/__tests__/retrieval-tool.test.ts)
- [strands-ts/src/context-manager/__tests__/stash-integration.test.ts](strands-ts/src/context-manager/__tests__/stash-integration.test.ts)
- [strands-ts/src/context-manager/__tests__/stash.test.ts](strands-ts/src/context-manager/__tests__/stash.test.ts)
- [strands-ts/src/context-manager/context-manager.ts](strands-ts/src/context-manager/context-manager.ts)
- [strands-ts/src/context-manager/methods/summarize.ts](strands-ts/src/context-manager/methods/summarize.ts)
- [strands-ts/src/context-manager/methods/truncate.ts](strands-ts/src/context-manager/methods/truncate.ts)
- [strands-ts/src/context-manager/presets.ts](strands-ts/src/context-manager/presets.ts)
- [strands-ts/src/context-manager/retrieval-tool.ts](strands-ts/src/context-manager/retrieval-tool.ts)
- [strands-ts/src/context-manager/stash.ts](strands-ts/src/context-manager/stash.ts)
- [strands-ts/src/context-manager/strategies/__tests__/offload-strategy.test.ts](strands-ts/src/context-manager/strategies/__tests__/offload-strategy.test.ts)
- [strands-ts/src/context-manager/strategies/offload/base.ts](strands-ts/src/context-manager/strategies/offload/base.ts)
- [strands-ts/src/context-manager/strategies/offload/drop.ts](strands-ts/src/context-manager/strategies/offload/drop.ts)
- [strands-ts/src/context-manager/strategies/offload/index.ts](strands-ts/src/context-manager/strategies/offload/index.ts)
- [strands-ts/src/context-manager/strategies/offload/summarize.ts](strands-ts/src/context-manager/strategies/offload/summarize.ts)
- [strands-ts/src/context-manager/strategies/offload/truncate.ts](strands-ts/src/context-manager/strategies/offload/truncate.ts)
- [strands-ts/src/context-manager/types.ts](strands-ts/src/context-manager/types.ts)

</details>



This page documents the context-manager subsystem in both SDKs (`strands-py` and `strands-ts`), covering strategy-driven context reduction, offload strategies (`summarize`, `truncate`, `drop`), L1 stash persistence, the retrieval tool, agentic context mode, and built-in presets.

---

## 1. Core Architecture & `ContextManager` Plugin

The `ContextManager` is a first-class agent component implemented as a `Plugin` (`strands-ts/src/context-manager/context-manager.ts:59` [strands-ts/src/context-manager/context-manager.ts:59-60](), `strands-py/src/strands/_context_manager/context_manager.py:47` [strands-py/src/strands/_context_manager/context_manager.py:47-48]()). When configured on an `Agent`, it takes over conversation window reduction, replacing legacy `ConversationManager` instances with `NullConversationManager` [strands-ts/src/agent/__tests__/agent.context-manager.test.ts:33-37](), [strands-py/tests/strands/agent/test_agent_context_manager.py:38-41]().

The manager hooks into the agent execution lifecycle:
- `BeforeModelCallEvent`: Evaluates projected input tokens and runs the strategy pipeline proactively [strands-ts/src/context-manager/context-manager.ts:151-153]().
- `AfterModelCallEvent`: Catches `ContextWindowOverflowError` / `ContextWindowOverflowException`, triggers recovery strategies, and sets `event.retry = true` up to a maximum of 3 consecutive retries [strands-ts/src/context-manager/context-manager.ts:157-167](), [strands-py/tests/strands/_context_manager/test_context_manager.py:85-115]().
- `MessageAddedEvent`: Eagerly persists incoming messages and tool results to the L1 `Stash` [strands-ts/src/context-manager/context-manager.ts:141-144]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    CM["ContextManager"]
    BMC["BeforeModelCallEvent"]
    AMC["AfterModelCallEvent"]
    MA["MessageAddedEvent"]
    StashObj["Stash"]
    Strat["ContextStrategy[]"]
    
    CM -->|"registers hooks"| BMC
    CM -->|"catches overflow"| AMC
    CM -->|"eagerly syncs"| MA
    MA -->|"stores content"| StashObj
    BMC -->|"runs pipeline"| Strat
    AMC -->|"recovers overflow"| Strat
```
*Figure 1: ContextManager lifecycle hook dispatch mapping.*

**Sources:**
- `strands-ts/src/context-manager/context-manager.ts:59-168`
- `strands-py/src/strands/_context_manager/context_manager.py:47-165`
- `strands-ts/src/agent/__tests__/agent.context-manager.test.ts:1-143`

---

## 2. Offload Strategies & Strategy Pipeline

Strategies implement the `ContextStrategy` interface, defining an asynchronous `apply(context: ContextState)` method [strands-ts/src/context-manager/types.ts:20-35]() and an optional `init(agent, stash)` hook [strands-ts/src/context-manager/types.ts:24-28](). Strategies execute as an ordered pipeline; each strategy receives the mutated `Message` array and evaluates its condition thresholds.

### Supported Offload Targets
Offload targets specify which parts of the message history are targeted for reduction [strands-ts/src/context-manager/strategies/offload/base.ts:35-35](), [strands-py/src/strands/_context_manager/strategies/offload/base.py:24-25]():
- `"*"`: All content in the context window.
- `"toolResults"` / `"tool_results"`: Successful tool result blocks.
- `"toolResultErrors"` / `"tool_result_errors"`: Failed tool result blocks.
- `"assistantText"` / `"assistant_text"`: Text blocks in assistant messages.
- `"userText"` / `"user_text"`: Text blocks in user messages.
- `string[]`: Tool results from specific tools (namespaced with `tool::` or tool name filters).

### Built-in Strategy Types
1. **TruncateStrategy**: Replaces oversized blocks or messages with localized previews [strands-ts/src/context-manager/strategies/offload/truncate.ts:22-100]() while appending stash references.
2. **SummarizeStrategy**: Summarizes oversized text blocks or batched message runs using an LLM model instance [strands-ts/src/context-manager/strategies/offload/summarize.ts:30-137]().
3. **EmergencyTruncateStrategy**: Appended automatically as the final pipeline step. It recomputes utilization and aggressively drops older message turns if the window remains over capacity after user strategies execute [strands-ts/src/context-manager/context-manager.ts:48-51]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    CS["ContextState"]
    Pipeline["_strategies (ContextStrategy[])"]
    Trunct["TruncateStrategy"]
    Summ["SummarizeStrategy"]
    Emerg["EmergencyTruncateStrategy"]
    
    CS -->|"passed to apply()"| Pipeline
    Pipeline --> Trunct
    Trunct -->|"if unhandled overflow"| Summ
    Summ -->|"final fallback"| Emerg
```
*Figure 2: Execution flow of the strategy pipeline.*

**Sources:**
- `strands-ts/src/context-manager/strategies/offload/base.ts:35-178`
- `strands-ts/src/context-manager/strategies/offload/truncate.ts:22-100`
- `strands-ts/src/context-manager/strategies/offload/summarize.ts:30-137`
- `strands-py/src/strands/_context_manager/strategies/offload/base.py:24-196`

---

## 3. Stash Persistence & Namespacing

The `Stash` class manages L1 persistence for offloaded content blocks [strands-py/tests/strands/_context_manager/test_stash.py:20-21](). When content is truncated or offloaded, its raw payloads are stored externally, leaving behind a compact summary or stash reference (e.g., `[Stashed] (refs: tool-1_0)`) in the prompt context.

### Key Characteristics
- **Deterministic Keys**: Stash keys are computed deterministically from `toolUseId` or `trackingId` combined with sub-block indices [strands-py/tests/strands/_context_manager/test_stash.py:47-66]().
- **Namespacing**: Storage keys are fully namespaced per session and agent scope to prevent cross-agent collisions in multi-agent orchestrations [strands-py/tests/strands/_context_manager/test_stash.py:173-184]().
- **Durable vs Ephemeral**: If the underlying storage backend lacks the `EPHEMERAL` symbol, `stashIsDurable` evaluates to `true`, indicating state survives process restarts without needing session snapshot embedding [strands-ts/src/context-manager/context-manager.ts:126-130](), [strands-py/src/strands/_context_manager/context_manager.py:111-116]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Msg["Message"]
    StashInst["Stash"]
    Store["Storage Backend (InMemory/S3)"]
    Tool["retrieve_context Tool"]
    
    Msg -->|"MessageAddedEvent"| StashInst
    StashInst -->|"store(key, data)"| Store
    Tool -->|"retrieve(ref)"| StashInst
    StashInst -->|"fetch payload"| Store
```
*Figure 3: Stash persistence and retrieval architecture.*

**Sources:**
- `strands-ts/src/context-manager/stash.ts`
- `strands-py/src/strands/_context_manager/stash.py`
- `strands-py/tests/strands/_context_manager/test_stash.py:1-184`

---

## 4. Retrieval Tool & Agentic Context Mode

When the stash is active (`stash: true` or custom configuration), the `ContextManager` automatically exposes the `retrieve_context` tool [strands-ts/src/context-manager/context-manager.ts:116-123]().

### Retrieval Mechanism
- The model can invoke `retrieve_context` passing a stash reference (e.g., `tool-1_0`) when it requires the full uncompressed payload of an offloaded tool result or text block.
- The retrieval tool fetches the exact payload from the `Stash` instance and returns it to the agent loop [strands-ts/src/context-manager/retrieval-tool.ts](), [strands-py/src/strands/_context_manager/retrieval_tool.py]().

### Agentic Context Mode (`"agentic"`)
When configured with `contextManager: 'agentic'`, the system sets higher truncation and utilization thresholds (`AGENTIC_TRUNCATE_THRESHOLD = 8_000` tokens) [strands-ts/src/context-manager/context-manager.ts:23](), [strands-py/src/strands/_context_manager/context_manager.py:32](). This mode relies on proactive offloading combined with the model's ability to self-direct context retrieval via the injected `retrieve_context` tool.

**Sources:**
- `strands-ts/src/context-manager/retrieval-tool.ts`
- `strands-py/src/strands/_context_manager/retrieval_tool.py`
- `strands-ts/src/context-manager/context-manager.ts:98-107`
- `strands-py/src/strands/_context_manager/context_manager.py:140-147`

---

## 5. Presets & Agent Integration

Both SDKs support standard configuration presets via the `contextManager` parameter [strands-ts/src/context-manager/context-manager.ts:28-43](), [strands-py/src/strands/_context_manager/context_manager.py:36-44]():

| Preset | Description | Default Strategies |
| :--- | :--- | :--- |
| `"auto"` | Proactive compression and offloading | Truncate tool results over 1,500 tokens; summarize at 85% utilization |
| `"agentic"` | Model-driven context management | Truncate tool results over 8,000 tokens; summarize at 100% utilization |
| `false` | Explicitly disables context management | None (falls back to legacy conversation managers if specified) |
| `ContextManagerConfig` | Custom strategy pipelines & stash options | User-defined |

**Sources:**
- `strands-ts/src/context-manager/context-manager.ts:28-114`
- `strands-py/src/strands/_context_manager/context_manager.py:36-158`
- `strands-ts/src/agent/__tests__/agent.context-manager.test.ts:1-143`

---

# Page: Message & Content Types

# Message & Content Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/event_loop/streaming.py](strands-py/src/strands/event_loop/streaming.py)
- [strands-py/src/strands/types/streaming.py](strands-py/src/strands/types/streaming.py)
- [strands-py/tests/strands/event_loop/test_streaming.py](strands-py/tests/strands/event_loop/test_streaming.py)
- [strands-py/tests/strands/event_loop/test_streaming_structured_output.py](strands-py/tests/strands/event_loop/test_streaming_structured_output.py)
- [strands-py/tests_integ/test_bedrock_guardrails.py](strands-py/tests_integ/test_bedrock_guardrails.py)
- [strands-ts/src/__fixtures__/mock-message-model.ts](strands-ts/src/__fixtures__/mock-message-model.ts)
- [strands-ts/src/__fixtures__/slim-types.ts](strands-ts/src/__fixtures__/slim-types.ts)
- [strands-ts/src/mime.ts](strands-ts/src/mime.ts)
- [strands-ts/src/types/__tests__/media.test.ts](strands-ts/src/types/__tests__/media.test.ts)
- [strands-ts/src/types/__tests__/messages.test.ts](strands-ts/src/types/__tests__/messages.test.ts)
- [strands-ts/src/types/media.ts](strands-ts/src/types/media.ts)
- [strands-ts/src/types/messages.ts](strands-ts/src/types/messages.ts)
- [strands-ts/test/integ/models/bedrock.test.ts](strands-ts/test/integ/models/bedrock.test.ts)

</details>



The Message & Content Types subsystem provides a unified, cross-platform data contract for conversational AI interactions across both Python (`strands-py`) and TypeScript (`strands-ts`) SDKs. It defines the structure of messages, system prompts, specialized content blocks (text, tool use, reasoning, citations, caching, and guardrails), multimodal media attachments, MIME-type translation utilities, and streaming event protocols mirroring provider runtimes like Amazon Bedrock.

---

## 1. Conversation Message Schema & Tracking

Conversations consist of sequenced `Message` instances representing alternating turns between `user` and `assistant` roles [strands-ts/src/types/messages.ts:35-163](). Each `Message` encapsulates an immutable array of `ContentBlock` instances, a durable tracking identifier, and optional non-provider metadata.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input / Assistant Turn"] --> B["Message Container"]
    end
    subgraph "Code Entity Space"
        B -->|instantiates| C["Message class (strands-ts/src/types/messages.ts:70)"]
        C -->|contains role| D["Role ('user' | 'assistant') (strands-ts/src/types/messages.ts:163)"]
        C -->|contains trackingId| E["generateTrackingId() (strands-ts/src/types/messages.ts:62)"]
        C -->|contains metadata| F["MessageMetadata (strands-ts/src/types/messages.ts:23)"]
        C -->|contains content blocks| G["ContentBlock[] (strands-ts/src/types/messages.ts:191)"]
    end
```
*Sources: [strands-ts/src/types/messages.ts:23-163]()*

### Message Metadata & Tracking IDs
- **`trackingId`**: Every `Message` instance receives a durable UUID v4 (minted via `generateTrackingId()` if omitted) [strands-ts/src/types/messages.ts:62-106](). This identifier survives session serialization and persistence but is stripped before transmission to model providers.
- **`MessageMetadata`**: Non-provider framework data stored alongside the message, including token `Usage`, performance `Metrics`, and `custom` dictionaries (e.g., summarization provenance) [strands-ts/src/types/messages.ts:23-30]().

---

## 2. Content Block Taxonomy

Content blocks form the discriminated union type `ContentBlockData` and class hierarchy `ContentBlock`, dispatching on type discriminators [strands-ts/src/types/messages.ts:166-203]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Output Stream"] --> B["Content Parsing"]
    end
    subgraph "Code Entity Space"
        B -->|maps to| C["ContentBlockData union (strands-ts/src/types/messages.ts:178)"]
        C --> D["TextBlock (strands-ts/src/types/messages.ts:207)"]
        C --> E["ToolUseBlock (strands-ts/src/types/messages.ts:180)"]
        C --> F["ToolResultBlock (strands-ts/src/types/messages.ts:181)"]
        C --> G["ReasoningBlock (strands-ts/src/types/messages.ts:182)"]
        C --> H["CachePointBlock (strands-ts/src/types/messages.ts:183)"]
        C --> I["GuardContentBlock (strands-ts/src/types/messages.ts:184)"]
        C --> J["CitationsBlock (strands-ts/src/types/messages.ts:189)"]
    end
```
*Sources: [strands-ts/src/types/messages.ts:178-203]()*

- **`TextBlock`**: Plain text fragments generated by users or models [strands-ts/src/types/messages.ts:207]().
- **`ToolUseBlock`**: Encapsulates tool invocation requests containing tool use IDs, function names, and arguments.
- **`ToolResultBlock`**: Contains execution results returned to the model after tool invocation.
- **`ReasoningBlock`**: Captures chain-of-thought reasoning text, signatures, or provider-redacted content payloads.
- **`CachePointBlock`**: Instructs model providers (such as Anthropic via Bedrock) on context caching breakpoints.
- **`GuardContentBlock`**: Represents safety guardrail interventions and redaction flags.
- **`CitationsBlock`**: Tracks source document locations, cited text spans, and titles [strands-ts/src/types/citations.ts]().

---

## 3. Multimodal Media & MIME System

The multimodal subsystem manages binary asset ingestion and location pointers across `AudioBlock`, `ImageBlock`, `VideoBlock`, and `DocumentBlock` types [strands-ts/src/types/media.ts:149-243]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Media / Document File"] --> B["Asset Ingestion"]
    end
    subgraph "Code Entity Space"
        B -->|wraps in| C["AudioBlock | ImageBlock | VideoBlock | DocumentBlock (strands-ts/src/types/media.ts:149)"]
        C -->|resolves source| D["AudioSource / ImageSource (strands-ts/src/types/media.ts:140)"]
        D -->|bytes source| E["encodeBase64 / decodeBase64 (strands-ts/src/types/media.ts:18,53)"]
        D -->|S3 location| F["S3Location (strands-ts/src/types/media.ts:102)"]
        C -->|validates format| G["toMimeType / toMediaFormat (strands-ts/src/mime.ts:100,110)"]
    end
```
*Sources: [strands-ts/src/types/media.ts:1-243]*, [strands-ts/src/mime.ts:1-112]()*

### MIME Utilities & Encoding
- **`toMimeType(format)`**: Maps file format extensions (e.g., `png`, `pdf`, `mp3`) to canonical MIME strings (`image/png`, `application/pdf`, `audio/mp3`) [strands-ts/src/mime.ts:100-102]().
- **`toMediaFormat(mimeType)`**: Performs reverse-lookup from MIME strings back to internal format descriptors [strands-ts/src/mime.ts:110-112]().
- **`encodeBase64` / `decodeBase64`**: Cross-platform base64 utility functions optimized for Node.js `Buffer` zero-copy operations and browser `btoa`/`atob` safety chunks [strands-ts/src/types/media.ts:18-66]().
- **`S3Location`**: Represents remote object storage targets via `s3://` URIs with optional cross-account `bucketOwner` identifiers [strands-ts/src/types/media.ts:81-97]().

---

## 4. Streaming Event Architecture & Protocol

During model execution, providers yield asynchronous sequences of streaming events modeled after the Amazon Bedrock Runtime API [strands-py/src/strands/types/streaming.py:1-6]().

| Event Type | Python Class / TypedDict | TypeScript Interface / Equivalent | Description |
| :--- | :--- | :--- | :--- |
| **Message Start** | `MessageStartEvent` [strands-py/src/strands/types/streaming.py:16]() | `ModelMessageStartEvent` | Signals sender role initialization (`assistant`) [strands-ts/src/__fixtures__/mock-message-model.ts:144](). |
| **Content Start** | `ContentBlockStartEvent` [strands-py/src/strands/types/streaming.py:26]() | `ModelContentBlockStartEvent` | Indicates the beginning of a text, tool use, or reasoning block. |
| **Content Delta** | `ContentBlockDeltaEvent` [strands-py/src/strands/types/streaming.py:129]() | `ModelContentBlockDeltaEvent` | Emits incremental fragments for text streams, tool arguments, or citations [strands-py/src/strands/types/streaming.py:39-126](). |
| **Content Stop** | `ContentBlockStopEvent` [strands-py/src/strands/types/streaming.py:142]() | `ModelContentBlockStopEvent` | Finalizes the active content block index. |
| **Message Stop** | `MessageStopEvent` [strands-py/src/strands/types/streaming.py:153]() | `ModelMessageStopEvent` | Transmits completion status (`stopReason`) [strands-py/src/strands/types/streaming.py:153-162](). |
| **Metadata** | `MetadataEvent` [strands-py/src/strands/types/streaming.py:165]() | `ModelMetadataEvent` | Reports token usage counts (`Usage`) and performance metrics [strands-py/src/strands/types/streaming.py:165-176](). |

*Sources: [strands-py/src/strands/types/streaming.py:16-177]()*

---

## 5. Message Normalization & Sanitization

Before submitting conversation histories to language models, the event loop runs normalization passes (`_normalize_messages`) to ensure structural compliance across providers [strands-py/src/strands/event_loop/streaming.py:48-114]().

- **Blank Text Handling**: Assistant messages containing empty or whitespace-only text alongside tool invocations have their blank text blocks stripped [strands-py/src/strands/event_loop/streaming.py:90-97](). Assistant messages with empty content or whitespace-only text lacking tool use are assigned placeholder texts (`"[blank text]"`) to satisfy provider schema requirements [strands-py/src/strands/event_loop/streaming.py:101-105]().
- **Tool Name Validation**: Tool use names are verified against formatting rules via `validate_tool_use_name()`. Unnamed or invalid tool identifiers are normalized to `"INVALID_TOOL_NAME"` to prevent provider rejection [strands-py/src/strands/event_loop/streaming.py:84-88]().
- **Immutability**: Normalization executes on deep-copied message collections to protect caller state from mutation [strands-py/src/strands/event_loop/streaming.py:61-63]().

Sources: [strands-py/src/strands/event_loop/streaming.py:48-114](), [strands-ts/src/types/messages.ts:1-212](), [strands-ts/src/types/media.ts:1-229](), [strands-ts/src/mime.ts:1-112]()

---

# Page: Model Providers

# Model Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/models/anthropic.py](strands-py/src/strands/models/anthropic.py)
- [strands-py/src/strands/models/bedrock.py](strands-py/src/strands/models/bedrock.py)
- [strands-py/src/strands/models/model.py](strands-py/src/strands/models/model.py)
- [strands-py/tests/strands/models/test_anthropic.py](strands-py/tests/strands/models/test_anthropic.py)
- [strands-py/tests/strands/models/test_bedrock.py](strands-py/tests/strands/models/test_bedrock.py)
- [strands-py/tests/strands/models/test_model.py](strands-py/tests/strands/models/test_model.py)
- [strands-py/tests_integ/models/test_model_bedrock.py](strands-py/tests_integ/models/test_model_bedrock.py)
- [strands-ts/src/models/__tests__/anthropic.test.ts](strands-ts/src/models/__tests__/anthropic.test.ts)
- [strands-ts/src/models/__tests__/bedrock.test.ts](strands-ts/src/models/__tests__/bedrock.test.ts)
- [strands-ts/src/models/__tests__/google.test.ts](strands-ts/src/models/__tests__/google.test.ts)
- [strands-ts/src/models/__tests__/model.test.ts](strands-ts/src/models/__tests__/model.test.ts)
- [strands-ts/src/models/anthropic.ts](strands-ts/src/models/anthropic.ts)
- [strands-ts/src/models/bedrock.ts](strands-ts/src/models/bedrock.ts)
- [strands-ts/src/models/google/model.ts](strands-ts/src/models/google/model.ts)
- [strands-ts/src/models/google/types.ts](strands-ts/src/models/google/types.ts)
- [strands-ts/src/models/model.ts](strands-ts/src/models/model.ts)

</details>



The Strands SDK provides a unified multi-provider model abstraction across both SDKs (`strands-py` and `strands-ts`), enabling seamless interaction with Large Language Models (LLMs) from providers including AWS Bedrock, Anthropic, OpenAI, Google, and others [strands-ts/src/models/model.ts:178-203](), [strands-py/src/strands/models/model.py:1-12](). This parent page gives an overview of the base `Model` abstraction, configuration handling, prompt caching, and error normalization, while linking out to provider-specific and routing child pages.

For deeper technical details on TypeScript providers, see [TypeScript Model Providers](#3.1).
For Python providers, see [Python Model Providers](#3.2).
For model routing strategies, fallbacks, and retry behaviors, see [Model Routing & Retry Strategies](#3.3).

---

## The Base Model Abstraction

The foundation of provider integration is the abstract `Model` class (TypeScript) [strands-ts/src/models/model.ts:178-203]() or base `Model` class (Python) [strands-py/src/strands/models/model.py:1-12](). These classes establish a consistent contract for streaming responses, token counting, configuration updates, and request formatting.

### Model Abstraction Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLP_Prompt["User Request & Instructions"]
        NLP_Stream["Incremental Text Tokens"]
        NLP_Count["Token Budget & Limits"]
    end

    subgraph "Code Entity Space"
        M["Model Class [strands-ts/src/models/model.ts:178-203]"]
        BMC["BaseModelConfig [strands-ts/src/models/model.ts:178-192]"]
        SE["StreamEvent [strands-py/src/strands/types/streaming.py:16-16]"]
        TC["countTokens() [strands-ts/src/models/model.ts:253-253]"]
    end

    NLP_Prompt --> BMC
    BMC --> M
    M -->|"stream()"| SE
    SE --> NLP_Stream
    TC --> NLP_Count
```

Sources: [strands-ts/src/models/model.ts:178-203](), [strands-ts/src/models/model.ts:253-253](), [strands-py/src/strands/types/streaming.py:16-16]()

---

## Configuration & Prompt Caching

Model behavior is controlled through provider-specific configuration schemas extending `BaseModelConfig` [strands-ts/src/models/model.ts:178-192](), [strands-py/src/strands/models/model.py:124-133](). Across supported providers, caching is managed via a unified `CacheConfig` structure that handles prompt checkpoints, TTL durations, and cache keys [strands-ts/src/models/model.ts:73-129](), [strands-py/src/strands/models/model.py:136-171]().

### Configuration and Caching Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Prompt["System Prompt & Tool Definitions"]
        NL_Cache["Cached Prompt Prefix"]
    end

    subgraph "Code Entity Space"
        CCfg["CacheConfig [strands-ts/src/models/model.ts:73-129]"]
        BModel["BedrockModel [strands-py/src/strands/models/bedrock.py:144-155]"]
        AModel["AnthropicModel [strands-ts/src/models/anthropic.ts:142-150]"]
    end

    NL_Prompt --> CCfg
    CCfg --> BModel
    CCfg --> AModel
    BModel --> NL_Cache
    AModel --> NL_Cache
```

Sources: [strands-ts/src/models/model.ts:73-129](), [strands-py/src/strands/models/model.py:136-171](), [strands-py/src/strands/models/bedrock.py:144-155](), [strands-ts/src/models/anthropic.ts:142-150]()

---

## Child Pages & Further Reading

- **[TypeScript Model Providers](#3.1)**: Detailed coverage of `BedrockModel`, `AnthropicModel`, OpenAI adapters, `GoogleModel`, Vercel AI SDK integration, and error mapping [strands-ts/src/models/bedrock.ts:1](), [strands-ts/src/models/anthropic.ts:1]().
- **[Python Model Providers](#3.2)**: Comprehensive overview of Python providers including Bedrock, Anthropic, Gemini, Ollama, LiteLLM, and validation/defaults utilities [strands-py/src/strands/models/bedrock.py:1](), [strands-py/src/strands/models/anthropic.py:1]().
- **[Model Routing & Retry Strategies](#3.3)**: Details on classifier-based routing, fallback chains, retry backoff behaviors, and handling throttling or context window overflow exceptions [strands-py/src/strands/types/exceptions.py:30-33]().

---

# Page: TypeScript Model Providers

# TypeScript Model Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/models/_defaults.py](strands-py/src/strands/models/_defaults.py)
- [strands-py/src/strands/models/_openai_bedrock.py](strands-py/src/strands/models/_openai_bedrock.py)
- [strands-py/src/strands/models/anthropic.py](strands-py/src/strands/models/anthropic.py)
- [strands-py/src/strands/models/bedrock.py](strands-py/src/strands/models/bedrock.py)
- [strands-py/src/strands/models/model.py](strands-py/src/strands/models/model.py)
- [strands-py/src/strands/models/openai.py](strands-py/src/strands/models/openai.py)
- [strands-py/src/strands/models/openai_responses.py](strands-py/src/strands/models/openai_responses.py)
- [strands-py/tests/strands/models/test_anthropic.py](strands-py/tests/strands/models/test_anthropic.py)
- [strands-py/tests/strands/models/test_bedrock.py](strands-py/tests/strands/models/test_bedrock.py)
- [strands-py/tests/strands/models/test_defaults.py](strands-py/tests/strands/models/test_defaults.py)
- [strands-py/tests/strands/models/test_model.py](strands-py/tests/strands/models/test_model.py)
- [strands-py/tests/strands/models/test_openai.py](strands-py/tests/strands/models/test_openai.py)
- [strands-py/tests/strands/models/test_openai_responses.py](strands-py/tests/strands/models/test_openai_responses.py)
- [strands-py/tests_integ/models/test_model_bedrock.py](strands-py/tests_integ/models/test_model_bedrock.py)
- [strands-ts/src/models/__tests__/anthropic.test.ts](strands-ts/src/models/__tests__/anthropic.test.ts)
- [strands-ts/src/models/__tests__/bedrock.test.ts](strands-ts/src/models/__tests__/bedrock.test.ts)
- [strands-ts/src/models/__tests__/cache-portability.test.ts](strands-ts/src/models/__tests__/cache-portability.test.ts)
- [strands-ts/src/models/__tests__/defaults.test.ts](strands-ts/src/models/__tests__/defaults.test.ts)
- [strands-ts/src/models/__tests__/google.test.ts](strands-ts/src/models/__tests__/google.test.ts)
- [strands-ts/src/models/__tests__/model.test.ts](strands-ts/src/models/__tests__/model.test.ts)
- [strands-ts/src/models/__tests__/vercel.test.ts](strands-ts/src/models/__tests__/vercel.test.ts)
- [strands-ts/src/models/anthropic.ts](strands-ts/src/models/anthropic.ts)
- [strands-ts/src/models/bedrock.ts](strands-ts/src/models/bedrock.ts)
- [strands-ts/src/models/defaults.ts](strands-ts/src/models/defaults.ts)
- [strands-ts/src/models/google/model.ts](strands-ts/src/models/google/model.ts)
- [strands-ts/src/models/google/types.ts](strands-ts/src/models/google/types.ts)
- [strands-ts/src/models/model.ts](strands-ts/src/models/model.ts)
- [strands-ts/src/models/openai/__tests__/chat.test.ts](strands-ts/src/models/openai/__tests__/chat.test.ts)
- [strands-ts/src/models/openai/__tests__/errors.test.ts](strands-ts/src/models/openai/__tests__/errors.test.ts)
- [strands-ts/src/models/openai/__tests__/mantle.test.ts](strands-ts/src/models/openai/__tests__/mantle.test.ts)
- [strands-ts/src/models/openai/__tests__/responses.test.ts](strands-ts/src/models/openai/__tests__/responses.test.ts)
- [strands-ts/src/models/openai/cache.ts](strands-ts/src/models/openai/cache.ts)
- [strands-ts/src/models/openai/chat-adapter.ts](strands-ts/src/models/openai/chat-adapter.ts)
- [strands-ts/src/models/openai/errors.ts](strands-ts/src/models/openai/errors.ts)
- [strands-ts/src/models/openai/index.ts](strands-ts/src/models/openai/index.ts)
- [strands-ts/src/models/openai/mantle.ts](strands-ts/src/models/openai/mantle.ts)
- [strands-ts/src/models/openai/model.ts](strands-ts/src/models/openai/model.ts)
- [strands-ts/src/models/openai/responses-adapter.ts](strands-ts/src/models/openai/responses-adapter.ts)
- [strands-ts/src/models/openai/types.ts](strands-ts/src/models/openai/types.ts)
- [strands-ts/src/models/vercel.ts](strands-ts/src/models/vercel.ts)
- [strands-ts/test/integ/models/openai/mantle.test.node.ts](strands-ts/test/integ/models/openai/mantle.test.node.ts)

</details>



The TypeScript SDK provides a unified abstraction layer for interacting with Large Language Models (LLMs) across multiple providers. It standardizes streaming events, tool calling, and content block structures while exposing provider-specific features like prompt caching, guardrails, stateful sessions, and robust error mapping.

## Model Base Class & Configuration

The `Model` abstract class is the foundation for all TypeScript model implementations [strands-ts/src/models/model.ts:208-208](). It defines a standard interface for configuration management, token counting, and streaming.

### Core Interface
- **`updateConfig(modelConfig: T)`**: Merges new configuration with existing settings [strands-ts/src/models/model.ts:215-215]().
- **`getConfig()`**: Returns the current configuration, often resolving metadata like `contextWindowLimit` from built-in defaults [strands-ts/src/models/model.ts:222-222]().
- **`stream(messages, options)`**: The primary execution method that returns an `AsyncIterable<ModelStreamEvent>` [strands-ts/src/models/model.ts:251-251]().
- **`countTokens(messages, options)`**: Provides token estimation, falling back to a character-based heuristic if native provider APIs are unavailable [strands-ts/src/models/model.ts:311-311]().
- **`streamAggregated(messages, options)`**: A helper that wraps `stream()` to collect and aggregate deltas into a complete `StreamAggregatedResult`, which includes the final `Message`, `StopReason`, and `Usage` [strands-ts/src/models/model.ts:341-344]().

### Content Block Architecture
The SDK uses a rich `ContentBlock` system to represent multi-modal inputs and outputs:
- `TextBlock`: Standard text [strands-ts/src/models/model.ts:9-9]().
- `ImageBlock` / `VideoBlock` / `DocumentBlock`: Multi-modal media [strands-ts/src/models/bedrock.ts:34-36]().
- `ToolUseBlock`: Model-generated tool call [strands-ts/src/models/model.ts:10-10]().
- `ReasoningBlock`: Thinking/Chain-of-thought blocks [strands-ts/src/models/model.ts:5-5]().
- `CitationsBlock`: Reference data for generated content [strands-ts/src/models/model.ts:12-12]().

Sources: [strands-ts/src/models/model.ts:1-344](), [strands-ts/src/models/bedrock.ts:34-36]()

---

## BedrockModel (AWS Bedrock)

The `BedrockModel` integrates with the AWS Bedrock **Converse API** [strands-ts/src/models/bedrock.ts:4-7]().

### Key Features
- **ConverseStream**: Uses `ConverseStreamCommand` for real-time event processing [strands-ts/src/models/bedrock.ts:20-20]().
- **Prompt Caching**: Supports Bedrock's prompt caching via `BedrockCacheConfig`. It can auto-inject cache points after tools or messages [strands-ts/src/models/bedrock.ts:147-156](). It supports specific TTL values like `'5m'` and `'1h'` [strands-ts/src/models/bedrock.ts:144-144]().
- **Guardrails**: Integrated support for Bedrock Guardrails, including trace assessments and content redaction for both input and output [strands-ts/src/models/bedrock.ts:181-193]().
- **Stop Reason Mapping**: Maps Bedrock-specific reasons (e.g., `guardrail_intervened`, `content_filtered`) to SDK standard `StopReason` [strands-ts/src/models/bedrock.ts:111-118]().

### Implementation Diagram: Bedrock Event Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message"]
        SystemP["System Prompt"]
    end

    subgraph "Code Entity Space: BedrockModel"
        BModel["BedrockModel.stream()"]
        Cmd["ConverseStreamCommand"]
        SDK["BedrockRuntimeClient.send()"]
        Parser["_mapStreamEvent()"]
    end

    UserMsg --> BModel
    SystemP --> BModel
    BModel --> Cmd
    Cmd --> SDK
    SDK -- "Raw Bedrock Events" --> Parser
    Parser -- "ModelStreamEvent" --> Out["AsyncIterable"]
```
Sources: [strands-ts/src/models/bedrock.ts:10-118](), [strands-ts/src/models/bedrock.ts:147-193](), [strands-ts/src/models/__tests__/bedrock.test.ts:84-101]()

---

## AnthropicModel

The `AnthropicModel` provides native support for Claude models via the Anthropic SDK [strands-ts/src/models/anthropic.ts:1-1]().

### Key Features
- **Native Token Counting**: Can use the Anthropic `messages.countTokens` API for high accuracy when `useNativeTokenCount` is enabled [strands-ts/src/models/anthropic.ts:130-154]().
- **Reasoning Blocks**: Supports the `interleaved-thinking` beta for models that output internal reasoning blocks [strands-ts/src/models/anthropic.ts:44-51]().
- **Cache Control**: Implements `cache_control` headers for Anthropic's prompt caching, tracking `cache_creation_input_tokens` and `cache_read_input_tokens` in usage metadata [strands-ts/src/models/anthropic.ts:173-179]().
- **Error Normalization**: Specifically catches `ContextWindowOverflowError` by matching phrases like "prompt is too long" or "max_tokens exceeded" [strands-ts/src/models/anthropic.ts:22-29]().

Sources: [strands-ts/src/models/anthropic.ts:1-179]()

---

## OpenAI (Chat, Responses, and Mantle Adapters)

The OpenAI provider family supports multiple architectural adapters to handle varying API surfaces, gateways, and state management strategies.

### API Modes & Adapters
1. **Chat Completions Adapter (`OpenAIChatAdapter`)**: Handles standard stateless request-response loops using `openai.chat.completions` [strands-ts/src/models/openai/chat-adapter.ts]().
2. **Responses API Adapter (`OpenAIResponsesAdapter`)**: A stateful adapter supporting server-side thread management and built-in tools like web search [strands-ts/src/models/openai/responses-adapter.ts]().
3. **Mantle Adapter (`MantleModel`)**: Routes OpenAI-compatible requests through Amazon Bedrock's OpenAI-compatible endpoints or Bedrock Runtime gateways [strands-ts/src/models/openai/mantle.ts]().

### Stateful Sessions & Caching Portability
When `stateful: true` is enabled via the Responses API, the server tracks conversation state via `previous_response_id`. 
Prompt caching configuration (`CacheConfig`) handles portable cache keys (`cacheKey`) across providers, mapping them transparently to provider-specific parameters like OpenAI's `prompt_cache_key` or Anthropic/Bedrock cache blocks.

Sources: [strands-ts/src/models/openai/index.ts](), [strands-ts/src/models/openai/mantle.ts](), [strands-ts/src/models/model.ts:73-129]()

---

## GoogleModel

The `GoogleModel` implements support for Gemini models using the `@google/genai` SDK [strands-ts/src/models/google/model.ts:10-15]().

### Key Features
- **Built-in Tool Configuration**: Maps SDK tool specs to Gemini's `FunctionDeclaration` format.
- **Native Token Counting**: Uses `client.models.countTokens` for message contents, combined with heuristic estimation for system prompts and tools [strands-ts/src/models/google/model.ts:162-192]().
- **Adapters**: Uses `formatMessages` to convert SDK `Message` objects into Gemini `Content` objects and `mapChunkToEvents` to translate Gemini stream chunks into `ModelStreamEvent` [strands-ts/src/models/google/model.ts:24-24]().

Sources: [strands-ts/src/models/google/model.ts:1-192]()

---

## Vercel AI SDK Adapter

The `VercelModel` acts as an adapter for models compatible with the Vercel AI SDK [strands-ts/src/models/vercel.ts:10-10](). This allows integrating any model that implements the AI stream callbacks and options interface.

### Key Features
- **`fromVercelStream(stream, callbacks)`**: Converts a Vercel AI SDK stream into the SDK's `AsyncIterable<ModelStreamEvent>` format [strands-ts/src/models/vercel.ts:12-12]().
- **`stream(messages, options)`**: Internally uses `fromVercelStream` to process output from Vercel-compatible models [strands-ts/src/models/vercel.ts:28-28]().

Sources: [strands-ts/src/models/vercel.ts:1-30]()

---

## Defaults, Caching Portability & Error Mapping

### Model Defaults & Metadata Resolution
The SDK maintains built-in fallback catalogs (`MODEL_DEFAULTS` and `getContextWindowLimit`) to assign sensible default parameters (like `maxTokens` and `contextWindowLimit`) when not explicitly configured [strands-ts/src/models/defaults.ts](), [strands-ts/src/models/model.ts:30-47]().

### Error Mapping & Normalization
The SDK normalizes provider-specific transport and API exceptions into consistent error classes via `normalizeError()` [strands-ts/src/errors.ts]():
- `ContextWindowOverflowError`: Triggered when input length exceeds model limits.
- `ModelThrottledError`: Mapped from rate-limit (429) responses.
- `ModelError`: General provider failure wrapper.

### Event Lifecycle Diagram

```mermaid
sequenceDiagram
    participant A as Agent
    participant M as Model Implementation
    participant P as Provider SDK (e.g. OpenAI/Bedrock)

    A->>M: stream(messages, options)
    M->>M: _formatRequest(messages, options)
    M->>P: Create Stream (e.g. ConverseStreamCommand)
    P-->>M: Raw Chunk: Start
    M->>A: ModelMessageStartEvent
    
    loop Content Generation
        P-->>M: Raw Chunk: Delta (Text/Tool)
        M->>M: _mapStreamEvent(chunk)
        M->>A: ModelContentBlockDeltaEvent
    end

    P-->>M: Raw Chunk: Metadata
    M->>A: ModelMessageStopEvent
    M->>A: ModelMetadataEvent (Usage/Tokens)
```

Sources: [strands-ts/src/models/streaming.ts:17-25](), [strands-ts/src/models/model.ts:251-270](), [strands-ts/src/errors.ts]()

---

# Page: Python Model Providers

# Python Model Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/docs/examples/cdk/deploy_to_apprunner/package-lock.json](site/docs/examples/cdk/deploy_to_apprunner/package-lock.json)
- [site/docs/examples/cdk/deploy_to_apprunner/package.json](site/docs/examples/cdk/deploy_to_apprunner/package.json)
- [site/docs/examples/cdk/deploy_to_ec2/package-lock.json](site/docs/examples/cdk/deploy_to_ec2/package-lock.json)
- [site/docs/examples/cdk/deploy_to_ec2/package.json](site/docs/examples/cdk/deploy_to_ec2/package.json)
- [site/docs/examples/cdk/deploy_to_fargate/package-lock.json](site/docs/examples/cdk/deploy_to_fargate/package-lock.json)
- [site/docs/examples/cdk/deploy_to_fargate/package.json](site/docs/examples/cdk/deploy_to_fargate/package.json)
- [site/docs/examples/cdk/deploy_to_lambda/package-lock.json](site/docs/examples/cdk/deploy_to_lambda/package-lock.json)
- [site/docs/examples/cdk/deploy_to_lambda/package.json](site/docs/examples/cdk/deploy_to_lambda/package.json)
- [site/scripts/api-generation-typescript.ts](site/scripts/api-generation-typescript.ts)
- [strands-py/src/strands/models/_defaults.py](strands-py/src/strands/models/_defaults.py)
- [strands-py/src/strands/models/_openai_bedrock.py](strands-py/src/strands/models/_openai_bedrock.py)
- [strands-py/src/strands/models/_openai_cache.py](strands-py/src/strands/models/_openai_cache.py)
- [strands-py/src/strands/models/_validation.py](strands-py/src/strands/models/_validation.py)
- [strands-py/src/strands/models/gemini.py](strands-py/src/strands/models/gemini.py)
- [strands-py/src/strands/models/litellm.py](strands-py/src/strands/models/litellm.py)
- [strands-py/src/strands/models/llamaapi.py](strands-py/src/strands/models/llamaapi.py)
- [strands-py/src/strands/models/llamacpp.py](strands-py/src/strands/models/llamacpp.py)
- [strands-py/src/strands/models/mistral.py](strands-py/src/strands/models/mistral.py)
- [strands-py/src/strands/models/ollama.py](strands-py/src/strands/models/ollama.py)
- [strands-py/src/strands/models/openai.py](strands-py/src/strands/models/openai.py)
- [strands-py/src/strands/models/openai_responses.py](strands-py/src/strands/models/openai_responses.py)
- [strands-py/src/strands/models/sagemaker.py](strands-py/src/strands/models/sagemaker.py)
- [strands-py/src/strands/models/writer.py](strands-py/src/strands/models/writer.py)
- [strands-py/src/strands/types/content.py](strands-py/src/strands/types/content.py)
- [strands-py/src/strands/types/media.py](strands-py/src/strands/types/media.py)
- [strands-py/tests/conftest.py](strands-py/tests/conftest.py)
- [strands-py/tests/strands/models/test_defaults.py](strands-py/tests/strands/models/test_defaults.py)
- [strands-py/tests/strands/models/test_gemini.py](strands-py/tests/strands/models/test_gemini.py)
- [strands-py/tests/strands/models/test_litellm.py](strands-py/tests/strands/models/test_litellm.py)
- [strands-py/tests/strands/models/test_llamaapi.py](strands-py/tests/strands/models/test_llamaapi.py)
- [strands-py/tests/strands/models/test_llamacpp.py](strands-py/tests/strands/models/test_llamacpp.py)
- [strands-py/tests/strands/models/test_mistral.py](strands-py/tests/strands/models/test_mistral.py)
- [strands-py/tests/strands/models/test_ollama.py](strands-py/tests/strands/models/test_ollama.py)
- [strands-py/tests/strands/models/test_openai.py](strands-py/tests/strands/models/test_openai.py)
- [strands-py/tests/strands/models/test_openai_responses.py](strands-py/tests/strands/models/test_openai_responses.py)
- [strands-py/tests/strands/models/test_sagemaker.py](strands-py/tests/strands/models/test_sagemaker.py)
- [strands-py/tests/strands/models/test_writer.py](strands-py/tests/strands/models/test_writer.py)
- [strands-py/tests_integ/conftest.py](strands-py/tests_integ/conftest.py)
- [strands-py/tests_integ/models/test_model_gemini.py](strands-py/tests_integ/models/test_model_gemini.py)
- [strands-py/tests_integ/models/test_model_llamacpp.py](strands-py/tests_integ/models/test_model_llamacpp.py)
- [strands-py/tests_integ/models/test_model_openai.py](strands-py/tests_integ/models/test_model_openai.py)
- [strands-py/tests_integ/resources/pineapple.mp3](strands-py/tests_integ/resources/pineapple.mp3)
- [strands-ts/src/models/__tests__/defaults.test.ts](strands-ts/src/models/__tests__/defaults.test.ts)
- [strands-ts/src/models/defaults.ts](strands-ts/src/models/defaults.ts)
- [strands-ts/src/models/google/adapters.ts](strands-ts/src/models/google/adapters.ts)
- [strands-ts/src/models/openai/__tests__/chat.test.ts](strands-ts/src/models/openai/__tests__/chat.test.ts)
- [strands-ts/src/models/openai/__tests__/mantle.test.ts](strands-ts/src/models/openai/__tests__/mantle.test.ts)
- [strands-ts/src/models/openai/chat-adapter.ts](strands-ts/src/models/openai/chat-adapter.ts)
- [strands-ts/src/models/openai/index.ts](strands-ts/src/models/openai/index.ts)
- [strands-ts/src/models/openai/mantle.ts](strands-ts/src/models/openai/mantle.ts)
- [strands-ts/src/models/openai/model.ts](strands-ts/src/models/openai/model.ts)
- [strands-ts/src/models/openai/types.ts](strands-ts/src/models/openai/types.ts)
- [strands-ts/test/integ/models/google.test.ts](strands-ts/test/integ/models/google.test.ts)
- [strands-ts/test/integ/models/openai/mantle.test.node.ts](strands-ts/test/integ/models/openai/mantle.test.node.ts)

</details>



This page documents the Python model provider subsystem within the Strands SDK (`strands-py`). It covers the abstract base `Model` class, concrete provider implementations (Bedrock, Anthropic, OpenAI, OpenAI Responses, Gemini, Mistral, Ollama, LiteLLM, SageMaker, Writer, LlamaAPI, and LlamaCpp), and the shared validation and defaults utilities (`_validation.py` and `_defaults.py`).

---

## Model Base Class & Protocol

The `Model` class serves as the abstract base class for all Python provider implementations [strands-py/src/strands/models/model.py:25-26](). It defines the interface for configuration management, token counting, asynchronous invocation, and streaming response generators.

### Key Methods and Properties

| Method / Property | Return Type | Description |
| :--- | :--- | :--- |
| `stream(messages, ...)` | `AsyncGenerator[StreamEvent, None]` | Submits messages to the model and yields incremental `StreamEvent` objects. |
| `invoke(messages, ...)` | `dict[str, Any]` | Convenience wrapper that consumes `stream()` and aggregates the final response block. |
| `count_tokens(messages, ...)` | `int` | Computes or queries the token count for a message sequence. |
| `update_config(**kwargs)` | `None` | Dynamically updates provider-specific configuration parameters (e.g., temperature, max tokens). |
| `get_config()` | `BaseModelConfig` | Returns the resolved configuration dictionary including model metadata. |

Sources: [strands-py/src/strands/models/model.py:25-124]()

---

## Provider Implementations

### Amazon Bedrock (`BedrockModel`)
Integrates with AWS Bedrock via `boto3`, utilizing the `converse_stream` API for unified access across multiple model families (Claude, Nova, etc.) [strands-py/src/strands/models/bedrock.py:84-94](). Supports advanced features like Guardrails, prompt caching, and Strict Tools [strands-py/src/strands/models/bedrock.py:127-130]().

### OpenAI (`OpenAIModel` & `OpenAIResponsesModel`)
- **`OpenAIModel`**: Standard Chat Completions implementation utilizing `openai.AsyncOpenAI` [strands-py/src/strands/models/openai.py:53-80]().
- **`OpenAIResponsesModel`**: High-level implementation targeting OpenAI's newer Responses API (requires `openai>=2.0.0`), natively supporting built-in tools like `web_search` and `file_search` [strands-py/src/strands/models/openai_responses.py:1-45]().
- **Mantle Integration**: Both providers support routing requests through Amazon Bedrock's OpenAI-compatible endpoint (`bedrock-mantle`) via `BedrockMantleConfig` [strands-py/src/strands/models/openai.py:97-102](), [strands-py/src/strands/models/openai_responses.py:64-66]().

### Google Gemini (`GeminiModel`)
Integrates with the `google-genai` SDK [strands-py/src/strands/models/gemini.py:15-32](). Supports native token counting via `use_native_token_count=True` and multimodal media (images, PDFs, text) via `inline_data` parts [strands-py/src/strands/models/gemini.py:53-55](), [strands-py/src/strands/models/gemini.py:161-177]().

### Anthropic (`AnthropicModel`)
Direct integration with the Anthropic Python SDK. Manages provider-specific blocks such as `thinking` (extended reasoning) and configures `cache_control` headers for prompt caching [strands-py/src/strands/models/anthropic.py:41-88]().

### Mistral AI (`MistralModel`)
Integrates with the `mistralai` SDK, supporting chat completions, streaming, system prompts, and key-routed prompt caching via `prompt_cache_key` [strands-py/src/strands/models/mistral.py:29-61]().

### LlamaCpp (`LlamaCppModel`)
Connects to local `llama.cpp` servers running in OpenAI-compatible mode [strands-py/src/strands/models/llamacpp.py:1-10](). Supports advanced server features like GBNF grammar constraints, Mirostat sampling, JSON schema validation, and native multimodal inputs [strands-py/src/strands/models/llamacpp.py:82-161]().

### Additional Providers
- **`OllamaModel`**: Local execution via the Ollama API [strands-py/src/strands/models/ollama.py:21-25]().
- **`LiteLLM`**: Universal wrapper supporting over 100 LLM gateways [strands-py/src/strands/models/litellm.py:14-18]().
- **`SageMaker`**: For custom model endpoints deployed on Amazon SageMaker [strands-py/src/strands/models/sagemaker.py:1-10]().
- **`Writer`**: Integration with Writer's Palmyra models [strands-py/src/strands/models/writer.py:1-10]().
- **`LlamaAPI`**: Hosted Llama API endpoints [strands-py/src/strands/models/llamaapi.py:1-10]().

Sources: [strands-py/src/strands/models/bedrock.py:84-151](), [strands-py/src/strands/models/openai.py:53-104](), [strands-py/src/strands/models/openai_responses.py:1-166](), [strands-py/src/strands/models/gemini.py:32-177](), [strands-py/src/strands/models/anthropic.py:41-88](), [strands-py/src/strands/models/mistral.py:29-61](), [strands-py/src/strands/models/llamacpp.py:82-172]()

---

## Validation and Defaults Utilities

Model configurations are verified and enriched using shared validation and lookup modules:
- **`_validation.py`**: Exports `validate_config_keys` to ensure unexpected parameter keys are caught at initialization, alongside helper checkers like `_has_location_source` [strands-py/src/strands/models/_validation.py:1-50]().
- **`_defaults.py`**: Houses `_CONTEXT_WINDOW_LIMITS` and `get_context_window_limit(model_id)` to automatically assign context window ceilings (with cross-region prefix stripping for Bedrock IDs) and resolves model metadata via `resolve_config_metadata` [strands-py/src/strands/models/_defaults.py:25-178]().

Sources: [strands-py/src/strands/models/_validation.py:1-50](), [strands-py/src/strands/models/_defaults.py:25-178]()

---

## Data Flow: Message Processing

Title: "Model Request Flow and Provider Transformation"
```mermaid
graph TD
    subgraph "SDK Core"
        A["Agent.invoke()"] --> B["Model.stream(messages)"]
    end

    subgraph "Provider Implementation (e.g. GeminiModel)"
        B --> C["_format_request_content_part()"]
        C --> D["genai.types.Part"]
        D --> E["client.aio.models.generate_content_stream()"]
    end

    subgraph "Response Handling"
        E --> F["StreamEvent Generation"]
        F --> G["Usage Tracking (input/output tokens)"]
    end
```
Sources: [strands-py/src/strands/models/gemini.py:116-160]()

---

## Natural Language Space to Code Entity Space Mappings

Title: "Model Configuration and Routing Mapping"
```mermaid
graph LR
    subgraph "Natural Language Space"
        NP1["'Use AWS Bedrock with Guardrails'"]
        NP2["'Set a token budget limit'"]
        NP3["'Enable local prompt caching'"]
    end

    subgraph "Code Entity Space"
        NP1 --> C1["BedrockModel(guardrail_id=...)"]
        NP2 --> C2["Limits(total_tokens=...)"]
        NP3 --> C3["CacheConfig(cache_key=...)"]
    end

    C1 -.-> F1["strands-py/src/strands/models/bedrock.py"]
    C2 -.-> F2["strands-py/src/strands/types/agent.py"]
    C3 -.-> F3["strands-py/src/strands/models/_openai_cache.py"]
```
Sources: [strands-py/src/strands/models/bedrock.py:107-110](), [strands-py/src/strands/types/agent.py:43-50](), [strands-py/src/strands/models/_openai_cache.py:1-30]()

Title: "Provider Selection and Token Counting Mapping"
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["'Stream from OpenAI Responses API'"]
        NL2["'Count tokens using Gemini native API'"]
        NL3["'Run local model with grammar constraints'"]
    end

    subgraph "Code Entity Space"
        NL1 --> E1["OpenAIResponsesModel"]
        NL2 --> E2["GeminiModel(use_native_token_count=True)"]
        NL3 --> E3["LlamaCppModel(params={'grammar': ...})"]
    end

    E1 -.-> X1["strands-py/src/strands/models/openai_responses.py"]
    E2 -.-> X2["strands-py/src/strands/models/gemini.py"]
    E3 -.-> X3["strands-py/src/strands/models/llamacpp.py"]
```
Sources: [strands-py/src/strands/models/openai_responses.py:133-135](), [strands-py/src/strands/models/gemini.py:53-55](), [strands-py/src/strands/models/llamacpp.py:82-161]()

---

# Page: Model Routing & Retry Strategies

# Model Routing & Retry Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/tests_integ/models/test_mantle_routing.py](strands-py/tests_integ/models/test_mantle_routing.py)
- [strands-ts/src/__tests__/index.test.ts](strands-ts/src/__tests__/index.test.ts)
- [strands-ts/src/agent/__tests__/agent.model-retry.test.ts](strands-ts/src/agent/__tests__/agent.model-retry.test.ts)
- [strands-ts/src/agent/__tests__/agent.model-routing.test.ts](strands-ts/src/agent/__tests__/agent.model-routing.test.ts)
- [strands-ts/src/hooks/types.ts](strands-ts/src/hooks/types.ts)
- [strands-ts/src/models/routing/__tests__/classifier-strategy.test.ts](strands-ts/src/models/routing/__tests__/classifier-strategy.test.ts)
- [strands-ts/src/models/routing/__tests__/fallback-strategy.test.ts](strands-ts/src/models/routing/__tests__/fallback-strategy.test.ts)
- [strands-ts/src/models/routing/__tests__/router.test.ts](strands-ts/src/models/routing/__tests__/router.test.ts)
- [strands-ts/src/models/routing/classifier-strategy.ts](strands-ts/src/models/routing/classifier-strategy.ts)
- [strands-ts/src/models/routing/fallback-strategy.ts](strands-ts/src/models/routing/fallback-strategy.ts)
- [strands-ts/src/models/routing/index.ts](strands-ts/src/models/routing/index.ts)
- [strands-ts/src/models/routing/router.ts](strands-ts/src/models/routing/router.ts)
- [strands-ts/src/retry/__tests__/default-model-retry-strategy.test.ts](strands-ts/src/retry/__tests__/default-model-retry-strategy.test.ts)
- [strands-ts/src/retry/default-model-retry-strategy.ts](strands-ts/src/retry/default-model-retry-strategy.ts)
- [strands-ts/src/retry/model-retry-strategy.ts](strands-ts/src/retry/model-retry-strategy.ts)
- [strands-ts/test/integ/models/classifier-strategy.test.ts](strands-ts/test/integ/models/classifier-strategy.test.ts)
- [strands-ts/test/integ/models/openai/mantle-routing.test.node.ts](strands-ts/test/integ/models/openai/mantle-routing.test.node.ts)

</details>



## Purpose & Scope
This page details the model resilience subsystem in the Strands SDK, covering model retry strategies, backoff mechanics, throttling/overflow handling, and multi-model routing (`ModelRouter`, fallback, and classifier strategies). These mechanisms ensure robust handling of transient cloud provider failures, rate limits, context window overshoots, and multi-tier model selection.

---

## 1. Model Retry Architecture

Model calls in the SDK are prone to transient infrastructure errors, such as rate-limiting and service throttling. The SDK encapsulates retry orchestration using an abstract base plugin interface called `ModelRetryStrategy` [strands-ts/src/retry/model-retry-strategy.ts:33-33]().

### `ModelRetryStrategy` Lifecycle

The `ModelRetryStrategy` acts as a `Plugin` that registers an event hook for `AfterModelCallEvent` [strands-ts/src/retry/model-retry-strategy.ts:13-105](). When a model call completes with an error, the base class orchestrates the decision flow:

1. **Short-Circuit on Existing Decisions**: If another hook has already set `event.retry = true`, the strategy yields immediately [strands-ts/src/retry/model-retry-strategy.ts:73]().
2. **Short-Circuit on Success**: If `event.error === undefined`, no retry is evaluated [strands-ts/src/retry/model-retry-strategy.ts:74]().
3. **Budget Reset (`attemptCount === 1`)**: At the start of a fresh retry budget (e.g. a new turn or a router candidate switch), `onFirstModelAttempt()` is called to clear stateful subclass counters [strands-ts/src/retry/model-retry-strategy.ts:70-71]().
4. **Compute Decision**: Subclasses implement `computeRetryDecision(event)` to determine whether to retry and the backoff duration (`waitMs`) [strands-ts/src/retry/model-retry-strategy.ts:53]().
5. **Cancellable Sleep**: If `retry: true`, the strategy sleeps using an internal `sleep` helper that listens to the agent's `cancelSignal` [strands-ts/src/retry/model-retry-strategy.ts:78-79]().

```mermaid
graph TD
    A["AfterModelCallEvent"] --> B{{"event.attemptCount === 1?"}}
    B -- "Yes" --> C["onFirstModelAttempt()"]
    B -- "No" --> D{{"event.retry === true?"}}
    C --> D
    D -- "Yes" --> E["Return Early"]
    D -- "No" --> F{{"event.error === undefined?"}}
    F -- "Yes" --> E
    F -- "No" --> G["computeRetryDecision(event)"]
    G --> H{{"decision.retry === true?"}}
    H -- "No" --> E
    H -- "Yes" --> I["sleep(decision.waitMs, agent.cancelSignal)"]
    I --> J["event.retry = true"]

    subclass["ModelRetryStrategy (strands-ts/src/retry/model-retry-strategy.ts)"]
    agent["LocalAgent (strands-ts/src/types/agent.ts)"]
```
*Sources: `strands-ts/src/retry/model-retry-strategy.ts:33-106`*

### Single-Agent Attachment Guard

Because retry strategies maintain per-budget timing state, instances cannot be shared across multiple agent instances. The `initAgent()` method enforces a strict single-agent attachment guard, throwing an error if attached to a second distinct agent [strands-ts/src/retry/model-retry-strategy.ts:95-101]().

---

## 2. Default Backoff & Throttling Handling

The concrete implementation `DefaultModelRetryStrategy` handles standard throttling exceptions produced by model backends [strands-ts/src/retry/default-model-retry-strategy.ts:38-42]().

### Throttling and Error Classification

The default strategy inspects the error via `isRetryable(error)`, which identifies instances of `ModelThrottledError` [strands-ts/src/retry/default-model-retry-strategy.ts:89-91](). 

* **`ModelThrottledError`**: Thrown when a provider responds with HTTP 429 or rate-limit payload markers.
* **`ContextWindowOverflowError`**: Thrown when token counts exceed the maximum context window. Unlike throttling errors, context-overflow errors are generally non-retryable by simple backoff and require summarization, window sliding, or model switching.

### Backoff Configuration

`DefaultModelRetryStrategy` defaults to an exponential backoff schedule (`ExponentialBackoff`) starting at 4,000ms up to a maximum of 240,000ms across 6 total attempts [strands-ts/src/retry/default-model-retry-strategy.ts:17-34]().

```typescript
// Example configuration of DefaultModelRetryStrategy
const strategy = new DefaultModelRetryStrategy({
  maxAttempts: 4,
  backoff: new ExponentialBackoff({ baseMs: 2000, maxMs: 60000 })
})
```
*Sources: `strands-ts/src/retry/default-model-retry-strategy.ts:17-35`*

```mermaid
graph TD
    A["Model Throttled / Error Thrown"] --> B["DefaultModelRetryStrategy.retryModel()"]
    B --> C{{"isRetryable(error)?"}}
    C -- "No" --> D["Propagate Error"]
    C -- "Yes" --> E{{"attemptCount >= maxAttempts?"}}
    E -- "Yes" --> D
    E -- "No" --> F["ExponentialBackoff.nextDelay()"]
    F --> G["Sleep for waitMs (Abortable)"]
    G --> H["Set event.retry = true"]
    H --> I["Agent Re-invokes Model"]

    classDef code font-family: monospace;
    class B,F,H code;
```
*Sources: `strands-ts/src/retry/default-model-retry-strategy.ts:65-119`*

---

## 3. Model Routing Architecture

When an agent needs to switch between multiple models due to capability requirements or fallback routing, it uses `ModelRouter` and `RoutingCandidate` [strands-ts/src/models/routing/router.ts:57-190]().

### `RoutingCandidate`

A `RoutingCandidate` wraps a concrete `Model` or an opaque nested `ModelRouter` alongside optional strategy-facing metadata [strands-ts/src/models/routing/router.ts:37-82](). 

```typescript
export interface RoutingCandidateOptions {
  readonly model: Model | ModelRouter
  readonly name?: string
  readonly description?: string
  readonly metadata?: Readonly<Record<string, JSONValue>>
}
```
*Sources: `strands-ts/src/models/routing/router.ts:37-46`*

Candidates are frozen upon construction, and any provided metadata is deeply validated to ensure it is JSON-serializable and free of functions or non-finite numbers [strands-ts/src/models/routing/router.ts:71-80]().

### `ModelRouter` Execution Flow

`ModelRouter` implements `Plugin` and intercepts model selection via the middleware execution pipeline [strands-ts/src/models/routing/router.ts:25-130]().

```mermaid
graph TD
    A["Agent Invocation"] --> B["ModelRouter.attachToAgent()"]
    B --> C["Before Model Stage (Input)"]
    C --> D["RoutingStrategy.select(context)"]
    D --> E{{"Candidate Selected?"}}
    E -- "Yes" --> F["Update RoutingState.model"]
    E -- "No" --> G["Use Default Opening Model"]
    F --> H["Execute Model Stream/Invoke"]
    G --> H
    H --> I{{"Model Call Fails?"}}
    I -- "Yes" --> J["Evaluate Fallback / Next Candidate"]
    J --> D
    I -- "No" --> K["Complete Turn"]

    router["ModelRouter (strands-ts/src/models/routing/router.ts)"]
    strategy["RoutingStrategy (strands-ts/src/models/routing/strategy.ts)"]
```
*Sources: `strands-ts/src/models/routing/router.ts:129-190`*

---

## 4. Routing Strategies

The routing subsystem separates the *decision-making logic* (`RoutingStrategy`) from the *execution harness* (`ModelRouter`).

### `FallbackStrategy`
The default routing strategy in the SDK. It tracks failure counts per candidate and selects the candidate with the fewest recorded failures, breaking ties via declaration order [strands-ts/src/models/routing/router.ts:130-135](). If a candidate encounters an unhandled exception or exhausts its retry budget, the router switches to the next viable candidate, bounded by `maxSwitches` [strands-ts/src/models/routing/router.ts:88-90]().

### `ClassifierStrategy`
An advanced routing strategy that inspects prompt content, system instructions, or task metadata to dynamically route requests to specialized models (e.g., routing a vision-heavy prompt to a multimodal model candidate while routing simple text tasks to a faster, lower-cost model).

```typescript
// Example routing setup with FallbackStrategy
const router = new ModelRouter([
  new RoutingCandidate({ model: primaryModel, name: 'primary' }),
  new RoutingCandidate({ model: backupModel, name: 'backup' })
], {
  maxSwitches: 2
})
```
*Sources: `strands-ts/src/models/routing/router.ts:120-128`*

---

## Sources
- `strands-ts/src/retry/model-retry-strategy.ts`
- `strands-ts/src/retry/default-model-retry-strategy.ts`
- `strands-ts/src/models/routing/router.ts`
- `strands-ts/src/models/routing/index.ts`
- `strands-ts/src/hooks/types.ts`
- `strands-ts/src/__tests__/index.test.ts`

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-test-lint.yml](.github/workflows/python-test-lint.yml)
- [strands-py/docs/MCP_VERSIONS.md](strands-py/docs/MCP_VERSIONS.md)
- [strands-py/src/strands/tools/mcp/__init__.py](strands-py/src/strands/tools/mcp/__init__.py)
- [strands-py/src/strands/tools/mcp/_compat.py](strands-py/src/strands/tools/mcp/_compat.py)
- [strands-py/src/strands/tools/mcp/mcp_agent_tool.py](strands-py/src/strands/tools/mcp/mcp_agent_tool.py)
- [strands-py/src/strands/tools/mcp/mcp_client.py](strands-py/src/strands/tools/mcp/mcp_client.py)
- [strands-py/src/strands/tools/mcp/mcp_instrumentation.py](strands-py/src/strands/tools/mcp/mcp_instrumentation.py)
- [strands-py/src/strands/tools/mcp/mcp_tasks.py](strands-py/src/strands/tools/mcp/mcp_tasks.py)
- [strands-py/src/strands/tools/mcp/mcp_types.py](strands-py/src/strands/tools/mcp/mcp_types.py)
- [strands-py/tests/strands/tools/mcp/conftest.py](strands-py/tests/strands/tools/mcp/conftest.py)
- [strands-py/tests/strands/tools/mcp/test__compat.py](strands-py/tests/strands/tools/mcp/test__compat.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_agent_tool.py](strands-py/tests/strands/tools/mcp/test_mcp_agent_tool.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_client.py](strands-py/tests/strands/tools/mcp/test_mcp_client.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_client_auth.py](strands-py/tests/strands/tools/mcp/test_mcp_client_auth.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_client_load_servers.py](strands-py/tests/strands/tools/mcp/test_mcp_client_load_servers.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_client_tasks.py](strands-py/tests/strands/tools/mcp/test_mcp_client_tasks.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_client_tasks_v2.py](strands-py/tests/strands/tools/mcp/test_mcp_client_tasks_v2.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_instrumentation.py](strands-py/tests/strands/tools/mcp/test_mcp_instrumentation.py)

</details>



The Strands Agents SDK provides native support for the **Model Context Protocol (MCP)**, allowing agents to connect to external servers to discover tools, resources, and prompts. This integration enables a standardized way for agents to extend their capabilities by interacting with specialized MCP servers over various transports like Stdio and HTTP.

## Overview

MCP support is implemented in both the TypeScript and Python SDKs through dedicated client classes (`McpClient` in TypeScript, `MCPClient` in Python). These clients manage the connection lifecycle to MCP servers and bridge the server's tools into the SDK's native tool execution system.

### Key Capabilities
- **Dynamic Tool Discovery**: Automatically lists, filters, and ingests tools from connected MCP servers [strands-py/src/strands/tools/mcp/mcp_client.py:119-149]().
- **Transport Flexibility**: Supports `Stdio` (local processes), `SSE` (Server-Sent Events), and `StreamableHTTP` (remote servers) [strands-py/src/strands/tools/mcp/mcp_client.py:174-180]().
- **Elicitation & Multi Round-Trip Requests**: Handles server-initiated requests for additional user input during tool execution or via SEP-2322 / SEP-2663 specifications [strands-py/src/strands/tools/mcp/_compat.py:75-122]().
- **Experimental and Standardized Tasks**: Support for long-running tools with progress tracking via the MCP Tasks specification [strands-py/tests/strands/tools/mcp/test_mcp_client_tasks.py:23-48]().
- **Trace Propagation**: Automatically injects OpenTelemetry trace context into tool calls to maintain observability across the client-server boundary [strands-py/src/strands/tools/mcp/mcp_instrumentation.py:41-65]().

**Diagram: MCP Integration Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        AgentIntent["Agent Reasoning Intent"]
    end

    subgraph "Code Entity Space (SDK)"
        Agent["Agent"]
        MCPClient["MCPClient [strands-py/src/strands/tools/mcp/mcp_client.py:34-204]"]
        MCPAgentTool["MCPAgentTool [strands-py/src/strands/tools/mcp/mcp_agent_tool.py:25-135]"]
        _compat["_compat [strands-py/src/strands/tools/mcp/_compat.py:1-159]"]
    end

    subgraph "External Space"
        MCPServer["External MCP Server Process or URL"]
    end

    User --> Agent
    Agent --> MCPClient
    MCPClient -- "list_tools_sync()" --> MCPAgentTool
    MCPAgentTool -- "call_tool_async()" --> _compat
    _compat -- "JSON-RPC over Transport" --> MCPServer
```
Sources: [strands-py/src/strands/tools/mcp/mcp_client.py:34-204](), [strands-py/src/strands/tools/mcp/mcp_agent_tool.py:25-134](), [strands-py/src/strands/tools/mcp/_compat.py:1-159]()

## Tool Mapping & Protocol Compatibility

When an `MCPClient` connects to a server, it discovers tools and wraps them in `MCPAgentTool` (Python) or `McpTool` (TypeScript) instances. These wrappers handle translation between SDK message structures and MCP protocol models.

To maintain cross-version stability with major releases of the official `mcp` package (such as `mcp` 1.x vs 2.x), the Python SDK utilizes a compatibility module `_compat.py` that abstracts version-dependent renames, protocol revisions (like SEP-2322 multi round-trips), and task specifications [strands-py/src/strands/tools/mcp/_compat.py:1-55]().

**Diagram: Protocol & Transport Execution**
```mermaid
graph TD
    subgraph "Code Entity Space (SDK)"
        MCPAgentTool["MCPAgentTool [strands-py/src/strands/tools/mcp/mcp_agent_tool.py:111-135]"]
        MCPClient["MCPClient [strands-py/src/strands/tools/mcp/mcp_client.py:1-204]"]
        inject_trace_context["inject_trace_context [strands-py/src/strands/tools/mcp/mcp_instrumentation.py:41-65]"]
    end

    subgraph "External Space"
        StdioTransport["StdioServerParameters [strands-py/src/strands/tools/mcp/mcp_client.py:34]"]
        HttpTransport["streamable_http_transport [strands-py/src/strands/tools/mcp/_compat.py:44]"]
        SseTransport["sse_client [strands-py/src/strands/tools/mcp/mcp_client.py:36]"]
    end

    MCPAgentTool --> MCPClient
    MCPClient --> inject_trace_context
    inject_trace_context --> StdioTransport
    inject_trace_context --> HttpTransport
    inject_trace_context --> SseTransport
```
Sources: [strands-py/src/strands/tools/mcp/mcp_client.py:34-36](), [strands-py/src/strands/tools/mcp/mcp_agent_tool.py:111-134](), [strands-py/src/strands/tools/mcp/mcp_instrumentation.py:41-65](), [strands-py/src/strands/tools/mcp/_compat.py:44]()

## Sub-Topics and Child Pages

MCP integration is detailed across specialized child pages and companion packages:

- **[TypeScript MCP Client](#4.1)** — Covers `McpClient`, `McpTool`, connection lifecycles, Stdio and streamable HTTP transports, config loading, annotations, elicitation callbacks, and OpenTelemetry trace context injection.
- **[Python MCP Client](#4.2)** — Covers `MCPClient` background-thread architecture, `load_servers` configuration, transports, the `_compat` layer for MCP 1.x/2.x differences, MCP tasks (SEP-2663), multi round-trip retries (MRTR), authentication, and telemetry instrumentation.
- **[Strands MCP Server (strands-mcp)](#4.3)** — Covers the `strands-agents-mcp-server` package, server entrypoint, documentation indexer, cache mechanisms, packaging, CI pipelines, and the `mcp_router` vended tool that fans out requests across multiple MCP servers.

Sources: [strands-py/src/strands/tools/mcp/mcp_client.py:1-204](), [strands-py/src/strands/tools/mcp/_compat.py:1-55]()

---

# Page: TypeScript MCP Client

# TypeScript MCP Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-ts/examples/mcp/package.json](strands-ts/examples/mcp/package.json)
- [strands-ts/examples/mcp/src/index.ts](strands-ts/examples/mcp/src/index.ts)
- [strands-ts/src/mcp/__tests__/client-annotations.test.ts](strands-ts/src/mcp/__tests__/client-annotations.test.ts)
- [strands-ts/src/mcp/__tests__/client.test.ts](strands-ts/src/mcp/__tests__/client.test.ts)
- [strands-ts/src/mcp/__tests__/config.test.node.ts](strands-ts/src/mcp/__tests__/config.test.node.ts)
- [strands-ts/src/mcp/client.ts](strands-ts/src/mcp/client.ts)
- [strands-ts/src/mcp/config.node.ts](strands-ts/src/mcp/config.node.ts)
- [strands-ts/src/mcp/config.ts](strands-ts/src/mcp/config.ts)
- [strands-ts/src/mcp/index.ts](strands-ts/src/mcp/index.ts)
- [strands-ts/src/tools/mcp-tool.ts](strands-ts/src/tools/mcp-tool.ts)
- [strands-ts/src/types/elicitation.ts](strands-ts/src/types/elicitation.ts)

</details>



The `McpClient` provides a robust implementation for interacting with Model Context Protocol (MCP) servers. It allows an `Agent` to dynamically discover and execute tools hosted on remote servers, supporting various transport protocols, authentication mechanisms, configuration loading, and trace context injection.

## McpClient Architecture

The `McpClient` class acts as a bridge between the Strands SDK and the underlying `@modelcontextprotocol/client` [strands-ts/src/mcp/client.ts:1-10](). It manages the connection lifecycle, tool discovery, and execution mapping.

### Key Components

| Class/Interface | Role |
| :--- | :--- |
| `McpClient` | Main orchestrator for connecting to MCP servers and managing tool state [strands-ts/src/mcp/client.ts:148-148](). |
| `McpTool` | A `Tool` implementation that proxies calls to the remote server [strands-ts/src/tools/mcp-tool.ts:28-28](). |
| `McpTransport` | A widened transport type allowing flexible MCP transport assignments [strands-ts/src/mcp/client.ts:28-28](). |
| `ElicitationCallback` | A function provided by the user to handle server-initiated input requests [strands-ts/src/types/elicitation.ts:17-23](). |

### Data Flow: Tool Execution

When an `Agent` invokes an `McpTool`, the request flows through the `McpClient`, which injects telemetry context before sending it to the remote server.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        Agent["Agent Instance"]
    end

    subgraph "Code Entity Space"
        McpTool["McpTool (strands-ts/src/tools/mcp-tool.ts)"]
        McpClient["McpClient (strands-ts/src/mcp/client.ts)"]
        McpSDKClient["@modelcontextprotocol/client Client"]
        Transport["Transport (Stdio/StreamableHTTP)"]
    end

    User --> Agent
    Agent -- "calls McpTool.stream()" --> McpTool[strands-ts/src/tools/mcp-tool.ts:49-97]
    McpTool -- "calls McpClient.callTool()" --> McpClient
    McpClient -- "injects traceparent" --> McpSDKClient
    McpSDKClient -- "JSON-RPC" --> Transport
    Transport -- "Request" --> Server["MCP Server"]
```

Sources: [strands-ts/src/mcp/client.ts:1-148](), [strands-ts/src/tools/mcp-tool.ts:49-97]()

---

## Connection Lifecycle

The `McpClient` transitions through three primary states: `disconnected`, `connected`, and `failed` [strands-ts/src/mcp/client.ts:54-56]().

*   **Initialization**: The constructor configures the client with metadata and capabilities, such as elicitation support and tool change listeners [strands-ts/src/mcp/client.ts:97-127]().
*   **Connecting**: The `connect()` method starts the transport and performs the MCP handshake. It also registers notification handlers for logging.
*   **Disconnection**: `disconnect()` safely closes the SDK client and the underlying transport.

Sources: [strands-ts/src/mcp/client.ts:54-127]()

---

## Transport Types

The SDK supports several transport mechanisms. In Node.js environments, these are often resolved automatically via `McpClient.loadServers` [strands-ts/src/mcp/client.ts:171-172]().

1.  **Stdio**: Used for local server processes (e.g., running a Python or Node.js script) [strands-ts/src/mcp/config.node.ts:76-87]().
2.  **StreamableHTTP**: Used for remote servers over HTTP, supporting machine-to-machine authentication via OAuth or custom headers [strands-ts/src/mcp/config.node.ts:89-102]().
3.  **SSE**: Server-Sent Events transport for web-friendly streaming connections [strands-ts/src/mcp/config.node.ts:104-117]().

```mermaid
classDiagram
    class McpClient {
        -Transport _transport
        +connect()
        +listTools()
    }
    class Transport {
        <<interface>>
        +start()
        +send()
        +close()
    }
    class StdioClientTransport {
        +command: string
        +args: string[]
    }
    class StreamableHTTPClientTransport {
        +url: URL
        +headers: Record
    }
    class SSEClientTransport {
        +url: URL
    }

    McpClient o-- Transport
    Transport <|-- StdioClientTransport
    Transport <|-- StreamableHTTPClientTransport
    Transport <|-- SSEClientTransport
```

Sources: [strands-ts/src/mcp/config.node.ts:48-117](), [strands-ts/src/mcp/client.ts:1-30]()

---

## Config Loading

The `McpClient.loadServers` function parses declarative MCP server configurations (either from a file path or an object map) and translates them into `McpClient` instances [strands-ts/src/mcp/client.ts:171-172](), [strands-ts/src/mcp/config.node.ts:23-27](). 

*   **Environment Interpolation**: `${VAR}` and `${env:VAR}` placeholders in commands, arguments, environment variables, working directories, URLs, and headers are evaluated against `process.env` [strands-ts/src/mcp/config.node.ts:76-117]().
*   **Error Handling**: Missing variables or connection failures throw errors unless `continueOnError` is set to `true`, which skips the problematic server and emits a warning log [strands-ts/src/mcp/config.node.ts:39-71]().

Sources: [strands-ts/src/mcp/config.node.ts:23-117]()

---

## Annotations

MCP tool annotations (such as `readOnlyHint`, `destructiveHint`, and `title`) are surfaced from the remote server during tool discovery and propagated into the tool specifications (`toolSpec.annotations`) [strands-ts/src/mcp/__tests__/client-annotations.test.ts:30-44](). The underlying MCP SDK validates these fields against its Zod schemas, stripping out unknown keys while preserving standard annotations [strands-ts/src/mcp/__tests__/client-annotations.test.ts:46-56]().

Sources: [strands-ts/src/mcp/__tests__/client-annotations.test.ts:1-65]()

---

## Elicitation Callbacks

MCP Servers may require additional user input during tool execution (e.g., confirming a sensitive action or collecting form/URL inputs). The SDK handles this via the `ElicitationCallback` interface [strands-ts/src/types/elicitation.ts:17-23]().

1.  The server sends an `elicit` request.
2.  The `McpClient` routes this request to the registered `elicitationCallback` [strands-ts/src/mcp/client.ts:115-120]().
3.  The callback returns an `ElicitResult` (accept with content, decline, or cancel), which is returned to the server to resume execution [strands-ts/src/types/elicitation.ts:17-23]().

Sources: [strands-ts/src/types/elicitation.ts:1-23](), [strands-ts/src/mcp/client.ts:115-120]()

---

## Trace Context Injection

To maintain observability across distributed tool calls, `McpClient` automatically injects OpenTelemetry trace context into tool call arguments [strands-ts/src/mcp/__tests__/client.test.ts:157-186]().

*   **Context Injection**: If an active OTel span exists, the client adds a `_meta` field to the tool arguments containing a `traceparent` [strands-ts/src/mcp/__tests__/client.test.ts:157-169]().
*   **Merging**: If the arguments already contain a `_meta` field (e.g., for progress tokens), the client merges the telemetry data into the existing object without overwriting other metadata keys [strands-ts/src/mcp/__tests__/client.test.ts:171-186]().

Sources: [strands-ts/src/mcp/__tests__/client.test.ts:157-186]()

---

## Content Mapping

The `McpTool` is responsible for translating MCP-specific content types into Strands SDK primitives [strands-ts/src/tools/mcp-tool.ts:105-191]().

| MCP Type | SDK Block | Logic |
| :--- | :--- | :--- |
| `text` | `TextBlock` | Maps string text directly [strands-ts/src/tools/mcp-tool.ts:113-116](). |
| `image` | `ImageBlock` | Decodes base64 data and detects format via MIME type [strands-ts/src/tools/mcp-tool.ts:119-154](). |
| `resource` | `TextBlock` / `ImageBlock` | Handles embedded text or blob resources [strands-ts/src/tools/mcp-tool.ts:122-123](). |
| Unknown | `JsonBlock` | Fallback for arbitrary structured data [strands-ts/src/tools/mcp-tool.ts:125-127](). |

Sources: [strands-ts/src/tools/mcp-tool.ts:105-191]()

---

# Page: Python MCP Client

# Python MCP Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-test-lint.yml](.github/workflows/python-test-lint.yml)
- [strands-py/docs/MCP_VERSIONS.md](strands-py/docs/MCP_VERSIONS.md)
- [strands-py/src/strands/tools/mcp/__init__.py](strands-py/src/strands/tools/mcp/__init__.py)
- [strands-py/src/strands/tools/mcp/_compat.py](strands-py/src/strands/tools/mcp/_compat.py)
- [strands-py/src/strands/tools/mcp/mcp_agent_tool.py](strands-py/src/strands/tools/mcp/mcp_agent_tool.py)
- [strands-py/src/strands/tools/mcp/mcp_client.py](strands-py/src/strands/tools/mcp/mcp_client.py)
- [strands-py/src/strands/tools/mcp/mcp_instrumentation.py](strands-py/src/strands/tools/mcp/mcp_instrumentation.py)
- [strands-py/src/strands/tools/mcp/mcp_tasks.py](strands-py/src/strands/tools/mcp/mcp_tasks.py)
- [strands-py/src/strands/tools/mcp/mcp_types.py](strands-py/src/strands/tools/mcp/mcp_types.py)
- [strands-py/tests/strands/tools/mcp/conftest.py](strands-py/tests/strands/tools/mcp/conftest.py)
- [strands-py/tests/strands/tools/mcp/test__compat.py](strands-py/tests/strands/tools/mcp/test__compat.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_agent_tool.py](strands-py/tests/strands/tools/mcp/test_mcp_agent_tool.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_client.py](strands-py/tests/strands/tools/mcp/test_mcp_client.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_client_auth.py](strands-py/tests/strands/tools/mcp/test_mcp_client_auth.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_client_load_servers.py](strands-py/tests/strands/tools/mcp/test_mcp_client_load_servers.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_client_tasks.py](strands-py/tests/strands/tools/mcp/test_mcp_client_tasks.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_client_tasks_v2.py](strands-py/tests/strands/tools/mcp/test_mcp_client_tasks_v2.py)
- [strands-py/tests/strands/tools/mcp/test_mcp_instrumentation.py](strands-py/tests/strands/tools/mcp/test_mcp_instrumentation.py)

</details>



The `MCPClient` class provides a robust mechanism for Python agents to connect to servers implementing the **Model Context Protocol (MCP)**. It handles connection lifecycles, tool discovery, multi round-trip requests (MRTR), tasks, authentication, and background execution across various transports.

## Architecture & Background-Thread Execution

The `MCPClient` is designed as a `ToolProvider` that manages an asynchronous `ClientSession` within a synchronous-friendly context manager. Because MCP protocols rely heavily on asynchronous event loops (via `anyio` or `asyncio`), `MCPClient` spawns a dedicated background thread to run its event loop, preventing blocking in synchronous host applications.

### Connection Flow
When an `MCPClient` is initialized and entered via a context manager:
1. **Thread Setup**: Upon `__enter__`, a `threading.Thread` is started to run a dedicated `asyncio` event loop [strands-py/src/strands/tools/mcp/mcp_client.py:348-385]().
2. **Protocol Handshake**: The client negotiates connection parameters and calls `initialize()` (or `discover()` on MCP 2.x) on the MCP session, capturing server capabilities and instructions [strands-py/src/strands/tools/mcp/mcp_client.py:465-492]().
3. **Tool Ingestion**: Tools are discovered via `list_tools_sync()` and wrapped as `MCPAgentTool` objects [strands-py/src/strands/tools/mcp/mcp_client.py:651-724]().

### Natural Language to Code Entity Space: MCP Client Lifecycle
Title: MCP Client Background Thread Lifecycle
```mermaid
graph TD
    "User Code" -- "with MCPClient(...) as client" --> "MCPClient.__enter__"["MCPClient.__enter__()"]
    "MCPClient.__enter__" -- "spawn" --> "Thread"["threading.Thread"]
    subgraph "Background Thread (Async Loop)"
        "Thread" -- "run" --> "Loop"["asyncio.run_coroutine_threadsafe"]
        "Loop" -- "connect" --> "Session"["mcp.ClientSession"]
        "Session" -- "MCP Protocol" --> "Server"["MCP Server (External)"]
    end
    "MCPClient.__enter__" -- "wait" --> "InitFuture"["self._init_future.result()"]
    "InitFuture" -- "ready" --> "User Code"
    "User Code" -- "exit context" --> "MCPClient.__exit__"["MCPClient.__exit__()"]
    "MCPClient.__exit__" -- "signal" --> "CloseFuture"["self._close_future"]
```
Sources: [strands-py/src/strands/tools/mcp/mcp_client.py:348-400](), [strands-py/src/strands/tools/mcp/mcp_client.py:450-510]()

Sources: [strands-py/src/strands/tools/mcp/mcp_client.py:1-492]()

---

## Transports & `load_servers` Configuration

The SDK supports multiple transports via the `mcp` Python library and specialized adapters.

| Transport Type | Implementation Detail | Use Case |
| :--- | :--- | :--- |
| **Stdio** | Uses `mcp.stdio_client` with `StdioServerParameters` [strands-py/src/strands/tools/mcp/mcp_client.py:34]() | Local CLI tools or `uvx` managed packages. |
| **Streamable HTTP** | Uses `streamable_http_transport` from `_compat` [strands-py/src/strands/tools/mcp/mcp_client.py:77]() | Modern HTTP-based MCP servers with streaming support. |
| **SSE** | Uses `mcp.client.sse.sse_client` [strands-py/src/strands/tools/mcp/mcp_client.py:36]() | Remote microservices using Server-Sent Events. |

### Configuration via `load_servers`
The `MCPClient.load_servers()` method allows bulk initialization from a JSON configuration schema (`MCPServerConfig`) [strands-py/src/strands/tools/mcp/mcp_client.py:158-190](). It supports:
- **Environment Variable Interpolation**: Strings supporting `${VAR}` or `${env:VAR}` are dynamically evaluated against `os.environ` [strands-py/src/strands/tools/mcp/mcp_client.py:163]()
- **Path Expansion**: Tilde (`~`) in `command` and `cwd` paths is expanded to the home directory [strands-py/src/strands/tools/mcp/mcp_client.py:163]()
- **Error Resilience**: `continue_on_error` skips failed server resolutions or connection failures without crashing the agent [strands-py/src/strands/tools/mcp/mcp_client.py:168-171]()
- **Tool Filtering**: `ToolFilters` governs allowed and rejected rules via string patterns, regular expressions, or custom callback functions [strands-py/src/strands/tools/mcp/mcp_client.py:132-149]()

Sources: [strands-py/src/strands/tools/mcp/mcp_client.py:158-190](), [strands-py/tests/strands/tools/mcp/test_mcp_client_load_servers.py:46-110]()

---

## Compatibility Layer (`_compat`) for MCP 1.x and 2.x

Because the upstream `mcp` package introduced breaking changes in 2.0 (renaming classes, shifting model attributes from camelCase to snake_case, relocating protocols, and updating timeout parameter types), Strands maintains a compatibility module at `src/strands/tools/mcp/_compat.py` [strands-py/src/strands/tools/mcp/_compat.py:1-159]().

- **Feature Probing**: Rather than rigid version parsing, `MCP_V2` is feature-probed (`hasattr(ClientSession, "discover")`) [strands-py/src/strands/tools/mcp/_compat.py:54]().
- **Attribute Accessors**: Accessors like `next_cursor()`, `resource_templates()`, `input_schema()`, and `output_schema()` transparently read camelCase fields on 1.x and snake_case fields on 2.x [strands-py/tests/strands/tools/mcp/test__compat.py:66-98]().
- **Timeout Conversions**: Normalizes timeout inputs between `timedelta` (1.x) and `float` seconds (2.x) [strands-py/tests/strands/tools/mcp/test__compat.py:100-121]().

Sources: [strands-py/src/strands/tools/mcp/_compat.py:1-159](), [strands-py/docs/MCP_VERSIONS.md:1-44]()

---

## Multi Round-Trip Requests (MRTR) & SEP-2322

The 2026-07-28 protocol specification (SEP-2322) replaced server-initiated requests with multi round-trip requests. Instead of issuing out-of-band callbacks mid-call, servers return an `InputRequiredResult` from `tools/call`, `prompts/get`, or `resources/read`.

### MRTR Execution Flow
The compatibility function `_drive_input_required` handles session-level round-trips by driving input requests through `session.dispatch_input_request` up to a maximum round cap (`_INPUT_REQUIRED_MAX_ROUNDS = 10`) [strands-py/src/strands/tools/mcp/_compat.py:75-122]().

Title: MRTR Round-Trip Execution Flow
```mermaid
graph TD
    "MCPClient" -- "call_tool()" --> "CallOnce"["Call Request"]
    "CallOnce" -- "Returns InputRequiredResult" --> "CheckResult"{"Is InputRequiredResult?"}
    "CheckResult" -- "Yes" --> "Dispatch"["session.dispatch_input_request()"]
    "Dispatch" -- "User / Callback Input" --> "Gather"["Collect Responses & request_state"]
    "Gather" -- "Retry Call" --> "CallOnce"
    "CheckResult" -- "No / Terminal" --> "ReturnResult"["Return Terminal Result"]
```
Sources: [strands-py/src/strands/tools/mcp/_compat.py:75-122]()

Sources: [strands-py/src/strands/tools/mcp/_compat.py:75-122]()

---

## MCP Tasks (SEP-2663)

For long-running operations, `MCPClient` supports task-augmented tool execution via `TasksConfig` [strands-py/src/strands/tools/mcp/mcp_tasks.py:1-111]().

- **Protocol Versioning**: On MCP 2.x, the client drives the finalized SEP-2663 task extension (`io.modelcontextprotocol/tasks`). On MCP 1.x, it falls back to the legacy 2025-11-25 experimental task flow (`ClientSession.experimental`) [strands-py/docs/MCP_VERSIONS.md:11]().
- **Polling & Timeouts**: Tasks poll for completion based on configured TTLs and poll timeouts (`poll_timeout`, `ttl`), raising `MCPTaskError` or converting terminal failures (`failed`, `cancelled`) into agent-compatible error responses [strands-py/src/strands/tools/mcp/mcp_tasks.py:91-111](), [strands-py/tests/strands/tools/mcp/test_mcp_client_tasks.py:100-145]().

Sources: [strands-py/src/strands/tools/mcp/mcp_tasks.py:1-111](), [strands-py/tests/strands/tools/mcp/test_mcp_client_tasks.py:1-155]()

---

## Authentication

`MCPClient` supports OAuth machine-to-machine authentication (via `client_credentials` grant) configured through the `auth` key in `MCPServerConfig` for streamable HTTP transports [strands-py/src/strands/tools/mcp/mcp_client.py:165-166](). Furthermore, `auth_provider` parameters accommodate `httpx.Auth` objects, adapting them seamlessly across `httpx` major versions [strands-py/docs/MCP_VERSIONS.md:41]().

Sources: [strands-py/src/strands/tools/mcp/mcp_client.py:158-190](), [strands-py/docs/MCP_VERSIONS.md:1-44]()

---

## OpenTelemetry Instrumentation

Distributed tracing across MCP client-server boundaries is managed via `inject_trace_context` [strands-py/src/strands/tools/mcp/mcp_instrumentation.py:41-65]().

- **Client-Side Injection**: Active OpenTelemetry trace context (`traceparent`, `tracestate`) is injected into the `_meta` dictionary of outgoing request payloads without mutating caller metadata [strands-py/src/strands/tools/mcp/mcp_instrumentation.py:41-65](). Propagator errors are safely swallowed to prevent telemetry failures from breaking tool execution [strands-py/src/strands/tools/mcp/mcp_instrumentation.py:49-50]().
- **Server-Side Patching**: For in-process MCP servers on MCP 1.x, `mcp_instrumentation()` applies transport-level context extraction and session-level readers/writers [strands-py/src/strands/tools/mcp/mcp_instrumentation.py:84-168](). (MCP 2.x propagates trace context natively [strands-py/src/strands/tools/mcp/mcp_instrumentation.py:12]()).

Sources: [strands-py/src/strands/tools/mcp/mcp_instrumentation.py:1-168](), [strands-py/tests/strands/tools/mcp/test_mcp_instrumentation.py:1-172]()

---

# Page: Strands MCP Server (strands-mcp)

# Strands MCP Server (strands-mcp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/mcp-pr-and-push.yml](.github/workflows/mcp-pr-and-push.yml)
- [strands-mcp/.gitignore](strands-mcp/.gitignore)
- [strands-mcp/.pre-commit-config.yaml](strands-mcp/.pre-commit-config.yaml)
- [strands-mcp/README.md](strands-mcp/README.md)
- [strands-mcp/pyproject.toml](strands-mcp/pyproject.toml)
- [strands-mcp/src/strands_mcp_server/server.py](strands-mcp/src/strands_mcp_server/server.py)
- [strands-mcp/src/strands_mcp_server/utils/cache.py](strands-mcp/src/strands_mcp_server/utils/cache.py)
- [strands-mcp/src/strands_mcp_server/utils/indexer.py](strands-mcp/src/strands_mcp_server/utils/indexer.py)
- [strands-mcp/tests/test_cache.py](strands-mcp/tests/test_cache.py)
- [strands-mcp/tests/test_dependencies.py](strands-mcp/tests/test_dependencies.py)
- [strands-mcp/tests/test_indexer.py](strands-mcp/tests/test_indexer.py)
- [strands-mcp/tests/test_indexer_concurrency.py](strands-mcp/tests/test_indexer_concurrency.py)
- [strands-py/README.md](strands-py/README.md)
- [strands-py/src/strands/experimental/bidi/models/__init__.py](strands-py/src/strands/experimental/bidi/models/__init__.py)
- [strands-py/src/strands/vended_tools/__init__.py](strands-py/src/strands/vended_tools/__init__.py)
- [strands-py/src/strands/vended_tools/mcp_router/__init__.py](strands-py/src/strands/vended_tools/mcp_router/__init__.py)
- [strands-py/src/strands/vended_tools/mcp_router/mcp_router.py](strands-py/src/strands/vended_tools/mcp_router/mcp_router.py)
- [strands-py/src/strands/vended_tools/mcp_router/types.py](strands-py/src/strands/vended_tools/mcp_router/types.py)
- [strands-py/tests/strands/vended_tools/test_mcp_router.py](strands-py/tests/strands/vended_tools/test_mcp_router.py)
- [strands-ts/README.md](strands-ts/README.md)

</details>



The `strands-mcp` package (`strands-agents-mcp-server`) provides a Model Context Protocol (MCP) server implementation designed to surface curated documentation for building AI agents with Strands [strands-mcp/README.md:38-38](), [strands-mcp/pyproject.toml:2-4](). It enables AI coding assistants to discover guides and API references using semantic search, inspect page tables of contents, and fetch sectioned markdown content for optimal token efficiency. 

Additionally, this page covers the `mcp_router` vended tool (`strands-py/src/strands/vended_tools/mcp_router/`), which allows agents to dynamically fan out and interact with multiple external MCP servers at runtime [strands-py/src/strands/vended_tools/mcp_router/types.py:5-14]().

---

## 1. Server Entrypoint & Tool Definitions

The server is built using the `FastMCP` framework (`mcp.server.fastmcp.FastMCP`) [strands-mcp/src/strands_mcp_server/server.py:5-21](). It defines an executable entrypoint mapped to `strands_mcp_server.server:main` [strands-mcp/pyproject.toml:31-32]().

### Core Tools Exposed
- **`search_docs(query, k)`**: Executes weighted TF-IDF searches over document titles and hydrated content [strands-mcp/src/strands_mcp_server/server.py:25-56](). Automatically triggers on-demand background hydration for top-ranked results to populate content snippets [strands-mcp/src/strands_mcp_server/server.py:59-65]().
- **`fetch_doc(uri, section)`**: Reads documentation pages with smart sectioning [strands-mcp/src/strands_mcp_server/server.py:84-134](). Supports TOC mode (returning headers and preambles), section mode (returning specific markdown sections), and direct full-content returns for small documents under ~8KB [strands-mcp/src/strands_mcp_server/server.py:148-183]().
- **URL Validation**: `_is_valid_doc_url()` ensures that all requested documentation URIs strictly target `https://strandsagents.com` over HTTPS [strands-mcp/src/strands_mcp_server/server.py:12-18]().

```mermaid
graph TD
  A["Client / LLM Tool Request"] -->|"search_docs(query, k)"| B["search_docs() in server.py"]
  A -->|"fetch_doc(uri, section)"| C["fetch_doc() in server.py"]
  B --> D["cache.get_index().search()"]
  B --> E["ThreadPoolExecutor / cache.ensure_page()"]
  C --> F["_is_valid_doc_url() validation"]
  F -->|"Valid"| G["cache.ensure_page()"]
  G --> H["text_processor.parse_sections()"]
```

Sources: [strands-mcp/src/strands_mcp_server/server.py:1-183](), [strands-mcp/pyproject.toml:31-32]()

---

## 2. Documentation Indexer & TF-IDF Ranking

The underlying search index is implemented by `IndexSearch` in `strands_mcp_server.utils.indexer` [strands-mcp/src/strands_mcp_server/utils/indexer.py:41-70](). 

### Key Classes and Data Structures
- **`Doc` Dataclass**: Represents an indexed document containing `uri`, `display_title`, `content`, and `index_title` [strands-mcp/src/strands_mcp_server/utils/indexer.py:17-32]().
- **Inverted Index (`IndexSearch`)**: Manages `doc_frequency`, `doc_indices` (token-to-document postings), and `uri_to_idx` mappings [strands-mcp/src/strands_mcp_server/utils/indexer.py:71-79]().
- **Thread Safety**: All state mutations (`add`, `update_content`, `search`) are protected by a reentrant `threading.Lock()` to ensure atomic updates when background prefetch threads run concurrently with foreground queries [strands-mcp/src/strands_mcp_server/utils/indexer.py:53-58]().
- **Content Hydration**: `update_content(uri, new_content)` dynamically recalculates token diffs, prunes stale postings, updates document frequencies (`_bump_df`), and re-indexes the document without disrupting active reads [strands-mcp/src/strands_mcp_server/utils/indexer.py:125-170]().

Sources: [strands-mcp/src/strands_mcp_server/utils/indexer.py:1-170](), [strands-mcp/tests/test_indexer.py:1-146]()

---

## 3. Caching & Prefetch System

The server cache (`strands_mcp_server.utils.cache`) manages document retrieval, local persistence, and background indexing tasks.

### Prefetch Behavior
- **`STRANDS_MCP_PREFETCH_ALL`**: When set to a truthy value (`1`, `true`, `yes`), the server initiates a background prefetch daemon at startup that fetches and indexes all catalog pages [strands-mcp/README.md:60-60](). This allows body-term search queries to match immediately without waiting for on-demand hydration [strands-mcp/README.md:60-60]().
- Prefetching operates on a best-effort, eventually consistent basis, ensuring the server remains responsive during startup [strands-mcp/README.md:60-60]().

Sources: [strands-mcp/README.md:58-61]()

---

## 4. The MCP Router Tool (`mcp_router`)

Vended in the Python SDK (`strands.vended_tools.mcp_router`), the `mcp_router` tool allows an agent to interact with multiple external MCP servers dynamically during tool execution [strands-py/src/strands/vended_tools/mcp_router/types.py:5-14]().

### Supported Commands
- **`connect`**: Establishes a session with a permitted server based on an allowed server configuration list [strands-py/tests/strands/vended_tools/test_mcp_router.py:104-118]().
- **`list_connections`**: Returns all currently active connection IDs [strands-py/src/strands/vended_tools/mcp_router/types.py:5-14]().
- **`list_tools`**: Queries tools exposed by a connected server instance [strands-py/src/strands/vended_tools/mcp_router/types.py:5-14]().
- **`call_tool`**: Invokes a specific tool on a connected server [strands-py/src/strands/vended_tools/mcp_router/types.py:5-14]().
- **`disconnect`**: Closes an active server connection [strands-py/src/strands/vended_tools/mcp_router/types.py:5-14]().

```mermaid
graph TD
  A["Agent Execution Loop"] -->|"mcp_router(command='connect', server_name='...')"| B["make_mcp_router() handler"]
  B --> C["Allowlist & Schema Validation"]
  C -->|"Passed"| D["MCPClient.load_servers()"]
  D --> E["ClientSession Initialization"]
  A -->|"mcp_router(command='call_tool', connection_id='...')"| F["Active Session Lookup"]
  F --> G["Session.call_tool() Execution"]
```

Sources: [strands-py/src/strands/vended_tools/mcp_router/types.py:1-15](), [strands-py/tests/strands/vended_tools/test_mcp_router.py:88-171]()

---

## 5. Packaging, CI & Pyproject Configuration

The `strands-mcp` package is built using Hatch and managed via standard packaging specifications [strands-mcp/pyproject.toml:34-36]().

### Configuration Details
- **Dependencies**: Requires Python `>=3.10`, `mcp>=1.1.3,<2.0.0`, and `pydantic>=2.0.0` [strands-mcp/pyproject.toml:6-29]().
- **CI Pipelines**: The `.github/workflows/mcp-pr-and-push.yml` workflow triggers test, linting (Ruff), and package build jobs on pull requests and pushes affecting `strands-mcp/**` paths [-.github/workflows/mcp-pr-and-push.yml:1-26]().
- **Development Environment**: Configured via Hatch environments supporting static analysis, formatting checks (`ruff format --check`), and pytest suites [strands-mcp/pyproject.toml:67-104]().

Sources: [strands-mcp/pyproject.toml:1-130](), [-.github/workflows/mcp-pr-and-push.yml:1-26]()

---

# Page: Multi-Agent Orchestration

# Multi-Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/multiagent/__init__.py](strands-py/src/strands/multiagent/__init__.py)
- [strands-py/src/strands/multiagent/_snapshot.py](strands-py/src/strands/multiagent/_snapshot.py)
- [strands-py/src/strands/multiagent/base.py](strands-py/src/strands/multiagent/base.py)
- [strands-py/src/strands/multiagent/graph.py](strands-py/src/strands/multiagent/graph.py)
- [strands-py/src/strands/multiagent/swarm.py](strands-py/src/strands/multiagent/swarm.py)
- [strands-py/src/strands/session/__init__.py](strands-py/src/strands/session/__init__.py)
- [strands-py/src/strands/session/snapshot_session_manager.py](strands-py/src/strands/session/snapshot_session_manager.py)
- [strands-py/src/strands/types/_snapshot.py](strands-py/src/strands/types/_snapshot.py)
- [strands-py/tests/strands/agent/hooks/test_hook_registry.py](strands-py/tests/strands/agent/hooks/test_hook_registry.py)
- [strands-py/tests/strands/agent/test_snapshot.py](strands-py/tests/strands/agent/test_snapshot.py)
- [strands-py/tests/strands/multiagent/test_base.py](strands-py/tests/strands/multiagent/test_base.py)
- [strands-py/tests/strands/multiagent/test_graph.py](strands-py/tests/strands/multiagent/test_graph.py)
- [strands-py/tests/strands/multiagent/test_swarm.py](strands-py/tests/strands/multiagent/test_swarm.py)
- [strands-py/tests/strands/plugins/test_multiagent_plugin.py](strands-py/tests/strands/plugins/test_multiagent_plugin.py)
- [strands-py/tests/strands/session/test_snapshot_session_manager.py](strands-py/tests/strands/session/test_snapshot_session_manager.py)
- [strands-py/tests_integ/test_multiagent_graph.py](strands-py/tests_integ/test_multiagent_graph.py)
- [strands-py/tests_integ/test_multiagent_swarm.py](strands-py/tests_integ/test_multiagent_swarm.py)
- [strands-ts/src/__tests__/queue.test.ts](strands-ts/src/__tests__/queue.test.ts)
- [strands-ts/src/agent/__tests__/snapshot.test.ts](strands-ts/src/agent/__tests__/snapshot.test.ts)
- [strands-ts/src/agent/snapshot.ts](strands-ts/src/agent/snapshot.ts)
- [strands-ts/src/multiagent/__tests__/graph.test.ts](strands-ts/src/multiagent/__tests__/graph.test.ts)
- [strands-ts/src/multiagent/__tests__/nodes.test.ts](strands-ts/src/multiagent/__tests__/nodes.test.ts)
- [strands-ts/src/multiagent/graph.ts](strands-ts/src/multiagent/graph.ts)
- [strands-ts/src/multiagent/nodes.ts](strands-ts/src/multiagent/nodes.ts)
- [strands-ts/src/queue.ts](strands-ts/src/queue.ts)

</details>



The Strands Agents SDK provides first-class support for multi-agent systems, allowing developers to compose individual agents into complex collaborative workflows. As a parent overview page, this document outlines the core multi-agent patterns supported by the SDK: **Graph** (dependency-based), **Swarm** (LLM-driven handoffs), and **Agent-to-Agent (A2A)** (service-oriented communication). 

For deep technical details, implementations, and usage examples, refer to the child pages:
* TypeScript Multi-Agent: Graph & Swarm ([TypeScript Multi-Agent: Graph & Swarm](#5.1))
* Python Multi-Agent: Graph & Swarm ([Python Multi-Agent: Graph & Swarm](#5.2))
* Agent-to-Agent (A2A) Protocol ([Agent-to-Agent (A2A) Protocol](#5.3))

---

## Orchestration Patterns

The SDK abstracts multi-agent logic into a common architecture shared across both languages: `MultiAgentBase` in Python [strands-py/src/strands/multiagent/base.py:1-9]() and `MultiAgent` in TypeScript [strands-ts/src/multiagent/graph.ts:139-142](). These orchestrators manage execution lifecycles, state propagation, and telemetry across multiple participating agents or nested sub-orchestrators.

### Graph (Dependency-Based)
The Graph pattern organizes agents and sub-orchestrators as nodes in a directed graph [strands-py/src/strands/multiagent/graph.py:1-15](). Execution follows deterministic dependency resolution where downstream nodes run only once their prerequisites are met [strands-ts/src/multiagent/graph.ts:108-112]().
* **TypeScript Implementation**: Uses the `Graph` class with declarative options [strands-ts/src/multiagent/graph.ts:88-103](), supporting concurrency limits via `maxConcurrency` [strands-ts/src/multiagent/graph.ts:58-61]() and individual node timeouts [strands-ts/src/multiagent/graph.ts:81-83]().
* **Python Implementation**: Uses `GraphBuilder` and `Graph` [strands-py/src/strands/multiagent/graph.py:1-15](), supporting cyclic execution loops and output propagation along edges [strands-py/src/strands/multiagent/graph.py:10-15]().

For details, see [TypeScript Multi-Agent: Graph & Swarm](#5.1) and [Python Multi-Agent: Graph & Swarm](#5.2).

### Swarm (Autonomous Collaboration)
The Swarm pattern coordinates a self-organizing team of agents sharing a common working memory and context [strands-py/src/strands/multiagent/swarm.py:1-14](). Agents interact and coordinate autonomously without rigid pre-defined paths.
* **TypeScript Implementation**: Manages handoffs and shared state through dedicated swarm orchestrators [strands-ts/src/multiagent/graph.ts:27-28]().
* **Python Implementation**: Implements the `Swarm` class [strands-py/src/strands/multiagent/swarm.py:1-14]() with shared context management and user interrupts triggered via hooks [strands-py/src/strands/multiagent/swarm.py:12-14]().

For details, see [TypeScript Multi-Agent: Graph & Swarm](#5.1) and [Python Multi-Agent: Graph & Swarm](#5.2).

### Agent-to-Agent (A2A) Protocol
A2A defines a service-oriented communication protocol enabling agents to discover and invoke other agents as remote services over HTTP [strands-py/src/strands/multiagent/__init__.py:1-10]().

For details, see [Agent-to-Agent (A2A) Protocol](#5.3).

> Sources: [strands-py/src/strands/multiagent/base.py:1-9](), [strands-py/src/strands/multiagent/graph.py:1-15](), [strands-py/src/strands/multiagent/swarm.py:1-14](), [strands-ts/src/multiagent/graph.ts:88-103](), [strands-ts/src/multiagent/graph.ts:139-142]()

---

## Core Concepts & Code Entities

The following diagram bridges the conceptual orchestration space to specific classes and interfaces found in the codebase.

### Orchestration Entity Map
```mermaid
graph TD
    subgraph "Orchestration Space"
        Orchestrator["Multi-Agent Orchestrator"]
        NodeEntity["Node"]
        EdgeEntity["Edge/Dependency"]
    end

    subgraph "TypeScript (strands-ts)"
        TS_MultiAgent["MultiAgent"]
        TS_Node["Node"]
        TS_AgentNode["AgentNode"]
        TS_MultiAgentNode["MultiAgentNode"]
        TS_Graph["Graph"]
        TS_Swarm["Swarm"]
    end

    subgraph "Python (strands-py)"
        PY_Base["MultiAgentBase"]
        PY_Graph["Graph"]
        PY_Swarm["Swarm"]
        PY_GraphNode["GraphNode"]
        PY_SwarmNode["SwarmNode"]
    end

    Orchestrator --> TS_MultiAgent
    Orchestrator --> PY_Base
    NodeEntity --> TS_Node
    NodeEntity --> PY_GraphNode
    NodeEntity --> PY_SwarmNode
    TS_Node --> TS_AgentNode
    TS_Node --> TS_MultiAgentNode
    TS_MultiAgent --> TS_Graph
    TS_MultiAgent --> TS_Swarm
    PY_Base --> PY_Graph
    PY_Base --> PY_Swarm
```
> Sources: [strands-ts/src/multiagent/nodes.ts:67-68](), [strands-ts/src/multiagent/nodes.ts:170-171](), [strands-ts/src/multiagent/graph.ts:139-142](), [strands-py/src/strands/multiagent/base.py:9-14](), [strands-py/src/strands/multiagent/graph.py:1-15](), [strands-py/src/strands/multiagent/swarm.py:74-80]()

---

## Execution State and Results

Multi-agent execution tracks states and aggregates usage metrics (tokens, latency) across participating nodes.

| Feature | TypeScript Entity | Python Entity |
| :--- | :--- | :--- |
| **Global State** | `MultiAgentState` [strands-ts/src/multiagent/state.ts:106]() | `GraphState` [strands-py/src/strands/multiagent/graph.py:116](), `SwarmState` [strands-py/src/strands/multiagent/swarm.py:178]() |
| **Node Result** | `NodeResult` [strands-ts/src/multiagent/state.ts:39]() | `NodeResult` [strands-py/src/strands/multiagent/base.py:44-50]() |
| **Final Result** | `MultiAgentResult` [strands-ts/src/multiagent/state.ts:182]() | `MultiAgentResult` [strands-py/src/strands/multiagent/base.py:143-153]() |
| **Status Codes** | `Status` [strands-ts/src/multiagent/state.ts:14]() | `Status` [strands-py/src/strands/multiagent/base.py:26-42]() |

### Multi-Agent Data Flow
This sequence diagram illustrates how `MultiAgentInput` flows through an orchestrator to individual node executors.

```mermaid
sequenceDiagram
    participant U as User/Caller
    participant O as Graph/Swarm
    participant N as Node (AgentNode/MultiAgentNode)
    participant A as Underlying Agent

    U->>O: invoke_async(task)
    O->>O: Initialize State
    loop Execution Steps
        O->>N: stream(input, state)
        N->>N: Snapshot Agent State
        N->>A: invoke_async/stream_async
        A-->>N: AgentResult
        N->>N: Restore Agent State
        N-->>O: NodeResult
    end
    O-->>U: MultiAgentResult
```
> Sources: [strands-ts/src/multiagent/nodes.ts:92-153](), [strands-py/src/strands/multiagent/graph.py:116-158](), [strands-py/src/strands/multiagent/base.py:44-153]()

---

## Key Features

* **Nested Orchestration**: A `Graph` can contain another `Graph` or a `Swarm` as a node, supporting complex hierarchical agent networks [strands-py/src/strands/multiagent/graph.py:10-15]().
* **State Persistence**: Sessions and graph execution states can be serialized and restored using versioned snapshot managers [strands-py/src/strands/session/snapshot_session_manager.py:1-19]().
* **Interrupt Handling**: Orchestrators capture `INTERRUPTED` states to support human-in-the-loop oversight, allowing execution to pause and resume seamlessly [strands-py/src/strands/multiagent/graph.py:40-53]().

> Sources: [strands-py/src/strands/multiagent/graph.py:10-53](), [strands-py/src/strands/session/snapshot_session_manager.py:1-19]()

---

## Child Pages

* [TypeScript Multi-Agent: Graph & Swarm](#5.1)
* [Python Multi-Agent: Graph & Swarm](#5.2)
* [Agent-to-Agent (A2A) Protocol](#5.3)

---

# Page: TypeScript Multi-Agent: Graph & Swarm

# TypeScript Multi-Agent: Graph & Swarm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-ts/src/__tests__/queue.test.ts](strands-ts/src/__tests__/queue.test.ts)
- [strands-ts/src/agent/__tests__/snapshot.test.ts](strands-ts/src/agent/__tests__/snapshot.test.ts)
- [strands-ts/src/agent/snapshot.ts](strands-ts/src/agent/snapshot.ts)
- [strands-ts/src/multiagent/__tests__/graph.test.ts](strands-ts/src/multiagent/__tests__/graph.test.ts)
- [strands-ts/src/multiagent/__tests__/interrupts.test.ts](strands-ts/src/multiagent/__tests__/interrupts.test.ts)
- [strands-ts/src/multiagent/__tests__/nodes.test.ts](strands-ts/src/multiagent/__tests__/nodes.test.ts)
- [strands-ts/src/multiagent/__tests__/plugins.test.ts](strands-ts/src/multiagent/__tests__/plugins.test.ts)
- [strands-ts/src/multiagent/__tests__/swarm.test.ts](strands-ts/src/multiagent/__tests__/swarm.test.ts)
- [strands-ts/src/multiagent/graph.ts](strands-ts/src/multiagent/graph.ts)
- [strands-ts/src/multiagent/nodes.ts](strands-ts/src/multiagent/nodes.ts)
- [strands-ts/src/multiagent/plugins.ts](strands-ts/src/multiagent/plugins.ts)
- [strands-ts/src/multiagent/swarm.ts](strands-ts/src/multiagent/swarm.ts)
- [strands-ts/src/plugins/__tests__/registry.test.ts](strands-ts/src/plugins/__tests__/registry.test.ts)
- [strands-ts/src/plugins/registry.ts](strands-ts/src/plugins/registry.ts)
- [strands-ts/src/queue.ts](strands-ts/src/queue.ts)

</details>



The TypeScript SDK provides a comprehensive multi-agent orchestration subsystem, anchored by two primary patterns: **Graph** for deterministic, dependency-directed workflows, and **Swarm** for dynamic, LLM-driven agent handoffs [strands-ts/src/multiagent/graph.ts:139-141](), [strands-ts/src/multiagent/swarm.ts:133-136](). Both leverage a unified node abstraction ensuring state isolation, structured event streaming, and cooperative timeout and interrupt handling [strands-ts/src/multiagent/nodes.ts:67-68]().

---

## Core Abstractions: Nodes and State

Multi-agent orchestrators operate over a collection of `Node` instances [strands-ts/src/multiagent/nodes.ts:67-68](). This design allows hierarchies where orchestrators contain other orchestrators (e.g., a `Swarm` wrapped inside a `MultiAgentNode` within a `Graph`) [strands-ts/src/multiagent/graph.ts:54-58]().

### Node Hierarchy
*   **`Node`**: Abstract base implementing the template method pattern via `stream()` to manage duration recording, error normalization, and status tracking [strands-ts/src/multiagent/nodes.ts:67-96]().
*   **`AgentNode`**: Wraps any `InvokableAgent`, managing execution isolation, per-node timeouts via `AbortSignal`, and optional context preservation [strands-ts/src/multiagent/nodes.ts:173-196]().
*   **`MultiAgentNode`**: Wraps child orchestrators (`Graph` or `Swarm`) to enable nested multi-agent workflows [strands-ts/src/multiagent/nodes.ts:285-287]().

### State Isolation & Context Preservation
The `MultiAgentState` container maintains execution status, duration, errors, and intermediate items for every node [strands-ts/src/multiagent/state.ts](). By default, `AgentNode` isolates state by taking a snapshot of the agent's messages and application state prior to execution and restoring them afterward [strands-ts/src/multiagent/nodes.ts:189-191](). 

Setting `preserveContext: true` on an `AgentNodeOptions` configuration allows an agent to accumulate messages and application state across multiple visits in cyclic workflows [strands-ts/src/multiagent/nodes.ts:183-191]().

### Diagram: Node Execution Flow & State Binding

Title: Node Execution Lifecycle
```mermaid
sequenceDiagram
    participant O as "Graph"
    participant N as "AgentNode"
    participant S as "MultiAgentState"
    participant A as "Agent"

    O->>N: "stream(input, state, options)"
    N->>S: "node(id).status = EXECUTING"
    N->>N: "dropStaleInterruptedResult(id, nodeState, state)"
    
    alt "preserveContext is false"
        N->>A: "snapshotState()"
    end

    N->>N: "handle(input, state, options)"
    N->>A: "stream(input)"
    A-->>N: "AgentStreamEvent"
    N-->>O: "NodeStreamUpdateEvent"

    alt "execution successful"
        N->>S: "node(id).status = COMPLETED"
    else "execution failed"
        N->>S: "node(id).status = FAILED"
    end

    alt "preserveContext is false"
        N->>A: "restoreState()"
    end
    
    N->>O: "NodeResultEvent"
```
Sources: [strands-ts/src/multiagent/nodes.ts:92-153](), [strands-ts/src/multiagent/nodes.ts:183-191]()

---

## Graph Orchestrator

The `Graph` class implements directed graph execution where nodes run when their incoming dependencies are met [strands-ts/src/multiagent/graph.ts:108-112]().

### Configuration & Topology Rules
*   **AND Semantics**: A node executes only when all incoming edge dependencies are satisfied, contrasting with OR semantics found in other SDK runtimes [strands-ts/src/multiagent/graph.ts:108-110]().
*   **Concurrency Control**: Parallel executions are bounded by `maxConcurrency` (defaulting to `Infinity`) [strands-ts/src/multiagent/graph.ts:58-60]().
*   **Cyclic Protection**: Execution steps are limited by `maxSteps` to prevent infinite loops [strands-ts/src/multiagent/graph.ts:61-62]().
*   **Timeouts**: Global graph ceiling (`timeout`) and per-node bounds (`nodeTimeout`) are enforced cooperatively via `AbortSignal` [strands-ts/src/multiagent/graph.ts:71-82]().

| Property | Description | Default |
| :--- | :--- | :--- |
| `nodes` | Array of `NodeDefinition` (agents, orchestrators, or nodes) | Required [strands-ts/src/multiagent/graph.ts:92-92]() |
| `edges` | Array of `EdgeDefinition` specifying source and target nodes | Required [strands-ts/src/multiagent/graph.ts:94-94]() |
| `maxConcurrency` | Maximum parallel node executions | `Infinity` [strands-ts/src/multiagent/graph.ts:60-60]() |
| `maxSteps` | Total execution step ceiling | `Infinity` [strands-ts/src/multiagent/graph.ts:62-62]() |
| `timeout` | Wall-clock ceiling for entire graph run (ms) | `Infinity` [strands-ts/src/multiagent/graph.ts:71-71]() |

Sources: [strands-ts/src/multiagent/graph.ts:58-128](), [strands-ts/src/multiagent/graph.ts:139-148]()

---

## Swarm Orchestrator

The `Swarm` orchestrator manages sequential multi-agent execution driven by structured output handoffs rather than static graph edges [strands-ts/src/multiagent/swarm.ts:105-112]().

### Structured Handoff Mechanism
1.  **Zod Schema Enforcement**: Agents in a `Swarm` receive a structured output schema containing `agentId`, `message`, and optional `context` [strands-ts/src/multiagent/swarm.ts:74-81]().
2.  **Routing Decision**: If an agent returns an `agentId`, the swarm shifts control to the designated agent node using `message` as input [strands-ts/src/multiagent/swarm.ts:104-107]().
3.  **Terminal Response**: If `agentId` is omitted, execution terminates and `message` becomes the final result [strands-ts/src/multiagent/swarm.ts:74-78]().
4.  **Repetitive Handoff Guardrails**: Loops can be detected and caught using `repetitiveHandoffDetectionWindow` and `repetitiveHandoffMinUniqueAgents` [strands-ts/src/multiagent/swarm.ts:48-51]().

### Diagram: Swarm Execution and Handoff Loop

Title: Swarm Handoff Data Flow
```mermaid
graph TD
    Start["Swarm.invoke"] --> Init["MultiAgentInitializedEvent"]
    Init --> Exec["AgentNode.stream"]
    Exec --> ModelCall["Agent Model Inference"]
    ModelCall --> SchemaVal["strands_structured_output Validation"]
    SchemaVal --> Decision{"Has agentId?"}
    
    Decision -- "Yes" --> Handoff["MultiAgentHandoffEvent"]
    Handoff --> Exec
    
    Decision -- "No" --> Terminal["Completion Result"]
    Terminal --> End["MultiAgentResultEvent"]
```
Sources: [strands-ts/src/multiagent/swarm.ts:74-81](), [strands-ts/src/multiagent/swarm.ts:104-107]()

---

## Interrupt Handling and Resumption

Both `Graph` and `Swarm` support human-in-the-loop interventions through the SDK's `InterruptError` architecture [strands-ts/src/multiagent/graph.ts:14-14](), [strands-ts/src/multiagent/swarm.ts:13-13]().

### Resumption Lifecycle
1.  **Interruption Trigger**: A tool invocation or hook raises an `InterruptError` [strands-ts/src/multiagent/graph.ts:14-14]().
2.  **State Capture**: The `Node.stream()` catch block records `Status.INTERRUPTED` and stores the active snapshot within `nodeState.interruptedSnapshot` [strands-ts/src/multiagent/nodes.ts:113-142]().
3.  **Persistence**: The orchestrator exits, enabling state serialization via `SessionManager` [strands-ts/src/multiagent/graph.ts:97-98](), [strands-ts/src/multiagent/swarm.ts:96-97]().
4.  **Resumption Call**: Upon subsequent invocation with `InterruptResponseContent` answers, `dropStaleInterruptedResult()` discards the stale interrupted status, allowing re-entry with resolved inputs [strands-ts/src/multiagent/nodes.ts:99-100]().

Sources: [strands-ts/src/multiagent/nodes.ts:92-153](), [strands-ts/src/multiagent/__tests__/interrupts.test.ts:62-115]()

---

## Task Queue & Concurrency Infrastructure

Graph concurrency management relies on an internal asynchronous queue abstraction (`Queue`) that coordinates execution workers while providing back-pressure and cancellation support [strands-ts/src/queue.ts:23-30]().

*   **Producers & Consumers**: Workers push events or state updates via `push()` or block on producers using `send()` which waits for consumer acknowledgment (`QueueEntry.ack`) [strands-ts/src/queue.ts:32-54]().
*   **Disposal**: Calling `dispose()` clears pending entries and resolves lingering back-pressure promises safely [strands-ts/src/queue.ts:77-82]().

Sources: [strands-ts/src/queue.ts:23-90](), [strands-ts/src/__tests__/queue.test.ts:1-144]()

---

# Page: Python Multi-Agent: Graph & Swarm

# Python Multi-Agent: Graph & Swarm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/multiagent/__init__.py](strands-py/src/strands/multiagent/__init__.py)
- [strands-py/src/strands/multiagent/_snapshot.py](strands-py/src/strands/multiagent/_snapshot.py)
- [strands-py/src/strands/multiagent/base.py](strands-py/src/strands/multiagent/base.py)
- [strands-py/src/strands/multiagent/graph.py](strands-py/src/strands/multiagent/graph.py)
- [strands-py/src/strands/multiagent/swarm.py](strands-py/src/strands/multiagent/swarm.py)
- [strands-py/src/strands/session/__init__.py](strands-py/src/strands/session/__init__.py)
- [strands-py/src/strands/session/snapshot_session_manager.py](strands-py/src/strands/session/snapshot_session_manager.py)
- [strands-py/src/strands/types/_snapshot.py](strands-py/src/strands/types/_snapshot.py)
- [strands-py/tests/strands/agent/hooks/test_hook_registry.py](strands-py/tests/strands/agent/hooks/test_hook_registry.py)
- [strands-py/tests/strands/agent/test_snapshot.py](strands-py/tests/strands/agent/test_snapshot.py)
- [strands-py/tests/strands/multiagent/test_base.py](strands-py/tests/strands/multiagent/test_base.py)
- [strands-py/tests/strands/multiagent/test_graph.py](strands-py/tests/strands/multiagent/test_graph.py)
- [strands-py/tests/strands/multiagent/test_swarm.py](strands-py/tests/strands/multiagent/test_swarm.py)
- [strands-py/tests/strands/plugins/test_multiagent_plugin.py](strands-py/tests/strands/plugins/test_multiagent_plugin.py)
- [strands-py/tests/strands/session/test_snapshot_session_manager.py](strands-py/tests/strands/session/test_snapshot_session_manager.py)
- [strands-py/tests_integ/test_multiagent_graph.py](strands-py/tests_integ/test_multiagent_graph.py)
- [strands-py/tests_integ/test_multiagent_swarm.py](strands-py/tests_integ/test_multiagent_swarm.py)

</details>



The Python SDK provides two primary orchestration patterns for multi-agent systems: **Graph** (dependency-based parallel execution) and **Swarm** (LLM-driven autonomous handoffs). Both patterns inherit from `MultiAgentBase` and integrate with the SDK's session persistence, telemetry, and interrupt systems.

## Purpose and Scope
This page covers the implementation details of Python multi-agent orchestration, focusing on `GraphBuilder`/`Graph`, `Swarm`, `MultiAgentBase`, snapshot-based session persistence for multi-agent state via `SnapshotSessionManager`, and interrupt/resume flows.

Sources: [strands-py/src/strands/multiagent/base.py:1-20](), [strands-py/src/strands/multiagent/graph.py:1-15](), [strands-py/src/strands/multiagent/swarm.py:1-15]()

---

## Multi-Agent Architecture

The orchestration layer is built on a unified foundation defined in `MultiAgentBase`, allowing nesting (e.g., a `Swarm` or another `Graph` acting as a node inside a `Graph`) and shared execution state.

### Core Entities

| Entity | Role | Source |
| :--- | :--- | :--- |
| `MultiAgentBase` | Abstract base class providing `invoke_async` and `stream_async` interfaces. | [strands-py/src/strands/multiagent/base.py:1-15]() |
| `Status` | Enum tracking node/orchestrator state (`PENDING`, `EXECUTING`, `COMPLETED`, `FAILED`, `INTERRUPTED`). | [strands-py/src/strands/multiagent/base.py:26-42]() |
| `NodeResult` | Container for a single node's output, metrics, and any generated interrupts. | [strands-py/src/strands/multiagent/base.py:44-60]() |
| `MultiAgentResult` | Aggregated result of an orchestration run, including total token usage and execution order. | [strands-py/src/strands/multiagent/base.py:143-153]() |

### Data Flow: Orchestrator to Code Space
This diagram illustrates how a high-level multi-agent request flows through the Python implementation.

```mermaid
graph TD
    User["MultiAgentInput"] --> Orchestrator["MultiAgentBase"]
    Orchestrator --> Registry["HookRegistry"]
    Orchestrator --> Loop["asyncio Loop"]

    subgraph "Execution Loop"
        Loop --> BeforeNode["BeforeNodeCallEvent"]
        BeforeNode --> Executor["Agent.invoke_async"]
        Executor --> AfterNode["AfterNodeCallEvent"]
        AfterNode --> State["MultiAgentResult"]
    end

    State --> Persist["SnapshotSessionManager"]
    State --> Result["MultiAgentResult"]
```
Sources: [strands-py/src/strands/multiagent/base.py:1-20](), [strands-py/src/strands/multiagent/graph.py:31-52]()

---

## Graph Orchestrator

The `Graph` implementation allows for deterministic execution of agents based on a directed graph structure. It supports parallel execution of independent nodes, conditional edges, and cyclic loops.

### GraphBuilder and Configuration
Graphs are constructed using the `GraphBuilder` class, which manages node registration and edge definitions.

*   **Parallel Execution**: Nodes whose dependencies are met are executed concurrently using `asyncio.gather`.
*   **Edge Conditions**: Edges can have a `condition` (a legacy callable taking `GraphState` or an `EdgeConditionWithContext` accepting `invocation_state`) to determine if the transition should occur.
*   **Cyclic Support**: Nodes can be revisited in loops, resetting executor state as needed.

Sources: [strands-py/src/strands/multiagent/graph.py:74-113](), [strands-py/src/strands/multiagent/graph.py:116-158]()

---

## Swarm Orchestrator

The `Swarm` implementation represents a team of agents that autonomously coordinate via handoffs. Unlike the Graph, the execution path in a Swarm is determined dynamically by the agents themselves through tool calls.

### Key Components
*   `SharedContext`: A JSON-serializable dictionary shared across all agents in the swarm, validating keys and types.
*   `SwarmNode`: Wraps an `Agent` instance, preserving initial state for resets and managing execution context during handoffs.

Sources: [strands-py/src/strands/multiagent/swarm.py:75-127](), [strands-py/src/strands/multiagent/swarm.py:129-175]()

### Swarm Logic Space
This diagram maps the Swarm conceptual handoff to the Python class methods, bridging natural language intent to code entities.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Handoff["UserQueryOrIntent"]
    end

    subgraph "CodeEntitySpace"
        Tool["transfer_to_agent_tool"]
        SwarmInst["Swarm.invoke_async"]
        Loop["SwarmNode.reset_executor_state"]
        Event["MultiAgentHandoffEvent"]
    end

    Handoff --> Tool
    Tool --> SwarmInst
    SwarmInst --> Loop
    Loop --> Event
```
Sources: [strands-py/src/strands/multiagent/swarm.py:16-59](), [strands-py/src/strands/multiagent/swarm.py:110-127]()

---

## Session Persistence, Snapshots & Interrupts

Multi-agent state management is handled via `SnapshotSessionManager`, allowing complex orchestrations to be paused, persisted as versioned `Snapshot` objects, and resumed.

### Snapshot State Persistence
Multi-agent runs (Graphs and Swarms) persist their latest state in storage under a namespaced multi-agent scope key (`scopes/multiAgent/<orchestrator_id>/snapshots/snapshot_latest.json`).

```mermaid
graph TD
    OrchestratorRun["Graph or Swarm Run"] --> Checkpoint["SnapshotSessionManager"]
    Checkpoint --> Resolve["_resolve_storage"]
    Resolve --> Store["Storage Backend"]
    Store --> Blob["Snapshot JSON Blob"]
```
Sources: [strands-py/src/strands/session/snapshot_session_manager.py:84-158](), [strands-py/src/strands/types/_snapshot.py:41-78]()

### Interrupt and Resume Flow
1.  **State Capture**: When an interrupt occurs during node execution, the orchestrator captures the current state, including node results and interrupt definitions.
2.  **Persistence**: `SnapshotSessionManager` serializes the multi-agent state to the storage backend.
3.  **Resumption**: Upon resume, the orchestrator loads the snapshot, identifies interrupted nodes, and restarts execution from the preserved state.

Sources: [strands-py/src/strands/session/snapshot_session_manager.py:98-132](), [strands-py/src/strands/multiagent/graph.py:40-53]()

---

## Agent-to-Agent (A2A) Integration

The Python SDK includes server and executor implementations to expose agents as network-accessible services using the A2A protocol.

*   `A2AServer`: FastAPI application hosting agents for remote invocation and streaming.
*   `StrandsA2AExecutor`: Adapts a Strands `Agent` or multi-agent orchestrator to execute A2A protocol requests and map results to A2A events.

Sources: [strands-py/src/strands/multiagent/a2a/__init__.py:1-10]()

---

# Page: Agent-to-Agent (A2A) Protocol

# Agent-to-Agent (A2A) Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/multiagent/a2a/__init__.py](strands-py/src/strands/multiagent/a2a/__init__.py)
- [strands-py/src/strands/multiagent/a2a/executor.py](strands-py/src/strands/multiagent/a2a/executor.py)
- [strands-py/src/strands/multiagent/a2a/server.py](strands-py/src/strands/multiagent/a2a/server.py)
- [strands-py/tests/strands/multiagent/a2a/conftest.py](strands-py/tests/strands/multiagent/a2a/conftest.py)
- [strands-py/tests/strands/multiagent/a2a/test_executor.py](strands-py/tests/strands/multiagent/a2a/test_executor.py)
- [strands-py/tests/strands/multiagent/a2a/test_server.py](strands-py/tests/strands/multiagent/a2a/test_server.py)
- [strands-ts/src/a2a/__tests__/async-lock.test.ts](strands-ts/src/a2a/__tests__/async-lock.test.ts)
- [strands-ts/src/a2a/__tests__/executor.test.ts](strands-ts/src/a2a/__tests__/executor.test.ts)
- [strands-ts/src/a2a/__tests__/server.test.ts](strands-ts/src/a2a/__tests__/server.test.ts)
- [strands-ts/src/a2a/async-lock.ts](strands-ts/src/a2a/async-lock.ts)
- [strands-ts/src/a2a/executor.ts](strands-ts/src/a2a/executor.ts)
- [strands-ts/src/a2a/index.ts](strands-ts/src/a2a/index.ts)
- [strands-ts/src/a2a/server.ts](strands-ts/src/a2a/server.ts)

</details>



The Agent-to-Agent (A2A) Protocol provides a standardized communication layer allowing Strands agents (`strands.agent.agent.Agent` in Python and `Agent` in TypeScript) to expose themselves as discoverable services over HTTP/JSON-RPC and consume other agents or tools. This page details the executor and server implementations in both SDKs (`strands-py`, `strands-ts`), async locking mechanisms, event streaming over HTTP, and session/context isolation.

## Overview and Implementation

The A2A protocol implementation bridges standalone Strands agents into networked services. It consists of server-side adapters wrapping an `Agent` instance and execution handlers translating A2A requests into agent execution loops.

### Key Components

| Component | Language | Role / File Location |
| :--- | :--- | :--- |
| `A2AServer` | Python | Wraps a Python `Agent` using FastAPI/Starlette to provide an A2A-compliant endpoint [`strands-py/src/strands/multiagent/a2a/server.py:29-142`](). |
| `A2AServer` / `A2AExpressServer` | TypeScript | Server wrappers managing `AgentCard` and request handlers [`strands-ts/src/a2a/server.ts:76-124`](). |
| `StrandsA2AExecutor` | Python | Bridge translating A2A requests into Strands agent execution cycles [`strands-py/src/strands/multiagent/a2a/executor.py:109-166`](). |
| `A2AExecutor` | TypeScript | Bridge translating A2A JSON-RPC requests into TypeScript agent streams [`strands-ts/src/a2a/executor.ts:98-151`](). |
| `AsyncLock` | TypeScript | Minimal async mutex serializing access to shared agent state [`strands-ts/src/a2a/async-lock.ts:7-39`](). |

### System Architecture: Code Entity Space
The following diagram illustrates how the A2A server and executor components bridge the Strands SDK logic to transport layers in both languages.

Title: A2A Server and Executor Architecture
```mermaid
graph TD
    subgraph "Python_Namespace"
        SA_PY["strands.agent.agent.Agent"]
        EX_PY["strands.multiagent.a2a.executor.StrandsA2AExecutor"]
        SRV_PY["strands.multiagent.a2a.server.A2AServer"]
    end

    subgraph "TypeScript_Namespace"
        SA_TS["src/agent/agent.Agent"]
        EX_TS["src/a2a/executor.A2AExecutor"]
        SRV_TS["src/a2a/server.ts:A2AServer"]
        LK_TS["src/a2a/async-lock.ts:AsyncLock"]
    end

    subgraph "Transport_Layer"
        FAST["a2a.server.apps.A2AFastAPIApplication"]
        EXPR["Express Middleware"]
    end

    SRV_PY --> EX_PY
    EX_PY --> SA_PY
    SRV_PY --> FAST
    SRV_TS --> EX_TS
    EX_TS --> SA_TS
    EX_TS --> LK_TS
```
Sources: `strands-py/src/strands/multiagent/a2a/server.py:29-142`(), `strands-ts/src/a2a/server.ts:76-124`(), `strands-py/src/strands/multiagent/a2a/executor.py:109-166`(), `strands-ts/src/a2a/executor.ts:98-151`(), `strands-ts/src/a2a/async-lock.ts:7-39`()

---

## Python A2A Implementation

The Python implementation adapts `strands.agent.agent.Agent` into an A2A-compatible service using `uvicorn`, `FastAPI`, and the upstream `a2a` package.

### A2AServer and Factory Mode
The `A2AServer` class supports two isolation modes:
- **`agent_factory` (Recommended)**: A callable `(context_id) -> Agent` invoked once per A2A context to build a dedicated agent instance [strands-py/src/strands/multiagent/a2a/server.py:55-61](). Each context runs concurrently under its own lock, preventing cross-talk and supporting context-scoped `SessionManager` instances. At startup, the factory is invoked once with a placeholder context id (`__agent_card__`) solely to derive agent card metadata [strands-py/src/strands/multiagent/a2a/server.py:25-26](), [strands-py/src/strands/multiagent/a2a/server.py:59-61]().
- **`agent` (Deprecated)**: Reuses a single agent instance across all contexts, swapping conversation states via snapshots under an internal lock [strands-py/src/strands/multiagent/a2a/executor.py:109-151]().

### StrandsA2AExecutor
`StrandsA2AExecutor` inherits from `AgentExecutor` and manages the task lifecycle:
- **Context Tracking**: Maintains an `OrderedDict` of `_ContextEntry` items (agent + `asyncio.Lock`), evicting the least-recently-used context when `max_contexts` (default: 1000) is exceeded [strands-py/src/strands/multiagent/a2a/executor.py:102-129]().
- **Streaming & Content Conversion**: Converts incoming A2A `Part` objects (`TextPart`, `FilePart`, `DataPart`) into Strands `ContentBlock` objects [strands-py/src/strands/multiagent/a2a/executor.py:300-360](). Streamed chunks are translated into A2A `artifact-update` events [strands-py/src/strands/multiagent/a2a/executor.py:93-98]().
- **Interrupt Handling**: Detects whether an incoming prompt is an interrupt response via `_is_interrupt_resume()` using `INTERRUPT_RESPONSE_KEY`, passing `InterruptResponseContent` back to resume parked agent tasks [strands-py/src/strands/multiagent/a2a/executor.py:61-78]().

Sources: `strands-py/src/strands/multiagent/a2a/server.py:25-142`(), `strands-py/src/strands/multiagent/a2a/executor.py:59-166`()

---

## TypeScript A2A Implementation

The TypeScript SDK provides A2A capabilities via `@strands-agents/sdk/a2a`, integrating with `@a2a-js/sdk`.

### A2AExecutor and AsyncLock
- **Snapshot Management**: Requires an agent supporting `takeSnapshot` and `loadSnapshot` methods (`SnapshotAgent`), capturing and restoring session state per context in single-agent mode [strands-ts/src/a2a/executor.ts:46-64]().
- **AsyncLock**: Uses a FIFO `AsyncLock` implementation (`src/a2a/async-lock.ts`) to serialize critical sections when sharing an agent instance or managing concurrent context access [strands-ts/src/a2a/async-lock.ts:7-39]().
- **Streaming Mapping**: Maps `ModelStreamUpdateEvent` and `ContentBlockEvent` instances into A2A `TaskArtifactUpdateEvent` payloads with proper `append` and `lastChunk` markers [strands-ts/src/a2a/executor.ts:14-15](), [strands-ts/src/a2a/__tests__/executor.test.ts:68-111]().

Sources: `strands-ts/src/a2a/executor.ts:46-151`(), `strands-ts/src/a2a/async-lock.ts:7-39`(), `strands-ts/src/a2a/__tests__/executor.test.ts:68-111`()

---

## Execution and Data Flow

The following sequence illustrates how an A2A request flows from an external client through the request handler, executor, and agent loop in both SDKs.

Title: A2A Execution Flow
```mermaid
sequenceDiagram
    participant CLIENT as "A2A Client"
    participant REQ as "DefaultRequestHandler"
    participant EXEC as "StrandsA2AExecutor / A2AExecutor"
    participant AGENT as "Agent (Python/TS)"

    CLIENT->>REQ: POST /tasks (JSON-RPC)
    REQ->>EXEC: execute(requestContext, eventBus)
    Note over EXEC: Lookup/create context entry & acquire lock
    EXEC->>AGENT: stream() or invoke_async()
    AGENT-->>EXEC: ContentBlock / Stream Delta
    EXEC-->>REQ: publish(artifact-update / status-update)
    REQ-->>CLIENT: SSE / JSON-RPC Response
```
Sources: `strands-py/src/strands/multiagent/a2a/executor.py:109-166`(), `strands-ts/src/a2a/executor.ts:98-151`(), `strands-py/src/strands/multiagent/a2a/server.py:127-138`(), `strands-ts/src/a2a/server.ts:110-116`()

---

## Protocol Configuration

Both implementations provide configuration options for server identity, resource caps, and capabilities:
- **`maxContexts`**: Bounds memory usage by evicting the least-recently-used A2A context when exceeding the limit (default: `1000`) [strands-py/src/strands/multiagent/a2a/executor.py:129](), [strands-ts/src/a2a/executor.ts:24]().
- **`httpUrl`**: Overrides the generated public base URL in the `AgentCard`, enabling correct path prefix handling behind load balancers or API gateways [strands-py/src/strands/multiagent/a2a/server.py:105-110](), [strands-ts/src/a2a/server.ts:90]().
- **`skills`**: Allows explicit definition or automatic inference of agent skills from registered tools (`tool_registry`) [strands-py/src/strands/multiagent/a2a/server.py:123-139](), [strands-ts/src/a2a/server.ts:92-106]().

Sources: `strands-py/src/strands/multiagent/a2a/server.py:32-139`(), `strands-ts/src/a2a/server.ts:25-116`(), `strands-py/src/strands/multiagent/a2a/executor.py:129`(), `strands-ts/src/a2a/executor.ts:24`()

---

# Page: Interventions & Human-in-the-Loop

# Interventions & Human-in-the-Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/interventions/__init__.py](strands-py/src/strands/interventions/__init__.py)
- [strands-py/src/strands/interventions/actions.py](strands-py/src/strands/interventions/actions.py)
- [strands-py/src/strands/interventions/handler.py](strands-py/src/strands/interventions/handler.py)
- [strands-py/src/strands/interventions/registry.py](strands-py/src/strands/interventions/registry.py)
- [strands-py/tests/strands/interventions/__init__.py](strands-py/tests/strands/interventions/__init__.py)
- [strands-py/tests/strands/interventions/test_actions.py](strands-py/tests/strands/interventions/test_actions.py)
- [strands-py/tests/strands/interventions/test_registry.py](strands-py/tests/strands/interventions/test_registry.py)
- [strands-ts/src/interventions/__tests__/handler.test.ts](strands-ts/src/interventions/__tests__/handler.test.ts)
- [strands-ts/src/interventions/__tests__/registry.test.ts](strands-ts/src/interventions/__tests__/registry.test.ts)
- [strands-ts/src/interventions/actions.ts](strands-ts/src/interventions/actions.ts)
- [strands-ts/src/interventions/handler.ts](strands-ts/src/interventions/handler.ts)
- [strands-ts/src/interventions/index.ts](strands-ts/src/interventions/index.ts)
- [strands-ts/src/interventions/registry.ts](strands-ts/src/interventions/registry.ts)
- [strands-ts/src/types/lifecycle-observer.ts](strands-ts/src/types/lifecycle-observer.ts)
- [strands-ts/src/vended-interventions/steering/__tests__/handler.test.ts](strands-ts/src/vended-interventions/steering/__tests__/handler.test.ts)
- [strands-ts/src/vended-interventions/steering/__tests__/llm.test.ts](strands-ts/src/vended-interventions/steering/__tests__/llm.test.ts)
- [strands-ts/src/vended-interventions/steering/__tests__/tool-ledger.test.ts](strands-ts/src/vended-interventions/steering/__tests__/tool-ledger.test.ts)
- [strands-ts/src/vended-interventions/steering/handlers/handler.ts](strands-ts/src/vended-interventions/steering/handlers/handler.ts)

</details>



The intervention system provides a composable control layer for agents, offering a typed action model for policy enforcement, guardrails, authorization, and steering. Unlike raw hooks that mutate event objects directly, intervention handlers return explicit decisions—such as `Proceed`, `Deny`, or `Confirm`—that the framework applies with well-defined semantics like automatic short-circuiting and feedback accumulation [strands-py/src/strands/interventions/registry.py:1-6]().

### System Architecture

The intervention system bridges the "Natural Language Space" of model intent and guidance with the "Code Entity Space" of the agent's execution loop. The `InterventionRegistry` acts as the central dispatcher, translating high-level actions into low-level hook callbacks using specific execution orders like `HookOrder.INTERVENTION_INPUT` and `HookOrder.INTERVENTION_OUTPUT` [strands-ts/src/interventions/registry.ts:50-76](), [strands-py/src/strands/interventions/registry.py:65-95]().

**Diagram: Intervention Lifecycle and Space Mapping**

```mermaid
graph TD
    subgraph "Natural LanguageSpace"
        G[""Guide the model to use a professional tone""]
        C[""Ask the human for permission""]
        D[""Deny access to production database""]
    end

    subgraph "CodeEntitySpace"
        IH[""InterventionHandler""]
        IR[""InterventionRegistry""]
        ACT[""InterventionAction (Proceed, Deny, Guide, Confirm, Transform)""]
        HOOK[""HookRegistry (INTERVENTION_INPUT / INTERVENTION_OUTPUT)""]
    end

    G --> IH
    C --> IH
    D --> IH
    IH -->|returns| ACT
    ACT --> IR
    IR -->|registers| HOOK
```
Sources: [strands-ts/src/interventions/handler.ts:1-67](), [strands-py/src/strands/interventions/handler.py:43-68](), [strands-py/src/strands/interventions/registry.py:65-95]()

---

### Intervention Framework

The framework is built around the `InterventionHandler` base class, which defines primary lifecycle moments where logic can be injected [strands-py/src/strands/interventions/handler.py:81-107](). Handlers evaluate in registration order, supporting short-circuiting on `Deny` and `OnError` policies (`throw`, `proceed`, or `deny`) to govern behavior if a handler crashes [strands-py/src/strands/interventions/handler.py:32-40](), [strands-py/src/strands/interventions/registry.py:113-115]().

For deep technical details on `InterventionHandler` hooks, the `InterventionRegistry` dispatch lifecycle, intervention actions (`Proceed`, `Deny`, `Guide`, `Confirm`, `Transform`), `OnError` policies, and `LifecycleObserver`, see [Intervention Framework](#6.1).

Sources: [strands-py/src/strands/interventions/handler.py:32-107](), [strands-py/src/strands/interventions/registry.py:65-115](), [strands-ts/src/interventions/handler.ts:19-67]()

---

### HITL & Steering Interventions

Human-in-the-Loop (HITL) interventions gate agent execution behind human approval using the `Confirm` action and the SDK's interrupt/resume mechanism [strands-py/src/strands/interventions/registry.py:131-141](). Steering interventions provide contextual guidance via `LLMSteeringHandler`, utilizing tool ledgers and steering contexts to keep agents aligned with their goals [site/src/content/docs/user-guide/concepts/agents/interventions/steering.mdx:13-13]().

For details on the vended HITL classifier, confirm/resume flows, LLM steering handlers, and tool ledgers, see [HITL & Steering Interventions](#6.2).

Sources: [strands-py/src/strands/interventions/registry.py:131-141](), [strands-ts/src/interventions/registry.ts:100-136](), [site/src/content/docs/user-guide/concepts/agents/interventions/human-in-the-loop.mdx:13-30]()

---

### Cedar Policy Intervention

The Cedar policy intervention integrates Cedar authorization into the agent harness. It provides automatic schema generation from tool definitions, evaluates fine-grained authorization policies over tool calls and arguments, and is validated through comprehensive integration tests.

For details on schema generation, policy evaluation, and test suites, see [Cedar Policy Intervention](#6.3).

Sources: [strands-py/src/strands/interventions/handler.py:43-68](), [strands-ts/src/interventions/handler.ts:22-41]()

---

# Page: Intervention Framework

# Intervention Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/interventions/__init__.py](strands-py/src/strands/interventions/__init__.py)
- [strands-py/src/strands/interventions/actions.py](strands-py/src/strands/interventions/actions.py)
- [strands-py/src/strands/interventions/handler.py](strands-py/src/strands/interventions/handler.py)
- [strands-py/src/strands/interventions/registry.py](strands-py/src/strands/interventions/registry.py)
- [strands-py/tests/strands/interventions/__init__.py](strands-py/tests/strands/interventions/__init__.py)
- [strands-py/tests/strands/interventions/test_actions.py](strands-py/tests/strands/interventions/test_actions.py)
- [strands-py/tests/strands/interventions/test_registry.py](strands-py/tests/strands/interventions/test_registry.py)
- [strands-ts/src/interventions/__tests__/handler.test.ts](strands-ts/src/interventions/__tests__/handler.test.ts)
- [strands-ts/src/interventions/__tests__/registry.test.ts](strands-ts/src/interventions/__tests__/registry.test.ts)
- [strands-ts/src/interventions/actions.ts](strands-ts/src/interventions/actions.ts)
- [strands-ts/src/interventions/handler.ts](strands-ts/src/interventions/handler.ts)
- [strands-ts/src/interventions/index.ts](strands-ts/src/interventions/index.ts)
- [strands-ts/src/interventions/registry.ts](strands-ts/src/interventions/registry.ts)
- [strands-ts/src/types/lifecycle-observer.ts](strands-ts/src/types/lifecycle-observer.ts)
- [strands-ts/src/vended-interventions/steering/__tests__/handler.test.ts](strands-ts/src/vended-interventions/steering/__tests__/handler.test.ts)
- [strands-ts/src/vended-interventions/steering/__tests__/llm.test.ts](strands-ts/src/vended-interventions/steering/__tests__/llm.test.ts)
- [strands-ts/src/vended-interventions/steering/__tests__/tool-ledger.test.ts](strands-ts/src/vended-interventions/steering/__tests__/tool-ledger.test.ts)
- [strands-ts/src/vended-interventions/steering/handlers/handler.ts](strands-ts/src/vended-interventions/steering/handlers/handler.ts)

</details>



The Intervention Framework provides a structured mechanism for policy enforcement, safety guardrails, and human-in-the-loop (HITL) oversight within the Strands SDK (`strands-py` and `strands-ts`). It intercepts agent execution at key lifecycle events to inspect, modify, or block actions using a composable set of typed actions [site/src/content/docs/user-guide/concepts/agents/interventions/index.mdx:1-19](), [strands-py/src/strands/interventions/__init__.py:1-6]().

Sources: [site/src/content/docs/user-guide/concepts/agents/interventions/index.mdx:1-19](), [strands-py/src/strands/interventions/__init__.py:1-6]()

---

## Overview

The framework centers on two primary components: `InterventionHandler` and `InterventionRegistry`. It bridges the low-level `HookRegistry` event system with high-level control intents (`Proceed`, `Deny`, `Guide`, `Confirm`, `Transform`) [strands-ts/src/interventions/registry.ts:22-29](), [strands-py/src/strands/interventions/registry.py:1-6]().

| Entity | Role / Responsibility | Code Reference |
| :--- | :--- | :--- |
| `InterventionHandler` | Abstract base class defining hook overrides for lifecycle interception. | `[strands-py/src/strands/interventions/handler.py:43-68]()`, `[strands-ts/src/interventions/handler.ts:42-67]()` |
| `InterventionRegistry` | Validates handler names, registers callbacks, and executes dispatch/short-circuiting logic. | `[strands-py/src/strands/interventions/registry.py:28-53]()`, `[strands-ts/src/interventions/registry.ts:30-43]()` |
| `InterventionAction` | Union of typed decisions returned by handlers (`proceed`, `deny`, `guide`, `confirm`, `transform`). | `[strands-py/src/strands/interventions/actions.py:117-137]()`, `[strands-ts/src/interventions/actions.ts:152-152]()` |

Sources: [strands-py/src/strands/interventions/handler.py:43-68](), [strands-py/src/strands/interventions/registry.py:28-53](), [strands-py/src/strands/interventions/actions.py:117-137](), [strands-ts/src/interventions/handler.ts:42-67](), [strands-ts/src/interventions/registry.ts:30-43](), [strands-ts/src/interventions/actions.ts:152-152]()

---

## Intervention Actions & Compatibility Matrix

Handlers communicate their evaluation results by returning an `InterventionAction`. The behavior of each action depends upon the lifecycle event being intercepted.

| Action | `before_invocation` | `before_tool_call` | `before_model_call` | `after_tool_call` | `after_model_call` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Proceed** | No-op | No-op | No-op | No-op | No-op |
| **Deny** | Sets `event.cancel` | Sets `event.cancel_tool` / `event.cancel` | Sets `event.cancel` | — | — |
| **Guide** | Sets `event.cancel` | Sets `event.cancel_tool` / `event.cancel` | Injects user message | — | Injects message + retry |
| **Confirm** | — | Triggers Interrupt | — | — | — |
| **Transform** | Mutates event | Mutates event | Mutates event | Mutates event | Mutates event |

Sources: [strands-py/src/strands/interventions/actions.py:117-137](), [strands-ts/src/interventions/actions.ts:135-152]()

### Detailed Action Semantics

*   **`Proceed`**: Allows execution to continue without modification [strands-py/src/strands/interventions/actions.py:45-53](), [strands-ts/src/interventions/actions.ts:38-38]().
*   **`Deny`**: Immediately blocks execution and sets cancellation reasons visible to the model [strands-py/src/strands/interventions/actions.py:57-61](), [strands-ts/src/interventions/actions.ts:56-56]().
*   **`Guide`**: Provides feedback to steer agent behavior. On model call events, guidance is injected directly into `agent.messages` [strands-py/src/strands/interventions/actions.py:65-85](), [strands-ts/src/interventions/actions.ts:78-78]().
*   **`Confirm`**: Intercepts `before_tool_call` to require human approval. Supports stateless interrupt-and-resume workflows or preemptive response evaluation using `default_evaluate` [strands-py/src/strands/interventions/actions.py:89-102](), [strands-ts/src/interventions/actions.ts:101-107]().
*   **`Transform`**: Mutates event properties in-place via an `apply(event)` callable [strands-py/src/strands/interventions/actions.py:105-115](), [strands-ts/src/interventions/actions.ts:131-131]().

Sources: [strands-py/src/strands/interventions/actions.py:45-115](), [strands-ts/src/interventions/actions.ts:38-131]()

---

## InterventionHandler & Error Policies (`OnError`)

Subclasses of `InterventionHandler` override lifecycle methods (`before_invocation`, `before_tool_call`, `after_tool_call`, `before_model_call`, `after_model_call`) [strands-py/src/strands/interventions/handler.py:43-107](), [strands-ts/src/interventions/handler.ts:42-67]().

### Error Handling Policies (`OnError`)
When an intervention handler throws an exception during evaluation, the `onError` property determines the behavior [strands-py/src/strands/interventions/handler.py:32-40](), [strands-ts/src/interventions/handler.ts:13-19]():
*   `'throw'`: Rethrows the error (default, fail-closed security posture).
*   `'proceed'`: Logs the warning and continues execution as if `Proceed` was returned (fail-open behavior).
*   `'deny'`: Logs the warning and treats the failure as a `Deny` action (fail-closed fallback).

Sources: [strands-py/src/strands/interventions/handler.py:32-40](), [strands-ts/src/interventions/handler.ts:13-19]()

---

## InterventionRegistry Dispatch Lifecycle

The `InterventionRegistry` inspects handler overrides at initialization and binds callbacks to the `HookRegistry` using specific order priorities (`HookOrder.INTERVENTION_INPUT` and `HookOrder.INTERVENTION_OUTPUT`) [strands-py/src/strands/interventions/registry.py:35-96](), [strands-ts/src/interventions/registry.ts:33-76]().

### Diagram: Dispatch Flow & Action Evaluation

```mermaid
sequenceDiagram
    participant Agent as Agent
    participant Registry as InterventionRegistry
    participant Handler1 as InterventionHandler
    participant Handler2 as InterventionHandler

    Agent->>Registry: "_on_before_tool_call(BeforeToolCallEvent)"
    Registry->>Handler1: "before_tool_call(event)"
    Handler1-->>Registry: "Proceed()"
    Registry->>Handler2: "before_tool_call(event)"
    Handler2-->>Registry: "Confirm(prompt='Approve?')"
    Note over Registry: "event.interrupt(handler_name, reason)"
    Registry-->>Agent: "InterruptError / Pause Execution"
```

Sources: [strands-py/src/strands/interventions/registry.py:97-152](), [strands-ts/src/interventions/registry.ts:99-136]()

### Short-Circuiting and Accumulation Rules
*   **Short-Circuit**: Returning `Deny` or a failed `Confirm` sets cancellation markers and immediately halts dispatch to subsequent handlers in the registry chain [strands-py/src/strands/interventions/registry.py:113-141](), [strands-ts/src/interventions/registry.ts:81-120]().
*   **Accumulation**: `Guide` actions accumulate feedback across handlers before application [strands-py/src/strands/interventions/registry.py:1-6](), [strands-ts/src/interventions/registry.ts:22-29]().

Sources: [strands-py/src/strands/interventions/registry.py:113-141](), [strands-ts/src/interventions/registry.ts:22-29], [strands-ts/src/interventions/registry.ts:81-120]()

---

## LifecycleObserver Pattern

Interventions or auxiliary providers frequently need to observe agent state across cycles without strictly returning decision actions. The `LifecycleObserver` contract enables self-registration onto agents [strands-ts/src/types/lifecycle-observer.ts:10-19]().

### Diagram: LifecycleObserver & Handler Integration

```mermaid
classDiagram
    class Agent {
        +addHook(event, callback)
        +messages: Message[]
    }
    class LifecycleObserver {
        <<interface>>
        +name: string
        +observeAgent(agent: Agent)
    }
    class InterventionHandler {
        <<abstract>>
        +name: string
        +onError: OnError
        +beforeToolCall(event)
    }
    class SteeringHandler {
        -contextProviders: SteeringContextProvider[]
        +getSteeringContext()
    }
    class ToolLedgerProvider {
        +observeAgent(agent: Agent)
    }

    InterventionHandler <|-- SteeringHandler
    LifecycleObserver <|.. SteeringHandler
    LifecycleObserver <|.. ToolLedgerProvider
    SteeringHandler "1" *-- "many" ToolLedgerProvider : uses
```

Sources: [strands-ts/src/types/lifecycle-observer.ts:10-19](), [strands-ts/src/vended-interventions/steering/handlers/handler.ts:54-84]()

---

# Page: HITL & Steering Interventions

# HITL & Steering Interventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/session/file_session_manager.py](strands-py/src/strands/session/file_session_manager.py)
- [strands-py/src/strands/vended_interventions/hitl/__init__.py](strands-py/src/strands/vended_interventions/hitl/__init__.py)
- [strands-py/src/strands/vended_interventions/hitl/classifier.py](strands-py/src/strands/vended_interventions/hitl/classifier.py)
- [strands-py/src/strands/vended_interventions/hitl/hitl.py](strands-py/src/strands/vended_interventions/hitl/hitl.py)
- [strands-py/tests/strands/session/test_file_session_manager_symlink_protection.py](strands-py/tests/strands/session/test_file_session_manager_symlink_protection.py)
- [strands-py/tests/strands/vended_interventions/__init__.py](strands-py/tests/strands/vended_interventions/__init__.py)
- [strands-py/tests/strands/vended_interventions/test_hitl.py](strands-py/tests/strands/vended_interventions/test_hitl.py)
- [strands-ts/src/interventions/__tests__/handler.test.ts](strands-ts/src/interventions/__tests__/handler.test.ts)
- [strands-ts/src/interventions/__tests__/registry.test.ts](strands-ts/src/interventions/__tests__/registry.test.ts)
- [strands-ts/src/interventions/actions.ts](strands-ts/src/interventions/actions.ts)
- [strands-ts/src/interventions/handler.ts](strands-ts/src/interventions/handler.ts)
- [strands-ts/src/interventions/index.ts](strands-ts/src/interventions/index.ts)
- [strands-ts/src/interventions/registry.ts](strands-ts/src/interventions/registry.ts)
- [strands-ts/src/types/lifecycle-observer.ts](strands-ts/src/types/lifecycle-observer.ts)
- [strands-ts/src/vended-interventions/steering/__tests__/handler.test.ts](strands-ts/src/vended-interventions/steering/__tests__/handler.test.ts)
- [strands-ts/src/vended-interventions/steering/__tests__/llm.test.ts](strands-ts/src/vended-interventions/steering/__tests__/llm.test.ts)
- [strands-ts/src/vended-interventions/steering/__tests__/tool-ledger.test.ts](strands-ts/src/vended-interventions/steering/__tests__/tool-ledger.test.ts)
- [strands-ts/src/vended-interventions/steering/handlers/handler.ts](strands-ts/src/vended-interventions/steering/handlers/handler.ts)

</details>



This page covers the Human-in-the-Loop (HITL) and Steering intervention systems. These components provide modular, context-aware guidance and oversight for agents, allowing developers to enforce business rules, maintain safety, and provide just-in-time feedback without relying on monolithic system prompts.

## 1. Overview & Intervention Framework

Interventions are modular plugins that hook into the agent lifecycle to observe or modify behavior [site/src/content/docs/user-guide/concepts/agents/interventions/index.mdx:14-15](). The base class `InterventionHandler` defines hook methods for lifecycle events (`beforeInvocation`, `beforeToolCall`, `afterToolCall`, `beforeModelCall`, `afterModelCall`), which default to returning `{ type: 'proceed' }` [strands-ts/src/interventions/handler.ts:42-67]().

The `InterventionRegistry` bridges these handlers and the underlying hook system by registering one hook callback per event type in registration order [strands-ts/src/interventions/registry.ts:30-43](). Actions returned by handlers include `proceed`, `deny`, `guide`, `confirm`, and `transform` [strands-ts/src/interventions/actions.ts:152]().

### Natural Language to Code Entity Space: Intervention Lifecycle

**Intervention Framework Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Policy["User Policy / Safety Directive"]
        ActionDecision["Intervention Decision (Proceed/Deny/Confirm)"]
    end

    subgraph "Code Entity Space"
        Handler["InterventionHandler"]
        Registry["InterventionRegistry"]
        Event["BeforeToolCallEvent / HookableEvent"]
        Action["InterventionAction"]
    end

    Policy -.->|Implemented in| Handler
    Registry -->|Dispatches to| Handler
    Handler -->|Evaluates| Event
    Handler -->|Returns| Action
    Action -.->|Resolves to| ActionDecision
```
Sources: [site/src/content/docs/user-guide/concepts/agents/interventions/index.mdx:14-15](), [strands-ts/src/interventions/handler.ts:42-67](), [strands-ts/src/interventions/registry.ts:30-43]()

---

## 2. HITL (Human-in-the-Loop) Intervention

The `HumanInTheLoop` intervention handler gates tool execution behind human approval [strands-py/src/strands/vended_interventions/hitl/hitl.py:87-88](). 

### Implementation & Modes

`HumanInTheLoop` supports three execution flows:
1. **Interrupt/Resume (Default)**: Raises an SDK interrupt before tool execution when no inline `ask` callback is supplied [strands-py/tests/strands/vended_interventions/test_hitl.py:25-43](). The caller collects a response and resumes the agent [strands-py/tests/strands/vended_interventions/test_hitl.py:45-64]().
2. **Stdio Mode**: Uses `_create_stdio_ask` to prompt via terminal `input()` safely wrapped behind a `threading.Lock` and offloaded via `asyncio.to_thread` [strands-py/src/strands/vended_interventions/hitl/hitl.py:53-84]().
3. **Custom Ask Callback**: Invokes a user-provided sync or async `AskCallback` function [strands-py/src/strands/vended_interventions/hitl/hitl.py:25-37,114-118]().

### Trust Mode & Risk Classification

When `enable_trust=True`, responses matching trust criteria (e.g., `"t"` or `"trust"`) record the tool in `agent.state` under `hitl:trusted_tools`, bypassing subsequent prompts during the session [strands-py/src/strands/vended_interventions/hitl/hitl.py:21-22,148-153]().

Additionally, an LLM-based risk classifier can be injected via `classifier=True` or an `LLMClassifierConfig` [strands-py/src/strands/vended_interventions/hitl/hitl.py:127-147]() to automatically evaluate risk parameters utilizing an inner agent and structured output schema `_RiskDecision` [strands-py/src/strands/vended_interventions/hitl/classifier.py:88-134]().

### Natural Language to Code Entity Space: HITL Risk Classifier

**HITL Classifier Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        RiskPrompt["Risk Evaluation Criteria & System Prompt"]
        DecisionReason["Risk Decision & Brief Reason (<10 words)"]
    end

    subgraph "Code Entity Space"
        HITL["HumanInTheLoop"]
        ClassifierFn["_create_llm_risk_classifier"]
        InnerAgent["Agent (Inner LLM)"]
        Schema["_RiskDecision (Pydantic Model)"]
    end

    RiskPrompt -.->|Configured in| ClassifierFn
    HITL -->|Invokes| ClassifierFn
    ClassifierFn -->|Spins up| InnerAgent
    InnerAgent -->|Validates output via| Schema
    Schema -.->|Returns| DecisionReason
```
Sources: [strands-py/src/strands/vended_interventions/hitl/hitl.py:124-147](), [strands-py/src/strands/vended_interventions/hitl/classifier.py:46-93]()

Sources: [strands-py/src/strands/vended_interventions/hitl/hitl.py:53-157](), [strands-py/tests/strands/vended_interventions/test_hitl.py:24-84](), [strands-py/src/strands/vended_interventions/hitl/classifier.py:20-134]()

---

## 3. Steering Interventions & Tool Ledger

Steering provides just-in-time feedback and policy guidance by evaluating proposed actions against rules or secondary LLMs [site/src/content/docs/user-guide/concepts/agents/interventions/steering.mdx:26-27]().

### Steering Architecture & Ledger

Steering handlers capture tool call histories, timing, and errors via ledger providers to populate steering contexts [site/src/content/docs/user-guide/concepts/agents/interventions/steering.mdx:47-48](). 

- **Before Tool Call**: Validates tool arguments and execution timing, allowing actions to `proceed`, `guide`, or `confirm` [site/src/content/docs/user-guide/concepts/agents/interventions/steering.mdx:53-55]().
- **After Model Call**: Validates model responses before final delivery to the caller [site/src/content/docs/user-guide/concepts/agents/interventions/steering.mdx:73-75]().

Sources: [site/src/content/docs/user-guide/concepts/agents/interventions/steering.mdx:26-75]()

---

# Page: Cedar Policy Intervention

# Cedar Policy Intervention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/tools/loader.py](strands-py/src/strands/tools/loader.py)
- [strands-py/src/strands/tools/registry.py](strands-py/src/strands/tools/registry.py)
- [strands-py/src/strands/tools/tools.py](strands-py/src/strands/tools/tools.py)
- [strands-py/src/strands/vended_interventions/cedar/__init__.py](strands-py/src/strands/vended_interventions/cedar/__init__.py)
- [strands-py/tests/strands/tools/test_registry.py](strands-py/tests/strands/tools/test_registry.py)
- [strands-py/tests/strands/tools/test_tools.py](strands-py/tests/strands/tools/test_tools.py)
- [strands-py/tests/strands/vended_interventions/cedar/test_cedar_authorization.py](strands-py/tests/strands/vended_interventions/cedar/test_cedar_authorization.py)
- [strands-py/tests/strands/vended_interventions/cedar/test_cedar_integration.py](strands-py/tests/strands/vended_interventions/cedar/test_cedar_integration.py)
- [strands-py/tests/strands/vended_interventions/cedar/test_schema_generator.py](strands-py/tests/strands/vended_interventions/cedar/test_schema_generator.py)
- [strands-ts/src/interventions/__tests__/handler.test.ts](strands-ts/src/interventions/__tests__/handler.test.ts)
- [strands-ts/src/interventions/__tests__/registry.test.ts](strands-ts/src/interventions/__tests__/registry.test.ts)
- [strands-ts/src/interventions/actions.ts](strands-ts/src/interventions/actions.ts)
- [strands-ts/src/interventions/handler.ts](strands-ts/src/interventions/handler.ts)
- [strands-ts/src/interventions/index.ts](strands-ts/src/interventions/index.ts)
- [strands-ts/src/interventions/registry.ts](strands-ts/src/interventions/registry.ts)
- [strands-ts/src/types/lifecycle-observer.ts](strands-ts/src/types/lifecycle-observer.ts)
- [strands-ts/src/vended-interventions/steering/__tests__/handler.test.ts](strands-ts/src/vended-interventions/steering/__tests__/handler.test.ts)
- [strands-ts/src/vended-interventions/steering/__tests__/llm.test.ts](strands-ts/src/vended-interventions/steering/__tests__/llm.test.ts)
- [strands-ts/src/vended-interventions/steering/__tests__/tool-ledger.test.ts](strands-ts/src/vended-interventions/steering/__tests__/tool-ledger.test.ts)
- [strands-ts/src/vended-interventions/steering/handlers/handler.ts](strands-ts/src/vended-interventions/steering/handlers/handler.ts)

</details>



## Purpose and Scope
This page details the Cedar Policy Intervention system within the `harness-sdk` monorepo (`strands-py`). The Cedar authorization subsystem provides fine-grained, identity-aware access control over agent tool invocations using AWS Cedar policies and `cedarpy`. It encompasses dynamic schema generator utilities, policy evaluation over tool execution flows, and comprehensive integration testing.

Sources:
- `strands-py/src/strands/vended_interventions/cedar/__init__.py:1-35`()

---

## Architecture and Core Components
The Cedar intervention hooks into the agent's tool execution lifecycle via the intervention framework (`InterventionRegistry`, `InterventionHandler`), intercepting `BeforeToolCallEvent` instances to evaluate permissions against a compiled Cedar policy set and schema context.

```mermaid
graph TD
    subgraph "Natural Language Space"
      AgentToolInvocation["Agent Tool Invocation"] --> CedarAuthCheck["Cedar Authorization Check"]
      CedarAuthCheck --> PolicyDecision["Policy Permit / Deny Decision"]
    end
    subgraph "Code Entity Space"
      BeforeToolCallEvent["BeforeToolCallEvent"] --> CedarAuth["CedarAuthorization.before_tool_call"]
      CedarAuth --> CedarPyEval["cedarpy.evaluate"]
    end
    AgentToolInvocation -.-> BeforeToolCallEvent
    CedarAuthCheck -.-> CedarAuth
    PolicyDecision -.-> CedarPyEval
```
*(Diagram 1: Bridging Natural Language Authorization to Code Entities)*

Sources:
- `strands-py/src/strands/vended_interventions/cedar/__init__.py:21-34`()
- `strands-py/src/strands/vended_interventions/cedar/cedar_authorization.py:1-169`()

---

## Schema Generator
The schema generator adapter (`generate_cedar_schema`) bridges agent tool specifications to Cedar JSON schemas using `cedar_mcp_schema_generator`. It accepts a list of tool definitions, converts input parameters into structured Cedar entity types and actions, and strips unwanted namespace prefixes.

```mermaid
graph TD
    subgraph "Natural Language Space"
      ToolParams["Tool Parameter Definitions"] --> SchemaGen["Cedar Schema Generator"]
      SchemaGen --> TypedSchema["Typed Cedar Entity Schema"]
    end
    subgraph "Code Entity Space"
      ToolSpec["ToolSpec / ToolDefinition"] --> GenCedarSchema["generate_cedar_schema"]
      GenCedarSchema --> CedarMCPGen["cedar_mcp_schema_generator.generate_schema_or_raise"]
    end
    ToolParams -.-> ToolSpec
    SchemaGen -.-> GenCedarSchema
    TypedSchema -.-> CedarMCPGen
```
*(Diagram 2: Tool Specification to Cedar Schema Pipeline)*

Sources:
- `strands-py/src/strands/vended_interventions/cedar/_schema_generator.py:1-75`()
- `strands-py/tests/strands/vended_interventions/cedar/test_schema_generator.py:1-75`()

---

## Policy Evaluation over Tool Calls (`CedarAuthorization`)
The `CedarAuthorization` handler subclass implements `before_tool_call` to enforce policies dynamically. It extracts principal identities (either static or resolved via a `principal_resolver` callback), builds evaluation context including session call counts, validates against injection attacks (such as unescaped quotes in tool names or principal IDs), and invokes `cedarpy`.

### Key Class Methods & Data Flow
- `__init__(policies, principal, principal_resolver)`: Initializes policy sets and validates principal parameter exclusivity.
- `before_tool_call(event)`: Intercepts `BeforeToolCallEvent`, resolves principal attributes, checks session call counts, and evaluates Cedar rules.
- `reset_call_counts()`: Resets session metrics used in rate-limiting rule conditions.

Sources:
- `strands-py/src/strands/vended_interventions/cedar/cedar_authorization.py:1-169`()
- `strands-py/tests/strands/vended_interventions/cedar/test_cedar_authorization.py:1-169`()

---

## Integration and Security Validation
Integration tests validate complete workflows, including permit and deny outcomes, static versus dynamic principal resolution, override semantics (`forbid` taking precedence over `permit`), rate limiting via `context.session.call_count`, and input sanitization against quote injection.

Sources:
- `strands-py/tests/strands/vended_interventions/cedar/test_cedar_authorization.py:39-169`()
- `strands-py/tests/strands/vended_interventions/cedar/test_cedar_integration.py:1-50`()

---

# Page: Vended Tools & Plugins

# Vended Tools & Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/vended_tools/__init__.py](strands-py/src/strands/vended_tools/__init__.py)
- [strands-py/src/strands/vended_tools/mcp_router/__init__.py](strands-py/src/strands/vended_tools/mcp_router/__init__.py)
- [strands-py/src/strands/vended_tools/mcp_router/mcp_router.py](strands-py/src/strands/vended_tools/mcp_router/mcp_router.py)
- [strands-py/src/strands/vended_tools/mcp_router/types.py](strands-py/src/strands/vended_tools/mcp_router/types.py)
- [strands-py/tests/strands/vended_tools/test_mcp_router.py](strands-py/tests/strands/vended_tools/test_mcp_router.py)
- [strands-ts/src/vended-tools/handoff-to-user/README.md](strands-ts/src/vended-tools/handoff-to-user/README.md)
- [strands-ts/src/vended-tools/handoff-to-user/__tests__/handoff-to-user.test.ts](strands-ts/src/vended-tools/handoff-to-user/__tests__/handoff-to-user.test.ts)
- [strands-ts/src/vended-tools/handoff-to-user/handoff-to-user.ts](strands-ts/src/vended-tools/handoff-to-user/handoff-to-user.ts)
- [strands-ts/src/vended-tools/handoff-to-user/index.ts](strands-ts/src/vended-tools/handoff-to-user/index.ts)
- [strands-ts/src/vended-tools/handoff-to-user/types.ts](strands-ts/src/vended-tools/handoff-to-user/types.ts)
- [strands-ts/src/vended-tools/index.ts](strands-ts/src/vended-tools/index.ts)

</details>



The Strands Agents SDK bundles a collection of pre-built tools and plugins that enable common agent functionalities out-of-the-box (`strands-py`, `strands-ts`). These vended components reduce development overhead by providing tried and tested implementations for interacting with the system environment, executing shell commands, fetching web pages, routing MCP requests, and extending agent behavior through plugins.

This page provides a high-level overview of the vended tools and plugins included in the SDK and points to dedicated child pages for in-depth documentation on each.

- For detailed configuration, sandbox constraints, and tool APIs, see [Vended Tools (shell, bash, file-editor, notebook, web-fetch, handoff-to-user)](#7.1).
- For plugin interfaces, registries, and built-in plugins like `context-offloader`, `goal`, and `skills`, see [Vended Plugins (context-offloader, goal, skills, context-injector)](#7.2).

---

## 1. Vended Tools Overview

Vended tools expose functional capabilities allowing agents to interact directly with their external environment. These include file system manipulation, shell and bash command execution, HTTP requests, bounded sleeping, interactive note-taking, user handoffs, and runtime MCP routing.

```
+---------------------------------------------------------------------------------+
|                                 Vended Tools                                    |
+---------------------+-------------------+-------------------+-------------------+
| System & Execution  | File & Data       | Network & Web     | Flow & Control    |
| - shell / bash      | - file-editor     | - http-request    | - sleep           |
|                     | - notebook        | - web-fetch       | - handoff-to-user |
|                     |                   | - mcp_router      |                   |
+---------------------+-------------------+-------------------+-------------------+
```

They are accessible in TypeScript from `@strands-agents/sdk/vended-tools` and in Python under the `strands.vended_tools` module [strands-py/src/strands/vended_tools/__init__.py:1-36](), [strands-ts/src/vended-tools/index.ts:1-30](). Specialized sandbox-aware variants route execution through isolated containers or remote shells to ensure security.

For details, see [Vended Tools (shell, bash, file-editor, notebook, web-fetch, handoff-to-user)](#7.1).

Sources:
- [strands-py/src/strands/vended_tools/__init__.py:1-50]()
- [strands-ts/src/vended-tools/index.ts:1-30]()

---

## 2. Vended Plugins Overview

Plugins in the Strands SDK extend the agent's functionality by hooking into various lifecycle events, allowing behavior augmentation in response to model calls, tool executions, and state transitions.

Key built-in plugins include:
- **Context-Offloader**: Manages large tool outputs by offloading oversized results to external storage backends (in-memory, file, S3) and replacing them with concise previews and references.
- **Goal**: Implements autonomous goal-oriented iteration by validating agent responses against natural language objectives using an LLM judge.
- **Skills**: Facilitates the composition of specialized skill sets as modular plugin bundles loaded from the filesystem or remote URLs.
- **Context-Injector**: Dynamically injects supplementary context into conversation turns.

For comprehensive architecture, lifecycle integration patterns, and plugin interfaces, see [Vended Plugins (context-offloader, goal, skills, context-injector)](#7.2).

Sources:
- [strands-py/src/strands/vended_plugins/context_offloader/plugin.py:1-100]()

---

## 3. Vended Entity Mapping Diagrams

The following diagrams bridge natural language agent requirements to concrete code entities represented by vended tools and plugins in the SDK.

### Natural Language to Code Entities: Tools & Plugins

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Run a shell command or script"]
        NL2["Edit files on disk"]
        NL3["Pause agent and ask human user"]
        NL4["Track and evaluate agent objectives"]
    end

    subgraph "Code Entity Space (SDK)"
        direction LR
        Tool_Shell["shell (Tool / strands-py/src/strands/vended_tools/shell.py)"]
        Tool_FileEditor["file_editor (Tool / strands-py/src/strands/vended_tools/file_editor.py)"]
        Tool_Handoff["handoff_to_user (Tool / strands-ts/src/vended-tools/handoff-to-user/handoff-to-user.ts)"]
        Plugin_GoalLoop["GoalLoop Plugin (Plugin / strands-py/src/strands/vended_plugins/goal/)"]
    end

    NL1 --> Tool_Shell
    NL2 --> Tool_FileEditor
    NL3 --> Tool_Handoff
    NL4 --> Plugin_GoalLoop
```
Sources:
- [strands-py/src/strands/vended_tools/__init__.py:42-48]()
- [strands-ts/src/vended-tools/handoff-to-user/handoff-to-user.ts:38-52]()

### Agent Tool Execution with Sandbox Isolation

```mermaid
flowchart LR
    AgentLoop["Agent Execution Loop"]
    Tool_Shell["shell Tool"]
    Tool_FileEditor["file_editor Tool"]

    Sandbox["Sandbox Interface"]
    DockerContainer["Docker Container"]
    RemoteSSH["Remote SSH Host"]

    AgentLoop --> Tool_Shell
    AgentLoop --> Tool_FileEditor

    Tool_Shell --> Sandbox
    Tool_FileEditor --> Sandbox

    Sandbox --> DockerContainer
    Sandbox --> RemoteSSH
```
Sources:
- [strands-py/src/strands/vended_tools/__init__.py:3-6]()

---

## Navigation to Child Pages

- For an in-depth guide and API documentation on built-in tools, see **[Vended Tools (shell, bash, file-editor, notebook, web-fetch, handoff-to-user)](#7.1)**.
- For comprehensive details on built-in plugins, see **[Vended Plugins (context-offloader, goal, skills, context-injector)](#7.2)**.

---

# Page: Vended Tools (shell, bash, file-editor, notebook, web-fetch, handoff-to-user)

# Vended Tools (shell, bash, file-editor, notebook, web-fetch, handoff-to-user)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/vended_tools/shell/shell.py](strands-py/src/strands/vended_tools/shell/shell.py)
- [strands-py/src/strands/vended_tools/shell/types.py](strands-py/src/strands/vended_tools/shell/types.py)
- [strands-py/src/strands/vended_tools/web_fetch/web_fetch.py](strands-py/src/strands/vended_tools/web_fetch/web_fetch.py)
- [strands-py/tests/strands/vended_tools/test_shell.py](strands-py/tests/strands/vended_tools/test_shell.py)
- [strands-py/tests/strands/vended_tools/test_web_fetch.py](strands-py/tests/strands/vended_tools/test_web_fetch.py)
- [strands-ts/src/__fixtures__/tool-helpers.ts](strands-ts/src/__fixtures__/tool-helpers.ts)
- [strands-ts/src/tools/__tests__/tool.test.ts](strands-ts/src/tools/__tests__/tool.test.ts)
- [strands-ts/src/tools/function-tool.ts](strands-ts/src/tools/function-tool.ts)
- [strands-ts/src/tools/tool.ts](strands-ts/src/tools/tool.ts)
- [strands-ts/src/vended-plugins/context-offloader/__tests__/plugin.test.node.ts](strands-ts/src/vended-plugins/context-offloader/__tests__/plugin.test.node.ts)
- [strands-ts/src/vended-plugins/skills/__tests__/agent-skills.test.node.ts](strands-ts/src/vended-plugins/skills/__tests__/agent-skills.test.node.ts)
- [strands-ts/src/vended-plugins/skills/agent-skills.ts](strands-ts/src/vended-plugins/skills/agent-skills.ts)
- [strands-ts/src/vended-plugins/skills/index.ts](strands-ts/src/vended-plugins/skills/index.ts)
- [strands-ts/src/vended-tools/bash/README.md](strands-ts/src/vended-tools/bash/README.md)
- [strands-ts/src/vended-tools/bash/__tests__/bash.test.node.ts](strands-ts/src/vended-tools/bash/__tests__/bash.test.node.ts)
- [strands-ts/src/vended-tools/file-editor/__tests__/file-editor.test.node.ts](strands-ts/src/vended-tools/file-editor/__tests__/file-editor.test.node.ts)
- [strands-ts/src/vended-tools/file-editor/file-editor.ts](strands-ts/src/vended-tools/file-editor/file-editor.ts)
- [strands-ts/src/vended-tools/handoff-to-user/README.md](strands-ts/src/vended-tools/handoff-to-user/README.md)
- [strands-ts/src/vended-tools/handoff-to-user/__tests__/handoff-to-user.test.ts](strands-ts/src/vended-tools/handoff-to-user/__tests__/handoff-to-user.test.ts)
- [strands-ts/src/vended-tools/handoff-to-user/handoff-to-user.ts](strands-ts/src/vended-tools/handoff-to-user/handoff-to-user.ts)
- [strands-ts/src/vended-tools/handoff-to-user/index.ts](strands-ts/src/vended-tools/handoff-to-user/index.ts)
- [strands-ts/src/vended-tools/handoff-to-user/types.ts](strands-ts/src/vended-tools/handoff-to-user/types.ts)
- [strands-ts/src/vended-tools/index.ts](strands-ts/src/vended-tools/index.ts)
- [strands-ts/src/vended-tools/notebook/README.md](strands-ts/src/vended-tools/notebook/README.md)
- [strands-ts/src/vended-tools/notebook/__tests__/notebook.test.ts](strands-ts/src/vended-tools/notebook/__tests__/notebook.test.ts)
- [strands-ts/src/vended-tools/notebook/index.ts](strands-ts/src/vended-tools/notebook/index.ts)
- [strands-ts/src/vended-tools/notebook/notebook.ts](strands-ts/src/vended-tools/notebook/notebook.ts)
- [strands-ts/src/vended-tools/notebook/types.ts](strands-ts/src/vended-tools/notebook/types.ts)
- [strands-ts/src/vended-tools/shell/README.md](strands-ts/src/vended-tools/shell/README.md)
- [strands-ts/src/vended-tools/shell/__tests__/shell.test.node.ts](strands-ts/src/vended-tools/shell/__tests__/shell.test.node.ts)
- [strands-ts/src/vended-tools/shell/make-shell.ts](strands-ts/src/vended-tools/shell/make-shell.ts)
- [strands-ts/src/vended-tools/shell/types.ts](strands-ts/src/vended-tools/shell/types.ts)
- [strands-ts/src/vended-tools/web-fetch/README.md](strands-ts/src/vended-tools/web-fetch/README.md)
- [strands-ts/src/vended-tools/web-fetch/__tests__/extract.test.ts](strands-ts/src/vended-tools/web-fetch/__tests__/extract.test.ts)
- [strands-ts/src/vended-tools/web-fetch/__tests__/web-fetch.test.ts](strands-ts/src/vended-tools/web-fetch/__tests__/web-fetch.test.ts)
- [strands-ts/test/integ/skills/agent-skills.test.node.ts](strands-ts/test/integ/skills/agent-skills.test.node.ts)

</details>



Vended tools are pre-built, high-utility tools bundled with the Strands SDKs (`strands-py`, `strands-ts`) to provide agents with standard capabilities such as shell execution, filesystem manipulation, persistent notebooks, web fetching, network HTTP calls, execution pausing, human handoffs, and MCP routing. These tools are designed to be cross-platform where possible, integrating seamlessly with agent state, tool contexts, and sandbox environments.

### Tool Availability and Environment Constraints

| Tool | Capability | Node.js | Browser | WASM Guest |
| :--- | :--- | :--- | :--- | :--- |
| `shell` / `bash` | Shell command execution | ✅ (Unix-like) | ❌ | ❌ |
| `file-editor` | Targeted file editing & I/O | ✅ | ❌ | ❌ |
| `notebook` | Persistent text scratchpad | ✅ | ✅ | ✅ |
| `web-fetch` | URL content extraction (`markdown`/`agentic`) | ✅ | ✅ | ✅ |
| `http-request` | General HTTP network calls | ✅ (Fetch API) | ✅ | ✅ (via Host) |
| `sleep` | Execution delay / timer | ✅ | ✅ | ✅ |
| `handoff-to-user` | Yield control to operator | ✅ | ✅ | ✅ |
| `mcp_router` | Multi-server MCP routing | ✅ | ✅ | ✅ |

Sources: [strands-ts/src/vended-tools/index.ts:1-30](), [site/src/content/docs/user-guide/concepts/tools/vended-tools.mdx:31-37]()

---

## 1. Shell & Bash Execution (`shell`, `make_shell`, `bash`)

The `shell` tool (created via `make_shell` or `makeShell`) executes shell commands through an agent's bound or contextual `Sandbox` [strands-py/src/strands/vended_tools/shell/shell.py:30-75](), [strands-ts/src/vended-tools/shell/make-shell.ts:43-76]().

### Implementation Details
- **Stateless Execution**: Each call runs in a fresh shell process (e.g., `sh` in Docker/local or the remote login shell over SSH); state such as environment variables and working directories does not persist across calls [strands-py/src/strands/vended_tools/shell/shell.py:1-11](), [strands-ts/src/vended-tools/shell/make-shell.ts:1-10]().
- **Timeouts and Partial Outputs**: Commands accept a `timeout` argument (defaulting to 120 seconds). If exceeded, a `ShellTimeoutError` / `SandboxTimeoutError` is raised, carrying partial `stdout` and `stderr` outputs with exit code `124` [strands-py/src/strands/vended_tools/shell/shell.py:54-73](), [strands-ts/src/vended-tools/shell/make-shell.ts:61-73]().
- **Backwards Compatibility Aliases**: The pre-rename `bash` and `makeBash` aliases are retained as deprecated wrappers to maintain compatibility with existing hook registries and tool specs until v2.0.0 [strands-py/tests/strands/vended_tools/test_shell.py:126-166](), [strands-ts/src/vended-tools/shell/make-shell.ts:79-99]().

### Code Entity Mapping: Shell Tool Execution

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Run tests and check git status'"]
    end

    subgraph "Code Entity Space"
        Agent["Agent (strands-ts/src/agent.ts)"]
        ShellTool["shell (strands-ts/src/vended-tools/shell/make-shell.ts)"]
        Sandbox["Sandbox (strands-ts/src/sandbox/base.ts)"]
        Process["PosixShell / ProcessStream"]
    end

    UserPrompt --> Agent
    Agent -->|Tool Call: { command: 'npm test' }| ShellTool
    ShellTool -->|sandbox.execute()| Sandbox
    Sandbox -->|spawn & collect| Process
    Process -->|ShellOutput: { output, error, exit_code }| ShellTool
    ShellTool -->|ToolResultContent| Agent
```

Sources: [strands-py/src/strands/vended_tools/shell/shell.py:30-75](), [strands-ts/src/vended-tools/shell/make-shell.ts:43-76](), [strands-ts/src/vended-tools/shell/types.ts:10-70]()

---

## 2. File Editor Tool (`file-editor`)

The `file-editor` tool provides a structured interface for agents to view, create, and modify source files without requiring full-file rewrites, thereby reducing token consumption and model hallucinations [site/src/content/docs/user-guide/concepts/tools/vended-tools.mdx:45-52]().

### Core Commands
- **`view`**: Reads file content or lists directory contents.
- **`create`**: Creates a new file and any necessary parent directories.
- **`str_replace`**: Performs precise string replacement matching exact blocks.
- **`insert`**: Inserts text at a specific line number.

### Sandbox Integration
When bound to a sandbox, file operations are executed securely via POSIX shell primitives (e.g., using `base64` encoding piping to safely transport file content across container and SSH boundaries) [site/src/content/docs/user-guide/concepts/tools/vended-tools.mdx:45-52]().

Sources: [site/src/content/docs/user-guide/concepts/tools/vended-tools.mdx:45-52]()

---

## 3. Notebook Tool (`notebook`)

The `notebook` tool acts as a persistent text scratchpad within agent sessions, allowing agents to maintain structured plans, notes, and task lists across turns [strands-ts/src/vended-tools/notebook/README.md:1-10]().

### Technical Specification
- **State Storage**: Notebook data is stored inside `agent.appState` under the `notebooks` key (`Record<string, string>`). When paired with session persistence, notebooks survive application restarts [strands-ts/src/vended-tools/notebook/notebook.ts:114-178](), [strands-ts/src/vended-tools/notebook/README.md:62-97]().
- **Operations**: Supports `create`, `list`, `read` (with line ranges and negative indexing support), `write` (append, replace, insert), and `clear` [strands-ts/src/vended-tools/notebook/notebook.ts:64-159]().
- **Size Caps**: Enforces a per-notebook UTF-8 byte size limit (default 1 MiB, configurable via `maxNotebookSizeBytes` in `makeNotebook`) on growing operations (`create`, `write`) to prevent unbounded memory usage [strands-ts/src/vended-tools/notebook/notebook.ts:49-60](), [strands-ts/src/vended-tools/notebook/README.md:186-198]().

### Code Entity Mapping: Notebook State Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Create a notebook named notes with initial todo list'"]
    end

    subgraph "Code Entity Space"
        Agent["Agent (strands-ts/src/agent.ts)"]
        NotebookTool["notebook (strands-ts/src/vended-tools/notebook/notebook.ts)"]
        StateStore["StateStore (strands-ts/src/state-store.ts)"]
        AppStateNotebooks["AppState['notebooks']"]
    end

    UserPrompt --> Agent
    Agent -->|Invoke Tool: { mode: 'create', name: 'notes', newStr: '...' }| NotebookTool
    NotebookTool -->|Get/Set State| StateStore
    StateStore -->|Persists| AppStateNotebooks
    NotebookTool -->|Return Result String| Agent
```

Sources: [strands-ts/src/vended-tools/notebook/notebook.ts:49-180](), [strands-ts/src/vended-tools/notebook/README.md:141-198]()

---

## 4. Web Fetch Tool (`web-fetch`)

The `web-fetch` tool fetches HTTP(S) URLs and extracts clean, relevant text or markdown for the agent [strands-py/src/strands/vended_tools/web_fetch/web_fetch.py:1-16]().

### Extraction Modes
- **`agentic` (Default)**: HTML content is converted to markdown and processed by an internal analyst model answering a provided `prompt`. The raw full-page content never enters the primary agent's context window [strands-py/src/strands/vended_tools/web_fetch/web_fetch.py:56-95]().
- **`markdown`**: Converts HTML pages into clean markdown (stripping scripts, styles, and noise) while returning non-HTML content types as-is [strands-py/src/strands/vended_tools/web_fetch/web_fetch.py:56-95]().

### Transport and Safety Limits
- Delegates networking via an `httpx.AsyncClient` instance, supporting custom proxies, timeouts, and connection pooling [strands-py/src/strands/vended_tools/web_fetch/web_fetch.py:13-16]().
- **Body & Character Caps**: Enforces a maximum response body size (`max_bytes`, default 5 MiB) and a maximum extracted character length (`max_content_chars`, default 50,000 characters) [strands-py/src/strands/vended_tools/web_fetch/web_fetch.py:40-46]().

Sources: [strands-py/src/strands/vended_tools/web_fetch/web_fetch.py:1-168](), [strands-py/tests/strands/vended_tools/test_web_fetch.py:59-108]()

---

## 5. HTTP Request Tool (`http-request`)

The `http-request` tool provides direct REST/HTTP networking capabilities for agents, supporting all standard HTTP methods, custom request headers, query parameters, and JSON or raw bodies [site/src/content/docs/user-guide/concepts/tools/vended-tools.mdx:82-137]().

### Code Entity Mapping: HTTP Request Execution

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Query the weather API at https://api.weather.com'"]
    end

    subgraph "Code Entity Space"
        AgentEntity["Agent (strands-ts/src/agent.ts)"]
        ToolRegistry["ToolRegistry"]
        HttpRequestTool["httpRequest (strands-ts/src/vended-tools/http-request/http-request.ts)"]
        FetchAPI["Native fetch() / httpx"]
    end

    UserPrompt --> AgentEntity
    AgentEntity --> ToolRegistry
    ToolRegistry -->|lookup| HttpRequestTool
    HttpRequestTool -->|invoke HTTP call| FetchAPI
    FetchAPI -->|HTTP Response| HttpRequestTool
    HttpRequestTool -->|ToolResultContent| AgentEntity
```

Sources: [site/src/content/docs/user-guide/concepts/tools/vended-tools.mdx:82-137]()

---

## 6. Sleep, Handoff to User, & MCP Router

- **`sleep`**: Pauses agent execution for a configured number of seconds, useful when waiting for asynchronous backend systems or rate-limit windows.
- **`handoff-to-user`**: Interrupts automated agent processing and hands control back to a human operator with a specified prompt or question.
- **`mcp_router`**: Acts as a meta-tool that fans out tool discovery and execution across multiple Model Context Protocol (MCP) servers connected to the harness.

Sources: [strands-ts/src/vended-tools/index.ts:1-30]()

---

## 7. Sandbox Integration and Safety

Vended tools interacting with system shells or file systems are safely isolated through the `Sandbox` subsystem [site/src/content/docs/user-guide/concepts/tools/vended-tools.mdx:165-177]().

### Sandbox Architecture

```mermaid
graph TD
    subgraph "Sandbox Implementations"
        Docker["DockerSandbox (strands-ts/src/sandbox/docker.ts)"]
        SSH["SshSandbox (strands-ts/src/sandbox/ssh.ts)"]
        Test["TestSandbox (strands-ts/src/__fixtures__/test-sandbox.node.ts)"]
    end

    subgraph "Base Classes"
        Posix["PosixShellSandbox (strands-ts/src/sandbox/posix-shell.ts)"]
        Base["Sandbox (strands-ts/src/sandbox/base.ts)"]
    end

    subgraph "Vended Tools"
        Shell["makeShell"]
        Editor["makeFileEditor"]
    end

    Docker --|> Posix
    SSH --|> Posix
    Test --|> Posix
    Posix --|> Base

    Docker -->|vends| Shell
    Docker -->|vends| Editor
    SSH -->|vends| Shell
    SSH -->|vends| Editor
```

Sources: [strands-ts/src/sandbox/base.ts](), [strands-ts/src/sandbox/posix-shell.ts](), [strands-ts/src/sandbox/ssh.ts]()

---

# Page: Vended Plugins (context-offloader, goal, skills, context-injector)

# Vended Plugins (context-offloader, goal, skills, context-injector)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/docs/examples/typescript/deploy_to_bedrock_agentcore/invoke.ts](site/docs/examples/typescript/deploy_to_bedrock_agentcore/invoke.ts)
- [site/scripts/astro-broken-links-checker-check-links.js](site/scripts/astro-broken-links-checker-check-links.js)
- [site/test/update-docs.test.ts](site/test/update-docs.test.ts)
- [strands-py/src/strands/vended_plugins/context_offloader/__init__.py](strands-py/src/strands/vended_plugins/context_offloader/__init__.py)
- [strands-py/src/strands/vended_plugins/context_offloader/plugin.py](strands-py/src/strands/vended_plugins/context_offloader/plugin.py)
- [strands-py/src/strands/vended_plugins/context_offloader/search.py](strands-py/src/strands/vended_plugins/context_offloader/search.py)
- [strands-py/src/strands/vended_plugins/context_offloader/storage.py](strands-py/src/strands/vended_plugins/context_offloader/storage.py)
- [strands-py/tests/strands/vended_plugins/context_offloader/test_plugin.py](strands-py/tests/strands/vended_plugins/context_offloader/test_plugin.py)
- [strands-py/tests/strands/vended_plugins/context_offloader/test_search.py](strands-py/tests/strands/vended_plugins/context_offloader/test_search.py)
- [strands-py/tests/strands/vended_plugins/context_offloader/test_storage.py](strands-py/tests/strands/vended_plugins/context_offloader/test_storage.py)
- [strands-ts/src/sandbox/__tests__/not-a-sandbox-local-environment.test.node.ts](strands-ts/src/sandbox/__tests__/not-a-sandbox-local-environment.test.node.ts)
- [strands-ts/src/sandbox/not-a-sandbox-local-environment.ts](strands-ts/src/sandbox/not-a-sandbox-local-environment.ts)
- [strands-ts/src/vended-plugins/context-offloader/__tests__/plugin.test.ts](strands-ts/src/vended-plugins/context-offloader/__tests__/plugin.test.ts)
- [strands-ts/src/vended-plugins/context-offloader/__tests__/search.test.ts](strands-ts/src/vended-plugins/context-offloader/__tests__/search.test.ts)
- [strands-ts/src/vended-plugins/context-offloader/__tests__/storage.test.node.ts](strands-ts/src/vended-plugins/context-offloader/__tests__/storage.test.node.ts)
- [strands-ts/src/vended-plugins/context-offloader/__tests__/storage.test.ts](strands-ts/src/vended-plugins/context-offloader/__tests__/storage.test.ts)
- [strands-ts/src/vended-plugins/context-offloader/index.ts](strands-ts/src/vended-plugins/context-offloader/index.ts)
- [strands-ts/src/vended-plugins/context-offloader/plugin.ts](strands-ts/src/vended-plugins/context-offloader/plugin.ts)
- [strands-ts/src/vended-plugins/context-offloader/search.ts](strands-ts/src/vended-plugins/context-offloader/search.ts)
- [strands-ts/src/vended-plugins/context-offloader/storage.ts](strands-ts/src/vended-plugins/context-offloader/storage.ts)
- [strands-ts/src/vended-plugins/index.ts](strands-ts/src/vended-plugins/index.ts)
- [strands-ts/test/packages/cjs-module/cjs.js](strands-ts/test/packages/cjs-module/cjs.js)
- [strands-ts/test/packages/esm-module/esm.js](strands-ts/test/packages/esm-module/esm.js)
- [strands-ts/test/packages/npm-pack/verify.ts](strands-ts/test/packages/npm-pack/verify.ts)
- [strands-ts/vitest.config.ts](strands-ts/vitest.config.ts)

</details>



This page details the built-in plugins provided by the Strands Agents SDKs (`strands-py` and `strands-ts`), covering the `Plugin` interface, plugin registry, and specific vended plugins: `ContextOffloader`, `GoalLoop`, `AgentSkills`, and `ContextInjector`. These plugins encapsulate common agent patterns such as context window management, objective-driven execution loops, and capability composition.

---

## Plugin Interface & Registry

Plugins implement the `Plugin` interface [strands-py/src/strands/plugins.py:10-10]() to hook into the agent's lifecycle without modifying core execution loops. During agent construction, plugins register listeners for events such as `BeforeModelCallEvent` or `AfterToolCallEvent` [strands-py/src/strands/vended_plugins/context_offloader/plugin.py:55-56]().

*   **`initAgent(agent)`**: Invoked during agent initialization to bind event listeners and check storage compatibility [strands-ts/src/session/session-manager.ts:155-157]().
*   **`getTools()`**: Injects specialized capabilities (e.g., retrieval tools) into the agent's tool registry [strands-py/src/strands/vended_plugins/context_offloader/plugin.py:208-213]().

Sources: [strands-py/src/strands/plugins.py:10-10](), [strands-py/src/strands/vended_plugins/context_offloader/plugin.py:55-56]()

---

## Context Offloader (`ContextOffloader`)

The `ContextOffloader` plugin prevents context window overflow by moving oversized tool results to external storage and replacing them in the transcript with a truncated preview and a retrieval reference [strands-py/src/strands/vended_plugins/context_offloader/plugin.py:170-175]().

### Implementation Details
*   **Thresholding**: Results exceeding `max_result_tokens` (default: 2,500) trigger offloading [strands-py/src/strands/vended_plugins/context_offloader/plugin.py:144-145]().
*   **Preview**: A configurable snippet (`preview_tokens`, default: 1,000) is maintained in-context [strands-py/src/strands/vended_plugins/context_offloader/plugin.py:147-148]().
*   **Token Estimation**: Uses model-native token counting or character-based heuristics (`chars / 4` for text) [strands-py/src/strands/vended_plugins/context_offloader/plugin.py:150-150]().
*   **Retrieval Tool**: Exposes `retrieve_offloaded_content` supporting regex pattern matching (`pattern`) and line-range slicing (`line_range`) [strands-py/src/strands/vended_plugins/context_offloader/plugin.py:208-213](), [strands-py/src/strands/vended_plugins/context_offloader/search.py:36-43]().

### Storage & Search Architecture

**Natural Language to Code Entity Space: Context Offloading & Search**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL["LargeToolOutputText"]
        SR["GrepPatternOrLineRange"]
    end

    subgraph "Code_Entity_Space"
        CO["ContextOffloader"]
        IS["InMemoryStorage"]
        FS["FileStorage"]
        SC["_search_content"]
        
        CO -- "persists_to" --> IS
        CO -- "persists_to" --> FS
        SC -- "executes_on" --> NL
    end

    NL -.-> CO
    SR -.-> SC
```
Sources: [strands-py/src/strands/vended_plugins/context_offloader/plugin.py:170-188](), [strands-py/src/strands/vended_plugins/context_offloader/storage.py:57-122](), [strands-py/src/strands/vended_plugins/context_offloader/search.py:36-58]()

---

## Goal Loop (`GoalLoop`)

The `GoalLoop` plugin executes an iterative refinement pattern. It evaluates the agent's final response against a defined objective using either an LLM judge or programmatic validators, feeding corrections back into the agent loop until success criteria are met or max attempts are reached.

### Validation Mechanisms
*   **Natural Language Goal**: Evaluated via a judge model analyzing conversation transcripts against the goal description.
*   **Programmatic Validator**: A synchronous or asynchronous function returning a validation outcome and feedback string.

**Natural Language to Code Entity Space: Goal Evaluation**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        G["GoalDescription"]
        F["FeedbackString"]
    end

    subgraph "Code_Entity_Space"
        GL["GoalLoop"]
        VO["ValidationOutcome"]
        JS["JUDGE_OUTCOME_SCHEMA"]
        
        GL -- "evaluates" --> VO
        VO -- "structured_by" --> JS
    end

    G -.-> GL
    VO -.-> F
```
Sources: [site/src/content/docs/user-guide/concepts/plugins/goal-loop_imports.ts:1-15]()

---

## Agent Skills (`AgentSkills`)

`AgentSkills` is a composition plugin that extends an agent with bundled domain expertise. It manages the dynamic registration of specialized tool collections and corresponding system prompt fragments into the agent environment.

Sources: [strands-py/src/strands/plugins.py:10-10]()

---

## Context Injector (`ContextInjector`)

The `ContextInjector` plugin dynamically inserts static or computed context snippets (e.g., environment metadata, dynamic state variables) into the conversation messages before model invocation via `BeforeModelCallEvent` hooks.

Sources: [strands-py/src/strands/hooks/events.py:10-10]()

---

## Summary Table of Vended Plugins

| Plugin | Primary Hook | Key Functionality | Main Code Entity |
| :--- | :--- | :--- | :--- |
| **Context Offloader** | `AfterToolCallEvent` | Offloads oversized tool outputs, exposes search/retrieval tool. | `ContextOffloader` [strands-py/src/strands/vended_plugins/context_offloader/plugin.py:169]() |
| **Goal Loop** | `AfterInvocationEvent` | Iterative LLM-as-a-judge refinement and retry loop. | `GoalLoop` |
| **Agent Skills** | `initAgent` | Tool and system prompt composition. | `AgentSkills` |
| **Context Injector** | `BeforeModelCallEvent` | Dynamic injection of context blocks into conversation state. | `ContextInjector` |

Sources: [strands-py/src/strands/vended_plugins/context_offloader/plugin.py:169-192](), [strands-py/src/strands/hooks/events.py:10-10]()

---

# Page: State, Sessions & Memory

# State, Sessions & Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/experimental/hooks/__init__.py](strands-py/src/strands/experimental/hooks/__init__.py)
- [strands-py/src/strands/experimental/hooks/events.py](strands-py/src/strands/experimental/hooks/events.py)
- [strands-py/src/strands/session/repository_session_manager.py](strands-py/src/strands/session/repository_session_manager.py)
- [strands-py/src/strands/session/session_manager.py](strands-py/src/strands/session/session_manager.py)
- [strands-py/src/strands/types/session.py](strands-py/src/strands/types/session.py)
- [strands-py/tests/strands/agent/test_agent_storage.py](strands-py/tests/strands/agent/test_agent_storage.py)
- [strands-py/tests/strands/session/test_repository_session_manager.py](strands-py/tests/strands/session/test_repository_session_manager.py)
- [strands-py/tests/strands/types/test_session.py](strands-py/tests/strands/types/test_session.py)
- [strands-py/tests_integ/bidi/hook_utils.py](strands-py/tests_integ/bidi/hook_utils.py)
- [strands-py/tests_integ/bidi/tools/test_direct.py](strands-py/tests_integ/bidi/tools/test_direct.py)
- [strands-py/tests_typing/test_local_agent.py](strands-py/tests_typing/test_local_agent.py)
- [strands-ts/src/agent/__tests__/agent.hook.test.ts](strands-ts/src/agent/__tests__/agent.hook.test.ts)
- [strands-ts/src/agent/__tests__/agent.test.ts](strands-ts/src/agent/__tests__/agent.test.ts)
- [strands-ts/src/agent/agent.ts](strands-ts/src/agent/agent.ts)
- [strands-ts/src/hooks/__tests__/events.test.ts](strands-ts/src/hooks/__tests__/events.test.ts)
- [strands-ts/src/hooks/events.ts](strands-ts/src/hooks/events.ts)
- [strands-ts/src/index.ts](strands-ts/src/index.ts)
- [strands-ts/src/session/__tests__/session-manager.test.ts](strands-ts/src/session/__tests__/session-manager.test.ts)
- [strands-ts/src/session/session-manager.ts](strands-ts/src/session/session-manager.ts)
- [strands-ts/src/types/agent.ts](strands-ts/src/types/agent.ts)

</details>



Session management, state persistence, and long-term memory in the Strands Agents SDK ensure that agent state—including conversation history, application-defined state, and model-specific context—is persisted, searchable, and restorable across different invocations or execution environments. This subsystem is critical for long-running tasks, human-in-the-loop interventions, and recovering from process restarts.

### Architecture Overview

The persistence layer is built around the concept of **Snapshots** and unified **Storage Backends**. A snapshot is a point-in-time capture of an agent's internal state, structured to be serializable and storage-agnostic. The `SessionManager` acts as a plugin that orchestrates the creation and restoration of these snapshots by hooking into the agent's lifecycle.

#### State Persistence Flow
The following diagram illustrates how the `SessionManager` interacts with the `Agent` and storage backends.

**Session Management Lifecycle**
```mermaid
graph TD
    subgraph "Agent Runtime"
        A["Agent (LocalAgent)"] -- "takeSnapshot()" --> S["Snapshot (JSON)"]
        A -- "loadSnapshot()" --> A
    end

    subgraph "SessionManager Plugin"
        SM["SessionManager"] -- "saveSnapshot()" --> ST["SnapshotStorage"]
        ST -- "loadSnapshot()" --> SM
        SM -- "initAgent() Hooks" --> A
    end

    subgraph "Storage Backends"
        FS["FileStorage (Local)"]
        S3["S3Storage (Cloud)"]
    end

    ST -.-> FS
    ST -.-> S3
```
Sources: [strands-ts/src/session/session-manager.ts:124-163](), [strands-ts/src/session/__tests__/session-manager.test.ts:117-155]()

For details on TypeScript implementations, see [TypeScript Session Manager & Snapshots](#8.1). For Python implementations, see [Python Session Management](#8.2).

---

### Snapshot Composition & Persistence

A `Snapshot` in the TypeScript SDK represents the complete state required to resume an agent's operation. It includes conversation history, application state (`appState`), system prompts, model states, and pending interrupts.

The `SessionManager` class manages save strategies (`SaveLatestStrategy`: `'invocation'`, `'message'`, or `'trigger'`) and multi-agent save strategies (`MultiAgentSaveLatestStrategy`: `'node'` or `'invocation'`) to balance durability and I/O overhead.

For details, see [TypeScript Session Manager & Snapshots](#8.1).

Sources: [strands-ts/src/session/session-manager.ts:50-86](), [strands-ts/src/session/session-manager.ts:124-163]()

---

### Python Session Management

In the Python SDK, session management is handled by implementations of the `SessionManager` interface. It provides a structured hierarchy for storing data in cloud or local environments using repository patterns or snapshot session managers.

**Python Session Storage Hierarchy**
```mermaid
graph TD
    subgraph "S3SessionManager / FileSessionManager"
        ROOT["/prefix/session_<session_id>/"] --> META["session.json (Metadata)"]
        ROOT --> AGENTS["/agents/agent_<agent_id>/"]
        AGENTS --> AMETA["agent.json (State)"]
        AGENTS --> MSGS["/messages/message_<id>.json"]
    end
```

Specialized managers include:
*   `RepositorySessionManager`: Uses a `SessionRepository` for structured per-message CRUD operations [strands-py/src/strands/session/repository_session_manager.py:27-34]().
*   `FileSessionManager`: Local filesystem persistence with symlink protection.
*   `S3SessionManager`: Cloud object storage persistence.

For details, see [Python Session Management](#8.2).

Sources: [strands-py/src/strands/session/repository_session_manager.py:27-124](), [strands-py/tests/strands/session/test_repository_session_manager.py:31-76]()

---

### Storage Backends & Search Strategies

Both SDKs provide a unified storage abstraction supporting in-memory, local file, and cloud object storage (`Storage`). Furthermore, offloading and memory stores integrate search strategies such as keyword matching, BM25, and QMD scoring to retrieve relevant context.

For details, see [Storage Backends & Search](#8.3).

Sources: [strands-ts/src/session/session-manager.ts:62-86]()

---

### Memory Manager & Knowledge Stores

For state that exceeds the context window or needs to be shared across many sessions, the SDK provides the `MemoryManager` abstraction. This manager orchestrates extraction pipelines and `MemoryStore` implementations, bridging natural language interaction with structured vector stores.

**Natural Language Space to Code Entity Space: Memory Retrieval**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL["UserPrompt / Agent Query"] -- "search(query)" --> MM["MemoryManager"]
    end
    subgraph "Code Entity Space"
        MM -- "retrieve()" --> BKBS["BedrockKnowledgeBaseStore"]
        BKBS -- "boto3 / Runtime API" --> KB["Bedrock Knowledge Base"]
    end
```

**Memory Storage and Extraction Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TXT["Raw Agent Turn / Document"] --> COORD["MemoryCoordinator"]
    end
    subgraph "Code Entity Space"
        COORD --> EXT["ModelExtractor"]
        EXT --> STORE["MemoryStore"]
        STORE --> IDX["BM25 / Vector Index"]
    end
```

For details, see [Memory Manager & Memory Stores](#8.4).

Sources: [strands-ts/src/index.ts:1-235]()

---

### Child Pages

*   [TypeScript Session Manager & Snapshots](#8.1) — TS SessionManager plugin, save strategies, Snapshot composition, snapshot storage adapter, stash persistence and redaction handling.
*   [Python Session Management](#8.2) — Python SessionManager interface, FileSessionManager (symlink protection), S3SessionManager, RepositorySessionManager, SnapshotSessionManager and the experimental Checkpoint system.
*   [Storage Backends & Search](#8.3) — The storage abstraction in both SDKs: in-memory, local file, S3 storage; keyword/BM25/QMD search strategies used by offloading and memory stores.
*   [Memory Manager & Memory Stores](#8.4) — MemoryManager abstraction, extraction pipeline (coordinator, model extractor), and vended memory stores: Bedrock Knowledge Base, file memory store, test memory store; memory telemetry.

---

# Page: TypeScript Session Manager & Snapshots

# TypeScript Session Manager & Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-ts/src/agent/__tests__/agent.hook.test.ts](strands-ts/src/agent/__tests__/agent.hook.test.ts)
- [strands-ts/src/agent/__tests__/agent.test.ts](strands-ts/src/agent/__tests__/agent.test.ts)
- [strands-ts/src/agent/agent.ts](strands-ts/src/agent/agent.ts)
- [strands-ts/src/hooks/__tests__/events.test.ts](strands-ts/src/hooks/__tests__/events.test.ts)
- [strands-ts/src/hooks/events.ts](strands-ts/src/hooks/events.ts)
- [strands-ts/src/index.ts](strands-ts/src/index.ts)
- [strands-ts/src/session/__tests__/session-manager.test.ts](strands-ts/src/session/__tests__/session-manager.test.ts)
- [strands-ts/src/session/session-manager.ts](strands-ts/src/session/session-manager.ts)
- [strands-ts/src/storage/in-memory-storage.ts](strands-ts/src/storage/in-memory-storage.ts)
- [strands-ts/src/storage/local-file-storage.ts](strands-ts/src/storage/local-file-storage.ts)
- [strands-ts/src/storage/s3-storage.ts](strands-ts/src/storage/s3-storage.ts)
- [strands-ts/src/storage/search/__tests__/qmd.test.node.ts](strands-ts/src/storage/search/__tests__/qmd.test.node.ts)
- [strands-ts/src/storage/search/qmd.ts](strands-ts/src/storage/search/qmd.ts)
- [strands-ts/src/storage/search/types.ts](strands-ts/src/storage/search/types.ts)
- [strands-ts/src/storage/storage.ts](strands-ts/src/storage/storage.ts)
- [strands-ts/src/types/agent.ts](strands-ts/src/types/agent.ts)

</details>



The `SessionManager` is a core plugin in the TypeScript SDK designed to persist and restore agent state across separate executions. It bridges the gap between transient memory (the context window) and long-term persistence by managing **Snapshots**—compact, serializable representations of an agent's internal state.

Sources: [strands-ts/src/session/session-manager.ts:1-124]()

---

## Snapshot Architecture

A snapshot captures the critical state required to resume an agent's work exactly where it left off. In the TypeScript SDK, snapshots are governed by a schema version and scope [strands-ts/src/index.ts:25-27]().

### Snapshot Composition
The snapshot structure includes the following core components:
*   **Messages**: The entire conversation history [strands-ts/src/types/agent.ts:1-10]().
*   **AppState**: User-defined application state stored in the agent [strands-ts/src/session/__tests__/session-manager.test.ts:44-73]().
*   **ModelState**: Internal state used by specific model providers for stateful sessions [strands-ts/src/session/__tests__/session-manager.test.ts:63]().
*   **System Prompt**: The instructions governing the agent [strands-ts/src/session/__tests__/session-manager.test.ts:64]().
*   **Stash Persistence**: Ephemeral or persisted key-value items managed via `Stash` [strands-ts/src/session/session-manager.ts:11-128]().

### Data Flow: Capture and Restore
The `Agent` class handles snapshot generation and restoration by delegating to dedicated serialization utilities [strands-ts/src/agent/agent.ts:114-116]().

| Operation | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Capture** | `takeSnapshot` | Serializes agent components into a `Snapshot` data structure [strands-ts/src/agent/agent.ts:114]() |
| **Restore** | `loadSnapshot` | Hydrates an agent instance from a `Snapshot` object with version validation [strands-ts/src/agent/agent.ts:114]() |

Sources: [strands-ts/src/agent/agent.ts:114-116](), [strands-ts/src/index.ts:24-28]()

---

## SessionManager Plugin & Save Strategies

The `SessionManager` implements both `Plugin` and `MultiAgentPlugin` interfaces, allowing it to hook into single-agent workflows as well as multi-agent orchestrators such as `Graph` or `Swarm` [strands-ts/src/session/session-manager.ts:124]().

### Persistence Strategies
The `SaveLatestStrategy` configuration controls how frequently `snapshot_latest` (a mutable, overwritable pointer for crash recovery) is updated [strands-ts/src/session/session-manager.ts:50]().

| Strategy | Trigger Point | Use Case |
| :--- | :--- | :--- |
| `'invocation'` | After every agent invocation completes [strands-ts/src/session/session-manager.ts:154]() | Default; balances I/O overhead and durability |
| `'message'` | Every time a message is added and upon invocation completion [strands-ts/src/session/session-manager.ts:50]() | Maximum durability; highest I/O frequency |
| `'trigger'` | Only when a `snapshotTrigger` callback fires or via manual calls [strands-ts/src/session/session-manager.ts:50]() | Explicit programmatic control |

For multi-agent systems, `MultiAgentSaveLatestStrategy` supports `'node'` (after every node execution) or `'invocation'` (at the orchestrator level) [strands-ts/src/session/session-manager.ts:60]().

### Snapshot Types and Redaction Handling
1.  **`snapshot_latest`**: A single mutable snapshot per session/agent pair used for automatic recovery [strands-ts/src/session/session-manager.ts:30-36]().
2.  **Immutable Snapshots**: Append-only snapshots identified by UUID v7, created when `snapshotTrigger` evaluates to true [strands-ts/src/session/session-manager.ts:36-39]().
3.  **Redaction Handling**: Under `'invocation'` and `'message'` strategies, guardrail redactions are persisted immediately so that pre-redaction sensitive content never remains at rest [strands-ts/src/session/session-manager.ts:46-49]().

Sources: [strands-ts/src/session/session-manager.ts:29-86]()

---

## Storage Backends & Snapshot Storage Adapter

Persistence is abstracted via the `SnapshotStorage` interface, which is adapted internally using `SnapshotStorageAdapter` when wrapping a unified `Storage` instance [strands-ts/src/session/session-manager.ts:1-4]().

### Shipped Storage Backends
*   **`InMemoryStorage`**: Backed by a `Map`, marked with the `EPHEMERAL` symbol; useful for testing and serverless environments [strands-ts/src/storage/in-memory-storage.ts:4-29]().
*   **`LocalFileStorage`**: Persists keys as files under a base directory with atomic file rename operations [strands-ts/src/storage/local-file-storage.ts:38-39](). Can be bound to a `Sandbox` via `forSandbox()` [strands-ts/src/storage/local-file-storage.ts:68-71]().
*   **`S3Storage`**: Stores binary payloads in Amazon S3 [strands-ts/src/index.ts:43]().

Title: Snapshot Storage Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        SESS["Session ID"]
        SNAP["Snapshot Data"]
        LOC["Storage Location"]
    end

    subgraph "Code Entity Space"
        S_MGR["SessionManager (strands-ts/src/session/session-manager.ts)"]
        S_ADAPT["SnapshotStorageAdapter (strands-ts/src/session/snapshot-storage-adapter.ts)"]
        S_LOC["SnapshotLocation (strands-ts/src/session/storage.ts)"]
        F_STORE["LocalFileStorage (strands-ts/src/storage/local-file-storage.ts)"]
        S3_STORE["S3Storage (strands-ts/src/storage/s3-storage.ts)"]
        IN_MEM_STORE["InMemoryStorage (strands-ts/src/storage/in-memory-storage.ts)"]
    end

    S_MGR -->|"wraps storage with"| S_ADAPT
    SESS -->|"part of"| S_LOC
    SNAP -->|"persisted by"| S_ADAPT
    S_ADAPT -->|"uses"| F_STORE
    S_ADAPT -->|"uses"| S3_STORE
    S_ADAPT -->|"uses"| IN_MEM_STORE
    S_MGR -->|"determines"| S_LOC
```
Sources: [strands-ts/src/session/session-manager.ts:1-4](), [strands-ts/src/storage/storage.ts:1-18](), [strands-ts/src/storage/local-file-storage.ts:38-71](), [strands-ts/src/storage/in-memory-storage.ts:4-29]()

---

## Multi-Agent Orchestrator Integration

When snapshotting a `Graph` or `Swarm` orchestrator, the `SessionManager` captures the `MultiAgentState` [strands-ts/src/session/session-manager.ts:16-20](). This includes node execution histories and child agent states.

Title: Multi-Agent Session Data Flow
```mermaid
graph LR
    subgraph "Orchestrator Lifecycle"
        B_INV["BeforeMultiAgentInvocationEvent (strands-ts/src/multiagent/events.ts)"]
        A_NODE["AfterNodeCallEvent (strands-ts/src/multiagent/events.ts)"]
        A_INV["AfterMultiAgentInvocationEvent (strands-ts/src/multiagent/events.ts)"]
    end

    subgraph "SessionManager Actions"
        LOAD["_onBeforeMultiAgentInvocation (strands-ts/src/session/session-manager.ts)"]
        SAVE_N["_onAfterNodeCall (strands-ts/src/session/session-manager.ts)"]
        SAVE_I["_onAfterMultiAgentInvocation (strands-ts/src/session/session-manager.ts)"]
    end

    B_INV -->|"triggers"| LOAD
    A_NODE -->|"if strategy=node"| SAVE_N
    A_INV -->|"triggers"| SAVE_I

    LOAD -->|"calls"| S_ADAPT["SnapshotStorageAdapter.loadSnapshot (strands-ts/src/session/snapshot-storage-adapter.ts)"]
    SAVE_N -->|"calls"| S_ADAPT
    SAVE_I -->|"calls"| S_ADAPT
```
Sources: [strands-ts/src/session/session-manager.ts:15-28](), [strands-ts/src/session/session-manager.ts:130-165]()

---

# Page: Python Session Management

# Python Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/experimental/hooks/__init__.py](strands-py/src/strands/experimental/hooks/__init__.py)
- [strands-py/src/strands/experimental/hooks/events.py](strands-py/src/strands/experimental/hooks/events.py)
- [strands-py/src/strands/multiagent/__init__.py](strands-py/src/strands/multiagent/__init__.py)
- [strands-py/src/strands/multiagent/_snapshot.py](strands-py/src/strands/multiagent/_snapshot.py)
- [strands-py/src/strands/multiagent/base.py](strands-py/src/strands/multiagent/base.py)
- [strands-py/src/strands/multiagent/graph.py](strands-py/src/strands/multiagent/graph.py)
- [strands-py/src/strands/multiagent/swarm.py](strands-py/src/strands/multiagent/swarm.py)
- [strands-py/src/strands/session/__init__.py](strands-py/src/strands/session/__init__.py)
- [strands-py/src/strands/session/file_session_manager.py](strands-py/src/strands/session/file_session_manager.py)
- [strands-py/src/strands/session/repository_session_manager.py](strands-py/src/strands/session/repository_session_manager.py)
- [strands-py/src/strands/session/session_manager.py](strands-py/src/strands/session/session_manager.py)
- [strands-py/src/strands/session/snapshot_session_manager.py](strands-py/src/strands/session/snapshot_session_manager.py)
- [strands-py/src/strands/types/_snapshot.py](strands-py/src/strands/types/_snapshot.py)
- [strands-py/src/strands/types/session.py](strands-py/src/strands/types/session.py)
- [strands-py/src/strands/vended_interventions/hitl/__init__.py](strands-py/src/strands/vended_interventions/hitl/__init__.py)
- [strands-py/src/strands/vended_interventions/hitl/classifier.py](strands-py/src/strands/vended_interventions/hitl/classifier.py)
- [strands-py/src/strands/vended_interventions/hitl/hitl.py](strands-py/src/strands/vended_interventions/hitl/hitl.py)
- [strands-py/tests/strands/agent/hooks/test_hook_registry.py](strands-py/tests/strands/agent/hooks/test_hook_registry.py)
- [strands-py/tests/strands/agent/test_agent_storage.py](strands-py/tests/strands/agent/test_agent_storage.py)
- [strands-py/tests/strands/agent/test_snapshot.py](strands-py/tests/strands/agent/test_snapshot.py)
- [strands-py/tests/strands/multiagent/test_base.py](strands-py/tests/strands/multiagent/test_base.py)
- [strands-py/tests/strands/multiagent/test_graph.py](strands-py/tests/strands/multiagent/test_graph.py)
- [strands-py/tests/strands/multiagent/test_swarm.py](strands-py/tests/strands/multiagent/test_swarm.py)
- [strands-py/tests/strands/plugins/test_multiagent_plugin.py](strands-py/tests/strands/plugins/test_multiagent_plugin.py)
- [strands-py/tests/strands/session/test_file_session_manager_symlink_protection.py](strands-py/tests/strands/session/test_file_session_manager_symlink_protection.py)
- [strands-py/tests/strands/session/test_repository_session_manager.py](strands-py/tests/strands/session/test_repository_session_manager.py)
- [strands-py/tests/strands/session/test_snapshot_session_manager.py](strands-py/tests/strands/session/test_snapshot_session_manager.py)
- [strands-py/tests/strands/types/test_session.py](strands-py/tests/strands/types/test_session.py)
- [strands-py/tests/strands/vended_interventions/__init__.py](strands-py/tests/strands/vended_interventions/__init__.py)
- [strands-py/tests/strands/vended_interventions/test_hitl.py](strands-py/tests/strands/vended_interventions/test_hitl.py)
- [strands-py/tests_integ/bidi/hook_utils.py](strands-py/tests_integ/bidi/hook_utils.py)
- [strands-py/tests_integ/bidi/tools/test_direct.py](strands-py/tests_integ/bidi/tools/test_direct.py)
- [strands-py/tests_integ/test_multiagent_graph.py](strands-py/tests_integ/test_multiagent_graph.py)
- [strands-py/tests_integ/test_multiagent_swarm.py](strands-py/tests_integ/test_multiagent_swarm.py)
- [strands-py/tests_typing/test_local_agent.py](strands-py/tests_typing/test_local_agent.py)

</details>



This page details the Python SDK's session management capabilities, focusing on the `SessionManager` interface and its concrete implementations: `FileSessionManager` (featuring symlink protection), `S3SessionManager`, `RepositorySessionManager`, and `SnapshotSessionManager`. It also covers the experimental `Checkpoint` system, which provides fine-grained control over agent execution pauses and resumptions. Session managers integrate as `HookProvider`s, allowing them to automatically save and load agent state during the agent's lifecycle.

## SessionManager Interface

The `SessionManager` is a core component for persisting and restoring the state of an `Agent` across invocations. It defines a contract for how session data, agent state, and conversation messages are stored and retrieved. This allows agents to maintain continuity even when the underlying process restarts or when an agent's execution is paused and resumed.

The `SessionManager` interface is defined by the `SessionManager` abstract base class `[strands-py/src/strands/session/session_manager.py:30-100]()`. It specifies methods for session initialization, agent state management, and message log CRUD operations.

Session managers are designed to be `HookProvider`s `[strands-py/src/strands/session/session_manager.py:100]`, meaning they can register callbacks to react to various events in the agent's lifecycle, such as `AfterInvocationEvent` `[strands-py/src/strands/session/session_manager.py:103-103]()` and `AgentInitializedEvent` `[strands-py/src/strands/session/session_manager.py:102-102]()`. This allows for automatic persistence of agent state without explicit calls from the user.

### Natural Language to Code Entity Mapping

| System Name | Code Entity | File |
| :--- | :--- | :--- |
| **Session Manager Interface** | `SessionManager` | `[strands-py/src/strands/session/session_manager.py:30-100]()` |
| **Agent Persistence State** | `SessionAgent` | `[strands-py/src/strands/types/session.py:108-108]()` |
| **Message Persistence State** | `SessionMessage` | `[strands-py/src/strands/types/session.py:59-59]()` |
| **Session Metadata** | `Session` | `[strands-py/src/strands/types/session.py:188]()` |

```mermaid
classDiagram
    direction LR
    class SessionManager {
        <<abstract>>
        +create_session(session: Session)
        +read_session(session_id: str): Session | None
        +update_session(session: Session)
        +delete_session(session_id: str)
        +create_agent(session_id: str, agent: SessionAgent)
        +read_agent(session_id: str, agent_id: str): SessionAgent | None
        +update_agent(session_id: str, agent: SessionAgent)
        +delete_agent(session_id: str, agent_id: str)
        +append_message(session_id: str, message: SessionMessage)
        +read_messages(session_id: str, limit: int, offset: int): list[SessionMessage]
        +delete_messages(session_id: str)
        +register_hooks(registry: HookRegistry)
    }
    class HookProvider {
        <<interface>>
        +register_hooks(registry: HookRegistry)
    }
    SessionManager ..|> HookProvider : implements
```
**Diagram: `SessionManager` Interface**  
**Sources:** `[strands-py/src/strands/session/session_manager.py:30-100]()`

## FileSessionManager & Symlink Protection

The `FileSessionManager` `[strands-py/src/strands/session/file_session_manager.py:19-19]()` provides a file-system-based persistence mechanism. It stores session data, agent states, and messages as JSON files within a specified local directory. 

### Symlink Protection
To prevent directory traversal attacks or unauthorized file writes outside the intended session directory (for example, if malicious session IDs or manipulated paths are passed), `FileSessionManager` incorporates robust symlink validation and path resolution checks `[strands-py/src/strands/session/file_session_manager.py:45-85]()`. Before creating or reading files, paths are resolved using `.resolve()` and checked against the base directory boundary to ensure no symbolic links point outside the designated root.

```mermaid
graph TD
    subgraph "FileSessionManager"
        A["Incoming sessionId"] --> B["Path Resolution"]
        B --> C{"Contains Symlink Outside Root?"}
        C -- "Yes" --> D["Raise Security Exception"]
        C -- "No" --> E["Safe Local File I/O"]
    end
```
**Diagram: `FileSessionManager` Symlink Verification Flow**  
**Sources:** `[strands-py/src/strands/session/file_session_manager.py:19-85]`, `[strands-py/tests/strands/session/test_file_session_manager_symlink_protection.py:1-50]()`

## S3SessionManager

The `S3SessionManager` `[strands-py/src/strands/session/s3_session_manager.py:31-31]()` leverages Amazon S3 for durable and scalable session persistence. This is ideal for cloud-native applications, distributed systems, or scenarios requiring high availability and shared access to session data.

Key aspects:
*   **Storage Location**: An S3 bucket and an optional prefix are used to organize session objects `[strands-py/src/strands/session/s3_session_manager.py:73-74]()`.
*   **Object Keys**: Key paths are constructed using internal helpers `_get_session_path`, `_get_agent_path`, and `_get_message_path` `[strands-py/src/strands/session/s3_session_manager.py:93-140]()`.
*   **AWS Integration**: Uses `boto3` for S3 interactions, configuring user-agent strings and custom endpoint URLs `[strands-py/src/strands/session/s3_session_manager.py:82-90]()`.
*   **Serialization**: Handles binary content by base64-encoding `bytes` values before writing to S3 `[strands-py/src/strands/types/session.py:28-40]()`.

```mermaid
graph TD
    subgraph "Amazon S3"
        A["S3 Bucket"] --> B["prefix/"]
        B --> C["session_{session_id}/"]
        C --> D["session.json"]
        C --> E["agents/"]
        E --> F["agent_{agent_id}/"]
        F --> G["agent.json"]
        F --> H["messages/"]
        H --> I["message_0.json"]
    end
    subgraph "Python Application"
        M["S3SessionManager"]
    end
    M -- "boto3.client('s3')" --> A
```
**Diagram: `S3SessionManager` Storage Structure**  
**Sources:** `[strands-py/src/strands/session/s3_session_manager.py:31-140]`, `[strands-py/src/strands/types/session.py:28-40]()`

## RepositorySessionManager

The `RepositorySessionManager` `[strands-py/src/strands/session/repository_session_manager.py:28-28]()` delegates storage operations to a provided `SessionRepository` instance. This allows for flexible backend integration, such as databases or custom CRUD APIs.

Key aspects:
*   **Optimization**: It tracks `_last_synced_internal_state` `[strands-py/src/strands/session/repository_session_manager.py:67-67]()` to avoid redundant I/O operations, calling `update_agent` only when state versions, interrupt states, or model states change `[strands-py/src/strands/session/repository_session_manager.py:129-135]()`.
*   **Decoupling**: Separates session workflow logic from physical storage layers.

```mermaid
classDiagram
    direction LR
    class RepositorySessionManager {
        -session_repository: SessionRepository
        -session_id: str
        +sync_agent(agent: Agent)
        +initialize(agent: Agent)
    }
    class SessionRepository {
        <<interface>>
        +create_session(session: Session)
        +read_session(session_id: str): Session | None
        +create_agent(session_id: str, agent: SessionAgent)
        +update_agent(session_id: str, agent: SessionAgent)
        +create_message(session_id: str, agent_id: str, message: SessionMessage)
    }
    RepositorySessionManager --> SessionRepository : delegates to
    SessionManager <|-- RepositorySessionManager : extends
```
**Diagram: `RepositorySessionManager` Architecture**  
**Sources:** `[strands-py/src/strands/session/repository_session_manager.py:28-162]()`

## SnapshotSessionManager & Snapshots

The `SnapshotSessionManager` `[strands-py/src/strands/session/snapshot_session_manager.py:1-19]()` persists an agent as a single versioned `Snapshot` blob `[strands-py/src/strands/types/_snapshot.py:42-50]()` on lifecycle events. 

Key aspects:
*   **Mutable Latest (`snapshot_latest.json`)**: Overwritten on each save for rapid crash recovery.
*   **Immutable Checkpoints (`immutable_history/`)**: Append-only snapshots written when a trigger fires `[strands-py/src/strands/session/snapshot_session_manager.py:6-8]()`.
*   **Unified Storage**: Backed by the `Storage` protocol (`LocalFileStorage`, `InMemoryStorage`, etc.), meaning storage primitives are shared across session, memory, and offload subsystems `[strands-py/src/strands/session/snapshot_session_manager.py:10-18]()`.

```mermaid
classDiagram
    direction LR
    class SnapshotSessionManager {
        -storage: Storage
        -session_id: str
        +save_snapshot(agent: Agent)
        +load_snapshot(snapshot_id: str): Snapshot
    }
    class Snapshot {
        +scope: Scope
        +schema_version: str
        +data: dict
        +app_data: dict
        +validate()
    }
    class Storage {
        <<interface>>
        +read(key: str)
        +write(key: str, data: bytes)
    }
    SnapshotSessionManager --> Storage : uses
    SnapshotSessionManager --> Snapshot : manages
```
**Diagram: `SnapshotSessionManager` Component Architecture**  
**Sources:** `[strands-py/src/strands/session/snapshot_session_manager.py:1-48]`, `[strands-py/src/strands/types/_snapshot.py:42-78]()`

## Checkpoint System

The experimental `Checkpoint` system `[strands-py/src/strands/experimental/checkpoint/checkpoint.py:1-30]()` provides a mechanism for pausing and resuming agent execution at specific points within the ReAct loop.

### Checkpoint Positions
1.  **`after_model`**: Indicates the model returned a `tool_use` instruction, prior to tool execution `[strands-py/src/strands/experimental/checkpoint/checkpoint.py:9-9]()`.
2.  **`after_tools`**: Indicates tools have finished execution and results are available, prior to the subsequent model call `[strands-py/src/strands/experimental/checkpoint/checkpoint.py:10-10]()`.

### Checkpoint Lifecycle
*   **Pausing**: When checkpointing is active, reaching a designated position emits an `EventLoopStopEvent` `[strands-py/src/strands/types/_events.py:209-210]()` with `stop_reason="checkpoint"`.
*   **Resuming**: Passing the `Checkpoint` object back to the agent invocation resumes the loop from the exact saved state and position.

```mermaid
graph TD
    A["Agent.invoke()"] --> B{"Checkpointing Enabled?"}
    B -- "Yes" --> C["event_loop_cycle"]
    C --> D{"Model Output"}
    D -- "tool_use" --> E{"Position: 'after_model'"}
    E -- "Stop?" --> F["Emit EventLoopStopEvent"]
    F --> G["AgentResult(stop_reason='checkpoint')"]
    G -- "Resume with Checkpoint" --> C
```
**Diagram: Checkpoint Flow**  
**Sources:** `[strands-py/src/strands/agent/agent.py:152-400]`, `[strands-py/src/strands/experimental/checkpoint/checkpoint.py:1-30]()`

---

# Page: Storage Backends & Search

# Storage Backends & Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/docs/MCP_CLIENT_ARCHITECTURE.md](strands-py/docs/MCP_CLIENT_ARCHITECTURE.md)
- [strands-py/src/strands/storage/in_memory_storage.py](strands-py/src/strands/storage/in_memory_storage.py)
- [strands-py/src/strands/storage/local_file_storage.py](strands-py/src/strands/storage/local_file_storage.py)
- [strands-py/src/strands/storage/s3_storage.py](strands-py/src/strands/storage/s3_storage.py)
- [strands-py/src/strands/storage/search/__init__.py](strands-py/src/strands/storage/search/__init__.py)
- [strands-py/src/strands/storage/search/bm25.py](strands-py/src/strands/storage/search/bm25.py)
- [strands-py/src/strands/storage/search/keyword.py](strands-py/src/strands/storage/search/keyword.py)
- [strands-py/src/strands/storage/search/types.py](strands-py/src/strands/storage/search/types.py)
- [strands-py/src/strands/storage/storage.py](strands-py/src/strands/storage/storage.py)
- [strands-py/src/strands/vended_memory_stores/file_memory_store/store.py](strands-py/src/strands/vended_memory_stores/file_memory_store/store.py)
- [strands-py/tests/strands/storage/search/test_bm25.py](strands-py/tests/strands/storage/search/test_bm25.py)
- [strands-py/tests/strands/storage/search/test_keyword.py](strands-py/tests/strands/storage/search/test_keyword.py)
- [strands-py/tests/strands/storage/test_in_memory_storage.py](strands-py/tests/strands/storage/test_in_memory_storage.py)
- [strands-py/tests/strands/storage/test_local_file_storage.py](strands-py/tests/strands/storage/test_local_file_storage.py)
- [strands-py/tests/strands/storage/test_s3_storage.py](strands-py/tests/strands/storage/test_s3_storage.py)
- [strands-py/tests/strands/storage/test_storage.py](strands-py/tests/strands/storage/test_storage.py)
- [strands-py/tests/strands/vended_memory_stores/file_memory_store/test_store.py](strands-py/tests/strands/vended_memory_stores/file_memory_store/test_store.py)
- [strands-ts/src/session/__tests__/snapshot-storage-adapter.test.ts](strands-ts/src/session/__tests__/snapshot-storage-adapter.test.ts)
- [strands-ts/src/session/snapshot-storage-adapter.ts](strands-ts/src/session/snapshot-storage-adapter.ts)
- [strands-ts/src/storage/__tests__/local-file-storage.test.node.ts](strands-ts/src/storage/__tests__/local-file-storage.test.node.ts)
- [strands-ts/src/storage/in-memory-storage.ts](strands-ts/src/storage/in-memory-storage.ts)
- [strands-ts/src/storage/local-file-storage.ts](strands-ts/src/storage/local-file-storage.ts)
- [strands-ts/src/storage/s3-storage.ts](strands-ts/src/storage/s3-storage.ts)
- [strands-ts/src/storage/search/__tests__/keyword.test.ts](strands-ts/src/storage/search/__tests__/keyword.test.ts)
- [strands-ts/src/storage/search/__tests__/qmd.test.node.ts](strands-ts/src/storage/search/__tests__/qmd.test.node.ts)
- [strands-ts/src/storage/search/index.ts](strands-ts/src/storage/search/index.ts)
- [strands-ts/src/storage/search/keyword.ts](strands-ts/src/storage/search/keyword.ts)
- [strands-ts/src/storage/search/qmd.ts](strands-ts/src/storage/search/qmd.ts)
- [strands-ts/src/storage/search/types.ts](strands-ts/src/storage/search/types.ts)
- [strands-ts/src/storage/storage.ts](strands-ts/src/storage/storage.ts)
- [strands-ts/src/vended-memory-stores/file-memory-store/__tests__/file-memory-store.test.node.ts](strands-ts/src/vended-memory-stores/file-memory-store/__tests__/file-memory-store.test.node.ts)
- [strands-ts/src/vended-memory-stores/file-memory-store/index.ts](strands-ts/src/vended-memory-stores/file-memory-store/index.ts)
- [strands-ts/src/vended-memory-stores/file-memory-store/store.ts](strands-ts/src/vended-memory-stores/file-memory-store/store.ts)
- [strands-ts/test/integ/qmd-search-strategy.test.node.ts](strands-ts/test/integ/qmd-search-strategy.test.node.ts)

</details>



The storage abstraction provides a unified interface for persisting raw bytes under string keys across both `strands-py` and `strands-ts`. It decouples agent session states, snapshots, caches, and memory stores from specific underlying I/O mediums. Coupled with pluggable search strategies (such as lexical keyword matching and BM25 full-text indexing via QMD), the storage layer enables efficient retrieval for context offloaders and memory management subsystems.

---

## 1. Unified Storage Abstraction & Protocols

The core protocol defines a minimal, four-operation contract (`write`, `read`, `delete`, `list`) over opaque byte arrays (`bytes` in Python, `Uint8Array` in TypeScript), alongside optional search capabilities.

### The `Storage` Protocol / Interface
The `Storage` protocol uses type parameters `ListQuery` and `SearchQuery` (defaulting to `str` / `string`) to support both simple prefix queries and advanced backend-specific query objects.

```python
# Python Storage Protocol definition
@runtime_checkable
class Storage(Protocol[ListQuery, SearchQuery]):
    async def write(self, key: str, data: bytes) -> None: ...
    async def read(self, key: str) -> bytes | None: ...
    async def delete(self, key: str) -> None: ...
    async def list(self, query: ListQuery) -> builtins.list[str]: ...
    async def search(self, query: SearchQuery) -> builtins.list[StorageSearchResult]: ...
    def namespace(self, prefix: str) -> Storage: ...
```
*Sources: [strands-py/src/strands/storage/storage.py:105-192](), [strands-ts/src/storage/storage.ts:108-173]()*

### Key Normalization & Security
Path-based backends validate and normalize storage keys to prevent path traversal attacks and ensure consistent separation. The normalization utilities collapse runs of `/`, strip leading/trailing slashes, reject backslashes, and forbid `..` segments.

```typescript
// TypeScript key normalization logic
export function normalizeKey(key: string): string {
  if (key.includes('\\')) {
    throw new StorageError(`Invalid storage key '${key}': backslashes are not allowed`)
  }
  const segments = key.split('/').filter(Boolean)
  if (segments.length === 0) {
    throw new StorageError('Storage key must not be empty')
  }
  if (segments.includes('..')) {
    throw new StorageError(`Invalid storage key '${key}': '..' path segments are not allowed`)
  }
  return segments.join('/')
}
```
*Sources: [strands-py/src/strands/storage/storage.py:50-101](), [strands-ts/src/storage/storage.ts:33-70]()*

---

## 2. Storage Backend Implementations

The SDKs ship with three built-in production-ready storage backends: `InMemoryStorage`, `LocalFileStorage`, and `S3Storage`.

| Backend | Persistence | Concurrency / Thread Safety | Primary Use Case |
| :--- | :--- | :--- | :--- |
| `InMemoryStorage` | Ephemeral (Process-lifetime) | `threading.Lock` (Python) / Map (TS) | Testing, serverless ephemeral execution |
| `LocalFileStorage` | Host Filesystem | Atomic tmp-file write + rename | Local agent projects, CLI sessions |
| `S3Storage` | Amazon S3 | Thread/Async worker dispatch | Distributed cloud deployments, multi-node agents |

### InMemoryStorage
`InMemoryStorage` stores buffers inside an in-memory dictionary or `Map`. It exposes an internal ephemeral sentinel (`_EPHEMERAL` / `EPHEMERAL`) allowing components like session managers to detect non-durable stores.

```python
class InMemoryStorage:
    _ephemeral = _EPHEMERAL
    def __init__(self, *, search_strategy: SearchStrategy[InMemoryStorage] | None = None) -> None:
        self._store: dict[str, bytes] = {}
        self._lock = threading.Lock()
        self._search_strategy = search_strategy
```
*Sources: [strands-py/src/strands/storage/in_memory_storage.py:18-47](), [strands-ts/src/storage/in-memory-storage.ts:28-40]()*

### LocalFileStorage
`LocalFileStorage` maps key `/` segments to local directory paths under a `baseDir`. To protect against partial writes during crashes, host filesystem writes use an atomic strategy: writing to a unique temporary file sibling (`.__strands_tmp_*`) followed by an atomic `rename` / `os.replace`. When bound to a `Sandbox` via `forSandbox()`, operations are routed through the sandbox interface.

```typescript
// LocalFileStorage atomic write implementation
const { randomUUID } = await import('node:crypto')
tmpPath = `${path}.__strands_tmp_${randomUUID()}`
await writeFile(tmpPath, data)
await rename(tmpPath, path)
```
*Sources: [strands-py/src/strands/storage/local_file_storage.py:24-152](), [strands-ts/src/storage/local-file-storage.ts:38-111]()*

### S3Storage
`S3Storage` persists entries as objects in an Amazon S3 bucket. The underlying AWS SDK (`boto3` in Python, `@aws-sdk/client-s3` in TypeScript) is loaded lazily on first operation to eliminate initialization overhead when S3 is unused. Pagination during `list()` operations is handled automatically up to `1000` keys per page using continuation tokens.

```python
# Python S3 listing pagination loop
while True:
    kwargs = {"Bucket": self._bucket, "Prefix": s3_prefix, "MaxKeys": _S3_PAGE_SIZE}
    if continuation_token:
        kwargs["ContinuationToken"] = continuation_token
    response = client.list_objects_v2(**kwargs)
    ...
    if not response.get("IsTruncated"):
        break
    continuation_token = response.get("NextContinuationToken")
```
*Sources: [strands-py/src/strands/storage/s3_storage.py:19-192](), [strands-ts/src/storage/s3-storage.ts:37-168]()*

---

## 3. Namespacing & Scoped Views

Storage instances support logical sub-scoping via `namespace(prefix)`. A namespaced view prepends a fixed path prefix to all operations while stripping it from listing results. 

```mermaid
graph TD
    A["Storage.namespace('sessions')"] --> B["_NamespacedStorage"]
    B --> C["write('abc/state.json')"]
    C --> D["UnderlyingStorage.write('sessions/abc/state.json')"]
    B --> E["list('')"]
    E --> F["UnderlyingStorage.list('sessions/')"]
    F --> G["Strip 'sessions/' prefix from keys"]
```
*Sources: [strands-py/src/strands/storage/storage.py:105-180](), [strands-py/tests/strands/storage/test_storage.py:85-155]()*

---

## 4. Search Strategies

Storage backends support pluggable search strategies via the `SearchStrategy` interface. When a strategy is provided, `write()` hooks into indexing, and `search()` delegates relevance ranking.

### Keyword Search Strategy
The default `KeywordSearchStrategy` tokenizes text, removes stop words, and computes token overlap scores across stored items.

### QmdSearchStrategy (BM25 Full-Text Search)
For `LocalFileStorage`, the SDKs provide `QmdSearchStrategy` (aliased as `Bm25SearchStrategy`), which leverages SQLite and BM25 term frequency-inverse document frequency (TF-IDF) scoring via `@tobilu/qmd`.

```typescript
export class QmdSearchStrategy implements SearchStrategy<LocalFileStorage> {
  async search(storage: LocalFileStorage, query: string): Promise<StorageSearchResult[]> {
    const store = await this._ensureStore(storage)
    await store.update()
    const ftsQuery = buildQuery(query)
    if (!ftsQuery) return []
    const results = await store.searchLex(ftsQuery)
    return results.map((result) => ({
      key: result.displayPath.slice(COLLECTION_PREFIX.length),
      score: Math.abs(result.score) / (1 + Math.abs(result.score)),
    }))
  }
}
```
*Sources: [strands-ts/src/storage/search/qmd.ts:42-74]()*

---

## 5. Architecture & Domain Mapping

The following diagrams bridge natural language concepts to their concrete codebase entities across Python and TypeScript implementations.

### Diagram: Storage Hierarchy & Abstraction Mapping
```mermaid
graph TD
    NL_Interface["Unified Storage Contract"] --> Code_Storage["Storage Protocol / Interface"]
    NL_Memory["In-Memory Store"] --> Code_InMemory["InMemoryStorage class"]
    NL_File["Local Filesystem Store"] --> Code_File["LocalFileStorage class"]
    NL_Cloud["Cloud Object Store"] --> Code_S3["S3Storage class"]
    
    Code_Storage --> Code_InMemory
    Code_Storage --> Code_File
    Code_Storage --> Code_S3

    Code_File --> Code_Sandbox["Sandbox Integration via for_sandbox()"]
    Code_InMemory --> Code_Ephemeral["EPHEMERAL / _EPHEMERAL sentinel"]
```
*Sources: [strands-py/src/strands/storage/storage.py:105-180](), [strands-py/src/strands/storage/local_file_storage.py:87-113](), [strands-ts/src/storage/local-file-storage.ts:68-71]()*

### Diagram: Search Strategy Resolution & Execution Flow
```mermaid
graph TD
    NL_SearchReq["Natural Language Query"] --> Code_SearchCall["Storage.search(query)"]
    Code_SearchCall --> Code_CheckStrategy{{"search_strategy is defined?"}}
    Code_CheckStrategy -- Yes --> Code_StratExec["Strategy.search(storage, query)"]
    Code_CheckStrategy -- No --> Code_KeywordFallback["KeywordSearchStrategy.search()"]
    
    Code_StratExec --> Code_Qmd["QmdSearchStrategy / Bm25SearchStrategy"]
    Code_Qmd --> Code_SQLite["SQLite BM25 Inverted Index"]
    
    Code_KeywordFallback --> Code_TokenOverlap["Token Overlap Scoring"]
```
*Sources: [strands-py/src/strands/storage/in_memory_storage.py:115-130](), [strands-ts/src/storage/search/qmd.ts:63-73]()*, [strands-ts/src/storage/in-memory-storage.ts:108-114]()

---

# Page: Memory Manager & Memory Stores

# Memory Manager & Memory Stores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/injection/types.py](strands-py/src/strands/injection/types.py)
- [strands-py/src/strands/memory/extraction/coordinator.py](strands-py/src/strands/memory/extraction/coordinator.py)
- [strands-py/src/strands/memory/extraction/model_extractor.py](strands-py/src/strands/memory/extraction/model_extractor.py)
- [strands-py/src/strands/memory/extraction/types.py](strands-py/src/strands/memory/extraction/types.py)
- [strands-py/src/strands/memory/memory_manager.py](strands-py/src/strands/memory/memory_manager.py)
- [strands-py/src/strands/memory/types.py](strands-py/src/strands/memory/types.py)
- [strands-py/src/strands/session/s3_session_manager.py](strands-py/src/strands/session/s3_session_manager.py)
- [strands-py/src/strands/vended_memory_stores/__init__.py](strands-py/src/strands/vended_memory_stores/__init__.py)
- [strands-py/src/strands/vended_memory_stores/bedrock_knowledge_base/__init__.py](strands-py/src/strands/vended_memory_stores/bedrock_knowledge_base/__init__.py)
- [strands-py/src/strands/vended_memory_stores/bedrock_knowledge_base/store.py](strands-py/src/strands/vended_memory_stores/bedrock_knowledge_base/store.py)
- [strands-py/src/strands/vended_memory_stores/bedrock_knowledge_base/types.py](strands-py/src/strands/vended_memory_stores/bedrock_knowledge_base/types.py)
- [strands-py/src/strands/vended_memory_stores/test_memory_store/__init__.py](strands-py/src/strands/vended_memory_stores/test_memory_store/__init__.py)
- [strands-py/src/strands/vended_memory_stores/test_memory_store/store.py](strands-py/src/strands/vended_memory_stores/test_memory_store/store.py)
- [strands-py/src/strands/vended_memory_stores/test_memory_store/types.py](strands-py/src/strands/vended_memory_stores/test_memory_store/types.py)
- [strands-py/src/strands/vended_plugins/context_injector/__init__.py](strands-py/src/strands/vended_plugins/context_injector/__init__.py)
- [strands-py/tests/strands/injection/__init__.py](strands-py/tests/strands/injection/__init__.py)
- [strands-py/tests/strands/memory/test_extraction.py](strands-py/tests/strands/memory/test_extraction.py)
- [strands-py/tests/strands/memory/test_memory_manager.py](strands-py/tests/strands/memory/test_memory_manager.py)
- [strands-py/tests/strands/memory/test_model_extractor.py](strands-py/tests/strands/memory/test_model_extractor.py)
- [strands-py/tests/strands/memory/test_telemetry.py](strands-py/tests/strands/memory/test_telemetry.py)
- [strands-py/tests/strands/session/test_s3_session_manager.py](strands-py/tests/strands/session/test_s3_session_manager.py)
- [strands-py/tests/strands/vended_memory_stores/__init__.py](strands-py/tests/strands/vended_memory_stores/__init__.py)
- [strands-py/tests/strands/vended_memory_stores/bedrock_knowledge_base/__init__.py](strands-py/tests/strands/vended_memory_stores/bedrock_knowledge_base/__init__.py)
- [strands-py/tests/strands/vended_memory_stores/bedrock_knowledge_base/test_store.py](strands-py/tests/strands/vended_memory_stores/bedrock_knowledge_base/test_store.py)
- [strands-py/tests/strands/vended_memory_stores/test_memory_store/__init__.py](strands-py/tests/strands/vended_memory_stores/test_memory_store/__init__.py)
- [strands-py/tests/strands/vended_memory_stores/test_memory_store/test_store.py](strands-py/tests/strands/vended_memory_stores/test_memory_store/test_store.py)
- [strands-py/tests_integ/memory/__init__.py](strands-py/tests_integ/memory/__init__.py)
- [strands-py/tests_integ/memory/_bedrock_kb_test_helpers.py](strands-py/tests_integ/memory/_bedrock_kb_test_helpers.py)
- [strands-py/tests_integ/memory/test_bedrock_knowledge_base_memory_manager.py](strands-py/tests_integ/memory/test_bedrock_knowledge_base_memory_manager.py)
- [strands-py/tests_integ/memory/test_bedrock_knowledge_base_store.py](strands-py/tests_integ/memory/test_bedrock_knowledge_base_store.py)
- [strands-ts/src/memory/__tests__/memory-manager.test.ts](strands-ts/src/memory/__tests__/memory-manager.test.ts)
- [strands-ts/src/memory/__tests__/memory-tracing.test.ts](strands-ts/src/memory/__tests__/memory-tracing.test.ts)
- [strands-ts/src/memory/extraction/__tests__/extraction.test.ts](strands-ts/src/memory/extraction/__tests__/extraction.test.ts)
- [strands-ts/src/memory/extraction/__tests__/model-extractor.test.ts](strands-ts/src/memory/extraction/__tests__/model-extractor.test.ts)
- [strands-ts/src/memory/extraction/coordinator.ts](strands-ts/src/memory/extraction/coordinator.ts)
- [strands-ts/src/memory/extraction/model-extractor.ts](strands-ts/src/memory/extraction/model-extractor.ts)
- [strands-ts/src/memory/extraction/types.ts](strands-ts/src/memory/extraction/types.ts)
- [strands-ts/src/memory/memory-manager.ts](strands-ts/src/memory/memory-manager.ts)
- [strands-ts/src/memory/types.ts](strands-ts/src/memory/types.ts)
- [strands-ts/src/vended-memory-stores/bedrock-knowledge-base/__tests__/bedrock-knowledge-base-store.test.node.ts](strands-ts/src/vended-memory-stores/bedrock-knowledge-base/__tests__/bedrock-knowledge-base-store.test.node.ts)
- [strands-ts/src/vended-memory-stores/bedrock-knowledge-base/index.ts](strands-ts/src/vended-memory-stores/bedrock-knowledge-base/index.ts)
- [strands-ts/src/vended-memory-stores/bedrock-knowledge-base/store.ts](strands-ts/src/vended-memory-stores/bedrock-knowledge-base/store.ts)
- [strands-ts/src/vended-memory-stores/test-memory-store/__tests__/test-memory-store.test.node.ts](strands-ts/src/vended-memory-stores/test-memory-store/__tests__/test-memory-store.test.node.ts)
- [strands-ts/src/vended-memory-stores/test-memory-store/index.ts](strands-ts/src/vended-memory-stores/test-memory-store/index.ts)
- [strands-ts/src/vended-memory-stores/test-memory-store/store.ts](strands-ts/src/vended-memory-stores/test-memory-store/store.ts)
- [strands-ts/test/integ/memory/bedrock-knowledge-base-store.test.node.ts](strands-ts/test/integ/memory/bedrock-knowledge-base-store.test.node.ts)

</details>



## Purpose and Scope
This page details the memory management architecture within the Strands Agents SDK (`strands-py` and `strands-ts`). It covers the `MemoryManager` abstraction, the asynchronous memory extraction pipeline (`ExtractionCoordinator`, `ModelExtractor`, triggers), vended memory stores (`BedrockKnowledgeBaseStore`, `TestMemoryStore`), context injection middleware, and memory telemetry.

---

## 1. MemoryManager Abstraction

The `MemoryManager` class inherits from `Plugin` and acts as the central coordinator for cross-session agent memory [strands-py/src/strands/memory/memory_manager.py:72](), [strands-ts/src/memory/memory-manager.ts:87](). It manages multiple `MemoryStore` backends, handles tool registration (`search_memory` and `add_memory`), configures context injection, and integrates extraction hooks into the agent lifecycle.

During initialization, `MemoryManager` validates that all store names are unique, verifies that writable stores implement valid write sinks (`add` or `add_messages`), and resolves extraction configurations [strands-py/src/strands/memory/memory_manager.py:119-154](), [strands-ts/src/memory/memory-manager.ts:110-150]().

```typescript
export interface MemoryStore extends MemoryStoreConfig {
  readonly writable: boolean
  search(query: string, options?: SearchOptions): Promise<MemoryEntry[]>
  add?(content: string, metadata?: Record<string, JSONValue>): Promise<unknown>
  addMessages?(messages: MessageData[], context?: AddMessagesContext): Promise<unknown>
}
```
[strands-ts/src/memory/types.ts:101-144]()

The core interfaces governing memory operations include:
- `MemoryEntry`: Represents a single retrieved or stored item containing `content`, optional `storeName`, and `metadata` [strands-py/src/strands/memory/types.py:25-36](), [strands-ts/src/memory/types.ts:10-21]().
- `MemorySearchOptions`: Extends `SearchOptions` to allow filtering queries to specific `stores` by name [strands-py/src/strands/memory/types.py:70-80]().
- `MemoryAddOptions`: Specifies target `stores` and `metadata` for write operations [strands-py/src/strands/memory/types.py:83-94]().

### Memory Injection Middleware
Memory injection intercepts model invocations via `_create_injection_middleware` to prepend relevant memory entries into the context window without modifying durable conversation history [strands-py/src/strands/memory/memory_manager.py:411-415](), [strands-ts/src/memory/memory-manager.ts:23]().

```mermaid
graph TD
    UserQuery[""User Input & Conversation""] --> InvokeStage[""InvokeModelStage""]
    InvokeStage --> InjectionMiddleware[""_create_injection_middleware()""]
    InjectionMiddleware --> QueryDerivation[""InjectionQueryCallback (Derives Query)""]
    QueryDerivation --> ManagerSearch[""MemoryManager.search()""]
    ManagerSearch --> StoreSearch[""MemoryStore.search()""]
    StoreSearch --> FormatEntries[""InjectionFormatCallback (Renders Entries)""]
    FormatEntries --> PrependPrompt[""Prepend to Model Prompt""]
    PrependPrompt --> ModelCall[""Model Provider Execution""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class UserQuery,InvokeStage,InjectionMiddleware,QueryDerivation,ManagerSearch,StoreSearch,FormatEntries,PrependPrompt,ModelCall default;
```
**Title: Natural Language to Code Entity Mapping: Memory Search and Context Injection**
Sources: [strands-py/src/strands/memory/memory_manager.py:411-415](), [strands-py/src/strands/memory/types.py:121-171](), [strands-ts/src/memory/memory-manager.ts:23]()

Sources: [strands-py/src/strands/memory/memory_manager.py:72-156](), [strands-py/src/strands/memory/types.py:25-96](), [strands-ts/src/memory/memory-manager.ts:87-151](), [strands-ts/src/memory/types.ts:10-144]()

---

## 2. Memory Extraction Pipeline

The memory extraction subsystem monitors conversation turns and automatically distills durable facts or conversation batches into configured `MemoryStore` instances.

### Extraction Components
- `ExtractionCoordinator`: Binds to the agent's `MessageAddedEvent` hook, evaluates triggers, batches messages, and coordinates writes [strands-py/src/strands/memory/extraction/coordinator.py](), [strands-ts/src/memory/extraction/coordinator.ts]().
- `ExtractionTrigger`: Self-attaching event triggers such as `InvocationTrigger` and `IntervalTrigger` that determine when extraction occurs [strands-py/src/strands/memory/extraction/types.py:101-125](), [strands-ts/src/memory/extraction/types.ts]().
- `ModelExtractor`: Uses the agent's model to distill unstructured text into discrete `ExtractionResult` objects when a store implements `add` [strands-py/src/strands/memory/extraction/model_extractor.py](), [strands-ts/src/memory/extraction/model-extractor.ts]().
- `MemoryMessageFilter`: Strips specified content block types (e.g., `toolUse`, `toolResult`) prior to extraction [strands-py/src/strands/memory/extraction/types.py:72-84]().

```mermaid
graph TD
    AgentAppend[""Agent.append_message()""] --> MsgEvent[""MessageAddedEvent""]
    MsgEvent --> CoordHook[""ExtractionCoordinator.on_message_added()""]
    CoordHook --> EvalTriggers[""ExtractionTrigger.attach()""]
    EvalTriggers --> CheckExtractor{""Has Extractor?""}
    CheckExtractor -- "Yes (Model Extractor)" --> ModelExtract[""ModelExtractor.extract()""]
    ModelExtract --> StoreAdd[""MemoryStore.add()""]
    CheckExtractor -- "No (Server-side)" --> StoreAddMsgs[""MemoryStore.addMessages()""]
    StoreAdd --> Persisted[""Durable Memory Backend""]
    StoreAddMsgs --> Persisted

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class AgentAppend,MsgEvent,CoordHook,EvalTriggers,CheckExtractor,ModelExtract,StoreAdd,StoreAddMsgs,Persisted default;
```
**Title: Natural Language to Code Entity Mapping: Extraction Pipeline Execution**
Sources: [strands-py/src/strands/memory/extraction/types.py:72-125](), [strands-py/src/strands/memory/extraction/coordinator.py](), [strands-ts/src/memory/extraction/coordinator.ts]()

Sources: [strands-py/src/strands/memory/extraction/types.py:1-149](), [strands-ts/src/memory/extraction/types.ts]()

---

## 3. Bedrock Knowledge Base Store

The `BedrockKnowledgeBaseStore` integrates Amazon Bedrock Knowledge Bases as a `MemoryStore` backend, supporting semantic search via `Retrieve` (`RetrieveCommand`) and document ingestion via `IngestKnowledgeBaseDocuments` (`IngestKnowledgeBaseDocumentsCommand`) [strands-py/src/strands/vended_memory_stores/bedrock_knowledge_base/store.py:1-94](), [strands-ts/src/vended-memory-stores/bedrock-knowledge-base/store.ts:1-135]().

### Configuration & Data Source Types
- `CUSTOM`: Ingests inline text directly with attributes attached as inline metadata [strands-py/src/strands/vended_memory_stores/bedrock_knowledge_base/types.py:63-66]().
- `S3`: Uploads content objects to an S3 bucket and generates `.metadata.json` sidecar files for attribute filtering [strands-py/src/strands/vended_memory_stores/bedrock_knowledge_base/types.py:18-47]().
- `OTHER`: Read-only backends (Confluence, Salesforce, SQL) that synchronize externally [strands-py/src/strands/vended_memory_stores/bedrock_knowledge_base/types.py:68-70]().

```mermaid
graph TD
    Init[""BedrockKnowledgeBaseStore.__init__()""] --> DetectKB[""GetKnowledgeBaseCommand (Detect Type)""]
    DetectKB --> ResolvedType[""MANAGED / VECTOR / KENDRA / SQL""]
    
    SearchCall[""MemoryManager.search()""] --> StoreSearch[""BedrockKnowledgeBaseStore.search()""]
    StoreSearch --> RetrieveCmd[""RetrieveCommand / AgentsforBedrockRuntimeClient""]
    
    AddCall[""MemoryManager.add()""] --> StoreAdd[""BedrockKnowledgeBaseStore.add()""]
    StoreAdd --> CustType{""Data Source Type?""}
    CustType -- "CUSTOM" --> IngestInline[""IngestKnowledgeBaseDocumentsCommand (Inline)""]
    CustType -- "S3" --> UploadS3[""S3Client.put_object (Content & Sidecar)""]
    UploadS3 --> IngestS3[""IngestKnowledgeBaseDocumentsCommand (S3 Object)""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class Init,DetectKB,ResolvedType,SearchCall,StoreSearch,RetrieveCmd,AddCall,StoreAdd,CustType,IngestInline,UploadS3,IngestS3 default;
```
**Title: Bedrock Knowledge Base Store Architecture and Flow**
Sources: [strands-py/src/strands/vended_memory_stores/bedrock_knowledge_base/store.py:1-155](), [strands-py/src/strands/vended_memory_stores/bedrock_knowledge_base/types.py:18-97](), [strands-ts/src/vended-memory-stores/bedrock-knowledge-base/store.ts:1-135]()

Sources: [strands-py/src/strands/vended_memory_stores/bedrock_knowledge_base/store.py:1-596](), [strands-py/src/strands/vended_memory_stores/bedrock_knowledge_base/types.py:1-158](), [strands-ts/src/vended-memory-stores/bedrock-knowledge-base/store.ts:1-740]()

---

## 4. File & Test Memory Stores

The `TestMemoryStore` provides a zero-infrastructure, file-backed or ephemeral `MemoryStore` implementation designed for unit testing and local prototyping [strands-py/src/strands/vended_memory_stores/test_memory_store/store.py:1-92]().

### Implementation Details
- **Storage Backend**: Backed by the unified `Storage` abstraction (`LocalFileStorage` when `persist=True`, `InMemoryStorage` when `persist=False`) [strands-py/src/strands/vended_memory_stores/test_memory_store/store.py:119-141]().
- **Lexical Search**: Employs keyword token-overlap scoring (`token_overlap_score`, `tokenize`) to rank results by relevance rather than semantic embedding [strands-py/src/strands/vended_memory_stores/test_memory_store/store.py:21-65]().
- **Concurrency**: Utilizes an `asyncio.Lock` bound per-event loop to serialize read-modify-write persistence cycles [strands-py/src/strands/vended_memory_stores/test_memory_store/store.py:143-149]().

Sources: [strands-py/src/strands/vended_memory_stores/test_memory_store/store.py:1-302](), [strands-ts/src/vended-memory-stores/test-memory-store/store.ts:1-39]()

---

## 5. Memory Telemetry & Observability

Memory operations emit OpenTelemetry traces via shared `Tracer` utilities [strands-py/src/strands/memory/memory_manager.py:10], [strands-ts/src/memory/memory-manager.ts:26-108](). 
- `MemoryManager` records spans around searches, programmatic additions, and tool executions.
- `ExtractionCoordinator` traces background extraction runs, tracking success/failure states and backoff probes.

Sources: [strands-py/src/strands/memory/memory_manager.py:10-17](), [strands-ts/src/memory/memory-manager.ts:26-108]()

---

# Page: Observability & Telemetry

# Observability & Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/agent/agent.py](strands-py/src/strands/agent/agent.py)
- [strands-py/src/strands/agent/agent_result.py](strands-py/src/strands/agent/agent_result.py)
- [strands-py/src/strands/experimental/checkpoint/checkpoint.py](strands-py/src/strands/experimental/checkpoint/checkpoint.py)
- [strands-py/src/strands/telemetry/metrics.py](strands-py/src/strands/telemetry/metrics.py)
- [strands-py/src/strands/telemetry/tracer.py](strands-py/src/strands/telemetry/tracer.py)
- [strands-py/tests/strands/agent/test_agent.py](strands-py/tests/strands/agent/test_agent.py)
- [strands-py/tests/strands/agent/test_agent_result.py](strands-py/tests/strands/agent/test_agent_result.py)
- [strands-py/tests/strands/experimental/checkpoint/test_checkpoint.py](strands-py/tests/strands/experimental/checkpoint/test_checkpoint.py)
- [strands-py/tests/strands/telemetry/test_metrics.py](strands-py/tests/strands/telemetry/test_metrics.py)
- [strands-py/tests/strands/telemetry/test_tracer.py](strands-py/tests/strands/telemetry/test_tracer.py)
- [strands-ts/src/models/__tests__/streaming.test.ts](strands-ts/src/models/__tests__/streaming.test.ts)
- [strands-ts/src/models/streaming.ts](strands-ts/src/models/streaming.ts)
- [strands-ts/src/telemetry/__tests__/tracer.test.node.ts](strands-ts/src/telemetry/__tests__/tracer.test.node.ts)
- [strands-ts/src/telemetry/tracer.ts](strands-ts/src/telemetry/tracer.ts)

</details>



The observability and telemetry subsystem across both the Python (`strands-py`) and TypeScript (`strands-ts`) SDKs provides unified tracing, metrics collection, and structured logging. Designed around OpenTelemetry (OTel) standards, the architecture monitors agent loops, model invocations, tool executions, and memory operations while maintaining zero-overhead local trace structures for immediate programmatic access [strands-py/src/strands/telemetry/tracer.py:1-5](), [strands-ts/src/telemetry/tracer.ts:140-164]().

As a parent page, this document provides a high-level overview of tracing principles, token accounting, and metrics components. For deep-dive specifications, see the child pages:
- **[TypeScript Telemetry (Tracer, Meter, Logging)](#9.1)**
- **[Python Telemetry & Metrics](#9.2)**

---

## Observability Architecture & Flow

The system captures telemetry signals at core execution boundaries. When an agent processes input, the event loop interacts with `Tracer` to propagate OTel spans and with `EventLoopMetrics` / `MetricsClient` to accumulate token usage and duration histograms [strands-py/src/strands/agent/agent.py:171-182](), [strands-py/src/strands/telemetry/metrics.py:108-154]().

Title: Telemetry Data Flow Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Agent Invocation"] --> NL2["Model Reasoning & Tool Execution"]
        NL2 --> NL3["Execution Results & Metrics"]
    end

    subgraph "Code Entity Space"
        CE1["Agent (strands-py/src/strands/agent/agent.py)"] --> CE2["Tracer (strands-py/src/strands/telemetry/tracer.py)"]
        CE1 --> CE3["EventLoopMetrics (strands-py/src/strands/telemetry/metrics.py)"]
        CE2 --> CE4["AgentTrace (strands-ts/src/telemetry/tracer.ts)"]
        CE3 --> CE5["MetricsClient (strands-py/src/strands/telemetry/metrics.py)"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE5
```
Sources: [strands-py/src/strands/agent/agent.py:171-182](), [strands-py/src/strands/telemetry/tracer.py:84-115](), [strands-py/src/strands/telemetry/metrics.py:108-183](), [strands-ts/src/telemetry/tracer.ts:82-101]()

---

## TypeScript Telemetry Overview

The TypeScript SDK telemetry stack centers around the `Tracer` class, which manages OpenTelemetry context propagation and constructs lightweight, in-memory `AgentTrace` trees [strands-ts/src/telemetry/tracer.ts:155-168](). These local traces are returned directly in `AgentResult.traces` for runtime analysis independent of external OTLP exporters [strands-ts/src/telemetry/tracer.ts:140-164]().

Key capabilities managed by `Tracer` and `Meter` in TypeScript include:
- Spans for agent invocations (`startAgentSpan`), model calls (`startModelInvokeSpan`), and tool executions (`startToolCallSpan`) [strands-ts/src/telemetry/tracer.ts:63]()
- Support for experimental `gen_ai.*` semantic conventions via `OTEL_SEMCONV_STABILITY_OPT_IN` [strands-ts/src/telemetry/tracer.ts:171-181]()
- Local performance metrics tracking cycle counts, token usage, and tool durations [strands-ts/src/telemetry/meter.ts:166-222]()

For complete implementation details, configuration flags, and structured logging, refer to **[TypeScript Telemetry (Tracer, Meter, Logging)](#9.1)**.

Sources: [strands-ts/src/telemetry/tracer.ts:140-194]()

---

## Python Telemetry & Metrics Overview

The Python SDK wraps OpenTelemetry trace APIs within the `Tracer` class to record span hierarchies across tool execution and model generation [strands-py/src/strands/telemetry/tracer.py:83-110](). 

Title: Telemetry Component Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Tracing"] --> B["Token Accounting"]
        B --> C["Semantic Redaction"]
    end

    subgraph "Code Entity Space"
        D["Tracer.startAgentSpan (strands-ts/src/telemetry/tracer.ts)"] --> E["Usage (strands-py/src/strands/telemetry/metrics.py)"]
        E --> F["_parse_semconv_opt_in (strands-py/src/strands/telemetry/tracer.py)"]
    end
```
Sources: [strands-ts/src/telemetry/tracer.ts:63-82](), [strands-py/src/strands/telemetry/metrics.py:184-197](), [strands-py/src/strands/telemetry/tracer.py:141-149]()

Key capabilities in Python include:
- **Token Accounting**: Handled via `Usage` and `_total_prompt_tokens()`, accounting for cached and uncached input tokens [strands-py/src/strands/telemetry/metrics.py:184-197]()
- **Attribute Redaction**: Configurable via environment options (`gen_ai_unredacted_attributes`) to mask sensitive message content and system instructions [strands-py/src/strands/telemetry/tracer.py:99-139]()
- **Serialization**: `JSONEncoder` utility to safely encode complex payloads and non-serializable objects (such as `datetime` and binary blocks) into traces [strands-py/src/strands/telemetry/tracer.py:35-82]()

For detailed documentation on token metrics, event loop metrics, and attribute redaction policies, see **[Python Telemetry & Metrics](#9.2)**.

Sources: [strands-py/src/strands/telemetry/tracer.py:35-139](), [strands-py/src/strands/telemetry/metrics.py:184-197]()

---

# Page: TypeScript Telemetry (Tracer, Meter, Logging)

# TypeScript Telemetry (Tracer, Meter, Logging)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/_context_manager/modes/agentic/agentic_context.py](strands-py/src/strands/_context_manager/modes/agentic/agentic_context.py)
- [strands-py/src/strands/agent/agent.py](strands-py/src/strands/agent/agent.py)
- [strands-py/src/strands/agent/agent_result.py](strands-py/src/strands/agent/agent_result.py)
- [strands-py/src/strands/experimental/checkpoint/checkpoint.py](strands-py/src/strands/experimental/checkpoint/checkpoint.py)
- [strands-py/src/strands/telemetry/metrics.py](strands-py/src/strands/telemetry/metrics.py)
- [strands-py/src/strands/telemetry/tracer.py](strands-py/src/strands/telemetry/tracer.py)
- [strands-py/tests/strands/agent/test_agent.py](strands-py/tests/strands/agent/test_agent.py)
- [strands-py/tests/strands/agent/test_agent_result.py](strands-py/tests/strands/agent/test_agent_result.py)
- [strands-py/tests/strands/experimental/checkpoint/test_checkpoint.py](strands-py/tests/strands/experimental/checkpoint/test_checkpoint.py)
- [strands-py/tests/strands/telemetry/test_metrics.py](strands-py/tests/strands/telemetry/test_metrics.py)
- [strands-py/tests/strands/telemetry/test_tracer.py](strands-py/tests/strands/telemetry/test_tracer.py)
- [strands-ts/src/agent/__tests__/agent.tracer.test.node.ts](strands-ts/src/agent/__tests__/agent.tracer.test.node.ts)
- [strands-ts/src/context-manager/modes/agentic/agentic-context.ts](strands-ts/src/context-manager/modes/agentic/agentic-context.ts)
- [strands-ts/src/conversation-manager/__tests__/token-usage-middleware.test.ts](strands-ts/src/conversation-manager/__tests__/token-usage-middleware.test.ts)
- [strands-ts/src/middleware/README.md](strands-ts/src/middleware/README.md)
- [strands-ts/src/middleware/__tests__/agent-middleware.test.ts](strands-ts/src/middleware/__tests__/agent-middleware.test.ts)
- [strands-ts/src/middleware/__tests__/copy-on-input.test.ts](strands-ts/src/middleware/__tests__/copy-on-input.test.ts)
- [strands-ts/src/middleware/stages.ts](strands-ts/src/middleware/stages.ts)
- [strands-ts/src/models/__tests__/streaming.test.ts](strands-ts/src/models/__tests__/streaming.test.ts)
- [strands-ts/src/models/streaming.ts](strands-ts/src/models/streaming.ts)
- [strands-ts/src/telemetry/__tests__/meter.test.ts](strands-ts/src/telemetry/__tests__/meter.test.ts)
- [strands-ts/src/telemetry/__tests__/tracer.test.node.ts](strands-ts/src/telemetry/__tests__/tracer.test.node.ts)
- [strands-ts/src/telemetry/meter.ts](strands-ts/src/telemetry/meter.ts)
- [strands-ts/src/telemetry/tracer.ts](strands-ts/src/telemetry/tracer.ts)

</details>



The TypeScript SDK provides a comprehensive observability stack built on **OpenTelemetry (OTel)**. It enables distributed tracing of agent lifecycles, structured metrics for token usage and performance, and JSON-based logging. This telemetry stack is designed to be pluggable, supporting local collection for immediate feedback and OTLP export for production monitoring.

---

## Purpose and Scope

This page covers the architecture, configuration, and operational mechanics of the TypeScript telemetry subsystem in `@strands-agents/sdk`. It details how `Tracer` manages OpenTelemetry spans and in-memory `AgentTrace` trees, how `Meter` and `AgentMetrics` aggregate quantitative execution data (`gen_ai.*`), and how structured logging and resource attributes are configured.

Sources: [strands-ts/src/telemetry/tracer.ts:156-164](), [strands-ts/src/telemetry/meter.ts:1-11]()

---

## 1. Telemetry Stack Overview

The telemetry system is divided into three primary components:
1. **`Tracer`**: Manages OpenTelemetry spans for the agent loop, model interactions, and tool executions [strands-ts/src/telemetry/tracer.ts:156-164](). It also maintains a lightweight, in-memory `AgentTrace` tree for programmatic access.
2. **`Meter`**: Tracks quantitative data such as token consumption (`gen_ai.*`), latencies, and success rates [strands-ts/src/telemetry/meter.ts:8-10]().
3. **Logging**: Provides structured JSON logging and specialized utilities like `warnOnce` [strands-ts/src/telemetry/tracer.ts:31]().

### Telemetry Architecture and Data Flow

```mermaid
graph TD
    subgraph "Agent Runtime Space"
        Agent["Agent.invoke()"] --> Tracer["Tracer (tracer.ts)"]
        Agent --> Meter["Meter (meter.ts)"]
        Agent --> Logger["logger (logging/index.ts)"]
    end

    subgraph "OpenTelemetry Entity Space"
        Tracer --> TP["TracerProvider (BasicTracerProvider/NodeTracerProvider)"]
        Meter --> MP["MeterProvider (sdk-metrics)"]
        TP --> BatchProcessor["BatchSpanProcessor"]
        MP --> MetricReader["PeriodicExportingMetricReader"]
    end

    subgraph "Exporter Space"
        BatchProcessor --> OTLP_T["OTLPTraceExporter"]
        MetricReader --> OTLP_M["OTLPMetricExporter"]
        BatchProcessor --> Console_T["ConsoleSpanExporter"]
    end

    OTLP_T --> Endpoint["OTLP HTTP Endpoint"]
    OTLP_M --> Endpoint
```
Sources: [strands-ts/src/telemetry/tracer.ts:165-170](), [strands-ts/src/telemetry/meter.ts:8-11]()

---

## 2. Distributed Tracing (`Tracer`)

The SDK creates a hierarchical span structure during an agent invocation. Every `invoke()` call starts a root span, which parents subsequent cycles and operations [strands-ts/src/agent/__tests__/agent.tracer.test.node.ts:97-120]().

### Span Hierarchy
1. **`invoke_agent <name>`**: The root span for the entire request [strands-ts/src/__tests__/../tracer.test.node.ts:74]().
2. **`execute_agent_loop_cycle`**: Created for every iteration of the ReAct loop.
3. **`chat` / Model Invoke**: Represents the model provider call.
4. **`execute_tool <tool_name>`**: Created for each tool execution within a cycle.

### Semantic Conventions and Local Tracing
The `Tracer` supports both stable and experimental OTel semantic conventions. By setting `OTEL_SEMCONV_STABILITY_OPT_IN=gen_ai_latest_experimental`, the SDK switches to newer attribute names (e.g., `gen_ai.provider.name`) and uses a single `gen_ai.client.inference.operation.details` event for message history [strands-ts/src/telemetry/tracer.ts:172-181](). Simultaneously, lightweight `AgentTrace` objects are collected in-memory regardless of OTel export settings and surfaced via `AgentResult.traces` [strands-ts/src/telemetry/tracer.ts:141-144]().

### Code Entity Mapping: Trace Spans

```mermaid
sequenceDiagram
    participant A as "Agent (agent.ts)"
    participant T as "Tracer (tracer.ts)"
    participant M as "Model (streaming.ts)"
    participant TL as "ToolExecutor (executor.ts)"

    A->>T: "startAgentSpan()"
    loop "Agent ReAct Cycle"
        A->>T: "startAgentLoopSpan()"
        A->>M: "call model stream"
        M->>T: "startModelInvokeSpan()"
        M-->>T: "endModelInvokeSpan()"
        A->>TL: "execute tool"
        TL->>T: "startToolCallSpan()"
        TL-->>T: "endToolCallSpan()"
        A-->>T: "endAgentLoopSpan()"
    end
    A-->>T: "endAgentSpan()"
```
Sources: [strands-ts/src/telemetry/tracer.ts:29-60](), [strands-ts/src/agent/__tests__/agent.tracer.test.node.ts:97-120]()

---

## 3. Metrics (`Meter` and `AgentMetrics`)

The `Meter` class accumulates local metrics during agent execution and optionally exports them via the global OTel metrics API [strands-ts/src/telemetry/meter.ts:8-11]().

### AgentMetrics Snapshot
Every `AgentResult` contains a read-only `AgentMetrics` instance representing the state at the end of the invocation. It retains history for the most recent 50 invocations to prevent unbounded memory growth [strands-ts/src/telemetry/meter.ts:184-188]().

| Metric Field | Description | Source |
| :--- | :--- | :--- |
| `cycleCount` | Total number of ReAct loop iterations. | [strands-ts/src/telemetry/meter.ts:170]() |
| `accumulatedUsage` | Total input/output/total tokens consumed. | [strands-ts/src/telemetry/meter.ts:175]() |
| `toolMetrics` | Map of tool names to success/error counts and timing. | [strands-ts/src/telemetry/meter.ts:192]() |
| `latestContextSize` | The input token count of the last model call. | [strands-ts/src/telemetry/meter.ts:199]() |
| `projectedContextSize`| Baseline token count for the next invocation. | [strands-ts/src/telemetry/meter.ts:205]() |
| `totalDuration` | Wall-clock time of all cycles in ms. | [strands-ts/src/telemetry/meter.ts:211]() |

### OTel Instrument Mapping
When an OTel `MeterProvider` is registered, the SDK emits instruments through the global API:
- **Counters**: Tracks token usage via `gen_ai.client.token.usage` [strands-ts/src/telemetry/meter.ts:13-14]().
- **Histograms**: Measures execution durations and latencies [strands-ts/src/telemetry/meter.ts:13-14]().

Sources: [strands-ts/src/telemetry/meter.ts:167-224](), [strands-ts/src/telemetry/__tests__/meter.test.ts:73-95]()

---

## 4. Logging and Utilities

The SDK uses a standard structured logger that defaults to JSON output in production-like environments [strands-ts/src/telemetry/tracer.ts:31]().

### Resource Attributes
When initializing telemetry, the SDK populates standard OTel resource attributes:
- `service.name`: Defaults to `strands-agents` or `OTEL_SERVICE_NAME` [strands-ts/src/telemetry/__tests__/tracer.test.node.ts:46-60]().
- `service.namespace`: Defaults to `strands`.
- `deployment.environment`: Defaults to `development`.
- `telemetry.sdk.name`: `opentelemetry`.
- `telemetry.sdk.language`: `typescript`.

Sources: [strands-ts/src/telemetry/tracer.ts:29-60]()

---

## 5. Integration Example

Users can configure tracing and metrics collection by initializing the tracer and meter before instantiating an agent.

```typescript
import { Tracer } from '@strands-agents/sdk/telemetry';
import { Agent } from '@strands-agents/sdk/agent';

// Initialize tracer with custom attributes
const tracer = new Tracer({ 'custom.session': 'sess-1' });

const agent = new Agent({ 
  name: 'ProductionAgent',
  model: 'anthropic.claude-3-5-sonnet' 
});

const result = await agent.invoke('Run complex task');

// Access local metrics snapshot and traces
console.log(`Tokens used: ${result.metrics?.accumulatedUsage.totalTokens}`);
console.log(`Trace count: ${result.traces?.length}`);
```
Sources: [strands-ts/src/telemetry/tracer.ts:139-164](), [strands-ts/src/telemetry/meter.ts:151-166]()

---

# Page: Python Telemetry & Metrics

# Python Telemetry & Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/agent/agent.py](strands-py/src/strands/agent/agent.py)
- [strands-py/src/strands/agent/agent_result.py](strands-py/src/strands/agent/agent_result.py)
- [strands-py/src/strands/experimental/bidi/_telemetry.py](strands-py/src/strands/experimental/bidi/_telemetry.py)
- [strands-py/src/strands/experimental/checkpoint/checkpoint.py](strands-py/src/strands/experimental/checkpoint/checkpoint.py)
- [strands-py/src/strands/telemetry/metrics.py](strands-py/src/strands/telemetry/metrics.py)
- [strands-py/src/strands/telemetry/tracer.py](strands-py/src/strands/telemetry/tracer.py)
- [strands-py/tests/strands/agent/test_agent.py](strands-py/tests/strands/agent/test_agent.py)
- [strands-py/tests/strands/agent/test_agent_result.py](strands-py/tests/strands/agent/test_agent_result.py)
- [strands-py/tests/strands/experimental/bidi/agent/test_loop_telemetry.py](strands-py/tests/strands/experimental/bidi/agent/test_loop_telemetry.py)
- [strands-py/tests/strands/experimental/checkpoint/test_checkpoint.py](strands-py/tests/strands/experimental/checkpoint/test_checkpoint.py)
- [strands-py/tests/strands/telemetry/test_metrics.py](strands-py/tests/strands/telemetry/test_metrics.py)
- [strands-py/tests/strands/telemetry/test_tracer.py](strands-py/tests/strands/telemetry/test_tracer.py)
- [strands-ts/src/models/__tests__/streaming.test.ts](strands-ts/src/models/__tests__/streaming.test.ts)
- [strands-ts/src/models/streaming.ts](strands-ts/src/models/streaming.ts)
- [strands-ts/src/telemetry/__tests__/tracer.test.node.ts](strands-ts/src/telemetry/__tests__/tracer.test.node.ts)
- [strands-ts/src/telemetry/tracer.ts](strands-ts/src/telemetry/tracer.ts)

</details>



The Python telemetry module provides an instrumentation framework for tracking agent performance, model execution efficiency, and operational health. It integrates with **OpenTelemetry** to emit standardized traces and metrics while supplying specialized classes like `Tracer`, `EventLoopMetrics`, and `MetricsClient` for fine-grained token accounting, tool execution latency tracking, and semantic convention management [strands-py/src/strands/telemetry/tracer.py:1-114](), [strands-py/src/strands/telemetry/metrics.py:1-20]().

---

## 1. Architecture & Telemetry Data Flow

The telemetry pipeline operates across multiple execution tiers, bridging natural language concepts to concrete classes within the Python codebase.

### Key Data Flow
1. **Invocation Initialization**: The `Agent` event loop invokes tracing hooks [strands-py/src/strands/agent/agent.py:30-85]() which initialize spans via the `Tracer` class [strands-py/src/strands/telemetry/tracer.py:84-123]().
2. **Trace & Metric Collection**: Hierarchical operation timings are maintained via `Trace` [strands-py/src/strands/telemetry/metrics.py:22-106](), while usage counters and tool performance are aggregated through `EventLoopMetrics` and `ToolMetrics` [strands-py/src/strands/telemetry/metrics.py:109-183]().
3. **Attribute Processing & Redaction**: The `Tracer` evaluates stability opt-ins and filters sensitive payloads according to the active redaction policy [strands-py/src/strands/telemetry/tracer.py:124-140]().
4. **OpenTelemetry Export**: Spans and metrics are dispatched via OpenTelemetry exporters configured by environment variables like `OTEL_EXPORTER_OTLP_ENDPOINT`.

### Telemetry Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentExec["Agent Invocation"]
        TokenUsage["Token Accounting"]
        ToolPerf["Tool Performance"]
        OpTiming["Operation Timing"]
    end

    subgraph "Code Entity Space"
        AgentClass["strands.agent.agent.Agent"]
        TracerClass["strands.telemetry.tracer.Tracer"]
        MetricsClientClass["strands.telemetry.metrics.MetricsClient"]
        EventLoopMetricsClass["strands.telemetry.metrics.EventLoopMetrics"]
        ToolMetricsClass["strands.telemetry.metrics.ToolMetrics"]
        TraceClass["strands.telemetry.metrics.Trace"]
    end

    AgentExec --> TracerClass
    AgentExec --> EventLoopMetricsClass
    TokenUsage --> EventLoopMetricsClass
    ToolPerf --> ToolMetricsClass
    ToolPerf --> MetricsClientClass
    OpTiming --> TraceClass

    EventLoopMetricsClass -- "records usage via" --> MetricsClientClass
    TracerClass -- "manages spans for" --> AgentClass

    style TracerClass stroke-width:2px
    style EventLoopMetricsClass stroke-width:2px
    style ToolMetricsClass stroke-width:2px
```
Sources: [strands-py/src/strands/telemetry/tracer.py:84-123](), [strands-py/src/strands/telemetry/metrics.py:22-183](), [strands-py/src/strands/agent/agent.py:30-85]()

---

## 2. OpenTelemetry Tracer & Semantic Convention Opt-Ins

The `Tracer` class in `strands.telemetry.tracer` manages OpenTelemetry span creation, lifecycle tracking, and error/cancellation handling [strands-py/src/strands/telemetry/tracer.py:84-123]().

### Semantic Convention Stability Opt-Ins
The SDK reads the `OTEL_SEMCONV_STABILITY_OPT_IN` environment variable during initialization [strands-py/src/strands/telemetry/tracer.py:124-131]() to control experimental attributes and event representations:
* `gen_ai_latest_experimental`: Enables modern OpenTelemetry GenAI semantic conventions (e.g., operation details events and updated naming schemes).
* `gen_ai_tool_definitions`: Includes full tool JSON schemas under `gen_ai.tool.definitions` during agent initialization spans [strands-py/src/strands/telemetry/tracer.py:128]().
* `gen_ai_use_latest_invocation_tokens`: Controls invocation token reporting conventions [strands-py/src/strands/telemetry/tracer.py:129]().
* `gen_ai_span_attributes_only`: Records message content directly as span attributes rather than span events, supporting backends lacking span-event parsing (automatically enabled for Langfuse) [strands-py/src/strands/telemetry/tracer.py:130]().

**Tracer Span Lifecycle**
```mermaid
sequenceDiagram
    participant Agent as Agent
    participant Tracer as strands.telemetry.tracer.Tracer
    participant OTel as opentelemetry.trace

    Agent->>Tracer: _start_span(name, attributes)
    Tracer->>OTel: tracer.start_span(name, kind=SpanKind.INTERNAL)
    OTel-->>Tracer: Span
    Tracer-->>Agent: Span reference
    
    Note over Agent,OTel: Execution proceeds...

    alt Successful Execution
        Agent->>Tracer: _end_span(span, attributes)
        Tracer->>OTel: span.set_status(StatusCode.OK)
        Tracer->>OTel: span.end()
    else Error Raised
        Agent->>Tracer: _end_span(span, error=exc)
        Tracer->>OTel: span.set_status(StatusCode.ERROR, str(exc))
        Tracer->>OTel: span.record_exception(exc)
        Tracer->>OTel: span.end()
    end
```
Sources: [strands-py/src/strands/telemetry/tracer.py:84-150](), [strands-py/tests/strands/telemetry/test_tracer.py:74-123]()

---

## 3. Attribute Redaction & Security Policies

To prevent leakage of sensitive data into telemetry backends, `Tracer` implements an opt-in attribute redaction policy governed by the `gen_ai_unredacted_attributes=<list>` token within `OTEL_SEMCONV_STABILITY_OPT_IN` [strands-py/src/strands/telemetry/tracer.py:132-140]().

### Redaction Rules & Glob Matching
* **Default Behavior**: When the `gen_ai_unredacted_attributes` token is absent, all sensitive attributes are emitted unredacted for backward compatibility [strands-py/src/strands/telemetry/tracer.py:101-104]().
* **Sensitive Attributes**: Protected attributes include `gen_ai.input.messages`, `gen_ai.output.messages`, `gen_ai.system_instructions`, `gen_ai.tool.call.arguments`, and `gen_ai.tool.call.result` [strands-py/src/strands/telemetry/tracer.py:109-113]().
* **Pattern Compilation**: The SDK parses semicolon-separated entries supporting a single trailing wildcard `*` (e.g., `gen_ai.output.*`) via `_compile_unredacted_patterns` [strands-py/src/strands/telemetry/tracer.py:137-158](). Non-matching sensitive attributes are replaced with `[REDACTED]` [strands-py/src/strands/telemetry/tracer.py:33]().

Sources: [strands-py/src/strands/telemetry/tracer.py:33-158](), [strands-py/tests/strands/telemetry/test_tracer.py:1-60]()

---

## 4. Token Accounting & Cache-Token Semantics

Token consumption and performance metrics are managed through `EventLoopMetrics`, `ToolMetrics`, and the `Usage` data structure [strands-py/src/strands/telemetry/metrics.py:109-183]().

### Cache-Token Semantics and `_total_prompt_tokens`
Foundation model providers handle prompt caching differently (either folding cached tokens into `inputTokens` or reporting them via distinct counters). The helper function `_total_prompt_tokens` determines the exact prompt token volume processed:
```python
def _total_prompt_tokens(usage: Usage) -> int:
    """Return the total prompt the model processed, including cached tokens."""
```
If `inputTokens + outputTokens == totalTokens`, cache tokens are assumed to be pre-aggregated inside `inputTokens`; otherwise, cache counters are added on top [strands-py/src/strands/telemetry/metrics.py:184-197]().

### Metrics Classes
* **`ToolMetrics`**: Tracks call counts, success counts, error counts, and cumulative execution time for individual tools [strands-py/src/strands/telemetry/metrics.py:109-154]().
* **`EventLoopMetrics`**: Maintains per-cycle metrics (`EventLoopCycleMetric`) and aggregated `AgentInvocation` records [strands-py/src/strands/telemetry/metrics.py:157-183]().
* **`AgentResult` Integration**: Exposes latest and projected context sizes directly via properties querying underlying metrics [strands-py/src/strands/agent/agent_result.py:44-63]().

Sources: [strands-py/src/strands/telemetry/metrics.py:109-197](), [strands-py/src/strands/agent/agent_result.py:44-63]()

---

## 5. Specialized Bidirectional Streaming Telemetry

Experimental bidirectional streaming (`strands.experimental.bidi`) utilizes a dedicated telemetry adapter `strands.experimental.bidi._telemetry` that wraps shared `Tracer` primitives without mutating the base public interface [strands-py/src/strands/experimental/bidi/_telemetry.py:1-12]().

### Specialized Spans
* **`bidi_session`**: Tracks the overall bi-directional session lifecycle, accumulating session-wide input, output, and cache read tokens [strands-py/src/strands/experimental/bidi/_telemetry.py:14-80]().
* **`bidi_response`**: Wraps individual model response streams, recording stop reasons and time-to-first-audio latency metrics [strands-py/src/strands/experimental/bidi/_telemetry.py:82-126]().
* **`bidi_connect` & `bidi_connection_restart`**: Monitors underlying WebSocket/gRPC connection establishment and reactive timeout recovery [strands-py/src/strands/experimental/bidi/_telemetry.py:128-188]().

Sources: [strands-py/src/strands/experimental/bidi/_telemetry.py:1-188](), [strands-py/tests/strands/experimental/bidi/agent/test_loop_telemetry.py:1-211]()

---

# Page: Strands Harness

# Strands Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness-py/README.md](harness-py/README.md)
- [harness-py/src/strands_harness/agent.py](harness-py/src/strands_harness/agent.py)
- [harness-py/src/strands_harness/defaults.py](harness-py/src/strands_harness/defaults.py)
- [harness-py/src/strands_harness/memory.py](harness-py/src/strands_harness/memory.py)
- [harness-py/tests/test_config.py](harness-py/tests/test_config.py)
- [harness-py/tests/test_models.py](harness-py/tests/test_models.py)
- [harness-ts/README.md](harness-ts/README.md)
- [harness-ts/src/agent.ts](harness-ts/src/agent.ts)
- [harness-ts/src/defaults.ts](harness-ts/src/defaults.ts)
- [harness-ts/src/memory.ts](harness-ts/src/memory.ts)
- [harness-ts/test/config.test.ts](harness-ts/test/config.test.ts)
- [harness-ts/test/models.test.ts](harness-ts/test/models.test.ts)
- [site/src/config/navigation.yml](site/src/config/navigation.yml)
- [site/src/content/docs/user-guide/harness/configure/memory.mdx](site/src/content/docs/user-guide/harness/configure/memory.mdx)
- [site/src/content/docs/user-guide/harness/versioning.mdx](site/src/content/docs/user-guide/harness/versioning.mdx)
- [site/src/content/docs/user-guide/sdk/memory/managing-memory.mdx](site/src/content/docs/user-guide/sdk/memory/managing-memory.mdx)
- [strands-cli/README.md](strands-cli/README.md)
- [team/COMPATIBILITY.md](team/COMPATIBILITY.md)
- [team/FEATURE_LIFECYCLE.md](team/FEATURE_LIFECYCLE.md)
- [team/README.md](team/README.md)

</details>



## Purpose and Scope

The **Strands Harness** (`strands-harness` in Python, `@strands-agents/harness` in TypeScript) provides a batteries-included, production-ready agent initialized in a single function call `[harness-ts/README.md:36-39]`, `[harness-py/README.md:37-40]()`. It composes the building blocks of the Strands Harness SDK—such as model loops, tool registries, just-in-time context management, session persistence, skills, long-term memory, and hooks—into a cohesive agent equipped with tested defaults and a tuned system prompt `[harness-ts/README.md:38-42]`, `[harness-py/README.md:39-43]()`. 

Because the harness returns a standard `Agent` instance (`strands.Agent` in Python, `Agent` in TypeScript), all defaults remain fully overridable and extensible `[harness-ts/README.md:40-42]`, `[harness-py/README.md:41-43]()`.

```mermaid
graph TD
Title: "Natural Language Space to Code Entity Space: Harness Initialization"
UserIntent[""User Intent / Harness Configuration""] --> Factory[""createHarness() / create_harness()""]
Factory --> AgentEntity[""Agent class (strands/agent.py / agent.ts)""]
Factory --> ToolSet[""Built-in Tools (_builtin_tools / buildBuiltinTools)""]
Factory --> ContextSys[""ContextOffloader & ContextManager""]
Factory --> MemorySys[""MemoryManager & AgentSkills""]
```

Sources: `[harness-py/src/strands_harness/agent.py:1-103]`, `[harness-ts/src/agent.ts:1-55]()`

---

## The Harness Factory (`create_harness` / `createHarness`)

The core entry point for both packages is the asynchronous factory function `create_harness()` (Python) and `createHarness()` (TypeScript) `[harness-py/src/strands_harness/agent.py:1-103]`, `[harness-ts/src/agent.ts:1-78]()`. Model providers are loaded on demand, requiring only the peer dependencies for the specific models in use `[harness-ts/README.md:79-80]()`.

```mermaid
graph LR
Title: "Harness Component Assembly Flow"
ConfigInput[""Harness Options / JSON Config""] --> Normalize[""normalize_harness_agent_config()""]
Normalize --> Resolution[""resolveModel() & resolveInterventions()""]
Resolution --> Assembly[""createHarness() Assembly Pipeline""]
Assembly --> OutputAgent[""Fully Assembled Agent Instance""]
```

Sources: `[harness-py/tests/test_config.py:27-56]`, `[harness-ts/test/config.test.ts:21-49]()`

---

## Sensible Defaults & The Harness Contract

Out of the box, the harness configures an agent with frontier model routing, reasoning enabled, pre-built shell and file utilities, web access, and automated session recording `[harness-ts/README.md:105-122]`, `[harness-py/README.md:102-120]()`. Default constants are defined centrally to ensure cross-SDK parity:

* **Default Model**: `bedrock/global.anthropic.claude-opus-5` `[harness-py/src/strands_harness/defaults.py:5-5]`, `[harness-ts/src/defaults.ts:5-5]()`
* **Default Effort Level**: `auto` `[harness-py/src/strands_harness/defaults.py:7-7]`, `[harness-ts/src/defaults.ts:7-7]()`
* **Built-in Tools**: `shell`, `read`, `write`, `edit`, `web_fetch`, `web_search`, `programmatic_tool_caller`, `subagent` `[harness-py/src/strands_harness/defaults.py:13-22]`, `[harness-ts/src/defaults.ts:13-22]()`
* **Built-in Plugins**: `todos`, `environment` `[harness-py/src/strands_harness/defaults.py:28-28]`, `[harness-ts/src/defaults.ts:24-24]()`
* **Storage Paths**: `./.agent/sessions`, `./.agent/skills`, `./.agent/memory` `[harness-py/src/strands_harness/defaults.py:35-39]`, `[harness-ts/src/defaults.ts:30-38]()`

Sources: `[harness-py/src/strands_harness/defaults.py:1-40]`, `[harness-ts/src/defaults.ts:1-38]()`

---

## Sub-Topics & Child Pages

For comprehensive technical documentation on the harness internals, refer to the following child pages:

* **10.1 Harness Configuration & Model Resolution**: Covers the harness configuration schema, normalization and validation rules, effort levels, prompt contracts, `resolveModel`/`resolve_model` spec parsing, caching flags, and web search injection. For details, see [Harness Configuration & Model Resolution](#10.1).
* **10.2 Harness Agent Assembly**: Details how `create_harness` assembles built-in tools, plugins, context managers, session persistence, skills, memory stores, and policy interventions into an executable `Agent`, along with harness telemetry and cross-SDK parity. For details, see [Harness Agent Assembly (tools, plugins, memory, interventions)](#10.2).

---

# Page: Harness Configuration & Model Resolution

# Harness Configuration & Model Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness-py/README.md](harness-py/README.md)
- [harness-py/src/strands_harness/defaults.py](harness-py/src/strands_harness/defaults.py)
- [harness-py/src/strands_harness/tools/web_search.py](harness-py/src/strands_harness/tools/web_search.py)
- [harness-py/src/strands_harness/types/agent.py](harness-py/src/strands_harness/types/agent.py)
- [harness-py/tests/test_agent.py](harness-py/tests/test_agent.py)
- [harness-py/tests/test_config.py](harness-py/tests/test_config.py)
- [harness-py/tests/test_models.py](harness-py/tests/test_models.py)
- [harness-ts/README.md](harness-ts/README.md)
- [harness-ts/src/builtin-tools.ts](harness-ts/src/builtin-tools.ts)
- [harness-ts/src/config.ts](harness-ts/src/config.ts)
- [harness-ts/src/defaults.ts](harness-ts/src/defaults.ts)
- [harness-ts/src/tools/web-search.ts](harness-ts/src/tools/web-search.ts)
- [harness-ts/test/config.test.ts](harness-ts/test/config.test.ts)
- [harness-ts/test/models.test.ts](harness-ts/test/models.test.ts)
- [site/src/config/navigation.yml](site/src/config/navigation.yml)
- [site/src/content/docs/user-guide/harness/versioning.mdx](site/src/content/docs/user-guide/harness/versioning.mdx)
- [strands-cli/README.md](strands-cli/README.md)
- [team/COMPATIBILITY.md](team/COMPATIBILITY.md)
- [team/FEATURE_LIFECYCLE.md](team/FEATURE_LIFECYCLE.md)
- [team/README.md](team/README.md)

</details>



## Purpose and Scope
This page details the implementation of the Strands harness configuration schema, normalization and validation rules, system defaults, effort levels, the prompt contract, model resolution specifications (`resolveModel`/`resolve_model`), caching flags, and web search injection across both Python (`harness-py`) and TypeScript (`harness-ts`) packages.

Sources: [harness-ts/README.md:1-132](), [harness-py/README.md:1-127]()

---

## 1. Harness Configuration Schema & Serialization

The Strands harness supports both direct runtime options (`HarnessAgentOptions`) and a portable, JSON-serializable schema (`HarnessAgentConfig`) defined via `defineHarnessAgentConfig()` (TypeScript) and `define_harness_agent_config()` (Python). Executable assets such as custom tools, models, and intervention handlers are represented within the serializable schema via `HarnessModuleReference` structures.

```mermaid
graph TD
    subgraph "User & Configuration Space"
        JSONConfig["HarnessAgentConfig / JSON"] --> DefineConfig["defineHarnessAgentConfig()"]
    end

    subgraph "Code Entity Space"
        DefineConfig --> Normalize["normalizeHarnessAgentConfig()"]
        Normalize --> Options["harnessAgentOptionsFromConfig()"]
        Options --> CreateHarness["createHarness() / create_harness()"]
        CreateHarness --> Agent["Agent"]
    end

    style JSONConfig fill:none,stroke:#333,stroke-width:2px
    style Agent fill:none,stroke:#333,stroke-width:2px
```

*Diagram 1: Configuration conversion pipeline from serializable JSON format to live `Agent` instances via configuration normalization and options expansion.*

Sources: [harness-ts/src/config.ts:1-122](), [harness-ts/test/config.test.ts:21-49]()

---

## 2. Normalization, Validation, and Defaults

The normalization layer validates configuration keys against strict Zod schemas (in TypeScript) or internal validation structures (in Python). Unrecognized keys are dropped and emit a warning log. 

Key normalization duties include:
- **Dependency Normalization**: Ensures `dependencies` mappings contain both `typescript` and `python` sub-keys, rejecting invalid entries such as newline-separated package indices.
- **Path Resolution**: Resolves relative directory paths for sessions, memory, and skills against the project root.
- **Built-in Tool Configuration**: Validates entries in `builtinTools` and maps boolean toggles or granular object overrides.

```python
DEFAULT_MODEL = "bedrock/global.anthropic.claude-opus-5"
DEFAULT_EFFORT = "auto"
DEFAULT_CONTEXT_MANAGER = "auto"
DEFAULT_CACHING = "auto"
```
*(Default constants defined for harness configurations)*

Sources: [harness-py/src/strands_harness/defaults.py:1-39](), [harness-ts/src/defaults.ts:1-38](), [harness-ts/src/config.ts:70-145](), [harness-py/tests/test_config.py:58-91]()

---

## 3. Effort Levels, Prompt Contracts & Model Resolution

### Model Resolution Spec Parsing
The harness resolves model identifiers passed as strings (`provider/name`), bare Bedrock model IDs, or pre-instantiated `Model` objects. The resolution routine (`resolveModel` / `resolve_model`) parses the prefix to instantiate the correct provider adapter (e.g., Bedrock, Anthropic, OpenAI, Google).

```mermaid
graph TD
    subgraph "Model Input Space"
        ModelInput["Model Spec String: 'provider/name'"]
    end

    subgraph "Code Entity Space"
        ModelInput --> Resolve["resolveModel() / resolve_model()"]
        Resolve --> Parse{"Parse Provider Prefix"}
        Parse -->|bedrock/*| BedrockAdapter["BedrockModel"]
        Parse -->|anthropic/*| AnthropicAdapter["AnthropicModel"]
        Parse -->|openai/*| OpenAIAdapter["OpenAIModel"]
        Parse -->|google/*| GoogleAdapter["GoogleModel"]
    end

    style ModelInput fill:none,stroke:#333,stroke-width:2px
    style Resolve fill:none,stroke:#333,stroke-width:2px
```

*Diagram 2: Model resolution routing from string specification to provider-specific `Model` entity implementations.*

### Effort Levels
The `effort` configuration option controls internal model reasoning depth and token parameters. Supported levels include:
- `"auto"` (default)
- `"off"`
- `"minimal"`
- `"low"`
- `"medium"`
- `"high"`
- `"xhigh"`
- `"max"`

Sources: [harness-ts/src/config.ts:40-49](), [harness-py/src/strands_harness/defaults.py:5-8](), [harness-ts/src/defaults.ts:5-8]()

---

## 4. Caching Flags & Web Search Injection

### Caching Flags
The `caching` parameter (defaulting to `"auto"`) controls prompt, tool definition, and history caching where supported by underlying provider backends. Setting `caching` to `false` or `null` disables caching semantics.

### Web Search Injection
The `web_search` setting accepts a boolean or the string `"exa"`. When set to `"exa"`, the harness injects Exa's hosted search capability into the `web_search` tool wrapper, bypassing or augmenting the model's native search tool depending on provider constraints and configuration.

Sources: [harness-ts/src/config.ts:153-187](), [harness-py/src/strands_harness/defaults.py:9-12](), [harness-ts/src/defaults.ts:9-12]()

---

# Page: Harness Agent Assembly (tools, plugins, memory, interventions)

# Harness Agent Assembly (tools, plugins, memory, interventions)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/harness-py-pr-and-push.yml](.github/workflows/harness-py-pr-and-push.yml)
- [.github/workflows/harness-py-test-lint.yml](.github/workflows/harness-py-test-lint.yml)
- [.github/workflows/harness-ts-pr-and-push.yml](.github/workflows/harness-ts-pr-and-push.yml)
- [.github/workflows/harness-ts-test-lint.yml](.github/workflows/harness-ts-test-lint.yml)
- [harness-py/src/strands_harness/agent.py](harness-py/src/strands_harness/agent.py)
- [harness-py/src/strands_harness/memory.py](harness-py/src/strands_harness/memory.py)
- [harness-ts/package-lock.json](harness-ts/package-lock.json)
- [harness-ts/package.json](harness-ts/package.json)
- [harness-ts/src/agent.ts](harness-ts/src/agent.ts)
- [harness-ts/src/memory.ts](harness-ts/src/memory.ts)
- [harness-ts/test/agent.test.ts](harness-ts/test/agent.test.ts)
- [site/src/content/docs/user-guide/harness/configure/memory.mdx](site/src/content/docs/user-guide/harness/configure/memory.mdx)
- [site/src/content/docs/user-guide/sdk/memory/managing-memory.mdx](site/src/content/docs/user-guide/sdk/memory/managing-memory.mdx)

</details>



## Purpose and Scope
This page covers the core architecture of the Strands batteries-included harness factories (`create_harness` in Python and `createHarness` in TypeScript) found in `harness-py` and `harness-ts`. It details how higher-level configuration options—such as built-in tools, optional plugins, memory stores, context managers, session persistence, skills, and safety interventions—are unified, normalized, and assembled into a single production-ready Strands `Agent` instance.

---

## 1. The Harness Factory Pipeline

The harness factory acts as a high-level facade over the core Strands SDK `Agent` class. Instead of requiring developers to manually instantiate and wire model routers, tool registries, storage backends, memory managers, and plugin hooks, `create_harness` accepts a declarative options object (`HarnessAgentOptions` or dictionary equivalents) and builds a fully configured agent in one call.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Configuration Options"]
        B["Model & Reasoning Level"]
        C["Builtin Tools & MCP Servers"]
        D["Long-term Memory & Skills"]
    end

    subgraph "Code Entity Space"
        E["createHarness() / create_harness()\n[harness-ts/src/agent.ts:1-145]()\n[harness-py/src/strands_harness/agent.py:1-167]()"]
        F["resolveModel() / resolve_model()\n[harness-ts/src/models.ts:1-50]()\n[harness-py/src/strands_harness/models.py:1-50]()"]
        G["_builtin_tools()\n[harness-py/src/strands_harness/agent.py:83-104]()"]
        H["resolveMemory()\n[harness-ts/src/memory.ts:66-76]()"]
        I["Agent Constructor\n[harness-ts/src/agent.ts]()\n[harness-py/src/strands_harness/agent.py]()"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    F --> I
    G --> I
    H --> I
```
*Figure 1: Bridging configuration inputs to code entity assembly paths in the harness factories.*

Sources: 
- `harness-ts/src/agent.ts:1-145`
- `harness-py/src/strands_harness/agent.py:1-167`
- `harness-ts/src/memory.ts:66-76`

---

## 2. Tool & Plugin Assembly

The harness bundles a rich set of default tools and extensible plugins while preventing naming collisions and supporting user overrides.

### Built-in Tools Resolution
Built-in tools (`shell`, `read`, `write`, `edit`, `web_fetch`, `subagent`, `programmatic_tool_caller`) are managed through `_builtin_tools()` in Python [harness-py/src/strands_harness/agent.py:83-104]() and corresponding tool builder modules in TypeScript [harness-ts/src/builtin-tools.ts](). 
- **Tool Selection**: Enabled via the `builtinTools` configuration parameter, supporting list or map forms (`{ web_fetch: {}, shell: false }`).
- **Background Execution**: Tools such as `subagent` are automatically routed to run via background tasks using policies configured at assembly time [harness-ts/src/agent.ts:65-67]().

### Plugin Integration
The harness automatically registers essential plugins:
- **Environment & Todos**: Opt-out feature plugins like `Todos` and `EnvironmentContext` [harness-py/src/strands_harness/agent.py:68]() provide workspace awareness and task tracking.
- **Context Offloader**: Automatically wires a `ContextOffloader` backed by file storage to manage token limits and offload bulky tool outputs [harness-py/src/strands_harness/agent.py:142-147]().
- **Agent Skills**: Dynamically loads markdown-based skill definitions from local directories (`.agent/skills`) via `AgentSkills` [harness-py/src/strands_harness/agent.py:154-165]().

```mermaid
graph TD
    subgraph "Plugin & Tool Assembly"
        J["builtinTools Config"] --> K["_builtin_tools()\n[harness-py/src/strands_harness/agent.py:83-104]()"]
        L["builtinPlugins Config"] --> M["BUILTIN_PLUGINS\n[harness-py/src/strands_harness/agent.py:68]()"]
        N["skills Option"] --> O["_skills_plugin()\n[harness-py/src/strands_harness/agent.py:154-165]()"]
        P["backgroundTasks Option"] --> Q["BackgroundTasksConfig\n[harness-ts/src/agent.ts:143-144]()"]
        
        K --> R["Agent Instance"]
        M --> R
        O --> R
        Q --> R
    end
```
*Figure 2: Component assembly pipeline feeding into the core Agent.*

Sources:
- `harness-py/src/strands_harness/agent.py:68-165`
- `harness-ts/src/agent.ts:65-144`

---

## 3. Context Manager, Sessions & Long-Term Memory

### Long-Term Memory (`resolveMemory`)
Long-term memory is active by default. The `resolveMemory` function (`harness-ts/src/memory.ts`) constructs a `MemoryManager` instance wrapping either consumer-supplied stores or a default `FileMemoryStore` writing under `.agent/memory` [harness-ts/src/memory.ts:66-76]():
- **Extraction**: Distills background facts every few turns using a small, credential-aligned model [harness-ts/src/memory.ts:79-94]().
- **Injection**: Configured by default with `trigger: 'everyTurn'`, injecting top memory hits into the prompt context before every model call [harness-ts/src/memory.ts:74-75]().
- **Read-Only Delegates**: Subagents inherit shared memory stores in a read-only view (`toReadOnly`), preventing throwaway subtask data from polluting durable memory [harness-ts/src/memory.ts:102-111]().

### Session & Context Management
Session persistence and sliding-window conversation management are established during assembly. Developers can provide custom session managers (such as `SnapshotSessionManager` or `SessionManager`) to handle durable state checkpoints across process restarts.

Sources:
- `harness-ts/src/memory.ts:66-111`
- `site/src/content/docs/user-guide/harness/configure/memory.mdx:13-28`

---

## 4. Interventions, Telemetry & Parity

### Interventions & Policy Enforcement
Safety interventions (such as Human-in-the-Loop confirmation flows, steering handlers, and Cedar authorization policies) are resolved via `resolveInterventions` [harness-py/src/strands_harness/interventions.py](), attaching intervention hooks to the agent's internal `InterventionRegistry`.

### Harness Telemetry
Observability is automatically initialized during agent assembly via `setup_telemetry` [harness-py/src/strands_harness/agent.py:43](), which configures OpenTelemetry exporters, meter providers, and structured logging for agent, tool, and model execution spans.

### Cross-SDK Parity (`harness-py` vs `harness-ts`)
Both `harness-py` and `harness-ts` maintain strict conceptual and API parity:
- **Naming Conventions**: Option keys (e.g., `builtinTools`, `backgroundTasks`, `mcpServers`, `memory`) follow language idioms (snake_case in Python, camelCase in TypeScript) while maintaining identical semantic behaviors.
- **Default Behaviors**: Both SDKs default to Bedrock-backed Opus/Fast models, active file-based long-term memory with every-turn injection, background task subagent delegation, and preconfigured shell/file toolsets.

Sources:
- `harness-py/src/strands_harness/agent.py:41-44`
- `harness-ts/src/agent.ts:50-54`

---

# Page: Strands CLI (Terminal Agent)

# Strands CLI (Terminal Agent)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/harness-cli-integration-test.yml](.github/workflows/harness-cli-integration-test.yml)
- [.github/workflows/harness-cli-security-audit.yml](.github/workflows/harness-cli-security-audit.yml)
- [.github/workflows/harness-cli-test-lint.yml](.github/workflows/harness-cli-test-lint.yml)
- [.github/workflows/harness-cli-test-package-pack.yml](.github/workflows/harness-cli-test-package-pack.yml)
- [.github/workflows/python-check-markdown-links.yml](.github/workflows/python-check-markdown-links.yml)
- [.github/workflows/python-pr-and-push.yml](.github/workflows/python-pr-and-push.yml)
- [.github/workflows/release-harness-cli.yml](.github/workflows/release-harness-cli.yml)
- [harness-py/README.md](harness-py/README.md)
- [harness-py/src/strands_harness/defaults.py](harness-py/src/strands_harness/defaults.py)
- [harness-py/tests/test_config.py](harness-py/tests/test_config.py)
- [harness-py/tests/test_models.py](harness-py/tests/test_models.py)
- [harness-ts/README.md](harness-ts/README.md)
- [harness-ts/src/defaults.ts](harness-ts/src/defaults.ts)
- [harness-ts/test/config.test.ts](harness-ts/test/config.test.ts)
- [harness-ts/test/models.test.ts](harness-ts/test/models.test.ts)
- [site/src/config/navigation.yml](site/src/config/navigation.yml)
- [site/src/content/docs/user-guide/harness/versioning.mdx](site/src/content/docs/user-guide/harness/versioning.mdx)
- [strands-cli/README.md](strands-cli/README.md)
- [strands-cli/package-lock.json](strands-cli/package-lock.json)
- [strands-cli/package.json](strands-cli/package.json)
- [strands-cli/scripts/copy-python-runtime.js](strands-cli/scripts/copy-python-runtime.js)
- [strands-cli/src/tui/project/export.ts](strands-cli/src/tui/project/export.ts)
- [strands-cli/test/ink-text-cache.test.ts](strands-cli/test/ink-text-cache.test.ts)
- [strands-cli/test/tui-agent-configuration.test.ts](strands-cli/test/tui-agent-configuration.test.ts)
- [strands-cli/test/tui-agent-project.test.ts](strands-cli/test/tui-agent-project.test.ts)
- [team/COMPATIBILITY.md](team/COMPATIBILITY.md)
- [team/FEATURE_LIFECYCLE.md](team/FEATURE_LIFECYCLE.md)
- [team/README.md](team/README.md)

</details>



## Purpose and Scope

The `strands-cli` package (`@strands-agents/cli`) provides a command-line interface and interactive terminal user interface (TUI) for the Strands harness (`@strands-agents/harness`). It enables users to run conversational AI agents directly from the terminal without writing code, offering multiple execution modes ranging from full-screen Ink-based TUI chats to one-shot scripting and Agent Client Protocol (ACP) server hosting.

For details on the underlying React component tree and rendering optimizations, see [TUI Architecture & Views](#11.2). For details on setup wizards, provider package resolution, and project exports, see [CLI Setup, Providers & Projects](#11.3).

Sources: `strands-cli/package.json:1-51`(), `strands-cli/README.md:33-46`()

---

## Modes of Operation

The CLI automatically detects the appropriate execution mode based on command-line flags, standard input/output streams, and terminal capabilities. 

| Mode | Selected when | Behavior |
| --- | --- | --- |
| **Ink** | `stdin` and `stdout` are interactive terminals | Full-screen interactive UI with panels, slash commands, mouse support, and streaming updates |
| **Plain** | `stdin` is a terminal, but `stdout` is redirected | Readline chat with unstyled output; initial request answered before prompting |
| **Print** | `--print` flag is set, or `stdin` is piped | One-shot request execution, then immediate exit |
| **ACP server** | `--acp-server` flag is set | Serves the agent over newline-delimited Agent Client Protocol on `stdin`/`stdout` |

```mermaid
graph TD
    User["User Terminal Input"] --> CLI["bin/strands.js"]
    CLI --> Detect{"Stream & Flag Detection"}
    
    Detect -->|Interactive TTY| Ink["Ink TUI Interface"]
    Detect -->|Redirected Stdout| Plain["Plain Readline Chat"]
    Detect -->|--print or Piped Stdin| Print["One-Shot Print Mode"]
    Detect -->|--acp-server| ACP["ACP Server Mode"]

    style Ink fill:none,stroke:#000,stroke-width:2px
    style Plain fill:none,stroke:#000,stroke-width:2px
    style Print fill:none,stroke:#000,stroke-width:2px
    style ACP fill:none,stroke:#000,stroke-width:2px
```

*Figure 1: Natural Language Space to Code Entity Space mapping execution modes to CLI runtime entrypoints.*

Sources: `strands-cli/package.json:6-8`(), `strands-cli/README.md:110-128`()

---

## Architecture & Core Components

The CLI package architecture bridges user intent in natural language with the underlying harness SDK components (`@strands-agents/harness`). Key subsystems include:

* **Entrypoint & Binary**: The CLI binary is registered via `bin/strands.js`, initializing the Commander CLI parser and routing execution modes [strands-cli/package.json:6-8]().
* **Configuration Store (`CliConfigStore`)**: Manages user profiles, model preferences, and environment configurations without writing raw API keys to disk [strands-cli/test/tui-agent-project.test.ts:18]().
* **Project Export/Import (`writeAgentProject`)**: Packages agent configurations into exportable zip archives or workspace files for Python and TypeScript runtimes [strands-cli/test/tui-agent-project.test.ts:16-17]().

```mermaid
graph TD
    CLI_Bin["bin/strands.js"] --> ConfigStore["CliConfigStore"]
    ConfigStore --> Harness["@strands-agents/harness"]
    Harness --> Agent["strands.Agent"]
    
    CLI_Bin --> Export["writeAgentProject"]
    Export --> Zip["Agent Project Zip"]

    style CLI_Bin fill:none,stroke:#000,stroke-width:2px
    style ConfigStore fill:none,stroke:#000,stroke-width:2px
    style Harness fill:none,stroke:#000,stroke-width:2px
    style Export fill:none,stroke:#000,stroke-width:2px
```

*Figure 2: Mapping CLI commands and configuration stores to the underlying harness agent runtime.*

Sources: `strands-cli/package.json:6-8`(), `strands-cli/test/tui-agent-project.test.ts:16-18`()

---

## Child Pages

- [TUI Architecture & Views](#11.2) — Ink React component tree: app/chat-root/transcript, panels (model, sessions, settings, agents), command palette, themes, prompt editor, and rendering/caching optimizations.
- [CLI Setup, Providers & Projects](#11.3) — Setup wizard and provider package resolution, model/provider configuration, project export, session storage, permissions, workspace, skills, voice and ACP integration in the CLI.

Sources: `strands-cli/README.md:33-139`()

---

# Page: TUI Architecture & Views

# TUI Architecture & Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/harness-cli-integration-test.yml](.github/workflows/harness-cli-integration-test.yml)
- [.github/workflows/harness-cli-security-audit.yml](.github/workflows/harness-cli-security-audit.yml)
- [.github/workflows/harness-cli-test-lint.yml](.github/workflows/harness-cli-test-lint.yml)
- [.github/workflows/harness-cli-test-package-pack.yml](.github/workflows/harness-cli-test-package-pack.yml)
- [.github/workflows/python-check-markdown-links.yml](.github/workflows/python-check-markdown-links.yml)
- [.github/workflows/python-pr-and-push.yml](.github/workflows/python-pr-and-push.yml)
- [.github/workflows/release-harness-cli.yml](.github/workflows/release-harness-cli.yml)
- [strands-cli/package-lock.json](strands-cli/package-lock.json)
- [strands-cli/package.json](strands-cli/package.json)
- [strands-cli/scripts/copy-python-runtime.js](strands-cli/scripts/copy-python-runtime.js)
- [strands-cli/src/tui/project/export.ts](strands-cli/src/tui/project/export.ts)
- [strands-cli/test/ink-text-cache.test.ts](strands-cli/test/ink-text-cache.test.ts)
- [strands-cli/test/tui-agent-configuration.test.ts](strands-cli/test/tui-agent-configuration.test.ts)
- [strands-cli/test/tui-agent-project.test.ts](strands-cli/test/tui-agent-project.test.ts)

</details>



### Purpose & Scope

This page documents the internal architecture and view layer of the Strands CLI (`@strands-agents/cli`), built using React and Ink [strands-cli/package.json:75] to render rich interactive terminal user interfaces (TUIs). It covers the Ink component tree topology, chat transcript streaming views, sidebar control panels, command palette routing, theme application, prompt editor mechanisms, and rendering optimizations such as bounded text caching for Ink text measurement [strands-cli/package.json:11, strands-cli/test/ink-text-cache.test.ts:24].

---

### Ink React Component Hierarchy & App Root

The Strands TUI is structured around a top-level Ink React component tree that manages state lifecycle, asynchronous message streaming, and layout framing. The root application mounts a chat root container that coordinates the active conversation transcript, user input prompts, and side-by-side or overlay configuration panels.

```mermaid
graph TD
    AppRoot["AppRoot (strands-cli/src/tui/app.tsx)"] --> ChatRoot["ChatRoot (strands-cli/src/tui/chat-root.tsx)"]
    ChatRoot --> Transcript["TranscriptView (strands-cli/src/tui/transcript.tsx)"]
    ChatRoot --> PromptEditor["PromptEditor (strands-cli/src/tui/prompt-editor.tsx)"]
    ChatRoot --> CommandPalette["CommandPalette (strands-cli/src/tui/command-palette.tsx)"]
    ChatRoot --> Panels["PanelContainer (strands-cli/src/tui/panels/index.tsx)"]
    
    Panels --> ModelPanel["ModelPanel"]
    Panels --> SessionsPanel["SessionsPanel"]
    Panels --> SettingsPanel["SettingsPanel"]
    Panels --> AgentsPanel["AgentsPanel"]

    classDef codeEntity fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class AppRoot,ChatRoot,Transcript,PromptEditor,CommandPalette,Panels codeEntity;
```
*Figure 1: Natural language to code entity mapping of the TUI component tree.*

Sources: `strands-cli/package.json`, `strands-cli/test/ink-text-cache.test.ts`

---

### Sidebar & Navigation Panels

The TUI sidebar houses multiple specialized views designed for session management, model selection, environment settings, and multi-agent coordination. Each panel acts as a controlled sub-view interacting with the central TUI state store.

```mermaid
graph LR
    Subsystem["TUI Sidebar Subsystem"] --> ModelSelection["Model SelectionPanel"]
    Subsystem --> SessionMgmt["Sessions Panel"]
    Subsystem --> SettingsConfig["Settings Panel"]
    Subsystem --> AgentsCoord["Agents Orchestration Panel"]

    ModelSelection --> ModelCode["model/packages.ts & config.ts"]
    SessionMgmt --> SessionCode["tui/project/export.ts"]
    SettingsConfig --> SettingsCode["tui/config.ts"]
    AgentsCoord --> AgentsCode["harnessAgentOptionsFromConfig"]

    classDef codeEntity fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class ModelCode,SessionCode,SettingsCode,AgentsCode codeEntity;
```
*Figure 2: Subsystem mapping between sidebar panels and underlying configuration modules.*

- **Model Panel**: Exposes provider-specific routing and model parameters (such as Bedrock, Anthropic, and OpenAI options). Sources map to provider packaging files `[strands-cli/src/tui/project/export.ts:13]()`.
- **Sessions Panel**: Handles checkpoint restoration, session export/import mechanics `[strands-cli/src/tui/project/export.ts:28]()`, and workspace state.
- **Settings & Config**: Manages persistent configuration stores `[strands-cli/test/tui-agent-project.test.ts:18]()` and environment variable bindings.
- **Agents Panel**: Displays active agent parameters, skills, and registered multi-agent configurations.

Sources: `strands-cli/src/tui/project/export.ts`, `strands-cli/test/tui-agent-project.test.ts`

---

### Interactive Controls: Command Palette, Prompt Editor & Themes

User inputs and navigation actions are mediated by three high-frequency interactive primitives:

1. **Command Palette (`CommandPalette`)**: Provides fuzzy-matched command dispatch for switching sessions, clearing histories, toggling panels, and invoking tool actions.
2. **Prompt Editor (`PromptEditor`)**: A multi-line terminal text input component supporting syntax highlighting primitives, history navigation, and clipboard operations.
3. **Themes & Styling**: Terminal color and style mappings built on top of ANSI escape sequences, ensuring uniform contrast across dark and light terminal emulators.

Sources: `strands-cli/package.json`

---

### Rendering & Caching Optimizations

Because Ink layout and text-wrapping computations (`wrap-text.js`, `measure-text.js`) can become CPU-bound during high-throughput message streaming, the Strands CLI introduces a bounded text cache (`TextCache`) injected via Node.js module imports `[strands-cli/package.json:10-12]`.

```mermaid
sequenceDiagram
    participant Ink as "Ink Layout Engine"
    participant Cache as "TextCache (#ink-text-cache)"
    participant Store as "Bounded Map & Size Store"

    Ink->>Cache: "get(cacheKey)"
    alt Cache Hit
        Cache-->>Ink: "Return wrapped text / metrics"
    else Cache Miss
        Cache->>Store: "Compute & insert entry"
        Store-->>Cache: "Enforce byte & count limits"
        Cache-->>Ink: "Return computed result"
    end
```
*Figure 3: Sequence of bounded text cache lookups during Ink layout passes.*

The cache implementation bounds both entry counts and retained text sizes to prevent memory leaks during long-running interactive sessions `[strands-cli/test/ink-text-cache.test.ts:24]`:

```typescript
const cache = new TextCache()
cache.set('sentinel', 'value')
// Enforces strict memory and count thresholds
```

Sources: `strands-cli/package.json`, `strands-cli/test/ink-text-cache.test.ts`

---

# Page: CLI Setup, Providers & Projects

# CLI Setup, Providers & Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/harness-cli-integration-test.yml](.github/workflows/harness-cli-integration-test.yml)
- [.github/workflows/harness-cli-security-audit.yml](.github/workflows/harness-cli-security-audit.yml)
- [.github/workflows/harness-cli-test-lint.yml](.github/workflows/harness-cli-test-lint.yml)
- [.github/workflows/harness-cli-test-package-pack.yml](.github/workflows/harness-cli-test-package-pack.yml)
- [.github/workflows/python-check-markdown-links.yml](.github/workflows/python-check-markdown-links.yml)
- [.github/workflows/python-pr-and-push.yml](.github/workflows/python-pr-and-push.yml)
- [.github/workflows/release-harness-cli.yml](.github/workflows/release-harness-cli.yml)
- [strands-cli/package-lock.json](strands-cli/package-lock.json)
- [strands-cli/package.json](strands-cli/package.json)
- [strands-cli/scripts/copy-python-runtime.js](strands-cli/scripts/copy-python-runtime.js)
- [strands-cli/src/tui/project/export.ts](strands-cli/src/tui/project/export.ts)
- [strands-cli/src/tui/provider/packages.ts](strands-cli/src/tui/provider/packages.ts)
- [strands-cli/src/tui/view/setup-wizard/providers.ts](strands-cli/src/tui/view/setup-wizard/providers.ts)
- [strands-cli/test/ink-text-cache.test.ts](strands-cli/test/ink-text-cache.test.ts)
- [strands-cli/test/tui-agent-configuration.test.ts](strands-cli/test/tui-agent-configuration.test.ts)
- [strands-cli/test/tui-agent-project.test.ts](strands-cli/test/tui-agent-project.test.ts)
- [strands-cli/test/tui-provider-packages.test.ts](strands-cli/test/tui-provider-packages.test.ts)

</details>



This leaf page covers the technical implementation of the `strands-cli` package (`@strands-agents/cli`), specifically focusing on the setup wizard, provider package resolution, model configuration, project export/import serialization, session storage management, permissions, workspace layouts, skills integration, and its embedded voice and Agent Client Protocol (ACP) capabilities.

---

## 1. Setup Wizard & Provider Package Resolution

The Strands CLI bootstrap and configuration process is orchestrated via an interactive React/Ink setup wizard [strands-cli/src/tui/view/setup-wizard/providers.ts:1-97] that detects available environment credentials and resolves required provider SDK dependencies. 

The `PROVIDERS` registry defines supported model providers (`bedrock`, `bedrock-mantle`, `anthropic`, `openai`, `google`, `ollama`, `litellm`), their default models, and required authentication environment keys [strands-cli/src/tui/view/setup-wizard/providers.ts:43-80].

```mermaid
graph TD
    sub5["User Launch"] --> setupWizard["setupWizard() view"]
    setupWizard --> checkEnv["DetectedProviderEnvironment evaluation"]
    checkEnv --> assessmentEval["providerAssessment()"]
    assessmentEval --> checkPkg{"missingProviderPackage()"}
    checkPkg -- "Missing" --> errState["Display Reinstall Warning"]
    checkPkg -- "Available" --> credCheck["Validate AWS/API Credentials"]
    credCheck --> quickstartGen["quickstartDraft() creation"]

    style setupWizard fill:#fff,stroke:#000,stroke-width:1px
    style assessmentEval fill:#fff,stroke:#000,stroke-width:1px
    style quickstartGen fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Setup wizard assessment and provider resolution pipeline bridging configuration selection to validation [strands-cli/src/tui/view/setup-wizard/providers.ts:43-186].*

Sources: `strands-cli/src/tui/view/setup-wizard/providers.ts` [strands-cli/src/tui/view/setup-wizard/providers.ts:1-186]

---

## 2. Model & Provider Configuration

Model strings in the CLI are parsed to identify underlying provider prefixes (e.g., `bedrock/`, `anthropic/`, `openai/`). The configuration subsystem validates model compatibility, particularly concerning native web search capabilities.

Functions like `compatibleProfile()` and `exaWebSearchActive()` evaluate whether an agent configuration requires explicit search fallbacks or if search tools must be pruned when unsupported by the selected model [strands-cli/src/tui/view/setup-wizard/providers.ts:100-118].

```mermaid
graph TD
    configInput["HarnessAgentConfig profile"] --> modelCheck["providerSupportsWebSearch(model)"]
    modelCheck -- "True" --> retainSearch["Retain native search configuration"]
    modelCheck -- "False" --> fallbackEval["webSearchFallback(builtinTools)"]
    fallbackEval -- "exa" --> keepExa["Preserve Exa fallback search tool"]
    fallbackEval -- "other/none" --> pruneSearch["withoutProfileTool('web_search')"]

    style configInput fill:#fff,stroke:#000,stroke-width:1px
    style modelCheck fill:#fff,stroke:#000,stroke-width:1px
    style pruneSearch fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Profile normalization and web search capability routing logic [strands-cli/src/tui/view/setup-wizard/providers.ts:100-118].*

Sources: `strands-cli/src/tui/view/setup-wizard/providers.ts` [strands-cli/src/tui/view/setup-wizard/providers.ts:100-118]

---

## 3. Project Export, Import & Workspace

The CLI allows packaging agent configurations and complete workspaces into portable `.zip` archives via `exportAgentProject()` and `writeAgentProject()` [strands-cli/src/tui/project/export.ts:28-92]. Exported projects contain self-contained agent scripts (`agent.ts` or `agent.py`) configured through `@strands-agents/harness` without runtime coupling to the CLI itself [strands-cli/src/tui/project/export.ts:28-74].

```mermaid
graph TD
    exportCall["exportAgentProject(profile, language, skillPaths)"] --> getDest["chooseSaveFile() / destination"]
    getDest --> writeProj["writeAgentProject()"]
    writeProj --> discSkills["discoverSkillPackages()"]
    writeProj --> privPaths["profilePrivatePaths() scope check"]
    writeProj --> portableCfg["portableConfig() generation"]
    portableCfg --> zipBuild["ZipFile() compression via yazl"]
    zipBuild --> fileWrite["writeFile() destination archive"]

    style exportCall fill:#fff,stroke:#000,stroke-width:1px
    style writeProj fill:#fff,stroke:#000,stroke-width:1px
    style zipBuild fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 3: Agent project serialization and zip archive generation workflow [strands-cli/src/tui/project/export.ts:28-92].*

Sources: `strands-cli/src/tui/project/export.ts` [strands-cli/src/tui/project/export.ts:28-92]

---

## 4. Session Storage, Permissions, Workspace & Skills

State management in exportable configurations isolates private operational directories. `profilePrivatePaths()` inspects session and memory configurations to prevent private runtime state (such as `.agent/sessions` and `.agent/memory`) from leaking into shared source trees or exported archives [strands-cli/src/tui/project/export.ts:94-103]. 

Source project exports (`exportSourceProject()`) enforce boundary checks against local directories, filtering out environment files (`.env`, `.env.local`), dependency caches (`.strands-dependencies`), and internal markers [strands-cli/src/tui/project/export.ts:105-179].

Sources: `strands-cli/src/tui/project/export.ts` [strands-cli/src/tui/project/export.ts:94-179]

---

## 5. Voice & Agent Client Protocol (ACP) Integration

The CLI integrates real-time capabilities via external protocols and embedded runtimes:
- **Agent Client Protocol (ACP)**: Uses `@agentclientprotocol/sdk` to expose standard client messaging interfaces for IDE and external client orchestrations [strands-cli/package.json:62].
- **Voice Integration**: Bundles Python-based voice sidecar runtime scripts (`src/tui/voice/sidecar.py`) packaged with the CLI distribution assets [strands-cli/package.json:16].
- **Ink Rendering Safeguards**: Implements a bounded text cache (`#ink-text-cache`) to optimize layout measurements and rendering performance inside terminal UI views [strands-cli/package.json:10-12].

Sources: `strands-cli/package.json` [strands-cli/package.json:1-97]

---

# Page: Sandboxes & Execution Environments

# Sandboxes & Execution Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/sandbox/__init__.py](strands-py/src/strands/sandbox/__init__.py)
- [strands-py/src/strands/sandbox/docker.py](strands-py/src/strands/sandbox/docker.py)
- [strands-py/src/strands/sandbox/not_a_sandbox_local_environment.py](strands-py/src/strands/sandbox/not_a_sandbox_local_environment.py)
- [strands-py/src/strands/sandbox/ssh.py](strands-py/src/strands/sandbox/ssh.py)
- [strands-py/tests/strands/agent/test_agent_sandbox.py](strands-py/tests/strands/agent/test_agent_sandbox.py)
- [strands-py/tests/strands/sandbox/test_docker.py](strands-py/tests/strands/sandbox/test_docker.py)
- [strands-py/tests/strands/sandbox/test_ssh.py](strands-py/tests/strands/sandbox/test_ssh.py)
- [strands-py/tests_integ/sandbox/test_docker.py](strands-py/tests_integ/sandbox/test_docker.py)
- [strands-ts/src/__fixtures__/test-sandbox.node.ts](strands-ts/src/__fixtures__/test-sandbox.node.ts)
- [strands-ts/src/sandbox/__tests__/docker.test.node.ts](strands-ts/src/sandbox/__tests__/docker.test.node.ts)
- [strands-ts/src/sandbox/__tests__/ssh.test.node.ts](strands-ts/src/sandbox/__tests__/ssh.test.node.ts)
- [strands-ts/src/sandbox/base.ts](strands-ts/src/sandbox/base.ts)
- [strands-ts/src/sandbox/constants.ts](strands-ts/src/sandbox/constants.ts)
- [strands-ts/src/sandbox/docker.ts](strands-ts/src/sandbox/docker.ts)
- [strands-ts/src/sandbox/posix-shell.ts](strands-ts/src/sandbox/posix-shell.ts)
- [strands-ts/src/sandbox/ssh.ts](strands-ts/src/sandbox/ssh.ts)
- [strands-ts/test/integ/sandbox/docker.test.node.ts](strands-ts/test/integ/sandbox/docker.test.node.ts)

</details>



The Strands SDK provides a robust sandbox abstraction layer designed to execute untrusted code or system commands in isolated environments. This architecture ensures that LLM-generated code—such as bash scripts or Python snippets—runs within a controlled boundary, preventing accidental or malicious impact on the host system.

## Purpose & Scope

This page provides a high-level overview of the sandbox abstraction and execution environments used by shell and bash tools across both SDKs (`strands-py` and `strands-ts`). For deep technical details on specific sandboxes, process streaming, and error handling, see the child pages:
- [Docker & SSH Sandboxes](#12.1)
- [Process Streaming & Sandbox Errors](#12.2)

Sources: [strands-ts/src/sandbox/base.ts:1-41](), [strands-py/src/strands/sandbox/__init__.py:1-32]()

## Sandbox Architecture & PosixShell

The sandbox system is built around a provider-agnostic interface that allows agents to interact with remote or containerized filesystems and shells as if they were local. The core of this system is the `Sandbox` base class [`strands-ts/src/sandbox/base.ts:42-189`]() in TypeScript and `Sandbox` [`strands-py/src/strands/sandbox/base.py:1-189`]() (implied via module exports) in Python, which defines the contract for execution and file manipulation.

Most sandboxes in the SDK inherit from `PosixShellSandbox` [`strands-ts/src/sandbox/posix-shell.ts:65`]() / [`strands-py/src/strands/sandbox/posix_shell.py:1-130`]() (implied). This class provides default implementations for complex operations (like reading/writing files or listing directories) by translating them into standard POSIX shell commands.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "IsolatedEnvironment"
        "RemoteHost"
        "Container"
    end

    subgraph "Code Entity Space"
        "Sandbox[Sandbox Class]" 
        "PosixShellSandbox[PosixShellSandbox Class]"
        "DockerSandbox[DockerSandbox Class]"
        "SshSandbox[SshSandbox Class]"
        "streamProcess[_stream_process Function]"
    end

    "IsolatedEnvironment" --- "Sandbox"
    "RemoteHost" --- "SshSandbox"
    "Container" --- "DockerSandbox"
    
    "Sandbox" --> "PosixShellSandbox"
    "PosixShellSandbox" --> "DockerSandbox"
    "PosixShellSandbox" --> "SshSandbox"
    
    "DockerSandbox" -.-> "streamProcess"
    "SshSandbox" -.-> "streamProcess"
```
**Sources:** [strands-ts/src/sandbox/base.ts:42](), [strands-ts/src/sandbox/posix-shell.ts:65](), [strands-ts/src/sandbox/docker.ts:36](), [strands-ts/src/sandbox/ssh.ts:92]()

## Sandbox Implementations Overview

The SDK provides primary production-grade sandboxes and utilities for testing:

| Sandbox Type | Implementation | Description |
| :--- | :--- | :--- |
| **Docker** | `DockerSandbox` | Executes commands in a running container via `docker exec`. |
| **SSH** | `SshSandbox` | Connects to a remote host via OpenSSH for execution. |
| **Test** | `TestSandbox` | Utility for testing that runs commands in a local directory via `sh -c`. |

### Docker Sandbox
The `DockerSandbox` [`strands-ts/src/sandbox/docker.ts:36`]() / [`strands-py/src/strands/sandbox/docker.py:19`]() targets a specific container ID. It supports setting a custom `user` and `workingDir` [`strands-ts/src/sandbox/docker.ts:16-33`]() / [`strands-py/src/strands/sandbox/docker.py:27`]() (implied). Unlike SSH, it passes environment variables directly via the `-e` flag [`strands-ts/src/sandbox/docker.ts:60-68`]() / [`strands-py/src/strands/sandbox/docker.py:80-87`](), avoiding shell quoting for those values. It automatically vends `sandbox_file_editor` and `sandbox_shell` tools [`strands-ts/src/sandbox/docker.ts:83-96`]() / [`strands-py/src/strands/sandbox/docker.py:99-117`].

### SSH Sandbox
The `SshSandbox` [`strands-ts/src/sandbox/ssh.ts:92`]() / [`strands-py/src/strands/sandbox/ssh.py:67`]() is stateless; each command execution spawns a fresh `ssh` process. It includes an AppSec-approved `ALLOWED_SSH_OPTIONS` allowlist [`strands-ts/src/sandbox/ssh.ts:17-52`]() / [`strands-py/src/strands/sandbox/ssh.py:23-60`]() to prevent unsafe configurations like `ProxyCommand` or `LocalForward`. Like the Docker backend, it vends tools specialized for the remote host [`strands-ts/src/sandbox/ssh.ts:157-168]`].

For detailed configuration, environment lifecycle, and child implementations, see **[Docker & SSH Sandboxes](#12.1)**.

Sources: [strands-ts/src/sandbox/docker.ts:36-96](), [strands-ts/src/sandbox/ssh.ts:92-169](), [strands-ts/src/__fixtures__/test-sandbox.node.ts:13-30](), [strands-py/src/strands/sandbox/docker.py:19-117](), [strands-py/src/strands/sandbox/ssh.py:67-180]()

## Execution, Streaming & Data Structures

All sandboxes rely on process streaming modules to bridge child processes with async generators, allowing agents to receive real-time output chunks and manage execution timeouts or cancellation signals.

```mermaid
sequenceDiagram
    participant A as "Agent/Tool"
    participant S as "Sandbox(Docker/SSH)"
    participant P as "streamProcess"
    participant C as "OSProcess"

    A->>S: "executeStreaming(command)"
    S->>P: "spawn(binary, args)"
    P->>C: "exec"
    C-->>P: "stdout/stderr data"
    P-->>A: "yield StreamChunk"
    C-->>P: "exit code"
    P-->>A: "yield ExecutionResult"
```
**Sources:** [strands-ts/src/sandbox/stream-process.ts:1-181](), [strands-py/src/strands/sandbox/stream_process.py:1-133]()

### Key Data Structures
- **`StreamChunk`**: A packet of output containing data and source (`stdout` or `stderr`).
- **`ExecutionResult`**: The final summary containing `exitCode`, full captured output, and `outputFiles`.
- **`ExecuteOptions`**: Configuration for a specific run (`timeout`, `signal`, `env`).
- **`FileInfo`**: Metadata for directory listings (`name`, `isDir`).

For details on process streaming, error management, and timeout taxonomy, see **[Process Streaming & Sandbox Errors](#12.2)**.

Sources: [strands-ts/src/sandbox/types.ts:1-61](), [strands-ts/src/sandbox/base.ts:15-28]()

---

## Child Pages
- **[Docker & SSH Sandboxes](#12.1)**: Details the Docker sandbox container lifecycle, SSH remote host shell execution, key authentication, `SandboxBase`/`PosixShell`, constants, and the local non-sandbox environment.
- **[Process Streaming & Sandbox Errors](#12.2)**: Covers `stream-process` implementations for incremental stdout/stderr capture, execution timeouts, signal handling, and the sandbox error taxonomy across both SDKs.

---

# Page: Docker & SSH Sandboxes

# Docker & SSH Sandboxes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/sandbox/__init__.py](strands-py/src/strands/sandbox/__init__.py)
- [strands-py/src/strands/sandbox/docker.py](strands-py/src/strands/sandbox/docker.py)
- [strands-py/src/strands/sandbox/not_a_sandbox_local_environment.py](strands-py/src/strands/sandbox/not_a_sandbox_local_environment.py)
- [strands-py/src/strands/sandbox/ssh.py](strands-py/src/strands/sandbox/ssh.py)
- [strands-py/tests/strands/agent/test_agent_sandbox.py](strands-py/tests/strands/agent/test_agent_sandbox.py)
- [strands-py/tests/strands/sandbox/test_docker.py](strands-py/tests/strands/sandbox/test_docker.py)
- [strands-py/tests/strands/sandbox/test_ssh.py](strands-py/tests/strands/sandbox/test_ssh.py)
- [strands-py/tests_integ/sandbox/test_docker.py](strands-py/tests_integ/sandbox/test_docker.py)
- [strands-ts/src/__fixtures__/test-sandbox.node.ts](strands-ts/src/__fixtures__/test-sandbox.node.ts)
- [strands-ts/src/sandbox/__tests__/docker.test.node.ts](strands-ts/src/sandbox/__tests__/docker.test.node.ts)
- [strands-ts/src/sandbox/__tests__/ssh.test.node.ts](strands-ts/src/sandbox/__tests__/ssh.test.node.ts)
- [strands-ts/src/sandbox/base.ts](strands-ts/src/sandbox/base.ts)
- [strands-ts/src/sandbox/constants.ts](strands-ts/src/sandbox/constants.ts)
- [strands-ts/src/sandbox/docker.ts](strands-ts/src/sandbox/docker.ts)
- [strands-ts/src/sandbox/posix-shell.ts](strands-ts/src/sandbox/posix-shell.ts)
- [strands-ts/src/sandbox/ssh.ts](strands-ts/src/sandbox/ssh.ts)
- [strands-ts/test/integ/sandbox/docker.test.node.ts](strands-ts/test/integ/sandbox/docker.test.node.ts)

</details>



The Strands SDK provides a robust sandbox abstraction layer for executing untrusted code and shell commands in isolated environments. This system is designed to support various backends—primarily Docker and SSH—while maintaining a consistent interface for vended tools like `sandbox_shell` and `sandbox_file_editor`. The architecture is implemented identically across both the TypeScript (`strands-ts`) and Python (`strands-py`) SDKs.

## Sandbox Architecture

The sandbox system is built on an abstract base class hierarchy rooted in POSIX-compatible shell operations. 

### SandboxBase and PosixShell

The `Sandbox` abstract class defines the core interface for command execution, code interpretation, and file manipulation `[strands-ts/src/sandbox/base.ts:42-121]()`. The `PosixShellSandbox` class extends `Sandbox` and serves as the primary implementation base for remote environments (`DockerSandbox`, `SshSandbox`, and test environments) `[strands-ts/src/sandbox/posix-shell.ts:65-69]()`. It provides default high-level file and code operations by translating them into low-level shell streams:

| Operation | Implementation Strategy in `PosixShellSandbox` | Code Reference |
| :--- | :--- | :--- |
| `readFile` | Executes `base64 < path` and decodes raw bytes | `[strands-ts/src/sandbox/posix-shell.ts:79-85]()` |
| `writeFile` | Encodes bytes in base64 and pipes to `base64 -d` with parent directory creation | `[strands-ts/src/sandbox/posix-shell.ts:87-96]()` |
| `listFiles` | Runs `test -d` check and lists files via `env QUOTING_STYLE=literal ls -1ap` | `[strands-ts/src/sandbox/posix-shell.ts:105-129]()` |
| `executeCodeStreaming` | Wraps code in a base64 heredoc and pipes directly to the target language interpreter | `[strands-ts/src/sandbox/posix-shell.ts:66-77]()` |

### Entity Mapping: Natural Language to Code

The following diagram bridges high-level sandbox concepts to their exact class and function implementations across the codebase.

**Sandbox Implementation Map**
```mermaid
graph TD
    subgraph "Interface&Base"
        Sandbox["Sandbox (base.ts)"]
        PosixShellSandbox["PosixShellSandbox (posix-shell.ts)"]
        Sandbox --> PosixShellSandbox
    end

    subgraph "ConcreteSandboxes"
        DockerSandbox["DockerSandbox (docker.ts)"]
        SshSandbox["SshSandbox (ssh.ts)"]
        TestSandbox["TestSandbox (test-sandbox.node.ts)"]
        PosixShellSandbox --> DockerSandbox
        PosixShellSandbox --> SshSandbox
        PosixShellSandbox --> TestSandbox
    end

    subgraph "ExecutionEngine"
        streamProcess["streamProcess (stream-process.ts)"]
        DockerSandbox --> streamProcess
        SshSandbox --> streamProcess
        TestSandbox --> streamProcess
    end

    subgraph "EnvironmentValidation"
        validateEnvKeys["validateEnvKeys"]
        ENV_KEY_PATTERN["ENV_KEY_PATTERN"]
        buildShellEnvPrefix["buildShellEnvPrefix"]
        shellQuote["shellQuote"]
        validateEnvKeys --> ENV_KEY_PATTERN
        buildShellEnvPrefix --> shellQuote
    end
```
**Sources:** [strands-ts/src/sandbox/base.ts:42-121](), [strands-ts/src/sandbox/posix-shell.ts:65-130](), [strands-ts/src/sandbox/docker.ts:36-81](), [strands-ts/src/sandbox/ssh.ts:92-155](), [strands-ts/src/__fixtures__/test-sandbox.node.ts:13-30]().

---

## Docker Sandbox

The `DockerSandbox` executes commands inside a running Docker container via `docker exec` `[strands-ts/src/sandbox/docker.ts:36-36]()`. It accepts options for container identification, working directory override, and user impersonation `[strands-ts/src/sandbox/docker.ts:16-33]()`.

### Execution Mechanism & Argv Construction
*   **Argument Separator**: Every execution uses `--` to terminate flag parsing before the container identifier, preventing container names prefixed with dashes (e.g., `--privileged`) from being parsed as options `[strands-ts/src/sandbox/docker.ts:70-74]()`.
*   **Environment Passing**: Environment variables are supplied via `-e` flags. Because arguments are passed directly via process `argv` rather than interpolated into a shell command string, values do not require shell-quoting `[strands-ts/src/sandbox/docker.ts:60-68]()`.
*   **Tool Vending**: Automatically vends `sandbox_file_editor` and `sandbox_shell` bound to the container context `[strands-ts/src/sandbox/docker.ts:83-95]()`.

**Sources:** [strands-ts/src/sandbox/docker.ts:36-96](), [strands-ts/src/sandbox/__tests__/docker.test.node.ts:21-95](), [strands-py/src/strands/sandbox/docker.py:19-117]().

---

## SSH Sandbox

The `SshSandbox` facilitates remote command execution via OpenSSH `[strands-ts/src/sandbox/ssh.ts:92-92]()`. It is entirely stateless: each `executeStreaming` invocation spawns a fresh `ssh` process `[strands-ts/src/sandbox/ssh.ts:88-91]()`.

### Configuration and Security Allowlist
*   **Batch Mode**: Forces `BatchMode=yes` to suppress interactive password prompts, requiring key-based authentication `[strands-ts/src/sandbox/ssh.ts:127-134]()`.
*   **Host Verification**: Uses `StrictHostKeyChecking=accept-new` by default (or `no` if `allowUnknownHosts` is true) `[strands-ts/src/sandbox/ssh.ts:72-75]()`.
*   **SSH Option Filtering**: To prevent arbitrary command execution or tunneling vulnerabilities (e.g., via `ProxyCommand` or `Include`), the SDK enforces an `ALLOWED_SSH_OPTIONS` set `[strands-ts/src/sandbox/ssh.ts:17-52]()`. Unknown options throw an error at construction unless `allowUnsafeSshOptions` is set `[strands-ts/src/sandbox/ssh.ts:109-116]()`.

**Sources:** [strands-ts/src/sandbox/ssh.ts:17-169](), [strands-ts/src/sandbox/__tests__/ssh.test.node.ts:31-98](), [strands-py/src/strands/sandbox/ssh.py:20-180]().

---

## Streaming Execution Flow & Environment Handling

Sandboxes convert lower-level process execution into async generators using `streamProcess` `[strands-ts/src/sandbox/stream-process.ts:1-10]()`.

**Execution Data Flow**
```mermaid
sequenceDiagram
    participant Consumer as "Agent/Tool"
    participant Sandbox as "DockerSandbox/SshSandbox"
    participant StreamProcess as "streamProcess (stream-process.ts)"
    participant ChildProcess as "child_process (spawn)"

    Consumer->>Sandbox: "execute(command, options)"
    Sandbox->>StreamProcess: "spawn(program, args, options)"
    activate StreamProcess
    StreamProcess->>ChildProcess: "spawn()"
    
    loop Output Streams
        ChildProcess-->>StreamProcess: "stdout/stderr data chunk"
        StreamProcess->>Consumer: "yield StreamChunk"
    end

    ChildProcess-->>StreamProcess: "exit event"
    StreamProcess->>Consumer: "yield ExecutionResult"
    deactivate StreamProcess
```
**Sources:** [strands-ts/src/sandbox/base.ts:135-142](), [strands-ts/src/sandbox/docker.ts:48-81](), [strands-ts/src/sandbox/ssh.ts:119-155]()

### Environment Variables & Quoting
For shell-backed remote environments (such as SSH), `buildShellEnvPrefix` constructs an `export KEY='VALUE' && ...` prefix `[strands-ts/src/sandbox/posix-shell.ts:38-45]()`. Keys are validated against `ENV_KEY_PATTERN` `[strands-ts/src/sandbox/posix-shell.ts:17-26]()`, and values are escaped using `shellQuote` to ensure environment variables propagate across shell pipe stages correctly `[strands-ts/src/sandbox/posix-shell.ts:33-35]()`.

**Sources:** [strands-ts/src/sandbox/posix-shell.ts:20-45]()

---

## Test Infrastructure & Local Environments

To facilitate testing without a live daemon or remote host, the SDK includes local test utilities.

### TestSandbox
The `TestSandbox` class extends `PosixShellSandbox` to execute commands inside a specified local working directory using standard shell execution while exercising the full `PosixShellSandbox` encoding and parsing logic `[strands-ts/src/__fixtures__/test-sandbox.node.ts:13-30]()`.

**Sources:** [strands-ts/src/__fixtures__/test-sandbox.node.ts:1-30]()

---

# Page: Process Streaming & Sandbox Errors

# Process Streaming & Sandbox Errors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/sandbox/errors.py](strands-py/src/strands/sandbox/errors.py)
- [strands-py/src/strands/sandbox/stream_process.py](strands-py/src/strands/sandbox/stream_process.py)
- [strands-py/tests/strands/sandbox/test_stream_process.py](strands-py/tests/strands/sandbox/test_stream_process.py)
- [strands-ts/src/sandbox/__tests__/errors.test.node.ts](strands-ts/src/sandbox/__tests__/errors.test.node.ts)
- [strands-ts/src/sandbox/__tests__/posix-shell.test.node.ts](strands-ts/src/sandbox/__tests__/posix-shell.test.node.ts)
- [strands-ts/src/sandbox/errors.ts](strands-ts/src/sandbox/errors.ts)
- [strands-ts/src/sandbox/stream-process.ts](strands-ts/src/sandbox/stream-process.ts)

</details>



This page details the process streaming infrastructure, wall-clock timeout supervision, process tree cleanup mechanisms, and error taxonomies implemented in both the TypeScript SDK (`strands-ts`) and Python SDK (`strands-py`). These components serve as the underlying execution engine for sandboxed shell commands, containerized tool invocations, and code interpreters.

---

## 1. Process Streaming Architecture & Data Flow

Both SDKs provide an incremental process streaming primitive (`streamProcess` in TypeScript [strands-ts/src/sandbox/stream-process.ts:47-51]() and `_stream_process` in Python [strands-py/src/strands/sandbox/stream_process.py:42-48]()) that bridges underlying operating system process outputs into asynchronous generators. This allows agents to stream `stdout` and `stderr` chunks in real-time while eventually resolving to an aggregate execution result.

```mermaid
graph TD
    subgraph "TypeScript Execution Engine"
        TS_CALL["streamProcess(command, args, options)"] --> TS_SPAWN["spawn(command, args)"]
        TS_SPAWN --> TS_LISTEN["Attach 'data', 'close', 'error' listeners synchronously"]
        TS_LISTEN --> TS_CHUNKS["Push StreamChunk to internal queue/array"]
        TS_CHUNKS --> TS_YIELD["Yields StreamChunk or final ExecutionResult"]
    end

    subgraph "Python Execution Engine"
        PY_CALL["_stream_process(program, args, timeout)"] --> PY_SPAWN["asyncio.create_subprocess_exec"]
        PY_SPAWN --> PY_PUMP["asyncio.gather(pump(stdout), pump(stderr))"]
        PY_PUMP --> PY_QUEUE["asyncio.Queue put(StreamChunk | None)"]
        PY_QUEUE --> PY_YIELD["Yields StreamChunk or final ExecutionResult"]
    end
```

**Sources:**
- `strands-ts/src/sandbox/stream-process.ts:47-187`
- `strands-py/src/strands/sandbox/stream_process.py:42-134`

---

## 2. Incremental Stdout/Stderr Capture & Encoding

To avoid blocking memory or dropping multibyte sequences split across chunk boundaries, both implementations enforce explicit stream encodings and buffer management.

### TypeScript Buffer & Encoding Handling
In `strands-ts`, standard output and error streams are explicitly set to `utf8` encoding before attaching data listeners [strands-ts/src/sandbox/stream-process.ts:52-57](). Incoming data events immediately push typed chunks (`StreamChunk`) into an internal array and wake any pending consumer promises [strands-ts/src/sandbox/stream-process.ts:88-100]().

```typescript
proc.stdout?.setEncoding('utf8')
proc.stderr?.setEncoding('utf8')
```

### Python Buffer & Chunk Sizing
In `strands-py`, the reader pump reads chunks of `_READ_CHUNK_SIZE` (64KB) from `asyncio.StreamReader` instances [strands-py/src/strands/sandbox/stream_process.py:23-23](). Data is decoded using error replacement (`data.decode(errors="replace")`) to prevent multi-byte decoding exceptions, accumulated into stream buffers, and forwarded to an `asyncio.Queue` [strands-py/src/strands/sandbox/stream_process.py:91-95]().

**Sources:**
- `strands-ts/src/sandbox/stream-process.ts:52-100`
- `strands-py/src/strands/sandbox/stream_process.py:23-99`

---

## 3. Timeouts, Cancellation, and Tree Termination

Both execution wrappers enforce strict timeout and task cancellation semantics, ensuring child processes and orphan subprocesses do not outlive their parent execution context.

```mermaid
graph TD
    subgraph "Timeout & Cancellation Lifecycle"
        TIMEOUT["Configured timeout elapses / AbortSignal fires"] --> TERMINATE["Terminate execution"]
        TERMINATE --> KILL_TREE["_kill_tree(proc) / SIGTERM fallback"]
        KILL_TREE --> PROCESS_GROUP["POSIX: killpg(pid, SIGKILL) / Windows: proc.kill()"]
        PROCESS_GROUP --> EOF["Pipe EOF reached / generator exits"]
        EOF --> FINALLY["Cleanup timers, remove event listeners, reap child"]
    end
```

### Key Behavioral Differences
* **Wall-Clock Timeouts**: Timeouts are measured from the exact moment of process spawn (`setTimeout` in TS [strands-ts/src/sandbox/stream-process.ts:138-142](), `asyncio.sleep` in Python [strands-py/src/strands/sandbox/stream_process.py:105-111]()). They are not reset by ongoing output streams.
* **Process Tree Reaping**: Python spawns child processes with `start_new_session=True` where supported (`_USE_PROCESS_GROUP`), enabling `os.killpg()` to destroy entire process trees (e.g., shell commands spawning background sleepers) [strands-py/src/strands/sandbox/stream_process.py:26-40](). TypeScript implements a two-stage termination routine, issuing `SIGTERM` followed by a 1-second grace period before escalating to `SIGKILL` [strands-ts/src/sandbox/stream-process.ts:77-86]().
* **Exit Code Mapping**: When a process is terminated by a signal, both SDKs map the exit code to `128 + signal_number` (e.g., `SIGKILL` (9) maps to exit code `137`) [strands-ts/src/sandbox/stream-process.ts:9-18](), [strands-py/src/strands/sandbox/stream_process.py:24-125]().

**Sources:**
- `strands-ts/src/sandbox/stream-process.ts:70-186`
- `strands-py/src/strands/sandbox/stream_process.py:33-134`

---

## 4. Sandbox Error Taxonomy

Both SDKs define a distinct hierarchy of execution errors. These errors inherit from standard built-in exceptions (`Error` in TypeScript, `TimeoutError` / `FileNotFoundError` in Python) to ensure backward compatibility with standard `try/catch` or `except` blocks, while providing specialized metadata attributes like captured partial outputs (`stdout` and `stderr`).

| Error Class Name | Base Exception | SDK Location | Key Properties / Behavior |
| :--- | :--- | :--- | :--- |
| `SandboxTimeoutError` | `TimeoutError` (Py)<br>`Error` (TS) | `strands-ts/src/sandbox/errors.ts`<br>`strands-py/src/strands/sandbox/errors.py` | Carries `stdout` and `stderr` captured prior to process termination. |
| `SandboxAbortError` | `Error` | `strands-ts/src/sandbox/errors.ts` | Thrown when an external `AbortSignal` triggers cancellation in TypeScript. |
| `SandboxPathNotFoundError` | `FileNotFoundError` (Py)<br>`Error` (TS) | `strands-ts/src/sandbox/errors.ts`<br>`strands-py/src/strands/sandbox/errors.py` | Distinguishes genuine file/directory absence from general permission or transport errors. |

### Code Implementation Example (Python)
```python
class SandboxTimeoutError(TimeoutError):
    def __init__(self, seconds: float | None, stdout: str = "", stderr: str = "") -> None:
        super().__init__(f"Execution timed out after {seconds} seconds")
        self.stdout = stdout
        self.stderr = stderr
```

### Code Implementation Example (TypeScript)
```typescript
export class SandboxTimeoutError extends Error {
  constructor(
    seconds: number,
    readonly stdout = '',
    readonly stderr = ''
  ) {
    super(`Execution timed out after ${seconds} seconds`)
    this.name = 'SandboxTimeoutError'
  }
}
```

**Sources:**
- `strands-ts/src/sandbox/errors.ts:1-44`
- `strands-py/src/strands/sandbox/errors.py:1-43`

---

# Page: Bidirectional Streaming (Bidi)

# Bidirectional Streaming (Bidi)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/experimental/bidi/agent/_reconnect_timer.py](strands-py/src/strands/experimental/bidi/agent/_reconnect_timer.py)
- [strands-py/src/strands/experimental/bidi/agent/agent.py](strands-py/src/strands/experimental/bidi/agent/agent.py)
- [strands-py/src/strands/experimental/bidi/agent/loop.py](strands-py/src/strands/experimental/bidi/agent/loop.py)
- [strands-py/src/strands/experimental/bidi/models/bedrock.py](strands-py/src/strands/experimental/bidi/models/bedrock.py)
- [strands-py/src/strands/experimental/bidi/models/google.py](strands-py/src/strands/experimental/bidi/models/google.py)
- [strands-py/src/strands/experimental/bidi/models/model.py](strands-py/src/strands/experimental/bidi/models/model.py)
- [strands-py/src/strands/experimental/bidi/models/openai.py](strands-py/src/strands/experimental/bidi/models/openai.py)
- [strands-py/tests/strands/experimental/bidi/agent/test_agent.py](strands-py/tests/strands/experimental/bidi/agent/test_agent.py)
- [strands-py/tests/strands/experimental/bidi/agent/test_loop.py](strands-py/tests/strands/experimental/bidi/agent/test_loop.py)
- [strands-py/tests/strands/experimental/bidi/agent/test_reconnect_timer.py](strands-py/tests/strands/experimental/bidi/agent/test_reconnect_timer.py)
- [strands-py/tests/strands/experimental/bidi/models/test_bedrock.py](strands-py/tests/strands/experimental/bidi/models/test_bedrock.py)
- [strands-py/tests/strands/experimental/bidi/models/test_google.py](strands-py/tests/strands/experimental/bidi/models/test_google.py)
- [strands-py/tests/strands/experimental/bidi/models/test_model.py](strands-py/tests/strands/experimental/bidi/models/test_model.py)
- [strands-py/tests/strands/experimental/bidi/models/test_openai.py](strands-py/tests/strands/experimental/bidi/models/test_openai.py)

</details>



The Bidirectional Streaming (Bidi) system is an experimental framework within the Strands SDK designed for real-time, low-latency interactions, particularly optimized for audio-to-audio and multi-modal conversations. Unlike standard request-response or unidirectional streaming loops, the Bidi architecture supports simultaneous input and output processing through persistent connections.

## Overview & Scope

This page serves as a high-level parent guide to the experimental Bidi architecture. For detailed implementation mechanics, refer to the child pages:
- **BidiAgent & Agent Loop**: See [BidiAgent & Agent Loop](#13.1) for API details, `_AgentLoop` generation tracking, turn boundaries, and reconnect management [strands-py/src/strands/experimental/bidi/agent/loop.py:77-140]().
- **Bidi Models & I/O**: See [Bidi Models & I/O](#13.2) for provider implementations (`BedrockNovaSonicModel`, `GoogleGeminiLiveModel`, `OpenAIRealtimeModel`) and audio/text I/O structures [strands-py/src/strands/experimental/bidi/models/model.py:53-68]().

### Bidi Code Entity Mapping

**Diagram: Bidi Component Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Audio/Text Stream"]
        AI["AI Voice/Text Response"]
    end

    subgraph "Code Entity Space (Python)"
        BidiAgent["BidiAgent [strands.experimental.bidi.agent.agent]"]
        AgentLoop["_AgentLoop [strands.experimental.bidi.agent.loop]"]
        ModelBase["BidiModel [strands.experimental.bidi.models.model]"]
        BedrockModel["BedrockNovaSonicModel [strands.experimental.bidi.models.bedrock]"]
        GeminiModel["GoogleGeminiLiveModel [strands.experimental.bidi.models.google]"]
        OpenAIModel["OpenAIRealtimeModel [strands.experimental.bidi.models.openai]"]
    end

    User -->|"Input events"| BidiAgent
    BidiAgent -->|"Managed by"| AgentLoop
    AgentLoop <-->|"Duplex stream / Protocol"| ModelBase
    ModelBase -.-> BedrockModel
    ModelBase -.-> GeminiModel
    ModelBase -.-> OpenAIModel
    ModelBase -->|"BidiOutputEvent"| BidiAgent
    BidiAgent -->|"Output stream"| AI
```
**Sources:** [strands-py/src/strands/experimental/bidi/agent/agent.py:62-67](), [strands-py/src/strands/experimental/bidi/agent/loop.py:77-90](), [strands-py/src/strands/experimental/bidi/models/model.py:53-68]().

---

## 13.1. BidiAgent & Agent Loop

The `BidiAgent` acts as the primary entry point for bidirectional sessions, inheriting from `LocalAgent` while providing specialized real-time capabilities [strands-py/src/strands/experimental/bidi/agent/agent.py:34-67](). It delegates core orchestration to `_AgentLoop`, which manages a generation-tracked connection cycle, send gates for pausing transmission during reconnects, turn boundaries to prevent cutting off responses, and concurrent tool execution [strands-py/src/strands/experimental/bidi/agent/loop.py:77-140]().

For deep technical details on lifecycle methods (`start`/`send`/`receive`/`stop`/`run`), generation tracking, reconnection timers, and bidi telemetry, see [BidiAgent & Agent Loop](#13.1).

**Sources:** [strands-py/src/strands/experimental/bidi/agent/agent.py:62-67](), [strands-py/src/strands/experimental/bidi/agent/loop.py:77-140]().

---

## 13.2. Bidi Models & I/O

The SDK defines an abstract `BidiModel` base class that extends `Model`, establishing a unified contract for persistent, full-duplex communication [strands-py/src/strands/experimental/bidi/models/model.py:53-68](). Concrete implementations handle provider-specific websocket or event-stream protocols:
- **Amazon Nova Sonic**: Implemented in `BedrockNovaSonicModel`, utilizing `AsyncBedrockRuntimeClient` and bidirectional event streams [strands-py/src/strands/experimental/bidi/models/bedrock.py:1-50]().
- **Google Gemini Live**: Implemented in `GoogleGeminiLiveModel`, wrapping the official `google-genai` SDK and its native Live API [strands-py/src/strands/experimental/bidi/models/google.py:1-86]().
- **OpenAI Realtime**: Implemented in `OpenAIRealtimeModel`, managing WebSocket connections, server-side VAD, and audio formats [strands-py/src/strands/experimental/bidi/models/openai.py:1-110]().

For details on configuration objects, audio/text stream parameters, VAD interruptions, and standardized event types, see [Bidi Models & I/O](#13.2).

**Sources:** [strands-py/src/strands/experimental/bidi/models/model.py:53-68](), [strands-py/src/strands/experimental/bidi/models/bedrock.py:1-50](), [strands-py/src/strands/experimental/bidi/models/google.py:1-86](), [strands-py/src/strands/experimental/bidi/models/openai.py:1-110]().

---

# Page: BidiAgent & Agent Loop

# BidiAgent & Agent Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/experimental/bidi/_telemetry.py](strands-py/src/strands/experimental/bidi/_telemetry.py)
- [strands-py/src/strands/experimental/bidi/agent/_reconnect_timer.py](strands-py/src/strands/experimental/bidi/agent/_reconnect_timer.py)
- [strands-py/src/strands/experimental/bidi/agent/agent.py](strands-py/src/strands/experimental/bidi/agent/agent.py)
- [strands-py/src/strands/experimental/bidi/agent/loop.py](strands-py/src/strands/experimental/bidi/agent/loop.py)
- [strands-py/src/strands/experimental/bidi/models/bedrock.py](strands-py/src/strands/experimental/bidi/models/bedrock.py)
- [strands-py/src/strands/experimental/bidi/models/google.py](strands-py/src/strands/experimental/bidi/models/google.py)
- [strands-py/src/strands/experimental/bidi/models/model.py](strands-py/src/strands/experimental/bidi/models/model.py)
- [strands-py/src/strands/experimental/bidi/models/openai.py](strands-py/src/strands/experimental/bidi/models/openai.py)
- [strands-py/tests/strands/experimental/bidi/agent/test_agent.py](strands-py/tests/strands/experimental/bidi/agent/test_agent.py)
- [strands-py/tests/strands/experimental/bidi/agent/test_loop.py](strands-py/tests/strands/experimental/bidi/agent/test_loop.py)
- [strands-py/tests/strands/experimental/bidi/agent/test_loop_telemetry.py](strands-py/tests/strands/experimental/bidi/agent/test_loop_telemetry.py)
- [strands-py/tests/strands/experimental/bidi/agent/test_reconnect_timer.py](strands-py/tests/strands/experimental/bidi/agent/test_reconnect_timer.py)
- [strands-py/tests/strands/experimental/bidi/models/test_bedrock.py](strands-py/tests/strands/experimental/bidi/models/test_bedrock.py)
- [strands-py/tests/strands/experimental/bidi/models/test_google.py](strands-py/tests/strands/experimental/bidi/models/test_google.py)
- [strands-py/tests/strands/experimental/bidi/models/test_model.py](strands-py/tests/strands/experimental/bidi/models/test_model.py)
- [strands-py/tests/strands/experimental/bidi/models/test_openai.py](strands-py/tests/strands/experimental/bidi/models/test_openai.py)
- [strands-py/tests_integ/bidi/test_bidirectional_agent.py](strands-py/tests_integ/bidi/test_bidirectional_agent.py)

</details>



This page provides full technical detail on the Python `BidiAgent` API, the asynchronous `_AgentLoop` engine, connection generation tracking, the send gate, turn boundaries, proactive and reactive reconnect timers, concurrent tool execution, and bidirectional telemetry across providers (`BedrockNovaSonicModel`, `GoogleGeminiLiveModel`, and `OpenAIRealtimeModel`).

---

## 1. Purpose and Scope

The bidirectional streaming subsystem in `strands-py` provides low-latency, real-time audio and text conversations through persistent WebSocket or duplex event stream connections [strands-py/src/strands/experimental/bidi/agent/agent.py:1-14](). Unlike traditional request-response agents, `BidiAgent` maintains an open-ended loop capable of processing concurrent user speech interruptions, background tool execution, and automatic session reconnection [strands-py/src/strands/experimental/bidi/agent/agent.py:62-67](), [strands-py/src/strands/experimental/bidi/agent/loop.py:77-90]().

Sources: [strands-py/src/strands/experimental/bidi/agent/agent.py:1-14](), [strands-py/src/strands/experimental/bidi/agent/agent.py:62-67](), [strands-py/src/strands/experimental/bidi/agent/loop.py:77-90]()

---

## 2. BidiAgent API & Core Lifecycle

`BidiAgent` implements the `LocalAgent` interface [strands-py/src/strands/experimental/bidi/agent/agent.py:62-69](). Its lifecycle is managed through explicit methods: `start()`, `send()`, `receive()`, `stop()`, and the high-level `run()` orchestrator.

### Core Methods
*   `start(invocation_state)`: Initializes telemetry session and connection spans, and delegates to `model.start()` with system prompts, tool specifications, and message history [strands-py/src/strands/experimental/bidi/agent/loop.py:141-182]().
*   `send(content)`: Transmits user input blocks (`TextBlock`, `AudioDelta`, `ImageBlock`, or `ToolResultBlock`) to the model through the `_send_gate` [strands-py/src/strands/experimental/bidi/model.py:139-165]() (managed inside `_AgentLoop`).
*   `receive()`: An async generator yielding standardized `BidiOutputEvent` items from the internal `_event_queue` [strands-py/src/strands/experimental/bidi/model.py:120-135]() (e.g., `BidiAudioStreamEvent`, `BidiTranscriptStreamEvent`, `BidiInterruptionEvent`).
*   `stop()`: Gracefully terminates active model connections, cleans up background tasks, and emits `BidiAgentStopEvent` hooks [strands-py/src/strands/experimental/bidi/agent/loop.py:330-380]().

Sources: [strands-py/src/strands/experimental/bidi/agent/agent.py:62-166](), [strands-py/src/strands/experimental/bidi/agent/loop.py:141-182](), [strands-py/src/strands/experimental/bidi/models/model.py:86-165]()

---

## 3. `_AgentLoop` Architecture & Generation Tracking

The internal `_AgentLoop` class coordinates asynchronous reading from the model, event queuing, and session generation tracking [strands-py/src/strands/experimental/bidi/agent/loop.py:77-140]().

### Generation Tracking and Stale Event Dropping
When a model connection restarts (either reactively due to a timeout or proactively), old reader tasks may continue draining buffered events or raise terminal stream completion errors. `_AgentLoop` prevents stale events from polluting the new connection using a `_generation` counter and `_ReaderError` wrapping [strands-py/src/strands/experimental/bidi/agent/loop.py:65-75](), [strands-py/src/strands/experimental/bidi/agent/loop.py:128-131]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserSpeech["User Speech / Interruption"]
        ModelResponse["Model Streaming Output"]
    end

    subgraph "CodeEntitySpace"
        BidiAgentAPI["BidiAgent.send() / receive()"] --> AgentLoop["_AgentLoop"]
        AgentLoop --> RecTimer["_ReconnectTimer"]
        AgentLoop --> ReaderTask["_run_model() async task"]
        ReaderTask --> GenTrack["_generation integer tag"]
        GenTrack --> ReaderErr["_ReaderError(generation, error)"]
        ReaderErr --> EventQ["asyncio.Queue"]
    end

    UserSpeech --> BidiAgentAPI
    ModelResponse --> ReaderTask
```
Sources: [strands-py/src/strands/experimental/bidi/agent/loop.py:65-140](), [strands-py/src/strands/experimental/bidi/agent/loop.py:128-131]()

Sources: [strands-py/src/strands/experimental/bidi/agent/loop.py:65-140](), [strands-py/src/strands/experimental/bidi/agent/loop.py:128-131]()

---

## 4. Send Gate & Turn Boundaries

### Send Gate (`_send_gate`)
The `_send_gate` is an `asyncio.Event` that controls outgoing transmission [strands-py/src/strands/experimental/bidi/agent/loop.py:107](). When a connection restart is underway, `_send_gate` is cleared, blocking concurrent `send()` operations until the new connection is fully initialized and established [strands-py/src/strands/experimental/bidi/agent/loop.py:107]().

### Turn Boundaries
To prevent cutting off model responses or dropping active user turns during a proactive reconnect, `_AgentLoop` monitors turn state [strands-py/src/strands/experimental/bidi/agent/loop.py:132-140]():
*   `_response_active`: Boolean indicating whether model output is currently streaming [strands-py/src/strands/experimental/bidi/agent/loop.py:136]().
*   `_await_response`: Boolean indicating pending response expectations [strands-py/src/strands/experimental/bidi/agent/loop.py:137]().
*   `_turn_complete`: An `asyncio.Event` that signals when a conversation turn has settled [strands-py/src/strands/experimental/bidi/agent/loop.py:138-139](). Proactive reconnects await this event up to `_MODEL_RESTART_TURN_TIMEOUT_S` before forcing a swap [strands-py/src/strands/experimental/bidi/agent/loop.py:61-62]().

Sources: [strands-py/src/strands/experimental/bidi/agent/loop.py:61-62](), [strands-py/src/strands/experimental/bidi/agent/loop.py:107-140]()

---

## 5. Reconnect Timer & Connection Lifecycle

Bidirectional providers enforce session longevity limits (e.g., Bedrock Nova Sonic 8-minute limit, Google Gemini Live ~10 minutes, OpenAI Realtime 50 minutes) [strands-py/src/strands/experimental/bidi/models/bedrock.py:12](), [strands-py/src/strands/experimental/bidi/models/google.py:116-117](), [strands-py/src/strands/experimental/bidi/models/openai.py:60-66]().

`_ReconnectTimer` handles scheduling and triggering connection restarts:
1.  **Proactive Warning (`_MODEL_RESTART_WARNING_S`)**: Fires a warning callback before the deadline [strands-py/src/strands/experimental/bidi/agent/loop.py:58-59]().
2.  **Deadline Exceeded**: Triggers `_on_reconnect_deadline`, aligning with turn boundaries and invoking `_restart_connection()` [strands-py/src/strands/experimental/bidi/agent/loop.py:122-125]().
3.  **Reactive Reconnection**: Catches `ConnectionTimeoutError` from model receive streams and immediately recycles the connection [strands-py/src/strands/experimental/bidi/agent/loop.py:260-310]().

```mermaid
sequenceDiagram
    participant Model as BidiModel (Bedrock/Google/OpenAI)
    participant Loop as _AgentLoop
    participant Timer as _ReconnectTimer

    Timer->>Loop: _on_reconnect_warning (10s before limit)
    Note over Loop: Prepare turn boundary alignment
    Timer->>Loop: _on_reconnect_deadline
    Loop->>Loop: Clear _send_gate
    Loop->>Model: stop()
    Loop->>Model: start(system_prompt, tools, messages)
    Loop->>Loop: Increment _generation, set _send_gate
```
Sources: [strands-py/src/strands/experimental/bidi/agent/loop.py:48-125](), [strands-py/src/strands/experimental/bidi/agent/loop.py:260-310]()

Sources: [strands-py/src/strands/experimental/bidi/agent/loop.py:48-125](), [strands-py/src/strands/experimental/bidi/agent/loop.py:260-310]()

---

## 6. Tool Execution in Bidi Mode

When the model emits a tool use request during streaming, `_AgentLoop` intercepts the event, queues tool execution via `_ToolCaller` and `ConcurrentToolExecutor` [strands-py/src/strands/experimental/bidi/agent/agent.py:161-164](), and runs tools asynchronously without blocking the incoming audio/text event stream [strands-py/src/strands/experimental/bidi/agent/loop.py:300-340](). Once completed, `ToolResultBlock` messages are sent back to the model via `send()` [strands-py/src/strands/experimental/bidi/models/model.py:139-165]().

Sources: [strands-py/src/strands/experimental/bidi/agent/agent.py:161-164](), [strands-py/src/strands/experimental/bidi/agent/loop.py:300-340](), [strands-py/src/strands/experimental/bidi/models/model.py:139-165]()

---

## 7. Bidirectional Telemetry

`_AgentLoop` integrates with OpenTelemetry via `src.strands.experimental.bidi._telemetry` [strands-py/src/strands/experimental/bidi/agent/loop.py:14-20](). It tracks:
*   **Session Spans**: Encompassing the entire `BidiAgent` lifetime, tagged with agent name, model ID, tool names, and system prompts [strands-py/src/strands/experimental/bidi/agent/loop.py:160-166]().
*   **Connection Spans**: Tracking individual socket/stream lifetimes and reconnect events [strands-py/src/strands/experimental/bidi/agent/loop.py:168-170]().
*   **Token Accounting**: Aggregating input, output, and cache read tokens across connection handoffs [strands-py/src/strands/experimental/bidi/agent/loop.py:112-120]().

Sources: [strands-py/src/strands/experimental/bidi/agent/loop.py:14-20](), [strands-py/src/strands/experimental/bidi/agent/loop.py:112-170]()

---

# Page: Bidi Models & I/O

# Bidi Models & I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/src/content/docs/user-guide/sdk/bidirectional-streaming/agent.mdx](site/src/content/docs/user-guide/sdk/bidirectional-streaming/agent.mdx)
- [site/src/content/docs/user-guide/sdk/bidirectional-streaming/events.mdx](site/src/content/docs/user-guide/sdk/bidirectional-streaming/events.mdx)
- [site/src/content/docs/user-guide/sdk/bidirectional-streaming/index.mdx](site/src/content/docs/user-guide/sdk/bidirectional-streaming/index.mdx)
- [site/src/content/docs/user-guide/sdk/bidirectional-streaming/interruption.mdx](site/src/content/docs/user-guide/sdk/bidirectional-streaming/interruption.mdx)
- [site/src/content/docs/user-guide/sdk/bidirectional-streaming/io.mdx](site/src/content/docs/user-guide/sdk/bidirectional-streaming/io.mdx)
- [site/src/content/docs/user-guide/sdk/bidirectional-streaming/models/bedrock.mdx](site/src/content/docs/user-guide/sdk/bidirectional-streaming/models/bedrock.mdx)
- [site/src/content/docs/user-guide/sdk/bidirectional-streaming/models/google.mdx](site/src/content/docs/user-guide/sdk/bidirectional-streaming/models/google.mdx)
- [site/src/content/docs/user-guide/sdk/bidirectional-streaming/models/openai.mdx](site/src/content/docs/user-guide/sdk/bidirectional-streaming/models/openai.mdx)
- [site/src/content/docs/user-guide/sdk/bidirectional-streaming/quickstart.mdx](site/src/content/docs/user-guide/sdk/bidirectional-streaming/quickstart.mdx)
- [site/src/content/docs/user-guide/sdk/bidirectional-streaming/session-management.mdx](site/src/content/docs/user-guide/sdk/bidirectional-streaming/session-management.mdx)
- [strands-py/src/strands/experimental/bidi/__init__.py](strands-py/src/strands/experimental/bidi/__init__.py)
- [strands-py/src/strands/experimental/bidi/io/audio.py](strands-py/src/strands/experimental/bidi/io/audio.py)
- [strands-py/src/strands/experimental/bidi/models/configs.py](strands-py/src/strands/experimental/bidi/models/configs.py)
- [strands-py/src/strands/experimental/bidi/types/__init__.py](strands-py/src/strands/experimental/bidi/types/__init__.py)
- [strands-py/src/strands/experimental/bidi/types/events.py](strands-py/src/strands/experimental/bidi/types/events.py)
- [strands-py/tests/strands/experimental/bidi/io/test_audio.py](strands-py/tests/strands/experimental/bidi/io/test_audio.py)
- [strands-py/tests/strands/experimental/bidi/models/test_configs.py](strands-py/tests/strands/experimental/bidi/models/test_configs.py)

</details>



## Purpose & Scope

This page covers the technical architecture of bidirectional streaming (`bidi`) models and I/O subsystems within the Strands SDK (`strands-py`). It details the base model abstraction, specific provider implementations (Amazon Bedrock Nova Sonic, Google Gemini Live, and OpenAI Realtime), model and audio configuration validation utilities, local audio/text I/O handlers using PyAudio, Voice Activity Detection (VAD) interruption handling, and typed streaming event schemas.

Sources: `[strands-py/src/strands/experimental/bidi/__init__.py:1-7](), [strands-py/src/strands/experimental/bidi/models/configs.py:1-168]()`

---

## Model Configurations & Base Protocols

Bidirectional models extend core model protocols by incorporating persistent socket state, real-time audio/text modalities, and explicit stream configuration parameters. 

The shared configuration schema is defined through TypedDict structures (`ModelConfig`, `AudioConfig`, `AudioStreamConfig`, and `ConnectionConfig`) [strands-py/src/strands/experimental/bidi/models/configs.py:13-122](). Validation helpers (`_validate_model_config`, `_validate_audio_config`) inspect key constraints and warn against unrecognized parameters [strands-py/src/strands/experimental/bidi/models/configs.py:138-157]().

### Configuration Schemas

| Configuration Class | Key Fields | Description |
| :--- | :--- | :--- |
| `ModelConfig` | `model_id`, `params`, `connection` | Core attributes required for provider initialization and reconnect orchestration [strands-py/src/strands/experimental/bidi/models/configs.py:110-122]() |
| `AudioConfig` | `input`, `output` | Defines sample rate, channel count (`AudioChannel`), and encoding format (`AudioFormat`) for audio streams [strands-py/src/strands/experimental/bidi/models/configs.py:27-40]() |
| `ConnectionConfig` | `restart_after_s`, `auto_reconnect` | Controls proactive reconnection timing before server-side session limits [strands-py/src/strands/experimental/bidi/models/configs.py:88-108]() |

Sources: `[strands-py/src/strands/experimental/bidi/models/configs.py:13-168](), [strands-py/tests/strands/experimental/bidi/models/test_configs.py:1-128]()`

---

## Provider Implementations

Three production-grade bidirectional streaming providers are bundled under `strands.experimental.bidi.models`:

1. **Amazon Bedrock Nova Sonic (`BedrockNovaSonicModel`)**: Implements real-time speech-to-speech sessions via AWS Bedrock using mono PCM audio at configurable sample rates (`8000`, `16000`, or `24000` Hz) [site/src/content/docs/user-guide/sdk/bidirectional-streaming/models/bedrock.mdx:13-144]().
2. **Google Gemini Live (`GoogleGeminiLiveModel`)**: Multimodal Live API client supporting streaming voice and video feeds with native low-latency turn detection.
3. **OpenAI Realtime (`OpenAIRealtimeModel`)**: WebSocket-based client for the OpenAI Realtime API supporting 24000 Hz mono PCM streaming, customizable voice selections (`alloy`, `coral`, etc.), and tool execution [site/src/content/docs/user-guide/sdk/bidirectional-streaming/models/openai.mdx:13-116]().

### Provider Data Flow Diagram

The following diagram maps the natural language spaces of real-time conversational streaming onto the physical classes and methods in the codebase:

```mermaid
graph TD
    UserSpeech["User Speech Input"] -->|AudioStream| AudioInput["_AudioInputStream (strands.experimental.bidi.io.audio)"]
    AudioInput -->|AudioDelta| BidiAgent["BidiAgent (strands.experimental.bidi.agent)"]
    BidiAgent -->|Dispatch| ModelInterface["AudioCapable Model Interface"]
    
    subgraph ModelProviders ["Model Provider Layer"]
        ModelInterface -->|Bedrock| NovaSonic["BedrockNovaSonicModel"]
        ModelInterface -->|Google| GeminiLive["GoogleGeminiLiveModel"]
        ModelInterface -->|OpenAI| Realtime["OpenAIRealtimeModel"]
    end

    NovaSonic -->|WebSocket/SDK| BedrockAPI["Amazon Bedrock Runtime"]
    GeminiLive -->|WebSockets| GoogleAPI["Google GenAI Live API"]
    Realtime -->|WSS| OpenAIAPI["OpenAI Realtime API"]

    BedrockAPI -->|Response Stream| ModelInterface
    GoogleAPI -->|Response Stream| ModelInterface
    OpenAIAPI -->|Response Stream| ModelInterface

    ModelInterface -->|BidiAudioStreamEvent| AudioOutput["_AudioOutputStream (strands.experimental.bidi.io.audio)"]
    AudioOutput -->|Speaker Playback| Speaker["Local Audio Device"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class UserSpeech,Speaker default;
```

Sources: `[site/src/content/docs/user-guide/sdk/bidirectional-streaming/models/bedrock.mdx:1-155](), [site/src/content/docs/user-guide/sdk/bidirectional-streaming/models/openai.mdx:1-131](), [strands-py/src/strands/experimental/bidi/io/audio.py:41-189]()`

---

## Audio & Text I/O Helpers

The `AudioIO` subsystem manages local hardware capture and playback via PyAudio, facilitating synchronized data exchange between physical audio peripherals and the `BidiAgent` [strands-py/src/strands/experimental/bidi/io/audio.py:1-40]().

### Key Classes

* `_AudioInputStream`: Opens a PyAudio input stream matching the sample rate and channel configuration declared by the model (implementing `AudioCapable`) [strands-py/src/strands/experimental/bidi/io/audio.py:41-160](). Incoming raw audio chunks are queued into an `AudioBuffer` and yielded asynchronously as `AudioDelta` objects [strands-py/src/strands/experimental/bidi/io/audio.py:74-144]().
* `_AudioOutputStream`: Manages speaker playback by consuming `BidiAudioStreamEvent` payloads, buffering audio frames, and executing PyAudio output callbacks [strands-py/tests/strands/experimental/bidi/io/test_audio.py:162-174]().
* `AudioProcessor`: Optional microphone audio processing (Acoustic Echo Cancellation, Noise Suppression, Automatic Gain Control) enabled via `audio_processor=True` or an `AudioProcessorConfig` [strands-py/src/strands/experimental/bidi/io/audio.py:8-11]().

### Audio I/O Architecture

```mermaid
graph TD
    Mic["Microphone Hardware"] -->|Raw PCM Bytes| PyAudioCallback["_AudioInputStream._callback"]
    PyAudioCallback -->|Queue| AudioBuf["AudioBuffer"]
    AudioBuf -->|Async Get| ProcCheck{"AudioProcessor Enabled?"}
    
    ProcCheck -->|Yes| AEC["AudioProcessor.process()"]
    ProcCheck -->|No| EmitDelta["AudioDelta(format='pcm', source=bytes)"]
    AEC --> EmitDelta
    EmitDelta -->|agent.send()| AgentLoop["BidiAgent Loop"]

    AgentLoop -->|BidiAudioStreamEvent| OutputStream["_AudioOutputStream"]
    OutputStream -->|Buffer Put| OutBuf["OutputStream Buffer"]
    OutBuf -->|PyAudio Output Callback| Speaker["Speaker Hardware"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class Mic,Speaker default;
```

Sources: `[strands-py/src/strands/experimental/bidi/io/audio.py:1-189](), [strands-py/tests/strands/experimental/bidi/io/test_audio.py:1-226]()`

---

## VAD Interruption & Event Types

Bidirectional streaming relies on strongly typed events extending `TypedEvent` [strands-py/src/strands/experimental/bidi/types/events.py:12-28](). These events coordinate connection lifecycles, streaming chunks, tool invocations, and user interruptions.

### Core Event Taxonomy

* `BidiConnectionStartEvent`: Emitted upon successful stream establishment, containing `connection_id` and `model` identifiers [strands-py/src/strands/experimental/bidi/types/events.py:94-121]().
* `BidiConnectionRestartEvent`: Triggered reactively on timeout or proactively by the reconnect timer (`reason: Literal["timeout", "scheduled"]`), tracking `turn_interrupted` state [strands-py/src/strands/experimental/bidi/types/events.py:123-168]().
* `BidiAudioStreamEvent`: Carries base64-encoded audio payloads, channel counts, and sample frequencies from model responses.
* `BidiInterruptionEvent`: Emitted when Voice Activity Detection (VAD) detects user speech while the assistant is responding [strands-py/tests/strands/experimental/bidi/io/test_audio.py:196-212](). Receipt of this event immediately clears the output playback buffer in `_AudioOutputStream` to halt assistant speech output [strands-py/src/strands/experimental/bidi/io/audio.py:3-4]().
* `BidiResponseCompleteEvent`: Signals turn completion with diagnostic stop reasons (`complete`, `error`, `interrupted`, `tool_use`) [strands-py/src/strands/experimental/bidi/types/events.py:80-87]().

Sources: `[strands-py/src/strands/experimental/bidi/types/events.py:1-191](), [strands-py/tests/strands/experimental/bidi/io/test_audio.py:196-212]()`

---

# Page: CI/CD & Release Infrastructure

# CI/CD & Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/harness-cli-integration-test.yml](.github/workflows/harness-cli-integration-test.yml)
- [.github/workflows/harness-cli-security-audit.yml](.github/workflows/harness-cli-security-audit.yml)
- [.github/workflows/harness-cli-test-lint.yml](.github/workflows/harness-cli-test-lint.yml)
- [.github/workflows/harness-cli-test-package-pack.yml](.github/workflows/harness-cli-test-package-pack.yml)
- [.github/workflows/mcp-security-audit.yml](.github/workflows/mcp-security-audit.yml)
- [.github/workflows/mcp-test-lint.yml](.github/workflows/mcp-test-lint.yml)
- [.github/workflows/mcp-test-package-build.yml](.github/workflows/mcp-test-package-build.yml)
- [.github/workflows/pr-metrics-analyze.yml](.github/workflows/pr-metrics-analyze.yml)
- [.github/workflows/pr-metrics-label.yml](.github/workflows/pr-metrics-label.yml)
- [.github/workflows/python-check-markdown-links.yml](.github/workflows/python-check-markdown-links.yml)
- [.github/workflows/python-integration-test.yml](.github/workflows/python-integration-test.yml)
- [.github/workflows/python-pr-and-push.yml](.github/workflows/python-pr-and-push.yml)
- [.github/workflows/python-publish-lambda-layer.yml](.github/workflows/python-publish-lambda-layer.yml)
- [.github/workflows/python-security-audit.yml](.github/workflows/python-security-audit.yml)
- [.github/workflows/python-test-package-build.yml](.github/workflows/python-test-package-build.yml)
- [.github/workflows/release-harness-cli.yml](.github/workflows/release-harness-cli.yml)
- [.github/workflows/release-mcp.yml](.github/workflows/release-mcp.yml)
- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.github/workflows/release-typescript.yml](.github/workflows/release-typescript.yml)
- [.github/workflows/typescript-integration-test.yml](.github/workflows/typescript-integration-test.yml)
- [strands-cli/package-lock.json](strands-cli/package-lock.json)
- [strands-cli/package.json](strands-cli/package.json)
- [strands-cli/scripts/copy-python-runtime.js](strands-cli/scripts/copy-python-runtime.js)
- [strands-cli/src/tui/project/export.ts](strands-cli/src/tui/project/export.ts)
- [strands-cli/test/ink-text-cache.test.ts](strands-cli/test/ink-text-cache.test.ts)
- [strands-cli/test/tui-agent-configuration.test.ts](strands-cli/test/tui-agent-configuration.test.ts)
- [strands-cli/test/tui-agent-project.test.ts](strands-cli/test/tui-agent-project.test.ts)

</details>



This page provides an overview of the GitHub Actions workflows, release pipelines, repository automation, and test infrastructure for the Harness SDK monorepo. The infrastructure supports multiple languages (Python, TypeScript) and specialized packages (`strands-py`, `strands-ts`, `harness-py`, `harness-ts`, `strands-cli`, `strands-mcp`) through unified quality gates, selective change detection, and secure release mechanisms.

For child pages covering specific details, see:
- [Python & TypeScript Package Pipelines](#14.1)
- [Repo Automation: Strands Command, Reviews & Labels](#14.2)
- [Test Infrastructure (CDK)](#14.3)

## Workflow Orchestration & Change Detection

The monorepo uses a central `CI` workflow (`.github/workflows/ci.yml`) as a traffic controller, delegating validation to language-specific workflows based on file changes detected via `dorny/paths-filter` [.github/workflows/ci.yml:1-58]().

- **Change Filtering**: Selective filters identify modifications in `strands-py/`, `strands-ts/`, `strands-mcp/`, `site/`, and harness packages to avoid redundant execution [.github/workflows/ci.yml:21-73]().
- **Dependency Security**: A repo-level `dependency-review` job checks PRs for vulnerable dependencies across ecosystem files [.github/workflows/ci.yml:74-92]().
- **Aggregation Gate**: The `ci-gate` job uses `re-actors/alls-green` to verify that all activated checks pass successfully [.github/workflows/ci.yml:182-191]().

**CI Trigger & Delegation Flow**
```mermaid
graph TD
    Trigger["GitHub Push / PR"] --> Filter["detect-changes (.github/workflows/ci.yml)"]
    Filter -- "strands-py/**" --> PyCI["python"]
    Filter -- "strands-ts/**" --> TsCI["typescript"]
    Filter -- "strands-mcp/**" --> McpCI["mcp"]
    Filter -- "site/**" --> DocsCI["docs"]
    
    PyCI --> Gate["ci-gate (.github/workflows/ci.yml)"]
    TsCI --> Gate
    McpCI --> Gate
    DocsCI --> Gate
    
    subgraph "Validation Workflows"
        PyCI --> PyWorkflow[".github/workflows/python-test-lint.yml"]
        TsCI --> TsWorkflow[".github/workflows/typescript-pr-and-push.yml"]
        McpCI --> McpWorkflow[".github/workflows/mcp-pr-and-push.yml"]
    end
```
Sources: [.github/workflows/ci.yml:1-191]()

## Python & TypeScript Package Pipelines

Per-package workflows govern testing, linting, building, and publishing for `strands-py`, `strands-ts`, `harness-py`, `harness-ts`, `strands-cli`, and `strands-mcp`. Release pipelines (e.g., `release-python.yml`, `release-typescript.yml`, `release-mcp.yml`, `release-harness-cli.yml`) execute explicit scan, lint, unit test, integration test, security audit, and package pack stages before publishing via OIDC trusted publishing.

For details, see [Python & TypeScript Package Pipelines](#14.1).

Sources: [.github/workflows/release-python.yml:1-170](), [.github/workflows/release-typescript.yml:1-173](), [.github/workflows/release-mcp.yml:1-187](), [.github/workflows/release-harness-cli.yml:1-162]()

## Repo Automation: Strands Command, Reviews & Labels

The repository employs AI-assisted automation, including the `strands-command.yml` pipeline, `auto-strands-review` PR review gates, catalog editorial reviews, auto-close mechanics, issue responders, PR metrics, and complexity labeling.

For details, see [Repo Automation: Strands Command, Reviews & Labels](#14.2).

Sources: [.github/workflows/ci.yml:67-73](), [strands-cli/package.json:1-97]()

## Test Infrastructure (CDK)

Integration testing relies on AWS CDK applications (`test-infra`) that provision integration test IAM roles, Bedrock knowledge base test resources, and SSH EC2 test resources. Integration tests securely assume roles via GitHub OIDC tokens configured in workflows such as `typescript-integration-test.yml` and `python-integration-test.yml`.

For details, see [Test Infrastructure (CDK)](#14.3).

Sources: [.github/workflows/typescript-integration-test.yml:104-123](), [.github/workflows/python-integration-test.yml:98-137]()

**Infrastructure Entity Mapping**
```mermaid
graph LR
    subgraph "GitHub Actions Workflows"
        CI_YML[".github/workflows/ci.yml"]
        PY_INTEG[".github/workflows/python-integration-test.yml"]
        TS_INTEG[".github/workflows/typescript-integration-test.yml"]
    end

    subgraph "Code Entity Space"
        HATCH_TEST["hatch test (strands-py/tests_integ)"]
        VITEST_INTEG["vitest --config vitest.integration.config.ts"]
        AWS_CREDS["aws-actions/configure-aws-credentials"]
    end

    CI_YML --> HATCH_TEST
    PY_INTEG --> AWS_CREDS
    TS_INTEG --> VITEST_INTEG
    AWS_CREDS --> HATCH_TEST
```
Sources: [.github/workflows/python-integration-test.yml:132-162](), [.github/workflows/typescript-integration-test.yml:117-152]()

---

# Page: Python & TypeScript Package Pipelines

# Python & TypeScript Package Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/harness-cli-integration-test.yml](.github/workflows/harness-cli-integration-test.yml)
- [.github/workflows/harness-cli-security-audit.yml](.github/workflows/harness-cli-security-audit.yml)
- [.github/workflows/harness-cli-test-lint.yml](.github/workflows/harness-cli-test-lint.yml)
- [.github/workflows/harness-cli-test-package-pack.yml](.github/workflows/harness-cli-test-package-pack.yml)
- [.github/workflows/harness-py-integration-test.yml](.github/workflows/harness-py-integration-test.yml)
- [.github/workflows/harness-py-pr-and-push.yml](.github/workflows/harness-py-pr-and-push.yml)
- [.github/workflows/harness-py-security-audit.yml](.github/workflows/harness-py-security-audit.yml)
- [.github/workflows/harness-py-test-lint.yml](.github/workflows/harness-py-test-lint.yml)
- [.github/workflows/harness-py-test-package-build.yml](.github/workflows/harness-py-test-package-build.yml)
- [.github/workflows/harness-ts-integration-test.yml](.github/workflows/harness-ts-integration-test.yml)
- [.github/workflows/harness-ts-pr-and-push.yml](.github/workflows/harness-ts-pr-and-push.yml)
- [.github/workflows/harness-ts-security-audit.yml](.github/workflows/harness-ts-security-audit.yml)
- [.github/workflows/harness-ts-test-lint.yml](.github/workflows/harness-ts-test-lint.yml)
- [.github/workflows/harness-ts-test-package-pack.yml](.github/workflows/harness-ts-test-package-pack.yml)
- [.github/workflows/mcp-security-audit.yml](.github/workflows/mcp-security-audit.yml)
- [.github/workflows/mcp-test-lint.yml](.github/workflows/mcp-test-lint.yml)
- [.github/workflows/mcp-test-package-build.yml](.github/workflows/mcp-test-package-build.yml)
- [.github/workflows/pr-metrics-analyze.yml](.github/workflows/pr-metrics-analyze.yml)
- [.github/workflows/pr-metrics-label.yml](.github/workflows/pr-metrics-label.yml)
- [.github/workflows/python-check-markdown-links.yml](.github/workflows/python-check-markdown-links.yml)
- [.github/workflows/python-integration-test.yml](.github/workflows/python-integration-test.yml)
- [.github/workflows/python-pr-and-push.yml](.github/workflows/python-pr-and-push.yml)
- [.github/workflows/python-publish-lambda-layer.yml](.github/workflows/python-publish-lambda-layer.yml)
- [.github/workflows/python-security-audit.yml](.github/workflows/python-security-audit.yml)
- [.github/workflows/python-test-package-build.yml](.github/workflows/python-test-package-build.yml)
- [.github/workflows/release-harness-cli.yml](.github/workflows/release-harness-cli.yml)
- [.github/workflows/release-harness-py.yml](.github/workflows/release-harness-py.yml)
- [.github/workflows/release-harness-ts.yml](.github/workflows/release-harness-ts.yml)
- [.github/workflows/release-mcp.yml](.github/workflows/release-mcp.yml)
- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.github/workflows/release-typescript.yml](.github/workflows/release-typescript.yml)
- [.github/workflows/typescript-integration-test.yml](.github/workflows/typescript-integration-test.yml)
- [.husky/lint-python.sh](.husky/lint-python.sh)
- [.husky/pre-commit](.husky/pre-commit)
- [harness-py/pyproject.toml](harness-py/pyproject.toml)
- [harness-ts/package-lock.json](harness-ts/package-lock.json)
- [harness-ts/package.json](harness-ts/package.json)
- [harness-ts/test/agent.test.ts](harness-ts/test/agent.test.ts)
- [strands-cli/package-lock.json](strands-cli/package-lock.json)
- [strands-cli/package.json](strands-cli/package.json)
- [strands-cli/scripts/copy-python-runtime.js](strands-cli/scripts/copy-python-runtime.js)
- [strands-cli/src/tui/project/export.ts](strands-cli/src/tui/project/export.ts)
- [strands-cli/test/ink-text-cache.test.ts](strands-cli/test/ink-text-cache.test.ts)
- [strands-cli/test/tui-agent-configuration.test.ts](strands-cli/test/tui-agent-configuration.test.ts)
- [strands-cli/test/tui-agent-project.test.ts](strands-cli/test/tui-agent-project.test.ts)
- [strands-py/pyproject.toml](strands-py/pyproject.toml)

</details>



This page details the per-package CI/CD workflows, build pipelines, test matrices, security audits, integration testing strategies, and OIDC trusted publishing release infrastructures for all core components of the `harness-sdk` monorepo: `strands-py`, `strands-ts`, `harness-py`, `harness-ts`, `strands-cli`, and `strands-mcp`.

---

## Monorepo Change Detection & Package Matrix

To optimize validation overhead across the monorepo, top-level continuous integration uses `.github/workflows/ci.yml` with `dorny/paths-filter` to inspect path changes and conditionally trigger language-specific or package-specific pipelines [.github/workflows/ci.yml:14-36]().

### Pipeline Trigger Mapping
The `detect-changes` job maps paths to distinct boolean outputs:
*   `python`: Matches `strands-py/**/!(*.md)`, `.github/workflows/python-*`, and `.github/workflows/ci.yml` [.github/workflows/ci.yml:37-40]().
*   `typescript`: Matches `strands-ts/**/!(*.md)`, `package.json`, `package-lock.json`, and `.github/workflows/typescript-*` [.github/workflows/ci.yml:41-46]().
*   `mcp`: Matches `strands-mcp/**/!(*.md)` and `.github/workflows/mcp-*` [.github/workflows/ci.yml:51-54]().
*   `harness-py` & `harness-ts`: Trigger corresponding harness test-lint checks [.github/workflows/ci.yml:55-62]().
*   `strands-cli`: Triggers `.github/workflows/harness-cli-test-lint.yml` [.github/workflows/ci.yml:63-66]().

Title: "Monorepo Change Detection and Workflow Dispatch"
```mermaid
graph TD
    PR["Pull Request / Push event"] --> DETECT["detect-changes job (.github/workflows/ci.yml)"]
    DETECT --> |"strands-py/**"| PY["python job (python-test-lint.yml)"]
    DETECT --> |"strands-ts/**"| TS["typescript job (typescript-pr-and-push.yml)"]
    DETECT --> |"strands-mcp/**"| MCP["mcp job (mcp-pr-and-push.yml)"]
    DETECT --> |"strands-cli/**"| CLI["cli job (harness-cli-test-lint.yml)"]
    PY --> GATE["ci-gate job (alls-green)"]
    TS --> GATE
    MCP --> GATE
    CLI --> GATE
```
Sources: [.github/workflows/ci.yml:1-191]()

---

## Build, Test & Lint Pipelines (`test-lint`)

Each package maintains dedicated lint, type-check, and unit test scripts defined in its local package manifests and run via reusable GitHub Actions workflows.

### Python SDK (`strands-py`)
*   **Environment & Installation:** Powered by `hatch` and `uv` installer backends configured in `strands-py/pyproject.toml` [strands-py/pyproject.toml:101-114]().
*   **Static Analysis:** The `hatch-static-analysis` environment runs `ruff format --check`, `ruff check`, and `mypy` type checking across `./src` and `./tests_typing` [strands-py/pyproject.toml:147-160]().
*   **Unit Testing Matrix:** Executes `pytest` via `hatch test` across Python versions `3.10` through `3.14` with parallel execution via `pytest-xdist` [strands-py/pyproject.toml:163-179]().

### TypeScript SDK, Harness, CLI & MCP (`strands-ts`, `harness-ts`, `strands-cli`, `harness-py`)
*   **Package Scripts:** TypeScript packages rely on standard npm workspace scripts for building, linting, and testing (e.g., `strands-cli/package.json` and `harness-ts/package.json`) [strands-cli/package.json:21-38](), [harness-ts/package.json:26-41]().
*   **Quality Checks:** Execution of `npm run check` orchestrates `eslint`, `prettier` formatting checks, `tsc` type-emitting or type-checking (`--noEmit`), and `vitest` execution with V8 coverage reports [strands-cli/package.json:36](), [harness-ts/package.json:40]().

Sources: [strands-py/pyproject.toml:101-205](), [strands-cli/package.json:21-38](), [harness-ts/package.json:26-41]()

---

## Package Build & Pack Infrastructure

Packaging workflows convert source code into distribution artifacts ready for registry upload.

*   **Python Wheels (`strands-py` / `strands-mcp`):** Built via `hatch build`, targeting the `wheel` target configuration specified under `[tool.hatch.build.targets.wheel]` [strands-py/pyproject.toml:122-124]().
*   **TypeScript Bundles (`strands-ts`, `harness-ts`, `strands-cli`):** TypeScript projects run `tsc` compilation to output directories (`dist/`), copying necessary runtimes or assets (such as Python worker sidecars in `strands-cli`) prior to packaging via `npm pack` [strands-cli/package.json:22-24](), [harness-ts/package.json:27-29]().

Sources: [strands-py/pyproject.toml:1-125](), [strands-cli/package.json:21-24](), [harness-ts/package.json:26-29]()

---

## Security Audits & Dependency Reviews

Security gates scan both Python and Node.js dependency trees for known vulnerabilities.

*   **Dependency Review:** At the repo level, `dependency-review-action` runs on pull requests, diffing the dependency graph to fail on newly introduced high-severity vulnerabilities [.github/workflows/ci.yml:74-92]().
*   **Ecosystem Audits:** Dedicated security workflows (`python-security-audit.yml`, `harness-ts-security-audit.yml`, `harness-cli-security-audit.yml`) evaluate full dependency closures using `pip-audit` for Python and `npm audit` for TypeScript packages.

Sources: [.github/workflows/ci.yml:74-92]()

---

## Integration Testing & OIDC AWS Credentials

Integration tests requiring live cloud APIs (such as Amazon Bedrock or secure S3 buckets) execute behind strict authorization and OIDC credential assumption checks.

### Authorization & Trust Invariants
Workflows like `.github/workflows/python-integration-test.yml` and `.github/workflows/typescript-integration-test.yml` enforce the following steps:
1.  **Ref Validation (`validate-call-ref`):** Rejects untrusted refs such as fork pull request merge refs (`refs/pull/*`) or cross-repo references (`owner:branch`) during reusable workflow invocations [.github/workflows/python-integration-test.yml:37-64](), [.github/workflows/typescript-integration-test.yml:44-71]().
2.  **Authorization Check:** Invokes the authorization action to verify that the pull request author belongs to allowed roles (`maintain`, `triage`, `write`, `admin`) [.github/workflows/python-integration-test.yml:82-96](), [.github/workflows/typescript-integration-test.yml:91-102]().
3.  **OIDC Assumption:** Configures AWS credentials via `aws-actions/configure-aws-credentials`, assuming `STRANDS_INTEG_TEST_ROLE` with a scoped IAM role [.github/workflows/python-integration-test.yml:132-137](), [.github/workflows/typescript-integration-test.yml:117-122]().

Title: "Integration Test OIDC Authentication and Execution Flow"
```mermaid
sequenceDiagram
    participant GH as "GitHub Actions Workflow"
    participant Val as "validate-call-ref job"
    participant Auth as "authorization-check action"
    participant AWS as "AWS STS / OIDC Provider"
    participant Runner as "run-integration-tests job"

    GH->>Val: "Trigger workflow with ref"
    Val->>Val: "Reject refs/pull/* or owner:branch"
    Val-->>Auth: "Pass safe ref"
    Auth->>Auth: "Validate PR author permissions (write/maintain)"
    alt Authorized
        Auth-->>Runner: "Unlock deployment environment & secrets"
        Runner->>AWS: "Assume STRANDS_INTEG_TEST_ROLE via OIDC token"
        AWS-->>Runner: "Provide temporary IAM credentials"
        Runner->>Runner: "Execute hatch test tests_integ / npm run test:integ"
    else Unauthorized
        Auth-->>GH: "Halt execution (Access Denied)"
    end
```
Sources: [.github/workflows/python-integration-test.yml:1-162](), [.github/workflows/typescript-integration-test.yml:1-123]()

---

## PyPI & npm Release via OIDC Trusted Publishing

Releases for both ecosystems are triggered manually via `workflow_dispatch` inputs specifying target versions and commit SHAs [release-python.yml:12-34](), [release-typescript.yml:13-34]().

### Release Lifecycle Stages
1.  **Scan & Validate (`scan-commits`):** Resolves the target commit SHA, verifies the version string is bare semver, checks that it represents a strict single-step increment over the previous tag, and ensures it descends directly from `origin/main` [release-python.yml:40-149](), [release-typescript.yml:40-150]().
2.  **Quality Gates & Audit:** Triggers full `test-lint`, security audits, and package build verification.
3.  **OIDC Publishing:** Upon final approval in dry-run/release dispatch, artifacts are uploaded to PyPI or npm using GitHub Actions OIDC trusted publishing integration without long-lived API tokens.

Title: "Release Orchestration and OIDC Publishing Data Flow"
```mermaid
graph TD
    DISPATCH["workflow_dispatch (version, sha)"] --> SCAN["scan-commits job (Validate Version & Monotonicity)"]
    SCAN --> LINT["test-lint & security-audit jobs"]
    LINT --> INTEG["Integration Tests (run_integ_tests)"]
    INTEG --> BUILD["Package Build (hatch build / npm pack)"]
    BUILD --> APPROVAL["Manual Approval Gate (dry_run check)"]
    APPROVAL --> TAG["Git Tag Creation (python/vX.Y.Z or typescript/vX.Y.Z)"]
    TAG --> PUBLISH["OIDC Trusted Publisher Upload (PyPI / npm registry)"]
```
Sources: [.github/workflows/release-python.yml:1-178](), [.github/workflows/release-typescript.yml:1-173]()

---

# Page: Repo Automation: Strands Command, Reviews & Labels

# Repo Automation: Strands Command, Reviews & Labels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/content_addition.yml](.github/ISSUE_TEMPLATE/content_addition.yml)
- [.github/ISSUE_TEMPLATE/documentation_improvement.yml](.github/ISSUE_TEMPLATE/documentation_improvement.yml)
- [.github/ISSUE_TEMPLATE/documentation_question.yml](.github/ISSUE_TEMPLATE/documentation_question.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/technical_correction.yml](.github/ISSUE_TEMPLATE/technical_correction.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labelers/area.yml](.github/labelers/area.yml)
- [.github/labelers/language.yml](.github/labelers/language.yml)
- [.github/labelers/type.yml](.github/labelers/type.yml)
- [.github/release.yml](.github/release.yml)
- [.github/scripts/pr-metrics/apply-labels.mjs](.github/scripts/pr-metrics/apply-labels.mjs)
- [.github/scripts/pr-metrics/complexity-typescript.mjs](.github/scripts/pr-metrics/complexity-typescript.mjs)
- [.github/scripts/pr-metrics/pr-metrics.test.mjs](.github/scripts/pr-metrics/pr-metrics.test.mjs)
- [.github/scripts/pr-metrics/report.mjs](.github/scripts/pr-metrics/report.mjs)
- [.github/scripts/pr-metrics/run-analysis.mjs](.github/scripts/pr-metrics/run-analysis.mjs)
- [.github/scripts/pr-metrics/tools/.npmrc](.github/scripts/pr-metrics/tools/.npmrc)
- [.github/scripts/pr-metrics/tools/package-lock.json](.github/scripts/pr-metrics/tools/package-lock.json)
- [.github/scripts/pr-metrics/tools/package.json](.github/scripts/pr-metrics/tools/package.json)
- [.github/workflows/auto-close.yml](.github/workflows/auto-close.yml)
- [.github/workflows/auto-strands-review.yml](.github/workflows/auto-strands-review.yml)
- [.github/workflows/bot-pr-review-gate.yml](.github/workflows/bot-pr-review-gate.yml)
- [.github/workflows/catalog-editorial-review.yml](.github/workflows/catalog-editorial-review.yml)
- [.github/workflows/catalog-stats.yml](.github/workflows/catalog-stats.yml)
- [.github/workflows/issue-labeler.yml](.github/workflows/issue-labeler.yml)
- [.github/workflows/issue-responder.yml](.github/workflows/issue-responder.yml)
- [.github/workflows/pr-title.yml](.github/workflows/pr-title.yml)
- [.github/workflows/strands-command.yml](.github/workflows/strands-command.yml)
- [team/COMPLEXITY.md](team/COMPLEXITY.md)

</details>



## Purpose and Scope
This page documents the GitHub Actions infrastructure and configuration files that drive AI-assisted automation within the Strands SDK repository. It covers the command-driven agent pipeline (`strands-command.yml`), automated PR reviews (`auto-strands-review.yml`), maintainer review gates for bots (`bot-pr-review-gate.yml`), intelligent issue responses via AWS Bedrock AgentCore (`issue-responder.yml`), multi-axis issue labeling (`issue-labeler.yml`), staleness housekeeping (`auto-close.yml`), conventional commit validations (`pr-title.yml`), PR complexity/size evaluation, and dependency updates (`dependabot.yml`).

---

## Strands Command Handler (`strands-command.yml`)

The `strands-command.yml` workflow serves as the primary dispatcher for executing agentic tasks via GitHub comments or manual workflow dispatches `[.github/workflows/strands-command.yml:1-40]()`.

### Pipeline Architecture

The workflow executes across four synchronized jobs:
1. **authorization-check**: Validates whether the user triggering a `/strands` comment holds required roles (`maintain`, `triage`, `write`, `admin`) via the `devtools/authorization-check` action `[.github/workflows/strands-command.yml:42-64]`. It outputs resolved approval environments and pinned PR head metadata.
2. **setup-and-process**: Parses command inputs using `strands-input-parser` and prepares context variables (`issue_id`, `command`, `session_id`, `head_sha`, `head_repo`, `head_ref`) `[.github/workflows/strands-command.yml:65-92]()`.
3. **execute-readonly-agent**: Runs the `strands-agent-runner` inside a 60-minute timeout window with AWS OIDC token exchange (`id-token: write`) and S3 session storage secrets `[.github/workflows/strands-command.yml:93-114]()`. By default, side-effect write permissions are disabled during analysis `[.github/workflows/strands-command.yml:113]()`.
4. **finalize**: Executes `strands-finalize` to commit outputs or post agent responses back to the issue or pull request `[.github/workflows/strands-command.yml:115-126]()`.

### Data Flow: Natural Language to Code Entity

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["IssueComment('/strands ...')"] --> B["strands-command.yml"]
        C["WorkflowDispatch"] --> B
    end

    subgraph "GitHub_Actions_Runtime"
        B --> D["authorization-check"]
        D --> E["strands-input-parser"]
        E --> F["strands-agent-runner"]
        F --> G["strands-finalize"]
    end

    subgraph "Code_Entity_Space"
        F --> H["Agent SOP"]
        F --> I["AWS Bedrock / Anthropic Model"]
        G --> J["GitHub REST API"]
    end
```
Sources: `[.github/workflows/strands-command.yml:1-126]()`

---

## Automated PR Reviews & Review Gates

Automated review systems streamline code evaluation while protecting the `main` branch from unverified bot changes.

### Auto-Strands Review (`auto-strands-review.yml`)
Whenever a pull request targets `main` (`opened`, `synchronize`, `reopened`, `ready_for_review`), `auto-strands-review.yml` checks author permissions and triggers `strands-command.yml` with `command: 'review'` using `github.rest.actions.createWorkflowDispatch` `[.github/workflows/auto-strands-review.yml:1-67]()`. Specific users can be opted out of automatic executions `[.github/workflows/auto-strands-review.yml:16]()`.

### Bot PR Review Gate (`bot-pr-review-gate.yml`)
The `bot-pr-review-gate.yml` workflow enforces a strict requirement of **2 maintainer approvals** for pull requests authored or generated by automated systems `[.github/workflows/bot-pr-review-gate.yml:1-34]()`. 
* **Detection Criteria**: A PR is classified as bot-generated if `pr.user.type === 'Bot'`, if the username matches patterns like `/\[bot\]$/`, `agent`, or `renovate`, if automation labels (`bot`, `dependencies`, `automated`, `agent`) are attached, if opened via GitHub App, or if commit emails contain `[bot]@` `[.github/workflows/bot-pr-review-gate.yml:95-113]()`.
* **Exemptions**: Trusted bots like `dependabot[bot]` bypass the gate entirely `[.github/workflows/bot-pr-review-gate.yml:31-34]()`.

Sources: `[.github/workflows/auto-strands-review.yml:1-68]`, `[.github/workflows/bot-pr-review-gate.yml:1-143]()`

---

## Issue Responder & Labeler

### Issue Responder (`issue-responder.yml`)
The `issue-responder.yml` workflow listens for newly opened issues by repository-affiliated authors (`OWNER`, `MEMBER`, `COLLABORATOR`) `[.github/workflows/issue-responder.yml:1-21]()`. It assumes an AWS IAM role via OIDC and instantiates the `@aws-sdk/client-bedrock-agentcore` SDK client to call `InvokeAgentRuntimeCommand` against a configured AgentCore runtime ARN `[.github/workflows/issue-responder.yml:24-82]()`. It generates a W3C trace context (`traceParent`) to correlate GitHub Action executions with CloudWatch logs and traces `[.github/workflows/issue-responder.yml:61-75]()`.

### Issue Labeler (`issue-labeler.yml`)
The `issue-labeler.yml` workflow automatically classifies issues and pull requests across three distinct axes (Area, Type, and Language) using the `strands-agents/devtools/issue-labeler` action with configuration files in `.github/labelers/` `[.github/workflows/issue-labeler.yml:1-59]()`. Types are strictly governed by rules defined in `.github/labelers/type.yml` (mapping conventional commits such as `feat` to `enhancement`, `fix` to `bug`, and proposals to `design`) `[.github/labelers/type.yml:1-40]()`.

Sources: `[.github/workflows/issue-responder.yml:1-106]`, `[.github/workflows/issue-labeler.yml:1-60]`, `[.github/labelers/type.yml:1-40]()`

---

## PR Complexity, Size Metrics & Conventional Commits

### PR Title Validation (`pr-title.yml`)
Pull request titles must conform to Conventional Commits via `amannn/action-semantic-pull-request` `[.github/workflows/pr-title.yml:1-22]()`. Permitted types include `feat`, `fix`, `docs`, `blog`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`, and `design` `[.github/workflows/pr-title.yml:23-36]()`. Subjects must start with a lowercase letter `[.github/workflows/pr-title.yml:38-40]()`.

### Complexity and Size Evaluation
Complexity metrics assess modifications using Cognitive Complexity watermarks (`team/COMPLEXITY.md`). Sizing and complexity thresholds map directly to labels applied via automated scripts:
* **Size Tiers**: `size/xs` ($\le 20$ lines), `size/s` ($21-100$ lines), up to `size/xl` ($>1000$ lines) `[.github/scripts/pr-metrics/pr-metrics.test.mjs:50-53]()`.
* **Complexity Tiers**: `complexity/low` ($\le 10$), `complexity/medium` ($11-25$), and `complexity/high` ($>25$) `[.github/scripts/pr-metrics/pr-metrics.test.mjs:54-57]()`.

Sources: `[.github/workflows/pr-title.yml:1-44]`, `[team/COMPLEXITY.md:1-119]`, `[.github/scripts/pr-metrics/pr-metrics.test.mjs:1-182]()`

---

## Maintenance, Housekeeping & Dependabot

### Auto-Close Stale Items (`auto-close.yml`)
The `auto-close.yml` workflow runs on a cron schedule (Monday-Friday at 2 PM UTC) to identify and close stale issues and pull requests bearing `autoclose in 3 days` or `autoclose in 7 days` labels `[.github/workflows/auto-close.yml:1-36]()`. It verifies comment authorship against repository write/admin permission levels before finalizing closures `[.github/workflows/auto-close.yml:51-87]()`.

### Dependabot Configuration (`dependabot.yml`)
Dependabot manages dependency updates across Python SDKs (`strands-py`), MCP servers (`strands-mcp`), TypeScript workspace roots, and documentation sites (`/site`) `[.github/dependabot.yml:1-186]()`. 
* **Versioning Strategy**: Configured with `increase-if-necessary` to adjust constraint floors at major boundaries `[.github/dependabot.yml:13-15]()`.
* **Grouping & Cooldowns**: Dev tooling and minor/patch production updates are batched into grouped PRs, whereas major version bumps are isolated and subject to a 30-day cooldown window (`semver-major-days: 30`) to allow manual vetting `[.github/dependabot.yml:4-15, 31-36]()`.

Sources: `[.github/workflows/auto-close.yml:1-176]`, `[.github/dependabot.yml:1-186]()`

---

## Workflow Integration Map

```mermaid
graph LR
    subgraph "GitHub_Workflows"
        W1["strands-command.yml"]
        W2["auto-strands-review.yml"]
        W3["issue-responder.yml"]
        W4["auto-close.yml"]
        W5["bot-pr-review-gate.yml"]
    end

    subgraph "Code_Entity_Space"
        E1["strands-agent-runner"]
        E2["BedrockAgentCoreClient"]
        E3["isAuthorizedUser"]
        E4["checkBotReviews"]
    end

    subgraph "Infrastructure"
        I1["AWS S3 (Sessions)"]
        I2["AWS Bedrock AgentCore"]
        I3["GitHub REST API"]
    end

    W1 -- "uses" --> E1
    W3 -- "instantiates" --> E2
    W2 -- "triggers" --> W1
    W4 -- "calls" --> E3
    W5 -- "evaluates" --> E4
    E1 -- "persists_to" --> I1
    E2 -- "invokes" --> I2
    E3 -- "queries" --> I3
    E4 -- "queries" --> I3
```
Sources: `[.github/workflows/strands-command.yml:78]`, `[.github/workflows/issue-responder.yml:41]`, `[.github/workflows/auto-close.yml:70]`, `[.github/workflows/bot-pr-review-gate.yml:35]()`

---

# Page: Test Infrastructure (CDK)

# Test Infrastructure (CDK)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-mcp/tests/test_server.py](strands-mcp/tests/test_server.py)
- [strands-mcp/tests_integ/test_parse_pipeline.py](strands-mcp/tests_integ/test_parse_pipeline.py)
- [strands-ts/test/integ/__fixtures__/model-providers.ts](strands-ts/test/integ/__fixtures__/model-providers.ts)
- [test-infra/bin/test-infra.ts](test-infra/bin/test-infra.ts)
- [test-infra/lib/constructs/bedrock-knowledge-base-test-resources.ts](test-infra/lib/constructs/bedrock-knowledge-base-test-resources.ts)
- [test-infra/lib/constructs/integ-test-role.ts](test-infra/lib/constructs/integ-test-role.ts)
- [test-infra/lib/constructs/ssh-ec2-test-resources.ts](test-infra/lib/constructs/ssh-ec2-test-resources.ts)
- [test-infra/lib/constructs/test-feature-construct.ts](test-infra/lib/constructs/test-feature-construct.ts)
- [test-infra/lib/stacks/test-infra-stack.ts](test-infra/lib/stacks/test-infra-stack.ts)
- [test-infra/package-lock.json](test-infra/package-lock.json)
- [test-infra/package.json](test-infra/package.json)
- [test-infra/test/test-infra.test.ts](test-infra/test/test-infra.test.ts)

</details>



## Purpose and Scope

The `test-infra` package (`test-infra/`) is an AWS CDK application responsible for provisioning and managing cloud-based test resources required by integration test suites across the Strands monorepo. It manages IAM roles with OIDC federation for GitHub Actions workflows, Bedrock knowledge base test resources backed by S3 Vectors, and isolated SSH EC2 test sandboxes. Resources can be selectively deployed using CDK context flags or enabled in full.

Sources: `test-infra/bin/test-infra.ts:1-45` [test-infra/bin/test-infra.ts:1-44](), `test-infra/lib/stacks/test-infra-stack.ts:1-42` [test-infra/lib/stacks/test-infra-stack.ts:1-41]()

---

## Architecture and Deployment Flow

The CDK entrypoint script `bin/test-infra.ts` initializes the CDK `App`, parses the `testFeatures` context flag to filter optional resources, evaluates internal deployment environment variables, and instantiates the `StrandsTestInfraStack` class.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    App["cdk.App"] --> Stack["StrandsTestInfraStack\n(test-infra-stack.ts)"]
    Stack --> Role["IntegTestRole\n(integ-test-role.ts)"]
    Stack --> KB["BedrockKnowledgeBaseTestResources\n(bedrock-knowledge-base-test-resources.ts)"]
    Stack --> SSH["SshEc2TestResources\n(ssh-ec2-test-resources.ts)"]
    
    CLI["bin/test-infra.ts"] -->|"Reads -c testFeatures & Env"| App
    Role -->|"Grants Scoped Permissions"| KB
    Role -->|"Grants Scoped Permissions"| SSH
    KB -->|"Publishes IDs"| SSM["AWS SSM Parameter Store"]
    SSH -->|"Publishes Instance/Key"| SSM
end
```
*Figure 1: CDK Deployment Architecture mapping natural language components to code entities.*

Sources: `test-infra/bin/test-infra.ts:1-45` [test-infra/bin/test-infra.ts:1-44](), `test-infra/lib/stacks/test-infra-stack.ts:1-42` [test-infra/lib/stacks/test-infra-stack.ts:1-41]()

---

## Integration Test Identity and OIDC Federation (`IntegTestRole`)

The `IntegTestRole` construct (`test-infra/lib/constructs/integ-test-role.ts`) defines the primary IAM role assumed by integration test runners to interact with deployed AWS resources.

### Trust Relationships & Authentication Modes

Depending on whether `internal` mode (`STRANDS_TEST_INFRA_INTERNAL=true`) is active, the role establishes different trust relationships:
- **Internal / GitHub Actions OIDC Mode**: Configures a `CompositePrincipal` combining an `iam.FederatedPrincipal` trusting GitHub's OIDC provider (`token.actions.githubusercontent.com`) for public repositories (`harness-sdk`, `tools`, `agent-builder`, `evals`, `sdk-python`, `sdk-typescript`) and private repositories configured via `STRANDS_TEST_INFRA_PRIVATE_REPOS`, plus optional runner roles specified in `STRANDS_TEST_INFRA_RUNNER_ROLES`.
- **Community Mode**: Falls back to an `AccountPrincipal` restricted to the deployment account.

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions Workflow"
    participant OIDC as "AWS OIDC Provider"
    participant IAM as "IntegTestRole (integ-test-role.ts)"
    participant AWS as "AWS Services (Bedrock/SSM/S3)"

    GH->>OIDC: AssumeRoleWithWebIdentity (JWT Token)
    OIDC->>IAM: Validate Subject & Audience (sts.amazonaws.com)
    IAM--->GH: Return Temporary Security Credentials
    GH->>AWS: Execute Integration Tests (Assume Role)
```
*Figure 2: OIDC Federation Data Flow for Integration Test Execution.*

Sources: `test-infra/lib/constructs/integ-test-role.ts:27-86` [test-infra/lib/constructs/integ-test-role.ts:27-86]()

---

## Test Feature Constructs and Abstract Base (`TestFeatureConstruct`)

All optional feature resource groups inherit from the `TestFeatureConstruct` abstract base class (`test-infra/lib/constructs/test-feature-construct.ts`). It encapsulates standard helper methods for constructing deterministic SSM parameter paths and granting read permissions.

- `ssmPath(...segments: string[])`: Builds hierarchical parameter paths formatted under `/strands/test-infra/<feature-name>/...`.
- `grantSsmParameterRead(role: iam.IRole)`: Attaches a policy statement granting `ssm:GetParameter` and `ssm:GetParameters` on all parameters published by the specific feature.

Sources: `test-infra/lib/constructs/test-feature-construct.ts:1-36` [test-infra/lib/constructs/test-feature-construct.ts:1-36]()

---

## Bedrock Knowledge Base Test Resources (`BedrockKnowledgeBaseTestResources`)

The `BedrockKnowledgeBaseTestResources` class (`test-infra/lib/constructs/bedrock-knowledge-base-test-resources.ts`) provisions a fully configured Amazon Bedrock Knowledge Base for retrieval and vector search integration tests.

### Implementation Details
1. **Embedding Model**: Uses Titan Text Embeddings v2 (`AMAZON_TITAN_EMBED_TEXT_V2_0`) configured for 1024-dimensional vectors with float32 data types and cosine distance metric.
2. **Vector Store**: Provisions an S3 Vectors index (`AWS::S3Vectors::Index`) with non-filterable metadata keys (`AMAZON_BEDROCK_TEXT`, `AMAZON_BEDROCK_METADATA`) excluded to allow Bedrock chunk tracking.
3. **Data Sources**: Creates two distinct data sources on the shared index:
   - **S3 Data Source**: Backed by a temporary S3 bucket (`sourceBucket`) where integration tests stage raw documents prior to triggering S3 URI ingestion.
   - **CUSTOM Data Source**: Supports inline document pushing through direct API ingestion without a backing store.
4. **SSM Parameter Publishing**: Publishes resource IDs (`knowledge-base-id`, `s3-data-source-id`, `custom-data-source-id`, `s3-source-bucket-name`) to SSM parameter paths.
5. **IAM Grants**: Grants the integration test role permission to call `bedrock:Retrieve`, `bedrock:IngestKnowledgeBaseDocuments`, `bedrock:GetKnowledgeBaseDocuments`, and `bedrock:ListKnowledgeBaseDocuments`.

Sources: `test-infra/lib/constructs/bedrock-knowledge-base-test-resources.ts:40-170` [test-infra/lib/constructs/bedrock-knowledge-base-test-resources.ts:40-170]()

---

## SSH EC2 Test Resources (`SshEc2TestResources`)

The `SshEc2TestResources` class (`test-infra/lib/constructs/ssh-ec2-test-resources.ts`) provisions an isolated Linux instance used by SSH sandbox integration tests.

### Network Isolation and SSM Port-Forwarding
- **Isolated VPC**: Configures a single-AZ `ec2.Vpc` with zero NAT gateways and a purely isolated private subnet (`PRIVATE_ISOLATED`).
- **VPC Endpoints**: Attaches three interface VPC endpoints (`SSM`, `SSM_MESSAGES`, `EC2_MESSAGES`) so the internal AWS Systems Manager agent can communicate with the control and data plane without internet access.
- **Compute Target**: Provisions a `t4g.nano` ARM64 instance running Amazon Linux 2023 with IMDSv2 enforced (`requireImdsv2: true`) and SSM session permissions enabled (`ssmSessionPermissions: true`).
- **Key Pair**: Generates an ED25519 `ec2.KeyPair` whose private key is automatically stored in SSM.
- **IAM Grants**: Grants the integration test role permissions to execute `ssm:StartSession`, `ssmmessages:OpenDataChannel`, `ssm:TerminateSession`, and read the private key parameter.

Sources: `test-infra/lib/constructs/ssh-ec2-test-resources.ts:24-148` [test-infra/lib/constructs/ssh-ec2-test-resources.ts:24-148]()

---

## CDK Unit Testing (`test-infra.test.ts`)

The test suite located at `test-infra/test/test-infra.test.ts` uses `aws-cdk-lib/assertions` (`Template`, `Match`) to validate synthesized CloudFormation templates against architectural invariants without deploying live infrastructure. Tests verify resource property mappings, IAM role assumptions under OIDC vs. account principal modes, instance sizing (`t4g.nano`), and SSM endpoint counts.

Sources: `test-infra/test/test-infra.test.ts:1-202` [test-infra/test/test-infra.test.ts:1-202]()

---

# Page: Testing Guide

# Testing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/docs/TESTING.md](strands-py/docs/TESTING.md)
- [strands-ts/docs/TESTING.md](strands-ts/docs/TESTING.md)
- [strands-ts/eslint.config.js](strands-ts/eslint.config.js)
- [strands-ts/src/__fixtures__/agent-helpers.ts](strands-ts/src/__fixtures__/agent-helpers.ts)
- [strands-ts/src/vended-tools/bash/bash.ts](strands-ts/src/vended-tools/bash/bash.ts)

</details>



The Strands Agents SDK employs a multi-layered testing strategy across its monorepo to ensure reliability across TypeScript, Python, and WebAssembly environments. The strategy spans unit tests for core logic, integration tests for model providers and sandboxes, and package-level smoke tests to verify distribution integrity.

### Cross-Language Testing Strategy

The monorepo architecture necessitates language-specific test runners and patterns, unified by a shared set of architectural expectations (such as the ReAct loop behavior).

| Layer | TypeScript (`strands-ts`) | Python (`strands-py`) |
| :--- | :--- | :--- |
| **Unit Testing** | Vitest | Pytest |
| **Async Handling** | Native Promises / `async/await` | `pytest-asyncio` |
| **Environment** | Node.js & Chromium (via Vitest) | Hatch environments |
| **Mocking** | `MockMessageModel`, `MockHookProvider` [strands-ts/docs/TESTING.md:13-17]() | `MockedModelProvider`, `MockHookProvider` [strands-py/docs/TESTING.md:27-28]() |
| **CI Integration** | GitHub Actions (NPM Pack check) | GitHub Actions (CloudWatch Metrics) |

### Test Infrastructure Mapping

The following diagram bridges natural language testing concepts to specific code entities used to implement them across the SDK.

**Testing Entity Mapping**
```mermaid
graph TD
    subgraph "TypeScript (Vitest)"
        TS_Agent["Agent [strands-ts/src/agent/index.ts]"]
        TS_MockModel["MockMessageModel [strands-ts/src/__fixtures__/mock-message-model.ts]"]
        TS_HookFix["MockHookProvider [strands-ts/src/__fixtures__/mock-hook-provider.ts]"]
    end

    subgraph "Python (Pytest)"
        PY_Agent["Agent [strands-py/src/strands/agent/agent.py]"]
        PY_MockModel["MockedModelProvider [strands-py/tests/fixtures/mocked_model_provider.py]"]
        PY_EventLoop["event_loop_cycle [strands-py/src/strands/event_loop/event_loop.py]"]
    end

    TS_Agent --> TS_MockModel
    TS_Agent --> TS_HookFix
    PY_Agent --> PY_EventLoop
    PY_EventLoop --> PY_MockModel
```
Sources: [strands-ts/src/__fixtures__/mock-message-model.ts:8-15](), [strands-ts/src/__fixtures__/mock-hook-provider.ts:10-15](), [strands-py/src/strands/agent/agent.py:111-152](), [strands-py/tests/fixtures/mocked_model_provider.py:10-25](), [strands-py/src/strands/event_loop/event_loop.py:179-184]().

### TypeScript Testing Patterns

The TypeScript SDK uses **Vitest** for its test runner. Tests are co-located with source files in `__tests__` directories [strands-ts/docs/TESTING.md:35-44](). The SDK supports multi-environment testing, where file naming determines if a test runs in Node.js, the browser, or both [strands-ts/docs/TESTING.md:56-64]().

Key patterns include:
*   **Mocking Model Providers**: Using `MockMessageModel` to simulate LLM content blocks and auto-generate stream events [strands-ts/docs/TESTING.md:13]().
*   **Agent Assertions**: Using `expectAgentResult()` to verify stop reasons, message text, and cycle counts [strands-ts/docs/TESTING.md:22]().
*   **Telemetry Mocking**: `MockSpan` and `MockMeter` allow for precise assertions on OpenTelemetry traces and metrics produced during execution [strands-ts/docs/TESTING.md:25-27]().
*   **Selective Testing**: The `run-selective-ts.sh` script uses Vitest's module-graph tracer to run only integration tests affected by specific code changes, falling back to full suites for structural changes like `package.json` updates [test-infra/scripts/run-selective-ts.sh:79-97]().

For details, see [TypeScript Testing Patterns](#15.1).

Sources: [strands-ts/docs/TESTING.md:7-75](), [test-infra/scripts/run-selective-ts.sh:79-97]()

### Python Testing Patterns

The Python SDK utilizes **Pytest** and **Hatch**. Unit tests mirror the `src/strands/` structure exactly under `tests/strands/` [strands-py/docs/TESTING.md:9](). The SDK uses `pytest-asyncio` in strict mode for testing the async agent loop [strands-py/docs/TESTING.md:39-42]().

Key patterns include:
*   **Fixture Reuse**: Shared fixtures like `MockedModelProvider` and `MockHookProvider` are stored in `tests/fixtures/` to avoid hand-rolling mocks [strands-py/docs/TESTING.md:21-35]().
*   **Assertion Scannability**: Using `tru_<noun>` and `exp_<noun>` variable prefixes to make arrange/assert pairs easily readable [strands-py/docs/TESTING.md:51-56]().
*   **Moto Integration**: The `moto_mock_aws` fixture is used to ensure unit tests never hit real AWS services [strands-py/docs/TESTING.md:35]().

For details, see [Python Testing Patterns](#15.2).

Sources: [strands-py/docs/TESTING.md:7-82]()

### Integration & Infrastructure Testing

Integration tests live in separate directories (`test/integ/` for TS and `tests_integ/` for Python) and typically require real provider credentials [strands-ts/docs/TESTING.md:48-54](), [strands-py/docs/TESTING.md:10]().

**Infrastructure Test Mapping**
```mermaid
graph TD
    subgraph "AWS CDK Constructs"
        Role["IntegTestRole [test-infra/lib/constructs/integ-test-role.ts]"]
        KB["BedrockKnowledgeBaseTestResources [test-infra/lib/constructs/bedrock-knowledge-base-test-resources.ts]"]
        SSH["SshEc2TestResources [test-infra/lib/constructs/ssh-ec2-test-resources.ts]"]
    end

    subgraph "Test Features"
        DirectIngest["Direct Ingestion Tests"]
        SSHSandbox["SSH Sandbox Tests"]
    end

    Role --> DirectIngest
    KB --> DirectIngest
    SSH --> SSHSandbox
```
Sources: [test-infra/lib/constructs/integ-test-role.ts:27-30](), [test-infra/lib/constructs/bedrock-knowledge-base-test-resources.ts:40-60](), [test-infra/lib/constructs/ssh-ec2-test-resources.ts:24-32]().

Integration infrastructure is managed via AWS CDK in the `test-infra/` package. This includes:
*   **IntegTestRole**: A shared identity for integration tests that assumes permissions for Bedrock models and knowledge bases [test-infra/lib/constructs/integ-test-role.ts:96-133]().
*   **Knowledge Base Resources**: Sets up `AWS::Bedrock::KnowledgeBase` with S3 Vectors for testing direct ingestion APIs [test-infra/lib/constructs/bedrock-knowledge-base-test-resources.ts:72-93]().
*   **SSH Resources**: Provisions isolated `T4G.NANO` EC2 instances for validating the SSH sandbox via SSM port-forwarding [test-infra/lib/constructs/ssh-ec2-test-resources.ts:59-74]().

**Integration Pipeline Flow**
```mermaid
graph LR
    subgraph "Verification Stages"
        Unit["Unit Tests (Mocked Models)"]
        Integ["Integ Tests (Bedrock/Anthropic/S3)"]
        Smoke["Smoke Tests (NPM Pack/CJS)"]
    end

    Unit --> Integ
    Integ --> Smoke
```
Sources: [strands-ts/docs/TESTING.md:48-54](), [strands-py/docs/TESTING.md:10]().

Sources:
- [strands-ts/docs/TESTING.md:7-75]()
- [strands-py/docs/TESTING.md:7-82]()
- [test-infra/lib/constructs/integ-test-role.ts:27-133]()
- [test-infra/scripts/run-selective-ts.sh:79-127]()
- [test-infra/lib/constructs/bedrock-knowledge-base-test-resources.ts:40-155]()
- [test-infra/lib/constructs/ssh-ec2-test-resources.ts:24-74]()

---

# Page: TypeScript Testing Patterns

# TypeScript Testing Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/docs/TESTING.md](strands-py/docs/TESTING.md)
- [strands-ts/docs/TESTING.md](strands-ts/docs/TESTING.md)
- [strands-ts/eslint.config.js](strands-ts/eslint.config.js)
- [strands-ts/src/__fixtures__/agent-helpers.ts](strands-ts/src/__fixtures__/agent-helpers.ts)
- [strands-ts/src/vended-plugins/index.ts](strands-ts/src/vended-plugins/index.ts)
- [strands-ts/src/vended-tools/bash/bash.ts](strands-ts/src/vended-tools/bash/bash.ts)
- [strands-ts/test/integ/__fixtures__/test-helpers.ts](strands-ts/test/integ/__fixtures__/test-helpers.ts)
- [strands-ts/test/integ/interrupt.test.ts](strands-ts/test/integ/interrupt.test.ts)
- [strands-ts/test/integ/interventions.test.ts](strands-ts/test/integ/interventions.test.ts)
- [strands-ts/test/integ/memory/_bedrock-kb-test-helpers.ts](strands-ts/test/integ/memory/_bedrock-kb-test-helpers.ts)
- [strands-ts/test/integ/memory/bedrock-knowledge-base-memory-manager.test.node.ts](strands-ts/test/integ/memory/bedrock-knowledge-base-memory-manager.test.node.ts)
- [strands-ts/test/packages/cjs-module/cjs.js](strands-ts/test/packages/cjs-module/cjs.js)
- [strands-ts/test/packages/esm-module/esm.js](strands-ts/test/packages/esm-module/esm.js)
- [strands-ts/test/packages/npm-pack/verify.ts](strands-ts/test/packages/npm-pack/verify.ts)

</details>



This page details the testing architecture, validation patterns, fixture libraries, integration test workflows, and packaging smoke tests used across the Strands TypeScript SDK (`strands-ts`). The testing framework is designed to provide high confidence across both Node.js and browser environments while handling the asynchronous, non-deterministic nature of LLM agent execution.

## 1. Vitest Configuration & Execution Environments

The SDK relies on **Vitest** for running unit and integration tests [strands-ts/docs/TESTING.md:1-58](). Because the SDK targets multiple runtimes (Node.js backend, browser runtimes, and WebAssembly packages), test suites are partitioned by environment using explicit file extensions [strands-ts/docs/TESTING.md:58-64]().

File naming conventions determine execution targets:
* `*.test.ts`: Executes in **both** Node.js and browser environments [strands-ts/docs/TESTING.md:60]().
* `*.test.node.ts`: Executes exclusively in the **Node.js** environment, permitting file-system access or native module imports [strands-ts/docs/TESTING.md:61]().
* `*.test.browser.ts`: Executes exclusively in **browser** environments via Playwright runners [strands-ts/docs/TESTING.md:62]().

ESLint rules enforce boundaries across test files. Unit tests governed by `unitTestRules` and integration tests governed by `integTestRules` prevent cross-workspace import violations [strands-ts/eslint.config.js:35-48](). For instance, integration tests must import via `$/sdk/*` path aliases rather than relative parent paths [strands-ts/eslint.config.js:128-140]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        EnvironmentTarget["Multi-Environment Test Execution"]
        LintValidation["Static Linting Rules"]
    end

    subgraph "Code Entity Space"
        NodeRunner["vitest.config.ts"]
        FileSuffixNode["*.test.node.ts"]
        FileSuffixUniversal["*.test.ts"]
        LintConfig["eslint.config.js:unitTestRules"]
        IntegLint["eslint.config.js:integTestRules"]
    end

    EnvironmentTarget --> NodeRunner
    EnvironmentTarget --> FileSuffixNode
    EnvironmentTarget --> FileSuffixUniversal
    LintValidation --> LintConfig
    LintValidation --> IntegLint
```

Sources: [strands-ts/docs/TESTING.md:56-64](), [strands-ts/eslint.config.js:35-48]()

## 2. Test Naming & Project Organization

Test files are separated by scope into unit tests (co-located) and integration tests (centralized) [strands-ts/docs/TESTING.md:31-55]().

* **Unit Tests**: Placed inside `__tests__` subdirectories directly adjacent to the implementation files they test (e.g., `src/subdir/__tests__/agent.test.ts`) [strands-ts/docs/TESTING.md:35-44]().
* **Integration Tests**: Centralized under `test/integ/` to manage suites requiring network connections, cloud credentials, or external mock servers [strands-ts/docs/TESTING.md:46-54]().

Sources: [strands-ts/docs/TESTING.md:31-55]()

## 3. Test Fixtures Library (`src/__fixtures__/`)

To eliminate boilerplate and ensure deterministic assertions when testing asynchronous agents, the SDK provides a robust collection of test helpers and mock entities in `src/__fixtures__/` [strands-ts/docs/TESTING.md:7-30]().

Key fixtures include:
* **`MockMessageModel`**: Simulates model output sequences and auto-generates stream events for agent loop tests [strands-ts/docs/TESTING.md:13]().
* **`createMockAgent()`**: Instantiates a minimal mock `Agent` configured with message stores, `StateStore`, and a mock `ToolRegistry` [strands-ts/src/__fixtures__/agent-helpers.ts:65-95]().
* **`expectAgentResult()`**: An asymmetric matcher used inside `expect()` blocks to validate `AgentResult` attributes such as `stopReason`, cycle count, message contents, and traces [strands-ts/src/__fixtures__/agent-helpers.ts:176-193]().
* **`MockHookProvider`**: Records lifecycle hook execution order and verifies event payloads [strands-ts/docs/TESTING.md:17]().
* **`createMockTool()` / `createRandomTool()`**: Generates mock tools with custom callback behaviors or dummy schemas [strands-ts/docs/TESTING.md:18-19]().
* **`MockSpan` / `MockMeter`**: OpenTelemetry mock implementations that record spans, metrics, counters, and histograms for observability testing [strands-ts/docs/TESTING.md:25-27]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentTest["Agent Lifecycle Verification"]
        ToolTest["Tool Execution Validation"]
        TelemetryTest["Observability Metric Assertions"]
    end

    subgraph "Code Entity Space"
        MockAgent["createMockAgent() (agent-helpers.ts)"]
        ResultMatcher["expectAgentResult() (agent-helpers.ts)"]
        ToolBuilder["createMockTool() (tool-helpers.ts)"]
        SpanMock["MockSpan (mock-span.ts)"]
        MeterMock["MockMeter (mock-meter.ts)"]
    end

    AgentTest --> MockAgent
    AgentTest --> ResultMatcher
    ToolTest --> ToolBuilder
    TelemetryTest --> SpanMock
    TelemetryTest --> MeterMock
```

Sources: [strands-ts/docs/TESTING.md:7-30](), [strands-ts/src/__fixtures__/agent-helpers.ts:65-193]()

## 4. Integration Tests under `test/integ/`

Integration tests reside in `test/integ/` and exercise the SDK against live providers or complex subsystems, such as multi-agent handoffs, interruption lifecycles, and Bedrock Knowledge Bases [strands-ts/docs/TESTING.md:46-54](), [strands-ts/test/integ/memory/bedrock-knowledge-base-memory-manager.test.node.ts:60-60](), [strands-ts/test/integ/interrupt.test.ts:1-110]().

Because integration environments often deal with eventually consistent stores or interrupted execution flows, helper utilities are provided:
* **`waitFor()`**: Polls asynchronous predicates until success or timeout [strands-ts/test/integ/__fixtures__/test-helpers.ts:48-58]().
* **`resumeUntilDone()`**: Automatically drives interrupted agents by responding to pending interrupts across multiple execution rounds [strands-ts/test/integ/__fixtures__/test-helpers.ts:97-114]().
* **Bedrock Knowledge Base Helpers**: Functions like `uniqueMarker()`, `waitForIndexed()`, and `cleanupCustomDocument()` manage isolated test data lifecycle in AWS Bedrock [strands-ts/test/integ/memory/_bedrock-kb-test-helpers.ts:14-96]().

Sources: [strands-ts/test/integ/memory/bedrock-knowledge-base-memory-manager.test.node.ts:60-94](), [strands-ts/test/integ/__fixtures__/test-helpers.ts:48-114](), [strands-ts/test/integ/memory/_bedrock-kb-test-helpers.ts:14-96](), [strands-ts/test/integ/interrupt.test.ts:1-110]()

## 5. npm-pack, CJS, and ESM Smoke Tests

To guarantee that consumers can successfully import the SDK without bundling issues or optional peer dependency leaks, packaging verification scripts run against built tarballs [strands-ts/test/packages/npm-pack/verify.ts:1-12](), [strands-ts/test/packages/cjs-module/cjs.js:1-5](), [strands-ts/test/packages/esm-module/esm.js:1-5]().

* **`verify.ts`**: Simulates a minimal consumer environment with only mandatory peer dependencies installed, ensuring that optional peers (such as specific cloud providers or heavy adapters) do not trigger module-load failures [strands-ts/test/packages/npm-pack/verify.ts:1-12]().
* **`cjs.js`**: Verifies dynamic `import()` interoperability from a pure CommonJS project context [strands-ts/test/packages/cjs-module/cjs.js:1-5]().
* **`esm.js`**: Validates native ES module subpath exports and named barrel exports in a Node.js ESM environment [strands-ts/test/packages/esm-module/esm.js:1-4]().

Sources: [strands-ts/test/packages/npm-pack/verify.ts:1-151](), [strands-ts/test/packages/cjs-module/cjs.js:1-129](), [strands-ts/test/packages/esm-module/esm.js:1-160]()

---

# Page: Python Testing Patterns

# Python Testing Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/harness-py-integration-test.yml](.github/workflows/harness-py-integration-test.yml)
- [.github/workflows/harness-py-security-audit.yml](.github/workflows/harness-py-security-audit.yml)
- [.github/workflows/harness-py-test-package-build.yml](.github/workflows/harness-py-test-package-build.yml)
- [.github/workflows/release-harness-py.yml](.github/workflows/release-harness-py.yml)
- [.husky/lint-python.sh](.husky/lint-python.sh)
- [.husky/pre-commit](.husky/pre-commit)
- [harness-py/pyproject.toml](harness-py/pyproject.toml)
- [strands-py/pyproject.toml](strands-py/pyproject.toml)
- [strands-py/src/strands/models/llamacpp.py](strands-py/src/strands/models/llamacpp.py)
- [strands-py/src/strands/types/content.py](strands-py/src/strands/types/content.py)
- [strands-py/src/strands/types/media.py](strands-py/src/strands/types/media.py)
- [strands-py/tests/conftest.py](strands-py/tests/conftest.py)
- [strands-py/tests/strands/models/test_llamacpp.py](strands-py/tests/strands/models/test_llamacpp.py)
- [strands-py/tests_integ/conftest.py](strands-py/tests_integ/conftest.py)
- [strands-py/tests_integ/models/test_model_anthropic.py](strands-py/tests_integ/models/test_model_anthropic.py)
- [strands-py/tests_integ/models/test_model_llamacpp.py](strands-py/tests_integ/models/test_model_llamacpp.py)
- [strands-py/tests_integ/resources/pineapple.mp3](strands-py/tests_integ/resources/pineapple.mp3)
- [strands-ts/test/integ/models/anthropic.test.ts](strands-ts/test/integ/models/anthropic.test.ts)

</details>



The purpose and scope of this page is to document the comprehensive Python testing strategy implemented across `strands-py` and `harness-py`. This includes Hatch environment management, `pytest-asyncio` execution flows, unit test layout under `tests/strands`, integration test organization (`tests_integ`) and `conftest` fixtures, typing validation, and model provider integration tests.

---

## Hatch Test Environments & Monorepo Configuration

The Python packages utilize `hatch` as their build system and environment manager. The main SDK configuration (`strands-py/pyproject.toml`) and harness configuration (`harness-py/pyproject.toml`) define isolated environments for testing and static analysis [strands-py/pyproject.toml:163-179](), [harness-py/pyproject.toml:94-96]().

### Test Matrices and Overrides
The `hatch-test` environment matrix specifies execution across Python versions `3.10` through `3.14` using `uv` as the fast installer [strands-py/pyproject.toml:163-179](). It includes overrides for testing compatibility ranges, such as `STRANDS_TEST_MCP_V1` to cap MCP dependencies at `1.x` for legacy protocol validation [strands-py/pyproject.toml:180-185]().

### Static Analysis Environments
The `hatch-static-analysis` environment runs `ruff` for formatting and linting alongside `mypy` for strict type checking on `./src` and `./tests_typing` [strands-py/pyproject.toml:133-160]().

Sources: [strands-py/pyproject.toml:133-185](), [harness-py/pyproject.toml:94-96]()

---

## Unit Test Layout & `pytest-asyncio` Patterns

Unit tests are organized under `tests/strands/` mirroring the source layout. Because the agent ReAct loop and streaming mechanics are asynchronous, unit tests leverage `pytest-asyncio` with `asyncio_mode = "auto"` configured in `pyproject.toml` [harness-py/pyproject.toml:94-96]().

### Mocking Providers and Configurations
Unit tests validate model providers, such as `LlamaCppModel`, by mocking `httpx.AsyncClient` or server responses without requiring live hardware [strands-py/tests/strands/models/test_llamacpp.py:20-42](). Tests confirm proper payload generation, parameter mapping (`top_k`, `repeat_penalty`), and error propagation (`ContextWindowOverflowException`, `ModelThrottledException`) [strands-py/tests/strands/models/test_llamacpp.py:76-109]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["AsyncLlamaCppInvocationTest"]
        N2["DefaultConfigInitializationTest"]
    end

    subgraph "CodeEntitySpace"
        C1["tests/strands/models/test_llamacpp.py:test_init_default_config()"]
        C2["src/strands/models/llamacpp.py:LlamaCppModel"]
    end

    N1 --> C2
    N2 --> C1
```
Sources: [strands-py/tests/strands/models/test_llamacpp.py:1-42](), [strands-py/tests/strands/models/test_llamacpp.py:76-109](), [harness-py/pyproject.toml:94-96]()

---

## Integration Test Organization & `conftest` Fixtures

Integration tests reside in `tests_integ/` and exercise live APIs (Bedrock, Anthropic, OpenAI, Llama.cpp) [strands-py/tests_integ/models/test_model_anthropic.py:17-30](), [strands-py/tests_integ/models/test_model_llamacpp.py:1-28]().

### Shared Fixtures (`tests_integ/conftest.py`)
Common fixtures provide standard testing inputs and control environment state:
- `quiet_strands_logging`: Temporarily suppresses verbose debug logs during heavy test runs [strands-py/tests_integ/conftest.py:14-22]().
- Data fixtures (`yellow_img`, `letter_pdf`, `blue_video`, `pineapple_audio`): Load binary resources from disk for multimodal evaluation [strands-py/tests_integ/conftest.py:146-172]().
- Session-start credential loading: `pytest_sessionstart` fetches API keys dynamically from AWS Secrets Manager using `boto3` when `STRANDS_TEST_API_KEYS_SECRET_NAME` is configured [strands-py/tests_integ/conftest.py:137-142](), [strands-py/tests_integ/conftest.py:197-206]().

### Flaky Test Management
Because live LLM APIs exhibit non-determinism and transient rate limits, the `@retry_on_flaky` decorator wraps tests using `tenacity` to apply exponential backoff under configurable exception conditions [strands-py/tests_integ/conftest.py:54-134]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N3["FlakyIntegrationRetryHandler"]
        N4["MultimodalAnthropicAgentTest"]
    end

    subgraph "CodeEntitySpace"
        C3["tests_integ/conftest.py:retry_on_flaky()"]
        C4["tests_integ/models/test_model_anthropic.py:test_agent_invoke_async()"]
    end

    N3 --> C3
    N4 --> C4
```
Sources: [strands-py/tests_integ/conftest.py:14-134](), [strands-py/tests_integ/conftest.py:146-206](), [strands-py/tests_integ/models/test_model_anthropic.py:22-96]()

---

## Typing Tests & Static Verification

To ensure strict type safety across public SDK boundaries, typing tests are maintained under `tests_typing/`. These are executed via `mypy` within the hatch static analysis environment [strands-py/pyproject.toml:133-160](). They verify that generic type variables, `TypedDict` structures (`ContentBlock`, `Message`), and model configurations resolve cleanly without `Any` leaks or coercion errors.

Sources: [strands-py/pyproject.toml:133-160]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/astro.config.mjs](site/astro.config.mjs)
- [site/package-lock.json](site/package-lock.json)
- [site/package.json](site/package.json)
- [site/scripts/api-generation-python.py](site/scripts/api-generation-python.py)
- [site/src/pages/blog/og/[slug].png.ts](site/src/pages/blog/og/[slug].png.ts)
- [site/src/plugins/vite-plugin-sdk-setup.ts](site/src/plugins/vite-plugin-sdk-setup.ts)
- [site/src/util/github.ts](site/src/util/github.ts)
- [site/test-snippets/package.json](site/test-snippets/package.json)
- [site/typedoc-tsconfig.json](site/typedoc-tsconfig.json)

</details>



The Strands documentation site, located in the `site/` directory, is the central hub for technical guides, API references, and conceptual documentation for both the Python and TypeScript SDKs. It is built as a modern static site using the [Astro](https://astro.build/) framework and the [Starlight](https://starlight.astro.build/) theme, optimized for high-performance delivery and AI-assisted content authoring.

## System Architecture

The documentation system bridges the gap between the raw source code in the monorepo and the rendered user-facing guides. It utilizes a build pipeline that generates API references and verifies code snippets against the actual implementation.

### Documentation Data Flow

The following diagram illustrates how source code and content are transformed into the final documentation site.

**Docs Build and Deployment Pipeline**
```mermaid
graph TD
    subgraph "Source_Space"
        PY_SRC["strands-py/src"]
        TS_SRC["strands-ts/src"]
        MDX_FILES["site/src/content/docs/**/*.mdx"]
    end

    subgraph "Processing_Space"
        PY_GEN["api-generation-python.py"]
        TS_GEN["api-generation-typescript.ts"]
        SNIP_CHECK["npm run typecheck:snippets"]
    end

    subgraph "Static_Site_Generation"
        ASTRO["Astro / Starlight Engine"]
        NAV_CONFIG["navigation.yml"]
    end

    PY_SRC --> PY_GEN
    TS_SRC --> TS_GEN
    PY_GEN --> ASTRO
    TS_GEN --> ASTRO
    MDX_FILES --> ASTRO
    SNIP_CHECK -.-> MDX_FILES
    NAV_CONFIG --> ASTRO

    ASTRO --> GITHUB_PAGES["GitHub Pages Deployment"]
```
Sources: [site/package.json:5-24](), [site/astro.config.mjs:19-24]()

## Site Structure & Content

The site is organized into several distinct content collections. Content is primarily authored in MDX, allowing for interactive components and embedded Mermaid diagrams.

*   **User Guide**: Conceptual documentation and step-by-step tutorials located in `site/src/content/docs/user-guide/`.
*   **API Reference**: Automatically generated documentation for Python and TypeScript, symlinked from `.build/api-docs/` [site/astro.config.mjs:76-80]().
*   **Examples & Labs**: Practical implementation patterns and experimental features located in `site/src/content/docs/examples/` and `site/src/content/docs/labs/`.
*   **Community**: Hub for integrations, catalog entries, and learning materials.

The global navigation and sidebar hierarchy are managed centrally in `site/src/config/navigation.yml`, which is processed by `loadSidebarFromConfig` in `src/sidebar.ts` [site/astro.config.mjs:21-24]().

For details on authoring conventions, directory organization, components, styles, and endpoints, see [Site Structure & Content Authoring](#16.1).

## Automated API Generation & CI/CD

To ensure documentation never drifts from the implementation, the site employs automated generation scripts:
*   **Python**: Uses `scripts/api-generation-python.py` (via `pydoc-markdown`) to extract docstrings from `strands-py` [site/package.json:17-17]().
*   **TypeScript**: Uses `scripts/api-generation-typescript.ts` (via `TypeDoc`) to process `strands-ts` [site/package.json:18-18]().

The site uses a Vite plugin, `sdkSetupPlugin`, to automatically trigger API generation during development if the docs are missing [site/astro.config.mjs:7-7](), [site/package.json:19-20](), [site/src/plugins/vite-plugin-sdk-setup.ts:26-40]().

For details on the generation scripts, changelog syncing, docs CI, and deployment workflows, see [API Reference Generation & Docs CI](#16.2).

## Examples & Deployment Guides

In addition to core documentation and API references, the site hosts comprehensive guides and containerization/deployment recipes for running Strands agents in production. These cover AWS CDK deployments (Lambda, Fargate, App Runner, EC2), Bedrock AgentCore integrations, browser agents, and multi-agent graph/swarm topologies.

For details on these deployment recipes and example applications, see [Examples & Deployment Guides](#16.3).

## Customizations & Integration

The site includes several specialized Astro/Starlight customizations to handle the unique needs of a multi-language SDK:

| Feature | Implementation | Purpose |
| :--- | :--- | :--- |
| **Route Middleware** | `src/route-middleware.ts` | Scopes sidebars to specific sections and generates dynamic API sidebars [site/astro.config.mjs:88-88](). |
| **Snippet Injection** | `remark-mkdocs-snippets.ts` | Allows embedding code sections from the actual SDK source using `--8<--` syntax [site/astro.config.mjs:49-49](). |
| **Relative Links** | `PageLink.astro` | Automatically resolves MkDocs-style relative file links to Astro slugs [site/astro.config.mjs:139-139](). |
| **Language Sync** | `AutoSyncTabs.astro` | Globally syncs Python/TypeScript tabs across the site [site/astro.config.mjs:123-125](). |

## Code Verification

A critical feature of the documentation site is **Snippet Verification**. Code examples in the documentation are often verified against the SDK types during the CI process. The `typecheck:snippets` script runs `tsc` against the `test-snippets` directory (configured via [site/test-snippets/package.json]()) to ensure that any TypeScript code displayed to users is valid [site/package.json:11-11]().

**Code-to-Docs Association**
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        TS_AGENT["Agent Class (strands-ts/src/agent.ts)"]
        PY_AGENT["Agent Class (strands-py/src/strands/agent/agent.py)"]
        PY_GEN_SCRIPT["api-generation-python.py"]
    end

    subgraph "Documentation_Space"
        API_PY_DOCS[".build/api-docs/python/strands.agent.agent.mdx"]
        SNIPPET_TEST["site/test-snippets/package.json"]
    end

    PY_AGENT -- "Processed by" --> PY_GEN_SCRIPT
    PY_GEN_SCRIPT -- "Generates" --> API_PY_DOCS
    TS_AGENT -- "Typechecked by" --> SNIPPET_TEST
```
Sources: [site/package.json:11-11](), [site/test-snippets/package.json:1-19](), [site/scripts/api-generation-python.py:142-181]()

---

# Page: Site Structure & Content Authoring

# Site Structure & Content Authoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/references/mdx-authoring.md](.agents/references/mdx-authoring.md)
- [.agents/references/voice-guide.md](.agents/references/voice-guide.md)
- [.agents/skills/docs-audit/SKILL.md](.agents/skills/docs-audit/SKILL.md)
- [.agents/skills/docs-reviewer/SKILL.md](.agents/skills/docs-reviewer/SKILL.md)
- [.agents/skills/docs-writer/SKILL.md](.agents/skills/docs-writer/SKILL.md)
- [site/SITE-ARCHITECTURE.md](site/SITE-ARCHITECTURE.md)
- [site/public/embeds/strands-harness-benchmarks.html](site/public/embeds/strands-harness-benchmarks.html)
- [site/public/embeds/strands-harness-terminalbench.html](site/public/embeds/strands-harness-terminalbench.html)
- [site/public/robots.txt](site/public/robots.txt)
- [site/src/components/InteractiveToolkit.astro](site/src/components/InteractiveToolkit.astro)
- [site/src/components/Navigation.astro](site/src/components/Navigation.astro)
- [site/src/components/SiteScripts.astro](site/src/components/SiteScripts.astro)
- [site/src/components/overrides/Head.astro](site/src/components/overrides/Head.astro)
- [site/src/components/overrides/MarkdownContent.astro](site/src/components/overrides/MarkdownContent.astro)
- [site/src/content.config.ts](site/src/content.config.ts)
- [site/src/content/authors.yaml](site/src/content/authors.yaml)
- [site/src/content/blog/introducing-strands-harness.mdx](site/src/content/blog/introducing-strands-harness.mdx)
- [site/src/content/blog/introducing-strands-labs.mdx](site/src/content/blog/introducing-strands-labs.mdx)
- [site/src/content/blog/our-production-sdk-hit-99-95-on-arc-agi-3.mdx](site/src/content/blog/our-production-sdk-hit-99-95-on-arc-agi-3.mdx)
- [site/src/content/blog/resources/arc-agi-3/arc-agi-3-example.mp4](site/src/content/blog/resources/arc-agi-3/arc-agi-3-example.mp4)
- [site/src/content/blog/resources/strands-harness/strands-cli-export-demo.mp4](site/src/content/blog/resources/strands-harness/strands-cli-export-demo.mp4)
- [site/src/content/blog/resources/strands-harness/strands-desktop-demo.mp4](site/src/content/blog/resources/strands-harness/strands-desktop-demo.mp4)
- [site/src/content/catalog/agentcore-tool-search.yaml](site/src/content/catalog/agentcore-tool-search.yaml)
- [site/src/content/catalog/cohere.yaml](site/src/content/catalog/cohere.yaml)
- [site/src/content/catalog/crusoe.yaml](site/src/content/catalog/crusoe.yaml)
- [site/src/content/catalog/datadog-ai-guard.yaml](site/src/content/catalog/datadog-ai-guard.yaml)
- [site/src/content/catalog/fireworksai.yaml](site/src/content/catalog/fireworksai.yaml)
- [site/src/content/catalog/nebius-token-factory.yaml](site/src/content/catalog/nebius-token-factory.yaml)
- [site/src/content/catalog/ovhcloud-ai-endpoints.yaml](site/src/content/catalog/ovhcloud-ai-endpoints.yaml)
- [site/src/content/catalog/strands-dynamodb-storage.yaml](site/src/content/catalog/strands-dynamodb-storage.yaml)
- [site/src/content/docs/contribute/contributing/extensions.mdx](site/src/content/docs/contribute/contributing/extensions.mdx)
- [site/src/content/docs/labs/index.mdx](site/src/content/docs/labs/index.mdx)
- [site/src/content/docs/user-guide/harness/index.mdx](site/src/content/docs/user-guide/harness/index.mdx)
- [site/src/content/docs/user-guide/harness/quickstart.mdx](site/src/content/docs/user-guide/harness/quickstart.mdx)
- [site/src/data/quickstart-prompts.ts](site/src/data/quickstart-prompts.ts)
- [site/src/dynamic-sidebar.ts](site/src/dynamic-sidebar.ts)
- [site/src/layouts/BlogPostLayout.astro](site/src/layouts/BlogPostLayout.astro)
- [site/src/pages/[...slug]/index.md.ts](site/src/pages/[...slug]/index.md.ts)
- [site/src/pages/llms-full.txt.ts](site/src/pages/llms-full.txt.ts)
- [site/src/pages/llms.txt.ts](site/src/pages/llms.txt.ts)
- [site/src/styles/custom.css](site/src/styles/custom.css)
- [site/src/styles/fonts.css](site/src/styles/fonts.css)
- [site/src/util/docs-ids.ts](site/src/util/docs-ids.ts)
- [site/src/util/integration-content.ts](site/src/util/integration-content.ts)
- [site/src/util/redirect.ts](site/src/util/redirect.ts)
- [site/src/util/regex.ts](site/src/util/regex.ts)
- [site/test/catalog-collection.test.ts](site/test/catalog-collection.test.ts)
- [site/test/content-collection.test.ts](site/test/content-collection.test.ts)
- [site/test/dynamic-sidebar.test.ts](site/test/dynamic-sidebar.test.ts)
- [site/test/global-setup.ts](site/test/global-setup.ts)
- [site/test/known-routes.json](site/test/known-routes.json)
- [site/test/languages-schema.test.ts](site/test/languages-schema.test.ts)
- [strands-py/src/strands/vended_plugins/goal/__init__.py](strands-py/src/strands/vended_plugins/goal/__init__.py)
- [strands-py/src/strands/vended_plugins/goal/judge.py](strands-py/src/strands/vended_plugins/goal/judge.py)
- [strands-py/tests/strands/vended_plugins/goal/__init__.py](strands-py/tests/strands/vended_plugins/goal/__init__.py)

</details>



This page documents the architecture, organization, and authoring workflows for the Strands Agents SDK documentation site. The site is built using [Astro](https://astro.build/) with the [Starlight](https://starlight.astro.build/) documentation theme and serves as the central hub for user guides, API references, blog posts, integration catalogs, and machine-readable endpoints for both Python and TypeScript SDKs.

## Site Architecture & Layout Engine

The documentation site customizes the default Starlight theme to preserve compatibility with legacy MkDocs structures, enforce multi-product sidebar scoping, and support advanced snippet inclusions. Key middleware and plugins control the build and runtime behavior:

- **Sidebar Generation (`src/sidebar.ts`)**: Reads navigation structures from `site/src/config/navigation.yml` to construct Starlight-compatible sidebar nodes without relying on auto-discovery [site/SITE-ARCHITECTURE.md:11-16]().
- **Route Middleware (`src/route-middleware.ts`)**: Scopes sidebars at build-time so pages only display items within their respective product section, handles dynamic API sidebars for Python and TypeScript, and computes fallback pagination links [site/SITE-ARCHITECTURE.md:21-39]().
- **MkDocs Snippets Plugin (`src/plugins/remark-mkdocs-snippets.ts`)**: Processes MkDocs-style snippet references (`--8<-- "path/to/file.ts:section"`) so existing code examples remain valid without rewriting [site/SITE-ARCHITECTURE.md:41-52]().
- **Relative Link Resolution (`src/util/links.ts`, `src/components/PageLink.astro`)**: Intercepts anchor rendering to automatically resolve relative markdown links (e.g., `../tools/custom-tools.md`) to Astro slugs [site/SITE-ARCHITECTURE.md:61-72]().

### Diagram: Documentation Build & Routing Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        MDX_FILES["MDX Files site/src/content/docs/**/*.mdx"]
        NAV_YAML["Navigation Config site/src/config/navigation.yml"]
    end

    subgraph "Code Entity Space"
        SIDEBAR_TS["sidebar.ts loadSidebarFromConfig()"]
        ROUTE_MW["route-middleware.ts applyCollapse()"]
        REMARK_SNIP["remark-mkdocs-snippets.ts"]
        PAGE_LINK["PageLink.astro resolvePath()"]
    end

    subgraph "Rendered Outputs"
        ASTRO_BUILD["astro build"]
        HTML_OUT["Static HTML Output /docs/"]
    end

    NAV_YAML --> SIDEBAR_TS
    SIDEBAR_TS --> ROUTE_MW
    MDX_FILES --> REMARK_SNIP
    MDX_FILES --> PAGE_LINK
    REMARK_SNIP --> ASTRO_BUILD
    ROUTE_MW --> ASTRO_BUILD
    PAGE_LINK --> ASTRO_BUILD
    ASTRO_BUILD --> HTML_OUT
```

Sources: [site/SITE-ARCHITECTURE.md:11-83](), [site/src/pages/llms.txt.ts:144-160]()

## Content Collections & Zod Schemas

Content is structured using Astro Content Collections defined in `site/src/content.config.ts`. Schemas enforce strict type-checking and validation for documentation files, changelogs, catalog integrations, and authors.

- **`docsSchema`**: Extends Starlight's default documentation schema, incorporating custom validations such as `docsLanguagesSchema` which ensures language restrictions are explicit and prevent redundant listings [site/src/content.config.ts:1-24]().
- **`sourceLinkSchema`**: Validates repo-relative paths pointing to SDK source code (e.g., `strands-py/src/strands/agent/agent.py`), linking documentation directly to underlying implementations [site/src/content.config.ts:33-47]().
- **`changelogFrontmatterSchema`**: Governs SDK and Evals release notes, validating version tags, entry arrays (`changelogEntrySchema`), and language bindings [site/src/content.config.ts:49-95]().
- **`catalogEntrySchema`**: Controls entries in the integration catalog (`site/src/content/catalog/`), requiring maintainer tiers (`maintainedBy`), integration types, and language mappings while forbidding unauthorized external URLs [site/src/content.config.ts:112-163]().

### Diagram: Natural Language Space to Code Entity Space

```mermaid
graph LR
    subgraph "Natural Language Space"
        MDX_FRONT["MDX Frontmatter title: 'Agent'"]
        CATALOG_YAML["Catalog YAML maintainedBy: strands"]
        SOURCE_META["sourceLinks: path: agent.py"]
    end

    subgraph "Code Entity Space"
        DOCS_SCHEMA["docsSchema site/src/content.config.ts"]
        CAT_SCHEMA["catalogEntrySchema site/src/content.config.ts"]
        SRC_SCHEMA["sourceLinkSchema site/src/content.config.ts"]
    end

    MDX_FRONT --> DOCS_SCHEMA
    CATALOG_YAML --> CAT_SCHEMA
    SOURCE_META --> SRC_SCHEMA
```

Sources: [site/src/content.config.ts:1-163](), [.agents/references/mdx-authoring.md:130-155]()

## Navigation, Tags, Blog, and Integration Catalog

Site layout and metadata grouping rely on configuration files and layout wrappers:
- **`navigation.yml`**: Defines the top-level `navbar` with `basePath` arrays for active-state routing and hierarchical `sidebar` groups [site/SITE-ARCHITECTURE.md:11-28]().
- **`tags.yml`**: Supplies canonical tags that drive build-time "Related pages" blocks across documentation articles [site/src/content.config.ts:6]().
- **`BlogPostLayout.astro`**: Wraps blog content with article-specific metadata, author bylines, reading times, and Schema.org `BlogPosting` JSON-LD structured data [site/src/layouts/BlogPostLayout.astro:1-62]().
- **Catalog Collection**: Located under `site/src/content/catalog/`, these YAML files power the `/integrations` hub, auto-generating package registry links (PyPI/npm) based on defined language support [site/src/content.config.ts:97-110]().

Sources: [site/src/content.config.ts:1-163](), [site/src/layouts/BlogPostLayout.astro:1-104](), [site/SITE-ARCHITECTURE.md:11-39]()

## Redirects & Machine-Readable Endpoints (`llms.txt`)

To preserve backlink equity and support AI model ingestion, the site provides robust redirection and plain-text endpoints:
- **Redirect Engine (`site/src/util/redirect.ts`)**: Defines `STATIC_SLUG_REDIRECTS` for exact-match slug renames, campaign short-links with UTM parameters baked in, and archives [site/src/util/redirect.ts:27-118](). Build-time stubs generate static HTML files with meta-refresh tags to protect SEO and crawler accessibility [site/src/util/redirect.ts:15-25]().
- **`llms.txt` Endpoint (`site/src/pages/llms.txt.ts`)**: Dynamically extracts documentation collections, sidebar trees, API sections, blog posts, and release notes into a structured markdown document optimized for consumption by Large Language Models [site/src/pages/llms.txt.ts:55-142]().

Sources: [site/src/util/redirect.ts:1-118](), [site/src/pages/llms.txt.ts:1-160]()

## MDX Authoring Patterns & Agent Skills

Content authoring follows strict guidelines documented in [.agents/references/mdx-authoring.md](). Authors utilize specialized MDX components and snippet conventions:
- **Global Components**: `<Tabs>`, `<Tab>`, and `<Syntax>` are globally available without imports [.agents/references/mdx-authoring.md:5-33](). Use `<Syntax py=".as_tool()" ts=".asTool()" />` for inline language-specific identifiers [.agents/references/mdx-authoring.md:25-33]().
- **Snippet Inclusion**: Code examples pull from runnable source files using `--8<--` markers [.agents/references/mdx-authoring.md:46-50](). Import statements are stored in sibling `*_imports.ts` files and combined with body snippets inside a single fenced code block to ensure copy-pasteability [.agents/references/mdx-authoring.md:46-82]().
- **Callout Guidelines**: Starlight-native admonitions (`:::note`, `:::tip`, `:::caution`, `:::danger`) should be used sparingly to prevent visual fatigue [.agents/references/mdx-authoring.md:101-128]().
- **AI Agent Skills**: Specialized authoring and review skills (`docs-writer`, `docs-reviewer`, `strands-review`) guide AI coding agents in drafting content adhering to the repository voice guide and API standards [.agents/AGENTS.md:27-55]().

Sources: [.agents/references/mdx-authoring.md:1-155](), [site/SITE-ARCHITECTURE.md:41-60]()

---

# Page: API Reference Generation & Docs CI

# API Reference Generation & Docs CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/CHANGELOG-SYNC.md](.github/workflows/CHANGELOG-SYNC.md)
- [.github/workflows/changelog-sync.yml](.github/workflows/changelog-sync.yml)
- [.github/workflows/docs-ci.yml](.github/workflows/docs-ci.yml)
- [.github/workflows/docs-deploy-github-pages.yml](.github/workflows/docs-deploy-github-pages.yml)
- [.github/workflows/docs-deploy-preview.yml](.github/workflows/docs-deploy-preview.yml)
- [.github/workflows/typescript-security-audit.yml](.github/workflows/typescript-security-audit.yml)
- [.github/workflows/typescript-test-package-pack.yml](.github/workflows/typescript-test-package-pack.yml)
- [.github/workflows/typescript-ts-check.yml](.github/workflows/typescript-ts-check.yml)
- [.github/workflows/typescript-ts-test.yml](.github/workflows/typescript-ts-test.yml)
- [site/astro.config.mjs](site/astro.config.mjs)
- [site/package-lock.json](site/package-lock.json)
- [site/package.json](site/package.json)
- [site/scripts/api-generation-python.py](site/scripts/api-generation-python.py)
- [site/src/pages/blog/og/[slug].png.ts](site/src/pages/blog/og/[slug].png.ts)
- [site/src/plugins/vite-plugin-sdk-setup.ts](site/src/plugins/vite-plugin-sdk-setup.ts)
- [site/src/util/github.ts](site/src/util/github.ts)
- [site/test-snippets/package.json](site/test-snippets/package.json)
- [site/typedoc-tsconfig.json](site/typedoc-tsconfig.json)

</details>



The Strands Agents SDK documentation infrastructure automates the generation of API reference material for both Python (`pydoc-markdown`) and TypeScript (`TypeDoc`) and maintains documentation quality through a multi-stage Continuous Integration (CI) pipeline [ site/package.json:17-19 ](), [ site/scripts/api-generation-python.py:7-14 ](). This system ensures documentation remains synchronized with core codebases while delivering preview environments for pull requests [ .github/workflows/docs-deploy-preview.yml:1-108 ]().

## Documentation CI Workflow

Documentation validation executes primarily within the `Docs: CI` workflow (`.github/workflows/docs-ci.yml`) and is triggered whenever changes occur in `site/`, workflow files, or SDK source directories [ .github/workflows/docs-ci.yml:1-5 ]().

The pipeline executes the following validation stages:
1.  **Environment Setup**: Installs Node.js dependencies inside the `site` package root via `npm ci` [ .github/workflows/docs-ci.yml:22-28 ]().
2.  **Astro Build**: Compiles the Astro and Starlight documentation site via `npm run cms:build` (`site/package.json`) [ .github/workflows/docs-ci.yml:30-31 ](), [ site/package.json:6 ](). Node heap size constraints are elevated using `NODE_OPTIONS: --max-old-space-size=4096` [ .github/workflows/docs-ci.yml:34-35 ]().
3.  **Typechecking**: Validates the site's TypeScript files via `npm run typecheck` (`tsc --noEmit`) [ .github/workflows/docs-ci.yml:37-38 ](), [ site/package.json:10 ]().
4.  **SDK & Snippet Verification**: Builds the TypeScript SDK package (`strands-ts`), links types, and typechecks embedded code snippets via `npm run typecheck:snippets` [ .github/workflows/docs-ci.yml:40-48 ](), [ site/package.json:11 ]().

### Data Flow: Documentation Build & Validation

Title: "Documentation CI Pipeline"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        MDX["site/src/content/**/*.mdx"]
        SNIP["site/test-snippets/**/*.ts"]
        PY_SRC["../strands-py/src/**/*.py"]
        TS_SRC["strands-ts/src/**/*.ts"]
    end

    subgraph "Code_Entity_Space"
        CI_WF[".github/workflows/docs-ci.yml"]
        PY_GEN["site/scripts/api-generation-python.py"]
        TS_GEN["site/scripts/api-generation-typescript.ts"]
        ASTRO_CONF["site/astro.config.mjs"]
    end

    subgraph "Output_Space"
        STATIC_SITE["site/dist"]
    end

    PY_SRC --> PY_GEN
    TS_SRC --> TS_GEN
    PY_GEN --> MDX
    TS_GEN --> MDX
    CI_WF --> ASTRO_CONF
    ASTRO_CONF --> ASTRO_BUILD["Astro Static Build"]
    SNIP --> TYPECHECK_SNIP["npm run typecheck:snippets"]
    ASTRO_BUILD --> STATIC_SITE
```
Sources: [ .github/workflows/docs-ci.yml:1-52 ](), [ site/package.json:1-25 ](), [ site/astro.config.mjs:1-46 ](), [ site/scripts/api-generation-python.py:1-30 ]()

## Automated API Reference Generation

API documentation is generated automatically for both Python and TypeScript packages using dedicated build scripts registered in `site/package.json` [ site/package.json:17-19 ]().

### Python API Generation (`api-generation-python.py`)
The Python documentation script (`site/scripts/api-generation-python.py`) parses the `../strands-py/src` directory using `pydoc-markdown` [ site/scripts/api-generation-python.py:142-163 ]().
- **Loaders & Processors**: Configures a `PythonLoader` targeting the `strands` package along with `FilterProcessor`, `CrossrefProcessor`, and `SmartProcessor` [ site/scripts/api-generation-python.py:159-171 ]().
- **Source Linking**: Uses `CustomGitSourceLinker` to generate GitHub source links in the format `Defined in: [path:line](url)` [ site/scripts/api-generation-python.py:124-140 ]().
- **Target Output**: Emits per-module markdown files into `.build/api-docs/python/`, which are consumed by Astro via symlinks configured in `site/astro.config.mjs` [ site/scripts/api-generation-python.py:143-144 ](), [ site/astro.config.mjs:76-80 ]().

### TypeScript API Generation (`api-generation-typescript.ts`)
TypeScript API reference is generated via `npm run sdk:generate:ts`, executing `scripts/api-generation-typescript.ts` which wraps `typedoc` and `typedoc-plugin-markdown` [ site/package.json:18 ](), [ site/package.json:37 ](), [ site/package.json:79 ](). It processes `strands-ts` exports and outputs structured markdown into `.build/api-docs/typescript/`.

Sources: [ site/package.json:17-20 ](), [ site/scripts/api-generation-python.py:1-181 ](), [ site/astro.config.mjs:76-80 ]()

## Deploy Previews & GitHub Pages Workflows

### Docs: Deploy Preview (`docs-deploy-preview.yml`)
When pull requests modify files under `site/**` or documentation workflows, `.github/workflows/docs-deploy-preview.yml` builds and deploys an isolated preview [ .github/workflows/docs-deploy-preview.yml:1-9 ]().
1. **Authorization Check**: Validates if the pull request author possesses write, maintain, or admin privileges via `strands-agents/devtools/authorization-check` [ .github/workflows/docs-deploy-preview.yml:15-28 ]().
2. **Build CMS**: Runs `npm run cms:build` with an environment-specified `ASTRO_BASE_PATH` pointing to `/pr-cms-${{ github.event.pull_request.number }}/` [ .github/workflows/docs-deploy-preview.yml:77-80 ]().
3. **AWS S3 Deployment**: Assumes an OIDC deployment role (`STRANDS_DOCS_DEPLOY_ROLE`) and syncs `site/dist` to S3 under `pr-cms-${{ github.event.pull_request.number }}` [ .github/workflows/docs-deploy-preview.yml:82-95 ]().
4. **CloudFront Invalidation & PR Feedback**: Invalidates the CloudFront distribution cache for the PR path and uses `actions/github-script` to post custom preview links for changed `.mdx` files back to the pull request [ .github/workflows/docs-deploy-preview.yml:96-182 ]().

### GitHub Pages Deployment (`docs-deploy-github-pages.yml`)
Manual triggers execute `.github/workflows/docs-deploy-github-pages.yml`, building the site with `SITE_DOMAIN: https://strandsagents.com` and pushing compiled static assets into the `gh-pages` branch using a git worktree and `rsync` [ .github/workflows/docs-deploy-github-pages.yml:1-54 ]().

Sources: [ .github/workflows/docs-deploy-preview.yml:1-185 ](), [ .github/workflows/docs-deploy-github-pages.yml:1-54 ]()

## Changelog Synchronization & Automation

### Changelog Sync (`changelog-sync.yml`)
The `.github/workflows/changelog-sync.yml` workflow synchronizes release notes from upstream repositories into `site/src/content/changelog/` [ .github/workflows/changelog-sync.yml:1-110 ]().
- **Triggers**: Executes on `release: published`, a 2-hourly cron schedule (`17 */2 * * *`), or manual `workflow_dispatch` [ .github/workflows/changelog-sync.yml:3-17 ]().
- **Sync Script**: Runs `npm run changelog:sync` via `site/scripts/changelog/sync.ts` using a dedicated Personal Access Token (`CHANGELOG_BOT_TOKEN`) [ .github/workflows/changelog-sync.yml:88-96 ](), [ site/package.json:22 ]().
- **PR Automation**: Uses `peter-evans/create-pull-request` via the `strands-agent` bot account to open a synchronizing pull request against `strands-agents/harness-sdk` [ .github/workflows/changelog-sync.yml:105-117 ]().

### System Architecture: Docs Automation

Title: "Documentation Automation and Deployment Architecture"
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        CI_WORKFLOW[".github/workflows/docs-ci.yml"]
        PREVIEW_WORKFLOW[".github/workflows/docs-deploy-preview.yml"]
        PAGES_WORKFLOW[".github/workflows/docs-deploy-github-pages.yml"]
        CHANGELOG_SYNC_WF[".github/workflows/changelog-sync.yml"]
        SYNC_SCRIPT["site/scripts/changelog/sync.ts"]
    end

    subgraph "Cloud_Infrastructure"
        S3_BUCKET["AWS S3 Bucket"]
        CLOUDFRONT["AWS CloudFront"]
        GH_PAGES["GitHub Pages Branch"]
    end

    CI_WORKFLOW -->|Validate & Build| PREVIEW_WORKFLOW
    PREVIEW_WORKFLOW -->|AWS OIDC Sync| S3_BUCKET
    S3_BUCKET -->|Cache Invalidation| CLOUDFRONT
    PAGES_WORKFLOW -->|Rsync Worktree| GH_PAGES
    CHANGELOG_SYNC_WF -->|Executes| SYNC_SCRIPT
    SYNC_SCRIPT -->|Open PR| CHANGELOG_CONTENT["site/src/content/changelog/"]
```
Sources: [ .github/workflows/docs-ci.yml:1-48 ](), [ .github/workflows/docs-deploy-preview.yml:1-101 ](), [ .github/workflows/docs-deploy-github-pages.yml:1-54 ](), [ .github/workflows/changelog-sync.yml:1-146 ](), [ site/package.json:22 ]()

---

# Page: Examples & Deployment Guides

# Examples & Deployment Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/docs/examples/cdk/deploy_to_apprunner/package-lock.json](site/docs/examples/cdk/deploy_to_apprunner/package-lock.json)
- [site/docs/examples/cdk/deploy_to_apprunner/package.json](site/docs/examples/cdk/deploy_to_apprunner/package.json)
- [site/docs/examples/cdk/deploy_to_ec2/package-lock.json](site/docs/examples/cdk/deploy_to_ec2/package-lock.json)
- [site/docs/examples/cdk/deploy_to_ec2/package.json](site/docs/examples/cdk/deploy_to_ec2/package.json)
- [site/docs/examples/cdk/deploy_to_fargate/package-lock.json](site/docs/examples/cdk/deploy_to_fargate/package-lock.json)
- [site/docs/examples/cdk/deploy_to_fargate/package.json](site/docs/examples/cdk/deploy_to_fargate/package.json)
- [site/docs/examples/cdk/deploy_to_lambda/package-lock.json](site/docs/examples/cdk/deploy_to_lambda/package-lock.json)
- [site/docs/examples/cdk/deploy_to_lambda/package.json](site/docs/examples/cdk/deploy_to_lambda/package.json)
- [site/docs/examples/typescript/deploy_to_bedrock_agentcore/invoke.ts](site/docs/examples/typescript/deploy_to_bedrock_agentcore/invoke.ts)
- [site/scripts/api-generation-typescript.ts](site/scripts/api-generation-typescript.ts)
- [site/scripts/astro-broken-links-checker-check-links.js](site/scripts/astro-broken-links-checker-check-links.js)
- [site/test/update-docs.test.ts](site/test/update-docs.test.ts)
- [strands-py/src/strands/models/litellm.py](strands-py/src/strands/models/litellm.py)
- [strands-py/tests/strands/models/test_litellm.py](strands-py/tests/strands/models/test_litellm.py)
- [strands-py/tests_integ/models/test_model_openai.py](strands-py/tests_integ/models/test_model_openai.py)
- [strands-ts/src/vended-plugins/context-offloader/__tests__/search.test.ts](strands-ts/src/vended-plugins/context-offloader/__tests__/search.test.ts)
- [strands-ts/src/vended-plugins/context-offloader/search.ts](strands-ts/src/vended-plugins/context-offloader/search.ts)

</details>



This page details the example applications and cloud deployment recipes shipped across `site/docs/examples/` and `strands-ts/examples/`. It covers infrastructure provisioning via AWS CDK (Lambda, Fargate, App Runner, EC2), Amazon Bedrock AgentCore integration, advanced agent patterns (graph, swarm, telemetry, MCP, browser agents), and the underlying test infrastructure and IAM/OIDC security architecture.

## AWS CDK Deployment Patterns

The repository provides production-ready AWS CDK (Cloud Development Kit) deployment recipes located in `site/docs/examples/cdk/`. These define infrastructure as code using TypeScript and package agents into serverless functions, containerized web services, or virtual instances.

### Supported Deployment Targets

| Target Service | Description | Infrastructure Configuration |
| :--- | :--- | :--- |
| **App Runner** | Fully managed containerized web service hosting. | [site/docs/examples/cdk/deploy_to_apprunner/package-lock.json:1-13]() |
| **Fargate** | Serverless container compute via Amazon ECS. | [site/docs/examples/cdk/deploy_to_fargate/package-lock.json:1-13]() |
| **Lambda** | Event-driven serverless functions. | [site/docs/examples/cdk/deploy_to_lambda/package-lock.json:1-13]() |
| **EC2** | Persistent virtual machine deployment. | [site/docs/examples/cdk/deploy_to_ec2/package-lock.json:1-13]() |

### CDK Infrastructure to Code Mapping

This diagram bridges the AWS CDK infrastructure constructs to the concrete agent code execution entrypoints.

**CDK to Agent Code Entity Mapping**
```mermaid
graph LR
    subgraph "Infrastructure Space (CDK)"
        C1["aws-cdk-lib.aws_apprunner.CfnService"]
        C2["aws-cdk-lib.aws_lambda.Function"]
        C3["aws-cdk-lib.aws_ecs.FargateTaskDefinition"]
    end

    subgraph "Code Entity Space"
        E1["Agent.__call__"]
        E2["Agent.invoke_async"]
        E3["FastAPI /invocations"]
    end

    C1 -.-> E1
    C2 -.-> E2
    C3 -.-> E3
```
Sources: [site/docs/examples/cdk/deploy_to_apprunner/package-lock.json:10-12](), [site/docs/examples/cdk/deploy_to_lambda/package-lock.json:10-12](), [strands-py/tests_integ/models/test_model_openai.py:117-130]()

## Amazon Bedrock AgentCore Deployment

Amazon Bedrock AgentCore provides managed hosting and runtime capabilities for autonomous AI agents. Strands agents integrate with Bedrock AgentCore by wrapping agent execution loops in standardized HTTP endpoints or using the Python `bedrock-agentcore` SDK.

### Deployment Options & Runtime Flow

1. **SDK Integration**: Utilizes decorators like `@app.entrypoint` from the `bedrock-agentcore` package to automatically wire incoming requests to `strands.Agent` instances.
2. **Custom HTTP Wrapper**: Implements a FastAPI or HTTP server exposing mandatory endpoints: `/invocations` (POST) for executing agent turns and `/ping` (GET) for health checks.

**Strands AgentCore Runtime Architecture**
```mermaid
graph TD
    subgraph "AWS Cloud"
        A["Bedrock AgentCore Service"] -- "POST /invocations" --> B["Agent Container"]
    end

    subgraph "Agent Container (FastAPI)"
        B --> C["BedrockAgentCoreApp"]
        C --> D["@app.entrypoint"]
        D --> E["strands.Agent"]
        E --> F["Model Provider (Bedrock/Anthropic)"]
    end

    subgraph "Client Space"
        G["boto3.client('bedrock-agentcore')"] -- "invoke_agent_runtime" --> A
    end
```
Sources: [site/docs/examples/typescript/deploy_to_bedrock_agentcore/invoke.ts:1-10](), [test-infra/lib/constructs/integ-test-role.ts:96-133]()

## Example Applications & Advanced Recipes

In addition to cloud deployment templates, the repository ships diverse example applications under `site/docs/examples/` and `strands-ts/examples/`:
- **Browser Agent**: Automates browser sessions using tool-driven execution loops.
- **Graph & Swarm Orchestration**: Multi-agent collaborative workflows using graph transitions and decentralized handoffs.
- **Telemetry & MCP Examples**: Integrates OpenTelemetry tracers/meters and Model Context Protocol servers (`strands-mcp`) for distributed tool discovery.

### Example Architecture & Data Flow

**Advanced Agent and MCP Integration Flow**
```mermaid
graph TD
    subgraph "Client / TUI Space"
        A["Agent.invoke_async"] --> B["AgentLoop"]
    end

    subgraph "Tool & MCP Space"
        B --> C["ToolRegistry"]
        C --> D["McpClient / strands-mcp"]
    end

    subgraph "Observability Space"
        B --> E["Tracer / Meter"]
        E --> F["OpenTelemetry Exporter"]
    end
```
Sources: [strands-py/tests_integ/models/test_model_openai.py:123-130](), [strands-ts/src/vended-plugins/context-offloader/search.ts:118-126]()

## Test Infrastructure & IAM/OIDC Integration

The `test-infra` package defines reusable CDK constructs to provision integration test resources and secure execution roles.

### Bedrock Knowledge Base Resources
The `BedrockKnowledgeBaseTestResources` class provisions a vector search index using Amazon Titan Text Embeddings v2:
*   **S3 Data Source**: File-based knowledge ingestion.
*   **CUSTOM Data Source**: Direct API ingestion pipelines.
*   **Vector Index**: 1024-dimensional space with cosine similarity metric.

### SSH Sandbox Resources
The `SshEc2TestResources` construct deploys a `t4g.nano` EC2 instance in an isolated private subnet with VPC endpoints for AWS Systems Manager (SSM) session management, permitting secure interactive shell execution during agent integration tests.

### GitHub OIDC IAM Security
Pipelines authenticate with AWS via OpenID Connect (OIDC), assuming scoped roles without static credentials.

**OIDC Authentication Sequence**
```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant AWS as AWS (STS)
    participant Bedrock as Amazon Bedrock
    GH->>AWS: AssumeRoleWithWebIdentity (OIDC Token)
    AWS-->>GH: Temporary Credentials
    GH->>Bedrock: InvokeModelWithResponseStream
```
Sources: [test-infra/lib/constructs/integ-test-role.ts:34-64](), [test-infra/test/test-infra.test.ts:30-146]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/references/terminology.md](.agents/references/terminology.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [site/src/config/tags.yml](site/src/config/tags.yml)
- [strands-ts/package.json](strands-ts/package.json)
- [strands-ts/src/context-manager/__tests__/retrieval-tool.test.ts](strands-ts/src/context-manager/__tests__/retrieval-tool.test.ts)
- [strands-ts/src/context-manager/__tests__/stash-integration.test.ts](strands-ts/src/context-manager/__tests__/stash-integration.test.ts)
- [strands-ts/src/context-manager/__tests__/stash.test.ts](strands-ts/src/context-manager/__tests__/stash.test.ts)
- [strands-ts/src/context-manager/retrieval-tool.ts](strands-ts/src/context-manager/retrieval-tool.ts)
- [strands-ts/src/context-manager/stash.ts](strands-ts/src/context-manager/stash.ts)
- [strands-ts/src/context-manager/strategies/offload/drop.ts](strands-ts/src/context-manager/strategies/offload/drop.ts)
- [team/DECISIONS.md](team/DECISIONS.md)

</details>



This page defines key terms, jargon, abbreviations, and domain-specific concepts used within the Strands Agents SDK codebase. It provides technical definitions and code pointers for onboarding engineers.

## Agent

The core abstraction for an AI entity that can reason, use tools, and manage a conversation. Agents are designed to be flexible and extensible, supporting various model providers and interaction patterns.

*   **TypeScript:** The `Agent` class [`strands-ts/src/agent/agent.ts:126-150`]() is the primary entry point, managing conversation history, tool execution via `ToolRegistry` [`strands-ts/src/agent/agent.ts:36-36`](), and model interactions.
*   **Python:** The `Agent` class [`strands-py/src/strands/agent/agent.py:145-145`]() orchestrates the ReAct loop and handles model interactions via the `Model` abstraction [`strands-py/src/strands/agent/agent.py:64-64`].

Sources:
* [`strands-ts/src/agent/agent.ts:36-150`]()
* [`strands-py/src/strands/agent/agent.py:64-145`]()

## Agent Loop & ReAct Cycle

The core iterative loop executed by the agent to process inputs, invoke models, evaluate tool calls, and generate responses using the ReAct (Reason+Act) pattern.

*   **TypeScript:** Implemented within the execution methods of the `Agent` class [`strands-ts/src/agent/agent.ts:126-200`].
*   **Python:** Implemented in the agent event loop cycle [`strands-py/src/strands/agent/agent.py:200-280`].

Sources:
* [`strands-ts/src/agent/agent.ts:126-200`]()
* [`strands-py/src/strands/agent/agent.py:200-280`]()

## Agent-to-Agent (A2A) Protocol

A communication protocol enabling agents to interact with each other as services, allowing complex multi-agent architectures where agents expose capabilities and consume services.

*   **TypeScript:** Exports A2A utilities, including Express server bindings [`strands-ts/src/index.ts:83-90`].
*   **Dependency:** Powered by the `@a2a-js/sdk` package [`package-lock.json:21-30`].

Sources:
* [`strands-ts/src/index.ts:83-90`]()
* [`package-lock.json:21-30`]()

## Checkpoint

An experimental system for pausing and resuming agent execution at specific boundaries (e.g., after model calls or tool execution).

*   **TypeScript:** Managed via the `Checkpoint` class [`strands-ts/src/agent/agent.ts:112-112`]() and `CheckpointError` [`strands-ts/src/agent/agent.ts:107-107`].
*   **Python:** Integrated into the execution loop for fine-grained pausing and resumption.

Sources:
* [`strands-ts/src/agent/agent.ts:107-112`]()

## Conversation Manager

A component responsible for managing conversation history, enforcing context window limits, and handling token budgeting through strategies like sliding windows or summarization.

*   **TypeScript:** Base class `ConversationManager` [`strands-ts/src/agent/agent.ts:48-48`]() extended by `SlidingWindowConversationManager` [`strands-ts/src/agent/agent.ts:45-45`], `SummarizingConversationManager` [`strands-ts/src/agent/agent.ts:46-46`], and `NullConversationManager` [`strands-ts/src/agent/agent.ts:47-47`].
*   **Python:** Implements comparable conversation pruning and summarization strategies.

Sources:
* [`strands-ts/src/agent/agent.ts:45-48`]()

## Effort

A configuration parameter that adjusts the agent's reasoning depth or model computation budget during harness assembly and prompt construction.

Sources:
* [`README.md:39-45`]()

## Harness

A batteries-included factory pattern (`create_harness` / `createHarness`) that assembles a fully configured agent with optimized defaults for models, tools, memory, sessions, and context management.

*   **Python:** Assembled via `create_harness` [`README.md:75-77`].
*   **TypeScript:** Assembled via `createHarness` [`README.md:88-90`].

Sources:
* [`README.md:75-90`]()

## HookableEvent / TypedEvent

Base classes for events intercepted and modified by hooks within the agent lifecycle, supporting custom logic injection at execution points.

*   **TypeScript:** `HookableEvent` [`strands-ts/src/hooks/events.ts:80-80`]() serves as base for events like `BeforeInvocationEvent` [`strands-ts/src/hooks/events.ts:77-77`]() and `AfterToolCallEvent` [`strands-ts/src/hooks/events.ts:75-75`].
*   **Python:** Uses equivalent typed event hierarchies for plugin dispatch and telemetry.

Sources:
* [`strands-ts/src/hooks/events.ts:75-80`]()

## Intervention System & Actions

A policy enforcement and human oversight framework that can intercept agent actions. Intervention handlers evaluate executions and return specific **Intervention Actions**: `proceed`, `deny`, `guide`, `confirm`, or `transform`.

*   **TypeScript:** Managed by `InterventionHandler` [`strands-ts/src/agent/agent.ts:41-41`]() and `InterventionRegistry` [`strands-ts/src/agent/agent.ts:42-42`], with vended implementations like `hitl` [`strands-ts/src/index.ts:123-126`]() and `steering` [`strands-ts/src/index.ts:127-130`].
*   **Python:** Registers interceptors across tool calls and model responses.

Sources:
* [`strands-ts/src/agent/agent.ts:41-42`]()
* [`strands-ts/src/index.ts:123-130`]()

## InvocationState

Ephemeral, per-invocation state threaded through hooks and tools, shared by reference for a single `invoke()` or turn execution.

*   **TypeScript:** Defined in agent types [`strands-ts/src/types/agent.ts:4-4`]() and passed through invocation flows [`strands-ts/src/agent/agent.ts:6-6`].
*   **Python:** Maintained in execution contexts during agent turns.

Sources:
* [`strands-ts/src/types/agent.ts:4-4`]()
* [`strands-ts/src/agent/agent.ts:6-6`]()

## MCP (Model Context Protocol) & MRTR

A standard protocol for agents to discover and interact with external tools and services. **MRTR** (MCP Router) refers to a vended tool that fans out tool discovery and execution requests across multiple registered MCP servers.

*   **TypeScript:** `McpClient` [`strands-ts/src/agent/agent.ts:27-27`]() connects to MCP servers to ingest tools into the agent's `ToolList` [`strands-ts/src/agent/agent.ts:134-134`].
*   **Python:** Supported via `MCPClient` [`strands-py/src/strands/tools/mcp/mcp_client.py:1-1`].

### MCP Client Connection State

```mermaid
stateDiagram
    direction LR
    [*] --> Disconnected : "Initial state"
    Disconnected --> Connecting : "connect() called"
    Connecting --> Connected : "Connection successful"
    Connecting --> Failed : "Connection failed"
    Connected --> Disconnected : "disconnect() called or connection lost"
    Failed --> Disconnected : "reset() called"
    Connected --> RefreshingTools : "Tools changed notification"
    RefreshingTools --> Connected : "Tools refreshed"
    RefreshingTools --> Failed : "Tool refresh failed"
```

Sources:
* [`strands-ts/src/agent/agent.ts:27-134`]()
* [`strands-py/src/strands/tools/mcp/mcp_client.py:1-1`]()

## Model

An abstraction representing a large language model (LLM) across multiple provider backends.

*   **TypeScript:** `Model` base class [`strands-ts/src/models/model.ts:32-32`]() implemented by `BedrockModel` [`strands-ts/src/models/bedrock.ts:11-11`], `AnthropicModel` [`strands-ts/src/models/anthropic.ts:1-1`], and `GoogleModel` [`strands-ts/src/models/google/model.ts:1-1`].
*   **Python:** `Model` base class [`strands-py/src/strands/models/model.py:37-37`]() implemented by `BedrockModel` [`strands-py/src/strands/models/bedrock.py:87-87`]() and `AnthropicModel` [`strands-py/src/strands/models/anthropic.py:1-1`].

Sources:
* [`strands-ts/src/models/model.ts:32-32`]()
* [`strands-py/src/strands/models/model.py:37-37`]()

## Sandbox

An isolated execution environment used by containerized or sandboxed tools like `bash` or `file-editor`.

*   **TypeScript:** Provides `DockerSandbox` [`strands-ts/src/index.ts:151-154`]() and `SshSandbox` [`strands-ts/src/index.ts:155-158`].
*   **Python:** Implements equivalent container and remote execution sandboxing for code safety.

Sources:
* [`strands-ts/src/index.ts:151-158`]()

## Session Manager & Snapshot

A **Session Manager** persists and restores an agent's state across invocations using storage backends like S3 storage [`strands-ts/src/index.ts:91-94`]. A **Snapshot** is the serialized representation of this complete state at a given timestamp (`SNAPSHOT_SCHEMA_VERSION` [`strands-ts/src/index.ts:23-23`], `Snapshot` type [`strands-ts/src/index.ts:24-24`]).

Sources:
* [`strands-ts/src/index.ts:23-94`]()

## Stash

L1 durable storage for content offloaded from the context window by the context manager, allowing agents to retrieve original payloads on demand via retrieval tools.

*   **TypeScript:** Implemented via the `Stash` class [`strands-ts/src/context-manager/stash.ts:41-41`].

### Stash Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        "AgentContext"["Agent Context Window"]
        "ContextManager"["Context Manager Offloader"]
        "RetrievalTool"["Retrieval Tool Search"]
    end

    subgraph "Code Entity Space"
        "StashClass"["strands-ts/src/context-manager/stash.ts::Stash"]
        "StorageBackend"["strands-ts/src/storage/storage.ts::Storage"]
    end

    "AgentContext" -->|"Offloads block"| "ContextManager"
    "ContextManager" -->|"Calls store()"| "StashClass"
    "StashClass" -->|"Persists bytes"| "StorageBackend"
    "RetrievalTool" -->|"Calls retrieve()"| "StashClass"
```

Sources:
* [`strands-ts/src/context-manager/stash.ts:41-41`]()

## Tool, Vended Tools & Vended Plugins

A **Tool** is an executable function capability [`strands-ts/src/tools/tool.ts:28-28`](). **Vended Tools** and **Vended Plugins** are pre-built, production-ready components bundled with the SDKs (e.g., `notebook`, `file-editor`, `bash`, `skills`, `goal`, `context-offloader`).

Sources:
* [`strands-ts/src/tools/tool.ts:28-28`]()
* [`strands-ts/package.json:59-138`]()

## Architectural Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        "AgentLoop"["Agent Execution Loop"]
        "ModelInference"["Model Provider Call"]
        "ContextOffload"["Context Offload & Stash"]
    end

    subgraph "Code Entity Space"
        "AgentImpl"["strands-ts/src/agent/agent.ts::Agent"]
        "ModelImpl"["strands-ts/src/models/model.ts::Model"]
        "StashImpl"["strands-ts/src/context-manager/stash.ts::Stash"]
    end

    "AgentLoop" --> "AgentImpl"
    "ModelInference" --> "ModelImpl"
    "ContextOffload" --> "StashImpl"
```

Sources:
* [`strands-ts/src/agent/agent.ts:126-150`]()
* [`strands-ts/src/models/model.ts:32-32`]()
* [`strands-ts/src/context-manager/stash.ts:41-41`]()
<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/composio · page 1 Overview · fetched 2026-11-19 -->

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


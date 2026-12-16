<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 1 Overview · fetched 2026-11-13 -->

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


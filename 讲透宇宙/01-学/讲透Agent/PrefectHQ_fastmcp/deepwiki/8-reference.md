<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/fastmcp · page 8 Reference · fetched 2026-11-13 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/docs/SKILL.md](.agents/skills/docs/SKILL.md)
- [.agents/skills/release/SKILL.md](.agents/skills/release/SKILL.md)
- [AGENTS.md](AGENTS.md)
- [docs/development/releases.mdx](docs/development/releases.mdx)
- [docs/docs.json](docs/docs.json)

</details>



This page provides technical reference material for the FastMCP project, including project metadata, core code entities, development workflow, and repository automation. FastMCP is a comprehensive Python framework (Python ≥3.10) for building Model Context Protocol (MCP) servers and clients [AGENTS.md:5-5]().

As a parent page, this section introduces high-level reference areas. For detailed information, see the child pages:
- **Project Structure**: Repository layout, key modules, and package organization [Project Structure](#8.1).
- **Dependencies and Import Performance**: Core dependencies, optional dependencies, and slim package boundaries [Dependencies and Import Performance](#8.2).
- **CI/CD and Automation**: GitHub Actions workflows, composite actions, and release processes [CI/CD and Automation](#8.3).
- **Contributing and Agent Skills**: Developer workflow guidelines, `.agents` and `.claude` skills, and test conventions [Contributing and Agent Skills](#8.4).
- **Changelog and Version History**: Tracking changes across FastMCP versions and protocol era transitions [Changelog and Version History](#8.5).
- **Agentic Maintenance Automation**: Overview of the agentic triage stack and maintenance workflows [Agentic Maintenance Automation](#8.6).

Sources: [AGENTS.md:1-42](), [docs/docs.json:1-100]()

## Project Metadata

FastMCP is maintained by Prefect and serves as a standard framework for the MCP ecosystem. It is distributed via a workspace containing specialized packages to optimize for different use cases [pyproject.toml:72-73]().

| Attribute | Value |
|-----------|-------|
| Package Name | `fastmcp` [pyproject.toml:2-2]() |
| Python Version | `>=3.10` [AGENTS.md:5-5]() |
| Primary Documentation | `gofastmcp.com` [.agents/skills/docs/SKILL.md:3-3]() |
| Repository | `https://github.com/PrefectHQ/fastmcp` [docs/development/releases.mdx:31-31]() |
| License | `Apache-2.0` [pyproject.toml:8-8]() |

Sources: [AGENTS.md:1-5](), [pyproject.toml:2-73](), [.agents/skills/docs/SKILL.md:1-10]()

## Core MCP Objects and Relationships

The following diagram illustrates how primary server classes manage various MCP component types and their shared identity logic. FastMCP components utilize a shared base class to ensure consistent identity via the `.key` property [AGENTS.md:88-88]().

### Component Identity and Hierarchy

```mermaid
graph TD
    subgraph "MCP Components (FastMCPComponent)"
        Tool["Tool<br/>fastmcp_slim/fastmcp/tools/"]
        Resource["Resource<br/>fastmcp_slim/fastmcp/resources/"]
        ResTemplate["Resource Template<br/>fastmcp_slim/fastmcp/resources/"]
        Prompt["Prompt<br/>fastmcp_slim/fastmcp/prompts/"]
    end

    FastMCP["class FastMCP<br/>fastmcp_slim/fastmcp/server/server.py"] -- "Registers" --> Tool
    FastMCP -- "Registers" --> Resource
    FastMCP -- "Registers" --> ResTemplate
    FastMCP -- "Registers" --> Prompt

    Base["FastMCPComponent<br/>fastmcp_slim/fastmcp/utilities/components.py"] -- "Defines .key identity" --> Tool
    Base -- "Defines .key identity" --> Resource
    Base -- "Defines .key identity" --> Prompt
```

Sources: [AGENTS.md:83-89]()

## Development Workflow

FastMCP utilizes `uv` for dependency management and `prek` for static analysis and linting [AGENTS.md:12-33](). For complete contribution guides, see [Contributing and Agent Skills](#8.4).

### Required Commands

| Phase | Command | Purpose |
|-------|---------|---------|
| **Install** | `uv sync` | Synchronize dependencies and virtual environment [AGENTS.md:12-12]() |
| **Test** | `uv run pytest tests/...` | Run relevant tests with selective execution [AGENTS.md:18-20]() |
| **Static Analysis** | `uv run prek run --all-files` | Execute static analysis checks including Ruff, Prettier, Ty, and Gitleaks [AGENTS.md:35-39]() |

### Code Entity Space Mapping

The following diagram bridges natural language system concepts to their concrete code entities in the repository:

### System to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        Srv["MCP Server"]
        Cli["Client SDK"]
        Docs["Documentation Site"]
        StaticAnalysis["Static Analysis Hooks"]
        Tests["Test Suite"]
    end

    subgraph "Code Entity Space"
        FastMCP_Cls["class FastMCP<br/>fastmcp_slim/fastmcp/server/server.py"]
        Client_Dir["fastmcp_slim/fastmcp/client/"]
        Docs_Dir["docs/"]
        Prek_Tool["Workspace Configuration<br/>pyproject.toml"]
        Pytest_Tool["Pytest Configuration<br/>pyproject.toml"]
    end

    Srv --- FastMCP_Cls
    Cli --- Client_Dir
    Docs --- Docs_Dir
    StaticAnalysis --- Prek_Tool
    Tests --- Pytest_Tool
```

Sources: [AGENTS.md:12-42](), [pyproject.toml:72-73]()

## Repository Organization

The codebase is organized into functional modules that separate server, client, and shared utility logic across workspace packages [AGENTS.md:45-62](). For detailed package layouts, see [Project Structure](#8.1).

| Path | Purpose |
|------|---------|
| `fastmcp_slim/fastmcp/` | Core library source code, including server, client, tools, resources, prompts, and CLI [AGENTS.md:49-59]() |
| `fastmcp_remote/` | Standalone package for bridging STDIO-only MCP hosts to remote HTTP/SSE servers [AGENTS.md:45-48]() |
| `fastmcp_tasks/` | Background task execution for FastMCP servers via protocol extensions [AGENTS.md:45-48]() |
| `tests/` | Pytest suite for unit, integration, and conformance tests [AGENTS.md:60-60]() |
| `docs/` | Mintlify documentation source files [AGENTS.md:61-61]() |

Sources: [AGENTS.md:45-62]()

## CI/CD and Automation

FastMCP employs GitHub Actions automation, release skills, and agentic workflows to maintain code quality and publication consistency. For full details on workflows and release procedures, see [CI/CD and Automation](#8.3) and [Agentic Maintenance Automation](#8.6).

*   **Release Management**: Governed by `.agents/skills/release/SKILL.md`, coordinating changelog entries, version tagging, and package/documentation publishing [/.agents/skills/release/SKILL.md:1-20]().
*   **Documentation Pipeline**: Mintlify builds documentation from `docs/` on the `published-docs` branch [.agents/skills/docs/SKILL.md:8-8]().
*   **Issue/PR Templates**: Standardized templates guide bug reports and enhancement requests.

Sources: [.agents/skills/docs/SKILL.md:1-20](), [.agents/skills/release/SKILL.md:1-20](), [docs/development/releases.mdx:33-52]()

---


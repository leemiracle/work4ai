<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · page 3 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [agent-skill/Scrapling-Skill/SKILL.md](agent-skill/Scrapling-Skill/SKILL.md)
- [agent-skill/Scrapling-Skill/examples/README.md](agent-skill/Scrapling-Skill/examples/README.md)
- [pyproject.toml](pyproject.toml)
- [scrapling/__init__.py](scrapling/__init__.py)
- [scrapling/cli.py](scrapling/cli.py)
- [scrapling/core/shell.py](scrapling/core/shell.py)
- [server.json](server.json)
- [setup.cfg](setup.cfg)
- [tests/cli/test_cli.py](tests/cli/test_cli.py)
- [tests/fetchers/test_impersonate_list.py](tests/fetchers/test_impersonate_list.py)
- [tests/fetchers/test_response_markdown.py](tests/fetchers/test_response_markdown.py)

</details>



This page provides an overview of Scrapling's user interfaces: the Python API, command-line interface (CLI), interactive shell, Model Context Protocol (MCP) server for AI agents, and agent/RAG workflows. These interfaces offer multiple access patterns to the underlying fetching and parsing engines, supporting everything from quick terminal operations to programmatic pipelines, interactive debugging, and AI-driven automation.

For detailed information about each interface, refer to the corresponding child pages:
- Python API implementation details: see [Python API](#3.1)
- CLI command specifications: see [Command Line Interface (CLI)](#3.2)
- Interactive shell features: see [Interactive Shell](#3.3)
- AI server tools and integration: see [AI Integration (MCP Server)](#3.4)
- Agent skills and RAG workflows: see [Agent Skill and RAG Workflows](#3.5)

---

## Architecture Overview

Scrapling’s interfaces share a unified core engine layer consisting of static fetchers, stealthy browser automations, and a robust parsing system. The entry points are exposed via project scripts configured in `pyproject.toml` [pyproject.toml:111-114]() and lazy-loading modules (`scrapling/__init__.py`).

### Interface Layer Architecture

```mermaid
graph TB
    subgraph "User_Interface_Layer"
        CLI["CLI Commands<br/>scrapling.cli:main"]
        Shell["Interactive Shell<br/>scrapling.core.shell:CustomShell"]
        MCP["MCP Server<br/>scrapling.cli:mcp"]
    end
    
    subgraph "Core_Parsing_and_Conversion"
        Parser["Selector / Selectors<br/>scrapling.parser"]
        Convertor["Convertor<br/>scrapling.core.shell:Convertor"]
    end
    
    subgraph "Core_Fetching_Subsystem"
        Fetcher["Fetcher / AsyncFetcher<br/>scrapling.fetchers"]
        StealthyFetcher["StealthyFetcher / AsyncStealthySession<br/>scrapling.fetchers"]
    end
    
    CLI --> Fetcher
    CLI --> StealthyFetcher
    CLI --> Convertor
    
    Shell --> Fetcher
    Shell --> StealthyFetcher
    Shell --> CurlParser["CurlParser<br/>scrapling.core.shell:CurlParser"]
    
    MCP --> Fetcher
    MCP --> StealthyFetcher
    
    Fetcher --> Parser
    StealthyFetcher --> Parser
    Convertor --> Parser
```

Sources: [pyproject.toml:111-114](), [scrapling/cli.py:110-189](), [scrapling/core/shell.py:140-174]()

### Natural Language to Code Entity Space Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_CLI["Command Line Operations"]
        NL_MCP["AI Agent Protocol"]
        NL_Shell["Interactive Debugging"]
        NL_API["Programmatic Imports"]
    end

    subgraph "Code_Entity_Space"
        CE_CLI["scrapling.cli:main<br/>pyproject.toml:112"]
        CE_MCP["scrapling.cli:mcp<br/>pyproject.toml:113"]
        CE_Shell["scrapling.core.shell:CustomShell<br/>scrapling/core/shell.py"]
        CE_API["scrapling.__init__<br/>scrapling/__init__.py:14-22"]
    end

    NL_CLI --> CE_CLI
    NL_MCP --> CE_MCP
    NL_Shell --> CE_Shell
    NL_API --> CE_API
```

Sources: [pyproject.toml:111-114](), [scrapling/__init__.py:14-22](), [scrapling/cli.py:110-189](), [scrapling/core/shell.py:140-174]()

---

## 3.1. Python API

The Python API serves as the primary programmatic interface for building custom scrapers, asynchronous crawling loops, and data extraction scripts. It exposes core classes like `Fetcher`, `AsyncFetcher`, `StealthyFetcher`, and `Selector` directly through clean import paths backed by a lazy import mechanism (`scrapling/__init__.py`).

For full details on importing patterns, lazy loading mechanisms, and advanced usage, see [Python API](#3.1).

Sources: [scrapling/__init__.py:13-33]()

---

## 3.2. Command Line Interface (CLI)

The CLI, built on Click (`scrapling/cli.py`), enables rapid data extraction and environment configuration directly from the terminal. It provides subcommands under `scrapling extract` (`get`, `post`, `put`, `delete`, `fetch`) and supports options for output formatting (`.html`, `.md`, `.txt`) and AI-targeted sanitization (`--ai-targeted`) [scrapling/cli.py:42-62](). Additionally, `scrapling install` automates browser binary installation and dependency checks [scrapling/cli.py:110-144]().

For detailed command references, see [Command Line Interface (CLI)](#3.2).

Sources: [scrapling/cli.py:42-144]()

---

## 3.3. Interactive Shell

The interactive shell (`scrapling shell`) provides an IPython-based debugging and prototyping environment (`scrapling/core/shell.py`). It features convenience variables (`page`, `pages`), curl command conversion utilities (`CurlParser`), and rapid DOM inspection functions [scrapling/core/shell.py:140-174]().

For detailed shortcut descriptions and shell workflows, see [Interactive Shell](#3.3).

Sources: [scrapling/core/shell.py:140-174]()

---

## 3.4. AI Integration (MCP Server)

Scrapling includes a built-in Model Context Protocol (MCP) server (`scrapling-mcp`) defined via `scrapling.cli:mcp` [pyproject.toml:113](). It is designed to expose scraping and browser automation tools to AI agents like Claude Desktop or Cursor [scrapling/cli.py:145-189](). It supports secure transport options, authentication tokens (`--auth-token`), host restrictions, and prompt-injection scrubbing.

For setup instructions and tool definitions, see [AI Integration (MCP Server)](#3.4).

Sources: [pyproject.toml:113](), [scrapling/cli.py:145-189](), [tests/cli/test_cli.py:50-101]()

---

## 3.5. Agent Skill and RAG Workflows

Scrapling supports specialized integration bundles for LLM agent frameworks (such as `Scrapling-Skill`) and Retrieval-Augmented Generation (RAG) pipelines. Features include native Markdown conversion (`Response.markdown()`) with automatic prompt-injection sanitization and specialized spiders like `SiteToMarkdownSpider` optimized for LLM ingestion.

For implementation guidelines and examples, see [Agent Skill and RAG Workflows](#3.5).

Sources: [agent-skill/Scrapling-Skill/SKILL.md:1-38](), [tests/fetchers/test_response_markdown.py:64-108]()

---


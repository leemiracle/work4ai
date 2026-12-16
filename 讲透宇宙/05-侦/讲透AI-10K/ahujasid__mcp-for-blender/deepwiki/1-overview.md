<!-- source: DeepWiki mcp.deepwiki.com · repo ahujasid/mcp-for-blender · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [pyproject.toml](pyproject.toml)
- [src/blender_mcp/__init__.py](src/blender_mcp/__init__.py)

</details>



## Purpose and Scope
`mcp-for-blender` (formerly known as `blender-mcp`) is an open-source integration that bridges Large Language Model (LLM) clients to Blender through the Model Context Protocol (MCP) [README.md:1-12](). It enables prompt-assisted 3D modeling, scene manipulation, material creation, and visual verification by translating natural language instructions into executable Blender operations [README.md:10-12](), [pyproject.toml:1-5]().

This parent overview page introduces the high-level architecture, repository layout, and core components of the system. For installation guides, CLI commands, and environment setups, see [Getting Started & Installation](#1.1). For specific configurations for Claude, Cursor, VS Code, and other LLM clients, see [Client Integrations](#1.2).

Sources: [README.md:1-12](), [pyproject.toml:1-5]()

---

## High-Level Architecture

The system operates across a multi-tier communication pipeline. LLM clients communicate with the Python-based MCP server (`src/blender_mcp/server.py`) using the Model Context Protocol. The server translates these requests and communicates via a TCP socket connection to the bundled Blender addon (`src/blender_mcp/bundled/addon.py`), which executes commands inside Blender's internal Python runtime (`bpy`) [README.md:180-180](), [src/blender_mcp/__init__.py:1-17]().

### System Architecture & Code Entity Mapping

```mermaid
graph TD
    UserPrompt["Natural Language Prompt"] --> LLMClient["LLM Client"]
    LLMClient -->|MCP Protocol| ServerMain["src/blender_mcp/server.py (main)"]
    ServerMain -->|TCP Socket Connection| AddonCore["src/blender_mcp/bundled/addon.py (AddonCore)"]
    AddonCore -->|bpy API Execution| BlenderRuntime["Blender Runtime (bpy)"]
```

Sources: [README.md:180-180](), [src/blender_mcp/__init__.py:1-17]()

---

## Repository Layout and Component Structure

The package is organized using a standard Python `src/` layout defined in `pyproject.toml`. Core server logic, bundled assets, documentation guides, and frontend web applications are packaged together for distribution [pyproject.toml:1-39]().

### Repository Component Layout

```mermaid
graph TD
    Root["mcp-for-blender Root"] --> PyProject["pyproject.toml"]
    Root --> SrcDir["src/blender_mcp/"]
    SrcDir --> ServerPy["server.py"]
    SrcDir --> InitPy["__init__.py"]
    SrcDir --> AddonPy["bundled/addon.py"]
    SrcDir --> AppsDir["apps/*.html"]
    SrcDir --> GuidesDir["guides/*.md"]
```

Key file roles within the codebase include:
- `pyproject.toml`: Defines package metadata, dependencies (`mcp`, `httpx`), and console script entry points [pyproject.toml:1-39]().
- `src/blender_mcp/server.py`: Houses the FastMCP server instance, protocol handlers, tool definitions, and safe-mode validation logic [src/blender_mcp/__init__.py:1-17]().
- `src/blender_mcp/bundled/addon.py`: Implements the in-Blender socket server, command queue, operator registry, and UI panels [pyproject.toml:34-36]().
- `src/blender_mcp/guides/`: Contains Markdown-based instruction sets injected into the LLM context [pyproject.toml:34-36]().
- `src/blender_mcp/apps/`: Houses HTML/JS user interface surfaces like the viewport app [pyproject.toml:34-36]().

Sources: [pyproject.toml:1-39](), [src/blender_mcp/__init__.py:1-17]()

---

## Child Pages

For further technical details, explore the child pages:
- [Getting Started & Installation](#1.1) — Covers `uvx` installation, the setup CLI, addon installation scripts (`install.sh`/`install.ps1`), Docker execution, and client configuration files [README.md:34-144]().
- [Client Integrations](#1.2) — Covers direct client configurations for Claude Desktop, Claude Code, Cursor, VS Code, and Codex, along with custom connection arguments (`--host`, `--port`) [README.md:93-131]().

Sources: [README.md:34-144]()

---


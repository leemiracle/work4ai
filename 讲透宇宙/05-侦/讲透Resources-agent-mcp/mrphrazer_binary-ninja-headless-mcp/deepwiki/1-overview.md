<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/binary-ninja-headless-mcp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binary_ninja_headless_mcp.py](binary_ninja_headless_mcp.py)
- [binary_ninja_headless_mcp/__init__.py](binary_ninja_headless_mcp/__init__.py)

</details>



## Purpose and Scope

`binary-ninja-headless-mcp` is a headless Model Context Protocol (MCP) server that exposes deep [Binary Ninja](https://binary.ninja/) reverse-engineering capabilities to AI agents via JSON-RPC, alongside a comprehensive command-line client (`binja_cli`) [README.md:1-3, README.md:21](). It is designed for containerized or sandboxed environments where an AI agent requires programmatic control over binary analysis, disassembly, intermediate language (IL) lifting, patching, typing, and cross-reference queries without a graphical user interface [README.md:5, README.md:11]().

For core package components and initialization routines, see `binary_ninja_headless_mcp/__init__.py:1-12` and `binary_ninja_headless_mcp.py:1-10`.

Sources: [README.md:1-25](), [binary_ninja_headless_mcp/__init__.py:1-11]()

---

## Architecture Map

The system bridges external AI agents and command-line operators to Binary Ninja's core analysis engine through a structured MCP JSON-RPC protocol layer and a stateful backend bridge.

```mermaid
graph TD
    subgraph "Client Space"
        Agent[""AI Agent / MCP Client""]
        CLI[""binja_cli (binary_ninja_headless_mcp.cli)""]
    end

    subgraph "Transport & Protocol Layer"
        Stdio[""Stdio Transport (serve_stdio)""]
        Tcp[""TCP Transport (serve_tcp)""]
        Server[""SimpleMcpServer (binary_ninja_headless_mcp.server)""]
    end

    subgraph "Backend Bridge Layer"
        Backend[""BinjaBackend (binary_ninja_headless_mcp.backend)""]
        FakeBackend[""Fake Backend (binary_ninja_headless_mcp.fake_binja)""]
    end

    subgraph "Analysis Engine"
        BinjaAPI[""Binary Ninja Python API (binaryninja)""]
    end

    Agent -->|JSON-RPC via Stdio/TCP| Stdio
    Agent -->|JSON-RPC via Stdio/TCP| Tcp
    CLI -->|MCP Wire Protocol| Stdio
    CLI -->|MCP Wire Protocol| Tcp
    Stdio --> Server
    Tcp --> Server
    Server -->|Tool Dispatch| Backend
    Backend -->|Native API Calls| BinjaAPI
    Backend -.->|"--fake-backend mode"| FakeBackend
```
*Figure 1: High-level architecture map of the binary-ninja-headless-mcp stack.*

Sources: [README.md:16-25](), [binary_ninja_headless_mcp/__init__.py:1-11]()

---

## Child Pages and Sub-Topics

This repository is organized into distinct functional layers, detailed in the following child pages:

- [Getting Started and Configuration](#1.1) — Installation via `pyproject.toml`, entry points (`binary_ninja_headless_mcp`, `binja_cli`), transport configurations (`stdio` vs `tcp`), `--fake-backend` mode execution, environment variables, and sample fixtures like `samples/ls`.
- [Repository Layout and Docs](#1.2) — Package structure tour, test suites, fixtures, core documentation files (`README.md`, `BINJA_CLI.md`, `CLI_VERIFICATION.md`), license configuration, and `.gitignore` rules.

Sources: [README.md:26-45](), [README.md:170-177]()

---


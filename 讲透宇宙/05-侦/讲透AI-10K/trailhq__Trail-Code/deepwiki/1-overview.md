<!-- source: DeepWiki mcp.deepwiki.com · repo trailhq/Trail-Code · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/ai/providers.ts](src/ai/providers.ts)
- [src/cli.ts](src/cli.ts)
- [src/engine.ts](src/engine.ts)
- [src/index.ts](src/index.ts)

</details>



Trail-Code (historically known as `graft`) is a local context-graph engine and command-line interface designed to accelerate coding agents (such as Claude Code, Cursor, and Codex) by maintaining a structured, regenerable wiring graph and local markdown context cache [README.md:1-8](). Operating locally with zero required daemons, it bridges the gap between natural language agent prompts and precise codebase structures using deterministic tree-sitter extraction and lexical-structural ranking.

The core engine is orchestrated programmatically via the `Graft` class defined in `src/engine.ts` [src/engine.ts:56-162](), while command-line operations are routed through `src/cli.ts` [src/cli.ts:1-15](). The system requires no external database, persisting its state directly into local directories like `.context/` or `graft/` as linked markdown files and JSON sidecars (`graph.json`, `ask-index.json`).

Title: Natural Language Query to Code Entity Space Mapping
```mermaid
graph TD
    NL["Natural Language Space: \"Where are graph edges resolved?\""] --> CLI["CLI Entrypoint: src/cli.ts"]
    CLI --> Engine["Engine Coordinator: Graft.ask() in src/engine.ts"]
    Engine --> QueryRouter["Retrieval Layer: src/ask/ask.ts"]
    QueryRouter --> CodeSpace["Code Entity Space: resolveEdges() in src/graph/resolve.ts"]
```
Sources: `[src/cli.ts:3-10](), [src/engine.ts:107-119]()`

Title: High-Level Engine Architecture
```mermaid
graph TD
    CLI["CLI Interface: src/cli.ts"] --> Engine["Engine Class: src/engine.ts"]
    Engine --> FS["File System Ingestion: src/ingest/fs.ts"]
    Engine --> Graph["Graph Build Pipeline: src/graph/build.ts"]
    Engine --> Ask["Query & Retrieval: src/ask/ask.ts"]
    Graph --> Tiers["Tree-Sitter Extraction Tiers"]
```
Sources: `[src/cli.ts:11-30](), [src/engine.ts:56-102]()`

---

## 1.1 Getting Started and Installation

Trail-Code can be installed globally via npm or integrated directly into local development workflows [README.md:108-113](). The package exposes binary entrypoints for CLI execution [package.json:36-38](), configures build and test scripts [package.json:45-53](), and handles environment configuration through templates [.env.example:1-67]().

For detailed instructions on installation, binary execution paths (`src/bin/graft.ts`, `src/bin/trail.ts`), postinstall hooks, and environment variable setup (`.env.example`), see [Getting Started and Installation](#1.1).

Sources: `[package.json:36-53](), [.env.example:1-67]()`

---

## 1.2 CLI Command Reference

The command-line interface acts as the primary driver for building graphs, querying code structures, managing agent hooks, and executing workspace operations. Every command is registered and dispatched via `src/cli.ts` [src/cli.ts:1-15](), incorporating pre-action upkeep checks [upkeep.ts:110-111](), global options, legacy argument normalization [src/legacy-args.js](), and an interactive command picker [cli-picker.ts]().

For a complete reference of every subcommand (`build`, `ask`, `skeleton`, `callers`, `blast`, `grep`, `map`, `init`, `mcp`, `viz`, `note`, `learn`, `team`, `check`, `push`, `pull`, `watch`, `workspace`), global options, and interactive menus, see [CLI Command Reference](#1.2).

Sources: `[src/cli.ts:1-15](), [src/ai/providers.ts:7-39]()`

---


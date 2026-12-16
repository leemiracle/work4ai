<!-- source: DeepWiki mcp.deepwiki.com · repo Yeachan-Heo/oh-my-codex · page 6 MCP Servers · fetched 2026-11-19 -->

# MCP Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/__tests__/cleanup.test.ts](src/cli/__tests__/cleanup.test.ts)
- [src/cli/cleanup.ts](src/cli/cleanup.ts)
- [src/mcp/__tests__/bootstrap.test.ts](src/mcp/__tests__/bootstrap.test.ts)
- [src/mcp/__tests__/code-intel-server.test.ts](src/mcp/__tests__/code-intel-server.test.ts)
- [src/mcp/__tests__/memory-server.test.ts](src/mcp/__tests__/memory-server.test.ts)
- [src/mcp/__tests__/server-lifecycle.test.ts](src/mcp/__tests__/server-lifecycle.test.ts)
- [src/mcp/__tests__/trace-server.test.ts](src/mcp/__tests__/trace-server.test.ts)
- [src/mcp/bootstrap.ts](src/mcp/bootstrap.ts)
- [src/mcp/code-intel-server.ts](src/mcp/code-intel-server.ts)
- [src/mcp/lifecycle-telemetry.ts](src/mcp/lifecycle-telemetry.ts)
- [src/mcp/memory-server.ts](src/mcp/memory-server.ts)
- [src/mcp/trace-server.ts](src/mcp/trace-server.ts)

</details>



## Purpose and Scope

This document describes the MCP (Model Context Protocol) server ecosystem in oh-my-codex. MCP servers are separate Node.js processes that provide specialized tools to agents via stdio-based communication. The system includes primary servers providing state management, project memory, code intelligence, tracing, and team capabilities [src/mcp/bootstrap.ts:6-14]().

For detailed technical specifications, refer to the following child pages:
- [MCP Architecture and Bootstrap](#6.1) — Explain stdio-based MCP protocol, server lifecycle management, bootstrap system, and graceful shutdown. [src/mcp/bootstrap.ts:1-226]()
- [State Server](#6.2) — Document `state_read/write/clear/list` tools, mode state management, session scoping, and ralph validation. [src/mcp/state-server.ts:162-208]()
- [Memory and Notepad Server](#6.3) — Explain project memory, notepad, read/write/upsert operations, and persistence model. [src/mcp/memory-server.ts:1-5]()
- [Code Intelligence Server](#6.4) — Document LSP tools (diagnostics, symbols, hover, references) and AST operations (search, replace). [src/mcp/code-intel-server.ts:1-5]()
- [Trace Server](#6.5) — Explain timeline visualization, aggregate statistics, and observability features. [src/mcp/trace-server.ts:1-5]()
- [Team Server](#6.6) — Document programmatic team spawning, status checking, and job lifecycle. [src/mcp/state-server.ts:171-189]()

Sources: [src/mcp/bootstrap.ts:6-14](), [src/mcp/state-server.ts:162-208]()

---

## Architecture Overview

### Communication Model

MCP servers communicate with Codex CLI using the stdio transport protocol via `StdioServerTransport`. Each server is a separate process that handles JSON-RPC tool calls on `stdin` and sends responses on `stdout`. The `autoStartStdioMcpServer` helper in `src/mcp/bootstrap.ts` manages the lifecycle of these connections, including parent process liveness checks and duplicate sibling detection [src/mcp/bootstrap.ts:12-25]().

Diagram: Codex to MCP Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Agent[""Agent Execution Loop""]
        ToolDispatcher[""Tool Call Dispatcher""]
    end
    
    subgraph "CodeEntitySpace"
        StateProc[""omx-state state-server.ts""]
        MemoryProc[""omx-memory memory-server.ts""]
        CodeIntelProc[""omx-code-intel code-intel-server.ts""]
        TraceProc[""omx-trace trace-server.ts""]
        Transport[""StdioServerTransport""]
    end
    
    Agent --> ToolDispatcher
    ToolDispatcher -->|"stdin JSON-RPC"| Transport
    Transport --> StateProc
    Transport --> MemoryProc
    Transport --> CodeIntelProc
    Transport --> TraceProc
```

Sources: [src/mcp/bootstrap.ts:12-25](), [src/mcp/state-server.ts:40-43]()

---

## Server Catalog

| Server | Entrypoint | Purpose | Storage |
|--------|-----------|---------|---------|
| `omx-state` | `state-server.ts` | Workflow mode state management | `.omx/state/{mode}-state.json` |
| `omx-memory` | `memory-server.ts` | Project memory & session notepad | `.omx/project-memory.json`, `.omx/notepad.md` |
| `omx-code-intel` | `code-intel-server.ts` | LSP diagnostics, AST search/replace | Wraps `tsc`, `ast-grep` CLI |
| `omx-trace` | `trace-server.ts` | Timeline visualization, metrics | `.omx/logs/turns-*.jsonl` |
| `omx-wiki` | `wiki-server.ts` | Knowledge base management | `.omx/wiki/` |

Sources: [src/mcp/state-server.ts:1-5](), [src/mcp/bootstrap.ts:63-69](), [src/mcp/code-intel-server.ts:1-5]()

---

## State Server (`omx-state`)

The state server manages lifecycle and iteration data for modes like `autopilot`, `team`, `ralph`, and `deep-interview` [src/mcp/state-server.ts:19-29](). It handles atomic file operations via state utilities and ensures that `ralph` state adheres to validation contracts [src/state/operations.ts:117-135](). 

For details, see [State Server](#6.2).

Diagram: State Persistence Flow
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        WriteTool[""state_write tool""]
        ReadTool[""state_read tool""]
    end
    
    subgraph "CodeEntitySpace"
        Ops[""executeStateOperation()""]
        Lock[""withStateWriteLock()""]
        Ralph[""validateAndNormalizeRalphState()""]
        File["".omx/state/*.json""]
    end
    
    WriteTool --> Ops
    Ops --> Lock
    Lock --> Ralph
    Ralph --> File
    ReadTool --> Ops
    Ops --> File
```

Sources: [src/mcp/state-server.ts:31-37](), [src/state/operations.ts:117-135]()

---

## Memory and Notepad Server (`omx-memory`)

This server provides persistent project-level memory (tech stack, conventions) and a session-scoped notepad [src/mcp/memory-server.ts:1-5](). It handles standard memory read/write operations and maintains the notepad as a working scratchpad for agents.

For details, see [Memory and Notepad Server](#6.3).

Sources: [src/mcp/memory-server.ts:1-5](), [src/mcp/bootstrap.ts:65-65]()

---

## Code Intelligence Server (`omx-code-intel`)

The code intelligence server provides language intelligence by wrapping CLI tools. It uses `tsc --noEmit` for TypeScript diagnostics [src/mcp/code-intel-server.ts:92-121]() and `ast-grep` (or `sg`) for structural code search and replacement [src/mcp/code-intel-server.ts:185-203](). It also performs regex-based symbol extraction across languages using `SYMBOL_PATTERNS` [src/mcp/code-intel-server.ts:133-155]().

For details, see [Code Intelligence Server](#6.4).

Sources: [src/mcp/code-intel-server.ts:1-5](), [src/mcp/code-intel-server.ts:92-121](), [src/mcp/code-intel-server.ts:133-155]()

---

## Trace Server (`omx-trace`)

The trace server aggregates turn logs and mode transitions into a unified timeline [src/mcp/trace-server.ts:1-5](). It provides observability into agent decision-making processes, token metrics, and execution history.

For details, see [Trace Server](#6.5).

Sources: [src/mcp/trace-server.ts:1-5](), [src/mcp/bootstrap.ts:67-67]()

---

## Team Server (`omx-team`)

Programmatic team operations are managed via tools in the state server that interface with the team runtime [src/mcp/state-server.ts:14-16](). The MCP interface provides an introspection channel for agents to query team status and manage background job lifecycles.

For details, see [Team Server](#6.6).

Sources: [src/mcp/state-server.ts:14-16](), [src/mcp/state-server.ts:171-189]()

---

## Bootstrap and Lifecycle

All servers utilize a common bootstrap mechanism in `src/mcp/bootstrap.ts` which handles the `StdioServerTransport` and ensures graceful shutdown on `SIGTERM`, `SIGINT`, or `stdin` closure [src/mcp/bootstrap.ts:36-39](). It includes a watchdog interval to detect when the parent Codex process has disappeared [src/mcp/bootstrap.ts:18-27]().

For details, see [MCP Architecture and Bootstrap](#6.1).

Sources: [src/mcp/bootstrap.ts:18-39](), [src/mcp/bootstrap.ts:104-136]()

---


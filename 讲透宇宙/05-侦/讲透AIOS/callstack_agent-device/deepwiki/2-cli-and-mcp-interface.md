<!-- source: DeepWiki mcp.deepwiki.com · repo callstack/agent-device · page 2 CLI and MCP Interface · fetched 2026-11-16 -->

# CLI and MCP Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/agent-device/SKILL.md](skills/agent-device/SKILL.md)
- [src/cli.ts](src/cli.ts)
- [src/daemon.ts](src/daemon.ts)
- [website/docs/docs/commands.md](website/docs/docs/commands.md)
- [website/docs/docs/introduction.md](website/docs/docs/introduction.md)

</details>



The `agent-device` codebase provides two primary user-facing interfaces for interacting with mobile, TV, and desktop devices: a standalone **CLI** for terminal-based agent workflows and an **MCP (Model Context Protocol) Server** for direct integration into AI IDEs and agent runtimes. Both interfaces act as clients to the underlying `agent-device` daemon, which manages device sessions and executes platform-specific automation [src/cli.ts:135-144]().

### Interface Overview

The CLI and MCP server share a common command catalog and argument parsing logic, ensuring consistent behavior whether an agent invokes a shell command or a structured tool.

| Interface | Primary Use Case | Transport | Entry Point |
| :--- | :--- | :--- | :--- |
| **CLI** | Manual exploration, CI/CD scripts, terminal-based agents (Cursor, terminal). | Process execution | `src/cli.ts` [src/cli.ts:135-144]() |
| **MCP Server** | IDE integrations (Claude Desktop, Windsurf), direct tool calling. | stdio JSON-RPC 2.0 | `src/mcp/server.ts` |

### Interface Architecture

The following diagram illustrates how natural language intent from an agent is transformed into structured commands through both the CLI and MCP entry points, bridging natural language space to specific code entities.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Tap the Login button'"]
        B["'Open the iOS simulator'"]
    end

    subgraph "CLI Interface (src/cli.ts)"
        CLI_RUN["runCli()"]
        PARSE_ARGS["parseRawArgs()"]
    end

    subgraph "MCP Interface (src/mcp/)"
        MCP_REQ["JSON-RPC Tool Call"]
        MCP_ROUTER["mcpRouter"]
    end

    subgraph "Core Dispatch (src/core/dispatch.ts)"
        DISPATCH["dispatchCommand()"]
    end

    A --> CLI_RUN
    B --> MCP_REQ
    CLI_RUN --> PARSE_ARGS
    PARSE_ARGS --> DISPATCH
    MCP_REQ --> MCP_ROUTER
    MCP_ROUTER --> DISPATCH
```
Sources: [src/cli.ts:135-144](), [src/utils/args.ts:43-109]()

---

### CLI Commands and Argument Parsing

The CLI entry point, `runCli`, handles the lifecycle of a command execution, including diagnostic scoping, version checking, and help routing [src/cli.ts:135-144](). It utilizes a multi-stage parsing pipeline tokenizing inputs, validating flags against the command schema, and finalizing session bindings.

For details, see [CLI Commands and Argument Parsing](#2.1).

Sources: [src/cli.ts:135-186]()

---

### MCP Server (Model Context Protocol)

The MCP server allows agents to discover and invoke `agent-device` capabilities as structured tools. It implements the Model Context Protocol over `stdio`, exposing tools that map directly to underlying client methods. Metadata synchronization ensures that `server.json` aligns with the active command catalog.

For details, see [MCP Server (Model Context Protocol)](#2.2).

Sources: [server.json:1-21]()

---

### Remote Connection and Configuration

Both interfaces support interacting with remote daemons. This is managed via remote configuration profiles and connection-runtime setup that materialize a connection to a remote host for cross-machine automation.

For details, see [Remote Connection and Configuration](#2.3).

Sources: [src/cli.ts:1-55]()

---

### CLI Help System and Agent Guidance

The CLI includes a robust help system designed for both humans and LLMs, featuring progressive help cards, `HELP_TOPICS`, and agent-facing guidance topics defined via skill sets.

For details, see [CLI Help System and Agent Guidance](#2.4).

Sources: [website/docs/docs/commands.md:1-29](), [skills/agent-device/SKILL.md:1-22]()

---

### Interface Component Interaction

The diagram below maps out how the user-facing interfaces interact with the client SDK and daemon runtime layers.

**Interface to Client/Daemon Relationship**
```mermaid
graph LR
    subgraph "User Interfaces"
        CLI["CLI (src/cli.ts)"]
        MCP["MCP Server (src/mcp/server.ts)"]
    end

    subgraph "Client SDK (src/agent-device-client.ts)"
        ADC["AgentDeviceClient"]
        TRANS["createEnsuredDaemonTransport()"]
    end

    subgraph "Daemon (src/daemon.ts)"
        DR["runDaemon()"]
    end

    CLI --> ADC
    MCP --> ADC
    ADC --> TRANS
    TRANS -- "JSON-RPC over HTTP" --> DR
```
Sources: [src/cli.ts:18-35](), [src/daemon.ts:32-44]()

---
**Sources:**
*   `src/cli.ts` [src/cli.ts:1-186]()
*   `src/daemon.ts` [src/daemon.ts:1-73]()
*   `src/utils/args.ts` [src/utils/args.ts:39-109]()
*   `server.json` [server.json:1-21]()
*   `website/docs/docs/commands.md` [website/docs/docs/commands.md:1-29]()
*   `skills/agent-device/SKILL.md` [skills/agent-device/SKILL.md:1-22]()

---


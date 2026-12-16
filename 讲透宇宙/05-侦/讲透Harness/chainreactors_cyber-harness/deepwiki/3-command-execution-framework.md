<!-- source: DeepWiki mcp.deepwiki.com · repo chainreactors/cyber-harness · page 3 Command Execution Framework · fetched 2026-11-13 -->

# Command Execution Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/agent/profile.go](cmd/agent/profile.go)
- [cmd/harness/testdata/neutralhost/main.go](cmd/harness/testdata/neutralhost/main.go)
- [core/tool/command_registry.go](core/tool/command_registry.go)
- [pkg/exts/files/extension.go](pkg/exts/files/extension.go)
- [pkg/exts/terminal/extension.go](pkg/exts/terminal/extension.go)
- [tools/terminal/bash.go](tools/terminal/bash.go)
- [tools/terminal/bash_syntax.go](tools/terminal/bash_syntax.go)
- [tools/terminal/bash_syntax_test.go](tools/terminal/bash_syntax_test.go)
- [tools/terminal/bash_test.go](tools/terminal/bash_test.go)
- [tools/terminal/foreground_windows_test.go](tools/terminal/foreground_windows_test.go)

</details>



## Purpose and Scope

The Command Execution Framework is the core subsystem for executing commands within the aiscan platform. It serves to bridge user or agent intent to actual execution on the host environment, handling both traditional shell commands and a rich set of pseudo-commands such as security scanners, operational verbs, and interactive tools.

This framework orchestrates command routing via a central `CommandRegistry`, supports Bash shell syntax interoperability through the `BashTool` facade, manages tool lifecycle and capability injection, and implements file operation telemetry to ensure comprehensive auditing and integration with LLM-driven agents.

As a parent page, this overview highlights the primary components and their relationships. Detailed technical material and usage patterns can be found in the child pages below:
- [BashTool and Pseudo-Command Routing](#3.1)
- [File Tools, Glob, and File Audit](#3.2)
- [Tool Registration and Extension Pattern](#3.3)


---

## Architecture Overview

The Command Execution Framework resides between agent natural language command intents and concrete tooling implementations. It manages the lifecycle and routing of commands via the `CommandRegistry`, which maps command names to executable code or shell-backed tools.

At the user/agent interface level, commands are expressed as text—either full shell syntax or pseudo-commands. The `BashTool` acts as the main executor and interpreter, distinguishing and dispatching commands into either shell execution or internal pseudo-command handlers.

File operations are delegated to specialized tools that also integrate with telemetry systems to audit usage and maintain state. Additionally, the framework supports a factory pattern for extension and dynamic tool registration, enabling modular growth of command capabilities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentIntent["Agent Command Intent (text)"]
        FileIntent["File Operation Intent"]
    end

    subgraph "Code Entity Space"
        AgentIntent -->|Execute(ctx, args)| BashTool["tools/terminal.BashTool"]
        BashTool -->|Resolve Command| CommandRegistry["core/tool.CommandRegistry"]
        CommandRegistry -->|Execute Pseudo-Command| CommandImpl["commands.Command"]
        CommandRegistry -->|Invoke File Tools| FileTools["tools/files.*Tool"]
        BashTool -->|Audit Entangled File Ops| FileAudit["tools/files.FileAudit"]
    end
```

---

## 3.1. BashTool and Pseudo-Command Routing

`BashTool` is a high-level executor facade that simplifies command execution for the agent runtime. It processes arbitrary POSIX shell commands as well as pseudo-commands registered in the `CommandRegistry`.

- **Command Token Resolution:** `BashTool` parses the command string into tokens and queries the registry to identify if the leading token is a known pseudo-command.
- **Pseudo-command Interception:** Recognized commands are directly routed to their Go implementations bypassing the shell, avoiding overhead and enabling richer behaviors.
- **Shell Syntax Handling:** If not intercepted, commands execute via shell interpreters, supporting full pipelines, conditionals, background execution, and redirections.
- **Foreground vs Background Execution:** The `wait` and `timeout` semantics enable fine-grained control over command runtime, including detaching and background monitoring.
- **PTY Session Management:** Interactive commands and sessions employ `tmux.Manager` to maintain multiplexed PTY states and incremental output streaming.
- **Background Monitor Pattern:** Long-running background processes are managed via a notification and inbox pattern to safely track and retrieve results asynchronously.

This component ensures seamless integration between shell command richness and the internal tool ecosystem, critical for powering autonomous agent workflows.

For deep dive details, see [BashTool and Pseudo-Command Routing](#3.1).

Sources: `tools/terminal/bash.go:51-216`[], `tools/terminal/bash_syntax.go:17-42`[]

---

## 3.2. File Tools, Glob, and File Audit

File system interaction within command execution is handled by a set of specialized tools:

- **ReadTool, WriteTool, GlobTool, ListTool:** These encapsulate file reading, writing, pattern matching, and directory listing. They support virtual file readers such as skill-injected content and binary detection for safe operations.
- **FileAudit System:** A telemetry component that tracks every file access operation, auditing tool usage, recording snapshots, and publishing file access events on the `aop/file` protocol.

This reliability and observability network ensures all file manipulations are accounted for, vital for secure and auditable autonomous operation.

For full coverage on file manipulation commands, telemetry, mount/path scoping, and protocol integration, see [File Tools, Glob, and File Audit](#3.2).

Sources: `pkg/exts/files/extension.go:12-48`[], (implied file tools from other modules)

---

## 3.3. Tool Registration and Extension Pattern

The framework provides a standardized approach for adding tools and commands:

- **Extension/Load Pattern:** Tools and command sets are declared as extensions implementing lifecycle hooks (`Load`, `Close`) with dependency injection through the harness graph.
- **Capability Contribution via Typed Points:** Each tool registers its capabilities by contributing to typed resource Points such as `Tool`, `Command`, `CommandExecutor`, etc.
- **Dependency Injection:** The `Deps` pattern enables automatic provision of required resources (e.g., hooks registry, egress endpoints, command registry) ensuring tools compose cleanly.
- **Tool Groups:** Predefined groups support modular tool sets including core utilities, scanners, browsers, and proxies, arranged for flexible activation.
- **CommandRegistry and ToolRegistry Abstractions:** These hold command definitions and executor implementations, managing command lifecycles, concurrency safety, and event hooks.

This pattern allows for seamless extensibility of the command ecosystem, enabling developers and modules to introduce new pseudo-commands, shell extensions, and operational verbs that integrate deeply with the aiscan runtime.

For a detailed guide on tool contribution, factory usage, and extension lifecycles, see [Tool Registration and Extension Pattern](#3.3).

Sources: `core/tool/command_registry.go:23-215`[], `pkg/exts/terminal/extension.go:18-131`[], `pkg/exts/files/extension.go:12-48`[]

---

# Summary Diagram: Command Execution Flow Relation

```mermaid
graph TD
    subgraph "Natural Language Space"
        CommandText["Command Text (shell or pseudo)"]
        FileOps["File Operation Requests"]
    end

    subgraph "Code Entity Space"
        BashTool["tools/terminal.BashTool"]
        CommandRegistry["core/tool.CommandRegistry"]
        PseudoCmds["commands.Command (Pseudo-Commands)"]
        FileTools["tools/files.*Tool"]
        FileAudit["tools/files.FileAudit"]
        HooksRegistry["core/hooks.Registry"]
        EgressEndpoint["core/egress.Endpoint"]
    end

    CommandText --> BashTool
    BashTool --> CommandRegistry
    CommandRegistry --> PseudoCmds
    CommandRegistry --> FileTools
    FileTools --> FileAudit
    BashTool --> HooksRegistry
    BashTool --> EgressEndpoint
```

The diagram shows the path from raw command string input through the BashTool facade, command resolution via CommandRegistry, execution of either pseudo-commands or file tools, and finally file access auditing. Supports event hooks and egress configuration for network proxying.

---

# References to Child Pages

| Section | Description |
|---------|-------------|
| [BashTool and Pseudo-Command Routing](#3.1) | Focuses on `BashTool.Execute`, routing logic, shell syntax handling, pipeline/foreground/background execution, PTY via `tmux.Manager`, incremental streaming, and inbox monitor pattern. |
| [File Tools, Glob, and File Audit](#3.2) | Details specific file tools (`ReadTool`, `WriteTool`, `GlobTool`), virtual file readers, binary detection, file audit telemetry, mount scoping, and protocol messages for file access. |
| [Tool Registration and Extension Pattern](#3.3) | Explains the `Extension` lifecycle, capability points, dependency injection, command/tool grouping, and how to extend aiscan with new tools. Covers core abstractions like `Tool`, `Command`, `Executor`, and registries.|

---

# Summary

This Command Execution Framework is a foundational subsystem bridging the aiscan platform's natural language-driven agent command intents to robust, extensible native tooling and shell execution. Its layered design with `BashTool` for execution, `CommandRegistry` for routing, and tooling/factory patterns for extensibility enable powerful, observable, and maintainable command runtime infrastructure.

For implementation specifics and usage patterns, refer to the linked child pages above.

---

**Sources:**  
- `tools/terminal/bash.go:1-216`  
- `tools/terminal/bash_syntax.go:17-42`  
- `core/tool/command_registry.go:23-215`  
- `pkg/exts/terminal/extension.go:18-131`  
- `pkg/exts/files/extension.go:12-48`

---


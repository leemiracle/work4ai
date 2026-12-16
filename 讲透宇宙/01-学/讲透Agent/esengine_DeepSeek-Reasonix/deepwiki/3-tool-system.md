<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · page 3 Tool System · fetched 2026-11-13 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TOOL_CONTRACT.md](docs/TOOL_CONTRACT.md)

</details>



The Tool System is central to Reasonix's extensibility and capability model. It defines how tools are represented, discovered, wired, and executed within an Agent session, integrating permission gates and supporting parallel dispatch where safe. Tools enable the model to interact with filesystems, external shells, search utilities, memory stores, and skills (playbook automations), among others.

This page provides a high-level overview of the `tool.Tool` interface, the tool registry and wiring process, the read-only parallel dispatch mechanism, permission gate integration, and major categories of tools available in Reasonix. Detailed technical information can be found in the child pages:

- [Filesystem & Edit Tools](#3.1) — `internal/tools/builtin` read/write/edit/multi_edit, previews, gitignore filtering, workspace confinement, diff utilities, file references.
- [Shell, Sandbox & Background Jobs](#3.2) — bash tool and cmdline parsing, delete detection, shellsafe, sandbox shell discovery/launch/proof, seatbelt/seccomp/Windows confinement, shellrun runner, background jobs manager.
- [Search, Git & Navigation Tools](#3.3) — glob/grep/ls, workspace root resolution, gitcmd/gitstatus/worktree helpers, best-of candidate runs, webfetch and retrieval helpers.
- [Memory, Skills & Instructions](#3.4) — memory store v1/v2 and activation index, skills store/tools/frontmatter, slash commands, REASONIX.md/AGENTS.md instruction injection, output styles.
- [Permissions, Approval Modes & Hooks](#3.5) — permission.Gate rules and approval modes, readonly heuristics, redirect guard, egress policy, hook.Runner lifecycle events, approval bridge to frontends.
- [LSP & Platform Capabilities](#3.6) — internal/platform/lsp manager and diagnostics, browser automation, computer-use helpers, notify, editor/open-with and clipboard integrations.

---

## Core Concepts

### The `tool.Tool` Interface

All capabilities exposed to the model implement the `tool.Tool` interface defined in `internal/contract/tool/tool.go` [internal/contract/tool/tool.go:20-35](). This interface defines key behaviors and metadata for each tool:

| Method        | Purpose                                                                                       |
|---------------|-----------------------------------------------------------------------------------------------|
`Name()` | Returns the unique identifier string for the tool (e.g. `"bash"`, `"read_file"`) |
`Description()` | Provides a human-readable explanation used to clarify to the model what this tool does |
`Schema()` | Returns a JSON Schema describing the parameters the tool accepts |
`Execute()` | Runs the tool given JSON input arguments and returns a string result or an error |
`ReadOnly()` | Indicates if the tool has no side-effects, enabling it to run in parallel without serialization |

Sources: [internal/contract/tool/tool.go:20-35]()

### Tool Registry & Wiring

Tools are registered in a session-scoped `Registry`. This Registry is the authoritative source for tool metadata, parameter validation, and execution dispatch. Built-in tools are registered via `init()` functions during build time, while Model Context Protocol (MCP) plugin tools are dynamically added at runtime.

The Tool Registry manages schemas for parameters. To ensure robust prefix caching and stable execution across sessions, schemas are canonicalized recursively into a stable byte representation. The wiring process of tools and capabilities is performed during agent session boot assembly in `internal/assembly/boot/tool_wiring.go` [internal/assembly/boot/tool_wiring.go:1-165]().

Sources: [internal/assembly/boot/tool_wiring.go:1-165](), [docs/TOOL_CONTRACT.md:10-27]()

### Read-Only Parallel Dispatch

To optimize throughput, Reasonix employs parallel dispatch of tools during agent execution. However, preserving consistency requires sequencing all writes and side-effectful tools:

- **Read-Only Tools (`ReadOnly() == true`)**: Tools like `grep`, `read_file`, or `code_index` have no side effects and can safely execute in parallel batches.
- **Writer Tools (`ReadOnly() == false`)**: Tools that modify filesystem or state, such as `write_file`, `edit_file`, or `bash`, require serialization to avoid race conditions.

During execution, the runtime inspects the tool batch; if any tool performs writes, the batch runs sequentially. Otherwise, read-only tools execute in parallel.

Sources: [internal/contract/tool/tool.go:20-35](), [internal/assembly/boot/tool_wiring.go:75-152]()

---

## Tool Execution & Permission Gate Integration

The diagram below illustrates the flow from a natural language model output invoking a tool to the controlled execution via gating and returning results to the session:

```mermaid
---
title: "Tool Execution Flow from Model Output to Kernel Registry"
---
graph TD
  NL["NaturalLanguageModelOutput"] -->|JSONArgs| AgentRun["agent.Agent.Run()"]
  AgentRun -->|LookupToolByName| Registry["tool.Registry.Get()"]
  Registry -->|ReturnInterface| GateCheck["permission.Gate.Check()"]
  GateCheck -->|DeniedOrApprovalRequired| ApprovalRequest["event.ApprovalRequest"]
  ApprovalRequest -->|UserApproves| GateCheck
  GateCheck -->|Allowed| ToolExec["tool.Tool.Execute()"]
  ToolExec -->|StringResult| AgentRun
```

This enforces policy and approvals before tools can run, supporting granular control over potentially dangerous or sensitive operations.

Sources: [internal/contract/tool/tool.go:20-35](), [internal/session/control/capability.go:33-168]()

---

## Bridging Natural Language to Code Entities

Tools bridge the gap between natural language instructions and concrete system operations. The process coordinates across the agent execution loop, registry, and permission gate.

```mermaid
---
title: "Skill and Tool Dispatch Architecture"
---
graph TD
  LLM["LLMStructuredToolCall"] --> AgentLoop["agent.Agent"]
  AgentLoop --> Reg["tool.Registry"]
  Reg --> SkillTool["internal/ext/skill.Tool"]
  SkillTool --> Gate["permission.Gate"]
  Gate --> Exec["tool.Tool.Execute()"]
  Exec --> AgentLoop
```

Sources: [internal/ext/skill/skill.go:1-157](), [internal/assembly/boot/tool_wiring.go:72-152]()

---

## Tool Categories

Reasonix ships with built-in tools categorized by their domain and function. These are complemented by plugin tools loaded from the MCP ecosystem or internal extensions.

| Category | Description | See Child Page |
|----------|-------------|---------------|
| **Filesystem & Edit Tools** | Tools like `read_file`, `write_file`, `edit_file`, and `multi_edit` that perform controlled text edits, file reads/writes, handle character encodings, operate with workspace confinement and `.gitignore` filtering, and support diff utilities and file reference handling. | [Filesystem & Edit Tools](#3.1) |
| **Shell, Sandbox & Background Jobs** | The `bash` tool runs shell commands safely using seatbelt/seccomp/Bubblewrap sandboxing. It supports background job management, delete detection, and sandbox shell discovery and proofing. | [Shell, Sandbox & Background Jobs](#3.2) |
| **Search, Git & Navigation Tools** | Includes `glob` for file pattern matching, `grep` for regex search, `ls` for directory listing, a lightweight code symbol index (`code_index`) to power local code outlines, and git workspace root resolution and status helpers. | [Search, Git & Navigation Tools](#3.3) |
| **Memory, Skills & Instructions** | Manages persistent session memory stores, skill activation, instruction injection (`REASONIX.md` and `AGENTS.md`), slash commands, and output style tools. Skills are invoked using the `run_skill` tool interface. | [Memory, Skills & Instructions](#3.4) |
| **Permissions, Approval Modes & Hooks** | Implements the `permission.Gate` system for execution rules, heuristic readonly detection, redirect guard, egress policy, and lifecycle hooks through the `hook.Runner`. Also bridges approval requests to frontends. | [Permissions, Approval Modes & Hooks](#3.5) |
| **LSP & Platform Capabilities** | Tools integrating Language Server Protocol servers, diagnostics, browser automation, computer-use helpers, notifications, and editor/clipboard integrations. | [LSP & Platform Capabilities](#3.6) |

Sources: [docs/TOOL_CONTRACT.md:39-55](), [internal/assembly/boot/tool_wiring.go:72-152]()

---

## Skill Tools and Invocation

Skills are user-authored or bundled playbooks expressed in Markdown files with frontmatter metadata. Each skill is discovered by scanning configured root directories and registered in a skill store (`internal/ext/skill`) [internal/ext/skill/skill.go:1-157]().

The `run_skill` tool supports invoking a skill either inline (embedding instructions into the model context) or as a subagent (running in an isolated reasoning loop with only the final answer returned). Subagent skills run with isolated tool subsets and can be routed and gated separately.

Sources: [internal/ext/skill/skill.go:1-157](), [internal/ext/skill/tools.go:49-133](), [internal/session/control/skill.go:1-175]()

---


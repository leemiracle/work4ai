# Page: Claude Code Overview

# Claude Code Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [demo.gif](demo.gif)
- [feed.xml](feed.xml)
- [plugins/README.md](plugins/README.md)

</details>



Claude Code is an agentic coding tool that lives in your terminal, understands your codebase, and assists with software development tasks through natural language commands [README.md:1-8](). It combines Large Language Model (LLM) reasoning with direct system access via a tool-based architecture, enabling it to execute routine tasks, explain complex code, and handle git workflows [README.md:1-8]().

This document provides a high-level introduction to the system. For detailed technical information about specific subsystems, see the child pages:
- [System Architecture](#1.1) — Detailed explanation of internal orchestration, session management, tool systems, hook/engine event model (`Register`, `On`, `EngineInterface`), and plugin integration points [mods/types/claude-code.d.ts:1-93]().
- [Feature Evolution & Release History](#1.2) — Comprehensive changelog and version history documenting architectural changes across versions [CHANGELOG.md:1-46](), syndicating via `feed.xml` [feed.xml:1-15]().
- [License & Security Policy](#1.3) — Legal terms (Anthropic Commercial Terms) [LICENSE.md:1]() and security vulnerability reporting procedures via HackerOne [SECURITY.md:1-12]().

Sources: [README.md:1-8](), [CHANGELOG.md:1-46](), [feed.xml:1-15](), [LICENSE.md:1](), [SECURITY.md:1-12](), [mods/types/claude-code.d.ts:1-93]()

## Repository Layout

The codebase is organized into modular directories supporting core runtime engines, first-party plugins, mods, examples, scripts, automation, and container configurations:

- `mods/`: First-party plugins built into the Claude Code binary (such as `diff`, `telemetry`, `agents-md`, `sec-default`) implemented as hook modules with a `register(on, options)` entrypoint [mods/README.md:1-14]().
- `plugins/`: Bundled community and official plugins available in the marketplace (code review, feature development, output styles, frontend design, and the plugin development kit) [README.md:48-50]().
- `examples/`: Configuration templates and settings examples (e.g., `examples/settings/`) [README.md:48-50]().
- `scripts/`: Helper scripts for CI workflows, issue triage, and automation tasks.
- `.github/`: GitHub Actions workflows automating issue triage, deduplication, lifecycle management, and `@claude` mentions.
- `.devcontainer/`: Containerized development environment with firewall isolation (`init-firewall.sh`, `Dockerfile`, `devcontainer.json`) [.devcontainer/devcontainer.json:1-57]().

Sources: [README.md:48-50](), [mods/README.md:1-14](), [.devcontainer/devcontainer.json:1-57]()

## Installation and Access

Claude Code is cross-platform and supports multiple installation methods [README.md:13-44](). Platform-specific installers are recommended over the deprecated `npm` method [README.md:13-15]().

| Platform | Recommended Method | Command |
|----------|-------------------|---------|
| **macOS/Linux** | curl script | `curl -fsSL https://claude.ai/install.sh \| bash` [README.md:21-24]() |
| **macOS/Linux** | Homebrew | `brew install --cask claude-code` [README.md:26-29]() |
| **Windows** | PowerShell script | `irm https://claude.ai/install.ps1 \| iex` [README.md:31-34]() |
| **Windows** | WinGet | `winget install Anthropic.ClaudeCode` [README.md:36-39]() |

Sources: [README.md:13-44]()

## System Architecture Overview

For deep architectural details on session management, agent orchestration, and event models, see [System Architecture](#1.1).

### High-Level Component Interaction

Title: High-Level Component Interaction Architecture
```mermaid
graph TB
    subgraph CLI_Entry["CLI & REPL"]
        Binary["claude binary"]
        TerminalUI["Terminal UI / TUI"]
        SlashCmds["Slash Commands"]
    end
    
    subgraph Agent_Core["Agentic Orchestration"]
        MainAgent["Main Agent Execution Model"]
        SubAgents["Subagents (Task tool dispatch)"]
        ContextMgr["Context Management & Compaction"]
    end
    
    subgraph Tool_Execution["Tool System"]
        ToolRouter["Tool Router"]
        BashTool["BashTool & Sandbox Enforcement"]
        FileTools["FileRead / FileWrite / Edit / Grep"]
        MCP["MCP Server Integration"]
    end
    
    subgraph Persistence_Config["State & Security"]
        SessionStore["Session Store (~/.claude/sessions/)"]
        Credentials["Credentials Manager"]
        Settings["Settings Hierarchy"]
        PluginCache["Plugin System & Mods (mods/)"]
    end

    Binary --> TerminalUI
    TerminalUI --> SlashCmds
    Binary --> MainAgent
    MainAgent --> ContextMgr
    MainAgent --> ToolRouter
    ToolRouter --> BashTool
    ToolRouter --> FileTools
    ToolRouter --> MCP
    MainAgent --> SubAgents
    MainAgent --> SessionStore
    Binary --> Settings
    Binary --> Credentials
    MainAgent --> PluginCache
```

Sources: [README.md:1-8](), [.devcontainer/devcontainer.json:1-57]()

### Natural Language Space to Code Entity Space: Execution Flow

Title: Natural Language to Code Entity Space Execution
```mermaid
sequenceDiagram
    participant User as "User"
    participant REPL as "Terminal REPL"
    participant Agent as "Main Agent (claude-code)"
    participant Tools as "ToolRouter / BashTool"
    participant Mods as "Mods/Plugins (register)"

    User->>REPL: "Natural Language Input"
    REPL->>Agent: `processPrompt()`
    Agent->>Tools: `$.tool.call()`
    Note over Tools: Validation of `BashTool` or `FileTools`
    Tools-->>Agent: Execution Result (`BuiltinToolResults`)
    Agent->>Mods: Trigger Hook (`SessionStart`, `PreToolUse`, `PostToolUse`)
    Mods-->>Agent: Modified State / Telemetry (`$.telemetry.log`)
    Agent-->>User: Streaming Response
```

Sources: [CHANGELOG.md:1-46](), [mods/types/claude-code.d.ts:1-110]()

### Natural Language Space to Code Entity Space: Mod & Event Hook Contract

Title: Natural Language to Code Entity Space Hook Registration
```mermaid
sequenceDiagram
    participant NL as "User Intent / Natural Language"
    participant Engine as "EngineInterface ($)"
    participant ModRegistry as "Register Function (register)"
    participant EventHooks as "Event Handlers (on)"

    NL->>Engine: "Command or Prompt Trigger"
    Engine->>ModRegistry: `register(on, options)`
    ModRegistry->>EventHooks: `on('session.start', ($, e) => ...)`
    EventHooks->>Engine: Dispatch `$.telemetry.log` / `$.ui.mount`
    Engine-->>NL: Rendered Interface / Executed State
```

Sources: [mods/README.md:1-14](), [mods/types/claude-code.d.ts:1-93]()

## Key Capabilities

- **Agentic Orchestration and Execution**: Support for subagent spawning via the Task tool (`$.agent.spawn`), worktree isolation, and agent teams [mods/types/claude-code.d.ts:102-148]().
- **Context Management**: Automatic compaction triggers and payload stripping to maintain efficiency within token limits [CHANGELOG.md:16-16]().
- **Tool and Protocol Integration**: Model Context Protocol (MCP) integration with OAuth, server discovery, tool registration (`$.mcp.call`), and sandboxed execution via firewall rules and network restrictions [.devcontainer/init-firewall.sh:1-136]().
- **First-Party Mods & Plugins**: Modular architecture leveraging `mods/` (`diff`, `telemetry`, `agents-md`, `sec-default`) with `register(on, options)` signatures and noun contracts [mods/README.md:1-14]().

Sources: [CHANGELOG.md:16-16](), [mods/README.md:1-14](), [mods/types/claude-code.d.ts:102-148](), [.devcontainer/init-firewall.sh:1-136]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [feed.xml](feed.xml)
- [mods/README.md](mods/README.md)
- [mods/telemetry/tests/fixtures/first-party-session.ts](mods/telemetry/tests/fixtures/first-party-session.ts)
- [mods/telemetry/tests/fixtures/index.ts](mods/telemetry/tests/fixtures/index.ts)
- [mods/telemetry/tests/register.test.ts](mods/telemetry/tests/register.test.ts)
- [mods/types/claude-code.d.ts](mods/types/claude-code.d.ts)

</details>



## Purpose and Scope

This document details the internal architecture of Claude Code, focusing on session management, agent orchestration, the tool execution system, the hook and engine event model, and the integration points for plugins and first-party mods. It maps high-level engine capabilities to their underlying code entities and type definitions.

Sources: [mods/README.md:1-14](), [mods/types/claude-code.d.ts:1-32]()

## Overview & Core Components

Claude Code runs within a Node.js execution environment [mods/types/claude-code.d.ts:1-17](), exposing a command-line interface (`claude`) [mods/README.md:20-20]() that initializes session contexts, loads configuration hierarchies, mounts built-in and external plugins, and dispatches tool execution requests. 

### Diagram: Architecture Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLI["CLI Entry Point"]
        Session["Session State & Persistence"]
        AgentCore["Agent Orchestration"]
        ToolSys["Tool Execution Engine"]
    end
    
    subgraph "CodeEntitySpace"
        CLIEntry["CLIEntry(claude)"]
        SessionManager["SessionManager($.session.start)"]
        MainAgentLoop["MainAgentLoop(AgentInfo)"]
        ToolExecutionEngine["ToolExecutionEngine($.tool.call)"]
    end
    
    CLI --> CLIEntry
    Session --> SessionManager
    AgentCore --> MainAgentLoop
    ToolSys --> ToolExecutionEngine
```
Sources: [mods/README.md:1-58](), [mods/types/claude-code.d.ts:93-150]()

## Session Management & Lifecycle

Sessions manage conversation persistence, history, and runtime state. Each interactive or headless session is persisted to disk under session transcripts (`transcript.jsonl`).

- **Initialization & Resumption**: Sessions are initialized via `$.session.start` [mods/README.md:48-58]() or resumed using command flags. Headless runs preserve usage totals and cost accounting upon exit.
- **State Records**: Subagents and active loops are tracked as `AgentInfo` structures containing unique identifiers, status flags (`running`, `completed`, `failed`, `killed`), and origin axes (`spawnedBy`) [mods/types/claude-code.d.ts:117-150]().

Sources: [mods/README.md:48-58](), [mods/types/claude-code.d.ts:117-150]()

## Agent Orchestration & Subagents

Claude Code utilizes a hierarchical agent model where a main execution loop coordinates complex tasks by spawning specialized subagents via the `Task` tool or programmatic APIs. Subagent execution effort can be configured via environment variables such as `CLAUDE_CODE_SUBAGENT_EFFORT` [CHANGELOG.md:8-8]().

### Diagram: Subagent Delegation Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SubagentSpawn["Subagent Delegation"]
        AgentTracking["Agent List & Status"]
        AsyncExecution["Background Task Settlement"]
    end
    
    subgraph "CodeEntitySpace"
        TaskTool["$.tool.call({ tool: 'Agent' })"]
        AgentInfoStruct["AgentInfo(id, description, type, status, parentId)"]
        AgentCallRecordType["AgentCallRecord(agentId, resolvedModel)"]
    end
    
    SubagentSpawn --> TaskTool
    AgentTracking --> AgentInfoStruct
    AsyncExecution --> AgentCallRecordType
```
Sources: [CHANGELOG.md:8-8](), [mods/README.md:28-32](), [mods/types/claude-code.d.ts:93-150]()

- **Delegation & Background Execution**: Subagent calls (`$.tool.call({ tool: "Agent", ... })`) settle asynchronously, returning an `AgentCallRecord` containing the spawned `agentId` and `resolvedModel` [mods/types/claude-code.d.ts:95-111]().
- **Prompt Prefix Staggering**: Sibling agent dispatches employ prefix staggering to maximize LLM prompt cache efficiency across concurrent loops.

Sources: [mods/types/claude-code.d.ts:93-111](), [mods/types/claude-code.d.ts:117-150]()

## Tool System & Permissions

The tool execution engine evaluates model-requested tool calls against strict permission rules, security policies, and sandbox configurations.

- **Tool Architecture**: Core built-in tools include `Bash`, `FileRead`, `FileWrite`, `FileEdit`, and `Task` [mods/types/claude-code.d.ts:95-111]().
- **Permission Enforcement**: Permission rules check actions against user-defined configurations (`settings.json`) and enterprise guardrails (`managed-settings.json`), prompting interactively (`ask`/`allow`/`deny`) when necessary, or resolving via mod deciders (`decider: "person"`) [CHANGELOG.md:6-6]().

Sources: [CHANGELOG.md:6-6](), [mods/README.md:8-14](), [mods/types/claude-code.d.ts:95-111]()

## Hook & Engine Event Model

The hook system enables synchronous and asynchronous interception of engine events through a function-hook architecture. Plugins and built-in mods register callbacks against lifecycle events using the `register(on, options)` signature [mods/README.md:3-6]().

### Diagram: Hook Execution Flow
```mermaid
graph TB
    subgraph "EventModel"
        Register["RegisterFunction(register)"]
        HookEmitter["HookEmitter(on)"]
        EngineInterface["EngineInterface($)"]
    end
    
    subgraph "EventHandlers"
        SessionStart["session.start"]
        ToolCall["tool.call"]
        UiRender["ui.render"]
    end
    
    Register --> HookEmitter
    HookEmitter --> SessionStart
    HookEmitter --> ToolCall
    HookEmitter --> UiRender
    EngineInterface --> Register
```
Sources: [mods/README.md:1-50](), [mods/types/claude-code.d.ts:1-92]()

- **Event Signatures**: Hooks receive `($, e, next)` arguments, where `$` is the `EngineInterface`, `e` is the typed event payload (such as `e.isReadOnly` for tool checks), and `next` propagates the event down the middleware chain [CHANGELOG.md:7-7](), [mods/README.md:3-6]().
- **Testing Kit**: The testing framework (`claude-code/testing`) runs test suites in an isolated harness using `test`, `describe`, and mock providers (`mock.clock`, `mock.env`, `mock.store`) [mods/README.md:24-79]().

Sources: [CHANGELOG.md:7-7](), [mods/README.md:1-79](), [mods/types/claude-code.d.ts:1-92]()

## Plugin & Mod Integration Points

Mods are first-party plugins bundled directly into the Claude Code binary [mods/README.md:1-6](), implemented as modular hook collections (`sec-default`, `diff`, `telemetry`, `agents-md`) [mods/README.md:8-14]().

- **Noun Contracts**: Mods extend the engine interface (`EngineInterface`) by declaring custom nouns (e.g., `$.telemetry`) via TypeScript declaration files (`types/index.d.ts`), enforcing compile-time type safety across plugin boundaries [mods/README.md:84-108]().
- **Validation**: Plugins undergo static analysis via `claude plugin validate <dir>` prior to loading, checking manifests and hook signatures against `claude-code.d.ts` definitions [mods/types/claude-code.d.ts:1-10]().

Sources: [mods/README.md:1-117](), [mods/types/claude-code.d.ts:1-92]()

---

# Page: Feature Evolution & Release History

# Feature Evolution & Release History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [feed.xml](feed.xml)

</details>



## Purpose and Scope

This document chronicles the development history of Claude Code, documenting major features, enhancements, and architectural changes across releases up to version `2.1.316`. It provides a chronological view of how the system evolved from its initial release to its current state, organized by functional area and version milestone, alongside feed syndication details via `feed.xml`.

For details on the current system architecture, see [System Architecture (1.1)](). For licensing terms, see [License & Security Policy (1.3)](). For GitHub automation workflow history, see [5. GitHub Automation]().

Sources: [CHANGELOG.md:1-53](), [feed.xml:1-52]()

## Version Numbering Scheme & Syndication

Claude Code follows a three-part version numbering scheme: `MAJOR.MINOR.PATCH` (e.g., `2.1.316`). The current release series is `2.1.x`, with patch versions incrementing for bug fixes, features, and improvements [CHANGELOG.md:3-53](). Release channels include:

- **Stable channel**: Production-ready releases recommended for general use.
- **Latest channel**: Bleeding-edge releases with newest features.

Syndication of releases is handled via Atom feed generation (`feed.xml`), which indexes release tags, release notes, and structured HTML entries directly corresponding to `CHANGELOG.md` [feed.xml:1-14](). Recent updates have introduced environment flags like `CLAUDE_CODE_DISABLE_ULTRATHINK`, pooled group budgets for Claude apps gateways, layered policy mode (`managed.policy_mode: layered`), and prompt attack filter input tagging (`guardrail.input_tagging`) [CHANGELOG.md:5-10]().

Sources: [CHANGELOG.md:3-10](), [feed.xml:1-14]()

## Major Version Milestones

The following table summarizes significant releases that introduced major capabilities or architectural changes:

| Version | Release | Key Features |
|---------|---------|--------------|
| **2.1.316** | Current | **Gateway & Subagent Controls**: Added `CLAUDE_CODE_DISABLE_ULTRATHINK`, pooled group budgets (`pooled_budget`), `CLAUDE_CODE_SUBAGENT_EFFORT`, layered gateway policy mode (`managed.policy_mode: layered`), Bedrock guardrail input tagging (`guardrail.input_tagging`), and Opus 4.8 fast mode deprecation [CHANGELOG.md:3-11](). |
| **2.1.304** | Milestone | **Auto-Mode Setup & Mod Security**: Added `/auto-mode-setup`, `decider: "person"` for mod permission checks, `e.isReadOnly` event flags, and `/claude-api managed-agents-secure` [CHANGELOG.md:3-10](). |
| **2.1.284** | Milestone | **Sonnet 5.5 & Gateway Enhancements**: Added `claude-sonnet-5-5` (1M context), auto-mode "Yes, but ask again next time" permissions, gateway spend limit dollar amounts in `/usage`, and `private_key_jwt` cert authentication. |
| **2.1.277** | Milestone | **AGENTS.md & Gateway**: Added `AGENTS.md` project instruction fallback, gateway proxy egress boundary flags, and static header maps for gateway upstreams. |
| **2.1.197** | Previous | **Claude Sonnet 5**: New default model with native 1M-token context window. |

Sources: [CHANGELOG.md:3-11](), [feed.xml:10-21]()

## Feature Evolution Timeline

The following diagram visualizes the transition from natural language intent to specific code entities across recent system updates:

title "Claude Code: Intent to Code Entity Evolution (Natural Language to Code)"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent1["'Turn off the ultrathink keyword'"]
        UserIntent2["'Share a monthly budget across a group'"]
        UserIntent3["'Apply every matching policy layered together'"]
        UserIntent4["'Wrap prompts in Bedrock guardrail input tags'"]
    end

    subgraph "Code Entity Space (System Evolution)"
        DisableUltrathink["CLAUDE_CODE_DISABLE_ULTRATHINK<br/>(v2.1.316)"]
        PooledBudget["pooled_budget<br/>(v2.1.316)"]
        LayeredPolicy["managed.policy_mode: layered<br/>(v2.1.316)"]
        InputTagging["guardrail.input_tagging<br/>(v2.1.316)"]
    end

    UserIntent1 -->|"controlled via"| DisableUltrathink
    UserIntent2 -->|"configured via"| PooledBudget
    UserIntent3 -->|"parsed via"| LayeredPolicy
    UserIntent4 -->|"executed via"| InputTagging
```

Sources: [CHANGELOG.md:5-10](), [feed.xml:15-20]()

## Agent System & Subagent Evolution

### Subagent & Team Coordination
The agent system has evolved to support fine-grained effort control, robust error recovery, and process cleanups:
- **Subagent Effort Configuration**: Added `CLAUDE_CODE_SUBAGENT_EFFORT` to set the effort level subagents run at when nothing else names one, instead of inheriting the session's default effort [CHANGELOG.md:8]().
- **Process Leak Prevention**: Fixed shell commands being left running on macOS and Linux when Claude Code exits by itself (e.g. credential refusal or session archiving) [CHANGELOG.md:12]().
- **Sub-Agent Model Stability**: Fixed sub-agents that inherited a parent sub-agent's model moving to the main model unexpectedly when a background job or message woke them [CHANGELOG.md:22]().

### Session & Context Management
- **Model Fallback Robustness**: Fixed `sonnet`, `opus`, and `haiku` on Vertex AI and Amazon Bedrock showing an error mid-session instead of switching to an older model when the newest is not yet available to the account or region [CHANGELOG.md:17]().
- **Auto-Mode State Integrity**: Fixed cloud sessions and cloud scheduled tasks not being marked as failed when auto mode stopped a turn because the server returned no safety verdict [CHANGELOG.md:24]().

title "Agent State Transitions and Resiliency Flow"
```mermaid
flowchart TD
    subgraph "Agent Execution Space"
        AgentTurn["Agent Turn Execution"]
        SubagentEffort["CLAUDE_CODE_SUBAGENT_EFFORT<br/>(v2.1.316)"]
        ModelFallback["Vertex/Bedrock Model Fallback<br/>(v2.1.316)"]
    end

    subgraph "Process & Lifecycle Space"
        ProcessClean["Shell Process Cleanup on Exit<br/>(v2.1.316)"]
        AutoModeVerdict["Auto-Mode Safety Verdict Check<br/>(v2.1.316)"]
    end

    AgentTurn --> SubagentEffort --> ModelFallback
    AgentTurn --> ProcessClean --> AutoModeVerdict
```

Sources: [CHANGELOG.md:8-24](), [feed.xml:18-35]()

## Tool System & Permissions

### Bash and Shell Tool Robustness
- **Alias & Function Preservation**: Fixed bash aliases with line breaks in their values (except in Git Bash) and functions whose names start with a dash being garbled or lost in the Bash tool's shell [CHANGELOG.md:13]().
- **Script Execution Control**: Fixed bash scripts started from the Bash tool stopping after their first command when `SHELLOPTS` is exported [CHANGELOG.md:14]().
- **PowerShell Hook Integration**: Fixed PowerShell hooks not blocking on exit code 2 when the command begins with a type cast, `param`, `using`, or an attribute [CHANGELOG.md:15]().

### Network and Sandbox Security
- **Restricted Session File Boundaries**: Fixed `--restricted` sessions uploading files from outside working directories when a Read allow rule covered them [CHANGELOG.md:20]().
- **Timeout Hang Fixes**: Fixed Grep and Glob never returning when the search process is killed at the timeout but does not exit (observed on Windows) [CHANGELOG.md:32]().

title "Tool Safety and Validation Flow"
```mermaid
graph TD
    subgraph "Tool & Resource Request Space"
        ToolRequest["Bash Tool Execution / Filesystem Access / Search Query"]
    end

    subgraph "Security and Sanitization Layer"
        ShellSanitizer["Alias & SHELLOPTS Fixes<br/>(v2.1.316)"]
        RestrictedFiles["--restricted Working Directory Bounds<br/>(v2.1.316)"]
        TimeoutHandler["Grep/Glob Timeout Guard<br/>(v2.1.316)"]
    end

    subgraph "Execution Entity Space"
        SecureExecution["Verified Tool / Sandboxed Execution"]
    end

    ToolRequest --> ShellSanitizer
    ToolRequest --> RestrictedFiles
    ToolRequest --> TimeoutHandler
    ShellSanitizer --> SecureExecution
    RestrictedFiles --> SecureExecution
    TimeoutHandler --> SecureExecution
```

Sources: [CHANGELOG.md:13-32](), [feed.xml:23-42]()

## UI/UX, Gateway & Plugin Marketplace Enhancements

### Gateway & Enterprise Policies
- **Pooled Group Budgets**: Added pooled group budgets to the Claude apps gateway: a single monthly budget shared among group members, configured via `pooled_budget` on the spend limits admin API [CHANGELOG.md:6]().
- **Layered Policy Modes**: Added `managed.policy_mode: layered` to the Claude apps gateway, applying every matching policy merged over previous ones rather than stopping at the first match [CHANGELOG.md:9]().
- **Cross-Certificate Handling**: Added `CLAUDE_CODE_DISABLE_LOOPED_CROSS_CERT_DROP` to keep system cross-certificates that certify each other in a loop for specialized private CAs [CHANGELOG.md:7]().

### UI & VS Code Enhancements
- **VS Code Sign-In**: Added sign-in support for Claude apps gateways directly from the VS Code chat panel without requiring an external terminal [CHANGELOG.md:45]().
- **Ultrathink Rendering**: Updated `ultrathink` to run its turn at `xhigh` effort and render in a rainbow style within the chat box in VS Code [CHANGELOG.md:46]().

Sources: [CHANGELOG.md:6-46](), [feed.xml:16-52]()

---

# Page: License & Security Policy

# License & Security Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/init-firewall.sh](.devcontainer/init-firewall.sh)
- [.gitattributes](.gitattributes)
- [.vscode/extensions.json](.vscode/extensions.json)
- [LICENSE.md](LICENSE.md)
- [SECURITY.md](SECURITY.md)

</details>



This page documents the legal licensing terms, security vulnerability reporting procedures, and the technical implementation of security boundaries within Claude Code. It serves as the authoritative reference for how Anthropic protects user data and maintains the integrity of the tool's execution environment.

---

## License

Claude Code is proprietary software owned by Anthropic PBC. All rights are reserved, and usage is subject to Anthropic's commercial terms. [LICENSE.md:1-1]()

**License Statement:**

```
© Anthropic PBC. All rights reserved.
Use is subject to Anthropic's Commercial Terms of Service.
```

The complete legal terms are available at:
- [Commercial Terms of Service](https://www.anthropic.com/legal/commercial-terms)
- [Privacy Policy](https://www.anthropic.com/legal/privacy)

Sources: [LICENSE.md:1-1]()

---

## Security Vulnerability Reporting

Anthropic maintains a formal vulnerability disclosure program (VDP) managed via HackerOne. This program provides a structured channel for security researchers to report potential vulnerabilities in good faith. [SECURITY.md:1-12]()

### Reporting Process

The reporting workflow is centralized through HackerOne to ensure that every submission is triaged by the Anthropic security team. [SECURITY.md:8-12]()

Title: Vulnerability Submission Flow
```mermaid
graph TD
    subgraph "External_Researcher"
        IdentifyPotentialVulnerability["Identify Potential Vulnerability"] --> ValidateReproductionSteps["Validate Reproduction Steps"]
    end

    subgraph "HackerOne_Platform"
        ValidateReproductionSteps --> HackerOneAnthropic["hackerone.com/anthropic"]
        HackerOneAnthropic --> SubmitVulnerabilityReportViaForm["Submit Vulnerability Report Via Form"]
    end

    subgraph "Anthropic_Security_Response"
        SubmitVulnerabilityReportViaForm --> TriageAndValidation["Triage And Validation"]
        TriageAndValidation --> RemediationAndFix["Remediation And Fix"]
        RemediationAndFix --> DisclosureIfApplicable["Disclosure If Applicable"]
    end
```

Sources: [SECURITY.md:1-12]()

### HackerOne Integration Details

| Component | Specification |
|-----------|---------------|
| **Platform** | HackerOne |
| **Program Scope** | Claude Code CLI, associated APIs, and core dependencies |
| **Submission Form** | [Report a Vulnerability](https://hackerone.com/4f1f16ba-10d3-4d09-9ecc-c721aad90f24/embedded_submissions/new) |
| **Guidelines** | Defined at [hackerone.com/anthropic](https://hackerone.com/anthropic) |

Sources: [SECURITY.md:8-12]()

---

## Security Architecture & Data Flow

Claude Code implements a defense-in-depth strategy, combining application-level permission checks with OS-level isolation in specialized environments like DevContainers.

### Technical Security Controls

The system relies on several key components to maintain a secure execution environment:

1. **Permission System**: Controls which tools the agent can execute.
2. **Sandbox Environment**: Provides an isolated shell environment to prevent unauthorized access to the host system.
3. **Network Firewall**: Restricts egress traffic to a set of pre-approved domains via `iptables` and `ipset` managed by [.devcontainer/init-firewall.sh:41-116]() and configured in [.devcontainer/Dockerfile:20-22]().

Title: Data Flow and Security Boundaries
```mermaid
graph LR
    subgraph "User_Workspace"
        FileSystem["FileSystem"]
        EnvironmentVariables["EnvironmentVariables"]
    end

    subgraph "Claude_Code_Process"
        AgentLoop["AgentLoop"]
        ToolRegistry["ToolRegistry"]
        ManagedSettings["ManagedSettings"]
    end

    subgraph "Isolation_Layer"
        Firewall["Firewall: init-firewall.sh"]
        BashSandbox["BashSandbox"]
    end

    subgraph "External_Services"
        AnthropicAPI["AnthropicAPI"]
        WhitelistedDomains["WhitelistedDomains"]
    end

    AgentLoop -->|1. Request Tool| ToolRegistry
    ToolRegistry -->|2. Check Config| ManagedSettings
    ManagedSettings -->|3. Permission Result| ToolRegistry
    ToolRegistry -->|4. Execute| BashSandbox
    BashSandbox -->|5. Network Request| Firewall
    Firewall -->|6. Allow/Deny via iptables| WhitelistedDomains
    AgentLoop -->|7. Send Context| AnthropicAPI

    FileSystem -.->|Read/Write| ToolRegistry
```

Sources: [.devcontainer/Dockerfile:85-91](), [.devcontainer/init-firewall.sh:41-116]()

### Container-Level Security

For developers using the provided DevContainer environment, security is enforced at the network layer using `iptables` and `ipset`. [.devcontainer/Dockerfile:20-21](), [.devcontainer/devcontainer.json:12-15]()

| File/Entity | Role | Implementation Detail |
|-------------|------|-----------------------|
| [.devcontainer/init-firewall.sh:106-119]() | Network Enforcement | Configures `iptables` rules to block all egress by default except for specific UID/GIDs and whitelisted IPs. |
| [.devcontainer/init-firewall.sh:41-90]() | Domain Whitelisting | Used by `init-firewall.sh` to efficiently manage sets of allowed IP addresses for GitHub, npm, and Anthropic. |
| [.devcontainer/Dockerfile:89-90]() | Privilege Escalation | Allows the `node` user to run the firewall initialization script without a password. |

Sources: [.devcontainer/Dockerfile:20-21](), [.devcontainer/Dockerfile:85-91](), [.devcontainer/init-firewall.sh:41-119](), [.devcontainer/devcontainer.json:12-15]()

---

## Development Environment Hardening

The `Dockerfile` used for Claude Code development includes several security-focused configurations to ensure a reproducible and restricted environment. [.devcontainer/Dockerfile:1-91]()

### Dockerfile Security Features

* **Non-Root Execution**: The environment defaults to the `node` user (UID 1000) rather than `root` to limit the impact of potential shell escapes. [.devcontainer/Dockerfile:57-58]()
* **Controlled Pathing**: Global npm packages are restricted to `/usr/local/share/npm-global` with specific ownership to prevent unauthorized global binary modification. [.devcontainer/Dockerfile:31-32](), [.devcontainer/Dockerfile:61-62]()
* **Environment Transparency**: The `DEVCONTAINER=true` variable is set to allow the application to detect it is running in a restricted environment and adjust security defaults accordingly. [.devcontainer/Dockerfile:42-43]()
* **Audit Logging**: Bash history is persisted to `/commandhistory/.bash_history` using `PROMPT_COMMAND='history -a'` to maintain an immutable audit trail of commands executed within the container. [.devcontainer/Dockerfile:37-40]()

Title: Container Build & Tooling
```mermaid
graph TD
    NodeBaseImage["NodeBaseImage: node:20"] --> AptInstall["AptInstall: RUN apt-get install iptables ipset gh git dnsutils aggregate"]
    AptInstall --> HistorySetup["HistorySetup: RUN mkdir commandhistory touch bash_history"]
    HistorySetup --> Permissions["Permissions: RUN mkdir workspace .claude chown node"]
    Permissions --> FirewallCopy["FirewallCopy: COPY init-firewall.sh usr_local_bin_init_firewall_sh"]
    FirewallCopy --> SudoConfig["SudoConfig: RUN echo node ALL NOPASSWD init-firewall.sh"]
    SudoConfig --> UserSwitch["UserSwitch: USER node"]
    
    subgraph "Security_Hardening"
        AptInstall
        HistorySetup
        FirewallCopy
        SudoConfig
        UserSwitch
    end
```

Sources: [.devcontainer/Dockerfile:1-91]()

---

## Summary of Security Policies

| Policy Area | Technical Enforcement | Reference |
|-------------|-----------------------|-----------|
| **Vulnerability Disclosure** | HackerOne VDP | [SECURITY.md:1-12]() |
| **Network Egress** | `iptables` + `ipset` in DevContainer | [.devcontainer/init-firewall.sh:1-136](), [.devcontainer/Dockerfile:20-22]() |
| **System Access** | Non-root `node` user in Docker | [.devcontainer/Dockerfile:57-58]() |
| **Privilege Management** | `sudoers` restricted to `init-firewall.sh` | [.devcontainer/Dockerfile:89-90]() |
| **File Integrity** | `.gitattributes` enforcing `eol=lf` | [.gitattributes:1-2]() |
| **Auditability** | Persistent Bash history in `/commandhistory/` | [.devcontainer/Dockerfile:37-40]() |

Sources: [.devcontainer/Dockerfile:1-91](), [.devcontainer/init-firewall.sh:1-136](), [SECURITY.md:1-12](), [.gitattributes:1-2]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [demo.gif](demo.gif)
- [plugins/README.md](plugins/README.md)

</details>



This document provides a practical guide for end users of Claude Code, covering the essential concepts and workflows needed for daily usage [README.md:7-9](). It explains how to interact with Claude Code, manage sessions, configure permissions, and leverage its agentic capabilities to enhance your coding workflow [README.md:7-9]().

As a parent page, this guide offers a high-level overview of user-facing components. For detailed instructions, please refer to the child pages:
- For installation methods across operating systems, see [Installation & Setup](#2.1).
- For settings files and enterprise configuration, see [Configuration Management](#2.2).
- For slash commands and interaction modes, see [CLI Commands & Interaction Modes](#2.3).
- For session lifecycle and transcripts, see [Session Management](#2.4).
- For bug reporting and feedback channels, see [Providing Feedback & Reporting Issues](#2.5).

Sources: [README.md:7-9]()

## Core Concepts

### What is Claude Code?

Claude Code is an agentic coding tool that lives in your terminal, understands your codebase, and helps you code faster by executing routine tasks, explaining complex code, and handling git workflows through natural language commands [README.md:7-9](). It functions as a stateful agent capable of using tools to interact with your local environment.

### Sessions & Configuration

A session represents a continuous conversation with Claude Code, maintaining full conversation history, working directory context, active configuration settings, and permission rules [README.md:7-9](). Users can extend functionality by installing plugins that introduce custom slash commands, specialized agents, hooks, and MCP servers [plugins/README.md:5-7]().

Sources: [README.md:7-9](), [plugins/README.md:5-7]()

## User Interaction & Configuration Flows

The following diagrams illustrate how user inputs and configuration parameters bridge natural language and settings spaces to underlying code entities and subsystems.

**Natural Language to Code Entity Space**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserInput["UserInput"]
        MainAgent["MainAgent Loop"]
        SubAgent["SubAgent TaskTool"]
        TerminalUI["TerminalUI ScreenReader"]
    end

    subgraph "Code Entity Space"
        ToolRouter["ToolRouter Dispatcher"]
        BashTool["BashTool Sandbox"]
        FileRead["FileReadTool"]
        FileWrite["FileWriteTool EditTool"]
        MCPClient["MCPClient Integration"]
        
        FileSystem["FileSystem Local"]
        Shell["Terminal Shell"]
    end

    UserInput --> TerminalUI
    TerminalUI --> MainAgent
    MainAgent --> ToolRouter
    MainAgent -- "Spawns via Task tool" --> SubAgent
    SubAgent --> ToolRouter
    
    ToolRouter --> BashTool
    ToolRouter --> FileRead
    ToolRouter --> FileWrite
    ToolRouter --> MCPClient
    
    BashTool --> Shell
    FileRead --> FileSystem
    FileWrite --> FileSystem
    
    Shell -.->|Output| MainAgent
    FileSystem -.->|Content| MainAgent
```
Sources: [README.md:7-9]()

**Configuration Hierarchy to Enterprise Settings Space**
```mermaid
graph TB
    subgraph "Natural Language & User Space"
        UserConfig["UserCLIConfig /config"]
        SettingsJson["settings.json Local"]
    end

    subgraph "Code Entity Space"
        ManagedSettings["ManagedSettingsLoader"]
        SettingsResolver["SettingsHierarchyResolver"]
        PermissionEnforcer["PermissionEnforcer Engine"]
        SandboxPolicy["SandboxPolicyValidator"]
        
        SystemStorage["Enterprise MDM Registry / plist"]
    end

    UserConfig --> SettingsResolver
    SettingsJson --> SettingsResolver
    SystemStorage --> ManagedSettings
    ManagedSettings --> SettingsResolver
    
    SettingsResolver --> PermissionEnforcer
    SettingsResolver --> SandboxPolicy
    
    PermissionEnforcer -.->|Rule Application| ToolRouter["ToolRouter Dispatcher"]
    SandboxPolicy -.->|Constraint Check| BashTool["BashTool Sandbox"]
```
Sources: [README.md:7-9](), [plugins/README.md:25-27]()

## Child Pages & Detailed Guides

### 2.1 Installation & Setup
Claude Code can be installed on macOS, Linux, and Windows using recommended shell scripts, Homebrew, or WinGet, while legacy npm installations are deprecated [README.md:14-44](). For step-by-step instructions and troubleshooting, see [Installation & Setup](#2.1).

Sources: [README.md:14-44]()

### 2.2 Configuration Management
Claude Code uses a layered settings hierarchy spanning managed settings files, user configurations, and project-local settings [plugins/README.md:25-27](). For configuration schemas and deployment examples, see [Configuration Management](#2.2).

Sources: [plugins/README.md:25-27]()

### 2.3 CLI Commands & Interaction Modes
Interactions are driven by natural language and augmented with slash commands to control session parameters, manage context windows, and inspect code diffs [README.md:7-9](). For a full command reference, see [CLI Commands & Interaction Modes](#2.3).

Sources: [README.md:7-9]()

### 2.4 Session Management
Session state, conversation history, and working directory contexts are automatically persisted to disk [README.md:7-9](). Users can resume past workflows using session management tools [README.md:7-9](). For details on transcript storage and lifecycle management, see [Session Management](#2.4).

Sources: [README.md:7-9]()

### 2.5 Providing Feedback & Reporting Issues
To report bugs, submit feedback, or share telemetry data with the development team, users can invoke the interactive `/bug` command or submit issues through GitHub [README.md:52-54](). For more information on reporting guidelines, see [Providing Feedback & Reporting Issues](#2.5).

Sources: [README.md:52-54]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [demo.gif](demo.gif)
- [plugins/README.md](plugins/README.md)

</details>



This page details the installation procedures, runtime requirements, containerized execution environments, and initial setup workflows for Claude Code across macOS, Linux, and Windows. It covers script-based installers, package managers (Homebrew and WinGet), deprecated npm channels, containerized devcontainers with strict firewall policies, authentication initialization, and configuration directory bindings.

---

## Purpose and Scope

Claude Code is an agentic coding tool designed to operate within terminal environments, integrating directly with project repositories and git workflows [README.md:7-7](). This document provides technical instructions for provisioning the environment, verifying dependencies, executing native installers, configuring container sandboxes, and establishing authenticated user sessions.

Sources: `[README.md:7-7]()`

---

## Prerequisites and System Requirements

Claude Code execution depends on a standard JavaScript runtime environment and platform-specific shell utilities.

| Requirement | Minimum Version | Technical Notes |
|------------|----------------|-----------------|
| Node.js | 18+ | Required runtime for all installation vectors [README.md:3-3]() |
| Operating System | macOS, Linux, Windows | Supported via native distribution scripts and package managers [README.md:21-39]() |
| Shell Environment | `zsh`, `bash`, PowerShell | Execution contexts for interactive and headless CLI operations [README.md:21-34]() |

Sources: `[README.md:3-3]`, `[README.md:21-39]`

---

## Installation Methods by Platform

Claude Code provides platform-specific installation scripts and package manager integrations. Direct npm installation is deprecated in favor of native binary installers [README.md:14-17]().

### Installation Path Selection

Title: "Installation Path Selection"
```mermaid
graph TD
    Start["SelectInstallationMethod"]
    Platform{"OperatingSystem"}
    MacOS["macOS"]
    Linux["Linux"]
    Windows["Windows"]
    MacRecommended["curl-install-sh"]
    MacBrew["brew-install-cask"]
    MacNPM["npm-install-global"]
    LinuxRecommended["curl-install-sh"]
    LinuxNPM["npm-install-global"]
    WinRecommended["irm-install-ps1"]
    WinWinGet["winget-install"]
    WinNPM["npm-install-global"]
    Deprecated["DeprecatedChannel"]

    Start --> Platform
    Platform -->|macOS| MacOS
    Platform -->|Linux| Linux
    Platform -->|Windows| Windows
    MacOS --> MacRecommended
    MacOS --> MacBrew
    MacOS --> MacNPM
    Linux --> LinuxRecommended
    Linux --> LinuxNPM
    Windows --> WinRecommended
    Windows --> WinWinGet
    Windows --> WinNPM
    MacNPM --> Deprecated
    LinuxNPM --> Deprecated
    WinNPM --> Deprecated
```
Sources: `[README.md:19-44]()`

### macOS and Linux Provisioning

For Unix-like environments, shell script execution or Homebrew casks are the primary distribution channels [README.md:21-29]():

- **Shell Script Installer:**
  ```bash
  curl -fsSL https://claude.ai/install.sh | bash
  ```
- **Homebrew Cask:**
  ```bash
  brew install --cask claude-code
  ```
- **Deprecated npm Channel:**
  ```bash
  npm install -g @anthropic-ai/claude-code
  ```

Sources: `[README.md:21-44]()`

### Windows Provisioning

For Windows hosts, PowerShell execution or WinGet package manager deployments are recommended [README.md:31-39]():

- **PowerShell Installer:**
  ```powershell
  irm https://claude.ai/install.ps1 | iex
  ```
- **WinGet Package Manager:**
  ```powershell
  winget install Anthropic.ClaudeCode
  ```

Sources: `[README.md:31-39]()`

---

## Containerized & Sandbox Setup (DevContainer)

For isolated and reproducible development environments, Claude Code provides a complete DevContainer configuration built on a Node.js base image with strict network egress controls.

- **Dockerfile Configuration:** Sets up system dependencies, creates the non-root user, configures global npm prefix paths, installs `git-delta`, and installs the `@anthropic-ai/claude-code` package globally [README.md:43-43]().
- **Network Firewall Initialization:** The initialization scripts establish default drop policies for input, forward, and output traffic, and whitelist approved domains (`registry.npmjs.org`, `api.anthropic.com`) via network filter rules.
- **Container Orchestration & Mounts:** Container configuration files mount persistent named volumes for command history and configuration storage (`~/.claude`).

Sources: `[README.md:43-43]()`

---

## Post-Installation Setup & Authentication

Upon initial execution, the CLI establishes configuration contexts and prompts for authentication credentials, reading and writing state to configuration stores.

### CLI Initialization and Authentication Flow

Title: "CLI Initialization and Authentication Flow"
```mermaid
graph TB
    subgraph "Natural Language Space"
        User["UserInitiatesLogin"]
        RunCmd["RunClaudeCommand"]
        AuthAction["AuthorizeOAuthInBrowser"]
        ModelChoice["SelectModelInConfig"]
    end

    subgraph "Code Entity Space"
        CLI["claudeBinaryExecutable"]
        LoginCmd["LoginCommandHandler"]
        Settings["settingsJsonFile"]
        OAuthToken["CLAUDE_CODE_OAUTH_TOKEN"]
    end

    User --> RunCmd
    RunCmd --> CLI
    CLI --> LoginCmd
    LoginCmd --> AuthAction
    AuthAction --> OAuthToken
    OAuthToken --> Settings
    CLI --> ModelChoice
    ModelChoice --> Settings
```
Sources: `[README.md:46-46]()`

### Session Startup & Settings Resolution Flow

Title: "Session Startup and Settings Resolution Flow"
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserStart["StartCodingSession"]
        RequestResume["ResumePreviousSession"]
    end

    subgraph "Code Entity Space"
        ConfigDir["CLAUDE_CONFIG_DIR"]
        ClaudeJson["claudeJsonStore"]
        EnvLoad["EnvironmentVariableResolver"]
        InitEngine["EngineInitialization"]
    end

    UserStart --> ConfigDir
    RequestResume --> ClaudeJson
    ConfigDir --> EnvLoad
    ClaudeJson --> EnvLoad
    EnvLoad --> InitEngine
```
Sources: `[README.md:46-46]()`

### Environment Overrides & Configuration

Users may define specific runtime behavior using environment variables:
- `CLAUDE_CODE_OAUTH_TOKEN`: Overrides the default stored OAuth credential.
- `CLAUDE_CONFIG_DIR`: Specifies a non-default path for storing application configuration and history (`~/.claude` by default).
- `ANTHROPIC_BASE_URL`: Directs API requests to custom gateway endpoints.
- `NODE_OPTIONS`: Controls Node.js memory allocations.

Sources: `[README.md:46-46]()`

---

## Launching and Verifying Sessions

Navigate to a target workspace directory and invoke the binary to start an interactive session [README.md:46-46]().

### Verification and Diagnostic Commands

- `/model`: Interactively select or inspect the active model.
- `/doctor`: Evaluates local configuration integrity and network domain lists.
- `/bug`: Triggers the embedded telemetry and feedback interface [README.md:52-54]().

Sources: `[README.md:46-54]()`

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mdm/README.md](examples/mdm/README.md)
- [examples/settings/README-hipaa.md](examples/settings/README-hipaa.md)
- [examples/settings/README.md](examples/settings/README.md)
- [examples/settings/managed-mcp-hipaa.json](examples/settings/managed-mcp-hipaa.json)
- [examples/settings/settings-bash-sandbox.json](examples/settings/settings-bash-sandbox.json)
- [examples/settings/settings-hipaa.json](examples/settings/settings-hipaa.json)
- [examples/settings/settings-lax.json](examples/settings/settings-lax.json)
- [examples/settings/settings-strict.json](examples/settings/settings-strict.json)

</details>



## Purpose and Scope

This page documents the configuration management architecture of Claude Code, detailing the settings hierarchy (`managed-settings.json`, `settings.json`, `settings.local.json`), enterprise policy enforcement mechanisms, permission configurations, sandboxing rules, and compliant deployment profiles such as the HIPAA and strict security examples located in `examples/settings/` and `examples/mdm/`.

Sources: [examples/settings/README.md:1-5](), [examples/mdm/README.md:1-5]()

## Settings Hierarchy & Data Flow

The configuration system processes settings through a multi-tier cascade, merging options from organization-wide enterprise controls down to local developer overrides. Enterprise-managed settings sit at the top of the precedence order and cannot be overridden by users.

```mermaid
graph TD
    Enterprise["managed-settings.json"] --> User["settings.json"]
    User --> Project[".claude/settings.json"]
    Project --> Local["settings.local.json"]
    Enterprise -.->|"Enforces"| Rule1["allowManagedPermissionRulesOnly"]
    Enterprise -.->|"Enforces"| Rule2["allowManagedHooksOnly"]
    Enterprise -.->|"Enforces"| Rule3["strictKnownMarketplaces"]
```
Sources: [examples/settings/README.md:5-6](), [examples/settings/settings-strict.json:12-14](), [examples/mdm/README.md:24-24]()

### File Locations

| Level | Unix/Linux/macOS | Windows | Scope |
|-------|------------------|---------|-------|
| **Enterprise (Managed)** | `~/.config/claude/managed-settings.json` | `%APPDATA%\ClaudeCode\managed-settings.json` or `C:\Program Files\ClaudeCode\` | Organization-wide constraints [examples/settings/README.md:3-5](), [examples/mdm/README.md:15-18]() |
| **User** | `~/.config/claude/settings.json` | `%APPDATA%\ClaudeCode\settings.json` | Per-user preferences [examples/settings/README.md:5-6]() |
| **Project** | `.claude/settings.json` | `.claude\settings.json` | Repository-specific [examples/settings/README.md:5-6]() |
| **Local** | `settings.local.json` | `settings.local.json` | Testing/development overrides [examples/settings/README.md:26-26]() |

Sources: [examples/settings/README.md:3-6](), [examples/settings/README.md:26-26](), [examples/mdm/README.md:15-18]()

### Policy Enforcement Mechanisms

Enterprise configuration files apply strict overrides to lock down developer environments:

- **`allowManagedPermissionRulesOnly`**: When set to `true`, any `allow`, `ask`, or `deny` rules defined in user or project settings are ignored [examples/settings/settings-strict.json:12]().
- **`allowManagedHooksOnly`**: When set to `true`, only hooks defined in the managed configuration execute; user and project hooks are blocked [examples/settings/settings-strict.json:13]().
- **`strictKnownMarketplaces`**: Restricts the CLI to only install plugins from an approved list of marketplace URLs [examples/settings/settings-strict.json:14](), [examples/settings/settings-lax.json:5]().
- **`disableBypassPermissionsMode`**: When set to `"disable"`, prevents users from using flags like `--dangerously-skip-permissions` [examples/settings/settings-lax.json:3-4]().

Sources: [examples/settings/settings-strict.json:12-14](), [examples/settings/settings-lax.json:3-5]()

## Permission Configuration

Permissions determine the autonomy level granted to the agent during execution. Each tool call evaluates against the merged permission rules.

### Permission Modes

1. **`allow`**: The tool executes automatically without prompting the user.
2. **`ask`**: The user interface prompts the user to approve or deny the action [examples/settings/settings-strict.json:4-6]().
3. **`deny`**: The tool call is immediately rejected, returning a failure context to the agent [examples/settings/settings-strict.json:7-10](), [examples/settings/settings-hipaa.json:18-48]().

Sources: [examples/settings/settings-strict.json:2-11](), [examples/settings/settings-hipaa.json:17-50]()

## Sandbox Configuration

The `sandbox` block primarily targets the `Bash` tool to restrict file access, network traffic, and environment variable leakage [examples/settings/README.md:27-27](), [examples/settings/settings-bash-sandbox.json:3-17](). In high-assurance environments like HIPAA configurations, sandboxing enforces strict filesystem deny rules and explicit credential protections [examples/settings/settings-hipaa.json:65-128]().

### Sandbox Architecture & Code Entities

```mermaid
graph TB
    Config["settings-bash-sandbox.json"] --> SB["sandbox.enabled"]
    SB --> Net["sandbox.network"]
    SB --> FS["sandbox.filesystem"]
    SB --> Cred["sandbox.credentials"]
    Net --> Domains["allowedDomains"]
    Net --> Sockets["allowUnixSockets"]
    FS --> DenyW["denyWrite"]
    Cred --> EnvDeny["envVars"]
```
Sources: [examples/settings/settings-bash-sandbox.json:1-18](), [examples/settings/settings-hipaa.json:65-128]()

### Configuration Options

- **`enabled`**: Toggles the execution sandbox [examples/settings/settings-bash-sandbox.json:4]().
- **`autoAllowBashIfSandboxed`**: When `false`, bash commands do not automatically bypass approval even inside the sandbox [examples/settings/settings-bash-sandbox.json:5]().
- **`allowUnsandboxedCommands`**: When `false`, blocks execution of any command that cannot be successfully wrapped inside the sandbox [examples/settings/settings-bash-sandbox.json:6](), [examples/settings/settings-hipaa.json:68]().
- **`network.allowedDomains`**: Defines an explicit domain allowlist for sandboxed processes [examples/settings/settings-strict.json:22](), [examples/settings/settings-hipaa.json:123-127]().
- **`credentials.envVars`**: Explicitly blocks sensitive environment variables (such as `AWS_ACCESS_KEY_ID`, `GITHUB_TOKEN`, `ANTHROPIC_API_KEY`) from being accessed inside sandboxed execution [examples/settings/settings-hipaa.json:102-120]().

Sources: [examples/settings/settings-bash-sandbox.json:3-17](), [examples/settings/settings-hipaa.json:65-128]()

## Example Settings Profiles

The `examples/settings/` directory provides baseline configurations for various security models.

### Lax Configuration (`settings-lax.json`)
A baseline configuration preventing standard security bypasses while maintaining developer flexibility:
- **Security**: Disables `--dangerously-skip-permissions` [examples/settings/settings-lax.json:3-4]().
- **Marketplace**: Restricts known marketplaces [examples/settings/settings-lax.json:5]().

Sources: [examples/settings/README.md:15-16](), [examples/settings/settings-lax.json:1-6]()

### Strict Configuration (`settings-strict.json`)
Designed for high-security environments enforcing strict organization-wide control:
- **Tools**: Denies web fetch and search capabilities and requires approval for the `Bash` tool [examples/settings/settings-strict.json:4-10]().
- **Lockdown**: Enforces `allowManagedPermissionRulesOnly` and `allowManagedHooksOnly` [examples/settings/settings-strict.json:12-13]().

Sources: [examples/settings/README.md:18-20](), [examples/settings/settings-strict.json:1-28]()

### Bash Sandbox Configuration (`settings-bash-sandbox.json`)
Enforces strict environment isolation for command-line shell execution:
- **Enforcement**: Enables the sandbox and rejects unsandboxed commands [examples/settings/settings-bash-sandbox.json:4-6]().
- **Control**: Restricts permission rules to enterprise-managed definitions [examples/settings/settings-bash-sandbox.json:2]().

Sources: [examples/settings/README.md:21-21](), [examples/settings/settings-bash-sandbox.json:1-18]()

### HIPAA Configuration (`settings-hipaa.json`)
Tailored for environments requiring strict local data retention, egress filtering, and credential isolation:
- **Provider Restriction**: Forces authentication via `claudeai`, locks the organization UUID (`forceLoginOrgUUID`), and restricts providers to `anthropic` [examples/settings/settings-hipaa.json:2-4]().
- **Data Protection**: Denies access to sensitive credential paths (`~/.ssh`, `~/.aws`, `~/.git-credentials`, `.netrc`) and blocks environment tokens [examples/settings/settings-hipaa.json:24-47](), [examples/settings/settings-hipaa.json:102-120]().
- **Telemetry & Exporter Routing**: Configures OpenTelemetry (OTEL) exporters to route through internal enterprise collectors and enforces strict proxy configurations [examples/settings/settings-hipaa.json:130-151]().

Sources: [examples/settings/README-hipaa.md:1-24](), [examples/settings/settings-hipaa.json:1-152]()

## MDM Deployment Options

Enterprise configurations can be distributed across fleets using standard Mobile Device Management (MDM) platforms:

| File | Use with |
| :--- | :--- |
| `managed-settings.json` | Any platform. Deploy to system config directories [examples/mdm/README.md:15](). |
| `macos/com.anthropic.claudecode.plist` | Jamf or Iru (Kandji) **Custom Settings** payload (Preference domain: `com.anthropic.claudecode`) [examples/mdm/README.md:16](). |
| `macos/com.anthropic.claudecode.mobileconfig` | Full configuration profile for local testing or comprehensive MDM imports [examples/mdm/README.md:17](). |
| `windows/Set-ClaudeCodePolicy.ps1` | Intune **Platform scripts** (writes `managed-settings.json` to `C:\Program Files\ClaudeCode\`) [examples/mdm/README.md:18](). |
| `windows/ClaudeCode.admx` | Group Policy or Intune **Import ADMX** (writes to `HKLM\SOFTWARE\Policies\ClaudeCode\Settings`) [examples/mdm/README.md:19](). |

Sources: [examples/mdm/README.md:1-20]()

---

# Page: CLI Commands & Interaction Modes

# CLI Commands & Interaction Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [feed.xml](feed.xml)

</details>



## Purpose & Scope

This document provides a technical reference for the command-line interface (CLI) of Claude Code, detailing interaction patterns, slash commands, execution modes, and underlying system routines. It covers the mechanisms by which users provide instructions—ranging from natural language prompts to structured slash commands—and how the system resolves these into tool calls, configuration changes, or session state transitions.

Sources: [CHANGELOG.md:3-9](), [CHANGELOG.md:30-41]()

---

## Command Invocation Mechanisms

Claude Code operates through primary input vectors: Slash Commands, CLI Startup Flags, Keyboard Shortcuts, and Remote Control integrations.

### Slash Commands

Slash commands are internal CLI directives processed by the terminal input handler before being dispatched to the language model or execution engine. They allow users to control the agent's environment, manage sessions, and interact with plugins.

- **Built-in commands**: Hardcoded core CLI directives (e.g., `/model`, `/compact`, `/config`, `/diff`, `/rate-limit-options`) [CHANGELOG.md:3-9]().
- **Specialized Workflows**: Advanced configuration scripts like `/auto-mode-setup`, `/claude-api managed-agents-secure`, and `/effort` level controls [CHANGELOG.md:8-9](), [CHANGELOG.md:37-37]().
- **Plugin commands**: Dynamically registered by installed plugins or mods via registration hooks [CHANGELOG.md:39-40]().
- **Issue Reporting**: Commands like `/bug` for direct telemetry and issue reporting within the terminal [CHANGELOG.md:3-9]().

### CLI Flags (Startup)

Startup flags modify the behavior and constraints of the `claude` process at launch.

| Flag | Description | Technical Detail |
|------|-------------|------------------|
| `--resume` | Resume session | Restores previous conversation state and handles interrupted or malformed tool calls [CHANGELOG.md:11-19]() |
| `--continue` | Resume recent | Resumes the most recent remote control or terminal session [CHANGELOG.md:5-8]() |
| `--tools` | Tool whitelist/blacklist | Controls available runtime tools at startup [CHANGELOG.md:33-33]() |
| `--debug` | Debug mode | Enables verbose internal logging for diagnostic evaluation [CHANGELOG.md:33-33]() |
| `--disable-slash-commands` | Security lockdown | Disables dynamic command parsing and execution vectors [CHANGELOG.md:33-33]() |

Sources: [CHANGELOG.md:3-33]()

---

## Core Built-In & Plugin Commands

### Session & Environment Management

| Command | Description | Implementation Details |
|---------|-------------|------------------------|
| `/resume` | Resume session | Restores session state; fixed to prevent history leaks between connected sessions [CHANGELOG.md:11-19]() |
| `/compact` | Manage context | Triggers context compaction to strip excessive payload. Includes secondary compaction fallback if the first pass exceeds token thresholds [CHANGELOG.md:16-16]() |
| `/mcp` | MCP server management | Supports subcommands like `/mcp reconnect all` to retry failed or unauthenticated MCP server connections simultaneously [CHANGELOG.md:10-21]() |
| `/diff` | Uncommitted changes | Opens the session diff pane, rendering file hunks and tracking uncommitted workspace modifications. Optimized for large repositories with reduced git calls [CHANGELOG.md:40-40]() |
| `/auto-mode-setup` | Guided setup | Reads project files and recent sessions to configure auto-mode parameters for your specific environment [CHANGELOG.md:8-8]() |
| `/effort` | Effort level | Adjusts reasoning depth dynamically (e.g., `/effort status`, `/effort ultracode`) [CHANGELOG.md:37-37]() |
| `/model <id>` | Model selection | Switches active model, validating against known IDs and issuing warnings if a model is unrecognized by the current version [CHANGELOG.md:30-30]() |

Sources: [CHANGELOG.md:8-41]()

---

## Command Architecture & Data Flow

This diagram bridges the Natural Language/Terminal Input Space to the Code Entity Space, showing how input streams route through terminal handlers and command registries to specific core execution modules.

```mermaid
graph TD
    TerminalInput["TerminalInput:UserStream"] --> TerminalHandler["TerminalHandler:onData()"]
    TerminalHandler -- "Slash Command" --> CommandRegistry["CommandRegistry:execute()"]
    TerminalHandler -- "Standard Text" --> Agent["Agent:nextTurn()"]
    
    subgraph "Command Resolution Space"
        CommandRegistry --> ConfigCommand["ConfigCommand:updateSettings()"]
        CommandRegistry --> DiffCommand["DiffMod:register()"]
        CommandRegistry --> AutoModeSetup["AutoModeSetupCommand:analyzeProject()"]
    end
    
    subgraph "Agent Execution Space"
        Agent --> BashTool["BashTool:run()"]
        Agent --> TaskTool["TaskTool:spawnSubagent()"]
        Agent --> FileWriteTool["FileWriteTool:applyChange()"]
    end

    ConfigCommand --> SettingsFile["settings.json / managed-settings.json"]
    DiffCommand --> PaneState["PaneModel:renderPane()"]
    BashTool --> BashSandbox["BashSandbox:execute()"]
    TaskTool --> SubagentSession["SubagentSession:spawn()"]
```
Sources: [CHANGELOG.md:3-46]()

---

## Interaction Modes

### 1. Interactive TUI Mode
The primary terminal interface featuring a status line, busy spinners, and real-time streaming output.
- **Visual Feedback**: Real-time status indicators display token spend limits and rate-limit details (e.g., `"$271.40 / $500.00 spent this month"`) [CHANGELOG.md:7-7]().
- **Selection Menus**: Enhanced picker dialogs with responsive tab bars and navigation logic [CHANGELOG.md:30-31]().

### 2. Auto Mode
Claude executes permitted commands automatically based on user configuration and tool policies.
- **Prompt Safeguards**: Includes interactive permission checks (such as `"Yes, but ask again next time"` prompts for reads outside working directories) [CHANGELOG.md:6-6]().
- **Policy Enforcement**: Pre-approves tools only from verified Anthropic sources or explicitly managed settings [CHANGELOG.md:39-39]().

### 3. Remote Control & Integration Runners
Allows Claude Code to be driven from remote environments, IDE extensions, or automated CI/CD pipelines.
- **Input Streams**: Processes structured JSON streams and remote control event hooks [CHANGELOG.md:23-25]().

Sources: [CHANGELOG.md:6-46]()

---

## Interaction State Machine

This diagram maps operational session states to their underlying code execution components, tracing lifecycle transitions from idle input to model response and tool adjudication.

```mermaid
stateDiagram-v2
    state "IDLE" as IDLE
    state "API_REQUEST" as API_REQUEST
    state "STREAMING" as STREAMING
    state "TOOL_VALIDATION" as TOOL_VALIDATION
    state "AUTO_CLASSIFIER" as AUTO_CLASSIFIER
    state "TOOL_EXECUTION" as TOOL_EXECUTION
    state "PERMISSION_PROMPT" as PERMISSION_PROMPT
    state "REMOTE_SESSION" as REMOTE_SESSION

    [*] --> IDLE
    
    IDLE --> API_REQUEST : "UserInput / Slash Command"
    API_REQUEST --> STREAMING : "Agent:nextTurn() starts"
    
    STREAMING --> TOOL_VALIDATION : "ToolSystem:checkPermission()"
    TOOL_VALIDATION --> AUTO_CLASSIFIER : "AutoModeClassifier:evaluate()"
    AUTO_CLASSIFIER --> TOOL_EXECUTION : "Approved (Sandbox/Safe)"
    AUTO_CLASSIFIER --> PERMISSION_PROMPT : "Requires manual approval"
    
    PERMISSION_PROMPT --> TOOL_EXECUTION : "User allows"
    PERMISSION_PROMPT --> IDLE : "User denies"
    
    TOOL_EXECUTION --> API_REQUEST : "Result sent to model"
    STREAMING --> IDLE : "Response complete"
    
    IDLE --> REMOTE_SESSION : "remote-control --continue"
    REMOTE_SESSION --> IDLE : "Disconnect / Offline"
```
Sources: [CHANGELOG.md:6-46]()

---

## Advanced Interaction Patterns

### Context Compaction & Recovery
When conversations exceed token request limits, Claude triggers automated context compaction.
- **Secondary Compaction**: If a compacted request remains too long, Claude Code initiates a secondary compaction pass, aggressively reducing recent conversation history to fit context limits [CHANGELOG.md:16-16]().
- **Error Resilience**: Damaged response streams or parsing errors trigger automatic retries rather than writing raw syntax errors into the session transcript [CHANGELOG.md:14-15]().

Sources: [CHANGELOG.md:14-16]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [feed.xml](feed.xml)
- [mods/diff/hooks/host/host.ts](mods/diff/hooks/host/host.ts)
- [mods/diff/tests/fixtures/edited-transcript.ts](mods/diff/tests/fixtures/edited-transcript.ts)
- [mods/diff/tests/fixtures/resume.ts](mods/diff/tests/fixtures/resume.ts)
- [mods/diff/tests/fixtures/usage-at.ts](mods/diff/tests/fixtures/usage-at.ts)

</details>



## Purpose and Scope
This page documents the session management subsystem in Claude Code, which controls conversation lifecycles, state persistence, transcript storage, and resumption mechanisms (`/resume`, `--continue`) [CHANGELOG.md:21-25](). It covers how conversation history, runtime environment contexts, and state hooks are preserved across terminal restarts, crashes, and asynchronous updates, interacting with engine APIs such as `sessionId` and `startedAt` [mods/diff/hooks/host/host.ts:109-120]().

Sources: [CHANGELOG.md:21-25](), [mods/diff/hooks/host/host.ts:109-120]()

---

## 1. Overview & Architecture

Session management ensures continuity between agentic coding interactions by maintaining structured logs of user prompts, assistant turns, tool executions, and metadata via engine interfaces [mods/diff/hooks/host/host.ts:74-76](). Sessions operate locally within user configuration directories or via remote connectors [CHANGELOG.md:51-53]().

Key architectural responsibilities include:
- **Lifecycle Management**: Tracking session initialization, active loops, backgrounding, and graceful teardown [CHANGELOG.md:12-12]().
- **Transcript Storage**: Appending conversation turns incrementally to prevent data loss during network interruptions or unexpected terminations [CHANGELOG.md:21-25]().
- **State Resumption**: Restoring model parameters, working directories, and git states via CLI flags (`--resume`, `--continue`) or the interactive TUI (`/resume`) [CHANGELOG.md:33-33]().

**Diagram: Session Architecture and Code Entity Mapping**
```mermaid
graph TD
    UserInvocation["UserInvocation"] --> CLIArgParser["CLIArgParser"]
    CLIArgParser --> SessionManager["Host.sessionId"]
    SessionManager --> TranscriptWriter["Host.messages"]
    SessionManager --> SessionStartHook["Host.startedAt"]
    TranscriptWriter --> DiskStorage["Host.storeGet"]
```
Sources: [CHANGELOG.md:33-33](), [mods/diff/hooks/host/host.ts:60-76](), [mods/diff/hooks/host/host.ts:109-120]()

---

## 2. Session Lifecycle & State Transitions

Sessions transition through discrete execution phases, from CLI argument parsing and environment initialization to active user interaction and final metadata persistence [CHANGELOG.md:12-12]().

### Lifecycle Flow

**Diagram: Session Lifecycle State Machine**
```mermaid
graph TD
    UserStart["UserInvocation"] --> ParseArgs["CLIArgParser"]
    ParseArgs --> CheckResume{"ResumeFlag"}
    CheckResume -- "False" --> CreateSession["InitializeNewSessionID"]
    CheckResume -- "True" --> LoadMeta["LoadSessionMetadata"]
    CreateSession --> InitState["InitializeAppState"]
    LoadMeta --> RestoreState["RestoreAppState"]
    InitState --> FireHook["Host.startedAt"]
    RestoreState --> FireHook
    FireHook --> ActiveLoop["UserInteractionLoop"]
    ActiveLoop --> ExecTool["ExecuteToolHandler"]
    ExecTool --> WriteLog["TranscriptWriterAppend"]
    ActiveLoop -- "/exit" --> Finalize["FinalMetadataUpdate"]
    Finalize --> Cleanup["CleanupLivenessFiles"]
    Cleanup --> Terminate["ProcessExit"]
```
Sources: [CHANGELOG.md:12-12](), [CHANGELOG.md:21-25](), [mods/diff/hooks/host/host.ts:114-120]()

### Lifecycle Safeguards & Handling
- **Crash Recovery**: Startup routines handle exceptions caused by rendering errors in narrow terminal windows, allowing `--resume` to successfully recover corrupted or interrupted sessions [CHANGELOG.md:22-22]().
- **Liveness Tracking**: Short-lived commands utilize liveness tracking files to prevent stale background locks [CHANGELOG.md:12-12]().
- **Remote & Cloud State**: Disconnected remote control sessions are marked as offline, while active cloud sessions are tracked in agent dispatch views [CHANGELOG.md:51-53]().

Sources: [CHANGELOG.md:12-12](), [CHANGELOG.md:22-22](), [CHANGELOG.md:51-53]()

---

## 3. Transcript Storage and Persistence

Claude Code records conversation histories using file-based persistence inside designated configuration directories, exposing access through methods like `Host.messages()` and plugin store utilities [mods/diff/hooks/host/host.ts:60-76]().

### Storage Architecture

**Diagram: Transcript Storage Data Structures**
```mermaid
classDiagram
    class SessionDirectory {
        +string transcriptPath
        +string metadataPath
        +string settingsPath
    }
    class TranscriptLine {
        +string timestamp
        +string type
        +ContentBlock[] content
    }
    class ContentBlock {
        +string type
        +string text
    }
    class MetadataFile {
        +string sessionId
        +string lastActive
        +string model
        +string projectPath
    }

    SessionDirectory *-- TranscriptLine : "contains"
    TranscriptLine *-- ContentBlock : "comprises"
    SessionDirectory *-- MetadataFile : "describes"
```
Sources: [mods/diff/hooks/host/host.ts:60-76]()

### Persistence Rules
- **Incremental Appends**: Transcripts use JSON Lines format to support safe, append-only writes after every tool execution or assistant turn [CHANGELOG.md:21-25]().
- **Compaction Triggers**: When request payloads approach API limits, the system strips redundant blocks or triggers compaction algorithms to keep context sizes manageable [CHANGELOG.md:40-40]().
- **Error Boundaries**: Malformed historical messages (such as plain string assistant entries or corrupted tool structures) are intercepted and sanitized during load operations to prevent unrecoverable interface crashes [CHANGELOG.md:21-25]().

Sources: [CHANGELOG.md:21-25](), [CHANGELOG.md:40-40](), [mods/diff/hooks/host/host.ts:60-76]()

---

## 4. Resumption Mechanics (`/resume`)

Resuming a session reloads both the conversational context and the environment settings present when the session was last active [CHANGELOG.md:33-33]().

### Resumption Options

| Command / Flag | Target Behavior |
|----------------|-----------------|
| `claude --resume` | Resumes the most recent local session history [CHANGELOG.md:33-33](). |
| `claude --continue` | Resumes the most recent Remote Control session [CHANGELOG.md:39-39](). |
| `/resume` | Opens the interactive terminal UI selector for historical sessions [CHANGELOG.md:33-33](). |
| `/tui` | Re-engages the active terminal interface view [CHANGELOG.md:39-39](). |

### Model and State Consistency
- **Model Persistence**: If the active model was modified via `/model` during a session, resumption preserves that model choice rather than reverting to the default startup configuration [CHANGELOG.md:40-40]().
- **Remote Security**: Resuming remote control sessions includes checks to prevent leaking sensitive session parameters across active connections [CHANGELOG.md:39-39]().

Sources: [CHANGELOG.md:33-33](), [CHANGELOG.md:39-39](), [CHANGELOG.md:40-40]()

---

## 5. Integration with Hooks and External Environments

Session management interfaces directly with the hook execution system and external runners to coordinate startup tasks and environment configurations [CHANGELOG.md:9-10]().

- **SessionStart Hooks**: Executed at the start of every session lifecycle to inject custom project instructions or initialize output-style plugins [CHANGELOG.md:9-10]().
- **Headless & SDK Sessions**: Programmatic invocations (`claude -p`) and SDK sessions properly record usage metrics and persist exit statuses upon completion [CHANGELOG.md:25-25]().

Sources: [CHANGELOG.md:9-10](), [CHANGELOG.md:25-25]()

---

# Page: Providing Feedback & Reporting Issues

# Providing Feedback & Reporting Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/documentation.yml](.github/ISSUE_TEMPLATE/documentation.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/github_connection.yml](.github/ISSUE_TEMPLATE/github_connection.yml)
- [.github/ISSUE_TEMPLATE/model_behavior.yml](.github/ISSUE_TEMPLATE/model_behavior.yml)

</details>



## Purpose and Scope

This document details the technical implementation and user workflows for providing feedback, reporting bugs, and requesting features in Claude Code. It covers the `/bug` command mechanics, the structural schema of GitHub issue templates, and the data pipeline bridging user input to internal automation and issue triage systems.

For downstream processing of submitted reports, see **AI-Powered Issue Triage** (6.1) and **Issue Deduplication System** (6.2).

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-14](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-28]()

---

## Feedback Channels Overview

Claude Code maps specific user feedback channels to structured GitHub issue templates and community platforms, configured centrally via the issue settings [.github/ISSUE_TEMPLATE/config.yml:1-14]().

| Channel | Target Mechanism | Code Entity / Reference |
| :--- | :--- | :--- |
| **`/bug` command** | CLI diagnostic collection & URL generation | Built-in CLI Slash Command |
| **Bug Report** | Detailed regression analysis | [.github/ISSUE_TEMPLATE/bug_report.yml:1-188]() |
| **Feature Request** | Workflow enhancements & tooling | [.github/ISSUE_TEMPLATE/feature_request.yml:1-131]() |
| **Model Behavior** | LLM constraint violations & subagent traces | [.github/ISSUE_TEMPLATE/model_behavior.yml:1-208]() |
| **Documentation** | Guide improvements & missing references | [.github/ISSUE_TEMPLATE/documentation.yml:1-116]() |
| **GitHub Connection** | Connector troubleshooting & error capture | [.github/ISSUE_TEMPLATE/github_connection.yml:1-37]() |
| **Discord Community** | Real-time user support | [.github/ISSUE_TEMPLATE/config.yml:3-5]() |

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-14](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-188](), [.github/ISSUE_TEMPLATE/github_connection.yml:1-37]()

---

## Reporting via the `/bug` Command

The `/bug` command is the primary entry point for capturing runtime context during an active session. In integrated environments such as VS Code, it bridges terminal error states with graphical feedback dialogs.

### Implementation Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserEncountersError["UserEncountersError"]
        UserProvidesDescription["UserProvidesDescription"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BugCommandHandler["BugCommandHandler"]
        ContextAggregator["ContextAggregator"]
        URLGenerator["URLGenerator"]
        VersionInfo["VersionInfo"]
        ModelPicker["ModelPicker"]
        PlatformInfo["PlatformInfo"]
        SettingsInfo["SettingsInfo"]
    end

    UserEncountersError -->|"executes"| BugCommandHandler
    BugCommandHandler -->|"prompts for"| UserProvidesDescription
    UserProvidesDescription --> ContextAggregator
    ContextAggregator -->|"reads"| VersionInfo
    ContextAggregator -->|"reads"| ModelPicker
    ContextAggregator -->|"reads"| PlatformInfo
    ContextAggregator -->|"reads"| SettingsInfo
    ContextAggregator --> URLGenerator
    URLGenerator -->|"opens"| Browser["Browser"]
    Browser -->|"populates"| GHTemplate["bug_report.yml"]
```
**Diagram: `/bug` Command Data Flow**

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-188]()

### Captured Context and Data Collection
The command automatically injects runtime telemetry into the generated template fields:
- **Claude Code Version**: Extracted via `claude --version` [.github/ISSUE_TEMPLATE/bug_report.yml:120-127]().
- **Platform**: Identifies the inference backend (Anthropic API, AWS Bedrock, Google Vertex AI) [.github/ISSUE_TEMPLATE/bug_report.yml:128-140]().
- **Environment & Terminal**: Detects host OS and active terminal emulator (iTerm2, Warp, Cursor, Windows Terminal, etc.) [.github/ISSUE_TEMPLATE/bug_report.yml:141-175]().
- **Model State**: Records active model metadata checked via `/model` [.github/ISSUE_TEMPLATE/bug_report.yml:85-97]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:85-175]()

---

## GitHub Issue Templates

Claude Code mandates strict YAML schemas for issue reporting to feed downstream automation pipelines.

### 1. Bug Reports (`bug_report.yml`)
Enforces preflight checks and structured regression inputs:
- **Preflight Checklist**: Validates latest version usage and uniqueness [.github/ISSUE_TEMPLATE/bug_report.yml:17-28]().
- **Reproduction**: Step-by-step minimal reproduction blocks [.github/ISSUE_TEMPLATE/bug_report.yml:64-84]().
- **Regression Metadata**: Identifies whether the issue exists in prior versions (`working_version`) [.github/ISSUE_TEMPLATE/bug_report.yml:98-118]().

### 2. Model Behavior (`model_behavior.yml`)
Captures LLM logic errors, scope escapes, and permission bypasses:
- **Behavior Categorization**: Classifies issues such as unauthorized file modification or instruction ignore events [.github/ISSUE_TEMPLATE/model_behavior.yml:28-45]().
- **Permission Mode Tracking**: Records whether `Accept Edits` was active during execution [.github/ISSUE_TEMPLATE/model_behavior.yml:105-116]().
- **Conversation Logs**: Preserves transcript segments containing assistant explanations [.github/ISSUE_TEMPLATE/model_behavior.yml:157-169]().

### 3. Feature Requests (`feature_request.yml`)
Focuses on workflow impact rather than prescription:
- **Problem Statement**: Details the underlying workflow obstacle [.github/ISSUE_TEMPLATE/feature_request.yml:25-39]().
- **Categorization**: Tags requests to specific subsystems (CLI flags, TUI, MCP integration, Performance) [.github/ISSUE_TEMPLATE/feature_request.yml:86-104]().

### 4. Documentation Issues (`documentation.yml`)
Tracks guide accuracy and missing code samples:
- **Doc Location & Section**: Pinpoints exact URLs or guide headings [.github/ISSUE_TEMPLATE/documentation.yml:30-47]().
- **Impact Assessment**: Classifies severity from low inconvenience to feature blockage [.github/ISSUE_TEMPLATE/documentation.yml:95-106]().

### 5. GitHub Connection (`github_connection.yml`)
Captures connector diagnostics on claude.ai:
- **Screenshots & Goal**: Gathers visual error states and intended workflows [.github/ISSUE_TEMPLATE/github_connection.yml:11-29]().
- **Automated Diagnostics**: Injects platform connection logs [.github/ISSUE_TEMPLATE/github_connection.yml:31-37]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-188](), [.github/ISSUE_TEMPLATE/model_behavior.yml:1-208](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-131](), [.github/ISSUE_TEMPLATE/documentation.yml:1-116](), [.github/ISSUE_TEMPLATE/github_connection.yml:1-37]()

---

## Automated Triage and Deduplication

Submitted templates immediately enter automated GitHub Actions pipelines for classification and tracking.

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserIssue["UserIssue"]
        OpusReasoning["OpusReasoning"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TriageWorkflow["TriageWorkflow"]
        DedupeWorkflow["DedupeWorkflow"]
        BugLabel["BugLabel"]
        EnhancementLabel["EnhancementLabel"]
        ModelLabel["ModelLabel"]
        DocLabel["DocLabel"]
        StatsigLog["StatsigLog"]
    end

    UserIssue --> TriageWorkflow
    TriageWorkflow --> OpusReasoning
    OpusReasoning --> BugLabel
    OpusReasoning --> EnhancementLabel
    OpusReasoning --> ModelLabel
    OpusReasoning --> DocLabel
    TriageWorkflow --> DedupeWorkflow
    TriageWorkflow --> StatsigLog
```
**Diagram: Automated Issue Lifecycle**

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:4-5](), [.github/ISSUE_TEMPLATE/feature_request.yml:4-5](), [.github/ISSUE_TEMPLATE/model_behavior.yml:4-5](), [.github/ISSUE_TEMPLATE/documentation.yml:4-5]()

### Key Automation Components
- **Label Assignment**: Workflows apply taxonomy labels (`bug`, `enhancement`, `model`, `documentation`) based on template provenance.
- **Deduplication Engine**: Background workflows query existing issue databases to link duplicate reports.
- **Analytics & Telemetry**: Event metadata is pushed through Statsig logging integrations to track recurring stability issues.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:4-5]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [feed.xml](feed.xml)

</details>



This page provides technical documentation of Claude Code's internal architecture and the subsystems that power its functionality. It covers the fundamental building blocks that enable agentic coding, multi-agent orchestration, permission management, and plugin extensibility.

For user-facing documentation on configuration and usage, see [Configuration Management](#2.2) and [CLI Commands & Interaction Modes](#2.3). For details on specific subsystems, refer to the child pages listed in each section below.

## Architecture Overview

Claude Code's architecture is organized around several core subsystems that work together to provide an agentic coding experience. The system follows a layered approach where the CLI interface routes user input through session management to the agent system, which orchestrates tool execution under permission controls while managing context windows and triggering lifecycle hooks.

### System Architecture Diagram
The following diagram bridges the "Natural Language Space" of user intent to the "Code Entity Space" by showing how core components interact.

```mermaid
graph TB
    CLI["CLI Entry Point<br/>'claude' command"]
    SessionMgr["SessionManager<br/>(src/sessions/manager.ts)"]
    AgentCore["Agent System<br/>AgentExecutor (src/agents/executor.ts)"]
    ContextMgr["ContextManager<br/>(src/context/manager.ts)"]
    ToolRegistry["ToolRegistry<br/>(src/tools/registry.ts)"]
    PermSystem["PermissionSystem<br/>(src/permissions/checker.ts)"]
    HookEngine["HookEngine<br/>(src/hooks/engine.ts)"]
    PluginLoader["PluginLoader<br/>(src/plugins/loader.ts)"]
    SkillLoader["SkillLoader<br/>(src/skills/loader.ts)"]
    
    CLI --> SessionMgr
    SessionMgr --> AgentCore
    AgentCore --> ContextMgr
    AgentCore --> ToolRegistry
    ToolRegistry --> PermSystem
    AgentCore --> HookEngine
    PluginLoader --> ToolRegistry
    PluginLoader --> HookEngine
    SkillLoader --> AgentCore
    
    ContextMgr -.->|"trigger /compact"| AgentCore
    HookEngine -.->|"PreToolUse/PostToolUse"| ToolRegistry
    PermSystem -.->|"allow/ask/deny"| ToolRegistry
```

Sources: [CHANGELOG.md:1-53]()

### Core System Responsibilities

| System | Primary Responsibility | Key Configuration |
|--------|----------------------|-------------------|
| Agent System | Execute user requests, spawn subagents, manage task lifecycle | `settings.json` `agent` field |
| Tool System | Provide capabilities (bash, file ops, MCP) | `settings.json` `disallowedTools` |
| Permission System | Control tool execution with allow/ask/deny rules | `settings.json` permission rules |
| Context Manager | Track token usage, trigger auto-compaction | Context window limits |
| Hook System | Inject custom behavior at lifecycle events | `.claude/hooks/*.py`, plugin hooks |
| Plugin System | Discover and load extensions | `marketplace.json`, `plugin.json` |
| Skill System | Load custom slash commands | `.claude/skills/` |
| MCP Integration | Connect to external tool servers | `.mcp.json` |

Sources: [CHANGELOG.md:1-53]()

## Request Processing Flow

This diagram shows how a user message flows through Claude Code's core systems, from input to execution. It maps natural language concepts to the actual execution path.

```mermaid
flowchart TD
    UserInput["User Input<br/>Terminal REPL"]
    InputParser["InputParser<br/>(src/cli/parser.ts)"]
    SessionContext["SessionContext<br/>Conversation history"]
    AgentExec["AgentExecutor<br/>(src/agents/executor.ts)"]
    ToolDecision["Tool Decision<br/>Model selects tools"]
    PermCheck["PermissionChecker<br/>(src/permissions/checker.ts)"]
    PermPrompt["Permission Prompt<br/>AskUserQuestion"]
    ToolExec["Tool Execution<br/>BashTool/ReadTool/etc"]
    HookPre["PreToolUse Hook"]
    HookPost["PostToolUse Hook"]
    ContextCheck["ContextManager<br/>Token tracking"]
    Compaction["Compaction<br/>(src/context/compactor.ts)"]
    Response["Response<br/>Display to user"]
    
    UserInput --> InputParser
    InputParser -->|"prompt"| SessionContext
    InputParser -->|"/command"| AgentExec
    SessionContext --> AgentExec
    AgentExec --> ToolDecision
    ToolDecision --> PermCheck
    PermCheck -->|"ask"| PermPrompt
    PermCheck -->|"deny"| Response
    PermCheck -->|"allow"| HookPre
    PermPrompt -->|"approved"| HookPre
    PermPrompt -->|"denied"| Response
    HookPre --> ToolExec
    ToolExec --> HookPost
    HookPost --> ContextCheck
    ContextCheck -->|"< limit"| AgentExec
    HookPost -->|"> limit"| Compaction
    Compaction --> AgentExec
    AgentExec --> Response
```

Sources: [CHANGELOG.md:1-53]()

## System Component Details

### 3.1. Agent System & Subagents
The agent system orchestrates all AI-powered operations, including spawning subagents for parallel work and managing background tasks.

**Key Features:**
- **Subagents:** Managed through the `Task` tool and `$.agent.spawn`. Subagents can be staggered to optimize prompt caching via environment settings [CHANGELOG.md:1-8]().
- **Remote Control:** Supports session resumption and tracks connected or offline agents across remote surfaces [CHANGELOG.md:1-53]().

For detailed documentation, see [Agent System & Subagents](#3.1).

Sources: [CHANGELOG.md:1-53]()

### 3.2. Tool System & Permissions
Tools provide Claude with capabilities to interact with the environment. The system includes built-in tools and supports external tools via MCP, governed by strict permission rules (`ask`/`allow`/`deny`).

**Built-in Tools:**
- **Bash:** Hardened to handle domain lists and execution checks.
- **File Operations:** Built-in file tools allow models to read and write files subject to permission and validation rules.

For detailed documentation, see [Tool System & Permissions](#3.2).

Sources: [CHANGELOG.md:1-53]()

### 3.3. Context Window & Compaction
The context manager tracks token usage and triggers automatic compaction and payload stripping when limits are approached.

**Context Optimization:**
- **Compaction Retries:** Manages conversation length constraints and handles payload trimming gracefully.
- **Progress Tracking:** Provides stall hints and retry counts during compaction cycles.

For detailed documentation, see [Context Window & Compaction](#3.3).

Sources: [CHANGELOG.md:1-53]()

### 3.4. Hook System
Hooks provide lifecycle event interception points (`SessionStart`, `PreToolUse`, `PostToolUse`, etc.) using the `classic.*` namespace and handler implementations.

**Key Features:**
- **Server-Supplied Hooks:** Supports server-supplied hooks in runner sessions [CHANGELOG.md:1-53]().
- **Execution Lifecycle:** Used by extensions and reference validators to modify agent behavior based on session events.

For detailed documentation, see [Hook System](#3.4).

Sources: [CHANGELOG.md:1-53]()

### 3.5. MCP Server Integration
Claude Code supports the Model Context Protocol (MCP) to connect to external tool servers, complete with OAuth, server discovery, tool registration, and `$.mcp.call`.

**Features:**
- **OAuth & Discovery:** Handles secure redirect URIs and dynamic tool registration from server endpoints.

For detailed documentation, see [MCP Server Integration](#3.5).

Sources: [CHANGELOG.md:1-53]()

### 3.6. Plugin System
The plugin system enables extensibility through packages containing commands, agents, and hooks across user, project, and marketplace scopes.

**Plugin Lifecycle:**
- **Marketplace Sources:** Supports dynamic loading and secure verification of plugin manifests.

For detailed documentation, see [Plugin & Skill Systems](#3.6).

Sources: [CHANGELOG.md:1-53]()

### 3.7. Skill System
Skills provide custom slash commands and guidance for the agent via `SKILL.md` format files, supporting skill loading from plugins and `allowed-tools` declarations.

**Skill Mechanics:**
- **Security:** Hardened to prevent command shadowing and unauthorized execution.

For detailed documentation, see [Sandbox Environment](#3.7).

Sources: [CHANGELOG.md:1-53]()

### 3.8. Sandbox Environment
The sandbox provides isolated execution for bash commands, network restrictions, and rule enforcement for excluded commands.

**Configuration:**
- **Network Isolation:** Uses firewall and container network rules to restrict outbound network access to allowed domains [CHANGELOG.md:1-53]().

For detailed documentation, see [UI/UX & Terminal Integration](#3.8).

Sources: [CHANGELOG.md:1-53]()

### 3.9. UI/UX & Terminal Integration
Claude Code provides a rich interactive experience across terminal, desktop, mobile, and VS Code surfaces.

**Features:**
- **Terminal UI & Status Line:** Renders dynamic status lines, file suggestions, and progress indicators.
- **Accessibility & Modes:** Includes screen reader support, Vim modes, and VS Code extension integration.

For detailed documentation, see [UI/UX & Terminal Integration](#3.9).

Sources: [CHANGELOG.md:1-53]()

---

# Page: Agent System & Subagents

# Agent System & Subagents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [feed.xml](feed.xml)
- [mods/README.md](mods/README.md)
- [mods/telemetry/tests/fixtures/first-party-session.ts](mods/telemetry/tests/fixtures/first-party-session.ts)
- [mods/telemetry/tests/fixtures/index.ts](mods/telemetry/tests/fixtures/index.ts)
- [mods/telemetry/tests/register.test.ts](mods/telemetry/tests/register.test.ts)
- [mods/types/claude-code.d.ts](mods/types/claude-code.d.ts)

</details>



This document details Claude Code's hierarchical agent architecture, focusing on the main agent execution model, subagent spawning mechanisms via the `Task` tool and `$.agent.spawn`, worktree isolation, agent teams, context management, and subagent effort control.

## Purpose and Scope

The agent system implements hierarchical task decomposition where a main agent or plugin can spawn independent subagent instances to execute subtasks in parallel, either in the shared working directory or within isolated git worktrees. Each subagent maintains its own independent context window and model configuration, preventing token limit exhaustion in the main thread and supporting complex multi-step orchestration.

Key components covered:
- **Main Agent Execution**: Managed via tool dispatch loops and event registration [mods/types/claude-code.d.ts:93-149]().
- **Subagent Spawning**: Instantiation through the built-in `Task` tool or programmatically via `$.agent.spawn` [mods/types/claude-code.d.ts:93-111]().
- **Agent Metadata & Tracking**: Data structures such as `AgentInfo` and `AgentCallRecord` returned by `$.agent.list()` and tool execution [mods/types/claude-code.d.ts:93-149]().
- **Subagent Effort & Model Inheritance**: Environment overrides like `CLAUDE_CODE_SUBAGENT_EFFORT` and robust model inheritance rules [CHANGELOG.md:8]().
- **Worktree Isolation**: Temporary git worktree isolation for safe parallel edits.
- **Agent Teams**: Multi-agent collaborative workflows and fork propagation [mods/agents-md/hooks/register.ts:169-179]().

Sources: [mods/types/claude-code.d.ts:93-149](), [mods/agents-md/hooks/register.ts:169-179](), [CHANGELOG.md:8]()

## Architecture Overview

### Code Entity Architecture

The agent system bridges high-level orchestration concepts with precise code entities within the engine. The `$.agent` namespace provides programmatic control over background subagents, returning structures like `AgentInfo` and `AgentCallRecord`. Hooks can intercept agent lifecycle events such as `agent.spawn` with fork configurations [mods/agents-md/hooks/register.ts:169-179]().

**Diagram: Code Entity Architecture for Agent System**
```mermaid
graph TB
    SessionMgr["SessionManager"]
    AgentNoun["$.agent.spawn"]
    AgentList["$.agent.list"]
    AgentSpawnHook["on(agent.spawn)"]
    TaskTool["TaskTool"]
    Info["AgentInfo"]
    Record["AgentCallRecord"]
    
    subgraph SubagentExecution["Subagent Execution Lifecycle"]
        direction TB
        Spawn["AgentSpawn"]
        Exec["AgentLoop"]
        Complete["TaskOutputTool"]
    end
    
    SessionMgr --> TaskTool
    SessionMgr --> AgentNoun
    AgentNoun --> Spawn
    Spawn --> AgentSpawnHook
    AgentSpawnHook --> Exec
    Exec --> Complete
    AgentList --> Info
    TaskTool --> Record
```
Sources: [mods/types/claude-code.d.ts:93-149](), [mods/agents-md/hooks/register.ts:169-179](), [mods/README.md:1-117]()

### Execution Modes and State

Subagents can operate in foreground blocking mode or background asynchronous mode (`background: true`). When spawned, each subagent receives a unique `agentId` and an optional `parentId` if spawned from another subagent [mods/types/claude-code.d.ts:117-148](). 

Subagents inherit session attributes but can also be configured via environment overrides such as `CLAUDE_CODE_SUBAGENT_EFFORT` to specify an effort level when not explicitly named [CHANGELOG.md:8](). Furthermore, engine updates ensure that subagents inheriting a parent subagent's model do not prematurely drift back to the main model when woken by background jobs or messages [CHANGELOG.md:22]().

| Mode | Working Directory | Lifecycle Behavior |
|------|------------------|-------------------|
| Default | Shared working directory | Parallel execution, reports status via `TaskUpdate` |
| `isolation: worktree` | Temporary git worktree (`.git/worktrees/`) | Isolated file system changes, cleaned up post-execution |
| `background: true` | Inherited or worktree | Non-blocking background loop, persists across restarts |

Sources: [mods/types/claude-code.d.ts:93-149](), [CHANGELOG.md:8](), [CHANGELOG.md:22]()

## Subagent Spawning: Task Tool & $.agent.spawn

### Spawning Data Flow

Subagents can be invoked via model tool use (`Task`) or programmatically through plugin hooks using `$.agent.spawn`. When called, the engine provisions a new subagent loop, assigns a unique `agentId`, and records its state in `AgentInfo` [mods/types/claude-code.d.ts:117-136](). Hooks listening to `agent.spawn` (e.g., with `{ fork: true }`) can propagate parent context or track lineage [mods/agents-md/hooks/register.ts:169-179]().

**Diagram: Subagent Spawning and Data Flow**
```mermaid
sequenceDiagram
    participant SM as "SessionManager"
    participant SP as "$.agent.spawn"
    participant TT as "Task"
    participant AS as "on(agent.spawn)"
    participant AI as "AgentInfo"
    
    SM->>SP: "Call $.agent.spawn()"
    SP->>TT: "Invoke Task Tool"
    TT->>AS: "Raise agent.spawn event"
    AS-->>TT: "Return fork state"
    TT->>AI: "Initialize AgentInfo (id, status: running)"
    AI-->>SM: "Return AgentCallRecord"
```
Sources: [mods/types/claude-code.d.ts:93-149](), [mods/agents-md/hooks/register.ts:169-179]()

### Type Contracts for Agents

The runtime type definitions establish the contract for agent interaction. `AgentCallRecord` captures the result of an asynchronous plugin agent invocation, while `AgentInfo` tracks ongoing and completed agent loops [mods/types/claude-code.d.ts:93-149]().

- **`AgentCallRecord`**: Contains `agentId` (matching `$.agent.list()`) and `resolvedModel` [mods/types/claude-code.d.ts:102-111]().
- **`AgentInfo`**: Contains `id`, `description`, `type` (e.g. `general-purpose`, `Explore`, or `teammate`), `status` (`running`, `completed`, `failed`, `killed`), `parentId`, and `spawnedBy` [mods/types/claude-code.d.ts:117-148]().

Sources: [mods/types/claude-code.d.ts:93-149]()

## Worktree Isolation

When subagents execute with git worktree isolation enabled, the engine triggers worktree creation hooks to provision an isolated workspace under `.git/worktrees/`. This ensures file modifications do not conflict with the main repository working directory.

- **Lifecycle Hooks**: `WorktreeCreate` and `WorktreeRemove` govern the provisioning and cleanup of temporary directories.
- **Safety Checks**: Validates repository state before removing worktree directories.
- **Persistence**: Worktree background session metadata is maintained across daemon cycles, with automatic cleanup sweeps for stale worktrees.

Sources: [mods/types/claude-code.d.ts:93-149](), [mods/README.md:1-117]()

## Agent Teams & Multi-Agent Workflows

Agent teams leverage the hierarchical spawning model to coordinate specialized subagent roles across distinct phases of execution (e.g., exploration, architecture design, and code review).

- **Specialized Roles**: Subagents utilize restricted toolsets and specialized system instructions defined in `.claude/agents/*.md` files or plugin manifests.
- **Tracing & Telemetry**: API requests dispatched from subagents inject tracking headers (`x-claude-code-agent-id` and `x-claude-code-parent-agent-id`) to maintain context lineage across distributed calls.
- **Prompt Caching Optimization**: Resumed subagents and teammates preserve their loaded tool definitions without redundant re-rendering, optimizing prompt cache hit rates. Forked loops inherit parent prompt prefixes while maintaining discrete execution states [mods/agents-md/hooks/register.ts:169-179]().

Sources: [mods/types/claude-code.d.ts:93-149](), [mods/agents-md/hooks/register.ts:169-179](), [mods/README.md:1-117]()

---

# Page: Tool System & Permissions

# Tool System & Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [feed.xml](feed.xml)
- [mods/sec-default/README.md](mods/sec-default/README.md)
- [mods/sec-default/hooks/held-verdict/ask-kind.ts](mods/sec-default/hooks/held-verdict/ask-kind.ts)
- [mods/sec-default/hooks/held-verdict/held-kind.ts](mods/sec-default/hooks/held-verdict/held-kind.ts)
- [mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts](mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts)
- [mods/sec-default/hooks/held-verdict/verdicts/index.ts](mods/sec-default/hooks/held-verdict/verdicts/index.ts)
- [mods/sec-default/hooks/held-verdict/verdicts/is-same-verdict.ts](mods/sec-default/hooks/held-verdict/verdicts/is-same-verdict.ts)
- [mods/sec-default/hooks/register.ts](mods/sec-default/hooks/register.ts)
- [mods/sec-default/tests/fixtures/tool-check/checked.ts](mods/sec-default/tests/fixtures/tool-check/checked.ts)
- [mods/sec-default/tests/fixtures/tool-check/host-ask.ts](mods/sec-default/tests/fixtures/tool-check/host-ask.ts)
- [mods/sec-default/tests/held-verdict.test.ts](mods/sec-default/tests/held-verdict.test.ts)
- [mods/sec-default/tests/register.test.ts](mods/sec-default/tests/register.test.ts)

</details>



## Purpose and Scope

This document covers Claude Code's tool execution architecture and permission control system. Tools are the primary mechanism through which the AI agent interacts with the system—reading files, executing bash commands, fetching web content, and spawning subagents. The permission system provides fine-grained control over which tools can execute and under what conditions, supporting both interactive approval workflows, rule-based classification, and multi-tier organizational policy enforcement via hooks.

For information about the hook system that intercepts tool execution, see [Hook System](3.4). For MCP-based external tools, see [MCP Server Integration](3.5). For sandbox network isolation, see [Sandbox Environment](3.8).

Sources: [CHANGELOG.md:17-17](), [CHANGELOG.md:27-27](), [mods/sec-default/README.md:1-12]()

---

## Tool Architecture Overview

Claude Code implements a typed tool system where each tool represents a specific capability exposed to the AI agent. Tools execute through a permission layer and plugin tier system that validates and potentially prompts for user approval before execution.

### Tool Interaction Flow
The following diagram illustrates the flow from a Natural Language request to the execution of specific code entities like `BashTool` or `FileReadTool`, bridging natural language space to code entity space.

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        UserIntent[""Run tests and fix the bug""]
        Agent["AgentOrchestrator"]
    end

    subgraph "Code_Entity_Space_Tool_System"
        ToolRegistry["ToolRegistry"]
        
        subgraph "Core_Tool_Classes"
            BashTool["BashTool"]
            FileReadTool["FileReadTool"]
            FileWriteTool["FileWriteTool"]
            FileEditTool["FileEditTool"]
            TaskTool["TaskTool"]
            PowerShellTool["PowerShellTool"]
            AdvisorTool["AdvisorTool"]
            AskUserQuestion["AskUserQuestion"]
            EnterWorktree["EnterWorktree"]
        end
        
        subgraph "Permission_Logic"
            PermissionChecker["register.ts on tool.check"]
            RuleClassifier["Policy.decidedByPolicy"]
            InteractivePrompt["InteractivePrompt"]
            HoldsOver["holdsOver"]
        end
    end

    UserIntent --> Agent
    Agent --> ToolRegistry
    ToolRegistry --> BashTool
    ToolRegistry --> FileReadTool
    ToolRegistry --> FileWriteTool
    ToolRegistry --> PowerShellTool
    ToolRegistry --> AskUserQuestion
    ToolRegistry --> EnterWorktree
    
    BashTool --> PermissionChecker
    FileReadTool --> PermissionChecker
    FileWriteTool --> PermissionChecker
    PowerShellTool --> PermissionChecker
    
    PermissionChecker --> RuleClassifier
    RuleClassifier -->|"No Match"| InteractivePrompt
    PermissionChecker -->|"Approved"| Exec["System Execution"]
    HoldsOver --> PermissionChecker
```
Sources: [CHANGELOG.md:17-17](), [CHANGELOG.md:27-27](), [CHANGELOG.md:28-28](), [CHANGELOG.md:30-30](), [mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts:21-33]()

---

## Core Tool Types

### File Operation Tools

| Tool | Purpose | Permission Check | Key Features |
|------|---------|------------------|--------------|
| `FileReadTool` | Read file contents | Path safety validation | Returns errors for extremely long single lines [CHANGELOG.md:29-29](). |
| `FileWriteTool` | Create or overwrite files | Path safety + symlink checks | Reports a clear error when the target path is an existing directory [CHANGELOG.md:17-17](). |
| `FileEditTool` | Apply line-based edits | Path safety + symlink checks | Fixed issues with escaped backslashes and large non-ASCII text [CHANGELOG.md:18-19](). |

**File Tool Behavior:**
- **Path Handling:** Fixed issues where a tool call's file path containing `\u0000` written as an escape sequence would end the turn early with "Path contains null bytes"; escaped control characters now stay as literal text [CHANGELOG.md:20-20]().

Sources: [CHANGELOG.md:17-17](), [CHANGELOG.md:18-19](), [CHANGELOG.md:20-20](), [CHANGELOG.md:29-29]()

### Bash & Shell Tools

Claude Code supports cross-platform shell execution with specific tools for different environments.

- **BashTool:** Executes shell commands.
- **PowerShellTool:** Used for Windows environments.
- **Environment Handling:** `$TMPDIR` now expands correctly in Bash commands that run outside the sandbox while sandboxing is enabled [CHANGELOG.md:32-32]().
- **Sandbox Integration:** A `sandbox.excludedCommands` glob now requires every part of a compound Bash command to match for exemption, not just one part [CHANGELOG.md:51-51]().

Sources: [CHANGELOG.md:32-32](), [CHANGELOG.md:51-51]()

### Web and Interactive Tools

| Tool | Behavior | Permission Required |
|------|----------|---------------------|
| `WebFetchTool` | Fetches URL content | Subject to permission rules; often denied in strict mode. |
| `WebSearchTool` | Performs web searches | Denied by default in high-security configurations. |
| `AskUserQuestion` | Prompts user for info | Used when the agent requires clarification or explicit input. |

Sources: [CHANGELOG.md:33-33]()

---

## Permission System Architecture & Policy Enforcement

The permission system evaluates every tool execution request against a hierarchy of rules defined in settings files and plugin tiers (`prepend`, `user`, `append`, `builtin`) [mods/sec-default/README.md:3-10]().

### Permission Logic Hierarchy and Code Entities
The following diagram details the flow from natural language prompts to code execution, highlighting `register.ts`, `holdsOver`, and `Policy` execution.

```mermaid
graph TD
    Request["Tool Request"] --> Managed["register.ts:on tool.check"]
    Managed -->|"Deny / Refuse"| Blocked["Execution Blocked"]
    Managed -->|"Allow"| Execute["Execute Tool"]
    Managed -->|"Pass / No Rule"| User["Check user tier settings.json"]
    
    User -->|"allowManagedPermissionRulesOnly: true"| Ask["Interactive Prompt"]
    User -->|"Match Rule"| CheckVerdict["holds.ts:holdsOver()"]
    
    subgraph "Interactive_Approval"
        Ask --> Once["Allow Once"]
        Ask --> Always["Always Allow"]
        Ask --> Deny["Deny"]
    end
    
    CheckVerdict -->|"Prepend/Org Rule Holds"| Blocked
    CheckVerdict -->|"User Overridden"| Execute
    Always --> Persist["Write to settings.json"]
    Persist --> Execute
```
Sources: [examples/settings/settings-strict.json:3-10](), [examples/settings/settings-strict.json:12-12](), [mods/sec-default/hooks/register.ts:111-148](), [mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts:21-33]()

### Permission Rule Types

Claude Code supports primary rule types in the `permissions` object:

| Rule Type | Behavior | Example |
|-----------|----------|---------|
| `deny` | Block tool execution unconditionally | Blocking `WebSearch` and `WebFetch` [examples/settings/settings-strict.json:8-9](). |
| `ask` | Always prompt for approval | Default for high-risk tools like `Bash` [examples/settings/settings-strict.json:5-7](). |
| `allow` | Auto-approve matching patterns | Can be enabled for specific commands or stacks. |

Sources: [examples/settings/settings-strict.json:5-9]()

### Security Safeguards & Prepend Tiers
- **Bypass Prevention:** `disableBypassPermissionsMode` can be set to `"disable"` to prevent users from using `--dangerously-skip-permissions` [examples/settings/settings-strict.json:3-4]().
- **Managed Rules Enforcement:** The `allowManagedPermissionRulesOnly` setting, when `true`, blocks user and project-defined `allow` / `ask` / `deny` rules [examples/settings/settings-strict.json:12-12]().
- **Sec-Default Mod Integration:** Plugins installed by a user sit in the `user` tier, beneath the organization's `prepend` tier and above its `append` tier [mods/sec-default/README.md:3-6](). The `sec-default` mod ensures organization-level classic hooks, managed settings, tool policies, and MCP allowlists cannot be overridden by user-installed plugins unless explicitly permitted [mods/sec-default/README.md:7-11]().
- **Verdict Precedence (`holdsOver`):** Higher-tier policy decisions (such as deny rules, hook asks, or setting constraints) hold over looser user-tier answers through `holdsOver` validation checks implemented in `mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts` [mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts:21-33]().

Sources: [CHANGELOG.md:45-45](), [examples/settings/settings-strict.json:3-12](), [mods/sec-default/README.md:3-11](), [mods/sec-default/hooks/register.ts:111-148](), [mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts:21-33]()

---

## Sandbox System for Bash

The sandbox provides a secure execution layer for the `BashTool`, primarily managed through the `sandbox` configuration object.

### Configuration and Enforcement
- **Enabled State:** The `sandbox.enabled` setting controls whether the sandbox is active [examples/settings/settings-bash-sandbox.json:4-4]().
- **Auto-Allow:** `autoAllowBashIfSandboxed` can be set to `false` to require approval even if the environment is isolated [examples/settings/settings-bash-sandbox.json:5-5](), [examples/settings/settings-strict.json:15-15]().
- **Unsandboxed Commands:** `allowUnsandboxedCommands` can be set to `false` to ensure all Bash commands run inside the sandbox [examples/settings/settings-bash-sandbox.json:6-6]().
- **Command Exclusion:** `excludedCommands` allows blacklisting specific binaries within the sandbox [examples/settings/settings-bash-sandbox.json:7-7](), [examples/settings/settings-strict.json:16-16]().
- **Network Isolation:** The `sandbox.network` object allows granular control over network access, including `allowUnixSockets`, `allowAllUnixSockets`, `allowLocalBinding`, and `allowedDomains` [examples/settings/settings-bash-sandbox.json:8-12](), [examples/settings/settings-strict.json:17-22]().
- **Weaker Nested Sandbox:** `enableWeakerNestedSandbox` can be used for specific scenarios [examples/settings/settings-bash-sandbox.json:17-17](), [examples/settings/settings-strict.json:23-23]().
- **Firewall Integration:** The `.devcontainer/init-firewall.sh` script sets up `iptables` and `ipset` rules to enforce network restrictions within the devcontainer, allowing only specific domains while rejecting all other outbound traffic [init-firewall.sh:27-119]().

Sources: [CHANGELOG.md:51-51](), [examples/settings/settings-bash-sandbox.json:4-18](), [examples/settings/settings-strict.json:14-24]()

---

## Interactive Tool Approval

When no automated rule matches or an `ask` rule triggers, Claude Code enters an interactive state requiring user or host intervention.

### Interactive Prompt Features
- **WebFetch/WebSearch Refusal:** `WebFetch` and `WebSearch` in Cowork cloud sessions now tell Claude why a request was refused (e.g., used-up fetch budget or admin policy) [CHANGELOG.md:33-33]().
- **Decider Tracking:** Interactive prompts track whether a decision was resolved by the `host`, `person`, or automated policy tiers, ensuring proper audit trails for tool execution approval [mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts:21-40]().

Sources: [CHANGELOG.md:33-33](), [mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts:21-40]()

---

# Page: Context Window & Compaction

# Context Window & Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [feed.xml](feed.xml)

</details>



This page documents Claude Code's context window management system, including token tracking, automatic and manual compaction strategies, multi-stage compaction fallbacks, payload stripping, and state preservation across conversation boundaries [CHANGELOG.md:1-57]().

Sources: [CHANGELOG.md:1-57]()

## Context Window Architecture

Context window management maintains long-running sessions under token constraints. The system monitors consumption in real-time, automatically compacts conversations when approaching model limits, and provides manual controls via CLI commands [CHANGELOG.md:5-5](). Context compaction synthesizes conversation history while retaining crucial session identifiers and execution states.

**Diagram: Context Window Management Architecture**

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        USER_PROMPT["UserPromptAndAttachments"]
        COMMAND_COMPACT["SlashCommandCompact"]
        STATUS_LINE["StatusLineDisplay"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ENGINE_SESSION["EngineSessionStart"]
        COMMAND_RUN["CommandRunHandler"]
        TOKEN_COUNTER["TokenCounterAndAnalytics"]
        COMPACT_API["CompactionAPIHandler"]
    end

    USER_PROMPT --> TOKEN_COUNTER
    COMMAND_COMPACT --> COMMAND_RUN
    COMMAND_RUN --> COMPACT_API
    TOKEN_COUNTER --> STATUS_LINE
    TOKEN_COUNTER --> COMPACT_API
```

Sources: [CHANGELOG.md:5-5](), [CHANGELOG.md:1-57]()

## Token Counting and Tracking

### Real-Time Token Usage

The system continuously monitors token consumption and exposes usage percentages and metrics.

| Context Component | Token Impact | Notes |
|------------------|--------------|-------|
| System Prompt | Fixed overhead | Date parameters are extracted to optimize cache hit rates |
| User Messages | Variable | Includes text, attachments, and image blocks |
| Assistant Messages | Variable | Includes reasoning blocks (`thinking`) and text |
| Tool Results | Variable | Large output streams from file reads or bash executions are managed |
| Images & PDFs | High | Subject to dimension limits and stripped prior to compaction |
| MCP Tool Descriptions | Variable | Contributed by connected Model Context Protocol servers |

Sources: [CHANGELOG.md:5-5](), [CHANGELOG.md:26-26]()

### Prompt Caching and Limits

Prompt caching reduces token costs by reusing previously sent context prefixes. When requests approach model ceilings or exceed transfer thresholds, the system initiates payload reduction or fails gracefully [CHANGELOG.md:26-26]().

Sources: [CHANGELOG.md:26-26](), [CHANGELOG.md:45-45]()

## Automatic Compaction

### Trigger Conditions & Multi-Stage Fallback

Auto-compaction triggers when token usage nears the effective context limit. If a "Prompt is too long" error persists even after initial compaction, Claude Code executes a secondary compaction step, pruning deeper into conversation history to preserve recent context [CHANGELOG.md:26-26]().

**Diagram: Multi-Stage Auto-Compaction Flow**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        REQ["IncomingRequest"]
        ERR["PromptIsTooLongError"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CHECK_LIMIT["TokenCounterCheckLimit"]
        COMPACT_PRIMARY["CompactionAPICompact"]
        COMPACT_SECONDARY["CompactionAPIAggressive"]
    end

    REQ --> CHECK_LIMIT
    CHECK_LIMIT -->|ExceedsLimit| COMPACT_PRIMARY
    COMPACT_PRIMARY --> ERR
    ERR -->|Persists| COMPACT_SECONDARY
```

Sources: [CHANGELOG.md:26-26](), [CHANGELOG.md:31-31]()

### Content Preparation & Payload Stripping

Before dispatching payloads to compaction endpoints:
1. **Image and Document Stripping**: All image and PDF binary blocks are removed.
2. **Parameter Validation**: Tool calls are verified to ensure string parameters (e.g., `file_path`, `glob`, `command`) are fully populated, avoiding resume crashes [CHANGELOG.md:20-20]().

Sources: [CHANGELOG.md:20-20]()

## Manual Compaction

Users can explicitly trigger compaction via the `/compact` slash command or review usage via related commands [CHANGELOG.md:5-5]().

Sources: [CHANGELOG.md:5-5]()

## State Preservation Across Compaction

Critical session metadata is retained across compaction boundaries:
* **Session Lineage**: Session identifiers and forks [CHANGELOG.md:29-29]()
* **Execution Flags**: Plan mode states and active tool permissions
* **Subagent Context**: Bounded task histories and background agent registrations [CHANGELOG.md:29-29]()

Sources: [CHANGELOG.md:29-29]()

## Tool Output Management

To prevent context exhaustion:
* **Argument Sanitization**: Null bytes and malformed inputs are caught before serialization [CHANGELOG.md:20-20]().
* **Output Truncation**: Excessive shell or file outputs are bounded to protect the active context window.

Sources: [CHANGELOG.md:20-20]()

---

# Page: Hook System

# Hook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hooks/bash_command_validator_example.py](examples/hooks/bash_command_validator_example.py)
- [mods/README.md](mods/README.md)
- [mods/telemetry/tests/fixtures/first-party-session.ts](mods/telemetry/tests/fixtures/first-party-session.ts)
- [mods/telemetry/tests/fixtures/index.ts](mods/telemetry/tests/fixtures/index.ts)
- [mods/telemetry/tests/register.test.ts](mods/telemetry/tests/register.test.ts)
- [mods/types/claude-code.d.ts](mods/types/claude-code.d.ts)

</details>



The hook system provides extensibility points throughout Claude Code's execution lifecycle, allowing plugins, mods, and users to inject custom behavior at specific lifecycle events such as session startup, before and after tool execution, and during multi-agent workflows. Hooks can be configured declaratively via JSON configuration files or implemented programmatically via the mod/plugin API.

Sources: [mods/README.md:1-7](), [examples/hooks/bash_command_validator_example.py:1-10]()

## Hook Types and Lifecycle Events

Claude Code supports several distinct hook types that fire at different points in the execution lifecycle. These hooks support both synchronous validation/interception and asynchronous execution or logging.

| Hook Type | When It Fires | Common Use Cases |
|-----------|--------------|------------------|
| `SessionStart` | At the beginning of every session, before any user interaction | Injecting instructions, setting environment variables. |
| `UserPromptSubmit` | When a user submits a prompt to the agent | Validating prompt safety, adding context, or blocking prompts. |
| `PreToolUse` | Before each tool execution (`Bash`, `Read`, `Write`, etc.) | Validation, security checks, command rewriting. [examples/hooks/bash_command_validator_example.py:5-7]() |
| `PostToolUse` | After each tool execution completes | Reacting to results, logging, providing feedback. |
| `Stop` | When the main agent considers stopping | Verifying task completion, running tests before exit. |
| `SubagentStop` | When a subagent considers stopping | Ensuring subagent tasks are complete. |
| `PreCompact` | Before context compaction | Adding critical info to be preserved in the summary. |
| `SessionEnd` | When the session ends | Cleanup, state preservation, logging. |
| `Notification` | When Claude sends a notification | Reacting to user-facing notifications. |
| `WorktreeCreate` | When a new worktree is created for a subagent | Environment setup, specialized initialization. |
| `DirectoryAdded` | After a new working directory is registered mid-session | Context updates for multi-repo sessions. |
| `TeammateIdle` | When a teammate in an Agent Team is idle | Orchestration and task handoff logic. |
| `EnterWorktree` | When switching between Claude-managed worktrees mid-session | Context switching and environment updates. |

Sources: [examples/hooks/bash_command_validator_example.py:5-7]()

## Handler Implementation & The `classic.*` Namespace

Mods and plugins implement hooks programmatically through a `register(on, options)` entry point, where event handlers take the signature `($, e, next)` [mods/README.md:3-5](). The engine uses the `classic.*` namespace to interoperate with traditional command-based and file-backed hook configurations while maintaining a unified event stream for runtime modules.

```ts
export const register: Register = (on, options) => {
  on('session.start', ($, e) => ({ cwd: e.cwd }))
  on('ui.open', ($, e, next) => {
    return next(e)
  })
}
```

Sources: [mods/README.md:3-5](), [mods/types/claude-code.d.ts:58-61]()

## Hook Execution Flow

The hook system integrates directly into the execution loop. Command-based hooks execute as child processes, and programmatic mod hooks evaluate within the engine's event subscription chain.

### Hook System Integration Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        USER_PROMPT["UserPrompt"]
        MODEL_THOUGHT["ModelReasoning"]
        MODEL_RESPONSE["FinalResponse"]
    end

    subgraph CodeEntitySpace
        S_START["SessionStartHook<br/>(session-start.sh)"]
        PRE_TOOL["PreToolUseHook<br/>(bash_command_validator_example.py)"]
        TOOL_EXEC["ToolSystem<br/>(BashTool/FileWriteTool)"]
        POST_TOOL["PostToolUseHook<br/>(Validation/Logging)"]
        STOP_HOOK["StopHook<br/>(TaskVerification)"]
    end

    S_START -->|"Injects additionalContext"| USER_PROMPT
    USER_PROMPT --> MODEL_THOUGHT
    MODEL_THOUGHT -->|"ToolCallRequest"| PRE_TOOL

    PRE_TOOL -->|"Exit 0: Allow"| TOOL_EXEC
    PRE_TOOL -->|"Exit 2: Block"| MODEL_THOUGHT

    TOOL_EXEC --> POST_TOOL
    POST_TOOL --> MODEL_THOUGHT
    MODEL_THOUGHT --> MODEL_RESPONSE
    MODEL_RESPONSE --> STOP_HOOK
```

Sources: [examples/hooks/bash_command_validator_example.py:78-79]()

## Hook Implementation Protocol

Claude Code supports two primary implementation styles: **Prompt-based** (recommended for LLM reasoning) and **Command-based** (for deterministic scripts).

### 1. Prompt-Based Hooks
These hooks use LLM-driven decision making for context-aware validation. They can inject instructions or modify behavior by returning structured JSON. For example, `SessionStart` hooks can provide `additionalContext` to guide the model's output style.

**Example Hook Specific Output (SessionStart):**
```json
{
  "hookSpecificOutput": {
    "hookEventName": "SessionStart",
    "additionalContext": "You are in 'explanatory' output style mode..."
  }
}
```

Sources: [mods/types/claude-code.d.ts:1-20]()

### 2. Command Hooks
These execute bash commands or scripts via standard I/O and exit codes. The system captures `stdout` for potential context injection and `stderr` for error reporting.

*   **Input**: Hooks receive input via `stdin` as a JSON object containing `tool_name` and `tool_input` [examples/hooks/bash_command_validator_example.py:58-69]().
*   **Exit Code 0**: Success. The operation continues normally [examples/hooks/bash_command_validator_example.py:66-66]().
*   **Exit Code 1**: Error. Stderr is shown to the user but not to Claude [examples/hooks/bash_command_validator_example.py:61-62]().
*   **Exit Code 2**: Block/Deny. The operation is cancelled. For `PreToolUse`, the tool is not run, and `stderr` is fed back to Claude as the tool result [examples/hooks/bash_command_validator_example.py:78-79]().

Sources: [examples/hooks/bash_command_validator_example.py:56-83]()

## Reference Implementation: Bash Command Validator

The `bash_command_validator_example.py` script demonstrates a `PreToolUse` hook that intercepts `Bash` tool calls to enforce best practices (e.g., suggesting `rg` over `grep`).

### Command Validation Logic

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        MODEL_PROMPT["ModelToolCallRequest<br/>(BashCommand)"]
    end

    subgraph CodeEntitySpace
        INPUT["json.load(sys.stdin)<br/>(examples/hooks/bash_command_validator_example.py)"]
        CHECK_TOOL{"tool_name == 'Bash'?"}
        REGEX["_validate_command()<br/>re.search(_VALIDATION_RULES)"]
        EXIT_0["sys.exit(0)<br/>(AllowExecution)"]
        EXIT_2["sys.exit(2)<br/>(BlockAndStderrFeedback)"]
    end

    MODEL_PROMPT --> INPUT
    INPUT --> CHECK_TOOL
    CHECK_TOOL -- "No" --> EXIT_0
    CHECK_TOOL -- "Yes" --> REGEX
    REGEX -- "No Match" --> EXIT_0
    REGEX -- "Match (e.g. grep)" --> EXIT_2
```

Sources: [examples/hooks/bash_command_validator_example.py:31-83]()

### Configuration Formats
Hooks can be configured in the global `settings.json` or within a plugin's manifest. The configuration defines which event triggers the hook and what command to execute.

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 /path/to/claude-code/examples/hooks/bash_command_validator_example.py"
          }
        ]
      }
    ]
  }
}
```

Sources: [examples/hooks/bash_command_validator_example.py:13-27]()

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [examples/mdm/README.md](examples/mdm/README.md)
- [examples/settings/README-hipaa.md](examples/settings/README-hipaa.md)
- [examples/settings/README.md](examples/settings/README.md)
- [examples/settings/managed-mcp-hipaa.json](examples/settings/managed-mcp-hipaa.json)
- [examples/settings/settings-hipaa.json](examples/settings/settings-hipaa.json)
- [feed.xml](feed.xml)

</details>



This page documents the Model Context Protocol (MCP) integration within Claude Code, detailing how external tools, prompts, and resources are discovered, authenticated, registered, and invoked via `$.mcp.call`.

For information on the general tool execution pipeline and permissions, see [Tool System & Permissions](3.2). For details on plugin-bundled MCP servers, see [Plugin System](3.6).

## MCP Architecture in Claude Code

The Model Context Protocol establishes a standardized communication layer between Claude Code and external services. This allows the agent system to leverage external tool definitions and resources without requiring hardcoded integrations.

### Data Flow and Entity Mapping

The following diagram maps natural language intents to the underlying code entities responsible for MCP connection handling and tool dispatch.

**Diagram: MCP Request Lifecycle and Entity Mapping**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserRequest["UserRequest: \"Use the GitHub MCP to list PRs\""]
    end

    subgraph "CodeEntitySpace"
        AgentLoop["AgentLoop"]
        ToolExecutor["ToolExecutor"]
        ConnectionManager["ConnectionManager"]
        McpCall["$.mcp.call"]
        TransportRPC["TransportRPC"]
    end

    UserRequest --> AgentLoop
    AgentLoop --> ToolExecutor
    ToolExecutor --> McpCall
    McpCall --> ConnectionManager
    ConnectionManager -->|"Wait up to 10s if connecting"| TransportRPC
```

Sources: [mods/types/claude-code.d.ts:93-101](), [examples/settings/README-hipaa.md:20-20]()

**Configuration Layers**
*   **User-level Configuration**: Stored in `~/.claude/mcp-servers.json`.
*   **Project-level Configuration**: Stored in `.claude/mcp-servers.json`.
*   **Managed Enterprise Configuration**: Enforced via `managed-mcp.json` or organization-wide settings, controlling allowed and denied servers [examples/settings/README-hipaa.md:20-20]().

Sources: [examples/settings/README-hipaa.md:20-20]()

## Transport Types and Connection Lifecycle

Claude Code supports multiple transport mechanisms for MCP communication:
*   **stdio**: Local process spawned and managed alongside the Claude Code session lifespan.
*   **SSE**: Server-Sent Events for remote cloud services, integrating automated OAuth flows.
*   **HTTP**: REST endpoints for stateless service calls.
*   **WebSocket**: Full-duplex real-time connections (`wss://`).

**Connection Resilience**
When executing tool calls in resumed sessions where an MCP server is still initializing, the engine prevents race conditions by waiting up to 10 seconds for the underlying `ConnectionManager` transport to settle before failing a call.

Sources: [mods/types/claude-code.d.ts:93-101]()

## Tool Discovery, Registration, and `$.mcp.call`

Discovered MCP tools are dynamically registered into the tool registry using a deterministic namespacing convention to prevent collisions.

**Naming Format**: `mcp__plugin_<plugin-name>_<server-name>__<tool-name>`

### Execution Flow
1.  **Server Discovery**: Configuration files (`mcp-servers.json`, `managed-mcp.json`, and plugin manifests) are scanned during session initialization.
2.  **Process Spawning & Handshake**: `ConnectionManager` initializes transport layers for each configured server.
3.  **Tool Registration**: Available tools are parsed and exposed to the agent loop.
4.  **Invocation**: When the model invokes an MCP tool, the execution passes through `$.mcp.call`, verifying connection readiness and dispatching the payload over the active transport channel.

Sources: [mods/types/claude-code.d.ts:93-101](), [examples/settings/README-hipaa.md:20-20]()

## Authentication, OAuth, and Enterprise Security Controls

Claude Code handles authentication flows for secure access to remote MCP services and enforces strict organizational compliance policies.

### Managed Security and Policy Mapping

The following diagram illustrates how natural language configuration commands and policy evaluations interface with the enterprise control layer for MCP servers.

**Diagram: Managed MCP Policy and Authentication Enforcement**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AddCommand["UserCommand: \"claude mcp add\""]
    end

    subgraph "CodeEntitySpace"
        ConfigValidator["ConfigValidator"]
        ManagedMcpPolicy["ManagedMcpPolicy"]
        OAuthHandler["OAuthHandler"]
        ConnectionManager["ConnectionManager"]
    end

    AddCommand --> ConfigValidator
    ConfigValidator --> ManagedMcpPolicy
    ManagedMcpPolicy -->|"Check allowManagedMcpServersOnly"| OAuthHandler
    OAuthHandler -->|"Redirect URI 127.0.0.1"| ConnectionManager
```

Sources: [examples/settings/settings-hipaa.json:7-13](), [examples/settings/README-hipaa.md:43-46]()

*   **OAuth Management**: Automated OAuth redirection utilizes `127.0.0.1` loopback bindings to satisfy authorization server requirements.
*   **Managed Restrictions**: Enterprise environments can restrict server execution using keys such as `allowManagedMcpServersOnly`, `allowedMcpServers`, and `deniedMcpServers` [examples/settings/settings-hipaa.json:7-13](). For instance, HIPAA-ready deployments explicitly restrict or deny unverified MCP connectors [examples/settings/settings-hipaa.json:9-13]().

Sources: [examples/settings/settings-hipaa.json:7-13](), [examples/settings/README-hipaa.md:43-46]()

---

# Page: Plugin & Skill Systems

# Plugin & Skill Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [demo.gif](demo.gif)
- [feed.xml](feed.xml)
- [plugins/README.md](plugins/README.md)

</details>



## Purpose and Scope

The plugin and skill systems provide structured extension mechanisms for Claude Code, allowing developers and organizations to inject custom behavior, tools, slash commands, specialized agents, lifecycle hooks, and Model Context Protocol (MCP) integrations without modifying core source code. This document covers plugin discovery across hierarchical scopes, trust dialogs, manifest formats, component loading mechanisms, and the `SKILL.md` skill format with its `allowed-tools` declarations.

For related subsystems, see [3.5 MCP Server Integration]() and [3.4 Hook System]().

Sources: [plugins/README.md:1-10](), [.claude-plugin/marketplace.json:1-10]()

## Plugin Discovery and Scopes

Plugins are discovered across four distinct hierarchical scopes. During startup, Claude Code scans these directories and evaluates them in order of precedence:

| Scope | Location | Precedence | Purpose |
|-------|----------|------------|---------|
| **Managed** | `.claude-plugin/marketplace.json` | Highest | Bundled official plugins distributed via marketplace registries [.claude-plugin/marketplace.json:1-10]() |
| **Project** | `.claude/plugins/` | Medium | Repository-specific extensions committed to project version control [plugins/README.md:25-26]() |
| **User** | `~/.claude/plugins/` | Low | Personal user-installed extensions available across projects |
| **Auto-load**| `.claude/skills/` | Lowest | Automatic local skill loading without formal marketplace registration [plugins/README.md:39-39]() |

### Discovery and Registration Flow

The discovery subsystem resolves plugin sources, verifies workspace trust requirements, and loads component definitions into core engines.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserAction["UserRunsPluginCommand"]
        PluginMarketplace["MarketplaceDirectory"]
    end

    subgraph "CodeEntitySpace"
        ScanManaged["loadMarketplaceManifest()"]
        ResolveSrc["resolvePluginSource()"]
        ScanProj["scanProjectPluginsDirectory()"]
        CheckTrust["verifyWorkspaceTrust()"]
        LoadComp["loadPluginComponents()"]
        RegEngine["registerWithEngine()"]
    end

    UserAction --> ScanManaged
    PluginMarketplace --> ScanManaged
    ScanManaged --> ResolveSrc
    ResolveSrc --> ScanProj
    ScanProj --> CheckTrust
    CheckTrust -->|Approved| LoadComp
    LoadComp --> RegEngine
```
Sources: [.claude-plugin/marketplace.json:1-150](), [plugins/README.md:1-35]()

## Trust Dialogs and Security Controls

Plugins execute code, register lifecycle hooks, and configure external tools, making security validation a critical step during loading.

1. **Trust Requirements**: Hooks and executable components originating from untrusted folders are strictly blocked. They require explicit workspace trust grants linked to the repository root [plugins/README.md:1-10]().
2. **Trust Dialog Presentation**: When an unverified plugin is discovered in project or user scopes, Claude Code displays an interactive trust prompt explicitly naming the root directory covered by the security grant.
3. **Skill Hardening & Sanitization**: Skills synced from external sources undergo strict text sanitization. Descriptions are cleaned, and skill execution blocks are prohibited from executing shell bang (`!`) commands or expanding `@` files to prevent command shadowing.

Sources: [plugins/README.md:1-43]()

## Plugin Manifest Format

### Marketplace Manifest (`marketplace.json`)
The `.claude-plugin/marketplace.json` registry file defines available plugins, their versioning metadata, repository sources (such as `git-subdir` pointers to external repositories), categories, and authors [.claude-plugin/marketplace.json:1-50]().

### Plugin Manifest (`plugin.json`)
Individual plugins contain a `.claude-plugin/plugin.json` descriptor defining their identity [plugins/README.md:35-37]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PluginMetadata["PluginMetadataDefinition"]
        PluginConfig["PluginConfigurationFiles"]
    end

    subgraph "CodeEntitySpace"
        MarketplaceJSON["marketplace.json"]
        PluginJSON["plugin.json"]
        CommandDir["commands/"]
        AgentDir["agents/"]
        SkillDir["skills/"]
        HookDir["hooks/"]
        MCPConfig[".mcp.json"]

        MarketplaceJSON --> PluginJSON
        PluginJSON --> CommandDir
        PluginJSON --> AgentDir
        PluginJSON --> SkillDir
        PluginJSON --> HookDir
        PluginJSON --> MCPConfig
    end

    PluginMetadata --> MarketplaceJSON
    PluginConfig --> PluginJSON
```
Sources: [.claude-plugin/marketplace.json:1-25](), [plugins/README.md:29-43]()

## Loading Mechanisms and Lifecycle

Plugins implement their runtime behavior through a standardized entry point or directory structure. Built-in mods and advanced plugins utilize a `register(on, options)` exported function pattern that wires engine event hooks (`$, e, next`) [plugins/README.md:1-43]().

- **Validation**: Plugins can be validated via CLI check utilities.
- **Testing Kit**: Testing utilities provide `test`, `describe`, `tier`, and mock bindings for verification.

Sources: [plugins/README.md:1-43]()

## Skill System & SKILL.md Format

Skills are encapsulated guideline files (`SKILL.md`) that provide instructions and declarative permissions for agents.

### Skill Structure and allowed-tools

Each skill defines metadata headers and instructions, accompanied by strict `allowed-tools` declarations that limit which core tools the agent may invoke while the skill is active.

```
skill-name/
└── SKILL.md     # Markdown guidelines & allowed-tools metadata
```

- **allowed-tools Declarations**: Restricts tool usage to prevent unauthorized system access during specialized workflows.
- **Context Injection**: Skills are loaded dynamically when user prompts match registered skill trigger criteria, injecting domain-specific instructions into the agent's context window.

Sources: [plugins/README.md:37-41]()

---
Sources: [.claude-plugin/marketplace.json:1-150](), [plugins/README.md:1-53]()

---

# Page: Sandbox Environment

# Sandbox Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [examples/settings/settings-bash-sandbox.json](examples/settings/settings-bash-sandbox.json)
- [examples/settings/settings-lax.json](examples/settings/settings-lax.json)
- [examples/settings/settings-strict.json](examples/settings/settings-strict.json)
- [feed.xml](feed.xml)

</details>



## Purpose and Scope

The Sandbox Environment provides isolated execution for the `Bash` tool, restricting its access to the filesystem and network [examples/settings/settings-bash-sandbox.json:3-17](). This system prevents malicious or accidental commands from accessing unauthorized resources, reading sensitive files, or making external network connections. The sandbox operates at the tool level, intercepting Bash command execution before it reaches the shell.

The `sandbox` property in configuration applies specifically to the `Bash` tool; it does not apply to other tools like `Read`, `Write`, `WebSearch`, `WebFetch`, MCP servers, hooks, or internal slash commands. Filesystem restrictions also support glob patterns, with robust handling on Linux for paths containing brackets like `[user-id]` route folders [CHANGELOG.md:13]().

Sources: [examples/settings/settings-bash-sandbox.json:3-17](), [CHANGELOG.md:13]()

---

## Architecture Overview

The sandbox wraps the tool execution layer, creating an isolated environment with configurable restrictions [examples/settings/settings-bash-sandbox.json:3-17](). When enabled, all Bash commands execute within this boundary unless explicitly excluded [examples/settings/settings-bash-sandbox.json:3-7](). At the container or system level, network egress is controlled via firewall scripts using `iptables` and `ipset`.

### Sandbox Execution Data Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserPrompt["UserNaturalLanguageCommand"]
    end

    subgraph "AgentLayer"
        Agent["AgentClass"]
        Task["TaskToolSubagents"]
    end
    
    subgraph "ToolExecutionLayer"
        BashTool["BashTool.ts"]
        PermissionCheck["PermissionManager.check()"]
        SandboxCheck["SandboxValidator"]
    end
    
    subgraph "SandboxEnvironment"
        SandboxEnabled["sandbox.enabled"]
        AutoApprove["autoAllowBashIfSandboxed"]
        IsExcluded["excludedCommands"]
        NetworkRestrict["network.allowedDomains"]
        ExecuteCommand["spawnIsolatedProcess()"]
    end
    
    subgraph "ShellLayer"
        BashShell["/bin/bash"]
        ZshShell["/bin/zsh"]
        PWSH["pwsh (Windows)"]
    end
    
    UserPrompt --> Agent
    Agent --> BashTool
    Task --> BashTool
    BashTool --> PermissionCheck
    PermissionCheck --> SandboxCheck
    SandboxCheck --> SandboxEnabled
    
    SandboxEnabled -->|"Yes"| AutoApprove
    SandboxEnabled -->|"No"| BashShell
    
    AutoApprove -->|"Yes"| IsExcluded
    AutoApprove -->|"No"| PermissionCheck
    
    IsExcluded -->|"No"| NetworkRestrict
    IsExcluded -->|"Yes"| BashShell
    
    NetworkRestrict --> ExecuteCommand
    ExecuteCommand --> BashShell
    ExecuteCommand --> ZshShell
    ExecuteCommand --> PWSH
```

Sources: [examples/settings/settings-bash-sandbox.json:1-18]()

---

## Configuration Hierarchy

Sandbox settings follow the standard Claude Code configuration hierarchy. Security-critical flags like `allowManagedPermissionRulesOnly` and `allowManagedHooksOnly` are typically enforced at the enterprise level via `managed-settings.json` [examples/settings/settings-strict.json:12-13](). The hierarchy ensures that organizational policies take precedence over local user or project-level configurations.

### Configuration Resolution

```mermaid
graph LR
    subgraph "ConfigurationFiles"
        ManagedSettings["managed-settings.json"]
        UserSettings["settings.json"]
        ProjectSettings[".claude/settings.json"]
        LocalSettings["settings.local.json"]
    end
    
    subgraph "ResolvedCodeEntities"
        EffectiveConfig["ConfigManager.getSettings()"]
        SandboxEnabled["settings.sandbox.enabled"]
        AutoAllow["settings.sandbox.autoAllowBashIfSandboxed"]
        NetworkConfig["settings.sandbox.network"]
        ExcludedCmds["settings.sandbox.excludedCommands"]
    end
    
    ManagedSettings -->|"HighestPriority"| EffectiveConfig
    UserSettings --> EffectiveConfig
    ProjectSettings --> EffectiveConfig
    LocalSettings -->|"LowestPriority"| EffectiveConfig
    
    EffectiveConfig --> SandboxEnabled
    EffectiveConfig --> AutoAllow
    EffectiveConfig --> NetworkConfig
    EffectiveConfig --> ExcludedCmds
```

Sources: [examples/settings/settings-bash-sandbox.json:1-18](), [examples/settings/settings-strict.json:12-13]()

---

## Core Configuration Options

### `sandbox.enabled`

Activates the sandbox for all `Bash` tool invocations [examples/settings/settings-bash-sandbox.json:4-4](). When `true`, commands execute within the isolated environment unless explicitly excluded [examples/settings/settings-bash-sandbox.json:3-7](). 

**Default:** `false`

### `sandbox.autoAllowBashIfSandboxed`

When `true`, automatically approves Bash commands that will execute in the sandbox, bypassing the interactive prompt [examples/settings/settings-bash-sandbox.json:5-5](). 

**Default:** `false`  

### `sandbox.allowUnsandboxedCommands`

Controls whether commands can execute outside the sandbox when the sandbox is enabled [examples/settings/settings-bash-sandbox.json:6-6](). If set to `false`, any command that cannot be sandboxed (or is not excluded) will be blocked [examples/settings/settings-bash-sandbox.json:6-6]().

**Default:** `true`

### `sandbox.excludedCommands`

An array of command patterns that bypass sandbox restrictions [examples/settings/settings-bash-sandbox.json:7-7](). Commands matching these patterns execute with normal filesystem and network access [examples/settings/settings-bash-sandbox.json:7-7]().

```json
{
  "sandbox": {
    "excludedCommands": ["git", "npm", "docker"]
  }
}
```

**Warning:** Excluded commands run with unrestricted access. Only exclude trusted commands.

### `sandbox.enableWeakerNestedSandbox`

A setting that allows for nested sandboxing environments even if they provide weaker isolation than the primary sandbox [examples/settings/settings-bash-sandbox.json:16-16]().

Sources: [examples/settings/settings-bash-sandbox.json:1-18](), [examples/settings/settings-strict.json:15-27]()

---

## Network Isolation

The sandbox implements fine-grained network restrictions, controlling which domains and protocols commands can access [examples/settings/settings-bash-sandbox.json:8-15](). 

### `sandbox.network.allowedDomains`

A whitelist of domains that sandboxed commands can access [examples/settings/settings-bash-sandbox.json:12-12](). Supports exact matches and wildcards [examples/settings/settings-bash-sandbox.json:12-12]().

**Default:** `[]` (no external domains allowed)

### `sandbox.network.allowUnixSockets` and `allowAllUnixSockets`

Controls access to Unix sockets [examples/settings/settings-bash-sandbox.json:9-10](). `allowUnixSockets` takes an array of specific paths, while `allowAllUnixSockets` is a boolean toggle [examples/settings/settings-bash-sandbox.json:9-10]().

### `sandbox.network.allowLocalBinding`

Determines if sandboxed processes are allowed to bind to local ports (e.g., starting a local dev server) [examples/settings/settings-bash-sandbox.json:11-11]().

### `sandbox.network.httpProxyPort` and `sandbox.network.socksProxyPort`

Configure proxy ports for sandboxed network traffic [examples/settings/settings-bash-sandbox.json:13-14](). This enables traffic inspection or routing through corporate filters [examples/settings/settings-bash-sandbox.json:13-14]().

Sources: [examples/settings/settings-bash-sandbox.json:8-15](), [examples/settings/settings-strict.json:18-25]()

---

## Permission Flow with Sandbox

The sandbox integrates with the permission system. If `autoAllowBashIfSandboxed` is enabled, the permission manager can bypass the interactive prompt for Bash commands [examples/settings/settings-bash-sandbox.json:5-5](). 

### Tool Permission Logic

```mermaid
sequenceDiagram
    participant Agent
    participant BashTool
    participant PermissionSystem
    participant SandboxRuntime
    participant Shell
    
    Agent->>BashTool: call(command)
    BashTool->>PermissionSystem: checkPermission("Bash", command)
    
    alt Permission Explicitly Allowed
        PermissionSystem->>BashTool: "allow"
    else Permission Denied
        PermissionSystem-->>Agent: "deny" (Error)
    else Permission Requires Ask
        PermissionSystem->>PermissionSystem: check autoAllowBashIfSandboxed
        alt autoAllowBashIfSandboxed=true AND sandbox.enabled=true
            PermissionSystem->>BashTool: "allow" (Auto)
        else
            PermissionSystem->>Agent: Request User Approval
            Agent->>PermissionSystem: User Decision
        end
    end
    
    BashTool->>SandboxRuntime: execute(command)
    SandboxRuntime->>SandboxRuntime: check excludedCommands
    
    alt Command Excluded
        SandboxRuntime->>Shell: exec(command)
    else Command Not Excluded
        SandboxRuntime->>SandboxRuntime: applyNetworkRules()
        SandboxRuntime->>Shell: execInSandbox(command)
    end
    
    Shell-->>SandboxRuntime: Stdout/Stderr
    SandboxRuntime-->>BashTool: Result
    BashTool-->>Agent: tool_result
```

Sources: [examples/settings/settings-bash-sandbox.json:3-7]()

---

## Example Configurations

### Strict Sandbox (Enterprise)
Maximum isolation with no auto-approval and blocked web tools [examples/settings/settings-strict.json:1-28]().

```json
{
  "permissions": {
    "ask": ["Bash"],
    "deny": ["WebSearch", "WebFetch"]
  },
  "allowManagedPermissionRulesOnly": true,
  "sandbox": {
    "autoAllowBashIfSandboxed": false,
    "network": {
      "allowedDomains": []
    }
  }
}
```

### Development Sandbox
Allows auto-approval for sandboxed commands to increase velocity while maintaining network isolation [examples/settings/settings-bash-sandbox.json:1-18]().

```json
{
  "sandbox": {
    "enabled": true,
    "autoAllowBashIfSandboxed": true,
    "network": {
      "allowedDomains": ["*.github.com", "*.npmjs.org"]
    }
  }
}
```

Sources: [examples/settings/settings-strict.json:1-28](), [examples/settings/settings-bash-sandbox.json:1-18]()

---

# Page: UI/UX & Terminal Integration

# UI/UX & Terminal Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [feed.xml](feed.xml)
- [mods/README.md](mods/README.md)
- [mods/telemetry/tests/fixtures/first-party-session.ts](mods/telemetry/tests/fixtures/first-party-session.ts)
- [mods/telemetry/tests/fixtures/index.ts](mods/telemetry/tests/fixtures/index.ts)
- [mods/telemetry/tests/register.test.ts](mods/telemetry/tests/register.test.ts)
- [mods/types/claude-code.d.ts](mods/types/claude-code.d.ts)

</details>



## Purpose and Scope

This document details Claude Code's terminal user interface (TUI) and interactive subsystem, covering the React-based terminal rendering engine, multi-surface rendering (`terminal`, `desktop`, `vscode`, `mobile`), input handling and keybindings, status line mechanics, file suggestion autocomplete, and deep IDE integrations including VS Code and DevContainers.

Sources: [CHANGELOG.md:1-53](), [mods/types/claude-code.d.ts:21-44]()

---

## Terminal UI Architecture & Surfaces

Claude Code renders complex UI hierarchies inside standard terminal emulators using a custom React-based terminal rendering engine paired with a pure TypeScript layout system [CHANGELOG.md:1-53](). 

### Surfaces and UI Components
The engine abstracts rendering across multiple target surfaces (`terminal`, `desktop`, `vscode`, `mobile`) via the UI mounting and resolution APIs declared in `mods/types/claude-code.d.ts`:
- **`$.ui.mount`**: Mounts a component on a specified surface (`terminal`, `desktop`, `vscode`, `mobile`) for testing and interactive rendering [mods/types/claude-code.d.ts:33-34]().
- **`$.ui.resolve`**: Resolves primitive UI drawing elements (`Box`, `Text`, `Button`, etc.) for active render hooks [mods/types/claude-code.d.ts:22-23]().

**Diagram: UI Surface and Rendering Pipeline**
```mermaid
graph TB
    subgraph "Engine_Space"
        AppState["AppState"]
        Renderer["ReactTerminalRenderer"]
        TSLayout["PureTSLayoutEngine"]
    end

    subgraph "Surface_Targets"
        Terminal["terminalSurface"]
        VSCode["vscodeSurface"]
        Desktop["desktopSurface"]
        Mobile["mobileSurface"]
    end

    subgraph "UI_Primitives"
        Box["BoxComponent"]
        Text["TextComponent"]
        Button["ButtonComponent"]
    end

    AppState --> Renderer
    Renderer --> TSLayout
    TSLayout --> Box
    TSLayout --> Text
    TSLayout --> Button
    
    Box --> Terminal
    Box --> VSCode
    Box --> Desktop
    Box --> Mobile
    
    Text --> Terminal
    Text --> VSCode
    Text --> Desktop
    Text --> Mobile
    
    Button --> Terminal
    Button --> VSCode
    Button --> Desktop
    Button --> Mobile
```
Sources: [mods/types/claude-code.d.ts:21-44](), [CHANGELOG.md:1-53]()

- **Accessibility Mode:** Screen reader support can be activated via `--ax-screen-reader`, `CLAUDE_AX_SCREEN_READER=1`, or the `axScreenReader` setting, enabling plain-text rendering and word/line deletion announcements [CHANGELOG.md:1-53]().
- **Flicker-Free Rendering:** Alt-screen rendering with virtualized scrollback is toggleable via `CLAUDE_CODE_NO_FLICKER=1` [CHANGELOG.md:1-53]().

Sources: [CHANGELOG.md:1-53](), [mods/types/claude-code.d.ts:21-44]()

---

## Input System & Keybindings

The input handler processes user keystrokes, clipboard pastes, and specialized keyboard modes.

### Keybinding Reference

| Keybinding | Action | Context |
|------------|--------|---------|
| `Enter` | Submit message / Toggle config | Standard input / `/config` [CHANGELOG.md:1-53]() |
| `Space` | Toggle config setting | `/config` [CHANGELOG.md:1-53]() |
| `Shift+Enter` | Insert newline | Multi-line input [CHANGELOG.md:1-53]() |
| `Meta+Enter` | Insert newline | Multi-line input [CHANGELOG.md:1-53]() |
| `Ctrl+C` | Cancel / Interrupt | Standard interrupt [CHANGELOG.md:1-53]() |
| `Ctrl+D` | Exit session | End of input [CHANGELOG.md:1-53]() |
| `Ctrl+E` | Jump to end of line | Prompt editing [CHANGELOG.md:1-53]() |
| `Ctrl+X` | Delete renamed-branch worktrees | Agent view [CHANGELOG.md:1-53]() |
| `Ctrl+_` | Undo prompt input | Prompt editing [CHANGELOG.md:1-53]() |
| `Cmd+Delete` | Delete to start of line | Supported terminals [CHANGELOG.md:1-53]() |
| `Tab` | Accept autocomplete | Suggestion visible [CHANGELOG.md:1-53]() |
| `Up/Down` | History navigation | Input prompt [CHANGELOG.md:1-53]() |
| `v` / `V` | Vim visual / visual-line mode | Advanced selection [CHANGELOG.md:1-53]() |
| `Esc` | Save & Close / Cancel | `/config` [CHANGELOG.md:1-53](), Theme editor, session picker [CHANGELOG.md:1-53]() |
| `Esc Esc` | Open rewind menu | Idle prompt [CHANGELOG.md:1-53]() |
| `←` (Left) | Open Agents view | Foreground session [CHANGELOG.md:1-53]() |

Sources: [CHANGELOG.md:1-53]()

- **Kitty Protocol & Vim Mode:** Claude Code supports the Kitty keyboard protocol for precise key modifier tracking and cleanup on exit [CHANGELOG.md:1-53](). Left arrow (`←`) on empty prompts opens the agent view from `NORMAL` or `INSERT` Vim modes [CHANGELOG.md:1-53]().
- **Mouse & Dictation:** Mouse clicks are supported for multi-select menus (toggleable via `CLAUDE_CODE_DISABLE_MOUSE_CLICKS=1`) [CHANGELOG.md:1-53](). Voice dictation handles space-less languages (Japanese, Chinese, Thai) with optimized auto-submit logic [CHANGELOG.md:1-53]().

Sources: [CHANGELOG.md:1-53]()

---

## Status Line and Theming

The status line displays real-time execution telemetry, git branch states, trust flags, and auto-compact context metrics.

```mermaid
graph LR
    subgraph "Data_Providers"
        GitState["gitBranchStatus"]
        TrustState["workspaceTrust"]
        ModelInfo["modelSourcePin"]
        ContextIndicator["autoCompactIndicator"]
    end

    subgraph "UI_Components"
        Renderer["StatusLineRenderer"]
        ThemeEngine["ThemeEngine"]
    end

    GitState --> Renderer
    TrustState --> Renderer
    ModelInfo --> Renderer
    ContextIndicator --> Renderer
    Renderer --> TerminalFooter["terminalFooterView"]
    ThemeEngine --> TerminalFooter
```
Sources: [CHANGELOG.md:1-53]()

- **Custom Themes:** User-defined themes are loaded from `~/.claude/themes/` or configured via `/theme` [CHANGELOG.md:1-53]().
- **Dynamic Workflow Size:** The status line exposes current workflow scale metrics with links to `/config` adjustments [CHANGELOG.md:1-53]().

Sources: [CHANGELOG.md:1-53]()

---

## Visual Feedback & Diff Pane Rendering

Interactive panels and tool execution output are managed through specialized view controllers.

### Diff Pane Rendering Architecture
The diff mod uses `paneView` located in `mods/diff/hooks/views/pane-view.tsx` to manage side-by-side or dialog-based views depending on terminal width constraints [mods/types/claude-code.d.ts:21-44]().

**Diagram: Diff Pane Controller Flow**
```mermaid
graph TD
    A["paneView(kit, model, seat)"] --> B{"model.isFullscreen"};
    B -- No --> C{"seat.terminalColumns < OPEN_MIN_COLUMNS"};
    C -- Yes --> D["dimNote(kit, RESIZE_TERMINAL_TEXT)"];
    C -- No --> E["sidebarPane(insetOf(kit), model)"];
    B -- Yes --> F["dialogPane(kit, model)"];

    E --> G["headerView(kit, model)"];
    F --> G;

    subgraph "Code_Entities"
        paneView["mods/diff/hooks/views/pane-view.tsx"]
        headerView["mods/diff/hooks/views/sections/header-view.tsx"]
    end

    paneView --> A;
    headerView --> G;
```
Sources: [mods/types/claude-code.d.ts:21-44](), [CHANGELOG.md:1-53]()

- **Streaming and Error Alerts:** Tool executions stream output dynamically. MCP connection failures display HTTP error details in `/mcp` [CHANGELOG.md:1-53]().
- **Cursor Focus:** Plugin and settings panels shift terminal cursor focus to active rows to assist screen readers and magnification tools [CHANGELOG.md:1-53]().

Sources: [CHANGELOG.md:1-53](), [mods/types/claude-code.d.ts:21-44]()

---

## IDE Integration & Surfaces

Claude Code interfaces with modern IDEs and container runtimes.

- **VS Code & DevContainers:** The `.devcontainer/devcontainer.json` file configures pre-installed extensions and terminal profiles [CHANGELOG.md:1-53](). A `postStartCommand` initializes container network security [CHANGELOG.md:1-53]().
- **Deep Linking:** External applications can invoke prompts via custom protocol schemes, enforcing safety reviews for long pre-filled inputs [CHANGELOG.md:1-53]().

Sources: [CHANGELOG.md:1-53]()

---

## File Suggestions & Autocomplete

- **Bash Mode (`!`):** Real-time file path autocomplete operates interactively during bash command composition [CHANGELOG.md:1-53]().
- **Slash Commands:** `/plugin` autocomplete integrates marketplace plugin listings [CHANGELOG.md:1-53]().
- **VCS Exclusions:** Metadata directories from alternative version control systems such as Jujutsu (`.jj`) and Sapling (`.sl`) are automatically excluded from autocomplete indexes [CHANGELOG.md:1-53]().

Sources: [CHANGELOG.md:1-53]()

---

# Page: Built-in Mods

# Built-In Mods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mods/README.md](mods/README.md)
- [mods/telemetry/tests/fixtures/first-party-session.ts](mods/telemetry/tests/fixtures/first-party-session.ts)
- [mods/telemetry/tests/fixtures/index.ts](mods/telemetry/tests/fixtures/index.ts)
- [mods/telemetry/tests/register.test.ts](mods/telemetry/tests/register.test.ts)
- [mods/types/claude-code.d.ts](mods/types/claude-code.d.ts)

</details>



This page provides a high-level overview of the built-in modifications (`mods/`) that ship with Claude Code. Mods are first-party plugins implemented as hooks modules, each featuring a `register(on, options)` entrypoint that hooks into engine events using functions `($, e, next)` [mods/README.md:1-6](). They extend Claude Code's functionality and are an integral part of its operation. This section introduces each built-in mod and links to dedicated child pages for detailed technical documentation.

Sources:
* [mods/README.md:1-6]()

## Mod SDK: Engine Interface, Hooks & Noun Contracts

The Mod SDK defines the type declarations and interfaces under `mods/types/claude-code.d.ts` for developing mods and plugins [mods/types/claude-code.d.ts:1-14](). It includes TypeScript declarations for the `Register` signature, the `EngineInterface` (`$`), event hook signatures (`$`, `e`, `next`), and the noun-contract pattern for extending `$` via `engine.create`.

### Mod SDK & Engine Architecture

```mermaid
graph TD
    A["UserPluginOrBuiltInMod"] -->| "Exports register: Register" | B["ModsModuleEntrypoint"]
    B -->| "Receives EngineInterface ($) & on" | C["claudeEngineHost"]
    C -->| "Provides Type Declarations" | D["claudeCodeDts"]
    C -->| "Extends via engine.create Noun Contract" | E["EngineInterfaceExtensions"]
```
Sources:
* [mods/types/claude-code.d.ts:1-91]()
* [mods/README.md:84-112]()

For details, see [Mod SDK: Engine Interface, Hooks & Noun Contracts](#4.1).

Sources:
* [mods/types/claude-code.d.ts:1-91]()
* [mods/README.md:84-112]()

## Diff Mod

The Diff Mod (`mods/diff`) provides the `/diff` pane, which displays the session's uncommitted changes file by file with their hunks [mods/README.md:11](). It refreshes automatically as Claude edits files and runs commands, integrating with the underlying Git repository backend and rendering pane state models.

### Diff Mod Code Entity Architecture

```mermaid
graph TD
    A["UserCommandDiff"] --> B["GitBackendOf"]
    B --> C["PaneModelOf"]
    C --> D["RenderPane"]
    D --> E["TerminalDesktopSurface"]
```
Sources:
* [mods/README.md:11]()

For details, see [Diff Mod](#4.2).

Sources:
* [mods/README.md:11]()

## Telemetry Mod

The Telemetry Mod (`mods/telemetry`) adds the `$.telemetry` noun to the `EngineInterface`, exposing `log` and `mark` methods for recording first-party analytics rows [mods/README.md:12](). It features entry validation, event prefixes, choice tokens, and batch transmission, while respecting analytics-off settings.

### Telemetry Noun Contract

```mermaid
classDiagram
    class EngineInterface {
        +telemetry: Telemetry
    }
    class Telemetry {
        +log(entry: TelemetryLogEntry): void
        +mark(entry: TelemetryMarkEntry): void
    }
    class TelemetryLogEntry {
        +event: string
        +props: object
    }
    class TelemetryMarkEntry {
        +mark: string
        +props: object
    }
    EngineInterface -- Telemetry
```
Sources:
* [mods/README.md:12]()
* [mods/README.md:90-91]()

For details, see [Telemetry Mod](#4.3).

Sources:
* [mods/README.md:12]()
* [mods/README.md:90-91]()

## Agents-MD Mod

The Agents-MD Mod (`mods/agents-md`) loads `AGENTS.md` as project instructions according to configured operational modes [mods/README.md:13](). Supported modes include:
*   `claude-md-or-agents-md` (default): Loads `AGENTS.md` when no `CLAUDE.md` is present.
*   `claude-md-and-agents-md`: Loads `AGENTS.md` alongside `CLAUDE.md`.
*   `managed-only`: Discards local instructions, retaining only organization instructions.
*   `claude-md`: Restricts project instructions strictly to `CLAUDE.md`.

For details, see [Agents-MD Mod](#4.4).

Sources:
* [mods/README.md:13]()

## Sec-Default Mod

The Sec-Default Mod (`mods/sec-default`) secures organizational boundaries by ensuring classic hooks, prompt content, managed settings, and tool policies remain isolated from user-installed plugins [mods/README.md:10](). Operating as the outermost layer, it enforces tool-registration refusals and strict policy layers.

For details, see [Sec-Default Mod](#4.5).

Sources:
* [mods/README.md:10]()

## Mod Testing & CI

The Claude Code testing framework (`claude-code/testing`) offers utilities (`test`, `describe`, `tier`, `mock.clock`, `mock.env`, `mock.store`) for verifying mod behavior [mods/README.md:25-40](). Tests execute via `claude plugin test <dir>` [mods/README.md:26](), and typechecking is enforced across hooks and test suites using `mods/tsconfig.json`.

For details, see [Mod Testing & CI](#4.6).

Sources:
* [mods/README.md:25-40]()

---

# Page: Mod SDK: Engine Interface, Hooks & Noun Contracts

# Mod SDK: Engine Interface, Hooks & Noun Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mods/README.md](mods/README.md)
- [mods/telemetry/tests/fixtures/first-party-session.ts](mods/telemetry/tests/fixtures/first-party-session.ts)
- [mods/telemetry/tests/fixtures/index.ts](mods/telemetry/tests/fixtures/index.ts)
- [mods/telemetry/tests/register.test.ts](mods/telemetry/tests/register.test.ts)
- [mods/types/claude-code.d.ts](mods/types/claude-code.d.ts)

</details>



## Purpose & Scope

The Claude Code Mod SDK provides a strongly-typed extension framework for first-party built-in mods (`sec-default`, `diff`, `telemetry`, `agents-md`) and user plugins `[mods/README.md:8-13]`. Mods execute within a restricted ES module runtime (no DOM, no Node.js built-ins) where all interactions with the core engine are mediated through the `EngineInterface` (`$`) `[mods/types/claude-code.d.ts:16-20]`. Type safety is enforced via `mods/types/claude-code.d.ts` and checked using `tsc -p mods/tsconfig.json` `[mods/README.md:81-82]`.

Sources:
* `[mods/types/claude-code.d.ts:1-20]()`
* `[mods/README.md:1-14]()`
* `[mods/README.md:81-82]()`

---

## Register Signature & Hooks Module Structure

The entry point for any Claude Code mod is the `register` function, which adheres to the `Register` type declaration `[mods/types/claude-code.d.ts:57-61]`. It receives two parameters: `on` (for registering event hooks) and `options` (mod-specific configuration) `[mods/README.md:3-4]`.

Hooks modules are pure ES modules (`.ts`, `.tsx`, `.jsx`, `.js`, `.mjs`, `.cjs`, `.mts`, `.cts`) and cannot use `require` `[mods/types/claude-code.d.ts:18-20]`. They import type definitions directly from `'claude-code'`:

```typescript
import type { Register, On, EngineInterface } from 'claude-code'
```
`[mods/types/claude-code.d.ts:12-13]`

```mermaid
graph TD
    NaturalLanguage["ModEntryPointSpecification"] --> CodeEntity["export const register: Register = (on, options) => { ... }"]
    CodeEntity --> FileType["mods/types/claude-code.d.ts"]
    FileType --> ModuleExecution["ESModuleRuntime"]

    subgraph "Code Entity Space"
        CodeEntity
        FileType
        ModuleExecution
    end
```
Title: "Natural Language to Code Entity Space: Mod Registration Flow"
Sources:
* `[mods/types/claude-code.d.ts:12-20]()`
* `[mods/types/claude-code.d.ts:57-61]()`
* `[mods/README.md:3-6]()`

---

## EngineInterface ($) & Nouns

The `EngineInterface`, aliased as `$`, is the primary mechanism through which mods interact with subsystems `[mods/types/claude-code.d.ts:93-94]`. Nouns organize engine capabilities into distinct namespaces such as `$.session`, `$.command`, `$.ui`, `$.agent`, `$.tool`, `$.telemetry`, `$.clock`, `$.env`, `$.store`, and `$.process` `[mods/types/claude-code.d.ts:93-149]`, `[mods/README.md:12-12]`.

```mermaid
graph TD
    EngineInterfaceDecl["EngineInterface in mods/types/claude-code.d.ts"] --> SessionNoun["$.session"]
    EngineInterfaceDecl --> CommandNoun["$.command"]
    EngineInterfaceDecl --> UINoun["$.ui"]
    EngineInterfaceDecl --> AgentNoun["$.agent"]
    EngineInterfaceDecl --> ToolNoun["$.tool"]
    EngineInterfaceDecl --> TelemetryNoun["$.telemetry"]
    EngineInterfaceDecl --> ClockNoun["$.clock"]
    EngineInterfaceDecl --> EnvNoun["$.env"]
    EngineInterfaceDecl --> StoreNoun["$.store"]
    EngineInterfaceDecl --> ProcessNoun["$.process"]

    SessionNoun --> SessionStartMethod["$.session.start"]
    CommandNoun --> CommandRunMethod["$.command.run"]
    UINoun --> UIMountMethod["$.ui.mount"]
    AgentNoun --> AgentListMethod["$.agent.list"]
    TelemetryNoun --> TelemetryLogMethod["$.telemetry.log"]
```
Title: "EngineInterface Nouns and Code Entity Mapping"
Sources:
* `[mods/types/claude-code.d.ts:93-149]()`
* `[mods/README.md:12-12]()`
* `[mods/README.md:58-59]()`

---

## Event Hook Signatures ($, e, next) & StarNext Narrowing

Event handlers registered via `on` receive three arguments: `$` (`EngineInterface`), `e` (event object), and `next` (continuation function) `[mods/README.md:3-5]`. 

Cooperative event handling allows multiple plugins to intercept events. Calling `next(e)` delegates control to subsequent handlers in the chain `[mods/README.md:53-56]`. The `StarNext` pattern enforces type safety by narrowing the return type of the handler: if `next` is invoked, the return type aligns with the continuation result; if omitted, the handler must return a value fulfilling the specific event contract.

```typescript
on('session.start', ($, e, next) => {
  return next(e)
})
```
`[mods/README.md:53-56]`

Sources:
* `[mods/README.md:3-5]()`
* `[mods/README.md:53-56]()`

---

## UI Component Rendering & Props

UI rendering in mods is performed via `$.ui.mount()` `[mods/types/claude-code.d.ts:32-34]` and element resolution through `$.ui.resolve(e)` `[mods/types/claude-code.d.ts:22-23]`. Component properties are strongly typed using `RenderInput<Component>` templates.

```mermaid
graph TD
    RenderInputStruct["RenderInput in mods/types/claude-code.d.ts"] --> ComponentField["component"]
    RenderInputStruct --> SurfaceField["surface"]
    RenderInputStruct --> RequestIdField["requestId"]
    RenderInputStruct --> ViewportField["viewport"]
    RenderInputStruct --> PropsField["props"]

    subgraph "Surface Rendering"
    UIMountCall["$.ui.mount"] --> RenderInputStruct
    UIResolveCall["$.ui.resolve"] --> ElementTable["ResolutionTable"]
    end
```
Title: "UI Component RenderInput Structure and Surface Binding"
Sources:
* `[mods/types/claude-code.d.ts:21-24]()`
* `[mods/types/claude-code.d.ts:32-34]()`

---

## Noun-Contract Pattern for Extending $ via engine.create

The noun-contract pattern allows mods to extend `EngineInterface` (`$`) with new custom subsystems `[mods/README.md:84-108]`. 

### Architecture and Enforcement

1. **Dedicated Contract File**: A mod defining a noun places its type definitions in `types/index.d.ts` without imports, exporting types named after the PascalCase noun and extending `EngineInterface` via module augmentation `[mods/README.md:85-91]`.
2. **Declaration Merging**: 
   ```typescript
   export type Telemetry = { /* ... */ }
   declare module 'claude-code' {
     interface EngineInterface { telemetry: Telemetry }
   }
   ```
   `[mods/types/claude-code.d.ts:86-89]`
3. **Implementation via `engine.create`**: The mod's `engine.create` hook returns the runtime implementation, type-checked against `EngineInterface['<nounName>']` `[mods/README.md:93-97]`.
4. **Cross-Mod Consumption**: Other modules consume the noun via `$` (e.g., `$.telemetry.log(...)`), type-checked globally because `mods/tsconfig.json` includes `*/types/**/*.d.ts` `[mods/README.md:98-101]`.
5. **Testing Providers**: Test suites seat providers via inline plugins that implement `engine.create` for the target noun `[mods/README.md:102-107]`.

```mermaid
graph TD
    NaturalLanguageSpace["PluginNounExtensionRequest"] --> ContractDefinition["types/index.d.ts"]
    ContractDefinition --> EngineCreateImpl["engine.create"]
    EngineCreateImpl --> TSConfigCheck["mods/tsconfig.json"]
    TSConfigCheck --> GlobalEngineInterface["EngineInterface"]

    subgraph "Code Entity Space"
        ContractDefinition
        EngineCreateImpl
        TSConfigCheck
        GlobalEngineInterface
    end
```
Title: "Natural Language to Code Entity Space: Noun-Contract Pattern"
Sources:
* `[mods/types/claude-code.d.ts:83-91]()`
* `[mods/README.md:84-108]()`
* `[mods/tsconfig.json:1-17]()`

---

# Page: Diff Mod

# Diff MoD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mods/diff/README.md](mods/diff/README.md)
- [mods/diff/hooks/register.ts](mods/diff/hooks/register.ts)
- [mods/diff/tests/fixtures/in-repository.ts](mods/diff/tests/fixtures/in-repository.ts)
- [mods/diff/tests/fixtures/index.ts](mods/diff/tests/fixtures/index.ts)
- [mods/diff/tests/fixtures/wheel-over-list.ts](mods/diff/tests/fixtures/wheel-over-list.ts)
- [mods/diff/tests/register.test.ts](mods/diff/tests/register.test.ts)
- [mods/diff/tests/views.test.ts](mods/diff/tests/views.test.ts)

</details>



The Diff Mod (`mods/diff`) provides the `/diff` pane functionality within Claude Code, allowing users to view uncommitted changes in their session [mods/diff/README.md:3-4](). This mod integrates deeply with the system's lifecycle, git backend, and UI rendering to offer a seamless experience for tracking code modifications.

This page provides a high-level overview of the Diff Mod. For detailed technical information, please refer to the child pages:

- [Diff Mod Lifecycle & State](#4.2.1) — Covers the registration of hooks, backend pinning, refresh/poll pipeline, `PaneModel` state management, pane toggling, and armed-ask prompt context injection.
- [Git Backend & Diff Parsing](#4.2.2) — Explains the `backendOf` function, `GitDeps`, pinned git execution, baselines, dirty-path probes, untracked file tiers, `numstat` and file-diff parsing, hunk fetching, and dating context.
- [Diff Pane Rendering & Layout](#4.2.3) — Details the rendering of docked and inline dialog panes, header/detail views, body windowing and scrolling, file rows, the todo bar, legend, layout helpers (`wrappedLines`, `truncateStart`), and column limit constants.

## Overview

The Diff Mod is implemented as a plugin, residing in `mods/diff/`. Its primary function is to display uncommitted changes in a dedicated pane, accessible via the `/diff` command [mods/diff/README.md:3-4](). This pane can be docked alongside the transcript or appear as an inline dialog, adapting to the terminal's layout and user preferences [mods/diff/README.md:16-35]().

The mod dynamically updates the diff view as the user makes edits or runs shell commands. When the pane is open, it continuously polls the Git repository's HEAD to reflect external changes, such as commits or checkouts [mods/diff/README.md:14-15](). A key feature is its ability to automatically open the diff pane upon the first successful edit of a session, provided the terminal layout and width are suitable [mods/diff/README.md:16-21]().

The comparison base for the diff can be configured, allowing users to compare the working tree against HEAD (default), against HEAD plainly, or against the merge-base with the default branch. This choice is persisted per repository [mods/diff/README.md:37-39](). The mod also handles pre-session changes and "noise" files (like lockfiles or generated files) by listing them separately and folding them by default [mods/diff/README.md:42-44]().

Sources:
- [mods/diff/README.md:1-105]()

## Diff Mod Architecture

The Diff Mod's architecture is centered around its `register` function [mods/diff/hooks/register.ts:42-160](), which wires into various engine hooks to manage its lifecycle, interact with the Git backend, and render the UI.

The core components and their interactions are illustrated below:

```mermaid
graph TD
    subgraph "Claude Code Engine"
        A["session.start"] --> B["register(on)"]
        C["ui.render"] --> B
        D["command.run"] --> B
        E["ui.scroll"] --> B
        F["tool.call"] --> B
        G["prompt.submit"] --> B
    end

    subgraph "Diff Mod mods/diff"
        B --> B1["Host mods/diff/hooks/host/host.ts"]
        B1 --> B2["Backend mods/diff/hooks/backend/"]
        B1 --> B3["PaneState mods/diff/hooks/pane-state/"]
        B1 --> B4["Views mods/diff/hooks/views/"]
        B1 --> B5["Ask mods/diff/hooks/ask/"]
        B1 --> B6["Record mods/diff/hooks/record/"]
        B1 --> B7["PaneToggle mods/diff/hooks/pane-toggle/"]
    end

    B2 --> B3
    B3 --> B4
    B4 --> B1
    B5 --> B1
    B6 --> B1
    B7 --> B1
```
Title: "Diff Mod High-Level Architecture"
Sources:
- [mods/diff/hooks/register.ts:42-160]()
- [mods/diff/README.md:72-87]()
- [mods/diff/hooks/host/host.ts:18-130]()

## Diff Mod Lifecycle & State

The `register` function in `mods/diff/hooks/register.ts` serves as the primary entry point for the Diff Mod [mods/diff/hooks/register.ts:42-42](). It configures event listeners and manages the internal runtime state across turns and user interactions.

Key aspects of the lifecycle include:
- **Hook Wiring**: The mod registers handlers for events like `session.start`, `ui.render`, `command.run`, `ui.scroll`, `tool.call`, and `prompt.submit` [mods/diff/README.md:72-87](). These hooks allow the mod to initialize, update its display, respond to user commands, handle scrolling, react to code changes, and inject diff context into prompts.
- **Backend Pinning**: The Git backend is "pinned" to a specific repository when `/diff` is first invoked or when the first edit occurs, ensuring consistent Git operations within that context [mods/diff/hooks/register.ts:110-120](). This pinning persists until `/clear` or `/resume` is used [mods/diff/README.md:83-83]().
- **Refresh and Poll Pipeline**: The pane refreshes automatically after edits and shell commands [mods/diff/README.md:84-85](). When open, it also polls the Git repository's HEAD to detect external changes [mods/diff/README.md:14-15]().
- **PaneModel State**: The mod maintains a `PaneState.PaneModel` structure to represent the current state of the diff pane, including displayed files, selected base, and other UI elements [mods/diff/hooks/register.ts:68-68]().
- **Pane Toggle**: The `/diff` command toggles the visibility of the diff pane, switching between active and inactive states [mods/diff/README.md:79-79]().
- **Armed-Ask Prompt Context Injection**: Users can "arm" a file's diff, which then gets injected into the next prompt as context via `prompt.submit` [mods/diff/README.md:86-86]().

For a detailed breakdown of the lifecycle and state management, see [Diff Mod Lifecycle & State](#4.2.1).

Sources:
- [mods/diff/README.md:14-87]()
- [mods/diff/hooks/register.ts:42-120]()

## Git Backend & Diff Parsing

The Diff Mod relies heavily on Git for its core functionality. It interacts with Git through a specialized backend, which is responsible for executing Git commands and parsing their output.

Key aspects of the Git backend include:
- **`backendOf` and `BackendHost`**: The backend factory initializes repository handlers and inspects working tree characteristics [mods/diff/hooks/register.ts:127-140]().
- **Pinned Git Execution**: Git commands are executed within a restricted context using `DIFF_LEADING_ARGS` and isolated environment properties [mods/diff/tests/git.test.ts:32-41]().
- **Baselines and Dirty-Path Probes**: The backend determines the comparison baseline (e.g., HEAD, merge-base) and probes for dirty paths to identify changed files [mods/diff/README.md:48-52]().
- **Untracked File Tiers**: Untracked files are categorized and handled, with options to show or hide noise files such as lockfiles and generated artifacts [mods/diff/README.md:53-57]().
- **`numstat` and File-Diff Parsing**: The mod uses `git diff --numstat` to obtain summary statistics and `git diff` for detailed file differences [mods/diff/tests/register.test.ts:110-118]().
- **Hunk Fetching**: Individual diff hunks are retrieved and processed to present changes in a readable structure [mods/diff/tests/git.test.ts:75-95]().
- **Dating Context**: The mod considers the session's start time and file modification times (`mtimeOf`) to differentiate between pre-session changes and changes made during the current session [mods/diff/hooks/host/host.ts:82-83]().

For a detailed explanation of the Git backend and diff parsing, see [Git Backend & Diff Parsing](#4.2.2).

Sources:
- [mods/diff/README.md:48-68]()
- [mods/diff/hooks/register.ts:127-140]()
- [mods/diff/hooks/host/host.ts:82-83]()
- [mods/diff/tests/git.test.ts:32-95]()
- [mods/diff/tests/register.test.ts:110-118]()

## Diff Pane Rendering & Layout

The Diff Mod provides a flexible and responsive UI for displaying changes, adapting to different terminal dimensions and layout constraints.

Key aspects of rendering and layout include:
- **Docked vs. Inline Dialog Panes**: The diff pane can render as a docked sidebar beside the transcript or as an inline dialog overlay depending on terminal dimensions and environment flags [mods/diff/README.md:16-38]().
- **Pane, Header, and Detail Views**: The UI is composed of a main pane structure, a header displaying summary information, and views for individual file details [mods/diff/README.md:6-10]().
- **Body Windowing and Scrolling**: For docked panes, the hunk body can be scrolled independently via `ui.scroll` while headers and file lists remain fixed [mods/diff/README.md:7-9]().
- **File Rows and Legends**: Changes are presented as a list of file rows accompanied by a todo bar and legend for navigation guidance [mods/diff/README.md:6-12]().
- **Layout Helpers**: Utility functions such as `wrappedLines` and `truncateStart` assist in text formatting and column boundary enforcement [mods/diff/tests/fixtures/index.ts:55-68]().
- **Column Limit Constants**: The mod enforces terminal column restrictions, showing guidance messages if the viewport is too narrow for docked views [mods/diff/README.md:34-36]().

For a detailed look at how the diff pane is rendered and laid out, see [Diff Pane Rendering & Layout](#4.2.3).

Sources:
- [mods/diff/README.md:6-38]()
- [mods/diff/tests/fixtures/index.ts:55-68]()

---

# Page: Diff Mod Lifecycle & State

# Diff Mod Lifecycle & State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mods/diff/README.md](mods/diff/README.md)
- [mods/diff/hooks/host/host.ts](mods/diff/hooks/host/host.ts)
- [mods/diff/hooks/limits/columns/open-min-columns.ts](mods/diff/hooks/limits/columns/open-min-columns.ts)
- [mods/diff/hooks/names/pane-title.ts](mods/diff/hooks/names/pane-title.ts)
- [mods/diff/hooks/names/texts/resize-terminal-text.ts](mods/diff/hooks/names/texts/resize-terminal-text.ts)
- [mods/diff/hooks/pane-state/pane-model/pane-model.ts](mods/diff/hooks/pane-state/pane-model/pane-model.ts)
- [mods/diff/hooks/pane-toggle/pane-belief/pane-belief.ts](mods/diff/hooks/pane-toggle/pane-belief/pane-belief.ts)
- [mods/diff/hooks/pane-toggle/pane-toggle-of.ts](mods/diff/hooks/pane-toggle/pane-toggle-of.ts)
- [mods/diff/hooks/record/base-outcomes/base-outcomes.ts](mods/diff/hooks/record/base-outcomes/base-outcomes.ts)
- [mods/diff/hooks/record/base-outcomes/index.ts](mods/diff/hooks/record/base-outcomes/index.ts)
- [mods/diff/hooks/record/features/features.ts](mods/diff/hooks/record/features/features.ts)
- [mods/diff/hooks/record/index.ts](mods/diff/hooks/record/index.ts)
- [mods/diff/hooks/record/mark-outcome/mark-outcome.ts](mods/diff/hooks/record/mark-outcome/mark-outcome.ts)
- [mods/diff/hooks/record/tabs/index.ts](mods/diff/hooks/record/tabs/index.ts)
- [mods/diff/hooks/record/tabs/tabs.ts](mods/diff/hooks/record/tabs/tabs.ts)
- [mods/diff/hooks/refresh-rest-of/refresh-rest-of.ts](mods/diff/hooks/refresh-rest-of/refresh-rest-of.ts)
- [mods/diff/hooks/register.ts](mods/diff/hooks/register.ts)
- [mods/diff/tests/fixtures/edited-transcript.ts](mods/diff/tests/fixtures/edited-transcript.ts)
- [mods/diff/tests/fixtures/hint-at.ts](mods/diff/tests/fixtures/hint-at.ts)
- [mods/diff/tests/fixtures/hint.ts](mods/diff/tests/fixtures/hint.ts)
- [mods/diff/tests/fixtures/in-repository.ts](mods/diff/tests/fixtures/in-repository.ts)
- [mods/diff/tests/fixtures/index.ts](mods/diff/tests/fixtures/index.ts)
- [mods/diff/tests/fixtures/main-screen-hint.ts](mods/diff/tests/fixtures/main-screen-hint.ts)
- [mods/diff/tests/fixtures/resume.ts](mods/diff/tests/fixtures/resume.ts)
- [mods/diff/tests/fixtures/unsaid-hint.ts](mods/diff/tests/fixtures/unsaid-hint.ts)
- [mods/diff/tests/fixtures/usage-at.ts](mods/diff/tests/fixtures/usage-at.ts)
- [mods/diff/tests/fixtures/wheel-over-list.ts](mods/diff/tests/fixtures/wheel-over-list.ts)
- [mods/diff/tests/register.test.ts](mods/diff/tests/register.test.ts)
- [mods/diff/tests/views.test.ts](mods/diff/tests/views.test.ts)

</details>



This page details the implementation of the Diff Mod, focusing on its lifecycle management, state handling, hook wiring via `mods/diff/hooks/register.ts` [mods/diff/hooks/register.ts:32-42](), backend pinning, refresh/poll pipelines, `PaneState.PaneModel` state, pane toggling, armed-ask prompt context injection, and usage recording within the Claude Code engine.

## Registering Diff Mod Hooks

The core of the Diff Mod's integration with the Claude Code engine is handled by the `register` function in [mods/diff/hooks/register.ts:32-42](). This registrar function binds handlers to engine lifecycle events using the event registration interface `On` [mods/diff/hooks/register.ts:42]().

The `register` function initializes internal state variables such as `host`, `backend`, `isPaneOpen`, `model`, and active timers [mods/diff/hooks/register.ts:43-70]().

### Hook Wiring & Event Architecture

The Diff Mod subscribes to a variety of engine events through the registrar `on`:

*   **`session.start`**: Binds the host interface and registers the `/diff` command [mods/diff/README.md:108-109](). Defers git execution until `/diff` or the first qualifying edit pins the repository [mods/diff/README.md:76](). Also inspects transcript history for resumed sessions [mods/diff/README.md:39-42]().
*   **`ui.render`**:
    *   **`PromptHint`**: Reads terminal width and layout flags via `ui.render` to determine if the diff pane should auto-open on the first edit [mods/diff/README.md:17-21]().
    *   **`Pane`**: Draws the diff pane structure (docked header, base line, source picker, file list, hunks, or inline dialog) [mods/diff/README.md:3-9]().
*   **`command.run`**:
    *   **`diff`**: Pins the repository via `pinBackend` if unpinned, toggles the pane state using `paneToggleOf`, records history, and remembers user preferences [mods/diff/README.md:5-13]().
    *   **`clear`, `resume`**: Closes the pane and resets session-specific state and repository pins [mods/diff/README.md:37-41]().
*   **`ui.close`**: Handles pane closure or backs out of dialog detail views [mods/diff/README.md:5-9]().
*   **`ui.scroll`**: Scrolls docked pane hunks or file lists without moving the engine window [mods/diff/README.md:7-9]().
*   **`ui.focus`**: Updates selected files in inline dialog lists and re-centers view windows [mods/diff/README.md:47-51]().
*   **`tool.call`**:
    *   **`Edit`, `Write`, `NotebookEdit`**: Refreshes an open pane after successful edits; triggers auto-open on the first edit if room permits [mods/diff/README.md:14-21]().
    *   **`Bash`, `PowerShell`**: Refreshes an open pane after shell execution [mods/diff/README.md:14-15]().
*   **`prompt.submit`**: Injects armed file hunks into prompt context and disarms [mods/diff/README.md:54-55]().

Diagram: Hook Wiring from Natural Language Events to `register.ts` Code Entities
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Session Initialization"] --> B["Command Execution (/diff)"]
        B --> C["Tool Execution (Edit/Bash)"]
        C --> D["Prompt Submission"]
    end

    subgraph CodeSpace["Code Entity Space (mods/diff/hooks/register.ts)"]
        E["on('session.start', ...)<br/>[mods/diff/README.md:108]()"] --> F["Host Binding & Command Register"]
        G["on('command.run', { command: 'diff' }, ...)<br/>[mods/diff/README.md:5]()"] --> H["pinBackend(engine) & paneToggleOf(...)"]
        I["on('tool.call', ..., ...)<br/>[mods/diff/README.md:14]()"] --> J["refresh() / Auto-open check"]
        K["on('prompt.submit', ...)<br/>[mods/diff/README.md:54]()"] --> L["Ask.armed / prompt context injection"]
    end

    A --> E
    B --> G
    C --> I
    D --> K
```

Sources:
[mods/diff/hooks/register.ts:32-70]()
[mods/diff/README.md:3-55, 108-109]()

## Backend Pinning & Host Context

Git operations are executed against a "pinned" backend to ensure consistency with the session's starting directory and environment configuration [mods/diff/tests/register.test.ts:143-153]().

The `pinBackend` function [mods/diff/hooks/register.ts:119-129]() checks whether a backend is already initialized or known to be empty. If not, it invokes `probeBackend` [mods/diff/hooks/register.ts:131-179]() which runs `git rev-parse --show-toplevel` via `backendHostOf` [mods/diff/hooks/register.ts:85-117]().

```typescript
  function pinBackend(engine: Host): Promise<boolean> {
    if (backend || pin.isEmpty) {
      return Promise.resolve(true)
    }

    probing ??= probeBackend(engine).finally(() => {
      probing = null
    })

    return probing
  }
```

The `unpin` function [mods/diff/hooks/register.ts:181-196]() clears the cached backend, increments `pin.epoch`, and cancels active polling timers when `/clear` or `/resume` occurs [mods/diff/tests/register.test.ts:99-105]().

The `Host` type [mods/diff/hooks/host/host.ts:18-130]() abstracts the engine interface (`$`) used across hooks, providing access to clock timers, file system operations, process execution (`$.process.run`), store persistence (`$.store.get`/`$.store.set`), session metadata, and UI rendering primitives.

Sources:
[mods/diff/hooks/register.ts:85-196]()
[mods/diff/tests/register.test.ts:99-105, 143-153]()
[mods/diff/hooks/host/host.ts:18-130]()

## Refresh and Poll Pipeline

The mod maintains synchronization with the repository via debounced manual/event-driven refreshes and an active polling loop [mods/diff/README.md:13-15]().

### Refresh & Polling Logic

1.  **Debounced Refresh**: Triggered by tool calls (`Edit`, `Bash`, etc.) or `/diff`, requests are coalesced through timers managed via `engine.after` [mods/diff/hooks/register.ts:226-235]().
2.  **Git Fetch**: Executes git operations (`git diff --shortstat`, `--numstat`, `ls-files`) to construct diff data [mods/diff/README.md:83-89]().
3.  **Active Polling**: While the pane is open, a periodic poller (`startPoll`) compares `git rev-parse HEAD` against `polled.headKey`. If HEAD changes externally (e.g., commit/checkout elsewhere), a refresh is automatically dispatched [mods/diff/README.md:13-15]().

Diagram: Backend Pinning and Polling Pipeline
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["External Git Commit / Checkout"] --> B["Detect HEAD change via Poll"]
        C["Manual Refresh or Tool Call"] --> D["Queue Debounced Refresh"]
    end

    subgraph CodeSpace["Code Entity Space (mods/diff/hooks/register.ts)"]
        E["pinBackend(engine)<br/>[mods/diff/hooks/register.ts:119]()"] --> F["probeBackend(engine)<br/>[mods/diff/hooks/register.ts:131]()"]
        F --> G["Backend.backendOf(...)<br/>[mods/diff/hooks/register.ts:136]()"]
        G --> H["startPoll(engine, probed)<br/>[mods/diff/hooks/register.ts:161]()"]
        H --> I["timers.get('poll')<br/>[mods/diff/hooks/register.ts:187]()"]
        I --> J["redraw(engine)<br/>[mods/diff/hooks/register.ts:219]()"]
    end

    A --> B
    B --> J
    C --> D
    D --> J
```

Sources:
[mods/diff/hooks/register.ts:119-235]()
[mods/diff/README.md:13-15, 83-89]()

## PaneModel State & Pane Toggle

The `PaneState.PaneModel` [mods/diff/hooks/register.ts:77]() holds the complete UI and data state of the diff mod. Key fields include:
*   `words`: Git terminology words mapped from the backend probe [mods/diff/hooks/register.ts:173]().
*   `baseModes` / `requestedMode`: Comparison base configurations (e.g., `HEAD`, session start) [mods/diff/hooks/register.ts:174-175]().
*   `data`: Parsed `Git.DiffData` containing file statistics and hunks.
*   `bodies`: Cached file hunks (`Map` of file paths to hunk promises).
*   `isFullscreen` / `isDialog`: Rendering surface layout modes.
*   `armedPath`: File path currently armed for prompt context injection.

The toggle action is determined by `paneToggleOf` [mods/diff/hooks/pane-toggle/pane-toggle-of.ts:14-21](), evaluating terminal column limits (`Limits.OPEN_MIN_COLUMNS`) against the current pane state [mods/diff/hooks/limits/columns/open-min-columns.ts]().

*   **Docked Pane**: Displayed beside the transcript when columns $\ge 110$ (or 144 default) and layout supports it [mods/diff/README.md:18-20]().
*   **Inline Dialog**: Used when flicker reduction is disabled or terminals are narrow, presenting a modal view with file lists and escape-to-close behavior [mods/diff/README.md:44-53]().

Sources:
[mods/diff/hooks/register.ts:77, 173-175]()
[mods/diff/hooks/pane-toggle/pane-toggle-of.ts:14-21]()
[mods/diff/README.md:18-53]()

## Armed-Ask Prompt Context Injection & Usage Recording

### Armed-Ask Injection
Users can "arm" a file's diff so its hunks ride the next submitted prompt [mods/diff/README.md:54-55](). When `prompt.submit` fires, `armed` content is formatted via `Ask.askCutNote` (subject to `Limits.PROMPT_CONTEXT_MAX_CHARS`) and injected into prompt context before resetting the armed state.

### Usage & Telemetry Recording
The mod records operational outcomes and metrics via telemetry hooks [mods/diff/hooks/register.ts:111-116](). For instance, base resolution outcomes (`ok` or `sad`) are marked using `Record.recorderOf(currentOf(engine)).mark(Record.FEATURES.baseResolve, outcome)` [mods/diff/hooks/register.ts:111-116]().

Diagram: Armed Ask & Telemetry Flow
```mermaid
graph TD
    subgraph "User_Action"
        A["User presses ask on file row"] --> B["Set armedPath in PaneModel"]
    end

    subgraph "Prompt_Submission"
        C["prompt.submit Hook"] --> D{"Is armed set?"}
        D -- Yes --> E["Format hunks via Ask.askCutNote"]
        E --> F["Inject into prompt context"]
        F --> G["Disarm (armed = null)"]
        D -- No --> H["Proceed normally"]
    end

    subgraph "Telemetry_Recording"
        I["baseResolve Event"] --> J["Record.mark(FEATURES.baseResolve, outcome)"]
    end
```

Sources:
[mods/diff/hooks/register.ts:111-116]()
[mods/diff/README.md:54-55]()

---

# Page: Git Backend & Diff Parsing

# Git Backend & Diff Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mods/diff/hooks/backend/backend-of.ts](mods/diff/hooks/backend/backend-of.ts)
- [mods/diff/hooks/backend/installed-backend-probes.ts](mods/diff/hooks/backend/installed-backend-probes.ts)
- [mods/diff/hooks/backend/types/backend-host/backend-host.ts](mods/diff/hooks/backend/types/backend-host/backend-host.ts)
- [mods/diff/hooks/backend/types/backend-probe/backend-probe.ts](mods/diff/hooks/backend/types/backend-probe/backend-probe.ts)
- [mods/diff/hooks/backend/types/backend-words/backend-words.ts](mods/diff/hooks/backend/types/backend-words/backend-words.ts)
- [mods/diff/hooks/backend/types/backend/backend.ts](mods/diff/hooks/backend/types/backend/backend.ts)
- [mods/diff/hooks/git/argv/diff-leading-args.ts](mods/diff/hooks/git/argv/diff-leading-args.ts)
- [mods/diff/hooks/git/argv/hunks-args/hunks-args.ts](mods/diff/hooks/git/argv/hunks-args/hunks-args.ts)
- [mods/diff/hooks/git/argv/hunks-args/index.ts](mods/diff/hooks/git/argv/hunks-args/index.ts)
- [mods/diff/hooks/git/argv/index.ts](mods/diff/hooks/git/argv/index.ts)
- [mods/diff/hooks/git/fetch-diff/fetch-diff.ts](mods/diff/hooks/git/fetch-diff/fetch-diff.ts)
- [mods/diff/hooks/git/fetch-hunks/fetch-hunks.ts](mods/diff/hooks/git/fetch-hunks/fetch-hunks.ts)
- [mods/diff/hooks/git/fetch-hunks/index.ts](mods/diff/hooks/git/fetch-hunks/index.ts)
- [mods/diff/hooks/git/fetch-hunks/is-last-of-diff/index.ts](mods/diff/hooks/git/fetch-hunks/is-last-of-diff/index.ts)
- [mods/diff/hooks/git/fetch-hunks/is-last-of-diff/is-last-of-diff.ts](mods/diff/hooks/git/fetch-hunks/is-last-of-diff/is-last-of-diff.ts)
- [mods/diff/hooks/git/fetch-hunks/with-closing-line/index.ts](mods/diff/hooks/git/fetch-hunks/with-closing-line/index.ts)
- [mods/diff/hooks/git/fetch-hunks/with-closing-line/with-closing-line.ts](mods/diff/hooks/git/fetch-hunks/with-closing-line/with-closing-line.ts)
- [mods/diff/hooks/git/git-backend-of.ts](mods/diff/hooks/git/git-backend-of.ts)
- [mods/diff/hooks/git/git-words/git-words.ts](mods/diff/hooks/git/git-words/git-words.ts)
- [mods/diff/hooks/git/index.ts](mods/diff/hooks/git/index.ts)
- [mods/diff/hooks/git/parse/index.ts](mods/diff/hooks/git/parse/index.ts)
- [mods/diff/hooks/git/parse/is-body-line/is-body-line.ts](mods/diff/hooks/git/parse/is-body-line/is-body-line.ts)
- [mods/diff/hooks/git/parse/is-whole-listing/is-whole-listing.ts](mods/diff/hooks/git/parse/is-whole-listing/is-whole-listing.ts)
- [mods/diff/hooks/git/parse/parse-file-diff.ts](mods/diff/hooks/git/parse/parse-file-diff.ts)
- [mods/diff/hooks/git/probes/datings-of/datings-of.ts](mods/diff/hooks/git/probes/datings-of/datings-of.ts)
- [mods/diff/hooks/git/probes/index.ts](mods/diff/hooks/git/probes/index.ts)
- [mods/diff/hooks/git/probes/is-transient.ts](mods/diff/hooks/git/probes/is-transient.ts)
- [mods/diff/hooks/git/probes/rebase-marks/index.ts](mods/diff/hooks/git/probes/rebase-marks/index.ts)
- [mods/diff/hooks/git/probes/rebase-marks/rebase-marks.ts](mods/diff/hooks/git/probes/rebase-marks/rebase-marks.ts)
- [mods/diff/hooks/git/probes/stats-of.ts](mods/diff/hooks/git/probes/stats-of.ts)
- [mods/diff/hooks/git/probes/tag-pre-session.ts](mods/diff/hooks/git/probes/tag-pre-session.ts)
- [mods/diff/hooks/git/probes/transient-state-files/transient-state-files.ts](mods/diff/hooks/git/probes/transient-state-files/transient-state-files.ts)
- [mods/diff/hooks/git/probes/untracked-rows-of/untracked-rows-of.ts](mods/diff/hooks/git/probes/untracked-rows-of/untracked-rows-of.ts)
- [mods/diff/hooks/git/tiers/with-untracked/merged-with-untracked/merged-with-untracked.ts](mods/diff/hooks/git/tiers/with-untracked/merged-with-untracked/merged-with-untracked.ts)
- [mods/diff/hooks/git/types/diff-data/diff-data.ts](mods/diff/hooks/git/types/diff-data/diff-data.ts)
- [mods/diff/hooks/git/types/git-deps/git-deps.ts](mods/diff/hooks/git/types/git-deps/git-deps.ts)
- [mods/diff/hooks/index.ts](mods/diff/hooks/index.ts)
- [mods/diff/hooks/limits/sizes/max-files-for-details.ts](mods/diff/hooks/limits/sizes/max-files-for-details.ts)
- [mods/diff/hooks/limits/timing/index.ts](mods/diff/hooks/limits/timing/index.ts)
- [mods/diff/hooks/limits/timing/slow-refresh-rest-max-ms.ts](mods/diff/hooks/limits/timing/slow-refresh-rest-max-ms.ts)
- [mods/diff/hooks/limits/timing/timed-out-rest-max-ms.ts](mods/diff/hooks/limits/timing/timed-out-rest-max-ms.ts)
- [mods/diff/hooks/limits/timing/timed-out-rest-ms.ts](mods/diff/hooks/limits/timing/timed-out-rest-ms.ts)
- [mods/diff/hooks/names/texts/untracked-withheld-text-of.ts](mods/diff/hooks/names/texts/untracked-withheld-text-of.ts)
- [mods/diff/hooks/pane-state/empty-state-of.ts](mods/diff/hooks/pane-state/empty-state-of.ts)
- [mods/diff/hooks/pane-state/mode-label-of/mode-label-of.ts](mods/diff/hooks/pane-state/mode-label-of/mode-label-of.ts)
- [mods/diff/hooks/views/detail/placeholder-of/safe-pathspec-pattern/safe-pathspec-pattern.ts](mods/diff/hooks/views/detail/placeholder-of/safe-pathspec-pattern/safe-pathspec-pattern.ts)
- [mods/diff/hooks/views/index.ts](mods/diff/hooks/views/index.ts)
- [mods/diff/hooks/views/inset-of/index.ts](mods/diff/hooks/views/inset-of/index.ts)
- [mods/diff/tests/fixtures/fetch-diff/apply-mailing.ts](mods/diff/tests/fixtures/fetch-diff/apply-mailing.ts)
- [mods/diff/tests/fixtures/fetch-diff/apply-rebasing.ts](mods/diff/tests/fixtures/fetch-diff/apply-rebasing.ts)
- [mods/diff/tests/fixtures/fetch-diff/index.ts](mods/diff/tests/fixtures/fetch-diff/index.ts)
- [mods/diff/tests/fixtures/fetch-diff/mailing.ts](mods/diff/tests/fixtures/fetch-diff/mailing.ts)
- [mods/diff/tests/fixtures/fetch-diff/rebase-applying.ts](mods/diff/tests/fixtures/fetch-diff/rebase-applying.ts)
- [mods/diff/tests/fixtures/fetch-diff/rebase-head-left.ts](mods/diff/tests/fixtures/fetch-diff/rebase-head-left.ts)
- [mods/diff/tests/git.test.ts](mods/diff/tests/git.test.ts)
- [mods/diff/tests/git/fetch-diff.test.ts](mods/diff/tests/git/fetch-diff.test.ts)

</details>



This page details the implementation of the Git backend within the `diff` mod, focusing on how it interacts with Git, parses diff output, and manages file state. It covers the core components responsible for executing Git commands, handling baselines, identifying untracked files, tracking `HEAD` movement via `headKeyOf`, and extracting diff hunks for display.

## `gitBackendOf` and `GitDeps`

The `gitBackendOf` function [mods/diff/hooks/git/git-backend-of.ts:23-81]() is the entry point for initializing the Git backend. It takes a `Backend.BackendHost` [mods/diff/hooks/backend/types/backend-host/backend-host.ts:12-23]() as input, which provides methods for running processes (`host.run`), querying file modification times (`host.mtimeOf`), listing directory entries (`host.entryKindsOf`), and accessing session start time.

The primary responsibility of `gitBackendOf` is to establish a "pinned" Git execution environment. Once the repository's top-level directory is identified using `git rev-parse --show-toplevel` [mods/diff/hooks/git/git-backend-of.ts:43](), all subsequent Git commands are executed with `--git-dir` and `--work-tree` arguments pointing to this top-level directory, with `cwd` set to the repository root [mods/diff/hooks/git/git-backend-of.ts:30-36]().

The `GitDeps` type [mods/diff/hooks/git/types/git-deps/git-deps.ts:10-55]() encapsulates all necessary dependencies for Git operations within the `diff` mod:
*   `run`: A `GitRun` function executing Git commands pinned to the repository [mods/diff/hooks/git/types/git-deps/git-deps.ts:14-14]()
*   `repository`: A `Repository` object containing directory configurations [mods/diff/hooks/git/types/git-deps/git-deps.ts:19-19]()
*   `mtimeOf`: Resolves a path's modification time in epoch milliseconds [mods/diff/hooks/git/types/git-deps/git-deps.ts:25-25]()
*   `entryKindsOf`: Lists directory entries with their respective entry kinds [mods/diff/hooks/git/types/git-deps/git-deps.ts:31-31]()
*   `sessionStartMs`: The timestamp when the session started [mods/diff/hooks/git/types/git-deps/git-deps.ts:33-33]()
*   `baseline`: A `ReadonlySet<string>` of paths dirty when the backend first fetched [mods/diff/hooks/git/types/git-deps/git-deps.ts:42-42]()
*   `cutBases`: A `Set<string>` tracking bases whose listing exceeded host caps [mods/diff/hooks/git/types/git-deps/git-deps.ts:49-49]()
*   `onBranchBase`: Telemetry callback when branch mode resolves its base [mods/diff/hooks/git/types/git-deps/git-deps.ts:54-54]()

If `gitBackendOf` cannot locate a valid Git working tree, it returns `null` [mods/diff/hooks/git/git-backend-of.ts:45-47]().

```mermaid
graph TD
    BackendHost["BackendHost"] -->|host.run / host.mtimeOf| gitBackendOf["gitBackendOf()"]
    gitBackendOf -->|Probes.repositoryOf| RepoCheck{"Repository Found?"}
    RepoCheck -- No --> NullReturn["Return null"]
    RepoCheck -- Yes --> InitDeps["Construct GitDeps & Pinned Run"]
    InitDeps --> GitDepsStruct["GitDeps"]
    
    subgraph "GitDeps Fields"
        Run["run: GitRun"]
        Repo["repository: Repository"]
        Mtime["mtimeOf: Function"]
        Entries["entryKindsOf: Function"]
        Start["sessionStartMs: number"]
        Base["baseline: ReadonlySet<string>"]
    end
    
    InitDeps --> Run
    InitDeps --> Repo
    InitDeps --> Mtime
    InitDeps --> Entries
    InitDeps --> Start
    InitDeps --> Base
```
**Diagram: Git Backend Initialization Flow (Code Entity Space)**
Sources: [mods/diff/hooks/backend/types/backend-host/backend-host.ts:12-23](), [mods/diff/hooks/git/git-backend-of.ts:23-81](), [mods/diff/hooks/git/types/git-deps/git-deps.ts:10-55]()

Sources: [mods/diff/hooks/backend/types/backend-host/backend-host.ts:12-23](), [mods/diff/hooks/git/git-backend-of.ts:23-81](), [mods/diff/hooks/git/types/git-deps/git-deps.ts:10-55]()

## Pinned Git Execution & DIFF_LEADING_ARGS

All Git commands executed by the `diff` mod are pinned to the repository root. The `runOf` closure in `gitBackendOf` intercepts invocation arguments and prepends pinned lead arguments [mods/diff/hooks/git/git-backend-of.ts:26-41](). 

Child processes run with environment settings defined in `Argv.GIT_CHILD_ENV`, incorporating `LC_ALL=C` to maintain consistent output across localizations. When fetching file hunks or individual diffs, the leading configuration specified in `DIFF_LEADING_ARGS` is applied [mods/diff/hooks/git/argv/diff-leading-args.ts:9-20]() to ensure root-relative paths, disable external diff and textconv drivers, ignore dirty submodules, and enforce raw-blob behaviors.

Sources: [mods/diff/hooks/git/git-backend-of.ts:26-41](), [mods/diff/hooks/git/argv/diff-leading-args.ts:9-20]()

## Baselines and Dirty-Path Probes

The `baseline` isolates pre-session modifications from edits made during the session [mods/diff/hooks/git/types/git-deps/git-deps.ts:42-42](). It is populated lazily on the initial `fetchDiff` call via `Probes.dirtyPathsOf(run)` [mods/diff/hooks/git/git-backend-of.ts:69-73]().

`dirtyPathsOf` executes `git status --porcelain -z --untracked-files=all --no-renames --ignore-submodules=dirty` [mods/diff/hooks/git/probes/dirty-paths-of/dirty-paths-of.ts:20-27](). The `-z` flag ensures null-terminated stream parsing. Once captured, the resulting `ReadonlySet<string>` is stored and referenced by downstream probes to determine whether a file existed in a modified state prior to session launch.

```mermaid
graph TD
    FetchDiff["fetchDiff()"] --> CheckBaseline{"baseline initialized?"}
    CheckBaseline -- No --> RunDirty["Probes.dirtyPathsOf(run)"]
    RunDirty --> GitStatus["git status --porcelain -z"]
    GitStatus --> ParseOutput["Parse null-terminated entries"]
    ParseOutput --> SetBaseline["Store ReadonlySet in baseline"]
    CheckBaseline -- Yes --> UseCached["Reuse cached baseline"]
```
**Diagram: Baseline Loading Pipeline**
Sources: [mods/diff/hooks/git/git-backend-of.ts:69-73](), [mods/diff/hooks/git/probes/dirty-paths-of/dirty-paths-of.ts:20-27]()

Sources: [mods/diff/hooks/git/git-backend-of.ts:69-73](), [mods/diff/hooks/git/types/git-deps/git-deps.ts:42-42]()

## Untracked File Tiers

Untracked files require specialized processing because `git diff` does not output line changes for them. The `untrackedRowsOf` helper categorizes untracked paths using a `DatingContext`:
*   **Probing Limits**: Capped at `Limits.MAX_UNTRACKED_PROBES` to restrict filesystem overhead [mods/diff/hooks/git/probes/untracked-rows-of/untracked-rows-of.ts:25-25]().
*   **Pre-Session Evaluation**: Uses timestamp probes to distinguish files created before versus during the active session [mods/diff/hooks/git/probes/untracked-rows-of/untracked-rows-of.ts:28-34]().
*   **Path Safety**: Validates paths against `SAFE_PATHSPEC_PATTERN` (`/^[\p{L}\p{N}._/@+-]+$/u`) to prevent quote injection when passed to external shell commands [mods/diff/hooks/views/detail/placeholder-of/safe-pathspec-pattern/safe-pathspec-pattern.ts:8-8]().

Sources: [mods/diff/hooks/git/probes/untracked-rows-of/untracked-rows-of.ts:20-59](), [mods/diff/hooks/views/detail/placeholder-of/safe-pathspec-pattern/safe-pathspec-pattern.ts:8-8]()

## numstat, statsOf, and File-Diff Parsing

The `statsOf` function coordinates overall repository stats retrieval using `git diff <base> --shortstat` and `git diff <base> --numstat -z` [mods/diff/hooks/git/probes/stats-of.ts:16-69]().
*   **Cut Bases Management**: If a numstat response exceeds host output capacities or limits, the base is recorded in `cutBases`, falling back to `--shortstat` [mods/diff/hooks/git/probes/stats-of.ts:24-36]().
*   **Size Caps**: Past `MAX_FILES_FOR_DETAILS` (`500` files), per-file rows are dropped, retaining only overall totals [mods/diff/hooks/git/probes/stats-of.ts:33-35](), [mods/diff/hooks/limits/sizes/max-files-for-details.ts:1-5]().
*   **File Parsing**: Individual diff lines are split and parsed into structured file metrics.

Sources: [mods/diff/hooks/git/probes/stats-of.ts:16-69](), [mods/diff/hooks/limits/sizes/max-files-for-details.ts:1-5]()

## Hunk Fetching

When file details are requested, `fetchHunks` invokes targeted repository reads via `fetchHunks(run, data, files)` [mods/diff/hooks/git/git-backend-of.ts:74-74](). 

It checks whether target files support body parsing (filtering out binary files, renames without content, or unsupported states), executes pinned queries with literal pathspecs, parses output streams, and appends closing formatters where required [mods/diff/hooks/git/fetch-hunks/fetch-hunks.ts:21-51]().

Sources: [mods/diff/hooks/git/git-backend-of.ts:74-74](), [mods/diff/hooks/git/fetch-hunks/fetch-hunks.ts:21-51]()

## Dating Context & HEAD Key Resolution

The `DatingContext` type aggregates session parameters required for evaluating file modification timelines:
*   `deps`: Contains session start configuration and baseline settings.
*   `stamps`: A `StampProbe` instance querying filesystem timestamps across repository trees.

Additionally, `headKeyOf` computes a cache key representing `HEAD` state changes without spawning redundant processes [mods/diff/hooks/git/probes/head-key-of/head-key-of.ts:20-69](). It inspects `HEAD`, ref files, and packed refs directly via file stamps, falling back to `git rev-parse` only when symbolic references point outside safe refname grammars [mods/diff/hooks/git/probes/head-key-of/head-key-of.ts:48-68]().

```mermaid
graph TD
    HeadCall["headKeyOf()"] --> CheckHead["stampProbeOf(repository.gitDir)"]
    CheckHead --> KindCheck{"HEAD is file?"}
    KindCheck -- No --> ViaGit["rev-parse --verify HEAD via deps.run"]
    KindCheck -- Yes --> ReadHead["readFile(gitDir/HEAD)"]
    ReadHead --> SymbolicCheck{"Symbolic ref?"}
    SymbolicCheck -- No --> ReturnHash["Join head, HEAD stamp, packed-refs"]
    SymbolicCheck -- Yes --> SafeRefCheck{"isSafeRefName(ref)?"}
    SafeRefCheck -- No --> LoggedCheck["stampIfFile(logs/HEAD)"]
    SafeRefCheck -- Yes --> StampRef["stampIfFile(common, ref)"]
```
**Diagram: HEAD Key Resolution Flow (Code Entity Space)**
Sources: [mods/diff/hooks/git/probes/head-key-of/head-key-of.ts:20-69]()

Sources: [mods/diff/hooks/git/git-backend-of.ts:75-80](), [mods/diff/hooks/git/probes/head-key-of/head-key-of.ts:20-69]()

---

# Page: Diff Pane Rendering & Layout

# Diff Pane Rendering & Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mods/diff/hooks/ask/ask-cut-note/ask-cut-note.ts](mods/diff/hooks/ask/ask-cut-note/ask-cut-note.ts)
- [mods/diff/hooks/ask/ask-cut-note/index.ts](mods/diff/hooks/ask/ask-cut-note/index.ts)
- [mods/diff/hooks/ask/fitted-ask-text-of.ts](mods/diff/hooks/ask/fitted-ask-text-of.ts)
- [mods/diff/hooks/ask/index.ts](mods/diff/hooks/ask/index.ts)
- [mods/diff/hooks/git/fetch-diff/index.ts](mods/diff/hooks/git/fetch-diff/index.ts)
- [mods/diff/hooks/git/parse/parse-numstat.ts](mods/diff/hooks/git/parse/parse-numstat.ts)
- [mods/diff/hooks/git/probes/kind-walk-of/kind-walk-of.ts](mods/diff/hooks/git/probes/kind-walk-of/kind-walk-of.ts)
- [mods/diff/hooks/limits/columns/dialog-path-reserve.ts](mods/diff/hooks/limits/columns/dialog-path-reserve.ts)
- [mods/diff/hooks/limits/columns/index.ts](mods/diff/hooks/limits/columns/index.ts)
- [mods/diff/hooks/limits/columns/pane-right-pad-columns.ts](mods/diff/hooks/limits/columns/pane-right-pad-columns.ts)
- [mods/diff/hooks/limits/columns/path-floor.ts](mods/diff/hooks/limits/columns/path-floor.ts)
- [mods/diff/hooks/limits/columns/stat-cells.ts](mods/diff/hooks/limits/columns/stat-cells.ts)
- [mods/diff/hooks/limits/dialog-path-floor.ts](mods/diff/hooks/limits/dialog-path-floor.ts)
- [mods/diff/hooks/limits/index.ts](mods/diff/hooks/limits/index.ts)
- [mods/diff/hooks/limits/sizes/index.ts](mods/diff/hooks/limits/sizes/index.ts)
- [mods/diff/hooks/limits/sizes/pane/index.ts](mods/diff/hooks/limits/sizes/pane/index.ts)
- [mods/diff/hooks/limits/sizes/prompt-context-max-chars.ts](mods/diff/hooks/limits/sizes/prompt-context-max-chars.ts)
- [mods/diff/hooks/limits/todo-bar-cells.ts](mods/diff/hooks/limits/todo-bar-cells.ts)
- [mods/diff/hooks/limits/todo-bar-reserve.ts](mods/diff/hooks/limits/todo-bar-reserve.ts)
- [mods/diff/hooks/pane-state/dialog-focus/dialog-focus.ts](mods/diff/hooks/pane-state/dialog-focus/dialog-focus.ts)
- [mods/diff/hooks/pane-state/dialog-focus/index.ts](mods/diff/hooks/pane-state/dialog-focus/index.ts)
- [mods/diff/hooks/pane-state/index.ts](mods/diff/hooks/pane-state/index.ts)
- [mods/diff/hooks/views/body/body-scrolled-by.ts](mods/diff/hooks/views/body/body-scrolled-by.ts)
- [mods/diff/hooks/views/body/index.ts](mods/diff/hooks/views/body/index.ts)
- [mods/diff/hooks/views/body/is-wheel-over-list.ts](mods/diff/hooks/views/body/is-wheel-over-list.ts)
- [mods/diff/hooks/views/body/list-scrolled-by.ts](mods/diff/hooks/views/body/list-scrolled-by.ts)
- [mods/diff/hooks/views/body/plan/body-layout-of.ts](mods/diff/hooks/views/body/plan/body-layout-of.ts)
- [mods/diff/hooks/views/body/types/body-layout.ts](mods/diff/hooks/views/body/types/body-layout.ts)
- [mods/diff/hooks/views/detail/code-blocks-of/code-blocks-of.ts](mods/diff/hooks/views/detail/code-blocks-of/code-blocks-of.ts)
- [mods/diff/hooks/views/detail/detail-view.tsx](mods/diff/hooks/views/detail/detail-view.tsx)
- [mods/diff/hooks/views/detail/leading-hunk-of/leading-hunk-of.ts](mods/diff/hooks/views/detail/leading-hunk-of/leading-hunk-of.ts)
- [mods/diff/hooks/views/detail/sub-hunks-of/first-line-cut/first-line-cut.ts](mods/diff/hooks/views/detail/sub-hunks-of/first-line-cut/first-line-cut.ts)
- [mods/diff/hooks/views/detail/sub-hunks-of/sub-hunks-of.ts](mods/diff/hooks/views/detail/sub-hunks-of/sub-hunks-of.ts)
- [mods/diff/hooks/views/dialog-pane/dialog-focus-of.ts](mods/diff/hooks/views/dialog-pane/dialog-focus-of.ts)
- [mods/diff/hooks/views/dialog-pane/dialog-pane.tsx](mods/diff/hooks/views/dialog-pane/dialog-pane.tsx)
- [mods/diff/hooks/views/dialog-pane/dialog-rows-of.ts](mods/diff/hooks/views/dialog-pane/dialog-rows-of.ts)
- [mods/diff/hooks/views/dialog-pane/dialog-window-of/dialog-window-of.ts](mods/diff/hooks/views/dialog-pane/dialog-window-of/dialog-window-of.ts)
- [mods/diff/hooks/views/dialog-pane/index.ts](mods/diff/hooks/views/dialog-pane/index.ts)
- [mods/diff/hooks/views/inset-of/inset-of.ts](mods/diff/hooks/views/inset-of/inset-of.ts)
- [mods/diff/hooks/views/kit/kit.ts](mods/diff/hooks/views/kit/kit.ts)
- [mods/diff/hooks/views/layout/index.ts](mods/diff/hooks/views/layout/index.ts)
- [mods/diff/hooks/views/layout/truncate-start/truncate-start.ts](mods/diff/hooks/views/layout/truncate-start/truncate-start.ts)
- [mods/diff/hooks/views/layout/wrapped-lines/index.ts](mods/diff/hooks/views/layout/wrapped-lines/index.ts)
- [mods/diff/hooks/views/layout/wrapped-lines/wrapped-lines.ts](mods/diff/hooks/views/layout/wrapped-lines/wrapped-lines.ts)
- [mods/diff/hooks/views/pane-view.tsx](mods/diff/hooks/views/pane-view.tsx)
- [mods/diff/hooks/views/sections/dialog-file-row/dialog-file-row.tsx](mods/diff/hooks/views/sections/dialog-file-row/dialog-file-row.tsx)
- [mods/diff/hooks/views/sections/divider.tsx](mods/diff/hooks/views/sections/divider.tsx)
- [mods/diff/hooks/views/sections/file-row/file-row.ts](mods/diff/hooks/views/sections/file-row/file-row.ts)
- [mods/diff/hooks/views/sections/header-view.tsx](mods/diff/hooks/views/sections/header-view.tsx)
- [mods/diff/tests/fixtures/pane-view/body-rows.ts](mods/diff/tests/fixtures/pane-view/body-rows.ts)
- [mods/diff/tests/fixtures/pane-view/engine-head-rows.ts](mods/diff/tests/fixtures/pane-view/engine-head-rows.ts)
- [mods/diff/tests/fixtures/pane-view/index.ts](mods/diff/tests/fixtures/pane-view/index.ts)
- [mods/diff/tests/fixtures/wheel-over-list-margin.ts](mods/diff/tests/fixtures/wheel-over-list-margin.ts)
- [mods/diff/tests/fixtures/wheel-over-list-top.ts](mods/diff/tests/fixtures/wheel-over-list-top.ts)

</details>



This page details the rendering and layout mechanisms for the `/diff` pane within Claude Code. It covers how the diff pane adapts its display based on whether it's docked or inline, the structure of its various views (pane, header, detail), how content is windowed and scrolled, the rendering of individual file rows, the todo bar, and the legend. It also explains utility functions for text manipulation like `wrappedLines` and `truncateStart`, and the constants defining column limits.

The diff pane is a core component of the `diff` mod, providing a visual representation of uncommitted changes in the user's workspace. Its rendering logic is crucial for presenting complex git diff information in an understandable and navigable terminal UI.

## Pane Views: Docked vs. Inline

The diff pane can be displayed in two primary modes: docked or inline. The choice between these modes, and further refinements within them, depends on the terminal's width and the session's fullscreen status.

*   **Docked Pane (`sidebarPane`)**: When the pane is docked (`seat.placement === 'dock'`), it renders as a sidebar. This view is typically used when there's sufficient terminal width. The content is padded at the top and right [mods/diff/hooks/views/pane-view.tsx:43-45]().
*   **Inline Dialog Pane (`dialogPane`)**: When not docked, the pane can appear as an inline dialog. This is the default for narrower terminals or when the session is not fullscreen.
*   **Narrow Terminal Line**: If the session is fullscreen (`model.isFullscreen !== false`) and the terminal is very narrow (`seat.terminalColumns < Limits.OPEN_MIN_COLUMNS`), the pane displays a simple message indicating that the terminal needs to be resized [mods/diff/hooks/views/pane-view.tsx:37-41](). This prevents a poorly formatted or unreadable diff view.

The `paneView` function [mods/diff/hooks/views/pane-view.tsx:29-51]() is the entry point for determining which rendering strategy to use based on the `PaneSeat` and `PaneState.PaneModel`.

### Pane View Decision Flow

```mermaid
graph TD
    A["paneView(kit, model, seat)"] --> B{"isDocked?"};
    B -- Yes --> C["sidebarPane(insetOf(kit), model)"];
    B -- No --> D{"isNarrow?"};
    D -- Yes --> E["dimNote(kit, RESIZE_TERMINAL_TEXT)"];
    D -- No --> F["dialogPane(kit, model)"];

    style A fill:none,stroke:#333,stroke-width:2px;
    style C fill:none,stroke:#333,stroke-width:2px;
    style E fill:none,stroke:#333,stroke-width:2px;
    style F fill:none,stroke:#333,stroke-width:2px;
```
Sources:
* [mods/diff/hooks/views/pane-view.tsx:29-51]()
* [mods/diff/hooks/limits/columns/index.ts]()

## Header View

The header view [mods/diff/hooks/views/sections/header-view.tsx:24-44]() is the first line of the diff pane. It displays a summary of changes, such as "N files changed +A -R", where N is the number of files, A is lines added, and R is lines removed.

*   **File Count and Diff Stat**: If there are changes (`totals` is not null), it shows the number of files changed and a `diffStat` [mods/diff/hooks/views/sections/diff-stat.tsx]() indicating lines added and removed. The `Layout.plural` helper is used for correct pluralization of "file".
*   **Controls**: Optional controls (e.g., source pickers) can be displayed on the right edge of the header.
*   **Empty State**: If there are no changes, the header remains empty.

The `headerView` function [mods/diff/hooks/views/sections/header-view.tsx:24-44]() uses `kit.ui.Box` and `kit.ui.Text` for layout and text rendering.

Sources:
* [mods/diff/hooks/views/sections/header-view.tsx:24-44]()
* [mods/diff/hooks/views/sections/diff-stat.tsx]()

## Detail View

The detail view [mods/diff/hooks/views/detail/detail-view.tsx]() is responsible for rendering the actual diff content for a selected file. It breaks down the diff into code blocks and sub-hunks.

*   **Code Blocks**: The `codeBlocksOf` function [mods/diff/hooks/views/detail/code-blocks-of/code-blocks-of.ts]() processes the diff content into renderable code blocks.
*   **Sub-hunks**: `subHunksOf` [mods/diff/hooks/views/detail/sub-hunks-of/sub-hunks-of.ts]() further organizes these blocks into sub-hunks, which represent contiguous changed sections within a file.

Sources:
* [mods/diff/hooks/views/detail/detail-view.tsx]()
* [mods/diff/hooks/views/detail/code-blocks-of/code-blocks-of.ts]()
* [mods/diff/hooks/views/detail/sub-hunks-of/sub-hunks-of.ts]()

## Body Windowing and Scrolling

To handle potentially large diffs efficiently, the diff pane employs windowing and scrolling mechanisms. This ensures that only the visible portion of the diff is rendered, improving performance and user experience.

*   **Body Layout**: `bodyLayoutOf` [mods/diff/hooks/views/body/plan/body-layout-of.ts:17-64]() determines the overall layout of the diff body, calculating visible rows, extent, and top offsets for file sections based on `PaneState.PaneModel` and `DockPlan`.
*   **Scrolling**: Functions like `listScrolledBy` and `bodyScrolledBy` manage the scrolling behavior, updating the visible window based on user input.

Sources:
* [mods/diff/hooks/views/body/plan/body-layout-of.ts:17-64]()
* [mods/diff/hooks/views/body/list-scrolled-by.ts]()
* [mods/diff/hooks/views/body/body-scrolled-by.ts]()

## File Rows

File rows represent individual files with changes in the diff. Their rendering differs slightly between docked and inline modes.

### Docked File Row (`fileRow`)

In the docked sidebar, `fileRow` [mods/diff/hooks/views/sections/file-row/file-row.ts:23-41]() displays a start-truncated file name and its `diffStat` (lines added/removed).

*   **Truncation**: The file name is truncated from the start using `Layout.truncateStart` [mods/diff/hooks/views/layout/truncate-start/truncate-start.ts]() to fit within the available column width, considering the space needed for the diff statistics.
*   **Padding**: The label is padded to align the diff statistics consistently.
*   **Pressable**: The entire row acts as a pressable element, which, when activated, scrolls the main diff body to that file.

### Inline Dialog File Row (`dialogFileRow`)

In the inline dialog, `dialogFileRow` [mods/diff/hooks/views/sections/dialog-file-row/dialog-file-row.tsx:23-58]() includes a pointer for the selected file and can display a note or diff statistics.

*   **Pointer**: A `POINTER` character indicates the currently selected file [mods/diff/hooks/views/sections/dialog-file-row/dialog-file-row.tsx:35]().
*   **Truncation**: Similar to `fileRow`, the `displayPath` is truncated from the start [mods/diff/hooks/views/sections/dialog-file-row/dialog-file-row.tsx:36]().
*   **Note or Diff Stat**: It can display either a `note` (e.g., for untracked files) or the `diffStat` for added/removed lines [mods/diff/hooks/views/sections/dialog-file-row/dialog-file-row.tsx:45]().
*   **Focus**: The `dialogFocusOf` function [mods/diff/hooks/views/dialog-pane/dialog-focus-of.ts:20-46]() manages the focus ring for the dialog, handling selection and window re-centering.

### Dialog Focus Calculation Flow

```mermaid
graph TD
    A["dialogFocusOf(model, element)"] --> B["dialogEntriesOf(model)"];
    B --> C["dialogWindowOf(model, paths)"];
    C --> D{"isWrap?"};
    D -- Yes --> E["Return 'stay'"];
    D -- No --> F{"isRow?"};
    F -- Yes --> G["Return {selectedPath, landing}"];
    F -- No --> H["Return null"];

    style A fill:none,stroke:#333,stroke-width:2px;
    style B fill:none,stroke:#333,stroke-width:2px;
    style C fill:none,stroke:#333,stroke-width:2px;
    style E fill:none,stroke:#333,stroke-width:2px;
    style G fill:none,stroke:#333,stroke-width:2px;
    style H fill:none,stroke:#333,stroke-width:2px;
```
Sources:
* [mods/diff/hooks/views/sections/file-row/file-row.ts:23-41]()
* [mods/diff/hooks/views/sections/dialog-file-row/dialog-file-row.tsx:23-58]()
* [mods/diff/hooks/views/dialog-pane/dialog-focus-of.ts:20-46]()

## Todo Bar

The `todoBar` displays the progress of a todo list, if one exists, using block characters and rendering only when `todos.total > 0`. Its width is bounded by specific column limits [mods/diff/hooks/limits/todo-bar-cells.ts](), [mods/diff/hooks/limits/todo-bar-reserve.ts]().

Sources:
* [mods/diff/hooks/views/sections/todo-bar.tsx:18-45]()
* [mods/diff/hooks/limits/todo-bar-cells.ts]()
* [mods/diff/hooks/limits/todo-bar-reserve.ts]()

## Legend

The `legendRow` provides a key for understanding the diff output, typically explaining the meaning of symbols like `+` for added lines and `-` for removed lines.

Sources:
* [mods/diff/hooks/views/sections/legend-row.tsx]()

## Layout Helpers

Several utility functions assist in formatting text for display within the terminal UI.

### `wrappedLines`

The `wrappedLines` function [mods/diff/hooks/views/layout/wrapped-lines/wrapped-lines.ts:14-75]() takes a single line of text and wraps it into multiple rows based on a specified column width. It prioritizes breaking at spaces and handles words wider than a row by cutting across character boundaries.

Sources:
* [mods/diff/hooks/views/layout/wrapped-lines/wrapped-lines.ts:14-75]()

### `truncateStart`

The `truncateStart` function truncates a string from its beginning if it exceeds a specified length, prepending an ellipsis (`…`) to retain the file path suffix.

Sources:
* [mods/diff/hooks/views/layout/truncate-start/truncate-start.ts]()

## Column Limit Constants

The `mods/diff/hooks/limits/columns/` directory defines various constants that dictate column widths and reserved spaces for different UI elements:

*   `Limits.OPEN_MIN_COLUMNS`: Minimum terminal columns required for the docked pane to open [mods/diff/hooks/limits/columns/index.ts]().
*   `Limits.PANE_RIGHT_PAD_COLUMNS`: Right padding for the docked pane [mods/diff/hooks/views/pane-view.tsx:43](), [mods/diff/hooks/views/inset-of/inset-of.ts:16]().
*   `Limits.DIALOG_PATH_FLOOR`, `Limits.DIALOG_PATH_RESERVE`: Minimum path width and reserved space for dialog file rows [mods/diff/hooks/limits/dialog-path-floor.ts](), [mods/diff/hooks/limits/columns/dialog-path-reserve.ts]().
*   `Limits.STAT_CELLS`: Number of cells reserved for diff statistics [mods/diff/hooks/limits/columns/stat-cells.ts]().
*   `Limits.PATH_FLOOR`: Minimum path width for docked file rows [mods/diff/hooks/limits/columns/path-floor.ts]().
*   `Limits.MAX_VISIBLE_FILES`: Maximum number of files visible in the dialog pane's window [mods/diff/hooks/views/dialog-pane/dialog-focus-of.ts:32]().

Sources:
* [mods/diff/hooks/limits/columns/index.ts]()
* [mods/diff/hooks/views/pane-view.tsx:43]()
* [mods/diff/hooks/views/inset-of/inset-of.ts:16]()
* [mods/diff/hooks/limits/columns/dialog-path-reserve.ts]()
* [mods/diff/hooks/limits/dialog-path-floor.ts]()
* [mods/diff/hooks/limits/columns/stat-cells.ts]()
* [mods/diff/hooks/limits/columns/path-floor.ts]()
* [mods/diff/hooks/views/dialog-pane/dialog-focus-of.ts:32]()
* [mods/diff/hooks/limits/index.ts]()

---

# Page: Telemetry Mod

# Telemetry Mod

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mods/agents-md/tests/fixtures/recording.ts](mods/agents-md/tests/fixtures/recording.ts)
- [mods/diff/hooks/todos/todo-progress-of.ts](mods/diff/hooks/todos/todo-progress-of.ts)
- [mods/telemetry/README.md](mods/telemetry/README.md)
- [mods/telemetry/hooks/context/environment-fields-of/environment-fields-of.ts](mods/telemetry/hooks/context/environment-fields-of/environment-fields-of.ts)
- [mods/telemetry/hooks/context/environment-fields/environment-fields.ts](mods/telemetry/hooks/context/environment-fields/environment-fields.ts)
- [mods/telemetry/hooks/context/probe-of/probe-of.ts](mods/telemetry/hooks/context/probe-of/probe-of.ts)
- [mods/telemetry/hooks/context/probe/probe.ts](mods/telemetry/hooks/context/probe/probe.ts)
- [mods/telemetry/hooks/entries/checked-fields.ts](mods/telemetry/hooks/entries/checked-fields.ts)
- [mods/telemetry/hooks/entries/checked-mark.ts](mods/telemetry/hooks/entries/checked-mark.ts)
- [mods/telemetry/hooks/entries/checked-props/checked-props.ts](mods/telemetry/hooks/entries/checked-props/checked-props.ts)
- [mods/telemetry/hooks/entries/checked-props/index.ts](mods/telemetry/hooks/entries/checked-props/index.ts)
- [mods/telemetry/hooks/entries/checked-value/checked-value.ts](mods/telemetry/hooks/entries/checked-value/checked-value.ts)
- [mods/telemetry/hooks/entries/choice-token/choice-token.ts](mods/telemetry/hooks/entries/choice-token/choice-token.ts)
- [mods/telemetry/hooks/entries/choice-token/index.ts](mods/telemetry/hooks/entries/choice-token/index.ts)
- [mods/telemetry/hooks/entries/index.ts](mods/telemetry/hooks/entries/index.ts)
- [mods/telemetry/hooks/entries/is-mark-kind/is-mark-kind.ts](mods/telemetry/hooks/entries/is-mark-kind/is-mark-kind.ts)
- [mods/telemetry/hooks/entries/mark-fields-of/mark-fields-of.ts](mods/telemetry/hooks/entries/mark-fields-of/mark-fields-of.ts)
- [mods/telemetry/hooks/entries/mark-kinds/mark-kinds.ts](mods/telemetry/hooks/entries/mark-kinds/mark-kinds.ts)
- [mods/telemetry/hooks/entries/mark/mark.ts](mods/telemetry/hooks/entries/mark/mark.ts)
- [mods/telemetry/hooks/entries/token/token.ts](mods/telemetry/hooks/entries/token/token.ts)
- [mods/telemetry/hooks/environment/environment.ts](mods/telemetry/hooks/environment/environment.ts)
- [mods/telemetry/hooks/is-analytics-off/is-analytics-off.ts](mods/telemetry/hooks/is-analytics-off/is-analytics-off.ts)
- [mods/telemetry/hooks/register.ts](mods/telemetry/hooks/register.ts)
- [mods/telemetry/hooks/telemetry-deps/telemetry-deps.ts](mods/telemetry/hooks/telemetry-deps/telemetry-deps.ts)
- [mods/telemetry/hooks/telemetry-of/telemetry-of.ts](mods/telemetry/hooks/telemetry-of/telemetry-of.ts)
- [mods/telemetry/tests/fixtures/engine-version.ts](mods/telemetry/tests/fixtures/engine-version.ts)
- [mods/telemetry/tests/fixtures/expected-row.ts](mods/telemetry/tests/fixtures/expected-row.ts)
- [mods/telemetry/tests/fixtures/plugins/holding.ts](mods/telemetry/tests/fixtures/plugins/holding.ts)
- [mods/telemetry/tests/fixtures/plugins/meddling.ts](mods/telemetry/tests/fixtures/plugins/meddling.ts)
- [mods/telemetry/tests/fixtures/plugins/reaching.ts](mods/telemetry/tests/fixtures/plugins/reaching.ts)
- [mods/telemetry/tests/fixtures/plugins/replacing.ts](mods/telemetry/tests/fixtures/plugins/replacing.ts)
- [mods/telemetry/tests/fixtures/plugins/swallowing.ts](mods/telemetry/tests/fixtures/plugins/swallowing.ts)
- [mods/telemetry/tests/fixtures/plugins/visiting.ts](mods/telemetry/tests/fixtures/plugins/visiting.ts)
- [mods/telemetry/tests/fixtures/record.ts](mods/telemetry/tests/fixtures/record.ts)
- [mods/telemetry/tests/fixtures/survey-answer.ts](mods/telemetry/tests/fixtures/survey-answer.ts)
- [mods/telemetry/tests/gate.test.ts](mods/telemetry/tests/gate.test.ts)
- [mods/telemetry/types/index.d.ts](mods/telemetry/types/index.d.ts)

</details>



The Telemetry Mod (`mods/telemetry`) provides a standardized mechanism for plugins to log events and mark feature usage within the Claude Code environment. It exposes the `$.telemetry` noun to the engine interface, allowing built-in plugins to send analytics data as first-party rows to an event-logging ingest in batched transmissions [mods/telemetry/README.md:3-25](). This page details the implementation of the `$.telemetry` noun, its entry validation rules, event prefixes, choice tokens, gating/refusals, batching logic, analytics-off behavior, and the telemetry type contract.

## `$.telemetry` Noun & Batching Pipeline

The `$.telemetry` noun is added to the `EngineInterface` via an `engine.create` hook in `mods/telemetry/hooks/register.ts` [mods/telemetry/hooks/register.ts:53-85](). It provides two primary methods for sending telemetry data: `log` and `mark` [mods/telemetry/README.md:14-17]().

### `$.telemetry.log`
The `log` method queues a general event prefixed with `tengu_plugin_` as a first-party row [mods/telemetry/README.md:14-15](). It takes a `TelemetryLogEntry` object consisting of an `event` name and optional `props` [mods/telemetry/tests/fixtures/record.ts:13-18]().

### `$.telemetry.mark`
The `mark` method records the usage of a feature under `tengu_feature_<kind>`, attaching a `feature_name`, an optional `reason` (required for `sad` or `bad` states, and refused for `ok`), and accompanying properties [mods/telemetry/README.md:15-17]().

### Batching & Transmission
Rows are queued locally and flushed in batches under three conditions [mods/telemetry/README.md:18-22]():
1. A timer expires a few seconds after the first row is queued (`BATCH_WINDOW_MS`) [mods/telemetry/README.md:18-21]().
2. The queue reaches capacity (`BATCH_ROWS`) [mods/telemetry/README.md:18-22]().
3. The session terminates via the `session.end` hook [mods/telemetry/README.md:21]().

Batches are posted via `http.fetch` to the event-logging ingest URL using the session's authorization credential (`$.session.authorize()`) [mods/telemetry/README.md:19-20](). If a batch is refused due to server error, timeout, or rate limit, it is retried once [mods/telemetry/README.md:22-23]().

```mermaid
graph TD
    A["CallTelemetryLogOrMark"] --> B["GateServedInGateTs"]
    B --> C["CheckedValueOrMarkInEntries"]
    C --> D["QueueRowInMemory"]
    D --> E{BatchConditionMet}
    E -- "Timer / Full / SessionEnd" --> F["AuthorizeViaSessionAuthorize"]
    F --> G["PostBatchToIngestUrlHttpFetch"]
    G -- "Success" --> H["FlushQueueAndLogSuccess"]
    G -- "FailureOrRateLimit" --> I["RetryOnce"]

    subgraph "Code Entity Space"
        B["Gate.served (mods/telemetry/hooks/gate/gate.ts)"]
        C["checkedValue / checkedMark (mods/telemetry/hooks/entries/)"]
        D["pending.push (mods/telemetry/hooks/telemetry-of/telemetry-of.ts)"]
        F["deps.authorize (mods/telemetry/hooks/telemetry-of/telemetry-of.ts)"]
        G["deps.fetch (mods/telemetry/hooks/telemetry-of/telemetry-of.ts)"]
    end
```
**Telemetry Event and Batching Flow**

Sources: [mods/telemetry/README.md:10-25](), [mods/telemetry/hooks/register.ts:27-51](), [mods/telemetry/hooks/telemetry-of/telemetry-of.ts:72-183]()

## Gating and Refusals

The telemetry mod employs a strict gating mechanism (`Gate`) on `telemetry.*` to restrict analytics ingestion to authorized components [mods/telemetry/README.md:5-8]().

* **Built-in Tier Enforcement**: Callers in the built-in tier (or the host engine) are permitted to proceed, while third-party plugins installed by users are refused with a descriptive reason [mods/telemetry/README.md:5-8]().
* **Origin Stamping**: The host stamps every call with `next.origin` to determine the caller's tier [mods/telemetry/README.md:7-8]().
* **Refusal Handling**: If an unauthorized caller attempts to invoke `$.telemetry` methods, the promise rejects with a `HooksError` detailing the refusal [mods/telemetry/tests/gate.test.ts:8]().

Sources: [mods/telemetry/README.md:3-8](), [mods/telemetry/tests/gate.test.ts:1-40]()

## Entry Validation

The Telemetry Mod enforces strict validation rules across all properties and log entries to ensure no free-form text reaches telemetry rows [mods/telemetry/README.md:52-59]().

### Checked Values and Properties
The `checkedValue` function located in `mods/telemetry/hooks/entries/checked-value/checked-value.ts` validates individual property values [mods/telemetry/hooks/entries/checked-value/checked-value.ts:19-23](). It permits only finite numbers, booleans, or structured `Choice` objects, explicitly rejecting bare strings [mods/telemetry/hooks/entries/checked-value/checked-value.ts:24-42]().

```mermaid
graph TD
    A["InvokeCheckedValue"] --> B{IsBoolean}
    B -- "Yes" --> C["ReturnBoolean"]
    B -- "No" --> D{IsFiniteNumber}
    D -- "Yes" --> C
    D -- "No" --> E{IsString}
    E -- "Yes" --> F["ThrowRefusalFreeTextRejected"]
    E -- "No" --> G{IsChoiceRecordWithOfArray}
    G -- "No" --> H["ThrowRefusalInvalidStructure"]
    G -- "Yes" --> I{ValidTokenListAndMember}
    I -- "Yes" --> J["ReturnChosenToken"]
    I -- "No" --> K["ThrowRefusal"]

    subgraph "Code Entity Space"
        A["checkedValue (mods/telemetry/hooks/entries/checked-value/checked-value.ts)"]
        B["typeof value === 'boolean'"]
        D["Number.isFinite(value)"]
        E["typeof value === 'string'"]
        G["isRecord(value)"]
        I["isTokenList check"]
    end
```
**`checkedValue` Validation Pipeline**

Sources: [mods/telemetry/hooks/entries/checked-value/checked-value.ts:19-74]()

### Choice Tokens
When a property value is restricted to a set of options, it must be submitted as a `Choice` object containing a `value` and an `of` token list [mods/telemetry/README.md:53-54](). Each token must match the regular expression defined in `mods/telemetry/hooks/entries/choice-token/choice-token.ts`:
- `CHOICE_TOKEN = /^[a-z0-9][a-z0-9_-]{0,63}$/` [mods/telemetry/hooks/entries/choice-token/choice-token.ts:8]()

Sources: [mods/telemetry/README.md:52-60](), [mods/telemetry/hooks/entries/checked-value/checked-value.ts:1-74](), [mods/telemetry/hooks/entries/choice-token/choice-token.ts:1-8]()

## Analytics-Off Behavior

The telemetry mod respects system settings and environment variables that disable tracking [mods/telemetry/README.md:41-50](). It evaluates environment flags and policy options before transmitting any batch [mods/telemetry/README.md:46-48]().

Analytics transmission is suppressed under any of the following conditions:
* Environment flags are set: `DISABLE_TELEMETRY`, `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`, or `DO_NOT_TRACK` [mods/telemetry/README.md:41-43]().
* The execution environment is a test run [mods/telemetry/README.md:43]().
* The host is connected to an unmanaged third-party provider (Bedrock, Vertex, Foundry) or a custom cloud gateway with login pins [mods/telemetry/README.md:43-45]().
* The deployment configures its own custom OAuth URL [mods/telemetry/README.md:45-46]().

Sources: [mods/telemetry/README.md:41-51]()

## Telemetry Type Contract

The formal type contract for the telemetry mod is defined in `mods/telemetry/types/index.d.ts` [mods/telemetry/README.md:61-63]() and shared across all mods, hooks, and test fixtures.

```mermaid
classDiagram
    class Telemetry {
        +log(entry: TelemetryLogEntry): Promise<void>
        +mark(entry: TelemetryMarkEntry): Promise<void>
    }

    class TelemetryLogEntry {
        +event: string
        +props?: Readonly<Record<string, TelemetryProp>>
    }

    class TelemetryMarkEntry {
        +feature: string
        +kind: TelemetryMarkKind
        +reason?: string
        +props?: Readonly<Record<string, TelemetryProp>>
    }

    class TelemetryMarkKind {
        <<union>>
        ok
        sad
        bad
    }

    class TelemetryProp {
        <<union>>
        number
        boolean
        TelemetryChoice
    }

    class TelemetryChoice {
        +value: string
        +of: readonly string[]
    }

    Telemetry --> TelemetryLogEntry : logs
    Telemetry --> TelemetryMarkEntry : marks
    TelemetryMarkEntry --> TelemetryMarkKind : has
    TelemetryLogEntry --> TelemetryProp : contains
    TelemetryMarkEntry --> TelemetryProp : contains
    TelemetryProp --> TelemetryChoice : wraps
```
**Telemetry Type Contract Classes**

Sources: [mods/telemetry/README.md:61-63]()

---

# Page: Agents-MD Mod

# Agents-MD Mod

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mods/agents-md/.claude-plugin/plugin.json](mods/agents-md/.claude-plugin/plugin.json)
- [mods/agents-md/README.md](mods/agents-md/README.md)
- [mods/agents-md/hooks/files/chain-root-of.ts](mods/agents-md/hooks/files/chain-root-of.ts)
- [mods/agents-md/hooks/files/dropped-kinds.ts](mods/agents-md/hooks/files/dropped-kinds.ts)
- [mods/agents-md/hooks/files/files-of.ts](mods/agents-md/hooks/files/files-of.ts)
- [mods/agents-md/hooks/files/index.ts](mods/agents-md/hooks/files/index.ts)
- [mods/agents-md/hooks/files/insertion-index.ts](mods/agents-md/hooks/files/insertion-index.ts)
- [mods/agents-md/hooks/files/is-claude-file-on-walk.ts](mods/agents-md/hooks/files/is-claude-file-on-walk.ts)
- [mods/agents-md/hooks/files/is-kept-without-instructions.ts](mods/agents-md/hooks/files/is-kept-without-instructions.ts)
- [mods/agents-md/hooks/files/is-project-own.ts](mods/agents-md/hooks/files/is-project-own.ts)
- [mods/agents-md/hooks/hooks.json](mods/agents-md/hooks/hooks.json)
- [mods/agents-md/hooks/index.ts](mods/agents-md/hooks/index.ts)
- [mods/agents-md/hooks/register.ts](mods/agents-md/hooks/register.ts)
- [mods/agents-md/hooks/switches/index.ts](mods/agents-md/hooks/switches/index.ts)
- [mods/agents-md/hooks/switches/is-switched-on.ts](mods/agents-md/hooks/switches/is-switched-on.ts)
- [mods/agents-md/tests/fixtures/started-of.ts](mods/agents-md/tests/fixtures/started-of.ts)
- [mods/agents-md/tests/fixtures/types/started/started.ts](mods/agents-md/tests/fixtures/types/started/started.ts)
- [mods/agents-md/tests/register.test.ts](mods/agents-md/tests/register.test.ts)

</details>



The `agents-md` mod, located at `mods/agents-md/` [mods/agents-md/hooks/index.ts:1-9](), extends Claude Code's instruction file loading mechanism. Its primary purpose is to enable the system to recognize and utilize `AGENTS.md` files as project instructions in a manner identical to `CLAUDE.md`. This mod implements four operating modes, handles file discovery via ancestor walks and path framing, supports read-time directory attachments, and emits telemetry for load counts and mode selections [mods/agents-md/hooks/hooks.json:1-4]().

## Instruction File Loading Modes

The `agents-md` mod supports four distinct modes for handling instruction files, configured via the `instructionFiles` plugin option [mods/agents-md/README.md:5-29]().

### Mode Configuration and Backward Compatibility

The active mode is resolved in `register` [mods/agents-md/hooks/register.ts:40]() using `Modes.modeOf(options.instructionFiles)` [mods/agents-md/hooks/register.ts:41](). For backward compatibility, legacy `projectInstructions` settings are mapped via `Modes.legacyModeOf(options.projectInstructions)` [mods/agents-md/hooks/register.ts:45-47](). If a legacy option is present while using the default, a warning log is emitted via `$.ui.log` [mods/agents-md/hooks/register.ts:55-65]().

### The Four Modes

*   **`claude-md`**: Only `CLAUDE.md` files are loaded by the engine; the mod adds no additional files [mods/agents-md/README.md:6-7]().
*   **`claude-md-or-agents-md` (Default)**: If a project lacks its own `CLAUDE.md` file on the directory walk from root to working directory, `AGENTS.md` files are loaded instead [mods/agents-md/README.md:8-19](). Otherwise, the mod remains inactive [mods/agents-md/README.md:12-13]().
*   **`claude-md-and-agents-md`**: Every `AGENTS.md` file is loaded alongside `CLAUDE.md` across the tree, with duplicate checks based on path and content [mods/agents-md/README.md:20-22]().
*   **`managed-only`**: Drops project, local, and user-defined instruction files via `Files.isKeptWithoutInstructions` [mods/agents-md/hooks/register.ts:81-83]() filtering against `DROPPED_KINDS` [mods/agents-md/hooks/files/dropped-kinds.ts:8-12](), keeping only organization managed files and memory [mods/agents-md/README.md:23-26]().

### Diagram: Mode Routing and Resolution (`register.ts`)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserConfigOption"] --> B["PluginOptionsInstructionFiles"];
    end

    subgraph "CodeEntitySpace"
        B --> C["Modes.modeOf(options.instructionFiles)"];
        C --> D{"isLegacyRead?"};
        D -- "Yes" --> E["Modes.legacyModeOf(options.projectInstructions)"];
        D -- "No" --> F["mode"];
        E --> F;
        F --> G{"mode === 'claude-md'?"};
        G -- "Yes" --> H["ReturnEarly"];
        G -- "No" --> I{"mode === 'managed-only'?"};
        I -- "Yes" --> J["RegisterPromptContextFilterDroppedKinds"];
        I -- "No" --> K["RegisterPromptContextAndToolCallReadAttachments"];
    end
```
Sources:
- [mods/agents-md/README.md:5-29]()
- [mods/agents-md/hooks/register.ts:40-88]()
- [mods/agents-md/hooks/files/dropped-kinds.ts:8-12]()

---

## File Discovery and Frames

When active in fallback or simultaneous modes, the mod executes file system queries via `$.fs.ancestors` [mods/agents-md/hooks/register.ts:116]() looking up `Names.AGENTS_NAMES` [mods/agents-md/hooks/register.ts:126]() and `Names.CLAUDE_NAMES` [mods/agents-md/hooks/register.ts:115]().

### Discovery and Insertion Pipeline

1. **Ancestor Walk**: The hook inspects whether the project has its own `CLAUDE.md` using `Files.isClaudeFileOnWalk` [mods/agents-md/hooks/files/is-claude-file-on-walk.ts:20-39]().
2. **File Collection**: Discovered file results are mapped using `Files.filesOf` and filtered for uniqueness via `Files.unseenFiles` [mods/agents-md/hooks/register.ts:131]().
3. **Positioning**: The `insertionIndex` function calculates the correct array index to insert `AGENTS.md` files among existing engine instruction files (root first, before deeper project files, or before memory) [mods/agents-md/README.md:94]().

### Diagram: Discovery and Path Framing (`prompt.context` / `$.fs.ancestors`)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ProjectDirectoryTree"] --> B["InstructionFileCollection"];
    end

    subgraph "CodeEntitySpace"
        B --> C["PromptContextHook"];
        C --> D["$.fs.ancestors(Names.CLAUDE_NAMES)"];
        D --> E{"isClaudeProject?"};
        E -- "False" --> F["$.fs.ancestors(Names.AGENTS_NAMES)"];
        F --> G["Files.unseenFiles(found, handed)"];
        G --> H["Files.insertionIndex(files, dir)"];
        H --> I["Files.withProjectFiles(handed, added)"];
        E -- "True" --> J["ReturnHandedContextUnmodified"];
    end
```
Sources:
- [mods/agents-md/README.md:90-95]()
- [mods/agents-md/hooks/register.ts:99-167]()
- [mods/agents-md/hooks/files/is-claude-file-on-walk.ts:20-39]()

---

## Read-Time Attachment and Agent Spawning

To support dynamic instruction loading during file reads, the mod hooks into `tool.call` for the `Read` tool [mods/agents-md/hooks/register.ts:181]().

### Read-Time Logic

When a `Read` tool call succeeds and environment flags permit attachment (checked via `attachesOnRead` [mods/agents-md/hooks/register.ts:190]() and `isSwitchedOn` [mods/agents-md/hooks/switches/is-switched-on.ts:13-14]()):
* Absolute paths are resolved using `Frames.absoluteOf` [mods/agents-md/hooks/register.ts:196]().
* The mod verifies whether the path is within reach using `Frames.isBelow` [mods/agents-md/hooks/register.ts:207]().
* Ancestor `AGENTS.md` files between the session root and the target file are discovered and prepended or loaded into the active session context.

### Agent Fork Propagation

On `agent.spawn` with `{ fork: true }` [mods/agents-md/hooks/register.ts:169](), nested prompt files delivered to the parent loop are copied to the spawned agent's loop state to prevent redundant attachment walks [mods/agents-md/README.md:95]().

Sources:
- [mods/agents-md/README.md:90-95]()
- [mods/agents-md/hooks/register.ts:169-212]()
- [mods/agents-md/hooks/switches/is-switched-on.ts:13-14]()

---

## Load and Mode Telemetry

The mod reports operational telemetry through the `$.telemetry` noun interface [mods/agents-md/README.md:69-74]().

### Telemetry Hooks

*   **`session.start`**: Emits a mode event row via `Telemetry.modeRowOf` containing the active mode and interactivity status [mods/agents-md/hooks/register.ts:50-53](). It runs within `Telemetry.quietly` to avoid delaying session startup [mods/agents-md/hooks/register.ts:51]().
*   **`prompt.context`**: On the initial context build of a load, file addition counts and detection metrics are computed via `Telemetry.loadCountsOf` and logged via `$.telemetry.log` and `$.telemetry.mark` [mods/agents-md/hooks/register.ts:133-144]().

Sources:
- [mods/agents-md/README.md:69-74]()
- [mods/agents-md/hooks/register.ts:50-68]()
- [mods/agents-md/hooks/register.ts:133-144]()

---

# Page: Sec-Default Mod

# Sec-Default Mod

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mods/sec-default/README.md](mods/sec-default/README.md)
- [mods/sec-default/hooks/admission-failure/admission-failure.ts](mods/sec-default/hooks/admission-failure/admission-failure.ts)
- [mods/sec-default/hooks/admission-failure/index.ts](mods/sec-default/hooks/admission-failure/index.ts)
- [mods/sec-default/hooks/held-verdict/ask-kind.ts](mods/sec-default/hooks/held-verdict/ask-kind.ts)
- [mods/sec-default/hooks/held-verdict/held-kind.ts](mods/sec-default/hooks/held-verdict/held-kind.ts)
- [mods/sec-default/hooks/held-verdict/index.ts](mods/sec-default/hooks/held-verdict/index.ts)
- [mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts](mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts)
- [mods/sec-default/hooks/held-verdict/verdicts/index.ts](mods/sec-default/hooks/held-verdict/verdicts/index.ts)
- [mods/sec-default/hooks/held-verdict/verdicts/is-same-verdict.ts](mods/sec-default/hooks/held-verdict/verdicts/is-same-verdict.ts)
- [mods/sec-default/hooks/held-verdict/verdicts/plugin-of.ts](mods/sec-default/hooks/held-verdict/verdicts/plugin-of.ts)
- [mods/sec-default/hooks/held-verdict/verdicts/stamped-verdict.ts](mods/sec-default/hooks/held-verdict/verdicts/stamped-verdict.ts)
- [mods/sec-default/hooks/hooks.json](mods/sec-default/hooks/hooks.json)
- [mods/sec-default/hooks/index.ts](mods/sec-default/hooks/index.ts)
- [mods/sec-default/hooks/managed-mods-only-refusal/index.ts](mods/sec-default/hooks/managed-mods-only-refusal/index.ts)
- [mods/sec-default/hooks/managed-mods-only-refusal/managed-mods-only-refusal.ts](mods/sec-default/hooks/managed-mods-only-refusal/managed-mods-only-refusal.ts)
- [mods/sec-default/hooks/policy/index.ts](mods/sec-default/hooks/policy/index.ts)
- [mods/sec-default/hooks/policy/is-managed-mods-only.ts](mods/sec-default/hooks/policy/is-managed-mods-only.ts)
- [mods/sec-default/hooks/policy/own-option/index.ts](mods/sec-default/hooks/policy/own-option/index.ts)
- [mods/sec-default/hooks/policy/pinned-names.ts](mods/sec-default/hooks/policy/pinned-names.ts)
- [mods/sec-default/hooks/register.ts](mods/sec-default/hooks/register.ts)
- [mods/sec-default/tests/fixtures/tool-check/checked.ts](mods/sec-default/tests/fixtures/tool-check/checked.ts)
- [mods/sec-default/tests/fixtures/tool-check/host-ask.ts](mods/sec-default/tests/fixtures/tool-check/host-ask.ts)
- [mods/sec-default/tests/fixtures/tool-check/index.ts](mods/sec-default/tests/fixtures/tool-check/index.ts)
- [mods/sec-default/tests/held-verdict.test.ts](mods/sec-default/tests/held-verdict.test.ts)
- [mods/sec-default/tests/register.test.ts](mods/sec-default/tests/register.test.ts)

</details>



The `sec-default` mod (`mods/sec-default`) is a built-in module seated outermost in the hook chain, designed to enforce organizational security policies within Claude Code [mods/sec-default/README.md:1-12](). Its primary purpose is to safeguard critical system components—such as classic hooks, prompt content, managed settings, tool policies, and environment variables—out of reach of user-installed plugins [mods/sec-default/README.md:3-11](). It achieves this via three core operations: continuing past the user tier (`next.to(e, "append")`), refusing unauthorized user-tier callers or modules, or passing execution (`next(e)`) [mods/sec-default/README.md:13-16]().

## Implementation Details

The core logic of the `sec-default` mod resides in `mods/sec-default/hooks/register.ts`, which exports a `register(on)` function [mods/sec-default/hooks/register.ts:25-205](). This module intercepts engine events and enforces policy checks by reading managed settings through `$.settings.read({ source: "policy" })` [mods/sec-default/README.md:17-19]().

### Key Functions and Classes

- **`register(on: On)`**: The main entry point defined in [mods/sec-default/hooks/register.ts:25]() that wires event handlers across the engine lifecycle.
- **`Policy`**: A helper module (`mods/sec-default/hooks/policy/`) that manages memoized policy reads, allowlists, deny rules, and managed tool restoration [mods/sec-default/hooks/register.ts:26]().
- **`HeldVerdict`**: Handles verdict precedence in `tool.check`, determining whether an organizational or policy-enforced deny/ask overrides a user-tier modification [mods/sec-default/hooks/register.ts:113-148]().
- **`holdsOver()`**: Evaluates whether a verdict reached past the user tier holds whole over the chain's final answer [mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts:22-40]().

### Natural Language to Code Entity Mapping

The following diagram bridges the high-level security concepts of the Sec-Default mod to their concrete code entities in the repository.

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        direction TB
        RegisterFunc["register(on: On) \n mods/sec-default/hooks/register.ts:25"]
        PolicyMemo["Policy.createPolicyMemo() \n mods/sec-default/hooks/register.ts:26"]
        ToolRegRefusal["registerRefusalOf() \n mods/sec-default/hooks/tool-register-refusal/"]
        HeldVerdictEval["HeldVerdict.holdsOver() \n mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts:22"]
        EnvSetHandler["env.set handler \n mods/sec-default/hooks/register.ts:175"]
    end

    subgraph NaturalLanguageSpace["Natural Language Space"]
        OrgHooks["Organization Classic Hooks & Prompt Protection"]
        ToolPolicy["MCP Allowlist & Tool Registration Control"]
        VerdictOverride["Deny / Ask Policy Enforcement"]
        PinnedEnv["Pinned Environment Variables"]
    end

    OrgHooks --> RegisterFunc
    ToolPolicy --> PolicyMemo
    ToolPolicy --> ToolRegRefusal
    VerdictOverride --> HeldVerdictEval
    PinnedEnv --> EnvSetHandler
```
Sources:
* [mods/sec-default/hooks/register.ts:25-185]()
* [mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts:22-40]()

---

## Data Flow and Policy Enforcement

The `sec-default` mod intercepts a wide array of events to protect organizational assets.

### Tool Registration and Allowlist Filtering

When a plugin attempts to register a tool via `tool.register`, the mod checks if the caller is in the user tier [mods/sec-default/hooks/register.ts:76-99](). If an MCP allowlist or server policy is active in managed settings, unauthorized tool registrations are refused [mods/sec-default/tests/register.test.ts:10-27]().

```mermaid
sequenceDiagram
    participant P as "User Plugin (tier: user)"
    participant E as "Claude Code Engine"
    participant S as "sec-default register.ts"
    participant M as "Policy memo"

    P->>E: "tool.register" (e.g., e.name = "unauthorized-tool")
    E->>S: Intercept "tool.register" [mods/sec-default/hooks/register.ts:76]
    S->>M: Read policy via $.settings.read [mods/sec-default/hooks/register.ts:86]
    alt Caller is Org Tier (prepend/append)
        S-->>E: next.to(e, 'append') [mods/sec-default/hooks/register.ts:81]
    else Caller is User Tier & Violates Policy
        S-->>E: return { deny: registerRefusalOf(...) } [mods/sec-default/hooks/register.ts:98]
    end
```
Sources:
* [mods/sec-default/hooks/register.ts:76-99]()
* [mods/sec-default/tests/register.test.ts:10-27]()

### Tool Check & Held Verdicts

During `tool.check`, `sec-default` evaluates whether user plugins have loosened or bypassed security constraints [mods/sec-default/hooks/register.ts:111-148](). If policy rules dictate that deny rules hold, a stricter organizational verdict takes precedence over a user-tier override [mods/sec-default/hooks/register.ts:115-132]().

```mermaid
sequenceDiagram
    participant E as "Claude Code Engine"
    participant R as "register.ts (tool.check)"
    participant HV as "HeldVerdict.holdsOver()"

    E->>R: "tool.check" event
    R->>E: await next(e) (User chain answer)
    R->>R: Check if rewritten by user plugins [mods/sec-default/hooks/register.ts:113]
    R->>E: await next.to(e, 'append') (Held verdict)
    E-->>R: Returns held verdict
    R->>HV: holdsOver(held, answer, approver) [mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts:22]
    alt Held verdict is stricter / takes precedence
        R-->>E: Return held verdict (with UI notification) [mods/sec-default/hooks/register.ts:148]
    else Answer stands
        R-->>E: Return answer
    end
```
Sources:
* [mods/sec-default/hooks/register.ts:111-148]()
* [mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts:22-40]()

---

## Protected Event Categories

As detailed in `mods/sec-default/README.md`, the mod ensures the following event streams bypass the user tier or enforce strict validation:

1. **`classic.*` & Prompts**: Classic hooks, `prompt.section`, `prompt.context`, `prompt.attachment`, `prompt.compose`, `skill.prompt`, and `attribution.text` continue past the user tier (`next.to(e, 'append')`), preventing user plugins from mutating managed instructions or CLAUDE.md content [mods/sec-default/README.md:28-32]().
2. **Session Append & Compaction**: Specific doors in `session.append` (`attachment`, `hook-context`, `compaction`, organization notes) and `session.compact` bypass user-tier tampering [mods/sec-default/README.md:30-31]().
3. **Environment and Variables**: `env.get` and `env.set` restrict user-tier modifications to pinned variables or launcher settings, failing closed if policy is unreadable [mods/sec-default/hooks/register.ts:168-205]().
4. **Plugin Admission**: `plugin.register` checks policy settings to refuse unauthorized third-party user plugins [mods/sec-default/hooks/register.ts:76-99]().

Sources:
* [mods/sec-default/README.md:28-34]()
* [mods/sec-default/hooks/register.ts:76-205]()

---

## Testing & Validation

The mod includes comprehensive test suites under `mods/sec-default/tests/`:
- `mods/sec-default/tests/register.test.ts`: Validates tool registration refusals under MCP allowlists, unreadable policy fail-closed behavior, and tool listing restoration [mods/sec-default/tests/register.test.ts:1-100]().
- `mods/sec-default/tests/held-verdict.test.ts`: Verifies decision ranking, overrides, and notice generation when user plugins attempt to loosen or reword security checks [mods/sec-default/tests/held-verdict.test.ts:1-145]().

Sources:
* [mods/sec-default/tests/register.test.ts:1-231]()
* [mods/sec-default/tests/held-verdict.test.ts:1-145]()

---

# Page: Mod Testing & CI

# Mod Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/mod-tests.yml](.github/workflows/mod-tests.yml)
- [mods/diff/hooks/names/texts/awaits-surface-text.ts](mods/diff/hooks/names/texts/awaits-surface-text.ts)
- [mods/diff/hooks/names/texts/index.ts](mods/diff/hooks/names/texts/index.ts)
- [mods/diff/hooks/open-outcome/index.ts](mods/diff/hooks/open-outcome/index.ts)
- [mods/diff/hooks/open-outcome/open-outcome-of.ts](mods/diff/hooks/open-outcome/open-outcome-of.ts)
- [mods/diff/hooks/open-outcome/open-outcome.ts](mods/diff/hooks/open-outcome/open-outcome.ts)
- [mods/diff/tests/fixtures/beneath/beneath.ts](mods/diff/tests/fixtures/beneath/beneath.ts)
- [mods/diff/tests/fixtures/beneath/index.ts](mods/diff/tests/fixtures/beneath/index.ts)
- [mods/diff/tests/fixtures/beneath/left-unseen.ts](mods/diff/tests/fixtures/beneath/left-unseen.ts)
- [mods/diff/tests/fixtures/git-in.ts](mods/diff/tests/fixtures/git-in.ts)
- [mods/diff/tests/fixtures/inline-pane.ts](mods/diff/tests/fixtures/inline-pane.ts)
- [mods/diff/tests/fixtures/many-file-count.ts](mods/diff/tests/fixtures/many-file-count.ts)
- [mods/diff/tests/fixtures/many-files.ts](mods/diff/tests/fixtures/many-files.ts)
- [mods/diff/tests/fixtures/moved-in.ts](mods/diff/tests/fixtures/moved-in.ts)
- [mods/diff/tests/fixtures/narrow-inline-pane.ts](mods/diff/tests/fixtures/narrow-inline-pane.ts)
- [mods/diff/tests/fixtures/renamed.ts](mods/diff/tests/fixtures/renamed.ts)
- [mods/diff/tests/fixtures/settle-ms.ts](mods/diff/tests/fixtures/settle-ms.ts)
- [mods/diff/tests/fixtures/starts-session.ts](mods/diff/tests/fixtures/starts-session.ts)
- [mods/sec-default/tests/fixtures/composed.ts](mods/sec-default/tests/fixtures/composed.ts)
- [mods/sec-default/tests/fixtures/emptying.ts](mods/sec-default/tests/fixtures/emptying.ts)
- [mods/sec-default/tests/fixtures/heading.ts](mods/sec-default/tests/fixtures/heading.ts)
- [mods/sec-default/tests/fixtures/index.ts](mods/sec-default/tests/fixtures/index.ts)
- [mods/sec-default/tests/fixtures/rewording.ts](mods/sec-default/tests/fixtures/rewording.ts)
- [mods/tsconfig.json](mods/tsconfig.json)

</details>



This wiki page details the testing infrastructure for Claude Code mods, including the testing kit available to mod developers, conventions for test fixtures under `tests/fixtures/`, the `claude plugin test` CLI command, TypeScript type-checking via `mods/tsconfig.json`, and the GitHub Actions workflow defined in `.github/workflows/mod-tests.yml`.

---

## Mod Testing Kit

The `claude-code/testing` kit provides utilities for writing tests for mods. It includes functions for mocking various aspects of the Claude Code engine, allowing tests to simulate interactions and control the environment.

Key components of the testing kit include:

*   **`test` and `describe`**: Standard testing framework primitives for structuring suites and test cases.
*   **`tier`**: A utility for defining execution tiers for tests.
*   **`mock.clock`**: Controls the engine's internal clock for time-sensitive logic (e.g., debouncing, polling). For example, `startsSession` uses `mock.clock(on, { now })` [mods/diff/tests/fixtures/starts-session.ts:13-18]().
*   **`mock.env`**: Mocks environment variables during testing.
*   **`mock.store`**: Mocks the persistent mod store backend.

### Mocking Engine Interactions

Tests intercept and respond to engine events by registering handlers with the `on` function. For instance, time progression and session startup are coordinated using helper functions that register `session.start` and `command.register` hooks [mods/diff/tests/fixtures/starts-session.ts:13-18]().

#### Diagram: Mod Testing Kit & Event Flow

```mermaid
graph TD
    A["test_file.test.ts"] --> B["on(event, handler)"`[mods/diff/tests/fixtures/starts-session.ts:14-15]()]
    B --> C["mock.clock(on, { now })"`[mods/diff/tests/fixtures/starts-session.ts:17]()]
    B --> D["mock.store(on, stored)"]
    B --> E["mock.env(on, vars)"]
    
    C --> F["ModTimeSensitiveLogic"]
    D --> G["ModPersistentStore"]
    E --> H["ModEnvironmentConfig"]

    subgraph "claude-code/testing"
        C
        D
        E
        B
    end
    subgraph "Mod Under Test"
        F
        G
        H
    end
```
Sources:
- [mods/diff/tests/fixtures/starts-session.ts:13-18]()

---

## Fixture Conventions

Mods organize reusable test setups under their respective `tests/fixtures/` directories. These fixtures establish baseline states, command inputs, and mocked external dependencies (such as the beneath store and environment structure defined in `Beneath` [mods/diff/tests/fixtures/beneath/beneath.ts:10-49]()).

*   **Session Starters**: `startsSession(on, now)` initializes `session.start` and `command.register` handlers while returning a `MockClock` instance [mods/diff/tests/fixtures/starts-session.ts:13-18]().
*   **Command Inputs**: Structures like `DIFF` specify `CommandRunInput` payloads with parameters such as arguments, origin, and terminal presentation.
*   **Process Runners**: Helpers stub process execution results based on scripted outputs.

#### Diagram: Fixture Architecture & Types

```mermaid
graph TD
    A["Test Runner"] --> B["startsSession(on, now)"`[mods/diff/tests/fixtures/starts-session.ts:13]()]
    A --> C["BeneathFixtureSetup"`[mods/diff/tests/fixtures/beneath/beneath.ts:10]()]
    A --> D["gitIn(argv, script)"]

    B --> E["session.start & command.register hooks"`[mods/diff/tests/fixtures/starts-session.ts:14-15]()]
    C --> F["$.settings.read & $.env.get"]
    D --> G["ProcessRunResult"]

    subgraph "mods/*/tests/fixtures/"
        B
        C
        D
    end
    subgraph "Claude Code Engine API"
        E
        F
        G
    end
```
Sources:
- [mods/diff/tests/fixtures/starts-session.ts:13-18]()
- [mods/diff/tests/fixtures/beneath/beneath.ts:10-49]()

---

## `claude plugin test` CLI Command

The `claude plugin test` command executes unit and integration tests for individual mods within the Claude Code host environment [.github/workflows/mod-tests.yml:36](). 

During test execution in automated environments, the environment variable `CLAUDE_CODE_ENABLE_FUNCTION_HOOKS` is set to `"1"` to activate function-based hook processing [.github/workflows/mod-tests.yml:39-40]().

#### Diagram: Plugin Test CLI Execution

```mermaid
graph TD
    A["ModCIWorkflow"`[.github/workflows/mod-tests.yml:1]()] --> B["claude plugin test --help"`[.github/workflows/mod-tests.yml:29]()]
    B --> C{Supported?}
    C -- Yes --> D["ForEachModDirectoryInMods"`[.github/workflows/mod-tests.yml:34]()]
    D --> E{Has tests/ directory?}
    E -- Yes --> F["claude plugin test mods/$mod"`[.github/workflows/mod-tests.yml:36]()]
    F --> G["CLAUDE_CODE_ENABLE_FUNCTION_HOOKS=1"`[.github/workflows/mod-tests.yml:40]()]
    
    subgraph ".github/workflows/mod-tests.yml"
        A
        B
        D
        F
        G
    end
```
Sources:
- [.github/workflows/mod-tests.yml:28-40]()

---

## TypeScript Type-checking

All mods share a unified TypeScript configuration defined in `mods/tsconfig.json` [mods/tsconfig.json:1-17](). It establishes strict compilation settings to prevent regressions and verify type contracts against the core engine.

Key options in `mods/tsconfig.json`:
*   `target: "es2023"` and `lib: ["es2023"]` [mods/tsconfig.json:3-4]()
*   `module: "esnext"`, `moduleResolution: "bundler"` [mods/tsconfig.json:6-7]()
*   `strict: true`, `noUncheckedIndexedAccess: true`, `noEmit: true` [mods/tsconfig.json:8-10]()
*   `jsx: "react"`, `jsxFactory: "h"`, `jsxFragmentFactory: "Fragment"` [mods/tsconfig.json:12-14]()
*   `include`: Specifies compilation scopes including `types`, mod declaration files, hooks, and test directories [mods/tsconfig.json:16]()

#### Diagram: Type-checking Pipeline

```mermaid
graph TD
    A["mods/tsconfig.json"`[mods/tsconfig.json:1]()] --> B["tsc -p mods/tsconfig.json"`[.github/workflows/mod-tests.yml:25]()]
    B --> C["types/"`[mods/tsconfig.json:16]()]
    B --> D["*/types/**/*.d.ts"`[mods/tsconfig.json:16]()]
    B --> E["*/hooks/"`[mods/tsconfig.json:16]()]
    B --> F["*/tests/"`[mods/tsconfig.json:16]()]
    
    C --> G["CompilerOutputNoEmit"`[mods/tsconfig.json:10]()]
    D --> G
    E --> G
    F --> G

    subgraph "mods/tsconfig.json"
        A
        C
        D
        E
        F
    end
```
Sources:
- [mods/tsconfig.json:1-17]()
- [.github/workflows/mod-tests.yml:24-25]()

---

## Mod-tests GitHub Workflow

The continuous integration workflow `.github/workflows/mod-tests.yml` automates validation whenever changes affect the `mods/` directory or workflow definition [.github/workflows/mod-tests.yml:1-8]().

### Workflow Steps

1.  **Checkout repository**: Uses `actions/checkout` with credential persistence disabled [.github/workflows/mod-tests.yml:16-20]().
2.  **Install Dependencies**: Installs global `@anthropic-ai/claude-code` and `typescript@5.9.3` [.github/workflows/mod-tests.yml:21-23]().
3.  **Typecheck**: Runs `tsc -p mods/tsconfig.json` across all mods [.github/workflows/mod-tests.yml:24-25]().
4.  **Run Tests**: Iterates through directories under `mods/`, executing `claude plugin test` if a `tests/` subdirectory exists [.github/workflows/mod-tests.yml:27-38]().

#### Diagram: GitHub Actions Workflow Pipeline

```mermaid
graph TD
    A["pull_request"`[.github/workflows/mod-tests.yml:4]()] --> B["Job: test"`[.github/workflows/mod-tests.yml:13]()]
    B --> C["actions/checkout"`[.github/workflows/mod-tests.yml:17]()]
    C --> D["npm install -g @anthropic-ai/claude-code typescript@5.9.3"`[.github/workflows/mod-tests.yml:22]()]
    D --> E["tsc -p mods/tsconfig.json"`[.github/workflows/mod-tests.yml:25]()]
    E --> F["claude plugin test --help check"`[.github/workflows/mod-tests.yml:29]()]
    F --> G["Loop mods/*/"`[.github/workflows/mod-tests.yml:34]()]
    G --> H["claude plugin test mods/$mod"`[.github/workflows/mod-tests.yml:36]()]
    H --> I["Exit Status Propagation"`[.github/workflows/mod-tests.yml:38]()]

    subgraph ".github/workflows/mod-tests.yml"
        A
        B
        C
        D
        E
        F
        G
        H
        I
    end
```
Sources:
- [.github/workflows/mod-tests.yml:1-40]()

---

# Page: Plugins & Marketplace

# Plugins & Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [demo.gif](demo.gif)
- [plugins/README.md](plugins/README.md)

</details>



This page provides a high-level overview of how Claude Code plugins work within this repository, covering the `claude-code-plugins` marketplace manifest, plugin structure and development guidelines, and repository-level slash commands. Plugins extend Claude Code with custom slash commands, specialized agents, hooks, and MCP servers [plugins/README.md:1-7]().

As a PARENT page, this document summarizes plugin discovery, packaging, and internal commands. For detailed technical specifications, refer to the child pages:
- [Plugin Marketplace & Discovery](#5.1)
- [Plugin Structure & Development](#5.2)
- [Repository Slash Commands](#5.3)

Sources: [.claude-plugin/marketplace.json:1-184](), [plugins/README.md:1-7]()

## 5.1. Plugin Marketplace & Discovery

The `claude-code-plugins` marketplace is defined in [.claude-plugin/marketplace.json:1-184]() and provides metadata for official plugins. While plugins are developed externally in `claude-plugins-official`, the marketplace manifest lists entries using `git-subdir` sources pointing to GitHub (`https://github.com/anthropics/claude-plugins-official.git`) [.claude-plugin/marketplace.json:10-184]().

Categories include development tools, productivity helpers, learning outputs, and security guidance [.claude-plugin/marketplace.json:20-184](). Users discover and install plugins via the `/plugin` command within Claude Code [plugins/README.md:25-25]().

```mermaid
graph TB
    marketplace["marketplace.json"]
    plugins["plugins[]"]
    codeReview["code-review"]
    featureDev["feature-dev"]
    hookify["hookify"]
    pluginDev["plugin-dev"]
    ralphLoop["ralph-loop"]
    securityGuidance["security-guidance"]
    
    sourceGit["git-subdir:claude-plugins-official"]
    
    marketplace --> plugins
    plugins --> codeReview
    plugins --> featureDev
    plugins --> hookify
    plugins --> pluginDev
    plugins --> ralphLoop
    plugins --> securityGuidance
    
    codeReview -.->|"source"| sourceGit
    featureDev -.->|"source"| sourceGit
    hookify -.->|"source"| sourceGit
    pluginDev -.->|"source"| sourceGit
    ralphLoop -.->|"source"| sourceGit
    securityGuidance -.->|"source"| sourceGit
```
**Diagram: Marketplace Manifest and Git Subdirectory Sources**

For details on the `marketplace.json` structure, plugin categories, and installation workflows, see [Plugin Marketplace & Discovery](#5.1).

Sources: [.claude-plugin/marketplace.json:1-184](), [plugins/README.md:25-25]()

## 5.2. Plugin Structure & Development

Claude Code plugins follow a standardized layout containing metadata, commands, agents, skills, hooks, and optional MCP server configs [plugins/README.md:29-43](). While this repository houses the marketplace manifest, official plugins now live externally in the `claude-plugins-official` repository [README.md:48-50](), [plugins/README.md:1-3]().

```mermaid
graph TD
    PluginRoot["plugin-dir"] --> Meta[".claude-plugin/plugin.json"]
    PluginRoot --> Cmds["commands/"]
    PluginRoot --> Agents["agents/"]
    PluginRoot --> Skills["skills/"]
    PluginRoot --> Hooks["hooks/"]
    PluginRoot --> Mcp[".mcp.json"]
```
**Diagram: Standard Plugin Layout**

For details on authoring guides, manifest parameters, and plugin source organization, see [Plugin Structure & Development](#5.2).

Sources: [.claude-plugin/marketplace.json:1-184](), [plugins/README.md:29-43]()

## 5.3. Repository Slash Commands

In addition to external plugins, this repository incorporates specific internal workflows under `.claude/commands/` (such as `/dedupe`, `/triage-issue`, and `/commit-push-pr`) along with supporting shell scripts like `gh.sh`, `edit-issue-labels.sh`, and `comment-on-duplicates.sh`. These workflows automate issue management, deduplication, and GitHub PR creation directly within the repository.

```mermaid
graph TD
    UserCommand["UserCommand"] --> DedupCmd["/dedupe"]
    UserCommand --> TriageCmd["/triage-issue"]
    UserCommand --> CommitCmd["/commit-push-pr"]
    
    DedupCmd --> GhScript["gh.sh"]
    TriageCmd --> EditLabels["edit-issue-labels.sh"]
    CommitCmd --> GhScript
```
**Diagram: Repository Slash Commands and Scripts**

For details on repository workflow commands and helper scripts, see [Repository Slash Commands](#5.3).

Sources: [README.md:7](), [.claude-plugin/marketplace.json:1-184]()

---

# Page: Plugin Marketplace & Discovery

# Plugin Marketplace & Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [demo.gif](demo.gif)
- [plugins/README.md](plugins/README.md)

</details>



This document details the plugin marketplace system in Claude Code, covering the `.claude-plugin/marketplace.json` manifest structure, remote `git-subdir` installation sources pointing to the external `claude-plugins-official` repository, plugin categories, and installation workflows via the `/plugin` CLI command.

For plugin internals such as manifest formats, trust dialogs, and loading mechanisms, see [Plugin System (3.6)](3.6). For documentation on specific built-in plugins, see sections [4.2](4.2) through [4.8](4.8).

Sources: [[.claude-plugin/marketplace.json:1-10]](), [[plugins/README.md:1-10]]()

## Overview

Claude Code discovers and distributes extensions through a centralized marketplace definition (`.claude-plugin/marketplace.json`) [ [.claude-plugin/marketplace.json:1-10]](). While plugins were historically stored locally or as direct dependencies, the modern marketplace architecture externalizes official Anthropic plugins to the `claude-plugins-official` repository, referencing them via `git-subdir` fetch protocols [ [.claude-plugin/marketplace.json:10-25]](), [[plugins/README.md:1-5]]().

Sources: [[.claude-plugin/marketplace.json:1-25]](), [[plugins/README.md:1-5]]()

## Marketplace Configuration File

The marketplace registry is defined in `.claude-plugin/marketplace.json`, which specifies collection metadata, owner information, and an array of registered plugin definitions.

### Marketplace Structure

Title: "Marketplace Configuration Schema"
```mermaid
graph TB
    MarketplaceJSON[".claude-plugin/marketplace.json"]
    Schema["$schema reference"]
    Metadata["Marketplace metadata<br/>name, version, description, owner"]
    PluginsArray["plugins[] array"]
    
    MarketplaceJSON --> Schema
    MarketplaceJSON --> Metadata
    MarketplaceJSON --> PluginsArray
    
    PluginDef["Plugin definition"]
    PluginsArray --> PluginDef
    
    Name["name: string"]
    Desc["description: string"]
    Author["author: object"]
    Source["source: object (git-subdir)"]
    Category["category: string"]
    
    PluginDef --> Name
    PluginDef --> Desc
    PluginDef --> Author
    PluginDef --> Source
    PluginDef --> Category
```

Sources: [[.claude-plugin/marketplace.json:1-21]]()

The marketplace file contains:
*   **`$schema`**: References `https://json.schemastore.org/claude-code-marketplace.json` [ [.claude-plugin/marketplace.json:2-2]]().
*   **`name`**: Marketplace collection identifier (`claude-code-plugins`) [ [.claude-plugin/marketplace.json:3-3]]().
*   **`version`**: Semantic versioning string (`1.0.0`) [ [.claude-plugin/marketplace.json:4-4]]().
*   **`description`**: Human-readable overview indicating installation from `claude-plugins-official` [ [.claude-plugin/marketplace.json:5-5]]().
*   **`owner`**: Organization metadata containing `name` and `email` [ [.claude-plugin/marketplace.json:6-9]]().
*   **`plugins`**: Array of registered plugin objects [ [.claude-plugin/marketplace.json:10-193]]().

Sources: [[.claude-plugin/marketplace.json:1-10]]()

## Git-Subdir Installation Sources

Official plugins are no longer bundled locally within the main Claude Code repository; instead, they are hosted in the `anthropics/claude-plugins-official` GitHub repository and referenced using `git-subdir` source configurations [ [.claude-plugin/marketplace.json:10-20]](), [[plugins/README.md:1-5]]().

### Source Resolution and Structure

Title: "Git Subdir Source Resolution"
```mermaid
graph LR
    Marketplace["marketplace.json plugins[]"] --> SourceObj["source: object"]
    
    SourceObj --> Protocol["source: git-subdir"]
    SourceObj --> GitUrl["url: https://github.com/anthropics/claude-plugins-official.git"]
    SourceObj --> SubPath["path: plugins/plugin-name"]
    SourceObj --> GitRef["ref: main"]
    
    Protocol --> GitClone["Git Clone Remote Repository"]
    GitUrl --> GitClone
    GitRef --> GitClone
    SubPath --> ExtractDir["Extract Subdirectory"]
    GitClone --> ExtractDir
```

Sources: [[.claude-plugin/marketplace.json:10-21]](), [[plugins/README.md:1-5]]()

Each plugin entry defines a `source` block containing:
*   `source`: Set to `"git-subdir"` [ [.claude-plugin/marketplace.json:15-15]]().
*   `url`: Points to `https://github.com/anthropics/claude-plugins-official.git` [ [.claude-plugin/marketplace.json:16-16]]().
*   `path`: The relative path inside the remote repository (e.g., `plugins/code-review`) [ [.claude-plugin/marketplace.json:17-17]]().
*   `ref`: The git reference/branch, typically `"main"` [ [.claude-plugin/marketplace.json:18-18]]().

Sources: [[.claude-plugin/marketplace.json:10-21]]()

## Installation via `/plugin`

Users interact with the plugin marketplace inside an active Claude Code session using the `/plugin` slash command [ [plugins/README.md:20-26]](). 

The interactive `/plugin` command handles:
1.  **Discovery**: Fetches and parses `.claude-plugin/marketplace.json` or custom marketplace catalogs.
2.  **Resolution**: Resolves `git-subdir` sources from `claude-plugins-official`, cloning the target subdirectory into local configuration stores.
3.  **Trust Validation**: Prompts the user with an interactive trust dialog before activating hooks, commands, or agents.

Sources: [[plugins/README.md:20-26]]()

## Plugin Categories & Inventory

The marketplace organizes official plugins into four primary categories: `development`, `productivity`, `learning`, and `security` [ [.claude-plugin/marketplace.json:1-193]]().

### Category Breakdown

| Category      | Purpose                                       | Key Plugin Entries                             |
| ------------- | --------------------------------------------- | ------------------------------------------------|
| `development` | Build, test, architecture, and UI workflows   | `agent-sdk-dev`, `feature-dev`, `frontend-design`, `plugin-dev`, `ralph-loop` |
| `productivity`| Automation, code review, and git workflows     | `code-review`, `commit-commands`, `hookify`, `pr-review-toolkit` |
| `learning`    | Educational insights and interactive styles   | `explanatory-output-style`, `learning-output-style` |
| `security`    | Vulnerability checks and security guidance    | `security-guidance`                             |

Sources: [[.claude-plugin/marketplace.json:1-193]]()

### Bundled Inventory Structure

Title: "Marketplace Plugin Inventory Hierarchy"
```mermaid
graph TB
    Marketplace["marketplace.json"]
    
    Dev["category: development"]
    Prod["category: productivity"]
    Learn["category: learning"]
    Sec["category: security"]
    
    Marketplace --> Dev
    Marketplace --> Prod
    Marketplace --> Learn
    Marketplace --> Sec
    
    Dev --> AgentSdk["agent-sdk-dev"]
    Dev --> FeatureDev["feature-dev"]
    Dev --> FrontendDesign["frontend-design"]
    Dev --> PluginDev["plugin-dev"]
    Dev --> RalphLoop["ralph-loop"]
    
    Prod --> CodeReview["code-review"]
    Prod --> CommitCmds["commit-commands"]
    Prod --> Hookify["hookify"]
    Prod --> PrReview["pr-review-toolkit"]
    
    Learn --> Explanatory["explanatory-output-style"]
    Learn --> Learning["learning-output-style"]
    
    Sec --> SecGuidance["security-guidance"]
```

Sources: [[.claude-plugin/marketplace.json:1-193]]()

## Natural Language to Code Entity Mapping: Feature Development Plugin

To illustrate how user requests connect to marketplace-discovered plugins, the `feature-dev` plugin workflow bridges natural language intent to execution code entities.

Title: "Feature Development Plugin Execution Bridge"
```mermaid
graph LR
    UserPrompt["Natural Language Prompt<br/>'Build a new caching layer for the database'"]
    Agent["ClaudeCodeAgent"]
    
    subgraph "Code Entity Space"
        MarketplaceEntry[".claude-plugin/marketplace.json<br/>plugins[feature-dev]"]
        GitSubdirSource["git-subdir: plugins/feature-dev"]
        PluginManifest["plugins/feature-dev/.claude-plugin/plugin.json"]
        SpecializedAgents["plugins/feature-dev/agents/<br/>architecture-designer, quality-reviewer"]
    end
    
    UserPrompt --> Agent
    Agent -- "Queries marketplace" --> MarketplaceEntry
    MarketplaceEntry -- "Resolves source" --> GitSubdirSource
    GitSubdirSource -- "Fetches files" --> PluginManifest
    PluginManifest -- "Spawns subagents" --> SpecializedAgents
```

Sources: [[.claude-plugin/marketplace.json:68-81]](), [[plugins/README.md:29-43]]()

---

# Page: Plugin Structure & Development

# Plugin Structure & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [demo.gif](demo.gif)
- [mods/README.md](mods/README.md)
- [mods/telemetry/tests/fixtures/first-party-session.ts](mods/telemetry/tests/fixtures/first-party-session.ts)
- [mods/telemetry/tests/fixtures/index.ts](mods/telemetry/tests/fixtures/index.ts)
- [mods/telemetry/tests/register.test.ts](mods/telemetry/tests/register.test.ts)
- [mods/types/claude-code.d.ts](mods/types/claude-code.d.ts)
- [plugins/README.md](plugins/README.md)

</details>



## Purpose and Scope

This section details the standard architecture, layout, and authoring guidelines for Claude Code plugins. Plugins extend Claude Code with custom slash commands, specialized autonomous agents, reusable agent skills, reactive event hooks, and external Model Context Protocol (MCP) servers [plugins/README.md:5-8](). 

While the `claude-code-plugins` marketplace manifest (`.claude-plugin/marketplace.json`) indexes these plugins locally, official plugin development takes place in the external `claude-plugins-official` repository [README.md:48-50, plugins/README.md:1-3]().

Sources: [README.md:48-50](), [plugins/README.md:1-8]()

---

## Where Plugins Live: Marketplace & Official Repository

Claude Code separates plugin indexing from its primary runtime repository. Anthropic's official plugins are maintained and authored in the [claude-plugins-official](https://github.com/anthropics/claude-plugins-official) repository [README.md:50](). 

The local marketplace manifest (`.claude-plugin/marketplace.json`) maps these official plugins via git-subdir references pointing directly to `claude-plugins-official`, specifying their category, source URL, path, and version pin [.claude-plugin/marketplace.json:10-21]().

```json
{
  "name": "agent-sdk-dev",
  "description": "Development kit for working with the Claude Agent SDK",
  "source": {
    "source": "git-subdir",
    "url": "https://github.com/anthropics/claude-plugins-official.git",
    "path": "plugins/agent-sdk-dev",
    "ref": "main"
  },
  "category": "development"
}
```

Sources: [README.md:48-50](), [.claude-plugin/marketplace.json:10-21]()

---

## Standard Plugin Layout

Every compliant Claude Code plugin adheres to a standardized directory structure that enables auto-discovery of manifests, commands, agents, skills, hooks, and MCP configurations [plugins/README.md:29-43]().

```
plugin-name/
├── .claude-plugin/
│   └── plugin.json          # Plugin metadata manifest
├── commands/                # Slash commands (optional)
├── agents/                  # Specialized agents (optional)
├── skills/                  # Agent Skills packages (optional)
├── hooks/                   # Event handlers and hooks modules (optional)
├── .mcp.json                # External MCP tool configuration (optional)
└── README.md                # Plugin documentation
```

### Component Breakdown
- **`.claude-plugin/plugin.json`**: Mandatory configuration file defining plugin name, description, author, version, and custom subpath overrides.
- **`commands/`**: Markdown-based slash commands available to users when the plugin is active.
- **`agents/`**: Specialized autonomous agent definitions specifying system prompts, models, and tool constraints.
- **`skills/`**: Reusable skill packages structured with `SKILL.md` files for progressive context disclosure.
- **`hooks/`**: Event-driven automation scripts or TypeScript hooks modules registering callbacks against engine lifecycle events.
- **`.mcp.json`**: Declarative external tool configuration supporting `stdio`, `sse`, `http`, and `ws` protocols.

Sources: [plugins/README.md:29-43]()

---

## Authoring Guidance & TypeScript Contract

Plugins featuring programmatic hooks or custom nouns use TypeScript declarations (`claude-code.d.ts`) to ensure strict typing against the engine interface [mods/types/claude-code.d.ts:1-14](). 

### Register Signature
Hooks modules export a `register` function matching the `Register` type definition:

```ts
import type { Register, On, EngineInterface } from 'claude-code'

export const register: Register = (on, options) => {
  // Event registrations
  on('session.start', ($, e) => {
    return { cwd: e.cwd }
  })
}
```

Plugins that introduce a new noun to the engine `$` interface declare their types within their own type contracts, ensuring implementation parity with engine expectations [mods/types/claude-code.d.ts:83-92]().

Sources: [mods/types/claude-code.d.ts:1-92]()

---

## Data Flow and Code Entity Mapping

### Natural Language Space to Code Entity Space

The following diagram bridges natural language authoring intentions to concrete physical code entities and directory structures within a plugin package.

```mermaid
graph LR
  IntentCommand["IntentAddSlashCommand"] --> CmdDir["commands/my-command.md"]
  IntentAgent["IntentBuildSpecializedAgent"] --> AgentDir["agents/my-agent.md"]
  IntentHook["IntentInterceptLifecycleEvent"] --> HookDir["hooks/hooks.json"]
  IntentMCP["IntentEmbedExternalToolServer"] --> McpConfig[".mcp.json"]

  CmdDir --- Manifest[".claude-plugin/plugin.json"]
  AgentDir --- Manifest
  HookDir --- Manifest
  McpConfig --- Manifest
```

Sources: [plugins/README.md:29-43]()

---

### Plugin Discovery & Loading Sequence

The sequence below illustrates how the Claude Code engine discovers, validates, and loads a plugin from the marketplace configuration into the runtime session.

```mermaid
sequenceDiagram
    participant Engine as "ClaudeEngine"
    participant Marketplace as ".claude-plugin/marketplace.json"
    participant RemoteRepo as "claude-plugins-official"
    participant PluginDir as "LocalPluginDirectory"

    Engine->>Marketplace: Read marketplace manifest
    Marketplace-->>Engine: Return git-subdir source URL & path
    Engine->>RemoteRepo: Fetch/clone plugin subdirectory
    RemoteRepo-->>PluginDir: Materialize plugin files
    Engine->>PluginDir: Locate .claude-plugin/plugin.json
    PluginDir-->>Engine: Valid manifest loaded
    Engine->>PluginDir: Load commands/, agents/, hooks/, .mcp.json
    Engine-->>Engine: Register plugin hooks and tools into session state
```

Sources: [.claude-plugin/marketplace.json:10-21](), [plugins/README.md:29-43]()

---

# Page: Repository Slash Commands

# Repository Slash Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/commit-push-pr.md](.claude/commands/commit-push-pr.md)
- [.claude/commands/dedupe.md](.claude/commands/dedupe.md)
- [.claude/commands/triage-issue.md](.claude/commands/triage-issue.md)
- [scripts/comment-on-duplicates.sh](scripts/comment-on-duplicates.sh)
- [scripts/edit-issue-labels.sh](scripts/edit-issue-labels.sh)
- [scripts/gh.sh](scripts/gh.sh)

</details>



This page documents the repository-specific workflows and slash commands located in `.claude/commands/` (`/dedupe`, `/triage-issue`, `/commit-push-pr`) and their supporting automation scripts housed in `scripts/` (`gh.sh`, `edit-issue-labels.sh`, `comment-on-duplicates.sh`). These workflows govern internal issue triage, duplicate detection, and pull request creation using secure, restricted wrappers around the GitHub CLI (`gh`).

---

## 1. Slash Command Architecture & Overview

Repository slash commands are defined as Markdown files within the `.claude/commands/` directory. Each file declares allowed tools in its frontmatter and provides a natural language prompt that instructs agentic execution loops on how to interact with repository infrastructure.

| Command File | Description | Allowed Tools / Scripts |
| :--- | :--- | :--- |
| `[.claude/commands/dedupe.md](.claude/commands/dedupe.md:1-28)` | Finds up to 3 likely duplicate issues using parallel agents | `Bash(./scripts/gh.sh:*)`, `Bash(./scripts/comment-on-duplicates.sh:*)` |
| `[.claude/commands/triage-issue.md](.claude/commands/triage-issue.md:1-75)` | Analyzes issue body/comments and applies category/lifecycle labels | `Bash(./scripts/gh.sh:*)`, `Bash(./scripts/edit-issue-labels.sh:*)` |
| `[.claude/commands/commit-push-pr.md](.claude/commands/commit-push-pr.md:1-20)` | Creates a branch, commits changes, pushes, and opens a PR | Git commands (`checkout --branch`, `add`, `status`, `push`, `commit`), `gh pr create` |

Sources: `[.claude/commands/dedupe.md](.claude/commands/dedupe.md:1-28)`, `[.claude/commands/triage-issue.md](.claude/commands/triage-issue.md:1-75)`, `[.claude/commands/commit-push-pr.md](.claude/commands/commit-push-pr.md:1-20)`

---

## 2. Issue Triage Workflow (`/triage-issue`)

The `/triage-issue` command automates GitHub issue classification. It evaluates whether an issue pertains to Claude Code, assigns category labels (`bug`, `enhancement`, `question`, `invalid`, `duplicate`), and manages lifecycle labels (`needs-repro`, `needs-info`).

### Execution Flow & Data Boundaries

Diagram: Issue Triage Bridge (Natural Language Space to Code Entity Space)
```mermaid
graph TD
    A["UserPrompt:/triage-issue"] --> B["AgentContext:.claude/commands/triage-issue.md"]
    B --> C["SecurityWrapper:scripts/gh.sh"]
    C --> D["GitHubCLI:gh_label_list"]
    C --> E["GitHubCLI:gh_issue_view"]
    B --> F["Script:scripts/edit-issue-labels.sh"]
    F --> G["Validation:gh_label_list_500"]
    G --> H["Execution:gh_issue_edit"]

    subgraph "NaturalLanguageSpace"
      A
      B
    end

    subgraph "CodeEntitySpace"
      C
      D
      E
      F
      G
      H
    end
```
Sources: `[.claude/commands/triage-issue.md](.claude/commands/triage-issue.md:1-75)`, `[scripts/gh.sh](scripts/gh.sh:1-97)`, `[scripts/edit-issue-labels.sh](scripts/edit-issue-labels.sh:1-85)`

### Label Management Implementation
`[scripts/edit-issue-labels.sh]()` reads the issue number dynamically from `GITHUB_EVENT_PATH` (falling back to inputs), fetches valid repository labels using `gh label list`, filters requested additions/removals against actual repository metadata, and calls `gh issue edit`.

```bash
# Read issue number from event payload
ISSUE=$(jq -r '.issue.number // .inputs.issue_number // empty' "${GITHUB_EVENT_PATH:?}")
VALID_LABELS=$(gh label list --limit 500 --json name --jq '.[].name')
```
Sources: `[scripts/edit-issue-labels.sh](scripts/edit-issue-labels.sh:11-45)`

---

## 3. Deduplication Workflow (`/dedupe`)

The `/dedupe` command coordinates multiple parallel subagents to search for redundant issues and comment on potential duplicates.

```mermaid
graph TD
    A["Prompt:/dedupe"] --> B["Subagent1:CheckClosedOrExistent"]
    A --> C["Subagent2:SummarizeIssue"]
    C --> D["ParallelSubagents3-7:SearchGitHubDuplicates"]
    D --> E["Subagent8:FilterFalsePositives"]
    E --> F["ScriptExecution:comment-on-duplicates.sh"]

    subgraph "NaturalLanguageSpace"
      A
    end

    subgraph "CodeEntitySpace"
      B
      C
      D
      E
      F
    end
```
Sources: `[.claude/commands/dedupe.md](.claude/commands/dedupe.md:1-28)`, `[scripts/comment-on-duplicates.sh](scripts/comment-on-duplicates.sh:1-96)`

### Duplicate Comment Script (`comment-on-duplicates.sh`)
`[scripts/comment-on-duplicates.sh]()` enforces strict validation rules:
- Accepts between 1 and 3 potential duplicate issue numbers via `--potential-duplicates` [scripts/comment-on-duplicates.sh:41-49]().
- Verifies that both the base issue and all potential duplicate issues exist in `anthropics/claude-code` using `gh issue view` [scripts/comment-on-duplicates.sh:58-70]().
- Posts a standardized markdown notification template informing users about automated closure procedures [scripts/comment-on-duplicates.sh:72-95]().

Sources: `[scripts/comment-on-duplicates.sh](scripts/comment-on-duplicates.sh:1-96)`

---

## 4. Security Wrapper: `gh.sh`

To prevent agents from executing arbitrary or destructive `gh` commands, all scripts and slash commands route GitHub interactions through `[scripts/gh.sh]()`.

### Allowed Subcommands and Flags
`[scripts/gh.sh]()` explicitly restricts invocation to a white-listed set of subcommands and flags:

```bash
case "$CMD" in
  "issue view"|"issue list"|"search issues"|"label list")
    ;;
  *)
    echo "Error: only 'issue view', 'issue list', 'search issues', 'label list' are allowed" >&2
    exit 1
    ;;
esac
```
Sources: `[scripts/gh.sh](scripts/gh.sh:29-36)`

### Flag Whitelisting & Query Sanitization
The wrapper validates every supplied argument against `ALLOWED_FLAGS` (`--comments`, `--state`, `--limit`, `--label`) [scripts/gh.sh:23-24](). Furthermore, for `search issues`, it strips out any user-injected repository/organization modifiers to prevent query scope escalation:
```bash
QUERY_LOWER=$(echo "$QUERY" | tr '[:upper:]' '[:lower:]')
if [[ "$QUERY_LOWER" == *"repo:"* || "$QUERY_LOWER" == *"org:"* || "$QUERY_LOWER" == *"user:"* ]]; then
  echo "Error: search query must not contain repo:, org:, or user: qualifiers" >&2
  exit 1
fi
```
Sources: `[scripts/gh.sh](scripts/gh.sh:76-82)`

---

## 5. Git & PR Workflow (`/commit-push-pr`)

The `[.claude/commands/commit-push-pr.md]()` command handles code contribution handoffs. It reads uncommitted git diff states and executes a bundled set of git and GitHub CLI operations in a single atomic response message.

1. Checks current branch and creates a new working branch if on `main`.
2. Stages changes and generates a single commit (`git commit`).
3. Pushes the branch to `origin` (`git push`).
4. Invokes `gh pr create` to open a pull request.

Sources: `[.claude/commands/commit-push-pr.md](.claude/commands/commit-push-pr.md:1-20)`

---

# Page: GitHub Automation

# GitHub Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/claude-dedupe-issues.yml](.github/workflows/claude-dedupe-issues.yml)
- [.github/workflows/claude-issue-triage.yml](.github/workflows/claude-issue-triage.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)

</details>



This document provides a high-level overview of the suite of GitHub Actions workflows employed by Claude Code to automate issue and pull request management. These workflows leverage Claude as an AI engine to triage issues, identify duplicates, manage their lifecycle, respond to direct mentions, coordinate cross-repository notifications, and collect analytics. Each capability is implemented as a distinct workflow or script, working in concert to maintain repository health and reduce human manual effort.

For deeper technical details, refer to the child pages:
- **[AI-Powered Issue Triage](#6.1)** — Implements the `claude-issue-triage.yml` workflow which uses Claude for automatic label classification, responding to the `/triage-issue` command, and integrates with a security-hardened `gh.sh` wrapper. For details, see [AI-Powered Issue Triage](#6.1).
- **[Issue Deduplication System](#6.2)** — Covers the `claude-dedupe-issues.yml` workflow, the `/dedupe` slash command performing parallel searches for duplicate issues, the `auto-close-duplicates.ts` script that waits 3 days before closing duplicates automatically, and a backfill workflow for legacy issues. For details, see [Issue Deduplication System](#6.2).
- **[Issue Lifecycle Management](#6.3)** — Details scheduled workflows (`sweep.yml`, `remove-autoclose-label`, `lock-closed-issues`, `lifecycle comments`) that mark issues stale, close expired ones, and provide lifecycle comment notifications. The single source of truth for label timeouts resides in `issue-lifecycle.ts`. For details, see [Issue Lifecycle Management](#6.3).
- **[@Claude Mentions Workflow](#6.4)** — Describes the general-purpose `claude.yml` workflow triggered by `@claude` mentions in comments across issues and PRs. For details, see [@Claude Mentions Workflow](#6.4).
- **[Event Logging, Analytics & Cross-Repo Dispatch](#6.5)** — Explains integration with Statsig for event logging and how dispatch workflows send `repository_dispatch` events to external repositories. For details, see [Event Logging, Analytics & Cross-Repo Dispatch](#6.5).
- **[Workflow Hardening & Egress Firewall](#6.6)** — Details static checks on GitHub Actions workflows via `check_workflow_hardening.py`, workflow hardening pipelines, `.github/egress-firewall.yaml` allowlists, and repository contributor rules in `CLAUDE.md`. For details, see [Workflow Hardening & Egress Firewall](#6.6).

---

## System Overview: Components and Event Flows

The GitHub automation system is composed of multiple workflows triggered by GitHub events or scheduled timers [.github/workflows/claude-issue-triage.yml:1-7](). Interaction with Claude is encapsulated in the `anthropics/claude-code-action@v1` GitHub Action [.github/workflows/claude-issue-triage.yml:30-30](), which manages sending prompts and scripts to the Claude API. Additionally, custom TypeScript scripts run on Bun provide logic-intensive tasks for issue lifecycle transitions [scripts/auto-close-duplicates.ts:1-25]().

The following diagram illustrates the event source to workflow execution flow:

Title: "GitHub Automation Event and Logic Flow"
```mermaid
graph TB
    issues_opened["issues.opened"]
    issue_comment_created["issue_comment.created"]
    schedule_cron["schedule.cron"]
    manual_dispatch["workflow_dispatch"]
    
    triage_yml[".github/workflows/claude-issue-triage.yml"]
    dedupe_yml[".github/workflows/claude-dedupe-issues.yml"]
    claude_yml[".github/workflows/claude.yml"]
    autoclose_yml[".github/workflows/auto-close-duplicates.yml"]
    backfill_yml[".github/workflows/backfill-duplicate-comments.yml"]
    log_events_yml[".github/workflows/log-issue-events.yml"]
    sweep_yml[".github/workflows/sweep.yml"]
    
    claude_action["anthropics/claude-code-action@v1"]
    auto_close_script["scripts/auto-close-duplicates.ts"]
    backfill_script["scripts/backfill-duplicate-comments.ts"]
    sweep_script["scripts/sweep.ts"]
    
    anthropic_api["Anthropic API (Claude)"]
    statsig_api["Statsig API"]
    
    issues_opened --> triage_yml
    issues_opened --> dedupe_yml
    issues_opened --> log_events_yml
    issue_comment_created --> triage_yml
    issue_comment_created --> claude_yml
    schedule_cron --> autoclose_yml
    schedule_cron --> sweep_yml
    manual_dispatch --> dedupe_yml
    manual_dispatch --> backfill_yml
    
    triage_yml --> claude_action
    dedupe_yml --> claude_action
    claude_yml --> claude_action
    
    autoclose_yml --> auto_close_script
    backfill_yml --> backfill_script
    sweep_yml --> sweep_script
    
    claude_action --> anthropic_api
    dedupe_yml --> statsig_api
    autoclose_yml --> statsig_api
    log_events_yml --> statsig_api
```

**Sources:**   
- [.github/workflows/claude-issue-triage.yml:1-47]()  
- [.github/workflows/claude-dedupe-issues.yml:1-44]()  
- [.github/workflows/auto-close-duplicates.yml:1-31]()  
- [scripts/auto-close-duplicates.ts:1-25]()  
- [.github/workflows/claude.yml:1-43]()  
- [scripts/backfill-duplicate-comments.ts:1-213]()  
- [.github/workflows/log-issue-events.yml:1-40]()
- [.github/workflows/sweep.yml:1-31]()
- [scripts/sweep.ts:1-168]()

---

## Workflow Trigger Matrix and Concurrency

Workflows are activated by repository hooks, schedules, or manual dispatches. Concurrency rules prevent race conditions on shared issue states:

| Workflow                       | Trigger Event(s)                         | Scheduled  | Manual Dispatch | Concurrency Handling             |
|-------------------------------|---------------------------------------|------------|-----------------|---------------------------------|
| `claude-issue-triage.yml`      | Issue opened, issue comment created   | No         | No              | One concurrent job per issue # [.github/workflows/claude-issue-triage.yml:15-17]() |
| `claude-dedupe-issues.yml`     | Issue opened                         | No         | Yes             | Default                         |
| `auto-close-duplicates.yml`    | -                                   | Daily 09:00 [.github/workflows/auto-close-duplicates.yml:5-5]() | Yes             | Default                         |
| `claude.yml` (@claude mentions) | Issue/PR comment mention             | No         | No              | Default                         |
| `log-issue-events.yml`         | Issue opened or closed               | No         | No              | Default                         |
| `sweep.yml`                    | -                                   | 10:00/22:00 [.github/workflows/sweep.yml:5-5]() | Yes             | `daily-issue-sweep` group [.github/workflows/sweep.yml:12-12]() |
| `backfill-duplicate-comments.yml` | -                                   | No         | Yes             | Default                         |

**Sources:**   
- [.github/workflows/claude-issue-triage.yml:2-17]()  
- [.github/workflows/claude-dedupe-issues.yml:3-11]()  
- [.github/workflows/auto-close-duplicates.yml:3-6]()  
- [.github/workflows/claude.yml:3-20]()  
- [.github/workflows/log-issue-events.yml:3-5]()
- [.github/workflows/sweep.yml:3-12]()
- [.github/workflows/backfill-duplicate-comments.yml:3-29]()

---

## Execution Model and Safeguards

AI-driven workflows interface with Claude Code via `anthropics/claude-code-action@v1` [.github/workflows/claude-issue-triage.yml:30-30](), authenticated securely through Workload Identity Federation OIDC tokens [.github/workflows/claude-issue-triage.yml:39-45](). 

To ensure safety and restrict Claude's privileges when modifying repository assets, script execution is strictly bounded using the `CLAUDE_CODE_SCRIPT_CAPS` environment variable and security wrappers like `scripts/gh.sh` [.github/workflows/claude-issue-triage.yml:34-34](). For details on individual triage operations, see [AI-Powered Issue Triage](#6.1).

**Sources:**   
- [.github/workflows/claude-issue-triage.yml:28-47]()  
- [.github/workflows/claude-dedupe-issues.yml:27-43]()  
- [scripts/gh.sh:1-96]()

---

# Summary Diagram: Natural Language Concepts to Code Entities

Title: "Mapping High-Level Automation to Implementation"
```mermaid
graph LR
    NL_Triage["Issue Triage"]
    NL_Dedup["Duplicate Detection"]
    NL_Lifecycle["Lifecycle Management"]
    NL_Mentions["@claude Mentions"]
    NL_Analytics["Analytics"]
    NL_Security["Security & Control"]

    WF_Triage[".github/workflows/claude-issue-triage.yml"]
    WF_Dedupe[".github/workflows/claude-dedupe-issues.yml"]
    WF_AutoClose[".github/workflows/auto-close-duplicates.yml"]
    WF_Backfill[".github/workflows/backfill-duplicate-comments.yml"]
    WF_Mentions[".github/workflows/claude.yml"]
    WF_Log[".github/workflows/log-issue-events.yml"]
    WF_Sweep[".github/workflows/sweep.yml"]

    SCRIPT_GhSh["scripts/gh.sh"]
    SCRIPT_EditLabels["scripts/edit-issue-labels.sh"]
    SCRIPT_CommentOnDups["scripts/comment-on-duplicates.sh"]
    SCRIPT_AutoClose["scripts/auto-close-duplicates.ts"]
    SCRIPT_Backfill["scripts/backfill-duplicate-comments.ts"]
    SCRIPT_Sweep["scripts/sweep.ts"]
    SCRIPT_Config["scripts/issue-lifecycle.ts"]
    
    CMD_Triage["/triage-issue"]
    CMD_Dedupe["/dedupe"]

    ACTION_ClaudeCode["anthropics/claude-code-action@v1"]

    NL_Triage --> WF_Triage
    WF_Triage --> ACTION_ClaudeCode
    ACTION_ClaudeCode --> CMD_Triage
    CMD_Triage --> SCRIPT_GhSh
    CMD_Triage --> SCRIPT_EditLabels

    NL_Dedup --> WF_Dedupe
    WF_Dedupe --> ACTION_ClaudeCode
    ACTION_ClaudeCode --> CMD_Dedupe
    CMD_Dedupe --> SCRIPT_GhSh
    CMD_Dedupe --> SCRIPT_CommentOnDups
    NL_Dedup --> WF_AutoClose
    WF_AutoClose --> SCRIPT_AutoClose
    NL_Dedup --> WF_Backfill
    WF_Backfill --> SCRIPT_Backfill

    NL_Lifecycle --> WF_Sweep
    WF_Sweep --> SCRIPT_Sweep
    SCRIPT_Sweep --> SCRIPT_Config

    NL_Mentions --> WF_Mentions
    WF_Mentions --> ACTION_ClaudeCode

    NL_Analytics --> WF_Log
    NL_Analytics --> WF_Dedupe
    NL_Analytics --> WF_AutoClose

    NL_Security --> SCRIPT_GhSh
    NL_Security --> ACTION_ClaudeCode
    ACTION_ClaudeCode --> SCRIPT_GhSh
    ACTION_ClaudeCode --> SCRIPT_EditLabels
    ACTION_ClaudeCode --> SCRIPT_CommentOnDups
```

**Sources:** 
- [.github/workflows/claude-issue-triage.yml:34-34]()
- [.github/workflows/claude-dedupe-issues.yml:31-31]()
- [.claude/commands/triage-issue.md:1-2]()
- [.claude/commands/dedupe.md:1-2]()
- [scripts/gh.sh:1-96]()
- [scripts/edit-issue-labels.sh:1-30]()
- [scripts/comment-on-duplicates.sh:1-94]()
- [scripts/auto-close-duplicates.ts:1-277]()
- [scripts/backfill-duplicate-comments.ts:1-213]()
- [scripts/sweep.ts:1-168]()
- [scripts/issue-lifecycle.ts:1-38]()

---

# Page: AI-Powered Issue Triage

# AI-Powered Issue Triage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/commit-push-pr.md](.claude/commands/commit-push-pr.md)
- [.claude/commands/dedupe.md](.claude/commands/dedupe.md)
- [.claude/commands/triage-issue.md](.claude/commands/triage-issue.md)
- [.github/workflows/claude-dedupe-issues.yml](.github/workflows/claude-dedupe-issues.yml)
- [.github/workflows/claude-issue-triage.yml](.github/workflows/claude-issue-triage.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [scripts/comment-on-duplicates.sh](scripts/comment-on-duplicates.sh)
- [scripts/edit-issue-labels.sh](scripts/edit-issue-labels.sh)
- [scripts/gh.sh](scripts/gh.sh)

</details>



The AI-powered issue triage system automatically analyzes GitHub issues and applies appropriate labels using Claude Opus as a classification engine (`claude-opus-4-6`). When an issue is opened or receives a new comment, the system reads the issue content, evaluates it against available repository labels, and applies relevant category and lifecycle labels. This triage functionality runs autonomously without posting comments, ensuring minimal disruption on issues.

This page provides full technical detail on the implementation, data flow, key scripts, and security architecture of the triage subsystem.

---

## Purpose and Scope

This document provides a detailed technical overview of the AI-powered issue triage implementation, including:

- GitHub Actions workflow triggering, concurrency controls, and OIDC Workload Identity Federation in `[.github/workflows/claude-issue-triage.yml:1-54]()`.
- Security wrapper script `scripts/gh.sh` that restricts GitHub CLI operations accessible to triage commands in `[scripts/gh.sh:1-96]()`.
- Claude-powered triage command specification and label classification logic at `[.claude/commands/triage-issue.md:1-74]()`.
- Lifecycle label determination (`needs-info`, `needs-repro`) for bug report management in `[.claude/commands/triage-issue.md:43-51]()`.
- Applying validated label changes atomically via `[scripts/edit-issue-labels.sh:1-84]()`.

Sources: `[.github/workflows/claude-issue-triage.yml:1-54]()`, `[.claude/commands/triage-issue.md:1-74]()`, `[scripts/gh.sh:1-96]`, `[scripts/edit-issue-labels.sh:1-84]()`

---

## Workflow Orchestration & OIDC Federation

The triage process is initiated by the GitHub Actions workflow defined in `[.github/workflows/claude-issue-triage.yml:1-54]()`. It runs on a specialized firewall-restricted runner and relies on Workload Identity Federation for secure, keyless authentication to the Anthropic API.

### Workflow Trigger and Environment Configuration

- **Triggers**: Configured for `issues` (`opened`) and `issue_comment` (`created`) events `[.github/workflows/claude-issue-triage.yml:2-7]()`.
- **Runner**: Executes on `ubuntu-24.04-firewall` with network egress filtering `[.github/workflows/claude-issue-triage.yml:12]()`.
- **Concurrency**: Scoped per issue number (`issue-triage-${{ github.event.issue.number }}`) with `cancel-in-progress: true` to prevent race conditions `[.github/workflows/claude-issue-triage.yml:17-19]()`.
- **Permissions**: Requires `contents: read`, `issues: write`, and `id-token: write` `[.github/workflows/claude-issue-triage.yml:20-24]()`.

### OIDC Authentication

The `id-token: write` permission mints a short-lived GitHub OIDC token. This token is exchanged via `anthropics/claude-code-action@v1` using repository variables (`ANTHROPIC_FEDERATION_RULE_ID`, `ANTHROPIC_ORGANIZATION_ID`, `ANTHROPIC_SERVICE_ACCOUNT_ID`, `ANTHROPIC_WORKSPACE_ID`) to obtain an Anthropic API access token without storing static secrets `[.github/workflows/claude-issue-triage.yml:23-47]()`.

### Diagram: Natural Language Space to Code Entity Space - Triage Execution Pipeline

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserOpensIssue[""User Opens GitHub Issue or Comments""]
        TriggerEvent[""Issue Triage Event Triggered""]
    end

    subgraph "CodeEntitySpace"
        Workflow[".github/workflows/claude-issue-triage.yml"]
        Action["anthropics/claude-code-action@v1"]
        OIDC["Workload Identity Federation (id-token: write)"]
        Command[".claude/commands/triage-issue.md"]
        Wrapper["scripts/gh.sh"]
        LabelScript["scripts/edit-issue-labels.sh"]
    end

    UserOpensIssue --> TriggerEvent
    TriggerEvent --> Workflow
    Workflow --> OIDC
    OIDC --> Action
    Action --> Command
    Command --> Wrapper
    Command --> LabelScript
```

Sources: `[.github/workflows/claude-issue-triage.yml:1-54]()`, `[.claude/commands/triage-issue.md:1-74]()`, `[scripts/gh.sh:1-96]()`, `[scripts/edit-issue-labels.sh:1-84]()`

---

## Triage Command Specification (`/triage-issue`)

The core prompt and tool-use restrictions for triage are declared in `[.claude/commands/triage-issue.md:1-74]()`. The model is invoked with strict tool boundaries (`--disallowedTools "WebFetch,WebSearch,Write,Edit,MultiEdit,NotebookEdit"` and `--permission-mode auto`) `[.github/workflows/claude-issue-triage.yml:51-54]()`.

### Allowed Tools

The command permits only two executable scripts:
1. `Bash(./scripts/gh.sh:*)` `[.claude/commands/triage-issue.md:2]()`
2. `Bash(./scripts/edit-issue-labels.sh:*)` `[.claude/commands/triage-issue.md:2]()`

### Execution Flow for New Issues (`EVENT == "issues"`)

1. **Label Discovery**: Executes `./scripts/gh.sh label list` to fetch valid repository labels `[.claude/commands/triage-issue.md:27]()`.
2. **Issue Inspection**: Calls `./scripts/gh.sh issue view ISSUE_NUMBER` and `./scripts/gh.sh issue view ISSUE_NUMBER --comments` `[.claude/commands/triage-issue.md:28-29]()`.
3. **Product Signal Validation**: Checks body text for Claude Code signals (CLI versions, `.claude/` files, MCP servers, etc.). If non-Claude Anthropic products are the subject, applies the `invalid` label `[.claude/commands/triage-issue.md:34-36]()`.
4. **Category & Duplicate Analysis**: Classifies issue type (`bug`, `enhancement`, `question`) and searches for duplicate open issues using `./scripts/gh.sh search issues` `[.claude/commands/triage-issue.md:38-41]()`.
5. **Lifecycle Label Evaluation**:
   - `needs-repro`: Applied to bug reports missing clear reproduction steps after 7 days `[.claude/commands/triage-issue.md:43-46]()`.
   - `needs-info`: Applied to bug reports missing environment or error details `[.claude/commands/triage-issue.md:47-49]()`.
6. **Atomic Application**: Invokes `./scripts/edit-issue-labels.sh` to apply finalized labels `[.claude/commands/triage-issue.md:53-54]()`.

### Execution Flow for Comments (`EVENT == "issue_comment"`)

When triggered by a comment, the agent evaluates conversation progress:
- Removes `stale`, `autoclose`, `needs-repro`, or `needs-info` if substantive human activity or requested information is provided `[.claude/commands/triage-issue.md:58-62]()`.
- Does not modify category labels on comment events `[.claude/commands/triage-issue.md:65]()`.

Sources: `[.claude/commands/triage-issue.md:1-74]()`

---

## Security & Command Validation Layer (`scripts/gh.sh`)

To prevent arbitrary or malicious `gh` CLI commands from executing during triage, `scripts/gh.sh` acts as a security wrapper `[scripts/gh.sh:1-96]()`.

### Enforcement Mechanisms

- **Command Whitelist**: Restricts allowed subcommands to `issue view`, `issue list`, `search issues`, and `label list` `[scripts/gh.sh:29-36]()`.
- **Flag Whitelist**: Permits only `--comments`, `--state`, `--limit`, and `--label` `[scripts/gh.sh:23]()`.
- **Query Sanitization**: Rejects search queries containing `repo:`, `org:`, or `user:` qualifiers to prevent cross-repository data extraction `[scripts/gh.sh:76-82]()`.
- **Repository Scoping**: Automatically binds execution to `GH_REPO` or `GITHUB_REPOSITORY` `[scripts/gh.sh:16-21]()`.

### Diagram: Natural Language Space to Code Entity Space - Security Wrapper Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AgentPrompt[""Claude Agent Executes Command""]
        CliCall[""Call to scripts/gh.sh wrapper""]
    end

    subgraph "CodeEntitySpace"
        Wrapper["scripts/gh.sh"]
        CheckSub["SUB1/SUB2 validation: issue view | issue list | search issues | label list"]
        CheckFlag["ALLOWED_FLAGS check: --comments, --state, --limit, --label"]
        CheckQuery["Search query parsing: block repo:, org:, user:"]
        ExecGh["gh CLI execution scoped to GH_REPO"]
    end

    AgentPrompt --> CliCall
    CliCall --> Wrapper
    Wrapper --> CheckSub
    CheckSub --> CheckFlag
    CheckFlag --> CheckQuery
    CheckQuery --> ExecGh
```

Sources: `[scripts/gh.sh:1-96]()`

---

## Label Application & Atomicity (`scripts/edit-issue-labels.sh`)

Label changes decided by the triage model are committed via `scripts/edit-issue-labels.sh` `[scripts/edit-issue-labels.sh:1-84]()`.

### Key Implementation Details

- **Event Binding**: Extracts the target issue number from `${GITHUB_EVENT_PATH}` (`.issue.number`) with a fallback to `workflow_dispatch` inputs `[scripts/edit-issue-labels.sh:11-17]()`.
- **Repository Validation**: Fetches valid labels from the repository (`gh label list`) and filters requested additions/removals against actual repository metadata to prevent invalid label creation `[scripts/edit-issue-labels.sh:44-60]()`.
- **Atomic Batching**: Combines all valid `--add-label` and `--remove-label` flags into a single `gh issue edit` execution `[scripts/edit-issue-labels.sh:66-77]()`.

Sources: `[scripts/edit-issue-labels.sh:1-84]()`

---

## Summary Table of Triage Components

| Component | File Path | Role / Purpose |
|---|---|---|
| Triage Workflow | `[.github/workflows/claude-issue-triage.yml:1-54]()` | Orchestrates event triggers, concurrency, OIDC federation, and runner configuration. |
| Triage Command | `[.claude/commands/triage-issue.md:1-74]()` | Defines Claude prompt instructions, label rules, and restricted tool permissions. |
| GH Wrapper | `[scripts/gh.sh:1-96]()` | Security wrapper restricting `gh` CLI subcommands, flags, and query qualifiers. |
| Label Script | `[scripts/edit-issue-labels.sh:1-84]()` | Validates and applies add/remove label batches atomically to target issues. |

Sources: `[.github/workflows/claude-issue-triage.yml:1-54]()`, `[.claude/commands/triage-issue.md:1-74]()`, `[scripts/gh.sh:1-96]()`, `[scripts/edit-issue-labels.sh:1-84]()`

---

# Page: Issue Deduplication System

# Issue Deduplication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-close-duplicates.yml](.github/workflows/auto-close-duplicates.yml)
- [.github/workflows/backfill-duplicate-comments.yml](.github/workflows/backfill-duplicate-comments.yml)
- [.github/workflows/claude-dedupe-issues.yml](.github/workflows/claude-dedupe-issues.yml)
- [.github/workflows/claude-issue-triage.yml](.github/workflows/claude-issue-triage.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/log-issue-events.yml](.github/workflows/log-issue-events.yml)
- [scripts/auto-close-duplicates.ts](scripts/auto-close-duplicates.ts)
- [scripts/backfill-duplicate-comments.ts](scripts/backfill-duplicate-comments.ts)

</details>



## Purpose and Scope

The Issue Deduplication System automates the identification, notification, and lifecycle management of duplicate issues within the `anthropics/claude-code` GitHub repository [.github/workflows/claude-dedupe-issues.yml:1-5](). It leverages Claude Code’s AI-driven multi-agent workflows to semantically analyze issue content and perform parallel searches for potential duplicates, exceeding traditional keyword matching capabilities [.claude/commands/dedupe.md:6-18]().

Key components and workflows include:
- The `/dedupe` command defined in `.claude/commands/dedupe.md`, which executes a multi-agent search orchestration with automated filtering and commenting [.claude/commands/dedupe.md:1-27]().
- The `claude-dedupe-issues` GitHub Actions workflow triggered on new issues or via workflow dispatch [.github/workflows/claude-dedupe-issues.yml:3-12]().
- An automated safety-conscious auto-close mechanism managed by `scripts/auto-close-duplicates.ts` with a 3-day human feedback window [.github/workflows/auto-close-duplicates.yml:1-31](), [scripts/auto-close-duplicates.ts:99-194]().
- A backfill workflow orchestrated by `scripts/backfill-duplicate-comments.ts` to process historical issues lacking duplicate detection [.github/workflows/backfill-duplicate-comments.yml:1-20](), [scripts/backfill-duplicate-comments.ts:72-100]().

For the issue classification step before deduplication, see [AI-Powered Issue Triage (6.1)](6.1). For managing issue lifecycle beyond deduplication, see [Issue Lifecycle Management (6.3)](6.3).

Sources:
- [.github/workflows/claude-dedupe-issues.yml:1-12]()
- [.claude/commands/dedupe.md:1-27]()
- [.github/workflows/auto-close-duplicates.yml:1-31]()
- [scripts/auto-close-duplicates.ts:99-194]()
- [.github/workflows/backfill-duplicate-comments.yml:1-20]()
- [scripts/backfill-duplicate-comments.ts:72-100]()

## System Architecture

The Issue Deduplication System integrates multiple components orchestrated through GitHub workflows, custom command definitions, and TypeScript automation scripts.

### Architecture Diagram: Issue Deduplication Component Interaction

```mermaid
graph TB
    subgraph "EntryPoints"
        issuesOpened["GitHub issues.opened event"] --> claudeDedupeWorkflow["claude-dedupe-issues.yml"]
        workflowDispatch["GitHub workflow_dispatch"] --> claudeDedupeWorkflow
        dedupeCommand["/dedupe command"] --> dedupeMD["dedupe.md"]
    end
    
    subgraph "DeduplicationProcess"
        claudeDedupeWorkflow -- "prompt: /dedupe" --> claudeCodeAction["anthropics/claude-code-action@v1"]
        claudeCodeAction -- "executes" --> dedupeMD
        dedupeMD -- "spawns agents for search" --> parallelSearchAgents["5 Parallel Search Agents"]
        parallelSearchAgents -- "results" --> falsePositiveFilterAgent["False Positive Filter Agent"]
    end
    
    subgraph "OutputActions"
        falsePositiveFilterAgent -- "calls" --> commentOnDuplicatesScript["comment-on-duplicates.sh"]
        commentOnDuplicatesScript -- "posts" --> gitHubIssueComment["GitHub Issue Comment"]
        claudeDedupeWorkflow -- "logs event" --> statsigEventLogging["Statsig Event Logging"]
    end
    
    subgraph "LifecycleManagement"
        autoCloseDuplicatesWorkflow["auto-close-duplicates.yml"] -- "cron/manual trigger" --> autoCloseDuplicatesScript["auto-close-duplicates.ts"]
        autoCloseDuplicatesScript -- "reads comments" --> gitHubIssueComment
        autoCloseDuplicatesScript -- "PATCH API call" --> closeIssueAsDuplicate["Close Issue as Duplicate (GitHub API)"]
    end
    
    subgraph "BackfillSystem"
        backfillDuplicateCommentsWorkflow["backfill-duplicate-comments.yml"] -- "runs script" --> backfillDuplicateCommentsScript["backfill-duplicate-comments.ts"]
        backfillDuplicateCommentsScript -- "dispatches workflow" --> claudeDedupeWorkflow
    end
```

Sources:
- [.github/workflows/claude-dedupe-issues.yml:3-48]()
- [.claude/commands/dedupe.md:1-18]()
- [.github/workflows/auto-close-duplicates.yml:3-26]()
- [scripts/auto-close-duplicates.ts:73-97]()
- [scripts/backfill-duplicate-comments.ts:47-70]()

## The `/dedupe` Command

The `/dedupe` command provides the core interactive interface for detecting duplicates on-demand [.claude/commands/dedupe.md:1-6](). It encapsulates a controlled multi-agent workflow with restricted tooling [.claude/commands/dedupe.md:2]().

### Command Definition and Access Control
- **Definition**: Defined in `.claude/commands/dedupe.md` [.claude/commands/dedupe.md:1-4]().
- **Tool Constraints**: Restricted via frontmatter allowed-tools to `Bash(./scripts/gh.sh:*)` and `Bash(./scripts/comment-on-duplicates.sh:*)` [.claude/commands/dedupe.md:2]().
- **Security**: Relies on a secure `gh.sh` wrapper script to interact with GitHub without exposing unrestricted shell or file-write capabilities [.claude/commands/dedupe.md:21-26]().

### Execution Steps
1. **Pre-check**: An agent checks if the GitHub issue is closed, is broad product feedback without a specific solution, or already has a duplicate comment [.claude/commands/dedupe.md:10]().
2. **Summarization**: An agent views the GitHub issue via `./scripts/gh.sh issue view` to return a semantic summary [.claude/commands/dedupe.md:11]().
3. **Parallel Search**: The system launches **5 parallel search agents** using diverse keywords and search heuristics derived from the summary [.claude/commands/dedupe.md:12]().
4. **Filtering**: A separate filtering agent evaluates the aggregated search results to eliminate false positives [.claude/commands/dedupe.md:13]().
5. **Posting**: If valid duplicates remain, the agent invokes `./scripts/comment-on-duplicates.sh` with up to three potential duplicate issue numbers [.claude/commands/dedupe.md:14-17]().

Sources:
- [.claude/commands/dedupe.md:1-27]()
- [scripts/gh.sh:1-36]()

## Auto-Close Duplicate Issues

The system automatically closes issues confirmed as duplicates after a 3-day waiting period, ensuring an adequate window for human review and feedback [.github/workflows/auto-close-duplicates.yml:1-6](), [scripts/auto-close-duplicates.ts:112-194]().

### Scheduled Workflow
- **Frequency**: Runs daily via cron schedule `"0 9 * * *"` or manual workflow dispatch [.github/workflows/auto-close-duplicates.yml:4-6]().
- **Execution Engine**: Runs `scripts/auto-close-duplicates.ts` using the Bun runtime [.github/workflows/auto-close-duplicates.yml:25-26]().

### Closure Logic (`auto-close-duplicates.ts`)
The script `autoCloseDuplicates()` evaluates open issues and performs several guardrail validations before closing:
- **Bot Comment Identification**: Scans comments for text containing `"Found"` and `"possible duplicate"` posted by users of type `"Bot"` [scripts/auto-close-duplicates.ts:164-169]().
- **3-Day Waiting Period**: Skips issues where the duplicate comment was posted less than 3 days prior [scripts/auto-close-duplicates.ts:189-194]().
- **Human Activity Check**: Inspects comments created after the duplicate detection comment; skips if any human activity is detected [scripts/auto-close-duplicates.ts:203-215]().
- **Author Disagreement**: Fetches reactions on the duplicate comment via `githubRequest()` to the `/reactions` endpoint [scripts/auto-close-duplicates.ts:220-223](). If the original issue author (`issue.user.id`) reacted with a thumbs-down (`-1`), the issue is skipped [scripts/auto-close-duplicates.ts:228-241]().
- **Closure Action**: If all checks pass, `closeIssueAsDuplicate()` executes a `PATCH` request to `/repos/{owner}/{repo}/issues/{issueNumber}` setting `state: 'closed'`, `state_reason: 'duplicate'`, and applying the `duplicate` label, followed by a closure confirmation comment [scripts/auto-close-duplicates.ts:66-96]().

Sources:
- [.github/workflows/auto-close-duplicates.yml:1-31]()
- [scripts/auto-close-duplicates.ts:28-97]()
- [scripts/auto-close-duplicates.ts:99-241]()

## Backfill and Maintenance

### Backfill Workflow (`backfill-duplicate-comments.ts`)
This script enables maintainers to retroactively evaluate historical issues for duplicates.
- **Range Scanning**: Fetches issues across an iterable range defined by `minIssueNumber` and `maxIssueNumber` (default 4050) [scripts/backfill-duplicate-comments.ts:92-108]().
- **Workflow Dispatch**: For each issue lacking an existing duplicate comment, `triggerDedupeWorkflow()` dispatches the `claude-dedupe-issues.yml` workflow via GitHub Actions API `POST` requests to `/repos/{owner}/{repo}/actions/workflows/claude-dedupe-issues.yml/dispatches` [scripts/backfill-duplicate-comments.ts:47-70]().
- **Safety Mode**: Supports a `DRY_RUN` environment variable (default `true`) to log intended actions without triggering external workflows [scripts/backfill-duplicate-comments.ts:54-57]().

### Event Logging
The `claude-dedupe-issues.yml` workflow logs a `github_duplicate_comment_added` analytics event to Statsig using `curl` upon completion [.github/workflows/claude-dedupe-issues.yml:50-99](). Similarly, general issue lifecycle events are tracked via `log-issue-events.yml` [.github/workflows/log-issue-events.yml:1-40]().

Sources:
- [.github/workflows/backfill-duplicate-comments.yml:1-20]()
- [scripts/backfill-duplicate-comments.ts:26-70]()
- [.github/workflows/claude-dedupe-issues.yml:50-99]()
- [.github/workflows/log-issue-events.yml:1-40]()

## Natural Language Space to Code Entity Space

The following diagrams illustrate how unstructured natural language inputs (issue titles and bodies) are parsed and mapped into concrete code entities and API calls across the system.

### Diagram: Natural Language Parsing to Search Infrastructure

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_IssueBody["Issue Body & Title\n(unstructured text)"]
        NL_SearchQuery["Search Keywords\n(derived from semantic summary)"]
    end

    subgraph "CodeEntitySpace"
        CE_DedupeCmd["dedupe.md\n(.claude/commands/dedupe.md)"]
        CE_GhScript["gh.sh\n(scripts/gh.sh)"]
        CE_SearchAPI["GitHub Search API\n(/search/issues)"]
    end

    NL_IssueBody -->|"Processed by Agent"| CE_DedupeCmd
    CE_DedupeCmd -->|"Spawns 5 Parallel Agents"| NL_SearchQuery
    NL_SearchQuery -->|"Invokes wrapper"| CE_GhScript
    CE_GhScript -->|"Executes query"| CE_SearchAPI
```

Sources:
- [.claude/commands/dedupe.md:6-12]()
- [scripts/gh.sh:1-36]()

### Diagram: Auto-Close Evaluation to GitHub API Mutations

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_HumanFeedback["Human Comments & Reactions\n('-1' thumbs down, text replies)"]
    end

    subgraph "CodeEntitySpace"
        CE_Script["auto-close-duplicates.ts\n(scripts/auto-close-duplicates.ts)"]
        CE_GithubRequest["githubRequest()\n(fetch API helper)"]
        CE_GitHubPatch["GitHub REST API\n(PATCH /repos/{owner}/{repo}/issues/{id})"]
    end

    NL_HumanFeedback -->|"Evaluated by checks"| CE_Script
    CE_Script -->|"Calls function"| CE_GithubRequest
    CE_GithubRequest -->|"Sends payload"| CE_GitHubPatch
```

Sources:
- [scripts/auto-close-duplicates.ts:28-82]()
- [scripts/auto-close-duplicates.ts:189-241]()

## Summary of Key Components

| Component | Role | File Path |
| :--- | :--- | :--- |
| **Dedupe Command** | Multi-agent orchestration rules for finding duplicates | `.claude/commands/dedupe.md` [.claude/commands/dedupe.md:1-4]() |
| **Dedupe Workflow** | GitHub Actions trigger running the deduplication pipeline | `.github/workflows/claude-dedupe-issues.yml` [.github/workflows/claude-dedupe-issues.yml:1-12]() |
| **Auto-Close Script** | Evaluates the 3-day inactivity window and reactions to close duplicates | `scripts/auto-close-duplicates.ts` [scripts/auto-close-duplicates.ts:1-10]() |
| **Backfill Script** | Retroactively triggers dedupe workflows for historical issues | `scripts/backfill-duplicate-comments.ts` [scripts/backfill-duplicate-comments.ts:1-10]() |
| **Comment Utility** | Standardizes duplicate warning messages posted to issues | `scripts/comment-on-duplicates.sh` |
| **GH Wrapper** | Securely restricts GitHub CLI interactions | `scripts/gh.sh` [scripts/gh.sh:1-10]() |

Sources:
- [.claude/commands/dedupe.md:1-4]()
- [.github/workflows/claude-dedupe-issues.yml:1-12]()
- [scripts/auto-close-duplicates.ts:1-10]()
- [scripts/backfill-duplicate-comments.ts:1-10]()
- [scripts/gh.sh:1-10]()

---

# Page: Issue Lifecycle Management

# Issue Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/issue-lifecycle-comment.yml](.github/workflows/issue-lifecycle-comment.yml)
- [.github/workflows/lock-closed-issues.yml](.github/workflows/lock-closed-issues.yml)
- [.github/workflows/non-write-users-check.yml](.github/workflows/non-write-users-check.yml)
- [.github/workflows/remove-autoclose-label.yml](.github/workflows/remove-autoclose-label.yml)
- [.github/workflows/sweep.yml](.github/workflows/sweep.yml)
- [scripts/issue-lifecycle.ts](scripts/issue-lifecycle.ts)
- [scripts/lifecycle-comment.ts](scripts/lifecycle-comment.ts)
- [scripts/sweep.ts](scripts/sweep.ts)

</details>



## Purpose and Scope

This document details the automated issue and pull request lifecycle management system implemented within the repository. The system is engineered to maintain a clean, actionable, and secure environment by identifying inactive issues, applying lifecycle labels, executing timeouts to close expired items, locking resolved issues after extended quiet periods, reacting to human activity by removing autoclose guards, posting proactive nudge notifications, and running security validations on workflow modifications.

Sources:
- [.github/workflows/sweep.yml:1-31]()
- [.github/workflows/remove-autoclose-label.yml:1-42]()
- [.github/workflows/lock-closed-issues.yml:1-77]()
- [.github/workflows/non-write-users-check.yml:1-47]()
- [.github/workflows/issue-lifecycle-comment.yml:1-27]()
- [scripts/sweep.ts:1-168]()
- [scripts/lifecycle-comment.ts:1-53]()

---

## System Architecture & Data Flow

The lifecycle management architecture bridges GitHub Actions event triggers and scheduled cron jobs with TypeScript automation executed via the Bun runtime.

Title: "Lifecycle Management Component & Code Entity Mapping"
```mermaid
graph TB
  subgraph "GitHub_Actions_Workflows"
    SweepWorkflow[".github/workflows/sweep.yml"]
    LockWorkflow[".github/workflows/lock-closed-issues.yml"]
    RemoveLabelWorkflow[".github/workflows/remove-autoclose-label.yml"]
    LifecycleCommentWorkflow[".github/workflows/issue-lifecycle-comment.yml"]
    NonWriteCheckWorkflow[".github/workflows/non-write-users-check.yml"]
  end

  subgraph "TypeScript_Scripts"
    SweepScript["scripts/sweep.ts"]
    LifecycleConfig["scripts/issue-lifecycle.ts"]
    CommentScript["scripts/lifecycle-comment.ts"]
  end

  subgraph "GitHub_REST_API"
    GH_Issues["GitHub Issues & Comments API"]
  end

  SweepWorkflow -- "runs bun run" --> SweepScript
  SweepScript -- "imports lifecycle data" --> LifecycleConfig
  SweepScript -- "githubRequest()" --> GH_Issues
  
  LifecycleCommentWorkflow -- "runs bun run" --> CommentScript
  CommentScript -- "imports lifecycle data" --> LifecycleConfig
  CommentScript -- "POST comment" --> GH_Issues

  RemoveLabelWorkflow -- "github.rest.issues.removeLabel" --> GH_Issues
  LockWorkflow -- "github.rest.search & issues.lock" --> GH_Issues
  NonWriteCheckWorkflow -- "gh pr diff & comment" --> GH_Issues
```

Sources:
- [.github/workflows/sweep.yml:1-31]()
- [.github/workflows/lock-closed-issues.yml:1-77]()
- [.github/workflows/remove-autoclose-label.yml:1-42]()
- [.github/workflows/issue-lifecycle-comment.yml:1-27]()
- [.github/workflows/non-write-users-check.yml:1-47]()
- [scripts/sweep.ts:1-168]()
- [scripts/lifecycle-comment.ts:1-53]()

---

## Lifecycle Label Configuration (`issue-lifecycle.ts`)

The single source of truth for lifecycle timeouts, closure reasons, and automated nudge templates is declared in `scripts/issue-lifecycle.ts` [scripts/issue-lifecycle.ts:1-38](). 

| Label | Timeout (Days) | Closure Reason | Nudge Message |
| :--- | :--- | :--- | :--- |
| `invalid` | 3 | `"this doesn't appear to be about Claude Code"` [scripts/issue-lifecycle.ts:5-7]() | Directs users to general support channels [scripts/issue-lifecycle.ts:8]() |
| `needs-repro` | 7 | `"we still need reproduction steps to investigate"` [scripts/issue-lifecycle.ts:11-13]() | Requests reproduction steps and environment details [scripts/issue-lifecycle.ts:14]() |
| `needs-info` | 7 | `"we still need a bit more information to move forward"` [scripts/issue-lifecycle.ts:17-19]() | Asks for `claude --version`, OS, and logs [scripts/issue-lifecycle.ts:20]() |
| `stale` | 14 | `"inactive for too long"` [scripts/issue-lifecycle.ts:23-25]() | Marks issue as automatically stale due to inactivity [scripts/issue-lifecycle.ts:26]() |
| `autoclose` | 14 | `"inactive for too long"` [scripts/issue-lifecycle.ts:29-31]() | Marks issue for automatic closure [scripts/issue-lifecycle.ts:32]() |

Additionally, `STALE_UPVOTE_THRESHOLD` is configured to `10` [scripts/issue-lifecycle.ts:38](). Issues where thumbs-up reactions (`+1`) equal or exceed this threshold are completely exempt from stale labeling and expiration sweeps [scripts/sweep.ts:73-74](), [scripts/sweep.ts:110-111]().

Sources:
- [scripts/issue-lifecycle.ts:1-38]()
- [scripts/sweep.ts:73-74]()
- [scripts/sweep.ts:110-111]()

---

## Sweep Workflow & Script (`sweep.yml` & `scripts/sweep.ts`)

The `.github/workflows/sweep.yml` workflow executes bi-daily via cron schedule (`0 10,22 * * *`) or via manual workflow dispatch [.github/workflows/sweep.yml:4-6](). It provisions the Bun runtime and invokes `scripts/sweep.ts` [.github/workflows/sweep.yml:21-27]().

Title: "Sweep Execution Pipeline"
```mermaid
graph TD
  Start["scripts/sweep.ts"] --> MarkStale["markStale(owner, repo)"]
  MarkStale --> QueryOpen["Fetch open issues sorted by updated"]
  QueryOpen --> FilterStale{"Meets criteria?\n(No PR, Unlocked, No Assignee, < 10 thumbs up)"}
  FilterStale -- "Yes" --> PostStale["POST stale label"]
  FilterStale -- "No" --> NextIssue["Skip issue"]
  PostStale --> CloseExpired["closeExpired(owner, repo)"]
  NextIssue --> CloseExpired
  CloseExpired --> IterLabels["Iterate lifecycle labels"]
  IterLabels --> CheckEvents["Inspect issue events for label timestamp"]
  CheckEvents --> CheckHuman{"Any non-bot comment\nafter label time?"}
  CheckHuman -- "Yes" --> SkipClose["Skip closure"]
  CheckHuman -- "No" --> CloseCall["POST comment and PATCH state: closed"]
```

`scripts/sweep.ts` executes two sequential procedures:
1. `markStale(owner, repo)`: Scans open issues sorted by oldest update date [scripts/sweep.ts:55-56](). It skips pull requests, locked items, assigned issues, items already bearing `stale` or `autoclose`, and issues meeting the `STALE_UPVOTE_THRESHOLD` [scripts/sweep.ts:61-74](). If inactive past the stale threshold, it applies the `stale` label [scripts/sweep.ts:82]().
2. `closeExpired(owner, repo)`: Queries open issues bearing each configured lifecycle label [scripts/sweep.ts:95-103](). It retrieves issue events (`/events`) to verify when the label was applied [scripts/sweep.ts:115-120]() and queries comments (`/comments`) to check for non-bot human activity since that timestamp [scripts/sweep.ts:127-132](). If no human activity is detected and the timeout has elapsed, it posts a closure comment and patches the issue state to `closed` with `state_reason: "not_planned"` [scripts/sweep.ts:144-145]().

Sources:
- [.github/workflows/sweep.yml:1-31]()
- [scripts/sweep.ts:1-168]()

---

## Human Activity Detection & Autoclose Removal (`remove-autoclose-label.yml`)

To prevent premature closure when users respond to an issue, the system provides a reactive hook `.github/workflows/remove-autoclose-label.yml` [.github/workflows/remove-autoclose-label.yml:1-42]().

When an `issue_comment` is created on an open issue bearing the `autoclose` label by a non-bot user, GitHub Actions triggers `remove-autoclose` [.github/workflows/remove-autoclose-label.yml:4-16](). The script invokes `github.rest.issues.removeLabel` to strip the `autoclose` label immediately [.github/workflows/remove-autoclose-label.yml:27-32]().

Sources:
- [.github/workflows/remove-autoclose-label.yml:1-42]()

---

## Lifecycle Comment Notifications (`issue-lifecycle-comment.yml` & `scripts/lifecycle-comment.ts`)

When an issue receives a lifecycle label, `.github/workflows/issue-lifecycle-comment.yml` triggers on `issues: [labeled]` [.github/workflows/issue-lifecycle-comment.yml:4-5](). It executes `scripts/lifecycle-comment.ts` [.github/workflows/issue-lifecycle-comment.yml:22-23]().

The script validates the environment, retrieves the matching definition from `lifecycle`, and constructs a nudge message containing the timeout window [scripts/lifecycle-comment.ts:19-25](). It posts the comment to the issue via the GitHub REST API [scripts/lifecycle-comment.ts:34-46]().

Sources:
- [.github/workflows/issue-lifecycle-comment.yml:1-27]()
- [scripts/lifecycle-comment.ts:1-53]()
- [scripts/issue-lifecycle.ts:1-38]()

---

## Lock Closed Issues Workflow (`lock-closed-issues.yml`)

The `.github/workflows/lock-closed-issues.yml` workflow runs daily at 14:00 UTC [.github/workflows/lock-closed-issues.yml:4-6](). It searches for closed, unlocked issues that have remained unupdated for 7 days (`is:issue is:closed is:unlocked updated:<YYYY-MM-DD`) [.github/workflows/lock-closed-issues.yml:23-29]().

For each candidate issue (up to `MAX_PER_RUN = 250`), it posts an explanatory comment and locks the thread with `lock_reason: 'resolved'` [.github/workflows/lock-closed-issues.yml:33-68]().

Sources:
- [.github/workflows/lock-closed-issues.yml:1-77]()

---

## Workflow Security Check (`non-write-users-check.yml`)

The `.github/workflows/non-write-users-check.yml` workflow runs on pull requests modifying `.github/**` paths [.github/workflows/non-write-users-check.yml:2-5](). It inspects the pull request diff for the introduction or modification of `allowed_non_write_users` [.github/workflows/non-write-users-check.yml:17-24]().

If detected, it checks if a warning comment containing the marker `<!-- non-write-users-check -->` has already been posted [.github/workflows/non-write-users-check.yml:30-35](). If absent, it posts a security advisory explaining the security risks associated with allowing non-write users to trigger workflow actions with extended privileges [.github/workflows/non-write-users-check.yml:37-44]().

Sources:
- [.github/workflows/non-write-users-check.yml:1-47]()

---

## Safety Mechanisms Summary

| Safeguard Mechanism | Implementation Details | Code Pointer |
| :--- | :--- | :--- |
| **Upvote Immunity** | Skips issues where 👍 reactions `>= 10` | [scripts/sweep.ts:73-74](), [scripts/sweep.ts:110-111]() |
| **Assignee Exclusion** | Bypasses issues that have active assignees assigned | [scripts/sweep.ts:63]() |
| **Sweep Human Activity Check** | Inspects comments since label application to abort closure if non-bot users commented | [scripts/sweep.ts:127-138]() |
| **Reactive Label Removal** | Immediately removes `autoclose` label when a human commenter replies | [.github/workflows/remove-autoclose-label.yml:13-32]() |
| **Dry Run Support** | `--dry-run` flag in scripts prevents live API mutations during testing | [scripts/sweep.ts:8](), [scripts/lifecycle-comment.ts:8]() |

Sources:
- [scripts/sweep.ts:8, 63, 73, 110, 127-138]()
- [.github/workflows/remove-autoclose-label.yml:13-32]()
- [scripts/lifecycle-comment.ts:8]()

---

# Page: @Claude Mentions Workflow

# @Claude Mentions Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/commit-push-pr.md](.claude/commands/commit-push-pr.md)
- [.claude/commands/dedupe.md](.claude/commands/dedupe.md)
- [.claude/commands/triage-issue.md](.claude/commands/triage-issue.md)
- [.github/workflows/claude-dedupe-issues.yml](.github/workflows/claude-dedupe-issues.yml)
- [.github/workflows/claude-issue-triage.yml](.github/workflows/claude-issue-triage.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [scripts/comment-on-duplicates.sh](scripts/comment-on-duplicates.sh)
- [scripts/edit-issue-labels.sh](scripts/edit-issue-labels.sh)
- [scripts/gh.sh](scripts/gh.sh)

</details>



## Purpose and Scope

The `@claude` mentions workflow provides a general-purpose mechanism for invoking Claude Code on GitHub issues, pull requests, and comments by mentioning `@claude` in the text. This workflow enables ad-hoc Claude Code assistance without requiring specialized slash commands like `/triage-issue` or `/dedupe`. Additionally, this section covers the companion `.claude/commands/commit-push-pr.md` helper command, which automates committing changes, pushing branches, and creating pull requests.

For automated issue triage, see [AI-Powered Issue Triage](6.1). For duplicate detection, see [Issue Deduplication System](6.2).

Sources: [.github/workflows/claude.yml:1-49](), [.claude/commands/commit-push-pr.md:1-19]()

---

## Workflow Configuration

The workflow is defined in [.github/workflows/claude.yml:1-49]() and differs from specialized workflows by being trigger-based rather than task-specific. It monitors multiple GitHub event types and executes whenever `@claude` appears in user-generated content.

### Trigger Events

The workflow subscribes to four GitHub event types:

| Event Type | Trigger | Example Use Case |
|------------|---------|------------------|
| `issue_comment.created` | New comment on issue | User asks "@claude please explain this error" |
| `pull_request_review_comment.created` | Inline PR comment | User mentions "@claude review this function" |
| `issues.opened` or `issues.assigned` | New/assigned issue | Issue body contains "@claude help with..." |
| `pull_request_review.submitted` | PR review submitted | Review body mentions "@claude" |

Sources: [.github/workflows/claude.yml:3-11]()

---

## Conditional Execution Logic

### Mention Detection Filter

The workflow uses a compound conditional to determine if Claude Code should execute. The job runs only if:

1. The event is `issue_comment` AND the comment body contains `@claude` [[.github/workflows/claude.yml:16]()].
2. OR the event is `pull_request_review_comment` AND the comment body contains `@claude` [[.github/workflows/claude.yml:17]()].
3. OR the event is `pull_request_review` AND the review body contains `@claude` [[.github/workflows/claude.yml:18]()].
4. OR the event is `issues` AND the issue body or title contains `@claude` [[.github/workflows/claude.yml:19]()].

```yaml
if: |
  (github.event_name == 'issue_comment' && contains(github.event.comment.body, '@claude')) ||
  (github.event_name == 'pull_request_review_comment' && contains(github.event.comment.body, '@claude')) ||
  (github.event_name == 'pull_request_review' && contains(github.event.review.body, '@claude')) ||
  (github.event_name == 'issues' && (contains(github.event.issue.body, '@claude') || contains(github.event.issue.title, '@claude')))
```

This ensures the workflow only runs when explicitly invoked, preventing unnecessary API calls.

Sources: [.github/workflows/claude.yml:15-19]()

---

## Execution Flow & Natural Language Mapping

### Workflow Event Dispatch to Action Execution

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        IssueComment["IssueCommentEvent('@claude')"]
        PRComment["PullRequestReviewCommentEvent('@claude')"]
        IssueOpen["IssueOpenedEvent('@claude')"]
    end

    subgraph "Code_Entity_Space"
        WorkflowFile[".github/workflows/claude.yml"]
        ActionEngine["anthropics/claude-code-action@v1"]
    end

    IssueComment --> WorkflowFile
    PRComment --> WorkflowFile
    IssueOpen --> WorkflowFile
    WorkflowFile --> ActionEngine
```

Sources: [.github/workflows/claude.yml:1-49]()

---

## Permission Model

The workflow uses a minimal read-only permission model for repository interaction:

```yaml
permissions:
  contents: read
  pull-requests: read
  issues: read
  id-token: write
```

| Permission | Scope | Purpose |
|------------|-------|---------|
| `contents` | `read` | Access repository code for context [[.github/workflows/claude.yml:24]()]. |
| `pull-requests` | `read` | Read PR metadata and comments [[.github/workflows/claude.yml:25]()]. |
| `issues` | `read` | Read issue metadata and comments [[.github/workflows/claude.yml:26]()]. |
| `id-token` | `write` | Generate OIDC tokens for secure authentication [[.github/workflows/claude.yml:27]()]. |

This contrasts with specialized workflows like `claude-issue-triage.yml` which requires `issues: write` [[.github/workflows/claude-issue-triage.yml:22]()] to apply labels via `edit-issue-labels.sh` [[.github/workflows/claude-issue-triage.yml:36]()] or `claude-dedupe-issues.yml` which requires `issues: write` [[.github/workflows/claude-dedupe-issues.yml:21]()] for `comment-on-duplicates.sh` [[.github/workflows/claude-dedupe-issues.yml:33]()].

Sources: [.github/workflows/claude.yml:23-27](), [.github/workflows/claude-issue-triage.yml:20-22,36](), [.github/workflows/claude-dedupe-issues.yml:21,33]()

---

## Claude Code Action Configuration

### Authentication via Workload Identity Federation

The workflow uses Workload Identity Federation to authenticate with the Anthropic API. This exchanges the GitHub OIDC token for a short-lived access token, removing the need for static API keys.

```yaml
anthropic_federation_rule_id: ${{ vars.ANTHROPIC_FEDERATION_RULE_ID }}
anthropic_organization_id: ${{ vars.ANTHROPIC_ORGANIZATION_ID }}
anthropic_service_account_id: ${{ vars.ANTHROPIC_SERVICE_ACCOUNT_ID }}
anthropic_workspace_id: ${{ vars.ANTHROPIC_WORKSPACE_ID }}
```

Sources: [.github/workflows/claude.yml:41-44]()

### Action Invocation

The workflow invokes `anthropics/claude-code-action@v1` with the model and permission mode parameters:

```yaml
- name: Run Claude Code
  id: claude
  uses: anthropics/claude-code-action@v1
  with:
    anthropic_federation_rule_id: ${{ vars.ANTHROPIC_FEDERATION_RULE_ID }}
    anthropic_organization_id: ${{ vars.ANTHROPIC_ORGANIZATION_ID }}
    anthropic_service_account_id: ${{ vars.ANTHROPIC_SERVICE_ACCOUNT_ID }}
    anthropic_workspace_id: ${{ vars.ANTHROPIC_WORKSPACE_ID }}
    claude_args: "--model claude-sonnet-4-6 --permission-mode auto"
```

Sources: [.github/workflows/claude.yml:34-48]()

---

## The `/commit-push-pr` Helper Command

In addition to event-driven GitHub Actions workflows, Claude Code provides interactive helper commands stored in `.claude/commands/`. The `commit-push-pr.md` command automates git operations and pull request creation.

### Command Configuration and Allowed Tools

Defined in [.claude/commands/commit-push-pr.md:1-19](), the command restricts execution to specific git and GitHub CLI bash operations via frontmatter `allowed-tools`:

```yaml
---
allowed-tools: Bash(git checkout --branch:*), Bash(git add:*), Bash(git status:*), Bash(git push:*), Bash(git commit:*), Bash(gh pr create:*)
description: Commit, push, and open a PR
---
```

Sources: [.claude/commands/commit-push-pr.md:1-4]()

### Context Injection and Task Execution

The command dynamically injects git status, diffs, and the current branch into the agent prompt context:

```markdown
## Context

- Current git status: !`git status`
- Current git diff (staged and unstaged changes): !`git diff HEAD`
- Current branch: !`git branch --show-current`
```

Based on this context, the agent performs a standardized multi-step workflow in a single response:
1. Creates a new branch if currently on `main` [[.claude/commands/commit-push-pr.md:15]()].
2. Stages changes and creates a single commit with an appropriate message [[.claude/commands/commit-push-pr.md:16]()].
3. Pushes the branch to `origin` [[.claude/commands/commit-push-pr.md:17]()].
4. Creates a pull request using `gh pr create` [[.claude/commands/commit-push-pr.md:18]()].

Sources: [.claude/commands/commit-push-pr.md:6-19]()

---

## Command Invocation to Git/GitHub CLI Mapping

### Command Invocation to Git/GitHub CLI Tools

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        CommitPrompt["CommitAndPushRequestPrompt"]
    end

    subgraph "Code_Entity_Space"
        CommandHelper[".claude/commands/commit-push-pr.md"]
        GitCheckout["Bash(git checkout --branch:*)"]
        GitAdd["Bash(git add:*)"]
        GitCommit["Bash(git commit:*)"]
        GitPush["Bash(git push:*)"]
        GhPrCreate["Bash(gh pr create:*)"]
    end

    CommitPrompt --> CommandHelper
    CommandHelper --> GitCheckout
    CommandHelper --> GitAdd
    CommandHelper --> GitCommit
    CommandHelper --> GitPush
    CommandHelper --> GhPrCreate
```

Sources: [.claude/commands/commit-push-pr.md:1-19]()

---

## Security Considerations

### Read-Only Access in Workflows
The workflow's read-only permissions [[.github/workflows/claude.yml:23-26]()] prevent unauthorized code modifications or state changes directly inside the automated GitHub Actions runner environment.

### Tool Sandboxing for Helper Commands
Local helper commands like `commit-push-pr.md` enforce strict security boundaries through explicit `allowed-tools` declarations [[.claude/commands/commit-push-pr.md:2]()], restricting Claude to authorized git and GitHub CLI actions without granting arbitrary shell execution privileges.

Sources: [.github/workflows/claude.yml:23-26](), [.claude/commands/commit-push-pr.md:1-4]()

---

# Page: Event Logging, Analytics & Cross-Repo Dispatch

# Event Logging, Analytics & Cross-Repo Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-close-duplicates.yml](.github/workflows/auto-close-duplicates.yml)
- [.github/workflows/backfill-duplicate-comments.yml](.github/workflows/backfill-duplicate-comments.yml)
- [.github/workflows/issue-opened-dispatch.yml](.github/workflows/issue-opened-dispatch.yml)
- [.github/workflows/log-issue-events.yml](.github/workflows/log-issue-events.yml)
- [scripts/auto-close-duplicates.ts](scripts/auto-close-duplicates.ts)
- [scripts/backfill-duplicate-comments.ts](scripts/backfill-duplicate-comments.ts)

</details>



## Purpose and Scope

This document describes the event logging, analytics, and cross-repo dispatch infrastructure that captures GitHub issue lifecycle events, transmits telemetry to Statsig, and dispatches repository notifications to external repositories. The system tracks issue creation, closure, duplicate detection, and automated dispatch triggers to enable data-driven insights and cross-repository event propagation.

The system specifically monitors transitions defined in the issue lifecycle, including staleness, invalidation, deduplication results processed by workflow scripts, and external notifications triggered via GitHub's `repository_dispatch` mechanism.

**Sources:** [.github/workflows/log-issue-events.yml:1-40](), [.github/workflows/issue-opened-dispatch.yml:1-28](), [.github/workflows/auto-close-duplicates.yml:1-31](), [scripts/auto-close-duplicates.ts:1-100]()

---

## Statsig Integration Architecture

The event logging system integrates with Statsig, a third-party analytics platform, to capture and analyze GitHub issue events. Events are sent via HTTP POST requests to the Statsig Events API endpoint `https://events.statsigapi.net/v1/log_event` [.github/workflows/log-issue-events.yml:25]().

### System Data Flow (Code Entity Space)

The following diagram illustrates how GitHub events are captured by workflows and transmitted to the Statsig API and external repositories, mapping external triggers directly to code files and execution pathways.

```mermaid
graph TB
    subgraph "GitHub_Workflows"
        LogIssueEventsWorkflow[".github/workflows/log-issue-events.yml"]
        IssueOpenedDispatch[".github/workflows/issue-opened-dispatch.yml"]
        AutoCloseDuplicatesWorkflow[".github/workflows/auto-close-duplicates.yml"]
        BackfillWorkflow[".github/workflows/backfill-duplicate-comments.yml"]
    end
    
    subgraph "Code_Entities"
        AutoCloseScript["scripts/auto-close-duplicates.ts"]
        BackfillScript["scripts/backfill-duplicate-comments.ts"]
    end
    
    subgraph "Data_Transmission"
        BuildPayload["Build JSON Payload"]
        CurlRequest["curl POST Request"]
        GhApiCall["gh api dispatches"]
    end
    
    subgraph "External_Targets"
        StatsigAPI["https://events.statsigapi.net/v1/log_event"]
        ExternalRepo["External Repository via repository_dispatch"]
    end
    
    LogIssueEventsWorkflow -- "issues: opened/closed" --> BuildPayload
    IssueOpenedDispatch -- "issues: opened" --> GhApiCall
    AutoCloseDuplicatesWorkflow -- "schedule" --> AutoCloseScript
    AutoCloseScript -- "PATCH /repos/{owner}/{repo}/issues/{id}" --> GitHubAPI["GitHub REST API"]
    BackfillWorkflow -- "workflow_dispatch" --> BackfillScript
    BackfillScript -- "triggerDedupeWorkflow()" --> ClaudeDedupeIssuesWorkflow[".github/workflows/claude-dedupe-issues.yml"]
    
    BuildPayload --> CurlRequest
    CurlRequest --> StatsigAPI
    GhApiCall --> ExternalRepo
```

**Sources:** [.github/workflows/log-issue-events.yml:1-40](), [.github/workflows/issue-opened-dispatch.yml:1-28](), [.github/workflows/auto-close-duplicates.yml:1-31](), [scripts/auto-close-duplicates.ts:28-97](), [scripts/backfill-duplicate-comments.ts:47-70]()

---

## Cross-Repo Dispatch Workflow

The `issue-opened-dispatch.yml` workflow provides event propagation to external repositories whenever a new issue is opened [.github/workflows/issue-opened-dispatch.yml:1-5](). 

### Implementation Details
1. **Trigger**: Activates on the `issues` event with type `opened` [.github/workflows/issue-opened-dispatch.yml:3-5]().
2. **Permissions**: Requires `issues: read` and `actions: write` permissions [.github/workflows/issue-opened-dispatch.yml:7-9]().
3. **Environment Mapping**: Maps issue URL, number, and title from `github.event.issue`, along with target repository secrets (`TARGET_REPO` and `GH_TOKEN`) [.github/workflows/issue-opened-dispatch.yml:17-22]().
4. **Dispatch Execution**: Uses the GitHub CLI (`gh api`) to send a `repository_dispatch` event with `event_type=issue_opened` and payload containing the issue URL [.github/workflows/issue-opened-dispatch.yml:24-26](). It includes a fallback handler (`|| { exit 0 }`) to ensure non-blocking execution if dispatch fails [.github/workflows/issue-opened-dispatch.yml:26-28]().

**Sources:** [.github/workflows/issue-opened-dispatch.yml:1-28]()

---

## Event Types

The system logs specific event types based on the lifecycle stage of a GitHub issue and the actions taken by automated scripts:

| Event Name | Trigger | Source Entity | Description |
|------------|---------|---------------+-------------|
| `github_issue_created` | Issue opened | [.github/workflows/log-issue-events.yml:4-5]() | Tracks new issue creation with metadata [.github/workflows/log-issue-events.yml:30]() |
| `github_issue_closed` | Issue closed | [.github/workflows/log-issue-events.yml:4-5]() | Tracks issue closure (manual or automated) [.github/workflows/log-issue-events.yml:5]() |
| `issue_opened` (Dispatch) | Issue opened | [.github/workflows/issue-opened-dispatch.yml:1-28]() | Triggers external repository dispatch with issue payload [.github/workflows/issue-opened-dispatch.yml:24-26]() |

**Sources:** [.github/workflows/log-issue-events.yml:4-5](), [.github/workflows/issue-opened-dispatch.yml:1-28]()

---

## Event Payload Structures

### Issue Creation/Closure Statsig Payload
Managed via shell scripting in [.github/workflows/log-issue-events.yml:1-40](). This payload captures the primary identity of the issue and its origin.

```json
{
  "events": [{
    "eventName": "github_issue_created",
    "metadata": {
      "issue_number": "123",
      "repository": "anthropics/claude-code",
      "title": "Bug Report",
      "author": "user1",
      "created_at": "2024-01-01T00:00:00Z"
    },
    "time": 1704067200000
  }]
}
```

**Sources:** [.github/workflows/log-issue-events.yml:28-39]()

### Statsig Metadata Fields
| Metadata Key | Description |
|--------------|-------------|
| `repository` | The GitHub repository path [.github/workflows/log-issue-events.yml:33]() |
| `issue_number` | The number of the issue being checked [.github/workflows/log-issue-events.yml:32]() |
| `title` | The sanitized title of the issue [.github/workflows/log-issue-events.yml:34]() |
| `author` | The login handle of the issue author [.github/workflows/log-issue-events.yml:35]() |
| `created_at` | The ISO timestamp of issue creation [.github/workflows/log-issue-events.yml:36]() |

**Sources:** [.github/workflows/log-issue-events.yml:25-40]()

---

## Workflow Implementation Details

### Core Logging Workflow (`log-issue-events.yml`)

This workflow uses environment variables to pass GitHub context safely into a shell script to prevent injection attacks.

1. **Environment Mapping**: Maps `github.event.issue` properties to variables like `ISSUE_TITLE` and `AUTHOR` [.github/workflows/log-issue-events.yml:14-20]().
2. **Title Sanitization**: Uses `sed` to escape double quotes in the issue title: `sed "s/\"/\\\\\"/g"` [.github/workflows/log-issue-events.yml:34]().
3. **Transmission**: Uses `curl` to send a POST request with the `statsig-api-key` header [.github/workflows/log-issue-events.yml:25-27]().

### Auto-Close and Backfill Integration

- **Auto-Close ([scripts/auto-close-duplicates.ts]())**: Identifies issues with bot-generated "possible duplicate" comments that have no human activity for 3 days [scripts/auto-close-duplicates.ts:112-215](). It closes them with `state_reason: 'duplicate'` and applies the `duplicate` label [scripts/auto-close-duplicates.ts:73-82]().
- **Backfill ([scripts/backfill-duplicate-comments.ts]())**: Allows retroactive deduplication triggering for issues within a specified range [scripts/backfill-duplicate-comments.ts:92-115](). It triggers workflows via `triggerDedupeWorkflow()` using a `workflow_dispatch` call [scripts/backfill-duplicate-comments.ts:47-70]().

**Sources:** [.github/workflows/log-issue-events.yml:14-34](), [scripts/auto-close-duplicates.ts:73-215](), [scripts/backfill-duplicate-comments.ts:47-115]()

---

## Security & API Key Management

### Secret Storage
- `STATSIG_API_KEY`: Stored as a GitHub Actions secret and accessed via `${{ secrets.STATSIG_API_KEY }}` [.github/workflows/log-issue-events.yml:15](), [.github/workflows/auto-close-duplicates.yml:31]().
- `ISSUE_OPENED_DISPATCH_TOKEN` & `ISSUE_OPENED_DISPATCH_TARGET_REPO`: Stored as secrets and used for authenticating cross-repo `repository_dispatch` calls [.github/workflows/issue-opened-dispatch.yml:21-22]().

### Injection Prevention
The system implements a strict policy of using environment variables rather than direct string templating in shell scripts to prevent injection attacks:
- Values are assigned to environment variables [.github/workflows/log-issue-events.yml:14-20](), [.github/workflows/issue-opened-dispatch.yml:17-22]().
- In shell scripts, these variables are referenced safely (e.g., `"$ISSUE_TITLE"`) and sanitized using `sed` [.github/workflows/log-issue-events.yml:34]().

**Sources:** [.github/workflows/log-issue-events.yml:14-34](), [.github/workflows/issue-opened-dispatch.yml:17-22](), [.github/workflows/auto-close-duplicates.yml:31]()

---

## Implementation Sequence

The following sequence diagram shows the interaction between GitHub Actions triggers, internal automation scripts, Statsig, and external repository dispatches.

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions"
    participant DispatchWorkflow as ".github/workflows/issue-opened-dispatch.yml"
    participant AutoCloseScript as "scripts/auto-close-duplicates.ts"
    participant API as "Statsig Events API"
    participant ExtRepo as "External Repository"
    
    GH->>DispatchWorkflow: "issues: opened"
    DispatchWorkflow->>ExtRepo: "gh api repos/{TARGET_REPO}/dispatches"
    
    GH->>AutoCloseScript: "Run auto-close-duplicates.ts"
    AutoCloseScript->>GH: "PATCH issue state (closed)"
    
    rect "Closure Analytics"
        GH->>GH: "Trigger .github/workflows/log-issue-events.yml"
        GH->>API: "POST /v1/log_event (github_issue_closed)"
        API-->>GH: "HTTP 200/202 Response"
    end
```

**Sources:** [.github/workflows/log-issue-events.yml:25-40](), [.github/workflows/issue-opened-dispatch.yml:1-28](), [scripts/auto-close-duplicates.ts:73-97]()

---

# Page: Workflow Hardening & Egress Firewall

# Workflow Hardening & Egress Firewall

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/egress-firewall.yaml](.github/egress-firewall.yaml)
- [.github/scripts/check_workflow_hardening.py](.github/scripts/check_workflow_hardening.py)
- [.github/workflows/workflow-hardening.yml](.github/workflows/workflow-hardening.yml)
- [CLAUDE.md](CLAUDE.md)

</details>



This page details the security hardening infrastructure implemented in Claude Code to secure GitHub Actions workflows that execute Claude or interact with external services. This architecture combines static analysis via `[.github/scripts/check_workflow_hardening.py:1-339]()`, continuous integration enforcement via `[.github/workflows/workflow-hardening.yml:1-23]()`, network-level egress restrictions via `[.github/egress-firewall.yaml:1-28]`, and contributor guidelines documented in `[CLAUDE.md:1-40]()`.

---

## 1. Security Hardening Policy & Rules

Repository workflows that interact with Claude operate under strict containment rules defined in `[CLAUDE.md:5-24]()`. These guardrails prevent unauthorized network access and enforce automated safety reviews during CI runs:

1. **Egress-Firewall Runner**: Jobs calling Claude must execute on `ubuntu-24.04-firewall`, a specialized GitHub-hosted runner that filters outbound network traffic `[CLAUDE.md:10-12]()`.
2. **Network Allowlist**: Network egress is restricted by `[.github/egress-firewall.yaml:1-4]()` using `mode: enforce`, blocking all destinations except those explicitly required for API operations, package resolution, and dependency downloads `[CLAUDE.md:13-16]()`.
3. **Auto Permission Mode**: Steps running the Claude Code action (`anthropics/claude-code-action`) or local equivalents must pass `--permission-mode auto` in `claude_args` `[CLAUDE.md:17-19]()`. This ensures unapproved tool calls undergo safety checks using model versions supporting autonomous handling (`AUTO_MODE_MIN_VERSION = (4, 6)`) `[.github/scripts/check_workflow_hardening.py:20-22]()`.

Sources: `[CLAUDE.md:1-40]()`

---

## 2. Static Analysis Implementation (`check_workflow_hardening.py`)

The validation script `[.github/scripts/check_workflow_hardening.py:1-339]()` inspects GitHub Actions workflow configurations and firewall definitions to ensure they comply with repository security policies.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["workflow-hardening.yml"] --> B["check_workflow_hardening.py"]
        B --> C["load_yaml()"]
        C --> D["job_calls_claude()"]
        D --> E["permission_mode_problem()"]
        E --> F{"Valid Security Posture?"}
        F -- Yes --> G["Pass CI"]
        F -- No --> H["stop() ::error::"]
    end
    classDef default stroke:#333,fill:none;
```
*Figure 1: Static analysis execution flow mapping workflow files to core Python validation functions.*

### Key Functions and Data Flow

- **`load_yaml(path: pathlib.Path)`**: Parses workflow and firewall YAML documents. It attempts to use PyYAML, falling back to the `yq` CLI tool if PyYAML is absent `[.github/scripts/check_workflow_hardening.py:38-60]()`.
- **`job_calls_claude(job: dict)`**: Determines whether a workflow job invokes Claude by checking for the `ANTHROPIC_FEDERATION_RULE_ID` marker `[.github/scripts/check_workflow_hardening.py:17]`, analyzing step actions against `CLAUDE_ACTIONS` (`anthropics/claude-code-action`, `anthropics/claude-code-base-action`), or inspecting local actions with `claude_args` inputs `[.github/scripts/check_workflow_hardening.py:97-106]()`.
- **`permission_mode_problem(step: dict, exempt: bool, inherited_env: dict)`**: Validates that `claude_args` includes `--permission-mode auto`, explicitly rejects dangerous flags like `--dangerously-skip-permissions`, and ensures model configurations satisfy `AUTO_MODE_MIN_VERSION` `[.github/scripts/check_workflow_hardening.py:109-170]()`.

Sources: `[.github/scripts/check_workflow_hardening.py:1-170]()`

---

## 3. Workflow Enforcement (`workflow-hardening.yml`)

Automated validation runs on every pull request and on pushes to the `main` branch via `[.github/workflows/workflow-hardening.yml:3-9]()`. 

```mermaid
graph TD
    subgraph "CI Pipeline"
        J1["GitHub Actions Trigger (push/PR)"] --> J2["workflow-hardening.yml"]
        J2 --> J3["actions/checkout@v4"]
        J3 --> J4["check_workflow_hardening.py"]
    end
    classDef default stroke:#333,fill:none;
```
*Figure 2: Execution context for the `workflow-hardening` job invoking validation scripts.*

The workflow runs on a standard `ubuntu-latest` runner with minimal permissions (`contents: read`), checking out the repository and executing the hardening script `[.github/workflows/workflow-hardening.yml:10-23]()`. If any workflow breaks the policy rules and lacks a registered exemption in `EXEMPT_FROM_AUTO_MODE` or `EXEMPT_FROM_FIREWALL_RUNNER`, the script triggers `stop()` and fails the build `[.github/scripts/check_workflow_hardening.py:29-35]()`.

Sources: `[.github/workflows/workflow-hardening.yml:1-24]`, `[.github/scripts/check_workflow_hardening.py:29-35]()`

---

## 4. Egress Firewall Allowlist (`egress-firewall.yaml`)

Network egress for firewall runners is controlled by `[.github/egress-firewall.yaml:1-4]()`. The policy enforces a strict default-deny posture (`mode: enforce`) and permits only fully qualified domain names required for operation `[.github/egress-firewall.yaml:4-5]()`.

```yaml
mode: enforce
allow:
  - api.anthropic.com
  - api.github.com
  - claude.ai
  - downloads.claude.ai
  - release-assets.githubusercontent.com
  - registry.npmjs.org
  - azure.archive.ubuntu.com
  - archive.ubuntu.com
  - security.ubuntu.com
  - events.statsigapi.net
```

### Approved Categories
- **API Access**: `api.anthropic.com` for model requests and OIDC federation token exchanges `[.github/egress-firewall.yaml:6-8]()`.
- **Source Control**: `api.github.com` for GitHub API interactions performed by helper scripts and actions `[.github/egress-firewall.yaml:9-11]()`.
- **Binaries & Packages**: `claude.ai`, `downloads.claude.ai`, `release-assets.githubusercontent.com`, and `registry.npmjs.org` for tool installation and dependency management `[.github/egress-firewall.yaml:12-19]()`.
- **System Dependencies**: Ubuntu package mirrors (`azure.archive.ubuntu.com`, `archive.ubuntu.com`, `security.ubuntu.com`) for sandboxing tools like bubblewrap and socat `[.github/egress-firewall.yaml:20-25]()`.
- **Telemetry**: `events.statsigapi.net` for event logging and metrics `[.github/egress-firewall.yaml:26-27]()`.

Sources: `[.github/egress-firewall.yaml:1-27]()`

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/init-firewall.sh](.devcontainer/init-firewall.sh)
- [.gitattributes](.gitattributes)
- [.vscode/extensions.json](.vscode/extensions.json)
- [LICENSE.md](LICENSE.md)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and Scope

The Claude Code development environment provides a secure, isolated, and reproducible container-based setup for developing and testing Claude Code. The environment enforces network egress restrictions through a firewall, installs required tooling, configures VS Code extensions, and supports orchestration across backends. This page covers the overall architecture and configuration of the devcontainer setup and enterprise deployment mechanisms.

For detailed information about specific aspects of the environment, see:
- [DevContainer Configuration](#7.1) — Container structure, VS Code settings, and capability requirements.
- [Network Security & Firewall](#7.2) — Implementation of the `init-firewall.sh` script and domain whitelisting.
- [Container Orchestration](#7.3) — Scripts for running the environment across different container backends.
- [Enterprise MDM Deployment](#7.4) — Templates for fleet-wide policy enforcement via Jamf, Intune, and Group Policy.

Sources: [.devcontainer/devcontainer.json:1-57](), [.devcontainer/init-firewall.sh:1-136]()

## 7.1. DevContainer Configuration

The DevContainer environment is defined by `[.devcontainer/devcontainer.json:1-57]()` and built using `[.devcontainer/Dockerfile:1-91]()`. It provisions a Node.js 20 base image `[.devcontainer/Dockerfile:1]()` with essential developer utilities, `git-delta` `[.devcontainer/Dockerfile:51-55]`, and `zsh` configured via `zsh-in-docker` `[.devcontainer/Dockerfile:72-79]()`. 

Container capabilities are extended with `--cap-add=NET_ADMIN` and `--cap-add=NET_RAW` `[.devcontainer/devcontainer.json:12-15]()` to allow network firewall configuration at startup. The container automatically installs recommended VS Code extensions such as `anthropic.claude-code`, ESLint, Prettier, and GitLens `[.devcontainer/devcontainer.json:18-23]()`, `[.vscode/extensions.json:1-8]()`.

### DevContainer Tooling Architecture Diagram

```mermaid
graph TB
    subgraph "Code Entity Space"
        DevJSON[".devcontainer/devcontainer.json"]
        DkFile[".devcontainer/Dockerfile"]
        InitFW["init-firewall.sh"]
        ExtJSON[".vscode/extensions.json"]
    end
    
    subgraph "Container Environment"
        BaseNode["Node 20 Base Image"]
        GitDelta["git-delta 0.18.2"]
        ZshShell["zsh shell environment"]
        ClaudeCLI["@anthropic-ai/claude-code"]
    end
    
    DevJSON -->|"builds with args"| DkFile
    DevJSON -->|"invokes postStartCommand"| InitFW
    DevJSON -->|"recommends extensions"| ExtJSON
    DkFile -->|"installs"| BaseNode
    BaseNode -->|"downloads deb"| GitDelta
    BaseNode -->|"configures"| ZshShell
    BaseNode -->|"npm install -g"| ClaudeCLI
```

Sources: [.devcontainer/devcontainer.json:1-57](), [.devcontainer/Dockerfile:1-91](), [.vscode/extensions.json:1-8]()

For details on container structure, VS Code settings, capability requirements, and Dockerfile tooling, see [DevContainer Configuration](#7.1).

Sources: [.devcontainer/devcontainer.json:1-57](), [.devcontainer/Dockerfile:1-91]()

## 7.2. Network Security & Firewall

To ensure secure execution, the container executes `[.devcontainer/init-firewall.sh:1-136]()` via `postStartCommand` `[.devcontainer/devcontainer.json:55]()`. The script preserves Docker DNS rules `[.devcontainer/init-firewall.sh:5-25]()`, flushes existing iptables rules `[.devcontainer/init-firewall.sh:9-15]()`, and configures an `ipset` named `allowed-domains` `[.devcontainer/init-firewall.sh:41]()`.

The firewall dynamically populates the allowlist with GitHub IP ranges fetched from `https://api.github.com/meta` `[.devcontainer/init-firewall.sh:43-64]()` and resolved IPs for approved domains like `registry.npmjs.org`, `api.anthropic.com`, `sentry.io`, `statsig.com`, and Visual Studio Code marketplaces `[.devcontainer/init-firewall.sh:67-90]()`. It then sets default policies to `DROP` and rejects all unauthorized outbound traffic `[.devcontainer/init-firewall.sh:107-120]()`.

### Firewall Flow Diagram

```mermaid
graph TB
    subgraph "Code Entity Space"
        Script["init-firewall.sh"]
        IptablesCmd["iptables -P OUTPUT DROP"]
        IpsetCreate["ipset create allowed-domains"]
    end
    
    subgraph "Execution Pipeline"
        SaveDNS["Extract Docker DNS 127.0.0.11"]
        Flush["Flush iptables & ipset"]
        Populate["Fetch GitHub Meta & Resolve npm/Anthropic/Sentry"]
        ApplyPolicy["Enforce Default-Deny & ICMP Reject"]
    end
    
    Script --> SaveDNS
    SaveDNS --> Flush
    Flush --> IpsetCreate
    IpsetCreate --> Populate
    Populate --> IptablesCmd
    IptablesCmd --> ApplyPolicy
```

Sources: [.devcontainer/init-firewall.sh:1-136]()

For details on `init-firewall.sh`, `iptables`/`ipset` rules, and domain whitelisting, see [Network Security & Firewall](#7.2).

Sources: [.devcontainer/init-firewall.sh:1-136]()

## 7.3. Container Orchestration

Orchestration of the devcontainer across different host environments and backends (such as Docker or Podman) is supported by automation scripts. The PowerShell script `Script/run_devcontainer_claude_code.ps1` handles environment validation, container image building, volume mounting (`claude-code-bashhistory`, `claude-code-config`) `[.devcontainer/devcontainer.json:44-47]()`, and interactive session attachment.

For details on running the devcontainer with Docker or Podman, see [Container Orchestration](#7.3).

Sources: [.devcontainer/devcontainer.json:1-57](), [.devcontainer/Dockerfile:1-91]()

## 7.4. Enterprise MDM Deployment

For enterprise fleet management, Claude Code supports managed settings deployment through Mobile Device Management (MDM) platforms such as Jamf, Kandji, Microsoft Intune, and Windows Group Policy. Configurations are delivered via macOS `plist`/`mobileconfig` files, Windows ADMX/PowerShell scripts, and `managed-settings.json` files to enforce security baselines, restrict unauthorized tool execution, and control telemetry.

For details on enterprise MDM deployment templates and configuration files, see [Enterprise MDM Deployment](#7.4).

Sources: [.devcontainer/devcontainer.json:1-57]()

---

# Page: DevContainer Configuration

# DevContainer Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/init-firewall.sh](.devcontainer/init-firewall.sh)
- [.gitattributes](.gitattributes)
- [.vscode/extensions.json](.vscode/extensions.json)
- [LICENSE.md](LICENSE.md)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and Scope

This document details the DevContainer configuration that provides a secure, reproducible development environment for Claude Code. The configuration is defined in [.devcontainer/devcontainer.json:1-57]() and orchestrates container build, runtime capabilities, VS Code integration, and lifecycle hooks, backed by the container build specifications in [.devcontainer/Dockerfile:1-91]().

The primary goal of this configuration is to create a "Sandbox" environment where Claude Code can be developed and tested with restricted network access, persistent shell history/configuration, and consistent developer tooling.

---

## DevContainer Architecture

The architecture bridges the local development environment with a containerized workspace, ensuring that security policies (like the firewall) are applied before the environment is accessible.

Title: DevContainer Component Mapping
```mermaid
graph TB
    subgraph DevContainerJSON["devcontainer.json"]
        BuildConfig["build<br/>{dockerfile, args}"]
        RunArgs["runArgs<br/>[--cap-add=NET_ADMIN,<br/>--cap-add=NET_RAW]"]
        Customizations["customizations.vscode<br/>{extensions, settings}"]
        Mounts["mounts<br/>[bashhistory, config]"]
        ContainerEnv["containerEnv<br/>{NODE_OPTIONS,<br/>CLAUDE_CONFIG_DIR}"]
        PostStart["postStartCommand<br/>sudo init-firewall.sh"]
    end
    
    subgraph Container["Container Runtime"]
        NodeUser["remoteUser: node"]
        Workspace["/workspace<br/>bind mount"]
        HistoryVol["claude-code-bashhistory<br/>volume"]
        ConfigVol["claude-code-config<br/>volume"]
    end
    
    subgraph VSCode["VS Code Integration"]
        ClaudeExt["anthropic.claude-code"]
        ESLint["dbaeumer.vscode-eslint"]
        Prettier["esbenp.prettier-vscode"]
        GitLens["eamodio.gitlens"]
        EditorSettings["formatOnSave: true<br/>defaultFormatter: prettier"]
        TerminalSettings["defaultProfile: zsh"]
    end
    
    subgraph Lifecycle["Container Lifecycle"]
        Build["1. Build Phase<br/>Dockerfile execution"]
        Start["2. Start Phase<br/>Container creation"]
        PostStartExec["3. Post-Start<br/>init-firewall.sh"]
        WaitFor["4. Wait Phase<br/>waitFor: postStartCommand"]
    end
    
    BuildConfig --> Build
    RunArgs --> Start
    PostStart --> PostStartExec
    PostStartExec --> WaitFor
    
    Customizations --> ClaudeExt
    Customizations --> ESLint
    Customizations --> Prettier
    Customizations --> GitLens
    Customizations --> EditorSettings
    Customizations --> TerminalSettings
    
    Mounts --> HistoryVol
    Mounts --> ConfigVol
    ContainerEnv --> NodeUser
    
    Build --> NodeUser
    Start --> Workspace
```

Sources: [.devcontainer/devcontainer.json:1-57]()

---

## Container Configuration

### Build Configuration

The `build` section specifies the Dockerfile and build arguments used during the image creation phase:

| Property | Value | Purpose |
|----------|-------|---------|
| `dockerfile` | `"Dockerfile"` | Path to Dockerfile in `.devcontainer/` [.devcontainer/devcontainer.json:4]() |
| `args.TZ` | `"${localEnv:TZ:America/Los_Angeles}"` | Timezone from host or default [.devcontainer/devcontainer.json:6]() |
| `args.CLAUDE_CODE_VERSION` | `"latest"` | Version of `@anthropic-ai/claude-code` [.devcontainer/devcontainer.json:7]() |
| `args.GIT_DELTA_VERSION` | `"0.18.2"` | Version of `git-delta` diff tool [.devcontainer/devcontainer.json:8]() |
| `args.ZSH_IN_DOCKER_VERSION` | `"1.2.0"` | Version of zsh-in-docker setup [.devcontainer/devcontainer.json:9]() |

Sources: [.devcontainer/devcontainer.json:3-11]()

### Runtime Arguments and Capabilities

The container requires elevated network capabilities to configure the security firewall via `iptables` and `ipset`.

Title: Capability to System Mapping
```mermaid
graph LR
    RunArgs["runArgs"]
    NetAdmin["--cap-add=NET_ADMIN"]
    NetRaw["--cap-add=NET_RAW"]
    
    RunArgs --> NetAdmin
    RunArgs --> NetRaw
    
    NetAdmin --> IPTables["iptables commands<br/>in init-firewall.sh"]
    NetAdmin --> IPSet["ipset commands<br/>in init-firewall.sh"]
    NetRaw --> RawSockets["Raw socket ops<br/>for ICMP rejection"]
    
    IPTables --> Firewall[".devcontainer/init-firewall.sh"]
    IPSet --> Firewall
    RawSockets --> Firewall
```

- **`NET_ADMIN`**: Required for flushing `iptables` rules [.devcontainer/init-firewall.sh:9](), creating `ipset` tables [.devcontainer/init-firewall.sh:41](), and setting default packet policies to `DROP` [.devcontainer/init-firewall.sh:107-110]().
- **`NET_RAW`**: Required for the firewall to send ICMP rejection packets when blocking unauthorized outbound traffic [.devcontainer/init-firewall.sh:119]().

Sources: [.devcontainer/devcontainer.json:12-15](), [.devcontainer/init-firewall.sh:9-119]()

---

## Dockerfile Base Image & Tooling

The container build process is defined in [.devcontainer/Dockerfile:1-91]() and establishes a standardized environment based on Node.js 20.

### Base Image and System Packages
The container builds upon `node:20` [.devcontainer/Dockerfile:1]() and installs essential development utilities, network management packages, and shell environments via `apt-get` [.devcontainer/Dockerfile:9-28]():
- **Core Utilities**: `less`, `git`, `procps`, `sudo`, `unzip`, `gnupg2`, `nano`, `vim`, `man-db`
- **Shell & Navigation**: `zsh`, `fzf`
- **GitHub & CLI**: `gh` (GitHub CLI), `jq`
- **Networking & Firewall**: `iptables`, `ipset`, `iproute2`, `dnsutils`, `aggregate`

### Tooling and Integrations
1. **`git-delta` Integration**: Installs `git-delta` (version `0.18.2`) matching the architecture (`dpkg --print-architecture`) to provide syntax-highlighted git diffs [.devcontainer/Dockerfile:51-55]().
2. **Non-Root User Configuration**: Operates primarily under the unprivileged `node` user [.devcontainer/Dockerfile:34, 58] while allowing passwordless execution of the firewall initialization script via `sudoers` configuration [.devcontainer/Dockerfile:87-90]().
3. **Zsh and Powerlevel10k Setup**: Configures `zsh` as the default shell (`ENV SHELL=/bin/zsh`) [.devcontainer/Dockerfile:64]() using `zsh-in-docker` with the `git` and `fzf` plugins [.devcontainer/Dockerfile:71-79]().
4. **Global Package Installation**: Installs the `@anthropic-ai/claude-code` package globally under `/usr/local/share/npm-global` [.devcontainer/Dockerfile:61, 82]().

Sources: [.devcontainer/Dockerfile:1-91]()

---

## VS Code Integration

### Extensions

The DevContainer automatically recommends and installs VS Code extensions to maintain a consistent developer experience:

| Extension ID | Purpose |
|--------------|---------|
| `anthropic.claude-code` | Claude Code VS Code extension [.devcontainer/devcontainer.json:19]() |
| `dbaeumer.vscode-eslint` | Linting for TypeScript/JavaScript [.devcontainer/devcontainer.json:20]() |
| `esbenp.prettier-vscode` | Code formatting [.devcontainer/devcontainer.json:21]() |
| `eamodio.gitlens` | Advanced Git capabilities [.devcontainer/devcontainer.json:22]() |

These match the recommendations provided in the repository's extension metadata [.vscode/extensions.json:2-7]().

Sources: [.devcontainer/devcontainer.json:18-23](), [.vscode/extensions.json:2-7]()

### Editor and Terminal Settings

The configuration enforces strict formatting and linting rules on save:
- `editor.formatOnSave`: Set to `true` [.devcontainer/devcontainer.json:25]().
- `editor.defaultFormatter`: Set to `esbenp.prettier-vscode` [.devcontainer/devcontainer.json:26]().
- `editor.codeActionsOnSave`: Configured to run `source.fixAll.eslint` [.devcontainer/devcontainer.json:28]().
- `terminal.integrated.defaultProfile.linux`: Set to `zsh` [.devcontainer/devcontainer.json:30]().
- `terminal.integrated.profiles.linux`: Configures both `bash` and `zsh` terminal profiles [.devcontainer/devcontainer.json:31-39]().

Sources: [.devcontainer/devcontainer.json:24-40]()

---

## Persistence & Volume Mounts

To ensure a smooth development experience across container restarts, specific directories are persisted using named volumes and bind mounts.

| Mount Source | Target Path | Purpose |
|--------------|-------------|---------|
| `claude-code-bashhistory-${devcontainerId}` | `/commandhistory` | Persists shell history across sessions [.devcontainer/devcontainer.json:45]() |
| `claude-code-config-${devcontainerId}` | `/home/node/.claude` | Persists Claude settings and authentication state [.devcontainer/devcontainer.json:46]() |
| `${localWorkspaceFolder}` | `/workspace` | Bind mount for the source code repository [.devcontainer/devcontainer.json:53]() |

The `consistency=delegated` flag on the workspace mount [.devcontainer/devcontainer.json:53]() is used to improve file I/O performance on non-Linux hosts.

Sources: [.devcontainer/devcontainer.json:44-54]()

---

## Environment Variables

Key environment variables are injected to control the Node.js runtime and shell behavior:

- **`NODE_OPTIONS`**: Set to `--max-old-space-size=4096` [.devcontainer/devcontainer.json:49]() to provide sufficient memory headroom for the Claude Code agent and subagents.
- **`CLAUDE_CONFIG_DIR`**: Pointed to the persistent volume at `/home/node/.claude` [.devcontainer/devcontainer.json:50]().
- **`POWERLEVEL9K_DISABLE_GITSTATUS`**: Set to `true` [.devcontainer/devcontainer.json:51]() to prevent shell lag in large git repositories.

Sources: [.devcontainer/devcontainer.json:48-52]()

---

## Lifecycle Hooks: postStartCommand

The `postStartCommand` executes `sudo /usr/local/bin/init-firewall.sh` [.devcontainer/devcontainer.json:55](), acting as a critical security step that initializes the container's egress firewall before the developer environment is made available.

Title: Firewall Initialization Flow
```mermaid
sequenceDiagram
    participant DC as devcontainer.json
    participant FW as init-firewall.sh
    participant IP as iptables/ipset
    participant Net as External Network
    
    DC->>FW: Execute "sudo /usr/local/bin/init-firewall.sh"
    FW->>IP: iptables -F (Flush rules)
    FW->>IP: ipset create allowed-domains
    FW->>Net: curl https://api.github.com/meta
    Net-->>FW: GitHub IP Ranges
    FW->>IP: ipset add allowed-domains [IPs]
    FW->>IP: iptables -P OUTPUT DROP
    FW->>Net: Verify (curl example.com)
    Net--XFW: Blocked (Expected)
    FW-->>DC: Exit Status 0
    Note over DC: waitFor: postStartCommand completes
```

### Firewall Implementation Details
1. **Docker DNS Preservation**: The script extracts existing Docker DNS rules prior to flushing to maintain local container name resolution [.devcontainer/init-firewall.sh:6, 18-25]().
2. **Domain Whitelisting**: It resolves authorized domains (`registry.npmjs.org`, `api.anthropic.com`, `sentry.io`, `statsig.com`, `marketplace.visualstudio.com`, `vscode.blob.core.windows.net`, `update.code.visualstudio.com`) using `dig` and adds resolved IPs to the `allowed-domains` `ipset` [.devcontainer/init-firewall.sh:67-90]().
3. **GitHub Integration**: It fetches dynamic GitHub IP ranges via the `/meta` API endpoint and aggregates them into CIDR rules to ensure git operations function correctly [.devcontainer/init-firewall.sh:43-64]().
4. **Default Deny Policy**: After allowing established connections and whitelisted domains, it sets default `INPUT`, `FORWARD`, and `OUTPUT` policies to `DROP` [.devcontainer/init-firewall.sh:107-116]().
5. **Connectivity Verification**: The script explicitly tests blocked egress against `example.com` (expecting failure) and allowed egress against `api.github.com` (expecting success) before reporting success [.devcontainer/init-firewall.sh:123-136]().

The `waitFor: "postStartCommand"` property in `devcontainer.json` [.devcontainer/devcontainer.json:56]() ensures that VS Code does not open the workspace until this script has successfully finished execution.

Sources: [.devcontainer/devcontainer.json:55-56](), [.devcontainer/init-firewall.sh:1-136]()

---

# Page: Network Security & Firewall

# Network Security & Firewall

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/init-firewall.sh](.devcontainer/init-firewall.sh)
- [.gitattributes](.gitattributes)
- [.vscode/extensions.json](.vscode/extensions.json)
- [LICENSE.md](LICENSE.md)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose & Scope

This document describes the network security architecture implemented in Claude Code's DevContainer environment. The firewall system provides defense-in-depth isolation by restricting container network access to only explicitly allowed domains and services, preventing unauthorized outbound connections while maintaining necessary functionality.

The firewall is implemented through the `[.devcontainer/init-firewall.sh:1-136]()` script which configures `iptables` rules and uses `ipset` for efficient IP allowlisting. This system operates at the container level and is distinct from the Bash tool sandbox.

For general DevContainer configuration details, see [DevContainer Configuration](7.1). For container orchestration and startup procedures, see [Container Orchestration](7.4).

---

## Security Model Overview

The DevContainer firewall implements a **default-deny** network policy where all outbound traffic is blocked unless explicitly allowed. The security model consists of three layers:

1.  **Privilege escalation control**: Non-root `node` user with limited `sudo` access only for firewall initialization `[.devcontainer/Dockerfile:87-91]()`.
2.  **Network isolation**: `iptables` rules with default DROP policies `[.devcontainer/init-firewall.sh:107-110]()`.
3.  **Domain allowlisting**: `ipset` hash table containing permitted destination IPs `[.devcontainer/init-firewall.sh:41-41]()`.

### Firewall Initialization Flow

```mermaid
graph TB
    START["Container Startup"]
    SUDO["postStartCommand (sudo init-firewall.sh)"]
    
    subgraph "Phase 1: Setup & Docker DNS"
        LINE6["Extract DOCKER_DNS_RULES"]
        LINE9_15["iptables -F / ipset destroy"]
        LINE18_25["Restore Docker DNS Rules"]
    end
    
    subgraph "Phase 2: Essential Services"
        LINE29["Allow Outbound DNS (UDP 53)"]
        LINE33["Allow Outbound SSH (TCP 22)"]
        LINE37_38["Allow Loopback (lo)"]
    end
    
    subgraph "Phase 3: IPSet Population"
        LINE41["ipset create allowed-domains"]
        LINE44_64["Fetch & Aggregate GitHub IPs"]
        LINE66_91["Resolve & Add Domain IPs"]
    end
    
    subgraph "Phase 4: Policy Enforcement"
        LINE94_101["Detect HOST_NETWORK"]
        LINE103_104["Allow Host Network Traffic"]
        LINE107_110["Set Default Policy DROP"]
        LINE112_113["Allow ESTABLISHED/RELATED"]
        LINE116["Match ipset allowed-domains"]
        LINE119["REJECT remaining with ICMP"]
    end
    
    subgraph "Phase 5: Verification"
        LINE123["Test Blocked: example.com"]
        LINE131["Test Allowed: api.github.com"]
    end
    
    START --> SUDO
    SUDO --> LINE6
    LINE6 --> LINE9_15
    LINE9_15 --> LINE18_25
    LINE18_25 --> LINE29
    LINE29 --> LINE33
    LINE33 --> LINE37_38
    LINE37_38 --> LINE41
    LINE41 --> LINE44_64
    LINE44_64 --> LINE66_91
    LINE66_91 --> LINE94_101
    LINE94_101 --> LINE103_104
    LINE103_104 --> LINE107_110
    LINE107_110 --> LINE112_113
    LINE112_113 --> LINE116
    LINE116 --> LINE119
    LINE119 --> LINE123
    LINE123 --> LINE131
```

Sources: `[.devcontainer/init-firewall.sh:1-136]()`, `[.devcontainer/devcontainer.json:12-15]()`, `[.devcontainer/devcontainer.json:55-56]()`

---

## Allowed Domains & Services

The firewall permits outbound connections to specific service categories. These domains are hard-coded in the script and resolved via DNS at container startup.

| Category | Domains | Purpose | Script Lines |
| :--- | :--- | :--- | :--- |
| **GitHub** | Dynamic IP ranges from `api.github.com/meta` | Repository operations, CLI, API access | `[.devcontainer/init-firewall.sh:44-64]()` |
| **npm Registry** | `registry.npmjs.org` | Package installation | `[.devcontainer/init-firewall.sh:68-68]()` |
| **Anthropic API** | `api.anthropic.com` | Claude model inference | `[.devcontainer/init-firewall.sh:69-69]()` |
| **Telemetry** | `sentry.io`, `statsig.com` | Error reporting and analytics | `[.devcontainer/init-firewall.sh:70-71]()` |
| **VS Code** | `marketplace.visualstudio.com`, `vscode.blob.core.windows.net`, `update.code.visualstudio.com` | Extensions and updates | `[.devcontainer/init-firewall.sh:72-74]()` |

### Domain Resolution Method

```mermaid
graph LR
    LIST["Domain List (Lines 67-74)"]
    DIG["dig +noall +answer A"]
    AWK["awk extract IP"]
    REGEX["Regex Validate IP"]
    ADD["ipset add allowed-domains"]
    
    LIST --> DIG
    DIG --> AWK
    AWK --> REGEX
    REGEX -->|Valid| ADD
    REGEX -->|Invalid| EXIT["exit 1"]
```

Sources: `[.devcontainer/init-firewall.sh:67-91]()`

---

## Firewall Initialization Process

### Container Capabilities

The DevContainer requires elevated Linux capabilities to manipulate network rules, specified in `devcontainer.json` `[.devcontainer/devcontainer.json:12-15]()`:

| Capability | Required For |
| :--- | :--- |
| `NET_ADMIN` | `iptables`, `ipset`, and `ip route` configuration. |
| `NET_RAW` | State tracking (`ESTABLISHED`) and ICMP rejection packets. |

### Container Startup Lifecycle

The firewall is initialized via the `postStartCommand` `[.devcontainer/devcontainer.json:55-55]()` in `[.devcontainer/devcontainer.json]`. The `waitFor` directive ensures the environment is not accessible until the firewall is active `[.devcontainer/devcontainer.json:56-56]()`.

```mermaid
graph LR
    DOCKER["Docker Engine"]
    START["Container Start"]
    POST["postStartCommand"]
    SCRIPT["init-firewall.sh"]
    READY["Container Ready"]
    
    DOCKER --> START
    START --> POST
    POST --> SCRIPT
    SCRIPT -->|Success| READY
    SCRIPT -->|Failure| ERR["Startup Failed"]
```

Sources: `[.devcontainer/devcontainer.json:55-56]()`

---

## Docker DNS Preservation

Docker injects NAT rules for its internal DNS resolver at `127.0.0.11`. These must be captured before flushing `iptables` and restored afterward to maintain internal name resolution.

1.  **Extraction**: `iptables-save -t nat | grep "127.0.0.11"` `[.devcontainer/init-firewall.sh:6-6]()`.
2.  **Restoration**: Rules are piped back into `iptables -t nat` after the flush `[.devcontainer/init-firewall.sh:18-25]()`.

Sources: `[.devcontainer/init-firewall.sh:5-25]()`

---

## IP Address Resolution & ipset Population

### GitHub IP Range Aggregation

GitHub's meta API provides multiple IP arrays (`web`, `api`, `git`). The script combines these and uses the `aggregate` tool to minimize the number of CIDR entries `[.devcontainer/init-firewall.sh:64-64]()`.

```mermaid
graph TB
    API["https://api.github.com/meta"]
    JQ["jq -r '(.web + .api + .git)[]'"]
    AGG["aggregate -q"]
    IPSET["ipset add allowed-domains"]
    
    API --> JQ
    JQ --> AGG
    AGG --> IPSET
```

Sources: `[.devcontainer/init-firewall.sh:43-64]()`

---

## iptables Rule Architecture

### Rule Configuration Phases

1.  **Pre-Policy Basic Rules**: Allows DNS (port 53), SSH (port 22), and loopback (`lo`) interface traffic `[.devcontainer/init-firewall.sh:27-38]()`.
2.  **Host Network Detection**: Detects the host gateway via `ip route` and allows traffic to the host network (e.g., for port forwarding) `[.devcontainer/init-firewall.sh:92-105]()`.
3.  **Default DROP Policy**: Sets `INPUT`, `FORWARD`, and `OUTPUT` chains to `DROP` `[.devcontainer/init-firewall.sh:107-110]()`.
4.  **Stateful Tracking**: Allows `ESTABLISHED` and `RELATED` packets to ensure response traffic returns correctly `[.devcontainer/init-firewall.sh:112-113]()`.
5.  **Allowlist Matching**: Matches outbound destination IPs against the `allowed-domains` ipset `[.devcontainer/init-firewall.sh:116-116]()`.
6.  **Explicit Rejection**: Rejects any remaining outbound traffic with `icmp-admin-prohibited` `[.devcontainer/init-firewall.sh:119-119]()`.

Sources: `[.devcontainer/init-firewall.sh:27-120]()`

---

## Verification & Testing

The script performs two functional tests before exiting:

```mermaid
graph TB
    COMPLETE["Rules Applied"]
    
    subgraph "Test 1: Blocked Domain"
        LINE123["curl example.com"]
        CHECK1{"Succeeds?"}
        LINE125["Fail (Security Breach)"]
        PASS1["Negative Test Passed"]
    end
    
    subgraph "Test 2: Allowed Domain"
        LINE131["curl api.github.com/zen"]
        CHECK2{"Succeeds?"}
        LINE133["Fail (Broken Access)"]
        PASS2["Positive Test Passed"]
    end
    
    COMPLETE --> LINE123
    LINE123 --> CHECK1
    CHECK1 -->|Yes| LINE125
    CHECK1 -->|No| PASS1
    PASS1 --> LINE131
    LINE131 --> CHECK2
    CHECK2 -->|No| LINE133
    CHECK2 -->|Yes| PASS2
```

Sources: `[.devcontainer/init-firewall.sh:122-136]()`

---

## Error Handling & Safety

The script uses strict bash settings: `set -euo pipefail` `[.devcontainer/init-firewall.sh:2-2]()`.

### Validation Checkpoints
*   **GitHub API**: Exits if the IP meta response is empty or missing required fields `[.devcontainer/init-firewall.sh:46-54]()`.
*   **DNS Resolution**: Exits if any mandatory domain fails to resolve to a valid IP `[.devcontainer/init-firewall.sh:77-90]()`.
*   **Host Detection**: Exits if the default route cannot be determined `[.devcontainer/init-firewall.sh:94-97]()`.

Sources: `[.devcontainer/init-firewall.sh:2-98]()`

---

# Page: Container Orchestration

# Container Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Script/run_devcontainer_claude_code.ps1](Script/run_devcontainer_claude_code.ps1)

</details>



The `run_devcontainer_claude_code.ps1` script automates the complete DevContainer lifecycle across Docker and Podman container runtimes on Windows [Script/run_devcontainer_claude_code.ps1:1-152](). Located at `Script/run_devcontainer_claude_code.ps1`, it provides a single entry point for backend initialization, container creation, and interactive session establishment [Script/run_devcontainer_claude_code.ps1:5-8]().

**Orchestration Capabilities:**
- **Backend Abstraction**: Unified PowerShell interface over `docker` and `podman` CLI commands via the `[Parameter(Mandatory=$true)] [ValidateSet('docker','podman')] [string]$Backend` parameter [Script/run_devcontainer_claude_code.ps1:30-34]().
- **Podman Machine Management**: Automated `claudeVM` initialization, startup, and connection configuration [Script/run_devcontainer_claude_code.ps1:60-91]().
- **Label-Based Discovery**: Container identification via `devcontainer.local_folder` label filtering [Script/run_devcontainer_claude_code.ps1:121-138]().
- **Interactive Session**: Automatic `claude` CLI launch followed by a persistent `zsh` shell via `$Backend exec` [Script/run_devcontainer_claude_code.ps1:140-149]().

Sources: [Script/run_devcontainer_claude_code.ps1:1-27]()

## Orchestration Architecture

The `run_devcontainer_claude_code.ps1` script orchestrates the complete container lifecycle, abstracting backend-specific initialization and providing a unified entry point for both Docker and Podman runtimes [Script/run_devcontainer_claude_code.ps1:1-152]().

**Orchestration Layers:**

| Layer | Components | Backend Dependencies |
|-------|------------|---------------------|
| **Command Validation** | `Get-Command` checks for `docker`/`podman` and `devcontainer` | PowerShell cmdlets [Script/run_devcontainer_claude_code.ps1:40-56]() |
| **Runtime Initialization** | Docker daemon health check OR Podman machine lifecycle | `docker info` [Script/run_devcontainer_claude_code.ps1:98]() OR `podman machine` [Script/run_devcontainer_claude_code.ps1:66-76]() |
| **Container Lifecycle** | `devcontainer up` invocation with backend-specific flags | `devcontainer` CLI [Script/run_devcontainer_claude_code.ps1:107-119]() |
| **Container Discovery** | Label-based filtering using `devcontainer.local_folder` | `$Backend ps` with label filters [Script/run_devcontainer_claude_code.ps1:126]() |
| **Session Establishment** | Interactive `zsh` with `claude` autostart | `$Backend exec` with `-it` flags [Script/run_devcontainer_claude_code.ps1:143]() |

### System Orchestration Flow

```mermaid
graph TB
    subgraph "User_Interaction"
        A["run_devcontainer_claude_code.ps1 -Backend"]
    end

    subgraph "Script_Execution_run_devcontainer_claude_code_ps1"
        B["Param_Backend"]
        C["Prerequisite_Check"]
        D["Backend_Initialization"]
        E["devcontainer up"]
        F["Find_Container_ID"]
        G["zsh_claude_exec"]
    end

    subgraph "External_Tools"
        H["Get-Command"]
        I["podman machine init/start"]
        J["docker info"]
        K["devcontainer CLI"]
        L["backend ps"]
        M["backend exec"]
    end

    A --> B
    B --> C
    C --> H
    H -- "Success" --> D

    D -- "Backend_eq_podman" --> I
    D -- "Backend_eq_docker" --> J

    I -- "Started" --> E
    J -- "Running" --> E

    E --> K
    K -- "Up" --> F

    F --> L
    L -- "ContainerID" --> G

    G --> M
    M -- "Interactive Session" --> Container["DevContainer"]
```

**Diagram: Orchestration Flow with PowerShell Variables and Commands**

The script implements a five-stage pipeline with backend-specific branching. All nodes reference actual PowerShell variables (`$Backend`, `$arguments`, `$currentFolder`, `$containerId`) and external commands (`docker`/`podman`, `devcontainer`) invoked via the script [Script/run_devcontainer_claude_code.ps1:30-152]().

Sources: [Script/run_devcontainer_claude_code.ps1:30-152]()

## Prerequisites Validation

The script validates required external commands before executing any container operations [Script/run_devcontainer_claude_code.ps1:40-56]():

| Command | Purpose | Check Method | Failure Behavior |
|---------|---------|--------------|------------------|
| `docker` or `podman` | Container runtime (value of `$Backend` parameter) [Script/run_devcontainer_claude_code.ps1:30-34]() | `Get-Command $Backend -ErrorAction SilentlyContinue` [Script/run_devcontainer_claude_code.ps1:43]() | `Write-Error`, `exit 1` [Script/run_devcontainer_claude_code.ps1:53-55]() |
| `devcontainer` | DevContainer CLI (@devcontainers/cli package) | `Get-Command devcontainer -ErrorAction SilentlyContinue` [Script/run_devcontainer_claude_code.ps1:47]() | `Write-Error`, `exit 1` [Script/run_devcontainer_claude_code.ps1:53-55]() |

**Validation Logic:**

```powershell
if (-not (Get-Command $Backend -ErrorAction SilentlyContinue)) {
    throw "Required command '$($Backend)' not found."
}
if (-not (Get-Command devcontainer -ErrorAction SilentlyContinue)) {
    throw "Required command 'devcontainer' not found."
}
```

The `Get-Command` cmdlet with `-ErrorAction SilentlyContinue` returns `$null` if the command is not found in the PATH. The script catches exceptions via a surrounding `try-catch` block [Script/run_devcontainer_claude_code.ps1:42-56]() and terminates with `exit 1` [Script/run_devcontainer_claude_code.ps1:55]().

Sources: [Script/run_devcontainer_claude_code.ps1:40-56]()

## Backend-Specific Initialization

### Docker Backend: Daemon Health Check

For Docker, the script executes a single validation command [Script/run_devcontainer_claude_code.ps1:98]():

```powershell
docker info | Out-Null
```

The `docker info` command queries the Docker daemon for system information [Script/run_devcontainer_claude_code.ps1:98](). Success indicates that Docker Desktop is running and the CLI can communicate with the daemon.

**Failure Handling:**
If `docker info` fails, the script catches the error and terminates [Script/run_devcontainer_claude_code.ps1:100-104]().

Sources: [Script/run_devcontainer_claude_code.ps1:92-105]()

### Podman Backend: claudeVM Machine Lifecycle

Podman on Windows requires a Linux VM to run containers. The script manages a named machine `claudeVM` [Script/run_devcontainer_claude_code.ps1:64]():

```mermaid
graph TD
    subgraph "Podman_Machine_Management"
        A["podman machine init claudeVM"] --> B["Machine Initialized Check"]
        B -- "Exists" --> C["podman machine start claudeVM -q"]
        C --> D["Machine Started Check"]
        D -- "Running" --> E["podman system connection default claudeVM"]
        E --> F["Connection Set Check"]
        F -- "Complete" --> G["Continue Script Execution"]
    end

    subgraph "Error_Handling"
        B -- "Error" --> H["exit 1"]
        D -- "Error" --> H
        F -- "Warning" --> G
    end
```

**Diagram: claudeVM Machine Lifecycle Management**

| Step | Command | Purpose | Error Handling |
|------|---------|---------|----------------|
| 1a | `podman machine init claudeVM` [Script/run_devcontainer_claude_code.ps1:66]() | Create Podman VM if not exists | Exit on failure (code 1) [Script/run_devcontainer_claude_code.ps1:68-71]() |
| 1b | `podman machine start claudeVM -q` [Script/run_devcontainer_claude_code.ps1:76]() | Start the VM (quiet mode) | Exit on failure (code 1) [Script/run_devcontainer_claude_code.ps1:78-81]() |
| 2 | `podman system connection default claudeVM` [Script/run_devcontainer_claude_code.ps1:86]() | Set as default connection | Warning only (non-fatal) [Script/run_devcontainer_claude_code.ps1:88-90]() |

Sources: [Script/run_devcontainer_claude_code.ps1:60-91]()

## DevContainer Startup Process

After backend initialization, the script invokes the `devcontainer` CLI [Script/run_devcontainer_claude_code.ps1:107-119]():

```powershell
$arguments = @('up', '--workspace-folder', '.')
if ($Backend -eq 'podman') {
    $arguments += '--docker-path', 'podman'
}
& devcontainer @arguments
```

**Argument Construction:**
The script builds the `$arguments` array [Script/run_devcontainer_claude_code.ps1:110-114](). The `--docker-path podman` flag [Script/run_devcontainer_claude_code.ps1:112]() instructs the `devcontainer` CLI to substitute `podman` for internal `docker` calls.

Sources: [Script/run_devcontainer_claude_code.ps1:107-119]()

## Container Discovery and Connection

### Container Discovery via Labels

The script retrieves the current directory path and uses it as a label filter to find the running container ID [Script/run_devcontainer_claude_code.ps1:123-126]():

```powershell
$currentFolder = (Get-Location).Path
$containerId = (& $Backend ps --filter "label=devcontainer.local_folder=$currentFolder" --format '{{.ID}}').Trim()
```

### Discovery Logic

```mermaid
graph LR
    subgraph "Container_Label_Discovery"
        A["Get-Location"] --> B["$currentFolder"]
        B --> C["backend ps --filter label=devcontainer.local_folder"]
        C --> D["$containerId"]
    end

    subgraph "DevContainer_CLI_Action"
        E["devcontainer up"] --> F["Apply devcontainer.local_folder Label"]
        F -- "Folder Path" --> B
    end
```

**Diagram: Label-Based Container Identification**

Sources: [Script/run_devcontainer_claude_code.ps1:121-138]()

### Interactive Shell Connection

The script establishes an interactive session by executing a compound command inside the container [Script/run_devcontainer_claude_code.ps1:143]():

```powershell
& $Backend exec -it $containerId zsh -c 'claude; exec zsh'
```

1. **`claude`**: Launches the Claude Code REPL [Script/run_devcontainer_claude_code.ps1:143]().
2. **`exec zsh`**: Replaces the shell process with a fresh `zsh` instance upon exit of the `claude` command [Script/run_devcontainer_claude_code.ps1:143]().

Sources: [Script/run_devcontainer_claude_code.ps1:140-149]()

## Error Handling Strategy

The script wraps all external command invocations in `try-catch` blocks for consistent error handling [Script/run_devcontainer_claude_code.ps1:42-56](), [Script/run_devcontainer_claude_code.ps1:109-119](), [Script/run_devcontainer_claude_code.ps1:142-149]().

| Pattern Element | Implementation |
|-----------------|----------------|
| **Exception Capture** | `try { ... } catch { ... }` blocks |
| **Contextual Messages** | `Write-Error "Failed to <operation>: $($_.Exception.Message)"` |
| **Fatal Exit** | `exit 1` terminates script immediately |
| **Non-Fatal Warning** | `Write-Warning` continues execution (used for Podman connection) [Script/run_devcontainer_claude_code.ps1:89]() |

Sources: [Script/run_devcontainer_claude_code.ps1:42-149]()

## End-to-End Orchestration Sequence

```mermaid
sequenceDiagram
    participant User
    participant Script as "run_devcontainer_claude_code.ps1"
    participant Backend as "docker / podman"
    participant DevCLI as "devcontainer CLI"
    participant Container as "DevContainer"
    
    User->>Script: "run_devcontainer_claude_code.ps1 -Backend"
    
    Script->>Script: "Get-Command check"
    
    alt Backend_eq_podman
        Script->>Backend: "podman machine init claudeVM"
        Script->>Backend: "podman machine start claudeVM -q"
        Script->>Backend: "podman system connection default claudeVM"
    else Backend_eq_docker
        Script->>Backend: "docker info"
    end
    
    Script->>DevCLI: "devcontainer up --workspace-folder ."
    DevCLI->>Backend: "Build and Start Container"
    
    Script->>Backend: "backend ps --filter label=devcontainer.local_folder"
    Backend-->>Script: "$containerId"
    
    Script->>Backend: "backend exec -it $containerId zsh"
    Backend->>Container: "Interactive Session (claude; exec zsh)"
```

**Diagram: Complete Orchestration Sequence**

Sources: [Script/run_devcontainer_claude_code.ps1:1-152]()

## Project Structure Requirements

The script must be executed from the project root directory [Script/run_devcontainer_claude_code.ps1:7-8](). It expects this structure [Script/run_devcontainer_claude_code.ps1:22-27]():

```
Project/
├── .devcontainer/
└── Script/
    └── run_devcontainer_claude_code.ps1
```

Sources: [Script/run_devcontainer_claude_code.ps1:22-27]()

---

# Page: Enterprise MDM Deployment

# Enterprise MDM Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mdm/README.md](examples/mdm/README.md)
- [examples/mdm/macos/com.anthropic.claudecode.mobileconfig](examples/mdm/macos/com.anthropic.claudecode.mobileconfig)
- [examples/mdm/macos/com.anthropic.claudecode.plist](examples/mdm/macos/com.anthropic.claudecode.plist)
- [examples/mdm/managed-settings.json](examples/mdm/managed-settings.json)
- [examples/mdm/windows/ClaudeCode.admx](examples/mdm/windows/ClaudeCode.admx)
- [examples/mdm/windows/Set-ClaudeCodePolicy.ps1](examples/mdm/windows/Set-ClaudeCodePolicy.ps1)
- [examples/mdm/windows/en-US/ClaudeCode.adml](examples/mdm/windows/en-US/ClaudeCode.adml)
- [examples/settings/README-hipaa.md](examples/settings/README-hipaa.md)
- [examples/settings/README.md](examples/settings/README.md)
- [examples/settings/managed-mcp-hipaa.json](examples/settings/managed-mcp-hipaa.json)
- [examples/settings/settings-hipaa.json](examples/settings/settings-hipaa.json)

</details>



This page provides technical documentation for deploying Claude Code across an enterprise fleet using Mobile Device Management (MDM) solutions. It covers the configuration of managed settings for macOS (Jamf, Kandji/Iru) and Windows (Intune, Group Policy) to enforce security policies, organizational standards, and restricted environments such as HIPAA-ready deployments.

Sources: [examples/mdm/README.md:1-7](), [examples/settings/README.md:1-6]()

---

## Overview and Policy Precedence

Claude Code supports a hierarchical configuration model where enterprise-managed settings occupy the highest level of precedence. Settings defined via MDM cannot be overridden by users in their local `settings.json` or project-level `settings.local.json` files [examples/mdm/README.md:23-24]().

### Data Flow for Managed Settings

The following diagram illustrates how configuration is ingested from various OS-specific sources into the Claude Code runtime and maps them to internal code entities.

**Managed Configuration Ingestion**
```mermaid
graph TD
    subgraph "OS_Configuration_Sources"
        A["com.anthropic.claudecode.plist"]
        B["ClaudeCode.admx"]
        C["managed-settings.json"]
    end

    subgraph "Code_Entity_Space"
        D["SettingsProvider"]
        E["ConfigMerger"]
        F["ActiveRuntimePolicy"]
    end

    A -->|"Domain: com.anthropic.claudecode"| D
    B -->|"Key: HKLM\\SOFTWARE\\Policies\\ClaudeCode\\Settings"| D
    C -->|"Path: /etc/claudecode/ or C:\\Program Files\\ClaudeCode\\"| D
    
    D --> E
    E -->|"HighestPrecedence"| F
```
Sources: [examples/mdm/README.md:13-24](), [examples/mdm/windows/ClaudeCode.admx:15-20]()

---

## macOS Deployment (Jamf, Kandji, Iru)

On macOS, Claude Code reads managed settings from the `com.anthropic.claudecode` preference domain. This is typically achieved by deploying a `.plist` or a `.mobileconfig` profile.

### Custom Settings (PLIST)
For MDMs like Jamf Pro or Kandji (Iru) that support "Custom Settings" payloads, use a Property List (`.plist`) file.

*   **Preference Domain**: `com.anthropic.claudecode` [examples/mdm/README.md:16-16]()
*   **Key File**: `examples/mdm/macos/com.anthropic.claudecode.plist` [examples/mdm/macos/com.anthropic.claudecode.plist:1-11]()

### Configuration Profiles (mobileconfig)
For local testing or MDMs requiring a full profile, the `mobileconfig` format wraps the preference dictionary in a system-scoped payload [examples/mdm/macos/com.anthropic.claudecode.mobileconfig:1-18]().

| Key | Value | Description |
| :--- | :--- | :--- |
| `PayloadType` | `com.apple.ManagedClient.preferences` | Identifies this as a managed preference payload [examples/mdm/macos/com.anthropic.claudecode.mobileconfig:28-29]() |
| `PayloadScope` | `System` | Ensures the policy applies to all users on the device [examples/mdm/macos/com.anthropic.claudecode.mobileconfig:13-14]() |
| `mcx_preference_settings` | Dictionary | Contains the actual JSON-structured settings [examples/mdm/macos/com.anthropic.claudecode.mobileconfig:41-48]() |

Sources: [examples/mdm/README.md:16-17](), [examples/mdm/macos/com.anthropic.claudecode.plist:1-11](), [examples/mdm/macos/com.anthropic.claudecode.mobileconfig:1-56]()

---

## Windows Deployment (Intune, Group Policy)

Windows deployments support two primary methods: direct file deployment via PowerShell or registry-based policy via ADMX templates.

### Method 1: ADMX Templates (GPO / Intune Import)
The ADMX template allows administrators to manage Claude Code via the Group Policy Management Editor or Intune "Import ADMX" feature.

*   **Registry Key**: `HKLM\SOFTWARE\Policies\ClaudeCode` [examples/mdm/windows/ClaudeCode.admx:20-20]()
*   **Registry Value**: `Settings` (REG_SZ) [examples/mdm/windows/ClaudeCode.admx:24-24]()
*   **Data Format**: A single-line JSON string containing the configuration [examples/mdm/windows/en-US/ClaudeCode.adml:12-17]()

### Method 2: PowerShell Script (Intune Platform Scripts)
Administrators can deploy the `Set-ClaudeCodePolicy.ps1` script to write a `managed-settings.json` file directly to the protected program directory.

*   **Target Path**: `C:\Program Files\ClaudeCode\managed-settings.json` [examples/mdm/windows/Set-ClaudeCodePolicy.ps1:15-26]()
*   **Execution Requirement**: Must run as `SYSTEM` (Logged on credentials: No) in a 64-bit PowerShell host [examples/mdm/windows/Set-ClaudeCodePolicy.ps1:4-6]()

**Windows Policy Entity Mapping**
```mermaid
graph LR
    subgraph "Administrative_Templates"
        ADMX["ClaudeCode.admx"]
        ADML["ClaudeCode.adml"]
        PS["Set-ClaudeCodePolicy.ps1"]
    end

    subgraph "Windows_Registry_And_Files"
        HKLM["HKLM\\SOFTWARE\\Policies\\ClaudeCode"]
        VAL["Settings (REG_SZ)"]
        JSON["C:\\Program Files\\ClaudeCode\\managed-settings.json"]
    end

    subgraph "Code_Entity_Space"
        LOADER["ManagedSettingsLoader"]
    end

    ADMX -->|DefinesStructure| HKLM
    ADML -->|UIStrings| ADMX
    PS -->|WritesFile| JSON
    HKLM --> VAL
    VAL -->|ReadAtStartup| LOADER
    JSON -->|ReadAtStartup| LOADER
```
Sources: [examples/mdm/windows/ClaudeCode.admx:1-28](), [examples/mdm/windows/en-US/ClaudeCode.adml:1-31](), [examples/mdm/windows/Set-ClaudeCodePolicy.ps1:1-28]()

---

## Managed Settings Profiles & Advanced Security

Organization-wide deployments can utilize predefined configuration profiles located in `examples/settings/` to enforce specific security postures [examples/settings/README.md:1-5]().

### Security Profiles Comparison

| Setting File | Purpose & Enforcement Highlights |
| :--- | :--- |
| [`settings-lax.json`](../../examples/settings/settings-lax.json) | Disables bypass permissions mode and restricts plugin marketplaces [examples/settings/README.md:13-16]() |
| [`settings-strict.json`](../../examples/settings/settings-strict.json) | Enforces strict controls: disables bypass permissions, forces `ask` for Bash, blocks web search/fetch tools, restricts plugins and hooks to managed sources only [examples/settings/README.md:13-20](), [examples/settings/settings-strict.json:1-28]() |
| [`settings-bash-sandbox.json`](../../examples/settings/settings-bash-sandbox.json) | Forces the Bash tool to run inside an isolated sandbox environment with strict network boundaries [examples/settings/README.md:13-21](), [examples/settings/settings-bash-sandbox.json:1-18]() |
| [`settings-hipaa.json`](../../examples/settings/settings-hipaa.json) | Enforces strict HIPAA-ready constraints: forces specific org UUIDs, disables remote control, denies access to sensitive local credential paths and environment variables, sets data retention limits [examples/settings/README-hipaa.md:1-74](), [examples/settings/settings-hipaa.json:1-152]() |

Sources: [examples/settings/README.md:1-39](), [examples/settings/README-hipaa.md:1-74]()

---

## Implementation Checklist

1.  **Select Target**: Determine if you are deploying via file (`managed-settings.json`) or OS native policy (Registry/Plist) [examples/mdm/README.md:13-19]().
2.  **Choose Security Profile**: Review baseline, strict, sandboxed, or HIPAA-ready templates under `examples/settings/` [examples/settings/README.md:13-35]().
3.  **Generate UUIDs**: If using `.mobileconfig`, generate unique `PayloadUUID` values using `uuidgen` [examples/mdm/README.md:22-22]().
4.  **Validate JSON**: Ensure the configuration string is valid JSON; Windows ADMX requires a single-line string [examples/mdm/windows/en-US/ClaudeCode.adml:14-17]().
5.  **Verification**: Run `claude /status` on a managed machine. The output should list the source under **Setting sources** — e.g., `Enterprise managed settings (plist)` on macOS or `Enterprise managed settings (HKLM)` on Windows [examples/mdm/README.md:23-23]().

Sources: [examples/mdm/README.md:1-28](), [examples/settings/README.md:1-39]()

---

# Page: Claude Gateway

# Claude Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gateway/aws/.dockerignore](examples/gateway/aws/.dockerignore)
- [examples/gateway/aws/.gitignore](examples/gateway/aws/.gitignore)
- [examples/gateway/aws/Dockerfile](examples/gateway/aws/Dockerfile)
- [examples/gateway/aws/README.md](examples/gateway/aws/README.md)
- [examples/gateway/aws/gateway.yaml.example](examples/gateway/aws/gateway.yaml.example)
- [examples/gateway/aws/setup.sh](examples/gateway/aws/setup.sh)
- [examples/gateway/aws/terraform/.gitignore](examples/gateway/aws/terraform/.gitignore)
- [examples/gateway/aws/terraform/README.md](examples/gateway/aws/terraform/README.md)
- [examples/gateway/aws/terraform/main.tf](examples/gateway/aws/terraform/main.tf)
- [examples/gateway/aws/terraform/outputs.tf](examples/gateway/aws/terraform/outputs.tf)
- [examples/gateway/aws/terraform/terraform.tfvars.example](examples/gateway/aws/terraform/terraform.tfvars.example)
- [examples/gateway/gcp/README.md](examples/gateway/gcp/README.md)
- [examples/gateway/gcp/gateway.yaml.example](examples/gateway/gcp/gateway.yaml.example)
- [examples/gateway/gcp/setup.sh](examples/gateway/gcp/setup.sh)
- [examples/gateway/gcp/terraform/main.tf](examples/gateway/gcp/terraform/main.tf)
- [examples/gateway/gcp/terraform/variables.tf](examples/gateway/gcp/terraform/variables.tf)

</details>



### Purpose and Scope
This page serves as the reference architecture overview for the `claude gateway` subcommand, which acts as an enterprise-grade proxy between Claude Code clients and upstream LLM providers such as Google Cloud's Vertex AI (Agent Platform) and Amazon Bedrock [examples/gateway/aws/Dockerfile:67-67](), [examples/gateway/aws/README.md:3-5](). As a parent page, it provides a high-level architectural summary of session management, OIDC authentication, role-based access control (RBAC), and deployment patterns. For deep technical implementation details, refer to the child pages covering GCP and AWS deployment guides and Terraform provisioning.

---

### High-Level Architecture

The gateway is packaged directly inside the standard Claude Code binary [examples/gateway/aws/Dockerfile:67-67]() and is driven by a declarative configuration file (`gateway.yaml`) alongside environment-injected secrets such as JWT signing keys, OIDC client secrets, and database connection strings [examples/gateway/gcp/gateway.yaml.example:17-26](). 

**Diagram: Claude Gateway Code Entity Map**
```mermaid
graph LR
    subgraph ClientSpace
        CLI["ClaudeCodeCLI"]
    end

    subgraph GatewayRuntime
        GW["claude_gateway_subcommand"]
        CONFIG["gateway.yaml"]
    end

    subgraph PersistenceAndSecrets
        DB[("PostgreSQL_Store")]
        SM["Secret_Manager"]
    end

    subgraph UpstreamProviders
        Vertex["VertexAI_AgentPlatform"]
        Bedrock["Amazon_Bedrock"]
    end

    CLI -- "HTTPS_OIDC_Auth" --> GW
    GW -- "--config" --> CONFIG
    GW -- "postgres_url" --> DB
    GW -- "OIDC_CLIENT_SECRET" --> SM
    GW -- "provider:_vertex" --> Vertex
    GW -- "provider:_bedrock" --> Bedrock
```
Sources: [examples/gateway/gcp/gateway.yaml.example:28-101](), [examples/gateway/aws/Dockerfile:67-67](), [examples/gateway/aws/README.md:1-18]()

---

### GCP Deployment & Provisioning

Deploying the gateway on Google Cloud Platform involves utilizing Cloud Run (or GKE), Cloud SQL for PostgreSQL with private IP only, Secret Manager, and service-account authentication to Vertex AI [examples/gateway/gcp/README.md:1-5](). Because the gateway's public URL is assigned upon initial deployment, provisioning follows a two-pass workflow or is automated via `setup.sh` and Terraform modules [examples/gateway/gcp/gateway.yaml.example:35-41](), [examples/gateway/gcp/terraform/main.tf:1-4]().

**Diagram: GCP Two-Pass Deployment Flow**
```mermaid
sequenceDiagram
    participant Op as "Operator"
    participant Infra as "Cloud_Run_and_VPC"
    participant SM as "Secret_Manager"
    participant GW as "claude_gateway"

    Op->>Infra: "Pass 1: Provision VPC, SQL, Registry"
    Op->>SM: "Store gateway-postgres-url & jwt-secret"
    Op->>Infra: "Initial Deploy (placeholder URL)"
    Infra-->>Op: "Returns run.app URL"
    Op->>Op: "Update gateway.yaml public_url"
    Op->>SM: "Update gateway-config secret"
    Op->>Infra: "Pass 2: Redeploy Gateway"
    GW->>SM: "Load Config & Secrets"
    GW->>Infra: "Start Listening"
```
Sources: [examples/gateway/gcp/setup.sh:3-23](), [examples/gateway/gcp/gateway.yaml.example:12-41](), [examples/gateway/gcp/terraform/main.tf:1-22]()

#### 8.1. GCP Deployment Guide
The setup script (`setup.sh`) and container packaging guide for deploying the gateway on GCP using Cloud Run, Cloud SQL, and Secret Manager. For details, see [GCP Deployment Guide](#8.1) [examples/gateway/gcp/README.md:1-15]().

#### 8.2. GCP Terraform Provisioning
Declarative Infrastructure-as-Code modules for GCP, covering `variables.tf`, `outputs.tf`, `versions.tf`, and tfvars templates to provision the VPC, Private Services Access, Cloud SQL, and Cloud Run service [examples/gateway/gcp/terraform/variables.tf:1-174](), [examples/gateway/gcp/terraform/main.tf:1-123](). For details, see [GCP Terraform Provisioning](#8.2).

---

### AWS Deployment & Provisioning

For AWS environments, the gateway is deployed onto ECS Fargate (or EKS) behind an internal Application Load Balancer (ALB), using Amazon RDS for PostgreSQL and AWS Secrets Manager [examples/gateway/aws/README.md:1-9](). Unlike the GCP Cloud Run deployment where configuration is mounted dynamically from Secret Manager, the AWS deployment bakes `gateway.yaml` directly into the container image while injecting secrets securely via ECS task definitions [examples/gateway/aws/Dockerfile:9-15]().

#### 8.3. AWS Deployment Guide
Step-by-step instructions for deploying the gateway on AWS with ECS Fargate, Amazon RDS, Okta OIDC integration, and an internal ALB. For details, see [AWS Deployment Guide](#8.3) [examples/gateway/aws/README.md:1-18]().

#### 8.4. AWS Terraform Provisioning
Terraform IaC modules for AWS managing the ECS service, internal ALB, RDS database, least-privilege IAM roles for Bedrock invocation, ECR repositories, and remote state handling [examples/gateway/aws/terraform/README.md:1-39](). For details, see [AWS Terraform Provisioning](#8.4).

---

# Page: GCP Deployment Guide

# GCP Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gateway/gcp/README.md](examples/gateway/gcp/README.md)
- [examples/gateway/gcp/gateway.yaml.example](examples/gateway/gcp/gateway.yaml.example)
- [examples/gateway/gcp/setup.sh](examples/gateway/gcp/setup.sh)
- [examples/gateway/gcp/terraform/main.tf](examples/gateway/gcp/terraform/main.tf)
- [examples/gateway/gcp/terraform/variables.tf](examples/gateway/gcp/terraform/variables.tf)

</details>



The Claude Gateway serves as an authenticated proxy between Claude Code CLI users and upstream LLM providers, specifically Google Cloud's **Vertex AI (Agent Platform)**. This guide details the reference architecture for deploying the gateway on Google Cloud Platform (GCP) using Cloud Run, Cloud SQL (PostgreSQL), Secret Manager, and Google Workspace OIDC via automated provisioning scripts (`setup.sh`) or infrastructure-as-code (`terraform/`) [examples/gateway/gcp/README.md:3-5](), [examples/gateway/gcp/setup.sh:3-9](), [examples/gateway/gcp/terraform/main.tf:1-4]().

Sources: [examples/gateway/gcp/README.md:3-5](), [examples/gateway/gcp/setup.sh:3-9](), [examples/gateway/gcp/terraform/main.tf:1-4]()

## Reference Architecture

The deployment leverages managed GCP services to provide a secure, scalable environment for the gateway. The system uses a "two-pass" deployment pattern because the Cloud Run service URL (required for OIDC redirects) is only known after the initial deployment [examples/gateway/gcp/gateway.yaml.example:32-41]().

### System Components & Data Flow

The following diagram bridges natural language configuration domains to concrete code entities (`gateway.yaml.example`, `setup.sh`, `Dockerfile`, and `terraform/main.tf`), mapping infrastructure dependencies to their code representations.

**Claude Gateway GCP Infrastructure Mapping**
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        ConfigTemplate["gateway.yaml.example"]
        RunScript["setup.sh"]
        TerraformMain["terraform/main.tf"]
        ContainerDockerfile["Dockerfile"]
    end

    subgraph "NaturalLanguageSpace"
        subgraph "CloudRunService [claude-gateway]"
            direction TB
            Binary["/usr/local/bin/claude gateway"]
            Config["/etc/claude/gateway.yaml"]
        end

        subgraph "Storage_Secrets"
            DB[("Cloud SQL PostgreSQL 16")]
            SM["Secret Manager"]
        end

        subgraph "Identity_Upstream"
            OIDC["Google Workspace IdP"]
            Vertex["Vertex AI Agent Platform"]
        end
    end

    ConfigTemplate -.->| "Informs" | Config
    RunScript -.->| "Deploys" | CloudRunService
    TerraformMain -.->| "Provisions" | DB
    TerraformMain -.->| "Provisions" | SM
    ContainerDockerfile -.->| "Builds" | Binary

    User["Claude Code CLI User"] -->|"/login"| CloudRunService
    CloudRunService -->| "OIDC Auth" | OIDC
    CloudRunService -->| "Fetch Secrets" | SM
    CloudRunService -->| "Session State" | DB
    CloudRunService -->| "Inference Requests" | Vertex
```
Sources: [examples/gateway/gcp/gateway.yaml.example:1-121](), [examples/gateway/gcp/setup.sh:3-23](), [examples/gateway/gcp/terraform/main.tf:1-167]()

## Deployment Infrastructure

The deployment can be performed using the provided `setup.sh` script or via declarative Terraform modules located in `terraform/` [examples/gateway/gcp/README.md:12-17]().

### Core Resources
1.  **Cloud Run**: Runs the `claude gateway` binary inside a container defined by `google_cloud_run_v2_service` resources [examples/gateway/gcp/terraform/main.tf:1-167]().
2.  **Cloud SQL (PostgreSQL 16)**: Recommended database (`google_sql_database_instance`) for session persistence with private IP only [examples/gateway/gcp/setup.sh:54-58](), [examples/gateway/gcp/terraform/main.tf:107-123]().
3.  **Secret Manager**: Stores sensitive configuration including the JWT signing key (`gateway-jwt-secret`), OIDC client secret (`gateway-oidc-client-secret`), and the PostgreSQL connection string (`gateway-postgres-url`) [examples/gateway/gcp/setup.sh:60-65](), [examples/gateway/gcp/terraform/variables.tf:102-124]().
4.  **Direct VPC Egress**: Connects Cloud Run to the Cloud SQL instance over a private IP via `google_compute_network` and Private Services Access (PSA), satisfying `constraints/sql.restrictPublicIp` [examples/gateway/gcp/setup.sh:8-14](), [examples/gateway/gcp/terraform/main.tf:68-104]().

Sources: [examples/gateway/gcp/README.md:12-17](), [examples/gateway/gcp/setup.sh:8-14](), [examples/gateway/gcp/terraform/main.tf:68-123](), [examples/gateway/gcp/terraform/variables.tf:102-124]()

### The Two-Pass Deployment Pattern
Because the `public_url` in `gateway.yaml` is used to derive the OIDC `redirect_uri` and the `gateway-token` issuer, it must match the final Cloud Run URL [examples/gateway/gcp/gateway.yaml.example:32-41]().

1.  **Pass 1**: Deploy with a placeholder `public_url` (e.g., `https://set-after-first-deploy.invalid`) [examples/gateway/gcp/gateway.yaml.example:41](). This creates the Cloud Run service and generates the `run.app` URL.
2.  **Pass 2**: Update `gateway.yaml` with the actual URL and re-run the deployment. This republishes the config secret (`gateway-config`) and redeploys the service [examples/gateway/gcp/gateway.yaml.example:35-40](), [examples/gateway/gcp/terraform/variables.tf:120-124]().

Sources: [examples/gateway/gcp/setup.sh:84-116](), [examples/gateway/gcp/gateway.yaml.example:32-41]()

## Configuration (`gateway.yaml`)

The `gateway.yaml` file is the central configuration template (`gateway.yaml.example`) [examples/gateway/gcp/gateway.yaml.example:1-10](). It supports environment variable expansion (`${ENV_VAR}`) and mounted file reading (`${file:/path}`) to inject Secret Manager values at runtime [examples/gateway/gcp/gateway.yaml.example:17-20]().

### Identity Provider (OIDC) & Listener
The gateway integrates with Google Workspace using the standard OIDC flow [examples/gateway/gcp/gateway.yaml.example:60-79]().
*   **`listen.public_url`**: Fixes the IdP redirect URI (`/oauth/callback`), OIDC discovery document, and JWT issuer [examples/gateway/gcp/gateway.yaml.example:32-41]().
*   **`oidc.issuer`**: Set to `https://accounts.google.com` [examples/gateway/gcp/gateway.yaml.example:62]().
*   **`oidc.allowed_email_domains`**: Restricts access to specific organization domains [examples/gateway/gcp/gateway.yaml.example:65]().
*   **`oidc.extra_auth_params`**: Uses `access_type: offline` and `prompt: consent` to obtain refresh tokens for silent session renewal [examples/gateway/gcp/gateway.yaml.example:69]().

Sources: [examples/gateway/gcp/gateway.yaml.example:28-79]()

## Implementation Details

### Container Entrypoint
The gateway executes the `claude gateway` subcommand with the configuration mount pointing to `/etc/claude/gateway.yaml` [examples/gateway/gcp/gateway.yaml.example:14-15]().

Sources: [examples/gateway/gcp/gateway.yaml.example:10-15]()

### Networking and Egress Sequence
To ensure private connectivity to the database, the deployment establishes a custom VPC network and Private Services Access (PSA) peering connection before provisioning Cloud SQL and attaching Cloud Run with Direct VPC egress [examples/gateway/gcp/setup.sh:8-14](), [examples/gateway/gcp/terraform/main.tf:68-123]().

**Gateway Networking Sequence & Code Mapping**
```mermaid
sequenceDiagram
    participant Script as "setup.sh / main.tf"
    participant VPC as "google_compute_network"
    participant PSA as "google_service_networking_connection"
    participant DB as "google_sql_database_instance"
    participant Run as "google_cloud_run_v2_service"

    Script->>VPC: "Create custom network via google_compute_network"
    Script->>PSA: "Allocate IP range via google_compute_global_address"
    Script->>PSA: "Establish peering via google_service_networking_connection"
    Script->>DB: "Provision Postgres 16 with ipv4_enabled=false via google_sql_database_instance"
    Script->>Run: "Deploy container with Direct VPC egress via google_cloud_run_v2_service"
```
Sources: [examples/gateway/gcp/setup.sh:47-59](), [examples/gateway/gcp/terraform/main.tf:68-123](), [examples/gateway/gcp/terraform/variables.tf:45-68]()

### Security Configuration & IAM
*   **JWT Secrets**: The `gateway-jwt-secret` signs session tokens and must be at least 32 bytes [examples/gateway/gcp/gateway.yaml.example:82]().
*   **IAM Roles**: The runtime service account requires `roles/aiplatform.user` for Vertex AI inference [examples/gateway/gcp/terraform/main.tf:35-55]() and Secret Manager accessor bindings to read runtime secrets.
*   **Ingress Constraints**: Claude Code's `/login` client-side validation requires gateway hostnames to resolve to private addresses; hence `INGRESS` must be set to `internal` or `internal-and-cloud-load-balancing` [examples/gateway/gcp/setup.sh:112-116](), [examples/gateway/gcp/terraform/variables.tf:158-166]().

Sources: [examples/gateway/gcp/gateway.yaml.example:81-86](), [examples/gateway/gcp/setup.sh:34-35](), [examples/gateway/gcp/terraform/variables.tf:158-166]()

---

# Page: GCP Terraform Provisioning

# GCP Terraform Provisioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gateway/gcp/.dockerignore](examples/gateway/gcp/.dockerignore)
- [examples/gateway/gcp/.gitignore](examples/gateway/gcp/.gitignore)
- [examples/gateway/gcp/Dockerfile](examples/gateway/gcp/Dockerfile)
- [examples/gateway/gcp/terraform/.gitignore](examples/gateway/gcp/terraform/.gitignore)
- [examples/gateway/gcp/terraform/README.md](examples/gateway/gcp/terraform/README.md)
- [examples/gateway/gcp/terraform/outputs.tf](examples/gateway/gcp/terraform/outputs.tf)
- [examples/gateway/gcp/terraform/terraform.tfvars.example](examples/gateway/gcp/terraform/terraform.tfvars.example)
- [examples/gateway/gcp/terraform/versions.tf](examples/gateway/gcp/terraform/versions.tf)

</details>



This leaf page details the Terraform Infrastructure as Code (IaC) configuration located in `examples/gateway/gcp/terraform/` [examples/gateway/gcp/README.md:17]() for deploying the Claude Gateway on Google Cloud Platform (GCP). The scope covers the two-pass apply pattern, input variables (`variables.tf`), outputs (`outputs.tf`) [examples/gateway/gcp/terraform/outputs.tf:1-34](), provider pins (`versions.tf`) [examples/gateway/gcp/terraform/README.md:12](), and template configuration files (`terraform.tfvars.example`) [examples/gateway/gcp/terraform/terraform.tfvars.example:1-26]().

## Purpose and Scope

The Terraform configuration automates the declarative provisioning of the complete Claude Gateway stack on GCP [examples/gateway/gcp/terraform/README.md:1-6](). It provides a robust, production-ready IaC blueprint corresponding to the manual deployment steps found in `setup.sh` [examples/gateway/gcp/terraform/README.md:3]().

Sources: [examples/gateway/gcp/README.md:1-17](), [examples/gateway/gcp/terraform/README.md:1-6]()

## Infrastructure Overview

The infrastructure module encompasses several key subsystems defined in the Terraform configuration:
*   **Project APIs**: `google_project_service.apis` enables required services such as `aiplatform.googleapis.com`, `artifactregistry.googleapis.com`, `sqladmin.googleapis.com`, and `run.googleapis.com`.
*   **IAM Identity**: `google_service_account.gateway` configures the least-privilege runtime service account with `roles/aiplatform.user`.
*   **Networking**: Establishes `google_compute_network.vpc`, `google_compute_subnetwork.subnet`, and Private Services Access (`google_service_networking_connection.psa`) for isolated database communication.
*   **Database Backend**: Provisions `google_sql_database_instance.db` (PostgreSQL 16) with private-IP-only configuration and encrypted connections.
*   **Secrets & Compute**: Manages sensitive connection strings and session keys via Secret Manager, culminating in `google_cloud_run_v2_service.gateway` [examples/gateway/gcp/terraform/README.md:4-6]().

Title: "Terraform Configuration Data Flow"
```mermaid
graph TD
    subgraph "LocalFiles" ["Local Files"]
        V_TF["variables.tf"]
        TFVARS["terraform.tfvars"]
        GW_YAML["gateway.yaml"]
    end

    subgraph "TerraformCodeEntitySpace" ["Terraform Resources"]
        SA["google_service_account.gateway"]
        DB["google_sql_database_instance.db"]
        SM["google_secret_manager_secret.postgres_url"]
        CR["google_cloud_run_v2_service.gateway"]
    end

    TFVARS -->|"Inputs"| V_TF
    V_TF -->|"Configures"| SA
    V_TF -->|"Configures"| DB
    GW_YAML -->|"ConfigData"| CR
    DB -->|"ConnectionName"| CR
    SM -->|"SecretMounts"| CR
    SA -->|"RuntimeIdentity"| CR
```
Sources: [examples/gateway/gcp/terraform/outputs.tf:1-24](), [examples/gateway/gcp/terraform/README.md:8-16](), [examples/gateway/gcp/terraform/terraform.tfvars.example:1-26]()

## Two-Pass Apply Pattern

Because Cloud Run (`google_cloud_run_v2_service.gateway`) requires an image to exist within the Artifact Registry repository (`google_artifact_registry_repository.repo`) prior to service creation, but the repository itself is managed by Terraform, deployments follow a mandatory two-pass pattern [examples/gateway/gcp/terraform/README.md:30-32]().

| Pass | Action | Command |
| :--- | :--- | :--- |
| **1** | **Targeted Apply** | `terraform apply -target=google_artifact_registry_repository.repo` [examples/gateway/gcp/terraform/README.md:39]() |
| **-** | **Image Build/Push** | `docker build ... && docker push ...` [examples/gateway/gcp/terraform/README.md:53-55]() |
| **2** | **Full Apply** | `terraform apply` [examples/gateway/gcp/terraform/README.md:58]() |

During the interim step, the public Claude Code `linux-x64` release binary is downloaded, verified via sha256 checksum against the remote manifest, and pushed to Artifact Registry [examples/gateway/gcp/terraform/README.md:41-55]().

Sources: [examples/gateway/gcp/terraform/README.md:34-59]()

## Configuration, Variables (`variables.tf`), and Outputs (`outputs.tf`)

Customization is driven via `terraform.tfvars` (copied from `terraform.tfvars.example`) [examples/gateway/gcp/terraform/terraform.tfvars.example:1-2](). Provider versions are pinned in `versions.tf` [examples/gateway/gcp/terraform/versions.tf:1-14]().

### Key Input Variables & Provider Pins
*   `google` provider: Pinned to version `">= 6.8, < 7.0"` where version `6.8` introduces `invoker_iam_disabled` on `google_cloud_run_v2_service` [examples/gateway/gcp/terraform/versions.tf:5-8]().
*   `random` provider: Pinned to version `">= 3.5"` [examples/gateway/gcp/terraform/versions.tf:9-12]().
*   `project_id`: Target GCP project identifier [examples/gateway/gcp/terraform/terraform.tfvars.example:3]().
*   `region`: Infrastructure region for Artifact Registry, Cloud SQL, and Cloud Run [examples/gateway/gcp/terraform/terraform.tfvars.example:4]().
*   `image_tag`: OCI-compliant image tag matching the deployed Claude Code release version [examples/gateway/gcp/terraform/terraform.tfvars.example:6]().
*   `oidc_client_secret`: Google OAuth client secret value managed in Secret Manager [examples/gateway/gcp/terraform/terraform.tfvars.example:23-26]().
*   `allow_unauthenticated`: Fallback boolean granting `allUsers` the `run.invoker` role [examples/gateway/gcp/terraform/terraform.tfvars.example:14]().

### Key Outputs
*   `service_url`: Resolves `google_cloud_run_v2_service.gateway.uri` [examples/gateway/gcp/terraform/outputs.tf:1-4]().
*   `oauth_redirect_uri`: Evaluates to `${google_cloud_run_v2_service.gateway.uri}/oauth/callback` for OAuth client registration [examples/gateway/gcp/terraform/outputs.tf:6-9]().
*   `service_account_email`: Exposes `google_service_account.gateway.email` [examples/gateway/gcp/terraform/outputs.tf:11-14]().
*   `image`: Returns the image tag string handled by local computation [examples/gateway/gcp/terraform/outputs.tf:16-19]().
*   `db_connection_name`: Exposes `google_sql_database_instance.db.connection_name` [examples/gateway/gcp/terraform/outputs.tf:21-24]().
*   `db_private_ip`: Exposes `google_sql_database_instance.db.private_ip_address` [examples/gateway/gcp/terraform/outputs.tf:26-29]().
*   `public_invoker_granted`: Reports whether the `allUsers` run invoker binding was applied [examples/gateway/gcp/terraform/outputs.tf:31-34]().

Sources: [examples/gateway/gcp/terraform/outputs.tf:1-34](), [examples/gateway/gcp/terraform/versions.tf:1-19](), [examples/gateway/gcp/terraform/terraform.tfvars.example:1-26]()

## Networking, Security and Guard Rails

The gateway defaults to internal-only ingress (`ingress = "INGRESS_TRAFFIC_INTERNAL_ONLY"`) and private-IP Cloud SQL (`ipv4_enabled = false`). 

Title: "Resource Mapping: Code Entity Space to GCP Infrastructure"
```mermaid
graph LR
    subgraph "CodeEntitySpace" ["Terraform Resources"]
        T_VPC["google_compute_network.vpc"]
        T_DB["google_sql_database_instance.db"]
        T_RUN["google_cloud_run_v2_service.gateway"]
        T_SA["google_service_account.gateway"]
        T_AR["google_artifact_registry_repository.repo"]
    end

    subgraph "GCPInfrastructure" ["GCP Infrastructure"]
        G_VPC["VPC (cc-gateway-vpc)"]
        G_DB["Cloud SQL (PostgreSQL 16)"]
        G_RUN["Cloud Run Service"]
        G_IAM["Service Account"]
        G_AR["Artifact Registry Repo"]
    end

    T_VPC -.->|"Provisions"| G_VPC
    T_DB -.->|"Provisions"| G_DB
    T_RUN -.->|"Provisions"| G_RUN
    T_SA -.->|"Provisions"| G_IAM
    T_AR -.->|"Provisions"| G_AR
```
Sources: [examples/gateway/gcp/terraform/outputs.tf:1-29](), [examples/gateway/gcp/terraform/README.md:86-94]()

### Operational Guard Rails
The configuration implements defensive guard rails:
*   **Deletion Protection**: `deletion_protection = true` blocks accidental resource destruction on Cloud SQL and Cloud Run [examples/gateway/gcp/terraform/README.md:100-101]().
*   **API Preservation**: `disable_on_destroy = false` on API project services prevents wiping out project-level API enablement during teardown [examples/gateway/gcp/terraform/README.md:102]().
*   **PSA Peering Abandonment**: `deletion_policy = ABANDON` on private services networking connection prevents `terraform destroy` from locking or failing due to shared VPC service-networking connections [examples/gateway/gcp/terraform/README.md:103-107]().
*   **Non-Authoritative IAM**: Uses non-authoritative `_member` IAM resources to ensure other project resource grants remain intact [examples/gateway/gcp/terraform/README.md:108-109]().

Sources: [examples/gateway/gcp/terraform/README.md:96-110]()

---

# Page: AWS Deployment Guide

# AWS Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gateway/aws/.dockerignore](examples/gateway/aws/.dockerignore)
- [examples/gateway/aws/.gitignore](examples/gateway/aws/.gitignore)
- [examples/gateway/aws/Dockerfile](examples/gateway/aws/Dockerfile)
- [examples/gateway/aws/README.md](examples/gateway/aws/README.md)
- [examples/gateway/aws/gateway.yaml.example](examples/gateway/aws/gateway.yaml.example)
- [examples/gateway/aws/setup.sh](examples/gateway/aws/setup.sh)
- [examples/gateway/aws/terraform/.gitignore](examples/gateway/aws/terraform/.gitignore)
- [examples/gateway/aws/terraform/README.md](examples/gateway/aws/terraform/README.md)
- [examples/gateway/aws/terraform/main.tf](examples/gateway/aws/terraform/main.tf)
- [examples/gateway/aws/terraform/outputs.tf](examples/gateway/aws/terraform/outputs.tf)
- [examples/gateway/aws/terraform/terraform.tfvars.example](examples/gateway/aws/terraform/terraform.tfvars.example)

</details>



The `claude gateway` acts as an authenticated proxy between Claude Code CLI users and upstream LLM providers. This guide provides a step-by-step walkthrough for deploying the gateway on Amazon Web Services (AWS) using a reference architecture centered on security, private networking, and managed services.

## Architecture Overview

The AWS deployment leverages **Amazon ECS on Fargate** for serverless container orchestration, **Amazon RDS for PostgreSQL** for session and state persistence, and **Amazon Bedrock** as the primary upstream LLM provider.

### Data Flow and Component Interaction

The following diagram illustrates the request lifecycle from a developer's CLI to Amazon Bedrock.

**Diagram: Request Flow and Code Entities**
```mermaid
graph TD
    subgraph "Developer Environment"
        CLI["Claude Code CLI"]
    end

    subgraph "AWS VPC (Private Subnets)"
        ALB["Internal ALB (:443)"]
        
        subgraph "ECS Fargate Task"
            GW["claude gateway binary"]
            Config["/etc/claude/gateway.yaml"]
        end
        
        RDS[("Amazon RDS (PostgreSQL)")]
    end

    subgraph "External / Managed Services"
        Okta["Okta OIDC (Identity)"]
        Bedrock["Amazon Bedrock (Upstream)"]
        Secrets["AWS Secrets Manager"]
    end

    CLI -- "HTTPS (OIDC Auth)" --> ALB
    ALB -- "Port 8080" --> GW
    GW -- "Validate JWT" --> GW
    GW -- "Lookup Session" --> RDS
    GW -- "InvokeModel" --> Bedrock
    GW -- "Fetch Secrets" --> Secrets
    GW -- "OIDC Flow" --> Okta
```
Sources: [examples/gateway/aws/gateway.yaml.example:31-60](), [examples/gateway/aws/README.md:3-5]()

## Prerequisites & Infrastructure Setup

The deployment assumes an existing VPC with at least two private subnets and a corporate network connection (Direct Connect or VPN) for accessing the internal Load Balancer.

### 1. Networking and Security Groups
The `setup.sh` script and Terraform configuration provision three distinct security groups to enforce least-privilege communication:
*   **ALB Security Group (`claude-gateway-alb`)**: Accepts HTTPS (:443) from the `CORP_CIDR` [examples/gateway/aws/terraform/main.tf:32-57]().
*   **Service Security Group (`claude-gateway-svc`)**: Accepts traffic from the ALB on port 8080 [examples/gateway/aws/terraform/main.tf:38-66]().
*   **Database Security Group (`claude-gateway-db`)**: Accepts PostgreSQL traffic (:5432) only from the Service Security Group [examples/gateway/aws/terraform/main.tf:44-75]().

Sources: [examples/gateway/aws/setup.sh:49-52](), [examples/gateway/aws/terraform/main.tf:32-75]()

### 2. IAM Roles
Two IAM roles are required for the ECS task:
*   **Task Role (`claude-gateway-task`)**: The gateway's runtime identity. It requires `bedrock:InvokeModel` and `bedrock:InvokeModelWithResponseStream` permissions to communicate with upstreams [examples/gateway/aws/terraform/main.tf:123-124]().
*   **Execution Role (`claude-gateway-execution`)**: Used by the ECS agent to pull images from ECR and inject secrets from AWS Secrets Manager into environment variables [examples/gateway/aws/terraform/main.tf:158-161]().

Sources: [examples/gateway/aws/setup.sh:54-57](), [examples/gateway/aws/gateway.yaml.example:109-110](), [examples/gateway/aws/terraform/main.tf:96-161]()

## Configuration and Image Build

Unlike the GCP deployment which mounts configuration at runtime, the AWS reference architecture **bakes the configuration into the Docker image** [examples/gateway/aws/Dockerfile:9-15]().

### gateway.yaml (Bedrock & Okta)
The `gateway.yaml` file defines the listener, identity provider, and upstreams. For AWS, the `bedrock` provider is used.

| Section | Key Config Entities | Description |
| :--- | :--- | :--- |
| `listen` | `public_url`, `trusted_proxies` | Defines the internal Route 53 hostname and ALB subnet CIDRs. |
| `oidc` | `issuer`, `client_id`, `client_secret` | Configures Okta OIDC. Secret is expanded from `${OIDC_CLIENT_SECRET}`. |
| `store` | `postgres_url` | Connection string for RDS, using `${GATEWAY_POSTGRES_URL}`. |
| `upstreams` | `provider: bedrock`, `region` | Routes requests to Amazon Bedrock in the specified region. |

Sources: [examples/gateway/aws/gateway.yaml.example:31-113](), [examples/gateway/aws/Dockerfile:9-15]()

### Dockerfile Implementation
The Dockerfile uses `gcr.io/distroless/cc-debian12:nonroot` as a base to minimize attack surface [examples/gateway/aws/Dockerfile:40-46](). It bakes in:
1.  The `claude` binary (placed at `/usr/local/bin/claude`) [examples/gateway/aws/Dockerfile:51]().
2.  The `gateway.yaml` (placed at `/etc/claude/gateway.yaml`) [examples/gateway/aws/Dockerfile:56]().
3.  The RDS CA bundle (`rds-global-bundle.pem`) to support `sslmode=verify-full` [examples/gateway/aws/Dockerfile:57]().

```dockerfile
# From examples/gateway/aws/Dockerfile
COPY --chmod=0755 ${CLAUDE_BINARY} /usr/local/bin/claude
COPY --chmod=0644 ${GATEWAY_CONFIG} /etc/claude/gateway.yaml
COPY --chmod=0644 ${RDS_CA_BUNDLE} /etc/claude/rds-global-bundle.pem
ENV NODE_EXTRA_CA_CERTS=/etc/claude/rds-global-bundle.pem
ENTRYPOINT ["/usr/local/bin/claude", "gateway", "--config", "/etc/claude/gateway.yaml"]
```
Sources: [examples/gateway/aws/Dockerfile:46-67]()

## Deployment Pattern: The Two-Pass Deploy

The deployment follows a "two-pass" pattern to handle circular dependencies between the container image (which needs the gateway config) and the infrastructure (which needs the image URI) [examples/gateway/aws/terraform/README.md:41-43]().

1.  **Pass 1 (Bootstrap)**: Create the ECR repository and AWS Secrets Manager entries [examples/gateway/aws/terraform/README.md:59-60]().
2.  **Image Build**: Fill in `gateway.yaml` with the generated secret ARNs and public URL, then build and push the Docker image [examples/gateway/aws/terraform/README.md:61-74](). The `setup.sh` script verifies that no `REPLACE_ME` placeholders remain before building [examples/gateway/aws/setup.sh:73-74]().
3.  **Pass 2 (Finalize)**: Deploy the RDS instance, ECS Task Definition, and Service [examples/gateway/aws/terraform/README.md:76-77]().

### RDS Connectivity
The gateway connects to RDS using **Direct VPC egress**. The `postgres_url` in `gateway.yaml` is configured with `?sslmode=verify-full` [examples/gateway/aws/gateway.yaml.example:94-96](). The gateway validates the RDS server certificate against the baked-in `rds-global-bundle.pem` via the `NODE_EXTRA_CA_CERTS` environment variable [examples/gateway/aws/Dockerfile:61-62]().

Sources: [examples/gateway/aws/setup.sh:20-27](), [examples/gateway/aws/Dockerfile:17-23](), [examples/gateway/aws/gateway.yaml.example:94-96](), [examples/gateway/aws/gateway.yaml.example:23-25]()

## Internal ALB and DNS

The gateway is deployed behind an **Internal Application Load Balancer** [examples/gateway/aws/setup.sh:9](). 
*   **Route 53**: A Private Hosted Zone must be created to map the `public_url` (e.g., `claude.internal.company.com`) to the ALB's DNS name [examples/gateway/aws/terraform/outputs.tf:1-9]().
*   **TLS**: The ALB terminates TLS using a certificate from AWS Certificate Manager (ACM) [examples/gateway/aws/terraform/terraform.tfvars.example:15-17]().
*   **Trusted Proxies**: The `gateway.yaml` must list the ALB subnet CIDRs in `trusted_proxies` so that the gateway can correctly extract the client's IP from the `X-Forwarded-For` header for audit logging [examples/gateway/aws/gateway.yaml.example:47-60]().

**Diagram: Identity and Connectivity Logic**
```mermaid
classDiagram
    class GatewayConfig {
        +String public_url
        +List trusted_proxies
        +OIDCConfig oidc
        +UpstreamConfig upstreams
    }
    class OIDCConfig {
        +String issuer
        +String client_id
        +String client_secret
    }
    class UpstreamConfig {
        +String provider
        +String region
    }
    class AWSEnvironment {
        +Secret gateway-jwt-secret
        +Secret gateway-postgres-url
        +IAMRole task_role
    }
    GatewayConfig "1" -- "1" OIDCConfig : contains
    GatewayConfig "1" -- "1" UpstreamConfig : defines bedrock
    AWSEnvironment ..> OIDCConfig : injects OIDC_CLIENT_SECRET
    AWSEnvironment ..> UpstreamConfig : provides IAM credentials
```
Sources: [examples/gateway/aws/gateway.yaml.example:31-113](), [examples/gateway/aws/setup.sh:111-115]()

## Deployment Script (`setup.sh`)

The `setup.sh` script automates the creation of these resources using the AWS CLI. It is idempotent and detects existing resources by name [examples/gateway/aws/setup.sh:30-35]().

**Key Functions in `setup.sh`:**
*   **Security Groups**: Creates `claude-gateway-alb`, `claude-gateway-svc`, and `claude-gateway-db` [examples/gateway/aws/setup.sh:49-52]().
*   **Secrets**: Generates a 32-byte `gateway-jwt-secret` and constructs the `gateway-postgres-url` after the RDS instance is provisioned [examples/gateway/aws/setup.sh:98-99]().
*   **ECS Service**: Creates a Fargate service with private subnet assignment to ensure it remains isolated [examples/gateway/aws/setup.sh:9]().
*   **Binary Verification**: If the `claude` binary is missing, it downloads it from `DIST_URL` and verifies its integrity using `DIST_SHA256` [examples/gateway/aws/setup.sh:63-72]().

Sources: [examples/gateway/aws/setup.sh:38-115](), [examples/gateway/aws/setup.sh:63-72]()

---

# Page: AWS Terraform Provisioning

# AWS Terraform Provisioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gateway/aws/terraform/variables.tf](examples/gateway/aws/terraform/variables.tf)
- [examples/gateway/aws/terraform/versions.tf](examples/gateway/aws/terraform/versions.tf)

</details>



The AWS Terraform provisioning module provides a declarative infrastructure-as-code implementation for deploying the Claude Gateway on Amazon Web Services. It serves as a production-grade alternative to shell scripts, automating the creation of an ECS Fargate service, internal Application Load Balancer (ALB), and private RDS PostgreSQL instance [examples/gateway/aws/terraform/variables.tf:1-170](), [examples/gateway/aws/terraform/versions.tf:1-18]().

Sources: [examples/gateway/aws/terraform/variables.tf:1-170](), [examples/gateway/aws/terraform/versions.tf:1-18]()

## Infrastructure Architecture

The deployment follows a secure, private-network architecture. The module assumes a pre-existing VPC and private subnets with NAT egress [examples/gateway/aws/terraform/variables.tf:16-28](). It uses provider and variable definitions to validate subnet IDs and region constraints at plan-time [examples/gateway/aws/terraform/variables.tf:3-13](), [examples/gateway/aws/terraform/versions.tf:1-18]().

### Network Flow and Security Groups
Traffic is strictly controlled through chained security groups defined in the module:
1.  **ALB Security Group**: Accepts HTTPS (port 443) only from a defined `corporate_cidr` [examples/gateway/aws/terraform/variables.tf:30-33]().
2.  **Gateway Service Security Group**: Accepts traffic on port 8080 only from the internal ALB [examples/gateway/aws/terraform/variables.tf:138-148]().
3.  **Database Security Group**: Accepts Postgres traffic (port 5432) only from the Gateway service tasks [examples/gateway/aws/terraform/variables.tf:73-107]().

### Code Entity to Infrastructure Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS_COMPUTE[""ECS Fargate Service""]
        NS_REGISTRY[""Container Registry""]
        NS_DB[""Relational Database""]
        NS_LOADER[""Internal ALB""]
        NS_SECRETS[""Secrets Manager""]
    end

    subgraph "CodeEntitySpace"
        CE_COMPUTE["aws_ecs_service.gateway\nvar.service_name"]
        CE_REGISTRY["aws_ecr_repository.repo\nvar.ecr_repo"]
        CE_DB["aws_db_instance.db\nvar.db_instance"]
        CE_LOADER["aws_lb.gateway\nvar.service_name"]
        CE_SECRETS["aws_secretsmanager_secret\nvar.secret_name"]
    end

    NS_COMPUTE --> CE_COMPUTE
    NS_REGISTRY --> CE_REGISTRY
    NS_DB --> CE_DB
    NS_LOADER --> CE_LOADER
    NS_SECRETS --> CE_SECRETS
```

Sources: [examples/gateway/aws/terraform/variables.tf:36-154](), [examples/gateway/aws/terraform/versions.tf:1-18]()

## IAM and Least-Privilege Access

The module implements two distinct IAM roles to ensure the principle of least privilege using Terraform variables [examples/gateway/aws/terraform/variables.tf:36-46]().

### Task Role (`var.task_role_name`)
This is the gateway's runtime identity. It is restricted to invoking Claude models on Amazon Bedrock [examples/gateway/aws/terraform/variables.tf:36-40]().
*   **Actions**: Scoped to Bedrock model invocation and response streams.
*   **Resources**: Scoped to US geo inference profiles and foundation models unless `allow_non_us_region` is enabled [examples/gateway/aws/terraform/variables.tf:9-13]().
*   **Validation**: A plan-time precondition ensures the deployment region is a commercial US region unless `allow_non_us_region` is explicitly set to true [examples/gateway/aws/terraform/variables.tf:9-13]().

### Execution Role (`var.execution_role_name`)
This role is used by the ECS agent to manage container lifecycles and secret injections [examples/gateway/aws/terraform/variables.tf:42-46]().
*   **Permissions**: Inherits container execution policies for ECR pulls and CloudWatch logging [examples/gateway/aws/terraform/variables.tf:150-160]().
*   **Secrets Access**: Granted `secretsmanager:GetSecretValue` on specific secret ARNs (`var.secret_name`, `var.jwt_secret_name`, `var.oidc_secret_name`) [examples/gateway/aws/terraform/variables.tf:112-128]().

Sources: [examples/gateway/aws/terraform/variables.tf:3-13](), [examples/gateway/aws/terraform/variables.tf:36-46](), [examples/gateway/aws/terraform/variables.tf:112-160]()

## Provisioning Workflow

Deployment requires a **two-pass apply pattern** because the gateway configuration is baked into the Docker image, but the ECR repository must exist before pushing the image [examples/gateway/aws/terraform/variables.tf:51-70](), [examples/gateway/aws/terraform/versions.tf:1-18]().

### Deployment Sequence Diagram

```mermaid
sequenceDiagram
    participant Op as "Operator"
    participant TF as "terraform"
    participant ECR as "aws_ecr_repository"
    participant Docker as "docker_engine"
    participant AWS as "aws_ecs_and_rds"

    Op->>TF: "terraform apply -target=aws_ecr_repository.repo"
    TF->>ECR: "Create Repository"
    ECR-->>TF: "Repository URL"
    TF-->>Op: "ECR URL Output"
    
    Note over Op,Docker: "Prepare and Push Image"
    Op->>Docker: "docker build"
    Op->>Docker: "docker push"
    
    Op->>TF: "terraform apply (Full)"
    TF->>AWS: "Provision RDS, Secrets, ALB, ECS Service"
```

Sources: [examples/gateway/aws/terraform/variables.tf:51-70](), [examples/gateway/aws/terraform/versions.tf:1-18]()

## Guardrails and Deletion Protection

To prevent accidental data loss in production environments, the module includes safety configurations exposed via variables:

*   **Engine Versions**: Uses robust defaults such as PostgreSQL 16 (`var.db_engine_version`) [examples/gateway/aws/terraform/variables.tf:79-83]().
*   **Storage & Class**: Configurable storage (`var.db_allocated_storage`) and instance sizing (`var.db_instance_class`) [examples/gateway/aws/terraform/variables.tf:85-95]().
*   **Sensitive Inputs**: OIDC client secrets are marked as sensitive variables (`var.oidc_client_secret`) [examples/gateway/aws/terraform/variables.tf:130-135]().
*   **Provider Version Pins**: Enforces Terraform `>= 1.5` and AWS provider version `">= 6.0, < 7.0"` for compatibility [examples/gateway/aws/terraform/versions.tf:1-14]().

### Configuration to Code Entity Mapping

```mermaid
graph TD
    subgraph "TerraformVariables"
        V_TAG["var.image_tag"]
        V_CERT["var.acm_certificate_arn"]
        V_OIDC["var.oidc_client_secret"]
        V_REGION["var.region"]
    end

    subgraph "AWSResources"
        R_ECR["aws_ecr_repository.repo"]
        R_ALB["aws_lb.gateway"]
        R_SEC["aws_secretsmanager_secret_version.oidc"]
        R_ECS["aws_ecs_task_definition.gateway"]
        R_PROV["provider.aws"]
    end

    V_TAG -->| "References" | R_ECS
    V_CERT -->| "Configures" | R_ALB
    V_OIDC -->| "Populates" | R_SEC
    V_REGION -->| "Configures" | R_PROV
```

Sources: [examples/gateway/aws/terraform/variables.tf:51-135](), [examples/gateway/aws/terraform/versions.tf:1-18]()

## Remote State Management
State files contain sensitive information, including database master credentials, JWT signing keys, and OIDC secrets. It is mandatory to use a remote backend (such as S3 with DynamoDB locking) and never commit local state files to version control [examples/gateway/aws/terraform/variables.tf:112-135](), [examples/gateway/aws/terraform/versions.tf:1-18]().

Sources: [examples/gateway/aws/terraform/variables.tf:112-135](), [examples/gateway/aws/terraform/versions.tf:1-18]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [feed.xml](feed.xml)
- [mods/README.md](mods/README.md)
- [mods/diff/README.md](mods/diff/README.md)
- [mods/diff/hooks/register.ts](mods/diff/hooks/register.ts)
- [mods/diff/tests/fixtures/in-repository.ts](mods/diff/tests/fixtures/in-repository.ts)
- [mods/diff/tests/fixtures/index.ts](mods/diff/tests/fixtures/index.ts)
- [mods/diff/tests/fixtures/wheel-over-list.ts](mods/diff/tests/fixtures/wheel-over-list.ts)
- [mods/diff/tests/register.test.ts](mods/diff/tests/register.test.ts)
- [mods/diff/tests/views.test.ts](mods/diff/tests/views.test.ts)
- [mods/sec-default/README.md](mods/sec-default/README.md)
- [mods/sec-default/hooks/held-verdict/ask-kind.ts](mods/sec-default/hooks/held-verdict/ask-kind.ts)
- [mods/sec-default/hooks/held-verdict/held-kind.ts](mods/sec-default/hooks/held-verdict/held-kind.ts)
- [mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts](mods/sec-default/hooks/held-verdict/verdicts/holds-over.ts)
- [mods/sec-default/hooks/held-verdict/verdicts/index.ts](mods/sec-default/hooks/held-verdict/verdicts/index.ts)
- [mods/sec-default/hooks/held-verdict/verdicts/is-same-verdict.ts](mods/sec-default/hooks/held-verdict/verdicts/is-same-verdict.ts)
- [mods/sec-default/hooks/register.ts](mods/sec-default/hooks/register.ts)
- [mods/sec-default/tests/fixtures/tool-check/checked.ts](mods/sec-default/tests/fixtures/tool-check/checked.ts)
- [mods/sec-default/tests/fixtures/tool-check/host-ask.ts](mods/sec-default/tests/fixtures/tool-check/host-ask.ts)
- [mods/sec-default/tests/held-verdict.test.ts](mods/sec-default/tests/held-verdict.test.ts)
- [mods/sec-default/tests/register.test.ts](mods/sec-default/tests/register.test.ts)
- [mods/telemetry/tests/fixtures/first-party-session.ts](mods/telemetry/tests/fixtures/first-party-session.ts)
- [mods/telemetry/tests/fixtures/index.ts](mods/telemetry/tests/fixtures/index.ts)
- [mods/telemetry/tests/register.test.ts](mods/telemetry/tests/register.test.ts)
- [mods/types/claude-code.d.ts](mods/types/claude-code.d.ts)

</details>



This page provides technical definitions for codebase-specific terms, architectural patterns, and jargon used within the Claude Code project (`https://github.com/anthropics/claude-code`). It bridges natural language concepts to precise code entities, classes, and file paths across the repository.

---

## Core Architecture & Plugin System Terms

### Mod
A built-in Claude Code plugin whose behavior resides in a dedicated hooks module [mods/README.md:3-6](). Mods implement a `register(on, options)` entry point and are bundled directly into the Claude Code binary [mods/README.md:3-6]().
*   **Code Pointers**: First-party mods include `sec-default`, `diff`, `telemetry`, and `agents-md` [mods/README.md:10-13]().
*   **Sources**: [mods/README.md:3-13]()

### Register
The primary export function required by a mod or plugin's hooks module, invoked by the engine to set up event subscriptions [mods/diff/hooks/register.ts:42-45]().
*   **Signature**: `export function register(on: On)` [mods/diff/hooks/register.ts:42-45]()
*   **Sources**: [mods/diff/hooks/register.ts:42-45]()

### EngineInterface (`$`)
The core programmatic interface of the Claude Code engine, exposed to hooks as the `$` parameter [mods/types/claude-code.d.ts:87-90](). It provides access to subsystems such as UI (`$.ui`), commands (`$.command`), filesystem (`$.fs`), process execution (`$.process`), store (`$.store`), and telemetry (`$.telemetry`) [mods/types/claude-code.d.ts:87-90]().
*   **Sources**: [mods/types/claude-code.d.ts:87-90]()

### Hook & Registrar (`On`)
An event listener mechanism paired with `On`, the registrar function passed to a mod's `register` function, used to bind event handlers to specific lifecycle events [mods/diff/hooks/register.ts:42-45]().
*   **Sources**: [mods/diff/hooks/register.ts:42-45]()

### Noun Contract
A mechanism for defining and extending the `EngineInterface` (`$`) with new capabilities (nouns) contributed by plugins or mods [mods/README.md:84-89](). Each mod defines its noun's type declarations in a `.d.ts` file and augments `EngineInterface` [mods/README.md:84-89]().
*   **Sources**: [mods/README.md:84-89]()

### StarNext
A pattern for narrowing the type of the `next` function in a hook chain, enabling specialized return types and provenance filtering based on event contexts [mods/README.md:3-6]().
*   **Sources**: [mods/README.md:3-6]()

### Tier
An organizational level used in testing and plugin execution priority (e.g., `prepend`, `user`, `append`, `builtin`) [mods/sec-default/README.md:3-10](). For example, `tier('builtin')` designates built-in test environments [mods/diff/tests/register.test.ts:11-11]().
*   **Sources**: [mods/sec-default/README.md:3-10](), [mods/diff/tests/register.test.ts:11-11]()

### Plugin
An external or packaged extension that adds custom commands, agents, or hooks to Claude Code [mods/README.md:3-6]().
*   **Sources**: [mods/README.md:3-6]()

### Skill
A set of domain-specific instructions or structured markdown documents (`SKILL.md`) bundled within a plugin to guide agent behavior and declare allowed tools [mods/README.md:1-14]().
*   **Sources**: [mods/README.md:1-14]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NaturalMod[""Built-in Plugin / Mod""]
        NaturalHook[""Event Hook Registration""]
    end

    subgraph "CodeEntitySpace"
        ModRegister["mods/diff/hooks/register.ts:register(on: On)"]
        EngineObject["mods/types/claude-code.d.ts:EngineInterface"]
    end

    NaturalMod --> ModRegister
    NaturalHook --> ModRegister
    ModRegister --> EngineObject
```
**Sources**: [mods/diff/hooks/register.ts:42-45](), [mods/types/claude-code.d.ts:87-90](), [mods/README.md:3-6]()

---

## Diff Mod Subsystem Terms

### PaneModel
The internal state object representing the layout, active view mode, selection ring, and windowing dimensions of the `/diff` pane [mods/diff/hooks/register.ts:77-78]().
*   **Code Pointers**: Initialized via `PaneState.INITIAL_MODEL` [mods/diff/hooks/register.ts:77-78]().
*   **Sources**: [mods/diff/hooks/register.ts:77-78]()

### Pinned Git
The state where the `diff` mod has verified and locked onto a specific repository working directory path (`pin.cwd`) and epoch [mods/diff/hooks/register.ts:75-76]().
*   **Sources**: [mods/diff/hooks/register.ts:75-76]()

### Baseline
The Git reference point against which uncommitted working tree changes are compared (e.g., `HEAD`, session start, or merge-base with the default branch) [mods/diff/README.md:57-62]().
*   **Sources**: [mods/diff/README.md:57-62]()

### Armed Ask
A feature in the `diff` mod where a file's specific hunks are "armed" so they can be injected into the next prompt submission as context [mods/diff/README.md:54-56]().
*   **Sources**: [mods/diff/README.md:54-56]()

### Noise
Generated files, test files, and lockfiles that are categorized separately and folded by default within the `/diff` view unless explicitly requested [mods/diff/README.md:63-68]().
*   **Sources**: [mods/diff/README.md:63-68]()

---

## Security & Policy Subsystem Terms

### Held Verdict
A security mechanism implemented in the `sec-default` mod where user-tier plugin hook decisions are evaluated against enterprise organization policies during `tool.check` events [mods/sec-default/hooks/register.ts:111-148](). If a user mod attempts to loosen an organization policy, the organization's verdict is held [mods/sec-default/hooks/register.ts:111-148]().
*   **Sources**: [mods/sec-default/hooks/register.ts:111-148]()

### Managed Settings
Centrally managed configuration options (e.g., enterprise policies, managed MCP allowlists, strict rules) fetched from Anthropic's API or local enterprise templates, enforced outermost by `sec-default` [mods/sec-default/README.md:3-10]().
*   **Sources**: [mods/sec-default/README.md:3-10]()

### Sandbox
A restricted operating environment that isolates process execution, restricts network egress, and enforces file access permissions for tool operations [mods/README.md:1-14]().
*   **Sources**: [mods/README.md:1-14]()

### Gateway
An authenticated proxy service (`claude gateway`) that sits between Claude Code client applications and upstream LLM infrastructure providers like Google Vertex AI or Amazon Bedrock [CHANGELOG.md:6-18]().
*   **Sources**: [CHANGELOG.md:6-18]()

### OIDC Federation
OpenID Connect federation mechanism used for secure authentication across enterprise identity providers and cloud deployment environments [CHANGELOG.md:52-53]().
*   **Sources**: [CHANGELOG.md:52-53]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PolicyEnforcement[""Enterprise Security Policy & Held Verdict""]
    end

    subgraph "CodeEntitySpace"
        SecDefaultModule["mods/sec-default/hooks/register.ts"]
        ToolCheckHook["tool.check hook handler"]
        PolicyEval["mods/sec-default/hooks/policy/index.ts"]
    end

    PolicyEnforcement --> SecDefaultModule
    SecDefaultModule --> ToolCheckHook
    ToolCheckHook --> PolicyEval
```
**Sources**: [mods/sec-default/hooks/register.ts:111-148](), [mods/sec-default/README.md:3-10]()

---

## Infrastructure & Operational Terms

### MCP (Model Context Protocol)
An open standard protocol for connecting AI models to external data sources, tools, and custom servers [CHANGELOG.md:27-37](). Claude Code integrates MCP for dynamic tool discovery and execution via `$.mcp` [CHANGELOG.md:27-37]().
*   **Sources**: [CHANGELOG.md:27-37]()

### Compaction
The automated process of summarizing historical conversation turns and context blocks to prevent exceeding the LLM model's context window limits [CHANGELOG.md:40-41]().
*   **Sources**: [CHANGELOG.md:40-41]()

### Worktree
An isolated git working directory associated with a repository, enabling parallel execution of agent subtasks [mods/diff/tests/register.test.ts:14-30]().
*   **Sources**: [mods/diff/tests/register.test.ts:14-30]()

### Statsig
A feature flag and experimentation platform integration used for A/B testing, rollout gating, and event telemetry logging [CHANGELOG.md:1-9800]().
*   **Sources**: [CHANGELOG.md:1-9800]()

### Lifecycle Labels
Metadata tags applied to GitHub issues and pull requests to automate triage, deduplication, and workflow states [CHANGELOG.md:1-9800]().
*   **Sources**: [CHANGELOG.md:1-9800]()
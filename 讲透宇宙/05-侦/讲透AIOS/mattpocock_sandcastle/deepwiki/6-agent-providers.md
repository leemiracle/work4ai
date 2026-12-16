<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/sandcastle · page 6 Agent Providers · fetched 2026-11-16 -->

# Agent Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/AgentProvider.test.ts](src/AgentProvider.test.ts)
- [src/AgentProvider.ts](src/AgentProvider.ts)
- [src/index.ts](src/index.ts)

</details>



This page provides an overview of the `AgentProvider` interface and the six built-in agent implementations available in Sandcastle (`claudeCode`, `pi`, `codex`, `opencode`, `cursor`, `copilot`). Agent providers bridge the orchestration engine and specific AI coding tools by handling command construction, environment injection, and event stream parsing.

For deep technical details, see the child pages:
- [AgentProvider Interface](#6.1) — Covers the interface contract, `ParsedStreamEvent`, `AgentCommandOptions`, `TOOL_ARG_FIELDS`, argv guards, and custom providers.
- [Built-in Agents: claudeCode, pi, codex, opencode, cursor, copilot](#6.2) — Covers the six built-in agents, options types, thinking/effort levels, session capture/resume support, and defaults.

---

## The AgentProvider Interface

The `AgentProvider` interface is the core abstraction for all agent implementations. It defines the contract for generating shell commands and interpreting streaming output.

### Interface Mapping

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    Agent["CodingAgent"]
    Prompt["AgentPrompt"]
    Output["StreamingOutput"]
  end

  subgraph "CodeEntitySpace"
    Agent --- Provider["AgentProvider"]
    Prompt --- Options["AgentCommandOptions"]
    Output --- Event["ParsedStreamEvent"]
    
    Provider --> File["src/AgentProvider.ts"]
    Options --> File
    Event --> File
  end

  subgraph "OrchestrationLayer"
    Orch["Orchestrator"]
    Parser["parseStreamJsonLine"]
    Storage["AgentSessionStorage"]
  end

  Orch -- "calls" --> Provider
  Provider -- "returns" --> Event
  Event -- "consumed by" --> Parser
  Provider -- "manages" --> Storage
```
Sources: [src/AgentProvider.ts:36-53]()

Key components of the interface include:
*   **`buildPrintCommand`**: Generates a `PrintCommand` containing the shell command and optional `stdin` content to run the agent in "one-shot" mode. Using `stdin` avoids command-line length limits.
*   **`parseStreamLine`**: Converts raw stdout strings from the agent into an array of `ParsedStreamEvent` (text, tool_call, session_id, result, or usage) [src/AgentProvider.ts:36-53]().
*   **`sessionStorage`**: An optional `AgentSessionStorage` implementation providing logic for `captureSessions`, `resumeSession`, and `forkSession` [src/AgentProvider.ts:1-30]().
*   **`env`**: Required environment variables merged at launch time.

For details, see [AgentProvider Interface](#6.1).

Sources: [src/AgentProvider.ts:36-53](), [src/AgentProvider.ts:1-30]()

---

## Built-in Agents

Sandcastle ships with six built-in agent providers, each tailored to a specific CLI tool's output format and capabilities.

| Provider | Factory Function | CLI Tool | Primary Output Format |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `claudeCode()` | `claude` | `stream-json` |
| **Pi** | `pi()` | `pi` | JSON events (`message_update`) |
| **Codex** | `codex()` | `codex` | JSON events (`item.completed`) |
| **OpenCode** | `opencode()` | `opencode` | Standard JSON stream |
| **Cursor** | `cursor()` | `cursor` | `stream-json` + `tool_call` |
| **Copilot** | `copilot()` | `gh copilot` | CLI Text / JSON |

### Integration Flow

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant P as AgentProvider
    participant S as SandboxProvider

    O->>P: buildPrintCommand(options)
    P-->>O: PrintCommand
    O->>S: execStreaming(command, stdin)
    S-->>O: stdout line (JSON)
    O->>P: parseStreamLine(line)
    P-->>O: ParsedStreamEvent
    O->>O: Handle Tool / Update UI
```
Sources: [src/AgentProvider.ts:36-53](), [src/AgentProvider.ts:1-30]()

### Key Built-in Features
*   **Tool Call Allowlist**: Maps agent-specific tool names (like `Bash`, `WebSearch`, `WebFetch`, `Agent`, `Skill`) to the specific JSON fields containing their display arguments using `TOOL_ARG_FIELDS` [src/AgentProvider.ts:100-106]().
*   **Session Management**: Implements session persistence via `SessionStore.ts` helpers [src/AgentProvider.ts:1-30]().
*   **Effort Levels & Variants**: Supports provider-specific options such as effort levels in `claudeCode` and variants in `opencode`.

For details, see [Built-in Agents: claudeCode, pi, codex, opencode, cursor, copilot](#6.2).

Sources: [src/AgentProvider.ts:1-30](), [src/AgentProvider.ts:100-106]()

---


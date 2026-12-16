<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · page 6 AI Agent and Scripting · fetched 2026-11-19 -->

# AI Agent and Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/Agent.zig](src/agent/Agent.zig)
- [src/agent/SlashCommand.zig](src/agent/SlashCommand.zig)
- [src/agent/Spinner.zig](src/agent/Spinner.zig)
- [src/agent/Terminal.zig](src/agent/Terminal.zig)
- [src/agent/settings.zig](src/agent/settings.zig)
- [src/browser/tools.zig](src/browser/tools.zig)
- [src/mcp/tools.zig](src/mcp/tools.zig)
- [src/script/Recorder.zig](src/script/Recorder.zig)
- [src/script/Runtime.zig](src/script/Runtime.zig)
- [src/script/Schema.zig](src/script/Schema.zig)
- [src/script/command.zig](src/script/command.zig)

</details>



This section provides a high-level overview of the AI agent architecture integrated into the Lightpanda browser platform. It introduces the core components driving the large language model (LLM)-based agent, the interactive terminal user interface, the catalog of browser tools exposed as programmable actions, and the PandaScript JavaScript runtime environment. Each subsection or component is linked to dedicated child pages that contain detailed technical explanations and usage instructions. The components collectively enable natural language-driven browser automation, session scripting, and interaction recording.

---

## Overview

Lightpanda's AI Agent enables driving browser automation and data extraction tasks through natural language interfaces, leveraging LLMs orchestrated by the agent loop. The agent interprets user input and maps semantic intents to browser "tools" — operations like navigation, extraction, clicking, and filling forms — exposed as structured commands. These browser tools are mirrored in the PandaScript runtime, which allows replayable script generation and interactive scripting sessions.

The Agent presents a terminal-based Read-Eval-Print Loop (REPL) environment featuring syntax highlighting, command completion, slash commands, and a live spinner to indicate activity. The agent maintains context and state, manages credentials for LLM providers, handles conversation turns, and coordinates command execution alongside telemetry and tracing.

This parent page provides a conceptual bridge between natural language commands and underlying programmatic constructs, highlighting the critical interfaces and dataflows. For full implementation details, see the child pages:

- [Agent Loop and Providers](#6.1)
- [Terminal REPL and Slash Commands](#6.2)
- [Browser Tools and Actions](#6.3)
- [Script Runtime and Recorder](#6.4)

---

## 1. The LLM-driven Agent Loop

At the core lies the `Agent` component (`src/agent/Agent.zig`), which coordinates the conversation turns with an LLM provider client (`zenai.provider.Client`). It manages loading and persisting credentials, initializing the AI client, and interpreting user input into structured calls to browser tools (e.g., navigation, extraction).

Key aspects include:

- Maintaining conversation history with context-aware prompts.
- Enforcing guiding principles embedded in the system prompt (a formal "driver_guidance") to prevent hallucination, insist on verifying answers by cross-checking sources, and ensure tool calls represent every browser action.
- Integrating telemetry and tool usage tracing for diagnostics and analytics.
- Supporting script save/load functionality and embedding session-generated scripts into conversations.

The agent uses the `settings.zig` module to discover and manage AI model credentials, including OAuth tokens and environment keys, favoring provider detection and user selection in an order of precedence. LLM interactions use tailored prompt templates augmented by current dates and locale information to improve temporal context understanding.

### Diagram: From Natural Language to Agent Code Entity

```mermaid
flowchart LR
  NL["Natural Language Input"]
  AG[Agent Loop\n(src/agent/Agent.zig)]
  LLM["LLM Provider Client\n(zenai.provider.Client)"]
  SETTINGS["Credentials & Settings\n(src/agent/settings.zig)"]
  TOOLS["Browser Tool Catalog\n(src/browser/tools.zig)"]
  RECORDER["Session Recorder\n(src/script/Recorder.zig)"]

  NL --> AG
  AG --> LLM
  AG --> SETTINGS
  AG --> TOOLS
  AG --> RECORDER
```

Sources: `src/agent/Agent.zig:19-157`, `src/agent/settings.zig:19-155`, `src/browser/tools.zig:1-127`, `src/script/Recorder.zig:1-179`


---

## 2. Terminal REPL User Interface

The agent presents an interactive terminal UI implemented in `src/agent/Terminal.zig`. It supports:

- Line editing, completion, and history management using the `prompt_assist.zig` and the isocline library.
- Rendering markdown output with syntax highlight and pretty-printing.
- Displaying a spinner with live progress and tool call status (`Spinner.zig`).
- Handling `/slash` meta commands (help, quit, verbosity, model selection, etc.) managed in `src/agent/SlashCommand.zig`.
- Providing a seamless REPL experience that interleaves AI turns, tool execution results, and user commands naturally.

This terminal’s spinner visually indicates agent thinking and tool call activity. The REPL also supports multi-line inputs and coordinates command parsing to trigger either LLM-driven commands, tool invocations, or meta operations.

### Diagram: Terminal UI and Command Flow

```mermaid
flowchart LR
  USER["User Terminal Input"]
  TERMINAL["Terminal Interface\n(src/agent/Terminal.zig)"]
  SLASH["Slash Command Parser\n(src/agent/SlashCommand.zig)"]
  AGENT["Agent Loop\n(src/agent/Agent.zig)"]
  SPINNER["Spinner UI\n(src/agent/Spinner.zig)"]

  USER --> TERMINAL
  TERMINAL --> SLASH
  SLASH --> |Meta Commands| TERMINAL
  SLASH --> |Tool Calls| AGENT
  AGENT --> SPINNER
  SPINNER --> TERMINAL
```

Sources: `src/agent/Terminal.zig:1-167`, `src/agent/SlashCommand.zig:1-110`, `src/agent/Spinner.zig:1-184`, `src/agent/Agent.zig:1-157`

---

## 3. Browser Tool Catalog and Action Primitives

Browser tools are a set of atomic automation and extraction commands that the AI agent can call to interact with web content. The catalog is defined in `src/browser/tools.zig`, where each tool corresponds to an LLM-callable function such as:

- Navigation (`goto`)
- Extract data (`extract`, `markdown`, `html`)
- Interactions (`click`, `fill`, `press`, `hover`)
- Waiting primitives (`waitForSelector`, `waitForState`)
- Specialized tooling (`save` to emit scripts, session management tools)

Each tool defines detailed JSON schemas for input and output, supporting structured arguments and results. Annotations classify tools by clarity on side-effects and idempotency, crucial for agent decision-making and script replay safety.

The MCP server uses this catalog to expose tools as a JSON-RPC protocol for AI integration. The tools also underpin the runtime commands accessible in PandaScript.

### Diagram: Mapping Browser Tools to MCP and Runtime

```mermaid
flowchart TB
  BT[Browser Tools\n(src/browser/tools.zig)]
  MCP[MCP Tools\n(src/mcp/tools.zig)]
  RT[Script Runtime Primitives\n(src/script/Runtime.zig)]

  BT --> MCP
  BT --> RT
```

Sources: `src/browser/tools.zig:1-127`, `src/mcp/tools.zig:1-147`, `src/script/Runtime.zig:1-204`

---

## 4. PandaScript Runtime and Session Recorder

PandaScript is a JavaScript-based runtime (`src/script/Runtime.zig`) embedding recorded browser tool calls as primitives. It allows replaying recorded automation sessions and running user-authored scripts that call browser actions programmatically.

The runtime isolates a V8 environment for script execution and manages asynchronous operations such as page navigations and tool calls. It intercepts and routes console output, handles promise rejections, and maintains internal state for tool call lifecycles.

Session recording (`src/script/Recorder.zig`) captures a session’s commands, filtering and scrubbing secrets from the generated JavaScript script. It produces reusable agent scripts that correspond to the interactive REPL session steps, enabling persistence, script sharing, and collaboration.

Scripts retain a consistent API with the browser tools, ensuring recorded sessions can be reliably replayed by the runtime.

### Diagram: Interaction Between Runtime, Recorder, and Tools

```mermaid
flowchart LR
  RUNTIME[PandaScript Runtime\n(src/script/Runtime.zig)]
  RECORDER[Session Recorder\n(src/script/Recorder.zig)]
  TOOLS[Browser Tools Primitives\n(src/browser/tools.zig)]
  V8[V8 JavaScript Engine]

  RUNTIME --> TOOLS
  RUNTIME --> V8
  RUNTIME --> RECORDER
  RECORDER --> TOOLS
```

Sources: `src/script/Runtime.zig:1-204`, `src/script/Recorder.zig:1-179`, `src/browser/tools.zig:1-127`

---

## Summary and Further Reading

This section skims the surface of Lightpanda's AI agent architecture, bridging the natural language user interaction to the precise code entities implementing the agent loop, terminal UI, browser tool set, and script runtime. These components together enable a powerful AI-assisted browser automation framework.

For implementation details, usage patterns, and configuration options, see the following dedicated child pages:

- [Agent Loop and Providers](#6.1) — covers initialization, LLM credentials, conversation management, telemetry and tracing.
- [Terminal REPL and Slash Commands](#6.2) — details the terminal UI, line editing, command parsing, prompt assist, and meta slash commands.
- [Browser Tools and Actions](#6.3) — presents the browser tool catalog, automation primitives, element discovery and the node registry.
- [Script Runtime and Recorder](#6.4) — describes the PandaScript runtime environment, command schema, session recording and script generation with skills documentation.

---

# References

- `src/agent/Agent.zig:1-157`
- `src/agent/settings.zig:1-155`
- `src/browser/tools.zig:1-127`
- `src/mcp/tools.zig:1-147`
- `src/agent/Terminal.zig:1-167`
- `src/agent/SlashCommand.zig:1-110`
- `src/agent/Spinner.zig:1-184`
- `src/script/Runtime.zig:1-204`
- `src/script/Recorder.zig:1-179`

---


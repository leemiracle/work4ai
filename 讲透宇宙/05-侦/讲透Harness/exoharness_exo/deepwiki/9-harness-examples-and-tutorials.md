<!-- source: DeepWiki mcp.deepwiki.com · repo exoharness/exo · page 9 Harness Examples and Tutorials · fetched 2026-11-13 -->

# Harness Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exoharness/containers/pi-sandbox/Dockerfile](exoharness/containers/pi-sandbox/Dockerfile)
- [exoharness/docs/coding-agent-harnesses.md](exoharness/docs/coding-agent-harnesses.md)
- [exoharness/examples/typescript/pi-harness.ts](exoharness/examples/typescript/pi-harness.ts)
- [exoharness/scripts/agent-harness-e2e.ts](exoharness/scripts/agent-harness-e2e.ts)
- [website/docs-src/getting-started/installation.md](website/docs-src/getting-started/installation.md)
- [website/docs-src/tutorials/custom-coding-agent.md](website/docs-src/tutorials/custom-coding-agent.md)
- [website/docs-src/tutorials/write-your-own-agent.md](website/docs-src/tutorials/write-your-own-agent.md)

</details>



This page provides an overview of the example harnesses and tutorials included in the Exo repository. These examples demonstrate how to utilize the `exoharness` substrate to build diverse AI agents, ranging from general-purpose assistants to specialized coding agents and game-playing bots.

Exo is designed around a "Bitter Lesson" philosophy, where the harness provides the infrastructure (sandboxes, tools, event logs) and the model provides the intelligence. The examples below illustrate how to compose these elements using the TypeScript guest-side runtime.

## The Canonical Exo Harness

The "Canonical" harness is the reference implementation of a long-running, self-improving AI agent. It is the default agent launched by the `setup.sh` script and the `exo.sh` orchestration tool.

- **Composition**: It composes multiple specialized tool modules including `scheduler-tools`, `sandbox-tools`, `guardian-tools`, `memory-tools`, and `web-tools`.
- **Identity and Self-Mapping**: It uses `EXO_IDENTITY_PROMPT` to define its persona and references a `SELF.md` file to understand its own codebase.
- **Self-Maintenance**: Through `guardian_action`, the agent can build Exo, check service status, and restart its own runners.
- **External Connectivity**: It manages adapters for Slack, Discord, and other platforms, handling wakeups and outbound replies.

For details, see [The Canonical Exo Harness](#9.1).

**Sources:** [website/docs-src/getting-started/installation.md:33-37](), [website/docs-src/tutorials/write-your-own-agent.md:189-190]()

## TypeScript Harness Examples

The `exoharness/examples/typescript/` directory contains several focused harnesses that demonstrate specific capabilities or integration patterns. These serve as templates for building custom agents from scratch.

| Harness | Purpose |
| :--- | :--- |
| `basic-harness.ts` | A minimal template using the default `runResponsesHarnessTurn` loop [website/docs-src/tutorials/write-your-own-agent.md:43-44](). |
| `sysmon-harness.ts` | Demonstrates host-side tool integration (CPU/Memory) and live context injection [website/docs-src/tutorials/write-your-own-agent.md:19-20](). |
| `coding-agent-harness.ts` | A multi-step agent with a `shell` tool and a custom `todowrite` tool for plan persistence [website/docs-src/tutorials/custom-coding-agent.md:14-15](). |
| `pi-harness.ts` | Wraps the Pi coding agent (`pi --mode json`) to run inside an Exo sandbox [exoharness/examples/typescript/pi-harness.ts:1-7](). |
| `codex-harness.ts` | Example for Codex-style coding agents [exoharness/scripts/agent-harness-e2e.ts:97-97](). |
| `claude-code-harness.ts` | Integration example for Claude Code-like capabilities [exoharness/scripts/agent-harness-e2e.ts:106-106](). |

### The Turn Loop Hook Pattern
Most TypeScript examples use the `runResponsesHarnessTurn` utility, which provides two primary hooks for customization:
1.  `instructions(context)`: Returns the instruction messages for each model round [website/docs-src/tutorials/write-your-own-agent.md:47-48]().
2.  `registerTools(tools, context)`: Populates the tool registry for each model round [website/docs-src/tutorials/write-your-own-agent.md:49-50]().

For details, see [TypeScript Harness Examples](#9.2).

**Sources:** [website/docs-src/tutorials/write-your-own-agent.md:1-189](), [website/docs-src/tutorials/custom-coding-agent.md:1-192](), [exoharness/examples/typescript/pi-harness.ts:1-229]()

## Game Boy Agent Example

The Game Boy agent is a specialized tutorial demonstrating how to integrate Exo with external emulators and real-time state.

- **Integration**: It uses a `PyBoy` emulator running as an HTTP server to provide game state.
- **Visual Feedback**: The harness injects live screenshots and RAM state into the model's context every turn.
- **Game Tools**: It provides tools like `press_buttons` and `wait` (via `game-tools.ts`) to allow the agent to interact with the game world.

For details, see [Game Boy Agent Example](#9.3).

**Sources:** [exoharness/scripts/agent-harness-e2e.ts:203-214]() (Refers to harness check patterns)

## Architecture Mapping

The following diagrams bridge the gap between high-level tutorial concepts and the underlying code entities.

### From Harness Definition to Execution
This diagram shows how a TypeScript harness (like `sysmon-harness.ts`) interacts with the `@exo/harness` library and the host substrate.

```mermaid
graph TD
  subgraph "Guest Space (TypeScript)"
    A["defineHarness()"] --> B["runTurn(context)"]
    B --> C["runResponsesHarnessTurn()"]
    C --> D["instructions() hook"]
    C --> E["registerTools() hook"]
    E --> F["registerBuiltInTools()"]
    E --> G["defineTool() / registerLibraryTools()"]
  end

  subgraph "Host Space (Rust Substrate)"
    H["TypeScriptExecutor"] --> I["runner.ts (ProtocolClient)"]
    I <--- "JSON-RPC" ---> B
    J["ExoHarness (Trait)"] --> H
    K["EventLog"] --> J
  end
```
**Sources:** [website/docs-src/tutorials/write-your-own-agent.md:24-50](), [exoharness/examples/typescript/pi-harness.ts:204-207]()

### External Agent Wrapping (Pi Example)
This diagram illustrates how Exo wraps an external CLI agent like Pi, treating its internal steps as Exo events.

```mermaid
graph LR
  subgraph "Exo Host"
    TH["pi-harness.ts"] -- "startSandboxProcess()" --> S["Sandbox Container"]
  end

  subgraph "Sandbox Container"
    S -- "spawns" --> P["pi --mode json"]
  end

  subgraph "Event Translation"
    P -- "stdout (JSON lines)" --> JL["jsonLines()"]
    JL -- "map" --> E["eventsForPiEvent()"]
    E -- "yields" --> EV["toolRequestedEvent / messagesEvent"]
  end
```
**Sources:** [exoharness/examples/typescript/pi-harness.ts:51-67](), [exoharness/examples/typescript/pi-harness.ts:158-202](), [exoharness/containers/pi-sandbox/Dockerfile:1-25]()

---


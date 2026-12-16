<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/tui-test · page 8 Agent Integration · fetched 2026-11-22 -->

# Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [bindings/js/README.md](bindings/js/README.md)
- [bindings/python/README.md](bindings/python/README.md)
- [crates/tui-test-cli/src/agent_context.rs](crates/tui-test-cli/src/agent_context.rs)
- [crates/tui-test-cli/src/ansi.rs](crates/tui-test-cli/src/ansi.rs)
- [crates/tui-test-cli/src/console_input.rs](crates/tui-test-cli/src/console_input.rs)
- [crates/tui-test-cli/src/monitor.rs](crates/tui-test-cli/src/monitor.rs)

</details>



`tui-test` is designed as an "AI-native" toolset, providing structured programmatic and CLI interfaces that allow LLM-based agents to discover capabilities, understand the command surface without manual documentation parsing, and handle errors via a stable, machine-readable exit-code taxonomy.

For deep technical details, see the child pages:
- For the JSON schema, versioning, and self-documentation tools, see [Agent Context and Self-Documentation](#8.1).
- For the full mapping of error kinds and exit codes across CLI, FFI, and language bindings, see [Error and Exit Code Taxonomy](#8.2).

### Agent Discovery and Self-Documentation

The CLI provides dedicated commands to bridge the gap between natural language instructions and the technical command space. These commands allow an agent to self-correct and explore the available capabilities dynamically:

*   **`agent-context`**: Prints a versioned JSON schema of the entire CLI surface, derived directly from the underlying command model to prevent drift [crates/tui-test-cli/src/agent_context.rs:1-34]().
*   **`usage`**: Provides a high-level cheatsheet of common patterns and command invocation styles.
*   **`skill`**: Outputs a long-form workflow guide based on `SKILL.md` that explains terminal sessions, PTY interaction, and locator assertions [SKILL.md:1-19]().

For details on the JSON schema and how to use these commands, see [Agent Context and Self-Documentation](#8.1).

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_INTENT[""Check if the server started""]
        NL_HELP[""How do I send a Ctrl+C?""]
    end

    subgraph "Code Entity Space (tui-test CLI)"
        direction LR
        CMD_CONTEXT["agent_context::render"]
        CMD_SKILL["SKILL.md"]
        CMD_EXPECT["expect"]
        CMD_PRESS["press"]
    end

    NL_INTENT -->|"Agent decides to use"| CMD_EXPECT
    NL_HELP -->|"Agent queries"| CMD_CONTEXT
    NL_HELP -->|"Agent reads"| CMD_SKILL
    CMD_CONTEXT -.->|"Describes"| CMD_PRESS
    CMD_SKILL -.->|"Explains"| CMD_EXPECT
```
Sources: [crates/tui-test-cli/src/agent_context.rs:1-34](), [SKILL.md:1-118]()

### Skill Quick-Start

To enable an agent to use `tui-test` effectively within a repository, the workflow guide can be projected into standard agent directories:

```sh
# Install the workflow guide for the agent to reference
mkdir -p .agents/skills/tui-test && tui-test skill > .agents/skills/tui-test/SKILL.md
```
Sources: [SKILL.md:1-20]()

### Stable Exit-Code Taxonomy

Unlike standard CLIs that often return generic error codes, `tui-test` implements a stable exit-code taxonomy. This allows agents to immediately distinguish between a logical assertion failure and a transport or usage error.

| Code | Meaning | Implementation Reference |
| :--- | :--- | :--- |
| `0` | Success | `Response::Ok` [crates/tui-test-cli/src/agent_context.rs:36-45]() |
| `1` | Assertion or wait condition not met | `Response::Failure` [crates/tui-test-cli/src/agent_context.rs:36-45]() |
| `2` | Usage / invalid argument | Argument parsing / validation [crates/tui-test-cli/src/agent_context.rs:36-45]() |
| `3` | No active session | Session missing / uninitialized [crates/tui-test-cli/src/agent_context.rs:36-45]() |
| `4` | Daemon or IPC error | Transport / socket failure [crates/tui-test-cli/src/agent_context.rs:36-45]() |
| `5` | Internal error | Panic or unexpected state [crates/tui-test-cli/src/agent_context.rs:36-45]() |

For a complete breakdown of error categories across bindings and FFI, see [Error and Exit Code Taxonomy](#8.2).

**Error Handling Flow**
```mermaid
graph TD
    CLI["Cli::command()"] --> REQ["build_request()"]
    REQ -->|"Invalid Args"| E2["Exit 2 (Usage)"]
    REQ --> SEND["ipc::send()"]
    SEND -->|"Socket Error"| E4["Exit 4 (IPC)"]
    SEND --> RESP["print_response()"]
    RESP -->|"Response::Ok"| E0["Exit 0 (Success)"]
    RESP -->|"Response::Failure"| E1["Exit 1 (Assertion)"]
```
Sources: [crates/tui-test-cli/src/agent_context.rs:36-45]()

## Child Pages
- [Agent Context and Self-Documentation](#8.1) — Document the agent-context command output, versioned JSON schema, usage output, skill --add workflow, and the recipes reference.
- [Error and Exit Code Taxonomy](#8.2) — Document the error kinds (Assertion/Usage/NoSession/Internal) and their mapping to exit codes 1/2/3/5 across CLI, FFI and all language bindings.

---


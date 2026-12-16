<!-- source: DeepWiki mcp.deepwiki.com · repo aaif-goose/goose · extra page ACP & CLI Providers · fetched 2026-11-13 -->

# ACP & CLI Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/goose-provider-types/src/conversation.rs](crates/goose-provider-types/src/conversation.rs)
- [crates/goose-provider-types/src/conversation/message.rs](crates/goose-provider-types/src/conversation/message.rs)
- [crates/goose/src/acp/provider.rs](crates/goose/src/acp/provider.rs)
- [crates/goose/src/config/base.rs](crates/goose/src/config/base.rs)
- [crates/goose/src/providers/amp_acp.rs](crates/goose/src/providers/amp_acp.rs)
- [crates/goose/src/providers/base.rs](crates/goose/src/providers/base.rs)
- [crates/goose/src/providers/chatgpt_codex.rs](crates/goose/src/providers/chatgpt_codex.rs)
- [crates/goose/src/providers/claude_acp.rs](crates/goose/src/providers/claude_acp.rs)
- [crates/goose/src/providers/claude_code.rs](crates/goose/src/providers/claude_code.rs)
- [crates/goose/src/providers/codex.rs](crates/goose/src/providers/codex.rs)
- [crates/goose/src/providers/codex_acp.rs](crates/goose/src/providers/codex_acp.rs)
- [crates/goose/src/providers/copilot_acp.rs](crates/goose/src/providers/copilot_acp.rs)
- [crates/goose/src/providers/cursor_agent.rs](crates/goose/src/providers/cursor_agent.rs)
- [crates/goose/src/providers/gemini_cli.rs](crates/goose/src/providers/gemini_cli.rs)
- [crates/goose/src/providers/pi_acp.rs](crates/goose/src/providers/pi_acp.rs)
- [crates/goose/tests/providers.rs](crates/goose/tests/providers.rs)
- [documentation/blog/2026-03-19-use-goose-with-your-ai-subscription/index.md](documentation/blog/2026-03-19-use-goose-with-your-ai-subscription/index.md)
- [documentation/blog/2026-04-08-how-to-break-up-with-your-agent/header.png](documentation/blog/2026-04-08-how-to-break-up-with-your-agent/header.png)
- [documentation/blog/2026-04-08-how-to-break-up-with-your-agent/index.md](documentation/blog/2026-04-08-how-to-break-up-with-your-agent/index.md)
- [documentation/blog/2026-06-17-self-improving-agents-need-humans/index.md](documentation/blog/2026-06-17-self-improving-agents-need-humans/index.md)
- [documentation/blog/authors.yml](documentation/blog/authors.yml)
- [documentation/docs/guides/acp-providers.md](documentation/docs/guides/acp-providers.md)
- [documentation/docs/guides/cli-providers.md](documentation/docs/guides/cli-providers.md)
- [documentation/static/img/authors/douwe-osinga.png](documentation/static/img/authors/douwe-osinga.png)
- [documentation/static/img/blog/self-improving-agents-need-humans.png](documentation/static/img/blog/self-improving-agents-need-humans.png)

</details>



This page details the implementation of providers that integrate Goose with external agentic systems via the Agent Client Protocol (ACP) and those that wrap external command-line interfaces (CLI) as subprocesses.

Sources: [crates/goose/src/acp/provider.rs:1-175](), [crates/goose/tests/providers.rs:1-207]()

---

## Agent Client Protocol (ACP) Providers

The Agent Client Protocol (ACP) is a specialized communication layer designed to allow Goose to act as a client to other agentic systems. ACP implementations delegate reasoning and tool execution to an external agent server that speaks the ACP specification over JSON-RPC (typically via `stdio`).

### ACP Provider Registry

Goose implements several ACP-based providers that bridge the internal `Provider` trait to external agent processes:

| Provider | Implementation File | Purpose |
| :--- | :--- | :--- |
| `claude-acp` | [crates/goose/src/providers/claude_acp.rs:1-1]() | Connects to Anthropic's Claude Code via `claude-agent-acp`. |
| `codex-acp` | [crates/goose/src/providers/codex_acp.rs:1-45]() | Connects to OpenAI Codex via `codex-acp`. |
| `copilot-acp` | [crates/goose/src/providers/copilot_acp.rs:1-10]() | Connects to GitHub Copilot ACP implementations. |
| `pi-acp` | [crates/goose/src/providers/pi_acp.rs:1-25]() | Connects to Inflection Pi via `pi-acp`. |
| `amp-acp` | [crates/goose/src/providers/amp_acp.rs:1-10]() | Connects to AMP (Agent Management Platform) servers. |

Sources: [crates/goose/src/providers/claude_acp.rs:1-1](), [crates/goose/src/providers/codex_acp.rs:1-45](), [crates/goose/src/providers/copilot_acp.rs:1-10](), [crates/goose/src/providers/pi_acp.rs:1-25](), [crates/goose/src/providers/amp_acp.rs:1-10]()

---

## Data Flow & Architecture

The `AcpProvider` struct manages communication with an external ACP agent [crates/goose/src/acp/provider.rs:61-76](). It utilizes a background `ClientLoopGuard` which owns an `mpsc::Sender<ClientRequest>` and manages the OS thread running the subprocess event loop [crates/goose/src/acp/provider.rs:119-139]().

### ACP Provider Data Flow

```mermaid
graph TD
    subgraph "Goose Agent Loop"
        A["Agent::stream()"] -- "ModelConfig, Messages" --> B["AcpProvider::stream()"]
    end

    subgraph "ACP Provider Implementation"
        B -- "ClientRequest::Prompt" --> C["AcpClientLoop (Thread)"]
        C -- "JSON-RPC over Stdio" --> D["External Subprocess (e.g. claude-agent-acp)"]
    end

    subgraph "External Agent"
        D -- "Tool Execution" --> E["Internal Tools"]
        E --> D
        D -- "ACP Notifications" --> C
    end

    C -- "AcpUpdate::Text / Thought" --> B
    B -- "MessageStream" --> A
```

Sources: [crates/goose/src/acp/provider.rs:61-163](), [crates/goose/src/acp/provider.rs:176-210]()

The `AcpProvider` manages session state and supports dynamic model switching by issuing `SetConfigOption` requests whenever a `model_config_option_id` is defined [crates/goose/src/acp/provider.rs:70-74](). It also handles `PermissionRequest` updates, routing them through the Goose security pipeline [crates/goose/src/acp/provider.rs:157-160]().

Sources: [crates/goose/src/acp/provider.rs:61-163](), [crates/goose/src/acp/provider.rs:176-210]()

---

## CLI Subprocess Providers

CLI providers wrap standalone command-line agents and manage them as one-shot or persistent subprocesses. These providers are deprecated in favor of ACP providers but remain supported for backward compatibility [documentation/docs/guides/cli-providers.md:10-18]().

### Claude Code
The `ClaudeCodeProvider` integrates with Anthropic's CLI utility. It uses a custom `ControlRequest` protocol [crates/goose/src/providers/claude_code.rs:71-76]() to manage session lifecycle (`initialize` and `set_model` subtypes) [crates/goose/src/providers/claude_code.rs:81-86]().
- **Tool Permissions**: Bridged via `IncomingRequestBody::CanUseTool` [crates/goose/src/providers/claude_code.rs:127-136]().
- **Process Management**: Encapsulated within `CliProcess` [crates/goose/src/providers/claude_code.rs:150-161]().

Sources: [crates/goose/src/providers/claude_code.rs:71-161]()

### OpenAI Codex
The `CodexProvider` [crates/goose/src/providers/codex.rs:43-54]() executes the `codex exec` subprocess [crates/goose/src/providers/codex.rs:150]().
- **Reasoning Effort**: Maps `ThinkingEffort` to Codex configuration levels (`none`, `low`, `medium`, `high`, `xhigh`) [crates/goose/src/providers/codex.rs:71-83]().
- **Permission Flags**: Applies mode-specific flags such as `--yolo` for `GooseMode::Auto` [crates/goose/src/providers/codex.rs:87-108]().

Sources: [crates/goose/src/providers/codex.rs:43-108](), [crates/goose/src/providers/codex.rs:150]()

### Cursor Agent & Gemini CLI
- **Cursor Agent**: Wraps the `cursor-agent` binary and inspects authentication status via `cursor-agent status` [crates/goose/src/providers/cursor_agent.rs:42-71]().
- **Gemini CLI**: Executes Gemini models using `--output-format stream-json` [crates/goose/src/providers/gemini_cli.rs:37-119]().

Sources: [crates/goose/src/providers/cursor_agent.rs:42-71](), [crates/goose/src/providers/gemini_cli.rs:37-119]()

---

## OAuth-Based Authentication Flows

Certain providers implement custom OAuth and device code flows to authenticate with backend services without requiring manual token entry.

- **ChatGPT Codex**: Implements an OAuth callback server on port `1455` targeting `chatgpt.com/backend-api/codex` [crates/goose/src/providers/chatgpt_codex.rs:37-43]().
- **Gemini OAuth**: Implements an installed-app flow (RFC 8628) to authenticate against Google Cloud Code Assist endpoints.

Sources: [crates/goose/src/providers/chatgpt_codex.rs:37-43]()

---

## Bridging Natural Language to Code Entities

To connect high-level concepts and system names with the underlying implementation codebase, the following diagrams bridge natural language space to code entity space.

### Diagram 1: ACP Protocol Entity Mapping

```mermaid
classDiagram
    class "AcpProvider" {
        +connect()
        +stream()
    }
    class "AcpProviderConfig" {
        +command: PathBuf
        +work_dir: PathBuf
        +mcp_servers: Vec<McpServer>
    }
    class "ClientRequest" {
        +NewSession
        +LoadSession
        +Prompt
    }
    class "AcpUpdate" {
        +Text(TextContent)
        +Thought(String)
        +ToolCallStart
    }

    AcpProvider --> AcpProviderConfig : "reads config"
    AcpProvider --> ClientRequest : "dispatches channel"
    ClientRequest --> AcpUpdate : "yields stream"
```
Sources: [crates/goose/src/acp/provider.rs:61-163]()

### Diagram 2: CLI Subprocess Provider Mapping

```mermaid
classDiagram
    class "CodexProvider" {
        +command: PathBuf
        +skip_git_check: bool
        +execute_command()
    }
    class "ClaudeCodeProvider" {
        +CliProcess
        +send_control_request()
    }
    class "GeminiCliProvider" {
        +build_command()
        +spawn_command()
    }
    class "CursorAgentProvider" {
        +prepare_cli_command()
        +list_models_from_cli()
    }

    CodexProvider --> "Command" : "spawns codex exec"
    ClaudeCodeProvider --> "CliProcess" : "manages child"
    GeminiCliProvider --> "GeminiCliProcess" : "pipes stream-json"
    CursorAgentProvider --> "Command" : "queries cursor-agent status"
```
Sources: [crates/goose/src/providers/codex.rs:43-150](), [crates/goose/src/providers/claude_code.rs:150-161](), [crates/goose/src/providers/gemini_cli.rs:37-120](), [crates/goose/src/providers/cursor_agent.rs:42-80]()

---

## Testing Infrastructure

ACP and CLI providers are verified via integration tests simulating external server communication:
- **ACP Server Tests**: `crates/goose/tests/acp_server_test.rs` validates server-side dispatch behavior.
- **ACP Fixtures**: `crates/goose/tests/acp_fixtures/mod.rs` supplies mock ACP agents for verifying client provider correctness.

Sources: [crates/goose/tests/providers.rs:1-974]()

---


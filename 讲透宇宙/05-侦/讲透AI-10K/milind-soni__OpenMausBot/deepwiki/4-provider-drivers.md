<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · page 4 Provider Drivers · fetched 2026-11-19 -->

# Provider Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/verification/chatgpt-plan.md](docs/verification/chatgpt-plan.md)
- [docs/verification/claude-account.md](docs/verification/claude-account.md)
- [docs/verification/engines-ui.md](docs/verification/engines-ui.md)
- [docs/verification/evidence/claude-account/confirmation.png](docs/verification/evidence/claude-account/confirmation.png)
- [scripts/verify-claude-account.ts](scripts/verify-claude-account.ts)
- [scripts/verify-engines-ui.ts](scripts/verify-engines-ui.ts)
- [server/contracts.ts](server/contracts.ts)
- [server/drivers/builtIn.ts](server/drivers/builtIn.ts)
- [server/drivers/claude.test.ts](server/drivers/claude.test.ts)
- [server/drivers/claude.ts](server/drivers/claude.ts)
- [server/drivers/codex-mcp-names.test.ts](server/drivers/codex-mcp-names.test.ts)
- [server/drivers/codex-mcp-names.ts](server/drivers/codex-mcp-names.ts)
- [server/drivers/codex.test.ts](server/drivers/codex.test.ts)
- [server/drivers/codex.ts](server/drivers/codex.ts)
- [server/drivers/grok.test.ts](server/drivers/grok.test.ts)
- [server/drivers/grok.ts](server/drivers/grok.ts)
- [server/tested-ai.e2e.test.ts](server/tested-ai.e2e.test.ts)
- [server/testing/fake-claude-cli.ts](server/testing/fake-claude-cli.ts)
- [server/testing/fake-claude-dump.test.ts](server/testing/fake-claude-dump.test.ts)
- [server/testing/fake-codex-app-server.ts](server/testing/fake-codex-app-server.ts)
- [shared/tool-scope-support.ts](shared/tool-scope-support.ts)
- [src/components/EngineLibrary.test.ts](src/components/EngineLibrary.test.ts)
- [src/components/EngineLibrary.tsx](src/components/EngineLibrary.tsx)
- [src/components/ProviderIcons.tsx](src/components/ProviderIcons.tsx)
- [src/components/SidebarBotMenu.tsx](src/components/SidebarBotMenu.tsx)
- [src/components/SidebarBotRead.test.ts](src/components/SidebarBotRead.test.ts)
- [src/components/provider-mark-fade.test.ts](src/components/provider-mark-fade.test.ts)
- [src/components/provider-mark-fade.ts](src/components/provider-mark-fade.ts)

</details>



Provider Drivers serve as the core execution engines in OpenMausBot, implementing the **Driver SPI** (Service Provider Interface) defined in `server/contracts.ts` [server/contracts.ts:1-144](). They enable the harness to interact with diverse LLMs, coding agent CLIs, and cloud APIs through a uniform protocol, handling process management, network streaming, and protocol normalization into standard `RuntimeEvent` streams [server/contracts.ts:18-23]().

The system utilizes two primary interaction patterns:
1. **CLI-Subprocess**: Spawning external agent binaries (such as `claude`, `codex`, or `pi`) and communicating over `stdio` via JSON-RPC or NDJSON [server/drivers/claude.ts:1-10](), [server/drivers/codex.ts:1-8]().
2. **API-Call**: Communicating directly with cloud LLM providers (such as xAI/Grok, OpenAI, or Minimax) via HTTP/SSE, where the harness manages the underlying conversation transcripts [server/drivers/grok.ts:1-5]().

Sources: [server/contracts.ts:1-144](), [server/drivers/claude.ts:1-10](), [server/drivers/codex.ts:1-8](), [server/drivers/grok.ts:1-5]()

## The Driver SPI

All built-in and custom drivers conform to the `ProviderDriver` interface, acting as factories that instantiate `ProviderInstance` and active adapter runtimes [server/contracts.ts:24-144]().

### Driver SPI Core Entities

| Entity | Role | Location |
| :--- | :--- | :--- |
| `ProviderDriver` | Static definition including metadata, configuration decoding, and model catalog descriptors. | [server/contracts.ts:27-36]() |
| `ProviderInstance` | Active provider configuration envelope and capability state wrapper. | [server/contracts.ts:28-29]() |
| `ProviderAdapter` | Runtime interface handling turns, streaming events, and interruptions. | [server/contracts.ts:30-35]() |
| `RuntimeEvent` | Canonical normalized event stream format consumed by the harness and UI. | [server/contracts.ts:18-23]() |

### Driver SPI Architecture Diagram
This diagram bridges natural language configuration intent to the corresponding code entities in the harness server.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Claude Coding Agent""]
        B[""User Bot Instance""]
    end

    subgraph "Code Entity Space"
        Config[""InstanceConfig [server/contracts.ts:103-116]""]
        Driver[""ProviderDriver [server/contracts.ts:27]""]
        Instance[""ProviderInstance [server/contracts.ts:28]""]
        Adapter[""ProviderAdapter [server/contracts.ts:30]""]
        
        Config -->|Passed to| Driver
        Driver -->|creates| Instance
        Instance -->|exposes| Adapter
        Adapter -->|sends turns| Process[""Subprocess / HTTP API""]
    end
    
    A --- Driver
    B --- Instance
```
Sources: [server/contracts.ts:24-116]()

## Built-in Drivers Overview

OpenMausBot ships with a comprehensive suite of drivers registered in the static built-in array `BUILT_IN_DRIVERS` [server/drivers/builtIn.ts:30-58](). Each driver wraps a specific agent interface or API standard.

### Claude Driver & Permission Proxy
Spawns the Anthropic `claude` CLI subprocess using stream-json protocol [server/drivers/claude.ts:1-5](). Features per-turn process isolation, `--resume` session tracking, MCP tool injection, environment scrubbing, and a Unix socket permission broker for computer-use tasks [server/drivers/claude.ts:7-13]().
* For details, see [Claude Driver & Permission Proxy](#4.1)

### Codex Driver
Drives the OpenAI Codex agent CLI via its app-server JSON-RPC protocol over `stdio` [server/drivers/codex.ts:10-14](). Manages initialization, thread resume cursors, model catalogs, and server-to-client approval requests [server/drivers/codex.ts:10-16]().
* For details, see [Codex Driver](#4.2)

### ACP Driver Framework & Implementations
Implements the generic **Agent Client Protocol** (JSON-RPC 2.0 over stdio) powering multiple coding agents including Grok, Gemini, Kimi, Droid, Cursor, Qwen, and OpenCode-Go [server/drivers/builtIn.ts:30-58]().
* For details, see [ACP Driver Framework & Implementations](#4.3)

### Pi Driver & MCP Extension
Interfaces with the `pi` coding agent using JSON-RPC `rpc` mode [server/drivers/pi.ts](). Integrates session switching, BYOK models, and the `pi-mcp-extension` bridge for bundle-server packaging.
* For details, see [Pi Driver & MCP Extension](#4.4)

### OpenAI-Compatible & API Drivers
Covers direct API integrations such as `OpenAICompatDriver`, `GrokDriver`, `MinimaxDriver`, and companion chat runtimes [server/drivers/builtIn.ts:20-29](). Manages local injection matrices for routing models to oMLX, Ollama, or LM Studio [server/drivers/grok.ts:1-63]().
* For details, see [OpenAI-Compatible & API Drivers](#4.5)

### Antigravity Driver & Managed Runtime
Manages downstream managed runtimes, automated release channel installation, ACP bridging, process supervision, and robust kill-tree cleanup handling.
* For details, see [Antigravity Driver & Managed Runtime](#4.6)

### Agent-to-Agent Comms & Delegation
Provides MCP tools and delegation queues (`agents-proxy.ts`) enabling peer bots to collaborate, request approvals, and maintain a shared roster under chief-of-staff supervision.
* For details, see [Agent-to-Agent Comms & Delegation](#4.7)

### Model Picker & Engine Setup
Exposes UI components (`ModelPicker.tsx`, `EngineSetup.tsx`) and registry descriptions (`registry.describe()`) to configure local PATH discovery and bot settings dialog models.
* For details, see [Model Picker & Engine Setup](#4.8)

Sources: [server/drivers/builtIn.ts:30-58](), [server/drivers/claude.ts:1-15](), [server/drivers/codex.ts:10-16](), [server/drivers/grok.ts:1-63]()

## Communication Patterns & Protocol Normalization

Drivers translate heterogeneous upstream formats—such as NDJSON CLI streams, JSON-RPC notifications, or OpenAI-compatible SSE chunks—into unified `RuntimeEvent` objects [server/contracts.ts:18-23]().

### Event Normalization Architecture Diagram
This diagram illustrates how diverse provider outputs are normalized into canonical harness events.

```mermaid
graph LR
    subgraph "Natural Language Space"
        P1[""Claude NDJSON Stream""]
        P2[""Codex JSON-RPC Stream""]
        P3[""xAI API SSE Stream""]
    end

    subgraph "Code Entity Space"
        Map1[""ClaudeDriver [server/drivers/claude.ts]""]
        Map2[""CodexDriver [server/drivers/codex.ts]""]
        Map3[""GrokDriver [server/drivers/grok.ts]""]
        RE[""RuntimeEvent [server/contracts.ts:18-23]""]
    end

    P1 --> Map1 --> RE
    P2 --> Map2 --> RE
    P3 --> Map3 --> RE
```
Sources: [server/contracts.ts:18-23](), [server/drivers/claude.ts:1-20](), [server/drivers/codex.ts:1-15](), [server/drivers/grok.ts:1-63]()

---


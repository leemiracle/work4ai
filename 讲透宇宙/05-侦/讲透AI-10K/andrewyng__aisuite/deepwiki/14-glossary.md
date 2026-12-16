<!-- source: DeepWiki mcp.deepwiki.com · repo andrewyng/aisuite · page 14 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [aisuite/__init__.py](aisuite/__init__.py)
- [aisuite/agents/context.py](aisuite/agents/context.py)
- [aisuite/agents/runner.py](aisuite/agents/runner.py)
- [aisuite/agents/types.py](aisuite/agents/types.py)
- [aisuite/client.py](aisuite/client.py)
- [aisuite/framework/message.py](aisuite/framework/message.py)
- [aisuite/framework/parameter_mapper.py](aisuite/framework/parameter_mapper.py)
- [aisuite/mcp/client.py](aisuite/mcp/client.py)
- [aisuite/mcp/config.py](aisuite/mcp/config.py)
- [aisuite/mcp/schema_converter.py](aisuite/mcp/schema_converter.py)
- [aisuite/provider.py](aisuite/provider.py)
- [aisuite/providers/__init__.py](aisuite/providers/__init__.py)
- [aisuite/providers/deepgram_provider.py](aisuite/providers/deepgram_provider.py)
- [aisuite/providers/google_provider.py](aisuite/providers/google_provider.py)
- [aisuite/providers/openai_provider.py](aisuite/providers/openai_provider.py)
- [docs/agents-quickstart.md](docs/agents-quickstart.md)
- [docs/chat-completions-quickstart.md](docs/chat-completions-quickstart.md)
- [docs/opencoworker-quickstart.md](docs/opencoworker-quickstart.md)
- [examples/agents/simple_agent.py](examples/agents/simple_agent.py)
- [examples/asr_example.ipynb](examples/asr_example.ipynb)
- [examples/mcp_config_dict_example.py](examples/mcp_config_dict_example.py)
- [examples/mcp_http_example.py](examples/mcp_http_example.py)
- [platform/coworker/agent.py](platform/coworker/agent.py)
- [platform/coworker/engine.py](platform/coworker/engine.py)
- [platform/coworker/permissions.py](platform/coworker/permissions.py)
- [platform/surfaces/gui/src/components/Composer.tsx](platform/surfaces/gui/src/components/Composer.tsx)
- [platform/tests/test_plan_mode.py](platform/tests/test_plan_mode.py)
- [tests/agents/test_agent_integration_flows.py](tests/agents/test_agent_integration_flows.py)
- [tests/agents/test_trace_output.py](tests/agents/test_trace_output.py)
- [tests/mcp/README.md](tests/mcp/README.md)
- [tests/mcp/conftest.py](tests/mcp/conftest.py)
- [tests/mcp/test_client.py](tests/mcp/test_client.py)
- [tests/mcp/test_http_llm_e2e.py](tests/mcp/test_http_llm_e2e.py)
- [tests/mcp/test_http_transport.py](tests/mcp/test_http_transport.py)
- [tests/mcp/test_llm_e2e.py](tests/mcp/test_llm_e2e.py)
- [tests/providers/test_deepgram_provider.py](tests/providers/test_deepgram_provider.py)
- [tests/providers/test_google_provider.py](tests/providers/test_google_provider.py)
- [tests/providers/test_openai_provider.py](tests/providers/test_openai_provider.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the `aisuite` repository. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the system.

## Core System Concepts

### Client
The primary entry point for users of the library. The `Client` class manages provider configurations and lazily initializes specific provider instances (e.g., OpenAI, Anthropic) as they are requested through the `chat` or `audio` properties [aisuite/client.py:23-56]().

### Provider
A concrete implementation of the `Provider` abstract base class that wraps a specific vendor's SDK (e.g., `OpenaiProvider`, `AnthropicProvider`) [aisuite/provider.py:23-32](). Each provider must implement `chat_completions_create` and optionally provide an `audio` interface for ASR [aisuite/provider.py:28-31]().

### ProviderFactory
A factory class that uses dynamic loading to instantiate providers based on a string key (e.g., "openai"). It maps a `provider_key` to a module in `aisuite/providers/` following the convention `<provider_key>_provider.py` [aisuite/provider.py:34-66]().

### Message Converter / Transformer
A utility class used by providers to translate between the unified `aisuite` message format (which follows OpenAI's schema) and the specific schema required by a provider's SDK [aisuite/providers/openai_provider.py:33](). For example, `GoogleMessageConverter` translates `assistant` roles to `model` and handles Vertex AI's specific `Content` and `Part` objects [aisuite/providers/google_provider.py:36-114]().

**Data Flow: Chat Completion Request**

```mermaid
graph TD
    User["User Code"] -- "client.chat.completions.create(model='provider:model', ...)" --> Client["aisuite.Client"]
    Client -- "get_supported_providers()" --> PF["ProviderFactory"]
    PF -- "importlib.import_module()" --> P["Specific Provider (e.g. OpenaiProvider)"]
    P -- "transformer.convert_request(messages)" --> Conv["MessageConverter"]
    Conv -- "Provider-specific Schema" --> SDK["Vendor SDK (e.g. openai-python)"]
    SDK -- "Raw API Response" --> P
    P -- "transformer.convert_response()" --> Client
    Client -- "ChatCompletionResponse" --> User
```
Sources: [aisuite/client.py:116-143](), [aisuite/provider.py:34-58](), [aisuite/providers/openai_provider.py:39-51]()

---

## Tooling and MCP

### MCP (Model Context Protocol)
An open protocol that enables LLMs to access external tools and data through a standardized interface. In `aisuite`, `MCPClient` manages connections to MCP servers via `stdio` or `http` transports [aisuite/mcp/client.py:34-65]().

### Tool Wrapper
A mechanism that takes an MCP tool definition and wraps it into a Python callable that `aisuite` can execute during a `max_turns` loop [aisuite/mcp/client.py:30]().

### max_turns
A parameter in `client.chat.completions.create` that enables automatic multi-turn execution. If the model returns `tool_calls`, `aisuite` will execute the tools and send the results back to the model automatically, up to the `max_turns` limit [README.md:107-133]().

---

## Agents API

### Agent
A high-level dataclass representing a configured AI entity with a specific `model`, `instructions`, and a set of `tools` [README.md:145-150]().

### Runner
The execution engine for the Agents API. `Runner.run()` manages the conversation state and the loop of interactions between the model and the tools [README.md:152-154]().

### Toolkit
A collection of related tools that can be attached to an Agent. Built-in toolkits include `files`, `git`, and `shell` [README.md:149]().

---

## OpenCoworker Platform

### TurnEngine
The core execution loop for the OpenCoworker desktop application. It handles asynchronous event emission, tool execution concurrency (reads vs. writes), and integrates with the `PermissionEngine` for user approvals [platform/coworker/engine.py:1-11]().

### PermissionEngine / Mode
A system that governs what an agent is allowed to do. It supports different `Modes`:
*   **Discuss**: Read-only exploration [platform/coworker/agent.py:40-43]().
*   **Plan**: The agent must propose a plan using `propose_plan` before execution [platform/coworker/agent.py:47-52]().
*   **Interactive**: Standard mode requiring per-action approval for risky tools.

### Approver
A callback function used by the `TurnEngine` to request user permission for a specific tool execution [platform/coworker/engine.py:42]().

**Entity Mapping: Agent to Code Space**

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserReq["'Summarize this git repo'"]
        AgentConcept["'The Repo Assistant'"]
    end

    subgraph "Code Entity Space"
        A["Agent(name='repo-helper')"] -- "uses" --> T["aisuite.toolkits.git()"]
        R["Runner.run(agent, UserReq)"] -- "drives" --> C["aisuite.Client"]
        C -- "calls" --> P["aisuite.providers.anthropic_provider.AnthropicProvider"]
    end

    AgentConcept -.-> A
    UserReq -.-> R
```
Sources: [README.md:142-154](), [aisuite/client.py:23-28](), [platform/coworker/agent.py:94-115]()

---

## Audio (ASR)

### TranscriptionResult
The unified response format for audio transcription, designed to be compatible with OpenAI Whisper but extended to support features from other providers like Deepgram (e.g., `channels`, `alternatives`, `confidence`) [aisuite/framework/message.py:140-172]().

### StreamingTranscriptionChunk
A data structure representing a single incremental update during a streaming transcription session [aisuite/framework/message.py:174-188]().

**System Component Glossary Table**

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| `TranscriptionOptions` | [aisuite/framework/message.py:198]() | Unified configuration for ASR requests (language, sample rate, etc.). |
| `LocalExecutor` | [platform/coworker/agent.py:131]() | Component in OpenCoworker that executes shell commands on the local machine. |
| `MemoryStore` | [platform/coworker/agent.py:23]() | Interface for persisting agent "memories" across sessions. |
| `SecretStore` | [platform/coworker/agent.py:28]() | Secure storage for API keys and connector credentials. |
| `SkillLoader` | [platform/coworker/agent.py:29]() | System for dynamically loading complex multi-tool capabilities. |
| `TraceSink` | [aisuite/client.py:11]() | Destination for tracing events (e.g., `InMemory`, `Http`). |

Sources: [aisuite/framework/message.py:198-213](), [platform/coworker/agent.py:1-36](), [aisuite/client.py:1-20]()
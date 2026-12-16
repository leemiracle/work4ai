<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Hosted Tools · fetched 2026-11-13 -->

# Hosted Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/packages/foundry/README.md](python/packages/foundry/README.md)
- [python/packages/foundry/agent_framework_foundry/_agent.py](python/packages/foundry/agent_framework_foundry/_agent.py)
- [python/packages/foundry/agent_framework_foundry/_chat_client.py](python/packages/foundry/agent_framework_foundry/_chat_client.py)
- [python/packages/foundry/agent_framework_foundry/_embedding_client.py](python/packages/foundry/agent_framework_foundry/_embedding_client.py)
- [python/packages/foundry/agent_framework_foundry/_feature_usage.py](python/packages/foundry/agent_framework_foundry/_feature_usage.py)
- [python/packages/foundry/agent_framework_foundry/_tools.py](python/packages/foundry/agent_framework_foundry/_tools.py)
- [python/packages/foundry/tests/foundry/test_foundry_agent.py](python/packages/foundry/tests/foundry/test_foundry_agent.py)
- [python/packages/foundry/tests/foundry/test_foundry_chat_client.py](python/packages/foundry/tests/foundry/test_foundry_chat_client.py)
- [python/packages/foundry/tests/foundry/test_foundry_embedding_client.py](python/packages/foundry/tests/foundry/test_foundry_embedding_client.py)
- [python/packages/foundry_hosting/agent_framework_foundry_hosting/_responses.py](python/packages/foundry_hosting/agent_framework_foundry_hosting/_responses.py)
- [python/packages/foundry_hosting/agent_framework_foundry_hosting/_workflow_responses.py](python/packages/foundry_hosting/agent_framework_foundry_hosting/_workflow_responses.py)
- [python/packages/foundry_hosting/tests/foundry_hosting/test_native_responses.py](python/packages/foundry_hosting/tests/foundry_hosting/test_native_responses.py)
- [python/packages/foundry_hosting/tests/test_responses.py](python/packages/foundry_hosting/tests/test_responses.py)
- [python/packages/foundry_hosting/tests/test_responses_int.py](python/packages/foundry_hosting/tests/test_responses_int.py)
- [python/packages/nvidia/tests/nvidia/test_nvidia_embedding_client.py](python/packages/nvidia/tests/nvidia/test_nvidia_embedding_client.py)
- [python/packages/openai/AGENTS.md](python/packages/openai/AGENTS.md)
- [python/packages/openai/README.md](python/packages/openai/README.md)
- [python/packages/openai/agent_framework_openai/_chat_client.py](python/packages/openai/agent_framework_openai/_chat_client.py)
- [python/packages/openai/agent_framework_openai/_chat_completion_client.py](python/packages/openai/agent_framework_openai/_chat_completion_client.py)
- [python/packages/openai/agent_framework_openai/_embedding_client.py](python/packages/openai/agent_framework_openai/_embedding_client.py)
- [python/packages/openai/agent_framework_openai/_shared.py](python/packages/openai/agent_framework_openai/_shared.py)
- [python/packages/openai/tests/openai/conftest.py](python/packages/openai/tests/openai/conftest.py)
- [python/packages/openai/tests/openai/test_injected_client_model.py](python/packages/openai/tests/openai/test_injected_client_model.py)
- [python/packages/openai/tests/openai/test_openai_chat_client.py](python/packages/openai/tests/openai/test_openai_chat_client.py)
- [python/packages/openai/tests/openai/test_openai_chat_completion_client.py](python/packages/openai/tests/openai/test_openai_chat_completion_client.py)
- [python/packages/openai/tests/openai/test_openai_chat_completion_client_azure.py](python/packages/openai/tests/openai/test_openai_chat_completion_client_azure.py)
- [python/packages/openai/tests/openai/test_openai_embedding_client.py](python/packages/openai/tests/openai/test_openai_embedding_client.py)
- [python/packages/openai/tests/openai/test_openai_embedding_client_azure.py](python/packages/openai/tests/openai/test_openai_embedding_client_azure.py)
- [python/packages/openai/tests/openai/test_openai_shared.py](python/packages/openai/tests/openai/test_openai_shared.py)
- [python/packages/tools/README.md](python/packages/tools/README.md)
- [python/packages/tools/agent_framework_tools/shell/_docker.py](python/packages/tools/agent_framework_tools/shell/_docker.py)
- [python/packages/tools/agent_framework_tools/shell/_executor.py](python/packages/tools/agent_framework_tools/shell/_executor.py)
- [python/packages/tools/agent_framework_tools/shell/_killtree.py](python/packages/tools/agent_framework_tools/shell/_killtree.py)
- [python/packages/tools/agent_framework_tools/shell/_session.py](python/packages/tools/agent_framework_tools/shell/_session.py)
- [python/packages/tools/agent_framework_tools/shell/_tool.py](python/packages/tools/agent_framework_tools/shell/_tool.py)
- [python/packages/tools/agent_framework_tools/shell/_truncate.py](python/packages/tools/agent_framework_tools/shell/_truncate.py)
- [python/packages/tools/agent_framework_tools/shell/_types.py](python/packages/tools/agent_framework_tools/shell/_types.py)
- [python/packages/tools/tests/test_docker_shell_tool.py](python/packages/tools/tests/test_docker_shell_tool.py)
- [python/packages/tools/tests/test_local_shell_tool.py](python/packages/tools/tests/test_local_shell_tool.py)
- [python/packages/tools/tests/test_shell_killtree.py](python/packages/tools/tests/test_shell_killtree.py)
- [python/packages/tools/tests/test_shell_parse_rc.py](python/packages/tools/tests/test_shell_parse_rc.py)
- [python/packages/tools/tests/test_shell_truncate_and_quote.py](python/packages/tools/tests/test_shell_truncate_and_quote.py)
- [python/samples/02-agents/embeddings/foundry_embeddings.py](python/samples/02-agents/embeddings/foundry_embeddings.py)
- [python/samples/02-agents/embeddings/foundry_image_embeddings.py](python/samples/02-agents/embeddings/foundry_image_embeddings.py)
- [python/samples/02-agents/providers/foundry/README.md](python/samples/02-agents/providers/foundry/README.md)
- [python/samples/02-agents/providers/foundry/foundry_chat_client_with_toolbox.py](python/samples/02-agents/providers/foundry/foundry_chat_client_with_toolbox.py)
- [python/tests/samples/agents/test_foundry_toolbox_sample.py](python/tests/samples/agents/test_foundry_toolbox_sample.py)

</details>



Hosted Tools in the Microsoft Agent Framework refer to service-managed capabilities that execute within the provider’s infrastructure rather than locally. Distinct from **Function Tools** (see [3.3.1]()), which execute code in your application environment, hosted tools leverage specialized infrastructure provided by large language model (LLM) providers such as OpenAI, Azure AI Foundry, Anthropic, and others. These tools perform complex tasks like code interpretation, file and web search, image generation, and computer interaction on behalf of the agent.

This page documents the key abstractions, data flow, provider-specific implementations, and integration details for hosted tools across supported providers.

---

## Tool Type Hierarchy and Feature Protocols

The framework defines specific capability protocols (e.g., `SupportsCodeInterpreterTool`, `SupportsFileSearchTool`, `SupportsImageGenerationTool`, `SupportsMCPTool`, and `SupportsWebSearchTool`) that chat clients implement to advertise support for hosted tools [python/packages/openai/tests/openai/test_openai_chat_client.py:34-39](). The unified type alias `ToolTypes` encompasses both local function tools and hosted tool parameter definitions.

Diagram: "ToolTypeHierarchyAndProtocols"
```mermaid
classDiagram
    class ToolTypes["ToolTypes"] {
        <<TypeAlias>>
    }
    class SupportsCodeInterpreterTool["SupportsCodeInterpreterTool"] {
        <<Protocol>>
    }
    class SupportsFileSearchTool["SupportsFileSearchTool"] {
        <<Protocol>>
    }
    class SupportsWebSearchTool["SupportsWebSearchTool"] {
        <<Protocol>>
    }
    class CodeInterpreter["CodeInterpreter"] {
        +type: "code_interpreter"
    }
    class FileSearchToolParam["FileSearchToolParam"] {
        +type: "file_search"
    }
    class WebSearchToolParam["WebSearchToolParam"] {
        +type: "web_search"
    }

    ToolTypes <|-- CodeInterpreter
    ToolTypes <|-- FileSearchToolParam
    ToolTypes <|-- WebSearchToolParam
    SupportsCodeInterpreterTool .. CodeInterpreter
    SupportsFileSearchTool .. FileSearchToolParam
    SupportsWebSearchTool .. WebSearchToolParam
```

Sources:
[python/packages/openai/tests/openai/test_openai_chat_client.py:34-39]()
[python/packages/openai/agent_framework_openai/_chat_client.py:112-121]()

---

## Supported Hosted Tools by Provider

The following table summarizes the hosted tools supported by major framework provider integrations and their backing classes:

| Tool Type          | OpenAI Responses API (`agent_framework_openai`) | Azure AI Foundry (`agent_framework_foundry`) |
|--------------------|-------------------------------------------------|----------------------------------------------|
| **Code Interpreter**| `CodeInterpreter` [python/packages/openai/agent_framework_openai/_chat_client.py:113]() | `CodeInterpreterTool` / `AutoCodeInterpreterToolParam` [python/packages/foundry/agent_framework_foundry/_chat_client.py:43]() |
| **File Search**     | `FileSearchToolParam` [python/packages/openai/agent_framework_openai/_chat_client.py:101]() | `ProjectsFileSearchTool` / `AzureAISearchTool` [python/packages/foundry/agent_framework_foundry/_chat_client.py:32,56]() |
| **Web Search**      | `WebSearchToolParam` [python/packages/openai/agent_framework_openai/_chat_client.py:121]() | `WebSearchTool` / `BingGroundingTool` [python/packages/foundry/agent_framework_foundry/_chat_client.py:38,53]() |
| **Image Generation**| `ImageGeneration` [python/packages/openai/agent_framework_openai/_chat_client.py:115]() | `ImageGenTool` [python/packages/foundry/agent_framework_foundry/_chat_client.py:46]() |
| **Computer Use**    | Not natively supported via Responses API        | `ComputerUsePreviewTool` [python/packages/foundry/agent_framework_foundry/_chat_client.py:44]() |
| **MCP Integration** | `Mcp` [python/packages/openai/agent_framework_openai/_chat_client.py:116]() | `FoundryMCPTool` [python/packages/foundry/agent_framework_foundry/_chat_client.py:57]() |

Sources:
[python/packages/openai/agent_framework_openai/_chat_client.py:112-121]()
[python/packages/foundry/agent_framework_foundry/_chat_client.py:28-57]()

---

## Hosted Content Types and Resource Resolvers

Hosted tools frequently operate on remote entity references rather than raw binary payloads. The `resolve_file_ids` helper function in `agent_framework_foundry._chat_client` extracts and normalizes file IDs from either plain strings or hosted-file `Content` instances before dispatching requests [python/packages/foundry/agent_framework_foundry/_chat_client.py:116-140]().

- `Content.from_hosted_file`: Encapsulates a remote provider file reference (`file_id`) utilized by code interpreters or file search tools.
- `resolve_file_ids`: Validates input sequences to ensure empty strings or malformed content types are rejected with a `ValueError` [python/packages/foundry/agent_framework_foundry/_chat_client.py:116-140]().

Sources:
[python/packages/foundry/agent_framework_foundry/_chat_client.py:116-140]()

---

## Natural Language Space to Code Entity Space: OpenAI Responses API Flow

The following diagram maps natural language queries from users directly to the specific classes and modules within `agent_framework_openai` responsible for handling hosted tool parameters during execution.

Diagram: "OpenAIHostedToolDataFlow"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        UserQuery["UserQuery"]
    end

    subgraph AgentFrameworkCore["AgentFrameworkCore"]
        AgentCore["Agent._run"]
        ToolNormalizer["normalize_tools"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        OpenAIClient["OpenAIChatClient"]
        CodeInterpreterParam["CodeInterpreter"]
        AsyncOpenAIAPI["AsyncOpenAI.responses.create"]
    end

    UserQuery --> AgentCore
    AgentCore --> ToolNormalizer
    ToolNormalizer --> OpenAIClient
    OpenAIClient --> CodeInterpreterParam
    CodeInterpreterParam --> AsyncOpenAIAPI
```

Sources:
[python/packages/openai/agent_framework_openai/_chat_client.py:112-121]()
[python/packages/openai/agent_framework_openai/_chat_client.py:58-60]()

---

## Natural Language Space to Code Entity Space: Foundry Chat Client Flow

Similarly, when interacting with Azure AI Foundry endpoints, natural language requests pass through `FoundryChatClient` and map to Foundry-specific SDK tool parameters prior to execution against project endpoints.

Diagram: "FoundryHostedToolDataFlow"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        FoundryQuery["FoundryQuery"]
    end

    subgraph AgentFrameworkCore["AgentFrameworkCore"]
        FoundryAgentClient["FoundryChatClient"]
        ToolSanitizer["_sanitize_foundry_response_tool"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        RawFoundryClient["RawFoundryChatClient"]
        ProjectsFileSearch["ProjectsFileSearchTool"]
        AIProjectClientCall["AIProjectClient.get_openai_client"]
    end

    FoundryQuery --> FoundryAgentClient
    FoundryAgentClient --> ToolSanitizer
    ToolSanitizer --> RawFoundryClient
    RawFoundryClient --> ProjectsFileSearch
    ProjectsFileSearch --> AIProjectClientCall
```

Sources:
[python/packages/foundry/agent_framework_foundry/_chat_client.py:27-57]()
[python/packages/foundry/agent_framework_foundry/_chat_client.py:68]()

---

## Implementation Details: Approvals and Execution Layering

### Hosted Tool Approvals

Certain hosted tools (such as file edits or containerized shell commands) require authorization before the provider executes them. The framework uses an internal helper `_is_hosted_tool_approval` within `agent_framework._tools` to inspect tool request payloads and determine if human-in-the-loop intervention is mandatory [python/packages/openai/agent_framework_openai/_chat_client.py:57]().

### Local Shell vs Hosted Code Execution

- **Local Shell Execution**: Associated with `SHELL_TOOL_KIND_VALUE`, local shell invocations are intercepted by `FunctionInvocationLayer` middleware to execute commands inside a secure local sandbox or shell environment [python/packages/openai/agent_framework_openai/_chat_client.py:51-55]().
- **Hosted Execution**: Managed entirely via service-side parameters like `CodeInterpreter` and `FileSearchToolParam`, bypassing local host execution steps and relying on provider API streaming responses [python/packages/openai/agent_framework_openai/_chat_client.py:101-113]().

Sources:
[python/packages/openai/agent_framework_openai/_chat_client.py:51-60,101-113]()

---


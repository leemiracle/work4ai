<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ChatDev · extra page Agent Node Executor and Model Providers · fetched 2026-11-13 -->

# Agent Node Executor and Model Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/en/nodes/agent.md](docs/user_guide/en/nodes/agent.md)
- [docs/user_guide/zh/nodes/agent.md](docs/user_guide/zh/nodes/agent.md)
- [runtime/node/agent/providers/gemini_provider.py](runtime/node/agent/providers/gemini_provider.py)
- [runtime/node/agent/providers/openai_provider.py](runtime/node/agent/providers/openai_provider.py)
- [runtime/node/executor/agent_executor.py](runtime/node/executor/agent_executor.py)

</details>



This page details the `AgentNodeExecutor`'s execution pipeline, focusing on how it interacts with various model providers, manages token usage, handles retries, and orchestrates tool calls. It covers the `ProviderRegistry` and specific implementations like `OpenAIProvider` and `GeminiProvider`.

## Agent Node Executor Execution Pipeline

The `AgentNodeExecutor` is responsible for executing agent nodes within a workflow. It orchestrates the entire lifecycle of an agent's interaction with an LLM, including memory retrieval, thinking processes, model invocation, and tool execution.

### Execution Flow

The `execute` method [runtime/node/executor/agent_executor.py:43-178]() in `AgentNodeExecutor` outlines the primary steps:

1.  **Initialization**: Ensures the node is an agent node and retrieves its configuration (`AgentConfig`) [runtime/node/executor/agent_executor.py:53-60]().
2.  **Provider Selection**: Uses the `ProviderRegistry` to get the appropriate `ModelProvider` based on the `agent_config.provider` [runtime/node/executor/agent_executor.py:63-65]().
3.  **Token Tracking**: Attaches a `token_tracker` and `node_id` to the agent configuration for usage monitoring [runtime/node/executor/agent_executor.py:67-68]().
4.  **Input Preparation**: Processes input messages, builds a `ThinkingPayload`, and a `MemoryContentSnapshot` [runtime/node/executor/agent_executor.py:70-72]().
5.  **Tool and Skill Management**: Retrieves external `ToolSpec`s and initializes the `AgentSkillManager` [runtime/node/executor/agent_executor.py:73-75]().
6.  **Conversation Building**: Prepares the conversation messages for the LLM, either in prompt-style or message-style, incorporating system prompts and skills [runtime/node/executor/agent_executor.py:81-83]().
7.  **Model Invocation**:
    *   Creates a client using the selected `ModelProvider` [runtime/node/executor/agent_executor.py:78-79]().
    *   Applies pre-generation thinking if configured [runtime/node/executor/agent_executor.py:95-104]().
    *   Applies memory retrieval [runtime/node/executor/agent_executor.py:106-112]().
    *   Invokes the LLM via `_invoke_provider` [runtime/node/executor/agent_executor.py:114-123]().
8.  **Tool Call Handling**: If the model response includes tool calls, `_handle_tool_calls` is invoked to execute them [runtime/node/executor/agent_executor.py:125-136](). This can lead to a tool loop where the agent calls tools, gets results, and calls the model again.
9.  **Post-generation Thinking**: Applies post-generation thinking if configured [runtime/node/executor/agent_executor.py:144-155]().
10. **Memory Update**: Updates the agent's memory with the final message [runtime/node/executor/agent_executor.py:157]().
11. **Output**: Returns the final generated messages [runtime/node/executor/agent_executor.py:159-165]().

```mermaid
graph TD
    A[AgentNodeExecutor.execute()] --> B{Validate Node & Config};
    B --> C[Get ModelProvider from ProviderRegistry];
    C --> D[Prepare Inputs & Memory Snapshot];
    D --> E[Retrieve ToolSpecs & Initialize SkillManager];
    E --> F[Create ModelProvider Client];
    F --> G[Prepare Conversation Messages];
    G --> H{AgentConfig.thinking?};
    H -- Yes --> I[Apply Pre-Generation Thinking];
    H -- No --> J[Skip Pre-Gen Thinking];
    I --> K[Apply Memory Retrieval];
    J --> K;
    K --> L[Invoke ModelProvider (LLM Call)];
    L --> M{ModelResponse has Tool Calls?};
    M -- Yes --> N[Handle Tool Calls];
    N --> O[Execute Tools];
    O --> P[Add Tool Output to Conversation];
    P --> L;
    M -- No --> Q[Process Model Response];
    Q --> R[Persist Message Attachments];
    R --> S{AgentConfig.thinking?};
    S -- Yes --> T[Apply Post-Generation Thinking];
    S -- No --> U[Skip Post-Gen Thinking];
    T --> V[Update Memory];
    U --> V;
    V --> W[Return Final Messages];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style W fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: AgentNodeExecutor Execution Flow**
Sources: [runtime/node/executor/agent_executor.py:43-178]()

### Tool Loops

When an LLM response includes tool calls, the `AgentNodeExecutor` enters a tool loop. The `_handle_tool_calls` method [runtime/node/executor/agent_executor.py:125-136]() is responsible for:
1.  Executing the requested tools.
2.  Adding the tool outputs back into the conversation `timeline`.
3.  Re-invoking the model with the updated conversation, allowing the agent to process the tool results and continue its task.
This loop continues until the model provides a final response without any further tool calls or a configured `tool_loop_limit` is reached.

Sources: [runtime/node/executor/agent_executor.py:125-136]()

## Model Provider Registry

The `ProviderRegistry` [runtime/node/agent/__init__.py:5]() acts as a central lookup for `ModelProvider` implementations. It allows the system to dynamically select the correct provider based on the `provider` field in the agent node's configuration [docs/user_guide/en/nodes/agent.md:9]().

```mermaid
graph TD
    A[AgentNodeExecutor] --> B{agent_config.provider};
    B -- "e.g., 'openai'" --> C[ProviderRegistry.get_provider("openai")];
    B -- "e.g., 'gemini'" --> D[ProviderRegistry.get_provider("gemini")];
    C --> E[OpenAIProvider];
    D --> F[GeminiProvider];
    E --> G[OpenAIProvider.create_client()];
    F --> H[GeminiProvider.create_client()];
    G --> I[OpenAI Client];
    H --> J[Gemini Client];
    I --> K[OpenAIProvider.call_model()];
    J --> L[GeminiProvider.call_model()];
    K --> M[ModelResponse];
    L --> M;
```
**Diagram: Provider Registry and Model Client Creation**
Sources: [runtime/node/executor/agent_executor.py:63-65](), [runtime/node/agent/__init__.py:5]()

## OpenAIProvider

The `OpenAIProvider` [runtime/node/agent/providers/openai_provider.py:30]() implements the `ModelProvider` interface for interacting with OpenAI's API.

### Key Features:

*   **Client Creation**: The `create_client` method [runtime/node/agent/providers/openai_provider.py:37-52]() initializes an `openai.OpenAI` client, optionally using a `base_url` for custom endpoints.
*   **Model Calling**: The `call_model` method [runtime/node/agent/providers/openai_provider.py:54-90]() handles the actual API call. It intelligently determines whether to use the standard Chat Completions API or a custom "Responses API" if available, with a fallback mechanism.
*   **Token Tracking**: The `_track_token_usage` method [runtime/node/agent/providers/openai_provider.py:150-167]() extracts token usage from the OpenAI response using `extract_token_usage` [runtime/node/agent/providers/openai_provider.py:102-148]() and records it via the `token_tracker` attached to the agent configuration.
*   **Payload Building**: `_build_chat_payload` and `_build_request_payload` methods construct the request body for the OpenAI API, including messages, tool specifications, and other parameters.
*   **Attachment Handling**: The provider includes logic to handle various attachment types (e.g., CSV, text, images) and decide whether to inline them or reference them, with safeguards for large files [runtime/node/agent/providers/openai_provider.py:33-35]().

Sources: [runtime/node/agent/providers/openai_provider.py]()

## GeminiProvider

The `GeminiProvider` [runtime/node/agent/providers/gemini_provider.py:29]() provides integration with Google's Gemini API.

### Key Features:

*   **Client Creation**: The `create_client` method [runtime/node/agent/providers/gemini_provider.py:35-48]() initializes a `google.genai.Client`, handling API keys and `http_options` for custom base URLs.
*   **Model Calling**: The `call_model` method [runtime/node/agent/providers/gemini_provider.py:50-77]() constructs the `contents` and `generation_config` for the Gemini API and calls `client.models.generate_content`.
*   **Token Tracking**: `extract_token_usage` [runtime/node/agent/providers/gemini_provider.py:79-104]() parses token usage from Gemini's `usage_metadata` and `_track_token_usage` records it.
*   **Content Building**: `_build_contents` [runtime/node/agent/providers/gemini_provider.py:110-144]() converts the internal `Message` timeline into Gemini's `genai_types.Content` format, separating system instructions.
*   **Multimodal Support**: The provider is designed to handle multimodal inputs, converting `MessageBlock`s into appropriate `genai_types.Part`s, including text, images, and tool responses [runtime/node/agent/providers/gemini_provider.py:160-166]().

Sources: [runtime/node/agent/providers/gemini_provider.py]()

## Token Tracking

Token usage is a critical aspect of LLM interactions, both for cost management and understanding model behavior.

*   **`TokenUsage` Class**: The `utils.token_tracker.TokenUsage` [utils/token_tracker.py:10]() dataclass stores details about input, output, and total tokens, along with metadata.
*   **Recording Usage**: Both `OpenAIProvider` [runtime/node/agent/providers/openai_provider.py:150-167]() and `GeminiProvider` [runtime/node/agent/providers/gemini_provider.py:74]() implement `_track_token_usage` which calls `extract_token_usage` to parse the model's response and then records this information using the `token_tracker` instance provided in the `AgentConfig`.
*   **Contextual Information**: The recorded `TokenUsage` includes `node_id`, `model_name`, `workflow_id`, and `provider` for detailed tracking.

Sources: [runtime/node/agent/providers/openai_provider.py:150-167](), [runtime/node/agent/providers/gemini_provider.py:74]()

## Retries

The `AgentNodeExecutor` incorporates a robust retry mechanism to handle transient errors during LLM calls.

*   **Configuration**: The `AgentConfig` includes a `retry` field [docs/user_guide/en/nodes/agent.md:19]() which can be configured with `enabled`, `max_attempts`, `min_wait_seconds`, `max_wait_seconds`, and `retry_on_status_codes` [docs/user_guide/en/nodes/agent.md:23-29]().
*   **Tenacity Integration**: The `tenacity` library is used to implement exponential backoff and retry logic [runtime/node/executor/agent_executor.py:37-38](). This ensures that temporary network issues or API rate limits do not immediately fail the workflow.
*   **Retry Strategy**: Retries are typically configured to occur on specific HTTP status codes (e.g., 408, 429, 5xx errors) [docs/user_guide/en/nodes/agent.md:29]().

Sources: [docs/user_guide/en/nodes/agent.md:19-29](), [runtime/node/executor/agent_executor.py:37-38]()

---


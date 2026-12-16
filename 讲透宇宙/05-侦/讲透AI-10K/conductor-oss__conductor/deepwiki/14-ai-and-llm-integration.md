<!-- source: DeepWiki mcp.deepwiki.com · repo conductor-oss/conductor · page 14 AI and LLM Integration · fetched 2026-11-19 -->

# AI and LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai/README.md](ai/README.md)
- [ai/build.gradle](ai/build.gradle)
- [ai/examples/README.md](ai/examples/README.md)
- [ai/src/main/java/org/conductoross/conductor/ai/AIModel.java](ai/src/main/java/org/conductoross/conductor/ai/AIModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java](ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java)
- [ai/src/main/java/org/conductoross/conductor/ai/ModelConfiguration.java](ai/src/main/java/org/conductoross/conductor/ai/ModelConfiguration.java)
- [ai/src/main/java/org/conductoross/conductor/ai/document/HttpDocumentLoader.java](ai/src/main/java/org/conductoross/conductor/ai/document/HttpDocumentLoader.java)
- [ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClients.java](ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClients.java)
- [ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java](ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/Anthropic.java](ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/Anthropic.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatOptions.java](ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatOptions.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/api/AnthropicMessagesApi.java](ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/api/AnthropicMessagesApi.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVertex.java](ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVertex.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVideoModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVideoModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLM.java](ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLM.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLMConfiguration.java](ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLMConfiguration.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java](ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAIVideoModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAIVideoModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/tasks/mapper/ChatCompleteTaskMapper.java](ai/src/main/java/org/conductoross/conductor/ai/tasks/mapper/ChatCompleteTaskMapper.java)
- [ai/src/main/java/org/conductoross/conductor/ai/vectordb/pinecone/PineconeDB.java](ai/src/main/java/org/conductoross/conductor/ai/vectordb/pinecone/PineconeDB.java)
- [ai/src/main/java/org/conductoross/conductor/ai/video/Video.java](ai/src/main/java/org/conductoross/conductor/ai/video/Video.java)
- [ai/src/test/java/org/conductoross/conductor/ai/LLMHelperChatCompleteTest.java](ai/src/test/java/org/conductoross/conductor/ai/LLMHelperChatCompleteTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/integration/AIModelIntegrationTest.java](ai/src/test/java/org/conductoross/conductor/ai/integration/AIModelIntegrationTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/mapper/AIModelTaskMapperPreviousResponseIdTest.java](ai/src/test/java/org/conductoross/conductor/ai/mapper/AIModelTaskMapperPreviousResponseIdTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicAdaptiveThinkingTest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicAdaptiveThinkingTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatModelMediaTest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatModelMediaTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicTest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/tasks/worker/LLMWorkersTest.java](ai/src/test/java/org/conductoross/conductor/ai/tasks/worker/LLMWorkersTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/video/VideoMemoryTest.java](ai/src/test/java/org/conductoross/conductor/ai/video/VideoMemoryTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/video/VideoProviderMemoryTest.java](ai/src/test/java/org/conductoross/conductor/ai/video/VideoProviderMemoryTest.java)
- [build.gradle](build.gradle)
- [common/build.gradle](common/build.gradle)
- [common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java](common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java)
- [common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java](common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java)
- [core/build.gradle](core/build.gradle)
- [dependencies.gradle](dependencies.gradle)
- [grpc/build.gradle](grpc/build.gradle)
- [mkdocs.yml](mkdocs.yml)
- [redis-api/build.gradle](redis-api/build.gradle)
- [rest/build.gradle](rest/build.gradle)
- [server/build.gradle](server/build.gradle)
- [server/src/main/resources/application.properties](server/src/main/resources/application.properties)
- [settings.gradle](settings.gradle)
- [test-harness/build.gradle](test-harness/build.gradle)
- [test-harness/src/test/java/com/netflix/conductor/test/integration/ai/AIReasoningEndToEndTest.java](test-harness/src/test/java/com/netflix/conductor/test/integration/ai/AIReasoningEndToEndTest.java)

</details>



The Conductor AI module provides native orchestration capabilities for Large Language Models (LLMs), Vector Databases, and Agentic runtimes. It allows developers to build complex AI-native workflows by treating LLM interactions, embedding generation, semantic searches, and agent execution as standard task types within a Conductor workflow.

The module leverages `spring-ai` [dependencies.gradle:91-91]() and [ai/build.gradle:74-79]() to provide a unified interface for interacting with diverse AI providers while managing state, retries, and token usage tracking at the orchestration layer.

### Core Architecture

The AI module is integrated into the Conductor engine as a set of system tasks and workers. The `LLMHelper` [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:86-86]() class serves as the primary bridge between Conductor task execution and the underlying AI models, handling prompt variable replacement [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:122-124](), media storage, and token logging.

**AI Integration Flow**

This diagram illustrates how a workflow task definition is translated into an LLM provider request through the internal AI module components.

| Component | Code Entity | Role |
|-----------|-------------|------|
| **AI Task Type** | `LLM_CHAT_COMPLETE` | System task identifier for chat completions |
| **Model Bridge** | `AIModel` | Interface for provider-specific logic (e.g., `OpenAI`, `Anthropic`) |
| **Helper** | `LLMHelper` | Orchestrates model calls, variable substitution, and logging |
| **Agent Runtime** | `AgentSpan` | Embedded runtime for agentic execution and A2A protocol |

#### System Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Workflow Def)"
        WD["Workflow Definition"]
        LLM_TASK["LLM_CHAT_COMPLETE Task"]
        AGENT_TASK["AGENT Task"]
    end

    subgraph "Code Entity Space (Conductor AI Module)"
        LH["LLMHelper"]
        AIM["AIModel (Interface)"]
        ASR["AgentSpan Runtime"]
        AC["AgentCompiler"]
        OAI["OpenAI / Anthropic / Gemini"]
    end

    WD --> LLM_TASK
    WD --> AGENT_TASK
    LLM_TASK -- "chatComplete()" --> LH
    AGENT_TASK -- "execute()" --> ASR
    ASR -- "compile()" --> AC
    LH -- "getChatModel()" --> AIM
    AIM -- "Implementation" --> OAI
```
Sources: [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:111-120](), [ai/src/main/java/org/conductoross/conductor/ai/AIModel.java:27-27](), [server/build.gradle:22-25](), [settings.gradle:16-17]()

---

### LLM Providers and Task Types

Conductor supports a wide array of LLM providers including OpenAI, Anthropic, Google Gemini, AWS Bedrock, Mistral AI, and LiteLLM [ai/build.gradle:74-79](). These integrations are exposed through specialized system tasks:

*   **`LLM_CHAT_COMPLETE`**: For multi-turn conversations, tool calling, and reasoning [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:111-116]().
*   **`GENERATE_IMAGE` / `GENERATE_VIDEO`**: For multimodal content generation [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:143-148]().
*   **`LLM_GENERATE_EMBEDDINGS`**: For converting text into vector representations.

For details on input schemas, supported models, and provider-specific configurations, see [LLM Providers and Task Types](#14.1).

---

### Vector Databases and MCP Integration

To support Retrieval-Augmented Generation (RAG), the AI module includes support for vector storage and the Model Context Protocol (MCP).

*   **Vector DBs**: Built-in support for `pgvector` (Postgres), Pinecone, MongoDB Atlas, and a local `sqlite-vec` extension [ai/build.gradle:100-108]().
*   **MCP**: Integration with Model Context Protocol servers via `MCPService` [ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java:16-16](), enabling discovery and execution of external tools.
*   **SQL Integration**: A specialized JDBC worker allows workflows to interact with structured data as part of the reasoning chain.

#### Vector and Tooling Integration
```mermaid
graph LR
    subgraph "Conductor AI"
        MS["MCPService"]
        VDB["VectorDB (Interface)"]
    end

    subgraph "External Providers"
        MCPS["MCP Server"]
        PC["Pinecone / MongoDB"]
        PGV["pgvector (Postgres)"]
    end

    MS -- "Call Tool" --> MCPS
    VDB -- "Search/Index" --> PC
    VDB -- "Vector Ops" --> PGV
```
Sources: [ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java:44-44](), [ai/build.gradle:98-108](), [dependencies.gradle:93-98]()

For details on vector search tasks and MCP tool calling, see [Vector Databases and MCP Integration](#14.2).

---

### AgentSpan: Embedded Agent Runtime

`AgentSpan` is an embedded runtime within Conductor that facilitates high-level agent orchestration. It introduces the `AgentConfig` model, which is transformed into executable `WorkflowDef` structures by the `AgentCompiler`.

*   **A2A Protocol**: Support for Agent-to-Agent communication, allowing agents to call other agents as tools.
*   **Skill Management**: Dynamic discovery and binding of capabilities to agents.
*   **Guardrails**: Execution-time safety checks and input/output validation.

The `conductor-agentspan` module is activated via configuration and provides REST controllers for agent management [server/build.gradle:23-25]().

For details on agent compilation, skills, and the A2A protocol, see [AgentSpan: Embedded Agent Runtime and A2A Protocol](#14.3).

---

### Token Usage and Logging

The `LLMHelper` captures token usage metrics (prompt, completion, and total tokens) for every execution [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:129-137](). This data is passed to a `tokenUsageLogger` [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:139-139]() to enable monitoring, cost tracking, and quota management across all AI tasks.

Sources: [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:129-141](), [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:159-168]()

---


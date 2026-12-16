<!-- source: DeepWiki mcp.deepwiki.com · repo a16z-infra/ai-town · page 4 LLM Integration · fetched 2026-11-19 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.prettierrc](.prettierrc)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [convex/agent/conversation.ts](convex/agent/conversation.ts)
- [convex/agent/memory.ts](convex/agent/memory.ts)
- [convex/util/llm.ts](convex/util/llm.ts)
- [docker-compose.yml](docker-compose.yml)

</details>



This document explains how AI Town integrates with Large Language Models (LLMs) to power agent intelligence. It covers the configuration of different LLM providers, core integration functions, and how LLMs are used for agent conversations and memory retrieval.

For information on LLM configuration options for different providers, see [LLM Configuration](#4.1). For details on how embeddings work in memory search, see [Embeddings and Semantic Search](#4.2).

## LLM Provider Architecture

AI Town is designed to work with multiple LLM providers through a unified interface. The system supports:

1. **Ollama** (default) - For local inference
2. **OpenAI** - Cloud-based API
3. **Together.ai** - Alternative cloud provider
4. **Custom providers** - Any OpenAI-compatible API

Each provider has specific configuration requirements and embedding dimensions.

```mermaid
flowchart TB
    subgraph "LLM Integration Layer"
        LLMConfig["LLMConfig Interface"]
        getLLMConfig["getLLMConfig()"]
        chatCompletion["chatCompletion()"]
        fetchEmbedding["fetchEmbedding()"]
    end

    subgraph "LLM Providers"
        Ollama["Ollama\n(local inference)"]
        OpenAI["OpenAI API"]
        Together["Together.ai"]
        Custom["Custom API\n(OpenAI-compatible)"]
    end

    Agent["Agent System"] --> LLMConfig
    Memory["Memory System"] --> fetchEmbedding
    Conversation["Conversation System"] --> chatCompletion
    
    LLMConfig --> getLLMConfig
    getLLMConfig --> Ollama
    getLLMConfig --> OpenAI
    getLLMConfig --> Together
    getLLMConfig --> Custom
    
    style Agent fill:white
    style Memory fill:white
    style Conversation fill:white
```

Sources: [convex/util/llm.ts:37-110](). [README.md:170-251]()

## Core LLM Functions

The LLM integration layer provides several core functions that abstract the interaction with different LLM providers:

### Chat Completion

The `chatCompletion()` function is the primary method for generating text responses from LLMs. It handles:

- Formatting messages in the expected format for each provider
- Managing temperature and max token settings
- Processing stop words to control response length
- Supporting both streaming and non-streaming responses
- Error handling and retries

### Embedding Generation

The `fetchEmbedding()` function converts text into vector embeddings, which are numerical representations that capture semantic meaning. The embedding dimensions vary by provider:

| Provider    | Embedding Dimension | Default Model               |
|-------------|---------------------|----------------------------|
| OpenAI      | 1536                | text-embedding-ada-002     |
| Together.ai | 768                 | m2-bert-80M-8k-retrieval   |
| Ollama      | 1024                | mxbai-embed-large          |

### Error Handling and Retries

The system implements a robust retry mechanism with exponential backoff to handle API failures:

```mermaid
sequenceDiagram
    participant App as "AI Town"
    participant Retry as "retryWithBackoff()"
    participant LLM as "LLM Provider"
    
    App->>Retry: Request completion/embedding
    Retry->>LLM: API request
    
    alt Success
        LLM-->>Retry: Response
        Retry-->>App: Result
    else Rate limit (429) or Server error (5xx)
        LLM-->>Retry: Error response
        Note over Retry: Wait with backoff
        Retry->>LLM: Retry API request
    else Permanent failure
        LLM-->>Retry: Error response
        Retry-->>App: Error
    end
```

Sources: [convex/util/llm.ts:120-187](), [convex/util/llm.ts:204-258](), [convex/util/llm.ts:289-318]()

## Agent Intelligence Integration

AI Town uses LLMs to power two primary aspects of agent intelligence:

1. **Conversation generation** - Generating realistic dialogue between agents
2. **Memory system** - Creating, retrieving, and reflecting on memories

### Conversation Flow

When agents interact, the conversation system uses LLMs to generate contextually appropriate responses:

```mermaid
flowchart TD
    subgraph "Conversation Generation"
        Start["startConversationMessage()"]
        Continue["continueConversationMessage()"]
        Leave["leaveConversationMessage()"]
    end
    
    subgraph "Context Building"
        QueryData["queryPromptData()"]
        FetchMemories["memory.searchMemories()"]
        FormatPrompt["Format prompt with context"]
    end
    
    subgraph "LLM Integration"
        Embedding["fetchEmbedding()"]
        Chat["chatCompletion()"]
    end
    
    Start --> QueryData
    Continue --> QueryData
    Leave --> QueryData
    
    QueryData --> FetchMemories
    FetchMemories --> Embedding
    
    FetchMemories --> FormatPrompt
    FormatPrompt --> Chat
    
    Chat --> Response["Agent Response"]
    
    style Start fill:white
    style Continue fill:white
    style Leave fill:white
```

The conversation system:
1. Fetches agent details, relationship context, and conversation history
2. Retrieves relevant memories using embedding-based semantic search
3. Constructs a detailed prompt with context information
4. Generates appropriate responses using the LLM

Sources: [convex/agent/conversation.ts:13-183](), [convex/agent/conversation.ts:249-346]()

### Memory System

The memory system uses LLMs for several crucial functions:

1. **Memory creation** - Summarizing conversations into memories
2. **Importance calculation** - Rating memory significance (0-9 scale)
3. **Memory retrieval** - Finding relevant memories using semantic similarity
4. **Reflection** - Generating higher-level insights from multiple memories

```mermaid
flowchart TB
    subgraph "Memory Creation"
        RememberConv["rememberConversation()"]
        CalcImportance["calculateImportance()"]
    end
    
    subgraph "Memory Retrieval"
        SearchMem["searchMemories()"]
        RankMem["rankAndTouchMemories()"]
    end
    
    subgraph "Memory Reflection"
        Reflect["reflectOnMemories()"]
        InsertReflect["insertReflectionMemories()"]
    end
    
    subgraph "LLM Integration"
        ChatCompletion["chatCompletion()"]
        VectorSearch["ctx.vectorSearch()"]
        Embedding["fetchEmbedding()"]
    end
    
    RememberConv --> ChatCompletion
    RememberConv --> Embedding
    CalcImportance --> ChatCompletion
    
    SearchMem --> VectorSearch
    RankMem --> MemoryRanked["Ranked Memories"]
    
    Reflect --> ChatCompletion
    Reflect --> Embedding
    Reflect --> InsertReflect
    
    style RememberConv fill:white
    style SearchMem fill:white
    style Reflect fill:white
```

Sources: [convex/agent/memory.ts:24-86](), [convex/agent/memory.ts:158-227](), [convex/agent/memory.ts:325-397]()

## Configuration Process

Setting up an LLM provider requires configuration in both code and environment variables.

### Default Configuration (Ollama)

By default, AI Town is configured to use Ollama for local inference:

```mermaid
flowchart LR
    subgraph "Default Configuration"
        OLLAMA["Ollama Provider"]
        LLama3["Chat: llama3"]
        Embed["Embeddings: mxbai-embed-large"]
    end
    
    subgraph "Environment Variables"
        OLLAMA_HOST["OLLAMA_HOST"]
        OLLAMA_MODEL["OLLAMA_MODEL"]
        OLLAMA_EMBEDDING_MODEL["OLLAMA_EMBEDDING_MODEL"]
    end
    
    User["User/Developer"] -->|"1. Install Ollama"| Ollama["Ollama App"]
    User -->|"2. Pull model"| Models["ollama pull llama3"]
    User -->|"3. Configure (optional)"| OLLAMA_HOST
    User -->|"3. Configure (optional)"| OLLAMA_MODEL
    User -->|"3. Configure (optional)"| OLLAMA_EMBEDDING_MODEL
    
    OLLAMA_HOST --> OLLAMA
    OLLAMA_MODEL --> LLama3
    OLLAMA_EMBEDDING_MODEL --> Embed
    
    style User fill:white
    style Ollama fill:white
    style Models fill:white
```

### Switching to Cloud Providers

To use cloud providers like OpenAI or Together.ai, you need to:

1. Modify the `EMBEDDING_DIMENSION` in `convex/util/llm.ts` to match the provider
2. Set appropriate environment variables using `npx convex env set`

```mermaid
flowchart TB
    subgraph "Code Change"
        EMBEDDING_DIM["Set EMBEDDING_DIMENSION"]
    end
    
    subgraph "Environment Variables"
        API_KEY["Set API_KEY"]
        MODELS["Set models (optional)"]
    end
    
    subgraph "Provider Selection"
        OpenAI["OpenAI\n1536 dimensions"]
        Together["Together.ai\n768 dimensions"]
    end
    
    EMBEDDING_DIM -->|"OpenAI"| OpenAI
    EMBEDDING_DIM -->|"Together.ai"| Together
    
    API_KEY -->|"OPENAI_API_KEY"| OpenAI
    API_KEY -->|"TOGETHER_API_KEY"| Together
    
    MODELS -->|"OPENAI_CHAT_MODEL\nOPENAI_EMBEDDING_MODEL"| OpenAI
    MODELS -->|"TOGETHER_CHAT_MODEL\nTOGETHER_EMBEDDING_MODEL"| Together
    
    style EMBEDDING_DIM fill:white
    style API_KEY fill:white
    style MODELS fill:white
```

Sources: [convex/util/llm.ts:1-110](), [README.md:175-235]()

## Docker Deployment Considerations

When deploying with Docker, additional configuration is needed to connect to Ollama:

1. Configure Docker to connect to the host machine where Ollama is running
2. Set the `OLLAMA_HOST` environment variable to point to the host

```mermaid
flowchart LR
    subgraph "Docker Container"
        Backend["AI Town Backend"]
        EnvVar["OLLAMA_HOST=\nhttp://host.docker.internal:11434"]
    end
    
    subgraph "Host Machine"
        Ollama["Ollama Service\n(port 11434)"]
    end
    
    Backend -->|"LLM API Requests"| EnvVar
    EnvVar -->|"Forward to host"| Ollama
    
    style Backend fill:white
    style Ollama fill:white
```

Sources: [README.md:153-168](), [docker-compose.yml:1-54]()

## Debugging and Troubleshooting

When working with LLM integration, common issues include:

1. **Connectivity problems** - Especially when using Docker with Ollama
2. **Model availability** - Missing models that need to be pulled
3. **Dimension mismatches** - When changing providers without updating embeddings
4. **API rate limits** - Especially with cloud providers

For Ollama connectivity issues, the system will attempt to automatically pull missing models:

```typescript
// When a model is not found, the system attempts to pull it
if (result.status === 404 && config.provider === 'ollama') {
  await tryPullOllama(body.model!, error);
}
```

For dimension mismatches, the system includes validation:

```typescript
if (EMBEDDING_DIMENSION !== OPENAI_EMBEDDING_DIMENSION) {
  throw new Error('EMBEDDING_DIMENSION must be 1536 for OpenAI');
}
```

Sources: [convex/util/llm.ts:161-168](), [convex/util/llm.ts:47-52](), [README.md:514-631]()

## Conclusion

The LLM integration in AI Town provides a flexible system for working with different LLM providers, supporting both local inference with Ollama and cloud providers like OpenAI and Together.ai. This architecture powers the intelligent behaviors of agents, including realistic conversations and a memory system with semantic search capabilities.

The system is designed to be configurable and extensible, allowing developers to choose the most appropriate LLM solution for their deployment scenario.

---


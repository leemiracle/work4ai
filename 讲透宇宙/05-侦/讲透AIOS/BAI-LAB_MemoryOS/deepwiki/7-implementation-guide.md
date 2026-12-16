<!-- source: DeepWiki mcp.deepwiki.com · repo BAI-LAB/MemoryOS · page 7 Implementation Guide · fetched 2026-11-16 -->

# Implementation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/docs.html](docs/docs.html)
- [docs/memoryos.png](docs/memoryos.png)

</details>



This document provides detailed implementation guidance for integrating MemoryOS into applications, covering configuration patterns, deployment strategies, and code-level integration approaches. For basic setup instructions, see [Getting Started](#2). For architectural concepts, see [Core Architecture](#4). For component details, see [Memory Components](#5).

## Implementation Patterns

MemoryOS supports three distinct implementation patterns, each with specific use cases and integration approaches.

### Direct PyPI Integration

The core `memoryos-pypi` implementation provides direct Python integration with JSON-based persistence. This pattern is optimal for applications requiring embedded memory capabilities.

```mermaid
graph TB
    subgraph "Application Layer"
        App["Your Application"]
        Config["Configuration Manager"]
    end
    
    subgraph "MemoryOS Core Classes"
        Memoryos["Memoryos"]
        STM["ShortTermMemory"]
        MTM["MidTermMemory"] 
        LTM["LongTermMemory"]
        Updater["Updater"]
        Retriever["Retriever"]
    end
    
    subgraph "Utility Layer"
        OpenAIClient["OpenAIClient"]
        Utils["utils.py"]
        Prompts["prompts.py"]
    end
    
    subgraph "Storage Backend"
        JSONFiles["JSON Files<br/>user_data/"]
    end
    
    App --> Config
    Config --> Memoryos
    Memoryos --> STM
    Memoryos --> MTM
    Memoryos --> LTM
    Memoryos --> Updater
    Memoryos --> Retriever
    
    Updater --> Utils
    Retriever --> Utils
    OpenAIClient --> Prompts
    
    STM --> JSONFiles
    MTM --> JSONFiles
    LTM --> JSONFiles
```

**Implementation Example:**

```python
from memoryos import Memoryos

# Initialize with required parameters
memory_system = Memoryos(
    user_id="user_123",
    openai_api_key=os.getenv("OPENAI_API_KEY"),
    data_storage_path="./app_memory_data",
    assistant_id="assistant_v1",
    llm_model="gpt-4o-mini"
)

# Add conversation memories
memory_system.add_memory(
    user_input="I prefer morning meetings",
    agent_response="I'll remember your preference for morning meetings."
)

# Generate context-aware responses
response = memory_system.get_response("When should we schedule our next call?")
```

Sources: [README.md:250-308](), [docs/docs.html:363-435]()

### ChromaDB Enhanced Implementation

The `memoryos-chromadb` variant adds vector database capabilities for improved similarity search and retrieval performance.

```mermaid
graph TB
    subgraph "Application Integration"
        ClientApp["Client Application"]
        ConfigManager["Configuration<br/>comprehensive_test.py"]
    end
    
    subgraph "MemoryOS ChromaDB Classes"
        MemoryosChroma["Memoryos"]
        ChromaStorage["ChromaStorageProvider"]
        STMChroma["ShortTermMemory"]
        MTMChroma["MidTermMemory"]
        LTMChroma["LongTermMemory"]
    end
    
    subgraph "Vector Processing"
        EmbeddingModels["BGE-M3, Qwen3<br/>MiniLM Models"]
        ChromaDB["ChromaDB<br/>Vector Database"]
    end
    
    subgraph "Storage Layer"
        VectorStore["Chroma Collections"]
        MetadataStore["Metadata Storage"]
    end
    
    ClientApp --> ConfigManager
    ConfigManager --> MemoryosChroma
    MemoryosChroma --> ChromaStorage
    ChromaStorage --> STMChroma
    ChromaStorage --> MTMChroma  
    ChromaStorage --> LTMChroma
    
    STMChroma --> EmbeddingModels
    MTMChroma --> EmbeddingModels
    LTMChroma --> EmbeddingModels
    
    EmbeddingModels --> ChromaDB
    ChromaDB --> VectorStore
    ChromaDB --> MetadataStore
```

**Key Configuration Parameters:**

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `embedding_model_name` | Vector embedding model | `"BAAI/bge-m3"` |
| `mid_term_similarity_threshold` | Similarity matching threshold | `0.7` |
| `mid_term_capacity` | Vector storage capacity | `1000` |

Sources: [README.md:357-381](), [docs/docs.html:493-519]()

### MCP Server Implementation

The `memoryos-mcp` implementation exposes MemoryOS functionality through Model Context Protocol tools, enabling integration with AI agent clients.

```mermaid
graph TB
    subgraph "AI Agent Clients"
        Claude["Claude Desktop"]
        Cline["Cline VS Code"]
        Cursor["Cursor Editor"]
    end
    
    subgraph "MCP Protocol Layer"
        MCPServer["server_new.py"]
        MCPTools["MCP Tool Handlers"]
        ConfigJSON["config.json"]
    end
    
    subgraph "MemoryOS Backend"
        CoreMemoryOS["Underlying MemoryOS"]
        MemoryComponents["Memory Components"]
    end
    
    subgraph "MCP Tool Methods"
        AddMemoryTool["add_memory()"]
        RetrieveMemoryTool["retrieve_memory()"]
        GetProfileTool["get_user_profile()"]
    end
    
    Claude --> MCPServer
    Cline --> MCPServer
    Cursor --> MCPServer
    
    MCPServer --> ConfigJSON
    MCPServer --> MCPTools
    MCPTools --> AddMemoryTool
    MCPTools --> RetrieveMemoryTool  
    MCPTools --> GetProfileTool
    
    AddMemoryTool --> CoreMemoryOS
    RetrieveMemoryTool --> CoreMemoryOS
    GetProfileTool --> CoreMemoryOS
    
    CoreMemoryOS --> MemoryComponents
```

**Tool Implementation Pattern:**

```python
# MCP tool registration
@server.tool()
async def add_memory(user_input: str, agent_response: str):
    """Store conversation pair in memory system."""
    await memory_system.add_memory(user_input, agent_response)
    return {"status": "Memory added successfully"}

@server.tool() 
async def retrieve_memory(query: str):
    """Retrieve relevant memories for query."""
    context = await memory_system.retriever.get_relevant_context(query)
    return {"context": context}
```

Sources: [README.md:311-356](), [docs/docs.html:436-469]()

## Configuration Strategies

### Environment-Based Configuration

Implement configuration management using environment variables and configuration files for different deployment scenarios.

**Configuration Hierarchy:**

```mermaid
graph TD
    subgraph "Configuration Sources"
        EnvVars["Environment Variables<br/>OPENAI_API_KEY<br/>DEEPSEEK_API_KEY"]
        ConfigFiles["Configuration Files<br/>config.json<br/>mcp.json"]
        DefaultValues["Default Values<br/>memoryos.py constants"]
    end
    
    subgraph "Configuration Loading"
        ConfigLoader["Configuration Loader"]
        Validation["Parameter Validation"]
    end
    
    subgraph "MemoryOS Components"
        MemoryosInit["Memoryos.__init__()"]
        ComponentInit["Component Initialization"]
    end
    
    EnvVars --> ConfigLoader
    ConfigFiles --> ConfigLoader
    DefaultValues --> ConfigLoader
    
    ConfigLoader --> Validation
    Validation --> MemoryosInit
    MemoryosInit --> ComponentInit
```

**Configuration Parameter Categories:**

| Category | Parameters | Purpose |
|----------|------------|---------|
| **Identity** | `user_id`, `assistant_id` | System identification |
| **API Configuration** | `openai_api_key`, `openai_base_url`, `llm_model` | LLM provider settings |
| **Storage** | `data_storage_path` | Persistence configuration |
| **Memory Capacities** | `short_term_capacity`, `mid_term_capacity`, `long_term_knowledge_capacity` | Memory layer sizing |
| **Processing Thresholds** | `mid_term_heat_threshold`, `mid_term_similarity_threshold` | Promotion criteria |
| **Retrieval** | `retrieval_queue_capacity`, `embedding_model_name` | Context retrieval settings |

Sources: [docs/docs.html:522-631]()

### Multi-Model Configuration

MemoryOS supports multiple LLM providers through unified configuration patterns.

**Supported Providers:**

| Provider | Configuration | Models |
|----------|--------------|--------|
| **OpenAI** | `OPENAI_API_KEY` | `gpt-4o-mini`, `gpt-4` |
| **Anthropic** | `ANTHROPIC_API_KEY` | Claude series |
| **Deepseek** | `DEEPSEEK_API_KEY` | `deepseek-r1` |
| **Qwen** | `QWEN_API_KEY` | Qwen3 series |
| **Local** | Custom `base_url` | vLLM, Ollama deployments |

**Configuration Example:**

```python
# Multi-provider configuration
configs = {
    "openai": {
        "openai_api_key": os.getenv("OPENAI_API_KEY"),
        "openai_base_url": "https://api.openai.com/v1",
        "llm_model": "gpt-4o-mini"
    },
    "deepseek": {
        "openai_api_key": os.getenv("DEEPSEEK_API_KEY"), 
        "openai_base_url": "https://api.deepseek.com/v1",
        "llm_model": "deepseek-r1"
    }
}
```

Sources: [README.md:113-157]()

## Integration Approaches

### Synchronous Integration Pattern

For applications requiring immediate memory operations with direct control flow.

```python
class ApplicationWithMemory:
    def __init__(self):
        self.memory = Memoryos(
            user_id=self.get_user_id(),
            openai_api_key=self.get_api_key(),
            data_storage_path=self.get_storage_path()
        )
    
    def process_user_interaction(self, user_input):
        # Generate response with memory context
        response = self.memory.get_response(user_input)
        
        # Store the interaction
        self.memory.add_memory(user_input, response)
        
        return response
```

### Asynchronous Integration Pattern

For high-throughput applications requiring non-blocking memory operations.

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

class AsyncMemoryIntegration:
    def __init__(self):
        self.memory = Memoryos(...)
        self.executor = ThreadPoolExecutor(max_workers=4)
    
    async def add_memory_async(self, user_input, agent_response):
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            self.executor,
            self.memory.add_memory,
            user_input,
            agent_response
        )
    
    async def get_response_async(self, query):
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor,
            self.memory.get_response,
            query
        )
```

Sources: [README.md:58-67]()

### Batch Processing Integration

For applications processing multiple conversations or bulk memory operations.

```python
class BatchMemoryProcessor:
    def __init__(self):
        self.memory = Memoryos(...)
    
    def process_conversation_batch(self, conversations):
        for conversation in conversations:
            for turn in conversation:
                self.memory.add_memory(
                    turn['user_input'],
                    turn['agent_response']
                )
    
    def bulk_retrieve(self, queries):
        return [self.memory.get_response(query) for query in queries]
```

## Advanced Implementation Topics

### Custom Storage Backend Implementation

Extend MemoryOS with custom storage providers by implementing the storage interface pattern used in the ChromaDB variant.

```python
class CustomStorageProvider:
    def __init__(self, config):
        self.config = config
        
    def store_short_term_memory(self, data):
        # Custom storage logic
        pass
        
    def retrieve_short_term_memory(self):
        # Custom retrieval logic
        pass
```

### Memory Heat Calculation Customization

The heat calculation mechanism in `MidTermMemory` can be customized for specific use cases:

```python
# Heat calculation components
def calculate_heat(visit_count, interaction_length, recency):
    """
    Heat = N_visit + L_interaction + R_recency
    """
    return visit_count + interaction_length + recency
```

Sources: [README.md:212-218]()

### Embedding Model Integration

MemoryOS supports multiple embedding models for semantic similarity:

| Model | Use Case | Configuration |
|-------|----------|---------------|
| `BAAI/bge-m3` | Multilingual, high accuracy | `embedding_model_name="BAAI/bge-m3"` |
| `all-MiniLM-L6-v2` | Fast, lightweight | `embedding_model_name="all-MiniLM-L6-v2"` |
| `Qwen/Qwen3-Embedding-0.6B` | Chinese language optimized | `embedding_model_name="Qwen/Qwen3-Embedding-0.6B"` |

### Performance Optimization

MemoryOS implements several performance optimizations:

- **Parallel Processing**: LLM calls for user profile and knowledge extraction run in parallel
- **Capacity Management**: Automatic eviction using LFU (Least Frequently Used) algorithm
- **Threshold-based Processing**: Heat thresholds prevent unnecessary processing
- **Efficient Retrieval**: Vector similarity search for relevant context

Sources: [README.md:58-67](), [docs/docs.html:621-629]()

---


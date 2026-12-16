<!-- source: DeepWiki mcp.deepwiki.com · repo BAI-LAB/MemoryOS · page 6 Supporting Systems · fetched 2026-11-16 -->

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the utility functions, LLM integration, and prompt management systems that enable the core memory operations across all MemoryOS deployment variants. These supporting systems provide the foundational infrastructure for multi-provider LLM interactions, embedding generation, storage backend integration, and various analytical processes that power the intelligent memory hierarchy.

The supporting systems vary across the three main deployment variants: PyPI package, ChromaDB enhanced, and MCP server implementations. Each variant provides specialized utilities while maintaining consistent core functionality.

For information about the main memory components that these systems support, see [Memory Components](#5). For details about deployment-specific implementations, see [Deployment Variants](#3).

## Multi-Provider LLM Integration

MemoryOS supports multiple LLM providers through a unified OpenAI-compatible API interface. The `OpenAIClient` class provides centralized authentication and request management across all supported providers.

**Multi-Provider LLM Architecture**

```mermaid
graph TB
    subgraph "LLM_Providers"
        OpenAI_API["OpenAI GPT<br/>gpt-4o-mini, gpt-3.5-turbo"]
        Anthropic_API["Anthropic Claude<br/>Claude-3, Claude-3.5"]
        Deepseek_API["Deepseek-R1<br/>deepseek-chat"]
        Qwen_API["Qwen/Qwen3<br/>qwen-turbo, qwen-plus"]
        vLLM_API["vLLM Local<br/>Local deployment"]
        Llama_API["Llama Factory<br/>Local fine-tuning"]
    end
    
    subgraph "Client_Layer"
        OpenAIClient["OpenAIClient<br/>utils.py"]
        chat_completion["chat_completion()<br/>Unified interface"]
    end
    
    subgraph "Configuration_Management"
        api_key_config["API Key Management<br/>Provider-specific keys"]
        base_url_config["Base URL Configuration<br/>Custom endpoints"]
        model_config["Model Selection<br/>Provider-specific models"]
    end
    
    subgraph "LLM_Operations"
        gpt_summarize["gpt_summarize_dialogs()"]
        gpt_personality["gpt_personality_analysis()"]
        gpt_multi_summary["gpt_generate_multi_summary()"]
        gpt_update_profile["gpt_update_profile()"]
    end
    
    OpenAIClient --> chat_completion
    chat_completion --> OpenAI_API
    chat_completion --> Anthropic_API
    chat_completion --> Deepseek_API
    chat_completion --> Qwen_API
    chat_completion --> vLLM_API
    chat_completion --> Llama_API
    
    api_key_config --> OpenAIClient
    base_url_config --> OpenAIClient
    model_config --> OpenAIClient
    
    gpt_summarize --> chat_completion
    gpt_personality --> chat_completion
    gpt_multi_summary --> chat_completion
    gpt_update_profile --> chat_completion
```

**Provider Configuration Matrix**

| Provider | API Key Environment | Base URL | Default Model | Support Status |
|----------|---------------------|----------|---------------|----------------|
| OpenAI | `OPENAI_API_KEY` | `https://api.openai.com/v1` | `gpt-4o-mini` | ✅ Full |
| Anthropic | `ANTHROPIC_API_KEY` | Custom endpoint | `claude-3-haiku` | ✅ Full |
| Deepseek-R1 | `DEEPSEEK_API_KEY` | Custom endpoint | `deepseek-chat` | ✅ Full |
| Qwen/Qwen3 | `QWEN_API_KEY` | Custom endpoint | `qwen-turbo` | ✅ Full |
| vLLM | Local configuration | Local deployment | User-defined | ✅ Full |
| Llama Factory | Local configuration | Local deployment | User-defined | ✅ Full |

**Universal API Interface**

All providers use the OpenAI chat completion interface, enabling seamless provider switching through configuration changes. The client handles authentication, error handling, and response formatting consistently across providers.

Sources: [README.md:113-158]()

## Prompt Management System

The `prompts.py` module contains a comprehensive collection of prompt templates that enable the system's LLM-driven intelligence features. These prompts are organized by functional area and provide consistent interfaces for various analytical tasks.

```mermaid
graph TB
    subgraph "Response Generation"
        GENERATE_SYSTEM_RESPONSE_SYSTEM_PROMPT["GENERATE_SYSTEM_RESPONSE_SYSTEM_PROMPT<br/>prompts.py:6-12"]
        GENERATE_SYSTEM_RESPONSE_USER_PROMPT["GENERATE_SYSTEM_RESPONSE_USER_PROMPT<br/>prompts.py:14-28"]
    end
    
    subgraph "Knowledge Extraction"
        ASSISTANT_KNOWLEDGE_EXTRACTION_SYSTEM_PROMPT["ASSISTANT_KNOWLEDGE_EXTRACTION_SYSTEM_PROMPT<br/>prompts.py:31-34"]
        ASSISTANT_KNOWLEDGE_EXTRACTION_USER_PROMPT["ASSISTANT_KNOWLEDGE_EXTRACTION_USER_PROMPT<br/>prompts.py:36-66"]
    end
    
    subgraph "Conversation Analysis"
        SUMMARIZE_DIALOGS_SYSTEM_PROMPT["SUMMARIZE_DIALOGS_SYSTEM_PROMPT<br/>prompts.py:69"]
        MULTI_SUMMARY_SYSTEM_PROMPT["MULTI_SUMMARY_SYSTEM_PROMPT<br/>prompts.py:73"]
        CONTINUITY_CHECK_SYSTEM_PROMPT["CONTINUITY_CHECK_SYSTEM_PROMPT<br/>prompts.py:200"]
        META_INFO_SYSTEM_PROMPT["META_INFO_SYSTEM_PROMPT<br/>prompts.py:208-211"]
    end
    
    subgraph "Personality Analysis"
        PERSONALITY_ANALYSIS_SYSTEM_PROMPT["PERSONALITY_ANALYSIS_SYSTEM_PROMPT<br/>prompts.py:80-90"]
        PERSONALITY_ANALYSIS_USER_PROMPT["PERSONALITY_ANALYSIS_USER_PROMPT<br/>prompts.py:92-185"]
        UPDATE_PROFILE_SYSTEM_PROMPT["UPDATE_PROFILE_SYSTEM_PROMPT<br/>prompts.py:188"]
    end
    
    subgraph "Content Processing"
        EXTRACT_THEME_SYSTEM_PROMPT["EXTRACT_THEME_SYSTEM_PROMPT<br/>prompts.py:192"]
        EXTRACT_KEYWORDS_SYSTEM_PROMPT["EXTRACT_KEYWORDS_SYSTEM_PROMPT<br/>prompts.py:196"]
    end
```

**90-Dimension Personality Analysis Framework**

The personality analysis system includes a comprehensive 90-dimension framework covering psychological models, AI alignment preferences, and content platform interests. This framework is embedded in `PERSONALITY_ANALYSIS_USER_PROMPT` and includes:

| Category | Dimensions | Examples |
|----------|------------|----------|
| Psychological Model | 16 dimensions | Extraversion, Openness, Conscientiousness, Need for Achievement |
| AI Alignment | 8 dimensions | Helpfulness, Honesty, Safety, Instruction Compliance |
| Content Platform Interests | 66 dimensions | Science Interest, Tech Interest, Gaming Interest, Language Style |

Sources: [memoryos/prompts.py:92-185]()

## Multi-Model Embedding System

MemoryOS supports multiple embedding models through the `SentenceTransformer` framework, with different models optimized for various deployment scenarios and language requirements.

**Multi-Model Embedding Architecture**

```mermaid
graph TB
    subgraph "Text_Input"
        raw_text["Raw Text Input<br/>User queries, responses"]
    end
    
    subgraph "Embedding_Models"
        bge_m3["BAAI/bge-m3<br/>Multilingual, High-quality"]
        qwen_embed["Qwen/Qwen3-Embedding-0.6B<br/>Chinese-optimized"]
        minilm["all-MiniLM-L6-v2<br/>Lightweight, Fast"]
    end
    
    subgraph "Embedding_Pipeline"
        get_embedding["get_embedding()<br/>Model selection"]
        model_cache["_model_cache<br/>Global model caching"]
        normalize_vector["normalize_vector()<br/>L2 normalization"]
    end
    
    subgraph "Vector_Storage_Backends"
        faiss_index["FAISS Index<br/>PyPI variant"]
        chromadb_collection["ChromaDB Collection<br/>ChromaDB variant"]
        memory_vectors["Memory Vectors<br/>MCP variant"]
    end
    
    subgraph "Similarity_Operations"
        semantic_search["Semantic Search<br/>Context retrieval"]
        similarity_scoring["Similarity Scoring<br/>Relevance ranking"]
        vector_clustering["Vector Clustering<br/>Topic grouping"]
    end
    
    raw_text --> get_embedding
    get_embedding --> bge_m3
    get_embedding --> qwen_embed
    get_embedding --> minilm
    
    bge_m3 --> model_cache
    qwen_embed --> model_cache
    minilm --> model_cache
    
    model_cache --> normalize_vector
    normalize_vector --> faiss_index
    normalize_vector --> chromadb_collection
    normalize_vector --> memory_vectors
    
    faiss_index --> semantic_search
    chromadb_collection --> semantic_search
    memory_vectors --> semantic_search
    
    semantic_search --> similarity_scoring
    semantic_search --> vector_clustering
```

**Embedding Model Specifications**

| Model | Dimensions | Strengths | Use Cases | Deployment Variants |
|-------|------------|-----------|-----------|-------------------|
| `BAAI/bge-m3` | 1024 | Multilingual, SOTA performance | Production, ChromaDB variant | PyPI, ChromaDB, MCP |
| `Qwen/Qwen3-Embedding-0.6B` | 768 | Chinese language optimization | Chinese users, Qwen models | PyPI, MCP |
| `all-MiniLM-L6-v2` | 384 | Lightweight, fast inference | Development, resource-constrained | PyPI (default) |

**Model Selection by Deployment**

```mermaid
graph LR
    subgraph "PyPI_Variant"
        pypi_default["all-MiniLM-L6-v2<br/>Default lightweight"]
        pypi_config["configurable<br/>embedding_model_name"]
    end
    
    subgraph "ChromaDB_Variant"
        chromadb_default["BAAI/bge-m3<br/>High-quality vectors"]
        chromadb_persistent["Persistent vector storage"]
    end
    
    subgraph "MCP_Variant"
        mcp_default["BAAI/bge-m3<br/>Multi-client support"]
        mcp_config["Server-level configuration"]
    end
    
    pypi_config --> pypi_default
    chromadb_persistent --> chromadb_default
    mcp_config --> mcp_default
```

Sources: [README.md:282](), [README.md:340](), [README.md:373]()

## Time Decay and Temporal Operations

The system includes temporal utility functions that support the heat-based prioritization mechanism in mid-term memory. The `compute_time_decay` function implements exponential decay based on configurable time constants.

```mermaid
graph TB
    subgraph "Time Inputs"
        event_timestamp["event_timestamp_str<br/>YYYY-MM-DD HH:MM:SS"]
        current_timestamp["current_timestamp_str<br/>YYYY-MM-DD HH:MM:SS"]
        tau_hours["tau_hours<br/>Default: 24"]
    end
    
    subgraph "Time Processing"
        compute_time_decay["compute_time_decay()<br/>utils.py:65-74"]
        delta_hours["Δt (hours)"]
        exp_decay["exp(-Δt/τ)"]
    end
    
    subgraph "Memory Applications"
        heat_calculation["Heat Score Calculation<br/>Mid-term Memory"]
        recency_weight["Recency Weight<br/>0.0 to 1.0"]
    end
    
    event_timestamp --> compute_time_decay
    current_timestamp --> compute_time_decay
    tau_hours --> compute_time_decay
    
    compute_time_decay --> delta_hours
    delta_hours --> exp_decay
    exp_decay --> recency_weight
    recency_weight --> heat_calculation
```

**Temporal Decay Formula**

The time decay function implements: `decay = exp(-Δt / τ)` where Δt is the time difference in hours and τ is the time constant (default 24 hours). This provides a smooth decay curve that prioritizes recent interactions while preserving older significant events.

Sources: [memoryos/utils.py:65-74]()

## LLM-Based Analysis Functions

The system provides a comprehensive suite of LLM-based analysis functions that enable intelligent processing of conversational data. These functions integrate the prompt templates with the OpenAI client to perform specific analytical tasks.

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `gpt_summarize_dialogs` | Generate topic summaries | Dialog list | Summary text |
| `gpt_generate_multi_summary` | Multi-topic analysis | Conversation text | JSON structure with themes |
| `gpt_personality_analysis` | Extract user traits | Dialog list | Profile, private data, assistant knowledge |
| `gpt_update_profile` | Merge profile data | Old profile + new analysis | Updated profile |
| `gpt_extract_theme` | Extract main theme | Answer text | Theme string |
| `llm_extract_keywords` | Extract keywords | Text | Keyword list |
| `check_conversation_continuity` | Detect topic shifts | Two conversation pages | Boolean |
| `generate_page_meta_info` | Update meta summaries | Previous meta + new dialog | Updated meta |

**Personality Analysis Output Structure**

The `gpt_personality_analysis` function returns a structured dictionary with three key components:

```mermaid
graph TB
    subgraph "Personality Analysis Input"
        dialogs["Dialog List<br/>user_input + agent_response + timestamp"]
        known_traits["Known User Traits<br/>Previous Analysis"]
    end
    
    subgraph "LLM Processing"
        personality_prompt["PERSONALITY_ANALYSIS_USER_PROMPT<br/>90 Dimensions Framework"]
        llm_analysis["LLM Analysis<br/>gpt-4o-mini"]
    end
    
    subgraph "Structured Output"
        profile["profile: User Traits<br/>Dimension: Level + Reasoning"]
        private_data["private: Personal Information<br/>Facts with Context"]
        assistant_knowledge["assistant_knowledge: AI Capabilities<br/>Actions + Timestamps"]
    end
    
    dialogs --> personality_prompt
    known_traits --> personality_prompt
    personality_prompt --> llm_analysis
    
    llm_analysis --> profile
    llm_analysis --> private_data
    llm_analysis --> assistant_knowledge
```

Sources: [memoryos/utils.py:103-157]()

## Integration with Core Memory Components

The supporting systems integrate seamlessly with the core memory hierarchy, providing essential services for memory transitions, context retrieval, and intelligent analysis.

```mermaid
graph TB
    subgraph "Supporting Systems"
        OpenAIClient_Support["OpenAIClient<br/>utils.py"]
        prompts_support["Prompts<br/>prompts.py"]
        embedding_support["Embedding Utils<br/>get_embedding()"]
        time_decay_support["Time Decay<br/>compute_time_decay()"]
        llm_functions["LLM Analysis Functions<br/>gpt_* functions"]
    end
    
    subgraph "Core Memory Operations"
        Updater_Core["Updater<br/>Memory Transitions"]
        Retriever_Core["Retriever<br/>Context Aggregation"]
        STM_Core["Short-term Memory<br/>QA Storage"]
        MTM_Core["Mid-term Memory<br/>Session Management"]
        LTM_Core["Long-term Memory<br/>Profile Storage"]
    end
    
    subgraph "Memory Processes"
        summarization["Dialog Summarization"]
        personality_analysis["Personality Analysis"]
        continuity_detection["Continuity Detection"]
        embedding_generation["Embedding Generation"]
        heat_calculation["Heat Calculation"]
        similarity_search["Similarity Search"]
    end
    
    OpenAIClient_Support --> llm_functions
    prompts_support --> llm_functions
    
    llm_functions --> summarization
    llm_functions --> personality_analysis
    llm_functions --> continuity_detection
    
    embedding_support --> embedding_generation
    time_decay_support --> heat_calculation
    
    embedding_generation --> similarity_search
    
    Updater_Core --> summarization
    Updater_Core --> personality_analysis
    Updater_Core --> continuity_detection
    Updater_Core --> heat_calculation
    
    Retriever_Core --> similarity_search
    Retriever_Core --> embedding_generation
    
    MTM_Core --> heat_calculation
    MTM_Core --> similarity_search
    LTM_Core --> similarity_search
```

**Service Dependencies**

The core memory components depend on supporting systems for:

- **Updater**: Uses LLM functions for dialog summarization, personality analysis, and continuity detection
- **Retriever**: Uses embedding utilities for similarity search and context aggregation
- **Mid-term Memory**: Uses time decay functions for heat calculation and FAISS for vector search
- **Long-term Memory**: Uses embedding utilities for semantic similarity matching

Sources: [memoryos/utils.py:79-213](), [memoryos/prompts.py:1-224]()

---


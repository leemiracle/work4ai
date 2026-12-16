<!-- source: DeepWiki mcp.deepwiki.com · repo BAI-LAB/MemoryOS · page 5 Memory Components · fetched 2026-11-16 -->

# Memory Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an overview of MemoryOS's three-tier memory hierarchy and how the memory components interact across different deployment variants. Each memory layer implements specific capacity management, data persistence, and promotion mechanisms that collectively enable intelligent, context-aware memory management for AI agents.

For detailed implementation of individual memory layers, see [Short-Term Memory](#5.1), [Mid-Term Memory](#5.2), and [Long-Term Memory](#5.3). For the architectural context of how these components fit into the broader system, see [Core Architecture](#4) and [Memory Hierarchy](#4.1).

## Memory Architecture Overview

MemoryOS implements a hierarchical memory system inspired by operating system memory management principles. The three-tier architecture consists of Short-Term Memory (STM), Mid-Term Memory (MTM), and Long-Term Memory (LTM), each with distinct characteristics and purposes.

### Memory Tier Characteristics

| Memory Tier | Capacity | Data Structure | Promotion Trigger | Storage Backend |
|-------------|----------|----------------|-------------------|----------------|
| Short-Term | 7-10 QA pairs | List of recent interactions | Capacity overflow | In-memory list |
| Mid-Term | ~2000 sessions | Heat-scored session segments | Heat threshold | JSON/ChromaDB |
| Long-Term | ~100 profiles/facts | User profiles + knowledge base | Analysis completion | JSON/ChromaDB/FAISS |

**Memory Hierarchy Data Flow**
```mermaid
graph TD
    UserInput["User Input"] --> AddMemory["add_memory()"]
    AgentResponse["Agent Response"] --> AddMemory
    
    AddMemory --> STM["ShortTermMemory<br/>short_term.py"]
    
    STM --> CapacityCheck{"Capacity Full?<br/>(7-10 items)"}
    CapacityCheck -->|Yes| Updater["Updater.process()<br/>updater.py"]
    
    Updater --> MTM["MidTermMemory<br/>mid_term.py"]
    MTM --> HeatCalc["Heat Calculation<br/>N_visit + L_interaction + R_recency"]
    
    HeatCalc --> HeatThreshold{"Heat > Threshold?<br/>(default: 5.0)"}
    HeatThreshold -->|Yes| ParallelAnalysis["Parallel LLM Analysis"]
    
    ParallelAnalysis --> ProfileUpdate["User Profile Update"]
    ParallelAnalysis --> KnowledgeExtract["Knowledge Extraction"]
    
    ProfileUpdate --> LTM["LongTermMemory<br/>long_term.py"]
    KnowledgeExtract --> LTM
    
    style STM fill:#e8f5e8
    style MTM fill:#fff3e0  
    style LTM fill:#f3e5f5
    style Updater fill:#e1f5fe
```

Sources: [README.md:195-203](), [README.md:25](), [README.md:186-188]()

## Core Memory Components

Each memory component is implemented as a separate class with specific responsibilities for data management, capacity control, and interaction with other system modules.

### Component Implementation Map

**Memory Component Classes and Files**
```mermaid
graph TB
    subgraph "Core Memory Classes"
        STMClass["ShortTermMemory<br/>short_term.py"]
        MTMClass["MidTermMemory<br/>mid_term.py"] 
        LTMClass["LongTermMemory<br/>long_term.py"]
    end
    
    subgraph "Processing Modules"
        UpdaterClass["Updater<br/>updater.py"]
        RetrieverClass["Retriever<br/>retriever.py"]
        MemoryosClass["Memoryos<br/>memoryos.py"]
    end
    
    subgraph "Storage & Utilities"
        UtilsModule["Utility Functions<br/>utils.py"]
        PromptsModule["LLM Prompts<br/>prompts.py"]
        StorageProviders["Storage Backends<br/>JSON/ChromaDB/FAISS"]
    end
    
    MemoryosClass --> STMClass
    MemoryosClass --> MTMClass
    MemoryosClass --> LTMClass
    MemoryosClass --> UpdaterClass
    MemoryosClass --> RetrieverClass
    
    UpdaterClass --> MTMClass
    UpdaterClass --> LTMClass
    RetrieverClass --> STMClass
    RetrieverClass --> MTMClass  
    RetrieverClass --> LTMClass
    
    STMClass --> UtilsModule
    MTMClass --> UtilsModule
    LTMClass --> UtilsModule
    
    UpdaterClass --> PromptsModule
    RetrieverClass --> PromptsModule
    
    MTMClass --> StorageProviders
    LTMClass --> StorageProviders
    
    style MemoryosClass fill:#e1f5fe
    style STMClass fill:#e8f5e8
    style MTMClass fill:#fff3e0
    style LTMClass fill:#f3e5f5
```

Sources: [README.md:191-203]()

## Memory Component Interactions

The memory components operate through a coordinated system of capacity management, promotion algorithms, and retrieval mechanisms that ensure optimal memory utilization and contextual relevance.

### Inter-Component Communication

**Memory Operations Flow**
```mermaid
sequenceDiagram
    participant U as User/Agent
    participant M as Memoryos
    participant STM as ShortTermMemory
    participant UPD as Updater
    participant MTM as MidTermMemory
    participant LTM as LongTermMemory
    participant RET as Retriever
    
    Note over U,RET: Memory Storage Phase
    U->>M: add_memory(user_input, agent_response)
    M->>STM: add_qa_pair(qa_pair)
    
    alt STM Capacity Exceeded
        STM->>UPD: trigger_update()
        UPD->>STM: get_all_interactions()
        UPD->>MTM: consolidate_to_sessions()
        UPD->>STM: clear_memory()
    end
    
    alt MTM Heat Threshold Exceeded  
        MTM->>UPD: trigger_analysis(hot_session)
        UPD->>LTM: update_user_profile()
        UPD->>LTM: add_knowledge()
        UPD->>MTM: mark_analyzed(session)
    end
    
    Note over U,RET: Memory Retrieval Phase
    U->>M: get_response(query)
    M->>RET: retrieve_context(query)
    RET->>STM: get_recent_history()
    RET->>MTM: search_relevant_sessions()
    RET->>LTM: get_user_profile()
    RET->>LTM: search_knowledge()
    RET->>M: assembled_context
```

Sources: [README.md:196](), [README.md:198](), [README.md:199](), [README.md:201](), [README.md:202]()

## Implementation Across Variants

MemoryOS memory components are implemented differently across the three main deployment variants, each optimized for specific use cases and storage requirements.

### Variant-Specific Implementations

| Component | PyPI Variant | ChromaDB Variant | MCP Variant |
|-----------|--------------|------------------|-------------|
| **Storage Backend** | JSON files | ChromaDB collections | Underlying PyPI core |
| **Short-Term Memory** | In-memory list | In-memory + ChromaDB backup | Via MCP tools |
| **Mid-Term Memory** | JSON with LFU eviction | ChromaDB with vector similarity | Managed by server |
| **Long-Term Memory** | JSON + FAISS embeddings | ChromaDB vector storage | Server-side persistence |
| **Embedding Models** | BGE-M3, Qwen, MiniLM | BGE-M3, Qwen, MiniLM | BGE-M3, Qwen, MiniLM |

### Deployment-Specific Features

**Memory Component Deployment Matrix**
```mermaid
graph TB
    subgraph "PyPI Implementation"
        PYPI_STM["short_term.py<br/>List-based storage"]
        PYPI_MTM["mid_term.py<br/>JSON + LFU eviction"]  
        PYPI_LTM["long_term.py<br/>JSON + FAISS vectors"]
        PYPI_Utils["utils.py<br/>Embedding utilities"]
    end
    
    subgraph "ChromaDB Implementation"  
        CHROMA_STM["short_term.py<br/>Memory + ChromaDB sync"]
        CHROMA_MTM["mid_term.py<br/>ChromaDB collections"]
        CHROMA_LTM["long_term.py<br/>ChromaDB vector store"]
        CHROMA_Storage["ChromaStorageProvider<br/>Unified vector backend"]
    end
    
    subgraph "MCP Implementation"
        MCP_Tools["add_memory<br/>retrieve_memory<br/>get_user_profile"]
        MCP_Server["server_new.py<br/>MCP protocol handler"]
        MCP_Core["Underlying PyPI Core<br/>Memory components"]
    end
    
    subgraph "External Storage"
        JSON["JSON Files"]
        ChromaDB["ChromaDB"]
        FAISS["FAISS Index"]
    end
    
    PYPI_STM --> JSON
    PYPI_MTM --> JSON  
    PYPI_LTM --> FAISS
    PYPI_Utils --> FAISS
    
    CHROMA_STM --> ChromaDB
    CHROMA_MTM --> ChromaDB
    CHROMA_LTM --> ChromaDB
    CHROMA_Storage --> ChromaDB
    
    MCP_Tools --> MCP_Server
    MCP_Server --> MCP_Core
    MCP_Core -.-> PYPI_STM
    MCP_Core -.-> PYPI_MTM
    MCP_Core -.-> PYPI_LTM
    
    style PYPI_STM fill:#e1f5fe
    style CHROMA_STM fill:#f3e5f5  
    style MCP_Tools fill:#e8f5e8
    style ChromaDB fill:#fff3e0
```

Sources: [README.md:223-308](), [README.md:311-356](), [README.md:357-381]()

## Memory Promotion and Heat Management

The memory system implements sophisticated algorithms for promoting data between memory tiers based on access patterns, recency, and interaction significance.

### Heat Calculation Algorithm

Memory segments in the mid-term layer accumulate "heat" scores based on three factors:
- **N_visit**: Number of times accessed
- **L_interaction**: Length of interaction content  
- **R_recency**: Recency weighting factor

When heat exceeds the configured threshold (default: 5.0), the segment triggers parallel LLM analysis for profile updates and knowledge extraction.

**Heat-Based Promotion Logic**
```mermaid
flowchart TD
    MTMSession["Mid-Term Memory Session"] --> HeatCalc["Heat = N_visit + L_interaction + R_recency"]
    HeatCalc --> Threshold{"Heat > mid_term_heat_threshold?<br/>(default: 5.0)"}
    
    Threshold -->|No| Store["Store in mid_term.py"]
    Threshold -->|Yes| ParallelLLM["Parallel LLM Processing"]
    
    ParallelLLM --> ProfileAnalysis["User Profile Analysis<br/>prompts.py templates"]
    ParallelLLM --> KnowledgeAnalysis["Knowledge Extraction<br/>prompts.py templates"]
    
    ProfileAnalysis --> UpdateProfile["Update user_profile<br/>long_term.py"]
    KnowledgeAnalysis --> AddKnowledge["Add to knowledge_base<br/>long_term.py"]
    
    UpdateProfile --> LTMStorage["Long-Term Memory Storage"]
    AddKnowledge --> LTMStorage
    
    LTMStorage --> CapacityCheck{"LTM Capacity Full?<br/>(default: 100)"}
    CapacityCheck -->|Yes| LFUEviction["LFU Eviction<br/>Remove oldest entries"]
    CapacityCheck -->|No| Persist["Persist to Storage Backend"]
    LFUEviction --> Persist
    
    style ParallelLLM fill:#ffeb3b
    style HeatCalc fill:#fff3e0
    style LTMStorage fill:#f3e5f5
```

Sources: [README.md:275-282](), [README.md:374-378]()

## Configuration and Capacity Management  

Memory components support extensive configuration for capacity limits, thresholds, and behavior tuning across all deployment variants.

### Key Configuration Parameters

| Parameter | Default Value | Purpose | Affects Component |
|-----------|---------------|---------|-------------------|
| `short_term_capacity` | 7 | STM overflow trigger | ShortTermMemory |
| `mid_term_capacity` | 2000 | MTM storage limit | MidTermMemory |
| `mid_term_heat_threshold` | 5.0 | LTM promotion trigger | MidTermMemory → LongTermMemory |
| `long_term_knowledge_capacity` | 100 | LTM knowledge limit | LongTermMemory |
| `mid_term_similarity_threshold` | 0.7 | Vector similarity cutoff | ChromaDB variant |
| `retrieval_queue_capacity` | 7 | Context assembly limit | Retriever |

The memory components implement Least Frequently Used (LFU) eviction policies when capacity limits are exceeded, ensuring that the most relevant and frequently accessed information is preserved.

Sources: [README.md:277-281](), [README.md:374-378]()

---


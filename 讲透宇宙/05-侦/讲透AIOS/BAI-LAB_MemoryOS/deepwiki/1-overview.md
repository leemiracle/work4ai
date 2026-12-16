<!-- source: DeepWiki mcp.deepwiki.com · repo BAI-LAB/MemoryOS · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/docs.html](docs/docs.html)
- [docs/memoryos.png](docs/memoryos.png)

</details>



## Purpose and Scope

This document provides a high-level introduction to MemoryOS, a memory operating system designed for personalized AI agents. MemoryOS enables coherent, personalized, and context-aware interactions by implementing a hierarchical storage architecture inspired by operating system memory management principles.

This overview covers the system's core architecture, key components, and fundamental concepts. For detailed implementation information about specific memory tiers, see [Memory Components](#4). For installation and usage instructions, see [Getting Started](#2). For in-depth architectural details, see [Core Architecture](#3).

Sources: [README.md:20-21]()

## System Architecture

MemoryOS implements a four-module architecture consisting of Storage, Updating, Retrieval, and Generation components. The system manages three distinct memory tiers with automated promotion based on usage patterns and relevance scoring.

### Core Component Overview

```mermaid
graph TB
    subgraph "Main Interface"
        Memoryos["Memoryos Class<br/>(memoryos.py)"]
    end
    
    subgraph "Processing Modules"
        Updater["Updater<br/>(updater.py)"]
        Retriever["Retriever<br/>(retriever.py)"]
    end
    
    subgraph "Memory Storage Tiers"
        ShortTermMemory["ShortTermMemory<br/>(short_term.py)"]
        MidTermMemory["MidTermMemory<br/>(mid_term.py)"]
        LongTermMemory["LongTermMemory<br/>(long_term.py)"]
    end
    
    subgraph "Supporting Systems"
        Utils["Utils & OpenAI Client<br/>(utils.py)"]
        Prompts["Prompts Repository<br/>(prompts.py)"]
    end
    
    subgraph "External Dependencies"
        OpenAI_API["OpenAI API"]
        FAISS["FAISS Vector Search"]
        FileSystem["JSON File Storage"]
    end
    
    Memoryos --> Updater
    Memoryos --> Retriever
    Memoryos --> ShortTermMemory
    Memoryos --> MidTermMemory
    Memoryos --> LongTermMemory
    
    Updater --> ShortTermMemory
    Updater --> MidTermMemory
    Updater --> LongTermMemory
    Updater --> Utils
    Updater --> Prompts
    
    Retriever --> MidTermMemory
    Retriever --> LongTermMemory
    Retriever --> Utils
    
    Utils --> OpenAI_API
    MidTermMemory --> FAISS
    LongTermMemory --> FAISS
    
    ShortTermMemory --> FileSystem
    MidTermMemory --> FileSystem
    LongTermMemory --> FileSystem
```

Sources: [README.md:34-48](), [README.md:50-62]()

### Memory Processing Pipeline

```mermaid
flowchart TD
    add_memory["add_memory()<br/>(memoryos.py)"] --> STM["ShortTermMemory<br/>QA Pairs Storage"]
    
    STM --> capacity_check{"Capacity == 7?"}
    capacity_check -->|No| wait["Continue Adding"]
    capacity_check -->|Yes| process_stm["process_short_term_to_mid_term()<br/>(updater.py)"]
    
    process_stm --> generate_embeddings["generate_embeddings()<br/>(utils.py)"]
    generate_embeddings --> MTM["MidTermMemory<br/>Session Storage"]
    
    MTM --> heat_calc["calculate_heat()<br/>(mid_term.py)"]
    heat_calc --> heat_check{"Heat >= Threshold?"}
    
    heat_check -->|No| accumulate["Continue Accumulating"]
    heat_check -->|Yes| personality_analysis["Personality Analysis<br/>(prompts.py)"]
    
    personality_analysis --> extract_profile["Extract User Profile<br/>Extract Knowledge"]
    extract_profile --> LTM["LongTermMemory<br/>Persistent Storage"]
    
    subgraph "Heat-based Promotion"
        heat_calc
        heat_check
        personality_analysis
        extract_profile
        LTM
    end
```

Sources: [README.md:53-58]()

## Core Concepts

### Memory Hierarchy

MemoryOS implements a three-tier memory hierarchy with automatic promotion mechanisms:

| Memory Tier | Capacity | Storage Format | Promotion Trigger |
|-------------|----------|----------------|-------------------|
| Short-term | 7 QA pairs | Deque structure | Capacity reached |
| Mid-term | Variable sessions | FAISS vectors + metadata | Heat threshold |
| Long-term | Persistent profiles | JSON + embeddings | Heat-based analysis |

**Short-term Memory** (`ShortTermMemory` class) maintains recent user-agent interactions as question-answer pairs in a fixed-capacity deque structure.

**Mid-term Memory** (`MidTermMemory` class) consolidates short-term interactions into session-based segments with vector embeddings for semantic search. Each segment accumulates a "heat" score based on visit frequency, interaction length, and recency decay.

**Long-term Memory** (`LongTermMemory` class) stores persistent user profiles, user knowledge, and assistant knowledge extracted through LLM-based personality analysis when mid-term segments exceed heat thresholds.

Sources: [README.md:40-46](), [README.md:54-58]()

### Heat-based Promotion System

The system uses a sophisticated heat calculation mechanism in `MidTermMemory` to identify significant conversational segments:

```mermaid
graph LR
    visits["N_visit<br/>(Visit Count)"] --> heat["Heat Score"]
    length["L_interaction<br/>(Interaction Length)"] --> heat
    recency["R_recency<br/>(Time Decay)"] --> heat
    
    heat --> threshold{"Heat >= Threshold"}
    threshold -->|Yes| promotion["Promote to<br/>LongTermMemory"]
    threshold -->|No| continue["Remain in<br/>MidTermMemory"]
```

Sources: [README.md:55-56]()

### LLM Integration

The system leverages OpenAI's LLM capabilities through the `Utils` class for:
- **Embedding Generation**: Converting text to vector representations for semantic search
- **Personality Analysis**: Extracting user traits across 90 dimensions via structured prompts
- **Knowledge Extraction**: Identifying factual information and user preferences
- **Response Generation**: Producing context-aware responses using aggregated memory context

The `Prompts` class centralizes all LLM interaction templates, ensuring consistent prompt engineering across the system.

Sources: [README.md:56-58](), [README.md:59-61]()

## System Workflow

### Memory Addition Process

1. **Input Processing**: User input and agent response are passed to `add_memory()` method in `Memoryos` class
2. **Short-term Storage**: QA pairs are stored in `ShortTermMemory` deque
3. **Capacity Management**: When capacity reaches 7, `Updater.process_short_term_to_mid_term()` is triggered
4. **Mid-term Consolidation**: Interactions are processed, embedded, and stored in `MidTermMemory`
5. **Heat Accumulation**: Sessions accumulate heat based on usage patterns
6. **Long-term Promotion**: High-heat sessions undergo personality analysis and knowledge extraction

### Response Generation Process

1. **Query Reception**: User query triggers `get_response()` method in `Memoryos` class
2. **Context Retrieval**: `Retriever` module aggregates relevant context from all memory tiers
3. **Semantic Search**: FAISS-powered vector search in mid-term and long-term memory
4. **Response Generation**: LLM generates response using comprehensive context and system prompts
5. **Memory Update**: New interaction is added to short-term memory for future reference

Sources: [README.md:52-61]()

## Performance Characteristics

On the LoCoMo benchmark, MemoryOS achieved:
- **49.11%** improvement in F1 score
- **46.18%** improvement in BLEU-1 score

These improvements demonstrate the system's effectiveness in maintaining coherent, personalized conversations through its hierarchical memory architecture.

Sources: [README.md:20-21]()

---


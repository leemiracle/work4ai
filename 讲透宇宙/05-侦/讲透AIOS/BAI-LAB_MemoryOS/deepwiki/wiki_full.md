# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/docs.html](docs/docs.html)
- [docs/memoryos.png](docs/memoryos.png)
- [memoryos-chromadb/requirements.txt](memoryos-chromadb/requirements.txt)
- [memoryos-pypi/requirements.txt](memoryos-pypi/requirements.txt)

</details>



This document provides installation, configuration, and initial setup instructions for MemoryOS across its three deployment variants. It covers the essential steps to get a functional MemoryOS instance running and demonstrates basic memory operations.

For detailed architectural concepts, see [Core Architecture](#4). For comprehensive configuration options, see [Configuration Reference](#7.1). For deployment-specific implementation details, see [Deployment Variants](#3).

## Prerequisites

MemoryOS requires Python 3.10 or higher and supports multiple LLM providers and embedding models. All deployment variants share these common requirements:

| Requirement | Version | Purpose |
|-------------|---------|----------|
| Python | ≥ 3.10 | Core runtime |
| OpenAI API Key | - | LLM access (or compatible provider) |
| Storage Space | ~100MB+ | Memory persistence |

```bash
conda create -n MemoryOS python=3.10
conda activate MemoryOS
```

**Sources:** [README.md:227-231]()

## Deployment Options Overview

MemoryOS offers three deployment variants, each optimized for different use cases:

### Deployment Architecture

```mermaid
graph TB
    subgraph "MemoryOS Deployment Options"
        subgraph "memoryos-pypi"
            PYPI_Main["Memoryos"]
            PYPI_Storage["JSON Storage"]
            PYPI_Embed["FAISS Embeddings"]
        end
        
        subgraph "memoryos-chromadb"
            CHROMA_Main["Memoryos"]
            CHROMA_Storage["ChromaStorageProvider"]
            CHROMA_DB["ChromaDB"]
        end
        
        subgraph "memoryos-mcp"
            MCP_Server["server_new.py"]
            MCP_Tools["add_memory<br/>retrieve_memory<br/>get_user_profile"]
            MCP_Core["Memoryos Instance"]
        end
    end
    
    subgraph "Client Applications"
        Claude["Claude Desktop"]
        Cline["Cline VS Code"]
        Cursor["Cursor Editor"]
        Python["Direct Python"]
    end
    
    PYPI_Main --> PYPI_Storage
    PYPI_Main --> PYPI_Embed
    
    CHROMA_Main --> CHROMA_Storage
    CHROMA_Storage --> CHROMA_DB
    
    MCP_Server --> MCP_Tools
    MCP_Tools --> MCP_Core
    
    Python --> PYPI_Main
    Python --> CHROMA_Main
    
    Claude --> MCP_Server
    Cline --> MCP_Server
    Cursor --> MCP_Server
```

**Sources:** [README.md:161-176](), [README.md:223-382]()

## Installation

### Option 1: PyPI Package (Direct Integration)

The core `memoryos-pypi` variant provides direct Python integration with JSON persistence:

```bash
# From PyPI
pip install memoryos-pro -i https://pypi.org/simple

# From source (latest)
git clone https://github.com/BAI-LAB/MemoryOS.git
cd MemoryOS/memoryos-pypi
pip install -r requirements.txt
```

### Option 2: ChromaDB Enhanced

The `memoryos-chromadb` variant adds vector database capabilities:

```bash
git clone https://github.com/BAI-LAB/MemoryOS.git
cd MemoryOS/memoryos-chromadb
pip install -r requirements.txt
```

### Option 3: MCP Server

The `memoryos-mcp` variant enables multi-client protocol integration:

```bash
git clone https://github.com/BAI-LAB/MemoryOS.git
cd MemoryOS/memoryos-mcp
pip install -r requirements.txt
```

### Option 4: Docker Deployment

For containerized deployment:

```bash
# Pull official image
docker pull ghcr.io/bai-lab/memoryos:latest
docker run -it --gpus=all ghcr.io/bai-lab/memoryos /bin/bash

# Or build from source
docker build -t memoryos .
docker run -it --gpus=all memoryos /bin/bash
```

**Sources:** [README.md:235-244](), [README.md:325-328](), [README.md:359-363](), [README.md:384-402]()

## Basic Configuration

### Core Configuration Parameters

All MemoryOS variants require these essential parameters:

```python
# Required parameters
user_id = "demo_user"                    # User identifier
openai_api_key = "YOUR_API_KEY"         # LLM provider key  
data_storage_path = "./memoryos_data"   # Storage location
assistant_id = "demo_assistant"         # Assistant identifier
llm_model = "gpt-4o-mini"              # LLM model name

# Memory capacity settings
short_term_capacity = 7                 # STM QA pairs limit
mid_term_capacity = 2000               # MTM sessions limit  
long_term_knowledge_capacity = 100     # LTM knowledge items

# Processing thresholds
mid_term_heat_threshold = 5.0          # MTM->LTM promotion
retrieval_queue_capacity = 7           # Context retrieval limit

# Model configuration
embedding_model_name = "BAAI/bge-m3"   # Embedding model
```

### Configuration Flow

```mermaid
flowchart TD
    Config["Configuration"]
    
    subgraph "Required Parameters"
        UserID["user_id"]
        APIKey["openai_api_key"] 
        StoragePath["data_storage_path"]
        AssistantID["assistant_id"]
    end
    
    subgraph "Memory Settings"
        STMCap["short_term_capacity: 7"]
        MTMCap["mid_term_capacity: 2000"]
        LTMCap["long_term_knowledge_capacity: 100"]
        HeatThreshold["mid_term_heat_threshold: 5.0"]
    end
    
    subgraph "Model Settings"
        LLMModel["llm_model: gpt-4o-mini"]
        EmbedModel["embedding_model_name: BAAI/bge-m3"]
    end
    
    Config --> UserID
    Config --> APIKey
    Config --> StoragePath
    Config --> AssistantID
    
    Config --> STMCap
    Config --> MTMCap  
    Config --> LTMCap
    Config --> HeatThreshold
    
    Config --> LLMModel
    Config --> EmbedModel
```

**Sources:** [README.md:256-283](), [docs/docs.html:524-631]()

## First Steps

### PyPI Variant Basic Usage

Create your first MemoryOS instance with the `Memoryos` class:

```python
from memoryos import Memoryos

# Initialize MemoryOS
memo = Memoryos(
    user_id="demo_user",
    openai_api_key="YOUR_OPENAI_API_KEY",
    openai_base_url="",  # Optional custom endpoint
    data_storage_path="./simple_demo_data",
    llm_model="gpt-4o-mini",
    assistant_id="demo_assistant",
    short_term_capacity=7,
    mid_term_heat_threshold=5,
    retrieval_queue_capacity=7,
    long_term_knowledge_capacity=100,
    embedding_model_name="BAAI/bge-m3"
)

# Add memory
memo.add_memory(
    user_input="Hi! I'm Tom, I work as a data scientist in San Francisco.",
    agent_response="Hello Tom! Nice to meet you. Data science is such an exciting field."
)

# Get response with memory context
response = memo.get_response(query="What do you remember about my job?")
print(response)
```

### MCP Server Setup

For MCP integration, configure `config.json`:

```json
{
  "user_id": "user_id",
  "openai_api_key": "YOUR_API_KEY",
  "openai_base_url": "https://api.openai.com/v1",
  "data_storage_path": "./memoryos_data",
  "assistant_id": "assistant_id", 
  "llm_model": "gpt-4o-mini",
  "embedding_model_name": "BAAI/bge-m3"
}
```

Start the MCP server:

```bash
python server_new.py --config config.json
```

The server exposes three core tools:
- `add_memory`: Store conversation pairs
- `retrieve_memory`: Query memory context  
- `get_user_profile`: Access user profile

### ChromaDB Variant

The ChromaDB variant uses `ChromaStorageProvider` for enhanced vector operations:

```python  
from memoryos import Memoryos

memoryos = Memoryos(
    user_id='travel_user_test',
    openai_api_key='YOUR_API_KEY',
    openai_base_url='',
    data_storage_path='./comprehensive_test_data',
    assistant_id='travel_assistant',
    embedding_model_name='BAAI/bge-m3',
    mid_term_capacity=1000,
    mid_term_heat_threshold=13.0,
    mid_term_similarity_threshold=0.7,  # ChromaDB-specific
    short_term_capacity=2
)
```

**Sources:** [README.md:249-308](), [README.md:329-350](), [README.md:367-381]()

## Memory Operation Workflow

### Basic Memory Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant App as "Application"
    participant Memoryos as "Memoryos Class"
    participant STM as "ShortTermMemory"
    participant Updater
    participant MTM as "MidTermMemory"
    participant LTM as "LongTermMemory"
    
    User->>App: Input message
    App->>Memoryos: add_memory(user_input, agent_response)
    Memoryos->>STM: store_qa_pair()
    
    Note over STM: Capacity check
    STM-->>Updater: trigger when full
    Updater->>MTM: consolidate interactions
    
    Note over MTM: Heat accumulation
    MTM-->>Updater: trigger at threshold
    Updater->>LTM: extract profile & knowledge
    
    User->>App: Query
    App->>Memoryos: get_response(query)
    Memoryos->>STM: retrieve context
    Memoryos->>MTM: retrieve context  
    Memoryos->>LTM: retrieve context
    Memoryos-->>App: Generated response
```

**Sources:** [README.md:289-304](), [docs/docs.html:636-652]()

## Next Steps

After completing basic setup, explore these areas for deeper integration:

1. **Memory Hierarchy**: Learn how `ShortTermMemory`, `MidTermMemory`, and `LongTermMemory` classes manage different temporal scopes - see [Memory Hierarchy](#4.1)

2. **Processing Modules**: Understand how `Updater` and `Retriever` modules orchestrate memory operations - see [Processing Modules](#4.2)

3. **Advanced Configuration**: Explore heat thresholds, similarity settings, and capacity tuning - see [Configuration Reference](#7.1)

4. **Testing Framework**: Validate your setup using the comprehensive test suites available in each variant - see [Testing and Validation](#7.2)

**Sources:** [README.md:161-176]()

---

# Page: Deployment Variants

# Deployment Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/docs.html](docs/docs.html)
- [docs/memoryos.png](docs/memoryos.png)

</details>



This document explains the three different ways to deploy MemoryOS and provides guidance on when to use each variant. MemoryOS offers three distinct deployment architectures, each optimized for different use cases and integration patterns.

For detailed implementation specifics of each variant, see [PyPI Package](#3.1), [ChromaDB Enhanced](#3.2), and [MCP Server](#3.3). For core architectural concepts shared across all variants, see [Core Architecture](#4).

## Overview of Deployment Options

MemoryOS provides three deployment variants that share the same core memory hierarchy and processing logic but differ in their storage backends, integration methods, and target use cases:

| Variant | Primary Use Case | Storage Backend | Integration Method |
|---------|------------------|-----------------|-------------------|
| **memoryos-pypi** | Direct Python integration | JSON files | Direct import |
| **memoryos-chromadb** | Vector-enhanced applications | ChromaDB | Direct import |
| **memoryos-mcp** | Multi-client AI workflows | JSON files | MCP protocol |

Each variant implements the same core `Memoryos` class with identical public APIs but different underlying storage and deployment mechanisms.

Sources: [README.md:77-156](), [README.md:189-203]()

## Architecture Comparison

### Deployment Architecture Overview

```mermaid
graph TB
    subgraph "MemoryOS Deployment Variants"
        subgraph "memoryos-pypi"
            PYPI_App["Python Application"]
            PYPI_Memoryos["Memoryos Class"]
            PYPI_Storage["JSON Storage"]
            PYPI_App --> PYPI_Memoryos
            PYPI_Memoryos --> PYPI_Storage
        end
        
        subgraph "memoryos-chromadb" 
            CHROMA_App["Python Application"]
            CHROMA_Memoryos["Memoryos Class"]
            CHROMA_Provider["ChromaStorageProvider"]
            CHROMA_DB["ChromaDB"]
            CHROMA_App --> CHROMA_Memoryos
            CHROMA_Memoryos --> CHROMA_Provider
            CHROMA_Provider --> CHROMA_DB
        end
        
        subgraph "memoryos-mcp"
            MCP_Claude["Claude Desktop"]
            MCP_Cline["Cline VS Code"]
            MCP_Cursor["Cursor Editor"]
            MCP_Server["server_new.py"]
            MCP_Memoryos["Memoryos Class"]
            MCP_Storage["JSON Storage"]
            
            MCP_Claude --> MCP_Server
            MCP_Cline --> MCP_Server
            MCP_Cursor --> MCP_Server
            MCP_Server --> MCP_Memoryos
            MCP_Memoryos --> MCP_Storage
        end
    end
```

Sources: [README.md:223-308](), [README.md:310-356](), [README.md:357-381]()

### Core Component Mapping

```mermaid
graph TB
    subgraph "Shared Core Components"
        STM["short_term.py<br/>ShortTermMemory"]
        MTM["mid_term.py<br/>MidTermMemory"] 
        LTM["long_term.py<br/>LongTermMemory"]
        Updater["updater.py<br/>Updater"]
        Retriever["retriever.py<br/>Retriever"]
        Utils["utils.py<br/>OpenAIClient"]
        Prompts["prompts.py<br/>Prompt Templates"]
    end
    
    subgraph "Variant-Specific Storage"
        JSON["JSON Files<br/>memoryos-pypi"]
        ChromaStorage["ChromaStorageProvider<br/>memoryos-chromadb"]
        MCPInterface["MCP Tools<br/>add_memory, retrieve_memory<br/>get_user_profile"]
    end
    
    subgraph "External Integrations"
        LLMs["OpenAI, Anthropic<br/>Deepseek, Qwen"]
        Embeddings["BGE-M3, Qwen3<br/>MiniLM-L6-v2"]
        VectorDB["ChromaDB, FAISS"]
    end
    
    STM -.-> JSON
    MTM -.-> JSON
    LTM -.-> JSON
    
    STM -.-> ChromaStorage
    MTM -.-> ChromaStorage
    LTM -.-> ChromaStorage
    ChromaStorage --> VectorDB
    
    MCPInterface --> STM
    MCPInterface --> MTM
    MCPInterface --> LTM
    
    Utils --> LLMs
    Utils --> Embeddings
```

Sources: [README.md:189-203](), [README.md:312-322]()

## Variant Selection Guide

### When to Use PyPI Package (memoryos-pypi)

**Best for:**
- Direct Python application integration
- Simple storage requirements
- Rapid prototyping and development
- Single-user applications

**Key Characteristics:**
- Direct `import memoryos` integration
- JSON file persistence via `data_storage_path`
- Minimal dependencies
- 5x faster performance through parallelization optimizations

**Configuration Requirements:**
- `openai_api_key`: LLM provider API key
- `data_storage_path`: Local directory for JSON storage
- `embedding_model_name`: Supports "BAAI/bge-m3", "Qwen/Qwen3-Embedding-0.6B", "all-MiniLM-L6-v2"

Sources: [README.md:223-308](), [README.md:63-64]()

### When to Use ChromaDB Enhanced (memoryos-chromadb)

**Best for:**
- Vector similarity search requirements  
- Large-scale knowledge management
- Applications requiring semantic retrieval
- Production deployments with complex queries

**Key Characteristics:**
- `ChromaStorageProvider` for vector operations
- Enhanced similarity threshold controls via `mid_term_similarity_threshold`
- Advanced embedding model support
- Persistent vector database storage

**Configuration Requirements:**
- Same as PyPI plus `mid_term_similarity_threshold` parameter
- ChromaDB installation and setup
- Different `data_storage_path` when switching embedding models

Sources: [README.md:357-381](), [README.md:56]()

### When to Use MCP Server (memoryos-mcp)

**Best for:**
- Multi-client AI agent workflows
- Integration with Claude Desktop, Cline, Cursor
- Centralized memory management across applications
- Tool-based AI interactions

**Key Characteristics:**
- `server_new.py` MCP protocol implementation
- Three core tools: `add_memory`, `retrieve_memory`, `get_user_profile`
- `config.json` configuration management
- Support for multiple concurrent AI clients

**Configuration Requirements:**
- `config.json` with server-specific parameters
- MCP client configuration files (`mcp.json`)
- Python interpreter path configuration for virtual environments

Sources: [README.md:310-356](), [README.md:44-45]()

## Installation and Deployment Methods

### Package Distribution

| Variant | Installation Method | Package Location |
|---------|-------------------|------------------|
| PyPI | `pip install memoryos-pro` | PyPI registry |
| ChromaDB | `git clone + pip install -r requirements.txt` | `memoryos-chromadb/` |
| MCP | `git clone + pip install -r requirements.txt` | `memoryos-mcp/` |

### Docker Support

All variants support Docker deployment through:
- Official image: `ghcr.io/bai-lab/memoryos:latest`
- Custom builds using included `Dockerfile`
- GPU support via `--gpus=all` flag

Sources: [README.md:234-245](), [README.md:382-402](), [README.md:57]()

## Performance and Scalability Characteristics

### Memory Capacity Defaults

| Memory Layer | PyPI | ChromaDB | MCP |
|--------------|------|----------|-----|
| `short_term_capacity` | 10 | 2-10 | 10 |
| `mid_term_capacity` | 2000 | 1000+ | 2000 |
| `long_term_knowledge_capacity` | 100 | 100+ | 100 |
| `mid_term_heat_threshold` | 5.0 | 13.0+ | 5.0 |

### Performance Optimizations

- **PyPI**: 5x latency reduction through parallelization
- **ChromaDB**: Vector similarity search optimization
- **MCP**: Parallel memory retrieval and model inference

Sources: [README.md:63-64](), [README.md:58](), [README.md:374-378]()

Each deployment variant maintains the same core memory hierarchy and processing logic while optimizing for different integration patterns and use cases. The choice of variant should align with your application's storage requirements, client integration needs, and scalability expectations.

---

# Page: PyPI Package

# PyPI Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [memoryos-pypi/__init__.py](memoryos-pypi/__init__.py)
- [memoryos-pypi/memoryos.py](memoryos-pypi/memoryos.py)
- [memoryos-pypi/requirements.txt](memoryos-pypi/requirements.txt)

</details>



## Purpose and Scope

The PyPI package (`memoryos-pypi`) provides the core MemoryOS implementation designed for direct Python integration with JSON-based persistence. This variant offers a lightweight, self-contained memory management system that can be embedded directly into Python applications without external database dependencies.

This document covers the architecture, dependencies, and integration patterns specific to the PyPI package. For enhanced vector database capabilities, see [ChromaDB Enhanced](#3.2). For multi-client server deployment, see [MCP Server](#3.3). For detailed information about the memory hierarchy itself, see [Memory Hierarchy](#4.1).

## Architecture Overview

The PyPI package centers around the `Memoryos` orchestration class that coordinates all memory operations through a modular architecture. The system maintains strict separation between user-specific and assistant-specific data storage.

### Core Orchestration Pattern

```mermaid
graph TB
    subgraph "memoryos-pypi Package Structure"
        Init["__init__.py<br/>Package entry point"]
        MainClass["memoryos.py<br/>Memoryos class"]
        
        subgraph "Memory Components"
            STM["short_term.py<br/>ShortTermMemory"]
            MTM["mid_term.py<br/>MidTermMemory"]
            LTM["long_term.py<br/>LongTermMemory"]
        end
        
        subgraph "Processing Modules"
            Updater["updater.py<br/>Updater"]
            Retriever["retriever.py<br/>Retriever"]
        end
        
        subgraph "Supporting Systems"
            Utils["utils.py<br/>OpenAIClient, embeddings"]
            Prompts["prompts.py<br/>Template definitions"]
        end
        
        subgraph "Storage Backend"
            JSONFiles["JSON Files<br/>File-based persistence"]
        end
    end
    
    Init --> MainClass
    MainClass --> STM
    MainClass --> MTM
    MainClass --> LTM
    MainClass --> Updater
    MainClass --> Retriever
    
    STM --> JSONFiles
    MTM --> JSONFiles
    LTM --> JSONFiles
    
    Updater --> Utils
    Retriever --> Utils
    MainClass --> Utils
    MainClass --> Prompts
```

**Sources:** [memoryos-pypi/__init__.py:1-3](), [memoryos-pypi/memoryos.py:1-44]()

### Data Flow and Component Integration

```mermaid
graph TB
    subgraph "Memoryos Class Coordination"
        Constructor["Memoryos.__init__()<br/>user_id, data_storage_path"]
        AddMemory["add_memory()<br/>QA pair ingestion"]
        GetResponse["get_response()<br/>Query processing"]
        TriggerUpdate["_trigger_profile_and_knowledge_update_if_needed()"]
    end
    
    subgraph "Memory Layer Instances"
        STMInstance["self.short_term_memory<br/>ShortTermMemory instance"]
        MTMInstance["self.mid_term_memory<br/>MidTermMemory instance"] 
        UserLTM["self.user_long_term_memory<br/>LongTermMemory instance"]
        AssistantLTM["self.assistant_long_term_memory<br/>LongTermMemory instance"]
    end
    
    subgraph "Processing Instances"
        UpdaterInstance["self.updater<br/>Updater instance"]
        RetrieverInstance["self.retriever<br/>Retriever instance"]
        ClientInstance["self.client<br/>OpenAIClient instance"]
    end
    
    subgraph "File System Paths"
        UserDir["users/{user_id}/<br/>short_term.json<br/>mid_term.json<br/>long_term_user.json"]
        AssistantDir["assistants/{assistant_id}/<br/>long_term_assistant.json"]
    end
    
    Constructor --> STMInstance
    Constructor --> MTMInstance
    Constructor --> UserLTM
    Constructor --> AssistantLTM
    Constructor --> UpdaterInstance
    Constructor --> RetrieverInstance
    Constructor --> ClientInstance
    
    AddMemory --> STMInstance
    AddMemory --> TriggerUpdate
    
    GetResponse --> RetrieverInstance
    GetResponse --> ClientInstance
    GetResponse --> AddMemory
    
    TriggerUpdate --> MTMInstance
    TriggerUpdate --> UserLTM
    TriggerUpdate --> AssistantLTM
    
    STMInstance --> UserDir
    MTMInstance --> UserDir
    UserLTM --> UserDir
    AssistantLTM --> AssistantDir
```

**Sources:** [memoryos-pypi/memoryos.py:29-125](), [memoryos-pypi/memoryos.py:70-84](), [memoryos-pypi/memoryos.py:222-245]()

## Dependencies and Requirements

The PyPI package maintains a focused dependency set optimized for direct Python integration without requiring external database services.

### Core Dependencies

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| **Scientific Computing** | `numpy` | `1.24.*` | Numerical operations for embeddings |
| **ML/Embeddings** | `sentence-transformers` | `5.0.0` | Embedding model support |
| **Transformers** | `transformers` | `>=4.51.0` | Model loading infrastructure |
| **BGE Models** | `FlagEmbedding` | `>=1.2.9` | BGE-M3 embedding support |
| **Vector Search** | `faiss-gpu` | `>=1.7.0,<2.0.0` | Local vector similarity search |
| **HTTP Client** | `httpx[socks]` | Latest | API communication with proxy support |
| **LLM API** | `openai` | Latest | OpenAI-compatible API clients |

### Optional Dependencies

| Package | Purpose |
|---------|---------|
| `flask` | Demo web interface |
| `python-dotenv` | Environment configuration |
| `typing-extensions` | Type hint compatibility |
| `regex` | Advanced text processing |

**Sources:** [memoryos-pypi/requirements.txt:1-24]()

## Component Integration Patterns

The `Memoryos` class implements several key integration patterns that define how the PyPI package operates.

### Initialization and Configuration

The constructor handles complex initialization logic including smart defaults for embedding models and dual storage paths for user and assistant data:

```mermaid
graph TB
    subgraph "Memoryos.__init__ Flow"
        Start["Constructor Called"]
        ValidateParams["Validate user_id, api_key,<br/>data_storage_path parameters"]
        SetupEmbedding["Configure embedding_model_kwargs<br/>Smart defaults for bge-m3"]
        CreateClient["Initialize OpenAIClient"]
        SetupPaths["Define file paths:<br/>user_data_dir, assistant_data_dir"]
        EnsureDirs["ensure_directory_exists() calls"]
        InitMemory["Initialize memory components:<br/>STM, MTM, User LTM, Assistant LTM"]
        InitProcessors["Initialize Updater, Retriever"]
    end
    
    Start --> ValidateParams
    ValidateParams --> SetupEmbedding
    SetupEmbedding --> CreateClient
    CreateClient --> SetupPaths
    SetupPaths --> EnsureDirs
    EnsureDirs --> InitMemory
    InitMemory --> InitProcessors
```

Key configuration parameters handled:

- `short_term_capacity`: Default 10
- `mid_term_capacity`: Default 2000  
- `long_term_knowledge_capacity`: Default 100
- `mid_term_heat_threshold`: Default 5.0
- `embedding_model_name`: Default "all-MiniLM-L6-v2"

**Sources:** [memoryos-pypi/memoryos.py:29-125](), [memoryos-pypi/memoryos.py:52-60]()

### Memory Processing Pipeline

The core operational flow demonstrates how the system processes new information and maintains memory hierarchy:

```mermaid
graph TB
    subgraph "add_memory() Processing"
        AddCall["add_memory(user_input, agent_response)"]
        CreateQA["Create QA pair dict with timestamp"]
        AddToSTM["short_term_memory.add_qa_pair()"]
        CheckFull["short_term_memory.is_full()"]
        ProcessMTM["updater.process_short_term_to_mid_term()"]
        TriggerCheck["_trigger_profile_and_knowledge_update_if_needed()"]
    end
    
    subgraph "Profile Update Trigger Logic"
        CheckHeap["Check mid_term_memory.heap[0]"]
        CalcHeat["current_heat = -neg_heat"]
        CompareThreshold["current_heat >= mid_term_heat_threshold"]
        ParallelLLM["ThreadPoolExecutor with 2 tasks:<br/>gpt_user_profile_analysis<br/>gpt_knowledge_extraction"]
        UpdateProfile["user_long_term_memory.update_user_profile()"]
        UpdateKnowledge["Add knowledge to user/assistant LTM"]
        ResetHeat["Reset session heat, rebuild heap"]
    end
    
    AddCall --> CreateQA
    CreateQA --> AddToSTM
    AddToSTM --> CheckFull
    CheckFull -->|"True"| ProcessMTM
    CheckFull -->|"False"| TriggerCheck
    ProcessMTM --> TriggerCheck
    
    TriggerCheck --> CheckHeap
    CheckHeap --> CalcHeat
    CalcHeat --> CompareThreshold
    CompareThreshold -->|">= threshold"| ParallelLLM
    ParallelLLM --> UpdateProfile
    ParallelLLM --> UpdateKnowledge
    UpdateProfile --> ResetHeat
    UpdateKnowledge --> ResetHeat
```

**Sources:** [memoryos-pypi/memoryos.py:222-245](), [memoryos-pypi/memoryos.py:126-220](), [memoryos-pypi/memoryos.py:154-181]()

## File Structure and Organization

The PyPI package implements a hierarchical file organization that separates user data from assistant data:

### Directory Structure

```
data_storage_path/
├── users/
│   └── {user_id}/
│       ├── short_term.json      # Recent QA pairs
│       ├── mid_term.json        # Session-based memory  
│       └── long_term_user.json  # User profile + knowledge
└── assistants/
    └── {assistant_id}/
        └── long_term_assistant.json  # Assistant knowledge base
```

### Path Configuration Logic

The constructor establishes these paths through systematic directory creation:

| Path Variable | Location | Purpose |
|---------------|----------|---------|
| `self.user_data_dir` | `{data_storage_path}/users/{user_id}` | User-specific storage |
| `self.assistant_data_dir` | `{data_storage_path}/assistants/{assistant_id}` | Assistant knowledge storage |
| `user_short_term_path` | `{user_data_dir}/short_term.json` | STM persistence |
| `user_mid_term_path` | `{user_data_dir}/mid_term.json` | MTM persistence |
| `user_long_term_path` | `{user_data_dir}/long_term_user.json` | User LTM persistence |
| `assistant_long_term_path` | `{assistant_data_dir}/long_term_assistant.json` | Assistant LTM persistence |

**Sources:** [memoryos-pypi/memoryos.py:70-84]()

## Response Generation Integration

The `get_response()` method demonstrates the complete integration of all memory components for query processing:

### Context Assembly Process

```mermaid
graph TB
    subgraph "get_response() Orchestration"
        QueryInput["Query input received"]
        RetrieveContext["retriever.retrieve_context()"]
        GetSTMHistory["short_term_memory.get_all()"]
        GetUserProfile["user_long_term_memory.get_raw_user_profile()"]
        FormatContext["Assemble context sections"]
        BuildPrompts["Construct system/user prompts"]
        CallLLM["client.chat_completion()"]
        AddToMemory["add_memory() - recursive call"]
    end
    
    subgraph "Retrieval Results Structure"
        RetrievedPages["retrieved_pages from MTM"]
        UserKnowledge["retrieved_user_knowledge from User LTM"]
        AssistantKnowledge["retrieved_assistant_knowledge from Assistant LTM"]
    end
    
    subgraph "Context Sections"
        HistoryText["Short-term conversation history"]
        RetrievalText["Mid-term historical memories"]
        BackgroundContext["User profile + knowledge entries"]
        AssistantContext["Relevant assistant knowledge"]
        MetaDataText["Current conversation metadata"]
    end
    
    QueryInput --> RetrieveContext
    RetrieveContext --> RetrievedPages
    RetrieveContext --> UserKnowledge  
    RetrieveContext --> AssistantKnowledge
    RetrieveContext --> GetSTMHistory
    GetSTMHistory --> GetUserProfile
    GetUserProfile --> FormatContext
    
    RetrievedPages --> HistoryText
    UserKnowledge --> RetrievalText
    AssistantKnowledge --> BackgroundContext
    
    FormatContext --> BuildPrompts
    BuildPrompts --> CallLLM
    CallLLM --> AddToMemory
```

**Sources:** [memoryos-pypi/memoryos.py:246-342](), [memoryos-pypi/memoryos.py:252-261](), [memoryos-pypi/memoryos.py:264-296]()

## Usage Patterns

### Basic Instantiation

```python
from memoryos import Memoryos

memory_system = Memoryos(
    user_id="user123",
    openai_api_key="sk-...", 
    data_storage_path="./memory_data",
    llm_model="gpt-4o-mini"
)
```

### Conversation Flow

```python
# Add interaction to memory
memory_system.add_memory(
    user_input="What's the weather like?",
    agent_response="I'd need location info to check weather."
)

# Generate contextual response
response = memory_system.get_response(
    query="I'm in San Francisco",
    relationship_with_user="friend"
)
```

### Maintenance Operations

The PyPI package provides several utility methods for system maintenance:

| Method | Purpose |
|--------|---------|
| `get_user_profile_summary()` | Retrieve current user profile |
| `get_assistant_knowledge_summary()` | List assistant knowledge entries |
| `force_mid_term_analysis()` | Manually trigger profile analysis |

**Sources:** [memoryos-pypi/memoryos.py:345-360]()

---

# Page: ChromaDB Enhanced

# ChromaDB Enhanced

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [memoryos-chromadb/__init__.py](memoryos-chromadb/__init__.py)
- [memoryos-chromadb/memoryos.py](memoryos-chromadb/memoryos.py)
- [memoryos-chromadb/requirements.txt](memoryos-chromadb/requirements.txt)
- [memoryos-chromadb/storage_provider.py](memoryos-chromadb/storage_provider.py)

</details>



This document covers the ChromaDB-enhanced variant of MemoryOS, which provides vector database capabilities for semantic search and improved storage performance. This variant replaces the JSON-based storage of the core PyPI package with ChromaDB collections while maintaining the same API interface.

For information about the basic PyPI implementation, see [PyPI Package](#3.1). For the Multi-Client Protocol server variant, see [MCP Server](#3.3).

## Architecture Overview

The ChromaDB Enhanced variant uses the same three-tier memory hierarchy as the PyPI package but replaces JSON file storage with ChromaDB collections for vector-based semantic search capabilities.

```mermaid
graph TB
    subgraph "ChromaDB Enhanced Architecture"
        subgraph "Core Interface"
            Memoryos["Memoryos Class<br/>(memoryos.py)"]
        end
        
        subgraph "Memory Components" 
            STM["ShortTermMemory"]
            MTM["MidTermMemory"] 
            LTM_User["LongTermMemory<br/>(User)"]
            LTM_Assistant["LongTermMemory<br/>(Assistant)"]
        end
        
        subgraph "Storage Layer"
            StorageProvider["ChromaStorageProvider<br/>(storage_provider.py)"]
            
            subgraph "ChromaDB Collections"
                MidTermColl["mid_term_memory_user_{user_id}"]
                UserKnowledgeColl["user_knowledge_{user_id}"] 
                AssistantKnowledgeColl["assistant_knowledge_{assistant_id}"]
            end
            
            MetadataJSON["metadata_{user_id}_{assistant_id}.json"]
        end
        
        subgraph "External Dependencies"
            ChromaDB["ChromaDB 0.4.24"]
            EmbeddingModels["BGE-M3 / MiniLM-L6-v2<br/>SentenceTransformers"]
        end
    end
    
    Memoryos --> STM
    Memoryos --> MTM
    Memoryos --> LTM_User
    Memoryos --> LTM_Assistant
    
    STM --> StorageProvider
    MTM --> StorageProvider
    LTM_User --> StorageProvider
    LTM_Assistant --> StorageProvider
    
    StorageProvider --> MidTermColl
    StorageProvider --> UserKnowledgeColl
    StorageProvider --> AssistantKnowledgeColl
    StorageProvider --> MetadataJSON
    
    StorageProvider --> ChromaDB
    Memoryos --> EmbeddingModels
```

Sources: [memoryos-chromadb/memoryos.py:1-130](), [memoryos-chromadb/storage_provider.py:11-36]()

## ChromaDB Collections Structure

The `ChromaStorageProvider` creates three distinct ChromaDB collections for different types of memory data, each optimized for semantic search operations.

```mermaid
graph TB
    subgraph "ChromaDB Collections Layout"
        subgraph "Mid-Term Memory Collection"
            MidTermCollection["mid_term_memory_user_{user_id}"]
            
            subgraph "Document Types in Mid-Term"
                SessionDocs["Session Summary Documents<br/>type: 'session_summary'<br/>IDs: session_{session_id}"]
                PageDocs["Page Documents<br/>type: 'page'<br/>IDs: page_{page_id}"]
            end
        end
        
        subgraph "User Knowledge Collection" 
            UserKnowledgeCollection["user_knowledge_{user_id}"]
            UserKnowledgeDocs["Knowledge Documents<br/>type: 'user_knowledge'<br/>IDs: generated_from_text"]
        end
        
        subgraph "Assistant Knowledge Collection"
            AssistantKnowledgeCollection["assistant_knowledge_{assistant_id}"]  
            AssistantKnowledgeDocs["Knowledge Documents<br/>type: 'assistant_knowledge'<br/>IDs: generated_from_text"]
        end
        
        subgraph "Search Operations"
            SessionSearch["search_mid_term_sessions()<br/>Query: session summaries"]
            PageSearch["search_mid_term_pages()<br/>Query: pages in specific sessions"]
            UserKnowledgeSearch["search_user_knowledge()<br/>Query: user knowledge base"]
            AssistantKnowledgeSearch["search_assistant_knowledge()<br/>Query: assistant knowledge"]
        end
    end
    
    MidTermCollection --> SessionDocs
    MidTermCollection --> PageDocs
    UserKnowledgeCollection --> UserKnowledgeDocs
    AssistantKnowledgeCollection --> AssistantKnowledgeDocs
    
    SessionSearch --> SessionDocs
    PageSearch --> PageDocs  
    UserKnowledgeSearch --> UserKnowledgeDocs
    AssistantKnowledgeSearch --> AssistantKnowledgeDocs
```

Sources: [memoryos-chromadb/storage_provider.py:28-33](), [memoryos-chromadb/storage_provider.py:174-228](), [memoryos-chromadb/storage_provider.py:317-321]()

## Storage Provider Implementation

The `ChromaStorageProvider` class serves as the central storage abstraction, handling both ChromaDB operations and JSON metadata persistence.

### Key Components

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| `ChromaStorageProvider.__init__()` | Initializes ChromaDB client and collections | [storage_provider.py:17-36]() |
| `_safe_metadata()` | Sanitizes metadata for ChromaDB compatibility | [storage_provider.py:54-55]() |
| `_distance_to_similarity()` | Converts ChromaDB distances to similarity scores | [storage_provider.py:38-47]() |
| `save_all_metadata()` | Persists session and heap state to JSON | [storage_provider.py:74-80]() |

### Distance Functions

The storage provider supports multiple distance functions configured via the `distance_function` parameter:

- **cosine** (default): `similarity = max(0.0, 1.0 - distance)`
- **l2**: `similarity = exp(-distance)` 
- **ip** (inner product): `similarity = (distance + 1) / 2`

Sources: [memoryos-chromadb/storage_provider.py:38-47]()

## Enhanced Search Capabilities

### Mid-Term Memory Search

The ChromaDB variant provides two-stage semantic search for mid-term memory:

1. **Session-Level Search**: Uses `search_mid_term_sessions()` to find relevant conversation sessions based on summary embeddings
2. **Page-Level Search**: Uses `search_mid_term_pages()` to find specific QA pairs within identified sessions

```mermaid
flowchart TD
    subgraph "Mid-Term Memory Search Flow"
        QueryEmbedding["Query Embedding<br/>(from embedding model)"]
        
        subgraph "Stage 1: Session Search"
            SessionSearch["search_mid_term_sessions()"]
            SessionFilter["Filter: type='session_summary'<br/>user_id='{user_id}'"]
            SessionResults["Relevant Session IDs<br/>+ Similarity Scores"]
        end
        
        subgraph "Stage 2: Page Search"
            PageSearch["search_mid_term_pages()"] 
            PageFilter["Filter: type='page'<br/>session_id IN selected_sessions<br/>user_id='{user_id}'"]
            PageResults["Relevant Pages<br/>+ Similarity Scores"]
        end
        
        QueryEmbedding --> SessionSearch
        SessionSearch --> SessionFilter
        SessionFilter --> SessionResults
        SessionResults --> PageSearch
        PageSearch --> PageFilter
        PageFilter --> PageResults
    end
```

Sources: [memoryos-chromadb/storage_provider.py:174-197](), [memoryos-chromadb/storage_provider.py:202-228]()

### Knowledge Base Search

Both user and assistant knowledge collections support direct semantic search:

- `search_user_knowledge()`: Searches user's personal knowledge base
- `search_assistant_knowledge()`: Searches assistant's specialized knowledge

Sources: [memoryos-chromadb/storage_provider.py:317-321]()

## Configuration and Dependencies

### Core Dependencies

The ChromaDB variant requires specific versions defined in `requirements.txt`:

| Package | Version | Purpose |
|---------|---------|---------|
| `chromadb` | 0.4.24 | Vector database engine |
| `sentence-transformers` | Latest | Embedding model framework |
| `FlagEmbedding` | ≥1.2.9 | BGE-M3 model support |
| `transformers` | ≥4.51.0 | Required for newer embedding models |

Sources: [memoryos-chromadb/requirements.txt:1-25]()

### Embedding Model Configuration

The `Memoryos` class provides smart defaults for embedding models:

```python
# Smart defaults for BGE-M3 models
if 'bge-m3' in self.embedding_model_name.lower():
    self.embedding_model_kwargs = {'use_fp16': True}
else:
    self.embedding_model_kwargs = {}
```

Supported embedding models include:
- `all-MiniLM-L6-v2` (default)
- BGE-M3 variants with FP16 optimization
- Custom SentenceTransformer models

Sources: [memoryos-chromadb/memoryos.py:55-63]()

### Initialization Parameters

The ChromaDB variant extends the base `Memoryos` constructor with additional parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `embedding_model_name` | "all-MiniLM-L6-v2" | SentenceTransformer model name |
| `embedding_model_kwargs` | Smart defaults | Model-specific configuration |
| `mid_term_similarity_threshold` | 0.6 | Session similarity threshold |
| `data_storage_path` | Required | Base path for ChromaDB storage |

The actual ChromaDB storage is created at `{data_storage_path}/chroma_storage/`.

Sources: [memoryos-chromadb/memoryos.py:33-78]()

## Hybrid Storage Architecture

Despite using ChromaDB for vector operations, the system maintains a hybrid approach:

### ChromaDB Storage
- Session and page embeddings for semantic search
- User and assistant knowledge embeddings
- Metadata for search filtering

### JSON Backup Storage  
- Complete session data with page connections
- Heap state and access frequency tracking
- User profiles and update timestamps
- Short-term memory buffer

This hybrid approach ensures data persistence and enables both semantic search and exact metadata retrieval.

Sources: [memoryos-chromadb/storage_provider.py:57-72](), [memoryos-chromadb/storage_provider.py:74-80]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [memoryos-mcp/requirements.txt](memoryos-mcp/requirements.txt)

</details>



The MCP Server provides a Multi-Client Protocol implementation of MemoryOS that enables integration with various AI agent clients through standardized tool interfaces. This deployment variant exposes MemoryOS functionality as MCP tools, allowing external applications like Claude Desktop, Cline, and Cursor to leverage persistent memory capabilities.

For direct Python integration, see [PyPI Package](#3.1). For vector database enhanced functionality, see [ChromaDB Enhanced](#3.2).

## Architecture Overview

The MCP Server acts as a bridge between external AI clients and the underlying MemoryOS core system. It exposes memory operations through three standardized tools while maintaining the full hierarchical memory architecture internally.

```mermaid
graph TB
    subgraph "External AI Clients"
        Claude["Claude Desktop"]
        Cline["Cline VS Code"]
        Cursor["Cursor Editor"]
    end
    
    subgraph "MCP Server Layer"
        MCPServer["server_new.py"]
        ConfigFile["config.json"]
        
        subgraph "MCP Tools"
            AddMemoryTool["add_memory"]
            RetrieveMemoryTool["retrieve_memory"]  
            GetUserProfileTool["get_user_profile"]
        end
    end
    
    subgraph "MemoryOS Core"
        MemoryOSCore["Memoryos Class"]
        STM["ShortTermMemory"]
        MTM["MidTermMemory"]
        LTM["LongTermMemory"]
    end
    
    Claude --> MCPServer
    Cline --> MCPServer
    Cursor --> MCPServer
    
    MCPServer --> ConfigFile
    MCPServer --> AddMemoryTool
    MCPServer --> RetrieveMemoryTool
    MCPServer --> GetUserProfileTool
    
    AddMemoryTool --> MemoryOSCore
    RetrieveMemoryTool --> MemoryOSCore
    GetUserProfileTool --> MemoryOSCore
    
    MemoryOSCore --> STM
    MemoryOSCore --> MTM
    MemoryOSCore --> LTM
```

Sources: [README.md:311-356](), [README.md:91-111]()

## Core MCP Tools

The MCP Server exposes three primary tools that encapsulate MemoryOS functionality for external clients.

### Tool Interface Architecture

```mermaid
graph LR
    subgraph "Client Request Flow"
        ClientQuery["Client Query"] --> MCPProtocol["MCP Protocol"]
        MCPProtocol --> ToolDispatcher["Tool Dispatcher"]
    end
    
    subgraph "Tool Implementations"
        ToolDispatcher --> AddMemory["add_memory(user_input, agent_response)"]
        ToolDispatcher --> RetrieveMemory["retrieve_memory(query)"]
        ToolDispatcher --> GetUserProfile["get_user_profile()"]
    end
    
    subgraph "MemoryOS Operations"
        AddMemory --> AddMemoryMethod["memoryos.add_memory()"]
        RetrieveMemory --> GetResponseMethod["memoryos.get_response()"]
        GetUserProfile --> GetProfileMethod["memoryos.get_user_profile()"]
    end
    
    subgraph "Memory Layers"
        AddMemoryMethod --> STMStorage["short_term.py"]
        GetResponseMethod --> Retriever["retriever.py"]
        GetProfileMethod --> LTMProfile["long_term.py"]
    end
```

Sources: [README.md:314-321]()

### add_memory Tool

The `add_memory` tool saves conversation content between users and AI assistants into the memory system, creating persistent dialogue history and contextual records.

**Parameters:**
- `user_input`: The user's message or query
- `agent_response`: The AI assistant's response

**Functionality:** 
- Stores QA pairs in short-term memory initially
- Triggers memory promotion logic when capacity thresholds are reached
- Maintains conversation continuity across sessions

### retrieve_memory Tool

The `retrieve_memory` tool queries the memory system to find relevant historical dialogues, user preferences, and knowledge information based on a search query.

**Parameters:**
- `query`: Search query to find relevant memory content

**Returns:**
- Relevant conversation history from all memory layers
- User preferences and contextual information
- Knowledge facts related to the query

### get_user_profile Tool

The `get_user_profile` tool retrieves the current user profile generated from analysis of historical dialogues.

**Returns:**
- User personality traits and characteristics
- Interest preferences and behavioral patterns
- Relevant knowledge background and context

Sources: [README.md:314-321]()

## Configuration and Deployment

### Configuration Structure

The MCP Server uses a JSON configuration file that specifies connection parameters, model settings, and memory capacity limits.

| Configuration Key | Description | Example Value |
|-------------------|-------------|---------------|
| `user_id` | Unique identifier for the user | `"user_123"` |
| `openai_api_key` | API key for LLM access | `"sk-..."` |
| `openai_base_url` | LLM service endpoint | `"https://api.openai.com/v1"` |
| `data_storage_path` | Directory for memory persistence | `"./memoryos_data"` |
| `assistant_id` | Unique identifier for the assistant | `"assistant_id"` |
| `llm_model` | Model name for LLM operations | `"gpt-4o-mini"` |
| `embedding_model_name` | Embedding model for vector operations | `"BAAI/bge-m3"` |

Sources: [README.md:331-342]()

### Server Startup Process

```mermaid
flowchart TD
    Start["Start MCP Server"] --> LoadConfig["Load config.json"]
    LoadConfig --> ValidateConfig["Validate Configuration"]
    ValidateConfig --> InitMemoryOS["Initialize MemoryOS Core"]
    InitMemoryOS --> RegisterTools["Register MCP Tools"]
    RegisterTools --> StartServer["Start MCP Protocol Server"]
    StartServer --> WaitConnections["Wait for Client Connections"]
    
    WaitConnections --> ClientConnect["Client Connection"]
    ClientConnect --> HandleRequests["Handle Tool Requests"]
    HandleRequests --> WaitConnections
```

**Server Command:**
```bash
python server_new.py --config config.json
```

Sources: [README.md:343-346]()

## Client Integration

### Supported Clients

The MCP Server supports integration with multiple AI agent clients through their respective configuration mechanisms.

| Client | Configuration Method | Configuration File | Open Source |
|--------|---------------------|-------------------|-------------|
| Claude Desktop | JSON configuration | `claude_desktop_config.json` | ❌ |
| Cline VS Code | VS Code settings | VS Code extension settings | ✅ |
| Cursor Editor | Settings panel | Built-in configuration | ❌ |

### Client Connection Flow

```mermaid
sequenceDiagram
    participant Client as "AI Client"
    participant MCP as "MCP Server"
    participant Memory as "MemoryOS Core"
    
    Client->>MCP: Connect via MCP Protocol
    MCP->>MCP: Load Configuration
    MCP->>Memory: Initialize MemoryOS Instance
    
    Client->>MCP: Request Tool List
    MCP->>Client: Return [add_memory, retrieve_memory, get_user_profile]
    
    Client->>MCP: Call add_memory(user_input, response)
    MCP->>Memory: memoryos.add_memory()
    Memory->>MCP: Success/Status
    MCP->>Client: Tool Result
    
    Client->>MCP: Call retrieve_memory(query)
    MCP->>Memory: memoryos.get_response()
    Memory->>MCP: Retrieved Context
    MCP->>Client: Memory Results
```

### Cline Integration Example

For Cline VS Code extension, the MCP server is configured through the extension's settings with a Python interpreter path pointing to the server environment.

**Configuration Requirements:**
- Python interpreter path must point to the virtual environment containing MemoryOS dependencies
- The `mcp.json` file must specify the correct server script path
- API keys and configuration must be properly set in `config.json`

Sources: [README.md:351-356](), [README.md:91-111]()

## Implementation Details

### Dependencies and Requirements

The MCP Server implementation requires specific dependencies for protocol handling, embedding operations, and LLM integration.

**Core Dependencies:**
- `mcp` - Multi-Client Protocol implementation
- `sentence-transformers>=2.7.0` - For embedding model support
- `FlagEmbedding>=1.2.9` - BGE-M3 model support
- `faiss-gpu>=1.7.0` - Vector similarity search
- `openai` - LLM API client
- `transformers>=4.51.0` - Model framework support

Sources: [memoryos-mcp/requirements.txt:1-23]()

### Testing and Validation

The MCP Server includes comprehensive testing capabilities to verify tool functionality and memory operations.

**Test Command:**
```bash
python test_comprehensive.py
```

This test suite validates:
- Tool registration and availability
- Memory addition and retrieval operations
- User profile generation and updates
- Cross-session memory persistence
- Error handling and edge cases

Sources: [README.md:347-350]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/docs.html](docs/docs.html)
- [docs/memoryos.png](docs/memoryos.png)

</details>



This document provides a comprehensive overview of MemoryOS's core architectural design, focusing on the hierarchical memory management system and central orchestration patterns. It covers the main `Memoryos` class, the three-tier memory hierarchy, and the processing modules that enable intelligent memory transitions and context retrieval.

For specific implementation details of individual memory components, see [Memory Components](#4). For utility functions and external integrations, see [Supporting Systems](#5).

## System Overview

MemoryOS implements a sophisticated memory operating system architecture inspired by traditional OS memory management principles. The system is orchestrated by a central `Memoryos` class that coordinates between three memory tiers and specialized processing modules.

### Core System Components

```mermaid
graph TB
    subgraph "External Interface"
        UserInput["User Input"]
        OpenAIAPI["OpenAI API<br/>gpt-4o-mini"]
    end
    
    subgraph "Central Orchestration"
        Memoryos["Memoryos Class<br/>memoryos.py"]
        OpenAIClient["OpenAIClient<br/>utils.py"]
    end
    
    subgraph "Processing Modules"
        Updater["Updater<br/>updater.py<br/>process_short_term_to_mid_term()"]
        Retriever["Retriever<br/>retriever.py<br/>retrieve_context()"]
    end
    
    subgraph "Memory Hierarchy"
        ShortTermMemory["ShortTermMemory<br/>short_term.py<br/>max_capacity=10"]
        MidTermMemory["MidTermMemory<br/>mid_term.py<br/>FAISS vector search"]
        UserLongTermMemory["LongTermMemory<br/>long_term.py<br/>User profile + knowledge"]
        AssistantLongTermMemory["LongTermMemory<br/>long_term.py<br/>Assistant knowledge"]
    end
    
    subgraph "Storage Layer"
        UserDataDir["./users/{user_id}/<br/>short_term.json<br/>mid_term.json<br/>long_term_user.json"]
        AssistantDataDir["./assistants/{assistant_id}/<br/>long_term_assistant.json"]
    end
    
    UserInput --> Memoryos
    Memoryos --> OpenAIClient
    OpenAIClient --> OpenAIAPI
    
    Memoryos --> Updater
    Memoryos --> Retriever
    Memoryos --> ShortTermMemory
    Memoryos --> MidTermMemory
    Memoryos --> UserLongTermMemory
    Memoryos --> AssistantLongTermMemory
    
    Updater --> ShortTermMemory
    Updater --> MidTermMemory
    Updater --> UserLongTermMemory
    
    Retriever --> MidTermMemory
    Retriever --> UserLongTermMemory
    Retriever --> AssistantLongTermMemory
    
    ShortTermMemory --> UserDataDir
    MidTermMemory --> UserDataDir
    UserLongTermMemory --> UserDataDir
    AssistantLongTermMemory --> AssistantDataDir
```

**Sources:** [README.md:30-62](), [memoryos/memoryos.py:16-78]()

## Hierarchical Memory Architecture

The system implements a three-tier memory hierarchy where data automatically promotes from short-term to mid-term to long-term storage based on capacity limits and heat-based scoring.

### Memory Tier Initialization and Coordination

```mermaid
graph TD
    subgraph "Memoryos.__init__()"
        MemoryosInit["Memoryos.__init__()<br/>Lines 17-78"]
        PathSetup["Path Setup<br/>user_data_dir<br/>assistant_data_dir"]
        DirectoryCreation["ensure_directory_exists()<br/>utils.py"]
    end
    
    subgraph "Memory Component Instantiation"
        STMInit["ShortTermMemory<br/>file_path=user_short_term_path<br/>max_capacity=short_term_capacity"]
        MTMInit["MidTermMemory<br/>file_path=user_mid_term_path<br/>client=self.client<br/>max_capacity=mid_term_capacity"]
        UserLTMInit["LongTermMemory (User)<br/>file_path=user_long_term_path<br/>knowledge_capacity=long_term_knowledge_capacity"]
        AssistantLTMInit["LongTermMemory (Assistant)<br/>file_path=assistant_long_term_path<br/>knowledge_capacity=long_term_knowledge_capacity"]
    end
    
    subgraph "Processing Module Setup"
        UpdaterInit["Updater<br/>short_term_memory<br/>mid_term_memory<br/>long_term_memory (user)<br/>client<br/>llm_model"]
        RetrieverInit["Retriever<br/>mid_term_memory<br/>long_term_memory (user)<br/>assistant_long_term_memory<br/>queue_capacity"]
    end
    
    MemoryosInit --> PathSetup
    PathSetup --> DirectoryCreation
    DirectoryCreation --> STMInit
    DirectoryCreation --> MTMInit
    DirectoryCreation --> UserLTMInit
    DirectoryCreation --> AssistantLTMInit
    
    STMInit --> UpdaterInit
    MTMInit --> UpdaterInit
    UserLTMInit --> UpdaterInit
    
    MTMInit --> RetrieverInit
    UserLTMInit --> RetrieverInit
    AssistantLTMInit --> RetrieverInit
```

**Sources:** [memoryos/memoryos.py:40-76]()

### Heat-Based Memory Promotion System

The system uses a sophisticated heat calculation mechanism to determine when mid-term memory segments should trigger profile and knowledge updates in long-term memory.

| Component | Trigger Condition | Action | Heat Reset |
|-----------|-------------------|--------|------------|
| Short-term to Mid-term | `is_full()` capacity reached | `process_short_term_to_mid_term()` | N/A |
| Mid-term to Long-term | `current_heat >= mid_term_heat_threshold` | `gpt_personality_analysis()` | `N_visit=0`, `L_interaction=0` |

**Sources:** [memoryos/memoryos.py:79-152]()

## Core Orchestration Patterns

The `Memoryos` class serves as the central orchestrator, implementing two primary workflows: memory addition and response generation.

### Memory Addition Workflow

```mermaid
flowchart TD
    AddMemory["add_memory()<br/>user_input, agent_response<br/>Lines 154-176"]
    
    CreateQAPair["Create QA Pair<br/>{user_input, agent_response, timestamp}"]
    
    STMAdd["short_term_memory.add_qa_pair()<br/>short_term.py"]
    
    CheckCapacity{"short_term_memory.is_full()"}
    
    ProcessToMidTerm["updater.process_short_term_to_mid_term()<br/>updater.py"]
    
    CheckHeatThreshold["_trigger_profile_and_knowledge_update_if_needed()<br/>Lines 79-152"]
    
    GetTopSegment["mid_term_memory.heap[0]<br/>(-heat, session_id)"]
    
    HeatCheck{"current_heat >= mid_term_heat_threshold"}
    
    PersonalityAnalysis["gpt_personality_analysis()<br/>utils.py"]
    
    UpdateProfile["user_long_term_memory.update_user_profile()<br/>gpt_update_profile()"]
    
    UpdateKnowledge["user_long_term_memory.add_user_knowledge()<br/>assistant_long_term_memory.add_assistant_knowledge()"]
    
    ResetHeat["session[N_visit] = 0<br/>session[L_interaction] = 0<br/>rebuild_heap()"]
    
    AddMemory --> CreateQAPair
    CreateQAPair --> STMAdd
    STMAdd --> CheckCapacity
    CheckCapacity -->|"True"| ProcessToMidTerm
    CheckCapacity -->|"False"| CheckHeatThreshold
    ProcessToMidTerm --> CheckHeatThreshold
    CheckHeatThreshold --> GetTopSegment
    GetTopSegment --> HeatCheck
    HeatCheck -->|"≥ threshold"| PersonalityAnalysis
    HeatCheck -->|"< threshold"| AddMemory
    PersonalityAnalysis --> UpdateProfile
    PersonalityAnalysis --> UpdateKnowledge
    UpdateProfile --> ResetHeat
    UpdateKnowledge --> ResetHeat
```

**Sources:** [memoryos/memoryos.py:154-176](), [memoryos/memoryos.py:79-152]()

### Response Generation Workflow

```mermaid
flowchart TD
    GetResponse["get_response()<br/>query, relationship_with_user<br/>Lines 178-274"]
    
    RetrieveContext["retriever.retrieve_context()<br/>user_query, user_id"]
    
    GetSTMHistory["short_term_memory.get_all()"]
    
    FormatContext["Format Context:<br/>- retrieved_pages<br/>- retrieved_user_knowledge<br/>- retrieved_assistant_knowledge<br/>- history_text<br/>- user_profile_text"]
    
    BuildPrompts["Build Prompts:<br/>GENERATE_SYSTEM_RESPONSE_SYSTEM_PROMPT<br/>GENERATE_SYSTEM_RESPONSE_USER_PROMPT<br/>prompts.py"]
    
    LLMCall["client.chat_completion()<br/>model=llm_model<br/>temperature=0.7<br/>max_tokens=1500"]
    
    AddToMemory["add_memory()<br/>query, response_content"]
    
    ReturnResponse["Return response_content"]
    
    GetResponse --> RetrieveContext
    RetrieveContext --> GetSTMHistory
    GetSTMHistory --> FormatContext
    FormatContext --> BuildPrompts
    BuildPrompts --> LLMCall
    LLMCall --> AddToMemory
    AddToMemory --> ReturnResponse
```

**Sources:** [memoryos/memoryos.py:178-274]()

## Processing Module Architecture

The system employs two specialized processing modules that handle different aspects of memory management and context retrieval.

### Updater and Retriever Integration

```mermaid
graph LR
    subgraph "Updater Module"
        UpdaterClass["Updater Class<br/>updater.py"]
        ProcessSTMToMTM["process_short_term_to_mid_term()"]
        GeneratePageStructures["Generate Page Structures<br/>+ Embeddings + Keywords"]
        ConversationContinuity["Check Conversation Continuity<br/>+ Meta-info Generation"]
        MultiTopicSummarization["Multi-topic Summarization<br/>via LLM"]
    end
    
    subgraph "Retriever Module"
        RetrieverClass["Retriever Class<br/>retriever.py"]
        RetrieveContext["retrieve_context()"]
        FAISSSearch["FAISS Vector Search<br/>mid_term_memory"]
        SimilarityMatching["Vector Similarity Matching<br/>long_term_memory"]
        ContextAggregation["Context Aggregation<br/>queue_capacity=7"]
    end
    
    subgraph "Memory Interfaces"
        STMInterface["ShortTermMemory<br/>get_all(), add_qa_pair()"]
        MTMInterface["MidTermMemory<br/>sessions, heap, FAISS index"]
        LTMInterface["LongTermMemory<br/>user_profile, knowledge"]
    end
    
    UpdaterClass --> ProcessSTMToMTM
    ProcessSTMToMTM --> GeneratePageStructures
    GeneratePageStructures --> ConversationContinuity
    ConversationContinuity --> MultiTopicSummarization
    
    RetrieverClass --> RetrieveContext
    RetrieveContext --> FAISSSearch
    RetrieveContext --> SimilarityMatching
    SimilarityMatching --> ContextAggregation
    
    UpdaterClass --> STMInterface
    UpdaterClass --> MTMInterface
    UpdaterClass --> LTMInterface
    
    RetrieverClass --> MTMInterface
    RetrieverClass --> LTMInterface
```

**Sources:** [memoryos/memoryos.py:64-75](), [README.md:44-47]()

## Data Flow and State Management

The system maintains state across multiple JSON files and implements automatic persistence with rebuild capabilities for performance-critical components.

### File System Organization

| Component | File Path Pattern | Content Structure |
|-----------|-------------------|-------------------|
| Short-term Memory | `./users/{user_id}/short_term.json` | Deque of QA pairs |
| Mid-term Memory | `./users/{user_id}/mid_term.json` | Sessions with heat scores + FAISS index |
| User Long-term Memory | `./users/{user_id}/long_term_user.json` | User profile + knowledge entries |
| Assistant Long-term Memory | `./assistants/{assistant_id}/long_term_assistant.json` | Assistant knowledge base |

**Sources:** [memoryos/memoryos.py:40-54]()

### Heat Calculation and Heap Management

The mid-term memory uses a priority heap to efficiently track the hottest segments for promotion:

```mermaid
graph TD
    subgraph "Heat Computation"
        ComputeHeat["compute_segment_heat()<br/>mid_term.py"]
        NVisit["N_visit: Visit frequency"]
        LInteraction["L_interaction: Total interaction length"]
        RRecency["R_recency: Time decay factor"]
        HeatFormula["H_segment = N_visit + L_interaction + R_recency"]
    end
    
    subgraph "Heap Management"
        HeapStructure["heap: [(-H_segment, session_id)]<br/>Min-heap with negative heat"]
        RebuildHeap["rebuild_heap()<br/>Called after heat resets"]
        HeapPeek["heap[0] for hottest segment"]
    end
    
    ComputeHeat --> NVisit
    ComputeHeat --> LInteraction
    ComputeHeat --> RRecency
    NVisit --> HeatFormula
    LInteraction --> HeatFormula
    RRecency --> HeatFormula
    
    HeatFormula --> HeapStructure
    HeapStructure --> RebuildHeap
    HeapStructure --> HeapPeek
```

**Sources:** [memoryos/memoryos.py:87-146](), [memoryos/mid_term.py]()

The core architecture demonstrates a sophisticated approach to building persistent, context-aware AI agents through hierarchical memory management, heat-based intelligence, and modular processing components that work together to create a comprehensive memory operating system.

---

# Page: Memory Hierarchy

# Memory Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/docs.html](docs/docs.html)
- [docs/memoryos.png](docs/memoryos.png)

</details>



This document explains MemoryOS's three-tier hierarchical memory system and how data flows between Short-Term, Mid-Term, and Long-Term memory layers. It covers the promotion mechanisms, capacity management, and implementation details across different deployment variants.

For information about the individual memory components' internal implementations, see [Memory Components](#5). For details about the processing modules that orchestrate memory operations, see [Processing Modules](#4.2).

## Overview

MemoryOS implements a hierarchical memory architecture inspired by operating system memory management principles. The system consists of three distinct memory tiers, each optimized for different temporal patterns and storage requirements:

```mermaid
flowchart TD
    subgraph "Memory Hierarchy"
        STM["short_term.py<br/>ShortTermMemory<br/>Capacity: ~10 QA pairs<br/>Storage: Recent interactions"]
        MTM["mid_term.py<br/>MidTermMemory<br/>Capacity: ~2000 sessions<br/>Storage: Heat-scored segments"]
        LTM["long_term.py<br/>LongTermMemory<br/>Capacity: ~100 entries<br/>Storage: User profile & knowledge"]
    end
    
    subgraph "Promotion Triggers"
        CapacityCheck["Capacity threshold reached"]
        HeatCheck["Heat threshold exceeded"]
        AnalysisTrigger["LLM analysis triggered"]
    end
    
    STM -->|"Capacity full"| CapacityCheck
    CapacityCheck --> MTM
    MTM -->|"Heat > threshold"| HeatCheck
    HeatCheck --> AnalysisTrigger
    AnalysisTrigger --> LTM
    
    STM -.->|"Direct retrieval"| Retrieval["retriever.py"]
    MTM -.->|"Session retrieval"| Retrieval
    LTM -.->|"Profile retrieval"| Retrieval
```

Sources: [README.md:186-203](), [README.md:265-283]()

## Memory Tier Characteristics

Each memory tier serves distinct functions with specific capacity constraints and promotion mechanisms:

| Memory Tier | File | Default Capacity | Data Structure | Promotion Trigger |
|-------------|------|------------------|----------------|-------------------|
| Short-Term | `short_term.py` | 10 QA pairs | Queue (FIFO) | Capacity reached |
| Mid-Term | `mid_term.py` | 2000 sessions | Heat-scored segments | Heat threshold |
| Long-Term | `long_term.py` | 100 knowledge entries | User profile + facts | Analysis completion |

Sources: [docs/docs.html:572-630]()

## Data Flow and Promotion Pipeline

The memory hierarchy implements a sophisticated promotion pipeline managed by the `updater.py` module:

```mermaid
flowchart LR
    subgraph "Input Processing"
        UserInput["User Input"]
        AgentResponse["Agent Response"]
        QAPair["QA Pair Formation"]
    end
    
    subgraph "Short-Term Processing"
        STMStorage["short_term.py<br/>add_memory()"]
        STMCapCheck{"Capacity >= short_term_capacity?"}
        STMQueue["FIFO Queue Storage"]
    end
    
    subgraph "Mid-Term Processing"
        UpdaterModule["updater.py<br/>update_memory()"]
        SessionConsolidation["Session Consolidation"]
        HeatCalculation["Heat Calculation<br/>N_visit + L_interaction + R_recency"]
        MTMStorage["mid_term.py<br/>session storage"]
        HeatCheck{"Heat > mid_term_heat_threshold?"}
    end
    
    subgraph "Long-Term Processing" 
        ParallelAnalysis["Parallel LLM Analysis"]
        ProfileExtraction["User Profile Update"]
        KnowledgeExtraction["Knowledge Base Update"]
        LTMStorage["long_term.py<br/>profile + knowledge"]
    end
    
    UserInput --> QAPair
    AgentResponse --> QAPair
    QAPair --> STMStorage
    STMStorage --> STMQueue
    STMQueue --> STMCapCheck
    STMCapCheck -->|"Yes"| UpdaterModule
    UpdaterModule --> SessionConsolidation
    SessionConsolidation --> MTMStorage
    MTMStorage --> HeatCalculation
    HeatCalculation --> HeatCheck
    HeatCheck -->|"Yes"| ParallelAnalysis
    ParallelAnalysis --> ProfileExtraction
    ParallelAnalysis --> KnowledgeExtraction
    ProfileExtraction --> LTMStorage
    KnowledgeExtraction --> LTMStorage
```

Sources: [README.md:196-202](), [README.md:210-219]()

## Heat-Based Promotion Mechanism

Mid-Term Memory uses a heat scoring system to determine promotion eligibility to Long-Term Memory:

```mermaid
flowchart TD
    subgraph "Heat Calculation Components"
        Nvisit["N_visit<br/>Visit frequency score"]
        Linteraction["L_interaction<br/>Interaction length score"] 
        Rrecency["R_recency<br/>Recency score"]
    end
    
    subgraph "Heat Processing"
        HeatFormula["Heat = N_visit + L_interaction + R_recency"]
        ThresholdCheck{"Heat > mid_term_heat_threshold<br/>(default: 5.0)?"}
        LLMAnalysis["prompts.py<br/>Profile & Knowledge Analysis"]
    end
    
    subgraph "Promotion Results"
        UserProfile["User Profile Update"]
        KnowledgeBase["Knowledge Base Entry"]
        SessionRetention["Session retained in MTM"]
    end
    
    Nvisit --> HeatFormula
    Linteraction --> HeatFormula
    Rrecency --> HeatFormula
    HeatFormula --> ThresholdCheck
    ThresholdCheck -->|"Yes"| LLMAnalysis
    ThresholdCheck -->|"No"| SessionRetention
    LLMAnalysis --> UserProfile
    LLMAnalysis --> KnowledgeBase
```

Sources: [README.md:212-218](), [docs/docs.html:600-610]()

## Implementation Across Deployment Variants

The memory hierarchy is implemented consistently across all three deployment variants with variant-specific optimizations:

### PyPI Implementation
```mermaid
graph TB
    subgraph "memoryos-pypi/"
        PypiMemoryOS["memoryos.py<br/>Memoryos class"]
        PypiSTM["short_term.py<br/>JSON storage"]
        PypiMTM["mid_term.py<br/>JSON storage"]
        PypiLTM["long_term.py<br/>JSON storage"]
        PypiUpdater["updater.py<br/>Sequential processing"]
    end
    
    PypiMemoryOS --> PypiSTM
    PypiMemoryOS --> PypiMTM  
    PypiMemoryOS --> PypiLTM
    PypiMemoryOS --> PypiUpdater
```

### ChromaDB Implementation
```mermaid
graph TB
    subgraph "memoryos-chromadb/"
        ChromaMemoryOS["memoryos.py<br/>Memoryos class"]
        ChromaStorage["chroma_storage_provider.py<br/>Vector storage"]
        ChromaSTM["short_term.py<br/>ChromaDB integration"]
        ChromaMTM["mid_term.py<br/>Vector similarity"]
        ChromaLTM["long_term.py<br/>Vector storage"]
    end
    
    ChromaMemoryOS --> ChromaStorage
    ChromaStorage --> ChromaSTM
    ChromaStorage --> ChromaMTM
    ChromaStorage --> ChromaLTM
```

### MCP Implementation  
```mermaid
graph TB
    subgraph "memoryos-mcp/"
        MCPServer["server_new.py<br/>MCP Server"]
        MCPMemoryOS["Underlying MemoryOS instance"]
        MCPTools["add_memory<br/>retrieve_memory<br/>get_user_profile"]
    end
    
    MCPServer --> MCPTools
    MCPTools --> MCPMemoryOS
```

Sources: [README.md:189-203](), [README.md:357-381](), [README.md:324-356]()

## Capacity Management and Eviction

Each memory tier implements specific capacity management strategies:

| Tier | Capacity Parameter | Eviction Strategy | Implementation |
|------|-------------------|-------------------|----------------|
| Short-Term | `short_term_capacity` (default: 10) | FIFO - oldest entries removed | Queue-based in `short_term.py` |
| Mid-Term | `mid_term_capacity` (default: 2000) | LFU - least frequently used | Heat-based scoring in `mid_term.py` |
| Long-Term | `long_term_knowledge_capacity` (default: 100) | LRU - least recently used | Profile-based in `long_term.py` |

```mermaid
flowchart TD
    subgraph "Eviction Triggers"
        STMFull["STM at capacity<br/>FIFO eviction"]
        MTMFull["MTM at capacity<br/>LFU eviction"] 
        LTMFull["LTM at capacity<br/>LRU eviction"]
    end
    
    subgraph "Eviction Actions"
        STMEvict["Remove oldest QA pair"]
        MTMEvict["Remove lowest heat session"]
        LTMEvict["Remove least accessed knowledge"]
        Promote["Promote to higher tier"]
    end
    
    STMFull --> STMEvict
    STMFull --> Promote
    MTMFull --> MTMEvict  
    LTMFull --> LTMEvict
```

Sources: [docs/docs.html:572-597]()

## Memory Lifecycle

The complete memory lifecycle demonstrates how information evolves from ephemeral interactions to persistent knowledge:

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent
    participant STM as short_term.py
    participant UPD as updater.py
    participant MTM as mid_term.py
    participant LTM as long_term.py
    participant RET as retriever.py
    
    U->>A: User query
    A->>STM: add_memory(user_input, agent_response)
    STM->>STM: Store QA pair in FIFO queue
    
    Note over STM: Capacity reached
    STM->>UPD: Trigger update_memory()
    UPD->>MTM: Consolidate sessions
    MTM->>MTM: Calculate heat scores
    
    Note over MTM: Heat threshold exceeded  
    MTM->>UPD: Trigger LLM analysis
    UPD->>LTM: Update user profile
    UPD->>LTM: Add knowledge entries
    
    U->>A: New query
    A->>RET: Retrieve context
    RET->>STM: Get recent interactions
    RET->>MTM: Get relevant sessions
    RET->>LTM: Get user profile
    RET->>A: Return comprehensive context
    A->>U: Personalized response
```

Sources: [README.md:210-219](), [README.md:646-652]()

---

# Page: Processing Modules

# Processing Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [memoryos-chromadb/retriever.py](memoryos-chromadb/retriever.py)
- [memoryos-chromadb/updater.py](memoryos-chromadb/updater.py)

</details>



The Processing Modules implement the four core operational components that orchestrate all memory management activities within MemoryOS. Drawing inspiration from operating system design principles, these modules provide Storage, Updating, Retrieval, and Generation capabilities that enable the hierarchical memory architecture to function efficiently.

This section details the implementation of the four processing modules and their role in the overall MemoryOS ecosystem.

## Four Core Processing Modules

MemoryOS implements four core processing modules that handle all memory operations:

```mermaid
graph TB
    subgraph "Processing Modules Architecture"
        StorageModule["Storage Module<br/>Data Persistence & I/O"]
        UpdatingModule["Updating Module<br/>Memory Promotion & Analysis"]
        RetrievalModule["Retrieval Module<br/>Context Aggregation"]
        GenerationModule["Generation Module<br/>LLM Response Generation"]
    end
    
    subgraph "Implementation Classes"
        StorageProviders["storage_provider.py<br/>ChromaStorageProvider<br/>JSON file backends"]
        UpdaterClass["updater.py<br/>Updater class<br/>process_short_term_to_mid_term()"]
        RetrieverClass["retriever.py<br/>Retriever class<br/>retrieve_context()"]
        OpenAIClient["utils.py<br/>OpenAIClient class<br/>generate_response()"]
    end
    
    subgraph "Memory Hierarchy Integration"
        STM["short_term.py<br/>ShortTermMemory"]
        MTM["mid_term.py<br/>MidTermMemory"]
        LTM["long_term.py<br/>LongTermMemory"]
    end
    
    StorageModule --- StorageProviders
    UpdatingModule --- UpdaterClass
    RetrievalModule --- RetrieverClass
    GenerationModule --- OpenAIClient
    
    UpdaterClass --> STM
    UpdaterClass --> MTM
    UpdaterClass --> LTM
    
    RetrieverClass --> MTM
    RetrieverClass --> LTM
    
    StorageProviders --> STM
    StorageProviders --> MTM
    StorageProviders --> LTM
```

**Sources:** [README.md:25](), [memoryos-chromadb/updater.py:22-36](), [memoryos-chromadb/retriever.py:18-32]()

## Module Responsibilities

| Module | Primary Functions | Implementation | Key Methods |
|--------|-------------------|----------------|-------------|
| **Storage** | Data persistence, vector operations | Storage providers, memory classes | `save()`, `load()`, vector database ops |
| **Updating** | Memory promotion, continuity analysis | `Updater` class | `process_short_term_to_mid_term()` |
| **Retrieval** | Context aggregation, similarity search | `Retriever` class | `retrieve_context()` |
| **Generation** | LLM responses, analysis tasks | `OpenAIClient` integration | `generate_response()`, analysis methods |

**Sources:** [README.md:25](), [memoryos-chromadb/updater.py:107-205](), [memoryos-chromadb/retriever.py:102-141]()

## Storage Module

The Storage Module handles data persistence across different backends and implements vector database operations for efficient similarity search.

### Storage Architecture

```mermaid
graph TB
    subgraph "Storage Module Implementation"
        AbstractStorage["Storage Interface<br/>Abstract persistence layer"]
        ChromaProvider["ChromaStorageProvider<br/>Vector database backend"]
        JSONStorage["JSON File Storage<br/>Simple file-based backend"]
    end
    
    subgraph "Memory Class Integration"
        STMSave["ShortTermMemory.save()<br/>QA pairs persistence"]
        MTMSave["MidTermMemory.save()<br/>Sessions & pages storage"]
        LTMSave["LongTermMemory.save()<br/>Profiles & knowledge"]
    end
    
    subgraph "Vector Operations"
        VectorStore["Vector Database<br/>ChromaDB collections"]
        Embeddings["Embedding Generation<br/>get_embedding()"]
        SimilaritySearch["Similarity Search<br/>vector_search()"]
    end
    
    ChromaProvider --> VectorStore
    ChromaProvider --> Embeddings
    ChromaProvider --> SimilaritySearch
    
    STMSave --> ChromaProvider
    STMSave --> JSONStorage
    MTMSave --> ChromaProvider
    MTMSave --> JSONStorage
    LTMSave --> ChromaProvider
    LTMSave --> JSONStorage
```

**Sources:** [memoryos-chromadb/storage_provider.py](), [memoryos-chromadb/short_term.py](), [memoryos-chromadb/mid_term.py](), [memoryos-chromadb/long_term.py]()

## Updating Module

The `Updater` class manages memory transitions with parallel processing for enhanced performance and implements intelligent promotion algorithms.

### Parallel Processing Architecture

```mermaid
graph TD
    subgraph "Updater Class Methods"
        ProcessSTM["process_short_term_to_mid_term()"]
        UpdateLTM["update_long_term_from_analysis()"]
        ProcessEmbedding["_process_page_embedding_and_keywords()"]
        UpdateLinked["_update_linked_pages_meta_info()"]
    end
    
    subgraph "Parallel Processing Pipeline"
        ThreadPool["ThreadPoolExecutor<br/>max_workers=2"]
        EmbeddingTask["get_embedding()<br/>Vector computation"]
        KeywordsTask["extract_keywords_from_multi_summary()<br/>LLM analysis"]
    end
    
    subgraph "Memory Promotion Flow"
        EvictQAs["short_term_memory.pop_oldest()"]
        CreatePages["generate_id('page')<br/>Page structure creation"]
        ContinuityCheck["check_conversation_continuity()"]
        MetaGeneration["generate_page_meta_info()"]
        MultiSummary["gpt_generate_multi_summary()"]
        SessionInsertion["mid_term_memory.insert_pages_into_session()"]
    end
    
    ProcessSTM --> EvictQAs
    EvictQAs --> CreatePages
    CreatePages --> ContinuityCheck
    ContinuityCheck --> MetaGeneration
    MetaGeneration --> MultiSummary
    MultiSummary --> SessionInsertion
    
    ProcessEmbedding --> ThreadPool
    ThreadPool --> EmbeddingTask
    ThreadPool --> KeywordsTask
    
    ProcessEmbedding --> CreatePages
```

**Sources:** [memoryos-chromadb/updater.py:38-78](), [memoryos-chromadb/updater.py:107-205]()

### Memory Transition Algorithm

The `process_short_term_to_mid_term()` method implements a parallel processing algorithm for efficient memory promotion:

| Phase | Operation | Parallel Tasks | Key Functions |
|-------|-----------|---------------|---------------|
| **Eviction** | Extract QA pairs from STM | N/A | `short_term_memory.pop_oldest()` |
| **Page Creation** | Generate page structures | N/A | `generate_id("page")`, `get_timestamp()` |
| **Continuity Analysis** | Link conversation segments | N/A | `check_conversation_continuity()` |
| **Embedding Generation** | Compute vectors and keywords | Embedding + Keywords | `get_embedding()`, `extract_keywords_from_multi_summary()` |
| **Meta-info Generation** | Extract contextual metadata | N/A | `generate_page_meta_info()` |
| **Topic Clustering** | Group pages by themes | N/A | `gpt_generate_multi_summary()` |
| **Session Insertion** | Store with similarity clustering | N/A | `insert_pages_into_session()` |

**Sources:** [memoryos-chromadb/updater.py:107-205](), [memoryos-chromadb/updater.py:38-78]()

### Parallel Embedding and Keywords Processing

```mermaid
graph LR
    subgraph "Page Processing"
        PageData["page_data<br/>{user_input, agent_response}"]
        CheckExisting{"Has embedding<br/>and keywords?"}
        FullText["full_text concatenation"]
    end
    
    subgraph "ThreadPoolExecutor"
        TaskScheduler["max_workers=2"]
        EmbeddingFuture["get_embedding(full_text)<br/>Vector computation"]
        KeywordsFuture["extract_keywords_from_multi_summary()<br/>LLM analysis"]
    end
    
    subgraph "Result Integration"
        NormalizeVector["normalize_vector()"]
        UpdatePageData["page_data update<br/>page_embedding, page_keywords"]
    end
    
    PageData --> CheckExisting
    CheckExisting -->|No| FullText
    FullText --> TaskScheduler
    TaskScheduler --> EmbeddingFuture
    TaskScheduler --> KeywordsFuture
    EmbeddingFuture --> NormalizeVector
    KeywordsFuture --> UpdatePageData
    NormalizeVector --> UpdatePageData
```

**Sources:** [memoryos-chromadb/updater.py:38-78]()

### Long-term Memory Integration

The `update_long_term_from_analysis()` method processes personality analysis results with data validation:

```mermaid
flowchart TD
    Input["profile_analysis_result<br/>{profile, private, assistant_knowledge}"]
    
    CheckProfile{"Profile != 'none'<br/>and present?"}
    CheckPrivate{"Private knowledge != 'none'<br/>and present?"}
    CheckAssistant{"Assistant knowledge != 'none'<br/>and present?"}
    
    UpdateProfile["long_term_memory.update_user_profile()<br/>user_id, new_profile_text, merge=False"]
    ParsePrivate["Split by newlines<br/>Filter 'none' entries"]
    ParseAssistant["Split by newlines<br/>Filter 'none' entries"]
    AddUserKnowledge["long_term_memory.add_user_knowledge()<br/>Individual knowledge lines"]
    AddAssistantKnowledge["long_term_memory.add_assistant_knowledge()<br/>Individual knowledge lines"]
    
    Input --> CheckProfile
    Input --> CheckPrivate  
    Input --> CheckAssistant
    
    CheckProfile -->|Yes| UpdateProfile
    CheckPrivate -->|Yes| ParsePrivate
    CheckAssistant -->|Yes| ParseAssistant
    
    ParsePrivate --> AddUserKnowledge
    ParseAssistant --> AddAssistantKnowledge
```

**Sources:** [memoryos-chromadb/updater.py:206-231]()

## Retrieval Module  

The `Retriever` class implements parallel context aggregation from multiple memory sources with advanced similarity filtering and heap-based ranking.

### Parallel Retrieval Architecture

```mermaid
graph TB
    subgraph "Retriever Class Methods"
        RetrieveContext["retrieve_context()<br/>Main orchestration"]
        RetrieveMidTerm["_retrieve_mid_term_context()<br/>Parallel task 1"]
        RetrieveUserKnowledge["_retrieve_user_knowledge()<br/>Parallel task 2"]  
        RetrieveAssistantKnowledge["_retrieve_assistant_knowledge()<br/>Parallel task 3"]
    end
    
    subgraph "ThreadPoolExecutor Processing"
        TaskScheduler["max_workers=3<br/>Parallel execution"]
        MidTermFuture["mid_term_memory.search_sessions()"]
        UserKnowledgeFuture["user_long_term_memory.search_knowledge()"]
        AssistantKnowledgeFuture["assistant_long_term_memory.search_knowledge()"]
    end
    
    subgraph "Result Aggregation"
        HeapRanking["heapq min-heap<br/>Page ranking by score"]
        ThresholdFiltering["Similarity threshold filtering<br/>knowledge_threshold=0.01"]
        ContextAssembly["Context dictionary assembly<br/>retrieved_at timestamp"]
    end
    
    RetrieveContext --> TaskScheduler
    TaskScheduler --> RetrieveMidTerm
    TaskScheduler --> RetrieveUserKnowledge
    TaskScheduler --> RetrieveAssistantKnowledge
    
    RetrieveMidTerm --> MidTermFuture
    RetrieveUserKnowledge --> UserKnowledgeFuture
    RetrieveAssistantKnowledge --> AssistantKnowledgeFuture
    
    MidTermFuture --> HeapRanking
    UserKnowledgeFuture --> ThresholdFiltering
    AssistantKnowledgeFuture --> ThresholdFiltering
    
    HeapRanking --> ContextAssembly
    ThresholdFiltering --> ContextAssembly
```

**Sources:** [memoryos-chromadb/retriever.py:34-141](), [memoryos-chromadb/retriever.py:112-133]()

### Page Ranking Algorithm

The retriever uses a min-heap with counter for tie-breaking to efficiently select top pages across sessions:

```mermaid
graph LR
    subgraph "Session Results Processing"
        SessionMatches["matched_sessions[]<br/>from search_sessions()"]
        PageExtraction["page_data extraction<br/>from matched_pages[]"]
        ScoreCalculation["relevance_score calculation<br/>combined_score = page_score"]
    end
    
    subgraph "Heap-based Selection"
        MinHeap["heapq.heappush()<br/>(combined_score, page_counter, page_data)"]
        CapacityCheck{"len(top_pages_heap) <<br/>retrieval_queue_capacity?"}
        ScoreComparison{"combined_score ><br/>top_pages_heap[0][0]?"}
        HeapReplacement["heapq.heappop()<br/>heapq.heappush()"]
    end
    
    subgraph "Final Output"
        SortReverse["sorted(heap, reverse=True)<br/>Highest scores first"]
        ExtractPages["[item[2] for item in sorted_heap]<br/>Page data extraction"]
    end
    
    SessionMatches --> PageExtraction
    PageExtraction --> ScoreCalculation
    ScoreCalculation --> CapacityCheck
    CapacityCheck -->|Yes| MinHeap
    CapacityCheck -->|No| ScoreComparison
    ScoreComparison -->|Yes| HeapReplacement
    MinHeap --> SortReverse
    HeapReplacement --> SortReverse
    SortReverse --> ExtractPages
```

**Sources:** [memoryos-chromadb/retriever.py:44-68]()

## Generation Module

The Generation Module handles LLM interactions for response generation and analysis tasks through the `OpenAIClient` integration.

### Generation Architecture

```mermaid
graph TB
    subgraph "Generation Module Components"
        OpenAIClient["OpenAIClient class<br/>LLM interface abstraction"]
        ResponseGeneration["generate_response()<br/>Main response generation"]
        AnalysisTasks["Analysis operations<br/>Personality, continuity, etc."]
    end
    
    subgraph "LLM Provider Integration"
        OpenAI["OpenAI GPT models<br/>gpt-4o-mini default"]
        Anthropic["Anthropic Claude<br/>API compatible"]
        Deepseek["Deepseek-R1<br/>Chinese models"]
        LocalModels["Local deployment<br/>vLLM, Ollama"]
    end
    
    subgraph "Context Assembly"
        RetrievedContext["Retriever context aggregation<br/>Pages + knowledge + profile"]
        PromptTemplates["Structured prompt templates<br/>prompts.py"]
        ContextFormatting["Context formatting<br/>for LLM consumption"]
    end
    
    ResponseGeneration --> OpenAIClient
    AnalysisTasks --> OpenAIClient
    
    OpenAIClient --> OpenAI
    OpenAIClient --> Anthropic  
    OpenAIClient --> Deepseek
    OpenAIClient --> LocalModels
    
    RetrievedContext --> ContextFormatting
    PromptTemplates --> ContextFormatting
    ContextFormatting --> ResponseGeneration
```

**Sources:** [README.md:113-154](), [memoryos-chromadb/utils.py](), [memoryos-chromadb/prompts.py]()

### Context Aggregation Output Structure

The `retrieve_context()` method returns structured data for generation processing:

```json
{
  "retrieved_pages": "List of mid-term memory page objects with relevance_score",
  "retrieved_user_knowledge": "List of user knowledge entries with similarity scores", 
  "retrieved_assistant_knowledge": "List of assistant knowledge entries with similarity scores",
  "retrieved_at": "get_timestamp() retrieval timestamp"
}
```

**Sources:** [memoryos-chromadb/retriever.py:136-141]()

## Integration and Workflow

### Processing Module Interaction with Parallel Operations

```mermaid
sequenceDiagram
    participant STM as ShortTermMemory
    participant Updater as Updater
    participant ThreadPool1 as ThreadPoolExecutor(2)
    participant MTM as MidTermMemory
    participant LTM as LongTermMemory
    participant Retriever as Retriever
    participant ThreadPool2 as ThreadPoolExecutor(3)
    participant OpenAI as OpenAIClient
    
    Note over STM: Capacity reached (short_term_capacity)
    STM->>Updater: process_short_term_to_mid_term()
    Updater->>STM: pop_oldest() batch processing
    
    Note over ThreadPool1: Parallel embedding & keywords
    Updater->>ThreadPool1: _process_page_embedding_and_keywords()
    ThreadPool1->>OpenAI: get_embedding() + extract_keywords_from_multi_summary()
    ThreadPool1-->>Updater: page_embedding + page_keywords
    
    Updater->>OpenAI: check_conversation_continuity()
    Updater->>OpenAI: generate_page_meta_info()
    Updater->>OpenAI: gpt_generate_multi_summary()
    Updater->>MTM: insert_pages_into_session()
    
    Note over MTM: Heat threshold (mid_term_heat_threshold)
    MTM->>OpenAI: Personality analysis
    OpenAI->>Updater: update_long_term_from_analysis()
    Updater->>LTM: update_user_profile() + add_user_knowledge()
    
    Note over ThreadPool2: Parallel context retrieval
    Retriever->>ThreadPool2: retrieve_context()
    ThreadPool2->>MTM: _retrieve_mid_term_context()
    ThreadPool2->>LTM: _retrieve_user_knowledge()
    ThreadPool2->>LTM: _retrieve_assistant_knowledge()
    ThreadPool2-->>Retriever: Aggregated context
    Retriever-->>OpenAI: Context for generation
```

**Sources:** [memoryos-chromadb/updater.py:107-205](), [memoryos-chromadb/updater.py:38-78](), [memoryos-chromadb/retriever.py:112-133]()

### Configuration Parameters

| Module | Parameter | Default | Purpose |
|--------|-----------|---------|---------|
| `Updater` | `topic_similarity_threshold` | 0.6 | Session clustering threshold |
| `Updater` | `llm_model` | "gpt-4o-mini" | Model for analysis operations |
| `Retriever` | `queue_capacity` | 7 | Max pages in retrieval result |
| `Retriever` | `segment_similarity_threshold` | 0.1 | Mid-term segment filtering |
| `Retriever` | `page_similarity_threshold` | 0.1 | Mid-term page filtering |
| `Retriever` | `knowledge_threshold` | 0.01 | Long-term knowledge filtering |

**Sources:** [memoryos/updater.py:16-17](), [memoryos/retriever.py:15](), [memoryos/retriever.py:27-31]()

---

# Page: Memory Components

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

# Page: Short-Term Memory

# Short-Term Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [memoryos-chromadb/short_term.py](memoryos-chromadb/short_term.py)
- [memoryos-pypi/memoryos.py](memoryos-pypi/memoryos.py)

</details>



Short-Term Memory serves as the immediate buffer layer in MemoryOS's hierarchical memory architecture. It temporarily stores recent user-agent interaction pairs (QA pairs) before they are processed and promoted to Mid-Term Memory. This component acts as the entry point for all conversational data entering the memory system and implements capacity-based eviction to maintain optimal performance.

For information about the broader memory hierarchy, see [Memory Hierarchy](#4.1). For details about how short-term data is processed and promoted, see [Mid-Term Memory](#5.2).

## Architecture Overview

Short-Term Memory implements a First-In-First-Out (FIFO) buffer with configurable capacity limits. The system automatically triggers promotion to Mid-Term Memory when capacity is reached, ensuring continuous operation without data loss.

### Core Design Principles

| Principle | Implementation | Purpose |
|-----------|---------------|---------|
| **FIFO Buffer** | `collections.deque` with `maxlen` | Maintains chronological order of interactions |
| **Capacity Management** | Configurable max_capacity (default 7-10) | Prevents unbounded memory growth |
| **Automatic Promotion** | Integration with `Updater` module | Ensures data flows to mid-term storage |
| **QA Pair Structure** | Standardized dict format | Consistent data representation across variants |

**Short-Term Memory Data Flow**
```mermaid
flowchart TD
    UserInput["User Input"] --> AddMemory["add_memory()"]
    AgentResponse["Agent Response"] --> AddMemory
    AddMemory --> QAPair["QA Pair Creation"]
    QAPair --> STMBuffer["ShortTermMemory.add_qa_pair()"]
    STMBuffer --> CapacityCheck{"is_full()"}
    CapacityCheck -->|"No"| Store["Store in deque"]
    CapacityCheck -->|"Yes"| Updater["Updater.process_short_term_to_mid_term()"]
    Updater --> PopOldest["pop_oldest()"]
    PopOldest --> MidTerm["Mid-Term Memory"]
    Store --> STMBuffer
```

Sources: [README.md:186-203](), [memoryos-chromadb/short_term.py:9-51](), [memoryos-pypi/memoryos.py:222-244]()

## Implementation Variants

Short-Term Memory is implemented consistently across all three MemoryOS deployment variants with minor differences in storage backend integration.

### PyPI Implementation

The core PyPI implementation stores short-term memory as JSON files with in-memory `deque` management.

**Key Components:**
- **File Path**: `{user_data_dir}/short_term.json`
- **Capacity**: Configurable via `short_term_capacity` parameter (default 10)
- **Storage**: Direct JSON serialization

### ChromaDB Implementation

The ChromaDB variant extends the basic implementation with a storage provider pattern for enhanced persistence management.

**ChromaDB Short-Term Memory Class Structure**
```mermaid
classDiagram
    class ShortTermMemory {
        +deque memory
        +ChromaStorageProvider storage
        +int max_capacity
        +add_qa_pair(qa_pair: dict)
        +get_all() list
        +is_full() bool
        +pop_oldest() Optional[dict]
        +load()
    }
    class ChromaStorageProvider {
        +add_short_term_memory(qa_pair)
        +get_short_term_memory(max_capacity)
        +is_short_term_full(max_capacity)
        +pop_oldest_short_term()
    }
    ShortTermMemory --> ChromaStorageProvider : "uses"
```

Sources: [memoryos-chromadb/short_term.py:1-51]()

### MCP Implementation

The MCP server variant leverages the underlying PyPI implementation through the core MemoryOS orchestrator, with tool-based interfaces for memory operations.

## QA Pair Data Structure

All short-term memory implementations use a standardized QA pair format:

```python
{
    "user_input": str,      # User's message or query
    "agent_response": str,  # Assistant's response
    "timestamp": str        # ISO format timestamp
}
```

**QA Pair Creation Flow**
```mermaid
sequenceDiagram
    participant User
    participant Memoryos
    participant STM as "ShortTermMemory"
    participant Utils
    
    User->>Memoryos: "add_memory(user_input, agent_response)"
    Memoryos->>Utils: "get_timestamp()"
    Utils-->>Memoryos: "timestamp"
    Memoryos->>Memoryos: "Create QA pair dict"
    Memoryos->>STM: "add_qa_pair(qa_pair)"
    STM->>STM: "memory.append(qa_pair)"
    STM-->>Memoryos: "Success"
```

Sources: [memoryos-pypi/memoryos.py:222-237](), [memoryos-chromadb/short_term.py:16-21]()

## Core Operations

### Adding QA Pairs

The `add_qa_pair` method handles insertion of new interactions into the short-term buffer:

```python
def add_qa_pair(self, qa_pair: dict):
    self.memory.append(qa_pair)  # FIFO insertion
```

### Capacity Management

Short-term memory implements automatic capacity checking to trigger promotion:

```python
def is_full(self) -> bool:
    return len(self.memory) >= self.max_capacity
```

### Eviction Strategy

When capacity is reached, the oldest QA pair is removed via `pop_oldest()`:

```python
def pop_oldest(self) -> Optional[dict]:
    if self.memory:
        return self.memory.popleft()
    return None
```

**Capacity Management State Machine**
```mermaid
stateDiagram-v2
    [*] --> Empty
    Empty --> Filling : "add_qa_pair()"
    Filling --> Filling : "add_qa_pair() [count < capacity]"
    Filling --> Full : "add_qa_pair() [count == capacity]"
    Full --> Processing : "Updater triggered"
    Processing --> Filling : "pop_oldest() + consolidation"
    Processing --> Empty : "All items processed"
```

Sources: [memoryos-chromadb/short_term.py:16-39](), [memoryos-pypi/memoryos.py:239-244]()

## Integration with Processing Modules

Short-Term Memory integrates tightly with the Updater and Retriever modules to maintain the memory hierarchy.

### Updater Integration

The `Updater` module processes short-term content when capacity limits are reached:

- **Trigger Condition**: `short_term_memory.is_full()` returns `True`
- **Processing Method**: `updater.process_short_term_to_mid_term()`
- **Result**: QA pairs consolidated into mid-term memory segments

### Retriever Integration

The `Retriever` module accesses short-term history for context assembly:

- **Access Method**: `short_term_memory.get_all()`
- **Usage**: Provides recent interaction context for response generation
- **Integration Point**: Part of comprehensive context retrieval

**Module Integration Architecture**
```mermaid
graph TB
    subgraph "Memory Layers"
        STM["ShortTermMemory<br/>FIFO Buffer<br/>Capacity: 7-10"]
        MTM["MidTermMemory<br/>Session Storage"]
    end
    
    subgraph "Processing Modules"
        Updater["Updater<br/>process_short_term_to_mid_term()"]
        Retriever["Retriever<br/>retrieve_context()"]
    end
    
    subgraph "Main Orchestrator"
        Memoryos["Memoryos<br/>add_memory()<br/>get_response()"]
    end
    
    Memoryos --> STM
    STM --> Updater : "is_full() trigger"
    STM --> Retriever : "get_all()"
    Updater --> STM : "pop_oldest()"
    Updater --> MTM : "consolidated data"
```

Sources: [memoryos-pypi/memoryos.py:111-122](), [memoryos-pypi/memoryos.py:239-244](), [memoryos-pypi/memoryos.py:262-267]()

## Configuration Parameters

Short-Term Memory behavior is controlled through several configuration parameters:

| Parameter | Default | PyPI | ChromaDB | MCP | Description |
|-----------|---------|------|----------|-----|-------------|
| `short_term_capacity` | 10 | ✅ | ✅ | ✅ | Maximum QA pairs before promotion |
| `max_capacity` | 10 | ✅ | ✅ | ✅ | ChromaDB implementation parameter |
| `file_path` | `{user_id}/short_term.json` | ✅ | N/A | ✅ | JSON storage location |

### Capacity Recommendations

- **Development/Testing**: 2-5 pairs for rapid promotion cycles
- **Production**: 7-10 pairs for optimal context retention
- **High-Volume**: Up to 15 pairs for busy conversational agents

Sources: [memoryos-pypi/memoryos.py:35](), [memoryos-chromadb/short_term.py:10](), [README.md:375-378]()

## Persistence and Loading

Short-Term Memory implements persistent storage to maintain state across system restarts.

### Storage Mechanisms

**PyPI Variant:**
- **Format**: JSON array of QA pair objects
- **Location**: `{data_storage_path}/users/{user_id}/short_term.json`
- **Loading**: Automatic on initialization

**ChromaDB Variant:**
- **Format**: ChromaDB collections with metadata
- **Provider**: `ChromaStorageProvider` abstraction layer
- **Loading**: Via `storage.get_short_term_memory()`

**Load Operation Flow**
```mermaid
sequenceDiagram
    participant Init as "Initialization"
    participant STM as "ShortTermMemory"
    participant Storage as "StorageProvider"
    participant File as "Persistent Storage"
    
    Init->>STM: "ShortTermMemory()"
    STM->>STM: "load()"
    STM->>Storage: "get_short_term_memory()"
    Storage->>File: "Read from storage"
    File-->>Storage: "QA pairs data"
    Storage-->>STM: "loaded_memory"
    STM->>STM: "self.memory = loaded_memory"
    STM-->>Init: "Ready"
```

Sources: [memoryos-chromadb/short_term.py:41-51](), [memoryos-pypi/memoryos.py:72]()

---

# Page: Mid-Term Memory

# Mid-Term Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [memoryos-chromadb/mid_term.py](memoryos-chromadb/mid_term.py)
- [memoryos-pypi/mid_term.py](memoryos-pypi/mid_term.py)

</details>



Mid-Term Memory serves as the intermediate storage layer in MemoryOS's hierarchical memory architecture, consolidating short-term interactions into coherent sessions and managing their lifecycle through heat-based promotion and LFU eviction. It bridges the gap between immediate interaction history and persistent long-term knowledge.

For information about the overall memory hierarchy, see [Memory Hierarchy](#4.1). For short-term memory buffer management, see [Short-Term Memory](#5.1). For persistent user profiles and knowledge storage, see [Long-Term Memory](#5.3).

## Core Architecture

The `MidTermMemory` class implements a session-based storage system where related interactions are grouped into sessions with associated metadata for heat calculation and retrieval scoring.

### Session-Based Storage Model

```mermaid
graph TD
    STM["ShortTermMemory"] -->|"promote via Updater"| MTM["MidTermMemory"]
    
    subgraph "MidTermMemory Structure"
        Sessions["sessions: dict"]
        AccessFreq["access_frequency: defaultdict"]
        Heap["heap: list (priority queue)"]
        
        subgraph "Session Object"
            SessionMeta["Session Metadata"]
            SessionMeta --> SID["id: session_xxx"]
            SessionMeta --> Summary["summary: str"]
            SessionMeta --> SumKeywords["summary_keywords: list"]
            SessionMeta --> SumEmbedding["summary_embedding: vector"]
            SessionMeta --> Heat["H_segment: float"]
            SessionMeta --> Visit["N_visit: int"]
            SessionMeta --> Interaction["L_interaction: int"]
            SessionMeta --> Recency["R_recency: float"]
        end
        
        subgraph "Page Storage (Variant-Dependent)"
            PyPIPages["details: list (PyPI)"]
            ChromaPages["ChromaStorageProvider (ChromaDB)"]
        end
    end
    
    Sessions --> SessionMeta
    SessionMeta --> PyPIPages
    SessionMeta -.->|"external storage"| ChromaPages
    
    MTM -->|"heat threshold exceeded"| LTM["LongTermMemory"]
```

**Sources:** [memoryos-pypi/mid_term.py:37-49](), [memoryos-chromadb/mid_term.py:39-65]()

### Heat Calculation System

Mid-term memory uses a heat-based promotion system to identify important sessions for long-term storage analysis.

```mermaid
graph LR
    subgraph "Heat Calculation Formula"
        HeatCalc["compute_segment_heat()"]
        HeatCalc --> Formula["H_segment = α×N_visit + β×L_interaction + γ×R_recency"]
        
        subgraph "Heat Components"
            NVisit["N_visit<br/>Access frequency"]
            LInteraction["L_interaction<br/>Number of pages"]
            RRecency["R_recency<br/>Time decay factor"]
        end
        
        Formula --> NVisit
        Formula --> LInteraction
        Formula --> RRecency
    end
    
    subgraph "Constants"
        Alpha["HEAT_ALPHA = 1.0"]
        Beta["HEAT_BETA = 1.0"] 
        Gamma["HEAT_GAMMA = 1"]
        Tau["RECENCY_TAU_HOURS = 24"]
    end
    
    subgraph "Time Decay"
        TimeDecay["compute_time_decay()"]
        TimeDecay --> RecencyCalc["R_recency = decay_function(last_visit_time, current_time, τ)"]
    end
    
    Alpha --> Formula
    Beta --> Formula
    Gamma --> Formula
    Tau --> TimeDecay
    TimeDecay --> RRecency
```

**Sources:** [memoryos-pypi/mid_term.py:19-35](), [memoryos-chromadb/mid_term.py:21-37]()

## Session Management

### Session Creation and Page Storage

| Variant | Page Storage Method | Storage Location |
|---------|-------------------|------------------|
| PyPI | `details` array in session object | JSON file with session data |
| ChromaDB | `ChromaStorageProvider` | Separate ChromaDB collection |

```mermaid
flowchart TD
    AddSession["add_session()"] --> GenID["generate_id('session')"]
    GenID --> ProcessPages["Process page details"]
    
    subgraph "Page Processing"
        CheckEmbed{"Has page_embedding?"}
        ReuseEmbed["Reuse existing embedding"]
        ComputeEmbed["get_embedding() + normalize_vector()"]
        CheckKeywords{"Has page_keywords?"}
        ReuseKeywords["Reuse existing keywords"]
        EmptyKeywords["Set empty keywords"]
        
        CheckEmbed -->|"Yes"| ReuseEmbed
        CheckEmbed -->|"No"| ComputeEmbed
        CheckKeywords -->|"Yes"| ReuseKeywords
        CheckKeywords -->|"No"| EmptyKeywords
    end
    
    ProcessPages --> CheckEmbed
    ProcessPages --> CheckKeywords
    
    subgraph "Session Object Creation"
        CreateSession["Create session_obj"]
        CreateSession --> ComputeHeat["compute_segment_heat()"]
        ComputeHeat --> UpdateHeap["heappush(heap, (-H_segment, session_id))"]
    end
    
    ProcessPages --> CreateSession
    UpdateHeap --> CheckCapacity{"len(sessions) > max_capacity?"}
    CheckCapacity -->|"Yes"| EvictLFU["evict_lfu()"]
    CheckCapacity -->|"No"| SaveData["save()"]
    EvictLFU --> SaveData
```

**Sources:** [memoryos-pypi/mid_term.py:101-177](), [memoryos-chromadb/mid_term.py:97-180]()

### Session Similarity and Merging

The `insert_pages_into_session()` method determines whether new pages should be merged into an existing session or create a new one based on semantic and keyword similarity.

| Similarity Component | Calculation Method | Weight |
|---------------------|-------------------|---------|
| Semantic Similarity | `np.dot(existing_embedding, new_embedding)` | 1.0 |
| Keyword Similarity | Jaccard Index: `intersection/union` | `keyword_similarity_alpha` |
| Overall Score | `semantic_sim + α × keyword_sim` | Combined |

**Sources:** [memoryos-pypi/mid_term.py:188-277](), [memoryos-chromadb/mid_term.py:192-278]()

## Search and Retrieval

### Multi-Level Search Process

```mermaid
sequenceDiagram
    participant Retriever
    participant MTM as "MidTermMemory"
    participant FAISS as "FAISS Index (PyPI)"
    participant Chroma as "ChromaStorageProvider"
    
    Retriever->>MTM: search_sessions(query_text, thresholds)
    MTM->>MTM: get_embedding(query_text)
    MTM->>MTM: normalize_vector(query_vec)
    
    alt PyPI Variant
        MTM->>FAISS: IndexFlatIP.search(query_vec, top_k)
        FAISS->>MTM: distances, indices
    else ChromaDB Variant
        MTM->>Chroma: search_mid_term_sessions(query_vec, top_k)
        Chroma->>MTM: similar_sessions with scores
    end
    
    loop For each candidate session
        MTM->>MTM: Calculate session_relevance_score
        Note over MTM: semantic_sim + keyword_alpha × keyword_sim
        
        alt Score >= segment_similarity_threshold
            MTM->>MTM: Search pages within session
            MTM->>MTM: Filter pages by page_similarity_threshold
            MTM->>MTM: Update session access stats (N_visit, H_segment)
            MTM->>MTM: rebuild_heap()
        end
    end
    
    MTM->>MTM: save()
    MTM->>Retriever: sorted results by relevance_score
```

**Sources:** [memoryos-pypi/mid_term.py:279-360](), [memoryos-chromadb/mid_term.py:279-354]()

## Eviction Mechanisms

### LFU (Least Frequently Used) Eviction

```mermaid
graph TD
    CapacityCheck{"len(sessions) > max_capacity?"}
    CapacityCheck -->|"Yes"| EvictLFU["evict_lfu()"]
    
    subgraph "LFU Eviction Process"
        FindLFU["min(access_frequency, key=access_frequency.get)"]
        FindLFU --> CheckSession{"lfu_sid in sessions?"}
        CheckSession -->|"No"| CleanupFreq["del access_frequency[lfu_sid]"]
        CheckSession -->|"Yes"| RemoveSession["sessions.pop(lfu_sid)"]
        
        subgraph "ChromaDB Variant"
            ChromaDelete["storage.delete_mid_term_session(lfu_sid)"]
        end
        
        subgraph "PyPI Variant"
            CleanupPages["Clean up page connections"]
        end
        
        RemoveSession --> ChromaDelete
        RemoveSession --> CleanupPages
        ChromaDelete --> RebuildHeap["rebuild_heap()"]
        CleanupPages --> RebuildHeap
        CleanupFreq --> RebuildHeap
    end
    
    EvictLFU --> FindLFU
    RebuildHeap --> SaveState["save()"]
```

**Sources:** [memoryos-pypi/mid_term.py:69-99](), [memoryos-chromadb/mid_term.py:75-95]()

## Implementation Variants

### PyPI Variant Architecture

```mermaid
graph TB
    subgraph "memoryos-pypi MidTermMemory"
        PyPIMTM["MidTermMemory"]
        PyPIMTM --> JSONFile["JSON file storage"]
        PyPIMTM --> FAISSIndex["FAISS IndexFlatIP"]
        
        subgraph "Session Structure"
            PyPISession["session_obj"]
            PyPISession --> Details["details: list of pages"]
            Details --> PageEmbed["page_embedding: vector"]
            Details --> PageKeywords["page_keywords: list"]
            Details --> PageData["user_input, agent_response"]
        end
        
        subgraph "Search Methods"
            FAISSSearch["FAISS-based similarity search"]
            InMemoryFilter["In-memory page filtering"]
        end
        
        PyPIMTM --> PyPISession
        PyPIMTM --> FAISSSearch
        FAISSSearch --> InMemoryFilter
    end
```

### ChromaDB Variant Architecture

```mermaid
graph TB
    subgraph "memoryos-chromadb MidTermMemory"
        ChromaMTM["MidTermMemory"]
        ChromaMTM --> ChromaStorage["ChromaStorageProvider"]
        
        subgraph "Separate Storage"
            SessionMeta["Session metadata in memory"]
            ChromaDB["Pages in ChromaDB collections"]
            JSONBackup["JSON backup for page recovery"]
        end
        
        subgraph "Search Methods"
            ChromaSearch["ChromaDB vector search"]
            ChromaPageSearch["search_mid_term_pages()"]
        end
        
        ChromaMTM --> SessionMeta
        ChromaStorage --> ChromaDB
        ChromaStorage --> JSONBackup
        ChromaMTM --> ChromaSearch
        ChromaSearch --> ChromaPageSearch
    end
```

**Sources:** [memoryos-pypi/mid_term.py:37-49](), [memoryos-chromadb/mid_term.py:39-65]()

## Integration with Processing Modules

### Updater Module Integration

The `MidTermMemory` receives processed sessions from the `Updater` module through the `insert_pages_into_session()` method, which handles similarity-based merging decisions.

### Retriever Module Integration

The `Retriever` module calls `search_sessions()` with configurable similarity thresholds and ranking parameters to gather contextually relevant session data for response generation.

### Heat-Based Promotion Trigger

When a session's `H_segment` exceeds the configured `mid_term_heat_threshold`, it triggers analysis by the `Updater` module for potential promotion to Long-Term Memory.

**Sources:** [memoryos-pypi/mid_term.py:188-360](), [memoryos-chromadb/mid_term.py:192-354](), [README.md:25]()

---

# Page: Long-Term Memory

# Long-Term Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [memoryos-chromadb/long_term.py](memoryos-chromadb/long_term.py)
- [memoryos-pypi/long_term.py](memoryos-pypi/long_term.py)

</details>



This document covers the Long-Term Memory component of MemoryOS, which manages persistent user profiles and knowledge bases. Long-term memory serves as the most persistent layer in MemoryOS's three-tier memory hierarchy, storing analyzed user profiles and extracted knowledge facts that remain available across sessions.

For information about the other memory layers, see [Short-Term Memory](#5.1) and [Mid-Term Memory](#5.2). For the overall memory hierarchy design, see [Memory Hierarchy](#4.1).

## Architecture Overview

Long-term memory operates as the final destination in MemoryOS's memory promotion pipeline. When mid-term memory segments accumulate sufficient "heat" through user interactions, they trigger parallel LLM processing that extracts user profile insights and knowledge facts for long-term storage.

### Memory Hierarchy Position

```mermaid
flowchart TD
    STM["ShortTermMemory<br/>Recent QA pairs<br/>Capacity: ~7-10"]
    MTM["MidTermMemory<br/>Session segments<br/>Heat-based promotion"]
    LTM["LongTermMemory<br/>User profiles + Knowledge<br/>Persistent storage"]
    
    STM -->|"Capacity overflow"| MTM
    MTM -->|"Heat threshold"| LTM
    
    subgraph "LongTermMemory Components"
        UserProfiles["user_profiles<br/>{user_id: profile_data}"]
        UserKnowledge["knowledge_base<br/>deque(maxlen=capacity)"]
        AssistantKnowledge["assistant_knowledge<br/>deque(maxlen=capacity)"]
    end
    
    LTM --> UserProfiles
    LTM --> UserKnowledge
    LTM --> AssistantKnowledge
```

Sources: [README.md:25-25](), [memoryos-pypi/long_term.py:15-18](), [memoryos-chromadb/long_term.py:12-26]()

## Core Functionality

### User Profile Management

The `LongTermMemory` class maintains user profiles as structured data derived from conversation analysis. Profile updates occur through the `update_user_profile` method, which integrates new insights with existing profile data.

#### Profile Update Process

```mermaid
flowchart LR
    Input["conversation_history"]
    Existing["get_user_profile(user_id)"]
    LLM["gpt_user_profile_analysis()"]
    Storage["storage.update_user_profile()"]
    
    Input --> LLM
    Existing --> LLM
    LLM --> Storage
    
    subgraph "Profile Storage"
        PyPI["JSON file<br/>user_profiles dict"]
        Chroma["ChromaDB<br/>user_profiles collection"]
    end
    
    Storage --> PyPI
    Storage --> Chroma
```

The profile update mechanism varies by implementation:
- **PyPI variant**: Merges new profile data with existing profiles using timestamp-based concatenation [memoryos-pypi/long_term.py:24-40]()
- **ChromaDB variant**: Uses the storage provider's `update_user_profile` method [memoryos-chromadb/long_term.py:27-44]()

Sources: [memoryos-pypi/long_term.py:24-40](), [memoryos-chromadb/long_term.py:27-44]()

### Knowledge Base Storage

Long-term memory maintains two distinct knowledge repositories:
- `knowledge_base`/`user_knowledge`: User-specific facts and preferences
- `assistant_knowledge`: Assistant-specific information and capabilities

#### Knowledge Entry Structure

| Field | Description | PyPI Implementation | ChromaDB Implementation |
|-------|-------------|-------------------|------------------------|
| `knowledge` | Text content | String stored in deque | Text stored in collection |
| `timestamp` | Creation time | `get_timestamp()` | Managed by ChromaDB |
| `knowledge_embedding` | Vector representation | FAISS-compatible array | ChromaDB embedding |
| `capacity_management` | Size limits | `deque(maxlen=capacity)` | `enforce_knowledge_capacity()` |

Sources: [memoryos-pypi/long_term.py:60-67](), [memoryos-chromadb/long_term.py:49-72]()

### Search and Retrieval

Both implementations provide vector-based similarity search through embedding comparison:

```mermaid
flowchart TD
    Query["search query"]
    Embedding["get_embedding()<br/>normalize_vector()"]
    
    subgraph "PyPI Search"
        FAISS["faiss.IndexFlatIP<br/>Inner Product search"]
        DequeSearch["_search_knowledge_deque()"]
    end
    
    subgraph "ChromaDB Search"
        ChromaSearch["storage.search_user_knowledge()<br/>storage.search_assistant_knowledge()"]
    end
    
    Query --> Embedding
    Embedding --> FAISS
    Embedding --> ChromaSearch
    FAISS --> DequeSearch
    
    DequeSearch --> Results["similarity results"]
    ChromaSearch --> Results
```

Sources: [memoryos-pypi/long_term.py:81-128](), [memoryos-chromadb/long_term.py:91-105]()

## Implementation Variants

### PyPI Implementation with FAISS

The PyPI variant uses JSON persistence and FAISS for vector operations:

**Class Structure**: [memoryos-pypi/long_term.py:10-22]()
```python
class LongTermMemory:
    def __init__(self, file_path, knowledge_capacity=100, 
                 embedding_model_name="all-MiniLM-L6-v2", 
                 embedding_model_kwargs=None)
```

**Key Features**:
- **Storage**: JSON file with deque-based capacity management [memoryos-pypi/long_term.py:15-18]()
- **Vector Search**: FAISS `IndexFlatIP` for inner product similarity [memoryos-pypi/long_term.py:113-114]()
- **Capacity Control**: Automatic eviction via `deque(maxlen=capacity)` [memoryos-pypi/long_term.py:17-18]()

**Search Algorithm**: [memoryos-pypi/long_term.py:81-128]()
1. Extract embeddings from knowledge entries
2. Build FAISS index with `IndexFlatIP`
3. Perform similarity search with threshold filtering
4. Return sorted results by similarity score

Sources: [memoryos-pypi/long_term.py:10-170]()

### ChromaDB Implementation

The ChromaDB variant leverages vector database capabilities through the `ChromaStorageProvider`:

**Class Structure**: [memoryos-chromadb/long_term.py:12-26]()
```python
class LongTermMemory:
    def __init__(self, storage_provider: ChromaStorageProvider, 
                 llm_interface: OpenAIClient, knowledge_capacity=100,
                 embedding_model_name="all-MiniLM-L6-v2")
```

**Key Features**:
- **Storage**: ChromaDB collections managed by `ChromaStorageProvider`
- **Vector Operations**: Native ChromaDB embedding and search capabilities
- **Capacity Management**: `enforce_knowledge_capacity()` method [memoryos-chromadb/long_term.py:71]()

**Enhanced Capabilities**:
- Integrated embedding generation and storage
- Native vector similarity search
- Scalable storage for large knowledge bases

Sources: [memoryos-chromadb/long_term.py:12-105]()

## Integration Points

### LLM Processing Integration

Long-term memory integrates with LLM processing through utility functions:

```mermaid
flowchart LR
    ConversationHistory["conversation_history"]
    
    subgraph "LLM Processing"
        ProfileAnalysis["gpt_user_profile_analysis()"]
        KnowledgeExtraction["gpt_knowledge_extraction()"]
    end
    
    subgraph "Storage Integration"
        UpdateProfile["update_user_profile()"]
        AddUserKnowledge["add_user_knowledge()"]
        AddAssistantKnowledge["add_assistant_knowledge()"]
    end
    
    ConversationHistory --> ProfileAnalysis
    ConversationHistory --> KnowledgeExtraction
    
    ProfileAnalysis --> UpdateProfile
    KnowledgeExtraction --> AddUserKnowledge
    KnowledgeExtraction --> AddAssistantKnowledge
```

**Profile Analysis**: [memoryos-chromadb/long_term.py:33-38]()
- Uses `gpt_user_profile_analysis()` with existing profile context
- Merges new insights with existing profile data
- Updates storage through provider interface

**Knowledge Extraction**: [memoryos-chromadb/long_term.py:73-83]()
- Processes conversation text through `gpt_knowledge_extraction()`
- Filters empty or invalid knowledge entries [memoryos-chromadb/long_term.py:55-57]()
- Distributes knowledge to appropriate repositories

Sources: [memoryos-chromadb/long_term.py:27-84](), [memoryos-pypi/long_term.py:24-74]()

### Retrieval System Integration

Long-term memory provides context to the retrieval system through search methods:

| Method | Purpose | Implementation |
|--------|---------|---------------|
| `search_user_knowledge()` | User-specific context | Vector similarity search |
| `search_assistant_knowledge()` | Assistant capabilities | Vector similarity search |
| `get_user_profile()` | User profile context | Direct lookup by user_id |

**Search Parameters**:
- `query`: Search text for similarity matching
- `threshold`: Minimum similarity score (PyPI only) [memoryos-pypi/long_term.py:130]()
- `top_k`: Maximum results returned [memoryos-chromadb/long_term.py:91]()

Sources: [memoryos-pypi/long_term.py:130-138](), [memoryos-chromadb/long_term.py:91-105]()

---

# Page: Supporting Systems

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

# Page: Utilities and LLM Integration

# Utilities and OpenAI Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.html](docs/docs.html)
- [docs/memoryos.png](docs/memoryos.png)
- [memoryos-chromadb/utils.py](memoryos-chromadb/utils.py)
- [memoryos-pypi/utils.py](memoryos-pypi/utils.py)

</details>



This document covers the supporting utility functions, OpenAI API integration, and helper modules that enable the core memory operations in MemoryOS. The utilities provide essential services including embedding generation, vector operations, time decay calculations, and LLM-based text processing functions.

For centralized prompt management and LLM interaction templates, see [Prompts System](#5.2).

## Purpose and Scope

The utilities module serves as the foundation layer for MemoryOS operations, providing:

- **OpenAI API Integration**: Unified client for chat completions and API management
- **Embedding Operations**: Text-to-vector conversion using sentence transformers
- **Vector Mathematics**: Normalization and similarity calculations for semantic search
- **Time Decay Functions**: Recency calculations for heat-based memory prioritization
- **LLM Processing**: Specialized functions for summarization, personality analysis, and content extraction
- **Basic Utilities**: Timestamp generation, ID creation, and file system helpers

## OpenAI Client Integration

```mermaid
graph TB
    subgraph "OpenAI Client Architecture"
        OpenAIClient["OpenAIClient Class"]
        APIKey["api_key"]
        BaseURL["base_url"]
        Client["openai.OpenAI client"]
        
        OpenAIClient --> APIKey
        OpenAIClient --> BaseURL
        OpenAIClient --> Client
    end
    
    subgraph "Core Method"
        ChatCompletion["chat_completion()"]
        Model["model parameter"]
        Messages["messages list"]
        Temperature["temperature"]
        MaxTokens["max_tokens"]
        
        ChatCompletion --> Model
        ChatCompletion --> Messages
        ChatCompletion --> Temperature
        ChatCompletion --> MaxTokens
    end
    
    subgraph "API Integration"
        OpenAIAPI["OpenAI API"]
        Response["response.choices[0].message.content"]
        ErrorHandling["Exception handling"]
        
        Client --> OpenAIAPI
        OpenAIAPI --> Response
        OpenAIAPI --> ErrorHandling
    end
    
    OpenAIClient --> ChatCompletion
    ChatCompletion --> Client
```

The `OpenAIClient` class provides a unified interface for interacting with OpenAI's API services. It handles authentication, request formatting, and error management for all LLM operations in the system.

**Sources:** [memoryos/utils.py:11-34]()

### Client Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `api_key` | Required | OpenAI API authentication key |
| `base_url` | `https://api.openai.com/v1` | API endpoint URL |
| `model` | `gpt-4o-mini` | Default model for completions |
| `temperature` | `0.7` | Response randomness control |
| `max_tokens` | `2000` | Maximum response length |

**Sources:** [memoryos/utils.py:12-18]()

## Basic Utility Functions

```mermaid
graph LR
    subgraph "Timestamp Operations"
        GetTimestamp["get_timestamp()"]
        TimeFormat["YYYY-MM-DD HH:MM:SS"]
        
        GetTimestamp --> TimeFormat
    end
    
    subgraph "ID Generation"
        GenerateID["generate_id()"]
        UUIDHex["uuid.uuid4().hex[:8]"]
        Prefix["prefix parameter"]
        
        GenerateID --> UUIDHex
        GenerateID --> Prefix
    end
    
    subgraph "File System"
        EnsureDirectory["ensure_directory_exists()"]
        OsMakedirs["os.makedirs()"]
        ExistOk["exist_ok=True"]
        
        EnsureDirectory --> OsMakedirs
        OsMakedirs --> ExistOk
    end
```

The basic utilities provide fundamental operations used throughout the system for time handling, unique identifier generation, and file system management.

**Sources:** [memoryos/utils.py:37-44]()

## Embedding and Vector Operations

```mermaid
graph TB
    subgraph "Embedding Generation Pipeline"
        GetEmbedding["get_embedding()"]
        ModelCache["_model_cache dict"]
        SentenceTransformer["SentenceTransformer model"]
        TextInput["text input"]
        EmbeddingOutput["numpy array output"]
        
        GetEmbedding --> ModelCache
        GetEmbedding --> TextInput
        ModelCache --> SentenceTransformer
        SentenceTransformer --> EmbeddingOutput
    end
    
    subgraph "Vector Operations"
        NormalizeVector["normalize_vector()"]
        NumpyArray["np.array conversion"]
        LinalNorm["np.linalg.norm()"]
        Normalization["vec / norm"]
        
        NormalizeVector --> NumpyArray
        NormalizeVector --> LinalNorm
        LinalNorm --> Normalization
    end
    
    subgraph "Model Management"
        ModelName["all-MiniLM-L6-v2"]
        CacheHit["Cache hit check"]
        ModelLoading["Model loading"]
        
        GetEmbedding --> ModelName
        ModelCache --> CacheHit
        CacheHit --> ModelLoading
    end
    
    GetEmbedding --> NormalizeVector
```

The embedding system converts text into high-dimensional vectors for semantic similarity operations. It uses sentence transformers with intelligent caching to minimize model loading overhead.

**Sources:** [memoryos/utils.py:47-62]()

### Embedding Configuration

| Component | Value | Purpose |
|-----------|--------|---------|
| Default Model | `all-MiniLM-L6-v2` | Lightweight sentence transformer |
| Cache Strategy | Global dictionary | Avoid repeated model loading |
| Output Format | `numpy.float32` | Optimized for FAISS operations |
| Normalization | L2 norm | Unit vector for cosine similarity |

**Sources:** [memoryos/utils.py:49-62]()

## Time Decay Calculations

The time decay function implements exponential decay to weight recent interactions more heavily in heat calculations and memory prioritization.

```mermaid
graph LR
    subgraph "Time Decay Function"
        ComputeTimeDecay["compute_time_decay()"]
        EventTimestamp["event_timestamp_str"]
        CurrentTimestamp["current_timestamp_str"]
        TauHours["tau_hours=24"]
        
        ComputeTimeDecay --> EventTimestamp
        ComputeTimeDecay --> CurrentTimestamp
        ComputeTimeDecay --> TauHours
    end
    
    subgraph "Calculation Pipeline"
        DatetimeParsing["datetime.strptime()"]
        DeltaHours["(t_current - t_event) / 3600"]
        ExponentialDecay["np.exp(-delta_hours / tau_hours)"]
        DecayValue["decay value [0,1]"]
        
        EventTimestamp --> DatetimeParsing
        CurrentTimestamp --> DatetimeParsing
        DatetimeParsing --> DeltaHours
        DeltaHours --> ExponentialDecay
        ExponentialDecay --> DecayValue
    end
    
    subgraph "Error Handling"
        ValueError["ValueError exception"]
        DefaultDecay["return 0.1"]
        
        DatetimeParsing --> ValueError
        ValueError --> DefaultDecay
    end
```

**Mathematical Formula:**
```
decay = e^(-(t_current - t_event) / τ)
```

Where τ (tau) represents the half-life in hours, defaulting to 24 hours for daily cycles.

**Sources:** [memoryos/utils.py:65-75]()

## LLM-based Processing Functions

```mermaid
graph TB
    subgraph "Dialog Processing"
        GptSummarizeDialogs["gpt_summarize_dialogs()"]
        GptGenerateMultiSummary["gpt_generate_multi_summary()"]
        DialogText["dialog_text formatting"]
        
        GptSummarizeDialogs --> DialogText
        GptGenerateMultiSummary --> DialogText
    end
    
    subgraph "Personality Analysis"
        GptPersonalityAnalysis["gpt_personality_analysis()"]
        UserProfile["User Profile extraction"]
        PrivateData["Private Data identification"]
        AssistantKnowledge["Assistant Knowledge"]
        
        GptPersonalityAnalysis --> UserProfile
        GptPersonalityAnalysis --> PrivateData
        GptPersonalityAnalysis --> AssistantKnowledge
    end
    
    subgraph "Profile Management"
        GptUpdateProfile["gpt_update_profile()"]
        OldProfile["old_profile"]
        NewAnalysis["new_analysis"]
        UpdatedProfile["updated profile"]
        
        GptUpdateProfile --> OldProfile
        GptUpdateProfile --> NewAnalysis
        GptUpdateProfile --> UpdatedProfile
    end
    
    subgraph "Content Extraction"
        GptExtractTheme["gpt_extract_theme()"]
        LlmExtractKeywords["llm_extract_keywords()"]
        ThemeExtraction["theme extraction"]
        KeywordList["keyword list"]
        
        GptExtractTheme --> ThemeExtraction
        LlmExtractKeywords --> KeywordList
    end
    
    subgraph "Shared Dependencies"
        PromptsModule["prompts module"]
        OpenAIClientParam["OpenAIClient parameter"]
        ModelParam["model='gpt-4o-mini'"]
        
        GptSummarizeDialogs --> PromptsModule
        GptGenerateMultiSummary --> PromptsModule
        GptPersonalityAnalysis --> PromptsModule
        GptUpdateProfile --> PromptsModule
        GptExtractTheme --> PromptsModule
        LlmExtractKeywords --> PromptsModule
        
        GptSummarizeDialogs --> OpenAIClientParam
        GptGenerateMultiSummary --> OpenAIClientParam
        GptPersonalityAnalysis --> OpenAIClientParam
        GptUpdateProfile --> OpenAIClientParam
        GptExtractTheme --> OpenAIClientParam
        LlmExtractKeywords --> OpenAIClientParam
    end
```

The LLM processing functions provide specialized text analysis capabilities that power the intelligent features of MemoryOS. Each function combines specific prompts with the OpenAI client to perform targeted analysis tasks.

**Sources:** [memoryos/utils.py:79-184]()

### Processing Functions Overview

| Function | Input | Output | Purpose |
|----------|--------|---------|---------|
| `gpt_summarize_dialogs` | Dialog list | Text summary | Condense conversations |
| `gpt_generate_multi_summary` | Text | JSON summaries | Multi-topic analysis |
| `gpt_personality_analysis` | Dialogs | Profile components | Extract user traits |
| `gpt_update_profile` | Old/new profiles | Updated profile | Merge personality data |
| `gpt_extract_theme` | Answer text | Theme string | Identify main topic |
| `llm_extract_keywords` | Text | Keyword list | Extract key terms |

**Sources:** [memoryos/utils.py:79-184]()

## Conversation Analysis Functions

```mermaid
graph TB
    subgraph "Continuity Analysis"
        CheckContinuity["check_conversation_continuity()"]
        PreviousPage["previous_page"]
        CurrentPage["current_page"]
        ContinuityResult["True/False result"]
        
        CheckContinuity --> PreviousPage
        CheckContinuity --> CurrentPage
        CheckContinuity --> ContinuityResult
    end
    
    subgraph "Meta Information"
        GeneratePageMeta["generate_page_meta_info()"]
        LastPageMeta["last_page_meta"]
        CurrentPageData["current_page"]
        MetaInfoOutput["meta info string"]
        
        GeneratePageMeta --> LastPageMeta
        GeneratePageMeta --> CurrentPageData
        GeneratePageMeta --> MetaInfoOutput
    end
    
    subgraph "Prompt Integration"
        ContinuityPrompts["CONTINUITY_CHECK_*_PROMPT"]
        MetaInfoPrompts["META_INFO_*_PROMPT"]
        PromptsModule["prompts module"]
        
        CheckContinuity --> ContinuityPrompts
        GeneratePageMeta --> MetaInfoPrompts
        ContinuityPrompts --> PromptsModule
        MetaInfoPrompts --> PromptsModule
    end
    
    subgraph "Processing Parameters"
        LowTemperature["temperature=0.0"]
        ShortTokens["max_tokens=10"]
        MediumTokens["max_tokens=100"]
        
        CheckContinuity --> LowTemperature
        CheckContinuity --> ShortTokens
        GeneratePageMeta --> MediumTokens
    end
```

These functions support the dynamic memory update process by analyzing conversation flow and generating contextual metadata for memory transitions.

**Sources:** [memoryos/utils.py:186-213]()

### Conversation Analysis Parameters

| Function | Temperature | Max Tokens | Return Type |
|----------|-------------|------------|-------------|
| `check_conversation_continuity` | 0.0 | 10 | Boolean |
| `generate_page_meta_info` | 0.3 | 100 | String |

The low temperature and token limits for continuity checking ensure deterministic, focused responses, while meta generation allows slightly more creativity within bounds.

**Sources:** [memoryos/utils.py:200-213]()

---

# Page: Prompt Engineering

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [memoryos-chromadb/prompts.py](memoryos-chromadb/prompts.py)
- [memoryos-pypi/prompts.py](memoryos-pypi/prompts.py)

</details>



This document explains the structured prompt templates used throughout MemoryOS to orchestrate various LLM interactions. These prompts handle memory processing, user profiling, response generation, and system analysis tasks. The prompt engineering system is consistent across all MemoryOS deployment variants and serves as the interface layer between the memory management system and large language models.

For information about LLM integration and client configuration, see [Utilities and LLM Integration](#6.1). For details on storage backends that work with these prompts, see [Storage Backends](#6.3).

## Prompt Template Architecture

MemoryOS uses a modular prompt engineering approach with dedicated templates for specific tasks. All prompts follow a system/user message structure and are stored in centralized `prompts.py` files across deployment variants.

### Template Organization

```mermaid
graph TD
    subgraph "Prompt Categories"
        Response["Response Generation<br/>GENERATE_SYSTEM_RESPONSE_*"]
        Knowledge["Knowledge Extraction<br/>ASSISTANT_KNOWLEDGE_EXTRACTION_*<br/>KNOWLEDGE_EXTRACTION_*"]
        Analysis["User Analysis<br/>PERSONALITY_ANALYSIS_*<br/>UPDATE_PROFILE_*"]
        Summary["Content Summarization<br/>SUMMARIZE_DIALOGS_*<br/>MULTI_SUMMARY_*"]
        Utility["Utility Functions<br/>CONTINUITY_CHECK_*<br/>META_INFO_*<br/>EXTRACT_THEME_*"]
    end
    
    subgraph "Processing Flow"
        Input["User Input<br/>Assistant Response"]
        Memory["Memory Processing"]
        Profile["Profile Update"]
        Generate["Response Generation"]
    end
    
    Input --> Knowledge
    Knowledge --> Memory
    Memory --> Analysis
    Analysis --> Profile
    Profile --> Response
    Response --> Generate
    
    Summary --> Memory
    Utility --> Memory
    Utility --> Profile
```

**Sources:** [memoryos-chromadb/prompts.py:1-233](), [memoryos-pypi/prompts.py:1-233]()

## Response Generation Prompts

The response generation system uses structured prompts to create contextually aware AI responses that maintain personality consistency and incorporate relevant memories.

### System Response Template Structure

| Template Component | Purpose | Variables |
|-------------------|---------|-----------|
| `GENERATE_SYSTEM_RESPONSE_SYSTEM_PROMPT` | Establishes AI role and personality | `relationship`, `assistant_knowledge_text`, `meta_data_text` |
| `GENERATE_SYSTEM_RESPONSE_USER_PROMPT` | Provides conversation context and instructions | `history_text`, `retrieval_text`, `background`, `relationship`, `query` |

### Response Generation Flow

```mermaid
flowchart TD
    subgraph "Context Assembly"
        UserProfile["User Profile<br/>{meta_data_text}"]
        AssistantKnowledge["Assistant Knowledge<br/>{assistant_knowledge_text}"]
        ConversationHistory["Recent History<br/>{history_text}"]
        RetrievedMemories["Retrieved Memories<br/>{retrieval_text}"]
        UserTraits["User Background<br/>{background}"]
    end
    
    subgraph "Prompt Construction"
        SystemPrompt["GENERATE_SYSTEM_RESPONSE_SYSTEM_PROMPT"]
        UserPrompt["GENERATE_SYSTEM_RESPONSE_USER_PROMPT"]
    end
    
    subgraph "LLM Processing"
        LLMCall["OpenAI/Anthropic API Call"]
        Response["Generated Response<br/>(max 30 words)"]
    end
    
    UserProfile --> SystemPrompt
    AssistantKnowledge --> SystemPrompt
    ConversationHistory --> UserPrompt
    RetrievedMemories --> UserPrompt
    UserTraits --> UserPrompt
    
    SystemPrompt --> LLMCall
    UserPrompt --> LLMCall
    LLMCall --> Response
```

**Sources:** [memoryos-chromadb/prompts.py:6-28](), [memoryos-pypi/prompts.py:6-28]()

## Memory Processing Prompts

MemoryOS uses specialized prompts to extract and analyze information from conversations for storage in different memory layers.

### Assistant Knowledge Extraction

The `ASSISTANT_KNOWLEDGE_EXTRACTION_*` prompts identify what the assistant has demonstrated or provided during interactions:

```mermaid
graph LR
    subgraph "Input Processing"
        Conversation["Conversation Text<br/>{conversation}"]
    end
    
    subgraph "Extraction Rules"
        Rule1["Extract ONLY explicit statements"]
        Rule2["Use first person format"]
        Rule3["Output 'None' if no traits found"]
    end
    
    subgraph "Output Format"
        Output["【Assistant Knowledge】<br/>- Fact 1<br/>- Fact 2<br/>- (Or 'None')"]
    end
    
    Conversation --> Rule1
    Rule1 --> Rule2
    Rule2 --> Rule3
    Rule3 --> Output
```

**Sources:** [memoryos-chromadb/prompts.py:31-66](), [memoryos-pypi/prompts.py:31-66]()

### Knowledge and Data Extraction

The `KNOWLEDGE_EXTRACTION_*` prompts separate user private data from assistant capabilities:

| Extraction Type | Format | Purpose |
|----------------|--------|---------|
| User Private Data | `[Brief fact]: [Minimal context]` | Personal information storage |
| Assistant Knowledge | `Assistant [action] at [time/context]` | Capability tracking |

**Sources:** [memoryos-chromadb/prompts.py:171-196](), [memoryos-pypi/prompts.py:171-196]()

## User Analysis Prompts

MemoryOS employs sophisticated prompts for analyzing user personality and preferences across 90 psychological dimensions.

### Personality Analysis Framework

The `PERSONALITY_ANALYSIS_*` prompts implement a comprehensive user profiling system:

```mermaid
graph TD
    subgraph "Analysis Dimensions"
        Psychological["Psychological Model<br/>16 dimensions<br/>(Extraversion, Openness, etc.)"]
        AIAlignment["AI Alignment Dimensions<br/>8 dimensions<br/>(Helpfulness, Honesty, etc.)"]
        Interests["Content Platform Interests<br/>66 dimensions<br/>(Science, Tech, Gaming, etc.)"]
    end
    
    subgraph "Processing Logic"
        Conversation["Latest Conversation"]
        ExistingProfile["Existing User Profile"]
        Analysis["Dimension Analysis<br/>High/Medium/Low"]
        Integration["Profile Integration"]
    end
    
    subgraph "Output"
        UpdatedProfile["Updated User Profile<br/>Dimension (Level)"]
    end
    
    Psychological --> Analysis
    AIAlignment --> Analysis
    Interests --> Analysis
    
    Conversation --> Analysis
    ExistingProfile --> Integration
    Analysis --> Integration
    Integration --> UpdatedProfile
```

### Dimension Categories

| Category | Count | Examples |
|----------|-------|----------|
| Psychological Model | 16 | Extraversion, Openness, Conscientiousness, Need for Achievement |
| AI Alignment | 8 | Helpfulness, Honesty, Safety, Instruction Compliance |
| Interest Tags | 66 | Science Interest, Tech Interest, Gaming Interest, Travel Interest |

**Sources:** [memoryos-chromadb/prompts.py:80-168](), [memoryos-pypi/prompts.py:80-168]()

## Content Processing Prompts

Several prompts handle content analysis and summarization tasks essential for memory organization.

### Summarization Templates

```mermaid
flowchart LR
    subgraph "Single Summary"
        DialogText1["Dialog Text"]
        SummarizePrompt["SUMMARIZE_DIALOGS_*"]
        SingleSummary["Concise Summary<br/>(2-3 sentences)"]
    end
    
    subgraph "Multi Summary"
        DialogText2["Dialog Text"]
        MultiPrompt["MULTI_SUMMARY_*"]
        JSONOutput["JSON Array<br/>[{theme, keywords, content}]"]
    end
    
    DialogText1 --> SummarizePrompt
    SummarizePrompt --> SingleSummary
    
    DialogText2 --> MultiPrompt
    MultiPrompt --> JSONOutput
```

### Profile Management

| Template | Function | Input/Output |
|----------|----------|--------------|
| `UPDATE_PROFILE_*` | Merge profile data | Old profile + New analysis → Updated profile |
| `EXTRACT_THEME_*` | Extract main theme | Answer text → Theme |

**Sources:** [memoryos-chromadb/prompts.py:69-77,199-204](), [memoryos-pypi/prompts.py:69-77,199-204]()

## Conversation Management Prompts

MemoryOS uses specialized prompts for managing conversation continuity and metadata.

### Continuity Detection

```mermaid
graph LR
    subgraph "Input"
        PrevPage["Previous Page<br/>{prev_user, prev_agent}"]
        CurrPage["Current Page<br/>{curr_user, curr_agent}"]
    end
    
    subgraph "Processing"
        ContinuityCheck["CONTINUITY_CHECK_*<br/>Detector"]
    end
    
    subgraph "Output"
        Result["'true' or 'false'<br/>Binary result"]
    end
    
    PrevPage --> ContinuityCheck
    CurrPage --> ContinuityCheck
    ContinuityCheck --> Result
```

### Meta Information Updates

The `META_INFO_*` prompts maintain conversation summaries across sessions:

| Component | Purpose | Constraints |
|-----------|---------|-------------|
| Previous Meta-summary | Context preservation | Maintain continuity |
| New Dialogue | Information integration | 1-2 sentences max |
| Updated Meta-summary | Coherent context | No explanations |

**Sources:** [memoryos-chromadb/prompts.py:209-233](), [memoryos-pypi/prompts.py:209-233]()

## Prompt Integration and Usage

The prompt templates integrate with MemoryOS components through utility functions and the OpenAI client interface.

### Integration Points

```mermaid
graph TB
    subgraph "MemoryOS Components"
        UpdateModule["Updating Module"]
        RetrievalModule["Retrieval Module"]
        GenerationModule["Generation Module"]
        UtilityFunctions["Utility Functions"]
    end
    
    subgraph "Prompt Templates"
        ResponsePrompts["Response Generation"]
        AnalysisPrompts["User Analysis"] 
        ExtractionPrompts["Knowledge Extraction"]
        SummaryPrompts["Content Summarization"]
        UtilityPrompts["Utility Operations"]
    end
    
    subgraph "LLM Interface"
        OpenAIClient["OpenAIClient"]
        APICall["API Calls"]
    end
    
    UpdateModule --> AnalysisPrompts
    UpdateModule --> ExtractionPrompts
    RetrievalModule --> SummaryPrompts
    GenerationModule --> ResponsePrompts
    UtilityFunctions --> UtilityPrompts
    
    ResponsePrompts --> OpenAIClient
    AnalysisPrompts --> OpenAIClient
    ExtractionPrompts --> OpenAIClient
    SummaryPrompts --> OpenAIClient
    UtilityPrompts --> OpenAIClient
    
    OpenAIClient --> APICall
```

### Template Consistency

Both deployment variants (`memoryos-chromadb` and `memoryos-pypi`) use identical prompt templates, ensuring consistent behavior across different storage backends. The prompts are designed to work with various LLM providers including OpenAI, Anthropic, and local models.

**Sources:** [memoryos-chromadb/prompts.py:1-233](), [memoryos-pypi/prompts.py:1-233]()

---

# Page: Storage Backends

# Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [memoryos-chromadb/storage_provider.py](memoryos-chromadb/storage_provider.py)
- [memoryos-pypi/long_term.py](memoryos-pypi/long_term.py)

</details>



## Purpose and Scope

This document describes the storage backend implementations used across MemoryOS deployment variants to persist memory data and enable vector similarity search. Storage backends handle data persistence, vector embeddings storage, and retrieval operations for all three memory layers (Short-Term, Mid-Term, and Long-Term Memory).

For information about the memory hierarchy structure, see [Memory Hierarchy](#4.1). For details about memory component implementations, see [Memory Components](#5).

## Storage Backend Types

MemoryOS implements two distinct storage backend architectures depending on the deployment variant:

| Backend Type | Used In | Primary Storage | Vector Search | Use Case |
|--------------|---------|----------------|---------------|----------|
| **ChromaDB** | memoryos-chromadb | ChromaDB collections | ChromaDB native | Production, scalable vector search |
| **JSON + FAISS** | memoryos-pypi | JSON files | FAISS indices | Lightweight, local development |

### ChromaDB Backend

The ChromaDB backend provides integrated vector storage and metadata management through ChromaDB's persistent collections. It implements comprehensive storage operations for all memory layers within a single provider class.

**Storage Backend Architecture - ChromaDB**

```mermaid
graph TB
    subgraph "ChromaStorageProvider"
        ChromaClient["chromadb.PersistentClient"]
        
        subgraph "Collections"
            MTCollection["mid_term_memory_user_{user_id}"]
            UserKnowledge["user_knowledge_{user_id}"]
            AssistantKnowledge["assistant_knowledge_{assistant_id}"]
        end
        
        subgraph "Metadata Storage"
            MetadataFile["metadata_{user_id}_{assistant_id}.json"]
            STMData["short_term_memory[]"]
            SessionData["mid_term_sessions{}"]
            AccessFreq["access_frequency{}"]
            HeapState["heap_state[]"]
        end
    end
    
    ChromaClient --> MTCollection
    ChromaClient --> UserKnowledge
    ChromaClient --> AssistantKnowledge
    
    MTCollection -.-> MetadataFile
    UserKnowledge -.-> MetadataFile
    AssistantKnowledge -.-> MetadataFile
    
    MetadataFile --> STMData
    MetadataFile --> SessionData
    MetadataFile --> AccessFreq
    MetadataFile --> HeapState
```

Sources: [memoryos-chromadb/storage_provider.py:11-36]()

### JSON + FAISS Backend

The JSON + FAISS backend uses JSON files for data persistence combined with FAISS indices for vector similarity search. This approach distributes storage across multiple files and classes.

**Storage Backend Architecture - JSON + FAISS**

```mermaid
graph TB
    subgraph "Memory Layer Files"
        STMFile["short_term_memory.json"]
        MTMFile["mid_term_memory.json"]
        LTMFile["long_term_memory.json"]
    end
    
    subgraph "FAISS Indices"
        UserKnowledgeIndex["user_knowledge.faiss"]
        AssistantKnowledgeIndex["assistant_knowledge.faiss"]
        SessionIndex["session_embeddings.faiss"]
    end
    
    subgraph "Memory Classes"
        STM["ShortTermMemory"]
        MTM["MidTermMemory"] 
        LTM["LongTermMemory"]
    end
    
    STM --> STMFile
    MTM --> MTMFile
    MTM --> SessionIndex
    LTM --> LTMFile
    LTM --> UserKnowledgeIndex
    LTM --> AssistantKnowledgeIndex
```

Sources: [memoryos-pypi/long_term.py:10-22]()

## Implementation Details

### ChromaDB Storage Provider

The `ChromaStorageProvider` class centralizes all storage operations through ChromaDB collections and a single metadata JSON file.

**ChromaDB Data Flow**

```mermaid
flowchart LR
    subgraph "Memory Operations"
        AddMemory["add_memory()"]
        SearchMemory["search_memory()"]
        UpdateMemory["update_memory()"]
    end
    
    subgraph "ChromaStorageProvider Methods"
        AddSTM["add_short_term_memory()"]
        AddMTM["add_mid_term_session()"]
        SearchMTM["search_mid_term_sessions()"]
        AddKnowledge["add_user_knowledge()"]
        SearchKnowledge["search_user_knowledge()"]
    end
    
    subgraph "ChromaDB Collections"
        MTCollection["mid_term_collection"]
        UserKnowCollection["user_knowledge_collection"]
        AssistantKnowCollection["assistant_knowledge_collection"]
    end
    
    subgraph "Storage Layer"
        ChromaDB["ChromaDB Persistent Storage"]
        MetadataJSON["metadata_{user_id}_{assistant_id}.json"]
    end
    
    AddMemory --> AddSTM
    AddMemory --> AddMTM
    SearchMemory --> SearchMTM
    UpdateMemory --> AddKnowledge
    
    AddSTM --> MetadataJSON
    AddMTM --> MTCollection
    AddMTM --> MetadataJSON
    SearchMTM --> MTCollection
    AddKnowledge --> UserKnowCollection
    SearchKnowledge --> UserKnowCollection
    
    MTCollection --> ChromaDB
    UserKnowCollection --> ChromaDB
    AssistantKnowCollection --> ChromaDB
```

Sources: [memoryos-chromadb/storage_provider.py:84-98](), [memoryos-chromadb/storage_provider.py:102-152](), [memoryos-chromadb/storage_provider.py:293-300]()

#### Key ChromaDB Operations

| Operation | Method | Collection | Purpose |
|-----------|--------|------------|---------|
| **Short-term Storage** | `add_short_term_memory()` | metadata JSON | Stores QA pairs in JSON metadata |
| **Mid-term Sessions** | `add_mid_term_session()` | `mid_term_collection` | Stores session embeddings and pages |
| **Session Search** | `search_mid_term_sessions()` | `mid_term_collection` | Vector similarity search for sessions |
| **Page Search** | `search_mid_term_pages()` | `mid_term_collection` | Vector search for individual pages |
| **User Knowledge** | `add_user_knowledge()` | `user_knowledge_collection` | Stores user-specific knowledge vectors |
| **Assistant Knowledge** | `add_assistant_knowledge()` | `assistant_knowledge_collection` | Stores assistant-specific knowledge vectors |

The ChromaDB backend implements distance-to-similarity conversion for different distance functions:

```python
# Distance function support
def _distance_to_similarity(self, distance: float) -> float:
    if self.distance_function == "cosine":
        return max(0.0, 1.0 - distance)
    elif self.distance_function == "l2":
        return math.exp(-distance)
    elif self.distance_function == "ip":
        return (distance + 1) / 2
```

Sources: [memoryos-chromadb/storage_provider.py:38-47]()

### JSON Persistence with FAISS

The JSON + FAISS approach distributes storage responsibilities across individual memory layer classes, each managing their own files and vector indices.

**Long-Term Memory Storage Implementation**

```mermaid
graph TB
    subgraph "LongTermMemory Class"
        UserProfiles["user_profiles{}"]
        KnowledgeBase["knowledge_base (deque)"]
        AssistantKnowledge["assistant_knowledge (deque)"]
        
        subgraph "Methods"
            AddUserKnowledge["add_user_knowledge()"]
            SearchUserKnowledge["search_user_knowledge()"]
            UpdateProfile["update_user_profile()"]
            Save["save()"]
            Load["load()"]
        end
    end
    
    subgraph "Storage Operations"
        GetEmbedding["get_embedding()"]
        FaissIndex["faiss.IndexFlatIP"]
        JSONFile["long_term_memory.json"]
    end
    
    AddUserKnowledge --> GetEmbedding
    AddUserKnowledge --> KnowledgeBase
    SearchUserKnowledge --> FaissIndex
    KnowledgeBase --> FaissIndex
    
    Save --> JSONFile
    Load --> JSONFile
    
    UserProfiles -.-> JSONFile
    KnowledgeBase -.-> JSONFile
    AssistantKnowledge -.-> JSONFile
```

Sources: [memoryos-pypi/long_term.py:48-67](), [memoryos-pypi/long_term.py:81-128](), [memoryos-pypi/long_term.py:140-170]()

The FAISS-based search implementation creates temporary indices for each query:

```python
# FAISS search implementation
embeddings_np = np.array(embeddings, dtype=np.float32)
dim = embeddings_np.shape[1]
index = faiss.IndexFlatIP(dim)  # Using Inner Product for similarity
index.add(embeddings_np)

query_arr = np.array([query_vec], dtype=np.float32)
distances, indices = index.search(query_arr, min(top_k, len(valid_entries)))
```

Sources: [memoryos-pypi/long_term.py:112-117]()

## Storage Backend Comparison

### Performance Characteristics

| Aspect | ChromaDB Backend | JSON + FAISS Backend |
|--------|------------------|----------------------|
| **Setup Complexity** | Moderate (single provider) | Low (native Python libraries) |
| **Vector Search** | Native ChromaDB indexing | FAISS indices built per query |
| **Persistence** | ChromaDB + metadata JSON | Multiple JSON files |
| **Scalability** | High (persistent indices) | Limited (in-memory indices) |
| **Memory Usage** | Lower (persistent storage) | Higher (loads all data) |
| **Search Performance** | Optimized for large datasets | Good for small datasets |

### Selection Guidelines

**Use ChromaDB Backend when:**
- Deploying in production environments
- Handling large amounts of memory data
- Requiring persistent vector indices
- Need advanced vector search features
- Working with multiple concurrent users

**Use JSON + FAISS Backend when:**
- Developing locally or prototyping
- Working with small to medium datasets
- Minimal setup requirements
- Direct control over file structure preferred
- Offline or air-gapped environments

Sources: [memoryos-chromadb/storage_provider.py:11-15](), [memoryos-pypi/long_term.py:10-22]()

The choice of storage backend significantly impacts MemoryOS performance and deployment requirements, with ChromaDB providing enterprise-ready scalability and JSON + FAISS offering simplicity for smaller deployments.

---

# Page: Implementation Guide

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

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs.html](docs/docs.html)
- [docs/memoryos.png](docs/memoryos.png)
- [memoryos-chromadb/memoryos.py](memoryos-chromadb/memoryos.py)
- [memoryos-pypi/memoryos.py](memoryos-pypi/memoryos.py)

</details>



This document provides a comprehensive reference for all configuration parameters available in MemoryOS across its different deployment variants. It covers initialization parameters, capacity settings, thresholds, and model configurations that control the behavior of the memory management system.

For information about the underlying memory components that these parameters configure, see [Memory Components](#5). For deployment-specific setup instructions, see [Deployment Variants](#3).

## Overview

MemoryOS configuration is primarily handled through the `Memoryos` class constructor across all deployment variants. The system supports 13-14 configurable parameters that control memory capacities, processing thresholds, model selections, and storage behaviors. Configuration parameters are consistent across PyPI and ChromaDB variants, with the MCP variant inheriting these settings through JSON configuration files.

## Parameter Reference

The following table details all available configuration parameters supported by MemoryOS:

| Parameter | Type | Required | Default Value | Purpose |
|-----------|------|----------|---------------|---------|
| `user_id` | str | ✅ | - | Unique identifier for the user session |
| `openai_api_key` | str | ✅ | - | API key for LLM service access |
| `data_storage_path` | str | ✅ | - | Root directory for persistent data storage |
| `openai_base_url` | str | ❌ | `None` | Custom API endpoint URL |
| `assistant_id` | str | ❌ | `"default_assistant_profile"` | Identifier for assistant knowledge base |
| `short_term_capacity` | int | ❌ | `10` | Maximum QA pairs in short-term memory |
| `mid_term_capacity` | int | ❌ | `2000` | Maximum sessions in mid-term memory |
| `long_term_knowledge_capacity` | int | ❌ | `100` | Maximum knowledge entries in long-term memory |
| `retrieval_queue_capacity` | int | ❌ | `7` | Maximum retrieved items for response generation |
| `mid_term_heat_threshold` | float | ❌ | `5.0` | Heat threshold for profile/knowledge updates |
| `mid_term_similarity_threshold` | float | ❌ | `0.6` | Similarity threshold for session grouping |
| `llm_model` | str | ❌ | `"gpt-4o-mini"` | Language model for text generation |
| `embedding_model_name` | str | ❌ | `"all-MiniLM-L6-v2"` | Embedding model for semantic similarity |
| `embedding_model_kwargs` | dict | ❌ | `None` | Additional parameters for embedding models |

**Sources:** [docs/docs.html:524-631](), [memoryos-pypi/memoryos.py:30-44](), [memoryos-chromadb/memoryos.py:33-47]()

## Configuration Flow Architecture

```mermaid
graph TB
    subgraph "Configuration Input"
        ConstructorParams["Memoryos Constructor Parameters"]
        ConfigJSON["config.json (MCP variant)"]
    end
    
    subgraph "Core Configuration Processing"
        MemoryosClass["Memoryos.__init__()"]
        ClientInit["OpenAIClient initialization"]
        PathSetup["Data path setup"]
        EmbeddingDefaults["embedding_model_kwargs defaults"]
    end
    
    subgraph "Memory Component Configuration"
        STMConfig["ShortTermMemory(max_capacity=short_term_capacity)"]
        MTMConfig["MidTermMemory(max_capacity=mid_term_capacity)"]
        LTMConfig["LongTermMemory(knowledge_capacity=long_term_knowledge_capacity)"]
        UpdaterConfig["Updater(topic_similarity_threshold=mid_term_similarity_threshold)"]
        RetrieverConfig["Retriever(queue_capacity=retrieval_queue_capacity)"]
    end
    
    subgraph "Runtime Configuration Usage"
        HeatCheck["mid_term_heat_threshold triggers"]
        ModelSelection["llm_model for chat_completion"]
        EmbeddingOps["embedding_model_name for similarity"]
    end
    
    ConstructorParams --> MemoryosClass
    ConfigJSON --> MemoryosClass
    MemoryosClass --> ClientInit
    MemoryosClass --> PathSetup
    MemoryosClass --> EmbeddingDefaults
    MemoryosClass --> STMConfig
    MemoryosClass --> MTMConfig
    MemoryosClass --> LTMConfig
    MemoryosClass --> UpdaterConfig
    MemoryosClass --> RetrieverConfig
    MemoryosClass --> HeatCheck
    MemoryosClass --> ModelSelection
    MemoryosClass --> EmbeddingOps
```

**Sources:** [memoryos-pypi/memoryos.py:67-125](), [memoryos-chromadb/memoryos.py:70-131]()

## Deployment Variant Configurations

### PyPI Package Configuration

The PyPI variant uses direct constructor parameters with JSON file-based persistence:

```python
memo = Memoryos(
    user_id="demo_user",
    openai_api_key="YOUR_API_KEY",
    data_storage_path="./data",
    short_term_capacity=7,
    mid_term_heat_threshold=5.0,
    llm_model="gpt-4o-mini"
)
```

**Sources:** [memoryos-pypi/memoryos.py:29-44](), [docs/docs.html:398-409]()

### ChromaDB Enhanced Configuration

The ChromaDB variant includes additional vector database capabilities with `ChromaStorageProvider`:

```python
memoryos = Memoryos(
    user_id='travel_user_test',
    embedding_model_name='BAAI/bge-m3',
    mid_term_capacity=1000,
    mid_term_similarity_threshold=0.7,
    short_term_capacity=2
)
```

**Sources:** [memoryos-chromadb/memoryos.py:32-47](), [docs/docs.html:501-512]()

### MCP Server Configuration

The MCP variant uses JSON configuration files that map to the same underlying parameters:

```json
{
  "user_id": "user_identifier",
  "openai_api_key": "api_key_here",
  "openai_base_url": "https://api.openai.com/v1",
  "data_storage_path": "./memoryos_data",
  "assistant_id": "assistant_id",
  "llm_model": "gpt-4o-mini"
}
```

**Sources:** [docs/docs.html:450-457]()

## Smart Configuration Defaults

```mermaid
graph LR
    EmbeddingCheck{"embedding_model_name contains 'bge-m3'?"}
    SmartDefaults["embedding_model_kwargs = {'use_fp16': True}"]
    StandardDefaults["embedding_model_kwargs = {}"]
    UserProvided["Use provided embedding_model_kwargs"]
    
    EmbeddingCheck -->|Yes| SmartDefaults
    EmbeddingCheck -->|No| StandardDefaults
    UserProvided --> FinalConfig["Final Configuration"]
    SmartDefaults --> FinalConfig
    StandardDefaults --> FinalConfig
```

MemoryOS implements intelligent defaults for embedding model configurations. When using BGE-M3 models, the system automatically enables FP16 precision for improved performance.

**Sources:** [memoryos-pypi/memoryos.py:52-61](), [memoryos-chromadb/memoryos.py:56-64]()

## Configuration Impact on Memory Hierarchy

The configuration parameters directly influence the three-tier memory hierarchy behavior:

| Memory Tier | Configuration Parameters | Impact |
|-------------|-------------------------|---------|
| **Short-Term** | `short_term_capacity` | Controls QA pair buffer size before promotion |
| **Mid-Term** | `mid_term_capacity`<br/>`mid_term_heat_threshold`<br/>`mid_term_similarity_threshold` | Session storage limits<br/>Profile update triggers<br/>Session clustering behavior |
| **Long-Term** | `long_term_knowledge_capacity`<br/>`embedding_model_name` | Knowledge base size limits<br/>Semantic similarity calculations |
| **Retrieval** | `retrieval_queue_capacity` | Context size for response generation |

**Sources:** [memoryos-pypi/memoryos.py:86-122](), [memoryos-chromadb/memoryos.py:84-128]()

## Model and Service Configuration

### LLM Model Configuration

The `llm_model` parameter is used across multiple system components:

- Profile analysis in `_trigger_profile_and_knowledge_update_if_needed()`
- Knowledge extraction during mid-term memory processing  
- Response generation in `get_response()`
- Mid-term memory text processing

### Embedding Model Configuration

The `embedding_model_name` configures semantic similarity operations in:

- Mid-term memory session clustering
- Long-term knowledge similarity matching
- Context retrieval for response generation

**Sources:** [memoryos-pypi/memoryos.py:88-99](), [memoryos-chromadb/memoryos.py:88-103]()

## Heat Threshold Configuration

```mermaid
graph TD
    AddMemory["add_memory() called"]
    STMFull{"short_term_memory.is_full()"}
    ProcessToMTM["updater.process_short_term_to_mid_term()"]
    CheckHeat["_trigger_profile_and_knowledge_update_if_needed()"]
    GetTopHeat["heap[0] = (-H_segment, sid)"]
    CompareThreshold{"current_heat >= mid_term_heat_threshold"}
    TriggerAnalysis["Parallel LLM processing for profile/knowledge update"]
    NoAction["No profile update"]
    
    AddMemory --> STMFull
    STMFull -->|Yes| ProcessToMTM
    STMFull -->|No| CheckHeat
    ProcessToMTM --> CheckHeat
    CheckHeat --> GetTopHeat
    GetTopHeat --> CompareThreshold
    CompareThreshold -->|Yes| TriggerAnalysis
    CompareThreshold -->|No| NoAction
```

The `mid_term_heat_threshold` parameter controls when the system triggers expensive LLM-based profile and knowledge updates. Heat is calculated using visit frequency, interaction length, and recency factors.

**Sources:** [memoryos-pypi/memoryos.py:126-221](), [memoryos-chromadb/memoryos.py:138-235]()

## Best Practices

### Capacity Planning

- **Short-term capacity**: Keep between 7-15 for responsive interaction processing
- **Mid-term capacity**: Scale based on expected session volume (1000-5000 typical)
- **Long-term capacity**: Balance knowledge retention with retrieval performance (50-200 typical)

### Threshold Tuning

- **Heat threshold**: Lower values (3-5) for frequent updates, higher values (7-10) for computational efficiency
- **Similarity threshold**: Higher values (0.7-0.8) for stricter session grouping, lower values (0.5-0.6) for broader clustering

### Model Selection

- **LLM models**: Use `gpt-4o-mini` for cost efficiency, `gpt-4o` for enhanced reasoning
- **Embedding models**: `BAAI/bge-m3` for multilingual support, `all-MiniLM-L6-v2` for English-focused applications

**Sources:** [docs/docs.html:405-409](), [docs/docs.html:508-512]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [memoryos-chromadb/comprehensive_test.py](memoryos-chromadb/comprehensive_test.py)

</details>



This document explains the testing framework, comprehensive test scenarios, and validation approaches used to ensure MemoryOS components function correctly across all deployment variants. Testing covers memory hierarchy functionality, LLM integration, storage backends, and end-to-end conversation scenarios.

For configuration parameters used in testing, see [Configuration Reference](#7.1). For research benchmark results, see [Research Background](#8.1).

## Testing Architecture

The testing framework validates MemoryOS functionality through multiple layers, from unit tests of individual components to comprehensive end-to-end conversation scenarios.

### Test Framework Overview

```mermaid
graph TB
    subgraph "Test Categories"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        ComprehensiveTests["Comprehensive Tests"]
        BenchmarkTests["Benchmark Tests"]
    end
    
    subgraph "Core Components Under Test"
        MemoryosClass["Memoryos Class"]
        STMComponent["ShortTermMemory"]
        MTMComponent["MidTermMemory"]
        LTMComponent["LongTermMemory"]
        UpdaterModule["Updater"]
        RetrieverModule["Retriever"]
    end
    
    subgraph "Test Data and Scenarios"
        ConversationData["Conversation Datasets"]
        TestQueries["Test Query Sets"]
        ExpectedResults["Expected Results"]
        KeywordMatching["Keyword Matching"]
    end
    
    UnitTests --> STMComponent
    UnitTests --> MTMComponent
    UnitTests --> LTMComponent
    
    IntegrationTests --> UpdaterModule
    IntegrationTests --> RetrieverModule
    
    ComprehensiveTests --> MemoryosClass
    ComprehensiveTests --> ConversationData
    
    BenchmarkTests --> TestQueries
    BenchmarkTests --> ExpectedResults
    
    ConversationData --> KeywordMatching
    TestQueries --> KeywordMatching
```

Sources: [memoryos-chromadb/comprehensive_test.py:1-190]()

### Test Configuration Matrix

The testing framework validates functionality across different deployment variants and configuration parameters:

| Test Type | PyPI Variant | ChromaDB Variant | MCP Variant | Storage Backend |
|-----------|--------------|------------------|-------------|-----------------|
| Unit Tests | ✅ | ✅ | ✅ | JSON/ChromaDB |
| Integration Tests | ✅ | ✅ | ✅ | All Backends |
| Comprehensive Tests | ✅ | ✅ | ⚠️ | Backend-specific |
| Benchmark Tests | ✅ | ✅ | ✅ | All Backends |

Sources: [README.md:77-156]()

## Comprehensive Test Scenarios

### Travel Planning Test Suite

The primary comprehensive test validates memory system functionality through a complete travel planning conversation scenario with 30 rounds of interactions.

```mermaid
flowchart TD
    subgraph "Test Initialization"
        TestStart["Test Start"]
        MemoryosInit["Memoryos Instance Creation"]
        ConfigParams["Configuration Parameters"]
    end
    
    subgraph "Conversation Phase"
        BasicInfo["Basic Information (Rounds 1-10)"]
        ItineraryPlanning["Itinerary Planning (Rounds 11-20)"]
        DeepNeeds["Deep Preferences (Rounds 21-30)"]
    end
    
    subgraph "Memory Processing"
        AddMemoryCall["add_memory() calls"]
        MTMAnalysis["force_mid_term_analysis()"]
        HeatCalculation["Heat Threshold Triggering"]
    end
    
    subgraph "Validation Phase"
        QueryTesting["Test Query Execution"]
        KeywordValidation["Keyword Matching"]
        SuccessRateCalc["Success Rate Calculation"]
    end
    
    TestStart --> MemoryosInit
    MemoryosInit --> ConfigParams
    ConfigParams --> BasicInfo
    
    BasicInfo --> ItineraryPlanning
    ItineraryPlanning --> DeepNeeds
    
    DeepNeeds --> AddMemoryCall
    AddMemoryCall --> MTMAnalysis
    MTMAnalysis --> HeatCalculation
    
    HeatCalculation --> QueryTesting
    QueryTesting --> KeywordValidation
    KeywordValidation --> SuccessRateCalc
```

Sources: [memoryos-chromadb/comprehensive_test.py:35-89]()

### Test Data Structure

The comprehensive test uses structured conversation data that progresses through different complexity levels:

```mermaid
graph TB
    subgraph "Conversation Categories"
        Category1["Basic Information<br/>Name, Age, Profession"]
        Category2["Travel Preferences<br/>Destinations, Interests"]
        Category3["Specific Requirements<br/>Budget, Duration, Style"]
        Category4["Cultural Interests<br/>Activities, Experiences"]
        Category5["Personal Preferences<br/>Photography, Accommodation"]
    end
    
    subgraph "Expected Memory Storage"
        STMStorage["Short-Term Memory<br/>Recent QA pairs"]
        MTMStorage["Mid-Term Memory<br/>Session consolidation"]
        LTMStorage["Long-Term Memory<br/>User profile extraction"]
    end
    
    Category1 --> STMStorage
    Category2 --> STMStorage
    Category3 --> MTMStorage
    Category4 --> MTMStorage
    Category5 --> LTMStorage
```

Sources: [memoryos-chromadb/comprehensive_test.py:38-74]()

## Validation Methodologies

### Keyword-Based Validation

The testing framework uses keyword matching to validate memory recall accuracy:

```mermaid
graph TB
    subgraph "Test Query Definition"
        TestQuery["Test Query"]
        ExpectedKeywords["Expected Keywords List"]
        Description["Test Description"]
    end
    
    subgraph "Response Processing"
        GetResponse["get_response() call"]
        ResponseText["AI Response Text"]
        TextNormalization["Text Normalization"]
    end
    
    subgraph "Validation Logic"
        KeywordMatching["Keyword Matching"]
        FoundKeywords["Found Keywords"]
        MissingKeywords["Missing Keywords"]
        ScoreCalculation["Score Calculation"]
    end
    
    subgraph "Result Classification"
        PassThreshold["Pass Threshold (50%)"]
        TestResult["Test Result (PASS/FAIL)"]
        SuccessRate["Overall Success Rate"]
    end
    
    TestQuery --> GetResponse
    ExpectedKeywords --> KeywordMatching
    
    GetResponse --> ResponseText
    ResponseText --> TextNormalization
    TextNormalization --> KeywordMatching
    
    KeywordMatching --> FoundKeywords
    KeywordMatching --> MissingKeywords
    
    FoundKeywords --> ScoreCalculation
    MissingKeywords --> ScoreCalculation
    
    ScoreCalculation --> PassThreshold
    PassThreshold --> TestResult
    TestResult --> SuccessRate
```

Sources: [memoryos-chromadb/comprehensive_test.py:127-161]()

### Test Query Categories

The validation framework includes three primary test query categories:

| Query Type | Example Query | Expected Keywords | Purpose |
|------------|---------------|-------------------|---------|
| Basic Information | "What's my name and profession?" | ["Emily", "graphic designer"] | User identity recall |
| Travel Preferences | "Where do I want to travel?" | ["Japan", "Kyoto", "historical"] | Preference extraction |
| Interest Mapping | "What are my hobbies?" | ["photography", "cultural"] | Interest identification |

Sources: [memoryos-chromadb/comprehensive_test.py:97-113]()

## Performance Evaluation

### Success Rate Calculation

The testing framework calculates performance metrics based on keyword matching accuracy:

```mermaid
graph LR
    subgraph "Individual Test Scoring"
        KeywordMatch["Keyword Match Rate"]
        PassFail["Pass/Fail (≥50%)"]
        TestScore["Test Score (0 or 1)"]
    end
    
    subgraph "Overall Performance"
        TotalScore["Total Score Sum"]
        MaxScore["Maximum Possible Score"]
        SuccessRate["Success Rate (%)"]
    end
    
    subgraph "Performance Classification"
        Excellent["≥70% Excellent"]
        Good["≥50% Good"]
        NeedsImprovement["<50% Needs Improvement"]
    end
    
    KeywordMatch --> PassFail
    PassFail --> TestScore
    TestScore --> TotalScore
    
    TotalScore --> SuccessRate
    MaxScore --> SuccessRate
    
    SuccessRate --> Excellent
    SuccessRate --> Good
    SuccessRate --> NeedsImprovement
```

Sources: [memoryos-chromadb/comprehensive_test.py:144-183]()

### Heat Threshold Monitoring

The testing framework monitors memory system heat calculations during conversation processing:

```python
# Heat monitoring during conversation addition
sessions = memoryos.mid_term_memory.sessions
if sessions:
    max_heat = max(session.get('H_segment', 0) for session in sessions.values())
    print(f"Current max heat: {max_heat:.2f}")
```

Sources: [memoryos-chromadb/comprehensive_test.py:83-86]()

## Integration Testing

### MCP Server Testing

The MCP variant includes comprehensive testing of tool integration:

```mermaid
graph TB
    subgraph "MCP Tool Testing"
        AddMemoryTool["add_memory tool"]
        RetrieveMemoryTool["retrieve_memory tool"]
        GetUserProfileTool["get_user_profile tool"]
    end
    
    subgraph "Test Execution"
        ServerStart["MCP Server Start"]
        ToolInvocation["Tool Invocation"]
        ResponseValidation["Response Validation"]
    end
    
    subgraph "Integration Points"
        MemoryosCore["Memoryos Core Instance"]
        StorageBackend["Storage Backend"]
        LLMProvider["LLM Provider"]
    end
    
    AddMemoryTool --> ToolInvocation
    RetrieveMemoryTool --> ToolInvocation
    GetUserProfileTool --> ToolInvocation
    
    ToolInvocation --> MemoryosCore
    MemoryosCore --> StorageBackend
    MemoryosCore --> LLMProvider
    
    ServerStart --> ResponseValidation
```

Sources: [README.md:312-350]()

### Storage Backend Validation

Each deployment variant validates its specific storage backend functionality:

| Variant | Storage Type | Test Focus | Validation Method |
|---------|-------------|------------|-------------------|
| PyPI | JSON Files | File persistence | File system checks |
| ChromaDB | Vector Database | Vector operations | Similarity queries |
| MCP | Configurable | Multi-backend | Backend-specific tests |

Sources: [README.md:355-382]()

## Test Configuration Parameters

### Comprehensive Test Configuration

The test suite uses specific configuration parameters to ensure consistent testing conditions:

```python
memoryos = Memoryos(
    user_id='travel_user_test',
    data_storage_path='./comprehensive_test_data',
    assistant_id='travel_assistant',
    embedding_model_name='BAAI/bge-m3',
    mid_term_capacity=1000,
    mid_term_heat_threshold=12.0,
    mid_term_similarity_threshold=0.7,
    short_term_capacity=2,
    llm_model='gpt-4.1-mini'
)
```

Sources: [memoryos-chromadb/comprehensive_test.py:21-33]()

### Test Environment Setup

The testing framework requires specific environment setup for different variants:

- **Development Environment**: Local testing with JSON storage
- **Vector Database Testing**: ChromaDB backend validation
- **Production Testing**: MCP server integration testing
- **Benchmark Testing**: Performance evaluation setup

Sources: [memoryos-chromadb/comprehensive_test.py:1-11](), [README.md:324-350]()

---

# Page: Development and Research

# Development and Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an overview of development resources and research foundations for MemoryOS contributors and researchers. It covers the research background that motivates the system design, development environment setup, and contribution guidelines.

For detailed research background including theoretical foundations and benchmark results, see [Research Background](#8.1). For specific contributing guidelines and development setup instructions, see [Contributing](#8.2).

## Research Foundation

MemoryOS is built on solid academic research published in the paper "Memory OS of AI Agent" and demonstrates significant performance improvements on established benchmarks. The system achieves state-of-the-art results in long-term memory management tasks.

### Performance Benchmarks

The system has been extensively evaluated on the LoCoMo (Long-term Conversational Memory) benchmark, demonstrating substantial improvements over existing approaches:

| Metric | Improvement | Baseline Comparison |
|--------|-------------|-------------------|
| F1 Score | +49.11% | State-of-the-art methods |
| BLEU-1 Score | +46.18% | State-of-the-art methods |

### Academic Foundation

The research is conducted by the BaiJia AI team under Associate Professor Bai Ting at Beijing University of Posts and Telecommunications. The work focuses on creating emotionally rich and super-memory capabilities for AI agents through hierarchical memory management.

**Research Architecture Overview**

```mermaid
graph TB
    subgraph "Research_Foundation"
        Paper["Memory OS of AI Agent<br/>arxiv.org/abs/2506.06326"]
        LoCoMo["LoCoMo Benchmark<br/>Long-term Conversational Memory"]
        BUPT["Beijing University of Posts<br/>and Telecommunications"]
    end
    
    subgraph "Evaluation_Pipeline"
        EvalMain["eval/main_loco_parse.py"]
        EvalScript["eval/evalution_loco.py"]
        Reproduce["Reproduction Scripts"]
    end
    
    subgraph "Performance_Metrics"
        F1["F1 Score: +49.11%"]
        BLEU["BLEU-1: +46.18%"]
        Comparison["vs SOTA methods"]
    end
    
    Paper --> LoCoMo
    BUPT --> Paper
    LoCoMo --> EvalMain
    EvalMain --> EvalScript
    EvalScript --> F1
    EvalScript --> BLEU
    F1 --> Comparison
    BLEU --> Comparison
```

*Sources: [README.md:25-25](), [README.md:38-39](), [README.md:404-410](), [README.md:437-447]()*

## Development Environment Setup

MemoryOS supports multiple development approaches across three primary deployment variants, each with specific setup requirements and use cases.

### Development Variants

```mermaid
graph TB
    subgraph "Development_Variants"
        PyPI["memoryos-pypi<br/>Core Implementation"]
        ChromaDB["memoryos-chromadb<br/>Vector Enhanced"]
        MCP["memoryos-mcp<br/>Multi-Client Protocol"]
    end
    
    subgraph "Setup_Requirements"
        Python["Python >= 3.10"]
        Conda["conda create -n MemoryOS"]
        Git["git clone"]
        Docker["Docker Support"]
    end
    
    subgraph "Installation_Methods"
        PyPIInstall["pip install memoryos-pro"]
        SourceInstall["git clone + pip install -r"]
        DockerPull["docker pull ghcr.io/bai-lab/memoryos"]
        DockerBuild["docker build -t memoryos"]
    end
    
    Python --> PyPI
    Python --> ChromaDB
    Python --> MCP
    Conda --> Python
    
    PyPIInstall --> PyPI
    SourceInstall --> PyPI
    SourceInstall --> ChromaDB
    SourceInstall --> MCP
    DockerPull --> Docker
    DockerBuild --> Docker
```

*Sources: [README.md:227-245](), [README.md:358-381](), [README.md:324-350](), [README.md:382-402]()*

### Core Development Dependencies

Each variant has specific dependency requirements managed through `requirements.txt` files:

| Variant | Location | Key Dependencies | Test Command |
|---------|----------|------------------|--------------|
| PyPI | `memoryos-pypi/` | Core MemoryOS, OpenAI client | Basic usage examples |
| ChromaDB | `memoryos-chromadb/` | ChromaDB, vector embeddings | `python3 comprehensive_test.py` |
| MCP | `memoryos-mcp/` | MCP protocol, server components | `python test_comprehensive.py` |

## Code Entity Mapping

The following diagram maps high-level system concepts to actual code entities that developers will encounter:

```mermaid
graph TB
    subgraph "Core_Classes"
        MemoryosClass["Memoryos<br/>memoryos/memoryos.py"]
        STMClass["ShortTermMemory<br/>memoryos/short_term.py"]
        MTMClass["MidTermMemory<br/>memoryos/mid_term.py"]
        LTMClass["LongTermMemory<br/>memoryos/long_term.py"]
    end
    
    subgraph "Processing_Modules"
        UpdaterClass["Updater<br/>memoryos/updater.py"]
        RetrieverClass["Retriever<br/>memoryos/retriever.py"]
        PromptsModule["prompts<br/>memoryos/prompts.py"]
        UtilsModule["utils<br/>memoryos/utils.py"]
    end
    
    subgraph "MCP_Components"
        MCPServer["server_new.py<br/>memoryos-mcp/"]
        MCPConfig["config.json<br/>memoryos-mcp/"]
        MCPTools["add_memory, retrieve_memory<br/>get_user_profile"]
    end
    
    subgraph "Test_Framework"
        PyPITest["memoryos-pypi examples"]
        ChromaTest["comprehensive_test.py<br/>memoryos-chromadb/"]
        MCPTest["test_comprehensive.py<br/>memoryos-mcp/"]
    end
    
    MemoryosClass --> STMClass
    MemoryosClass --> MTMClass
    MemoryosClass --> LTMClass
    MemoryosClass --> UpdaterClass
    MemoryosClass --> RetrieverClass
    
    UpdaterClass --> PromptsModule
    RetrieverClass --> UtilsModule
    
    MCPServer --> MemoryosClass
    MCPServer --> MCPConfig
    MCPServer --> MCPTools
    
    PyPITest --> MemoryosClass
    ChromaTest --> MemoryosClass
    MCPTest --> MCPServer
```

*Sources: [README.md:191-203](), [README.md:312-322](), [README.md:343-350](), [README.md:365-379]()*

## Licensing and Legal Framework

MemoryOS is released under the Apache License 2.0, providing broad permissions for use, modification, and distribution while maintaining attribution requirements.

### License Key Points

- **License**: Apache License 2.0
- **Copyright**: [2025] [BAITING]
- **Permissions**: Commercial use, modification, distribution, patent use
- **Requirements**: License inclusion, state changes, attribution preservation
- **File**: [LICENSE:1-202]()

### Project Disclaimer

The project explicitly distinguishes itself from other similarly named projects and clarifies its academic research purpose under the BaiJia AI team.

*Sources: [LICENSE:1-202](), [README.md:473-475]()*

## Community and Collaboration

MemoryOS maintains active community engagement through multiple channels and welcomes contributions from researchers and developers.

### Communication Channels

| Platform | Purpose | Link/Contact |
|----------|---------|--------------|
| Discord | Community discussion | `discord.gg/SqVj7QvZ` |
| WeChat | Chinese community | QR codes in README |
| Email | Research collaboration | `baiting@bupt.edu.cn` |
| GitHub | Issue tracking | Repository issues |

### Current Development Focus

The development roadmap includes several key areas:

- **Integrated Benchmarks**: Standardized benchmark suite with cross-model comparison
- **Memory Exchange**: Enabling seamless memory integration across diverse systems
- **Cross-Model Support**: Extended LLM provider compatibility

*Sources: [README.md:456-467](), [README.md:415-424]()*

## Next Steps

For researchers interested in the theoretical foundations and benchmark details, proceed to [Research Background](#8.1). Developers ready to contribute should review the [Contributing](#8.2) guidelines for setup instructions and submission processes.

The development environment supports multiple pathways depending on your specific use case, from direct PyPI integration to advanced vector database deployments and multi-client protocol servers.

---

# Page: Research Background

# Research Background

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/docs.html](docs/docs.html)
- [docs/memoryos.png](docs/memoryos.png)

</details>



## Purpose and Scope

This document explains the theoretical foundations, research motivations, and empirical validation behind MemoryOS. It covers the academic background that informed the system design, the benchmark methodology used for evaluation, and the research results demonstrating MemoryOS's effectiveness in long-term memory management for AI agents.

For implementation details of the core architecture, see [Core Architecture](#4). For testing frameworks and validation approaches, see [Testing and Validation](#7.2).

## Research Motivation

MemoryOS addresses a critical limitation in current AI agent systems: the lack of persistent, hierarchical memory management. Traditional conversational AI systems typically operate with limited context windows and no mechanism for retaining long-term user knowledge or preferences across sessions.

The research team identified three key challenges in existing memory systems:
- **Context Window Limitations**: Most LLMs have fixed context limits that prevent retention of extended conversation histories
- **Lack of Memory Hierarchy**: Existing systems treat all memories equally, without prioritization or natural forgetting mechanisms  
- **No Persistent User Modeling**: Current systems cannot build and maintain evolving user profiles over time

Sources: [README.md:25-25](), [README.md:434-447]()

## Theoretical Foundations

### Operating System Memory Management Inspiration

MemoryOS draws inspiration from memory management principles in operating systems, implementing a hierarchical storage architecture that mirrors how computer systems manage memory across different storage tiers.

```mermaid
graph TB
    subgraph "OS Memory Management"
        CPU_Cache["CPU Cache<br/>Fast Access<br/>Limited Capacity"]
        RAM["RAM<br/>Main Memory<br/>Moderate Capacity"]
        Disk["Disk Storage<br/>Persistent<br/>Large Capacity"]
    end
    
    subgraph "MemoryOS Architecture"
        STM["ShortTermMemory<br/>Recent Interactions<br/>Capacity: ~10"]
        MTM["MidTermMemory<br/>Session Memory<br/>Capacity: ~2000"]
        LTM["LongTermMemory<br/>User Profiles<br/>Capacity: ~100"]
    end
    
    CPU_Cache -.->|"Inspiration"| STM
    RAM -.->|"Inspiration"| MTM
    Disk -.->|"Inspiration"| LTM
    
    STM -->|"Capacity Overflow"| MTM
    MTM -->|"Heat Threshold"| LTM
```

**Theoretical Foundations of Memory Hierarchy**

The system implements four core processing modules that manage data flow between memory tiers:

```mermaid
graph LR
    Storage["Storage Module<br/>memoryos.py:Memoryos"]
    Updating["Updating Module<br/>updater.py:Updater"]
    Retrieval["Retrieval Module<br/>retriever.py:Retriever"]
    Generation["Generation Module<br/>utils.py:OpenAIClient"]
    
    Storage <--> Updating
    Updating <--> Retrieval
    Retrieval <--> Generation
    Generation --> Storage
```

Sources: [README.md:186-188](), [README.md:192-203]()

### Heat-Based Memory Promotion

MemoryOS introduces a novel "heat" metric for memory promotion between tiers. This mechanism ensures that frequently accessed and contextually relevant memories are promoted to higher memory tiers.

The heat calculation incorporates three factors:
- **N_visit**: Number of times a memory segment has been accessed
- **L_interaction**: Length of the interaction (longer conversations have higher heat)
- **R_recency**: Recency factor that decays over time

```mermaid
graph TD
    Input["User Input + Agent Response"]
    STM_Check{"`STM at capacity?`"}
    Heat_Calc["Heat Calculation<br/>N_visit + L_interaction + R_recency"]
    Heat_Threshold{"`Heat > Threshold?`"}
    LLM_Analysis["Parallel LLM Processing<br/>Profile + Knowledge Extraction"]
    
    Input --> STM_Check
    STM_Check -->|"Yes"| Heat_Calc
    Heat_Calc --> Heat_Threshold
    Heat_Threshold -->|"Yes"| LLM_Analysis
    LLM_Analysis --> LTM["LongTermMemory Update"]
```

Sources: [memoryos-pypi/memoryos/updater.py](), [memoryos-pypi/memoryos/mid_term.py]()

## Benchmark Methodology

### LoCoMo Benchmark Evaluation

MemoryOS was evaluated on the LoCoMo (Long-term Conversational Memory) benchmark, which tests an AI agent's ability to maintain coherent conversations over extended periods while retaining user-specific information.

**Evaluation Metrics**:
- **F1 Score**: Measures precision and recall of relevant memory retrieval
- **BLEU-1 Score**: Evaluates the quality of generated responses based on reference responses

**Experimental Setup**:
The evaluation framework compares MemoryOS against baseline systems without hierarchical memory management.

```mermaid
graph TB
    Dataset["LoCoMo Dataset<br/>Multi-session Conversations"]
    Baseline["Baseline System<br/>No Memory Hierarchy"]
    MemoryOS_System["MemoryOS<br/>Full Memory Stack"]
    
    Dataset --> Baseline
    Dataset --> MemoryOS_System
    
    Baseline --> F1_Base["F1: Baseline Score"]
    Baseline --> BLEU_Base["BLEU-1: Baseline Score"]
    
    MemoryOS_System --> F1_Memo["F1: +49.11% improvement"]
    MemoryOS_System --> BLEU_Memo["BLEU-1: +46.18% improvement"]
```

Sources: [README.md:25-25](), [README.md:38-39](), [eval/main_loco_parse.py](), [eval/evalution_loco.py]()

## Research Results

### Performance Improvements

MemoryOS achieved significant improvements over baseline systems:

| Metric | Improvement | Significance |
|--------|-------------|--------------|
| F1 Score | +49.11% | Memory retrieval precision and recall |
| BLEU-1 Score | +46.18% | Response generation quality |

These results demonstrate MemoryOS's effectiveness in:
1. **Accurate Memory Retrieval**: The F1 improvement shows better identification of relevant historical context
2. **Coherent Response Generation**: The BLEU-1 improvement indicates more contextually appropriate responses
3. **Long-term Consistency**: Maintained performance across extended conversation sessions

Sources: [README.md:25-25](), [README.md:38-39]()

### Ablation Studies

The research included ablation studies examining the contribution of individual components:

```mermaid
graph TB
    FullSystem["Full MemoryOS<br/>STM + MTM + LTM + Heat"]
    NoHeat["Without Heat Mechanism<br/>STM + MTM + LTM"]
    NoLTM["Without Long-term Memory<br/>STM + MTM Only"]
    NoHierarchy["No Memory Hierarchy<br/>Flat Memory Structure"]
    
    FullSystem -->|"Best Performance"| Results["F1: +49.11%<br/>BLEU-1: +46.18%"]
    NoHeat -->|"Reduced Performance"| Results2["Performance Drop"]
    NoLTM -->|"Limited Context"| Results3["Context Loss"]
    NoHierarchy -->|"Baseline"| Results4["Original Performance"]
```

Sources: [README.md:404-410]()

## Reproducibility

### Evaluation Framework

The research results can be reproduced using the provided evaluation scripts:

**Configuration Requirements**:
- API keys for LLM providers (OpenAI, Anthropic, etc.)
- LoCoMo dataset access
- Python environment with dependencies

**Reproduction Steps**:
```bash
cd eval
# Configure API keys in the code
python3 main_loco_parse.py
python3 evalution_loco.py
```

### Research Infrastructure

The evaluation infrastructure supports multiple LLM providers and embedding models:

| Component | Supported Models |
|-----------|------------------|
| LLM Providers | OpenAI GPT, Anthropic Claude, Deepseek-R1, Qwen3 |
| Embedding Models | BGE-M3, Qwen3-Embedding-0.6B, MiniLM-L6-v2 |
| Vector Stores | ChromaDB, FAISS |

Sources: [README.md:404-410](), [README.md:113-156]()

## Academic Impact

### Publication Details

The research was published as:

**Citation**:
```bibtex
@misc{kang2025memoryosaiagent,
      title={Memory OS of AI Agent}, 
      author={Jiazheng Kang and Mingming Ji and Zhe Zhao and Ting Bai},
      year={2025},
      eprint={2506.06326},
      archivePrefix={arXiv},
      primaryClass={cs.AI},
      url={https://arxiv.org/abs/2506.06326}, 
}
```

**Research Team**: BaiJia AI team, Beijing University of Posts and Telecommunications, led by Associate Professor Bai Ting.

### Research Contributions

The key research contributions include:

1. **Hierarchical Memory Architecture**: Novel application of OS memory management principles to AI agent memory
2. **Heat-based Promotion Mechanism**: Dynamic memory tier promotion based on usage patterns
3. **Empirical Validation**: Comprehensive benchmark evaluation demonstrating significant performance improvements
4. **Open Source Implementation**: Complete system implementation available for research reproducibility

Sources: [README.md:434-447](), [README.md:456-461]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [memoryos-chromadb/requirements.txt](memoryos-chromadb/requirements.txt)
- [memoryos-pypi/requirements.txt](memoryos-pypi/requirements.txt)

</details>



This document provides guidance for developers who want to contribute to the MemoryOS project. It covers licensing, development setup, project structure, and contribution workflows across all deployment variants.

For information about the different deployment options, see [PyPI Package](#3.1), [ChromaDB Enhanced](#3.2), and [MCP Server](#3.3). For configuration details, see [Configuration Reference](#7.1). For testing information, see [Testing and Validation](#7.2).

## License and Legal Information

MemoryOS is released under the Apache License 2.0, which permits both commercial and non-commercial use, modification, and distribution. All contributions must be submitted under the same license terms.

The project copyright is held by BAITING (2025) as specified in [LICENSE:189](). Contributors retain copyright to their individual contributions while granting the necessary rights for inclusion in the project under Apache 2.0 terms.

**Key License Requirements:**
- Include the Apache 2.0 license notice in derivative works
- Mark modified files with change notices
- Preserve copyright, patent, and attribution notices
- Include a copy of the license with distributions

Sources: [LICENSE:1-202]()

## Development Environment Setup

The MemoryOS project consists of three main deployment variants, each with specific development requirements and dependencies.

### Core Dependencies

All variants share common dependencies for machine learning and embedding functionality:

| Component | Version | Purpose |
|-----------|---------|---------|
| `numpy` | 1.24.* | Scientific computing foundation |
| `sentence-transformers` | 5.0.0 (PyPI) / latest (ChromaDB) | Embedding model support |
| `transformers` | >=4.51.0 | Advanced ML model compatibility |
| `FlagEmbedding` | >=1.2.9 | BGE-M3 model support |
| `openai` | latest | LLM API integration |
| `python-dotenv` | >=0.19.0,<2.0.0 | Environment configuration |

### Variant-Specific Dependencies

**PyPI Variant** ([memoryos-pypi/requirements.txt:1-24]()):
- `faiss-gpu>=1.7.0,<2.0.0` - Vector similarity search
- `httpx[socks]` - HTTP client with proxy support

**ChromaDB Variant** ([memoryos-chromadb/requirements.txt:1-25]()):
- `chromadb==0.4.24` - Vector database backend
- Enhanced testing dependencies (commented)

Sources: [memoryos-pypi/requirements.txt:1-24](), [memoryos-chromadb/requirements.txt:1-25]()

## Project Architecture for Contributors

Understanding the project structure is essential for making meaningful contributions across the three deployment variants.

### Deployment Variants Structure

```mermaid
graph TB
    subgraph "MemoryOS Repository Structure"
        subgraph "memoryos-pypi"
            PYPI_Core["Memoryos Class"]
            PYPI_Storage["JSON Storage"]
            PYPI_Memory["STM/MTM/LTM Classes"]
            PYPI_Utils["OpenAIClient, utils.py"]
        end
        
        subgraph "memoryos-chromadb" 
            CHROMA_Core["Memoryos Class"]
            CHROMA_Storage["ChromaStorageProvider"]
            CHROMA_Memory["Enhanced Memory Classes"]
            CHROMA_Utils["utils.py, prompts.py"]
            CHROMA_Tests["Comprehensive test suite"]
        end
        
        subgraph "memoryos-mcp"
            MCP_Server["mcp_server.py"]
            MCP_Tools["add_memory, retrieve_memory tools"]
            MCP_Core["Core MemoryOS integration"]
        end
        
        subgraph "Shared Resources"
            LICENSE_File["LICENSE"]
            REQ_Files["requirements.txt files"]
        end
    end
    
    PYPI_Core -.-> CHROMA_Core
    CHROMA_Core -.-> MCP_Core
    
    LICENSE_File --> PYPI_Core
    LICENSE_File --> CHROMA_Core
    LICENSE_File --> MCP_Server
    
    REQ_Files --> PYPI_Core
    REQ_Files --> CHROMA_Core
```

### Core Component Dependencies

```mermaid
graph TB
    subgraph "Development Dependencies Flow"
        subgraph "Base Layer"
            numpy["numpy==1.24.*"]
            transformers["transformers>=4.51.0"]
            typing_ext["typing-extensions>=4.0.0"]
        end
        
        subgraph "ML/Embedding Layer"
            sentence_trans["sentence-transformers"]
            flag_embed["FlagEmbedding>=1.2.9"]
            regex["regex>=2022.1.18"]
        end
        
        subgraph "Storage Backends"
            faiss["faiss-gpu>=1.7.0"]
            chromadb["chromadb==0.4.24"]
        end
        
        subgraph "Integration Layer"
            openai["openai"]
            httpx["httpx[socks]"]
            flask["flask>=2.0.0"]
            dotenv["python-dotenv"]
        end
        
        subgraph "Development Tools"
            pytest_commented["# pytest>=7.0.0"]
            pytest_async["# pytest-asyncio>=0.20.0"]
        end
    end
    
    sentence_trans --> transformers
    flag_embed --> transformers
    sentence_trans --> numpy
    
    faiss --> numpy
    chromadb --> numpy
    
    flask --> typing_ext
    openai --> httpx
```

Sources: [memoryos-pypi/requirements.txt:1-24](), [memoryos-chromadb/requirements.txt:1-25]()

## Development Workflow

Contributors should follow this structured approach to ensure compatibility across all deployment variants.

### Setting Up Development Environment

1. **Clone the Repository**
   ```bash
   git clone https://github.com/BAI-LAB/MemoryOS
   cd MemoryOS
   ```

2. **Choose Development Variant**
   - For core functionality: Start with `memoryos-pypi/`
   - For vector database features: Work in `memoryos-chromadb/`
   - For MCP integration: Focus on `memoryos-mcp/`

3. **Install Dependencies**
   ```bash
   # For PyPI variant
   cd memoryos-pypi && pip install -r requirements.txt
   
   # For ChromaDB variant  
   cd memoryos-chromadb && pip install -r requirements.txt
   ```

### Code Organization Standards

**Memory Components**: Each variant implements the same core classes:
- `ShortTermMemory` - Recent interaction buffer
- `MidTermMemory` - Session-based storage with heat scoring
- `LongTermMemory` - Persistent user profiles and knowledge

**Utility Modules**: Common functionality in `utils.py`:
- `OpenAIClient` for LLM integration
- Embedding utilities for vector operations
- Helper functions for data processing

**Testing Structure**: The ChromaDB variant includes the most comprehensive test suite, which should serve as the testing standard for new features.

Sources: [memoryos-pypi/requirements.txt:18-20](), [memoryos-chromadb/requirements.txt:18-21]()

## Contribution Guidelines

### Code Style and Standards

**Dependency Management**: 
- Pin specific versions for stability (e.g., `numpy==1.24.*`)
- Use version ranges for compatibility (e.g., `>=4.51.0`)
- Comment optional development dependencies as shown in requirements files

**Cross-Variant Compatibility**:
- Ensure new features work across PyPI and ChromaDB variants
- Test MCP integration when adding new memory operations
- Maintain consistent API interfaces between variants

### Development Dependencies

The project uses commented development dependencies that can be enabled for testing:

```python
# Development and testing (optional)
# pytest>=7.0.0,<8.0.0
# pytest-asyncio>=0.20.0,<1.0.0
```

To enable testing dependencies:
1. Uncomment the pytest lines in `requirements.txt`
2. Install with `pip install -r requirements.txt`
3. Run tests with `pytest`

### Submission Process

1. **Feature Development**:
   - Create feature branch from main
   - Implement changes in appropriate variant(s)
   - Ensure cross-variant compatibility
   - Add tests following existing patterns

2. **Testing Requirements**:
   - Test against all supported Python versions
   - Validate embedding model compatibility
   - Verify LLM integration functionality
   - Test memory promotion and retrieval logic

3. **Documentation Updates**:
   - Update relevant wiki sections
   - Include code examples in documentation
   - Document any new configuration parameters

4. **Pull Request Submission**:
   - Include clear description of changes
   - Reference any related issues
   - Ensure all tests pass
   - Follow Apache 2.0 license requirements

Sources: [LICENSE:130-135](), [memoryos-pypi/requirements.txt:18-20](), [memoryos-chromadb/requirements.txt:18-21]()

## Support and Community

For development questions and discussions:
- Review existing issues and pull requests
- Follow the Apache 2.0 license terms for all contributions
- Ensure compatibility across deployment variants
- Maintain backward compatibility when possible

Contributors are encouraged to start with the ChromaDB variant for development as it includes the most comprehensive testing infrastructure and represents the full feature set of the MemoryOS system.

Sources: [LICENSE:1-202](), [memoryos-chromadb/requirements.txt:1-25]()
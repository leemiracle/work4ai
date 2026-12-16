<!-- source: DeepWiki mcp.deepwiki.com · repo BAI-LAB/MemoryOS · page 2 Getting Started · fetched 2026-11-16 -->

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


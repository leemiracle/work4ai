<!-- source: DeepWiki mcp.deepwiki.com · repo BAI-LAB/MemoryOS · page 3 Deployment Variants · fetched 2026-11-16 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo BAI-LAB/MemoryOS · page 8 Development and Research · fetched 2026-11-16 -->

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


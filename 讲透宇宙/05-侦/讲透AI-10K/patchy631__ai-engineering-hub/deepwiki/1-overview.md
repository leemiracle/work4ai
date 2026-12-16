<!-- source: DeepWiki mcp.deepwiki.com · repo patchy631/ai-engineering-hub · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

The AI Engineering Hub is a comprehensive collection of production-ready AI engineering implementations and educational resources covering Retrieval-Augmented Generation (RAG) systems, multi-agent workflows, model evaluation frameworks, and specialized AI applications. This repository serves as both a learning resource and a reference implementation for modern AI engineering patterns.

This overview covers the high-level architecture, system organization, and core patterns used throughout the codebase. For specific implementation details of individual systems, refer to their respective sections: RAG Systems ([#2](#2)), Multi-Agent Systems ([#4](#4)), MCP Protocol Systems ([#5](#5)), and other specialized applications.

**Sources:** [README.md:13-23]()

## Repository Structure and System Categories

The repository is organized into distinct categories based on AI engineering patterns and use cases:

| Category | Systems | Primary Technologies | Use Cases |
|----------|---------|---------------------|-----------|
| **RAG Systems** | RAG-SQL Router, Chat with Code, Corrective RAG, Document RAG | LlamaIndex, Milvus, Qdrant, Cleanlab Codex | Document interaction, code analysis, hybrid query processing |
| **Model Evaluation** | GPT-OSS vs Qwen3, Code Model Comparison | Opik, OpenRouter, custom metrics | Model benchmarking, reasoning evaluation |
| **Multi-Agent** | Financial Analysis, Content Creation, Web Browsing | CrewAI, Stagehand, browser automation | Complex task orchestration, domain-specific workflows |
| **MCP Protocol** | KitOps, SDV, Audio Analysis | MCP servers, AssemblyAI, ModelKit | Tool integration, data generation, audio processing |
| **Multimodal** | OCR, Voice RAG, Local Chat | Llama 3.2 Vision, Gemma-3, speech processing | Vision tasks, conversational AI, document extraction |

**Sources:** [README.md:16-22]()

## High-Level System Architecture

### Core Processing Patterns

```mermaid
graph TB
    subgraph "Input Layer"
        UI["User Interfaces"]
        FILES["Document Files"]
        VOICE["Audio Input"]
        CODE["Code Repositories"]
    end
    
    subgraph "Processing Layer"
        subgraph "RAG Pattern"
            INGEST["Document Ingestion"]
            EMBED["Embedding Generation"]
            VECTOR_STORE["Vector Storage"]
            RETRIEVE["Similarity Retrieval"]
        end
        
        subgraph "Agent Pattern"
            PLAN["Task Planning"]
            TOOL_EXEC["Tool Execution"]
            MEMORY_UPDATE["Memory Update"]
        end
        
        subgraph "Validation Pattern"
            INITIAL_GEN["Initial Generation"]
            VALIDATION["Quality Validation"]
            CORRECTION["Error Correction"]
        end
    end
    
    subgraph "Integration Layer"
        MCP_PROTOCOL["MCP Protocol"]
        CREWAI_FLOWS["CrewAI Flows"]
        LLAMA_INDEX["LlamaIndex"]
        CLEANLAB["Cleanlab Codex"]
    end
    
    subgraph "Output Layer"
        RESPONSES["Text Responses"]
        CODE_GEN["Generated Code"]
        REPORTS["Analysis Reports"]
        MEDIA_CONTENT["Social Media Posts"]
    end
    
    UI --> INGEST
    FILES --> INGEST
    VOICE --> INGEST
    CODE --> INGEST
    
    INGEST --> EMBED
    EMBED --> VECTOR_STORE
    VECTOR_STORE --> RETRIEVE
    
    PLAN --> TOOL_EXEC
    TOOL_EXEC --> MEMORY_UPDATE
    
    INITIAL_GEN --> VALIDATION
    VALIDATION --> CORRECTION
    
    RETRIEVE --> LLAMA_INDEX
    MEMORY_UPDATE --> CREWAI_FLOWS
    VALIDATION --> CLEANLAB
    TOOL_EXEC --> MCP_PROTOCOL
    
    LLAMA_INDEX --> RESPONSES
    CREWAI_FLOWS --> REPORTS
    CLEANLAB --> CODE_GEN
    MCP_PROTOCOL --> MEDIA_CONTENT
```

**Sources:** [README.md:16-22]()

## Code Entity Mapping and Project Structure

### Project Directory to System Mapping

```mermaid
graph LR
    subgraph "Repository Root"
        subgraph "RAG Implementations"
            RSR_DIR["rag-sql-router/"]
            CWC_DIR["chat-with-code-rag/"]
            CR_DIR["corrective-rag/"]
            DCR_DIR["document-chat-rag/"]
            RVA_DIR["rag-voice-agent/"]
        end
        
        subgraph "Model Evaluation"
            GOQ_DIR["gpt-oss-vs-qwen3/"]
            CMC_DIR["code-model-comparison/"]
            GOT_DIR["gpt-oss-thinking-ui/"]
        end
        
        subgraph "CrewAI Agents"
            AWM_DIR["agent-with-mcp-memory/"]
            WBA_DIR["web-browsing-agent/"]
            FAD_DIR["financial-analyst-crew/"]
            MCC_DIR["content-creation-crew/"]
            CPF_DIR["content-planner-flow/"]
            DWF_DIR["documentation-writer-crew/"]
            MAR_DIR["multi-agent-researcher/"]
            FBC_DIR["flight-booking-crew/"]
        end
        
        subgraph "MCP Servers"
            KMP_DIR["kitops-mcp/"]
            SDV_DIR["sdv-mcp/"]
            AAT_DIR["audio-analysis-toolkit/"]
            PMI_DIR["pixeltable-mcp/"]
        end
        
        subgraph "Specialized Apps"
            LO_DIR["llama-ocr/"]
            GO_DIR["gemma3-ocr/"]
            ZMA_DIR["zep-memory-assistant/"]
            LCG_DIR["local-chatgpt/"]
            ACP_DIR["acp-research-workflow/"]
        end
    end
    
    subgraph "Core Technologies"
        STREAMLIT["streamlit"]
        CHAINLIT["chainlit"]
        CREWAI["crewai"]
        LLAMAINDEX["llama_index"]
        LITELLM["litellm"]
        MCP["mcp"]
    end
    
    RSR_DIR --> STREAMLIT
    RSR_DIR --> LLAMAINDEX
    CWC_DIR --> STREAMLIT
    CWC_DIR --> LLAMAINDEX
    
    GOQ_DIR --> STREAMLIT
    CMC_DIR --> STREAMLIT
    
    AWM_DIR --> CREWAI
    WBA_DIR --> CREWAI
    FAD_DIR --> CREWAI
    
    KMP_DIR --> MCP
    SDV_DIR --> MCP
    AAT_DIR --> MCP
    
    RVA_DIR --> CHAINLIT
    ZMA_DIR --> CHAINLIT
    LCG_DIR --> CHAINLIT
```

**Sources:** [README.md:13-23]()

## Core Technology Stack and Dependencies

### Framework Integration Patterns

| Framework | Primary Use Cases | Key Projects | Integration Pattern |
|-----------|------------------|--------------|-------------------|
| **CrewAI** | Multi-agent orchestration | `financial-analyst-crew`, `web-browsing-agent`, `content-creation-crew` | Agent definitions, task flows, crew coordination |
| **LlamaIndex** | RAG implementations | `rag-sql-router`, `chat-with-code-rag`, `corrective-rag` | Document ingestion, vector storage, query engines |
| **Streamlit** | Web interfaces | Model comparisons, RAG demos | Interactive UIs, real-time processing |
| **Chainlit** | Chat interfaces | `rag-voice-agent`, `local-chatgpt`, `zep-memory-assistant` | Conversational flows, message handling |
| **MCP Protocol** | Tool integration | `kitops-mcp`, `sdv-mcp`, `audio-analysis-toolkit` | Server implementations, client connections |

### Validation and Quality Systems

```mermaid
graph TB
    subgraph "Quality Assurance Layer"
        CLEANLAB_CODEX["Cleanlab Codex"]
        OPIK_EVAL["Opik Evaluation"]
        TRUST_SCORES["Trust Score Calculation"]
        GUARDRAILS["Response Guardrails"]
    end
    
    subgraph "RAG Systems with Validation"
        RSR_APP["rag-sql-router/app.py"]
        CWC_APP["chat-with-code-rag/app.py"]
        HYBRID_QUERY["hybrid_query_engine"]
        CODE_VALIDATOR["code_quality_validator"]
    end
    
    subgraph "Model Evaluation Systems"
        CMC_EVAL["code-model-comparison/evaluator.py"]
        GOQ_COMP["gpt-oss-vs-qwen3/comparison.py"]
        OPIK_METRICS["custom_metrics"]
        PARALLEL_EVAL["parallel_evaluation"]
    end
    
    RSR_APP --> CLEANLAB_CODEX
    CWC_APP --> CLEANLAB_CODEX
    HYBRID_QUERY --> TRUST_SCORES
    CODE_VALIDATOR --> GUARDRAILS
    
    CMC_EVAL --> OPIK_EVAL
    GOQ_COMP --> OPIK_EVAL
    OPIK_METRICS --> PARALLEL_EVAL
    
    CLEANLAB_CODEX --> TRUST_SCORES
    OPIK_EVAL --> OPIK_METRICS
```

**Sources:** [README.md:16-22]()

## Integration Architecture and External Services

The repository integrates with multiple external services and APIs to provide comprehensive AI engineering capabilities:

### External API Integration Points

| Service | Purpose | Integrated Projects | Authentication |
|---------|---------|-------------------|----------------|
| **Cleanlab Codex** | Response validation, trust scoring | RAG-SQL Router, Chat with Code | API key based |
| **OpenRouter** | Model access, comparison | GPT-OSS vs Qwen3, Code Model Comparison | API key based |
| **AssemblyAI** | Audio transcription, analysis | Audio Analysis Toolkit, RAG Voice Agent | API key based |
| **Firecrawl** | Web scraping, content extraction | Content Creation Crew, Web Browsing Agent | API key based |
| **Typefully** | Social media posting | Content Creation workflows | OAuth integration |

### Vector Database and Storage

| Technology | Use Case | Projects | Configuration |
|------------|----------|----------|---------------|
| **Milvus** | High-performance vector search | RAG-SQL Router, Chat with Code | Docker deployment, collection management |
| **Qdrant** | Document similarity | Corrective RAG, Document Chat RAG | Local/cloud deployment options |
| **Neo4j** | Graph-based memory | Agent with MCP Memory | Graph database for relationship storage |
| **SQLite** | Relational data | Various projects | Local file-based storage |

**Sources:** [README.md:16-22]()

---


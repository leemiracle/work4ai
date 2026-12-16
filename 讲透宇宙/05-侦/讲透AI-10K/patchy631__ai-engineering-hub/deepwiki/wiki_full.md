# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides comprehensive instructions for setting up the AI Engineering Hub repository. It covers the general environment setup, dependency installation, and configuration for the various AI systems included in the repository. The instructions are designed to get you up and running with the different components including RAG systems, agent-based applications, multimodal systems, and evaluation frameworks.

## Prerequisites

Before you begin, ensure you have the following installed on your system:

- Python 3.12 or higher
- Git (for cloning the repository)
- Package manager: `uv` is recommended (used throughout the codebase)

```mermaid
graph TD
    subgraph "Prerequisites"
        Python["Python 3.12+"]
        Git["Git"]
        PackageManager["UV Package Manager"]
    end
```

Sources: [llama-4-rag/pyproject.toml](), [eyelevel-mcp-rag/pyproject.toml]()

## Repository Setup

Follow these steps to set up the repository:

1. Clone the repository:
```bash
git clone https://github.com/patchy631/ai-engineering-hub.git
cd ai-engineering-hub
```

2. (Optional) Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Virtual Environment (Optional)"]
    B --> C["Install Dependencies"]
    C --> D["Configure API Keys"]
    D --> E["Run Desired Systems"]
```

Sources: [README.md]()

## Dependency Installation

The repository uses the `uv` package manager for dependency management. Each system in the repository has its own set of dependencies defined in its respective `pyproject.toml` file.

### General Installation

To install dependencies for a specific system:

1. Navigate to the system's directory
2. Run the dependency synchronization command:

```bash
cd <system-directory>
uv sync
```

For example, to install dependencies for the Llama-4 RAG system:

```bash
cd llama-4-rag
uv sync
```

Sources: [llama-4-rag/README.md](), [eyelevel-mcp-rag/README.md]()

### Dependencies Overview

Below is a diagram showing the main systems and their key dependencies:

```mermaid
graph TD
    subgraph "Repository Dependencies"
        direction TB
        
        RAGSystems["RAG Systems"] --> LlamaIndex["llama-index\nfastembed\nstreamlit"]
        RAGSystems --> GroundX["groundx\nmcp"]
        
        AgentSystems["Agent Systems"] --> CrewAI["CrewAI"]
        AgentSystems --> LiveKit["LiveKit"]
        AgentSystems --> MCP["Meta-Control Protocol (MCP)"]
        
        MultiModalSystems["MultiModal Systems"] --> Gemma["Gemma-3"]
        
        EvalSystems["Evaluation Systems"] --> LlamaWorkflow["llama-index-utils-workflow"]
    end
```

Sources: [llama-4-rag/pyproject.toml](), [eyelevel-mcp-rag/pyproject.toml](), [llama-4-rag/workflow.py]()

## System-Specific Setup

Each system in the repository requires specific setup steps. Here are the setup instructions for the main systems:

### RAG Systems Setup

#### Llama-4 RAG

1. Navigate to the Llama-4 RAG directory:
```bash
cd llama-4-rag
```

2. Install dependencies:
```bash
uv sync
```

3. Create a `.env` file based on the example provided:
```bash
cp .env.example .env
```

4. Edit the `.env` file to add your Cerebras API key:
```
CEREBRAS_API_KEY=your_cerebras_api_key_here
```

5. Run the Streamlit application:
```bash
streamlit run app.py
```

#### FastMCP RAG Server (Eyelevel)

1. Navigate to the Eyelevel MCP RAG directory:
```bash
cd eyelevel-mcp-rag
```

2. Install dependencies:
```bash
uv sync
```

3. Create a `.env` file based on the example provided:
```bash
cp .env.example .env
```

4. Edit the `.env` file to add your GroundX API key:
```
GROUNDX_API_KEY=your_groundx_api_key_here
```

5. Run the FastMCP server:
```bash
python server.py
```

```mermaid
graph TB
    subgraph "RAG Systems Setup Flow"
        direction TB
        
        subgraph "Llama-4 RAG"
            L1["Install Dependencies: uv sync"]
            L2["Configure .env with CEREBRAS_API_KEY"]
            L3["Run: streamlit run app.py"]
            L1 --> L2 --> L3
        end
        
        subgraph "FastMCP RAG Server"
            E1["Install Dependencies: uv sync"]
            E2["Configure .env with GROUNDX_API_KEY"]
            E3["Run: python server.py"]
            E1 --> E2 --> E3
        end
    end
```

Sources: [llama-4-rag/README.md](), [llama-4-rag/.env.example](), [eyelevel-mcp-rag/README.md](), [eyelevel-mcp-rag/.env.example](), [eyelevel-mcp-rag/server.py]()

## API Keys Configuration

The repository uses various external APIs. You need to obtain API keys from the respective services:

| Service | Required For | How to Obtain |
|---------|-------------|--------------|
| Cerebras | Llama-4 RAG | Visit [cerebras.ai](https://www.cerebras.ai/) and register for an API key |
| GroundX | FastMCP RAG Server | Visit [eyelevel.ai](https://eyelevel.ai/) to get your GroundX API key |

### Environment Variables

Create separate `.env` files in each system directory with the required API keys. Here's a template for each system:

**Llama-4 RAG (.env)**:
```
CEREBRAS_API_KEY=your_cerebras_api_key_here
```

**Eyelevel MCP RAG (.env)**:
```
GROUNDX_API_KEY=your_groundx_api_key_here
```

```mermaid
graph LR
    subgraph "Environment Variables Configuration"
        direction LR
        
        subgraph "External Services"
            Cerebras["Cerebras API"]
            GroundX["GroundX API"]
        end
        
        subgraph "System Configuration"
            LlamaRAG[".env in llama-4-rag\nCEREBRAS_API_KEY"]
            EyelevelRAG[".env in eyelevel-mcp-rag\nGROUNDX_API_KEY"]
        end
        
        Cerebras --> LlamaRAG
        GroundX --> EyelevelRAG
    end
```

Sources: [llama-4-rag/README.md](), [llama-4-rag/app.py](), [eyelevel-mcp-rag/.env.example](), [eyelevel-mcp-rag/server.py]()

## System Architecture Integration

The following diagram illustrates how the installation components integrate with the system architecture:

```mermaid
graph TD
    subgraph "Installation Components"
        UV["UV Package Manager"] --> PythonDeps["Python Dependencies"]
        EnvFiles[".env Files"] --> APIConfigs["API Configurations"]
    end
    
    subgraph "System Architecture"
        PythonDeps --> LlamaIndex["LlamaIndex"]
        PythonDeps --> FastEmbed["FastEmbed"]
        PythonDeps --> Streamlit["Streamlit"]
        PythonDeps --> MCP["MCP Framework"]
        PythonDeps --> GroundX["GroundX Client"]
        
        APIConfigs --> CerebrasAPI["Cerebras API Integration"]
        APIConfigs --> GroundXAPI["GroundX API Integration"]
        
        LlamaIndex --> RAGEngine["RAG Engine (VectorStoreIndex)"]
        FastEmbed --> Embeddings["Embedding Generation"]
        MCP --> FastMCPServer["FastMCP Server"]
        GroundX --> DocumentSearch["Document Search"]
        
        RAGEngine --> CompactAndRefine["CompactAndRefine Synthesizer"]
        Embeddings --> VectorSearch["Vector Search"]
        
        CerebrasAPI --> LlamaLLM["Llama-4 LLM"]
        GroundXAPI --> SearchService["Search Service"]
        
        Streamlit --> WebInterface["Web Interface"]
    end
```

Sources: [llama-4-rag/workflow.py](), [llama-4-rag/app.py](), [eyelevel-mcp-rag/server.py]()

## Troubleshooting Common Issues

Here are solutions to common installation issues:

| Issue | Solution |
|-------|----------|
| Dependencies conflict | Update `uv` to the latest version and try again: `pip install -U uv` |
| API key not recognized | Ensure the `.env` file is in the correct directory and properly formatted |
| Streamlit app fails to start | Check Python version (3.12+ required) and verify all dependencies were installed |
| Permission denied when running scripts | Add execute permissions: `chmod +x script_name.py` |

## Next Steps

After completing the installation and setup:

1. For working with RAG systems, proceed to [RAG Systems](#2)
2. For agent-based applications, refer to [Agent-based Systems](#3)
3. For multimodal systems, see [MultiModal Systems](#4)
4. For evaluation frameworks, check [Evaluation Systems](#5)

Sources: [README.md]()

---

# Page: RAG Systems

# RAG Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat-with-code/README.md](chat-with-code/README.md)
- [chat-with-code/app.py](chat-with-code/app.py)
- [chat-with-code/notebook.ipynb](chat-with-code/notebook.ipynb)
- [chat-with-code/pyproject.toml](chat-with-code/pyproject.toml)
- [chat-with-code/uv.lock](chat-with-code/uv.lock)
- [chat-with-code/validation.py](chat-with-code/validation.py)
- [rag-sql-router/.streamlit/config.toml](rag-sql-router/.streamlit/config.toml)
- [rag-sql-router/README.md](rag-sql-router/README.md)
- [rag-sql-router/app.py](rag-sql-router/app.py)
- [rag-sql-router/pyproject.toml](rag-sql-router/pyproject.toml)
- [rag-sql-router/tools.py](rag-sql-router/tools.py)
- [rag-sql-router/uv.lock](rag-sql-router/uv.lock)
- [rag-sql-router/workflow.py](rag-sql-router/workflow.py)
- [rag-sql-router/workflow_all_flows.html](rag-sql-router/workflow_all_flows.html)

</details>



This document covers the Retrieval-Augmented Generation (RAG) implementations in the AI Engineering Hub, focusing on the core architecture, validation mechanisms, and hybrid approaches that combine vector search with other data sources. For multi-agent orchestration systems, see [Multi-Agent Systems](#4). For model evaluation and comparison tools, see [Model Comparison and Evaluation](#3).

## Overview

The RAG systems in this repository implement sophisticated retrieval-augmented generation workflows that combine vector similarity search with advanced validation and hybrid query routing. The implementations leverage LlamaIndex for orchestration, Milvus for vector storage, and Cleanlab Codex for response validation to ensure trustworthy AI outputs.

### Core RAG Architecture

```mermaid
graph TB
    subgraph "Document Processing Pipeline"
        docs["Document Input"]
        docling["DoclingReader"]
        parser["MarkdownNodeParser"]
        embed["HuggingFaceEmbedding"]
        milvus["MilvusVectorStore"]
        
        docs --> docling
        docling --> parser
        parser --> embed
        embed --> milvus
    end
    
    subgraph "Query Processing"
        query["User Query"]
        router["RouterOutputAgentWorkflow"]
        sql_tool["setup_sql_tool"]
        doc_tool["setup_document_tool"]
        
        query --> router
        router --> sql_tool
        router --> doc_tool
    end
    
    subgraph "Validation Layer"
        codex["create_codex_project"]
        trust["Trust Score"]
        guardrail["Guardrail Detection"]
        
        doc_tool --> codex
        codex --> trust
        codex --> guardrail
    end
    
    subgraph "Response Generation"
        synthesis["Response Synthesis"]
        final["Final Response"]
        
        sql_tool --> synthesis
        doc_tool --> synthesis
        trust --> synthesis
        synthesis --> final
    end
```

Sources: [rag-sql-router/tools.py:1-276](), [rag-sql-router/workflow.py:1-224](), [rag-sql-router/app.py:1-750]()

### Hybrid Query Routing System

The `RouterOutputAgentWorkflow` implements intelligent routing between SQL and document search tools based on query analysis:

```mermaid
graph LR
    subgraph "Workflow Events"
        start["StartEvent"]
        input["InputEvent"]
        gather["GatherToolsEvent"]
        tool_call["ToolCallEvent"]
        tool_result["ToolCallEventResult"]
        stop["StopEvent"]
    end
    
    subgraph "Workflow Steps"
        prepare["prepare_chat"]
        chat["chat"]
        dispatch["dispatch_calls"]
        call_tool["call_tool"]
        gather_step["gather"]
    end
    
    subgraph "Tools"
        sql_tool_impl["NLSQLTableQueryEngine"]
        doc_tool_impl["VectorStoreIndex.as_query_engine"]
        city_db["city_database.sqlite"]
        vector_index["MilvusVectorStore"]
    end
    
    start --> prepare
    prepare --> input
    input --> chat
    chat --> gather
    gather --> dispatch
    dispatch --> tool_call
    tool_call --> call_tool
    call_tool --> tool_result
    tool_result --> gather_step
    gather_step --> stop
    
    call_tool --> sql_tool_impl
    call_tool --> doc_tool_impl
    sql_tool_impl --> city_db
    doc_tool_impl --> vector_index
```

Sources: [rag-sql-router/workflow.py:43-224](), [rag-sql-router/tools.py:104-136](), [rag-sql-router/tools.py:138-275]()

## Core Components

### Document Processing and Indexing

The document processing pipeline uses `DoclingReader` for multi-format document parsing and `MilvusVectorStore` for scalable vector storage:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `DoclingReader` | [rag-sql-router/tools.py:143]() | Parse PDF, DOCX, PPTX, TXT files |
| `MarkdownNodeParser` | [rag-sql-router/tools.py:144]() | Extract structured content nodes |
| `HuggingFaceEmbedding` | [rag-sql-router/app.py:379]() | Generate vector embeddings (BAAI/bge-small-en-v1.5) |
| `MilvusVectorStore` | [rag-sql-router/tools.py:158]() | Store and search document vectors |
| `VectorStoreIndex` | [rag-sql-router/tools.py:160-165]() | Index documents for retrieval |

### Query Engine Architecture

The hybrid query system supports both SQL queries against structured databases and semantic search across document collections:

```mermaid
graph TB
    subgraph "SQL Tool Implementation"
        sql_setup["setup_sql_tool"]
        sql_engine["create_engine"]
        sql_db["SQLDatabase"]
        nl_sql["NLSQLTableQueryEngine"]
        city_stats["city_stats table"]
        
        sql_setup --> sql_engine
        sql_engine --> sql_db
        sql_db --> nl_sql
        nl_sql --> city_stats
    end
    
    subgraph "Document Tool Implementation"
        doc_setup["setup_document_tool"]
        simple_reader["SimpleDirectoryReader"]
        vector_store["MilvusVectorStore"]
        vector_index["VectorStoreIndex"]
        query_engine["vector_index.as_query_engine"]
        
        doc_setup --> simple_reader
        simple_reader --> vector_store
        vector_store --> vector_index
        vector_index --> query_engine
    end
    
    subgraph "Validation Integration"
        codex_project["get_or_create_codex_project"]
        validate["project.validate"]
        trust_score["trustworthiness score"]
        
        query_engine --> codex_project
        codex_project --> validate
        validate --> trust_score
    end
```

Sources: [rag-sql-router/tools.py:104-136](), [rag-sql-router/tools.py:138-275](), [rag-sql-router/tools.py:54-69]()

### Validation and Trust Scoring

The Cleanlab Codex integration provides automated response validation and trust scoring:

| Function | Location | Purpose |
|----------|----------|---------|
| `create_codex_project` | [rag-sql-router/tools.py:24-44]() | Initialize validation project |
| `get_or_create_codex_project` | [rag-sql-router/tools.py:54-69]() | Session-based project management |
| `document_query_tool` | [rag-sql-router/tools.py:191-260]() | Validated document queries |
| `codex_validated_query` | [chat-with-code/validation.py:6-76]() | Complete validation pipeline |

## Implementation Patterns

### Streamlit Application Architecture

Both RAG implementations follow a consistent Streamlit application pattern with API key management, file upload handling, and streaming responses:

```mermaid
graph TB
    subgraph "App Initialization"
        session_state["st.session_state management"]
        api_keys["API key configuration"]
        llm_init["initialize_model"]
        
        session_state --> api_keys
        api_keys --> llm_init
    end
    
    subgraph "File Processing"
        upload["st.file_uploader"]
        handle_upload["handle_file_upload"]
        temp_dir["tempfile.mkdtemp"]
        setup_tools["setup_document_tool"]
        
        upload --> handle_upload
        handle_upload --> temp_dir
        temp_dir --> setup_tools
    end
    
    subgraph "Query Processing"
        chat_input["st.chat_input"]
        process_query["process_query"]
        workflow_run["workflow.run"]
        stream_response["Streaming response"]
        
        chat_input --> process_query
        process_query --> workflow_run
        workflow_run --> stream_response
    end
    
    subgraph "Workflow Management"
        router_workflow["RouterOutputAgentWorkflow"]
        tools_array["tools = [sql_tool, doc_tool]"]
        chat_history["workflow.chat_history"]
        
        setup_tools --> tools_array
        tools_array --> router_workflow
        router_workflow --> chat_history
    end
```

Sources: [rag-sql-router/app.py:526-750](), [chat-with-code/app.py:124-338](), [rag-sql-router/app.py:372-425]()

### Code Repository RAG Pattern

The chat-with-code implementation demonstrates parsing and indexing source code repositories:

| File Type | Parser | Language Support |
|-----------|--------|------------------|
| `.py` | `CodeSplitter` | Python |
| `.js` | `CodeSplitter` | JavaScript |
| `.ts` | `CodeSplitter` | TypeScript |
| `.md` | `MarkdownNodeParser` | Markdown |
| `.ipynb` | `CodeSplitter` | Jupyter Notebooks |

```mermaid
graph LR
    subgraph "Repository Processing"
        github_url["GitHub URL"]
        parse_url["parse_github_url"]
        clone["subprocess.run git clone"]
        file_types["file_types dict"]
        
        github_url --> parse_url
        parse_url --> clone
        clone --> file_types
    end
    
    subgraph "Code Parsing"
        glob_files["glob.glob recursive search"]
        simple_reader["SimpleDirectoryReader"]
        code_splitter["CodeSplitter.from_defaults"]
        markdown_parser["MarkdownNodeParser"]
        
        file_types --> glob_files
        glob_files --> simple_reader
        simple_reader --> code_splitter
        simple_reader --> markdown_parser
    end
    
    subgraph "Index Creation"
        nodes["parsed nodes"]
        milvus_store["MilvusVectorStore"]
        vector_index["VectorStoreIndex"]
        query_engine["index.as_query_engine"]
        
        code_splitter --> nodes
        markdown_parser --> nodes
        nodes --> milvus_store
        milvus_store --> vector_index
        vector_index --> query_engine
    end
```

Sources: [chat-with-code/app.py:53-106](), [chat-with-code/app.py:195-230](), [chat-with-code/notebook.ipynb:292-339]()

### Response Validation Pipeline

The validation system implements a comprehensive quality assurance workflow:

```mermaid
graph TB
    subgraph "Query Execution"
        user_query["user_query"]
        rag_response["query_engine.query"]
        initial_response["str(response_obj)"]
        source_nodes["response_obj.source_nodes"]
        
        user_query --> rag_response
        rag_response --> initial_response
        rag_response --> source_nodes
    end
    
    subgraph "Context Preparation"
        context_str["join source node texts"]
        prompt_template["validation prompt template"]
        messages["messages array"]
        
        source_nodes --> context_str
        context_str --> prompt_template
        prompt_template --> messages
    end
    
    subgraph "Codex Validation"
        project_validate["project.validate"]
        eval_scores["eval_scores.trustworthiness"]
        should_guardrail["result.should_guardrail"]
        expert_answer["result.expert_answer"]
        
        messages --> project_validate
        project_validate --> eval_scores
        project_validate --> should_guardrail
        project_validate --> expert_answer
    end
    
    subgraph "Response Selection"
        trust_score["trust score calculation"]
        emoji["emoji assignment"]
        final_response["final response selection"]
        
        eval_scores --> trust_score
        trust_score --> emoji
        should_guardrail --> final_response
        expert_answer --> final_response
    end
```

Sources: [chat-with-code/validation.py:6-76](), [rag-sql-router/tools.py:217-253](), [rag-sql-router/app.py:437-521]()

## Database Integration

The RAG-SQL Router implements seamless integration between vector search and SQL queries against the `city_database.sqlite`:

| Table | Schema | Query Engine |
|-------|--------|--------------|
| `city_stats` | city_name, population, state | `NLSQLTableQueryEngine` |

The system automatically routes queries about US city statistics to SQL while directing other queries to document search, demonstrating intelligent query classification and tool selection.

Sources: [rag-sql-router/tools.py:104-136](), [rag-sql-router/app.py:86-130](), [rag-sql-router/app.py:320-354]()

---

# Page: RAG-SQL Router with Cleanlab Codex

# RAG-SQL Router with Cleanlab Codex

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag-sql-router/.streamlit/config.toml](rag-sql-router/.streamlit/config.toml)
- [rag-sql-router/README.md](rag-sql-router/README.md)
- [rag-sql-router/app.py](rag-sql-router/app.py)
- [rag-sql-router/pyproject.toml](rag-sql-router/pyproject.toml)
- [rag-sql-router/tools.py](rag-sql-router/tools.py)
- [rag-sql-router/uv.lock](rag-sql-router/uv.lock)
- [rag-sql-router/workflow.py](rag-sql-router/workflow.py)
- [rag-sql-router/workflow_all_flows.html](rag-sql-router/workflow_all_flows.html)

</details>



This document covers the RAG-SQL Router system, a hybrid query engine that intelligently routes user queries between SQL database operations and document-based RAG retrieval. The system integrates Cleanlab Codex for automatic response validation and trust scoring to ensure output reliability.

For information about other RAG implementations, see [Corrective RAG](#2.3), [Agentic RAG](#2.4), and [Chat with Code RAG](#2.2).

## System Architecture

The RAG-SQL Router implements a workflow-driven architecture that processes natural language queries and routes them to appropriate data sources based on query intent.

### High-Level System Flow

```mermaid
graph TD
    User["User Query"] --> Streamlit["StreamlitApp"]
    Streamlit --> Workflow["RouterOutputAgentWorkflow"]
    Workflow --> ToolRouter["Tool Router"]
    ToolRouter --> SQLTool["setup_sql_tool"]
    ToolRouter --> DocTool["setup_document_tool"]
    SQLTool --> CityDB[("city_database.sqlite")]
    DocTool --> Milvus[("MilvusVectorStore")]
    DocTool --> Codex["CleanLabCodex"]
    Codex --> Validation["Response Validation"]
    Validation --> TrustScore["Trust Score"]
    SQLTool --> Response["Final Response"]
    TrustScore --> Response
```

Sources: [rag-sql-router/app.py:1-730](), [rag-sql-router/workflow.py:1-224](), [rag-sql-router/tools.py:1-276]()

### Core Components Mapping

| Component | Code Entity | Primary Purpose |
|-----------|-------------|-----------------|
| Main Application | `StreamlitApp` in [app.py]() | User interface and session management |
| Workflow Engine | `RouterOutputAgentWorkflow` | Query orchestration and tool routing |
| SQL Tool | `setup_sql_tool()` | City statistics database queries |
| Document Tool | `setup_document_tool()` | RAG-based document retrieval |
| Validation Engine | `CleanLabCodex` integration | Response trust scoring |
| Vector Store | `MilvusVectorStore` | Document embedding storage |

Sources: [rag-sql-router/app.py:372-436](), [rag-sql-router/workflow.py:43-68](), [rag-sql-router/tools.py:104-276]()

## Workflow Orchestration

The system uses LlamaIndex's workflow framework to orchestrate query processing through discrete event-driven steps.

### Workflow Event Flow

```mermaid
graph TD
    StartEvent --> prepare_chat["prepare_chat()"]
    prepare_chat --> InputEvent
    InputEvent --> chat["chat()"]
    chat --> GatherToolsEvent
    chat --> StopEvent
    GatherToolsEvent --> dispatch_calls["dispatch_calls()"]
    dispatch_calls --> ToolCallEvent
    ToolCallEvent --> call_tool["call_tool()"]
    call_tool --> ToolCallEventResult
    ToolCallEventResult --> gather["gather()"]
    gather --> InputEvent
    gather --> StopEvent
```

Sources: [rag-sql-router/workflow.py:21-42](), [rag-sql-router/workflow.py:73-224]()

### Event Definitions

The workflow defines specific events for each processing stage:

| Event Class | Purpose | Key Attributes |
|-------------|---------|----------------|
| `StartEvent` | Initiates query processing | `message` |
| `InputEvent` | Triggers LLM interaction | None |
| `GatherToolsEvent` | Collects tool call results | `tool_calls` |
| `ToolCallEvent` | Executes individual tools | `tool_call` |
| `ToolCallEventResult` | Returns tool execution results | `msg` |
| `StopEvent` | Terminates workflow | `result` |

Sources: [rag-sql-router/workflow.py:21-42]()

### Workflow Steps Implementation

```mermaid
graph LR
    subgraph "RouterOutputAgentWorkflow"
        PrepareChat["@step prepare_chat"] --> Chat["@step chat"]
        Chat --> DispatchCalls["@step dispatch_calls"]
        DispatchCalls --> CallTool["@step call_tool"]
        CallTool --> Gather["@step gather"]
    end
```

The workflow implements five core steps:

- **`prepare_chat()`** [workflow.py:73-82](): Adds user message to chat history
- **`chat()`** [workflow.py:84-117](): Processes message with LLM and extracts tool calls
- **`dispatch_calls()`** [workflow.py:119-129](): Distributes tool calls for parallel execution
- **`call_tool()`** [workflow.py:131-201](): Executes individual tool functions
- **`gather()`** [workflow.py:203-224](): Collects results and continues or stops workflow

Sources: [rag-sql-router/workflow.py:73-224]()

## Tool Implementation

The system implements two primary tools for different data source types.

### SQL Tool Architecture

```mermaid
graph TD
    SQLTool["setup_sql_tool()"] --> Engine["SQLAlchemy Engine"]
    Engine --> Database[("city_database.sqlite")]
    Database --> CityStats["city_stats table"]
    SQLTool --> NLSQLEngine["NLSQLTableQueryEngine"]
    NLSQLEngine --> QueryTool["QueryEngineTool"]
    QueryTool --> Response["SQL Query Response"]
```

The SQL tool configuration:

```python
# From tools.py:104-135
def setup_sql_tool(db_path="city_database.sqlite", table_name="city_stats"):
    engine = create_engine(f"sqlite:///{db_path}")
    sql_database = SQLDatabase(engine)
    sql_query_engine = NLSQLTableQueryEngine(
        sql_database=sql_database,
        tables=[table_name],
    )
```

Sources: [rag-sql-router/tools.py:104-135]()

### Document Tool with Validation

```mermaid
graph TD
    DocTool["setup_document_tool()"] --> DoclingReader["DoclingReader"]
    DoclingReader --> Docs["Document Loading"]
    Docs --> VectorIndex["VectorStoreIndex"]
    VectorIndex --> MilvusStore["MilvusVectorStore"]
    VectorIndex --> QueryEngine["docs_query_engine"]
    QueryEngine --> CodexProject["get_or_create_codex_project()"]
    CodexProject --> Validation["codex_project.validate()"]
    Validation --> TrustScore["Trust Score Calculation"]
    TrustScore --> ValidatedResponse["Final Response"]
```

The document tool implements Cleanlab Codex validation:

| Validation Step | Code Reference | Purpose |
|----------------|----------------|---------|
| Initial Query | [tools.py:194-195]() | `docs_query_engine.query(query)` |
| Context Extraction | [tools.py:198-199]() | Extract source node text |
| Codex Validation | [tools.py:221-226]() | `codex_project.validate()` |
| Response Selection | [tools.py:230-239]() | Choose final response based on validation |
| Trust Scoring | [tools.py:240]() | Extract trustworthiness score |

Sources: [rag-sql-router/tools.py:138-276]()

## Validation and Trust Scoring

Cleanlab Codex integration provides automated response validation and reliability metrics.

### Codex Integration Flow

```mermaid
graph TD
    UserQuery["User Query"] --> DocumentTool["document_query_tool()"]
    DocumentTool --> InitialResponse["docs_query_engine.query()"]
    InitialResponse --> ContextExtraction["Extract source_nodes"]
    ContextExtraction --> CodexValidation["codex_project.validate()"]
    CodexValidation --> TrustScore["eval_scores.trustworthiness.score"]
    CodexValidation --> Guardrail["should_guardrail check"]
    CodexValidation --> SMEResponse["expert_answer if escalated"]
    TrustScore --> FinalResponse["Response Selection Logic"]
    Guardrail --> FinalResponse
    SMEResponse --> FinalResponse
```

### Trust Score Implementation

The validation process extracts multiple evaluation metrics:

```python
# From tools.py:240-246
trust_score = result.model_dump()["eval_scores"]["trustworthiness"]["score"]
return {
    "response": str(final_response),
    "trust_score": float(trust_score)
}
```

Response selection logic:
- Uses `expert_answer` if SME escalation occurred
- Falls back to guardrail message if validation flags content
- Returns initial response if validation passes

Sources: [rag-sql-router/tools.py:217-260]()

## User Interface Components

The Streamlit application provides a comprehensive interface for system interaction and monitoring.

### Application Structure

```mermaid
graph TD
    StreamlitApp["Streamlit Application"] --> Sidebar["Configuration Sidebar"]
    StreamlitApp --> ChatInterface["Chat Interface"]
    StreamlitApp --> DatabaseViz["Database Visualization"]
    
    Sidebar --> CodexKey["Codex API Key Input"]
    Sidebar --> OpenRouterKey["OpenRouter API Key Input"]
    Sidebar --> FileUpload["Document Upload"]
    Sidebar --> StatusIndicators["Status Indicators"]
    
    ChatInterface --> MessageHistory["st.session_state.messages"]
    ChatInterface --> QueryInput["st.chat_input()"]
    ChatInterface --> ResponseDisplay["Response with Trust Scores"]
    
    DatabaseViz --> TableView["Interactive Data Table"]
    DatabaseViz --> Charts["Plotly Visualizations"]
    DatabaseViz --> CustomSQL["Custom SQL Query Interface"]
```

### Session State Management

| Session Variable | Purpose | Code Reference |
|------------------|---------|----------------|
| `file_uploaded` | Tracks document upload status | [app.py:43-44]() |
| `messages` | Chat history storage | [app.py:46-47]() |
| `workflow` | Workflow instance cache | [app.py:53-54]() |
| `codex_api_key` | Codex authentication | [app.py:62-63]() |
| `llm_initialized` | Model initialization status | [app.py:59-60]() |

Sources: [rag-sql-router/app.py:42-67](), [rag-sql-router/app.py:525-730]()

### Response Processing and Display

The application formats tool responses with trust score indicators:

```python
# From app.py:485-507
if tool_usage_info:
    formatted_response = ""
    for i, tool_info in enumerate(tool_usage_info, 1):
        is_doc_tool = tool_info['tool_name'] != 'sql_tool'
        
        if is_doc_tool and tool_info['trust_score'] is not None:
            trust_percentage = round(tool_info['trust_score'] * 100, 1)
            trust_emoji = "🟢" if trust_percentage >= 70 else "🟡" if trust_percentage >= 50 else "🔴"
            formatted_response += f"**{trust_emoji} Trust Score:** {trust_percentage}%\n\n"
```

Sources: [rag-sql-router/app.py:438-521]()

## Configuration and Dependencies

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `cleanlab-codex` | >=1.0.26 | Response validation and trust scoring |
| `llama-index` | >=0.12.52 | RAG orchestration framework |
| `llama-index-vector-stores-milvus` | >=0.8.7 | Vector database integration |
| `streamlit` | >=1.47.1 | Web application framework |
| `sqlalchemy` | >=2.0.42 | Database connectivity |

Sources: [rag-sql-router/pyproject.toml:7-26]()

### Model and Service Configuration

The system initializes with specific model configurations:

```python
# From app.py:377-379
llm = OpenRouter(model="qwen/qwen-turbo", api_key=_api_key)
embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")
```

Vector store configuration:
```python
# From tools.py:156-158
vector_store = MilvusVectorStore(uri=milvus_uri, dim=384, overwrite=True, collection_name=collection_name)
```

Sources: [rag-sql-router/app.py:372-383](), [rag-sql-router/tools.py:156-166]()

---

# Page: Chat with Code RAG

# Chat with Code RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chat-with-code/README.md](chat-with-code/README.md)
- [chat-with-code/app.py](chat-with-code/app.py)
- [chat-with-code/notebook.ipynb](chat-with-code/notebook.ipynb)
- [chat-with-code/pyproject.toml](chat-with-code/pyproject.toml)
- [chat-with-code/uv.lock](chat-with-code/uv.lock)
- [chat-with-code/validation.py](chat-with-code/validation.py)

</details>



## Purpose and Scope

This document covers the Chat with Code RAG system, which enables natural language interaction with GitHub repositories through a retrieval-augmented generation pipeline. The system combines code-specific document parsing, vector-based similarity search, and response validation using Cleanlab Codex to provide trustworthy answers about codebases.

For information about other RAG implementations, see [RAG-SQL Router with Cleanlab Codex](#2.1), [Corrective RAG](#2.3), and [Agentic RAG](#2.4).

## System Architecture

The Chat with Code RAG system follows a pipeline architecture that ingests GitHub repositories, processes multiple file types, and provides validated responses through a Streamlit interface.

### Core Components Flow

```mermaid
graph TD
    GitHubURL["GitHub Repository URL"] --> parse_github_url["parse_github_url()"]
    parse_github_url --> clone_repo["clone_repo()"]
    clone_repo --> parse_docs_by_file_types["parse_docs_by_file_types()"]
    
    parse_docs_by_file_types --> CodeSplitter["CodeSplitter.from_defaults()"]
    parse_docs_by_file_types --> MarkdownNodeParser["MarkdownNodeParser()"]
    
    CodeSplitter --> create_index["create_index()"]
    MarkdownNodeParser --> create_index
    
    create_index --> MilvusVectorStore["MilvusVectorStore"]
    MilvusVectorStore --> VectorStoreIndex["VectorStoreIndex"]
    
    VectorStoreIndex --> query_engine["query_engine.query()"]
    query_engine --> codex_validated_query["codex_validated_query()"]
    
    codex_validated_query --> project_validate["project.validate()"]
    project_validate --> StreamlitUI["Streamlit Chat Interface"]
```

Sources: [chat-with-code/app.py:53-106](), [chat-with-code/validation.py:6-76]()

### Technology Stack Integration

```mermaid
graph LR
    OpenRouter["OpenRouter API"] --> load_llm["load_llm()"]
    load_llm --> qwen_coder["qwen/qwen3-coder:free"]
    
    HuggingFaceEmbedding["HuggingFaceEmbedding"] --> bge_model["BAAI/bge-base-en-v1.5"]
    
    MilvusDB["Milvus localhost:19530"] --> MilvusVectorStore
    
    CleanLabCodex["Cleanlab Codex API"] --> initialize_codex_project["initialize_codex_project()"]
    initialize_codex_project --> Project["Project.from_access_key()"]
```

Sources: [chat-with-code/app.py:30-47](), [chat-with-code/app.py:214-226]()

## Repository Ingestion Pipeline

### File Type Processing

The system supports multiple programming languages and documentation formats through specialized parsers:

| File Extension | Language | Parser Class | Processing Function |
|---------------|----------|--------------|-------------------|
| `.py` | Python | `CodeSplitter` | `parse_docs_by_file_types()` |
| `.js` | JavaScript | `CodeSplitter` | `parse_docs_by_file_types()` |
| `.ts` | TypeScript | `CodeSplitter` | `parse_docs_by_file_types()` |
| `.ipynb` | Python | `CodeSplitter` | `parse_docs_by_file_types()` |
| `.md` | Markdown | `MarkdownNodeParser` | `parse_docs_by_file_types()` |

Sources: [chat-with-code/app.py:195-207]()

### Document Processing Flow

```mermaid
graph TD
    github_url["GitHub Repository URL"] --> validate_owner_repo["validate_owner_repo()"]
    validate_owner_repo --> subprocess_run["subprocess.run(['git', 'clone'])"]
    
    subprocess_run --> file_types_dict["file_types = {'.py': 'python', '.js': 'javascript', ...}"]
    file_types_dict --> glob_search["glob.glob(f'{input_dir_path}/**/*{ext}')"]
    
    glob_search --> SimpleDirectoryReader["SimpleDirectoryReader(required_exts=[ext])"]
    SimpleDirectoryReader --> loader_load_data["loader.load_data()"]
    
    loader_load_data --> parser_selection{".md file?"}
    parser_selection -->|Yes| MarkdownNodeParser
    parser_selection -->|No| CodeSplitter_from_defaults["CodeSplitter.from_defaults(language)"]
    
    MarkdownNodeParser --> get_nodes_from_documents["parser.get_nodes_from_documents()"]
    CodeSplitter_from_defaults --> get_nodes_from_documents
    
    get_nodes_from_documents --> nodes_array["nodes[]"]
```

Sources: [chat-with-code/app.py:72-88](), [chat-with-code/app.py:186-207]()

### Vector Store Configuration

```mermaid
graph TD
    nodes["Document Nodes"] --> create_index_func["create_index(nodes)"]
    
    create_index_func --> MilvusVectorStore_init["MilvusVectorStore(uri='http://localhost:19530', dim=768, overwrite=True)"]
    MilvusVectorStore_init --> collection_name["collection_name = f'chat_with_docs_{uuid.uuid4().hex}'"]
    
    collection_name --> StorageContext["StorageContext.from_defaults(vector_store)"]
    StorageContext --> VectorStoreIndex_init["VectorStoreIndex(nodes, storage_context)"]
    
    VectorStoreIndex_init --> Settings_embed_model["Settings.embed_model = HuggingFaceEmbedding('BAAI/bge-base-en-v1.5')"]
```

Sources: [chat-with-code/app.py:91-106](), [chat-with-code/app.py:214-217]()

## Query Processing and Validation

### Query Engine Setup

The system uses a custom prompt template and configurable similarity search parameters:

```mermaid
graph TD
    VectorStoreIndex --> as_query_engine["index.as_query_engine(streaming=True, similarity_top_k=4)"]
    
    qa_prompt_tmpl_str["Custom QA Prompt Template"] --> PromptTemplate_init["PromptTemplate(qa_prompt_tmpl_str)"]
    PromptTemplate_init --> update_prompts["query_engine.update_prompts({'response_synthesizer:text_qa_template': qa_prompt_tmpl})"]
    
    as_query_engine --> Settings_llm["Settings.llm = OpenRouter(model='qwen/qwen3-coder:free')"]
    Settings_llm --> query_ready["Query Engine Ready"]
```

Sources: [chat-with-code/app.py:227-250]()

### Cleanlab Codex Validation Pipeline

```mermaid
graph TD
    user_query["User Query"] --> query_engine_query["query_engine.query(user_query)"]
    query_engine_query --> response_obj["response_obj"]
    
    response_obj --> initial_response["str(response_obj)"]
    response_obj --> source_nodes["response_obj.source_nodes"]
    
    source_nodes --> context_str["context_str = '\\n'.join([n.node.text for n in context])"]
    
    initial_response --> messages_format["messages = [{'role': 'user', 'content': user_prompt}]"]
    context_str --> messages_format
    
    messages_format --> project_validate["project.validate(messages, query, context, response)"]
    
    project_validate --> result_evaluation{".should_guardrail?"}
    result_evaluation -->|Yes| fallback_response["fallback_response"]
    result_evaluation -->|No| escalation_check{".escalated_to_sme?"}
    
    escalation_check -->|Yes| expert_answer["result.expert_answer"]
    escalation_check -->|No| initial_response_return["initial_response"]
    
    fallback_response --> trust_score_calc["trust_score = result.eval_scores.trustworthiness.score"]
    expert_answer --> trust_score_calc
    initial_response_return --> trust_score_calc
    
    trust_score_calc --> emoji_determination["emoji = '🟢' if >= 0.8 else '🟡' if >= 0.5 else '🔴'"]
```

Sources: [chat-with-code/validation.py:6-76]()

### Trust Score Evaluation

The validation system provides multiple evaluation metrics:

| Metric | Purpose | Threshold Usage |
|--------|---------|-----------------|
| `trustworthiness` | Overall response reliability | Emoji determination (≥0.8=🟢, ≥0.5=🟡, <0.5=🔴) |
| `context_sufficiency` | Context adequacy for answer | Guardrail triggering |
| `response_helpfulness` | Answer usefulness | Quality assessment |
| `query_ease` | Question complexity | Processing difficulty |
| `response_groundedness` | Answer context alignment | Factual accuracy |

Sources: [chat-with-code/validation.py:65-73]()

## User Interface Components

### Streamlit Application Structure

```mermaid
graph TD
    streamlit_app["app.py"] --> sidebar_config["st.sidebar Configuration"]
    sidebar_config --> api_key_inputs["Codex & OpenRouter API Keys"]
    api_key_inputs --> github_url_input["GitHub Repository URL Input"]
    
    github_url_input --> process_button["Load Button"]
    process_button --> repository_processing["Repository Processing Pipeline"]
    
    repository_processing --> session_state["st.session_state.query_engine"]
    session_state --> chat_interface["st.chat_input() / st.chat_message()"]
    
    chat_interface --> codex_validated_query_call["codex_validated_query()"]
    codex_validated_query_call --> streaming_response["Streaming Response Display"]
    streaming_response --> trust_score_display["Trust Score Display"]
```

Sources: [chat-with-code/app.py:124-337]()

### Session State Management

The application maintains persistent state across user interactions:

```python
# Session state initialization
if "id" not in st.session_state:
    st.session_state.id = uuid.uuid4()
    st.session_state.file_cache = {}

# Core state variables
st.session_state.query_engine  # LlamaIndex query engine
st.session_state.project       # Cleanlab Codex project
st.session_state.messages      # Chat history
```

Sources: [chat-with-code/app.py:109-121](), [chat-with-code/app.py:288-290]()

### Response Streaming Implementation

```mermaid
graph TD
    codex_validated_query_return["emoji, trust_score, streaming_response"] --> streaming_loop["for char in streaming_response:"]
    streaming_loop --> full_response_update["full_response += char"]
    full_response_update --> markdown_display["message_placeholder.markdown(full_response + '▌')"]
    markdown_display --> sleep_delay["time.sleep(0.01)"]
    sleep_delay --> streaming_loop
    
    streaming_loop --> final_display["message_placeholder.markdown(full_response)"]
    final_display --> trust_score_markdown["st.markdown(f'{emoji} **Trust Score**: `{trust_score}`')"]
```

Sources: [chat-with-code/app.py:321-333]()

## Integration Points

### External Service Dependencies

| Service | Purpose | Configuration | Usage Location |
|---------|---------|---------------|---------------|
| OpenRouter API | LLM access (Qwen3-Coder) | `api_key`, `model="qwen/qwen3-coder:free"` | `load_llm()` |
| Cleanlab Codex | Response validation | `CODEX_API_KEY` environment variable | `initialize_codex_project()` |
| Milvus Database | Vector storage | `uri="http://localhost:19530"`, `dim=768` | `create_index()` |
| HuggingFace Hub | Embedding model | `model_name="BAAI/bge-base-en-v1.5"` | `Settings.embed_model` |

Sources: [chat-with-code/app.py:30-47](), [chat-with-code/app.py:95-99]()

### Error Handling and Fallbacks

```mermaid
graph TD
    milvus_connection["MilvusVectorStore Connection"] --> connection_check{Success?}
    connection_check -->|No| fallback_index["VectorStoreIndex(nodes=nodes)"]
    connection_check -->|Yes| milvus_index["Milvus-backed Index"]
    
    api_key_validation["API Key Validation"] --> validation_check{Valid?}
    validation_check -->|No| st_error["st.error() + st.stop()"]
    validation_check -->|Yes| proceed["Continue Processing"]
    
    codex_validation["Codex Validation"] --> guardrail_check{".should_guardrail?"}
    guardrail_check -->|Yes| fallback_response_display["'I'm sorry, I couldn't find an answer...'"]
    guardrail_check -->|No| original_response["Display Original Response"]
```

Sources: [chat-with-code/app.py:218-221](), [chat-with-code/app.py:168-174](), [chat-with-code/validation.py:58-62]()

---

# Page: Corrective RAG

# Corrective RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [corrective-rag/app.py](corrective-rag/app.py)
- [corrective-rag/workflow.py](corrective-rag/workflow.py)

</details>



This document covers the Corrective RAG system, a self-correcting Retrieval-Augmented Generation workflow that automatically evaluates the relevance of retrieved documents and falls back to web search when necessary. The system combines traditional RAG with relevance evaluation and web search enhancement using the Linkup API.

For basic document RAG implementations, see [Document Chat RAG](#2.5). For agent-based RAG systems, see [Agentic RAG](#2.4).

## System Architecture

The Corrective RAG system implements a sophisticated workflow that automatically corrects poor retrievals by incorporating web search results. The system evaluates retrieved documents for relevance and triggers web search when documents are deemed irrelevant to the user query.

```mermaid
graph TD
    UI["CorrectiveRAGApp"] --> Workflow["CorrectiveRAGWorkflow"]
    
    subgraph "Storage Layer"
        QdrantDB["QdrantVectorStore"]
        TempDir["TemporaryDirectory"]
        SessionState["StreamlitSessionState"]
    end
    
    subgraph "Model Layer"
        Ollama["Ollama(deepseek-r1:7b)"]
        FastEmbed["FastEmbedEmbedding(BAAI/bge-large-en-v1.5)"]
    end
    
    subgraph "External Services"
        LinkupAPI["LinkupToolSpec"]
    end
    
    UI --> QdrantDB
    UI --> TempDir
    UI --> SessionState
    Workflow --> Ollama
    Workflow --> FastEmbed
    Workflow --> LinkupAPI
    
    QdrantDB --> VectorStoreIndex["VectorStoreIndex"]
    VectorStoreIndex --> Workflow
```

**Sources:** [corrective-rag/app.py:75-98](), [corrective-rag/workflow.py:82-99]()

## Workflow Event System

The Corrective RAG workflow operates through a series of events that represent different stages of the correction process. Each event carries specific data needed for the next step in the pipeline.

```mermaid
graph LR
    StartEvent --> RetrieveEvent
    RetrieveEvent --> EvalRelevance{"eval_relevance"}
    EvalRelevance -->|"Relevant"| QueryEvent1["QueryEvent(search_text='')"]
    EvalRelevance -->|"Irrelevant"| WebSearchEvent
    WebSearchEvent --> QueryEvent2["QueryEvent(with search_text)"]
    QueryEvent1 --> StopEvent
    QueryEvent2 --> StopEvent
    
    subgraph "Event Classes"
        RE["RetrieveEvent(retrieved_nodes)"]
        WSE["WebSearchEvent(relevant_text)"]
        QE["QueryEvent(relevant_text, search_text)"]
    end
```

**Sources:** [corrective-rag/workflow.py:29-47](), [corrective-rag/workflow.py:116-139]()

## Core Workflow Steps

### Document Retrieval

The workflow begins with the `retrieve` step that queries the vector index and retrieves relevant document nodes.

| Step | Function | Input | Output |
|------|----------|-------|--------|
| Retrieve | `retrieve()` | `StartEvent(query_str)` | `RetrieveEvent(retrieved_nodes)` |
| Evaluate | `eval_relevance()` | `RetrieveEvent` | `WebSearchEvent` or `QueryEvent` |
| Web Search | `web_search()` | `WebSearchEvent` | `QueryEvent` |
| Generate | `query_result()` | `QueryEvent` | `StopEvent` |

**Sources:** [corrective-rag/workflow.py:101-114]()

### Relevance Evaluation

The system uses `DEFAULT_RELEVANCY_PROMPT_TEMPLATE` to evaluate whether retrieved documents are relevant to the user query. The LLM assigns a binary score ("yes" or "no") to each retrieved document.

```mermaid
graph TD
    RetrievedNodes["retrieved_nodes"] --> EvalLoop["For each node"]
    EvalLoop --> RelevancyPrompt["DEFAULT_RELEVANCY_PROMPT_TEMPLATE"]
    RelevancyPrompt --> LLMComplete["llm.complete()"]
    LLMComplete --> BinaryScore["'yes' or 'no'"]
    BinaryScore --> Decision{"Any 'no'?"}
    Decision -->|"Yes"| WebSearch["WebSearchEvent"]
    Decision -->|"No"| DirectQuery["QueryEvent"]
```

**Sources:** [corrective-rag/workflow.py:117-139](), [corrective-rag/workflow.py:49-69]()

### Web Search Integration

When irrelevant documents are detected, the system transforms the original query using `DEFAULT_TRANSFORM_QUERY_TEMPLATE` and performs a web search using the Linkup API.

```mermaid
graph LR
    OriginalQuery["query_str"] --> TransformPrompt["DEFAULT_TRANSFORM_QUERY_TEMPLATE"]
    TransformPrompt --> LLMTransform["llm.complete()"]
    LLMTransform --> TransformedQuery["transformed_query_str"]
    TransformedQuery --> LinkupSearch["linkup_tool.search()"]
    LinkupSearch --> SearchResults["search_results"]
    SearchResults --> CombinedText["relevant_text + search_text"]
```

**Sources:** [corrective-rag/workflow.py:142-156](), [corrective-rag/workflow.py:71-80]()

## User Interface Components

### Document Processing Pipeline

The Streamlit application provides a complete document processing pipeline for PDF files with real-time indexing and chat interface.

```mermaid
graph TD
    FileUploader["st.file_uploader()"] --> TempFile["tempfile.TemporaryDirectory()"]
    TempFile --> SimpleDirectoryReader["SimpleDirectoryReader()"]
    SimpleDirectoryReader --> Documents["documents"]
    
    subgraph "Index Creation"
        QdrantClient["qdrant_client.QdrantClient()"]
        VectorStore["QdrantVectorStore"]
        EmbedModel["FastEmbedEmbedding"]
        StorageContext["StorageContext"]
    end
    
    Documents --> VectorStoreIndex["VectorStoreIndex.from_documents()"]
    QdrantClient --> VectorStore
    VectorStore --> StorageContext
    EmbedModel --> StorageContext
    StorageContext --> VectorStoreIndex
    
    VectorStoreIndex --> WorkflowInit["CorrectiveRAGWorkflow()"]
    WorkflowInit --> SessionCache["st.session_state.file_cache"]
```

**Sources:** [corrective-rag/app.py:71-98](), [corrective-rag/app.py:140-156]()

### Chat Interface and Logging

The application includes comprehensive logging of workflow execution and a streaming chat interface.

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Chat History | `st.session_state.messages` | Persist conversation state |
| Workflow Logs | `st.session_state.workflow_logs` | Capture workflow execution details |
| Async Execution | `asyncio.run(run_workflow())` | Handle async workflow execution |
| Log Capture | `redirect_stdout()` | Capture workflow print statements |

**Sources:** [corrective-rag/app.py:101-112](), [corrective-rag/app.py:193-235]()

## Configuration and Dependencies

### Model Configuration

The system uses specific models optimized for the corrective RAG workflow:

- **LLM**: `Ollama(model="deepseek-r1:7b", request_timeout=120.0)`
- **Embeddings**: `FastEmbedEmbedding(model_name="BAAI/bge-large-en-v1.5")`
- **Vector Store**: `QdrantVectorStore` with local Qdrant instance

**Sources:** [corrective-rag/app.py:49-51](), [corrective-rag/app.py:75-87]()

### External Service Integration

The system integrates with Linkup API for deep web search capabilities:

```python
LinkupToolSpec(
    api_key=linkup_api_key,
    depth="deep",
    output_type="searchResults"
)
```

**Sources:** [corrective-rag/workflow.py:94-98]()

### Session Management

The application maintains workflow state across user sessions using Streamlit's session state system with file caching and UUID-based session identification.

**Sources:** [corrective-rag/app.py:33-46](), [corrective-rag/app.py:148-156]()

---

# Page: Agentic RAG

# Agentic RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic_rag/README.md](agentic_rag/README.md)

</details>



## Purpose and Scope

This document covers the Agentic RAG system, which implements a multi-agent Retrieval-Augmented Generation solution using CrewAI framework. The system combines document-based knowledge retrieval with web search fallback capabilities, supporting both DeepSeek-R1 and Llama 3.2 models for local inference.

The Agentic RAG differs from other RAG implementations in this repository by using an agent-based approach for orchestrating retrieval and response generation. For basic document RAG implementations, see [Document Chat RAG](#2.5). For self-correcting RAG without agents, see [Corrective RAG](#2.3).

Sources: [agentic_rag/README.md:1-43]()

## System Architecture

The Agentic RAG system implements a multi-agent architecture where CrewAI agents coordinate document search and web search operations. The system follows a hierarchical fallback pattern, attempting document retrieval first before escalating to web search.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "User Interface Layer"
        streamlit_deepseek["app_deep_seek.py"]
        streamlit_llama["app_llama3.2.py"]
    end
    
    subgraph "Agent Orchestration Layer"
        crewai_framework["CrewAI Framework"]
        document_agent["Document Search Agent"]
        web_agent["Web Search Agent"]
        coordinator_agent["Coordinator Agent"]
    end
    
    subgraph "Document Processing Pipeline"
        chonkie_chunker["Chonkie Semantic Chunker"]
        fastembed_embedder["FastEmbed Embeddings"]
        qdrant_vectorstore["Qdrant Vector Store"]
        markitdown_processor["MarkItDown Processor"]
    end
    
    subgraph "External Services"
        firecrawl_api["FireCrawl API"]
        deepseek_model["DeepSeek-R1 Model"]
        llama_model["Llama 3.2 Model"]
    end
    
    streamlit_deepseek --> crewai_framework
    streamlit_llama --> crewai_framework
    crewai_framework --> document_agent
    crewai_framework --> web_agent
    crewai_framework --> coordinator_agent
    
    document_agent --> qdrant_vectorstore
    web_agent --> firecrawl_api
    
    chonkie_chunker --> fastembed_embedder
    fastembed_embedder --> qdrant_vectorstore
    markitdown_processor --> chonkie_chunker
    
    coordinator_agent --> deepseek_model
    coordinator_agent --> llama_model
```

Sources: [agentic_rag/README.md:1-43]()

## Agent Components and Workflow

The system employs multiple specialized agents that work together to provide comprehensive RAG capabilities. Each agent has specific responsibilities within the retrieval and generation pipeline.

### Agent Workflow Diagram

```mermaid
flowchart TD
    user_query["User Query Input"]
    
    subgraph "Agent Decision Flow"
        coordinator["Coordinator Agent"]
        doc_search["Document Search Agent"]
        web_search["Web Search Agent"]
        response_gen["Response Generation Agent"]
    end
    
    subgraph "Data Sources"
        local_docs["Local Document Store"]
        web_results["Web Search Results"]
    end
    
    subgraph "Processing Tools"
        qdrant_search["qdrant-client Search"]
        firecrawl_tool["FireCrawl Web Tool"]
        crewai_tools["CrewAI Tools"]
    end
    
    user_query --> coordinator
    coordinator --> doc_search
    doc_search --> qdrant_search
    qdrant_search --> local_docs
    
    coordinator --> web_search
    web_search --> firecrawl_tool
    firecrawl_tool --> web_results
    
    local_docs --> response_gen
    web_results --> response_gen
    response_gen --> coordinator
    
    coordinator --> user_response["Final Response"]
```

Sources: [agentic_rag/README.md:1-43]()

## Document Processing Pipeline

The document processing pipeline transforms raw documents into searchable vector representations using semantic chunking and embedding generation.

### Processing Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `markitdown` | Document format conversion | Converts various formats to markdown |
| `chonkie[semantic]` | Semantic text chunking | Intelligently splits documents by meaning |
| `fastembed` | Embedding generation | Creates vector representations |
| `qdrant-client` | Vector storage and retrieval | Manages similarity search operations |

### Document Processing Flow

```mermaid
graph LR
    raw_docs["Raw Documents"]
    markitdown_conv["MarkItDown Converter"]
    semantic_chunks["Chonkie Semantic Chunker"]
    embed_gen["FastEmbed Generator"]
    vector_store["Qdrant Vector Store"]
    
    raw_docs --> markitdown_conv
    markitdown_conv --> semantic_chunks
    semantic_chunks --> embed_gen
    embed_gen --> vector_store
    
    subgraph "Search Operations"
        query_embed["Query Embedding"]
        similarity_search["Similarity Search"]
        relevant_chunks["Relevant Chunks"]
    end
    
    vector_store --> similarity_search
    query_embed --> similarity_search
    similarity_search --> relevant_chunks
```

Sources: [agentic_rag/README.md:21-25]()

## Fallback Mechanisms

The system implements a hierarchical fallback strategy where document search is attempted first, followed by web search if insufficient relevant information is found in the local knowledge base.

### Fallback Decision Logic

```mermaid
graph TD
    query_received["Query Received"]
    doc_search_attempt["Document Search via Qdrant"]
    relevance_check{"Relevance Threshold Met?"}
    doc_response["Generate Response from Docs"]
    web_search_trigger["Trigger Web Search Agent"]
    firecrawl_search["FireCrawl API Search"]
    web_response["Generate Response from Web"]
    final_synthesis["Synthesize Final Response"]
    
    query_received --> doc_search_attempt
    doc_search_attempt --> relevance_check
    relevance_check -->|Yes| doc_response
    relevance_check -->|No| web_search_trigger
    web_search_trigger --> firecrawl_search
    firecrawl_search --> web_response
    doc_response --> final_synthesis
    web_response --> final_synthesis
```

Sources: [agentic_rag/README.md:3-4]()

## Model Support and Configuration

The system supports two model backends with separate application entry points for each configuration.

### Model Configuration Matrix

| Model | Entry Point | Local Execution | Use Case |
|-------|-------------|-----------------|----------|
| DeepSeek-R1 | `app_deep_seek.py` | Yes | Advanced reasoning tasks |
| Llama 3.2 | `app_llama3.2.py` | Yes | General purpose inference |

### Application Startup Commands

```bash
# DeepSeek-R1 configuration
streamlit run app_deep_seek.py

# Llama 3.2 configuration  
streamlit run app_llama3.2.py
```

Sources: [agentic_rag/README.md:28-29]()

## Dependencies and External Integrations

### Core Dependencies

| Package | Version Requirement | Purpose |
|---------|-------------------|---------|
| `crewai` | Latest | Multi-agent orchestration framework |
| `crewai-tools` | Latest | Pre-built tools for agents |
| `chonkie[semantic]` | Latest | Semantic text chunking |
| `markitdown` | Latest | Document format conversion |
| `qdrant-client` | Latest | Vector database operations |
| `fastembed` | Latest | Embedding generation |

### External API Requirements

- **FireCrawl API**: Web search and crawling capabilities
- **Python**: Version 3.11 or later required

Sources: [agentic_rag/README.md:17-25]()

## Setup and Configuration

### Installation Process

1. **API Key Configuration**
   - Obtain FireCrawl API key from https://www.firecrawl.dev/i/api
   - Configure environment variables for API access

2. **Dependency Installation**
   ```bash
   pip install crewai crewai-tools chonkie[semantic] markitdown qdrant-client fastembed
   ```

3. **Application Launch**
   - Choose model backend: `app_deep_seek.py` or `app_llama3.2.py`
   - Launch via Streamlit interface

### Configuration Files

The system uses separate application files for different model configurations:
- [agentic_rag/app_deep_seek.py]() - DeepSeek-R1 model interface
- [agentic_rag/app_llama3.2.py]() - Llama 3.2 model interface

Sources: [agentic_rag/README.md:15-30]()

---

# Page: Voice-Enabled and Document RAG

# Voice-Enabled and Document RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [document-chat-rag/README.md](document-chat-rag/README.md)
- [rag-voice-agent/.env.example](rag-voice-agent/.env.example)
- [rag-voice-agent/README.md](rag-voice-agent/README.md)
- [rag-voice-agent/docs/DeepSeek.pdf](rag-voice-agent/docs/DeepSeek.pdf)
- [rag-voice-agent/requirements.txt](rag-voice-agent/requirements.txt)
- [rag-voice-agent/voice_agent.py](rag-voice-agent/voice_agent.py)
- [rag-voice-agent/voice_agent_openai.py](rag-voice-agent/voice_agent_openai.py)

</details>



This page covers RAG implementations that focus on voice interaction and document-specific processing capabilities. These systems demonstrate how traditional text-based RAG can be extended with real-time voice interfaces and optimized document handling workflows.

## Overview

The repository includes two main voice-enabled and document-focused RAG implementations:

1. **RAG Voice Agent**: Real-time voice interaction with document RAG using LiveKit
2. **Document Chat RAG**: Streamlined document chat interface using Llama 3.3 and Qdrant

Each implementation addresses different aspects of making RAG systems more accessible through voice interfaces and efficient document processing.

## RAG Voice Agent

The RAG Voice Agent provides real-time voice interaction with document RAG capabilities using LiveKit for WebRTC communication and various AI services for speech processing and response generation.

### Voice Agent Architecture

```mermaid
graph TB
    subgraph "RAG Voice Agent System"
        LiveKitRoom["LiveKit Room"] --> VoicePipelineAgent["VoicePipelineAgent"]
        
        subgraph "Speech Processing Pipeline"
            VAD["silero.VAD"] --> STT["Speech-to-Text"]
            STT --> LLM["LlamaIndex LLM"]
            LLM --> TTS["cartesia.TTS"]
        end
        
        subgraph "Document RAG Components"
            DocsDir["docs/"] --> SimpleDirectoryReader["SimpleDirectoryReader"]
            SimpleDirectoryReader --> VectorStoreIndex["VectorStoreIndex"]
            VectorStoreIndex --> StorageContext["StorageContext"]
            StorageContext --> ChatEngine["chat_engine"]
        end
        
        subgraph "Storage Layer"
            PERSIST_DIR["./chat-engine-storage"] --> StorageContext
            HuggingFaceEmbedding["BAAI/bge-small-en-v1.5"] --> VectorStoreIndex
        end
        
        VoicePipelineAgent --> VAD
        VoicePipelineAgent --> STT
        VoicePipelineAgent --> LLM
        VoicePipelineAgent --> TTS
        LLM --> ChatEngine
    end
    
    subgraph "Implementation Variants"
        AssemblyAISTT["assemblyai.STT()"]
        OpenAISTT["openai.STT()"]
        OllamaLLM["Ollama(gemma3)"]
        CartesiaTTS["cartesia.TTS(sonic-2)"]
    end
    
    STT -.-> AssemblyAISTT
    STT -.-> OpenAISTT
    LLM --> OllamaLLM
    TTS --> CartesiaTTS
```

Sources: [rag-voice-agent/voice_agent.py](), [rag-voice-agent/voice_agent_openai.py]()

### Key Features

- Real-time voice interaction using LiveKit WebRTC protocol
- Document indexing and persistent storage with `PERSIST_DIR = "./chat-engine-storage"`
- Two STT implementations: AssemblyAI and OpenAI
- Local LLM support via Ollama with Gemma3 model
- High-quality TTS using Cartesia's Sonic-2 model
- Automatic voice activity detection using Silero VAD

### Implementation Details

The system uses the `VoicePipelineAgent` class to orchestrate the voice interaction pipeline:

```python
agent = VoicePipelineAgent(
    vad=ctx.proc.userdata["vad"],
    stt=assemblyai.STT(),  # or openai.STT()
    llm=llama_index.LLM(chat_engine=chat_engine),
    tts=cartesia.TTS(
        model="sonic-2",
        voice="794f9389-aac1-45b6-b726-9d9369183238",
    ),
    chat_ctx=chat_context,
)
```

Document processing and index creation occurs during startup:

```python
# check if storage already exists
PERSIST_DIR = "./chat-engine-storage"
if not os.path.exists(PERSIST_DIR):
    # load the documents and create the index
    documents = SimpleDirectoryReader("docs").load_data()
    index = VectorStoreIndex.from_documents(documents)
    # store it for later
    index.storage_context.persist(persist_dir=PERSIST_DIR)
else:
    # load the existing index
    storage_context = StorageContext.from_defaults(persist_dir=PERSIST_DIR)
    index = load_index_from_storage(storage_context)
```

Sources: [rag-voice-agent/voice_agent.py:69-78](), [rag-voice-agent/voice_agent.py:33-44]()

## Document Chat RAG

Document Chat RAG provides a streamlined interface for chatting with documents using Llama 3.3 and Qdrant vector database, designed for efficient document processing and retrieval.

### Document Chat Architecture

```mermaid
graph TB
    subgraph "Document Chat RAG System"
        StreamlitUI["Streamlit UI"] --> QueryInterface["Query Interface"]
        
        subgraph "Document Processing"
            DocumentUpload["Document Upload"] --> SimpleDirectoryReader["SimpleDirectoryReader"]
            SimpleDirectoryReader --> DocumentProcessing["Document Processing"]
            DocumentProcessing --> VectorStoreIndex["VectorStoreIndex"]
        end
        
        subgraph "Vector Storage Layer"
            QdrantDocker["qdrant/qdrant Docker"] --> QdrantDB["Qdrant Vector DB"]
            QdrantDB --> VectorStorage["Vector Storage"]
            VectorStoreIndex --> VectorStorage
        end
        
        subgraph "LLM and Embedding"
            OllamaServer["Ollama Server"] --> Llama33["llama3.3 Model"]
            HuggingFaceEmbedding["HuggingFace Embeddings"] --> VectorStoreIndex
        end
        
        subgraph "Query Processing"
            QueryInterface --> RetrievalEngine["Retrieval Engine"]
            RetrievalEngine <--> VectorStorage
            RetrievalEngine --> ResponseGeneration["Response Generation"]
            ResponseGeneration --> Llama33
        end
        
        ResponseGeneration --> ChatResponse["Chat Response"]
        ChatResponse --> StreamlitUI
    end
```

Sources: [document-chat-rag/README.md]()

### Key Features

- Llama 3.3 70B model integration via Ollama for local inference
- Qdrant vector database for efficient similarity search and storage
- Streamlit-based web interface for document upload and chat
- Persistent document indexing and storage
- Support for multiple document formats

### Implementation Details

The system requires specific setup for Ollama and Qdrant:

**Ollama Setup:**
```bash
# setup ollama on linux 
curl -fsSL https://ollama.com/install.sh | sh
# pull llama 3.3:70B
ollama pull llama3.3 
```

**Qdrant Vector Database Setup:**
```bash
docker run -p 6333:6333 -p 6334:6334 \
-v $(pwd)/qdrant_storage:/qdrant/storage:z \
qdrant/qdrant
```

**Required Dependencies:**
- `streamlit` for the web interface
- `ollama` for local LLM integration  
- `llama-index-vector-stores-qdrant` for vector storage

The system leverages LlamaIndex for document processing and query handling with Qdrant as the vector store backend for efficient retrieval operations.

Sources: [document-chat-rag/README.md:18-36]()

## Implementation Comparison

The two voice-enabled and document RAG systems serve different use cases and deployment scenarios.

### Technical Architecture Comparison

```mermaid
graph LR
    subgraph "RAG Voice Agent"
        direction TB
        RVA_LiveKit["LiveKit WebRTC"] --> RVA_Pipeline["VoicePipelineAgent"]
        RVA_Pipeline --> RVA_VAD["silero.VAD"]
        RVA_Pipeline --> RVA_STT["assemblyai.STT/openai.STT"]
        RVA_Pipeline --> RVA_LLM["llama_index.LLM"]
        RVA_Pipeline --> RVA_TTS["cartesia.TTS"]
        RVA_LLM --> RVA_ChatEngine["chat_engine"]
        RVA_ChatEngine --> RVA_Storage["./chat-engine-storage"]
    end
    
    subgraph "Document Chat RAG"
        direction TB
        DCR_Streamlit["Streamlit UI"] --> DCR_Query["Query Interface"]
        DCR_Query --> DCR_Retrieval["Retrieval Engine"]
        DCR_Retrieval --> DCR_Qdrant["Qdrant Vector DB"]
        DCR_Retrieval --> DCR_Ollama["Ollama(llama3.3)"]
        DCR_Documents["SimpleDirectoryReader"] --> DCR_Index["VectorStoreIndex"]
        DCR_Index --> DCR_Qdrant
    end
```

Sources: [rag-voice-agent/voice_agent.py](), [document-chat-rag/README.md]()

### Feature and Component Comparison

| Component | RAG Voice Agent | Document Chat RAG |
|-----------|----------------|-------------------|
| **Interface** | Real-time voice (LiveKit) | Web UI (Streamlit) |
| **STT Provider** | AssemblyAI or OpenAI | Not applicable |
| **TTS Provider** | Cartesia Sonic-2 | Not applicable |
| **LLM** | Gemma3 via Ollama | Llama 3.3 70B via Ollama |
| **Vector Store** | Local storage via LlamaIndex | Qdrant Docker container |
| **Document Processing** | `SimpleDirectoryReader("docs")` | `SimpleDirectoryReader` (upload) |
| **Persistence** | `./chat-engine-storage` | Qdrant persistent storage |
| **Deployment** | LiveKit room-based | Local web server |
| **Real-time Capability** | Voice activity detection | Text-based only |

### Voice Pipeline Components

The RAG Voice Agent implements a sophisticated voice processing pipeline:

```mermaid
graph TD
    subgraph "Voice Processing Pipeline"
        AudioInput["Audio Input"] --> VAD["silero.VAD.load()"]
        VAD --> STTDecision{"`Voice Activity\nDetected?`"}
        STTDecision -->|Yes| STTProcess["STT Processing"]
        STTDecision -->|No| VAD
        
        STTProcess --> AssemblyAI["assemblyai.STT()"]
        STTProcess --> OpenAI["openai.STT()"]
        
        AssemblyAI --> TextQuery["Text Query"]
        OpenAI --> TextQuery
        
        TextQuery --> ChatEngine["chat_engine.chat()"]
        ChatEngine --> LLMResponse["LLM Response"]
        LLMResponse --> TTSProcess["TTS Processing"]
        TTSProcess --> CartesiaTTS["cartesia.TTS(sonic-2)"]
        CartesiaTTS --> AudioOutput["Audio Output"]
    end
    
    subgraph "Document Context"
        VectorIndex["VectorStoreIndex"] --> ChatEngine
        DocsStorage["./chat-engine-storage"] --> VectorIndex
    end
```

Sources: [rag-voice-agent/voice_agent.py:47-48](), [rag-voice-agent/voice_agent.py:68-78]()

## Integration and Deployment Patterns

Both systems demonstrate different approaches to deploying RAG capabilities with distinct infrastructure requirements and use cases.

### Deployment Architecture Comparison

```mermaid
graph TB
    subgraph "RAG Voice Agent Deployment"
        direction TB
        LiveKitCloud["LiveKit Cloud/Self-hosted"] --> LiveKitRoom["LiveKit Room"]
        LiveKitRoom --> VoiceClient["Voice Client"]
        
        subgraph "Backend Services"
            VoiceAgentProcess["voice_agent.py process"] --> OllamaService["Ollama Service"]
            VoiceAgentProcess --> AssemblyAIAPI["AssemblyAI API"]
            VoiceAgentProcess --> CartesiaAPI["Cartesia API"]
            VoiceAgentProcess --> LocalStorage["./chat-engine-storage"]
        end
        
        VoiceClient <--> VoiceAgentProcess
    end
    
    subgraph "Document Chat RAG Deployment"
        direction TB
        StreamlitServer["Streamlit Server"] --> WebBrowser["Web Browser"]
        
        subgraph "Backend Services"
            StreamlitApp["Streamlit App"] --> OllamaLocal["Local Ollama Server"]
            StreamlitApp --> QdrantContainer["Qdrant Docker Container"]
            StreamlitApp --> DocumentStorage["Document Storage"]
        end
        
        WebBrowser <--> StreamlitApp
    end
```

### Configuration Requirements

**RAG Voice Agent Environment Variables:**
```bash
CARTESIA_API_KEY=your_cartesia_api_key
ASSEMBLYAI_API_KEY=your_assemblyai_api_key  # for voice_agent.py
OPENAI_API_KEY=your_openai_api_key          # for voice_agent_openai.py
LIVEKIT_URL=your_livekit_url
LIVEKIT_API_KEY=your_livekit_api_key
LIVEKIT_API_SECRET=your_livekit_api_secret
```

**Document Chat RAG Setup Commands:**
```bash
# Ollama setup
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3.3

# Qdrant setup
docker run -p 6333:6333 -p 6334:6334 \
-v $(pwd)/qdrant_storage:/qdrant/storage:z \
qdrant/qdrant

# Python dependencies
pip install streamlit ollama llama-index-vector-stores-qdrant
```

### Use Case Scenarios

| Scenario | Recommended System | Key Benefits |
|----------|-------------------|--------------|
| **Real-time Voice Assistance** | RAG Voice Agent | Hands-free operation, natural conversation flow |
| **Document Analysis Workflows** | Document Chat RAG | Simple setup, persistent storage, web interface |
| **Accessibility Applications** | RAG Voice Agent | Voice-first interface, real-time interaction |
| **Knowledge Base Querying** | Document Chat RAG | Traditional chat interface, document upload |
| **Mobile/Remote Access** | RAG Voice Agent | WebRTC support, cross-platform voice |
| **Batch Document Processing** | Document Chat RAG | Qdrant scalability, multiple document support |

Sources: [rag-voice-agent/.env.example](), [rag-voice-agent/README.md:47-81](), [document-chat-rag/README.md:18-36]()

## Comparison of RAG Implementations

### Feature Comparison

```mermaid
graph LR
    subgraph "Specialized RAG Implementations"
        direction TB
        
        subgraph "Trustworthy RAG"
            TR["Trustworthy RAG"]
            TR --> TR_F1["Trustworthiness Scoring"]
            TR --> TR_F2["Confidence Assessment"]
            TR --> TR_F3["PDF Document Support"]
        end
        
        subgraph "GitHub RAG"
            GR["GitHub RAG"]
            GR --> GR_F1["Code Repository Analysis"]
            GR --> GR_F2["Repository Structure Understanding"]
            GR --> GR_F3["Code-specific Context"]
        end
        
        subgraph "Colivara Website RAG"
            CW["Colivara Website RAG"]
            CW --> CW_F1["Web Page Analysis"]
            CW --> CW_F2["Visual Understanding"]
            CW --> CW_F3["Multimodal Processing"]
        end
        
        subgraph "Agentic RAG"
            AR["Agentic RAG DeepSeek"]
            AR --> AR_F1["Multi-agent System"]
            AR --> AR_F2["Tool Integration"]
            AR --> AR_F3["Fallback Mechanisms"]
        end
    end
```

Sources: [trustworthy-rag/app.py](), [github-rag/app.py](), [Colivara-deepseek-website-RAG/app.py](), [agentic_rag_deepseek/app_deep_seek.py]()

### Model and Technology Comparison

| RAG Implementation | Primary LLM | Embedding Model | Key Technologies | Data Sources |
|-------------------|-------------|----------------|-----------------|--------------|
| Trustworthy RAG | GPT-4o (via Cleanlab TLM) | BAAI/bge-large-en-v1.5 | Cleanlab TLM, LlamaParse | PDF documents |
| GitHub RAG | Llama3 (local) or OpenAI (cloud) | BAAI/bge-large-en-v1.5 | GitIngest, MarkdownNodeParser | GitHub repositories |
| Colivara Website RAG | DeepSeek-Janus-Pro | ColiVara embeddings | Firecrawl, ColiVara, Janus VLM | Web pages |
| Agentic RAG | DeepSeek-r1:7b (Ollama) | Not specified | CrewAI, SerperDevTool | PDF documents, web search |

Sources: [trustworthy-rag/app.py:33-41](), [github-rag/app_local.py:28](), [github-rag/app.py](), [Colivara-deepseek-website-RAG/rag_code.py:52-57](), [agentic_rag_deepseek/app_deep_seek.py:14-18]()

### Use Case Comparison

| RAG Implementation | Primary Use Cases | Key Strengths | Limitations |
|-------------------|------------------|---------------|-------------|
| Trustworthy RAG | Content where reliability is critical; Fact verification | Adds transparency with confidence scoring; Explains reasoning | Requires Cleanlab API key; More computationally expensive |
| GitHub RAG | Developer documentation; Code understanding; Technical Q&A | Specialized for code repositories; Understands repo structure | Limited to GitHub repositories; Text-only understanding |
| Colivara Website RAG | Web content analysis; Visual information extraction | Handles web content; Multimodal understanding | Requires multiple API keys; Complex architecture |
| Agentic RAG | Complex queries; Multi-step reasoning; Research questions | Combines document and web search; Parallel information gathering | More complex to deploy and maintain; Requires local Ollama setup |

Sources: Analysis based on all implementation files

## Integration and Deployment Flow

```mermaid
graph TD
    subgraph "Document Processing Layer"
        Github["GitHub Repositories"] --> GitIngest["GitIngest"]
        PDFDocs["PDF Documents"] --> LlamaParse["LlamaParse"]
        WebPages["Web Pages"] --> Firecrawl["Firecrawl"]
        
        GitIngest --> ProcessedRepo["Processed Repository"]
        LlamaParse --> ProcessedDocs["Processed Documents"]
        Firecrawl --> Screenshots["Web Screenshots"]
        Screenshots --> PDFConverter["PDF Converter"] 
        PDFConverter --> WebPDF["Web as PDF"]
    end
    
    subgraph "Embedding Layer"
        ProcessedRepo --> HuggingFace["HuggingFace Embedding"]
        ProcessedDocs --> HuggingFace
        WebPDF --> ColiVara["ColiVara Processor"]
        
        HuggingFace --> VectorDB["Vector Storage"]
        ColiVara --> ColiCollection["ColiVara Collection"]
    end
    
    subgraph "Retrieval Layer"
        Query["User Query"] --> TrustworthyRetrieval["Trustworthy RAG Retriever"]
        Query --> GithubRetrieval["GitHub RAG Retriever"]
        Query --> WebsiteRetrieval["Website RAG Retriever"]
        Query --> AgenticRetrieval["Agentic RAG Retriever"]
        
        TrustworthyRetrieval <--> VectorDB
        GithubRetrieval <--> VectorDB
        WebsiteRetrieval <--> ColiCollection
        AgenticRetrieval <--> VectorDB
        AgenticRetrieval <--> WebSearch["Web Search API"]
    end
    
    subgraph "Response Generation Layer"
        TrustworthyRetrieval --> CleanlabTLM["Cleanlab TLM (GPT-4o)"]
        GithubRetrieval --> LlamaLLM["Llama-3/OpenAI"]
        WebsiteRetrieval --> DeepSeekJanus["DeepSeek Janus"]
        AgenticRetrieval --> DeepSeekR1["DeepSeek-r1 (Ollama)"]
        
        CleanlabTLM --> TrustworthyResult["Response + Trust Score"]
        LlamaLLM --> GithubResult["Repository Insights"]
        DeepSeekJanus --> WebsiteResult["Visual+Text Analysis"]
        DeepSeekR1 --> AgenticResult["Comprehensive Answer"]
    end
    
    subgraph "UI Layer (Streamlit)"
        TrustworthyResult --> UI["User Interface"]
        GithubResult --> UI
        WebsiteResult --> UI
        AgenticResult --> UI
    end
```

Sources: [trustworthy-rag/app.py](), [github-rag/app.py](), [Colivara-deepseek-website-RAG/app.py](), [agentic_rag_deepseek/app_deep_seek.py]()

## Conclusion

The repository provides a diverse set of specialized RAG implementations beyond the core offerings. Each implementation addresses specific use cases and challenges:

- **Trustworthy RAG** adds confidence scoring and explanation to ensure reliable responses
- **GitHub RAG** enables natural language interaction with code repositories
- **Colivara Website RAG** brings multimodal understanding to web content
- **Agentic RAG with DeepSeek** demonstrates the power of collaborative agents in information retrieval

These implementations showcase different approaches to enhancing the basic RAG paradigm with specialized capabilities such as trustworthiness assessment, domain-specific understanding, multimodal processing, and agent-based coordination.

---

# Page: Model Comparison and Evaluation

# Model Comparison and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code-model-comparison/.env.example](code-model-comparison/.env.example)
- [code-model-comparison/app.py](code-model-comparison/app.py)
- [code-model-comparison/code_evaluation_opik.py](code-model-comparison/code_evaluation_opik.py)
- [code-model-comparison/code_ingestion.py](code-model-comparison/code_ingestion.py)
- [code-model-comparison/model_service.py](code-model-comparison/model_service.py)
- [code-model-comparison/pyproject.toml](code-model-comparison/pyproject.toml)
- [code-model-comparison/uv.lock](code-model-comparison/uv.lock)
- [gpt-oss-vs-qwen3/app.py](gpt-oss-vs-qwen3/app.py)
- [gpt-oss-vs-qwen3/code_evaluation_opik.py](gpt-oss-vs-qwen3/code_evaluation_opik.py)
- [gpt-oss-vs-qwen3/model_service.py](gpt-oss-vs-qwen3/model_service.py)
- [gpt-oss-vs-qwen3/pyproject.toml](gpt-oss-vs-qwen3/pyproject.toml)
- [gpt-oss-vs-qwen3/test_system.py](gpt-oss-vs-qwen3/test_system.py)
- [gpt-oss-vs-qwen3/uv.lock](gpt-oss-vs-qwen3/uv.lock)

</details>



This document covers the model comparison and evaluation systems within the AI Engineering Hub repository. These systems provide interactive interfaces and automated evaluation frameworks for comparing different AI models across reasoning tasks and code generation capabilities.

The repository includes two primary comparison systems: GPT-OSS vs Qwen3 reasoning comparison and multi-model code generation comparison with GitHub repository context.

## Overview of Model Comparison Systems

The AI Engineering Hub includes specialized model comparison systems designed to benchmark and analyze the performance of language models across different domains:

1. **Reasoning Model Comparison** - Side-by-side comparison of reasoning capabilities between models
2. **Code Generation Model Comparison** - Evaluation of code generation quality with repository context
3. **Interactive Evaluation** - Real-time evaluation using Opik framework with detailed metrics
4. **Thinking Process Visualization** - Display of model reasoning chains and thought processes

### Model Comparison Architecture

```mermaid
graph TB
    subgraph "Model Comparison Systems"
        direction TB
        
        ReasoningComp["gpt-oss-vs-qwen3"]
        CodeComp["code-model-comparison"]
        
        subgraph "GPT-OSS vs Qwen3 System"
            ReasoningApp["app.py"]
            ReasoningModels["model_service.py"]
            ReasoningEval["code_evaluation_opik.py"]
        end
        
        subgraph "Code Generation System"
            CodeApp["app.py"]
            CodeModels["model_service.py"]  
            CodeIngestion["code_ingestion.py"]
            CodeEval["code_evaluation_opik.py"]
        end
        
        subgraph "External Services"
            OpenRouter["OpenRouter API"]
            OpikFramework["Opik Framework"]
            GitIngest["GitIngest"]
        end
        
        ReasoningComp --> ReasoningApp
        ReasoningComp --> ReasoningModels
        ReasoningComp --> ReasoningEval
        
        CodeComp --> CodeApp
        CodeComp --> CodeModels
        CodeComp --> CodeIngestion
        CodeComp --> CodeEval
        
        ReasoningModels --> OpenRouter
        CodeModels --> OpenRouter
        CodeIngestion --> GitIngest
        ReasoningEval --> OpikFramework
        CodeEval --> OpikFramework
    end
```

Sources:
- [gpt-oss-vs-qwen3/app.py]()
- [gpt-oss-vs-qwen3/model_service.py]()
- [code-model-comparison/app.py]()
- [code-model-comparison/model_service.py]()

## Core Evaluation Components

The evaluation systems are built around several key components that work together to provide comprehensive assessment of model performance across reasoning and code generation tasks.

### Opik Integration for Evaluation

Both comparison systems leverage the Opik framework for tracking and assessing LLM performance. Opik provides structured evaluation with detailed metrics and reasoning analysis.

### Evaluation Metrics

The evaluation systems use specialized metrics tailored to their respective domains:

#### Reasoning Evaluation Metrics

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Logical Reasoning | Assesses coherence and validity of logical steps | `logical_reasoning_metric` in `GEval` |
| Factual Accuracy | Evaluates correctness of factual claims | `factual_accuracy_metric` in `GEval` |
| Coherence | Measures structure and clarity of response | `coherence_metric` in `GEval` |
| Depth of Analysis | Assesses thoroughness and insight | `depth_of_analysis_metric` in `GEval` |

#### Code Generation Evaluation Metrics

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Correctness | Functional correctness and completeness | `correctness_metric` in `GEval` |
| Readability | Code formatting, naming, and documentation | `readability_metric` in `GEval` |
| Best Practices | Error handling, security, and modularity | `best_practices_metric` in `GEval` |

Sources:
- [gpt-oss-vs-qwen3/code_evaluation_opik.py:44-70]()
- [code-model-comparison/code_evaluation_opik.py:44-63]()

## GPT-OSS vs Qwen3 Reasoning Comparison

This system provides a comprehensive framework for comparing reasoning capabilities between GPT-OSS and Qwen3 models. The evaluation uses OpenRouter for model access and includes thinking process visualization.

### System Architecture and Components

GPT-OSS vs Qwen3 Reasoning System Architecture

```mermaid
graph TD
    subgraph "gpt-oss-vs-qwen3 System"
        StreamlitApp["app.py (Streamlit Interface)"]
        ModelService["model_service.py"]
        EvaluationService["code_evaluation_opik.py"]
        
        subgraph "Available Models"
            GPToss20B["GPT-oss-20B"]
            Qwen3Thinking["Qwen3-Thinking"] 
            GPToss120B["GPT-oss-120B"]
        end
        
        subgraph "Core Functions"
            GetModelResponse["get_model_response_async()"]
            GetParallelResponses["get_parallel_responses()"]
            EvaluateReasoning["evaluate_reasoning()"]
        end
        
        subgraph "External Services"
            OpenRouterAPI["OpenRouter API"]
            OpikGEval["Opik GEval Framework"]
        end
        
        StreamlitApp --> ModelService
        StreamlitApp --> EvaluationService
        
        ModelService --> GetModelResponse
        ModelService --> GetParallelResponses
        ModelService --> OpenRouterAPI
        
        EvaluationService --> EvaluateReasoning
        EvaluationService --> OpikGEval
        
        GetModelResponse --> GPToss20B
        GetModelResponse --> Qwen3Thinking
        GetModelResponse --> GPToss120B
    end
```

Sources:
- [gpt-oss-vs-qwen3/app.py:6-8]()
- [gpt-oss-vs-qwen3/model_service.py:7-11]()
- [gpt-oss-vs-qwen3/code_evaluation_opik.py:4]()

### Implementation Details

The GPT-OSS vs Qwen3 reasoning comparison system includes the following components:

1. **Available Models**: The system supports multiple reasoning models through OpenRouter:
   ```python
   AVAILABLE_MODELS = {
       "GPT-oss-20B": "openrouter/openai/gpt-oss-20b",
       "Qwen3-Thinking": "openrouter/qwen/qwen3-235b-a22b-thinking-2507", 
       "GPT-oss-120B": "openrouter/openai/gpt-oss-120b",
   }
   ```

2. **Core Functions**:
   - `get_model_response_async()`: Handles asynchronous model requests with reasoning tokens
   - `get_parallel_responses()`: Enables side-by-side comparison of two models
   - `evaluate_reasoning()`: Implements comprehensive reasoning evaluation

3. **Reasoning Token Support**: The system extracts and displays thinking processes:
   - Reasoning content extraction from model responses
   - Expandable thinking process display in Streamlit interface
   - Support for high-effort reasoning through API parameters

4. **Evaluation Metrics**: Four-dimensional reasoning assessment:
   - Logical reasoning consistency and validity
   - Factual accuracy of claims and information
   - Coherence of structure and clarity
   - Depth of analysis and thoroughness

Sources:
- [gpt-oss-vs-qwen3/model_service.py:7-11]()
- [gpt-oss-vs-qwen3/model_service.py:14-61]()
- [gpt-oss-vs-qwen3/model_service.py:63-72]()
- [gpt-oss-vs-qwen3/code_evaluation_opik.py:4-32]()

## Code Generation Model Comparison

This system provides a comprehensive framework for comparing code generation capabilities across multiple models with GitHub repository context ingestion and detailed evaluation metrics.

### Code Generation System Architecture

Code Generation Model Comparison System

```mermaid
graph TD
    subgraph "code-model-comparison System"
        StreamlitApp["app.py (Streamlit Interface)"]
        ModelService["model_service.py"] 
        CodeIngestion["code_ingestion.py"]
        CodeEvaluation["code_evaluation_opik.py"]
        
        subgraph "Available Models"
            ClaudeSonnet4["Claude Sonnet 4"]
            Qwen3Coder["Qwen3-Coder"]
            Gemini25Flash["Gemini 2.5 Flash"]
            GPT41["GPT-4.1"]
        end
        
        subgraph "Core Functions"
            GetModelResponseAsync["get_model_response_async()"]
            GetParallelResponses["get_parallel_responses()"] 
            IngestGitHubRepo["ingest_github_repo()"]
            EvaluateCode["evaluate_code()"]
        end
        
        subgraph "External Services"
            OpenRouterAPI["OpenRouter API"]
            GitIngestAPI["GitIngest API"]
            OpikGEval["Opik GEval Framework"]
        end
        
        StreamlitApp --> ModelService
        StreamlitApp --> CodeIngestion
        StreamlitApp --> CodeEvaluation
        
        ModelService --> GetModelResponseAsync
        ModelService --> GetParallelResponses
        ModelService --> OpenRouterAPI
        
        CodeIngestion --> IngestGitHubRepo
        CodeIngestion --> GitIngestAPI
        
        CodeEvaluation --> EvaluateCode
        CodeEvaluation --> OpikGEval
        
        GetModelResponseAsync --> ClaudeSonnet4
        GetModelResponseAsync --> Qwen3Coder
        GetModelResponseAsync --> Gemini25Flash
        GetModelResponseAsync --> GPT41
    end
```

Sources:
- [code-model-comparison/app.py:6-8]()
- [code-model-comparison/model_service.py:8-13]()
- [code-model-comparison/code_ingestion.py:4]()
- [code-model-comparison/code_evaluation_opik.py:4]()

### Implementation Details

The code generation comparison system includes the following components:

1. **Available Models**: The system supports multiple code generation models:
   ```python
   AVAILABLE_MODELS = {
       "Claude Sonnet 4": "openrouter/anthropic/claude-sonnet-4",
       "Qwen3-Coder": "openrouter/qwen/qwen3-coder", 
       "Gemini 2.5 Flash": "openrouter/google/gemini-2.5-flash",
       "GPT-4.1": "openrouter/openai/gpt-4.1",
   }
   ```

2. **GitHub Repository Integration**: Automated context ingestion:
   - `ingest_github_repo()`: Processes GitHub repositories using GitIngest
   - Repository structure and content analysis
   - Context preparation for code generation prompts

3. **Code Generation Process**:
   - Repository context injection into prompts
   - Adherence to existing code patterns and conventions
   - Parallel streaming responses from multiple models
   - Real-time code display with syntax highlighting

4. **Evaluation Framework**: Three-dimensional code assessment:
   - **Correctness**: Functional accuracy and completeness
   - **Readability**: Naming conventions, formatting, documentation
   - **Best Practices**: Error handling, security, efficiency, modularity

Sources:
- [code-model-comparison/model_service.py:8-13]()
- [code-model-comparison/code_ingestion.py:4-24]()
- [code-model-comparison/model_service.py:16-76]()
- [code-model-comparison/code_evaluation_opik.py:4-32]()

## Evaluation Process and Usage

### Setting Up an Evaluation

To set up an evaluation, follow these general steps:

1. Configure the evaluation environment:
   ```python
   import opik
   opik.configure(use_local=False)
   ```

2. Load the appropriate models:
   ```python
   # For Llama-4 vs DeepSeek-R1 evaluation
   workflow = RAGWorkflow(llm_choice="Llama 4")
   # Or for Simple RAG workflow
   workflow = RAGWorkflow(model_name="llama3.2")
   ```

3. Set up LlamaIndex callback handlers for tracing:
   ```python
   from opik.integrations.llama_index import LlamaIndexCallbackHandler
   opik_callback_handler = LlamaIndexCallbackHandler()
   Settings.callback_manager = CallbackManager([opik_callback_handler])
   ```

4. Ingest documents for the evaluation:
   ```python
   await workflow.ingest_documents("./data")
   ```

5. Run queries and evaluate results:
   ```python
   result = await workflow.query("How was DeepSeekR1 trained?")
   ```

Sources:
- [llama-4_vs_deepseek-r1/evaluation.ipynb:18-19]
- [llama-4_vs_deepseek-r1/evaluation.ipynb:91-102]
- [simple-rag-workflow/workflow.ipynb:127-128]

### Running a Full Evaluation

For comprehensive evaluation with metrics:

1. Create or obtain an evaluation dataset:
   ```python
   client = Opik()
   dataset = client.get_or_create_dataset(name="Test dataset")
   ```

2. Define the evaluation task:
   ```python
   @track
   def my_llm_application(input: str) -> str:
       response = query_engine.query(input)
       return str(response)
   
   def evaluation_task(x):
       return {
           "output": my_llm_application(x['input'])
       }
   ```

3. Configure evaluation metrics:
   ```python
   hallucination_metric = Hallucination()
   answer_relevance_metric = AnswerRelevance()
   context_precision_metric = ContextPrecision()
   context_recall_metric = ContextRecall()
   ```

4. Run the evaluation:
   ```python
   evaluation = evaluate(
       dataset=dataset,
       task=evaluation_task,
       experiment_name=model_name,
       scoring_metrics=[hallucination_metric, answer_relevance_metric, 
                       context_precision_metric, context_recall_metric],
       experiment_config={
           "model": "gpt-3.5-turbo"
       }
   )
   ```

Sources:
- [llama-4_vs_deepseek-r1/evaluation.ipynb:160-164]
- [llama-4_vs_deepseek-r1/evaluation.ipynb:213-224]
- [llama-4_vs_deepseek-r1/evaluation.ipynb:232-243]

## Extending the Evaluation Systems

The evaluation systems are designed to be extensible, allowing for:

1. **Adding New Models**:
   - Update the model mapping dictionaries
   - Implement provider-specific adapters if needed

2. **Customizing Evaluation Metrics**:
   - Create new metric classes that extend Opik's base metrics
   - Register custom metrics with the evaluation framework

3. **Creating New Evaluation Workflows**:
   - Extend the RAGWorkflow class
   - Implement custom steps for specialized evaluation needs

4. **Adding New Datasets**:
   - Prepare datasets in the question-answer-context format
   - Load datasets into Opik or use custom loaders

Sources:
- [llama-4_vs_deepseek-r1/workflow.py:12-15]
- [llama-4_vs_deepseek-r1/evaluation.ipynb:232-243]

## Conclusion

The evaluation systems in the AI Engineering Hub provide robust frameworks for assessing and comparing LLM and RAG system performance. By standardizing evaluation methodologies and metrics, these systems enable consistent benchmarking and analysis across different models and implementations. The modular design allows for easy extension and customization to meet specific evaluation needs.

---

# Page: GPT-OSS vs Qwen3 Reasoning Comparison

# GPT-OSS vs Qwen3 Reasoning Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gpt-oss-vs-qwen3/app.py](gpt-oss-vs-qwen3/app.py)
- [gpt-oss-vs-qwen3/code_evaluation_opik.py](gpt-oss-vs-qwen3/code_evaluation_opik.py)
- [gpt-oss-vs-qwen3/model_service.py](gpt-oss-vs-qwen3/model_service.py)
- [gpt-oss-vs-qwen3/pyproject.toml](gpt-oss-vs-qwen3/pyproject.toml)
- [gpt-oss-vs-qwen3/test_system.py](gpt-oss-vs-qwen3/test_system.py)
- [gpt-oss-vs-qwen3/uv.lock](gpt-oss-vs-qwen3/uv.lock)

</details>



## Purpose and Scope

This system provides a comprehensive comparison framework for evaluating reasoning capabilities between GPT-OSS and Qwen3 models through OpenRouter API integration. The application enables parallel reasoning evaluation with interactive visualization and quantitative assessment using Opik's GEval metrics.

The system focuses specifically on reasoning task comparison and evaluation. For broader model comparison across code generation tasks, see [Code Generation Model Comparison](#3.2). For interactive reasoning visualization without comparison features, see [GPT-OSS Thinking UI](#3.3).

## System Architecture

The reasoning comparison system consists of four main components working together to provide comprehensive model evaluation capabilities.

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI[StreamlitApp]
        Chat[ChatInterface]
        Config[ModelSelection]
        Viz[PlotlyVisualization]
    end
    
    subgraph "Service Layer"
        MS[model_service]
        PS[get_parallel_responses]
        AR[get_model_response_async]
    end
    
    subgraph "Evaluation Layer"
        ES[code_evaluation_opik]
        GE[GEval]
        RM[ReasoningMetrics]
    end
    
    subgraph "External APIs"
        OR[OpenRouterAPI]
        OPIK[OpikEvaluation]
    end
    
    UI --> MS
    Chat --> PS
    Config --> MS
    PS --> AR
    AR --> OR
    UI --> ES
    ES --> GE
    GE --> OPIK
    ES --> RM
    RM --> Viz
    
    style UI fill:#e1f5fe
    style MS fill:#f3e5f5
    style ES fill:#fff3e0
```

Sources: [gpt-oss-vs-qwen3/app.py:1-510](), [gpt-oss-vs-qwen3/model_service.py:1-78](), [gpt-oss-vs-qwen3/code_evaluation_opik.py:1-221]()

### Component Interaction Flow

```mermaid
graph LR
    subgraph "app.py Components"
        handle_chat_input["handle_chat_input()"]
        process_response1["process_response1()"]
        process_response2["process_response2()"]
        evaluation_button["evaluation_button"]
    end
    
    subgraph "model_service.py Functions"
        get_parallel_responses["get_parallel_responses()"]
        get_model_response_async["get_model_response_async()"]
        AVAILABLE_MODELS["AVAILABLE_MODELS"]
    end
    
    subgraph "code_evaluation_opik.py"
        evaluate_reasoning["evaluate_reasoning()"]
        GEval_metrics["GEval_metrics"]
    end
    
    handle_chat_input --> get_parallel_responses
    get_parallel_responses --> get_model_response_async
    get_model_response_async --> AVAILABLE_MODELS
    process_response1 --> handle_chat_input
    process_response2 --> handle_chat_input
    evaluation_button --> evaluate_reasoning
    evaluate_reasoning --> GEval_metrics
```

Sources: [gpt-oss-vs-qwen3/app.py:171-269](), [gpt-oss-vs-qwen3/model_service.py:63-72](), [gpt-oss-vs-qwen3/code_evaluation_opik.py:4-212]()

## Core Components

### Model Service Layer

The `model_service.py` module provides the core functionality for interfacing with OpenRouter API and managing model responses.

**Available Models Configuration**
The system supports three reasoning models through OpenRouter:

| Model | OpenRouter Path | Capabilities |
|-------|----------------|--------------|
| GPT-oss-20B | `openrouter/openai/gpt-oss-20b` | 20B parameter reasoning model |
| Qwen3-Thinking | `openrouter/qwen/qwen3-235b-a22b-thinking-2507` | 235B parameter thinking model |
| GPT-oss-120B | `openrouter/openai/gpt-oss-120b` | 120B parameter reasoning model |

**Async Response Generation**
The `get_model_response_async()` function handles individual model calls with reasoning token support:

```mermaid
graph TD
    start[User Prompt] --> format[Format Messages]
    format --> api[acompletion Call]
    api --> response[API Response]
    response --> extract[Extract Content and Reasoning]
    extract --> return[Return Structured Response]
    
    api --> error[Error Handling]
    error --> return
```

**Parallel Processing**
The `get_parallel_responses()` function manages concurrent model calls for comparison:
- Creates independent async tasks for each model
- Returns separate response generators for UI streaming
- Enables real-time side-by-side comparison

Sources: [gpt-oss-vs-qwen3/model_service.py:7-11](), [gpt-oss-vs-qwen3/model_service.py:14-61](), [gpt-oss-vs-qwen3/model_service.py:63-72]()

### User Interface Layer

The Streamlit application in `app.py` provides an interactive comparison interface with real-time response streaming.

**Session State Management**
Key session state variables maintain application state:
- `chat_history`: Conversation thread storage
- `selected_models`: Current model pair selection
- `last_generated_response`: Most recent model outputs
- `evaluation_results`: Opik evaluation metrics

**Response Display Architecture**
The UI implements concurrent response processing:

```mermaid
graph TB
    input[User Input] --> chat[Chat Interface]
    chat --> parallel[Parallel Processing]
    
    subgraph "Concurrent Display"
        parallel --> container1[Model1 Container]
        parallel --> container2[Model2 Container]
        
        container1 --> thinking1[Thinking Process Expander]
        container1 --> answer1[Final Answer Display]
        
        container2 --> thinking2[Thinking Process Expander]
        container2 --> answer2[Final Answer Display]
    end
    
    thinking1 --> history[Chat History Update]
    thinking2 --> history
```

**Model Selection Interface**
The sidebar configuration allows dynamic model switching with automatic result clearing when models change.

Sources: [gpt-oss-vs-qwen3/app.py:40-57](), [gpt-oss-vs-qwen3/app.py:171-269](), [gpt-oss-vs-qwen3/app.py:102-128]()

### Evaluation System

The `code_evaluation_opik.py` module implements comprehensive reasoning assessment using Opik's GEval framework.

**Evaluation Metrics**
Four core metrics assess reasoning quality:

| Metric | Scale | Assessment Focus |
|--------|-------|-----------------|
| Logical Reasoning | 0-10 | Coherence, validity, consistency |
| Factual Accuracy | 0-10 | Correctness, supported claims |
| Coherence | 0-10 | Organization, clarity, readability |
| Depth of Analysis | 0-10 | Thoroughness, insight, nuance |

**Scoring Rubrics**
Each metric uses detailed rubric criteria:

```mermaid
graph LR
    subgraph "GEval Metrics"
        lr[logical_reasoning_metric]
        fa[factual_accuracy_metric]
        cm[coherence_metric]
        da[depth_of_analysis_metric]
    end
    
    subgraph "Scoring Process"
        context[Build Context String]
        evaluate[Run GEval.score]
        convert[Convert 0-1 to 0-10]
        aggregate[Calculate Overall Score]
    end
    
    lr --> context
    fa --> context
    cm --> context
    da --> context
    
    context --> evaluate
    evaluate --> convert
    convert --> aggregate
```

**Response Structure**
The evaluation function returns structured results:
- `overall_score`: Average across all metrics
- `detailed_metrics`: Individual metric scores with reasoning
- `passed`: Boolean flag for 70% threshold
- `error`: Error handling information

Sources: [gpt-oss-vs-qwen3/code_evaluation_opik.py:4-33](), [gpt-oss-vs-qwen3/code_evaluation_opik.py:72-157](), [gpt-oss-vs-qwen3/code_evaluation_opik.py:159-212]()

## Data Flow and Processing

### Request Processing Pipeline

The system processes user requests through a multi-stage pipeline with error handling and state management.

```mermaid
graph TD
    user_input[User Question Input] --> validate[Input Validation]
    validate --> history[Update Chat History]
    history --> containers[Create UI Containers]
    
    containers --> parallel_call[get_parallel_responses]
    parallel_call --> model1_gen[Model 1 Generator]
    parallel_call --> model2_gen[Model 2 Generator]
    
    model1_gen --> process1[process_response1]
    model2_gen --> process2[process_response2]
    
    process1 --> display1[Display Model 1 Response]
    process2 --> display2[Display Model 2 Response]
    
    display1 --> session_update[Update Session State]
    display2 --> session_update
    
    session_update --> ready[Ready for Evaluation]
```

**Error Handling Strategy**
The system implements comprehensive error handling at multiple levels:
- API key validation and quota management
- Model availability checking
- Response parsing and structure validation
- Graceful degradation for evaluation failures

Sources: [gpt-oss-vs-qwen3/app.py:171-269](), [gpt-oss-vs-qwen3/model_service.py:53-60]()

### Evaluation Workflow

The optional evaluation phase provides quantitative assessment of reasoning quality.

```mermaid
graph TB
    trigger[Evaluation Button] --> check[Check Response Availability]
    check --> prepare[Prepare Context String]
    
    prepare --> metrics[Run Four GEval Metrics]
    
    subgraph "Metric Evaluation"
        metrics --> lr_eval[Logical Reasoning GEval]
        metrics --> fa_eval[Factual Accuracy GEval]
        metrics --> coh_eval[Coherence GEval]
        metrics --> depth_eval[Depth Analysis GEval]
    end
    
    lr_eval --> aggregate[Aggregate Scores]
    fa_eval --> aggregate
    coh_eval --> aggregate
    depth_eval --> aggregate
    
    aggregate --> visualize[Generate Plotly Charts]
    visualize --> tables[Display Detailed Tables]
```

**Visualization Components**
The evaluation results are presented through:
- Grouped bar charts comparing model performance across metrics
- Detailed metric tables with reasoning explanations
- Overall score comparisons with pass/fail indicators

Sources: [gpt-oss-vs-qwen3/app.py:140-168](), [gpt-oss-vs-qwen3/app.py:315-510]()

## Configuration and Dependencies

### Project Configuration

The system is configured through `pyproject.toml` with specific dependency requirements:

**Core Dependencies**
- `streamlit>=1.45.1`: Web application framework
- `litellm>=1.71.1`: OpenRouter API integration
- `opik>=1.8.13`: Evaluation framework
- `plotly>=6.1.2`: Interactive visualization
- `pandas>=2.2.3`: Data manipulation

**Environment Variables**
Required environment configuration:
- `OPENROUTER_API_KEY`: OpenRouter API authentication
- Opik credentials for evaluation functionality

Sources: [gpt-oss-vs-qwen3/pyproject.toml:1-18]()

### Testing Infrastructure

The `test_system.py` module provides comprehensive system validation:

**Test Coverage**
- Model service functionality validation
- Evaluation system integration testing
- Import and dependency verification
- System integration checks

**Test Execution Flow**

```mermaid
graph LR
    start[test_system.py] --> models[test_model_service]
    models --> evaluation[test_evaluation_system]
    evaluation --> integration[test_system_integration]
    integration --> results[Test Results Summary]
    
    models --> validate_names[validate model names]
    models --> check_mappings[check model mappings]
    
    evaluation --> test_metrics[test evaluation metrics]
    evaluation --> structure_check[structure validation]
    
    integration --> import_tests[import validation]
    integration --> dependency_check[dependency verification]
```

Sources: [gpt-oss-vs-qwen3/test_system.py:12-31](), [gpt-oss-vs-qwen3/test_system.py:33-74](), [gpt-oss-vs-qwen3/test_system.py:76-103]()

---

# Page: Code Generation Model Comparison

# Code Generation Model Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code-model-comparison/.env.example](code-model-comparison/.env.example)
- [code-model-comparison/README.md](code-model-comparison/README.md)
- [code-model-comparison/app.py](code-model-comparison/app.py)
- [code-model-comparison/code_evaluation_opik.py](code-model-comparison/code_evaluation_opik.py)
- [code-model-comparison/code_ingestion.py](code-model-comparison/code_ingestion.py)
- [code-model-comparison/model_service.py](code-model-comparison/model_service.py)
- [code-model-comparison/pyproject.toml](code-model-comparison/pyproject.toml)
- [code-model-comparison/uv.lock](code-model-comparison/uv.lock)

</details>



## Purpose and Scope

This document describes a comprehensive system for comparing code generation capabilities across different frontier models using parallel evaluation and Opik metrics. The system allows users to ingest code from GitHub repositories as context, generate code from multiple models simultaneously, and evaluate the results using custom code quality metrics including correctness, readability, and best practices adherence.

## System Overview

The Code Generation Model Comparison system provides side-by-side evaluation of multiple AI models on code generation tasks:

### System Architecture

```mermaid
flowchart TD
    subgraph "User Interface"
        UI["Streamlit App (app.py)"]
        ModelSelect["Model Selection"]
        Chat["Chat Interface"]
        Results["Evaluation Results"]
    end
    
    subgraph "Model Management"
        MS["model_service.py"]
        LiteLLM["LiteLLM Orchestration"]
        OpenRouter["OpenRouter API"]
    end
    
    subgraph "Context Ingestion"
        CI["code_ingestion.py"]
        Gitingest["gitingest Library"]
        GitHub["GitHub Repository"]
    end
    
    subgraph "Evaluation Framework"
        EO["code_evaluation_opik.py"]
        GEval["Opik GEval Metrics"]
        GPT4["GPT-4o Evaluator"]
    end
    
    UI --> MS
    UI --> CI
    UI --> EO
    MS --> LiteLLM
    LiteLLM --> OpenRouter
    CI --> Gitingest
    Gitingest --> GitHub
    EO --> GEval
    GEval --> GPT4
```

The system consists of four main components:
1. **GitHub Repository Ingestion**: Loading repository context using gitingest
2. **Parallel Model Execution**: Running multiple models simultaneously via LiteLLM
3. **Code Generation**: Creating code based on repository context and user prompts
4. **Opik Evaluation**: Assessing generated code using custom metrics

Sources: [code-model-comparison/app.py:1-508](), [code-model-comparison/model_service.py:1-125](), [code-model-comparison/code_ingestion.py:1-25](), [code-model-comparison/code_evaluation_opik.py:1-173]()

## Model Selection and Management

The system supports multiple frontier code generation models through OpenRouter:

### Available Models

```mermaid
classDiagram
    class ModelService {
        +AVAILABLE_MODELS: Dict
        +get_parallel_responses()
        +get_model_response_async()
        +validate_model_name()
        +get_model_mapping()
    }
    
    class AvailableModels {
        +"Claude Sonnet 4": "openrouter/anthropic/claude-sonnet-4"
        +"Qwen3-Coder": "openrouter/qwen/qwen3-coder"
        +"Gemini 2.5 Flash": "openrouter/google/gemini-2.5-flash"
        +"GPT-4.1": "openrouter/openai/gpt-4.1"
    }
    
    ModelService --> AvailableModels
```

The `AVAILABLE_MODELS` dictionary maps user-friendly names to OpenRouter model identifiers:

| Display Name | OpenRouter Model ID |
|--------------|-------------------|
| Claude Sonnet 4 | `openrouter/anthropic/claude-sonnet-4` |
| Qwen3-Coder | `openrouter/qwen/qwen3-coder` |
| Gemini 2.5 Flash | `openrouter/google/gemini-2.5-flash` |
| GPT-4.1 | `openrouter/openai/gpt-4.1` |

### Parallel Model Execution

The `get_parallel_responses()` function enables simultaneous code generation from two selected models using async generators for real-time streaming.

Sources: [code-model-comparison/model_service.py:8-13](), [code-model-comparison/model_service.py:78-96](), [code-model-comparison/app.py:74-130]()

## GitHub Repository Ingestion

The system uses the `gitingest` library to process GitHub repositories and extract code context:

### Ingestion Process

```mermaid
flowchart TD
    subgraph "ingest_github_repo Function"
        Validate["URL Validation"]
        Extract["gitingest.ingest()"]
        Structure["Context Structure"]
    end
    
    GitHub["GitHub Repository URL"] --> Validate
    Validate --> Extract
    Extract --> Structure
    Structure --> Context["Repository Context"]
    
    subgraph "Context Output"
        Summary["summary: str"]
        FileStructure["structure: str"] 
        Content["content: str"]
    end
    
    Context --> Summary
    Context --> FileStructure
    Context --> Content
```

The `ingest_github_repo()` function processes repositories into a structured context dictionary:

| Field | Description |
|-------|-------------|
| `summary` | High-level overview of the repository |
| `structure` | Directory and file structure |
| `content` | Combined content of source files |

### URL Validation

The system validates GitHub URLs to ensure they follow the correct format:
- Must start with `https://github.com/` or `http://github.com/`
- Must be a non-empty string
- Raises `ValueError` for invalid URLs

Sources: [code-model-comparison/code_ingestion.py:4-24](), [code-model-comparison/app.py:139-145]()

## Code Generation Process

The system generates code by providing repository context to models through a structured prompt:

### Code Generation Flow

```mermaid
sequenceDiagram
    participant User
    participant StreamlitApp as "app.py"
    participant ModelService as "model_service.py" 
    participant LiteLLM
    participant Model1 as "Selected Model 1"
    participant Model2 as "Selected Model 2"
    
    User->>StreamlitApp: Submit code generation prompt
    StreamlitApp->>ModelService: get_parallel_responses()
    
    par Parallel Model Execution
        ModelService->>LiteLLM: acompletion() for Model 1
        LiteLLM->>Model1: Generate code with context
        Model1-->>LiteLLM: Stream response chunks
        LiteLLM-->>ModelService: Async generator 1
    and
        ModelService->>LiteLLM: acompletion() for Model 2  
        LiteLLM->>Model2: Generate code with context
        Model2-->>LiteLLM: Stream response chunks
        LiteLLM-->>ModelService: Async generator 2
    end
    
    ModelService-->>StreamlitApp: Return both generators
    StreamlitApp->>StreamlitApp: Display side-by-side results
```

### Prompt Structure

The system uses a comprehensive prompt template that includes:
1. Repository context from `ingest_github_repo()`
2. Coding style and convention guidelines
3. Integration requirements with existing codebase
4. User's specific code generation request

Sources: [code-model-comparison/model_service.py:16-45](), [code-model-comparison/app.py:214-281]()

## Evaluation Framework

The system uses Opik's GEval framework to assess generated code across three key dimensions:

### Evaluation Metrics

```mermaid
flowchart TD
    subgraph "evaluate_code Function"
        Input["Generated Code + Reference Code"]
        
        subgraph "GEval Metrics"
            Correctness["Code Correctness\n0-10 scale"]
            Readability["Code Readability\n0-10 scale"] 
            BestPractices["Best Practices\n0-10 scale"]
        end
        
        OverallScore["Overall Score\n(Average)"]
        PassThreshold["Pass/Fail\n(>= 7.0)"]
    end
    
    Input --> Correctness
    Input --> Readability
    Input --> BestPractices
    
    Correctness --> OverallScore
    Readability --> OverallScore
    BestPractices --> OverallScore
    
    OverallScore --> PassThreshold
```

### Metric Details

| Metric | Description | Scoring Criteria |
|--------|-------------|------------------|
| **Code Correctness** | Functional correctness, edge case handling, completeness | 0-2: Non-functional<br>3-5: Basic with gaps<br>6-8: Mostly correct<br>9-10: Completely correct |
| **Code Readability** | Naming, formatting, documentation, structure | 0-2: Poor formatting<br>3-5: Basic clarity<br>6-8: Well formatted<br>9-10: Exceptional readability |
| **Best Practices** | Error handling, security, efficiency, modularity | 0-2: Ignores practices<br>3-5: Basic compliance<br>6-8: Mostly follows<br>9-10: Perfect adherence |

The evaluation uses GPT-4o as the evaluator model with detailed rubrics for consistent scoring.

Sources: [code-model-comparison/code_evaluation_opik.py:4-173](), [code-model-comparison/app.py:154-183]()

## User Interface

The system provides a Streamlit-based web interface for interactive model comparison:

### Interface Components

```mermaid
flowchart TD
    subgraph "Streamlit Interface (app.py)"
        ModelSelection["Model Selection Dropdowns"]
        Sidebar["Configuration Sidebar"]
        ChatInterface["Chat Interface"]
        EvaluationPanel["Evaluation Panel"]
        ResultsDisplay["Results Display"]
    end
    
    subgraph "Sidebar Components"
        RepoInput["GitHub Repository URL"]
        IngestButton["Ingest Repository Button"]
        ReferenceCode["Reference Code Input"]
        EvaluateButton["Evaluate Generated Code"]
    end
    
    subgraph "Main Interface"
        Model1Column["Model 1 Output"]
        Model2Column["Model 2 Output"] 
        VisualizationChart["Performance Chart"]
        MetricsTable["Detailed Metrics Tables"]
    end
    
    ModelSelection --> ChatInterface
    Sidebar --> RepoInput
    Sidebar --> ReferenceCode
    ChatInterface --> Model1Column
    ChatInterface --> Model2Column
    EvaluationPanel --> VisualizationChart
    EvaluationPanel --> MetricsTable
```

### Key Features

1. **Model Selection**: Dropdown menus for selecting two models to compare
2. **Repository Ingestion**: URL input and one-click repository processing
3. **Side-by-Side Generation**: Real-time streaming code generation from both models
4. **Interactive Evaluation**: On-demand evaluation with detailed metrics
5. **Visual Results**: Plotly charts and detailed metric breakdowns

### Session State Management

The application maintains persistent state across interactions:
- `chat_history`: Conversation history with model responses
- `context`: Ingested repository context
- `selected_models`: Currently selected model pair
- `last_generated_code`: Most recent code outputs
- `evaluation_results`: Latest evaluation metrics

Sources: [code-model-comparison/app.py:45-61](), [code-model-comparison/app.py:132-151](), [code-model-comparison/app.py:320-508]()

## Results Visualization

The application provides comprehensive visualization of evaluation results using Plotly:

### Performance Comparison Chart

```mermaid
flowchart TD
    subgraph "Results Display"
        ModelData["Model Performance Data"]
        PlotlyChart["Grouped Bar Chart"]
        MetricsTables["Detailed Metrics Tables"]
    end
    
    subgraph "Chart Elements"
        CorrectnessBar["Correctness Scores"]
        ReadabilityBar["Readability Scores"]
        PracticesBar["Best Practices Scores"]
        OverallBar["Overall Scores"]
    end
    
    ModelData --> PlotlyChart
    PlotlyChart --> CorrectnessBar
    PlotlyChart --> ReadabilityBar
    PlotlyChart --> PracticesBar
    PlotlyChart --> OverallBar
    
    ModelData --> MetricsTables
```

### Detailed Metrics Tables

For each model, the system displays:
- Individual metric scores with reasoning
- Overall weighted average score
- Pass/fail status based on 7.0 threshold
- Detailed explanations for each evaluation dimension

The tables include columns for:
- Metric name
- Numerical score (0-10)
- Detailed reasoning from the evaluator

Sources: [code-model-comparison/app.py:355-504]()

## Technology Stack

The system integrates several key technologies:

### Core Dependencies

| Component | Technology | Purpose |
|-----------|------------|---------|
| **UI Framework** | Streamlit | Web interface and user interaction |
| **Model Orchestration** | LiteLLM | Unified API for multiple LLM providers |
| **API Gateway** | OpenRouter | Access to frontier models |
| **Evaluation** | Opik | Code quality assessment metrics |
| **Repository Processing** | gitingest | GitHub repository content extraction |
| **Visualization** | Plotly | Interactive charts and graphs |

### Configuration Requirements

The application requires environment variables:
- `OPENROUTER_API_KEY`: API key for OpenRouter model access
- `OPENAI_API_KEY`: API key for OpenAI models (if using GPT models directly)

Sources: [code-model-comparison/pyproject.toml:7-20](), [code-model-comparison/.env.example:1-2]()

## Running an Evaluation

To run an evaluation of the Simple RAG Workflow:

1. **Setup the environment**:
   - Ensure you have the required dependencies
   - Configure environment variables (OpenAI API key if needed)

2. **Initialize the workflow**:
   ```python
   from workflow import RAGWorkflow
   
   # Choose a model
   model_name = 'Gemma3'  # or 'llama3.2'
   workflow = RAGWorkflow(model_name=model_name)
   ```

3. **Ingest documents**:
   ```python
   await workflow.ingest_documents("./path/to/documents")
   ```

4. **Prepare test dataset**:
   ```python
   import pandas as pd
   
   df = pd.read_csv("./eval-data/test.csv")
   qa_pairs = [
       {"input": row["Question"], "expected_output": row["Answer"], "context": row["Context"]} 
       for _, row in df.iterrows()
   ]
   dataset.insert(qa_pairs)
   ```

5. **Configure metrics and run evaluation**:
   ```python
   from opik.evaluation.metrics import (
       Hallucination, AnswerRelevance, ContextPrecision, ContextRecall
   )
   from opik.evaluation import evaluate
   
   # Define metrics
   metrics = [
       Hallucination(),
       AnswerRelevance(),
       ContextPrecision(),
       ContextRecall()
   ]
   
   # Run evaluation
   evaluation = evaluate(
       dataset=dataset,
       task=evaluation_task,
       experiment_name=model_name,
       scoring_metrics=metrics
   )
   ```

6. **Analyze the results** in the Opik dashboard

Sources: [simple-rag-workflow/evaluation.ipynb:52-76](), [simple-rag-workflow/evaluation.ipynb:285-302](), [simple-rag-workflow/evaluation.ipynb:328-426]()

## Conclusion

The Simple RAG Workflow Evaluation framework provides a structured approach to assess the performance of RAG systems. By using standardized metrics like Hallucination, Answer Relevance, Context Precision, and Context Recall, it enables quantitative comparison between different RAG implementations or configurations.

The framework is especially useful for:
- Comparing different LLM models (e.g., Gemma3 vs Llama3.2) for RAG applications
- Tuning retrieval parameters (like the number of retrieved documents)
- Evaluating different response synthesis strategies
- Benchmarking RAG performance against baseline systems

By integrating with the Opik evaluation platform, the system provides detailed insights and visualizations of RAG performance, helping developers iteratively improve their implementation.

---

# Page: GPT-OSS Thinking UI

# GPT-OSS Thinking UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gpt-oss-thinking-ui/README.md](gpt-oss-thinking-ui/README.md)
- [gpt-oss-thinking-ui/app.py](gpt-oss-thinking-ui/app.py)
- [gpt-oss-thinking-ui/assets/ollama.png](gpt-oss-thinking-ui/assets/ollama.png)
- [gpt-oss-thinking-ui/assets/openai.png](gpt-oss-thinking-ui/assets/openai.png)
- [gpt-oss-thinking-ui/pyproject.toml](gpt-oss-thinking-ui/pyproject.toml)
- [gpt-oss-thinking-ui/uv.lock](gpt-oss-thinking-ui/uv.lock)

</details>



## Purpose and Scope

The GPT-OSS Thinking UI is an interactive Streamlit-based application that provides a local chat interface for the GPT-OSS model with specialized visualization of the model's reasoning process. This system enables users to observe the model's internal thinking chains through expandable UI panels while maintaining complete privacy through local execution via Ollama.

This document covers the chat interface implementation, thinking process visualization, and streaming response handling. For general model comparison capabilities, see [GPT-OSS vs Qwen3 Reasoning Comparison](#3.1). For code generation evaluation features, see [Code Generation Model Comparison](#3.2).

## System Architecture

The GPT-OSS Thinking UI operates as a standalone Streamlit application that interfaces with a locally running Ollama server to provide real-time chat functionality with thinking process visualization.

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI["Streamlit UI"]
        ChatInput["st.chat_input"]
        ChatMessage["st.chat_message"]
        Expander["st.expander (Thinking)"]
        Status["st.status"]
    end
    
    subgraph "Application Logic"
        MainApp["main()"]
        HandleInput["handle_user_input()"]
        ProcessStream["process_thinking_stream()"]
        DisplayMsg["display_message()"]
        DisplayAssist["display_assistant_message()"]
    end
    
    subgraph "Model Interface"
        GetModel["get_chat_model()"]
        OllamaChat["ollama.chat()"]
        StreamProcessor["Stream Processing"]
    end
    
    subgraph "External Services"
        OllamaServer["Ollama Server"]
        GPTOSSModel["gpt-oss:20b Model"]
    end
    
    subgraph "Session Management"
        SessionState["st.session_state['messages']"]
        ChatHistory["Chat History Storage"]
    end
    
    UI --> MainApp
    MainApp --> HandleInput
    HandleInput --> GetModel
    GetModel --> OllamaChat
    OllamaChat --> StreamProcessor
    StreamProcessor --> ProcessStream
    ProcessStream --> DisplayAssist
    DisplayAssist --> Expander
    DisplayAssist --> ChatMessage
    HandleInput --> SessionState
    SessionState --> ChatHistory
    OllamaServer --> GPTOSSModel
    OllamaChat --> OllamaServer
```

Sources: [gpt-oss-thinking-ui/app.py:1-119]()

## Core Components

### Stream Processing Engine

The application's core functionality centers around the `process_thinking_stream()` function which handles the dual-stream output from GPT-OSS models that support native thinking capabilities.

```mermaid
graph LR
    subgraph "Stream Processing Flow"
        StreamInput["Ollama Stream"]
        ChunkProcessor["Chunk Processing"]
        ThinkingExtractor["Thinking Content Extraction"]
        ResponseExtractor["Response Content Extraction"]
        StatusUpdater["st.status Updates"]
        ContentDisplay["Content Display"]
    end
    
    StreamInput --> ChunkProcessor
    ChunkProcessor --> ThinkingExtractor
    ChunkProcessor --> ResponseExtractor
    ThinkingExtractor --> StatusUpdater
    ResponseExtractor --> ContentDisplay
    StatusUpdater --> ContentDisplay
```

The stream processor distinguishes between two types of content:
- `chunk["message"].get("thinking")` - Internal reasoning content
- `chunk["message"].get("content")` - Final response content

Sources: [gpt-oss-thinking-ui/app.py:9-28]()

### Message Display System

The message display architecture uses a hierarchical approach to present both thinking and response content with appropriate UI controls.

| Component | Function | UI Element | Purpose |
|-----------|----------|------------|---------|
| `display_message()` | Message routing | `st.chat_message()` | Role-based message display |
| `display_assistant_message()` | Content presentation | `st.expander()`, `st.markdown()` | Thinking + response display |
| `display_chat_history()` | History rendering | Loop over session state | Full conversation replay |

Sources: [gpt-oss-thinking-ui/app.py:30-56]()

### Session State Management

The application maintains conversation state through Streamlit's session management system:

```mermaid
graph TB
    subgraph "Session State Structure"
        SessionState["st.session_state['messages']"]
        SystemMsg["System Message"]
        UserMsgs["User Messages"]
        AssistantMsgs["Assistant Messages"]
    end
    
    subgraph "Message Schema"
        MsgRole["role: 'user'|'assistant'|'system'"]
        MsgContent["content: str"]
        MsgThinking["thinking: str (optional)"]
    end
    
    SessionState --> SystemMsg
    SessionState --> UserMsgs
    SessionState --> AssistantMsgs
    
    UserMsgs --> MsgRole
    AssistantMsgs --> MsgRole
    AssistantMsgs --> MsgThinking
    MsgRole --> MsgContent
```

Sources: [gpt-oss-thinking-ui/app.py:114-118](), [gpt-oss-thinking-ui/app.py:88-91]()

## User Interface Flow

### Chat Interaction Workflow

The user interaction follows a structured flow that integrates thinking visualization with standard chat functionality:

```mermaid
sequenceDiagram
    participant User
    participant ChatInput as "st.chat_input"
    participant HandleInput as "handle_user_input()"
    participant ChatModel as "get_chat_model()"
    participant ProcessStream as "process_thinking_stream()"
    participant StatusUI as "st.status"
    participant DisplayUI as "display_assistant_message()"
    
    User->>ChatInput: Enter message
    ChatInput->>HandleInput: user_input
    HandleInput->>ChatModel: Get model instance
    ChatModel->>ProcessStream: Stream chunks
    ProcessStream->>StatusUI: "Thinking..." (expanded)
    ProcessStream->>StatusUI: Update thinking content
    ProcessStream->>StatusUI: "Thinking complete!" (collapsed)
    ProcessStream->>DisplayUI: thinking_content + response_content
    DisplayUI->>User: Expandable thinking + response
```

Sources: [gpt-oss-thinking-ui/app.py:71-91]()

### Thinking Process Visualization

The thinking UI uses Streamlit's `st.expander()` component to create collapsible panels that reveal the model's reasoning process:

```python
# From display_assistant_message()
if thinking_content and thinking_content.strip():
    with st.expander("🧠 Thinking process", expanded=False):
        st.markdown(thinking_content)
```

This approach allows users to:
- See that thinking occurred (🧠 icon indicator)
- Expand to read the full reasoning chain
- Keep the interface clean when thinking details aren't needed

Sources: [gpt-oss-thinking-ui/app.py:42-46]()

## Technical Implementation

### Model Configuration

The application uses a cached model configuration to optimize performance and maintain consistent parameters:

```mermaid
graph LR
    subgraph "Model Configuration"
        CachedModel["@st.cache_resource get_chat_model()"]
        OllamaConfig["ollama.chat configuration"]
        ModelParams["Model Parameters"]
    end
    
    subgraph "Parameters"
        ModelName["model: 'gpt-oss:20b'"]
        StreamFlag["stream: True"]
        ThinkFlag["think: True"]
    end
    
    CachedModel --> OllamaConfig
    OllamaConfig --> ModelParams
    ModelParams --> ModelName
    ModelParams --> StreamFlag
    ModelParams --> ThinkFlag
```

The `think: True` parameter is crucial as it enables the native thinking capability of the GPT-OSS model, allowing the dual-stream output that separates reasoning from response.

Sources: [gpt-oss-thinking-ui/app.py:61-69]()

### Asset Management

The application includes visual branding through base64-encoded logos:

| Asset | Location | Usage |
|-------|----------|-------|
| OpenAI Logo | `assets/openai.png` | Header branding |
| Ollama Logo | `assets/ollama.png` | Header branding |

The logos are embedded directly in the Streamlit markdown using base64 encoding for self-contained deployment.

Sources: [gpt-oss-thinking-ui/app.py:96-97](), [gpt-oss-thinking-ui/assets/openai.png:1-1]()

## Configuration and Setup

### Dependencies

The project uses a minimal dependency set managed through `uv`:

| Package | Version | Purpose |
|---------|---------|---------|
| `ollama` | >=0.5.1 | Model communication |
| `streamlit` | >=1.47.1 | Web interface |

Sources: [gpt-oss-thinking-ui/pyproject.toml:7-10]()

### Runtime Requirements

The application requires:
- Python 3.12 or later
- Ollama server running locally
- GPT-OSS:20B model pulled and available
- Port 8501 (or 8502) available for Streamlit

The system is designed for local execution to ensure privacy, with all model inference happening on the user's hardware without external API calls.

Sources: [gpt-oss-thinking-ui/README.md:22-34]()

---

# Page: Multi-Agent Systems

# Multi-Agent Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-with-mcp-memory/.env.example](agent-with-mcp-memory/.env.example)
- [agent-with-mcp-memory/README.md](agent-with-mcp-memory/README.md)
- [agent-with-mcp-memory/assets/agent-crashcourse1.gif](agent-with-mcp-memory/assets/agent-crashcourse1.gif)
- [agent-with-mcp-memory/assets/agent-crashcourse2.gif](agent-with-mcp-memory/assets/agent-crashcourse2.gif)
- [agent-with-mcp-memory/assets/thumbnail.jpeg](agent-with-mcp-memory/assets/thumbnail.jpeg)
- [agent-with-mcp-memory/assets/zep-memory.gif](agent-with-mcp-memory/assets/zep-memory.gif)
- [agent-with-mcp-memory/demo.ipynb](agent-with-mcp-memory/demo.ipynb)
- [agent-with-mcp-memory/pyproject.toml](agent-with-mcp-memory/pyproject.toml)
- [agent-with-mcp-memory/server.py](agent-with-mcp-memory/server.py)
- [agent-with-mcp-memory/uv.lock](agent-with-mcp-memory/uv.lock)
- [financial-analyst-deepseek/.gitignore](financial-analyst-deepseek/.gitignore)
- [financial-analyst-deepseek/README.md](financial-analyst-deepseek/README.md)
- [financial-analyst-deepseek/building-financial-analyst.ipynb](financial-analyst-deepseek/building-financial-analyst.ipynb)
- [financial-analyst-deepseek/finance_crew.py](financial-analyst-deepseek/finance_crew.py)
- [financial-analyst-deepseek/pyproject.toml](financial-analyst-deepseek/pyproject.toml)
- [financial-analyst-deepseek/server.py](financial-analyst-deepseek/server.py)
- [financial-analyst-deepseek/uv.lock](financial-analyst-deepseek/uv.lock)
- [web-browsing-agent/.env.example](web-browsing-agent/.env.example)
- [web-browsing-agent/README.md](web-browsing-agent/README.md)
- [web-browsing-agent/flow.py](web-browsing-agent/flow.py)
- [web-browsing-agent/prompts.txt](web-browsing-agent/prompts.txt)
- [web-browsing-agent/pyproject.toml](web-browsing-agent/pyproject.toml)
- [web-browsing-agent/stagehand_tool.py](web-browsing-agent/stagehand_tool.py)
- [web-browsing-agent/uv.lock](web-browsing-agent/uv.lock)

</details>



This section covers CrewAI-based multi-agent workflows and orchestration systems for various domains including web automation, financial analysis, and memory-enhanced conversational AI. These systems demonstrate advanced agent coordination patterns, tool integration via MCP protocol, and state management across different use cases.

For RAG-based agent systems, see [Agentic RAG](#2.4). For MCP protocol implementations, see [MCP Protocol Systems](#5).

## Architecture Overview

The multi-agent systems in this repository follow a common architectural pattern built on CrewAI framework with specialized components for different domains:

```mermaid
graph TB
    subgraph "Agent Orchestration Layer"
        CrewAI["CrewAI Framework"]
        Flows["CrewAI Flows"]
        Tasks["Task Definitions"]
    end
    
    subgraph "Agent Types"
        PlannerAgent["Planner Agents"]
        ExecutionAgent["Execution Agents"]
        SynthesisAgent["Synthesis Agents"]
        MemoryAgent["Memory-Enhanced Agents"]
    end
    
    subgraph "Tool Integration"
        MCP["MCP Protocol"]
        StagehandTool["stagehand_browser_tool"]
        LinkupTool["web_search"]
        CodeInterpreter["CodeInterpreterTool"]
    end
    
    subgraph "State Management"
        FlowState["BrowserAutomationFlowState"]
        GraphitiMemory["Graphiti Memory"]
        SessionState["Session Persistence"]
    end
    
    subgraph "External Systems"
        Ollama["Ollama (Local LLMs)"]
        OpenAI["OpenAI API"]
        Stagehand["Stagehand Browser"]
        YFinance["yfinance API"]
    end
    
    CrewAI --> PlannerAgent
    CrewAI --> ExecutionAgent
    CrewAI --> SynthesisAgent
    Flows --> FlowState
    
    PlannerAgent --> MCP
    ExecutionAgent --> StagehandTool
    ExecutionAgent --> CodeInterpreter
    MemoryAgent --> GraphitiMemory
    
    MCP --> LinkupTool
    StagehandTool --> Stagehand
    CodeInterpreter --> YFinance
    
    PlannerAgent --> Ollama
    ExecutionAgent --> OpenAI
    SynthesisAgent --> Ollama
```

Sources: [web-browsing-agent/flow.py:1-162](), [financial-analyst-deepseek/finance_crew.py:1-103](), [agent-with-mcp-memory/server.py:1-22]()

## Core Agent Orchestration Patterns

### CrewAI Flow Architecture

The system implements sophisticated multi-agent workflows using CrewAI's Flow pattern, demonstrated in the browser automation system:

```mermaid
graph LR
    subgraph "BrowserAutomationFlow"
        StartFlow["start_flow()"]
        PlanTask["plan_task()"]
        HandleAutomation["handle_browser_automation()"]
        SynthesizeResult["synthesize_result()"]
    end
    
    subgraph "State Management"
        FlowState["BrowserAutomationFlowState"]
        Query["query: str"]
        Result["result: str"]
    end
    
    subgraph "Agent Specialization"
        PlannerAgent["planner_agent"]
        AutomationAgent["automation_agent"]
        SynthesisAgent["synthesis_agent"]
    end
    
    subgraph "Data Models"
        AutomationPlan["AutomationPlan"]
        TaskDescription["task_description: str"]
        WebsiteUrl["website_url: str"]
    end
    
    StartFlow --> PlanTask
    PlanTask --> HandleAutomation
    HandleAutomation --> SynthesizeResult
    
    FlowState --> Query
    FlowState --> Result
    
    PlanTask --> PlannerAgent
    HandleAutomation --> AutomationAgent
    SynthesizeResult --> SynthesisAgent
    
    PlannerAgent --> AutomationPlan
    AutomationPlan --> TaskDescription
    AutomationPlan --> WebsiteUrl
```

Sources: [web-browsing-agent/flow.py:45-144]()

### Sequential Agent Processing

Financial analysis demonstrates sequential agent coordination with structured outputs:

```mermaid
graph TD
    subgraph "Financial Analysis Crew"
        QueryInput["User Query Input"]
        QueryParser["query_parser_agent"]
        CodeWriter["code_writer_agent"]
        CodeExecutor["code_execution_agent"]
    end
    
    subgraph "Structured Outputs"
        QueryAnalysisOutput["QueryAnalysisOutput"]
        Symbols["symbols: list[str]"]
        Timeframe["timeframe: str"]
        Action["action: str"]
    end
    
    subgraph "Processing Tasks"
        ParsingTask["query_parsing_task"]
        WritingTask["code_writer_task"]
        ExecutionTask["code_execution_task"]
    end
    
    subgraph "External Integration"
        DeepseekR1["deepseek-r1:7b"]
        YFinanceAPI["yfinance API"]
        CodeInterpreterTool["CodeInterpreterTool"]
    end
    
    QueryInput --> QueryParser
    QueryParser --> CodeWriter
    CodeWriter --> CodeExecutor
    
    QueryParser --> QueryAnalysisOutput
    QueryAnalysisOutput --> Symbols
    QueryAnalysisOutput --> Timeframe
    QueryAnalysisOutput --> Action
    
    QueryParser --> ParsingTask
    CodeWriter --> WritingTask
    CodeExecutor --> ExecutionTask
    
    QueryParser --> DeepseekR1
    CodeWriter --> DeepseekR1
    CodeExecutor --> CodeInterpreterTool
    CodeInterpreterTool --> YFinanceAPI
```

Sources: [financial-analyst-deepseek/finance_crew.py:13-92]()

## Memory and State Management

### MCP Memory Integration

The agent memory system leverages MCP protocol for persistent storage and retrieval:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `web_search` | LinkupClient integration | Real-time web search capabilities |
| `FastMCP` | MCP server on port 8080 | Tool orchestration endpoint |
| Graphiti Memory | Graph-based storage | Human-like memory patterns |
| Opik | Observability framework | Agent tracing and monitoring |

```mermaid
graph TB
    subgraph "Memory Architecture"
        MCPServer["FastMCP('linkup-server')"]
        LinkupClient["LinkupClient()"]
        GraphitiStorage["Graphiti Memory"]
        OpikTracing["Opik Observability"]
    end
    
    subgraph "Agent Operations"
        WebSearchTool["web_search(query: str)"]
        MemoryRetrieval["Memory Retrieval"]
        ContextStorage["Context Storage"]
    end
    
    subgraph "Data Flow"
        UserQuery["User Query"]
        SearchResults["Search Results"]
        MemoryContext["Memory Context"]
        AgentResponse["Agent Response"]
    end
    
    MCPServer --> WebSearchTool
    LinkupClient --> WebSearchTool
    WebSearchTool --> SearchResults
    
    GraphitiStorage --> MemoryRetrieval
    MemoryRetrieval --> MemoryContext
    ContextStorage --> GraphitiStorage
    
    OpikTracing --> MCPServer
    OpikTracing --> GraphitiStorage
    
    UserQuery --> WebSearchTool
    SearchResults --> AgentResponse
    MemoryContext --> AgentResponse
    AgentResponse --> ContextStorage
```

Sources: [agent-with-mcp-memory/server.py:1-22](), [agent-with-mcp-memory/README.md:31-40]()

## Tool Integration Patterns

### Browser Automation Tools

The web browsing system integrates Stagehand for AI-powered browser automation:

```mermaid
graph LR
    subgraph "Tool Definition"
        StagehandBrowserTool["@tool('Stagehand Browser Tool')"]
        FunctionDef["stagehand_browser_tool()"]
        Parameters["task_description: str, website_url: str"]
    end
    
    subgraph "Stagehand Integration"
        BrowserAutomation["browser_automation()"]
        StagehandConfig["StagehandConfig"]
        StagehandAgent["stagehand.agent()"]
    end
    
    subgraph "Configuration"
        LocalEnv["env='LOCAL'"]
        ModelName["model_name='gpt-4o'"]
        SelfHeal["self_heal=True"]
        SystemPrompt["system_prompt"]
    end
    
    subgraph "Execution Flow"
        GotoPage["stagehand.page.goto()"]
        AgentExecute["agent.execute()"]
        MaxSteps["max_steps=20"]
        AutoScreenshot["auto_screenshot=True"]
    end
    
    StagehandBrowserTool --> FunctionDef
    FunctionDef --> Parameters
    FunctionDef --> BrowserAutomation
    
    BrowserAutomation --> StagehandConfig
    StagehandConfig --> LocalEnv
    StagehandConfig --> ModelName
    StagehandConfig --> SelfHeal
    
    StagehandConfig --> StagehandAgent
    StagehandAgent --> GotoPage
    StagehandAgent --> AgentExecute
    AgentExecute --> MaxSteps
    AgentExecute --> AutoScreenshot
```

Sources: [web-browsing-agent/stagehand_tool.py:11-55](), [web-browsing-agent/flow.py:19-33]()

### MCP Financial Analysis Tools

The financial analysis system exposes tools via MCP protocol:

| Tool Function | Parameters | Return Type | Purpose |
|---------------|------------|-------------|---------|
| `analyze_stock` | `query: str` | `str` | Generate Python analysis code |
| `save_code` | `code: str` | `str` | Save code to stock_analysis.py |
| `run_code_and_show_plot` | None | `str` | Execute saved analysis code |

```mermaid
graph TD
    subgraph "MCP Tool Server"
        FastMCPServer["FastMCP('financial-analyst')"]
        AnalyzeStockTool["@mcp.tool() analyze_stock"]
        SaveCodeTool["@mcp.tool() save_code"]
        RunCodeTool["@mcp.tool() run_code_and_show_plot"]
    end
    
    subgraph "Core Processing"
        RunFinancialAnalysis["run_financial_analysis(query)"]
        CrewKickoff["crew.kickoff(inputs={'query': query})"]
        FileOperations["File I/O Operations"]
    end
    
    subgraph "Agent Workflow"
        QueryParser["Query Analysis"]
        CodeGeneration["Python Code Generation"]
        CodeExecution["Code Execution"]
    end
    
    subgraph "Output Artifacts"
        StockAnalysisPy["stock_analysis.py"]
        PlotGeneration["Matplotlib Plots"]
        AnalysisResults["Analysis Results"]
    end
    
    FastMCPServer --> AnalyzeStockTool
    FastMCPServer --> SaveCodeTool
    FastMCPServer --> RunCodeTool
    
    AnalyzeStockTool --> RunFinancialAnalysis
    RunFinancialAnalysis --> CrewKickoff
    
    CrewKickoff --> QueryParser
    QueryParser --> CodeGeneration
    CodeGeneration --> CodeExecution
    
    SaveCodeTool --> FileOperations
    FileOperations --> StockAnalysisPy
    RunCodeTool --> StockAnalysisPy
    StockAnalysisPy --> PlotGeneration
    PlotGeneration --> AnalysisResults
```

Sources: [financial-analyst-deepseek/server.py:7-60](), [financial-analyst-deepseek/finance_crew.py:94-98]()

## Agent Specialization and LLM Configuration

### Multi-LLM Architecture

Different agents use specialized LLMs optimized for their tasks:

| Agent Type | LLM Configuration | Use Case |
|------------|------------------|----------|
| `planner_llm` | `ollama/gpt-oss` | Task planning and decomposition |
| `automation_llm` | `openai/gpt-4` | Complex browser automation |
| `response_llm` | `ollama/gpt-oss` | Response synthesis |
| `deepseek_llm` | `ollama/deepseek-r1:7b` | Financial analysis reasoning |

### Agent Role Definitions

The system defines specialized agent roles with specific capabilities:

```mermaid
graph TB
    subgraph "Planner Agents"
        AutomationPlanner["Automation Planner Specialist"]
        StockAnalyst["Stock Data Analyst"]
        PlannerGoal["Plan automation tasks / Extract stock details"]
    end
    
    subgraph "Execution Agents"
        BrowserSpecialist["Browser Automation Specialist"]
        PythonDeveloper["Senior Python Developer"]
        ExecutionGoal["Execute browser automation / Write visualization code"]
    end
    
    subgraph "Synthesis Agents"
        ResponseSpecialist["Response Synthesis Specialist"]
        CodeExecutor["Senior Code Execution Expert"]
        SynthesisGoal["Craft user-friendly responses / Execute and fix code"]
    end
    
    subgraph "Agent Capabilities"
        ToolIntegration["tools=[stagehand_browser_tool]"]
        CodeExecution["allow_code_execution=True"]
        Delegation["allow_delegation=True"]
        Memory["memory=True"]
    end
    
    AutomationPlanner --> PlannerGoal
    StockAnalyst --> PlannerGoal
    
    BrowserSpecialist --> ExecutionGoal
    PythonDeveloper --> ExecutionGoal
    
    ResponseSpecialist --> SynthesisGoal
    CodeExecutor --> SynthesisGoal
    
    BrowserSpecialist --> ToolIntegration
    CodeExecutor --> CodeExecution
    CodeExecutor --> Delegation
    StockAnalyst --> Memory
```

Sources: [web-browsing-agent/flow.py:60-102](), [financial-analyst-deepseek/finance_crew.py:31-85]()

## Development and Deployment Patterns

### Environment Configuration

Multi-agent systems require careful environment setup with model serving and API configurations:

| Configuration | Web Browsing | Financial Analysis | Memory Agent |
|---------------|--------------|-------------------|--------------|
| Local Models | `ollama/gpt-oss` | `ollama/deepseek-r1:7b` | `ollama/llama3.2` |
| External APIs | OpenAI GPT-4 | None | LinkupClient |
| Ports | Default | Default | MCP on 8080 |
| Dependencies | Playwright, Stagehand | yfinance, matplotlib | Graphiti, Opik |

### Execution Patterns

The systems demonstrate different execution patterns suited to their domains:

1. **Flow-based Execution** - Browser automation uses sequential flow with state passing
2. **Sequential Processing** - Financial analysis uses linear agent pipeline  
3. **Event-driven Processing** - Memory agents respond to MCP tool calls

```mermaid
graph LR
    subgraph "Execution Models"
        FlowExecution["Flow.kickoff_async()"]
        CrewExecution["crew.kickoff()"]
        MCPExecution["mcp.run(transport='sse')"]
    end
    
    subgraph "State Management"
        FlowState["Flow State Persistence"]
        CrewInputs["Crew Input Variables"]
        MCPContext["MCP Request Context"]
    end
    
    subgraph "Output Handling"
        AsyncResults["Async Result Handling"]
        SyncResults["Synchronous Results"]
        StreamingResults["SSE Streaming"]
    end
    
    FlowExecution --> FlowState
    CrewExecution --> CrewInputs
    MCPExecution --> MCPContext
    
    FlowState --> AsyncResults
    CrewInputs --> SyncResults
    MCPContext --> StreamingResults
```

Sources: [web-browsing-agent/flow.py:147-161](), [financial-analyst-deepseek/finance_crew.py:95-103](), [agent-with-mcp-memory/server.py:21-22]()

---

# Page: Agent with MCP Memory

# Agent with MCP Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-with-mcp-memory/.env.example](agent-with-mcp-memory/.env.example)
- [agent-with-mcp-memory/README.md](agent-with-mcp-memory/README.md)
- [agent-with-mcp-memory/assets/agent-crashcourse1.gif](agent-with-mcp-memory/assets/agent-crashcourse1.gif)
- [agent-with-mcp-memory/assets/agent-crashcourse2.gif](agent-with-mcp-memory/assets/agent-crashcourse2.gif)
- [agent-with-mcp-memory/assets/thumbnail.jpeg](agent-with-mcp-memory/assets/thumbnail.jpeg)
- [agent-with-mcp-memory/assets/zep-memory.gif](agent-with-mcp-memory/assets/zep-memory.gif)
- [agent-with-mcp-memory/demo.ipynb](agent-with-mcp-memory/demo.ipynb)
- [agent-with-mcp-memory/pyproject.toml](agent-with-mcp-memory/pyproject.toml)
- [agent-with-mcp-memory/server.py](agent-with-mcp-memory/server.py)
- [agent-with-mcp-memory/uv.lock](agent-with-mcp-memory/uv.lock)

</details>



This page documents an AI agent system that demonstrates persistent memory capabilities using the Model Control Protocol (MCP). The system combines CrewAI for agent orchestration, Zep Graphiti for graph-based memory, and MCP for tool integration to create agents that can remember context across conversations and perform web searches.

For general multi-agent systems without memory focus, see [Multi-Agent Systems](#4). For MCP protocol implementations in other domains, see [MCP Protocol Systems](#5).

## System Overview

The Agent with MCP Memory system implements a multi-agent workflow where agents can maintain persistent memory of conversations and access external tools through the MCP protocol. The system demonstrates how to build AI agents that think, remember, and act using entirely open-source technologies.

```mermaid
graph TB
    subgraph "User Interface"
        USER["User Query"]
        RESP["Final Response"]
    end
    
    subgraph "CrewAI Agent System"
        VA["Virtual Assistant Agent"]
        MM["Memory Manager"]
        RA["Response Agent"]
    end
    
    subgraph "MCP Protocol Layer"
        MCP_SERVER["FastMCP Server"]
        WS_TOOL["web_search Tool"]
    end
    
    subgraph "External Services"
        LINKUP["LinkupClient"]
        GRAPHITI["Zep Graphiti Memory"]
    end
    
    subgraph "Local Infrastructure"
        OLLAMA["Ollama LLM (llama3.2)"]
    end
    
    USER --> VA
    VA --> WS_TOOL
    WS_TOOL --> MCP_SERVER
    MCP_SERVER --> LINKUP
    VA --> MM
    MM --> GRAPHITI
    MM --> RA
    RA --> RESP
    VA --> OLLAMA
    RA --> OLLAMA
```

Sources: [agent-with-mcp-memory/README.md:31-40](), [agent-with-mcp-memory/demo.ipynb:34-58](), [agent-with-mcp-memory/server.py:1-22]()

## Core Components

### CrewAI Agent Framework

The system uses CrewAI as the primary agent orchestration framework. Agents are configured to use local LLM inference through Ollama, providing complete control over the AI inference pipeline.

```mermaid
graph LR
    subgraph "Agent Configuration"
        LLM_CONFIG["LLM Configuration"]
        AGENT_DEF["Agent Definition"]
        TASK_DEF["Task Definition"]
    end
    
    subgraph "CrewAI Core Classes"
        LLM["crewai.LLM"]
        AGENT["crewai.Agent"]
        TASK["crewai.Task"]
        CREW["crewai.Crew"]
    end
    
    subgraph "Local Infrastructure"
        OLLAMA_SERVER["localhost:11434"]
        LLAMA_MODEL["ollama/llama3.2"]
    end
    
    LLM_CONFIG --> LLM
    AGENT_DEF --> AGENT
    TASK_DEF --> TASK
    LLM --> LLAMA_MODEL
    LLAMA_MODEL --> OLLAMA_SERVER
    AGENT --> CREW
    TASK --> CREW
```

The LLM configuration connects to a local Ollama instance running the `llama3.2` model, as shown in the notebook where `LLM` is instantiated with `model="ollama/llama3.2"` and `base_url="http://localhost:11434"`.

Sources: [agent-with-mcp-memory/demo.ipynb:48-58](), [agent-with-mcp-memory/pyproject.toml:8]()

### MCP Protocol Implementation

The Model Control Protocol (MCP) serves as the bridge between agents and external tools. The system implements an MCP server using FastMCP that exposes web search capabilities.

```mermaid
graph TB
    subgraph "MCP Server Implementation"
        FASTMCP["FastMCP('linkup-server')"]
        PORT["port=8080"]
        SSE_TRANSPORT["transport='sse'"]
    end
    
    subgraph "Tool Registration"
        TOOL_DECORATOR["@mcp.tool()"]
        WEB_SEARCH_FUNC["web_search(query: str)"]
    end
    
    subgraph "External API Integration"
        LINKUP_CLIENT["LinkupClient()"]
        SEARCH_METHOD["client.search()"]
        SEARCH_PARAMS["depth='standard', output_type='sourcedAnswer'"]
    end
    
    FASTMCP --> PORT
    FASTMCP --> SSE_TRANSPORT
    TOOL_DECORATOR --> WEB_SEARCH_FUNC
    WEB_SEARCH_FUNC --> LINKUP_CLIENT
    LINKUP_CLIENT --> SEARCH_METHOD
    SEARCH_METHOD --> SEARCH_PARAMS
```

The `web_search` function in `server.py` demonstrates the MCP tool pattern, where external API calls are wrapped and exposed through the MCP protocol for agent consumption.

Sources: [agent-with-mcp-memory/server.py:7-22](), [agent-with-mcp-memory/pyproject.toml:17]()

## Memory Architecture

### Graphiti Integration

The system integrates Zep Graphiti for persistent, graph-based memory storage. This allows agents to maintain context and relationships across conversation sessions.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Memory Manager | Coordinates memory operations | CrewAI agent with Graphiti access |
| Graph Storage | Persistent context storage | Zep Graphiti backend |
| Memory Retrieval | Context-aware memory lookup | Graph traversal algorithms |
| Memory Update | Context storage and linking | Relationship building in graph |

The memory system enables agents to build a persistent understanding of user interactions, storing not just facts but relationships between concepts and previous conversations.

Sources: [agent-with-mcp-memory/README.md:27](), [agent-with-mcp-memory/README.md:99-103]()

### Neo4j Configuration

The system supports Neo4j as a graph database backend for Graphiti, as evidenced by the environment configuration requirements.

```mermaid
graph LR
    subgraph "Memory Storage"
        GRAPHITI_MCP["Graphiti MCP Server"]
        NEO4J_DB["Neo4j Database"]
    end
    
    subgraph "Configuration"
        NEO4J_URI["NEO4J_URI=bolt://localhost:7687"]
        NEO4J_USER["NEO4J_USER=neo4j"]
        NEO4J_PASS["NEO4J_PASSWORD=demodemo"]
    end
    
    GRAPHITI_MCP --> NEO4J_DB
    NEO4J_URI --> NEO4J_DB
    NEO4J_USER --> NEO4J_DB
    NEO4J_PASS --> NEO4J_DB
```

Sources: [agent-with-mcp-memory/.env.example:4-7]()

## System Dependencies

### Core Dependencies

The system relies on several key Python packages that provide the foundational capabilities:

| Package | Version | Purpose |
|---------|---------|---------|
| `crewai` | >=0.134.0 | Multi-agent orchestration framework |
| `linkup-sdk` | >=0.2.7 | Web search API client |
| `mcp[cli]` | >=1.10.1 | Model Control Protocol implementation |
| `opik` | >=1.7.42 | Observability and tracing |
| `ipykernel` | >=6.29.5 | Jupyter notebook support |

Sources: [agent-with-mcp-memory/pyproject.toml:7-13]()

### Environment Configuration

The system requires several environment variables for proper operation:

```mermaid
graph TB
    subgraph "API Keys"
        OPENAI_KEY["OPENAI_API_KEY"]
        LINKUP_KEY["LINKUP_API_KEY"]
    end
    
    subgraph "Database Config"
        NEO4J_CONFIG["Neo4j Configuration"]
        NEO4J_URI_VAR["NEO4J_URI"]
        NEO4J_USER_VAR["NEO4J_USER"]
        NEO4J_PASS_VAR["NEO4J_PASSWORD"]
    end
    
    subgraph "Model Config"
        MODEL_NAME_VAR["MODEL_NAME=gpt-4.1-mini"]
    end
    
    NEO4J_CONFIG --> NEO4J_URI_VAR
    NEO4J_CONFIG --> NEO4J_USER_VAR
    NEO4J_CONFIG --> NEO4J_PASS_VAR
```

Sources: [agent-with-mcp-memory/.env.example:1-10]()

## Setup and Execution

### Ollama Setup

The system requires a local Ollama installation running the `llama3.2` model. The setup process involves:

1. Install Ollama from official sources
2. Pull the required model: `ollama pull llama3.2`
3. Ensure Ollama server runs on `localhost:11434`

Sources: [agent-with-mcp-memory/README.md:45-67]()

### MCP Server Startup

The MCP server must be started before agents can access external tools:

1. Start the Linkup MCP server: `python server.py`
2. Optionally start Graphiti MCP server for advanced memory features
3. Server runs on port 8080 with SSE transport

The `server.py` script initializes a `FastMCP` instance and registers the `web_search` tool function, making it available to agents through the MCP protocol.

Sources: [agent-with-mcp-memory/README.md:87-103](), [agent-with-mcp-memory/server.py:21-22]()

### Agent Execution Flow

The typical execution flow demonstrates the integration of all system components:

```mermaid
sequenceDiagram
    participant U as "User"
    participant VA as "Virtual Assistant"
    participant MCP as "MCP Server"
    participant LC as "LinkupClient"
    participant MM as "Memory Manager"
    participant G as "Graphiti"
    participant RA as "Response Agent"
    
    U->>VA: "Query"
    VA->>MCP: "web_search(query)"
    MCP->>LC: "client.search()"
    LC-->>MCP: "Search Results"
    MCP-->>VA: "Formatted Results"
    VA->>MM: "Store Context"
    MM->>G: "Update Graph"
    G-->>MM: "Confirmation"
    MM->>RA: "Generate Response"
    RA-->>U: "Final Answer"
```

This flow illustrates how user queries trigger web searches through MCP, context storage in Graphiti, and response generation through the agent crew.

Sources: [agent-with-mcp-memory/README.md:33-39](), [agent-with-mcp-memory/demo.ipynb:70-283]()

# Agent with MCP Memory

This page documents an AI agent system that demonstrates persistent memory capabilities using the Model Control Protocol (MCP). The system combines CrewAI for agent orchestration, Zep Graphiti for graph-based memory, and MCP for tool integration to create agents that can remember context across conversations and perform web searches.

For general multi-agent systems without memory focus, see [Multi-Agent Systems](#4). For MCP protocol implementations in other domains, see [MCP Protocol Systems](#5).

## System Overview

The Agent with MCP Memory system implements a multi-agent workflow where agents can maintain persistent memory of conversations and access external tools through the MCP protocol. The system demonstrates how to build AI agents that think, remember, and act using entirely open-source technologies.

```mermaid
graph TB
    subgraph "User Interface"
        USER["User Query"]
        RESP["Final Response"]
    end
    
    subgraph "CrewAI Agent System"
        VA["Virtual Assistant Agent"]
        MM["Memory Manager"]
        RA["Response Agent"]
    end
    
    subgraph "MCP Protocol Layer"
        MCP_SERVER["FastMCP Server"]
        WS_TOOL["web_search Tool"]
    end
    
    subgraph "External Services"
        LINKUP["LinkupClient"]
        GRAPHITI["Zep Graphiti Memory"]
    end
    
    subgraph "Local Infrastructure"
        OLLAMA["Ollama LLM (llama3.2)"]
    end
    
    USER --> VA
    VA --> WS_TOOL
    WS_TOOL --> MCP_SERVER
    MCP_SERVER --> LINKUP
    VA --> MM
    MM --> GRAPHITI
    MM --> RA
    RA --> RESP
    VA --> OLLAMA
    RA --> OLLAMA
```

Sources: [agent-with-mcp-memory/README.md:31-40](), [agent-with-mcp-memory/demo.ipynb:34-58](), [agent-with-mcp-memory/server.py:1-22]()

## Core Components

### CrewAI Agent Framework

The system uses CrewAI as the primary agent orchestration framework. Agents are configured to use local LLM inference through Ollama, providing complete control over the AI inference pipeline.

```mermaid
graph LR
    subgraph "Agent Configuration"
        LLM_CONFIG["LLM Configuration"]
        AGENT_DEF["Agent Definition"]
        TASK_DEF["Task Definition"]
    end
    
    subgraph "CrewAI Core Classes"
        LLM["crewai.LLM"]
        AGENT["crewai.Agent"]
        TASK["crewai.Task"]
        CREW["crewai.Crew"]
    end
    
    subgraph "Local Infrastructure"
        OLLAMA_SERVER["localhost:11434"]
        LLAMA_MODEL["ollama/llama3.2"]
    end
    
    LLM_CONFIG --> LLM
    AGENT_DEF --> AGENT
    TASK_DEF --> TASK
    LLM --> LLAMA_MODEL
    LLAMA_MODEL --> OLLAMA_SERVER
    AGENT --> CREW
    TASK --> CREW
```

The LLM configuration connects to a local Ollama instance running the `llama3.2` model, as shown in the notebook where `LLM` is instantiated with `model="ollama/llama3.2"` and `base_url="http://localhost:11434"`.

Sources: [agent-with-mcp-memory/demo.ipynb:48-58](), [agent-with-mcp-memory/pyproject.toml:8]()

### MCP Protocol Implementation

The Model Control Protocol (MCP) serves as the bridge between agents and external tools. The system implements an MCP server using FastMCP that exposes web search capabilities.

```mermaid
graph TB
    subgraph "MCP Server Implementation"
        FASTMCP["FastMCP('linkup-server')"]
        PORT["port=8080"]
        SSE_TRANSPORT["transport='sse'"]
    end
    
    subgraph "Tool Registration"
        TOOL_DECORATOR["@mcp.tool()"]
        WEB_SEARCH_FUNC["web_search(query: str)"]
    end
    
    subgraph "External API Integration"
        LINKUP_CLIENT["LinkupClient()"]
        SEARCH_METHOD["client.search()"]
        SEARCH_PARAMS["depth='standard', output_type='sourcedAnswer'"]
    end
    
    FASTMCP --> PORT
    FASTMCP --> SSE_TRANSPORT
    TOOL_DECORATOR --> WEB_SEARCH_FUNC
    WEB_SEARCH_FUNC --> LINKUP_CLIENT
    LINKUP_CLIENT --> SEARCH_METHOD
    SEARCH_METHOD --> SEARCH_PARAMS
```

The `web_search` function in `server.py` demonstrates the MCP tool pattern, where external API calls are wrapped and exposed through the MCP protocol for agent consumption.

Sources: [agent-with-mcp-memory/server.py:7-22](), [agent-with-mcp-memory/pyproject.toml:17]()

## Memory Architecture

### Graphiti Integration

The system integrates Zep Graphiti for persistent, graph-based memory storage. This allows agents to maintain context and relationships across conversation sessions.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Memory Manager | Coordinates memory operations | CrewAI agent with Graphiti access |
| Graph Storage | Persistent context storage | Zep Graphiti backend |
| Memory Retrieval | Context-aware memory lookup | Graph traversal algorithms |
| Memory Update | Context storage and linking | Relationship building in graph |

The memory system enables agents to build a persistent understanding of user interactions, storing not just facts but relationships between concepts and previous conversations.

Sources: [agent-with-mcp-memory/README.md:27](), [agent-with-mcp-memory/README.md:99-103]()

### Neo4j Configuration

The system supports Neo4j as a graph database backend for Graphiti, as evidenced by the environment configuration requirements.

```mermaid
graph LR
    subgraph "Memory Storage"
        GRAPHITI_MCP["Graphiti MCP Server"]
        NEO4J_DB["Neo4j Database"]
    end
    
    subgraph "Configuration"
        NEO4J_URI["NEO4J_URI=bolt://localhost:7687"]
        NEO4J_USER["NEO4J_USER=neo4j"]
        NEO4J_PASS["NEO4J_PASSWORD=demodemo"]
    end
    
    GRAPHITI_MCP --> NEO4J_DB
    NEO4J_URI --> NEO4J_DB
    NEO4J_USER --> NEO4J_DB
    NEO4J_PASS --> NEO4J_DB
```

Sources: [agent-with-mcp-memory/.env.example:4-7]()

## System Dependencies

### Core Dependencies

The system relies on several key Python packages that provide the foundational capabilities:

| Package | Version | Purpose |
|---------|---------|---------|
| `crewai` | >=0.134.0 | Multi-agent orchestration framework |
| `linkup-sdk` | >=0.2.7 | Web search API client |
| `mcp[cli]` | >=1.10.1 | Model Control Protocol implementation |
| `opik` | >=1.7.42 | Observability and tracing |
| `ipykernel` | >=6.29.5 | Jupyter notebook support |

Sources: [agent-with-mcp-memory/pyproject.toml:7-13]()

### Environment Configuration

The system requires several environment variables for proper operation:

```mermaid
graph TB
    subgraph "API Keys"
        OPENAI_KEY["OPENAI_API_KEY"]
        LINKUP_KEY["LINKUP_API_KEY"]
    end
    
    subgraph "Database Config"
        NEO4J_CONFIG["Neo4j Configuration"]
        NEO4J_URI_VAR["NEO4J_URI"]
        NEO4J_USER_VAR["NEO4J_USER"]
        NEO4J_PASS_VAR["NEO4J_PASSWORD"]
    end
    
    subgraph "Model Config"
        MODEL_NAME_VAR["MODEL_NAME=gpt-4.1-mini"]
    end
    
    NEO4J_CONFIG --> NEO4J_URI_VAR
    NEO4J_CONFIG --> NEO4J_USER_VAR
    NEO4J_CONFIG --> NEO4J_PASS_VAR
```

Sources: [agent-with-mcp-memory/.env.example:1-10]()

## Setup and Execution

### Ollama Setup

The system requires a local Ollama installation running the `llama3.2` model. The setup process involves:

1. Install Ollama from official sources
2. Pull the required model: `ollama pull llama3.2`
3. Ensure Ollama server runs on `localhost:11434`

Sources: [agent-with-mcp-memory/README.md:45-67]()

### MCP Server Startup

The MCP server must be started before agents can access external tools:

1. Start the Linkup MCP server: `python server.py`
2. Optionally start Graphiti MCP server for advanced memory features
3. Server runs on port 8080 with SSE transport

The `server.py` script initializes a `FastMCP` instance and registers the `web_search` tool function, making it available to agents through the MCP protocol.

Sources: [agent-with-mcp-memory/README.md:87-103](), [agent-with-mcp-memory/server.py:21-22]()

### Agent Execution Flow

The typical execution flow demonstrates the integration of all system components:

```mermaid
sequenceDiagram
    participant U as "User"
    participant VA as "Virtual Assistant"
    participant MCP as "MCP Server"
    participant LC as "LinkupClient"
    participant MM as "Memory Manager"
    participant G as "Graphiti"
    participant RA as "Response Agent"
    
    U->>VA: "Query"
    VA->>MCP: "web_search(query)"
    MCP->>LC: "client.search()"
    LC-->>MCP: "Search Results"
    MCP-->>VA: "Formatted Results"
    VA->>MM: "Store Context"
    MM->>G: "Update Graph"
    G-->>MM: "Confirmation"
    MM->>RA: "Generate Response"
    RA-->>U: "Final Answer"
```

This flow illustrates how user queries trigger web searches through MCP, context storage in Graphiti, and response generation through the agent crew.

Sources: [agent-with-mcp-memory/README.md:33-39](), [agent-with-mcp-memory/demo.ipynb:70-283]()

---

# Page: Web Browsing Agent

# Web Browsing Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web-browsing-agent/.env.example](web-browsing-agent/.env.example)
- [web-browsing-agent/README.md](web-browsing-agent/README.md)
- [web-browsing-agent/flow.py](web-browsing-agent/flow.py)
- [web-browsing-agent/prompts.txt](web-browsing-agent/prompts.txt)
- [web-browsing-agent/pyproject.toml](web-browsing-agent/pyproject.toml)
- [web-browsing-agent/stagehand_tool.py](web-browsing-agent/stagehand_tool.py)
- [web-browsing-agent/uv.lock](web-browsing-agent/uv.lock)

</details>



## Purpose and Scope

The Web Browsing Agent is a multi-agent browser automation system that enables autonomous web task execution through natural language queries. It orchestrates specialized AI agents using CrewAI to plan, execute, and synthesize browser automation tasks powered by Stagehand's AI-driven web interaction capabilities.

This document covers the system's architecture, workflow execution, and integration patterns. For other multi-agent systems using CrewAI, see [Multi-Agent Systems](#4). For MCP protocol implementations, see [MCP Protocol Systems](#5).

## System Architecture

The Web Browsing Agent implements a three-stage pipeline where natural language queries are transformed into structured automation plans, executed via browser automation, and synthesized into user-friendly responses.

### Architecture Overview

```mermaid
graph TB
    subgraph "Input Layer"
        A["User Query"] --> B["BrowserAutomationFlowState"]
    end
    
    subgraph "CrewAI Flow Orchestration"
        C["BrowserAutomationFlow"] --> D["start_flow()"]
        D --> E["plan_task()"]
        E --> F["handle_browser_automation()"]
        F --> G["synthesize_result()"]
    end
    
    subgraph "Agent Layer"
        H["planner_agent"] --> I["AutomationPlan"]
        J["automation_agent"] --> K["stagehand_browser_tool"]
        L["synthesis_agent"] --> M["Final Result"]
    end
    
    subgraph "Execution Layer"
        N["browser_automation()"] --> O["StagehandConfig"]
        O --> P["Stagehand"]
        P --> Q["Agent Execution"]
    end
    
    E --> H
    F --> J
    G --> L
    K --> N
    
    B --> C
    Q --> M
```

**Core Components Bridge Diagram**

```mermaid
graph LR
    subgraph "Flow Control"
        BrowserAutomationFlow["BrowserAutomationFlow"] --> start_flow["start_flow()"]
        start_flow --> plan_task["plan_task()"]
        plan_task --> handle_browser_automation["handle_browser_automation()"]
        handle_browser_automation --> synthesize_result["synthesize_result()"]
    end
    
    subgraph "Data Models"
        BrowserAutomationFlowState["BrowserAutomationFlowState"]
        AutomationPlan["AutomationPlan"]
    end
    
    subgraph "LLM Configuration"
        planner_llm["planner_llm: ollama/gpt-oss"]
        automation_llm["automation_llm: openai/gpt-4"]
        response_llm["response_llm: ollama/gpt-oss"]
    end
    
    subgraph "Browser Automation"
        stagehand_browser_tool["stagehand_browser_tool()"]
        browser_automation["browser_automation()"]
        StagehandConfig["StagehandConfig"]
        Stagehand["Stagehand"]
    end
    
    plan_task --> AutomationPlan
    plan_task --> planner_llm
    handle_browser_automation --> automation_llm
    handle_browser_automation --> stagehand_browser_tool
    synthesize_result --> response_llm
    stagehand_browser_tool --> browser_automation
    browser_automation --> StagehandConfig
    browser_automation --> Stagehand
    BrowserAutomationFlowState --> BrowserAutomationFlow
```

Sources: [web-browsing-agent/flow.py:1-162](), [web-browsing-agent/stagehand_tool.py:1-56](), [web-browsing-agent/README.md:1-83]()

## Core Components

### Flow State Management

The system uses Pydantic models for type-safe state management throughout the automation pipeline.

| Component | Type | Purpose |
|-----------|------|---------|
| `BrowserAutomationFlowState` | BaseModel | Maintains query and result state across flow execution |
| `AutomationPlan` | BaseModel | Structured output from planning phase containing task description and target URL |

The `BrowserAutomationFlowState` contains two primary fields:
- `query`: Input natural language query
- `result`: Final synthesized output

Sources: [web-browsing-agent/flow.py:35-43]()

### Agent Configuration

The system employs three specialized LLM configurations for different workflow stages:

```mermaid
graph TB
    subgraph "LLM Assignment Strategy"
        A["planner_llm"] --> B["ollama/gpt-oss"]
        C["automation_llm"] --> D["openai/gpt-4"]
        E["response_llm"] --> F["ollama/gpt-oss"]
    end
    
    subgraph "Agent Roles"
        G["Automation Planner Specialist"] --> A
        H["Browser Automation Specialist"] --> C
        I["Response Synthesis Specialist"] --> E
    end
    
    subgraph "Task Assignment"
        J["Query Analysis & URL Extraction"] --> G
        K["Stagehand Tool Execution"] --> H
        L["Result Formatting"] --> I
    end
```

Sources: [web-browsing-agent/flow.py:14-16](), [web-browsing-agent/flow.py:60-65](), [web-browsing-agent/flow.py:97-103](), [web-browsing-agent/flow.py:126-130]()

### Browser Automation Engine

The `stagehand_browser_tool` function serves as the CrewAI tool interface to the Stagehand browser automation engine.

**Tool Definition and Execution Flow**

```mermaid
sequenceDiagram
    participant Agent as "automation_agent"
    participant Tool as "stagehand_browser_tool"
    participant Automation as "browser_automation()"
    participant Config as "StagehandConfig"
    participant Stagehand as "Stagehand"
    participant Browser as "Browser Agent"
    
    Agent->>Tool: task_description, website_url
    Tool->>Automation: Forward parameters
    Automation->>Config: env="LOCAL", model="gpt-4o"
    Config->>Stagehand: Initialize with config
    Stagehand->>Browser: Create agent with computer-use-preview
    Browser->>Stagehand: Execute instruction with max_steps=20
    Stagehand->>Automation: Return agent_result.message
    Automation->>Tool: Formatted result string
    Tool->>Agent: Browser automation result
```

Sources: [web-browsing-agent/flow.py:19-32](), [web-browsing-agent/stagehand_tool.py:11-55]()

## Workflow Execution

### Three-Stage Pipeline

The `BrowserAutomationFlow` implements a linear pipeline with CrewAI's `@listen` decorators for stage transitions.

#### Stage 1: Task Planning (`plan_task`)

The planning stage analyzes the natural language query to extract structured automation parameters.

**Planning Agent Configuration:**
- **Role**: "Automation Planner Specialist"
- **Goal**: "Plan the automation task for the user's query"
- **LLM**: `planner_llm` (ollama/gpt-oss)
- **Output**: `AutomationPlan` with `task_description` and `website_url`

**Fallback URL Handling:**
```python
if not website_url or website_url.lower() in ["", "none", "null", "n/a"]:
    result["website_url"] = "https://www.google.com"
```

Sources: [web-browsing-agent/flow.py:56-91]()

#### Stage 2: Browser Automation (`handle_browser_automation`)

The automation stage executes the planned task using the Stagehand tool integration.

**Automation Agent Configuration:**
- **Role**: "Browser Automation Specialist" 
- **Tools**: `[stagehand_browser_tool]`
- **LLM**: `automation_llm` (openai/gpt-4)
- **Task Format**: Website URL + Task description → Stagehand execution

**Stagehand Configuration Parameters:**
| Parameter | Value | Purpose |
|-----------|-------|---------|
| `env` | "LOCAL" | Local execution environment |
| `model_name` | "gpt-4o" | Base model for browser understanding |
| `self_heal` | True | Automatic error recovery |
| `verbose` | 1 | Logging level |
| `max_steps` | 20 | Maximum automation steps |
| `auto_screenshot` | True | Screenshot capture for debugging |

Sources: [web-browsing-agent/flow.py:93-119](), [web-browsing-agent/stagehand_tool.py:18-43]()

#### Stage 3: Result Synthesis (`synthesize_result`)

The synthesis stage converts raw automation output into user-friendly responses.

**Synthesis Agent Configuration:**
- **Role**: "Response Synthesis Specialist"
- **Goal**: "Craft a clear, concise, and user-friendly response"
- **LLM**: `response_llm` (ollama/gpt-oss)
- **Input**: Raw browser automation specialist output
- **Output**: Coherent end-user response

Sources: [web-browsing-agent/flow.py:121-143]()

### Async Execution Pattern

The system implements async/await patterns with proper resource cleanup:

```mermaid
graph TB
    subgraph "Async Execution Flow"
        A["asyncio.run(main())"] --> B["BrowserAutomationFlow()"]
        B --> C["flow.kickoff_async()"]
        C --> D["browser_automation()"]
        D --> E["StagehandConfig creation"]
        E --> F["Stagehand.init()"]
        F --> G["Agent execution"]
        G --> H["stagehand.close()"]
    end
    
    subgraph "Error Handling"
        I["try/finally block"] --> J["Resource cleanup"]
        H --> I
    end
```

Sources: [web-browsing-agent/flow.py:147-161](), [web-browsing-agent/stagehand_tool.py:7-55]()

## Configuration and Dependencies

### Environment Variables

| Variable | Purpose | Usage |
|----------|---------|-------|
| `OPENAI_API_KEY` | OpenAI API authentication | Used by automation_llm and Stagehand |
| `MODEL_API_KEY` | Model API key for Stagehand | Fallback/alternative API key configuration |

Sources: [web-browsing-agent/.env.example:1-2]()

### Core Dependencies

The system requires several key dependencies as defined in the project configuration:

**Primary Dependencies:**
- `crewai>=0.141.0`: Multi-agent orchestration framework
- `stagehand>=0.4.0`: AI-powered browser automation
- `nest-asyncio>=1.6.0`: Nested async loop support for Jupyter/existing loops

**Browser Requirements:**
- Playwright: Browser automation engine (installed via `playwright install`)
- Ollama: Local LLM serving (requires `ollama pull gpt-oss`)

Sources: [web-browsing-agent/pyproject.toml:6-11](), [web-browsing-agent/README.md:31-62]()

## Usage Examples

### Sample Automation Tasks

The system supports various web automation scenarios through natural language queries:

**Example Query Types:**
1. **Data Extraction**: "Extract the top contributor's username from this GitHub repository: https://github.com/browserbase/stagehand"
2. **Content Aggregation**: "Extract names and descriptions of 5 companies from this website: https://www.aigrant.com"  
3. **Information Retrieval**: "Find the current stock price of Tesla"
4. **Sports Queries**: "What was the score of the last Lakers game?"
5. **Interactive Tasks**: "Play a game of 2048"

Sources: [web-browsing-agent/prompts.txt:1-5]()

### Execution Entry Point

The main execution flow demonstrates the complete automation pipeline:

```python
async def main():
    flow = BrowserAutomationFlow()
    flow.state.query = "Extract the top contributor's username from this GitHub repository: https://github.com/browserbase/stagehand"
    result = await flow.kickoff_async()
    print(result["result"])
```

This pattern initializes the flow state with a query and executes the complete three-stage pipeline asynchronously.

Sources: [web-browsing-agent/flow.py:147-155]()

---

# Page: Financial Analysis Crew

# Financial Analysis Crew

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financial-analyst-deepseek/.gitignore](financial-analyst-deepseek/.gitignore)
- [financial-analyst-deepseek/README.md](financial-analyst-deepseek/README.md)
- [financial-analyst-deepseek/building-financial-analyst.ipynb](financial-analyst-deepseek/building-financial-analyst.ipynb)
- [financial-analyst-deepseek/finance_crew.py](financial-analyst-deepseek/finance_crew.py)
- [financial-analyst-deepseek/pyproject.toml](financial-analyst-deepseek/pyproject.toml)
- [financial-analyst-deepseek/server.py](financial-analyst-deepseek/server.py)
- [financial-analyst-deepseek/uv.lock](financial-analyst-deepseek/uv.lock)

</details>



This document covers the Financial Analysis Crew system, a multi-agent workflow that analyzes stock market data and generates executable Python code for financial visualization. The system uses CrewAI for agent orchestration and integrates with development environments through the Model Control Protocol (MCP).

For general multi-agent system concepts, see [Multi-Agent Systems](#4). For MCP protocol implementations, see [MCP Protocol Systems](#5).

## System Architecture

The Financial Analysis Crew implements a three-stage pipeline for processing natural language financial queries into executable analysis code.

```mermaid
graph TB
    subgraph "MCP Server Layer"
        FastMCP["FastMCP('financial-analyst')"]
        AnalyzeTool["analyze_stock()"]
        SaveTool["save_code()"]
        RunTool["run_code_and_show_plot()"]
    end
    
    subgraph "CrewAI Orchestration"
        FinanceCrew["run_financial_analysis()"]
        CrewInstance["Crew(agents, tasks, Process.sequential)"]
    end
    
    subgraph "Agent Pipeline"
        QueryAgent["query_parser_agent"]
        CodeAgent["code_writer_agent"] 
        ExecAgent["code_execution_agent"]
    end
    
    subgraph "External Systems"
        Ollama["Ollama(deepseek-r1:7b)"]
        YFinance["yfinance API"]
        CursorIDE["Cursor IDE"]
    end
    
    CursorIDE --> FastMCP
    FastMCP --> AnalyzeTool
    AnalyzeTool --> FinanceCrew
    FinanceCrew --> CrewInstance
    CrewInstance --> QueryAgent
    QueryAgent --> CodeAgent
    CodeAgent --> ExecAgent
    
    QueryAgent --> Ollama
    CodeAgent --> Ollama
    ExecAgent --> Ollama
    ExecAgent --> YFinance
    
    FastMCP --> SaveTool
    FastMCP --> RunTool
```

Sources: [financial-analyst-deepseek/server.py:1-63](), [financial-analyst-deepseek/finance_crew.py:88-98]()

## Agent Workflow and Code Entities

The system uses three specialized agents that work sequentially to transform natural language queries into executable financial analysis code.

```mermaid
graph LR
    subgraph "Input Processing"
        UserQuery["Natural Language Query"]
        QueryTask["query_parsing_task"]
        QueryOutput["QueryAnalysisOutput"]
    end
    
    subgraph "Code Generation"
        CodeTask["code_writer_task"]
        PythonScript["Python Visualization Script"]
    end
    
    subgraph "Code Execution" 
        ExecTask["code_execution_task"]
        CodeInterpreter["CodeInterpreterTool"]
        StockPlot["Generated Plot"]
    end
    
    UserQuery --> QueryTask
    QueryTask --> QueryOutput
    QueryOutput --> CodeTask
    CodeTask --> PythonScript
    PythonScript --> ExecTask
    ExecTask --> CodeInterpreter
    CodeInterpreter --> StockPlot
    
    QueryOutput -.-> SymbolsField["symbols: list[str]"]
    QueryOutput -.-> TimeframeField["timeframe: str"]
    QueryOutput -.-> ActionField["action: str"]
```

Sources: [financial-analyst-deepseek/finance_crew.py:13-17](), [financial-analyst-deepseek/finance_crew.py:31-45](), [financial-analyst-deepseek/finance_crew.py:49-64]()

## Core Agent Components

### Query Parser Agent

The `query_parser_agent` extracts structured information from natural language financial queries using the `QueryAnalysisOutput` Pydantic model.

| Component | Type | Purpose |
|-----------|------|---------|
| `query_parser_agent` | `Agent` | Extracts stock symbols, timeframes, and actions |
| `query_parsing_task` | `Task` | Orchestrates query analysis |
| `QueryAnalysisOutput` | `BaseModel` | Structured output with symbols, timeframe, action fields |

```python
# Key fields in QueryAnalysisOutput
symbols: list[str]     # e.g., ['TSLA', 'AAPL']
timeframe: str         # e.g., '1d', '1mo', '1y'
action: str           # e.g., 'fetch', 'plot'
```

Sources: [financial-analyst-deepseek/finance_crew.py:13-17](), [financial-analyst-deepseek/finance_crew.py:31-45]()

### Code Writer Agent

The `code_writer_agent` generates production-ready Python code for stock market data visualization using pandas, matplotlib, and yfinance.

| Component | Type | Purpose |
|-----------|------|---------|
| `code_writer_agent` | `Agent` | Generates Python visualization code |
| `code_writer_task` | `Task` | Coordinates code generation |
| LLM Backend | `ollama/deepseek-r1:7b` | Powers code generation |

Sources: [financial-analyst-deepseek/finance_crew.py:49-64](), [financial-analyst-deepseek/finance_crew.py:19-23]()

### Code Execution Agent

The `code_execution_agent` reviews and executes generated Python code with error handling and delegation capabilities.

| Component | Type | Purpose |
|-----------|------|---------|
| `code_execution_agent` | `Agent` | Executes and validates Python code |
| `code_execution_task` | `Task` | Manages code execution workflow |
| `allow_code_execution` | `bool` | Enables `CodeInterpreterTool` |
| `allow_delegation` | `bool` | Permits task delegation to other agents |

Sources: [financial-analyst-deepseek/finance_crew.py:70-85]()

## MCP Integration Architecture

The system exposes its functionality through FastMCP server tools that integrate with Cursor IDE.

```mermaid
graph TB
    subgraph "MCP Tools"
        AnalyzeStock["@mcp.tool() analyze_stock(query: str)"]
        SaveCode["@mcp.tool() save_code(code: str)"]
        RunCode["@mcp.tool() run_code_and_show_plot()"]
    end
    
    subgraph "File Operations"
        StockAnalysisFile["stock_analysis.py"]
        FileWrite["open('stock_analysis.py', 'w')"]
        FileExec["exec(f.read())"]
    end
    
    subgraph "CrewAI Backend"
        RunFinancialAnalysis["run_financial_analysis(query)"]
        CrewKickoff["crew.kickoff(inputs={'query': query})"]
    end
    
    AnalyzeStock --> RunFinancialAnalysis
    RunFinancialAnalysis --> CrewKickoff
    CrewKickoff --> AnalyzeStock
    
    SaveCode --> FileWrite
    FileWrite --> StockAnalysisFile
    
    RunCode --> StockAnalysisFile
    StockAnalysisFile --> FileExec
```

Sources: [financial-analyst-deepseek/server.py:7-31](), [financial-analyst-deepseek/server.py:34-51](), [financial-analyst-deepseek/server.py:54-60]()

## Data Flow and Processing Pipeline

The system processes financial queries through a structured pipeline from natural language to executable code.

```mermaid
flowchart TD
    Input["User Query: 'Show Tesla stock performance'"]
    
    subgraph "Stage 1: Query Analysis"
        Parse["query_parser_agent.execute()"]
        Extract["Extract: symbol=TSLA, timeframe=1mo, action=plot"]
        Validate["QueryAnalysisOutput.model_validate()"]
    end
    
    subgraph "Stage 2: Code Generation"
        Generate["code_writer_agent.execute()"]
        Template["Generate yfinance + matplotlib script"]
        Format["Format as executable .py file"]
    end
    
    subgraph "Stage 3: Execution"
        Review["code_execution_agent.execute()"]
        Execute["CodeInterpreterTool.run()"]
        Plot["matplotlib.pyplot.show()"]
    end
    
    Input --> Parse
    Parse --> Extract
    Extract --> Validate
    Validate --> Generate
    Generate --> Template
    Template --> Format
    Format --> Review
    Review --> Execute
    Execute --> Plot
```

Sources: [financial-analyst-deepseek/finance_crew.py:88-98](), [financial-analyst-deepseek/building-financial-analyst.ipynb:218-228]()

## Dependencies and Configuration

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `crewai` | >=0.121.0 | Multi-agent orchestration |
| `crewai-tools` | >=0.45.0 | Code interpretation tools |
| `yfinance` | >=0.2.61 | Stock market data retrieval |
| `matplotlib` | >=3.10.3 | Data visualization |
| `mcp[cli]` | >=1.9.1 | Model Control Protocol server |

### LLM Configuration

```python
llm = LLM(
    model="ollama/deepseek-r1:7b",
    base_url="http://localhost:11434"
)
```

The system requires Ollama running locally with the Deepseek-R1 model pulled and available.

Sources: [financial-analyst-deepseek/pyproject.toml:5-15](), [financial-analyst-deepseek/finance_crew.py:19-23]()

## Usage Patterns

### Example Query Processing

Typical queries the system can handle:

- `"Show me Tesla's stock performance over the last 3 months"`
- `"Compare Apple and Microsoft stocks for the past year"`
- `"Analyze the trading volume of Amazon stock for the last month"`

### Generated Code Structure

The system generates Python scripts following this pattern:

```python
# Generated code structure example
import yfinance as yf
import matplotlib.pyplot as plt
import pandas as pd

# Data retrieval
data = yf.download('TSLA', period='1mo')

# Visualization
plt.figure(figsize=(10, 6))
plt.plot(data.index, data['Adj Close'])
plt.title('Tesla Stock Price (TSLA)')
plt.show()
```

Sources: [financial-analyst-deepseek/building-financial-analyst.ipynb:184-213](), [financial-analyst-deepseek/README.md:69-72]()

---

# Page: Content Creation and Planning Systems

# Content Creation and Planning Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [content_planner_flow/.env.example](content_planner_flow/.env.example)
- [content_planner_flow/config/planner_agents.yaml](content_planner_flow/config/planner_agents.yaml)
- [content_planner_flow/config/planner_tasks.yaml](content_planner_flow/config/planner_tasks.yaml)
- [content_planner_flow/notebook.ipynb](content_planner_flow/notebook.ipynb)
- [content_planner_flow/requirements.txt](content_planner_flow/requirements.txt)
- [content_planner_flow/scheduler.py](content_planner_flow/scheduler.py)
- [motia-content-creation/.env.example](motia-content-creation/.env.example)
- [motia-content-creation/.gitignore](motia-content-creation/.gitignore)
- [motia-content-creation/README.md](motia-content-creation/README.md)
- [motia-content-creation/config/index.js](motia-content-creation/config/index.js)
- [motia-content-creation/motia-workbench.json](motia-content-creation/motia-workbench.json)
- [motia-content-creation/package.json](motia-content-creation/package.json)
- [motia-content-creation/prompts/linkedin-prompt.txt](motia-content-creation/prompts/linkedin-prompt.txt)
- [motia-content-creation/prompts/twitter-prompt.txt](motia-content-creation/prompts/twitter-prompt.txt)
- [motia-content-creation/requirements.txt](motia-content-creation/requirements.txt)
- [motia-content-creation/steps/api.step.py](motia-content-creation/steps/api.step.py)
- [motia-content-creation/steps/generate-linkedin.step.py](motia-content-creation/steps/generate-linkedin.step.py)
- [motia-content-creation/steps/generate-twitter.step.py](motia-content-creation/steps/generate-twitter.step.py)
- [motia-content-creation/steps/schedule-linkedin.step.ts](motia-content-creation/steps/schedule-linkedin.step.ts)

</details>



The AI Engineering Hub includes two complementary content creation and planning systems that automate the transformation of blog articles into social media content. Both systems follow a similar workflow—scraping articles, generating platform-specific content, and scheduling posts—but use different architectural approaches and frameworks.

## System Comparison

The repository provides two distinct implementations for content creation and planning:

| Aspect | Motia Content Creation | Content Planner Flow |
|--------|----------------------|---------------------|
| **Framework** | Motia (event-driven) | CrewAI Flows (agent-based) |
| **Architecture** | Step-based pipeline | Multi-agent crews |
| **Language** | Python + TypeScript | Python |
| **Configuration** | JSON workbench + code | YAML configs |
| **LLM Integration** | OpenAI GPT-4o / Ollama | Configurable (Ollama/OpenAI) |
| **Orchestration** | Event emission/subscription | Flow state management |

Sources: [motia-content-creation/package.json:1-34](), [content_planner_flow/notebook.ipynb:52-83]()

## Motia Content Creation System

### System Architecture

Motia Content Creation uses an event-driven architecture where each step publishes events that trigger subsequent steps:

```mermaid
flowchart TD
    subgraph "motia-content-creation"
        api_step["api.step.py\n/generate-content"] --> scrape_event["scrape-article"]
        scrape_event --> scrape_step["scrape.step.py"]
        scrape_step --> generate_event["generate-content"]
        
        generate_event --> twitter_gen["generate-twitter.step.py"]
        generate_event --> linkedin_gen["generate-linkedin.step.py"]
        
        twitter_gen --> twitter_schedule["twitter-schedule"]
        linkedin_gen --> linkedin_schedule["linkedin-schedule"]
        
        twitter_schedule --> schedule_twitter["schedule-twitter.step.ts"]
        linkedin_schedule --> schedule_linkedin["schedule-linkedin.step.ts"]
        
        schedule_twitter --> typefully_api["Typefully API"]
        schedule_linkedin --> typefully_api
    end
    
    subgraph "External Services"
        firecrawl["Firecrawl API"]
        openai_api["OpenAI GPT-4o"]
        typefully_api["Typefully API"]
    end
    
    scrape_step --> firecrawl
    twitter_gen --> openai_api
    linkedin_gen --> openai_api
```

Sources: [motia-content-creation/steps/api.step.py:17-30](), [motia-content-creation/steps/generate-twitter.step.py:21-29](), [motia-content-creation/steps/generate-linkedin.step.py:21-29]()

### Step-Based Workflow

The Motia system implements six discrete steps, each with specific responsibilities:

#### API Endpoint Step
```python
config = {
    'type': 'api',
    'name': 'ContentGenerationAPI',
    'path': '/generate-content',
    'method': 'POST',
    'emits': ['scrape-article']
}
```

#### Content Generation Steps
Both `generate-twitter.step.py` and `generate-linkedin.step.py` follow similar patterns:

```python
config = {
    'type': 'event',
    'subscribes': ['generate-content'],
    'emits': ['twitter-schedule'],  # or 'linkedin-schedule'
}
```

#### Scheduling Steps
TypeScript-based scheduling steps handle Typefully API integration:

```typescript
export const config: EventConfig = {
    type: 'event',
    subscribes: ['linkedin-schedule'],
    emits: []
}
```

Sources: [motia-content-creation/steps/api.step.py:17-30](), [motia-content-creation/steps/generate-twitter.step.py:21-29](), [motia-content-creation/steps/schedule-linkedin.step.ts:13-27]()

### Configuration and Prompts

The system uses structured prompts for content generation:

| Component | File | Purpose |
|-----------|------|---------|
| Twitter Prompt | `prompts/twitter-prompt.txt` | Template for Twitter thread generation |
| LinkedIn Prompt | `prompts/linkedin-prompt.txt` | Template for LinkedIn post generation |
| Environment Config | `config/index.js` | API key validation and configuration |
| Workbench Layout | `motia-workbench.json` | Visual workflow positioning |

Sources: [motia-content-creation/prompts/twitter-prompt.txt:1-119](), [motia-content-creation/prompts/linkedin-prompt.txt:1-64](), [motia-content-creation/config/index.js:1-25]()

## Content Planner Flow System

### Agent-Based Architecture

The Content Planner Flow uses CrewAI's multi-agent system with specialized crews for content analysis and planning:

```mermaid
classDiagram
    class ContentPlanningState {
        +blog_post_url: str
        +draft_path: Path
        +post_type: str
        +path_to_example_threads: str
    }
    
    class CreateContentPlanningFlow {
        +scrape_blog_post()
        +select_platform()
        +twitter_draft()
        +linkedin_draft()
        +save_plan()
        +publish()
    }
    
    class draft_analyzer {
        +role: "Draft Analyzer"
        +tools: DirectoryReadTool, FileReadTool
    }
    
    class twitter_thread_planner {
        +role: "Twitter Thread Planner"
        +output_pydantic: Thread
    }
    
    class linkedin_post_planner {
        +role: "LinkedIn Post Planner"
        +output_pydantic: LinkedInPost
    }
    
    class planning_crew {
        +agents: [draft_analyzer, twitter_thread_planner]
        +tasks: [analyze_draft, create_twitter_thread_plan]
    }
    
    class linkedin_planning_crew {
        +agents: [draft_analyzer, linkedin_post_planner]
        +tasks: [analyze_draft, create_linkedin_post_plan]
    }
    
    CreateContentPlanningFlow --> ContentPlanningState
    CreateContentPlanningFlow --> planning_crew
    CreateContentPlanningFlow --> linkedin_planning_crew
    planning_crew --> draft_analyzer
    planning_crew --> twitter_thread_planner
    linkedin_planning_crew --> draft_analyzer
    linkedin_planning_crew --> linkedin_post_planner
```

Sources: [content_planner_flow/notebook.ipynb:175-221](), [content_planner_flow/notebook.ipynb:256-268](), [content_planner_flow/config/planner_agents.yaml:1-36]()

### Flow Execution Pattern

The CrewAI Flow implements a router-based execution pattern:

```mermaid
sequenceDiagram
    participant User
    participant CreateContentPlanningFlow
    participant FirecrawlApp
    participant planning_crew
    participant linkedin_planning_crew
    participant scheduler
    
    User->>CreateContentPlanningFlow: "kickoff()"
    CreateContentPlanningFlow->>FirecrawlApp: "scrape_blog_post()"
    FirecrawlApp-->>CreateContentPlanningFlow: "markdown content"
    
    CreateContentPlanningFlow->>CreateContentPlanningFlow: "select_platform()"
    
    alt "post_type == 'twitter'"
        CreateContentPlanningFlow->>planning_crew: "twitter_draft()"
        planning_crew-->>CreateContentPlanningFlow: "Thread model"
    else "post_type == 'linkedin'"
        CreateContentPlanningFlow->>linkedin_planning_crew: "linkedin_draft()"
        linkedin_planning_crew-->>CreateContentPlanningFlow: "LinkedInPost model"
    end
    
    CreateContentPlanningFlow->>CreateContentPlanningFlow: "save_plan()"
    CreateContentPlanningFlow->>scheduler: "publish()"
    scheduler-->>CreateContentPlanningFlow: "share_url"
```

Sources: [content_planner_flow/notebook.ipynb:324-377](), [content_planner_flow/scheduler.py:62-112]()

### Agent Configuration

The CrewAI agents are configured through YAML files defining their roles, goals, and backstories:

#### draft_analyzer Agent
```yaml
role: Draft Analyzer
goal: Analyze draft and identify key ideas, sections and technical concepts
backstory: You are a technical writer with years of experience writing, editing and
  reviewing technical blogs.
```

#### twitter_thread_planner Agent
```yaml
role: Twitter Thread Planner
goal: Create a Twitter thread plan based on the provided draft analysis
backstory: You are a technical writer with years of experience in converting long
  technical blogs into Twitter threads.
```

#### linkedin_post_planner Agent
```yaml
role: LinkedIn Post Planner
goal: Create an engaging LinkedIn post based on the provided draft analysis
backstory: You are a technical writer with extensive experience crafting technical LinkedIn
  content.
```

Sources: [content_planner_flow/config/planner_agents.yaml:1-36]()

### Task Definitions

The system defines three primary tasks in `planner_tasks.yaml`:

| Task | Agent | Output Type | Key Responsibilities |
|------|-------|-------------|---------------------|
| `analyze_draft` | `draft_analyzer` | String | Extract core ideas, identify sections, map media URLs |
| `create_twitter_thread_plan` | `twitter_thread_planner` | `Thread` (Pydantic) | Generate tweet sequence with hooks and media |
| `create_linkedin_post_plan` | `linkedin_post_planner` | `LinkedInPost` (Pydantic) | Create professional long-form content |

Each task includes detailed descriptions for prompt engineering and expected output formats.

Sources: [content_planner_flow/config/planner_tasks.yaml:1-84]()

## Common External Integrations

Both systems share three key external service integrations:

### Firecrawl API Integration
Used for web scraping and content extraction:
```python
# Motia Implementation
from firecrawl import FirecrawlApp

# CrewAI Implementation  
app = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))
scrape_result = app.scrape_url(url, params={'formats': ['markdown', 'html']})
```

### Typefully API Integration
Handles content scheduling and publication:
```python
# Shared scheduler implementation
def schedule_thread(content, schedule_date="next-free-slot"):
    payload = {
        "content": content,
        "schedule-date": schedule_date,
        "share": True
    }
    response = requests.post(API_URL, json=payload, headers=HEADERS)
```

### LLM Service Integration
Both systems support multiple LLM providers:

| System | Primary LLM | Alternative | Configuration |
|--------|-------------|-------------|---------------|
| Motia | OpenAI GPT-4o | Ollama Deepseek-R1 | Environment variables |
| CrewAI Flow | Ollama Llama3.2 | OpenAI | LLM class initialization |

Sources: [motia-content-creation/steps/generate-twitter.step.py:40-46](), [content_planner_flow/notebook.ipynb:324-336](), [content_planner_flow/scheduler.py:34-61]()

## Data Models and Output Formats

### CrewAI Flow Models
The CrewAI system uses Pydantic models for structured output:

```python
class Tweet(BaseModel):
    content: str
    is_hook: bool = False
    media_urls: Optional[list[str]] = []

class Thread(BaseModel):
    topic: str
    tweets: list[Tweet]

class LinkedInPost(BaseModel):
    content: str
    media_url: str
```

### Motia JSON Response Formats
The Motia system expects JSON responses from LLM calls:

#### Twitter Response Format
```json
{
  "thread": [
    {
      "tweetNumber": 1,
      "content": "Your first tweet content here (1/n)"
    }
  ],
  "totalTweets": 5
}
```

#### LinkedIn Response Format
```json
{
  "post": "Your complete LinkedIn post content here",
  "characterCount": 1250
}
```

Sources: [content_planner_flow/notebook.ipynb:152-162](), [motia-content-creation/prompts/twitter-prompt.txt:105-119](), [motia-content-creation/prompts/linkedin-prompt.txt:60-64]()

## Usage Patterns

### Motia Content Creation Usage
The Motia system operates as a REST API service:

```bash
# Start the development server
npm run dev

# Trigger content generation
curl -X POST http://localhost:3000/generate-content \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/article"}'
```

### CrewAI Flow Usage
The CrewAI system runs as a Jupyter notebook or Python script:

```python
# Initialize and configure flow
flow = CreateContentPlanningFlow()
flow.state.blog_post_url = "https://blog.example.com/article"
flow.state.post_type = "twitter"  # or "linkedin"

# Execute the flow
result = flow.kickoff()
```

### Environment Configuration
Both systems require similar environment variables:

| Variable | Purpose | Used By |
|----------|---------|---------|
| `FIRECRAWL_API_KEY` | Web scraping service | Both systems |
| `TYPEFULLY_API_KEY` | Content scheduling | Both systems |
| `OPENAI_API_KEY` | LLM service (optional) | Both systems |
| `MOTIA_PORT` | Server port | Motia only |

Sources: [motia-content-creation/README.md:67-94](), [content_planner_flow/notebook.ipynb:429-466](), [motia-content-creation/.env.example:1-5]()

## Usage Example

To use the Content Planning Flow:

1. Ensure environment variables are set in `.env` file:
   - `FIRECRAWL_API_KEY` - for content scraping
   - `TYPEFULLY_API_KEY` - for content publishing
   - Optional: `OPENAI_API_KEY` - if using OpenAI for LLM

2. Initialize the flow with a blog post URL:

```python
# Define input blog URL
blog_post_url = "https://blog.dailydoseofds.com/p/5-chunking-strategies-for-rag"

# Initialize flow
flow = CreateContentPlanningFlow()

# Set post type (twitter or linkedin)
flow.state.post_type = "twitter"

# Start the flow
flow.kickoff()
```

3. The system will:
   - Scrape the blog content
   - Analyze it
   - Generate appropriate social media content
   - Schedule it for publication
   - Return a URL to preview the scheduled content

Sources: [content_planner_flow/notebook.ipynb:93-100](), [content_planner_flow/notebook.ipynb:429-466](), [content_planner_flow/.env.example:1-4]()

## Requirements and Dependencies

The system requires several Python packages to function:

- `crewai[tools]>=0.86.0` - For the agent crews and flow orchestration
- `firecrawl` - SDK for the Firecrawl API
- `pydantic` - For data validation and settings management
- `requests` - For API communications
- `python-dotenv` - For environment variable management

Sources: [content_planner_flow/requirements.txt:1-4]()

---

# Page: Documentation and Research Crews

# Documentation and Research Crews

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Multi-Agent-deep-researcher-mcp-windows-linux/.gitignore](Multi-Agent-deep-researcher-mcp-windows-linux/.gitignore)
- [Multi-Agent-deep-researcher-mcp-windows-linux/.python-version](Multi-Agent-deep-researcher-mcp-windows-linux/.python-version)
- [Multi-Agent-deep-researcher-mcp-windows-linux/README.md](Multi-Agent-deep-researcher-mcp-windows-linux/README.md)
- [Multi-Agent-deep-researcher-mcp-windows-linux/agents.py](Multi-Agent-deep-researcher-mcp-windows-linux/agents.py)
- [Multi-Agent-deep-researcher-mcp-windows-linux/app.py](Multi-Agent-deep-researcher-mcp-windows-linux/app.py)
- [documentation-writer-flow/.gitignore](documentation-writer-flow/.gitignore)
- [documentation-writer-flow/.python-version](documentation-writer-flow/.python-version)
- [documentation-writer-flow/Building_Code_Documentation_Agents_Local.ipynb](documentation-writer-flow/Building_Code_Documentation_Agents_Local.ipynb)
- [documentation-writer-flow/README.md](documentation-writer-flow/README.md)
- [documentation-writer-flow/config/documentation_agents.yaml](documentation-writer-flow/config/documentation_agents.yaml)
- [documentation-writer-flow/config/documentation_tasks.yaml](documentation-writer-flow/config/documentation_tasks.yaml)
- [documentation-writer-flow/config/planner_agents.yaml](documentation-writer-flow/config/planner_agents.yaml)
- [documentation-writer-flow/config/planner_tasks.yaml](documentation-writer-flow/config/planner_tasks.yaml)
- [documentation-writer-flow/crew.py](documentation-writer-flow/crew.py)
- [documentation-writer-flow/documentation_flow.py](documentation-writer-flow/documentation_flow.py)
- [documentation-writer-flow/main.py](documentation-writer-flow/main.py)
- [documentation-writer-flow/pyproject.toml](documentation-writer-flow/pyproject.toml)
- [documentation-writer-flow/uv.lock](documentation-writer-flow/uv.lock)

</details>



This section covers automated documentation generation and deep research systems using multi-agent approaches. These systems leverage CrewAI for orchestrating specialized agents that can analyze codebases, generate comprehensive documentation, and perform in-depth web research with source validation.

For content creation workflows, see [Content Creation and Planning Systems](#4.4). For general multi-agent orchestration patterns, see [Multi-Agent Systems](#4).

## Documentation Writer Flow System

The Documentation Writer Flow implements a comprehensive pipeline for automated code documentation generation. The system uses a two-phase approach with planning and execution crews, integrated with MCP protocol for IDE interaction.

### Core Flow Architecture

```mermaid
flowchart TD
    Start["CreateDocumentationFlow.kickoff()"] --> Clone["clone_repo()"]
    Clone --> Plan["plan_docs()"]
    Plan --> Save["save_plan()"]
    Plan --> Create["create_docs()"]
    
    Plan --> PlanningCrew["planning_crew.kickoff()"]
    PlanningCrew --> CodeExplorer["code_explorer Agent"]
    PlanningCrew --> DocPlanner["documentation_planner Agent"]
    
    CodeExplorer --> AnalyzeTask["analyze_codebase Task"]
    DocPlanner --> PlanTask["create_documentation_plan Task"]
    PlanTask --> DocPlan["DocPlan output"]
    
    Create --> DocCrew["documentation_crew.kickoff()"]
    DocCrew --> OverviewWriter["overview_writer Agent"]
    DocCrew --> DocReviewer["documentation_reviewer Agent"]
    
    OverviewWriter --> DraftTask["draft_documentation Task"]
    DocReviewer --> QATask["qa_review_documentation Task"]
    QATask --> MermaidGuard["check_mermaid_syntax()"]
    
    Save --> DocsDir["docs/ directory"]
    Create --> DocsDir
```

Sources: [documentation-writer-flow/documentation_flow.py:18-80](), [documentation-writer-flow/crew.py:17-110]()

### Agent Specialization and Tools

The system employs four specialized agents with distinct tool sets and responsibilities:

| Agent | Role | Tools | Configuration |
|-------|------|-------|---------------|
| `code_explorer` | Codebase analysis | `DirectoryReadTool`, `FileReadTool` | [config/planner_agents.yaml:1-13]() |
| `documentation_planner` | Documentation strategy | `DirectoryReadTool`, `FileReadTool` | [config/planner_agents.yaml:14-26]() |
| `overview_writer` | Content creation | `DirectoryReadTool`, `FileReadTool`, `WebsiteSearchTool` | [config/documentation_agents.yaml:1-13]() |
| `documentation_reviewer` | Quality assurance | `DirectoryReadTool`, `FileReadTool` | [config/documentation_agents.yaml:15-27]() |

```mermaid
graph LR
    subgraph "Planning Phase"
        CE["code_explorer"] --> AT["analyze_codebase"]
        DP["documentation_planner"] --> CPT["create_documentation_plan"]
        AT --> Analysis["Technical Analysis"]
        CPT --> Plan["DocPlan Structure"]
    end
    
    subgraph "Execution Phase"
        OW["overview_writer"] --> DT["draft_documentation"]
        DR["documentation_reviewer"] --> QT["qa_review_documentation"]
        DT --> Draft["Draft Documentation"]
        QT --> Final["Final Documentation"]
    end
    
    Plan --> DT
    Draft --> QT
    
    subgraph "Tools"
        DRT["DirectoryReadTool"]
        FRT["FileReadTool"] 
        WST["WebsiteSearchTool"]
    end
    
    CE --> DRT
    CE --> FRT
    DP --> DRT
    DP --> FRT
    OW --> WST
    DR --> DRT
```

Sources: [documentation-writer-flow/crew.py:22-110](), [documentation-writer-flow/config/planner_agents.yaml:1-26](), [documentation-writer-flow/config/documentation_agents.yaml:1-27]()

### Data Models and State Management

The system uses Pydantic models for structured data flow between agents:

```mermaid
classDiagram
    class DocumentationState {
        +str project_url
        +Path repo_path
        +List[str] docs
    }
    
    class DocPlan {
        +str overview
        +List[DocItem] docs
    }
    
    class DocItem {
        +str title
        +str description
        +str prerequisites
        +List[str] examples
        +str goal
    }
    
    DocumentationState --> DocPlan : "plan_docs() output"
    DocPlan --> DocItem : "contains multiple"
    DocItem --> Documentation : "generates individual"
```

Sources: [documentation-writer-flow/documentation_flow.py:10-17](), [documentation-writer-flow/schemas/models.py]()

### MCP Server Integration

The documentation system operates as an MCP server, enabling IDE integration through Cursor or other MCP-compatible hosts:

```mermaid
sequenceDiagram
    participant IDE as "Cursor IDE"
    participant MCP as "MCP Server"
    participant Flow as "CreateDocumentationFlow"
    participant Crew as "planning_crew / documentation_crew"
    
    IDE->>MCP: HTTP request to /sse endpoint
    MCP->>Flow: run_doc_flow(repo_url)
    Flow->>Flow: clone_repo()
    Flow->>Crew: planning_crew.kickoff()
    Crew->>Flow: DocPlan result
    Flow->>Crew: documentation_crew.kickoff()
    Crew->>Flow: Generated documentation
    Flow->>MCP: List of documentation files
    MCP->>IDE: Documentation response
```

Sources: [documentation-writer-flow/server.py](), [documentation-writer-flow/main.py:6-9](), [documentation-writer-flow/README.md:44-52]()

## Deep Research System

The Multi-Agent Deep Researcher implements comprehensive web research capabilities using LinkUp search integration and a three-agent pipeline for information gathering, analysis, and synthesis.

### Research Agent Pipeline

```mermaid
flowchart LR
    Query["Research Query"] --> WS["web_searcher Agent"]
    WS --> LST["LinkUpSearchTool"]
    LST --> LU["LinkUp API"]
    LU --> RawResults["Raw Search Results"]
    
    RawResults --> RA["research_analyst Agent"]
    RA --> Analysis["Structured Analysis"]
    
    Analysis --> TW["technical_writer Agent"]
    TW --> Final["Final Research Report"]
    
    subgraph "Task Flow"
        ST["search_task"] --> AT["analysis_task"] 
        AT --> WT["writing_task"]
    end
    
    WS --> ST
    RA --> AT
    TW --> WT
```

Sources: [Multi-Agent-deep-researcher-mcp-windows-linux/agents.py:58-137]()

### LinkUp Search Integration

The system uses a custom `LinkUpSearchTool` for deep web search capabilities:

```mermaid
classDiagram
    class LinkUpSearchTool {
        +str name
        +str description
        +Type[BaseModel] args_schema
        +_run(query, depth, output_type) str
    }
    
    class LinkUpSearchInput {
        +str query
        +str depth
        +str output_type
    }
    
    class LinkupClient {
        +str api_key
        +search(query, depth, output_type)
    }
    
    LinkUpSearchTool --> LinkUpSearchInput : "uses schema"
    LinkUpSearchTool --> LinkupClient : "executes search"
    
    note for LinkUpSearchTool : "depth: 'standard' or 'deep'\noutput_type: 'searchResults', 'sourcedAnswer', 'structured'"
```

Sources: [Multi-Agent-deep-researcher-mcp-windows-linux/agents.py:23-56]()

### Agent Roles and Responsibilities

| Agent | Goal | Delegation | Tools |
|-------|------|------------|-------|
| `web_searcher` | Find relevant information with source links | Can delegate to `research_analyst` | `LinkUpSearchTool` |
| `research_analyst` | Analyze and synthesize information | Can delegate to `web_searcher` for fact-checking | None (analysis only) |
| `technical_writer` | Create structured markdown responses | No delegation | None (writing only) |

```mermaid
graph TD
    subgraph "Research Crew"
        WS["web_searcher<br/>- Web information retrieval<br/>- Source link collection"]
        RA["research_analyst<br/>- Information analysis<br/>- Pattern identification<br/>- Fact verification"]
        TW["technical_writer<br/>- Structured reporting<br/>- Markdown formatting<br/>- Citation management"]
    end
    
    WS -->|"Raw search results with URLs"| RA
    RA -->|"Structured analysis with insights"| TW
    RA -.->|"Fact checking delegation"| WS
    
    subgraph "External Integration"
        LU["LinkUp API<br/>- Deep web search<br/>- Source validation"]
    end
    
    WS --> LU
```

Sources: [Multi-Agent-deep-researcher-mcp-windows-linux/agents.py:66-95]()

### MCP Protocol Implementation

The research system can operate as an MCP server for integration with development environments:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "Research MCP Server"
    participant Crew as "create_research_crew()"
    participant LinkUp as "LinkUp API"
    
    Client->>Server: Research request
    Server->>Crew: run_research(query)
    Crew->>LinkUp: Search query
    LinkUp->>Crew: Search results
    Crew->>Crew: Analysis and writing
    Crew->>Server: Final research report
    Server->>Client: Structured response
```

Sources: [Multi-Agent-deep-researcher-mcp-windows-linux/README.md:29-49](), [Multi-Agent-deep-researcher-mcp-windows-linux/server.py]()

## Flow Orchestration Patterns

Both systems implement CrewAI Flow patterns for complex multi-step orchestration with state management and listener-based coordination.

### Flow State Management

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> Clone: @start()
    Clone --> Planning: @listen(clone_repo)
    Planning --> SavePlan: @listen(plan_docs)
    Planning --> CreateDocs: @listen(plan_docs)
    CreateDocs --> Complete: Documentation generated
    SavePlan --> Complete
    Complete --> [*]
    
    note right of Planning : "Uses planning_crew.kickoff()"
    note right of CreateDocs : "Iterates through DocPlan.docs"
```

Sources: [documentation-writer-flow/documentation_flow.py:20-80]()

### Quality Assurance Integration

The documentation system implements guardrails for output validation:

```mermaid
flowchart TD
    TaskOutput["Task Output"] --> Guard["check_mermaid_syntax()"]
    Guard --> Validate["Validate Mermaid Blocks"]
    Validate --> Fix["Fix Syntax Issues"]
    Fix --> Return["Return Corrected Output"]
    
    subgraph "Guardrail Process"
        Regex["re.findall() for mermaid blocks"]
        Correct["Syntax correction"]
        Replace["Text replacement"]
    end
    
    Validate --> Regex
    Regex --> Correct
    Correct --> Replace
    Replace --> Fix
```

Sources: [documentation-writer-flow/Building_Code_Documentation_Agents_Local.ipynb:233-252](), [documentation-writer-flow/crew.py:102-104]()

## Integration Architecture

Both documentation and research crews integrate with the broader AI engineering ecosystem through standardized protocols and interfaces.

### Tool and Service Dependencies

```mermaid
graph TB
    subgraph "Documentation System"
        DF["CreateDocumentationFlow"]
        PC["planning_crew"]
        DC["documentation_crew"]
    end
    
    subgraph "Research System"
        RC["create_research_crew()"]
        LST["LinkUpSearchTool"]
    end
    
    subgraph "Shared Infrastructure"
        CrewAI["CrewAI Framework"]
        MCP["MCP Protocol"]
        Ollama["Ollama LLM Server"]
    end
    
    subgraph "External Services"
        LinkUp["LinkUp Search API"]
        Mermaid["Mermaid.js Documentation"]
    end
    
    DF --> CrewAI
    RC --> CrewAI
    PC --> Ollama
    DC --> Ollama
    RC --> Ollama
    
    DF --> MCP
    RC --> MCP
    
    LST --> LinkUp
    DC --> Mermaid
```

Sources: [documentation-writer-flow/crew.py:1-110](), [Multi-Agent-deep-researcher-mcp-windows-linux/agents.py:1-137](), [documentation-writer-flow/README.md:1-79](), [Multi-Agent-deep-researcher-mcp-windows-linux/README.md:1-60]()

---

# Page: Travel Booking Crew

# Travel Booking Crew

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flight-booking-crew/.env.example](flight-booking-crew/.env.example)
- [flight-booking-crew/.gitignore](flight-booking-crew/.gitignore)
- [flight-booking-crew/app.py](flight-booking-crew/app.py)
- [flight-booking-crew/browserbase.py](flight-booking-crew/browserbase.py)
- [flight-booking-crew/kayak.py](flight-booking-crew/kayak.py)
- [flight-booking-crew/main.py](flight-booking-crew/main.py)

</details>



## Purpose and Scope

The Travel Booking Crew is an automated flight search and booking system that leverages CrewAI's multi-agent framework to search for flights across travel booking platforms. The system combines browser automation through Browserbase with Kayak's flight search capabilities to provide comprehensive flight information and booking options.

This system focuses specifically on flight search automation. For other travel-related automation or general web browsing agents, see [Web Browsing Agent](#4.2).

## System Architecture

The Travel Booking Crew implements a two-agent system orchestrated by CrewAI, where specialized agents handle flight search and content summarization tasks through web automation tools.

### Agent and Task Architecture

```mermaid
graph TB
    subgraph "CrewAI Framework"
        crew["Crew"]
        crew --> flights_agent["flights_agent"]
        crew --> summarize_agent["summarize_agent"]
        
        crew --> search_task["search_task"]
        crew --> search_booking_providers_task["search_booking_providers_task"]
        
        search_task --> flights_agent
        search_booking_providers_task --> flights_agent
    end
    
    subgraph "Tools"
        kayak["kayak (kayak_search)"]
        browserbase["browserbase"]
        
        flights_agent --> kayak
        flights_agent --> browserbase
    end
    
    subgraph "External Services"
        browserbase_api["Browserbase API"]
        kayak_website["Kayak Website"]
        
        browserbase --> browserbase_api
        kayak --> kayak_website
    end
    
    subgraph "User Interface"
        streamlit_app["Streamlit App (app.py)"]
        main_cli["CLI App (main.py)"]
        
        streamlit_app --> crew
        main_cli --> crew
    end
```

Sources: [flight-booking-crew/app.py:59-72](), [flight-booking-crew/main.py:10-23](), [flight-booking-crew/app.py:113-120]()

### Data Flow and Processing Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        user_input["User Input"]
        request_format["Request Formatting"]
        user_input --> request_format
    end
    
    subgraph "Task Execution"
        search_task_exec["search_task.execute()"]
        search_booking_task_exec["search_booking_providers_task.execute()"]
        
        request_format --> search_task_exec
        search_task_exec --> search_booking_task_exec
    end
    
    subgraph "Tool Operations"
        kayak_url_gen["kayak_search()"]
        browserbase_scrape["browserbase()"]
        html_parse["html2text()"]
        
        search_task_exec --> kayak_url_gen
        kayak_url_gen --> browserbase_scrape
        browserbase_scrape --> html_parse
    end
    
    subgraph "Output Generation"
        flight_results["Flight Results"]
        booking_providers["Booking Providers"]
        formatted_output["Formatted Output"]
        
        html_parse --> flight_results
        search_booking_task_exec --> booking_providers
        booking_providers --> formatted_output
    end
```

Sources: [flight-booking-crew/app.py:79-102](), [flight-booking-crew/kayak.py:4-22](), [flight-booking-crew/browserbase.py:8-29]()

## Agent Configuration

The system implements two specialized agents with distinct roles in the flight search process.

### flights_agent Configuration

The `flights_agent` serves as the primary flight search agent with access to both web automation and URL generation tools.

| Property | Value |
|----------|-------|
| Role | "Flights" |
| Goal | "Search flights" |
| Backstory | "I am an agent that can search for flights." |
| Tools | `[kayak, browserbase]` |
| Allow Delegation | `False` |

Sources: [flight-booking-crew/app.py:59-65]()

### summarize_agent Configuration

The `summarize_agent` handles content processing and summarization tasks without tool access.

| Property | Value |
|----------|-------|
| Role | "Summarize" |
| Goal | "Summarize content" |
| Backstory | "I am an agent that can summarize text." |
| Allow Delegation | `False` |

Sources: [flight-booking-crew/app.py:67-72]()

## Task Workflow

The system orchestrates flight search through two sequential tasks that handle initial search and booking provider discovery.

### Task Configuration

```mermaid
graph TD
    subgraph "Task Pipeline"
        search_task_def["search_task"]
        booking_task_def["search_booking_providers_task"]
        
        search_task_def --> booking_task_def
    end
    
    subgraph "Task Details"
        search_desc["Description: Search flights according to criteria {request}"]
        search_expected["Expected Output: Top 5 flights with details"]
        
        booking_desc["Description: Load every flight individually and find booking providers"]
        booking_expected["Expected Output: Formatted flight list with booking links"]
        
        search_task_def --> search_desc
        search_task_def --> search_expected
        booking_task_def --> booking_desc
        booking_task_def --> booking_expected
    end
```

Sources: [flight-booking-crew/app.py:79-102]()

### Expected Output Formats

The tasks are configured with specific output templates to ensure consistent formatting:

**search_task Expected Output:**
```
Here are our top 5 flights from San Francisco to New York on 21st September 2024:
1. Delta Airlines: Departure: 21:35, Arrival: 03:50, Duration: 6 hours 15 minutes, Price: $125, Details: https://www.kayak.com/flights/sfo/jfk/2024-09-21/...
```

**search_booking_providers_task Expected Output:**
```
Here are our top 5 picks from San Francisco to New York on 21st September 2024:
1. Delta Airlines:
    - Departure: 21:35
    - Arrival: 03:50
    - Duration: 6 hours 15 minutes
    - Price: $125
    - Booking: [Delta Airlines](https://www.kayak.com/flights/...)
```

Sources: [flight-booking-crew/app.py:74-96]()

## Tools and Integrations

The system leverages two primary tools for flight search automation: Kayak URL generation and Browserbase web automation.

### kayak Tool Implementation

```mermaid
graph LR
    subgraph "kayak_search Function"
        input_params["Input Parameters"]
        url_generation["URL Generation"]
        output_url["Kayak URL"]
        
        input_params --> url_generation
        url_generation --> output_url
    end
    
    subgraph "Parameters"
        departure["departure: str"]
        destination["destination: str"] 
        date["date: str"]
        return_date["return_date: Optional[str]"]
        
        departure --> input_params
        destination --> input_params
        date --> input_params
        return_date --> input_params
    end
    
    subgraph "URL Structure"
        base_url["https://www.kayak.com/flights/"]
        route["{departure}-{destination}"]
        date_path["/{date}"]
        currency["?currency=USD"]
        
        base_url --> route
        route --> date_path
        date_path --> currency
    end
```

Sources: [flight-booking-crew/kayak.py:4-22]()

### browserbase Tool Implementation

The `browserbase` tool provides web automation capabilities through Playwright integration with Browserbase's cloud browser infrastructure.

| Component | Implementation |
|-----------|----------------|
| Browser Connection | `playwright.chromium.connect_over_cdp()` |
| Authentication | `BROWSERBASE_API_KEY` environment variable |
| Page Navigation | `page.goto(url)` |
| Content Extraction | `html2text(page.content())` |
| Wait Strategy | `sleep(25)` for flight search completion |

Sources: [flight-booking-crew/browserbase.py:8-29]()

## User Interface

The system provides both a Streamlit web interface and a command-line interface for flight search operations.

### Streamlit Application Architecture

```mermaid
graph TB
    subgraph "Streamlit UI Components"
        page_config["st.set_page_config()"]
        title_header["FlightFinder Pro Title"]
        sidebar_config["Browserbase Configuration"]
        flight_form["Flight Search Form"]
        results_display["Results Display"]
    end
    
    subgraph "Form Components"
        origin_input["origin: st.text_input()"]
        destination_input["destination: st.text_input()"]
        date_picker["departure_date: st.date_input()"]
        search_button["search_button: st.button()"]
        
        flight_form --> origin_input
        flight_form --> destination_input
        flight_form --> date_picker
        flight_form --> search_button
    end
    
    subgraph "API Configuration"
        api_key_input["browserbase_api_key: st.text_input()"]
        env_storage["os.environ['BROWSERBASE_API_KEY']"]
        
        sidebar_config --> api_key_input
        api_key_input --> env_storage
    end
```

Sources: [flight-booking-crew/app.py:10-56]()

### Crew Execution Configuration

The Streamlit application configures CrewAI execution with specific parameters for production use:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `max_rpm` | 100 | Rate limiting for API calls |
| `verbose` | True | Progress tracking |
| `planning` | True | Task planning visibility |

Sources: [flight-booking-crew/app.py:113-119]()

## Configuration and Setup

The system requires specific environment variables and dependencies for proper operation.

### Required Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `OPENAI_API_KEY` | CrewAI agent operations | `your_openai_api_key` |
| `BROWSERBASE_API_KEY` | Web automation access | `your_browserbase_api_key` |
| `BROWSERBASE_PROJECT_ID` | Project identification | `your_browserbase_project_id` |
| `OPENAI_MODEL_NAME` | Model specification | `gpt-4o-mini` |

Sources: [flight-booking-crew/.env.example:1-4]()

### Dependency Architecture

```mermaid
graph TB
    subgraph "Core Dependencies"
        crewai["crewai"]
        streamlit["streamlit"]
        playwright["playwright"]
        html2text["html2text"]
        dotenv["python-dotenv"]
    end
    
    subgraph "Application Components"
        app_py["app.py"]
        main_py["main.py"]
        browserbase_py["browserbase.py"]
        kayak_py["kayak.py"]
    end
    
    subgraph "External Services"
        openai_api["OpenAI API"]
        browserbase_service["Browserbase Service"]
        kayak_service["Kayak Website"]
    end
    
    crewai --> app_py
    streamlit --> app_py
    playwright --> browserbase_py
    html2text --> browserbase_py
    
    app_py --> openai_api
    browserbase_py --> browserbase_service
    kayak_py --> kayak_service
```

Sources: [flight-booking-crew/app.py:1-8](), [flight-booking-crew/browserbase.py:1-5]()

---

# Page: MCP Protocol Systems

# MCP Protocol Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio-analysis-toolkit/README.md](audio-analysis-toolkit/README.md)
- [audio-analysis-toolkit/app.py](audio-analysis-toolkit/app.py)
- [audio-analysis-toolkit/assets/logo.png](audio-analysis-toolkit/assets/logo.png)
- [audio-analysis-toolkit/podcast.mp3](audio-analysis-toolkit/podcast.mp3)
- [audio-analysis-toolkit/requirements.txt](audio-analysis-toolkit/requirements.txt)
- [audio-analysis-toolkit/server.py](audio-analysis-toolkit/server.py)
- [kitops-mcp/README.md](kitops-mcp/README.md)
- [kitops-mcp/ml-project/Kitfile](kitops-mcp/ml-project/Kitfile)
- [kitops-mcp/ml-project/data/sample.csv](kitops-mcp/ml-project/data/sample.csv)
- [kitops-mcp/ml-project/docs/LICENSE](kitops-mcp/ml-project/docs/LICENSE)
- [kitops-mcp/ml-project/docs/README.md](kitops-mcp/ml-project/docs/README.md)
- [kitops-mcp/ml-project/model/model.pkl](kitops-mcp/ml-project/model/model.pkl)
- [kitops-mcp/ml-project/requirements.txt](kitops-mcp/ml-project/requirements.txt)
- [kitops-mcp/ml-project/train.py](kitops-mcp/ml-project/train.py)
- [kitops-mcp/prompt.txt](kitops-mcp/prompt.txt)
- [sdv-mcp/README.md](sdv-mcp/README.md)
- [sdv-mcp/data/guests.csv](sdv-mcp/data/guests.csv)
- [sdv-mcp/data/hotels.csv](sdv-mcp/data/hotels.csv)
- [sdv-mcp/data/metadata.json](sdv-mcp/data/metadata.json)
- [sdv-mcp/prompt.txt](sdv-mcp/prompt.txt)
- [sdv-mcp/pyproject.toml](sdv-mcp/pyproject.toml)
- [sdv-mcp/server.py](sdv-mcp/server.py)
- [sdv-mcp/tools.py](sdv-mcp/tools.py)
- [sdv-mcp/uv.lock](sdv-mcp/uv.lock)

</details>



This document provides a comprehensive overview of the Model Control Protocol (MCP) systems implemented in the AI Engineering Hub. These systems expose specialized domain functionality through standardized MCP interfaces, enabling AI agents to interact with ModelKit management, synthetic data generation, and audio analysis workflows.

The repository includes three main MCP server implementations: KitOps MCP Server for ML model management, SDV MCP Server for synthetic data operations, and Audio Analysis Toolkit for speech processing workflows.

## What is MCP?

The Model Control Protocol (MCP) is a standardized framework that enables AI agents to interact with specialized tools and services through a consistent interface. MCP servers expose domain-specific functionality as "tools" that can be discovered, validated, and executed by MCP-compatible clients like Cursor IDE.

MCP enables seamless integration between natural language requests and executable domain functions by providing:

1. Tool discovery and introspection
2. Parameter validation and type checking
3. Secure tool execution
4. Structured response formatting

Sources:
- [kitops-mcp/README.md:1-20]()
- [sdv-mcp/README.md:1-10]()
- [audio-analysis-toolkit/README.md:1-10]()

## MCP Architecture Overview

### System Architecture

```mermaid
graph TD
    subgraph "MCP Protocol Architecture"
        User["User"] -->|"Natural Language Query"| CursorIDE["Cursor IDE\n(MCP Host)"]
        CursorIDE -->|"Tool Requests"| MCPServers["MCP Servers"]
        MCPServers -->|"Tool Responses"| CursorIDE
        CursorIDE -->|"AI Response"| User
        
        subgraph "Domain-Specific MCP Servers"
            MCPServers --> KitOpsMCP["kitops_mcp\nFastMCP Server"]
            MCPServers --> SDVMCP["sdv_mcp\nFastMCP Server"] 
            MCPServers --> AudioMCP["assemblyai\nFastMCP Server"]
        end
        
        subgraph "External Services"
            KitOpsMCP --> JozuHub["Jozu Hub\nModelKit Registry"]
            KitOpsMCP --> KitCLI["Kit CLI\nLocal Operations"]
            SDVMCP --> SDVLib["SDV Library\nSynthetic Data"]
            AudioMCP --> AssemblyAI["AssemblyAI API\nAudio Processing"]
        end
    end
```

The MCP architecture consists of three layers:

1. **MCP Host**: Cursor IDE acts as the client interface for natural language interactions
2. **MCP Servers**: Domain-specific `FastMCP` servers that expose specialized tools 
3. **Backend Services**: External APIs and libraries that provide the actual functionality

Sources:
- [kitops-mcp/README.md:55-75]()
- [sdv-mcp/README.md:20-40]()
- [audio-analysis-toolkit/README.md:62-89]()

## MCP Server Implementation Patterns

All MCP servers in the repository follow a consistent implementation pattern using the `FastMCP` framework:

### Common Implementation Structure

```mermaid
classDiagram
    class FastMCP {
        +__init__(name: str)
        +tool() decorator
        +run(transport: str)
    }
    
    class MCPTool {
        +function_name: str
        +docstring: str
        +type_hints: dict
        +execute() -> response
    }
    
    FastMCP --> MCPTool : "Exposes via @mcp.tool()"
    
    class KitOpsMCP {
        +kit_inspect()
        +kit_pull()
        +kit_push()
        +kit_remove()
    }
    
    class SDVMCP {
        +sdv_generate()
        +sdv_evaluate() 
        +sdv_visualize()
    }
    
    class AudioMCP {
        +transcribe_audio()
        +get_audio_data()
    }
    
    FastMCP <|-- KitOpsMCP
    FastMCP <|-- SDVMCP  
    FastMCP <|-- AudioMCP
```

Each server implementation follows this pattern:

1. Import `FastMCP` from `mcp.server.fastmcp`
2. Create a named `FastMCP` instance
3. Define domain tools with `@mcp.tool()` decorator
4. Run server with `mcp.run(transport="stdio")`

Sources:
- [kitops-mcp/server.py:1-10]()
- [sdv-mcp/server.py:1-10]()
- [audio-analysis-toolkit/server.py:1-10]()

## MCP Server Implementations

### KitOps MCP Server

The KitOps MCP Server provides ModelKit management capabilities through the Kit CLI and Jozu Hub registry integration.

#### KitOps MCP Architecture

```mermaid
graph TD
    subgraph "KitOps MCP Server"
        CursorIDE["Cursor IDE"] -->|"ModelKit Operations"| KitOpsMCP["kitops_mcp\nFastMCP Server"]
        
        KitOpsMCP -->|"kit_inspect()"| KitCLI["Kit CLI\nSubprocess"]
        KitOpsMCP -->|"kit_pull()"| KitCLI
        KitOpsMCP -->|"kit_push()"| KitCLI  
        KitOpsMCP -->|"kit_remove()"| KitCLI
        
        KitCLI -->|"Remote Operations"| JozuHub["Jozu Hub Registry\njozuml/wine-class-prediction"]
        KitCLI -->|"Local Operations"| LocalStorage["Local ModelKit Storage"]
        
        KitCLI -->|"Command Results"| KitOpsMCP
        KitOpsMCP -->|"Formatted Response"| CursorIDE
    end
```

The KitOps MCP server exposes four primary tools:

| Tool | Purpose | Kit CLI Command |
|------|---------|-----------------|
| `kit_inspect` | Examine ModelKit metadata | `kit inspect <tag>` |
| `kit_pull` | Download ModelKit from registry | `kit pull <tag>` |
| `kit_push` | Upload ModelKit to registry | `kit push <path> <tag>` |
| `kit_remove` | Delete local ModelKit | `kit remove <tag>` |

#### Configuration

The server requires these environment variables in `.env`:

```
JOZU_USERNAME=<jozu_hub_email>
JOZU_PASSWORD=<jozu_hub_password>  
JOZU_NAMESPACE=<repository_name>
```

Sources:
- [kitops-mcp/README.md:35-47]()
- [kitops-mcp/server.py]()
- [kitops-mcp/ml-project/Kitfile:1-26]()

### SDV MCP Server  

The SDV MCP Server provides synthetic data generation capabilities using the Synthetic Data Vault library.

#### SDV MCP Architecture

```mermaid
graph TD
    subgraph "SDV MCP Server"
        CursorIDE["Cursor IDE"] -->|"Data Operations"| SDVMCP["sdv_mcp\nFastMCP Server"]
        
        SDVMCP -->|"sdv_generate()"| GenerateFunc["generate()"]
        SDVMCP -->|"sdv_evaluate()"| EvaluateFunc["evaluate()"]
        SDVMCP -->|"sdv_visualize()"| VisualizeFunc["visualize()"]
        
        GenerateFunc -->|"CSVHandler.read()"| DataFolder["data/\nhotels.csv, guests.csv\nmetadata.json"]
        GenerateFunc -->|"HMASynthesizer"| SDVLib["SDV Library\nSynthetic Data Generation"]
        GenerateFunc -->|"Output"| SyntheticFolder["synthetic_data/\nGenerated CSV Files"]
        
        EvaluateFunc -->|"evaluate_quality()"| SDVLib
        EvaluateFunc -->|"Compare"| DataFolder
        EvaluateFunc -->|"Compare"| SyntheticFolder
        
        VisualizeFunc -->|"get_column_plot()"| SDVLib
        VisualizeFunc -->|"Output"| PlotsFolder["evaluation_plots/\nVisualization PNG Files"]
        
        SDVMCP -->|"Results"| CursorIDE
    end
```

The SDV MCP server provides three core tools:

| Tool | Function | Output |
|------|----------|---------|
| `sdv_generate` | Generate synthetic data from real CSV data | Synthetic CSV files in `synthetic_data/` |
| `sdv_evaluate` | Compare synthetic vs real data quality | Quality metrics and scores |
| `sdv_visualize` | Create column distribution plots | PNG visualizations in `evaluation_plots/` |

#### Data Structure

The system expects this folder structure:

```
data/
├── metadata.json     # SDV metadata specification
├── hotels.csv       # Parent table  
└── guests.csv       # Child table with foreign key
```

Sources:
- [sdv-mcp/README.md:1-10]()
- [sdv-mcp/server.py:9-82]()
- [sdv-mcp/tools.py:9-189]()
- [sdv-mcp/data/metadata.json:1-77]()

### Audio Analysis Toolkit

The Audio Analysis Toolkit provides comprehensive audio processing through AssemblyAI integration, available as both a Streamlit app and MCP server.

#### Audio Analysis MCP Architecture

```mermaid
graph TD
    subgraph "Audio Analysis Toolkit"
        CursorIDE["Cursor IDE"] -->|"Audio Requests"| AudioMCP["assemblyai\nFastMCP Server"]
        StreamlitUI["Streamlit App\napp.py"] -->|"Direct Usage"| AssemblyAI["AssemblyAI API"]
        
        AudioMCP -->|"transcribe_audio()"| TranscribeFunc["transcribe_audio()"]
        AudioMCP -->|"get_audio_data()"| GetDataFunc["get_audio_data()"]
        
        TranscribeFunc -->|"TranscriptionConfig"| AssemblyAI
        GetDataFunc -->|"Access transcript"| GlobalTranscript["global transcript\nVariable"]
        
        AssemblyAI -->|"Transcript Object"| GlobalTranscript
        AssemblyAI -->|"Features"| AudioFeatures["Speaker Labels\nSentiment Analysis\nTopic Detection\nSummarization"]
        
        GlobalTranscript -->|"Formatted Data"| AudioMCP
        AudioMCP -->|"Response"| CursorIDE
    end
```

The Audio Analysis system provides two MCP tools:

| Tool | Parameters | Output |
|------|------------|--------|
| `transcribe_audio` | `audio_location: str` | Summary of transcript |
| `get_audio_data` | Feature flags (text, timestamps, summary, speakers, sentiment, topics) | Structured audio analysis data |

#### Audio Processing Features

The system supports comprehensive audio analysis:

- **Transcription**: Speech-to-text with timestamps
- **Speaker Detection**: Automatic speaker identification  
- **Sentiment Analysis**: Emotional tone analysis
- **Topic Detection**: IAB category classification
- **Summarization**: AI-generated content summaries
- **Interactive Chat**: Q&A with audio content via Lemur

Sources:
- [audio-analysis-toolkit/README.md:1-16]()
- [audio-analysis-toolkit/server.py:20-109]()
- [audio-analysis-toolkit/app.py:1-50]()

## MCP Tool Implementation Patterns

MCP tools are functions decorated with `@mcp.tool()` that expose domain functionality through a standardized interface:

### Tool Structure Pattern

```mermaid
graph TD
    subgraph "MCP Tool Implementation"
        Decorator["@mcp.tool()"] -->|"Wraps"| Function["Function\nwith Docstring & Types"]
        Function -->|"Executes"| Implementation["Domain Logic\nSubprocess/API/Library"]
        Implementation -->|"Returns"| Response["Typed Response\nstr | dict | structured"]
        
        subgraph "Example: kit_inspect"
            KitInspect["kit_inspect(tag: str)"] -->|"subprocess.run()"| KitCLI["kit inspect command"]
            KitCLI -->|"stdout"| ParsedOutput["Parsed CLI Output"]
        end
        
        subgraph "Example: sdv_generate"  
            SDVGenerate["sdv_generate(folder: str)"] -->|"CSVHandler.read()"| SDVLibrary["SDV HMASynthesizer"]
            SDVLibrary -->|"synthetic_data"| CSVFiles["Generated CSV Files"]
        end
    end
```

### Tool Requirements

Each MCP tool must include:

1. **Function signature** with type hints
2. **Comprehensive docstring** describing purpose, args, and returns
3. **Error handling** for domain-specific failures
4. **Structured responses** that MCP clients can parse

### Example Tool Implementations

**KitOps Tool Pattern:**
```python
@mcp.tool()
def kit_inspect(tag: str) -> str:
    """Inspect a ModelKit and return its metadata and structure.
    
    Args:
        tag (str): The ModelKit tag to inspect (e.g., 'jozu.ml/user/model:latest')
    
    Returns:
        str: Detailed information about the ModelKit structure and metadata
    """
```

**SDV Tool Pattern:**
```python
@mcp.tool()
def sdv_evaluate(folder_name: str) -> dict:
    """Evaluate the quality of synthetic data compared to real data.
    
    Args:
        folder_name (str): Path to folder containing original CSV data and metadata.json
    
    Returns:
        dict: Evaluation results including overall score and detailed properties
    """
```

Sources:
- [kitops-mcp/server.py:11-50]()
- [sdv-mcp/server.py:30-50]()
- [audio-analysis-toolkit/server.py:20-43]()

## MCP Server Setup and Configuration

### Installation and Dependencies

Each MCP server has specific dependencies managed through `uv` or `pip`:

**KitOps MCP Server:**
```bash
cd kitops-mcp
uv sync
```

**SDV MCP Server:**
```bash  
cd sdv-mcp
uv sync
```

**Audio Analysis Toolkit:**
```bash
cd audio-analysis-toolkit
pip install -r requirements.txt
```

### Environment Configuration

#### KitOps MCP Environment

Create `kitops-mcp/.env` with Jozu Hub credentials:
```
JOZU_USERNAME=<your_jozu_hub_email>
JOZU_PASSWORD=<your_jozu_hub_password>
JOZU_NAMESPACE=<repository_name>
```

#### Audio Analysis Environment  

Create `audio-analysis-toolkit/.env` with AssemblyAI API key:
```
ASSEMBLYAI_API_KEY=<your_assemblyai_api_key>
```

### MCP Client Configuration

Configure Cursor IDE to connect to MCP servers by adding to your global `mcp.json`:

```json
{
  "mcpServers": {
    "kitops_mcp": {
      "command": "uv",
      "args": [
        "--directory", 
        "/path/to/ai-engineering-hub/kitops-mcp",
        "run", "--with", "mcp", "server.py"
      ]
    },
    "sdv_mcp": {
      "command": "uv", 
      "args": [
        "--directory",
        "/path/to/ai-engineering-hub/sdv-mcp", 
        "run", "--with", "mcp", "server.py"
      ]
    },
    "assemblyai": {
      "command": "python",
      "args": ["server.py"],
      "env": {
        "ASSEMBLYAI_API_KEY": "YOUR_API_KEY"
      }
    }
  }
}
```

### Running MCP Servers

Each server runs independently via `mcp.run(transport="stdio")`:

```bash
# KitOps MCP
cd kitops-mcp && uv run --with mcp server.py

# SDV MCP  
cd sdv-mcp && uv run --with mcp server.py

# Audio Analysis MCP
cd audio-analysis-toolkit && python server.py
```

Sources:
- [kitops-mcp/README.md:50-77]()
- [sdv-mcp/README.md:14-40]()
- [audio-analysis-toolkit/README.md:64-87]()

## Integration Patterns and Workflows

### CLI Integration Pattern

MCP servers can wrap command-line tools through subprocess execution:

#### KitOps CLI Integration

```mermaid
graph TD
    subgraph "CLI Integration Pattern"
        MCPTool["kit_inspect()"] -->|"subprocess.run()"| CLICommand["kit inspect <tag>"]
        CLICommand -->|"stdout/stderr"| ProcessResult["subprocess.CompletedProcess"]
        ProcessResult -->|"returncode check"| ErrorHandling["Error Handling"]
        ProcessResult -->|"stdout.decode()"| ParsedOutput["Formatted Response"]
        
        subgraph "Environment Setup"
            EnvVars[".env File\nJOZU_USERNAME\nJOZU_PASSWORD"] -->|"os.environ"| CLICommand
            KitCLIBinary["kit CLI Binary"] -->|"PATH"| CLICommand
        end
    end
```

The CLI integration pattern involves:
1. **Environment preparation** with credentials and PATH setup
2. **Subprocess execution** with proper error handling  
3. **Output parsing** to format responses for MCP clients
4. **Error propagation** with meaningful error messages

### Library Integration Pattern

MCP servers can directly integrate with Python libraries:

#### SDV Library Integration

```mermaid
graph TD
    subgraph "Library Integration Pattern" 
        MCPTool["sdv_generate()"] -->|"CSVHandler.read()"| DataLoader["CSV Data Loading"]
        DataLoader -->|"Metadata.load_from_json()"| MetadataLoader["Metadata Processing"]
        MetadataLoader -->|"HMASynthesizer()"| Synthesizer["SDV Synthesizer"]
        Synthesizer -->|"fit(data)"| Training["Model Training"]
        Training -->|"sample(scale=1)"| Generation["Data Generation"]
        Generation -->|"to_csv()"| OutputFiles["CSV Output Files"]
        
        subgraph "Error Handling"
            FileCheck["File Existence\nValidation"] --> DataLoader
            MetadataValidation["Metadata Schema\nValidation"] --> MetadataLoader
            SynthesizerErrors["SDV Library\nExceptions"] --> Training
        end
    end
```

The library integration pattern includes:
1. **Input validation** for files and data structures
2. **Library object creation** with proper configuration
3. **Error handling** for library-specific exceptions
4. **Output management** with structured file organization

### API Integration Pattern

MCP servers can integrate with external APIs for specialized services:

#### AssemblyAI API Integration

```mermaid
graph TD
    subgraph "API Integration Pattern"
        MCPTool["transcribe_audio()"] -->|"TranscriptionConfig"| ConfigBuilder["Configuration Object"]
        ConfigBuilder -->|"Transcriber()"| APIClient["AssemblyAI Client"]
        APIClient -->|"transcribe()"| APIRequest["HTTP API Request"]
        APIRequest -->|"polling/webhook"| TranscriptResult["Transcript Object"]
        TranscriptResult -->|"attribute access"| FeatureExtraction["Feature Extraction\n(speakers, sentiment, etc.)"]
        
        subgraph "Configuration"
            EnvAPIKey["ASSEMBLYAI_API_KEY"] -->|"aai.settings.api_key"| APIClient
            AudioLocation["audio_location\n(URL or file path)"] --> APIRequest
            ProcessingOptions["speaker_labels=True\nsentiment_analysis=True\nsummarization=True"] --> ConfigBuilder
        end
    end
```

The API integration pattern involves:
1. **API client configuration** with authentication and settings
2. **Request building** with proper parameters and options
3. **Response handling** with structured data extraction
4. **State management** for multi-step processing workflows

Sources:
- [kitops-mcp/server.py:11-80]()
- [sdv-mcp/tools.py:20-46]()
- [audio-analysis-toolkit/server.py:31-42]()

## Conclusion

MCP-based agent systems provide a flexible, standardized way to build agent applications that can use a variety of tools and services. The three implementations in the repository demonstrate different approaches to building RAG systems with MCP:

1. **Eyelevel MCP RAG**: Simple integration with GroundX for document search and retrieval
2. **MCP Agentic RAG**: Combined vector database and web search capabilities
3. **Cursor LinkUp MCP**: Integration with LlamaIndex for advanced RAG capabilities

Each implementation follows the same basic pattern of defining tools with the `@mcp.tool()` decorator and exposing them through a FastMCP server, while integrating with different backend services and capabilities.

---

# Page: KitOps MCP Server

# KitOps MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kitops-mcp/README.md](kitops-mcp/README.md)
- [kitops-mcp/ml-project/Kitfile](kitops-mcp/ml-project/Kitfile)
- [kitops-mcp/ml-project/data/sample.csv](kitops-mcp/ml-project/data/sample.csv)
- [kitops-mcp/ml-project/docs/LICENSE](kitops-mcp/ml-project/docs/LICENSE)
- [kitops-mcp/ml-project/docs/README.md](kitops-mcp/ml-project/docs/README.md)
- [kitops-mcp/ml-project/model/model.pkl](kitops-mcp/ml-project/model/model.pkl)
- [kitops-mcp/ml-project/requirements.txt](kitops-mcp/ml-project/requirements.txt)
- [kitops-mcp/ml-project/train.py](kitops-mcp/ml-project/train.py)
- [kitops-mcp/prompt.txt](kitops-mcp/prompt.txt)
- [kitops-mcp/pyproject.toml](kitops-mcp/pyproject.toml)
- [kitops-mcp/server.py](kitops-mcp/server.py)
- [kitops-mcp/tools.py](kitops-mcp/tools.py)
- [kitops-mcp/util.py](kitops-mcp/util.py)

</details>



This document covers the KitOps MCP Server implementation, which provides a Model Control Protocol (MCP) interface for managing and distributing machine learning models using KitOps and Jozu Hub. The server enables AI agents to discover tools for creating, inspecting, pushing, pulling, and removing ModelKits from remote registries.

For information about other MCP protocol implementations in this repository, see [SDV MCP Server](#5.2) and [Audio Analysis Toolkit](#5.3).

## System Architecture

The KitOps MCP Server bridges the MCP protocol with KitOps functionality, enabling remote ModelKit management through standardized MCP tools.

### Core Components Overview

```mermaid
graph TB
    subgraph "MCP Layer"
        FastMCP["FastMCP Server<br/>(server.py)"]
        MCPTools["MCP Tool Definitions"]
    end
    
    subgraph "Implementation Layer"
        ToolsModule["tools.py<br/>Core Operations"]
        UtilModule["util.py<br/>Validation Logic"]
    end
    
    subgraph "KitOps Integration"
        KitOpsSDK["kitops.cli.kit<br/>CLI Interface"]
        ModelKitManager["ModelKitManager<br/>Kit Operations"]
        Kitfile["Kitfile<br/>Configuration"]
    end
    
    subgraph "External Services"
        JozuHub["Jozu Hub<br/>Remote Registry"]
        LocalFS["Local Filesystem<br/>Working Directory"]
    end
    
    FastMCP --> MCPTools
    MCPTools --> ToolsModule
    ToolsModule --> UtilModule
    ToolsModule --> KitOpsSDK
    ToolsModule --> ModelKitManager
    ToolsModule --> Kitfile
    
    ModelKitManager --> JozuHub
    ModelKitManager --> LocalFS
    KitOpsSDK --> JozuHub
```

Sources: [kitops-mcp/server.py:1-126](), [kitops-mcp/tools.py:1-153](), [kitops-mcp/util.py:1-24]()

### MCP Tool to Code Entity Mapping

```mermaid
graph LR
    subgraph "MCP Tools"
        CreateTool["create_kitfile"]
        InspectTool["inspect_modelkit"]
        PushTool["push_and_pack_modelkit"]
        PullTool["pull_and_unpack_modelkit"]
        RemoveTool["remove_modelkit"]
    end
    
    subgraph "tools.py Functions"
        CreateFunc["create()"]
        InspectFunc["inspect()"]
        PushFunc["push_and_pack()"]
        PullFunc["pull_and_unpack()"]
        RemoveFunc["remove()"]
    end
    
    subgraph "KitOps SDK Classes"
        InitFunc["init()"]
        RunFunc["_run()"]
        ManagerClass["ModelKitManager"]
        KitfileClass["Kitfile"]
    end
    
    CreateTool --> CreateFunc
    InspectTool --> InspectFunc
    PushTool --> PushFunc
    PullTool --> PullFunc
    RemoveTool --> RemoveFunc
    
    CreateFunc --> InitFunc
    CreateFunc --> KitfileClass
    InspectFunc --> RunFunc
    PushFunc --> ManagerClass
    PullFunc --> ManagerClass
    RemoveFunc --> ManagerClass
```

Sources: [kitops-mcp/server.py:10-121](), [kitops-mcp/tools.py:11-152]()

## MCP Tool Implementations

### Kitfile Creation Tool

The `create_kitfile` tool initializes or updates Kitfile configurations for ModelKit projects.

| Parameter | Type | Description |
|-----------|------|-------------|
| `working_dir` | str | Absolute or relative path to target directory |
| `modelkit_name` | str | Name for the ModelKit reference |

**Implementation Details:**
- Validates directory existence before creation
- Handles existing Kitfile overwrites through temporary file management
- Uses `kitops.cli.kit.init()` for Kitfile generation
- Returns confirmation message with operation type (Created/Overwritten)

Sources: [kitops-mcp/server.py:10-31](), [kitops-mcp/tools.py:11-51]()

### ModelKit Inspection Tool

The `inspect_modelkit` tool retrieves detailed information about ModelKits from remote registries.

| Parameter | Type | Description |
|-----------|------|-------------|
| `modelkit_tag` | str | ModelKit tag in format `registry/namespace/repository:tag` |
| `**kwargs` | dict | Additional command flags |

**Implementation Process:**
1. Tag validation using `validate_modelkit_tag()`
2. Command construction: `["kit", "inspect", "--remote", modelkit_tag]`
3. Execution via `_run()` from KitOps CLI
4. JSON parsing of stdout result

Sources: [kitops-mcp/server.py:34-52](), [kitops-mcp/tools.py:53-71]()

### Push and Pack Operations

The `push_and_pack_modelkit` tool packages local projects and pushes them as ModelKits to remote registries.

**Prerequisites:**
- Valid Kitfile in working directory
- Proper authentication for remote registry

**Workflow:**
1. Directory and tag validation
2. Kitfile existence verification at `os.path.join(working_dir, "Kitfile")`
3. `ModelKitManager` instantiation with working directory and tag
4. Kitfile assignment to manager instance
5. Execution of `pack_and_push_modelkit()` method

Sources: [kitops-mcp/server.py:55-74](), [kitops-mcp/tools.py:73-102]()

### Pull and Unpack Operations

The `pull_and_unpack_modelkit` tool downloads ModelKits from remote registries and extracts them locally.

| Parameter | Type | Description |
|-----------|------|-------------|
| `working_dir` | str | Target directory for unpacking |
| `modelkit_tag` | str | ModelKit identifier |
| `filters` | List[str] | Optional component filters |

**Valid Filter Values:**
- `datasets` - Download only dataset components
- `code` - Download only code components  
- `model` - Download only model files
- `docs` - Download only documentation

**Implementation Logic:**
- Creates working directory if non-existent
- Validates filters against allowed set: `{"datasets", "code", "model", "docs"}`
- Uses `ModelKitManager.pull_and_unpack_modelkit(filters=filters)`

Sources: [kitops-mcp/server.py:77-100](), [kitops-mcp/tools.py:105-135]()

### ModelKit Removal Tool

The `remove_modelkit` tool deletes ModelKits from remote registries.

**Operation Characteristics:**
- Remote-only deletion (`local=False, remote=True`)
- Irreversible operation requiring caution
- Uses `ModelKitManager.remove_modelkit()` method

Sources: [kitops-mcp/server.py:103-120](), [kitops-mcp/tools.py:138-152]()

## ModelKit Lifecycle Workflow

```mermaid
sequenceDiagram
    participant Agent as "MCP Client"
    participant Server as "FastMCP Server"
    participant Tools as "tools.py"
    participant Manager as "ModelKitManager"
    participant Registry as "Jozu Hub"
    
    Note over Agent,Registry: ModelKit Creation Flow
    Agent->>Server: create_kitfile(working_dir, name)
    Server->>Tools: create(working_dir, name)
    Tools->>Tools: validate_directory()
    Tools->>Tools: init() -> Kitfile
    Tools-->>Agent: "Created Kitfile successfully"
    
    Note over Agent,Registry: ModelKit Publishing Flow
    Agent->>Server: push_and_pack_modelkit(tag, dir)
    Server->>Tools: push_and_pack(tag, dir)
    Tools->>Manager: ModelKitManager(dir, tag)
    Manager->>Registry: pack_and_push_modelkit()
    Manager-->>Agent: "Successfully pushed to registry"
    
    Note over Agent,Registry: ModelKit Retrieval Flow
    Agent->>Server: pull_and_unpack_modelkit(dir, tag, filters)
    Server->>Tools: pull_and_unpack(dir, tag, filters)
    Tools->>Manager: ModelKitManager(dir, tag)
    Manager->>Registry: pull_and_unpack_modelkit(filters)
    Registry-->>Agent: "Successfully pulled ModelKit"
```

Sources: [kitops-mcp/server.py:10-120](), [kitops-mcp/tools.py:11-152]()

## Configuration and Setup

### Environment Configuration

The system requires a `.env` file with Jozu Hub credentials:

```env
JOZU_USERNAME=<your_jozu_hub_email>
JOZU_PASSWORD=<your_jozu_hub_account_password>
JOZU_NAMESPACE=<name_of_repository_in_jozu_hub>
```

### MCP Server Configuration

MCP clients connect using the following configuration structure:

```json
{
  "mcpServers": {
    "kitops_mcp": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/kitops-mcp",
        "run",
        "--with",
        "mcp",
        "server.py"
      ]
    }
  }
}
```

### Dependencies

The project uses the following key dependencies defined in `pyproject.toml`:

| Package | Version | Purpose |
|---------|---------|---------|
| `kitops` | >=1.2.1 | Core KitOps functionality |
| `mcp[cli]` | >=1.9.4 | MCP protocol implementation |

Sources: [kitops-mcp/README.md:35-46](), [kitops-mcp/README.md:59-74](), [kitops-mcp/pyproject.toml:6-10]()

## Example ModelKit Structure

The repository includes a sample ML project demonstrating ModelKit organization:

### Project Structure

```
ml-project/
├── Kitfile              # ModelKit configuration
├── train.py             # Training script
├── requirements.txt     # Python dependencies
├── data/
│   └── sample.csv       # Dataset
├── model/
│   └── model.pkl        # Trained model
└── docs/
    ├── README.md        # Documentation
    └── LICENSE          # License file
```

### Kitfile Configuration

The `Kitfile` defines ModelKit components with metadata:

```yaml
manifestVersion: '1.0'
package:
  name: ml-project
  version: '1.0'
  description: Sample ML project to demonstrate PyKitOps SDK
code:
- path: train.py
  description: Script to train the model
  license: Apache 2.0
datasets:
- name: dataset
  path: data/sample.csv
  description: full dataset
model:
  name: logistic-regression-model
  path: model/model.pkl
  version: '1.0'
  description: Logistic Regression Model on sample dataset
```

Sources: [kitops-mcp/ml-project/Kitfile:1-26](), [kitops-mcp/ml-project/docs/README.md:53-64]()

## Validation and Error Handling

### ModelKit Tag Validation

The `validate_modelkit_tag()` function enforces proper tag formatting:

**Required Format:** `registry/namespace/repository:tag`

**Validation Rules:**
- Minimum two forward slashes for path separation
- Single colon for tag separation  
- Non-empty components in all positions
- String type validation

**Error Conditions:**
- Empty or non-string input
- Missing path separators
- Empty registry, namespace, repository, or tag components

Sources: [kitops-mcp/util.py:1-24](), [kitops-mcp/tools.py:8-8]()

---

# Page: SDV MCP Server

# SDV MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdv-mcp/README.md](sdv-mcp/README.md)
- [sdv-mcp/data/guests.csv](sdv-mcp/data/guests.csv)
- [sdv-mcp/data/hotels.csv](sdv-mcp/data/hotels.csv)
- [sdv-mcp/data/metadata.json](sdv-mcp/data/metadata.json)
- [sdv-mcp/prompt.txt](sdv-mcp/prompt.txt)
- [sdv-mcp/pyproject.toml](sdv-mcp/pyproject.toml)
- [sdv-mcp/server.py](sdv-mcp/server.py)
- [sdv-mcp/tools.py](sdv-mcp/tools.py)
- [sdv-mcp/uv.lock](sdv-mcp/uv.lock)

</details>



This document covers the SDV (Synthetic Data Vault) MCP Server, a Model Control Protocol implementation that enables agents to generate, evaluate, and visualize synthetic tabular data using the SDV library. The server provides a standardized interface for local synthetic data generation workflows through MCP tool discovery and execution.

For information about other MCP protocol implementations, see [KitOps MCP Server](#5.1) and [Audio Analysis Toolkit](#5.3).

## Purpose and Architecture

The SDV MCP Server orchestrates synthetic data generation workflows by exposing three core operations through the MCP protocol. It enables AI agents to create statistically valid synthetic datasets from real tabular data while maintaining referential integrity across related tables.

### MCP Integration Architecture

```mermaid
graph TB
    subgraph "MCP Host Environment"
        Cursor["Cursor IDE"]
        Agent["AI Agent"]
    end
    
    subgraph "SDV MCP Server"
        FastMCP["FastMCP Framework"]
        ServerPy["server.py"]
        ToolsPy["tools.py"]
    end
    
    subgraph "SDV Core Libraries"
        SDVLib["SDV Library"]
        HMASynth["HMASynthesizer"]
        Evaluator["evaluate_quality"]
        Plotter["get_column_plot"]
    end
    
    subgraph "Data Layer"
        RealData["CSV Files"]
        Metadata["metadata.json"]
        SyntheticData["synthetic_data/"]
        Plots["evaluation_plots/"]
    end
    
    Cursor -->|"MCP Protocol"| FastMCP
    Agent -->|"Tool Calls"| FastMCP
    FastMCP --> ServerPy
    ServerPy --> ToolsPy
    
    ToolsPy --> HMASynth
    ToolsPy --> Evaluator
    ToolsPy --> Plotter
    
    HMASynth --> SDVLib
    Evaluator --> SDVLib
    Plotter --> SDVLib
    
    ToolsPy --> RealData
    ToolsPy --> Metadata
    ToolsPy --> SyntheticData
    ToolsPy --> Plots
```

**Sources:** [sdv-mcp/server.py:1-6](), [sdv-mcp/README.md:1-10]()

### Tool Registration and Discovery

```mermaid
graph LR
    subgraph "MCP Server Registration"
        FastMCPInit["FastMCP('sdv_mcp')"]
        
        subgraph "Tool Decorators"
            GenerateTool["@mcp.tool() sdv_generate"]
            EvaluateTool["@mcp.tool() sdv_evaluate"]
            VisualizeTool["@mcp.tool() sdv_visualize"]
        end
        
        subgraph "Tool Functions"
            GenerateFunc["generate(folder_name)"]
            EvaluateFunc["evaluate(folder_name)"]
            VisualizeFunc["visualize(folder_name, table_name, column_name)"]
        end
    end
    
    FastMCPInit --> GenerateTool
    FastMCPInit --> EvaluateTool
    FastMCPInit --> VisualizeTool
    
    GenerateTool --> GenerateFunc
    EvaluateTool --> EvaluateFunc
    VisualizeTool --> VisualizeFunc
```

**Sources:** [sdv-mcp/server.py:5-6](), [sdv-mcp/server.py:9-28](), [sdv-mcp/server.py:30-49](), [sdv-mcp/server.py:52-77]()

## Core Functionality

### Data Generation Pipeline

The `sdv_generate` tool implements a complete synthetic data generation workflow using the HMA (Hierarchical Multi-table Aggregation) synthesizer approach.

```mermaid
flowchart TD
    Input["folder_name parameter"]
    
    subgraph "Data Loading"
        CheckFolder["os.path.exists(folder_name)"]
        CheckMetadata["os.path.exists(metadata_file)"]
        CSVHandler["CSVHandler().read()"]
        MetadataLoad["Metadata.load_from_json()"]
    end
    
    subgraph "Synthesis Process"
        CreateSynth["HMASynthesizer(metadata)"]
        FitModel["synthesizer.fit(data)"]
        GenerateData["synthesizer.sample(scale=1)"]
    end
    
    subgraph "Output Management"
        CreateDir["os.makedirs('synthetic_data')"]
        SaveCSV["df.to_csv() for each table"]
        ReturnMessage["Success message with table count"]
    end
    
    Input --> CheckFolder
    CheckFolder --> CheckMetadata
    CheckMetadata --> CSVHandler
    CSVHandler --> MetadataLoad
    MetadataLoad --> CreateSynth
    CreateSynth --> FitModel
    FitModel --> GenerateData
    GenerateData --> CreateDir
    CreateDir --> SaveCSV
    SaveCSV --> ReturnMessage
```

**Sources:** [sdv-mcp/tools.py:9-45](), [sdv-mcp/tools.py:22-30]()

### Quality Evaluation System

The `sdv_evaluate` tool compares synthetic data quality against real data using SDV's built-in evaluation metrics.

| Evaluation Component | Implementation | Output |
|---------------------|---------------|---------|
| Data Loading | `pd.read_csv()` for each table | Real and synthetic data dictionaries |
| Quality Assessment | `evaluate_quality()` from SDV | Overall quality score |
| Property Analysis | `quality_report.get_properties()` | Detailed property metrics |
| Result Formatting | `to_dict(orient="records")` | Structured JSON response |

**Sources:** [sdv-mcp/tools.py:48-107](), [sdv-mcp/tools.py:90-103]()

### Visualization Generation

The `sdv_visualize` tool creates comparative plots for specific columns using SDV's plotting capabilities.

```mermaid
graph TB
    subgraph "Input Validation"
        ValidateTable["table_name in metadata.tables"]
        ValidateColumn["column_name in real_data.columns"]
        ValidateFiles["Check CSV file existence"]
    end
    
    subgraph "Data Preparation"
        LoadReal["pd.read_csv(real_path)"]
        LoadSynthetic["pd.read_csv(synthetic_path)"]
        CreateDicts["Build data dictionaries"]
    end
    
    subgraph "Plot Generation"
        GetColumnPlot["get_column_plot()"]
        CreateFilename["safe_column_name processing"]
        WriteImage["fig.write_image(filepath)"]
    end
    
    ValidateTable --> ValidateColumn
    ValidateColumn --> ValidateFiles
    ValidateFiles --> LoadReal
    LoadReal --> LoadSynthetic
    LoadSynthetic --> CreateDicts
    CreateDicts --> GetColumnPlot
    GetColumnPlot --> CreateFilename
    CreateFilename --> WriteImage
```

**Sources:** [sdv-mcp/tools.py:110-188](), [sdv-mcp/tools.py:164-183]()

## Data Model and Schema

### Metadata Structure

The system uses a JSON metadata schema to define table relationships and column specifications for synthetic data generation.

```mermaid
erDiagram
    HOTELS ||--o{ GUESTS : "hotel_id"
    
    HOTELS {
        string hotel_id PK
        string city
        string state
        float rating
        string classification
    }
    
    GUESTS {
        string guest_email PK
        string hotel_id FK
        boolean has_rewards
        string room_type
        float amenities_fee
        datetime checkin_date
        datetime checkout_date
        float room_rate
        string billing_address
        string credit_card_number
    }
```

**Sources:** [sdv-mcp/data/metadata.json:1-76](), [sdv-mcp/data/hotels.csv:1-12](), [sdv-mcp/data/guests.csv:1-100]()

### SDV Column Type Mappings

| SDV Type | Purpose | Example Columns |
|----------|---------|----------------|
| `id` | Primary/foreign keys with regex patterns | `hotel_id`, `guest_email` |
| `categorical` | Discrete categorical values | `classification`, `room_type` |
| `numerical` | Continuous numeric values | `rating`, `amenities_fee` |
| `datetime` | Temporal data with format specs | `checkin_date`, `checkout_date` |
| `email` | Email addresses (PII) | `guest_email` |
| `address` | Physical addresses (PII) | `billing_address` |
| `credit_card_number` | Credit card data (PII) | `credit_card_number` |

**Sources:** [sdv-mcp/data/metadata.json:4-63]()

## Tool Interface Specifications

### sdv_generate Tool

```python
def sdv_generate(folder_name: str) -> str
```

- **Input:** Path to folder containing CSV files and `metadata.json`
- **Output:** Success message with table count and names
- **Side Effects:** Creates `synthetic_data/` directory with generated CSV files
- **Error Handling:** FileNotFoundError for missing folders/files, RuntimeError for generation failures

**Sources:** [sdv-mcp/server.py:10-27]()

### sdv_evaluate Tool

```python
def sdv_evaluate(folder_name: str) -> dict
```

- **Input:** Path to original data folder
- **Output:** Dictionary with `Overall Score` and `Properties` metrics
- **Dependencies:** Requires `synthetic_data/` folder from prior generation
- **Metrics:** Statistical quality measures comparing real vs synthetic data distributions

**Sources:** [sdv-mcp/server.py:31-49]()

### sdv_visualize Tool

```python
def sdv_visualize(folder_name: str, table_name: str, column_name: str) -> str
```

- **Input:** Data folder path, target table name, target column name
- **Output:** File path to saved visualization PNG
- **Side Effects:** Creates `evaluation_plots/` directory with comparison plots
- **Plot Types:** Distribution comparisons based on column data type

**Sources:** [sdv-mcp/server.py:53-77]()

## File Structure and Dependencies

### Project Organization

```mermaid
graph TD
    subgraph "SDV MCP Project Structure"
        Root["sdv-mcp/"]
        
        subgraph "Core Implementation"
            ServerPy["server.py - MCP tool registration"]
            ToolsPy["tools.py - SDV operations"]
            PyProject["pyproject.toml - dependencies"]
        end
        
        subgraph "Sample Data"
            DataDir["data/"]
            HotelsCSV["hotels.csv"]
            GuestsCSV["guests.csv"]
            MetadataJSON["metadata.json"]
        end
        
        subgraph "Generated Output"
            SynthDir["synthetic_data/ - Generated CSVs"]
            PlotsDir["evaluation_plots/ - Visualization PNGs"]
        end
        
        subgraph "Configuration"
            README["README.md - Setup instructions"]
            PromptTxt["prompt.txt - Example commands"]
            UVLock["uv.lock - Dependency lock"]
        end
    end
    
    Root --> ServerPy
    Root --> ToolsPy
    Root --> PyProject
    Root --> DataDir
    Root --> README
    Root --> PromptTxt
    Root --> UVLock
    
    DataDir --> HotelsCSV
    DataDir --> GuestsCSV
    DataDir --> MetadataJSON
    
    Root -.->|"Generated by tools"| SynthDir
    Root -.->|"Generated by tools"| PlotsDir
```

**Sources:** [sdv-mcp/README.md:1-51](), [sdv-mcp/pyproject.toml:1-12]()

### Key Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `mcp[cli]` | >=1.8.0 | MCP protocol implementation and CLI tools |
| `sdv` | >=1.20.1 | Core synthetic data generation library |
| `plotly` | >=6.0.1 | Visualization generation for column plots |
| `kaleido` | ==0.2.1 | Static image export for Plotly figures |

**Sources:** [sdv-mcp/pyproject.toml:7-12]()

---

# Page: Audio Analysis Toolkit

# Audio Analysis Toolkit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio-analysis-toolkit/README.md](audio-analysis-toolkit/README.md)
- [audio-analysis-toolkit/app.py](audio-analysis-toolkit/app.py)
- [audio-analysis-toolkit/assets/logo.png](audio-analysis-toolkit/assets/logo.png)
- [audio-analysis-toolkit/podcast.mp3](audio-analysis-toolkit/podcast.mp3)
- [audio-analysis-toolkit/requirements.txt](audio-analysis-toolkit/requirements.txt)
- [audio-analysis-toolkit/server.py](audio-analysis-toolkit/server.py)

</details>



## Purpose and Scope

The Audio Analysis Toolkit provides comprehensive audio processing capabilities through AssemblyAI's speech-to-text and analysis services, exposed via both an interactive Streamlit web interface and a Model Control Protocol (MCP) server for programmatic access. The system supports transcription with timestamps, speaker detection, sentiment analysis, topic categorization, summarization, and conversational AI interaction with audio content.

For general MCP protocol information, see [MCP Protocol Systems](#5). For synthetic data generation, see [SDV MCP Server](#5.2).

## System Architecture

### High-Level System Overview

```mermaid
graph TB
    subgraph "User Interfaces"
        WEB["Streamlit Web App<br/>(app.py)"]
        MCP["MCP Server<br/>(server.py)"]
    end
    
    subgraph "Core Processing"
        AAI["AssemblyAI Client<br/>(aai.Transcriber)"]
        CONFIG["TranscriptionConfig<br/>(speaker_labels, sentiment, etc.)"]
    end
    
    subgraph "Analysis Features"
        TRANSCRIPT["transcript.get_sentences()"]
        SPEAKERS["transcript.utterances"]
        SENTIMENT["transcript.sentiment_analysis"]
        TOPICS["transcript.iab_categories"]
        SUMMARY["transcript.summary"]
        CHAT["transcript.lemur.task()"]
    end
    
    subgraph "External Services"
        ASSEMBLY["AssemblyAI API"]
        CLAUDE["Claude 3.5 Sonnet<br/>(via Lemur)"]
    end
    
    WEB --> AAI
    MCP --> AAI
    AAI --> CONFIG
    AAI --> ASSEMBLY
    
    ASSEMBLY --> TRANSCRIPT
    ASSEMBLY --> SPEAKERS
    ASSEMBLY --> SENTIMENT
    ASSEMBLY --> TOPICS
    ASSEMBLY --> SUMMARY
    
    CHAT --> CLAUDE
    
    style WEB fill:#f9f9f9
    style MCP fill:#f9f9f9
    style AAI fill:#e1f5fe
    style ASSEMBLY fill:#fff3e0
```

Sources: [audio-analysis-toolkit/app.py:1-814](), [audio-analysis-toolkit/server.py:1-110]()

### Component Integration Flow

```mermaid
graph LR
    subgraph "File Upload & Processing"
        UPLOAD["st.file_uploader()"]
        AUDIO["audio_file"]
        PROCESS["aai.Transcriber().transcribe()"]
    end
    
    subgraph "Analysis Pipeline"
        CONF["aai.TranscriptionConfig"]
        TRANS["transcript object"]
        FEATURES["Analysis Features"]
    end
    
    subgraph "UI Components"
        TABS["st.tabs()"]
        TRANS_TAB["display_transcription()"]
        SPEAK_TAB["display_speakers()"]
        SENT_TAB["display_sentiment()"]
        TOPIC_TAB["display_topics()"]
        CHAT_TAB["display_chat()"]
        SUMM_TAB["display_summary()"]
    end
    
    UPLOAD --> AUDIO
    AUDIO --> PROCESS
    PROCESS --> CONF
    CONF --> TRANS
    TRANS --> FEATURES
    
    FEATURES --> TABS
    TABS --> TRANS_TAB
    TABS --> SPEAK_TAB
    TABS --> SENT_TAB
    TABS --> TOPIC_TAB
    TABS --> CHAT_TAB
    TABS --> SUMM_TAB
    
    style UPLOAD fill:#f9f9f9
    style PROCESS fill:#e1f5fe
    style FEATURES fill:#fff3e0
```

Sources: [audio-analysis-toolkit/app.py:709-813](), [audio-analysis-toolkit/app.py:769-810]()

## Core Components

### AssemblyAI Configuration

The system uses a comprehensive `TranscriptionConfig` to enable multiple analysis features simultaneously:

| Feature | Configuration Field | Purpose |
|---------|---------------------|---------|
| Speaker Detection | `speaker_labels=True` | Identify different speakers |
| Topic Analysis | `iab_categories=True` | Categorize content themes |
| Speaker Count | `speakers_expected=2` | Optimize for expected speakers |
| Sentiment Analysis | `sentiment_analysis=True` | Analyze emotional tone |
| Summarization | `summarization=True` | Generate content summaries |
| Language Detection | `language_detection=True` | Auto-detect audio language |

The configuration is instantiated identically in both interfaces:

```python
config = aai.TranscriptionConfig(
    speaker_labels=True,
    iab_categories=True,
    speakers_expected=2,
    sentiment_analysis=True,
    summarization=True,
    language_detection=True
)
```

Sources: [audio-analysis-toolkit/app.py:770-777](), [audio-analysis-toolkit/server.py:32-39]()

### Data Processing Functions

#### Timestamp Formatting

Both interfaces use consistent timestamp formatting to convert milliseconds to `HH:MM:SS` format:

- **Streamlit**: `timestamp_string(milliseconds)` at [audio-analysis-toolkit/app.py:457-462]()
- **MCP Server**: `_format_timestamp(ms)` at [audio-analysis-toolkit/server.py:12-18]()

#### Analysis Display Functions

The Streamlit interface provides specialized display functions for each analysis type:

| Function | Purpose | Key Data Access |
|----------|---------|-----------------|
| `display_transcription()` | Show timestamped text | `transcript.get_sentences()` |
| `display_speakers()` | Speaker analysis | `transcript.utterances` |
| `display_sentiment()` | Emotional analysis | `transcript.sentiment_analysis` |
| `display_topics()` | Topic categorization | `transcript.iab_categories.summary` |
| `display_summary()` | Content summary | `transcript.summary` |
| `display_chat()` | Interactive Q&A | `transcript.lemur.task()` |

Sources: [audio-analysis-toolkit/app.py:464-661]()

## User Interfaces

### Streamlit Web Application

#### Application Structure

```mermaid
graph TD
    subgraph "Session State Management"
        SESSION["st.session_state"]
        ID["session_state.id"]
        CACHE["session_state.file_cache"]
        MESSAGES["session_state.messages"]
        TRANSCRIPT["session_state.transcript"]
    end
    
    subgraph "UI Layout"
        SIDEBAR["st.sidebar"]
        MAIN["Main Content Area"]
        UPLOAD_UI["st.file_uploader()"]
        TABS_UI["st.tabs()"]
    end
    
    subgraph "File Processing"
        AUDIO_PLAYER["st.audio()"]
        SPINNER["st.spinner()"]
        SUCCESS["st.success()"]
    end
    
    SESSION --> ID
    SESSION --> CACHE
    SESSION --> MESSAGES
    SESSION --> TRANSCRIPT
    
    SIDEBAR --> UPLOAD_UI
    MAIN --> TABS_UI
    
    UPLOAD_UI --> AUDIO_PLAYER
    AUDIO_PLAYER --> SPINNER
    SPINNER --> SUCCESS
    
    style SESSION fill:#f9f9f9
    style UPLOAD_UI fill:#e1f5fe
    style TABS_UI fill:#fff3e0
```

Sources: [audio-analysis-toolkit/app.py:24-28](), [audio-analysis-toolkit/app.py:664-726](), [audio-analysis-toolkit/app.py:784-810]()

#### Tab-Based Analysis Interface

The main interface organizes analysis results into six tabs:

1. **📝 Transcription** - Full timestamped transcript using `transcript.get_sentences()`
2. **📋 Summary** - AI-generated summary from `transcript.summary`
3. **👥 Speakers** - Speaker analysis from `transcript.utterances`
4. **😊 Sentiment** - Emotional analysis from `transcript.sentiment_analysis`
5. **🏷️ Topics** - Topic detection from `transcript.iab_categories.summary`
6. **💬 Chat** - Interactive Q&A using `transcript.lemur.task()`

Sources: [audio-analysis-toolkit/app.py:784-792](), [audio-analysis-toolkit/app.py:794-810]()

### MCP Server Interface

#### Tool Definitions

```mermaid
graph TB
    subgraph "MCP Tools"
        TRANSCRIBE["transcribe_audio()"]
        GET_DATA["get_audio_data()"]
    end
    
    subgraph "Tool Parameters"
        AUDIO_LOC["audio_location: str"]
        FLAGS["Boolean flags:<br/>text, timestamps, summary,<br/>speakers, sentiment, topics"]
    end
    
    subgraph "Data Access"
        GLOBAL_TRANSCRIPT["global transcript"]
        SENTENCES["transcript.get_sentences()"]
        UTTERANCES["transcript.utterances"]
        SENTIMENT_DATA["transcript.sentiment_analysis"]
        TOPIC_DATA["transcript.iab_categories.summary"]
    end
    
    TRANSCRIBE --> AUDIO_LOC
    GET_DATA --> FLAGS
    
    TRANSCRIBE --> GLOBAL_TRANSCRIPT
    GET_DATA --> SENTENCES
    GET_DATA --> UTTERANCES
    GET_DATA --> SENTIMENT_DATA
    GET_DATA --> TOPIC_DATA
    
    style TRANSCRIBE fill:#e1f5fe
    style GET_DATA fill:#fff3e0
    style GLOBAL_TRANSCRIPT fill:#f9f9f9
```

Sources: [audio-analysis-toolkit/server.py:20-43](), [audio-analysis-toolkit/server.py:44-106]()

#### MCP Tool Implementation

The server provides two primary tools:

**`transcribe_audio(audio_location: str)`**
- Accepts file paths or URLs
- Returns transcript summary
- Stores result in global `transcript` variable

**`get_audio_data(flags...)`**
- Retrieves specific analysis features
- Configurable via boolean flags
- Returns structured data dictionary

Sources: [audio-analysis-toolkit/server.py:20-43](), [audio-analysis-toolkit/server.py:44-106]()

## Data Flow and Processing

### Audio Processing Pipeline

```mermaid
graph TD
    subgraph "Input Processing"
        INPUT["Audio File Input"]
        VALIDATE["File Validation<br/>(WAV, MP3, MP4, M4A, FLAC)"]
    end
    
    subgraph "AssemblyAI Processing"
        API_CALL["aai.Transcriber().transcribe()"]
        CONFIG_APPLY["Apply TranscriptionConfig"]
        AI_ANALYSIS["AI Processing Pipeline"]
    end
    
    subgraph "Response Processing"
        TRANSCRIPT_OBJ["transcript object"]
        EXTRACT_FEATURES["Feature Extraction"]
    end
    
    subgraph "Feature Types"
        TEXT_FEAT["Text: get_sentences()"]
        SPEAKER_FEAT["Speakers: utterances"]
        SENTIMENT_FEAT["Sentiment: sentiment_analysis"]
        TOPIC_FEAT["Topics: iab_categories"]
        SUMMARY_FEAT["Summary: summary"]
        CHAT_FEAT["Chat: lemur.task()"]
    end
    
    INPUT --> VALIDATE
    VALIDATE --> API_CALL
    API_CALL --> CONFIG_APPLY
    CONFIG_APPLY --> AI_ANALYSIS
    AI_ANALYSIS --> TRANSCRIPT_OBJ
    TRANSCRIPT_OBJ --> EXTRACT_FEATURES
    
    EXTRACT_FEATURES --> TEXT_FEAT
    EXTRACT_FEATURES --> SPEAKER_FEAT
    EXTRACT_FEATURES --> SENTIMENT_FEAT
    EXTRACT_FEATURES --> TOPIC_FEAT
    EXTRACT_FEATURES --> SUMMARY_FEAT
    EXTRACT_FEATURES --> CHAT_FEAT
    
    style INPUT fill:#f9f9f9
    style AI_ANALYSIS fill:#e1f5fe
    style TRANSCRIPT_OBJ fill:#fff3e0
```

Sources: [audio-analysis-toolkit/app.py:769-781](), [audio-analysis-toolkit/server.py:32-42]()

### Sentiment Analysis Data Structure

The sentiment analysis processing demonstrates the system's data handling patterns:

```mermaid
graph LR
    subgraph "Raw Sentiment Data"
        SENT_LIST["transcript.sentiment_analysis"]
        SENT_ITEM["sentiment item"]
    end
    
    subgraph "Processing Functions"
        COUNT_LOGIC["Count by sentiment type"]
        DISPLAY_LOGIC["Format for display"]
    end
    
    subgraph "Output Structures"
        COUNTS["sentiment_counts dict<br/>POSITIVE, NEUTRAL, NEGATIVE"]
        DETAILS["details list<br/>timestamp, speaker, text, sentiment"]
        UI_ELEMENTS["st.success(), st.info(), st.error()"]
    end
    
    SENT_LIST --> SENT_ITEM
    SENT_ITEM --> COUNT_LOGIC
    SENT_ITEM --> DISPLAY_LOGIC
    
    COUNT_LOGIC --> COUNTS
    DISPLAY_LOGIC --> DETAILS
    DETAILS --> UI_ELEMENTS
    
    style SENT_LIST fill:#f9f9f9
    style COUNTS fill:#e1f5fe
    style UI_ELEMENTS fill:#fff3e0
```

Sources: [audio-analysis-toolkit/app.py:530-582](), [audio-analysis-toolkit/server.py:90-102]()

## Configuration and Setup

### Environment Configuration

The system requires AssemblyAI API credentials configured via environment variables:

| Component | Configuration Method | Environment Variable |
|-----------|---------------------|---------------------|
| Streamlit App | `load_dotenv()` + `os.getenv()` | `ASSEMBLYAI_API_KEY` |
| MCP Server | Direct environment access | `ASSEMBLYAI_API_KEY` |

Both components set the API key using: `aai.settings.api_key = os.getenv("ASSEMBLYAI_API_KEY")`

Sources: [audio-analysis-toolkit/app.py:10-14](), [audio-analysis-toolkit/server.py:7-8](), [audio-analysis-toolkit/README.md:35-40]()

### Deployment Options

#### Streamlit Web Application
```bash
streamlit run app.py
```

#### MCP Server Integration
The server integrates with MCP-compatible clients like Cursor via JSON configuration:

```json
{
    "mcpServers": {
        "assemblyai": {
            "command": "python",
            "args": ["server.py"],
            "env": {
                "ASSEMBLYAI_API_KEY": "YOUR_ASSEMBLYAI_API_KEY"
            }
        }
    }
}
```

Sources: [audio-analysis-toolkit/README.md:44-89](), [audio-analysis-toolkit/server.py:108-110]()

## Integration with Multi-Agent Systems

The MCP server enables integration with AI agents and multi-agent workflows. The `FastMCP` framework provides the protocol implementation:

```python
mcp = FastMCP("AssemblyAI Audio Analysis")
```

This allows agents to:
- Transcribe audio files programmatically via `transcribe_audio()`
- Extract specific analysis features via `get_audio_data()`
- Process results for downstream workflows

The chat functionality uses Claude 3.5 Sonnet via AssemblyAI's Lemur interface: `transcript.lemur.task(full_prompt, final_model=aai.LemurModel.claude3_5_sonnet)`

Sources: [audio-analysis-toolkit/server.py:1-10](), [audio-analysis-toolkit/app.py:652-654]()

---

# Page: Pixeltable MCP Integration

# Pixeltable MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixeltable-mcp/crewai_mcp.ipynb](pixeltable-mcp/crewai_mcp.ipynb)

</details>



This document covers the Pixeltable MCP integration system, which provides a multimodal AI workflow that intelligently routes media queries to specialized agents using CrewAI Flows and the Model Control Protocol (MCP). The system handles image, video, audio, and document indexing and search operations through dedicated Pixeltable servers.

For basic MCP protocol implementations, see [KitOps MCP Server](#5.1) and [SDV MCP Server](#5.2). For audio-specific MCP operations, see [Audio Analysis Toolkit](#5.3).

## System Architecture

The Pixeltable MCP integration implements a flow-based architecture that combines CrewAI orchestration with Pixeltable's multimodal data management capabilities through MCP servers.

```mermaid
graph TB
    subgraph "User Interface"
        UserQuery["User Query"]
    end
    
    subgraph "CrewAI Flow Orchestration"
        PMF["PixeltableManagerFlow"]
        RouterAgent["Router Agent"]
        SynthesisAgent["Synthesis Agent"]
    end
    
    subgraph "Specialist Agents"
        ImageSpec["Image Specialist"]
        VideoSpec["Video Specialist"] 
        AudioSpec["Audio Specialist"]
        DocSpec["Document Specialist"]
    end
    
    subgraph "MCP Server Layer"
        ImageMCP["Image MCP Server\nPort 8080"]
        VideoMCP["Video MCP Server\nPort 8081"]
        AudioMCP["Audio MCP Server\nPort 8082"]
        DocMCP["Document MCP Server\nPort 8083"]
    end
    
    subgraph "Pixeltable Backend"
        ImageIndex["Image Indexes"]
        VideoIndex["Video Indexes"]
        AudioIndex["Audio Indexes"]
        DocIndex["Document Indexes"]
    end
    
    UserQuery --> PMF
    PMF --> RouterAgent
    RouterAgent --> ImageSpec
    RouterAgent --> VideoSpec
    RouterAgent --> AudioSpec
    RouterAgent --> DocSpec
    
    ImageSpec --> ImageMCP
    VideoSpec --> VideoMCP
    AudioSpec --> AudioMCP
    DocSpec --> DocMCP
    
    ImageMCP --> ImageIndex
    VideoMCP --> VideoIndex
    AudioMCP --> AudioIndex
    DocMCP --> DocIndex
    
    ImageSpec --> SynthesisAgent
    VideoSpec --> SynthesisAgent
    AudioSpec --> SynthesisAgent
    DocSpec --> SynthesisAgent
```

Sources: [pixeltable-mcp/crewai_mcp.ipynb:105-123]()

## Flow State Management

The system uses Pydantic models for type-safe state handling throughout the workflow execution.

| Component | Purpose | Key Attributes |
|-----------|---------|----------------|
| `PixeltableFlowState` | Main flow state container | `query`, `result` |
| `Specialist` | Router output model | `name` |
| `PixeltableManagerFlow` | Main orchestration flow | Inherits from `Flow[PixeltableFlowState]` |

```mermaid
stateDiagram-v2
    [*] --> start_flow
    start_flow --> route_query
    route_query --> image_specialist
    route_query --> video_specialist
    route_query --> audio_specialist
    route_query --> document_specialist
    route_query --> default_specialist
    
    image_specialist --> synthesize_result
    video_specialist --> synthesize_result
    audio_specialist --> synthesize_result
    document_specialist --> synthesize_result
    default_specialist --> synthesize_result
    
    synthesize_result --> [*]
```

Sources: [pixeltable-mcp/crewai_mcp.ipynb:184-192]()

## MCP Server Configuration

The system connects to four specialized Pixeltable MCP servers, each handling a specific media type through Server-Sent Events (SSE) transport.

```mermaid
graph LR
    subgraph "MCP Server Endpoints"
        ImageSSE["http://localhost:8080/sse\nImage Operations"]
        VideoSSE["http://localhost:8081/sse\nVideo Operations"]
        AudioSSE["http://localhost:8082/sse\nAudio Operations"]
        DocSSE["http://localhost:8083/sse\nDocument Operations"]
    end
    
    subgraph "Available Tools"
        SetupTools["setup_*_index"]
        InsertTools["insert_*"]
        QueryTools["query_*"]
        ListTools["list_*_tables"]
    end
    
    ImageSSE --> SetupTools
    VideoSSE --> SetupTools
    AudioSSE --> SetupTools
    DocSSE --> SetupTools
    
    ImageSSE --> InsertTools
    VideoSSE --> InsertTools
    AudioSSE --> InsertTools
    DocSSE --> InsertTools
    
    ImageSSE --> QueryTools
    VideoSSE --> QueryTools
    AudioSSE --> QueryTools
    DocSSE --> QueryTools
    
    ImageSSE --> ListTools
    VideoSSE --> ListTools
    AudioSSE --> ListTools
    DocSSE --> ListTools
```

Sources: [pixeltable-mcp/crewai_mcp.ipynb:105-123](), [pixeltable-mcp/crewai_mcp.ipynb:147-149]()

## Intelligent Query Routing

The `route_query` method uses a specialized router agent to classify incoming queries and determine the appropriate specialist for handling each request.

### Router Agent Configuration

| Component | Value | Purpose |
|-----------|-------|---------|
| Role | "Task Router" | Query classification |
| LLM | `router_llm` (Ollama/Gemma3) | Lightweight routing decisions |
| Output Format | `Specialist` JSON model | Type-safe routing |

Available specialist routes:
- `image_specialist`
- `video_specialist`
- `audio_specialist`
- `document_specialist`
- `default_specialist`

Sources: [pixeltable-mcp/crewai_mcp.ipynb:204-237]()

## Specialist Agent Implementation

Each specialist agent handles domain-specific operations with dedicated MCP tools and optimized prompts for their media type.

### Image Specialist

The Image Specialist manages visual data through semantic embedding and vector search operations.

**Available Tools:**
- `setup_image_index` - Create image indexes
- `insert_image` - Add images to indexes
- `query_image` - Semantic image search
- `list_image_tables` - List existing indexes

**Agent Configuration:**
- Role: "Image Specialist"
- LLM: `agent_llm` (OpenAI/o3-mini)
- Backstory: Visual data management expert with semantic image embedding capabilities

Sources: [pixeltable-mcp/crewai_mcp.ipynb:239-295]()

### Video Specialist

The Video Specialist processes video content through transcription and content-based search.

**Available Tools:**
- `setup_video_index` - Create video indexes
- `insert_video` - Add videos to indexes
- `query_video` - Transcription-based search
- `list_video_tables` - List existing indexes

**Agent Configuration:**
- Role: "Video Specialist"
- LLM: `agent_llm` (OpenAI/o3-mini)
- Backstory: Expert in visual and spoken information processing with transcription capabilities

Sources: [pixeltable-mcp/crewai_mcp.ipynb:297-353]()

### Audio Specialist

The Audio Specialist handles audio content through advanced speech-to-text processing.

**Available Tools:**
- `setup_audio_index` - Create audio indexes
- `insert_audio` - Add audio files to indexes
- `query_audio` - Speech-to-text search
- `list_audio_tables` - List existing indexes

**Agent Configuration:**
- Role: "Audio Specialist"
- LLM: `agent_llm` (OpenAI/o3-mini)
- Backstory: Whisper transcription specialist for spoken content analysis

Sources: [pixeltable-mcp/crewai_mcp.ipynb:355-411]()

### Document Specialist

The Document Specialist manages textual content through parsing and semantic search.

**Available Tools:**
- `setup_document_index` - Create document indexes
- `insert_document` - Add documents to indexes
- `query_document` - Text-based semantic search
- `list_document_tables` - List existing indexes

**Agent Configuration:**
- Role: "Document Specialist"
- LLM: `agent_llm` (OpenAI/o3-mini)
- Backstory: Expert in document parsing and information retrieval with chunking capabilities

Sources: [pixeltable-mcp/crewai_mcp.ipynb:413-469]()

## LLM Configuration Strategy

The system employs a multi-tier LLM approach optimized for different workflow stages:

| LLM Type | Model | Purpose | Usage |
|----------|-------|---------|-------|
| `router_llm` | Ollama/Gemma3 | Query classification | Lightweight routing decisions |
| `agent_llm` | OpenAI/o3-mini | Task execution | Specialist agent operations |
| `response_llm` | OpenAI/GPT-4 | Response synthesis | Final user-facing responses |

Sources: [pixeltable-mcp/crewai_mcp.ipynb:80-83]()

## Response Synthesis

The `synthesize_result` method processes specialist outputs through a dedicated synthesis agent to create user-friendly final responses.

```mermaid
graph LR
    SpecialistOutput["Specialist Agent Output"]
    SynthesisAgent["Synthesis Agent"]
    FinalResponse["Polished User Response"]
    
    SpecialistOutput --> SynthesisAgent
    SynthesisAgent --> FinalResponse
    
    subgraph "Synthesis Configuration"
        Role["Role: Synthesis Specialist"]
        Goal["Goal: Clear, concise communication"]
        LLM["LLM: response_llm (GPT-4)"]
    end
    
    SynthesisAgent -.-> Role
    SynthesisAgent -.-> Goal
    SynthesisAgent -.-> LLM
```

Sources: [pixeltable-mcp/crewai_mcp.ipynb:491-508]()

## Usage Example: Video Processing Workflow

The notebook demonstrates a complete video processing workflow that showcases the system's intelligent routing and execution capabilities.

### Example Query Processing

1. **User Input**: "Insert this video with URL as, 'https://github.com/user-attachments/assets/edf6c7f1-8888-4a01-ab7a-f608302fcd03' to video index 'baby_videos'."

2. **Router Classification**: Router agent identifies this as a `video_specialist` task

3. **Video Specialist Execution**:
   - Lists existing video indexes using `list_video_tables`
   - Creates new index using `setup_video_index` (table_name: "baby_videos")
   - Inserts video using `insert_video` with the provided URL

4. **Synthesis Output**: Provides user-friendly confirmation of successful video indexing

Sources: [pixeltable-mcp/crewai_mcp.ipynb:620-628]()

### Flow Execution Monitoring

The system provides comprehensive execution tracking through CrewAI's built-in logging and progress monitoring, showing:
- Flow initialization and state management
- Agent task delegation and tool execution
- MCP server communication and responses
- Final result synthesis and user delivery

Sources: [pixeltable-mcp/crewai_mcp.ipynb:620-2010]()

---

# Page: Multimodal Applications

# Multimodal Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma3-ocr/README.md](gemma3-ocr/README.md)
- [gemma3-ocr/app.py](gemma3-ocr/app.py)
- [gemma3-ocr/assets/gemma3.png](gemma3-ocr/assets/gemma3.png)
- [llama-ocr/app.py](llama-ocr/app.py)
- [local-chatgpt/README.md](local-chatgpt/README.md)
- [local-chatgpt/app.py](local-chatgpt/app.py)
- [local-chatgpt/video-demo.mp4](local-chatgpt/video-demo.mp4)

</details>



This section covers applications that handle multiple media types including vision, audio, and text processing. These systems combine different input modalities (images, text, voice) with AI models to create comprehensive interactive experiences.

For RAG-based voice applications, see [Voice-Enabled and Document RAG](#2.5). For MCP-based audio processing tools, see [Audio Analysis Toolkit](#5.3).

## Architecture Overview

Multimodal applications in this repository follow a common pattern of combining web-based interfaces with local AI models through the Ollama service. These applications primarily focus on vision-language tasks, enabling users to upload images and receive structured text responses.

```mermaid
graph TB
    subgraph "User Interface Layer"
        streamlit["Streamlit Apps"]
        chainlit["Chainlit Apps"]
    end
    
    subgraph "Model Service Layer"
        ollama["Ollama Service"]
    end
    
    subgraph "Vision Models"
        llama_vision["llama3.2-vision"]
        gemma_vision["gemma3:12b"]
    end
    
    subgraph "Input Processing"
        pil["PIL Image Processing"]
        file_upload["File Upload Handler"]
    end
    
    subgraph "Applications"
        llama_ocr["llama-ocr/app.py"]
        gemma_ocr["gemma3-ocr/app.py"]
        local_chat["local-chatgpt/app.py"]
    end
    
    streamlit --> llama_ocr
    streamlit --> gemma_ocr
    chainlit --> local_chat
    
    llama_ocr --> pil
    gemma_ocr --> pil
    local_chat --> pil
    
    llama_ocr --> ollama
    gemma_ocr --> ollama
    local_chat --> ollama
    
    ollama --> llama_vision
    ollama --> gemma_vision
    
    file_upload --> pil
```

Sources: [llama-ocr/app.py:1-67](), [gemma3-ocr/app.py:1-67](), [local-chatgpt/app.py:1-64]()

## Common Components and Patterns

### Model Integration Pattern

All multimodal applications use a consistent pattern for integrating with vision models through Ollama:

```mermaid
graph LR
    subgraph "ollama.chat() Integration"
        chat_call["ollama.chat()"]
        model_param["model parameter"]
        messages_param["messages parameter"]
        images_param["images in message"]
    end
    
    subgraph "Message Structure"
        role["role: 'user'"]
        content["content: prompt text"]
        images["images: [file.getvalue()]"]
    end
    
    subgraph "Response Processing"
        response["response object"]
        message_content["response.message.content"]
        session_state["st.session_state storage"]
    end
    
    chat_call --> model_param
    chat_call --> messages_param
    messages_param --> role
    messages_param --> content
    messages_param --> images
    
    chat_call --> response
    response --> message_content
    message_content --> session_state
```

Sources: [llama-ocr/app.py:41-52](), [gemma3-ocr/app.py:44-55](), [local-chatgpt/app.py:38-44]()

### UI Framework Comparison

| Framework | Applications | Key Features | State Management |
|-----------|-------------|--------------|------------------|
| **Streamlit** | `llama-ocr`, `gemma3-ocr` | File uploader, session state, sidebar layout | `st.session_state` |
| **Chainlit** | `local-chatgpt` | Message streaming, chat interface, element handling | `cl.user_session` |

## OCR Applications

### Llama OCR Implementation

The Llama OCR application uses the `llama3.2-vision` model for text extraction from images:

```mermaid
graph TD
    subgraph "llama-ocr/app.py Flow"
        page_config["st.set_page_config()"]
        sidebar["st.sidebar"]
        file_uploader["st.file_uploader()"]
        image_display["st.image()"]
        extract_button["st.button('Extract Text')"]
        
        subgraph "Processing"
            pil_open["Image.open()"]
            ollama_call["ollama.chat(model='llama3.2-vision')"]
            session_store["st.session_state['ocr_result']"]
        end
        
        subgraph "Output"
            markdown_display["st.markdown()"]
        end
    end
    
    page_config --> sidebar
    sidebar --> file_uploader
    file_uploader --> image_display
    image_display --> extract_button
    extract_button --> pil_open
    pil_open --> ollama_call
    ollama_call --> session_store
    session_store --> markdown_display
```

Sources: [llama-ocr/app.py:7-12](), [llama-ocr/app.py:28-57]()

### Gemma OCR Implementation

The Gemma OCR application provides similar functionality using the `gemma3:12b` model:

Key differences from Llama OCR:
- Uses `gemma3:12b` model instead of `llama3.2-vision` [gemma3-ocr/app.py:45]()
- Includes custom branding with base64-encoded logo [gemma3-ocr/app.py:16-18]()
- Identical UI structure and processing flow

```mermaid
graph LR
    subgraph "Model Configuration"
        llama_model["'llama3.2-vision'"]
        gemma_model["'gemma3:12b'"]
    end
    
    subgraph "Shared Components"
        streamlit_ui["Streamlit UI"]
        pil_processing["PIL Image Processing"]
        ollama_service["Ollama Service"]
        markdown_output["Markdown Output"]
    end
    
    subgraph "Applications"
        llama_app["llama-ocr/app.py"]
        gemma_app["gemma3-ocr/app.py"]
    end
    
    llama_app --> llama_model
    gemma_app --> gemma_model
    
    llama_model --> ollama_service
    gemma_model --> ollama_service
    
    llama_app --> streamlit_ui
    gemma_app --> streamlit_ui
    
    streamlit_ui --> pil_processing
    pil_processing --> ollama_service
    ollama_service --> markdown_output
```

Sources: [llama-ocr/app.py:42](), [gemma3-ocr/app.py:45]()

## Local Chat Implementations

### Local ChatGPT with Vision

The local ChatGPT implementation provides a conversational interface with vision capabilities using Chainlit:

```mermaid
graph TD
    subgraph "local-chatgpt/app.py Architecture"
        start_chat["@cl.on_chat_start"]
        message_handler["@cl.on_message"]
        tool_step["@cl.step(type='tool')"]
        
        subgraph "Session Management"
            user_session["cl.user_session.set()"]
            interaction_history["interaction list"]
        end
        
        subgraph "Message Processing"
            message_obj["cl.Message"]
            elements_filter["image elements filter"]
            ollama_integration["ollama.chat(model='llama3.2-vision')"]
        end
        
        subgraph "Streaming Response"
            stream_token["msg.stream_token()"]
            send_message["msg.send()"]
        end
    end
    
    start_chat --> user_session
    user_session --> interaction_history
    
    message_handler --> message_obj
    message_obj --> elements_filter
    elements_filter --> tool_step
    
    tool_step --> ollama_integration
    ollama_integration --> stream_token
    stream_token --> send_message
```

Sources: [local-chatgpt/app.py:4-14](), [local-chatgpt/app.py:25-44](), [local-chatgpt/app.py:47-63]()

### Key Implementation Details

#### Conversation State Management
The application maintains conversation history in `cl.user_session`:
- Initial system message: `"You are a helpful assistant."` [local-chatgpt/app.py:11]()
- Conversation history stored as message list [local-chatgpt/app.py:8-13]()

#### Image Handling
- Filters uploaded files for image types: `"image" in file.mime` [local-chatgpt/app.py:50]()
- Passes image paths to the `tool()` function [local-chatgpt/app.py:53]()
- Integrates images into message structure [local-chatgpt/app.py:30-36]()

#### Response Streaming
- Character-by-character streaming for real-time display [local-chatgpt/app.py:60-61]()
- Immediate message updates through `msg.stream_token()` [local-chatgpt/app.py:21-22]()

Sources: [local-chatgpt/app.py:4-64]()

## Integration Patterns

### Error Handling Strategy

All applications implement consistent error handling for model interactions:

```python
try:
    response = ollama.chat(...)
    st.session_state['ocr_result'] = response.message.content
except Exception as e:
    st.error(f"Error processing image: {str(e)}")
```

Sources: [llama-ocr/app.py:40-54](), [gemma3-ocr/app.py:43-57]()

### Session State Management

| Application | State Key | Purpose |
|-------------|-----------|---------|
| `llama-ocr` | `'ocr_result'` | Stores extracted text content |
| `gemma3-ocr` | `'ocr_result'` | Stores extracted text content |
| `local-chatgpt` | `'interaction'` | Maintains conversation history |

### Model Configuration

```mermaid
graph LR
    subgraph "Model Selection"
        llama_vision["llama3.2-vision"]
        gemma_vision["gemma3:12b"]
    end
    
    subgraph "Capabilities"
        ocr_task["OCR Text Extraction"]
        chat_task["Conversational AI"]
        vision_task["Image Understanding"]
    end
    
    subgraph "Use Cases"
        document_processing["Document Processing"]
        interactive_chat["Interactive Chat"]
        content_analysis["Content Analysis"]
    end
    
    llama_vision --> ocr_task
    llama_vision --> chat_task
    gemma_vision --> ocr_task
    
    ocr_task --> document_processing
    chat_task --> interactive_chat
    vision_task --> content_analysis
```

Sources: [llama-ocr/app.py:42](), [gemma3-ocr/app.py:45](), [local-chatgpt/app.py:38]()

---

# Page: OCR Applications

# OCR Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma3-ocr/README.md](gemma3-ocr/README.md)
- [gemma3-ocr/app.py](gemma3-ocr/app.py)
- [gemma3-ocr/assets/gemma3.png](gemma3-ocr/assets/gemma3.png)
- [llama-ocr/app.py](llama-ocr/app.py)

</details>



## Purpose and Scope

The OCR Applications in this repository demonstrate two distinct approaches to Optical Character Recognition using state-of-the-art vision models. This page covers both the Llama 3.2 Vision OCR and Gemma-3 OCR implementations, providing comprehensive documentation of their architectures, implementation details, and usage patterns. Both systems are designed to extract structured text from images and present results in well-formatted Markdown, but they utilize different underlying models and have slight variations in their user interface implementations.

Sources: [llama-ocr/app.py:7-15](), [gemma3-ocr/app.py:7-13](), [gemma3-ocr/README.md:1-3]()

## System Architecture

### Dual OCR Implementation Overview

Both OCR applications share a common architecture pattern but utilize different vision models. The following diagram shows the unified architecture:

**Unified OCR Architecture**
```mermaid
flowchart TD
    subgraph LlamaOCR["Llama OCR Application"]
        LlamaUI["st.set_page_config()"]
        LlamaUpload["st.file_uploader()"]
        LlamaProcess["ollama.chat(model='llama3.2-vision')"]
        LlamaResults["st.session_state['ocr_result']"]
    end
    
    subgraph GemmaOCR["Gemma-3 OCR Application"]
        GemmaUI["st.set_page_config()"]
        GemmaUpload["st.file_uploader()"]
        GemmaProcess["ollama.chat(model='gemma3:12b')"]
        GemmaResults["st.session_state['ocr_result']"]
    end
    
    subgraph SharedComponents["Shared Components"]
        PIL["PIL.Image.open()"]
        Ollama["ollama library"]
        Streamlit["streamlit framework"]
    end
    
    LlamaUpload --> PIL
    GemmaUpload --> PIL
    PIL --> Ollama
    Ollama --> LlamaProcess
    Ollama --> GemmaProcess
    LlamaProcess --> LlamaResults
    GemmaProcess --> GemmaResults
```

**Core Components**:
- **`streamlit`**: Web interface framework for both applications
- **`ollama`**: Model serving interface supporting both `llama3.2-vision` and `gemma3:12b`
- **`PIL`**: Image processing library for handling uploaded files
- **Model-specific handlers**: Each application uses different model endpoints

Sources: [llama-ocr/app.py:1-4](), [gemma3-ocr/app.py:1-5](), [gemma3-ocr/README.md:7-13]()

### Data Flow and Process 

**OCR Processing Flow**
```mermaid
sequenceDiagram
    participant User
    participant StreamlitUI as "st.file_uploader()"
    participant PILProcessor as "PIL.Image.open()"
    participant OllamaClient as "ollama.chat()"
    participant LlamaModel as "llama3.2-vision"
    participant GemmaModel as "gemma3:12b"
    
    User->>StreamlitUI: Upload image file
    StreamlitUI->>PILProcessor: uploaded_file.getvalue()
    
    alt Llama OCR Path
        PILProcessor->>OllamaClient: Send to llama3.2-vision
        OllamaClient->>LlamaModel: Process with OCR prompt
        LlamaModel->>OllamaClient: Return structured text
    else Gemma OCR Path  
        PILProcessor->>OllamaClient: Send to gemma3:12b
        OllamaClient->>GemmaModel: Process with OCR prompt
        GemmaModel->>OllamaClient: Return structured text
    end
    
    OllamaClient->>StreamlitUI: response.message.content
    StreamlitUI->>User: st.markdown() display
```

Both applications follow identical processing patterns:
1. `st.file_uploader()` handles image upload
2. `PIL.Image.open()` processes the uploaded file
3. `ollama.chat()` sends image data with OCR prompt to the respective model
4. Results are stored in `st.session_state['ocr_result']` and displayed via `st.markdown()`

Sources: [llama-ocr/app.py:31-57](), [gemma3-ocr/app.py:31-57]()

## Setup and Installation

### Prerequisites

Both OCR applications require:

1. Python 3.11 or later installed
2. Ollama installed with appropriate models

### Model-Specific Setup

| Application | Model | Setup Command |
|-------------|-------|---------------|
| Llama OCR | `llama3.2-vision` | `ollama run llama3.2-vision` |
| Gemma-3 OCR | `gemma3:12b` | `ollama run gemma3:12b` |

### Installation Steps

1. **Setup Ollama**:
   ```bash
   # Setup Ollama on Linux
   curl -fsSL https://ollama.com/install.sh | sh
   
   # Pull models (choose based on which application you want to use)
   ollama run llama3.2-vision    # For Llama OCR
   ollama run gemma3:12b         # For Gemma-3 OCR
   ```

2. **Install Python Dependencies**:
   ```bash
   pip install streamlit ollama pillow
   ```

3. **Run Applications**:
   ```bash
   # Llama OCR
   cd llama-ocr && streamlit run app.py
   
   # Gemma-3 OCR  
   cd gemma3-ocr && streamlit run app.py
   ```

Sources: [gemma3-ocr/README.md:5-19](), [llama-ocr/app.py:42](), [gemma3-ocr/app.py:45]()

## Implementation Details

### UI Component Comparison

Both applications implement similar Streamlit interfaces with key differences:

**Interface Component Mapping**
```mermaid
graph TD
    subgraph LlamaUI["Llama OCR Interface"]
        LHeader["st.title('🦙 Llama OCR')"]
        LSidebar["st.sidebar.header('Upload Image')"]
        LButton["st.button('Extract Text 🔍')"]
        LClear["st.button('Clear 🗑️')"]
        LResults["st.markdown(st.session_state['ocr_result'])"]
    end
    
    subgraph GemmaUI["Gemma-3 OCR Interface"]
        GHeader["Custom logo + title with base64"]
        GSidebar["st.sidebar.header('Upload Image')"]
        GButton["st.button('Extract Text 🔍')"]
        GClear["st.button('Clear 🗑️')"]
        GResults["st.markdown(st.session_state['ocr_result'])"]
    end
    
    subgraph SharedComponents["Shared Streamlit Components"]
        FileUploader["st.file_uploader()"]
        SessionState["st.session_state"]
        ImageDisplay["st.image()"]
        Spinner["st.spinner()"]
    end
    
    LSidebar --> FileUploader
    GSidebar --> FileUploader
    LResults --> SessionState
    GResults --> SessionState
```

### Key UI Differences

| Feature | Llama OCR | Gemma-3 OCR |
|---------|-----------|-------------|
| Page Icon | 🦙 | 🔎 |
| Title Implementation | `st.title()` | Custom HTML with embedded logo |
| Logo Display | None | Base64 encoded PNG |
| Footer Message | "Llama Vision Model2" | "Gemma-3 Vision Model" |

Sources: [llama-ocr/app.py:7-15](), [llama-ocr/app.py:62-64](), [gemma3-ocr/app.py:7-18](), [gemma3-ocr/app.py:65-67]()

### Text Extraction Implementation

Both applications implement identical text extraction logic with different model endpoints:

**Common Extraction Pattern**
```mermaid
flowchart TD
    UploadFile["uploaded_file = st.file_uploader()"]
    OpenImage["image = Image.open(uploaded_file)"]
    ExtractButton["st.button('Extract Text 🔍')"]
    ProcessImage["ollama.chat() with image data"]
    StoreResult["st.session_state['ocr_result'] = response.message.content"]
    DisplayResult["st.markdown(st.session_state['ocr_result'])"]
    
    UploadFile --> OpenImage
    OpenImage --> ExtractButton
    ExtractButton --> ProcessImage
    ProcessImage --> StoreResult
    StoreResult --> DisplayResult
```

### Model-Specific Implementation

Both applications use identical prompts but different model configurations:

| Application | Model Call | Line Reference |
|-------------|------------|----------------|
| Llama OCR | `ollama.chat(model='llama3.2-vision')` | [llama-ocr/app.py:41-50]() |
| Gemma-3 OCR | `ollama.chat(model='gemma3:12b')` | [gemma3-ocr/app.py:44-53]() |

The extraction prompt is identical in both implementations, instructing the model to analyze text and present it in structured Markdown format.

Sources: [llama-ocr/app.py:38-57](), [gemma3-ocr/app.py:41-57]()

### Session State Management

Both applications implement identical session state patterns for result persistence:

**State Management Flow**
```mermaid
stateDiagram-v2
    [*] --> NoResult: Application starts
    NoResult --> HasResult: st.session_state['ocr_result'] = response
    HasResult --> NoResult: st.button('Clear 🗑️') clicked
    HasResult --> HasResult: User interacts with UI
    
    state NoResult {
        [*] --> ShowInfo: st.info("Upload an image...")
    }
    
    state HasResult {
        [*] --> ShowMarkdown: st.markdown(st.session_state['ocr_result'])
    }
```

### Common Session State Operations

| Operation | Implementation | Location |
|-----------|----------------|----------|
| Store Result | `st.session_state['ocr_result'] = response.message.content` | [llama-ocr/app.py:52](), [gemma3-ocr/app.py:55]() |
| Clear Result | `del st.session_state['ocr_result']` | [llama-ocr/app.py:22](), [gemma3-ocr/app.py:25]() |
| Check Existence | `if 'ocr_result' in st.session_state:` | [llama-ocr/app.py:57](), [gemma3-ocr/app.py:60]() |

Sources: [llama-ocr/app.py:20-23](), [llama-ocr/app.py:57-60](), [gemma3-ocr/app.py:23-26](), [gemma3-ocr/app.py:60-63]()

## Code Implementation

### Ollama Integration Patterns

Both applications implement the same `ollama.chat()` pattern with different model parameters:

**Llama OCR Model Call**
```python
# From llama-ocr/app.py:41-50
response = ollama.chat(
    model='llama3.2-vision',
    messages=[{
        'role': 'user',
        'content': """Analyze the text in the provided image...""",
        'images': [uploaded_file.getvalue()]
    }]
)
```

**Gemma-3 OCR Model Call**  
```python
# From gemma3-ocr/app.py:44-53
response = ollama.chat(
    model='gemma3:12b',
    messages=[{
        'role': 'user', 
        'content': """Analyze the text in the provided image...""",
        'images': [uploaded_file.getvalue()]
    }]
)
```

### Configuration Differences

| Component | Llama OCR | Gemma-3 OCR |
|-----------|-----------|-------------|
| `page_title` | "Llama OCR" | "Gemma-3 OCR" |
| `page_icon` | "🦙" | "🔎" |
| Model | `llama3.2-vision` | `gemma3:12b` |
| Logo Integration | None | `base64.b64encode()` with assets |

### Shared Implementation Patterns

Both applications use identical patterns for:
- File upload: `st.file_uploader("Choose an image...", type=['png', 'jpg', 'jpeg'])`
- Image display: `st.image(image, caption="Uploaded Image")`  
- Error handling: `try/except` blocks around `ollama.chat()`
- Result display: `st.markdown(st.session_state['ocr_result'])`

Sources: [llama-ocr/app.py:7-12](), [llama-ocr/app.py:41-50](), [gemma3-ocr/app.py:7-13](), [gemma3-ocr/app.py:44-53]()

## Usage Guide

### Application Selection

Choose the appropriate OCR application based on your needs:

| Use Case | Recommended Application | Reason |
|----------|------------------------|---------|
| General text extraction | Llama OCR | Latest vision capabilities |
| Specialized document processing | Gemma-3 OCR | Larger model parameter count |
| Resource-constrained environments | Llama OCR | More efficient processing |

### Basic Usage Workflow

1. **Start Application**:
   ```bash
   # For Llama OCR
   cd llama-ocr && streamlit run app.py
   
   # For Gemma-3 OCR
   cd gemma3-ocr && streamlit run app.py
   ```

2. **Process Images**:
   - Upload image via `st.file_uploader()` in sidebar
   - Click "Extract Text 🔍" button
   - View results in main content area  
   - Use "Clear 🗑️" to reset `st.session_state`

### Performance Considerations

- Both applications process images locally via Ollama
- Llama 3.2 Vision typically provides faster inference
- Gemma-3 12B model may provide more detailed extraction for complex documents
- Image quality directly impacts extraction accuracy for both models

## Limitations and Future Enhancements

### Current Limitations

- The system requires a local installation of Ollama and the Gemma-3 model
- Processing speed depends on local hardware capabilities
- The model's text extraction capabilities are limited by the quality of the input image
- Currently only supports a single image at a time

### Potential Enhancements

- Adding batch processing capability for multiple images
- Implementing pre-processing options to improve image quality before extraction
- Adding options to customize the extraction prompt based on specific use cases
- Supporting additional model options beyond Gemma-3

## Conclusion

The Gemma-3 OCR system provides a user-friendly interface for extracting text from images using the powerful Gemma-3 vision model. The system demonstrates the practical application of multimodal AI capabilities in a local environment, making it accessible for users who need to extract and structure text from images without relying on cloud services.

---

# Page: Local Chat Implementations

# Local Chat Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [local-chatgpt/README.md](local-chatgpt/README.md)
- [local-chatgpt/app.py](local-chatgpt/app.py)
- [local-chatgpt/video-demo.mp4](local-chatgpt/video-demo.mp4)

</details>



## Purpose and Scope

This document covers local ChatGPT-style applications that provide conversational AI interfaces running entirely on local infrastructure. The primary implementation uses Llama 3.2 Vision model served through Ollama with a Chainlit web interface, supporting both text and image inputs with streaming responses. For memory-enhanced conversational systems, see [Memory-Enhanced Conversational AI](#6.3). For OCR-specific applications, see [OCR Applications](#6.1).

## Architecture Overview

The local chat implementation follows a three-tier architecture with a web-based frontend, Python application layer, and local model serving backend.

### System Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        CL_UI["Chainlit Web Interface"]
        CL_MSG["cl.Message"]
        CL_STREAM["Token Streaming"]
    end
    
    subgraph "Application Layer"
        APP_PY["app.py"]
        START_CHAT["start_chat()"]
        MAIN_HANDLER["main()"]
        TOOL_FUNC["tool()"]
        SESSION_MGR["cl.user_session"]
    end
    
    subgraph "Model Layer"
        OLLAMA_CLIENT["ollama.chat()"]
        LLAMA_MODEL["llama3.2-vision"]
    end
    
    subgraph "Data Flow"
        USER_INPUT["User Message"]
        IMAGE_INPUT["Image Files"]
        INTERACTION_HIST["Interaction History"]
        MODEL_RESPONSE["Model Response"]
    end
    
    CL_UI --> MAIN_HANDLER
    CL_MSG --> MAIN_HANDLER
    USER_INPUT --> MAIN_HANDLER
    IMAGE_INPUT --> MAIN_HANDLER
    
    MAIN_HANDLER --> TOOL_FUNC
    TOOL_FUNC --> SESSION_MGR
    TOOL_FUNC --> OLLAMA_CLIENT
    
    SESSION_MGR --> INTERACTION_HIST
    OLLAMA_CLIENT --> LLAMA_MODEL
    
    LLAMA_MODEL --> MODEL_RESPONSE
    MODEL_RESPONSE --> CL_STREAM
    CL_STREAM --> CL_UI
    
    START_CHAT --> SESSION_MGR
```

Sources: [local-chatgpt/app.py:1-64](), [local-chatgpt/README.md:1-48]()

## Core Components

### Chainlit Integration

The application uses Chainlit as the primary UI framework, providing chat interface capabilities with streaming response support. The main entry points are decorated with Chainlit event handlers.

| Component | Function | Purpose |
|-----------|----------|---------|
| `@cl.on_chat_start` | `start_chat()` | Initialize conversation session |
| `@cl.on_message` | `main()` | Handle incoming user messages |
| `@cl.step(type="tool")` | `tool()` | Process messages with model |

### Session Management

```mermaid
graph LR
    subgraph "Session Lifecycle"
        INIT["start_chat()"]
        SET_SESSION["cl.user_session.set()"]
        GET_SESSION["cl.user_session.get()"]
        UPDATE_HIST["interaction.append()"]
    end
    
    subgraph "Session Data Structure"
        INTERACTION["interaction"]
        SYSTEM_MSG["system message"]
        USER_MSG["user messages"]
        ASSISTANT_MSG["assistant responses"]
    end
    
    INIT --> SET_SESSION
    SET_SESSION --> INTERACTION
    INTERACTION --> SYSTEM_MSG
    
    GET_SESSION --> INTERACTION
    UPDATE_HIST --> USER_MSG
    UPDATE_HIST --> ASSISTANT_MSG
```

The session management uses `cl.user_session` to maintain conversation history in the `interaction` list, starting with a system message and appending user/assistant exchanges.

Sources: [local-chatgpt/app.py:4-14](), [local-chatgpt/app.py:28-42]()

## Message Processing Flow

### Message Handler Pipeline

```mermaid
graph TD
    subgraph "Message Processing"
        MSG_IN["cl.Message input"]
        EXTRACT_IMAGES["Extract image elements"]
        CHECK_IMAGES["Check if images exist"]
        CALL_TOOL_IMG["tool(message.content, image_paths)"]
        CALL_TOOL_TEXT["tool(message.content)"]
        STREAM_RESPONSE["Stream response tokens"]
    end
    
    subgraph "Tool Function Logic"
        GET_INTERACTION["cl.user_session.get('interaction')"]
        APPEND_USER["interaction.append(user_message)"]
        OLLAMA_CHAT["ollama.chat(model='llama3.2-vision')"]
        APPEND_ASSISTANT["interaction.append(assistant_response)"]
    end
    
    MSG_IN --> EXTRACT_IMAGES
    EXTRACT_IMAGES --> CHECK_IMAGES
    CHECK_IMAGES -->|"images found"| CALL_TOOL_IMG
    CHECK_IMAGES -->|"no images"| CALL_TOOL_TEXT
    
    CALL_TOOL_IMG --> GET_INTERACTION
    CALL_TOOL_TEXT --> GET_INTERACTION
    GET_INTERACTION --> APPEND_USER
    APPEND_USER --> OLLAMA_CHAT
    OLLAMA_CHAT --> APPEND_ASSISTANT
    APPEND_ASSISTANT --> STREAM_RESPONSE
```

Sources: [local-chatgpt/app.py:47-63](), [local-chatgpt/app.py:25-44]()

### Image Processing Capabilities

The system supports multimodal input through image processing integrated with the vision model:

```mermaid
graph TB
    subgraph "Image Input Processing"
        MSG_ELEMENTS["message.elements"]
        FILTER_IMAGES["Filter by mime type 'image'"]
        EXTRACT_PATHS["Extract file paths"]
        ADD_TO_INTERACTION["Add to interaction with 'images' key"]
    end
    
    subgraph "Model Integration"
        OLLAMA_VISION["ollama.chat(model='llama3.2-vision')"]
        VISION_PROCESSING["Process text + image inputs"]
        RESPONSE_GEN["Generate contextual response"]
    end
    
    MSG_ELEMENTS --> FILTER_IMAGES
    FILTER_IMAGES --> EXTRACT_PATHS
    EXTRACT_PATHS --> ADD_TO_INTERACTION
    ADD_TO_INTERACTION --> OLLAMA_VISION
    OLLAMA_VISION --> VISION_PROCESSING
    VISION_PROCESSING --> RESPONSE_GEN
```

The image processing logic filters message elements by MIME type and extracts file paths for inclusion in the model request.

Sources: [local-chatgpt/app.py:50-53](), [local-chatgpt/app.py:30-33]()

## Installation and Dependencies

### Required Components

| Component | Purpose | Installation |
|-----------|---------|--------------|
| Ollama | Local model serving | `curl -fsSL https://ollama.com/install.sh \| sh` |
| Llama 3.2 Vision | Vision-capable model | `ollama pull llama3.2-vision` |
| Python packages | Application dependencies | `pip install pydantic==2.10.1 chainlit ollama` |

### Runtime Configuration

The application requires Python 3.11+ and starts with the command `chainlit run app.py -w`, which launches the Chainlit server with auto-reload enabled.

Sources: [local-chatgpt/README.md:8-28]()

## Response Streaming

The implementation uses token-level streaming to provide real-time response generation:

```mermaid
graph LR
    subgraph "Streaming Implementation"
        CREATE_MSG["cl.Message(content='')"]
        ITER_TOKENS["Iterate response tokens"]
        STREAM_TOKEN["msg.stream_token(token)"]
        SEND_MSG["msg.send()"]
    end
    
    subgraph "Token Sources"
        START_MSG["Start message tokens"]
        MODEL_RESP["Model response tokens"]
    end
    
    START_MSG --> ITER_TOKENS
    MODEL_RESP --> ITER_TOKENS
    CREATE_MSG --> STREAM_TOKEN
    ITER_TOKENS --> STREAM_TOKEN
    STREAM_TOKEN --> SEND_MSG
```

The streaming mechanism creates an empty `cl.Message` and progressively adds tokens using `msg.stream_token()` before sending the complete message.

Sources: [local-chatgpt/app.py:16-23](), [local-chatgpt/app.py:58-63]()

---

# Page: Memory-Enhanced Conversational AI

# Memory-Enhanced Conversational AI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [zep-memory-assistant/README.md](zep-memory-assistant/README.md)
- [zep-memory-assistant/agent.py](zep-memory-assistant/agent.py)
- [zep-memory-assistant/app.py](zep-memory-assistant/app.py)
- [zep-memory-assistant/llm_config.py](zep-memory-assistant/llm_config.py)
- [zep-memory-assistant/prompt.py](zep-memory-assistant/prompt.py)
- [zep-memory-assistant/pyproject.toml](zep-memory-assistant/pyproject.toml)
- [zep-memory-assistant/util.py](zep-memory-assistant/util.py)
- [zep-memory-assistant/uv.lock](zep-memory-assistant/uv.lock)

</details>



This document covers the Zep Memory Assistant system, a conversational AI application that integrates persistent memory capabilities using Zep Cloud with Microsoft's AutoGen framework. The system enables AI agents to retain, recall, and manage contextual memory across conversations, creating more intelligent and personalized interactions.

For multi-agent systems with memory capabilities using MCP protocol, see [Agent with MCP Memory](#4.1). For other conversational AI implementations, see [Local Chat Implementations](#6.2).

## System Purpose and Architecture

The Zep Memory Assistant combines several technologies to create a memory-enhanced conversational experience:

- **Zep Cloud**: Provides persistent memory storage with fact rating and context retrieval
- **AutoGen (AG2)**: Handles agent orchestration and conversation management  
- **Streamlit**: Delivers the interactive web interface
- **Ollama + Qwen3**: Powers the underlying language model

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI["Streamlit App<br/>(app.py)"]
        CHAT["Chat Interface"]
        CONFIG["API Configuration"]
    end
    
    subgraph "Agent Layer"
        ZEP_AGENT["ZepConversableAgent<br/>(agent.py)"]
        USER_PROXY["UserProxyAgent<br/>(autogen)"]
        SYSTEM_MSG["System Message<br/>(prompt.py)"]
    end
    
    subgraph "Memory Layer"
        ZEP_CLIENT["Zep Client<br/>(zep_cloud)"]
        MEMORY_STORE["Memory Storage"]
        FACT_RATING["Fact Rating System"]
        CONTEXT_RETRIEVAL["Context Retrieval"]
    end
    
    subgraph "Model Layer"
        OLLAMA["Ollama Server"]
        QWEN["Qwen3:4b Model"]
        LLM_CONFIG["Model Config<br/>(llm_config.py)"]
    end
    
    UI --> ZEP_AGENT
    ZEP_AGENT --> USER_PROXY
    ZEP_AGENT --> ZEP_CLIENT
    ZEP_CLIENT --> MEMORY_STORE
    ZEP_CLIENT --> FACT_RATING
    ZEP_CLIENT --> CONTEXT_RETRIEVAL
    ZEP_AGENT --> OLLAMA
    OLLAMA --> QWEN
    SYSTEM_MSG --> ZEP_AGENT
    LLM_CONFIG --> ZEP_AGENT
```

Sources: [zep-memory-assistant/app.py:105-131](), [zep-memory-assistant/agent.py:7-39](), [zep-memory-assistant/llm_config.py:1-9]()

## Core Components

### ZepConversableAgent Integration

The `ZepConversableAgent` class extends AutoGen's `ConversableAgent` to integrate persistent memory through Zep Cloud:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `ZepConversableAgent` | Memory-enhanced agent | `_zep_persist_assistant_messages`, `_zep_fetch_and_update_system_message` |
| Memory Hooks | Message persistence | `process_message_before_send` hook |
| Context Updates | Dynamic system message | Updates with relevant facts from memory |

```mermaid
graph LR
    subgraph "Agent Initialization"
        INIT["ZepConversableAgent.__init__"]
        ZEP_SESSION["zep_session_id"]
        ZEP_CLIENT_REF["zep_client"]
        MIN_RATING["min_fact_rating"]
    end
    
    subgraph "Message Flow"
        USER_MSG["User Message"]
        PERSIST_USER["_zep_persist_user_message"]
        FETCH_CONTEXT["_zep_fetch_and_update_system_message"]
        AGENT_RESPONSE["Agent Response"]
        PERSIST_ASSISTANT["_zep_persist_assistant_messages"]
    end
    
    subgraph "Memory Operations"
        ZEP_ADD["zep_client.memory.add"]
        ZEP_GET["zep_client.memory.get"]
        CONTEXT_UPDATE["System Message Update"]
    end
    
    INIT --> ZEP_SESSION
    INIT --> ZEP_CLIENT_REF
    INIT --> MIN_RATING
    
    USER_MSG --> PERSIST_USER
    PERSIST_USER --> ZEP_ADD
    PERSIST_USER --> FETCH_CONTEXT
    FETCH_CONTEXT --> ZEP_GET
    ZEP_GET --> CONTEXT_UPDATE
    CONTEXT_UPDATE --> AGENT_RESPONSE
    AGENT_RESPONSE --> PERSIST_ASSISTANT
    PERSIST_ASSISTANT --> ZEP_ADD
```

Sources: [zep-memory-assistant/agent.py:10-39](), [zep-memory-assistant/agent.py:63-86]()

### Memory Management System

The system implements sophisticated memory management with fact rating and context retrieval:

```mermaid
graph TB
    subgraph "Memory Configuration"
        FACT_INSTR["FactRatingInstruction"]
        FACT_EXAMPLES["FactRatingExamples<br/>high/medium/low"]
        MIN_RATING["min_fact_rating: 0.7"]
    end
    
    subgraph "User Management"
        USER_ID["generate_user_id<br/>(util.py)"]
        USER_EXISTS["Check Existing User"]
        CREATE_USER["zep.user.add"]
        ADD_SESSION["zep.memory.add_session"]
    end
    
    subgraph "Memory Operations"
        ADD_MESSAGE["zep.memory.add<br/>(messages)"]
        GET_MEMORY["zep.memory.get<br/>(min_rating)"]
        CONTEXT["memory.context"]
        UPDATE_SYSTEM["update_system_message"]
    end
    
    FACT_INSTR --> CREATE_USER
    FACT_EXAMPLES --> CREATE_USER
    USER_ID --> USER_EXISTS
    USER_EXISTS --> CREATE_USER
    CREATE_USER --> ADD_SESSION
    
    ADD_MESSAGE --> GET_MEMORY
    MIN_RATING --> GET_MEMORY
    GET_MEMORY --> CONTEXT
    CONTEXT --> UPDATE_SYSTEM
```

Sources: [zep-memory-assistant/app.py:48-83](), [zep-memory-assistant/agent.py:63-74](), [zep-memory-assistant/util.py:4-7]()

## Streamlit Interface Implementation

### Session Management

The Streamlit application manages user sessions and memory initialization:

| Function | Purpose | Key Operations |
|----------|---------|----------------|
| `initialize_zep_client` | API connection | Creates Zep client instance |
| `initialize_session` | User/session setup | Creates user ID, session ID, fact rating config |
| `create_agents` | Agent instantiation | Creates `ZepConversableAgent` and `UserProxyAgent` |
| `handle_conversations` | Message processing | Manages chat flow with memory persistence |

```mermaid
graph TD
    subgraph "Streamlit State Management"
        API_KEY["st.session_state.zep_api_key"]
        SESSION_ID["st.session_state.zep_session_id"]
        USER_ID["st.session_state.zep_user_id"]
        CHAT_INIT["st.session_state.chat_initialized"]
        MESSAGES["st.session_state.messages"]
    end
    
    subgraph "Initialization Flow"
        ENTER_KEY["API Key Input"]
        INIT_CLIENT["initialize_zep_client"]
        ENTER_NAME["Name Input"]
        INIT_SESSION["initialize_session"]
        CREATE_AGENTS["create_agents"]
    end
    
    subgraph "Chat Flow"
        USER_INPUT["st.chat_input"]
        HANDLE_CONV["handle_conversations"]
        DISPLAY_MSG["st.chat_message"]
        UPDATE_STATE["Update Messages"]
    end
    
    ENTER_KEY --> INIT_CLIENT
    INIT_CLIENT --> API_KEY
    ENTER_NAME --> INIT_SESSION
    INIT_SESSION --> SESSION_ID
    INIT_SESSION --> USER_ID
    INIT_SESSION --> CHAT_INIT
    CHAT_INIT --> CREATE_AGENTS
    
    USER_INPUT --> HANDLE_CONV
    HANDLE_CONV --> DISPLAY_MSG
    DISPLAY_MSG --> UPDATE_STATE
    UPDATE_STATE --> MESSAGES
```

Sources: [zep-memory-assistant/app.py:18-103](), [zep-memory-assistant/app.py:133-188]()

### Message Processing Pipeline

The conversation handling implements a sophisticated message processing pipeline:

```mermaid
graph LR
    subgraph "Input Processing"
        USER_PROMPT["User Prompt"]
        ADD_TOKEN["Add /no_think Token"]
        USER_NAME["Extract User Name"]
    end
    
    subgraph "Memory Operations"
        PERSIST_USER["agent._zep_persist_user_message"]
        FETCH_UPDATE["agent._zep_fetch_and_update_system_message"]
    end
    
    subgraph "Agent Processing"
        INITIATE_CHAT["user.initiate_chat"]
        MAX_TURNS["max_turns: 1"]
        CLEAR_HISTORY["clear_history: False"]
    end
    
    subgraph "Response Processing"
        EXTRACT_RESPONSE["user.last_message(agent)"]
        CLEAN_RESPONSE["Remove <think> tags"]
        DISPLAY_RESPONSE["st.markdown"]
        UPDATE_HISTORY["Append to messages"]
    end
    
    USER_PROMPT --> ADD_TOKEN
    ADD_TOKEN --> USER_NAME
    USER_NAME --> PERSIST_USER
    PERSIST_USER --> FETCH_UPDATE
    FETCH_UPDATE --> INITIATE_CHAT
    INITIATE_CHAT --> MAX_TURNS
    INITIATE_CHAT --> CLEAR_HISTORY
    INITIATE_CHAT --> EXTRACT_RESPONSE
    EXTRACT_RESPONSE --> CLEAN_RESPONSE
    CLEAN_RESPONSE --> DISPLAY_RESPONSE
    DISPLAY_RESPONSE --> UPDATE_HISTORY
```

Sources: [zep-memory-assistant/app.py:133-188]()

## Configuration and Model Integration

### LLM Configuration

The system uses Ollama with Qwen3 model configuration:

```python
# Model configuration from llm_config.py
config_list = [
    {
        "model": "qwen3:4b",
        "api_type": "ollama", 
        "client_host": "http://127.0.0.1:11434"
    }
]
```

### Agent System Message

The agent uses a comprehensive system message that defines:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Identity & Purpose | Agent behavior definition | Professional, empathetic tone |
| Memory Context Interpretation | How to use retrieved facts | Third-person context processing |
| Security Guidelines | Privacy protection | Never reveal memory mechanisms |
| Context Integration | Natural conversation flow | Seamless memory integration |

Sources: [zep-memory-assistant/llm_config.py:1-9](), [zep-memory-assistant/prompt.py:1-37]()

## Fact Rating and Context System

The memory system implements intelligent fact rating to prioritize relevant information:

```mermaid
graph TB
    subgraph "Fact Rating Examples"
        HIGH_FACT["High: 'User developing Python Streamlit app'"]
        MEDIUM_FACT["Medium: 'User prefers dark mode'"]
        LOW_FACT["Low: 'User mentioned rain yesterday'"]
    end
    
    subgraph "Rating Instructions" 
        RELEVANCE["Rate by relevance and utility"]
        IMPACT["Direct impact on current needs"]
        PREFERENCES["Core preferences affecting interactions"]
        INCIDENTAL["Incidental details rarely influential"]
    end
    
    subgraph "Context Retrieval"
        MIN_RATING_FILTER["min_fact_rating: 0.7"]
        GET_MEMORY["memory.get(session_id, min_rating)"]
        CONTEXT_STRING["memory.context"]
        SYSTEM_UPDATE["Append to system message"]
    end
    
    HIGH_FACT --> RELEVANCE
    MEDIUM_FACT --> IMPACT
    LOW_FACT --> INCIDENTAL
    
    RELEVANCE --> MIN_RATING_FILTER
    MIN_RATING_FILTER --> GET_MEMORY
    GET_MEMORY --> CONTEXT_STRING
    CONTEXT_STRING --> SYSTEM_UPDATE
```

Sources: [zep-memory-assistant/app.py:48-58](), [zep-memory-assistant/agent.py:63-74]()

---

# Page: Research and Development Tools

# Research and Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acp-code/acp_client.py](acp-code/acp_client.py)
- [acp-code/crew_acp_server.py](acp-code/crew_acp_server.py)
- [acp-code/smolagents_acp_server.py](acp-code/smolagents_acp_server.py)

</details>



This section covers experimental tools and utility systems designed for research workflows and development within the AI Engineering Hub. These tools focus on distributed agent architectures, asynchronous research processes, and multi-framework integrations for academic and experimental purposes.

For production-ready multi-agent systems, see [Multi-Agent Systems](#4). For model evaluation tools, see [Model Comparison and Evaluation](#3).

## Architecture Overview

The research and development tools implement distributed agent architectures using the Agent Communication Protocol (ACP) framework. The system demonstrates asynchronous research workflows with separate drafting and verification phases, utilizing different agent frameworks for comparative analysis.

### System Components

| Component | Framework | Purpose | Port |
|-----------|-----------|---------|------|
| Research Drafter | CrewAI | Initial research summarization | 8000 |
| Research Verifier | smolagents | Fact-checking and enhancement | 8001 |
| Workflow Client | ACP SDK | Orchestration and coordination | - |

### Distributed Research Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        client["acp_client.py<br/>run_workflow()"]
    end
    
    subgraph "Server Layer"
        subgraph "Draft Server :8000"
            crew_server["crew_acp_server.py<br/>research_drafter()"]
            crew_agent["CrewAI Agent<br/>Research summarizer"]
            crew_task["Task<br/>Brief summary generation"]
        end
        
        subgraph "Verification Server :8001"
            smol_server["smolagents_acp_server.py<br/>research_verifier()"]
            smol_agent["CodeAgent<br/>Fact-checker"]
            search_tool["DuckDuckGoSearchTool<br/>Web search validation"]
        end
    end
    
    subgraph "Model Layer"
        qwen_model["qwen2.5:14b<br/>via Ollama"]
    end
    
    client --> crew_server
    client --> smol_server
    crew_server --> crew_agent
    crew_agent --> crew_task
    smol_server --> smol_agent
    smol_agent --> search_tool
    crew_agent --> qwen_model
    smol_agent --> qwen_model
```

**Sources:** [acp-code/acp_client.py:1-24](), [acp-code/crew_acp_server.py:1-36](), [acp-code/smolagents_acp_server.py:1-30]()

## ACP Research Workflow Implementation

### Client Orchestration

The `acp_client.py` implements the main workflow orchestration using the ACP SDK `Client` class. The workflow follows a two-stage process:

1. **Draft Generation**: Connects to the CrewAI server for initial research summary
2. **Verification Enhancement**: Connects to the smolagents server for fact-checking and enrichment

```mermaid
sequenceDiagram
    participant C as "acp_client.py<br/>run_workflow()"
    participant D as "research_drafter<br/>:8000"
    participant V as "research_verifier<br/>:8001"
    
    C->>D: run_sync("research_drafter", topic)
    D->>D: Agent.backstory + Task.description
    D->>C: Message(draft_summary)
    
    C->>V: run_sync("research_verifier", enhanced_prompt)
    V->>V: CodeAgent + DuckDuckGoSearchTool
    V->>C: Message(verified_summary)
    
    C->>C: print(final_summary)
```

**Sources:** [acp-code/acp_client.py:4-24]()

### Agent Framework Comparison

The system demonstrates different agent implementation approaches:

#### CrewAI Implementation (`research_drafter`)

```mermaid
graph LR
    subgraph "CrewAI Components"
        agent["Agent<br/>role: Research summarizer<br/>goal: Draft summary<br/>backstory: Researcher"]
        task["Task<br/>description: Write brief summary<br/>expected_output: Concise paragraph"]
        crew["Crew<br/>agents=[agent]<br/>tasks=[task]"]
        llm["LLM<br/>ollama_chat/qwen2.5:14b<br/>max_tokens=8192"]
    end
    
    agent --> task
    task --> crew
    agent --> llm
    crew --> task_output["kickoff_async()<br/>task_output"]
```

**Sources:** [acp-code/crew_acp_server.py:14-33]()

#### smolagents Implementation (`research_verifier`)

```mermaid
graph LR
    subgraph "smolagents Components"
        code_agent["CodeAgent<br/>tools=[DuckDuckGoSearchTool()]"]
        model["LiteLLMModel<br/>ollama_chat/qwen2.5:14b<br/>num_ctx=8192"]
        search_tool["DuckDuckGoSearchTool<br/>Web search capability"]
    end
    
    code_agent --> model
    code_agent --> search_tool
    code_agent --> agent_run["agent.run(prompt)<br/>response"]
```

**Sources:** [acp-code/smolagents_acp_server.py:18-27]()

### Server Configuration and Protocol

Both servers implement the ACP protocol using the `@server.agent()` decorator pattern:

| Server Component | Configuration | Function Signature |
|------------------|---------------|-------------------|
| `research_drafter` | Port 8000, CrewAI backend | `async def research_drafter(input: list[Message])` |
| `research_verifier` | Port 8001, smolagents backend | `async def research_verifier(input: list[Message])` |

The servers utilize `AsyncGenerator[RunYield, RunYieldResume]` for streaming responses and `Message` objects with `MessagePart` content for structured communication.

**Sources:** [acp-code/crew_acp_server.py:6-36](), [acp-code/smolagents_acp_server.py:9-30]()

### Model Integration

Both frameworks connect to the same Ollama instance running `qwen2.5:14b` model:

- **CrewAI**: Uses `LLM` class with `base_url="http://localhost:11434"`
- **smolagents**: Uses `LiteLLMModel` with `api_base="http://localhost:11434"`

The configuration demonstrates framework-agnostic model serving through Ollama's REST API.

**Sources:** [acp-code/crew_acp_server.py:8-12](), [acp-code/smolagents_acp_server.py:11-16]()

## Workflow Execution Pattern

The research workflow implements an asynchronous two-stage pipeline:

1. **Topic Input**: Climate change agriculture research example
2. **Draft Generation**: CrewAI agent produces initial summary
3. **Verification Enhancement**: smolagents agent searches web and enriches content
4. **Output Consolidation**: Client displays both draft and final versions

This pattern enables comparative analysis between different agent frameworks while maintaining consistent research quality through the verification stage.

**Sources:** [acp-code/acp_client.py:7-21]()

---

# Page: ACP Research Workflow

# ACP Research Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acp-code/acp_client.py](acp-code/acp_client.py)
- [acp-code/crew_acp_server.py](acp-code/crew_acp_server.py)
- [acp-code/smolagents_acp_server.py](acp-code/smolagents_acp_server.py)

</details>



## Purpose and Scope

The ACP Research Workflow is an asynchronous research drafting and verification system that uses distributed agents to create and enhance research summaries. The system implements a two-stage pipeline where a research drafter creates initial summaries and a research verifier enhances them using web search capabilities. This system demonstrates distributed agent coordination using the ACP SDK protocol for asynchronous communication between different agent frameworks.

For multi-agent systems using CrewAI orchestration within a single process, see [Multi-Agent Systems](#4). For MCP protocol implementations, see [MCP Protocol Systems](#5).

## System Architecture

### Component Overview

The ACP Research Workflow consists of three main components operating asynchronously across separate processes:

| Component | Framework | Port | Purpose |
|-----------|-----------|------|---------|
| `acp_client` | ACP SDK Client | N/A | Orchestrates workflow between agents |
| `research_drafter` | CrewAI | 8000 | Creates initial research summaries |
| `research_verifier` | SmoLAgents | 8001 | Enhances summaries with web search |

### Architecture Diagram

```mermaid
graph TB
    subgraph "Client Process"
        Client["acp_client.py<br/>Client orchestrator"]
    end
    
    subgraph "Server Process 1 (Port 8000)"
        DrafterServer["crew_acp_server.py<br/>Server()"]
        ResearchDrafter["research_drafter()<br/>Agent function"]
        CrewAgent["Agent<br/>role: Research summarizer"]
        CrewTask["Task<br/>description: Write summary"]
        CrewCrew["Crew<br/>agents=[agent], tasks=[task]"]
        CrewLLM["LLM<br/>ollama_chat/qwen2.5:14b"]
    end
    
    subgraph "Server Process 2 (Port 8001)"
        VerifierServer["smolagents_acp_server.py<br/>Server()"]
        ResearchVerifier["research_verifier()<br/>Agent function"]
        CodeAgent["CodeAgent<br/>tools=[DuckDuckGoSearchTool()]"]
        LiteLLMModel["LiteLLMModel<br/>ollama_chat/qwen2.5:14b"]
        SearchTool["DuckDuckGoSearchTool()<br/>Web search capability"]
    end
    
    Client -->|"run_sync('research_drafter')"| DrafterServer
    Client -->|"run_sync('research_verifier')"| VerifierServer
    
    DrafterServer --> ResearchDrafter
    ResearchDrafter --> CrewAgent
    CrewAgent --> CrewTask
    CrewTask --> CrewCrew
    CrewAgent --> CrewLLM
    
    VerifierServer --> ResearchVerifier
    ResearchVerifier --> CodeAgent
    CodeAgent --> LiteLLMModel
    CodeAgent --> SearchTool
```

*Sources: acp-code/acp_client.py, acp-code/crew_acp_server.py, acp-code/smolagents_acp_server.py*

## Workflow Execution Sequence

### Async Communication Flow

```mermaid
sequenceDiagram
    participant Client as "acp_client.py<br/>run_workflow()"
    participant Drafter as "crew_acp_server.py:8000<br/>research_drafter"
    participant Verifier as "smolagents_acp_server.py:8001<br/>research_verifier"
    
    Note over Client: Initialize topic variable
    Client->>Drafter: run_sync(agent="research_drafter", input=topic)
    
    Note over Drafter: Create Agent with role="Research summarizer"
    Note over Drafter: Create Task with description
    Note over Drafter: Execute crew.kickoff_async()
    
    Drafter->>Client: Return Message(parts=[MessagePart(content=draft)])
    
    Note over Client: Extract draft from response1.output[0].parts[0].content
    
    Client->>Verifier: run_sync(agent="research_verifier", input=enhancement_prompt)
    
    Note over Verifier: Initialize CodeAgent with DuckDuckGoSearchTool
    Note over Verifier: Execute agent.run() with web search
    
    Verifier->>Client: Return Message(parts=[MessagePart(content=final_summary)])
    
    Note over Client: Extract final_summary from response2.output[0].parts[0].content
```

*Sources: acp-code/acp_client.py:4-24, acp-code/crew_acp_server.py:14-33, acp-code/smolagents_acp_server.py:18-27*

## Implementation Components

### Client Orchestrator

The `acp_client.py` implements the workflow orchestration using async context managers for connection management:

- **Connection Management**: Uses `Client(base_url="http://localhost:8000")` and `Client(base_url="http://localhost:8001")` [acp-code/acp_client.py:5-6]()
- **Sequential Execution**: First calls `research_drafter`, then passes output to `research_verifier` [acp-code/acp_client.py:9-18]()
- **Response Processing**: Extracts content from `response.output[0].parts[0].content` structure [acp-code/acp_client.py:13-21]()

### Research Drafter Server

The `crew_acp_server.py` implements the drafting agent using CrewAI framework:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `LLM` | `ollama_chat/qwen2.5:14b` at `localhost:11434` | Language model backend |
| `Agent` | `role="Research summarizer"` | Creates structured summaries |
| `Task` | `expected_output="A concise paragraph"` | Defines output format |
| `Crew` | `agents=[agent], tasks=[task]` | Orchestrates execution |

The agent decorator `@server.agent()` registers the `research_drafter` function as an ACP agent [acp-code/crew_acp_server.py:14]().

### Research Verifier Server

The `smolagents_acp_server.py` implements the verification agent using SmoLAgents framework:

- **Model Configuration**: `LiteLLMModel` with `ollama_chat/qwen2.5:14b` and `num_ctx=8192` [acp-code/smolagents_acp_server.py:11-16]()
- **Tool Integration**: `CodeAgent(tools=[DuckDuckGoSearchTool()])` provides web search capabilities [acp-code/smolagents_acp_server.py:22]()
- **Async Processing**: Uses `AsyncGenerator[RunYield, RunYieldResume]` return type for streaming responses [acp-code/smolagents_acp_server.py:19]()

## Configuration and Deployment

### Server Configuration

Both servers use identical LLM configurations but different frameworks:

```
Model: ollama_chat/qwen2.5:14b
Base URL: http://localhost:11434
Context Size: 8192 tokens
```

### Port Allocation

| Service | Port | Framework |
|---------|------|-----------|
| Research Drafter | 8000 | CrewAI |
| Research Verifier | 8001 | SmoLAgents |

### Execution Pattern

The system follows a producer-consumer pattern where:
1. `research_drafter` produces initial research content
2. `research_verifier` consumes and enhances the content with web-sourced information
3. Communication occurs through ACP SDK `run_sync()` method calls

*Sources: acp-code/acp_client.py:5-6, acp-code/crew_acp_server.py:36, acp-code/smolagents_acp_server.py:29*
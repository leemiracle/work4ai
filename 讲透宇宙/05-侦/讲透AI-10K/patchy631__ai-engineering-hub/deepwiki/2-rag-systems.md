<!-- source: DeepWiki mcp.deepwiki.com · repo patchy631/ai-engineering-hub · page 2 RAG Systems · fetched 2026-11-19 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo Arindam200/awesome-ai-apps · page 4 RAG Applications · fetched 2026-11-19 -->

# RAG Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_apps/pdf_rag_analyser/README.md](rag_apps/pdf_rag_analyser/README.md)
- [rag_apps/pdf_rag_analyser/app.py](rag_apps/pdf_rag_analyser/app.py)
- [rag_apps/pdf_rag_analyser/requirements.txt](rag_apps/pdf_rag_analyser/requirements.txt)
- [rag_apps/resume_optimizer/README.md](rag_apps/resume_optimizer/README.md)
- [rag_apps/resume_optimizer/demo.gif](rag_apps/resume_optimizer/demo.gif)
- [rag_apps/resume_optimizer/main.py](rag_apps/resume_optimizer/main.py)

</details>



This document covers the Retrieval-Augmented Generation (RAG) applications in the awesome-ai-apps repository. RAG applications combine document retrieval with large language models to provide contextual answers based on uploaded documents. The repository contains three main RAG implementations: a PDF financial analysis system, a resume optimization tool, and a foundational LlamaIndex starter template.

For information about simple AI agents that don't use document retrieval, see [Simple AI Agents and Framework Examples](#5). For MCP-based document processing, see [Model Context Protocol Agents](#3).

## Application Overview

The repository contains three distinct RAG applications with different use cases and technology stacks:

| Application | Primary Use Case | Framework | Vector Store | LLM Provider |
|-------------|------------------|-----------|--------------|--------------|
| PDF RAG Analyser | Financial document analysis | LangChain | FAISS | Google Gemini |
| Resume Optimizer | Resume enhancement | LlamaIndex | Built-in | Nebius AI |
| LlamaIndex RAG Starter | General RAG template | LlamaIndex | Built-in | Nebius AI |

## PDF RAG Analyser

The PDF RAG Analyser is a Streamlit-based application specialized for analyzing financial documents, particularly annual reports of Indian stock market companies. It processes multiple PDF files and provides detailed financial analysis capabilities.

### Core Architecture

```mermaid
graph TB
    subgraph "PDF RAG Analyser Flow"
        UI["Streamlit UI (app.py)"]
        
        subgraph "Document Processing"
            PDF_UPLOAD["PDF Upload"]
            PDF_TEXT["get_pdf_text()"]
            TEXT_CHUNKS["get_text_chunks()"]
        end
        
        subgraph "Vector Storage"
            EMBEDDINGS["GoogleGenerativeAIEmbeddings"]
            FAISS_DB["FAISS Vector Store"]
            VECTOR_STORE["get_vector_store()"]
        end
        
        subgraph "Query Processing"
            USER_QUERY["User Question"]
            SIMILARITY_SEARCH["similarity_search()"]
            QA_CHAIN["get_conversational_chain()"]
            GEMINI["ChatGoogleGenerativeAI"]
        end
        
        subgraph "Output"
            RESPONSE["Formatted Response"]
            HISTORY["Conversation History"]
            CSV_EXPORT["CSV Export"]
        end
    end
    
    UI --> PDF_UPLOAD
    PDF_UPLOAD --> PDF_TEXT
    PDF_TEXT --> TEXT_CHUNKS
    TEXT_CHUNKS --> VECTOR_STORE
    VECTOR_STORE --> EMBEDDINGS
    EMBEDDINGS --> FAISS_DB
    
    USER_QUERY --> SIMILARITY_SEARCH
    SIMILARITY_SEARCH --> FAISS_DB
    FAISS_DB --> QA_CHAIN
    QA_CHAIN --> GEMINI
    GEMINI --> RESPONSE
    RESPONSE --> HISTORY
    HISTORY --> CSV_EXPORT
```

**Sources:** [rag_apps/pdf_rag_analyser/app.py:1-278]()

### Key Components

The application uses several core functions for processing:

- **Document Processing**: `get_pdf_text()` extracts text from uploaded PDFs using PyPDF2
- **Text Chunking**: `get_text_chunks()` splits documents using `RecursiveCharacterTextSplitter` with configurable chunk sizes
- **Vector Storage**: `get_vector_store()` creates FAISS indices with Google AI embeddings
- **Question Answering**: `get_conversational_chain()` implements a specialized QA chain for financial analysis

### Financial Analysis Specialization

The application includes a specialized prompt template for financial document analysis:

```mermaid
graph LR
    subgraph "Financial Analysis Prompt"
        CONTEXT["Document Context"]
        PROMPT["Specialized Prompt Template"]
        
        subgraph "Analysis Areas"
            FINANCIAL["Financial Statements"]
            RELATED_PARTY["Related Party Transactions"]
            IMPROPRIETIES["Financial Improprieties"]
            MANAGEMENT["Management Remuneration"]
        end
    end
    
    CONTEXT --> PROMPT
    PROMPT --> FINANCIAL
    PROMPT --> RELATED_PARTY
    PROMPT --> IMPROPRIETIES
    PROMPT --> MANAGEMENT
```

**Sources:** [rag_apps/pdf_rag_analyser/app.py:63-84]()

### Technical Configuration

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Text Splitter | `chunk_size=10000, chunk_overlap=1000` | Document segmentation |
| Embeddings | `models/embedding-001` | Vector representation |
| LLM | `gemini-1.5-flash, temperature=0.3` | Response generation |
| Vector Store | FAISS with local persistence | Similarity search |

**Sources:** [rag_apps/pdf_rag_analyser/app.py:32-44](), [rag_apps/pdf_rag_analyser/app.py:46-59]()

## Resume Optimizer

The Resume Optimizer is a LlamaIndex-based application that provides AI-powered resume enhancement based on specific job requirements. It offers multiple optimization strategies and uses Nebius AI for processing.

### Application Architecture

```mermaid
graph TB
    subgraph "Resume Optimizer Components"
        STREAMLIT["Streamlit UI (main.py)"]
        
        subgraph "Document Processing"
            PDF_UPLOAD["PDF Resume Upload"]
            TEMP_DIR["Temporary Directory"]
            SIMPLE_READER["SimpleDirectoryReader"]
        end
        
        subgraph "LlamaIndex Processing"
            NEBIUS_EMBED["NebiusEmbedding"]
            NEBIUS_LLM["NebiusLLM"]
            VECTOR_INDEX["VectorStoreIndex"]
            QUERY_ENGINE["Query Engine"]
        end
        
        subgraph "Optimization Types"
            ATS["ATS Keyword Optimizer"]
            EXPERIENCE["Experience Enhancer"]
            SKILLS["Skills Hierarchy"]
            SUMMARY["Summary Crafter"]
            EDUCATION["Education Optimizer"]
            TECHNICAL["Technical Skills"]
            GAPS["Career Gap Framing"]
        end
        
        subgraph "Output"
            ANALYSIS["Resume Analysis"]
            SUGGESTIONS["Optimization Suggestions"]
            PREVIEW["PDF Preview"]
        end
    end
    
    STREAMLIT --> PDF_UPLOAD
    PDF_UPLOAD --> TEMP_DIR
    TEMP_DIR --> SIMPLE_READER
    SIMPLE_READER --> VECTOR_INDEX
    
    NEBIUS_EMBED --> VECTOR_INDEX
    NEBIUS_LLM --> QUERY_ENGINE
    VECTOR_INDEX --> QUERY_ENGINE
    
    QUERY_ENGINE --> ANALYSIS
    ANALYSIS --> SUGGESTIONS
    PDF_UPLOAD --> PREVIEW
```

**Sources:** [rag_apps/resume_optimizer/main.py:1-232]()

### Core RAG Function

The `run_rag_completion()` function implements a two-step RAG process:

1. **Resume Analysis**: Analyzes skills, experience, education, and career progression
2. **Optimization Generation**: Provides specific, actionable improvements based on job requirements

**Sources:** [rag_apps/resume_optimizer/main.py:16-88]()

### Optimization Strategies

The application offers seven distinct optimization types:

| Strategy | Focus Area | Prompt Template |
|----------|------------|-----------------|
| ATS Keyword Optimizer | Keyword matching | "Identify and optimize ATS keywords..." |
| Experience Section Enhancer | Quantifiable achievements | "Enhance experience section..." |
| Skills Hierarchy Creator | Skill organization | "Organize skills based on job requirements..." |
| Professional Summary Crafter | Summary optimization | "Create a targeted professional summary..." |
| Education Optimizer | Education relevance | "Optimize education section..." |
| Technical Skills Showcase | Technical competencies | "Organize technical skills..." |
| Career Gap Framing | Gap addressing | "Address career gaps professionally..." |

**Sources:** [rag_apps/resume_optimizer/main.py:176-206]()

### Model Configuration

The application supports multiple Nebius AI models:

- **Embedding Model**: `BAAI/bge-en-icl` for document embeddings
- **Generative Models**: `Qwen/Qwen3-235B-A22B` and `deepseek-ai/DeepSeek-V3` for text generation

**Sources:** [rag_apps/resume_optimizer/main.py:21-23](), [rag_apps/resume_optimizer/main.py:123-127]()

## LlamaIndex RAG Starter

The LlamaIndex RAG Starter provides a foundational template for building RAG applications with Nebius AI integration. This starter template demonstrates basic RAG patterns and serves as a reference implementation.

**Sources:** [rag_apps/resume_optimizer/README.md:1-90]()

## Common RAG Patterns

### Document Processing Pipeline

```mermaid
graph LR
    subgraph "Common RAG Processing Pattern"
        UPLOAD["Document Upload"]
        EXTRACT["Text Extraction"]
        CHUNK["Text Chunking"]
        EMBED["Embedding Generation"]
        STORE["Vector Storage"]
        QUERY["Query Processing"]
        RETRIEVE["Document Retrieval"]
        GENERATE["Response Generation"]
    end
    
    UPLOAD --> EXTRACT
    EXTRACT --> CHUNK
    CHUNK --> EMBED
    EMBED --> STORE
    QUERY --> RETRIEVE
    RETRIEVE --> STORE
    RETRIEVE --> GENERATE
```

### Technology Stack Comparison

| Component | PDF RAG Analyser | Resume Optimizer |
|-----------|------------------|------------------|
| UI Framework | Streamlit | Streamlit |
| RAG Framework | LangChain | LlamaIndex |
| PDF Processing | PyPDF2 | PyPDF2 |
| Text Splitting | RecursiveCharacterTextSplitter | Built-in |
| Embeddings | GoogleGenerativeAIEmbeddings | NebiusEmbedding |
| Vector Store | FAISS | Built-in |
| LLM | ChatGoogleGenerativeAI | NebiusLLM |
| Persistence | Local FAISS index | Temporary processing |

**Sources:** [rag_apps/pdf_rag_analyser/requirements.txt:1-11](), [rag_apps/resume_optimizer/main.py:1-14]()

### Configuration Dependencies

Both applications require specific dependency configurations:

**PDF RAG Analyser Dependencies:**
- `faiss-cpu==1.10.0` for vector storage
- `langchain==0.3.45` for RAG framework
- `langchain-google-genai==2.1.0` for Google AI integration

**Resume Optimizer Dependencies:**
- LlamaIndex core components
- Nebius AI integration packages
- Streamlit for UI components

**Sources:** [rag_apps/pdf_rag_analyser/requirements.txt:1-11]()

---


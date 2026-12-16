<!-- source: DeepWiki mcp.deepwiki.com · repo mayooear/ai-pdf-chatbot-langchain · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/src/ingestion_graph/graph.ts](backend/src/ingestion_graph/graph.ts)
- [backend/src/retrieval_graph/graph.ts](backend/src/retrieval_graph/graph.ts)

</details>



This document outlines the overall system architecture of the AI PDF Chatbot, covering key components, their interactions, and the flow of data through the system. For information on specific data flow patterns, see [Data Flow](#2.1), and for details about the vector database integration, see [Vector Database Integration](#2.2).

## System Overview

The AI PDF Chatbot is built as a monorepo with two primary components:

1. **Backend**: LangGraph-powered service that orchestrates document processing and question answering
2. **Frontend**: Next.js application providing the user interface and API routes

The system allows users to upload PDF documents, which are processed and stored as vector embeddings, and then query those documents using natural language questions.

```mermaid
flowchart TD
    User["User"] --> Frontend["Next.js Frontend"]
    Frontend -- "PDF Upload" --> IngestAPI["/api/ingest"]
    Frontend -- "Ask Question" --> ChatAPI["/api/chat"]
    
    IngestAPI -- "Process PDFs" --> IngestionGraph["Ingestion Graph"]
    ChatAPI -- "Process Query" --> RetrievalGraph["Retrieval Graph"]
    
    IngestionGraph -- "Store Embeddings" --> Supabase["Supabase Vector Store"]
    RetrievalGraph -- "Retrieve Context" --> Supabase
    RetrievalGraph -- "Generate Response" --> OpenAI["OpenAI LLM"]
    
    RetrievalGraph -- "Stream Response" --> Frontend
```

Sources: [README.md:43-64]()

## Core Components

The system consists of four primary components:

| Component | Description | Key Files |
|-----------|-------------|-----------|
| Ingestion Graph | Processes PDFs, creates embeddings, stores in vector DB | `backend/src/ingestion_graph/graph.ts` |
| Retrieval Graph | Handles user queries, retrieves relevant documents, generates responses | `backend/src/retrieval_graph/graph.ts` |
| Next.js Frontend | Provides UI for file uploads and chat interactions | `frontend/app/page.tsx`, `frontend/components/chat.tsx` |
| Supabase Vector Store | Stores document embeddings and provides similarity search | Configured via environment variables |

Sources: [README.md:65-72]()

## Backend Architecture

The backend uses LangGraph to create graph-based AI workflows. There are two main graphs:

### Ingestion Graph

The Ingestion Graph handles document processing and storage:

```mermaid
flowchart LR
    START((START)) --> IngestDocs["ingestDocs()"]
    IngestDocs --> END((END))
    
    subgraph "State & Configuration"
        IndexState["IndexStateAnnotation"]
        IndexConfig["IndexConfigurationAnnotation"]
    end
    
    subgraph "Services"
        VectorStore["makeRetriever()"]
        ReduceDocs["reduceDocs()"]
    end
    
    IndexState -- "Provides docs" --> IngestDocs
    IndexConfig -- "Configures" --> IngestDocs
    IngestDocs -- "Uses" --> ReduceDocs
    IngestDocs -- "Stores via" --> VectorStore
```

Sources: [backend/src/ingestion_graph/graph.ts:1-59]()

### Retrieval Graph

The Retrieval Graph implements a more complex workflow for answering user queries:

```mermaid
flowchart TD
    START((START)) --> CheckQueryType["checkQueryType()"]
    CheckQueryType -- "route=retrieve" --> RetrieveDocuments["retrieveDocuments()"]
    CheckQueryType -- "route=direct" --> DirectAnswer["answerQueryDirectly()"]
    RetrieveDocuments --> GenerateResponse["generateResponse()"]
    GenerateResponse --> END((END))
    DirectAnswer --> END((END))
```

Sources: [backend/src/retrieval_graph/graph.ts:112-131]()

The retrieval graph consists of several specialized node functions:

#### checkQueryType

This function determines whether to retrieve documents or answer directly:

```mermaid
flowchart LR
    Query["state.query"] --> CheckQuery["checkQueryType()"]
    CheckQuery -- "Uses" --> Model["loadChatModel()"]
    CheckQuery -- "Uses" --> RouterPrompt["ROUTER_SYSTEM_PROMPT"]
    Model -- "Output" --> RouteSchema["z.object Schema"]
    RouteSchema -- "Returns" --> Route["route: 'retrieve' | 'direct'"]
```

Sources: [backend/src/retrieval_graph/graph.ts:15-43]()

#### retrieveDocuments

Retrieves relevant documents from the vector database:

```mermaid
flowchart LR
    Query["state.query"] --> Retriever["retrieveDocuments()"]
    Retriever -- "Creates" --> RetrieverInstance["makeRetriever()"]
    RetrieverInstance -- "Queries" --> VectorStore["Supabase Vector Store"]
    VectorStore -- "Returns" --> Documents["Relevant Documents"]
```

Sources: [backend/src/retrieval_graph/graph.ts:74-82]()

#### generateResponse

Creates a response based on retrieved documents:

```mermaid
flowchart LR
    Input["state.query + state.documents"] --> Generator["generateResponse()"]
    Generator -- "Formats docs" --> FormatDocs["formatDocs()"]
    Generator -- "Creates" --> Model["loadChatModel()"]
    Generator -- "Uses" --> Prompt["RESPONSE_SYSTEM_PROMPT"]
    Model -- "Generates" --> Response["AI Response with Sources"]
```

Sources: [backend/src/retrieval_graph/graph.ts:84-110]()

#### answerQueryDirectly

Generates a direct answer without retrieving documents:

```mermaid
flowchart LR
    Query["state.query"] --> DirectAnswer["answerQueryDirectly()"]
    DirectAnswer -- "Creates" --> Model["loadChatModel()"]
    DirectAnswer -- "Creates" --> Message["HumanMessage"]
    Model -- "Invokes" --> Response["AI Response"]
```

Sources: [backend/src/retrieval_graph/graph.ts:45-55]()

## State Management

Both graphs use state annotations to manage data:

| Graph | State Annotation | Configuration Annotation |
|-------|------------------|--------------------------|
| Ingestion Graph | `IndexStateAnnotation` | `IndexConfigurationAnnotation` |
| Retrieval Graph | `AgentStateAnnotation` | `AgentConfigurationAnnotation` |

The state annotations define the structure of data flowing through the graph, while configuration annotations provide settings for customizing graph behavior.

## Frontend Architecture

The frontend is built with Next.js and provides the user interface:

```mermaid
flowchart TD
    subgraph "Next.js Frontend"
        App["App Component"] --> ChatUI["Chat UI"]
        ChatUI --> FileUpload["File Upload Component"]
        ChatUI --> MessageList["Message History Component"]
        ChatUI --> InputForm["Chat Input Component"]
    end
    
    subgraph "API Routes"
        IngestAPI["/api/ingest"]
        ChatAPI["/api/chat"]
    end
    
    FileUpload -- "Triggers" --> IngestAPI
    InputForm -- "Triggers" --> ChatAPI
    
    IngestAPI -- "Calls" --> IngestionGraph["LangGraph Ingestion"]
    ChatAPI -- "Calls" --> RetrievalGraph["LangGraph Retrieval"]
    
    ChatAPI -- "SSE Stream" --> MessageList
```

Sources: [README.md:183-225]()

### API Routes

The frontend includes two key API routes:

| Route | Purpose | Interacts With |
|-------|---------|----------------|
| `/api/ingest` | Handles PDF uploads | Ingestion Graph |
| `/api/chat` | Processes user queries | Retrieval Graph |

These routes act as bridges between the frontend UI and the backend LangGraph components.

## Data Flow

Two main data flows exist in the system:

### Document Ingestion Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant IngestAPI as "/api/ingest"
    participant IngestionGraph
    participant VectorStore as "Supabase Vector Store"
    
    User->>Frontend: Upload PDF
    Frontend->>IngestAPI: POST file
    IngestAPI->>IngestionGraph: Create thread & run
    IngestionGraph->>IngestionGraph: Process document
    IngestionGraph->>VectorStore: Store embeddings
    IngestionGraph->>IngestAPI: Return success
    IngestAPI->>Frontend: Confirmation
    Frontend->>User: Display success
```

Sources: [README.md:195-203]()

### Query Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant ChatAPI as "/api/chat"
    participant RetrievalGraph
    participant VectorStore as "Supabase Vector Store"
    participant LLM as "OpenAI LLM"
    
    User->>Frontend: Ask question
    Frontend->>ChatAPI: POST query
    ChatAPI->>RetrievalGraph: Create/use thread & run
    RetrievalGraph->>LLM: Determine query type
    
    alt route=retrieve
        RetrievalGraph->>VectorStore: Retrieve relevant docs
        RetrievalGraph->>LLM: Generate response with context
    else route=direct
        RetrievalGraph->>LLM: Generate direct answer
    end
    
    RetrievalGraph->>ChatAPI: Stream response
    ChatAPI->>Frontend: Server-Sent Events
    Frontend->>User: Display streaming response
```

Sources: [backend/src/retrieval_graph/graph.ts:112-127](), [README.md:204-207]()

## Configuration System

The system uses a layered configuration approach:

```mermaid
flowchart TD
    BaseConfig["Base Configuration"] --> IndexConfig["Index Configuration"]
    BaseConfig --> AgentConfig["Agent Configuration"]
    
    IndexConfig -- "Used by" --> IngestionGraph["Ingestion Graph"]
    AgentConfig -- "Used by" --> RetrievalGraph["Retrieval Graph"]
    
    subgraph "Configuration Options"
        VectorStore["Vector Store Provider"]
        Model["LLM Provider"]
        KValue["k Value for Retrieval"]
        FilterKwargs["Filter Keywords"]
    end
    
    BaseConfig -- "Includes" --> VectorStore
    BaseConfig -- "Includes" --> Model
    AgentConfig -- "Includes" --> KValue
    AgentConfig -- "Includes" --> FilterKwargs
```

Sources: [README.md:126-151]()

## External Integrations

The system integrates with several external services:

1. **Supabase Vector Store**: Stores document embeddings and provides similarity search capabilities
2. **OpenAI (or other LLM provider)**: Generates embeddings and text responses
3. **LangSmith (optional)**: Provides tracing and debugging for LangChain and LangGraph applications

## Deployment Architecture

The system is designed to be deployed with:

1. **Backend**: LangGraph can be deployed to LangGraph Cloud or self-hosted
2. **Frontend**: Next.js application can be deployed to services like Vercel or Netlify
3. **Vector Database**: Supabase instance needs to be accessible to the backend

Sources: [README.md:228-235]()

This architecture provides a flexible, modular system for document-based question answering. The use of LangGraph allows for clear separation of workflows and easy debugging, while the Next.js frontend provides a responsive user experience.

---


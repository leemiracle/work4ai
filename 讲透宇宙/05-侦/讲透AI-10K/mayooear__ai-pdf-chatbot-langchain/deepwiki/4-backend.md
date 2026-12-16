<!-- source: DeepWiki mcp.deepwiki.com · repo mayooear/ai-pdf-chatbot-langchain · page 4 Backend · fetched 2026-11-19 -->

# Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/package.json](backend/package.json)
- [backend/src/ingestion_graph/graph.ts](backend/src/ingestion_graph/graph.ts)
- [backend/src/retrieval_graph/graph.ts](backend/src/retrieval_graph/graph.ts)
- [backend/src/shared/utils.ts](backend/src/shared/utils.ts)

</details>



This document provides a technical overview of the backend system for the AI PDF chatbot. The backend is built using LangChain and LangGraph, providing the core functionality for document ingestion, retrieval, and question-answering capabilities. For information about the frontend interface and API routes, see [Frontend](#3) and [API Routes](#3.2).

## Overview

The backend system consists of two primary graph-based components:

1. **Ingestion Graph**: Processes uploaded PDF documents, generates embeddings, and stores them in a vector database
2. **Retrieval Graph**: Handles user queries, intelligently determines query type, retrieves relevant document sections, and generates responses

The system is designed to be extensible, configurable, and capable of handling different language models through a universal adapter pattern.

```mermaid
graph TD
    subgraph "Backend System"
        IG["IngestionGraph"]
        RG["RetrievalGraph"]
        CR["Configuration Registry"]
    end
    
    subgraph "External Services"
        VDB["Supabase Vector Database"]
        LLM["Language Models (OpenAI, etc.)"]
    end
    
    IG -->|"store embeddings"| VDB
    RG -->|"query"| VDB
    RG -->|"generate responses"| LLM
    IG -->|"generate embeddings"| LLM
    CR -->|"configure"| IG
    CR -->|"configure"| RG
```

Sources: [backend/src/retrieval_graph/graph.ts:112-131](), [backend/src/ingestion_graph/graph.ts:46-58]()

## Retrieval Graph

The Retrieval Graph represents the core question-answering logic. It follows a directed acyclic graph structure with specialized nodes for different parts of the retrieval and answering process.

### Architecture

The Retrieval Graph uses a state-based approach where each node processes and potentially updates the current state before passing it to the next node.

```mermaid
flowchart TD
    START((START)) --> CQT["checkQueryType"]
    CQT -->|"route=retrieve"| RD["retrieveDocuments"]
    CQT -->|"route=direct"| DA["directAnswer"]
    RD --> GR["generateResponse"]
    GR --> END((END))
    DA --> END

    subgraph "State Annotations"
        SA["AgentStateAnnotation"]
    end
    
    subgraph "Configuration"
        AC["AgentConfigurationAnnotation"]
    end
    
    SA -.-> CQT
    SA -.-> RD
    SA -.-> DA
    SA -.-> GR
    AC -.-> CQT
    AC -.-> DA
    AC -.-> GR
```

Sources: [backend/src/retrieval_graph/graph.ts:15-43](), [backend/src/retrieval_graph/graph.ts:112-131]()

### Key Components

The Retrieval Graph consists of the following nodes:

1. **checkQueryType**: Determines if a query should be answered directly or requires document retrieval
   - Uses a structured output schema to classify the query type
   - Returns a route of either 'retrieve' or 'direct'

2. **retrieveDocuments**: Fetches relevant documents from the vector database
   - Uses the query to find semantically similar document chunks
   - Updates the state with retrieved documents

3. **directAnswer**: Generates an answer without retrieving documents
   - Used for general knowledge questions not requiring context
   - Directly invokes the language model

4. **generateResponse**: Creates a response using retrieved documents
   - Formats documents into context
   - Crafts a prompt with the question and context
   - Invokes the language model to generate a response

Sources: [backend/src/retrieval_graph/graph.ts:15-110]()

## Ingestion Graph

The Ingestion Graph handles document processing. It's simpler than the Retrieval Graph but performs the critical task of preparing documents for efficient retrieval.

```mermaid
flowchart LR
    START((START)) --> ID["ingestDocs"]
    ID --> END((END))
    
    subgraph "State"
        IS["IndexStateAnnotation"]
    end
    
    subgraph "Configuration"
        IC["IndexConfigurationAnnotation"]
    end
    
    IS -.-> ID
    IC -.-> ID
    
    subgraph "External"
        VDB["Vector Database"]
        RET["makeRetriever()"]
    end
    
    ID -->|"addDocuments()"| RET
    RET -->|"store"| VDB
```

Sources: [backend/src/ingestion_graph/graph.ts:1-59]()

### Ingestion Process

The Ingestion Graph primarily consists of a single node:

1. **ingestDocs**: Processes document data and adds it to the vector database
   - Can use sample documents for testing if configured
   - Creates embeddings for the documents
   - Stores documents and embeddings in the vector database
   - Cleans up the state after successful ingestion

The ingestion process is designed to be efficient and idempotent, allowing for batch processing of documents.

Sources: [backend/src/ingestion_graph/graph.ts:17-44]()

## Shared Components

The backend system uses several shared components and utilities that support both graphs:

### Model Loading

The system provides a flexible model loading mechanism that supports multiple AI providers:

```mermaid
flowchart TD
    LCM["loadChatModel()"]
    
    subgraph "Supported Providers"
        OPENAI["openai"]
        ANTHROPIC["anthropic"]
        AZURE["azure_openai"]
        COHERE["cohere"]
        GOOGLE["google-vertexai"]
        OTHERS["...others"]
    end
    
    LCM -->|"initialize via"| ICM["initChatModel()"]
    ICM --> OPENAI
    ICM --> ANTHROPIC
    ICM --> AZURE
    ICM --> COHERE
    ICM --> GOOGLE
    ICM --> OTHERS
```

The `loadChatModel` function provides a unified interface for loading chat models from different providers, with standardized temperature and configuration options.

Sources: [backend/src/shared/utils.ts:1-59]()

### Document Retrieval

The system uses a shared retrieval mechanism (`makeRetriever`) that creates and configures vector database retrievers for both ingestion and querying.

## Configuration System

Both graphs utilize a configuration system that provides:

1. Type-safe configuration through annotations
2. Default values for required settings
3. Runtime configuration validation

The configuration is passed through the LangGraph runtime and can be customized when the graphs are deployed or used.

```mermaid
flowchart TD
    subgraph "Retrieval Configuration"
        AC["AgentConfigurationAnnotation"]
        QM["queryModel"]
        TEMP["temperature"]
    end
    
    subgraph "Ingestion Configuration"
        IC["IndexConfigurationAnnotation"]
        UD["useSampleDocs"]
        DF["docsFile"]
    end
    
    subgraph "Graph Runtime"
        RG["RetrievalGraph"]
        IG["IngestionGraph"]
    end
    
    AC -->|"configure"| RG
    IC -->|"configure"| IG
```

Sources: [backend/src/retrieval_graph/graph.ts:10-12](), [backend/src/ingestion_graph/graph.ts:11-14]()

## Dependencies

The backend relies on several key libraries:

| Package | Purpose |
|---------|---------|
| `@langchain/core` | Core functionality for language models and chains |
| `@langchain/langgraph` | Graph-based execution framework |
| `@langchain/openai` | OpenAI model integration |
| `@supabase/supabase-js` | Vector database integration |
| `zod` | Schema validation |
| `pdf-parse` | PDF parsing functionality |

Sources: [backend/package.json:27-40]()

## System Integration

The backend graphs are designed to be used from the Next.js API routes in the frontend. The graphs run as stateful processes that maintain conversation context between requests.

```mermaid
flowchart TD
    subgraph "Frontend API"
        IR["/api/ingest"]
        CR["/api/chat"]
    end
    
    subgraph "Backend"
        IG["IngestionGraph"]
        RG["RetrievalGraph"]
    end
    
    IR -->|"invoke()"| IG
    CR -->|"invoke()"| RG
    
    subgraph "State Management"
        TS["Thread Storage"]
    end
    
    IG <-->|"persist state"| TS
    RG <-->|"persist state"| TS
```

The backend exposes compiled graphs that are invoked from the frontend API routes, with state management for conversations.

Sources: [backend/src/retrieval_graph/graph.ts:129-131](), [backend/src/ingestion_graph/graph.ts:56-58]()

---


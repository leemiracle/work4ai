<!-- source: DeepWiki mcp.deepwiki.com · repo mayooear/ai-pdf-chatbot-langchain · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [frontend/app/page.tsx](frontend/app/page.tsx)
- [package.json](package.json)

</details>



The AI PDF Chatbot is a customizable template application that enables users to chat with their PDF documents using artificial intelligence. Built with LangChain and LangGraph orchestration frameworks, this system allows users to upload PDF documents, ask questions about their content, and receive AI-generated answers with references to the source material.

For environment setup and configuration details, see [Environment Setup](#1.2).

## Purpose and Key Features

This system serves as:

1. A practical implementation of an AI chatbot for document question-answering
2. A companion example to the book "Learning LangChain (O'Reilly)"
3. A customizable template for creating PDF-based conversational AI applications

The key features include:

| Feature | Description |
|---------|-------------|
| Document Ingestion | Upload and process PDFs into embeddings stored in a vector database |
| Intelligent Retrieval | Retrieve relevant document sections when answering questions |
| Query Routing | Determine whether to retrieve document context or answer directly |
| Streaming Responses | Real-time streaming of partial responses to the UI |
| Source Attribution | Reference specific document sections used in answers |
| Modern Interface | Clean, responsive UI for document upload and chat |

Sources: [README.md:34-41]()

## System Architecture

The AI PDF Chatbot uses a client-server architecture with clear separation of concerns between the frontend and backend components.

### High-Level Architecture Diagram

```mermaid
graph TD
    User["User"] -->|"Interacts with"| Frontend["Next.js Frontend"]
    Frontend -->|"Uploads PDFs"| IngestAPI["/api/ingest"]
    Frontend -->|"Asks questions"| ChatAPI["/api/chat"]
    
    IngestAPI -->|"Processes PDFs"| IngestionGraph["ingestion_graph.ts"]
    ChatAPI -->|"Processes queries"| RetrievalGraph["retrieval_graph.ts"]
    
    IngestionGraph -->|"Stores embeddings"| VectorDB["Supabase Vector Store"]
    RetrievalGraph -->|"Retrieves documents"| VectorDB
    RetrievalGraph -->|"Generates responses"| LLM["OpenAI Model"]
    
    ChatAPI -->|"Streams responses via SSE"| Frontend
```

Sources: [README.md:44-65]()

### Project Structure

The system is organized as a monorepo with two main workspaces:

```mermaid
graph TD
    Root["ai-pdf-chatbot-langchain"]
    Root -->|"Contains"| Frontend["frontend/ (Next.js app)"]
    Root -->|"Contains"| Backend["backend/ (LangGraph services)"]
    
    Frontend -->|"Includes"| Pages["app/ (pages)"]
    Frontend -->|"Includes"| Components["components/ (UI components)"]
    Frontend -->|"Includes"| API["api/ (API routes)"]
    
    Backend -->|"Includes"| IngestionGraph["src/ingestion_graph.ts"]
    Backend -->|"Includes"| RetrievalGraph["src/retrieval_graph.ts"]
    Backend -->|"Includes"| Configuration["src/shared/configuration.ts"]
```

Sources: [README.md:66-72](), [package.json:8-11]()

## Core Workflows

The system operates through two primary workflows: document ingestion and query processing.

### Document Ingestion Flow

When a user uploads PDF documents, they are processed and stored as vector embeddings for later retrieval.

```mermaid
flowchart LR
    User["User"] -->|"Uploads PDF"| FileUpload["handleFileUpload() in page.tsx"]
    FileUpload -->|"POST"| IngestAPI["/api/ingest"]
    IngestAPI -->|"Creates thread"| Thread["LangGraph Thread"]
    IngestAPI -->|"Processes"| IngestionGraph["Ingestion Graph"]
    
    IngestionGraph -->|"Extract text"| TextExtraction["Document Loader"]
    TextExtraction -->|"Generate embeddings"| Embeddings["Embedding Model"]
    Embeddings -->|"Store vectors"| VectorStore["Supabase Vector Store"]
```

Sources: [frontend/app/page.tsx:204-258](), [README.md:209-216]()

### Query Processing Flow

When a user asks a question, the system processes it through the retrieval graph, which routes the query appropriately.

```mermaid
flowchart LR
    User["User"] -->|"Asks question"| ChatInput["handleSubmit() in page.tsx"]
    ChatInput -->|"POST"| ChatAPI["/api/chat"]
    ChatAPI -->|"Uses thread"| Thread["threadId"]
    ChatAPI -->|"Processes"| RetrievalGraph["Retrieval Graph"]
    
    RetrievalGraph -->|"Analyze"| Router["Query Router"]
    Router -->|"route=direct"| DirectAnswer["Answer Directly"]
    Router -->|"route=retrieve"| Retriever["Retrieve Documents"]
    Retriever -->|"Query"| VectorStore["Supabase"]
    
    DirectAnswer -->|"Generate"| FinalResponse["Response"]
    Retriever -->|"Generate"| FinalResponse
    
    RetrievalGraph -->|"Stream via SSE"| Frontend["Frontend UI"]
```

Sources: [frontend/app/page.tsx:68-202](), [README.md:219-221]()

## Key Components

### Frontend Components

The frontend is built with Next.js and React, providing a responsive user interface for document upload and chat interactions.

```mermaid
graph TD
    subgraph "Frontend Components"
        Page["page.tsx: Main UI"]
        Page -->|"Contains"| FileUpload["handleFileUpload()"]
        Page -->|"Contains"| ChatInput["handleSubmit()"]
        Page -->|"Manages"| Messages["messages state"]
        
        FileUpload -->|"Uses"| FilePreview["FilePreview component"]
        Messages -->|"Renders"| ChatMessage["ChatMessage component"]
        ChatMessage -->|"Shows"| SourceInfo["PDF sources"]
        
        FileUpload -->|"Calls"| IngestAPI["/api/ingest"]
        ChatInput -->|"Calls"| ChatAPI["/api/chat"]
        ChatAPI -->|"Uses"| SSE["Server-Sent Events"]
    end
```

The main frontend component (`page.tsx`) handles:
- File uploads through the `handleFileUpload()` function
- Chat interactions via the `handleSubmit()` function
- Streaming responses using Server-Sent Events
- Display of messages with source attribution

Sources: [frontend/app/page.tsx:21-367]()

### Backend Components

The backend is built with LangGraph, providing specialized document processing and query handling services.

```mermaid
graph TD
    subgraph "Backend Components"
        IngestGraph["ingestion_graph.ts"]
        RetrieveGraph["retrieval_graph.ts"]
        
        IngestGraph -->|"Uses"| SupabaseVectorStore["SupabaseVectorStore"]
        RetrieveGraph -->|"Uses"| SupabaseVectorStore
        RetrieveGraph -->|"Uses"| OpenAI["OpenAI ChatModel"]
        
        IngestGraph -->|"Configured by"| Config["configuration.ts"]
        RetrieveGraph -->|"Configured by"| Config
        RetrieveGraph -->|"Uses"| Prompts["prompts.ts"]
    end
```

The backend consists of two primary LangGraph workflows:
- The Ingestion Graph processes PDF documents and stores embeddings
- The Retrieval Graph analyzes queries, retrieves relevant document sections, and generates responses

Sources: [README.md:66-72]()

## Technology Stack

The AI PDF Chatbot leverages modern technologies across its components:

| Component | Technologies |
|-----------|-------------|
| Frontend | Next.js, React, TypeScript, Tailwind CSS |
| Backend | Node.js, TypeScript, LangChain, LangGraph |
| Vector Storage | Supabase (Postgres with pgvector) |
| Language Models | OpenAI (configurable for other providers) |
| Build System | Turborepo for monorepo management |

Sources: [README.md:44-65](), [package.json:1-23]()

## Using the System

To use the AI PDF Chatbot:

1. **Upload Documents**: Click the paperclip icon at the bottom of the interface to upload PDF files
2. **Ask Questions**: Type your questions in the chat input field
3. **View Responses**: Responses stream in real-time with citations to source documents
4. **Check Sources**: Click "View Sources" on responses to see the specific document sections used

The chat interface automatically creates a thread for each session and maintains conversation context. The system can handle both direct questions and queries that require retrieval of document context.

Sources: [README.md:195-226](), [frontend/app/page.tsx:40-62]()

## Further Information

For more detailed information about specific aspects of the system, refer to:

- [Project Structure](#1.1) for details on the codebase organization
- [Environment Setup](#1.2) for configuration instructions
- [Architecture](#2) for in-depth architectural information
- [Frontend](#3) for details on the user interface implementation
- [Backend](#4) for information on the LangGraph system

Sources: [README.md:11-31]()

---


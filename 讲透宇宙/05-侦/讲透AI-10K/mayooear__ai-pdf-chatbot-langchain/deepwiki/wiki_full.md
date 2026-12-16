# Page: Overview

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

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [frontend/package.json](frontend/package.json)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



This document provides an overview of the AI PDF chatbot's codebase organization, directory structure, and component relationships. It serves as a guide to help developers navigate and understand the codebase layout, making it easier to locate specific components and understand how they fit together.

For information about configuring the environment variables required to run the system, see [Environment Setup](#1.2).

## Monorepo Architecture

The project is organized as a monorepo using Yarn workspaces, which allows for shared dependencies and streamlined development across multiple packages.

### Repository Organization

```mermaid
graph TD
    Root["ai-pdf-chatbot-langchain"]
    Root -->|"contains" | Backend["backend/"]
    Root -->|"contains" | Frontend["frontend/"]
    Root -->|"defines" | RootConfig["Root Configuration"]
    
    RootConfig --> PackageJSON["package.json"]
    RootConfig --> TurboJSON["turbo.json"] 
    RootConfig --> GitIgnore[".gitignore"]
    
    Backend --> BackendSrc["src/"]
    Backend --> BackendTests["tests/"]
    Backend --> BackendPkg["package.json"]
    
    Frontend --> FrontendPages["pages/"]
    Frontend --> FrontendComponents["components/"]
    Frontend --> FrontendAPI["pages/api/"]
    Frontend --> FrontendStyles["styles/"]
    Frontend --> FrontendPkg["package.json"]
```

Sources: [package.json:8-11](), [.gitignore]()

The root `package.json` defines the monorepo structure with the workspaces configuration:

```json
"workspaces": [
  "backend",
  "frontend"
]
```

It also defines common scripts that can be executed across the workspaces using Turbo:

```json
"scripts": {
  "build": "yarn run turbo:command build",
  "turbo:command": "yarn turbo",
  "lint": "yarn run turbo:command lint",
  "lint:fix": "yarn run turbo:command lint:fix", 
  "format": "yarn run turbo:command format",
  "format:check": "yarn run turbo:command format:check"
}
```

Sources: [package.json:12-19]()

## Backend Workspace

The backend workspace contains the core logic for PDF processing, embedding generation, and query answering using LangChain and LangGraph.

### Backend Structure

```mermaid
graph TD
    Backend["backend/"]
    Backend --> BackendSrc["src/"]
    Backend --> BackendConfig["Configuration"]
    Backend --> BackendTests["tests/"]
    
    BackendSrc --> Graphs["graphs/"]
    BackendSrc --> Utils["utils/"]
    BackendSrc --> Config["config/"]
    BackendSrc --> Models["models/"]
    
    Graphs --> IngestionGraph["ingestion.graph.ts"]
    Graphs --> RetrievalGraph["retrieval.graph.ts"]
    
    Utils --> DocumentProcessors["document-processors/"]
    Utils --> Embeddings["embeddings.ts"]
    Utils --> VectorStore["vectorstore.ts"]
    
    Config --> EnvConfig["env.config.ts"]
    Config --> SystemPrompts["prompts.ts"]
    Config --> ModelConfig["model.config.ts"]
    
    BackendConfig --> TsConfig["tsconfig.json"]
    BackendConfig --> PackageJSON["package.json"]
```

Sources: [frontend/package.json:16-18]()

## Frontend Workspace

The frontend workspace contains the Next.js web application that provides the user interface for interacting with the PDF chatbot.

### Frontend Structure

```mermaid
graph TD
    Frontend["frontend/"]
    Frontend --> Pages["pages/"]
    Frontend --> Components["components/"]
    Frontend --> PublicDir["public/"]
    Frontend --> Styles["styles/"]
    Frontend --> Config["Configuration"]
    
    Pages --> IndexPage["index.tsx"]
    Pages --> AppPage["_app.tsx"]
    Pages --> API["api/"]
    
    API --> IngestAPI["ingest.ts"]
    API --> ChatAPI["chat.ts"]
    
    Components --> ChatInterface["ChatInterface/"]
    Components --> FileUpload["FileUpload/"]
    Components --> UI["ui/"]
    
    ChatInterface --> MessageList["MessageList.tsx"]
    ChatInterface --> InputArea["InputArea.tsx"]
    ChatInterface --> SourceDisplay["SourceDisplay.tsx"]
    
    Config --> NextConfig["next.config.js"]
    Config --> FrontendPackage["package.json"]
    Config --> TailwindConfig["tailwind.config.js"]
```

Sources: [frontend/package.json:6-13](), [frontend/package.json:14-71]()

### Frontend Dependencies

The frontend uses a modern stack of technologies:

| Category | Technologies |
|----------|--------------|
| Framework | Next.js 14, React 18 |
| UI Components | Radix UI, Tailwind CSS, Lucide React |
| Form Handling | React Hook Form, Zod validation |
| AI/LLM Integration | @langchain/core, @langchain/community, @langchain/langgraph-sdk |
| Data Visualization | Recharts |
| UI Utilities | class-variance-authority, tailwind-merge, next-themes |

Sources: [frontend/package.json:14-71]()

## Data Flow Architecture

The following diagram illustrates how data flows through the system from PDF upload to question answering:

```mermaid
flowchart TD
    User["User"]
    User -->|"1. Uploads PDF"| FileUploadComp["FileUpload Component"]
    User -->|"4. Asks Question"| ChatInputComp["Chat Input Component"]
    
    FileUploadComp -->|"2. POST Request"| IngestAPI["pages/api/ingest.ts"]
    IngestAPI -->|"3. Process Document"| IngestionGraph["IngestionGraph"]
    
    IngestionGraph -->|"Store Embeddings"| VectorDB["Supabase Vector Store"]
    
    ChatInputComp -->|"5. POST Request"| ChatAPI["pages/api/chat.ts"]
    ChatAPI -->|"6. Query"| RetrievalGraph["RetrievalGraph"]
    
    RetrievalGraph -->|"7. Retrieve Context"| VectorDB
    RetrievalGraph -->|"8. Generate Answer"| LLM["OpenAI LLM"]
    
    LLM -->|"9. Streaming Response"| ChatAPI
    ChatAPI -->|"10. Server-Sent Events"| MessageList["MessageList Component"]
    MessageList -->|"11. Display Response"| User
```

Sources: [frontend/package.json:15-18](), [frontend/package.json:56-57]()

## LangChain & LangGraph Integration

The system uses LangChain and LangGraph to implement the PDF processing and question answering pipelines:

```mermaid
graph TD
    LangChainSystem["LangChain System"]
    LangChainSystem --> Graphs["LangGraphs"]
    LangChainSystem --> VectorDB["Supabase Vector Store"]
    LangChainSystem --> ModelIntegration["Language Model Integration"]
    
    Graphs --> IngestionGraph["IngestionGraph"]
    Graphs --> RetrievalGraph["RetrievalGraph"]
    
    IngestionGraph -->|"1. Process"| PDFParser["PDF Parser"]
    PDFParser -->|"2. Split"| TextSplitter["Text Splitter"]
    TextSplitter -->|"3. Embed"| EmbeddingModel["Embedding Model"]
    EmbeddingModel -->|"4. Store"| VectorDB
    
    RetrievalGraph -->|"1. Query"| QueryRouter["Query Router"]
    QueryRouter -->|"2a. Direct Answer"| DirectAnswer["Direct Answer Node"]
    QueryRouter -->|"2b. Retrieval"| RetrievalNode["Retrieval Node"]
    
    RetrievalNode -->|"3. Search"| VectorDB
    RetrievalNode -->|"4. Context + Query"| ResponseGenerator["Response Generator"]
    
    DirectAnswer -->|"Response"| Output["Output"]
    ResponseGenerator -->|"Response"| Output
    
    ModelIntegration --> OpenAI["OpenAI Integration"]
    ModelIntegration --> EmbeddingProvider["Embedding Provider"]
```

Sources: [frontend/package.json:15-18]()

## API Routes and Communication

The frontend and backend communicate through Next.js API routes:

```mermaid
graph LR
    Frontend["Frontend Components"]
    Frontend -->|"POST"| APIRoutes["Next.js API Routes"]
    APIRoutes --> IngestRoute["pages/api/ingest.ts"]
    APIRoutes --> ChatRoute["pages/api/chat.ts"]
    
    IngestRoute -->|"Initialize Thread"| LangGraph["LangGraph Thread"]
    IngestRoute -->|"Execute"| IngestionGraph["IngestionGraph"]
    
    ChatRoute -->|"Initialize/Resume Thread"| LangGraph
    ChatRoute -->|"Execute"| RetrievalGraph["RetrievalGraph"]
    
    LangGraph -->|"Stream Results"| SSE["Server-Sent Events"]
    SSE --> Frontend
```

Sources: [frontend/package.json:15-18](), [frontend/package.json:56-57]()

## Package Management and Build System

The project uses Yarn for package management and Turbo for build orchestration:

```mermaid
graph TD
    PackageManagement["Package Management"]
    PackageManagement --> Yarn["Yarn Workspaces"]
    PackageManagement --> Turbo["Turbo"]
    
    Yarn -->|"Manages"| Workspaces["Workspaces"]
    Workspaces --> BackendWS["backend"]
    Workspaces --> FrontendWS["frontend"]
    
    Turbo -->|"Orchestrates"| Scripts["Build Scripts"]
    Scripts --> Build["build"]
    Scripts --> Lint["lint"]
    Scripts --> Format["format"]
    
    Build -->|"Parallel Execution"| WorkspaceBuilds["Workspace Builds"]
    WorkspaceBuilds --> BackendBuild["Backend Build"]
    WorkspaceBuilds --> FrontendBuild["Frontend Build"]
```

Sources: [package.json:12-22]()

## Ignored Files and Directories

The project ignores several directories and files to keep the repository clean:

| Category | Ignored Items |
|----------|---------------|
| Dependencies | node_modules/ |
| Build Artifacts | .next/, out/, build/, dist/ |
| Environment | .env, .env*.local |
| Caches | .turbo/, .cursor/ |
| Testing | coverage/, test_docs/ |
| Temporary | llm_context/ |

Sources: [.gitignore]()

## Conclusion

The AI PDF chatbot's project structure follows a clean separation of concerns with a monorepo approach. The backend handles the AI and document processing logic using LangChain and LangGraph, while the frontend provides a user-friendly interface built with Next.js and modern UI components.

This architecture makes it easy to develop, test, and deploy each part of the system independently while maintaining a cohesive codebase.

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [backend/.env.example](backend/.env.example)
- [frontend/.env.example](frontend/.env.example)
- [turbo.json](turbo.json)

</details>



This page documents the environment variables, configuration files, and setup requirements needed to run the AI PDF Chatbot. It covers both frontend and backend configuration, explains key environment variables, and provides guidance on proper setup.

## Prerequisites

Before setting up the environment, ensure you have the following prerequisites installed and configured:

| Requirement | Version | Notes |
|-------------|---------|-------|
| Node.js | v18+ (v20 recommended) | Runtime environment for JavaScript |
| Yarn | Latest | Package manager (preferred over npm) |
| Supabase Project | N/A | For vector embeddings storage |
| OpenAI API Key | N/A | For LLM access |
| LangChain API Key | N/A | Optional but recommended for tracing |

Sources: [README.md:74-84]()

## Project Configuration Architecture

The project uses a monorepo structure managed with Turborepo, with separate environment configurations for the frontend and backend.

```mermaid
flowchart TD
    subgraph "Project Structure"
        Root["ai-pdf-chatbot-langchain"]
        Backend["Backend"]
        Frontend["Frontend"]
        TurboConfig["turbo.json"]
    end

    subgraph "Environment Files"
        BackendEnv[".env in backend/"]
        FrontendEnv[".env in frontend/"]
    end

    subgraph "External Services"
        OpenAI["OpenAI API"]
        Supabase["Supabase Vector DB"]
        LangSmith["LangSmith (optional)"]
    end

    Root --> Backend
    Root --> Frontend
    Root --> TurboConfig

    Backend --> BackendEnv
    Frontend --> FrontendEnv

    BackendEnv --> OpenAI
    BackendEnv --> Supabase
    BackendEnv --> LangSmith
    FrontendEnv --> LangSmith
```

Sources: [README.md:86-102](), [turbo.json:1-16]()

## Installation Process

1. Clone the repository:
   ```bash
   git clone https://github.com/mayooear/ai-pdf-chatbot-langchain.git
   cd ai-pdf-chatbot-langchain
   ```

2. Install dependencies (from the monorepo root):
   ```bash
   yarn install
   ```

3. Configure environment variables for both backend and frontend (instructions below)

Sources: [README.md:88-101]()

## Environment Variables Setup

Environment variables are managed separately for the frontend and backend components. Each component has its own `.env` file that you must create based on the provided `.env.example` files.

### Backend Environment Variables

Create a `.env` file in the backend directory:

```bash
cp backend/.env.example backend/.env
```

Then fill in the following variables:

| Variable | Purpose | Example |
|----------|---------|---------|
| `OPENAI_API_KEY` | API key for OpenAI models | sk-... |
| `SUPABASE_URL` | URL for your Supabase instance | https://[project-id].supabase.co |
| `SUPABASE_SERVICE_ROLE_KEY` | Service role key for Supabase | eyJh... |
| `LANGCHAIN_TRACING_V2` | Enable LangSmith tracing | true |
| `LANGCHAIN_API_KEY` | API key for LangSmith | ls_... |
| `LANGCHAIN_PROJECT` | Project name in LangSmith | ai-agent-pdf-chatbot |

Sources: [backend/.env.example:1-11](), [README.md:124-138]()

### Frontend Environment Variables

Create a `.env` file in the frontend directory:

```bash
cp frontend/.env.example frontend/.env
```

Then fill in the following variables:

| Variable | Purpose | Default/Example |
|----------|---------|---------|
| `NEXT_PUBLIC_LANGGRAPH_API_URL` | URL for LangGraph backend | http://localhost:2024 |
| `LANGCHAIN_API_KEY` | API key for LangSmith | ls_... |
| `LANGGRAPH_INGESTION_ASSISTANT_ID` | ID for document ingestion graph | ingestion_graph |
| `LANGGRAPH_RETRIEVAL_ASSISTANT_ID` | ID for retrieval graph | retrieval_graph |
| `LANGCHAIN_TRACING_V2` | Enable LangSmith tracing | true |
| `LANGCHAIN_PROJECT` | Project name in LangSmith | pdf-chatbot |

Sources: [frontend/.env.example:1-8](), [README.md:107-122]()

## Environment Variables Mapping to System Components

The following diagram illustrates how environment variables connect to different system components:

```mermaid
flowchart LR
    subgraph "Frontend Environment"
        NEXT_PUBLIC_LANGGRAPH_API_URL["NEXT_PUBLIC_LANGGRAPH_API_URL"]
        LANGGRAPH_INGESTION_ASSISTANT_ID["LANGGRAPH_INGESTION_ASSISTANT_ID"]
        LANGGRAPH_RETRIEVAL_ASSISTANT_ID["LANGGRAPH_RETRIEVAL_ASSISTANT_ID"]
        FE_LANGCHAIN_API_KEY["LANGCHAIN_API_KEY"]
        FE_LANGCHAIN_TRACING_V2["LANGCHAIN_TRACING_V2"]
        FE_LANGCHAIN_PROJECT["LANGCHAIN_PROJECT"]
    end

    subgraph "Backend Environment"
        OPENAI_API_KEY["OPENAI_API_KEY"]
        SUPABASE_URL["SUPABASE_URL"]
        SUPABASE_SERVICE_ROLE_KEY["SUPABASE_SERVICE_ROLE_KEY"]
        BE_LANGCHAIN_API_KEY["LANGCHAIN_API_KEY"]
        BE_LANGCHAIN_TRACING_V2["LANGCHAIN_TRACING_V2"]
        BE_LANGCHAIN_PROJECT["LANGCHAIN_PROJECT"]
    end

    subgraph "System Components"
        LangGraphBackend["LangGraph Backend Server"]
        IngestionGraph["ingestion_graph.ts"]
        RetrievalGraph["retrieval_graph.ts"]
        NextJSFrontend["Next.js Frontend"]
        OpenAIService["OpenAI LLM Service"]
        SupabaseVectorStore["Supabase Vector Store"]
        LangSmithTracing["LangSmith Tracing"]
    end

    NEXT_PUBLIC_LANGGRAPH_API_URL --> LangGraphBackend
    LANGGRAPH_INGESTION_ASSISTANT_ID --> IngestionGraph
    LANGGRAPH_RETRIEVAL_ASSISTANT_ID --> RetrievalGraph
    
    OPENAI_API_KEY --> OpenAIService
    SUPABASE_URL --> SupabaseVectorStore
    SUPABASE_SERVICE_ROLE_KEY --> SupabaseVectorStore
    
    FE_LANGCHAIN_API_KEY --> LangSmithTracing
    BE_LANGCHAIN_API_KEY --> LangSmithTracing
    FE_LANGCHAIN_TRACING_V2 --> LangSmithTracing
    BE_LANGCHAIN_TRACING_V2 --> LangSmithTracing
    FE_LANGCHAIN_PROJECT --> LangSmithTracing
    BE_LANGCHAIN_PROJECT --> LangSmithTracing
```

Sources: [README.md:140-150]()

## Supabase Vector Store Setup

For the vector database, you'll need to set up a Supabase project with the following:

1. Create a Supabase project at [https://supabase.com](https://supabase.com)
2. Set up a table named `documents` in your Supabase project
3. Create a function named `match_documents` for vector similarity search

Note: For detailed instructions on setting up the Supabase vector store configuration, refer to the [LangChain documentation](https://js.langchain.com/docs/integrations/vectorstores/supabase/).

You will need two key values from Supabase:
- `SUPABASE_URL`: Found in your project settings
- `SUPABASE_SERVICE_ROLE_KEY`: Found in the API section of your project settings

Sources: [README.md:77-84]()

## Running the Application

After setting up the environment, you can run the application components:

### Running the Backend

```bash
cd backend
yarn langgraph:dev
```

This starts a local LangGraph server on port 2024, which opens a UI for interacting with the LangGraph server.

### Running the Frontend

```bash
cd frontend
yarn dev
```

This starts a Next.js development server on port 3000, accessible at http://localhost:3000.

Sources: [README.md:154-192]()

## Troubleshooting Common Environment Issues

| Issue | Solution |
|-------|----------|
| `.env` Not Loaded | Make sure you've copied `.env.example` to `.env` in both backend and frontend directories. Restart the development server after making changes. |
| Supabase Vector Store Errors | Confirm your Supabase instance is properly configured with the `documents` table and `match_documents` function. |
| OpenAI API Errors | Verify your API key is correct and that you have sufficient quota. |
| LangGraph Not Running | Ensure Node.js version ≥ 18 and all dependencies are installed. |
| Network Errors | Verify the frontend `NEXT_PUBLIC_LANGGRAPH_API_URL` is pointing to the correct backend URL (default: http://localhost:2024). |

Sources: [README.md:254-270]()

## Global Dependencies and Build Configuration

The project uses Turborepo to manage the monorepo structure with the following configuration:

```mermaid
flowchart TD
    subgraph "turbo.json Configuration"
        GlobalDeps["Global Dependencies: **/.env"]
        Tasks["Tasks"]
    end

    subgraph "Build Tasks"
        BuildTask["build: Depends on ^build"]
        LintTask["lint: Depends on ^lint"]
        FormatTask["format: Depends on ^format"]
    end

    GlobalDeps --> BuildTask
    GlobalDeps --> LintTask
    GlobalDeps --> FormatTask
    
    Tasks --> BuildTask
    Tasks --> LintTask
    Tasks --> FormatTask
```

This configuration indicates that the build process depends on the environment variables being properly configured, and each task depends on the completion of the corresponding task in dependent packages.

Sources: [turbo.json:1-16]()

## Deployment Environment Considerations

When deploying to production environments, remember to:

1. Set up environment variables in your hosting platform
2. For backend: Deploy your LangGraph agent to a cloud service (see [LangGraph deployment guide](https://langchain-ai.github.io/langgraph/cloud/quick_start/?h=studio#deploy-to-langgraph-cloud))
3. For frontend: Deploy to any service supporting Next.js (Vercel, Netlify, etc.)
4. Update the `NEXT_PUBLIC_LANGGRAPH_API_URL` in the frontend environment to point to your deployed backend URL

Sources: [README.md:228-236]()

---

# Page: Architecture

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

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/src/shared/configuration.ts](backend/src/shared/configuration.ts)
- [backend/src/shared/retrieval.ts](backend/src/shared/retrieval.ts)
- [frontend/app/api/chat/route.ts](frontend/app/api/chat/route.ts)
- [frontend/app/api/ingest/route.ts](frontend/app/api/ingest/route.ts)

</details>



This document details the technical flow of data through the AI PDF chatbot system, from PDF upload to question answering. It covers how documents are processed, stored, retrieved, and used to generate responses.

## Purpose and Scope

This document focuses specifically on the data movement between system components. It examines how information passes from one part of the system to another during the two main workflows: document ingestion and question answering. For information about the overall architecture, see [Architecture](#2).

## Overview of Data Flow

The system implements two primary data flows:

1. **Document Ingestion Flow**: Processing PDFs into vector embeddings stored in Supabase
2. **Question Answering Flow**: Handling user queries, retrieving relevant documents, and generating responses

## 1. Document Ingestion Flow

The document ingestion process follows a clear path from PDF upload to vector database storage.

```mermaid
flowchart TD
    User["User"] -->|"1. Upload PDF files"| Frontend["Next.js Frontend"]
    Frontend -->|"2. POST form data"| IngestAPI["/api/ingest Route"]
    
    subgraph "PDF Processing"
        IngestAPI -->|"3. Validate files"| Validation["validateFiles()"]
        Validation -->|"4. Process each file"| PDFProcessor["processPDF()"]
        PDFProcessor -->|"5. Return Document[]"| Documents["LangChain Document Objects"]
    end
    
    subgraph "LangGraph Ingestion"
        IngestAPI -->|"6. Create thread"| ThreadCreation["langGraphServerClient.createThread()"]
        ThreadCreation -->|"7. Return thread_id"| IngestAPI
        IngestAPI -->|"8. Run ingestion graph"| GraphExecution["client.runs.wait()"]
        GraphExecution -->|"9. Process with config"| IngestionGraph["Ingestion Graph"]
    end
    
    subgraph "Database Storage"
        IngestionGraph -->|"10. Generate embeddings"| Embeddings["OpenAIEmbeddings"]
        Embeddings -->|"11. Store vectors"| VectorStore["SupabaseVectorStore"]
    end
    
    IngestionGraph -->|"12. Return result"| IngestAPI
    IngestAPI -->|"13. Return success & threadId"| Frontend
```

Sources:
- [frontend/app/api/ingest/route.ts:12-109]()
- [README.md:34-40]()

### Ingestion Process Details:

1. **File Upload**: The user uploads PDF files through the frontend UI
2. **API Request**: Files are sent to the `/api/ingest` route as form data
3. **Validation**: The API validates files for type (PDF), size (under 10MB), and count (max 5)
4. **PDF Processing**: Each valid file is processed using `processPDF()` to extract text and create `Document[]` objects
5. **Thread Creation**: A new LangGraph thread is created using `langGraphServerClient.createThread()`
6. **Graph Execution**: The ingestion graph is executed with the documents and configuration settings
7. **Embedding Generation**: The graph generates embeddings for the documents
8. **Vector Storage**: The embeddings are stored in the Supabase vector database
9. **Response**: Success status and thread ID are returned to the frontend

Sources:
- [frontend/app/api/ingest/route.ts:25-79]()
- [frontend/app/api/ingest/route.ts:81-97]()

## 2. Question Answering Flow

The question answering process handles user queries and generates responses using a sophisticated routing mechanism.

```mermaid
flowchart TD
    User["User"] -->|"1. Ask question"| Frontend["Next.js Frontend"]
    Frontend -->|"2. POST {message, threadId}"| ChatAPI["/api/chat Route"]
    
    subgraph "LangGraph Setup"
        ChatAPI -->|"3. Create server client"| ServerClient["createServerClient()"]
        ServerClient -->|"4. Return client"| ChatAPI
        ChatAPI -->|"5. Stream from graph"| StreamSetup["client.runs.stream()"]
        StreamSetup -->|"6. Process query"| RetrievalGraph["Retrieval Graph"]
    end
    
    subgraph "Query Processing"
        RetrievalGraph -->|"7. Check query type"| QueryRouter["Check Query Type Node"]
        
        QueryRouter -->|"route=direct"| DirectAnswer["Direct Answer Node"]
        
        QueryRouter -->|"route=retrieve"| RetrieveNode["Retrieve Documents Node"]
        RetrieveNode -->|"8. Get retriever"| RetrieverCreation["makeRetriever()"]
        RetrieverCreation -->|"9. Create retriever"| Retriever["VectorStoreRetriever"]
        
        Retriever -->|"10. Query with k=5"| VectorStore["SupabaseVectorStore"]
        VectorStore -->|"11. Return documents"| RetrieveNode
        
        RetrieveNode -->|"12. Generate response"| ResponseGen["Generate Response Node"]
        DirectAnswer -->|"Generate without context"| ResponseGen
    end
    
    ResponseGen -->|"13. Stream response"| StreamSetup
    StreamSetup -->|"14. Forward stream"| ChatAPI
    ChatAPI -->|"15. SSE stream response"| Frontend
    Frontend -->|"16. Display response"| User
```

Sources:
- [frontend/app/api/chat/route.ts:7-113]()
- [backend/src/shared/retrieval.ts:11-49]()
- [README.md:52-64]()

### Question Answering Details:

1. **Question Input**: User enters a question in the frontend chat interface
2. **API Request**: The message and thread ID are sent to the `/api/chat` route
3. **Client Creation**: A server client is created using `createServerClient()`
4. **Stream Setup**: A streaming connection is established using `client.runs.stream()` with the retrieval assistant ID
5. **Query Processing**: The retrieval graph receives and begins processing the query
6. **Query Routing**: The first node checks the query type and determines which path to take
7. **Document Retrieval**: If retrieval is needed, a vector store retriever is created using `makeRetriever()`
8. **Vector Search**: The retriever queries the Supabase vector store for the most relevant documents using configured k value
9. **Response Generation**: The appropriate node generates a response based on the routing decision
10. **Response Streaming**: The response is streamed back to the frontend via Server-Sent Events (SSE)
11. **Display**: The frontend renders the streaming response to the user, showing sources when available

Sources:
- [frontend/app/api/chat/route.ts:42-89]()
- [backend/src/shared/retrieval.ts:37-49]()

## 3. Retrieval Configuration and Data Flow

The system uses a configuration framework to control retrieval parameters.

```mermaid
classDiagram
    class BaseConfigurationAnnotation {
        +retrieverProvider: "supabase"
        +filterKwargs: Record~string, any~
        +k: number
    }
    
    class ensureBaseConfiguration {
        +function(config: RunnableConfig)
        +returns BaseConfigurationAnnotation.State
    }
    
    class makeRetriever {
        +function(config: RunnableConfig)
        +returns VectorStoreRetriever
    }
    
    class makeSupabaseRetriever {
        +function(configuration: BaseConfigurationAnnotation.State)
        +returns VectorStoreRetriever
    }
    
    class SupabaseVectorStore {
        +embeddings: OpenAIEmbeddings
        +client: SupabaseClient
        +tableName: "documents"
        +queryName: "match_documents"
        +asRetriever(options)
    }
    
    class ChatAPIRoute {
        +POST(request)
        +retrievalAssistantStreamConfig
    }
    
    class IngestAPIRoute {
        +POST(request)
        +indexConfig
    }
    
    makeRetriever --> ensureBaseConfiguration: "uses"
    makeRetriever --> makeSupabaseRetriever: "calls for supabase provider"
    makeSupabaseRetriever --> SupabaseVectorStore: "creates"
    ChatAPIRoute --> BaseConfigurationAnnotation: "configures via retrievalAssistantStreamConfig"
    IngestAPIRoute --> BaseConfigurationAnnotation: "configures via indexConfig"
```

Sources:
- [backend/src/shared/configuration.ts:15-51]()
- [backend/src/shared/retrieval.ts:11-49]()
- [frontend/app/api/chat/route.ts:50-54]()
- [frontend/app/api/ingest/route.ts:90-94]()

### How Configuration Controls Data Flow:

The configuration system determines how data flows through the retrieval process:

1. Frontend API routes specify configuration parameters like `k` (number of documents to retrieve)
2. `ensureBaseConfiguration()` ensures default values are applied if not explicitly provided
3. `makeRetriever()` creates the appropriate retriever based on configuration
4. The retriever uses the configuration to determine how many documents to fetch and what filters to apply

This configuration system allows for flexible customization of retrieval behavior without changing the core data flow.

Sources:
- [backend/src/shared/configuration.ts:40-51]()
- [backend/src/shared/retrieval.ts:37-49]()

## 4. Key Data Structures

The system passes several important data structures between components:

| Data Structure | Description | Where Created | Where Used |
|----------------|-------------|--------------|------------|
| `Document[]` | Array of LangChain Document objects containing text content and metadata | `processPDF()` in frontend | Sent to ingestion graph |
| `ThreadId` | Unique identifier for a LangGraph conversation thread | `langGraphServerClient.createThread()` | Used for chat continuity |
| `VectorStoreRetriever` | Object that queries vector database for relevant documents | `makeRetriever()` in backend | Used by retrieval graph |
| `BaseConfigurationAnnotation.State` | Configuration object with retrieval parameters | `ensureBaseConfiguration()` | Used throughout system |

Sources:
- [frontend/app/api/ingest/route.ts:63-72]()
- [frontend/app/api/ingest/route.ts:82-95]()
- [backend/src/shared/retrieval.ts:37-49]()
- [backend/src/shared/configuration.ts:15-51]()

## 5. End-to-End Data Flow Example

This diagram shows the complete data flow from document upload to question answering:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Next.js Frontend"
    participant IngestAPI as "/api/ingest Route"
    participant ChatAPI as "/api/chat Route"
    participant LangGraph as "LangGraph Backend"
    participant Supabase as "SupabaseVectorStore"
    
    User->>Frontend: Upload PDF file
    Frontend->>IngestAPI: POST form data with files
    IngestAPI->>IngestAPI: Process PDFs into Document[] objects
    IngestAPI->>LangGraph: Run ingestion_graph with documents
    LangGraph->>Supabase: Store document embeddings
    Supabase-->>LangGraph: Confirm storage
    LangGraph-->>IngestAPI: Return success
    IngestAPI-->>Frontend: Return threadId
    Frontend->>User: Show confirmation
    
    User->>Frontend: Ask question about PDF
    Frontend->>ChatAPI: POST {message, threadId}
    ChatAPI->>LangGraph: Stream retrieval_graph with query
    LangGraph->>LangGraph: Check query type
    LangGraph->>Supabase: Retrieve relevant documents (k=5)
    Supabase-->>LangGraph: Return matching documents
    LangGraph->>LangGraph: Generate response with context
    LangGraph-->>ChatAPI: Stream response chunks
    ChatAPI-->>Frontend: Forward SSE stream
    Frontend-->>User: Display streaming response with sources
```

Sources:
- [README.md:46-64]()
- [frontend/app/api/ingest/route.ts:12-109]()
- [frontend/app/api/chat/route.ts:7-113]()

## Summary

The data flow in this AI PDF chatbot follows two clear paths:

1. **Ingestion Path**: PDFs → Document Processing → Vector Embeddings → Supabase Storage
2. **Retrieval Path**: Query → Query Routing → Document Retrieval → Response Generation → Streaming Response

This architecture leverages LangGraph's state machine approach to orchestrate the workflow, using Supabase as the vector store and providing real-time streaming responses to the user.

---

# Page: Vector Database Integration

# Vector Database Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/__tests__/ingestion_graph/state.test.ts](backend/__tests__/ingestion_graph/state.test.ts)
- [backend/__tests__/retrieval_graph/integration.test.ts](backend/__tests__/retrieval_graph/integration.test.ts)
- [backend/ingest-demo.ipynb](backend/ingest-demo.ipynb)
- [backend/jest.config.js](backend/jest.config.js)
- [backend/src/retrieval_graph/state.ts](backend/src/retrieval_graph/state.ts)
- [backend/src/retrieval_graph/utils.ts](backend/src/retrieval_graph/utils.ts)
- [backend/src/sample_docs.json](backend/src/sample_docs.json)
- [backend/src/shared/configuration.ts](backend/src/shared/configuration.ts)
- [backend/src/shared/retrieval.ts](backend/src/shared/retrieval.ts)

</details>



This document explains how the system integrates with Supabase Vector Database to store and retrieve document embeddings. The vector database enables semantic search capabilities, allowing the chatbot to find relevant information from ingested PDF documents when answering user queries.

For information about the document ingestion process, see [Ingestion Graph](#4.2).
For information about the retrieval process, see [Retrieval Graph](#4.1).

## Architecture Overview

The vector database integration serves two primary functions in the AI PDF chatbot system:

1. **Document Storage**: Converting PDF text chunks into vector embeddings and storing them in Supabase
2. **Semantic Retrieval**: Finding the most relevant document chunks for user queries based on semantic similarity

### Vector Database in System Context

```mermaid
graph TD
    subgraph "Document Ingestion"
        PDF["PDF Document"] -->|"parse"| TextChunks["Text Chunks"]
        TextChunks -->|"embed"| Embeddings["Vector Embeddings"]
        Embeddings -->|"store"| VectorDB[("SupabaseVectorStore")]
    end
    
    subgraph "Document Retrieval"
        Query["User Query"] -->|"embed"| QueryVector["Query Vector"]
        QueryVector -->|"similarity search"| VectorDB
        VectorDB -->|"retrieve"| RelevantDocs["Relevant Documents"]
        RelevantDocs -->|"provide context"| LLM["Language Model"]
        LLM -->|"generate"| Answer["Answer"]
    end
```

Sources: backend/src/shared/retrieval.ts, backend/ingest-demo.ipynb

## Implementation Details

The system uses Supabase as the vector database provider, implemented through the `SupabaseVectorStore` class from LangChain's community vectorstores. The integration is primarily configured through the `makeSupabaseRetriever` and `makeRetriever` functions.

### Key Components

```mermaid
classDiagram
    class VectorStoreRetriever {
        +getRelevantDocuments(query: string): Document[]
    }
    
    class SupabaseVectorStore {
        +client: SupabaseClient
        +tableName: "documents"
        +queryName: "match_documents"
        +asRetriever(options): VectorStoreRetriever
        +similaritySearch(query: string, k: number): Document[]
    }
    
    class OpenAIEmbeddings {
        +model: "text-embedding-3-small"
    }
    
    class makeSupabaseRetriever {
        +configuration: BaseConfigurationAnnotation.State
        +return: VectorStoreRetriever
    }
    
    class makeRetriever {
        +config: RunnableConfig
        +return: VectorStoreRetriever
    }
    
    makeRetriever --> makeSupabaseRetriever: calls
    makeSupabaseRetriever --> OpenAIEmbeddings: creates
    makeSupabaseRetriever --> SupabaseVectorStore: creates
    SupabaseVectorStore --> VectorStoreRetriever: returns via asRetriever()
```

Sources: backend/src/shared/retrieval.ts:11-35, backend/src/shared/retrieval.ts:37-49

### Supabase Vector Store Setup

The `makeSupabaseRetriever` function creates and configures the vector store:

1. Initializes OpenAI embeddings (using "text-embedding-3-small" model)
2. Creates a Supabase client using environment variables
3. Configures the vector store with table name "documents" and query name "match_documents"
4. Returns a retriever with specified configuration parameters

```mermaid
flowchart TD
    Config["Configuration Object"] --> MakeRetriever["makeRetriever()"]
    MakeRetriever --> CheckProvider{"Check provider"}
    CheckProvider -->|"supabase"| CreateEmbeddings["Create OpenAIEmbeddings"]
    CheckProvider -->|"other"| Error["Throw Error"]
    CreateEmbeddings --> CreateClient["Create SupabaseClient"]
    CreateClient --> CreateVectorStore["Create SupabaseVectorStore"]
    CreateVectorStore --> ConfigureRetriever["Configure retriever with k & filters"]
    ConfigureRetriever --> Return["Return VectorStoreRetriever"]
```

Sources: backend/src/shared/retrieval.ts:11-35

## Configuration Options

The vector database integration is configured through the `BaseConfigurationAnnotation` in the configuration system.

### Environment Requirements

The Supabase integration requires the following environment variables:

| Variable | Description |
|----------|-------------|
| SUPABASE_URL | URL of the Supabase instance |
| SUPABASE_SERVICE_ROLE_KEY | Service role key for Supabase authentication |

Sources: backend/src/shared/retrieval.ts:14-18

### Retriever Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| retrieverProvider | Vector store provider to use | 'supabase' |
| k | Number of documents to retrieve | 5 |
| filterKwargs | Additional filtering criteria for document retrieval | {} |

Sources: backend/src/shared/configuration.ts:15-32, backend/src/shared/configuration.ts:40-51

## Document Structure and Storage

Documents are stored in the Supabase vector database with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Unique identifier for the document chunk |
| content | Text | The text content extracted from the PDF |
| embedding | Vector | Vector representation generated by OpenAI |
| metadata | JSON | Additional information including source, page number, etc. |

The retrieved documents are added to the `documents` property in the `AgentStateAnnotation` which is used during the retrieval process:

```mermaid
classDiagram
    class Document {
        +pageContent: string
        +metadata: Record~string, any~
        +id: string
    }
    
    class AgentStateAnnotation {
        +query: string
        +route: string
        +documents: Document[]
        +messages: any[]
    }
    
    AgentStateAnnotation o-- Document: contains
```

Sources: backend/src/retrieval_graph/state.ts:1-26, backend/ingest-demo.ipynb:87-106

## Retrieval Process

When a user asks a question, the system performs these steps to retrieve relevant documents:

1. Converts the query into a vector embedding
2. Performs a similarity search in the Supabase vector store
3. Returns the most semantically similar documents

```mermaid
sequenceDiagram
    participant User
    participant RetrievalGraph as "Retrieval Graph"
    participant Retriever as "makeRetriever()"
    participant Supabase as "SupabaseVectorStore"
    participant LLM as "Language Model"
    
    User->>RetrievalGraph: Query: "What is discussed in the document?"
    RetrievalGraph->>Retriever: Create retriever with configuration
    Retriever->>Supabase: Configure vector store retriever
    RetrievalGraph->>Supabase: similaritySearch(query, k)
    Note over Supabase: Query converted to embedding
    Supabase-->>RetrievalGraph: Return k most relevant Documents
    RetrievalGraph->>RetrievalGraph: Store documents in state
    RetrievalGraph->>LLM: Generate answer with document context
    LLM-->>User: Response with source citations
```

Sources: backend/__tests__/retrieval_graph/integration.test.ts:145-228, backend/ingest-demo.ipynb:466-468

## Usage Examples

### Creating and Using a Retriever

```typescript
// Create a retriever with specific configuration
const retriever = await makeRetriever({
  configurable: {
    retrieverProvider: 'supabase',
    k: 5,
    filterKwargs: { source: 'example.pdf' }
  }
});

// Retrieve relevant documents for a query
const documents = await retriever.getRelevantDocuments("What is the main topic?");
```

Sources: backend/ingest-demo.ipynb:533-561

### Searching for Similar Documents

```typescript
// Perform a similarity search directly with the vector store
const similarDocuments = await vectorStore.similaritySearch("risk factors");
```

Sources: backend/ingest-demo.ipynb:466-468

## Testing and Verification

The integration tests demonstrate complete workflows with the vector database:

1. Setting up test documents with known content
2. Storing documents in the Supabase vector database
3. Performing retrieval and validating search results
4. Cleaning up test data after tests complete

Test setup requirements:

```javascript
const requiredEnvVars = {
  OPENAI_API_KEY: process.env.OPENAI_API_KEY,
  SUPABASE_URL: process.env.SUPABASE_URL,
  SUPABASE_SERVICE_ROLE_KEY: process.env.SUPABASE_SERVICE_ROLE_KEY,
};
```

Sources: backend/__tests__/retrieval_graph/integration.test.ts:27-50, backend/__tests__/retrieval_graph/integration.test.ts:93-106

## Best Practices

1. **Proper Document Structuring**: Ensure documents have unique IDs and metadata for effective filtering
2. **Embedding Model Selection**: The system uses OpenAI's "text-embedding-3-small" model for optimal performance
3. **Retrieval Parameter Tuning**: Adjust the `k` parameter based on the application needs
4. **Document Cleanup**: Implement proper document cleanup processes to manage storage efficiently

The vector database integration is a critical component that enables the AI PDF chatbot to retrieve relevant context from documents, allowing it to provide accurate and contextual responses to user queries.

---

# Page: Frontend

# Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/app/page.tsx](frontend/app/page.tsx)
- [frontend/constants/graphConfigs.ts](frontend/constants/graphConfigs.ts)
- [frontend/package.json](frontend/package.json)
- [frontend/types/graphTypes.ts](frontend/types/graphTypes.ts)

</details>



This document provides an overview of the frontend architecture for the AI PDF chatbot. The frontend consists of a Next.js application that enables users to interact with the AI, upload and manage PDF documents, send queries, and view streamed responses. For information about the backend processing of queries and documents, see [Backend](#4).

## Architecture Overview

The frontend is built using Next.js with React for UI components and state management. It communicates with the backend via API routes and receives streaming responses through Server-Sent Events (SSE).

```mermaid
flowchart TD
    subgraph "Frontend Components"
        HomePage["Home Component (page.tsx)"]
        ChatMsg["ChatMessage Component"]
        FilePreview["FilePreview Component"]
        ExamplePrompts["ExamplePrompts Component"]
    end
    
    User["User"] -->|"Interacts with"| HomePage
    HomePage -->|"Renders"| ChatMsg
    HomePage -->|"Renders"| FilePreview
    HomePage -->|"Renders"| ExamplePrompts
    
    HomePage -->|"Uploads PDFs"| IngestAPI["/api/ingest API Route"]
    HomePage -->|"Sends Messages"| ChatAPI["/api/chat API Route"]
    
    IngestAPI -->|"Processes PDFs"| Backend["LangGraph Backend"]
    ChatAPI -->|"Streams Responses"| HomePage
    
    Backend -->|"Creates"| Thread["LangGraph Thread"]
    Backend -->|"Accesses"| VectorDB["Supabase Vector Store"]
    
    Thread -->|"Associated with"| HomePage
```

Sources: [frontend/app/page.tsx:1-367]()

## Key Components

### Main Page Component

The main component (`Home`) in `page.tsx` serves as the application entry point and contains:

1. Thread management (creation and storage)
2. File upload and management
3. Message handling (sending, receiving, and displaying)
4. UI rendering and interaction handling

```mermaid
componentDiagram
    component "Home Component" {
        component "Thread Management" {
            useEffect - "Creates LangGraph thread on mount"
            threadId - "State variable storing thread ID"
        }
        component "File Management" {
            handleFileUpload - "Uploads PDFs to backend"
            handleRemoveFile - "Removes uploaded files"
            files - "State variable storing file list"
        }
        component "Message Handling" {
            handleSubmit - "Sends messages to backend"
            messages - "State variable storing chat history"
            processSSE - "Processes streaming responses"
        }
        component "UI Components" {
            ChatMessage - "Displays individual messages"
            FilePreview - "Shows uploaded files"
            ExamplePrompts - "Provides example queries"
        }
    }
```

Sources: [frontend/app/page.tsx:21-367]()

### State Management

The frontend uses React's useState hook to manage several key state variables:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `messages` | Array | Stores chat history between user and assistant |
| `input` | String | Manages the current user input value |
| `files` | Array | Tracks uploaded PDF files |
| `isUploading` | Boolean | Indicates when files are being uploaded |
| `isLoading` | Boolean | Shows when a message is being processed |
| `threadId` | String | Stores the LangGraph thread identifier |

Additionally, several useRef hooks track:
- `fileInputRef`: Reference to the file input element
- `abortControllerRef`: Controls aborting in-progress requests
- `messagesEndRef`: Used for auto-scrolling to the latest message
- `lastRetrievedDocsRef`: Stores retrieved document references

Sources: [frontend/app/page.tsx:22-38]()

## Data Flow

The frontend handles two primary flows: document ingestion and chat interaction.

### Document Ingestion Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend as Home Component
    participant API as /api/ingest
    participant Backend as LangGraph Backend
    
    User->>Frontend: Select PDF file(s)
    Frontend->>Frontend: handleFileUpload()
    Frontend->>Frontend: Set isUploading = true
    Frontend->>API: POST FormData with files
    API->>Backend: Process documents
    Backend->>Backend: Extract text & generate embeddings
    Backend->>Backend: Store in Supabase vector store
    API->>Frontend: Response (success/error)
    Frontend->>Frontend: Update files state
    Frontend->>Frontend: Display toast notification
    Frontend->>Frontend: Set isUploading = false
    Frontend->>User: Show file preview(s)
```

Sources: [frontend/app/page.tsx:204-258]()

### Chat Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend as Home Component
    participant API as /api/chat
    participant Backend as LangGraph Backend
    
    User->>Frontend: Enter message
    Frontend->>Frontend: handleSubmit()
    Frontend->>Frontend: Update messages state with user message
    Frontend->>Frontend: Add empty assistant message
    Frontend->>Frontend: Set isLoading = true
    Frontend->>API: POST message and threadId
    API->>Backend: Process query
    Backend->>Backend: Determine query type
    Backend->>Backend: Retrieve relevant documents (if needed)
    Backend->>API: Stream response chunks
    API->>Frontend: SSE events with partial responses
    Frontend->>Frontend: Process SSE events
    Frontend->>Frontend: Update assistant message content
    Frontend->>Frontend: Update source documents (if any)
    API->>Frontend: Complete response
    Frontend->>Frontend: Set isLoading = false
    Frontend->>User: Display complete message with sources
```

Sources: [frontend/app/page.tsx:68-202]()

## UI Components

### Chat Interface

The chat interface consists of:

1. Message history displaying both user and assistant messages
2. Input form with text input and send button
3. File upload button and area
4. Example prompts (when no messages exist)

When the chat is empty, example prompts are displayed to help users get started. Once messages exist, the chat history is shown with a fixed input area at the bottom.

Sources: [frontend/app/page.tsx:269-366]()

### Chat Messages

Each message in the chat history is rendered using the `ChatMessage` component, which displays:

- User messages (right-aligned)
- Assistant messages (left-aligned)
- Source document information for assistant messages (when available)

Sources: [frontend/app/page.tsx:290-295]()

### File Management

The file management UI includes:

- File upload button (paperclip icon)
- File input (hidden, triggered by button click)
- File preview grid displaying uploaded PDFs
- Remove functionality for each file preview

Sources: [frontend/app/page.tsx:300-310](), [frontend/app/page.tsx:314-337]()

## API Integration

The frontend communicates with the backend through two main API routes:

### /api/ingest

This route handles document ingestion:

1. Receives PDF files as FormData
2. Validates file types (PDF only)
3. Processes documents through the LangGraph ingestion pipeline
4. Returns success/error response

Sources: [frontend/app/page.tsx:227-230]()

### /api/chat

This route handles chat interactions:

1. Receives message text and thread ID
2. Processes the query through the LangGraph retrieval pipeline
3. Streams response using Server-Sent Events
4. Provides document sources when relevant

The frontend processes the SSE stream to:
- Update the assistant's message in real-time
- Display source document information
- Handle errors and edge cases

Sources: [frontend/app/page.tsx:91-101](), [frontend/app/page.tsx:107-182]()

## Configuration

The frontend uses configuration objects to set parameters for the retrieval and ingestion processes:

```typescript
// Retrieval Assistant Configuration
export const retrievalAssistantStreamConfig: StreamConfigurables = {
  queryModel: 'openai/gpt-4o-mini',
  retrieverProvider: 'supabase',
  k: 5,
};

// Indexing/Ingestion Configuration
export const indexConfig: IndexConfigurables = {
  useSampleDocs: false,
  retrieverProvider: 'supabase',
};
```

These configurations define:
- Language model to use for queries
- Retrieval provider (Supabase)
- Number of documents to retrieve (k=5)
- Whether to use sample documents

Sources: [frontend/constants/graphConfigs.ts:6-18]()

## Data Types

The frontend uses TypeScript types to define the structure of data passed between frontend and backend:

| Type | Purpose |
|------|---------|
| `AgentState` | Represents the state of the retrieval graph/agent |
| `PDFDocument` | Defines the structure of processed PDF documents with metadata |
| `BaseConfiguration` | Base configuration options for retrieval |
| `AgentConfiguration` | Configuration for the retrieval agent |
| `IndexConfiguration` | Configuration for document indexing |

Sources: [frontend/types/graphTypes.ts:6-99]()

## Dependencies

The frontend relies on several key dependencies:

- **Next.js**: React framework for the application
- **React**: UI library for component-based development
- **Tailwind CSS**: Utility-first CSS framework for styling
- **LangChain SDK**: JavaScript client for LangChain functionality
- **LangGraph SDK**: Client for LangGraph thread management
- **Radix UI**: Headless UI components for accessible interfaces

Sources: [frontend/package.json:14-71]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/app/layout.tsx](frontend/app/layout.tsx)
- [frontend/app/page.tsx](frontend/app/page.tsx)
- [frontend/components/chat-message.tsx](frontend/components/chat-message.tsx)
- [frontend/components/ui/toaster.tsx](frontend/components/ui/toaster.tsx)
- [frontend/hooks/use-toast.ts](frontend/hooks/use-toast.ts)
- [frontend/lib/utils.ts](frontend/lib/utils.ts)
- [frontend/tailwind.config.ts](frontend/tailwind.config.ts)

</details>



This document provides a detailed overview of the chat interface component in the AI PDF Chatbot system. The chat interface is the primary user-facing component that allows users to upload PDF documents, ask questions about them, and view AI-generated responses with source citations. This page focuses specifically on the frontend implementation of the chat experience.

For information about the API routes that support this interface, see [API Routes](#3.2). For details on the backend retrieval system, see [Retrieval Graph](#4.1).

## Interface Components and Layout

The chat interface is implemented as a Next.js component that serves as the main application page. It provides a conversational UI where users can interact with the AI system and upload documents for analysis.

### Layout Diagram

```mermaid
flowchart TD
    subgraph "Chat Interface"
        UI["Main UI Container"]
        UI --> WelcomeState["Welcome State\n(Empty Chat)"]
        UI --> MessageState["Message State\n(Active Chat)"]
        
        WelcomeState --> ExamplePrompts["Example Prompts"]
        MessageState --> MessageHistory["Message History Container"]
        MessageHistory --> UserMessages["User Messages"]
        MessageHistory --> AIMessages["AI Messages"]
        
        UI --> InputArea["Input Area"]
        InputArea --> FileUpload["File Upload Button"]
        InputArea --> TextInput["Message Input Field"]
        InputArea --> SendButton["Send Button"]
        
        AIMessages --> SourceCitations["Source Citations"]
    end
    
    subgraph "External Components"
        Toast["Toast Notifications"]
        FilePreview["File Preview Cards"]
    end
    
    FileUpload --> FilePreview
    UI --> Toast
```

Sources: [frontend/app/page.tsx:269-366](), [frontend/components/chat-message.tsx:41-104]()

## Core Components

The chat interface consists of several key components that work together to create the user experience:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Message History | Displays conversation history | Renders an array of `ChatMessage` components |
| Example Prompts | Suggests initial prompts for new users | Shows only when chat is empty |
| File Upload | Handles PDF document uploads | Includes file validation and progress feedback |
| Input Field | Captures user text input | Disables during loading/processing states |
| Send Button | Submits user messages | Shows loading indicator during response generation |
| Source Citations | Displays document sources for AI answers | Expandable accordion with document metadata |

Sources: [frontend/app/page.tsx:21-39](), [frontend/components/chat-message.tsx:13-19]()

## Message Handling Flow

The chat interface implements a bidirectional message flow with streaming responses from the AI system.

### Message Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant UI as "Chat Interface"
    participant ChatAPI as "/api/chat API Route"
    participant LangGraph as "LangGraph Backend"
    
    User->>UI: Type message
    User->>UI: Click send
    Note over UI: Add message to state
    Note over UI: Add empty assistant message
    UI->>ChatAPI: POST message & threadId
    
    activate ChatAPI
    ChatAPI->>LangGraph: Run retrieval graph
    
    LangGraph-->>ChatAPI: Stream partial responses
    ChatAPI-->>UI: SSE event: messages/partial
    Note over UI: Update assistant message content
    
    LangGraph-->>ChatAPI: Document updates
    ChatAPI-->>UI: SSE event: updates
    Note over UI: Store document sources
    
    LangGraph-->>ChatAPI: Complete response
    deactivate ChatAPI
    
    Note over UI: Show sources accordion
    User->>UI: Expand sources
    Note over UI: Display document metadata
```

Sources: [frontend/app/page.tsx:68-202](), [frontend/components/chat-message.tsx:70-99]()

## State Management

The chat interface manages several key state variables to handle the chat flow:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `messages` | Array | Stores conversation history with role, content and sources |
| `input` | String | Manages the text input field value |
| `files` | Array | Tracks uploaded PDF files |
| `isUploading` | Boolean | Controls upload loading state |
| `isLoading` | Boolean | Controls message sending loading state |
| `threadId` | String | Stores the LangGraph thread ID |
| `lastRetrievedDocsRef` | Ref | Keeps track of most recent retrieved documents |

Sources: [frontend/app/page.tsx:23-38]()

## File Upload Functionality

The interface allows users to upload PDF documents that are then processed by the system for later retrieval.

### File Upload Flow

```mermaid
flowchart TD
    Start["User clicks upload button"] --> SelectFiles["User selects PDF files"]
    SelectFiles --> Validation["Validate file types (PDF only)"]
    
    Validation -- Valid --> ShowUploadingState["Show uploading state"]
    Validation -- Invalid --> ShowErrorToast["Show error toast notification"]
    
    ShowUploadingState --> CallIngestAPI["POST to /api/ingest with FormData"]
    
    CallIngestAPI -- Success --> UpdateFileState["Update files state"]
    CallIngestAPI -- Success --> ShowSuccessToast["Show success notification"]
    CallIngestAPI -- Failure --> ShowErrorToast
    
    UpdateFileState --> DisplayFilePreviews["Display file preview cards"]
    DisplayFilePreviews --> AllowRemoval["Allow file removal"]
```

Sources: [frontend/app/page.tsx:204-267]()

## Streaming Response Handling

The chat interface uses Server-Sent Events (SSE) to handle streaming responses from the backend.

### SSE Processing Logic

1. The interface sends a message to the `/api/chat` endpoint
2. It sets up an event stream reader using the Fetch API
3. It processes two types of SSE events:
   - `messages/partial`: Contains partial AI response content
   - `updates`: Contains document retrieval information
4. For each response chunk, it updates the UI in real-time
5. When document sources are included, they're stored and made available for display

Sources: [frontend/app/page.tsx:107-182]()

## UI Component Architecture

The chat interface is built using several reusable components:

```mermaid
componentDiagram
    component "page.tsx" {
        [Main Page Component]
    }
    
    component "ChatMessage" {
        [Message Display]
        [Loading Animation]
        [Copy Button]
        [Sources Accordion]
    }
    
    component "FilePreview" {
        [File Card]
        [Remove Button]
    }
    
    component "Toast System" {
        [Toast Provider]
        [Toast Display]
        [Toast Hook]
    }
    
    component "UI Components" {
        [Button]
        [Input]
        [Card]
        [Accordion]
    }
    
    [Main Page Component] --> [ChatMessage]
    [Main Page Component] --> [FilePreview]
    [Main Page Component] --> [Toast Hook]
    [Main Page Component] --> [Button]
    [Main Page Component] --> [Input]
    
    [ChatMessage] --> [Card]
    [ChatMessage] --> [Accordion]
    [ChatMessage] --> [Button]
    
    [Toast Hook] --> [Toast Provider]
    [Toast Provider] --> [Toast Display]
```

Sources: [frontend/app/page.tsx:4-19](), [frontend/components/chat-message.tsx:1-12](), [frontend/app/layout.tsx:3-26]()

## Error Handling and User Feedback

The interface implements comprehensive error handling with visual feedback:

1. **Toast Notifications**: Used to display success and error messages
   - File upload success/failure
   - API connection errors
   - PDF validation errors

2. **Loading States**:
   - Upload button shows spinner during file uploads
   - Send button shows spinner during message processing
   - Assistant message shows animated dots during response generation

3. **Abort Controller**: Allows cancellation of in-progress requests if a new message is sent

Sources: [frontend/app/page.tsx:84-201](), [frontend/components/chat-message.tsx:46-51](), [frontend/hooks/use-toast.ts:1-193]()

## Technical Implementation Details

### Thread Management

The chat interface creates a LangGraph thread when initialized and uses this thread ID for all subsequent API calls, ensuring conversation continuity.

```typescript
// Creates a thread on component mount
useEffect(() => {
  const initThread = async () => {
    if (threadId) return;
    try {
      const thread = await client.createThread();
      setThreadId(thread.thread_id);
    } catch (error) {
      // Error handling...
    }
  };
  initThread();
}, []);
```

Sources: [frontend/app/page.tsx:40-62]()

### Document Source Display

The interface displays source documents used by the AI to generate responses:

1. Sources are stored with each assistant message
2. An expandable accordion shows source metadata (filename, page number)
3. Sources are displayed as cards with hover effects for better visual feedback

Sources: [frontend/components/chat-message.tsx:70-99]()

### Responsive Design

The chat interface uses Tailwind CSS for responsive design and adapts to different screen sizes:

- Fixed position input area that stays at the bottom of the screen
- Grid layout for file previews that changes based on screen width
- Maximum width container for optimal readability
- Flexible message bubbles with different styling for user and assistant messages

Sources: [frontend/app/page.tsx:270-366](), [frontend/components/chat-message.tsx:41-104](), [frontend/tailwind.config.ts:1-77]()

## Integration with Backend Systems

The chat interface interacts with two main backend systems:

1. **Document Ingestion System**: For processing and embedding PDF files
2. **Retrieval System**: For answering questions with context from uploaded documents

These interactions happen through the Next.js API routes, which serve as the bridge between the frontend interface and the LangGraph backend.

Sources: [frontend/app/page.tsx:91-101](), [frontend/app/page.tsx:227-229]()

---

# Page: API Routes

# API Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/app/api/chat/route.ts](frontend/app/api/chat/route.ts)
- [frontend/app/api/ingest/route.ts](frontend/app/api/ingest/route.ts)
- [frontend/components/file-preview.tsx](frontend/components/file-preview.tsx)
- [frontend/jest.config.js](frontend/jest.config.js)
- [frontend/lib/langgraph-base.ts](frontend/lib/langgraph-base.ts)
- [frontend/lib/langgraph-client.ts](frontend/lib/langgraph-client.ts)
- [frontend/lib/langgraph-server.ts](frontend/lib/langgraph-server.ts)

</details>



This page documents the frontend API routes that serve as the interface between the chat UI and the backend LangGraph system in the AI PDF chatbot. The API routes handle chat message processing and document ingestion, serving as critical middleware components in the application's architecture.

For information about the Chat Interface that uses these routes, see [Chat Interface](#3.1). For details on the backend LangGraph components these routes communicate with, see [Retrieval Graph](#4.1) and [Ingestion Graph](#4.2).

## Overview

The frontend application exposes two main API routes:

1. `/api/chat` - Handles user message processing and streaming responses
2. `/api/ingest` - Manages PDF file uploads and document processing

These routes utilize Next.js Edge Runtime and connect to the LangGraph backend using the server client.

```mermaid
flowchart TD
    subgraph "Frontend API Routes"
        ChatRoute["api/chat route"]
        IngestRoute["api/ingest route"]
    end

    subgraph "Frontend UI"
        ChatUI["Chat Interface"]
    end

    subgraph "Backend Graphs"
        RetrievalGraph["Retrieval Graph"]
        IngestionGraph["Ingestion Graph"]
    end

    subgraph "Server Components"
        LangGraphServer["LangGraphBase Client"]
    end

    ChatUI -->|"POST /api/chat"| ChatRoute
    ChatUI -->|"POST /api/ingest"| IngestRoute
    
    ChatRoute -->|"createServerClient()"| LangGraphServer
    IngestRoute -->|"createServerClient()"| LangGraphServer
    
    LangGraphServer -->|"runs.stream()"| RetrievalGraph
    LangGraphServer -->|"runs.wait()"| IngestionGraph
    
    ChatRoute -->|"SSE Response"| ChatUI
    IngestRoute -->|"JSON Response"| ChatUI
```

Sources:
- [frontend/app/api/chat/route.ts:1-113]()
- [frontend/app/api/ingest/route.ts:1-109]()
- [frontend/lib/langgraph-server.ts:1-38]()

## LangGraph Server Integration

Both API routes rely on a common server-side client for communicating with the LangGraph backend.

### Server Client Creation

The `createServerClient` function creates a singleton instance of the LangGraph client used by API routes.

```mermaid
classDiagram
    class LangGraphBase {
        client: Client
        createThread()
        getThread()
        searchThreads()
        getThreadState()
        updateThreadState()
        deleteThread()
        getThreadHistory()
        isThreadInterrupted()
        getThreadInterrupts()
        resumeThread()
    }
    
    class langGraphServerClient {
        <<singleton>>
    }
    
    class createServerClient {
        <<function>>
        Returns LangGraphBase
    }
    
    createServerClient --> LangGraphBase : creates
    langGraphServerClient --> createServerClient : uses
    
    note for LangGraphBase "Base class providing\nthread management\nand LangGraph operations"
```

Sources:
- [frontend/lib/langgraph-server.ts:4-37]()
- [frontend/lib/langgraph-base.ts:8-120]()

## Chat API Route

The `/api/chat` route handles user messages and streams responses from the retrieval assistant.

### Request Format

```json
{
  "message": "User's question text",
  "threadId": "LangGraph thread ID from previous interactions"
}
```

### Route Implementation

The chat route:
1. Validates the incoming message and threadId
2. Verifies environment configuration
3. Creates a server client instance
4. Streams responses from the retrieval assistant
5. Returns a Server-Sent Events (SSE) stream

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant ChatRoute as "/api/chat Route"
    participant ServerClient as "LangGraphBase Client"
    participant RetrievalGraph as "Retrieval Assistant Graph"
    
    Client->>ChatRoute: POST {message, threadId}
    Note over ChatRoute: Validate inputs
    
    ChatRoute->>ServerClient: createServerClient()
    ChatRoute->>ServerClient: client.runs.stream(threadId, assistantId, params)
    ServerClient->>RetrievalGraph: Stream request
    
    RetrievalGraph-->>ServerClient: Stream chunks
    
    loop For each chunk
        ServerClient-->>ChatRoute: Forward chunk
        ChatRoute-->>Client: Send SSE event
    end
    
    Note over Client: Process and display response
```

Sources:
- [frontend/app/api/chat/route.ts:7-113]()
- [frontend/app/api/chat/route.ts:44-56]()
- [frontend/app/api/chat/route.ts:59-90]()

### Error Handling

The chat route implements multiple layers of error handling:

| Error Type | HTTP Status | Response |
| --- | --- | --- |
| Missing message | 400 | `{ error: 'Message is required' }` |
| Missing threadId | 400 | `{ error: 'Thread ID is required' }` |
| Missing environment variable | 500 | `{ error: 'LANGGRAPH_RETRIEVAL_ASSISTANT_ID is not set' }` |
| Stream initialization error | 500 | `{ error: 'Internal server error' }` |
| JSON parsing error | 500 | `{ error: 'Internal server error' }` |
| Streaming error | SSE event | `{ error: 'Streaming error occurred' }` |

Sources:
- [frontend/app/api/chat/route.ts:11-29]()
- [frontend/app/api/chat/route.ts:31-38]()
- [frontend/app/api/chat/route.ts:70-76]()
- [frontend/app/api/chat/route.ts:91-111]()

## Ingest API Route

The `/api/ingest` route handles PDF file uploads, processes them into documents, and sends them to the ingestion graph.

### Route Implementation

The ingest route:
1. Validates environment configuration
2. Parses the uploaded form data for files
3. Validates file count, types, and sizes
4. Processes PDFs into document objects
5. Creates a new thread and runs the ingestion graph
6. Returns the thread ID for future chat interactions

```mermaid
flowchart TD
    Start["POST /api/ingest"] --> EnvCheck{"Check LANGGRAPH_INGESTION_ASSISTANT_ID"}
    EnvCheck -->|"Missing"| Error1["500: Environment Error"]
    EnvCheck -->|"Present"| ParseForm["Parse Form Data"]
    
    ParseForm --> FileCheck{"Files Present?"}
    FileCheck -->|"No"| Error2["400: No files provided"]
    FileCheck -->|"Yes"| CountCheck{"File Count <= 5?"}
    
    CountCheck -->|"No"| Error3["400: Too many files"]
    CountCheck -->|"Yes"| TypeCheck{"Valid File Types & Sizes?"}
    
    TypeCheck -->|"No"| Error4["400: Invalid files"]
    TypeCheck -->|"Yes"| ProcessPDFs["Process PDFs into Documents"]
    
    ProcessPDFs --> DocsCheck{"Documents Extracted?"}
    DocsCheck -->|"No"| Error5["500: No valid documents"]
    DocsCheck -->|"Yes"| CreateThread["Create LangGraph Thread"]
    
    CreateThread --> RunIngestion["Run Ingestion Graph"]
    RunIngestion --> ReturnSuccess["Return Thread ID"]
```

Sources:
- [frontend/app/api/ingest/route.ts:12-109]()
- [frontend/app/api/ingest/route.ts:14-22]()
- [frontend/app/api/ingest/route.ts:24-60]()
- [frontend/app/api/ingest/route.ts:62-79]()
- [frontend/app/api/ingest/route.ts:81-101]()

### File Validation

The ingest route implements several validation checks:

| Validation | Criteria | Error Response |
| --- | --- | --- |
| File presence | At least one file required | `{ error: 'No files provided' }` |
| File count | Maximum 5 files | `{ error: 'Too many files. Maximum 5 files allowed.' }` |
| File type | Only PDFs (`application/pdf`) | `{ error: 'Only PDF files are allowed...' }` |
| File size | Maximum 10MB per file | `{ error: 'Only PDF files are allowed and file size must be less than 10MB' }` |
| Document extraction | At least one valid document | `{ error: 'No valid documents extracted from uploaded files' }` |

Sources:
- [frontend/app/api/ingest/route.ts:9-10]()
- [frontend/app/api/ingest/route.ts:33-60]()
- [frontend/app/api/ingest/route.ts:74-79]()

### PDF Processing

The ingest route converts PDF files into document objects using the `processPDF` function:

```mermaid
sequenceDiagram
    participant IngestRoute as "/api/ingest Route"
    participant PDFProcessor as "processPDF Function"
    participant LangGraphClient as "langGraphServerClient"
    participant IngestionGraph as "Ingestion Graph"
    
    IngestRoute->>IngestRoute: Validate files
    
    loop For each file
        IngestRoute->>PDFProcessor: processPDF(file)
        PDFProcessor-->>IngestRoute: Return Document[]
    end
    
    IngestRoute->>LangGraphClient: createThread()
    LangGraphClient-->>IngestRoute: thread
    
    IngestRoute->>LangGraphClient: client.runs.wait(threadId, "ingestion_graph", params)
    LangGraphClient->>IngestionGraph: Run ingestion
    IngestionGraph-->>LangGraphClient: Process complete
    LangGraphClient-->>IngestRoute: Ingestion result
    
    IngestRoute-->>Client: {message: "Documents ingested successfully", threadId: thread.thread_id}
```

Sources:
- [frontend/app/api/ingest/route.ts:62-79]()
- [frontend/app/api/ingest/route.ts:81-101]()

## API Route Configuration

Both API routes leverage Next.js configurations and environment variables for proper functionality.

### Edge Runtime

The chat route is configured to use the Edge Runtime for improved performance and streaming capabilities:

```typescript
export const runtime = 'edge';
```

Sources:
- [frontend/app/api/chat/route.ts:5]()

### Environment Variables

The API routes rely on several environment variables:

| Variable | Used By | Purpose |
| --- | --- | --- |
| `LANGGRAPH_RETRIEVAL_ASSISTANT_ID` | `/api/chat` | Identifies the retrieval assistant graph |
| `LANGGRAPH_INGESTION_ASSISTANT_ID` | `/api/ingest` | Identifies the ingestion assistant graph |
| `NEXT_PUBLIC_LANGGRAPH_API_URL` | Server Client | LangGraph API endpoint |
| `LANGCHAIN_API_KEY` | Server Client | Authentication for LangGraph API |

Sources:
- [frontend/app/api/chat/route.ts:31-38]()
- [frontend/app/api/ingest/route.ts:14-22]()
- [frontend/lib/langgraph-server.ts:16-22]()

## Data Flow Between Components

The API routes act as intermediaries between the frontend UI and the backend LangGraph system.

```mermaid
flowchart LR
    subgraph "Frontend UI"
        ChatInterface["Chat Interface Component"]
        FileUpload["File Upload Component"]
    end
    
    subgraph "API Routes"
        ChatRoute["/api/chat Route"]
        IngestRoute["/api/ingest Route"]
    end
    
    subgraph "Backend Services"
        LangGraphBase["LangGraphBase Client"]
        RetrievalAssistant["Retrieval Assistant Graph"]
        IngestionAssistant["Ingestion Assistant Graph"]
    end
    
    ChatInterface -->|"POST JSON"| ChatRoute
    FileUpload -->|"POST FormData"| IngestRoute
    
    ChatRoute -->|"client.runs.stream()"| LangGraphBase
    IngestRoute -->|"client.runs.wait()"| LangGraphBase
    
    LangGraphBase -->|"Thread operations"| RetrievalAssistant
    LangGraphBase -->|"Thread operations"| IngestionAssistant
    
    ChatRoute -->|"SSE Stream"| ChatInterface
    IngestRoute -->|"Thread ID"| ChatInterface
```

Sources:
- [frontend/app/api/chat/route.ts:44-56]()
- [frontend/app/api/ingest/route.ts:81-96]()
- [frontend/lib/langgraph-server.ts:11-34]()

## Summary

The API routes provide the critical connection between the frontend UI and the backend LangGraph components. The `/api/chat` route handles message processing and response streaming through SSE, while the `/api/ingest` route manages file uploads and document processing. Both routes leverage the LangGraphBase client for communicating with the appropriate LangGraph assistants.

Sources:
- [frontend/app/api/chat/route.ts:1-113]()
- [frontend/app/api/ingest/route.ts:1-109]()
- [frontend/lib/langgraph-server.ts:1-38]()
- [frontend/lib/langgraph-base.ts:1-120]()

---

# Page: Backend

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

# Page: Retrieval Graph

# Retrieval Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/__tests__/retrieval_graph/promptTemplate.test.ts](backend/__tests__/retrieval_graph/promptTemplate.test.ts)
- [backend/ingest-demo.ipynb](backend/ingest-demo.ipynb)
- [backend/src/retrieval_graph/configuration.ts](backend/src/retrieval_graph/configuration.ts)
- [backend/src/retrieval_graph/graph.ts](backend/src/retrieval_graph/graph.ts)
- [backend/src/retrieval_graph/prompts.ts](backend/src/retrieval_graph/prompts.ts)
- [backend/src/retrieval_graph/state.ts](backend/src/retrieval_graph/state.ts)
- [backend/src/retrieval_graph/utils.ts](backend/src/retrieval_graph/utils.ts)

</details>



The Retrieval Graph is a core component of the AI PDF chatbot backend that processes user queries and determines how to respond to them. It is implemented using LangGraph's `StateGraph` system and serves as the intelligence layer that decides whether to retrieve document context or answer queries directly.

For information about document ingestion, see [Ingestion Graph](#4.2).

## Architecture Overview

The Retrieval Graph is structured as a directed workflow graph with specialized nodes that handle different aspects of query processing. When a user sends a query, the graph determines whether to retrieve relevant documents from the vector database or answer directly, then generates an appropriate response.

```mermaid
graph TD
    START((("START"))) --> CheckQuery["checkQueryType"]
    CheckQuery -->|"route='retrieve'"| RetrieveDocs["retrieveDocuments"]
    CheckQuery -->|"route='direct'"| DirectAnswer["directAnswer"]
    RetrieveDocs --> GenerateResponse["generateResponse"]
    DirectAnswer --> END((("END")))
    GenerateResponse --> END

    subgraph "State Management"
        Query["query: string"]
        Route["route: string"]
        Documents["documents: Document[]"]
        Messages["MessagesAnnotation"]
    end

    CheckQuery -.-> Query
    CheckQuery -.-> Route
    RetrieveDocs -.-> Query
    RetrieveDocs -.-> Documents
    GenerateResponse -.-> Query
    GenerateResponse -.-> Documents
    GenerateResponse -.-> Messages
    DirectAnswer -.-> Query
    DirectAnswer -.-> Messages
```

Sources: [backend/src/retrieval_graph/graph.ts:112-131]()

## Query Classification and Routing

The first step in the Retrieval Graph workflow is determining whether a user query requires document retrieval or can be answered directly. This classification is performed by the `checkQueryType` function.

```mermaid
sequenceDiagram
    participant User as "User Query"
    participant Router as "checkQueryType()"
    participant LLM as "Language Model"
    participant State as "AgentStateAnnotation"
    
    User->>Router: query string
    Router->>Router: Load queryModel
    Router->>LLM: Send ROUTER_SYSTEM_PROMPT with query
    LLM->>Router: Structured response (route='retrieve'|'direct')
    Router->>State: Update state.route
    
    Note over Router,LLM: Uses Zod schema to enforce structure
```

The router uses a specialized system prompt:

```typescript
const ROUTER_SYSTEM_PROMPT = ChatPromptTemplate.fromMessages([
  [
    'system',
    "You are a routing assistant. Your job is to determine if a question needs document retrieval or can be answered directly.\n\nRespond with either:\n'retrieve' - if the question requires retrieving documents\n'direct' - if the question can be answered directly AND your direct answer",
  ],
  ['human', '{query}'],
]);
```

This prompt instructs the language model to classify queries as either needing document retrieval (`route='retrieve'`) or capable of being answered directly (`route='direct'`).

Sources:
- [backend/src/retrieval_graph/graph.ts:15-43]() (checkQueryType function)
- [backend/src/retrieval_graph/prompts.ts:3-9]() (ROUTER_SYSTEM_PROMPT)
- [backend/src/retrieval_graph/graph.ts:57-72]() (routeQuery function)

## Document Retrieval

When a query is classified as requiring document retrieval, the `retrieveDocuments` node fetches relevant documents from the Supabase vector store.

```typescript
async function retrieveDocuments(
  state: typeof AgentStateAnnotation.State,
  config: RunnableConfig,
): Promise<typeof AgentStateAnnotation.Update> {
  const retriever = await makeRetriever(config);
  const response = await retriever.invoke(state.query);

  return { documents: response };
}
```

This function uses the `makeRetriever` utility from the shared codebase to create a connection to the vector store. It then performs a similarity search using the user's query and updates the graph state with the retrieved documents.

Sources:
- [backend/src/retrieval_graph/graph.ts:74-82]() (retrieveDocuments function)

## Response Generation

The Retrieval Graph has two paths for generating responses:

1. **Document-based responses** - Using retrieved documents as context
2. **Direct responses** - Answering without document retrieval

### Document-Based Response Generation

When documents are retrieved, the `generateResponse` function formats them and uses them as context for the language model:

```mermaid
graph TD
    State["AgentStateAnnotation"] -->|"state.documents"| FormatDocs["formatDocs()"]
    FormatDocs -->|"XML-formatted context"| Prompt["RESPONSE_SYSTEM_PROMPT"]
    State -->|"state.query"| Prompt
    Prompt -->|"Formatted prompt"| LLM["Language Model (queryModel)"]
    LLM -->|"Generated response"| NewState["Updated state.messages"]
```

The response generation process:

1. Retrieves documents from the state
2. Formats them using the `formatDocs` utility
3. Creates a prompt with the `RESPONSE_SYSTEM_PROMPT` template
4. Sends the prompt to the language model
5. Updates the state with the new messages

The `RESPONSE_SYSTEM_PROMPT` instructs the model how to use the document context:

```typescript
const RESPONSE_SYSTEM_PROMPT = ChatPromptTemplate.fromMessages([
  [
    'system',
    `You are an assistant for question-answering tasks. Use the following pieces of retrieved context to answer the question. 
    If you don't know the answer, just say that you don't know. Use three sentences maximum and keep the answer concise.
    
    question:
    {question}
    
    context:
    {context}
    `,
  ],
]);
```

Sources:
- [backend/src/retrieval_graph/graph.ts:84-110]() (generateResponse function)
- [backend/src/retrieval_graph/prompts.ts:11-24]() (RESPONSE_SYSTEM_PROMPT)
- [backend/src/retrieval_graph/utils.ts:13-20]() (formatDocs function)

### Direct Response Generation

For queries that don't require document retrieval, the `directAnswer` function provides a simplified path:

```typescript
async function answerQueryDirectly(
  state: typeof AgentStateAnnotation.State,
  config: RunnableConfig,
): Promise<typeof AgentStateAnnotation.Update> {
  const configuration = ensureAgentConfiguration(config);
  const model = await loadChatModel(configuration.queryModel);
  const userHumanMessage = new HumanMessage(state.query);

  const response = await model.invoke([userHumanMessage]);
  return { messages: [userHumanMessage, response] };
}
```

This function passes the user's query directly to the language model without additional context from the document database.

Sources:
- [backend/src/retrieval_graph/graph.ts:45-55]() (answerQueryDirectly function)

## Configuration System

The Retrieval Graph is configurable through a specialized annotation system that builds on LangGraph's capabilities.

### Agent Configuration

The configuration is defined in `AgentConfigurationAnnotation`:

```typescript
export const AgentConfigurationAnnotation = Annotation.Root({
  ...BaseConfigurationAnnotation.spec,

  // models
  /**
   * The language model used for processing and refining queries.
   * Should be in the form: provider/model-name.
   */
  queryModel: Annotation<string>,
});
```

This annotation extends the base configuration and adds the `queryModel` parameter, which specifies which language model to use for processing queries.

### Default Configuration Values

Default values are provided in the `ensureAgentConfiguration` function:

```typescript
export function ensureAgentConfiguration(
  config: RunnableConfig,
): typeof AgentConfigurationAnnotation.State {
  const configurable = (config?.configurable || {}) as Partial<
    typeof AgentConfigurationAnnotation.State
  >;
  const baseConfig = ensureBaseConfiguration(config);
  return {
    ...baseConfig,
    queryModel: configurable.queryModel || 'openai/gpt-4o',
  };
}
```

This sets a default language model of `openai/gpt-4o` if none is specified in the provided configuration.

Sources:
- [backend/src/retrieval_graph/configuration.ts:11-20]() (AgentConfigurationAnnotation)
- [backend/src/retrieval_graph/configuration.ts:28-39]() (ensureAgentConfiguration)

## State Management

The Retrieval Graph manages its internal state using the `AgentStateAnnotation`, which defines the structure of data that flows through the graph:

```typescript
export const AgentStateAnnotation = Annotation.Root({
  query: Annotation<string>(),
  route: Annotation<string>(),
  ...MessagesAnnotation.spec,

  /**
   * Populated by the retriever. This is a list of documents that the agent can reference.
   * @type {Document[]}
   */
  documents: Annotation<
    Document[],
    Document[] | { [key: string]: any }[] | string[] | string | 'delete'
  >({
    default: () => [],
    reducer: reduceDocs,
  }),
});
```

The state includes:
- `query`: The user's original query string
- `route`: The routing decision ('retrieve' or 'direct')
- `messages`: Message history from `MessagesAnnotation`
- `documents`: Retrieved documents with a specialized reducer

Sources:
- [backend/src/retrieval_graph/state.ts:4-26]() (AgentStateAnnotation)

## System Integration

The Retrieval Graph integrates with the rest of the system as part of the question-answering flow.

```mermaid
graph TD
    User["User"] -->|"Sends query"| Frontend["Next.js Chat UI"]
    Frontend -->|"POST"| API["/api/chat API Route"]
    
    API -->|"Creates"| Thread["LangGraph Thread"]
    API -->|"Invokes"| RetrievalGraph["RetrievalGraph"]
    
    RetrievalGraph -->|"route='retrieve'"| VectorDB["Supabase Vector Store"]
    RetrievalGraph -->|"Generates response"| LLM["OpenAI Language Model"]
    
    RetrievalGraph -->|"Returns response"| API
    API -->|"Streams via SSE"| Frontend
    Frontend -->|"Displays answer"| User
    
    subgraph "RetrievalGraph Workflow"
        Check["checkQueryType"]
        Retrieve["retrieveDocuments"]
        Generate["generateResponse"]
        Direct["directAnswer"]
    end
```

When a user sends a query:
1. The frontend sends it to the `/api/chat` API route
2. The API creates a LangGraph thread and invokes the Retrieval Graph
3. The graph processes the query through its nodes
4. The response is streamed back to the frontend
5. The frontend displays the response to the user

Sources:
- System architecture diagrams (provided in context)
- [backend/src/retrieval_graph/graph.ts:129-131]() (graph compilation)

## Summary

The Retrieval Graph is a sophisticated question-answering component that:

1. Classifies user queries based on whether they need document context
2. Retrieves relevant documents from the vector store when necessary
3. Generates appropriate responses with or without document context
4. Maintains state throughout the process
5. Integrates with the frontend through the API layer

This component is central to the AI PDF chatbot's ability to answer questions based on document content, providing an intelligent interface between user queries and document knowledge.

---

# Page: Ingestion Graph

# Ingestion Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/src/ingestion_graph/configuration.ts](backend/src/ingestion_graph/configuration.ts)
- [backend/src/ingestion_graph/graph.ts](backend/src/ingestion_graph/graph.ts)

</details>



## Purpose and Scope

The Ingestion Graph is responsible for document processing in the AI PDF Chatbot system. It manages the workflow for ingesting documents (PDFs), processing them, and storing them in the vector database for later retrieval. This component serves as the foundation for the document retrieval capabilities of the chatbot.

For information about how the system retrieves and uses the ingested documents to answer queries, see [Retrieval Graph](#4.1).

Sources: [backend/src/ingestion_graph/graph.ts:1-4]()

## Architecture Overview

The Ingestion Graph is implemented as a LangGraph `StateGraph` with a streamlined architecture focused on document processing. It represents a directed workflow with a single node that processes incoming documents and adds them to the vector store.

```mermaid
graph TD
    subgraph "Ingestion Graph Architecture"
        START((("START"))) -->|"Initial state"| ingestDocs["ingestDocs"]
        ingestDocs -->|"Final state"| END((("END")))
    end

    subgraph "Configuration"
        IndexConfig["IndexConfigurationAnnotation"]
        BaseConfig["BaseConfigurationAnnotation"]
    end

    subgraph "State"
        IndexState["IndexStateAnnotation"]
    end

    IndexConfig -->|"Configures"| ingestDocs
    IndexState -->|"Manages state"| ingestDocs
    BaseConfig -->|"Extends"| IndexConfig
```

Sources: [backend/src/ingestion_graph/graph.ts:46-58]()

## Core Components

### State Management

The Ingestion Graph uses `IndexStateAnnotation` to manage its state. The primary state component is the `docs` field, which contains the documents to be processed. During ingestion, the document data flows through the graph and is ultimately removed from the state after successful storage in the vector database.

Sources: [backend/src/ingestion_graph/graph.ts:9](), [backend/src/ingestion_graph/graph.ts:17-20]()

### Configuration System

The graph configuration is managed through `IndexConfigurationAnnotation`, which extends the base configuration with settings specific to document ingestion:

| Configuration Parameter | Purpose | Default Value |
|-------------------------|---------|---------------|
| `docsFile` | Path to JSON file with default documents | "./src/sample_docs.json" |
| `useSampleDocs` | Flag to use sample documents | false |

The configuration system uses the `ensureIndexConfiguration` function to merge custom configuration with default values.

Sources: [backend/src/ingestion_graph/configuration.ts:14-44]()

## Document Ingestion Process

The core of the Ingestion Graph is the `ingestDocs` function, which handles the document processing workflow:

```mermaid
flowchart TD
    Start["Function Call: ingestDocs"] --> CheckConfig{"Config Present?"}
    CheckConfig -->|"No"| Error["Throw Error: Configuration required"]
    CheckConfig -->|"Yes"| EnsureConfig["ensureIndexConfiguration"]
    
    EnsureConfig --> CheckDocs{"Documents Present?"}
    CheckDocs -->|"No"| CheckSample{"useSampleDocs?"}
    CheckSample -->|"Yes"| LoadSample["Load from docsFile"]
    CheckSample -->|"No"| ErrorNoDocs["Throw Error: No documents"]
    
    CheckDocs -->|"Yes"| ProcessDocs["reduceDocs: Process documents"]
    LoadSample --> ProcessDocs
    
    ProcessDocs --> CreateRetriever["makeRetriever: Create retriever"]
    CreateRetriever --> AddDocuments["Add documents to retriever"]
    AddDocuments --> CleanState["Return update: delete docs from state"]
    
    CleanState --> End["End"]
```

The function follows these steps:
1. Validate configuration
2. Process documents from state or load sample documents if configured
3. Create a retriever instance using the provided configuration
4. Add the documents to the retriever (storing them in the vector database)
5. Clean up state by marking documents for deletion

Sources: [backend/src/ingestion_graph/graph.ts:17-44]()

## Integration with Other Components

The Ingestion Graph integrates with several other system components:

```mermaid
flowchart LR
    subgraph "Frontend"
        UI["Chat Interface"]
        IngestAPI["/api/ingest API"]
    end

    subgraph "Backend"
        IngestionGraph["Ingestion Graph"]
        makeRetriever["makeRetriever function"]
        reduceDocs["reduceDocs function"]
    end

    subgraph "External Services"
        Supabase["Supabase Vector Store"]
    end

    UI -->|"Upload PDF"| IngestAPI
    IngestAPI -->|"Invoke"| IngestionGraph
    IngestionGraph -->|"Process docs"| reduceDocs
    IngestionGraph -->|"Create retriever"| makeRetriever
    makeRetriever -->|"Store embeddings"| Supabase
```

### Key Integration Points:

1. **Document Processing**: The Ingestion Graph uses the `reduceDocs` function to process and normalize document data before storage.

2. **Vector Storage**: The `makeRetriever` function creates a retriever instance that interfaces with the Supabase vector store for document storage.

3. **API Integration**: The graph is invoked by the `/api/ingest` API route, which receives document uploads from the frontend.

Sources: [backend/src/ingestion_graph/graph.ts:10-15](), [backend/src/ingestion_graph/graph.ts:40-41]()

## Usage in Application Flow

In the application's data flow, the Ingestion Graph serves as the entry point for document processing:

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant IngestAPI as "/api/ingest"
    participant IngestionGraph
    participant VectorDB as "Supabase Vector DB"
    
    User->>Frontend: Upload PDF
    Frontend->>IngestAPI: POST file
    IngestAPI->>IngestionGraph: Create thread & invoke graph
    IngestionGraph->>IngestionGraph: Process documents
    IngestionGraph->>VectorDB: Store embeddings
    IngestionGraph->>IngestAPI: Return success
    IngestAPI->>Frontend: Return response
    Frontend->>User: Show confirmation
```

The graph is designed to be simple but effective, with a focus on reliably processing documents and preparing them for later retrieval by the Retrieval Graph component.

Sources: [backend/src/ingestion_graph/graph.ts:46-58]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/__tests__/retrieval_graph/promptTemplate.test.ts](backend/__tests__/retrieval_graph/promptTemplate.test.ts)
- [backend/src/ingestion_graph/configuration.ts](backend/src/ingestion_graph/configuration.ts)
- [backend/src/retrieval_graph/configuration.ts](backend/src/retrieval_graph/configuration.ts)
- [backend/src/retrieval_graph/prompts.ts](backend/src/retrieval_graph/prompts.ts)

</details>



This document describes the configuration system used throughout the backend of the AI PDF Chatbot. The system provides a structured way to define, manage, and apply configuration settings to different components using LangGraph's Annotation framework.

For information about the components that use this configuration, see [Retrieval Graph](#4.1) and [Ingestion Graph](#4.2).

## Core Configuration Architecture

The configuration system uses a hierarchical approach where specialized configurations extend a base configuration. It leverages LangGraph's Annotation framework to ensure type safety and provide default values.

### Configuration Hierarchy Diagram

```mermaid
graph TD
    BaseConfigAnnotation["BaseConfigurationAnnotation"] --> IndexConfigAnnotation["IndexConfigurationAnnotation"]
    BaseConfigAnnotation --> AgentConfigAnnotation["AgentConfigurationAnnotation"]
    SystemPrompts["System Prompts"] --> RouterPrompt["ROUTER_SYSTEM_PROMPT"]
    SystemPrompts --> ResponsePrompt["RESPONSE_SYSTEM_PROMPT"]
```

Sources:
- [backend/src/ingestion_graph/configuration.ts:4-22]()
- [backend/src/retrieval_graph/configuration.ts:4-20]()
- [backend/src/retrieval_graph/prompts.ts:3-26]()

## Configuration Components

### BaseConfigurationAnnotation

The `BaseConfigurationAnnotation` defines common configuration fields used by both ingestion and retrieval processes. It's imported from a shared configuration module:

```typescript
import {
  BaseConfigurationAnnotation,
  ensureBaseConfiguration,
} from '../shared/configuration.js';
```

Sources:
- [backend/src/ingestion_graph/configuration.ts:3-6]()
- [backend/src/retrieval_graph/configuration.ts:3-6]()

### IndexConfigurationAnnotation

The `IndexConfigurationAnnotation` extends the base configuration with settings specific to document ingestion:

```mermaid
graph TD
    IndexConfigAnnotation["IndexConfigurationAnnotation"] --> docsFile["docsFile: string"]
    IndexConfigAnnotation --> useSampleDocs["useSampleDocs: boolean"]
```

Definition in code:

```typescript
export const IndexConfigurationAnnotation = Annotation.Root({
  ...BaseConfigurationAnnotation.spec,

  /**
   * Path to a JSON file containing default documents to index.
   */
  docsFile: Annotation<string>,
  useSampleDocs: Annotation<boolean>,
});
```

Sources:
- [backend/src/ingestion_graph/configuration.ts:14-22]()

### AgentConfigurationAnnotation

The `AgentConfigurationAnnotation` extends the base configuration with settings specific to query processing:

```mermaid
graph TD
    AgentConfigAnnotation["AgentConfigurationAnnotation"] --> queryModel["queryModel: string"]
```

Definition in code:

```typescript
export const AgentConfigurationAnnotation = Annotation.Root({
  ...BaseConfigurationAnnotation.spec,

  // models
  /**
   * The language model used for processing and refining queries.
   * Should be in the form: provider/model-name.
   */
  queryModel: Annotation<string>,
});
```

Sources:
- [backend/src/retrieval_graph/configuration.ts:11-20]()

### Prompt Templates

The system includes predefined prompt templates for different tasks in the retrieval process:

| Template | Purpose |
|----------|---------|
| `ROUTER_SYSTEM_PROMPT` | Determines if a question needs document retrieval or can be answered directly |
| `RESPONSE_SYSTEM_PROMPT` | Generates responses based on retrieved document context |

Sources:
- [backend/src/retrieval_graph/prompts.ts:3-26]()

## Configuration Processing Flow

The configuration system uses helper functions to process input configurations and apply default values. This diagram illustrates how configuration objects flow through the system:

```mermaid
flowchart LR
    RunnableConfig["RunnableConfig Object"] --> ensureBaseConfig["ensureBaseConfiguration()"]
    ensureBaseConfig --> BaseConfigState["BaseConfigurationAnnotation.State"]
    BaseConfigState --> ensureIndexConfig["ensureIndexConfiguration()"]
    BaseConfigState --> ensureAgentConfig["ensureAgentConfiguration()"]
    ensureIndexConfig --> IndexConfigState["IndexConfigurationAnnotation.State"]
    ensureAgentConfig --> AgentConfigState["AgentConfigurationAnnotation.State"]
    IndexConfigState --> IngestionGraph["Ingestion Graph"]
    AgentConfigState --> RetrievalGraph["Retrieval Graph"]
```

Sources:
- [backend/src/ingestion_graph/configuration.ts:30-44]()
- [backend/src/retrieval_graph/configuration.ts:28-39]()

### Configuration Helper Functions

The system provides helper functions to ensure proper configuration objects:

#### ensureIndexConfiguration

```typescript
export function ensureIndexConfiguration(
  config: RunnableConfig,
): typeof IndexConfigurationAnnotation.State {
  const configurable = (config?.configurable || {}) as Partial<
    typeof IndexConfigurationAnnotation.State
  >;

  const baseConfig = ensureBaseConfiguration(config);

  return {
    ...baseConfig,
    docsFile: configurable.docsFile || DEFAULT_DOCS_FILE,
    useSampleDocs: configurable.useSampleDocs || false,
  };
}
```

Sources:
- [backend/src/ingestion_graph/configuration.ts:30-44]()

#### ensureAgentConfiguration

```typescript
export function ensureAgentConfiguration(
  config: RunnableConfig,
): typeof AgentConfigurationAnnotation.State {
  const configurable = (config?.configurable || {}) as Partial<
    typeof AgentConfigurationAnnotation.State
  >;
  const baseConfig = ensureBaseConfiguration(config);
  return {
    ...baseConfig,
    queryModel: configurable.queryModel || 'openai/gpt-4o',
  };
}
```

Sources:
- [backend/src/retrieval_graph/configuration.ts:28-39]()

## Default Configuration Values

The system provides sensible defaults for all configuration settings:

### Ingestion Configuration Defaults

| Configuration Field | Default Value | Description |
|---------------------|---------------|-------------|
| docsFile | './src/sample_docs.json' | Path to sample documents JSON file |
| useSampleDocs | false | Whether to use sample documents |

Sources:
- [backend/src/ingestion_graph/configuration.ts:9-9]() (DEFAULT_DOCS_FILE)
- [backend/src/ingestion_graph/configuration.ts:41-42]() (default assignments)

### Agent Configuration Defaults

| Configuration Field | Default Value | Description |
|---------------------|---------------|-------------|
| queryModel | 'openai/gpt-4o' | Language model for query processing |

Sources:
- [backend/src/retrieval_graph/configuration.ts:37-37]() (default assignment)

## Configuration and System Component Integration

This diagram shows how configuration components map to system components, illustrating the bridge between configuration and runtime systems:

```mermaid
graph TD
    BaseConfigAnnotation["BaseConfigurationAnnotation"] --> IndexConfigAnnotation["IndexConfigurationAnnotation"]
    BaseConfigAnnotation --> AgentConfigAnnotation["AgentConfigurationAnnotation"]
    
    IndexConfigAnnotation --> IngestionGraph["Ingestion Graph"]
    AgentConfigAnnotation --> RetrievalGraph["Retrieval Graph"]
    
    ROUTER_PROMPT["ROUTER_SYSTEM_PROMPT"] --> CheckQueryNode["Check Query Type Node"]
    RESPONSE_PROMPT["RESPONSE_SYSTEM_PROMPT"] --> GenerateResponseNode["Generate Response Node"]
    
    CheckQueryNode --> RetrievalGraph
    GenerateResponseNode --> RetrievalGraph
    
    ensureIndexConfig["ensureIndexConfiguration()"] --> IndexConfigAnnotation
    ensureAgentConfig["ensureAgentConfiguration()"] --> AgentConfigAnnotation
```

Sources:
- [backend/src/ingestion_graph/configuration.ts:14-44]()
- [backend/src/retrieval_graph/configuration.ts:11-39]()
- [backend/src/retrieval_graph/prompts.ts:3-26]()
- [backend/__tests__/retrieval_graph/promptTemplate.test.ts:3-42]()

## Configuration Usage Process

The typical process for using the configuration system involves:

1. A `RunnableConfig` object is passed to a graph creation function
2. The appropriate `ensure*Configuration` function processes the input configuration
3. Default values are applied for any missing settings
4. The resulting typed configuration object is used to set up graph components

This approach provides several benefits:
- Type safety through the Annotation system
- Consistent default values
- Runtime configuration flexibility
- Centralized configuration management

Sources:
- [backend/src/ingestion_graph/configuration.ts:30-44]()
- [backend/src/retrieval_graph/configuration.ts:28-39]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [backend/demo.ts](backend/demo.ts)
- [turbo.json](turbo.json)

</details>



This guide provides comprehensive instructions for developers working with the AI PDF Chatbot & Agent project. It covers setting up your development environment, running the application, testing, and extending the system with new features. For system architecture details, please refer to the [Architecture](#2) page.

## Development Environment Setup

Before you begin development, ensure you have all prerequisites installed and properly configured.

### Prerequisites

```mermaid
flowchart TD
    dev["Developer Workstation"] --> node["Node.js v18+"]
    dev --> yarn["Yarn Package Manager"]
    dev --> git["Git"]
    dev --> api_keys["API Keys"]
    
    api_keys --> openai["OpenAI API Key"]
    api_keys --> supabase["Supabase Credentials"]
    api_keys --> langchain["LangChain API Key (optional)"]
    
    node --> backend["Backend Server"]
    node --> frontend["Frontend Server"]
    
    backend --> langgraph["LangGraph Studio"]
    
    subgraph "Development Tools"
        git
        yarn
    end
    
    subgraph "Runtime Environment"
        backend
        frontend
        langgraph
    end
```

* **Node.js v18+** (v20 recommended)
* **Yarn** package manager (pre-configured in this monorepo)
* **Supabase project** with vector store setup
* **OpenAI API Key** (or another supported LLM provider)
* **LangChain API Key** (optional, but recommended for debugging)

Sources: [README.md:74-84]()

### Installation Steps

1. Clone the repository and install dependencies:

```bash
git clone https://github.com/mayooear/ai-pdf-chatbot-langchain.git
cd ai-pdf-chatbot-langchain
yarn install
```

2. Configure environment variables by copying example files:

```bash
# For backend
cp backend/.env.example backend/.env

# For frontend
cp frontend/.env.example frontend/.env
```

3. Update the environment variables with your API keys and service URLs

Sources: [README.md:88-151]()

### Environment Configuration

The project relies on specific environment variables in both the backend and frontend components:

| Component | Key Variable | Description |
|-----------|-------------|-------------|
| Backend | `OPENAI_API_KEY` | Your OpenAI API key |
| Backend | `SUPABASE_URL` | Supabase project URL |
| Backend | `SUPABASE_SERVICE_ROLE_KEY` | Supabase service role key |
| Frontend | `NEXT_PUBLIC_LANGGRAPH_API_URL` | URL to backend LangGraph server |
| Frontend | `LANGGRAPH_INGESTION_ASSISTANT_ID` | ID for ingestion graph (default: `ingestion_graph`) |
| Frontend | `LANGGRAPH_RETRIEVAL_ASSISTANT_ID` | ID for retrieval graph (default: `retrieval_graph`) |

Optional LangSmith tracing variables:
- `LANGCHAIN_API_KEY` - For LangSmith debugging
- `LANGCHAIN_TRACING_V2=true` - Enable tracing
- `LANGCHAIN_PROJECT="pdf-chatbot"` - Project name in LangSmith

Sources: [README.md:103-151]()

## Local Development Workflow

The project uses Turborepo to manage the monorepo structure with separate backend and frontend applications.

```mermaid
flowchart TB
    subgraph "Project Structure"
        root["Root Directory"]
        backend["Backend Workspace"]
        frontend["Frontend Workspace"]
        turbo["turbo.json"]
    end
    
    subgraph "Development Commands"
        be_dev["yarn langgraph:dev"]
        fe_dev["yarn dev"]
        lint["yarn lint"]
        format["yarn format"]
        test["yarn test"]
    end
    
    subgraph "Development Flow"
        code["Write Code"]
        run["Run Locally"]
        debug["Debug in LangGraph Studio"]
        iterate["Iterate"]
    end
    
    root --> backend
    root --> frontend
    root --> turbo
    
    backend -- "cd backend" --> be_dev
    frontend -- "cd frontend" --> fe_dev
    
    be_dev --> debug
    
    code --> run
    run --> debug
    debug --> iterate
    iterate --> code
```

Sources: [README.md:154-193](), [turbo.json:1-16]()

### Running the Backend

1. Navigate to the backend directory:
```bash
cd backend
```

2. Start the LangGraph development server:
```bash
yarn langgraph:dev
```

This launches a local LangGraph server on port 2024 and opens the LangGraph Studio UI for visualization and debugging of your graph workflows.

Sources: [README.md:158-174]()

### Running the Frontend

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Start the Next.js development server:
```bash
yarn dev
```

This starts a local Next.js server (usually on port 3000). Access the UI at http://localhost:3000.

Sources: [README.md:176-192]()

### Using the Demo Script

The project includes a demo script that demonstrates how to programmatically interact with the LangGraph backend:

```bash
cd backend
ts-node demo.ts
```

This script shows how to:
1. Initialize a LangGraph client
2. Create a new thread
3. Send a query to the retrieval graph
4. Process streaming responses

Sources: [backend/demo.ts:1-87]()

## Code Quality and Standards

The project uses automated checks for code quality via GitHub Actions:

```mermaid
flowchart LR
    pr["Pull Request"] --> actions["GitHub Actions"]
    
    actions --> format["Check Formatting"]
    actions --> lint["Run Linting"]
    
    format -- "yarn format:check" --> results1["Pass/Fail"]
    lint -- "yarn lint:all" --> results2["Pass/Fail"]
    
    results1 --> merge{Merge Decision}
    results2 --> merge
    
    merge -- "All checks pass" --> merged["Merged to main"]
    merge -- "Checks fail" --> fix["Fix Issues"]
    fix --> pr
```

### Code Formatting and Linting

The project enforces consistent code style through automated checks:

1. **Formatting**: Use `yarn format` to format code or `yarn format:check` to verify formatting
2. **Linting**: Use `yarn lint:all` to run linting checks across all packages

All pull requests are automatically checked for formatting and linting issues.

Sources: [.github/workflows/ci.yml:1-47](), [turbo.json:9-14]()

## Testing the Application

While testing is not extensively documented in the provided files, here's a recommended approach for testing the system:

```mermaid
flowchart TD
    subgraph "Testing Approach"
        unit["Unit Tests"]
        integration["Integration Tests"]
        e2e["End-to-End Tests"]
    end
    
    subgraph "Test Components"
        graph_nodes["Graph Node Tests"]
        api_routes["API Route Tests"]
        ui_components["UI Component Tests"]
        full_flow["Full System Flow"]
    end
    
    unit --> graph_nodes
    unit --> ui_components
    
    integration --> api_routes
    
    e2e --> full_flow
    
    graph_nodes -- "Test individual nodes" --> retrieval_node["Retrieval Graph Nodes"]
    graph_nodes -- "Test individual nodes" --> ingestion_node["Ingestion Graph Nodes"]
    
    api_routes -- "Test API endpoints" --> ingest_api["/api/ingest Route"]
    api_routes -- "Test API endpoints" --> chat_api["/api/chat Route"]
    
    ui_components -- "Test components" --> chat_ui["Chat UI Components"]
    ui_components -- "Test components" --> file_upload["File Upload Component"]
```

### Testing Backend Components

1. Test individual graph nodes for expected behavior
2. Test the entire graph workflow with mocked dependencies
3. Integration tests for the LangGraph client interactions

### Testing Frontend Components

1. Unit tests for UI components (Chat interface, file upload)
2. API route tests with mocked LangGraph client
3. End-to-end tests for complete user flows

Sources: [README.md:274-276]()

## Extending the System

The system is designed to be customizable and extensible. Here are the key extension points:

```mermaid
flowchart TB
    subgraph "Extension Points"
        backend_ext["Backend Extensions"]
        frontend_ext["Frontend Extensions"]
    end
    
    subgraph "Backend Customization"
        config["Configuration System"]
        prompts["System Prompts"]
        retrieval["Retrieval Methods"]
        vector_store["Vector Store Providers"]
        llm_models["LLM Providers"]
    end
    
    subgraph "Frontend Customization"
        ui["UI Components"]
        api_routes["API Routes"]
        graph_config["Graph Configuration"]
        upload_limits["File Upload Limits"]
    end
    
    backend_ext --> config
    backend_ext --> prompts
    backend_ext --> retrieval
    backend_ext --> vector_store
    backend_ext --> llm_models
    
    frontend_ext --> ui
    frontend_ext --> api_routes
    frontend_ext --> graph_config
    frontend_ext --> upload_limits
    
    config -- "Shared configuration" --> "src/shared/configuration.ts"
    prompts -- "Modify prompts" --> "src/retrieval_graph/prompts.ts"
    retrieval -- "Change retrieval" --> "src/shared/retrieval.ts"
    
    ui -- "Customize" --> "app/"
    api_routes -- "Modify API" --> "app/api/"
    graph_config -- "Configure defaults" --> "constants/graphConfigs.ts"
    upload_limits -- "Change limits" --> "app/api/ingest"
```

Sources: [README.md:237-252]()

### Backend Customization

1. **Configuration System**: Modify the base configuration in `src/shared/configuration.ts` to change default settings for the vector store, k-value, and filter keywords.

2. **System Prompts**: Customize the prompts used by the retrieval graph in `src/retrieval_graph/prompts.ts` to change how responses are generated.

3. **Retrieval Methods**: Extend the retrieval functionality in `src/shared/retrieval.ts` by adding new retriever functions or modifying the existing ones.

4. **LLM Providers**: Change or add new language model providers by updating the configuration system and relevant graph nodes.

### Frontend Customization

1. **UI Components**: Modify the frontend UI components to add new features or change the appearance.

2. **API Routes**: Adjust the API routes in `app/api/` to modify how the frontend interacts with the backend.

3. **Graph Configuration**: Update the default configurations in `constants/graphConfigs.ts` that are sent to the ingestion and retrieval graphs.

4. **File Upload Limits**: Change upload restrictions in the `app/api/ingest` route for file size, count, and other parameters.

Sources: [README.md:237-252]()

## Deployment

### Deploying the Backend

There are two main options for deploying the LangGraph backend:

1. **LangGraph Cloud**: Follow the [official guide](https://langchain-ai.github.io/langgraph/cloud/quick_start/?h=studio#deploy-to-langgraph-cloud) to deploy to LangGraph's managed cloud service.

2. **Self-hosted**: Follow the [self-hosted guide](https://langchain-ai.github.io/langgraph/how-tos/deploy-self-hosted/) to deploy on your own infrastructure.

### Deploying the Frontend

The Next.js frontend can be deployed to any hosting service that supports Next.js applications, such as:

- Vercel
- Netlify
- AWS Amplify
- Custom servers

When deploying the frontend, ensure you set all required environment variables, particularly `NEXT_PUBLIC_LANGGRAPH_API_URL` pointing to your deployed backend URL.

Sources: [README.md:228-236]()

## Troubleshooting

Here are solutions to common development issues:

| Issue | Solution |
|-------|----------|
| Environment variables not loading | Ensure you've copied `.env.example` to `.env` in both backend and frontend. Restart servers after changes. |
| Supabase vector store errors | Verify your Supabase instance has the required `documents` table and `match_documents` function. |
| OpenAI API errors | Check your API key is valid and you have sufficient credits. |
| LangGraph server not starting | Confirm you're using Node.js v18+ and all dependencies are installed. |
| Network errors in frontend | Verify `NEXT_PUBLIC_LANGGRAPH_API_URL` points to the correct backend URL. |

Sources: [README.md:254-269]()

## Contributing Guidelines

If you want to contribute to this project:

1. Fork the repository and create a feature branch
2. Make your changes following the project's code style
3. Ensure all existing tests pass and add new tests for your features
4. Submit a pull request with a clear description of your changes
5. Ensure CI checks pass for your PR (formatting and linting)

Sources: [README.md:271-275](), [.github/workflows/ci.yml:1-47]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/__tests__/ingestion_graph/state.test.ts](backend/__tests__/ingestion_graph/state.test.ts)
- [backend/__tests__/retrieval_graph/integration.test.ts](backend/__tests__/retrieval_graph/integration.test.ts)
- [backend/jest.config.js](backend/jest.config.js)
- [backend/src/sample_docs.json](backend/src/sample_docs.json)

</details>



This document covers the testing approach for the AI PDF chatbot project, explaining how components are tested at different levels (unit and integration), the test infrastructure, and how to run tests. The testing system is designed to ensure reliability and correctness of both the document ingestion process and the question-answering capabilities.

## Testing Infrastructure

The project uses Jest as the testing framework with TypeScript support provided through ts-jest. Tests are organized to mirror the structure of the source code.

### Jest Configuration

The testing configuration is defined in the Jest configuration file:

```javascript
export default {
  preset: 'ts-jest',
  testEnvironment: 'node',
  extensionsToTreatAsEsm: ['.ts'],
  // Test configuration
  testMatch: ['**/__tests__/**/*.test.ts'],
  // Coverage configuration
  collectCoverageFrom: [
    'src/**/*.{ts,tsx}',
    '!src/**/*.d.ts',
    '!src/**/*.test.ts',
  ],
  coverageThreshold: {
    global: {
      branches: 80,
      functions: 80,
      lines: 80,
      statements: 80,
    },
  },
  // Additional configuration...
}
```

Key configuration points:
- Tests are run in a Node.js environment
- Test files must match the pattern `**/__tests__/**/*.test.ts`
- Coverage thresholds are set to 80% for branches, functions, lines, and statements

Sources: [backend/jest.config.js:1-37]()

### Test Organization

Test Directory Structure

```mermaid
flowchart TD
    root["backend/"]
    tests["__tests__/"]
    src["src/"]
    retrieval["retrieval_graph/"]
    ingestion["ingestion_graph/"]
    int["integration.test.ts"]
    state["state.test.ts"]
    retSrc["graph.js & other files"]
    ingSrc["state.js & other files"]
    
    root --> tests
    root --> src
    tests --> retrieval
    tests --> ingestion
    src --> retSrc
    src --> ingSrc
    retrieval --> int
    ingestion --> state
    int -.-> retSrc
    state -.-> ingSrc
    
    classDef default fill:none,stroke:#333
```

Sources: [backend/__tests__/retrieval_graph/integration.test.ts:1-4](), [backend/__tests__/ingestion_graph/state.test.ts:1-2]()

## Types of Tests

The project employs two main testing approaches:

| Test Type | Purpose | Examples |
|-----------|---------|----------|
| **Unit Tests** | Test individual functions and components in isolation | Testing the `reduceDocs` document state management function |
| **Integration Tests** | Test interaction between multiple components | Testing the complete retrieval graph workflow from query to response |

## Integration Testing

Integration tests verify the interaction between multiple system components. The primary integration tests focus on the retrieval graph, which processes user queries and returns relevant information.

### Retrieval Graph Testing Flow

The following diagram illustrates the testing flow for the retrieval graph:

```mermaid
flowchart TD
    setup["Test Setup
    - Connect to Supabase
    - Create test documents
    - Initialize OpenAIEmbeddings"]
    
    directPath["Test Direct Answer Path
    graph.invoke() with general knowledge query"]
    
    retrievalPath["Test Retrieval Path
    graph.invoke() with document-specific query"]
    
    errorPath["Test Error Cases
    graph.invoke() with malformed query"]
    
    historyPath["Test Message History
    Multiple graph.invoke() calls with context"]
    
    cleanup["Test Cleanup
    - Delete test documents
    - Close connections"]
    
    setup --> directPath
    setup --> retrievalPath
    setup --> errorPath
    setup --> historyPath
    
    directPath --> cleanup
    retrievalPath --> cleanup
    errorPath --> cleanup
    historyPath --> cleanup
    
    classDef default fill:none,stroke:#333
```

Sources: [backend/__tests__/retrieval_graph/integration.test.ts:23-278]()

### Test Environment Setup

Integration tests require specific environment variables:

| Environment Variable | Purpose |
|---------------------|---------|
| `OPENAI_API_KEY` | Authenticates with OpenAI for embeddings and LLM |
| `SUPABASE_URL` | Connects to the Supabase vector database |
| `SUPABASE_SERVICE_ROLE_KEY` | Provides write access to the Supabase database |

The test suite checks for these variables before executing tests:

```typescript
const requiredEnvVars = {
  OPENAI_API_KEY: process.env.OPENAI_API_KEY,
  SUPABASE_URL: process.env.SUPABASE_URL,
  SUPABASE_SERVICE_ROLE_KEY: process.env.SUPABASE_SERVICE_ROLE_KEY,
};

const missingEnvVars = Object.entries(requiredEnvVars)
  .filter(([_, value]) => !value)
  .map(([key]) => key);

if (missingEnvVars.length > 0) {
  console.error('\nMissing required environment variables:');
  // Error messages and instructions...
}
```

Sources: [backend/__tests__/retrieval_graph/integration.test.ts:26-50]()

### Test Data Management

The integration tests create synthetic test documents with specific content designed to test retrieval capabilities:

```typescript
const testDocs = [
  new Document({
    pageContent:
      'Project XYZ-123 was initiated on March 15, 2024, with a budget of $2.5M. The project lead, Dr. Sarah Chen, established three primary objectives...',
    metadata: {
      source: 'test',
      topic: 'project_report',
      id: 'test_xyz123',
    },
  }),
  // Additional test documents...
];

// Add test documents to vector store
await vectorStore.addDocuments(testDocs);
```

After tests complete, these documents are removed to maintain a clean environment:

```typescript
afterAll(async () => {
  // Clean up test documents
  await supabaseClient
    .from('documents')
    .delete()
    .eq('metadata->>source', 'test');
});
```

Sources: [backend/__tests__/retrieval_graph/integration.test.ts:69-98](), [backend/__tests__/retrieval_graph/integration.test.ts:110-131]()

### Testing Different Retrieval Paths

The retrieval graph tests cover different processing paths:

1. **Direct Answer Path**: Testing the system's ability to answer general knowledge questions without document retrieval:

```typescript
describe('Direct Answer Path', () => {
  it('should provide direct answers for general knowledge questions', async () => {
    const result = await graph.invoke({
      messages: [],
      query: 'What is 2+2?',
    });

    expect(result.messages).toHaveLength(1);
    const content = String(result.messages[0].content);
    expect(content).toContain('4');
  });
});
```

2. **Retrieval Path**: Testing document retrieval and context use for specific questions:

```typescript
describe('Retrieval Path', () => {
  it('should retrieve and use context to answer specific project questions', async () => {
    const result = await graph.invoke({
      messages: [],
      query: 'What is the budget for Project XYZ-123 and who is the project lead?',
    });

    expect(result.documents).toBeDefined();
    expect(result.documents.length).toBeGreaterThan(0);
    const content = String(result.messages[0].content);
    expect(content).toContain('$2.5M');
    expect(content).toContain('Dr. Sarah Chen');
  });
});
```

3. **Error Handling**: Testing graceful handling of malformed queries:

```typescript
describe('Error Cases', () => {
  it('should handle malformed queries gracefully', async () => {
    const result = await graph.invoke({
      messages: [],
      query: '   ',
    });

    expect(result.messages).toHaveLength(1);
    const content = String(result.messages[0].content);
    expect(content).toBeTruthy();
  });
});
```

4. **Conversation History**: Testing maintenance of context across multiple interactions:

```typescript
describe('Message History', () => {
  it('should preserve human messages in the conversation history', async () => {
    // First query
    const result1 = await graph.invoke({
      messages: [],
      query: 'What is the budget for Project XYZ-123?',
    });

    // Second query with history from first query
    const result2 = await graph.invoke({
      messages: result1.messages,
      query: 'Who is the project lead?',
    });

    expect(result2.messages.length).toBeGreaterThan(1);
    // Verify content reflects both interactions
  });
});
```

Sources: [backend/__tests__/retrieval_graph/integration.test.ts:145-276]()

## Unit Testing

Unit tests verify individual functions and components in isolation, ensuring that core functionality works correctly at the most granular level.

### Testing Document State Management

The `reduceDocs` function in the ingestion graph manages document collections during processing. Unit tests verify its behavior in different scenarios:

```mermaid
flowchart TD
    reducer["reduceDocs()
    from shared/state.js"]
    
    addDoc["Test: Add New Document
    reduceDocs([], [newDoc])"]
    
    mergeDoc["Test: Merge Documents
    reduceDocs([existingDoc], [newDoc1, newDoc2])"]
    
    emptyDoc["Test: Empty Arrays
    reduceDocs([], [])"]
    
    deleteDoc["Test: Delete Action
    reduceDocs([doc], 'delete')"]
    
    reducer --> addDoc
    reducer --> mergeDoc
    reducer --> emptyDoc
    reducer --> deleteDoc
    
    classDef default fill:none,stroke:#333
```

Sources: [backend/__tests__/ingestion_graph/state.test.ts:1-72]()

### Unit Test Examples

The unit tests cover various scenarios for document state management:

1. **Adding new documents**:

```typescript
it('should handle adding new documents', () => {
  const initialDocs: Document[] = [];
  const newDoc = new Document({
    pageContent: 'test content',
    metadata: { source: 'test.pdf', page: 1 },
  });

  const result = reduceDocs(initialDocs, [newDoc]);
  expect(result).toHaveLength(1);
  expect(result[0].pageContent).toBe('test content');
});
```

2. **Merging document collections**:

```typescript
it('should handle merging multiple documents', () => {
  const initialDocs = [/* existing document */];
  const newDocs = [/* new documents */];

  const result = reduceDocs(initialDocs, newDocs);
  expect(result).toHaveLength(3);
  expect(result.map((doc: Document) => doc.pageContent)).toEqual([
    'initial doc', 'new doc 1', 'new doc 2',
  ]);
});
```

3. **Handling empty arrays**:

```typescript
it('should handle empty document arrays', () => {
  const result = reduceDocs([], []);
  expect(result).toHaveLength(0);
});
```

4. **Deleting all documents**:

```typescript
it('should handle "delete" action', () => {
  const initialDocs = [/* document to delete */];
  const result = reduceDocs(initialDocs, 'delete');
  expect(result).toHaveLength(0);
});
```

Sources: [backend/__tests__/ingestion_graph/state.test.ts:4-71]()

## Test Data

The project uses both synthetic test data and sample real-world documents for comprehensive testing.

### Sample Documents

Sample documents stored in `backend/src/sample_docs.json` provide realistic test data extracted from a Tesla 10-K filing:

```json
{
  "pageContent": "UNITED\tSTATES\nSECURITIES\tAND\tEXCHANGE\tCOMMISSION\n...",
  "metadata": {
    "source": "./test_docs/test-tsla-10k-2023.pdf",
    "pdf": {
      "version": "1.10.100",
      "info": {
        "PDFFormatVersion": "1.4",
        "IsAcroFormPresent": false,
        "IsXFAPresent": false,
        "Title": "",
        "Creator": "wkhtmltopdf 0.12.6",
        "Producer": "Qt 5.15.2",
        "CreationDate": "D:20240129111114Z"
      },
      "metadata": null,
      "totalPages": 130
    },
    "loc": {
      "pageNumber": 1,
      "lines": {
        "from": 1,
        "to": 35
      }
    }
  }
}
```

Sources: [backend/src/sample_docs.json:1-27]()

### Test Vectors

For integration tests, documents with specific content are created and stored in the Supabase vector database:

```typescript
const testDocs = [
  new Document({
    pageContent:
      'Project XYZ-123 was initiated on March 15, 2024, with a budget of $2.5M...',
    metadata: { source: 'test', topic: 'project_report', id: 'test_xyz123' },
  }),
  new Document({
    pageContent:
      'The quarterly security audit for Q1 2024 identified 17 low-priority vulnerabilities...',
    metadata: { source: 'test', topic: 'security_audit', id: 'test_audit_q1_2024' },
  }),
];
```

This approach allows tests to verify that the retrieval system can find and use specific information in its responses.

Sources: [backend/__tests__/retrieval_graph/integration.test.ts:69-89]()

## Running Tests

Tests can be run using npm scripts defined in the package configuration:

```bash
# Run all tests
npm test

# Run specific test suites
npm test -- retrieval_graph/integration
npm test -- ingestion_graph/state
```

For integration tests that require external services, environment variables must be set:

```bash
# Create a .env file in the backend directory with:
OPENAI_API_KEY=your_openai_api_key
SUPABASE_URL=your_supabase_url
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key
```

The tests include conditional execution that will skip tests requiring these variables if they are not set, with appropriate warning messages.

Sources: [backend/__tests__/retrieval_graph/integration.test.ts:11-21](), [backend/__tests__/retrieval_graph/integration.test.ts:134-143]()

---

# Page: Extending the System

# Extending the System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [frontend/constants/graphConfigs.ts](frontend/constants/graphConfigs.ts)
- [frontend/types/graphTypes.ts](frontend/types/graphTypes.ts)

</details>



This document provides a technical guide for extending the AI PDF Chatbot with new features, integrations, or customizations. It covers the key extension points in both the frontend and backend components, focusing on practical implementation approaches.

For information about testing your extensions, see [Testing](#5.1).

## Extension Points Overview

The AI PDF Chatbot is designed with several key extension points that allow developers to modify behavior without changing core logic.

```mermaid
flowchart TD
    subgraph "Extension Points"
        E1["Backend Configuration"]
        E2["Prompt Templates"]
        E3["Retrieval Logic"]
        E4["LLM Providers"]
        E5["Vector Stores"]
        E6["Frontend Configuration"]
        E7["UI Components"]
    end

    subgraph "System Components"
        C1["Ingestion Graph"]
        C2["Retrieval Graph"]
        C3["Vector Database"]
        C4["Language Models"]
        C5["Frontend UI"]
        C6["API Routes"]
    end

    E1 --> C1
    E1 --> C2
    E2 --> C2
    E3 --> C2
    E3 --> C3
    E4 --> C4
    E5 --> C3
    E6 --> C5
    E6 --> C6
    E7 --> C5
```

Sources: [README.md:237-246]()

## Configuration Architecture

The system uses a layered configuration architecture that allows for customization at different levels.

```mermaid
classDiagram
    class BaseConfiguration {
        +retrieverProvider?: string
        +filterKwargs?: Record<string, any>
        +k?: number
    }
    
    class AgentConfiguration {
        +queryModel?: string
    }
    
    class IndexConfiguration {
        +docsFile?: string
        +useSampleDocs?: boolean
    }
    
    BaseConfiguration <|-- AgentConfiguration
    BaseConfiguration <|-- IndexConfiguration
    
    AgentConfiguration --> "retrievalAssistantStreamConfig"
    IndexConfiguration --> "indexConfig"
```

Sources: [frontend/types/graphTypes.ts:59-99](), [frontend/constants/graphConfigs.ts:1-18]()

## Customizing Backend Components

### Modifying Configuration Settings

The system uses a centralized configuration system to control behavior of both the ingestion and retrieval graphs.

#### Base Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `retrieverProvider` | string | 'supabase' | Vector store provider for document retrieval |
| `filterKwargs` | object | {} | Additional filtering arguments for the retriever |
| `k` | number | 5 | Number of documents to retrieve for each query |

#### Agent-Specific Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `queryModel` | string | 'openai/gpt-4o-mini' | LLM used for processing and refining queries |

#### Index-Specific Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `docsFile` | string | undefined | Path to JSON file containing default documents |
| `useSampleDocs` | boolean | false | Whether to use sample documents for indexing |

Sources: [frontend/types/graphTypes.ts:59-99](), [frontend/constants/graphConfigs.ts:1-18]()

### Adding New LLM Providers

The system currently uses OpenAI models, but can be extended to support other providers:

1. Add the provider's SDK as a dependency
2. Create a new model factory function in the configuration
3. Update the agent configuration to use the new provider
4. Ensure the prompt templates are compatible with the new model

### Adding New Vector Store Providers

To add support for vector stores beyond Supabase:

1. Implement a new retriever function for the vector store
2. Update the `makeRetriever` function to handle the new provider
3. Add the new provider type to the configuration interface
4. Configure environment variables for the new provider

## Customizing Frontend Components

### Modifying Graph Configurations

The frontend sends configuration to the backend graphs through constants defined in `graphConfigs.ts`.

To modify default graph configurations:

```typescript
// Example of customizing the retrieval configuration
export const retrievalAssistantStreamConfig: StreamConfigurables = {
  queryModel: 'openai/gpt-4o-mini', // Change LLM model
  retrieverProvider: 'supabase',    // Change vector store  
  k: 5,                            // Change number of results
};
```

Sources: [frontend/constants/graphConfigs.ts:6-10]()

### Extending File Upload Logic

The file upload logic in `/api/ingest` route can be extended to:

1. Support additional file formats beyond PDF
2. Implement custom validation rules
3. Add pre-processing steps before ingestion
4. Implement custom error handling and user feedback

## Integration Points Diagram

```mermaid
flowchart TD
    subgraph "Frontend Layer"
        UI["Chat UI"]
        GraphConfigs["graphConfigs.ts\nConfiguration Constants"]
        ApiRoutes["API Routes\n/api/ingest\n/api/chat"]
    end
    
    subgraph "Backend Layer"
        RetrievalGraph["retrieval_graph.ts\nQuery Processing"]
        IngestionGraph["ingestion_graph.ts\nDocument Processing"]
        ConfigSystem["configuration.ts\nSystem Configuration"]
        Prompts["prompts.ts\nLLM Instructions"]
    end
    
    subgraph "External Services"
        VectorDB["Supabase Vector Store"]
        LLMProvider["OpenAI API"]
    end
    
    UI --> GraphConfigs
    UI --> ApiRoutes
    ApiRoutes --> RetrievalGraph
    ApiRoutes --> IngestionGraph
    
    RetrievalGraph --> ConfigSystem
    IngestionGraph --> ConfigSystem
    RetrievalGraph --> Prompts
    
    RetrievalGraph --> VectorDB
    RetrievalGraph --> LLMProvider
    IngestionGraph --> VectorDB
    IngestionGraph --> LLMProvider
    
    E1["Vector DB Extension Point"] -.-> VectorDB
    E2["LLM Extension Point"] -.-> LLMProvider
    E3["Prompt Extension Point"] -.-> Prompts
    E4["Config Extension Point"] -.-> ConfigSystem
    E5["UI Extension Point"] -.-> UI
```

Sources: [README.md:67-72]()

## Extending Prompt Templates

The system's behavior is largely determined by prompt templates that guide the LLM. These can be modified to:

1. Change the agent's response style
2. Add new capabilities
3. Improve context handling
4. Customize source citation formatting

## Common Extension Scenarios

### Adding Support for a New LLM Provider

1. Install the provider's SDK
2. Create a model factory in the configuration
3. Update environment variables
4. Test with sample queries

### Implementing a New Document Type

1. Add a parser for the new document type
2. Extend the ingestion graph to handle the new format
3. Update file upload constraints
4. Test with sample documents

### Customizing Response Format

1. Modify the prompt templates for generation
2. Update the UI components to display the new format
3. Test with various query types

## Deployment Considerations

When deploying extensions:

1. Update environment variables to include new service credentials
2. Test extensions thoroughly in a staging environment
3. Consider backward compatibility with existing data
4. Update documentation to reflect new capabilities

Sources: [README.md:228-232]()

## Best Practices

1. **Configuration First**: Try to implement extensions through configuration before modifying code.
2. **Test Incrementally**: Test each extension point in isolation before integrating.
3. **Use LangGraph Studio**: Leverage the Studio UI to debug and visualize workflow changes.
4. **Consider Tracing**: Enable LangSmith tracing to understand how your extensions impact the system.
5. **Document Changes**: Update relevant documentation when adding significant extensions.

Sources: [README.md:174](), [README.md:273-275]()
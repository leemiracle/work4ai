<!-- source: DeepWiki mcp.deepwiki.com · repo mayooear/ai-pdf-chatbot-langchain · page 3 Frontend · fetched 2026-11-19 -->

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


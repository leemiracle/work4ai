<!-- source: DeepWiki mcp.deepwiki.com · repo netease-youdao/QAnything · page 8 Frontend Application · fetched 2026-11-19 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [front_end/.env.development](front_end/.env.development)
- [front_end/.env.production](front_end/.env.production)
- [front_end/src/components/AddInput.vue](front_end/src/components/AddInput.vue)
- [front_end/src/components/AddKnowledgeDialog.vue](front_end/src/components/AddKnowledgeDialog.vue)
- [front_end/src/components/Chat.vue](front_end/src/components/Chat.vue)
- [front_end/src/components/DefaultModal.vue](front_end/src/components/DefaultModal.vue)
- [front_end/src/components/Defaultpage.vue](front_end/src/components/Defaultpage.vue)
- [front_end/src/components/DeleteModal.vue](front_end/src/components/DeleteModal.vue)
- [front_end/src/components/FileUploadDialog.vue](front_end/src/components/FileUploadDialog.vue)
- [front_end/src/components/Head.vue](front_end/src/components/Head.vue)
- [front_end/src/components/NewAddKnowledgeDialog.vue](front_end/src/components/NewAddKnowledgeDialog.vue)
- [front_end/src/components/OptionList.vue](front_end/src/components/OptionList.vue)
- [front_end/src/components/SiderCard.vue](front_end/src/components/SiderCard.vue)
- [front_end/src/components/UploadDom.vue](front_end/src/components/UploadDom.vue)
- [front_end/src/components/UploadInput.vue](front_end/src/components/UploadInput.vue)
- [front_end/src/components/UrlUploadDialog.vue](front_end/src/components/UrlUploadDialog.vue)
- [front_end/src/services/axiosInterceptor/index.ts](front_end/src/services/axiosInterceptor/index.ts)
- [front_end/src/services/axiosInterceptor/interceptors/forceRetry.ts](front_end/src/services/axiosInterceptor/interceptors/forceRetry.ts)
- [front_end/src/services/index.ts](front_end/src/services/index.ts)
- [front_end/src/store/useKnowledgeBase.ts](front_end/src/store/useKnowledgeBase.ts)
- [front_end/src/store/useKnowledgeModal.ts](front_end/src/store/useKnowledgeModal.ts)
- [front_end/src/store/useOptiionList.ts](front_end/src/store/useOptiionList.ts)
- [front_end/vite.config.ts](front_end/vite.config.ts)

</details>



The QAnything frontend application is a web interface built with modern web technologies that enables users to interact with the QAnything system. It provides interfaces for knowledge base management, document upload, and question answering through an intuitive chat interface.

## Technology Stack

The frontend is built using the following technologies:

- **Vue 3**: JavaScript framework for building the user interface
- **Vite**: Build tool for fast development and optimized production builds
- **Pinia**: State management library for Vue applications
- **Ant Design Vue**: UI component library providing visual elements
- **Axios**: HTTP client for making API requests

Sources:
- [front_end/vite.config.ts]()
- [front_end/src/services/index.ts]()
- [front_end/src/store/useKnowledgeBase.ts]()

## Architecture Overview

```mermaid
graph TD
    subgraph "User Interface"
        UI["Web UI"]
        Chat["Chat Interface"]
        KBManagement["Knowledge Base Management"]
        DocManagement["Document Management"]
    end
    
    subgraph "State Management"
        StoreKB["useKnowledgeBase Store"]
        StoreChat["useChat Store"]
        StoreModal["useKnowledgeModal Store"]
        StoreOption["useOptionList Store"]
    end
    
    subgraph "API Services"
        APIService["API Service Layer"]
        AxiosInterceptor["Axios Interceptor"]
    end
    
    UI --> Chat
    UI --> KBManagement
    UI --> DocManagement
    
    Chat --> StoreChat
    KBManagement --> StoreKB
    KBManagement --> StoreModal
    DocManagement --> StoreOption
    
    StoreChat --> APIService
    StoreKB --> APIService
    StoreModal --> APIService
    StoreOption --> APIService
    
    APIService --> AxiosInterceptor
    AxiosInterceptor --> BackendAPI["QAnything Backend API"]
```

Sources:
- [front_end/src/services/index.ts]()
- [front_end/src/services/axiosInterceptor/index.ts]()
- [front_end/src/store/useKnowledgeBase.ts]()
- [front_end/src/store/useKnowledgeModal.ts]()
- [front_end/src/store/useOptiionList.ts]()

## Key Components

### 1. Chat Interface

The Chat component is the core interaction point for users to ask questions and receive answers from the QAnything system.

```mermaid
sequenceDiagram
    participant User
    participant ChatComponent as "Chat.vue"
    participant ChatStore as "useChat Store"
    participant FetchEventSource
    participant BackendAPI as "QAnything API"
    
    User->>ChatComponent: Enters question
    ChatComponent->>ChatStore: Updates question
    User->>ChatComponent: Clicks Send
    
    ChatComponent->>ChatComponent: addQuestion()
    Note over ChatComponent: Adds user question to UI
    
    ChatComponent->>ChatComponent: addAnswer()
    Note over ChatComponent: Prepares empty answer container
    
    ChatComponent->>FetchEventSource: Calls fetchEventSource to API
    FetchEventSource->>BackendAPI: POST /local_doc_qa/local_doc_chat
    
    BackendAPI-->>FetchEventSource: Stream response chunks
    
    loop For each response chunk
        FetchEventSource-->>ChatComponent: Process chunk
        ChatComponent->>ChatComponent: Updates answer incrementally
        ChatComponent-->>User: Shows streaming answer
    end
    
    ChatComponent->>ChatComponent: Updates source documents
    ChatComponent-->>User: Shows source references
```

The Chat component handles:
- Sending questions to the backend
- Streaming responses for real-time display
- Displaying source documents that informed the answer
- Managing chat history
- Providing feedback controls (like, dislike, regenerate)

Sources:
- [front_end/src/components/Chat.vue:247-659]()

### 2. File Upload Dialog

The FileUploadDialog component allows users to upload documents to a knowledge base.

```mermaid
flowchart TD
    Start["User Opens Upload Dialog"] --> FileInput["User Selects Files"]
    FileInput --> ValidateFiles["Validate File Types and Size"]
    
    ValidateFiles -- "Valid Files" --> PrepareFormData["Prepare FormData"]
    ValidateFiles -- "Invalid Files" --> ShowError["Show Error Message"]
    
    PrepareFormData --> UploadAPI["POST to /local_doc_qa/upload_files"]
    UploadAPI --> ProcessResponse["Process API Response"]
    
    ProcessResponse -- "Success" --> UpdateFileList["Update File List"]
    ProcessResponse -- "Error" --> ShowUploadError["Show Upload Error"]
    
    UpdateFileList --> NotifySuccess["Notify Upload Complete"]
    
    NotifySuccess --> End["Close Dialog"]
    ShowUploadError --> End
    ShowError --> End
```

Key features:
- File type validation
- Size limits enforcement
- Progress indication
- Error handling

Sources:
- [front_end/src/components/FileUploadDialog.vue:10-353]()

### 3. Knowledge Base Management

The knowledge base management components handle the creation, editing, and deletion of knowledge bases.

Key components include:
- SiderCard: Displays knowledge bases and provides management options
- AddKnowledgeDialog: Dialog for creating new knowledge bases
- DeleteModal: Confirmation dialog for deleting knowledge bases

Sources:
- [front_end/src/components/SiderCard.vue]()
- [front_end/src/components/AddKnowledgeDialog.vue]()
- [front_end/src/components/DeleteModal.vue]()

### 4. Document Management

The OptionList component provides a table interface for managing documents within a knowledge base:

- Viewing document status
- Deleting documents
- Viewing document details
- Managing document tags

Sources:
- [front_end/src/components/OptionList.vue:10-230]()

## State Management

QAnything frontend uses Pinia for state management with several stores for different domains:

```mermaid
graph TD
    subgraph "Pinia Stores"
        KnowledgeBaseStore["useKnowledgeBase
        - Manages knowledge base list
        - Tracks current/selected KB
        - Handles KB operations"]
        
        KnowledgeModalStore["useKnowledgeModal
        - Controls KB dialog visibility
        - Manages dialog state
        - Handles file list for upload"]
        
        OptionListStore["useOptionList
        - Manages document list
        - Handles document status
        - Controls pagination"]
        
        ChatStore["useChat
        - Manages chat history
        - Handles question/answer state
        - Controls chat modals"]
        
        HomeChat["useHomeChat
        - Manages QA list
        - Handles history list"]
        
        UploadFiles["useUploadFiles
        - Manages file upload state"]
    end
    
    Component1["Vue Components"] --> KnowledgeBaseStore
    Component1 --> KnowledgeModalStore
    Component2["Vue Components"] --> OptionListStore
    Component2 --> ChatStore
    Component3["Vue Components"] --> HomeChat
    Component3 --> UploadFiles
```

Sources:
- [front_end/src/store/useKnowledgeBase.ts]()
- [front_end/src/store/useKnowledgeModal.ts]()
- [front_end/src/store/useOptiionList.ts]()

## API Integration

The frontend communicates with the backend API through a centralized service layer. The main entry point is `services/index.ts` which provides methods for making GET and POST requests.

```mermaid
graph TD
    Components["Vue Components"] --> Stores["Pinia Stores"]
    Stores --> APIService["API Service
    (services/index.ts)"]
    APIService --> AxiosInterceptor["Axios Interceptor
    (services/axiosInterceptor/index.ts)"]
    AxiosInterceptor --> BackendAPI["QAnything Backend API"]
    
    subgraph "Key API Endpoints"
        E1["POST /local_doc_qa/upload_files
        (File upload)"]
        E2["POST /local_doc_qa/local_doc_chat
        (Question answering)"]
        E3["GET/POST Knowledge Base endpoints
        (KB management)"]
        E4["GET/POST File management endpoints"]
    end
    
    BackendAPI --> E1
    BackendAPI --> E2
    BackendAPI --> E3
    BackendAPI --> E4
```

### API Service Implementation

The API service provides two main methods:
- `get`: For making GET requests with query parameters
- `post`: For making POST requests with a request body

The service handles common concerns like:
- Base URL configuration
- Authentication
- Error handling
- Response transformation

Sources:
- [front_end/src/services/index.ts:16-84]()
- [front_end/src/services/axiosInterceptor/index.ts]()

## Environment Configuration

The frontend application is configured through environment variables that control settings like API endpoints and base paths.

**Development Environment**:
```
VITE_APP_API_HOST=/api
VITE_APP_API_PREFIX=/api
VITE_APP_WEB_PREFIX=/qanything
VITE_APP_MODE=dev
```

**Production Environment**:
```
VITE_APP_API_HOST=/api
VITE_APP_API_PREFIX=/api
VITE_APP_WEB_PREFIX=/qanything
VITE_APP_MODE=prod
```

These environment variables are used in configuration files and throughout the application to adjust behavior based on the deployment environment.

Sources:
- [front_end/.env.development]()
- [front_end/.env.production]()
- [front_end/vite.config.ts:77-173]()

## Key User Flows

### Question Answering Flow

1. User selects one or more knowledge bases
2. User enters a question in the chat interface
3. Frontend sends the question to the backend, along with selected knowledge base IDs
4. Backend processes the question and returns an answer with source documents
5. Frontend displays the answer and source documents
6. User can interact with the answer (like, dislike, copy, regenerate)

### Document Upload Flow

1. User selects a knowledge base
2. User opens the file upload dialog
3. User selects files to upload
4. Frontend validates files and sends them to the backend
5. Backend processes files and returns status
6. Frontend displays upload status and refreshes document list
7. User can view document details and manage documents

## Deployment Configuration

The frontend application is built and deployed as a static application. The Vite configuration in `vite.config.ts` defines build settings:

- Output directory: `dist/qanything`
- Production optimizations:
  - Minification using Terser
  - Removal of console logs and debugger statements
  - Image optimization

The application is designed to be deployed behind a web server, with the base path configured through the `VITE_APP_WEB_PREFIX` environment variable.

Sources:
- [front_end/vite.config.ts:139-148]()

## Internationalization

The frontend supports multiple languages (English and Chinese) through a language system. Language strings are loaded from a language file, and the current language is stored in the `useLanguage` store.

Sources:
- [front_end/src/components/Head.vue:119-122]()
- [front_end/src/components/Chat.vue:242]()

## Conclusion

The QAnything frontend application provides a comprehensive user interface for interacting with the QAnything system. It leverages modern web technologies and follows best practices for architecture, state management, and API integration.

For more information about specific components and subsystems:
- To understand how the frontend connects to the backend API, see [API Server](#3.2)
- For information about the document processing pipeline that handles uploaded files, see [Document Processing Pipeline](#4)

---


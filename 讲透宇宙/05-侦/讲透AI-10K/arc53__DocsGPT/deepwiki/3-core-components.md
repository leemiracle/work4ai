<!-- source: DeepWiki mcp.deepwiki.com · repo arc53/DocsGPT · page 3 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/Hero.tsx](frontend/src/Hero.tsx)
- [frontend/src/Navigation.tsx](frontend/src/Navigation.tsx)
- [frontend/src/conversation/Conversation.tsx](frontend/src/conversation/Conversation.tsx)
- [frontend/src/conversation/ConversationBubble.tsx](frontend/src/conversation/ConversationBubble.tsx)
- [frontend/src/conversation/ConversationMessages.tsx](frontend/src/conversation/ConversationMessages.tsx)
- [frontend/src/conversation/conversationModels.ts](frontend/src/conversation/conversationModels.ts)
- [frontend/src/conversation/conversationSlice.ts](frontend/src/conversation/conversationSlice.ts)
- [frontend/src/hooks/index.ts](frontend/src/hooks/index.ts)
- [frontend/src/index.css](frontend/src/index.css)

</details>



This page provides a technical overview of the core components that make up the DocsGPT system. It explains the main building blocks of both frontend and backend, their responsibilities, and how they interact with each other. For installation instructions, see [Installation and Setup](#1.2). For a higher-level system architecture overview, see [System Architecture](#2).

## Component Overview

DocsGPT is composed of several key components that work together to provide document retrieval, conversation management, and AI-powered responses. The following diagram illustrates the main components and their relationships:

```mermaid
graph TD
    subgraph "Frontend Components"
        UI["Conversation UI"]
        Nav["Navigation System"]
        Settings["Settings Panel"]
        Upload["Document Upload"]
    end
    
    subgraph "Backend Components"
        API["Flask API Server"]
        RAG["RAG System"]
        subgraph "Retriever System"
            CR["Classic RAG"]
            DS["DuckDuck Search"]
            BS["Brave Search"]
        end
        LLM["LLM Abstraction Layer"]
    end
    
    subgraph "Storage"
        MongoDB[(MongoDB)]
        VectorStore["Vector Stores<br>(FAISS/Elasticsearch/MongoDB)"]
    end
    
    subgraph "External Services"
        LLMProviders["LLM Providers<br>(OpenAI, Google, Anthropic, etc.)"]
    end
    
    UI --> API
    Nav --> API
    Settings --> API
    Upload --> API
    
    API --> RAG
    RAG --> Retriever
    Retriever --> CR
    Retriever --> DS
    Retriever --> BS
    
    CR --> VectorStore
    RAG --> LLM
    LLM --> LLMProviders
    
    API --> MongoDB
```

Sources: [application/api/answer/routes.py:1-654](). [application/retriever/classic_rag.py:1-122](), [application/retriever/duckduck_search.py:1-112](), [application/retriever/brave_search.py:1-113]()

## Frontend Components

The frontend of DocsGPT is built with React, TypeScript, and Vite. It provides an intuitive interface for users to interact with the system, manage documents, and have AI-powered conversations.

### Conversation Interface

The conversation interface is the central component where users interact with the AI. It consists of several key parts:

1. **Conversation Component**: Manages the overall conversation state, handles question submissions, and coordinates with other components.
   - Implemented in [frontend/src/conversation/Conversation.tsx](). 
   - Uses Redux for state management through `conversationSlice`.

2. **ConversationBubble Component**: Renders individual messages in the conversation, including user questions, AI responses, sources, and feedback controls.
   - Implemented in [frontend/src/conversation/ConversationBubble.tsx]().
   - Handles rendering of markdown, code highlighting, math formulas, and tables.

3. **MessageInput Component**: Provides the input field for users to type their questions.

```mermaid
classDiagram
    class Conversation {
        -queries: Query[]
        -status: string
        -conversationId: string
        +handleQuestion(question, isRetry, index)
        +handleFeedback(query, feedback, index)
        +handleQuestionSubmission()
        +resetConversation()
    }
    
    class ConversationBubble {
        -message: string
        -type: MESSAGE_TYPE
        -feedback?: FEEDBACK
        -sources?: Source[]
        -toolCalls?: ToolCall[]
        +handleFeedback(feedback)
    }
    
    class MessageInput {
        -value: string
        -onChange(e)
        -onSubmit()
        -loading: boolean
    }
    
    class ConversationMessages {
        -queries: Query[]
        -status: string
        +handleQuestion()
        +handleFeedback()
    }
    
    Conversation --> ConversationMessages
    Conversation --> MessageInput
    ConversationMessages --> ConversationBubble
```

Sources: [frontend/src/conversation/Conversation.tsx:1-296](), [frontend/src/conversation/ConversationBubble.tsx:1-800]()

### Navigation System

The Navigation component provides the sidebar for navigating between different sections of the application, managing conversations, and accessing agents:

1. **Navigation Bar**: Shows the main navigation options, including recent conversations, agents, and settings.
   - Implemented in [frontend/src/Navigation.tsx]().
   - Handles conversation selection, deletion, and creation of new chats.

2. **Agent Management**: Provides access to AI agents that can perform specialized tasks.

```mermaid
graph TD
    subgraph "Navigation Component"
        NavMain["Navigation"]
        ConvList["Conversation List"]
        AgentList["Agents List"]
        SettingsNav["Settings Navigation"]
    end
    
    subgraph "Main Content"
        Conv["Conversation"]
        Settings["Settings Panel"]
        Agents["Agents Management"]
    end
    
    NavMain --> ConvList
    NavMain --> AgentList
    NavMain --> SettingsNav
    
    ConvList -- "Select Conversation" --> Conv
    AgentList -- "Select Agent" --> Conv
    SettingsNav -- "Navigate" --> Settings
```

Sources: [frontend/src/Navigation.tsx:1-521]()

## Backend Components

The backend of DocsGPT is built with Flask and provides the API endpoints, core RAG functionality, and integrations with various external services.

### Flask API Server

The Flask API server provides the endpoints for:

1. **Answer Generation**: Handles user questions and generates AI responses.
   - Main endpoint: `/stream` - Implemented in [application/api/answer/routes.py:366-541]()
   - Takes user questions, retrieves relevant document chunks, and generates AI responses

2. **User Operations**: Manages user-related operations like conversation management and document uploads.
   - Implemented in [application/api/user/routes.py]()
   - Endpoints for managing conversations, documents, and feedback

```mermaid
flowchart TD
    Client["Client"]
    
    subgraph "API Endpoints"
        StreamEndpoint["/stream"]
        AnswerEndpoint["/api/answer"]
        ConversationEndpoints["/api/get_conversations<br>/api/get_single_conversation<br>/api/update_conversation_name"]
        FeedbackEndpoint["/api/feedback"]
        UploadEndpoints["/api/upload<br>/api/remote"]
        SourcesEndpoints["/api/sources<br>/api/sources/paginated"]
    end
    
    Client --> StreamEndpoint
    Client --> AnswerEndpoint
    Client --> ConversationEndpoints
    Client --> FeedbackEndpoint
    Client --> UploadEndpoints
    Client --> SourcesEndpoints
    
    StreamEndpoint --> CompleteStream["complete_stream()"]
    AnswerEndpoint --> AgentCreator["AgentCreator.create_agent()"]
    
    CompleteStream --> RetrieverCreator["RetrieverCreator.create_retriever()"]
    CompleteStream --> SaveConversation["save_conversation()"]
    
    AgentCreator --> RetrieverCreator
```

Sources: [application/api/answer/routes.py:1-654](), [application/api/user/routes.py:1-800]()

### RAG System Components

The Retrieval-Augmented Generation (RAG) system is a core component that enables AI responses to be grounded in document content:

1. **Retrievers**: Different implementations for retrieving relevant document chunks.
   - `ClassicRAG`: Uses vector store for semantic search ([application/retriever/classic_rag.py]())
   - `DuckDuckSearch`: Uses the DuckDuckGo search API ([application/retriever/duckduck_search.py]())
   - `BraveRetSearch`: Uses the Brave search API ([application/retriever/brave_search.py]())

2. **Vector Store Integration**: Manages embeddings and vector search.
   - Abstract via `VectorCreator` to support FAISS, Elasticsearch, and MongoDB

```mermaid
classDiagram
    class BaseRetriever {
        <<abstract>>
        +search(query: string)
        +gen()
        +get_params()
    }
    
    class ClassicRAG {
        -vectorstore: string
        -question: string
        -chat_history: list
        -prompt: string
        -chunks: int
        +_rephrase_query()
        +_get_data()
        +search(query: string)
    }
    
    class DuckDuckSearch {
        -question: string
        -source: dict
        -chat_history: list
        -prompt: string
        -chunks: int
        +_get_data()
        +search(query: string)
        +gen()
    }
    
    class BraveRetSearch {
        -question: string
        -source: dict
        -chat_history: list
        -prompt: string
        -chunks: int
        +_get_data()
        +search(query: string)
        +gen()
    }
    
    BaseRetriever <|-- ClassicRAG
    BaseRetriever <|-- DuckDuckSearch
    BaseRetriever <|-- BraveRetSearch
```

Sources: [application/retriever/classic_rag.py:1-122](), [application/retriever/duckduck_search.py:1-112](), [application/retriever/brave_search.py:1-113]()

### LLM Integration System

The LLM Integration System provides a unified interface to multiple Large Language Model providers:

1. **BaseLLM**: Abstract base class defining the interface for all LLM implementations.
   - Implemented in [application/llm/base.py]()
   - Defines core methods like `gen()` and `gen_stream()`

2. **LLM Implementations**: Concrete implementations for various LLM providers.
   - OpenAI, Google, Anthropic, HuggingFace, etc.

3. **LLMCreator**: Factory class for creating LLM instances.
   - Implemented in [application/llm/llm_creator.py]()
   - Creates the appropriate LLM implementation based on configuration

```mermaid
classDiagram
    class BaseLLM {
        <<abstract>>
        +gen(model, messages, stream, tools)
        +gen_stream(model, messages, stream, tools)
        #_raw_gen(model, messages, stream, tools)
        #_raw_gen_stream(model, messages, stream, tools)
    }
    
    class LLMCreator {
        +create_llm(type, api_key, user_api_key, decoded_token)
    }
    
    class OpenAILLM {
        -api_key: string
        -user_api_key: string
        +_raw_gen(model, messages, stream, tools)
        +_raw_gen_stream(model, messages, stream, tools)
    }
    
    class GoogleLLM {
        -api_key: string
        -user_api_key: string
        +_raw_gen(model, messages, stream, tools)
        +_raw_gen_stream(model, messages, stream, tools)
    }
    
    class AnthropicLLM {
        -api_key: string
        -user_api_key: string
        +_raw_gen(model, messages, stream, tools)
        +_raw_gen_stream(model, messages, stream, tools)
    }
    
    BaseLLM <|-- OpenAILLM
    BaseLLM <|-- GoogleLLM
    BaseLLM <|-- AnthropicLLM
    LLMCreator --> BaseLLM : creates
```

Sources: [application/llm/base.py:1-67](), [application/llm/llm_creator.py:1-36]()

## Data Storage Components

DocsGPT uses MongoDB for persistent storage and various vector stores for document embeddings and semantic search.

### MongoDB Collections

The system uses several MongoDB collections to store different types of data:

1. **conversations**: Stores user conversations with the AI.
2. **sources**: Stores metadata about document sources.
3. **prompts**: Stores custom prompts for different use cases.
4. **feedback**: Stores user feedback on AI responses.
5. **agents**: Stores agent configurations.
6. **token_usage**: Tracks token usage for API calls.
7. **shared_conversations**: Stores conversations that have been shared.
8. **user_logs**: Stores user activity logs.
9. **user_tools**: Stores user-defined tools.

```mermaid
erDiagram
    conversations {
        ObjectID _id
        string user
        datetime date
        string name
        array queries
        string agent_id
    }
    
    sources {
        ObjectID _id
        string user
        string name
        datetime date
        string retriever
        int tokens
    }
    
    agents {
        ObjectID _id
        string user
        string name
        string key
        string type
        DBRef source
        datetime last_used_at
    }
    
    token_usage {
        ObjectID _id
        string user_id
        string api_key
        int prompt_tokens
        int generated_tokens
        datetime timestamp
    }
    
    conversations ||--o{ agents : uses
    agents ||--o{ sources : references
```

Sources: [application/api/user/routes.py:25-35](), [application/api/answer/routes.py:25-32](), [application/core/mongo_db.py:1-25]()

### Vector Stores

Vector stores are used to store document embeddings for semantic search:

1. **FAISS**: Default vector store implementation for local deployments.
2. **Elasticsearch**: Alternative vector store for scalable deployments.
3. **MongoDB**: Vector store implementation using MongoDB's vector search capabilities.

```mermaid
graph TD
    subgraph "Document Processing"
        Upload["Upload Component"]
        IngestWorker["Ingest Worker"]
    end
    
    subgraph "Vector Stores"
        FAISS["FAISS Vector Store"]
        Elasticsearch["Elasticsearch"]
        MongoVectors["MongoDB Vector Collection"]
    end
    
    subgraph "Retrieval"
        ClassicRAG["ClassicRAG Retriever"]
    end
    
    Upload --> IngestWorker
    IngestWorker --> FAISS
    IngestWorker --> Elasticsearch
    IngestWorker --> MongoVectors
    
    ClassicRAG --> FAISS
    ClassicRAG --> Elasticsearch
    ClassicRAG --> MongoVectors
```

Sources: [application/retriever/classic_rag.py:78-101](), [application/api/user/routes.py:70-82]()

## State Management

DocsGPT uses Redux for state management in the frontend:

1. **conversationSlice**: Manages conversation state, including queries, responses, and conversation ID.
2. **preferenceSlice**: Manages user preferences, including API keys, selected documents, and UI settings.
3. **sharedConversationSlice**: Manages shared conversation state.

```mermaid
flowchart TD
    subgraph "Redux Store"
        conversation["conversationSlice<br>- queries<br>- status<br>- conversationId"]
        preference["preferenceSlice<br>- apiKey<br>- selectedDocs<br>- conversations<br>- token<br>- agents"]
        shared["sharedConversationSlice<br>- queries<br>- status"]
    end
    
    subgraph "Components"
        Conv["Conversation"]
        Nav["Navigation"]
        Settings["Settings"]
    end
    
    Conv <--> conversation
    Conv --> preference
    Nav <--> preference
    Nav --> conversation
    Settings <--> preference
```

Sources: [frontend/src/preferences/preferenceSlice.ts:1-190](), [frontend/src/store.ts:1-66](), [frontend/src/preferences/preferenceApi.ts:1-126]()

## Component Styling

DocsGPT uses Tailwind CSS for styling components:

1. **Tailwind Config**: Defines custom colors and extensions to the base Tailwind functionality.
   - Implemented in [frontend/tailwind.config.cjs]()

2. **Global Styles**: Global CSS styles defined in [frontend/src/index.css]()

3. **Component-Specific Styles**: Tailwind classes applied directly in component JSX.

The styling system uses a combination of:
- Light and dark mode support
- Responsive design for different screen sizes
- Custom color palette for consistent branding

```mermaid
graph TD
    TC["tailwind.config.cjs<br>Custom theme configuration"]
    GS["index.css<br>Global styles"]
    
    subgraph "Component Styling"
        InlineClasses["Inline Tailwind Classes"]
        DarkMode["Dark Mode Toggle"]
        Responsive["Responsive Breakpoints"]
    end
    
    TC --> InlineClasses
    GS --> InlineClasses
    GS --> DarkMode
    TC --> Responsive
```

Sources: [frontend/tailwind.config.cjs:1-87](), [frontend/src/index.css:1-562]()

## Integration Points

DocsGPT provides several integration points for extending functionality:

1. **LLM Provider Integration**: Add new LLM providers by implementing the `BaseLLM` interface.
2. **Retriever Integration**: Add new retrieval methods by implementing the `BaseRetriever` interface.
3. **Vector Store Integration**: Support additional vector stores through the `VectorCreator`.
4. **API Key Management**: Integration with external services via API keys.

This modular architecture allows DocsGPT to be extended and customized for different use cases and environments.

Sources: [application/llm/base.py:1-67](), [application/llm/llm_creator.py:1-36](), [application/usage.py:1-65](), [application/utils.py:1-112]()

---


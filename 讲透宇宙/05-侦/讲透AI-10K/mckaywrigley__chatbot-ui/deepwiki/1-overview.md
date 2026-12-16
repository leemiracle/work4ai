<!-- source: DeepWiki mcp.deepwiki.com · repo mckaywrigley/chatbot-ui · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



Chatbot UI is an open-source AI chat application that provides a clean, customizable interface for interacting with various Large Language Models (LLMs). This document introduces the Chatbot UI repository, its core functionality, and its high-level architecture. For detailed information about system architecture, refer to the [Architecture Overview](#1.1) page.

## Purpose and Key Features

Chatbot UI serves as a versatile interface for interacting with AI language models, allowing users to:

1. Connect to multiple LLM providers (OpenAI, Anthropic, Azure, Google, Mistral, etc.)
2. Organize conversations within customizable workspaces
3. Upload and process files for retrieval-augmented generation
4. Customize chat settings and model parameters
5. Self-host the application locally or on cloud platforms

The application is designed to be accessible for casual users while providing advanced features for power users, all within an open-source framework that can be extended and customized.

Sources: [README.md:1-25]()

## System Architecture

At its core, Chatbot UI is built on a modern web stack that integrates multiple systems to provide a seamless chat experience.

### High-Level Architecture Diagram

```mermaid
graph TD
    User((("User"))) --> UI["User Interface"]
    
    subgraph "Frontend Components"
        UI --> ChatUI["Chat Interface"]
        UI --> SidebarUI["Sidebar Navigation"]
        UI --> SettingsUI["Settings Interface"]
        
        ChatUI --> ChatInput["ChatInput Component"]
        ChatUI --> MessageDisplay["Message Component"]
        SidebarUI --> WorkspaceList["Workspace Components"]
        SidebarUI --> ChatList["Chat Components"]
    end
    
    subgraph "Core Logic"
        ChatInput --> ChatHandler["useChatHandler Hook"]
        ChatHandler --> ModelSelector["LLM Selection Logic"]
        ChatHandler --> MessageProcessor["Message Processing"]
        ChatHandler --> RetrievalSystem["Retrieval System"]
    end
    
    subgraph "API Routes"
        ModelSelector --> OpenAIRoute["/api/chat/openai"]
        ModelSelector --> AnthropicRoute["/api/chat/anthropic"]
        ModelSelector --> AzureRoute["/api/chat/azure"]
        ModelSelector --> MistralRoute["/api/chat/mistral"]
        ModelSelector --> OtherRoutes["Other LLM Routes"]
        RetrievalSystem --> FileProcessRoute["/api/retrieval/process"]
    end
    
    subgraph "External Services"
        OpenAIRoute --> OpenAIAPI["OpenAI API"]
        AnthropicRoute --> AnthropicAPI["Anthropic API"]
        AzureRoute --> AzureOpenAIAPI["Azure OpenAI API"]
        MistralRoute --> MistralAPI["Mistral AI API"]
        OtherRoutes --> OtherAPIs["Other LLM APIs"]
    end
    
    subgraph "Data Layer"
        UI <--> GlobalState["ChatbotUIContext"]
        ChatHandler <--> GlobalState
        GlobalState <--> Supabase["Supabase Backend"]
        
        Supabase --> ProfilesTable["profiles table"]
        Supabase --> WorkspacesTable["workspaces table"]
        Supabase --> ChatsTable["chats table"]
        Supabase --> MessagesTable["messages table"]
        Supabase --> FilesTable["files & file_items tables"]
    end
```

Sources: [README.md:91-101]()

### Data Flow for Chat Interactions

```mermaid
sequenceDiagram
    participant User
    participant ChatUI as "Chat Interface"
    participant ChatHandler as "useChatHandler"
    participant APIRoutes as "API Routes"
    participant LLMProvider as "LLM Provider API"
    participant Supabase as "Supabase Database"
    
    User->>ChatUI: Enter message
    ChatUI->>ChatHandler: Process user message
    ChatHandler->>Supabase: Create temporary message
    ChatHandler->>APIRoutes: Send prompt to appropriate route
    APIRoutes->>LLMProvider: Forward request to LLM
    LLMProvider-->>APIRoutes: Stream response
    APIRoutes-->>ChatHandler: Process response chunks
    ChatHandler-->>ChatUI: Update UI with response
    ChatHandler->>Supabase: Save completed chat and messages
    ChatUI->>User: Display formatted response
```

Sources: [README.md:91-101](), [package.json:67-98]()

## Core Components

Chatbot UI consists of several integrated systems that work together:

### Frontend Interface

Built with Next.js, React, and Tailwind CSS, the frontend provides:
- Chat interface for message interaction
- Sidebar for navigation between chats and workspaces
- Settings panels for user profile and model configuration
- File upload and management interface

Sources: [package.json:67-98](), [README.md:175-177]()

### Backend Services

The backend functionality is primarily managed through:
- Supabase for database storage, authentication, and file storage
- Next.js API routes for proxying requests to LLM providers
- File processing systems for handling different document types

Sources: [README.md:91-101](), [package.json:28-65]()

### LLM Integration

One of the key strengths of Chatbot UI is its support for multiple LLM providers:

| Provider | Integration Method | Key Dependencies |
|----------|-------------------|------------------|
| OpenAI | Direct API | openai package |
| Anthropic | Direct API | @anthropic-ai/sdk |
| Azure OpenAI | Direct API | @azure/openai |
| Google | Direct API | @google/generative-ai |
| Mistral | Direct API | @mistralai/mistralai |
| Local Models | Ollama | HTTP client |
| Others | Various | HTTP client |

Sources: [package.json:28-65](), [README.md:162-166]()

### File Handling System

Chatbot UI supports document processing for various file types:
- PDF processing using pdf-parse
- DOCX processing using mammoth
- Text chunking for retrieval
- Embedding generation for semantic search

Sources: [package.json:28-65](), [README.md:91-101]()

## Technical Stack

The application is built with a modern web development stack:

```mermaid
graph TD
    subgraph "Frontend"
        Next["Next.js"] --> React["React"]
        React --> RadixUI["Radix UI Components"]
        React --> TailwindCSS["Tailwind CSS"]
        React --> ReactHookForm["React Hook Form"]
    end
    
    subgraph "Backend"
        NextAPI["Next.js API Routes"] --> Supabase["Supabase Client"]
        Supabase --> Auth["Authentication"]
        Supabase --> DB["PostgreSQL Database"]
        Supabase --> Storage["File Storage"]
        NextAPI --> LLMClients["LLM Provider SDKs"]
    end
    
    subgraph "Development Tools"
        TypeScript["TypeScript"]
        ESLint["ESLint"]
        Prettier["Prettier"]
        Jest["Jest Testing"]
    end
    
    Frontend <--> NextAPI
```

Sources: [package.json:28-128](), [README.md:175-177]()

## Deployment Options

Chatbot UI can be deployed in two primary ways:

### Local Deployment

The application can be run locally using:
- Docker for Supabase local development
- Node.js for the Next.js application
- Optional Ollama integration for local models

Sources: [README.md:71-177]()

### Hosted Deployment

For production use, Chatbot UI can be deployed using:
- Supabase (hosted) for backend services
- Vercel for the Next.js frontend
- API keys for various LLM providers

Sources: [README.md:179-284]()

## Getting Started

For detailed information on setting up and deploying Chatbot UI, please refer to the [Setup and Deployment](#1.2) page, which provides step-by-step instructions for both local and hosted environments.

Sources: [README.md:71-284]()

---


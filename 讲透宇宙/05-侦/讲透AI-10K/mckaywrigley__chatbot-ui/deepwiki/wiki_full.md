# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/[locale]/[workspaceid]/chat/[chatid]/page.tsx](app/[locale]/[workspaceid]/chat/[chatid]/page.tsx)
- [app/[locale]/[workspaceid]/layout.tsx](app/[locale]/[workspaceid]/layout.tsx)
- [app/[locale]/[workspaceid]/page.tsx](app/[locale]/[workspaceid]/page.tsx)
- [app/[locale]/page.tsx](app/[locale]/page.tsx)
- [components/utility/global-state.tsx](components/utility/global-state.tsx)
- [components/utility/workspace-switcher.tsx](components/utility/workspace-switcher.tsx)
- [context/context.tsx](context/context.tsx)
- [middleware.ts](middleware.ts)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Chatbot UI architecture, illustrating the main components, their interactions, and data flow throughout the system. It focuses on the high-level structure and design decisions that form the foundation of the application.

For detailed setup and deployment information, see [Setup and Deployment](#1.2).

## System Overview

Chatbot UI is a modern web application built on Next.js that provides a sophisticated chat interface for interacting with multiple Large Language Model (LLM) providers. The system follows a client-side rendering approach with React components and uses Supabase for authentication, database, and storage services.

### High-Level Architecture

```mermaid
graph TD
    subgraph "Client Application"
        UI["User Interface"] --> Components["React Components"]
        Components --> GlobalState["Global State Management"]
        GlobalState --> ContextProvider["ChatbotUIContext Provider"]
    end
    
    subgraph "Backend Services"
        SupabaseAuth["Supabase Auth"]
        SupabaseDB["Supabase Database"]
        SupabaseStorage["Supabase Storage"]
        APIRoutes["API Routes"]
    end
    
    subgraph "External Services"
        LLMProviders["LLM Providers"]
        LLMProviders --> OpenAI["OpenAI"]
        LLMProviders --> Anthropic["Anthropic"]
        LLMProviders --> Azure["Azure OpenAI"]
        LLMProviders --> Google["Google Gemini"]
        LLMProviders --> Mistral["Mistral AI"]
        LLMProviders --> LocalModels["Local Models (Ollama)"]
        LLMProviders --> Other["Other Providers"]
    end
    
    UI <--> APIRoutes
    GlobalState <--> SupabaseAuth
    GlobalState <--> SupabaseDB
    GlobalState <--> SupabaseStorage
    APIRoutes <--> LLMProviders
```

Sources: [components/utility/global-state.tsx:1-331](), [middleware.ts:1-47](), [context/context.tsx:1-266]()

### Core Subsystems

The application consists of several interconnected subsystems:

1. **Authentication System**: Handles user authentication, registration, and session management
2. **LLM Integration System**: Provides a unified interface to multiple LLM providers
3. **Chat System**: Manages chat interactions, message processing, and streaming
4. **File and Retrieval System**: Handles file uploads, processing, and content retrieval
5. **Workspace System**: Organizes user data into separate workspaces
6. **State Management System**: Centralizes application state across components

## State Management Architecture

The application uses React's Context API for state management, with a centralized global state provider that makes state accessible throughout the component tree.

```mermaid
graph TD
    subgraph "Global State Management"
        GlobalState["GlobalState Component"]
        
        subgraph "State Categories"
            ProfileStore["Profile Store"]
            ItemsStore["Items Store"]
            ModelsStore["Models Store"]
            WorkspaceStore["Workspace Store"]
            ChatStore["Chat Store"]
            CommandStore["Command Store"]
            AttachmentStore["Attachments Store"]
            ToolStore["Tool Store"]
        end
        
        GlobalState --> ProfileStore
        GlobalState --> ItemsStore
        GlobalState --> ModelsStore
        GlobalState --> WorkspaceStore
        GlobalState --> ChatStore
        GlobalState --> CommandStore
        GlobalState --> AttachmentStore
        GlobalState --> ToolStore
        
        ItemsStore --> Assistants["assistants: Tables<'assistants'>[]"]
        ItemsStore --> Collections["collections: Tables<'collections'>[]"]
        ItemsStore --> Chats["chats: Tables<'chats'>[]"]
        ItemsStore --> Files["files: Tables<'files'>[]"]
        ItemsStore --> Folders["folders: Tables<'folders'>[]"]
        ItemsStore --> Models["models: Tables<'models'>[]"]
        ItemsStore --> Presets["presets: Tables<'presets'>[]"]
        ItemsStore --> Prompts["prompts: Tables<'prompts'>[]"]
        ItemsStore --> Tools["tools: Tables<'tools'>[]"]
        ItemsStore --> Workspaces["workspaces: Tables<'workspaces'>[]"]
        
        ChatStore --> UserInput["userInput: string"]
        ChatStore --> ChatMessages["chatMessages: ChatMessage[]"]
        ChatStore --> ChatSettings["chatSettings: ChatSettings"]
        ChatStore --> SelectedChat["selectedChat: Tables<'chats'> | null"]
        ChatStore --> IsGenerating["isGenerating: boolean"]
    end
    
    subgraph "Context Provider"
        ChatbotUIContext["ChatbotUIContext.Provider"]
    end
    
    GlobalState --> ChatbotUIContext
    
    subgraph "Components"
        Component1["Chat Components"]
        Component2["Settings Components"]
        Component3["Sidebar Components"]
    end
    
    ChatbotUIContext --> Component1
    ChatbotUIContext --> Component2
    ChatbotUIContext --> Component3
```

Sources: [components/utility/global-state.tsx:35-331](), [context/context.tsx:15-265]()

### State Store Categories

The global state is divided into logical categories:

| Store Category | Purpose | Key State Elements |
|----------------|---------|-------------------|
| Profile Store | User profile information | `profile` |
| Items Store | User-created items | `assistants`, `collections`, `chats`, `files`, etc. |
| Models Store | LLM configurations | `availableHostedModels`, `availableLocalModels`, etc. |
| Workspace Store | Current workspace data | `selectedWorkspace`, `workspaceImages` |
| Chat Store | Active chat state | `userInput`, `chatMessages`, `chatSettings`, etc. |
| Command Store | Chat input commands | `slashCommand`, `hashtagCommand`, etc. |
| Attachments Store | File attachments | `chatFiles`, `chatImages`, etc. |
| Tool Store | Tools integration | `selectedTools`, `toolInUse` |

The context provider makes all these state elements and their setter functions available to components throughout the application.

Sources: [components/utility/global-state.tsx:38-125](), [context/context.tsx:15-139]()

## Application Flow and Routing

The application follows a specific flow from initialization to rendering chat interfaces:

```mermaid
flowchart TD
    Start[Application Start] --> Middleware["middleware.ts (Auth Check)"]
    Middleware -- "Not Authenticated" --> LoginPage["Login Page"]
    Middleware -- "Authenticated" --> HomePage["Home Page"]
    
    LoginPage -- "Sign In" --> UserSetup{Has Onboarded?}
    UserSetup -- "No" --> SetupFlow["Setup Flow"]
    UserSetup -- "Yes" --> RedirectHome["Redirect to Home Workspace"]
    
    SetupFlow --> CreateHome["Create Home Workspace"]
    CreateHome --> RedirectHome
    
    RedirectHome --> WorkspaceLayout["Workspace Layout"]
    WorkspaceLayout --> FetchWorkspaceData["Fetch Workspace Data"]
    FetchWorkspaceData --> InitializeState["Initialize Global State"]
    InitializeState --> RenderUI["Render UI Components"]
    
    RenderUI --> Dashboard["Dashboard Component"]
    Dashboard --> WorkspacePage{Page Type?}
    
    WorkspacePage -- "Chat" --> ChatUI["Chat UI"]
    WorkspacePage -- "Settings" --> SettingsUI["Settings UI"]
    WorkspacePage -- "Other" --> OtherUI["Other UI Components"]
```

Sources: [middleware.ts:6-42](), [app/[locale]/[workspaceid]/layout.tsx:27-183](), [app/[locale]/page.tsx:1-28]()

### Route Structure

The application uses Next.js dynamic routing with the following route structure:

- `/`: Landing page
- `/login`: Authentication page
- `/setup`: User onboarding
- `/[locale]/[workspaceid]/`: Workspace root
- `/[locale]/[workspaceid]/chat`: Chat interface
- `/[locale]/[workspaceid]/chat/[chatid]`: Specific chat

The `[workspaceid]` parameter determines which workspace data to load, while the `[chatid]` parameter loads a specific chat conversation.

Sources: [middleware.ts:6-42](), [app/[locale]/[workspaceid]/page.tsx:1-15](), [app/[locale]/[workspaceid]/chat/[chatid]/page.tsx:1-7]()

## Workspace System

Workspaces are a core organizational unit, allowing users to segregate their data into distinct contexts.

```mermaid
graph TD
    User["User"] -- "has" --> HomeWorkspace["Home Workspace (is_home=true)"]
    User -- "has" --> Workspace1["Additional Workspaces"]
    User -- "has" --> Workspace2["Additional Workspaces"]
    
    subgraph "Workspace Structure"
        WorkspaceEntity["Workspace Entity (Tables<'workspaces'>)"]
        
        WorkspaceEntity -- "contains" --> WChats["Chats"]
        WorkspaceEntity -- "contains" --> WAssistants["Assistants"]
        WorkspaceEntity -- "contains" --> WCollections["Collections"]
        WorkspaceEntity -- "contains" --> WFiles["Files"]
        WorkspaceEntity -- "contains" --> WFolders["Folders"]
        WorkspaceEntity -- "contains" --> WPrompts["Prompts"]
        WorkspaceEntity -- "contains" --> WPresets["Presets"]
        WorkspaceEntity -- "contains" --> WTools["Tools"]
        WorkspaceEntity -- "contains" --> WModels["Models"]
        
        WorkspaceEntity -- "has" --> WMetadata["Metadata"]
        WMetadata -- "includes" --> WName["name: string"]
        WMetadata -- "includes" --> WDescription["description: string"]
        WMetadata -- "includes" --> WImage["image_path: string"]
        WMetadata -- "includes" --> WInstructions["instructions: string"]
        
        WorkspaceEntity -- "has" --> WDefaults["Default Settings"]
        WDefaults -- "includes" --> WDefaultModel["default_model: string"]
        WDefaults -- "includes" --> WDefaultPrompt["default_prompt: string"]
        WDefaults -- "includes" --> WDefaultTemp["default_temperature: number"]
        WDefaults -- "includes" --> WDefaultContext["default_context_length: number"]
    end
    
    WorkspaceSwitcher["WorkspaceSwitcher Component"] -- "allows selection" --> WorkspaceEntity
```

Sources: [components/utility/workspace-switcher.tsx:22-229](), [app/[locale]/[workspaceid]/layout.tsx:27-183]()

Each workspace contains its own set of items (chats, assistants, files, etc.) and has default settings that apply to new chats created within it. The `WorkspaceSwitcher` component allows users to navigate between workspaces.

## Data Loading Flow

When a workspace is loaded, the application follows a specific sequence to fetch and initialize data:

```mermaid
sequenceDiagram
    participant U as User
    participant R as Router
    participant WL as WorkspaceLayout
    participant GS as GlobalState
    participant SB as Supabase
    
    U->>R: Navigate to workspace
    R->>WL: Load workspace layout
    WL->>SB: Check authentication
    SB-->>WL: Session data
    
    alt Not authenticated
        WL->>R: Redirect to login
    else Authenticated
        WL->>SB: Fetch workspace by ID
        SB-->>WL: Workspace data
        WL->>GS: setSelectedWorkspace()
        
        WL->>SB: Fetch assistants
        SB-->>WL: Assistants data
        WL->>GS: setAssistants()
        
        WL->>SB: Fetch chats
        SB-->>WL: Chats data
        WL->>GS: setChats()
        
        WL->>SB: Fetch collections
        SB-->>WL: Collections data
        WL->>GS: setCollections()
        
        WL->>SB: Fetch files
        SB-->>WL: Files data
        WL->>GS: setFiles()
        
        WL->>SB: Fetch other workspace items
        SB-->>WL: Additional data
        WL->>GS: Update state with all items
        
        WL->>GS: Initialize chat settings
        WL->>U: Render workspace interface
    end
```

Sources: [app/[locale]/[workspaceid]/layout.tsx:62-176](), [components/utility/global-state.tsx:126-198]()

This data loading process ensures that all necessary data is available before rendering the workspace interface, creating a smooth user experience.

## Component Initialization

The application initializes in a specific sequence to ensure all components have access to the required data:

1. The `middleware.ts` file handles authentication and redirects
2. The `GlobalState` component initializes the application state
3. Workspace-specific layouts load workspace data
4. Individual page components render based on the route

### Global State Initialization

```mermaid
flowchart TD
    AppInit["App Initialization"] --> CreateGlobalState["Create GlobalState Component"]
    CreateGlobalState --> FetchStartingData["fetchStartingData()"]
    FetchStartingData --> GetSession["Get Supabase Session"]
    
    GetSession -- "Session Exists" --> GetProfile["Get User Profile"]
    GetSession -- "No Session" --> RedirectLogin["Redirect to Login"]
    
    GetProfile -- "Not Onboarded" --> RedirectSetup["Redirect to Setup"]
    GetProfile -- "Onboarded" --> GetWorkspaces["Get User Workspaces"]
    
    GetWorkspaces --> FetchWorkspaceImages["Fetch Workspace Images"]
    FetchWorkspaceImages --> FetchModels["Fetch Available Models"]
    
    FetchModels --> FetchHostedModels["Fetch Hosted Models"]
    FetchModels --> FetchLocalModels["Fetch Local Models (if configured)"]
    FetchModels --> FetchOpenRouterModels["Fetch OpenRouter Models (if configured)"]
    
    FetchHostedModels --> RenderProvider["Render ChatbotUIContext.Provider"]
    FetchLocalModels --> RenderProvider
    FetchOpenRouterModels --> RenderProvider
    
    RenderProvider --> ProvideState["Provide State to Child Components"]
```

Sources: [components/utility/global-state.tsx:126-198](), [components/utility/global-state.tsx:200-330]()

This initialization process ensures that all necessary data is loaded and made available through the context provider before rendering the application interface.

## Conclusion

The Chatbot UI architecture follows a well-structured pattern with clear separation of concerns. The application uses React's Context API for state management, Next.js for routing and API endpoints, and Supabase for backend services. The workspace system organizes user data effectively, while the modular approach to LLM integration allows for flexibility in supporting multiple providers.

The architecture is designed to be extensible, allowing for the addition of new features and providers without significant changes to the core structure. The global state management approach centralizes application state, making it accessible to all components and simplifying data flow throughout the application.

For more detailed information about specific subsystems, refer to:
- [LLM Integration System](#2)
- [Chat System](#3)
- [File and Retrieval System](#4)
- [User Interface](#5)
- [State Management](#6)

---

# Page: Setup and Deployment

# Setup and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.local.example](.env.local.example)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides a comprehensive guide on setting up and deploying the Chatbot UI application. It covers both local development setup and production deployment options. For information about the overall architecture of the application, see [Architecture Overview](#1.1).

## System Requirements

Before setting up Chatbot UI, ensure you have the following prerequisites installed:

- Node.js (compatible version, v18 recommended)
- npm (Node package manager)
- Docker (for running Supabase locally)
- Git

### Key Components

```mermaid
flowchart TD
    subgraph "Frontend"
        NextJS["Next.js Application"]
        UI["UI Components"]
        APIRoutes["API Route Handlers"]
    end
    
    subgraph "Backend"
        Supabase["Supabase"]
        DB[("PostgreSQL Database")]
        Auth["Authentication"]
        Storage["File Storage"]
    end
    
    subgraph "External Services"
        LLMProviders["LLM Providers"]
        OpenAI["OpenAI"]
        Anthropic["Anthropic"]
        Azure["Azure OpenAI"]
        GoogleGemini["Google Gemini"]
        Mistral["Mistral AI"]
        OllamaLocal["Ollama (Local Models)"]
    end
    
    NextJS --> UI
    NextJS --> APIRoutes
    APIRoutes --> Supabase
    Supabase --> DB
    Supabase --> Auth
    Supabase --> Storage
    APIRoutes --> LLMProviders
    LLMProviders --> OpenAI
    LLMProviders --> Anthropic
    LLMProviders --> Azure
    LLMProviders --> GoogleGemini
    LLMProviders --> Mistral
    LLMProviders --> OllamaLocal
```

Sources: [README.md:92-101]()

## Local Development Setup

Follow these steps to get Chatbot UI running in a local development environment.

### 1. Clone Repository

```bash
git clone https://github.com/mckaywrigley/chatbot-ui.git
```

### 2. Install Dependencies

Navigate to the project directory and install the required dependencies:

```bash
npm install
```

### 3. Setup Supabase Locally

Chatbot UI uses Supabase for database, authentication, and storage. Previously, the application used local browser storage, but it was limited by:
- Security issues
- Limited storage capacity
- Constraints on multi-modal use cases

#### Install Docker

Supabase requires Docker to run locally. Download and install Docker from the [official website](https://docs.docker.com/get-docker).

#### Install Supabase CLI

For MacOS/Linux:
```bash
brew install supabase/tap/supabase
```

For Windows:
```bash
scoop bucket add supabase https://github.com/supabase/scoop-bucket.git
scoop install supabase
```

#### Start Supabase

Start the local Supabase instance:
```bash
supabase start
```

Sources: [README.md:71-130]()

### 4. Configure Environment Variables

1. Create a local environment file:
```bash
cp .env.local.example .env.local
```

2. Get the required Supabase values:
```bash
supabase status
```

3. Use the values from the previous command to fill in your `.env.local` file:
   - Use `API URL` for `NEXT_PUBLIC_SUPABASE_URL`
   - Use `anon key` for `NEXT_PUBLIC_SUPABASE_ANON_KEY`
   - Use `service_role` for `SUPABASE_SERVICE_ROLE_KEY`

```mermaid
flowchart TD
    EnvFile[".env.local File"] --> SupabaseConfig["Supabase Configuration"]
    EnvFile --> LLMConfig["LLM Provider Configuration"]
    EnvFile --> GeneralConfig["General Configuration"]
    
    SupabaseConfig --> NEXT_PUBLIC_SUPABASE_URL["NEXT_PUBLIC_SUPABASE_URL"]
    SupabaseConfig --> NEXT_PUBLIC_SUPABASE_ANON_KEY["NEXT_PUBLIC_SUPABASE_ANON_KEY"]
    SupabaseConfig --> SUPABASE_SERVICE_ROLE_KEY["SUPABASE_SERVICE_ROLE_KEY"]
    
    LLMConfig --> OpenAIConfig["OpenAI Configuration"]
    LLMConfig --> AnthropicConfig["Anthropic Configuration"]
    LLMConfig --> AzureConfig["Azure Configuration"]
    LLMConfig --> OtherProviders["Other LLM Providers"]
    LLMConfig --> NEXT_PUBLIC_OLLAMA_URL["NEXT_PUBLIC_OLLAMA_URL"]
    
    OpenAIConfig --> OPENAI_API_KEY["OPENAI_API_KEY"]
    OpenAIConfig --> NEXT_PUBLIC_OPENAI_ORGANIZATION_ID["NEXT_PUBLIC_OPENAI_ORGANIZATION_ID"]
    
    AzureConfig --> AZURE_OPENAI_API_KEY["AZURE_OPENAI_API_KEY"]
    AzureConfig --> AZURE_OPENAI_ENDPOINT["AZURE_OPENAI_ENDPOINT"]
    AzureConfig --> AZURE_MODEL_DEPLOYMENTS["AZURE_GPT_*_NAME Variables"]
    
    GeneralConfig --> EMAIL_WHITELIST["EMAIL_WHITELIST"]
    GeneralConfig --> FILE_SIZE_LIMIT["NEXT_PUBLIC_USER_FILE_SIZE_LIMIT"]
```

Sources: [.env.local.example:1-36](), [README.md:134-152]()

### 5. Configure SQL Setup

In the migration file `supabase/migrations/20240108234540_setup.sql`, you need to update two values:
- `project_url` (line 53): Keep the default `http://supabase_kong_chatbotui:8000` unless you've changed your `project_id`
- `service_role_key` (line 54): Use the service role key value from `supabase status`

This configuration is important for proper storage file deletion.

Sources: [README.md:154-161]()

### 6. Install Ollama (Optional)

If you want to use local LLM models, install Ollama following the instructions on their GitHub repository.

### 7. Run the Application

Start the application in development mode:

```bash
npm run chat
```

This will:
1. Start Supabase
2. Generate database types
3. Start the Next.js development server

Your Chatbot UI instance should now be running at http://localhost:3000.

You can access the Supabase dashboard at http://localhost:54323/project/default/editor.

Sources: [README.md:163-176](), [package.json:6-7]()

## Hosted Deployment

Follow these steps to deploy Chatbot UI to a production environment.

### 1. Setup Backend with Supabase

#### Create a Supabase Project

1. Go to [Supabase](https://supabase.com/) and create a new project
2. Collect the following values from your project:
   - Project Ref (Reference ID from General settings)
   - Project ID (from the URL: https://supabase.com/dashboard/project/<YOUR_PROJECT_ID>/settings/general)
   - Project URL (from API Settings)
   - Anon key (from Project API keys)
   - Service role key (from Project API keys)

#### Configure Authentication

1. In the Supabase dashboard, navigate to Authentication → Providers
2. Ensure "Email" is enabled
3. You can optionally disable "Confirm email" for your personal instance

```mermaid
flowchart TD
    LocalSetup["Complete Local Setup Steps 1-4"] --> SetupBackend["Setup Backend with Supabase"]
    SetupBackend --> CreateProject["Create Supabase Project"]
    CreateProject --> ConfigAuth["Configure Authentication"]
    ConfigAuth --> ConnectDB["Connect to Hosted Database"]
    
    ConnectDB --> EditMigration["Edit Migration File"]
    ConnectDB --> LinkProject["Link Supabase Project"]
    ConnectDB --> PushDB["Push Database Schema"]
    
    PushDB --> FrontendDeploy["Deploy Frontend with Vercel"]
    FrontendDeploy --> ImportRepo["Import GitHub Repository"]
    FrontendDeploy --> ConfigEnv["Configure Environment Variables"]
    ConfigEnv --> Deploy["Deploy Application"]
```

Sources: [README.md:193-257]()

#### Connect to Hosted Database

1. Update the migration file `supabase/migrations/20240108234540_setup.sql`:
   - Set `project_url` to your Supabase Project URL
   - Set `service_role_key` to your Service Role Key

2. Link your Supabase project:
```bash
supabase login
supabase link --project-ref <project-id>
```

3. Push your database schema:
```bash
supabase db push
```

Sources: [README.md:231-256]()

### 2. Deploy Frontend with Vercel

1. Go to [Vercel](https://vercel.com/) and create a new project
2. Import your GitHub repository for your Chatbot UI instance
3. In the project Settings, set Framework Preset to "Next.js"
4. Configure environment variables using the values from your Supabase project:
   - `NEXT_PUBLIC_SUPABASE_URL`
   - `NEXT_PUBLIC_SUPABASE_ANON_KEY`
   - `SUPABASE_SERVICE_ROLE_KEY`
   - `NEXT_PUBLIC_OLLAMA_URL` (only if using local Ollama models)
   - Add any API keys for LLM providers you want to use globally

5. Deploy the application

Your hosted instance of Chatbot UI should now be accessible via the URL provided by Vercel.

Sources: [README.md:260-282]()

## Configuration Options

### Environment Variables

Chatbot UI uses environment variables for configuration. Here's a breakdown of the key variables:

| Category | Variable | Description |
|----------|----------|-------------|
| **Supabase** | `NEXT_PUBLIC_SUPABASE_URL` | URL of your Supabase project |
| | `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Anonymous key for client-side operations |
| | `SUPABASE_SERVICE_ROLE_KEY` | Service role key for admin operations |
| **Ollama** | `NEXT_PUBLIC_OLLAMA_URL` | URL for local Ollama models (default: http://localhost:11434) |
| **LLM APIs** | `OPENAI_API_KEY` | OpenAI API key |
| | `ANTHROPIC_API_KEY` | Anthropic API key |
| | `GOOGLE_GEMINI_API_KEY` | Google Gemini API key |
| | `MISTRAL_API_KEY` | Mistral AI API key |
| | `GROQ_API_KEY` | Groq API key |
| | `PERPLEXITY_API_KEY` | Perplexity API key |
| | `OPENROUTER_API_KEY` | OpenRouter API key |
| **Azure** | `AZURE_OPENAI_API_KEY` | Azure OpenAI API key |
| | `AZURE_OPENAI_ENDPOINT` | Azure OpenAI endpoint URL |
| | `AZURE_GPT_35_TURBO_NAME` | Azure deployment name for GPT-3.5 Turbo |
| | `AZURE_GPT_45_VISION_NAME` | Azure deployment name for GPT-4.5 Vision |
| | `AZURE_GPT_45_TURBO_NAME` | Azure deployment name for GPT-4.5 Turbo |
| | `AZURE_EMBEDDINGS_NAME` | Azure deployment name for embeddings |
| **Security** | `EMAIL_DOMAIN_WHITELIST` | Comma-separated list of allowed email domains |
| | `EMAIL_WHITELIST` | Comma-separated list of allowed email addresses |
| **File Uploads** | `NEXT_PUBLIC_USER_FILE_SIZE_LIMIT` | File size limit for uploads in bytes (default: 10MB) |

**Note**: Setting an API key in the environment variables makes it global for all users and disables the input field in user settings.

Sources: [.env.local.example:1-36](), [README.md:276-280]()

## Updating the Application

To update your Chatbot UI instance to the latest version:

```bash
npm run update
```

This will:
1. Pull the latest code from the main branch
2. Run database migrations
3. Update database type definitions

If you're running a hosted instance, you'll also need to apply migrations to your live database:

```bash
npm run db-push
```

Sources: [README.md:55-69](), [package.json:8-9]()

## Project Scripts

The project provides several helpful npm scripts for development and deployment:

| Script | Description |
|--------|-------------|
| `npm run chat` | Starts Supabase, generates DB types, and runs dev server |
| `npm run restart` | Stops and restarts Supabase and the dev server |
| `npm run update` | Updates the repo, runs migrations, and regenerates types |
| `npm run dev` | Starts Next.js development server |
| `npm run build` | Builds the Next.js application |
| `npm run start` | Starts the built Next.js application |
| `npm run db-reset` | Resets the Supabase database and regenerates types |
| `npm run db-migrate` | Runs Supabase migrations and regenerates types |
| `npm run db-types` | Generates TypeScript types from Supabase schema |
| `npm run db-pull` | Commits remote DB changes to migration files |
| `npm run db-push` | Pushes local migrations to the remote DB |

Sources: [package.json:5-26]()

## Setup Process Flow

```mermaid
flowchart TD
    Start["Start Setup"] --> Clone["Clone Repository"]
    Clone --> InstallDeps["Install Dependencies"]
    InstallDeps --> SetupChoice{"Setup Type"}
    
    SetupChoice -- "Local Development" --> InstallTools["Install Docker & Supabase CLI"]
    InstallTools --> StartSupabase["Start Supabase: supabase start"]
    StartSupabase --> ConfigEnvLocal["Configure .env.local File"]
    ConfigEnvLocal --> EditMigration["Edit Migration SQL File"]
    EditMigration --> RunApp["Run App: npm run chat"]
    
    SetupChoice -- "Production Deployment" --> SetupSupabaseCloud["Create Supabase Cloud Project"]
    SetupSupabaseCloud --> ConfigAuthSupabase["Configure Supabase Auth"]
    ConfigAuthSupabase --> LinkProject["Link Project: supabase link"]
    LinkProject --> PushDB["Push DB: supabase db push"]
    PushDB --> VercelSetup["Setup Vercel Project"]
    VercelSetup --> ConfigEnvVercel["Configure Vercel Environment Variables"]
    ConfigEnvVercel --> DeployVercel["Deploy on Vercel"]
```

Sources: [README.md:71-282]()

## Troubleshooting

### Common Issues

- **Supabase connection issues**: Ensure Docker is running and Supabase has started successfully.
- **Database migration errors**: Check the SQL file formatting and ensure the service role key is correct.
- **Environment variable problems**: Double-check that all required variables are properly set in your `.env.local` file.
- **API integration issues**: Verify that your API keys are valid and correctly formatted.

For more help, refer to the "Discussions" tab on the GitHub repository. Many common issues are already documented there.

Sources: [README.md:31-49]()

---

# Page: LLM Integration System

# LLM Integration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.husky/pre-commit](.husky/pre-commit)
- [app/api/chat/anthropic/route.ts](app/api/chat/anthropic/route.ts)
- [app/api/chat/mistral/route.ts](app/api/chat/mistral/route.ts)
- [app/api/chat/openai/route.ts](app/api/chat/openai/route.ts)
- [app/api/chat/openrouter/route.ts](app/api/chat/openrouter/route.ts)
- [app/api/chat/perplexity/route.ts](app/api/chat/perplexity/route.ts)
- [lib/chat-setting-limits.ts](lib/chat-setting-limits.ts)
- [lib/models/llm/groq-llm-list.ts](lib/models/llm/groq-llm-list.ts)
- [types/llms.ts](types/llms.ts)

</details>



This document describes the LLM Integration System in Chatbot UI, which provides a unified interface for interacting with multiple language model providers. The system abstracts away provider-specific implementation details, allowing the application to work seamlessly with various LLM APIs while maintaining a consistent user experience.

For information about handling chat messages and user interactions, see [Chat System](#3).

## Overview

The LLM Integration System connects the Chatbot UI frontend to various LLM providers including OpenAI, Anthropic, Google, Mistral, Groq, and Perplexity. It provides type definitions, configuration settings, API route handlers, and utilities that enable communication with these external services.

```mermaid
flowchart TD
    User["User Input"] --> ChatInterface["Chat Interface"]
    ChatInterface --> ChatHandler["Chat Handler"]
    
    subgraph "LLM Integration System"
        direction TB
        ChatHandler --> LLMTypes["LLM Types & Interfaces"]
        ChatHandler --> ModelLimits["Model Setting Limits"]
        
        LLMTypes --> ProviderRoutes["Provider-specific Routes"]
        ModelLimits --> ProviderRoutes
        
        ProviderRoutes --> OpenAIRoute["/api/chat/openai"]
        ProviderRoutes --> AnthropicRoute["/api/chat/anthropic"]
        ProviderRoutes --> MistralRoute["/api/chat/mistral"]
        ProviderRoutes --> GroqRoute["/api/chat/groq"]
        ProviderRoutes --> PerplexityRoute["/api/chat/perplexity"]
        ProviderRoutes --> OpenRouterRoute["/api/chat/openrouter"]
    end
    
    OpenAIRoute --> OpenAIAPI["OpenAI API"]
    AnthropicRoute --> AnthropicAPI["Anthropic API"]
    MistralRoute --> MistralAPI["Mistral API"]
    GroqRoute --> GroqAPI["Groq API"]
    PerplexityRoute --> PerplexityAPI["Perplexity API"]
    OpenRouterRoute --> OpenRouterAPI["OpenRouter API"]
    
    OpenAIAPI --> StreamResponse["Streaming Response"]
    AnthropicAPI --> StreamResponse
    MistralAPI --> StreamResponse
    GroqAPI --> StreamResponse
    PerplexityAPI --> StreamResponse
    OpenRouterAPI --> StreamResponse
    
    StreamResponse --> ChatInterface
```

Sources:
- [types/llms.ts]()
- [lib/chat-setting-limits.ts]()
- [app/api/chat/openai/route.ts]()
- [app/api/chat/anthropic/route.ts]()
- [app/api/chat/mistral/route.ts]()
- [app/api/chat/perplexity/route.ts]()
- [app/api/chat/openrouter/route.ts]()

## LLM Types and Model Configuration

The system defines a comprehensive type system for LLMs, ensuring type safety and consistent interfaces across the application.

### Type Hierarchy

At the core of the system is the `LLMID` type, which represents all supported LLM models from various providers:

```mermaid
classDiagram
    class LLMID {
        <<type>>
        OpenAILLMID
        GoogleLLMID
        AnthropicLLMID
        MistralLLMID
        GroqLLMID
        PerplexityLLMID
    }
    
    class LLM {
        <<interface>>
        modelId: LLMID
        modelName: string
        provider: ModelProvider
        hostedId: string
        platformLink: string
        imageInput: boolean
        pricing?: PricingInfo
    }
    
    class OpenAILLMID {
        <<type>>
        "gpt-4o"
        "gpt-4-turbo-preview"
        "gpt-4-vision-preview"
        "gpt-4"
        "gpt-3.5-turbo"
    }
    
    class AnthropicLLMID {
        <<type>>
        "claude-2.1"
        "claude-instant-1.2"
        "claude-3-haiku-20240307"
        "claude-3-sonnet-20240229"
        "claude-3-opus-20240229"
        "claude-3-5-sonnet-20240620"
    }
    
    LLMID <|-- OpenAILLMID
    LLMID <|-- AnthropicLLMID
    LLMID <|-- GoogleLLMID
    LLMID <|-- MistralLLMID
    LLMID <|-- GroqLLMID
    LLMID <|-- PerplexityLLMID
```

Sources:
- [types/llms.ts:3-63]()

### Model Configuration

Each LLM model is configured with specific settings limits through the `CHAT_SETTING_LIMITS` object:

```mermaid
flowchart TD
    LLMID["LLMID (type)"] --> |"is key in"| ChatSettingLimits["CHAT_SETTING_LIMITS"]
    
    subgraph "ChatSettingLimits Entry"
        MinTemp["MIN_TEMPERATURE"]
        MaxTemp["MAX_TEMPERATURE"]
        MaxTokenOutput["MAX_TOKEN_OUTPUT_LENGTH"]
        MaxContext["MAX_CONTEXT_LENGTH"]
    end
    
    ChatSettingLimits --> |"defines constraints"| APIRoutes["API Route Handlers"]
    
    APIRoutes --> OpenAIRoute["/api/chat/openai"]
    APIRoutes --> AnthropicRoute["/api/chat/anthropic"]
    APIRoutes --> MistralRoute["/api/chat/mistral"]
```

These limits define critical parameters for each model:

| Parameter | Description |
|-----------|-------------|
| MIN_TEMPERATURE | Minimum randomness setting allowed |
| MAX_TEMPERATURE | Maximum randomness setting allowed |
| MAX_TOKEN_OUTPUT_LENGTH | Maximum number of tokens in model response |
| MAX_CONTEXT_LENGTH | Maximum context window size (input + output tokens) |

Sources:
- [lib/chat-setting-limits.ts:3-240]()
- [app/api/chat/anthropic/route.ts:68-69]()
- [app/api/chat/mistral/route.ts:30-31]()

### Model Metadata

Each model is also defined with metadata in provider-specific model lists:

```typescript
// Example from lib/models/llm/groq-llm-list.ts
const LLaMA3_8B: LLM = {
  modelId: "llama3-8b-8192",
  modelName: "LLaMA3-8b-chat",
  provider: "groq",
  hostedId: "llama3-8b-8192",
  platformLink: GROQ_PLATORM_LINK,
  imageInput: false,
  pricing: {
    currency: "USD",
    unit: "1M tokens",
    inputCost: 0.05,
    outputCost: 0.1
  }
}
```

This metadata includes:
- Model identifiers
- Human-readable name
- Provider information
- Pricing data
- Capability flags (e.g., image input support)

Sources:
- [lib/models/llm/groq-llm-list.ts:5-18]()
- [types/llms.ts:64-77]()

## API Route Architecture

The system implements provider-specific API routes that handle the communication with each LLM provider. These routes follow a consistent pattern while accommodating provider-specific requirements.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant APIRoute as "Provider API Route"
    participant ServerHelpers as "Server Helpers"
    participant LLMProvider as "LLM Provider API"

    Client->>APIRoute: POST /api/chat/{provider}
    Note over APIRoute: JSON request with<br/>chatSettings and messages
    
    APIRoute->>ServerHelpers: getServerProfile()
    APIRoute->>ServerHelpers: checkApiKey()
    
    alt API Key not found or invalid
        APIRoute-->>Client: Error Response (400/401)
    else API Key valid
        APIRoute->>APIRoute: Format messages for provider
        APIRoute->>LLMProvider: Create completion/chat request
        
        LLMProvider-->>APIRoute: Stream response
        APIRoute->>APIRoute: Process with provider-specific stream handler
        APIRoute-->>Client: Streaming Text Response
    end
```

Sources:
- [app/api/chat/openai/route.ts:10-58]()
- [app/api/chat/anthropic/route.ts:11-111]()
- [app/api/chat/mistral/route.ts:9-56]()
- [app/api/chat/perplexity/route.ts:8-51]()

### Common Pattern

All provider routes implement the following steps:

1. Receive a POST request with `chatSettings` and `messages`
2. Retrieve the user's profile to get API keys
3. Validate the API key for the specific provider
4. Format messages according to the provider's requirements
5. Create a chat completion request with the appropriate parameters
6. Stream the response back to the client
7. Handle errors with appropriate messages

Example from OpenAI route:

```typescript
// Extract from app/api/chat/openai/route.ts
export async function POST(request: Request) {
  const json = await request.json()
  const { chatSettings, messages } = json
  
  try {
    const profile = await getServerProfile()
    checkApiKey(profile.openai_api_key, "OpenAI")
    
    const openai = new OpenAI({
      apiKey: profile.openai_api_key || "",
      organization: profile.openai_organization_id
    })
    
    const response = await openai.chat.completions.create({
      model: chatSettings.model,
      messages: messages,
      temperature: chatSettings.temperature,
      max_tokens: /* ... */,
      stream: true
    })
    
    const stream = OpenAIStream(response)
    return new StreamingTextResponse(stream)
  } catch (error) {
    // Error handling
  }
}
```

Sources:
- [app/api/chat/openai/route.ts:10-58]()

### Provider-Specific Adaptations

While following the common pattern, each provider route includes adaptations for specific requirements:

#### Anthropic

- Formats messages to include image content in the Anthropic-specific format
- Separates system message from other messages

```typescript
// From app/api/chat/anthropic/route.ts
ANTHROPIC_FORMATTED_MESSAGES = ANTHROPIC_FORMATTED_MESSAGES?.map(
  (message: any) => {
    const messageContent =
      typeof message?.content === "string"
        ? [message.content]
        : message?.content

    return {
      ...message,
      content: messageContent.map((content: any) => {
        if (typeof content === "string") {
          return { type: "text", text: content }
        } else if (
          content?.type === "image_url" &&
          content?.image_url?.url?.length
        ) {
          return {
            type: "image",
            source: {
              type: "base64",
              media_type: getMediaTypeFromDataURL(content.image_url.url),
              data: getBase64FromDataURL(content.image_url.url)
            }
          }
        } else {
          return content
        }
      })
    }
  }
)
```

Sources:
- [app/api/chat/anthropic/route.ts:25-56]()

#### Mistral and Perplexity

- Use OpenAI SDK with a custom `baseURL` since these providers are compatible with the OpenAI API format
- Apply specific model limits from the `CHAT_SETTING_LIMITS`

```typescript
// From app/api/chat/mistral/route.ts
const mistral = new OpenAI({
  apiKey: profile.mistral_api_key || "",
  baseURL: "https://api.mistral.ai/v1"
})
```

Sources:
- [app/api/chat/mistral/route.ts:22-25]()
- [app/api/chat/perplexity/route.ts:21-24]()

## Error Handling

The system includes robust error handling for common issues with LLM API integration:

```mermaid
flowchart TD
    API["API Route Handler"] --> TryBlock["Try Block"]
    
    TryBlock --> APIKeyCheck["API Key Check"]
    
    APIKeyCheck --> |"Key Not Found"| KeyNotFoundError["API Key Not Found Error"]
    APIKeyCheck --> |"Key Invalid"| InvalidKeyError["Incorrect API Key Error"]
    
    TryBlock --> ProviderCall["Provider API Call"]
    
    ProviderCall --> |"Provider Error"| ProviderError["Provider API Error"]
    ProviderCall --> |"Success"| StreamResponse["Stream Response"]
    
    KeyNotFoundError --> ErrorResponse["Error Response"]
    InvalidKeyError --> ErrorResponse
    ProviderError --> ErrorResponse
    
    StreamResponse --> |"Parsing Error"| ParsingError["Stream Parsing Error"]
    StreamResponse --> |"Success"| SuccessResponse["Success Response"]
    
    ParsingError --> ErrorResponse
```

Key error handling features:

1. **API Key Validation**
   - Checks if API key exists and is valid
   - Returns specific error messages directing users to their profile settings

2. **Provider API Errors**
   - Catches errors from provider API calls
   - Returns appropriate status codes and error messages

3. **Stream Processing Errors**
   - Handles errors during stream processing
   - Returns fallback error responses

Sources:
- [app/api/chat/anthropic/route.ts:73-110]()
- [app/api/chat/openai/route.ts:42-57]()
- [app/api/chat/mistral/route.ts:40-55]()
- [app/api/chat/perplexity/route.ts:35-50]()

## Integration with Front-end

The LLM Integration System connects to the front-end through typed interfaces and consistent API patterns:

| Component | Description |
|-----------|-------------|
| Model Selection | Uses `LLMID` and provider model lists to populate model selection UI |
| Chat Settings | Uses `CHAT_SETTING_LIMITS` to validate and constrain user settings |
| API Endpoints | Provides consistent `/api/chat/{provider}` routes for all requests |
| Response Format | Returns streaming responses with consistent format across providers |

Sources:
- [types/llms.ts:3-77]()
- [lib/chat-setting-limits.ts:3-240]()

## Supported Model Providers

The system currently supports the following LLM providers:

| Provider | API Compatibility | Models |
|----------|-------------------|--------|
| OpenAI | Native OpenAI SDK | GPT-3.5, GPT-4, GPT-4o |
| Anthropic | Anthropic SDK | Claude 2.1, Claude 3 (Haiku, Sonnet, Opus), Claude 3.5 |
| Google | Google API | Gemini Pro, Gemini Pro Vision, Gemini 1.5 |
| Mistral | OpenAI-compatible | Mistral Tiny, Small, Medium, Large |
| Groq | OpenAI-compatible | LLaMA3, Mixtral 8x7b, Gemma |
| Perplexity | OpenAI-compatible | Multiple models including pplx and Sonar |
| OpenRouter | OpenAI-compatible | Access to multiple model providers |

Sources:
- [types/llms.ts:12-62]()
- [lib/chat-setting-limits.ts:11-239]()
- [lib/models/llm/groq-llm-list.ts:65-70]()

## System Limitations and Constraints

The LLM Integration System has several inherent limitations:

1. **API Key Management**
   - Users must provide their own API keys
   - Keys are stored in the user's profile

2. **Provider-Specific Limitations**
   - Each provider has unique rate limits, quota constraints, and pricing
   - Model availability may vary by region or change over time

3. **Response Formatting**
   - Different providers may return responses in slightly different formats
   - The system attempts to normalize these differences

4. **Token Limits**
   - Each model has specific context and output token limits
   - These limits are enforced through the `CHAT_SETTING_LIMITS` configuration

Sources:
- [lib/chat-setting-limits.ts:3-240]()
- [app/api/chat/openai/route.ts:42-57]()
- [app/api/chat/anthropic/route.ts:96-110]()

---

# Page: LLM Configuration

# LLM Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/chat-setting-limits.ts](lib/chat-setting-limits.ts)
- [lib/models/llm/anthropic-llm-list.ts](lib/models/llm/anthropic-llm-list.ts)
- [lib/models/llm/groq-llm-list.ts](lib/models/llm/groq-llm-list.ts)
- [lib/models/llm/mistral-llm-list.ts](lib/models/llm/mistral-llm-list.ts)
- [lib/models/llm/openai-llm-list.ts](lib/models/llm/openai-llm-list.ts)
- [lib/utils.ts](lib/utils.ts)
- [types/llms.ts](types/llms.ts)

</details>



## Purpose and Scope

This document details how language models are configured within the Chatbot UI system. It covers model type definitions, parameter constraints, available models by provider, and how these configurations are utilized throughout the application. For information about API endpoints that communicate with these models, see [API Endpoints](#2.2).

## LLM Type System

The LLM type system provides a structured way to define and interact with different language models across various providers.

```mermaid
graph TD
    LLMID["LLMID Type"] --> LLMInterface["LLM Interface"]
    LLMInterface --> ChatSettingLimits["CHAT_SETTING_LIMITS"]
    LLMInterface --> ProviderLists["Model Provider Lists"]
    
    ProviderLists --> OpenAIList["OPENAI_LLM_LIST"]
    ProviderLists --> AnthropicList["ANTHROPIC_LLM_LIST"]
    ProviderLists --> MistralList["MISTRAL_LLM_LIST"]
    ProviderLists --> GroqList["GROQ_LLM_LIST"]
    ProviderLists --> PerplexityList["PERPLEXITY_LLM_LIST"]
    
    ChatSettingLimits -.-> Validation["Chat Settings Validation"]
    ProviderLists -.-> Selection["Model Selection UI"]
```

Sources: [types/llms.ts:1-64](), [lib/chat-setting-limits.ts:1-9]()

The core of the LLM configuration system is built around:

1. **LLMID Type**: A union type of all supported model identifiers, organized by provider
2. **LLM Interface**: A common interface that defines properties for all language models
3. **CHAT_SETTING_LIMITS**: Constraints for various model parameters
4. **Provider-specific model lists**: Collections of model definitions for each supported provider

### LLM Interface

The `LLM` interface defines the standard structure for all language model configurations:

```typescript
export interface LLM {
  modelId: LLMID
  modelName: string
  provider: ModelProvider
  hostedId: string
  platformLink: string
  imageInput: boolean
  pricing?: {
    currency: string
    unit: string
    inputCost: number
    outputCost?: number
  }
}
```

Sources: [types/llms.ts:64-77]()

| Property | Type | Description |
|----------|------|-------------|
| `modelId` | LLMID | Unique identifier for the model |
| `modelName` | string | Human-readable name |
| `provider` | ModelProvider | Provider identifier (openai, anthropic, etc.) |
| `hostedId` | string | ID used in API requests to the provider |
| `platformLink` | string | Link to provider's documentation |
| `imageInput` | boolean | Whether the model supports image inputs |
| `pricing` | object (optional) | Cost information for input/output tokens |

## Chat Setting Limits

Each supported model has defined limits for various parameters, stored in the `CHAT_SETTING_LIMITS` constant:

```mermaid
flowchart TD
    ChatSettings["Chat Settings Object"] --> UseChatHandler["useChatHandler Hook"]
    UseChatHandler --> Validation["Validate Against Limits"]
    Validation --> RequestGeneration["Generate API Request"]
    
    CHATSETTINGLIMITS["CHAT_SETTING_LIMITS"] -.-> Validation
    LLMInterface["LLM Interface"] -.-> ChatSettings
```

Sources: [lib/chat-setting-limits.ts:3-9](), [lib/chat-setting-limits.ts:10-240]()

The `ChatSettingLimits` type defines four key constraints:

```typescript
type ChatSettingLimits = {
  MIN_TEMPERATURE: number
  MAX_TEMPERATURE: number
  MAX_TOKEN_OUTPUT_LENGTH: number
  MAX_CONTEXT_LENGTH: number
}
```

These limits are defined for each model and used to validate user settings before API requests. For example:

| Setting | Description |
|---------|-------------|
| `MIN_TEMPERATURE` | Minimum allowed temperature value (typically 0.0) |
| `MAX_TEMPERATURE` | Maximum allowed temperature value (varies by provider) |
| `MAX_TOKEN_OUTPUT_LENGTH` | Maximum number of tokens in model response |
| `MAX_CONTEXT_LENGTH` | Maximum total context size in tokens |

### Temperature Range by Provider

Different providers have different acceptable temperature ranges:

| Provider | Typical MIN_TEMPERATURE | Typical MAX_TEMPERATURE |
|----------|-------------------------|-------------------------|
| OpenAI | 0.0 | 2.0 |
| Anthropic | 0.0 | 1.0 |
| Mistral | 0.0 | 1.0 |
| Groq | 0.0 | 1.0-2.0 (model dependent) |
| Perplexity | 0.0 | 1.0-1.99 (model dependent) |

Sources: [lib/chat-setting-limits.ts:129-159](), [lib/chat-setting-limits.ts:12-47](), [lib/chat-setting-limits.ts:77-100](), [lib/chat-setting-limits.ts:103-126](), [lib/chat-setting-limits.ts:162-239]()

### Context Length Comparison

Context length capabilities vary significantly between models:

| Model | MAX_CONTEXT_LENGTH (tokens) |
|-------|----------------------------|
| GPT-3.5 Turbo | 4,096 |
| GPT-4 | 8,192 |
| GPT-4 Turbo/Vision/GPT-4o | 128,000 |
| Claude 3 models | 200,000 |
| Mistral models | 8,000-32,000 |
| Gemini 1.5 Pro/Flash | 1,040,384 |
| Groq models | 8,192-32,768 |

Sources: [lib/chat-setting-limits.ts:129-159](), [lib/chat-setting-limits.ts:12-47](), [lib/chat-setting-limits.ts:51-74](), [lib/chat-setting-limits.ts:77-100](), [lib/chat-setting-limits.ts:103-126]()

## Model Lists by Provider

The system maintains separate lists of model configurations for each supported provider.

### OpenAI Models

```typescript
export const OPENAI_LLM_LIST: LLM[] = [
  GPT4o,
  GPT4Turbo,
  GPT4Vision,
  GPT4,
  GPT3_5Turbo
]
```

Sources: [lib/models/llm/openai-llm-list.ts:84-90]()

OpenAI models include GPT-4o, GPT-4 Turbo, GPT-4 Vision, GPT-4, and GPT-3.5 Turbo. Example model definition:

```typescript
const GPT4o: LLM = {
  modelId: "gpt-4o",
  modelName: "GPT-4o",
  provider: "openai",
  hostedId: "gpt-4o",
  platformLink: OPENAI_PLATORM_LINK,
  imageInput: true,
  pricing: {
    currency: "USD",
    unit: "1M tokens",
    inputCost: 5,
    outputCost: 15
  }
}
```

Sources: [lib/models/llm/openai-llm-list.ts:6-19]()

### Anthropic Models

```typescript
export const ANTHROPIC_LLM_LIST: LLM[] = [
  CLAUDE_2,
  CLAUDE_INSTANT,
  CLAUDE_3_HAIKU,
  CLAUDE_3_SONNET,
  CLAUDE_3_OPUS,
  CLAUDE_3_5_SONNET
]
```

Sources: [lib/models/llm/anthropic-llm-list.ts:104-111]()

Anthropic models include Claude 2, Claude Instant, and the Claude 3 family (Haiku, Sonnet, Opus, and 3.5 Sonnet). Example model definition:

```typescript
const CLAUDE_3_OPUS: LLM = {
  modelId: "claude-3-opus-20240229",
  modelName: "Claude 3 Opus",
  provider: "anthropic",
  hostedId: "claude-3-opus-20240229",
  platformLink: ANTHROPIC_PLATFORM_LINK,
  imageInput: true,
  pricing: {
    currency: "USD",
    unit: "1M tokens",
    inputCost: 15,
    outputCost: 75
  }
}
```

Sources: [lib/models/llm/anthropic-llm-list.ts:73-86]()

### Mistral Models

```typescript
export const MISTRAL_LLM_LIST: LLM[] = [
  MISTRAL_7B,
  MIXTRAL,
  MISTRAL_MEDIUM,
  MISTRAL_LARGE
]
```

Sources: [lib/models/llm/mistral-llm-list.ts:65-70]()

Mistral models include Mistral Tiny, Small, Medium, and Large. Example model definition:

```typescript
const MISTRAL_LARGE: LLM = {
  modelId: "mistral-large-latest",
  modelName: "Mistral Large",
  provider: "mistral",
  hostedId: "mistral-large-latest",
  platformLink: MISTRAL_PLATORM_LINK,
  imageInput: false,
  pricing: {
    currency: "USD",
    unit: "1M tokens",
    inputCost: 8,
    outputCost: 24
  }
}
```

Sources: [lib/models/llm/mistral-llm-list.ts:50-63]()

### Groq Models

```typescript
export const GROQ_LLM_LIST: LLM[] = [
  LLaMA3_8B,
  LLaMA3_70B,
  MIXTRAL_8X7B,
  GEMMA_7B_IT
]
```

Sources: [lib/models/llm/groq-llm-list.ts:65-70]()

Groq offers Llama3 (8B and 70B variants), Mixtral-8x7b, and Gemma-7b-IT. Example model definition:

```typescript
const MIXTRAL_8X7B: LLM = {
  modelId: "mixtral-8x7b-32768",
  modelName: "Mixtral-8x7b-Instruct-v0.1",
  provider: "groq",
  hostedId: "mixtral-8x7b-32768",
  platformLink: GROQ_PLATORM_LINK,
  imageInput: false,
  pricing: {
    currency: "USD",
    unit: "1M tokens",
    inputCost: 0.27,
    outputCost: 0.27
  }
}
```

Sources: [lib/models/llm/groq-llm-list.ts:35-48]()

## Integration with Chat System

The LLM configuration system integrates with the chat system through the following process:

```mermaid
flowchart TD
    ModelSelection["Model Selection"] --> ChatSettings["Chat Settings"]
    ChatSettings --> UseChatHandler["useChatHandler Hook"]
    UseChatHandler --> ParamValidation["Parameter Validation"]
    ParamValidation --> RequestFormation["API Request Formation"]
    RequestFormation --> APIRoutes["API Routes"]
    
    LLMInterface["LLM Interface"] -.-> ModelSelection
    ChatSettingLimits["CHAT_SETTING_LIMITS"] -.-> ParamValidation
    ProviderLists["Provider LLM Lists"] -.-> ModelSelection
```

When a user selects a model and configures chat parameters:

1. The selected model from the appropriate provider list is used to populate chat settings
2. The `useChatHandler` hook receives these settings when the user sends a message
3. Settings are validated against the limits defined in `CHAT_SETTING_LIMITS`
4. A properly formatted API request is sent to the appropriate provider endpoint

This approach ensures consistent handling of model-specific limitations and capabilities throughout the application.

Sources: [types/llms.ts:1-77](), [lib/chat-setting-limits.ts:1-240]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.husky/pre-commit](.husky/pre-commit)
- [app/api/chat/anthropic/route.ts](app/api/chat/anthropic/route.ts)
- [app/api/chat/azure/route.ts](app/api/chat/azure/route.ts)
- [app/api/chat/mistral/route.ts](app/api/chat/mistral/route.ts)
- [app/api/chat/openai/route.ts](app/api/chat/openai/route.ts)
- [app/api/chat/openrouter/route.ts](app/api/chat/openrouter/route.ts)
- [app/api/chat/perplexity/route.ts](app/api/chat/perplexity/route.ts)
- [app/api/command/route.ts](app/api/command/route.ts)

</details>



This document details the API endpoints used for integrating with various Large Language Model (LLM) providers in the Chatbot UI system. It focuses on the backend implementation of API routes that handle communication with external LLM providers.

For information about LLM configuration settings, see [LLM Configuration](#2.1). For details about tools integration, see [Tools Integration](#2.3).

## Overview of API Endpoint System

The Chatbot UI application uses Next.js API routes to handle communication with different LLM providers. These endpoints follow a consistent pattern but contain provider-specific implementations to handle the nuances of each API.

```mermaid
flowchart TD
    Client["Client Application"]
    APIRoutes["API Routes Layer"]
    ProviderAPIs["Provider APIs"]
    
    Client -->|"Request with messages & settings"| APIRoutes
    APIRoutes -->|"Provider-specific formatting"| ProviderAPIs
    ProviderAPIs -->|"Streaming response"| APIRoutes
    APIRoutes -->|"Formatted stream"| Client

    subgraph "API Routes"
        OpenAI["/api/chat/openai"]
        Anthropic["/api/chat/anthropic"]
        Azure["/api/chat/azure"]
        Mistral["/api/chat/mistral"]
        Perplexity["/api/chat/perplexity"] 
        OpenRouter["/api/chat/openrouter"]
        Tools["/api/chat/tools"]
        Command["/api/command"]
    end
    
    APIRoutes --- OpenAI
    APIRoutes --- Anthropic
    APIRoutes --- Azure
    APIRoutes --- Mistral
    APIRoutes --- Perplexity
    APIRoutes --- OpenRouter
    APIRoutes --- Tools
    APIRoutes --- Command
```

Sources: 
- [app/api/chat/openai/route.ts:1-58]()
- [app/api/chat/anthropic/route.ts:1-111]()
- [app/api/chat/azure/route.ts:1-72]()
- [app/api/chat/mistral/route.ts:1-56]()
- [app/api/chat/perplexity/route.ts:1-51]()
- [app/api/chat/openrouter/route.ts:1-51]()
- [app/api/command/route.ts:1-54]()

## Common API Structure

All LLM provider endpoints share a common structure and pattern:

1. They use the Edge runtime for improved performance
2. They take POST requests containing chat settings and messages
3. They retrieve the user's profile to get API keys
4. They validate required API keys
5. They format messages as needed for the specific provider
6. They stream responses back to the client
7. They handle errors consistently

```mermaid
sequenceDiagram
    participant Client
    participant APIRoute as "/api/chat/{provider}"
    participant ServerHelpers as "server-chat-helpers"
    participant ProviderSDK as "Provider SDK"
    participant LLMProvider as "LLM Provider API"
    
    Client->>APIRoute: POST {chatSettings, messages}
    APIRoute->>ServerHelpers: getServerProfile()
    ServerHelpers-->>APIRoute: Return profile
    APIRoute->>ServerHelpers: checkApiKey(profile.provider_key)
    alt API Key Missing/Invalid
        ServerHelpers-->>APIRoute: Throw Error
        APIRoute-->>Client: Return Error Response
    end
    APIRoute->>ProviderSDK: Initialize with API key
    APIRoute->>ProviderSDK: Create completion
    ProviderSDK->>LLMProvider: Send request
    LLMProvider-->>ProviderSDK: Stream response
    ProviderSDK-->>APIRoute: Forward stream
    APIRoute-->>Client: Return StreamingTextResponse
```

Sources:
- [app/api/chat/openai/route.ts:10-57]()
- [app/api/chat/anthropic/route.ts:11-110]()
- [app/api/chat/azure/route.ts:9-71]()
- [app/api/chat/mistral/route.ts:9-55]()

## Provider-Specific Implementations

Each provider implementation has unique aspects while following the common pattern.

### OpenAI

The OpenAI endpoint uses the official OpenAI SDK and handles token limit configuration for specific models.

```typescript
// Key elements of the OpenAI endpoint
const openai = new OpenAI({
  apiKey: profile.openai_api_key || "",
  organization: profile.openai_organization_id
})

const response = await openai.chat.completions.create({
  model: chatSettings.model,
  messages: messages,
  temperature: chatSettings.temperature,
  max_tokens: chatSettings.model === "gpt-4-vision-preview" || 
              chatSettings.model === "gpt-4o" ? 4096 : null,
  stream: true
})

const stream = OpenAIStream(response)
return new StreamingTextResponse(stream)
```

Sources:
- [app/api/chat/openai/route.ts:22-41]()

### Anthropic

The Anthropic endpoint requires special handling for message formatting, particularly for images, and uses the Anthropic SDK.

```typescript
// Format messages for Anthropic
let ANTHROPIC_FORMATTED_MESSAGES = messages.slice(1)

// Convert content to Anthropic's expected format
ANTHROPIC_FORMATTED_MESSAGES = ANTHROPIC_FORMATTED_MESSAGES?.map(
  (message: any) => {
    // Message formatting code here...
  }
)

const anthropic = new Anthropic({
  apiKey: profile.anthropic_api_key || ""
})

const response = await anthropic.messages.create({
  model: chatSettings.model,
  messages: ANTHROPIC_FORMATTED_MESSAGES,
  temperature: chatSettings.temperature,
  system: messages[0].content,
  max_tokens: CHAT_SETTING_LIMITS[chatSettings.model].MAX_TOKEN_OUTPUT_LENGTH,
  stream: true
})

const stream = AnthropicStream(response)
return new StreamingTextResponse(stream)
```

Sources:
- [app/api/chat/anthropic/route.ts:23-75]()

### Azure OpenAI

The Azure endpoint requires additional configuration parameters specific to Azure's implementation, including deployment IDs for different models.

```typescript
// Azure-specific setup
const ENDPOINT = profile.azure_openai_endpoint
const KEY = profile.azure_openai_api_key

// Determine the deployment ID based on the model
let DEPLOYMENT_ID = ""
switch (chatSettings.model) {
  case "gpt-3.5-turbo":
    DEPLOYMENT_ID = profile.azure_openai_35_turbo_id || ""
    break
  case "gpt-4-turbo-preview":
    DEPLOYMENT_ID = profile.azure_openai_45_turbo_id || ""
    break
  case "gpt-4-vision-preview":
    DEPLOYMENT_ID = profile.azure_openai_45_vision_id || ""
    break
  // more cases...
}

// Configure the OpenAI SDK for Azure
const azureOpenai = new OpenAI({
  apiKey: KEY,
  baseURL: `${ENDPOINT}/openai/deployments/${DEPLOYMENT_ID}`,
  defaultQuery: { "api-version": "2023-12-01-preview" },
  defaultHeaders: { "api-key": KEY }
})
```

Sources:
- [app/api/chat/azure/route.ts:18-52]()

### Mistral and Perplexity

Mistral and Perplexity both use the OpenAI SDK with different base URLs, as they've implemented compatible APIs.

```typescript
// Mistral configuration
const mistral = new OpenAI({
  apiKey: profile.mistral_api_key || "",
  baseURL: "https://api.mistral.ai/v1"
})

// Perplexity configuration 
const perplexity = new OpenAI({
  apiKey: profile.perplexity_api_key || "",
  baseURL: "https://api.perplexity.ai/"
})
```

Sources:
- [app/api/chat/mistral/route.ts:22-25]()
- [app/api/chat/perplexity/route.ts:21-24]()

### OpenRouter

OpenRouter acts as a gateway to multiple model providers and also uses the OpenAI SDK with a custom base URL.

```typescript
const openai = new OpenAI({
  apiKey: profile.openrouter_api_key || "",
  baseURL: "https://openrouter.ai/api/v1"
})
```

Sources:
- [app/api/chat/openrouter/route.ts:22-25]()

## Command Endpoint

The command endpoint differs from the chat endpoints as it's designed for one-off commands rather than streaming chat interactions:

- Uses a fixed model (gpt-4-1106-preview)
- Doesn't use streaming
- Returns the full response at once
- Uses a simpler message format

```mermaid
flowchart TD
    Client["Client Application"]
    CommandAPI["/api/command"]
    OpenAIAPI["OpenAI API"]
    
    Client -->|"POST {input: string}"| CommandAPI
    CommandAPI -->|"Fixed model, system prompt"| OpenAIAPI
    OpenAIAPI -->|"Complete response"| CommandAPI
    CommandAPI -->|"JSON response"| Client
```

Sources:
- [app/api/command/route.ts:7-53]()

## Error Handling

All endpoints implement consistent error handling patterns:

1. Catching exceptions from API calls
2. Providing detailed error messages for specific error cases (e.g., missing API keys)
3. Including HTTP status codes appropriate to the error type

```typescript
// Common error handling pattern
try {
  // API call code...
} catch (error: any) {
  let errorMessage = error.message || "An unexpected error occurred"
  const errorCode = error.status || 500
  
  if (errorMessage.toLowerCase().includes("api key not found")) {
    errorMessage = "Provider API Key not found. Please set it in your profile settings."
  } else if (errorCode === 401) {
    errorMessage = "Provider API Key is incorrect. Please fix it in your profile settings."
  }
  
  return new Response(JSON.stringify({ message: errorMessage }), {
    status: errorCode
  })
}
```

Sources:
- [app/api/chat/openai/route.ts:42-57]()
- [app/api/chat/anthropic/route.ts:95-110]()
- [app/api/chat/mistral/route.ts:40-55]()
- [app/api/chat/perplexity/route.ts:35-50]()

## API Integration in System Context

The API endpoints are part of a larger system that includes the frontend components and other backend services.

```mermaid
flowchart TD
    subgraph "Client Components"
        ChatInput["ChatInput Component"]
        ChatMessages["ChatMessages Component"]
        useChatHandler["useChatHandler Hook"]
    end

    subgraph "API Routes System"
        direction LR
        APIRoutes["API Route Handler"]
        OpenAIRoute["/api/chat/openai"]
        AnthropicRoute["/api/chat/anthropic"]
        AzureRoute["/api/chat/azure"]
        MistralRoute["/api/chat/mistral"]
        PerplexityRoute["/api/chat/perplexity"]
        OpenRouterRoute["/api/chat/openrouter"]
        CommandRoute["/api/command"]
        
        APIRoutes --> OpenAIRoute
        APIRoutes --> AnthropicRoute
        APIRoutes --> AzureRoute
        APIRoutes --> MistralRoute
        APIRoutes --> PerplexityRoute
        APIRoutes --> OpenRouterRoute
        APIRoutes --> CommandRoute
    end

    subgraph "External LLM Providers"
        OpenAIAPI["OpenAI API"]
        AnthropicAPI["Anthropic API"]
        AzureOpenAIAPI["Azure OpenAI API"]
        MistralAPI["Mistral API"]
        PerplexityAPI["Perplexity API"]
        OpenRouterAPI["OpenRouter API"]
    end

    subgraph "Server Helpers"
        ServerProfile["getServerProfile()"]
        APIKeyCheck["checkApiKey()"]
    end
    
    useChatHandler -->|"POST request"| APIRoutes
    OpenAIRoute -->|"API call"| OpenAIAPI
    AnthropicRoute -->|"API call"| AnthropicAPI
    AzureRoute -->|"API call"| AzureOpenAIAPI
    MistralRoute -->|"API call"| MistralAPI
    PerplexityRoute -->|"API call"| PerplexityAPI
    OpenRouterRoute -->|"API call"| OpenRouterAPI
    
    APIRoutes -->|"Get user profile"| ServerProfile
    APIRoutes -->|"Validate API key"| APIKeyCheck
    
    OpenAIAPI -->|"Stream response"| OpenAIRoute
    AnthropicAPI -->|"Stream response"| AnthropicRoute
    AzureOpenAIAPI -->|"Stream response"| AzureRoute
    MistralAPI -->|"Stream response"| MistralRoute
    PerplexityAPI -->|"Stream response"| PerplexityRoute
    OpenRouterAPI -->|"Stream response"| OpenRouterRoute
    
    OpenAIRoute -->|"Streaming response"| ChatMessages
    AnthropicRoute -->|"Streaming response"| ChatMessages
    AzureRoute -->|"Streaming response"| ChatMessages
    MistralRoute -->|"Streaming response"| ChatMessages
    PerplexityRoute -->|"Streaming response"| ChatMessages
    OpenRouterRoute -->|"Streaming response"| ChatMessages
```

Sources:
- [app/api/chat/openai/route.ts:1-58]()
- [app/api/chat/anthropic/route.ts:1-111]()
- [app/api/chat/azure/route.ts:1-72]()
- [app/api/chat/mistral/route.ts:1-56]()
- [app/api/chat/perplexity/route.ts:1-51]()
- [app/api/chat/openrouter/route.ts:1-51]()
- [app/api/command/route.ts:1-54]()

## API Request and Response Format

All chat endpoints accept a standardized payload and return a streaming response:

### Request Format

```typescript
// Request payload structure
interface ChatAPIPayload {
  chatSettings: ChatSettings;  // model, temperature, etc.
  messages: any[];  // array of message objects conforming to provider specs
}
```

### Response Format

All endpoints (except for the command endpoint) return a `StreamingTextResponse` using either `OpenAIStream` or `AnthropicStream` from the 'ai' package.

```typescript
// Common response pattern
const stream = OpenAIStream(response)  // or AnthropicStream
return new StreamingTextResponse(stream)
```

Sources:
- [app/api/chat/openai/route.ts:39-41]()
- [app/api/chat/anthropic/route.ts:74-75]()
- [app/api/chat/azure/route.ts:62-64]()
- [app/api/chat/mistral/route.ts:36-39]()
- [app/api/chat/perplexity/route.ts:32-34]()
- [app/api/chat/openrouter/route.ts:35-37]()

## Summary Table of API Endpoints

| Endpoint | Provider | SDK Used | Base URL | Special Handling |
|----------|----------|----------|----------|-----------------|
| `/api/chat/openai` | OpenAI | OpenAI SDK | Default | Vision model token limits |
| `/api/chat/anthropic` | Anthropic | Anthropic SDK | Default | Image formatting, system prompt |
| `/api/chat/azure` | Azure OpenAI | OpenAI SDK | Azure-specific URL | Deployment IDs, API versions |
| `/api/chat/mistral` | Mistral | OpenAI SDK | `https://api.mistral.ai/v1` | - |
| `/api/chat/perplexity` | Perplexity | OpenAI SDK | `https://api.perplexity.ai/` | - |
| `/api/chat/openrouter` | OpenRouter | OpenAI SDK | `https://openrouter.ai/api/v1` | - |
| `/api/command` | OpenAI | OpenAI SDK | Default | Non-streaming, fixed model |

Sources:
- [app/api/chat/openai/route.ts:1-58]()
- [app/api/chat/anthropic/route.ts:1-111]()
- [app/api/chat/azure/route.ts:1-72]()
- [app/api/chat/mistral/route.ts:1-56]()
- [app/api/chat/perplexity/route.ts:1-51]()
- [app/api/chat/openrouter/route.ts:1-51]()
- [app/api/command/route.ts:1-54]()

---

# Page: Tools Integration

# Tools Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/lib/openapi-conversion.test.ts](__tests__/lib/openapi-conversion.test.ts)
- [app/api/assistants/openai/route.ts](app/api/assistants/openai/route.ts)
- [app/api/chat/tools/route.ts](app/api/chat/tools/route.ts)
- [lib/openapi-conversion.ts](lib/openapi-conversion.ts)

</details>



The Tools Integration system enables Chatbot UI to connect language models with external APIs, allowing models to access real-time data and perform actions beyond their training data. This page explains how the system converts OpenAPI specifications into LLM function calls, executes these functions against external APIs, and integrates the results back into the conversation flow.

For information about general LLM configuration, see [LLM Configuration](#2.1). For details on API endpoints implementation, see [API Endpoints](#2.2).

## Architecture Overview

The Tools Integration system uses OpenAPI specifications to bridge between language models and external services:

```mermaid
flowchart TD
    User["User"] -->|"Chat with Selected Tools"| ChatHandler["useChatHandler Hook"]
    ChatHandler -->|"POST /api/chat/tools"| ToolsRoute["tools/route.ts Handler"]
    
    subgraph "Tools Integration System"
        ToolsRoute -->|"Process Schema"| OpenapiConversion["openapiToFunctions()"]
        OpenapiConversion -->|"Function Definitions"| InitialLLMRequest["Initial OpenAI Request"]
        InitialLLMRequest -->|"tool_calls"| ToolExecution["Execute Tool Calls"]
        ToolExecution -->|"API Requests"| ExternalAPI["External APIs"]
        ExternalAPI -->|"API Responses"| ResponseProcessing["Process API Responses"]
        ResponseProcessing -->|"tool Results"| FinalLLMRequest["Second OpenAI Request"]
    end
    
    FinalLLMRequest -->|"OpenAIStream"| StreamingResponse["StreamingTextResponse"]
    StreamingResponse -->|"Response Stream"| ChatHandler
    ChatHandler -->|"Display Response"| User
```

Sources:
- [app/api/chat/tools/route.ts:9-218]()
- [lib/openapi-conversion.ts:92-170]()

## OpenAPI Schema Conversion

The system transforms OpenAPI specifications into function definitions compatible with OpenAI's function calling API:

```mermaid
flowchart TD
    OpenAPISpec["OpenAPI Specification"] -->|"Input"| ConvertToFunctions["openapiToFunctions()"]
    
    subgraph "Conversion Process"
        ConvertToFunctions --> ExtractInfo["Extract API Info"]
        ConvertToFunctions --> ParsePaths["Parse API Paths"]
        
        ParsePaths --> ProcessMethods["Process HTTP Methods"]
        ProcessMethods --> ExtractOperationId["Extract operationId"]
        ExtractOperationId --> ExtractParameters["Extract Parameters"]
        
        ExtractParameters -->|"GET Method"| ProcessQueryParams["Process Query Parameters"]
        ExtractParameters -->|"POST Method"| ProcessRequestBody["Process Request Body Schema"]
        
        ProcessQueryParams --> CreateFunctionDef["Create Function Definition"]
        ProcessRequestBody --> CreateFunctionDef
        
        CreateFunctionDef --> AddToFunctions["Add to functions Array"]
        ExtractOperationId --> AddToRoutes["Add to routes Array"]
    end
    
    ConvertToFunctions --> OutputData["Return Conversion Result"]
    OutputData --> ApiInfo["info: {title, description, server}"]
    OutputData --> RouteMappings["routes: [{path, method, operationId, requestInBody}]"]
    OutputData --> FunctionDefinitions["functions: OpenAI Function Definitions"]
```

The conversion process handles both query parameter-based APIs (GET) and request body-based APIs (POST). The `requestInBody` flag indicates whether parameters should be sent in the body or as query parameters.

Sources:
- [lib/openapi-conversion.ts:92-170]()

### OpenAPI Validation

Before conversion, the system validates that the OpenAPI specification contains required elements:
- Info section with title and version
- At least one server with a valid URL
- Paths with valid HTTP methods
- Operation IDs for all methods
- Properly structured request bodies and parameters

This validation ensures the schema can be properly converted to function definitions.

Sources:
- [lib/openapi-conversion.ts:18-90]()

## Tool Execution Flow

When a user message includes selected tools, the system processes it through the following steps:

```mermaid
sequenceDiagram
    participant Client
    participant ToolsRoute as "/api/chat/tools"
    participant OpenAIAPI as "OpenAI API"
    participant ExternalAPI as "External API"
    
    Client->>ToolsRoute: POST {chatSettings, messages, selectedTools}
    
    Note over ToolsRoute: For each selectedTool:
    ToolsRoute->>ToolsRoute: Parse schema JSON
    ToolsRoute->>ToolsRoute: Convert with openapiToFunctions()
    ToolsRoute->>ToolsRoute: Collect all tools and route maps
    
    ToolsRoute->>OpenAIAPI: First request with tools
    OpenAIAPI->>ToolsRoute: Response with tool_calls
    
    alt No tool_calls
        ToolsRoute->>Client: Return content directly
    else Has tool_calls
        Note over ToolsRoute: For each tool_call:
        ToolsRoute->>ToolsRoute: Parse function arguments
        ToolsRoute->>ToolsRoute: Find schema & path template
        ToolsRoute->>ToolsRoute: Replace path parameters
        
        alt requestInBody flag true
            ToolsRoute->>ExternalAPI: POST with body parameters & headers
        else requestInBody flag false
            ToolsRoute->>ExternalAPI: GET with query parameters & headers
        end
        
        ExternalAPI->>ToolsRoute: API response
        ToolsRoute->>ToolsRoute: Add tool result to messages
        
        ToolsRoute->>OpenAIAPI: Second request with results
        OpenAIAPI->>ToolsRoute: Stream final response
        ToolsRoute->>Client: StreamingTextResponse
    end
```

The execution process handles the entire lifecycle of tool calls, from initial request to final response.

Sources:
- [app/api/chat/tools/route.ts:27-209]()

## API Request Construction

The system constructs API requests differently based on the endpoint's configuration:

### Body-Based Requests (POST)

For APIs that expect parameters in the request body:

```mermaid
flowchart TD
    FunctionCall["Tool Function Call"] --> ParseArguments["Parse JSON Arguments"]
    ParseArguments --> ExtractBodyContent["Extract Request Body Content"]
    
    CustomHeaders["Custom Headers JSON"] --> ParseHeaders["Parse Headers JSON"]
    ParseHeaders --> MergeHeaders["Merge with Content-Type"]
    
    ExtractBodyContent --> StringifyBody["JSON.stringify(bodyContent)"]
    StringifyBody --> ConstructRequest["Construct Request"]
    MergeHeaders --> ConstructRequest
    
    ConstructRequest --> FetchRequest["fetch(url, {method: 'POST', headers, body})"]
    FetchRequest --> HandleResponse["Handle API Response"]
```

Sources:
- [app/api/chat/tools/route.ts:122-161]()

### Query-Based Requests (GET)

For APIs that use query parameters:

```mermaid
flowchart TD
    FunctionCall["Tool Function Call"] --> ParseArguments["Parse JSON Arguments"]
    ParseArguments --> ExtractQueryParams["Extract Query Parameters"]
    
    ExtractQueryParams --> BuildQueryString["Build URL Search Params"]
    BuildQueryString --> ConstructURL["Construct Full URL with Query"]
    
    CustomHeaders["Custom Headers JSON"] --> ParseHeaders["Parse Headers JSON"]
    
    ConstructURL --> CreateRequest["Create Request"]
    ParseHeaders --> CreateRequest
    
    CreateRequest --> FetchRequest["fetch(url, {method: 'GET', headers})"]
    FetchRequest --> HandleResponse["Handle API Response"]
```

Sources:
- [app/api/chat/tools/route.ts:162-190]()

## Path Parameter Handling

The system handles path parameters by replacing placeholders in the API path template:

```mermaid
flowchart TD
    PathTemplate["Path Template: /v1/weather/{city}/{date}"] --> PathPattern["Regex Pattern: /:(\w+)/g"]
    
    FunctionArgs["Function Arguments"] --> ParsedArgs["Parsed Arguments Object"]
    ParsedArgs --> ExtractParams["Extract Path Parameters"]
    
    PathPattern --> ReplaceParams["Replace Placeholders with Values"]
    ExtractParams --> ReplaceParams
    
    ReplaceParams --> URLEncode["URL Encode Parameter Values"]
    URLEncode --> ResolvedPath["Resolved Path: /v1/weather/New%20York/2023-04-01"]
    
    ServerURL["API Server URL"] --> ConcatenateURL["Concatenate with Path"]
    ResolvedPath --> ConcatenateURL
    
    ConcatenateURL --> FinalURL["Final URL: https://api.example.com/v1/weather/New%20York/2023-04-01"]
```

The system identifies path parameters using regex pattern matching and replaces them with URL-encoded values from the function arguments.

Sources:
- [app/api/chat/tools/route.ts:104-116]()

## Custom Headers Support

The Tools Integration system supports custom headers for API requests, allowing for authentication and specialized content types:

```mermaid
flowchart TD
    ToolSchema["Tool Schema"] --> ExtractHeaders["Extract Custom Headers"]
    ExtractHeaders --> IsHeadersString{"Is Headers a String?"}
    
    IsHeadersString -->|"Yes"| ParseHeadersJSON["Parse Headers JSON"]
    IsHeadersString -->|"No"| EmptyHeaders["Empty Headers Object"]
    
    ParseHeadersJSON --> ValidHeaders["Validated Headers Object"]
    EmptyHeaders --> ValidHeaders
    
    ValidHeaders --> RequestType{"Request Type?"}
    
    RequestType -->|"POST"| MergeWithContentType["Merge with Content-Type: application/json"]
    RequestType -->|"GET"| UseDirectly["Use Headers Directly"]
    
    MergeWithContentType --> FinalHeaders["Final Headers Object"]
    UseDirectly --> FinalHeaders
    
    FinalHeaders --> ApplyToRequest["Apply to Fetch Request"]
```

Custom headers are parsed from JSON and applied to the fetch request, allowing tools to integrate with APIs that require specific headers.

Sources:
- [app/api/chat/tools/route.ts:124-140](), [app/api/chat/tools/route.ts:173-176]()

## Example OpenAPI Schema

Below is a simplified example of an OpenAPI schema for a weather API:

| Property | Description |
|----------|-------------|
| `openapi` | Schema version (3.1.0) |
| `info` | Title, description, and version information |
| `servers` | Array of server URLs |
| `paths` | API endpoints with methods, parameters, and operation IDs |

A valid schema includes:
- API metadata like title and description
- Server URL(s) where the API is hosted
- Paths with HTTP methods
- Operation IDs for each path/method combination
- Parameters or request body schemas

These schemas are stored in the database and selected by users when they want to use external tools in their chats.

Sources:
- [__tests__/lib/openapi-conversion.test.ts:3-51]()

## Implementation Details

The Tools Integration system is implemented with the following key components:

1. `openapiToFunctions()` - Converts OpenAPI schemas to function definitions
2. `/api/chat/tools` route handler - Processes requests with tool calls
3. Tool execution logic - Constructs and executes API requests
4. Response handling - Streams results back to the user

All API requests to external services are made server-side, providing a secure way for the language model to interact with external systems without exposing API keys to the client.

Sources:
- [app/api/chat/tools/route.ts:9-218]()
- [lib/openapi-conversion.ts:92-170]()

## Integration with Chat System

The Tools Integration system connects with the broader Chat system through the following flow:

```mermaid
flowchart TD
    ChatUI["Chat UI"] -->|"User selects tools"| ToolsState["Selected Tools State"]
    
    UserMessage["User Message"] --> ChatHandler["useChatHandler Hook"]
    ToolsState --> ChatHandler
    
    ChatHandler --> HasTools{"Has Selected Tools?"}
    
    HasTools -->|"No"| RegularChatRoute["Standard Provider API Route"]
    HasTools -->|"Yes"| ToolsRoute["/api/chat/tools Route"]
    
    ToolsRoute --> ProcessTools["Process Tools & Generate Response"]
    RegularChatRoute --> StandardResponse["Standard LLM Response"]
    
    ProcessTools --> StreamResponse["Stream Response"]
    StandardResponse --> StreamResponse
    
    StreamResponse --> UpdateChatUI["Update Chat UI with Response"]
```

This integration provides a seamless experience for users, who can select tools and receive responses that incorporate data from external APIs within the same chat interface.

Sources:
- [app/api/chat/tools/route.ts:9-218]()

---

# Page: Chat System

# Chat System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat/chat-hooks/use-chat-handler.tsx](components/chat/chat-hooks/use-chat-handler.tsx)
- [components/chat/chat-hooks/use-prompt-and-command.tsx](components/chat/chat-hooks/use-prompt-and-command.tsx)
- [components/chat/chat-input.tsx](components/chat/chat-input.tsx)
- [components/chat/chat-ui.tsx](components/chat/chat-ui.tsx)
- [components/chat/quick-setting-option.tsx](components/chat/quick-setting-option.tsx)
- [components/chat/quick-settings.tsx](components/chat/quick-settings.tsx)
- [components/messages/message.tsx](components/messages/message.tsx)
- [components/models/model-icon.tsx](components/models/model-icon.tsx)
- [components/sidebar/items/assistants/assistant-item.tsx](components/sidebar/items/assistants/assistant-item.tsx)
- [components/sidebar/items/chat/chat-item.tsx](components/sidebar/items/chat/chat-item.tsx)
- [db/chat-files.ts](db/chat-files.ts)

</details>



The Chat System is the core component of Chatbot UI that enables users to interact with language models through a conversational interface. This system handles the complete lifecycle of messages, from user input to LLM responses, including special commands, file attachments, message rendering, and chat state management.

For information about the specific handlers that process chat messages, see [Chat Handlers](#3.1). For details on how messages are rendered, see [Message Components](#3.2). For information about the input interface, see [Chat Input](#3.3).

## Chat System Architecture

The Chat System consists of several interconnected components that work together to create a seamless chat experience.

```mermaid
graph TD
    subgraph "Chat System Components"
        ChatUI["ChatUI Component"]
        ChatInput["ChatInput Component"]
        ChatMessages["ChatMessages Component"]
        Message["Message Component"]
        ChatHandler["useChatHandler Hook"]
        CommandHandler["usePromptAndCommand Hook"]
    end

    User((User)) --> ChatInput
    ChatInput --> |"Processes input"| CommandHandler
    ChatInput --> |"Sends message"| ChatHandler
    ChatHandler --> |"API requests"| LLMSystem["LLM API"]
    LLMSystem --> |"Response"| ChatHandler
    ChatHandler --> |"Updates messages"| ChatMessages
    ChatMessages --> |"Renders"| Message
    ChatUI --> |"Contains"| ChatInput
    ChatUI --> |"Contains"| ChatMessages
    ChatUI --> |"Contains"| QuickSettings["QuickSettings"]
```

Sources: 
- [components/chat/chat-ui.tsx]()
- [components/chat/chat-input.tsx]()
- [components/chat/chat-hooks/use-chat-handler.tsx]()
- [components/chat/chat-hooks/use-prompt-and-command.tsx]()
- [components/messages/message.tsx]()

## Message Flow Process

The following diagram illustrates the flow of a message from user input to final display:

```mermaid
flowchart TD
    UserSubmit["User submits message"] --> SendMessage["handleSendMessage()"]
    
    subgraph "Message Processing Flow"
        SendMessage --> Validate["validateChatSettings()"]
        Validate --> Retrieval["handleRetrieval() - process files"]
        Retrieval --> TempMessages["createTempMessages()"]
        TempMessages --> SelectProvider{"Select Provider"}
        
        SelectProvider -- "Tools" --> ToolsAPI["Tools API"]
        SelectProvider -- "Local Models" --> LocalAPI["Local Models API"]
        SelectProvider -- "Hosted Models" --> HostedAPI["Hosted Models API"]
        
        ToolsAPI --> ProcessResponse["processResponse()"]
        LocalAPI --> ProcessResponse
        HostedAPI --> ProcessResponse
        
        ProcessResponse --> CreateChat["handleCreateChat()"]
        CreateChat --> CreateMessages["handleCreateMessages()"]
    end
    
    CreateMessages --> UpdateUI["Update UI with new messages"]
```

Sources:
- [components/chat/chat-hooks/use-chat-handler.tsx:191-390]()

## Main Components

### ChatUI Component

The `ChatUI` component serves as the container for the entire chat interface. It manages:

- Chat message loading and rendering
- Scrolling behavior
- Message history retrieval
- File attachment handling
- Integration with assistants

```typescript
// Key responsibilities of ChatUI
- Fetch messages for a specific chat ID
- Load and display message images
- Manage file attachments
- Initialize chat settings
- Setup message scroll behavior
- Handle transitions between chats
```

Sources:
- [components/chat/chat-ui.tsx:24-230]()

### ChatInput Component

The `ChatInput` component provides the interface for users to enter messages and interact with the system. It supports:

- Text input with auto-resize
- Special command detection (@, /, #, !)
- File uploads (drag & drop and clipboard paste)
- Message sending via button or Enter key
- Display of selected tools and assistants

Sources:
- [components/chat/chat-input.tsx:26-281]()

### Message Component

The `Message` component renders individual messages in the chat, with support for:

- Different message roles (user, assistant, system)
- Markdown formatting
- Code highlighting
- Image rendering
- File and source displays
- Message actions (copy, edit, regenerate)

Sources:
- [components/messages/message.tsx:39-446]()

## Special Commands

The Chat System supports a command-based input system that enhances functionality:

| Command | Prefix | Description | Implementation |
|---------|--------|-------------|----------------|
| Assistant | @ | Select an assistant to use for the conversation | `handleSelectAssistant()` |
| Prompt | / | Use a saved prompt template | `handleSelectPrompt()` |
| File | # | Attach files or collections for context | `handleSelectUserFile()`, `handleSelectUserCollection()` |
| Tool | ! | Enable specific tools for the conversation | `handleSelectTool()` |

When a user types one of these prefixes, the system opens the appropriate selection interface and processes the selection.

Sources:
- [components/chat/chat-hooks/use-prompt-and-command.tsx:10-190]()

## Chat Handler System

The `useChatHandler` hook is the central piece that manages chat interactions:

```mermaid
graph TD
    Handler["useChatHandler Hook"]
    
    Handler --> NewChat["handleNewChat()\nCreates a new chat"]
    Handler --> SendMessage["handleSendMessage()\nSends user message to LLM"]
    Handler --> StopMessage["handleStopMessage()\nAborts generation"]
    Handler --> FocusInput["handleFocusChatInput()\nFocuses input field"]
    Handler --> SendEdit["handleSendEdit()\nEdits and resends message"]
    
    SendMessage --> ValidateSettings["validateChatSettings()"]
    ValidateSettings --> CreateTempMsg["createTempMessages()"]
    CreateTempMsg --> ModelSelection{"Select Model Type"}
    
    ModelSelection -- "Tools" --> ToolHandler["Handle tools requests"]
    ModelSelection -- "Local" --> LocalHandler["Handle local model requests"]
    ModelSelection -- "Hosted" --> HostedHandler["Handle hosted model requests"]
    
    ToolHandler --> CreateChatRecord["Create/update chat record"]
    LocalHandler --> CreateChatRecord
    HostedHandler --> CreateChatRecord
    
    CreateChatRecord --> CreateMessageRecords["Create message records"]
    CreateMessageRecords --> UpdateState["Update UI state"]
```

Sources:
- [components/chat/chat-hooks/use-chat-handler.tsx:25-422]()

## Quick Settings

The `QuickSettings` component allows users to quickly select predefined configurations:

- Model selection
- Preset selection
- Assistant selection
- Temperature and other parameter adjustments

This provides a streamlined way to switch between different chat configurations without navigating through the full settings interface.

Sources:
- [components/chat/quick-settings.tsx:28-308]()
- [components/chat/quick-setting-option.tsx:17-71]()

## Database Integration

The Chat System interacts with the database to persist conversations:

1. **Chat Records**: Stores metadata about chat sessions
2. **Message Records**: Stores the content of individual messages
3. **Chat File Records**: Associates files with specific chats

```typescript
// Example database operations
- getMessagesByChatId(): Retrieves all messages for a chat
- getChatById(): Retrieves chat metadata
- updateChat(): Updates chat properties
- createChatFiles(): Associates files with a chat
- deleteMessagesIncludingAndAfter(): Removes messages for editing
```

Sources:
- [db/chat-files.ts:4-50]()
- [components/chat/chat-hooks/use-chat-handler.tsx:340-365]()
- [components/chat/chat-ui.tsx:79-182]()

## Integration with Other Systems

The Chat System integrates with several other components:

1. **LLM Integration System** ([LLM Integration System](#2)): Sends formatted messages to language models and processes responses
2. **File and Retrieval System** ([File and Retrieval System](#4)): Attaches files to messages and retrieves relevant content during conversations
3. **Workspace System** ([Workspace System](#5.2)): Retrieves workspace context and settings
4. **User Management** ([User Management](#5.1)): Uses profile information for personalized responses

This central position in the application architecture makes the Chat System the primary user interface for interacting with the core AI functionality of Chatbot UI.

---

# Page: Chat Handlers

# Chat Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat/chat-helpers/index.ts](components/chat/chat-helpers/index.ts)
- [components/chat/chat-hooks/use-chat-handler.tsx](components/chat/chat-hooks/use-chat-handler.tsx)
- [components/chat/quick-setting-option.tsx](components/chat/quick-setting-option.tsx)
- [components/chat/quick-settings.tsx](components/chat/quick-settings.tsx)
- [components/models/model-icon.tsx](components/models/model-icon.tsx)
- [components/sidebar/items/assistants/assistant-item.tsx](components/sidebar/items/assistants/assistant-item.tsx)
- [components/sidebar/items/chat/chat-item.tsx](components/sidebar/items/chat/chat-item.tsx)
- [lib/build-prompt.ts](lib/build-prompt.ts)
- [lib/consume-stream.ts](lib/consume-stream.ts)

</details>



## Purpose and Scope

This document details the Chat Handlers system, which manages the core logic for processing chat interactions in Chatbot UI. Chat Handlers orchestrate the flow of messages between users and LLMs, handling message generation, retrieval augmentation, streaming responses, and persisting conversations. 

For information about how messages are rendered in the UI, see [Message Components](#3.2). For details on user input processing, see [Chat Input](#3.3).

## Overview

The Chat Handlers system is built around the `useChatHandler` hook which provides functions for creating, sending, and managing chat messages. It coordinates interactions with various LLM providers while handling features like context retrieval, streaming responses, and error management.

```mermaid
flowchart TD
    subgraph "Chat Handler System"
        direction TB
        useChatHandler["useChatHandler Hook"]
        chatHelpers["Chat Helper Functions"]
        useChatHandler --> chatHelpers
        
        chatHelpers --> validateSettings["validateChatSettings()"]
        chatHelpers --> handleRetrieval["handleRetrieval()"]
        chatHelpers --> createTempMessages["createTempMessages()"]
        chatHelpers --> processResponse["processResponse()"]
        chatHelpers --> handleCreateChat["handleCreateChat()"]
        chatHelpers --> handleCreateMessages["handleCreateMessages()"]
    end
    
    subgraph "LLM Integration"
        direction TB
        LLMHandlers["LLM Provider Handlers"]
        chatHelpers --> LLMHandlers
        
        LLMHandlers --> handleLocalChat["handleLocalChat()"]
        LLMHandlers --> handleHostedChat["handleHostedChat()"]
        LLMHandlers --> handleToolsChat["Tools Integration"]
    end
    
    subgraph "External Systems"
        direction TB
        DB[(Database)]
        Storage[(File Storage)]
        LLMAPIs["LLM APIs"]
    end
    
    handleCreateChat --> DB
    handleCreateMessages --> DB
    handleCreateMessages --> Storage
    handleLocalChat --> LLMAPIs
    handleHostedChat --> LLMAPIs
    handleToolsChat --> LLMAPIs
```

Sources:
- [components/chat/chat-hooks/use-chat-handler.tsx:25-422]()
- [components/chat/chat-helpers/index.ts:1-511]()

## Message Flow Architecture

The following diagram illustrates the flow of a message from user input through processing to display:

```mermaid
sequenceDiagram
    participant User
    participant ChatInput
    participant useChatHandler
    participant ChatHelpers
    participant LLMProviders
    participant Database
    participant ChatMessages

    User->>ChatInput: Enter message
    ChatInput->>useChatHandler: handleSendMessage()
    Note over useChatHandler: Set UI states (loading, etc.)
    useChatHandler->>ChatHelpers: validateChatSettings()
    
    alt Has files and retrieval enabled
        useChatHandler->>ChatHelpers: handleRetrieval()
        ChatHelpers-->>useChatHandler: Retrieved context
    end
    
    useChatHandler->>ChatHelpers: createTempMessages()
    ChatHelpers-->>useChatHandler: Temporary UI messages

    alt Selected tools present
        useChatHandler->>LLMProviders: /api/chat/tools
    else Local model
        useChatHandler->>ChatHelpers: handleLocalChat()
        ChatHelpers->>LLMProviders: Ollama API
    else Hosted model
        useChatHandler->>ChatHelpers: handleHostedChat()
        ChatHelpers->>LLMProviders: Provider API
    end
    
    LLMProviders-->>ChatHelpers: Stream response
    ChatHelpers->>useChatHandler: processResponse()
    
    alt New chat
        useChatHandler->>ChatHelpers: handleCreateChat()
        ChatHelpers->>Database: Create chat record
    else Existing chat
        useChatHandler->>Database: Update chat timestamp
    end
    
    useChatHandler->>ChatHelpers: handleCreateMessages()
    ChatHelpers->>Database: Create/update messages
    
    useChatHandler->>ChatMessages: Update UI with final messages
    ChatMessages-->>User: Display message
```

Sources:
- [components/chat/chat-hooks/use-chat-handler.tsx:181-410]()
- [components/chat/chat-helpers/index.ts:147-511]()

## Core Hook: useChatHandler

The `useChatHandler` hook provides the primary interface for chat interaction, handling message sending, chat creation, and error management.

### Key Features and Functions

| Function | Purpose |
|----------|---------|
| `handleSendMessage` | Processes user input, sends to appropriate LLM, and handles response |
| `handleNewChat` | Creates a new chat session with appropriate settings |
| `handleStopMessage` | Aborts ongoing message generation |
| `handleSendEdit` | Modifies a previous message and regenerates subsequent responses |
| `handleFocusChatInput` | Utility to focus the chat input element |

Sources:
- [components/chat/chat-hooks/use-chat-handler.tsx:25-422]()

### Context and State Dependencies

The `useChatHandler` hook relies on global context from `ChatbotUIContext` for state management, including:

- User input and profile data
- Chat messages and settings
- Selected workspace, assistant, and tools
- File attachments and images
- UI state flags (isGenerating, firstTokenReceived, etc.)

```mermaid
graph TD
    subgraph "useChatHandler Dependencies"
        direction TB
        ChatbotUIContext["ChatbotUIContext Provider"]
        
        subgraph "State Categories"
            Profile["Profile State"]
            Chat["Chat State"]
            Workspace["Workspace State"]
            Files["Files State"]
            Tools["Tools State"]
            UI["UI State Flags"]
        end
        
        ChatbotUIContext --> Profile
        ChatbotUIContext --> Chat
        ChatbotUIContext --> Workspace
        ChatbotUIContext --> Files
        ChatbotUIContext --> Tools
        ChatbotUIContext --> UI
    end
    
    useChatHandler["useChatHandler Hook"] --> ChatbotUIContext
```

Sources:
- [components/chat/chat-hooks/use-chat-handler.tsx:28-70]()

## Helper Functions

The chat system uses a collection of helper functions to manage different aspects of the chat flow. These functions are imported into the `useChatHandler` hook from `chat-helpers/index.ts`.

### Message Processing Functions

| Function | Description |
|----------|-------------|
| `validateChatSettings` | Ensures that chat settings, model, profile, workspace, and message content are valid |
| `createTempMessages` | Creates temporary user and assistant messages for immediate UI feedback |
| `handleRetrieval` | Processes file retrieval to provide context for the LLM responses |
| `processResponse` | Handles streaming responses from LLMs and updates UI accordingly |
| `handleCreateChat` | Creates a new chat record in the database |
| `handleCreateMessages` | Persists messages to the database and handles file attachments |

Sources:
- [components/chat/chat-helpers/index.ts:26-511]()

### LLM Provider Handling

The system supports multiple LLM providers through specialized handler functions:

```mermaid
flowchart LR
    subgraph "Message Handling"
        direction TB
        handleSendMessage["handleSendMessage()"]
        
        handleSendMessage --> checkTools{"Has Selected Tools?"}
        
        checkTools -->|Yes| toolsRoute["/api/chat/tools"]
        checkTools -->|No| checkModelType{"Provider Type?"}
        
        checkModelType -->|Local| handleLocalChat["handleLocalChat()"]
        checkModelType -->|Hosted| handleHostedChat["handleHostedChat()"]
        
        handleLocalChat --> Ollama["Ollama API"]
        
        handleHostedChat --> providerCheck{"Which Provider?"}
        
        providerCheck -->|OpenAI| OpenAI["/api/chat/openai"]
        providerCheck -->|Anthropic| Anthropic["/api/chat/anthropic"]
        providerCheck -->|Azure| Azure["/api/chat/azure"]
        providerCheck -->|Google| Google["/api/chat/google"]
        providerCheck -->|Mistral| Mistral["/api/chat/mistral"]
        providerCheck -->|Groq| Groq["/api/chat/groq"]
        providerCheck -->|Custom| Custom["/api/chat/custom"]
    end
```

Sources:
- [components/chat/chat-helpers/index.ts:147-246]()
- [components/chat/chat-hooks/use-chat-handler.tsx:284-309]()

## Stream Processing

The system handles streaming responses from LLMs through the `processResponse` function and `consumeReadableStream` utility:

```mermaid
flowchart TD
    response["LLM Response Stream"] --> consumeStream["consumeReadableStream()"]
    consumeStream --> processChunk["Process Each Chunk"]
    processChunk --> updateUI["Update UI with Partial Text"]
    updateUI --> checkDone{"Stream Done?"}
    checkDone -->|No| processChunk
    checkDone -->|Yes| returnFullText["Return Complete Response"]
```

Sources:
- [components/chat/chat-helpers/index.ts:281-344]()
- [lib/consume-stream.ts:1-32]()

### Stream Handling Process

1. The response stream is received from the LLM provider
2. `consumeReadableStream` processes the stream chunk by chunk
3. Each chunk is parsed and added to the full text
4. The UI is updated with the current accumulated text
5. When the stream is complete, the full response is returned

The system also handles proper abortion of streams when the user cancels message generation.

Sources:
- [lib/consume-stream.ts:1-32]()
- [components/chat/chat-helpers/index.ts:281-344]()

## Message Building and Context Management

Before sending messages to LLMs, the system builds appropriately formatted messages with context from various sources.

### Context Sources

1. **System Instructions**: Base prompt and workspace instructions
2. **User Profile Context**: Information about the user (when enabled)
3. **File Retrieval Content**: Relevant information extracted from files
4. **Message History**: Previous messages in the conversation
5. **Images**: Images attached to messages (for multimodal models)

```mermaid
flowchart TD
    buildFinalMessages["buildFinalMessages()"] --> buildBasePrompt["buildBasePrompt()"]
    
    subgraph "Context Sources"
        direction TB
        basePrompt["Base System Prompt"]
        profileContext["User Profile Context"]
        workspaceInstructions["Workspace Instructions"]
        assistantInfo["Assistant Information"]
        retrievalText["Retrieved File Content"]
        messageHistory["Message History"]
        imageAttachments["Image Attachments"]
    end
    
    buildBasePrompt --> combineContext["Combine Initial Context"]
    combineContext --> tokenLimit{"Check Token Limit"}
    
    tokenLimit --> truncateHistory["Truncate History If Needed"]
    truncateHistory --> formatMessages["Format for Provider"]
    
    retrievalText --> formatMessages
    imageAttachments --> formatMessages
    
    formatMessages --> finalPayload["Final Message Payload"]
```

Sources:
- [lib/build-prompt.ts:1-261]()

### Provider-Specific Adaptation

The system adapts messages for specific LLM providers, with special handling for providers like Google Gemini that require different message formats:

```mermaid
flowchart TD
    buildFinalMessages["buildFinalMessages()"] --> checkProvider{"Check Provider"}
    
    checkProvider -->|Standard| standardFormat["Standard OpenAI Format"]
    checkProvider -->|Google| adaptGoogle["adaptMessagesForGoogleGemini()"]
    
    adaptGoogle --> checkModel{"Check Model Type"}
    checkModel -->|Text| textAdapt["Adapt for Gemini Pro"]
    checkModel -->|Multimodal| visionAdapt["adaptMessagesForGeminiVision()"]
```

Sources:
- [lib/build-prompt.ts:186-259]()

## Integration with Other Systems

The Chat Handlers system integrates with several other systems in the Chatbot UI application:

### Quicksettings and Model Selection

The Chat Handlers system works with the QuickSettings component to allow users to quickly switch between presets and assistants.

```mermaid
flowchart TD
    QuickSettings["QuickSettings Component"] --> SelectModel["Select Model/Assistant/Preset"]
    SelectModel --> UpdateChatSettings["Update chatSettings State"]
    UpdateChatSettings --> useChatHandler["useChatHandler"]
    useChatHandler --> SendWithSettings["Send Messages with Selected Settings"]
```

Sources:
- [components/chat/quick-settings.tsx:62-132]()
- [components/chat/chat-hooks/use-chat-handler.tsx:102-176]()

### File Retrieval System

When message generation is augmented with file retrieval:

```mermaid
flowchart TD
    handleSendMessage["handleSendMessage()"] --> checkRetrieval{"useRetrieval Enabled?"}
    checkRetrieval -->|No| skipRetrieval["Skip Retrieval"]
    checkRetrieval -->|Yes| handleRetrieval["handleRetrieval()"]
    
    handleRetrieval --> apiCall["/api/retrieval/retrieve"]
    apiCall --> processResults["Process Results"]
    processResults --> buildContext["Add to Message Context"]
    buildContext --> sendToLLM["Send to LLM"]
```

Sources:
- [components/chat/chat-helpers/index.ts:54-80]()
- [components/chat/chat-hooks/use-chat-handler.tsx:236-248]()

## Error Handling

The Chat Handlers system includes comprehensive error handling for various scenarios:

1. **Validation Errors**: Checks for missing or invalid settings, user profiles, workspaces, etc.
2. **API Errors**: Handles errors from LLM provider APIs with appropriate user feedback
3. **Stream Interruptions**: Manages aborted streams when users cancel generation
4. **UI Recovery**: Restores input state when errors occur during message generation

Sources:
- [components/chat/chat-helpers/index.ts:26-52]()
- [components/chat/chat-helpers/index.ts:263-279]()
- [components/chat/chat-hooks/use-chat-handler.tsx:384-389]()

## Configuration and Model Support

The Chat Handlers system supports various LLM providers through a unified interface:

```mermaid
graph TD
    subgraph "Supported Model Providers"
        direction TB
        OpenAI["OpenAI"]
        Azure["Azure OpenAI"]
        Anthropic["Anthropic"]
        Mistral["Mistral"]
        Google["Google Gemini"]
        Groq["Groq"]
        Perplexity["Perplexity"]
        Ollama["Ollama (Local)"]
        Custom["Custom Models"]
    end
    
    subgraph "Chat Handler System"
        direction TB
        handleSendMessage["handleSendMessage()"]
        handleLocalChat["handleLocalChat()"]
        handleHostedChat["handleHostedChat()"]
    end
    
    handleSendMessage --> handleLocalChat
    handleSendMessage --> handleHostedChat
    
    handleLocalChat --> Ollama
    
    handleHostedChat --> OpenAI
    handleHostedChat --> Azure
    handleHostedChat --> Anthropic
    handleHostedChat --> Mistral
    handleHostedChat --> Google
    handleHostedChat --> Groq
    handleHostedChat --> Perplexity
    handleHostedChat --> Custom
```

The system identifies the appropriate provider based on the selected model and user configurations.

Sources:
- [components/models/model-icon.tsx:20-106]()
- [components/chat/chat-helpers/index.ts:190-247]()
- [components/chat/chat-hooks/use-chat-handler.tsx:208-220]()

## Summary

The Chat Handlers system forms the core of the chat interaction functionality in Chatbot UI. It provides a flexible, extensible architecture for handling conversations with multiple LLM providers while supporting features like context retrieval, streaming responses, and message persistence.

The system is designed to adapt to different providers and configurations while maintaining a consistent user experience. Through careful state management and error handling, it ensures robust performance even in challenging scenarios.

---

# Page: Message Components

# Message Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat/chat-ui.tsx](components/chat/chat-ui.tsx)
- [components/messages/message.tsx](components/messages/message.tsx)
- [db/chat-files.ts](db/chat-files.ts)

</details>



This document details the message components system that renders and manages individual chat messages within the Chatbot UI. These components are responsible for displaying user and assistant messages, handling message interactions, and rendering content like text, code, images, and file references. For information about handling chat input, see [Chat Input](#3.3).

## Overview

The message component system transforms structured message data into interactive UI elements that display conversation content. It supports markdown formatting, image display, file source references, and user interactions like editing and copying messages.

```mermaid
graph TD
    subgraph "Message System Components"
        Message["Message Component"]
        MessageMarkdown["MessageMarkdown"]
        MessageActions["MessageActions"]
        FilePreview["FilePreview"]
    end
    
    subgraph "Data Sources"
        MessageData["messages Table"]
        FileItems["file_items Table"]
        Files["files Table"]
        Images["Message Images"]
    end
    
    subgraph "User Interactions"
        Copy["Copy Message"]
        Edit["Edit Message"]
        Regenerate["Regenerate Response"]
        ViewSources["View Sources"]
        ViewImage["View Image"]
    end
    
    MessageData --> Message
    FileItems --> Message
    Files --> Message
    Images --> Message
    
    Message --> MessageMarkdown
    Message --> MessageActions
    Message --> FilePreview
    
    MessageActions --> Copy
    MessageActions --> Edit
    MessageActions --> Regenerate
    Message --> ViewSources
    Message --> ViewImage
```

Sources: [components/messages/message.tsx:1-445]()

## Message Component Architecture

The message component system centers around the `Message` component, which renders individual chat messages and integrates with various helper components to handle specialized rendering and interactions.

```mermaid
classDiagram
    class Message {
        +Props: MessageProps
        +Render message with role styling
        +Handle message actions
        +Render file references
        +Display image attachments
    }
    
    class MessageMarkdown {
        +Render content with Markdown
        +Format code blocks
        +Handle tables, lists, etc.
    }
    
    class MessageActions {
        +Copy message
        +Edit message
        +Regenerate responses
    }
    
    class FilePreview {
        +Preview file content
        +Display image in modal
        +Show file item details
    }
    
    Message --> MessageMarkdown : Uses for content
    Message --> MessageActions : Shows for interactions
    Message --> FilePreview : Opens when needed
```

The Message component uses several key state variables:
- `isHovering`: Controls visibility of action buttons
- `isEditing`: Toggles between display and edit modes
- `viewSources`: Controls expansion of file source references
- `editedMessage`: Stores content during editing

Sources: [components/messages/message.tsx:38-445]()

## Message Rendering

### Appearance and Styling

Messages are styled differently based on their role:
- **User messages**: Displayed with user avatar/icon
- **Assistant messages**: Displayed with assistant avatar or model icon
- **System messages**: Displayed as prompts with a pencil icon

The message container adapts to screen sizes through responsive width classes:
```
sm:w-[550px] md:w-[650px] lg:w-[650px] xl:w-[700px]
```

Sources: [components/messages/message.tsx:183-192](), [components/messages/message.tsx:205-266]()

### Core Content Rendering

Messages render different content types:

1. **Text content**: Rendered through the `MessageMarkdown` component
2. **Image attachments**: Displayed as clickable images 
3. **File references**: Shown as collapsible source citations

During generation, the message shows loading indicators appropriate to the current tool in use:
- Basic loading indicator for standard responses
- "Searching files..." for retrieval operations
- Tool-specific indicators for other tools

Sources: [components/messages/message.tsx:269-310](), [components/messages/message.tsx:379-406]()

## File Source References

When messages reference files (through retrieval), the system displays source information:

```mermaid
flowchart TD
    Message["Message Component"] --> SourcesSummary["Sources Summary"]
    SourcesSummary --> ToggleView{"View Sources?"}
    
    ToggleView -- No --> CollapsedView["Show Count Summary"]
    ToggleView -- Yes --> ExpandedView["Expanded Source View"]
    
    ExpandedView --> FilesList["Files List"]
    FilesList --> FileDetails["File Details per Source"]
    FileDetails --> FileItemsList["File Item Snippets"]
    
    FileItemsList --> ItemClicked{"Item Clicked?"}
    ItemClicked -- Yes --> FilePreview["Open File Item Preview"]
```

The file source display:
1. Groups file items by parent file
2. Shows a count of sources and files
3. Allows expanding to view detailed source references
4. Makes source snippets clickable to view full context

Sources: [components/messages/message.tsx:312-377](), [components/messages/message.tsx:432-442]()

## Message Interactions

The Message component supports several user interactions:

| Interaction | Description | Implementation |
|-------------|-------------|----------------|
| Copy | Copies message content to clipboard | Uses clipboard API with fallback |
| Edit | Allows editing message content | Switches to textarea mode |
| Regenerate | Regenerates the last assistant response | Calls `handleSendMessage` with regenerate flag |
| View Sources | Expands/collapses file references | Toggles `viewSources` state |
| View Images | Previews attached images | Opens FilePreview component |

For edit functionality, the component:
1. Switches to a textarea input
2. Maintains state in `editedMessage`
3. Provides Save/Cancel buttons
4. Supports Cmd+Enter to submit edits

Sources: [components/messages/message.tsx:81-127](), [components/messages/message.tsx:407-417](), [components/messages/message.tsx:194-202]()

## Images in Messages

Messages can contain image attachments:

1. Images are stored in `message.image_paths`
2. The component renders each image as a clickable thumbnail
3. Clicking an image opens a full-size preview using `FilePreview`
4. Images can be base64-encoded or retrieved from storage URLs

```mermaid
flowchart TD
    MessageComponent["Message Component"] --> CheckImages{"Has Images?"}
    CheckImages -- No --> Skip["Skip Image Rendering"]
    CheckImages -- Yes --> RenderImages["Render Image Thumbnails"]
    RenderImages --> ImageClicked{"Image Clicked?"}
    ImageClicked -- Yes --> ShowPreview["Show Image Preview"]
    ShowPreview --> FilePreview["FilePreview Component"]
```

Sources: [components/messages/message.tsx:379-406](), [components/messages/message.tsx:420-430]()

## Integration with Chat UI

The Message component is used within the ChatMessages component, which is integrated into the ChatUI. The ChatUI component:

1. Fetches messages from the database when a chat is selected
2. Retrieves associated file items and images
3. Sets up the context for message rendering
4. Handles scroll behavior for the message list

```mermaid
flowchart TD
    ChatUI["ChatUI Component"] --> FetchData["Fetch Message Data"]
    FetchData --> LoadMessages["Load Messages"]
    LoadMessages --> LoadImages["Load Message Images"]
    LoadImages --> LoadFileItems["Load File Items"]
    LoadFileItems --> SetupContext["Setup Chat Context"]
    SetupContext --> RenderMessages["Render ChatMessages"]
    RenderMessages --> Message["Individual Message Components"]
```

Sources: [components/chat/chat-ui.tsx:79-151](), [components/chat/chat-ui.tsx:210-219]()

## Message Data Structure

The Message component works with these key data structures:

```mermaid
classDiagram
    class Messages {
        id: string
        role: "user" | "assistant" | "system"
        content: string
        model: string
        assistant_id?: string
        image_paths: string[]
        sequence_number: number
    }
    
    class FileItems {
        id: string
        file_id: string
        content: string
    }
    
    class MessageFileItems {
        message_id: string
        file_item_id: string
    }
    
    class MessageImage {
        messageId: string
        path: string
        base64: string
        url: string
        file: File | null
    }
    
    Messages "1" -- "many" MessageFileItems
    FileItems "1" -- "many" MessageFileItems
    Messages "1" -- "many" MessageImage
```

The flow of data from database to UI:
1. Messages are fetched from the `messages` table by chat ID
2. File items are fetched through message-file-item relationships
3. Images are fetched from storage and converted to base64
4. Data is passed to the Message component for rendering

Sources: [components/chat/chat-ui.tsx:79-151](), [db/chat-files.ts:4-22]()

## Conclusion

The Message Component system is a flexible rendering engine for chat messages that handles various content types and user interactions. It integrates with the file system, markdown rendering, and image handling to provide a comprehensive message display experience.

---

# Page: Chat Input

# Chat Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/[locale]/login/page.tsx](app/[locale]/login/page.tsx)
- [components/chat/chat-hooks/use-chat-history.tsx](components/chat/chat-hooks/use-chat-history.tsx)
- [components/chat/chat-hooks/use-prompt-and-command.tsx](components/chat/chat-hooks/use-prompt-and-command.tsx)
- [components/chat/chat-input.tsx](components/chat/chat-input.tsx)
- [components/ui/submit-button.tsx](components/ui/submit-button.tsx)
- [public/locales/de/translation.json](public/locales/de/translation.json)

</details>



This document describes the Chat Input component in Chatbot UI, which serves as the primary interface for users to enter messages, commands, and upload files to interact with the AI assistant. This component is responsible for capturing user input, handling special command syntax, and managing file attachments.

For information about how messages are handled after submission, see [Chat Handlers](#3.1).

## Purpose and Functionality

The Chat Input component provides users with a versatile input field that supports:

1. Plain text messages to the AI
2. Special command syntax triggers (/, @, #, !)
3. File uploads and image pasting
4. Message history navigation
5. Integration with tools and assistants

```mermaid
flowchart TD
    subgraph "Chat Input System"
        direction TB
        ChatInput["ChatInput Component"]
        TextEntry["Text Entry Field"]
        CommandDetection["Command Detection"]
        FileUpload["File Upload"]
        
        ChatInput --> TextEntry
        ChatInput --> CommandDetection
        ChatInput --> FileUpload
    end
    
    subgraph "Command Triggers"
        SlashCommand["/command - Prompts"]
        AtCommand["@command - Assistants"]
        HashCommand["#command - Files"]
        ExclamationCommand["!command - Tools"]
        
        CommandDetection --> SlashCommand
        CommandDetection --> AtCommand
        CommandDetection --> HashCommand
        CommandDetection --> ExclamationCommand
    end
    
    subgraph "Associated Pickers"
        PromptPicker["Prompt Picker"]
        AssistantPicker["Assistant Picker"]
        FilePicker["File Picker"]
        ToolPicker["Tool Picker"]
        
        SlashCommand --> PromptPicker
        AtCommand --> AssistantPicker
        HashCommand --> FilePicker
        ExclamationCommand --> ToolPicker
    end
    
    ChatInput --> SendMessage["Send Message"]
    SendMessage --> ChatHandler["Chat Handler"]
```

Sources: [components/chat/chat-input.tsx:1-281]()

## Component Implementation

The `ChatInput` component is a complex React component that integrates with several hooks and the application's global context to provide its functionality.

### Key Components and Hooks

```mermaid
flowchart LR
    subgraph "Core Component"
        ChatInput["ChatInput Component"]
    end
    
    subgraph "Custom Hooks"
        useChatHandler["useChatHandler"]
        usePromptAndCommand["usePromptAndCommand"]
        useSelectFileHandler["useSelectFileHandler"]
        useChatHistoryHandler["useChatHistoryHandler"]
        useHotkey["useHotkey"]
    end
    
    subgraph "UI Components"
        TextareaAutosize["TextareaAutosize"]
        ChatCommandInput["ChatCommandInput"]
        ChatFilesDisplay["ChatFilesDisplay"]
        Icons["UI Icons"]
    end
    
    subgraph "Context"
        ChatbotUIContext["ChatbotUIContext"]
    end
    
    ChatInput --> useChatHandler
    ChatInput --> usePromptAndCommand
    ChatInput --> useSelectFileHandler
    ChatInput --> useChatHistoryHandler
    ChatInput --> useHotkey
    
    ChatInput --> TextareaAutosize
    ChatInput --> ChatCommandInput
    ChatInput --> ChatFilesDisplay
    ChatInput --> Icons
    
    ChatInput <--> ChatbotUIContext
```

Sources: [components/chat/chat-input.tsx:1-65]()

The Chat Input component is implemented as a function component in React. It uses several hooks to handle different aspects of input processing:

1. `useChatHandler` - Manages sending messages and stopping generation
2. `usePromptAndCommand` - Detects and processes command syntax
3. `useSelectFileHandler` - Handles file selection and uploads
4. `useChatHistoryHandler` - Manages navigation through message history

### Component Structure

The component renders several UI elements:

1. `ChatFilesDisplay` - Shows selected files for the current message
2. Selected tools display - Shows tools that have been selected using the ! command
3. Selected assistant information - Shows the currently selected assistant
4. Main input area - A textarea with auto-resize capability
5. Upload button - For file selection
6. Send/Stop button - For sending messages or stopping generation

Sources: [components/chat/chat-input.tsx:165-280]()

## Input Processing Flow

When a user interacts with the Chat Input, their input goes through several processing steps depending on the type of interaction.

```mermaid
flowchart TD
    UserInput["User Input"] --> InputType{Input Type?}
    
    InputType -- "Text Entry" --> CommandDetection{Command Syntax?}
    InputType -- "File Upload" --> HandleFile["Process File Upload"]
    InputType -- "Keyboard Shortcut" --> HandleShortcut["Process Shortcut"]
    
    CommandDetection -- "/ (Slash)" --> PromptCommand["Open Prompt Picker"]
    CommandDetection -- "@ (At)" --> AssistantCommand["Open Assistant Picker"]
    CommandDetection -- "# (Hashtag)" --> FileCommand["Open File Picker"]
    CommandDetection -- "! (Exclamation)" --> ToolCommand["Open Tool Picker"]
    CommandDetection -- "No Command" --> RegularInput["Update userInput State"]
    
    PromptCommand --> PickerSelection{User Selects Item?}
    AssistantCommand --> PickerSelection
    FileCommand --> PickerSelection
    ToolCommand --> PickerSelection
    
    PickerSelection -- "Yes" --> HandleSelection["Process Selection"]
    PickerSelection -- "No" --> ClosePicker["Close Picker"]
    
    HandleSelection --> UpdateInput["Update Input Text"]
    HandleFile --> UpdateAttachments["Update File Attachments"]
    
    UpdateInput --> ReadyToSend["Ready to Send"]
    UpdateAttachments --> ReadyToSend
    RegularInput --> ReadyToSend
    
    ReadyToSend -- "Enter Key/Send Button" --> SendMessage["Send Message"]
```

Sources: [components/chat/chat-input.tsx:84-142](), [components/chat/chat-hooks/use-prompt-and-command.tsx:32-66]()

### Text Input Processing

The text input is processed by the `handleInputChange` function from the `usePromptAndCommand` hook. This function:

1. Checks for command syntax patterns using regular expressions
2. Opens the appropriate picker based on detected command
3. Updates the UI state accordingly

```
// Command detection regular expressions
const atTextRegex = /@([^ ]*)$/       // For @ commands (assistants)
const slashTextRegex = /\/([^ ]*)$/   // For / commands (prompts)
const hashtagTextRegex = /#([^ ]*)$/  // For # commands (files)
const toolTextRegex = /!([^ ]*)$/     // For ! commands (tools)
```

Sources: [components/chat/chat-hooks/use-prompt-and-command.tsx:32-66]()

### Keyboard Shortcuts

The Chat Input component handles several keyboard shortcuts:

- `Enter` (without Shift) - Send message
- `Tab`/`ArrowUp`/`ArrowDown` - Navigate within pickers when open
- `Shift+Ctrl+ArrowUp` - Navigate to previous user message in history
- `Shift+Ctrl+ArrowDown` - Navigate to next user message in history
- `l` (global hotkey) - Focus the chat input

Sources: [components/chat/chat-input.tsx:29-31](), [components/chat/chat-input.tsx:84-141]()

### File Handling

The component supports two methods for adding files:

1. Clicking the plus icon to select files from the device
2. Pasting images directly into the input (for models that support image input)

File handling is implemented with:
- A hidden file input element for device selection
- A paste event handler for direct image pasting

The component checks if image input is supported by the selected model before accepting image files.

Sources: [components/chat/chat-input.tsx:144-163](), [components/chat/chat-input.tsx:220-236]()

## Command System and Pickers

The Chat Input implements a sophisticated command system that allows users to quickly access different functionalities.

### Command Types and Functionality

| Command Prefix | Opens                | Purpose                                     |
|----------------|----------------------|---------------------------------------------|
| /              | Prompt Picker        | Select saved prompts to insert into input   |
| @              | Assistant Picker     | Select an AI assistant to chat with         |
| #              | File Picker          | Select files or collections for retrieval   |
| !              | Tool Picker          | Select tools for the AI to use              |

Each command triggers a different picker interface that appears above the input field, allowing users to select items relevant to their query.

### Command Selection Handling

When a user selects an item from a picker, the corresponding handler is called:

1. `handleSelectPrompt` - Inserts the prompt content into the input
2. `handleSelectUserFile` - Adds the file to the current message and enables retrieval
3. `handleSelectUserCollection` - Adds all files from a collection to the message
4. `handleSelectTool` - Adds the tool to the selected tools list
5. `handleSelectAssistant` - Sets the selected assistant and updates chat settings

Sources: [components/chat/chat-hooks/use-prompt-and-command.tsx:68-180]()

## Message History Navigation

The Chat Input includes functionality to navigate through previous user messages, implemented via the `useChatHistoryHandler` hook.

```mermaid
flowchart TD
    UserAction["User Presses Shift+Ctrl+Arrow"] --> Direction{Direction?}
    
    Direction -- "Up Arrow" --> PreviousMessage["Find Previous User Message"]
    Direction -- "Down Arrow" --> NextMessage["Find Next User Message"]
    
    PreviousMessage --> UpdateMessageIndex["Update Message History Index"]
    NextMessage --> UpdateMessageIndex
    
    UpdateMessageIndex --> UpdateInputText["Update Input Text With Message Content"]
    
    subgraph "useChatHistoryHandler"
        PreviousMessage
        NextMessage
        UpdateMessageIndex
        UpdateInputText
    end
```

Sources: [components/chat/chat-hooks/use-chat-history.tsx:1-77]()

The history navigation system:
1. Keeps track of the current position in message history
2. Allows navigation to previous/next user messages
3. Updates the input field with the content of the selected message

This is particularly useful for users who want to modify and resend previous messages.

## Integration with Chat System

The Chat Input component is a critical part of the larger chat system. It interacts with various other components and hooks to provide its functionality.

```mermaid
flowchart TD
    subgraph "Chat Input System"
        ChatInput["ChatInput Component"]
        InputHandlers["Input Handlers"]
        CommandSystem["Command System"]
        FileUpload["File Upload"]
    end
    
    subgraph "Chat Message Flow"
        ChatInput -- "Send Message" --> useChatHandler["useChatHandler"]
        useChatHandler --> ChatMessages["Chat Messages Component"]
        useChatHandler --> APIEndpoints["LLM API Endpoints"]
    end
    
    subgraph "Picker Components"
        CommandSystem --> PromptPicker["Prompt Picker"]
        CommandSystem --> FilePicker["File Picker"]
        CommandSystem --> ToolPicker["Tool Picker"]
        CommandSystem --> AssistantPicker["Assistant Picker"]
    end
    
    subgraph "Context State"
        ChatbotUIContext["ChatbotUIContext"]
        ChatInput <--> ChatbotUIContext
        useChatHandler <--> ChatbotUIContext
        PromptPicker <--> ChatbotUIContext
        FilePicker <--> ChatbotUIContext
        ToolPicker <--> ChatbotUIContext
        AssistantPicker <--> ChatbotUIContext
    end
```

Sources: [components/chat/chat-input.tsx:1-281](), [components/chat/chat-hooks/use-prompt-and-command.tsx:1-190]()

When a message is sent, the `handleSendMessage` function from `useChatHandler` is called, which then processes the message and sends it to the appropriate API endpoint.

## Conclusion

The Chat Input component serves as the central user interaction point in the Chatbot UI system. Its sophisticated design allows users to not only send text messages but also leverage a rich command system, integrate files, and use specialized tools and assistants.

The component balances complex functionality with usability through keyboard shortcuts, command syntax, and visual feedback. Its integration with the global application context and specialized hooks enables it to coordinate with other components in the system while maintaining separation of concerns.

---

# Page: File and Retrieval System

# File and Retrieval System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/api/retrieval/process/route.ts](app/api/retrieval/process/route.ts)
- [components/chat/chat-hooks/use-select-file-handler.tsx](components/chat/chat-hooks/use-select-file-handler.tsx)
- [db/files.ts](db/files.ts)
- [db/storage/files.ts](db/storage/files.ts)

</details>



This document describes the File and Retrieval System within Chatbot UI. This system allows users to upload various document types, processes them into searchable text chunks, generates embeddings, and enables semantic retrieval of content during chat conversations. For information about the Chat System that uses this retrieval capability, see [Chat System](#3).

## Overview

The File and Retrieval System provides document-based knowledge to enhance the chatbot's responses with specific information from user files. It supports multiple file formats, different embedding providers, and integrates with the workspace system.

```mermaid
flowchart TD
    subgraph "File Upload Flow"
        Upload["File Upload"] --> Validation["File Validation"]
        Validation --> Storage["Supabase Storage"]
        Storage --> Processing["File Processing"]
        Processing --> Chunking["Text Chunking"]
        Chunking --> Embedding["Embedding Generation"]
        Embedding --> Database[(Supabase Database)]
    end

    subgraph "Retrieval Flow"
        Query["User Query"] --> Similarity["Similarity Search"]
        Similarity --> Fetch["Fetch Relevant Chunks"]
        Fetch --> Context["Add to Chat Context"]
        Database --> Similarity
    end
```

Sources: [db/files.ts:61-154](), [app/api/retrieval/process/route.ts:16-175](), [components/chat/chat-hooks/use-select-file-handler.tsx:48-198]()

## Supported File Types

The system accepts and processes these file formats:

| File Extension | MIME Type | Processing Function |
|----------------|-----------|---------------------|
| .pdf | application/pdf | processPdf |
| .txt | text/plain | processTxt |
| .csv | text/csv | processCSV |
| .json | application/json | processJSON |
| .md | text/markdown | processMarkdown |
| .docx | application/vnd.openxmlformats-officedocument.wordprocessingml.document | Special handling via mammoth |

Sources: [components/chat/chat-hooks/use-select-file-handler.tsx:8-15](), [app/api/retrieval/process/route.ts:78-98]()

## System Components

### File Upload and Storage

```mermaid
sequenceDiagram
    participant Client as "Client Browser"
    participant FileHandler as "useSelectFileHandler"
    participant FileDB as "files.ts DB Functions"
    participant Storage as "Supabase Storage"
    participant API as "Process API Route"
    participant DB as "Supabase Database"
    
    Client->>FileHandler: Select File
    FileHandler->>FileHandler: Validate File Type & Size
    FileHandler->>FileDB: createFile() or createDocXFile()
    FileDB->>DB: Insert file metadata
    FileDB->>Storage: uploadFile()
    FileDB->>API: POST /api/retrieval/process
    API->>Storage: Download file
    API->>API: Process by file type
    API->>API: Generate embeddings
    API->>DB: Store chunks & embeddings
    API->>DB: Update file tokens count
    API->>Client: Response
```

Sources: [components/chat/chat-hooks/use-select-file-handler.tsx:48-198](), [db/files.ts:61-218](), [db/storage/files.ts:4-35](), [app/api/retrieval/process/route.ts:16-175]()

### Database Structure

```mermaid
erDiagram
    files ||--o{ file_items : contains
    files ||--o{ file_workspaces : belongs_to
    workspaces ||--o{ file_workspaces : contains
    
    files {
        string id PK
        string user_id FK
        string name
        string description
        string file_path
        number size
        string type
        number tokens
    }
    
    file_items {
        string id PK
        string file_id FK
        string user_id FK
        string content
        number tokens
        vector openai_embedding
        vector local_embedding
    }
    
    file_workspaces {
        string id PK
        string file_id FK
        string workspace_id FK
        string user_id FK
    }
    
    workspaces {
        string id PK
        string name
        string user_id FK
    }
```

Sources: [db/files.ts:7-39](), [app/api/retrieval/process/route.ts:140-153]()

## File Processing Pipeline

The file processing pipeline handles different file types and converts them into usable text chunks for embedding.

### Detailed Processing Flow

```mermaid
flowchart TD
    Upload["File Upload"] --> FileExtCheck{"Check File Extension"}
    
    FileExtCheck -- ".docx" --> DocxHandler["mammoth.extractRawText()"]
    DocxHandler --> CreateDocXFile["createDocXFile()"]
    
    FileExtCheck -- "other files" --> CreateFile["createFile()"]
    
    CreateDocXFile --> SaveFileRecord["Save File Record"]
    CreateFile --> SaveFileRecord
    
    SaveFileRecord --> UploadToStorage["Upload to Supabase Storage"]
    UploadToStorage --> CallProcessAPI["Call Process API"]
    
    CallProcessAPI -- ".docx" --> DocxProcessAPI["/api/retrieval/process/docx"]
    CallProcessAPI -- "other files" --> ProcessAPI["/api/retrieval/process"]
    
    ProcessAPI --> FileTypeProcessor{"Process By File Type"}
    
    FileTypeProcessor -- ".pdf" --> PdfProcessor["processPdf()"]
    FileTypeProcessor -- ".txt" --> TxtProcessor["processTxt()"]
    FileTypeProcessor -- ".csv" --> CsvProcessor["processCSV()"]
    FileTypeProcessor -- ".json" --> JsonProcessor["processJSON()"]
    FileTypeProcessor -- ".md" --> MdProcessor["processMarkdown()"]
    
    PdfProcessor --> Chunks["Text Chunks"]
    TxtProcessor --> Chunks
    CsvProcessor --> Chunks
    JsonProcessor --> Chunks
    MdProcessor --> Chunks
    DocxProcessAPI --> Chunks
    
    Chunks --> EmbeddingProvider{"Embedding Provider?"}
    
    EmbeddingProvider -- "OpenAI" --> OpenAIEmbed["OpenAI Embeddings API"]
    EmbeddingProvider -- "Local" --> LocalEmbed["generateLocalEmbedding()"]
    
    OpenAIEmbed --> StoreInDB["Store Chunks & Embeddings in DB"]
    LocalEmbed --> StoreInDB
    
    StoreInDB --> UpdateTokenCount["Update File Token Count"]
```

Sources: [components/chat/chat-hooks/use-select-file-handler.tsx:48-198](), [db/files.ts:61-218](), [app/api/retrieval/process/route.ts:16-175]()

## Embedding Generation

The system supports two embedding providers:

1. **OpenAI Embeddings**: Uses OpenAI's embedding API (text-embedding-3-small model)
2. **Local Embeddings**: Generates embeddings locally with `generateLocalEmbedding()`

```mermaid
flowchart TD
    Chunks["Text Chunks"] --> EmbeddingProvider{"embeddingsProvider?"}
    
    EmbeddingProvider -- "openai" --> CheckAPIKey["Check API Key"]
    CheckAPIKey -- "Azure OpenAI" --> AzureConfig["Configure Azure OpenAI Client"]
    CheckAPIKey -- "OpenAI" --> OpenAIConfig["Configure OpenAI Client"]
    
    AzureConfig --> GenerateOpenAIEmbeddings["Generate Embeddings with text-embedding-3-small"]
    OpenAIConfig --> GenerateOpenAIEmbeddings
    
    EmbeddingProvider -- "local" --> LocalEmbedding["Generate Local Embeddings"]
    
    GenerateOpenAIEmbeddings --> MapEmbeddings["Map Embeddings to Chunks"]
    LocalEmbedding --> MapEmbeddings
    
    MapEmbeddings --> StoreInDB["Store in file_items Table"]
```

Sources: [app/api/retrieval/process/route.ts:61-153]()

## Storage Architecture

The system uses Supabase for both file storage and database:

```mermaid
flowchart TD
    subgraph "User File Interaction"
        Upload["File Upload Component"]
        Download["File Download Component"]
    end
    
    subgraph "Storage Services"
        SupabaseStorage["Supabase Storage: 'files' Bucket"]
        SupabaseDB["Supabase Database"]
        
        subgraph "Database Tables"
            FilesTable["files Table"]
            FileItemsTable["file_items Table"]
            FileWorkspacesTable["file_workspaces Table"]
        end
    end
    
    Upload --> UploadFunction["uploadFile()"]
    UploadFunction --> SupabaseStorage
    UploadFunction --> FilesTable
    
    Download --> GetFileFunction["getFileFromStorage()"]
    GetFileFunction --> SupabaseStorage
    
    ProcessFunction["processFile()"] --> FileItemsTable
    
    SupabaseStorage -- "filePath reference" --> FilesTable
    FilesTable -- "file_id reference" --> FileItemsTable
    FilesTable -- "file_id reference" --> FileWorkspacesTable
```

Sources: [db/storage/files.ts:4-57](), [db/files.ts:7-39](), [app/api/retrieval/process/route.ts:140-162]()

## File Processing Implementation

The system processes files differently based on their type. The main processing happens in the `/api/retrieval/process/route.ts` API endpoint:

1. **File Retrieval**: Downloads the file from Supabase storage
2. **Content Extraction**: Extracts text based on file type using specialized processors
3. **Text Chunking**: Divides text into manageable chunks
4. **Embedding Generation**: Creates vector embeddings for each chunk
5. **Database Storage**: Stores chunks and embeddings in the `file_items` table

Special handling is implemented for DOCX files, which are processed using the mammoth library to extract text.

Sources: [app/api/retrieval/process/route.ts:16-175](), [db/files.ts:156-218](), [components/chat/chat-hooks/use-select-file-handler.tsx:83-135]()

## Integration with Chat System

When the chat system needs to retrieve context from files, it:

1. Searches the database for similar content based on embedding similarity
2. Retrieves the most relevant chunks
3. Includes these chunks in the context sent to the LLM

This enables the chatbot to provide responses informed by the contents of uploaded files, effectively creating a retrieval-augmented generation (RAG) system.

Sources: [components/chat/chat-hooks/use-select-file-handler.tsx:17-47]()

## Error Handling

The system implements robust error handling throughout the pipeline:

1. **File Validation**: Checks file type and size before processing
2. **Processing Errors**: Catches and reports file processing errors
3. **Embedding Errors**: Handles failures in embedding generation
4. **Storage Errors**: Manages Supabase storage errors
5. **Cleanup**: Removes invalid files from the system on processing failure

Sources: [db/files.ts:135-149](), [db/files.ts:203-212](), [components/chat/chat-hooks/use-select-file-handler.tsx:187-195](), [db/storage/files.ts:36-44]()

## Security Considerations

The system implements several security measures:

1. **File Size Limits**: Enforces configurable size limits (default 10MB)
2. **User Authorization**: Verifies file ownership before processing
3. **Safe File Naming**: Sanitizes filenames to prevent injection attacks
4. **API Key Validation**: Checks required API keys for embedding generation

Sources: [db/storage/files.ts:12-20](), [app/api/retrieval/process/route.ts:46-48](), [db/files.ts:94-103](), [app/api/retrieval/process/route.ts:61-73]()

---

# Page: File Processing

# File Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app/api/retrieval/process/route.ts](app/api/retrieval/process/route.ts)
- [components/chat/chat-hooks/use-select-file-handler.tsx](components/chat/chat-hooks/use-select-file-handler.tsx)
- [db/files.ts](db/files.ts)
- [db/storage/files.ts](db/storage/files.ts)

</details>



This document details the file processing system in Chatbot UI, which enables users to upload, process, and retrieve information from files during chat conversations. This system forms a critical part of the retrieval-augmented generation (RAG) capabilities in the application.

For information about how the processed files are used in content retrieval, see [Content Retrieval](#4.2).

## Overview of File Processing

The file processing system handles multiple stages from file upload to embedding generation:

1. File selection and validation on the frontend
2. File storage in Supabase
3. Text extraction from various file formats
4. Content chunking for efficient processing
5. Embedding generation (OpenAI or local)
6. Database storage of file metadata and embedded chunks

The following diagram illustrates the complete file processing flow:

```mermaid
flowchart TD
    User["User"] -- "Selects File" --> FileInput["File Input"]
    FileInput -- "File Object" --> HandleSelectDeviceFile["handleSelectDeviceFile()"]
    
    HandleSelectDeviceFile -- "Check File Type" --> FileTypeCheck{"File Type?"}
    
    FileTypeCheck -- "DOCX" --> CreateDocXFile["createDocXFile()"]
    FileTypeCheck -- "Image" --> StoreImageState["Store in newMessageImages state"]
    FileTypeCheck -- "Other Supported Types" --> CreateFile["createFile()"]
    
    CreateDocXFile -- "Extract Text" --> UploadDocXFile["Upload file to storage"]
    CreateFile -- "Upload File" --> UploadFile["Upload file to storage"]
    
    UploadDocXFile -- "Process DOCX" --> ProcessDocXEndpoint["/api/retrieval/process/docx"]
    UploadFile -- "Process File" --> ProcessEndpoint["/api/retrieval/process"]
    
    ProcessEndpoint -- "Extract Content by Type" --> ChunkContent["Create Text Chunks"]
    
    ChunkContent --> EmbeddingsProvider{"Embeddings Provider?"}
    EmbeddingsProvider -- "OpenAI" --> OpenAIEmbeddings["OpenAI Embeddings API"]
    EmbeddingsProvider -- "Local" --> LocalEmbeddings["Local Embedding Generation"]
    
    OpenAIEmbeddings -- "Store" --> Database["Supabase Database (file_items)"]
    LocalEmbeddings -- "Store" --> Database
    
    Database -- "Update File Tokens" --> UpdateFileRecord["Update file record with token count"]
```

Sources: [components/chat/chat-hooks/use-select-file-handler.tsx:48-198](), [db/files.ts:61-218](), [app/api/retrieval/process/route.ts:16-174]()

## Supported File Types

The system supports multiple file types, each processed differently depending on their format:

| File Type | MIME Type | Processing Method |
|-----------|-----------|------------------|
| CSV | text/csv | Processed through `processCSV()` function |
| DOCX | application/vnd.openxmlformats-officedocument.wordprocessingml.document | Text extracted with mammoth library |
| JSON | application/json | Processed through `processJSON()` function |
| Markdown | text/markdown | Processed through `processMarkdown()` function |
| PDF | application/pdf | Processed through `processPdf()` function |
| TXT | text/plain | Processed through `processTxt()` function |
| Images | image/* | Stored as base64 for display (if model supports images) |

The system defines these accepted file types in a constant:

```typescript
export const ACCEPTED_FILE_TYPES = [
  "text/csv",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  "application/json",
  "text/markdown",
  "application/pdf",
  "text/plain"
].join(",")
```

Sources: [components/chat/chat-hooks/use-select-file-handler.tsx:8-15](), [app/api/retrieval/process/route.ts:78-98]()

## File Selection and Upload Process

### Frontend File Selection

The file selection process begins in the frontend with the `useSelectFileHandler` hook:

```mermaid
flowchart TD
    FileInput["File Input"] --> HandleSelectDeviceFile["handleSelectDeviceFile()"]
    HandleSelectDeviceFile --> CheckFileExists{"File exists?"}
    CheckFileExists -- "No" --> EndProcess["End Process"]
    CheckFileExists -- "Yes" --> DetermineFileType["Determine File Type"]
    
    DetermineFileType --> IsImage{"Is Image?"}
    
    IsImage -- "Yes" --> ReadAsDataURL["Read as Data URL"]
    ReadAsDataURL --> StoreInState["Store in newMessageImages state"]
    
    IsImage -- "No" --> IsAcceptedType{"Is Accepted Type?"}
    
    IsAcceptedType -- "No" --> ThrowError["Throw Error: Unsupported file type"]
    
    IsAcceptedType -- "Yes" --> IsDOCX{"Is DOCX?"}
    
    IsDOCX -- "Yes" --> ExtractText["Extract Text with mammoth"]
    ExtractText --> CreateDocXFile["createDocXFile()"]
    
    IsDOCX -- "No" --> IsPDF{"Is PDF?"}
    
    IsPDF -- "Yes" --> ReadAsArrayBuffer["Read as Array Buffer"]
    IsPDF -- "No" --> ReadAsText["Read as Text"]
    
    ReadAsArrayBuffer --> OnLoadEnd["onloadend callback"]
    ReadAsText --> OnLoadEnd
    
    OnLoadEnd --> CreateFile["createFile()"]
```

Sources: [components/chat/chat-hooks/use-select-file-handler.tsx:48-198]()

### File Upload to Storage

Once a file is selected, it's uploaded to Supabase storage:

```mermaid
flowchart TD
    UploadFile["uploadFile()"] --> CheckSizeLimit{"Check Size Limit"}
    
    CheckSizeLimit -- "Too Large" --> ThrowError["Throw Error: File size exceeds limit"]
    
    CheckSizeLimit -- "Size OK" --> CreateFilePath["Create File Path"]
    CreateFilePath -- "user_id/base64(file_id)" --> UploadToSupabase["Upload to Supabase Storage"]
    
    UploadToSupabase -- "Error" --> ThrowStorageError["Throw Error: Error uploading file"]
    UploadToSupabase -- "Success" --> ReturnFilePath["Return File Path"]
```

Sources: [db/storage/files.ts:4-35]()

## File Processing and Embedding Generation

After the file is uploaded, it's processed via the `api/retrieval/process` endpoint:

```mermaid
flowchart TD
    ProcessRoute["POST /api/retrieval/process"] --> GetFormData["Get FormData (file_id, embeddingsProvider)"]
    GetFormData --> FetchFileMetadata["Fetch File Metadata from DB"]
    
    FetchFileMetadata --> CheckPermissions{"Check User Permissions"}
    CheckPermissions -- "Unauthorized" --> ReturnError["Return Error: Unauthorized"]
    
    CheckPermissions -- "Authorized" --> DownloadFile["Download File from Storage"]
    DownloadFile --> ConvertToBuffer["Convert to Buffer and Blob"]
    
    ConvertToBuffer --> DetermineFileType{"Determine File Type"}
    
    DetermineFileType -- "CSV" --> ProcessCSV["processCSV()"]
    DetermineFileType -- "JSON" --> ProcessJSON["processJSON()"]
    DetermineFileType -- "Markdown" --> ProcessMarkdown["processMarkdown()"]
    DetermineFileType -- "PDF" --> ProcessPDF["processPdf()"]
    DetermineFileType -- "TXT" --> ProcessTXT["processTxt()"]
    DetermineFileType -- "Unsupported" --> ReturnUnsupportedError["Return Error: Unsupported file type"]
    
    ProcessCSV --> GenerateEmbeddings{"Generate Embeddings"}
    ProcessJSON --> GenerateEmbeddings
    ProcessMarkdown --> GenerateEmbeddings
    ProcessPDF --> GenerateEmbeddings
    ProcessTXT --> GenerateEmbeddings
    
    GenerateEmbeddings -- "OpenAI" --> CallOpenAIAPI["Call OpenAI Embeddings API"]
    GenerateEmbeddings -- "Local" --> GenerateLocalEmbeddings["Generate Local Embeddings"]
    
    CallOpenAIAPI --> CreateFileItems["Create file_items Records"]
    GenerateLocalEmbeddings --> CreateFileItems
    
    CreateFileItems --> UpdateFileTokens["Update File Token Count"]
    UpdateFileTokens --> ReturnSuccess["Return Success"]
```

Sources: [app/api/retrieval/process/route.ts:16-174]()

## Database Schema for File Storage

The file processing system uses the following database tables:

```mermaid
erDiagram
    "files" {
        string id PK
        string user_id FK
        string name
        string description
        string file_path
        int size
        int tokens
        string type
        timestamp created_at
    }
    
    "file_items" {
        string id PK
        string file_id FK
        string user_id FK
        string content
        int tokens
        array openai_embedding
        array local_embedding
        timestamp created_at
    }
    
    "file_workspaces" {
        string id PK
        string file_id FK
        string workspace_id FK
        string user_id FK
        timestamp created_at
    }
    
    "files" ||--o{ "file_items" : "has chunks"
    "files" ||--o{ "file_workspaces" : "belongs to"
```

Sources: [db/files.ts:7-59](), [app/api/retrieval/process/route.ts:140-155]()

## File Chunking and Embedding

Each file is processed into chunks that are suitable for embedding generation:

1. Files are broken down into manageable text chunks
2. Each chunk is embedded either via OpenAI's embedding API or locally
3. Chunks and their embeddings are stored in the `file_items` table
4. Token counts are tracked for both individual chunks and the entire file

The chunking process varies by file type but generally aims to create semantic units that preserve context.

Sources: [app/api/retrieval/process/route.ts:76-98](), [app/api/retrieval/process/route.ts:117-138]()

## Special Handling for DOCX Files

DOCX files receive special treatment due to their binary format:

```mermaid
flowchart TD
    CreateDocXFile["createDocXFile()"] --> ExtractText["Extract Text with mammoth"]
    ExtractText --> CreateFileRecord["Create File Record in DB"]
    CreateFileRecord --> CreateFileWorkspace["Create File-Workspace Association"]
    CreateFileWorkspace --> UploadFile["Upload File to Storage"]
    UploadFile --> UpdateFilePath["Update File Path in DB"]
    UpdateFilePath --> ProcessEndpoint["Call /api/retrieval/process/docx"]
    ProcessEndpoint --> ReturnFile["Return File Record"]
```

The mammoth library is used to extract plain text from DOCX files, which is then processed similarly to other text-based formats.

Sources: [db/files.ts:157-218](), [components/chat/chat-hooks/use-select-file-handler.tsx:83-129]()

## Error Handling

The system implements comprehensive error handling at various stages:

1. **Frontend Validation**:
   - File type validation
   - Loading state for files being processed
   - Toast notifications for errors

2. **Backend Validation**:
   - Size limit enforcement
   - Authorization checks
   - File existence verification

3. **Process Recovery**:
   - If processing fails, the file record is deleted
   - Detailed error messages are returned to the frontend

Sources: [components/chat/chat-hooks/use-select-file-handler.tsx:187-196](), [db/files.ts:203-213](), [app/api/retrieval/process/route.ts:167-174]()

## Limitations and Constraints

The file processing system has several limitations:

1. **File Size Limit**: Controlled by the `NEXT_PUBLIC_USER_FILE_SIZE_LIMIT` environment variable (default: 10MB)
2. **Supported File Types**: Limited to CSV, DOCX, JSON, Markdown, PDF, and TXT
3. **Embedding Providers**: Currently supports only OpenAI and local embeddings
4. **Storage**: Files are stored in Supabase storage with fixed retention policies

Sources: [db/storage/files.ts:12-19](), [components/chat/chat-hooks/use-select-file-handler.tsx:8-15]()

## Integration with Chat System

After files are processed, they can be used for retrieval during chat conversations:

1. Processed files appear in the file selection interface
2. Selected files provide context to LLM prompts
3. Relevant chunks are retrieved based on query similarity to embeddings
4. Retrieved content is included in the context window sent to the LLM

For more details on how the processed files are used during chat, see [Content Retrieval](#4.2).

Sources: [components/chat/chat-hooks/use-select-file-handler.tsx:73-81]()

---

# Page: Content Retrieval

# Content Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/retrieval/process/route.ts](app/api/retrieval/process/route.ts)
- [components/chat/chat-hooks/use-chat-handler.tsx](components/chat/chat-hooks/use-chat-handler.tsx)
- [components/chat/chat-hooks/use-select-file-handler.tsx](components/chat/chat-hooks/use-select-file-handler.tsx)
- [components/chat/quick-setting-option.tsx](components/chat/quick-setting-option.tsx)
- [components/chat/quick-settings.tsx](components/chat/quick-settings.tsx)
- [components/models/model-icon.tsx](components/models/model-icon.tsx)
- [components/sidebar/items/assistants/assistant-item.tsx](components/sidebar/items/assistants/assistant-item.tsx)
- [components/sidebar/items/chat/chat-item.tsx](components/sidebar/items/chat/chat-item.tsx)
- [db/files.ts](db/files.ts)

</details>



Content Retrieval is a key component of the Chatbot UI system that enables the chatbot to access and reference information from uploaded files during conversations. This document explains how the system processes, stores, and retrieves relevant information from files to enhance chat interactions with contextual knowledge.

For information about how files are initially uploaded and processed, see [File Processing](#4.1).

## Overview

The Content Retrieval system allows users to upload various file types (PDF, TXT, CSV, JSON, Markdown, DOCX), which are processed to extract text, chunked into manageable pieces, and embedded into vector representations. During chat conversations, these embeddings are used to retrieve relevant information that supplements the LLM's knowledge.

```mermaid
flowchart TD
    Upload["File Upload"] --> Process["Process File"]
    Process --> Extract["Extract Text"]
    Extract --> Chunk["Create Text Chunks"]
    Chunk --> Embed["Generate Embeddings"]
    Embed --> Store["Store in Database"]
    
    UserInput["User Message"] --> Query["Query Database"]
    Query --> Retrieve["Retrieve Relevant Content"]
    Retrieve --> AddToContext["Add to LLM Context"]
    AddToContext --> GenerateResponse["Generate Response"]
```

Sources:
- [db/files.ts]()
- [app/api/retrieval/process/route.ts]()
- [components/chat/chat-hooks/use-chat-handler.tsx]()

## File Processing Pipeline

When a file is uploaded for retrieval purposes, it goes through the following processing pipeline:

```mermaid
flowchart TD
    FileUpload["File Upload"] --> ValidateType{"Check File Type"}
    ValidateType -- "DOCX" --> ExtractDocx["Extract DOCX Text using mammoth"]
    ValidateType -- "Other Types" --> CreateRecord["Create File Record"]
    
    ExtractDocx --> UploadStorage["Upload to Storage"]
    CreateRecord --> UploadStorage
    
    UploadStorage --> TriggerProcess["Call /api/retrieval/process"]
    
    TriggerProcess --> ExtractContent["Extract Content by File Type"]
    ExtractContent --> CreateChunks["Create Text Chunks"]
    
    CreateChunks --> EmbedProvider{"Embeddings Provider?"}
    EmbedProvider -- "OpenAI" --> OpenAIEmbed["OpenAI Embeddings"]
    EmbedProvider -- "Local" --> LocalEmbed["Local Embeddings"]
    
    OpenAIEmbed --> StoreItems["Store in file_items Table"]
    LocalEmbed --> StoreItems
    
    StoreItems --> UpdateTokens["Update File Token Count"]
```

Sources:
- [components/chat/chat-hooks/use-select-file-handler.tsx:48-198]()
- [db/files.ts:61-154]()
- [app/api/retrieval/process/route.ts:16-167]()

### Supported File Types

The system supports the following file types for content retrieval:

| File Type | Extension | Processing Method | Handler |
|-----------|-----------|------------------|---------|
| PDF | .pdf | Extract text from PDF | processPdf() |
| Text | .txt | Direct text extraction | processTxt() |
| Markdown | .md | Parse markdown to text | processMarkdown() |
| CSV | .csv | Convert to text representation | processCSV() |
| JSON | .json | Parse and convert to text | processJSON() |
| DOCX | .docx | Extract text using mammoth | mammoth.extractRawText() |

The accepted file types are defined in the `ACCEPTED_FILE_TYPES` constant:

```
text/csv
application/vnd.openxmlformats-officedocument.wordprocessingml.document
application/json
text/markdown
application/pdf
text/plain
```

Sources:
- [components/chat/chat-hooks/use-select-file-handler.tsx:8-15]()
- [app/api/retrieval/process/route.ts:78-98]()

### Embedding Generation

The system supports two embedding providers:

1. **OpenAI**: Uses OpenAI's `text-embedding-3-small` model
2. **Local**: Generates embeddings using a local embedding library

The embedding provider is configurable at the chat, preset, assistant, or workspace level:

```mermaid
flowchart TD
    Provider{"Embeddings Provider Setting"}
    Provider -- "OpenAI" --> ValidateAPI["Validate OpenAI API Key"]
    Provider -- "Local" --> UseLocal["Use Local Embedding Library"]
    
    ValidateAPI -- "Valid" --> CallOpenAI["Call OpenAI Embeddings API"]
    ValidateAPI -- "Invalid" --> ErrorState["Error: API Key Required"]
    
    CallOpenAI --> StoreVectors["Store Embedding Vectors"]
    UseLocal --> StoreVectors
    
    StoreVectors --> Database["file_items Table"]
```

Sources:
- [app/api/retrieval/process/route.ts:100-138]()
- [app/api/retrieval/process/route.ts:61-74]()

## Retrieval During Chat Interactions

### The Retrieval Process

When a user sends a message and content retrieval is enabled, the system performs the following steps:

```mermaid
sequenceDiagram
    participant User as "User"
    participant ChatHandler as "useChatHandler"
    participant RetrievalModule as "handleRetrieval()"
    participant Database as "Database"
    participant LLM as "Language Model"
    
    User->>ChatHandler: Send message
    ChatHandler->>ChatHandler: Check if retrieval enabled
    
    alt Retrieval Enabled & Files Attached
        ChatHandler->>ChatHandler: Set toolInUse = "retrieval"
        ChatHandler->>RetrievalModule: handleRetrieval(userInput, files)
        RetrievalModule->>Database: Query relevant file items
        Database->>RetrievalModule: Return matching file items
        RetrievalModule->>ChatHandler: Return retrieved items
        ChatHandler->>ChatHandler: Add items to chat context
    end
    
    ChatHandler->>ChatHandler: Build final message payload
    ChatHandler->>LLM: Send enhanced context to LLM
    LLM->>ChatHandler: Generate response
    ChatHandler->>User: Display response
```

Sources:
- [components/chat/chat-hooks/use-chat-handler.tsx:191-248]()

### Integration in Chat Flow

The `handleRetrieval` function is a key component that is called when the user has files attached and retrieval is enabled:

```mermaid
flowchart TD
    SendMessage["handleSendMessage()"] --> ValidateSettings["Validate Chat Settings"]
    ValidateSettings --> CheckRetrieval{"Files & useRetrieval?"}
    
    CheckRetrieval -- "Yes" --> SetTool["setToolInUse('retrieval')"]
    SetTool --> HandleRetrieval["handleRetrieval()"]
    HandleRetrieval --> AddToPayload["Add retrieved items to payload"]
    
    CheckRetrieval -- "No" --> SkipRetrieval["Skip Retrieval"]
    
    AddToPayload --> CreateTempMessages["Create Temporary Messages"]
    SkipRetrieval --> CreateTempMessages
    
    CreateTempMessages --> HandleModel["Handle Chat with Model"]
    HandleModel --> ProcessResponse["Process Response"]
```

Sources:
- [components/chat/chat-hooks/use-chat-handler.tsx:235-248]()
- [components/chat/chat-hooks/use-chat-handler.tsx:261-381]()

## Technical Implementation

### File Items Storage

When a file is processed, it is chunked and stored in the `file_items` table with the following structure:

| Field | Description |
|-------|-------------|
| file_id | Reference to the parent file |
| user_id | Owner of the file |
| content | Text chunk content |
| tokens | Token count for the chunk |
| openai_embedding | OpenAI embedding vector (if used) |
| local_embedding | Local embedding vector (if used) |

```mermaid
erDiagram
    "files" ||--o{ "file_items" : "contains"
    "files" {
        string id PK
        string user_id
        string name
        string type
        string file_path
        int tokens
    }
    "file_items" {
        string id PK
        string file_id FK
        string user_id
        string content
        int tokens
        vector openai_embedding
        vector local_embedding
    }
```

Sources:
- [app/api/retrieval/process/route.ts:140-153]()

### API Processing Endpoint

The `/api/retrieval/process` endpoint is responsible for processing files and generating embeddings:

```mermaid
flowchart TD
    API["/api/retrieval/process"] --> ValidateRequest["Validate Request"]
    ValidateRequest --> GetProfile["Get User Profile"]
    GetProfile --> FetchFile["Download File from Storage"]
    
    FetchFile --> DetermineType{"File Extension?"}
    DetermineType -- ".csv" --> ProcessCSV["processCSV()"]
    DetermineType -- ".json" --> ProcessJSON["processJSON()"]
    DetermineType -- ".md" --> ProcessMD["processMarkdown()"]
    DetermineType -- ".pdf" --> ProcessPDF["processPdf()"]
    DetermineType -- ".txt" --> ProcessTXT["processTxt()"]
    
    ProcessCSV --> GenerateChunks["Generate Text Chunks"]
    ProcessJSON --> GenerateChunks
    ProcessMD --> GenerateChunks
    ProcessPDF --> GenerateChunks
    ProcessTXT --> GenerateChunks
    
    GenerateChunks --> CheckProvider{"embeddingsProvider?"}
    CheckProvider -- "openai" --> OpenAIAPI["OpenAI Embeddings API"]
    CheckProvider -- "local" --> LocalLib["Local Embedding Library"]
    
    OpenAIAPI --> CreateFileItems["Create file_items Records"]
    LocalLib --> CreateFileItems
    CreateFileItems --> UpdateTokenCount["Update File Token Count"]
```

Sources:
- [app/api/retrieval/process/route.ts:16-175]()

## Assistant and Preset Integration

Content retrieval is integrated with Assistants and Presets, allowing pre-configured retrieval settings.

### Assistants with Files

Assistants can have pre-attached files and collections for retrieval:

```mermaid
flowchart TD
    Assistant["Assistant"] --> AssistantFiles["Assistant Files"]
    Assistant --> AssistantCollections["Assistant Collections"]
    AssistantCollections --> CollectionFiles["Collection Files"]
    
    SelectAssistant["Select Assistant"] --> LoadFiles["Load Associated Files"]
    LoadFiles --> EnableRetrieval["Enable Retrieval"]
    EnableRetrieval --> ChatWithContext["Chat with Context"]
```

Sources:
- [components/chat/quick-settings.tsx:62-95]()
- [components/sidebar/items/assistants/assistant-item.tsx:211-269]()

### Embedding Provider Configuration

The embedding provider can be configured at multiple levels:

```mermaid
flowchart TD
    Settings["Chat Settings"] --> EmbeddingsProvider["embeddingsProvider"]
    
    Workspace["Workspace"] --> WorkspaceProvider["Default Provider"]
    Preset["Preset"] --> PresetProvider["Preset Provider"]
    Assistant["Assistant"] --> AssistantProvider["Assistant Provider"]
    
    PresetProvider -- "Selected" --> OverrideWorkspace["Override Workspace Setting"]
    AssistantProvider -- "Selected" --> OverrideWorkspace
    
    WorkspaceProvider -- "No Override" --> EmbeddingsProvider
    OverrideWorkspace --> EmbeddingsProvider
    
    EmbeddingsProvider --> UseForRetrieval["Use in Retrieval Process"]
```

Sources:
- [components/chat/quick-settings.tsx:107-132]()

## User Interface Elements

The system provides several UI components for managing content retrieval:

1. **File Upload Button**: Allows users to select and upload files
2. **File Display**: Shows attached files in the chat interface
3. **Retrieval Toggle**: Enables or disables content retrieval
4. **Source Count Setting**: Controls how many sources to retrieve

## Troubleshooting

Common issues with content retrieval:

| Issue | Possible Causes | Solution |
|-------|-----------------|----------|
| File processing fails | Unsupported file type, API key issues | Check file format, verify API keys |
| No content retrieved | Retrieval disabled, poor embeddings | Enable retrieval, check embeddings provider |
| Irrelevant content | Query mismatch, poor chunking | Refine query, improve file quality |
| Slow retrieval | Large files, many embeddings | Optimize file size, limit retrieval sources |

Sources:
- [db/files.ts:140-148]()
- [components/chat/chat-hooks/use-select-file-handler.tsx:187-196]()

## Conclusion

The Content Retrieval system is a powerful feature that enhances the capabilities of the chatbot by allowing it to access and reference information from uploaded files. By processing files into searchable chunks with vector embeddings, the system can retrieve relevant information during conversations, providing more informed and contextually appropriate responses.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/sidebar/items/presets/create-preset.tsx](components/sidebar/items/presets/create-preset.tsx)
- [components/sidebar/sidebar-switcher.tsx](components/sidebar/sidebar-switcher.tsx)
- [components/ui/textarea-autosize.tsx](components/ui/textarea-autosize.tsx)
- [components/utility/profile-settings.tsx](components/utility/profile-settings.tsx)
- [components/workspace/workspace-settings.tsx](components/workspace/workspace-settings.tsx)
- [lib/export-old-data.ts](lib/export-old-data.ts)
- [lib/server/server-chat-helpers.ts](lib/server/server-chat-helpers.ts)
- [supabase/types.ts](supabase/types.ts)

</details>



## Purpose and Scope

This document provides a technical overview of the Chatbot UI's user interface components and structure. It covers the main user interface elements, their organization, and key interactions between them. For information on chat functionality, see [Chat System](#3), and for details on file handling, see [File and Retrieval System](#4).

## UI Architecture Overview

The Chatbot UI implements a modern React component-based architecture with a focus on modularity and reusability. The UI is structured around a workspace concept that organizes user interactions.

```mermaid
graph TD
    subgraph "UI Architecture"
        WorkspaceLayout["Workspace Layout"] --> SidebarNavigation["Sidebar Navigation"]
        WorkspaceLayout --> ContentArea["Content Area"]
        WorkspaceLayout --> SettingsPanels["Settings Panels"]
        
        SidebarNavigation --> SidebarSwitcher["SidebarSwitcher"]
        SidebarNavigation --> SidebarItems["Sidebar Items"]
        
        ContentArea --> ChatInterface["Chat Interface"]
        ContentArea --> FileDisplay["File Display"]
        ContentArea --> AssistantInterface["Assistant Interface"]
        ContentArea --> ToolInterface["Tool Interface"]
        
        SettingsPanels --> ProfileSettings["Profile Settings"]
        SettingsPanels --> WorkspaceSettings["Workspace Settings"]
    end
```

Sources: [components/sidebar/sidebar-switcher.tsx](), [components/utility/profile-settings.tsx](), [components/workspace/workspace-settings.tsx]()

## Sidebar Navigation System

The sidebar allows users to navigate between different content types through a vertical tab system. The `SidebarSwitcher` component provides the core navigation functionality.

```mermaid
graph TD
    subgraph "Sidebar Navigation"
        SidebarSwitcher["SidebarSwitcher Component"] --> TabsList["TabsList"]
        
        TabsList --> ChatTab["SidebarSwitchItem\n(contentType: chats)"]
        TabsList --> PresetsTab["SidebarSwitchItem\n(contentType: presets)"]
        TabsList --> PromptsTab["SidebarSwitchItem\n(contentType: prompts)"]
        TabsList --> ModelsTab["SidebarSwitchItem\n(contentType: models)"]
        TabsList --> FilesTab["SidebarSwitchItem\n(contentType: files)"]
        TabsList --> CollectionsTab["SidebarSwitchItem\n(contentType: collections)"]
        TabsList --> AssistantsTab["SidebarSwitchItem\n(contentType: assistants)"]
        TabsList --> ToolsTab["SidebarSwitchItem\n(contentType: tools)"]
        
        SidebarSwitcher --> BottomSection["Bottom Section"]
        BottomSection --> ProfileSettingsTrigger["ProfileSettings Trigger"]
    end
```

Sources: [components/sidebar/sidebar-switcher.tsx:18-93]()

Each tab represents a different content type and is rendered with a distinctive icon. The constant `SIDEBAR_ICON_SIZE` (value: 28) is used to maintain consistent icon sizes across the sidebar. When a tab is selected, it triggers the `onContentTypeChange` callback to update the displayed content.

## Settings Panels

The UI includes two primary settings panels accessible from the main interface:

1. Profile Settings
2. Workspace Settings

### Profile Settings

The `ProfileSettings` component provides a comprehensive interface for managing user profile information and API keys:

```mermaid
graph TD
    subgraph "ProfileSettings"
        ProfileSettings["ProfileSettings Component"] --> Sheet["Sheet Component"]
        
        Sheet --> SheetTrigger["SheetTrigger\n(User Image/Icon)"]
        Sheet --> SheetContent["SheetContent"]
        
        SheetContent --> Tabs["Tabs Component"]
        Tabs --> ProfileTab["Profile Tab"]
        Tabs --> APIKeysTab["API Keys Tab"]
        
        ProfileTab --> Username["Username Input"]
        ProfileTab --> ProfileImage["ImagePicker"]
        ProfileTab --> DisplayName["Display Name Input"]
        ProfileTab --> ProfileContext["TextareaAutosize"]
        
        APIKeysTab --> OpenAISettings["OpenAI/Azure Settings"]
        APIKeysTab --> AnthropicKey["Anthropic API Key"]
        APIKeysTab --> GoogleKey["Google Gemini API Key"]
        APIKeysTab --> MistralKey["Mistral API Key"]
        APIKeysTab --> GroqKey["Groq API Key"]
        APIKeysTab --> PerplexityKey["Perplexity API Key"]
        APIKeysTab --> OpenRouterKey["OpenRouter API Key"]
        
        SheetContent --> FooterActions["Footer Actions"]
        FooterActions --> ThemeSwitcher["ThemeSwitcher"]
        FooterActions --> ExportButton["Export Button"]
        FooterActions --> SaveButton["Save Button"]
    end
```

Sources: [components/utility/profile-settings.tsx:46-763]()

The ProfileSettings component features:

- Tab-based organization for categorizing settings
- Username field with availability checking
- Profile image selection with preview
- API key management for multiple LLM providers
- Environment-aware display (hides fields if keys are set via environment variables)
- Theme switching functionality
- Data export capabilities

The panel is implemented as a Sheet (slide-in panel) that can be toggled by clicking the user's profile image or icon.

### Workspace Settings

The `WorkspaceSettings` component allows users to configure workspace-specific settings:

```mermaid
graph TD
    subgraph "WorkspaceSettings"
        WorkspaceSettings["WorkspaceSettings Component"] --> Sheet["Sheet Component"]
        
        Sheet --> SheetTrigger["SheetTrigger\n(Settings Icon)"]
        Sheet --> SheetContent["SheetContent"]
        
        SheetContent --> Tabs["Tabs Component"]
        Tabs --> MainTab["Main Tab"]
        Tabs --> DefaultsTab["Defaults Tab"]
        
        MainTab --> WorkspaceName["Workspace Name Input"]
        MainTab --> WorkspaceImage["ImagePicker"]
        MainTab --> WorkspaceInstructions["TextareaAutosize"]
        
        DefaultsTab --> ChatSettingsForm["ChatSettingsForm"]
        
        ChatSettingsForm --> ModelSelect["Model Selection"]
        ChatSettingsForm --> PromptInput["Prompt Input"]
        ChatSettingsForm --> TemperatureSlider["Temperature Control"]
        ChatSettingsForm --> ContextLengthInput["Context Length"]
        ChatSettingsForm --> ProfileContextToggle["Include Profile Context"]
        ChatSettingsForm --> WorkspaceInstructionsToggle["Include Workspace Instructions"]
        ChatSettingsForm --> EmbeddingsProviderSelect["Embeddings Provider"]
        
        SheetContent --> FooterActions["Footer Actions"]
        FooterActions --> DeleteWorkspace["DeleteWorkspace Button"]
        FooterActions --> SaveButton["Save Button"]
    end
```

Sources: [components/workspace/workspace-settings.tsx:31-300]()

The WorkspaceSettings component provides:

- Tab-based organization for workspace settings
- Workspace name and image management
- Instructions field for providing context to the AI
- Default chat settings for the workspace
- DeleteWorkspace functionality for non-home workspaces

Like the ProfileSettings, the WorkspaceSettings is implemented as a Sheet that can be toggled by clicking a settings icon.

## Reusable UI Components

The Chatbot UI utilizes several reusable components to maintain consistency across the interface:

### TextareaAutosize

The `TextareaAutosize` component extends the standard textarea with automatic height adjustment:

```mermaid
graph TD
    subgraph "TextareaAutosize"
        Component["TextareaAutosize Component"] --> ReactComponent["ReactTextareaAutosize"]
        
        Component --> Props["Component Props"]
        Props --> Value["value: string"]
        Props --> OnValueChange["onValueChange: function"]
        Props --> MinRows["minRows: number"]
        Props --> MaxRows["maxRows: number"]
        Props --> MaxLength["maxLength: number"]
        Props --> EventHandlers["Event Handlers"]
    end
```

Sources: [components/ui/textarea-autosize.tsx:1-56]()

### Form Limit Displays

The `LimitDisplay` component shows character usage and limits for text inputs, helping users stay within defined constraints.

### Image Picker

The `ImagePicker` component facilitates image selection and preview for profile images and workspace images.

## Creation Interfaces

The UI includes specialized interfaces for creating various content types. For example, the `CreatePreset` component:

```mermaid
graph TD
    subgraph "CreatePreset"
        CreatePreset["CreatePreset Component"] --> SidebarCreateItem["SidebarCreateItem"]
        
        CreatePreset --> NameInput["Name Input Field"]
        CreatePreset --> ChatSettingsForm["ChatSettingsForm"]
        
        SidebarCreateItem --> ContentTypeHandler["Content Type Handler"]
        SidebarCreateItem --> FormRenderer["Form Renderer"]
        SidebarCreateItem --> SubmitHandler["Submit Handler"]
    end
```

Sources: [components/sidebar/items/presets/create-preset.tsx:1-82]()

Similar creation interfaces exist for other content types (chats, prompts, models, files, etc.), each with fields specific to the content type.

## Data Management

The UI includes functionality for data management:

### Data Export

The `exportLocalStorageAsJSON` function allows users to export their local storage data as a JSON file:

```mermaid
flowchart TD
    subgraph "exportLocalStorageAsJSON"
        Start["Function Call"] --> CollectData["Collect LocalStorage Data"]
        CollectData --> CreateJSON["Convert to JSON"]
        CreateJSON --> CreateBlob["Create Blob"]
        CreateBlob --> CreateURL["Create Object URL"]
        CreateURL --> TriggerDownload["Trigger Download"]
        TriggerDownload --> Cleanup["Clean Up Resources"]
    end
```

Sources: [lib/export-old-data.ts:1-22]()

This functionality is accessible from the ProfileSettings panel.

## Database Schema and UI Interaction

The UI components interact with a Supabase database that follows this schema:

```mermaid
erDiagram
    users ||--o{ profiles : has
    profiles ||--o{ workspaces : creates
    workspaces ||--o{ chats : contains
    workspaces ||--o{ folders : contains
    chats ||--o{ messages : contains
    folders ||--o{ files : contains
    folders ||--o{ collections : contains
    folders ||--o{ presets : contains
    folders ||--o{ assistants : contains
    folders ||--o{ models : contains
    files ||--o{ file_items : contains
    
    users {
        string id PK
        string email
    }
    
    profiles {
        string id PK
        string user_id FK
        string username
        string display_name
        string image_url
        string profile_context
        string openai_api_key
        string anthropic_api_key
        string google_gemini_api_key
        string mistral_api_key
        string groq_api_key
        string perplexity_api_key
        string openrouter_api_key
    }
    
    workspaces {
        string id PK
        string user_id FK
        string name
        string description
        string instructions
        string image_path
        string default_model
        string default_prompt
        number default_temperature
        number default_context_length
        boolean include_profile_context
        boolean include_workspace_instructions
        string embeddings_provider
        boolean is_home
    }
```

Sources: [supabase/types.ts:1-1087]()

The UI components use this schema to store and retrieve user profile information, workspace settings, and content items. The TypeScript types defined in `supabase/types.ts` ensure type safety when interacting with the database.

## Environment-Aware Configuration

The UI is designed to work with API keys provided either through environment variables or user input. The `server-chat-helpers.ts` file contains functions that handle this logic:

```mermaid
flowchart TD
    subgraph "API Key Management"
        GetServerProfile["getServerProfile()"] --> User["Get User"]
        User --> FetchProfile["Fetch Profile"]
        FetchProfile --> AddAPIKeys["addApiKeysToProfile()"]
        
        AddAPIKeys --> CheckEnvVars["Check Environment Variables"]
        CheckEnvVars --> ReturnProfile["Return Enhanced Profile"]
    end
```

Sources: [lib/server/server-chat-helpers.ts:1-74]()

This approach allows for flexible deployment options:
- Self-hosted instances can configure system-wide API keys
- Individual users can provide their own API keys through the ProfileSettings interface

## Theme Support

The UI includes a `ThemeSwitcher` component that allows users to toggle between light and dark themes. This component is integrated into the ProfileSettings panel, providing easy access to theme customization.

---

# Page: User Management

# User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/[locale]/login/page.tsx](app/[locale]/login/page.tsx)
- [app/[locale]/setup/page.tsx](app/[locale]/setup/page.tsx)
- [app/api/chat/groq/route.ts](app/api/chat/groq/route.ts)
- [components/chat/chat-hooks/use-chat-history.tsx](components/chat/chat-hooks/use-chat-history.tsx)
- [components/setup/api-step.tsx](components/setup/api-step.tsx)
- [components/ui/submit-button.tsx](components/ui/submit-button.tsx)
- [components/utility/profile-settings.tsx](components/utility/profile-settings.tsx)
- [lib/server/server-chat-helpers.ts](lib/server/server-chat-helpers.ts)
- [public/locales/de/translation.json](public/locales/de/translation.json)
- [supabase/types.ts](supabase/types.ts)
- [types/models.ts](types/models.ts)

</details>



This page documents the user management system in Chatbot UI, including user authentication, profile management, and API key configuration. The user management system handles user accounts, authentication, and user-specific settings such as API keys for various LLM providers.

For information about workspace management and collaboration, see [Workspace System](#5.2).

## Overview

The user management system in Chatbot UI consists of several interconnected components:

1. **Authentication** - Handles user signup, login, and password reset
2. **Profile Management** - Manages user profiles, including display names and usernames
3. **API Key Management** - Stores and manages user-specific API keys for various LLM providers

### User Management System Diagram

```mermaid
graph TD
    subgraph "Authentication System"
        AuthFlow["Authentication Flow"]
        SignUp["Sign Up"]
        SignIn["Sign In"]
        PasswordReset["Password Reset"]
        AuthFlow --> SignUp
        AuthFlow --> SignIn
        AuthFlow --> PasswordReset
    end

    subgraph "Profile Management"
        ProfileSettings["Profile Settings"]
        ProfileData["Profile Data"]
        UsernameManagement["Username Management"]
        ProfileSettings --> ProfileData
        ProfileSettings --> UsernameManagement
    end

    subgraph "API Key Management"
        APIKeys["API Keys Storage"]
        ProvidersConfig["LLM Providers Configuration"]
        APIKeyEnv["Environment Key Override"]
        APIKeys --> ProvidersConfig
        APIKeyEnv --> APIKeys
    end

    User((User)) --> AuthFlow
    AuthFlow --> ProfileSettings
    ProfileSettings --> APIKeys
    Database[(Supabase Database)]
    ProfileData --> Database
    APIKeys --> Database
```

Sources: [components/utility/profile-settings.tsx](), [app/[locale]/login/page.tsx](), [app/[locale]/setup/page.tsx]()

## Authentication System

The authentication system uses Supabase Authentication to manage user accounts. It provides three main functions:

1. **Sign Up** - Creates new user accounts
2. **Sign In** - Authenticates existing users
3. **Password Reset** - Allows users to reset forgotten passwords

### Authentication Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant LoginPage as "Login Page"
    participant SupabaseAuth as "Supabase Auth"
    participant Database as "Database"
    participant SetupFlow as "Setup Flow"
    participant Workspace as "Workspace"

    User->>LoginPage: Visit login page
    
    alt Sign Up
        User->>LoginPage: Enter email and password
        User->>LoginPage: Click "Sign Up"
        LoginPage->>SupabaseAuth: signUp(email, password)
        SupabaseAuth->>Database: Create user
        SupabaseAuth-->>LoginPage: Success
        LoginPage->>SetupFlow: Redirect to /setup
    else Sign In
        User->>LoginPage: Enter email and password
        User->>LoginPage: Click "Login"
        LoginPage->>SupabaseAuth: signInWithPassword(email, password)
        SupabaseAuth-->>LoginPage: Session with user
        LoginPage->>Database: Get home workspace
        Database-->>LoginPage: Home workspace ID
        LoginPage->>Workspace: Redirect to workspace
    else Reset Password
        User->>LoginPage: Enter email
        User->>LoginPage: Click "Reset"
        LoginPage->>SupabaseAuth: resetPasswordForEmail(email)
        SupabaseAuth-->>User: Send reset email
    end
```

Sources: [app/[locale]/login/page.tsx:50-162]()

### Email Whitelist

The system supports optional email domain and address whitelisting for sign-ups, which can be configured through environment variables:

- `EMAIL_DOMAIN_WHITELIST` - Comma-separated list of allowed email domains
- `EMAIL_WHITELIST` - Comma-separated list of allowed email addresses

Sources: [app/[locale]/login/page.tsx:93-119]()

## Profile Management

Each user has a profile that stores their personal information and settings. The profile includes:

- Basic information (username, display name)
- Profile image
- Profile context (instructions for LLMs about the user)
- API keys for various LLM providers

### User Profile Data Structure

The user profile is stored in the `profiles` table in Supabase with the following key fields:

| Field | Description |
|-------|-------------|
| `id` | Unique identifier for the profile |
| `user_id` | Foreign key to the Supabase Auth user |
| `username` | Unique username (3-20 characters, alphanumeric and underscores) |
| `display_name` | Name displayed in chat interfaces |
| `image_url` | URL to the user's profile image |
| `image_path` | Storage path for the profile image |
| `profile_context` | User context provided to LLMs |
| `has_onboarded` | Whether the user has completed the setup process |
| `*_api_key` | Various API keys for different LLM providers |

Sources: [supabase/types.ts:1104-1197]()

### Profile-Database Relationship

```mermaid
erDiagram
    Users ||--|| Profiles : has
    Profiles ||--o{ Workspaces : creates
    Workspaces ||--o{ Chats : contains
    Profiles {
        string id
        string user_id
        string username
        string display_name
        string image_url
        string profile_context
        boolean has_onboarded
        string openai_api_key
        string anthropic_api_key
        string google_gemini_api_key
        string mistral_api_key
        string groq_api_key
        string perplexity_api_key
        string openrouter_api_key
    }
    Users {
        string id
        string email
    }
    Workspaces {
        string id
        string user_id
        string name
        boolean is_home
    }
```

Sources: [supabase/types.ts:1104-1197](), [supabase/types.ts:2201-2274]()

## Username Management

The system ensures that usernames are unique and follow specific format rules:

- Username length must be between 3-20 characters
- Only letters, numbers, and underscores are allowed
- Each username must be unique across all users

The system includes a debounced username availability checker that validates the username as the user types:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Profile Settings UI"
    participant Server as "Server API"
    participant Database as "Supabase Database"

    User->>UI: Type username
    UI->>UI: Debounce input (500ms)
    UI->>UI: Check format validity
    alt Format Invalid
        UI-->>User: Show "UNAVAILABLE"
    else Format Valid
        UI->>Server: POST /api/username/available
        Server->>Database: Check if username exists
        Database-->>Server: Result
        Server-->>UI: Response (isAvailable)
        alt Username Available
            UI-->>User: Show "AVAILABLE"
        else Username Unavailable
            UI-->>User: Show "UNAVAILABLE"
        end
    end
```

Sources: [components/utility/profile-settings.tsx:230-286]()

## API Key Management

The system supports multiple LLM providers, each requiring API keys for access. Users can provide their own API keys or the system administrator can set them through environment variables.

### Supported LLM Providers

The system supports the following LLM providers:

1. OpenAI (standard and Azure)
2. Anthropic
3. Google Gemini
4. Mistral
5. Groq
6. Perplexity
7. OpenRouter

### API Key Storage and Management

API keys are stored in the user's profile in Supabase. When requesting LLMs, the system retrieves the appropriate API key from the user's profile.

```mermaid
graph TD
    subgraph "API Key Sources"
        EnvKeys["Environment Variables"]
        UserKeys["User-Provided Keys"]
    end

    subgraph "Profile"
        ProfileStore["Profile in Database"]
        APIKeyFields["API Key Fields"]
        ProfileStore --> APIKeyFields
    end

    subgraph "API Request Flow"
        ChatRequest["Chat Request"]
        GetProfile["Get User Profile"]
        CheckKey["Check API Key"]
        MakeRequest["Make API Request"]
    end

    EnvKeys --> ProfileStore
    UserKeys --> ProfileStore
    
    ChatRequest --> GetProfile
    GetProfile --> CheckKey
    CheckKey --> MakeRequest
```

Sources: [components/utility/profile-settings.tsx:76-161](), [lib/server/server-chat-helpers.ts:1-74](), [app/api/chat/groq/route.ts:1-56]()

### Environment vs. User Keys

The system checks for environment variables first and uses those if available. If not, it uses the keys stored in the user's profile:

```mermaid
flowchart TD
    start["Request to LLM Provider"]
    checkEnv{"Environment API Key\nAvailable?"}
    useEnv["Use Environment Key"]
    checkUser{"User Profile Key\nAvailable?"}
    useUser["Use User Profile Key"]
    error["Return API Key Error"]
    makeRequest["Make API Request"]

    start --> checkEnv
    checkEnv -- Yes --> useEnv --> makeRequest
    checkEnv -- No --> checkUser
    checkUser -- Yes --> useUser --> makeRequest
    checkUser -- No --> error
```

Sources: [lib/server/server-chat-helpers.ts:40-67]()

## User Setup Flow

New users go through a setup process that configures their profile and API keys.

### Setup Process Flow

```mermaid
sequenceDiagram
    participant User
    participant SetupPage as "Setup Page"
    participant Database as "Supabase"
    
    User->>SetupPage: Register and reach setup
    
    SetupPage->>User: 1. Profile Setup
    User->>SetupPage: Enter username, display name
    SetupPage->>Database: Check username availability
    Database-->>SetupPage: Available/Not available
    
    SetupPage->>User: 2. API Keys Setup
    User->>SetupPage: Enter API keys (optional)
    
    SetupPage->>User: 3. Finish Step
    User->>SetupPage: Confirm setup
    
    SetupPage->>Database: Save profile and settings
    SetupPage->>Database: Create home workspace
    
    SetupPage->>User: Redirect to workspace
```

Sources: [app/[locale]/setup/page.tsx:1-256]()

### API Setup Interface

During setup, users can configure API keys for all supported LLM providers. The interface allows users to:

1. Enter API keys for each provider
2. Switch between standard OpenAI and Azure OpenAI
3. Configure additional parameters for Azure OpenAI

Sources: [components/setup/api-step.tsx:1-244]()

## Profile Settings Interface

After setup, users can access and update their profile settings through the `ProfileSettings` component, which provides:

1. Profile tab:
   - Username update (with availability checking)
   - Profile image upload
   - Display name configuration
   - Profile context instructions

2. API Keys tab:
   - OpenAI/Azure configuration toggle
   - API keys for all supported providers
   - Azure OpenAI specific configuration options

The system handles authentication, validation, and storage of all profile settings.

Sources: [components/utility/profile-settings.tsx:1-764]()

## Logout Process

Users can log out through the profile settings panel. When a user logs out:

1. The session is cleared from Supabase auth
2. The user is redirected to the login page
3. All state is reset

Sources: [components/utility/profile-settings.tsx:121-126]()

---

# Page: Workspace System

# Workspace System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/[locale]/[workspaceid]/chat/[chatid]/page.tsx](app/[locale]/[workspaceid]/chat/[chatid]/page.tsx)
- [app/[locale]/[workspaceid]/layout.tsx](app/[locale]/[workspaceid]/layout.tsx)
- [app/[locale]/[workspaceid]/page.tsx](app/[locale]/[workspaceid]/page.tsx)
- [app/[locale]/page.tsx](app/[locale]/page.tsx)
- [components/ui/textarea-autosize.tsx](components/ui/textarea-autosize.tsx)
- [components/utility/workspace-switcher.tsx](components/utility/workspace-switcher.tsx)
- [components/workspace/workspace-settings.tsx](components/workspace/workspace-settings.tsx)
- [middleware.ts](middleware.ts)

</details>



## Purpose and Scope

The Workspace System is a core organizational structure in Chatbot UI that enables users to segment and manage their AI interactions within separate contexts. This document details how workspaces are defined, created, managed, and accessed in the application. Workspaces contain conversations, files, assistants, and other resources, allowing users to maintain distinct working environments.

Sources: [components/workspace/workspace-settings.tsx:31-300](), [middleware.ts:6-42]()

## Workspace Data Structure

### Workspace Properties

```mermaid
classDiagram
    class "Workspace" {
        id: string
        user_id: string
        name: string
        description: string
        image_path: string
        instructions: string
        is_home: boolean
        default_model: LLMID
        default_prompt: string
        default_temperature: number
        default_context_length: number
        include_profile_context: boolean
        include_workspace_instructions: boolean
        embeddings_provider: string
    }
```

Each workspace contains the following key properties:
- `id`: Unique identifier for the workspace
- `user_id`: Reference to the owner's user ID
- `name`: Display name shown in the UI
- `image_path`: Path to the workspace's custom image in storage
- `instructions`: Custom instructions for AI interactions within this workspace
- `is_home`: Boolean flag indicating if this is the user's home workspace
- Default settings: Configuration values applied to new chats in this workspace

Sources: [components/workspace/workspace-settings.tsx:105-118]()

### Workspace Associations

Workspaces serve as containers for various resources, each managed through specific database queries:

```mermaid
flowchart TD
    subgraph "fetchWorkspaceData() Function"
        W["getWorkspaceById()"] --> A["Workspace"]
        A --> B["Load Associated Resources"]
        B --> C1["getAssistantWorkspacesByWorkspaceId()"]
        B --> C2["getChatsByWorkspaceId()"]
        B --> C3["getCollectionWorkspacesByWorkspaceId()"]
        B --> C4["getFileWorkspacesByWorkspaceId()"]
        B --> C5["getFoldersByWorkspaceId()"]
        B --> C6["getPresetWorkspacesByWorkspaceId()"]
        B --> C7["getPromptWorkspacesByWorkspaceId()"]
        B --> C8["getToolWorkspacesByWorkspaceId()"]
        B --> C9["getModelWorkspacesByWorkspaceId()"]
    end
```

Sources: [app/[locale]/[workspaceid]/layout.tsx:91-157]()

## Workspace Navigation System

### Authentication and Routing Flow

```mermaid
flowchart TD
    A["User Login"] --> B["middleware.ts: Auth Check"]
    B --> C{"supabase.from('workspaces')\n.eq('is_home', true)"}
    C -- "Home Workspace Found" --> D["NextResponse.redirect('/:workspaceId/chat')"]
    C -- "No Home Workspace" --> E["Error"]
    D --> F["WorkspaceLayout Component"]
    F --> G["fetchWorkspaceData()"]
    G --> I["Set Global Context with Workspace Data"]
```

When a user logs in, the middleware checks for their home workspace and automatically redirects them to it. If no home workspace exists, an error occurs (though this should be rare as home workspaces are automatically created during setup).

Sources: [middleware.ts:6-42]()

### Workspace Switching Interface

```mermaid
flowchart TD
    A["WorkspaceSwitcher Component"] --> B["Popover UI"]
    B --> C["Display Home Workspace\nwith IconHome"]
    B --> D["Display User Workspaces\nwith IconBuilding"]
    B --> E["New Workspace Button"]
    C --> F["handleSelect(workspaceId)"]
    D --> F
    E --> G["handleCreateWorkspace()"]
    F --> H["setSelectedWorkspace(workspace)"]
    H --> I["router.push('/:workspace.id/chat')"]
    G --> J["createWorkspace() DB Call"] 
    J --> I
```

The WorkspaceSwitcher component provides a dropdown interface for switching between existing workspaces or creating new ones. When a workspace is selected, the router redirects to that workspace's chat interface, triggering a reload of workspace data.

Sources: [components/utility/workspace-switcher.tsx:20-229]()

## Workspace Management

### Workspace Settings Interface

```mermaid
flowchart TD
    A["WorkspaceSettings Component"] --> B["Sheet Component"]
    B --> C["TabsList with 'Main' and 'Defaults' Tabs"]
    
    C --> D["Main Tab"]
    D --> D1["Input: name"]
    D --> D2["ImagePicker: workspace image"]
    D --> D3["TextareaAutosize: instructions"]
    
    C --> E["Defaults Tab"]
    E --> E1["ChatSettingsForm Component"]
    E1 --> E2["defaultChatSettings State"]
    
    B --> F["Save Button"]
    F --> G["handleSave() Function"]
    G --> H["uploadWorkspaceImage() if selectedImage"]
    G --> I["updateWorkspace() DB Call"]
    I --> J["Update Context States"]
    J --> K["Close Sheet"]
```

The WorkspaceSettings component provides a UI for editing workspace properties including:
- Basic information (name, image)
- Workspace instructions (how the AI should respond)
- Default chat settings (model, temperature, etc.)

For home workspaces, deletion is disabled in the UI.

Sources: [components/workspace/workspace-settings.tsx:31-300]()

### Workspace Image Handling

```mermaid
flowchart LR
    A["handleSave() with selectedImage"] --> B["uploadWorkspaceImage()"]
    B --> C["Supabase Storage"]
    C --> D["getWorkspaceImageFromStorage()"]
    D --> E["fetch(url)"]
    E --> F["response.blob()"]
    F --> G["convertBlobToBase64()"]
    G --> H["setWorkspaceImages() Context Update"]
```

Workspace images are stored in Supabase Storage and loaded when needed. When a user selects a new image, it's uploaded to storage, retrieved, converted to Base64, and stored in the application context.

Sources: [components/workspace/workspace-settings.tsx:78-103]()

## Default Settings Management

Each workspace stores default settings for new chat interactions:

| Setting | Property | Description | Default Value |
|---------|----------|-------------|---------------|
| Model | default_model | LLM to use | "gpt-4-1106-preview" |
| Prompt | default_prompt | System prompt | "You are a friendly, helpful AI assistant." |
| Temperature | default_temperature | Creativity parameter | 0.5 |
| Context Length | default_context_length | Token window size | 4096 |
| Include Profile Context | include_profile_context | Include user profile info | true |
| Include Workspace Instructions | include_workspace_instructions | Include workspace instructions | true |
| Embeddings Provider | embeddings_provider | Provider for retrievals | "openai" |

These settings are applied when initializing a new chat in the workspace. They can be overridden per chat, but provide the default starting point.

Sources: [components/workspace/workspace-settings.tsx:58-66](), [app/[locale]/[workspaceid]/layout.tsx:159-173]()

## Home Workspace Concept

Every user has exactly one designated "home" workspace, identified by the `is_home = true` property, which:
- Is automatically created for new users
- Cannot be deleted (enforced in the UI)
- Serves as the default landing space after login

Home workspaces receive special treatment in several components:
- Middleware uses it for post-login redirection
- WorkspaceSettings prevents its deletion
- WorkspaceSwitcher displays it with a home icon

Sources: [components/workspace/workspace-settings.tsx:194-198](), [components/workspace/workspace-settings.tsx:279-284](), [components/utility/workspace-switcher.tsx:101-102](), [middleware.ts:17-23]()

## Technical Implementation Details

### Workspace Layout Component

The `WorkspaceLayout` component serves as the container for all workspace-specific pages. When mounted, it:

1. Verifies user authentication
2. Fetches the specified workspace by ID
3. Loads all associated resources (chats, files, etc.)
4. Sets default chat settings from workspace properties
5. Renders the appropriate child component (chat interface, etc.)

This layout ensures all necessary workspace data is available before rendering child components.

Sources: [app/[locale]/[workspaceid]/layout.tsx:27-183]()

### Workspace Context Integration

Workspaces integrate deeply with the application's global context:

```mermaid
flowchart TD
    A["WorkspaceLayout"] --> B["setSelectedWorkspace()"]
    A --> C["Load Resources"]
    C --> C1["setAssistants()"]
    C --> C2["setChats()"]
    C --> C3["setCollections()"]
    C --> C4["setFiles()"]
    C --> C5["setFolders()"]
    C --> C6["setPresets()"]
    C --> C7["setPrompts()"]
    C --> C8["setTools()"]
    C --> C9["setModels()"]
    A --> D["setChatSettings()"]
```

The workspace data populates multiple global state variables, making resources available throughout the application.

Sources: [app/[locale]/[workspaceid]/layout.tsx:34-58](), [app/[locale]/[workspaceid]/layout.tsx:91-173]()

## Creating New Workspaces

The process for creating a new workspace involves:

1. User clicks "New Workspace" in the WorkspaceSwitcher
2. The `handleCreateWorkspace()` function calls `createWorkspace()` with default values
3. The new workspace is added to the global context
4. The user is redirected to the new workspace's chat interface

New workspaces inherit several default settings from the current workspace, providing continuity in the user experience.

Sources: [components/utility/workspace-switcher.tsx:47-71]()

---

# Page: Sidebar Components

# Sidebar Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/sidebar/items/all/sidebar-create-item.tsx](components/sidebar/items/all/sidebar-create-item.tsx)
- [components/sidebar/items/all/sidebar-display-item.tsx](components/sidebar/items/all/sidebar-display-item.tsx)
- [components/sidebar/items/all/sidebar-update-item.tsx](components/sidebar/items/all/sidebar-update-item.tsx)
- [components/sidebar/items/assistants/create-assistant.tsx](components/sidebar/items/assistants/create-assistant.tsx)
- [components/sidebar/items/presets/create-preset.tsx](components/sidebar/items/presets/create-preset.tsx)
- [components/sidebar/sidebar-switcher.tsx](components/sidebar/sidebar-switcher.tsx)
- [components/ui/sheet.tsx](components/ui/sheet.tsx)
- [lib/export-old-data.ts](lib/export-old-data.ts)
- [supabase/migrations/20240125192042_upgrade_openai_models.sql](supabase/migrations/20240125192042_upgrade_openai_models.sql)
- [supabase/seed.sql](supabase/seed.sql)

</details>



The Sidebar Components system is responsible for navigation and management of various content types within the Chatbot UI application. This document details the structure, components, and functionality of the sidebar system, which enables users to navigate between different content categories and manage their items.

For information about workspace configuration and management, see [Workspace System](#5.2). For details on selecting and configuring models, refer to [Model Selection](#5.4).

## 1. Sidebar Structure Overview

The sidebar in Chatbot UI provides a hierarchical navigation system that allows users to access and manage different types of content. The sidebar is divided into two main parts:

1. **Content Type Switcher**: Left-side navigation that lets users switch between different content categories (chats, presets, prompts, models, etc.)
2. **Content Items Panel**: Right-side panel that displays the items of the currently selected content type and provides options to create, edit, and delete them

### Sidebar Component Architecture

```mermaid
flowchart TD
    User((User)) --> Sidebar["Sidebar"]
    
    subgraph "Sidebar Components"
        Sidebar --> SidebarSwitcher["SidebarSwitcher"]
        Sidebar --> ContentPanel["Content Items Panel"]
        
        SidebarSwitcher --> SwitchItem1["SwitchItem: Chats"]
        SidebarSwitcher --> SwitchItem2["SwitchItem: Presets"]
        SidebarSwitcher --> SwitchItem3["SwitchItem: Prompts"]
        SidebarSwitcher --> SwitchItem4["SwitchItem: Models"]
        SidebarSwitcher --> SwitchItem5["SwitchItem: Files"]
        SidebarSwitcher --> SwitchItem6["SwitchItem: Collections"]
        SidebarSwitcher --> SwitchItem7["SwitchItem: Assistants"]
        SidebarSwitcher --> SwitchItem8["SwitchItem: Tools"]
        
        ContentPanel --> ItemList["Content Item List"]
        ContentPanel --> CreateButton["Create New Item Button"]
        
        ItemList --> SidebarItem1["SidebarItem"]
        ItemList --> SidebarItem2["SidebarItem"]
        ItemList --> SidebarItemN["SidebarItem..."]
        
        CreateButton --> SidebarCreateItem["SidebarCreateItem"]
        SidebarItem1 --> SidebarUpdateItem["SidebarUpdateItem"]
    end
    
    subgraph "Content Type Components"
        SidebarCreateItem --> CreateAssistant["CreateAssistant"]
        SidebarCreateItem --> CreatePreset["CreatePreset"]
        SidebarCreateItem --> CreatePrompt["CreatePrompt"]
        SidebarCreateItem --> OtherCreate["Other Create..."]
        
        SidebarUpdateItem --> UpdateAssistant["UpdateAssistant"]
        SidebarUpdateItem --> UpdatePreset["UpdatePreset"]
        SidebarUpdateItem --> UpdatePrompt["UpdatePrompt"]
        SidebarUpdateItem --> OtherUpdate["Other Update..."]
    end
```

Sources:
- [components/sidebar/sidebar-switcher.tsx:1-93]()
- [components/sidebar/items/all/sidebar-create-item.tsx:1-254]()
- [components/sidebar/items/all/sidebar-update-item.tsx:1-681]()
- [components/sidebar/items/all/sidebar-display-item.tsx:1-128]()

## 2. Content Type Management

The sidebar allows users to switch between different content types, each represented by an icon in the left navigation panel. The `SidebarSwitcher` component manages these content type switches.

### 2.1. Available Content Types

The Chatbot UI sidebar supports the following content types:

| Icon                  | Content Type   | Description                                     |
|-----------------------|----------------|-------------------------------------------------|
| IconMessage          | Chats          | Conversations with AI models                     |
| IconAdjustmentsHorizontal | Presets   | Predefined configurations for chats              |
| IconPencil           | Prompts        | Reusable prompts for generating specific content |
| IconSparkles         | Models         | Custom model configurations                      |
| IconFile             | Files          | Uploaded documents and files                     |
| IconBooks            | Collections    | Groups of files and documents                    |
| IconRobotFace        | Assistants     | Custom AI assistants with specific capabilities  |
| IconBolt             | Tools          | Integrations and external tools                  |

### 2.2. Content Type Switching Flow

```mermaid
sequenceDiagram
    participant User
    participant SidebarSwitcher
    participant SidebarSwitchItem
    participant ContentPanel
    participant GlobalState

    User->>SidebarSwitcher: Clicks content type icon
    SidebarSwitcher->>SidebarSwitchItem: Triggers onContentTypeChange
    SidebarSwitchItem->>GlobalState: Updates selected content type
    GlobalState->>ContentPanel: Re-renders with new content type
    ContentPanel->>User: Displays items of selected type
```

Sources:
- [components/sidebar/sidebar-switcher.tsx:19-76]()
- [components/sidebar/sidebar-switch-item.tsx]() (referenced but not provided)

## 3. Item Display and Management

Once a content type is selected, the sidebar displays a list of items of that type. Each item is rendered using the `SidebarItem` component, which provides a consistent interface for displaying and interacting with different types of content.

### 3.1. Item Display Component Hierarchy

```mermaid
classDiagram
    class SidebarItem {
        +item: DataItemType
        +contentType: ContentType
        +icon: ReactNode
        +updateState: any
        +renderInputs(): JSX.Element
    }
    
    class SidebarUpdateItem {
        +item: DataItemType
        +contentType: ContentType
        +children: ReactNode
        +renderInputs(): JSX.Element
        +updateState: any
        +handleUpdate()
    }
    
    class SidebarCreateItem {
        +isOpen: boolean
        +onOpenChange(isOpen: boolean)
        +contentType: ContentType
        +renderInputs(): JSX.Element
        +createState: any
        +handleCreate()
    }
    
    class Sheet {
        +open: boolean
        +onOpenChange(open: boolean)
    }
    
    SidebarItem --> SidebarUpdateItem: uses
    SidebarUpdateItem --> Sheet: uses
    SidebarCreateItem --> Sheet: uses
```

Sources:
- [components/sidebar/items/all/sidebar-display-item.tsx:1-128]()
- [components/sidebar/items/all/sidebar-update-item.tsx:1-681]()
- [components/sidebar/items/all/sidebar-create-item.tsx:1-254]()
- [components/ui/sheet.tsx:1-140]()

## 4. Item Creation Flow

The sidebar provides functionality to create new items of the selected content type. This is handled through a combination of general and type-specific components.

### 4.1. Creation Process

```mermaid
flowchart TD
    User((User)) --> ClickCreate["Click Create Button"]
    ClickCreate --> SidebarCreateItem["SidebarCreateItem Sheet Opens"]
    SidebarCreateItem --> TypeSpecificForm["Type-Specific Form Renders"]
    TypeSpecificForm --> UserInput["User Fills Form"]
    UserInput --> ValidateInput["Validate Input"]
    ValidateInput --> CreateItem["Create Item in Database"]
    CreateItem --> UpdateState["Update Application State"]
    UpdateState --> CloseSheet["Close Sheet"]
    CloseSheet --> DisplayNewItem["Display New Item in List"]
```

Sources:
- [components/sidebar/items/all/sidebar-create-item.tsx:41-209]()
- [components/sidebar/items/assistants/create-assistant.tsx:1-211]()
- [components/sidebar/items/presets/create-preset.tsx:1-82]()

### 4.2. Example: Creating an Assistant

The process for creating an assistant demonstrates the creation flow in action:

1. User clicks "Create Assistant" button
2. `CreateAssistant` component opens using `SidebarCreateItem`
3. User fills out assistant details (name, description, model, etc.)
4. User can select additional options like files, collections, and tools
5. On submit, the assistant is created in the database
6. Application state is updated to include the new assistant
7. The create sheet is closed and the new assistant appears in the list

Sources:
- [components/sidebar/items/assistants/create-assistant.tsx:18-210]()
- [components/sidebar/items/all/sidebar-create-item.tsx:187-209]()

## 5. Item Update and Delete Operations

The sidebar also provides functionality to update and delete existing items. These operations follow a similar pattern to the creation process.

### 5.1. Update Process

```mermaid
sequenceDiagram
    participant User
    participant SidebarItem
    participant SidebarUpdateItem
    participant Database
    participant GlobalState

    User->>SidebarItem: Clicks item
    SidebarItem->>SidebarUpdateItem: Opens update sheet
    SidebarUpdateItem->>User: Displays editable form
    User->>SidebarUpdateItem: Makes changes and submits
    SidebarUpdateItem->>Database: Updates item
    Database->>SidebarUpdateItem: Returns updated item
    SidebarUpdateItem->>GlobalState: Updates application state
    GlobalState->>SidebarItem: Re-renders with updated data
```

Sources:
- [components/sidebar/items/all/sidebar-display-item.tsx:19-85]()
- [components/sidebar/items/all/sidebar-update-item.tsx:585-607]()

### 5.2. Workspace Association

Items in the sidebar can be associated with one or more workspaces. The update interface allows users to manage these associations.

```mermaid
flowchart TD
    UpdateItem["Update Item Interface"] --> WorkspaceSection["Workspace Assignment Section"]
    WorkspaceSection --> CurrentWorkspaces["Currently Assigned Workspaces"]
    WorkspaceSection --> ManageWorkspaces["Add/Remove Workspaces"]
    ManageWorkspaces --> AddWorkspace["Add to Workspace"]
    ManageWorkspaces --> RemoveWorkspace["Remove from Workspace"]
    AddWorkspace --> UpdateDatabase["Update Database Associations"]
    RemoveWorkspace --> UpdateDatabase
    UpdateDatabase --> RefreshDisplay["Refresh Display"]
```

Sources:
- [components/sidebar/items/all/sidebar-update-item.tsx:274-326]()
- [components/sidebar/items/all/sidebar-update-item.tsx:609-623]()

## 6. Integration with Application State

The sidebar components are tightly integrated with the application's global state management through the ChatbotUIContext.

### 6.1. Context Integration

```mermaid
flowchart TD
    SidebarComponents["Sidebar Components"] --> ChatbotUIContext["ChatbotUIContext"]
    
    subgraph "Global State"
        ChatbotUIContext --> Profile["Profile Store"]
        ChatbotUIContext --> Items["Items Stores"]
        ChatbotUIContext --> Workspace["Workspace Store"]
    end
    
    subgraph "Items Stores"
        Items --> Chats["Chats"]
        Items --> Presets["Presets"]
        Items --> Prompts["Prompts"]
        Items --> Files["Files"]
        Items --> Collections["Collections"]
        Items --> Assistants["Assistants"]
        Items --> Tools["Tools"]
        Items --> Models["Models"]
    end
    
    SidebarComponents -- "Create" --> CreateFunctions["Database Create Functions"]
    SidebarComponents -- "Update" --> UpdateFunctions["Database Update Functions"]
    SidebarComponents -- "Delete" --> DeleteFunctions["Database Delete Functions"]
    
    CreateFunctions --> Database[(Database)]
    UpdateFunctions --> Database
    DeleteFunctions --> Database
    
    Database -- "Data Changes" --> ChatbotUIContext
```

Sources:
- [components/sidebar/items/all/sidebar-create-item.tsx:6-60]()
- [components/sidebar/items/all/sidebar-update-item.tsx:6-117]()

## 7. Database Integration

The sidebar components interact with the Supabase database to persist changes to items. Each content type has its own set of database tables and relationships.

### 7.1. Database Tables for Sidebar Items

| Content Type | Primary Table | Workspace Association Table | Additional Tables |
|--------------|--------------|----------------------------|-------------------|
| Chats | chats | N/A (belongs to workspace) | messages |
| Presets | presets | preset_workspaces | - |
| Prompts | prompts | prompt_workspaces | - |
| Files | files | file_workspaces | file_items |
| Collections | collections | collection_workspaces | collection_files |
| Assistants | assistants | assistant_workspaces | assistant_files, assistant_collections, assistant_tools |
| Tools | tools | tool_workspaces | - |
| Models | models | model_workspaces | - |

Sources:
- [supabase/seed.sql:4-148]()
- [supabase/migrations/20240125192042_upgrade_openai_models.sql:1-109]()

## 8. Special Component: Create Assistant

The Create Assistant component is a good example of a specialized creation interface in the sidebar. It includes complex functionality like file selection, model configuration, and tool integration.

```mermaid
flowchart TD
    CreateAssistant["CreateAssistant Component"] --> BasicInfo["Basic Information Section"]
    CreateAssistant --> ModelSettings["Model Settings Section"]
    CreateAssistant --> FileSection["Files & Collections Section"]
    CreateAssistant --> ToolsSection["Tools Section (if model compatible)"]
    
    BasicInfo --> Name["Name Input"]
    BasicInfo --> Description["Description Input"]
    BasicInfo --> Image["Optional Image Selection"]
    
    ModelSettings --> ChatSettingsForm["ChatSettingsForm Component"]
    ChatSettingsForm --> ModelSelect["Model Selection"]
    ChatSettingsForm --> TemperatureSlider["Temperature Setting"]
    ChatSettingsForm --> ContextLength["Context Length Setting"]
    ChatSettingsForm --> PromptInput["System Prompt"]
    
    FileSection --> AssistantRetrievalSelect["Retrieval Items Selection"]
    ToolsSection --> AssistantToolSelect["Tool Selection"]
    
    CreateAssistant -- "Submit" --> ValidationChecks["Validation Checks"]
    ValidationChecks --> DatabaseCreate["Create in Database"]
    DatabaseCreate --> UpdateUIState["Update UI State"]
```

Sources:
- [components/sidebar/items/assistants/create-assistant.tsx:18-210]()

## Conclusion

The Sidebar Components system forms a critical part of the Chatbot UI interface, providing users with the ability to navigate between different content types and manage their items. The system follows a consistent pattern across different content types, with specialized components handling the unique requirements of each type.

The integration with the application's global state management and the database ensures that changes are persisted and reflected across the entire application. This architecture allows for a responsive and intuitive user experience when working with different types of content in the Chatbot UI.

---

# Page: Model Selection

# Model Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/models/model-option.tsx](components/models/model-option.tsx)
- [components/models/model-select.tsx](components/models/model-select.tsx)
- [components/ui/chat-settings-form.tsx](components/ui/chat-settings-form.tsx)
- [lib/chat-setting-limits.ts](lib/chat-setting-limits.ts)
- [lib/models/llm/groq-llm-list.ts](lib/models/llm/groq-llm-list.ts)
- [types/llms.ts](types/llms.ts)

</details>



This document describes the model selection system in Chatbot UI, which allows users to choose and configure language models for their chats. The system handles multiple model providers, displays appropriate model options based on available API keys, and enforces model-specific limitations.

For information about chat settings in general, see [Chat System](#3).

## Overview

The model selection system enables users to choose from various AI models across different providers (OpenAI, Anthropic, Google, etc.). The system dynamically displays available models based on the user's configured API keys and applies appropriate constraints for each model's settings.

```mermaid
flowchart TD
    User(["User"]) --> ModelSelect["ModelSelect Component"]
    
    subgraph "Model Selection System"
        ModelSelect --> ModelDropdown["Dropdown Menu"]
        ModelDropdown --> SearchFilter["Search Filter"]
        ModelDropdown --> ProviderTabs["Hosted/Local Tabs"]
        ModelDropdown --> ModelOptions["Model Options"]
        
        ModelOptions --> ModelGrouping["Group by Provider"]
        ModelOptions --> ModelDisplayInfo["Model Name & Icon"]
        ModelOptions --> ModelPricing["Pricing Information"]
    end
    
    subgraph "Model Configuration"
        SelectedModel["Selected Model"] --> ChatSettings["Chat Settings Form"]
        SelectedModel --> ModelLimits["Model-specific Limitations"]
        ModelLimits --> TemperatureLimits["Temperature Range"]
        ModelLimits --> ContextLengthLimits["Maximum Context Length"]
    end
    
    ModelSelect --> SelectedModel
```

Sources: [components/models/model-select.tsx:1-203](), [components/ui/chat-settings-form.tsx:1-254]()

## Model Types and Representation

The system supports multiple model types across various providers. Models are represented using the `LLM` interface, which contains model identifiers, display names, provider information, and pricing details.

```mermaid
classDiagram
    class LLMID {
        OpenAILLMID
        GoogleLLMID
        AnthropicLLMID
        MistralLLMID
        GroqLLMID
        PerplexityLLMID
    }
    
    class LLM {
        modelId: LLMID
        modelName: string
        provider: ModelProvider
        hostedId: string
        platformLink: string
        imageInput: boolean
        pricing?: object
    }
    
    class ModelSelect {
        selectedModelId: string
        onSelectModel(): void
    }
    
    class ModelOption {
        model: LLM
        onSelect(): void
    }
    
    LLMID <|-- LLM
    LLM <|-- ModelOption
    ModelSelect --> ModelOption
```

Sources: [types/llms.ts:1-82](), [components/models/model-option.tsx:1-50]()

### Model Providers

Chatbot UI supports multiple model providers, each with their own set of models and capabilities:

| Provider   | Example Models                      | Features                        |
|------------|------------------------------------|---------------------------------|
| OpenAI     | GPT-4o, GPT-3.5 Turbo             | Text, vision capabilities       |
| Anthropic  | Claude 3 Opus, Claude 3 Sonnet     | Long context windows            |
| Google     | Gemini Pro, Gemini 1.5 Pro         | Multimodal capabilities         |
| Mistral    | Mistral Small, Mistral Medium      | Various capability levels       |
| Groq       | LLaMA3-70b, Mixtral-8x7b           | Fast inference                  |
| Perplexity | Various models including Sonar     | Online capabilities             |
| Ollama     | Local model hosting                | Self-hosted models              |
| Custom     | User-defined models                | Custom configurations           |

Sources: [types/llms.ts:3-63](), [lib/models/llm/groq-llm-list.ts:1-70]()

## Model Selection UI

The model selection UI consists of several components that work together to provide a smooth selection experience.

```mermaid
flowchart TD
    subgraph "ModelSelect Component"
        direction TB
        TriggerButton["Trigger Button"] --> DropdownContent["Dropdown Content"]
        DropdownContent --> Tabs["Hosted/Local Tabs"]
        DropdownContent --> SearchInput["Search Input"]
        DropdownContent --> ProviderGroups["Provider Groups"]
        ProviderGroups --> ModelOptions["Model Options"]
    end
    
    subgraph "State Management"
        direction TB
        ModelSelect["ModelSelect State"] --> IsOpen["isOpen state"]
        ModelSelect --> SearchState["search state"]
        ModelSelect --> TabState["tab state"]
        ContextData["ChatbotUIContext"] --> AvailableModels["Available Models"]
    end
    
    ModelSelect --> TriggerButton
    ContextData --> ModelSelect
    IsOpen --> DropdownContent
    SearchState --> SearchInput
    TabState --> Tabs
    AvailableModels --> ProviderGroups
```

Sources: [components/models/model-select.tsx:21-203]()

### Component Structure

The model selection component is built using these key elements:

1. **ModelSelect**: The parent component that manages state and renders the dropdown.
2. **DropdownMenu**: The UI container for the selection interface.
3. **ModelOption**: Individual model choices displayed in the dropdown.
4. **TabsList**: Switches between hosted and local models.

When a user clicks the model selector, a dropdown appears showing available models grouped by provider. The component retrieves model information from multiple sources:

- Custom models from the database
- Available hosted models (from API providers)
- Available local models (from Ollama)
- Available OpenRouter models

Sources: [components/models/model-select.tsx:53-65]()

## Model Limits and Configuration

Each model has specific limitations defined in the `CHAT_SETTING_LIMITS` object. These limits ensure that model parameters stay within acceptable ranges.

```mermaid
flowchart LR
    subgraph "Model Selection"
        SelectModel["Select Model (modelId)"]
    end
    
    subgraph "Chat Setting Limits"
        CHAT_SETTING_LIMITS["CHAT_SETTING_LIMITS[modelId]"]
        CHAT_SETTING_LIMITS --> TemperatureMin["MIN_TEMPERATURE"]
        CHAT_SETTING_LIMITS --> TemperatureMax["MAX_TEMPERATURE"]
        CHAT_SETTING_LIMITS --> MaxTokens["MAX_TOKEN_OUTPUT_LENGTH"]
        CHAT_SETTING_LIMITS --> MaxContext["MAX_CONTEXT_LENGTH"]
    end
    
    subgraph "Chat Settings Form"
        TemperatureSlider["Temperature Slider"]
        ContextLengthSlider["Context Length Slider"]
        ModelDropdown["Model Dropdown"]
        
        ModelDropdown --> SelectModel
        TemperatureMin --> TemperatureSlider
        TemperatureMax --> TemperatureSlider
        MaxContext --> ContextLengthSlider
    end
    
    SelectModel --> CHAT_SETTING_LIMITS
```

Sources: [lib/chat-setting-limits.ts:1-241](), [components/ui/chat-settings-form.tsx:111-164]()

### Model-Specific Limitations

Each model has defined limits for various parameters:

1. **Temperature Range**: Controls randomness in model outputs (typically 0.0-1.0 or 0.0-2.0)
2. **Maximum Token Output Length**: Maximum tokens the model can generate in one response
3. **Maximum Context Length**: Maximum tokens in the combined prompt and response

For example, GPT-4o has these limits:
- Temperature: 0.0 to 2.0
- Maximum output length: 4096 tokens
- Maximum context length: 128000 tokens

Sources: [lib/chat-setting-limits.ts:10-240]()

## Integration with Chat System

The model selection component is integrated with the chat settings form, which allows users to configure not just the model but also related parameters.

```mermaid
flowchart TD
    subgraph "Chat Settings Form"
        ModelSelection["Model Selection"] --> ChatSettings["Chat Settings Object"]
        PromptInput["System Prompt"] --> ChatSettings
        TemperatureSlider["Temperature"] --> ChatSettings
        ContextLengthSlider["Context Length"] --> ChatSettings
        
        ChatSettings --> OnChangeChatSettings["onChangeChatSettings callback"]
    end
    
    subgraph "Context Provider"
        ChatbotUIContext["ChatbotUIContext"]
        ChatbotUIContext --> Profile["User Profile"]
        ChatbotUIContext --> Models["Available Models"]
        ChatbotUIContext --> WorkspaceContext["Workspace Context"]
    end
    
    Profile --> ModelSelection
    Models --> ModelSelection
    ChatSettings --> ModelLimits["Model-specific Limits"]
    
    OnChangeChatSettings --> ChatStartHandler["Chat Start Handler"]
    ChatStartHandler --> APIEndpoint["Model-specific API Endpoint"]
```

Sources: [components/ui/chat-settings-form.tsx:30-87]()

### User Flow for Model Selection

When a user interacts with the model selection system:

1. User clicks on the model selector button
2. Dropdown shows available models grouped by provider
3. User can search for models or filter by hosted/local tabs
4. Upon selecting a model, the `onSelectModel` callback is triggered
5. Chat settings are updated with the new model ID
6. UI elements like temperature and context sliders update their ranges based on model limits
7. When starting a chat, the system uses the selected model's configuration

Sources: [components/models/model-select.tsx:86-202](), [components/ui/chat-settings-form.tsx:45-50]()

## Relationship to Other Systems

The model selection system interfaces with several other components of Chatbot UI:

1. **Profile System**: Models are filtered based on API keys in the user's profile
2. **Chat System**: Selected model determines which API endpoint to use
3. **Workspace System**: Can include workspace context in model prompts
4. **UI System**: Provides the interface for selecting and configuring models

When no API keys are configured, the model selection system displays a message prompting the user to add keys in profile settings.

Sources: [components/models/model-select.tsx:98-101]()

## Error Handling and Fallbacks

The model selection system includes several fallback mechanisms:

1. If no models are available (no API keys configured), a helpful message is displayed
2. Custom models are prioritized in the display order
3. When model-specific limits aren't found, default values are used
4. The system handles both hosted and locally-deployed models through different tabs

Sources: [components/ui/chat-settings-form.tsx:111-116](), [components/models/model-select.tsx:98-101]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/utility/global-state.tsx](components/utility/global-state.tsx)
- [context/context.tsx](context/context.tsx)

</details>



## Purpose and Scope

This document describes the state management architecture in Chatbot UI, detailing how application state is organized, initialized, and accessed throughout the application. The state management system provides a centralized store of data that components can access and modify through React's Context API.

For implementation details on specific UI components that consume this state, see [User Interface](#5). For details on environment configuration that interacts with state, see [Environment Configuration](#6.2).

## Overview

Chatbot UI implements a global state management system using React's Context API. Rather than using third-party state management libraries like Redux or Zustand, the application uses a custom context provider with multiple state categories organized by functionality.

```mermaid
graph TD
    subgraph "Global State System"
        GS["GlobalState Component"] --> CP["ChatbotUIContext.Provider"]
        CP --> CA["Context API"]
    end
    
    subgraph "Components"
        C1["Chat Components"]
        C2["Sidebar Components"] 
        C3["Settings Components"]
        C4["File Components"]
    end
    
    CA --> C1
    CA --> C2
    CA --> C3
    CA --> C4
    
    subgraph "External Data"
        ED1["Supabase Database"]
        ED2["LLM Providers"]
        ED3["Local Storage"]
    end
    
    C1 --> ED1
    C2 --> ED1
    C1 --> ED2
```

Sources: [components/utility/global-state.tsx:1-331](), [context/context.tsx:1-266]()

## Context Provider Architecture

The state management system is built around a central context provider (`ChatbotUIContext`) implemented by the `GlobalState` component. This component initializes all state variables, provides methods to modify them, and wraps the application to make state accessible throughout the component tree.

```mermaid
flowchart TD
    subgraph "Context Provider Structure"
        GS["GlobalState Component"]
        CP["ChatbotUIContext.Provider"]
        
        GS --> |"Initializes state\nvariables"| CP
        CP --> |"Provides state to\nchild components"| Children["Application Components"]
    end
    
    subgraph "State Hook Declarations"
        SH1["useState Hooks for\neach state category"]
        GS --> SH1
    end
    
    subgraph "Initialization Logic"
        IL["useEffect for\ninitial data loading"]
        FSF["fetchStartingData()"]
        FMF["fetchModels()"]
        
        GS --> IL
        IL --> FSF
        FSF --> |"Loads profile\nand workspaces"| DBQ["Database Queries"]
        IL --> FMF
        FMF --> |"Loads available\nmodels"| API["API Calls"]
    end
```

Sources: [components/utility/global-state.tsx:35-330]()

## State Categories

The state is organized into logical categories, each serving a specific purpose. This organization helps manage complexity and keeps related state together.

| Category | Purpose | Key State Variables |
|----------|---------|---------------------|
| Profile Store | User profile information | `profile` |
| Items Store | Collections of application entities | `assistants`, `collections`, `chats`, `files`, `folders`, `models`, `presets`, `prompts`, `tools`, `workspaces` |
| Models Store | Available LLM models | `envKeyMap`, `availableHostedModels`, `availableLocalModels`, `availableOpenRouterModels` |
| Workspace Store | Current workspace data | `selectedWorkspace`, `workspaceImages` |
| Preset Store | Selected preset configuration | `selectedPreset` |
| Assistant Store | Assistant-related data | `selectedAssistant`, `assistantImages`, `openaiAssistants` |
| Passive Chat Store | Current chat state | `userInput`, `chatMessages`, `chatSettings`, `selectedChat`, `chatFileItems` |
| Active Chat Store | Generation state | `isGenerating`, `firstTokenReceived`, `abortController` |
| Chat Input Command Store | Command interface state | `isPromptPickerOpen`, `slashCommand`, `isFilePickerOpen`, etc. |
| Attachments Store | Files and images | `chatFiles`, `chatImages`, `newMessageFiles`, `newMessageImages` |
| Retrieval Store | Content retrieval settings | `useRetrieval`, `sourceCount` |
| Tool Store | Tool selection and usage | `selectedTools`, `toolInUse` |

Sources: [components/utility/global-state.tsx:38-124](), [context/context.tsx:15-139]()

## State Initialization Flow

The global state component initializes critical application data when mounted. This includes fetching user profile information, workspaces, and available language models.

```mermaid
sequenceDiagram
    participant GS as "GlobalState Component"
    participant SB as "Supabase"
    participant LLM as "LLM Providers"
    participant Router as "Next.js Router"
    
    Note over GS: Component mounts
    
    GS->>GS: useEffect triggered
    GS->>+SB: Get session
    SB-->>-GS: Return session data
    
    alt Session exists
        GS->>+SB: getProfileByUserId(user.id)
        SB-->>-GS: Return profile
        GS->>GS: setProfile(profile)
        
        alt !profile.has_onboarded
            GS->>Router: router.push("/setup")
        else Profile has onboarded
            GS->>+SB: getWorkspacesByUserId(user.id)
            SB-->>-GS: Return workspaces
            GS->>GS: setWorkspaces(workspaces)
            
            loop For each workspace
                alt workspace.image_path exists
                    GS->>+SB: getWorkspaceImageFromStorage(path)
                    SB-->>-GS: Return image URL
                    GS->>GS: Convert to base64
                    GS->>GS: Add to workspaceImages
                end
            end
            
            GS->>+LLM: fetchHostedModels(profile)
            LLM-->>-GS: Return available models
            GS->>GS: Set model state variables
            
            alt OpenRouter API key exists
                GS->>+LLM: fetchOpenRouterModels()
                LLM-->>-GS: Return OpenRouter models
                GS->>GS: setAvailableOpenRouterModels
            end
        end
    end
    
    alt NEXT_PUBLIC_OLLAMA_URL exists
        GS->>+LLM: fetchOllamaModels()
        LLM-->>-GS: Return local models
        GS->>GS: setAvailableLocalModels
    end
```

Sources: [components/utility/global-state.tsx:126-153](), [components/utility/global-state.tsx:155-197]()

## State Categories In Detail

### Profile & User State

The profile store manages the authenticated user's profile information.

```mermaid
classDiagram
    class ProfileStore {
        profile: Tables<"profiles"> | null
        setProfile: function
    }
    
    class Tables~"profiles"~ {
        id: string
        user_id: string
        display_name: string
        has_onboarded: boolean
        image_path: string
        model_api_keys: object
        image_url: string
    }
    
    ProfileStore --> "1" Tables~"profiles"~
```

Sources: [components/utility/global-state.tsx:39](), [context/context.tsx:16-18]()

### Items Store

The items store contains collections of various entities used throughout the application, such as chats, assistants, files, and tools.

```mermaid
classDiagram
    class ItemsStore {
        assistants: Tables<"assistants">[]
        collections: Tables<"collections">[]
        chats: Tables<"chats">[]
        files: Tables<"files">[]
        folders: Tables<"folders">[]
        models: Tables<"models">[]
        presets: Tables<"presets">[]
        prompts: Tables<"prompts">[]
        tools: Tables<"tools">[]
        workspaces: Tables<"workspaces">[]
        setAssistants: function
        setCollections: function
        setChats: function
        setFiles: function
        setFolders: function
        setModels: function
        setPresets: function
        setPrompts: function
        setTools: function
        setWorkspaces: function
    }
```

Sources: [components/utility/global-state.tsx:42-50](), [context/context.tsx:21-40]()

### Chat State Management

Chat state is divided into passive and active states:

```mermaid
classDiagram
    class PassiveChatStore {
        userInput: string
        chatMessages: ChatMessage[]
        chatSettings: ChatSettings
        selectedChat: Tables<"chats"> | null
        chatFileItems: Tables<"file_items">[]
        setUserInput: function
        setChatMessages: function
        setChatSettings: function
        setSelectedChat: function
        setChatFileItems: function
    }
    
    class ActiveChatStore {
        isGenerating: boolean
        firstTokenReceived: boolean
        abortController: AbortController | null
        setIsGenerating: function
        setFirstTokenReceived: function
        setAbortController: function
    }
    
    class ChatSettings {
        model: string
        prompt: string
        temperature: number
        contextLength: number
        includeProfileContext: boolean
        includeWorkspaceInstructions: boolean
        embeddingsProvider: string
    }
    
    PassiveChatStore --> "1" ChatSettings
    PassiveChatStore --> "*" ChatMessage
```

Sources: [components/utility/global-state.tsx:76-95](), [context/context.tsx:70-88]()

## Using State in Components

To use the global state in components, developers can access the ChatbotUIContext using React's `useContext` hook. This provides access to all state variables and their setter functions.

```
// Example of how a component would access state
import { useContext } from "react"
import { ChatbotUIContext } from "@/context/context"

const MyComponent = () => {
  const { 
    profile, 
    chatMessages, 
    setChatMessages,
    isGenerating 
  } = useContext(ChatbotUIContext)
  
  // Component logic using state...
}
```

## State Relationships

The following diagram illustrates how different state categories interact with each other:

```mermaid
graph TD
    subgraph "User Context"
        P["Profile Store"]
        W["Workspace Store"]
    end
    
    subgraph "Content Items"
        I["Items Store"]
        A["Assistant Store"]
        PR["Preset Store"]
    end
    
    subgraph "Chat System"
        PC["Passive Chat Store"]
        AC["Active Chat Store"]
        IC["Chat Input Command Store"]
        AT["Attachments Store"]
        R["Retrieval Store"]
        T["Tool Store"]
    end
    
    subgraph "Models"
        M["Models Store"]
    end
    
    P --> W
    W --> I
    P --> M
    I --> PC
    M --> PC
    PC --> AC
    PC --> IC
    IC --> AT
    IC --> T
    T --> PC
    R --> PC
    I --> A
    I --> PR
    A --> PC
    PR --> PC
```

Sources: [components/utility/global-state.tsx:200-329](), [context/context.tsx:141-265]()

## Performance Considerations

The global state approach in Chatbot UI centralizes all application state in a single context provider. While this simplifies the state management architecture, it has performance implications:

1. **Re-render Cascade**: When any state variable changes, components consuming the context may re-render even if they don't use the specific state that changed.

2. **State Segmentation**: The code author acknowledges potential improvements in the comment at the top of the global-state.tsx file: "TODO: Separate into multiple contexts, keeping simple for now".

To optimize performance in larger applications, consider splitting the context into multiple smaller, more focused contexts to reduce unnecessary re-renders.

Sources: [components/utility/global-state.tsx:1]()

## Implementation Details

The GlobalState component initializes all state variables using React's useState hook, then provides all state variables and setters through the context provider:

```mermaid
flowchart TD
    subgraph "GlobalState Component"
        Initialize["Initialize state variables\nwith useState hooks"]
        LoadData["Load initial data\nwith useEffect"]
        Provide["Provide state through\nChatbotUIContext.Provider"]
    end
    
    Initialize --> LoadData
    LoadData --> Provide
    Provide --> Children["Children components"]
    
    Children --> Consume["Components consume state\nwith useContext"]
```

Sources: [components/utility/global-state.tsx:35-331]()

## Conclusion

The state management system in Chatbot UI provides a comprehensive solution for managing application state. By organizing state into logical categories and providing a centralized context, the system ensures that all components have access to the data they need while maintaining a clear structure.

Future improvements might include separating the monolithic context into smaller, more focused contexts to improve performance and maintainability as the application grows.

---

# Page: Context Provider

# Context Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/[locale]/[workspaceid]/chat/[chatid]/page.tsx](app/[locale]/[workspaceid]/chat/[chatid]/page.tsx)
- [app/[locale]/[workspaceid]/layout.tsx](app/[locale]/[workspaceid]/layout.tsx)
- [app/[locale]/[workspaceid]/page.tsx](app/[locale]/[workspaceid]/page.tsx)
- [app/[locale]/page.tsx](app/[locale]/page.tsx)
- [components/utility/global-state.tsx](components/utility/global-state.tsx)
- [components/utility/workspace-switcher.tsx](components/utility/workspace-switcher.tsx)
- [context/context.tsx](context/context.tsx)
- [middleware.ts](middleware.ts)

</details>



The Context Provider is a central state management system in Chatbot UI that maintains and provides global application state to all components. This document covers the implementation of the context provider, its state organization, and how it's used throughout the application. For information about environment configuration that affects the context provider, see [Environment Configuration](#6.2).

## Overview

The Chatbot UI application uses React's Context API to manage global state, implemented through a combination of the `ChatbotUIContext` interface and the `GlobalState` component. This state management system serves as a centralized store for all application data, ranging from user profiles and workspaces to chat messages and model settings.

```mermaid
graph TD
    subgraph "Context Provider System"
        context["ChatbotUIContext Interface"] --> globalState["GlobalState Component"]
        globalState --> stateCategories["State Categories"]
        
        stateCategories --> profileStore["Profile Store"]
        stateCategories --> itemsStore["Items Store"]
        stateCategories --> modelsStore["Models Store"]
        stateCategories --> workspaceStore["Workspace Store"] 
        stateCategories --> chatStore["Chat Stores"]
        stateCategories --> toolStore["Tool Store"]
    end
    
    subgraph "Data Sources"
        supabase[(Supabase Database)] --> globalState
        modelAPIs["LLM Provider APIs"] --> globalState
    end
    
    subgraph "Consumers"
        globalState --> components["UI Components"]
        components --> chatUI["Chat UI"]
        components --> sidebar["Sidebar"]
        components --> settings["Settings"]
    end
```

Sources: [context/context.tsx:1-265](), [components/utility/global-state.tsx:1-331]()

## Implementation Details

The Context Provider is implemented using two main files:

1. **Context Definition** (`context/context.tsx`): Defines the interface and creates the empty context
2. **Provider Implementation** (`components/utility/global-state.tsx`): Implements the actual provider with state variables

### Context Interface

The `ChatbotUIContext` interface in `context/context.tsx` defines the structure of the global state, including all state variables and their setter functions. The context is organized into logical categories for better maintainability.

```mermaid
classDiagram
    class ChatbotUIContext {
        +profileStore: ProfileState
        +itemsStore: ItemsState
        +modelsStore: ModelsState
        +workspaceStore: WorkspaceState
        +presetStore: PresetState
        +assistantStore: AssistantState
        +chatStore: ChatState
        +activeChat: ActiveChatState
        +commandStore: CommandState
        +attachmentsStore: AttachmentsState
        +retrievalStore: RetrievalState
        +toolStore: ToolState
    }
    
    class ProfileState {
        +profile: Tables<"profiles"> | null
        +setProfile()
    }
    
    class ChatState {
        +userInput: string
        +chatMessages: ChatMessage[]
        +chatSettings: ChatSettings
        +selectedChat: Tables<"chats"> | null
        +chatFileItems: Tables<"file_items">[]
        +setUserInput()
        +setChatMessages()
        +setChatSettings()
        +setSelectedChat()
        +setChatFileItems()
    }
    
    class ModelsState {
        +availableHostedModels: LLM[]
        +availableLocalModels: LLM[]
        +availableOpenRouterModels: OpenRouterLLM[]
        +envKeyMap: Record<string, VALID_ENV_KEYS>
    }
    
    ChatbotUIContext --> ProfileState
    ChatbotUIContext --> ChatState
    ChatbotUIContext --> ModelsState
```

Sources: [context/context.tsx:15-139](), [components/utility/global-state.tsx:35-125]()

### Global State Component

The `GlobalState` component in `components/utility/global-state.tsx` implements the actual provider by:

1. Declaring all state variables using React's `useState` hooks
2. Initializing data by fetching from APIs and databases on component mount
3. Providing the state to all child components via the Context Provider

```typescript
// Simplified representation of GlobalState structure
export const GlobalState: FC<GlobalStateProps> = ({ children }) => {
  // PROFILE STORE
  const [profile, setProfile] = useState<Tables<"profiles"> | null>(null)

  // ITEMS STORE
  const [assistants, setAssistants] = useState<Tables<"assistants">[]>([])
  const [collections, setCollections] = useState<Tables<"collections">[]>([])
  // ... more item states ...

  // MODELS STORE
  const [availableHostedModels, setAvailableHostedModels] = useState<LLM[]>([])
  // ... more model states ...

  // ... additional state categories ...

  // Initialization
  useEffect(() => {
    // Fetch initial data
  }, [])

  return (
    <ChatbotUIContext.Provider value={{ /* all state variables and setters */ }}>
      {children}
    </ChatbotUIContext.Provider>
  )
}
```

Sources: [components/utility/global-state.tsx:35-331]()

## State Categories

The context is organized into logical categories, each serving a specific purpose within the application:

| Category | Purpose | Key State Variables |
|----------|---------|---------------------|
| Profile Store | User profile information | `profile` |
| Items Store | Collections of user data items | `assistants`, `chats`, `files`, `folders`, `models`, `presets`, `prompts`, `tools`, `workspaces` |
| Models Store | Available language models | `availableHostedModels`, `availableLocalModels`, `availableOpenRouterModels`, `envKeyMap` |
| Workspace Store | Current workspace data | `selectedWorkspace`, `workspaceImages` |
| Preset Store | Selected preset configuration | `selectedPreset` |
| Assistant Store | Assistant-related data | `selectedAssistant`, `assistantImages`, `openaiAssistants` |
| Passive Chat Store | Current chat state | `userInput`, `chatMessages`, `chatSettings`, `selectedChat`, `chatFileItems` |
| Active Chat Store | Chat generation state | `isGenerating`, `firstTokenReceived`, `abortController` |
| Chat Input Command Store | UI state for command handling | `isPromptPickerOpen`, `slashCommand`, `isFilePickerOpen`, etc. |
| Attachments Store | Chat file attachments | `chatFiles`, `chatImages`, `newMessageFiles`, `newMessageImages` |
| Retrieval Store | Retrieval-based generation settings | `useRetrieval`, `sourceCount` |
| Tool Store | Tool-related state | `selectedTools`, `toolInUse` |

Sources: [context/context.tsx:16-138](), [components/utility/global-state.tsx:38-124]()

## Data Initialization Flow

The Context Provider initializes important data when the component mounts, following this sequence:

```mermaid
flowchart TD
    mountComponent["Mount GlobalState Component"] --> fetchStartingData["fetchStartingData()"]
    fetchStartingData --> getSession["Get Supabase Session"]
    
    getSession --> checkSession{"Session Exists?"}
    checkSession -- Yes --> getProfile["Get User Profile"]
    checkSession -- No --> returnEmpty["Return Empty"]
    
    getProfile --> checkOnboarded{"Has Onboarded?"}
    checkOnboarded -- No --> redirectSetup["Redirect to Setup"]
    checkOnboarded -- Yes --> getWorkspaces["Get User Workspaces"]
    
    getWorkspaces --> loadWorkspaceImages["Load Workspace Images"]
    loadWorkspaceImages --> returnProfile["Return Profile"]
    
    returnProfile --> fetchModels["Fetch Available Models"]
    fetchModels --> fetchHostedModels["Fetch Hosted Models"]
    fetchModels --> checkOpenRouter{"Has OpenRouter API?"}
    checkOpenRouter -- Yes --> fetchOpenRouterModels["Fetch OpenRouter Models"]
    
    fetchModels --> checkOllama{"Has Ollama URL?"}
    checkOllama -- Yes --> fetchOllamaModels["Fetch Ollama Models"]
```

Sources: [components/utility/global-state.tsx:126-153](), [components/utility/global-state.tsx:155-197]()

## Context Provider Usage

Components throughout the application consume the context using React's `useContext` hook. This pattern allows components to access only the state variables they need without prop drilling.

### Example: Workspace Layout

The workspace layout component consumes specific parts of the context to handle workspace initialization:

```mermaid
sequenceDiagram
    participant WorkspaceLayout as "WorkspaceLayout"
    participant Context as "ChatbotUIContext"
    participant DB as "Supabase Database"
    
    WorkspaceLayout->>Context: useContext(ChatbotUIContext)
    WorkspaceLayout->>DB: getWorkspaceById(workspaceId)
    DB-->>WorkspaceLayout: workspace data
    WorkspaceLayout->>Context: setSelectedWorkspace(workspace)
    
    WorkspaceLayout->>DB: getAssistantWorkspacesByWorkspaceId(workspaceId)
    DB-->>WorkspaceLayout: assistants data
    WorkspaceLayout->>Context: setAssistants(assistantData.assistants)
    
    WorkspaceLayout->>DB: getChatsByWorkspaceId(workspaceId)
    DB-->>WorkspaceLayout: chats data
    WorkspaceLayout->>Context: setChats(chats)
    
    Note over WorkspaceLayout,Context: Additional data fetching and context updates...
    
    WorkspaceLayout->>Context: setChatSettings({...})
```

Sources: [app/[locale]/[workspaceid]/layout.tsx:27-176]()

### Example: Workspace Switcher

The workspace switcher component uses context to access the list of workspaces and handle workspace switching:

```typescript
// Simplified snippet from workspace-switcher.tsx
const {
  workspaces,
  workspaceImages,
  selectedWorkspace,
  setSelectedWorkspace,
  setWorkspaces
} = useContext(ChatbotUIContext)

// ... component logic ...
```

Sources: [components/utility/workspace-switcher.tsx:22-229]()

## Context Provider Architecture

The Context Provider sits at the core of the application's state management, connecting to external data sources and providing state to all UI components:

```mermaid
graph TD
    subgraph "Application Root"
        app["App Root"] --> globalState["GlobalState Component"]
        globalState --> appChildren["Application Pages/Routes"]
    end
    
    subgraph "External Data Sources"
        supabase[(Supabase)] --> globalState
        llmAPIs["LLM Provider APIs"] --> globalState
        localStorage["Browser LocalStorage"] -.-> globalState
    end
    
    subgraph "State Management"
        globalState --> contextProvider["ChatbotUIContext.Provider"]
        contextProvider --> stateInit["State Initialization"]
        contextProvider --> stateUpdates["State Update Methods"]
    end
    
    subgraph "Consumer Components"
        appChildren --> workspaceLayout["Workspace Layout"]
        appChildren --> chatUI["Chat UI"]
        appChildren --> sidebar["Sidebar Components"]
        appChildren --> settings["Settings Components"]
        
        workspaceLayout --> useContext1["useContext(ChatbotUIContext)"]
        chatUI --> useContext2["useContext(ChatbotUIContext)"]
        sidebar --> useContext3["useContext(ChatbotUIContext)"]
        settings --> useContext4["useContext(ChatbotUIContext)"]
    end
```

Sources: [components/utility/global-state.tsx:35-331](), [context/context.tsx:141-265](), [app/[locale]/[workspaceid]/layout.tsx:27-183]()

## Conclusion

The Context Provider in Chatbot UI is a comprehensive state management solution that:

1. Centralizes all application state in a single, organized structure
2. Provides a clean API for components to access and update state
3. Handles initialization of data from external sources
4. Organizes state into logical categories for better maintainability

This architecture enables the application to maintain a consistent state across components without complex prop drilling or third-party state management libraries.

Sources: [components/utility/global-state.tsx:1-331](), [context/context.tsx:1-265]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.local.example](.env.local.example)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page documents the environment variables and configuration settings that control the behavior of Chatbot UI. Environment variables are used to configure critical aspects such as database connectivity, API keys for language model providers, and general application settings.

For information about the global context provider and state management, see [Context Provider](#6.1).

## Configuration Overview

Chatbot UI uses environment variables to configure its behavior. These variables are set in different places depending on whether you're running the application locally or in a production environment.

```mermaid
flowchart TD
    subgraph "Environment Configuration Sources"
        envLocal[".env.local file"] 
        sysEnv["System Environment Variables"]
        userSettings["User Settings in Database"]
    end
    
    subgraph "Application Systems"
        dbConfig["Database Connection"]
        authConfig["Authentication"]
        llmProviders["LLM Provider Integrations"]
        accessControl["Access Control"]
        fileHandling["File Processing Systems"]
    end
    
    envLocal --> dbConfig
    envLocal --> authConfig
    envLocal --> llmProviders
    envLocal --> accessControl
    envLocal --> fileHandling
    
    sysEnv --> dbConfig
    sysEnv --> authConfig
    sysEnv --> llmProviders
    
    userSettings --> llmProviders
```

Sources: [.env.local.example:1-36](), [README.md:134-150]()

## Local Environment Setup

For local development, you need to set up a `.env.local` file to configure the application:

1. Copy the example file:
```bash
cp .env.local.example .env.local
```

2. Obtain Supabase configuration values:
```bash
supabase status
```

3. Fill in the values in your `.env.local` file.

The settings in the environment file control various capabilities of the application at runtime.

Sources: [README.md:134-150]()

## Supabase Configuration

Supabase provides the backend infrastructure for database, authentication, and storage. The following environment variables are required for integration:

| Variable | Description | How to Obtain |
|----------|-------------|--------------|
| `NEXT_PUBLIC_SUPABASE_URL` | Public URL for Supabase connection | `supabase status` (API URL) |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Anonymous key for public access | `supabase status` (anon key) |
| `SUPABASE_SERVICE_ROLE_KEY` | Admin service role key | `supabase status` (service_role key) |

```mermaid
flowchart LR
    subgraph "Supabase Environment Variables"
        supabaseUrl["NEXT_PUBLIC_SUPABASE_URL"]
        anonKey["NEXT_PUBLIC_SUPABASE_ANON_KEY"]
        serviceKey["SUPABASE_SERVICE_ROLE_KEY"]
    end
    
    subgraph "Supabase Services"
        database[("Database")]
        auth["Authentication"]
        storage["File Storage"]
    end
    
    supabaseUrl --> database
    supabaseUrl --> auth
    supabaseUrl --> storage
    
    anonKey --> auth
    anonKey --> database
    
    serviceKey --> storage
    serviceKey --> database
```

Sources: [.env.local.example:1-6](), [README.md:91-101](), [README.md:191-228]()

## LLM Provider Configuration

Chatbot UI supports multiple language model providers. API keys can be configured globally in environment variables or individually by users in their profile settings. Global configurations override user settings.

### API Key Environment Variables

| Provider | Environment Variable | Description |
|----------|----------------------|-------------|
| OpenAI | `OPENAI_API_KEY` | API key for OpenAI models |
| Anthropic | `ANTHROPIC_API_KEY` | API key for Claude models |
| Google | `GOOGLE_GEMINI_API_KEY` | API key for Gemini models |
| Mistral | `MISTRAL_API_KEY` | API key for Mistral models |
| Groq | `GROQ_API_KEY` | API key for Groq models |
| Perplexity | `PERPLEXITY_API_KEY` | API key for Perplexity models |
| OpenRouter | `OPENROUTER_API_KEY` | API key for OpenRouter |

### Azure OpenAI Configuration

Azure OpenAI requires additional configuration variables:

| Variable | Description |
|----------|-------------|
| `AZURE_OPENAI_API_KEY` | API key for Azure OpenAI |
| `AZURE_OPENAI_ENDPOINT` | Endpoint URL |
| `AZURE_GPT_35_TURBO_NAME` | GPT-3.5 deployment name |
| `AZURE_GPT_45_VISION_NAME` | GPT-4 Vision deployment name |
| `AZURE_GPT_45_TURBO_NAME` | GPT-4 Turbo deployment name |
| `AZURE_EMBEDDINGS_NAME` | Embeddings model deployment name |

```mermaid
flowchart TD
    subgraph "LLM Configuration System"
        envVars["Environment Variables"]
        userConfig["User Profile Settings"]
        apiHandlers["API Route Handlers"]
    end
    
    subgraph "API Endpoints"
        openaiAPI["/api/chat/openai"]
        anthropicAPI["/api/chat/anthropic"] 
        azureAPI["/api/chat/azure"]
        mistralAPI["/api/chat/mistral"]
        groqAPI["/api/chat/groq"]
        perplexityAPI["/api/chat/perplexity"]
        openRouterAPI["/api/chat/openrouter"]
        ollamaAPI["/api/chat/ollama"]
    end
    
    envVars -->|"Override"| userConfig
    userConfig --> apiHandlers
    apiHandlers --> openaiAPI
    apiHandlers --> anthropicAPI
    apiHandlers --> azureAPI
    apiHandlers --> mistralAPI
    apiHandlers --> groqAPI
    apiHandlers --> perplexityAPI
    apiHandlers --> openRouterAPI
    apiHandlers --> ollamaAPI
```

Sources: [.env.local.example:11-30](), [README.md:273-281]()

## Local Model Configuration

Ollama is supported for running models locally without an external API.

| Variable | Description | Default Value |
|----------|-------------|---------------|
| `NEXT_PUBLIC_OLLAMA_URL` | URL for Ollama API | http://localhost:11434 |

Sources: [.env.local.example:8-9](), [README.md:163-165]()

## General Configuration

### Access Control

You can restrict application access based on email:

| Variable | Description | Default |
|----------|-------------|---------|
| `EMAIL_DOMAIN_WHITELIST` | Comma-separated allowed domains | All allowed |
| `EMAIL_WHITELIST` | Comma-separated allowed emails | All allowed |

### File Upload Limits

| Variable | Description | Default |
|----------|-------------|---------|
| `NEXT_PUBLIC_USER_FILE_SIZE_LIMIT` | Maximum file size in bytes | 10485760 (10MB) |

Sources: [.env.local.example:31-36]()

## Configuration Flow and Precedence

The system follows a specific precedence order when determining which configuration values to use:

```mermaid
flowchart TD
    start["Application Startup"] --> loadEnv["Load Environment Variables"]
    loadEnv --> checkGlobalAPI{"Global API Keys Set?"}
    
    checkGlobalAPI -->|"Yes"| useGlobal["Use Global API Keys for All Users"]
    checkGlobalAPI -->|"No"| checkUserConfig{"User Configured Keys?"}
    
    checkUserConfig -->|"Yes"| useUserConfig["Use User's API Keys"] 
    checkUserConfig -->|"No"| disableProvider["Provider Features Disabled"]
    
    subgraph "Environment Variable Effects"
        emailConfig["EMAIL_WHITELIST/EMAIL_DOMAIN_WHITELIST"] --> authCheck["Authentication Check"]
        fileLimit["NEXT_PUBLIC_USER_FILE_SIZE_LIMIT"] --> uploadHandler["File Upload Handler"]
    end
```

Sources: [README.md:151-152](), [README.md:273-281]()

## Production Configuration

When deploying to production (e.g., Vercel), you need to:

1. Configure the same environment variables in your hosting platform.
2. Set up your database using the provided migration scripts.

For Vercel deployment, add the environment variables in the project settings.

Sources: [README.md:179-283]()

## Configuration Relationship to Database

The SQL setup in migration files also requires configuration parameters:

```mermaid
flowchart LR
    subgraph "Migration Configuration"
        projectUrl["project_url"]
        serviceRoleKey["service_role_key"]
    end
    
    subgraph "Environment Variables" 
        NEXT_PUBLIC_SUPABASE_URL
        SUPABASE_SERVICE_ROLE_KEY
    end
    
    NEXT_PUBLIC_SUPABASE_URL -->|"Used as"| projectUrl
    SUPABASE_SERVICE_ROLE_KEY -->|"Used as"| serviceRoleKey
    
    subgraph "Migration File"
        storageFunction["Storage File Management Functions"]
    end
    
    projectUrl --> storageFunction
    serviceRoleKey --> storageFunction
```

Sources: [README.md:154-159](), [README.md:229-256]()

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Authentication errors | Check Supabase URL and anon key |
| API provider not working | Verify API key is correctly set |
| File upload errors | Check storage configuration and file size limit |
| Incorrect API URL in migration | Ensure project_url is correctly set in the migration file |

Sources: [README.md:154-159](), [README.md:273-281]()
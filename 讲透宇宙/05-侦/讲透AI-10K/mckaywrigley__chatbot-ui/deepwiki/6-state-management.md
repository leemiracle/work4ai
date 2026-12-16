<!-- source: DeepWiki mcp.deepwiki.com · repo mckaywrigley/chatbot-ui · page 6 State Management · fetched 2026-11-19 -->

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


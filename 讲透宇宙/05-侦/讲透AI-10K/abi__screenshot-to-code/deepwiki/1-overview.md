<!-- source: DeepWiki mcp.deepwiki.com · repo abi/screenshot-to-code · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/main.py](backend/main.py)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/constants.ts](frontend/src/constants.ts)
- [frontend/src/generateCode.ts](frontend/src/generateCode.ts)
- [frontend/src/lib/stacks.ts](frontend/src/lib/stacks.ts)
- [frontend/src/types.ts](frontend/src/types.ts)

</details>



This document provides an introduction to the Screenshot-to-Code application, an AI-powered tool that converts screenshot mockups, Figma designs, and even screen recordings into functional code using various AI models. For more detailed information about specific subsystems, refer to the [System Architecture](#2) page.

## Purpose and Scope

Screenshot-to-Code serves as a bridge between visual designs and working code implementations by leveraging AI models to analyze images and generate corresponding code in various technology stacks. This wiki page covers:

- The high-level system architecture
- Core components and their interactions 
- User workflow and code generation process
- Supported AI models and technology stacks

Sources: [README.md:1-38](), [frontend/src/App.tsx:1-40]()

## System Architecture Overview

The application consists of two main components:

1. **Frontend**: A React-based user interface that handles user interactions, displays generated code, and manages application state
2. **Backend**: A FastAPI service that processes requests, interacts with AI models, and streams generated code back to the frontend

```mermaid
graph TD
    User(["User"]) -->|"Uploads screenshot/URL"| Frontend["React Frontend"]
    Frontend -->|"WebSocket connection"| Backend["FastAPI Backend"]
    Backend -->|"API calls"| LLM["AI Models"]
    LLM -->|"Generated code"| Backend
    Backend -->|"Stream response"| Frontend
    Frontend -->|"Display result"| User
    
    subgraph "AI Models"
        LLM --> OpenAI["OpenAI GPT-4o"]
        LLM --> Claude["Anthropic Claude"]
        LLM --> Gemini["Google Gemini"]
    end
    
    subgraph "Technology Stacks"
        TechStacks["Supported Stacks"] --> HTML_TW["HTML + Tailwind"]
        TechStacks --> HTML_CSS["HTML + CSS"]
        TechStacks --> React_TW["React + Tailwind"]
        TechStacks --> Vue_TW["Vue + Tailwind"]
        TechStacks --> Bootstrap["Bootstrap"]
        TechStacks --> Ionic_TW["Ionic + Tailwind"]
        TechStacks --> SVG["SVG"]
    end
```

Sources: [README.md:10-17](), [frontend/src/lib/stacks.ts:1-11](), [backend/llm.py:19-34]()

## User Workflow

The typical user workflow follows these steps:

1. **Input Acquisition**: User uploads a screenshot, provides a URL, or records a screen capture
2. **Configuration**: User selects desired technology stack and AI model
3. **Code Generation**: The system processes the input and generates code
4. **Preview and Edit**: User views the generated code, makes updates via natural language commands, and iterates as needed

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "React Frontend"
    participant Backend as "FastAPI WebSocket"
    participant AI as "AI Model (GPT/Claude)"
    
    User->>Frontend: Upload screenshot/URL
    Frontend->>Backend: Open WebSocket connection
    Backend->>Frontend: Connection established
    
    Frontend->>Backend: Send image & config
    Backend->>Backend: Create prompt
    Backend->>AI: Request code generation
    
    AI-->>Backend: Stream code chunks
    Backend-->>Frontend: Stream code chunks
    Note over Frontend: Display real-time progress
    
    Backend->>Frontend: Code generation complete
    Frontend->>User: Display code in preview pane
    
    opt User wants updates
        User->>Frontend: Enter update instruction
        Frontend->>Backend: Send update instruction
        Backend->>AI: Request code update
        AI-->>Backend: Stream updated code
        Backend-->>Frontend: Stream updated code
        Frontend->>User: Display updated code
    end
```

Sources: [frontend/src/App.tsx:168-229](), [backend/routes/generate_code.py:159-437]()

## Core Application Components

The application consists of several key components working together:

### Application State Management

The system uses a finite state machine approach with three main states:

```mermaid
graph LR
    INITIAL["AppState.INITIAL"] -->|"Upload image/URL"| CODING["AppState.CODING"]
    CODING -->|"Generation complete"| CODE_READY["AppState.CODE_READY"]
    CODE_READY -->|"Update instruction"| CODING
    CODE_READY -->|"Reset"| INITIAL
```

These states determine what UI is shown and what operations are available:
- **INITIAL**: Shows input options (upload image, enter URL, import code)
- **CODING**: Displays generation progress with status updates
- **CODE_READY**: Shows the generated code with preview and editing capabilities

Sources: [frontend/src/types.ts:22-26](), [frontend/src/App.tsx:55-57](), [frontend/src/App.tsx:380-390]()

### Frontend Structure

The frontend is organized around these application states and utilizes Zustand for state management:

```mermaid
graph TD
    App["App Component"] --> AppStore["useAppStore"]
    App --> ProjectStore["useProjectStore"]
    
    AppStore -->|"Manages"| AppState["Application State"]
    AppStore -->|"Manages"| UpdateInstruction["Update Instructions"]
    
    ProjectStore -->|"Manages"| InputMode["Input Mode"]
    ProjectStore -->|"Manages"| ReferenceImages["Reference Images"]
    ProjectStore -->|"Manages"| CommitHistory["Commit History/Versions"]
    
    subgraph "UI Components"
        StartPane["StartPane"] -->|"For AppState.INITIAL"| ImageUploader["Image Upload"]
        StartPane -->|"For AppState.INITIAL"| CodeImporter["Code Import"]
        
        PreviewPane["PreviewPane"] -->|"For AppState.CODING/CODE_READY"| CodePreview["Code Preview"]
        PreviewPane -->|"For AppState.CODING/CODE_READY"| ExecutionConsole["Status Console"]
    end
    
    Sidebar["Sidebar"] -->|"Provides"| UpdateInterface["Update Instructions"]
    Sidebar -->|"Provides"| HistoryView["Version History"]
```

Sources: [frontend/src/App.tsx:17-18](), [frontend/src/App.tsx:27-56](), [frontend/src/App.tsx:380-390]()

### Backend API Structure

The backend serves the API endpoints needed for code generation:

```mermaid
graph TD
    FastAPI["FastAPI Application"] --> WSRouter["WebSocket Router"]
    WSRouter --> GenerateCodeWS["/generate-code WebSocket"]
    
    GenerateCodeWS --> ExtractParams["extract_params()"]
    GenerateCodeWS --> CreatePrompt["create_prompt()"]
    GenerateCodeWS --> CodeGeneration["LLM Integration"]
    GenerateCodeWS --> ImageGeneration["Image Generation"]
    
    CodeGeneration --> OpenAI["stream_openai_response()"]
    CodeGeneration --> Claude["stream_claude_response()"]
    CodeGeneration --> Gemini["stream_gemini_response()"]
    
    OpenAI --> TokenStreaming["Stream code chunks"]
    Claude --> TokenStreaming
    Gemini --> TokenStreaming
```

Sources: [backend/routes/generate_code.py:38-159](), [backend/llm.py:42-309]()

## Supported Technologies

### AI Models

The system supports multiple AI models for code generation:

| Model | Provider | Notes |
|-------|----------|-------|
| GPT-4o | OpenAI | Recommended model |
| Claude 3.7 Sonnet | Anthropic | Best model according to documentation |
| Claude 3.5 Sonnet | Anthropic | Alternative model |
| Gemini | Google | Alternative model |

Sources: [README.md:19-23](), [backend/llm.py:19-34]()

### Technology Stacks

The application can generate code in various technology stacks:

| Stack | Components | Production Ready |
|-------|------------|------------------|
| HTML + Tailwind | HTML, Tailwind CSS | Yes |
| HTML + CSS | HTML, CSS | Yes |
| React + Tailwind | React, Tailwind CSS | Yes |
| Bootstrap | Bootstrap | Yes |
| Vue + Tailwind | Vue, Tailwind CSS | Beta |
| Ionic + Tailwind | Ionic, Tailwind CSS | Beta |
| SVG | SVG | Beta |

Sources: [README.md:9-17](), [frontend/src/lib/stacks.ts:1-23](), [backend/prompts/types.py:14-22]()

## Code Generation Process

The code generation workflow involves multiple steps:

```mermaid
graph TD
    subgraph "Frontend"
        StartInput["User Input (image/URL)"]
        ConfigSelection["Stack & Model Selection"]
        ResultPreview["Code Preview"]
        UpdateInstructions["Update Instructions"]
    end
    
    subgraph "Backend"
        WebSocketHandler["WebSocket Handler"]
        PromptCreation["Prompt Creation"]
        LLMSelection["LLM Selection & API Calls"]
        ImageProcessor["Image Processing"]
        ResponseStreaming["Response Streaming"]
    end
    
    subgraph "AI Services"
        AI["AI Model"]
        ImageGen["DALL-E/Flux Image Generation"]
    end
    
    StartInput --> WebSocketHandler
    ConfigSelection --> WebSocketHandler
    WebSocketHandler --> PromptCreation
    PromptCreation --> LLMSelection
    LLMSelection --> AI
    AI --> ResponseStreaming
    ResponseStreaming --> ResultPreview
    
    UpdateInstructions --> WebSocketHandler
    
    ResultPreview --> ImageProcessor
    ImageProcessor --> ImageGen
    ImageGen --> ResultPreview
```

Key steps in the process:
1. The frontend sends the image and configuration via WebSocket
2. The backend creates a prompt based on the selected stack and input
3. The prompt is sent to the appropriate AI model
4. Generated code is streamed back to the frontend in real-time
5. If image generation is enabled, placeholders are replaced with AI-generated images
6. The final code is displayed in the preview pane

Sources: [frontend/src/App.tsx:168-229](), [backend/routes/generate_code.py:41-74](), [backend/routes/generate_code.py:409-436]()

## Versioning System

The application incorporates a versioning system to track changes to the generated code:

```mermaid
graph LR
    subgraph "Commit Structure"
        Commit["Commit"] --> Hash["hash: unique identifier"]
        Commit --> Type["type: ai_create/ai_edit/code_create"]
        Commit --> ParentHash["parentHash: reference to parent"]
        Commit --> Variants["variants: code versions"]
        Commit --> Inputs["inputs: generation inputs"]
    end
    
    InitialCommit["Initial Commit"] --> UpdateCommit1["Update Commit 1"]
    UpdateCommit1 --> UpdateCommit2["Update Commit 2"]
    
    HEAD["HEAD pointer"] -->|"Points to"| UpdateCommit2
```

This versioning system allows users to:
- Track changes between versions
- Revert to previous versions
- Generate variations of the same design
- Maintain a history of user instructions

Sources: [frontend/src/App.tsx:37-44](), [frontend/src/App.tsx:178-204]()

## Deployment Options

The application can be deployed in multiple ways:

1. **Hosted Version**: Available at screenshottocode.com (paid service)
2. **Local Development**: Run with local backend and frontend for development
3. **Docker Deployment**: Containerized deployment using Docker Compose

Sources: [README.md:35-37](), [README.md:39-78](), [README.md:80-90]()

---


# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/poetry.lock](backend/poetry.lock)
- [backend/pyproject.toml](backend/pyproject.toml)
- [frontend/package.json](frontend/package.json)
- [frontend/src/lib/stacks.ts](frontend/src/lib/stacks.ts)
- [frontend/vite.config.ts](frontend/vite.config.ts)
- [frontend/yarn.lock](frontend/yarn.lock)

</details>



This page provides instructions for setting up and running the screenshot-to-code application on your local machine or via Docker. It covers prerequisites, installation steps for both frontend and backend components, environment configuration, and verification procedures.

For information about the system's overall architecture and how components interact, see [System Architecture](#3). For development-specific setup including testing and advanced configuration, see [Development Setup](#7.1).

## Prerequisites

Before setting up the application, ensure you have the following:

### Required Tools

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Python | 3.10+ | Backend runtime |
| Poetry | Latest | Python dependency management |
| Node.js | 14.18.0+ | Frontend runtime |
| Yarn | Latest | Frontend dependency management |

### API Keys

The application requires at least one AI provider API key:

| Provider | Required | Purpose |
|----------|----------|---------|
| OpenAI | Recommended | Access to GPT-4o, GPT-4 Turbo models |
| Anthropic | Optional | Access to Claude 3.7 Sonnet, Claude 4.5 models |
| Google GenAI | Optional | Access to Gemini 2.0 Flash models |

**Sources:** [README.md:41-46](), [backend/pyproject.toml:9-26]()

---

## Local Installation

### Backend Setup

The backend uses FastAPI with Python and is managed through Poetry for reproducible builds.

#### Installation Steps

```bash
# Navigate to backend directory
cd backend

# Create environment file with API keys
echo "OPENAI_API_KEY=sk-your-key" > .env
echo "ANTHROPIC_API_KEY=your-key" >> .env

# Install Poetry if not already installed
pip install --upgrade poetry

# Install dependencies
poetry install

# Activate virtual environment
poetry shell

# Start the FastAPI server
poetry run uvicorn main:app --reload --port 7001
```

The backend server will start on `http://localhost:7001` with hot-reload enabled.

**Sources:** [README.md:48-57](), [backend/pyproject.toml:1-36]()

#### Backend Configuration Options

The backend accepts several environment variables in the `.env` file:

| Variable | Purpose | Default |
|----------|---------|---------|
| `OPENAI_API_KEY` | OpenAI authentication | None |
| `ANTHROPIC_API_KEY` | Anthropic authentication | None |
| `OPENAI_BASE_URL` | Custom OpenAI proxy URL | Official API |
| `MOCK` | Use pre-recorded responses | `false` |

**Sources:** [README.md:74-77](), [README.md:94-95]()

---

### Frontend Setup

The frontend uses React with Vite for fast development and builds, TypeScript for type safety, and Yarn for package management.

#### Installation Steps

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
yarn

# Start development server
yarn dev
```

The frontend development server will start on `http://localhost:5173` with hot module replacement (HMR) enabled.

**Sources:** [README.md:61-67](), [frontend/package.json:6-7]()

#### Frontend Port Configuration

If you need to run the backend on a different port, update the WebSocket and HTTP backend URLs:

1. Create or modify `frontend/.env.local`
2. Set the following variables:
   - `VITE_WS_BACKEND_URL` - WebSocket endpoint (default: `ws://localhost:7001`)
   - `VITE_HTTP_BACKEND_URL` - HTTP endpoint (default: `http://localhost:7001`)

**Sources:** [README.md:71](), [frontend/vite.config.ts:8-9]()

---

## Development Topology

```mermaid
graph TB
    subgraph "Local Development Environment"
        Browser["Browser<br/>http://localhost:5173"]
        
        subgraph "Frontend Process"
            Vite["Vite Dev Server<br/>Port 5173<br/>yarn dev"]
            React["React App<br/>src/"]
        end
        
        subgraph "Backend Process"
            Uvicorn["Uvicorn Server<br/>Port 7001<br/>uvicorn main:app"]
            FastAPI["FastAPI App<br/>backend/main.py"]
        end
        
        subgraph "Configuration Files"
            FrontendEnv[".env.local<br/>VITE_*_BACKEND_URL"]
            BackendEnv["backend/.env<br/>API Keys"]
            PyProject["pyproject.toml<br/>Dependencies"]
            PackageJSON["package.json<br/>Dependencies"]
        end
    end
    
    Browser -->|"HTTP GET /"| Vite
    Vite --> React
    React -->|"WebSocket /generate-code"| Uvicorn
    React -->|"HTTP REST /models, /evals"| Uvicorn
    Uvicorn --> FastAPI
    
    FrontendEnv -.->|"Configures"| React
    BackendEnv -.->|"Configures"| FastAPI
    PyProject -.->|"poetry install"| Uvicorn
    PackageJSON -.->|"yarn install"| Vite
    
    style Vite fill:#f9f9f9
    style Uvicorn fill:#f9f9f9
```

**Sources:** [README.md:39-77](), [frontend/vite.config.ts:1-33](), [backend/pyproject.toml:1-36]()

---

## Docker Installation

For simplified setup without managing individual dependencies, use Docker Compose.

### Prerequisites

- Docker installed and running
- Docker Compose installed

### Setup Steps

```bash
# From the repository root directory
# Create environment file with API key
echo "OPENAI_API_KEY=sk-your-key" > .env

# Build and start containers
docker-compose up -d --build
```

The application will be available at `http://localhost:5173`.

**Note:** File changes will not trigger automatic rebuilds in Docker mode. This setup is intended for running the application, not active development.

**Sources:** [README.md:79-88]()

---

## Verification

After completing either local or Docker installation, verify the setup:

### Backend Health Check

```bash
# Check if backend is running
curl http://localhost:7001/docs
```

This should return the FastAPI automatic documentation page (Swagger UI).

### Frontend Access

1. Open browser to `http://localhost:5173`
2. You should see the screenshot-to-code application interface
3. The settings dialog (gear icon) should show your configuration options

### End-to-End Test

1. Upload a test screenshot or enter text description
2. Select a generation stack (e.g., HTML + Tailwind)
3. Select an AI model
4. Click generate
5. Observe streaming code generation in the preview pane

If code generation fails, check:
- Backend logs for API key errors
- Browser console for WebSocket connection errors
- Network tab for failed HTTP requests

**Sources:** [README.md:69]()

---

## Configuration Files Reference

```mermaid
graph LR
    subgraph "Repository Root"
        RootEnv[".env<br/>Docker API keys"]
    end
    
    subgraph "Backend Directory"
        BackendEnv["backend/.env<br/>Local API keys"]
        PyProject["backend/pyproject.toml<br/>Python dependencies<br/>Version: 0.1.0"]
        PoetryLock["backend/poetry.lock<br/>Locked versions"]
    end
    
    subgraph "Frontend Directory"
        FrontendEnv["frontend/.env.local<br/>Backend URLs<br/>(optional)"]
        PackageJSON["frontend/package.json<br/>Node dependencies<br/>Version: 0.0.0"]
        YarnLock["frontend/yarn.lock<br/>Locked versions"]
        ViteConfig["frontend/vite.config.ts<br/>Build configuration"]
    end
    
    RootEnv -->|"Used by"| DockerCompose["docker-compose.yml"]
    BackendEnv -->|"Loaded by"| MainPy["backend/main.py"]
    PyProject -->|"poetry install"| PoetryLock
    PackageJSON -->|"yarn install"| YarnLock
    ViteConfig -->|"Imports"| FrontendEnv
```

**Sources:** [README.md:48-88](), [frontend/package.json:1-80](), [backend/pyproject.toml:1-36](), [frontend/vite.config.ts:1-33]()

---

## Mock Mode (Development)

For testing without consuming API credits, run the backend in mock mode:

```bash
# From backend directory
MOCK=true poetry run uvicorn main:app --reload --port 7001
```

In mock mode, the backend streams a pre-recorded response instead of calling actual LLM APIs. This is useful for:
- Frontend development without API costs
- Testing UI behavior with predictable responses
- Debugging WebSocket streaming logic

**Sources:** [README.md:74-77]()

---

## Supported Technology Stacks

The application can generate code in multiple technology stacks:

| Stack | Components | Status |
|-------|------------|--------|
| HTML + Tailwind | HTML, Tailwind CSS | Stable |
| HTML + CSS | HTML, vanilla CSS | Stable |
| React + Tailwind | React, Tailwind CSS | Stable |
| Bootstrap | Bootstrap framework | Stable |
| Vue + Tailwind | Vue, Tailwind CSS | Beta |
| Ionic + Tailwind | Ionic, Tailwind CSS | Beta |
| SVG | Scalable Vector Graphics | Beta |

**Sources:** [README.md:7-15](), [frontend/src/lib/stacks.ts:1-24]()

---

## Troubleshooting

### Common Issues

**"Cannot connect to backend"**
- Verify backend is running on port 7001
- Check `VITE_WS_BACKEND_URL` in frontend configuration
- Ensure no firewall blocking WebSocket connections

**"API key error"**
- Confirm `.env` file exists in backend directory
- Verify API key format (OpenAI keys start with `sk-`)
- Check backend logs for authentication errors

**"Poetry command not found"**
- Install Poetry: `pip install --upgrade poetry`
- Add Poetry to PATH or use full path to executable

**"Port already in use"**
- Change backend port: `--port 7002` in uvicorn command
- Update `VITE_WS_BACKEND_URL` and `VITE_HTTP_BACKEND_URL` accordingly

**"UTF-8 encoding errors on Windows"**
- Open `.env` file in Notepad++
- Navigate to Encoding → Select UTF-8
- Save and restart backend

**Sources:** [README.md:90-98]()

---

## Next Steps

After successfully setting up the application:

1. **Explore the UI**: Familiarize yourself with the interface components described in [Core UI Components](#4.2)
2. **Understand code generation**: Learn how the [Code Generation Workflow](#4.5) processes your inputs
3. **Try different models**: Compare output quality across [LLM providers](#5.2)
4. **Run evaluations**: Use the [Evaluation System](#6) to benchmark model performance
5. **Contribute**: Review [Development Setup](#7.1) for advanced development configuration

**Sources:** README.md file structure

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/llm.py](backend/llm.py)
- [backend/main.py](backend/main.py)
- [backend/routes/generate_code.py](backend/routes/generate_code.py)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/constants.ts](frontend/src/constants.ts)
- [frontend/src/generateCode.ts](frontend/src/generateCode.ts)
- [frontend/src/lib/stacks.ts](frontend/src/lib/stacks.ts)
- [frontend/src/types.ts](frontend/src/types.ts)

</details>



## Purpose and Scope

This document describes the high-level architecture of the screenshot-to-code system, including the overall system design, component interactions, and data flow patterns. It covers the three-tier architecture, communication protocols, and core architectural patterns used throughout the codebase.

For detailed information about frontend-backend communication protocols, see [Frontend-Backend Communication](#3.1). For specific technology choices and dependencies, see [Technology Stack](#3.2). For implementation details of frontend components, see [Frontend Architecture](#4). For backend implementation details, see [Backend Architecture](#5).

---

## System Overview

The screenshot-to-code application follows a three-tier architecture that separates presentation logic, application orchestration, and AI processing into distinct layers.

### Three-Tier Architecture

```mermaid
graph TB
    subgraph "Presentation Layer"
        Browser["Browser"]
        Vite["Vite Dev Server<br/>Port 5173"]
        AppTsx["App.tsx<br/>Main Component"]
        useAppStore["useAppStore<br/>UI State"]
        useProjectStore["useProjectStore<br/>Project State"]
    end
    
    subgraph "Application Layer"
        MainPy["main.py<br/>FastAPI Entry"]
        GenerateCodeRouter["generate_code.router<br/>WebSocket Endpoint"]
        EvalRouter["evals.router<br/>REST Endpoints"]
        Pipeline["Pipeline<br/>Middleware Chain"]
        WebSocketCommunicator["WebSocketCommunicator"]
    end
    
    subgraph "AI/LLM Layer"
        stream_openai["stream_openai_response"]
        stream_claude["stream_claude_response"]
        stream_gemini["stream_gemini_response"]
        OpenAIAPI["OpenAI API"]
        AnthropicAPI["Anthropic API"]
        GeminiAPI["Google GenAI API"]
    end
    
    subgraph "Storage"
        LocalStorage["Browser LocalStorage<br/>Settings"]
        FileSystem["Backend Filesystem<br/>evals/outputs/"]
    end
    
    Browser --> Vite
    Vite --> AppTsx
    AppTsx --> useAppStore
    AppTsx --> useProjectStore
    AppTsx --> LocalStorage
    
    AppTsx -->|"WebSocket /generate-code"| GenerateCodeRouter
    AppTsx -->|"REST /evals, /models"| EvalRouter
    
    GenerateCodeRouter --> Pipeline
    Pipeline --> WebSocketCommunicator
    Pipeline --> stream_openai
    Pipeline --> stream_claude
    Pipeline --> stream_gemini
    
    stream_openai --> OpenAIAPI
    stream_claude --> AnthropicAPI
    stream_gemini --> GeminiAPI
    
    EvalRouter --> FileSystem
```

**Sources:** [backend/main.py:1-27](), [frontend/src/App.tsx:1-426](), [backend/routes/generate_code.py:1-958]()

---

## Component Responsibilities

### Presentation Layer Components

| Component | File | Responsibility |
|-----------|------|----------------|
| `App.tsx` | [frontend/src/App.tsx:27-426]() | Root orchestrator, manages code generation lifecycle |
| `useAppStore` | [frontend/src/store/app-store.ts]() | UI state (AppState, editing mode) |
| `useProjectStore` | [frontend/src/store/project-store.ts]() | Project data (commits, variants, history) |
| `generateCode()` | [frontend/src/generateCode.ts:38-94]() | WebSocket client initialization |
| `LocalStorage` | [frontend/src/hooks/usePersistedState.ts]() | Settings persistence |

**Sources:** [frontend/src/App.tsx:1-426](), [frontend/src/types.ts:1-48](), [frontend/src/generateCode.ts:1-95]()

### Application Layer Components

| Component | File | Responsibility |
|-----------|------|----------------|
| `FastAPI` app | [backend/main.py:11-27]() | HTTP server and CORS configuration |
| `generate_code.router` | [backend/routes/generate_code.py:68]() | WebSocket endpoint routing |
| `Pipeline` | [backend/routes/generate_code.py:116-151]() | Middleware chain execution |
| `WebSocketCommunicator` | [backend/routes/generate_code.py:154-206]() | WebSocket message handling |
| Middleware classes | [backend/routes/generate_code.py:781-942]() | Request processing stages |

**Sources:** [backend/main.py:1-27](), [backend/routes/generate_code.py:1-958]()

### AI/LLM Layer Components

| Component | File | Responsibility |
|-----------|------|----------------|
| `Llm` enum | [backend/llm.py:6-29]() | Model version definitions |
| `stream_openai_response()` | [backend/models.py]() | OpenAI streaming integration |
| `stream_claude_response()` | [backend/models.py]() | Anthropic streaming integration |
| `stream_gemini_response()` | [backend/models.py]() | Google GenAI streaming integration |
| `ModelSelectionStage` | [backend/routes/generate_code.py:313-401]() | Model variant selection logic |

**Sources:** [backend/llm.py:1-71](), [backend/routes/generate_code.py:313-401]()

---

## Data Flow Architecture

### Code Generation Request Flow

```mermaid
sequenceDiagram
    participant User
    participant AppTsx as "App.tsx"
    participant generateCode as "generateCode()"
    participant WebSocket as "WebSocket<br/>/generate-code"
    participant Pipeline as "Pipeline"
    participant ParameterExtractionMiddleware as "ParameterExtractionMiddleware"
    participant ModelSelectionStage as "ModelSelectionStage"
    participant ParallelGenerationStage as "ParallelGenerationStage"
    participant useProjectStore as "useProjectStore"
    
    User->>AppTsx: "Upload image or enter text"
    AppTsx->>AppTsx: "doCreate() or doCreateFromText()"
    AppTsx->>useProjectStore: "createCommit(), addCommit()"
    AppTsx->>generateCode: "generateCode(wsRef, params, callbacks)"
    
    generateCode->>WebSocket: "new WebSocket(WS_BACKEND_URL)"
    WebSocket->>Pipeline: "execute(websocket)"
    
    Pipeline->>ParameterExtractionMiddleware: "process()"
    ParameterExtractionMiddleware->>ParameterExtractionMiddleware: "extract_and_validate(params)"
    
    Pipeline->>ModelSelectionStage: "select_models()"
    ModelSelectionStage->>Pipeline: "List[Llm]"
    
    Pipeline->>WebSocket: "variantCount message"
    WebSocket->>generateCode: "onVariantCount(count)"
    generateCode->>AppTsx: "callback"
    AppTsx->>useProjectStore: "resizeVariants()"
    
    Pipeline->>ParallelGenerationStage: "process_variants()"
    
    loop "For each variant (parallel)"
        ParallelGenerationStage->>WebSocket: "chunk messages"
        WebSocket->>generateCode: "onChange callback"
        generateCode->>AppTsx: "callback"
        AppTsx->>useProjectStore: "appendCommitCode()"
    end
    
    ParallelGenerationStage->>WebSocket: "variantComplete messages"
    WebSocket->>generateCode: "onVariantComplete"
    generateCode->>AppTsx: "callback"
    AppTsx->>useProjectStore: "updateVariantStatus('complete')"
    
    Pipeline->>WebSocket: "close connection"
    WebSocket->>generateCode: "onComplete"
    generateCode->>AppTsx: "callback"
    AppTsx->>AppTsx: "setAppState(CODE_READY)"
```

**Sources:** [frontend/src/App.tsx:170-238](), [frontend/src/generateCode.ts:38-94](), [backend/routes/generate_code.py:116-151]()

---

## Backend Pipeline Architecture

The backend uses a middleware pattern for processing WebSocket requests. The pipeline executes a chain of middleware components, each responsible for a specific aspect of request processing.

### Pipeline Middleware Chain

```mermaid
graph LR
    WebSocket["WebSocket<br/>Connection"] --> WSSetup["WebSocketSetupMiddleware<br/>line 781"]
    WSSetup --> ParamExtract["ParameterExtractionMiddleware<br/>line 798"]
    ParamExtract --> StatusBroadcast["StatusBroadcastMiddleware<br/>line 822"]
    StatusBroadcast --> PromptCreate["PromptCreationMiddleware<br/>line 837"]
    PromptCreate --> CodeGen["CodeGenerationMiddleware<br/>line 854"]
    CodeGen --> PostProcess["PostProcessingMiddleware<br/>line 931"]
    
    CodeGen --> Mock["MockResponseStage<br/>line 435"]
    CodeGen --> Video["VideoGenerationStage<br/>line 465"]
    CodeGen --> ModelSelect["ModelSelectionStage<br/>line 313"]
    ModelSelect --> ParallelGen["ParallelGenerationStage<br/>line 537"]
```

**Sources:** [backend/routes/generate_code.py:781-942](), [backend/routes/generate_code.py:945-958]()

### Pipeline Context Object

The `PipelineContext` dataclass carries state through the middleware chain:

| Field | Type | Purpose |
|-------|------|---------|
| `websocket` | `WebSocket` | WebSocket connection |
| `ws_comm` | `WebSocketCommunicator` | Message sending interface |
| `params` | `Dict[str, str]` | Raw request parameters |
| `extracted_params` | `ExtractedParams` | Validated parameters |
| `prompt_messages` | `List[ChatCompletionMessageParam]` | Assembled prompts |
| `image_cache` | `Dict[str, str]` | Base64 image data |
| `variant_models` | `List[Llm]` | Selected LLM models |
| `variant_completions` | `Dict[int, str]` | Generated code by variant |

**Sources:** [backend/routes/generate_code.py:79-103]()

---

## State Management Architecture

### Frontend State Stores

The frontend uses Zustand for state management with two primary stores:

```mermaid
graph TB
    subgraph "useAppStore"
        appState["appState: AppState<br/>INITIAL/CODING/CODE_READY"]
        updateInstruction["updateInstruction: string"]
        updateImages["updateImages: string[]"]
        inSelectAndEditMode["inSelectAndEditMode: boolean"]
    end
    
    subgraph "useProjectStore"
        commits["commits: Record<CommitHash, Commit>"]
        head["head: CommitHash | null"]
        inputMode["inputMode: 'image'|'video'|'text'"]
        referenceImages["referenceImages: string[]"]
        executionConsoles["executionConsoles: string[][]"]
    end
    
    subgraph "LocalStorage (usePersistedState)"
        settings["Settings<br/>API keys, theme, stack, model"]
    end
    
    AppTsx["App.tsx"] --> appState
    AppTsx --> updateInstruction
    AppTsx --> commits
    AppTsx --> head
    AppTsx --> settings
    
    Sidebar["Sidebar"] --> appState
    Sidebar --> commits
    PreviewPane["PreviewPane"] --> commits
    PreviewPane --> head
```

**Sources:** [frontend/src/App.tsx:28-63](), [frontend/src/types.ts:9-26]()

### State Transitions

| From State | To State | Trigger | Location |
|------------|----------|---------|----------|
| `INITIAL` | `CODING` | `doGenerateCode()` called | [frontend/src/App.tsx:175]() |
| `CODING` | `CODE_READY` | All variants complete | [frontend/src/App.tsx:235]() |
| `CODE_READY` | `INITIAL` | `reset()` called | [frontend/src/App.tsx:105]() |
| `CODE_READY` | `CODING` | `doUpdate()` called | [frontend/src/App.tsx:314]() |

**Sources:** [frontend/src/App.tsx:104-327](), [frontend/src/types.ts:22-26]()

---

## Multi-Provider LLM Integration

The system supports multiple LLM providers with automatic model selection based on available API keys.

### Model Provider Mapping

```mermaid
graph TB
    ModelSelectionStage["ModelSelectionStage._get_variant_models()"] --> Decision{"API Keys<br/>Available?"}
    
    Decision -->|"OpenAI + Anthropic + Gemini"| ThreeProviders["Models:<br/>GPT_4_1_2025_04_14<br/>CLAUDE_3_7_SONNET_2025_02_19<br/>GEMINI_2_0_FLASH"]
    Decision -->|"OpenAI + Anthropic"| TwoProviders["Models:<br/>CLAUDE_3_7_SONNET_2025_02_19<br/>GPT_4_1_2025_04_14"]
    Decision -->|"Anthropic only"| AnthropicOnly["Models:<br/>CLAUDE_3_7_SONNET_2025_02_19<br/>CLAUDE_4_5_SONNET_2025_09_29"]
    Decision -->|"OpenAI only"| OpenAIOnly["Models:<br/>GPT_4_1_2025_04_14<br/>GPT_4O_2024_11_20"]
    
    ThreeProviders --> ParallelGenerationStage["ParallelGenerationStage.process_variants()"]
    TwoProviders --> ParallelGenerationStage
    AnthropicOnly --> ParallelGenerationStage
    OpenAIOnly --> ParallelGenerationStage
    
    ParallelGenerationStage --> Task1["Variant 0<br/>stream_openai_response()"]
    ParallelGenerationStage --> Task2["Variant 1<br/>stream_claude_response()"]
    ParallelGenerationStage --> Task3["Variant 2<br/>stream_gemini_response()"]
```

**Sources:** [backend/routes/generate_code.py:352-401](), [backend/llm.py:39-70]()

### Model-to-Provider Association

The system maintains explicit model-to-provider mappings:

| Provider | Models | Check Method |
|----------|--------|--------------|
| OpenAI | `OPENAI_MODELS` set | [backend/llm.py:68]() |
| Anthropic | `ANTHROPIC_MODELS` set | [backend/llm.py:69]() |
| Google GenAI | `GEMINI_MODELS` set | [backend/llm.py:70]() |

**Sources:** [backend/llm.py:36-70](), [backend/routes/generate_code.py:586-636]()

---

## Communication Protocols

### WebSocket Protocol

The WebSocket endpoint at `/generate-code` uses custom message types for streaming:

| Message Type | Direction | Purpose | Handler |
|--------------|-----------|---------|---------|
| `chunk` | Backend → Frontend | Streaming code tokens | [frontend/src/generateCode.ts:55-56]() |
| `status` | Backend → Frontend | Status updates | [frontend/src/generateCode.ts:57-58]() |
| `setCode` | Backend → Frontend | Complete variant code | [frontend/src/generateCode.ts:59-60]() |
| `variantComplete` | Backend → Frontend | Variant finished | [frontend/src/generateCode.ts:61-62]() |
| `variantError` | Backend → Frontend | Variant error | [frontend/src/generateCode.ts:63-64]() |
| `variantCount` | Backend → Frontend | Number of variants | [frontend/src/generateCode.ts:65-66]() |
| `error` | Backend → Frontend | Fatal error | [frontend/src/generateCode.ts:67-70]() |

**Sources:** [backend/routes/generate_code.py:49-58](), [frontend/src/generateCode.ts:14-25]()

### REST API Endpoints

| Endpoint | Method | Purpose | Router |
|----------|--------|---------|--------|
| `/generate-code` | WebSocket | Code generation streaming | [backend/routes/generate_code.py:945]() |
| `/screenshot` | POST | URL screenshot capture | [backend/routes/screenshot.py]() |
| `/models` | GET | Available models list | [backend/routes/evals.py]() |
| `/run_evals` | POST | Execute evaluations | [backend/routes/evals.py]() |
| `/pairwise-evals` | GET | Load pairwise results | [backend/routes/evals.py]() |

**Sources:** [backend/main.py:23-26]()

---

## Configuration and Environment

### Settings Management

Settings are managed at multiple levels:

```mermaid
graph TB
    User["User Input"] --> SettingsDialog["SettingsDialog"]
    
    SettingsDialog --> LocalStorage["LocalStorage<br/>usePersistedState('setting')"]
    LocalStorage --> Settings["Settings Object"]
    
    EnvFile[".env File"] --> ConfigPy["config.py"]
    ConfigPy --> EnvVars["Environment Variables"]
    
    Settings -->|"Client Settings"| Params["Request Params"]
    EnvVars -->|"Backend Defaults"| Params
    
    Params --> ParameterExtractionStage["ParameterExtractionStage<br/>._get_from_settings_dialog_or_env()"]
```

**Sources:** [frontend/src/App.tsx:66-80](), [backend/routes/generate_code.py:297-310](), [backend/config.py]()

### Configuration Precedence

1. **Client-side settings** (from Settings Dialog) - highest priority
2. **Environment variables** (from backend/.env)
3. **Default values** - fallback

**Sources:** [backend/routes/generate_code.py:246-310]()

---

## Supported Technology Stacks

The system generates code for multiple frontend technology stacks:

| Stack | Enum Value | Components | Beta Status |
|-------|------------|------------|-------------|
| HTML + Tailwind | `html_tailwind` | HTML, Tailwind CSS | Stable |
| HTML + CSS | `html_css` | HTML, CSS | Stable |
| React + Tailwind | `react_tailwind` | React, Tailwind CSS | Stable |
| Bootstrap | `bootstrap` | Bootstrap | Stable |
| Vue + Tailwind | `vue_tailwind` | Vue, Tailwind CSS | Beta |
| Ionic + Tailwind | `ionic_tailwind` | Ionic, Tailwind CSS | Beta |
| SVG | `svg` | SVG | Beta |

**Sources:** [frontend/src/lib/stacks.ts:3-23](), [backend/prompts/types.py]()

---

## Error Handling Strategy

### Frontend Error Handling

| Error Type | Close Code | Handler | Action |
|------------|------------|---------|--------|
| User cancellation | `4333` | [frontend/src/generateCode.ts:75-77]() | Show success toast, call `onCancel()` |
| App error | `4332` | [frontend/src/generateCode.ts:78-80]() | Log error, call `onCancel()` |
| Unknown error | Other codes | [frontend/src/generateCode.ts:81-84]() | Show error toast, call `onCancel()` |
| Normal close | `1000` | [frontend/src/generateCode.ts:85-87]() | Call `onComplete()` |

**Sources:** [frontend/src/generateCode.ts:73-88](), [frontend/src/constants.ts:1-4]()

### Backend Error Handling

The `ParallelGenerationStage` implements per-variant error handling to prevent cascading failures:

1. **OpenAI-specific errors** - [backend/routes/generate_code.py:658-697]()
   - `AuthenticationError` - Invalid API key
   - `NotFoundError` - Model not found
   - `RateLimitError` - Quota exceeded

2. **Generic errors** - [backend/routes/generate_code.py:768-776]()
   - Variant marked as errored but doesn't block other variants

3. **Error isolation** - Each variant runs in its own `asyncio.Task`, ensuring independent error handling

**Sources:** [backend/routes/generate_code.py:731-776]()

---

# Page: Frontend-Backend Communication

# Frontend-Backend Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/llm.py](backend/llm.py)
- [backend/main.py](backend/main.py)
- [backend/routes/generate_code.py](backend/routes/generate_code.py)
- [frontend/src/constants.ts](frontend/src/constants.ts)
- [frontend/src/generateCode.ts](frontend/src/generateCode.ts)

</details>



## Purpose and Scope

This document details the communication protocols between the React frontend and FastAPI backend. The system uses two primary communication methods:

1. **WebSocket protocol** - Real-time bidirectional streaming for code generation with support for multiple concurrent variants
2. **REST API endpoints** - Request/response operations for configuration, evaluations, and file management

The WebSocket protocol enables incremental code streaming, allowing users to see generated code as it arrives rather than waiting for complete responses. For details on specific REST endpoints and their usage, see [API Endpoints](#5.4). For the complete code generation workflow including prompt assembly and LLM orchestration, see [Code Generation Pipeline](#5.1).

---

## Communication Architecture

The following diagram shows how the frontend and backend communicate through different channels:

```mermaid
graph TB
    subgraph Frontend["Frontend (React/TypeScript)"]
        GC["generateCode.ts<br/>WebSocket Client"]
        HTTP["HTTP Client<br/>(fetch/axios)"]
        App["App Component<br/>Orchestration"]
    end
    
    subgraph Backend["Backend (FastAPI)"]
        WS["WebSocket Endpoint<br/>/generate-code"]
        REST["REST Endpoints<br/>/evals, /models, /screenshot"]
        Pipeline["Pipeline Middleware<br/>WebSocketSetupMiddleware"]
    end
    
    subgraph Protocol["Protocol Layer"]
        WSProtocol["WebSocket Protocol<br/>ws://"]
        HTTPProtocol["HTTP/REST Protocol<br/>http://"]
    end
    
    App -->|"initiate generation"| GC
    App -->|"fetch data"| HTTP
    
    GC -->|"real-time streaming"| WSProtocol
    HTTP -->|"request/response"| HTTPProtocol
    
    WSProtocol <-->|"bidirectional"| WS
    HTTPProtocol -->|"unidirectional"| REST
    
    WS --> Pipeline
```

**Sources:** [backend/routes/generate_code.py:1-960](), [frontend/src/generateCode.ts:1-94](), [backend/main.py:1-27]()

---

## WebSocket Protocol for Code Generation

### Connection Endpoint

The WebSocket endpoint for code generation is located at:
- **Backend Route:** `/generate-code` ([backend/routes/generate_code.py:945-959]())
- **Frontend URL:** `${WS_BACKEND_URL}/generate-code` ([frontend/src/generateCode.ts:43]())

The connection is established by the `generateCode` function, which accepts a WebSocket reference, generation parameters, and callbacks for handling responses.

### Message Types

The system defines seven distinct message types in the `MessageType` literal type:

| Message Type | Direction | Purpose |
|--------------|-----------|---------|
| `chunk` | Backend → Frontend | Incremental code content during streaming |
| `status` | Backend → Frontend | Status updates per variant (e.g., "Generating code...") |
| `setCode` | Backend → Frontend | Complete code for a variant |
| `variantComplete` | Backend → Frontend | Signal that a specific variant has finished |
| `variantError` | Backend → Frontend | Error specific to one variant |
| `variantCount` | Backend → Frontend | Total number of variants being generated |
| `error` | Backend → Frontend | Global error affecting all variants |

**Sources:** [backend/routes/generate_code.py:50-58](), [frontend/src/generateCode.ts:14-25]()

### Request/Response Flow

The following sequence diagram illustrates the complete WebSocket communication flow:

```mermaid
sequenceDiagram
    participant FC as "Frontend Client<br/>generateCode()"
    participant WS as "WebSocket<br/>Connection"
    participant BE as "Backend<br/>/generate-code"
    participant Pipe as "Pipeline<br/>Middleware Chain"
    participant Gen as "ParallelGenerationStage"
    
    FC->>WS: new WebSocket(url)
    WS->>BE: Connection request
    BE->>Pipe: WebSocketSetupMiddleware.process()
    Pipe->>WS: accept()
    WS->>FC: open event
    
    FC->>WS: send(JSON.stringify(params))
    WS->>BE: Parameters
    BE->>Pipe: ParameterExtractionMiddleware.process()
    Pipe->>Pipe: extract_and_validate()
    
    BE->>Pipe: StatusBroadcastMiddleware.process()
    Pipe->>WS: {"type": "variantCount", "value": "3"}
    WS->>FC: message event
    FC->>FC: onVariantCount(3)
    
    loop "For each variant (i=0 to 2)"
        Pipe->>WS: {"type": "status", "variantIndex": i}
        WS->>FC: message event
        FC->>FC: onStatusUpdate(status, i)
    end
    
    BE->>Pipe: CodeGenerationMiddleware.process()
    Pipe->>Gen: process_variants()
    
    loop "Streaming from LLM (parallel)"
        Gen->>WS: {"type": "chunk", "value": "code...", "variantIndex": i}
        WS->>FC: message event
        FC->>FC: onChange(chunk, i)
    end
    
    Gen->>WS: {"type": "setCode", "value": "complete_code", "variantIndex": i}
    WS->>FC: message event
    FC->>FC: onSetCode(code, i)
    
    Gen->>WS: {"type": "variantComplete", "variantIndex": i}
    WS->>FC: message event
    FC->>FC: onVariantComplete(i)
    
    BE->>WS: close(1000)
    WS->>FC: close event
    FC->>FC: onComplete()
```

**Sources:** [backend/routes/generate_code.py:154-206](), [backend/routes/generate_code.py:537-584](), [frontend/src/generateCode.ts:38-94]()

---

## WebSocket Message Format

### Backend Message Structure

All messages sent from the backend follow the `WebSocketCommunicator.send_message` format:

```typescript
{
  type: MessageType,
  value: string,
  variantIndex: number
}
```

The backend implementation logs messages for debugging:

```python
# backend/routes/generate_code.py:166-185
async def send_message(
    self,
    type: MessageType,
    value: str,
    variantIndex: int,
) -> None:
    """Send a message to the client with debug logging"""
    # Print for debugging on the backend
    if type == "error":
        print(f"Error (variant {variantIndex + 1}): {value}")
    elif type == "status":
        print(f"Status (variant {variantIndex + 1}): {value}")
    # ...
    
    await self.websocket.send_json(
        {"type": type, "value": value, "variantIndex": variantIndex}
    )
```

### Frontend Parameter Structure

The frontend sends parameters as a JSON-serialized `FullGenerationSettings` object:

```typescript
// Key parameters sent from frontend
{
  generatedCodeConfig: Stack,          // e.g., "html_tailwind"
  inputMode: InputMode,                // "image" | "video" | "text"
  generationType: "create" | "update",
  prompt: PromptContent,               // { text: string, images: string[] }
  history: Array<HistoryEntry>,
  openAiApiKey?: string,
  anthropicApiKey?: string,
  openAiBaseURL?: string,
  isImageGenerationEnabled: boolean,
  isImportedFromCode: boolean
}
```

**Sources:** [backend/routes/generate_code.py:208-220](), [frontend/src/generateCode.ts:7](), [backend/routes/generate_code.py:195-199]()

---

## Pipeline Context and Middleware

The backend uses a middleware pipeline pattern to process WebSocket requests. The `PipelineContext` dataclass carries state through the middleware chain:

```mermaid
graph LR
    subgraph PipelineContext["PipelineContext State"]
        WS["websocket: WebSocket"]
        Comm["ws_comm: WebSocketCommunicator"]
        Params["params: Dict[str, str]"]
        Extracted["extracted_params: ExtractedParams"]
        Prompt["prompt_messages: List"]
        Cache["image_cache: Dict"]
        Models["variant_models: List[Llm]"]
        Complete["variant_completions: Dict[int, str]"]
    end
    
    subgraph Middleware["Middleware Chain"]
        M1["WebSocketSetupMiddleware"]
        M2["ParameterExtractionMiddleware"]
        M3["StatusBroadcastMiddleware"]
        M4["PromptCreationMiddleware"]
        M5["CodeGenerationMiddleware"]
        M6["PostProcessingMiddleware"]
    end
    
    M1 -->|"initialize ws_comm"| Comm
    M2 -->|"populate params"| Params
    M2 -->|"validate & extract"| Extracted
    M3 -->|"broadcast initial status"| Complete
    M4 -->|"assemble prompts"| Prompt
    M4 -->|"cache images"| Cache
    M5 -->|"select models"| Models
    M5 -->|"generate code"| Complete
```

The middleware chain is defined in the route handler:

```python
# backend/routes/generate_code.py:945-959
@router.websocket("/generate-code")
async def stream_code(websocket: WebSocket):
    """Handle WebSocket code generation requests using a pipeline pattern"""
    pipeline = Pipeline()
    
    # Configure the pipeline
    pipeline.use(WebSocketSetupMiddleware())
    pipeline.use(ParameterExtractionMiddleware())
    pipeline.use(StatusBroadcastMiddleware())
    pipeline.use(PromptCreationMiddleware())
    pipeline.use(CodeGenerationMiddleware())
    pipeline.use(PostProcessingMiddleware())
    
    # Execute the pipeline
    await pipeline.execute(websocket)
```

**Sources:** [backend/routes/generate_code.py:79-103](), [backend/routes/generate_code.py:105-151](), [backend/routes/generate_code.py:778-942]()

---

## Connection Lifecycle

### Frontend Connection Management

The frontend manages the WebSocket connection through a mutable ref:

```mermaid
stateDiagram-v2
    [*] --> Creating: generateCode() called
    Creating --> Connecting: new WebSocket(url)
    Connecting --> Open: "open" event
    Open --> Sending: ws.send(params)
    Sending --> Receiving: await messages
    
    Receiving --> Processing: message event
    Processing --> Receiving: continue streaming
    
    Receiving --> Closing: generation complete
    Receiving --> ErrorClose: error occurred
    Receiving --> UserClose: user cancels
    
    Closing --> [*]: code 1000
    ErrorClose --> [*]: code 4332
    UserClose --> [*]: code 4333
```

The frontend stores the WebSocket reference for cancellation:

```typescript
// frontend/src/generateCode.ts:46-51
const ws = new WebSocket(wsUrl);
wsRef.current = ws;

ws.addEventListener("open", () => {
  ws.send(JSON.stringify(params));
});
```

**Sources:** [frontend/src/generateCode.ts:38-94]()

### Backend Connection Lifecycle

The backend manages connection lifecycle through `WebSocketCommunicator`:

```python
# backend/routes/generate_code.py:154-206
class WebSocketCommunicator:
    """Handles WebSocket communication with consistent error handling"""
    
    def __init__(self, websocket: WebSocket):
        self.websocket = websocket
        self.is_closed = False
    
    async def accept(self) -> None:
        """Accept the WebSocket connection"""
        await self.websocket.accept()
        print("Incoming websocket connection...")
    
    async def close(self) -> None:
        """Close the WebSocket connection"""
        if not self.is_closed:
            await self.websocket.close()
            self.is_closed = True
    
    async def throw_error(self, message: str) -> None:
        """Send an error message and close the connection"""
        print(message)
        if not self.is_closed:
            await self.websocket.send_json({"type": "error", "value": message})
            await self.websocket.close(APP_ERROR_WEB_SOCKET_CODE)
            self.is_closed = True
```

The `WebSocketSetupMiddleware` ensures proper cleanup:

```python
# backend/routes/generate_code.py:781-795
class WebSocketSetupMiddleware(Middleware):
    """Handles WebSocket setup and teardown"""
    
    async def process(
        self, context: PipelineContext, next_func: Callable[[], Awaitable[None]]
    ) -> None:
        # Create and setup WebSocket communicator
        context.ws_comm = WebSocketCommunicator(context.websocket)
        await context.ws_comm.accept()
        
        try:
            await next_func()
        finally:
            # Always close the WebSocket
            await context.ws_comm.close()
```

**Sources:** [backend/routes/generate_code.py:154-206](), [backend/routes/generate_code.py:781-795]()

---

## Error Handling and Close Codes

### Custom WebSocket Close Codes

The system defines custom close codes in the 4000-4999 range as allowed by RFC 6455:

| Code | Constant | Usage |
|------|----------|-------|
| `4332` | `APP_ERROR_WEB_SOCKET_CODE` | Backend-initiated error (known server error) |
| `4333` | `USER_CLOSE_WEB_SOCKET_CODE` | User-initiated cancellation |
| `1000` | Standard | Normal closure after successful completion |

**Sources:** [frontend/src/constants.ts:1-4](), [backend/ws/constants.py]()

### Frontend Error Handling

The frontend handles different close scenarios:

```typescript
// frontend/src/generateCode.ts:73-88
ws.addEventListener("close", (event) => {
  console.log("Connection closed", event.code, event.reason);
  if (event.code === USER_CLOSE_WEB_SOCKET_CODE) {
    toast.success(CANCEL_MESSAGE);
    callbacks.onCancel();
  } else if (event.code === APP_ERROR_WEB_SOCKET_CODE) {
    console.error("Known server error", event);
    callbacks.onCancel();
  } else if (event.code !== 1000) {
    console.error("Unknown server or connection error", event);
    toast.error(ERROR_MESSAGE);
    callbacks.onCancel();
  } else {
    callbacks.onComplete();
  }
});
```

### Backend Error Handling

The backend implements hierarchical error handling:

```mermaid
graph TB
    Error["Error Occurs"]
    
    Error --> VariantError{"Is it a<br/>variant-specific<br/>error?"}
    
    VariantError -->|"Yes"| CheckSent{"Already sent<br/>variantError?"}
    CheckSent -->|"No"| SendVariant["Send variantError<br/>message"]
    CheckSent -->|"Yes"| SkipVariant["Skip (VariantErrorAlreadySent)"]
    
    SendVariant --> ContinueOther["Other variants<br/>continue"]
    SkipVariant --> ContinueOther
    
    VariantError -->|"No"| GlobalError["Global Error"]
    GlobalError --> SendError["Send error message"]
    SendError --> CloseAll["Close connection<br/>(code 4332)"]
    CloseAll --> StopAll["Stop all processing"]
```

The `VariantErrorAlreadySent` exception prevents duplicate error messages:

```python
# backend/routes/generate_code.py:71-76
class VariantErrorAlreadySent(Exception):
    """Exception that indicates a variantError message has already been sent to frontend"""
    
    def __init__(self, original_error: Exception):
        self.original_error = original_error
        super().__init__(str(original_error))
```

Variant-specific errors are handled independently:

```python
# backend/routes/generate_code.py:768-776
except Exception as e:
    # Handle any errors that occurred during generation
    print(f"Error in variant {index + 1}: {e}")
    traceback.print_exception(type(e), e, e.__traceback__)
    
    # Only send error message if it hasn't been sent already
    if not isinstance(e, VariantErrorAlreadySent):
        await self.send_message("variantError", str(e), index)
```

**Sources:** [frontend/src/generateCode.ts:73-93](), [backend/routes/generate_code.py:71-76](), [backend/routes/generate_code.py:642-697](), [backend/routes/generate_code.py:731-776]()

---

## Parallel Variant Generation

The `ParallelGenerationStage` orchestrates concurrent code generation for multiple model variants:

```mermaid
graph TB
    Start["process_variants()"]
    
    Start --> CreateTasks["_create_generation_tasks()<br/>Create coroutines for each model"]
    
    CreateTasks --> TaskDict["variant_tasks: Dict[int, Task]"]
    
    subgraph Async["Parallel Execution (asyncio.gather)"]
        T0["Variant 0<br/>GPT-4.1"]
        T1["Variant 1<br/>Claude 3.7"]
        T2["Variant 2<br/>Gemini 2.0"]
    end
    
    TaskDict --> T0
    TaskDict --> T1
    TaskDict --> T2
    
    T0 --> P0["_process_variant_completion()<br/>Handle result"]
    T1 --> P1["_process_variant_completion()<br/>Handle result"]
    T2 --> P2["_process_variant_completion()<br/>Handle result"]
    
    P0 --> Send0["Send setCode + variantComplete"]
    P1 --> Send1["Send setCode + variantComplete"]
    P2 --> Send2["Send setCode + variantComplete"]
    
    Send0 --> Complete["variant_completions: Dict[int, str]"]
    Send1 --> Complete
    Send2 --> Complete
```

The implementation creates independent tasks for each variant:

```python
# backend/routes/generate_code.py:554-584
async def process_variants(
    self,
    variant_models: List[Llm],
    prompt_messages: List[ChatCompletionMessageParam],
    image_cache: Dict[str, str],
    params: Dict[str, str],
) -> Dict[int, str]:
    """Process all variants in parallel and return completions"""
    tasks = self._create_generation_tasks(variant_models, prompt_messages, params)
    
    # Dictionary to track variant tasks and their status
    variant_tasks: Dict[int, asyncio.Task[Completion]] = {}
    variant_completions: Dict[int, str] = {}
    
    # Create tasks for each variant
    for index, task in enumerate(tasks):
        variant_task = asyncio.create_task(task)
        variant_tasks[index] = variant_task
    
    # Process each variant independently
    variant_processors = [
        self._process_variant_completion(
            index, task, variant_models[index], image_cache, variant_completions
        )
        for index, task in variant_tasks.items()
    ]
    
    # Wait for all variants to complete
    await asyncio.gather(*variant_processors, return_exceptions=True)
    
    return variant_completions
```

**Sources:** [backend/routes/generate_code.py:537-776]()

---

## REST API Endpoints Overview

In addition to the WebSocket protocol, the backend exposes REST endpoints for non-streaming operations:

| Endpoint | Method | Purpose | Details |
|----------|--------|---------|---------|
| `/run_evals` | POST | Execute batch evaluations | See [Running Evaluations](#6.1) |
| `/eval_input_files` | GET | List available evaluation inputs | See [Running Evaluations](#6.1) |
| `/pairwise-evals` | GET | Load outputs for comparison | See [Model Comparison Tools](#6.2) |
| `/best-of-n-evals` | GET | Load multiple outputs | See [Model Comparison Tools](#6.2) |
| `/output_folders` | GET | List evaluation result directories | See [Model Comparison Tools](#6.2) |
| `/models` | GET | List available LLM models and stacks | See [API Endpoints](#5.4) |
| `/screenshot` | POST | Capture URL screenshots | See [API Endpoints](#5.4) |

These endpoints use standard HTTP request/response patterns and are registered in the FastAPI application:

```python
# backend/main.py:22-26
# Add routes
app.include_router(generate_code.router)
app.include_router(screenshot.router)
app.include_router(home.router)
app.include_router(evals.router)
```

CORS is configured to allow cross-origin requests:

```python
# backend/main.py:13-20
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

For comprehensive documentation of REST endpoints including request/response schemas, see [API Endpoints](#5.4).

**Sources:** [backend/main.py:1-27]()

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/poetry.lock](backend/poetry.lock)
- [backend/pyproject.toml](backend/pyproject.toml)
- [frontend/package.json](frontend/package.json)
- [frontend/src/lib/stacks.ts](frontend/src/lib/stacks.ts)
- [frontend/vite.config.ts](frontend/vite.config.ts)
- [frontend/yarn.lock](frontend/yarn.lock)

</details>



This page documents the complete technology stack used by the screenshot-to-code system, including frontend frameworks, backend infrastructure, AI/ML integrations, and supported output code stacks. For information about system architecture and communication patterns, see [System Architecture](#3). For development setup instructions, see [Development Setup](#7.1).

---

## Overview

The screenshot-to-code system uses a modern, async-first technology stack with clear separation between frontend (React/TypeScript), backend (FastAPI/Python), and AI provider integrations (OpenAI, Anthropic, Google). The system generates code in multiple output stacks including HTML, React, Vue, Bootstrap, Ionic, and SVG.

```mermaid
graph TB
    subgraph "Frontend Technologies"
        React["React 18.2"]
        Vite["Vite 4.4.5<br/>Build Tool"]
        TS["TypeScript 5.0.2"]
        Zustand["Zustand 4.5.2<br/>State Management"]
    end
    
    subgraph "Backend Technologies"
        FastAPI["FastAPI 0.115.6"]
        Uvicorn["Uvicorn 0.25.0<br/>ASGI Server"]
        Python["Python 3.10+"]
        Poetry["Poetry<br/>Dependency Manager"]
    end
    
    subgraph "AI Provider SDKs"
        OpenAI["openai 1.2.4+"]
        Anthropic["anthropic 0.51.0"]
        GoogleGenAI["google-genai 1.16.1"]
        Langfuse["langfuse 3.0.2<br/>Observability"]
    end
    
    subgraph "Output Code Stacks"
        HTMLTailwind["HTML + Tailwind"]
        ReactTailwind["React + Tailwind"]
        VueTailwind["Vue + Tailwind"]
        Bootstrap["Bootstrap"]
        IonicTailwind["Ionic + Tailwind"]
        SVG["SVG"]
    end
    
    React --> Vite
    React --> TS
    React --> Zustand
    
    FastAPI --> Uvicorn
    FastAPI --> Python
    Python --> Poetry
    
    FastAPI --> OpenAI
    FastAPI --> Anthropic
    FastAPI --> GoogleGenAI
    FastAPI --> Langfuse
    
    OpenAI --> HTMLTailwind
    Anthropic --> ReactTailwind
    GoogleGenAI --> VueTailwind
    
    HTMLTailwind -.-> Bootstrap
    HTMLTailwind -.-> IonicTailwind
    HTMLTailwind -.-> SVG
```

**Sources:** [README.md:1-70](), [frontend/package.json:1-80](), [backend/pyproject.toml:1-36]()

---

## Frontend Technology Stack

The frontend uses a React-based ecosystem optimized for fast development and type safety.

### Core Framework and Build Tools

| Technology | Version | Purpose | Configuration |
|------------|---------|---------|---------------|
| React | 18.2.0 | UI framework | [frontend/package.json:40]() |
| Vite | 4.4.5 | Build tool and dev server | [frontend/vite.config.ts:1-34]() |
| TypeScript | 5.0.2 | Type safety | [frontend/package.json:72]() |
| Node.js | ≥14.18.0 | Runtime requirement | [frontend/package.json:77-79]() |

```mermaid
graph LR
    SourceCode["TypeScript<br/>Source Files"]
    ViteServer["Vite Dev Server<br/>Port 5173"]
    ViteBuild["Vite Build<br/>Process"]
    Bundle["Production<br/>Bundle"]
    Browser["Browser<br/>Execution"]
    
    SourceCode -->|"yarn dev"| ViteServer
    SourceCode -->|"yarn build"| ViteBuild
    ViteServer --> Browser
    ViteBuild --> Bundle
    Bundle --> Browser
    
    Checker["vite-plugin-checker<br/>Type Checking"] -.-> ViteServer
    ReactPlugin["@vitejs/plugin-react<br/>JSX Transform"] -.-> ViteServer
    HTMLPlugin["vite-plugin-html<br/>HTML Injection"] -.-> ViteServer
```

**Sources:** [frontend/vite.config.ts:1-34](), [frontend/package.json:6-13]()

### State Management and UI Libraries

| Library | Version | Purpose |
|---------|---------|---------|
| Zustand | 4.5.2 | Global state management |
| Radix UI | 1.x | Accessible component primitives |
| Tailwind CSS | 3.3.5 | Utility-first styling |
| CodeMirror | 6.0.1 | Code editor component |
| React Router | 6.20.1 | Client-side routing |

```mermaid
graph TB
    App["App Component"]
    
    subgraph "State Management"
        AppStore["useAppStore<br/>App-level State"]
        ProjectStore["useProjectStore<br/>Project Data"]
        LocalStorage["LocalStorage<br/>Persisted Settings"]
    end
    
    subgraph "UI Component Layer"
        RadixUI["Radix UI Components<br/>Primitives"]
        TailwindCSS["Tailwind CSS<br/>Styling"]
        CodeMirrorEditor["CodeMirror<br/>Code Editor"]
    end
    
    subgraph "Router"
        ReactRouter["React Router<br/>Navigation"]
    end
    
    App --> AppStore
    App --> ProjectStore
    App --> LocalStorage
    
    App --> RadixUI
    App --> TailwindCSS
    App --> CodeMirrorEditor
    App --> ReactRouter
```

**Sources:** [frontend/package.json:15-51]()

### Development and Testing Tools

| Tool | Version | Purpose |
|------|---------|---------|
| ESLint | 8.45.0 | Code linting |
| Puppeteer | 22.6.4 | E2E testing |
| Jest | 29.7.0 | Unit testing framework |
| TypeScript ESLint | 6.0.0 | TypeScript linting |

**Sources:** [frontend/package.json:53-76]()

---

## Backend Technology Stack

The backend uses Python with FastAPI for high-performance async API serving.

### Core Framework and Server

| Technology | Version | Purpose | Entry Point |
|------------|---------|---------|-------------|
| Python | ≥3.10 | Runtime | [backend/pyproject.toml:10]() |
| FastAPI | 0.115.6 | Web framework | [backend/pyproject.toml:11]() |
| Uvicorn | 0.25.0 | ASGI server | [backend/pyproject.toml:12]() |
| Poetry | Latest | Dependency management | [backend/pyproject.toml:1-36]() |

```mermaid
graph TB
    CLI["poetry run uvicorn<br/>main:app"]
    
    subgraph "ASGI Stack"
        Uvicorn["Uvicorn Server<br/>Port 7001"]
        FastAPIApp["FastAPI Application<br/>main.app"]
        Starlette["Starlette<br/>ASGI Framework"]
    end
    
    subgraph "Protocol Handlers"
        WebSocket["WebSocket Handler<br/>/generate-code"]
        REST["REST Endpoints<br/>/evals, /models"]
    end
    
    CLI --> Uvicorn
    Uvicorn --> FastAPIApp
    FastAPIApp --> Starlette
    
    FastAPIApp --> WebSocket
    FastAPIApp --> REST
```

**Sources:** [README.md:48-57](), [backend/pyproject.toml:9-13]()

### Core Backend Dependencies

| Library | Version | Purpose |
|---------|---------|---------|
| Pydantic | 2.10 | Data validation and settings |
| WebSockets | 14.1 | WebSocket protocol support |
| python-dotenv | 1.0.0 | Environment variable management |
| httpx | 0.28.1 | Async HTTP client |
| aiohttp | 3.9.5 | Additional async HTTP support |

**Sources:** [backend/pyproject.toml:14-24]()

### Data Processing Libraries

| Library | Version | Purpose |
|---------|---------|---------|
| beautifulsoup4 | 4.12.2 | HTML parsing and manipulation |
| Pillow | 10.3.0 | Image processing |
| moviepy | 1.0.3 | Video processing |

```mermaid
graph LR
    Input["User Input"]
    
    subgraph "Input Processing"
        ImageProc["Pillow<br/>Image Processing"]
        VideoProc["moviepy<br/>Video Processing"]
        HTMLParser["BeautifulSoup<br/>HTML Parsing"]
    end
    
    subgraph "HTTP Clients"
        HTTPX["httpx<br/>Async Client"]
        AIOHTTP["aiohttp<br/>Alternative Client"]
    end
    
    Input -->|"Screenshot"| ImageProc
    Input -->|"Video"| VideoProc
    Input -->|"URL"| HTTPX
    
    HTTPX --> HTMLParser
    AIOHTTP --> HTMLParser
```

**Sources:** [backend/pyproject.toml:16-23]()

---

## AI/ML Integration Stack

The system integrates with three major LLM providers through their official SDKs.

### LLM Provider SDKs

| Provider | SDK Version | Models Supported |
|----------|-------------|------------------|
| OpenAI | 1.2.4+ | GPT-4o, GPT-4 Turbo, DALL-E 3 |
| Anthropic | 0.51.0 | Claude Sonnet 3.7, Claude 4.5 |
| Google | google-genai 1.16.1 | Gemini 2.0 Flash |

```mermaid
graph TB
    Backend["FastAPI Backend"]
    
    subgraph "LLM Provider SDKs"
        OpenAISDK["openai<br/>OpenAI SDK<br/>v1.2.4+"]
        AnthropicSDK["anthropic<br/>Anthropic SDK<br/>v0.51.0"]
        GoogleSDK["google-genai<br/>Google GenAI SDK<br/>v1.16.1"]
    end
    
    subgraph "Observability"
        Langfuse["langfuse<br/>LLM Observability<br/>v3.0.2"]
    end
    
    subgraph "External APIs"
        OpenAIAPI["OpenAI API<br/>api.openai.com"]
        AnthropicAPI["Anthropic API<br/>api.anthropic.com"]
        GoogleAPI["Google GenAI API<br/>generativelanguage.googleapis.com"]
    end
    
    Backend --> OpenAISDK
    Backend --> AnthropicSDK
    Backend --> GoogleSDK
    Backend --> Langfuse
    
    OpenAISDK --> OpenAIAPI
    AnthropicSDK --> AnthropicAPI
    GoogleSDK --> GoogleAPI
    
    Langfuse -.->|"Track"| OpenAISDK
    Langfuse -.->|"Track"| AnthropicSDK
    Langfuse -.->|"Track"| GoogleSDK
```

**Sources:** [backend/pyproject.toml:14-26](), [README.md:17-22]()

### Image Generation Support

The system supports optional image generation through:
- **DALL-E 3**: Via OpenAI SDK
- **Flux Schnell**: Via Replicate API

**Sources:** [README.md:21]()

---

## Supported Output Technology Stacks

The system can generate code in six different technology stacks, defined in the `Stack` enum.

### Output Stack Definitions

```mermaid
graph TB
    System["screenshot-to-code<br/>System"]
    
    subgraph "HTML-Based Stacks"
        HTMLTailwind["HTML_TAILWIND<br/>HTML + Tailwind CSS"]
        HTMLCSS["HTML_CSS<br/>HTML + Plain CSS"]
        Bootstrap["BOOTSTRAP<br/>Bootstrap Framework"]
    end
    
    subgraph "Framework-Based Stacks"
        ReactTailwind["REACT_TAILWIND<br/>React + Tailwind"]
        VueTailwind["VUE_TAILWIND<br/>Vue + Tailwind<br/>(Beta)"]
        IonicTailwind["IONIC_TAILWIND<br/>Ionic + Tailwind<br/>(Beta)"]
    end
    
    subgraph "Vector Graphics"
        SVG["SVG<br/>Scalable Vector Graphics<br/>(Beta)"]
    end
    
    System --> HTMLTailwind
    System --> HTMLCSS
    System --> Bootstrap
    System --> ReactTailwind
    System --> VueTailwind
    System --> IonicTailwind
    System --> SVG
```

**Sources:** [frontend/src/lib/stacks.ts:1-24](), [README.md:7-15]()

### Stack Details Table

| Stack Identifier | Components | Status | Description |
|-----------------|------------|--------|-------------|
| `html_tailwind` | HTML, Tailwind | Stable | Pure HTML with Tailwind utility classes |
| `html_css` | HTML, CSS | Stable | Pure HTML with vanilla CSS |
| `react_tailwind` | React, Tailwind | Stable | React components with Tailwind styling |
| `bootstrap` | Bootstrap | Stable | Bootstrap framework components |
| `vue_tailwind` | Vue, Tailwind | Beta | Vue components with Tailwind styling |
| `ionic_tailwind` | Ionic, Tailwind | Beta | Ionic framework with Tailwind |
| `svg` | SVG | Beta | Scalable vector graphics |

```typescript
// Stack definitions in frontend
export enum Stack {
  HTML_TAILWIND = "html_tailwind",
  HTML_CSS = "html_css",
  REACT_TAILWIND = "react_tailwind",
  BOOTSTRAP = "bootstrap",
  VUE_TAILWIND = "vue_tailwind",
  IONIC_TAILWIND = "ionic_tailwind",
  SVG = "svg",
}
```

**Sources:** [frontend/src/lib/stacks.ts:3-24]()

---

## Development Tools and Infrastructure

### Package Management

```mermaid
graph LR
    subgraph "Frontend"
        YarnLock["yarn.lock<br/>Dependency Lock"]
        PackageJSON["package.json<br/>Dependencies"]
        NodeModules["node_modules/<br/>Installed Packages"]
    end
    
    subgraph "Backend"
        PoetryLock["poetry.lock<br/>Dependency Lock"]
        Pyproject["pyproject.toml<br/>Dependencies"]
        VirtualEnv["Virtual Environment<br/>.venv/"]
    end
    
    PackageJSON --> YarnLock
    YarnLock --> NodeModules
    
    Pyproject --> PoetryLock
    PoetryLock --> VirtualEnv
```

**Sources:** [frontend/package.json:1-80](), [backend/pyproject.toml:1-36]()

### Development Environment

| Tool | Frontend | Backend | Purpose |
|------|----------|---------|---------|
| Hot Module Replacement | ✓ (Vite) | ✓ (--reload) | Live code updates |
| Type Checking | ✓ (TypeScript) | ✓ (Pyright) | Static type validation |
| Linting | ✓ (ESLint) | ✓ (Pre-commit) | Code quality |
| Testing | ✓ (Jest, Puppeteer) | ✓ (Pytest) | Automated testing |

### Environment Configuration

```mermaid
graph TB
    subgraph "Frontend Environment"
        FrontendEnv[".env.local"]
        ViteEnv["VITE_* Variables"]
    end
    
    subgraph "Backend Environment"
        BackendEnv[".env"]
        APIKeys["API Keys<br/>OPENAI_API_KEY<br/>ANTHROPIC_API_KEY"]
        Config["Configuration<br/>MOCK mode<br/>OPENAI_BASE_URL"]
    end
    
    FrontendEnv --> ViteEnv
    BackendEnv --> APIKeys
    BackendEnv --> Config
    
    ViteEnv -->|"VITE_WS_BACKEND_URL"| BackendConfig["Backend Connection"]
    ViteEnv -->|"VITE_HTTP_BACKEND_URL"| BackendConfig
```

**Sources:** [README.md:41-96](), [frontend/vite.config.ts:8-10]()

---

## Docker Deployment Stack

The system includes Docker support for simplified deployment.

```mermaid
graph TB
    DockerCompose["docker-compose.yml"]
    
    subgraph "Docker Containers"
        FrontendContainer["Frontend Container<br/>Node + Vite"]
        BackendContainer["Backend Container<br/>Python + FastAPI"]
    end
    
    subgraph "Volumes"
        EnvFile[".env File<br/>API Keys"]
    end
    
    DockerCompose --> FrontendContainer
    DockerCompose --> BackendContainer
    EnvFile -.-> BackendContainer
    
    FrontendContainer -->|"Port 5173"| Browser["Browser Access"]
    BackendContainer -->|"Port 7001"| FrontendContainer
```

**Deployment Command:**
```bash
echo "OPENAI_API_KEY=sk-your-key" > .env
docker-compose up -d --build
```

**Sources:** [README.md:79-88]()

---

## Development vs Production Modes

### Frontend Build Modes

| Mode | Command | Port | Features |
|------|---------|------|----------|
| Development | `yarn dev` | 5173 | HMR, source maps, type checking |
| Production Preview | `yarn preview` | - | Production build preview |
| Hosted Development | `yarn dev-hosted` | 5173 | Production mode configs in dev |

### Backend Execution Modes

| Mode | Command | Features |
|------|---------|----------|
| Development | `uvicorn main:app --reload` | Auto-reload on changes |
| Mock | `MOCK=true uvicorn main:app` | Streams pre-recorded responses |
| Production | `uvicorn main:app` | Optimized for performance |

**Sources:** [README.md:48-77](), [frontend/package.json:6-13]()

---

## Version Compatibility Matrix

### Frontend Compatibility

| Dependency | Minimum Version | Purpose |
|------------|----------------|---------|
| Node.js | 14.18.0 | Runtime environment |
| React | 18.2.0 | UI framework |
| TypeScript | 5.0.2 | Type system |

### Backend Compatibility

| Dependency | Minimum Version | Purpose |
|------------|----------------|---------|
| Python | 3.10 | Language runtime |
| FastAPI | 0.115.6 | Web framework |
| Poetry | Latest | Package manager |

**Sources:** [frontend/package.json:77-79](), [backend/pyproject.toml:10]()

---

## Summary

The screenshot-to-code technology stack is built on:

1. **Modern Frontend**: React 18 + Vite for fast development with TypeScript type safety
2. **Async Backend**: FastAPI + Uvicorn for high-performance async request handling
3. **Multi-Provider AI**: Official SDKs for OpenAI, Anthropic, and Google GenAI
4. **Flexible Output**: Six supported code generation targets from HTML to React/Vue
5. **Developer Experience**: Hot reload, type checking, and Docker deployment support

The stack emphasizes async-first architecture, type safety, and extensibility for adding new AI providers or output formats.

**Sources:** [README.md:1-114](), [frontend/package.json:1-80](), [backend/pyproject.toml:1-36](), [frontend/src/lib/stacks.ts:1-24]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/components/UpdateImageUpload.tsx](frontend/src/components/UpdateImageUpload.tsx)
- [frontend/src/components/commits/types.ts](frontend/src/components/commits/types.ts)
- [frontend/src/components/commits/utils.ts](frontend/src/components/commits/utils.ts)
- [frontend/src/components/sidebar/Sidebar.tsx](frontend/src/components/sidebar/Sidebar.tsx)
- [frontend/src/components/variants/Variants.tsx](frontend/src/components/variants/Variants.tsx)
- [frontend/src/store/app-store.ts](frontend/src/store/app-store.ts)
- [frontend/src/store/project-store.ts](frontend/src/store/project-store.ts)
- [frontend/src/types.ts](frontend/src/types.ts)

</details>



This document provides a comprehensive overview of the frontend architecture of the Screenshot-to-Code application. It outlines the component structure, state management approach, user interface flow, and version control system used to manage code generation and updates.

The frontend is built using React and TypeScript, with Zustand for state management. This documentation focuses on the client-side implementation; for information about the backend integration, see [System Architecture](#2).

## Core Architecture Overview

The frontend architecture follows a component-based structure with centralized state management. The application manages various states to handle the code generation workflow, from screenshot upload to code editing and refinement.

```mermaid
flowchart TD
    subgraph "Application State Lifecycle"
        INITIAL["INITIAL: Upload UI"] --> CODING["CODING: Processing"]
        CODING --> CODE_READY["CODE_READY: Preview UI"]
        CODE_READY --> CODING
    end

    subgraph "Core Components"
        App["App Component"] --> StartPane["StartPane: Screenshot Upload & Import"]
        App --> PreviewPane["PreviewPane: Generated Code Display"]
        App --> Sidebar["Sidebar: Updates & History"]
    end

    subgraph "State Management"
        AppStore["useAppStore: Application State"] 
        ProjectStore["useProjectStore: Code & History"]
    end

    App --> AppStore
    App --> ProjectStore
```

Sources: [frontend/src/App.tsx:27-394](), [frontend/src/types.ts:22-26]()

## Component Structure

The frontend consists of three main sections that are conditionally rendered based on the application state:

1. **StartPane**: Displayed when the application is in the INITIAL state, allowing users to upload screenshots, import code, or provide URLs.
2. **PreviewPane**: Shown during CODING and CODE_READY states, displaying the generated code and preview.
3. **Sidebar**: Appears alongside the PreviewPane, providing access to update instructions, version history, and code variants.

```mermaid
flowchart TD
    App["App Component"] --> Header["Header with Settings"]
    App --> MainContent["Main Content"]

    MainContent --> |AppState.INITIAL| StartPane["StartPane"]
    MainContent --> |AppState.CODING or CODE_READY| PreviewArea["Preview Area"]

    StartPane --> ImageUpload["Image Upload"]
    StartPane --> UrlInput["URL Input"]
    StartPane --> ImportCode["Import Code"]

    PreviewArea --> PreviewPane["PreviewPane"]
    PreviewArea --> Sidebar["Sidebar"]

    Sidebar --> UpdateInterface["Update Instructions"]
    Sidebar --> Variants["Code Variants"]
    Sidebar --> History["Version History"]
    Sidebar --> Controls["Controls (Reset/Regenerate)"]
```

Sources: [frontend/src/App.tsx:338-391]()

## State Management

The application uses Zustand for state management, with two main stores:

1. **AppStore**: Manages the application state, update instructions, and select/edit mode
2. **ProjectStore**: Manages project-related data, including commits, code variants, and execution consoles

### AppStore Structure

The AppStore handles the overall application state, including the current mode (INITIAL, CODING, CODE_READY) and UI-related functionality.

### ProjectStore Structure

The ProjectStore maintains the project's code history, variants, and execution state. It follows a commit-based approach for tracking changes.

```mermaid
classDiagram
    class AppStore {
        appState: AppState
        updateInstruction: string
        isInSelectAndEditMode: boolean
        selectedElement: HTMLElement | null
        setAppState()
        setUpdateInstruction()
        enableInSelectAndEditMode()
        disableInSelectAndEditMode()
    }

    class ProjectStore {
        inputMode: "image" | "video"
        isImportedFromCode: boolean
        referenceImages: string[]
        commits: Record~string, Commit~
        head: CommitHash | null
        executionConsoles: Record~number, string[]~
        addCommit()
        removeCommit()
        appendCommitCode()
        setCommitCode()
        setHead()
    }

    class Commit {
        hash: CommitHash
        parentHash: CommitHash | null
        dateCreated: Date
        isCommitted: boolean
        variants: Variant[]
        selectedVariantIndex: number
        type: "ai_create" | "ai_edit" | "code_create"
    }

    class Variant {
        code: string
    }

    ProjectStore --> Commit: contains
    Commit --> Variant: contains
```

Sources: [frontend/src/store/project-store.ts:4-149](), [frontend/src/components/commits/types.ts:1-37]()

## State Transition Flow

The application transitions between states as users upload screenshots, generate code, and request updates. The following diagram shows the key state transitions and their triggers:

```mermaid
stateDiagram-v2
    [*] --> INITIAL
    INITIAL --> CODING: Upload screenshot/URL
    INITIAL --> CODE_READY: Import code
    CODING --> CODE_READY: Code generation complete
    CODE_READY --> CODING: Request code update
    CODING --> INITIAL: Cancel/Error
    CODE_READY --> INITIAL: Reset
```

Sources: [frontend/src/App.tsx:109-166](), [frontend/src/App.tsx:231-297]()

## Code Generation and Update Flow

When a user uploads a screenshot or provides a URL, the frontend initiates the code generation process through a series of function calls and state updates.

```mermaid
sequenceDiagram
    participant User
    participant Components
    participant AppStore
    participant ProjectStore
    participant WebSocket

    User->>Components: Upload screenshot
    Components->>ProjectStore: setReferenceImages()
    Components->>AppStore: setAppState(CODING)
    Components->>ProjectStore: createCommit()
    Components->>ProjectStore: addCommit()
    Components->>ProjectStore: setHead()
    Components->>WebSocket: generateCode()

    WebSocket-->>ProjectStore: appendCommitCode()
    WebSocket-->>ProjectStore: appendExecutionConsole()
    WebSocket-->>AppStore: setAppState(CODE_READY)

    User->>Components: Enter update instruction
    Components->>AppStore: setUpdateInstruction()
    Components->>AppStore: setAppState(CODING)
    Components->>ProjectStore: createCommit()
    Components->>ProjectStore: addCommit()
    Components->>ProjectStore: setHead()
    Components->>WebSocket: generateCode()
```

Sources: [frontend/src/App.tsx:168-228](), [frontend/src/App.tsx:231-297]()

## Version Control System

The Screenshot-to-Code application implements a Git-like version control system to track changes to the generated code. This system is built around the concept of commits, which represent snapshots of the code at different points in time.

### Commit Structure

Each commit contains:
- A unique hash identifier
- Reference to its parent commit (or null for the initial commit)
- Creation timestamp
- Flag indicating whether it's committed (finalized)
- Array of code variants
- Selected variant index
- Type of commit (ai_create, ai_edit, code_create)

```mermaid
flowchart LR
    subgraph "Commit History Structure"
        C1["Commit (ai_create)"] --> C2["Commit (ai_edit)"]
        C2 --> C3["Commit (ai_edit)"]
    end

    subgraph "Commit Details"
        Commit["Commit"] --> Hash["hash: string"]
        Commit --> ParentHash["parentHash: string"]
        Commit --> Type["type: ai_create|ai_edit|code_create"]
        Commit --> Variants["variants: Array of code versions"]
        Commit --> SelectedVariant["selectedVariantIndex: number"]
        Commit --> IsCommitted["isCommitted: boolean"]
    end
```

Sources: [frontend/src/components/commits/types.ts:1-37](), [frontend/src/components/commits/utils.ts:1-32]()

### Variants Management

The system supports generating multiple versions (variants) of code for the same input, allowing users to select their preferred implementation.

```mermaid
flowchart TD
    Commit["Current Commit"] --> Variant1["Variant 1"]
    Commit --> Variant2["Variant 2"]

    Variant1 --> |User selects| SelectedVariant["Selected Variant"]
    Variant2 --> |User selects| SelectedVariant

    SelectedVariant --> |Updates| NextCommit["Next Commit"]
```

Sources: [frontend/src/components/variants/Variants.tsx:1-43](), [frontend/src/store/project-store.ts:114-132]()

## User Interface Components

The application's UI is divided into distinct components that serve specific purposes in the workflow:

### StartPane

The StartPane is displayed when the application is in the INITIAL state. It provides options for:
- Uploading a screenshot
- Entering a URL
- Importing existing code

### PreviewPane

The PreviewPane displays the generated code and its rendered output. It includes:
- Code editor with syntax highlighting
- Visual preview of the rendered HTML
- Controls for code manipulation

### Sidebar

The Sidebar provides tools for code refinement and history navigation:
- Update instruction input
- Variant selection
- Version history navigation
- Controls for regeneration and reset

## Data Flow and State Updates

The application's data flow follows a unidirectional pattern, where user actions trigger state updates that propagate to the UI:

```mermaid
flowchart LR
    UserAction["User Action"] --> StoreUpdate["Store Update"]
    StoreUpdate --> UIUpdate["UI Update"]
    UIUpdate --> CodeGeneration["Code Generation"]
    CodeGeneration --> StoreUpdate
```

The key functions that manage this flow include:

- `doCreate`: Handles initial code generation from screenshots
- `doUpdate`: Processes user update instructions
- `doGenerateCode`: Common code generation interface
- `appendCommitCode`/`setCommitCode`: Updates code in the store
- `setAppState`: Updates the application state

Sources: [frontend/src/App.tsx:231-297](), [frontend/src/App.tsx:168-228]()

## Settings Management

The application maintains user settings through the `usePersistedState` hook, allowing preferences to persist across sessions. Settings include:

- API keys for various AI providers
- Selected code generation stack
- Code editor theme
- Image generation preferences
- Model selection

These settings are accessed and modified through the SettingsDialog component.

Sources: [frontend/src/App.tsx:60-73]()

## Technical Implementation

The frontend is built using the following technologies:

| Technology | Purpose |
|------------|---------|
| React      | UI library |
| TypeScript | Type-safe JavaScript |
| Zustand    | State management |
| WebSockets | Real-time communication with backend |
| CodeMirror | Code editor |
| TailwindCSS| Styling |

Sources: [frontend/package.json:15-51]()

## Conclusion

The Screenshot-to-Code frontend architecture employs a component-based structure with centralized state management to create a seamless user experience for converting screenshots to code. The application's state system, version control mechanism, and real-time code generation capabilities allow for an interactive and iterative development process.

---

# Page: Application State Management

# Application State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/components/UpdateImageUpload.tsx](frontend/src/components/UpdateImageUpload.tsx)
- [frontend/src/components/commits/types.ts](frontend/src/components/commits/types.ts)
- [frontend/src/components/commits/utils.ts](frontend/src/components/commits/utils.ts)
- [frontend/src/components/sidebar/Sidebar.tsx](frontend/src/components/sidebar/Sidebar.tsx)
- [frontend/src/components/variants/Variants.tsx](frontend/src/components/variants/Variants.tsx)
- [frontend/src/store/app-store.ts](frontend/src/store/app-store.ts)
- [frontend/src/store/project-store.ts](frontend/src/store/project-store.ts)
- [frontend/src/types.ts](frontend/src/types.ts)

</details>



This document explains how state is managed throughout the Screenshot-to-Code application using Zustand stores and LocalStorage persistence. The application employs a three-layered state architecture:

1. **App Store (`useAppStore`)** - Transient UI state for the current session
2. **Project Store (`useProjectStore`)** - Core project data including commits and variants
3. **LocalStorage** - Persistent user settings that survive page refreshes

For information about the version history system (commits), see page 4.4. For variant switching UI, see page 4.3.

## State Architecture Overview

The application separates state into three distinct layers with clear boundaries:

**State Architecture Diagram**

```mermaid
graph TB
    subgraph Browser["Browser Environment"]
        subgraph ZustandStores["Zustand Stores (In-Memory)"]
            useAppStore["useAppStore<br/>frontend/src/store/app-store.ts"]
            useProjectStore["useProjectStore<br/>frontend/src/store/project-store.ts"]
        end
        
        subgraph Persistence["Browser Storage"]
            LocalStorage["LocalStorage<br/>via usePersistedState hook"]
        end
    end
    
    useAppStore --> AS1["appState: AppState"]
    useAppStore --> AS2["updateInstruction: string"]
    useAppStore --> AS3["updateImages: string[]"]
    useAppStore --> AS4["inSelectAndEditMode: boolean"]
    
    useProjectStore --> PS1["commits: Record<CommitHash, Commit>"]
    useProjectStore --> PS2["head: CommitHash | null"]
    useProjectStore --> PS3["inputMode: 'image' | 'video' | 'text'"]
    useProjectStore --> PS4["referenceImages: string[]"]
    useProjectStore --> PS5["executionConsoles: Record<number, string[]>"]
    useProjectStore --> PS6["initialPrompt: string"]
    
    LocalStorage --> LS1["Settings object"]
    LocalStorage --> LS2["API Keys"]
    LocalStorage --> LS3["editorTheme: EditorTheme"]
    LocalStorage --> LS4["generatedCodeConfig: Stack"]
    LocalStorage --> LS5["codeGenerationModel: CodeGenerationModel"]
    
    AppComponent["App.tsx<br/>Main Component"] --> useAppStore
    AppComponent --> useProjectStore
    AppComponent --> LocalStorage
    
    style useAppStore fill:#fff4e6
    style useProjectStore fill:#e6f3ff
    style LocalStorage fill:#e6ffe6
```

Sources: [frontend/src/store/app-store.ts:1-40](), [frontend/src/store/project-store.ts:1-45](), [frontend/src/App.tsx:66-80]()

## App Store (`useAppStore`)

The `useAppStore` store manages transient UI state that resets on page refresh. This store tracks the current phase of the application and user input for code updates.

### State Properties

| Property | Type | Description |
|----------|------|-------------|
| `appState` | `AppState` | Current application phase: `INITIAL`, `CODING`, or `CODE_READY` |
| `updateInstruction` | `string` | Text input for update instructions (e.g., "Make the button blue") |
| `updateImages` | `string[]` | Array of data URLs for reference images in update requests |
| `inSelectAndEditMode` | `boolean` | Whether select-and-edit mode is active (HTML_TAILWIND/HTML_CSS only) |

### Store Methods

| Method | Parameters | Description |
|--------|-----------|-------------|
| `setAppState` | `state: AppState` | Transitions application to a new phase |
| `setUpdateInstruction` | `instruction: string` | Updates the text instruction |
| `setUpdateImages` | `images: string[]` | Sets reference images for updates |
| `toggleInSelectAndEditMode` | - | Toggles select-and-edit mode on/off |
| `disableInSelectAndEditMode` | - | Disables select-and-edit mode |

**AppStore Interface Diagram**

```mermaid
classDiagram
    class useAppStore {
        +AppState appState
        +string updateInstruction
        +string[] updateImages
        +boolean inSelectAndEditMode
        +setAppState(state)
        +setUpdateInstruction(instruction)
        +setUpdateImages(images)
        +toggleInSelectAndEditMode()
        +disableInSelectAndEditMode()
    }
    
    class AppState {
        <<enumeration>>
        INITIAL
        CODING
        CODE_READY
    }
    
    useAppStore --> AppState
    
    note for useAppStore "Defined in frontend/src/store/app-store.ts"
    note for AppState "Defined in frontend/src/types.ts"
```

### AppState Transitions

The `appState` property follows this lifecycle:

```mermaid
stateDiagram-v2
    [*] --> INITIAL: App loads
    
    INITIAL --> CODING: doCreate() or doCreateFromText()
    INITIAL --> CODE_READY: importFromCode()
    
    CODING --> CODE_READY: onComplete callback
    CODING --> INITIAL: cancelCodeGenerationAndReset()
    
    CODE_READY --> CODING: doUpdate()
    CODE_READY --> INITIAL: reset()
    
    note right of INITIAL: Shows StartPane<br/>User selects input
    note right of CODING: Shows code streaming<br/>Cancel button visible
    note right of CODE_READY: Shows PreviewPane<br/>Update UI available
```

Sources: [frontend/src/store/app-store.ts:1-40](), [frontend/src/types.ts:22-26](), [frontend/src/App.tsx:104-118](), [frontend/src/App.tsx:170-237]()

## Project Store (`useProjectStore`)

The `useProjectStore` store manages the core project data including all generated code, version history, and execution state. This store resets on page refresh.

### State Properties

| Category | Property | Type | Description |
|----------|----------|------|-------------|
| **Inputs** | `inputMode` | `"image" \| "video" \| "text"` | Type of input used to create project |
| | `isImportedFromCode` | `boolean` | Whether project was imported from existing code |
| | `referenceImages` | `string[]` | Data URLs of reference images/videos |
| | `initialPrompt` | `string` | Initial text prompt (when `inputMode === "text"`) |
| **Outputs** | `commits` | `Record<CommitHash, Commit>` | All commits indexed by hash |
| | `head` | `CommitHash \| null` | Currently viewed commit hash |
| | `executionConsoles` | `Record<number, string[]>` | Console output lines per variant index |

### Store Methods

**Commit Management**

| Method | Parameters | Description |
|--------|-----------|-------------|
| `addCommit` | `commit: Commit` | Adds new commit, marks existing commits as `isCommitted: true` |
| `removeCommit` | `hash: CommitHash` | Removes commit from `commits` record |
| `resetCommits` | - | Clears all commits (`commits = {}`) |
| `setHead` | `hash: CommitHash` | Sets currently viewed commit |
| `resetHead` | - | Resets head to `null` |

**Variant Code Management**

| Method | Parameters | Description |
|--------|-----------|-------------|
| `appendCommitCode` | `hash, numVariant, code` | Appends token to variant's code (streaming) |
| `setCommitCode` | `hash, numVariant, code` | Replaces variant's code entirely |
| `updateSelectedVariantIndex` | `hash, index` | Changes which variant is displayed |
| `updateVariantStatus` | `hash, numVariant, status, errorMessage?` | Updates variant status (generating/complete/error/cancelled) |
| `resizeVariants` | `hash, count` | Resizes variants array to match backend count |

**Execution Console**

| Method | Parameters | Description |
|--------|-----------|-------------|
| `appendExecutionConsole` | `variantIndex, line` | Adds console output line to specific variant |
| `resetExecutionConsoles` | - | Clears all console output |

**ProjectStore Structure Diagram**

```mermaid
classDiagram
    class useProjectStore {
        +string inputMode
        +boolean isImportedFromCode
        +string[] referenceImages
        +string initialPrompt
        +Record~CommitHash,Commit~ commits
        +CommitHash head
        +Record~number,string[]~ executionConsoles
        +addCommit(commit)
        +removeCommit(hash)
        +appendCommitCode(hash, variant, code)
        +setCommitCode(hash, variant, code)
        +updateSelectedVariantIndex(hash, index)
        +updateVariantStatus(hash, variant, status, error)
        +resizeVariants(hash, count)
        +setHead(hash)
        +appendExecutionConsole(variantIndex, line)
    }
    
    class Commit {
        +CommitHash hash
        +CommitHash parentHash
        +Date dateCreated
        +boolean isCommitted
        +Variant[] variants
        +number selectedVariantIndex
        +CommitType type
    }
    
    class Variant {
        +string code
        +VariantStatus status
        +string errorMessage
    }
    
    class VariantStatus {
        <<enumeration>>
        generating
        complete
        cancelled
        error
    }
    
    useProjectStore --> "0..*" Commit : commits
    Commit --> "1..*" Variant : variants
    Variant --> VariantStatus
    
    note for useProjectStore "frontend/src/store/project-store.ts"
    note for Commit "frontend/src/components/commits/types.ts"
```

### Commit-Based Version Control

The store implements a git-like version control system where each code generation creates a `Commit` object. See page 4.4 for details on commit types (`ai_create`, `ai_edit`, `code_create`) and history traversal.

Sources: [frontend/src/store/project-store.ts:1-219](), [frontend/src/components/commits/types.ts:1-40]()

## Settings and LocalStorage Persistence

User preferences are persisted to browser LocalStorage using the `usePersistedState` hook. This allows settings to survive page refreshes while keeping Zustand stores ephemeral.

### Settings Object

The `Settings` object contains all user preferences:

| Property | Type | Description |
|----------|------|-------------|
| `openAiApiKey` | `string \| null` | OpenAI API key for GPT models |
| `openAiBaseURL` | `string \| null` | Custom OpenAI base URL (optional) |
| `anthropicApiKey` | `string \| null` | Anthropic API key for Claude models |
| `screenshotOneApiKey` | `string \| null` | ScreenshotOne API key for URL capture |
| `isImageGenerationEnabled` | `boolean` | Whether to generate placeholder images |
| `editorTheme` | `EditorTheme` | Code editor theme (COBALT or ESPRESSO) |
| `generatedCodeConfig` | `Stack` | Target technology stack for code generation |
| `codeGenerationModel` | `CodeGenerationModel` | Selected LLM model |
| `isTermOfServiceAccepted` | `boolean` | TOS acceptance status (hosted version only) |

### usePersistedState Hook

The hook provides LocalStorage persistence with this signature:

```typescript
const [settings, setSettings] = usePersistedState<Settings>(
  defaultValue,
  "setting" // LocalStorage key
);
```

**Settings Persistence Flow**

```mermaid
sequenceDiagram
    participant User
    participant SettingsDialog
    participant usePersistedState
    participant LocalStorage
    participant App

    User->>SettingsDialog: Change model or stack
    SettingsDialog->>usePersistedState: setSettings(newSettings)
    usePersistedState->>LocalStorage: localStorage.setItem("setting", JSON)
    usePersistedState->>App: Re-render with new settings
    
    Note over LocalStorage: Page refresh
    
    App->>usePersistedState: Initialize hook
    usePersistedState->>LocalStorage: localStorage.getItem("setting")
    LocalStorage-->>usePersistedState: JSON string
    usePersistedState-->>App: Parsed settings object
```

### Default Settings

When the app loads for the first time, these defaults are used:

```typescript
{
  openAiApiKey: null,
  openAiBaseURL: null,
  anthropicApiKey: null,
  screenshotOneApiKey: null,
  isImageGenerationEnabled: true,
  editorTheme: EditorTheme.COBALT,
  generatedCodeConfig: Stack.HTML_TAILWIND,
  codeGenerationModel: CodeGenerationModel.CLAUDE_4_5_SONNET_2025_09_29,
  isTermOfServiceAccepted: false,
}
```

These defaults are defined at [frontend/src/App.tsx:66-80]() and passed to `usePersistedState`.

Sources: [frontend/src/App.tsx:66-80](), [frontend/src/types.ts:9-20](), [frontend/src/hooks/usePersistedState.ts]()

## Component State Consumption

Different UI components consume state from stores based on their responsibilities:

**State Consumption Diagram**

```mermaid
graph TB
    subgraph Stores["Zustand Stores"]
        useAppStore
        useProjectStore
    end
    
    subgraph Persistence["LocalStorage"]
        Settings
    end
    
    App["App.tsx<br/>(Main Orchestrator)"]
    
    subgraph ConditionalUI["Conditional Rendering (based on appState)"]
        StartPane["StartPane.tsx<br/>appState === INITIAL"]
        PreviewPane["PreviewPane.tsx<br/>appState === CODING or CODE_READY"]
    end
    
    subgraph SidebarComponents["Sidebar Components"]
        Sidebar["Sidebar.tsx"]
        Variants["Variants.tsx"]
        HistoryDisplay["HistoryDisplay.tsx"]
        UpdateUI["Update Textarea & Button"]
    end
    
    App --> useAppStore
    App --> useProjectStore
    App --> Settings
    
    App --> StartPane
    App --> PreviewPane
    
    StartPane --> Settings
    PreviewPane --> useProjectStore
    PreviewPane --> Settings
    
    App --> Sidebar
    Sidebar --> useAppStore
    Sidebar --> useProjectStore
    
    Sidebar --> Variants
    Sidebar --> HistoryDisplay
    Sidebar --> UpdateUI
    
    Variants --> useProjectStore
    HistoryDisplay --> useProjectStore
    UpdateUI --> useAppStore
    UpdateUI --> useProjectStore
```

### Key Component Patterns

**App.tsx** - Main orchestrator that:
- Reads from both stores: `const { appState, ... } = useAppStore()`
- Manages code generation flow via `doCreate()`, `doUpdate()`, `regenerate()`
- Conditionally renders `StartPane` or `PreviewPane` based on `appState`
- Persists settings via `usePersistedState`

**Sidebar.tsx** - Control panel that:
- Reads `updateInstruction` and `updateImages` from `useAppStore`
- Reads `head`, `commits`, `referenceImages` from `useProjectStore`
- Displays current variant code via `commits[head].variants[selectedVariantIndex].code`
- Shows/hides UI elements based on `appState` and variant status

**Variants.tsx** - Variant switcher that:
- Reads `commits[head].variants` from `useProjectStore`
- Calls `updateSelectedVariantIndex()` to switch variants
- Implements keyboard shortcuts (Alt+1-9) for quick switching

**PreviewPane.tsx** - Code display that:
- Reads current code from `commits[head].variants[selectedVariantIndex]`
- Switches between desktop/mobile preview and raw code view
- Provides download and reset functionality

Sources: [frontend/src/App.tsx:27-64](), [frontend/src/components/sidebar/Sidebar.tsx:23-70](), [frontend/src/components/variants/Variants.tsx:5-21]()

## Code Generation State Flow

This diagram shows how state is updated during code generation:

**Code Generation Flow with State Updates**

```mermaid
sequenceDiagram
    participant User
    participant App as App.tsx
    participant useAppStore
    participant useProjectStore
    participant generateCode
    participant WebSocket
    
    User->>App: Upload image or enter text
    App->>useProjectStore: setReferenceImages(images)
    App->>useProjectStore: setInputMode("image")
    
    App->>useAppStore: setAppState(AppState.CODING)
    
    App->>useProjectStore: Create new commit via createCommit()
    Note over useProjectStore: Commit has variants: [{code: ""}, ...]
    App->>useProjectStore: addCommit(commit)
    App->>useProjectStore: setHead(commit.hash)
    
    App->>generateCode: doGenerateCode(params)
    generateCode->>WebSocket: Connect to /generate-code
    
    WebSocket-->>generateCode: variantCount message (3)
    generateCode->>useProjectStore: resizeVariants(commit.hash, 3)
    
    loop For each code token
        WebSocket-->>generateCode: chunk message
        generateCode->>useProjectStore: appendCommitCode(hash, variantIndex, token)
        Note over User: UI shows streaming code
    end
    
    WebSocket-->>generateCode: variantComplete message
    generateCode->>useProjectStore: updateVariantStatus(hash, variant, "complete")
    
    WebSocket-->>generateCode: setCode message (final)
    generateCode->>useProjectStore: setCommitCode(hash, variantIndex, finalCode)
    
    WebSocket-->>generateCode: All variants complete
    generateCode->>useAppStore: setAppState(AppState.CODE_READY)
    
    Note over User: Update UI becomes available
    
    User->>App: Enter update instruction
    App->>useAppStore: setUpdateInstruction(text)
    User->>App: Click Update button
    
    App->>useAppStore: setAppState(AppState.CODING)
    App->>useProjectStore: Create new commit (type: "ai_edit")
    App->>useProjectStore: addCommit(newCommit)
    App->>useProjectStore: setHead(newCommit.hash)
    
    Note over useProjectStore: Previous commit now marked isCommitted: true
    
    App->>generateCode: doGenerateCode(updateParams)
    Note over WebSocket: Repeat streaming process
```

### Key State Mutations

**During Commit Creation** ([frontend/src/App.tsx:182-208]()):
```typescript
const commit = createCommit({
  type: "ai_create",
  parentHash: null,
  variants: Array(4).fill(null).map(() => ({ code: "" })),
  inputs: params.prompt
});
addCommit(commit);  // Marks all existing commits as isCommitted: true
setHead(commit.hash);
```

**During Code Streaming** ([frontend/src/App.tsx:210-237]()):
```typescript
onChange: (token, variantIndex) => {
  appendCommitCode(commit.hash, variantIndex, token);
},
onVariantComplete: (variantIndex) => {
  updateVariantStatus(commit.hash, variantIndex, "complete");
},
onVariantCount: (count) => {
  resizeVariants(commit.hash, count);
}
```

Sources: [frontend/src/App.tsx:170-237](), [frontend/src/App.tsx:241-270](), [frontend/src/generateCode.ts]()

## Code Generation State Flow

The following diagram illustrates how state is managed during the code generation process:

```mermaid
sequenceDiagram
    participant User
    participant App as App Component
    participant AppStore
    participant ProjectStore
    participant Backend
    
    User->>App: Upload screenshot/URL
    App->>ProjectStore: setReferenceImages(images)
    App->>ProjectStore: setInputMode(mode)
    App->>AppStore: setAppState(CODING)
    
    App->>ProjectStore: Create new commit
    App->>ProjectStore: Set head to new commit
    
    App->>Backend: Request code generation
    
    loop Code Generation
        Backend->>App: Stream code chunks
        App->>ProjectStore: appendCommitCode(hash, variant, chunk)
        App->>ProjectStore: appendExecutionConsole(line)
    end
    
    App->>AppStore: setAppState(CODE_READY)
    
    opt User updates code
        User->>App: Enter update instruction
        App->>AppStore: setUpdateInstruction(instruction)
        App->>ProjectStore: Create new commit
        App->>ProjectStore: Set head to new commit
        App->>Backend: Request code update
        
        loop Code Update
            Backend->>App: Stream updated code chunks
            App->>ProjectStore: appendCommitCode(hash, variant, chunk)
        end
        
        App->>AppStore: setAppState(CODE_READY)
        App->>AppStore: setUpdateInstruction("")
    end
```

Sources: [frontend/src/App.tsx:169-228](), [frontend/src/App.tsx:231-296]()

## Component State Usage

Different components in the application consume state from the stores in specific ways:

### App Component

The App component is the main component that orchestrates the entire application. It:
1. Consumes state from both `useAppStore` and `useProjectStore`
2. Manages high-level application flow
3. Handles code generation and updates
4. Renders different UI based on the current `appState`

Sources: [frontend/src/App.tsx:27-57](), [frontend/src/App.tsx:338-394]()

### Sidebar Component

The Sidebar component displays various controls and information depending on the application state:
1. In `CODING` state: Shows a spinner, execution console, and code preview
2. In `CODE_READY` state: Shows the update instruction input, update button, regenerate button, and select/edit toggle

Sources: [frontend/src/components/sidebar/Sidebar.tsx:23-175]()

### Variants Component

The Variants component allows users to select between different generated code variants:
1. Consumes the current commit and variants from `useProjectStore`
2. Displays a grid of variant options
3. Updates the selected variant index when a user selects a different variant

Sources: [frontend/src/components/variants/Variants.tsx:1-42]()

### PreviewPane Component

The PreviewPane component displays the generated code in different formats:
1. Consumes the current code from `useProjectStore`
2. Provides tabs for desktop preview, mobile preview, and code view
3. Includes buttons for resetting and downloading the code when it's ready

Sources: [frontend/src/components/preview/PreviewPane.tsx:12-97]()

## Conclusion

The state management system in Screenshot-to-Code provides a clean separation of concerns, with the App Store handling application-wide state and the Project Store managing project-specific state. This organization makes it easy to track changes to the generated code, manage variants, and provide a smooth user experience throughout the code generation and update process.

---

# Page: Core UI Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/ImageUpload.tsx](frontend/src/components/ImageUpload.tsx)
- [frontend/src/components/UpdateImageUpload.tsx](frontend/src/components/UpdateImageUpload.tsx)
- [frontend/src/components/UrlInputSection.tsx](frontend/src/components/UrlInputSection.tsx)
- [frontend/src/components/preview/extractHtml.ts](frontend/src/components/preview/extractHtml.ts)
- [frontend/src/components/preview/simpleHash.ts](frontend/src/components/preview/simpleHash.ts)
- [frontend/src/components/sidebar/Sidebar.tsx](frontend/src/components/sidebar/Sidebar.tsx)
- [frontend/src/components/ui/tabs.tsx](frontend/src/components/ui/tabs.tsx)
- [frontend/src/hooks/useThrottle.ts](frontend/src/hooks/useThrottle.ts)
- [frontend/src/store/app-store.ts](frontend/src/store/app-store.ts)
- [frontend/src/urls.ts](frontend/src/urls.ts)

</details>



This document provides a detailed overview of the user interface components in the Screenshot-to-Code application. It focuses on the structure, relationships, and interactions between UI elements that users directly interact with. For information about state management that powers these components, see [State Management](#3.2).

## UI Component Architecture

The Screenshot-to-Code frontend is built with a state-driven architecture where different UI components are displayed based on the current application state. The main application states are defined in the `AppState` enum, which includes `INITIAL`, `CODING`, and `CODE_READY` states.

```mermaid
flowchart TB
    subgraph "AppState Transitions"
        INITIAL["INITIAL: Upload UI"]
        CODING["CODING: Processing UI"]
        CODE_READY["CODE_READY: Result UI"]
        
        INITIAL -->|"Upload image/URL/code"| CODING
        CODING -->|"Generation complete"| CODE_READY
        CODE_READY -->|"Reset"| INITIAL
        CODE_READY -->|"Update instruction"| CODING
    end
    
    subgraph "UI Components by State"
        INITIAL_COMPS["ImageUpload
        UrlInputSection
        ImportCodeSection"]
        
        CODING_COMPS["CodePreview
        CodingSpinner
        CancelButton"]
        
        CODE_READY_COMPS["PreviewPane
        UpdateInstructionArea
        HistoryDisplay
        Variants"]
    end
    
    INITIAL --- INITIAL_COMPS
    CODING --- CODING_COMPS
    CODE_READY --- CODE_READY_COMPS
```

Sources: [frontend/src/store/app-store.ts:1-31](), [frontend/src/components/sidebar/Sidebar.tsx:1-179](), [frontend/src/components/preview/PreviewPane.tsx:1-99]()

## Primary UI Containers

The application UI is organized into two main container components that manage the display of various UI elements based on application state:

1. **PreviewPane**: Main display area that shows the generated code preview
2. **Sidebar**: Contains controls, history, and additional information

```mermaid
flowchart TD
    subgraph "Main UI Containers"
        App["App Component"]
        PreviewPane["PreviewPane
        - Desktop/Mobile/Code views
        - Download button
        - Reset button"]
        
        Sidebar["Sidebar Component
        - Variants
        - Update Instructions
        - Reference Images
        - History Display"]
        
        App --> PreviewPane
        App --> Sidebar
    end
```

Sources: [frontend/src/components/preview/PreviewPane.tsx:1-99](), [frontend/src/components/sidebar/Sidebar.tsx:1-179]()

## Input Components

The application provides three methods for users to input content for code generation:

### ImageUpload Component

The `ImageUpload` component allows users to upload screenshot images or video recordings by drag-and-drop or file selection.

```mermaid
flowchart TD
    ImageUpload["ImageUpload Component"]
    Dropzone["React Dropzone"]
    ScreenRecorder["ScreenRecorder"]
    
    ImageUpload --> Dropzone
    ImageUpload --> ScreenRecorder
    
    Dropzone -->|"onDrop"| ProcessFile["Process File
    - Create preview
    - Convert to dataURL
    - Set reference images"]
    
    ScreenRecorder -->|"when recording complete"| SetReferenceImages["setReferenceImages()"]
```

Key features:
- Uses `react-dropzone` for drag-and-drop file uploads
- Supports image formats (PNG, JPEG) and video formats (MOV, MP4, WEBM)
- File size limit of 20MB
- Displays upload progress and error messages using `react-hot-toast`
- Includes embedded screen recorder functionality for capturing website interactions

Sources: [frontend/src/components/ImageUpload.tsx:1-195]()

### UrlInputSection Component

The `UrlInputSection` component allows users to input a URL to capture a screenshot for code generation.

```mermaid
flowchart TD
    UrlInputSection["UrlInputSection Component"]
    UrlInput["URL Input Field"]
    CaptureButton["Capture Button"]
    
    UrlInputSection --> UrlInput
    UrlInputSection --> CaptureButton
    
    CaptureButton -->|"onClick"| TakeScreenshot["takeScreenshot()
    - Validate API key
    - Send to backend
    - Process response"]
    
    TakeScreenshot -->|"API request"| BackendAPI["/api/screenshot Endpoint"]
    BackendAPI -->|"response"| SetReferenceImages["doCreate() with URL"]
```

Key features:
- Requires a ScreenshotOne API key (configurable in settings)
- Sends request to backend `/api/screenshot` endpoint
- Shows loading states during screenshot capture
- Error handling with user feedback

Sources: [frontend/src/components/UrlInputSection.tsx:1-78]()

### ImportCodeSection Component

The `ImportCodeSection` component allows users to import existing HTML code for modification.

```mermaid
flowchart TD
    ImportCodeSection["ImportCodeSection Component"]
    Dialog["Dialog Component"]
    TextArea["Code Textarea"]
    StackSelection["OutputSettingsSection"]
    ImportButton["Import Button"]
    
    ImportCodeSection --> Dialog
    Dialog --> TextArea
    Dialog --> StackSelection
    Dialog --> ImportButton
    
    ImportButton -->|"onClick"| ValidateAndImport["doImport()
    - Validate code
    - Validate stack
    - Call importFromCode()"]
```

Key features:
- Modal dialog implementation using the UI Dialog component
- Code input area via textarea
- Stack selection (HTML+Tailwind, React, etc.)
- Input validation before processing

Sources: [frontend/src/components/ImportCodeSection.tsx:1-76]()

## Output Components

### PreviewPane Component

The `PreviewPane` component is the main display area for viewing generated code output in different formats.

```mermaid
flowchart TD
    PreviewPane["PreviewPane Component"]
    TabsList["TabsList (Desktop/Mobile/Code)"]
    ActionButtons["Action Buttons
    - Reset
    - Download"]
    
    PreviewPane --> TabsList
    PreviewPane --> ActionButtons
    
    TabsList --> DesktopView["Desktop Preview Tab"]
    TabsList --> MobileView["Mobile Preview Tab"]
    TabsList --> CodeView["Code Tab"]
    
    DesktopView --> PreviewComponent["PreviewComponent (device='desktop')"]
    MobileView --> PreviewComponent["PreviewComponent (device='mobile')"]
    CodeView --> CodeTab["CodeTab Component"]
```

Key features:
- Tab-based interface for different viewing modes
- Desktop/Mobile preview tabs render the code in different viewport sizes
- Code tab displays formatted HTML/CSS/JS
- Download button to save generated code
- Reset button to start over

Sources: [frontend/src/components/preview/PreviewPane.tsx:1-99](), [frontend/src/components/ui/tabs.tsx:1-53]()

## Sidebar Components

### Sidebar Component

The `Sidebar` component serves as a container for several key UI elements that change based on the application state.

```mermaid
flowchart TD
    Sidebar["Sidebar Component"]
    
    subgraph "AppState.CODING"
        CodingUI["- Coding status spinner
        - Execution console output
        - Code preview
        - Cancel button"]
    end
    
    subgraph "AppState.CODE_READY"
        ReadyUI["- Update instruction textarea
        - Update button
        - Regenerate button 
        - Select/Edit mode toggle"]
    end
    
    Sidebar --> Variants["Variants Component"]
    Sidebar --> CodingUI
    Sidebar --> ReadyUI
    Sidebar --> ReferenceImages["Reference Image Display"]
    Sidebar --> HistoryDisplay["History Display Component"]
```

Key states and components:
- In `CODING` state: Shows loading spinner, execution status, and cancel button
- In `CODE_READY` state: Shows update instruction input, update button, and regenerate option
- Always shows variants component at the top for switching between code variants
- Displays reference images (screenshots/videos) that were uploaded
- Shows commit history at the bottom

Sources: [frontend/src/components/sidebar/Sidebar.tsx:1-179]()

### Update Instruction Interface

When in the `CODE_READY` state, the sidebar displays an interface for users to enter instructions for updating the generated code.

```mermaid
flowchart TD
    UpdateInterface["Update Instruction Interface"]
    Textarea["Instruction Textarea"]
    UpdateButton["Update Button"]
    RegenerateButton["Regenerate Button"]
    SelectEditToggle["Select & Edit Mode Toggle"]
    
    UpdateInterface --> Textarea
    UpdateInterface --> UpdateButton
    UpdateInterface --> RegenerateButton
    UpdateInterface --> SelectEditToggle
    
    Textarea -->|"onChange"| StoreInstruction["setUpdateInstruction()"]
    Textarea -->|"Enter key"| DoUpdate["doUpdate()"]
    UpdateButton -->|"onClick"| DoUpdate
    RegenerateButton -->|"onClick"| Regenerate["regenerate()"]
```

Key functionality:
- Text area for entering natural language update instructions
- Update button to submit instructions (with Enter key shortcut)
- Regenerate button to regenerate code from scratch
- Toggle for Select & Edit mode (when feature is enabled)

Sources: [frontend/src/components/sidebar/Sidebar.tsx:87-121](), [frontend/src/store/app-store.ts:9-25]()

## State and Data Flow

The UI components are driven by state stored in Zustand stores. The key stores that control the UI are:

1. **AppStore**: Controls the application state (`INITIAL`, `CODING`, `CODE_READY`) and UI modes
   - Manages update instruction text
   - Controls select and edit mode state
   
2. **ProjectStore**: Manages project-specific data
   - Tracks reference images
   - Manages input mode (image/video)
   - Stores commit history and variants

```mermaid
flowchart TD
    subgraph "UI State Management"
        AppStore["useAppStore
        - appState
        - updateInstruction
        - inSelectAndEditMode"]
        
        ProjectStore["useProjectStore
        - referenceImages
        - inputMode
        - commits
        - head"]
    end
    
    subgraph "UI Components"
        ImageUpload["ImageUpload"]
        Sidebar["Sidebar"]
        PreviewPane["PreviewPane"]
    end
    
    AppStore -->|"Controls visible components"| UI["UI Rendering Logic"]
    ProjectStore -->|"Provides data to display"| UI
    
    UI --> ImageUpload
    UI --> Sidebar
    UI --> PreviewPane
    
    ImageUpload -->|"Updates"| ProjectStore
    Sidebar -->|"Updates"| AppStore
    Sidebar -->|"Updates"| ProjectStore
```

Sources: [frontend/src/store/app-store.ts:1-31](), [frontend/src/components/sidebar/Sidebar.tsx:31-34](), [frontend/src/components/preview/PreviewPane.tsx:25-36]()

## User Interaction Flow

The following diagram illustrates the typical user interaction flow through the application UI:

```mermaid
sequenceDiagram
    participant User
    participant InputUI as "Input UI Components"
    participant AppState as "App State"
    participant PreviewUI as "Preview UI Components"
    
    User->>InputUI: Upload image/URL/Import code
    InputUI->>AppState: Set reference images
    AppState->>AppState: Change to CODING state
    AppState->>PreviewUI: Display loading UI
    
    Note over AppState: Backend processing occurs
    
    AppState->>AppState: Change to CODE_READY state
    AppState->>PreviewUI: Display generated code
    
    User->>PreviewUI: Enter update instruction
    PreviewUI->>AppState: Store instruction
    PreviewUI->>AppState: Change to CODING state
    
    Note over AppState: Backend processing occurs
    
    AppState->>AppState: Change to CODE_READY state 
    AppState->>PreviewUI: Display updated code
    
    User->>PreviewUI: Download code or reset
```

Sources: [frontend/src/components/sidebar/Sidebar.tsx:1-179](), [frontend/src/components/preview/PreviewPane.tsx:1-99](), [frontend/src/store/app-store.ts:1-31]()

## Component Summary Table

| Component | File Path | Purpose | Key Props |
|-----------|-----------|---------|-----------|
| ImageUpload | frontend/src/components/ImageUpload.tsx | Handles image/video uploads | setReferenceImages |
| UrlInputSection | frontend/src/components/UrlInputSection.tsx | Captures screenshots from URLs | screenshotOneApiKey, doCreate |
| ImportCodeSection | frontend/src/components/ImportCodeSection.tsx | Imports existing code | importFromCode |
| PreviewPane | frontend/src/components/preview/PreviewPane.tsx | Displays generated code in various modes | doUpdate, reset, settings |
| Sidebar | frontend/src/components/sidebar/Sidebar.tsx | Contains controls and additional information | doUpdate, regenerate, cancelCodeGeneration |
| Variants | frontend/src/components/variants/Variants.tsx | Displays code variants | (uses project store) |
| HistoryDisplay | frontend/src/components/history/HistoryDisplay.tsx | Shows commit history | shouldDisableReverts |

Sources: [frontend/src/components/ImageUpload.tsx:54-59](), [frontend/src/components/UrlInputSection.tsx:7-11](), [frontend/src/components/ImportCodeSection.tsx:17-19](), [frontend/src/components/preview/PreviewPane.tsx:18-22](), [frontend/src/components/sidebar/Sidebar.tsx:16-21]()

---

# Page: Variant System

# Variant System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/llm.py](backend/llm.py)
- [backend/routes/generate_code.py](backend/routes/generate_code.py)
- [backend/run_evals.py](backend/run_evals.py)
- [design-docs/variant-system.md](design-docs/variant-system.md)
- [frontend/src/components/commits/types.ts](frontend/src/components/commits/types.ts)
- [frontend/src/components/commits/utils.ts](frontend/src/components/commits/utils.ts)
- [frontend/src/components/variants/Variants.tsx](frontend/src/components/variants/Variants.tsx)
- [frontend/src/lib/models.ts](frontend/src/lib/models.ts)
- [frontend/src/store/project-store.ts](frontend/src/store/project-store.ts)
- [frontend/src/tests/qa.test.ts](frontend/src/tests/qa.test.ts)

</details>



## Purpose and Scope

The Variant System generates multiple code implementations in parallel from a single user request, allowing users to compare different AI-generated outputs and select the best option. The system is fully scalable and adapts to any number of variants by changing a single configuration value.

This document covers variant generation, model selection, parallel processing, frontend UI adaptation, and state management. For information about the overall code generation workflow, see [Code Generation Workflow](#4.5). For details about the pipeline architecture that executes variant generation, see [Code Generation Pipeline](#5.1).

---

## System Configuration

The entire variant system scales from a single configuration value:

```python
NUM_VARIANTS = 3  # backend/config.py
```

Changing `NUM_VARIANTS` automatically scales:
- Model selection cycling
- Backend parallel task execution
- Frontend grid layout
- State management array sizes
- WebSocket message handling

**Sources:** [backend/config.py:13](), [backend/routes/generate_code.py:13]()

---

## Architecture Overview

The following diagram shows how variant generation flows from configuration through backend processing to frontend display:

```mermaid
graph TB
    subgraph "Configuration"
        Config["NUM_VARIANTS<br/>(backend/config.py)"]
    end
    
    subgraph "Backend Pipeline"
        StatusBroadcast["StatusBroadcastMiddleware<br/>sends variantCount message"]
        ModelSelection["ModelSelectionStage<br/>_get_variant_models()"]
        ParallelGen["ParallelGenerationStage<br/>process_variants()"]
    end
    
    subgraph "WebSocket Protocol"
        WS1["variantCount message"]
        WS2["chunk messages<br/>(per variant)"]
        WS3["setCode + variantComplete<br/>(per variant)"]
        WS4["variantError<br/>(per variant)"]
    end
    
    subgraph "Frontend State"
        Store["useProjectStore<br/>resizeVariants()"]
        CommitState["commits[hash].variants[]"]
        SelectedIndex["selectedVariantIndex"]
    end
    
    subgraph "Frontend UI"
        VariantsComponent["Variants.tsx<br/>renders grid"]
        GridLayout["getGridClass()<br/>adaptive layout"]
        KeyboardShortcuts["Alt+1-9<br/>variant switching"]
    end
    
    Config --> StatusBroadcast
    Config --> ModelSelection
    Config --> ParallelGen
    
    StatusBroadcast --> WS1
    ParallelGen --> WS2
    ParallelGen --> WS3
    ParallelGen --> WS4
    
    WS1 --> Store
    WS2 --> CommitState
    WS3 --> CommitState
    WS4 --> CommitState
    
    Store --> VariantsComponent
    CommitState --> VariantsComponent
    SelectedIndex --> VariantsComponent
    
    VariantsComponent --> GridLayout
    VariantsComponent --> KeyboardShortcuts
```

**Sources:** [backend/routes/generate_code.py:79-103](), [backend/routes/generate_code.py:313-401](), [backend/routes/generate_code.py:537-584](), [backend/routes/generate_code.py:822-834](), [frontend/src/store/project-store.ts:180-201](), [frontend/src/components/variants/Variants.tsx:1-146]()

---

## Model Selection Logic

### Selection Algorithm

The `ModelSelectionStage._get_variant_models()` function cycles through available models based on API keys:

```mermaid
flowchart TD
    Start["_get_variant_models()"] --> CheckKeys["Check available API keys"]
    
    CheckKeys --> BothKeys{"Both OpenAI<br/>& Anthropic?"}
    CheckKeys --> ClaudeOnly{"Anthropic only?"}
    CheckKeys --> OpenAIOnly{"OpenAI only?"}
    CheckKeys --> NoKeys["Raise Exception"]
    
    BothKeys -->|Yes| ThreeModels["models = [GPT_4_1_2025_04_14,<br/>claude_model,<br/>third_model]"]
    ClaudeOnly -->|Yes| ClaudeModels["models = [claude_model,<br/>CLAUDE_4_5_SONNET]"]
    OpenAIOnly -->|Yes| OpenAIModels["models = [GPT_4_1_2025_04_14,<br/>GPT_4O_2024_11_20]"]
    
    ThreeModels --> Cycle["Cycle through models:<br/>selected_models[i] = models[i % len(models)]"]
    ClaudeModels --> Cycle
    OpenAIModels --> Cycle
    
    Cycle --> Return["Return List[Llm]<br/>(length = NUM_VARIANTS)"]
```

### Model Cycling

The selection algorithm uses modulo cycling to scale to any number of variants:

| Available Models | NUM_VARIANTS | Result |
|-----------------|--------------|--------|
| [A, B] | 3 | [A, B, A] |
| [A, B] | 5 | [A, B, A, B, A] |
| [A, B, C] | 7 | [A, B, C, A, B, C, A] |
| [A] | 3 | [A, A, A] |

The cycling logic is implemented in [backend/routes/generate_code.py:397-400]():

```python
for i in range(num_variants):
    selected_models.append(models[i % len(models)])
```

### Generation Type Variations

Model selection differs based on `generationType`:

| Generation Type | Input Mode | Primary Model | Reason |
|----------------|------------|---------------|---------|
| `create` | `image` or `text` | `CLAUDE_3_7_SONNET_2025_02_19` | Best for initial creation |
| `update` | Any | `CLAUDE_4_5_SONNET_2025_09_29` | Tested for iterative updates |
| `create` | `text` | `CLAUDE_4_SONNET_2025_05_14` | Third option for text |
| `create` | `image` or `video` | `GEMINI_2_0_FLASH` | Third option for visual input |

**Sources:** [backend/routes/generate_code.py:313-401](), [backend/routes/generate_code.py:363-374](), [backend/llm.py:1-71]()

---

## Parallel Generation Process

### Task Creation and Execution

The `ParallelGenerationStage.process_variants()` method orchestrates parallel code generation:

```mermaid
sequenceDiagram
    participant PGS as ParallelGenerationStage
    participant Tasks as Async Tasks Dict
    participant V1 as Variant 1 Task
    participant V2 as Variant 2 Task
    participant V3 as Variant 3 Task
    participant WS as WebSocket
    
    PGS->>PGS: _create_generation_tasks()
    PGS->>Tasks: Create task dict
    
    par Variant 1
        PGS->>V1: asyncio.create_task()
        PGS->>PGS: _process_variant_completion(0)
        V1-->>WS: chunk messages (index=0)
        V1-->>WS: setCode (index=0)
        V1-->>WS: variantComplete (index=0)
    and Variant 2
        PGS->>V2: asyncio.create_task()
        PGS->>PGS: _process_variant_completion(1)
        V2-->>WS: chunk messages (index=1)
        V2-->>WS: setCode (index=1)
        V2-->>WS: variantComplete (index=1)
    and Variant 3
        PGS->>V3: asyncio.create_task()
        PGS->>PGS: _process_variant_completion(2)
        V3-->>WS: chunk messages (index=2)
        V3-->>WS: setCode (index=2)
        V3-->>WS: variantComplete (index=2)
    end
    
    PGS->>PGS: await asyncio.gather(*processors)
    PGS->>PGS: Return variant_completions dict
```

### Task Creation by Provider

The `_create_generation_tasks()` method routes to provider-specific streaming functions:

| Provider | Models | Streaming Function | Location |
|----------|--------|-------------------|----------|
| OpenAI | `OPENAI_MODELS` | `stream_openai_response()` | [backend/models.py]() |
| Anthropic | `ANTHROPIC_MODELS` | `stream_claude_response()` | [backend/models.py]() |
| Gemini | `GEMINI_MODELS` | `stream_gemini_response()` | [backend/models.py]() |

Each task is created with a callback that processes chunks for the specific variant index:

```python
callback=lambda x, i=index: self._process_chunk(x, i)
```

This ensures chunks are tagged with the correct `variantIndex` when sent to the frontend.

**Sources:** [backend/routes/generate_code.py:554-584](), [backend/routes/generate_code.py:586-636](), [backend/routes/generate_code.py:731-776]()

---

## Error Handling Per Variant

### Independent Variant Processing

Each variant is processed independently with isolated error handling:

```mermaid
graph LR
    V1["Variant 1<br/>Task"] --> TRY1["try:<br/>await task"]
    V2["Variant 2<br/>Task"] --> TRY2["try:<br/>await task"]
    V3["Variant 3<br/>Task"] --> TRY3["try:<br/>await task"]
    
    TRY1 --> SUCCESS1["Success:<br/>setCode + variantComplete"]
    TRY1 --> ERROR1["Error:<br/>variantError message"]
    
    TRY2 --> SUCCESS2["Success:<br/>setCode + variantComplete"]
    TRY2 --> ERROR2["Error:<br/>variantError message"]
    
    TRY3 --> SUCCESS3["Success:<br/>setCode + variantComplete"]
    TRY3 --> ERROR3["Error:<br/>variantError message"]
    
    SUCCESS1 --> GATHER["asyncio.gather<br/>return_exceptions=True"]
    SUCCESS2 --> GATHER
    SUCCESS3 --> GATHER
    ERROR1 --> GATHER
    ERROR2 --> GATHER
    ERROR3 --> GATHER
    
    GATHER --> CHECK["Check if all<br/>variants failed"]
    CHECK --> CONTINUE["Continue with<br/>successful variants"]
    CHECK --> THROW["throw_error()<br/>if count == 0"]
```

### Error Prevention with VariantErrorAlreadySent

The `VariantErrorAlreadySent` exception prevents duplicate error messages:

[backend/routes/generate_code.py:71-76]() defines a custom exception that wraps errors when a `variantError` message has already been sent to the frontend. This is used in [backend/routes/generate_code.py:658-697]() for OpenAI-specific error handling:

```python
except openai.AuthenticationError as e:
    await self.send_message("variantError", error_message, index)
    raise VariantErrorAlreadySent(e)  # Prevents duplicate error message
```

The exception is caught in [backend/routes/generate_code.py:768-775]():

```python
if not isinstance(e, VariantErrorAlreadySent):
    await self.send_message("variantError", str(e), index)
```

**Sources:** [backend/routes/generate_code.py:71-76](), [backend/routes/generate_code.py:731-776](), [backend/routes/generate_code.py:908-921]()

---

## Frontend UI System

### Variants Component

The `Variants.tsx` component dynamically renders the variant selection UI:

```mermaid
graph TB
    Store["useProjectStore"] --> GetCommit["Get commit from head"]
    GetCommit --> GetVariants["variants = commit?.variants || []"]
    GetVariants --> CheckRender{"Should render?"}
    
    CheckRender -->|"head === null"| NoRender["Return null"]
    CheckRender -->|"variants.length <= 1"| NoRender
    CheckRender -->|"commit.isCommitted"| NoRender
    CheckRender -->|"inputMode === 'video'"| NoRender
    CheckRender -->|"Valid"| Render["Render grid"]
    
    Render --> GridClass["getGridClass(variants.length)"]
    Render --> MapVariants["Map over variants"]
    
    MapVariants --> VariantCard["Render variant card"]
    
    VariantCard --> Title["'Option N'"]
    VariantCard --> Status["Status indicator"]
    VariantCard --> Shortcut["Keyboard hint (⌥N)"]
    
    Status --> StatusGenerating["Spinner if generating"]
    Status --> StatusComplete["Green dot if complete"]
    Status --> StatusError["Red dot if error"]
    Status --> StatusCancelled["Red dot if cancelled"]
```

### Grid Layout Adaptation

The `getGridClass()` function adapts the grid layout based on variant count:

| Variant Count | Grid Class | Layout Description |
|---------------|------------|-------------------|
| 1-2 | `grid-cols-2` | 2 columns |
| 3 | `grid-cols-2` | 2 columns (third wraps below) |
| 4 | `grid-cols-2` | 2×2 grid |
| 5-6 | `grid-cols-3` | 3 columns |
| 7+ | `grid-cols-4` | 4+ columns |

The layout for 3 variants uses 2 columns (not 3) to prevent squishing and maintain readability.

**Sources:** [frontend/src/components/variants/Variants.tsx:5-146](), [frontend/src/components/variants/Variants.tsx:62-74]()

---

## Keyboard Shortcuts

### Implementation

Keyboard shortcuts for variant switching work globally, even when focus is in text fields:

```mermaid
graph TB
    KeyDown["document keydown event"] --> CheckAlt{"event.altKey<br/>&& !ctrl && !shift<br/>&& !meta?"}
    CheckAlt -->|No| Ignore["Ignore event"]
    CheckAlt -->|Yes| CheckCode{"event.code<br/>in Digit1-Digit9?"}
    
    CheckCode -->|No| Ignore
    CheckCode -->|Yes| ParseIndex["variantIndex =<br/>parseInt(code.replace('Digit', '')) - 1"]
    
    ParseIndex --> CheckValid{"Valid variant?<br/>index < variants.length<br/>&& variants.length > 1<br/>&& !commit.isCommitted"}
    
    CheckValid -->|No| Ignore
    CheckValid -->|Yes| Prevent["event.preventDefault()"]
    
    Prevent --> Switch["handleVariantClick(variantIndex)"]
    Switch --> UpdateStore["updateSelectedVariantIndex()"]
```

### Cross-Platform Compatibility

The implementation uses `event.code` instead of `event.key` to ensure cross-platform compatibility:

- **event.code**: Physical key position (e.g., `"Digit1"`)
- **event.key**: Character produced (e.g., `"!"` with Shift)

This allows shortcuts to work consistently across keyboard layouts and with modifier keys.

### Visual Indicators

Each variant card displays a keyboard hint in the top-right corner:

```
⌥1  ⌥2  ⌥3
```

The hint format adapts to the variant index: `⌥${index + 1}`

**Sources:** [frontend/src/components/variants/Variants.tsx:22-48](), [frontend/src/components/variants/Variants.tsx:125-127]()

---

## State Management

### ProjectStore Schema

The `useProjectStore` manages variant state through the following structure:

```typescript
interface ProjectStore {
  commits: Record<CommitHash, Commit>  // All commits
  head: CommitHash | null               // Current commit
}

interface Commit {
  variants: Variant[]                   // Array of code variants
  selectedVariantIndex: number          // Currently selected variant
  isCommitted: boolean                  // If true, prevents updates
}

interface Variant {
  code: string                          // Generated code
  status: VariantStatus                 // "generating" | "complete" | "cancelled" | "error"
  errorMessage?: string                 // Error details if status === "error"
}
```

### State Update Functions

The following table lists the key state management functions:

| Function | Purpose | Key Logic |
|----------|---------|-----------|
| `resizeVariants(hash, count)` | Adapt to backend variant count | Creates new variants array, preserves existing data |
| `appendCommitCode(hash, index, code)` | Stream code chunks | Appends to `variant.code` for real-time updates |
| `setCommitCode(hash, index, code)` | Set complete code | Replaces entire `variant.code` |
| `updateVariantStatus(hash, index, status, message?)` | Update variant status | Sets status and optional error message |
| `updateSelectedVariantIndex(hash, index)` | Switch selected variant | Updates `selectedVariantIndex` |

### Resize Variants Logic

The `resizeVariants()` function handles dynamic variant count changes:

```mermaid
graph LR
    Backend["Backend sends<br/>variantCount message"] --> Store["useProjectStore.resizeVariants()"]
    Store --> GetCurrent["currentVariants =<br/>commit.variants"]
    GetCurrent --> CreateNew["newVariants = Array(count)"]
    CreateNew --> Fill["For each index:<br/>use existing or<br/>create empty variant"]
    Fill --> UpdateIndex["Clamp selectedVariantIndex<br/>to valid range"]
    UpdateIndex --> Update["Update commit<br/>in store"]
```

This ensures the frontend adapts to any variant count the backend sends, preventing index errors.

**Sources:** [frontend/src/store/project-store.ts:1-218](), [frontend/src/store/project-store.ts:180-201](), [frontend/src/components/commits/types.ts:1-39]()

---

## WebSocket Protocol

### Message Types

The variant system uses the following WebSocket message types:

```typescript
type MessageType = 
  | "variantCount"    // Initial count from backend
  | "chunk"           // Streaming code chunk
  | "status"          // Status update
  | "setCode"         // Complete code for variant
  | "variantComplete" // Variant finished successfully
  | "variantError"    // Variant encountered error
  | "error"           // Global error (closes connection)
```

### Message Flow

```mermaid
sequenceDiagram
    participant Backend as Backend Pipeline
    participant WS as WebSocket
    participant Frontend as Frontend App
    participant Store as ProjectStore
    
    Backend->>WS: variantCount (value: "3", variantIndex: 0)
    WS->>Frontend: onVariantCount(3)
    Frontend->>Store: resizeVariants(hash, 3)
    
    loop For each variant (parallel)
        Backend->>WS: status ("Generating code...", variantIndex: i)
        WS->>Frontend: Update UI
        
        loop Streaming
            Backend->>WS: chunk (code_chunk, variantIndex: i)
            WS->>Frontend: onChange(chunk, i)
            Frontend->>Store: appendCommitCode(hash, i, chunk)
        end
        
        Backend->>WS: setCode (complete_code, variantIndex: i)
        WS->>Frontend: Update UI
        Frontend->>Store: setCommitCode(hash, i, complete_code)
        
        Backend->>WS: variantComplete ("Complete", variantIndex: i)
        WS->>Frontend: onVariantComplete(i)
        Frontend->>Store: updateVariantStatus(hash, i, "complete")
    end
```

### Message Structure

All WebSocket messages include three fields:

| Field | Type | Description |
|-------|------|-------------|
| `type` | `MessageType` | Message type identifier |
| `value` | `string` | Message payload (code, status text, error message) |
| `variantIndex` | `number` | Variant this message applies to (0-indexed) |

Example message:
```json
{
  "type": "chunk",
  "value": "<html>",
  "variantIndex": 1
}
```

**Sources:** [backend/routes/generate_code.py:49-58](), [backend/routes/generate_code.py:166-185](), [frontend/src/lib/stream-response-to-commit.ts]()

---

## Pipeline Integration

### StatusBroadcastMiddleware

The `StatusBroadcastMiddleware` initializes variant communication:

[backend/routes/generate_code.py:822-834]() sends the initial `variantCount` message and status updates:

```python
async def process(self, context: PipelineContext, next_func: Callable[[], Awaitable[None]]) -> None:
    # Tell frontend how many variants we're using
    await context.send_message("variantCount", str(NUM_VARIANTS), 0)
    
    for i in range(NUM_VARIANTS):
        await context.send_message("status", "Generating code...", i)
    
    await next_func()
```

### CodeGenerationMiddleware

The `CodeGenerationMiddleware` routes to variant generation:

[backend/routes/generate_code.py:854-928]() handles three generation modes:

1. **Mock Mode** (`SHOULD_MOCK_AI_RESPONSE`): Single variant for testing
2. **Video Mode**: Single variant using Claude 3 Opus
3. **Standard Mode**: Multiple variants via `ParallelGenerationStage`

Standard mode flow:
- Calls `ModelSelectionStage.select_models()` to get variant models
- Calls `ParallelGenerationStage.process_variants()` to generate in parallel
- Checks if all variants failed and throws error if so
- Converts variant completions dict to list format

**Sources:** [backend/routes/generate_code.py:822-834](), [backend/routes/generate_code.py:854-928](), [backend/routes/generate_code.py:945-959]()

---

## Configuration Summary

### Backend Configuration

| Setting | Location | Default | Effect |
|---------|----------|---------|--------|
| `NUM_VARIANTS` | [backend/config.py]() | `3` | Number of parallel variants to generate |

### Frontend Adaptation

The frontend learns variant count dynamically from the backend via the `variantCount` WebSocket message. No frontend configuration is required.

### Testing Configuration

In [frontend/src/tests/qa.test.ts:19-28](), tests can be configured to use a subset of models:

```typescript
const DEBUG = true;
const models = DEBUG ? [CodeGenerationModel.GPT_4O_2024_05_13] : Object.values(CodeGenerationModel);
```

This allows faster testing with fewer variants while still validating the complete workflow.

**Sources:** [backend/config.py](), [backend/routes/generate_code.py:829](), [frontend/src/tests/qa.test.ts:15-28]()

---

## Summary

The Variant System provides a scalable architecture for generating and comparing multiple AI code implementations:

- **Single Configuration**: `NUM_VARIANTS` controls entire system behavior
- **Model Cycling**: Automatically distributes variants across available LLM providers
- **Parallel Processing**: Independent async tasks with isolated error handling
- **Dynamic UI**: Frontend adapts grid layout and state to backend variant count
- **Keyboard Shortcuts**: Cross-platform shortcuts for rapid variant switching
- **Robust Communication**: WebSocket protocol with per-variant message tagging

The system scales from 1 to any number of variants without code changes, making it easy to experiment with different multi-variant configurations.

---

# Page: History and Version Control

# History and Version Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/components/commits/types.ts](frontend/src/components/commits/types.ts)
- [frontend/src/components/commits/utils.ts](frontend/src/components/commits/utils.ts)
- [frontend/src/components/history/HistoryDisplay.tsx](frontend/src/components/history/HistoryDisplay.tsx)
- [frontend/src/components/history/utils.test.ts](frontend/src/components/history/utils.test.ts)
- [frontend/src/components/history/utils.ts](frontend/src/components/history/utils.ts)
- [frontend/src/components/variants/Variants.tsx](frontend/src/components/variants/Variants.tsx)
- [frontend/src/store/project-store.ts](frontend/src/store/project-store.ts)
- [frontend/src/types.ts](frontend/src/types.ts)

</details>



## Purpose and Scope

This document describes the commit-based version control system that tracks all code generation iterations and enables time-travel navigation between versions. The system implements a Git-like branching structure using commits with parent pointers, allowing users to explore different code generation paths and revert to previous versions.

For information about the code generation workflow itself, see [Code Generation Workflow](#4.5). For details on variant generation and selection, see [Variant System](#4.3).

---

## Core Concepts

The version control system is built on three fundamental concepts:

### Commits

Each code generation operation creates a `Commit` object that stores:
- Generated code variants
- Parent-child relationships via hash pointers
- Input prompts and images
- Metadata (creation date, commit status)

Commits are immutable once marked as committed (`isCommitted: true`), preventing accidental modification of historical state.

### Head Pointer

The `head` variable in `useProjectStore` points to the currently active commit hash. Navigation between versions occurs by updating the head pointer via `setHead(hash)` [frontend/src/store/project-store.ts:203]().

### Commit Graph

Commits form a directed acyclic graph (DAG) where each commit stores its parent's hash. This enables:
- Linear history progression (sequential edits)
- Branching (edits from older versions)
- Complete history reconstruction via parent-chain traversal

**Sources:** [frontend/src/store/project-store.ts:1-219](), [frontend/src/components/commits/types.ts:1-40]()

---

## Commit Type Hierarchy

```mermaid
classDiagram
    class BaseCommit {
        +CommitHash hash
        +CommitHash parentHash
        +Date dateCreated
        +boolean isCommitted
        +Variant[] variants
        +number selectedVariantIndex
    }
    
    class AiCreateCommit {
        +type: "ai_create"
        +PromptContent inputs
    }
    
    class AiEditCommit {
        +type: "ai_edit"
        +PromptContent inputs
    }
    
    class CodeCreateCommit {
        +type: "code_create"
        +null inputs
    }
    
    class Variant {
        +string code
        +VariantStatus status
        +string errorMessage
    }
    
    class PromptContent {
        +string text
        +string[] images
    }
    
    BaseCommit <|-- AiCreateCommit
    BaseCommit <|-- AiEditCommit
    BaseCommit <|-- CodeCreateCommit
    BaseCommit *-- Variant
    AiCreateCommit *-- PromptContent
    AiEditCommit *-- PromptContent
```

**Commit Type Semantics:**
- `ai_create`: Initial generation from screenshot/text, `parentHash` is `null`
- `ai_edit`: Iterative refinement of existing code, references parent commit
- `code_create`: Manual code import, bypasses AI generation

**Sources:** [frontend/src/components/commits/types.ts:1-40]()

---

## State Management Architecture

### ProjectStore Commit Operations

The `useProjectStore` Zustand store manages all commit state and provides atomic operations:

| Operation | Function Signature | Purpose |
|-----------|-------------------|---------|
| Add | `addCommit(commit: Commit)` | Insert new commit, mark existing commits as committed |
| Remove | `removeCommit(hash: CommitHash)` | Delete commit from store (used on cancellation) |
| Navigate | `setHead(hash: CommitHash)` | Move to different version |
| Update Code | `appendCommitCode(hash, variantIdx, code)` | Stream code tokens during generation |
| Set Code | `setCommitCode(hash, variantIdx, code)` | Replace variant code completely |
| Variant Selection | `updateSelectedVariantIndex(hash, index)` | Switch between variant options |
| Status Update | `updateVariantStatus(hash, idx, status)` | Mark variant as complete/error/cancelled |
| Resize Variants | `resizeVariants(hash, count)` | Adjust variant array to backend count |

**Immutability Enforcement:** All commit mutation operations throw errors if `isCommitted` is true [frontend/src/store/project-store.ts:98-99](), [frontend/src/store/project-store.ts:119-120]().

**Sources:** [frontend/src/store/project-store.ts:17-44](), [frontend/src/store/project-store.ts:62-201]()

---

## Commit Creation Flow

```mermaid
sequenceDiagram
    participant User
    participant App["App Component"]
    participant doGenerateCode
    participant createCommit["createCommit()"]
    participant ProjectStore["useProjectStore"]
    participant generateCode["generateCode()"]
    
    User->>App: Upload image / Enter prompt
    App->>doGenerateCode: Call with params
    
    Note over doGenerateCode: Determine commit type
    
    doGenerateCode->>createCommit: Create commit object
    Note over createCommit: Generate nanoid hash<br/>Set dateCreated<br/>Set selectedVariantIndex=0
    createCommit-->>doGenerateCode: Return Commit
    
    doGenerateCode->>ProjectStore: addCommit(commit)
    Note over ProjectStore: Mark existing commits<br/>as isCommitted=true<br/>Add new commit to store
    
    doGenerateCode->>ProjectStore: setHead(commit.hash)
    Note over ProjectStore: Update head pointer
    
    doGenerateCode->>generateCode: Start WebSocket generation
    
    loop For each streaming token
        generateCode->>ProjectStore: appendCommitCode(hash, variantIdx, token)
    end
    
    generateCode->>ProjectStore: updateVariantStatus(hash, idx, "complete")
```

**Key Implementation Details:**

1. **Hash Generation:** Uses `nanoid()` for unique commit identifiers [frontend/src/components/commits/utils.ts:24]()
2. **Commit Immutability:** When adding a new commit, all existing commits in the store are marked `isCommitted: true` [frontend/src/store/project-store.ts:73-80]()
3. **Variant Initialization:** Variants start with `status: "generating"` and empty code [frontend/src/store/project-store.ts:64-70]()

**Sources:** [frontend/src/App.tsx:170-238](), [frontend/src/components/commits/utils.ts:9-32](), [frontend/src/store/project-store.ts:62-84]()

---

## History Traversal and Navigation

### HistoryDisplay Component

The version history UI displays all commits in chronological order with the ability to navigate between them:

```mermaid
graph TB
    HistoryDisplay["HistoryDisplay Component"]
    commits["commits: Record&lt;hash, Commit&gt;"]
    head["head: CommitHash"]
    setHead["setHead(hash)"]
    
    flatHistory["flatHistory: Commit[]<br/>(sorted by dateCreated)"]
    renderHistory["renderHistory()"]
    renderedHistory["renderedHistory:<br/>{summary, type, parentVersion}[]"]
    
    HistoryDisplay --> commits
    HistoryDisplay --> head
    HistoryDisplay --> setHead
    
    commits --> flatHistory
    flatHistory --> renderHistory
    renderHistory --> renderedHistory
    
    renderedHistory --> ListItem1["Version 1: Create"]
    renderedHistory --> ListItem2["Version 2: use better icons"]
    renderedHistory --> ListItem3["Version 3: make text red<br/>(parent: v2)"]
    
    ListItem1 -.->|onClick| setHead
    ListItem2 -.->|onClick| setHead
    ListItem3 -.->|onClick| setHead
```

**Navigation Logic:**

Clicking a history item calls `setHead(item.hash)` [frontend/src/components/history/HistoryDisplay.tsx:55](), which updates the active commit. The `PreviewPane` component observes the head pointer and re-renders with the selected commit's code.

**Parent Version Display:**

The UI shows `(parent: vN)` when a commit branches from a non-sequential parent [frontend/src/components/history/HistoryDisplay.tsx:61-63](). This is calculated by `setParentVersion()` [frontend/src/components/history/utils.ts:50-64]().

**Sources:** [frontend/src/components/history/HistoryDisplay.tsx:1-87](), [frontend/src/components/history/utils.ts:50-64]()

---

## History Extraction Algorithm

The `extractHistory()` function reconstructs the complete prompt/code history by walking the parent chain:

```mermaid
flowchart TD
    Start["extractHistory(hash, commits)"]
    Init["Initialize flatHistory = []<br/>currentHash = hash"]
    
    Start --> Init
    Init --> CheckHash{"currentHash<br/>!== null?"}
    
    CheckHash -->|Yes| GetCommit["commit = commits[currentHash]"]
    GetCommit --> ValidateCommit{"commit<br/>exists?"}
    
    ValidateCommit -->|No| ThrowError["throw Error('Malformed history')"]
    ValidateCommit -->|Yes| AddCode["flatHistory.unshift({<br/>  text: commit.variants[selectedIdx].code,<br/>  images: []<br/>})"]
    
    AddCode --> CheckEditType{"commit.type<br/>=== 'ai_edit'?"}
    CheckEditType -->|Yes| AddPrompt["flatHistory.unshift(commit.inputs)"]
    CheckEditType -->|No| MoveToParent
    AddPrompt --> MoveToParent
    
    MoveToParent["currentHash = commit.parentHash"]
    MoveToParent --> CheckHash
    
    CheckHash -->|No| Return["return flatHistory"]
```

**Algorithm Behavior:**

1. Starts at the current commit (head)
2. Walks backwards via `parentHash` pointers
3. For each commit, prepends (`unshift`) the generated code
4. For `ai_edit` commits, also prepends the edit instruction
5. Terminates when reaching `parentHash === null`

**Example History Chain:**

For commit graph: `Create → Edit("better icons") → Edit("red text")`, the extracted history is:

```typescript
[
  { text: "<html>1. create</html>", images: [] },      // Create code
  { text: "use better icons", images: [] },            // Edit 1 prompt
  { text: "<html>2. edit with better icons</html>", images: [] }, // Edit 1 code
  { text: "make text red", images: [] },               // Edit 2 prompt
  { text: "<html>3. ... red text</html>", images: [] } // Edit 2 code
]
```

**Sources:** [frontend/src/components/history/utils.ts:4-33](), [frontend/src/components/history/utils.test.ts:107-157]()

---

## Branching and Non-Linear History

### Branching Mechanism

The system supports branching by allowing edits from any historical commit, not just the most recent one:

```mermaid
graph LR
    Commit0["Commit 0<br/>hash: '0'<br/>type: ai_create<br/>parent: null"]
    Commit1["Commit 1<br/>hash: '1'<br/>type: ai_edit<br/>parent: '0'"]
    Commit2["Commit 2<br/>hash: '2'<br/>type: ai_edit<br/>parent: '1'"]
    Commit3["Commit 3<br/>hash: '3'<br/>type: ai_edit<br/>parent: '1'"]
    
    Commit0 --> Commit1
    Commit1 --> Commit2
    Commit1 --> Commit3
    
    style Commit3 stroke-width:3px
```

In this example, Commit 3 branches from Commit 1, creating an alternate timeline. Both Commit 2 and Commit 3 exist simultaneously in the store.

**Creating Branches:**

1. User navigates to older version via `setHead('1')`
2. User makes an edit
3. `doUpdate()` extracts history from commit '1' [frontend/src/App.tsx:291]()
4. New commit is created with `parentHash: '1'` [frontend/src/App.tsx:199]()

**History Extraction for Branches:**

Calling `extractHistory('3', commits)` returns:
```typescript
[
  { text: "<html>1. create</html>", images: [] },
  { text: "use better icons", images: [] },
  { text: "<html>2. edit with better icons</html>", images: [] },
  { text: "make text green", images: [] },  // Branch-specific prompt
  { text: "<html>4. ... green text</html>", images: [] }
]
```

**Sources:** [frontend/src/components/history/utils.test.ts:51-65](), [frontend/src/App.tsx:289-327]()

---

## Regeneration and Version Control

### Regenerate Functionality

The `regenerate()` function re-runs code generation for the current commit:

```mermaid
flowchart TD
    Start["regenerate()"]
    CheckHead{"head === null?"}
    
    CheckHead -->|Yes| Error1["toast.error()<br/>throw Error"]
    CheckHead -->|No| GetCommit["currentCommit = commits[head]"]
    
    GetCommit --> CheckType{"currentCommit.type<br/>=== 'ai_create'?"}
    CheckType -->|No| Error2["toast.error('Only first version')"]
    CheckType -->|Yes| CheckInputMode{"inputMode?"}
    
    CheckInputMode -->|"image" or "video"| DoCreate["doCreate(referenceImages, inputMode)"]
    CheckInputMode -->|"text"| DoCreateText["doCreateFromText(initialPrompt)"]
    
    DoCreate --> ResetState["reset()<br/>Clear all commits<br/>Reset head to null"]
    DoCreateText --> ResetState
    
    ResetState --> GenerateNew["Create new commit<br/>Start generation"]
```

**Constraints:**
- Only works for `ai_create` commits (first version) [frontend/src/App.tsx:130-132]()
- Requires non-null head pointer [frontend/src/App.tsx:121-125]()
- Resets entire application state before regenerating [frontend/src/App.tsx:104-118]()

**Sources:** [frontend/src/App.tsx:120-142]()

---

## Cancellation and Rollback

### Cancel Code Generation

When users cancel ongoing generation, the system performs state rollback:

```mermaid
flowchart TD
    Cancel["User clicks Cancel"]
    Close["wsRef.current.close(USER_CLOSE_CODE)"]
    Callback["onCancel callback triggered"]
    CancelReset["cancelCodeGenerationAndReset(commit)"]
    
    Cancel --> Close
    Close --> Callback
    Callback --> CancelReset
    
    CancelReset --> CheckType{"commit.type<br/>=== 'ai_create'?"}
    
    CheckType -->|Yes| FullReset["reset()<br/>Clear all state<br/>Return to INITIAL"]
    CheckType -->|No| PartialReset["removeCommit(commit.hash)<br/>setHead(parentHash)<br/>setAppState(CODE_READY)"]
```

**Rollback Logic:**

1. **For initial generation** (`ai_create`): Complete reset via `reset()` [frontend/src/App.tsx:152-153]()
2. **For edits** (`ai_edit`): Remove current commit and revert to parent [frontend/src/App.tsx:156-166]()

This ensures the commit graph remains consistent and no partial/failed commits persist in the store.

**Sources:** [frontend/src/App.tsx:145-168](), [frontend/src/App.tsx:231-233]()

---

## Variant Selection Within Commits

Each commit contains multiple code variants generated in parallel (typically 3). The `selectedVariantIndex` field tracks which variant is currently active:

| Field | Type | Purpose |
|-------|------|---------|
| `variants` | `Variant[]` | Array of all generated code options |
| `selectedVariantIndex` | `number` | Index of currently displayed variant (default: 0) |

**Variant Switching:**

Users can switch variants via:
- UI clicks in `Variants` component [frontend/src/components/variants/Variants.tsx:14-20]()
- Keyboard shortcuts: `Option + 1` through `Option + 9` [frontend/src/components/variants/Variants.tsx:23-48]()

Both methods call `updateSelectedVariantIndex(hash, index)` [frontend/src/store/project-store.ts:134-155](), which updates the commit without cancelling other generating variants.

**Variant Status Tracking:**

Each variant has an independent status:
- `"generating"`: AI is currently producing code
- `"complete"`: Successfully finished generation
- `"cancelled"`: User cancelled this variant
- `"error"`: Generation failed with error

Status indicators are displayed in the UI [frontend/src/components/variants/Variants.tsx:81-103]().

**Sources:** [frontend/src/components/variants/Variants.tsx:1-146](), [frontend/src/store/project-store.ts:134-179]()

---

## Commit Immutability and Safety

### Immutability Enforcement

Once a commit is marked as committed (`isCommitted: true`), the system prevents all mutations:

```typescript
// Example from appendCommitCode
if (commit.isCommitted) {
  throw new Error("Attempted to append code to a committed commit");
}
```

**Protected Operations:**
- `appendCommitCode()` [frontend/src/store/project-store.ts:98-99]()
- `setCommitCode()` [frontend/src/store/project-store.ts:119-120]()
- `updateSelectedVariantIndex()` [frontend/src/store/project-store.ts:138-141]()

**Committing Mechanism:**

When `addCommit()` is called, all existing commits in the store are marked as committed:

```typescript
Object.fromEntries(
  Object.entries(state.commits).map(([hash, existingCommit]) => [
    hash,
    { ...existingCommit, isCommitted: true },
  ])
)
```

This ensures historical commits remain frozen while only the newest commit can be modified during generation [frontend/src/store/project-store.ts:75-80]().

**Sources:** [frontend/src/store/project-store.ts:62-84](), [frontend/src/store/project-store.ts:94-155]()

---

## Integration with Code Generation Workflow

### Commit Lifecycle

The complete lifecycle of a commit from creation to completion:

```mermaid
stateDiagram-v2
    [*] --> Creating: doGenerateCode() called
    Creating --> Generating: addCommit() + setHead()
    Generating --> Streaming: WebSocket opens
    
    Streaming --> Appending: Token received
    Appending --> Streaming: appendCommitCode()
    
    Streaming --> Complete: Generation finished
    Complete --> Committed: New commit added
    Committed --> [*]
    
    Streaming --> Cancelled: User cancels
    Cancelled --> Removed: cancelCodeGenerationAndReset()
    Removed --> [*]
    
    Streaming --> Error: Generation fails
    Error --> Removed
```

**State Transitions:**

1. **Creating**: Commit object constructed with `createCommit()` [frontend/src/App.tsx:206]()
2. **Generating**: Commit added to store, head pointer updated [frontend/src/App.tsx:207-208]()
3. **Streaming**: WebSocket receives tokens, `appendCommitCode()` called [frontend/src/App.tsx:211-212]()
4. **Complete**: All variants finish, `updateVariantStatus()` sets "complete" [frontend/src/App.tsx:219-221]()
5. **Committed**: Next commit marks this one as `isCommitted: true` [frontend/src/store/project-store.ts:73-80]()

**Sources:** [frontend/src/App.tsx:170-238](), [frontend/src/store/project-store.ts:62-84]()

---

# Page: Code Generation Workflow

# Code Generation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/components/ImageUpload.tsx](frontend/src/components/ImageUpload.tsx)
- [frontend/src/components/ImportCodeSection.tsx](frontend/src/components/ImportCodeSection.tsx)
- [frontend/src/components/UrlInputSection.tsx](frontend/src/components/UrlInputSection.tsx)
- [frontend/src/types.ts](frontend/src/types.ts)
- [frontend/src/urls.ts](frontend/src/urls.ts)

</details>



## Purpose and Scope

This document describes the end-to-end user workflow for generating and iterating on code in the screenshot-to-code system. It covers the user journey from providing input (images, videos, text, or existing code) through viewing generated results and making iterative edits. 

For technical details about the backend code generation pipeline, see [Code Generation Pipeline](#5.1). For information about how multiple variants are generated and displayed, see [Variant System](#4.3). For details about the commit-based versioning system, see [History and Version Control](#4.4).

**Sources:** [frontend/src/App.tsx:1-426](), [frontend/src/types.ts:22-26]()

## Application States

The code generation workflow is organized around three primary application states defined in the `AppState` enum:

| State | Description | User Actions Available |
|-------|-------------|----------------------|
| `INITIAL` | Starting state before any code is generated | Upload image/video, enter text prompt, import code, configure settings |
| `CODING` | Active code generation in progress | Cancel generation, view streaming code updates |
| `CODE_READY` | Code generation complete | View code, make updates, regenerate, switch variants, navigate history, reset |

The state transitions occur during the workflow:
- `INITIAL` → `CODING`: When user triggers code generation via `doCreate()`, `doCreateFromText()`, or `doUpdate()`
- `CODING` → `CODE_READY`: When code generation completes via `onComplete()` callback
- `CODE_READY` → `INITIAL`: When user calls `reset()`
- `CODE_READY` → `CODING`: When user makes updates via `doUpdate()` or regenerates via `regenerate()`

**Sources:** [frontend/src/types.ts:22-26](), [frontend/src/App.tsx:105-118](), [frontend/src/App.tsx:170-238]()

## Workflow Overview

```mermaid
stateDiagram-v2
    [*] --> INITIAL: "App loads"
    
    INITIAL --> CODING: "doCreate(images)\ndoCreateFromText(text)\nimportFromCode(code)"
    
    CODING --> CODE_READY: "onComplete() callback"
    CODING --> INITIAL: "User cancels\nOR error"
    
    CODE_READY --> CODING: "doUpdate(instruction)\nregenerate()"
    CODE_READY --> INITIAL: "reset()"
    
    CODE_READY --> CODE_READY: "Navigate history\nSwitch variants"
    
    INITIAL --> INITIAL: "Configure settings"
```

**Sources:** [frontend/src/App.tsx:104-168](), [frontend/src/App.tsx:170-238](), [frontend/src/App.tsx:240-327]()

## Initial Code Generation

### Image and Video Input

Users can provide visual input through three methods:

1. **Drag and Drop / File Upload**: Upload images (.png, .jpg, .jpeg) or videos (.mov, .mp4, .webm) via `ImageUpload` component
2. **Screen Recording**: Record screen directly using `ScreenRecorder` component  
3. **URL Screenshot**: Capture a screenshot from a URL via `UrlInputSection` component (requires ScreenshotOne API key)

```mermaid
flowchart TD
    User["User in INITIAL state"]
    ImageUpload["ImageUpload component"]
    UrlInput["UrlInputSection component"]
    ScreenRec["ScreenRecorder component"]
    FileToDataURL["fileToDataURL()"]
    doCreate["App.doCreate(images, inputMode)"]
    reset["reset()"]
    setInputs["setReferenceImages()\nsetInputMode()"]
    doGenerateCode["doGenerateCode()"]
    
    User -->|"Drag/drop or click"| ImageUpload
    User -->|"Enter URL + click Capture"| UrlInput
    User -->|"Click record button"| ScreenRec
    
    ImageUpload -->|"onDrop event"| FileToDataURL
    UrlInput -->|"POST /api/screenshot"| UrlInput
    ScreenRec -->|"MediaRecorder API"| ScreenRec
    
    FileToDataURL --> doCreate
    UrlInput --> doCreate
    ScreenRec --> doCreate
    
    doCreate --> reset
    reset --> setInputs
    setInputs --> doGenerateCode
    doGenerateCode -->|"Creates commit\nCalls generateCode()"| doGenerateCode
```

**Sources:** [frontend/src/components/ImageUpload.tsx:61-193](), [frontend/src/components/UrlInputSection.tsx:12-83](), [frontend/src/App.tsx:241-257]()

The `doCreate()` function orchestrates the initial generation workflow:

1. **Reset State**: Clears any existing commits, execution consoles, and UI state via `reset()`
2. **Set Input State**: Stores the reference images and input mode ("image" or "video")
3. **Generate Code**: Calls `doGenerateCode()` with a "create" generation type

Key code path: [frontend/src/App.tsx:241-257]()

```typescript
function doCreate(referenceImages: string[], inputMode: "image" | "video") {
  reset();                           // Clear existing state
  setReferenceImages(referenceImages);
  setInputMode(inputMode);
  
  if (referenceImages.length > 0) {
    doGenerateCode({
      generationType: "create",
      inputMode,
      prompt: { text: "", images: [referenceImages[0]] }
    });
  }
}
```

**Sources:** [frontend/src/App.tsx:241-257]()

### Text Prompt Input

Users can generate code from text descriptions alone via the `GenerateFromText` component (visible in `INITIAL` state):

```mermaid
flowchart LR
    User["User enters text"]
    GenerateFromText["GenerateFromText component"]
    doCreateFromText["doCreateFromText(text)"]
    reset["reset()"]
    setInputMode["setInputMode('text')"]
    setInitialPrompt["setInitialPrompt(text)"]
    doGenerateCode["doGenerateCode()"]
    
    User --> GenerateFromText
    GenerateFromText --> doCreateFromText
    doCreateFromText --> reset
    reset --> setInputMode
    setInputMode --> setInitialPrompt
    setInitialPrompt --> doGenerateCode
    doGenerateCode -->|"generationType: 'create'\ninputMode: 'text'"| doGenerateCode
```

**Sources:** [frontend/src/App.tsx:259-270](), [frontend/src/App.tsx:392-394]()

The text-based workflow: [frontend/src/App.tsx:259-270]()

```typescript
function doCreateFromText(text: string) {
  reset();
  setInputMode("text");
  setInitialPrompt(text);
  doGenerateCode({
    generationType: "create",
    inputMode: "text",
    prompt: { text, images: [] }
  });
}
```

**Sources:** [frontend/src/App.tsx:259-270]()

### Code Import

Users can import existing code to enable iterative editing via the `ImportCodeSection` component:

```mermaid
flowchart TD
    User["User pastes code\nSelects stack"]
    ImportDialog["ImportCodeSection Dialog"]
    importFromCode["importFromCode(code, stack)"]
    reset["reset()"]
    setIsImportedFromCode["setIsImportedFromCode(true)"]
    setStack["setStack(stack)"]
    createCommit["createCommit()\ntype: 'code_create'"]
    addCommit["addCommit(commit)"]
    setHead["setHead(commit.hash)"]
    setAppState["setAppState(CODE_READY)"]
    
    User --> ImportDialog
    ImportDialog -->|"Click Import button"| importFromCode
    importFromCode --> reset
    reset --> setIsImportedFromCode
    setIsImportedFromCode --> setStack
    setStack --> createCommit
    createCommit --> addCommit
    addCommit --> setHead
    setHead --> setAppState
```

**Sources:** [frontend/src/components/ImportCodeSection.tsx:21-76](), [frontend/src/App.tsx:343-365]()

Unlike image/text-based creation, importing code:
- Skips LLM generation entirely
- Creates a `code_create` commit type (vs. `ai_create`)
- Immediately transitions to `CODE_READY` state
- Marks the project as imported via `setIsImportedFromCode(true)` flag

Key implementation: [frontend/src/App.tsx:343-365]()

**Sources:** [frontend/src/App.tsx:343-365]()

## Core Generation Function

All creation paths converge on `doGenerateCode()`, which orchestrates the generation process:

```mermaid
sequenceDiagram
    participant doGenerateCode
    participant resetExecutionConsoles
    participant setAppState
    participant createCommit
    participant addCommit
    participant setHead
    participant generateCode
    participant WebSocket
    
    doGenerateCode->>resetExecutionConsoles: "Clear console output"
    doGenerateCode->>setAppState: "AppState.CODING"
    
    Note over doGenerateCode: "Merge params with settings"
    
    doGenerateCode->>createCommit: "Create commit with 4 empty variants"
    createCommit-->>doGenerateCode: "commit object"
    
    doGenerateCode->>addCommit: "Add to commits store"
    doGenerateCode->>setHead: "Set as current commit"
    
    doGenerateCode->>generateCode: "wsRef, params, callbacks"
    generateCode->>WebSocket: "Connect to /generate-code"
    
    loop "Streaming tokens"
        WebSocket-->>generateCode: "chunk message"
        generateCode-->>doGenerateCode: "onChange(token, variantIndex)"
        doGenerateCode->>appendCommitCode: "Append token to variant"
    end
    
    WebSocket-->>generateCode: "variantComplete messages"
    generateCode-->>doGenerateCode: "onVariantComplete(index)"
    doGenerateCode->>updateVariantStatus: "'complete'"
    
    WebSocket-->>generateCode: "close connection"
    generateCode-->>doGenerateCode: "onComplete()"
    doGenerateCode->>setAppState: "AppState.CODE_READY"
```

**Sources:** [frontend/src/App.tsx:170-238]()

Key steps in `doGenerateCode()`: [frontend/src/App.tsx:170-238]()

1. **Reset Execution Console**: Clear previous execution logs
2. **Transition to CODING**: Set `AppState.CODING` to show loading UI
3. **Merge Settings**: Combine generation params with user settings (API keys, model, stack)
4. **Create Commit Object**: Initialize commit with 4 empty variant slots (backend resizes as needed)
5. **Add to Store**: Store commit and set as current `head`
6. **Stream Generation**: Call `generateCode()` with callbacks for real-time updates
7. **Handle Completion**: Transition to `CODE_READY` when all variants complete

**Sources:** [frontend/src/App.tsx:170-238]()

## Viewing Generated Code

When generation completes, the application transitions to `CODE_READY` state and displays:

- **Preview Pane**: Rendered code output in iframe(s)
- **Code Editor**: Syntax-highlighted source code (via CodeMirror)
- **Variant Selector**: Toggle between multiple generated variants (see [Variant System](#4.3))
- **History Navigation**: Browse previous versions (see [History and Version Control](#4.4))
- **Execution Console**: Runtime logs and errors

The user interface splits into two main sections:

| Section | Component | Purpose |
|---------|-----------|---------|
| Left Sidebar | `Sidebar` | Update controls, history, regenerate button, variant selector |
| Main Area | `PreviewPane` | Code preview, editor, execution console |

**Sources:** [frontend/src/App.tsx:396-421]()

## Iterative Updates

Once code is generated, users can make iterative edits by providing update instructions.

```mermaid
flowchart TD
    User["User in CODE_READY state"]
    UpdateInput["Enter update instruction\nOptional: attach images\nOptional: select element"]
    doUpdate["doUpdate(instruction, selectedElement)"]
    
    Validate{"Instruction\nnot empty?"}
    CheckHead{"head !== null?"}
    ExtractHistory["extractHistory(head, commits)"]
    ModifyInstruction["Add selectedElement.outerHTML\nto instruction if present"]
    BuildHistory["Build updated history array"]
    doGenerateCode["doGenerateCode()\ngenerationType: 'update'"]
    
    User --> UpdateInput
    UpdateInput -->|"Click Update button"| doUpdate
    
    doUpdate --> Validate
    Validate -->|"No"| ToastError1["toast.error('Include instructions')"]
    Validate -->|"Yes"| CheckHead
    CheckHead -->|"No"| ToastError2["toast.error('No current version')"]
    CheckHead -->|"Yes"| ExtractHistory
    
    ExtractHistory --> ModifyInstruction
    ModifyInstruction --> BuildHistory
    BuildHistory --> doGenerateCode
    doGenerateCode -->|"Creates new commit\nwith parentHash"| doGenerateCode
    
    doUpdate --> ClearState["setUpdateInstruction('')\nsetUpdateImages([])"]
```

**Sources:** [frontend/src/App.tsx:273-327]()

The `doUpdate()` function: [frontend/src/App.tsx:273-327]()

1. **Validate Input**: Ensure non-empty instruction and valid head commit
2. **Extract History**: Build conversation history from commit chain via `extractHistory()`
3. **Handle Element Selection**: If element selected (in "Select and Edit" mode), append element's HTML to instruction
4. **Build History**: Append new instruction and optional images to history array
5. **Generate**: Call `doGenerateCode()` with `generationType: "update"` and full history
6. **Clear Input**: Reset update instruction and update images

**Sources:** [frontend/src/App.tsx:273-327]()

### Update History Format

The history array passed to the backend contains all previous interactions:

```typescript
const updatedHistory = [
  ...historyTree,  // Previous prompts from commit chain
  { 
    text: modifiedUpdateInstruction,  // Current update
    images: updateImages               // Optional attached images
  }
];
```

This enables the LLM to maintain context across iterations.

**Sources:** [frontend/src/App.tsx:309-313]()

## Regeneration and Reset

### Regeneration

Users can regenerate the initial version to get different results (useful when testing models):

```mermaid
flowchart TD
    User["User clicks Regenerate"]
    regenerate["regenerate()"]
    CheckHead{"head !== null?"}
    GetCommit["commits[head]"]
    CheckType{"commit.type ===\n'ai_create'?"}
    CheckInputMode{"inputMode?"}
    doCreate["doCreate(referenceImages, inputMode)"]
    doCreateFromText["doCreateFromText(initialPrompt)"]
    
    User --> regenerate
    regenerate --> CheckHead
    CheckHead -->|"No"| Error1["toast.error('No current version')"]
    CheckHead -->|"Yes"| GetCommit
    GetCommit --> CheckType
    CheckType -->|"No"| Error2["toast.error('Only first version\ncan be regenerated')"]
    CheckType -->|"Yes"| CheckInputMode
    CheckInputMode -->|"image/video"| doCreate
    CheckInputMode -->|"text"| doCreateFromText
```

**Sources:** [frontend/src/App.tsx:120-142]()

Regeneration is restricted to the first commit (`ai_create` type) to prevent confusion about which version is being regenerated. It replays the original creation parameters.

**Sources:** [frontend/src/App.tsx:120-142]()

### Reset

The `reset()` function clears all state and returns to `INITIAL`:

```mermaid
flowchart LR
    reset["reset()"]
    
    setAppState["setAppState(INITIAL)"]
    clearUpdate["setUpdateInstruction('')\nsetUpdateImages([])"]
    disableSelectEdit["disableInSelectAndEditMode()"]
    resetConsoles["resetExecutionConsoles()"]
    resetCommits["resetCommits()"]
    resetHead["resetHead()"]
    clearInputs["setInputMode('image')\nsetReferenceImages([])\nsetIsImportedFromCode(false)"]
    
    reset --> setAppState
    reset --> clearUpdate
    reset --> disableSelectEdit
    reset --> resetConsoles
    reset --> resetCommits
    reset --> resetHead
    reset --> clearInputs
```

**Sources:** [frontend/src/App.tsx:104-118]()

Reset is called:
- At the start of each `doCreate()` / `doCreateFromText()` / `importFromCode()`
- When user cancels generation during a `ai_create` commit
- Explicitly by user clicking a reset button

**Sources:** [frontend/src/App.tsx:104-118]()

## Cancellation Workflow

Users can cancel in-progress code generation:

```mermaid
sequenceDiagram
    participant User
    participant App
    participant cancelCodeGeneration
    participant wsRef
    participant cancelCodeGenerationAndReset
    participant Commit
    
    User->>App: "Click Cancel button"
    App->>cancelCodeGeneration: "User initiated cancel"
    cancelCodeGeneration->>wsRef: "close(USER_CLOSE_WEB_SOCKET_CODE)"
    
    Note over wsRef: "WebSocket triggers onCancel callback"
    
    wsRef->>cancelCodeGenerationAndReset: "onCancel()"
    cancelCodeGenerationAndReset->>Commit: "Check commit.type"
    
    alt "commit.type === 'ai_create'"
        cancelCodeGenerationAndReset->>App: "reset()"
        App-->>User: "Return to INITIAL state"
    else "commit.type === 'ai_edit'"
        cancelCodeGenerationAndReset->>App: "removeCommit(commit.hash)"
        cancelCodeGenerationAndReset->>App: "setHead(parentCommitHash)"
        cancelCodeGenerationAndReset->>App: "setAppState(CODE_READY)"
        App-->>User: "Revert to parent commit"
    end
```

**Sources:** [frontend/src/App.tsx:145-168](), [frontend/src/App.tsx:232]()

Cancellation behavior differs based on commit type:
- **First version (`ai_create`)**: Full reset to `INITIAL` state
- **Update (`ai_edit`)**: Remove incomplete commit, revert to parent

**Sources:** [frontend/src/App.tsx:150-168]()

## Workflow State Persistence

The workflow state is managed through two primary Zustand stores:

| Store | State Managed | Persisted? |
|-------|---------------|-----------|
| `useAppStore` | `appState`, `updateInstruction`, `updateImages`, `inSelectAndEditMode` | No (session only) |
| `useProjectStore` | `commits`, `head`, `inputMode`, `referenceImages`, `executionConsoles` | No (session only) |
| `usePersistedState` | `settings` (API keys, theme, model, stack) | Yes (localStorage) |

Only user settings persist across sessions via localStorage. Project state (commits, code) is ephemeral and lost on page refresh.

**Sources:** [frontend/src/App.tsx:56-80](), [frontend/src/hooks/usePersistedState.ts]()

## Error Handling

The workflow includes error handling at multiple levels:

1. **Input Validation**: Toast errors for missing/invalid inputs before generation
2. **WebSocket Errors**: Handled via `onVariantError` callback, marks variant as failed
3. **Network Failures**: Connection errors trigger `onCancel` callback
4. **History Extraction Errors**: Invalid commit chains caught and reported to user

**Sources:** [frontend/src/App.tsx:278-297](), [frontend/src/App.tsx:223-226]()

## Summary

The code generation workflow follows a linear progression from input to output with iterative refinement:

1. **Input Phase** (INITIAL): User provides image/video/text/code
2. **Generation Phase** (CODING): Backend streams code via WebSocket
3. **Review Phase** (CODE_READY): User views results, makes updates
4. **Iteration**: Repeat generation with update instructions
5. **Special Actions**: Regenerate first version or reset entirely

All state transitions are explicit and managed through the `AppState` enum, ensuring a predictable user experience.

**Sources:** [frontend/src/App.tsx:1-426](), [frontend/src/types.ts:1-48]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/llm.py](backend/llm.py)
- [backend/main.py](backend/main.py)
- [backend/poetry.lock](backend/poetry.lock)
- [backend/pyproject.toml](backend/pyproject.toml)
- [backend/routes/generate_code.py](backend/routes/generate_code.py)
- [frontend/src/constants.ts](frontend/src/constants.ts)
- [frontend/src/generateCode.ts](frontend/src/generateCode.ts)

</details>



This page describes the FastAPI backend server architecture, including its application structure, dependency management, process model, and core design patterns. For detailed information about specific subsystems, see:
- [Code Generation Pipeline](#5.1) - The middleware-based WebSocket pipeline for code generation
- [LLM Provider Integration](#5.2) - Multi-provider model selection and streaming
- [Prompt Engineering](#5.3) - Prompt assembly and templating
- [API Endpoints](#5.4) - REST API endpoints for evaluations and configuration

---

## Overview

The backend is a Python FastAPI application that serves as the intermediary between the React frontend and multiple LLM providers (OpenAI, Anthropic, Google GenAI). It runs as an ASGI server on port 7001 and handles both WebSocket connections for real-time code generation streaming and REST API endpoints for configuration and evaluation management.

The architecture employs a pipeline pattern with composable middleware stages, enabling clean separation of concerns and extensibility. Each code generation request flows through a series of processing stages—from parameter validation to parallel LLM invocation to post-processing—with comprehensive error handling at each level.

**Sources:** [backend/main.py:1-27](), [backend/routes/generate_code.py:1-960]()

---

## Application Structure

### FastAPI Application Setup

```mermaid
graph TB
    subgraph "Application Bootstrap"
        DotEnv["load_dotenv()<br/>.env file loading"]
        FastAPIApp["FastAPI()<br/>Main application instance"]
        CORS["CORSMiddleware<br/>Cross-origin configuration"]
    end
    
    subgraph "Router Registration"
        GenerateCodeRouter["generate_code.router<br/>/generate-code WebSocket"]
        ScreenshotRouter["screenshot.router<br/>/screenshot endpoint"]
        HomeRouter["home.router<br/>/ root endpoint"]
        EvalsRouter["evals.router<br/>/evals/* endpoints"]
    end
    
    DotEnv --> FastAPIApp
    FastAPIApp --> CORS
    CORS --> GenerateCodeRouter
    CORS --> ScreenshotRouter
    CORS --> HomeRouter
    CORS --> EvalsRouter
```

**Application Initialization Flow**

The backend initialization follows a specific order defined in [backend/main.py:1-27]():

1. **Environment Loading** - `load_dotenv()` loads API keys and configuration from `backend/.env`
2. **Application Creation** - `FastAPI()` instantiates the application with OpenAPI documentation disabled
3. **CORS Configuration** - Middleware allows all origins, credentials, methods, and headers
4. **Router Registration** - Four routers are included for different endpoint groups

The application intentionally disables built-in API documentation (`openapi_url=None, docs_url=None, redoc_url=None`) as it's not needed for production use.

**Sources:** [backend/main.py:1-27]()

---

## Server Process Model

### ASGI Server Architecture

```mermaid
graph LR
    subgraph "Server Layer"
        Uvicorn["uvicorn<br/>ASGI Server<br/>Port 7001"]
    end
    
    subgraph "Application Layer"
        FastAPI["FastAPI<br/>Application"]
    end
    
    subgraph "Concurrent Handling"
        AsyncioEventLoop["asyncio Event Loop<br/>Async/await concurrency"]
        WebSocketTask["WebSocket Tasks<br/>Code generation streams"]
        HTTPTask["HTTP Tasks<br/>REST endpoint handlers"]
    end
    
    Uvicorn --> FastAPI
    FastAPI --> AsyncioEventLoop
    AsyncioEventLoop --> WebSocketTask
    AsyncioEventLoop --> HTTPTask
```

**Key Characteristics:**

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Server** | Uvicorn | ASGI server implementation for async Python applications |
| **Framework** | FastAPI | Modern async web framework with automatic validation |
| **Concurrency** | asyncio | Python's native async/await event loop for concurrent I/O |
| **Port** | 7001 | Default backend listening port |

The server uses Python's `asyncio` for concurrency, enabling efficient handling of multiple simultaneous WebSocket connections and HTTP requests without threading overhead. This is critical for streaming responses from multiple LLM providers in parallel.

**Sources:** [backend/pyproject.toml:11-12](), [backend/main.py:1-27]()

---

## Dependency Management

### Core Dependencies

The backend uses **Poetry** for deterministic dependency resolution and lockfile management. Key dependencies are organized by function:

**Web Framework Stack**

```mermaid
graph TB
    Application["Application Code"]
    
    subgraph "Web Layer"
        FastAPI["fastapi ^0.115.6<br/>Web framework"]
        Uvicorn["uvicorn ^0.25.0<br/>ASGI server"]
        WebSockets["websockets ^14.1<br/>WebSocket protocol"]
        Pydantic["pydantic ^2.10<br/>Data validation"]
    end
    
    subgraph "HTTP Clients"
        HTTPX["httpx ^0.28.1<br/>Async HTTP client"]
        AIOHTTP["aiohttp ^3.9.5<br/>Alternative async client"]
    end
    
    Application --> FastAPI
    FastAPI --> Pydantic
    FastAPI --> Uvicorn
    FastAPI --> WebSockets
    Application --> HTTPX
    Application --> AIOHTTP
```

**LLM Provider SDKs**

```mermaid
graph TB
    CodeGeneration["Code Generation Logic"]
    
    subgraph "LLM Provider SDKs"
        OpenAI["openai ^1.2.4<br/>GPT models"]
        Anthropic["anthropic ^0.51.0<br/>Claude models"]
        GoogleGenAI["google-genai ^1.16.1<br/>Gemini models"]
    end
    
    subgraph "Observability"
        Langfuse["langfuse ^3.0.2<br/>LLM observability"]
    end
    
    CodeGeneration --> OpenAI
    CodeGeneration --> Anthropic
    CodeGeneration --> GoogleGenAI
    CodeGeneration --> Langfuse
```

**Utility Libraries**

| Library | Version | Purpose |
|---------|---------|---------|
| `beautifulsoup4` | ^4.12.2 | HTML parsing and content extraction |
| `pillow` | ^10.3.0 | Image processing and manipulation |
| `moviepy` | ^1.0.3 | Video frame extraction for video mode |
| `python-dotenv` | ^1.0.0 | Environment variable loading |

**Sources:** [backend/pyproject.toml:9-27]()

---

## Core Architecture Patterns

### Pipeline Pattern

The backend employs a **middleware-based pipeline pattern** for code generation requests. This pattern provides:
- Separation of concerns across processing stages
- Composable middleware components
- Consistent error handling and logging
- Easy extension with new stages

```mermaid
graph LR
    Request["WebSocket<br/>Connection"] --> Pipeline["Pipeline"]
    
    subgraph "Middleware Chain Execution"
        Pipeline --> M1["WebSocketSetupMiddleware"]
        M1 --> M2["ParameterExtractionMiddleware"]
        M2 --> M3["StatusBroadcastMiddleware"]
        M3 --> M4["PromptCreationMiddleware"]
        M4 --> M5["CodeGenerationMiddleware"]
        M5 --> M6["PostProcessingMiddleware"]
    end
    
    M6 --> Response["WebSocket<br/>Close"]
```

**Pipeline Class Structure**

The `Pipeline` class ([backend/routes/generate_code.py:116-151]()) implements a composable middleware chain:

- **Middleware Registration** - `use(middleware)` adds middleware to the chain
- **Chain Building** - Middleware are wrapped in reverse order to create a nested execution chain
- **Context Passing** - `PipelineContext` carries state through all stages
- **Async Execution** - Each middleware can perform async operations

**Middleware Base Class**

All middleware inherit from `Middleware` ([backend/routes/generate_code.py:105-113]()):

```python
class Middleware(ABC):
    @abstractmethod
    async def process(
        self, context: PipelineContext, next_func: Callable[[], Awaitable[None]]
    ) -> None:
        pass
```

Each middleware receives the shared context and a `next_func` callable to continue the chain. This allows middleware to execute logic before and after downstream stages.

**Sources:** [backend/routes/generate_code.py:105-151]()

### Context Object Pattern

```mermaid
graph TB
    subgraph "PipelineContext Dataclass"
        WebSocket["websocket: WebSocket<br/>Connection instance"]
        WSComm["ws_comm: WebSocketCommunicator<br/>Communication helper"]
        Params["params: Dict[str, str]<br/>Raw request parameters"]
        ExtractedParams["extracted_params: ExtractedParams<br/>Validated parameters"]
        PromptMessages["prompt_messages: List[ChatCompletionMessageParam]<br/>LLM prompt"]
        ImageCache["image_cache: Dict[str, str]<br/>Base64 image cache"]
        VariantModels["variant_models: List[Llm]<br/>Selected models"]
        Completions["completions: List[str]<br/>Generated code"]
        VariantCompletions["variant_completions: Dict[int, str]<br/>Per-variant code"]
        Metadata["metadata: Dict[str, Any]<br/>Additional data"]
    end
    
    WebSocket -.-> WSComm
    Params -.-> ExtractedParams
    ExtractedParams -.-> PromptMessages
    ExtractedParams -.-> VariantModels
    VariantModels -.-> VariantCompletions
    VariantCompletions -.-> Completions
```

The `PipelineContext` ([backend/routes/generate_code.py:79-103]()) is a dataclass that carries state through the entire pipeline:

**Progressive Population:**
1. **WebSocketSetupMiddleware** - Initializes `websocket` and `ws_comm`
2. **ParameterExtractionMiddleware** - Populates `params` and `extracted_params`
3. **PromptCreationMiddleware** - Builds `prompt_messages` and `image_cache`
4. **CodeGenerationMiddleware** - Selects `variant_models`, generates `variant_completions`
5. **PostProcessingMiddleware** - Processes `completions` for logging

This pattern eliminates the need to pass numerous parameters between functions and provides a single source of truth for request state.

**Sources:** [backend/routes/generate_code.py:79-103]()

---

## Component Overview

### WebSocket Communication

```mermaid
graph TB
    subgraph "WebSocketCommunicator Class"
        Accept["accept()<br/>Accept connection"]
        SendMessage["send_message(type, value, variantIndex)<br/>Send typed messages"]
        ThrowError["throw_error(message)<br/>Send error and close"]
        ReceiveParams["receive_params()<br/>Receive parameters"]
        Close["close()<br/>Close connection"]
    end
    
    subgraph "Message Types"
        Chunk["chunk - Streaming code tokens"]
        Status["status - Generation status"]
        SetCode["setCode - Complete code"]
        Error["error - Global error"]
        VariantComplete["variantComplete - Variant done"]
        VariantError["variantError - Variant error"]
        VariantCount["variantCount - Number of variants"]
    end
    
    SendMessage --> Chunk
    SendMessage --> Status
    SendMessage --> SetCode
    SendMessage --> Error
    SendMessage --> VariantComplete
    SendMessage --> VariantError
    SendMessage --> VariantCount
    ThrowError --> Error
```

The `WebSocketCommunicator` class ([backend/routes/generate_code.py:154-206]()) encapsulates WebSocket protocol handling:

- **Consistent Interface** - Unified methods for sending different message types
- **Debug Logging** - Prints all messages to console for backend debugging
- **Error Handling** - Tracks connection state to prevent double-close errors
- **Type Safety** - Uses `MessageType` literal for valid message types

**Message Format:** All messages are JSON objects with `type`, `value`, and `variantIndex` fields, enabling the frontend to route messages to the correct variant UI component.

**Sources:** [backend/routes/generate_code.py:49-58, 154-206]()

### Model Management

```mermaid
graph TB
    subgraph "llm.py Model Registry"
        LlmEnum["Llm(Enum)<br/>Model identifier enum"]
        ModelProvider["MODEL_PROVIDER: dict[Llm, str]<br/>Model to provider mapping"]
        OpenAIModels["OPENAI_MODELS: set[Llm]<br/>OpenAI model set"]
        AnthropicModels["ANTHROPIC_MODELS: set[Llm]<br/>Anthropic model set"]
        GeminiModels["GEMINI_MODELS: set[Llm]<br/>Gemini model set"]
    end
    
    subgraph "Supported Models"
        GPT["GPT_4_1_2025_04_14<br/>GPT_4O_2024_11_20<br/>O1_2024_12_17"]
        Claude["CLAUDE_3_7_SONNET_2025_02_19<br/>CLAUDE_4_5_SONNET_2025_09_29<br/>CLAUDE_4_SONNET_2025_05_14"]
        Gemini["GEMINI_2_0_FLASH<br/>GEMINI_2_0_FLASH_EXP<br/>GEMINI_2_5_FLASH_PREVIEW_05_20"]
    end
    
    LlmEnum --> ModelProvider
    ModelProvider --> OpenAIModels
    ModelProvider --> AnthropicModels
    ModelProvider --> GeminiModels
    
    OpenAIModels --> GPT
    AnthropicModels --> Claude
    GeminiModels --> Gemini
```

The `Llm` enum ([backend/llm.py:6-29]()) serves as the single source of truth for supported models:

**Design Benefits:**
- **Type Safety** - Enum prevents typos and invalid model names
- **Provider Mapping** - `MODEL_PROVIDER` dictionary explicitly maps each model to its provider
- **Convenience Sets** - Pre-computed sets (`OPENAI_MODELS`, `ANTHROPIC_MODELS`, `GEMINI_MODELS`) enable fast membership checks
- **Version Tracking** - Full model version strings (e.g., `gpt-4.1-2025-04-14`) ensure reproducibility

**Sources:** [backend/llm.py:1-71]()

### Stage Classes

```mermaid
graph TB
    subgraph "Processing Stages"
        ParameterExtraction["ParameterExtractionStage<br/>Validates and extracts params"]
        ModelSelection["ModelSelectionStage<br/>Selects variant models"]
        PromptCreation["PromptCreationStage<br/>Assembles prompts"]
        MockResponse["MockResponseStage<br/>Debug mock responses"]
        VideoGeneration["VideoGenerationStage<br/>Video input handling"]
        ParallelGeneration["ParallelGenerationStage<br/>Parallel LLM invocation"]
        PostProcessing["PostProcessingStage<br/>Logging and cleanup"]
    end
    
    subgraph "Stage Responsibilities"
        Validation["Parameter validation<br/>API key resolution<br/>Type casting"]
        Selection["Model cycling<br/>API key checks<br/>Input mode handling"]
        Assembly["Prompt template selection<br/>History integration<br/>Image encoding"]
        Mocking["Test data generation<br/>Mock streaming"]
        VideoProc["Claude Opus invocation<br/>Video frame processing"]
        Parallel["Task creation<br/>Concurrent execution<br/>Image generation<br/>Error isolation"]
        Logging["HTML extraction<br/>Log writing<br/>Cleanup"]
    end
    
    ParameterExtraction --> Validation
    ModelSelection --> Selection
    PromptCreation --> Assembly
    MockResponse --> Mocking
    VideoGeneration --> VideoProc
    ParallelGeneration --> Parallel
    PostProcessing --> Logging
```

Each stage class encapsulates a specific responsibility in the code generation process:

| Stage Class | Key Methods | Purpose |
|-------------|-------------|---------|
| `ParameterExtractionStage` | `extract_and_validate()` | Validates request parameters, resolves API keys from env/settings |
| `ModelSelectionStage` | `select_models()` | Cycles through available models based on API keys and input mode |
| `PromptCreationStage` | `create_prompt()` | Assembles LLM prompts from stack templates and history |
| `ParallelGenerationStage` | `process_variants()` | Creates and executes parallel async tasks for each variant |
| `PostProcessingStage` | `process_completions()` | Extracts HTML content and writes logs |

**Isolation Benefits:** Stage classes are instantiated with only the dependencies they need (e.g., `throw_error` callback), preventing tight coupling and making testing easier.

**Sources:** [backend/routes/generate_code.py:222-535]()

---

## Configuration Management

### Environment Variables

The backend reads configuration from environment variables, with fallback support for client-supplied values:

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvFile[".env file<br/>Backend environment"]
        EnvVars["Environment Variables<br/>System/container config"]
        ClientSettings["Client Settings<br/>Settings dialog values"]
    end
    
    subgraph "Configuration Loading"
        LoadDotEnv["load_dotenv()<br/>Loads .env file"]
        ConfigModule["config.py<br/>Imports from os.environ"]
        ParamExtraction["ParameterExtractionStage<br/>_get_from_settings_dialog_or_env()"]
    end
    
    EnvFile --> LoadDotEnv
    EnvVars --> ConfigModule
    LoadDotEnv --> ConfigModule
    ClientSettings --> ParamExtraction
    ConfigModule --> ParamExtraction
```

**Priority Order:**
1. **Client Settings** - Values from frontend settings dialog (highest priority)
2. **Environment Variables** - System/container environment
3. **`.env` File** - Local development file

**Key Configuration Values:**

| Variable | Type | Purpose |
|----------|------|---------|
| `OPENAI_API_KEY` | Optional[str] | OpenAI API authentication |
| `ANTHROPIC_API_KEY` | Optional[str] | Anthropic API authentication |
| `GEMINI_API_KEY` | Optional[str] | Google GenAI authentication |
| `OPENAI_BASE_URL` | Optional[str] | Custom OpenAI endpoint (disabled in prod) |
| `REPLICATE_API_KEY` | Optional[str] | Replicate image generation |
| `NUM_VARIANTS` | int | Number of parallel code variants to generate |
| `IS_PROD` | bool | Production environment flag |
| `SHOULD_MOCK_AI_RESPONSE` | bool | Enable mock responses for testing |

The `_get_from_settings_dialog_or_env()` method ([backend/routes/generate_code.py:297-310]()) implements the priority resolution, preferring client-supplied values over environment variables.

**Sources:** [backend/routes/generate_code.py:9-17, 297-310](), [backend/main.py:1-4]()

---

## Error Handling Strategy

### Per-Variant Error Isolation

```mermaid
graph TB
    subgraph "Parallel Variant Processing"
        V1["Variant 1<br/>Task"]
        V2["Variant 2<br/>Task"]
        V3["Variant 3<br/>Task"]
    end
    
    subgraph "Error Scenarios"
        V1Success["Success<br/>Code generated"]
        V2Error["OpenAI Auth Error<br/>variantError sent"]
        V3Success["Success<br/>Code generated"]
    end
    
    subgraph "Result Aggregation"
        PartialSuccess["2/3 variants complete<br/>variantCompletions: {0: code1, 2: code3}"]
        NoTotalFailure["Not treated as total failure"]
    end
    
    V1 --> V1Success
    V2 --> V2Error
    V3 --> V3Success
    
    V1Success --> PartialSuccess
    V2Error --> PartialSuccess
    V3Success --> PartialSuccess
    PartialSuccess --> NoTotalFailure
```

The backend implements **independent error handling per variant**:

**Error Types:**
- **`variantError`** - Sent for individual variant failures (e.g., API authentication error)
- **`error`** - Sent only for catastrophic failures affecting all variants

**Key Implementation Details:**

1. **Parallel Task Execution** - `asyncio.gather(*variant_processors, return_exceptions=True)` prevents one task's exception from cancelling others ([backend/routes/generate_code.py:582]())

2. **VariantErrorAlreadySent Exception** - Special exception class that signals an error message was already sent to prevent duplicate error messages ([backend/routes/generate_code.py:71-76, 670, 774]())

3. **Partial Success Handling** - If at least one variant succeeds, the request is considered successful. Empty string is stored for failed variants ([backend/routes/generate_code.py:916-921]())

**OpenAI-Specific Error Handling:**

The code distinguishes between different OpenAI error types:
- `openai.AuthenticationError` - Invalid API key
- `openai.NotFoundError` - Model not available
- `openai.RateLimitError` - Quota exceeded

Each produces a user-friendly error message with guidance for resolution ([backend/routes/generate_code.py:658-697]()).

**Sources:** [backend/routes/generate_code.py:71-76, 537-776]()

---

## Deployment Architecture

```mermaid
graph TB
    subgraph "Container/Host"
        DotEnv[".env file<br/>API keys and config"]
        PythonRuntime["Python 3.11+<br/>Runtime environment"]
        BackendCode["Backend Code<br/>FastAPI application"]
    end
    
    subgraph "Process"
        UvicornServer["Uvicorn Server<br/>Port 7001"]
        AsyncWorkers["Asyncio Event Loop<br/>Concurrent request handling"]
    end
    
    subgraph "External Services"
        OpenAIAPI["OpenAI API<br/>GPT models"]
        AnthropicAPI["Anthropic API<br/>Claude models"]
        GeminiAPI["Google GenAI API<br/>Gemini models"]
    end
    
    DotEnv --> BackendCode
    PythonRuntime --> UvicornServer
    BackendCode --> UvicornServer
    UvicornServer --> AsyncWorkers
    
    AsyncWorkers --> OpenAIAPI
    AsyncWorkers --> AnthropicAPI
    AsyncWorkers --> GeminiAPI
```

**Deployment Characteristics:**

| Aspect | Details |
|--------|---------|
| **Runtime** | Python 3.11 or higher required |
| **Dependency Manager** | Poetry creates virtual environment with locked dependencies |
| **Process Model** | Single Uvicorn process with asyncio concurrency |
| **Port** | 7001 (configurable) |
| **Concurrency** | Async/await enables high concurrent connection count |
| **Stateless** | No session state; all state in WebSocket context |
| **External Dependencies** | LLM provider APIs (OpenAI, Anthropic, Google) |

**Production Considerations:**
- Environment variables must be configured before server start
- API keys can be provided via environment or client settings dialog
- OpenAI Base URL customization is disabled in production (`IS_PROD=true`)
- CORS is configured to allow all origins for development flexibility

**Sources:** [backend/main.py:1-27](), [backend/pyproject.toml:9-27](), [backend/routes/generate_code.py:257-264]()

---

# Page: Code Generation Pipeline

# Code Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/config.py](backend/config.py)
- [backend/evals/core.py](backend/evals/core.py)
- [backend/llm.py](backend/llm.py)
- [backend/routes/generate_code.py](backend/routes/generate_code.py)

</details>



The Code Generation Pipeline is the core backend system that orchestrates the conversion of user inputs (screenshots, mockups, or text) into functional code. It implements a middleware-based pipeline pattern that processes WebSocket requests through a series of sequential stages, culminating in parallel code generation across multiple LLM variants.

For information about how individual LLM providers are integrated and called, see [LLM Provider Integration](#5.2). For details on prompt assembly and template management, see [Prompt Engineering](#5.3).

## Pipeline Architecture

The system uses a chain-of-responsibility pattern where each middleware stage processes the request, modifies shared context, and passes control to the next stage. The `Pipeline` class manages middleware execution, while `PipelineContext` carries state across all stages.

```mermaid
graph TB
    subgraph "Pipeline Execution Flow"
        WS["WebSocket Connection<br/>/generate-code"]
        Pipeline["Pipeline.execute()"]
        Context["PipelineContext<br/>(shared state)"]
    end
    
    subgraph "Middleware Chain"
        M1["WebSocketSetupMiddleware"]
        M2["ParameterExtractionMiddleware"]
        M3["StatusBroadcastMiddleware"]
        M4["PromptCreationMiddleware"]
        M5["CodeGenerationMiddleware"]
        M6["PostProcessingMiddleware"]
    end
    
    subgraph "Stage Classes"
        S1["ParameterExtractionStage"]
        S2["ModelSelectionStage"]
        S3["PromptCreationStage"]
        S4["ParallelGenerationStage"]
        S5["PostProcessingStage"]
    end
    
    WS --> Pipeline
    Pipeline --> Context
    Pipeline --> M1
    M1 --> M2
    M2 --> M3
    M3 --> M4
    M4 --> M5
    M5 --> M6
    
    M2 -.uses.-> S1
    M5 -.uses.-> S2
    M4 -.uses.-> S3
    M5 -.uses.-> S4
    M6 -.uses.-> S5
```

**Sources:** [backend/routes/generate_code.py:116-152](), [backend/routes/generate_code.py:778-943](), [backend/routes/generate_code.py:945-959]()

### Pipeline Class

The `Pipeline` class manages middleware registration and execution. Middlewares are added via the `use()` method and executed in reverse order to build the chain.

| Component | Type | Purpose |
|-----------|------|---------|
| `Pipeline` | Class | Orchestrates middleware chain execution |
| `use(middleware)` | Method | Registers a middleware stage |
| `execute(websocket)` | Method | Executes the complete chain |
| `_wrap_middleware()` | Method | Wraps middleware with next function |

The pipeline builds the chain by wrapping each middleware with a closure that provides the `next_func` callback. When a middleware calls `next_func()`, control passes to the next stage in the chain.

**Sources:** [backend/routes/generate_code.py:116-152]()

### PipelineContext

`PipelineContext` is a dataclass that carries mutable state through the entire pipeline. Each middleware can read from and write to this context.

```mermaid
graph LR
    subgraph "PipelineContext Fields"
        websocket["websocket: WebSocket"]
        ws_comm["ws_comm: WebSocketCommunicator"]
        params["params: Dict[str, str]"]
        extracted["extracted_params: ExtractedParams"]
        prompt["prompt_messages: List[ChatCompletionMessageParam]"]
        cache["image_cache: Dict[str, str]"]
        models["variant_models: List[Llm]"]
        completions["completions: List[str]"]
        variant_comp["variant_completions: Dict[int, str]"]
        metadata["metadata: Dict[str, Any]"]
    end
    
    websocket --> ws_comm
    params --> extracted
    extracted --> models
    extracted --> prompt
    prompt --> completions
    models --> variant_comp
    variant_comp --> completions
```

**Sources:** [backend/routes/generate_code.py:79-103]()

| Field | Type | Set By | Purpose |
|-------|------|--------|---------|
| `websocket` | `WebSocket` | Pipeline | Raw WebSocket connection |
| `ws_comm` | `WebSocketCommunicator` | Setup Middleware | Communication helper |
| `params` | `Dict[str, str]` | Parameter Middleware | Raw request parameters |
| `extracted_params` | `ExtractedParams` | Parameter Middleware | Validated parameters |
| `prompt_messages` | `List[ChatCompletionMessageParam]` | Prompt Middleware | Assembled prompt |
| `image_cache` | `Dict[str, str]` | Prompt Middleware | Cached image data |
| `variant_models` | `List[Llm]` | Code Gen Middleware | Selected models |
| `completions` | `List[str]` | Code Gen Middleware | Generated code results |
| `variant_completions` | `Dict[int, str]` | Code Gen Middleware | Per-variant code map |
| `metadata` | `Dict[str, Any]` | Any | Additional context data |

## WebSocket Communication

The `WebSocketCommunicator` class encapsulates all WebSocket operations with consistent error handling and message formatting.

### Message Types

The system defines 7 message types sent from backend to frontend:

| Message Type | Purpose | When Sent |
|--------------|---------|-----------|
| `chunk` | Stream code tokens | During LLM response streaming |
| `status` | General status update | Before starting generation |
| `setCode` | Complete code variant | When variant finishes |
| `error` | Critical error | Fatal errors requiring connection close |
| `variantComplete` | Variant success notification | After successful variant generation |
| `variantError` | Per-variant error | When individual variant fails |
| `variantCount` | Number of variants | At pipeline start |

**Sources:** [backend/routes/generate_code.py:50-58](), [backend/routes/generate_code.py:154-206]()

### WebSocketCommunicator Methods

```mermaid
graph TB
    subgraph "WebSocketCommunicator"
        accept["accept()<br/>Accept connection"]
        send["send_message(type, value, variantIndex)<br/>Send typed message"]
        throw["throw_error(message)<br/>Send error and close"]
        receive["receive_params()<br/>Receive client params"]
        close["close()<br/>Clean shutdown"]
    end
    
    accept --> receive
    receive --> send
    send --> close
    throw --> close
```

**Sources:** [backend/routes/generate_code.py:154-206]()

The `send_message()` method prints debug output to the backend console based on message type, helping developers track generation progress.

## Middleware Stages

Each middleware implements the `Middleware` abstract base class with a single `process()` method that receives the context and a `next_func` callback.

### WebSocketSetupMiddleware

**Responsibility:** Accept WebSocket connection and ensure cleanup on exit.

```python
async def process(context, next_func):
    context.ws_comm = WebSocketCommunicator(context.websocket)
    await context.ws_comm.accept()
    try:
        await next_func()
    finally:
        await context.ws_comm.close()
```

This middleware guarantees the WebSocket is closed even if an exception occurs in downstream stages.

**Sources:** [backend/routes/generate_code.py:781-796]()

### ParameterExtractionMiddleware

**Responsibility:** Receive and validate request parameters.

This middleware uses `ParameterExtractionStage` to:
1. Receive parameters from client via `receive_params()`
2. Validate stack type against `Stack` literal type
3. Validate input mode against `InputMode` literal type
4. Extract API keys from settings or environment variables
5. Extract generation type (`create` or `update`)
6. Extract prompt content and history
7. Store validated parameters in `context.extracted_params`

```mermaid
graph LR
    subgraph "Parameter Extraction Flow"
        receive["Receive params<br/>from WebSocket"]
        validate_stack["Validate stack<br/>(html_tailwind, react, etc)"]
        validate_mode["Validate input mode<br/>(image, video, text)"]
        extract_keys["Extract API keys<br/>(settings or env)"]
        extract_gen["Extract generation type<br/>(create or update)"]
        extract_prompt["Extract prompt<br/>and history"]
        store["Store in<br/>ExtractedParams"]
    end
    
    receive --> validate_stack
    validate_stack --> validate_mode
    validate_mode --> extract_keys
    extract_keys --> extract_gen
    extract_gen --> extract_prompt
    extract_prompt --> store
```

**Sources:** [backend/routes/generate_code.py:798-820](), [backend/routes/generate_code.py:222-311]()

The `_get_from_settings_dialog_or_env()` helper method [backend/routes/generate_code.py:297-310]() implements a fallback pattern: first check client-provided settings, then check environment variables.

### StatusBroadcastMiddleware

**Responsibility:** Notify client of variant count and initial status.

```python
async def process(context, next_func):
    await context.send_message("variantCount", str(NUM_VARIANTS), 0)
    for i in range(NUM_VARIANTS):
        await context.send_message("status", "Generating code...", i)
    await next_func()
```

The `NUM_VARIANTS` constant [backend/config.py:6]() determines how many parallel code generations to run (default: 4).

**Sources:** [backend/routes/generate_code.py:822-835]()

### PromptCreationMiddleware

**Responsibility:** Assemble prompts from inputs.

This middleware delegates to `PromptCreationStage.create_prompt()` [backend/routes/generate_code.py:410-432](), which calls the `create_prompt()` function from the prompts module. The result includes:
- `prompt_messages`: List of chat completion messages
- `image_cache`: Dictionary mapping image URLs to base64-encoded data

The assembled prompt is stored in `context.prompt_messages` for use by the code generation stage.

**Sources:** [backend/routes/generate_code.py:837-852](), [backend/routes/generate_code.py:404-433]()

### CodeGenerationMiddleware

**Responsibility:** Route to appropriate generation strategy and execute it.

This is the most complex middleware, implementing three distinct generation paths:

```mermaid
graph TB
    decision["Check generation mode"]
    mock["SHOULD_MOCK_AI_RESPONSE?"]
    video["input_mode == 'video'?"]
    standard["Standard generation"]
    
    mock_stage["MockResponseStage"]
    video_stage["VideoGenerationStage"]
    model_select["ModelSelectionStage"]
    parallel["ParallelGenerationStage"]
    
    decision --> mock
    mock -->|Yes| mock_stage
    mock -->|No| video
    video -->|Yes| video_stage
    video -->|No| standard
    
    standard --> model_select
    model_select --> parallel
```

**Sources:** [backend/routes/generate_code.py:854-929]()

#### Mock Mode

When `SHOULD_MOCK_AI_RESPONSE` is enabled [backend/config.py:19](), the pipeline uses `MockResponseStage` to generate a pre-defined response without calling any LLM. This is useful for testing and debugging.

**Sources:** [backend/routes/generate_code.py:860-866](), [backend/routes/generate_code.py:435-463]()

#### Video Mode

For `input_mode == "video"`, the system uses `VideoGenerationStage` [backend/routes/generate_code.py:465-510](), which:
1. Requires Anthropic API key (throws error if missing)
2. Uses Claude 3 Opus model specifically
3. Calls `stream_claude_response_native()` with `VIDEO_PROMPT`
4. Includes thinking tokens in the response

**Sources:** [backend/routes/generate_code.py:870-878]()

#### Standard Generation Path

For normal generation (image or text input, not video), the middleware:

1. **Model Selection:** Calls `ModelSelectionStage.select_models()` to determine which LLMs to use
2. **Parallel Generation:** Instantiates `ParallelGenerationStage` and calls `process_variants()`
3. **Error Checking:** Validates that at least one variant succeeded
4. **Result Formatting:** Converts the `variant_completions` dictionary to a list

**Sources:** [backend/routes/generate_code.py:879-922]()

### PostProcessingMiddleware

**Responsibility:** Log results and perform cleanup.

This middleware uses `PostProcessingStage` [backend/routes/generate_code.py:512-535]() to:
1. Filter out empty completions
2. Extract HTML content from the first valid completion
3. Write logs via `write_logs()` for debugging

WebSocket closing is handled by `WebSocketSetupMiddleware`, so this stage does not close the connection.

**Sources:** [backend/routes/generate_code.py:931-943]()

## Stage Classes

Stage classes encapsulate specific business logic and are instantiated within middleware. Unlike middleware, stages don't have a standardized interface—each has methods tailored to its purpose.

### ParameterExtractionStage

**Key Method:** `extract_and_validate(params: Dict[str, str]) -> ExtractedParams`

This stage performs comprehensive parameter validation:

| Parameter | Validation | Error Handling |
|-----------|-----------|----------------|
| `generatedCodeConfig` | Must be valid `Stack` type | Throw error with invalid value |
| `inputMode` | Must be valid `InputMode` type | Throw error with invalid value |
| `openAiApiKey` | Extract from settings or env | Allow None (validated later) |
| `anthropicApiKey` | Extract from settings or env | Allow None (validated later) |
| `openAiBaseURL` | Only in non-prod | Disable in production for security |
| `isImageGenerationEnabled` | Boolean flag | Default to True |
| `generationType` | Must be "create" or "update" | Throw error with invalid value |
| `prompt` | Extract prompt content | Default to empty text/images |
| `history` | Extract conversation history | Default to empty list |
| `isImportedFromCode` | Boolean flag | Default to False |

**Sources:** [backend/routes/generate_code.py:222-311]()

### ModelSelectionStage

**Key Method:** `select_models(...) -> List[Llm]`

This stage implements intelligent model selection based on:
- Available API keys (OpenAI, Anthropic, Gemini)
- Input mode (text vs image/video)
- Generation type (create vs update)
- Number of variants requested

```mermaid
graph TB
    keys{"Available API Keys?"}
    all["All 3 providers"]
    openai_anthropic["OpenAI + Anthropic"]
    anthropic_only["Anthropic only"]
    openai_only["OpenAI only"]
    none["No keys - Error"]
    
    all_models["[GPT_4_1, CLAUDE_3_7, GEMINI_2_0]<br/>or [GPT_4_1, CLAUDE_3_7, CLAUDE_4]"]
    two_models["[CLAUDE_3_7, GPT_4_1]"]
    claude_models["[CLAUDE_3_7, CLAUDE_4_5]"]
    gpt_models["[GPT_4_1, GPT_4O]"]
    
    cycle["Cycle through models<br/>to reach NUM_VARIANTS"]
    
    keys -->|"OpenAI + Anthropic + Gemini<br/>(or text mode)"| all
    keys -->|OpenAI + Anthropic| openai_anthropic
    keys -->|Anthropic only| anthropic_only
    keys -->|OpenAI only| openai_only
    keys -->|None| none
    
    all --> all_models
    openai_anthropic --> two_models
    anthropic_only --> claude_models
    openai_only --> gpt_models
    
    all_models --> cycle
    two_models --> cycle
    claude_models --> cycle
    gpt_models --> cycle
```

**Sources:** [backend/routes/generate_code.py:313-402]()

The `_get_variant_models()` method [backend/routes/generate_code.py:352-401]() implements model cycling: if 2 models are available and 5 variants are requested, the result is `[A, B, A, B, A]`.

**Special Cases:**
- For text input mode, the third model is `CLAUDE_4_SONNET` instead of `GEMINI_2_0_FLASH`
- For video input mode, Gemini is not available for updates (uses Claude instead)
- Gemini only works for `create` generation type, not `update`

### PromptCreationStage

**Key Method:** `create_prompt(extracted_params: ExtractedParams) -> tuple[List[ChatCompletionMessageParam], Dict[str, str]]`

This stage is a thin wrapper around the `create_prompt()` function from the prompts module. It handles:
1. Passing all extracted parameters to the prompt assembly function
2. Receiving assembled messages and image cache
3. Printing prompt summary via `print_prompt_summary()` [backend/utils.py]()
4. Error handling with user-friendly message

**Sources:** [backend/routes/generate_code.py:404-433]()

### ParallelGenerationStage

**Key Method:** `process_variants(...) -> Dict[int, str]`

This stage orchestrates parallel code generation across multiple LLM variants. It implements independent per-variant error handling, ensuring one variant's failure doesn't affect others.

```mermaid
graph TB
    subgraph "ParallelGenerationStage Flow"
        create_tasks["_create_generation_tasks()<br/>Build coroutine for each variant"]
        launch["asyncio.create_task()<br/>Launch all variants"]
        process["_process_variant_completion()<br/>Per-variant processor"]
        gather["asyncio.gather()<br/>Wait for all variants"]
    end
    
    subgraph "Per-Variant Processing"
        await_completion["Await LLM completion"]
        image_gen["_perform_image_generation()<br/>Optional DALL-E/Replicate"]
        extract["extract_html_content()"]
        send_code["send_message('setCode')"]
        send_complete["send_message('variantComplete')"]
    end
    
    subgraph "Error Handling"
        catch_error["Catch variant exception"]
        check_sent{"VariantErrorAlreadySent?"}
        send_error["send_message('variantError')"]
        continue["Continue processing<br/>other variants"]
    end
    
    create_tasks --> launch
    launch --> process
    process --> await_completion
    await_completion --> image_gen
    image_gen --> extract
    extract --> send_code
    send_code --> send_complete
    send_complete --> gather
    
    await_completion -.error.-> catch_error
    image_gen -.error.-> catch_error
    catch_error --> check_sent
    check_sent -->|No| send_error
    check_sent -->|Yes| continue
    send_error --> continue
    continue --> gather
```

**Sources:** [backend/routes/generate_code.py:537-776]()

#### Task Creation

The `_create_generation_tasks()` method [backend/routes/generate_code.py:586-636]() creates a list of coroutines based on each variant's model:

| Model Type | Streaming Function | Special Handling |
|------------|-------------------|------------------|
| OpenAI models | `_stream_openai_with_error_handling()` | Wrapped with OpenAI-specific error handling |
| Anthropic models | `stream_claude_response()` | Model selection based on generation type |
| Gemini models | `stream_gemini_response()` | Only if `GEMINI_API_KEY` available |

For Anthropic models, the stage selects between:
- `CLAUDE_3_7_SONNET` for create operations [backend/routes/generate_code.py:623]()
- `CLAUDE_4_5_SONNET` for update operations [backend/routes/generate_code.py:625]()

#### Independent Variant Processing

Each variant is processed by `_process_variant_completion()` [backend/routes/generate_code.py:731-776](), which:

1. Awaits the variant's async task
2. Logs completion duration
3. Stores result in `variant_completions` dictionary
4. Performs image generation (if enabled)
5. Extracts HTML content
6. Sends `setCode` message with processed HTML
7. Sends `variantComplete` notification

If any step fails, the error is caught and a `variantError` message is sent, but other variants continue unaffected.

#### Error Handling Strategy

The stage implements sophisticated error handling:

**OpenAI-Specific Errors** [backend/routes/generate_code.py:642-698]():
- `openai.AuthenticationError`: Invalid API key message with purchase option in prod
- `openai.NotFoundError`: Model access issue with troubleshooting link
- `openai.RateLimitError`: Quota exceeded message with purchase option in prod

Each error sends a `variantError` message, then raises `VariantErrorAlreadySent` to prevent duplicate error messages.

**Generic Errors** [backend/routes/generate_code.py:768-775]():
- Catches any exception during generation or post-processing
- Checks if error is `VariantErrorAlreadySent` (already reported to user)
- If not already sent, sends `variantError` message
- Prints stack trace for debugging
- Other variants continue processing

#### Image Generation Integration

The `_perform_image_generation()` method [backend/routes/generate_code.py:699-729]() conditionally generates images:

1. Checks `should_generate_images` flag
2. Selects image generation model:
   - Flux (via Replicate) if `REPLICATE_API_KEY` available
   - DALL-E 3 (via OpenAI) if only `openai_api_key` available
   - Skip if no keys available
3. Calls `generate_images()` with completion, API key, and image cache
4. Returns updated completion with generated image URLs

**Sources:** [backend/routes/generate_code.py:699-729]()

### PostProcessingStage

**Key Method:** `process_completions(...) -> None`

This stage performs final cleanup:

1. Filters completions to remove empty strings
2. If any valid completion exists:
   - Extracts HTML content from first valid completion
   - Writes logs via `write_logs(prompt_messages, html_content)`
3. Does NOT close WebSocket (handled by setup middleware)

**Sources:** [backend/routes/generate_code.py:512-535]()

## Pipeline Execution Flow

The complete request flow through the pipeline:

```mermaid
sequenceDiagram
    participant Client
    participant WS as WebSocket Endpoint
    participant Pipeline
    participant Setup as WebSocketSetupMiddleware
    participant Param as ParameterExtractionMiddleware
    participant Status as StatusBroadcastMiddleware
    participant Prompt as PromptCreationMiddleware
    participant CodeGen as CodeGenerationMiddleware
    participant Post as PostProcessingMiddleware
    
    Client->>WS: Connect to /generate-code
    WS->>Pipeline: execute(websocket)
    Pipeline->>Setup: process(context)
    Setup->>Setup: accept WebSocket
    Setup->>Param: next_func()
    
    Param->>Param: receive_params()
    Param->>Param: extract_and_validate()
    Param->>Status: next_func()
    
    Status->>Client: variantCount message
    loop For each variant
        Status->>Client: status: "Generating code..."
    end
    Status->>Prompt: next_func()
    
    Prompt->>Prompt: create_prompt()
    Prompt->>CodeGen: next_func()
    
    CodeGen->>CodeGen: select_models()
    CodeGen->>CodeGen: ParallelGenerationStage
    
    par Variant 1
        CodeGen->>Client: chunk messages
        CodeGen->>Client: setCode
        CodeGen->>Client: variantComplete
    and Variant 2
        CodeGen->>Client: chunk messages
        CodeGen->>Client: setCode
        CodeGen->>Client: variantComplete
    and Variant N
        CodeGen->>Client: chunk messages
        CodeGen->>Client: setCode or variantError
    end
    
    CodeGen->>Post: next_func()
    Post->>Post: process_completions()
    Post->>Post: write_logs()
    Post->>Setup: return
    Setup->>Setup: close WebSocket
    Setup->>Pipeline: return
    Pipeline->>WS: return
```

**Sources:** [backend/routes/generate_code.py:945-959](), [backend/routes/generate_code.py:128-151]()

## Configuration and Constants

The pipeline behavior is controlled by several configuration values:

| Constant | Location | Purpose | Default |
|----------|----------|---------|---------|
| `NUM_VARIANTS` | `config.py:6` | Number of parallel variants to generate | 4 |
| `SHOULD_MOCK_AI_RESPONSE` | `config.py:19` | Enable mock responses for testing | False |
| `OPENAI_API_KEY` | `config.py:9` | OpenAI API key from environment | None |
| `ANTHROPIC_API_KEY` | `config.py:10` | Anthropic API key from environment | None |
| `GEMINI_API_KEY` | `config.py:11` | Google GenAI API key from environment | None |
| `OPENAI_BASE_URL` | `config.py:12` | Custom OpenAI API base URL | None |
| `REPLICATE_API_KEY` | `config.py:15` | Replicate API key for image generation | None |
| `IS_PROD` | `config.py:25` | Production mode flag | False |
| `APP_ERROR_WEB_SOCKET_CODE` | `ws/constants.py` | WebSocket close code for errors | Varies |

**Sources:** [backend/config.py:1-26](), [backend/routes/generate_code.py:9-18]()

## Error Handling Patterns

The pipeline implements multiple layers of error handling:

### Global Error Boundary

The `WebSocketSetupMiddleware` wraps the entire pipeline in a try-finally block, ensuring WebSocket cleanup even on exceptions.

### Middleware-Level Errors

Each middleware that might fail calls `context.throw_error(message)`, which:
1. Prints the error message
2. Sends an `error` type message to the client
3. Closes the WebSocket with `APP_ERROR_WEB_SOCKET_CODE`
4. Raises an exception to stop the pipeline

**Sources:** [backend/routes/generate_code.py:187-193]()

### Per-Variant Errors

The `ParallelGenerationStage` isolates each variant's errors:
1. Catches exceptions in `_process_variant_completion()`
2. Sends `variantError` message (if not already sent)
3. Continues processing other variants
4. Returns partial results (only successful variants)

**Sources:** [backend/routes/generate_code.py:768-775]()

### VariantErrorAlreadySent Exception

This custom exception [backend/routes/generate_code.py:71-76]() prevents duplicate error messages. When specific OpenAI errors occur, the handler sends a `variantError` message then raises `VariantErrorAlreadySent`. The outer error handler checks for this type and skips sending another error message.

**Sources:** [backend/routes/generate_code.py:71-76](), [backend/routes/generate_code.py:658-697](), [backend/routes/generate_code.py:774]()

## Message Flow Diagram

```mermaid
sequenceDiagram
    participant Client as Frontend Client
    participant WS as WebSocket<br/>/generate-code
    participant Middleware as Pipeline Middlewares
    participant LLM1 as LLM Variant 1
    participant LLM2 as LLM Variant 2
    participant LLMN as LLM Variant N
    
    Client->>WS: Connect & send params
    WS->>Middleware: Accept connection
    
    Middleware->>Client: variantCount: 4
    Middleware->>Client: status: "Generating code..." (variant 0)
    Middleware->>Client: status: "Generating code..." (variant 1)
    Middleware->>Client: status: "Generating code..." (variant 2)
    Middleware->>Client: status: "Generating code..." (variant 3)
    
    par Parallel Generation
        Middleware->>LLM1: Stream request
        loop Token streaming
            LLM1-->>Middleware: Token
            Middleware->>Client: chunk (variant 0)
        end
        LLM1-->>Middleware: Complete
        Middleware->>Client: setCode (variant 0)
        Middleware->>Client: variantComplete (variant 0)
    and
        Middleware->>LLM2: Stream request
        loop Token streaming
            LLM2-->>Middleware: Token
            Middleware->>Client: chunk (variant 1)
        end
        LLM2-->>Middleware: Complete
        Middleware->>Client: setCode (variant 1)
        Middleware->>Client: variantComplete (variant 1)
    and
        Middleware->>LLMN: Stream request
        loop Token streaming
            LLMN-->>Middleware: Token
            Middleware->>Client: chunk (variant N)
        end
        LLMN-->>Middleware: Error
        Middleware->>Client: variantError (variant N)
    end
    
    Middleware->>Middleware: Write logs
    Middleware->>WS: Close connection
    WS->>Client: Connection closed
```

**Sources:** [backend/routes/generate_code.py:154-206](), [backend/routes/generate_code.py:537-776]()

## ExtractedParams Data Structure

The `ExtractedParams` dataclass carries validated parameters through the pipeline:

| Field | Type | Purpose |
|-------|------|---------|
| `stack` | `Stack` | Output technology stack (html_tailwind, react, etc) |
| `input_mode` | `InputMode` | Type of input (image, video, text) |
| `should_generate_images` | `bool` | Whether to generate placeholder images |
| `openai_api_key` | `str \| None` | OpenAI API key if available |
| `anthropic_api_key` | `str \| None` | Anthropic API key if available |
| `openai_base_url` | `str \| None` | Custom OpenAI base URL (non-prod only) |
| `generation_type` | `Literal["create", "update"]` | Initial creation vs iterative update |
| `prompt` | `PromptContent` | User's prompt with text and images |
| `history` | `List[Dict[str, Any]]` | Conversation history for context |
| `is_imported_from_code` | `bool` | Whether starting from imported code |

**Sources:** [backend/routes/generate_code.py:208-220]()

## Integration Points

The pipeline integrates with several other backend systems:

| Integration | Location | Purpose |
|-------------|----------|---------|
| LLM Streaming | `models.py` | `stream_openai_response()`, `stream_claude_response()`, `stream_gemini_response()` |
| Prompt Assembly | `prompts/__init__.py` | `create_prompt()` function |
| Mock Responses | `mock_llm.py` | `mock_completion()` for testing |
| Image Generation | `image_generation/core.py` | `generate_images()` for placeholder images |
| HTML Extraction | `codegen/utils.py` | `extract_html_content()` for cleanup |
| Logging | `fs_logging/core.py` | `write_logs()` for debugging |
| Model Definitions | `llm.py` | `Llm` enum, model groupings |

**Sources:** [backend/routes/generate_code.py:1-65]()

---

# Page: LLM Provider Integration

# LLM Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/config.py](backend/config.py)
- [backend/evals/core.py](backend/evals/core.py)
- [backend/llm.py](backend/llm.py)
- [backend/poetry.lock](backend/poetry.lock)
- [backend/pyproject.toml](backend/pyproject.toml)
- [backend/routes/generate_code.py](backend/routes/generate_code.py)

</details>



## Purpose and Scope

This document describes how the screenshot-to-code system integrates with multiple Large Language Model (LLM) providers to generate code from visual inputs. The system supports three primary providers: OpenAI, Anthropic, and Google GenAI (Gemini), allowing users to leverage different models based on availability, performance, and preference.

For information about how prompts are constructed and sent to these providers, see [Prompt Engineering](#5.3). For details on the overall code generation pipeline that orchestrates LLM calls, see [Code Generation Pipeline](#5.1).

Sources: [backend/routes/generate_code.py:1-960](), [backend/llm.py:1-71]()

---

## Provider Architecture Overview

The system implements a multi-provider architecture that abstracts LLM interactions behind a common interface while supporting provider-specific features. This design enables:

- **Provider Flexibility**: Users can switch between OpenAI, Anthropic, and Gemini models
- **Parallel Variant Generation**: Multiple models from different providers can generate code simultaneously
- **Provider-Specific Optimization**: Each provider has specialized streaming and error handling
- **Graceful Degradation**: If one provider fails, others can still complete their work

```mermaid
graph TB
    subgraph "Request Layer"
        CR["Code Generation Request"]
    end
    
    subgraph "Model Selection Layer"
        MS["ModelSelectionStage"]
        MS --> KC{"API Keys<br/>Available?"}
    end
    
    subgraph "Provider Routing"
        PGS["ParallelGenerationStage"]
        PGS --> OM{"Model in<br/>OPENAI_MODELS?"}
        PGS --> AM{"Model in<br/>ANTHROPIC_MODELS?"}
        PGS --> GM{"Model in<br/>GEMINI_MODELS?"}
    end
    
    subgraph "OpenAI Provider"
        OSF["stream_openai_response"]
        OAPI["OpenAI API<br/>gpt-4.1-2025-04-14<br/>gpt-4o-2024-11-20"]
    end
    
    subgraph "Anthropic Provider"
        ASF["stream_claude_response"]
        AAPI["Anthropic API<br/>claude-3-7-sonnet-20250219<br/>claude-sonnet-4-5-20250929"]
    end
    
    subgraph "Gemini Provider"
        GSF["stream_gemini_response"]
        GAPI["Google GenAI API<br/>gemini-2.0-flash"]
    end
    
    CR --> MS
    KC --> PGS
    
    OM -->|Yes| OSF
    AM -->|Yes| ASF
    GM -->|Yes| GSF
    
    OSF --> OAPI
    ASF --> AAPI
    GSF --> GAPI
    
    OAPI --> RES["Streamed Completion"]
    AAPI --> RES
    GAPI --> RES
```

**Diagram: Multi-Provider LLM Architecture**

Sources: [backend/routes/generate_code.py:313-402](), [backend/routes/generate_code.py:537-636](), [backend/llm.py:36-71]()

---

## Model Definitions and Provider Mappings

All supported models are defined in the `Llm` enum, with explicit provider mappings maintained in the `MODEL_PROVIDER` dictionary. This authoritative mapping avoids relying on naming conventions.

### Supported Models by Provider

| Provider | Model Enum | Model String | Use Case |
|----------|-----------|--------------|----------|
| **OpenAI** | `GPT_4_1_2025_04_14` | `gpt-4.1-2025-04-14` | Primary generation (create/update) |
| | `GPT_4O_2024_11_20` | `gpt-4o-2024-11-20` | Secondary variant |
| | `GPT_4_1_MINI_2025_04_14` | `gpt-4.1-mini-2025-04-14` | Lightweight tasks |
| | `O1_2024_12_17` | `o1-2024-12-17` | Reasoning-focused |
| **Anthropic** | `CLAUDE_3_7_SONNET_2025_02_19` | `claude-3-7-sonnet-20250219` | Primary creation |
| | `CLAUDE_4_5_SONNET_2025_09_29` | `claude-sonnet-4-5-20250929` | Updates |
| | `CLAUDE_4_SONNET_2025_05_14` | `claude-sonnet-4-20250514` | Text-mode alternative |
| | `CLAUDE_3_OPUS` | `claude-3-opus-20240229` | Video processing |
| **Gemini** | `GEMINI_2_0_FLASH` | `gemini-2.0-flash` | Fast creation (image/video) |
| | `GEMINI_2_5_FLASH_PREVIEW_05_20` | `gemini-2.5-flash-preview-05-20` | Experimental |

### Model Provider Groupings

The system maintains convenience sets for membership checks:

```python
OPENAI_MODELS = {m for m, p in MODEL_PROVIDER.items() if p == "openai"}
ANTHROPIC_MODELS = {m for m, p in MODEL_PROVIDER.items() if p == "anthropic"}
GEMINI_MODELS = {m for m, p in MODEL_PROVIDER.items() if p == "gemini"}
```

These sets enable efficient provider detection during routing [backend/routes/generate_code.py:596-634]().

Sources: [backend/llm.py:1-71](), [backend/routes/generate_code.py:20-26]()

---

## API Key Configuration

API keys for each provider are managed through environment variables and can be overridden via the client settings dialog. The system prioritizes client-provided keys over environment variables.

### Configuration Priority

```mermaid
graph LR
    REQ["Request Parameters"]
    ENV["Environment Variables"]
    
    REQ --> CHECK1{"openAiApiKey<br/>in params?"}
    CHECK1 -->|Yes| CKEY1["Use Client Key"]
    CHECK1 -->|No| EKEY1["Use OPENAI_API_KEY env"]
    
    REQ --> CHECK2{"anthropicApiKey<br/>in params?"}
    CHECK2 -->|Yes| CKEY2["Use Client Key"]
    CHECK2 -->|No| EKEY2["Use ANTHROPIC_API_KEY env"]
    
    REQ --> CHECK3{"Gemini Key"}
    CHECK3 --> EKEY3["Use GEMINI_API_KEY env<br/>(client override disabled)"]
    
    CKEY1 --> EXTRACT["ExtractedParams"]
    EKEY1 --> EXTRACT
    CKEY2 --> EXTRACT
    EKEY2 --> EXTRACT
    EKEY3 --> EXTRACT
```

**Diagram: API Key Resolution Flow**

### Environment Variables

Defined in [backend/config.py:8-12]():

- `OPENAI_API_KEY`: OpenAI API authentication
- `ANTHROPIC_API_KEY`: Anthropic API authentication
- `GEMINI_API_KEY`: Google GenAI API authentication
- `OPENAI_BASE_URL`: Optional custom OpenAI endpoint (disabled in production)

### Parameter Extraction Logic

The `ParameterExtractionStage` class handles key resolution using the `_get_from_settings_dialog_or_env` method [backend/routes/generate_code.py:297-310]():

1. Check request parameters for client-provided key
2. Fall back to environment variable if not provided
3. Return `None` if neither source has the key

Sources: [backend/config.py:1-26](), [backend/routes/generate_code.py:208-310]()

---

## Model Selection Logic

Model selection is a multi-step process that considers API key availability, generation type (create vs. update), input mode, and variant count. The `ModelSelectionStage` class encapsulates this logic.

### Selection Algorithm

```mermaid
graph TD
    START["Model Selection Request"]
    
    START --> KEYS{"Which API Keys<br/>Available?"}
    
    KEYS -->|"OpenAI + Anthropic<br/>+ Gemini"| THREE["3-Provider Mode"]
    KEYS -->|"OpenAI + Anthropic"| TWO["2-Provider Mode"]
    KEYS -->|"Anthropic Only"| ANT["Anthropic-Only Mode"]
    KEYS -->|"OpenAI Only"| OAI["OpenAI-Only Mode"]
    KEYS -->|"None"| ERROR["Throw Error:<br/>No API Keys"]
    
    THREE --> INPUT1{"Input Mode?"}
    INPUT1 -->|text| TMOD["[GPT_4_1, CLAUDE_3_7,<br/>CLAUDE_4_SONNET]"]
    INPUT1 -->|image/video| IMOD["[GPT_4_1, CLAUDE_3_7,<br/>GEMINI_2_0_FLASH]"]
    
    TWO --> TWOMOD["[CLAUDE_3_7, GPT_4_1]"]
    ANT --> ANTMOD["[CLAUDE_3_7,<br/>CLAUDE_4_5_SONNET]"]
    OAI --> OAIMOD["[GPT_4_1, GPT_4O]"]
    
    TMOD --> CYCLE["Cycle models<br/>for NUM_VARIANTS"]
    IMOD --> CYCLE
    TWOMOD --> CYCLE
    ANTMOD --> CYCLE
    OAIMOD --> CYCLE
    
    CYCLE --> FINAL["Return Variant Models"]
```

**Diagram: Model Selection Decision Tree**

### Variant Cycling

When `NUM_VARIANTS` exceeds available models, the system cycles through them [backend/routes/generate_code.py:396-400]():

```python
# Example: [A, B] with num_variants=5 becomes [A, B, A, B, A]
selected_models: List[Llm] = []
for i in range(num_variants):
    selected_models.append(models[i % len(models)])
```

### Create vs. Update Mode Considerations

For Anthropic models, different versions are selected based on generation type [backend/routes/generate_code.py:620-625]():

- **Create**: `CLAUDE_3_7_SONNET_2025_02_19` (newer, tested for initial generation)
- **Update**: `CLAUDE_4_5_SONNET_2025_09_29` (more stable for iterative updates)

### Special Cases

1. **Video Mode**: Forces `GEMINI_2_0_FLASH` for image/video inputs when creating
2. **Text Mode**: Uses `CLAUDE_4_SONNET_2025_05_14` as third option instead of Gemini
3. **Update Mode with Gemini**: Falls back to Claude if Gemini selected for updates

Sources: [backend/routes/generate_code.py:313-402](), [backend/routes/generate_code.py:616-634]()

---

## Streaming Response Functions

Each provider has a dedicated streaming function that handles API-specific request formatting, response parsing, and token streaming. These functions are defined in the `models` module and follow a common signature.

### Function Signatures

```mermaid
graph TB
    subgraph "Common Interface"
        PROMPT["prompt_messages:<br/>List[ChatCompletionMessageParam]"]
        APIKEY["api_key: str"]
        CALLBACK["callback:<br/>Callable[[str], Awaitable]"]
        MODEL["model_name: str"]
    end
    
    subgraph "OpenAI-Specific"
        BASEURL["base_url: str | None"]
    end
    
    subgraph "Return Type"
        COMP["Completion<br/>{duration: float, code: str}"]
    end
    
    PROMPT --> OSF["stream_openai_response"]
    APIKEY --> OSF
    CALLBACK --> OSF
    MODEL --> OSF
    BASEURL --> OSF
    
    PROMPT --> ASF["stream_claude_response"]
    APIKEY --> ASF
    CALLBACK --> ASF
    MODEL --> ASF
    
    PROMPT --> GSF["stream_gemini_response"]
    APIKEY --> GSF
    CALLBACK --> GSF
    MODEL --> GSF
    
    OSF --> COMP
    ASF --> COMP
    GSF --> COMP
```

**Diagram: Provider Streaming Function Interfaces**

### Provider-Specific Implementations

**OpenAI Streaming** [backend/routes/generate_code.py:642-697]()

- Wraps OpenAI SDK streaming API
- Supports custom base URLs via `OPENAI_BASE_URL`
- Handles authentication, rate limit, and not-found errors with user-friendly messages
- Returns timing information and extracted code

**Anthropic Streaming** [backend/routes/generate_code.py:627-634]()

- Uses native Anthropic message format
- Automatically converts OpenAI-style messages to Anthropic format
- Supports `include_thinking` parameter for Claude models
- Special handling for video mode with `CLAUDE_3_OPUS`

**Gemini Streaming** [backend/routes/generate_code.py:608-615]()

- Integrates with Google GenAI SDK
- Only used for create operations (not updates)
- Supports vision inputs for image/video modes
- Limited to fast generation use cases

### Callback Pattern

All streaming functions accept a callback that receives content chunks as they arrive:

```python
async def process_chunk(content: str, variant_index: int):
    await self.send_message("chunk", content, variant_index)
```

This enables real-time UI updates as code is generated [backend/routes/generate_code.py:638-640]().

Sources: [backend/routes/generate_code.py:27-32](), [backend/models.py:1-58]() (referenced), [backend/evals/core.py:18-57]()

---

## Provider-Specific Error Handling

Each provider requires different error handling strategies. The system implements targeted exception handling to provide actionable feedback to users.

### OpenAI Error Handling

The `_stream_openai_with_error_handling` method wraps OpenAI calls [backend/routes/generate_code.py:642-697]():

| Exception Type | User Message | Action |
|----------------|--------------|--------|
| `openai.AuthenticationError` | "Incorrect OpenAI key. Please check your key or create a new one." | Suggest key verification or purchase credits |
| `openai.NotFoundError` | Model error message + setup instructions link | Direct to troubleshooting guide |
| `openai.RateLimitError` | "You exceeded your current quota, please check your plan." | Suggest checking billing or purchasing credits |

### Error Propagation Pattern

```mermaid
graph TD
    TRY["Try: stream_openai_response"]
    
    TRY --> CATCH1{"AuthenticationError?"}
    TRY --> CATCH2{"NotFoundError?"}
    TRY --> CATCH3{"RateLimitError?"}
    TRY --> SUCCESS["Return Completion"]
    
    CATCH1 -->|Yes| MSG1["Send variantError message"]
    CATCH2 -->|Yes| MSG2["Send variantError message"]
    CATCH3 -->|Yes| MSG3["Send variantError message"]
    
    MSG1 --> RAISE1["Raise VariantErrorAlreadySent"]
    MSG2 --> RAISE2["Raise VariantErrorAlreadySent"]
    MSG3 --> RAISE3["Raise VariantErrorAlreadySent"]
    
    RAISE1 --> HANDLE["Variant Completion Handler"]
    RAISE2 --> HANDLE
    RAISE3 --> HANDLE
    
    HANDLE --> CHECK{"Is VariantErrorAlreadySent?"}
    CHECK -->|Yes| SKIP["Skip error message<br/>(already sent)"]
    CHECK -->|No| SEND["Send error message"]
```

**Diagram: Error Handling Flow with VariantErrorAlreadySent**

### VariantErrorAlreadySent Exception

This custom exception [backend/routes/generate_code.py:71-76]() prevents duplicate error messages when provider-specific errors have already been communicated to the frontend:

```python
class VariantErrorAlreadySent(Exception):
    """Exception that indicates a variantError message has already been sent"""
    def __init__(self, original_error: Exception):
        self.original_error = original_error
```

### Production-Specific Error Messages

When `IS_PROD` is `True`, error messages include additional guidance to purchase credits on the hosted platform [backend/routes/generate_code.py:664-667](), [backend/routes/generate_code.py:678-682](), [backend/routes/generate_code.py:691-694]().

Sources: [backend/routes/generate_code.py:71-76](), [backend/routes/generate_code.py:642-697](), [backend/routes/generate_code.py:768-776]()

---

## Provider Routing in Code Generation Pipeline

Provider routing occurs in the `ParallelGenerationStage` class, which creates async tasks for each variant model and routes them to the appropriate streaming function.

### Task Creation Flow

```mermaid
sequenceDiagram
    participant PGS as ParallelGenerationStage
    participant CTG as _create_generation_tasks
    participant MS as Model Selection
    participant OAI as OpenAI Task
    participant ANT as Anthropic Task
    participant GEM as Gemini Task
    
    PGS->>CTG: create_generation_tasks(variant_models)
    
    loop For each model in variant_models
        CTG->>MS: Check model in OPENAI_MODELS?
        alt OpenAI Model
            MS-->>CTG: True
            CTG->>OAI: Create _stream_openai_with_error_handling task
        else Anthropic Model
            MS-->>CTG: False (check ANTHROPIC_MODELS)
            CTG->>ANT: Create stream_claude_response task
        else Gemini Model
            MS-->>CTG: False (check GEMINI_MODELS)
            CTG->>GEM: Create stream_gemini_response task
        end
    end
    
    CTG-->>PGS: Return List[Coroutine]
    PGS->>PGS: Create async tasks with asyncio.create_task
    PGS->>PGS: Process variants with asyncio.gather
```

**Diagram: Task Creation and Provider Routing Sequence**

### Parallel Execution

The system uses `asyncio.gather` with `return_exceptions=True` to execute all variants simultaneously [backend/routes/generate_code.py:582]():

- Each variant runs independently
- Failure of one variant doesn't block others
- Errors are caught per-variant in `_process_variant_completion`
- Successful completions are stored in `variant_completions` dictionary

### Variant Task Processing

Each variant goes through these stages [backend/routes/generate_code.py:731-776]():

1. **Generation**: Await the streaming task completion
2. **Timing Log**: Print duration for monitoring
3. **Image Generation**: Optional post-processing with DALL-E or Flux
4. **HTML Extraction**: Clean and extract final HTML content
5. **Status Updates**: Send `setCode` and `variantComplete` messages
6. **Error Handling**: Catch exceptions and send `variantError` if needed

### Provider Selection Code Reference

The core routing logic [backend/routes/generate_code.py:586-636]():

```python
for index, model in enumerate(variant_models):
    if model in OPENAI_MODELS:
        # Create OpenAI task with error handling
        tasks.append(self._stream_openai_with_error_handling(...))
    elif GEMINI_API_KEY and model in GEMINI_MODELS:
        # Create Gemini task
        tasks.append(stream_gemini_response(...))
    elif model in ANTHROPIC_MODELS:
        # Create Anthropic task with model version selection
        tasks.append(stream_claude_response(...))
```

Sources: [backend/routes/generate_code.py:537-636](), [backend/routes/generate_code.py:731-776](), [backend/routes/generate_code.py:554-584]()

---

## Integration with Evaluation System

The evaluation system also utilizes provider integration through a simplified interface in `evals/core.py`. This demonstrates the consistent provider abstraction used throughout the codebase.

### Evaluation Code Generation

The `generate_code_core` function [backend/evals/core.py:18-57]() mirrors the main generation logic but without WebSocket streaming:

```python
async def generate_code_core(
    prompt_messages: list[ChatCompletionMessageParam], model: Llm
) -> str:
    if model in ANTHROPIC_MODELS:
        completion = await stream_claude_response(...)
    elif model in GEMINI_MODELS:
        completion = await stream_gemini_response(...)
    else:  # OpenAI models
        completion = await stream_openai_response(...)
    
    return completion["code"]
```

### Key Differences from Main Pipeline

- No WebSocket messaging (synchronous result return)
- No parallel variant generation (single model at a time)
- No image generation post-processing
- Simplified error handling (exceptions bubble up)

This demonstrates how the provider abstraction enables reuse of streaming functions across different use cases.

Sources: [backend/evals/core.py:1-58](), [backend/routes/generate_code.py:586-636]()

---

## Provider Configuration Summary

### Configuration Matrix

| Provider | Required Env Var | Client Override | Default Model (Create) | Notes |
|----------|------------------|-----------------|----------------------|-------|
| OpenAI | `OPENAI_API_KEY` | Yes | `GPT_4_1_2025_04_14` | Supports custom base URL |
| Anthropic | `ANTHROPIC_API_KEY` | Yes | `CLAUDE_3_7_SONNET_2025_02_19` | Different model for updates |
| Gemini | `GEMINI_API_KEY` | No | `GEMINI_2_0_FLASH` | Create-only, no client override |

### Additional Configuration

- `NUM_VARIANTS`: Controls number of parallel generations (default: 4) [backend/config.py:6]()
- `SHOULD_MOCK_AI_RESPONSE`: Enable mock responses for testing [backend/config.py:19]()
- `REPLICATE_API_KEY`: Optional for alternative image generation [backend/config.py:15]()
- `IS_PROD`: Feature flag affecting error messages [backend/config.py:25]()

### Provider Dependencies

As defined in [backend/pyproject.toml:9-26]():

- `openai = "^1.2.4"`: OpenAI SDK
- `anthropic = "^0.51.0"`: Anthropic SDK
- `google-genai = "^1.16.1"`: Google GenAI SDK

Sources: [backend/config.py:1-26](), [backend/pyproject.toml:9-26]()

---

# Page: Prompt Engineering

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/llm.py](backend/llm.py)
- [backend/prompts/__init__.py](backend/prompts/__init__.py)
- [backend/routes/generate_code.py](backend/routes/generate_code.py)

</details>



## Purpose and Scope

This document describes the prompt engineering system that assembles and formats prompts for LLM-based code generation. It covers the stack-specific system prompt templates, prompt assembly logic for different input modes (image, text, video), conversation history management, and multi-modal content formatting.

For information about how these prompts are used in the code generation pipeline, see [Code Generation Pipeline](#5.1). For details on LLM provider integration and streaming responses, see [LLM Provider Integration](#5.2).

## System Architecture Overview

The prompt engineering system acts as the bridge between user inputs and LLM API calls. It transforms raw user data (screenshots, text descriptions, conversation history) into structured prompt messages that conform to each LLM provider's expected format.

```mermaid
graph TB
    subgraph "Input Sources"
        UserImage["User Screenshot/Image"]
        UserText["Text Prompt"]
        UserVideo["Video Input"]
        ImportedCode["Imported Code"]
        History["Conversation History"]
    end
    
    subgraph "Prompt Assembly Layer"
        CreatePrompt["create_prompt()"]
        AssemblePrompt["assemble_prompt()"]
        AssembleText["assemble_text_prompt()"]
        AssembleImported["assemble_imported_code_prompt()"]
        AssembleVideo["assemble_claude_prompt_video()"]
    end
    
    subgraph "Stack-Specific Templates"
        SystemPrompts["SYSTEM_PROMPTS<br/>{stack: prompt_template}"]
        TextSystemPrompts["TEXT_SYSTEM_PROMPTS<br/>{stack: prompt_template}"]
        ImportedSystemPrompts["IMPORTED_CODE_SYSTEM_PROMPTS<br/>{stack: prompt_template}"]
        VideoPrompt["VIDEO_PROMPT"]
    end
    
    subgraph "History Processing"
        CreateMessage["create_message_from_history_item()"]
        ImageCache["create_alt_url_mapping()"]
    end
    
    subgraph "Output Format"
        PromptMessages["List[ChatCompletionMessageParam]"]
        ImageCacheOut["Dict[str, str]<br/>image_cache"]
    end
    
    UserImage --> CreatePrompt
    UserText --> CreatePrompt
    UserVideo --> CreatePrompt
    ImportedCode --> CreatePrompt
    History --> CreatePrompt
    
    CreatePrompt --> AssemblePrompt
    CreatePrompt --> AssembleText
    CreatePrompt --> AssembleImported
    CreatePrompt --> AssembleVideo
    
    AssemblePrompt --> SystemPrompts
    AssembleText --> TextSystemPrompts
    AssembleImported --> ImportedSystemPrompts
    AssembleVideo --> VideoPrompt
    
    CreatePrompt --> CreateMessage
    CreatePrompt --> ImageCache
    
    AssemblePrompt --> PromptMessages
    AssembleText --> PromptMessages
    AssembleImported --> PromptMessages
    AssembleVideo --> PromptMessages
    CreateMessage --> PromptMessages
    ImageCache --> ImageCacheOut
```

**Sources:** [backend/prompts/__init__.py:1-181]()

## Prompt Creation Entry Point

The main entry point for prompt creation is the `create_prompt()` function, invoked by the `PromptCreationMiddleware` during the code generation pipeline.

### Function Signature

```python
async def create_prompt(
    stack: Stack,
    input_mode: InputMode,
    generation_type: str,
    prompt: PromptContent,
    history: list[dict[str, Any]],
    is_imported_from_code: bool,
) -> tuple[list[ChatCompletionMessageParam], dict[str, str]]
```

**Parameters:**
- `stack`: Technology stack (e.g., `html_tailwind`, `react_tailwind`, `vue_tailwind`)
- `input_mode`: Input type (`image`, `text`, or `video`)
- `generation_type`: Either `create` (new code) or `update` (modify existing)
- `prompt`: User input containing text and/or images
- `history`: Conversation history for multi-turn interactions
- `is_imported_from_code`: Flag indicating if session started with code import

**Returns:**
- `prompt_messages`: Formatted messages for LLM API
- `image_cache`: Mapping of image URLs for image generation post-processing

**Sources:** [backend/prompts/__init__.py:22-66]()

## Prompt Assembly Strategies

The system uses different assembly strategies based on the input mode and whether the code was imported:

```mermaid
graph TD
    CreatePrompt["create_prompt()"]
    
    CheckImported{"is_imported_from_code?"}
    CheckInputMode{"input_mode?"}
    CheckGenType{"generation_type?"}
    
    CreatePrompt --> CheckImported
    
    CheckImported -->|Yes| AssembleImported["assemble_imported_code_prompt()"]
    CheckImported -->|No| CheckInputMode
    
    CheckInputMode -->|"image"| AssembleImage["assemble_prompt()"]
    CheckInputMode -->|"text"| AssembleText["assemble_text_prompt()"]
    CheckInputMode -->|"video"| AssembleVideo["assemble_claude_prompt_video()"]
    
    AssembleImported --> CheckGenType
    AssembleImage --> CheckGenType
    AssembleText --> CheckGenType
    
    CheckGenType -->|"update"| AddHistory["Append history messages"]
    CheckGenType -->|"create"| SkipHistory["Skip history"]
    
    AddHistory --> BuildCache["create_alt_url_mapping()"]
    SkipHistory --> Return["Return prompt_messages"]
    BuildCache --> Return
```

**Sources:** [backend/prompts/__init__.py:22-66]()

## Stack-Specific System Prompts

System prompts are templates that instruct the LLM on how to generate code for specific technology stacks. These are stored in separate prompt files and imported as dictionaries.

### Available Prompt Categories

| Prompt Dictionary | Purpose | Source File |
|------------------|---------|-------------|
| `SYSTEM_PROMPTS` | Image-to-code generation prompts | `prompts/screenshot_system_prompts.py` |
| `TEXT_SYSTEM_PROMPTS` | Text description-to-code prompts | `prompts/text_prompts.py` |
| `IMPORTED_CODE_SYSTEM_PROMPTS` | Prompts for modifying imported code | `prompts/imported_code_prompts.py` |
| `VIDEO_PROMPT` | Video input processing prompt | `prompts/claude_prompts.py` |

### Supported Stacks

The `Stack` type defines all supported output technology stacks. Each stack has corresponding entries in the prompt dictionaries:

- `html_tailwind`: HTML with Tailwind CSS
- `react_tailwind`: React with Tailwind CSS
- `vue_tailwind`: Vue.js with Tailwind CSS
- `bootstrap`: HTML with Bootstrap
- `ionic_tailwind`: Ionic framework with Tailwind CSS
- `svg`: Scalable Vector Graphics

**Sources:** [backend/prompts/__init__.py:1-11](), [backend/prompts/types.py]()

## Image-to-Code Prompt Assembly

The `assemble_prompt()` function creates prompts for converting screenshots to code.

### Structure

```python
def assemble_prompt(
    image_data_url: str,
    stack: Stack,
) -> list[ChatCompletionMessageParam]
```

The resulting prompt contains:
1. **System Message**: Stack-specific instructions from `SYSTEM_PROMPTS[stack]`
2. **User Message**: Multi-part content with:
   - Image content part (base64 data URL with `detail: "high"`)
   - Text content part (`USER_PROMPT` or `SVG_USER_PROMPT`)

```mermaid
graph LR
    Input["image_data_url + stack"]
    SystemPrompts["SYSTEM_PROMPTS[stack]"]
    UserPrompt["USER_PROMPT or SVG_USER_PROMPT"]
    
    SystemMsg["System Message:<br/>Stack-specific instructions"]
    UserMsg["User Message:<br/>Image + Text prompt"]
    
    Output["List[ChatCompletionMessageParam]"]
    
    Input --> SystemPrompts
    Input --> UserPrompt
    
    SystemPrompts --> SystemMsg
    UserPrompt --> UserMsg
    
    SystemMsg --> Output
    UserMsg --> Output
```

### User Prompts

```python
USER_PROMPT = """
Generate code for a web page that looks exactly like this.
"""

SVG_USER_PROMPT = """
Generate code for a SVG that looks exactly like this.
"""
```

**Sources:** [backend/prompts/__init__.py:135-161](), [backend/prompts/__init__.py:13-19]()

## Text-to-Code Prompt Assembly

The `assemble_text_prompt()` function creates prompts from natural language descriptions.

### Structure

```python
def assemble_text_prompt(
    text_prompt: str,
    stack: Stack,
) -> list[ChatCompletionMessageParam]
```

The resulting prompt contains:
1. **System Message**: Text-specific instructions from `TEXT_SYSTEM_PROMPTS[stack]`
2. **User Message**: Simple text combining `"Generate UI for "` with the user's prompt

### Example Flow

```mermaid
graph LR
    TextInput["text_prompt:<br/>'a login form with<br/>email and password'"]
    Stack["stack:<br/>'html_tailwind'"]
    
    SystemTemplate["TEXT_SYSTEM_PROMPTS['html_tailwind']"]
    UserContent["'Generate UI for a login form<br/>with email and password'"]
    
    SystemMsg["System Message"]
    UserMsg["User Message"]
    
    Output["Prompt Messages"]
    
    TextInput --> UserContent
    Stack --> SystemTemplate
    
    SystemTemplate --> SystemMsg
    UserContent --> UserMsg
    
    SystemMsg --> Output
    UserMsg --> Output
```

**Sources:** [backend/prompts/__init__.py:164-180]()

## Imported Code Prompt Assembly

When users import existing code to modify, `assemble_imported_code_prompt()` creates a specialized prompt.

### Structure

```python
def assemble_imported_code_prompt(
    code: str, 
    stack: Stack
) -> list[ChatCompletionMessageParam]
```

This function:
1. Retrieves stack-specific instructions from `IMPORTED_CODE_SYSTEM_PROMPTS[stack]`
2. Prepends the existing code to the system message
3. Returns a single combined system message

### Message Format

```
system_content = IMPORTED_CODE_SYSTEM_PROMPTS[stack]
user_content = "Here is the code of the app: " + code  # or "SVG" for svg stack

Combined message:
{
    "role": "system",
    "content": system_content + "\n " + user_content
}
```

**Sources:** [backend/prompts/__init__.py:116-132]()

## History Management and Multi-Turn Conversations

The prompt system supports iterative code refinement through conversation history.

### History Integration Logic

```mermaid
graph TD
    CheckImported{"is_imported_from_code?"}
    CheckGenType{"generation_type == 'update'?"}
    
    ProcessHistory["Process history items"]
    AlternateRoles["Alternate roles:<br/>user ↔ assistant"]
    CreateMessages["create_message_from_history_item()"]
    BuildCache["create_alt_url_mapping()<br/>from history[-2]['text']"]
    
    AppendToPrompt["Append to prompt_messages"]
    
    Start["create_prompt() called"] --> CheckImported
    
    CheckImported -->|Yes| ProcessImportedHistory["Process history[1:]<br/>with role alternation"]
    CheckImported -->|No| CheckGenType
    
    CheckGenType -->|Yes| ProcessHistory
    CheckGenType -->|No| Skip["Skip history"]
    
    ProcessImportedHistory --> AlternateRoles
    ProcessHistory --> AlternateRoles
    
    AlternateRoles --> CreateMessages
    CreateMessages --> AppendToPrompt
    
    ProcessHistory --> BuildCache
```

### History Item Processing

The `create_message_from_history_item()` function converts history items into properly formatted messages:

**For User Messages with Images:**
```python
{
    "role": "user",
    "content": [
        {"type": "image_url", "image_url": {"url": image_url, "detail": "high"}},
        # ... more images ...
        {"type": "text", "text": item["text"]}
    ]
}
```

**For Text-Only Messages:**
```python
{
    "role": role,  # "user" or "assistant"
    "content": item["text"]
}
```

### Role Alternation

| Generation Context | History Index | Assigned Role |
|-------------------|---------------|---------------|
| **Regular Update** | Even indices | `assistant` |
| **Regular Update** | Odd indices | `user` |
| **Imported Code Update** | Even indices (starting from history[1:]) | `user` |
| **Imported Code Update** | Odd indices (starting from history[1:]) | `assistant` |

**Sources:** [backend/prompts/__init__.py:34-66](), [backend/prompts/__init__.py:69-113]()

## Image Cache for Post-Processing

During update operations, the system creates an image cache by extracting image URLs from the previous code generation output.

```python
image_cache = create_alt_url_mapping(history[-2]["text"])
```

This cache maps placeholder URLs to actual generated image URLs, enabling the image generation system to reuse existing images rather than regenerating them during updates.

**Sources:** [backend/prompts/__init__.py:60]()

## Video Input Prompt Assembly

Video mode uses a specialized async function that processes video frames:

```python
if input_mode == "video":
    video_data_url = prompt["images"][0]
    prompt_messages = await assemble_claude_prompt_video(video_data_url)
```

This function:
1. Extracts frames from the video data URL
2. Formats them for Claude's vision API
3. Uses the `VIDEO_PROMPT` system prompt

**Note:** Video generation currently only works with Anthropic's Claude models, specifically Claude 3 Opus.

**Sources:** [backend/prompts/__init__.py:62-64](), [backend/routes/generate_code.py:466-509]()

## Integration with Code Generation Pipeline

The `PromptCreationMiddleware` integrates prompt assembly into the generation pipeline.

```mermaid
sequenceDiagram
    participant Pipeline
    participant PCM as PromptCreationMiddleware
    participant PCS as PromptCreationStage
    participant CreatePrompt as create_prompt()
    participant Context as PipelineContext
    
    Pipeline->>PCM: process(context, next_func)
    PCM->>PCS: Create PromptCreationStage(throw_error)
    PCM->>PCS: create_prompt(extracted_params)
    
    PCS->>CreatePrompt: Call with stack, input_mode, etc.
    CreatePrompt-->>PCS: Return (prompt_messages, image_cache)
    
    PCS-->>PCM: Return prompt_messages, image_cache
    PCM->>Context: Set prompt_messages
    PCM->>Context: Set image_cache
    
    PCM->>Pipeline: Call next_func()
```

### Pipeline Stage Implementation

**PromptCreationStage Class:**
```python
class PromptCreationStage:
    def __init__(self, throw_error: Callable[[str], Coroutine[Any, Any, None]]):
        self.throw_error = throw_error

    async def create_prompt(
        self,
        extracted_params: ExtractedParams,
    ) -> tuple[List[ChatCompletionMessageParam], Dict[str, str]]:
        try:
            prompt_messages, image_cache = await create_prompt(
                stack=extracted_params.stack,
                input_mode=extracted_params.input_mode,
                generation_type=extracted_params.generation_type,
                prompt=extracted_params.prompt,
                history=extracted_params.history,
                is_imported_from_code=extracted_params.is_imported_from_code,
            )
            print_prompt_summary(prompt_messages, truncate=False)
            return prompt_messages, image_cache
        except Exception:
            await self.throw_error(
                "Error assembling prompt. Contact support at support@picoapps.xyz"
            )
            raise
```

**PromptCreationMiddleware Class:**
```python
class PromptCreationMiddleware(Middleware):
    async def process(
        self, context: PipelineContext, next_func: Callable[[], Awaitable[None]]
    ) -> None:
        prompt_creator = PromptCreationStage(context.throw_error)
        assert context.extracted_params is not None
        context.prompt_messages, context.image_cache = (
            await prompt_creator.create_prompt(
                context.extracted_params,
            )
        )
        await next_func()
```

**Sources:** [backend/routes/generate_code.py:404-432](), [backend/routes/generate_code.py:837-851]()

## Prompt Debugging and Logging

The pipeline includes debugging output for prompt inspection:

```python
print_prompt_summary(prompt_messages, truncate=False)
```

This utility function (defined in `utils.py`) prints a summary of the assembled prompt, helping developers verify prompt structure during development and debugging.

**Sources:** [backend/routes/generate_code.py:425](), [backend/utils.py]()

## Context Object Storage

The assembled prompts are stored in the `PipelineContext` dataclass for downstream pipeline stages:

```python
@dataclass
class PipelineContext:
    # ... other fields ...
    prompt_messages: List[ChatCompletionMessageParam] = field(default_factory=list)
    image_cache: Dict[str, str] = field(default_factory=dict)
```

These fields are then accessed by the `CodeGenerationMiddleware` to pass prompts to LLM streaming functions.

**Sources:** [backend/routes/generate_code.py:79-93]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/evals/runner.py](backend/evals/runner.py)
- [backend/main.py](backend/main.py)
- [backend/routes/evals.py](backend/routes/evals.py)
- [frontend/src/components/evals/InputFileSelector.tsx](frontend/src/components/evals/InputFileSelector.tsx)
- [frontend/src/components/evals/RunEvalsPage.tsx](frontend/src/components/evals/RunEvalsPage.tsx)
- [frontend/src/constants.ts](frontend/src/constants.ts)
- [frontend/src/generateCode.ts](frontend/src/generateCode.ts)

</details>



This document describes all REST API endpoints provided by the FastAPI backend. These endpoints handle configuration, evaluation management, model/stack queries, and screenshot capture. For real-time code generation via WebSocket, see [Code Generation Pipeline](#5.1). For frontend-backend communication patterns, see [Frontend-Backend Communication](#3.1).

The REST API serves three primary functions:
1. **Evaluation Management**: Running batch evaluations, retrieving results, and comparing outputs
2. **Configuration Queries**: Listing available models, stacks, and input files
3. **Screenshot Capture**: Converting URLs to screenshots for code generation

---

## API Structure Overview

The FastAPI application registers multiple routers, each handling a specific domain of functionality:

```mermaid
graph TB
    FastAPI["FastAPI Application<br/>backend/main.py"]
    
    subgraph "REST API Routers"
        GenerateCode["generate_code.router<br/>/generate-code (WebSocket)"]
        Screenshot["screenshot.router<br/>/screenshot"]
        Home["home.router<br/>/"]
        Evals["evals.router<br/>/evals, /models, /run_evals, etc."]
    end
    
    subgraph "Evaluation Endpoints"
        E1["/eval_input_files<br/>GET - List input images"]
        E2["/evals<br/>GET - Get folder results"]
        E3["/pairwise-evals<br/>GET - Compare 2 folders"]
        E4["/best-of-n-evals<br/>GET - Compare N folders"]
        E5["/run_evals<br/>POST - Execute batch generation"]
        E6["/models<br/>GET - Available models/stacks"]
        E7["/output_folders<br/>GET - List result folders"]
    end
    
    FastAPI --> GenerateCode
    FastAPI --> Screenshot
    FastAPI --> Home
    FastAPI --> Evals
    
    Evals --> E1
    Evals --> E2
    Evals --> E3
    Evals --> E4
    Evals --> E5
    Evals --> E6
    Evals --> E7
```

**Sources**: [backend/main.py:7-26]()

The application uses CORS middleware allowing all origins, credentials, methods, and headers [backend/main.py:14-20](). OpenAPI documentation endpoints are disabled [backend/main.py:11]().

---

## Evaluation Input Endpoints

### GET /eval_input_files

Retrieves the list of all PNG images available in the evaluation inputs directory for batch testing.

**Request**: No parameters required

**Response Model**: `List[InputFile]`
```typescript
interface InputFile {
  name: string;    // Filename (e.g., "login_page.png")
  path: string;    // Absolute file path
}
```

**Response**: Array of `InputFile` objects sorted alphabetically by name

**Implementation**: Scans `backend/evals_data/inputs` directory for `.png` files [backend/routes/evals.py:29-43]().

**Usage Example** (Frontend):
```typescript
const response = await fetch(`${HTTP_BACKEND_URL}/eval_input_files`);
const files: InputFile[] = await response.json();
```

**Sources**: [backend/routes/evals.py:29-43](), [frontend/src/components/evals/InputFileSelector.tsx:25-44]()

---

### GET /models

Returns available LLM models and output stack configurations for evaluation and code generation.

**Request**: No parameters required

**Response Model**: `Dict[str, List[str]]`
```json
{
  "models": ["gpt-4o", "claude-3-5-sonnet-20241022", ...],
  "stacks": ["html_tailwind", "react_tailwind", "vue_tailwind", ...]
}
```

**Response Fields**:
- `models`: Array of model identifiers (excludes deprecated models)
- `stacks`: Array of available output stack types

**Implementation**: Filters current models from `Llm` enum, excluding deprecated variants like `GPT_4_TURBO_2024_04_09`, `CLAUDE_3_SONNET`, etc. [backend/routes/evals.py:196-211]()

**Filtered Models**: 
- `GPT_4_TURBO_2024_04_09`
- `GPT_4_VISION`
- `CLAUDE_3_SONNET`
- `CLAUDE_3_OPUS`
- `CLAUDE_3_HAIKU`

**Usage Example** (Frontend):
```typescript
const response = await fetch(`${HTTP_BACKEND_URL}/models`);
const data: ModelResponse = await response.json();
setModels(data.models);
setStacks(data.stacks);
```

**Sources**: [backend/routes/evals.py:196-211](), [frontend/src/components/evals/RunEvalsPage.tsx:22-30]()

---

## Evaluation Execution Endpoint

### POST /run_evals

Executes batch code generation for selected models, stack, and input images. Runs evaluations asynchronously and stores results in timestamped output folders.

```mermaid
sequenceDiagram
    participant Frontend as "RunEvalsPage"
    participant API as "/run_evals Endpoint"
    participant Runner as "run_image_evals()"
    participant Core as "generate_code_for_image()"
    participant FS as "Filesystem"
    
    Frontend->>API: POST /run_evals<br/>{models, stack, files}
    API->>API: Validate RunEvalsRequest
    
    loop For each model
        API->>Runner: run_image_evals(model, stack, files)
        Runner->>Runner: Create output folder<br/>DATE_MODEL_STACK/
        
        loop For each input file
            Runner->>Core: generate_code_for_image()
            Core-->>Runner: Generated HTML code
            Runner->>FS: Write FILENAME_N.html
        end
        
        Runner->>FS: Write generation_times.txt
        Runner->>FS: Write failed_tasks.txt
        Runner-->>API: List[output_filenames]
    end
    
    API-->>Frontend: All output files
    Frontend->>Frontend: Update document.title
```

**Request Model**: `RunEvalsRequest`
```python
class RunEvalsRequest(BaseModel):
    models: List[str]       # Model identifiers to test
    stack: Stack            # Output stack type
    files: List[str] = []   # Optional: specific input file paths
```

**Response Model**: `List[str]` - Array of generated output filenames

**Implementation Details**:
1. Iterates through each model [backend/routes/evals.py:187-193]()
2. Calls `run_image_evals()` with model, stack, and optional file list [backend/evals/runner.py:41-188]()
3. Creates timestamped output folder: `DATE_MODEL_STACK/` [backend/evals/runner.py:73-77]()
4. Generates code asynchronously using `asyncio.as_completed()` [backend/evals/runner.py:114-156]()
5. Writes output files: `FILENAME_N.html`, `generation_times.txt`, `failed_tasks.txt`

**Output Folder Structure**:
```
backend/evals_data/outputs/
  └── Dec_15_2024_gpt-4o_html_tailwind/
      ├── login_page_0.html
      ├── dashboard_0.html
      ├── generation_times.txt
      └── failed_tasks.txt
```

**Frontend Usage**:
```typescript
const response = await fetch(`${HTTP_BACKEND_URL}/run_evals`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    models: selectedModels,
    stack: selectedStack,
    files: selectedFiles,
  }),
});
```

**Sources**: [backend/routes/evals.py:182-193](), [backend/evals/runner.py:41-188](), [frontend/src/components/evals/RunEvalsPage.tsx:38-72]()

---

## Evaluation Retrieval Endpoints

### GET /evals

Retrieves evaluation results from a single output folder, pairing input images with their generated outputs.

**Query Parameters**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `folder` | string | Yes | Absolute path to output folder |

**Response Model**: `List[Eval]`
```python
class Eval(BaseModel):
    input: str           # Base64-encoded input image (data URL)
    outputs: list[str]   # Array of generated HTML content
```

**Implementation Flow**:
1. Validate folder path exists [backend/routes/evals.py:48-53]()
2. Scan folder for `.html` files [backend/routes/evals.py:57-62]()
3. Extract base names (remove `_N` suffixes) [backend/routes/evals.py:64-72]()
4. Match with corresponding input images in `evals_data/inputs/` [backend/routes/evals.py:74-90]()
5. Convert images to data URLs using `image_to_data_url()` [backend/routes/evals.py:87]()
6. Read HTML content from output files [backend/routes/evals.py:88-90]()

**Error Handling**:
- Returns 400 if `folder` parameter missing [backend/routes/evals.py:48-49]()
- Returns 404 if folder doesn't exist [backend/routes/evals.py:52-53]()
- Returns 500 for processing errors [backend/routes/evals.py:94-95]()

**Sources**: [backend/routes/evals.py:46-95]()

---

### GET /pairwise-evals

Compares outputs from two different model/stack combinations side-by-side for manual evaluation.

**Query Parameters**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `folder1` | string | Yes | Absolute path to first output folder |
| `folder2` | string | Yes | Absolute path to second output folder |

**Response Model**: `PairwiseEvalResponse`
```python
class PairwiseEvalResponse(BaseModel):
    evals: list[Eval]       # Paired evaluations
    folder1_name: str       # Display name for folder 1
    folder2_name: str       # Display name for folder 2
```

**Implementation Logic**:
```mermaid
graph TB
    Start["GET /pairwise-evals<br/>folder1, folder2"]
    
    Validate["Validate folders exist"]
    
    Scan["Scan both folders<br/>for HTML files"]
    
    Extract["Extract base names<br/>files1, files2"]
    
    FindCommon["Find common_names<br/>in both folders"]
    
    Loop["For each common_name"]
    
    LoadInput["Load input image<br/>from evals_data/inputs"]
    
    LoadOutput1["Load HTML from folder1"]
    LoadOutput2["Load HTML from folder2"]
    
    CreateEval["Create Eval object<br/>{input, [output1, output2]}"]
    
    Response["Return PairwiseEvalResponse"]
    
    Start --> Validate
    Validate --> Scan
    Scan --> Extract
    Extract --> FindCommon
    FindCommon --> Loop
    Loop --> LoadInput
    LoadInput --> LoadOutput1
    LoadOutput1 --> LoadOutput2
    LoadOutput2 --> CreateEval
    CreateEval --> Loop
    Loop --> Response
```

**Matching Algorithm**:
1. Extract base names from filenames by removing `_N` suffixes [backend/routes/evals.py:131-134]()
2. Find common base names present in both folders [backend/routes/evals.py:129-134]()
3. For each match, load input image and both outputs [backend/routes/evals.py:137-165]()
4. Use 1x1 transparent PNG if input image not found [backend/routes/evals.py:144]()

**Sources**: [backend/routes/evals.py:104-173]()

---

### GET /best-of-n-evals

Compares outputs from N different model/stack combinations for multi-option evaluation.

**Query Parameters**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `folder1` | string | Yes | Absolute path to first folder |
| `folder2` | string | Yes | Absolute path to second folder |
| `folderN` | string | Optional | Additional folders (folder3, folder4, ...) |

**Response Model**: `BestOfNEvalsResponse`
```python
class BestOfNEvalsResponse(BaseModel):
    evals: list[Eval]           # Evaluations with N outputs each
    folder_names: list[str]     # Display names for all folders
```

**Implementation Details**:
1. Parse dynamic query parameters (`folder1`, `folder2`, `folder3`, ...) [backend/routes/evals.py:221-229]()
2. Validate all folders exist [backend/routes/evals.py:235-237]()
3. Extract base names from first folder [backend/routes/evals.py:254-257]()
4. Find base names present in ALL folders [backend/routes/evals.py:259-266]()
5. Load input image and outputs from each folder [backend/routes/evals.py:269-293]()
6. Include fallback HTML if any output missing [backend/routes/evals.py:290]()

**Key Difference from Pairwise**: Dynamic number of folders, requires matching across all N folders [backend/routes/evals.py:260-265]()

**Sources**: [backend/routes/evals.py:219-295]()

---

### GET /output_folders

Lists all available output folders in the evaluation results directory, sorted by modification time.

**Request**: No parameters required

**Response Model**: `List[OutputFolder]`
```python
class OutputFolder(BaseModel):
    name: str            # Folder name (e.g., "Dec_15_2024_gpt-4o_html_tailwind")
    path: str            # Absolute folder path
    modified_time: float # Unix timestamp of last modification
```

**Response**: Array sorted by `modified_time` descending (most recent first)

**Implementation**:
1. Scans `backend/evals_data/results/` directory [backend/routes/evals.py:307]()
2. Filters directories (excludes hidden folders starting with `.`) [backend/routes/evals.py:312]()
3. Gets modification timestamp using `os.path.getmtime()` [backend/routes/evals.py:314]()
4. Sorts by modification time descending [backend/routes/evals.py:322]()

**Sources**: [backend/routes/evals.py:304-326]()

---

## Request/Response Models

### Data Model Relationships

```mermaid
graph TB
    subgraph "Request Models"
        RunEvalsRequest["RunEvalsRequest<br/>models: List[str]<br/>stack: Stack<br/>files: List[str]"]
    end
    
    subgraph "Response Models"
        InputFile["InputFile<br/>name: str<br/>path: str"]
        
        Eval["Eval<br/>input: str (data URL)<br/>outputs: list[str]"]
        
        PairwiseEvalResponse["PairwiseEvalResponse<br/>evals: list[Eval]<br/>folder1_name: str<br/>folder2_name: str"]
        
        BestOfNEvalsResponse["BestOfNEvalsResponse<br/>evals: list[Eval]<br/>folder_names: list[str]"]
        
        OutputFolder["OutputFolder<br/>name: str<br/>path: str<br/>modified_time: float"]
        
        ModelResponse["Dict[str, List[str]]<br/>models: List[str]<br/>stacks: List[str]"]
    end
    
    PairwiseEvalResponse --> Eval
    BestOfNEvalsResponse --> Eval
```

**Sources**: [backend/routes/evals.py:19-26, 98-102, 176-179, 214-217, 298-301]()

---

## Endpoint Summary Table

| Endpoint | Method | Purpose | Key Response |
|----------|--------|---------|--------------|
| `/eval_input_files` | GET | List available input images | `List[InputFile]` |
| `/models` | GET | Get models and stacks | `{models: [], stacks: []}` |
| `/run_evals` | POST | Execute batch evaluations | `List[str]` (filenames) |
| `/evals` | GET | Get single folder results | `List[Eval]` |
| `/pairwise-evals` | GET | Compare 2 folders | `PairwiseEvalResponse` |
| `/best-of-n-evals` | GET | Compare N folders | `BestOfNEvalsResponse` |
| `/output_folders` | GET | List result folders | `List[OutputFolder]` |
| `/generate-code` | WebSocket | Stream code generation | See [Code Generation Pipeline](#5.1) |
| `/screenshot` | POST | Capture URL screenshot | Handled by `screenshot.router` |

**Sources**: [backend/main.py:23-26](), [backend/routes/evals.py:13-326]()

---

## WebSocket vs REST Usage

The system uses a hybrid communication pattern:

**WebSocket** (`/generate-code`):
- Real-time code generation with streaming updates
- Bidirectional communication
- Chunk-by-chunk delivery
- Variant count and status broadcasts
- See [Code Generation Pipeline](#5.1) for details

**REST API** (documented here):
- Configuration queries (models, stacks, input files)
- Batch evaluation execution and retrieval
- Folder management and comparison
- Stateless request/response pattern

**Sources**: [frontend/src/generateCode.ts:1-94](), [backend/main.py:7-26]()

---

## Error Handling

All endpoints follow FastAPI's automatic validation and error responses:

**HTTP Status Codes**:
- `200 OK`: Successful request
- `400 Bad Request`: Missing required query parameters [backend/routes/evals.py:48-49]()
- `404 Not Found`: Folder or resource doesn't exist [backend/routes/evals.py:52-53]()
- `500 Internal Server Error`: Processing errors [backend/routes/evals.py:94-95, 324-326]()

**Error Response Format**:
```json
{
  "detail": "Error message string"
}
```

**Common Errors**:
- Missing `folder` parameter: `"Folder path is required"` [backend/routes/evals.py:49]()
- Folder not found: `"Folder not found: {path}"` [backend/routes/evals.py:53]()
- Processing failure: `"Error processing evals: {error}"` [backend/routes/evals.py:95]()
- File read error: `"Error reading input files: {error}"` [backend/routes/evals.py:42]()

**Sources**: [backend/routes/evals.py:40-95, 324-326]()

---

## CORS Configuration

The application uses permissive CORS settings for development:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

This allows the React frontend (running on port 5173) to communicate with the FastAPI backend (running on port 7001) without cross-origin restrictions.

**Sources**: [backend/main.py:14-20]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/evals/runner.py](backend/evals/runner.py)
- [backend/routes/evals.py](backend/routes/evals.py)
- [frontend/src/components/evals/AllEvalsPage.tsx](frontend/src/components/evals/AllEvalsPage.tsx)
- [frontend/src/components/evals/BestOfNEvalsPage.tsx](frontend/src/components/evals/BestOfNEvalsPage.tsx)
- [frontend/src/components/evals/EvalNavigation.tsx](frontend/src/components/evals/EvalNavigation.tsx)
- [frontend/src/components/evals/InputFileSelector.tsx](frontend/src/components/evals/InputFileSelector.tsx)
- [frontend/src/components/evals/PairwiseEvalsPage.tsx](frontend/src/components/evals/PairwiseEvalsPage.tsx)
- [frontend/src/components/evals/RunEvalsPage.tsx](frontend/src/components/evals/RunEvalsPage.tsx)
- [frontend/src/main.tsx](frontend/src/main.tsx)

</details>



The Evaluation System provides a framework for assessing and comparing the performance of different AI models in generating code from screenshots. It allows users to run evaluations on a set of test images using various AI models and technology stacks, and then compare the results to determine which model produces the best code for specific UI implementations.

For information about how the LLM services are integrated in the backend, see [LLM Integration](#4.1).

## System Architecture

The Evaluation System consists of several core components that work together to run evaluations, generate code, and facilitate comparison of results across different models. The system is organized into three main subsystems:

1. **Execution System**: Run batch evaluations across multiple models and inputs
2. **Storage System**: Organize evaluation inputs and outputs in the filesystem
3. **Comparison System**: View and compare results through specialized UI pages

### Evaluation System Overview Diagram

```mermaid
graph TB
    subgraph "Frontend Pages"
        AllEvalsPage["AllEvalsPage<br/>Dashboard Hub"]
        RunEvalsPage["RunEvalsPage<br/>Execute Evaluations"]
        PairwiseEvalsPage["PairwiseEvalsPage<br/>Compare 2 Models"]
        BestOfNEvalsPage["BestOfNEvalsPage<br/>Compare N Models"]
        InputFileSelector["InputFileSelector<br/>File Selection"]
    end
    
    subgraph "Backend Routes"
        RunEvalsAPI["/run_evals<br/>POST endpoint"]
        ModelsAPI["/models<br/>GET models/stacks"]
        InputFilesAPI["/eval_input_files<br/>GET input files"]
        PairwiseAPI["/pairwise-evals<br/>GET comparison data"]
        BestOfNAPI["/best-of-n-evals<br/>GET comparison data"]
        OutputFoldersAPI["/output_folders<br/>GET result folders"]
    end
    
    subgraph "Core Logic"
        RunImageEvals["run_image_evals()<br/>Async task executor"]
        GenerateCodeForImage["generate_code_for_image()<br/>LLM call wrapper"]
        ImageToDataUrl["image_to_data_url()<br/>Convert images"]
    end
    
    subgraph "Storage"
        InputsDir["evals_data/inputs/<br/>Test images"]
        OutputsDir["evals_data/outputs/<br/>Generated HTML"]
        ResultsDir["evals_data/results/<br/>Organized by date/model"]
    end
    
    AllEvalsPage -->|"Navigate to"| RunEvalsPage
    AllEvalsPage -->|"Navigate to"| PairwiseEvalsPage
    AllEvalsPage -->|"Navigate to"| BestOfNEvalsPage
    
    RunEvalsPage --> ModelsAPI
    RunEvalsPage --> InputFilesAPI
    RunEvalsPage --> RunEvalsAPI
    RunEvalsPage --> InputFileSelector
    
    PairwiseEvalsPage --> OutputFoldersAPI
    PairwiseEvalsPage --> PairwiseAPI
    
    BestOfNEvalsPage --> OutputFoldersAPI
    BestOfNEvalsPage --> BestOfNAPI
    
    RunEvalsAPI --> RunImageEvals
    RunImageEvals --> GenerateCodeForImage
    RunImageEvals --> ImageToDataUrl
    
    InputFilesAPI --> InputsDir
    RunImageEvals --> InputsDir
    RunImageEvals --> OutputsDir
    
    PairwiseAPI --> InputsDir
    PairwiseAPI --> ResultsDir
    BestOfNAPI --> InputsDir
    BestOfNAPI --> ResultsDir
    OutputFoldersAPI --> ResultsDir
```

Sources: [frontend/src/components/evals/AllEvalsPage.tsx](), [frontend/src/components/evals/RunEvalsPage.tsx](), [frontend/src/components/evals/BestOfNEvalsPage.tsx](), [frontend/src/components/evals/PairwiseEvalsPage.tsx](), [backend/routes/evals.py](), [backend/evals/runner.py]()

## Frontend Components

The frontend provides a comprehensive UI for the Evaluation System through multiple specialized pages, each serving a distinct purpose in the evaluation workflow.

### AllEvalsPage - Dashboard Hub

The `AllEvalsPage` serves as the central navigation hub for all evaluation functionality. It provides links to:

- **Run Evals**: Generate evaluations for multiple models
- **Pairwise Comparison**: Compare outputs from two different models
- **Best of N**: Compare multiple model outputs side by side
- **Single Model Eval**: Score outputs from a single model

Sources: [frontend/src/components/evals/AllEvalsPage.tsx:1-66]()

### RunEvalsPage - Execution Interface

The `RunEvalsPage` component provides the interface for executing batch evaluations. Key features include:

| Feature | Implementation |
|---------|---------------|
| Model Selection | Multi-select list with checkboxes, supports select all/clear |
| Stack Selection | Dropdown menu populated from backend |
| Input File Selection | `InputFileSelector` component with collapsible file list |
| Configuration Summary | Header displaying selected models, stack, and file count |
| Path Display | Expandable section showing input/output directory paths |
| Execution Status | Real-time status via document title updates |

**State Management:**

```mermaid
stateDiagram-v2
    [*] --> Loading: Page Load
    Loading --> Ready: Models/Stacks Fetched
    Ready --> Running: User Clicks "Run Evals"
    Running --> Complete: All Tasks Finished
    Running --> Error: Task Failure
    Complete --> Ready: User Can Run Again
    Error --> Ready: User Can Retry
```

The component fetches available models and stacks via `GET /models`, displays them in a user-friendly interface, and sends evaluation requests via `POST /run_evals` with the payload: `{models: string[], stack: Stack, files: string[]}`.

Sources: [frontend/src/components/evals/RunEvalsPage.tsx:1-260]()

### InputFileSelector - File Selection Component

The `InputFileSelector` is a reusable component that provides file selection functionality:

- Fetches available input files via `GET /eval_input_files`
- Displays files in a collapsible list with checkboxes
- Defaults to selecting all files on load
- Provides "Select All" and "Clear All" shortcuts
- Calls parent callback with selected file paths on change

Sources: [frontend/src/components/evals/InputFileSelector.tsx:1-150]()

### BestOfNEvalsPage - Multi-Model Comparison

The `BestOfNEvalsPage` provides sophisticated comparison functionality for N models simultaneously. Key features:

**Configuration Phase:**

- Dynamic folder input fields (add/remove models dynamically)
- Dropdown selectors populated from `GET /output_folders`
- Folder list sorted by modification time (most recent first)
- Validation to ensure all folders are selected before loading

**Comparison Phase:**

```mermaid
graph LR
    subgraph "Display Layout"
        RefImage["Reference Image<br/>Fixed Left Panel<br/>380px width"]
        TabbedOutput["Tabbed Model Display<br/>Current model only<br/>Synchronized scrolling"]
    end
    
    subgraph "Navigation Controls"
        CompNav["Comparison Navigation<br/>↑↓ Previous/Next"]
        ModelNav["Model Navigation<br/>←→ Switch tabs"]
        VoteButtons["Vote Buttons<br/>1-9 keyboard shortcuts"]
        Filter["Winner Filter<br/>All/Model wins/Ties"]
    end
    
    subgraph "Statistics"
        Progress["Progress Bar<br/>Completion %"]
        Results["Results Table<br/>Wins & percentages"]
        CSV["CSV Export<br/>Copy to clipboard"]
    end
    
    RefImage --> CompNav
    TabbedOutput --> ModelNav
    TabbedOutput --> VoteButtons
    VoteButtons --> Results
    Results --> CSV
```

**Voting System:**

The page implements a comprehensive voting mechanism with keyboard shortcuts:

| Key | Action |
|-----|--------|
| `1`-`9` | Vote for model N |
| `Shift+1`-`Shift+9` | Switch to model N tab |
| `T` | Vote for tie |
| `↑` | Previous comparison |
| `↓` | Next comparison |
| `←` | Previous model tab |
| `→` | Next model tab |
| `Tab` | Cycle through model tabs |

**Statistics Calculation:**

The page tracks outcomes for each comparison and calculates:
- Win count and percentage for each model
- Tie count and percentage
- Progress bar showing completion percentage
- Real-time updates as votes are cast

**Synchronized Scrolling:**

The implementation synchronizes scroll positions across all model iframes using `iframeRefs` and scroll event listeners. When one iframe scrolls, all others follow, enabling easy comparison of corresponding sections.

Sources: [frontend/src/components/evals/BestOfNEvalsPage.tsx:1-933]()

### PairwiseEvalsPage - Two-Model Comparison

The `PairwiseEvalsPage` provides side-by-side comparison of two models:

- Split-screen layout with left/right panels
- Reference image displayed above comparisons
- Vote buttons for "Left Wins", "Right Wins", "Tie"
- Full-screen modal view for detailed inspection
- Real-time statistics showing win percentages

The page loads comparison data via `GET /pairwise-evals?folder1=X&folder2=Y` and displays each comparison with voting controls.

Sources: [frontend/src/components/evals/PairwiseEvalsPage.tsx:1-227]()

### EvalNavigation - Shared Navigation

The `EvalNavigation` component provides consistent navigation across all evaluation pages:

- Links to: Evals Home, Run, Pairwise, Best of N, Single
- "Back to app" link to return to main application
- Shared header styling for consistent UX

Sources: [frontend/src/components/evals/EvalNavigation.tsx:1-55]()

## Backend Components

### API Endpoints

The Evaluation System provides several API endpoints for running evaluations and comparing results:

| Endpoint | Method | Purpose | Request/Response |
|----------|--------|---------|-----------------|
| `/run_evals` | POST | Execute evaluations on selected models | **Request:** `RunEvalsRequest {models: List[str], stack: Stack, files: List[str]}` <br> **Response:** `List[str]` (output filenames) |
| `/models` | GET | Get available models and stacks | **Response:** `{"models": List[str], "stacks": List[str]}` |
| `/eval_input_files` | GET | List all input files for evaluation | **Response:** `List[InputFile {name: str, path: str}]` |
| `/evals` | GET | View results from a single model | **Query:** `folder: str` <br> **Response:** `List[Eval {input: str, outputs: List[str]}]` |
| `/pairwise-evals` | GET | Compare two models side-by-side | **Query:** `folder1: str, folder2: str` <br> **Response:** `PairwiseEvalResponse {evals: List[Eval], folder1_name: str, folder2_name: str}` |
| `/best-of-n-evals` | GET | Compare N models simultaneously | **Query:** `folder1: str, folder2: str, folder3: str, ...` <br> **Response:** `BestOfNEvalsResponse {evals: List[Eval], folder_names: List[str]}` |
| `/output_folders` | GET | List all result folders sorted by date | **Response:** `List[OutputFolder {name: str, path: str, modified_time: float}]` |

**Data Models:**

```mermaid
classDiagram
    class Eval {
        +string input
        +List~string~ outputs
    }
    
    class InputFile {
        +string name
        +string path
    }
    
    class OutputFolder {
        +string name
        +string path
        +float modified_time
    }
    
    class RunEvalsRequest {
        +List~string~ models
        +Stack stack
        +List~string~ files
    }
    
    class PairwiseEvalResponse {
        +List~Eval~ evals
        +string folder1_name
        +string folder2_name
    }
    
    class BestOfNEvalsResponse {
        +List~Eval~ evals
        +List~string~ folder_names
    }
```

Sources: [backend/routes/evals.py:19-326]()

### Evaluation Runner

The core of the evaluation system is the `run_image_evals()` function in [backend/evals/runner.py](), which orchestrates parallel code generation across multiple images and models.

**Execution Flow:**

```mermaid
sequenceDiagram
    participant Client as "RunEvalsPage"
    participant API as "POST /run_evals"
    participant Runner as "run_image_evals()"
    participant TaskPool as "asyncio.as_completed()"
    participant GenCode as "generate_code_and_time()"
    participant Core as "generate_code_for_image()"
    participant LLM as "LLM Provider"
    participant FS as "File System"
    
    Client->>API: {models: [...], stack, files: [...]}
    
    loop For each model
        API->>Runner: run_image_evals(model, stack, files)
        
        Runner->>FS: Create output subfolder<br/>{date}_{model}_{stack}
        
        loop For each input file
            Runner->>Runner: Convert to data URL
            loop N times (variants)
                Runner->>TaskPool: Add generate_code_and_time() task
            end
        end
        
        Runner->>TaskPool: asyncio.as_completed(tasks)
        
        loop As tasks complete
            TaskPool->>GenCode: await task
            GenCode->>Core: generate_code_for_image()
            Core->>LLM: Stream code generation
            LLM-->>Core: Generated code
            Core-->>GenCode: code, duration
            GenCode->>FS: Write {filename}_{variant}.html
            GenCode->>Runner: Success/Error status
        end
        
        Runner->>FS: Write generation_times.txt
        Runner->>FS: Write failed_tasks.txt (if any)
        Runner-->>API: List of output files
    end
    
    API-->>Client: All output files
```

**Key Implementation Details:**

1. **Parallel Execution:** The function creates a list of coroutines using `generate_code_and_time()` for each image/variant combination, then processes them concurrently via `asyncio.as_completed()`.

2. **Task Structure:** Each task is represented by `generate_code_and_time()` which wraps `generate_code_for_image()` with timing instrumentation and error handling. It returns: `(filename, attempt_idx, content, duration, error)`.

3. **Output Organization:** Results are written to `{date}_{model}_{stack}/` with filenames like `{input_base}_{variant}.html`.

4. **Error Handling:** Failed tasks are logged to `failed_tasks.txt` with details about which input/attempt failed and why.

5. **Timing Data:** Successful generations are logged to `generation_times.txt` with per-file timing information.

Sources: [backend/evals/runner.py:13-188]()

### Code Generation

The code generation for evaluations uses `generate_code_for_image()` in [backend/evals/core.py](), which is a simplified version of the main application's generation pipeline:

```mermaid
graph LR
    subgraph "generate_code_for_image()"
        Input["image_url<br/>stack<br/>model"]
        CreatePrompt["create_prompt()<br/>Assemble system prompt"]
        AssembleParams["Assemble params dict:<br/>- prompt<br/>- image_url<br/>- stack"]
        StreamResponse["stream_*_response()<br/>OpenAI/Claude/Gemini"]
        CollectChunks["Collect streamed chunks<br/>into full_code"]
        Output["Return full_code"]
    end
    
    Input --> CreatePrompt
    CreatePrompt --> AssembleParams
    AssembleParams --> StreamResponse
    StreamResponse --> CollectChunks
    CollectChunks --> Output
```

Unlike the WebSocket-based streaming in the main application, this implementation collects all streamed chunks into a single string before returning. This batch processing approach is simpler and more suitable for evaluation scenarios where real-time updates are not required.

Sources: [backend/evals/core.py:13-66]()

### Code Generation

The code generation process for evaluations uses the same underlying mechanisms as the main application, but in a batch processing mode:

1. Each image is converted to a data URL
2. A prompt is created based on the image and selected stack
3. The appropriate AI model (OpenAI, Claude, or Gemini) is called to generate code
4. The generated code is saved to an output file

The code generator is a lightweight version of the main application's code generation system, with the streaming functionality removed for batch processing.

Sources: [backend/evals/core.py:13-66]()

## Evaluation File Structure

The Evaluation System uses a specific directory structure for organizing inputs and outputs. The base directory is configured via `EVALS_DIR` in [backend/evals/config.py]().

```
backend/evals_data/
├── inputs/                                    # Test screenshots (PNG only)
│   ├── screenshot1.png
│   ├── screenshot2.png
│   └── ...
│
├── outputs/                                   # Raw generation output (temporary)
│   ├── {date}_{model}_{stack}/               # Date_Model_Stack format
│   │   ├── {filename}_0.html                 # Format: inputname_variant.html
│   │   ├── {filename}_1.html
│   │   ├── generation_times.txt              # Timing data per file
│   │   ├── failed_tasks.txt                  # Error log (if any failures)
│   │   └── ...
│   └── ...
│
└── results/                                   # Organized results for comparison
    ├── {date}_{model}_{stack}/               # Same naming convention
    │   ├── {filename}_0.html
    │   ├── {filename}_1.html
    │   └── ...
    └── ...
```

**Directory Usage:**

| Directory | Purpose | Used By |
|-----------|---------|---------|
| `inputs/` | Stores test screenshots for evaluation | `run_image_evals()`, `/eval_input_files` endpoint |
| `outputs/` | Temporary storage for generated HTML during execution | `run_image_evals()` writes here |
| `results/` | Organized results for comparison tools | `/pairwise-evals`, `/best-of-n-evals`, `/output_folders` endpoints |

**File Naming Convention:**

Output files follow the pattern: `{input_base_name}_{variant_index}.html`

For example, if the input is `dashboard.png` and 2 variants are generated:
- `dashboard_0.html` (first variant)
- `dashboard_1.html` (second variant)

Output folders follow the pattern: `{date}_{model}_{stack}`

For example: `Dec_15_2024_gpt_4o_html_tailwind`

Sources: [backend/evals/runner.py:47-77](), [backend/evals/config.py](), [backend/routes/evals.py:32-43,307-326]()

## Comparison Tools

The Evaluation System provides two specialized comparison interfaces for evaluating model performance: Pairwise and Best-of-N. Both systems use the same underlying data structure (`Eval` objects) but provide different UI/UX optimized for their use cases.

### Pairwise Evaluation

The pairwise evaluation system (`/pairwise-evals` endpoint and `PairwiseEvalsPage`) enables side-by-side comparison of two models.

**Backend Processing:**

```mermaid
graph TD
    API["GET /pairwise-evals?folder1=X&folder2=Y"]
    
    API --> ReadFiles1["Read HTML files from folder1"]
    API --> ReadFiles2["Read HTML files from folder2"]
    
    ReadFiles1 --> ExtractBase1["Extract base names<br/>(remove _N.html suffix)"]
    ReadFiles2 --> ExtractBase2["Extract base names<br/>(remove _N.html suffix)"]
    
    ExtractBase1 --> FindCommon["Find common base names<br/>present in both folders"]
    ExtractBase2 --> FindCommon
    
    FindCommon --> Loop["For each common name"]
    
    Loop --> LoadInput["Load input image<br/>from evals_data/inputs"]
    Loop --> LoadOutput1["Load HTML from folder1"]
    Loop --> LoadOutput2["Load HTML from folder2"]
    
    LoadInput --> CreateEval["Create Eval object:<br/>{input: data_url,<br/>outputs: [html1, html2]}"]
    LoadOutput1 --> CreateEval
    LoadOutput2 --> CreateEval
    
    CreateEval --> Response["Return PairwiseEvalResponse:<br/>{evals, folder1_name, folder2_name}"]
```

**Frontend Display:**

The `PairwiseEvalsPage` displays comparisons with:
- Reference image centered above
- Two iframes side-by-side showing generated HTML
- Vote buttons: "Left Wins", "Tie", "Right Wins"
- Full-screen modal for detailed inspection
- Real-time statistics: win counts and percentages

Sources: [backend/routes/evals.py:104-173](), [frontend/src/components/evals/PairwiseEvalsPage.tsx:1-227]()

### Best-of-N Evaluation

The Best-of-N evaluation system extends comparison to N models simultaneously, providing a more comprehensive evaluation interface.

**Backend Processing:**

```mermaid
graph TD
    API["GET /best-of-n-evals?folder1=X&folder2=Y&folder3=Z..."]
    
    API --> ParseFolders["Parse query params:<br/>Extract all folderN paths"]
    ParseFolders --> ValidateFolders["Validate all folders exist"]
    
    ValidateFolders --> ReadAllFiles["Read HTML files<br/>from all folders"]
    
    ReadAllFiles --> ExtractFirstSet["Get base names<br/>from first folder"]
    
    ExtractFirstSet --> CheckIntersection["Check if each base name<br/>exists in ALL folders"]
    
    CheckIntersection --> CommonNames["Set of common<br/>base names"]
    
    CommonNames --> Loop["For each common name"]
    
    Loop --> LoadInput["Load input image<br/>from evals_data/inputs"]
    Loop --> LoadOutputs["Load HTML content<br/>from each folder"]
    
    LoadInput --> CreateEval["Create Eval object:<br/>{input: data_url,<br/>outputs: [html1, html2, ...htmlN]}"]
    LoadOutputs --> CreateEval
    
    CreateEval --> Response["Return BestOfNEvalsResponse:<br/>{evals, folder_names}"]
```

**Frontend Features:**

The `BestOfNEvalsPage` provides an advanced comparison interface with:

1. **Dynamic Configuration:** Add/remove model folders dynamically
2. **Tabbed Interface:** Display one model at a time with tab navigation
3. **Inline Voting:** Vote buttons integrated into each model tab
4. **Keyboard Navigation:** Comprehensive keyboard shortcuts (see Frontend Components section)
5. **Synchronized Scrolling:** All model outputs scroll together
6. **Winner Filtering:** Filter comparisons by winner (Model X wins, ties, or all)
7. **Real-time Statistics:** Progress bar, win counts, percentages
8. **CSV Export:** Copy results as tab-separated values

**Statistics Calculation:**

The page tracks an `outcomes` array where each index corresponds to a comparison and contains:
- Model index (0 to N-1) indicating winner
- `"tie"` string for tied comparisons
- `null` for unvoted comparisons

Statistics are calculated via `calculateStats()`:

```mermaid
graph LR
    Outcomes["outcomes array"] --> Filter["Filter non-null"]
    Filter --> TotalVotes["totalVotes count"]
    
    Outcomes --> CountWins["For each model:<br/>Count outcomes === modelIndex"]
    CountWins --> Wins["wins per model"]
    
    Wins --> Percentage["Calculate:<br/>(wins / totalVotes) * 100"]
    
    Outcomes --> CountTies["Count outcomes === 'tie'"]
    CountTies --> TieCount["tie count"]
    TieCount --> TiePercentage["(ties / totalVotes) * 100"]
```

Sources: [backend/routes/evals.py:219-295](), [frontend/src/components/evals/BestOfNEvalsPage.tsx:25-933]()

### File Matching Algorithm

Both comparison systems use a common file matching algorithm to associate outputs across folders:

1. **Extract Base Names:** Remove the `_N.html` suffix from filenames to get base names (e.g., `dashboard_0.html` → `dashboard`)
2. **Find Common Set:** Identify base names that exist in all specified folders
3. **Match Input:** For each common base name, locate the corresponding `.png` file in `inputs/`
4. **Load Outputs:** Read HTML content from each folder for that base name
5. **Create Eval Object:** Package input image data URL and output HTML into an `Eval` object

This algorithm ensures that comparisons only include test cases where all models successfully generated output.

Sources: [backend/routes/evals.py:120-165,252-293]()

## Usage Guide

### Running Evaluations

**Step-by-step workflow:**

1. **Prepare Test Data:**
   - Place test screenshots (PNG format) in `backend/evals_data/inputs/`
   - Ensure filenames are descriptive (e.g., `dashboard.png`, `login_form.png`)

2. **Navigate to Run Evals:**
   - Open the application and navigate to `/evals`
   - Click on "Run Evals" from the dashboard

3. **Configure Evaluation:**
   - Select one or more AI models from the model list (supports multi-select)
   - Choose a technology stack from the dropdown (e.g., `html_tailwind`, `react_tailwind`)
   - Select input files using the `InputFileSelector` (defaults to all files)
   - Review the configuration summary showing models, stack, and file count

4. **Execute:**
   - Click "Run Evals" to start batch processing
   - Monitor progress via the document title (updates to "Running Evals..." then "✓ Evals Complete")
   - Evaluations run in parallel for efficiency

5. **Results:**
   - Generated HTML files are saved to `backend/evals_data/outputs/{date}_{model}_{stack}/`
   - Each input generates files named `{input_base}_{variant}.html`
   - Timing data is recorded in `generation_times.txt`
   - Any failures are logged in `failed_tasks.txt`

Sources: [frontend/src/components/evals/RunEvalsPage.tsx:38-72](), [backend/evals/runner.py:41-188]()

### Comparing Results

**Pairwise Comparison Workflow:**

1. Navigate to `/evals/pairwise`
2. Select two output folders from the dropdown (sorted by date, most recent first)
3. Click "Start Comparison"
4. For each comparison:
   - View reference image at top
   - Compare left and right outputs side-by-side
   - Click "Left Wins", "Tie", or "Right Wins"
   - Use "Full Screen" button for detailed inspection
5. Review statistics at the top showing win percentages

**Best-of-N Comparison Workflow:**

1. Navigate to `/evals/best-of-n`
2. Add folder inputs for each model you want to compare (minimum 2)
3. Select folders from dropdown menus
4. Click "Start Comparison"
5. For each comparison:
   - Reference image fixed on left
   - Current model output on right (tabbed interface)
   - Switch models using tabs or arrow keys
   - Vote using number keys or vote buttons
   - Use `T` key for ties
6. Filter comparisons by winner using dropdown
7. Review real-time statistics and export to CSV

**Keyboard Shortcuts (Best-of-N):**

| Shortcut | Action |
|----------|--------|
| `↑` / `↓` | Navigate between comparisons |
| `←` / `→` | Switch between model tabs |
| `1` - `9` | Vote for model N (where N is the model index) |
| `Shift+1` - `Shift+9` | Switch to model N tab |
| `T` | Vote for tie |
| `Tab` | Cycle through model tabs |

Sources: [frontend/src/components/evals/PairwiseEvalsPage.tsx:50-88](), [frontend/src/components/evals/BestOfNEvalsPage.tsx:182-239]()

### Best Practices

1. **Test Image Selection:** Choose diverse screenshots representing different UI patterns and complexity levels
2. **Model Selection:** Run evaluations on multiple models to compare capabilities
3. **Stack Consistency:** Use the same stack for all models when comparing to ensure fair comparison
4. **File Organization:** Regularly move completed evaluation results from `outputs/` to `results/` for better organization
5. **CSV Export:** Use the CSV export feature in Best-of-N comparisons to track results over time

Sources: [frontend/src/components/evals/BestOfNEvalsPage.tsx:320-345]()

## Implementation Details

The Evaluation System is implemented using:

- **Frontend**: React components for the user interface
- **Backend**: FastAPI routes for API endpoints
- **Core Logic**: Python modules for running evaluations and generating code
- **File System**: Directory structure for organizing inputs and outputs

The system is designed to be extensible, allowing for the addition of new models and stacks as needed, and provides a robust framework for evaluating the performance of different AI models in code generation tasks.

Sources: [backend/routes/evals.py](), [backend/evals/runner.py](), [frontend/src/components/evals/RunEvalsPage.tsx]()

---

# Page: Running Evaluations

# Running Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/config.py](backend/config.py)
- [backend/evals/core.py](backend/evals/core.py)
- [backend/evals/runner.py](backend/evals/runner.py)
- [backend/routes/evals.py](backend/routes/evals.py)
- [frontend/src/components/evals/InputFileSelector.tsx](frontend/src/components/evals/InputFileSelector.tsx)
- [frontend/src/components/evals/RunEvalsPage.tsx](frontend/src/components/evals/RunEvalsPage.tsx)

</details>



## Purpose and Scope

This document explains how to execute batch evaluations in the screenshot-to-code system. Evaluations allow systematic testing of code generation quality by running multiple models against a set of input images and storing the generated outputs for analysis.

This page covers:
- The evaluation execution interface and workflow
- Backend async processing architecture
- File organization and output structure
- API endpoints for triggering evaluations

For information about analyzing and comparing evaluation results after they have been generated, see [Model Comparison Tools](#6.2). For overall evaluation system architecture, see [Evaluation System](#6).

---

## Evaluation Execution Architecture

The evaluation system consists of a React frontend for configuration and a FastAPI backend that executes async code generation tasks. The frontend allows users to select models, stacks, and input files, then triggers batch generation via a REST API endpoint.

```mermaid
graph TB
    subgraph "Frontend: RunEvalsPage Component"
        UI["RunEvalsPage.tsx"]
        ModelSelector["Model Selection<br/>UI (checkboxes)"]
        StackSelector["Stack Selection<br/>UI (dropdown)"]
        FileSelector["InputFileSelector<br/>Component"]
        RunButton["Run Evals Button<br/>(POST /run_evals)"]
    end
    
    subgraph "Backend: /run_evals Endpoint"
        Router["routes/evals.py<br/>run_evals()"]
        Runner["evals/runner.py<br/>run_image_evals()"]
    end
    
    subgraph "Async Task Execution"
        TaskPool["asyncio.as_completed()<br/>Task Pool"]
        CoreGen["evals/core.py<br/>generate_code_for_image()"]
        LLMProviders["stream_openai_response()<br/>stream_claude_response()<br/>stream_gemini_response()"]
    end
    
    subgraph "Filesystem Storage"
        InputDir["backend/evals_data/inputs/<br/>*.png files"]
        OutputDir["backend/evals_data/outputs/<br/>{date}_{model}_{stack}/"]
        TimingFile["generation_times.txt"]
        FailedLog["failed_tasks.txt"]
    end
    
    UI --> ModelSelector
    UI --> StackSelector
    UI --> FileSelector
    ModelSelector --> RunButton
    StackSelector --> RunButton
    FileSelector --> RunButton
    
    RunButton -->|"POST {models, stack, files}"| Router
    Router -->|"for each model"| Runner
    Runner -->|"create tasks"| TaskPool
    TaskPool -->|"await future"| CoreGen
    CoreGen --> LLMProviders
    
    Runner -->|"read images"| InputDir
    Runner -->|"write HTML"| OutputDir
    Runner -->|"write timing data"| TimingFile
    Runner -->|"log errors"| FailedLog
```

**Sources:** [frontend/src/components/evals/RunEvalsPage.tsx:1-260](), [backend/routes/evals.py:182-193](), [backend/evals/runner.py:41-189]()

---

## Frontend Evaluation UI

### RunEvalsPage Component

The `RunEvalsPage` component (`frontend/src/components/evals/RunEvalsPage.tsx`) provides the primary interface for configuring and executing evaluations. It fetches available models and stacks from the backend, allows selection, and triggers evaluation runs.

**Key State Variables:**

| State Variable | Type | Purpose |
|---------------|------|---------|
| `isRunning` | boolean | Indicates whether evaluation is currently executing |
| `models` | string[] | List of available models from `/models` endpoint |
| `stacks` | string[] | List of available output stacks (html_tailwind, react_tailwind, etc.) |
| `selectedModels` | string[] | User-selected models to evaluate |
| `selectedStack` | string | Selected output stack for generation |
| `selectedFiles` | string[] | Selected input image paths for evaluation |

**Sources:** [frontend/src/components/evals/RunEvalsPage.tsx:14-21]()

### Evaluation Workflow

```mermaid
sequenceDiagram
    participant User
    participant RunEvalsPage
    participant ModelsAPI as "GET /models"
    participant InputFilesAPI as "GET /eval_input_files"
    participant RunEvalsAPI as "POST /run_evals"
    participant DocumentTitle as "document.title"
    
    User->>RunEvalsPage: "Navigate to /evals/run"
    RunEvalsPage->>ModelsAPI: "Fetch available models & stacks"
    ModelsAPI-->>RunEvalsPage: "{models: [...], stacks: [...]}"
    RunEvalsPage->>InputFilesAPI: "Fetch input files"
    InputFilesAPI-->>RunEvalsPage: "[{name, path}, ...]"
    
    User->>RunEvalsPage: "Select models, stack, files"
    User->>RunEvalsPage: "Click 'Run Evals'"
    
    RunEvalsPage->>RunEvalsPage: "setIsRunning(true)"
    RunEvalsPage->>DocumentTitle: "Set to 'Running Evals...'"
    
    RunEvalsPage->>RunEvalsAPI: "POST {models, stack, files}"
    RunEvalsAPI-->>RunEvalsPage: "[output_files]"
    
    RunEvalsPage->>DocumentTitle: "Set to '✓ Evals Complete'"
    RunEvalsPage->>RunEvalsPage: "setIsRunning(false)"
```

**Sources:** [frontend/src/components/evals/RunEvalsPage.tsx:22-72]()

### InputFileSelector Component

The `InputFileSelector` component ([frontend/src/components/evals/InputFileSelector.tsx]()) handles selection of input images from the `backend/evals_data/inputs/` directory. It fetches available files via the `/eval_input_files` endpoint and provides a collapsible list with select all/none controls.

**Key Features:**
- Fetches input files on mount via `GET /eval_input_files`
- Defaults to selecting all available files
- Provides toggle functionality for individual file selection
- Calls `onFilesSelected` callback when selection changes
- Expandable/collapsible UI to save screen space

**Sources:** [frontend/src/components/evals/InputFileSelector.tsx:15-150]()

---

## Backend Evaluation Execution

### API Endpoint: POST /run_evals

The `/run_evals` endpoint ([backend/routes/evals.py:182-193]()) receives evaluation configuration and triggers batch generation for each selected model.

**Request Schema:**
```typescript
{
  models: string[],      // List of model identifiers (e.g., "gpt-4o-2024-08-06")
  stack: Stack,          // Output stack type (e.g., "html_tailwind")
  files: string[]        // Optional: specific input file paths (defaults to all)
}
```

**Response:** Array of generated output filenames

The endpoint iterates through each model and calls `run_image_evals()` sequentially, accumulating output files.

**Sources:** [backend/routes/evals.py:176-193]()

### Async Task Execution: run_image_evals()

The `run_image_evals()` function ([backend/evals/runner.py:41-189]()) orchestrates parallel code generation across multiple input images.

```mermaid
graph TB
    subgraph "run_image_evals Execution Flow"
        Start["Start: run_image_evals(stack, model, n, input_files)"]
        ValidateInputs["Validate stack & model parameters"]
        ReadFiles["Read input files from<br/>backend/evals_data/inputs/"]
        CreateFolder["Create output folder:<br/>{date}_{model}_{stack}/"]
        BuildTasks["Build task_coroutines list"]
        
        subgraph "Task Creation Loop"
            LoopFiles["For each input file"]
            ConvertImage["image_to_data_url(filepath)"]
            CreateTask["generate_code_and_time(image_url, stack, model)"]
        end
        
        ProcessTasks["asyncio.as_completed(task_coroutines)"]
        WriteFiles["Write HTML outputs to disk"]
        WriteTiming["Write generation_times.txt"]
        WriteFailures["Write failed_tasks.txt"]
        Return["Return output_files list"]
    end
    
    Start --> ValidateInputs
    ValidateInputs --> ReadFiles
    ReadFiles --> CreateFolder
    CreateFolder --> BuildTasks
    
    BuildTasks --> LoopFiles
    LoopFiles --> ConvertImage
    ConvertImage --> CreateTask
    CreateTask --> LoopFiles
    
    BuildTasks --> ProcessTasks
    ProcessTasks --> WriteFiles
    ProcessTasks --> WriteTiming
    ProcessTasks --> WriteFailures
    WriteFiles --> Return
    WriteTiming --> Return
    WriteFailures --> Return
```

**Key Implementation Details:**

1. **Input File Resolution:** Accepts either explicit file paths or defaults to all PNG files in `backend/evals_data/inputs/` ([backend/evals/runner.py:51-56]())

2. **Output Directory Structure:** Creates timestamped folders following pattern `{Month}_{Day}_{Year}_{model_value}_{stack}` ([backend/evals/runner.py:73-77]())

3. **Task Construction:** Builds coroutines for each image, potentially generating `n` variants per image ([backend/evals/runner.py:86-106]())

4. **Parallel Execution:** Uses `asyncio.as_completed()` to process tasks as they complete, not in submission order ([backend/evals/runner.py:114]())

5. **Output File Naming:** Generates filenames as `{base_name}_{attempt_idx}.html` ([backend/evals/runner.py:121-126]())

**Sources:** [backend/evals/runner.py:41-189]()

### Core Generation: generate_code_and_time()

The `generate_code_and_time()` function ([backend/evals/runner.py:13-38]()) wraps the core generation logic with timing instrumentation and error handling.

**Function Signature:**
```python
async def generate_code_and_time(
    image_url: str,
    stack: Stack,
    model: Llm,
    original_input_filename: str,
    attempt_idx: int,
) -> Tuple[str, int, Optional[str], Optional[float], Optional[Exception]]
```

**Return Tuple:**
1. `original_input_filename`: Input file identifier
2. `attempt_idx`: Attempt number for this input
3. `content`: Generated HTML code (None on error)
4. `duration`: Generation time in seconds (None on error)
5. `error_obj`: Exception object if generation failed (None on success)

**Sources:** [backend/evals/runner.py:13-38]()

### LLM Integration: generate_code_for_image()

The `generate_code_for_image()` function ([backend/evals/core.py:13-15]()) serves as the entry point for code generation, assembling prompts and routing to the appropriate LLM provider.

```mermaid
graph LR
    Entry["generate_code_for_image(image_url, stack, model)"]
    AssemblePrompt["assemble_prompt(image_url, stack)"]
    CoreGen["generate_code_core(prompt_messages, model)"]
    
    subgraph "Provider Routing in generate_code_core"
        CheckAnthropic{"model in<br/>ANTHROPIC_MODELS?"}
        CheckGemini{"model in<br/>GEMINI_MODELS?"}
        StreamClaude["stream_claude_response()"]
        StreamGemini["stream_gemini_response()"]
        StreamOpenAI["stream_openai_response()"]
    end
    
    Entry --> AssemblePrompt
    AssemblePrompt --> CoreGen
    CoreGen --> CheckAnthropic
    CheckAnthropic -->|Yes| StreamClaude
    CheckAnthropic -->|No| CheckGemini
    CheckGemini -->|Yes| StreamGemini
    CheckGemini -->|No| StreamOpenAI
    
    StreamClaude --> ReturnCode["Return completion['code']"]
    StreamGemini --> ReturnCode
    StreamOpenAI --> ReturnCode
```

**Provider Selection Logic:**
- Checks if model is in `ANTHROPIC_MODELS` → uses `stream_claude_response()`
- Checks if model is in `GEMINI_MODELS` → uses `stream_gemini_response()`
- Otherwise → uses `stream_openai_response()` (default)

Each streaming function requires the appropriate API key from environment variables (`ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `OPENAI_API_KEY`).

**Sources:** [backend/evals/core.py:13-57]()

---

## File Organization and Output Structure

### Input Directory

**Path:** `backend/evals_data/inputs/`

Contains PNG image files used as evaluation inputs. The `/eval_input_files` endpoint ([backend/routes/evals.py:29-43]()) scans this directory and returns a list of available files.

**File Listing Logic:**
```python
input_dir = os.path.join(EVALS_DIR, "inputs")
for filename in os.listdir(input_dir):
    if filename.endswith(".png"):
        files.append(InputFile(name=filename, path=file_path))
```

**Sources:** [backend/routes/evals.py:29-43](), [backend/evals/runner.py:47-56]()

### Output Directory Structure

**Base Path:** `backend/evals_data/outputs/`

Each evaluation run creates a timestamped subdirectory:

```
backend/evals_data/outputs/
└── {Month}_{Day}_{Year}_{model}_{stack}/
    ├── {input_base_name}_0.html
    ├── {input_base_name}_1.html
    ├── ...
    ├── generation_times.txt
    └── failed_tasks.txt (if any failures occurred)
```

**Example:**
```
Dec_15_2024_gpt-4o-2024-08-06_html_tailwind/
├── homepage_0.html
├── login_form_0.html
├── dashboard_0.html
├── generation_times.txt
└── failed_tasks.txt
```

**Sources:** [backend/evals/runner.py:73-77]()

### Timing Data File

**Filename:** `generation_times.txt`

Records generation duration for each successful output. Format:

```
Model: gpt-4o-2024-08-06

homepage_0.html: 12.34 seconds
login_form_0.html: 8.76 seconds
dashboard_0.html: 15.23 seconds
```

The file is appended to, allowing multiple runs to accumulate timing data. The model name is written only once if the file is new or empty.

**Sources:** [backend/evals/runner.py:159-176]()

### Failed Tasks Log

**Filename:** `failed_tasks.txt`

Records any generation failures with details:

```
Input: homepage.png, Attempt: 0, OutputFile: homepage_0.html, Error: Generation failed - API rate limit exceeded
Input: complex_layout.png, Attempt: 0, OutputFile: complex_layout_0.html, Error: Generation failed - Connection timeout
```

**Error Capture Points:**
1. Exception during `generate_code_for_image()` call
2. Exception during file write operations
3. Unexpected exceptions in task completion handling

**Sources:** [backend/evals/runner.py:128-156]()

---

## Model and Stack Configuration

### Available Models Endpoint

The `/models` endpoint ([backend/routes/evals.py:196-211]()) returns lists of available models and stacks for evaluation configuration.

**Response Schema:**
```typescript
{
  models: string[],  // List of model identifiers from Llm enum
  stacks: string[]   // List of stack types from Stack Literal
}
```

**Model Filtering:**
Excludes deprecated models:
- `GPT_4_TURBO_2024_04_09`
- `GPT_4_VISION`
- `CLAUDE_3_SONNET`
- `CLAUDE_3_OPUS`
- `CLAUDE_3_HAIKU`

**Stack Extraction:**
Uses `Stack.__args__` to get all literal values from the `Stack` type definition.

**Sources:** [backend/routes/evals.py:196-211]()

### Configuration Constants

The `config.py` file defines evaluation-related constants:

| Constant | Default | Purpose |
|----------|---------|---------|
| `NUM_VARIANTS` | 4 | Number of parallel variants for main app (not used in evals) |
| `OPENAI_API_KEY` | env var | OpenAI authentication |
| `ANTHROPIC_API_KEY` | env var | Anthropic authentication |
| `GEMINI_API_KEY` | env var | Google GenAI authentication |

**Sources:** [backend/config.py:1-26]()

---

## Error Handling and Monitoring

### Document Title Updates

The `RunEvalsPage` component updates the browser document title to provide status feedback during long-running evaluations:

| State | Document Title | Duration |
|-------|---------------|----------|
| Running | "Running Evals..." | While `isRunning === true` |
| Success | "✓ Evals Complete" | Remains until page navigation |
| Error | "❌ Eval Error" | 5 seconds, then reverts to "Screenshot to Code" |

**Sources:** [frontend/src/components/evals/RunEvalsPage.tsx:41-68]()

### Backend Error Handling

The evaluation system implements multi-level error handling:

1. **Task-Level Errors:** Each `generate_code_and_time()` call catches exceptions and returns them in the tuple, preventing cascading failures ([backend/evals/runner.py:34-38]())

2. **Completion Handler Errors:** The `asyncio.as_completed()` loop wraps each task result in try-except to handle unexpected failures ([backend/evals/runner.py:152-156]())

3. **File Write Errors:** Separate try-except blocks for timing data and failed tasks log writing ([backend/evals/runner.py:161-186]())

4. **API Validation:** The `/run_evals` endpoint validates that API keys are present before attempting generation ([backend/evals/core.py:26-27, 36-37, 46-47]())

**Sources:** [backend/evals/runner.py:34-38](), [backend/evals/runner.py:152-186](), [backend/evals/core.py:18-57]()

---

## Usage Example

**Typical Evaluation Flow:**

1. Navigate to `/evals/run` in the frontend
2. Select multiple models (e.g., `gpt-4o-2024-08-06`, `claude-3-5-sonnet-20241022`)
3. Select output stack (e.g., `html_tailwind`)
4. Choose specific input files or keep all selected
5. Click "Run Evals" button
6. Backend processes:
   - For each selected model, creates output folder
   - Generates code for each input file asynchronously
   - Writes HTML outputs, timing data, and error logs
7. Frontend displays "✓ Evals Complete" when finished
8. Navigate to comparison pages ([Model Comparison Tools](#6.2)) to analyze results

**Sources:** [frontend/src/components/evals/RunEvalsPage.tsx:38-72](), [backend/routes/evals.py:182-193]()

---

# Page: Model Comparison Tools

# Model Comparison Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/evals/AllEvalsPage.tsx](frontend/src/components/evals/AllEvalsPage.tsx)
- [frontend/src/components/evals/BestOfNEvalsPage.tsx](frontend/src/components/evals/BestOfNEvalsPage.tsx)
- [frontend/src/components/evals/EvalNavigation.tsx](frontend/src/components/evals/EvalNavigation.tsx)
- [frontend/src/components/evals/PairwiseEvalsPage.tsx](frontend/src/components/evals/PairwiseEvalsPage.tsx)
- [frontend/src/main.tsx](frontend/src/main.tsx)

</details>



## Purpose and Scope

This document describes the model comparison interfaces used to evaluate and compare code generation quality across different AI models and configurations. The comparison tools provide systematic methods for human evaluation through side-by-side output presentation, voting mechanisms, and statistical analysis.

For information about running evaluations to generate the outputs being compared, see [Running Evaluations](#6.1).

## Overview of Comparison Interfaces

The screenshot-to-code evaluation system provides two primary comparison interfaces accessible from the evaluation dashboard at `/evals`:

| Interface | Route | Purpose | Model Count |
|-----------|-------|---------|-------------|
| Pairwise Comparison | `/evals/pairwise` | Head-to-head comparison of two models | 2 |
| Best-of-N Comparison | `/evals/best-of-n` | Multi-model comparison with N participants | 2-9 |

Both interfaces follow a similar evaluation workflow: load generated outputs from the filesystem, present them alongside reference images, collect human votes, and calculate win/loss statistics.

**Sources:** [frontend/src/components/evals/AllEvalsPage.tsx:1-67](), [frontend/src/main.tsx:1-28]()

## Comparison Workflow

```mermaid
graph TB
    subgraph "User Configuration"
        SelectFolders["User selects<br/>output folders"]
        LoadButton["Click 'Start Comparison'"]
    end
    
    subgraph "Backend API"
        API1["/best-of-n-evals<br/>GET endpoint"]
        API2["/pairwise-evals<br/>GET endpoint"]
        FileSystem["Read HTML files<br/>from output folders"]
    end
    
    subgraph "Frontend Display"
        LoadData["Load evals array<br/>and folder names"]
        DisplayUI["Render reference image<br/>+ model outputs"]
        VoteButtons["Vote buttons<br/>for each model + tie"]
    end
    
    subgraph "Statistics"
        TrackVotes["outcomes array<br/>tracks all votes"]
        CalcStats["calculateStats()<br/>computes win rates"]
        ShowResults["Display results table<br/>with percentages"]
    end
    
    SelectFolders --> LoadButton
    LoadButton --> API1
    LoadButton --> API2
    API1 --> FileSystem
    API2 --> FileSystem
    FileSystem --> LoadData
    LoadData --> DisplayUI
    DisplayUI --> VoteButtons
    VoteButtons --> TrackVotes
    TrackVotes --> CalcStats
    CalcStats --> ShowResults
    
    ShowResults --> DisplayUI
```

**Sources:** [frontend/src/components/evals/BestOfNEvalsPage.tsx:274-309](), [frontend/src/components/evals/PairwiseEvalsPage.tsx:50-82]()

## Pairwise Comparison Interface

The `PairwiseEvalsPage` component implements a traditional A/B testing interface for comparing exactly two models.

### Configuration and Loading

The interface accepts two folder paths and fetches evaluation data from the `/pairwise-evals` backend endpoint:

[frontend/src/components/evals/PairwiseEvalsPage.tsx:50-82]()

```typescript
interface PairwiseEvalsResponse {
  evals: Eval[];
  folder1_name: string;
  folder2_name: string;
}

type Outcome = "left" | "right" | "tie" | null;
```

### Display Layout

Each comparison presents three elements vertically:
1. **Reference image** - The original input screenshot (centered, 50% width)
2. **Model outputs** - Two iframes side-by-side displaying generated HTML (50% width each)
3. **Vote buttons** - "Left Wins", "Tie", "Right Wins" options

The selected winner is visually highlighted with a green border (`border-green-500 border-4`) around the output.

### Statistics Display

The component calculates and displays real-time statistics in the header:

[frontend/src/components/evals/PairwiseEvalsPage.tsx:34-48]()

The statistics show:
- Total votes cast
- Win count and percentage for each model
- Tie count and percentage

**Sources:** [frontend/src/components/evals/PairwiseEvalsPage.tsx:1-228]()

## Best-of-N Comparison Interface

The `BestOfNEvalsPage` component provides a more sophisticated interface supporting comparison of 2-9 models simultaneously with advanced navigation and filtering features.

### Component Architecture

```mermaid
graph TB
    subgraph "BestOfNEvalsPage Component"
        State["State Management<br/>- evals: Eval[]<br/>- outcomes: Outcome[]<br/>- folderNames: string[]<br/>- folderPaths: string[]<br/>- currentComparisonIndex<br/>- currentModelIndex"]
        
        SetupUI["Setup UI<br/>- Folder selectors<br/>- Add/remove buttons<br/>- Start button"]
        
        ComparisonUI["Comparison UI<br/>- Navigation header<br/>- Reference image<br/>- Tabbed model display<br/>- Vote buttons"]
        
        Navigation["Navigation Controls<br/>- goToPrevious()<br/>- goToNext()<br/>- goToComparison()"]
        
        Voting["Voting System<br/>- handleVote()<br/>- outcomes tracking"]
        
        Stats["Statistics Engine<br/>- calculateStats()<br/>- win/tie percentages<br/>- copyResultsAsCSV()"]
        
        Keyboard["Keyboard Shortcuts<br/>- Arrow keys: navigate<br/>- 1-9: vote/switch<br/>- T: tie vote"]
        
        Scrolling["Synchronized Scrolling<br/>- iframeRefs<br/>- scroll event listeners"]
    end
    
    State --> SetupUI
    State --> ComparisonUI
    ComparisonUI --> Navigation
    ComparisonUI --> Voting
    Voting --> Stats
    State --> Keyboard
    ComparisonUI --> Scrolling
```

**Sources:** [frontend/src/components/evals/BestOfNEvalsPage.tsx:1-934]()

### Dynamic Folder Configuration

The interface allows users to add or remove model folders dynamically:

[frontend/src/components/evals/BestOfNEvalsPage.tsx:241-254]()

The `folderPaths` array stores selected folder paths, and the backend `/best-of-n-evals` endpoint accepts multiple `folder1`, `folder2`, ... query parameters.

### Tabbed Display System

Unlike pairwise comparison, Best-of-N uses a tabbed interface where only one model output is visible at a time:

[frontend/src/components/evals/BestOfNEvalsPage.tsx:816-864]()

Each tab displays:
- The model name and keyboard shortcut number
- An inline "Vote" button that highlights when selected
- The current model output in an iframe

The `currentModelIndex` state controls which tab is active.

### Navigation System

The component implements multi-dimensional navigation:

| Dimension | Controls | State Variable |
|-----------|----------|----------------|
| Comparison selection | ↑/↓ arrows, dropdown | `currentComparisonIndex` |
| Model tab switching | ←/→ arrows, Tab key, 1-9 keys | `currentModelIndex` |

[frontend/src/components/evals/BestOfNEvalsPage.tsx:140-168]()

### Filtering and Progress Tracking

The interface supports filtering comparisons by outcome:

[frontend/src/components/evals/BestOfNEvalsPage.tsx:122-135]()

The filter dropdown includes options for:
- "All Comparisons"
- Individual model wins (e.g., "Model 1 Wins")
- "Ties"

Progress is tracked and displayed as a percentage: `(totalVotes / evals.length) * 100`

**Sources:** [frontend/src/components/evals/BestOfNEvalsPage.tsx:640-660]()

## Voting Mechanism

Both comparison interfaces implement a similar voting system with differences in the vote options.

### Vote State Management

Votes are stored in the `outcomes` state array, initialized to `null` for each comparison:

```typescript
// Pairwise
type Outcome = "left" | "right" | "tie" | null;
const [outcomes, setOutcomes] = React.useState<Outcome[]>([]);

// Best-of-N
type Outcome = number | "tie" | null;  // number is model index
const [outcomes, setOutcomes] = React.useState<Outcome[]>([]);
```

### Vote Handler

The `handleVote` function updates the outcomes array at a specific comparison index:

[frontend/src/components/evals/BestOfNEvalsPage.tsx:311-315]()

### Keyboard Voting Shortcuts

Best-of-N implements extensive keyboard shortcuts for efficient voting:

[frontend/src/components/evals/BestOfNEvalsPage.tsx:182-239]()

| Key | Action |
|-----|--------|
| `1`-`9` | Vote for model N |
| `Shift + 1-9` | Switch to model N tab |
| `T` | Vote for tie |
| `Tab` | Cycle to next model tab |
| `↑` / `↓` | Navigate comparisons |
| `←` / `→` | Switch model tabs |

**Sources:** [frontend/src/components/evals/BestOfNEvalsPage.tsx:182-239](), [frontend/src/components/evals/PairwiseEvalsPage.tsx:84-88]()

## Statistics Calculation

### Best-of-N Statistics Engine

The `calculateStats` function computes comprehensive statistics across all votes:

[frontend/src/components/evals/BestOfNEvalsPage.tsx:256-272]()

The function returns:
- Per-model statistics (name, win count, win percentage)
- Tie count and percentage
- Total votes cast

Percentages are calculated as: `(wins / totalVotes) * 100` and formatted to 2 decimal places.

### Statistics Display Format

```mermaid
graph LR
    subgraph "Statistics Table"
        Header["Column Headers:<br/>Model | Wins | %"]
        Rows["Per-model rows<br/>with win counts"]
        TieRow["Tie row<br/>(if ties > 0)"]
    end
    
    subgraph "CSV Export"
        Copy["copyResultsAsCSV()<br/>copies to clipboard"]
        Format["Tab-separated format:<br/>name\\twins\\tpercentage%"]
    end
    
    Header --> Rows
    Rows --> TieRow
    Rows --> Copy
    Copy --> Format
```

The statistics table appears in a collapsible dropdown in the header. Results can be copied as CSV using tab-separated values:

[frontend/src/components/evals/BestOfNEvalsPage.tsx:321-345]()

### Pairwise Statistics

Pairwise comparison uses simpler statistics calculated inline:

[frontend/src/components/evals/PairwiseEvalsPage.tsx:34-48]()

Statistics are displayed directly in the header without a table format.

**Sources:** [frontend/src/components/evals/BestOfNEvalsPage.tsx:256-345](), [frontend/src/components/evals/PairwiseEvalsPage.tsx:34-48]()

## User Interface Features

### Synchronized Scrolling

Best-of-N implements synchronized scrolling across all model output iframes to facilitate comparison:

[frontend/src/components/evals/BestOfNEvalsPage.tsx:64-119]()

The implementation:
1. Stores iframe references in `iframeRefs` array
2. Attaches scroll event listeners to each iframe's document
3. Propagates scroll position to all other iframes
4. Handles cross-origin errors gracefully

### Full-Screen Dialog

Both interfaces provide a full-screen view for detailed inspection:

[frontend/src/components/evals/BestOfNEvalsPage.tsx:875-912]()

The dialog uses the `Dialog` component from Radix UI and displays the selected HTML at 95% viewport size.

### Folder Selection Interface

Best-of-N provides a dynamic folder selection UI that fetches available folders from the backend:

[frontend/src/components/evals/BestOfNEvalsPage.tsx:50-62]()

The `/output_folders` endpoint returns:
```typescript
interface OutputFolder {
  name: string;
  path: string;
  modified_time: number;
}
```

Users can refresh the folder list and add/remove model slots dynamically.

**Sources:** [frontend/src/components/evals/BestOfNEvalsPage.tsx:50-62](), [frontend/src/components/evals/BestOfNEvalsPage.tsx:64-119](), [frontend/src/components/evals/BestOfNEvalsPage.tsx:875-912]()

## Backend Integration

### API Endpoints

The comparison interfaces communicate with these backend endpoints:

| Endpoint | Method | Parameters | Response |
|----------|--------|------------|----------|
| `/pairwise-evals` | GET | `folder1`, `folder2` | `PairwiseEvalsResponse` |
| `/best-of-n-evals` | GET | `folder1`, `folder2`, ... `folderN` | `BestOfNEvalsResponse` |
| `/output_folders` | GET | None | `OutputFolder[]` |

### Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Component as "Comparison Component"
    participant Backend as "FastAPI Backend"
    participant FS as "Filesystem<br/>(outputs/)"
    
    User->>Component: Select output folders
    User->>Component: Click "Start Comparison"
    Component->>Backend: GET /best-of-n-evals?folder1=...&folder2=...
    Backend->>FS: Read HTML files from folders
    FS-->>Backend: HTML content
    Backend->>Backend: Match files by name across folders
    Backend-->>Component: BestOfNEvalsResponse<br/>{evals, folder_names}
    Component->>Component: Initialize outcomes array
    Component->>User: Display first comparison
    
    loop For each comparison
        User->>Component: Click vote button or press key
        Component->>Component: handleVote(index, outcome)
        Component->>Component: Update outcomes[index]
        Component->>Component: calculateStats()
        Component->>User: Update statistics display
    end
    
    User->>Component: Click "Copy CSV"
    Component->>Component: copyResultsAsCSV()
    Component-->>User: Copy to clipboard
```

**Sources:** [frontend/src/components/evals/BestOfNEvalsPage.tsx:274-309](), [frontend/src/components/evals/PairwiseEvalsPage.tsx:50-82]()

### Response Format

Both endpoints return evaluation data in a consistent format:

```typescript
interface Eval {
  input: string;      // Base64 data URL of reference image
  outputs: string[];  // Generated HTML content for each model
}

interface BestOfNEvalsResponse {
  evals: Eval[];
  folder_names: string[];
}

interface PairwiseEvalsResponse {
  evals: Eval[];
  folder1_name: string;
  folder2_name: string;
}
```

The `outputs` array contains the full HTML content for each model in the same order as the folder parameters. The backend handles file matching by comparing filenames across folders to ensure corresponding outputs are grouped together.

**Sources:** [frontend/src/components/evals/BestOfNEvalsPage.tsx:6-17](), [frontend/src/components/evals/PairwiseEvalsPage.tsx:6-17]()

## Navigation Component

All evaluation pages share a common navigation component for consistency:

[frontend/src/components/evals/EvalNavigation.tsx:1-56]()

The `EvalNavigation` component provides links to:
- Evals Home (`/evals`)
- Run evaluations (`/evals/run`)
- Pairwise comparison (`/evals/pairwise`)
- Best-of-N comparison (`/evals/best-of-n`)
- Single model evaluation (`/evals/single`)
- Back to main app (`/`)

This ensures users can quickly switch between different evaluation modes during testing sessions.

**Sources:** [frontend/src/components/evals/EvalNavigation.tsx:1-56](), [frontend/src/main.tsx:13-27]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/poetry.lock](backend/poetry.lock)
- [backend/pyproject.toml](backend/pyproject.toml)
- [frontend/package.json](frontend/package.json)
- [frontend/src/lib/stacks.ts](frontend/src/lib/stacks.ts)
- [frontend/vite.config.ts](frontend/vite.config.ts)
- [frontend/yarn.lock](frontend/yarn.lock)

</details>



This guide provides practical instructions for developers working on the Screenshot-to-Code codebase. It covers essential workflows including development environment setup, testing procedures, configuration management, and common extension patterns.

For detailed subsystem documentation, see:
- **Development Setup** (page 7.1): Complete installation and tooling setup
- **Testing** (page 7.2): Test execution and writing test cases
- **Configuration and Environment** (page 7.3): Environment variables and feature flags

## Quick Start

### Minimal Setup

**Backend:**
```bash
cd backend
echo "OPENAI_API_KEY=sk-your-key" > .env
poetry install
poetry shell
poetry run uvicorn main:app --reload --port 7001
```

**Frontend:**
```bash
cd frontend
yarn install
yarn dev
```

Access the application at `http://localhost:5173`.

**Mock Mode (no API credits):**
```bash
MOCK=true poetry run uvicorn main:app --reload --port 7001
```

Sources: [README.md:48-77](), [backend/pyproject.toml:9-26](), [frontend/package.json:6-14]()

### Prerequisites

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Node.js | >=14.18.0 | Frontend build tooling |
| Python | ^3.10 | Backend runtime |
| Poetry | Latest | Python dependency management |
| Yarn | Latest | Node.js dependency management |
| API Keys | OpenAI/Anthropic/Google | LLM access |

Sources: [frontend/package.json:77-79](), [backend/pyproject.toml:10]()

## Development Workflow

### Typical Development Cycle

**Development Cycle Diagram**

```mermaid
graph LR
    Edit["Edit Code"] --> Run["Run Dev Servers
    uvicorn --reload
    vite dev"]
    Run --> Test["Test Changes
    pytest / yarn test"]
    Test --> Debug["Debug Issues
    MOCK=true mode
    Chrome DevTools"]
    Debug --> Commit["Commit
    pre-commit hooks run"]
    Commit --> Edit
    
    style Run fill:#f9f9f9
    style Test fill:#f9f9f9
    style Commit fill:#f9f9f9
```

The `--reload` flag on `uvicorn` enables hot-reloading of Python code. Vite provides hot module replacement (HMR) for the frontend. Changes to most files are reflected immediately without server restarts.

Sources: [README.md:56-77](), [frontend/vite.config.ts:1-33]()

### File Organization

**Key Directories and Entry Points**

```mermaid
graph TB
    subgraph "Frontend Structure"
        FE_Main["frontend/src/main.tsx"] --> App["frontend/src/App.tsx"]
        App --> Stores["frontend/src/stores/
        useAppStore.ts
        useProjectStore.ts"]
        App --> Components["frontend/src/components/"]
        App --> Lib["frontend/src/lib/
        stacks.ts
        models.ts"]
    end
    
    subgraph "Backend Structure"
        BE_Main["backend/main.py"] --> Routes["backend/routes/"]
        BE_Main --> LLM["backend/llm.py
        stream_openai_response()
        stream_claude_response()
        stream_gemini_response()"]
        BE_Main --> Prompts["backend/prompts/
        __init__.py (assemble_prompt)
        types.py (Stack, Llm)"]
        BE_Main --> Config["backend/config.py
        NUM_VARIANTS
        API keys"]
    end
```

Sources: [frontend/package.json:1-80](), [backend/pyproject.toml:1-36]()

## Extending the System

### Adding a New Technology Stack

To add a new technology stack (e.g., Angular, Svelte):

**Step 1: Update Type Definitions**

Both locations must be updated simultaneously:

```typescript
// frontend/src/lib/stacks.ts
export enum Stack {
  // ... existing stacks
  ANGULAR_TAILWIND = "angular_tailwind",
}

export const STACK_DESCRIPTIONS: {
  [key in Stack]: { components: string[]; inBeta: boolean };
} = {
  // ... existing descriptions
  angular_tailwind: { components: ["Angular", "Tailwind"], inBeta: true },
};
```

```python
# backend/prompts/types.py
Stack = Literal[
    # ... existing stacks
    "angular_tailwind",
]

class SystemPrompts(TypedDict):
    # ... existing prompts
    angular_tailwind: str
```

**Step 2: Create Prompt Template**

Add a system prompt in `backend/prompts/__init__.py` or a dedicated file that defines how the LLM should generate code for this stack. The prompt should specify framework-specific patterns, component structure, and best practices.

**Step 3: Test Stack**

Use the evaluation system to test the new stack:
```bash
cd backend
poetry run python -m evals.runner --stack angular_tailwind
```

Sources: [frontend/src/lib/stacks.ts:1-24]()

### Adding a New LLM Provider

To integrate a new LLM provider (e.g., Cohere, AI21):

**Step 1: Create Streaming Function**

Add a new streaming function in `backend/llm.py`:

```python
async def stream_cohere_response(
    messages: list,
    api_key: str,
    callback: Callable[[str], Awaitable[None]],
    model: str,
    # ... other parameters
) -> str:
    # Implement streaming logic similar to existing functions
    pass
```

**Step 2: Add Model Selection**

Update model selection logic to route to the new provider. Add the model names to `backend/config.py` if needed.

**Step 3: Update Frontend Model Options**

Add the new model to the frontend model selection UI, typically in a models configuration file.

**Step 4: Handle Provider-Specific Features**

Different providers have different capabilities (vision, function calling, etc.). Update the prompt assembly logic to handle provider-specific features.

Sources: [backend/pyproject.toml:14-26]()

### Debugging Techniques

**Backend Debugging**

| Technique | Implementation | Use Case |
|-----------|----------------|----------|
| Mock Mode | `MOCK=true uvicorn main:app --reload` | Test without API calls |
| Logging | Add `print()` statements in middleware | Trace request flow |
| Breakpoints | Use `import pdb; pdb.set_trace()` | Interactive debugging |
| API Testing | Use `curl` or Postman with endpoints | Test REST endpoints |

**Frontend Debugging**

| Technique | Tool | Use Case |
|-----------|------|----------|
| React DevTools | Browser extension | Inspect component state |
| Console logging | `console.log()` in components | Trace data flow |
| Network tab | Chrome DevTools | Monitor WebSocket messages |
| Zustand DevTools | Browser extension | Inspect store state |

**WebSocket Debugging**

Monitor WebSocket traffic in Chrome DevTools:
1. Open DevTools → Network tab
2. Filter by "WS" (WebSocket)
3. Select the `/generate-code` connection
4. View Messages tab to see real-time traffic

Sources: [README.md:73-77](), [frontend/vite.config.ts:13-16]()

## Testing Overview

The application includes multiple testing strategies. Detailed testing documentation is available in **Testing** (page 7.2).

### Quick Test Execution

**Backend unit tests:**
```bash
cd backend
poetry run pytest
```

**Frontend tests:**
```bash
cd frontend
yarn test
```

**End-to-end tests:**
```bash
cd frontend
yarn test # Puppeteer-based E2E tests
```

### Test Categories

| Test Type | Framework | Location | Purpose |
|-----------|-----------|----------|---------|
| Backend Unit | pytest | `backend/tests/` | Test individual functions |
| Frontend Unit | Jest | `frontend/src/**/*.test.ts` | Test React components |
| E2E | Puppeteer | `frontend/` | Test full user workflows |
| Evaluation | Custom | `backend/evals/` | Compare model outputs |

See **Testing** (page 7.2) for detailed testing procedures and guidelines.

Sources: [frontend/package.json:13-14](), [frontend/package.json:69](), [backend/pyproject.toml:28-31]()

## Configuration Overview

Configuration details are covered in **Configuration and Environment** (page 7.3). Key configuration areas include:

### Essential Environment Variables

**Backend (`backend/.env`):**
- `OPENAI_API_KEY`: OpenAI API access
- `ANTHROPIC_API_KEY`: Anthropic Claude access
- `GOOGLE_AI_STUDIO_API_KEY`: Google Gemini access
- `MOCK`: Enable mock mode for testing

**Frontend (`frontend/.env.local`):**
- `VITE_WS_BACKEND_URL`: WebSocket endpoint URL
- `VITE_HTTP_BACKEND_URL`: HTTP API endpoint URL

### Configuration Files

| File | Purpose | Key Settings |
|------|---------|--------------|
| `backend/config.py` | Runtime configuration | `NUM_VARIANTS`, feature flags |
| `frontend/vite.config.ts` | Build configuration | Port, proxy, plugins |
| `backend/pyproject.toml` | Dependencies | Python packages, versions |
| `frontend/package.json` | Dependencies | Node packages, scripts |

See **Configuration and Environment** (page 7.3) for complete configuration documentation.

Sources: [README.md:51-95](), [frontend/vite.config.ts:1-33]()

## Common Development Tasks

### Adding a New AI Model

To integrate a new AI model:

1. Create a new streaming function in the LLM abstraction layer
2. Implement the API client for the new model
3. Add the model option in the frontend UI
4. Create model-specific prompt templates
5. Update the WebSocket handler to support the new model

### Adding a New Technology Stack

To add a new technology stack:

1. Update both `frontend/src/lib/stacks.ts` and `backend/prompts/types.py` with the new stack
2. Create system prompts specific to the new stack
3. Add the stack to the frontend dropdown options with appropriate descriptions
4. Test the stack with various screenshots to ensure proper code generation

```mermaid
graph TD
    subgraph "Adding New Stack Process"
        Start["Identify New Stack"] --> FEUpdate["Update frontend/src/lib/stacks.ts:
        1. Add to Stack enum
        2. Add to STACK_DESCRIPTIONS"]
        FEUpdate --> BEUpdate["Update backend/prompts/types.py:
        1. Add to SystemPrompts TypedDict
        2. Add to Stack Literal type"]
        BEUpdate --> CreatePrompt["Create stack-specific prompt template"]
        CreatePrompt --> TestStack["Test with sample screenshots"]
        TestStack --> Iterate["Iterate on prompt template"]
        Iterate -->|Until quality is good| Done["Submit PR"]
    end
```

Sources: [frontend/src/lib/stacks.ts:1-23](), [backend/prompts/types.py:1-22]()

### Project Workflow Diagrams

```mermaid
graph TD
    subgraph "Developer Workflow"
        Clone["Clone Repository"] --> Setup["Setup Environment
        1. Install Node.js & Python
        2. Setup API keys"]
        Setup --> FESetup["Frontend Setup
        yarn install
        yarn dev"]
        Setup --> BESetup["Backend Setup
        poetry install
        poetry shell
        poetry run uvicorn main:app --reload"]
        FESetup --> Dev["Development"]
        BESetup --> Dev
        Dev --> Test["Run Tests
        Frontend: yarn test
        Backend: pytest"]
        Test --> Commit["Commit Changes
        (pre-commit hooks run)"]
        Commit --> PR["Create Pull Request"]
    end
```

Sources: [README.md:41-96](), [frontend/package.json:6-13](), [backend/pyproject.toml:26-28](), [backend/.pre-commit-config.yaml:1-25]()

## Troubleshooting

Common development issues and their solutions:

| Issue | Solution |
|-------|----------|
| Backend setup errors | Check Python version (3.10+) and ensure Poetry is installed correctly |
| OpenAI API errors | Verify API key format and validity in `.env` file |
| Frontend connection errors | Ensure backend is running and VITE_WS_BACKEND_URL is correct |
| UTF-8 errors with .env | On Windows, open the .env file with notepad++ and set encoding to UTF-8 |
| Proxy configuration | Set OPENAI_BASE_URL in backend/.env with a URL that includes "v1" in the path |

Sources: [README.md:91-98]()

## Additional Resources

- [System Architecture](#2): Detailed overview of the system architecture
- [Frontend Architecture](#3): In-depth explanation of the frontend components
- [Backend Architecture](#4): Comprehensive documentation of the backend systems
- [Evaluation System](#5): Guide to the evaluation and comparison tools

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/poetry.lock](backend/poetry.lock)
- [backend/pyproject.toml](backend/pyproject.toml)
- [frontend/package.json](frontend/package.json)
- [frontend/src/lib/stacks.ts](frontend/src/lib/stacks.ts)
- [frontend/vite.config.ts](frontend/vite.config.ts)
- [frontend/yarn.lock](frontend/yarn.lock)

</details>



This document provides detailed instructions for setting up a local development environment for the screenshot-to-code project. It covers installing all necessary dependencies, configuring environment variables, and running both the frontend and backend development servers.

For information about running tests, see [Testing](#7.2). For details about environment variables and configuration options, see [Configuration and Environment](#7.3).

## Overview

The screenshot-to-code project uses a two-tier development setup with independent frontend and backend servers that communicate over HTTP and WebSocket connections. The development environment differs from production in several key ways:

| Aspect | Development | Production |
|--------|-------------|------------|
| Frontend Server | Vite dev server (port 5173) | Static files served via CDN/web server |
| Backend Server | Uvicorn with auto-reload | Uvicorn in production mode |
| Build System | Hot module replacement (HMR) | Optimized production builds |
| API Keys | Local `.env` files or UI settings | Environment variables |
| CORS | Enabled for localhost | Configured for production domain |

## Development Architecture

```mermaid
graph TB
    subgraph "Developer Machine"
        subgraph "Frontend Development"
            Vite["Vite Dev Server<br/>Port 5173<br/>yarn dev"]
            TSC["TypeScript Compiler<br/>vite-plugin-checker"]
            HMR["Hot Module Replacement<br/>React Fast Refresh"]
        end
        
        subgraph "Backend Development"
            Uvicorn["Uvicorn Server<br/>Port 7001<br/>poetry run uvicorn main:app --reload"]
            Poetry["Poetry<br/>Dependency Manager<br/>pyproject.toml"]
            AutoReload["Auto-reload on File Changes<br/>--reload flag"]
        end
        
        subgraph "Configuration"
            FrontendEnv["frontend/.env.local<br/>VITE_WS_BACKEND_URL<br/>VITE_HTTP_BACKEND_URL"]
            BackendEnv["backend/.env<br/>OPENAI_API_KEY<br/>ANTHROPIC_API_KEY"]
        end
        
        Browser["Web Browser<br/>http://localhost:5173"]
    end
    
    Browser -->|"HTTP GET /"| Vite
    Browser -->|"HTTP REST /models, /screenshot"| Uvicorn
    Browser -->|"WebSocket /generate-code"| Uvicorn
    
    Vite -->|"Compiles & Bundles"| TSC
    Vite -->|"Updates without refresh"| HMR
    
    Uvicorn -->|"Reads dependencies"| Poetry
    Uvicorn -->|"Watches *.py files"| AutoReload
    
    FrontendEnv -.->|"Configures backend URLs"| Vite
    BackendEnv -.->|"Provides API keys"| Uvicorn
```

**Sources:** [README.md:38-77](), [frontend/vite.config.ts:1-34](), [backend/pyproject.toml:1-36]()

## Prerequisites

Before beginning the setup, ensure you have the following software installed:

| Tool | Minimum Version | Purpose | Installation Check |
|------|----------------|---------|-------------------|
| Python | 3.10+ | Backend runtime | `python --version` |
| Poetry | Latest | Python dependency management | `poetry --version` |
| Node.js | 14.18.0+ | Frontend runtime | `node --version` |
| Yarn | Latest | Frontend dependency management | `yarn --version` |
| Git | Any recent version | Version control | `git --version` |

### Installing Prerequisites

If any prerequisite is missing:

**Python 3.10+:**
```bash
# macOS (using Homebrew)
brew install python@3.10

# Ubuntu/Debian
sudo apt install python3.10

# Windows
# Download from https://www.python.org/downloads/
```

**Poetry:**
```bash
pip install --upgrade poetry
```

**Node.js & Yarn:**
```bash
# macOS (using Homebrew)
brew install node yarn

# Ubuntu/Debian
curl -fsSL https://deb.nodesource.com/setup_lts.x | sudo -E bash -
sudo apt install -y nodejs
npm install -g yarn

# Windows
# Download Node.js from https://nodejs.org/
# Then: npm install -g yarn
```

**Sources:** [README.md:48](), [backend/pyproject.toml:10](), [frontend/package.json:77-79]()

## Backend Setup

### Installation Process

```mermaid
graph LR
    subgraph "Backend Setup Flow"
        Clone["Clone Repository"] --> CDBackend["cd backend"]
        CDBackend --> CreateEnv["Create .env File"]
        CreateEnv --> AddKeys["Add API Keys<br/>OPENAI_API_KEY<br/>ANTHROPIC_API_KEY"]
        AddKeys --> PoetryInstall["poetry install<br/>Installs dependencies from<br/>pyproject.toml + poetry.lock"]
        PoetryInstall --> PoetryShell["poetry shell<br/>Activates virtual env"]
        PoetryShell --> RunServer["poetry run uvicorn main:app<br/>--reload --port 7001"]
        RunServer --> ServerReady["Server running at<br/>http://localhost:7001"]
    end
```

**Sources:** [README.md:48-57]()

### Step-by-Step Instructions

1. **Navigate to Backend Directory:**
   ```bash
   cd backend
   ```

2. **Create Environment File:**
   ```bash
   echo "OPENAI_API_KEY=sk-your-key" > .env
   echo "ANTHROPIC_API_KEY=your-key" >> .env
   ```

   The backend loads these variables using `python-dotenv`. You can obtain API keys from:
   - OpenAI: https://platform.openai.com/api-keys
   - Anthropic: https://console.anthropic.com/settings/keys

3. **Install Python Dependencies:**
   ```bash
   poetry install
   ```

   This command reads [backend/pyproject.toml:1-36]() and [backend/poetry.lock:1-100+]() to install:
   - Core framework: `fastapi`, `uvicorn`, `websockets`
   - LLM clients: `openai`, `anthropic`, `google-genai`
   - Utilities: `httpx`, `aiohttp`, `beautifulsoup4`, `pillow`, `moviepy`
   - Validation: `pydantic`

4. **Activate Virtual Environment (Optional):**
   ```bash
   poetry shell
   ```
   
   This activates the Poetry-managed virtual environment. Alternatively, prefix all commands with `poetry run`.

5. **Start Development Server:**
   ```bash
   poetry run uvicorn main:app --reload --port 7001
   ```

   | Flag | Purpose |
   |------|---------|
   | `main:app` | Imports the `app` object from `main.py` |
   | `--reload` | Auto-restarts server when Python files change |
   | `--port 7001` | Binds to port 7001 (required for frontend connection) |

6. **Verify Backend is Running:**
   
   You should see output similar to:
   ```
   INFO:     Uvicorn running on http://127.0.0.1:7001 (Press CTRL+C to quit)
   INFO:     Started reloader process [12345] using WatchFiles
   INFO:     Started server process [12346]
   INFO:     Waiting for application startup.
   INFO:     Application startup complete.
   ```

**Sources:** [README.md:48-77](), [backend/pyproject.toml:9-27]()

### Mock Mode (Optional)

For development without consuming API credits, run the backend in mock mode:

```bash
MOCK=true poetry run uvicorn main:app --reload --port 7001
```

This streams pre-recorded responses instead of calling actual LLM APIs, useful for:
- Testing frontend UI changes
- Debugging WebSocket communication
- Developing without API keys

**Sources:** [README.md:74-77]()

## Frontend Setup

### Installation Process

```mermaid
graph LR
    subgraph "Frontend Setup Flow"
        CDFrontend["cd frontend"] --> YarnInstall["yarn<br/>Installs dependencies from<br/>package.json + yarn.lock"]
        YarnInstall --> CheckEnv["(Optional) Create<br/>frontend/.env.local"]
        CheckEnv --> ConfigureURLs["Set VITE_WS_BACKEND_URL<br/>Set VITE_HTTP_BACKEND_URL"]
        ConfigureURLs --> YarnDev["yarn dev<br/>Starts Vite dev server"]
        YarnDev --> ViteReady["Vite server at<br/>http://localhost:5173"]
    end
```

**Sources:** [README.md:61-69]()

### Step-by-Step Instructions

1. **Navigate to Frontend Directory:**
   ```bash
   cd frontend
   ```

2. **Install Node.js Dependencies:**
   ```bash
   yarn
   ```

   This reads [frontend/package.json:1-81]() and [frontend/yarn.lock:1-100+]() to install:
   - Core framework: `react@18.2.0`, `react-dom@18.2.0`
   - Build tool: `vite@4.4.5`
   - State management: `zustand@4.5.2`
   - UI components: `@radix-ui/*` packages
   - Code editor: `codemirror@6.0.1`, `@codemirror/lang-html@6.4.6`
   - Styling: `tailwindcss@3.3.5`
   - TypeScript: `typescript@5.0.2`

3. **Configure Backend URLs (Optional):**

   If your backend runs on a different host or port, create `frontend/.env.local`:
   ```bash
   VITE_HTTP_BACKEND_URL=http://localhost:7001
   VITE_WS_BACKEND_URL=ws://localhost:7001
   ```

   The Vite configuration at [frontend/vite.config.ts:8-9]() loads these environment variables. If not set, the frontend defaults to connecting to `localhost:7001`.

4. **Start Development Server:**
   ```bash
   yarn dev
   ```

   This executes the `dev` script from [frontend/package.json:7](), which runs `vite`. The Vite dev server:
   - Compiles TypeScript to JavaScript on-demand
   - Enables Hot Module Replacement (HMR) for instant updates
   - Runs TypeScript type-checking via `vite-plugin-checker` (see [frontend/vite.config.ts:14-16]())
   - Serves the application at `http://localhost:5173`

5. **Verify Frontend is Running:**
   
   Terminal output should show:
   ```
   VITE v4.4.5  ready in 1234 ms
   
   ➜  Local:   http://localhost:5173/
   ➜  Network: use --host to expose
   ➜  press h to show help
   ```

6. **Open Application:**
   
   Navigate to http://localhost:5173 in your browser. The application should load and display the main interface.

**Sources:** [README.md:61-69](), [frontend/package.json:1-81](), [frontend/vite.config.ts:1-34]()

### Vite Configuration Details

The [frontend/vite.config.ts:10-32]() file configures:

| Configuration | Purpose |
|---------------|---------|
| `base: ""` | Sets the base public path (empty for root) |
| `plugins: [react()]` | Enables React Fast Refresh for HMR |
| `plugins: [checker({ typescript: true })]` | Runs TypeScript type-checking in parallel |
| `plugins: [createHtmlPlugin()]` | Injects environment-specific HTML (analytics for production) |
| `resolve.alias: { "@": "./src" }` | Allows imports like `import { ... } from "@/lib/utils"` |

**Sources:** [frontend/vite.config.ts:1-34]()

## Docker Setup (Alternative)

For a simplified setup without installing dependencies manually, use Docker:

```mermaid
graph TB
    subgraph "Docker Setup Flow"
        CreateEnv["Create .env in root<br/>OPENAI_API_KEY=sk-..."]
        CreateEnv --> DockerCompose["docker-compose up -d --build"]
        DockerCompose --> BuildFrontend["Builds frontend container<br/>Node.js + dependencies<br/>Runs: yarn && yarn build"]
        DockerCompose --> BuildBackend["Builds backend container<br/>Python + Poetry<br/>Runs: poetry install"]
        BuildFrontend --> ServeFrontend["Nginx serves static files<br/>Port 5173"]
        BuildBackend --> ServeBackend["Uvicorn serves API<br/>Port 7001"]
        ServeFrontend --> Access["Access at http://localhost:5173"]
        ServeBackend --> Access
    end
```

**Sources:** [README.md:79-88]()

### Docker Instructions

1. **Create Root Environment File:**
   ```bash
   echo "OPENAI_API_KEY=sk-your-key" > .env
   ```

2. **Start Docker Containers:**
   ```bash
   docker-compose up -d --build
   ```

   This builds and starts both containers in detached mode.

3. **Access Application:**
   
   Navigate to http://localhost:5173

**Limitations:**
- File changes do **not** trigger rebuilds automatically
- Not suitable for active development (use manual setup instead)
- Useful for testing production-like builds locally

**Sources:** [README.md:79-88]()

## Development Workflow

### Typical Development Session

```mermaid
graph TB
    subgraph "Daily Development Flow"
        Start["Start Development Session"] --> CheckUpdates["git pull<br/>Check for updates"]
        CheckUpdates --> UpdateDeps{"Dependencies<br/>changed?"}
        UpdateDeps -->|Yes - Backend| PoetryInstall["cd backend<br/>poetry install"]
        UpdateDeps -->|Yes - Frontend| YarnInstall["cd frontend<br/>yarn"]
        UpdateDeps -->|No| StartServers["Start Both Servers"]
        PoetryInstall --> StartServers
        YarnInstall --> StartServers
        
        StartServers --> BackendTerminal["Terminal 1:<br/>cd backend<br/>poetry run uvicorn main:app --reload --port 7001"]
        StartServers --> FrontendTerminal["Terminal 2:<br/>cd frontend<br/>yarn dev"]
        
        BackendTerminal --> Develop["Develop & Test"]
        FrontendTerminal --> Develop
        
        Develop --> AutoReload{"File changed?"}
        AutoReload -->|Backend .py| ReloadBackend["Uvicorn auto-reloads"]
        AutoReload -->|Frontend .tsx/.ts| HMR["Vite HMR updates browser"]
        ReloadBackend --> Develop
        HMR --> Develop
    end
```

**Sources:** [README.md:48-69]()

### Available Scripts

**Backend Scripts:**

From `backend/` directory:
```bash
# Start development server
poetry run uvicorn main:app --reload --port 7001

# Start in mock mode
MOCK=true poetry run uvicorn main:app --reload --port 7001

# Run tests
poetry run pytest

# Type checking
poetry run pyright

# Update dependencies
poetry update
```

**Frontend Scripts:**

From `frontend/` directory (see [frontend/package.json:6-13]()):

| Script | Command | Purpose |
|--------|---------|---------|
| `yarn dev` | `vite` | Start dev server with HMR |
| `yarn build` | `tsc && vite build` | Type-check and build for production |
| `yarn preview` | `vite preview` | Preview production build locally |
| `yarn lint` | `eslint . --ext ts,tsx` | Run ESLint on TypeScript files |
| `yarn test` | `jest` | Run Jest unit tests |

**Sources:** [frontend/package.json:6-13](), [backend/pyproject.toml:28-31]()

## Build Tools and Configuration

### Frontend Build System

The frontend uses Vite as its build tool, configured in [frontend/vite.config.ts:1-34]():

```mermaid
graph LR
    subgraph "Vite Build Pipeline"
        Entry["src/main.tsx<br/>Application entry point"] --> Plugins["Vite Plugins"]
        
        Plugins --> React["@vitejs/plugin-react<br/>JSX/TSX transformation<br/>React Fast Refresh"]
        Plugins --> Checker["vite-plugin-checker<br/>TypeScript validation<br/>Parallel type-checking"]
        Plugins --> HTML["vite-plugin-html<br/>HTML injection<br/>Analytics in production"]
        
        React --> Optimize["Optimization"]
        Checker --> Optimize
        HTML --> Optimize
        
        Optimize --> Bundle["Bundle Output<br/>dist/"]
        Optimize --> Chunks["Code Splitting<br/>Lazy loading"]
        Optimize --> TreeShake["Tree Shaking<br/>Dead code elimination"]
    end
```

**Key Features:**
- **TypeScript Compilation:** Handled by `esbuild` (very fast)
- **Path Aliases:** `@/` maps to `src/` ([frontend/vite.config.ts:28-30]())
- **Hot Module Replacement:** Updates components without full page reload
- **Development Mode:** Serves unbundled modules for faster startup
- **Production Mode:** Minifies and optimizes for deployment

**Sources:** [frontend/vite.config.ts:1-34](), [frontend/package.json:9-10]()

### Backend Dependency Management

The backend uses Poetry for dependency management:

```mermaid
graph TB
    subgraph "Poetry Dependency Resolution"
        PyProject["pyproject.toml<br/>Declares dependencies<br/>with version constraints"] --> PoetryLock["poetry.lock<br/>Pinned versions<br/>Dependency tree"]
        
        PoetryLock --> VirtualEnv["Virtual Environment<br/>.venv/<br/>Isolated Python packages"]
        
        PyProject --> MainDeps["Main Dependencies<br/>fastapi, uvicorn<br/>openai, anthropic<br/>httpx, aiohttp"]
        PyProject --> DevDeps["Dev Dependencies<br/>pytest, pytest-asyncio<br/>pyright"]
        
        MainDeps --> VirtualEnv
        DevDeps --> VirtualEnv
    end
```

**Key Files:**
- [backend/pyproject.toml:9-27](): Declares all dependencies with version ranges
- [backend/poetry.lock:1-100+](): Contains exact versions and hashes for reproducible installs
- `backend/.venv/`: Virtual environment directory (auto-created by Poetry)

**Common Commands:**
```bash
# Install dependencies
poetry install

# Add new dependency
poetry add package-name

# Add dev dependency
poetry add --group dev package-name

# Update all dependencies
poetry update

# Show installed packages
poetry show

# Check for security vulnerabilities
poetry check
```

**Sources:** [backend/pyproject.toml:1-36](), [README.md:48-54]()

## Environment Variables Reference

### Backend Environment Variables

Create `backend/.env` with the following variables:

| Variable | Required | Purpose | Example |
|----------|----------|---------|---------|
| `OPENAI_API_KEY` | Yes* | OpenAI API authentication | `sk-proj-...` |
| `ANTHROPIC_API_KEY` | Yes* | Anthropic API authentication | `sk-ant-...` |
| `GOOGLE_API_KEY` | No | Google GenAI authentication | `AIza...` |
| `OPENAI_BASE_URL` | No | Custom OpenAI endpoint (for proxies) | `https://proxy.com/v1` |
| `MOCK` | No | Enable mock mode (true/false) | `true` |

*At least one LLM provider API key is required unless running in mock mode.

**Sources:** [README.md:52-53](), [README.md:94]()

### Frontend Environment Variables

Create `frontend/.env.local` if you need to override defaults:

| Variable | Default | Purpose |
|----------|---------|---------|
| `VITE_HTTP_BACKEND_URL` | `http://localhost:7001` | Backend REST API endpoint |
| `VITE_WS_BACKEND_URL` | `ws://localhost:7001` | Backend WebSocket endpoint |
| `VITE_IS_DEPLOYED` | Not set | Enables production features (analytics) |

**Note:** All Vite environment variables must be prefixed with `VITE_` to be exposed to the client-side code.

**Sources:** [README.md:71](), [README.md:95](), [frontend/vite.config.ts:20]()

## Troubleshooting

### Common Issues

**Issue: "Poetry command not found"**
```bash
# Solution: Install Poetry
pip install --upgrade poetry
# Or use the official installer:
curl -sSL https://install.python-poetry.org | python3 -
```

**Issue: "Yarn command not found"**
```bash
# Solution: Install Yarn
npm install -g yarn
```

**Issue: Backend fails with "No module named 'fastapi'"**
```bash
# Solution: Install dependencies in virtual environment
cd backend
poetry install
poetry run uvicorn main:app --reload --port 7001
```

**Issue: Frontend can't connect to backend**
- Verify backend is running on port 7001
- Check `frontend/.env.local` has correct URLs
- Ensure no firewall is blocking localhost connections
- Check browser console for CORS errors

**Issue: "Port 7001 already in use"**
```bash
# Solution: Find and kill the process
# macOS/Linux:
lsof -ti:7001 | xargs kill -9
# Windows:
netstat -ano | findstr :7001
taskkill /PID <process_id> /F
```

**Issue: Vite builds are slow**
```bash
# Solution: Clear Vite cache
cd frontend
rm -rf node_modules/.vite
yarn dev
```

**Sources:** [README.md:90-96]()

## Next Steps

After completing the development setup:

1. **Verify the setup** by uploading a test image through the UI
2. **Review the testing guide** at [Testing](#7.2) to understand the test suite
3. **Explore configuration options** at [Configuration and Environment](#7.3)
4. **Understand the architecture** by reviewing:
   - [System Architecture](#3)
   - [Frontend Architecture](#4)
   - [Backend Architecture](#5)

**Sources:** [README.md:1-114]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/run_evals.py](backend/run_evals.py)
- [design-docs/variant-system.md](design-docs/variant-system.md)
- [frontend/package.json](frontend/package.json)
- [frontend/src/lib/models.ts](frontend/src/lib/models.ts)
- [frontend/src/tests/qa.test.ts](frontend/src/tests/qa.test.ts)
- [frontend/vite.config.ts](frontend/vite.config.ts)
- [frontend/yarn.lock](frontend/yarn.lock)

</details>



This document describes the testing infrastructure and approaches used in the Screenshot-to-Code project. It covers both frontend and backend testing methodologies, focusing on how to run existing tests and write new ones.

## Overview

Screenshot-to-Code uses a multi-layered testing approach to ensure functionality and reliability:

| Test Type | Purpose | Tools | Location |
|-----------|---------|-------|----------|
| End-to-End Tests | Verify complete application workflows | Puppeteer | `frontend/src/tests/qa.test.ts` |
| Type Checking (Frontend) | Catch type errors | TypeScript | Throughout frontend code |
| Type Checking (Backend) | Catch type errors | Pyright | Throughout backend code |
| Unit Tests (Backend) | Test individual components | pytest | Backend tests directory |

### Testing Architecture Diagram

```mermaid
graph TD
    subgraph "Frontend Testing"
        E2E["E2E Tests (qa.test.ts)"]
        Fixtures["Test Fixtures"]
        JestConfig["Jest Configuration"]
        SetupTests["Test Setup"]
    end
    
    subgraph "Backend Testing"
        PyTest["Python Tests (pytest)"]
        PyRight["Type Checking (pyright)"]
    end
    
    E2E -->|"uses"| Fixtures
    JestConfig -->|"configures"| E2E
    SetupTests -->|"prepares"| E2E
    
    subgraph "Application"
        FrontendApp["Frontend App"]
        BackendAPI["Backend API"]
    end
    
    E2E -->|"tests"| FrontendApp
    FrontendApp -->|"calls"| BackendAPI
    PyTest -->|"tests"| BackendAPI
    PyRight -->|"validates"| BackendAPI
```

Sources: [frontend/src/tests/qa.test.ts:1-276](), [frontend/jest.config.js:1-10](), [frontend/src/setupTests.ts:1-4](), [backend/README.md:1-8]()

## Frontend End-to-End Testing

The project uses Puppeteer for end-to-end testing, which automates browser interactions to verify the complete application workflow.

### Test Configuration

End-to-end tests are configured in `jest.config.js` with the following settings:

- Uses `ts-jest` preset for TypeScript support
- Sets test environment to `node`
- Configures a longer timeout (30 seconds) for API calls
- Loads environment variables from `.env.jest`

Sources: [frontend/jest.config.js:1-10](), [frontend/src/setupTests.ts:1-4]()

### Test Case Structure

The E2E tests in `qa.test.ts` are organized into three main categories:

1. **Creation tests**: Generate code from screenshots and URLs
2. **Update tests**: Modify the generated code through edit instructions
3. **Import tests**: Start from existing code and make modifications

Each test runs against different combinations of AI models (like GPT-4o, Claude) and technology stacks (HTML+Tailwind, React, etc.).

```mermaid
graph TD
    describe["describe('e2e tests')"] --> modelLoop["forEach(model)"]
    modelLoop --> stackLoop["forEach(stack)"]
    
    stackLoop --> createTest["it('Create for : model & stack')"]
    stackLoop --> urlTest["it('Create from URL for : model & stack')"]
    
    modelLoop --> updateTest["it('update: model')"]
    modelLoop --> importTest["it('Start from code: model')"]
    
    createTest -->|"uses"| App["App Helper Class"]
    urlTest -->|"uses"| App
    updateTest -->|"uses"| App
    importTest -->|"uses"| App
    
    App -->|"interacts with"| Browser["Puppeteer Browser"]
```

Sources: [frontend/src/tests/qa.test.ts:15-143]()

### App Helper Class

The E2E tests rely on a helper class called `App` which abstracts common test operations:

```mermaid
classDiagram
    class App {
        -page: Page
        -stack: string
        -model: string
        -screenshotPathPrefix: string
        +init()
        +setupLocalStorage()
        +uploadImage(screenshotPath)
        +generateFromUrl(url)
        +edit(instruction, version)
        +clickVersion(version)
        +regenerate()
        +importFromCode()
        -_screenshot(step)
        -_waitUntilVersionIsReady(version)
    }
```

Key methods include:

- `uploadImage()`: Uploads a screenshot and waits for code generation
- `generateFromUrl()`: Enters a URL and captures the resulting page
- `edit()`: Applies edit instructions to update the generated code
- `clickVersion()`: Switches between different versions of the code
- `regenerate()`: Triggers code regeneration
- `_screenshot()`: Takes screenshots at various steps (for debugging)

Sources: [frontend/src/tests/qa.test.ts:146-276]()

### Test Execution Flow

This diagram shows the sequence of operations during a typical test execution:

```mermaid
sequenceDiagram
    participant Test as "Test Case"
    participant App as "App Helper"
    participant Browser as "Puppeteer Browser"
    participant Frontend as "Application Frontend"
    participant Backend as "Backend API"
    
    Test->>App: Create App instance
    App->>Browser: Launch browser
    Browser->>Frontend: Navigate to application
    App->>Frontend: Configure local storage
    
    Test->>App: Call uploadImage()
    App->>Frontend: Upload screenshot
    Frontend->>Backend: Request code generation
    Backend->>Frontend: Stream code response
    App->>Browser: Wait for "v1" to appear
    App->>Browser: Take screenshot
    
    Test->>App: Call edit() with instruction
    App->>Frontend: Enter edit instruction
    App->>Frontend: Click update button
    Frontend->>Backend: Send update request
    Backend->>Frontend: Stream updated code
    App->>Browser: Wait for new version
    App->>Browser: Take screenshot
```

Sources: [frontend/src/tests/qa.test.ts:202-259]()

### Test Fixtures

The E2E tests use the following fixtures:

| Fixture | Purpose | Used In |
|---------|---------|---------|
| `simple_button.png` | Simple UI with a button | Update and regeneration tests |
| `simple_ui_with_image.png` | UI with text and images | Image handling tests |

Test results (screenshots) are saved to the `frontend/src/tests/results/` directory, which is excluded from version control in `.gitignore`.

Sources: [frontend/src/tests/fixtures/simple_button.png](), [frontend/src/tests/fixtures/simple_ui_with_image.png](), [frontend/src/tests/qa.test.ts:8-10](), [frontend/.gitignore:28-30]()

## Backend Testing

### Unit Testing

The backend uses Python's pytest framework for testing. You can run the tests with:

```bash
poetry run pytest
```

### Type Checking

Type checking on the backend is done using Pyright:

```bash
poetry run pyright
```

The `pyrightconfig.json` file configures which files to exclude from type checking:

```json
{
  "exclude": ["image_generation.py"]
}
```

Sources: [backend/README.md:1-8](), [backend/pyrightconfig.json:1-4]()

## Running Tests

### Running Frontend Tests

To run the E2E tests:

1. Ensure the frontend development server is running (`npm run dev`)
2. Create an `.env.jest` file with required environment variables (example below)
3. Run the tests with `npm test` or `npx jest qa.test.ts`

Example `.env.jest` file:
```
TEST_ROOT_PATH=src/tests
TEST_SCREENSHOTONE_API_KEY=your_api_key_here
```

### Running Backend Tests

Run backend tests using:

```bash
cd backend
poetry run pytest
```

Run type checking with:

```bash
poetry run pyright
```

Sources: [backend/README.md:1-8](), [frontend/src/setupTests.ts:1-4]()

## Writing New Tests

### Adding E2E Tests

To add a new E2E test:

1. Identify the workflow you want to test
2. Add a new test case to `qa.test.ts` using the Puppeteer and App helper
3. Follow the pattern of existing tests:
   - Create an App instance with appropriate parameters
   - Initialize the app
   - Perform actions (upload image, generate from URL, edit)
   - Allow time for operations to complete (use timeouts as needed)

Example:

```typescript
it(`Test specific feature`, async () => {
  const app = new App(page, "html_tailwind", model, `feature_test`);
  await app.init();
  
  // Test specific actions
  await app.uploadImage(TEST_IMAGE);
  await app.edit("make specific change", "v2");
  
  // Add assertions if needed
}, 60 * 1000); // Timeout in milliseconds
```

### Adding Test Fixtures

To add a new test fixture:

1. Add the image or file to `frontend/src/tests/fixtures/`
2. Define a constant at the top of `qa.test.ts` referencing the fixture
3. Use the fixture in your tests

Sources: [frontend/src/tests/qa.test.ts:15-143]()

## Best Practices

1. **Use the App helper class** for all browser interactions to maintain consistency
2. **Take screenshots** at key points in the test for debugging failures
3. **Set appropriate timeouts** for tests that involve API calls or model generation
4. **Keep fixtures small** but representative of real-world usage
5. **Add clear test names** that describe what is being tested

By following these patterns, you can ensure that the testing suite remains maintainable as the application evolves.

Sources: [frontend/src/tests/qa.test.ts:146-276]()

---

# Page: Configuration and Environment

# Configuration and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/config.py](backend/config.py)
- [backend/evals/core.py](backend/evals/core.py)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/components/ui/tabs.tsx](frontend/src/components/ui/tabs.tsx)
- [frontend/src/types.ts](frontend/src/types.ts)

</details>



This document covers the configuration and environment variable system used throughout the screenshot-to-code application. It explains how backend services are configured via environment variables, how frontend settings are persisted and managed, and how configuration data flows between layers.

For information about setting up the development environment and installing dependencies, see [Development Setup](#7.1). For details on testing configuration, see [Testing](#7.2).

---

## Backend Environment Variables

The backend relies on environment variables for all external service configuration, feature flags, and debug settings. These are read at application startup via the `config.py` module.

### LLM Provider API Keys

```mermaid
graph TB
    EnvVars["Environment Variables"]
    ConfigModule["config.py"]
    
    subgraph "API Key Variables"
        OpenAI["OPENAI_API_KEY"]
        Anthropic["ANTHROPIC_API_KEY"]
        Gemini["GEMINI_API_KEY"]
        OpenAIBase["OPENAI_BASE_URL"]
    end
    
    subgraph "Backend Usage"
        EvalCore["evals/core.py"]
        StreamOpenAI["stream_openai_response()"]
        StreamClaude["stream_claude_response()"]
        StreamGemini["stream_gemini_response()"]
    end
    
    EnvVars --> ConfigModule
    ConfigModule --> OpenAI
    ConfigModule --> Anthropic
    ConfigModule --> Gemini
    ConfigModule --> OpenAIBase
    
    OpenAI --> EvalCore
    Anthropic --> EvalCore
    Gemini --> EvalCore
    OpenAIBase --> EvalCore
    
    EvalCore --> StreamOpenAI
    EvalCore --> StreamClaude
    EvalCore --> StreamGemini
```

**API Key Configuration Variables**

| Environment Variable | Purpose | Required | Example |
|---------------------|---------|----------|---------|
| `OPENAI_API_KEY` | OpenAI API authentication | For OpenAI models | `sk-...` |
| `ANTHROPIC_API_KEY` | Anthropic API authentication | For Claude models | `sk-ant-...` |
| `GEMINI_API_KEY` | Google GenAI authentication | For Gemini models | `AI...` |
| `OPENAI_BASE_URL` | Custom OpenAI endpoint | Optional | `https://custom.api/v1` |
| `REPLICATE_API_KEY` | Replicate image generation | Optional | `r8_...` |

The backend validates API key presence at code generation time. If a user selects a model whose provider API key is not configured, an exception is raised [backend/evals/core.py:26-27](), [backend/evals/core.py:36-37](), [backend/evals/core.py:46-47]().

**Sources:** [backend/config.py:9-15](), [backend/evals/core.py:1](), [backend/evals/core.py:25-57]()

### Debug and Development Configuration

```mermaid
graph LR
    subgraph "Debug Environment Variables"
        Mock["MOCK"]
        DebugEnabled["IS_DEBUG_ENABLED"]
        DebugDir["DEBUG_DIR"]
    end
    
    subgraph "config.py Constants"
        MockFlag["SHOULD_MOCK_AI_RESPONSE<br/>bool"]
        DebugFlag["IS_DEBUG_ENABLED<br/>bool"]
        DirPath["DEBUG_DIR<br/>string"]
    end
    
    subgraph "Backend Behavior"
        MockResponse["Mock Response Stage<br/>Skip LLM calls"]
        DebugOutput["Debug File Output<br/>Save intermediates"]
    end
    
    Mock -->|"bool()"| MockFlag
    DebugEnabled -->|"bool()"| DebugFlag
    DebugDir --> DirPath
    
    MockFlag --> MockResponse
    DebugFlag --> DebugOutput
    DirPath --> DebugOutput
```

**Debug Configuration Variables**

| Environment Variable | Purpose | Type | Default |
|---------------------|---------|------|---------|
| `MOCK` | Enable mock AI responses | boolean | `False` |
| `IS_DEBUG_ENABLED` | Enable debug logging/output | boolean | `False` |
| `DEBUG_DIR` | Directory for debug artifacts | string | `""` |

The `MOCK` environment variable is particularly useful during development to test the code generation pipeline without consuming LLM API credits. When enabled, the backend streams a predefined mock response instead of calling external LLM APIs [backend/config.py:19]().

**Sources:** [backend/config.py:18-21]()

### Feature Flags and Deployment Configuration

```mermaid
graph TB
    subgraph "Environment Configuration"
        IsProdEnv["IS_PROD env var"]
        NumVariants["NUM_VARIANTS"]
    end
    
    subgraph "config.py Constants"
        IsProdFlag["IS_PROD<br/>Feature flag"]
        VariantCount["NUM_VARIANTS = 4<br/>Max parallel variants"]
    end
    
    subgraph "Runtime Behavior"
        FeatureGating["Feature Gating<br/>Enable/disable features"]
        ParallelGen["Parallel Generation<br/>Concurrent model calls"]
    end
    
    IsProdEnv --> IsProdFlag
    NumVariants --> VariantCount
    
    IsProdFlag --> FeatureGating
    VariantCount --> ParallelGen
```

**Deployment Configuration Variables**

| Environment Variable | Purpose | Type | Default |
|---------------------|---------|------|---------|
| `IS_PROD` | Production environment flag | boolean | `False` |
| `NUM_VARIANTS` | Maximum variant count | integer | `4` |

The `IS_PROD` flag controls feature availability between hosted and self-hosted deployments. The `NUM_VARIANTS` constant determines the maximum number of parallel code variants generated [backend/config.py:6](), though the actual number used may be lower based on runtime conditions.

**Sources:** [backend/config.py:6](), [backend/config.py:25]()

---

## Frontend Settings Architecture

The frontend manages user preferences and configuration through a strongly-typed `Settings` interface that persists to browser LocalStorage. This provides a seamless user experience across sessions without requiring backend state management.

### Settings Interface Structure

```mermaid
classDiagram
    class Settings {
        +openAiApiKey: string | null
        +openAiBaseURL: string | null
        +screenshotOneApiKey: string | null
        +anthropicApiKey: string | null
        +isImageGenerationEnabled: boolean
        +editorTheme: EditorTheme
        +generatedCodeConfig: Stack
        +codeGenerationModel: CodeGenerationModel
        +isTermOfServiceAccepted: boolean
    }
    
    class EditorTheme {
        <<enumeration>>
        ESPRESSO
        COBALT
    }
    
    class Stack {
        <<enumeration>>
        HTML_TAILWIND
        HTML_CSS
        REACT_TAILWIND
        VUE_TAILWIND
        BOOTSTRAP
        IONIC_TAILWIND
        SVG
    }
    
    class CodeGenerationModel {
        <<enumeration>>
        CLAUDE_4_5_SONNET_2025_09_29
        GPT_4O
        GPT_4_TURBO
        GEMINI_2_0_FLASH
    }
    
    Settings --> EditorTheme
    Settings --> Stack
    Settings --> CodeGenerationModel
```

The `Settings` interface is defined in [frontend/src/types.ts:9-20]() and contains all user-configurable options. Each setting has a specific purpose:

**API Authentication Settings**
- `openAiApiKey`: OpenAI API key for GPT models
- `openAiBaseURL`: Optional custom OpenAI-compatible endpoint
- `anthropicApiKey`: Anthropic API key for Claude models
- `screenshotOneApiKey`: ScreenshotOne service key for URL capture

**Generation Configuration**
- `generatedCodeConfig`: Target output stack (HTML, React, Vue, etc.)
- `codeGenerationModel`: Selected LLM model for generation
- `isImageGenerationEnabled`: Toggle for optional image generation features

**UI Preferences**
- `editorTheme`: Code editor color scheme (Espresso or Cobalt)
- `isTermOfServiceAccepted`: Cloud-only flag for terms acceptance

**Sources:** [frontend/src/types.ts:4-20]()

### Persistence Mechanism

```mermaid
sequenceDiagram
    participant AppComponent as "App Component"
    participant usePersistedState as "usePersistedState Hook"
    participant LocalStorage as "Browser LocalStorage"
    participant SettingsDialog as "SettingsDialog Component"
    
    Note over AppComponent,LocalStorage: Initialization
    AppComponent->>usePersistedState: Initialize with defaults
    usePersistedState->>LocalStorage: Read("setting")
    LocalStorage-->>usePersistedState: Existing settings or null
    usePersistedState-->>AppComponent: Current settings state
    
    Note over AppComponent,LocalStorage: User Updates Setting
    SettingsDialog->>AppComponent: setSettings(newSettings)
    AppComponent->>usePersistedState: Update state
    usePersistedState->>LocalStorage: Write("setting", newSettings)
    usePersistedState-->>AppComponent: Updated settings
```

Settings persistence is handled by the `usePersistedState` hook [frontend/src/App.tsx:66-80](), which synchronizes state between React and LocalStorage. The hook is initialized with default values:

```typescript
const [settings, setSettings] = usePersistedState<Settings>(
  {
    openAiApiKey: null,
    openAiBaseURL: null,
    anthropicApiKey: null,
    screenshotOneApiKey: null,
    isImageGenerationEnabled: true,
    editorTheme: EditorTheme.COBALT,
    generatedCodeConfig: Stack.HTML_TAILWIND,
    codeGenerationModel: CodeGenerationModel.CLAUDE_4_5_SONNET_2025_09_29,
    isTermOfServiceAccepted: false,
  },
  "setting" // LocalStorage key
);
```

The hook automatically persists changes to LocalStorage whenever `setSettings` is called. This ensures settings survive page refreshes and browser restarts.

**Backward Compatibility:** The application handles cases where new settings keys are added after users have already saved preferences. If a setting key is missing, it's populated with the default value [frontend/src/App.tsx:94-101]().

**Sources:** [frontend/src/App.tsx:66-80](), [frontend/src/App.tsx:94-101](), [frontend/src/hooks/usePersistedState.ts]()

---

## Configuration Flow: Frontend to Backend

When code generation is initiated, frontend settings are merged with generation parameters and transmitted to the backend via WebSocket.

```mermaid
sequenceDiagram
    participant User
    participant App as "App.tsx<br/>doGenerateCode()"
    participant GenerateCode as "generateCode()<br/>WebSocket Client"
    participant Backend as "Backend Pipeline"
    
    User->>App: Trigger generation
    Note over App: Merge settings with params
    App->>App: updatedParams = {...params, ...settings}
    
    Note over App,GenerateCode: Settings included in WebSocket message
    App->>GenerateCode: generateCode(wsRef, updatedParams, callbacks)
    GenerateCode->>Backend: WebSocket message with merged config
    
    Note over Backend: Extract configuration
    Backend->>Backend: Extract openAiApiKey
    Backend->>Backend: Extract anthropicApiKey
    Backend->>Backend: Extract generatedCodeConfig (stack)
    Backend->>Backend: Extract codeGenerationModel
    Backend->>Backend: Extract isImageGenerationEnabled
    
    Backend-->>GenerateCode: Stream generated code
    GenerateCode-->>App: onChange callbacks
    App-->>User: Display results
```

The configuration merge happens in `doGenerateCode()` [frontend/src/App.tsx:178]():

```typescript
// Merge settings with params
const updatedParams = { ...params, ...settings };
```

This produces a `FullGenerationSettings` object [frontend/src/types.ts:47]() that combines `CodeGenerationParams` with all `Settings` fields. The merged configuration is then passed to the WebSocket client, which transmits it to the backend.

**Backend Configuration Extraction:** The backend's parameter extraction middleware validates and extracts configuration values from the WebSocket message, including:
- API keys for the selected LLM provider
- Target stack for code generation
- Model selection for generation
- Optional feature flags

**Sources:** [frontend/src/App.tsx:170-238](), [frontend/src/types.ts:39-47]()

---

## API Key Management

API keys can be configured in two locations depending on deployment mode:

### Self-Hosted Deployment

For self-hosted instances, API keys are typically configured as backend environment variables:

```bash
export OPENAI_API_KEY="sk-..."
export ANTHROPIC_API_KEY="sk-ant-..."
export GEMINI_API_KEY="AI..."
```

This approach centralizes key management and avoids exposing keys in the browser.

### Cloud-Hosted Deployment

The cloud-hosted version (`IS_RUNNING_ON_CLOUD` constant [frontend/src/App.tsx:5]()) allows users to provide their own API keys through the frontend Settings Dialog. This enables:
- Users to bring their own API keys
- No backend key storage required
- Direct billing to user accounts

When the frontend detects missing API keys in cloud mode, it displays an onboarding note prompting key configuration [frontend/src/App.tsx:390]().

### API Key Precedence

```mermaid
graph TB
    CloudMode{IS_RUNNING_ON_CLOUD?}
    
    CloudMode -->|Yes| FrontendKeys["Frontend Settings<br/>User provides keys"]
    CloudMode -->|No| BackendKeys["Backend Environment<br/>Admin provides keys"]
    
    FrontendKeys --> Transmission["Transmitted via WebSocket<br/>in request params"]
    BackendKeys --> ConfigModule["Read from config.py<br/>at startup"]
    
    Transmission --> BackendValidation["Backend Validation<br/>Check key presence"]
    ConfigModule --> BackendValidation
    
    BackendValidation --> LLMCall["LLM API Call<br/>Use appropriate key"]
```

The backend always validates that the required API key is present before making LLM calls. If the key is missing, an exception is raised with a clear error message [backend/evals/core.py:26-27](), [backend/evals/core.py:36-37](), [backend/evals/core.py:46-47]().

**Sources:** [frontend/src/App.tsx:5](), [frontend/src/App.tsx:390](), [backend/evals/core.py:25-57]()

---

## Debug and Development Modes

The application provides several debug mechanisms to aid development and troubleshooting.

### Mock Response Mode

Setting `MOCK=True` enables mock response mode, which bypasses all LLM API calls and streams a predefined response. This is useful for:
- Testing the UI without API costs
- Debugging the WebSocket streaming mechanism
- Verifying the pipeline without external dependencies

```bash
export MOCK=True
```

The mock mode flag is read from the environment [backend/config.py:19]() and controls branching in the code generation middleware.

### Debug Directory Output

When debug mode is enabled, intermediate artifacts can be saved to a specified directory:

```bash
export IS_DEBUG_ENABLED=True
export DEBUG_DIR="/path/to/debug/output"
```

This allows inspection of:
- Assembled prompts before LLM calls
- Raw LLM responses
- Processing intermediates
- Error diagnostics

**Sources:** [backend/config.py:18-21]()

### Browser Tab Indicator

The frontend provides visual feedback during code generation by modifying the browser tab's favicon and title [frontend/src/App.tsx:89]():

```typescript
useBrowserTabIndicator(appState === AppState.CODING);
```

This hook changes the tab appearance when `AppState` transitions to `CODING`, providing ambient awareness of generation progress even when the tab is not focused.

**Sources:** [frontend/src/App.tsx:89](), [frontend/src/hooks/useBrowserTabIndicator.ts]()

---

## Feature Flags

The application uses feature flags to control functionality availability across deployment environments.

### Cloud vs Local Feature Flag

```mermaid
graph LR
    subgraph "Frontend Constant"
        CloudFlag["IS_RUNNING_ON_CLOUD<br/>frontend/src/config"]
    end
    
    subgraph "Conditional Features"
        PicoBadge["PicoBadge Display<br/>Branding"]
        TOSDialog["Terms of Service Dialog<br/>Legal acceptance"]
        OnboardingNote["Onboarding Note<br/>API key guidance"]
    end
    
    CloudFlag -->|"if true"| PicoBadge
    CloudFlag -->|"if true"| TOSDialog
    CloudFlag -->|"if true"| OnboardingNote
```

The `IS_RUNNING_ON_CLOUD` constant [frontend/src/App.tsx:5]() determines whether the application is running on the hosted version or self-hosted. This controls:

**Cloud-Only Features:**
- PicoBadge display [frontend/src/App.tsx:369]()
- Terms of Service dialog [frontend/src/App.tsx:371-374]()
- Onboarding notes for API key setup [frontend/src/App.tsx:390]()

### Stack-Specific Features

Certain features are only available for specific output stacks:

```typescript
const showSelectAndEditFeature =
  settings.generatedCodeConfig === Stack.HTML_TAILWIND ||
  settings.generatedCodeConfig === Stack.HTML_CSS;
```

The Select and Edit feature, which allows users to click elements in the preview for targeted updates, is only enabled for HTML-based stacks [frontend/src/App.tsx:84-86]().

**Sources:** [frontend/src/App.tsx:5](), [frontend/src/App.tsx:84-86](), [frontend/src/App.tsx:369-390]()

---

## Environment Variable Reference

### Complete Backend Environment Variables Table

| Variable | Type | Default | Required | Purpose |
|----------|------|---------|----------|---------|
| `OPENAI_API_KEY` | string | `null` | Conditional* | OpenAI API authentication |
| `ANTHROPIC_API_KEY` | string | `null` | Conditional* | Anthropic API authentication |
| `GEMINI_API_KEY` | string | `null` | Conditional* | Google GenAI authentication |
| `OPENAI_BASE_URL` | string | `null` | No | Custom OpenAI endpoint URL |
| `REPLICATE_API_KEY` | string | `null` | No | Replicate image generation |
| `MOCK` | boolean | `False` | No | Enable mock AI responses |
| `IS_DEBUG_ENABLED` | boolean | `False` | No | Enable debug output |
| `DEBUG_DIR` | string | `""` | No | Debug artifact directory |
| `IS_PROD` | boolean | `False` | No | Production environment flag |

\* Required based on selected model. At least one LLM provider key must be configured.

### Setting Up Configuration

**For Local Development:**

```bash
# .env file
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GEMINI_API_KEY=AI...
IS_DEBUG_ENABLED=True
DEBUG_DIR=./debug_output
```

**For Docker Deployment:**

```bash
docker run -e OPENAI_API_KEY=sk-... \
           -e ANTHROPIC_API_KEY=sk-ant-... \
           -e GEMINI_API_KEY=AI... \
           -p 7001:7001 screenshot-to-code
```

**Sources:** [backend/config.py:1-26]()
<!-- source: DeepWiki mcp.deepwiki.com · repo ItzCrazyKns/Vane · page 7 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides comprehensive guidance for developers contributing to Vane, including environment setup, development workflow, coding practices, and architectural concepts. It serves as the primary reference for anyone extending Vane's functionality or fixing bugs.

For detailed information on specific development tasks, see:
- Project structure and module organization: [Project Structure](#7.1)
- Adding new AI model providers: [Adding Model Providers](#7.2)
- Creating custom research tools: [Creating Research Actions](#7.3)
- Understanding the build and deployment pipeline: [CI/CD Pipeline](#7.4)

For architectural context, see [Architecture](#3).

---

## Development Environment Setup

### Prerequisites

Vane requires Node.js and either npm or yarn for package management. The application is built on Next.js with TypeScript.

**Sources:** [package.json:1-76]()

### Initial Setup

Clone the repository and install dependencies:

```bash
git clone https://github.com/ItzCrazyKns/Vane.git
cd Vane
npm install
```

Start the development server:

```bash
npm run dev
```

The application starts at `http://localhost:3000`. On first launch, complete the setup wizard in the UI to configure:
- API keys for model providers (OpenAI, Anthropic, etc.)
- Chat and embedding model selections
- SearXNG backend URL
- Search preferences

**Sources:** [CONTRIBUTING.md:62-70](), [package.json:7]()

### Development vs Production

The development server (`npm run dev`) uses Next.js with hot reloading. Production builds (`npm run build` then `npm start`) generate optimized static assets. Docker configurations are available for setting up production environments, including a slim variant for external search backends.

**Sources:** [package.json:6-9](), [Dockerfile.slim:1-36](), [CONTRIBUTING.md:72]()

### Database Migrations

Database migrations are automatically applied on application startup. The system uses SQLite for persistent storage of chats and messages.

**Sources:** [CONTRIBUTING.md:68](), [Dockerfile.slim:15]()

---

## Development Workflow

### Development Environment Architecture

This diagram maps the local development process to the underlying code entities and external dependencies.

```mermaid
graph TB
    subgraph "Local Development - Port 3000"
        NextDev["npm run dev<br/>(next dev)"]
        HMR["Hot Module Reload<br/>React Fast Refresh"]
    end
    
    subgraph "File System Entities"
        SrcFiles["src/**/*.ts<br/>src/**/*.tsx"]
        ConfigFiles["config.json<br/>data/db.sqlite"]
        PublicAssets["public/*"]
    end
    
    subgraph "External Integration"
        SearXNG_Dev["SearXNG Backend<br/>src/lib/searxng.ts"]
        LLM_APIs["Model Providers<br/>src/lib/models/providers/"]
        Ollama_Dev["Ollama (Local LLM)<br/>Port 11434"]
    end
    
    subgraph "Build Pipeline"
        NextStatic[".next/static"]
        NextServer[".next/standalone"]
    end
    
    NextDev --> HMR
    NextDev --> SrcFiles
    NextDev --> ConfigFiles
    NextDev --> PublicAssets
    
    NextDev --> SearXNG_Dev
    NextDev --> LLM_APIs
    NextDev --> Ollama_Dev
    
    NextDev -.Build.-> NextStatic
    NextDev -.Build.-> NextServer
```

**Sources:** [package.json:7](), [Dockerfile.slim:24-25](), [CONTRIBUTING.md:66](), [src/lib/searxng.ts:1-10]()

### Code Organization and Module Map

The codebase follows a clear separation between frontend components and backend logic.

```mermaid
graph LR
    subgraph "src/app - Next.js Routes"
        AppRoutes["page.tsx<br/>c/[id]/page.tsx<br/>discover/page.tsx"]
        APIRoutes["api/chat/route.ts<br/>api/search/route.ts<br/>api/config/route.ts"]
    end
    
    subgraph "src/components - React UI"
        ChatUI["MessageBox.tsx<br/>useChat.tsx"]
        Settings["SettingsDialog.tsx"]
        Widgets["Weather.tsx<br/>NewsWidget.tsx"]
    end
    
    subgraph "src/lib - Backend Logic"
        SearchAgent["agents/search/index.ts<br/>SearchAgent"]
        Classifier["agents/search/classifier.ts<br/>classify()"]
        Researcher["agents/search/researcher/index.ts<br/>Researcher"]
        ResearchActions["agents/search/researcher/actions/*"]
        ModelRegistry["models/registry.ts<br/>ModelRegistry"]
        Providers["models/providers/*"]
        DBLayer["db/index.ts<br/>Drizzle ORM"]
        Uploads["uploads/index.ts<br/>UploadStore"]
    end
    
    AppRoutes --> ChatUI
    ChatUI --> APIRoutes
    APIRoutes --> SearchAgent
    
    SearchAgent --> Classifier
    SearchAgent --> Researcher
    
    Researcher --> ResearchActions
    
    SearchAgent --> ModelRegistry
    ModelRegistry --> Providers
    
    SearchAgent --> DBLayer
    Researcher --> Uploads
```

**Sources:** [CONTRIBUTING.md:11-24]()

### Making Changes by Use Case

#### Modifying Search Behavior
The search pipeline is orchestrated by `SearchAgent` in `src/lib/agents/search`. It handles the transition from classification to research and finally to answer generation.

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `SearchAgent` | [src/lib/agents/search/index.ts]() | Orchestrates the entire pipeline |
| `classify` | [src/lib/agents/search/classifier.ts]() | Decides if research is needed |
| `Researcher` | [src/lib/agents/search/researcher/index.ts]() | Gathers background information |

**Sources:** [CONTRIBUTING.md:29-34]()

#### Adding Research Capabilities
Research tools (web, academic, social, uploads, scraping) live in `src/lib/agents/search/researcher/actions`. New tools must be registered in the actions index.

**Sources:** [CONTRIBUTING.md:35-39](), [docs/architecture/WORKING.md:39-43]()

#### Implementing Widgets
Widgets are structured helpers (weather, stocks, calculations) that run in parallel with research. They live in `src/lib/agents/search/widgets`.

**Sources:** [CONTRIBUTING.md:40-44](), [docs/architecture/WORKING.md:29-37]()

#### Integrating Model Providers
Providers live in `src/lib/models/providers`. To add a new one, implement the provider logic and wire it into `src/lib/models/registry.ts`.

**Sources:** [CONTRIBUTING.md:45-49](), [docs/architecture/README.md:29-36]()

---

## Key Development Concepts

### The Search Pipeline

Every chat request follows a structured execution flow involving classification, parallel execution of research/widgets, and final answer generation.

```mermaid
sequenceDiagram
    participant Client as "Frontend (useChat)"
    participant API as "POST /api/chat"
    participant Agent as "SearchAgent"
    participant Class as "classifier.ts"
    participant Res as "researcher/"
    participant Wid as "widgets/"
    participant Writer as "Writer Agent"
    
    Client->>API: User Message
    API->>Agent: Initiate Search
    
    Note over Agent,Class: Phase 1: Classification
    Agent->>Class: classify(query)
    Class-->>Agent: {researchNeeded, widgetsToRun}
    
    par Research & Widgets
        Agent->>Res: research()
        Res-->>Agent: Search Results
    and Widgets
        Agent->>Wid: execute()
        Wid-->>Agent: Structured Data
    end
    
    Note over Agent,Writer: Phase 3: Answer Generation
    Agent->>Writer: generateAnswer(context)
    Writer-->>Client: Streamed Response with Citations
```

**Sources:** [docs/architecture/WORKING.md:10-58](), [CONTRIBUTING.md:29-34]()

### Model Registry Pattern

The `ModelRegistry` abstracts model provider differences, allowing the system to use various LLMs for classification, writing, and embeddings interchangeably.

**Sources:** [CONTRIBUTING.md:45-49](), [src/lib/models/registry.ts:1-20]()

---

## Code Style and Conventions

### Formatting

Before committing changes, always run the formatter to maintain consistency:

```bash
npm run format:write
```

**Sources:** [CONTRIBUTING.md:79](), [package.json:11]()

### TypeScript Standards

Vane uses TypeScript for type safety across the stack. Developers should ensure code functions correctly through thorough testing and maintain strict typing where possible.

**Sources:** [CONTRIBUTING.md:74-78](), [package.json:71]()

---

## Testing and Debugging

### Manual Testing

1. Start the development environment with `npm run dev`.
2. Use the UI at `http://localhost:3000` to verify changes in the chat or search flow.
3. Check the terminal output for server-side logs from the `SearchAgent` or `Researcher`.

**Sources:** [CONTRIBUTING.md:62-67]()

### Inspecting Data

The SQLite database stores conversation history. You can inspect `data/db.sqlite` using standard SQLite tools to verify data persistence for chats and messages.

**Sources:** [Dockerfile.slim:15](), [CONTRIBUTING.md:19]()

---

## Contribution Workflow

### Before Committing

1. Ensure your code functions correctly by thorough testing.
2. Run `npm run format:write` to format your code.
3. Verify that your changes follow the project structure outlined in `CONTRIBUTING.md`.

**Sources:** [CONTRIBUTING.md:74-82]()

### Pull Request Process

1. Fork the repository.
2. Create a feature branch for your changes.
3. Submit a pull request with a clear description of the problem solved or feature added.

**Sources:** [CONTRIBUTING.md:1-4]()

---

## Next Steps

For specific development tasks:

- **Understand codebase structure:** See [Project Structure](#7.1)
- **Add a new AI provider:** See [Adding Model Providers](#7.2)
- **Create custom research tools:** See [Creating Research Actions](#7.3)
- **Understand build/deployment:** See [CI/CD Pipeline](#7.4)

**Sources:** [CONTRIBUTING.md:1-82](), [docs/architecture/README.md:1-38](), [docs/architecture/WORKING.md:1-72]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo ItzCrazyKns/Vane · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.assets/sponsers/exa.png](.assets/sponsers/exa.png)
- [README.md](README.md)
- [docker-compose.yaml](docker-compose.yaml)
- [docs/architecture/README.md](docs/architecture/README.md)
- [docs/architecture/WORKING.md](docs/architecture/WORKING.md)
- [docs/installation/UPDATING.md](docs/installation/UPDATING.md)
- [package.json](package.json)
- [src/lib/utils/computeSimilarity.ts](src/lib/utils/computeSimilarity.ts)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



This document provides a high-level introduction to Vane, describing its purpose, core features, architecture, and key components. For detailed information about specific subsystems, refer to the following pages:

- For setup and deployment instructions, see **Getting Started**
- For technical architecture details, see **Architecture**
- For API endpoint documentation, see **API Reference**
- For frontend implementation, see **Frontend Components**
- For backend systems and agents, see **Backend Systems**

## What is Vane

Vane is a privacy-focused AI answering engine built on Next.js that runs entirely on self-hosted infrastructure. It combines web search capabilities with large language models to generate cited, researched answers to user queries. The system supports both local LLMs (via Ollama) and cloud providers (OpenAI, Anthropic Claude, Google Gemini, Groq), allowing users to balance privacy, cost, and performance based on their needs.

Unlike traditional search engines that return ranked links, Vane researches questions using multiple sources, synthesizes information, and provides direct answers with citations. The architecture integrates SearXNG for privacy-preserving web search, maintains conversation history in SQLite, and streams results in real-time via Server-Sent Events.

**Sources:** [README.md:11-11](), [README.md:19-19]()

## Core Features

Vane provides the following functionality:

| Feature | Description |
|---------|-------------|
| **Multi-Provider LLM Support** | Use local LLMs (Ollama) or cloud providers (OpenAI, Claude, Gemini, Groq). |
| **Smart Search Modes** | Speed, Balanced, and Quality optimization modes for different research depths. |
| **Source Selection** | Search the web, discussions, or academic papers via SearXNG. |
| **Widgets** | Contextual UI cards for weather, stocks, calculations, and news. |
| **Media Search** | Image and video search capabilities alongside text results. |
| **File Uploads** | Semantic search over uploaded documents (PDFs, text, images). |
| **Domain Filtering** | Limit searches to specific websites for technical or academic research. |
| **Smart Suggestions** | Intelligent search suggestions as you type. |
| **Discover** | Browse trending articles and content without searching. |
| **Search History** | Persistent local storage of conversations and research. |

**Sources:** [README.md:17-41](), [docs/architecture/WORKING.md:49-54]()

## System Architecture Overview

The following diagram maps Vane's high-level architecture to actual code entities in the repository:

**Vane System Entity Map**
```mermaid
graph TB
    subgraph "Client Layer"
        UI["React Components<br/>/src/components"]
        ChatPage["Chat Page<br/>/src/app/c/[chatId]/page.tsx"]
        useChat["useChat Hook<br/>/src/app/c/[chatId]/hooks/useChat.ts"]
        LocalStorage["localStorage<br/>Model preferences"]
    end
    
    subgraph "API Layer - Next.js Route Handlers"
        ChatAPI["/api/chat<br/>/src/app/api/chat/route.ts"]
        SearchAPI["/api/search<br/>/src/app/api/search/route.ts"]
        ConfigAPI["/api/config<br/>/src/app/api/config/route.ts"]
        ProvidersAPI["/api/providers<br/>/src/app/api/providers"]
        UploadsAPI["/api/uploads<br/>/src/app/api/uploads/route.ts"]
    end
    
    subgraph "Core Backend - /src/lib"
        SearchAgent["SearchAgent<br/>/src/lib/agents/search/index.ts"]
        Classifier["classify()<br/>/src/lib/agents/search/classifier.ts"]
        Researcher["Researcher<br/>/src/lib/agents/search/researcher/index.ts"]
        WidgetExecutor["WidgetExecutor<br/>/src/lib/agents/search/widgets/index.ts"]
        Writer["Writer<br/>/src/lib/agents/search/writer/index.ts"]
        ModelRegistry["ModelRegistry<br/>/src/lib/models/registry.ts"]
        ConfigManager["ConfigManager<br/>/src/lib/config.ts"]
        SessionManager["SessionManager<br/>/src/lib/session/index.ts"]
    end
    
    subgraph "Data Layer"
        DB["SQLite<br/>/data/db.sqlite<br/>chats, messages tables"]
        ConfigJSON["config.json<br/>/data/config.json"]
        Uploads["Uploads Storage<br/>/uploads/ directory"]
    end
    
    subgraph "External Services"
        SearXNG["SearXNG Backend<br/>:8080"]
        LLMs["LLM Providers<br/>Ollama/OpenAI/Claude"]
        EmbeddingAPI["Embedding Models<br/>Transformers/Local/Cloud"]
    end
    
    ChatPage --> useChat
    useChat --> ChatAPI
    useChat --> LocalStorage
    
    ChatAPI --> SearchAgent
    SearchAPI --> SearchAgent
    
    SearchAgent --> Classifier
    SearchAgent --> Researcher
    SearchAgent --> WidgetExecutor
    SearchAgent --> Writer
    SearchAgent --> SessionManager
    
    Researcher --> SearXNG
    Writer --> LLMs
    Classifier --> LLMs
    
    ModelRegistry --> LLMs
    ModelRegistry --> EmbeddingAPI
    
    ConfigAPI --> ConfigManager
    ProvidersAPI --> ConfigManager
    
    ConfigManager --> ConfigJSON
    SearchAgent --> DB
    
    SessionManager -.SSE Stream.-> useChat
    
    UploadsAPI --> Uploads
    UploadsAPI --> EmbeddingAPI
```

**Architecture Description:**

Vane implements a three-tier architecture:

1.  **Client Layer:** Built with React and Next.js. The UI state and streaming communication are managed by the `useChat` hook [src/app/c/[chatId]/hooks/useChat.ts]().
2.  **API Layer:** Next.js route handlers in `src/app/api` manage requests. The `POST /api/chat` route [src/app/api/chat/route.ts]() is the entry point for the main search pipeline.
3.  **Backend Layer:** Core logic is contained in `src/lib`. The `SearchAgent` [src/lib/agents/search/index.ts]() orchestrates the flow between classification, research, and final answer generation.

**Sources:** [docs/architecture/README.md:1-38](), [docs/architecture/WORKING.md:9-17]()

## Request Processing Pipeline

The following sequence diagram illustrates the flow of a user query through the system components:

**Query Execution Pipeline**
```mermaid
sequenceDiagram
    participant User
    participant useChat["useChat Hook"]
    participant ChatRoute["/api/chat/route.ts"]
    participant SearchAgent["SearchAgent.searchAsync()"]
    participant Classifier["classify()"]
    participant Researcher["Researcher.research()"]
    participant Widgets["WidgetExecutor"]
    participant Writer["Writer.generate()"]
    participant SessionMgr["SessionManager"]
    participant DB["SQLite (Drizzle ORM)"]
    
    User->>useChat: "Submit Query"
    useChat->>ChatRoute: "POST /api/chat"
    ChatRoute->>SearchAgent: "searchAsync(session, input)"
    
    SearchAgent->>Classifier: "classify(query, history)"
    Classifier-->>SearchAgent: "{skipSearch, sources, standaloneQuery}"
    
    par "Parallel Execution"
        SearchAgent->>Researcher: "research(query, classification)"
        Researcher-->>SearchAgent: "searchFindings[]"
    and
        SearchAgent->>Widgets: "execute(query)"
        Widgets-->>SearchAgent: "widgetOutputs[]"
    end
    
    SearchAgent->>SessionMgr: "emitBlock(ResearchBlock)"
    SessionMgr-->>useChat: "SSE: Research Event"
    
    SearchAgent->>Writer: "generate(context, history)"
    
    loop "Stream chunks"
        Writer->>SessionMgr: "updateBlock(TextBlock)"
        SessionMgr-->>useChat: "SSE: Text Chunk"
    end
    
    Writer-->>SearchAgent: "Generation Complete"
    SearchAgent->>DB: "Persist Chat & Messages"
    SearchAgent->>SessionMgr: "emit('end')"
    SessionMgr-->>useChat: "SSE: Done"
```

**Pipeline Phases:**

1.  **Classification Phase:** The `classify` function [src/lib/agents/search/classifier.ts]() determines if the query requires research, identifies relevant widgets, and rewrites the query into a standalone form.
2.  **Parallel Execution:** The `Researcher` [src/lib/agents/search/researcher/index.ts]() and `WidgetExecutor` [src/lib/agents/search/widgets/index.ts]() run concurrently. Research involves fetching web, academic, or social data via SearXNG.
3.  **Writing Phase:** The `Writer` [src/lib/agents/search/writer/index.ts]() takes the collected context and history to generate a response with citations.
4.  **Streaming & Persistence:** The `SessionManager` [src/lib/session/index.ts]() handles real-time delivery of "blocks" (research data, text chunks) via Server-Sent Events (SSE). Final state is saved to the database using Drizzle ORM [src/lib/db/index.ts]().

**Sources:** [docs/architecture/WORKING.md:19-58](), [src/app/api/chat/route.ts]()

## Technology Stack

Vane leverages a modern TypeScript stack with specialized libraries for AI and data processing:

| Component | Technology |
|-----------|-----------|
| **Framework** | Next.js 16.0.7 [package.json:38-38]() |
| **Language** | TypeScript 5.9.3 [package.json:75-75]() |
| **Database** | SQLite via `better-sqlite3` [package.json:26-26]() and `drizzle-orm` [package.json:28-28]() |
| **AI Providers** | Ollama [package.json:41-41](), OpenAI [package.json:42-42](), Anthropic, Gemini [package.json:14-14](), Groq |
| **Search** | SearXNG (Meta-search engine) |
| **UI/UX** | React 18 [package.json:46-47](), Tailwind CSS [package.json:74-74](), Framer Motion [package.json:37-37](), Lucide Icons [package.json:33-33]() |
| **Parsing** | `pdf-parse` [package.json:45-45](), `mammoth` [package.json:34-34]() (DOCX), `officeparser` [package.json:40-40](), `jsdom` [package.json:30-30]() |
| **Math/Charts** | `mathjs` [package.json:36-36](), `lightweight-charts` [package.json:32-32]() |

**Sources:** [package.json:13-57](), [package.json:58-76]()

## Deployment Options

Vane is designed for easy deployment, primarily via Docker:

-   **Docker (Recommended):** The standard image `itzcrazykns1337/vane:latest` includes both Vane and a bundled SearXNG instance [README.md:69-74]().
-   **Docker Slim:** A lightweight version `itzcrazykns1337/vane:slim-latest` for users who already have a SearXNG instance running [README.md:80-83]().
-   **Docker Compose:** Orchestrates the Vane container with persistent volumes for data and uploads [docker-compose.yaml:1-14]().
-   **Manual Installation:** For non-Docker environments, requiring manual setup of SearXNG and Node.js [README.md:117-145]().

**Sources:** [README.md:77-163](), [docker-compose.yaml:1-14]()

---


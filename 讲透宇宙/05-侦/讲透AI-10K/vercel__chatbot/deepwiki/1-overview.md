<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/chatbot · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [app/(chat)/opengraph-image.png](app/(chat)/opengraph-image.png)
- [lib/utils.ts](lib/utils.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document provides an introduction to the Chatbot application, an open-source Next.js template for building AI-powered conversational interfaces. It covers the application's purpose, core technology stack, and high-level architecture.

For detailed information about specific subsystems, see **Architecture**, **Core Features**, or **API Reference**.

---

## Purpose

Chatbot is a production-ready Next.js template that demonstrates how to build full-featured AI chatbot applications using the Vercel AI SDK. The codebase serves as both a functional chatbot and a reference implementation for developers building similar applications.

The application provides:
- Multi-model AI integration through Vercel AI Gateway [README.md:37-48]()
- Persistent chat history with PostgreSQL via Drizzle ORM [package.json:51](), [package.json:63]()
- Authentication and authorization via Auth.js [package.json:59]()
- Multimodal input (text and file attachments) [package.json:37]()
- AI tool execution and approval flows (e.g., `getWeather`, `createDocument`) [package.json:40]()
- Document artifact creation and editing using specialized handlers [package.json:81]()
- Real-time streaming responses with resumable stream support [package.json:77](), [package.json:81]()

Sources: [README.md:1-72](), [package.json:1-114](), [.env.example:1-16]()

---

## Application Identity

Title: Package and Runtime Identity
```mermaid
graph LR
    subgraph "Package Identity"
        PKG["package.json<br/>name: chatbot<br/>version: 3.1.0"]
    end
    
    subgraph "Runtime Environment"
        NEXT["Next.js 16.2.10"]
        REACT["React 19.2.7"]
        NODE["Node.js >=18"]
    end
    
    subgraph "Primary Frameworks"
        AISDK["AI SDK 7.0.15"]
        NEXTAUTH["NextAuth 5.0.0-beta.25"]
        DRIZZLE["Drizzle ORM 0.45.2"]
    end
    
    PKG --> NEXT
    PKG --> REACT
    PKG --> AISDK
    PKG --> NEXTAUTH
    PKG --> DRIZZLE
```

**Application Metadata**

| Property | Value |
|----------|-------|
| Package Name | `chatbot` |
| Version | `3.1.0` |
| Framework | Next.js 16.2.10 (App Router) |
| Runtime | Node.js ≥18 |
| Package Manager | pnpm 10.32.1 |

Sources: [package.json:1-3](), [package.json:58-59](), [package.json:40](), [package.json:51](), [package.json:113]()

---

## Core Technology Stack

### Application Framework

The application is built on **Next.js 16.2.10** using the App Router architecture. It utilizes React Server Components (RSCs) and Server Actions for performance and server-side rendering [README.md:21-23]().

| Technology | Version | Purpose |
|------------|---------|---------|
| Next.js | 16.2.10 | Application framework, routing, SSR |
| React | 19.2.7 | UI components and hooks |
| TypeScript | 5.6.3 | Static type safety |
| Tailwind CSS | 4.3.2 | Utility-first styling |

Sources: [package.json:58](), [package.json:73](), [package.json:105](), [package.json:107]()

### AI Integration

The application uses the **Vercel AI SDK** to interface with multiple language model providers through a unified API. The **Vercel AI Gateway** routes requests to providers like Moonshot, DeepSeek, OpenAI, and xAI [README.md:37-41]().

| Package | Version | Purpose |
|---------|---------|---------|
| ai | 7.0.15 | Core AI SDK (streamText, tool calling, gateway) |
| @ai-sdk/react | 4.0.16 | React hooks for chat state (useChat) |
| @ai-sdk/provider | 4.0.2 | Provider interfaces |

Sources: [package.json:17-19](), [package.json:40](), [README.md:24-27]()

### Data Persistence

Data is persisted across three primary storage systems as defined in environment configuration:

| Service | Package | Purpose |
|---------|---------|---------|
| PostgreSQL | drizzle-orm 0.45.2, postgres 3.4.9 | Chat history, messages, users, documents |
| Redis | redis 6.1.0 | Rate limiting and state management |
| Vercel Blob | @vercel/blob 0.24.1 | File attachments and images |

Sources: [package.json:37](), [package.json:51](), [package.json:63](), [package.json:76](), [.env.example:9-15]()

### Authentication

Authentication is handled by **NextAuth.js v5** (Auth.js) supporting secure authentication flows [package.json:59](), [README.md:34-35]().

---

## High-Level Architecture

The following diagram maps the system's architectural layers to their corresponding code entities:

Title: System Layer Mapping
```mermaid
graph TB
    subgraph "Browser"
        UI["React UI Components<br/>components/*.tsx"]
        HOOKS["State Management<br/>useChat, use-active-chat.tsx"]
    end
    
    subgraph "Next.js Application Layer"
        API["API Routes<br/>app/api/chat/route.ts"]
        ACTIONS["Server Actions<br/>lib/artifacts/actions.ts"]
    end
    
    subgraph "AI Layer"
        MODELS["Model Registry<br/>lib/ai/models.ts"]
        GATEWAY["Vercel AI Gateway"]
    end
    
    subgraph "Data Layer"
        MIGRATE["Migrations<br/>lib/db/migrate.ts"]
        PG[("PostgreSQL<br/>Neon/Drizzle")]
        REDIS[("Redis<br/>Rate Limiting")]
    end
    
    UI --> HOOKS
    HOOKS --> API
    API --> MODELS
    MODELS --> GATEWAY
    
    API --> PG
    API --> REDIS
    MIGRATE --> PG
```

**Layer Responsibilities**

- **Browser**: Renders React components and manages client-side chat state via `@ai-sdk/react`.
- **Next.js Application**: Handles routing, server-side logic, and API endpoints like `/api/chat`.
- **AI Layer**: Manages model definitions and interfaces with the Vercel AI Gateway for multi-provider support [README.md:39-41]().
- **Data Layer**: Manages schema migrations [package.json:13]() and persists chat history using Drizzle ORM and Postgres [README.md:31-32]().

Sources: [package.json:1-114](), [README.md:19-48](), [.env.example:1-16]()

---

## Primary Application Entry Points

### Message Processing and Conversion

The application provides utility functions to transform data between the database layer and the UI layer.

Title: Data Transformation Flow
```mermaid
graph LR
    subgraph "Database Entities"
        DBM["DBMessage<br/>lib/db/schema.ts"]
    end
    
    subgraph "Logic Layer"
        CONV["convertToUIMessages()<br/>lib/utils.ts"]
    end
    
    subgraph "UI Entities"
        UIM["ChatMessage / UIMessage<br/>lib/types.ts"]
    end
    
    DBM --> CONV
    CONV --> UIM
```

**Utility Functions**

1. `convertToUIMessages(messages: DBMessage[])`: Transforms database message records into `ChatMessage` objects suitable for the AI SDK frontend [lib/utils.ts:71-80]().
2. `getTextFromMessage(message: ChatMessage | UIMessage)`: Extracts and joins text parts from a multimodal message [lib/utils.ts:82-87]().
3. `sanitizeText(text: string)`: Cleans up AI responses by removing internal tags like `<has_function_call>` [lib/utils.ts:67-69]().

Sources: [lib/utils.ts:67-87]()

---

## Development and Deployment

### Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `next dev --turbo` | Starts the development server with Turbopack [package.json:6]() |
| `db:migrate` | `npx tsx lib/db/migrate.ts` | Applies database migrations using Drizzle [package.json:13]() |
| `test` | `playwright test` | Runs end-to-end tests [package.json:19]() |
| `db:studio` | `drizzle-kit studio` | GUI for database exploration [package.json:14]() |

### Environment Setup

The application requires several environment variables for core functionality as defined in `.env.example`:
- `AUTH_SECRET`: For session encryption [env.example:2]().
- `POSTGRES_URL`: Connection string for the PostgreSQL database [env.example:12]().
- `AI_GATEWAY_API_KEY`: Required for non-Vercel deployments to access the AI Gateway [README.md:43-46](), [env.example:6]().
- `BLOB_READ_WRITE_TOKEN`: For Vercel Blob storage [env.example:9]().

Sources: [package.json:5-20](), [README.md:55-72](), [.env.example:1-16]()

---


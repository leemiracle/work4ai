# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [app/(auth)/auth.config.ts](app/(auth)/auth.config.ts)
- [app/(chat)/opengraph-image.png](app/(chat)/opengraph-image.png)
- [drizzle.config.ts](drizzle.config.ts)
- [instrumentation-client.ts](instrumentation-client.ts)
- [lib/ai/entitlements.ts](lib/ai/entitlements.ts)
- [lib/db/migrate.ts](lib/db/migrate.ts)
- [lib/ratelimit.ts](lib/ratelimit.ts)
- [next.config.ts](next.config.ts)
- [vercel.json](vercel.json)

</details>



This page provides step-by-step instructions for setting up and running the Chatbot application locally and deploying it to production. It covers environment configuration, database migration, local development server setup, and deployment to Vercel.

---

## Prerequisites

Before beginning setup, ensure you have the following:

| Requirement | Version/Details |
|-------------|-----------------|
| **Node.js** | v18 or higher |
| **Package Manager** | pnpm (recommended) |
| **Vercel Account** | Required for deployment and AI Gateway access |
| **Database** | Neon Serverless Postgres (created automatically via Vercel) |
| **Storage** | Vercel Blob (created automatically via Vercel) |

**Sources:** [README.md:55-72]()

---

## Environment Variables

The application requires several environment variables to connect to external services. These are defined in `.env.example` and should be configured before running the application [ .env.example:1-16]().

### Environment Configuration Architecture

```mermaid
graph TB
    subgraph "Application"
        App["Next.js Application"]
    end
    
    subgraph "Environment Variables"
        AuthSecret["AUTH_SECRET"]
        AIGatewayKey["AI_GATEWAY_API_KEY"]
        BlobToken["BLOB_READ_WRITE_TOKEN"]
        PostgresURL["POSTGRES_URL"]
        RedisURL["REDIS_URL"]
    end
    
    subgraph "External Services"
        NextAuth["NextAuth.js Authentication"]
        AIGateway["Vercel AI Gateway"]
        BlobStorage["Vercel Blob Storage"]
        PostgresDB["Neon Serverless Postgres"]
        RedisCache["Redis (KV)"]
    end
    
    App --> AuthSecret
    App --> AIGatewayKey
    App --> BlobToken
    App --> PostgresURL
    App --> RedisURL
    
    AuthSecret --> NextAuth
    AIGatewayKey --> AIGateway
    BlobToken --> BlobStorage
    PostgresURL --> PostgresDB
    RedisURL --> RedisCache
```

**Sources:** [.env.example:1-16](), [README.md:31-47]()

### Required Environment Variables

| Variable | Purpose | Generation Method |
|----------|---------|-------------------|
| `AUTH_SECRET` | Secures Auth.js session encryption | `openssl rand -base64 32` |
| `AI_GATEWAY_API_KEY` | Authenticates with Vercel AI Gateway (non-Vercel only) | [Vercel AI Gateway Dashboard](https://vercel.com/ai-gateway) |
| `BLOB_READ_WRITE_TOKEN` | Access token for Vercel Blob storage | [Vercel Blob Docs](https://vercel.com/docs/vercel-blob) |
| `POSTGRES_URL` | Connection string for PostgreSQL database | [Vercel Postgres Docs](https://vercel.com/docs/postgres) |
| `REDIS_URL` | Connection string for Redis rate limiting | [Vercel Redis Docs](https://vercel.com/docs/redis) |

**Note:** For Vercel deployments, `AI_GATEWAY_API_KEY` is not required as authentication is handled automatically via OIDC tokens [README.md:41-45](). Redis is utilized by `lib/ratelimit.ts` to enforce message limits based on IP addresses in production environments [lib/ratelimit.ts:22-48]().

**Sources:** [.env.example:1-16](), [README.md:41-47](), [lib/ratelimit.ts:1-48]()

---

## Local Development Setup

### Setup Workflow

```mermaid
flowchart TD
    Start["Start"] --> Clone["Clone Repository"]
    Clone --> InstallCLI["Install Vercel CLI<br/>'npm i -g vercel'"]
    InstallCLI --> Link["Link Project<br/>'vercel link'"]
    Link --> PullEnv["Pull Env Vars<br/>'vercel env pull'"]
    PullEnv --> InstallDeps["Install Dependencies<br/>'pnpm install'"]
    InstallDeps --> MigrateDB["Migrate Database<br/>'pnpm db:migrate'"]
    MigrateDB --> RunDev["Start Dev Server<br/>'pnpm dev'"]
    RunDev --> Running["http://localhost:3000"]
```

**Sources:** [README.md:55-72]()

### Step 1: Clone and Install

```bash
git clone https://github.com/vercel/chatbot.git
cd chatbot
pnpm install
```

### Step 2: Configure Environment

The recommended way to manage environment variables is via the Vercel CLI, which syncs with your Vercel project settings:

```bash
npm i -g vercel
vercel link
vercel env pull
```

This creates a `.env.local` file containing the necessary secrets [README.md:61-63]().

### Step 3: Database Migration

The project uses **Drizzle ORM** for database management. The migration script `lib/db/migrate.ts` connects to the database using `POSTGRES_URL` and applies changes from the `./lib/db/migrations` folder [lib/db/migrate.ts:10-23]().

```bash
pnpm db:migrate
```

Configuration for migrations is handled in `drizzle.config.ts`, which points to the schema in `./lib/db/schema.ts` and outputs migrations to `./lib/db/migrations` [drizzle.config.ts:8-15]().

### Step 4: Start Development Server

```bash
pnpm dev
```

The application will be accessible at `http://localhost:3000`. Note that the application uses `botid` for protection on specific routes like `/api/chat`, initialized in `instrumentation-client.ts` [instrumentation-client.ts:1-11]().

**Sources:** [README.md:65-71](), [lib/db/migrate.ts:1-34](), [drizzle.config.ts:1-16](), [instrumentation-client.ts:1-11]()

---

## AI Model Integration

The application interfaces with multiple AI models through the Vercel AI Gateway [README.md:37-39]().

### Model Provisioning

Models are configured with specific capabilities and provider routing. The `entitlementsByUserType` configuration in `lib/ai/entitlements.ts` defines usage limits, such as a maximum of 10 messages per hour for both guest and regular users [lib/ai/entitlements.ts:7-14]().

```mermaid
graph LR
    subgraph "lib/ai/entitlements.ts"
        Entitlements["entitlementsByUserType"]
    end

    subgraph "lib/ratelimit.ts"
        CheckLimit["checkIpRateLimit(ip)"]
        Redis["Redis Client"]
    end

    subgraph "External"
        VAG["Vercel AI Gateway"]
    end

    Entitlements -->|"Defines Limits"| CheckLimit
    CheckLimit -->|"Increments Key"| Redis
    CheckLimit -.->|"Unified Interface"| VAG
```

**Sources:** [lib/ai/entitlements.ts:1-14](), [lib/ratelimit.ts:22-48](), [README.md:37-40]()

---

## Deployment to Vercel

### One-Click Deployment

You can deploy your own version of the Chatbot to Vercel with one click using the button in the README [README.md:49-53](). This will:
1. Fork the repository.
2. Provision a Neon Postgres instance.
3. Provision Vercel Blob storage.
4. Set up the required environment variables automatically.

### Manual Deployment

For manual deployments, ensure `vercel.json` is present to identify the Next.js framework [vercel.json:1-3]().

```bash
vercel --prod
```

### Demo Mode Configuration
If deploying a demo instance, the `IS_DEMO` environment variable can be set to `"1"`. This triggers specific routing logic in `next.config.ts`, setting the `basePath` to `/demo` and prefixing assets with `/demo-assets` [next.config.ts:4-20]().

**Sources:** [README.md:49-54](), [vercel.json:1-3](), [next.config.ts:4-20]()

---

## Service Integration Map

This diagram maps internal code entities and configuration files to the external services and environment variables they consume.

```mermaid
graph LR
    subgraph "Code & Tooling"
        migrate["'pnpm db:migrate'<br/>lib/db/migrate.ts"]
        drizzleConfig["drizzle.config.ts"]
        auth["authConfig<br/>app/(auth)/auth.config.ts"]
        ratelimit["checkIpRateLimit<br/>lib/ratelimit.ts"]
    end
    
    subgraph "Environment Variables"
        PG_URL["POSTGRES_URL"]
        AUTH_SEC["AUTH_SECRET"]
        REDIS_URL["REDIS_URL"]
    end
    
    subgraph "Infrastructure"
        Neon["Neon Postgres"]
        NextAuth["Auth.js / NextAuth"]
        Redis["Vercel Redis"]
    end
    
    migrate --> PG_URL
    drizzleConfig --> PG_URL
    PG_URL --> Neon
    
    auth --> AUTH_SEC
    AUTH_SEC --> NextAuth
    
    ratelimit --> REDIS_URL
    REDIS_URL --> Redis
```

**Sources:** [lib/db/migrate.ts:16-22](), [drizzle.config.ts:12-14](), [app/(auth)/auth.config.ts:5-14](), [lib/ratelimit.ts:11-20](), [.env.example:2-16]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(auth)/login/page.tsx](app/(auth)/login/page.tsx)
- [app/(auth)/register/page.tsx](app/(auth)/register/page.tsx)
- [app/(chat)/chat/[id]/page.tsx](app/(chat)/chat/[id]/page.tsx)
- [app/(chat)/layout.tsx](app/(chat)/layout.tsx)
- [app/(chat)/page.tsx](app/(chat)/page.tsx)
- [app/layout.tsx](app/layout.tsx)
- [proxy.ts](proxy.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document provides an overview of the chatbot application's architectural patterns, layers, and design decisions. It describes how the major components interact to deliver a real-time AI chatbot experience with multimodal capabilities, persistent storage, and multi-model support.

For implementation details of specific subsystems, see:
- Chat system internals: [Chat System Core](#3.1)
- AI model integration details: [AI Model Integration](#3.2)
- Database schema and queries: [Database Layer](#3.3)
- Authentication flows: [Authentication and Authorization](#3.4)

---

## Architectural Overview

The application follows a **three-tier architecture** built on Next.js with the App Router pattern. The architecture emphasizes server-side rendering, streaming responses, and modularity through clear separation of concerns.

### Core Architectural Patterns

| Pattern | Implementation | Purpose |
|---------|---------------|---------|
| **Server-Side Rendering** | Next.js App Router, React Server Components | SEO, performance, and reduced client-side JavaScript. |
| **API Routes + Server Actions** | `app/api/*`, server action functions | Separate HTTP endpoints from RPC-style mutations. |
| **Streaming Architecture** | `streamText()`, Server-Sent Events (SSE) | Real-time AI response delivery. |
| **Provider Abstraction** | Vercel AI Gateway, model provisioning functions | Multi-model support without vendor lock-in. |
| **Middleware-based Auth** | `proxy.ts`, NextAuth.js | Session management and route protection. |
| **Component Composition** | React components with hooks | Reusable UI and state management. |

**Sources:** [app/layout.tsx:51-86](), [app/(chat)/layout.tsx:12-53]()

---

## System Layers

```mermaid
graph TB
    subgraph "Presentation Layer"
        Browser["Browser Runtime"]
        RSC["React Server Components"]
        ClientComponents["Client Components<br/>(ChatShell, AppSidebar)"]
    end
    
    subgraph "Application Layer"
        AppRouter["Next.js App Router<br/>(app/)"]
        APIRoutes["API Routes<br/>(app/api/*)"]
        ProxyMiddleware["proxy.ts<br/>(Auth Proxy)"]
    end
    
    subgraph "Business Logic Layer"
        ModelProvisioning["Model Selection Registry"]
        ToolRegistry["AI Tools<br/>(getWeather, createDocument)"]
        AIGateway["Vercel AI Gateway"]
    end
    
    subgraph "Data Layer"
        DrizzleORM["Drizzle ORM"]
        PostgreSQL["Neon Serverless PostgreSQL"]
        RedisClient["Redis Client"]
        BlobStorage["Vercel Blob"]
    end
    
    subgraph "External Services"
        ModelProviders["OpenAI, Anthropic, xAI, etc."]
        NextAuth["NextAuth.js Authentication"]
    end
    
    Browser --> ClientComponents
    RSC --> ClientComponents
    ClientComponents --> APIRoutes
    
    AppRouter --> RSC
    APIRoutes --> ProxyMiddleware
    
    ProxyMiddleware --> NextAuth
    
    APIRoutes --> ModelProvisioning
    APIRoutes --> ToolRegistry
    ModelProvisioning --> AIGateway
    
    AIGateway --> ModelProviders
    
    APIRoutes --> DrizzleORM
    DrizzleORM --> PostgreSQL
    
    APIRoutes --> RedisClient
    APIRoutes --> BlobStorage
```

**Sources:** [proxy.ts:5-39](), [app/(chat)/layout.tsx:12-53](), [app/layout.tsx:71-82]()

---

## Component Architecture

### Root Application Structure

The application layout is structured around a nested set of providers and a shell-based navigation system. The `ChatShell` is the primary container for the chat interface, while `ActiveChatProvider` manages the current conversation state.

```mermaid
graph TB
    RootLayout["RootLayout<br/>(app/layout.tsx)"]
    
    subgraph "Global Providers"
        ThemeProvider["ThemeProvider<br/>(next-themes)"]
        SessionProvider["SessionProvider<br/>(next-auth)"]
        TooltipProvider["TooltipProvider<br/>(radix-ui)"]
    end
    
    ChatLayout["Chat Layout<br/>(app/(chat)/layout.tsx)"]
    
    subgraph "Chat Framework"
        DataStreamProvider["DataStreamProvider"]
        SidebarProvider["SidebarProvider"]
        AppSidebar["AppSidebar"]
        ChatShell["ChatShell"]
        ActiveChatProvider["ActiveChatProvider"]
    end
    
    ChatPage["Chat Page<br/>(app/(chat)/chat/[id]/page.tsx)"]
    
    RootLayout --> ThemeProvider
    RootLayout --> SessionProvider
    RootLayout --> TooltipProvider
    
    SessionProvider --> ChatLayout
    ChatLayout --> DataStreamProvider
    ChatLayout --> SidebarProvider
    SidebarProvider --> AppSidebar
    SidebarProvider --> ActiveChatProvider
    ActiveChatProvider --> ChatShell
    ChatLayout --> ChatPage
```

**Sources:** [app/layout.tsx:71-82](), [app/(chat)/layout.tsx:12-53](), [app/(chat)/chat/[id]/page.tsx:1-3]()

---

## Authentication and Authorization Flow

### Middleware and Guest Access

The application uses a proxy middleware in `proxy.ts` to manage session verification and automatic guest account creation. If a user is not authenticated, they are redirected to a guest endpoint before being allowed to access protected chat routes.

```mermaid
graph TB
    Request["Incoming Request"]
    
    Middleware["proxy.ts<br/>(proxy function)"]
    
    TokenCheck{Has Token?}
    
    GuestRedirect["Redirect to<br/>/api/auth/guest"]
    
    GuestCheck{Is Guest?}
    
    AuthCheck{Login/Register Path?}
    
    HomeRedirect["Redirect to /"]
    
    Allow["Allow Next()"]
    
    Request --> Middleware
    Middleware --> TokenCheck
    TokenCheck -->|No| GuestRedirect
    TokenCheck -->|Yes| GuestCheck
    GuestCheck -->|No| AuthCheck
    AuthCheck -->|Yes| HomeRedirect
    AuthCheck -->|No| Allow
    GuestCheck -->|Yes| Allow
```

**Sources:** [proxy.ts:5-39](), [app/(auth)/login/page.tsx:13-39](), [app/(auth)/register/page.tsx:12-41]()

---

## Design Decisions

### Key Architectural Choices

| Decision | Rationale | Trade-offs |
|----------|-----------|------------|
| **Next.js App Router** | Server components reduce client bundle size; streaming SSR improves performance. | Increased server complexity. |
| **ActiveChatProvider** | Centralizes chat state management and allows `ChatShell` to persist across route changes. | Requires careful context management to avoid unnecessary re-renders. |
| **Proxy Middleware** | Handles authentication logic and guest redirection at the edge before hitting application routes. | Adds a layer of processing to every request. |
| **TypeScript Strict Mode** | Ensures type safety across the codebase, reducing runtime errors. | Requires more verbose type definitions. |
| **Pyodide Integration** | Enables client-side Python execution for data analysis artifacts. | Initial load time for the Pyodide runtime script. |

**Sources:** [tsconfig.json:7-24](), [proxy.ts:41-51](), [app/(chat)/layout.tsx:15-18](), [app/(chat)/layout.tsx:45-47]()

---

# Page: Chat System Core

# Chat System Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(chat)/api/chat/[id]/stream/route.ts](app/(chat)/api/chat/[id]/stream/route.ts)
- [app/(chat)/api/chat/route.ts](app/(chat)/api/chat/route.ts)
- [components/chat/data-stream-handler.tsx](components/chat/data-stream-handler.tsx)
- [components/chat/data-stream-provider.tsx](components/chat/data-stream-provider.tsx)
- [components/chat/message.tsx](components/chat/message.tsx)
- [components/chat/shell.tsx](components/chat/shell.tsx)
- [hooks/use-active-chat.tsx](hooks/use-active-chat.tsx)
- [hooks/use-auto-resume.ts](hooks/use-auto-resume.ts)
- [lib/types.ts](lib/types.ts)

</details>



## Purpose and Scope

This document describes the core chat system architecture, covering both server and client components that enable conversational interactions between users and AI models. The system handles message submission, AI response streaming, database persistence, and real-time UI updates via the Vercel AI SDK.

**Related pages:**
- For AI model selection and provisioning, see **3.2 AI Model Integration**
- For database schema details, see **3.3 Database Layer**
- For authentication mechanisms, see **3.4 Authentication and Authorization**
- For message rendering and UI components, see **4.2 Message System**
- For input handling and file attachments, see **4.3 Multimodal Input**

---

## System Overview

The chat system consists of two primary components: the `/api/chat` route handler on the server and the `ActiveChatProvider` context (utilizing the `useChat` hook) on the client. These work together to create a streaming, real-time chat experience with database persistence.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        ChatShell["ChatShell<br/>components/chat/shell.tsx"]
        ActiveChatProvider["ActiveChatProvider<br/>hooks/use-active-chat.tsx"]
        useChat["useChat Hook<br/>@ai-sdk/react"]
        DataStreamProvider["DataStreamProvider<br/>components/chat/data-stream-provider.tsx"]
    end
    
    subgraph "Server Layer"
        ChatAPI["POST /api/chat<br/>app/(chat)/api/chat/route.ts"]
        Auth["auth()<br/>app/(auth)/auth.ts"]
        RateLimit["checkIpRateLimit"]
    end
    
    subgraph "AI Layer"
        streamText["streamText()<br/>ai package"]
        getLanguageModel["getLanguageModel()<br/>lib/ai/providers.ts"]
        Tools["AI Tools<br/>getWeather, createDocument, etc."]
    end
    
    subgraph "Database Layer"
        saveChat["saveChat()"]
        saveMessages["saveMessages()"]
        getMessagesByChatId["getMessagesByChatId()"]
        updateMessage["updateMessage()"]
    end
    
    ChatShell --> ActiveChatProvider
    ActiveChatProvider --> useChat
    useChat -->|"POST /api/chat"| ChatAPI
    
    ChatAPI --> Auth
    ChatAPI --> RateLimit
    ChatAPI --> saveChat
    ChatAPI --> saveMessages
    ChatAPI --> streamText
    
    streamText --> getLanguageModel
    streamText --> Tools
    
    streamText -->|"SSE Stream"| useChat
    
    ChatAPI --> getMessagesByChatId
    ChatAPI --> updateMessage
```

**Sources:** [app/(chat)/api/chat/route.ts:70-256](), [hooks/use-active-chat.tsx:59-176](), [components/chat/shell.tsx:29-216]()

---

## Client-Side State Management

The frontend centralizes chat state through a combination of the AI SDK's `useChat` and custom hooks for UI behavior.

### Active Chat Context
The `ActiveChatProvider` [hooks/use-active-chat.tsx:59-176]() maintains the global state of the currently active conversation. It wraps the `useChat` hook to provide:
- **`chatId`**: Persisted UUID for the conversation [hooks/use-active-chat.tsx:74]().
- **`messages`**: Reactive array of `ChatMessage` objects [hooks/use-active-chat.tsx:101]().
- **`status`**: Connection and generation status (`submitted`, `streaming`, `ready`, etc.) [hooks/use-active-chat.tsx:104]().
- **`currentModelId`**: The selected AI model for the next interaction [hooks/use-active-chat.tsx:76]().

### Data Stream Management
- **`DataStreamProvider`**: Context that holds the raw `dataStream` parts and `waitingStatus` [components/chat/data-stream-provider.tsx:21-41]().
- **`DataStreamHandler`**: A headless component that listens to the `dataStream` and updates local artifact state or triggers history revalidation when specific signals (like `chat-title`) arrive [components/chat/data-stream-handler.tsx:11-91]().

### Custom Hooks
- **`useAutoResume`**: Handles resumable streams. If a user refreshes the page mid-stream, this hook triggers `resumeStream()` if the last message was from the user [hooks/use-auto-resume.ts:15-33](). It also handles `data-appendMessage` parts to sync state [hooks/use-auto-resume.ts:35-49]().

**Sources:** [hooks/use-active-chat.tsx:31-176](), [components/chat/data-stream-provider.tsx:21-41](), [components/chat/data-stream-handler.tsx:11-91](), [hooks/use-auto-resume.ts:15-50]()

---

## Server Architecture

### POST /api/chat Endpoint

The primary endpoint for chat message submission is implemented in `app/(chat)/api/chat/route.ts`. This handler processes incoming messages, orchestrates AI responses, and manages database persistence.

**Request Flow:**

```mermaid
flowchart TD
    Start["POST /api/chat"] --> ParseBody["Parse Request Body<br/>postRequestBodySchema.parse()"]
    ParseBody --> ValidateAuth["Validate Session<br/>await auth()"]
    ValidateAuth -->|"No session"| Return401["Return 401 Unauthorized"]
    ValidateAuth -->|"Session exists"| CheckRate["Check Rate Limit<br/>checkIpRateLimit()"]
    
    CheckRate -->|"Exceeded"| Return429["Return 429 Rate Limit"]
    CheckRate -->|"Within limit"| CheckChat["getChatById()"]
    
    CheckChat -->|"Chat exists"| VerifyOwnership["Verify userId matches"]
    CheckChat -->|"New chat"| CreateChat["saveChat()<br/>Generate title"]
    
    VerifyOwnership -->|"Mismatch"| Return403["Return 403 Forbidden"]
    VerifyOwnership -->|"Match"| LoadMessages["getMessagesByChatId()"]
    
    CreateChat --> SaveUserMsg["saveMessages()<br/>Save user message"]
    LoadMessages --> SaveUserMsg
    
    SaveUserMsg --> BuildPrompt["Build System Prompt<br/>systemPrompt()"]
    BuildPrompt --> StreamAI["streamText()<br/>with tools"]
    
    StreamAI --> StreamResponse["Stream SSE Response<br/>createUIMessageStreamResponse()"]
    StreamResponse --> SaveFinal["onFinish:<br/>saveMessages()"]
    
    SaveFinal --> End["Return Stream"]
```

**Key validation steps:**

1. **Request Parsing**: Validates request body using `postRequestBodySchema` [app/(chat)/api/chat/route.ts:75]().
2. **Authentication**: Ensures user is authenticated via `auth()` [app/(chat)/api/chat/route.ts:86]().
3. **Rate Limiting**: Checks IP-based limits [app/(chat)/api/chat/route.ts:101]() and message count against `entitlementsByUserType` [app/(chat)/api/chat/route.ts:105-112]().
4. **Ownership Verification**: For existing chats, verifies user owns the chat [app/(chat)/api/chat/route.ts:121-123]().
5. **Tool Approval Detection**: Determines if the request is continuing a tool approval flow by checking for the presence of the `messages` array [app/(chat)/api/chat/route.ts:114]().

**Sources:** [app/(chat)/api/chat/route.ts:70-133](), [lib/ai/entitlements.ts:15-15]()

### Message Persistence Strategy

The endpoint implements a dual-save pattern to ensure data durability:

| Save Point | Location | Purpose |
|------------|----------|---------|
| Pre-streaming | [app/(chat)/api/chat/route.ts:183-195]() | Save user message immediately to the database. |
| Post-streaming | [app/(chat)/api/chat/route.ts:311-322]() | Save complete AI response with all tool calls and reasoning in the `onFinish` callback. |

**Sources:** [app/(chat)/api/chat/route.ts:183-195](), [app/(chat)/api/chat/route.ts:311-322]()

### Streaming Response Construction

The endpoint uses `createUIMessageStream` and `streamText` from the AI SDK:

```typescript
// Simplified logic from app/(chat)/api/chat/route.ts
const stream = createUIMessageStream({
  execute: async ({ writer: dataStream }) => {
    const result = streamText({
      model: getLanguageModel(chatModel),
      system: systemPrompt({ requestHints, supportsTools }),
      messages: modelMessages,
      tools: {
        getWeather,
        createDocument: createDocument({ session, dataStream, modelId: chatModel }),
        // ... other tools
      },
    });
    
    dataStream.merge(result.toUIMessageStream({ sendReasoning: true }));
  },
  onFinish: async ({ messages: finishedMessages }) => {
    // Save to DB via saveMessages()
  }
});
```

**Stream components:**

| Component | Purpose | Source |
|-----------|---------|----------|
| `createUIMessageStream` | Orchestrates the UI-compatible message stream. | [app/(chat)/api/chat/route.ts:205]() |
| `streamText` | Core AI SDK function for generating text and tool calls. | [app/(chat)/api/chat/route.ts:255]() |
| `dataStream.merge` | Pipes AI model output into the custom data stream. | [app/(chat)/api/chat/route.ts:286]() |
| `onFinish` callback | Final hook to persist the completed conversation to the DB. | [app/(chat)/api/chat/route.ts:311]() |

**Sources:** [app/(chat)/api/chat/route.ts:205-322]()

---

## Tool Approval Flow

When AI tools require user interaction (e.g., weather lookup or document editing), the system implements a multi-step flow where the client provides approval status back to the server.

```mermaid
sequenceDiagram
    participant User
    participant Client as useChat (Client)
    participant API as /api/chat (Server)
    participant AI as Model
    
    User->>Client: "What's the weather?"
    Client->>API: POST { message: "What's the weather?" }
    API->>AI: streamText()
    AI-->>API: ToolCall: getWeather
    API-->>Client: Stream ToolCall (state: "aiding")
    Client->>User: Show "Allow/Deny" UI
    User->>Client: Clicks "Allow"
    Client->>API: POST { messages: [..., toolCall(state: "approval-responded")] }
    API->>AI: Continue with tool execution
    AI-->>API: Tool result + Final text
    API-->>Client: Final response
```

**Implementation Details:**
- **Client Identification**: The `transport` in `useChat` detects a tool continuation by checking if any message part has a state of `approval-responded` or `output-denied` [hooks/use-active-chat.tsx:152-161]().
- **Server Processing**: If `isToolApprovalFlow` is true, the server reconstructs `uiMessages` by merging the database state with the incoming approval states from the request body [app/(chat)/api/chat/route.ts:137-165]().

**Sources:** [app/(chat)/api/chat/route.ts:114-165](), [hooks/use-active-chat.tsx:152-175]()

---

## Database Persistence Layer

Persistence is handled via **Drizzle ORM** targeting a PostgreSQL database.

### Core Queries

The following functions are central to the chat system:

- `getChatById`: Retrieves chat metadata [app/(chat)/api/chat/route.ts:116]().
- `saveChat`: Initializes a new chat record [app/(chat)/api/chat/route.ts:126]().
- `saveMessages`: Batch inserts messages into the database [app/(chat)/api/chat/route.ts:183]().
- `getMessagesByChatId`: Retrieves the full history for a conversation [app/(chat)/api/chat/route.ts:124]().
- `updateMessage`: Updates specific message parts [app/(chat)/api/chat/route.ts:40]().

### Data Conversion

Since the database stores messages in a raw format, the system uses `convertToUIMessages` to transform `DBMessage` objects into `ChatMessage` types compatible with the AI SDK and frontend components [app/(chat)/api/chat/route.ts:138]().

**Sources:** [app/(chat)/api/chat/route.ts:31-46](), [lib/utils.ts:46-46]()

---

## Error Handling and Rate Limiting

The chat system uses a centralized `ChatbotError` class for consistent API responses.

- **Rate Limiting**: The server calls `checkIpRateLimit` using the Vercel `@vercel/functions` `ipAddress` helper [app/(chat)/api/chat/route.ts:101]().
- **Message Quotas**: Users are limited based on their `UserType` (e.g., `maxMessagesPerHour`) [app/(chat)/api/chat/route.ts:105-112]().
- **AI Gateway Errors**: The client catches specific AI Gateway errors (like missing credit cards) to show dedicated UI alerts [hooks/use-active-chat.tsx:121-122]().

**Sources:** [app/(chat)/api/chat/route.ts:70-112](), [hooks/use-active-chat.tsx:120-131](), [lib/errors.ts:43-43]()

---

# Page: AI Model Integration

# AI Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(chat)/actions.ts](app/(chat)/actions.ts)
- [artifacts/text/client.tsx](artifacts/text/client.tsx)
- [lib/ai/models.mock.ts](lib/ai/models.mock.ts)
- [lib/ai/models.ts](lib/ai/models.ts)
- [lib/ai/prompts.ts](lib/ai/prompts.ts)
- [lib/ai/providers.ts](lib/ai/providers.ts)

</details>



## Purpose and Scope

This document explains the AI model integration layer of the chatbot application, including model provisioning, the Vercel AI Gateway, model capabilities detection, and the prompt system. This architecture enables the application to work with multiple AI providers (DeepSeek, Moonshot AI, OpenAI, xAI) through a unified interface.

The application leverages the Vercel AI Gateway to provide a resilient and unified API for generating text and tool calls with various LLMs.

---

## Model Provisioning Architecture

The application uses a centralized provisioning system that abstracts provider-specific details and provides specialized model configurations for different use cases.

### Provisioning Functions

Two primary functions handle model provisioning:

| Function | Purpose | Default Model | File Location |
|----------|---------|---------------|---------------|
| `getLanguageModel(modelId)` | Main chat model selection | User-selected or `moonshotai/kimi-k2.5` | [lib/ai/providers.ts:20-26]() |
| `getTitleModel()` | Chat title generation | `moonshotai/kimi-k2.5` | [lib/ai/providers.ts:28-33]() |

The `getLanguageModel` function accepts a dynamic `modelId` parameter, allowing users to select their preferred model through the UI. The `getTitleModel` uses a fixed selection optimized for fast title generation [lib/ai/models.ts:3-9]().

**Sources:** [lib/ai/providers.ts:20-33](), [lib/ai/models.ts:1-9]()

### Model Provisioning Flow

```mermaid
flowchart TD
    ChatAPI["POST /api/chat"]
    TitleAction["generateTitleFromUserMessage"]
    
    GetLang["getLanguageModel(modelId)"]
    GetTitle["getTitleModel()"]
    
    EnvCheck{"isTestEnvironment?"}
    MockProv["myProvider<br/>(customProvider)"]
    GatewayProv["gateway.languageModel"]
    
    MockModels["Mock Models:<br/>chat-model<br/>title-model"]
    GatewayAPI["Vercel AI Gateway<br/>API"]
    
    ChatAPI --> GetLang
    TitleAction --> GetTitle
    
    GetLang --> EnvCheck
    GetTitle --> EnvCheck
    
    EnvCheck -->|"true"| MockProv
    EnvCheck -->|"false"| GatewayProv
    
    MockProv --> MockModels
    GatewayProv --> GatewayAPI
```

**Diagram: Model Provisioning Decision Tree**

The provisioning system branches based on the environment:
1. **Test Environment**: Returns mock models from a `myProvider` (using `customProvider`) defined in `lib/ai/providers.ts` using mock implementations from `lib/ai/models.mock.ts` [lib/ai/providers.ts:5-18]().
2. **Production/Dev Environment**: Routes directly to the Vercel AI Gateway using `gateway.languageModel` from the AI SDK [lib/ai/providers.ts:25-32]().

**Sources:** [lib/ai/providers.ts:5-34](), [lib/ai/models.mock.ts:121-122]()

---

## Vercel AI Gateway Integration

The application routes all AI requests through the Vercel AI Gateway. This provides unified access to multiple providers without managing individual API keys for each provider.

### Model Capabilities API

The application dynamically detects model capabilities (tools, vision, reasoning) by querying the AI Gateway metadata endpoints.

```mermaid
graph TB
    subgraph "Capabilities Detection (getCapabilities)"
        FetchMeta["fetch AI Gateway /endpoints"]
        MapCap["Map supported_parameters & input_modalities"]
    end
    
    subgraph "Model Registry (chatModels)"
        DeepSeekModel["deepseek/deepseek-v3.2"]
        KimiModel["moonshotai/kimi-k2.5"]
        GPTOSSModel["openai/gpt-oss-120b"]
        GrokModel["xai/grok-4.1-fast-non-reasoning"]
    end
    
    subgraph "AI Gateway Endpoints"
        GatewayV1["/v1/models/{id}/endpoints"]
    end
    
    FetchMeta --> GatewayV1
    DeepSeekModel --> FetchMeta
    KimiModel --> FetchMeta
    GPTOSSModel --> FetchMeta
    GrokModel --> FetchMeta
    MapCap --> UI["ModelSelector UI"]
```

**Diagram: Model Capability Mapping**

The `getCapabilities` function maps technical parameters like `tools`, `reasoning`, and `vision` from the gateway response to a standard `ModelCapabilities` object [lib/ai/models.ts:66-107](). It checks `supported_parameters` for `reasoning` and `tools`, and `input_modalities` for `image` [lib/ai/models.ts:95-97]().

**Sources:** [lib/ai/models.ts:11-15](), [lib/ai/models.ts:66-107]()

### Health and Availability

The application monitors model health via `getModelAvailability(modelId)`. It fetches status from the gateway and flags models as `impacted` if they fall below uptime thresholds (99%) or exceed latency thresholds (P50 > 10s, P95 > 30s) [lib/ai/models.ts:182-198](), [lib/ai/models.ts:200-229]().

**Sources:** [lib/ai/models.ts:182-229]()

---

## Model Registry (chatModels)

The application maintains a curated list of supported models in `lib/ai/models.ts`.

### ChatModel Type Definition

```typescript
export type ChatModel = {
  id: string;              // Provider/Model ID
  name: string;            // Display Name
  provider: string;        // Provider Category
  description: string;     // UI Description
  gatewayOrder?: string[]; // Fallback routing order
  reasoningEffort?: "none" | "minimal" | "low" | "medium" | "high";
};
```

**Sources:** [lib/ai/models.ts:17-24]()

### Supported Models

| Provider | Model ID | Name | Reasoning Effort | Gateway Order |
|----------|----------|------|------------------|---------------|
| deepseek | `deepseek/deepseek-v3.2` | DeepSeek V3.2 | N/A | bedrock, deepinfra |
| moonshotai | `moonshotai/kimi-k2.5` | Kimi K2.5 | N/A | fireworks, bedrock |
| openai | `openai/gpt-oss-20b` | GPT OSS 20B | low | groq, bedrock |
| openai | `openai/gpt-oss-120b` | GPT OSS 120B | low | fireworks, bedrock |
| xai | `xai/grok-4.1-fast-non-reasoning` | Grok 4.1 Fast | N/A | xai |

The default model for both chat and title generation is `moonshotai/kimi-k2.5` [lib/ai/models.ts:1-9]().

**Sources:** [lib/ai/models.ts:26-64]()

---

## Prompt System

The application uses a sophisticated prompt system to guide model behavior, particularly for artifacts and title generation.

### System Prompt Construction

The `systemPrompt` function dynamically assembles the prompt based on user location (request hints) and model capabilities [lib/ai/prompts.ts:66-80]().

- **Regular Prompt**: Sets basic helpfulness and conciseness [lib/ai/prompts.ts:47-49]().
- **Request Hints**: Injects user geography (city, country, lat/lon) via `getRequestPromptFromHints` [lib/ai/prompts.ts:58-64]().
- **Artifacts Prompt**: If the model `supportsTools`, it appends rules for using `createDocument`, `editDocument`, and `updateDocument` [lib/ai/prompts.ts:4-45]().

### Title Generation Prompt

The `titlePrompt` is used by the `generateTitleFromUserMessage` server action to summarize the initial interaction into a 2-5 word title [lib/ai/prompts.ts:121-131]().

- **Model**: `getTitleModel()` (Kimi K2.5) [app/(chat)/actions.ts:30]()
- **Implementation**: Uses `generateText` from the AI SDK with specific `gateway` routing options from `titleModel.gatewayOrder` [app/(chat)/actions.ts:28-35]().

### Specialized Prompts

- **Code Prompt**: Rules for generating executable snippets [lib/ai/prompts.ts:82-94]().
- **Sheet Prompt**: Requirements for CSV data generation [lib/ai/prompts.ts:96-104]().
- **Update Document Prompt**: Templates for rewriting existing artifacts based on `ArtifactKind` [lib/ai/prompts.ts:106-119]().

**Sources:** [lib/ai/prompts.ts:1-132](), [app/(chat)/actions.ts:23-40]()

---

## Model Selection and Persistence

The application allows users to switch models via the `ModelSelector` component. The selection is persisted using cookies.

- **Persistence**: The `saveChatModelAsCookie` server action stores the selected `modelId` in a cookie named `chat-model` [app/(chat)/actions.ts:18-21]().
- **Validation**: The `allowedModelIds` set ensures only registered models can be used [lib/ai/models.ts:156]().
- **Grouping**: Models are grouped by provider for the UI using `modelsByProvider` [lib/ai/models.ts:158-167]().

**Sources:** [app/(chat)/actions.ts:18-21](), [lib/ai/models.ts:152-167]()

---

# Page: Database Layer

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drizzle.config.ts](drizzle.config.ts)
- [lib/constants.ts](lib/constants.ts)
- [lib/db/migrate.ts](lib/db/migrate.ts)
- [lib/db/migrations/meta/_journal.json](lib/db/migrations/meta/_journal.json)
- [lib/db/queries.ts](lib/db/queries.ts)
- [lib/db/schema.ts](lib/db/schema.ts)
- [lib/db/utils.ts](lib/db/utils.ts)

</details>



## Purpose and Scope

This document describes the database layer of the chatbot application, including the schema definition (Drizzle ORM), entity relationships, query functions, and data access patterns. The application uses a PostgreSQL database (typically via Neon Serverless) to provide persistent storage for users, chats, messages, documents, and related entities.

The database layer is designed to support high-performance AI interactions, including message streaming, document versioning, and AI-generated suggestions.

---

## Technology Stack

The database layer is built on the following technologies:

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **ORM** | Drizzle ORM | Type-safe database client with schema definition and migrations [lib/db/queries.ts:14-15]() |
| **Database** | PostgreSQL | Primary relational data store [drizzle.config.ts:12]() |
| **Driver** | `postgres-js` | High-performance PostgreSQL client for Node.js [lib/db/queries.ts:15-16]() |
| **Migrations** | `drizzle-kit` | CLI for generating and running SQL migrations [drizzle.config.ts:8]() |

The database connection is initialized in `lib/db/queries.ts`:

```typescript
const client = postgres(process.env.POSTGRES_URL ?? "");
const db = drizzle(client);
```
**Sources:** [lib/db/queries.ts:36-37](), [drizzle.config.ts:8-15]()

---

## Database Schema

The schema is defined using Drizzle ORM's `pgTable` definitions in [lib/db/schema.ts]().

### Core Entities

#### User Table
The `user` table stores authentication credentials and profile information. It serves as the root owner for chats and documents [lib/db/schema.ts:14-24](). It supports both standard users and anonymous/guest users [lib/db/schema.ts:20]().

#### Chat Table
The `chat` table represents a conversation session. It includes a `visibility` field (`public` or `private`) to control sharing permissions [lib/db/schema.ts:28-38]().

#### Message Table (v2)
The `message` table (aliased as `Message_v2` in SQL) stores individual chat turns. It uses a `json` type for the `parts` and `attachments` columns to support complex structures like tool calls and reasoning [lib/db/schema.ts:42-51]().

#### Document Table
The `document` table supports the "Artifacts" feature. It uses a **composite primary key** `(id, createdAt)` to enable versioning—every edit creates a new row with the same `id` but a unique `createdAt` timestamp [lib/db/schema.ts:73-90]().

#### Suggestion Table
The `suggestion` table stores AI-generated edit suggestions for documents. It maintains a foreign key relationship to a specific version of a document via a composite foreign key on `(documentId, documentCreatedAt)` [lib/db/schema.ts:94-116]().

#### Stream Table
The `stream` table tracks active or historical streaming sessions associated with a chat, allowing for resumable streams [lib/db/schema.ts:120-136]().

---

## Entity Relationships

The following diagram maps the Natural Language concepts to the specific Code Entities defined in `lib/db/schema.ts`.

### Conceptual to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Account"]
        Conversation["Conversation/Chat"]
        ChatTurn["Message/Response"]
        Artifact["Document/Code/Sheet"]
        AISuggestion["AI Edit Suggestion"]
        ChatStream["Streaming Session"]
    end

    subgraph "Code Entity Space (lib/db/schema.ts)"
        userTable["user (pgTable)"]
        chatTable["chat (pgTable)"]
        messageTable["message (pgTable)"]
        documentTable["document (pgTable)"]
        suggestionTable["suggestion (pgTable)"]
        streamTable["stream (pgTable)"]
    end

    User --- userTable
    Conversation --- chatTable
    ChatTurn --- messageTable
    Artifact --- documentTable
    AISuggestion --- suggestionTable
    ChatStream --- streamTable
```
**Sources:** [lib/db/schema.ts:14-136]()

### Database Relationship Diagram
```mermaid
erDiagram
    "User" ||--o{ "Chat" : "owns (userId)"
    "User" ||--o{ "Document" : "owns (userId)"
    "Chat" ||--o{ "Message_v2" : "contains (chatId)"
    "Chat" ||--o{ "Vote_v2" : "has (chatId)"
    "Chat" ||--o{ "Stream" : "tracks (chatId)"
    "Message_v2" ||--o| "Vote_v2" : "rated (messageId)"
    "Document" ||--o{ "Suggestion" : "has (documentId, createdAt)"

    "User" {
        uuid id PK
        varchar email
        varchar password
        boolean isAnonymous
    }
    "Chat" {
        uuid id PK
        uuid userId FK
        varchar visibility
        text title
    }
    "Message_v2" {
        uuid id PK
        uuid chatId FK
        json parts
        json attachments
    }
    "Document" {
        uuid id PK
        timestamp createdAt PK
        text content
        varchar kind
    }
    "Stream" {
        uuid id PK
        uuid chatId FK
        timestamp createdAt
    }
```
**Sources:** [lib/db/schema.ts:14-136]()

---

## Data Access Patterns

All database interactions are abstracted into query functions within `lib/db/queries.ts`. These functions are marked as `server-only` to ensure they are never bundled into client-side code [lib/db/queries.ts:1]().

### Common Query Patterns

| Pattern | Code Entity / Function | Implementation Detail |
| :--- | :--- | :--- |
| **Cursor Pagination** | `getChatsByUserId` | Uses `startingAfter` or `endingBefore` with `createdAt` timestamps to fetch pages of history [lib/db/queries.ts:143-214]() |
| **Cascading Delete** | `deleteChatById` | Manually deletes related `vote`, `message`, and `stream` records before deleting the `chat` [lib/db/queries.ts:99-113]() |
| **Bulk Deletion** | `deleteAllChatsByUserId` | Collects all chat IDs for a user and performs batch deletions across all related tables [lib/db/queries.ts:115-141]() |
| **Message Persistence** | `saveMessages` | Performs a bulk insert of `DBMessage` objects [lib/db/queries.ts:231-239]() |
| **Guest User Creation** | `createGuestUser` | Generates a `guest-` prefixed email and hashed UUID password [lib/db/queries.ts:59-71]() |

### Code-to-Query Mapping
The following diagram illustrates how the system logic interfaces with specific query functions to interact with the underlying tables.

```mermaid
graph LR
    subgraph "Logic Layer"
        ChatRoute["/api/chat (POST)"]
        HistoryRoute["/api/history (GET)"]
    end

    subgraph "Query Layer (lib/db/queries.ts)"
        getChatById["getChatById()"]
        saveChat["saveChat()"]
        saveMessages["saveMessages()"]
        getChatsByUserId["getChatsByUserId()"]
    end

    subgraph "DB Layer (PostgreSQL)"
        ChatTable[("Chat Table")]
        MsgTable[("Message Table")]
    end

    ChatRoute --> getChatById
    ChatRoute --> saveChat
    ChatRoute --> saveMessages
    HistoryRoute --> getChatsByUserId

    saveChat --> ChatTable
    saveMessages --> MsgTable
    getChatsByUserId --> ChatTable
```
**Sources:** [lib/db/queries.ts:73-97, 143-214, 216-229, 231-239]()

---

## Migration Workflow

The project uses `drizzle-kit` for schema management and migrations.

### Configuration
The migration settings are defined in `drizzle.config.ts`, specifying the schema location and the output directory for SQL migration files (`./lib/db/migrations`) [drizzle.config.ts:8-15]().

### Migration Execution
Migrations are executed via the `lib/db/migrate.ts` script. This script:
1. Loads environment variables from `.env.local` [lib/db/migrate.ts:6-8]().
2. Establishes a single-use connection to the database with `max: 1` [lib/db/migrate.ts:16]().
3. Runs the `migrate` function from `drizzle-orm/postgres-js/migrator` using the files in `./lib/db/migrations` [lib/db/migrate.ts:22]().

The `_journal.json` file in the migrations directory tracks the history of applied migrations to ensure consistency [lib/db/migrations/meta/_journal.json:1-13]().

**Sources:** [drizzle.config.ts:8-15](), [lib/db/migrate.ts:10-27](), [lib/db/migrations/meta/_journal.json:1-13]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(auth)/actions.ts](app/(auth)/actions.ts)
- [app/(auth)/api/auth/[...nextauth]/route.ts](app/(auth)/api/auth/[...nextauth]/route.ts)
- [app/(auth)/api/auth/guest/route.ts](app/(auth)/api/auth/guest/route.ts)
- [app/(auth)/auth.config.ts](app/(auth)/auth.config.ts)
- [app/(auth)/auth.ts](app/(auth)/auth.ts)
- [app/(auth)/login/page.tsx](app/(auth)/login/page.tsx)
- [app/(auth)/register/page.tsx](app/(auth)/register/page.tsx)
- [app/(chat)/api/chat/schema.ts](app/(chat)/api/chat/schema.ts)
- [app/(chat)/api/files/upload/route.ts](app/(chat)/api/files/upload/route.ts)
- [app/layout.tsx](app/layout.tsx)
- [instrumentation-client.ts](instrumentation-client.ts)
- [lib/ai/entitlements.ts](lib/ai/entitlements.ts)
- [lib/editor/diff.js](lib/editor/diff.js)
- [lib/editor/functions.tsx](lib/editor/functions.tsx)
- [lib/editor/suggestions.tsx](lib/editor/suggestions.tsx)
- [lib/ratelimit.ts](lib/ratelimit.ts)
- [next.config.ts](next.config.ts)
- [vercel.json](vercel.json)

</details>



## Purpose and Scope

This page documents the authentication and authorization mechanisms that secure the chatbot application. It covers session management using NextAuth.js, route protection, ownership verification for resources, and rate limiting. The application implements a multi-layered security model supporting both registered users and guest sessions.

---

## Authentication Architecture

The application uses **NextAuth.js v5** (beta) for authentication. The configuration is split between a core configuration object in `auth.config.ts` and the initialization of the NextAuth handlers in `auth.ts`.

### Authentication Flow

The following diagram illustrates how a request is intercepted and how the system handles both authenticated users and guests.

```mermaid
sequenceDiagram
    participant Client
    participant ProxyMW as "proxy.ts (Middleware)"
    participant NextAuth as "next-auth/jwt"
    participant GuestAPI as "/api/auth/guest"
    participant App as "Next.js App Router"
    
    Client->>ProxyMW: "Request resource (e.g., /chat/123)"
    ProxyMW->>NextAuth: "getToken({ secret: AUTH_SECRET })"
    
    alt No token exists
        ProxyMW->>Client: "Redirect to /api/auth/guest"
        Client->>GuestAPI: "GET /api/auth/guest"
        GuestAPI->>Client: "Set Guest Cookie & Redirect"
    else Token exists
        NextAuth-->>ProxyMW: "Return JWT session"
        ProxyMW->>ProxyMW: "Check guestRegex.test(email)"
        
        alt Is registered & accessing /login or /register
            ProxyMW->>Client: "Redirect to /"
        else Normal request
            ProxyMW->>App: "NextResponse.next()"
        end
    end
```

**Sources:** [app/(auth)/auth.config.ts:5-14](), [app/(auth)/auth.ts:1-98](), [app/layout.tsx:77-82]()

---

## Proxy Middleware

The middleware in `proxy.ts` acts as a global guard. It is configured via a matcher to intercept specific routes including the root, chat IDs, and API paths.

### Route Protection Logic

| Route Pattern | Auth Required | Behavior |
|--------------|------------------------|----------|
| `/ping` | No | Returns "pong" immediately |
| `/api/auth/*` | No | Pass-through for NextAuth internals |
| `/login`, `/register` | No | Redirects to `/` if user is already registered |
| All other routes | Yes | Redirects to `/api/auth/guest` if no token is found |

### Guest User Pattern

Guest users are automatically provisioned when an unauthenticated user hits a protected route.
- **Identification**: Guest users are identified by an email matching a specific pattern (typically `guest-` prefix).
- **Redirection**: The middleware encodes the original path as `redirectUrl` to ensure the user returns to their intended page after guest session creation.
- **Provisioning**: The `authorize` callback for the `guest` provider (or a dedicated endpoint like `/api/auth/guest`) handles the creation of a temporary user record.

**Sources:** [app/(auth)/auth.config.ts:8-11](), [app/(auth)/api/auth/guest/route.ts:1-20]()

---

## Authorization System

Authorization is verified at the API and Page levels to ensure users only access their own data.

### User Types and Entitlements

The application defines limits based on the user's status via the `UserType` ("guest" or "regular"). These are stored in `entitlementsByUserType`.

| User Type | `maxMessagesPerHour` |
|-----------|---------------------|
| `guest` | 10 |
| `regular` | 10 |

**Sources:** [lib/ai/entitlements.ts:7-14](), [app/(auth)/auth.ts:9-24]()

### API Route Authorization (POST /api/chat)

The chat endpoint performs several checks before allowing a message to be processed by the AI.

```mermaid
flowchart TD
    Start["POST /api/chat"] --> AuthCheck["auth() call"]
    AuthCheck -->|No Session| Unauthorized["401 Unauthorized"]
    AuthCheck -->|Session Found| RateLimit["checkIpRateLimit(ip)"]
    
    RateLimit -->|Exceeded| RateError["429 Rate Limit"]
    RateLimit -->|OK| Ownership{"Chat ID provided?"}
    
    Ownership -->|Yes| GetChat["getChatById(id)"]
    GetChat --> VerifyOwner{"chat.userId === session.user.id?"}
    VerifyOwner -->|No| Forbidden["403 Forbidden"]
    VerifyOwner -->|Yes| Process["Stream AI Response"]
    
    Ownership -->|No| Process
```

**Sources:** [lib/ratelimit.ts:22-48](), [app/(chat)/api/chat/route.ts:1-100](), [app/(chat)/api/files/upload/route.ts:19-23]()

---

## Implementation Details

### Session Management

The application uses a custom `auth()` function exported from `app/(auth)/auth.ts` to retrieve the session in Server Components and Route Handlers.

- **Server-side session**: Used in layout shells to pass user data to sidebars or headers.
- **Client-side session**: Used in `login` and `register` pages via `useSession()` to refresh the UI state after authentication [app/(auth)/login/page.tsx:23-39](), [app/(auth)/register/page.tsx:22-40]().
- **Session Provider**: Wrapped at the root level in `layout.tsx` to provide context to client components [app/layout.tsx:77-82]().

### Registration and Login Actions

Authentication is handled via Next.js Server Actions in `app/(auth)/actions.ts`.

- **Login**: Validates credentials using `authFormSchema` (Zod) and calls `signIn("credentials", ...)` [app/(auth)/actions.ts:18-42]().
- **Register**: Checks if a user exists via `getUser`, creates a new entry via `createUser`, and then signs them in [app/(auth)/actions.ts:54-84]().
- **Password Security**: Password verification and user lookup are handled within the `authorize` callback of the `CredentialsProvider` in `auth.ts`.

**Sources:** [app/(auth)/actions.ts:1-84](), [app/(auth)/login/page.tsx:18-20](), [app/(auth)/register/page.tsx:17-20](), [app/(auth)/auth.ts:41-71]()

### Rate Limiting (Redis)

A Redis-backed rate limiter is implemented in `lib/ratelimit.ts` to prevent abuse of the chat API based on the user's IP address.

- **Key Pattern**: `ip-rate-limit:${ip}` [lib/ratelimit.ts:33]().
- **Window**: 1 hour (`TTL_SECONDS = 3600`) [lib/ratelimit.ts:7]().
- **Limit**: 10 messages per hour (`MAX_MESSAGES = 10`) [lib/ratelimit.ts:6]().
- **Behavior**: Throws a `ChatbotError("rate_limit:chat")` when exceeded [lib/ratelimit.ts:41](). It only activates in production environments [lib/ratelimit.ts:23]().

**Sources:** [lib/ratelimit.ts:6-48]()

---

## Security Integration

### BotId Protection

The application uses `botid` to protect specific high-value endpoints from automated bots.
- **Client Initialization**: Configured in `instrumentation-client.ts` to protect `POST /api/chat` [instrumentation-client.ts:3-10]().
- **Config Integration**: Wrapped in `next.config.ts` using `withBotId` [next.config.ts:54]().

### UI Integration

The `AuthForm` and `SubmitButton` components are used to provide a consistent interface for login and registration. These components handle the `isSuccessful` state to show loading or success indicators during the `useActionState` lifecycle [app/(auth)/login/page.tsx:41-63](), [app/(auth)/register/page.tsx:43-63]().

---

## Summary of Key Classes/Functions

| Entity | Location | Role |
|--------|----------|------|
| `auth` | [app/(auth)/auth.ts:35]() | NextAuth helper to retrieve session in server context. |
| `checkIpRateLimit` | [lib/ratelimit.ts:22]() | Redis-based IP rate limiting logic. |
| `login` / `register` | [app/(auth)/actions.ts:18,54]() | Server actions for user lifecycle management. |
| `entitlementsByUserType` | [lib/ai/entitlements.ts:7]() | Configuration for user-specific constraints. |
| `initBotId` | [instrumentation-client.ts:3]() | Client-side bot protection setup. |
| `authConfig` | [app/(auth)/auth.config.ts:5]() | Base NextAuth configuration (shared between middleware and server). |

**Sources:** [lib/ratelimit.ts:22](), [app/(auth)/actions.ts:18,54](), [lib/ai/entitlements.ts:7](), [instrumentation-client.ts:3](), [app/(auth)/auth.ts:35](), [app/(auth)/auth.config.ts:5](), [next.config.ts:54]()

---

# Page: Core Features

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(chat)/chat/[id]/page.tsx](app/(chat)/chat/[id]/page.tsx)
- [app/(chat)/layout.tsx](app/(chat)/layout.tsx)
- [app/(chat)/page.tsx](app/(chat)/page.tsx)
- [proxy.ts](proxy.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document provides an overview of the main user-facing features of the chatbot application. It serves as an introduction to the five primary feature areas that enable users to interact with AI models through a conversational interface.

For detailed architectural information about the chat system's server and client implementation, see [Chat System Core](#3.1). For information about database operations and data models, see [Database Layer](#3.3). For specific API endpoint documentation, see [API Reference](#5).

## Purpose and Scope

This section covers the functional capabilities available to end users of the chatbot application. The core features include:

1.  **Chat Interface** - Conversational UI with history and navigation. For details, see [Chat Interface](#4.1).
2.  **Message System** - Message rendering, voting, and multi-branch conversations. For details, see [Message System](#4.2).
3.  **Multimodal Input** - Text and file-based input with model selection and slash commands. For details, see [Multimodal Input](#4.3).
4.  **AI Tools and Function Calling** - AI-initiated actions like weather lookup and document manipulation. For details, see [AI Tools and Function Calling](#4.4).
5.  **Artifacts and Document Editing** - Real-time collaborative document editing and versioning. For details, see [Artifacts and Document Editing](#4.5).

## Feature Component Architecture

The following diagram shows how the main user-facing features map to React components and the high-level layout structure defined in the application shell.

```mermaid
graph TB
    subgraph "Layout Shell [app/(chat)/layout.tsx]"
        SidebarProvider["SidebarProvider [components/ui/sidebar]"]
        AppSidebar["AppSidebar [components/chat/app-sidebar]"]
        ActiveChatProvider["ActiveChatProvider [hooks/use-active-chat]"]
        ChatShell["ChatShell [components/chat/shell]"]
    end

    subgraph "User-Facing Features"
        ChatFeature["Chat Interface"]
        MessageFeature["Message System"]
        InputFeature["Multimodal Input"]
        ArtifactFeature["Artifacts"]
    end
    
    subgraph "Core Components"
        Messages["Messages [components/chat/messages]"]
        MultimodalInput["MultimodalInput [components/chat/multimodal-input]"]
        Artifact["Artifact [components/chat/artifact]"]
    end
    
    SidebarProvider --> AppSidebar
    SidebarProvider --> ActiveChatProvider
    ActiveChatProvider --> ChatShell
    
    ChatFeature --> ChatShell
    MessageFeature --> Messages
    InputFeature --> MultimodalInput
    ArtifactFeature --> Artifact
    
    ChatShell --> Messages
    ChatShell --> MultimodalInput
    ChatShell --> Artifact
```

**Sources:** [app/(chat)/layout.tsx:28-53](), [components/chat/shell.tsx:1-50]()

## Feature-to-Code Mapping

The table below maps each feature to its primary implementation components and the context providers that manage their state:

| Feature | Primary Components | Context / State Management |
| :--- | :--- | :--- |
| **Chat Interface** | `ChatShell`, `AppSidebar`, `ChatHeader` | `ActiveChatProvider` [hooks/use-active-chat.tsx](), `SidebarProvider` |
| **Message System** | `Messages`, `PreviewMessage`, `MessageReasoning` | `useChat` (@ai-sdk/react), `DataStreamProvider` |
| **Multimodal Input** | `MultimodalInput`, `ModelSelector` | `useState` for attachments, `saveChatModelAsCookie` |
| **AI Tools** | `Tool` (ai-elements), `Weather` | `POST /api/chat` tool registration |
| **Artifacts** | `Artifact`, `DocumentPreview`, `Toolbar` | `DataStreamProvider` [components/chat/data-stream-provider.tsx]() |

**Sources:** [app/(chat)/layout.tsx:5-9](), [app/(chat)/layout.tsx:45-47]()

## Core User Flow

The following diagram illustrates how a user interaction flows through the system, from the initial input to the execution of AI tools and artifact rendering.

```mermaid
sequenceDiagram
    participant User
    participant Input as "MultimodalInput [components/chat/multimodal-input]"
    participant Shell as "ChatShell [components/chat/shell]"
    participant Stream as "DataStreamProvider [components/chat/data-stream-provider]"
    participant API as "ChatAPI [app/api/chat/route.ts]"
    participant Artifact as "Artifact [components/chat/artifact]"
    
    User->>Input: Submit message (text/files)
    Input->>Shell: Trigger useChat append()
    Shell->>API: POST /api/chat
    
    loop Stream Processing
        API-->>Stream: textDelta / toolCall / data
        Stream-->>Shell: Update UI via useChat
        alt Artifact Tool Call
            Stream-->>Artifact: codeDelta / textDelta
            Artifact-->>User: Render real-time preview
        end
    end
    
    API-->>Shell: Finish stream & persist to DB
```

**Sources:** [app/(chat)/layout.tsx:19-23](), [app/(chat)/layout.tsx:45-48]()

## Feature Integration Points

The features are integrated through several key mechanisms:

### 1. Application Shell and Layout
The `Layout` component in `app/(chat)/layout.tsx` establishes the environment for all features. It wraps the application in a `DataStreamProvider` to handle real-time updates and an `ActiveChatProvider` to manage the state of the current conversation [app/(chat)/layout.tsx:19-47]().

### 2. Side Navigation and History
The `AppSidebar` component provides access to chat history and user settings. It is integrated into the `SidebarProvider` layout, allowing for a collapsible navigation experience that works in tandem with the main `ChatShell` [app/(chat)/layout.tsx:33-35]().

### 3. Real-time Data Streaming
The `DataStreamProvider` is critical for features like Artifacts and AI Tools. It listens for deltas (like `codeDelta` or `textDelta`) sent from the server and distributes them to the relevant UI components, enabling "live" document editing and tool execution feedback [app/(chat)/layout.tsx:19-23]().

### 4. Authentication and Access Control
Access to features is governed by the `proxy` middleware, which ensures that only authenticated users (including guest accounts) can access chat routes [proxy.ts:16-30](). This protects user history and private artifacts.

**Sources:** [app/(chat)/layout.tsx:1-53](), [proxy.ts:5-39]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(chat)/layout.tsx](app/(chat)/layout.tsx)
- [components/chat/app-sidebar.tsx](components/chat/app-sidebar.tsx)
- [components/chat/chat-header.tsx](components/chat/chat-header.tsx)
- [components/chat/document-skeleton.tsx](components/chat/document-skeleton.tsx)
- [components/chat/greeting.tsx](components/chat/greeting.tsx)
- [components/chat/shell.tsx](components/chat/shell.tsx)
- [components/chat/sidebar-history-item.tsx](components/chat/sidebar-history-item.tsx)
- [components/chat/sidebar-history.tsx](components/chat/sidebar-history.tsx)
- [components/chat/sidebar-user-nav.tsx](components/chat/sidebar-user-nav.tsx)
- [components/chat/visibility-selector.tsx](components/chat/visibility-selector.tsx)
- [hooks/use-chat-visibility.ts](hooks/use-chat-visibility.ts)
- [proxy.ts](proxy.ts)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This document describes the main chat interface that users interact with when conversing with the AI. It covers the `ChatShell` component structure, the `ActiveChatProvider` context, `ChatHeader` navigation controls, sidebar history management, and chat visibility settings. This page also details the `SidebarShell` layout which orchestrates the sidebar and main content area.

---

## Overview

The chat interface is implemented as a full-screen layout consisting of several primary areas:

| Area | Component | Purpose |
|------|-----------|---------|
| Layout Wrapper | `SidebarShell` | Manages the `SidebarProvider` and `SidebarInset` for the application layout [app/(chat)/layout.tsx:28-53](). |
| Navigation Context | `ActiveChatProvider` | Provides a global context for tracking the currently active chat state [hooks/use-active-chat.tsx:11-35](). |
| Shell Container | `ChatShell` | The primary client-side orchestrator for chat UI, messages, and input [components/chat/shell.tsx:29-216](). |
| Header | `ChatHeader` | Displays navigation controls and visibility selector [components/chat/chat-header.tsx:13-77](). |
| Sidebar | `AppSidebar` | Shows chat history, user navigation, and global actions [components/chat/app-sidebar.tsx:47-179](). |
| Content Display | `Messages` | Renders the list of conversation turns and tool outputs [components/chat/messages.tsx:23-108](). |

The interface is responsive, utilizing the `SidebarProvider` to manage collapse states, which are persisted via cookies [app/(chat)/layout.tsx:30-33]().

**Sources:** [app/(chat)/layout.tsx:28-53](), [components/chat/shell.tsx:29-216](), [hooks/use-active-chat.tsx:11-35]()

---

## Component Architecture

The following diagram maps the high-level UI regions to their respective code entities and state hooks.

### UI to Code Entity Mapping
```mermaid
graph TB
    subgraph "Layout & Shell (app/(chat)/layout.tsx)"
        SidebarShell["SidebarShell"]
        SidebarProvider["SidebarProvider (ui/sidebar.tsx)"]
        SidebarInset["SidebarInset (ui/sidebar.tsx)"]
        ChatShell["ChatShell (components/chat/shell.tsx)"]
    end
    
    subgraph "Navigation (components/chat/)"
        AppSidebar["AppSidebar (app-sidebar.tsx)"]
        ChatHeader["ChatHeader (chat-header.tsx)"]
        SidebarHistory["SidebarHistory (sidebar-history.tsx)"]
    end
    
    subgraph "Core Chat Logic"
        ActiveChatProvider["ActiveChatProvider (hooks/use-active-chat.tsx)"]
        Messages["Messages (components/chat/messages.tsx)"]
        MultimodalInput["MultimodalInput (components/chat/multimodal-input.tsx)"]
        Artifact["Artifact (components/chat/artifact.tsx)"]
    end
    
    subgraph "Hooks & State"
        useActiveChat["useActiveChat (hooks/use-active-chat.tsx)"]
        useChatVisibility["useChatVisibility (hooks/use-chat-visibility.ts)"]
    end
    
    SidebarShell --> SidebarProvider
    SidebarProvider --> AppSidebar
    SidebarProvider --> SidebarInset
    SidebarInset --> ActiveChatProvider
    ActiveChatProvider --> ChatShell
    
    ChatShell --> ChatHeader
    ChatShell --> Messages
    ChatShell --> MultimodalInput
    ChatShell --> Artifact
    
    AppSidebar --> SidebarHistory
    ChatShell --> useActiveChat
    ChatHeader --> useChatVisibility
```
**Sources:** [app/(chat)/layout.tsx:28-53](), [components/chat/shell.tsx:29-216](), [hooks/use-active-chat.tsx:11-35](), [hooks/use-chat-visibility.ts:13-19]()

---

## SidebarShell and Layout

The `SidebarShell` is a server component defined in `app/(chat)/layout.tsx` that wraps the chat application. It handles initial session fetching and sidebar state persistence.

- **Session Management**: It calls `auth()` to retrieve the current user session for the `AppSidebar` [app/(chat)/layout.tsx:29]().
- **State Persistence**: It reads the `sidebar_state` cookie to determine if the sidebar should be open or collapsed by default [app/(chat)/layout.tsx:30-33]().
- **Providers**: It wraps children in the `ActiveChatProvider`, which tracks the currently active chat session and exposes chat controls [app/(chat)/layout.tsx:45-47]().
- **Global UI**: Renders the `Toaster` for notifications and the `ChatShell` for layout consistency [app/(chat)/layout.tsx:36-46]().

**Sources:** [app/(chat)/layout.tsx:28-53]()

---

## ChatShell Component

The `ChatShell` is the primary client-side component for the chat interface. It consumes the `useActiveChat` hook to manage the state of the conversation and coordinates the rendering of messages, inputs, and artifacts.

### Key Implementation Details
- **Dynamic Layout**: Adjusts the width of the message area based on whether an `Artifact` is visible [components/chat/shell.tsx:117-120]().
- **Message Editing**: Manages the `editingMessage` state, allowing users to modify previous turns. It uses `submitEditedMessage` to trigger a conversation branch or update [components/chat/shell.tsx:89-103]().
- **Reset Logic**: When the `chatId` changes, it resets local state including artifacts, attachments, and stops any active streams [components/chat/shell.tsx:62-70]().
- **Gateway Activation**: Includes an `AlertDialog` to prompt users (or owners) to activate the Vercel AI Gateway if credit card validation is required [components/chat/shell.tsx:193-214]().

**Sources:** [components/chat/shell.tsx:29-216](), [hooks/use-active-chat.tsx:11-35]()

---

## Chat Visibility Settings

Visibility determines whether a chat is restricted to the owner or viewable by anyone with the link. This is managed by the `useChatVisibility` hook and the `VisibilitySelector` component.

### Data Flow for Visibility Updates
```mermaid
sequenceDiagram
    participant User
    participant VisibilitySelector as "VisibilitySelector (UI)"
    participant useChatVisibility as "useChatVisibility (Hook)"
    participant Action as "updateChatVisibility (Server Action)"
    participant DB as "Database (Drizzle)"

    User->>VisibilitySelector: Select "Public"
    VisibilitySelector->>useChatVisibility: setVisibilityType("public")
    useChatVisibility->>useChatVisibility: Update local SWR cache (Optimistic)
    useChatVisibility->>Action: updateChatVisibility({ chatId, visibility })
    Action->>DB: UPDATE chats SET visibility = 'public'
    DB-->>Action: Success
    Action-->>useChatVisibility: Result
```
- **Optimistic Updates**: The hook uses `mutate` from SWR to update the sidebar history immediately before the server action completes [hooks/use-chat-visibility.ts:45-46]().
- **History Sync**: It attempts to find the chat in the cached history to provide the correct current visibility state [hooks/use-chat-visibility.ts:33-42]().
- **Persistence**: The server action `updateChatVisibility` persists the change to the database [hooks/use-chat-visibility.ts:48-51]().

**Sources:** [hooks/use-chat-visibility.ts:13-55](), [components/chat/visibility-selector.tsx:87-141]()

---

## Sidebar and Chat History

The `AppSidebar` (located at `components/chat/app-sidebar.tsx`) provides the primary navigation for the application.

### Sidebar History
The `SidebarHistory` component handles the display of previous conversations grouped by date (Today, Yesterday, Last Week, etc.) [components/chat/sidebar-history.tsx:47-78]().
- **Pagination**: It uses `useSWRInfinite` with the `getChatHistoryPaginationKey` to load chats lazily as the user scrolls [components/chat/sidebar-history.tsx:106-116]().
- **Deletion**: Supports individual chat deletion [components/chat/sidebar-history.tsx:130-155]() and "Delete All" functionality for authenticated users [components/chat/app-sidebar.tsx:70-82]().

### Authentication & Guest Access
The `SidebarUserNav` displays user information. If the user is a guest (determined by `guestRegex`), they are prompted to login to save chats [components/chat/sidebar-user-nav.tsx:38-60](). The `proxy.ts` middleware handles the redirection of unauthenticated users to guest accounts [proxy.ts:24-30]().

**Sources:** [components/chat/app-sidebar.tsx:47-179](), [components/chat/sidebar-history.tsx:101-232](), [components/chat/sidebar-user-nav.tsx:33-124](), [proxy.ts:5-39]()

---

## ChatHeader Component

The `ChatHeader` component provides context-aware controls at the top of the chat interface.

- **Sidebar Trigger**: Includes a `SidebarTrigger` to toggle the navigation drawer [components/chat/chat-header.tsx:35]().
- **Visibility Selector**: Renders the `VisibilitySelector` if the chat is not in `isReadonly` mode, allowing the owner to toggle privacy settings [components/chat/chat-header.tsx:45-51]().
- **Navigation**: Includes a "New Chat" button that navigates the user back to the root path [components/chat/chat-header.tsx:57-73]().

**Sources:** [components/chat/chat-header.tsx:13-77](), [components/chat/visibility-selector.tsx:87-141]()

---

# Page: Message System

# Message System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [biome.jsonc](biome.jsonc)
- [components/chat/data-stream-provider.tsx](components/chat/data-stream-provider.tsx)
- [components/chat/message-actions.tsx](components/chat/message-actions.tsx)
- [components/chat/message-editor.tsx](components/chat/message-editor.tsx)
- [components/chat/message.tsx](components/chat/message.tsx)
- [components/chat/messages.tsx](components/chat/messages.tsx)
- [components/chat/preview-attachment.tsx](components/chat/preview-attachment.tsx)
- [hooks/use-active-chat.tsx](hooks/use-active-chat.tsx)
- [hooks/use-messages.tsx](hooks/use-messages.tsx)
- [hooks/use-scroll-to-bottom.tsx](hooks/use-scroll-to-bottom.tsx)
- [lib/types.ts](lib/types.ts)

</details>



## Purpose and Scope

The Message System is responsible for rendering conversation messages in the chat interface, including text content, file attachments, reasoning traces, and AI tool invocations. This system handles both user and assistant messages with different presentation styles, interactive actions (voting, editing, copying), and streaming updates. It also supports multi-branch conversations and specialized "thinking" states for AI models.

For information about the chat interface container and layout, see [Chat Interface](4.1). For details on how users compose messages, see [Multimodal Input](4.3). For specifics on AI tool execution, see [AI Tools and Function Calling](4.4).

---

## Message Data Structure

Messages in the system are represented as `ChatMessage` objects, which extend the AI SDK's `UIMessage` type.

### Message Part Types

Messages are composed of `parts`, each with a specific type and content defined in `CustomUIDataTypes` and `ChatTools`.

| Part Type | Description | Role |
|-----------|-------------|------|
| `text` | Plain text content | Both |
| `file` | File attachment metadata | User |
| `reasoning` | Extended thinking/reasoning trace | Assistant |
| `tool-call` | AI tool invocation (e.g., `getWeather`, `createDocument`) | Assistant |

**Sources:** [lib/types.ts:10-57](), [components/chat/message.tsx:107-109]()

---

## Component Architecture

### Messages Container Hierarchy

```mermaid
graph TB
    Messages["Messages<br/>(components/chat/messages.tsx)"]
    PreviewMessage["PreviewMessage<br/>(components/chat/message.tsx)"]
    ThinkingMessage["ThinkingMessage<br/>(components/chat/message.tsx)"]
    MessageBranch["MessageBranch<br/>(components/ai-elements/message.tsx)"]
    
    MessageContent["MessageContent<br/>(components/ai-elements/message.tsx)"]
    MessageActions["MessageActions<br/>(components/chat/message-actions.tsx)"]
    MessageEditor["submitEditedMessage<br/>(components/chat/message-editor.tsx)"]
    MessageReasoning["MessageReasoning<br/>(components/chat/message-reasoning.tsx)"]
    PreviewAttachment["PreviewAttachment<br/>(components/chat/preview-attachment.tsx)"]
    
    Tool["Tool<br/>(components/ai-elements/tool.tsx)"]
    Weather["Weather<br/>(components/chat/weather.tsx)"]
    DocumentPreview["DocumentPreview<br/>(components/chat/document-preview.tsx)"]
    
    Messages --> PreviewMessage
    Messages --> ThinkingMessage
    
    PreviewMessage --> MessageBranch
    MessageBranch --> MessageContent
    PreviewMessage --> MessageActions
    PreviewMessage --> MessageEditor
    PreviewMessage --> MessageReasoning
    PreviewMessage --> PreviewAttachment
    PreviewMessage --> Tool
    PreviewMessage --> Weather
    PreviewMessage --> DocumentPreview
```

**Diagram: Message Component Hierarchy**

**Sources:** [components/chat/messages.tsx:82-108](), [components/chat/message.tsx:84-362](), [components/chat/message-actions.tsx:14-211]()

---

## Messages Container

The `Messages` component serves as the primary list container. It utilizes the `useMessages` hook to manage the lifecycle of the message list.

- **Scrolling behavior**: Managed by `useScrollToBottom` ([hooks/use-scroll-to-bottom.tsx:3-124]()). It uses a `MutationObserver` to detect new messages and a `ResizeObserver` to handle streaming text height changes ([hooks/use-scroll-to-bottom.tsx:79-91]()).
- **Auto-scroll Logic**: Auto-scroll is active by default but pauses if the user manually scrolls up ([hooks/use-scroll-to-bottom.tsx:40-51]()).
- **Message list rendering**: Maps over the `messages` array, rendering `PreviewMessage` for each entry ([components/chat/messages.tsx:82-104]()).

**Sources:** [components/chat/messages.tsx:41-131](), [hooks/use-messages.tsx:6-39](), [hooks/use-scroll-to-bottom.tsx:79-91]()

---

## PreviewMessage Component

The `PreviewMessage` component ([components/chat/message.tsx:84-362]()) handles the layout and conditional rendering of message parts.

### Message Flow Diagram

```mermaid
flowchart TD
    Start["PurePreviewMessage<br/>Render"]
    
    CheckRole{"message.role"}
    
    UserLayout["User Layout<br/>(right-aligned)"]
    AssistantLayout["Assistant Layout<br/>(left-aligned, avatar)"]
    
    RenderAttachments["Render Attachments<br/>PreviewAttachment"]
    
    IterateParts["Iterate message.parts"]
    
    CheckPartType{"part.type"}
    
    TextPart["Text Part<br/>MessageContent + MessageResponse"]
    ReasoningPart["Reasoning Part<br/>MessageReasoning"]
    ToolPart["Tool Part<br/>Weather/Document/Tool"]
    
    CheckMode{"mode === 'edit'"}
    EditMode["MessageEditor"]
    ViewMode["MessageContent"]
    
    Start --> CheckRole
    CheckRole -->|user| UserLayout
    CheckRole -->|assistant| AssistantLayout
    
    UserLayout --> RenderAttachments
    AssistantLayout --> RenderAttachments
    
    RenderAttachments --> IterateParts
    
    IterateParts --> CheckPartType
    
    CheckPartType -->|text| CheckMode
    CheckPartType -->|reasoning| ReasoningPart
    CheckPartType -->|tool-getWeather| ToolPart
    
    CheckMode -->|edit| EditMode
    CheckMode -->|view| ViewMode
```

**Diagram: PreviewMessage Rendering Flow**

**Sources:** [components/chat/message.tsx:84-362](), [components/chat/message.tsx:113-114]()

---

## Multi-Branch Conversations

Multi-branch conversations are supported when users edit previous messages, creating new alternative paths in the chat history.

- **Branch Navigation**: Handled by components in `components/ai-elements/message.tsx`.
- **State Management**: The `useChat` hook from `@ai-sdk/react` manages the underlying message array, while `ActiveChatProvider` handles the selection and persistence of specific chat branches via the `chatId` ([hooks/use-active-chat.tsx:74-112]()).

**Sources:** [hooks/use-active-chat.tsx:31-176](), [components/chat/message-editor.tsx:7-33]()

---

## Message Part Rendering

### Text and Markdown
Text parts are rendered using the `MessageResponse` component ([components/chat/message.tsx:186]()), which sanitizes input text via `sanitizeText` ([lib/utils.ts:18]()).

### File Attachments
User message attachments are extracted from the `parts` array where `type === 'file'` and rendered via `PreviewAttachment` ([components/chat/message.tsx:107-142]()).

### Reasoning
Reasoning parts ([components/chat/message.tsx:162-174]()) are displayed using `MessageReasoning`. Multiple reasoning parts within a single message are merged into a single trace for rendering ([components/chat/message.tsx:144-156]()).

### Tool Calls
Tool calls are rendered based on their specific tool name:
- **`getWeather`**: Renders the `Weather` component or `ToolApprovalActions` if permission is required ([components/chat/message.tsx:191-240]()).
- **`createDocument` / `updateDocument`**: Renders `DocumentPreview` ([components/chat/message.tsx:264-310]()).

**Sources:** [components/chat/message.tsx:144-343](), [lib/types.ts:23-28]()

---

## Message Actions and Editing

The `MessageActions` component ([components/chat/message-actions.tsx:14-197]()) provides the following capabilities:

- **Copy**: Extracts text from message parts and copies to clipboard using `useCopyToClipboard` ([components/chat/message-actions.tsx:30-44]()).
- **Voting**: Assistant messages can be upvoted or downvoted. This triggers a `PATCH` request to `/api/vote` and performs an optimistic update of the SWR cache ([components/chat/message-actions.tsx:46-134]()).
- **Editing**: User messages can be edited. This triggers the `onEdit` callback provided to `PreviewMessage` ([components/chat/message.tsx:105]()).

### Message Editing Flow
When a user submits an edited message:
1. `deleteTrailingMessages` server action is called to remove subsequent messages from the database to maintain consistency ([components/chat/message-editor.tsx:18]()).
2. `setMessages` updates the local UI state with the new content ([components/chat/message-editor.tsx:20-30]()).
3. `regenerate()` is called to trigger a new AI response based on the edited input ([components/chat/message-editor.tsx:32]()).

**Sources:** [components/chat/message-actions.tsx:14-197](), [components/chat/message-editor.tsx:7-33]()

---

## Thinking and Waiting States

The system handles several intermediate states while waiting for model responses:

- **ThinkingMessage**: Rendered in the `Messages` list when a request is `submitted` but the assistant has not started responding ([components/chat/messages.tsx:106-108]()).
- **WaitingStatus**: Provides granular feedback during long-running processes (e.g., "thinking", "health check"). This is streamed via `data-waiting-status` parts and managed by `DataStreamProvider` ([components/chat/data-stream-provider.tsx:13-16](), [hooks/use-active-chat.tsx:114-117]()).
- **Shimmer**: Used in the `WaitingText` component to provide a loading animation for the current status message ([components/chat/message.tsx:25-40]()).

**Sources:** [components/chat/message.tsx:25-40](), [components/chat/data-stream-provider.tsx:8-49](), [hooks/use-active-chat.tsx:114-120]()

---

# Page: Multimodal Input

# Multimodal Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/ai-elements/model-selector.tsx](components/ai-elements/model-selector.tsx)
- [components/chat/multimodal-input.tsx](components/chat/multimodal-input.tsx)
- [components/chat/slash-commands.tsx](components/chat/slash-commands.tsx)
- [components/chat/submit-button.tsx](components/chat/submit-button.tsx)
- [components/chat/suggested-actions.tsx](components/chat/suggested-actions.tsx)

</details>



The Multimodal Input system provides the primary interface for user interaction with the chatbot, supporting text entry, file attachments, slash commands, and model selection. It is implemented primarily via the `MultimodalInput` component, which utilizes the `ai-elements` library for standardized AI interface patterns.

## Purpose and Scope

The `MultimodalInput` component handles the complexity of gathering user intent and preparing it for the AI SDK. Its responsibilities include:

- **Text Input**: Multi-line text entry with auto-resize and local storage persistence to prevent data loss on refresh [components/chat/multimodal-input.tsx:127-142]().
- **File Management**: Uploading and managing attachments (images and documents) for multimodal processing [components/chat/multimodal-input.tsx:255-296]().
- **Slash Commands**: Providing a command-line style interface for common actions like clearing chat, changing themes, or deleting history [components/chat/slash-commands.tsx:23-66]().
- **Model Selection**: Allowing users to switch between different LLM providers and models via the `ModelSelector` [components/ai-elements/model-selector.tsx:23-62]().
- **Suggested Actions**: Offering quick-start prompts for new conversations [components/chat/suggested-actions.tsx:17-32]().

**Sources:** [components/chat/multimodal-input.tsx:73-111](), [components/chat/slash-commands.tsx:1-21]()

## Component Architecture

The `MultimodalInput` is a memoized component that wraps `PureMultimodalInput` to optimize rendering performance [components/chat/multimodal-input.tsx:313-333]().

### Component Hierarchy and Data Flow

```mermaid
graph TB
    MultimodalInput["MultimodalInput (Memo)"]
    PureMultimodalInput["PureMultimodalInput"]
    PromptInput["PromptInput (ai-elements)"]
    
    subgraph "Input Composition"
        PromptInputTextarea["PromptInputTextarea"]
        SlashCommandMenu["SlashCommandMenu"]
        PreviewAttachment["PreviewAttachment"]
    end
    
    subgraph "Footer Controls"
        ModelSelector["ModelSelector"]
        SuggestedActions["SuggestedActions"]
        PromptInputSubmit["PromptInputSubmit"]
    end

    MultimodalInput --> PureMultimodalInput
    PureMultimodalInput --> SlashCommandMenu
    PureMultimodalInput --> PromptInput
    PromptInput --> PromptInputTextarea
    PromptInput --> PreviewAttachment
    PureMultimodalInput --> ModelSelector
    PureMultimodalInput --> SuggestedActions
    PureMultimodalInput --> PromptInputSubmit
```

**Sources:** [components/chat/multimodal-input.tsx:73-111](), [components/ai-elements/prompt-input.tsx:48-54](), [components/chat/slash-commands.tsx:124-129]()

### Implementation Details

| Feature | Implementation |
| :--- | :--- |
| **Auto-focus** | Uses `useWindowSize` and a `useEffect` hook to focus the textarea on mount [components/chat/multimodal-input.tsx:117-125](). |
| **Persistence** | Uses `useLocalStorage` to sync the current input string to the browser [components/chat/multimodal-input.tsx:127-130](). |
| **Model Sync** | Saves selected model to a cookie via `setCookie` to persist choice across sessions [components/chat/multimodal-input.tsx:67-71](). |

**Sources:** [components/chat/multimodal-input.tsx:67-142]()

## Slash Commands

The input field monitors text changes to trigger the `SlashCommandMenu` when the user types a `/` at the beginning of the input [components/chat/multimodal-input.tsx:150-164]().

### Available Commands

| Command | Action | Implementation |
| :--- | :--- | :--- |
| `/new` | Start a new chat | `router.push("/")` [components/chat/multimodal-input.tsx:171-173]() |
| `/clear` | Clear current chat | `setMessages(() => [])` [components/chat/multimodal-input.tsx:174-176]() |
| `/model` | Change AI model | Triggers `ModelSelector` click [components/chat/multimodal-input.tsx:180-186]() |
| `/theme` | Toggle theme | Calls `setTheme` from `next-themes` [components/chat/multimodal-input.tsx:187-189]() |
| `/delete` | Delete chat | `fetch` with `DELETE` to `/api/chat` [components/chat/multimodal-input.tsx:190-204]() |

**Sources:** [components/chat/slash-commands.tsx:23-66](), [components/chat/multimodal-input.tsx:166-227]()

## Model Selection

The `ModelSelector` is a specialized implementation of the `Popover` and `Command` primitives, providing a searchable list of available models defined in the `chatModels` registry [components/ai-elements/model-selector.tsx:23-62]().

### Model Selector Data Flow

```mermaid
graph LR
    ModelSelectorTrigger["ModelSelectorTrigger"]
    ModelSelectorInput["ModelSelectorInput (Search)"]
    ModelSelectorItem["ModelSelectorItem (Model Choice)"]
    onModelChange["onModelChange (Callback)"]
    setCookie["setCookie (Persistence)"]

    ModelSelectorTrigger --> ModelSelectorInput
    ModelSelectorInput --> ModelSelectorItem
    ModelSelectorItem --> onModelChange
    onModelChange --> setCookie
```

**Sources:** [components/ai-elements/model-selector.tsx:23-95](), [components/chat/multimodal-input.tsx:67-71]()

## Message Submission

The `submitForm` function is responsible for constructing the multimodal message payload. It transforms the current state (text and attachments) into the `ChatMessage` format required by the `sendMessage` function [components/chat/multimodal-input.tsx:229-250]().

### Message Payload Construction
1.  **Attachments**: Maps the `attachments` state array into parts with `type: "file"`, including the `mediaType` and `url` [components/chat/multimodal-input.tsx:237-243]().
2.  **Text**: Appends the current `input` as a part with `type: "text"` [components/chat/multimodal-input.tsx:244-247]().
3.  **Role**: Assigns the role `"user"` to the submission [components/chat/multimodal-input.tsx:249]().
4.  **Cleanup**: Resets the `attachments` array and clears local storage persistence [components/chat/multimodal-input.tsx:252-253]().

**Sources:** [components/chat/multimodal-input.tsx:229-254]()

## File Handling and Drag-and-Drop

`MultimodalInput` supports multiple methods for adding attachments:
- **Button**: A hidden `input[type="file"]` triggered by a paperclip icon [components/chat/multimodal-input.tsx:255-265]().
- **Paste**: Intercepts the `onPaste` event to extract image data from the clipboard [components/chat/multimodal-input.tsx:267-280]().
- **Drag and Drop**: Managed via `onDragOver` and `onDrop` handlers on the container [components/chat/multimodal-input.tsx:282-296]().

Files are uploaded to a server-side endpoint, and the resulting URLs are stored in the `attachments` state [components/chat/multimodal-input.tsx:255-265]().

**Sources:** [components/chat/multimodal-input.tsx:255-296]()

---

# Page: AI Tools and Function Calling

# AI Tools and Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(chat)/api/chat/route.ts](app/(chat)/api/chat/route.ts)
- [components/chat/artifact.tsx](components/chat/artifact.tsx)
- [components/chat/weather.tsx](components/chat/weather.tsx)
- [lib/ai/tools/create-document.ts](lib/ai/tools/create-document.ts)
- [lib/ai/tools/edit-document.ts](lib/ai/tools/edit-document.ts)
- [lib/ai/tools/get-weather.ts](lib/ai/tools/get-weather.ts)
- [lib/ai/tools/request-suggestions.ts](lib/ai/tools/request-suggestions.ts)
- [lib/ai/tools/update-document.ts](lib/ai/tools/update-document.ts)
- [lib/artifacts/server.ts](lib/artifacts/server.ts)
- [lib/editor/config.ts](lib/editor/config.ts)

</details>



This page documents the AI tools system and function calling mechanism. AI tools enable the language model to perform actions beyond text generation, such as fetching weather data, creating documents, and managing suggestions. For information about the AI model integration layer, see [AI Model Integration](#3.2). For details on document editing features enabled by tools, see [Artifacts and Document Editing](#4.5).

## Overview

The application provides several AI tools that extend the language model's capabilities. These tools are registered within the chat route and made available to the model based on its capabilities.

| Tool | Purpose | Approval Required | Implementation |
|------|---------|-------------------|----------------|
| `getWeather` | Fetch current weather data for a location | Yes | [lib/ai/tools/get-weather.ts:32-32]() |
| `createDocument` | Create a new document artifact (text, code, or sheet) | No | [lib/ai/tools/create-document.ts:17-21]() |
| `updateDocument` | Full rewrite of an existing artifact | No | [lib/ai/tools/update-document.ts:14-18]() |
| `editDocument` | Targeted find-and-replace edits to an artifact | No | [lib/ai/tools/edit-document.ts:12-12]() |
| `requestSuggestions` | Request writing improvements for an existing document | No | [lib/ai/tools/request-suggestions.ts:16-20]() |

Tools are conditionally enabled. Reasoning models that do not explicitly support tools in their capabilities registry will have tools disabled to allow for uninterrupted thinking steps.

**Sources:** [app/(chat)/api/chat/route.ts:197-202](), [lib/ai/tools/get-weather.ts:32-78](), [lib/ai/tools/create-document.ts:17-89](), [lib/ai/tools/update-document.ts:14-77](), [lib/ai/tools/edit-document.ts:12-100](), [lib/ai/tools/request-suggestions.ts:16-121]()

## Tool Architecture and Registration

The following diagram bridges the natural language tool definitions to the specific code entities in the chat route.

```mermaid
graph TB
    subgraph "Natural Language Space (System Prompt)"
        Prompt["systemPrompt()"]
        ToolDesc["Tool Descriptions"]
    end

    subgraph "Code Entity Space (API Route)"
        Route["POST /api/chat"]
        ModelConfig["chatModels Registry"]
        Capabilities["getCapabilities()"]
        
        subgraph "Tool Registry"
            T1["getWeather"]
            T2["createDocument"]
            T3["updateDocument"]
            T4["editDocument"]
            T5["requestSuggestions"]
        end
    end

    Prompt -->|Cites| ToolDesc
    Route -->|Loads| ModelConfig
    Route -->|Checks| Capabilities
    Capabilities -->|Determines| SupportsTools["supportsTools: boolean"]
    SupportsTools -->|Filters| T1 & T2 & T3 & T4 & T5
    
    T1 -.->|Defined in| File1["lib/ai/tools/get-weather.ts"]
    T2 -.->|Defined in| File2["lib/ai/tools/create-document.ts"]
    T3 -.->|Defined in| File3["lib/ai/tools/update-document.ts"]
    T4 -.->|Defined in| File4["lib/ai/tools/edit-document.ts"]
    T5 -.->|Defined in| File5["lib/ai/tools/request-suggestions.ts"]
```

**Sources:** [app/(chat)/api/chat/route.ts:25-29](), [app/(chat)/api/chat/route.ts:197-202](), [lib/ai/tools/get-weather.ts:32-34](), [lib/ai/tools/create-document.ts:22-24](), [lib/ai/tools/update-document.ts:19-21](), [lib/ai/tools/edit-document.ts:14-15](), [lib/ai/tools/request-suggestions.ts:21-23]()

## Tool Definition Structure

Each tool is defined using the `tool()` function from the AI SDK. This includes a description for the LLM, a Zod schema for input validation, and an `execute` function for server-side logic.

### createDocument Tool
This tool initializes a new artifact. It writes metadata (`data-kind`, `data-id`, `data-title`, `data-clear`) to the `dataStream` before calling the specific `documentHandler` for the requested artifact kind via `documentHandler.onCreateDocument`.

**Sources:** [lib/ai/tools/create-document.ts:25-80]()

### updateDocument Tool
Used for full rewrites of artifacts. It verifies document ownership by checking the `userId` in the database against the current `session.user.id`. It triggers a `data-clear` event on the stream before calling `documentHandler.onUpdateDocument`.

**Sources:** [lib/ai/tools/update-document.ts:22-69]()

### editDocument Tool (Find and Replace)
The `editDocument` tool is optimized for targeted changes. It performs a string replacement on the document content using `old_string` and `new_string`. It supports replacing a single occurrence or all occurrences via `replace_all`. After the replacement, it writes the updated content to the `dataStream` using specific delta types (e.g., `data-codeDelta`, `data-textDelta`) based on the artifact kind.

**Sources:** [lib/ai/tools/edit-document.ts:12-100]()

### requestSuggestions Tool
This tool uses a secondary `streamText` call internally to generate writing improvements. It streams these suggestions to the client using `dataStream.write` with the type `data-suggestion` and persists them to the database via `saveSuggestions`.

**Sources:** [lib/ai/tools/request-suggestions.ts:42-105]()

## Tool Execution Lifecycle and Approval Flow

The application implements a manual approval flow for sensitive tools (like `getWeather`). This flow transitions between the server-side API and the client-side UI.

```mermaid
sequenceDiagram
    participant LLM as "AI Model"
    participant Route as "app/(chat)/api/chat/route.ts"
    participant Client as "useChat (Client)"
    participant DB as "PostgreSQL (Drizzle)"

    LLM->>Route: "Generates tool_call"
    Route->>Client: "Stream tool call (state: 'input-available')"
    
    Note over Client: Tool requires approval
    Client->>Client: "Render ToolHeader with getStatusBadge('approval-requested')"
    
    alt User Approves
        Client->>Route: "POST /api/chat (messages with approval-responded)"
        Route->>Route: "isToolApprovalFlow = true"
        Route->>Route: "Execute tool.execute()"
        Route->>DB: "Save tool output"
        Route->>Client: "Stream tool_result (state: 'output-available')"
    else User Denies
        Client->>Route: "POST /api/chat (messages with output-denied)"
        Route->>Client: "Stream cancellation"
    end
```

**Sources:** [app/(chat)/api/chat/route.ts:114-115](), [app/(chat)/api/chat/route.ts:137-171](), [lib/ai/tools/get-weather.ts:32-42]()

### Tool State Management
The API route manages tool states by mapping over messages. When a continuation request (approval) is received, it updates the `parts` of the messages to reflect the new state (e.g., `approval-responded` or `output-denied`) before passing them back to the model.

**Sources:** [app/(chat)/api/chat/route.ts:137-171]()

## Implementation Details

### Active Tools Configuration
Tools are registered in the `streamText` call. If a model is a "reasoning model" (identified via capabilities) and does not explicitly support tools, the `experimental_activeTools` array is set to empty to prevent the model from attempting function calls during its reasoning phase.

**Sources:** [app/(chat)/api/chat/route.ts:197-202]()

### Data Stream Integration
Many tools (especially document tools) require access to the `UIMessageStreamWriter`. This allows tools to send non-textual data (like artifact IDs, titles, or suggestions) to the client while the main text response is still streaming.

**Sources:** [lib/ai/tools/create-document.ts:11-13](), [lib/ai/tools/request-suggestions.ts:10-12](), [lib/ai/tools/update-document.ts:8-10](), [lib/ai/tools/edit-document.ts:7-10]()

### Step Limits
To prevent infinite loops where a model repeatedly calls tools, the `streamText` call is configured with `maxSteps: 10`.

**Sources:** [app/(chat)/api/chat/route.ts:245-245]()

## Database Persistence
Tool calls and their results are stored as part of the message `parts` in the database. The `requestSuggestions` tool specifically persists generated suggestions using the `saveSuggestions` query, associating them with the `documentId` and `userId`. Document tools (`createDocument`, `updateDocument`, `editDocument`) use `saveDocument` to persist changes.

**Sources:** [lib/ai/tools/request-suggestions.ts:97-105](), [lib/ai/tools/edit-document.ts:39-45](), [lib/artifacts/server.ts:58-65](), [lib/artifacts/server.ts:76-84]()

---

# Page: Artifacts and Document Editing

# Artifacts and Document Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/actions.ts](artifacts/actions.ts)
- [artifacts/code/client.tsx](artifacts/code/client.tsx)
- [artifacts/code/server.ts](artifacts/code/server.ts)
- [artifacts/image/client.tsx](artifacts/image/client.tsx)
- [artifacts/sheet/client.tsx](artifacts/sheet/client.tsx)
- [artifacts/sheet/server.ts](artifacts/sheet/server.ts)
- [artifacts/text/client.tsx](artifacts/text/client.tsx)
- [artifacts/text/server.ts](artifacts/text/server.ts)
- [components/chat/artifact-actions.tsx](components/chat/artifact-actions.tsx)
- [components/chat/artifact.tsx](components/chat/artifact.tsx)
- [components/chat/code-editor.tsx](components/chat/code-editor.tsx)
- [components/chat/console.tsx](components/chat/console.tsx)
- [components/chat/diffview.tsx](components/chat/diffview.tsx)
- [components/chat/document-preview.tsx](components/chat/document-preview.tsx)
- [components/chat/document.tsx](components/chat/document.tsx)
- [components/chat/image-editor.tsx](components/chat/image-editor.tsx)
- [components/chat/sheet-editor.tsx](components/chat/sheet-editor.tsx)
- [components/chat/sign-out-form.tsx](components/chat/sign-out-form.tsx)
- [components/chat/suggestion.tsx](components/chat/suggestion.tsx)
- [components/chat/text-editor.tsx](components/chat/text-editor.tsx)
- [components/chat/toolbar.tsx](components/chat/toolbar.tsx)
- [components/chat/version-footer.tsx](components/chat/version-footer.tsx)
- [instrumentation.ts](instrumentation.ts)
- [lib/ai/models.mock.ts](lib/ai/models.mock.ts)
- [lib/ai/tools/request-suggestions.ts](lib/ai/tools/request-suggestions.ts)
- [lib/editor/config.ts](lib/editor/config.ts)

</details>



## Purpose and Scope

The **artifacts system** provides a specialized UI mode for creating, rendering, and editing structured content alongside chat conversations. When an artifact is active, the application splits the viewport: the conversation remains on the left, while the artifact (document, code, spreadsheet, or image) occupies the right. This allows for real-time collaboration where the AI can stream updates directly into the document structure.

This system is built on a unified `Artifact` class on the client and a `createDocumentHandler` factory on the server to manage the lifecycle of content from initial streaming to versioned persistence.

---

## Artifact Kinds and Data Flow

The system supports four primary artifact kinds, each defined by a specific schema and behavior set.

| Artifact Kind | Server Handler | Client Component | Primary Use Case |
|--------------|----------------|------------------|------------------|
| `code` | `codeDocumentHandler` | `CodeEditor` | Executable Python snippets with Pyodide integration |
| `text` | `textDocumentHandler` | `Editor` (ProseMirror) | Markdown-supported text, essays, and reports |
| `sheet` | `sheetDocumentHandler` | `SpreadsheetEditor` | CSV-based tabular data manipulation |
| `image` | N/A (Tool-based) | `ImageEditor` | Visual content generation and viewing |

### Natural Language to Code Entity Mapping

The following diagram bridges the gap between the user's natural language request and the specific code entities that handle the artifact lifecycle.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Write a python script to...'"]
        UserEdit["'Change the title to...'"]
    end

    subgraph "Code Entity Space (Server)"
        Route["POST /api/chat"]
        Tool["createDocument Tool"]
        Handler["codeDocumentHandler"]
        Prompt["codePrompt"]
        Factory["createDocumentHandler factory"]
    end

    subgraph "Code Entity Space (Client)"
        Stream["DataStreamHandler"]
        Hook["useArtifact Hook"]
        ArtClass["Artifact Class Instance"]
        Editor["CodeEditor"]
    end

    UserReq --> Route
    Route --> Tool
    Tool --> Handler
    Handler --> Factory
    Handler --> Prompt
    Handler --"data-codeDelta"--> Stream
    Stream --> Hook
    Hook --> ArtClass
    ArtClass --> Editor
    UserEdit --> Editor
```

**Diagram: Artifact Lifecycle Mapping**

**Sources:** [artifacts/code/server.ts:13-59](), [artifacts/code/client.tsx:95-243](), [components/chat/artifact.tsx:32-37](), [lib/ai/tools/request-suggestions.ts:24-113]()

---

## Server-Side: The Document Handler Factory

The application uses a factory pattern via `createDocumentHandler` to standardize how different artifact types are created and updated. This ensures that every handler automatically manages database persistence and consistent streaming of deltas back to the client.

### Factory Pattern Implementation

The `createDocumentHandler` factory (defined in `lib/artifacts/server.ts`) takes a configuration object and returns a `DocumentHandler`. It wraps the provided `onCreateDocument` and `onUpdateDocument` callbacks to ensure that once the AI finishes generating the `draftContent`, it is saved to the database.

```mermaid
graph TD
    subgraph "Factory: createDocumentHandler"
        Config["Handler Config (kind, onCreate, onUpdate)"]
        SaveDB["saveDocument() Query"]
    end

    subgraph "Implementations"
        TextH["textDocumentHandler"]
        CodeH["codeDocumentHandler"]
        SheetH["sheetDocumentHandler"]
    end

    TextH -- "returns draftContent" --> Config
    CodeH -- "returns draftContent" --> Config
    SheetH -- "returns draftContent" --> Config
    Config -- "persists content" --> SaveDB
    Config -- "writes to stream" --> Stream["dataStream.write()"]
```

**Diagram: Document Handler Factory Pattern**

### Specific Handler Behaviors
- **Text Handler**: Uses `smoothStream` with `word` chunking and writes `data-textDelta` to the stream [artifacts/text/server.ts:11-28]().
- **Code Handler**: Implements `stripFences` to remove markdown formatting (e.g., \` \` \`python) before streaming `data-codeDelta` [artifacts/code/server.ts:6-31]().
- **Sheet Handler**: Streams raw CSV data via `data-sheetDelta` [artifacts/sheet/server.ts:17-25]().

**Sources:** [artifacts/text/server.ts:6-55](), [artifacts/code/server.ts:13-59](), [artifacts/sheet/server.ts:6-52]()

---

## Client-Side: The Artifact Class

Client-side artifacts are instances of the `Artifact` class. This class encapsulates the UI logic, including:
- **`initialize`**: Fetches initial metadata, such as loading suggestions for text documents [artifacts/text/client.tsx:121-127]().
- **`onStreamPart`**: Defines how the artifact state (content, visibility, status) updates when a specific stream part (like `data-codeDelta` or `data-suggestion`) is received [artifacts/code/client.tsx:246-261](), [artifacts/text/client.tsx:129-149]().
- **`actions`**: Defines buttons in the artifact header (e.g., "Run" for code, "Copy" for text) [artifacts/code/client.tsx:96-242]().
- **`toolbar`**: Defines contextual suggestions at the bottom of the artifact [artifacts/text/client.tsx:150-181]().

### State Management
The `PureArtifact` component manages the document lifecycle using `useSWR` to fetch document history [components/chat/artifact.tsx:92-101](). It maintains local state for `mode` (edit vs diff), the current `document`, and the `currentVersionIndex` [components/chat/artifact.tsx:103-105]().

**Sources:** [components/chat/artifact.tsx:32-105](), [artifacts/text/client.tsx:21-182](), [artifacts/code/client.tsx:95-263]()

---

## Document Editing and Suggestions

### Text Editing and Suggestions
The text artifact supports rich editing and AI-driven suggestions.
- **Suggestions Tool**: The `requestSuggestions` tool uses `streamText` to generate writing improvements, which are streamed as `data-suggestion` parts [lib/ai/tools/request-suggestions.ts:42-87]().
- **Persistence**: Suggestions are saved to the database via `saveSuggestions` [lib/ai/tools/request-suggestions.ts:97-104]().
- **Editor Integration**: The `Editor` component receives these suggestions through artifact metadata to display them inline [artifacts/text/client.tsx:105-112]().

### Code Execution (Pyodide)
The `codeArtifact` includes a "Run" action that executes Python code in the browser using Pyodide [artifacts/code/client.tsx:97-115]().
- **Output Capture**: It captures `stdout` via `setStdout` and handles `matplotlib` by converting plots to base64 images [artifacts/code/client.tsx:123-132](), [artifacts/code/client.tsx:21-53]().
- **Package Loading**: It automatically loads required packages from imports using `loadPackagesFromImports` [artifacts/code/client.tsx:134-148]().

### Spreadsheet Editing
The `sheetArtifact` uses `react-data-grid` for tabular editing [components/chat/sheet-editor.tsx:6-123]().
- **Parsing**: It uses `papaparse` to handle CSV data conversion [components/chat/sheet-editor.tsx:4-29]().
- **Auto-padding**: The editor automatically pads data to a minimum grid size (50 rows, 26 columns) [components/chat/sheet-editor.tsx:19-43]().

**Sources:** [lib/ai/tools/request-suggestions.ts:16-121](), [artifacts/code/client.tsx:96-204](), [components/chat/sheet-editor.tsx:19-136]()

---

## Versioning and Persistence

Artifacts support versioning through the `actions` array and server-side handlers.
- **Version Navigation**: Actions for `UndoIcon` (previous) and `RedoIcon` (next) allow users to cycle through document history by updating the `currentVersionIndex` [artifacts/text/client.tsx:37-64]().
- **Diff View**: The text artifact provides a `DiffView` to compare the selected version with its predecessor [artifacts/text/client.tsx:89-100]().
- **Manual Edits**: When a user edits a document (e.g., in the `SpreadsheetEditor`), `handleContentChange` sends a POST request to `/api/document` with `isManualEdit: true` to persist the changes [components/chat/artifact.tsx:150-199]().

**Sources:** [components/chat/artifact.tsx:150-199](), [artifacts/text/client.tsx:22-73](), [components/chat/sheet-editor.tsx:99-108]()

---

# Page: API Reference

# 5. API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(chat)/api/document/route.ts](app/(chat)/api/document/route.ts)
- [app/(chat)/api/history/route.ts](app/(chat)/api/history/route.ts)
- [app/(chat)/api/suggestions/route.ts](app/(chat)/api/suggestions/route.ts)
- [app/(chat)/api/vote/route.ts](app/(chat)/api/vote/route.ts)
- [lib/errors.ts](lib/errors.ts)

</details>



This document provides an overview of the application's API architecture, including the HTTP endpoints, error handling system, and common request/response patterns. For detailed documentation on specific endpoints, see [Chat API](#5.1), [Resource APIs](#5.2), and [Server Actions](#5.3).

## Overview

The application exposes a RESTful-style API built on Next.js App Router route handlers. All API routes are located under `app/(chat)/api/` and implement authentication via `auth()`, authorization checks, and standardized error handling using the `ChatbotError` class.

### API Endpoints

The following table summarizes all available API endpoints:

| Endpoint | Methods | Purpose |
|----------|---------|---------|
| `/api/chat` | POST, DELETE | Submit messages and receive streaming AI responses; delete chats |
| `/api/history` | GET, DELETE | Retrieve paginated chat history; delete all user chats |
| `/api/document` | GET, POST, DELETE | Manage document versions and artifact storage |
| `/api/vote` | GET, PATCH | Retrieve and submit message votes (up/down) |
| `/api/suggestions` | GET | Fetch AI-generated suggestions for documents |
| `/api/files/upload` | POST | Upload file attachments for multimodal chat |
| `/api/models` | GET | Fetch available AI models and their capabilities |

**Sources:** [app/(chat)/api/history/route.ts:6-49](), [app/(chat)/api/document/route.ts:19-158](), [app/(chat)/api/vote/route.ts:12-81](), [app/(chat)/api/suggestions/route.ts:5-37]()

## Error Handling

### ChatbotError Class

The application uses a custom `ChatbotError` class for consistent error handling across all API endpoints. This class extends the native `Error` class and provides structured error responses.

```mermaid
classDiagram
    class ChatbotError {
        +ErrorType type
        +Surface surface
        +number statusCode
        +string message
        +string cause
        +constructor(errorCode, cause)
        +toResponse() Response
    }
    
    class ErrorType {
        <<enumeration>>
        "bad_request"
        "unauthorized"
        "forbidden"
        "not_found"
        "rate_limit"
        "offline"
    }
    
    class Surface {
        <<enumeration>>
        "chat"
        "auth"
        "api"
        "stream"
        "database"
        "history"
        "vote"
        "document"
        "suggestions"
        "activate_gateway"
    }
    
    ChatbotError --> ErrorType
    ChatbotError --> Surface
```

**Sources:** [lib/errors.ts:38-80]()

### Error Code Format

Error codes follow the pattern `${ErrorType}:${Surface}`, creating a structured taxonomy of errors:

| Error Type | HTTP Status | Description |
|------------|-------------|-------------|
| `bad_request` | 400 | Invalid request parameters or body |
| `unauthorized` | 401 | Authentication required |
| `forbidden` | 403 | Insufficient permissions |
| `not_found` | 404 | Resource does not exist |
| `rate_limit` | 429 | Request quota exceeded |
| `offline` | 503 | Network connectivity issue |

**Sources:** [lib/errors.ts:1-21](), [lib/errors.ts:124-141]()

### Error Response Format

All API errors return a consistent JSON structure via the `toResponse()` method:

```typescript
{
  code: ErrorCode,      // e.g., "forbidden:document"
  message: string,      // Human-readable error message
  cause?: string        // Optional technical details
}
```

The `visibilityBySurface` mapping determines if an error is returned to the client or merely logged. Errors with a `database` surface are logged server-side and return a generic message to clients for security.

**Sources:** [lib/errors.ts:25-36](), [lib/errors.ts:59-79]()

## Common Patterns

### Authentication and Ownership Flow

All API endpoints follow a strict pattern to ensure users only access their own data, typically calling `auth()` and then verifying the `userId` of the retrieved database record.

```mermaid
sequenceDiagram
    participant Client
    participant Route as "API Route Handler"
    participant Auth as "auth()"
    participant DB as "Database (Drizzle)"
    
    Client->>Route: "HTTP Request (e.g. GET /api/document?id=...)"
    Route->>Auth: "await auth()"
    Auth-->>Route: "session"
    
    alt No session
        Route-->>Client: "401 Unauthorized"
    else Has session
        Route->>DB: "getDocumentsById({ id })"
        DB-->>Route: "document[]"
        
        alt document.userId !== session.user.id
            Route-->>Client: "403 Forbidden"
        else Ownership verified
            Route->>Route: "Process Request"
            Route-->>Client: "200 OK (JSON)"
        end
    end
```

**Sources:** [app/(chat)/api/document/route.ts:30-46](), [app/(chat)/api/vote/route.ts:23-37](), [app/(chat)/api/history/route.ts:23-34]()

### Request Validation

API routes use `zod` schemas for runtime request validation. This ensures that inputs like `chatId`, `messageId`, or artifact `kind` match the expected types before processing.

```mermaid
flowchart LR
    Request["HTTP Request"] --> Parse["JSON.parse(body)"]
    Parse --> Schema["documentSchema / voteSchema"]
    Schema -->|Valid| Process["Business Logic"]
    Schema -->|Invalid| Error["ChatbotError('bad_request:api')"]
    Process --> Response["Success (200)"]
    Error --> ErrorResponse["Error (400)"]
```

**Sources:** [app/(chat)/api/document/route.ts:12-17](), [app/(chat)/api/vote/route.ts:6-10]()

## Server Actions

Next.js Server Actions are used for state changes that don't require a full REST endpoint, such as updating UI preferences or generating metadata.

- `saveChatModelAsCookie`: Persists the user's selected model in a cookie.
- `generateTitleFromUserMessage`: Uses the `titleModel` to generate a summary of the chat.
- `deleteTrailingMessages`: Removes messages from a specific point in the conversation.
- `updateChatVisibility`: Changes chat visibility (e.g., private vs public).
- `getSuggestions`: Fetches suggestions specifically for artifact tool execution.

For details, see [Server Actions](#5.3).

**Sources:** [app/(chat)/actions.ts:1-100](), [lib/artifacts/actions.ts:10-18]()

## Summary of Status Codes

| Status Code | Meaning | Scenarios |
|-------------|---------|-----------|
| 200 | Success | Successful resource retrieval or update |
| 400 | Bad Request | Missing parameters (e.g., missing `chatId`) or schema failure |
| 401 | Unauthorized | User not logged in via `auth()` |
| 403 | Forbidden | Resource `userId` does not match session `userId` |
| 404 | Not Found | Resource (chat, document) does not exist in DB |
| 429 | Rate Limit | User exceeded message quota |
| 503 | Offline | Network connectivity issue |

**Sources:** [lib/errors.ts:124-141](), [app/(chat)/api/document/route.ts:23-46]()

---

# Page: Chat API

# Chat API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(auth)/actions.ts](app/(auth)/actions.ts)
- [app/(chat)/api/chat/[id]/stream/route.ts](app/(chat)/api/chat/[id]/stream/route.ts)
- [app/(chat)/api/chat/route.ts](app/(chat)/api/chat/route.ts)
- [app/(chat)/api/chat/schema.ts](app/(chat)/api/chat/schema.ts)
- [app/(chat)/api/files/upload/route.ts](app/(chat)/api/files/upload/route.ts)
- [app/(chat)/api/messages/route.ts](app/(chat)/api/messages/route.ts)
- [lib/editor/functions.tsx](lib/editor/functions.tsx)

</details>



## Purpose and Scope

This document describes the Chat API endpoints at `/api/chat` and `/api/messages`, which handle message submission, AI response generation, chat retrieval, and deletion. The API provides streaming responses with support for tool execution, reasoning models, and resumable streams. It acts as the primary bridge between the frontend `useChat` hook and the AI provider models (e.g., Kimi, DeepSeek, OpenAI) via the Vercel AI SDK.

**Sources:** [app/(chat)/api/chat/route.ts:1-262](), [app/(chat)/api/messages/route.ts:1-43]()

---

## Endpoints Overview

The Chat API exposes the following HTTP methods:

| Method | Endpoint | Purpose | Authentication Required |
|--------|----------|---------|------------------------|
| `POST` | `/api/chat` | Submit message and receive streaming AI response | Yes |
| `DELETE` | `/api/chat?id={chatId}` | Delete a chat by ID | Yes (owner only) |
| `GET` | `/api/messages?chatId={id}` | Retrieve messages for a specific chat | Yes (or public visibility) |

**Sources:** [app/(chat)/api/chat/route.ts:70-240](), [app/(chat)/api/chat/route.ts:242-262](), [app/(chat)/api/messages/route.ts:5-43]()

---

## POST /api/chat - Message Submission

### Request Format

The POST endpoint accepts a request body conforming to `postRequestBodySchema` defined in Zod. It supports both standard message submission and tool approval responses.

```typescript
{
  id: string,                        // Chat UUID
  message?: UserMessage,             // New user message (normal flow)
  messages?: ToolApprovalMessage[],  // Full history (tool approval flow)
  selectedChatModel: string,         // Model identifier (e.g., 'kimi-k2.5')
  selectedVisibilityType: "public" | "private"
}
```

**Sources:** [app/(chat)/api/chat/schema.ts:29-37](), [app/(chat)/api/chat/route.ts:70-82]()

### Request Schema and Entity Mapping

The following diagram maps the API request structure to the internal TypeScript types and validation schemas.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["User Message / Tool Approval"]
    end

    subgraph "Code Entity Space"
        Schema["postRequestBodySchema (Zod)"]
        Body["PostRequestBody (Type)"]
        UserMsg["userMessageSchema"]
        ToolMsg["toolApprovalMessageSchema"]
        Part["partSchema (Union)"]
        
        UserIntent --> Schema
        Schema --> Body
        Body -->|"message field"| UserMsg
        Body -->|"messages field"| ToolMsg
        UserMsg -->|"parts field"| Part
        Part -->|"text"| TextPart["textPartSchema"]
        Part -->|"file"| FilePart["filePartSchema"]
    end
```

**Sources:** [app/(chat)/api/chat/schema.ts:1-37](), [app/(chat)/api/chat/route.ts:70-82]()

---

## Response Format and Streaming

### Data Stream Protocol

The API returns a streaming response using the AI SDK's `createUIMessageStreamResponse`. The stream utilizes a `DataStreamWriter` (referred to as `dataStream` in code) to send multiple event types, including specialized UI status updates.

| Event Type | Purpose | Implementation Detail |
|------------|---------|-----------------------|
| `text-delta` | Incremental text content | Generated by `streamText` |
| `tool-call` | Tool execution request | Defined in `tools` object |
| `tool-result` | Tool execution result | Returned from tool `execute` |
| `data-waiting-status` | UI loading states (thinking, etc.) | `writeWaitingStatus` function |
| `data-chat-title` | Generated chat title | Sent via `dataStream.writeData` |
| `finish` | Stream completion | Triggered by `onFinish` callback |

**Sources:** [app/(chat)/api/chat/route.ts:205-234](), [app/(chat)/api/chat/route.ts:4-5](), [app/(chat)/api/chat/route.ts:217-234]()

### Streaming Architecture

```mermaid
sequenceDiagram
    participant Client as "Chat Component (useChat)"
    participant API as "POST /api/chat (route.ts)"
    participant SDK as "streamText (AI SDK)"
    participant DB as "Drizzle (queries.ts)"
    
    Client->>API: "POST { id, message, model }"
    API->>DB: "saveMessages (User Message)"
    API->>SDK: "Initiate Stream"
    
    loop "AI Generation"
        SDK-->>API: "Text/Tool Deltas"
        API-->>Client: "SSE Stream (DataStreamWriter)"
    end
    
    SDK->>API: "onFinish Callback"
    API->>DB: "saveMessages (Assistant Message)"
    API->>DB: "updateChatTitleById"
    API-->>Client: "Close Connection"
```

**Sources:** [app/(chat)/api/chat/route.ts:182-195](), [app/(chat)/api/chat/route.ts:205-234](), [app/(chat)/api/chat/route.ts:244-259]()

---

## Message Flow Types

### Normal Message Flow
Triggered when the request contains a single `message` object. The server fetches history from the database using `getMessagesByChatId`, appends the new message, and starts the AI stream.

**Sources:** [app/(chat)/api/chat/route.ts:116-133](), [app/(chat)/api/chat/route.ts:166-171]()

### Tool Approval Flow
Triggered when the request contains a `messages` array. This occurs when a user responds to a tool call (approve/deny). The server maps the `approval-responded` or `output-denied` states to the existing message parts to continue the AI's reasoning loop.

**Sources:** [app/(chat)/api/chat/route.ts:114](), [app/(chat)/api/chat/route.ts:137-165]()

---

## AI Model Integration

### Model Selection and Capabilities
The API identifies the model using `chatModels` and retrieves its features via `getCapabilities`.

- **Reasoning Models**: If `capabilities.reasoning` is true, the UI handles reasoning tokens and tools may be restricted.
- **Tool Support**: If `capabilities.tools` is true, the server registers the standard toolset including `getWeather`, `createDocument`, `editDocument`, `updateDocument`, and `requestSuggestions`.

**Sources:** [app/(chat)/api/chat/route.ts:197-202](), [lib/ai/models.ts:1-22]()

### streamText Configuration
The core AI execution is handled by `streamText`:

```typescript
const result = streamText({
  model: getLanguageModel(chatModel),
  system: systemPrompt({ requestHints, supportsTools }),
  messages: modelMessages,
  maxSteps: 10,
  experimental_activeTools: isReasoningModel && !supportsTools ? [] : [...],
  tools: { 
    getWeather, 
    createDocument: createDocument({ session, dataStream, modelId: chatModel }),
    editDocument: editDocument({ dataStream, session }),
    updateDocument: updateDocument({ session, dataStream }),
    requestSuggestions: requestSuggestions({ session, dataStream })
  },
});
```

**Sources:** [app/(chat)/api/chat/route.ts:241-265]()

---

## GET /api/messages - Message Retrieval

This endpoint retrieves the message history for a specific chat session. It handles authorization by checking the chat's visibility and ownership.

- **Private Chats**: Only accessible by the owner (`chat.userId === session.user.id`).
- **Public Chats**: Accessible by any user, but marked as `isReadonly` for non-owners.
- **Data Conversion**: Database records are converted to UI-compatible formats using `convertToUIMessages`.

**Sources:** [app/(chat)/api/messages/route.ts:5-43](), [lib/utils.ts:46]()

---

## Database Persistence

### Chat and Message Storage
The API uses several query functions from `lib/db/queries.ts`:

1.  **`saveChat`**: Called for the first message in a conversation [app/(chat)/api/chat/route.ts:126-131]().
2.  **`saveMessages`**: Persists user messages [app/(chat)/api/chat/route.ts:183-195]() and assistant responses [app/(chat)/api/chat/route.ts:251-255]().
3.  **`updateMessage`**: Updates existing messages during tool approval flows [app/(chat)/api/chat/route.ts:247-249]().
4.  **`updateChatTitleById`**: Updates the "New chat" placeholder with a generated title [app/(chat)/api/chat/route.ts:257-258]().

### Persistence Logic Flow

```mermaid
graph TD
    subgraph "Code Entities (queries.ts)"
        SC["saveChat"]
        SM["saveMessages"]
        UM["updateMessage"]
        UT["updateChatTitleById"]
    end

    Start["POST /api/chat"] --> IsNew{"Chat exists?"}
    IsNew -->|No| SC
    IsNew -->|Yes| SM
    
    SM --> AI["streamText"]
    AI --> OnFinish["onFinish"]
    
    OnFinish --> IsApproval{"isToolApprovalFlow?"}
    IsApproval -->|Yes| UM
    IsApproval -->|No| SM
    OnFinish --> UT
```

**Sources:** [app/(chat)/api/chat/route.ts:120-134](), [app/(chat)/api/chat/route.ts:246-259](), [lib/db/queries.ts:31-41]()

---

## Authentication and Rate Limiting

### Session Validation
The API uses `auth()` to retrieve the user session. Requests without a valid user are rejected with `unauthorized:chat`. It also performs a `checkBotId` verification to block automated scrapers.

**Sources:** [app/(chat)/api/chat/route.ts:84-95](), [botid/server:11]()

### Rate Limiting Logic
- **IP-Based**: `checkIpRateLimit` uses the user's IP address to prevent flood attacks.
- **User-Based**: `getMessageCountByUserId` checks the user's message frequency against their tier in `entitlementsByUserType`.

**Sources:** [app/(chat)/api/chat/route.ts:101-112](), [lib/ai/entitlements.ts:15]()

---

## Resumable Streams

The API supports stream resumability using `resumable-stream`. This allows the application to continue generating content even if the client temporarily disconnects.

1.  **Context**: `getStreamContext()` creates a context using Next.js `after` to keep the execution alive [app/(chat)/api/chat/route.ts:60-66]().
2.  **ID Generation**: A `streamId` is generated via `createStreamId` and stored in the database [app/(chat)/api/chat/route.ts:262-263]().
3.  **Creation**: `createNewResumableStream` associates the active `streamText` result with the ID [app/(chat)/api/chat/route.ts:264-267]().

**Sources:** [app/(chat)/api/chat/route.ts:12-13](), [app/(chat)/api/chat/route.ts:260-268]()

---

## DELETE /api/chat - Chat Deletion

The DELETE handler ensures that users can only delete chats they own.

1.  Extracts `id` from URL search parameters.
2.  Verifies the user session.
3.  Fetches the chat record to confirm `chat.userId === session.user.id`.
4.  Calls `deleteChatById`, which performs a cascaded deletion of messages and associated data.

**Sources:** [app/(chat)/api/chat/route.ts:242-262](), [lib/db/queries.ts:33]()

---

# Page: Resource APIs

# Resource APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(chat)/api/document/route.ts](app/(chat)/api/document/route.ts)
- [app/(chat)/api/history/route.ts](app/(chat)/api/history/route.ts)
- [app/(chat)/api/suggestions/route.ts](app/(chat)/api/suggestions/route.ts)
- [app/(chat)/api/vote/route.ts](app/(chat)/api/vote/route.ts)
- [lib/ai/models.ts](lib/ai/models.ts)
- [lib/ai/providers.ts](lib/ai/providers.ts)
- [lib/errors.ts](lib/errors.ts)

</details>



## Purpose and Scope

This document describes the resource management APIs that handle chat history, documents, votes, suggestions, file uploads, and model capabilities. These APIs provide CRUD operations for user-owned resources and metadata retrieval from the AI Gateway. For chat message submission and streaming, see [Chat API (5.1)](5.1). For server-side mutations like title generation, see [Server Actions (5.3)](5.3).

## Overview

All resource APIs follow a common architectural pattern with consistent authentication, authorization, and error handling. Each API endpoint is implemented as a Next.js route handler and enforces ownership verification before granting access to resources.

### Resource API Endpoints

| Endpoint | Methods | Purpose |
|----------|---------|---------|
| `/api/history` | GET, DELETE | Retrieve and delete chat history with pagination [app/(chat)/api/history/route.ts:6-49]() |
| `/api/document` | GET, POST, DELETE | Manage document versions and content [app/(chat)/api/document/route.ts:19-158]() |
| `/api/vote` | GET, PATCH | Retrieve and submit message votes [app/(chat)/api/vote/route.ts:12-81]() |
| `/api/suggestions` | GET | Retrieve document suggestions [app/(chat)/api/suggestions/route.ts:5-37]() |
| `/api/files/upload` | POST | Upload files to Vercel Blob storage (Requires authentication) |
| `/api/models` | GET | Retrieve model capabilities and availability from the AI Gateway |

### Common Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant RouteHandler as "Route Handler (e.g. app/(chat)/api/document/route.ts)"
    participant auth as "auth() (app/(auth)/auth.ts)"
    participant Queries as "Queries (lib/db/queries.ts)"
    participant Database
    
    Client->>RouteHandler: "HTTP Request"
    RouteHandler->>auth: "await auth()"
    auth-->>RouteHandler: "Session | null"
    
    alt "No session"
        RouteHandler-->>Client: "401 Unauthorized"
    else "Session exists"
        RouteHandler->>Queries: "Get resource by ID"
        Queries->>Database: "SELECT query"
        Database-->>Queries: "Resource data"
        
        alt "Resource not found"
            RouteHandler-->>Client: "404 Not Found"
        else "userId mismatch"
            RouteHandler-->>Client: "403 Forbidden"
        else "Authorized"
            RouteHandler->>Queries: "Execute operation"
            Queries->>Database: "CRUD operation"
            Database-->>Queries: "Result"
            RouteHandler-->>Client: "200 OK + data"
        end
    end
```

**Sources:** [app/(chat)/api/history/route.ts:2-49](), [app/(chat)/api/document/route.ts:2-158](), [app/(chat)/api/vote/route.ts:2-81](), [app/(chat)/api/suggestions/route.ts:1-37]()

## History API

The History API provides access to a user's chat conversations with pagination support.

### Endpoint: `GET /api/history`

Retrieves paginated chat history for the authenticated user [app/(chat)/api/history/route.ts:6-37]().

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `limit` | number | 10 | Maximum number of chats to return (max 50) [app/(chat)/api/history/route.ts:9-12]() |
| `starting_after` | string | - | Chat ID to paginate forward from [app/(chat)/api/history/route.ts:13]() |
| `ending_before` | string | - | Chat ID to paginate backward from [app/(chat)/api/history/route.ts:14]() |

**Validation Rules:**
- `starting_after` and `ending_before` are mutually exclusive [app/(chat)/api/history/route.ts:16-21]().

**Implementation:**

```mermaid
graph LR
    Request["GET /api/history"] --> ParseParams["Parse query parameters"]
    ParseParams --> ValidateMutex{"starting_after AND<br/>ending_before?"}
    ValidateMutex -->|"Yes"| BadRequest["ChatbotError<br/>bad_request:api"]
    ValidateMutex -->|"No"| AuthCheck["await auth()"]
    AuthCheck --> SessionExists{"session?.user?"}
    SessionExists -->|"No"| Unauthorized["ChatbotError<br/>unauthorized:chat"]
    SessionExists -->|"Yes"| GetChats["getChatsByUserId (lib/db/queries.ts)"]
    GetChats --> ReturnJSON["Response.json(chats)"]
```

**Sources:** [app/(chat)/api/history/route.ts:6-37]()

### Endpoint: `DELETE /api/history`

Deletes all chats for the authenticated user. The endpoint validates the session and calls `deleteAllChatsByUserId` with the user's ID [app/(chat)/api/history/route.ts:39-49]().

**Sources:** [app/(chat)/api/history/route.ts:39-49]()

## Document API

The Document API manages document artifacts including code, spreadsheets, and text documents.

### Document API Operations

```mermaid
graph TB
    subgraph "GET /api/document"
        GetRequest["GET ?id=UUID"]
        GetAuth["Verify session (auth)"]
        GetDocs["getDocumentsById"]
        CheckOwnership1["document.userId === session.user.id"]
        ReturnDocs["Return documents[]"]
    end
    
    subgraph "POST /api/document"
        PostRequest["POST ?id=UUID<br/>body: documentSchema"]
        PostAuth["Verify session (auth)"]
        CheckExisting["getDocumentsById"]
        CheckOwnership2["Verify ownership if exists"]
        SaveDoc["saveDocument / updateDocumentContent"]
        ReturnDoc["Return document"]
    end
    
    subgraph "DELETE /api/document"
        DeleteRequest["DELETE ?id=UUID&timestamp=ISO"]
        DeleteAuth["Verify session (auth)"]
        GetForDelete["getDocumentsById"]
        CheckOwnership3["Verify ownership"]
        DeleteAfter["deleteDocumentsByIdAfterTimestamp"]
        ReturnDeleted["Return deleted count"]
    end
    
    GetRequest --> GetAuth
    GetAuth --> GetDocs
    GetDocs --> CheckOwnership1
    CheckOwnership1 --> ReturnDocs
    
    PostRequest --> PostAuth
    PostAuth --> CheckExisting
    CheckExisting --> CheckOwnership2
    CheckOwnership2 --> SaveDoc
    SaveDoc --> ReturnDoc
    
    DeleteRequest --> DeleteAuth
    DeleteAuth --> GetForDelete
    GetForDelete --> CheckOwnership3
    CheckOwnership3 --> DeleteAfter
    DeleteAfter --> ReturnDeleted
```

**Sources:** [app/(chat)/api/document/route.ts:19-158]()

### Endpoint: `GET /api/document`

Retrieves all versions of a document by ID [app/(chat)/api/document/route.ts:19-49](). It verifies that the `userId` of the retrieved document matches the current session [app/(chat)/api/document/route.ts:44-46]().

**Sources:** [app/(chat)/api/document/route.ts:19-49]()

### Endpoint: `POST /api/document`

Creates or updates a document version [app/(chat)/api/document/route.ts:51-108]().

**Request Body (`documentSchema`):**
- `content`: string [app/(chat)/api/document/route.ts:13]()
- `isManualEdit`: boolean (optional) [app/(chat)/api/document/route.ts:14]()
- `kind`: "text" | "code" | "image" | "sheet" [app/(chat)/api/document/route.ts:15]()
- `title`: string [app/(chat)/api/document/route.ts:16]()

**Behavior:**
- If `isManualEdit` is true and document exists, it calls `updateDocumentContent` [app/(chat)/api/document/route.ts:94-97]().
- Otherwise, it calls `saveDocument` to create a new version [app/(chat)/api/document/route.ts:99-105]().

**Sources:** [app/(chat)/api/document/route.ts:12-108]()

### Endpoint: `DELETE /api/document`

Deletes document versions created after a specified timestamp [app/(chat)/api/document/route.ts:110-158](). This is primarily used for rolling back changes when deleting trailing messages in a chat.

**Sources:** [app/(chat)/api/document/route.ts:110-158]()

## Vote API

The Vote API manages user feedback on assistant messages.

### Endpoint: `GET /api/vote`

Retrieves all votes for a specific chat [app/(chat)/api/vote/route.ts:12-42](). It verifies the user owns the `chatId` before returning votes [app/(chat)/api/vote/route.ts:35-37]().

### Endpoint: `PATCH /api/vote`

Submits or updates a vote on a message [app/(chat)/api/vote/route.ts:44-81]().

**Request Body (`voteSchema`):**
- `chatId`: string [app/(chat)/api/vote/route.ts:7]()
- `messageId`: string [app/(chat)/api/vote/route.ts:8]()
- `type`: "up" | "down" [app/(chat)/api/vote/route.ts:9]()

**Sources:** [app/(chat)/api/vote/route.ts:6-81]()

## Suggestions API

The Suggestions API retrieves AI-generated improvements for document content.

### Endpoint: `GET /api/suggestions`

Retrieves suggestions for a specific document [app/(chat)/api/suggestions/route.ts:5-37](). It fetches suggestions via `getSuggestionsByDocumentId` and verifies the `userId` of the first suggestion matches the session [app/(chat)/api/suggestions/route.ts:22-34]().

**Sources:** [app/(chat)/api/suggestions/route.ts:5-37]()

## Models API

The Models API provides a central point for the frontend to discover available models, their capabilities (vision, tools, reasoning), and their current operational status.

### Model Discovery Logic

The application interfaces with the **Vercel AI Gateway** to determine model details.

```mermaid
graph TD
    subgraph "lib/ai/models.ts"
        chatModels["chatModels (Static Registry)"]
        getCapabilities["getCapabilities()"]
        getAllGatewayModels["getAllGatewayModels()"]
        getModelAvailability["getModelAvailability(modelId)"]
    end

    subgraph "AI Gateway (External)"
        GatewayModels["/v1/models"]
        GatewayEndpoints["/v1/models/{id}/endpoints"]
    end

    getCapabilities -- "fetch capabilities" --> GatewayEndpoints
    getAllGatewayModels -- "fetch all models" --> GatewayModels
    getModelAvailability -- "fetch health/latency" --> GatewayEndpoints
```

### Capability Detection
The `getCapabilities` function maps static `chatModels` to their live capabilities by checking the `/endpoints` metadata on the AI Gateway [lib/ai/models.ts:66-107](). It detects:
- `reasoning`: Checked via `supported_parameters` containing "reasoning" [lib/ai/models.ts:95]().
- `tools`: Checked via `supported_parameters` containing "tools" [lib/ai/models.ts:96]().
- `vision`: Checked via `input_modalities` containing "image" [lib/ai/models.ts:97]().

### Availability and Health
The `getModelAvailability` function determines if a model is "healthy", "impacted", or "unknown" [lib/ai/models.ts:200-229](). An endpoint is considered "impacted" if [lib/ai/models.ts:186-198]():
- Uptime is below 99% [lib/ai/models.ts:182]().
- P50 latency exceeds 10s [lib/ai/models.ts:183]().
- P95 latency exceeds 30s [lib/ai/models.ts:184]().

**Sources:** [lib/ai/models.ts:66-107](), [lib/ai/models.ts:182-229]()

## Authentication and Authorization Patterns

### Ownership Verification
Resource APIs enforce a strict ownership check by comparing the resource's `userId` with `session.user.id`.

| Feature | Ownership Check Logic | Source |
|---------|-----------------------|--------|
| **History** | `getChatsByUserId({ id: session.user.id })` | [app/(chat)/api/history/route.ts:29-34]() |
| **Document** | `document.userId !== session.user.id` | [app/(chat)/api/document/route.ts:44-46]() |
| **Vote** | `chat.userId !== session.user.id` | [app/(chat)/api/vote/route.ts:35-37]() |
| **Suggestions** | `suggestion.userId !== session.user.id` | [app/(chat)/api/suggestions/route.ts:32-34]() |

### Error Handling
The `ChatbotError` class in `lib/errors.ts` standardizes error responses across all resource APIs [lib/errors.ts:38-80](). It maps error codes (e.g., `unauthorized:document`) to specific HTTP status codes and user-friendly messages [lib/errors.ts:87-122]().

**Sources:** [lib/errors.ts:38-141](), [app/(chat)/api/document/route.ts:44-46](), [app/(chat)/api/vote/route.ts:35-37]()

---

# Page: Server Actions

# Server Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(chat)/actions.ts](app/(chat)/actions.ts)
- [artifacts/actions.ts](artifacts/actions.ts)
- [lib/ai/prompts.ts](lib/ai/prompts.ts)

</details>



This page documents the Next.js server actions defined in the chatbot application. Server actions provide a mechanism for executing server-side logic directly from client components without creating explicit API routes. For comprehensive API route documentation, see [Chat API]() and [Resource APIs]().

---

## Overview

Server actions in this codebase are asynchronous server-side functions marked with the `"use server"` directive. They handle specific operations such as cookie management, title generation, message deletion, visibility updates, and artifact suggestions. These actions are often preferred for simple mutations or operations that interact with the Next.js request/response lifecycle (like cookies).

Core chat server actions are defined in [app/(chat)/actions.ts:1-83](), while artifact-specific actions are located in [artifacts/actions.ts:1-9]().

### Server Actions vs API Routes

| Aspect | Server Actions | API Routes |
|--------|---------------|------------|
| **Use Case** | Simple mutations, cookie operations, state updates | Complex operations, streaming responses, public endpoints |
| **Examples** | Save cookie, delete messages, update visibility | Chat streaming, file upload, document CRUD |
| **Return Type** | Direct serializable return values | HTTP responses (`Response.json`) |
| **Invocation** | Called as regular async functions | HTTP requests (`fetch`) |
| **Located In** | [app/(chat)/actions.ts:1-83]() | `app/api/*` directories |

Sources: [app/(chat)/actions.ts:1-83](), [artifacts/actions.ts:1-9]()

---

## System Architecture

The following diagram illustrates how Server Actions bridge the gap between Client UI components and the underlying Database/AI layers.

**Server Action Data Flow**
```mermaid
graph TB
    subgraph ClientSpace["Client Components"]
        ChatComponent["Chat Component"]
        MessageActions["Message Actions"]
        VisibilitySelector["Visibility Selector"]
        ModelSelector["Model Selector"]
        ArtifactView["Artifact View"]
    end
    
    subgraph ActionSpace["Server Actions"]
        SaveCookie["saveChatModelAsCookie (app/(chat)/actions.ts)"]
        GenTitle["generateTitleFromUserMessage (app/(chat)/actions.ts)"]
        DeleteTrailing["deleteTrailingMessages (app/(chat)/actions.ts)"]
        UpdateVisibility["updateChatVisibility (app/(chat)/actions.ts)"]
        GetSuggestions["getSuggestions (artifacts/actions.ts)"]
    end
    
    subgraph AILayer["AI Layer (lib/ai/*)"]
        getTitleModel["getTitleModel()"]
        generateText["generateText()"]
        titlePrompt["titlePrompt"]
    end
    
    subgraph DBLayer["Database Queries (lib/db/queries.ts)"]
        getMessageById["getMessageById"]
        getChatById["getChatById"]
        deleteMessages["deleteMessagesByChatIdAfterTimestamp"]
        updateVisibility["updateChatVisibilityById"]
        getSuggestionsByDocId["getSuggestionsByDocumentId"]
    end
    
    ModelSelector --> SaveCookie
    ChatComponent --> GenTitle
    MessageActions --> DeleteTrailing
    VisibilitySelector --> UpdateVisibility
    ArtifactView --> GetSuggestions
    
    GenTitle --> getTitleModel
    GenTitle --> generateText
    GenTitle --> titlePrompt
    
    DeleteTrailing --> getMessageById
    DeleteTrailing --> getChatById
    DeleteTrailing --> deleteMessages
    
    UpdateVisibility --> getChatById
    UpdateVisibility --> updateVisibility

    GetSuggestions --> getSuggestionsByDocId
```

**Server Action Architecture**: This diagram shows the primary server actions and their dependencies. Each action is invoked from specific client components and delegates to either Next.js runtime APIs, AI generation functions, or database queries.

Sources: [app/(chat)/actions.ts:1-83](), [artifacts/actions.ts:1-9](), [lib/db/queries.ts:1-15]()

---

## Server Action Reference

### saveChatModelAsCookie

Persists the user's selected chat model preference to a browser cookie.

**Signature:**
```typescript
export async function saveChatModelAsCookie(model: string): Promise<void>
```

**Implementation:**
The action retrieves the Next.js `cookies()` instance and sets a `chat-model` cookie with the provided model identifier [app/(chat)/actions.ts:18-21](). This cookie is later read on the server to initialize the model selector state.

Sources: [app/(chat)/actions.ts:18-21]()

---

### generateTitleFromUserMessage

Generates a concise chat title (2-5 words) summarizing the user's initial message.

**Signature:**
```typescript
export async function generateTitleFromUserMessage({
  message,
}: {
  message: UIMessage;
}): Promise<string>
```

**Implementation Details:**
1. **Model Selection**: Uses `getTitleModel()` to retrieve the model configured for title generation [app/(chat)/actions.ts:30]().
2. **Prompting**: Uses `titlePrompt` [lib/ai/prompts.ts:121-131]() which provides examples to ensure the AI outputs only the title text without prefixes like "Title:".
3. **Extraction**: Calls `getTextFromMessage(message)` to extract plain text from the `UIMessage` parts [app/(chat)/actions.ts:31]().
4. **Post-processing**: Cleans the resulting string by removing leading markdown characters (`#`, `*`), quotes, and whitespace [app/(chat)/actions.ts:37-39]().

Sources: [app/(chat)/actions.ts:23-40](), [lib/ai/prompts.ts:121-131](), [lib/utils.ts:16-16]()

---

### deleteTrailingMessages

Deletes all messages in a chat that occur after a specified message's timestamp. This is primarily used for the "branching" or "editing" feature where a user modifies a previous message, requiring the deletion of subsequent stale AI responses.

**Signature:**
```typescript
export async function deleteTrailingMessages({ id }: { id: string }): Promise<void>
```

**Data Flow and Security:**
1. **Auth Check**: Verifies the user is authenticated via `auth()` [app/(chat)/actions.ts:43-46]().
2. **Lookup**: Fetches the target message using `getMessageById` [app/(chat)/actions.ts:48]().
3. **Ownership**: Fetches the associated chat and verifies that `chat.userId` matches the session `user.id` [app/(chat)/actions.ts:53-56]().
4. **Deletion**: Executes `deleteMessagesByChatIdAfterTimestamp` to remove all messages in that chat created at or after the target message's timestamp [app/(chat)/actions.ts:58-61]().

Sources: [app/(chat)/actions.ts:42-62]()

---

### updateChatVisibility

Updates the visibility setting (e.g., `private` or `public`) of a specific chat.

**Signature:**
```typescript
export async function updateChatVisibility({
  chatId,
  visibility,
}: {
  chatId: string;
  visibility: VisibilityType;
}): Promise<void>
```

**Implementation:**
1. **Authorization**: Validates the session and ensures the user requesting the change is the owner of the chat [app/(chat)/actions.ts:71-79]().
2. **Persistence**: Calls `updateChatVisibilityById` to update the record in the database [app/(chat)/actions.ts:81]().

Sources: [app/(chat)/actions.ts:64-82]()

---

### getSuggestions

Retrieves AI-generated suggestions associated with a specific document artifact.

**Signature:**
```typescript
export async function getSuggestions({ documentId }: { documentId: string }): Promise<Array<any>>
```

**Implementation:**
The action calls `getSuggestionsByDocumentId` from the database query layer [artifacts/actions.ts:6](). It returns an empty array if no suggestions are found [artifacts/actions.ts:7](). This is typically used by the Artifacts side panel to display contextual improvements or feedback on documents.

Sources: [artifacts/actions.ts:5-8]()

---

## Authorization Patterns

Server actions in this codebase implement a consistent authorization pattern to prevent Insecure Direct Object Reference (IDOR) vulnerabilities.

**Ownership Verification Sequence**
```mermaid
sequenceDiagram
    participant Client as "Client Component"
    participant Action as "Server Action (app/(chat)/actions.ts)"
    participant Auth as "NextAuth (auth)"
    participant DB as "Database (lib/db/queries.ts)"

    Client->>Action: "Invoke Action (e.g. chatId)"
    Action->>Auth: "Check Session"
    Auth-->>Action: "User Session (userId)"
    Action->>DB: "getChatById(chatId)"
    DB-->>Action: "Chat Record"
    alt "is Owner (chat.userId === session.user.id)"
        Action->>DB: "Perform Mutation (e.g. updateChatVisibilityById)"
        DB-->>Action: "Success"
        Action-->>Client: "Return Result"
    else "not Owner"
        Action-->>Client: "Throw Error('Unauthorized')"
    end
```

**Ownership Verification Flow**: As seen in `deleteTrailingMessages` [app/(chat)/actions.ts:42-62]() and `updateChatVisibility` [app/(chat)/actions.ts:64-82](), the action explicitly checks if the `userId` in the database matches the `userId` in the session before proceeding with any mutation.

Sources: [app/(chat)/actions.ts:42-82]()

---

# Page: Frontend Components

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/globals.css](app/globals.css)
- [components.json](components.json)

</details>



## Purpose and Scope

This section provides an overview of the frontend component architecture, including component organization, composition patterns, styling approaches, and integration with state management. The application uses React Server Components and Next.js App Router patterns alongside client-side interactivity.

For details on the root layout, theme configuration, and global providers, see [Layout and Theming](#6.1). For documentation of individual UI primitives and the specialized `ai-elements` library, see [UI Component Library](#6.2). For real-time streaming and data updates, see [Data Streaming and Real-time Updates](#6.3).

Related topics: The Chat component itself is documented in [Chat Interface](#4.1), message rendering in [Message System](#4.2), and input handling in [Multimodal Input](#4.3).

**Sources:** [app/layout.tsx:1-87](), [components.json:1-21]()

---

## Component Architecture Overview

The application follows a tiered component hierarchy with clear separation between global providers, feature-specific components, and reusable UI primitives. It leverages `shadcn/ui` for base primitives and a specialized `ai-elements` library for AI-specific UI patterns.

### Component Hierarchy Diagram

```mermaid
graph TB
    subgraph RootLayer["Root Layer (Server Components)"]
        RootLayout["RootLayout<br/>app/layout.tsx"]
        Metadata["Metadata<br/>SEO, viewport config"]
        Fonts["Fonts<br/>Geist, Geist Mono"]
    end
    
    subgraph GlobalProviders["Global Providers (Client)"]
        ThemeProvider["ThemeProvider<br/>next-themes"]
        SessionProvider["SessionProvider<br/>next-auth/react"]
        TooltipProvider["TooltipProvider<br/>radix-ui"]
    end
    
    subgraph FeatureComponents["Feature Components"]
        ChatShell["ChatShell<br/>components/chat-shell.tsx"]
        MultimodalInput["MultimodalInput<br/>components/multimodal-input.tsx"]
        Artifacts["Artifacts<br/>components/artifacts.tsx"]
    end
    
    subgraph AIElements["AI Elements Library"]
        Message["Message"]
        MessageBranch["MessageBranch"]
        ModelSelector["ModelSelector"]
        Reasoning["Reasoning"]
    end
    
    subgraph UIPrimitives["UI Primitives (shadcn/ui)"]
        Button["Button"]
        Sidebar["Sidebar"]
        Dialog["Dialog"]
        Tooltip["Tooltip"]
    end
    
    RootLayout --> Metadata
    RootLayout --> Fonts
    RootLayout --> GlobalProviders
    
    GlobalProviders --> ThemeProvider
    GlobalProviders --> SessionProvider
    GlobalProviders --> TooltipProvider
    
    GlobalProviders --> FeatureComponents
    
    FeatureComponents --> AIElements
    FeatureComponents --> UIPrimitives
    AIElements --> UIPrimitives
```

**Sources:** [app/layout.tsx:51-87](), [components.json:13-19]()

---

## Root Layout Configuration

The `RootLayout` component serves as the application entry point, configuring global settings and providers.

### Font Configuration

The application uses two custom fonts loaded via `next/font/google`:

| Font | Variable | Subsets | Purpose |
|------|----------|---------|---------|
| `Geist` | `--font-geist` | latin | Primary UI text [app/layout.tsx:19-23]() |
| `Geist_Mono` | `--font-geist-mono` | latin | Code blocks, monospace content [app/layout.tsx:25-29]() |

Font variables are applied to the `<html>` element via CSS custom properties at [app/layout.tsx:58]().

### Theme Color Meta Tag

A client-side script dynamically updates the `theme-color` meta tag based on dark mode state to ensure the browser chrome matches the UI:

- Light theme: `hsl(0 0% 100%)` [app/layout.tsx:31]()
- Dark theme: `hsl(240deg 10% 3.92%)` [app/layout.tsx:32]()

The script uses a `MutationObserver` to watch for class changes on the `<html>` element at [app/layout.tsx:33-49]().

### Global Providers

Three primary providers wrap the application content:

1. **ThemeProvider** - Manages dark mode with system preference detection [app/layout.tsx:71-76]()
2. **SessionProvider** - Provides NextAuth session context for user authentication [app/layout.tsx:77-81]()
3. **TooltipProvider** - Enables accessible tooltips across the application [app/layout.tsx:80]()

**Sources:** [app/layout.tsx:1-87]()

---

## Styling and Theming

### OKLCH Color System

The application uses the OKLCH color space for its design tokens in `app/globals.css`. OKLCH provides better perceptual uniformity, ensuring that color transformations (like darkening or lightening) feel natural to the human eye.

| Token | Light Value (OKLCH) | Dark Value (OKLCH) |
|-------|-------------|------------|
| `--background` | `0.985 0 0` | `0.195 0 0` |
| `--foreground` | `0.12 0 0` | `0.94 0 0` |
| `--primary` | `0.12 0 0` | `0.94 0 0` |
| `--muted` | `0.94 0 0` | `0.165 0 0` |
| `--sidebar` | `0.97 0 0` | `0.175 0 0` |

**Sources:** [app/globals.css:51-128]()

### TailwindCSS v4 Integration

The codebase uses Tailwind CSS v4, which moves configuration into the CSS file itself:
- **@theme inline**: Defines design tokens and radius variables directly in CSS [app/globals.css:11-47]().
- **Custom Utilities**: Defines specific patterns like `no-scrollbar`, `text-balance`, and `skeleton` animations [app/globals.css:199-246]().
- **Dark Mode**: Handled via the `.dark` class selector and the `@custom-variant dark` directive [app/globals.css:6-141]().
- **Markdown Styling**: Integrated via `@tailwindcss/typography` and specialized styling for `streamdown` [app/globals.css:4-9]().

**Sources:** [app/globals.css:1-246]()

---

## Data Streaming and UI Sync

The frontend is designed for high-performance AI interactions, utilizing specialized components to handle real-time data.

### Streaming Lifecycle Diagram

```mermaid
sequenceDiagram
    participant S as Server (/api/chat)
    participant DSH as DataStreamHandler
    participant DSP as DataStreamProvider
    participant UI as AI Elements (Message/Tool)

    S->>DSH: Send Chunked Stream (Text, Tool, Delta)
    DSH->>DSP: Parse and Update Context
    DSP->>UI: Trigger Re-render with New Data
    UI->>UI: Update Shimmer/Reasoning State
```

For details on how the `DataStreamHandler` processes these updates, see [Data Streaming and Real-time Updates](#6.3).

**Sources:** [app/globals.css:239-246](), [components.json:18-19]()

---

## Summary

The frontend component architecture is built on five core pillars:

1. **Hierarchical Organization** - Root layout and global providers feeding into feature-specific shells.
2. **Layered UI Library** - `shadcn/ui` for general primitives and `ai-elements` for AI-native patterns like message branching and reasoning.
3. **Perceptual Theming** - Centralized OKLCH color system for consistent, accessible light and dark modes.
4. **Streaming-First Design** - Components designed to handle incremental updates (deltas) for text, code, and structured data.
5. **Modern Styling** - Full utilization of Tailwind CSS v4 and CSS variables for dynamic UI state.

For detailed documentation:
- Layout and theming: See [Layout and Theming](#6.1)
- Individual UI components: See [UI Component Library](#6.2)
- Real-time updates: See [Data Streaming and Real-time Updates](#6.3)

**Sources:** [app/layout.tsx](), [app/globals.css](), [components.json]()

---

# Page: Layout and Theming

# Layout and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(auth)/login/page.tsx](app/(auth)/login/page.tsx)
- [app/(auth)/register/page.tsx](app/(auth)/register/page.tsx)
- [app/globals.css](app/globals.css)
- [app/layout.tsx](app/layout.tsx)
- [components/theme-provider.tsx](components/theme-provider.tsx)
- [postcss.config.mjs](postcss.config.mjs)

</details>



This document covers the application's root layout structure, theme system, design tokens, typography configuration, and global providers. It explains how the application establishes visual consistency through the OKLCH color system, implements dark mode, and provides essential global contexts for sessions and tooltips.

---

## Root Layout Structure

The application uses the Next.js App Router with a hierarchical layout system. The `RootLayout` establishes the global configuration applied to all pages, including fonts, themes, and authentication contexts.

```mermaid
graph TB
    RootLayout["RootLayout<br/>(app/layout.tsx)"]
    HTMLElement["html element<br/>suppressHydrationWarning"]
    Head["head<br/>THEME_COLOR_SCRIPT"]
    Body["body<br/>antialiased"]
    ThemeProvider["ThemeProvider<br/>components/theme-provider.tsx"]
    SessionProvider["SessionProvider<br/>next-auth/react"]
    TooltipProvider["TooltipProvider<br/>components/ui/tooltip.tsx"]
    Children["children<br/>(page content)"]
    
    RootLayout --> HTMLElement
    HTMLElement --> Head
    HTMLElement --> Body
    Body --> ThemeProvider
    ThemeProvider --> SessionProvider
    SessionProvider --> TooltipProvider
    TooltipProvider --> Children
    
    GeistFont["Geist font<br/>--font-geist"]
    GeistMono["Geist_Mono font<br/>--font-geist-mono"]
    
    GeistFont -.-> HTMLElement
    GeistMono -.-> HTMLElement
```

**Sources:** [app/layout.tsx:51-86]()

The `RootLayout` component performs several critical setup tasks:

| Responsibility | Implementation | Location |
|---|---|---|
| Font Loading | `Geist` and `Geist_Mono` via `next/font/google` | [app/layout.tsx:19-29]() |
| Theme Infrastructure | `ThemeProvider` with system theme detection | [app/layout.tsx:71-76]() |
| Authentication Context | `SessionProvider` from NextAuth.js | [app/layout.tsx:77-81]() |
| Tooltip Context | `TooltipProvider` for accessible tooltips | [app/layout.tsx:80]() |
| Hydration Suppression | `suppressHydrationWarning` on `html` element | [app/layout.tsx:60]() |
| Mobile Theme Color | Dynamic `theme-color` meta tag script | [app/layout.tsx:33-49]() |

**Sources:** [app/layout.tsx:1-86]()

---

## Theme System and Dark Mode

The application implements a comprehensive dark mode system using `next-themes`. The theme can be set to `light`, `dark`, or `system` (following OS preferences).

```mermaid
sequenceDiagram
    participant Browser
    participant THEME_COLOR_SCRIPT
    participant ThemeProvider
    participant HTMLElement
    participant CSSVariables
    
    Browser->>ThemeProvider: "Initial render"
    ThemeProvider->>ThemeProvider: "Read defaultTheme: 'system'"
    ThemeProvider->>ThemeProvider: "Check OS preference"
    ThemeProvider->>HTMLElement: "Add class: 'dark' or remove"
    HTMLElement->>CSSVariables: "Apply :root or .dark tokens"
    
    Browser->>THEME_COLOR_SCRIPT: "DOMContentLoaded"
    THEME_COLOR_SCRIPT->>THEME_COLOR_SCRIPT: "Create MutationObserver"
    THEME_COLOR_SCRIPT->>HTMLElement: "Watch class attribute"
    
    ThemeProvider->>HTMLElement: "Toggle .dark class"
    THEME_COLOR_SCRIPT->>THEME_COLOR_SCRIPT: "Detect class change"
    THEME_COLOR_SCRIPT->>Browser: "Update theme-color meta tag"
```

**Sources:** [app/layout.tsx:33-49](), [app/layout.tsx:71-76]()

### ThemeProvider Configuration

The `ThemeProvider` is configured to use class-based theming, allowing Tailwind's `dark:` variant to function correctly via the custom variant defined in `globals.css`.

```typescript
// Configuration from app/layout.tsx:71-76
<ThemeProvider
  attribute="class"              // Uses .dark class on <html>
  defaultTheme="system"          // Respects OS preference
  disableTransitionOnChange      // Prevents flash during theme switch
  enableSystem                   // Allows system theme detection
>
```

**Sources:** [app/layout.tsx:71-76](), [app/globals.css:6-6]()

### Mobile Safari Theme Color

A custom script updates the browser chrome color to match the active theme background. This prevents the "white bar" effect in mobile browsers when the app is in dark mode.

| Color | Value | Context |
|---|---|---|
| `LIGHT_THEME_COLOR` | `hsl(0 0% 100%)` | [app/layout.tsx:31]() |
| `DARK_THEME_COLOR` | `hsl(240deg 10% 3.92%)` | [app/layout.tsx:32]() |

The `THEME_COLOR_SCRIPT` uses a `MutationObserver` to watch for changes to the `html` element's `class` attribute and updates the `theme-color` meta tag dynamically.

**Sources:** [app/layout.tsx:33-49]()

---

## Design Tokens (OKLCH Color System)

The application uses the **OKLCH** color space for its design tokens. OKLCH provides a more perceptually uniform way to define colors compared to HSL, ensuring consistent lightness and chroma across different hues.

```mermaid
graph LR
    subgraph "Light Mode (:root)"
        L_BG["--background: oklch(0.985 0 0)"]
        L_FG["--foreground: oklch(0.12 0 0)"]
        L_PRI["--primary: oklch(0.12 0 0)"]
    end
    
    subgraph "Dark Mode (.dark)"
        D_BG["--background: oklch(0.195 0 0)"]
        D_FG["--foreground: oklch(0.94 0 0)"]
        D_PRI["--primary: oklch(0.94 0 0)"]
    end
    
    subgraph "Tailwind Theme (@theme)"
        T_BG["--color-background: var(--background)"]
        T_FG["--color-foreground: var(--foreground)"]
        T_PRI["--color-primary: var(--primary)"]
    end
    
    L_BG --> T_BG
    D_BG --> T_BG
    L_FG --> T_FG
    D_FG --> T_FG
```

**Sources:** [app/globals.css:49-95](), [app/globals.css:97-141]()

### Token Categories

The design system organizes tokens into semantic categories mapped to Tailwind utility classes in the `@theme inline` block.

#### Core Colors (OKLCH)

| Token | Light Mode | Dark Mode | Usage |
|---|---|---|---|
| `--background` | `0.985 0 0` | `0.195 0 0` | Main page background |
| `--foreground` | `0.12 0 0` | `0.94 0 0` | Primary text color |
| `--primary` | `0.12 0 0` | `0.94 0 0` | Primary actions |
| `--muted` | `0.94 0 0` | `0.165 0 0` | Subdued backgrounds |
| `--accent` | `0.965 0 0` | `0.26 0 0` | Hover states |

**Sources:** [app/globals.css:51-63](), [app/globals.css:98-110]()

#### Sidebar Tokens

The sidebar uses a specific set of tokens to maintain a distinct visual identity from the main chat area:

```css
/* Light mode sidebar - app/globals.css:74-81 */
--sidebar: oklch(0.97 0 0);
--sidebar-foreground: oklch(0.38 0 0);
--sidebar-primary: oklch(0.12 0 0);
--sidebar-border: oklch(0.88 0 0);
```

**Sources:** [app/globals.css:74-81](), [app/globals.css:121-128]()

#### Elevation and Shadows

The system defines specific shadow tokens for different UI depths:

| Shadow Token | Usage |
|---|---|
| `--shadow-card` | Standard card elevation |
| `--shadow-float` | Modals and floating menus |
| `--shadow-composer` | Chat input area elevation |
| `--shadow-glow` | Subtle glow effects |

**Sources:** [app/globals.css:83-90](), [app/globals.css:130-141]()

---

## Typography and Global Styles

The application uses two custom fonts from Google Fonts, loaded via `next/font/google`.

### Font Configuration

```typescript
// app/layout.tsx:19-29
const geist = Geist({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-geist",
});

const geistMono = Geist_Mono({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-geist-mono",
});
```

The font variables are applied to the `html` tag: `<html className="${geist.variable} ${geistMono.variable}">`.

**Sources:** [app/layout.tsx:19-29](), [app/layout.tsx:58]()

### Base Styles and Anti-aliasing

The `globals.css` file enforces high-quality text rendering across browsers:

```css
/* app/globals.css:143-154 */
@layer base {
  body {
    @apply bg-background text-foreground;
    font-feature-settings: "ss01", "ss02", "cv01";
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    text-rendering: optimizeLegibility;
  }
}
```

**Sources:** [app/globals.css:143-154]()

---

## Editor Styling (CodeMirror & ProseMirror)

The application includes specific styles for embedded editors used in artifacts and message editing.

### CodeMirror (Code Artifacts)

CodeMirror styling is integrated into `globals.css` (specifically within the `streamdown` source and global overrides) to ensure the editor matches the application's theme and OKLCH color palette.

```css
/* app/globals.css:4-5 */
@source "../node_modules/streamdown/dist/index.js";
```

The system uses `streamdown` for rendering Markdown and code blocks, which includes its own styling logic that is integrated into the Tailwind build process.

**Sources:** [app/globals.css:4-5]()

### ProseMirror (Text Artifacts)

The text editor (ProseMirror) utilizes Tailwind's typography plugin (`@tailwindcss/typography`) for rendering rich text content within the UI.

```css
/* app/globals.css:9 */
@plugin "@tailwindcss/typography";

/* Base prose configuration in app/globals.css:186-189 */
p {
  line-height: 1.6;
}
```

**Sources:** [app/globals.css:9](), [app/globals.css:186-189]()

---

## Global Providers and Contexts

The `RootLayout` wraps the component tree in several providers that facilitate data flow for theming, authentication, and UI state.

| Provider | Purpose | Implementation |
|---|---|---|
| `ThemeProvider` | Manages light/dark/system theme state | [app/layout.tsx:71-76]() |
| `SessionProvider` | Provides NextAuth session data to client components | [app/layout.tsx:77-81]() |
| `TooltipProvider` | Enables accessible tooltips across the app | [app/layout.tsx:80]() |

The `SessionProvider` is configured with a custom `basePath` to support proxying or specific API route structures:
`basePath={\`${process.env.NEXT_PUBLIC_BASE_PATH ?? ""}/api/auth\`}`.

**Sources:** [app/layout.tsx:77-79]()

---

# Page: UI Component Library

# UI Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/ai-elements/code-block.tsx](components/ai-elements/code-block.tsx)
- [components/ai-elements/conversation.tsx](components/ai-elements/conversation.tsx)
- [components/ai-elements/message.tsx](components/ai-elements/message.tsx)
- [components/ai-elements/prompt-input.tsx](components/ai-elements/prompt-input.tsx)
- [components/ai-elements/reasoning.tsx](components/ai-elements/reasoning.tsx)
- [components/ai-elements/shimmer.tsx](components/ai-elements/shimmer.tsx)
- [components/ai-elements/suggestion.tsx](components/ai-elements/suggestion.tsx)
- [components/ai-elements/tool.tsx](components/ai-elements/tool.tsx)
- [components/ui/alert-dialog.tsx](components/ui/alert-dialog.tsx)
- [components/ui/badge.tsx](components/ui/badge.tsx)
- [components/ui/button-group.tsx](components/ui/button-group.tsx)
- [components/ui/button.tsx](components/ui/button.tsx)
- [components/ui/collapsible.tsx](components/ui/collapsible.tsx)
- [components/ui/command.tsx](components/ui/command.tsx)
- [components/ui/dialog.tsx](components/ui/dialog.tsx)
- [components/ui/dropdown-menu.tsx](components/ui/dropdown-menu.tsx)
- [components/ui/hover-card.tsx](components/ui/hover-card.tsx)
- [components/ui/input-group.tsx](components/ui/input-group.tsx)
- [components/ui/input.tsx](components/ui/input.tsx)
- [components/ui/label.tsx](components/ui/label.tsx)
- [components/ui/scroll-area.tsx](components/ui/scroll-area.tsx)
- [components/ui/select.tsx](components/ui/select.tsx)
- [components/ui/separator.tsx](components/ui/separator.tsx)
- [components/ui/sheet.tsx](components/ui/sheet.tsx)
- [components/ui/sidebar.tsx](components/ui/sidebar.tsx)
- [components/ui/skeleton.tsx](components/ui/skeleton.tsx)
- [components/ui/spinner.tsx](components/ui/spinner.tsx)
- [components/ui/textarea.tsx](components/ui/textarea.tsx)
- [components/ui/tooltip.tsx](components/ui/tooltip.tsx)

</details>



This document catalogs the reusable UI components available throughout the chatbot application. These components are organized into two layers: the **shadcn/ui** primitives for general-purpose UI and the **ai-elements** library specifically designed for AI chat interfaces.

## Overview

The UI component library is organized into:
- **shadcn/ui Primitives**: Low-level components like `Button`, `Input`, `Dialog`, and `Sidebar` located in `components/ui/`.
- **AI Elements**: Higher-level components in `components/ai-elements/` designed for LLM interactions, including `Message`, `Tool`, `ModelSelector`, and `PromptInput`.

All components follow a functional React pattern with TypeScript, utilize Tailwind CSS for styling via the `cn()` utility, and support both light and dark themes.

## AI Elements Library

The `ai-elements` library provides the specialized building blocks for the chat experience, bridging the gap between raw AI SDK data and the visual interface.

### Message and Conversation
The `Message` component handles the rendering of chat bubbles, while `Conversation` manages the scrollable container.

- **Message**: Renders user or assistant messages with specific alignment and styling based on the `from` prop. [components/ai-elements/message.tsx:38-47]()
- **MessageBranch**: Enables multi-path conversations. It uses a `MessageBranchContext` to manage navigation between different assistant responses for the same user prompt. [components/ai-elements/message.tsx:124-194]()
- **Conversation**: Built on `use-stick-to-bottom`, it ensures the chat stays pinned to the bottom during streaming while providing a `ConversationScrollButton` to return to the bottom if the user scrolls up. [components/ai-elements/conversation.tsx:13-21](), [components/ai-elements/conversation.tsx:74-101]()

### Tool Execution UI
The `Tool` component provides a structured, collapsible interface for AI tool calls and results.

- **Status Badges**: Visual indicators for tool states such as `approval-requested`, `input-streaming`, and `output-available`. [components/ai-elements/tool.tsx:48-73]()
- **ToolInput/Output**: Renders tool parameters and results using `CodeBlock` for JSON data. [components/ai-elements/tool.tsx:120-172]()

### Specialized Inputs
- **PromptInput**: A complex input system supporting text, file attachments, and drag-and-drop. It utilizes a `PromptInputProvider` to lift state when needed. [components/ai-elements/prompt-input.tsx:171-260]()
- **ModelSelector**: A specialized popover using `Command` for searching and selecting AI models, featuring provider logos. [components/ai-elements/model-selector.tsx:23-57]()

### UI Utilities
- **CodeBlock**: A syntax-highlighting component powered by **Shiki**. It supports async highlighter loading and caching to prevent UI blocking. [components/ai-elements/code-block.tsx:141-237]()
- **Shimmer & Reasoning**: Components for displaying loading states and expandable "thinking" processes from the model. [components/ai-elements/shimmer.tsx](), [components/ai-elements/reasoning.tsx]()

**Sources:** [components/ai-elements/message.tsx:38-194](), [components/ai-elements/conversation.tsx:13-101](), [components/ai-elements/tool.tsx:48-172](), [components/ai-elements/code-block.tsx:141-237]()

## Core Primitives (shadcn/ui)

### Button
The `Button` component is a versatile action element with multiple variants and sizes defined via `class-variance-authority` (CVA). [components/ui/button.tsx:7-40]()

| Variant | Purpose |
| :--- | :--- |
| `default` | Primary actions (solid background) |
| `outline` | Secondary actions (bordered) |
| `ghost` | Low-emphasis actions (hover background only) |
| `destructive` | Danger actions (red tint) |

**Sizes:** `default`, `xs`, `sm`, `lg`, `icon`, `icon-xs`, `icon-sm`, `icon-lg`. [components/ui/button.tsx:23-33]()

### Form Controls
- **Input**: A standard single-line text input with custom focus rings and `rounded-4xl` styling. [components/ui/input.tsx:5-17]()
- **Textarea**: A multi-line input using `field-sizing-content` to automatically adjust height based on content. [components/ui/textarea.tsx:5-16]()
- **Select**: A custom select implementation based on Radix UI, including `SelectTrigger`, `SelectContent`, and `SelectItem`. [components/ui/select.tsx:9-195]()

### Overlays and Dialogs
- **Dialog**: Used for modal interactions. [components/ui/dialog.tsx:10-165]()
- **Sheet**: Provides a "drawer" interface that slides in from edges. It is the foundation for the mobile sidebar. [components/ui/sheet.tsx:10-144]()
- **Tooltip**: Provides brief descriptions on hover with a 0ms default delay. [components/ui/tooltip.tsx:8-57]()
- **Alert Dialog**: A specialized modal for destructive or important confirmations. [components/ui/alert-dialog.tsx:9-199]()
- **Dropdown Menu**: Used for context menus and model selection lists. [components/ui/dropdown-menu.tsx:9-215]()

### Navigation: Sidebar System
The sidebar system manages the primary application navigation, persisting state via a cookie.

Title: Sidebar Architecture
```mermaid
graph TD
    subgraph "State Management"
        SP["SidebarProvider"]
        SC["SidebarContext"]
        US["useSidebar"]
    end

    subgraph "Visual Components"
        S["Sidebar"]
        ST["SidebarTrigger"]
        SG["SidebarGroup"]
        SI["SidebarMenu"]
        SK["Skeleton"]
    end

    SP --> SC
    SC --> US
    US -.-> S
    S --> ST
    S --> SG
    SG --> SI
    SI --> SK
```

**Key Constants:**
- `SIDEBAR_WIDTH`: 16rem [components/ui/sidebar.tsx:29]()
- `SIDEBAR_COOKIE_NAME`: "sidebar_state" [components/ui/sidebar.tsx:27]()
- `SIDEBAR_KEYBOARD_SHORTCUT`: "b" (Cmd+B) [components/ui/sidebar.tsx:32]()

**Sources:** [components/ui/sidebar.tsx:27-230](), [components/ui/button.tsx:7-65](), [components/ui/input.tsx:5-17](), [components/ui/select.tsx:9-195](), [components/ui/sheet.tsx:10-144](), [components/ui/alert-dialog.tsx:9-199]()

## Component Architecture

The following diagrams bridge the gap between high-level UI concepts and specific code entities.

### UI Hierarchy Mapping
This diagram shows how complex AI elements are composed of lower-level primitives.

Title: AI Elements to Code Entity Mapping
```mermaid
graph BT
    subgraph "Natural Language / UI Space"
        MS["ModelSelector"]
        PI["PromptInput"]
        TB["Tool"]
        CB["CodeBlock"]
    end

    subgraph "Code Entity Space (components/ui/)"
        P["Popover"]
        C["Command"]
        D["Dialog/Sheet"]
        B["Button"]
        S["Select"]
        I["Input"]
    end

    MS --> P
    MS --> C
    PI --> B
    PI --> I
    TB --> D
    CB --> S
```

**Sources:** [components/ai-elements/model-selector.tsx:23-57](), [components/ai-elements/prompt-input.tsx:19-50](), [components/ai-elements/tool.tsx:7-11](), [components/ai-elements/code-block.tsx:11-18]()

### Class Diagram: AI Component Relationships

Title: AI Element Relationships
```mermaid
classDiagram
    class MessageBranch {
        +currentBranch: number
        +totalBranches: number
        +goToNext()
        +goToPrevious()
    }
    class PromptInputProvider {
        +textInput: string
        +attachmentFiles: File[]
        +add(files)
        +remove(id)
    }
    class Tool {
        +state: ToolPart.state
        +input: any
        +output: any
    }
    class CodeBlock {
        +code: string
        +language: string
        +highlightCode()
    }

    MessageBranch "1" -- "*" Message : contains
    PromptInputProvider ..> PromptInput : provides state
    Tool ..> CodeBlock : uses for JSON display
```

**Sources:** [components/ai-elements/message.tsx:115-194](), [components/ai-elements/prompt-input.tsx:171-259](), [components/ai-elements/tool.tsx:120-172](), [components/ai-elements/code-block.tsx:102-172]()

## Usage Patterns

### Responsive Sidebar
The `Sidebar` component automatically switches between a persistent desktop view and a mobile-friendly `Sheet` (drawer) based on the `isMobile` flag from `useIsMobile`.
- **Mobile**: Renders as a `Sheet` with `side="bottom"` and `h-[70dvh]`. [components/ui/sidebar.tsx:174-195]()
- **Desktop**: Renders as a `div` with `data-state` transitions and persistent width. [components/ui/sidebar.tsx:197-228]()

### Async Syntax Highlighting
The `CodeBlock` component uses a singleton `highlighterCache` and a `tokensCache` to ensure that once a language (like `typescript` or `python`) is loaded via Shiki, it is reused across all instances to maintain performance. [components/ai-elements/code-block.tsx:123-134]()

### Badge Variants
Badges are used for tool status and message metadata. Variants include `default`, `secondary`, `destructive`, `outline`, `ghost`, and `link`. [components/ui/badge.tsx:11-22]()

**Sources:** [components/ui/sidebar.tsx:174-228](), [components/ai-elements/code-block.tsx:123-134](), [components/ui/badge.tsx:7-49]()

---

# Page: Data Streaming and Real-time Updates

# Data Streaming and Real-time Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/chat/data-stream-handler.tsx](components/chat/data-stream-handler.tsx)
- [components/chat/data-stream-provider.tsx](components/chat/data-stream-provider.tsx)
- [components/chat/message.tsx](components/chat/message.tsx)
- [hooks/use-active-chat.tsx](hooks/use-active-chat.tsx)
- [hooks/use-auto-resume.ts](hooks/use-auto-resume.ts)
- [lib/types.ts](lib/types.ts)

</details>



## Purpose and Scope

This document explains the real-time data streaming architecture that enables live updates to the chat interface and artifact display during AI response generation. It covers the client-side `DataStreamProvider`, the `DataStreamHandler` logic, the `useDataStream` hook, and how custom data types facilitate artifact state updates and chat title streaming.

For information about the core chat API endpoint, see **5.1 Chat API**. For details about artifacts and document editing, see **4.5 Artifacts and Document Editing**.

---

## Overview

The application uses Server-Sent Events (SSE) streaming to deliver AI responses and metadata updates in real-time. The streaming architecture consists of three main components:

1.  **Server-side streaming**: The `/api/chat` route creates a UI message stream using the AI SDK.
2.  **Data stream parts**: Typed messages that carry different kinds of real-time updates (deltas, titles, IDs) via the `CustomUIDataTypes` interface [lib/types.ts:37-51]().
3.  **Client-side handlers**: The `DataStreamProvider` [components/chat/data-stream-provider.tsx:21-41]() and `DataStreamHandler` [components/chat/data-stream-handler.tsx:11-91]() which process incoming parts to update global state.

This enables users to see AI responses appear word-by-word, artifacts update in real-time, and chat titles generate asynchronously without blocking the main response.

**Sources:** [lib/types.ts:37-51](), [components/chat/data-stream-provider.tsx:21-41](), [components/chat/data-stream-handler.tsx:11-91]()

---

## Streaming Architecture

The following diagram illustrates the complete flow of data from the AI model through the streaming pipeline to the UI, bridging the "Natural Language Space" to "Code Entity Space".

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant AI as "AI Model (streamText)"
    participant Route as "/api/chat (POST)"
    participant Provider as "DataStreamProvider"
    participant Handler as "DataStreamHandler"
    participant Artifact as "useArtifact Hook"
    participant UI as "ChatMessage Component"

    AI->>Route: Stream Chunks / Tool Calls
    Route->>Provider: onData(dataPart)
    Provider->>Handler: useEffect([dataStream])
    
    rect secondary
    Note over Handler: Process CustomUIDataTypes
    Handler->>Artifact: setArtifact(draft)
    Artifact-->>UI: Re-render Artifact UI
    end

    Provider->>UI: useDataStream()
    UI->>UI: Update WaitingStatus
```

**Sources:** [components/chat/data-stream-provider.tsx:21-41](), [components/chat/data-stream-handler.tsx:11-91](), [hooks/use-active-chat.tsx:113-119](), [components/chat/message.tsx:26-27]()

---

## Data Stream Provider and Hook

The `DataStreamProvider` [components/chat/data-stream-provider.tsx:21-41]() maintains the raw state of the incoming data stream and the specific "waiting status" of the AI model.

### useDataStream Hook
The `useDataStream` hook [components/chat/data-stream-provider.tsx:43-49]() allows components to access:
*   `dataStream`: An array of `DataUIPart<CustomUIDataTypes>` [components/chat/data-stream-provider.tsx:9-9]().
*   `waitingStatus`: Information about the current processing phase (waiting, health, thinking) [lib/types.ts:30-35]().

This is used by the `WaitingText` component [components/chat/message.tsx:25-40]() to show the user what the model is doing before text starts streaming.

**Sources:** [components/chat/data-stream-provider.tsx:21-49](), [lib/types.ts:30-35](), [components/chat/message.tsx:25-40]()

---

## Data Stream Handler

The `DataStreamHandler` [components/chat/data-stream-handler.tsx:11-91]() is a "headless" component that listens for changes in the `dataStream` and dispatches updates to other state managers.

### Processing Pipeline

```mermaid
graph TB
    DS["dataStream (CustomUIDataTypes)"]
    Handler["DataStreamHandler.tsx"]
    SWR["SWR mutate()"]
    Artifact["useArtifact.ts"]

    DS --> Handler
    Handler -->|"data-chat-title"| SWR
    Handler -->|"data-id / data-kind / data-title"| Artifact
    Handler -->|"data-clear / data-finish"| Artifact
    Handler -->|"artifactDefinition.onStreamPart"| Artifact
```

When a new part arrives:
1.  **Chat Title**: If the type is `data-chat-title`, it triggers a re-validation of the chat history sidebar via `mutate(unstable_serialize(getChatHistoryPaginationKey))` [components/chat/data-stream-handler.tsx:26-29]().
2.  **Artifact Metadata**: Parts like `data-id`, `data-title`, and `data-kind` update the current artifact's metadata and set its status to `"streaming"` [components/chat/data-stream-handler.tsx:49-68]().
3.  **Lifecycle**: `data-clear` resets content, and `data-finish` sets the artifact status to `"idle"` [components/chat/data-stream-handler.tsx:70-81]().
4.  **Specialized Deltas**: It calls `artifactDefinition.onStreamPart` [components/chat/data-stream-handler.tsx:35-41](), allowing specific artifact types (like code or sheets) to handle their own incremental updates (e.g., `codeDelta`, `sheetDelta`).

**Sources:** [components/chat/data-stream-handler.tsx:25-88](), [lib/types.ts:37-51]()

---

## Custom Data Types

The application extends the standard AI SDK types with `CustomUIDataTypes` in [lib/types.ts:37-51](). This schema defines the protocol for all non-message-text updates.

| Key | Type | Purpose |
| :--- | :--- | :--- |
| `textDelta` / `codeDelta` / `sheetDelta` | `string` | Incremental content updates for specific artifact kinds [lib/types.ts:38-41](). |
| `suggestion` | `Suggestion` | Streams real-time edit suggestions for documents [lib/types.ts:42-42](). |
| `appendMessage` | `string` | Used by `useAutoResume` to inject a message into local state [hooks/use-auto-resume.ts:45-48](). |
| `chat-title` | `string` | Asynchronous update for the conversation title [lib/types.ts:49-49](). |
| `waiting-status` | `WaitingStatusData` | Model status updates (thinking, health check, etc.) [lib/types.ts:50-50](). |
| `id` / `kind` / `title` | `string` | Metadata for identifying and displaying artifacts [lib/types.ts:44-46](). |

**Sources:** [lib/types.ts:37-51](), [hooks/use-auto-resume.ts:45-48]()

---

## Resumable Streams and Auto-Resume

The `useAutoResume` hook [hooks/use-auto-resume.ts:15-50]() handles scenarios where a stream needs to be re-established or messages need to be appended from the data stream.

*   **Initial Resume**: If the last message in `initialMessages` is from the user, it calls `resumeStream()` [hooks/use-auto-resume.ts:28-32]().
*   **Message Injection**: If a `data-appendMessage` part is received, the hook parses the JSON and updates the local message state [hooks/use-auto-resume.ts:45-48](). This is critical for synchronizing state when the server generates a response that includes a new tool call or message structure.

**Sources:** [hooks/use-auto-resume.ts:15-50](), [hooks/use-active-chat.tsx:24-24]()

---

## Integration with useChat

The `useActiveChat` provider [hooks/use-active-chat.tsx:59-176]() bridges the AI SDK's `useChat` hook with the application's data stream architecture.

1.  **onData Callback**: Captures incoming `dataPart`. If it's a `data-waiting-status`, it updates the waiting state; otherwise, it appends to the `dataStream` [hooks/use-active-chat.tsx:113-119]().
2.  **Status Sync**: When the chat status moves to `submitted`, `ready`, or `error`, the `waitingStatus` is cleared [hooks/use-active-chat.tsx:178-182]().
3.  **onFinish**: Triggers a sidebar refresh to show the new chat or updated title [hooks/use-active-chat.tsx:132-134]().

**Sources:** [hooks/use-active-chat.tsx:113-134](), [hooks/use-active-chat.tsx:178-182]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.gitignore](.gitignore)
- [.husky/pre-commit](.husky/pre-commit)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)

</details>



This page provides an overview of the development environment, tooling, and workflows for the chatbot application. It covers the setup process, available development scripts, key development tools, and common development patterns.

For detailed information about specific development topics:
- Testing framework and test suite, see [Testing](#7.1)
- TypeScript compiler configuration, see [TypeScript Configuration](#7.2)
- Utility functions and helper libraries, see [Utility Functions and Helpers](#7.3)

---

## Development Environment Requirements

The chatbot application requires the following tools for local development:

| Tool | Purpose | Installation |
|------|---------|--------------|
| **Node.js** | JavaScript runtime | Version 20 recommended [.github/workflows/lint.yml:10-10]() |
| **pnpm** | Package manager | Version 10.32.1 [.github/workflows/lint.yml:16-16]() |
| **Vercel CLI** | Environment variable management | `npm install -g vercel` |
| **PostgreSQL** | Database (local or remote) | Neon Serverless Postgres recommended |
| **Git** | Version control | Required for cloning repository |

The application uses Next.js 15 with the App Router and TypeScript. Development is supported by a robust linting and formatting pipeline using Biome.

---

## Local Development Setup

### Initial Setup Process

**Setup Flow**

```mermaid
flowchart TD
    ["Clone repository"] --> ["Install pnpm:<br/>npm i -g pnpm"]
    ["Install pnpm:<br/>npm i -g pnpm"] --> ["Install Vercel CLI:<br/>npm i -g vercel"]
    ["Install Vercel CLI:<br/>npm i -g vercel"] --> ["Link project:<br/>vercel link"]
    ["Link project:<br/>vercel link"] --> ["Pull environment variables:<br/>vercel env pull"]
    ["Pull environment variables:<br/>vercel env pull"] --> ["Install dependencies:<br/>pnpm install"]
    ["Install dependencies:<br/>pnpm install"] --> ["Run database migration:<br/>pnpm db:migrate"]
    ["Run database migration:<br/>pnpm db:migrate"] --> ["Start dev server:<br/>pnpm dev"]
    ["Start dev server:<br/>pnpm dev"] --> ["Access at localhost:3000"]
```

The setup process creates a `.vercel` directory for project configuration and downloads environment variables into `.env.local`. The application ignores sensitive local configuration files via `.gitignore` [/.gitignore:14-21]().

### IDE Configuration

The project includes recommended VS Code settings to ensure consistent code style using **Biome**.

| Feature | Configuration |
|---------|---------------|
| **Formatter** | Biome (for JS, TS, JSON, CSS) [.vscode/settings.json:4-22]() |
| **On Save** | Fix all Biome issues and organize imports [.vscode/settings.json:31-34]() |
| **Extension** | `biomejs.biome` [.vscode/extensions.json:2-2]() |

---

## Development Scripts

### Available Commands

The following npm scripts are common in the development workflow:

| Command | Purpose | Usage |
|---------|---------|-------|
| `pnpm dev` | Start Next.js development server | Local development with hot reload |
| `pnpm build` | Build production bundle | Pre-deployment verification |
| `pnpm check` | Run Biome linting and formatting | CI/CD verification [.github/workflows/lint.yml:25-25]() |
| `pnpm db:migrate` | Apply database migrations | Schema updates |
| `pnpm test:e2e` | Run Playwright E2E tests | Full test suite execution |

### CI/CD Pipeline

The project uses GitHub Actions to ensure code quality. The `lint.yml` workflow runs on every push to verify dependencies and execute the `pnpm check` command using Node.js 20 and pnpm 10. Husky is also configured to run `lint-staged` via `corepack pnpm` before commits [.husky/pre-commit:1-1]().

**Sources:** [.github/workflows/lint.yml:1-26](), [.husky/pre-commit:1-1]()

---

## Development Tools and Configuration

### Biome Tooling

The project uses **Biome** for linting and formatting, replacing Prettier and ESLint for faster performance. 

- **Formatting:** Configured as the default formatter for JavaScript, TypeScript, JSON, and CSS in VS Code [.vscode/settings.json:3-23]().
- **Integration:** VS Code is configured to use Biome as the default formatter for nearly all file types, including Markdown and YAML [.vscode/settings.json:44-52]().
- **Git Hooks:** A pre-commit hook ensures that only linted code is committed [.husky/pre-commit:1-1]().

### TypeScript Integration

The project uses TypeScript to ensure type safety across the stack.
- **Path Aliasing:** Use `@/*` to refer to the root directory.
- **Strict Mode:** Enabled to prevent common runtime errors.
- **Path Resolution:** Configured to use the local `node_modules/typescript/lib` for consistency [.vscode/settings.json:27-27]().

---

## Development Workflow

### Tooling and Logic Space Mapping

This diagram bridges the gap between development tools and the code entities they manage.

```mermaid
graph TD
    subgraph "Development Space"
        VSCode[".vscode/settings.json"]
        Husky[".husky/pre-commit"]
        GH["lint.yml workflow"]
    end

    subgraph "Code Entity Space"
        Utils["lib/utils.ts"]
        Components["components/"]
        Hooks["hooks/"]
        Styles["globals.css"]
    end

    VSCode -- "Triggers Formatter" --> Biome["Biome Formatter"]
    Husky -- "Executes" --> LS["lint-staged"]
    LS -- "Validates" --> Utils
    Biome -- "Lints & Formats" --> Utils
    Biome -- "Lints & Formats" --> Components
    Biome -- "Lints & Formats" --> Hooks
    GH -- "Validates pnpm check" --> Biome
    VSCode -- "Applies Styles to" --> Styles
```

**Sources:** [.vscode/settings.json:1-53](), [.github/workflows/lint.yml:1-26](), [.husky/pre-commit:1-1]()

### Project Infrastructure Mapping

```mermaid
graph LR
    subgraph "Configuration Files"
        ENV[".env.local"]
        GIT[".gitignore"]
        TS["tsconfig.json"]
    end

    subgraph "System Targets"
        DB["PostgreSQL / Drizzle"]
        Vercel["Vercel Deployment"]
        Runtime["Next.js Node.js 20"]
    end

    ENV -- "Ignored by" --> GIT
    TS -- "Configures" --> Runtime
    ENV -- "Provides Secrets for" --> DB
    ENV -- "Pulled from" --> Vercel
```

**Sources:** [.gitignore:1-27](), [.github/workflows/lint.yml:10-10]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/playwright.yml](.github/workflows/playwright.yml)
- [lib/ai/models.test.ts](lib/ai/models.test.ts)
- [playwright.config.ts](playwright.config.ts)
- [tests/e2e/api.test.ts](tests/e2e/api.test.ts)
- [tests/e2e/auth.test.ts](tests/e2e/auth.test.ts)
- [tests/e2e/chat.test.ts](tests/e2e/chat.test.ts)
- [tests/e2e/model-selector.test.ts](tests/e2e/model-selector.test.ts)
- [tests/fixtures.ts](tests/fixtures.ts)
- [tests/helpers.ts](tests/helpers.ts)
- [tests/pages/chat.ts](tests/pages/chat.ts)
- [tests/prompts/utils.ts](tests/prompts/utils.ts)

</details>



This document describes the end-to-end (E2E) testing infrastructure for the chatbot application. The test suite uses Playwright to verify critical user flows including chat interactions, model selection, authentication, and API integration. For information about development workflows beyond testing, see [Development]().

---

## Test Framework Overview

The application uses **Playwright** for end-to-end testing with a focus on user-facing functionality. The test infrastructure validates the complete stack from UI interactions through API endpoints to AI model responses.

### Test Configuration

The Playwright configuration in [playwright.config.ts:1-100]() defines the test environment:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| **Test Directory** | `./tests` | Root directory for all test files [playwright.config.ts:78]() |
| **Parallel Execution** | `fullyParallel: true` | Run tests concurrently for speed [playwright.config.ts:32]() |
| **Workers** | `2` (both CI and local) | Limit parallelism to prevent browser crashes [playwright.config.ts:99]() |
| **Timeout** | `240 seconds` | Extended timeout for AI operations [playwright.config.ts:81]() |
| **Retry Strategy** | `0` retries | No automatic retries [playwright.config.ts:77]() |
| **Reporter** | `html` | Generate HTML test reports [playwright.config.ts:75]() |
| **Trace** | `retain-on-failure` | Capture traces only for failed tests [playwright.config.ts:88]() |

The test server configuration [playwright.config.ts:92-97]() starts a local development server before running tests:

```typescript
webServer: {
  command: "pnpm dev",
  reuseExistingServer: !process.env.CI,
  timeout: 120 * 1000,
  url: `${baseURL}/ping`,
}
```

The configuration uses the `/ping` endpoint for health checks and reuses existing servers during local development to speed up test iterations [playwright.config.ts:94-96]().

**Sources:** [playwright.config.ts:1-100]()

---

## Test Project Structure

**Code Entity Mapping: Infrastructure to E2E Suites**

```mermaid
graph TB
    subgraph TestInfrastructure["Test Infrastructure"]
        Config["playwright.config.ts<br/>defineConfig"]
        Fixtures["tests/fixtures.ts<br/>baseTest.extend"]
        Helpers["tests/helpers.ts<br/>generateRandomTestUser"]
        PromptUtils["tests/prompts/utils.ts<br/>getResponseChunksByPrompt"]
    end
    
    subgraph PageObjects["Page Object Model"]
        ChatPage["ChatPage class<br/>tests/pages/chat.ts"]
    end
    
    subgraph E2ETests["E2E Test Suites"]
        ChatTests["tests/e2e/chat.test.ts<br/>test.describe('Chat Page')"]
        ModelTests["tests/e2e/model-selector.test.ts<br/>test.describe('Model Selector')"]
        AuthTests["tests/e2e/auth.test.ts<br/>test.describe('Authentication')"]
        APITests["tests/e2e/api.test.ts<br/>test.describe('Chat API Integration')"]
    end
    
    Config --> E2ETests
    Fixtures --> E2ETests
    Helpers --> E2ETests
    ChatPage --> Fixtures
    ChatPage --> E2ETests
    
    Config -.->|"testMatch: /e2e/.*.test.ts/"| E2ETests
```

The test infrastructure follows the Page Object Model pattern to separate test logic from page interactions. The `ChatPage` class provides reusable methods for interacting with the chat interface [tests/pages/chat.ts:5]().

**Sources:** [playwright.config.ts:38](), [tests/fixtures.ts:1-16](), [tests/pages/chat.ts:1-71](), [tests/prompts/utils.ts:1-34]()

---

## Page Object Model

The `ChatPage` class [tests/pages/chat.ts:5-71]() encapsulates all interactions with the chat interface, providing a clean API for test authors.

### ChatPage Methods

| Method | Purpose | Key Selectors / Actions |
|--------|---------|-------------------------|
| `goto()` | Navigate to home page | `this.page.goto("/")` [tests/pages/chat.ts:13]() |
| `createNewChat()` | Initialize new chat session | `[data-testid='multimodal-input']` [tests/pages/chat.ts:18]() |
| `getInput()` | Get input textarea element | `getByTestId("multimodal-input")` [tests/pages/chat.ts:22]() |
| `typeMessage(message)` | Fill input with message text | `input.fill(message)` [tests/pages/chat.ts:27]() |
| `sendMessage()` | Click send button | `getByTestId("send-button")` [tests/pages/chat.ts:31]() |
| `sendUserMessage(message)` | Type and send in one action | Combined actions [tests/pages/chat.ts:34-37]() |
| `getSendButton()` | Get send button element | `getByTestId("send-button")` [tests/pages/chat.ts:40]() |
| `getStopButton()` | Get stop generation button | `getByTestId("stop-button")` [tests/pages/chat.ts:44]() |
| `clickSuggestedAction(index)` | Click suggested action button | `[data-testid='suggested-actions'] button` [tests/pages/chat.ts:49-51]() |
| `openModelSelector()` | Open model selection popover | Filter by `MODEL_BUTTON_REGEX` [tests/pages/chat.ts:55-59]() |
| `selectModel(modelName)` | Select specific model | `getByText(modelName)` [tests/pages/chat.ts:64]() |
| `searchModels(query)` | Search for models | `getByPlaceholder("Search models...")` [tests/pages/chat.ts:69]() |

The model selector uses a regex pattern [tests/pages/chat.ts:3]() to identify the model button:

```typescript
const MODEL_BUTTON_REGEX = /Kimi|Codestral|Mistral|DeepSeek|GPT|Grok/i;
```

**Sources:** [tests/pages/chat.ts:1-71]()

---

## Test Fixtures

The custom fixture system [tests/fixtures.ts:1-16]() extends Playwright's base test and expect utilities:

```mermaid
graph LR
    BaseTest["@playwright/test<br/>baseTest & baseExpect"]
    CustomFixture["tests/fixtures.ts<br/>Fixtures type"]
    ChatPageInstance["chatPage fixture<br/>new ChatPage(page)"]
    TestSuites["Test suites<br/>Import test & expect"]
    
    BaseTest --> CustomFixture
    CustomFixture --> ChatPageInstance
    ChatPageInstance --> TestSuites
    
    CustomFixture -.->|"Defines chatPage: ChatPage"| ChatPageInstance
```

The fixture automatically instantiates and provides a `ChatPage` object to each test [tests/fixtures.ts:8-13](), reducing boilerplate and ensuring consistent setup.

**Sources:** [tests/fixtures.ts:1-16]()

---

## Test Coverage

### Chat Interface Tests

The chat test suite [tests/e2e/chat.test.ts:1-61]() verifies core chat functionality:

| Test Case | Verification | Implementation |
|-----------|--------------|----------------|
| **Page Load** | Input field visible on home page | `getByTestId("multimodal-input")` [tests/e2e/chat.test.ts:6]() |
| **Input Typing** | Can type text in input field | `input.fill("Hello world")` [tests/e2e/chat.test.ts:12]() |
| **Submit Button** | Send button visible | `getByTestId("send-button")` [tests/e2e/chat.test.ts:18]() |
| **Suggested Actions** | Suggestions visible on empty chat | `locator("[data-testid='suggested-actions']")` [tests/e2e/chat.test.ts:23]() |
| **Stop Generation** | Stop button appears and functions | `getByTestId("stop-button")` [tests/e2e/chat.test.ts:35-38]() |
| **Input Clearing** | Input clears after message sent | `expect(input).toHaveValue("")` [tests/e2e/chat.test.ts:52]() |
| **Multiline Input** | Textarea supports multiple lines | `input.fill("Line 1\nLine 2\nLine 3")` [tests/e2e/chat.test.ts:58]() |

**Sources:** [tests/e2e/chat.test.ts:1-61]()

### Model Selector Tests

The model selector test suite [tests/e2e/model-selector.test.ts:1-66]() validates model selection UI:

| Test Case | Verification | Implementation |
|-----------|--------------|----------------|
| **Model Button Display** | Button with model name visible | `getByTestId("model-selector")` [tests/e2e/model-selector.test.ts:9]() |
| **Popover Opening** | Popover opens on click | `getByPlaceholder("Search models...")` [tests/e2e/model-selector.test.ts:17]() |
| **Model Search** | Can search and filter models | `searchInput.fill("DeepSeek")` [tests/e2e/model-selector.test.ts:25]() |
| **Close Popover** | Can close with Escape key | `page.keyboard.press("Escape")` [tests/e2e/model-selector.test.ts:38]() |
| **Provider Groups** | Shows available models | `getByRole("group", { name: "Available" })` [tests/e2e/model-selector.test.ts:47]() |
| **Model Selection** | Can select different model | `getByRole("option", { name: /DeepSeek/ }).click()` [tests/e2e/model-selector.test.ts:61]() |

**Sources:** [tests/e2e/model-selector.test.ts:1-66]()

### Authentication Tests

The authentication test suite [tests/e2e/auth.test.ts:1-37]() validates login and registration pages:

| Test Case | Verification | Implementation |
|-----------|--------------|----------------|
| **Login Page Render** | Form elements visible | `getByRole("heading", { name: "Welcome back" })` [tests/e2e/auth.test.ts:7]() |
| **Register Page Render** | Form elements visible | `getByRole("heading", { name: "Create account" })` [tests/e2e/auth.test.ts:18]() |
| **Navigation** | Can toggle between login/register | `getByRole("link", { name: "Sign up" }).click()` [tests/e2e/auth.test.ts:28]() |

**Sources:** [tests/e2e/auth.test.ts:1-37]()

### API Integration Tests

The API integration suite [tests/e2e/api.test.ts:1-96]() validates end-to-end API interactions:

**Data Flow: Client Submission to AI Streaming**

```mermaid
sequenceDiagram
    participant Test["Test Script"]
    participant Page["Browser Page"]
    participant ChatAPI["POST /api/chat"]
    participant AI["AI Provider Mock"]
    
    Test->>Page: "Fill input & click send"
    Page->>ChatAPI: "Submit message"
    ChatAPI->>AI: "doStream(prompt)"
    
    Note over Page: "Stop button appears"
    
    AI-->>ChatAPI: "Stream chunks (getResponseChunksByPrompt)"
    ChatAPI-->>Page: "SSE events"
    
    Note over Page: "Assistant message visible<br/>[data-role='assistant']"
    
    AI-->>ChatAPI: "Finish event"
    ChatAPI-->>Page: "Final stream state"
    
    Test->>Page: "Verify URL: /chat/:id"
    Test->>Page: "Verify response content"
```

The error handling test [tests/e2e/api.test.ts:58-76]() mocks API failures:

```typescript
await page.route("**/api/chat", async (route) => {
  await route.fulfill({
    body: JSON.stringify({ error: "Internal server error" }),
    contentType: "application/json",
    status: 500,
  });
});
```

**Sources:** [tests/e2e/api.test.ts:1-96](), [tests/prompts/utils.ts:8-34]()

---

## Test Utilities and Mocking

### Data Generation
The helpers module [tests/helpers.ts:1-17]() provides utility functions:
- `generateRandomTestUser()`: Creates unique test credentials using `getUnixTime` [tests/helpers.ts:4-12]().
- `generateTestMessage()`: Creates unique test messages using `Date.now()` [tests/helpers.ts:14-16]().

### AI Model Mocking
The application uses `MockLanguageModelV3` from the AI SDK for testing AI interactions [lib/ai/models.test.ts:27-67]().

| Mock Model | Purpose | Implementation |
|------------|---------|----------------|
| `chatModel` | Standard text generation | Uses `simulateReadableStream` [lib/ai/models.test.ts:27-36]() |
| `reasoningModel` | Reasoning/Chain-of-thought | `includeReasoning = true` in mock chunks [lib/ai/models.test.ts:38-47]() |
| `titleModel` | Chat title generation | Returns `titleGenerateResult` [lib/ai/models.test.ts:49-67]() |

The `getResponseChunksByPrompt` utility [tests/prompts/utils.ts:8-34]() constructs stream parts:
- **Reasoning**: Pushes `reasoning-start`, `reasoning-delta`, and `reasoning-end` [tests/prompts/utils.ts:14-20]().
- **Text**: Standard `text-start`, `text-delta`, and `text-end` parts [tests/prompts/utils.ts:22-31]().

**Sources:** [tests/helpers.ts:1-17](), [lib/ai/models.test.ts:1-67](), [tests/prompts/utils.ts:1-34]()

---

## Running Tests

### CI Environment
The GitHub Actions workflow [playwright.yml:1-75]() automates testing:
1. **Environment Setup**: Injects secrets for `AUTH_SECRET`, `POSTGRES_URL`, `REDIS_URL`, and `BLOB_READ_WRITE_TOKEN` [playwright.yml:12-18]().
2. **Execution**: Runs `pnpm test` [playwright.yml:67]().
3. **Artifacts**: Uploads the `playwright-report/` on completion [playwright.yml:69-74]().

### Local Development
```bash
# Run all E2E tests
pnpm test

# Run tests in UI mode
pnpm playwright test --ui
```

**Sources:** [.github/workflows/playwright.yml:1-75](), [playwright.config.ts:93]()

---

# Page: TypeScript Configuration

# TypeScript Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(chat)/layout.tsx](app/(chat)/layout.tsx)
- [proxy.ts](proxy.ts)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This document describes the TypeScript configuration for the chatbot application, including compiler options, module resolution, path aliases, and Next.js integration settings. The configuration is defined in `tsconfig.json` and establishes type safety patterns, build behavior, and development tooling for the entire codebase. It ensures that complex data flows—such as AI model streaming, tool execution, and database interactions—are strictly typed to prevent runtime regressions.

---

## Configuration Overview

The TypeScript configuration is centered around strict type checking, modern ECMAScript features, and seamless Next.js integration. The configuration supports both server-side and client-side code, enabling type safety across API routes, server actions, React components, and utility functions.

### Configuration File Structure

```mermaid
graph TB
    tsconfig["tsconfig.json"]
    compilerOptions["compilerOptions"]
    include["include patterns"]
    exclude["exclude patterns"]
    
    tsconfig --> compilerOptions
    tsconfig --> include
    tsconfig --> exclude
    
    compilerOptions --> target["target: ESNext"]
    compilerOptions --> strict["strict: true"]
    compilerOptions --> paths["paths: @/* mapping"]
    compilerOptions --> plugins["plugins: next"]
    compilerOptions --> jsx["jsx: react-jsx"]
    
    include --> nextEnv["next-env.d.ts"]
    include --> sourceFiles["**/*.ts, **/*.tsx"]
    include --> nextTypes[".next/types/**/*.ts"]
    
    exclude --> nodeModules["node_modules"]
```

**Sources:** [tsconfig.json:1-35]()

---

## Compiler Options

The `compilerOptions` section [tsconfig.json:2-25]() controls TypeScript's type checking behavior, output generation, and language features.

### Language and Library Settings

| Option | Value | Purpose |
|--------|-------|---------|
| `target` | `"ESNext"` | Compile to latest ECMAScript standard |
| `lib` | `["dom", "dom.iterable", "esnext"]` | Include DOM and ESNext type definitions |
| `module` | `"esnext"` | Use modern ES module syntax |
| `moduleResolution` | `"bundler"` | Resolve modules using modern bundler rules |
| `jsx` | `"react-jsx"` | Use React 17+ JSX transform (no need to import React) |

The `target` setting of `ESNext` [tsconfig.json:3]() enables the latest JavaScript features, with transpilation handled by the Next.js bundler. The `lib` array [tsconfig.json:4]() provides type definitions for DOM APIs (used in React components) and modern ECMAScript features required for asynchronous streaming.

### Type Checking and Strictness

| Option | Value | Purpose |
|--------|-------|---------|
| `strict` | `true` | Enable all strict type checking options |
| `strictNullChecks` | `true` | Explicit null/undefined handling |
| `allowJs` | `true` | Allow JavaScript files in the project |
| `skipLibCheck` | `true` | Skip type checking of declaration files for faster builds |

The `strict` flag [tsconfig.json:7]() enables comprehensive type safety. This is critical for functions like `proxy` [proxy.ts:5-39](), which handles sensitive authentication logic and token validation. The explicit `strictNullChecks` declaration [tsconfig.json:24]() reinforces safety when handling optional properties, such as the `token?.email` check in the middleware [proxy.ts:32]().

### Build and Output Settings

| Option | Value | Purpose |
|--------|-------|---------|
| `noEmit` | `true` | TypeScript only type-checks; Next.js handles transpilation |
| `incremental` | `true` | Enable incremental compilation for faster rebuilds |
| `isolatedModules` | `true` | Ensure each file can be transpiled independently |

The `noEmit` setting [tsconfig.json:8]() delegates code generation to Next.js's build system, while TypeScript focuses solely on type checking. The `incremental` flag [tsconfig.json:15]() creates `.tsbuildinfo` files to speed up subsequent type checks during development.

**Sources:** [tsconfig.json:2-15](), [proxy.ts:5-39]()

---

## Module Resolution and Path Aliases

### Module Resolution Strategy

```mermaid
graph LR
    import["import statement"]
    moduleResolution["moduleResolution: bundler"]
    resolution["Resolution Process"]
    
    import --> moduleResolution
    moduleResolution --> resolution
    
    resolution --> esModule["esModuleInterop"]
    resolution --> jsonModule["resolveJsonModule"]
    resolution --> pathAlias["paths mapping"]
    
    esModule --> cjsImport["Import CommonJS as ES modules"]
    jsonModule --> jsonImport["Import .json files"]
    pathAlias --> atSlash["@/* → ./*"]
```

The configuration uses `moduleResolution: "bundler"` [tsconfig.json:11](), which supports the package.json `exports` field and aligns with modern bundler behavior. The `esModuleInterop` option [tsconfig.json:9]() allows importing CommonJS modules using ES6 import syntax.

### Path Alias Configuration

The `paths` mapping [tsconfig.json:21-23]() defines a single alias:

```typescript
{
  "paths": {
    "@/*": ["./*"]
  }
}
```

This enables imports relative to the project root. For example, the `Layout` component in `app/(chat)/layout.tsx` uses this alias to import components and hooks:
- `import { AppSidebar } from "@/components/chat/app-sidebar"` [app/(chat)/layout.tsx:5]()
- `import { ActiveChatProvider } from "@/hooks/use-active-chat"` [app/(chat)/layout.tsx:9]()

**Path Alias Usage Across Codebase:**

```mermaid
graph TB
    subgraph "Import Patterns"
        components["@/components/*"]
        hooks["@/hooks/*"]
        app["@/app/*"]
        lib["@/lib/*"]
    end
    
    subgraph "Resolved Paths"
        compPath["./components/*"]
        hookPath["./hooks/*"]
        appPath["./app/*"]
        libPath["./lib/*"]
    end
    
    components --> compPath
    hooks --> hookPath
    app --> appPath
    lib --> libPath
```

**Sources:** [tsconfig.json:9-12, 21-23](), [app/(chat)/layout.tsx:5-9]()

---

## Next.js Integration

### TypeScript Plugin

The configuration includes the Next.js TypeScript plugin [tsconfig.json:16-20]():

```json
{
  "plugins": [
    {
      "name": "next"
    }
  ]
}
```

This plugin provides type definitions for Next.js-specific features like the App Router, providing typed props for layouts [app/(chat)/layout.tsx:12]() and pages.

### Next.js Type Generation Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant NextBuild as "next dev / next build"
    participant TypeGen as "Type Generator"
    participant NextTypes as ".next/types/**/*.ts"
    participant TSC as "TypeScript Compiler"
    
    Dev->>NextBuild: "Start dev server"
    NextBuild->>TypeGen: "Analyze routes and config"
    TypeGen->>NextTypes: "Generate route types"
    TypeGen->>NextTypes: "Generate metadata types"
    NextTypes->>TSC: "Include in compilation"
    TSC->>Dev: "Type checking results"
    
    Note over NextTypes: "Included via tsconfig.json"
    Note over NextTypes: "include: ['.next/types/**/*.ts']"
```

The `include` array [tsconfig.json:26-33]() references `.next/types/**/*.ts` and `.next/dev/types/**/*.ts`, which contain auto-generated type definitions for route parameters and server action signatures.

**Sources:** [tsconfig.json:16-20, 26-33]()

---

## Type Safety Patterns

### Implementation Safety

The application uses strict typing for middleware and authentication flows. In `proxy.ts`, the `NextRequest` and `NextResponse` types from `next/server` [proxy.ts:1]() ensure that URL manipulation and redirects [proxy.ts:27-29]() are handled with type-safe properties.

**Code Entity Association:**

```mermaid
graph TD
    subgraph "Natural Language Space"
        authMiddleware["Authentication Middleware"]
        chatLayout["Chat Layout Shell"]
    end

    subgraph "Code Entity Space"
        proxyFunc["function proxy()"]
        getToken["getToken() from next-auth/jwt"]
        LayoutComp["function Layout()"]
        SidebarShellComp["function SidebarShell()"]
    end

    authMiddleware --- proxyFunc
    proxyFunc --- getToken
    chatLayout --- LayoutComp
    LayoutComp --- SidebarShellComp
```

### Component Typing

React components use TypeScript to define strict prop interfaces. The `Layout` and `SidebarShell` components in `app/(chat)/layout.tsx` use the `React.ReactNode` type for their `children` prop [app/(chat)/layout.tsx:12, 28](), ensuring they can correctly wrap other UI elements like `DataStreamProvider` [app/(chat)/layout.tsx:19]() and `ActiveChatProvider` [app/(chat)/layout.tsx:45]().

**Sources:** [proxy.ts:1-39](), [app/(chat)/layout.tsx:12-53]()

---

## Include and Exclude Patterns

### Included Files

The `include` array [tsconfig.json:26-33]() specifies which files TypeScript should type-check:

| Pattern | Purpose |
|---------|---------|
| `next-env.d.ts` | Next.js ambient type declarations |
| `**/*.ts` | All TypeScript source files (e.g., `proxy.ts`) |
| `**/*.tsx` | All TypeScript React components (e.g., `app/(chat)/layout.tsx`) |
| `.next/types/**/*.ts` | Generated Next.js types (production) |
| `.next/dev/types/**/*.ts` | Generated Next.js types (development) |
| `next.config.js` | Next.js configuration (with `allowJs: true`) |

### Excluded Files

The `exclude` array [tsconfig.json:34]() prevents TypeScript from processing:
- `node_modules`: Third-party dependencies (type definitions are still accessed via `skipLibCheck` [tsconfig.json:6]()).

**Sources:** [tsconfig.json:5-6, 26-34]()

---

## Integration with Development Workflow

### Type Checking in Development

During development (`npm run dev`), TypeScript type checking occurs via:
1. **Initial Check:** Full type check when development server starts.
2. **Incremental Checks:** Fast re-checks on file changes via `incremental: true` [tsconfig.json:15]().
3. **Editor Integration:** Real-time feedback in editors using the project's `tsconfig.json`.

### Build Optimization

By setting `noEmit: true` [tsconfig.json:8](), the project separates the concerns of type verification and code bundling. This allows Next.js to use faster compilers (like SWC) for transformation while relying on the TypeScript compiler (`tsc`) for correctness.

**Sources:** [tsconfig.json:8, 15]()

---

# Page: Utility Functions and Helpers

# Utility Functions and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(chat)/api/document/route.ts](app/(chat)/api/document/route.ts)
- [app/(chat)/api/history/route.ts](app/(chat)/api/history/route.ts)
- [app/(chat)/api/suggestions/route.ts](app/(chat)/api/suggestions/route.ts)
- [app/(chat)/api/vote/route.ts](app/(chat)/api/vote/route.ts)
- [lib/constants.ts](lib/constants.ts)
- [lib/db/utils.ts](lib/db/utils.ts)
- [lib/errors.ts](lib/errors.ts)
- [lib/utils.ts](lib/utils.ts)
- [package.json](package.json)

</details>



## Purpose and Scope

This document details the utility functions and helper modules that provide cross-cutting functionality throughout the application. These utilities are primarily located in [lib/utils.ts](), [lib/errors.ts](), and [lib/constants.ts](). They include functions for class name merging, fetch operations with integrated error handling, UUID generation, message processing, and text sanitization.

---

## Overview of Utility Categories

The application's utility functions are organized into several functional categories, each serving specific needs across the codebase.

Title: Utility Architecture and Data Flow
```mermaid
graph TB
    subgraph "lib/utils.ts"
        ClassUtils["Class Utilities<br/>cn()"]
        FetchUtils["Fetch Utilities<br/>fetcher(), fetchWithErrorHandlers()"]
        UUIDGen["UUID Generation<br/>generateUUID()"]
        MessageUtils["Message Processing<br/>convertToUIMessages()<br/>getTextFromMessage()"]
        TextUtils["Text Processing<br/>sanitizeText()"]
        DocumentUtils["Document Helpers<br/>getDocumentTimestampByIndex()"]
    end
    
    subgraph "lib/errors.ts"
        ErrorClass["ChatbotError Class"]
        ErrorHelpers["Error Helpers<br/>getMessageByErrorCode()<br/>getStatusCodeByType()"]
    end

    subgraph "lib/constants.ts"
        EnvConstants["Environment Flags"]
        AuthConstants["guestRegex, DUMMY_PASSWORD"]
    end
    
    subgraph "Consumers"
        UIComponents["UI Components"]
        APIRoutes["API Routes"]
        ServerActions["Server Actions"]
        DataFetching["Data Fetching Hooks"]
    end
    
    ClassUtils --> UIComponents
    FetchUtils --> DataFetching
    UUIDGen --> APIRoutes
    MessageUtils --> UIComponents
    MessageUtils --> APIRoutes
    TextUtils --> UIComponents
    DocumentUtils --> UIComponents
    
    ErrorClass --> APIRoutes
    ErrorClass --> ServerActions
    ErrorHelpers --> ErrorClass
```

**Sources:** [lib/utils.ts:1-87](), [lib/errors.ts:1-141](), [lib/constants.ts:1-21]()

---

## Class Name Utilities

### `cn()` Function

The `cn` function merges class names using `clsx` and `tailwind-merge`, allowing conditional class application while resolving Tailwind CSS conflicts.

**Function Signature:**
```typescript
function cn(...inputs: ClassValue[]): string
```

This utility is used extensively throughout UI components to conditionally apply CSS classes while ensuring Tailwind class precedence is properly handled.

**Sources:** [lib/utils.ts:12-14]()

---

## Fetch Utilities

The application provides two wrapper functions for fetch operations that integrate with the custom error handling system.

Title: Fetch and Error Handling Flow
```mermaid
sequenceDiagram
    participant Caller
    participant fetcher
    participant fetchWithErrorHandlers
    participant fetch_API as "fetch API"
    participant ChatbotError
    
    Caller->>fetcher: fetcher(url)
    fetcher->>fetch_API: fetch(url)
    fetch_API-->>fetcher: response
    
    alt response.ok == false
        fetcher->>fetcher: Parse error JSON
        fetcher->>ChatbotError: throw new ChatbotError(code, cause)
        ChatbotError-->>Caller: Error thrown
    else response.ok == true
        fetcher->>fetcher: response.json()
        fetcher-->>Caller: Return JSON data
    end
    
    Caller->>fetchWithErrorHandlers: fetchWithErrorHandlers(input, init)
    fetchWithErrorHandlers->>fetch_API: fetch(input, init)
    
    alt Network offline
        fetchWithErrorHandlers->>ChatbotError: throw ChatbotError('offline:chat')
        ChatbotError-->>Caller: Error thrown
    else Response error
        fetchWithErrorHandlers->>ChatbotError: throw ChatbotError(code, cause)
        ChatbotError-->>Caller: Error thrown
    else Success
        fetchWithErrorHandlers-->>Caller: Return response
    end
```

### `fetcher()`

A simple fetch wrapper used with SWR for data fetching. Converts non-ok responses into `ChatbotError` instances.

| Feature | Implementation |
|---------|---------------|
| **Location** | [lib/utils.ts:16-25]() |
| **Parameters** | `url: string` |
| **Returns** | `Promise<any>` (parsed JSON) |
| **Error Handling** | Throws `ChatbotError` on non-ok responses [lib/utils.ts:19-22]() |

### `fetchWithErrorHandlers()`

An enhanced fetch wrapper that handles both server errors and network offline conditions.

| Feature | Implementation |
|---------|---------------|
| **Location** | [lib/utils.ts:27-47]() |
| **Parameters** | `input: RequestInfo | URL`, `init?: RequestInit` |
| **Returns** | `Promise<Response>` |
| **Error Handling** | Throws `ChatbotError('offline:chat')` when offline [lib/utils.ts:41-43]() |

The offline detection uses the browser's `navigator.onLine` property to provide user-friendly error messages when network connectivity is lost.

**Sources:** [lib/utils.ts:16-47]()

---

## UUID Generation

### `generateUUID()`

Generates RFC 4122 version 4 compliant UUIDs using a template-based approach.

| Aspect | Value |
|--------|-------|
| **Location** | [lib/utils.ts:49-55]() |
| **Algorithm** | Template-based replacement with `Math.random()` |
| **Format** | `xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx` |

**Sources:** [lib/utils.ts:49-55]()

---

## Message Processing Utilities

The application provides several utilities for working with message objects, converting between database and UI representations, and extracting message content.

Title: Message Type Conversion Pipeline
```mermaid
graph LR
    subgraph "Data Structures"
        DBMessage["DBMessage<br/>(schema.ts)"]
        ChatMessage["ChatMessage<br/>(types.ts)"]
        UIMessage["UIMessage<br/>(ai sdk)"]
    end
    
    subgraph "lib/utils.ts Functions"
        convertToUIMessages["convertToUIMessages()"]
        getTextFromMessage["getTextFromMessage()"]
        sanitizeText["sanitizeText()"]
    end
    
    subgraph "Outputs"
        ChatMessageList["ChatMessage[]"]
        TextContent["string"]
        CleanText["string"]
    end
    
    DBMessage --> convertToUIMessages
    convertToUIMessages --> ChatMessageList
    
    ChatMessage --> getTextFromMessage
    UIMessage --> getTextFromMessage
    getTextFromMessage --> TextContent
    
    TextContent --> sanitizeText
    sanitizeText --> CleanText
```

### `convertToUIMessages()`

Converts database message records (`DBMessage`) into the `ChatMessage` format expected by frontend components.

| Feature | Details |
|---------|---------|
| **Location** | [lib/utils.ts:71-80]() |
| **Transformation** | Maps database fields to AI SDK compatible `parts` and `role` [lib/utils.ts:72-75]() |
| **Metadata** | Adds ISO-formatted `createdAt` timestamp [lib/utils.ts:76-78]() |

### `getTextFromMessage()`

Extracts and joins all text content from a message's parts.

| Feature | Details |
|---------|---------|
| **Location** | [lib/utils.ts:82-87]() |
| **Logic** | Filters parts for `type === 'text'` and joins them [lib/utils.ts:83-86]() |

### `sanitizeText()`

Removes internal AI model markers from text content.

| Feature | Details |
|---------|---------|
| **Location** | [lib/utils.ts:67-69]() |
| **Processing** | Removes the `<has_function_call>` string used by some models [lib/utils.ts:68]() |

**Sources:** [lib/utils.ts:67-87]()

---

## Document Helpers

### `getDocumentTimestampByIndex()`

Retrieves the creation timestamp for a document at a specific index, providing safety fallbacks.

| Feature | Details |
|---------|---------|
| **Location** | [lib/utils.ts:57-65]() |
| **Logic** | Returns `new Date()` if index is invalid or documents are missing [lib/utils.ts:61-62]() |

**Sources:** [lib/utils.ts:57-65]()

---

## Error Handling System

The application uses a structured error handling system centered around the `ChatbotError` class, which provides consistent error codes, messages, and HTTP status codes.

### `ChatbotError` Class

A custom error class extending `Error` that standardizes error handling across API routes and server actions.

**Class Structure:**

| Property | Type | Description |
|----------|------|-------------|
| `type` | `ErrorType` | Category: `bad_request`, `unauthorized`, `forbidden`, `not_found`, `rate_limit`, `offline` [lib/errors.ts:1-7]() |
| `surface` | `Surface` | Functional area: `chat`, `api`, `document`, `database`, `activate_gateway`, etc. [lib/errors.ts:9-19]() |
| `statusCode` | `number` | Derived HTTP status code (e.g., 401 for `unauthorized`) [lib/errors.ts:124-141]() |
| `message` | `string` | User-friendly message derived from error code [lib/errors.ts:82-122]() |

**Key Method:** `toResponse()`
Converts the error into a Next.js `Response` object. If the `surface` visibility is set to `log` (like `database`), it logs the error and returns a generic 500 message to the client to avoid leaking internal details [lib/errors.ts:59-79]().

**Sources:** [lib/errors.ts:1-141]()

---

## Application Constants

Located in [lib/constants.ts](), these provide environment-aware flags and shared configuration.

| Constant | Description |
|----------|-------------|
| `isProductionEnvironment` | `true` if `NODE_ENV` is "production" [lib/constants.ts:3]() |
| `isTestEnvironment` | Detects Playwright or CI environments [lib/constants.ts:5-9]() |
| `guestRegex` | Validates guest user ID format (`guest-123`) [lib/constants.ts:11]() |
| `suggestions` | Default prompt suggestions for the empty state [lib/constants.ts:15-20]() |
| `DUMMY_PASSWORD` | Used for timing-safe password comparisons during auth [lib/constants.ts:13]() |

**Sources:** [lib/constants.ts:1-21]()

---

## Usage Patterns Across the Codebase

### Error Handling in API Routes

All API routes utilize `ChatbotError` for consistent responses.

| Endpoint | Error Usage Example |
|----------|---------------------|
| `/api/suggestions` | Validates `documentId` presence and ownership [app/(chat)/api/suggestions/route.ts:9-34]() |
| `/api/document` | Validates Zod schema and handles missing IDs [app/(chat)/api/document/route.ts:23-82]() |
| `/api/history` | Prevents simultaneous use of pagination cursors [app/(chat)/api/history/route.ts:16-21]() |
| `/api/vote` | Checks chat existence and ownership before patching [app/(chat)/api/vote/route.ts:16-72]() |

### Password Utilities

Located in [lib/db/utils.ts](), these handle secure credential processing.

- `generateHashedPassword`: Uses `bcrypt-ts` to salt and hash passwords [lib/db/utils.ts:4-9]().
- `generateDummyPassword`: Combines `generateId` from AI SDK and hashing to create safe placeholders [lib/db/utils.ts:11-16]().

**Sources:** [app/(chat)/api/suggestions/route.ts:1-38](), [app/(chat)/api/document/route.ts:1-158](), [app/(chat)/api/history/route.ts:1-50](), [app/(chat)/api/vote/route.ts:1-81](), [lib/db/utils.ts:1-17]()

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [app/(auth)/auth.config.ts](app/(auth)/auth.config.ts)
- [app/(chat)/opengraph-image.png](app/(chat)/opengraph-image.png)
- [artifacts/code/server.ts](artifacts/code/server.ts)
- [artifacts/sheet/server.ts](artifacts/sheet/server.ts)
- [artifacts/text/server.ts](artifacts/text/server.ts)
- [instrumentation-client.ts](instrumentation-client.ts)
- [instrumentation.ts](instrumentation.ts)
- [lib/ai/entitlements.ts](lib/ai/entitlements.ts)
- [lib/ratelimit.ts](lib/ratelimit.ts)
- [next.config.ts](next.config.ts)
- [vercel-template.json](vercel-template.json)
- [vercel.json](vercel.json)

</details>



## Purpose and Scope

This document provides guidance for deploying the chatbot application to production environments and managing operational concerns. It covers production deployment to Vercel, environment configuration via `.env.example`, observability setup using OpenTelemetry via `instrumentation.ts`, botid protection for API routes, and specialized configurations like Demo Mode.

For initial local development setup, see [Getting Started](). For authentication system details, see [Authentication and Authorization](). For database schema and queries, see [Database Layer]().

---

## Deployment Architecture

The application is optimized for the Vercel platform, leveraging Next.js App Router features and Vercel-specific infrastructure like AI Gateway and Blob storage.

### System Topology: Request Flow to AI Providers

The following diagram bridges the natural language request flow to the specific code entities handling deployment-critical paths.

```mermaid
graph TD
    subgraph "Client Space"
        User["User Browser"]
        ClientCore["botid/client/core<br/>initBotId()"]
    end

    subgraph "Vercel Edge / Serverless"
        Instrumentation["instrumentation.ts<br/>registerOTel()"]
        ChatAPI["app/(chat)/api/chat/route.ts<br/>POST Handler"]
        Config["next.config.ts<br/>withBotId()"]
    end

    subgraph "Infrastructure & Persistence"
        Redis["Redis (REDIS_URL)<br/>lib/ratelimit.ts"]
        Postgres["Postgres (POSTGRES_URL)<br/>Drizzle ORM"]
        Blob["Vercel Blob<br/>BLOB_READ_WRITE_TOKEN"]
    end

    subgraph "AI Layer"
        AIGateway["Vercel AI Gateway<br/>OIDC Auth"]
        ModelRegistry["lib/ai/providers.ts<br/>getLanguageModel()"]
    end

    User -->|Protected POST| ChatAPI
    Config -->|Wraps Config| ChatAPI
    ClientCore -->|Intercepts| ChatAPI
    ChatAPI -->|checkIpRateLimit| Redis
    ChatAPI -->|Save Chat| Postgres
    ChatAPI -->|Fetch Model| ModelRegistry
    ModelRegistry -->|Proxy| AIGateway
    Instrumentation -->|Trace| ChatAPI
```

**Sources:** [next.config.ts:1-54](), [instrumentation.ts:1-8](), [instrumentation-client.ts:1-10](), [lib/ratelimit.ts:1-48](), [vercel.json:1-3]()

---

## Environment Configuration

### Required Environment Variables

The application requires several environment variables for production. Sensitive values must be managed through Vercel's environment variable system or equivalent secret management.

| Variable | Purpose | Source | Required For |
|----------|---------|--------|--------------|
| `AUTH_SECRET` | NextAuth.js session encryption | `openssl rand -base64 32` | All deployments [app/(auth)/auth.config.ts:2]() |
| `POSTGRES_URL` | Database connection string | Neon/PostgreSQL | All deployments [.env.example:12]() |
| `BLOB_READ_WRITE_TOKEN` | File storage access | Vercel Blob | File uploads [.env.example:9]() |
| `REDIS_URL` | Rate limiting & stream cache | Upstash/Redis | Production rate limiting [lib/ratelimit.ts:12]() |
| `AI_GATEWAY_API_KEY` | AI Gateway authentication | Vercel AI Gateway | Non-Vercel deployments [.env.example:6]() |
| `NEXT_PUBLIC_BASE_PATH` | Base path for routing | Set via `IS_DEMO` | Multi-tenant/Demo pathing [next.config.ts:24]() |

**Sources:** [next.config.ts:4-25](), [app/(auth)/auth.config.ts:1-14](), [.env.example:1-16](), [lib/ratelimit.ts:12-13]()

---

## BotId Protection and Security

The application utilizes `botid` for protecting sensitive API routes from automated abuse and ensuring requests originate from valid clients.

### Server-Side Configuration
The `next.config.ts` file wraps the standard Next.js configuration with `withBotId` to inject necessary headers and security checks at the infrastructure level.

[next.config.ts:54-54]()

### Client-Side Initialization
The client-side protection is initialized in `instrumentation-client.ts`, specifically targeting the chat endpoint to prevent unauthorized automated message submissions.

[instrumentation-client.ts:1-10]()

```mermaid
sequenceDiagram
    participant Client as Client Browser
    participant BotId as botid/client/core
    participant API as /api/chat (POST)

    Note over Client: initBotId({ protect: ["/api/chat"] })
    Client->>BotId: Request security context
    Client->>API: Send Message POST
    BotId->>API: Inject Security Headers
    API->>API: Validate via withBotId (next.config.ts)
    Note over API: If invalid, return 403 Forbidden
```

**Sources:** [next.config.ts:54](), [instrumentation-client.ts:1-10]()

---

## Rate Limiting and Entitlements

Production environments enforce rate limits to prevent resource exhaustion and manage costs associated with LLM usage.

### Rate Limit Logic
The `checkIpRateLimit` function in `lib/ratelimit.ts` is only active when `isProductionEnvironment` is true. It uses a sliding window pattern implemented via Redis `multi()` commands (`incr` and `expire`).

[lib/ratelimit.ts:22-48]()

- **Max Messages:** 10 per window [lib/ratelimit.ts:6]()
- **TTL:** 1 hour (3600 seconds) [lib/ratelimit.ts:7]()
- **Error:** Throws `ChatbotError("rate_limit:chat")` when exceeded [lib/ratelimit.ts:40-42]()

### User Entitlements
Entitlements define the maximum message capacity allowed for different user tiers.

[lib/ai/entitlements.ts:7-14]()

| User Type | maxMessagesPerHour |
|-----------|--------------------|
| `guest`   | 10                 |
| `regular` | 10                 |

**Sources:** [lib/ratelimit.ts:1-48](), [lib/ai/entitlements.ts:1-14]()

---

## Observability

### OpenTelemetry (OTel)
The application uses `@vercel/otel` for distributed tracing. This is configured in the root `instrumentation.ts` file, which is the standard Next.js entry point for server-side instrumentation.

[instrumentation.ts:1-8]()

### Logging and Performance
- **Powered By Header:** Disabled (`poweredByHeader: false`) to reduce information disclosure [next.config.ts:50]().
- **Fetch Logging:** Configured to hide full URLs in logs to prevent leaking sensitive query parameters [next.config.ts:44-47]().
- **React Compiler:** Enabled (`reactCompiler: true`) for optimized component rendering [next.config.ts:51]().
- **Cache Management:** Component caching is enabled for performance [next.config.ts:21]().

**Sources:** [instrumentation.ts:1-8](), [next.config.ts:21-51]()

---

## Specialized Modes

### Demo Mode
The application supports a "Demo Mode" triggered by the `IS_DEMO` environment variable. This allows the application to be hosted on a subpath (e.g., for portfolio sites).

- **Base Path:** When `IS_DEMO=1`, the application is served under `/demo` [next.config.ts:4-5]().
- **Asset Prefix:** Assets are served from `/demo-assets` to avoid collision with other apps on the same domain [next.config.ts:9]().
- **Redirects:** A redirect is added to move users from the root `/` to the `/demo` base path [next.config.ts:11-18]().
- **Auth Compatibility:** The `authConfig` respects the `NEXT_PUBLIC_BASE_PATH` for redirects to login and new user pages [app/(auth)/auth.config.ts:3-11]().

### Document Generation Operations
The deployment handles document creation through specialized handlers that stream content back to the user via the `dataStream`.

[artifacts/text/server.ts:6-55]()
[artifacts/code/server.ts:13-59]()
[artifacts/sheet/server.ts:6-52]()

These handlers use `streamText` from the AI SDK and write transient deltas to the stream (e.g., `data-textDelta`, `data-codeDelta`) to provide a real-time preview of the document being generated [artifacts/text/server.ts:22-26]().

**Sources:** [next.config.ts:4-25](), [app/(auth)/auth.config.ts:1-14](), [artifacts/text/server.ts:1-55](), [artifacts/code/server.ts:1-59](), [artifacts/sheet/server.ts:1-52]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/(auth)/auth.config.ts](app/(auth)/auth.config.ts)
- [app/(chat)/api/chat/route.ts](app/(chat)/api/chat/route.ts)
- [components/chat/data-stream-provider.tsx](components/chat/data-stream-provider.tsx)
- [components/chat/message.tsx](components/chat/message.tsx)
- [hooks/use-active-chat.tsx](hooks/use-active-chat.tsx)
- [instrumentation-client.ts](instrumentation-client.ts)
- [lib/ai/entitlements.ts](lib/ai/entitlements.ts)
- [lib/ai/models.ts](lib/ai/models.ts)
- [lib/ai/providers.ts](lib/ai/providers.ts)
- [lib/ai/tools/edit-document.ts](lib/ai/tools/edit-document.ts)
- [lib/db/queries.ts](lib/db/queries.ts)
- [lib/ratelimit.ts](lib/ratelimit.ts)
- [lib/types.ts](lib/types.ts)
- [lib/utils.ts](lib/utils.ts)
- [next.config.ts](next.config.ts)
- [package.json](package.json)
- [vercel.json](vercel.json)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the Chatbot template. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the system.

## Core Chat Entities

### ChatMessage & UIMessage
The application distinguishes between several message formats depending on the context (UI, Database, or Model).
- **`ChatMessage`**: The primary type used in the frontend. It extends `UIMessage` with application-specific metadata and custom tool types `[lib/types.ts:53-57]()`.
- **`UIMessage`**: A type provided by the AI SDK that represents a message in the UI layer, including parts like text, tool calls, and tool results `[lib/types.ts:1-1]()`.
- **`DBMessage`**: The database representation of a message stored in the `message` table `[lib/db/schema.ts:114-123]()`. It is transformed for UI consumption using `convertToUIMessages` `[lib/utils.ts:71-80]()`.
- **`MessageParts`**: Messages are composed of multiple parts (text, reasoning, tool calls). The `getTextFromMessage` utility extracts only the text components from these parts `[lib/utils.ts:82-87]()`.

### MessageBranch
Refers to the branching conversation capability where users can edit a previous message, creating a new "branch" of the conversation history. This is managed by the `MessageBranch` component in the `ai-elements` library.

### VisibilityType
Determines who can view a chat session.
- **Types**: `private` (default) or `public`.
- **Usage**: Controls whether a chat is indexed in the user's sidebar or accessible via a shared URL `[lib/db/queries.ts:18-18]()`.

**Sources:**
- `lib/types.ts`
- `lib/utils.ts`
- `lib/db/queries.ts`
- `lib/db/schema.ts`

---

## Artifacts & Document Management

### Artifact & ArtifactKind
An "Artifact" is a specialized UI component for displaying and editing structured content generated by the AI (e.g., Code, Documents, Spreadsheets).
- **`ArtifactKind`**: A union type defining the types of artifacts: `text`, `code`, `image`, or `sheet` `[lib/types.ts:46-46]()`.
- **`UIArtifact`**: The client-side state representing an active artifact being rendered in the preview pane.

### DocumentHandler & createDocumentHandler
A factory pattern used to manage server-side operations for different artifact types.
- **Role**: Standardizes how the system handles updates, versioning, and suggestions across different `ArtifactKind` values.

### Delta (textDelta / codeDelta / sheetDelta / imageDelta)
Deltas represent incremental updates streamed from the AI to update an artifact's content without re-sending the entire document.
- **`CustomUIDataTypes`**: A type definition that includes these delta types for the data stream `[lib/types.ts:37-51]()`.
- **Flow**: Deltas are sent via the `DataStreamWriter` and processed by the client to update the UI state.

### editDocument
A specific AI tool used to modify existing documents. It supports a find-and-replace mechanism to allow the model to make targeted edits without rewriting the entire file `[lib/ai/tools/edit-document.ts:10-15]()`.

### Pyodide
A WebAssembly-based Python distribution used in the frontend to execute Python code locally within the browser for the "Code" artifact kind.

### Streamdown
A specialized markdown renderer designed for streaming content, ensuring that partially received markdown syntax is rendered gracefully. It is included as a dependency for CJK, math, code, and mermaid support `[package.json:32-35]()`.

**Sources:**
- `lib/types.ts`
- `lib/ai/tools/edit-document.ts`
- `package.json`

---

## AI Integration & Streaming

### AI Gateway
A Vercel service that provides a unified interface for multiple LLM providers. It handles authentication, routing, and provides a standardized API for model capabilities `[lib/ai/models.ts:72-74]()`.

### ModelCapabilities
A set of flags indicating what a specific model supports.
- **Properties**: `tools`, `vision`, and `reasoning` `[lib/ai/models.ts:11-15]()`.
- **Retrieval**: Fetched from the AI Gateway via `getCapabilities` `[lib/ai/models.ts:66-107]()`.

### gatewayOrder
A priority list of providers used by the AI Gateway to route requests for a specific model `[lib/ai/models.ts:5-5]()`.

### DataStreamWriter
A utility from the AI SDK used in the chat route to stream structured data (like artifact updates or tool results) alongside the text response `[app/(chat)/api/chat/route.ts:206-206]()`.

### Resumable Streams
A mechanism to handle long-running AI responses by allowing the stream to continue even if the initial request context changes.
- **`streamId`**: A unique identifier created via `createStreamId` `[app/(chat)/api/chat/route.ts:32-32]()` and used to track a specific stream instance `[lib/db/schema.ts:137-145]()`.

### Tool Approval Flow
A multi-step process where the AI requests to run a tool (like `createDocument`), and the user must explicitly approve or deny it in the UI before execution `[app/(chat)/api/chat/route.ts:137-165]()`.

### WaitingStatusData
Metadata sent during the "thinking" or "waiting" phase of a model response to provide UI feedback while the model is processing `[lib/types.ts:30-35]()`.

**Sources:**
- `lib/ai/models.ts`
- `app/(chat)/api/chat/route.ts`
- `lib/types.ts`
- `lib/db/schema.ts`

---

## System Architecture & Logic

### System Mapping: Natural Language to Code
The following diagram bridges conceptual terms to their implementation in the code.

**Entity Mapping Diagram**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User Session"]
        B["Chat Logic"]
        C["AI Model Config"]
        D["Rate Limiting"]
    end

    subgraph "CodeEntitySpace"
        A --> E["auth() in app/(auth)/auth.ts"]
        B --> F["ChatMessage in lib/types.ts"]
        C --> G["chatModels in lib/ai/models.ts"]
        D --> H["checkIpRateLimit() in lib/ratelimit.ts"]
    end
    
    subgraph "External/Infrastructure"
        G --> I["AI Gateway"]
        H --> J["Redis (via REDIS_URL)"]
    end
```
Sources: `[app/(chat)/api/chat/route.ts:86-86]()`, `[lib/types.ts:53-57]()`, `[lib/ai/models.ts:26-64]()`, `[lib/ratelimit.ts:22-22]()`.

### Entitlements & UserType
Defines what a user is allowed to do based on their account status.
- **`UserType`**: Categorized in the auth system `[app/(auth)/auth.ts:14-14]()`.
- **`maxMessagesPerHour`**: A limit enforced per user type, retrieved from `entitlementsByUserType` `[lib/ai/entitlements.ts:15-15]()` and checked in the chat route `[app/(chat)/api/chat/route.ts:110-112]()`.

### Botid
A security utility used to protect the application from automated bot traffic.
- **`initBotId`**: Initializes protection for specific routes like `/api/chat` `[instrumentation-client.ts:3-10]()`.
- **`checkBotId`**: Server-side check performed in the chat route `[app/(chat)/api/chat/route.ts:11-11]()`.

### ChatbotError
A custom error class used to standardize error handling across the application `[lib/errors.ts:10-10]()`.
- **`toResponse()`**: Converts the error into a standardized JSON response for the API `[lib/errors.ts:55-75]()`.

**Sources:**
- `app/(auth)/auth.ts`
- `lib/ai/entitlements.ts`
- `instrumentation-client.ts`
- `app/(chat)/api/chat/route.ts`
- `lib/errors.ts`

---

## Authentication & Identity

### Guest Account
Allows users to try the chatbot without a permanent registration.
- **`guestRegex`**: A regular expression used to identify guest user IDs.
- **`createGuestUser`**: A database query that initializes a temporary user record with a `guest-` prefix `[lib/db/queries.ts:59-71]()`.

### OIDC (OpenID Connect)
Used for automatic authentication between Vercel deployments and the AI Gateway, eliminating the need for manual API keys in production.

### SWR (Stale-While-Revalidate)
A data-fetching library used in the frontend for efficient state management and caching `[package.json:82-82]()`.

**Sources:**
- `lib/db/queries.ts`
- `package.json`

---

## UI & Styling

### OKLCH
The color system used for the application's theme, providing better perceptual uniformity. Defined in global CSS variables.

### Composer & PromptInput
- **Composer**: The high-level UI component for message entry, often referred to as `MultimodalInput`.
- **PromptInput**: A primitive component from the `ai-elements` library used within the composer.

### Skeleton & Shimmer
- **Skeleton**: A placeholder component used during loading states.
- **Shimmer**: An animation effect applied to skeletons to indicate active loading.

### shadcn/ui & Drizzle ORM
- **shadcn/ui**: The component library foundation, built on Radix UI and Tailwind CSS.
- **Drizzle ORM**: The TypeScript ORM used for database interactions `[package.json:51-51]()`.

### Demo Mode
A specific configuration for public-facing demonstrations.
- **`isDemo`**: A boolean flag derived from the `IS_DEMO` environment variable `[lib/ai/models.ts:109-109]()`.
- **`basePath`**: Set to `/demo` when demo mode is active `[next.config.ts:4-4]()`.

---

## Data Flow Diagram: Request to Response
This diagram traces a user message through the system's components.

**Chat Request Flow**
```mermaid
sequenceDiagram
    participant U as "User (UI)"
    participant C as "/api/chat (POST)"
    participant R as "checkIpRateLimit"
    participant A as "AI Gateway"
    participant D as "DataStreamWriter"

    U->>C: "Submit ChatMessage"
    C->>R: "Check Rate Limits (maxMessagesPerHour)"
    C->>A: "Forward to getLanguageModel(modelId)"
    A-->>C: "Stream Response"
    C-->>D: "Write CustomUIDataTypes (Deltas)"
    D-->>U: "Update UIArtifact / MessageParts"
```
Sources: `[lib/ratelimit.ts:22-22]()`, `[lib/ai/providers.ts:20-26]()`, `[lib/types.ts:37-51]()`, `[app/(chat)/api/chat/route.ts:205-234]()`.

**Sources:**
- `lib/ai/models.ts`
- `lib/ai/providers.ts`
- `lib/ratelimit.ts`
- `lib/types.ts`
- `app/(chat)/api/chat/route.ts`
- `next.config.ts`
- `package.json`
<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/chatbot · page 3 Architecture · fetched 2026-11-19 -->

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


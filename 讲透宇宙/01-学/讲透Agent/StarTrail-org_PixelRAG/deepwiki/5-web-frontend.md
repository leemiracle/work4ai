<!-- source: DeepWiki mcp.deepwiki.com · repo StarTrail-org/PixelRAG · page 5 Web Frontend · fetched 2026-11-13 -->

# Web Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/app/chat/page.tsx](web/app/chat/page.tsx)
- [web/app/docs/page.tsx](web/app/docs/page.tsx)
- [web/app/layout.tsx](web/app/layout.tsx)
- [web/app/page.tsx](web/app/page.tsx)
- [web/components/NavLinks.tsx](web/components/NavLinks.tsx)
- [web/components/SearchBar.tsx](web/components/SearchBar.tsx)
- [web/lib/history.ts](web/lib/history.ts)

</details>



The PixelRAG web frontend is a Next.js application housed in the `web/` directory [web/app/layout.tsx:1-94](). It provides the primary user interfaces for visual search [web/app/page.tsx:20-163](), multi-modal chat investigations powered by agents [web/app/chat/page.tsx:75-682](), and an interactive API documentation portal [web/app/docs/page.tsx:126-136](). This page provides a high-level overview of the application architecture, pages, components, and how the frontend connects to backend APIs.

## Architecture Overview

The application utilizes Next.js App Router conventions. The global layout [web/app/layout.tsx:26-94]() wraps all routes, providing a persistent navigation bar (`NavLinks`) [web/components/NavLinks.tsx:13-48]() and theme provider context. Client-side state and browser persistence are heavily utilized for search history [web/lib/history.ts:8-33]() and modal interactions.

### Diagram: Frontend Component Architecture

```mermaid
graph TD
    RootLayout[""RootLayout\nweb/app/layout.tsx:26-94""] --> NavLinks[""NavLinks\nweb/components/NavLinks.tsx:13-48""]
    RootLayout --> SearchPage[""SearchPageContent\nweb/app/page.tsx:20-163""]
    RootLayout --> ChatPage[""ChatPageInner\nweb/app/chat/page.tsx:75-683""]
    RootLayout --> DocsPage[""DocsPage\nweb/app/docs/page.tsx:126-136""]
    SearchPage --> SearchBar[""SearchBar\nweb/components/SearchBar.tsx:41-191""]
    SearchPage --> Lightbox[""Lightbox\nweb/components/Lightbox.tsx""]
    ChatPage --> Lightbox
```
Sources: [web/app/layout.tsx:26-94](), [web/components/NavLinks.tsx:13-48](), [web/app/page.tsx:20-163](), [web/app/chat/page.tsx:75-682](), [web/components/SearchBar.tsx:41-191]()

### Diagram: Natural Language Space to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_Search[""Visual Search Box""]
        NL_Agent[""Conversational Chat Agent""]
        NL_History[""Client Storage History""]
        NL_ApiDocs[""Interactive API Docs""]
    end

    subgraph "Code_Entity_Space"
        CE_Search[""SearchPageContent\nweb/app/page.tsx:20""]
        CE_Chat[""ChatPageInner\nweb/app/chat/page.tsx:75""]
        CE_History[""getHistory / addHistory\nweb/lib/history.ts:8-21""]
        CE_Docs[""DocsPage\nweb/app/docs/page.tsx:126""]
    end

    NL_Search --> CE_Search
    NL_Agent --> CE_Chat
    NL_History --> CE_History
    NL_ApiDocs --> CE_Docs
```
Sources: [web/app/page.tsx:20-163](), [web/app/chat/page.tsx:75-682](), [web/lib/history.ts:8-33](), [web/app/docs/page.tsx:126-136]()

Sources: [web/app/layout.tsx:26-94](), [web/components/NavLinks.tsx:13-48](), [web/lib/history.ts:8-33]()

---

## Search and Chat UI

The visual search interface (`app/page.tsx`) allows users to query millions of indexed Wikipedia screenshot tiles using text, images, or a combination of both [web/app/page.tsx:44-77](). The `SearchBar` component handles drag-and-drop image uploads, clipboard pasting, and keyboard shortcuts [web/components/SearchBar.tsx:57-117](). Query history is persisted locally using helper utilities in `lib/history.ts` [web/lib/history.ts:8-33](). 

The chat interface (`app/chat/page.tsx`) handles Server-Sent Events (SSE) streaming [web/app/chat/page.tsx:153-167](), rendering thinking traces, search hits, and tile galleries dynamically.

For details on the main search page, `SearchBar`, SSE streaming, `Lightbox`, layouts, and `localStorage` persistence, see **[Search and Chat UI](#5.1)**.

Sources: [web/app/page.tsx:44-77](), [web/components/SearchBar.tsx:57-117](), [web/lib/history.ts:8-33](), [web/app/chat/page.tsx:153-167]()

---

## Agent Backend

The conversational chat experience is backed by the Claude Agent SDK and managed via Next.js API routes (`/api/chat`) or a standalone agent server [web/app/chat/page.tsx:146-151](). The agent interacts with custom tool definitions (`pixelrag_search` and `pixelrag_tile`) to perform iterative visual retrieval and reasoning across Wikipedia pages.

For a detailed explanation of proxy vs. local SDK modes, rate limiting, budget caps, retrieval-health tracking, and tool definitions, see **[Agent Backend](#5.2)**.

Sources: [web/app/chat/page.tsx:146-151]()

---

## API Documentation Page

The `/docs` route provides an interactive, self-contained API reference for developers integrating directly with `pixelrag serve` [web/app/docs/page.tsx:126-136](). It features live endpoint definitions, an interactive `ApiPlayground` component, generated `curl` snippets, and documentation on the two-step search-then-tile retrieval flow [web/app/docs/page.tsx:30-124]().

For an in-depth look at endpoint type definitions, request/response models, and the API playground, see **[API Documentation Page](#5.3)**.

Sources: [web/app/docs/page.tsx:30-136]()

---


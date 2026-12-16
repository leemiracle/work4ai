<!-- source: DeepWiki mcp.deepwiki.com · repo AsyncFuncAI/deepwiki-open · page 4 Frontend Architecture · fetched 2026-11-19 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eslint.config.mjs](eslint.config.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [postcss.config.mjs](postcss.config.mjs)
- [public/file.svg](public/file.svg)
- [public/globe.svg](public/globe.svg)
- [public/next.svg](public/next.svg)
- [public/vercel.svg](public/vercel.svg)
- [src/app/[owner]/[repo]/page.tsx](src/app/[owner]/[repo]/page.tsx)
- [src/app/page.tsx](src/app/page.tsx)
- [src/components/Ask.tsx](src/components/Ask.tsx)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



The DeepWiki-Open frontend is a modern web application built with **Next.js 15** [package.json:13](), utilizing the **App Router** architecture for file-based routing and server-side optimization. It features a responsive design and provides a seamless interface for repository analysis, wiki browsing, and interactive research.

The frontend serves as the total orchestration layer for the user experience, managing complex state for repository configuration, concurrent wiki page generation, and real-time WebSocket communication with the backend.

### UI to Code Entity Mapping (Core Views)

The following diagram bridges high-level UI concepts for primary navigation views to their respective implementations in the codebase.

**Primary UI to Code Entity Mapping**
```mermaid
graph TD
  subgraph "Natural_Language_Space"
    Landing_Page["Landing Page"]
    Wiki_Generation_Page["Wiki Generation Page"]
    Config_Modal["Configuration Modal"]
    Model_Selector["Model Selection Modal"]
  end

  subgraph "Code_Entity_Space"
    Home["src/app/page.tsx"]
    RepoWiki["src/app/[owner]/[repo]/page.tsx"]
    ConfigComp["src/components/ConfigurationModal.tsx"]
    ModelModal["src/components/ModelSelectionModal.tsx"]
  end

  Landing_Page --- Home
  Wiki_Generation_Page --- RepoWiki
  Config_Modal --- ConfigComp
  Model_Selector --- ModelModal

  Home -->|Navigates_to| RepoWiki
  RepoWiki -->|Uses| ModelModal
  Home -->|Uses| ConfigComp
```
Sources: [src/app/page.tsx:1-13](), [src/app/[owner]/[repo]/page.tsx:4-9]()

### UI to Code Entity Mapping (Interactive & Derivative Features)

The following diagram maps interactive floating components and derivative content generation pages to their underlying React components and modules.

**Feature UI to Code Entity Mapping**
```mermaid
graph TD
  subgraph "Natural_Language_Space"
    Floating_Chat_Ask["Floating Chat Ask"]
    Theme_Toggle["Theme Toggle"]
    Root_Layout["Root Layout"]
  end

  subgraph "Code_Entity_Space"
    AskComp["src/components/Ask.tsx"]
    ThemeToggle["src/components/theme-toggle.tsx"]
    RootLayout["src/app/layout.tsx"]
  end

  Floating_Chat_Ask --- AskComp
  Theme_Toggle --- ThemeToggle
  Root_Layout --- RootLayout

  RootLayout -->|Wraps| ThemeToggle
```
Sources: [src/components/Ask.tsx:1-15](), [src/app/[owner]/[repo]/page.tsx:8-10]()

### Core Architecture Components

#### 1. Routing & Layout
The application uses the Next.js App Router for dynamic file-system routing. Key route groups include the repository landing page [src/app/page.tsx:1-5](), the dynamic wiki view [src/app/[owner]/[repo]/page.tsx:2-10](), and derivative workshop/slides views. Global layouts handle theme providers and internationalization wrapping.

For details on each view and routing logic, see [Landing Page & Repository Input](#4.1) and [Wiki Generation Page](#4.2).
Sources: [src/app/page.tsx:1-5](), [src/app/[owner]/[repo]/page.tsx:2-10]()

#### 2. Design System & Theming
A custom aesthetic is implemented globally via CSS variables and utility classes. Theme management is handled by `next-themes` [package.json:15]() wrapped inside shared components like `ThemeToggle` [src/app/[owner]/[repo]/page.tsx:8-9]().

For details, see [UI Components & Theming](#4.5).
Sources: [package.json:15](), [src/app/[owner]/[repo]/page.tsx:8-9]()

#### 3. Shared UI Components & Internationalization
The frontend relies on a robust set of modular components including configuration modals and language providers [src/app/page.tsx:14-15](). Internationalization is powered by custom providers supporting multi-locale translations [package.json:14]().

For details, see [Ask, Deep Research & Codemap Feature](#4.3), [Workshop & Slides Generation](#4.4), and [Internationalization (i18n)](#4.6).
Sources: [src/app/page.tsx:14-15](), [package.json:14]()

### Frontend Feature Modules

The frontend architecture is divided into the following major areas covered by child pages:

| Section | Topic | Key Files & Modules |
| :--- | :--- | :--- |
| **4.1** | [Landing Page & Repository Input](#4.1) | `src/app/page.tsx`, `useProcessedProjects`, `ProcessedProjects` |
| **4.2** | [Wiki Generation Page](#4.2) | `src/app/[owner]/[repo]/page.tsx`, `WikiTreeView`, SSE subscription |
| **4.3** | [Ask, Deep Research & Codemap Feature](#4.3) | `src/components/Ask.tsx`, WebSocket chat, research agentic loop |
| **4.4** | [Workshop & Slides Generation](#4.4) | Workshop/Slides views, `createChatWebSocket` |
| **4.5** | [UI Components & Theming](#4.5) | `Mermaid`, `Markdown`, `ConfigurationModal`, `theme-toggle.tsx` |
| **4.6** | [Internationalization (i18n)](#4.6) | `LanguageContext`, `src/messages/`, `src/i18n.ts` |

Sources: [src/app/page.tsx:1-15](), [src/app/[owner]/[repo]/page.tsx:1-22](), [src/components/Ask.tsx:1-25]()

### Technical Stack Summary

| Category | Technology | Version / Details |
| :--- | :--- | :--- |
| **Framework** | Next.js App Router | Next.js 15.5.28, React 19 [package.json:13, 16]() |
| **Styling** | Tailwind CSS 4 | Custom CSS variables & design system [package.json:29]() |
| **Visualization** | Mermaid.js & svg-pan-zoom | Client-side diagram rendering [package.json:12, 25]() |
| **Markdown** | react-markdown, remark-gfm, rehype-raw | GFM, Math, and raw HTML parsing [package.json:18, 22, 23]() |
| **Theme Management** | next-themes | System/dark/light theme support [package.json:15]() |

Sources: [package.json:11-25]()

---


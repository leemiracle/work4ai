<!-- source: DeepWiki mcp.deepwiki.com · repo ahmedkhaleel2004/gitdiagram · page 3 Frontend System · fetched 2026-11-19 -->

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [next.config.js](next.config.js)
- [public/og-image.png](public/og-image.png)
- [src/app/layout.tsx](src/app/layout.tsx)
- [src/app/providers.tsx](src/app/providers.tsx)

</details>



## Purpose and Overview

The Frontend System of GitDiagram is a Next.js application responsible for providing the user interface that allows users to transform GitHub repositories into interactive diagrams. This document explains the architecture, components, and functionality of the frontend system that enables users to input repository URLs, view and interact with generated diagrams, and customize their experience.

For information about how the backend generates these diagrams, see [Backend System](#2).

## Architecture Overview

The GitDiagram frontend is built using Next.js 14 with the App Router, featuring React Server Components, client-side hooks for state management, and PostHog analytics integration. The architecture employs a component-based design that separates UI presentation, data handling, and analytics tracking.

**Frontend Architecture Diagram**
```mermaid
graph TD
    subgraph "Next.js App Router Structure"
        RootLayout["RootLayout"]
        CSPostHogProvider["CSPostHogProvider"]
        HomePage["HomePage (/)"]
        RepoPage["RepoPage (/[username]/[repo])"]
    end
    
    subgraph "Core UI Components"
        Header["Header"]
        Footer["Footer"]
        MainCard["MainCard"]
        MermaidChart["MermaidChart"]
        Loading["Loading"]
        Toaster["Toaster"]
    end
    
    subgraph "State Management Hooks"
        useDiagram["useDiagram"]
        useStarReminder["useStarReminder"]
    end
    
    subgraph "External Services"
        PostHogAnalytics["PostHog Analytics"]
        BackendAPI["FastAPI Backend"]
        GitHubAPI["GitHub API"]
    end
    
    RootLayout --> CSPostHogProvider
    RootLayout --> Header
    RootLayout --> Footer
    RootLayout --> Toaster
    CSPostHogProvider --> PostHogAnalytics
    
    HomePage --> MainCard
    RepoPage --> MainCard
    RepoPage --> MermaidChart
    RepoPage --> Loading
    RepoPage --> useDiagram
    RepoPage --> useStarReminder
    
    useDiagram --> BackendAPI
    useStarReminder --> GitHubAPI
```

Sources: [src/app/layout.tsx:1-90](), [src/app/providers.tsx:1-26](), [next.config.js:1-30]()

## Page Structure

The frontend consists of two main pages:

### 1. Home Page

Serves as the entry point for users, featuring:
- A hero section with the application name and description
- A main card component for entering repository details
- Brief explanation of the application's functionality

```mermaid
graph TD
    HomePage["HomePage (/)"]
    Hero["Hero Component"]
    MainCard["MainCard Component"]
    
    HomePage --> Hero
    HomePage --> MainCard
```

Sources: [src/app/page.tsx:1-27](), [src/components/hero.tsx:1-54]()

### 2. Repository Page

Displays the generated diagram for a specific repository, including:
- Repository information and customization options
- Loading state with progress indicators
- Interactive diagram visualization
- Error handling for various scenarios

```mermaid
graph TD
    RepoPage["RepoPage (/[username]/[repo])"]
    MainCard["MainCard (customization)"]
    Loading["Loading (progress indicators)"]
    MermaidChart["MermaidChart (diagram display)"]
    ApiKeyDialog["ApiKeyDialog (API key management)"]
    UseDiagram["useDiagram (state & API)"]
    
    RepoPage --> UseDiagram
    RepoPage --> MainCard
    RepoPage --> |"if loading"| Loading
    RepoPage --> |"if diagram available"| MermaidChart
    RepoPage --> |"if API key needed"| ApiKeyDialog
```

Sources: [src/app/[username]/[repo]/page.tsx:1-90]()

## Component Architecture

The frontend is composed of several key components that handle different aspects of the user interface:

### 1. Main Card Component

The `MainCard` component serves as the central input interface for repository information:

- On the home page: Acts as a search form for entering repository details
- On the repository page: Shows current repository and provides customization options
- Handles repository submission, regeneration requests, and diagram customization

```mermaid
sequenceDiagram
    participant User
    participant MainCard as "MainCard Component"
    participant RepoPage as "Repository Page"
    participant UseDiagram as "useDiagram Hook"
    participant Backend as "Backend API"
    
    User->>MainCard: Enter repository URL
    MainCard->>RepoPage: Navigate to repo page
    RepoPage->>UseDiagram: Initialize with repo details
    UseDiagram->>Backend: Request diagram generation
    Backend-->>UseDiagram: Stream diagram data
    UseDiagram-->>RepoPage: Update state with diagram
    RepoPage-->>User: Display diagram
    
    User->>MainCard: Request modification
    MainCard->>UseDiagram: Call handleModify()
    UseDiagram->>Backend: Request diagram modification
    Backend-->>UseDiagram: Return updated diagram
    UseDiagram-->>RepoPage: Update state
    RepoPage-->>User: Display updated diagram
```

Sources: [src/app/[username]/[repo]/page.tsx:37-54]()

### 2. MermaidChart Component

The `MermaidChart` component is responsible for rendering the interactive diagrams:

- Renders Mermaid.js diagrams from the generated code
- Provides zooming functionality when enabled
- Enables interactive elements in the diagram for navigation

Sources: [src/app/[username]/[repo]/page.tsx:77-79]()

### 3. Loading Component

The `Loading` component displays the progress of diagram generation:

- Shows cost estimation information
- Provides real-time progress updates for each phase:
  - Explanation generation
  - Component mapping
  - Diagram generation
- Visual indicators for current generation phase

Sources: [src/app/[username]/[repo]/page.tsx:56-63]()

### 4. Application Structure and Layout

The application structure is built around Next.js App Router with integrated analytics and global state management.

**Root Layout Structure**
```mermaid
graph TD
    RootLayout["RootLayout<br/>Metadata & Font Config"]
    CSPostHogProvider["CSPostHogProvider<br/>Analytics Wrapper"]
    HTMLDocument["HTML Document<br/>GeistSans Font"]
    Body["Body<br/>Flex Layout"]
    Header["Header Component<br/>Navigation"]
    Main["Main Content<br/>Dynamic Pages"]
    Footer["Footer Component<br/>Links & Credits"]
    Toaster["Toaster<br/>sonner Notifications"]
    
    HTMLDocument --> CSPostHogProvider
    CSPostHogProvider --> Body
    Body --> Header
    Body --> Main
    Body --> Footer
    Body --> Toaster
    
    Main --> HomePage["HomePage (/)"]
    Main --> RepoPage["RepoPage (/[username]/[repo])"]
```

The `RootLayout` component configures:
- SEO metadata with comprehensive keywords and OpenGraph tags
- GeistSans font loading via `geist/font/sans`
- PostHog analytics provider wrapping all components
- Global toast notifications using `sonner`
- Responsive flex layout structure

**Analytics Integration**
The `CSPostHogProvider` component initializes PostHog analytics:
- Client-side initialization with `NEXT_PUBLIC_POSTHOG_KEY`
- Custom API host routing through `/ingest` endpoint
- Person profiles tracking enabled
- Graceful fallback when environment variables are missing

Sources: [src/app/layout.tsx:75-90](), [src/app/providers.tsx:24-26](), [next.config.js:10-24]()

## State Management and Hooks

### 1. useDiagram Hook

The `useDiagram` hook is the core state management mechanism for diagram generation:

- Manages the diagram generation state lifecycle
- Handles API communication with the backend
- Provides functions for diagram modifications and regeneration
- Manages error states and loading indicators
- Handles API key management

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Loading: Generate Diagram
    Loading --> Error: Error Occurs
    Loading --> Success: Diagram Generated
    Error --> Loading: Retry/Regenerate
    Success --> Loading: Modify/Regenerate
    Success --> [*]
    Error --> [*]
```

Sources: [src/app/[username]/[repo]/page.tsx:20-35]()

### 2. useStarReminder Hook

The `useStarReminder` hook encourages users to star the GitDiagram repository:

- Fetches the current star count from GitHub API
- Provides reminder notifications to star the project
- Manages reminder state to avoid excessive prompts

Sources: [src/app/[username]/[repo]/page.tsx:18](), [src/app/_actions/github.ts:1-31]()

## User Flow and Interaction

The frontend system supports several key user flows:

### 1. Diagram Generation Flow

```mermaid
graph TD
    A["User Enters GitHub Repository URL"] --> B["Navigate to Repository Page"]
    B --> C["useDiagram Hook Initiates API Call"]
    C --> D["Loading Component Shows Progress"]
    D --> E["Diagram Rendered by MermaidChart"]
    
    E --> F["User Interacts with Diagram"]
    F --> G["User Modifies Diagram"]
    G --> H["Loading Shows Modification Progress"]
    H --> I["Updated Diagram Displayed"]
    
    E --> J["User Exports/Copies Diagram"]
```

Sources: [src/app/[username]/[repo]/page.tsx:13-90]()

### 2. Error Handling Flow

The frontend gracefully handles various error scenarios:

- API key errors: Prompts user to enter a valid key
- Repository not found: Displays appropriate error message
- Token limit exceeded: Explains the issue and suggests solutions
- Network errors: Provides retry options

```mermaid
graph TD
    A["API Request Error"] --> B{"Error Type?"}
    
    B -->|"API Key Error"| C["Show API Key Dialog"]
    C --> D["User Enters API Key"]
    D --> E["Retry Generation"]
    
    B -->|"Repository Error"| F["Display Repository Error"]
    
    B -->|"Token Limit Error"| G["Display Token Limit Error"]
    
    B -->|"Network Error"| H["Display Network Error"]
    H --> I["Provide Retry Option"]
```

Sources: [src/app/[username]/[repo]/page.tsx:64-76]()

## Backend API Integration

The frontend communicates with the backend API to generate and modify diagrams:

### 1. Diagram Generation

- Sends repository details to the `/generate/stream` endpoint
- Uses streaming responses to show real-time progress
- Handles the three-phase diagram generation process:
  1. Generate explanation
  2. Map components to files
  3. Generate Mermaid diagram

### 2. Diagram Modification

- Sends modification instructions to the `/modify` endpoint
- Processes the modified diagram and updates the display

### 3. API Key Management

- Stores and manages user-provided API keys
- Forwards API keys to the backend for authentication

Sources: [src/app/[username]/[repo]/page.tsx:20-35]()

## Analytics and Configuration

### PostHog Analytics Integration

The frontend implements comprehensive analytics tracking through PostHog:

**PostHog Configuration Flow**
```mermaid
graph TD
    NextConfig["next.config.js<br/>Proxy Rewrites"]
    CSPostHogProvider["CSPostHogProvider<br/>Client Initialization"]
    PostHogInit["posthog.init()<br/>Browser Setup"]
    AnalyticsEndpoints["Analytics Endpoints<br/>/ingest/*"]
    
    NextConfig --> AnalyticsEndpoints
    CSPostHogProvider --> PostHogInit
    PostHogInit --> AnalyticsEndpoints
    
    AnalyticsEndpoints --> PostHogStatic["/ingest/static/*<br/>→ us-assets.i.posthog.com"]
    AnalyticsEndpoints --> PostHogAPI["/ingest/*<br/>→ us.i.posthog.com"]
    AnalyticsEndpoints --> PostHogDecide["/ingest/decide<br/>→ us.i.posthog.com/decide"]
```

**Analytics Features:**
- Client-side event tracking with `posthog-js/react`
- Person profiles tracking set to "always"
- Proxy routing to avoid CORS issues
- Environment-based initialization with fallback logging

### Next.js Configuration

The `next.config.js` implements several key features:
- React Strict Mode disabled (`reactStrictMode: false`)
- PostHog API proxy rewrites for seamless analytics
- Trailing slash redirect disabled for PostHog compatibility
- Environment validation integration

Sources: [src/app/providers.tsx:6-22](), [next.config.js:8-28](), [src/app/layout.tsx:80-86]()

## Summary

The GitDiagram Frontend System provides an intuitive, responsive interface for transforming GitHub repositories into interactive diagrams. It leverages Next.js, React hooks for state management, and seamless backend API integration to deliver a smooth user experience. The component-based architecture ensures clean separation of concerns, while the responsive design guarantees usability across various devices.

The system successfully bridges the gap between raw repository code and visual understanding, making it easier for users to comprehend complex codebases at a glance.

---


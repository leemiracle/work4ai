<!-- source: DeepWiki mcp.deepwiki.com · repo ashishpatel26/500-AI-Agents-Projects · page 5 React Atlas Web Application · fetched 2026-11-19 -->

# React Atlas Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/index.html](web/index.html)
- [web/package.json](web/package.json)
- [web/src/App.jsx](web/src/App.jsx)
- [web/src/content.js](web/src/content.js)
- [web/src/main.jsx](web/src/main.jsx)
- [web/src/styles.css](web/src/styles.css)
- [web/vite.config.js](web/vite.config.js)

</details>



The **React Atlas** is a premium Single Page Application (SPA) located in the `web/` directory that provides an interactive frontend for the 500+ AI agent projects. Built with **Vite** and **React**, it serves as a visual discovery layer for the repository's agents, use cases, frameworks, and the CrewAI MCP course.

The application functions as a data-driven "atlas," dynamically parsing the repository's markdown files and local agent directories to present a searchable, categorized interface for technical users.

### System Mapping: User Interface to Code Entities

The following diagram maps the conceptual "Natural Language" features of the Atlas to the specific React components and data structures that implement them.

**Atlas Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Browse Agents'"]
        B["'Search Use Cases'"]
        C["'Start Course'"]
        D["'Framework Map'"]
    end

    subgraph "Code Entity Space"
        A --> E["AgentCard Component"]
        B --> F["SearchPanel / matchesQuery"]
        C --> G["CoursePage / catalog.courseLessons"]
        D --> H["FrameworksPage / catalog.frameworks"]
        
        E -.-> I["import.meta.glob('../../agents/*')"]
        F -.-> J["parseReadmeUseCases()"]
        G -.-> K["courseFiles glob"]
    end

    [web/src/App.jsx:204-219] --> F
    [web/src/content.js:7-14] --> I
    [web/src/content.js:131-234] --> J
```
**Sources:** [web/src/App.jsx:204-219](), [web/src/content.js:7-20](), [web/src/content.js:131-234]()

---

## Application Architecture and Routing

The Atlas utilizes a lightweight, hash-based routing system to maintain compatibility with GitHub Pages deployment without requiring complex server-side redirects. The core navigation is managed by the `useHashRoute` hook [web/src/App.jsx:33-43]().

### Core Components
- **Shell**: The primary layout wrapper providing the `topbar` navigation and `brand` identity [web/src/App.jsx:81-119]().
- **GraphHero**: An interactive SVG-based visualization on the home page that connects different sections of the repository [web/src/App.jsx:145-202]().
- **StatStrip**: A dynamic display showing real-time counts of runnable agents, use cases, and lessons [web/src/App.jsx:121-143]().
- **Catalog Data Layer**: The `content.js` file acts as the application's "database," using Vite's `import.meta.glob` to ingest raw markdown and YAML data directly from the repository root [web/src/content.js:7-20]().

For a deep dive into the component tree and data parsing logic, see [Application Architecture and Routing](#5.1).

**Sources:** [web/src/App.jsx:33-43](), [web/src/App.jsx:81-202](), [web/src/content.js:7-20]()

---

## Build and Deployment

The web application is built using the **Vite** build tool, which compiles the React source into a static distribution. The deployment is fully automated via GitHub Actions, targeting the `gh-pages` branch.

### Deployment Pipeline
The project uses a standard Vite pipeline where `npm run build` generates the `web/dist` folder [web/package.json:6-9](). The `vite.config.js` is configured with a specific `base` path to support repository-level hosting on GitHub Pages [web/vite.config.js:4-6]().

**CI/CD Flow**
```mermaid
graph LR
    subgraph "Local Development"
        DEV["'npm run dev'"]
    end

    subgraph "GitHub Actions (CI/CD)"
        PR["PR Build Check"]
        MAIN["Main Branch Deploy"]
    end

    subgraph "Hosting"
        GHP["GitHub Pages"]
    end

    DEV --> PR
    PR --> MAIN
    MAIN -->|"vite build"| GHP
    
    style GHP stroke-dasharray: 5 5
```

For details on the environment requirements (Node.js 22+) and the GitHub Actions workflow configuration, see [Build and Deployment](#5.2).

**Sources:** [web/package.json:6-9](), [web/vite.config.js:1-12]()

---

## Technical Stack Summary

| Category | Technology | Usage |
| :--- | :--- | :--- |
| **Framework** | React 18 | UI Component architecture [web/package.json:13]() |
| **Build Tool** | Vite 6 | Bundling and HMR [web/package.json:18]() |
| **Icons** | Lucide React | Visual language and UI indicators [web/package.json:12]() |
| **Styling** | CSS Variables | Dark-themed, grid-based layout [web/src/styles.css:1-19]() |
| **Data Ingestion** | Vite Glob Imports | Parsing local `.md` and `.yaml` files [web/src/content.js:7-20]() |

**Sources:** [web/package.json:1-20](), [web/src/styles.css:1-19](), [web/src/content.js:7-20]()

---


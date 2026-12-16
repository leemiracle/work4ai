<!-- source: DeepWiki mcp.deepwiki.com · repo walkinglabs/learn-harness-engineering · page 6 Documentation Site Infrastructure · fetched 2026-11-13 -->

# Documentation Site Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/.vitepress/theme/index.js](docs/.vitepress/theme/index.js)
- [docs/.vitepress/theme/style.css](docs/.vitepress/theme/style.css)
- [docs/en/index.md](docs/en/index.md)
- [docs/index.md](docs/index.md)
- [docs/zh/index.md](docs/zh/index.md)

</details>



This section provides a high-level overview of the technical infrastructure powering the **Learn Harness Engineering** documentation site. The site is built using **VitePress**, a Vue-powered static site generator, and is heavily customized to support multi-language content (i18n), complex architectural diagrams via Mermaid, and automated PDF generation for course materials.

The infrastructure is designed to provide a seamless reading experience across English and Chinese locales while maintaining a consistent "Anthropic-style" aesthetic that reflects the engineering-heavy nature of the curriculum.

## System Architecture Overview

The documentation site operates as a static web application deployed to GitHub Pages. The following diagram illustrates how the core configuration, custom theme, and content layers interact within the VitePress framework.

### Site Structure and Entity Mapping

```mermaid
graph TD
    subgraph "Configuration Space"
        CONFIG["config.mts"]
        NAV_EN["enLectureItems / enProjectItems"]
        NAV_ZH["zhLectureItems / zhProjectItems"]
    end

    subgraph "Theme & Presentation Space"
        THEME_INDEX["theme/index.js"]
        THEME_CSS["theme/style.css"]
        MERMAID_VIEWER["Mermaid Viewer Logic"]
    end

    subgraph "Content Space (docs/)"
        ROOT_INDEX["docs/index.md (Redirector)"]
        EN_DIR["docs/en/ (English Content)"]
        ZH_DIR["docs/zh/ (Chinese Content)"]
    end

    CONFIG --> NAV_EN
    CONFIG --> NAV_ZH
    CONFIG --> THEME_INDEX
    THEME_INDEX --> THEME_CSS
    THEME_INDEX --> MERMAID_VIEWER
    
    ROOT_INDEX -->|Navigator Language| EN_DIR
    ROOT_INDEX -->|Navigator Language| ZH_DIR
    
    EN_DIR -.->|Sidebar Mapping| NAV_EN
    ZH_DIR -.->|Sidebar Mapping| NAV_ZH
```

**Sources:**
- `docs/.vitepress/config.mts` [5-81]() (Navigation and Config)
- `docs/.vitepress/theme/index.js` [1-22]() (Theme Entry)
- `docs/index.md` [5-14]() (Locale Redirector)

---

## Core Components

### VitePress Configuration and i18n
The site uses a centralized configuration file to manage dual-language support. It defines distinct sidebars and navigation bars for English (`en`) and Chinese (`zh`) locales. A specialized script in the root `index.md` detects the user's browser language and redirects them to the appropriate sub-directory.

For details on navigation structures and locale settings, see **[VitePress Configuration and Navigation](#6.1)**.

### Custom Theme and Mermaid Viewer
The visual identity is defined by a custom theme that utilizes specific typography (Inter, JetBrains Mono, and Newsreader) and a brand palette centered around a signature orange (`#D95C41`). A significant feature of the theme is the **Mermaid Diagram Viewer**, which allows users to click on any architectural diagram to open it in a high-resolution, interactive modal with zoom and pan capabilities.

For details on CSS variables and the diagram serialization pipeline, see **[Custom Theme and Mermaid Viewer](#6.2)**.

### Build Scripts and Automation
The repository includes a suite of TypeScript-based automation scripts located in the `scripts/` directory. These tools handle complex tasks such as:
*   **PDF Generation:** Using Playwright to render documentation pages into high-quality PDFs for offline reading.
*   **Screenshot Capture:** Automatically generating visual assets for the project READMEs.
*   **Deployment:** GitHub Actions workflows that trigger site builds and asset releases.

For details on the automation pipeline, see **[Build Scripts and Automation](#6.3)**.

---

## Technical Specifications

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Framework** | VitePress | Static site generation and Markdown rendering |
| **Diagrams** | Mermaid.js | Architectural and flow diagrams |
| **Styling** | CSS Variables | Anthropic-inspired "Claude Docs" aesthetic |
| **i18n** | VitePress Locales | Root-level redirection and language-specific sidebars |
| **Automation** | Playwright / Node.js | PDF export and screenshot capturing |

### Data Flow: Locale Redirection

The following diagram shows the logic within `docs/index.md` that handles the initial entry point for users.

```mermaid
sequenceDiagram
    participant U as User Browser
    participant R as docs/index.md
    participant C as config.mts

    U->>R: Request /
    Note over R: Check navigator.language
    alt language starts with "zh"
        R->>U: Redirect to /zh/
    else default
        R->>U: Redirect to /en/
    end
    U->>C: Load Locale Config
    C->>U: Render Sidebar & Nav
```

**Sources:**
- `docs/index.md` [5-13]() (Redirection Logic)
- `docs/.vitepress/config.mts` [124-141]() (Locale Definitions)

---

## Child Pages

*   **[VitePress Configuration and Navigation](#6.1)**: Deep dive into `config.mts`, sidebar arrays, and the locale mapping system.
*   **[Custom Theme and Mermaid Viewer](#6.2)**: Technical details of the `theme/` directory, including the `serializeMermaidSvg` function and zoom/pan modal logic.
*   **[Build Scripts and Automation](#6.3)**: Documentation for the Playwright-based PDF exporter and GitHub Actions deployment workflows.

---


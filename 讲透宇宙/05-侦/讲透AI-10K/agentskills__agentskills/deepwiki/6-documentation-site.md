<!-- source: DeepWiki mcp.deepwiki.com · repo agentskills/agentskills · page 6 Documentation Site · fetched 2026-11-19 -->

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/clients.mdx](docs/clients.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/home.mdx](docs/home.mdx)
- [docs/skill-creation/evaluating-skills.mdx](docs/skill-creation/evaluating-skills.mdx)
- [docs/skill-creation/quickstart.mdx](docs/skill-creation/quickstart.mdx)
- [docs/skill-creation/using-scripts.mdx](docs/skill-creation/using-scripts.mdx)
- [docs/snippets/ClientShowcase.jsx](docs/snippets/ClientShowcase.jsx)
- [docs/snippets/LogoCarousel.jsx](docs/snippets/LogoCarousel.jsx)
- [docs/style.css](docs/style.css)

</details>



## Purpose and Scope

This page provides an overview of the Agent Skills documentation site architecture, built on the [Mintlify](https://mintlify.com) platform. The site serves as the primary technical interface for the Agent Skills specification, offering guides for skill authors, integration instructions for agent developers, and an ecosystem showcase.

For detailed technical documentation of specific site components and styling, see the following child pages:
- [Site Configuration](#6.1) — Overview of `docs.json` settings, navigation, and theme.
- [LogoCarousel Component](#6.2) — Architecture of the animated logo slider on the homepage.
- [ClientShowcase Component](#6.3) — Logic for the searchable client directory.
- [Partner Logo Assets](#6.4) — Organization and naming of the 27+ partner brand assets.
- [Documentation Styling](#6.5) — Custom CSS for section numbering and animations.

## System Architecture

The documentation site is organized into a `docs/` directory containing MDX content, React snippets, and configuration files. It bridges the "Natural Language Space" of user guides with the "Code Entity Space" of the specification and reference implementation.

```mermaid
graph TD
    subgraph "Platform Layer (Mintlify)"
        MINT["mint dev/build"]
        CONFIG["docs.json"]
    end
    
    subgraph "Content Layer (MDX)"
        HOME["home.mdx"]
        SPEC["specification.mdx"]
        CLIENTS["clients.mdx"]
        QUICK["quickstart.mdx"]
    end
    
    subgraph "Component Layer (React Snippets)"
        CAROUSEL["LogoCarousel.jsx"]
        SHOWCASE["ClientShowcase.jsx"]
    end
    
    subgraph "Asset Layer"
        SNIPPETS["/snippets/clients.jsx"]
    end

    CONFIG --> MINT
    HOME --> CAROUSEL
    CLIENTS --> SHOWCASE
    SHOWCASE --> SNIPPETS
    MINT --> HOME
    MINT --> SPEC
    MINT --> CLIENTS
    MINT --> QUICK
```
**Documentation Site Component Hierarchy**

Sources: [docs/docs.json:1-66](), [docs/home.mdx:7-8](), [docs/clients.mdx:6-9](), [CONTRIBUTING.md:57-63]()

## Core Components and Content

The site is defined by its navigation structure and custom interactive elements that demonstrate ecosystem adoption.

### Navigation and Routing
The site structure is defined in `docs.json` under the `navigation` key [docs/docs.json:21-43](). It organizes content into groups for "For skill creators" (Quickstart, Best Practices, etc.) and "For client implementors" [docs/docs.json:26-41](). The configuration also includes a `banner` for Discord announcements [docs/docs.json:11-14]() and `redirects` for legacy paths like `/what-are-skills` [docs/docs.json:56-65]().

### Interactive Snippets
The documentation utilizes React components (stored as `.jsx` snippets) to provide a dynamic experience:
*   **`LogoCarousel`**: An infinitely scrolling horizontal track of partner logos used on the homepage [docs/home.mdx:49](). It uses a Fisher-Yates shuffle to ensure fair exposure [docs/snippets/LogoCarousel.jsx:10-17]().
*   **`ClientShowcase`**: A filterable grid of compatible platforms and tools defined in `ClientShowcase.jsx` [docs/snippets/ClientShowcase.jsx:6-82](). It uses `React.useReducer` to manage "shuffle" and "alpha" sorting modes [docs/snippets/ClientShowcase.jsx:18-24]().
*   **`clients` data**: A centralized registry of ecosystem partners imported by both the showcase and carousel components [docs/home.mdx:7](), [docs/clients.mdx:6]().

Sources: [docs/snippets/LogoCarousel.jsx:5-49](), [docs/snippets/ClientShowcase.jsx:6-24](), [docs/clients.mdx:6-9](), [docs/docs.json:21-65]()

## Information Architecture

The site maps conceptual documentation to specific MDX files and navigation structures.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TUTORIAL["Step-by-step Tutorial"]
        EVALS["Evaluation Framework"]
        ECOSYSTEM["Compatible Platforms"]
        SCRIPTS["Executable Logic"]
    end

    subgraph "Code Entity Space"
        QUICK_MDX["docs/skill-creation/quickstart.mdx"]
        EVAL_MDX["docs/skill-creation/evaluating-skills.mdx"]
        CLIENTS_MDX["docs/clients.mdx"]
        SHOWCASE_JS["docs/snippets/ClientShowcase.jsx"]
        SCRIPT_MDX["docs/skill-creation/using-scripts.mdx"]
    end

    QUICK_MDX -- "implements" --> TUTORIAL
    EVAL_MDX -- "implements" --> EVALS
    CLIENTS_MDX -- "renders" --> SHOWCASE_JS
    SHOWCASE_JS -- "displays" --> ECOSYSTEM
    SCRIPT_MDX -- "implements" --> SCRIPTS
```
**Mapping Conceptual Guides to Code Entities**

Sources: [docs/skill-creation/quickstart.mdx:1-6](), [docs/skill-creation/evaluating-skills.mdx:1-7](), [docs/clients.mdx:1-9](), [docs/skill-creation/using-scripts.mdx:1-7]()

## Development Workflow

The documentation site supports local development and automatic deployment via Mintlify.
*   **Local Preview**: The site can be run locally by installing the Mintlify CLI (`npm i -g mint`) and running `mint dev` from the `docs/` directory [CONTRIBUTING.md:57-63]().
*   **Styling**: Custom styles are managed in `docs/style.css`, which includes logic for automatic section numbering using CSS counters [docs/style.css:15-82]() and animations for the logo carousel [docs/style.css:86-108]().
*   **Adding Ecosystem Partners**: Contributors can add their products by submitting a PR with logo files and updating the `clients` array in `docs/snippets/clients.jsx` [CONTRIBUTING.md:26-37]().
*   **Theme Configuration**: The site's primary theme (`mint`), colors (primary: `#7f7f7f`), and favicon are configured in the root configuration file [docs/docs.json:3-10]().

Sources: [CONTRIBUTING.md:9-10](), [CONTRIBUTING.md:57-63](), [docs/docs.json:3-10](), [docs/style.css:15-108]()

---


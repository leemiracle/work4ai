<!-- source: DeepWiki mcp.deepwiki.com · repo a2ui-project/a2ui · page 10 Documentation System · fetched 2026-11-19 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.prettierignore](.prettierignore)
- [README.md](README.md)
- [docs/overrides/partials/header.html](docs/overrides/partials/header.html)
- [docs/overrides/partials/nav.html](docs/overrides/partials/nav.html)
- [docs/public/composer/composer_renderer_integration.md](docs/public/composer/composer_renderer_integration.md)
- [docs/public/composer/index.md](docs/public/composer/index.md)
- [docs/public/index.md](docs/public/index.md)
- [docs/public/introduction/agent-ui-ecosystem.md](docs/public/introduction/agent-ui-ecosystem.md)
- [docs/public/stylesheets/custom.css](docs/public/stylesheets/custom.css)
- [docs/scripts/README.md](docs/scripts/README.md)
- [docs/scripts/convert_docs.py](docs/scripts/convert_docs.py)
- [docs/scripts/test_convert_docs.py](docs/scripts/test_convert_docs.py)
- [docs/site/.gitignore](docs/site/.gitignore)
- [docs/site/README.md](docs/site/README.md)
- [docs/site/astro.config.mjs](docs/site/astro.config.mjs)
- [docs/site/package-lock.json](docs/site/package-lock.json)
- [docs/site/package.json](docs/site/package.json)
- [docs/site/public/.nojekyll](docs/site/public/.nojekyll)
- [docs/site/scripts/prepare-spec-assets.mjs](docs/site/scripts/prepare-spec-assets.mjs)
- [docs/site/src/assets/A2UI_dark.svg](docs/site/src/assets/A2UI_dark.svg)
- [docs/site/src/assets/A2UI_light.svg](docs/site/src/assets/A2UI_light.svg)
- [mkdocs.yaml](mkdocs.yaml)
- [requirements-docs.txt](requirements-docs.txt)
- [samples/community/client/angular/projects/a2a-chat-canvas/README.md](samples/community/client/angular/projects/a2a-chat-canvas/README.md)
- [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/a2ui-data-part.html](samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/a2ui-data-part.html)
- [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/a2ui-data-part.ts](samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/a2ui-data-part.ts)
- [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/resolver.ts](samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/resolver.ts)
- [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/config.ts](samples/community/client/angular/projects/a2a-chat-canvas/src/lib/config.ts)
- [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/services/chat-service.ts](samples/community/client/angular/projects/a2a-chat-canvas/src/lib/services/chat-service.ts)

</details>



The A2UI documentation system is a multi-stage pipeline that transforms technical specifications, markdown guides, and JSON schemas into a unified, searchable static site. It leverages **MkDocs** with the **Material theme**, supplemented by custom Python preprocessing scripts to handle platform-specific formatting and schema distribution.

## System Architecture

The documentation build process is managed by a GitHub Actions workflow that orchestrates dependency installation, schema synchronization, content transformation, and site generation.

### Documentation Data Flow

Title: Documentation Data Flow
```mermaid
graph TD
    subgraph "Source_Space"
        SPEC["specification/*.json"]
        MD_DOCS["docs/**/*.md"]
        CONFIG["mkdocs.yaml"]
        ASTRO_SITE["docs/site (Astro/Starlight)"]
    end

    subgraph "Preprocessing_Space"
        CONV_SCRIPT["convert_docs.py"]
        ALERTS["GitHub Alerts (> [!TIP])"]
        EMOJIS["Emoji Quotes (> 💡)"]
        MK_ADM["MkDocs Admonitions (!!! tip)"]
        PREP_SPEC_ASSETS["prepare-spec-assets.mjs"]
        REMARK_INCLUDES["remark-a2ui-includes.mjs"]
    end

    subgraph "Build_Space"
        CP_SCHEMA["Copy & Flatten Schemas"]
        RUN_CONV["run_conversion()"]
        MK_BUILD["mkdocs build / gh-deploy"]
        ASTRO_BUILD["astro build"]
        LYCHEE["lychee link checker"]
    end

    SPEC --> PREP_SPEC_ASSETS
    SPEC --> REMARK_INCLUDES
    MD_DOCS --> RUN_CONV
    ALERTS --> CONV_SCRIPT
    EMOJIS --> CONV_SCRIPT
    CONV_SCRIPT --> RUN_CONV
    
    RUN_CONV --> MK_ADM
    PREP_SPEC_ASSETS --> CP_SCHEMA
    CP_SCHEMA --> ASTRO_BUILD
    REMARK_INCLUDES --> ASTRO_BUILD
    MK_ADM --> MK_BUILD
    CONFIG --> MK_BUILD
    MK_BUILD --> LYCHEE
    ASTRO_BUILD --> LYCHEE
    
    MK_BUILD --> SITE_MKDOCS["/site (MkDocs HTML)"]
    ASTRO_BUILD --> SITE_ASTRO["docs/site/dist (Astro HTML)"]
    ASTRO_SITE --> ASTRO_BUILD
```

**Sources:**
- [mkdocs.yaml:1-191]()
- [docs/scripts/convert_docs.py:118-129]()
- [docs/scripts/README.md:1-23]()
- [docs/site/README.md:1-77]()
- [docs/site/scripts/prepare-spec-assets.mjs:1-102]()

---

## Core Technologies

### MkDocs & Material Theme
The site uses `mkdocs-material` as its primary theme engine [requirements-docs.txt:1](). Configuration in `mkdocs.yaml` defines the visual identity, including **Google Sans** typography [mkdocs.yaml:116](), custom A2UI logos [mkdocs.yaml:119](), and a palette toggle between light and slate modes [mkdocs.yaml:137-150]().

Key extensions and plugins enabled include:
*   **Admonitions**: Support for callout blocks [mkdocs.yaml:170]().
*   **Mermaid**: Support for diagrams via `pymdownx.superfences` [mkdocs.yaml:186-190]().
*   **Snippets**: Allows embedding external code files via `pymdownx.snippets` [mkdocs.yaml:183-185]().
*   **Redirects**: Manages legacy URLs after documentation reorganizations [requirements-docs.txt:9]().
*   **Macros**: Used for dynamic content injection [requirements-docs.txt:2]().

### Astro & Starlight
The `docs/site` directory contains a next-generation documentation portal built with **Astro** and **Starlight** [docs/site/README.md:3-4](). This system is designed to eventually replace the MkDocs site, preserving existing GitHub Pages deployment, canonical JSON Schema `$id` URLs, and single-source-of-truth Markdown authoring [docs/site/README.md:6-9]().

Key features of the Astro/Starlight site include:
*   **Static Site Generation (SSG)**: Provided by Astro for custom marketing pages and interactive UI demos [docs/site/README.md:18]().
*   **Documentation Engine**: Starlight provides sidebar navigation, table of contents, theme synchronization, and **Pagefind** full-text search [docs/site/README.md:19]().
*   **Styling**: Uses **Tailwind CSS v4** and custom CSS tokens for a modern aesthetic [docs/site/README.md:20]().
*   **Code Highlighting**: **Expressive Code** (built into Starlight) supports various languages including A2UI Express, Python, TypeScript, Swift, Kotlin, and Dart [docs/site/README.md:22]().
*   **Diagrams & Alerts**: Uses `remark-github-blockquote-alert` and a Remark Include Plugin for native rendering of GitHub alerts and zero-duplication file inclusions [docs/site/README.md:23]().

### Navigation and Structure
The site navigation for the MkDocs site is explicitly defined in the `nav` section of `mkdocs.yaml` [mkdocs.yaml:35-94](). It organizes content into high-level categories:
*   **Introduction & FAQ**: Onboarding and ecosystem comparisons.
*   **Concepts**: Core architectural principles (Data Flow, Binding, Catalogs).
*   **Guides**: Practical implementation steps for clients, agents, and MCP integrations.
*   **Specifications**: Versioned protocol documentation (v1.0, v0.9.1, v0.9, v0.8).
*   **Ecosystem**: Information about community renderers and A2UI in the world.

**Sources:**
- [mkdocs.yaml:35-94]()
- [mkdocs.yaml:113-191]()
- [requirements-docs.txt:1-9]()
- [docs/site/README.md:3-23]()

---

## Preprocessing

### Admonition Conversion (`convert_docs.py`)
A2UI documentation is often authored in environments that favor GitHub-flavored markdown. To maintain compatibility with MkDocs' `admonition` extension, the `convert_docs.py` script performs format conversion.

*   **Emoji Quotes**: Maps patterns like `> 💡 **Tip**` to MkDocs `!!! tip "Tip"` using the `EMOJI_PATTERN` regex [docs/scripts/convert_docs.py:38]().
*   **GitHub Alerts**: Maps official syntax like `> [!WARNING]` to MkDocs `!!! warning` via the `GITHUB_ALERT_PATTERN` [docs/scripts/convert_docs.py:41-43]().
*   **Cleanup**: The `clean_body_for_mkdocs` function removes leading `>` markers and manages indentation to satisfy MkDocs requirements [docs/scripts/convert_docs.py:49-75]().

### Schema Distribution (`prepare-spec-assets.mjs`)
The documentation build process ensures that versioned JSON schemas are accessible. The `docs/site/scripts/prepare-spec-assets.mjs` script copies `specification/*` and `catalogs/{basic,mcp}/v1/*` into `docs/site/public/specification/` [docs/site/README.md:75-76](). It also flattens `<version>/json/*.json` to `<version>/*.json` to ensure canonical `$id` URLs resolve correctly [docs/site/scripts/prepare-spec-assets.mjs:89-95](). This script runs before `astro build` [docs/site/package.json:9]().

**Sources:**
- [docs/scripts/convert_docs.py:25-105]()
- [docs/site/scripts/prepare-spec-assets.mjs:1-102]()
- [docs/site/README.md:75-76]()
- [docs/site/package.json:9]()

---

## CI/CD and Validation

The documentation build is validated using `pytest` and the `lychee` link checker.

Title: Documentation Logic Validation
```mermaid
sequenceDiagram
    participant TestRunner as "pytest"
    participant Script as "convert_docs.py"
    participant Logic as "to_mkdocs()"
    participant Lychee as "lychee-action"

    TestRunner->>Script: test_standard_a2ui_conversion()
    Script->>Logic: Process emoji-style blockquote
    Logic-->>TestRunner: Return "!!! info" block

    TestRunner->>Script: test_github_alert_to_mkdocs()
    Script->>Logic: Process "> [!WARNING]"
    Logic-->>TestRunner: Return "!!! warning" block

    TestRunner->>Lychee: Verify Markdown links
    Lychee-->>TestRunner: Success/Fail report
```

### Validation Suite
The `test_convert_docs.py` file covers several critical scenarios:
*   **Standard Conversion**: Verifies that standard A2UI emojis map to the correct MkDocs headers [docs/scripts/test_convert_docs.py:25-50]().
*   **Empty Titles**: Ensures `> 💡` converts to `!!! tip ""` [docs/scripts/test_convert_docs.py:53-61]().
*   **Spacing Preservation**: Confirms that internal blank lines (paragraph breaks) are preserved while leading/trailing blockquote markers are cleaned [docs/scripts/test_convert_docs.py:65-85]().
*   **Isolation**: Ensures multiple blocks in a single file do not "bleed" into each other [docs/scripts/test_convert_docs.py:89-98]().

### Workflow Pipeline
The documentation CI/CD pipeline is configured to build and deploy the documentation site. This typically involves:
1.  **Dependency Installation**: Installing Python packages required for MkDocs and its plugins from `requirements-docs.txt`.
2.  **Content Transformation**: Running `convert_docs.py` to preprocess markdown files.
3.  **Build and Verification**: Executing `mkdocs build` to generate the static site and running `lychee` to check for broken links. For the Astro site, `astro build` is used [docs/site/package.json:10]().
4.  **Deployment**: Deploying the generated site to GitHub Pages or a similar hosting service.

**Sources:**
- [docs/scripts/test_convert_docs.py:25-114]()
- [requirements-docs.txt:1-9]()
- [docs/site/package.json:10]()

---

## Documentation Content Map

The `docs/public` directory is structured to provide a clear and navigable content hierarchy for users. This organization is reflected in the `mkdocs.yaml` navigation [mkdocs.yaml:35-94]().

### Concepts
This section introduces fundamental A2UI ideas:
*   **Overview**: High-level introduction to A2UI.
*   **Glossary**: Definitions of key terms [mkdocs.yaml:48]().
*   **Data Flow**: How information moves through the A2UI system [mkdocs.yaml:49]().
*   **Components & Structure**: The building blocks of A2UI UIs [mkdocs.yaml:50]().
*   **Data Binding**: How UI elements connect to data models [mkdocs.yaml:51]().
*   **Catalogs**: Collections of available components and functions [mkdocs.yaml:52]().
*   **Transports**: Mechanisms for sending A2UI messages [mkdocs.yaml:53]().
*   **Actions**: User interactions and their handling [mkdocs.yaml:54]().

For details, see [Concept & Guide Content](#10.1).

### Guides
Practical, how-to instructions for various user roles:
*   **Client Setup**: Integrating A2UI renderers into applications [mkdocs.yaml:57]().
*   **Agent Development**: Building agents that generate A2UI [mkdocs.yaml:58]().
*   **Renderer Development**: Creating new A2UI renderers [mkdocs.yaml:60]().
*   **Defining Your Own Catalog**: Customizing component sets [mkdocs.yaml:61]().
*   **Authoring Universal Components**: Creating reusable components across frameworks [mkdocs.yaml:62]().
*   **A2UI + MCP**: Guides for integrating A2UI with the Model Context Protocol [mkdocs.yaml:64-67]().

For details, see [Concept & Guide Content](#10.1).

### Reference
Detailed information on A2UI elements:
*   **Component Gallery**: Visual examples and usage of standard components [mkdocs.yaml:69]().
*   **Message Reference**: Structure of A2UI protocol messages [mkdocs.yaml:70]().
*   **Renderers (Clients)**: Overview of available client-side rendering libraries [mkdocs.yaml:71]().
*   **Agents (Server-side)**: Overview of agent-side SDKs and tools [mkdocs.yaml:72]().

### Ecosystem
Information about A2UI's broader context:
*   **A2UI in the World**: Real-world deployments and use cases [mkdocs.yaml:91]().
*   **Community Renderers**: Third-party renderer implementations [mkdocs.yaml:92]().
*   **Community**: How to get involved [mkdocs.yaml:93]().

**Sources:**
- [mkdocs.yaml:35-94]()
- [docs/public/ecosystem/renderers.md:1-23]()
- [docs/public/guides/a2ui_over_mcp.md:1-153]()
- [docs/public/reference/renderers.md:1-85]()
- [docs/public/guides/client-setup.md:1-167]()
- [docs/public/guides/authoring-universal-components.md:1-198]()
- [docs/public/ecosystem/a2ui-in-the-world.md:1-128]()

---


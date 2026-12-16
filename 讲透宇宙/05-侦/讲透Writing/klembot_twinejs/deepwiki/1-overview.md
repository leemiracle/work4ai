<!-- source: DeepWiki mcp.deepwiki.com · repo klembot/twinejs · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/en/src/README.md
- docs/en/src/editing-stories/changing-story-format.md
- docs/en/src/editing-stories/deleting.md
- docs/en/src/editing-stories/finding-replacing.md
- docs/en/src/editing-stories/index.md
- docs/en/src/editing-stories/linking-passages.md
- docs/en/src/editing-stories/renaming.md
- docs/en/src/editing-stories/stats.md
- electron-builder.config.js
- icons/app-preview-no-padding.ico
- icons/app-preview-no-padding.png
- icons/app-release-no-padding.ico
- icons/app-release-no-padding.png
- index.html
- package-lock.json
- package.json

</details>



This document provides a high-level introduction to Twine, an open-source tool for creating interactive, nonlinear stories [package.json:2-4, README.md:1-9](). Twine is available as both a web application and a desktop application built with Electron [README.md:8]().

As a parent page, this section introduces Twine's purpose, architecture, and core systems at a high level. For detailed breakdowns of specific modules and history, refer to the child pages:
- For repository structure, see [Repository Layout](#1.1).
- For user documentation and version release history, see [Project Documentation and Release History](#1.2).

## What is Twine?

Twine is a visual editor for creating interconnected passages of text [docs/en/src/README.md:14-18](). Passages are linked together, enabling readers to navigate nonlinear narratives [README.md:8](). Completed stories can be published as standalone HTML files playable in any standard web browser [docs/en/src/README.md:20-22]().

While primarily designed for interactive fiction, Twine is utilized for:
- Branching narratives and dialogue trees [docs/en/src/README.md:17-18]()
- Educational materials and game prototypes
- Visual novels and text-based experiments

Sources: [package.json:2-4](), [README.md:1-9](), [docs/en/src/README.md:1-25]()

## Application Architecture

Twine runs in two primary runtime environments: browser-based web execution and desktop Electron execution. Both share core React components, state stores, and utility logic.

**Twine System Architecture (`Code Entity Space`)**
```mermaid
graph TB
    subgraph "Renderer Process / Web App"
        Index["index.html"] --> Root["src/index.tsx"]
        Root --> App["src/components/app.tsx"]
        App --> Store["src/store (React Context + Reducer)"]
        App --> Routes["src/routes/"]
        App --> Dialogs["src/dialogs/"]
    end

    subgraph "Desktop Application (Electron)"
        Main["src/electron/main-process/index.js"] --> Init["src/electron/main-process/init-app.ts"]
        Main --> IPC["src/electron/main-process/ipc.ts"]
        Main --> Dir["src/electron/main-process/story-directory.ts"]
        Main --> File["src/electron/main-process/story-file.ts"]
        IPC --> RendererBridge["src/electron/preload/index.ts"]
    end

    RendererBridge -.-> App
```
Sources: [index.html:1-15](), [package.json:115-135](), [README.md:1-71]()

## Story Data Flow and Model

The core data unit in Twine is a `Story`, which contains multiple `Passage` objects, custom stylesheet code, script code, and metadata [docs/en/src/editing-stories/linking-passages.md:1-46]().

**Story Data Processing (`Code Entity Space`)**
```mermaid
graph LR
    subgraph "Parsers & Importers"
        Twee["src/util/twee.ts"]
        Import["src/util/import.ts"]
    end

    subgraph "Core Data Store"
        StoryObj["Story Object<br>(id, name, ifid, passages)"]
        PassageObj["Passage Object<br>(id, name, text, tags, position)"]
        StoryObj --> PassageObj
    end

    subgraph "Persistence Backends"
        LocalStorage["Browser localStorage"]
        ElectronFS["src/electron/main-process/story-file.ts"]
    end

    Twee -->|storyFromTwee| StoryObj
    Import -->|importStories| StoryObj
    StoryObj -->|save / persistence middleware| LocalStorage
    StoryObj -->|saveStoryHtml| ElectronFS
```
Sources: [README.md:1-71](), [docs/en/src/editing-stories/linking-passages.md:1-46]()

## Summary of Child Pages

For more detailed technical documentation, explore the following child sections:
- **[Repository Layout](#1.1)**: Explores `src/components`, `src/dialogs`, `src/routes`, `src/store`, `src/electron`, `docs/`, and `e2e/`.
- **[Project Documentation and Release History](#1.2)**: Covers the `docs/en` mdBook structure and historical version releases.

Sources: [package.json:1-135](), [README.md:1-71]()

---


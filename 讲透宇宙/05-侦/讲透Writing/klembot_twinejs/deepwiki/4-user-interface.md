<!-- source: DeepWiki mcp.deepwiki.com · repo klembot/twinejs · page 4 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/container/__tests__/main-content.test.tsx
- src/components/container/main-content.tsx
- src/components/document-title/__tests__/document-title.test.tsx
- src/components/document-title/document-title.tsx
- src/components/passage/passage-map/graph-paper-dark.svg
- src/components/passage/passage-map/graph-paper-light.svg
- src/components/passage/passage-map/passage-map.css
- src/routes/story-edit/story-edit-route.css
- src/styles/colors.css
- src/styles/metrics.css

</details>



This page provides a high-level overview of the Twine user interface components, layout containers, design tokens, and interaction patterns. The interface is built using React components, styled via CSS variables (`[src/styles/colors.css:32-79]()`, `[src/styles/metrics.css:1-15]`), and structured to provide fluid story navigation, editing, and tool management. 

Because this is a parent page, it introduces the major interface subsystems and links to detailed child pages for deeper technical specifics.

## UI Architecture & Layout

The top-level application layout organizes routes, viewports, and interactive canvases. The container components—such as `MainContent` (`[src/components/container/main-content.tsx:14-108]()`)—manage scrolling, focus restoration, and pointer capture for infinite-canvas panning (grabbable viewports). 

The following diagram bridges the natural language concepts of the UI layout to the concrete React components and style modules in the codebase:

```mermaid
graph TD
    subgraph "Natural Language Space: UI Layout Hierarchy"
        A["Main Application Container"] --> B["Scrollable Viewport Canvas"]
        B --> C["Passage Map Surface"]
        C --> D["Interactive Passage Cards"]
    end

    subgraph "Code Entity Space: React Components & Styles"
        A_Code["MainContent\n[src/components/container/main-content.tsx:14-108]()"] --> B_Code["MainContent div\n[src/components/container/main-content.tsx:98-107]()"]
        B_Code --> C_Code["PassageMap\n[src/components/passage/passage-map/passage-map.css:3-25]()"]
        C_Code --> D_Code["PassageCard\n[src/components/passage/passage-map/passage-map.css:31-37]()"]
    end

    A -.-> A_Code
    B -.-> B_Code
    C -.-> C_Code
    D -.-> D_Code
```

Sources:
- [src/components/container/main-content.tsx:14-108]()
- [src/components/passage/passage-map/passage-map.css:3-37]()
- [src/styles/metrics.css:1-15]()

---

## 4.1 Story Editor

The story editing route provides the primary workspace for authoring stories. It renders an infinite scrollable map (`PassageMap`), coordinate transformation layers, marquee selection overlays, and zoom shortcuts. 

For details on the story editing route, passage map, marquee selection, zoom and view-center hooks, and fuzzy finder, see [Story Editor](#4.1).

Sources:
- [src/routes/story-edit/story-edit-route.css:1-30]()
- [src/components/passage/passage-map/passage-map.css:3-25]()

---

## 4.2 Passage Cards

Passage cards represent individual nodes on the story map. They display metadata, tag stripes, and truncated text excerpts, supporting drag-and-drop repositioning and multi-selection state management.

For details on how passage cards are rendered, grouped, selected, dragged, and tagged on the story map, see [Passage Cards](#4.2).

Sources:
- [src/components/passage/passage-map/passage-map.css:31-37]()

---

## 4.3 Passage Editor

The passage editor is a dedicated dialog interface that allows authors to write and edit passage text using CodeMirror integration, supported by specialized toolbars for formatting tags, story macros, and links.

For details on the passage editing dialog, text area, CodeMirror integration, passage toolbar, and format toolbar, see [Passage Editor](#4.3).

Sources:
- [src/components/container/main-content.tsx:14-108]()

---

## 4.4 Dialogs and Toolbars

Application dialogs and route toolbars manage secondary workflows such as preferences, story settings, import/export, and modal confirmations through a centralized dialog stack system.

For details on the dialog stack system, dialog cards, route toolbars, and application dialogs, see [Dialogs and Toolbars](#4.4).

Sources:
- [src/styles/metrics.css:1-15]()

---

## 4.5 Shared Component Library

Twine maintains a library of reusable UI primitives—including buttons, form inputs, tooltips, meters, error boundaries, and design tokens defined in CSS (`[src/styles/colors.css:32-79]`, `[src/styles/metrics.css:1-15]`).

The following diagram maps the shared design tokens and core UI building blocks to their stylesheet declarations:

```mermaid
graph TD
    subgraph "Natural Language Space: Design System Tokens"
        TokenGroup["Theme Colors & Baseline Grid"]
        Colors["Color Palette & Dark Mode"]
        Metrics["Spacing & Control Heights"]
    end

    subgraph "Code Entity Space: CSS Modules"
        TokenGroup --> Colors_Code["src/styles/colors.css\n[src/styles/colors.css:32-79]()"]
        TokenGroup --> Metrics_Code["src/styles/metrics.css\n[src/styles/metrics.css:1-15]()"]
        Colors --> Colors_Code
        Metrics --> Metrics_Code
    end

    TokenGroup -.-> TokenGroup
```

For reference on reusable controls, containers, error boundaries, and CSS design tokens, see [Shared Component Library](#4.5).

Sources:
- [src/styles/colors.css:32-79]()
- [src/styles/metrics.css:1-15]()

---


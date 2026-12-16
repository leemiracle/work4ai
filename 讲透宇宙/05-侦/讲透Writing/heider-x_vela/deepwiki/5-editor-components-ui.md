<!-- source: DeepWiki mcp.deepwiki.com · repo heider-x/vela · page 5 Editor Components & UI · fetched 2026-11-12 -->

# Editor Components & UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/editor/novel-editor.css
- src/components/editor/three-way-merge.css

</details>



The Editor Components and UI layer provides the primary workspace for novel writing and project management in Vela. Built with React and styled via a custom design token system, this subsystem balances high-performance prose editing with complex IDE-style panels for AI assistance, world-building, and version control.

The UI is structured around a four-pane layout managed by `react-resizable-panels`, ensuring a fluid experience across different screen sizes. The central **Editor Area** acts as a tabbed container for various specialized editors, while the **Sidebar**, **AI Panel**, and **Bottom Panel** provide the necessary context and tools for the writing process.

### UI Architecture Overview

The interface is driven by a combination of global Zustand stores and a CSS-variable-based design system. Layout state (visibility and dimensions) is managed by `layout-store.ts`, while the content of the editor is synchronized through `editor-store.ts`.

```mermaid
graph TD
    subgraph "UI Shell"
        TS["TitleBar"]
        SB["Sidebar"]
        EA["EditorArea"]
        AP["AIPanel"]
        BP["BottomPanel"]
        ST["StatusBar"]
    end

    subgraph "Editor Components"
        CME["CodeMirrorEditor"]
        DE["DraftEditor"]
        CE["CharacterEditor"]
        CCE["ChapterCardEditor"]
        TWM["ThreeWayMerge"]
    end

    subgraph "State Management"
        ES["editor-store.ts"]
        LS["layout-store.ts"]
        TS2["theme-store.ts"]
    end

    EA --> CME
    EA --> DE
    EA --> CE
    EA --> TWM
    
    ES -.->|"Active Tab"| EA
    LS -.->|"Visibility"| SB
    LS -.->|"Visibility"| AP
    TS2 -.->|"CSS Variables"| UI_Shell
```
**Sources:** [src/components/editor/novel-editor.css:1-17](), [src/components/editor/three-way-merge.css:6-12]()

---

### Editor Panels & Specialized Editors
The central workspace is a tab-based system capable of rendering different "Views" based on the file type or task. Unlike traditional text editors, Vela uses specialized components for different aspects of novel construction:
*   **Prose Writing:** Powered by `CodeMirrorEditor` and `DraftEditor` for high-performance text manipulation and word count tracking.
*   **Blueprint Editing:** `ChapterCardEditor` and `WorldBuildingEditor` allow for structured metadata management.
*   **Conflict Resolution:** The `ThreeWayMerge` component uses a CSS Grid-based layout to align original, AI-suggested, and merged content without complex JavaScript scroll synchronization.

For details on tab routing and specific editor implementations, see [Editor Panels & Specialized Editors](#5.1).

**Sources:** [src/components/editor/three-way-merge.css:1-12](), [src/components/editor/novel-editor.css:13-26]()

---

### Sidebar, Panels & Dialogs
The surrounding UI shell provides navigation and utility access. The **Sidebar** manages the project hierarchy, including the manuscript tree and character lists. The **AI Panel** serves as the interface for the Agent system, supporting streaming outputs and tool-calling visualizations.

*   **Sidebar Groups:** Includes `ProjectTree`, `ManuscriptGroup`, and `CharactersView`.
*   **AI & Knowledge:** The `AIPanel` and `KnowledgePanel` provide RAG-powered insights and agentic chat.
*   **Modals:** A comprehensive set of dialogs (e.g., `NewProjectDialog`, `ExportDialog`) handles discrete configuration tasks.

For details on the panel system and modal components, see [Sidebar, Panels & Dialogs](#5.2).

---

### Design System & Theming
Vela utilizes a custom design system defined in `src/tokens/index.ts`. This system abstracts colors, spacing, and typography into tokens that are injected as CSS custom properties. 

| Feature | Description |
| :--- | :--- |
| **Themes** | Supports `light`, `dark`, `galaxy`, and `paper` (sepia) modes. |
| **Tokens** | Centralized definitions for `color`, `height`, `radius`, and `shadow`. |
| **Editor Styles** | Global overrides for ProseMirror and CodeMirror to ensure theme consistency. |

The `theme-store.ts` manages the active theme state, applying the corresponding class to the application root to trigger CSS variable updates.

For details on design tokens and theme implementation, see [Design System & Theming](#5.3).

**Sources:** [src/components/editor/novel-editor.css:29-41](), [src/components/editor/three-way-merge.css:74-80]()

---

### Component Relationship Diagram
This diagram maps the logical UI regions to their primary implementation files and associated stores.

```mermaid
graph LR
    subgraph "Renderer Process"
        direction TB
        MainLayout["MainLayout.tsx"]
        
        subgraph "Panels (layout-store.ts)"
            Sidebar["Sidebar.tsx"]
            EditorArea["EditorArea.tsx"]
            AIPanel["AIPanel.tsx"]
        end
        
        subgraph "Editors (editor-store.ts)"
            DraftEditor["DraftEditor.tsx"]
            TWM["ThreeWayMerge.tsx"]
            CharEditor["CharacterEditor.tsx"]
        end
        
        MainLayout --> Sidebar
        MainLayout --> EditorArea
        MainLayout --> AIPanel
        
        EditorArea --> DraftEditor
        EditorArea --> TWM
        EditorArea --> CharEditor
    end
    
    style MainLayout stroke-dasharray: 5 5
```
**Sources:** [src/components/editor/novel-editor.css:67-94](), [src/components/editor/three-way-merge.css:15-36]()

---


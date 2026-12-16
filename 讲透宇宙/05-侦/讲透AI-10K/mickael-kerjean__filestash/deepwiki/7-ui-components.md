<!-- source: DeepWiki mcp.deepwiki.com · repo mickael-kerjean/filestash · page 7 UI Components · fetched 2026-11-19 -->

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/components/breadcrumb.css](public/assets/components/breadcrumb.css)
- [public/assets/components/breadcrumb.js](public/assets/components/breadcrumb.js)
- [public/assets/components/sidebar.css](public/assets/components/sidebar.css)
- [public/assets/components/sidebar.js](public/assets/components/sidebar.js)
- [public/assets/index.js](public/assets/index.js)
- [public/assets/lib/assert.js](public/assets/lib/assert.js)
- [public/assets/lib/rx.js](public/assets/lib/rx.js)
- [public/assets/pages/connectpage/ctrl_forkme.js](public/assets/pages/connectpage/ctrl_forkme.js)
- [public/assets/pages/connectpage/ctrl_poweredby.js](public/assets/pages/connectpage/ctrl_poweredby.js)
- [public/assets/pages/filespage/modal_tag.css](public/assets/pages/filespage/modal_tag.css)
- [public/assets/pages/filespage/modal_tag.js](public/assets/pages/filespage/modal_tag.js)

</details>



This page documents the reusable UI components used throughout Filestash. These components form the building blocks of the user interface and provide consistent interaction patterns across the application. The Filestash design system is built on a foundation of CSS variables, reactive patterns with RxJS, and a custom element architecture.

## Component Architecture

Filestash uses a component-based architecture for its user interface. The modern architecture favors vanilla JavaScript Web Components and a lightweight framework defined in `public/assets/lib/skeleton/`.

### Reactive Patterns
The UI is built using **RxJS** to manage state and event streams. The `effect` function is used to handle side effects and automatically manage subscription lifecycles [public/assets/lib/rx.js:9-13](). DOM interactions often utilize helper functions like `onClick` and `applyMutation` to bind observable values directly to HTML elements [public/assets/lib/rx.js:21-31](), [public/assets/lib/rx.js:42-54]().

### Design System
The visual language is defined in `public/assets/css/designsystem.css`, which imports modular stylesheets for inputs, buttons, icons, and layout containers. The core design system CSS is loaded during the frontend boot sequence [public/assets/index.js:38]().

Key CSS variables used for theming include:
| Variable | Value (Light) | Purpose |
| :--- | :--- | :--- |
| `--bg-color` | `#f9f9fa` | Main application background |
| `--primary` | `#9AD1ED` | Brand color for active states |
| `--surface` | `#525659` | Background for viewer overlays |
| `--error` | `#f26d6d` | Validation and error states |
| `--border` | `rgba(198,200,204,0.25)` | Standard border color |

```mermaid
graph TD
    subgraph "Design System"
        A[("public/assets/css/designsystem.css")]
        B[("CSS Variables")]
        C[("Base Styles (html, body)")]
        D[("Scrollbar Styling")]
    end

    subgraph "Core Components"
        E["Navigation Components"]
        F["Viewer Components"]
        G["Modal Dialogs"]
    end

    A --> B
    A --> C
    A --> D
    B --> E
    B --> F
    B --> G
    C --> E
```
Sources: [public/assets/index.js:38]()

## Navigation Components

Navigation in Filestash is handled by specialized components that manage path state and provide breadcrumb and sidebar functionality.

For details, see [Navigation Components](#7.1).

### Breadcrumb
Defined as a custom element `ComponentBreadcrumb`, it provides path-based navigation [public/assets/components/breadcrumb.js:19-27](). It features animated transitions when navigating between folders using `slideYIn` and `slideYOut` [public/assets/components/breadcrumb.js:77-148](). It also acts as a drag-and-drop target for file move operations [public/assets/components/breadcrumb.js:14-17](). The breadcrumb also includes a button to toggle the sidebar visibility [public/assets/components/breadcrumb.js:34](), [public/assets/components/breadcrumb.js:40-43]().

### Sidebar
The sidebar (`ctrlSidebar`) provides a hierarchical view of files and tags [public/assets/components/sidebar.js:13-31](). It includes a `withResize` wrapper for resizable widths [public/assets/components/sidebar.js:93-115]() and `withInstantLoad` which caches the DOM state to ensure immediate rendering during SPA navigation [public/assets/components/sidebar.js:118-130](). The sidebar's visibility can be toggled via `Ctrl+B` keyboard shortcut or by clicking the close icon [public/assets/components/sidebar.js:56-63](), [public/assets/components/sidebar.js:84-90](). Its width is responsive to screen size [public/assets/components/sidebar.css:6-11]().

## Modal Dialogs and Forms

Filestash utilizes a modular modal system to handle complex user interactions. These are built using a `FormBuilder` pattern and design system inputs.

For details, see [Modal Dialogs and Forms](#7.2).

### Tag Management
The `modal_tag.js` component allows users to add and toggle metadata tags [public/assets/pages/filespage/modal_tag.js:22-32](). It uses an RxJS `BehaviorSubject` to manage the list of active and available tags, syncing changes back to the server via `api/metadata` [public/assets/pages/filespage/modal_tag.js:35-88](). Tags can be added by submitting the form [public/assets/pages/filespage/modal_tag.js:119-137]() and removed by clicking the close icon on an active tag [public/assets/pages/filespage/modal_tag.js:97-108]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        MT["public/assets/pages/filespage/modal_tag.js"]
        API["api/metadata"]
        RX_BS["rxjs.BehaviorSubject"]
        RX_FE["rxjs.fromEvent"]
        RX_ME["rxjs.mergeMap"]
        RX_TAP["rxjs.tap"]
        RX_FIL["rxjs.filter"]
        RX_DBT["rxjs.debounceTime"]
        RX_MAP["rxjs.map"]
        DOM_EL["HTMLElement"]
    end

    subgraph "Natural Language Space"
        A[("User opens Tag Modal")]
        B[("Fetch existing tags for path")]
        C[("Fetch all available tags")]
        D[("Combine and initialize tag state")]
        E[("Render tags in UI")]
        F[("User adds new tag via form")]
        G[("User clicks on a tag to toggle active state")]
        H[("User clicks 'x' to remove tag")]
        I[("Save updated tags to backend")]
        J[("Dispatch 'filestash::tag' event")]
    end

    A --> B
    A --> C
    B & C --> RX_BS{tags$}
    RX_BS --> RX_MAP --> E
    E --> DOM_EL{Tag Elements}

    F --> RX_FE["form submit"]
    RX_FE --> RX_FIL["!shareID"]
    RX_FIL --> RX_TAP["prevent default, get tagname"]
    RX_TAP --> RX_BS
    RX_BS --> RX_ME --> I

    DOM_EL --> RX_ME["onClick($nodes)"]
    RX_ME --> RX_FIL["!shareID"]
    RX_FIL --> RX_TAP["toggle active class"]
    RX_TAP --> RX_DBT
    RX_DBT --> RX_MAP["get active tags"]
    RX_MAP --> RX_ME --> I

    DOM_EL --> RX_TAP["svg.onclick (remove)"]
    RX_TAP --> RX_FIL["!shareID"]
    RX_FIL --> RX_BS
    RX_BS --> I

    I --> J
```
Sources: [public/assets/pages/filespage/modal_tag.js:22-32](), [public/assets/pages/filespage/modal_tag.js:35-88](), [public/assets/pages/filespage/modal_tag.js:97-108](), [public/assets/pages/filespage/modal_tag.js:119-137](), [public/assets/pages/filespage/modal_tag.js:140-155]()

## Content and Viewer Components

The application includes specialized components for viewing and interacting with specific file types.

### Viewer Styles
Each viewer type has a dedicated stylesheet to handle its unique layout requirements:
- **Image Viewer**: Manages fullscreen overlays, information panels for EXIF data, and loading spinners.
- **Text Editor**: Integrates CodeMirror with custom themes and responsive line numbers.
- **File Downloader**: A fallback component providing a download button for unsupported file types.

```mermaid
classDiagram
    class HTMLElement {
        <<Built-in>>
    }
    class ComponentBreadcrumb {
        +renderPath()
        +setupDragDropTarget()
        +attributeChangedCallback()
    }
    class CtrlSidebar {
        +withResize()
        +withInstantLoad()
    }
    class ModalTag {
        +tags$
        +save()
    }
    
    HTMLElement <|-- ComponentBreadcrumb
    HTMLElement <|-- CtrlSidebar
    HTMLElement <|-- ModalTag
```
Sources: [public/assets/components/breadcrumb.js:19-58](), [public/assets/components/sidebar.js:13-31](), [public/assets/components/sidebar.js:93-115](), [public/assets/components/sidebar.js:118-130](), [public/assets/pages/filespage/modal_tag.js:22-32]()

## Utility and Safety
The UI layer uses a central `assert` utility to enforce type safety and truthiness during component initialization [public/assets/lib/assert.js:1-13](). This ensures that components fail fast with descriptive errors if the DOM structure or data types deviate from expectations [public/assets/lib/assert.js:22-36]().

Sources: [public/assets/lib/assert.js:1-45]()

---


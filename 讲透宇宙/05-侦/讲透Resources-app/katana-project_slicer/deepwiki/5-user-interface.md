<!-- source: DeepWiki mcp.deepwiki.com · repo katana-project/slicer · page 5 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/content.svelte](src/lib/components/content.svelte)
- [src/lib/components/pane/header/item.svelte](src/lib/components/pane/header/item.svelte)
- [src/lib/components/pane/pane.svelte](src/lib/components/pane/pane.svelte)
- [src/lib/components/pane/structure/structure.svelte](src/lib/components/pane/structure/structure.svelte)
- [src/lib/components/pane/structure/util.ts](src/lib/components/pane/structure/util.ts)

</details>



The user interface (UI) layer of Slicer is built with Svelte 5 and leverages the `shadcn-svelte` and `bits-ui` component libraries for a consistent and accessible design. This section provides a high-level overview of how the UI is structured, including its pane-based layout, tab management, menu systems, dialogs, and the underlying component library.

The UI is organized around a flexible pane system, allowing users to arrange and interact with various types of content. Tabs within these panes provide different views and functionalities, while menus and dialogs offer access to application commands and settings.

## Tabs & Pane Layout

Slicer employs a dynamic tab and pane layout system, managed primarily by the `tab.ts` module [src/lib/tab.ts](). The application's main content area is divided into resizable panes, each capable of hosting multiple tabs. Tabs are defined by `Tab` objects [src/lib/tab.ts]() and can be positioned in various `TabPosition`s, such as `PRIMARY_CENTER`, `SECONDARY_LEFT`, `SECONDARY_RIGHT`, and `PRIMARY_BOTTOM` [src/lib/tab.ts]().

The `Pane` component [src/lib/components/pane/pane.svelte]() is responsible for rendering a collection of tabs for a given position, including their headers and content. It handles tab activation, closing, pinning, and drag-and-drop reordering [src/lib/components/pane/pane.svelte:59-70](). The `PaneHeaderItem` component [src/lib/components/pane/header/item.svelte]() provides context menus for tab-specific actions like closing multiple tabs or pinning them. The overall layout is managed by `content.svelte` [src/lib/components/content.svelte](), which uses `ResizablePaneGroup` and `ResizablePane` from the UI component library to create a flexible, resizable workspace.

For details on tab lifecycle, pane structure, and the breadcrumb bar, see [Tabs & Pane Layout](#5.1).

### Pane and Tab Structure

```mermaid
graph TD
    A[App.svelte] --> B[Content.svelte]
    B --> C1[ResizablePaneGroup (Vertical)]
    C1 --> D1[ResizablePane (Top)]
    C1 --> D2[ResizablePane (Bottom)]

    D1 --> E1[ResizablePaneGroup (Horizontal)]
    E1 --> F1[Pane (Secondary Left)]
    E1 --> F2[Pane (Primary Center)]
    E1 --> F3[Pane (Secondary Right)]

    D2 --> F4[Pane (Primary Bottom)]

    F1 --> G1[PaneHeader]
    F1 --> G2[RootPane (Tab Content)]
    F2 --> G3[PaneHeader]
    F2 --> G4[RootPane (Tab Content)]
    F3 --> G5[PaneHeader]
    F3 --> G6[RootPane (Tab Content)]
    F4 --> G7[PaneHeader]
    F4 --> G8[RootPane (Tab Content)]

    G1 --> H1[PaneHeaderItem (Tab)]
    G1 --> H2[PaneMenu]

    H1 --> I1[Tab Context Menu]
    I1 --> J1[Close Self]
    I1 --> J2[Close Others]
    I1 --> J3[Pin/Unpin]
    I1 --> J4[Copy Remote URL]

    G2 --> K1[Tab Content Component (e.g., StructurePane)]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style F1 fill:#f9f,stroke:#333,stroke-width:2px
    style F2 fill:#f9f,stroke:#333,stroke-width:2px
    style F3 fill:#f9f,stroke:#333,stroke-width:2px
    style F4 fill:#f9f,stroke:#333,stroke-width:2px
    style G1 fill:#f9f,stroke:#333,stroke-width:2px
    style G3 fill:#f9f,stroke:#333,stroke-width:2px
    style G5 fill:#f9f,stroke:#333,stroke-width:2px
    style G7 fill:#f9f,stroke:#333,stroke-width:2px
    style H1 fill:#f9f,stroke:#333,stroke-width:2px
    style H2 fill:#f9f,stroke:#333,stroke-width:2px
    style I1 fill:#f9f,stroke:#333,stroke-width:2px
    style K1 fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [src/lib/components/pane/pane.svelte:1-181](), [src/lib/components/pane/header/item.svelte:1-138](), [src/lib/components/content.svelte:1-66]()

## Pane Types

Slicer provides a variety of specialized panes, each designed to display and interact with specific types of data or functionality. These panes are rendered within the `RootPane` component [src/lib/components/pane/root.svelte]() based on the active tab's type. Examples include:

*   **Project Tree Pane**: Displays the hierarchical structure of loaded entries.
*   **Class/Structure Pane**: Shows the detailed structure of a selected class, including fields, methods, and inner classes [src/lib/components/pane/structure/structure.svelte:1-148](). It utilizes helper functions like `methods`, `fields`, and `innerClasses` [src/lib/components/pane/structure/util.ts:31-102]() to extract and format class member information.
*   **Image Pane**: For viewing image assets.
*   **Media Pane**: For playing media files.
*   **Dump Pane**: For raw data dumps.
*   **Playground Pane**: An interactive environment for scripting or testing.
*   **Logging Pane**: Displays application logs and messages.
*   **Welcome Pane**: The initial view when no project is loaded.
*   **Script Pane**: For managing and interacting with user scripts.

Each pane type is a Svelte component that receives `PaneProps` [src/lib/components/pane/index.ts]() and renders its specific content.

For a comprehensive catalog of all pane types and their functionalities, see [Pane Types](#5.2).

## Menus, Command Palette & Shortcuts

The Slicer UI offers multiple ways to access commands and navigate:

*   **Menubar**: A traditional top-level menu providing access to global application functions (e.g., File, Edit, View).
*   **Export Menus**: Context-specific menus for exporting data in various formats.
*   **Pane Buttons**: Small action buttons often found in pane headers for common operations related to that pane.
*   **Command Palette**: A searchable overlay for quickly finding and executing any available command.
*   **Keyboard Shortcut Registry**: A centralized system for defining and managing keyboard shortcuts, allowing users to perform actions efficiently without using the mouse. Shortcuts can include modifiers like `CTRL` or `ALT` [src/lib/components/pane/header/item.svelte:118]().

For detailed information on the menubar structure, command palette, and keyboard shortcut management, see [Menus, Command Palette & Shortcuts](#5.3).

## Dialogs & Preferences

Interactive dialogs and a comprehensive preferences system are crucial for user configuration and interaction:

*   **Modal Dialog Registry**: A system for managing and displaying various modal dialogs.
*   **Individual Dialogs**: Specific dialogs for tasks such as loading new files, clearing workspace data, deleting entries, viewing properties, managing scripts, and configuring mappings.
*   **Preferences Pane Sections**: The preferences interface is organized into sections, allowing users to customize application behavior, appearance, and other settings.

For an in-depth look at the dialog registry, individual dialogs, and preferences pane sections, see [Dialogs & Preferences](#5.4).

## UI Component Library & Icons

Slicer's UI is built upon a robust component library, primarily utilizing `shadcn-svelte` and `bits-ui` primitives. These libraries provide a foundation for accessible and visually consistent UI elements.

*   **`components/ui`**: This directory [src/lib/components/ui]() houses a collection of reusable UI components, including `menubar`, `dialog`, `select`, `command`, `table`, and many others. These components are styled with Tailwind CSS and provide a consistent look and feel across the application.
*   **Icon System**: Slicer incorporates a comprehensive icon system. This includes general-purpose icons from libraries like Lucide Svelte (e.g., `Plus` [src/lib/components/pane/pane.svelte:10](), `Pin` [src/lib/components/pane/header/item.svelte:6](), `X` [src/lib/components/pane/header/item.svelte:6](), `Search` [src/lib/components/pane/structure/structure.svelte:3](), `LayoutDashboard` [src/lib/components/pane/structure/structure.svelte:3]()), as well as specialized icons for Java members (e.g., `Field`, `Constructor`, `Method`, `AbstractMethod`) and access modifiers [src/lib/components/pane/structure/structure.svelte:4](). The `entryIcon` function [src/lib/components/icons/index.ts]() dynamically provides icons based on the `EntryType`.

For a detailed overview of the UI component library and the icon system, including Java member icons, see [UI Component Library & Icons](#5.5).

Sources: [src/lib/components/pane/pane.svelte:1-181](), [src/lib/components/pane/header/item.svelte:1-138](), [src/lib/components/content.svelte:1-66](), [src/lib/components/pane/structure/structure.svelte:1-148](), [src/lib/components/pane/structure/util.ts:31-102]()

---


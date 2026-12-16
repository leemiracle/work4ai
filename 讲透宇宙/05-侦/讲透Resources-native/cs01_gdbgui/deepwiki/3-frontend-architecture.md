<!-- source: DeepWiki mcp.deepwiki.com · repo cs01/gdbgui · page 3 Frontend Architecture · fetched 2026-11-16 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.json](.eslintrc.json)
- [gdbgui/__init__.py](gdbgui/__init__.py)
- [gdbgui/static/css/gdbgui.css](gdbgui/static/css/gdbgui.css)
- [package.json](package.json)
- [webpack.config.js](webpack.config.js)
- [yarn.lock](yarn.lock)

</details>



This document describes the architecture and design of gdbgui's browser-based user interface. The frontend is a React-based single-page application (SPA) that provides a graphical interface to GDB, communicating with the Python backend via WebSockets.

## Overview

gdbgui's frontend is built using React, TypeScript, and the Socket.IO library. It leverages `statorgfc` for centralized state management and `xterm.js` for terminal emulation.

### Frontend Technology Stack

```mermaid
graph TD
    subgraph "Frontend_Stack [package.json]"
        React["React v16.8+"] --> TS["TypeScript v3.3+"]
        React --> SocketIO["socket.io-client v4.1"]
        React --> StateMgmt["statorgfc v0.1.6"]
        React --> Styling["Tailwind CSS & Custom CSS"]
        React --> XTerm["xterm.js v4.8.0"]
    end
    
    SocketIO -.-> |"WebSockets"| Backend["Python Backend"]
    TS --> |"Compiled by"| Webpack["Webpack v4.19.0"]
```

Sources: [package.json:12-22](), [package.json:43-44](), [webpack.config.js:1-39]()

## Component Architecture

The UI is composed of modular React components. The layout is managed by a main application shell that houses various functional panels.

For details on specific components like the source viewer or variable trees, see [UI Components](#3.1).

### Component Hierarchy and State Connection

Components subscribe to the global store to react to debugger events (e.g., hitting a breakpoint).

```mermaid
graph TD
    subgraph "Component_Tree"
        App["App (gdbgui.tsx)"] --> TopBar["TopBar.tsx"]
        App --> Main["Main Layout"]
        
        TopBar --> Controls["ControlButtons.tsx"]
        TopBar --> Loader["BinaryLoader.tsx"]
        
        Main --> Source["SourceCode.tsx"]
        Main --> Side["Sidebar Panels"]
        
        Side --> Vars["Locals/Expressions"]
        Side --> BPs["Breakpoints.tsx"]
    end

    subgraph "Data_Flow"
        Store["statorgfc Store"] -.-> |"connectComponentState"| Controls
        Store -.-> |"connectComponentState"| TopBar
        GdbApi["GdbApi.ts"] --> |"Emit Socket Event"| Socket["Socket.IO"]
    end
```

Sources: [gdbgui/src/js/TopBar.tsx:180-194](), [package.json:17](), [webpack.config.js:5-8]()

## State Management

gdbgui uses `statorgfc` to maintain a single source of truth. The initial state structure is defined in `InitialStoreData.ts`, covering everything from GDB versioning to the current execution line.

- **Environment State**: GDB version, `reverse_supported` status.
- **Debug State**: `source_code_state`, `breakpoints`, `stack`, `threads`.
- **UI State**: `show_filesystem`, `waiting_for_response`.

For details on the JavaScript architecture and state transitions, see [JavaScript Architecture](#3.3).

Sources: [gdbgui/src/js/InitialStoreData.ts:1-153](), [gdbgui/src/js/TopBar.tsx:180-194]()

## Styling and Visuals

Styling is a hybrid of **Tailwind CSS** and custom CSS rules defined in `gdbgui.css`. The application uses specific color coding for debugger states, such as blue for active breakpoints and orange for conditional ones.

- **Tailwind Integration**: Used for layout and utility classes.
- **Custom CSS**: Handles complex UI elements like the assembly view, variable trees, and the "paused on line" highlight.

For details on CSS organization and theme variables, see [CSS and Styling](#3.2).

### Styling Definitions
| Feature | CSS Class / Selector | Source |
| --- | --- | --- |
| Active Breakpoint | `.line_num.breakpoint` | [gdbgui/static/css/gdbgui.css:162-170]() |
| Conditional BP | `.line_num.conditional_breakpoint` | [gdbgui/static/css/gdbgui.css:174-177]() |
| GDB Input | `#gdb_command_input` | [gdbgui/static/css/gdbgui.css:272-286]() |
| Syntax Highlighting | `.wsp` (whitespace preserve) | [gdbgui/static/css/gdbgui.css:216-218]() |

Sources: [gdbgui/static/css/gdbgui.css:1-300](), [package.json:40]()

## Build System

The frontend is bundled using **Webpack**. It supports two main entry points: the primary debugger interface and the multi-session dashboard.

- **Entry Points**: `gdbgui/src/js/gdbgui.tsx` and `gdbgui/src/js/dashboard.tsx`.
- **Loaders**: `ts-loader` for TypeScript/JSX and `postcss-loader` for Tailwind/CSS.
- **Output**: Bundles are emitted to `gdbgui/static/js/`.

Sources: [webpack.config.js:5-12](), [webpack.config.js:13-34](), [package.json:6-8]()

## Child Pages

- [UI Components](#3.1) — Detailed breakdown of React components including the SourceCode viewer, Breakpoints panel, and Terminal integration.
- [CSS and Styling](#3.2) — Deep dive into Tailwind integration, custom CSS rules, and visual state indicators.
- [JavaScript Architecture](#3.3) — Technical details on the `statorgfc` store, WebSocket event loop, and GDB API client.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo geohot/qira · page 3 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/client/compatibility/base.js](web/client/compatibility/base.js)
- [web/client/compatibility/bignum.js](web/client/compatibility/bignum.js)
- [web/client/compatibility/early.js](web/client/compatibility/early.js)
- [web/client/controls.js](web/client/controls.js)
- [web/client/haddrline.js](web/client/haddrline.js)
- [web/client/idump.js](web/client/idump.js)
- [web/client/regmem.js](web/client/regmem.js)
- [web/client/strace.js](web/client/strace.js)
- [web/client/ui.js](web/client/ui.js)
- [web/client/vtimeline.js](web/client/vtimeline.js)
- [web/index.html](web/index.html)
- [web/qira_layout.css](web/qira_layout.css)
- [web/qira_types.css](web/qira_types.css)

</details>



This document provides a comprehensive overview of QIRA's web-based user interface, explaining its components, layout, and interaction patterns. This page focuses on the frontend implementation and how users interact with the system. For information about the web server that powers this interface, see [Web Server](#2.3).

## UI Architecture Overview

QIRA's interface is a web application built using a panel-based layout system. The interface connects to the backend via WebSockets, enabling real-time updates as users navigate through program traces.

```mermaid
flowchart TB
    subgraph "QIRA UI Components"
        Timeline["Timeline Panel"]
        Controls["Control Panel"]
        IDump["Instruction Dump"]
        RegView["Register View"]
        MemView["Memory View"]
        STrace["Syscall Trace"]
        StaticViews["Static Analysis Views"]
    end
    
    WebSocket["WebSocket Connection"]
    Backend["QIRA Backend"]
    
    Timeline -- "Navigation" --> Controls
    Controls -- "Update views" --> IDump
    Controls -- "Update views" --> RegView
    Controls -- "Update views" --> MemView
    Controls -- "Update views" --> STrace
    
    Timeline --> WebSocket
    Controls --> WebSocket
    WebSocket <--> Backend
    Backend --> WebSocket
    WebSocket --> IDump
    WebSocket --> RegView
    WebSocket --> MemView
    WebSocket --> STrace
    WebSocket --> StaticViews
```

Sources: [web/client/ui.js:1-127](), [web/index.html:1-69]()

## Panel Layout System

QIRA's UI is organized using a panel-based layout system (wcDocker) that divides the interface into distinct functional areas. Panels are arranged in a specific layout and can be resized, though most panels are configured to be non-movable and non-closeable to maintain a consistent interface.

```mermaid
flowchart TD
    subgraph "Panel Layout"
        direction LR
        Timeline["Timeline<br>Panel"]
        
        subgraph "Main Area"
            direction TB
            Control["Control Panel"]
            IDump["Instruction Dump Panel"]
            Dynamic["Dynamic Panel<br>(Registers & Changes)"]
            
            subgraph "Lower Panels"
                direction LR
                Memory["Memory Panel<br>(Hex Dump)"]
                Strace["System Call<br>Trace Panel"]
            end
            
            Control --> IDump
            IDump --> Dynamic
            Dynamic --> Lower Panels
        end
        
        subgraph "Static Analysis" 
            direction TB
            CFG["Control Flow Graph"]
            Tags["Tags Panel"]
            
            CFG --> Tags
        end
        
        Timeline --- Main Area
        Main Area --- Static Analysis
    end
```

The UI initialization process is as follows:
1. Register panel types with the layout manager
2. Create panel instances
3. Arrange panels in the predefined layout
4. Configure panel properties (non-closeable, non-moveable)
5. Load additional scripts when UI is ready

Sources: [web/client/ui.js:7-126](), [web/index.html:34-67]()

## Core UI Components

### Timeline Panel

The vertical timeline is a key navigation element displaying the program's execution history. It represents each change in the program's state and allows users to navigate through the trace by clicking on specific points.

Key features:
- Visual representation of program execution
- Flags marking important events (instruction execution, memory reads/writes)
- Support for multiple execution forks
- Zoom functionality to focus on specific ranges
- Background analysis visualization

The timeline's implementation includes:
- Flag rendering for different event types (bounds, changes, instructions, memory access)
- Mouse-based navigation including click, drag to zoom, and scrolling
- Support for fork visualization and management

Sources: [web/client/vtimeline.js:1-381](), [web/qira_types.css:79-97]()

### Control Panel

The control panel provides input fields for direct navigation and displays the current state:

| Control | Purpose | Color | Associated Address Type |
|---------|---------|-------|-------------------------|
| CLNUM | Change list number | Blue | - |
| FORKNUM | Fork number | Gray | - |
| IADDR | Instruction address | Red | Code address |
| DADDR | Data address | Yellow | Memory address |

These controls update in response to navigation actions, and can be directly edited to jump to specific states or addresses.

Sources: [web/client/controls.js:34-62](), [web/qira_types.css:53-77]()

### Instruction Dump Panel

The instruction dump panel displays the executed instructions around the current change list number (clnum). It highlights the current instruction and provides context by showing preceding and following instructions.

Features:
- Displays instruction addresses, opcodes, and operands
- Highlights the current instruction
- Shows comments and names for instructions
- Provides depth indication for control flow
- Supports navigation via clicking and scrolling

Sources: [web/client/idump.js:1-68](), [web/qira_types.css:135-158]()

### Register and Memory Views

#### Register View
Displays the current state of registers with color-coding for each register. Clicking on register values navigates to the corresponding memory or instruction address.

#### Memory View (Hex Dump)
Shows memory contents in a traditional hex editor format with:
- Address column
- Hex representation of bytes
- ASCII representation
- Color-coding for different memory types (instructions, data)
- Flags indicating register references to memory locations

The memory view automatically updates when:
- The current clnum changes
- The memory view address (dview) changes
- The user navigates to a new data address (daddr)

Sources: [web/client/regmem.js:1-178](), [web/qira_types.css:98-124](), [web/qira_types.css:184-208]()

### System Call Trace Panel

Displays system calls executed by the program, providing context for how the program interacts with the operating system. Features include:
- List of system calls with their change list numbers
- Automatic scrolling to show system calls relevant to the current clnum
- Clickable addresses within system call arguments

Sources: [web/client/strace.js:1-78](), [web/qira_types.css:239-247]()

### Horizontal Address Line

A compact visualization of the program's memory layout that shows:
- Segments of memory used by the program
- Color-coding for different memory types (instructions, data, stack, etc.)
- Flags indicating current instruction and data addresses
- Interactive navigation via clicking on memory regions

Sources: [web/client/haddrline.js:1-123](), [web/qira_types.css:1-51]()

## Interaction Model

### WebSocket Communication

The UI maintains a WebSocket connection to the QIRA backend, using an event-based communication pattern:

```mermaid
sequenceDiagram
    participant User
    participant UI as "QIRA UI"
    participant WebSocket
    participant Backend as "QIRA Backend"
    
    User->>UI: Select change number (clnum)
    UI->>WebSocket: emit('getregisters', forknum, clnum)
    WebSocket->>Backend: Request register state
    Backend->>WebSocket: Return register data
    WebSocket->>UI: on('registers', registerData)
    UI->>User: Update register display
    
    User->>UI: Select instruction address
    UI->>WebSocket: emit('navigateiaddr', iaddr)
    UI->>WebSocket: emit('getchanges', params)
    WebSocket->>Backend: Request instruction data
    Backend->>WebSocket: Return instruction changes
    WebSocket->>UI: on('changes', changesData)
    UI->>UI: Update timeline flags
    UI->>User: Update display
    
    User->>UI: Select memory address
    UI->>WebSocket: emit('getmemory', params)
    WebSocket->>Backend: Request memory data
    Backend->>WebSocket: Return memory contents
    WebSocket->>UI: on('memory', memoryData)
    UI->>User: Update memory display
```

Key WebSocket events include:
- `getregisters` - Request register state for a specific clnum
- `getmemory` - Request memory contents at a specific address
- `getinstructions` - Request instructions around a specific clnum
- `getchanges` - Request timeline flags for instruction or data addresses
- `navigateiaddr` - Navigate to a specific instruction address

Sources: [web/client/regmem.js:108-125](), [web/client/idump.js:50-68](), [web/client/vtimeline.js:324-341]()

### Navigation and State Management

QIRA uses client-side session variables to maintain state across UI components. Key state variables include:

| Session Variable | Purpose |
|------------------|---------|
| clnum | Current change list number |
| forknum | Current execution fork |
| iaddr | Current instruction address |
| daddr | Current data address |
| dview | Current memory view address |
| cview | Current timeline view range |
| max_clnum | Maximum change list number for each fork |
| pmaps | Memory page mapping information |

The UI employs reactive dependencies (Deps.autorun) to ensure components update when these state variables change.

Sources: [web/client/compatibility/base.js:1-153](), [web/client/controls.js:14-37]()

### Keyboard Shortcuts

QIRA provides extensive keyboard shortcuts for efficient navigation:

| Key | Function |
|-----|----------|
| Space | Toggle flat view mode |
| ↑/↓ | Navigate changes (previous/next clnum) |
| ←/→ | Navigate between forks |
| j/k | Jump to next/previous flag |
| z | Zoom out to show full trace |
| g | Go to specific address or change number |
| n | Rename address or instruction |
| p | Mark current address as function |
| c | Mark current address as code |
| a | Mark current address as string |
| d | Mark current address as data |
| u | Mark current address as undefined |
| m | Jump to end of current function |
| , | Jump to start of current function |
| Esc | Go back in navigation history |
| Shift+C | Clear all forks |

Sources: [web/client/controls.js:127-245]()

### Mouse Interactions

Mouse interactions enhance navigation through the trace:

| Component | Interaction | Action |
|-----------|-------------|--------|
| Timeline | Click | Navigate to clnum |
| Timeline | Drag | Zoom to selected range |
| Timeline | Mouse wheel | Scroll timeline |
| Timeline | Right-click | Delete fork |
| Instruction dump | Click on clnum | Navigate to that change |
| Instruction dump | Mouse wheel | Navigate changes |
| Data/Instructions | Click | Select address |
| Data/Instructions | Double-click | Navigate to address |
| Memory view | Mouse wheel | Scroll memory view |
| Strace | Mouse wheel | Scroll through system calls |
| Address line | Click | View memory at address |
| Address line | Right-click | View instruction at address |

Sources: [web/client/controls.js:248-325](), [web/client/vtimeline.js:65-119](), [web/client/regmem.js:31-39]()

## Visual Indicators and Color Coding

QIRA uses consistent color coding and visual cues to help users understand the program state:

| Element | Color | Meaning |
|---------|-------|---------|
| CLNUM | Blue | Change list number |
| IADDR | Red | Instruction address |
| DADDR | Yellow | Data address |
| Register values | Unique color per register | Register identification |
| Timeline flags - Green | Green | Bounds of execution |
| Timeline flags - Blue | Blue | Current change |
| Timeline flags - Red | Red | Instruction address execution |
| Timeline flags - Yellow | Yellow | Memory write access |
| Timeline flags - Gold | Gold | Memory read access |
| Memory - Red background | Red | Code/instruction memory |
| Memory - Yellow background | Yellow | Writable memory |
| Memory - Dark yellow | Dark yellow | Read-only memory |

The interface also uses flags and highlights across components to show relationships:
- Register flags in memory view indicate which registers point to memory locations
- Highlighting connects related elements across panels
- Timeline flags mark significant events related to the current view

Sources: [web/qira_types.css:24-30](), [web/qira_types.css:98-124](), [web/qira_types.css:170-208](), [web/client/vtimeline.js:199-206]()

## Implementation Details

### Panel Registration and Layout

The UI is initialized in `ui.js` using the wcDocker library. Each panel type is registered with a creation callback that configures its content and behavior. The panels are then added to the layout in a specific arrangement.

Panels registration flow:
1. Timeline panel (left side)
2. Control panel (right of timeline)
3. Control Flow panel (if static analysis is available)
4. Tags panel (below Control Flow)
5. Instruction dump panel (below Control panel)
6. Dynamic panel (below Instruction dump)
7. Memory panel (below Dynamic panel)
8. Strace panel (below Dynamic panel)

After creation, all panels are configured to be non-movable and non-closeable to maintain a consistent layout.

Sources: [web/client/ui.js:7-126]()

### State Synchronization

QIRA's UI maintains synchronization between components through:
1. Session variables (reactive data source)
2. Reactive computations (Deps.autorun)
3. WebSocket events for backend data

This ensures that when state changes (like selecting a new clnum), all affected components update appropriately.

Sources: [web/client/compatibility/base.js:37-44](), [web/client/controls.js:14-37](), [web/client/regmem.js:108-125]()

### History Management

QIRA implements browser history integration to support navigation:
1. State changes are pushed to browser history
2. Back/forward navigation restores previous states
3. History entries include views, addresses, and change numbers

This allows users to use browser back/forward buttons to navigate through their analysis session.

Sources: [web/client/compatibility/base.js:4-36]()

---


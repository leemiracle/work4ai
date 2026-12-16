<!-- source: DeepWiki mcp.deepwiki.com · repo ret2jazzy/disasm.pro · page 5 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/index.py](app/index.py)
- [app/index/index.html](app/index/index.html)

</details>



This document provides an overview of disasm.pro's web-based user interface, which presents a dual-pane editor layout for real-time assembly and disassembly operations. The interface is implemented as a single-page application served from [app/index/index.html:1-77]() and consists of three primary regions: a header with configuration controls, a split-pane editor area, and a footer for status messages. For detailed information about specific UI subsystems, see [Main Interface Layout](#5.1), [Code Editors](#5.2), and [Styling System](#5.3).

## Interface Overview

The user interface is served by a Flask route handler at [app/index.py:4-6]() which returns the static HTML file. The entire application runs client-side after initial load, communicating with the backend through WebSocket events rather than traditional HTTP requests.

The interface layout follows a vertical stack pattern:

| Region | Purpose | HTML Elements |
|--------|---------|---------------|
| Header | Architecture configuration controls | `ARCH`, `MODE`, `ENDIAN`, `OFFSET`, `VIEW` dropdowns |
| Content | Dual code editor panes | `asm_editor`, `machine_editor` divs |
| Footer | Status and error message display | `msg-box` div |

### HTML Document Structure

The following diagram shows the complete HTML element hierarchy with actual IDs and classes as they appear in the codebase:

```mermaid
graph TB
    HTML["&lt;html&gt;"]
    HEAD["&lt;head&gt;"]
    BODY["&lt;body&gt;"]
    
    HTML --> HEAD
    HTML --> BODY
    
    HEAD --> TITLE["&lt;title&gt;<br/>disasm.pro | Online Assembler and Disassembler"]
    HEAD --> CSS1["&lt;link&gt; static/css/libs/w3.css"]
    HEAD --> CSS2["&lt;link&gt; static/css/dark.css"]
    HEAD --> CSS3["&lt;link&gt; static/css/beanstalk.css"]
    HEAD --> CSS4["&lt;link&gt; static/css/index.css"]
    HEAD --> ACEJS["&lt;script&gt; ace.js"]
    HEAD --> EDDJS["&lt;script&gt; easydropdown.js"]
    HEAD --> SIOJS["&lt;script&gt; socket.io.js"]
    
    BODY --> MAINDIV["&lt;div&gt; (main container)"]
    
    MAINDIV --> HEADERCONT["&lt;div class='headercontainer'&gt;"]
    MAINDIV --> CONTENTDIV["&lt;div&gt; (content)"]
    MAINDIV --> BOTTOMCONT["&lt;div class='bottomcontainer'&gt;"]
    MAINDIV --> JS1["&lt;script&gt; constants.js"]
    MAINDIV --> JS2["&lt;script&gt; index.js"]
    MAINDIV --> JS3["&lt;script&gt; assemble.js"]
    MAINDIV --> JS4["&lt;script&gt; disassemble.js"]
    
    HEADERCONT --> ARCHSEL["&lt;select id='ARCH'&gt;"]
    HEADERCONT --> MODESEL["&lt;select id='MODE'&gt;"]
    HEADERCONT --> ENDSEL["&lt;select id='ENDIAN'&gt;"]
    HEADERCONT --> OFFSETIN["&lt;input id='OFFSET'&gt;"]
    HEADERCONT --> VIEWSEL["&lt;select id='VIEW'&gt;"]
    
    CONTENTDIV --> ROW["&lt;div class='w3-row-padding'&gt;"]
    ROW --> COL1["&lt;div class='w3-col' style='width:50%'&gt;"]
    ROW --> COL2["&lt;div class='w3-col' style='width:50%'&gt;"]
    
    COL1 --> ASMED["&lt;div id='asm_editor' class='editor w3-card'&gt;"]
    COL2 --> MACHED["&lt;div id='machine_editor' class='editor w3-card'&gt;"]
    
    BOTTOMCONT --> FILLER["&lt;div id='filler'&gt;"]
    BOTTOMCONT --> MSGBOX["&lt;div id='msg-box' class='w3-code errorbox'&gt;"]
```

**Sources:** [app/index/index.html:1-77]()

### Component Interaction Flow

The following diagram illustrates how user interactions with UI components trigger JavaScript handlers and WebSocket communications:

```mermaid
graph TB
    subgraph "Configuration Controls"
        ARCH_DD["#ARCH dropdown<br/>(select element)"]
        MODE_DD["#MODE dropdown<br/>(select element)"]
        ENDIAN_DD["#ENDIAN dropdown<br/>(select element)"]
        OFFSET_IN["#OFFSET input<br/>(text input)"]
        VIEW_DD["#VIEW dropdown<br/>(select element)"]
    end
    
    subgraph "Editor Components"
        ASM_ED["#asm_editor<br/>(Ace Editor instance)"]
        MACH_ED["#machine_editor<br/>(Ace Editor instance)"]
    end
    
    subgraph "Status Display"
        MSG_BOX["#msg-box<br/>(status/error div)"]
    end
    
    subgraph "JavaScript Handlers"
        INDEX_JS["index.js<br/>main controller"]
        ASM_JS["assemble.js<br/>assembly handler"]
        DISASM_JS["disassemble.js<br/>disassembly handler"]
    end
    
    subgraph "WebSocket Layer"
        SOCKET["SocketIO connection<br/>(ninja_socketio)"]
    end
    
    ARCH_DD -.->|"change event"| INDEX_JS
    MODE_DD -.->|"change event"| INDEX_JS
    ENDIAN_DD -.->|"change event"| INDEX_JS
    OFFSET_IN -.->|"change event"| INDEX_JS
    VIEW_DD -.->|"change event"| INDEX_JS
    
    ASM_ED -.->|"change event"| ASM_JS
    MACH_ED -.->|"change event"| DISASM_JS
    
    INDEX_JS -->|"emit('update_settings')"| SOCKET
    ASM_JS -->|"emit('assemble')"| SOCKET
    DISASM_JS -->|"emit('disassemble')"| SOCKET
    
    SOCKET -.->|"on('assembled')"| ASM_JS
    SOCKET -.->|"on('disassembled')"| DISASM_JS
    SOCKET -.->|"on('error')"| INDEX_JS
    
    ASM_JS -->|"update value"| MACH_ED
    DISASM_JS -->|"update value"| ASM_ED
    
    INDEX_JS -->|"display message"| MSG_BOX
    ASM_JS -->|"display error"| MSG_BOX
    DISASM_JS -->|"display error"| MSG_BOX
```

**Sources:** [app/index/index.html:18-46](), [app/index/index.html:52-56](), [app/index/index.html:63-65]()

## Configuration Controls

The header region contains five interactive controls for configuring assembly/disassembly operations:

### Architecture Selector

The `ARCH` dropdown [app/index/index.html:18-25]() allows selection between six CPU architectures:

- `ARCH_X86` - x86 architecture
- `ARCH_ARM` - 32-bit ARM
- `ARCH_ARM64` - 64-bit ARM (AArch64)
- `ARCH_MIPS` - MIPS architecture
- `ARCH_PPC` - PowerPC architecture
- `ARCH_SPARC` - SPARC architecture

### Mode Selector

The `MODE` dropdown [app/index/index.html:28-29]() is dynamically populated based on the selected architecture. Its options are generated by JavaScript code that queries architecture-specific modes from `constants.js`.

### Endianness Selector

The `ENDIAN` dropdown [app/index/index.html:32-33]() controls byte order interpretation, offering little-endian and big-endian options. Available options depend on the selected architecture.

### Base Address Input

The `OFFSET` input field [app/index/index.html:38]() accepts a hexadecimal base address (default `0x0`) used for calculating instruction addresses during assembly and disassembly operations.

### View Format Selector

The `VIEW` dropdown [app/index/index.html:42-45]() controls the display format of machine code:

| Value | Label | Description |
|-------|-------|-------------|
| `1` | Prettified | Formatted hex bytes with spacing and newlines |
| `2` | Raw String | Continuous hex string without formatting |

**Sources:** [app/index/index.html:16-47]()

## Editor Panes

The content region uses W3.CSS grid classes to create a 50/50 split-pane layout [app/index/index.html:50-57]():

### Assembly Editor

The `asm_editor` div [app/index/index.html:52]() hosts an Ace Editor instance for entering assembly language instructions. This editor triggers assembly operations when its content changes.

### Machine Code Editor

The `machine_editor` div [app/index/index.html:55]() hosts an Ace Editor instance for displaying or entering machine code in hexadecimal format. This editor triggers disassembly operations when its content changes.

Both editors use the CSS classes `editor` and `w3-card` for consistent styling and visual depth effects.

**Sources:** [app/index/index.html:50-57]()

## Status Display

The footer region contains the `msg-box` div [app/index/index.html:63-65]() with classes `w3-code` and `errorbox`. This component displays:

- Initialization status messages
- Assembly/disassembly operation results
- Error messages from backend operations
- WebSocket connection status

The initial content "Initializing..." is displayed until the JavaScript application completes its setup sequence.

**Sources:** [app/index/index.html:60-66]()

## Asset Dependencies

The interface relies on the following external libraries and stylesheets:

### CSS Dependencies

```mermaid
graph LR
    HTML["index.html"]
    
    HTML --> W3CSS["static/css/libs/w3.css<br/>(W3.CSS framework)"]
    HTML --> DARK["static/css/dark.css<br/>(dark theme)"]
    HTML --> BEAN["static/css/beanstalk.css<br/>(custom styles)"]
    HTML --> INDEX["static/css/index.css<br/>(page-specific styles)"]
```

### JavaScript Dependencies

```mermaid
graph LR
    HTML["index.html"]
    
    HTML --> ACE["static/js/libs/ace/src-min-noconflict/ace.js<br/>(Ace Editor library)"]
    HTML --> EDD["static/js/libs/easydropdown/easydropdown.js<br/>(dropdown UI component)"]
    HTML --> SIO["https://cdnjs.cloudflare.com/.../socket.io.js<br/>(Socket.IO client)"]
    HTML --> CONST["static/js/constants.js<br/>(architecture constants)"]
    HTML --> IDX["static/js/index.js<br/>(main controller)"]
    HTML --> ASM["static/js/assemble.js<br/>(assembly handler)"]
    HTML --> DISASM["static/js/disassemble.js<br/>(disassembly handler)"]
```

**Sources:** [app/index/index.html:5-12](), [app/index/index.html:71-74]()

## Initialization Sequence

When the page loads, the following initialization sequence occurs:

1. Browser parses HTML and loads CSS stylesheets synchronously
2. Ace Editor library loads asynchronously (async defer attributes) [app/index/index.html:10]()
3. EasyDropdown and Socket.IO libraries load
4. Application JavaScript files execute in order:
   - `constants.js` defines architecture configuration data
   - `index.js` initializes editors, establishes WebSocket connection, and sets up event handlers
   - `assemble.js` and `disassemble.js` register their respective event listeners
5. Initial "Initializing..." message displays in `msg-box` [app/index/index.html:64]()
6. WebSocket connection established, triggering settings synchronization
7. Application ready for user interaction

**Sources:** [app/index/index.html:10-12](), [app/index/index.html:71-74]()

---


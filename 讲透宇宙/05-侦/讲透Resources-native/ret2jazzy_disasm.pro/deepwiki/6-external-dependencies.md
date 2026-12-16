<!-- source: DeepWiki mcp.deepwiki.com · repo ret2jazzy/disasm.pro · page 6 External Dependencies · fetched 2026-11-16 -->

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



This document provides an overview of the external libraries and frameworks that disasm.pro depends on to function. These dependencies are categorized into three groups: core assembly/disassembly engines, backend web framework components, and frontend UI libraries.

For detailed information about specific dependencies:
- Keystone assembly engine integration: see [Keystone Assembly Engine](#6.1)
- Capstone disassembly engine integration: see [Capstone Disassembly Engine](#6.2)  
- Ace Editor frontend integration: see [Ace Editor Integration](#6.3)

For how these dependencies are managed in the project structure: see [Configuration and Version Control](#7.2)

---

## Overview

The disasm.pro application relies on several critical external libraries to provide its core functionality. These dependencies can be categorized into three functional groups:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Assembly/Disassembly Engines** | Keystone, Capstone | Core functionality for assembling and disassembling machine code across multiple architectures |
| **Backend Framework** | Flask, Flask-SocketIO, Flask-Session | Web server, real-time communication, and session management |
| **Frontend Libraries** | Ace Editor, W3.CSS, EasyDropdown | Code editing interface, styling framework, and UI components |

Sources: [README.md:1-63]()

---

## Dependency Architecture

The following diagram shows the complete dependency structure and how components interact with each other:

```mermaid
graph TB
    subgraph Application["Application Layer"]
        NinjaPy["ninja.py<br/>Entry Point"]
        AppInit["app/__init__.py<br/>Flask Application"]
    end
    
    subgraph CoreEngines["Core Assembly/Disassembly Engines"]
        Keystone["Keystone<br/>(Custom Fork)<br/>Git Submodule"]
        Capstone["Capstone<br/>(Standard Library)<br/>pip install"]
    end
    
    subgraph BackendFramework["Backend Framework"]
        Flask["Flask<br/>Web Framework"]
        FlaskSocketIO["Flask-SocketIO<br/>WebSocket Support"]
        FlaskSession["Flask-Session<br/>Session Management"]
    end
    
    subgraph FrontendLibs["Frontend Libraries"]
        AceEditor["Ace Editor<br/>Code Editor"]
        W3CSS["W3.CSS<br/>CSS Framework"]
        EasyDropdown["EasyDropdown<br/>Dropdown UI"]
        DarkCSS["dark.css<br/>Dark Theme"]
    end
    
    subgraph BackendModules["Backend Python Modules"]
        Assemble["app/assemble.py"]
        Disassemble["app/disassemble.py"]
        Constants["app/constants.py"]
    end
    
    subgraph FrontendModules["Frontend JavaScript Modules"]
        IndexJS["static/js/index.js"]
        AssembleJS["static/js/assemble.js"]
        DisassembleJS["static/js/disassemble.js"]
    end
    
    NinjaPy --> AppInit
    AppInit --> Flask
    AppInit --> FlaskSocketIO
    AppInit --> FlaskSession
    
    Assemble --> Keystone
    Disassemble --> Capstone
    
    AppInit --> Assemble
    AppInit --> Disassemble
    AppInit --> Constants
    
    IndexJS --> AceEditor
    IndexJS --> EasyDropdown
    
    AppInit --> W3CSS
    AppInit --> DarkCSS
    
    IndexJS --> AssembleJS
    IndexJS --> DisassembleJS
```

Sources: [README.md:20-58](), [.gitmodules:1-4]()

---

## Core Assembly and Disassembly Engines

### Keystone Engine

**Purpose**: Multi-architecture assembler that converts assembly code to machine code  
**Integration Type**: Git submodule (custom fork)  
**Repository**: `https://github.com/ret2got/keystone`  

The Keystone engine is maintained as a **custom fork** rather than using the standard library. This fork includes modifications to support line-to-line correlation between assembly instructions and machine code output, which is a key feature of disasm.pro.

**Installation Requirements**:
1. Clone repository with recursive submodules
2. Build from source using CMake
3. Install Python3 bindings separately

**Module Location**: `keystone/` (git submodule)

Sources: [.gitmodules:1-4](), [README.md:4-5](), [README.md:24-46]()

### Capstone Engine

**Purpose**: Multi-architecture disassembler that converts machine code to assembly instructions  
**Integration Type**: Standard Python library (installed via pip)  

The Capstone engine is used without modification and is installed as a standard Python dependency. It provides the inverse operation of Keystone, converting binary machine code back into human-readable assembly.

**Installation**: Installed via `requirements.txt`

Sources: [README.md:5]()

---

## Backend Framework Dependencies

The backend is built on Flask and related extensions:

| Dependency | Role | Used By |
|------------|------|---------|
| `Flask` | Core web framework | `app/__init__.py`, `ninja.py` |
| `Flask-SocketIO` | WebSocket support for real-time communication | `app/__init__.py`, all event handlers |
| `Flask-Session` | Server-side session management | `app/__init__.py`, `app/settings.py` |

The Flask framework provides:
- HTTP request routing
- Template rendering for `index.html`
- Session management for user settings
- Integration with SocketIO for bidirectional communication

These dependencies enable the real-time, stateful nature of the application where assembly and disassembly operations occur instantly as users type.

Sources: [README.md:50-52]()

---

## Frontend UI Libraries

### Ace Editor

**Purpose**: Embeddable code editor with syntax highlighting  
**Integration**: Loaded from CDN or local files  

Ace Editor provides the dual-editor interface for assembly and machine code. It supports:
- Syntax highlighting for assembly and hexadecimal
- Change event detection for real-time updates
- Customizable themes (dark theme used)
- Multiple language modes

**Editor Instances**:
- `asm_editor`: Assembly code editor
- `machine_editor`: Machine code (hexadecimal) editor

Sources: Context from diagrams

### W3.CSS Framework

**Purpose**: CSS framework for responsive layout  
**Integration**: Included as static asset  

W3.CSS provides the base styling and responsive grid layout for the interface, including:
- Container and layout classes
- Dropdown styling
- Button components
- Responsive breakpoints

Sources: Context from diagrams

### EasyDropdown

**Purpose**: Enhanced dropdown UI component  
**Integration**: JavaScript library for custom dropdowns  

EasyDropdown enhances the architecture, mode, and endianness selection dropdowns with improved styling and behavior consistent with the dark theme.

Sources: Context from diagrams

---

## Dependency Management

### Version Control Structure

```mermaid
graph LR
    MainRepo["disasm.pro<br/>Main Repository"]
    KeystoneSubmodule["keystone/<br/>Git Submodule<br/>Custom Fork"]
    KeystoneUpstream["ret2got/keystone<br/>Fork Repository"]
    
    MainRepo -->|"references via<br/>.gitmodules"| KeystoneSubmodule
    KeystoneSubmodule -->|"tracks"| KeystoneUpstream
```

The `.gitmodules` file defines the Keystone submodule:

```
[submodule "keystone"]
    path = keystone
    url = https://github.com/ret2got/keystone
```

Sources: [.gitmodules:1-4]()

### Installation Sequence

The dependencies must be installed in a specific order due to interdependencies:

```mermaid
graph TD
    Step1["1. Clone Repository<br/>git clone --recursive"]
    Step2["2. Build Keystone<br/>cd keystone/build<br/>../make-share.sh"]
    Step3["3. Install Keystone Library<br/>sudo make install"]
    Step4["4. Install Keystone Python Bindings<br/>cd bindings/python<br/>sudo make install3"]
    Step5["5. Install Python Dependencies<br/>pip3 install -r requirements.txt"]
    Step6["6. Run Application<br/>python3 ninja.py"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
```

**Critical Order Requirements**:
- Keystone must be built before Python dependencies because the library must exist in the system
- Keystone Python bindings require the C library to be installed first
- Other Python dependencies (Flask, Capstone) can be installed afterward via pip

Sources: [README.md:20-58]()

---

## Dependency-to-Module Mapping

The following table shows which application modules depend on which external libraries:

| Application Module | External Dependencies | Purpose |
|-------------------|----------------------|---------|
| `app/assemble.py` | Keystone | Assembly operations, instance management |
| `app/disassemble.py` | Capstone | Disassembly operations, instance management |
| `app/constants.py` | Keystone, Capstone | Architecture constants, mode definitions |
| `app/__init__.py` | Flask, Flask-SocketIO, Flask-Session | Application initialization, routing |
| `static/js/index.js` | Ace Editor, EasyDropdown | Editor initialization, UI setup |
| `static/js/assemble.js` | Ace Editor | Assembly editor event handling |
| `static/js/disassemble.js` | Ace Editor | Disassembly editor event handling |
| `templates/index.html` | W3.CSS, dark.css, Ace Editor | Page structure and styling |

Sources: Context from diagrams and architecture analysis

---

## Architecture Support Matrix

The following architectures are supported through Keystone and Capstone:

| Architecture | Keystone Support | Capstone Support | Modes |
|--------------|-----------------|------------------|-------|
| x86/x64 | ✓ | ✓ | 16-bit, 32-bit, 64-bit |
| ARM/ARMv8 | ✓ | ✓ | ARM, Thumb, ARM64 |
| MIPS | ✓ | ✓ | MIPS32, MIPS64 |
| SPARC | ✓ | ✓ | SPARC32 |
| PowerPC | ✓ | ✓ | PPC32, PPC64 |

Both engines must support an architecture for disasm.pro to provide full assemble/disassemble capability for that architecture.

Sources: [README.md:10-16]()

---

## Summary

The external dependencies of disasm.pro are carefully selected to provide:

1. **Core functionality** through Keystone (assembly) and Capstone (disassembly), with a custom Keystone fork enabling line-to-line correlation
2. **Real-time web interface** through Flask and Flask-SocketIO for bidirectional communication
3. **Rich code editing** through Ace Editor with syntax highlighting and theme support
4. **Consistent UI** through W3.CSS and custom styling

The dependency structure requires careful installation order, particularly for the Keystone submodule which must be built from source before other Python dependencies are installed.

Sources: [README.md:1-63](), [.gitmodules:1-4]()

---


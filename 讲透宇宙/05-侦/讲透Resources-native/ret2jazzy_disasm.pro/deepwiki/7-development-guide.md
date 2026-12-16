<!-- source: DeepWiki mcp.deepwiki.com · repo ret2jazzy/disasm.pro · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [app/.gitignore](app/.gitignore)

</details>



This document provides guidance for developers working on the disasm.pro codebase. It covers development environment setup, project organization principles, common development workflows, and contribution guidelines.

For detailed information about the directory structure and file organization, see [Project Structure](#7.1). For configuration files and version control setup, see [Configuration and Version Control](#7.2). For architectural concepts, see [System Architecture](#3).

**Target Audience:** Developers who want to contribute to disasm.pro, extend its functionality, or deploy a modified version.

---

## Development Environment Setup

Setting up a development environment for disasm.pro requires building the forked Keystone submodule and installing multiple dependencies across Python and frontend libraries.

### Prerequisites

The following must be installed on your development system:

| Component | Purpose | Notes |
|-----------|---------|-------|
| Python 3.x | Backend runtime | Flask application requires Python 3 |
| Git | Version control | Submodule support required |
| CMake | Build system | Required for building Keystone |
| GCC/Clang | C/C++ compiler | Required for building Keystone native library |
| pip3 | Python package manager | For installing requirements.txt dependencies |
| sudo access | System installation | Keystone library installs to system paths |

### Development Environment Setup Flow

```mermaid
graph TB
    Start["Developer Machine"]
    
    Clone["git clone --recursive<br/>github.com/ret2jazzy/disasm.pro"]
    
    subgraph "Keystone Build Process"
        NavKeystone["cd keystone"]
        MkdirBuild["mkdir build && cd build"]
        RunMake["../make-share.sh"]
        InstallLib["sudo make install"]
        NavBindings["cd bindings/python"]
        InstallPy["sudo make install3"]
    end
    
    subgraph "Python Dependencies"
        NavRoot["cd back to project root"]
        PipInstall["pip3 install -r requirements.txt"]
    end
    
    subgraph "Verification"
        RunApp["python3 ninja.py"]
        TestBrowser["Open browser to localhost:5000"]
    end
    
    Start --> Clone
    Clone --> NavKeystone
    NavKeystone --> MkdirBuild
    MkdirBuild --> RunMake
    RunMake --> InstallLib
    InstallLib --> NavBindings
    NavBindings --> InstallPy
    InstallPy --> NavRoot
    NavRoot --> PipInstall
    PipInstall --> RunApp
    RunApp --> TestBrowser
```

**Sources:** [README.md:20-58]()

The critical dependency is the Keystone fork located in the `keystone/` submodule. This fork includes modifications for line-to-line assembly correlation, which is not available in the upstream Keystone library. Developers must build this from source rather than using a pre-built package.

### Installation Commands

Clone the repository with submodules:
```bash
git clone https://github.com/ret2jazzy/disasm.pro.git --recursive
cd disasm.pro
```

Build and install the Keystone fork:
```bash
cd keystone
mkdir build && cd build
../make-share.sh
sudo make install
```

Install Keystone Python bindings:
```bash
cd bindings/python
sudo make install3
```

Install Python dependencies:
```bash
cd ../../../  # Return to project root
pip3 install -r requirements.txt
```

Run the development server:
```bash
python3 ninja.py
```

**Sources:** [README.md:22-58]()

---

## Project Organization Principles

The disasm.pro codebase follows a Flask application structure with clear separation between frontend and backend concerns.

### High-Level Module Boundaries

```mermaid
graph TB
    subgraph "Entry Point"
        NinjaPy["ninja.py<br/>Application Entry"]
    end
    
    subgraph "Backend Layer"
        AppInit["app/__init__.py<br/>Flask app initialization"]
        Routes["app/index.py<br/>Route handlers"]
        SocketHandlers["Socket Event Handlers"]
        
        SocketHandlers --> Assemble["app/assemble.py<br/>handle_assemble()"]
        SocketHandlers --> Disasm["app/disassemble.py<br/>handle_disassemble()"]
        SocketHandlers --> Settings["app/settings.py<br/>handle_update_settings()"]
        
        Constants["app/constants.py<br/>keystone_modes, capstone_modes"]
    end
    
    subgraph "Frontend Layer"
        HTML["app/static/index.html<br/>UI structure"]
        MainJS["app/static/js/index.js<br/>Main controller"]
        AsmJS["app/static/js/assemble.js<br/>Assembly handler"]
        DisasmJS["app/static/js/disassemble.js<br/>Disassembly handler"]
        ConstJS["app/static/js/constants.js<br/>KS_ARCH_* definitions"]
        CSS["app/static/css/<br/>Styling"]
    end
    
    subgraph "External Dependencies"
        KeystoneLib["keystone/ submodule<br/>Assembly engine"]
        CapstoneLib["capstone library<br/>Disassembly engine"]
        AceLib["app/static/libs/ace/<br/>Code editor"]
    end
    
    NinjaPy --> AppInit
    AppInit --> Routes
    AppInit --> SocketHandlers
    
    Routes --> HTML
    HTML --> MainJS
    MainJS --> AsmJS
    MainJS --> DisasmJS
    MainJS --> ConstJS
    HTML --> CSS
    HTML --> AceLib
    
    Assemble --> KeystoneLib
    Disasm --> CapstoneLib
    Constants --> KeystoneLib
    Constants --> CapstoneLib
```

**Sources:** Diagram 1 from provided architecture diagrams, [README.md:1-63]()

### Key Development Files by Concern

| Concern | Files | Purpose |
|---------|-------|---------|
| Application Entry | `ninja.py` | Flask application startup and configuration |
| Backend Initialization | `app/__init__.py` | Flask app factory, SocketIO setup, session config |
| HTTP Routes | `app/index.py` | Serves the main HTML interface |
| WebSocket Handlers | `app/assemble.py`, `app/disassemble.py`, `app/settings.py` | Handle real-time assembly/disassembly requests |
| Architecture Config | `app/constants.py` | Server-side architecture/mode/endianness definitions |
| Frontend Controller | `app/static/js/index.js` | Client initialization, settings sync, event routing |
| Assembly Logic | `app/static/js/assemble.js` | Client-side assembly request handling |
| Disassembly Logic | `app/static/js/disassemble.js` | Client-side disassembly request handling |
| Client Constants | `app/static/js/constants.js` | Mirrors server constants on client |
| UI Structure | `app/static/index.html` | HTML layout and editor containers |
| Styling | `app/static/css/dark.css`, `app/static/css/styles.css` | Application styling and theming |

---

## Core Development Workflows

### Adding Support for a New Architecture

To add support for a new CPU architecture (e.g., RISC-V), developers must modify both client and server constant definitions:

1. **Server-side:** Add architecture definition to `app/constants.py`:
   - Add to `keystone_modes` dictionary with appropriate Keystone constants
   - Add to `capstone_modes` dictionary with appropriate Capstone constants
   - Include all relevant modes (e.g., 32-bit, 64-bit) and endianness options

2. **Client-side:** Add matching definition to `app/static/js/constants.js`:
   - Add to `KS_ARCH_*` constant definitions
   - Ensure numeric values match Keystone library constants

3. **UI Configuration:** The dropdown menus in `app/static/index.html` automatically populate from these constants, so no additional frontend changes are typically required.

**Sources:** Diagram 2 from provided architecture diagrams

### Modifying Assembly/Disassembly Logic

```mermaid
graph LR
    subgraph "Assembly Pipeline"
        UserInput["User types in<br/>asm_editor"]
        ClientAsm["assemble.js<br/>handle_assemble()"]
        WSEmit1["socket.emit('assemble')"]
        ServerAsm["app/assemble.py<br/>handle_assemble()"]
        KeystoneCall["keystone_instances[key].asm_new()"]
        Response1["emit('assembled', result)"]
        UpdateUI1["Update machine_editor"]
    end
    
    subgraph "Disassembly Pipeline"
        UserInput2["User types in<br/>machine_editor"]
        ClientDisasm["disassemble.js<br/>handle_disassemble()"]
        WSEmit2["socket.emit('disassemble')"]
        ServerDisasm["app/disassemble.py<br/>handle_disassemble()"]
        CapstoneCall["capstone_instances[key].disasm()"]
        Response2["emit('disassembled', result)"]
        UpdateUI2["Update asm_editor"]
    end
    
    UserInput --> ClientAsm
    ClientAsm --> WSEmit1
    WSEmit1 --> ServerAsm
    ServerAsm --> KeystoneCall
    KeystoneCall --> Response1
    Response1 --> UpdateUI1
    
    UserInput2 --> ClientDisasm
    ClientDisasm --> WSEmit2
    WSEmit2 --> ServerDisasm
    ServerDisasm --> CapstoneCall
    CapstoneCall --> Response2
    Response2 --> UpdateUI2
```

**Sources:** Diagram 3 from provided architecture diagrams

**Client-side modifications:**
- `app/static/js/assemble.js` - Handles editor events and formats assembly code for transmission
- `app/static/js/disassemble.js` - Handles editor events, parses machine code input, formats for transmission

**Server-side modifications:**
- `app/assemble.py` - Processes assembly requests, calls Keystone engine, formats output
- `app/disassemble.py` - Processes disassembly requests, calls Capstone engine, formats output

### Session State Management

The application uses Flask sessions to maintain user settings across WebSocket connections. Settings are stored server-side and synchronized with client-side `localStorage`.

**Server-side session access:**
- Import: `from flask import session`
- Read: `session.get('settings', {})`
- Write: `session['settings'] = {...}`
- Handler: `app/settings.py`

**Client-side local storage:**
- Read: `localStorage.getItem('global_settings')`
- Write: `localStorage.setItem('global_settings', JSON.stringify(settings))`
- Controller: `app/static/js/index.js`

---

## Development Guidelines

### Version Control Practices

The project uses Git with one submodule for the Keystone fork. Developers must be aware of the submodule workflow:

**Initial clone:**
```bash
git clone https://github.com/ret2jazzy/disasm.pro.git --recursive
```

**Updating submodules after pull:**
```bash
git submodule update --init --recursive
```

**Working with the Keystone submodule:**
The `keystone/` directory is a separate Git repository. Changes to the Keystone fork should be committed in that repository first, then the parent repository should be updated to reference the new commit.

**Ignored files:**
- `flask_session/*` - Session storage directory (excluded via `.gitignore`)
- `app/__pycache__/*` - Python bytecode cache (excluded via `app/.gitignore`)

**Sources:** [.gitignore:1-2](), [app/.gitignore:1-2](), [README.md:24-29]()

### Code Style Considerations

The codebase does not include explicit linting or formatting configuration files. Developers should follow these general principles:

**Python code:**
- Follow PEP 8 conventions for Python backend code
- Use descriptive variable names for architecture/mode/endianness configurations
- Handle errors explicitly in WebSocket event handlers

**JavaScript code:**
- Use consistent naming conventions (camelCase for functions/variables)
- Maintain mutex locking pattern in editor change handlers to prevent infinite update loops
- Keep client-side constants synchronized with server-side definitions

**Frontend code:**
- Maintain semantic HTML structure
- Keep CSS organized by component (dark theme, component styles, responsive styles)

---

## Testing and Debugging

### Manual Testing Workflow

The application does not include automated tests. Developers should manually test changes using the following workflow:

1. **Start the development server:**
   ```bash
   python3 ninja.py
   ```

2. **Open browser to `http://localhost:5000`**

3. **Test assembly:** Type assembly code in left editor, verify machine code appears in right editor

4. **Test disassembly:** Type machine code in right editor, verify assembly appears in left editor

5. **Test architecture switching:** Change ARCH/MODE/ENDIAN dropdowns, verify correct output

6. **Check browser console:** Open browser developer tools to see JavaScript errors and WebSocket messages

### Common Debugging Techniques

**Backend debugging:**
- Flask runs in debug mode when started via `ninja.py`
- Add `print()` statements in `app/assemble.py`, `app/disassemble.py`, or `app/settings.py` to trace execution
- Check terminal output for Flask logs and Python exceptions

**Frontend debugging:**
- Open browser developer tools (F12)
- Check Console tab for JavaScript errors
- Check Network tab → WS filter to inspect WebSocket messages
- Use `console.log()` in JavaScript files to trace execution

**Session debugging:**
- Session data is stored in `flask_session/` directory
- Clear sessions by deleting files in this directory
- Settings synchronization issues often relate to session/localStorage mismatch

### Known Issues and Limitations

The README notes:
- Macros are not fully supported in assembly code
- The application may segfault under certain conditions (exact conditions not documented)

When encountering issues, developers should file GitHub issues with:
- Steps to reproduce
- Input code that caused the issue
- Architecture/mode/endianness settings
- Browser console output
- Terminal output from Flask server

**Sources:** [README.md:60-62]()

---

## Contributing Guidelines

### Bug Reports and Issues

The project welcomes bug reports via GitHub Issues. When filing an issue, include:

1. **Environment information:**
   - Operating system
   - Python version
   - Browser and version

2. **Reproduction steps:**
   - Exact input provided (assembly or machine code)
   - Architecture, mode, and endianness settings
   - Actions taken before issue occurred

3. **Expected vs actual behavior:**
   - What you expected to happen
   - What actually happened

4. **Error information:**
   - Browser console output
   - Server terminal output
   - Screenshots if applicable

**Sources:** [README.md:60-62]()

### Development Process

The project is hosted at `https://github.com/ret2jazzy/disasm.pro` (previously `ret2got/disasm.pro`). A live version runs at `https://disasm.pro/`.

**Before submitting changes:**
1. Test locally with multiple architectures
2. Verify both assembly and disassembly workflows
3. Check that settings persist across browser refresh
4. Test in multiple browsers if modifying frontend

**Commit guidelines:**
- Write descriptive commit messages
- If modifying the Keystone submodule, commit those changes separately first
- Update README.md if adding new features or changing installation process

---

## Common Development Tasks

### Adding a New Assembly Directive

To add support for a new assembler directive (e.g., `.word`, `.align`):

1. Modify the Keystone fork in the `keystone/` submodule
2. Rebuild and reinstall Keystone
3. Test with various architectures to ensure compatibility

**Note:** This requires C/C++ development skills and knowledge of the Keystone engine internals.

### Changing Output Format

Machine code output is formatted in two styles: "prettified" (with line numbers and spacing) and "raw" (continuous byte stream).

**Formatting logic:**
- Server-side: `app/assemble.py` generates both formats
- Client-side: `app/static/js/assemble.js` handles format display
- View selection: Controlled by VIEW dropdown in `app/static/index.html`

To modify formatting:
1. Adjust format generation in `app/assemble.py` (Python)
2. Update display logic in `app/static/js/assemble.js` if needed
3. Test with various code sizes and architectures

### Modifying the UI Layout

The main interface layout is defined in `app/static/index.html` with styling in `app/static/css/`.

**Key UI components:**
- Header dropdowns: ARCH, MODE, ENDIAN, OFFSET, VIEW selectors
- Split editor panes: Ace Editor instances for assembly and machine code
- Footer message area: Status and error display

**Styling system:**
- `app/static/css/styles.css` - Base styles and component layout
- `app/static/css/dark.css` - Dark theme colors and styling
- W3.CSS framework - Used for baseline UI components (included via CDN)

To modify layout:
1. Edit HTML structure in `app/static/index.html`
2. Adjust CSS in `app/static/css/dark.css` or `app/static/css/styles.css`
3. Update JavaScript selectors in `app/static/js/index.js` if element IDs change
4. Test responsive behavior at different screen sizes

---

## Summary

This development guide provides the foundation for working with the disasm.pro codebase. Key points for developers:

- **Environment setup requires building the Keystone fork from source** - this is a critical dependency that cannot be skipped
- **Architecture support is defined in parallel** - both client and server constant files must be updated when adding architectures
- **WebSocket communication is central** - all assembly and disassembly operations flow through SocketIO event handlers
- **Session state is split** - server-side Flask sessions store architecture settings, client-side localStorage stores editor contents
- **Testing is manual** - no automated test suite exists; thorough manual testing is required

For specific details about file organization, see [Project Structure](#7.1). For configuration file formats and version control details, see [Configuration and Version Control](#7.2).

**Sources:** [README.md:1-63](), [.gitignore:1-2](), [app/.gitignore:1-2](), all provided architecture diagrams

---


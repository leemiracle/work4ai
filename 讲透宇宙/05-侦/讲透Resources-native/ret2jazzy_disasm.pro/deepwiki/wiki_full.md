# Page: Home

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document introduces **disasm.pro**, a web-based multi-architecture assembler and disassembler with real-time processing capabilities. This page covers the core purpose, capabilities, supported architectures, and primary use cases of the system. For detailed installation instructions, see [Getting Started](#2). For architectural details of how the system works internally, see [System Architecture](#3).

**Sources:** [README.md:1-63]()

---

## What is disasm.pro

disasm.pro is a real-time assembler/disassembler that provides **line-to-line correlation** between assembly instructions and their corresponding machine code bytes. The system operates as a web application, allowing users to type assembly code and instantly see the generated machine code, or input machine code bytes and immediately see the disassembled instructions.

The application serves as a frontend wrapper around two powerful engines:
- **Keystone Engine**: Used for assembly (converting assembly → machine code)
- **Capstone Engine**: Used for disassembly (converting machine code → assembly)

A key differentiator is the use of a forked version of Keystone that enables **line-to-line assembling**, which maintains precise correspondence between each line of assembly source and the resulting bytes.

**Sources:** [README.md:2-5](), [README.md:4-5]()

---

## Core Capabilities

### Assembly and Disassembly Operations

```mermaid
graph LR
    subgraph "User Input"
        AsmCode["Assembly Code<br/>(text)"]
        MachCode["Machine Code<br/>(hex bytes)"]
    end
    
    subgraph "Processing Engines"
        Keystone["Keystone Engine<br/>keystone submodule"]
        Capstone["Capstone Engine<br/>capstone library"]
    end
    
    subgraph "Output"
        MachResult["Machine Code<br/>(hex bytes)"]
        AsmResult["Assembly Code<br/>(text)"]
    end
    
    AsmCode -->|"assemble"| Keystone
    Keystone --> MachResult
    
    MachCode -->|"disassemble"| Capstone
    Capstone --> AsmResult
    
    MachResult -.->|"feedback loop"| MachCode
    AsmResult -.->|"feedback loop"| AsmCode
```

**Diagram: Bidirectional Assembly/Disassembly Flow**

The system provides two primary operations:

1. **Assembly**: Converts human-readable assembly instructions into machine code bytes
   - Input: Assembly code typed into the `asm_editor`
   - Processing: Handled by `assemble.py` using Keystone instances
   - Output: Hex-formatted machine code displayed in `machine_editor`

2. **Disassembly**: Converts machine code bytes into assembly instructions
   - Input: Hex bytes typed into the `machine_editor`
   - Processing: Handled by `disassemble.py` using Capstone instances
   - Output: Assembly instructions displayed in `asm_editor`

Both operations occur in **real-time** through WebSocket communication (`Flask-SocketIO`), providing instant feedback as users type.

**Sources:** [README.md:2](), Diagram 1 from high-level analysis, Diagram 3 from high-level analysis

---

## Supported Architectures

disasm.pro supports five major CPU architecture families with various operational modes:

| Architecture | Bit Widths | Special Modes | Constant Prefix |
|-------------|-----------|---------------|-----------------|
| **x86/x64** | 16-bit, 32-bit, 64-bit | Protected mode, Real mode | `KS_ARCH_X86` |
| **ARM** | 32-bit, 64-bit (ARMv8) | ARM mode, Thumb mode | `KS_ARCH_ARM` / `KS_ARCH_ARM64` |
| **MIPS** | 32-bit, 64-bit | MIPS32, MIPS64 | `KS_ARCH_MIPS` |
| **SPARC** | 32-bit | SPARC V8 | `KS_ARCH_SPARC` |
| **PowerPC** | 32-bit, 64-bit | PPC32, PPC64 | `KS_ARCH_PPC` |

Each architecture can be configured with:
- **Mode**: Determines bit width and instruction set variant
- **Endianness**: Little-endian or Big-endian byte ordering
- **Base Offset**: Starting address for instruction addressing

Architecture constants are defined in both client-side ([app/static/js/constants.js]()) and server-side ([app/constants.py]()) code to ensure synchronization between frontend dropdowns and backend processing.

**Sources:** [README.md:10-16](), Diagram 2 from high-level analysis

---

## Primary Use Cases

### CTF Competition Analysis

The system excels at analyzing small code snippets quickly during Capture The Flag competitions. Key benefits:
- **Rapid iteration**: Real-time feedback eliminates compile-test cycles
- **Multiple architectures**: Switch between target architectures instantly
- **Instruction verification**: Confirm exact byte sequences for exploits

### Shellcode Development

When developing position-independent shellcode:
- **Byte-level visibility**: See exact machine code for each instruction
- **Offset calculation**: Configure base offsets to test addressing modes
- **Null-byte detection**: Identify problematic bytes that break exploits
- **Cross-architecture testing**: Validate shellcode across different platforms

### Reverse Engineering Tasks

For analyzing unknown binary code:
- **Quick disassembly**: Paste hex bytes and get immediate disassembly
- **Instruction reference**: Verify instruction encoding and operand formats
- **Architecture detection**: Test multiple architectures to identify the correct one

**Sources:** [README.md:5](), [README.md:7]()

---

## Key Features

### Line-to-Line Correlation

The forked Keystone engine maintains **precise correspondence** between source lines and output bytes. This means:
- Each line of assembly produces a clearly delineated set of bytes
- Users can trace which instructions produce which bytes
- Multi-instruction macros expand with clear boundaries

### Real-Time Processing

All assembly and disassembly operations occur **instantaneously** through WebSocket connections:
- No page reloads or explicit "submit" actions required
- Type in one editor, see results in the other immediately
- Configuration changes update both editors in real-time

### Assembler Directive Support

The system supports most standard assembler directives:
- Data definition directives (`.byte`, `.word`, `.long`, etc.)
- Label definitions
- Basic expressions and address calculations

**Note:** Full macro support is limited. Complex macro expansions may not work as expected.

**Sources:** [README.md:2](), [README.md:18]()

---

## System Component Overview

```mermaid
graph TB
    subgraph "Browser_Client"
        UI["index.html<br/>Main UI"]
        JSController["index.js<br/>Main Controller"]
        AsmHandler["assemble.js<br/>Assembly Handler"]
        DisasmHandler["disassemble.js<br/>Disassembly Handler"]
        ConstJS["constants.js<br/>Architecture Definitions"]
        AceLib["Ace Editor Library<br/>Code Editors"]
    end
    
    subgraph "Flask_Backend"
        FlaskApp["app/__init__.py<br/>Flask Application"]
        SocketIO["Flask-SocketIO<br/>ninja_socketio"]
        AsmRoute["app/assemble.py<br/>Assembly Handler"]
        DisasmRoute["app/disassemble.py<br/>Disassembly Handler"]
        SettingsRoute["app/settings.py<br/>Settings Manager"]
        ConstPy["app/constants.py<br/>Architecture Config"]
    end
    
    subgraph "External_Engines"
        KeystoneEng["keystone/<br/>Assembly Engine<br/>(Git Submodule)"]
        CapstoneEng["capstone<br/>Disassembly Engine<br/>(Python Library)"]
    end
    
    UI --> JSController
    UI --> AceLib
    JSController --> AsmHandler
    JSController --> DisasmHandler
    JSController --> ConstJS
    
    JSController -.->|"WebSocket"| SocketIO
    AsmHandler -.->|"emit('assemble')"| SocketIO
    DisasmHandler -.->|"emit('disassemble')"| SocketIO
    
    SocketIO --> FlaskApp
    SocketIO --> AsmRoute
    SocketIO --> DisasmRoute
    SocketIO --> SettingsRoute
    
    AsmRoute --> ConstPy
    DisasmRoute --> ConstPy
    SettingsRoute --> ConstPy
    
    AsmRoute --> KeystoneEng
    DisasmRoute --> CapstoneEng
```

**Diagram: High-Level Component Architecture**

The system consists of three primary layers:

1. **Browser Client**: HTML interface with Ace Editor-powered code editors and JavaScript controllers that handle user interactions
2. **Flask Backend**: Python web server that manages WebSocket connections, session state, and delegates to assembly/disassembly engines
3. **External Engines**: Pre-compiled native libraries (Keystone and Capstone) that perform the actual assembly and disassembly operations

Communication between client and server uses **WebSocket events** through Flask-SocketIO, enabling the real-time processing behavior. The backend maintains engine instances for all supported architecture/mode/endianness combinations, pre-initialized for fast switching.

**Sources:** Diagram 1 from high-level analysis, [app/__init__.py](), [ninja.py]()

---

## Application Entry Point

The application is launched through the `ninja.py` script, which:
1. Initializes the Flask application instance
2. Configures Flask-SocketIO for WebSocket support
3. Starts the development server on a configurable host and port

```
python3 ninja.py
```

This serves the web interface at `http://localhost:8000` by default.

**Sources:** [README.md:54-58](), [ninja.py]()

---

## Next Steps

- **Installation**: To set up disasm.pro locally, follow the build instructions in [Getting Started](#2)
- **Architecture Details**: Learn how the system is structured internally in [System Architecture](#3)
- **Feature Documentation**: Explore specific features like assembly process in [Assembly Process](#4.1) and disassembly in [Disassembly Process](#4.2)
- **UI Guide**: Understand the web interface layout and controls in [User Interface](#5)

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



This document provides step-by-step instructions for installing and running disasm.pro locally. It covers cloning the repository with submodules, building the Keystone fork, installing dependencies, and launching the application.

For information about the system architecture and how components interact, see [System Architecture](#3). For details on using the application features, see [Core Features](#4).

---

## Overview

The installation process involves four main stages:

1. **Repository cloning** - Fetching the main codebase and the Keystone submodule
2. **Keystone compilation** - Building and installing the custom Keystone fork
3. **Dependency installation** - Installing Python packages and libraries
4. **Application launch** - Running the Flask application

The entire process typically takes 5-10 minutes depending on system performance.

---

## Installation Workflow

```mermaid
flowchart TD
    Start["Start Installation"]
    Clone["git clone --recursive<br/>disasm.pro repository"]
    CheckSubmodule{"Keystone submodule<br/>cloned?"}
    InitSubmodule["git submodule update<br/>--init --recursive"]
    CDKeystone["cd keystone"]
    MkBuild["mkdir build && cd build"]
    MakeShare["../make-share.sh"]
    MakeInstall["sudo make install"]
    CDBindings["cd bindings/python"]
    InstallKeystone["sudo make install3"]
    CDRoot["cd back to repo root"]
    InstallPip["pip3 install -r requirements.txt"]
    RunApp["python3 ninja.py"]
    Verify["Access http://127.0.0.1:5000"]
    End["Installation Complete"]
    
    Start --> Clone
    Clone --> CheckSubmodule
    CheckSubmodule -->|Yes| CDKeystone
    CheckSubmodule -->|No| InitSubmodule
    InitSubmodule --> CDKeystone
    CDKeystone --> MkBuild
    MkBuild --> MakeShare
    MakeShare --> MakeInstall
    MakeInstall --> CDBindings
    CDBindings --> InstallKeystone
    InstallKeystone --> CDRoot
    CDRoot --> InstallPip
    InstallPip --> RunApp
    RunApp --> Verify
    Verify --> End
```

**Installation Workflow Diagram** - This diagram shows the complete sequence of commands required to install and run disasm.pro.

Sources: [README.md:20-58]()

---

## Prerequisites

Before beginning installation, ensure your system has the following:

| Requirement | Purpose | Verification Command |
|------------|---------|---------------------|
| Git | Clone repository and manage submodules | `git --version` |
| Python 3 | Run Flask application | `python3 --version` |
| pip3 | Install Python dependencies | `pip3 --version` |
| C/C++ Compiler | Build Keystone from source | `gcc --version` or `clang --version` |
| CMake | Build Keystone | `cmake --version` |
| sudo privileges | Install system libraries | N/A |

The application has been tested on Linux and macOS systems. Windows support may require additional configuration.

---

## Step 1: Clone Repository with Submodules

The repository contains a Git submodule that points to a custom Keystone fork. This fork must be cloned recursively:

```bash
git clone https://github.com/ret2got/disasm.pro.git --recursive
cd disasm.pro
```

The `--recursive` flag ensures that the `keystone` submodule is automatically initialized and cloned. The submodule configuration is defined in [.gitmodules:1-3]().

### If Submodule Was Not Cloned

If you cloned without the `--recursive` flag, initialize the submodule manually:

```bash
git submodule update --init --recursive
```

### Verify Submodule Status

Check that the `keystone` directory exists and is populated:

```bash
ls keystone/
```

You should see source files and directories including `CMakeLists.txt`, `make-share.sh`, and `bindings/`.

Sources: [README.md:24-29](), [.gitmodules:1-3]()

---

## Step 2: Build and Install Keystone Fork

The application requires a custom fork of Keystone that provides line-to-line assembly correlation. This must be built from source.

### Build Process

Navigate to the Keystone submodule and create a build directory:

```bash
cd keystone
mkdir build
cd build
```

Run the build script and install the library:

```bash
../make-share.sh
sudo make install
```

The `make-share.sh` script configures CMake with shared library options. The `sudo make install` command installs the Keystone library system-wide (typically to `/usr/local/lib`).

### Install Python Bindings

The Python bindings must be installed separately:

```bash
cd bindings/python
sudo make install3
```

This installs the `keystone` Python module that the application uses to interface with the Keystone library.

### Post-Installation

After installation, you may need to update the dynamic linker cache:

```bash
sudo ldconfig
```

Return to the repository root:

```bash
cd ../../..
```

Sources: [README.md:31-46]()

---

## Step 3: Install Python Dependencies

The application requires several Python packages defined in `requirements.txt`:

```bash
pip3 install -r requirements.txt
```

### Required Packages

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| Flask | Any | Web framework |
| Flask-SocketIO | Any | WebSocket support for real-time communication |
| Flask-Session | Any | Server-side session management |
| capstone | Any | Disassembly engine |

The `requirements.txt` file may specify version constraints to ensure compatibility. The Capstone library (unlike Keystone) is installed via pip and does not require separate compilation.

Sources: [README.md:48-52]()

---

## Step 4: Run the Application

Launch the Flask application using the `ninja.py` entry point:

```bash
python3 ninja.py
```

### Expected Output

Upon successful startup, you should see output similar to:

```
 * Serving Flask app 'app'
 * Running on http://127.0.0.1:5000
```

The application listens on port 5000 by default. The Flask-SocketIO server initializes and prepares WebSocket connections.

### Access the Interface

Open a web browser and navigate to:

```
http://127.0.0.1:5000
```

You should see the disasm.pro interface with dual code editors and architecture configuration controls.

Sources: [README.md:54-58]()

---

## Runtime Architecture Overview

```mermaid
flowchart TB
    subgraph "Entry Point"
        NinjaPy["ninja.py<br/>(main entry point)"]
    end
    
    subgraph "Application Layer"
        FlaskApp["app/__init__.py<br/>(Flask app + SocketIO)"]
        Routes["app/routes/index.py<br/>(HTTP routes)"]
        Handlers["app/handlers/<br/>(WebSocket handlers)"]
    end
    
    subgraph "Engine Layer"
        KeystoneLib["Keystone Library<br/>(installed in /usr/local/lib)"]
        CapstoneLib["Capstone Library<br/>(installed via pip)"]
    end
    
    subgraph "Static Assets"
        IndexHTML["templates/index.html"]
        StaticJS["static/js/*.js"]
        StaticCSS["static/css/*.css"]
    end
    
    NinjaPy --> FlaskApp
    FlaskApp --> Routes
    FlaskApp --> Handlers
    Routes --> IndexHTML
    IndexHTML --> StaticJS
    IndexHTML --> StaticCSS
    Handlers --> KeystoneLib
    Handlers --> CapstoneLib
```

**Runtime Component Loading** - Shows how `ninja.py` initializes the Flask application and loads dependencies.

Sources: [README.md:54-58]()

---

## Verification Checklist

After installation, verify that all components are functioning correctly:

### 1. Backend Verification

- [ ] Flask server starts without errors
- [ ] No missing module errors in console output
- [ ] Port 5000 is accessible

### 2. Frontend Verification

- [ ] Web interface loads at http://127.0.0.1:5000
- [ ] Ace Editor instances are visible (two editor panes)
- [ ] Architecture dropdown contains options (x86, ARM, MIPS, etc.)
- [ ] Mode and Endian dropdowns populate based on architecture selection

### 3. Assembly Verification

Test basic assembly functionality:

1. Select **x86** architecture, **32-bit** mode
2. Type in the assembly editor: `mov eax, 0x41414141`
3. Verify machine code appears in the right editor: `b8 41 41 41 41`

### 4. Disassembly Verification

Test basic disassembly functionality:

1. Clear both editors
2. Type in the machine code editor: `b8 41 41 41 41`
3. Verify assembly appears in the left editor: `mov eax, 0x41414141`

### 5. WebSocket Verification

Open browser developer tools (F12) and check:

- [ ] WebSocket connection established to `ws://127.0.0.1:5000/socket.io/...`
- [ ] No connection errors in console
- [ ] Real-time updates occur when typing in editors

Sources: [README.md:1-19]()

---

## Troubleshooting Common Issues

### Issue: Keystone Build Fails

**Symptom**: Errors during `make-share.sh` or `make install`

**Solutions**:
- Ensure CMake is installed and up-to-date
- Check that C/C++ compiler is available
- Verify sufficient disk space for build artifacts
- Try cleaning build directory: `rm -rf build && mkdir build`

### Issue: Python Module Not Found

**Symptom**: `ImportError: No module named 'keystone'` or similar

**Solutions**:
- Verify Keystone Python bindings installed: `python3 -c "import keystone; print(keystone.__version__)"`
- Run `sudo ldconfig` to update library cache
- Check that `keystone.so` exists in Python site-packages
- Re-run `sudo make install3` in `keystone/bindings/python`

### Issue: Port Already in Use

**Symptom**: `OSError: [Errno 48] Address already in use`

**Solutions**:
- Kill existing process on port 5000: `lsof -ti:5000 | xargs kill`
- Modify port in Flask configuration
- Use a different port: `python3 ninja.py --port 5001` (if supported)

### Issue: WebSocket Connection Failed

**Symptom**: Real-time updates not working, console shows WebSocket errors

**Solutions**:
- Verify Flask-SocketIO installed: `pip3 show Flask-SocketIO`
- Check browser compatibility (use modern browsers)
- Disable browser extensions that block WebSocket
- Check firewall/proxy settings

Sources: [README.md:60-62]()

---

## Next Steps

After successful installation and verification:

1. **Explore the Interface** - Familiarize yourself with the dual-editor layout and configuration controls. See [Main Interface Layout](#5.1) for detailed documentation.

2. **Understand Architecture Support** - Learn about the five supported architectures and their modes. See [Multi-Architecture Support](#4.3).

3. **Learn Assembly/Disassembly** - Understand how the real-time assembly and disassembly processes work. See [Assembly Process](#4.1) and [Disassembly Process](#4.2).

4. **Review System Architecture** - Understand how the backend and frontend communicate. See [System Architecture](#3).

5. **Development Setup** - If contributing to the project, review the development guide. See [Development Guide](#7).

Sources: [README.md:1-19]()

---

## Dependency Installation Chain

```mermaid
flowchart LR
    subgraph "Source Control"
        GitClone["git clone --recursive"]
        GitModules[".gitmodules<br/>(submodule config)"]
        RepoFiles["disasm.pro/<br/>(main files)"]
        KeystoneSubmodule["keystone/<br/>(submodule)"]
    end
    
    subgraph "Build Artifacts"
        KeystoneSO["libkeystone.so<br/>(/usr/local/lib)"]
        KeystonePy["keystone module<br/>(site-packages)"]
    end
    
    subgraph "Python Dependencies"
        RequirementsTxt["requirements.txt"]
        FlaskPkg["Flask package"]
        SocketIOPkg["Flask-SocketIO package"]
        SessionPkg["Flask-Session package"]
        CapstonePkg["capstone package"]
    end
    
    subgraph "Runtime"
        NinjaEntry["ninja.py<br/>(executable)"]
        AppInit["app/__init__.py<br/>(imports modules)"]
    end
    
    GitClone --> GitModules
    GitModules --> KeystoneSubmodule
    GitClone --> RepoFiles
    
    KeystoneSubmodule -->|"make-share.sh<br/>make install"| KeystoneSO
    KeystoneSubmodule -->|"make install3"| KeystonePy
    
    RepoFiles --> RequirementsTxt
    RequirementsTxt -->|"pip3 install"| FlaskPkg
    RequirementsTxt -->|"pip3 install"| SocketIOPkg
    RequirementsTxt -->|"pip3 install"| SessionPkg
    RequirementsTxt -->|"pip3 install"| CapstonePkg
    
    KeystoneSO --> AppInit
    KeystonePy --> AppInit
    FlaskPkg --> AppInit
    SocketIOPkg --> AppInit
    SessionPkg --> AppInit
    CapstonePkg --> AppInit
    
    NinjaEntry --> AppInit
```

**Dependency Installation Chain** - Maps installation steps to actual files and build artifacts, showing how components depend on each other.

Sources: [README.md:20-58](), [.gitmodules:1-3]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/__init__.py](app/__init__.py)
- [app/index.py](app/index.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the disasm.pro system architecture, explaining how the Flask backend, WebSocket communication layer, and browser-based frontend components work together to deliver real-time assembly and disassembly functionality. It focuses on the major architectural patterns and component relationships that define the system's structure.

For detailed information about specific subsystems, see:
- Backend implementation details: [Backend Architecture](#3.1)
- Frontend implementation details: [Frontend Architecture](#3.2)
- WebSocket communication protocols: [Real-Time Communication](#3.3)

**Sources:** [README.md:1-63]()

---

## Three-Tier Architecture

The disasm.pro system follows a three-tier architecture pattern consisting of a browser-based presentation layer, a Flask application server, and external binary processing engines. The system is initialized through the `ninja.py` entry point, which instantiates the Flask application and SocketIO server.

### Application Initialization

```mermaid
graph TB
    EntryPoint["ninja.py<br/>Application Entry Point"]
    FlaskApp["asm_ninja<br/>Flask(__name__)"]
    SocketIOApp["ninja_socketio<br/>SocketIO(asm_ninja)"]
    SessionMgr["Flask-Session<br/>filesystem sessions"]
    
    EntryPoint --> FlaskApp
    FlaskApp --> SessionMgr
    FlaskApp --> SocketIOApp
    
    FlaskApp --> RouteIndex["app.index.py<br/>@asm_ninja.route('/')"]
    SocketIOApp --> HandlerAsm["app.assemble.py<br/>@ninja_socketio.on()"]
    SocketIOApp --> HandlerDisasm["app.disassemble.py<br/>@ninja_socketio.on()"]
    SocketIOApp --> HandlerSettings["app.settings.py<br/>@ninja_socketio.on()"]
    
    RouteIndex --> StaticHTML["index/index.html"]
    
    HandlerAsm --> KeystoneModule["keystone submodule<br/>Keystone engine"]
    HandlerDisasm --> CapstoneLib["capstone library<br/>Capstone engine"]
```

The Flask application object `asm_ninja` is defined in [app/__init__.py:5]() and serves as the central component coordinating all backend functionality. The `ninja_socketio` object [app/__init__.py:12]() provides WebSocket capabilities for real-time bidirectional communication between client and server.

**Sources:** [app/__init__.py:1-18](), [app/index.py:1-7]()

---

## Core Component Structure

The system organizes functionality into distinct Python modules within the `app` package. Each module handles a specific aspect of the application's operation.

### Backend Module Organization

```mermaid
graph LR
    subgraph "app Package"
        Init["__init__.py<br/>Flask + SocketIO initialization"]
        Index["index.py<br/>HTTP route handler"]
        Assemble["assemble.py<br/>Keystone integration"]
        Disassemble["disassemble.py<br/>Capstone integration"]
        Settings["settings.py<br/>Session management"]
        Constants["constants.py<br/>Architecture definitions"]
    end
    
    Init --> Index
    Init --> Assemble
    Init --> Disassemble
    Init --> Settings
    
    Assemble --> Constants
    Disassemble --> Constants
    Settings --> Constants
    
    Assemble --> KeystoneAPI["Keystone.asm_new()"]
    Disassemble --> CapstoneAPI["Capstone.disasm()"]
    
    Settings --> SessionDict["session['settings']<br/>Flask session storage"]
```

The `__init__.py` module imports all handler modules [app/__init__.py:14]() and initializes the Capstone disassembly engine [app/__init__.py:17](). The commented line [app/__init__.py:16]() suggests that Keystone initialization has been moved to lazy initialization within the `assemble` module.

**Sources:** [app/__init__.py:1-18]()

---

## Communication Flow Pattern

The system uses a WebSocket-based communication pattern for all assembly and disassembly operations. The `ninja_socketio` object manages bidirectional event channels between the browser client and Flask backend.

### WebSocket Event Topology

| Event Name | Direction | Source Module | Purpose |
|------------|-----------|---------------|---------|
| `connect` | Client → Server | Flask-SocketIO | Establish WebSocket connection |
| `get_settings` | Client → Server | settings.py | Request current architecture configuration |
| `update_settings` | Client → Server | settings.py | Update architecture/mode/endian settings |
| `assemble` | Client → Server | assemble.py | Convert assembly code to machine code |
| `disassemble` | Client → Server | disassemble.py | Convert machine code to assembly |
| `assembled` | Server → Client | assemble.py | Return assembled machine code |
| `disassembled` | Server → Client | disassemble.py | Return disassembled instructions |
| `error` | Server → Client | All handlers | Report processing errors |

All WebSocket event handlers are decorated with `@ninja_socketio.on(event_name)` and receive data from the client. The handlers access Flask session state to retrieve user-specific architecture configurations and emit responses back to the client.

**Sources:** [app/__init__.py:12]()

---

## Session-Based State Management

The application maintains user-specific configuration through Flask's session system. The session configuration [app/__init__.py:8-9]() uses filesystem-based storage with a static secret key.

### Session Data Structure

The `session` dictionary stores architecture configuration with the following structure:

```
session['settings'] = {
    'ARCH': <architecture_constant>,
    'MODE': <mode_constant>,
    'ENDIAN': <endianness_constant>,
    'OFFSET': <address_offset>
}
```

This session state determines which pre-initialized Keystone and Capstone engine instances are selected for processing assembly and disassembly requests. The session data persists across WebSocket messages within a single user session, enabling consistent architecture configuration throughout the user's interaction with the system.

**Sources:** [app/__init__.py:8-11]()

---

## Static Asset Delivery

The single HTTP route defined in [app/index.py:4-6]() serves the main HTML interface from the `index/` directory. All other assets (JavaScript, CSS, libraries) are referenced from the HTML file and served through Flask's static file handling.

The application uses the following static asset categories:

| Asset Type | Location | Purpose |
|------------|----------|---------|
| HTML | `index/index.html` | Main application interface |
| JavaScript | Client-side scripts | Event handling and WebSocket communication |
| CSS | Stylesheets | Dark theme and layout styling |
| Libraries | Third-party dependencies | Ace Editor, W3.CSS, EasyDropdown |

The minimal HTTP routing reflects the system's design as a single-page application where all dynamic functionality occurs through WebSocket events rather than traditional HTTP request/response cycles.

**Sources:** [app/index.py:1-7]()

---

## External Engine Integration

The system integrates two binary processing engines through Python bindings. These engines perform the core assembly and disassembly operations.

### Engine Architecture

```mermaid
graph TB
    subgraph "Python Backend"
        AssembleModule["app/assemble.py"]
        DisassembleModule["app/disassemble.py"]
        ConstantsModule["app/constants.py<br/>keystone_modes + capstone_modes"]
    end
    
    subgraph "Engine Layer"
        KeystoneSubmodule["keystone/ submodule<br/>forked repository"]
        CapstonePyPI["capstone<br/>PyPI package"]
    end
    
    subgraph "Native Libraries"
        KeystoneLib["libkeystone.so<br/>compiled from submodule"]
        CapstoneLib["libcapstone.so<br/>from package"]
    end
    
    AssembleModule --> KeystoneSubmodule
    DisassembleModule --> CapstonePyPI
    
    ConstantsModule --> AssembleModule
    ConstantsModule --> DisassembleModule
    
    KeystoneSubmodule --> KeystoneLib
    CapstonePyPI --> CapstoneLib
```

The Keystone engine is integrated as a git submodule containing a forked version that provides line-to-line correlation between assembly source and generated machine code. This fork must be built and installed manually as described in [README.md:24-46](). The Capstone engine is installed as a standard Python package through the requirements file.

Both engines are pre-initialized with instances for every supported combination of architecture, mode, and endianness, allowing fast switching between configurations without initialization overhead.

**Sources:** [README.md:5](), [README.md:31-46](), [app/__init__.py:17]()

---

## Deployment Configuration

The system is designed for single-server deployment with the following configuration characteristics:

| Configuration Aspect | Implementation | Location |
|---------------------|----------------|----------|
| Secret Key | Static string `'topsecrethacker'` | [app/__init__.py:8]() |
| Session Storage | Filesystem-based | [app/__init__.py:9]() |
| Static Assets | Local file serving | [app/index.py:6]() |
| WebSocket Protocol | Flask-SocketIO | [app/__init__.py:12]() |

The static secret key and filesystem session storage indicate the system is not designed for horizontal scaling or distributed deployment. For production deployment, these configuration values should be externalized to environment variables or configuration files.

**Sources:** [app/__init__.py:8-11](), [app/index.py:1-7]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/__init__.py](app/__init__.py)
- [app/assemble.py](app/assemble.py)
- [app/disassemble.py](app/disassemble.py)
- [app/settings.py](app/settings.py)

</details>



## Purpose and Scope

This document details the Flask-based backend architecture of disasm.pro, including application initialization, SocketIO integration, session management, and request handling mechanisms. It covers how the server processes assembly and disassembly requests through WebSocket event handlers and manages architecture-specific engine instances.

For information about the frontend JavaScript architecture, see [Frontend Architecture](#3.2). For details on WebSocket communication protocols and message flows, see [Real-Time Communication](#3.3).

---

## Flask Application Structure

The backend is organized as a Flask application package located in the `app/` directory. The application initialization follows a modular pattern where core components are configured first, then feature modules are imported to register their handlers.

```mermaid
graph TB
    init["app/__init__.py<br/>Application Entry"]
    flask["asm_ninja<br/>(Flask instance)"]
    socketio["ninja_socketio<br/>(SocketIO instance)"]
    session["Session<br/>(Flask-Session)"]
    
    init --> flask
    init --> session
    init --> socketio
    
    flask --> config["Configuration<br/>SECRET_KEY<br/>SESSION_TYPE"]
    session --> config
    
    init --> modules["Feature Modules"]
    modules --> index_mod["index.py<br/>(Route Handler)"]
    modules --> asm_mod["assemble.py<br/>(Assembly Handler)"]
    modules --> disasm_mod["disassemble.py<br/>(Disassembly Handler)"]
    modules --> settings_mod["settings.py<br/>(Settings Handler)"]
    
    asm_mod --> init_ks["Keystone Instances<br/>(dynamic)"]
    disasm_mod --> init_cs["init_capstone()<br/>(pre-initialized)"]
```

**Sources:** [app/__init__.py:1-18]()

### Application Initialization

The main Flask application object is created as `asm_ninja` in [app/__init__.py:5](). This naming convention reflects the original branding of the tool. Configuration occurs through the Flask config dictionary:

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `SECRET_KEY` | `'topsecrethacker'` | Session encryption and CSRF protection |
| `SESSION_TYPE` | `'filesystem'` | Store sessions on disk rather than in memory |

**Sources:** [app/__init__.py:5-9]()

### Module Import Pattern

After core initialization, feature modules are imported in [app/__init__.py:14](). The import statement brings in four modules:

- `index` - Serves the main HTML interface
- `assemble` - Handles assembly requests
- `disassemble` - Handles disassembly requests
- `settings` - Manages user configuration

The import triggers decorator registration, binding WebSocket event handlers to the `ninja_socketio` instance. This pattern allows each module to declare its own event handlers using the `@ninja_socketio.on()` decorator.

**Sources:** [app/__init__.py:14-17]()

---

## SocketIO Integration

Flask-SocketIO provides the WebSocket communication layer that enables real-time bidirectional data exchange. The `ninja_socketio` object is created in [app/__init__.py:12]() and serves as the central event dispatcher.

```mermaid
graph LR
    client["WebSocket Client"]
    socketio["ninja_socketio<br/>(SocketIO)"]
    
    subgraph "Event Handlers"
        asm_handler["@ninja_socketio.on('assemble')<br/>assemble()"]
        disasm_handler["@ninja_socketio.on('disassemble')<br/>disassemble()"]
        settings_handler["@ninja_socketio.on('update_settings')<br/>update()"]
    end
    
    client -->|"emit('assemble')"| socketio
    client -->|"emit('disassemble')"| socketio
    client -->|"emit('update_settings')"| socketio
    
    socketio --> asm_handler
    socketio --> disasm_handler
    socketio --> settings_handler
    
    asm_handler -->|"emit('assembled')"| socketio
    asm_handler -->|"emit('error')"| socketio
    disasm_handler -->|"emit('disassembled')"| socketio
    disasm_handler -->|"emit('error')"| socketio
    
    socketio --> client
```

**Sources:** [app/__init__.py:12](), [app/assemble.py:38](), [app/disassemble.py:29](), [app/settings.py:12]()

### Event Handler Registration

Event handlers are registered using decorators that bind specific event names to Python functions:

- `@ninja_socketio.on('assemble')` in [app/assemble.py:38]() - Handles assembly requests
- `@ninja_socketio.on('disassemble')` in [app/disassemble.py:29]() - Handles disassembly requests
- `@ninja_socketio.on('update_settings')` in [app/settings.py:12]() - Updates user settings

Each handler receives data from the client as a parameter and uses `emit()` to send responses back.

**Sources:** [app/assemble.py:38-39](), [app/disassemble.py:29-30](), [app/settings.py:12-13]()

---

## Session Management

User settings are stored in Flask sessions, which are configured to use filesystem-based storage. This approach persists session data across server restarts while avoiding the need for external databases.

```mermaid
graph TB
    client["Client Request"]
    session_middleware["Flask-Session<br/>Middleware"]
    filesystem["Filesystem<br/>flask_session/"]
    
    client --> session_middleware
    session_middleware --> session_dict["session['settings']<br/>(dict)"]
    session_dict --> filesystem
    
    subgraph "Session Data Structure"
        settings["settings dict"]
        arch["ARCH: str"]
        mode["MODE: str"]
        endian["ENDIAN: str"]
        offset["OFFSET: str"]
        
        settings --> arch
        settings --> mode
        settings --> endian
        settings --> offset
    end
    
    session_dict -.-> settings
    
    get_settings["get_settings()"] --> session_dict
    update_settings["update()"] --> session_dict
```

**Sources:** [app/__init__.py:8-11](), [app/settings.py:12-23]()

### Settings Access Pattern

The `get_settings()` function in [app/settings.py:19-23]() provides centralized access to session data. If no settings exist in the session, it emits a `'get_settings'` event to prompt the client for initialization:

```
def get_settings():
    if 'settings' not in session:
        emit('get_settings')
        raise Exception("No settings initialized")
    return session['settings']
```

This pattern ensures that handlers always have valid configuration before processing requests.

**Sources:** [app/settings.py:19-23]()

### Settings Update Handler

The `update()` function in [app/settings.py:12-17]() receives new settings from the client and stores them in the session using `copy.copy()` to prevent mutation issues:

```
@ninja_socketio.on('update_settings')
def update(options):
    try:
        session['settings'] = copy.copy(options)
    except:
        return False
```

**Sources:** [app/settings.py:12-17]()

---

## Request Handling Architecture

The backend processes two main types of requests: assembly and disassembly. Both follow a similar pattern: retrieve settings, select appropriate engine instance, process input, emit result or error.

```mermaid
sequenceDiagram
    participant Client
    participant Handler as "Event Handler"
    participant Settings as "get_settings()"
    participant Session as "Flask Session"
    participant Engine as "Keystone/Capstone"
    
    Client->>Handler: emit('assemble/disassemble', data)
    Handler->>Settings: get_settings()
    Settings->>Session: session['settings']
    Session-->>Settings: settings dict
    Settings-->>Handler: current_settings
    
    Handler->>Handler: Parse ARCH/MODE/ENDIAN
    Handler->>Handler: Parse OFFSET
    Handler->>Engine: Create/Get instance
    Handler->>Engine: asm_new() / disasm()
    
    alt Success
        Engine-->>Handler: Result bytes/instructions
        Handler->>Client: emit('assembled/disassembled', result)
    else Error
        Engine-->>Handler: Exception
        Handler->>Client: emit('error', message)
    end
```

**Sources:** [app/assemble.py:38-65](), [app/disassemble.py:29-51]()

### Assembly Request Handler

The `assemble()` function in [app/assemble.py:38-65]() processes assembly requests:

1. **Retrieve Settings** - Calls `get_settings()` to get current configuration [app/assemble.py:41]()
2. **Parse Offset** - Converts offset string (hex or decimal) to integer [app/assemble.py:43-47]()
3. **Create Keystone Instance** - Dynamically instantiates `Ks` with current settings [app/assemble.py:54-58]()
4. **Assemble Code** - Calls `asm_new()` with code and offset [app/assemble.py:59]()
5. **Emit Result** - Sends assembled bytes via `emit('assembled')` [app/assemble.py:61]()

The handler creates a new Keystone instance for each request rather than using pre-initialized instances. This is evidenced by the commented-out `init_keystone()` function in [app/assemble.py:12-31]().

**Sources:** [app/assemble.py:38-65]()

### Disassembly Request Handler

The `disassemble()` function in [app/disassemble.py:29-51]() processes disassembly requests:

1. **Retrieve Settings** - Calls `get_settings()` [app/disassemble.py:32]()
2. **Select Capstone Instance** - Accesses pre-initialized instance from `capstone_instances` dict [app/disassemble.py:34]()
3. **Parse Offset** - Converts offset string to integer [app/disassemble.py:35-38]()
4. **Flatten Input** - Converts nested list structure to flat byte array [app/disassemble.py:40]()
5. **Disassemble** - Iterates through `disasm()` generator [app/disassemble.py:44]()
6. **Format Output** - Builds instruction string with mnemonic and operands [app/disassemble.py:45]()
7. **Emit Result** - Sends instructions via `emit('disassembled')` [app/disassemble.py:47]()

**Sources:** [app/disassemble.py:29-51]()

---

## Engine Instance Management

The backend manages Keystone and Capstone engine instances differently. Capstone instances are pre-initialized at startup for all architecture combinations, while Keystone instances are created dynamically per request.

```mermaid
graph TB
    subgraph "Capstone (Pre-initialized)"
        init_cap["init_capstone()"]
        cap_dict["capstone_instances<br/>{ARCH: {MODE: {ENDIAN: Cs}}}"]
        
        init_cap --> cap_dict
        
        cap_x86["Cs(CS_ARCH_X86, ...)"]
        cap_arm["Cs(CS_ARCH_ARM, ...)"]
        cap_mips["Cs(CS_ARCH_MIPS, ...)"]
        cap_other["..."]
        
        cap_dict --> cap_x86
        cap_dict --> cap_arm
        cap_dict --> cap_mips
        cap_dict --> cap_other
    end
    
    subgraph "Keystone (Dynamic)"
        asm_handler["assemble()"]
        ks_create["Ks(arch, mode)"]
        
        asm_handler --> ks_create
    end
    
    settings["current_settings<br/>[ARCH][MODE][ENDIAN]"]
    
    settings --> cap_dict
    settings --> ks_create
    
    disasm_handler["disassemble()"] --> settings
    asm_handler --> settings
```

**Sources:** [app/disassemble.py:8-27](), [app/assemble.py:54-59]()

### Capstone Pre-initialization

The `init_capstone()` function in [app/disassemble.py:10-27]() is called during application startup [app/__init__.py:17](). It creates a three-level nested dictionary structure:

```
capstone_instances[ARCH][MODE][ENDIAN] = Cs(...)
```

The function iterates through all combinations defined in `capstone_modes` from [app/constants.py]():

1. Iterate through each `ARCH` (X86, ARM, MIPS, SPARC, PPC)
2. For each architecture, iterate through its `MODES`
3. For each mode, iterate through its `ENDIAN` options
4. Create `Cs` instance with combined flags

This approach enables O(1) lookup of the appropriate disassembler instance during request handling.

**Sources:** [app/disassemble.py:10-27](), [app/__init__.py:17]()

### Keystone Dynamic Creation

Unlike Capstone, Keystone instances are not pre-initialized. The commented code in [app/assemble.py:12-31]() suggests this was the original design, but it was replaced with dynamic creation per request in [app/assemble.py:54-59]():

```python
current_keystone = Ks(current_arch['VAL'], 
                      current_mode['VAL'] + current_endian['VAL'])
assembled_code = current_keystone.asm_new(code['code'], current_offset)[0]
```

This pattern creates a new `Ks` instance for each assembly request, using values from `keystone_modes` constant dictionary. The instance is immediately used and then discarded after the request completes.

**Sources:** [app/assemble.py:54-59](), [app/assemble.py:12-31]()

### Instance Selection Pattern

Both handlers follow the same pattern to select engine configuration:

| Step | Code Pattern | Example |
|------|-------------|---------|
| 1. Get architecture object | `keystone_modes[settings['ARCH']]` | Gets X86 architecture config |
| 2. Get mode object | `arch['MODES'][settings['MODE']]` | Gets 64-bit mode config |
| 3. Get endian value | `mode['ENDIAN'][settings['ENDIAN']]` | Gets little-endian value |
| 4. Combine flags | `arch['VAL'] + mode['VAL'] + endian['VAL']` | Combines all flags for engine |

This hierarchical lookup ensures the correct engine configuration matches the user's selected settings.

**Sources:** [app/assemble.py:54-58](), [app/disassemble.py:34]()

---

## Error Handling

Both assembly and disassembly handlers implement consistent error handling using try-except blocks that catch all exceptions and emit standardized error messages to the client.

```mermaid
graph TD
    handler["Event Handler<br/>(assemble/disassemble)"]
    try_block["try:<br/>Process request"]
    except_block["except Exception as e:<br/>Handle error"]
    
    handler --> try_block
    try_block -->|"Success"| emit_result["emit('assembled/disassembled')"]
    try_block -->|"Exception"| except_block
    
    except_block --> print_error["print(e)"]
    except_block --> parse_error["str(e).split('(')[0]"]
    except_block --> emit_error["emit('error', message)"]
    
    emit_result --> client["Client"]
    emit_error --> client
```

**Sources:** [app/assemble.py:62-65](), [app/disassemble.py:48-51]()

### Error Message Parsing

Both handlers use an identical error processing technique in [app/assemble.py:64]() and [app/disassemble.py:50]():

```python
emit('error', str(e).split("(")[0])
```

This "super hack" (as noted in code comments) extracts only the first part of Keystone/Capstone error messages by splitting on the opening parenthesis. This removes verbose implementation details while preserving the human-readable error description.

For example, a Keystone error like:
```
Invalid instruction (KS_ERR_ASM_INVALIDOPERAND)
```

Becomes:
```
Invalid instruction 
```

**Sources:** [app/assemble.py:62-64](), [app/disassemble.py:48-50]()

### Error Propagation

When `get_settings()` fails to find session settings, it raises an exception with the message `"No settings initialized"` [app/settings.py:22](). This exception propagates up to the handler's try-except block, which then emits it to the client. This ensures the frontend receives notification when the session state is invalid.

**Sources:** [app/settings.py:19-23](), [app/assemble.py:62-65](), [app/disassemble.py:48-51]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/index/index.html](app/index/index.html)
- [app/static/js/assemble.js](app/static/js/assemble.js)
- [app/static/js/disassemble.js](app/static/js/disassemble.js)
- [app/static/js/index.js](app/static/js/index.js)

</details>



## Purpose and Scope

This document describes the client-side JavaScript architecture of disasm.pro, including the module structure, state management, event handling, and Ace Editor integration. This page focuses specifically on the frontend implementation details. For backend processing and server-side session management, see [Backend Architecture](#3.1). For the WebSocket communication protocol between frontend and backend, see [Real-Time Communication](#3.3).

The frontend architecture is implemented across four primary JavaScript files that handle initialization, assembly operations, disassembly operations, and architecture constants. The system uses an event-driven pattern with `localStorage` for client-side persistence and a mutex locking mechanism to coordinate bidirectional editor updates.

---

## JavaScript Module Structure

The frontend is organized into four JavaScript modules, each with specific responsibilities:

```mermaid
graph TB
    subgraph "HTML Document"
        IndexHTML["index.html"]
    end
    
    subgraph "JavaScript Modules"
        ConstantsJS["constants.js<br/>Architecture definitions"]
        IndexJS["index.js<br/>Main controller"]
        AssembleJS["assemble.js<br/>Assembly operations"]
        DisassembleJS["disassemble.js<br/>Disassembly operations"]
    end
    
    subgraph "Global State"
        GlobalSettings["global_settings<br/>(localStorage)"]
        MutexLock["mutex_lock<br/>(boolean flag)"]
        Socket["socket<br/>(SocketIO connection)"]
        AsmEditor["asm_editor<br/>(Ace instance)"]
        MachineEditor["machine_editor<br/>(Ace instance)"]
    end
    
    subgraph "External Libraries"
        AceLib["Ace Editor<br/>ace.js"]
        SocketIOLib["Socket.IO<br/>socket.io.js"]
        EasydropdownLib["EasyDropdown<br/>easydropdown.js"]
    end
    
    IndexHTML --> ConstantsJS
    IndexHTML --> IndexJS
    IndexHTML --> AssembleJS
    IndexHTML --> DisassembleJS
    
    IndexJS --> GlobalSettings
    IndexJS --> MutexLock
    IndexJS --> Socket
    IndexJS --> AsmEditor
    IndexJS --> MachineEditor
    
    AssembleJS --> GlobalSettings
    AssembleJS --> MutexLock
    AssembleJS --> Socket
    AssembleJS --> AsmEditor
    AssembleJS --> MachineEditor
    
    DisassembleJS --> GlobalSettings
    DisassembleJS --> MutexLock
    DisassembleJS --> Socket
    DisassembleJS --> AsmEditor
    DisassembleJS --> MachineEditor
    
    IndexJS --> AceLib
    IndexJS --> SocketIOLib
    IndexJS --> EasydropdownLib
    
    ConstantsJS -.->|Provides| IndexJS
```

**Module Responsibilities:**

| Module | Primary Responsibilities | Key Functions |
|--------|--------------------------|---------------|
| `constants.js` | Architecture definitions (not shown in provided files) | `keystone_modes` object |
| `index.js` | Initialization, settings management, event coordination | `init_settings()`, `update_settings_to_server()`, `sync_settings_local()` |
| `assemble.js` | Assembly operations, machine code formatting | `send_asm_update()`, `update_assembled_code()`, `update_assembled_prettified()`, `update_assembled_raw()` |
| `disassemble.js` | Disassembly operations, input parsing | `send_machine_update()`, `update_disassembled_code()`, `parse_prettified()`, `parse_raw()` |

**Sources:** [app/index/index.html:71-74](), [app/static/js/index.js:1-233](), [app/static/js/assemble.js:1-49](), [app/static/js/disassemble.js:1-58]()

---

## State Management Architecture

The frontend maintains state in two locations: `localStorage` for client-side persistence and server-side Flask sessions for configuration validation. The `global_settings` object is an alias for `localStorage`.

```mermaid
graph TB
    subgraph "Client Storage (localStorage)"
        ARCH["ARCH<br/>(e.g., 'ARCH_X86')"]
        MODE["MODE<br/>(e.g., 'MODE_64')"]
        ENDIAN["ENDIAN<br/>(e.g., 'MODE_LITTLE_ENDIAN')"]
        OFFSET["OFFSET<br/>(e.g., '0x0')"]
        VIEW["VIEW<br/>('1'=prettified, '2'=raw)"]
        AsmCode["asm_code<br/>(assembly text)"]
        MachineCode["machine_code<br/>(hex text)"]
        MachineCodeBytes["machine_code_bytes<br/>(JSON array)"]
        LastFocus["last_focus<br/>(0=asm, 1=machine)"]
    end
    
    subgraph "JavaScript Variable"
        GlobalSettings["global_settings<br/>(localStorage alias)"]
    end
    
    subgraph "Server Session"
        ServerSettings["settings dict<br/>(ARCH, MODE, ENDIAN, OFFSET)"]
    end
    
    GlobalSettings -.->|References| ARCH
    GlobalSettings -.->|References| MODE
    GlobalSettings -.->|References| ENDIAN
    GlobalSettings -.->|References| OFFSET
    GlobalSettings -.->|References| VIEW
    GlobalSettings -.->|References| AsmCode
    GlobalSettings -.->|References| MachineCode
    GlobalSettings -.->|References| MachineCodeBytes
    GlobalSettings -.->|References| LastFocus
    
    GlobalSettings -->|"update_settings_to_server()"| ServerSettings
    ServerSettings -->|"get_settings event"| GlobalSettings
```

**State Variables:**

| Variable | Type | Purpose | Default |
|----------|------|---------|---------|
| `ARCH` | String | Current architecture | `'ARCH_X86'` |
| `MODE` | String | Current mode | `'MODE_64'` |
| `ENDIAN` | String | Current endianness | `'MODE_LITTLE_ENDIAN'` |
| `OFFSET` | String | Base address offset | `'0x0'` |
| `VIEW` | String | Machine code display format | `'1'` (prettified) |
| `asm_code` | String | Assembly editor contents | `'mov rax, 0x0\n'` |
| `machine_code` | String | Machine code editor contents | `'48 C7 C0 00 00 00 00\n'` |
| `machine_code_bytes` | String (JSON) | Parsed machine code as array | `'[[0x48, 0xC7, ...]]'` |
| `last_focus` | Number | Which editor was last edited | `0` (asm editor) |

The `settings_skeleton` object at [app/static/js/index.js:2]() defines which settings are synchronized with the server. The `last_focus` variable tracks which editor triggered the most recent update to determine whether to call `send_asm_update()` or `send_machine_update()` during settings changes.

**Sources:** [app/static/js/index.js:2-8](), [app/static/js/index.js:71-85](), [app/static/js/index.js:114-126]()

---

## Initialization Process

The initialization sequence occurs in the `document.body.onload` event handler and the `init_settings()` function.

```mermaid
sequenceDiagram
    participant Browser
    participant OnLoad as "document.body.onload"
    participant InitSettings as "init_settings()"
    participant AceEditor as "Ace Editor API"
    participant SocketIO as "Socket.IO"
    participant Handlers as "Event Handlers"
    
    Browser->>OnLoad: Page load complete
    OnLoad->>SocketIO: "io.connect()"
    SocketIO-->>OnLoad: socket instance
    
    OnLoad->>OnLoad: "socket.on('assembled', ...)"
    OnLoad->>OnLoad: "socket.on('disassembled', ...)"
    OnLoad->>OnLoad: "socket.on('get_settings', ...)"
    OnLoad->>OnLoad: "socket.on('error', ...)"
    
    OnLoad->>InitSettings: "init_settings()"
    
    alt "global_settings.ARCH === undefined"
        InitSettings->>InitSettings: Set default_settings
        InitSettings->>InitSettings: Initialize all localStorage keys
    end
    
    InitSettings->>AceEditor: "ace.edit('asm_editor')"
    AceEditor-->>InitSettings: asm_editor instance
    InitSettings->>InitSettings: Configure asm_editor theme/mode
    InitSettings->>InitSettings: "asm_editor.session.setValue()"
    
    InitSettings->>AceEditor: "ace.edit('machine_editor')"
    AceEditor-->>InitSettings: machine_editor instance
    InitSettings->>InitSettings: Configure machine_editor theme/mode
    InitSettings->>InitSettings: "machine_editor.session.setValue()"
    
    InitSettings->>InitSettings: "sync_settings_local()"
    InitSettings->>InitSettings: "update_settings_to_server()"
    InitSettings->>Browser: Update msg-box: "Initialized"
    
    OnLoad->>Handlers: Attach dropdown change listeners
    OnLoad->>Handlers: Attach editor change listeners
    OnLoad->>OnLoad: "easydropdown.all()"
```

**Initialization Steps:**

1. **Socket Connection** [app/static/js/index.js:11](): Establishes WebSocket connection using `io.connect()`
2. **Event Listener Registration** [app/static/js/index.js:13-19](): Registers handlers for `assembled`, `disassembled`, `get_settings`, and `error` events
3. **Settings Initialization** [app/static/js/index.js:71-85](): Checks if `global_settings.ARCH` is undefined; if so, initializes all settings with defaults
4. **Ace Editor Setup** [app/static/js/index.js:88-105](): Creates two Ace Editor instances with specific configurations
5. **Settings Synchronization** [app/static/js/index.js:107-109](): Calls `sync_settings_local()` and `update_settings_to_server()` to ensure UI matches state
6. **Dropdown Event Handlers** [app/static/js/index.js:25-48](): Attaches change listeners to all configuration dropdowns
7. **Editor Event Handlers** [app/static/js/index.js:50-62](): Attaches change listeners to both editor instances
8. **EasyDropdown Initialization** [app/static/js/index.js:64-66](): Initializes custom dropdown library

**Sources:** [app/static/js/index.js:10-112]()

---

## Event Handling System

The frontend uses an event-driven architecture with handlers for dropdown changes, editor changes, and WebSocket events.

### Configuration Change Handlers

```mermaid
graph LR
    subgraph "HTML Dropdowns"
        ARCHDropdown["#ARCH dropdown"]
        MODEDropdown["#MODE dropdown"]
        ENDIANDropdown["#ENDIAN dropdown"]
        OFFSETInput["#OFFSET input"]
        VIEWDropdown["#VIEW dropdown"]
    end
    
    subgraph "Update Functions"
        ArchUpdate["arch_update()"]
        ModeUpdate["mode_update()"]
        EndianUpdate["endian_update()"]
        OffsetUpdate["offset_update()"]
        ViewUpdate["view_update()"]
    end
    
    subgraph "Action Functions"
        UpdateServer["update_settings_to_server()"]
        UpdateAssembled["update_assembled_code()"]
    end
    
    ARCHDropdown -->|"change event"| ArchUpdate
    MODEDropdown -->|"change event"| ModeUpdate
    ENDIANDropdown -->|"change event"| EndianUpdate
    OFFSETInput -->|"change event"| OffsetUpdate
    VIEWDropdown -->|"change event"| ViewUpdate
    
    ArchUpdate --> UpdateServer
    ModeUpdate --> UpdateServer
    EndianUpdate --> UpdateServer
    OffsetUpdate --> UpdateServer
    ViewUpdate --> UpdateAssembled
    
    ArchUpdate -->|"Repopulates"| MODEDropdown
    ModeUpdate -->|"Repopulates"| ENDIANDropdown
```

The configuration handlers follow a cascade pattern where changing `ARCH` repopulates `MODE` options, and changing `MODE` repopulates `ENDIAN` options. This ensures only valid combinations are selectable.

**Cascade Logic:**

- **`arch_update()`** [app/static/js/index.js:174-197](): Updates `global_settings.ARCH`, clears MODE dropdown, repopulates with modes for the selected architecture, and calls `mode_update()` if current mode is invalid
- **`mode_update()`** [app/static/js/index.js:145-172](): Updates `global_settings.MODE`, clears ENDIAN dropdown, repopulates with endianness options for the selected mode, and calls `endian_update()` if current endianness is invalid
- **`endian_update()`** [app/static/js/index.js:137-143](): Updates `global_settings.ENDIAN`
- **`offset_update()`** [app/static/js/index.js:133-135](): Updates `global_settings.OFFSET`
- **`view_update()`** [app/static/js/index.js:199-201](): Updates `global_settings.VIEW` and reformats machine code display

**Sources:** [app/static/js/index.js:25-48](), [app/static/js/index.js:133-219]()

### Editor Change Handlers

```mermaid
graph TB
    subgraph "Ace Editor Events"
        AsmChange["asm_editor.session.on('change')"]
        MachineChange["machine_editor.session.on('change')"]
    end
    
    subgraph "Mutex Check"
        MutexCheck{"mutex_lock == true?"}
    end
    
    subgraph "State Updates"
        SaveAsmCode["global_settings.asm_code = ..."]
        SaveMachineCode["global_settings.machine_code = ..."]
        SetLastFocus0["global_settings.last_focus = 0"]
        SetLastFocus1["global_settings.last_focus = 1"]
    end
    
    subgraph "Processing Functions"
        SendAsmUpdate["send_asm_update()"]
        SendMachineUpdate["send_machine_update()"]
    end
    
    AsmChange --> SaveAsmCode
    SaveAsmCode --> MutexCheck
    MutexCheck -->|"Yes"| Return1["return"]
    MutexCheck -->|"No"| SetLastFocus0
    SetLastFocus0 --> SendAsmUpdate
    
    MachineChange --> SaveMachineCode
    SaveMachineCode --> MutexCheck
    MutexCheck -->|"Yes"| Return2["return"]
    MutexCheck -->|"No"| SetLastFocus1
    SetLastFocus1 --> SendMachineUpdate
```

The `mutex_lock` variable is critical for preventing infinite update loops. When the backend returns assembled or disassembled code, the result is written to an editor using `setValue()`, which triggers the `change` event. The mutex lock prevents this programmatic change from triggering a WebSocket emit back to the server.

**Mutex Lock Pattern:**

1. Set `mutex_lock = true` before calling `setValue()` [app/static/js/assemble.js:14](), [app/static/js/disassemble.js:20]()
2. Call `editor.setValue()` to update editor content
3. Set `mutex_lock = false` after update completes [app/static/js/assemble.js:21](), [app/static/js/disassemble.js:25]()
4. Change handler checks `if (mutex_lock) return;` before processing [app/static/js/index.js:52](), [app/static/js/index.js:59]()

**Sources:** [app/static/js/index.js:50-62](), [app/static/js/assemble.js:14-21](), [app/static/js/disassemble.js:20-25]()

### WebSocket Event Handlers

```mermaid
graph LR
    subgraph "WebSocket Events (Receive)"
        AssembledEvent["'assembled' event"]
        DisassembledEvent["'disassembled' event"]
        GetSettingsEvent["'get_settings' event"]
        ErrorEvent["'error' event"]
    end
    
    subgraph "Handler Functions"
        UpdateAssembledCode["update_assembled_code()"]
        UpdateDisassembledCode["update_disassembled_code()"]
        UpdateSettingsToServer["update_settings_to_server()"]
        SetErrorMessage["set_error_message()"]
    end
    
    AssembledEvent --> UpdateAssembledCode
    DisassembledEvent --> UpdateDisassembledCode
    GetSettingsEvent --> UpdateSettingsToServer
    ErrorEvent --> SetErrorMessage
```

**Handler Mappings:**

| WebSocket Event | Handler Function | Description |
|----------------|------------------|-------------|
| `assembled` | `update_assembled_code()` | Receives machine code bytes, formats them based on VIEW setting, updates machine_editor |
| `disassembled` | `update_disassembled_code()` | Receives assembly text, updates asm_editor |
| `get_settings` | `update_settings_to_server()` | Server requests settings sync, client sends current configuration |
| `error` | `set_error_message()` | Receives error message, displays in msg-box |

**Sources:** [app/static/js/index.js:13-19](), [app/static/js/assemble.js:39-48](), [app/static/js/disassemble.js:19-27]()

---

## Ace Editor Integration

The system uses two Ace Editor instances with different configurations for assembly code and machine code.

```mermaid
graph TB
    subgraph "HTML Elements"
        AsmDiv["div#asm_editor"]
        MachineDiv["div#machine_editor"]
    end
    
    subgraph "Ace Editor Instances"
        AsmEditorInstance["asm_editor<br/>(Ace instance)"]
        MachineEditorInstance["machine_editor<br/>(Ace instance)"]
    end
    
    subgraph "Configuration"
        AsmConfig["Theme: twilight<br/>Mode: assembly_x86<br/>Font: 16px Courier New<br/>PrintMargin: false"]
        MachineConfig["Theme: twilight<br/>Mode: text<br/>Font: 16px Courier New<br/>PrintMargin: false<br/>Gutter: false<br/>Wrap: depends on VIEW"]
    end
    
    AsmDiv -->|"ace.edit()"| AsmEditorInstance
    MachineDiv -->|"ace.edit()"| MachineEditorInstance
    
    AsmEditorInstance --> AsmConfig
    MachineEditorInstance --> MachineConfig
```

**Assembly Editor Configuration** [app/static/js/index.js:88-94]():
- Theme: `ace/theme/twilight` (dark theme)
- Mode: `ace/mode/assembly_x86` (syntax highlighting for x86 assembly)
- Font: 16px Courier New
- Print margin: hidden
- Gutter: visible (default)

**Machine Code Editor Configuration** [app/static/js/index.js:96-105]():
- Theme: `ace/theme/twilight` (dark theme)
- Mode: `ace/mode/text` (plain text, no syntax highlighting)
- Font: 16px Courier New
- Print margin: hidden
- Gutter: hidden (`renderer.setShowGutter(false)`)
- Auto-indent: disabled
- Wrap: controlled by VIEW setting (false for prettified, true for raw)

### Cursor Synchronization

The system synchronizes cursor positions between editors during updates to maintain line-to-line correlation:

**Assembly to Machine Code** [app/static/js/assemble.js:18-19]():
```
let cur_line = asm_editor.selection.getCursor().row;
machine_editor.selection.moveTo(cur_line, 0);
```

**Machine Code to Assembly** [app/static/js/disassemble.js:23-24]():
```
let cur_line = machine_editor.selection.getCursor().row;
asm_editor.selection.moveTo(cur_line, 0);
```

This ensures that when one editor is updated, the other editor's cursor moves to the corresponding line, providing visual feedback about which lines correspond.

**Sources:** [app/static/js/index.js:88-105](), [app/static/js/assemble.js:18-19](), [app/static/js/disassemble.js:23-24]()

---

## Assembly and Disassembly Processing

### Assembly Flow

```mermaid
graph TB
    UserTypes["User types in asm_editor"]
    ChangeEvent["'change' event fires"]
    CheckMutex{"mutex_lock?"}
    SaveCode["global_settings.asm_code = getValue()"]
    SetFocus["global_settings.last_focus = 0"]
    SendAsmUpdate["send_asm_update()"]
    EmitSocket["socket.emit('assemble', {code: ...})"]
    
    ReceiveEvent["socket.on('assembled')"]
    UpdateAssembledCode["update_assembled_code(code)"]
    SaveBytes["global_settings.machine_code_bytes = JSON.stringify(code)"]
    CheckView{"VIEW == '1'?"}
    UpdatePrettified["update_assembled_prettified(code)"]
    UpdateRaw["update_assembled_raw(code)"]
    
    SetMutex["mutex_lock = true"]
    SetValue["machine_editor.setValue(output_code)"]
    MoveCursor["machine_editor.selection.moveTo(cur_line, 0)"]
    UnsetMutex["mutex_lock = false"]
    SetSuccessMsg["set_success_message('Code Assembled')"]
    
    UserTypes --> ChangeEvent
    ChangeEvent --> SaveCode
    SaveCode --> CheckMutex
    CheckMutex -->|"true"| Return["return"]
    CheckMutex -->|"false"| SetFocus
    SetFocus --> SendAsmUpdate
    SendAsmUpdate --> EmitSocket
    
    EmitSocket -.->|"WebSocket"| ReceiveEvent
    ReceiveEvent --> UpdateAssembledCode
    UpdateAssembledCode --> SaveBytes
    SaveBytes --> CheckView
    CheckView -->|"Prettified"| UpdatePrettified
    CheckView -->|"Raw"| UpdateRaw
    
    UpdatePrettified --> SetMutex
    UpdateRaw --> SetMutex
    SetMutex --> SetValue
    SetValue --> MoveCursor
    MoveCursor --> UnsetMutex
    UnsetMutex --> SetSuccessMsg
```

**Assembly Functions:**

- **`send_asm_update()`** [app/static/js/assemble.js:1-4](): Retrieves assembly code from editor and emits `assemble` event
- **`update_assembled_code(code)`** [app/static/js/assemble.js:39-48](): Receives machine code bytes, saves to localStorage, determines format, calls appropriate formatter
- **`update_assembled_prettified(code)`** [app/static/js/assemble.js:6-23](): Formats bytes as space-separated hex (e.g., `48 C7 C0`), one line per instruction
- **`update_assembled_raw(code)`** [app/static/js/assemble.js:25-37](): Formats bytes as raw string (e.g., `\x48\xC7\xC0`), all on one line with wrapping

**Sources:** [app/static/js/assemble.js:1-49](), [app/static/js/index.js:50-55]()

### Disassembly Flow

```mermaid
graph TB
    UserTypes["User types in machine_editor"]
    ChangeEvent["'change' event fires"]
    CheckMutex{"mutex_lock?"}
    SaveCode["global_settings.machine_code = getValue()"]
    SetFocus["global_settings.last_focus = 1"]
    SendMachineUpdate["send_machine_update()"]
    GetValue["machine_code = machine_editor.getValue()"]
    CheckView{"VIEW == '1'?"}
    ParsePrettified["parse_prettified(machine_code)"]
    ParseRaw["parse_raw(machine_code)"]
    TryCatch["try/catch block"]
    SaveParsed["global_settings.machine_code_bytes = JSON.stringify(...)"]
    EmitSocket["socket.emit('disassemble', {code: ...})"]
    
    ReceiveEvent["socket.on('disassembled')"]
    UpdateDisassembledCode["update_disassembled_code(code)"]
    SetMutex["mutex_lock = true"]
    SetValue["asm_editor.setValue(code)"]
    MoveCursor["asm_editor.selection.moveTo(cur_line, 0)"]
    UnsetMutex["mutex_lock = false"]
    SetSuccessMsg["set_success_message('Code Disassembled')"]
    
    UserTypes --> ChangeEvent
    ChangeEvent --> SaveCode
    SaveCode --> CheckMutex
    CheckMutex -->|"true"| Return["return"]
    CheckMutex -->|"false"| SetFocus
    SetFocus --> SendMachineUpdate
    SendMachineUpdate --> GetValue
    GetValue --> TryCatch
    TryCatch --> CheckView
    CheckView -->|"Prettified"| ParsePrettified
    CheckView -->|"Raw"| ParseRaw
    ParsePrettified --> SaveParsed
    ParseRaw --> SaveParsed
    SaveParsed --> EmitSocket
    TryCatch -->|"Exception"| ReturnEarly["return"]
    
    EmitSocket -.->|"WebSocket"| ReceiveEvent
    ReceiveEvent --> UpdateDisassembledCode
    UpdateDisassembledCode --> SetMutex
    SetMutex --> SetValue
    SetValue --> MoveCursor
    MoveCursor --> UnsetMutex
    UnsetMutex --> SetSuccessMsg
```

**Disassembly Functions:**

- **`send_machine_update()`** [app/static/js/disassemble.js:1-17](): Retrieves machine code, parses based on VIEW format, emits `disassemble` event
- **`parse_prettified(code)`** [app/static/js/disassemble.js:41-57](): Parses space-separated hex format, splits by lines, removes whitespace, converts to byte arrays
- **`parse_raw(code)`** [app/static/js/disassemble.js:29-39](): Parses raw string format (e.g., `\x48\xC7`), converts to byte array
- **`update_disassembled_code(code)`** [app/static/js/disassemble.js:19-27](): Receives assembly text, updates asm_editor, synchronizes cursor

**Parsing Details:**

The `parse_prettified()` function splits input by newlines and processes each line separately, maintaining the line-to-line correlation structure. It validates that hex strings have even length and throws an exception if invalid.

The `parse_raw()` function uses a "shitty hack" (per comment at [app/static/js/disassemble.js:31]()) that converts `\x` escape sequences to `\u00` Unicode escapes, wraps in quotes, and uses `JSON.parse()` to decode them. This works because `\x48` and `\u0048` represent the same byte value.

**Sources:** [app/static/js/disassemble.js:1-58](), [app/static/js/index.js:57-62]()

---

## Settings Synchronization

Settings are synchronized between local storage, UI elements, and the server session through a coordinated system of update functions.

```mermaid
graph TB
    subgraph "Update Triggers"
        DropdownChange["Dropdown change event"]
        PageLoad["Page load / init"]
        ServerRequest["Server 'get_settings' event"]
    end
    
    subgraph "Local Update Chain"
        UpdateFunction["arch_update()<br/>mode_update()<br/>endian_update()<br/>offset_update()"]
        GlobalSettingsUpdate["global_settings[key] = value"]
        RepopulateDropdowns["Repopulate dependent dropdowns"]
    end
    
    subgraph "Synchronization Functions"
        SyncSettingsLocal["sync_settings_local()"]
        UpdateSettingsToServer["update_settings_to_server()"]
    end
    
    subgraph "Server Communication"
        EmitUpdateSettings["socket.emit('update_settings', ...)"]
        SendUpdate["send_asm_update() or<br/>send_machine_update()"]
    end
    
    subgraph "Server Side"
        FlaskSession["Flask session['settings']"]
    end
    
    DropdownChange --> UpdateFunction
    PageLoad --> SyncSettingsLocal
    ServerRequest --> UpdateSettingsToServer
    
    UpdateFunction --> GlobalSettingsUpdate
    GlobalSettingsUpdate --> RepopulateDropdowns
    UpdateFunction --> UpdateSettingsToServer
    
    SyncSettingsLocal --> UpdateFunction
    
    UpdateSettingsToServer --> EmitUpdateSettings
    EmitUpdateSettings --> FlaskSession
    UpdateSettingsToServer --> SendUpdate
```

**Synchronization Functions:**

**`sync_settings_local()`** [app/static/js/index.js:203-219]():
- Updates all dropdown values to match `global_settings`
- Calls corresponding update functions to trigger cascading repopulation
- Used during initialization to ensure UI reflects stored state

**`update_settings_to_server()`** [app/static/js/index.js:114-126]():
- Creates `current_settings` object from `settings_skeleton`
- Populates with values from `global_settings`
- Emits `update_settings` event to server
- Calls `send_asm_update()` or `send_machine_update()` based on `last_focus`

The `settings_skeleton` object [app/static/js/index.js:2]() defines which keys are sent to the server:
```
{'ARCH' : '', 'MODE' : '', 'ENDIAN' : '', 'OFFSET' : ''}
```

Note that `VIEW`, `asm_code`, `machine_code`, `machine_code_bytes`, and `last_focus` are only stored in `localStorage` and not synchronized with the server.

**Sources:** [app/static/js/index.js:2](), [app/static/js/index.js:114-126](), [app/static/js/index.js:203-219]()

---

## Message Display System

The frontend displays status and error messages in the `msg-box` element using a simple message API.

```mermaid
graph LR
    subgraph "Message Sources"
        InitComplete["Initialization complete"]
        AssembleSuccess["Assembly success"]
        DisassembleSuccess["Disassembly success"]
        ServerError["Server error event"]
    end
    
    subgraph "Message Functions"
        SetSuccessMessage["set_success_message(msg)"]
        SetErrorMessage["set_error_message(msg)"]
        SetMessage["set_message(idnt, val)"]
    end
    
    subgraph "UI Element"
        MsgBox["div#msg-box<br/>(displays formatted message)"]
    end
    
    InitComplete --> MsgBox
    AssembleSuccess --> SetSuccessMessage
    DisassembleSuccess --> SetSuccessMessage
    ServerError --> SetErrorMessage
    
    SetSuccessMessage --> SetMessage
    SetErrorMessage --> SetMessage
    SetMessage --> MsgBox
```

**Message Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `set_success_message(msg)` | [app/static/js/index.js:221-223]() | Displays success message with "Success: " prefix |
| `set_error_message(msg)` | [app/static/js/index.js:225-227]() | Displays error message with "Error: " prefix |
| `set_message(idnt, val)` | [app/static/js/index.js:229-232]() | Updates `msg-box` innerText with formatted message |

**Usage Examples:**

- Initialization: `"Initialized"` [app/static/js/index.js:111]()
- Assembly: `"Code Assembled"` [app/static/js/assemble.js:46]()
- Disassembly: `"Code Disassembled"` [app/static/js/disassemble.js:26]()
- Errors: Server-provided error messages [app/static/js/index.js:19]()

The `msg-box` element is defined in the HTML at [app/index/index.html:63-65]() with classes `w3-code` and `errorbox` for styling.

**Sources:** [app/static/js/index.js:19](), [app/static/js/index.js:111](), [app/static/js/index.js:221-232](), [app/static/js/assemble.js:46](), [app/static/js/disassemble.js:26](), [app/index/index.html:63-65]()

---

## Summary: Data Flow Through Frontend

The complete frontend data flow demonstrates how user actions trigger cascading updates through the system:

```mermaid
graph TB
    subgraph "User Actions"
        TypeAsm["Type in asm_editor"]
        TypeMachine["Type in machine_editor"]
        ChangeDropdown["Change ARCH/MODE/ENDIAN/OFFSET"]
        ChangeView["Change VIEW"]
    end
    
    subgraph "Local State Updates"
        SaveToLocalStorage["Update global_settings<br/>(localStorage)"]
        RepopulateUI["Repopulate dependent dropdowns"]
    end
    
    subgraph "Server Communication"
        EmitUpdate["socket.emit()<br/>('assemble', 'disassemble',<br/>or 'update_settings')"]
        ReceiveResponse["socket.on()<br/>('assembled', 'disassembled',<br/>or 'error')"]
    end
    
    subgraph "Editor Updates"
        SetMutex["Set mutex_lock = true"]
        UpdateEditor["editor.setValue()"]
        SyncCursor["Synchronize cursor position"]
        ClearMutex["Set mutex_lock = false"]
    end
    
    subgraph "User Feedback"
        DisplayMessage["Update msg-box"]
    end
    
    TypeAsm --> SaveToLocalStorage
    TypeMachine --> SaveToLocalStorage
    ChangeDropdown --> SaveToLocalStorage
    ChangeDropdown --> RepopulateUI
    ChangeView --> SaveToLocalStorage
    
    SaveToLocalStorage --> EmitUpdate
    RepopulateUI --> EmitUpdate
    
    EmitUpdate -.->|"WebSocket"| ReceiveResponse
    
    ReceiveResponse --> SetMutex
    SetMutex --> UpdateEditor
    UpdateEditor --> SyncCursor
    SyncCursor --> ClearMutex
    ClearMutex --> DisplayMessage
```

The frontend architecture prioritizes:
1. **Instant Feedback**: WebSocket communication provides real-time updates
2. **State Persistence**: `localStorage` maintains state across page reloads
3. **Synchronization**: Cursor positions and settings remain coordinated
4. **Loop Prevention**: Mutex locking prevents infinite update cycles
5. **Cascade Validation**: Dependent dropdown repopulation ensures valid configurations

**Sources:** [app/static/js/index.js:1-233](), [app/static/js/assemble.js:1-49](), [app/static/js/disassemble.js:1-58]()

---

# Page: Real-Time Communication

# Real-Time Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/__init__.py](app/__init__.py)
- [app/assemble.py](app/assemble.py)
- [app/disassemble.py](app/disassemble.py)
- [app/static/js/index.js](app/static/js/index.js)

</details>



## Purpose and Scope

This document describes the WebSocket-based real-time communication layer that enables bidirectional data flow between the browser client and Flask backend server. The communication layer handles assembly requests, disassembly requests, settings synchronization, and error propagation without requiring page reloads.

For details on how the backend processes assembly/disassembly operations after receiving requests, see [Assembly Process](#4.1) and [Disassembly Process](#4.2). For information about the frontend JavaScript architecture that initiates these requests, see [Frontend Architecture](#3.2).

---

## WebSocket Infrastructure

The system uses **Flask-SocketIO** on the server side and the **Socket.IO JavaScript client library** on the browser side to establish persistent WebSocket connections.

### Server-Side Initialization

The WebSocket server is initialized in the main Flask application factory as the `ninja_socketio` object:

[app/__init__.py:12]()

```python
ninja_socketio = SocketIO(asm_ninja)
```

This `SocketIO` instance wraps the Flask application (`asm_ninja`) and manages all WebSocket connections and event routing. Event handlers are registered as decorators throughout the application modules using `@ninja_socketio.on('event_name')`.

**Sources:** [app/__init__.py:1-18]()

### Client-Side Initialization

The client establishes a WebSocket connection when the page loads:

[app/static/js/index.js:10-11]()

```javascript
socket = io.connect('http://' + document.domain + ':' + location.port);
```

The `socket` object provides methods to emit events to the server (`socket.emit()`) and register handlers for server-emitted events (`socket.on()`).

**Sources:** [app/static/js/index.js:10-19]()

---

## Event Types and Handlers

The communication layer defines six primary event types that flow bidirectionally between client and server:

| Event Name | Direction | Trigger | Purpose |
|------------|-----------|---------|---------|
| `assemble` | Client → Server | User types in assembly editor | Request assembly of source code |
| `assembled` | Server → Client | Assembly completes successfully | Deliver machine code bytes |
| `disassemble` | Client → Server | User types in machine code editor | Request disassembly of bytes |
| `disassembled` | Server → Client | Disassembly completes successfully | Deliver assembly instructions |
| `update_settings` | Client → Server | User changes ARCH/MODE/ENDIAN/OFFSET | Update session configuration |
| `get_settings` | Server → Client | Server needs current settings | Request client to send settings |
| `error` | Server → Client | Assembly/disassembly fails | Report error message |

**Sources:** [app/static/js/index.js:13-19](), [app/assemble.py:38-39](), [app/disassemble.py:29-30]()

---

## Server-Side Event Handlers

### Event Handler Registration

The following diagram shows how server-side event handlers are registered with the `ninja_socketio` object:

```mermaid
graph TB
    SocketIO["ninja_socketio<br/>(SocketIO instance)"]
    
    AssembleHandler["@ninja_socketio.on('assemble')<br/>assemble(code)"]
    DisassembleHandler["@ninja_socketio.on('disassemble')<br/>disassemble(code)"]
    UpdateSettingsHandler["@ninja_socketio.on('update_settings')<br/>update_settings(settings)"]
    GetSettingsHandler["@ninja_socketio.on('get_settings')<br/>get_settings()"]
    
    AssembleModule["app/assemble.py"]
    DisassembleModule["app/disassemble.py"]
    SettingsModule["app/settings.py"]
    
    SocketIO --> AssembleHandler
    SocketIO --> DisassembleHandler
    SocketIO --> UpdateSettingsHandler
    SocketIO --> GetSettingsHandler
    
    AssembleModule --> AssembleHandler
    DisassembleModule --> DisassembleHandler
    SettingsModule --> UpdateSettingsHandler
    SettingsModule --> GetSettingsHandler
```

**Sources:** [app/assemble.py:38-65](), [app/disassemble.py:29-51]()

### Assembly Event Handler

The `assemble` event handler receives assembly source code and emits results:

[app/assemble.py:38-65]()

The handler:
1. Retrieves current session settings via `get_settings()`
2. Constructs a Keystone instance based on ARCH/MODE/ENDIAN settings
3. Calls `ks.asm_new(code, offset)` to assemble the code
4. Emits `assembled` event with machine code bytes on success
5. Emits `error` event with exception message on failure

**Sources:** [app/assemble.py:38-65]()

### Disassembly Event Handler

The `disassemble` event handler receives machine code bytes and emits assembly instructions:

[app/disassemble.py:29-51]()

The handler:
1. Retrieves current session settings via `get_settings()`
2. Selects the appropriate Capstone instance from `capstone_instances` dictionary
3. Flattens the nested byte array structure
4. Calls `capstone.disasm(bytes, offset)` to disassemble
5. Formats output as `mnemonic op_str` pairs
6. Emits `disassembled` event with assembly text on success
7. Emits `error` event with exception message on failure

**Sources:** [app/disassemble.py:29-51]()

---

## Client-Side Event Handlers

### Event Handler Registration

The client registers handlers for server-emitted events during initialization:

[app/static/js/index.js:13-19]()

```javascript
socket.on('assembled', update_assembled_code)
socket.on('disassembled', update_disassembled_code)
socket.on('get_settings', update_settings_to_server)
socket.on('error', set_error_message);
```

```mermaid
graph LR
    Socket["socket<br/>(Socket.IO client)"]
    
    AssembledHandler["'assembled' event<br/>→ update_assembled_code()"]
    DisassembledHandler["'disassembled' event<br/>→ update_disassembled_code()"]
    GetSettingsHandler["'get_settings' event<br/>→ update_settings_to_server()"]
    ErrorHandler["'error' event<br/>→ set_error_message()"]
    
    Socket --> AssembledHandler
    Socket --> DisassembledHandler
    Socket --> GetSettingsHandler
    Socket --> ErrorHandler
    
    AssembledHandler --> MachineEditor["machine_editor.setValue()"]
    DisassembledHandler --> AsmEditor["asm_editor.setValue()"]
    ErrorHandler --> MsgBox["msg-box element"]
```

**Sources:** [app/static/js/index.js:13-19]()

### Event Emission Functions

The client emits events to the server through two primary functions referenced in the editor change handlers:

[app/static/js/index.js:50-62]()

The `send_asm_update()` function (defined in `assemble.js`) emits the `assemble` event, while `send_machine_update()` (defined in `disassemble.js`) emits the `disassemble` event.

**Sources:** [app/static/js/index.js:50-62]()

---

## Communication Flow Patterns

### Assembly Request Flow

```mermaid
sequenceDiagram
    participant User
    participant AceEditor as "asm_editor<br/>(Ace Editor)"
    participant ChangeHandler as "change event handler<br/>[index.js:50-55]"
    participant SendAsm as "send_asm_update()<br/>[assemble.js]"
    participant Socket as "socket.emit()<br/>(WebSocket)"
    participant ServerHandler as "assemble()<br/>[assemble.py:38-65]"
    participant Keystone as "Keystone Engine"
    participant ServerEmit as "emit('assembled')<br/>[assemble.py:61]"
    participant ClientHandler as "update_assembled_code()<br/>[assemble.js]"
    participant MachineEditor as "machine_editor<br/>(Ace Editor)"
    
    User->>AceEditor: "Type assembly code"
    AceEditor->>ChangeHandler: "Trigger change event"
    ChangeHandler->>SendAsm: "Call send_asm_update()"
    SendAsm->>Socket: "emit('assemble', code)"
    Socket->>ServerHandler: "Receive 'assemble' event"
    ServerHandler->>Keystone: "ks.asm_new(code, offset)"
    Keystone-->>ServerHandler: "Return machine code bytes"
    ServerHandler->>ServerEmit: "emit('assembled', bytes)"
    ServerEmit->>ClientHandler: "Receive 'assembled' event"
    ClientHandler->>MachineEditor: "setValue(formatted_bytes)"
    MachineEditor-->>User: "Display machine code"
```

**Sources:** [app/static/js/index.js:50-55](), [app/assemble.py:38-65]()

### Disassembly Request Flow

```mermaid
sequenceDiagram
    participant User
    participant MachineEditor as "machine_editor<br/>(Ace Editor)"
    participant ChangeHandler as "change event handler<br/>[index.js:57-62]"
    participant SendMach as "send_machine_update()<br/>[disassemble.js]"
    participant Socket as "socket.emit()<br/>(WebSocket)"
    participant ServerHandler as "disassemble()<br/>[disassemble.py:29-51]"
    participant Capstone as "Capstone Engine"
    participant ServerEmit as "emit('disassembled')<br/>[disassemble.py:47]"
    participant ClientHandler as "update_disassembled_code()<br/>[disassemble.js]"
    participant AsmEditor as "asm_editor<br/>(Ace Editor)"
    
    User->>MachineEditor: "Type machine code"
    MachineEditor->>ChangeHandler: "Trigger change event"
    ChangeHandler->>SendMach: "Call send_machine_update()"
    SendMach->>Socket: "emit('disassemble', bytes)"
    Socket->>ServerHandler: "Receive 'disassemble' event"
    ServerHandler->>Capstone: "capstone.disasm(bytes, offset)"
    Capstone-->>ServerHandler: "Return instructions"
    ServerHandler->>ServerEmit: "emit('disassembled', asm)"
    ServerEmit->>ClientHandler: "Receive 'disassembled' event"
    ClientHandler->>AsmEditor: "setValue(assembly_text)"
    AsmEditor-->>User: "Display assembly"
```

**Sources:** [app/static/js/index.js:57-62](), [app/disassemble.py:29-51]()

### Settings Update Flow

```mermaid
sequenceDiagram
    participant User
    participant Dropdown as "ARCH/MODE/ENDIAN<br/>dropdown elements"
    participant EventHandler as "addEventListener('change')<br/>[index.js:25-43]"
    participant UpdateFunc as "update_settings_to_server()<br/>[index.js:114-126]"
    participant Socket as "socket.emit()<br/>(WebSocket)"
    participant ServerHandler as "update_settings()<br/>[settings.py]"
    participant FlaskSession as "Flask session storage"
    participant Reassemble as "Trigger re-assembly<br/>or re-disassembly"
    
    User->>Dropdown: "Select new ARCH/MODE/ENDIAN"
    Dropdown->>EventHandler: "Trigger change event"
    EventHandler->>UpdateFunc: "Call update_settings_to_server()"
    UpdateFunc->>Socket: "emit('update_settings', settings)"
    Socket->>ServerHandler: "Receive 'update_settings' event"
    ServerHandler->>FlaskSession: "session['settings'] = settings"
    UpdateFunc->>Reassemble: "Call send_asm_update() or<br/>send_machine_update()"
    Note over Reassemble: "Triggers assembly or disassembly<br/>flow with new settings"
```

**Sources:** [app/static/js/index.js:25-43](), [app/static/js/index.js:114-126]()

---

## Error Handling

Errors during assembly or disassembly operations are propagated to the client through the `error` event:

### Server-Side Error Emission

Both `assemble.py` and `disassemble.py` use try-except blocks to catch exceptions:

[app/assemble.py:62-65]()
[app/disassemble.py:48-51]()

```python
except Exception as e:
    print(e)
    emit('error', str(e).split("(")[0])
    return
```

The error message is parsed to extract only the descriptive part before the parentheses (a workaround for Keystone's verbose error format).

**Sources:** [app/assemble.py:62-65](), [app/disassemble.py:48-51]()

### Client-Side Error Handling

The client displays errors in the message box:

[app/static/js/index.js:19]()

```javascript
socket.on('error', set_error_message);
```

The `set_error_message()` function updates the `msg-box` element to display the error:

[app/static/js/index.js:225-227]()

**Sources:** [app/static/js/index.js:19](), [app/static/js/index.js:225-232]()

---

## Synchronization and Loop Prevention

### The Mutex Lock Mechanism

The system implements a critical synchronization mechanism to prevent infinite update loops between the two editors. When one editor's content changes, it triggers an assembly/disassembly operation whose result updates the other editor. Without protection, this would trigger the second editor's change handler, creating an infinite loop.

The `mutex_lock` variable prevents this:

[app/static/js/index.js:8]()

```javascript
let mutex_lock = false;
```

Both editor change handlers check this lock before processing:

[app/static/js/index.js:50-62]()

```javascript
asm_editor.session.on('change', function(delta) {
    global_settings.asm_code = asm_editor.getValue()
    if (mutex_lock) return; // Lock prevents infinite loops
    global_settings.last_focus = 0
    send_asm_update();
});

machine_editor.session.on('change', function(delta) {
    global_settings.machine_code = machine_editor.getValue()
    if (mutex_lock) return; // Lock prevents infinite loops
    global_settings.last_focus = 1
    send_machine_update();
});
```

The `mutex_lock` is set to `true` before calling `editor.setValue()` and reset to `false` afterward in the `update_assembled_code()` and `update_disassembled_code()` functions (implemented in `assemble.js` and `disassemble.js` respectively). This ensures that programmatic editor updates do not trigger change events.

**Sources:** [app/static/js/index.js:8](), [app/static/js/index.js:50-62]()

### Last Focus Tracking

The `global_settings.last_focus` variable tracks which editor the user last edited:

[app/static/js/index.js:53](), [app/static/js/index.js:60]()

- `0` indicates the assembly editor (`asm_editor`)
- `1` indicates the machine code editor (`machine_editor`)

This tracking determines which operation to trigger when settings are updated:

[app/static/js/index.js:123-125]()

```javascript
if(global_settings.last_focus == 0)
    send_asm_update()
else send_machine_update()
```

**Sources:** [app/static/js/index.js:53](), [app/static/js/index.js:60](), [app/static/js/index.js:123-125]()

---

## Complete Communication Architecture

The following diagram shows the complete bidirectional communication architecture with all event flows:

```mermaid
graph TB
    subgraph Client["Client Side [index.js, assemble.js, disassemble.js]"]
        AsmEditor["asm_editor<br/>(Ace Editor)"]
        MachineEditor["machine_editor<br/>(Ace Editor)"]
        SocketClient["socket<br/>(Socket.IO client)"]
        Settings["Dropdowns:<br/>ARCH, MODE, ENDIAN, OFFSET"]
        MsgBox["msg-box<br/>(status display)"]
        
        AsmEditor -->|"change event"| SocketClient
        MachineEditor -->|"change event"| SocketClient
        Settings -->|"change event"| SocketClient
        
        SocketClient -->|"'assembled' event"| MachineEditor
        SocketClient -->|"'disassembled' event"| AsmEditor
        SocketClient -->|"'error' event"| MsgBox
    end
    
    subgraph WebSocket["WebSocket Layer"]
        WSChannel["Persistent<br/>WebSocket Connection"]
    end
    
    subgraph Server["Server Side [app/]"]
        SocketServer["ninja_socketio<br/>(Flask-SocketIO)"]
        AssembleHandler["assemble()<br/>[assemble.py:38-65]"]
        DisassembleHandler["disassemble()<br/>[disassemble.py:29-51]"]
        SettingsHandler["update_settings()<br/>[settings.py]"]
        FlaskSession["Flask session<br/>(filesystem storage)"]
        KeystoneInst["Keystone instances"]
        CapstoneInst["capstone_instances"]
        
        SocketServer --> AssembleHandler
        SocketServer --> DisassembleHandler
        SocketServer --> SettingsHandler
        
        SettingsHandler --> FlaskSession
        
        AssembleHandler --> KeystoneInst
        DisassembleHandler --> CapstoneInst
        
        FlaskSession -->|"get_settings()"| AssembleHandler
        FlaskSession -->|"get_settings()"| DisassembleHandler
        
        AssembleHandler -->|"emit('assembled')"| SocketServer
        DisassembleHandler -->|"emit('disassembled')"| SocketServer
        AssembleHandler -->|"emit('error')"| SocketServer
        DisassembleHandler -->|"emit('error')"| SocketServer
    end
    
    SocketClient <-->|"'assemble'<br/>'disassemble'<br/>'update_settings'"| WSChannel
    WSChannel <-->|"'assembled'<br/>'disassembled'<br/>'error'"| SocketServer
```

**Sources:** [app/__init__.py:12](), [app/static/js/index.js:11-19](), [app/assemble.py:38-65](), [app/disassemble.py:29-51]()

---

## Event Payload Structures

### Assembly Request Payload

Client emits to server:

```javascript
{
    "code": "mov rax, 0x0\nmov rbx, 0x1"  // Assembly source code string
}
```

Server emits to client:

```javascript
[
    [0x48, 0xC7, 0xC0, 0x00, 0x00, 0x00, 0x00],  // Byte array for line 1
    [0x48, 0xC7, 0xC3, 0x01, 0x00, 0x00, 0x00]   // Byte array for line 2
]
```

**Sources:** [app/assemble.py:59-61]()

### Disassembly Request Payload

Client emits to server:

```javascript
{
    "code": [
        [0x48, 0xC7, 0xC0, 0x00, 0x00, 0x00, 0x00],  // Nested byte arrays
        [0x48, 0xC7, 0xC3, 0x01, 0x00, 0x00, 0x00]
    ]
}
```

Server emits to client:

```javascript
"mov rax, 0\nmov rbx, 1\n"  // Assembly text string with newlines
```

**Sources:** [app/disassemble.py:40-47]()

### Settings Update Payload

Client emits to server:

```javascript
{
    "ARCH": "ARCH_X86",
    "MODE": "MODE_64",
    "ENDIAN": "MODE_LITTLE_ENDIAN",
    "OFFSET": "0x0"
}
```

**Sources:** [app/static/js/index.js:2](), [app/static/js/index.js:114-121]()

### Error Payload

Server emits to client:

```javascript
"Invalid instruction"  // Error message string
```

**Sources:** [app/assemble.py:64](), [app/disassemble.py:50]()

---

## Performance Characteristics

The WebSocket-based architecture provides several performance benefits:

| Characteristic | Implementation Detail |
|----------------|----------------------|
| **Connection Persistence** | Single WebSocket connection remains open for entire session |
| **Minimal Latency** | No HTTP handshake overhead for each request |
| **Bidirectional** | Server can push updates without client polling |
| **State Maintenance** | Flask session stores settings server-side, reducing payload size |
| **Engine Reuse** | Pre-initialized Capstone instances eliminate initialization overhead |

The Keystone instances are created on-demand per request rather than pre-initialized (commented-out code at [app/assemble.py:12-32]()), while Capstone instances are pre-initialized via `init_capstone()` at [app/disassemble.py:10-27]().

**Sources:** [app/__init__.py:12](), [app/disassemble.py:10-27](), [app/assemble.py:12-32]()

---

# Page: Core Features

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/assemble.py](app/assemble.py)
- [app/disassemble.py](app/disassemble.py)

</details>



## Purpose and Scope

This page provides an overview of the three core features that define disasm.pro's functionality: **assembly**, **disassembly**, and **configuration management**. These features work together to provide real-time bidirectional conversion between assembly language and machine code across multiple CPU architectures.

For detailed documentation on specific features:
- Assembly implementation details, see [Assembly Process](#4.1)
- Disassembly implementation details, see [Disassembly Process](#4.2)  
- Architecture configuration system, see [Multi-Architecture Support](#4.3)
- Settings persistence and synchronization, see [Settings Management](#4.4)

For information about the WebSocket communication layer enabling these features, see [Real-Time Communication](#3.3).

---

## Feature Overview

disasm.pro provides three interconnected features that operate in real-time through WebSocket-based communication:

| Feature | Purpose | Primary Handler | Engine |
|---------|---------|-----------------|--------|
| **Assembly** | Convert assembly language to machine code | `assemble()` in [app/assemble.py:38-65]() | Keystone |
| **Disassembly** | Convert machine code to assembly language | `disassemble()` in [app/disassemble.py:29-51]() | Capstone |
| **Configuration** | Manage architecture, mode, endianness, and offset settings | `get_settings()` and related handlers | Flask Session |

These features are designed to work bidirectionally—users can type in either editor pane, and the corresponding output appears instantly in the other pane.

**Sources:** [README.md:1-17](), [app/assemble.py:38-65](), [app/disassemble.py:29-51]()

---

## Core Feature Interaction

The following diagram shows how the three core features interact with each other and with the underlying engine infrastructure:

```mermaid
graph TB
    subgraph "User Interface Layer"
        AsmInput["Assembly Input<br/>(asm_editor)"]
        MachInput["Machine Code Input<br/>(machine_editor)"]
        ConfigUI["Configuration Controls<br/>(ARCH/MODE/ENDIAN/OFFSET)"]
    end
    
    subgraph "WebSocket Event Layer"
        AssembleEvent["'assemble' event"]
        DisassembleEvent["'disassemble' event"]
        UpdateSettingsEvent["'update_settings' event"]
        GetSettingsEvent["'get_settings' event"]
    end
    
    subgraph "Core Feature Handlers"
        AssembleHandler["assemble()<br/>app/assemble.py:38"]
        DisassembleHandler["disassemble()<br/>app/disassemble.py:29"]
        SettingsHandler["get_settings()<br/>app/settings.py"]
    end
    
    subgraph "Session State"
        SessionSettings["Flask session['settings']<br/>{ARCH, MODE, ENDIAN, OFFSET}"]
    end
    
    subgraph "Engine Instances"
        KeystoneInst["keystone_instances<br/>app/assemble.py:9"]
        CapstoneInst["capstone_instances<br/>app/disassemble.py:8"]
    end
    
    subgraph "External Engines"
        Keystone["Keystone Engine<br/>Ks class"]
        Capstone["Capstone Engine<br/>Cs class"]
    end
    
    AsmInput --> AssembleEvent
    MachInput --> DisassembleEvent
    ConfigUI --> UpdateSettingsEvent
    ConfigUI --> GetSettingsEvent
    
    AssembleEvent --> AssembleHandler
    DisassembleEvent --> DisassembleHandler
    UpdateSettingsEvent --> SettingsHandler
    GetSettingsEvent --> SettingsHandler
    
    SettingsHandler --> SessionSettings
    
    AssembleHandler --> SessionSettings
    DisassembleHandler --> SessionSettings
    
    SessionSettings -.->|"selects instance"| KeystoneInst
    SessionSettings -.->|"selects instance"| CapstoneInst
    
    AssembleHandler --> KeystoneInst
    DisassembleHandler --> CapstoneInst
    
    KeystoneInst --> Keystone
    CapstoneInst --> Capstone
    
    AssembleHandler -.->|"'assembled' event"| MachInput
    DisassembleHandler -.->|"'disassembled' event"| AsmInput
```

**Sources:** [app/assemble.py:38-65](), [app/disassemble.py:29-51](), [app/__init__.py]()

---

## Bidirectional Conversion Flow

The system supports two primary conversion operations that work in opposite directions:

### Assembly Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant AsmEditor as "asm_editor"
    participant Socket as "ninja_socketio"
    participant Handler as "assemble()"
    participant Settings as "get_settings()"
    participant KS as "Keystone Ks"
    participant MachEditor as "machine_editor"
    
    User->>AsmEditor: "Type assembly code"
    AsmEditor->>Socket: "emit('assemble', {code: text})"
    Socket->>Handler: "Route to @ninja_socketio.on('assemble')"
    Handler->>Settings: "get_settings()"
    Settings-->>Handler: "{ARCH, MODE, ENDIAN, OFFSET}"
    Handler->>KS: "asm_new(code, offset)"
    KS-->>Handler: "assembled_code bytes"
    Handler->>Socket: "emit('assembled', assembled_code)"
    Socket-->>MachEditor: "Update with hex output"
    MachEditor-->>User: "Display machine code"
```

**Sources:** [app/assemble.py:38-65]()

### Disassembly Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant MachEditor as "machine_editor"
    participant Socket as "ninja_socketio"
    participant Handler as "disassemble()"
    participant Settings as "get_settings()"
    participant CS as "Capstone Cs"
    participant AsmEditor as "asm_editor"
    
    User->>MachEditor: "Type machine code"
    MachEditor->>Socket: "emit('disassemble', {code: bytes})"
    Socket->>Handler: "Route to @ninja_socketio.on('disassemble')"
    Handler->>Settings: "get_settings()"
    Settings-->>Handler: "{ARCH, MODE, ENDIAN, OFFSET}"
    Handler->>CS: "disasm(code_bytes, offset)"
    CS-->>Handler: "instruction objects"
    Handler->>Handler: "Format as text"
    Handler->>Socket: "emit('disassembled', output)"
    Socket-->>AsmEditor: "Update with assembly"
    AsmEditor-->>User: "Display instructions"
```

**Sources:** [app/disassemble.py:29-51]()

---

## Assembly Feature

The assembly feature converts assembly language source code into machine code bytes. It operates through the `assemble()` handler which processes code line-by-line to enable correlation between source lines and their corresponding machine code output.

### Key Characteristics

| Aspect | Implementation |
|--------|----------------|
| **Handler** | `@ninja_socketio.on('assemble')` decorator at [app/assemble.py:38]() |
| **Engine** | Keystone engine (`Ks` class) instantiated per configuration |
| **Input Format** | Plain text assembly code with optional labels and directives |
| **Output Format** | Byte array sent via `emit('assembled', assembled_code)` at [app/assemble.py:61]() |
| **Special Feature** | Line-to-line correlation via `asm_new()` method from Keystone fork |

### Line-to-Line Correlation

The system uses a forked version of Keystone that provides `asm_new()` method [app/assemble.py:59]() to maintain correlation between source lines and output bytes. This enables the UI to highlight corresponding lines in both editors.

**Sources:** [README.md:5-6](), [app/assemble.py:38-65]()

---

## Disassembly Feature

The disassembly feature converts machine code bytes back into human-readable assembly instructions. It processes byte sequences through Capstone and formats the output as text.

### Key Characteristics

| Aspect | Implementation |
|--------|----------------|
| **Handler** | `@ninja_socketio.on('disassemble')` decorator at [app/disassemble.py:29]() |
| **Engine** | Capstone engine (`Cs` class) retrieved from `capstone_instances` dictionary |
| **Input Format** | Nested list of byte values `[[byte, byte, ...], ...]` |
| **Output Format** | Formatted string with mnemonic and operands per line |
| **Processing** | Iterates through `disasm()` generator at [app/disassemble.py:44]() |

### Output Formatting

Each instruction is formatted as `"{mnemonic} {op_str}\n"` at [app/disassemble.py:45](), producing standard assembly syntax suitable for re-assembly.

**Sources:** [app/disassemble.py:29-51]()

---

## Configuration Management

Configuration management allows users to select the target architecture and operational parameters that affect both assembly and disassembly behavior.

### Configuration Parameters

| Parameter | Purpose | Storage Location | Affects |
|-----------|---------|------------------|---------|
| **ARCH** | CPU architecture (x86, ARM, MIPS, SPARC, PPC) | `session['settings']['ARCH']` | Engine instance selection |
| **MODE** | Operational mode (16/32/64-bit, ARM/Thumb, etc.) | `session['settings']['MODE']` | Instruction encoding/decoding |
| **ENDIAN** | Byte order (little/big endian) | `session['settings']['ENDIAN']` | Multi-byte value interpretation |
| **OFFSET** | Starting address for code | `session['settings']['OFFSET']` | Address calculation in output |

### Configuration Flow

```mermaid
graph LR
    UserSelect["User selects config<br/>in dropdown"]
    UpdateEvent["'update_settings' event"]
    SettingsHandler["Settings handler<br/>stores in session"]
    SessionDict["session['settings']"]
    NextOp["Next assemble/disassemble"]
    
    UserSelect --> UpdateEvent
    UpdateEvent --> SettingsHandler
    SettingsHandler --> SessionDict
    SessionDict --> NextOp
    
    NextOp --> GetSettings["get_settings()<br/>retrieves config"]
    GetSettings --> SelectInstance["Selects correct<br/>engine instance"]
    SelectInstance --> Execute["Executes operation"]
```

The `get_settings()` function retrieves the current configuration from the Flask session at [app/assemble.py:41]() and [app/disassemble.py:32](), which is then used to select the appropriate pre-initialized engine instance.

**Sources:** [app/assemble.py:41-47](), [app/disassemble.py:32-38]()

---

## Supported Architectures

disasm.pro supports five major CPU architectures with multiple operational modes:

| Architecture | Modes | Typical Use Cases |
|-------------|-------|-------------------|
| **x86/x64** | 16-bit, 32-bit, 64-bit | CTF challenges, Windows/Linux shellcode |
| **ARM/ARMv8** | ARM mode, Thumb mode, AArch64 | Mobile exploitation, embedded systems |
| **MIPS** | MIPS32, MIPS64 | Router firmware, embedded devices |
| **SPARC** | SPARC32 | Legacy Unix systems |
| **PowerPC** | PPC32, PPC64 | macOS (legacy), gaming consoles |

Each architecture-mode-endian combination has a pre-initialized engine instance stored in either `keystone_instances` [app/assemble.py:9]() or `capstone_instances` [app/disassemble.py:8]() for fast access during operations.

**Sources:** [README.md:10-16](), [app/assemble.py:9](), [app/disassemble.py:8]()

---

## Error Handling

Both assembly and disassembly operations include unified error handling:

```mermaid
graph TD
    Operation["Assembly or<br/>Disassembly Operation"]
    TryBlock["Try block executes"]
    Success["Success"]
    Exception["Exception caught"]
    
    Operation --> TryBlock
    TryBlock -->|"No errors"| Success
    TryBlock -->|"Error occurs"| Exception
    
    Success --> EmitResult["emit('assembled')<br/>or emit('disassembled')"]
    
    Exception --> ParseError["str(e).split('(')[0]"]
    ParseError --> EmitError["emit('error', message)"]
    EmitError --> DisplayUI["Display in msg-box"]
```

The error handler at [app/assemble.py:62-65]() and [app/disassemble.py:48-51]() extracts the first part of engine error messages and emits them to the client via the `'error'` event, which displays in the UI's message box.

**Sources:** [app/assemble.py:62-65](), [app/disassemble.py:48-51]()

---

## Feature Integration

The three core features work together to provide a cohesive user experience:

1. **Configuration** is applied before each operation through `get_settings()`
2. **Assembly** and **Disassembly** use the configured settings to select engine instances
3. Both operations emit results that update the opposite editor pane
4. Errors from any operation are handled uniformly and displayed to the user

This integration enables the "real-time" experience where users can freely type in either editor and see instant results in the other, with all operations respecting the current architecture configuration.

For implementation details of each feature, refer to the child pages listed at the beginning of this document.

**Sources:** [app/assemble.py:38-65](), [app/disassemble.py:29-51](), [README.md:1-6]()

---

# Page: Assembly Process

# Assembly Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assemble.py](app/assemble.py)
- [app/static/js/assemble.js](app/static/js/assemble.js)

</details>



## Purpose and Scope

This document explains how disasm.pro converts assembly language instructions into machine code bytes. The assembly process involves receiving assembly code from the client, configuring a Keystone engine instance based on user settings, executing the assembly operation, and formatting the output for display.

For information about the reverse operation (converting machine code to assembly), see [Disassembly Process](#4.2). For details on how architecture settings are managed, see [Multi-Architecture Support](#4.3) and [Settings Management](#4.4).

---

## Assembly Flow Overview

The assembly process follows a bidirectional communication pattern between the client and server. When a user types assembly code in the editor, the client sends the code to the server via WebSocket, where it is assembled by the Keystone engine. The resulting machine code is sent back to the client and displayed in the machine code editor.

```mermaid
sequenceDiagram
    participant User
    participant asm_editor as "asm_editor<br/>(Ace Editor)"
    participant assemble_js as "assemble.js<br/>send_asm_update()"
    participant socket as "WebSocket<br/>SocketIO"
    participant assemble_py as "assemble.py<br/>@assemble handler"
    participant Keystone as "Keystone.asm_new()"
    participant machine_editor as "machine_editor<br/>(Ace Editor)"

    User->>asm_editor: "Type assembly code"
    asm_editor->>assemble_js: "change event"
    assemble_js->>socket: "emit('assemble', code)"
    socket->>assemble_py: "receive assembly request"
    assemble_py->>assemble_py: "get_settings()"
    assemble_py->>assemble_py: "create Ks instance"
    assemble_py->>Keystone: "asm_new(code, offset)"
    Keystone-->>assemble_py: "byte arrays per line"
    assemble_py->>socket: "emit('assembled', result)"
    socket-->>assemble_js: "receive assembled code"
    assemble_js->>assemble_js: "format output"
    assemble_js->>machine_editor: "setValue(formatted_code)"
    machine_editor-->>User: "Display machine code"
```

**Sources:** [app/assemble.py:38-65](), [app/static/js/assemble.js:1-48]()

---

## Client-Side Initiation

### Sending Assembly Requests

When the user types in the assembly editor, the `send_asm_update()` function is triggered. This function extracts the current editor content and sends it to the server via WebSocket.

| Function | Location | Purpose |
|----------|----------|---------|
| `send_asm_update()` | [app/static/js/assemble.js:1-4]() | Retrieves assembly code from `asm_editor` and emits 'assemble' event |
| `asm_editor.getValue()` | [app/static/js/assemble.js:2]() | Extracts current text content from assembly editor |
| `socket.emit()` | [app/static/js/assemble.js:3]() | Sends assembly request with code payload |

The code is sent as a JSON object with a `code` field containing the assembly text to be assembled.

**Sources:** [app/static/js/assemble.js:1-4]()

---

## Server-Side Processing

### WebSocket Event Handler

The server receives assembly requests through the `@ninja_socketio.on('assemble')` decorator, which registers a handler for the 'assemble' WebSocket event.

```mermaid
graph TB
    socket["WebSocket Event<br/>'assemble'"]
    handler["@ninja_socketio.on('assemble')<br/>assemble(code)"]
    settings["get_settings()"]
    offset["Parse OFFSET<br/>int(OFFSET, 16)"]
    arch_lookup["keystone_modes[ARCH]"]
    mode_lookup["['MODES'][MODE]"]
    endian_lookup["['ENDIAN'][ENDIAN]"]
    create_ks["Ks(arch_val,<br/>mode_val + endian_val)"]
    asm_new["asm_new(code, offset)"]
    emit_result["emit('assembled',<br/>assembled_code)"]
    emit_error["emit('error',<br/>error_message)"]

    socket-->handler
    handler-->settings
    settings-->offset
    settings-->arch_lookup
    arch_lookup-->mode_lookup
    mode_lookup-->endian_lookup
    endian_lookup-->create_ks
    create_ks-->asm_new
    asm_new-->emit_result
    handler-->emit_error
```

**Sources:** [app/assemble.py:38-65]()

### Configuration Retrieval

The assembly handler first retrieves the current user settings to determine which Keystone configuration to use.

| Configuration Step | Code Location | Description |
|-------------------|---------------|-------------|
| Get settings dict | [app/assemble.py:41]() | Calls `get_settings()` from settings module |
| Parse offset | [app/assemble.py:44-46]() | Converts `OFFSET` to integer, trying hex first then decimal |
| Lookup architecture | [app/assemble.py:54]() | Access `keystone_modes[ARCH]` to get architecture config |
| Lookup mode | [app/assemble.py:55]() | Access `['MODES'][MODE]` to get mode config |
| Lookup endianness | [app/assemble.py:56]() | Access `['ENDIAN'][ENDIAN]` to get endianness config |

The offset value is used as the starting address for the assembly operation. It is parsed from the session settings, first attempting hexadecimal conversion, then falling back to decimal if that fails.

**Sources:** [app/assemble.py:41-56]()

### Keystone Instance Creation

Unlike the commented-out pre-initialization approach [app/assemble.py:12-31](), the current implementation creates a new Keystone instance on demand for each assembly request.

The `Ks()` constructor is called with two parameters:
- **Architecture value**: Retrieved from `current_arch['VAL']`
- **Combined mode value**: Sum of `current_mode['VAL']` and `current_endian['VAL']`

This approach provides flexibility to dynamically switch between configurations without maintaining a large dictionary of pre-initialized instances.

**Sources:** [app/assemble.py:58]()

---

## Assembly Execution

### The asm_new() Method

The core assembly operation is performed by calling `asm_new()` on the Keystone instance:

```python
assembled_code = current_keystone.asm_new(code['code'], current_offset)[0]
```

| Parameter | Description |
|-----------|-------------|
| `code['code']` | The complete assembly source code as a string |
| `current_offset` | Starting address for the assembled code (affects relative addressing) |
| Return value `[0]` | First element of tuple contains assembled byte arrays |

The `asm_new()` method is a special variant of Keystone's assembly API that provides **line-to-line correlation**. This method returns the assembled machine code organized as an array where each element corresponds to one line of the input assembly code.

**Sources:** [app/assemble.py:59]()

### Line-to-Line Correlation

The comments in the code [app/assemble.py:49-52]() reveal the design intent behind the assembly approach:

> "We are gonna do an hack to support labels, since I want line by line assembly and also support labels. And labels won't work if we assemble it line by line cuz labels will be on a different line. So, I'm gonna first assemble it all at once, and then assemble each line, catching any symbol exceptions for labels. I'll then disassemble the originally assembled code at that point to get the instruction that uses the label and add it."

This approach ensures that:
1. Labels are resolved correctly across multiple lines
2. Each output line corresponds to one input line
3. The correlation is maintained for UI synchronization

This feature is enabled by the forked version of Keystone used in the project (see [Keystone Assembly Engine](#6.1) for details on the fork).

**Sources:** [app/assemble.py:49-52](), [app/assemble.py:59]()

---

## Output Formatting

The assembled machine code is sent back to the client as an array of byte arrays. The client then formats this data into either prettified or raw format based on the current `VIEW` setting.

### Format Selection Logic

```mermaid
graph LR
    assembled["assembled_code<br/>(array of byte arrays)"]
    update_func["update_assembled_code(code)"]
    check_view{"global_settings['VIEW']<br/>== '1'?"}
    prettified["update_assembled_prettified()"]
    raw["update_assembled_raw()"]
    storage["localStorage<br/>machine_code_bytes"]
    success["set_success_message()"]

    assembled-->update_func
    update_func-->storage
    update_func-->check_view
    check_view-->|"Yes (Prettified)"|prettified
    check_view-->|"No (Raw)"|raw
    prettified-->success
    raw-->success
```

**Sources:** [app/static/js/assemble.js:39-48]()

### Prettified Format

The prettified format displays bytes as space-separated uppercase hexadecimal values, with each assembly line occupying one output line.

**Processing Steps:**
1. Convert each byte to hex string: `inp.toString(16)`
2. Pad to two characters: `("0" + hex).substr(-2)`
3. Convert to uppercase: `.toUpperCase()`
4. Join with spaces: `.join(' ')`
5. Add newline after each line: `+ "\n"`

**Example output:**
```
48 89 C3
48 89 D8
C3
```

| Setting | Value | Location |
|---------|-------|----------|
| Line wrapping | `false` | [app/static/js/assemble.js:15]() |
| Cursor sync | Enabled | [app/static/js/assemble.js:18-19]() |

**Sources:** [app/static/js/assemble.js:6-23]()

### Raw Format

The raw format displays bytes as C-style escaped hex values in a continuous string, suitable for copying into shellcode.

**Processing Steps:**
1. Convert each byte to hex string: `inp.toString(16)`
2. Pad to two characters: `("0" + hex).substr(-2)`
3. Convert to uppercase: `.toUpperCase()`
4. Prefix with `\x`: `"\x" + hex`
5. Concatenate all bytes: `.join('')`

**Example output:**
```
\x48\x89\xC3\x48\x89\xD8\xC3
```

| Setting | Value | Location |
|---------|-------|----------|
| Line wrapping | `true` | [app/static/js/assemble.js:33]() |
| Cursor sync | Disabled | Not implemented for raw format |

**Sources:** [app/static/js/assemble.js:25-37]()

---

## State Management

### Mutex Lock Mechanism

To prevent infinite update loops between the assembly and disassembly editors, a `mutex_lock` variable is used. When one editor updates the other, it sets `mutex_lock = true` before making changes and resets it afterward.

```mermaid
graph TB
    change["Editor Change Event"]
    check_lock{"mutex_lock<br/>== true?"}
    ignore["Ignore event"]
    set_lock["mutex_lock = true"]
    update["Update other editor"]
    clear_lock["mutex_lock = false"]

    change-->check_lock
    check_lock-->|"Yes"|ignore
    check_lock-->|"No"|set_lock
    set_lock-->update
    update-->clear_lock
```

This mechanism is implemented in both formatting functions:
- Prettified: [app/static/js/assemble.js:14]() (set), [app/static/js/assemble.js:21]() (clear)
- Raw: [app/static/js/assemble.js:32]() (set), [app/static/js/assemble.js:35]() (clear)

**Sources:** [app/static/js/assemble.js:14-21](), [app/static/js/assemble.js:32-35]()

### Local Storage Persistence

The assembled machine code bytes are stored in `localStorage` to preserve state across view mode changes and page reloads:

```javascript
global_settings.machine_code_bytes = JSON.stringify(code);
```

This allows the system to maintain consistency when the user switches between prettified and raw view modes without reassembling the code.

**Sources:** [app/static/js/assemble.js:40]()

---

## Cursor Synchronization

In prettified mode, the cursor position in the machine code editor is synchronized with the assembly editor to maintain the line-to-line correlation visible to the user.

| Operation | Code Location | Description |
|-----------|---------------|-------------|
| Get cursor position | [app/static/js/assemble.js:18]() | `asm_editor.selection.getCursor().row` |
| Move cursor | [app/static/js/assemble.js:19]() | `machine_editor.selection.moveTo(cur_line, 0)` |

The cursor is moved to the same line number in the machine code editor, with column position set to 0. This synchronization only occurs in prettified mode because raw mode concatenates all bytes into a single line.

**Sources:** [app/static/js/assemble.js:18-19]()

---

## Error Handling

### Server-Side Error Processing

When Keystone encounters an error during assembly (such as invalid instructions or syntax errors), the exception is caught and processed:

```python
except Exception as e:
    print(e)
    emit('error', str(e).split("(")[0])
    return
```

The error message is split at the first `(` character to extract the readable portion of Keystone's error messages, removing technical details like error codes.

**Sources:** [app/assemble.py:62-65]()

### Client-Side Error Display

When the client receives an 'error' event from the server, it displays the error message in the `msg-box` element (handled by the main controller in [index.js]()). This provides immediate feedback to the user about assembly failures.

The success message is displayed via `set_success_message("Code Assembled")` when assembly completes successfully [app/static/js/assemble.js:46]().

**Sources:** [app/assemble.py:64](), [app/static/js/assemble.js:46]()

---

## Data Structures

### Assembly Request Format

| Field | Type | Description |
|-------|------|-------------|
| `code` | string | Complete assembly source code to be assembled |

**Sent via:** `socket.emit('assemble', {'code': asm_code})`

### Assembly Response Format

| Field | Type | Description |
|-------|------|-------------|
| `assembled_code` | array of arrays | Each outer array element contains bytes for one line |

**Example structure:**
```javascript
[
    [0x48, 0x89, 0xC3],       // Line 1: mov rbx, rax
    [0x48, 0x89, 0xD8],       // Line 2: mov rax, rbx
    [0xC3]                     // Line 3: ret
]
```

**Received via:** 'assembled' event handler

**Sources:** [app/assemble.py:61](), [app/static/js/assemble.js:9-11](), [app/static/js/assemble.js:28-30]()

---

# Page: Disassembly Process

# Disassembly Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/disassemble.py](app/disassemble.py)
- [app/static/js/disassemble.js](app/static/js/disassemble.js)

</details>



## Purpose and Scope

This document explains the disassembly process in disasm.pro, which converts machine code (hexadecimal bytes) into human-readable assembly instructions. The disassembly process is the inverse of the assembly process documented in [Assembly Process](#4.1). This page covers:

- Input parsing for different machine code formats (prettified and raw)
- WebSocket-based communication flow from frontend to backend
- Capstone engine integration and invocation
- Output formatting and editor synchronization
- Line-to-line correlation between machine code and assembly editors

For information about the Capstone disassembly engine itself, see [Capstone Disassembly Engine](#6.2). For details on how architecture configurations are managed, see [Multi-Architecture Support](#4.3).

---

## Disassembly Flow Overview

The disassembly process begins when a user types or pastes machine code into the machine code editor. The frontend parses the input, sends it to the backend via WebSocket, which then invokes the appropriate Capstone instance to generate assembly instructions. The resulting assembly code is sent back to the frontend and displayed in the assembly editor.

### End-to-End Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant machine_editor as "machine_editor<br/>(Ace Editor)"
    participant send_machine_update as "send_machine_update()"
    participant Parser as "parse_prettified() or<br/>parse_raw()"
    participant Socket as "socket.emit()<br/>(WebSocket)"
    participant disassemble_handler as "@ninja_socketio.on('disassemble')<br/>disassemble()"
    participant capstone_instances as "capstone_instances<br/>[ARCH][MODE][ENDIAN]"
    participant Capstone as "Cs.disasm()"
    participant update_disassembled_code as "update_disassembled_code()"
    participant asm_editor as "asm_editor<br/>(Ace Editor)"
    
    User->>machine_editor: "Types machine code"
    machine_editor->>send_machine_update: "change event"
    send_machine_update->>Parser: "machine_editor.getValue()"
    Parser-->>send_machine_update: "parsed byte arrays"
    send_machine_update->>Socket: "emit('disassemble', {code: parsed})"
    Socket->>disassemble_handler: "code parameter"
    disassemble_handler->>capstone_instances: "get_settings() selects instance"
    capstone_instances-->>disassemble_handler: "Cs instance"
    disassemble_handler->>Capstone: "disasm(bytes, offset)"
    Capstone-->>disassemble_handler: "instruction objects"
    disassemble_handler->>Socket: "emit('disassembled', instructions)"
    Socket->>update_disassembled_code: "assembly text"
    update_disassembled_code->>asm_editor: "setValue()"
    asm_editor-->>User: "Display assembly code"
```

**Sources:** [app/static/js/disassemble.js:1-27](), [app/disassemble.py:29-51]()

---

## Input Parsing

The frontend supports two distinct machine code input formats, controlled by the VIEW dropdown setting. Both formats are parsed into a nested list structure: an array of arrays, where each inner array represents one line of machine code as byte values.

### Input Format Comparison

| Format | VIEW Value | Example Input | Parsing Function | Description |
|--------|------------|---------------|------------------|-------------|
| **Prettified** | `"1"` | `48 c7 c0 01 00 00 00`<br/>`48 89 c7` | `parse_prettified()` | Hexadecimal bytes with optional spaces and newlines. Each line is parsed separately. |
| **Raw** | `"0"` | `\x48\xc7\xc0\x01\x00\x00\x00\x48\x89\xc7` | `parse_raw()` | Escape sequence format using `\x` prefix. All bytes on a single line. |

### Prettified Format Parser

The `parse_prettified()` function handles hexadecimal input with flexible whitespace. It processes each line independently, allowing for multi-line machine code input that maintains line-to-line correlation.

```mermaid
flowchart TD
    Input["Input: Prettified Hex String"]
    Split["Split by newlines<br/>code.split('\\n')"]
    Loop["For each line"]
    RemoveWS["Remove all whitespace<br/>code_line.replace(/\\s/g, '')"]
    CheckOdd["Check if length is odd<br/>(invalid hex)"]
    ThrowErr["throw 'Invalid hex'"]
    ParseLoop["Loop through string<br/>2 chars at a time"]
    ParseInt["parseInt(substr, 16)"]
    PushByte["Push byte to parsed_hex[]"]
    PushLine["Push line array to machine_parsed[]"]
    Return["Return machine_parsed"]
    
    Input --> Split
    Split --> Loop
    Loop --> RemoveWS
    RemoveWS --> CheckOdd
    CheckOdd -->|"Yes (odd)"| ThrowErr
    CheckOdd -->|"No (even)"| ParseLoop
    ParseLoop --> ParseInt
    ParseInt --> PushByte
    PushByte -->|"More chars"| ParseLoop
    PushByte -->|"Line done"| PushLine
    PushLine -->|"More lines"| Loop
    PushLine -->|"All done"| Return
```

**Implementation Details:**

The function operates in three stages:
1. Split input by newlines to process each line independently
2. Remove all whitespace characters from each line and validate even length
3. Parse each pair of hexadecimal characters as a byte value

**Sources:** [app/static/js/disassemble.js:41-56]()

### Raw Format Parser

The `parse_raw()` function handles escape sequence input like `\x41\x42\x43`. This format is commonly used in exploit development and shellcode representation.

```mermaid
flowchart TD
    Input["Input: Raw String<br/>(e.g., \\x41\\x42)"]
    Replace["Replace \\x with \\u00<br/>code.replace(/\\\\x/g, '\\\\u00')"]
    JSONParse["JSON.parse('\"' + code + '\"')<br/>(Hack to parse escape sequences)"]
    Loop["For each character"]
    CharCode["chr.charCodeAt(0)"]
    Push["Push to machine_parsed[]"]
    Wrap["Wrap in outer array<br/>output_for_machine_bytes.push()"]
    Return["Return output_for_machine_bytes"]
    
    Input --> Replace
    Replace --> JSONParse
    JSONParse --> Loop
    Loop --> CharCode
    CharCode --> Push
    Push -->|"More chars"| Loop
    Push -->|"All done"| Wrap
    Wrap --> Return
```

**Implementation Details:**

The function uses a "super shitty hack" (per code comment) to parse escape sequences:
1. Replace `\x` with `\u00` to convert to Unicode escape format
2. Wrap in quotes and use `JSON.parse()` to evaluate escape sequences
3. Convert resulting string characters to byte values via `charCodeAt(0)`
4. Wrap in an outer array to match the expected nested list structure

**Sources:** [app/static/js/disassemble.js:29-39]()

### Entry Point: send_machine_update()

The `send_machine_update()` function serves as the main entry point for the disassembly process. It retrieves machine code from the editor, selects the appropriate parser based on the VIEW setting, and emits the parsed bytes via WebSocket.

**Key Operations:**

| Line | Operation | Purpose |
|------|-----------|---------|
| [4]() | `machine_editor.getValue()` | Retrieve raw text from editor |
| [7-9]() | VIEW setting check | Determine parser: `1` = prettified, else raw |
| [10-12]() | Exception handling | Return silently if parsing fails (invalid hex) |
| [13]() | `global_settings.machine_code_bytes` update | Persist parsed bytes to localStorage |
| [15]() | `socket.emit('disassemble', ...)` | Send to backend |

**Sources:** [app/static/js/disassemble.js:1-17]()

---

## Backend Processing

The backend receives the parsed machine code bytes, retrieves the current architecture configuration, selects the appropriate Capstone instance, and invokes the disassembly engine.

### Capstone Instance Selection

The `disassemble()` event handler uses session settings to select the correct Capstone instance from the pre-initialized `capstone_instances` dictionary.

```mermaid
graph TB
    Handler["@ninja_socketio.on('disassemble')<br/>disassemble(code)"]
    GetSettings["get_settings()<br/>Returns session dict"]
    Settings["session['settings']<br/>{ARCH, MODE, ENDIAN, OFFSET}"]
    Lookup["capstone_instances<br/>[ARCH][MODE][ENDIAN]"]
    Instance["Selected Cs instance<br/>(pre-initialized)"]
    
    Handler --> GetSettings
    GetSettings --> Settings
    Settings --> Lookup
    Lookup --> Instance
    
    Settings -.-> Arch["ARCH: 'X86', 'ARM', etc."]
    Settings -.-> Mode["MODE: '16', '32', '64', etc."]
    Settings -.-> Endian["ENDIAN: 'little', 'big'"]
    Settings -.-> Offset["OFFSET: hex address string"]
```

**Sources:** [app/disassemble.py:29-38]()

### Capstone Invocation

The disassembly operation involves three key steps:

1. **Flatten the byte array structure:** The input `code['code']` is a nested list structure (array of arrays), which must be flattened into a single byte sequence for Capstone.

   ```python
   code_to_disassemble = bytes([X for Y in code['code'] for X in Y])
   ```
   [app/disassemble.py:40]()

2. **Parse the offset value:** The offset can be provided as either a hexadecimal string or decimal string. The backend attempts hex parsing first, falling back to decimal.

   ```python
   try:
       current_offset = int(current_settings['OFFSET'], 16)
   except:
       current_offset = int(current_settings['OFFSET'])
   ```
   [app/disassemble.py:36-38]()

3. **Iterate through disassembled instructions:** Capstone returns an iterator of instruction objects. Each instruction is formatted as `mnemonic op_str`.

   ```python
   for instr in current_capstone.disasm(code_to_disassemble, current_offset):
       output_instructions += "{} {}\n".format(instr.mnemonic, instr.op_str)
   ```
   [app/disassemble.py:44-45]()

**Sources:** [app/disassemble.py:36-45]()

### Capstone Instance Initialization

Capstone instances are pre-initialized during application startup by the `init_capstone()` function. This creates a three-level nested dictionary structure organized by ARCH → MODE → ENDIAN.

```mermaid
graph TD
    init["init_capstone()"]
    GlobalDict["capstone_instances = {}"]
    
    init --> GlobalDict
    init --> LoopArch["For ARCH in capstone_modes"]
    
    LoopArch --> CreateArch["capstone_instances[ARCH] = {}"]
    CreateArch --> LoopMode["For MODE in current_arch['MODES']"]
    
    LoopMode --> CreateMode["capstone_instances[ARCH][MODE] = {}"]
    CreateMode --> LoopEndian["For ENDIAN in current_mode['ENDIAN']"]
    
    LoopEndian --> CreateInstance["Cs(arch_val, mode_val + endian_val)"]
    CreateInstance --> Store["Store at [ARCH][MODE][ENDIAN]"]
    
    Store -.->|"Example"| Ex["capstone_instances['X86']['32']['little']<br/>= Cs(CS_ARCH_X86, CS_MODE_32 + CS_MODE_LITTLE_ENDIAN)"]
```

**Sources:** [app/disassemble.py:10-27]()

---

## Output Formatting and Display

After disassembly completes, the backend emits the assembled instructions as a multi-line string. The frontend receives this via the `'disassembled'` event and updates the assembly editor.

### update_disassembled_code() Function

The `update_disassembled_code()` function handles the final step of displaying disassembled code in the assembly editor while maintaining cursor synchronization.

**Key Operations:**

| Step | Code | Purpose |
|------|------|---------|
| 1. Set mutex lock | `mutex_lock = true` | Prevent infinite update loops between editors |
| 2. Update assembly editor | `asm_editor.setValue(code, 1)` | Display disassembled code (1 = select all, move cursor to end) |
| 3. Synchronize cursor | `asm_editor.selection.moveTo(cur_line, 0)` | Move assembly editor cursor to match machine code editor line |
| 4. Release mutex lock | `mutex_lock = false` | Re-enable mutual updates |
| 5. Show success message | `set_success_message("Code Disassembled")` | Display status in message box |

**Sources:** [app/static/js/disassemble.js:19-27]()

### Line-to-Line Correlation

One of disasm.pro's key features is line-to-line correlation between editors. When disassembling, the cursor position in the machine code editor is preserved in the assembly editor:

```javascript
let cur_line = machine_editor.selection.getCursor().row;
asm_editor.selection.moveTo(cur_line, 0);
```

This allows users to track which assembly instructions correspond to which machine code bytes by maintaining consistent line positions across both editors.

**Sources:** [app/static/js/disassemble.js:23-24]()

---

## Error Handling

The disassembly process includes error handling at both the frontend and backend layers.

### Frontend Error Handling

The frontend silently catches parsing exceptions to avoid disrupting the user experience:

```javascript
try {
    if(document.getElementById('VIEW').value === "1")
        machine_code_parsed = parse_prettified(machine_code)
    else machine_code_parsed = parse_raw(machine_code)
} catch (err) {
    return  // Silently fail on invalid input
}
```

Invalid hexadecimal input (e.g., odd-length strings in prettified mode) causes the parser to throw an exception, which is caught and ignored. This allows users to type without being interrupted by error messages for incomplete input.

**Sources:** [app/static/js/disassemble.js:6-12]()

### Backend Error Handling

The backend catches all exceptions during disassembly and emits them as error events:

```python
try:
    # ... disassembly logic ...
except Exception as e:
    print(e)
    emit('error', str(e).split("(")[0])  # Extract first part of error message
    return
```

The error message is processed with a "super hack" that splits on `"("` to extract only the meaningful portion of Capstone error messages before the technical details.

**Sources:** [app/disassemble.py:31-51]()

---

## Data Structure and State Management

### Machine Code Byte Storage

The disassembly process uses a specific nested list structure to represent machine code:

```javascript
// Example structure:
[
    [0x48, 0xc7, 0xc0, 0x01, 0x00, 0x00, 0x00],  // Line 1: mov rax, 1
    [0x48, 0x89, 0xc7]                            // Line 2: mov rdi, rax
]
```

This structure enables line-to-line correlation by preserving line boundaries during parsing. Each inner array represents one line in the machine code editor.

**Persistence:**

Parsed bytes are stored in `global_settings.machine_code_bytes` (localStorage) to maintain state across page reloads:

```javascript
global_settings.machine_code_bytes = JSON.stringify(machine_code_parsed);
```

**Sources:** [app/static/js/disassemble.js:13]()

### WebSocket Event Structure

The disassembly WebSocket communication uses the following event structure:

**Request Event:** `'disassemble'`
```javascript
socket.emit('disassemble', {
    'code': [
        [0x48, 0xc7, 0xc0],
        [0x48, 0x89, 0xc7]
    ]
})
```

**Response Event:** `'disassembled'`
```javascript
// Backend emits a string of assembly instructions
emit('disassembled', "mov rax, 1\nmov rdi, rax\n")
```

**Error Event:** `'error'`
```javascript
emit('error', "Invalid instruction for architecture")
```

**Sources:** [app/static/js/disassemble.js:15](), [app/disassemble.py:47](), [app/disassemble.py:50]()

---

## Integration Points

### Integration with Settings System

The disassembly process relies on the settings system to determine:
- **ARCH:** CPU architecture (X86, ARM, MIPS, etc.)
- **MODE:** Operating mode (16-bit, 32-bit, 64-bit, ARM/Thumb)
- **ENDIAN:** Byte order (little-endian or big-endian)
- **OFFSET:** Starting address for disassembly (for display purposes)

These settings are retrieved via `get_settings()` which reads from the Flask session. For details on settings management, see [Settings Management](#4.4).

**Sources:** [app/disassemble.py:32]()

### Integration with Multi-Architecture System

The `capstone_instances` dictionary structure mirrors the `capstone_modes` constant structure defined in `app/constants.py`. This parallel structure enables rapid architecture switching without re-initializing Capstone instances.

For details on architecture configuration, see [Multi-Architecture Support](#4.3).

**Sources:** [app/disassemble.py:8-27]()

### Mutex Lock Mechanism

The `mutex_lock` global variable prevents infinite update loops between the assembly and machine code editors:

```mermaid
graph LR
    User["User types in<br/>machine_editor"]
    CheckLock1{"mutex_lock<br/>false?"}
    Disasm["send_machine_update()<br/>Disassemble"]
    UpdateAsm["update_disassembled_code()<br/>Set mutex_lock = true"]
    AsmEditor["Update asm_editor"]
    CheckLock2{"mutex_lock<br/>false?"}
    Assemble["send_asm_update()<br/>Assemble"]
    
    User --> CheckLock1
    CheckLock1 -->|"Yes"| Disasm
    CheckLock1 -->|"No"| Stop1[Stop]
    Disasm --> UpdateAsm
    UpdateAsm --> AsmEditor
    AsmEditor --> CheckLock2
    CheckLock2 -->|"No (locked)"| Stop2[Stop]
    CheckLock2 -.->|"If Yes"| Assemble
    Assemble -.->|"Would trigger<br/>infinite loop"| CheckLock1
```

This mechanism ensures that updating the assembly editor after disassembly does not trigger an assembly operation, which would update the machine code editor, which would trigger another disassembly operation, and so on.

**Sources:** [app/static/js/disassemble.js:20](), [app/static/js/disassemble.js:25]()

---

# Page: Multi-Architecture Support

# Multi-Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assemble.py](app/assemble.py)
- [app/constants.py](app/constants.py)
- [app/disassemble.py](app/disassemble.py)
- [app/static/js/constants.js](app/static/js/constants.js)

</details>



## Purpose and Scope

This document describes the multi-architecture support system in disasm.pro, which enables assembly and disassembly operations across six CPU architectures with various operational modes and endianness configurations. The system maintains parallel architecture definitions on both client and server sides, and manages engine instances for rapid switching between configurations.

For information about how these architecture settings are synchronized and persisted, see [Settings Management](#4.4). For details on how the selected architecture affects assembly operations, see [Assembly Process](#4.1), and for disassembly operations, see [Disassembly Process](#4.2).

---

## Architecture Configuration System

The multi-architecture support system is built on a hierarchical three-tier configuration model:

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        ARCH["Architecture Level<br/>(ARCH)"]
        MODE["Mode Level<br/>(MODE)"]
        ENDIAN["Endianness Level<br/>(ENDIAN)"]
        
        ARCH --> MODE
        MODE --> ENDIAN
    end
    
    subgraph "Example: ARM Configuration"
        ARM_ARCH["ARCH_ARM"]
        ARM_MODE1["MODE_ARM<br/>(32-bit)"]
        ARM_MODE2["MODE_THUMB<br/>(16-bit)"]
        ARM_LE["MODE_LITTLE_ENDIAN"]
        ARM_BE["MODE_BIG_ENDIAN"]
        
        ARM_ARCH --> ARM_MODE1
        ARM_ARCH --> ARM_MODE2
        ARM_MODE1 --> ARM_LE
        ARM_MODE1 --> ARM_BE
        ARM_MODE2 --> ARM_LE
        ARM_MODE2 --> ARM_BE
    end
    
    subgraph "Resulting Instances"
        INST1["ARM + ARM + LE"]
        INST2["ARM + ARM + BE"]
        INST3["ARM + THUMB + LE"]
        INST4["ARM + THUMB + BE"]
    end
    
    ARM_LE --> INST1
    ARM_BE --> INST2
    ARM_LE --> INST3
    ARM_BE --> INST4
```

**Configuration Hierarchy Structure**

Each architecture configuration consists of three nested levels, where each level constrains the available options for the next level. This structure is encoded in nested dictionaries in both Python and JavaScript.

**Sources:** [app/constants.py:4-174](), [app/static/js/constants.js:31-201]()

---

## Supported Architectures

The system supports six CPU architecture families, each with specific mode and endianness options:

| Architecture | Identifier | Supported Modes | Endianness Options | Total Combinations |
|-------------|------------|-----------------|-------------------|-------------------|
| **ARM** | `ARCH_ARM` | ARM (32-bit), THUMB (16-bit) | Little, Big | 4 |
| **ARM64** | `ARCH_ARM64` | ARM (64-bit) | Little only | 1 |
| **MIPS** | `ARCH_MIPS` | MIPS32, MIPS64 | Little, Big | 4 |
| **SPARC** | `ARCH_SPARC` | SPARC32 | Little, Big | 2 |
| **PowerPC** | `ARCH_PPC` | PPC32, PPC64 | Big (32-bit), Little+Big (64-bit) | 3 |
| **x86** | `ARCH_X86` | 16-bit, 32-bit, 64-bit | Little only | 3 |

### Architecture-Specific Details

**ARM Architecture (`ARCH_ARM`)**
- `MODE_ARM`: 32-bit instruction set (Armv8 Aarch32)
- `MODE_THUMB`: 16-bit instruction set for reduced code size
- Both modes support little and big endian

**ARM64 Architecture (`ARCH_ARM64`)**
- `MODE_ARM`: 64-bit instruction set (Armv8 Aarch64)
- Only little endian supported

**MIPS Architecture (`ARCH_MIPS`)**
- `MODE_MIPS32`: 32-bit MIPS instruction set
- `MODE_MIPS64`: 64-bit MIPS instruction set
- Both modes support little and big endian

**SPARC Architecture (`ARCH_SPARC`)**
- `MODE_SPARC32`: 32-bit SPARC instruction set
- Both endianness options supported

**PowerPC Architecture (`ARCH_PPC`)**
- `MODE_PPC32`: 32-bit PowerPC (big endian only)
- `MODE_PPC64`: 64-bit PowerPC (little and big endian)

**x86 Architecture (`ARCH_X86`)**
- `MODE_16`: 16-bit real mode
- `MODE_32`: 32-bit protected mode
- `MODE_64`: 64-bit long mode
- All modes are little endian only

**Sources:** [app/constants.py:4-174](), [app/constants.py:176-346](), [app/static/js/constants.js:31-201]()

---

## Constant Definitions

Architecture support is defined through parallel constant dictionaries on both client and server sides. These dictionaries map symbolic names to numeric values used by the Keystone and Capstone engines.

### Server-Side Constants

The Python backend defines two primary dictionaries in `constants.py`:

```mermaid
graph LR
    subgraph "constants.py"
        KM["keystone_modes<br/>dictionary"]
        CM["capstone_modes<br/>dictionary"]
    end
    
    subgraph "Dictionary Structure"
        ARCH_KEY["'ARCH_X'"]
        VAL["'VAL': numeric_constant"]
        MODES["'MODES': nested_dict"]
        DESC["'DESCRIPTION': string"]
        ENDIAN["'ENDIAN': nested_dict"]
    end
    
    subgraph "Keystone Imports"
        KS_ARCH["KS_ARCH_*"]
        KS_MODE["KS_MODE_*"]
    end
    
    subgraph "Capstone Imports"
        CS_ARCH["CS_ARCH_*"]
        CS_MODE["CS_MODE_*"]
    end
    
    KM --> ARCH_KEY
    ARCH_KEY --> VAL
    ARCH_KEY --> MODES
    MODES --> DESC
    MODES --> ENDIAN
    
    KS_ARCH --> VAL
    KS_MODE --> VAL
    CS_ARCH --> VAL
    CS_MODE --> VAL
```

**keystone_modes Dictionary Structure**

The `keystone_modes` dictionary maps architecture names to Keystone engine constants:

- **Top Level**: Architecture identifier (e.g., `'ARCH_ARM'`)
  - `'VAL'`: Keystone architecture constant (e.g., `KS_ARCH_ARM`)
  - `'MODES'`: Dictionary of available modes
    - **Mode Level**: Mode identifier (e.g., `'MODE_ARM'`)
      - `'VAL'`: Keystone mode constant (e.g., `KS_MODE_ARM`)
      - `'DESCRIPTION'`: Human-readable description
      - `'ENDIAN'`: Dictionary of endianness options
        - **Endian Level**: Endian identifier (e.g., `'MODE_LITTLE_ENDIAN'`)
          - `'VAL'`: Keystone endian constant (e.g., `KS_MODE_LITTLE_ENDIAN`)
          - `'DESCRIPTION'`: Human-readable description

**capstone_modes Dictionary Structure**

The `capstone_modes` dictionary follows an identical structure but uses Capstone constants (`CS_ARCH_*`, `CS_MODE_*`) instead of Keystone constants.

**Sources:** [app/constants.py:1-2](), [app/constants.py:4-174](), [app/constants.py:176-346]()

### Client-Side Constants

The JavaScript client maintains a mirrored constant definition system in `constants.js`:

```mermaid
graph TB
    subgraph "constants.js"
        KS_DEFS["Keystone Constant Definitions<br/>Lines 1-29"]
        JS_KM["keystone_modes Object<br/>Lines 31-201"]
    end
    
    subgraph "Constant Examples"
        KS_ARCH_ARM["KS_ARCH_ARM = 1"]
        KS_MODE_ARM["KS_MODE_ARM = 1"]
        KS_MODE_LE["KS_MODE_LITTLE_ENDIAN = 0"]
        KS_MODE_BE["KS_MODE_BIG_ENDIAN = 1073741824"]
    end
    
    subgraph "Mirror Relationship"
        PY_CONST["Python constants.py"]
        JS_CONST["JavaScript constants.js"]
        SYNC["Must remain<br/>synchronized"]
    end
    
    KS_DEFS --> KS_ARCH_ARM
    KS_DEFS --> KS_MODE_ARM
    KS_DEFS --> KS_MODE_LE
    KS_DEFS --> KS_MODE_BE
    
    KS_ARCH_ARM --> JS_KM
    KS_MODE_ARM --> JS_KM
    
    PY_CONST -.->|"mirrors"| JS_CONST
    JS_CONST -.->|"synchronized with"| PY_CONST
    PY_CONST --> SYNC
    JS_CONST --> SYNC
```

**Client-Side Constant Definitions**

Lines 1-29 of `constants.js` define individual Keystone constants as JavaScript variables. These numeric values must match the Keystone library's definitions exactly.

The `keystone_modes` object (lines 31-201) mirrors the Python `keystone_modes` dictionary structure, enabling the client to understand which modes and endianness options are available for each architecture.

**Sources:** [app/static/js/constants.js:1-29](), [app/static/js/constants.js:31-201]()

---

## Instance Management

The system uses different strategies for managing Keystone and Capstone engine instances.

### Capstone Instance Pre-Initialization

Capstone instances are pre-initialized for all possible architecture/mode/endianness combinations during application startup:

```mermaid
graph TB
    subgraph "Initialization Flow"
        INIT["init_capstone() called"]
        GLOBAL["capstone_instances = {}"]
        LOOP_ARCH["Iterate architectures"]
        LOOP_MODE["Iterate modes"]
        LOOP_ENDIAN["Iterate endianness"]
        CREATE["Create Cs() instance"]
        STORE["Store in nested dict"]
    end
    
    subgraph "Instance Storage Structure"
        CI["capstone_instances"]
        ARCH_DICT["[ARCH]"]
        MODE_DICT["[MODE]"]
        ENDIAN_INST["[ENDIAN] = Cs()"]
    end
    
    subgraph "Capstone Instance Creation"
        CS_INIT["Cs(arch_val, mode_val + endian_val)"]
        ARCH_VAL["current_arch['VAL']"]
        MODE_VAL["current_mode['VAL']"]
        ENDIAN_VAL["current_endian['VAL']"]
    end
    
    INIT --> GLOBAL
    GLOBAL --> LOOP_ARCH
    LOOP_ARCH --> LOOP_MODE
    LOOP_MODE --> LOOP_ENDIAN
    LOOP_ENDIAN --> CREATE
    CREATE --> STORE
    
    CI --> ARCH_DICT
    ARCH_DICT --> MODE_DICT
    MODE_DICT --> ENDIAN_INST
    
    CREATE --> CS_INIT
    ARCH_VAL --> CS_INIT
    MODE_VAL --> CS_INIT
    ENDIAN_VAL --> CS_INIT
```

**init_capstone() Function**

The `init_capstone()` function in [app/disassemble.py:10-27]() performs three nested iterations:

1. **Architecture Iteration**: Loops through all keys in `capstone_modes`
2. **Mode Iteration**: For each architecture, loops through available modes
3. **Endianness Iteration**: For each mode, loops through available endianness options

For each combination, a `Cs()` instance is created with combined mode flags and stored in the nested `capstone_instances` dictionary. The mode and endianness values are bitwise-OR'ed together (`current_mode['VAL'] + current_endian['VAL']`) before passing to the Capstone constructor.

**Access Pattern**

Instances are accessed using three-level dictionary indexing:
```python
current_capstone = capstone_instances[ARCH][MODE][ENDIAN]
```

This pattern appears in [app/disassemble.py:34]().

**Sources:** [app/disassemble.py:8](), [app/disassemble.py:10-27](), [app/disassemble.py:34]()

### Keystone Instance On-Demand Creation

Unlike Capstone, Keystone instances are created on-demand during assembly operations:

```mermaid
graph TB
    subgraph "Assembly Request Flow"
        REQ["assemble() called"]
        GET_SET["get_settings()"]
        LOOKUP["Lookup arch/mode/endian"]
        CREATE["Create Ks() instance"]
        ASSEMBLE["Execute asm_new()"]
    end
    
    subgraph "Settings Retrieval"
        ARCH_SET["current_settings['ARCH']"]
        MODE_SET["current_settings['MODE']"]
        ENDIAN_SET["current_settings['ENDIAN']"]
    end
    
    subgraph "Keystone Construction"
        KS_LOOKUP["keystone_modes navigation"]
        ARCH_VAL["current_arch['VAL']"]
        MODE_VAL["current_mode['VAL']"]
        ENDIAN_VAL["current_endian['VAL']"]
        KS_NEW["Ks(arch, mode+endian)"]
    end
    
    REQ --> GET_SET
    GET_SET --> ARCH_SET
    GET_SET --> MODE_SET
    GET_SET --> ENDIAN_SET
    
    ARCH_SET --> LOOKUP
    MODE_SET --> LOOKUP
    ENDIAN_SET --> LOOKUP
    
    LOOKUP --> KS_LOOKUP
    KS_LOOKUP --> ARCH_VAL
    KS_LOOKUP --> MODE_VAL
    KS_LOOKUP --> ENDIAN_VAL
    
    ARCH_VAL --> CREATE
    MODE_VAL --> CREATE
    ENDIAN_VAL --> CREATE
    
    CREATE --> KS_NEW
    KS_NEW --> ASSEMBLE
```

**On-Demand Creation in assemble() Handler**

The `assemble()` function in [app/assemble.py:38-65]() retrieves current settings and navigates the `keystone_modes` dictionary to extract the appropriate constants. A new `Ks()` instance is created for each assembly request at [app/assemble.py:58]().

**Commented Pre-Initialization Code**

Lines 12-31 in `app/assemble.py` contain commented-out code for pre-initializing Keystone instances similar to Capstone. This was likely disabled due to the specific requirements of line-by-line assembly with label support (see comment at [app/assemble.py:49-52]()).

**Sources:** [app/assemble.py:9](), [app/assemble.py:12-31](), [app/assemble.py:38-65](), [app/assemble.py:54-58]()

---

## Configuration Selection Process

The selection of the appropriate engine instance is driven by user settings stored in Flask sessions:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend<br/>(constants.js)"
    participant Backend as "Backend Handler<br/>(assemble.py/disassemble.py)"
    participant Settings as "get_settings()<br/>(settings.py)"
    participant Constants as "Constants<br/>(constants.py)"
    participant Engine as "Keystone/Capstone<br/>Instance"
    
    User->>Frontend: "Select ARCH/MODE/ENDIAN"
    Frontend->>Backend: "emit('update_settings')"
    Backend->>Settings: "Store in Flask session"
    
    Note over User,Engine: Later: User performs operation
    
    User->>Frontend: "Type assembly/machine code"
    Frontend->>Backend: "emit('assemble'/'disassemble')"
    Backend->>Settings: "get_settings()"
    Settings-->>Backend: "{'ARCH': ..., 'MODE': ..., 'ENDIAN': ...}"
    
    Backend->>Constants: "Navigate keystone_modes/capstone_modes"
    Constants-->>Backend: "Retrieve arch, mode, endian values"
    
    alt Disassembly (Pre-initialized)
        Backend->>Engine: "capstone_instances[ARCH][MODE][ENDIAN]"
        Engine-->>Backend: "Existing Cs() instance"
    else Assembly (On-demand)
        Backend->>Engine: "Create new Ks(arch, mode+endian)"
        Engine-->>Backend: "New Ks() instance"
    end
    
    Backend->>Engine: "Execute asm_new()/disasm()"
    Engine-->>Backend: "Result"
    Backend-->>Frontend: "emit('assembled'/'disassembled')"
    Frontend-->>User: "Display result"
```

**Configuration Lookup Process**

1. **Settings Retrieval**: Both `assemble()` and `disassemble()` handlers call `get_settings()` to retrieve the current session configuration.

2. **Dictionary Navigation**: The handler navigates the `keystone_modes` or `capstone_modes` dictionary using the retrieved settings as keys:
   - First level: `keystone_modes[current_settings['ARCH']]`
   - Second level: `current_arch['MODES'][current_settings['MODE']]`
   - Third level: `current_mode['ENDIAN'][current_settings['ENDIAN']]`

3. **Value Extraction**: The `'VAL'` fields at each level contain the numeric constants required by the engines.

4. **Instance Selection/Creation**:
   - **Disassembly**: Direct dictionary lookup in pre-initialized instances
   - **Assembly**: Create new instance with extracted values

**Sources:** [app/assemble.py:41-58](), [app/disassemble.py:32-34]()

---

## Mode Value Combining

Both Keystone and Capstone engines accept combined mode values through bitwise operations:

```mermaid
graph LR
    subgraph "Mode Combination"
        BASE["Base Mode Value"]
        ENDIAN["Endianness Value"]
        COMBINE["Bitwise OR (+)"]
        FINAL["Final Mode Value"]
    end
    
    subgraph "Example: ARM 32-bit Big Endian"
        ARM_MODE["KS_MODE_ARM = 1"]
        ARM_BE["KS_MODE_BIG_ENDIAN = 1073741824"]
        ARM_RESULT["Combined = 1073741825"]
    end
    
    subgraph "Example: x86 64-bit Little Endian"
        X86_64["KS_MODE_64 = 8"]
        X86_LE["KS_MODE_LITTLE_ENDIAN = 0"]
        X86_RESULT["Combined = 8"]
    end
    
    BASE --> COMBINE
    ENDIAN --> COMBINE
    COMBINE --> FINAL
    
    ARM_MODE --> ARM_RESULT
    ARM_BE --> ARM_RESULT
    
    X86_64 --> X86_RESULT
    X86_LE --> X86_RESULT
```

**Combining Operation**

The mode and endianness values are combined using the addition operator, which functions as a bitwise OR for these flag values:

- **Assembly**: `current_mode['VAL'] + current_endian['VAL']` ([app/assemble.py:58]())
- **Disassembly**: `current_mode['VAL'] + current_endian['VAL']` ([app/disassemble.py:27]())

The endianness constants are designed with high-bit flags (e.g., `KS_MODE_BIG_ENDIAN = 1073741824` = `0x40000000`) that don't conflict with mode value bits, allowing safe combination.

**Sources:** [app/assemble.py:58](), [app/disassemble.py:27](), [app/static/js/constants.js:11-12]()

---

## Client-Server Synchronization

The architecture definitions must remain synchronized between client and server to ensure consistent behavior:

| Aspect | Client (JavaScript) | Server (Python) | Synchronization Method |
|--------|-------------------|-----------------|------------------------|
| **Constant Values** | Individual variables | Imported from Keystone/Capstone | Manual verification |
| **Structure** | `keystone_modes` object | `keystone_modes`/`capstone_modes` dicts | Identical nested structure |
| **Purpose** | UI population, validation | Engine initialization, execution | Settings exchange via WebSocket |
| **Updates** | Manual code changes | Automatic (imported from libraries) | Developer responsibility |

**Critical Synchronization Points**

1. **Numeric Values**: JavaScript constants ([app/static/js/constants.js:1-29]()) must match Keystone library values
2. **Architecture Keys**: Dictionary/object keys must be identical strings on both sides
3. **Nested Structure**: The three-level hierarchy must be maintained consistently
4. **Description Strings**: Used for UI display, should be user-friendly and consistent

**Maintenance Considerations**

When adding support for a new architecture or mode:
1. Update `keystone_modes` in [app/constants.py]()
2. Update `capstone_modes` in [app/constants.py]()
3. Update constant definitions in [app/static/js/constants.js:1-29]()
4. Update `keystone_modes` object in [app/static/js/constants.js:31-201]()
5. Test both assembly and disassembly operations

**Sources:** [app/constants.py:4-346](), [app/static/js/constants.js:1-201]()

---

# Page: Settings Management

# Settings Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/settings.py](app/settings.py)
- [app/static/js/index.js](app/static/js/index.js)

</details>



## Purpose and Scope

This document describes the settings management system in disasm.pro, which controls how user configuration options (architecture, mode, endianness, and offset) are stored, synchronized, and applied. The system maintains settings in two locations—client-side `localStorage` and server-side Flask session—and ensures they remain synchronized through WebSocket communication.

For information about how these settings determine which assembly/disassembly engine instances are used, see [Multi-Architecture Support](#4.3). For details on the WebSocket communication layer, see [Real-Time Communication](#3.3).

---

## Settings Structure

The system manages four core settings that configure the assembly/disassembly behavior:

| Setting | Purpose | Example Values | Scope |
|---------|---------|----------------|-------|
| `ARCH` | CPU architecture | `ARCH_X86`, `ARCH_ARM`, `ARCH_MIPS` | Both client and server |
| `MODE` | Architecture-specific mode | `MODE_64`, `MODE_32`, `MODE_THUMB` | Both client and server |
| `ENDIAN` | Byte order | `MODE_LITTLE_ENDIAN`, `MODE_BIG_ENDIAN` | Both client and server |
| `OFFSET` | Base address for disassembly | `0x0`, `0x1000`, `0x400000` | Both client and server |
| `VIEW` | Output format preference | `1` (prettified), `0` (raw) | Client only |

The settings skeleton is defined in [app/static/js/index.js:2]():

```javascript
const settings_skeleton = {'ARCH' : '', 'MODE' : '', 'ENDIAN' : '', 'OFFSET' : ''}
```

**Sources:** [app/static/js/index.js:1-233]()

---

## Dual Storage Architecture

Settings are maintained in two separate storage locations to serve different purposes:

```mermaid
graph TB
    subgraph ClientSide["Client-Side Storage"]
        localStorage["localStorage<br/>(Browser API)"]
        globalSettings["global_settings<br/>(Reference to localStorage)"]
        
        localStorage --> globalSettings
    end
    
    subgraph ServerSide["Server-Side Storage"]
        flaskSession["session<br/>(Flask Session Dict)"]
        settingsKey["session['settings']<br/>(Settings Dict)"]
        
        flaskSession --> settingsKey
    end
    
    subgraph Persistence["Persistence Layer"]
        browserDB["Browser IndexedDB<br/>(Automatic)"]
        filesystem["Flask Session Files<br/>(flask_session/)"]
        
        localStorage -.->|"Persists to"| browserDB
        flaskSession -.->|"Persists to"| filesystem
    end
    
    subgraph SyncMechanism["Synchronization"]
        wsUpdate["WebSocket Event<br/>'update_settings'"]
        wsGet["WebSocket Event<br/>'get_settings'"]
        
        globalSettings -->|"Sends via"| wsUpdate
        wsUpdate --> settingsKey
        settingsKey -->|"Requests via"| wsGet
        wsGet --> globalSettings
    end
    
    subgraph StoredData["Additional Client Data"]
        asmCode["global_settings.asm_code"]
        machineCode["global_settings.machine_code"]
        machineBytes["global_settings.machine_code_bytes"]
        lastFocus["global_settings.last_focus"]
    end
    
    globalSettings --> asmCode
    globalSettings --> machineCode
    globalSettings --> machineBytes
    globalSettings --> lastFocus
```

### Client-Side Storage (localStorage)

The client maintains settings in the browser's `localStorage` API, referenced as `global_settings` [app/static/js/index.js:4](). This storage persists across browser sessions and stores:

- **Core settings**: ARCH, MODE, ENDIAN, OFFSET, VIEW
- **Editor content**: `asm_code`, `machine_code`, `machine_code_bytes`
- **UI state**: `last_focus` (which editor was last modified)

Initialization occurs in `init_settings()` [app/static/js/index.js:71-112](), which checks if `global_settings.ARCH` is undefined to determine if this is a new session [app/static/js/index.js:73]().

### Server-Side Storage (Flask Session)

The server stores settings in Flask's session dictionary at `session['settings']` [app/settings.py:15](). This storage:

- Uses filesystem-based session storage (Flask-Session)
- Persists across HTTP requests for the same session
- Determines which Keystone/Capstone engine instance to use
- Contains only the four core settings (ARCH, MODE, ENDIAN, OFFSET)

The server retrieves settings via `get_settings()` [app/settings.py:19-23](), which emits a `get_settings` event if the session is uninitialized [app/settings.py:21]().

**Sources:** [app/static/js/index.js:4](), [app/static/js/index.js:71-112](), [app/settings.py:1-25]()

---

## Settings Synchronization Flow

Settings synchronization follows a request-response pattern using WebSocket events:

```mermaid
sequenceDiagram
    participant User
    participant Dropdown as "HTML Dropdown<br/>(ARCH/MODE/ENDIAN)"
    participant Handler as "Event Handler<br/>(arch_update/mode_update)"
    participant UpdateFunc as "update_settings_to_server()"
    participant Socket as "SocketIO Connection"
    participant ServerHandler as "update_settings()<br/>(app/settings.py)"
    participant Session as "Flask session['settings']"
    
    User->>Dropdown: "Change setting"
    Dropdown->>Handler: "change event"
    Handler->>Handler: "Update global_settings[key]"
    Handler->>UpdateFunc: "Call"
    
    UpdateFunc->>UpdateFunc: "Build settings_skeleton dict"
    UpdateFunc->>Socket: "emit('update_settings', dict)"
    
    Socket->>ServerHandler: "Receive event"
    ServerHandler->>Session: "session['settings'] = copy.copy(options)"
    ServerHandler-->>Socket: "Return"
    
    UpdateFunc->>UpdateFunc: "Check last_focus"
    alt "last_focus == 0"
        UpdateFunc->>Socket: "send_asm_update()"
    else "last_focus == 1"
        UpdateFunc->>Socket: "send_machine_update()"
    end
```

### Update Process

When a user modifies a setting through the UI:

1. **Event Detection**: Change event listener fires [app/static/js/index.js:25-43]()
2. **Local Update**: Setting-specific update function modifies `global_settings` (e.g., `arch_update()` [app/static/js/index.js:174-197]())
3. **Cascading Updates**: Dependent settings are updated (see next section)
4. **Server Synchronization**: `update_settings_to_server()` is called [app/static/js/index.js:114-126]()
5. **WebSocket Emit**: Settings are sent via `socket.emit('update_settings', current_settings)` [app/static/js/index.js:121]()
6. **Server Reception**: `update()` handler receives and stores settings [app/settings.py:12-17]()
7. **Re-process Content**: Based on `last_focus`, either assembly or disassembly is triggered [app/static/js/index.js:123-125]()

### Initialization Request

When the server needs settings but finds an uninitialized session:

1. **Missing Check**: `get_settings()` detects missing settings [app/settings.py:20]()
2. **Request Emit**: Server emits `get_settings` event [app/settings.py:21]()
3. **Client Response**: Client's `get_settings` listener calls `update_settings_to_server()` [app/static/js/index.js:17]()
4. **Settings Sent**: Current client settings are transmitted to server

**Sources:** [app/static/js/index.js:25-43](), [app/static/js/index.js:114-126](), [app/settings.py:12-23]()

---

## Cascading Dependencies

Settings have hierarchical dependencies where changing a parent setting triggers updates to child settings:

```mermaid
graph TD
    ARCH["ARCH Selection<br/>(e.g., ARCH_X86)"]
    MODE["MODE Selection<br/>(e.g., MODE_64)"]
    ENDIAN["ENDIAN Selection<br/>(e.g., MODE_LITTLE_ENDIAN)"]
    
    ArchUpdate["arch_update(ARCH)<br/>line 174"]
    ModeUpdate["mode_update(MODE)<br/>line 145"]
    EndianUpdate["endian_update(ENDIAN)<br/>line 137"]
    
    ArchConst["keystone_modes[ARCH]['MODES']<br/>line 177"]
    ModeConst["current_mode['ENDIAN']<br/>line 155"]
    
    ModeDropdown["MODE Dropdown<br/>Rebuild Options"]
    EndianDropdown["ENDIAN Dropdown<br/>Rebuild Options"]
    
    ARCH --> ArchUpdate
    ArchUpdate --> ArchConst
    ArchConst --> ModeDropdown
    
    ArchUpdate -->|"Current MODE invalid?"| ModeUpdate
    MODE --> ModeUpdate
    
    ModeUpdate --> ModeConst
    ModeConst --> EndianDropdown
    
    ModeUpdate -->|"Current ENDIAN invalid?"| EndianUpdate
    ENDIAN --> EndianUpdate
    
    style ArchUpdate fill:#f9f9f9
    style ModeUpdate fill:#f9f9f9
    style EndianUpdate fill:#f9f9f9
```

### Architecture → Mode Dependency

When the architecture changes [app/static/js/index.js:174-197]():

1. Update `global_settings['ARCH']` [app/static/js/index.js:175]()
2. Retrieve available modes from `keystone_modes[ARCH]['MODES']` [app/static/js/index.js:177-179]()
3. Clear MODE dropdown using `clear_option_element('MODE')` [app/static/js/index.js:183]()
4. Populate MODE dropdown with architecture-specific modes [app/static/js/index.js:185-190]()
5. If current MODE is invalid for new architecture, call `mode_update(current_arch_modes[0])` [app/static/js/index.js:192-193]()

### Mode → Endianness Dependency

When the mode changes [app/static/js/index.js:145-172]():

1. Update `global_settings['MODE']` [app/static/js/index.js:151]()
2. Retrieve available endianness options from `current_mode['ENDIAN']` [app/static/js/index.js:153-155]()
3. Clear ENDIAN dropdown [app/static/js/index.js:157]()
4. Populate ENDIAN dropdown with mode-specific options [app/static/js/index.js:159-164]()
5. If current ENDIAN is invalid for new mode, call `endian_update(current_mode_endians[0])` [app/static/js/index.js:166-167]()

### Validation and Fallbacks

The system handles invalid configurations by:

- Checking if the current setting value is in the new valid set [app/static/js/index.js:192](), [app/static/js/index.js:166]()
- Automatically selecting the first valid option if invalid [app/static/js/index.js:193](), [app/static/js/index.js:167]()
- Preventing empty selections caused by UI library bugs [app/static/js/index.js:138-139](), [app/static/js/index.js:146-147]()

**Sources:** [app/static/js/index.js:128-197](), [app/static/js/constants.js]()

---

## Initialization Process

The settings initialization follows a specific sequence to ensure proper state:

```mermaid
stateDiagram-v2
    [*] --> CheckLocalStorage: "Body onload<br/>line 10"
    
    CheckLocalStorage --> InitDefaults: "global_settings.ARCH<br/>is undefined"
    CheckLocalStorage --> LoadExisting: "Settings exist"
    
    InitDefaults --> SetDefaults: "Set default_settings<br/>line 74"
    SetDefaults --> CopyToStorage: "Copy to global_settings<br/>line 76-78"
    CopyToStorage --> SetDefaultContent: "Set asm_code, machine_code<br/>line 80-83"
    
    LoadExisting --> InitEditors: "Use existing settings"
    SetDefaultContent --> InitEditors
    
    InitEditors --> CreateAsmEditor: "ace.edit('asm_editor')<br/>line 88"
    CreateAsmEditor --> CreateMachineEditor: "ace.edit('machine_editor')<br/>line 96"
    CreateMachineEditor --> SyncLocal: "sync_settings_local()<br/>line 107"
    
    SyncLocal --> SetARCH: "Set ARCH dropdown"
    SetARCH --> TriggerArchUpdate: "arch_update()"
    TriggerArchUpdate --> SetMODE: "Set MODE dropdown"
    SetMODE --> TriggerModeUpdate: "mode_update()"
    TriggerModeUpdate --> SetENDIAN: "Set ENDIAN dropdown"
    SetENDIAN --> SetOFFSET: "Set OFFSET input"
    SetOFFSET --> SetVIEW: "Set VIEW dropdown"
    
    SetVIEW --> UpdateServer: "update_settings_to_server()<br/>line 109"
    UpdateServer --> ShowMessage: "Set 'Initialized' message<br/>line 111"
    ShowMessage --> [*]: "Ready"
```

### Default Settings

For new sessions, the following defaults are applied [app/static/js/index.js:74]():

| Setting | Default Value | Rationale |
|---------|---------------|-----------|
| ARCH | `ARCH_X86` | Most common architecture for CTF/reverse engineering |
| MODE | `MODE_64` | Modern 64-bit systems are prevalent |
| ENDIAN | `MODE_LITTLE_ENDIAN` | x86/x64 use little endian |
| OFFSET | `0x0` | Standard base address |
| VIEW | `1` | Prettified hex format is more readable |

Additionally, sample content is provided [app/static/js/index.js:80-82]():
- **Assembly Code**: `mov rax, 0x0\n`
- **Machine Code**: `48 C7 C0 00 00 00 00\n`
- **Machine Code Bytes**: `[[0x48, 0xC7, 0xC0, 0x00, 0x00, 0x00, 0x00]]`

### Synchronization to UI

The `sync_settings_local()` function [app/static/js/index.js:203-219]() ensures UI elements reflect stored settings:

1. Set ARCH dropdown value [app/static/js/index.js:205]()
2. Call `arch_update()` to cascade MODE options [app/static/js/index.js:206]()
3. Set MODE dropdown value [app/static/js/index.js:208]()
4. Call `mode_update()` to cascade ENDIAN options [app/static/js/index.js:209]()
5. Set remaining dropdown values (ENDIAN, OFFSET, VIEW) [app/static/js/index.js:211-218]()

This cascade ensures that dropdown options are populated before values are set, preventing invalid states.

**Sources:** [app/static/js/index.js:71-112](), [app/static/js/index.js:203-219]()

---

## State Persistence

The system maintains state across different scopes:

### Browser Session Persistence

Client-side `localStorage` provides persistence across:
- Browser tab reloads
- Browser window closures
- System restarts (data survives indefinitely)

All settings and editor content remain available when the user returns to the application [app/static/js/index.js:4]().

### Server Session Persistence

Server-side Flask session provides persistence across:
- HTTP/WebSocket requests within the same session
- Server restarts (if filesystem session storage is used)

Session cookies identify the user's session, and settings are retrieved from disk [app/settings.py:15]().

### Mutex Lock for Editor Updates

A `mutex_lock` flag prevents infinite update loops between editors [app/static/js/index.js:8]():

```javascript
let mutex_lock = false;
```

When updating an editor's content programmatically:
1. Set `mutex_lock = true`
2. Call `editor.session.setValue()`
3. Set `mutex_lock = false`

The `change` event handlers check this lock [app/static/js/index.js:52](), [app/static/js/index.js:59]() and return early if set, preventing the system from interpreting programmatic updates as user edits.

### Last Focus Tracking

The `last_focus` setting tracks which editor was last modified [app/static/js/index.js:83]():
- `0`: Assembly editor was last modified
- `1`: Machine code editor was last modified

This determines whether to trigger assembly or disassembly when settings change [app/static/js/index.js:123-125](), ensuring the user's intended workflow continues after configuration updates.

**Sources:** [app/static/js/index.js:8](), [app/static/js/index.js:50-62](), [app/static/js/index.js:83](), [app/settings.py:15]()

---

## Settings Impact on Engine Selection

While this document focuses on settings management mechanisms, the configured settings directly impact which engine instances are used. The server-side `get_settings()` function [app/settings.py:19-23]() is called by both assembly and disassembly handlers to determine:

- Which pre-initialized Keystone instance to use for assembly
- Which pre-initialized Capstone instance to use for disassembly
- The base address (OFFSET) for address calculations in disassembly

For details on how these settings map to engine instances, see [Multi-Architecture Support](#4.3).

**Sources:** [app/settings.py:19-23](), [app/assemble.py](), [app/disassemble.py]()

---

# Page: User Interface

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

# Page: Main Interface Layout

# Main Interface Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/index/index.html](app/index/index.html)
- [app/static/css/index.css](app/static/css/index.css)

</details>



## Purpose and Scope

This document describes the HTML structure and visual layout of disasm.pro's main user interface. It covers the three-tier layout structure (header, content area, footer), the arrangement of configuration controls, and the dual-editor panes. For details on how the Ace Editor instances are configured and managed, see [Code Editors](#5.2). For information about the CSS styling system and dark theme, see [Styling System](#5.3).

---

## HTML Document Structure

The main interface is defined in a single HTML file that loads external CSS frameworks, custom stylesheets, and JavaScript libraries. The document follows a three-tier vertical layout pattern with distinct functional areas.

### Document Head and Resource Loading

The HTML document loads the following resources in order:

| Resource Type | File Path | Purpose |
|--------------|-----------|---------|
| CSS Framework | `static/css/libs/w3.css` | W3.CSS base styles |
| Custom Theme | `static/css/dark.css` | Dark theme overrides |
| Component Styles | `static/css/beanstalk.css` | Dropdown component styles |
| Layout Styles | `static/css/index.css` | Main layout and custom styles |
| Ace Editor | `static/js/libs/ace/src-min-noconflict/ace.js` | Code editor engine |
| EasyDropdown | `static/js/libs/easydropdown/easydropdown.js` | Dropdown UI component |
| Socket.IO | `https://cdnjs.cloudflare.com/ajax/libs/socket.io/4.5.4/socket.io.js` | WebSocket client library |

**Sources:** [app/index/index.html:4-12]()

### Three-Tier Layout Structure

The interface is divided into three horizontal sections, each contained within dedicated container divs:

```mermaid
graph TB
    Body["body"]
    OuterDiv["Outer div (unnamed)"]
    
    Body --> OuterDiv
    
    OuterDiv --> Header["div.headercontainer<br/>Configuration Controls"]
    OuterDiv --> Content["Unnamed div<br/>Editor Container"]
    OuterDiv --> Footer["div.bottomcontainer<br/>Status Display"]
    
    Header --> HeaderComponents["5 control elements"]
    Content --> SplitPane["div.w3-row-padding<br/>Split Pane Layout"]
    Footer --> FooterComponents["Filler + Message Box"]
    
    SplitPane --> LeftEditor["div.w3-col (50%)<br/>Assembly Editor"]
    SplitPane --> RightEditor["div.w3-col (50%)<br/>Machine Code Editor"]
    
    LeftEditor --> AsmEditor["div#asm_editor.editor.w3-card"]
    RightEditor --> MachEditor["div#machine_editor.editor.w3-card"]
    
    Footer --> Filler["div#filler"]
    Footer --> MsgBox["div#msg-box.w3-code.errorbox"]
```

**Sources:** [app/index/index.html:14-70]()

---

## Header Container - Configuration Controls

The `headercontainer` div houses five configuration controls arranged horizontally using flexbox. Each control is wrapped in an unnamed `div` element and positioned with equal spacing.

### Control Elements

The following table documents each control element in left-to-right order:

| Control ID | Element Type | Purpose | Default Value | Options |
|-----------|--------------|---------|---------------|---------|
| `ARCH` | `<select>` | Architecture selection | `ARCH_X86` | x86, ARM, ARM64, MIPS, PowerPC, SPARC |
| `MODE` | `<select>` | Mode selection | Dynamically populated | Architecture-dependent modes |
| `ENDIAN` | `<select>` | Endianness selection | Dynamically populated | Little/Big endian |
| `OFFSET` | `<input>` | Base address offset | `0x0` | User-provided hex value |
| `VIEW` | `<select>` | Output format selection | `1` (Prettified) | Prettified, Raw String |

**Sources:** [app/index/index.html:16-46]()

### Header Layout Structure

```mermaid
graph LR
    HeaderContainer["div.headercontainer<br/>(flexbox, space-around)"]
    
    HeaderContainer --> Div1["div"]
    HeaderContainer --> Div2["div.custom-mode"]
    HeaderContainer --> Div3["div"]
    HeaderContainer --> Div4["div"]
    HeaderContainer --> Div5["div"]
    
    Div1 --> ARCH["select#ARCH<br/>6 option elements"]
    Div2 --> MODE["select#MODE<br/>(populated dynamically)"]
    Div3 --> ENDIAN["select#ENDIAN<br/>(populated dynamically)"]
    Div4 --> OffsetGroup["label + input#OFFSET"]
    Div5 --> VIEW["select#VIEW.simple-style-inputs.w3-select<br/>2 option elements"]
```

**Sources:** [app/index/index.html:16-46](), [app/static/css/index.css:112-116]()

### Architecture Dropdown Structure

The `ARCH` dropdown is the only control with statically-defined options. Each architecture is represented by a value matching the constant names used in the backend:

```mermaid
graph TB
    ARCH["select#ARCH"]
    
    ARCH --> Opt1["option[value='ARCH_X86']<br/>'Arch: x86'"]
    ARCH --> Opt2["option[value='ARCH_ARM']<br/>'Arch: ARM'"]
    ARCH --> Opt3["option[value='ARCH_ARM64']<br/>'Arch: ARM64'"]
    ARCH --> Opt4["option[value='ARCH_MIPS']<br/>'Arch: MIPS'"]
    ARCH --> Opt5["option[value='ARCH_PPC']<br/>'Arch: PowerPC'"]
    ARCH --> Opt6["option[value='ARCH_SPARC']<br/>'Arch: Sparc'"]
```

**Sources:** [app/index/index.html:18-25]()

### Offset Input Field

The `OFFSET` control is unique as it combines a label and text input field within a fixed-size container:

- Container: 220px × 50px fixed dimensions
- Label: "Base: " with custom styling (white text, shadow, 17px font)
- Input: 70% width, inherits dropdown styling via `edd-head edd-root simple-style-inputs w3-select` classes
- Default value: `0x0`

**Sources:** [app/index/index.html:36-39]()

---

## Content Area - Split Editor Layout

The content area occupies the majority of the viewport and contains two Ace Editor instances arranged side-by-side in a 50/50 split.

### Split Pane Structure

The split pane uses W3.CSS grid classes for responsive layout:

```mermaid
graph TB
    ContentDiv["Unnamed div<br/>(content container)"]
    
    ContentDiv --> RowPadding["div.w3-row-padding<br/>(adds gutter padding)"]
    
    RowPadding --> LeftCol["div.w3-col<br/>style='width:50%'"]
    RowPadding --> RightCol["div.w3-col<br/>style='width:50%'"]
    
    LeftCol --> AsmEditorDiv["div#asm_editor.editor.w3-card<br/>(Assembly code editor)"]
    RightCol --> MachEditorDiv["div#machine_editor.editor.w3-card<br/>(Machine code editor)"]
```

**Sources:** [app/index/index.html:49-57]()

### Editor Container Specifications

Both editor containers share identical CSS class combinations:

| Class | Purpose |
|-------|---------|
| `#asm_editor` / `#machine_editor` | Unique identifier for JavaScript access |
| `.editor` | Custom editor dimensions and border styling |
| `.w3-card` | W3.CSS card shadow effect |

The `.editor` class defines critical layout properties:

- Width: 100% (fills parent `w3-col` container)
- Height: 83vh (83% of viewport height)
- Border: 1px solid black
- Border-radius: 5px

**Sources:** [app/index/index.html:52-55](), [app/static/css/index.css:86-91]()

### Editor Column Width Distribution

| Column | Element ID | Width | Content |
|--------|-----------|-------|---------|
| Left | `asm_editor` | 50% | Assembly language source code |
| Right | `machine_editor` | 50% | Machine code output (hex bytes) |

**Sources:** [app/index/index.html:51-56]()

---

## Footer Area - Status Messages

The `bottomcontainer` div spans the full width at the bottom of the interface and displays status messages and errors.

### Footer Layout Components

```mermaid
graph LR
    BottomContainer["div.bottomcontainer<br/>(flexbox, space-between)"]
    
    BottomContainer --> Filler["div#filler<br/>(min-width: 20%)"]
    BottomContainer --> MsgBox["div#msg-box.w3-code.errorbox<br/>(status display)"]
```

**Sources:** [app/index/index.html:60-66]()

### Message Box Styling

The `msg-box` element combines multiple CSS classes for its appearance:

| Class | Source | Purpose |
|-------|--------|---------|
| `.w3-code` | W3.CSS | Monospace font styling |
| `.errorbox` | Custom CSS | Dark background, borders, sizing |

The `.errorbox` class defines the visual appearance:

- Background: `rgb(20,20,20)` (dark gray)
- Text color: `rgb(218,218,218)` (light gray)
- Box shadow: `rgba(0, 0, 0, 0.2) 0px 4px 10px 0px`
- Border-radius: 5px
- Width: 25% minimum, 40% maximum
- Text alignment: center
- Border: 1px solid black

**Sources:** [app/index/index.html:63-64](), [app/static/css/index.css:118-127]()

### Initial State

The message box displays "Initializing..." as its default text content, which is replaced by JavaScript event handlers during runtime.

**Sources:** [app/index/index.html:63-64]()

---

## CSS Layout System

The interface relies on a combination of W3.CSS framework classes and custom CSS for layout control.

### Container Flexbox Configuration

Both the header and footer containers use CSS flexbox for horizontal arrangement:

| Container Class | Display Mode | Justify Content | Alignment | Padding |
|----------------|--------------|-----------------|-----------|---------|
| `.headercontainer` | flex | space-around | (default) | 10px all sides |
| `.bottomcontainer` | flex | space-between | center | 10px top/bottom, 15px left/right |

**Sources:** [app/static/css/index.css:103-116]()

### W3.CSS Grid Classes

The content area uses W3.CSS responsive grid classes:

| Class | Purpose | Applied To |
|-------|---------|-----------|
| `.w3-row-padding` | Creates guttered row container | Editor container parent |
| `.w3-col` | Column element with inline width | Each editor wrapper |
| `.w3-card` | Adds shadow effect | Editor divs |
| `.w3-code` | Monospace font styling | Message box |
| `.w3-select` | Base select styling | Dropdowns |

**Sources:** [app/index/index.html:50-55]()

---

## Component Dimensions and Spacing

### Editor Dimensions

The editor height is viewport-relative to maintain consistency across screen sizes:

```mermaid
graph TB
    Viewport["Viewport Height (100vh)"]
    
    Viewport --> Header["Header: ~60px<br/>(10px padding + controls)"]
    Viewport --> Editors["Editors: 83vh<br/>(83% of viewport)"]
    Viewport --> Footer["Footer: ~70px<br/>(padding + message box)"]
    Viewport --> Remaining["Remaining: ~7vh<br/>(margins and spacing)"]
```

**Sources:** [app/static/css/index.css:88]()

### Dropdown Width Specifications

| Dropdown | Width | Specification Method |
|----------|-------|---------------------|
| `ARCH` | Default | Auto-sized by content |
| `MODE` | 230px | Custom class `.custom-mode > .edd-root` |
| `ENDIAN` | Default | Auto-sized by content |
| `OFFSET` container | 220px | Inline style |
| `OFFSET` input | 70% | Inline style (of container) |
| `VIEW` | Default | Auto-sized by content |

**Sources:** [app/index/index.html:27-45](), [app/static/css/index.css:304-306]()

### Spacing Summary Table

| Element | Spacing Type | Value |
|---------|-------------|-------|
| Header container | padding | 10px all sides |
| Bottom container | padding | 10px top/bottom, 15px left/right |
| Editor border-radius | border-radius | 5px |
| Message box border-radius | border-radius | 5px |
| W3.CSS row padding | padding | 8px per column (default) |

**Sources:** [app/static/css/index.css:103-127]()

---

## JavaScript Module Loading

The interface loads four JavaScript modules at the end of the document to ensure DOM availability:

```mermaid
graph LR
    ScriptLoad["Script Loading Order"]
    
    ScriptLoad --> Constants["static/js/constants.js<br/>(Architecture definitions)"]
    ScriptLoad --> Index["static/js/index.js<br/>(Main controller)"]
    ScriptLoad --> Assemble["static/js/assemble.js<br/>(Assembly handler)"]
    ScriptLoad --> Disassemble["static/js/disassemble.js<br/>(Disassembly handler)"]
    
    Constants --> Index
    Index --> Assemble
    Index --> Disassemble
```

These modules initialize the Ace Editor instances, bind event handlers to the control elements, and establish WebSocket communication with the Flask backend. The loading order ensures that architecture constants are available before the main controller initializes.

**Sources:** [app/index/index.html:71-74]()

---

## Layout Responsiveness

While the interface primarily targets desktop viewports, the CSS includes media query placeholders for responsive design:

- Base styles use relative units (vh for height, percentage for widths)
- Split editor layout uses percentage-based column widths (50% each)
- W3.CSS grid system provides inherent responsiveness
- Print styles are defined for documentation purposes

The interface does not implement mobile-specific breakpoints, as the dual-editor layout requires substantial horizontal space for effective use.

**Sources:** [app/static/css/index.css:218-302]()

---

# Page: Code Editors

# Code Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/index/index.html](app/index/index.html)
- [app/static/js/index.js](app/static/js/index.js)
- [app/static/js/libs/ace/ace-modules.d.ts](app/static/js/libs/ace/ace-modules.d.ts)

</details>



## Purpose and Scope

This document describes the code editor implementation in disasm.pro, which provides the primary user interface for entering and viewing assembly and machine code. The system uses two parallel Ace Editor instances configured for different content types: assembly code and machine code. For information about the HTML layout that contains these editors, see [Main Interface Layout](#5.1). For details on the assembly and disassembly operations triggered by editor changes, see [Assembly Process](#4.1) and [Disassembly Process](#4.2).

---

## Dual Editor Architecture

The application uses two side-by-side Ace Editor instances that maintain synchronized state through bidirectional conversion operations. The editors are initialized during page load and configured with specific themes, modes, and event handlers.

```mermaid
graph TB
    subgraph "HTML Container [index.html:50-57]"
        AsmDiv["#asm_editor<br/>Assembly Code Editor"]
        MachDiv["#machine_editor<br/>Machine Code Editor"]
    end
    
    subgraph "Ace Editor Instances [index.js:6,88,96]"
        AsmEditor["asm_editor<br/>ace.edit('asm_editor')"]
        MachEditor["machine_editor<br/>ace.edit('machine_editor')"]
    end
    
    subgraph "Configuration [index.js:88-105]"
        AsmTheme["Theme: twilight<br/>Mode: assembly_x86<br/>Font: 16px Courier"]
        MachTheme["Theme: twilight<br/>Mode: text<br/>Font: 16px Courier<br/>No gutter"]
    end
    
    subgraph "State Storage [index.js:4]"
        LocalStore["localStorage<br/>global_settings"]
    end
    
    AsmDiv --> AsmEditor
    MachDiv --> MachEditor
    
    AsmEditor --> AsmTheme
    MachEditor --> MachTheme
    
    AsmEditor -.->|"reads/writes"| LocalStore
    MachEditor -.->|"reads/writes"| LocalStore
```

**Sources:** [app/index/index.html:50-57](), [app/static/js/index.js:6](), [app/static/js/index.js:88-105]()

---

## Editor Initialization Process

Both editors are initialized in the `init_settings` function with specific configurations. The initialization follows a consistent pattern: create editor instance, set theme, configure mode, apply options, and load persisted content.

| Editor | Variable | DOM ID | Purpose | Mode | Gutter |
|--------|----------|--------|---------|------|--------|
| Assembly | `asm_editor` | `asm_editor` | User types assembly instructions | `assembly_x86` | Visible |
| Machine Code | `machine_editor` | `machine_editor` | Display/edit machine code bytes | `text` | Hidden |

### Assembly Editor Configuration

The assembly editor (`asm_editor`) is configured for x86 assembly syntax highlighting and standard text editing features.

```mermaid
graph LR
    Init["init_settings()<br/>[index.js:71]"]
    Create["ace.edit('asm_editor')<br/>[index.js:88]"]
    Theme["setTheme('twilight')<br/>[index.js:89]"]
    Mode["setMode('assembly_x86')<br/>[index.js:90]"]
    Options["Font: 16px Courier<br/>No print margin<br/>[index.js:91-94]"]
    Content["setValue(localStorage.asm_code)<br/>[index.js:92]"]
    
    Init --> Create
    Create --> Theme
    Theme --> Mode
    Mode --> Options
    Options --> Content
```

Key configuration calls in [app/static/js/index.js:88-94]():
- `ace.edit("asm_editor")` - Creates editor instance
- `setTheme("ace/theme/twilight")` - Dark theme
- `session.setMode("ace/mode/assembly_x86")` - Assembly syntax highlighting
- `setShowPrintMargin(false)` - Removes print margin indicator
- `setFontSize("16px")` - Sets readable font size
- `setOptions({fontFamily: '"Courier New", Courier, monospace'})` - Monospace font for alignment

**Sources:** [app/static/js/index.js:88-94]()

### Machine Code Editor Configuration

The machine code editor (`machine_editor`) is configured as plain text with the gutter disabled and auto-indent turned off to maintain precise formatting of hexadecimal output.

Key configuration calls in [app/static/js/index.js:96-105]():
- `ace.edit("machine_editor")` - Creates editor instance
- `setTheme("ace/theme/twilight")` - Same dark theme
- `session.setMode("ace/mode/text")` - Plain text mode (no syntax highlighting)
- `autoIndent = false` - Prevents automatic indentation
- `renderer.setShowGutter(false)` - Hides line numbers
- `setOption('indentedSoftWrap', false)` - Disables wrapped line indentation

**Sources:** [app/static/js/index.js:96-105]()

---

## Ace Editor Library Integration

The Ace Editor library is loaded from the local static files directory and provides extensive language mode and theme support. The application uses a minimal subset of available features.

```mermaid
graph TB
    subgraph "Ace Library [index.html:10]"
        AceCore["ace.js<br/>src-min-noconflict"]
    end
    
    subgraph "Used Modules [ace-modules.d.ts]"
        AsmMode["mode-assembly_x86<br/>[line 31]"]
        TextMode["mode-text<br/>[line 166]"]
        TwilightTheme["theme-twilight<br/>[line 217]"]
    end
    
    subgraph "Available But Unused"
        OtherModes["150+ language modes"]
        OtherThemes["30+ themes"]
        Extensions["20+ extensions"]
    end
    
    AceCore --> AsmMode
    AceCore --> TextMode
    AceCore --> TwilightTheme
    
    AceCore -.-> OtherModes
    AceCore -.-> OtherThemes
    AceCore -.-> Extensions
```

The Ace Editor library is loaded asynchronously via [app/index/index.html:10]():
```html
<script src="static/js/libs/ace/src-min-noconflict/ace.js" type="text/javascript" charset="utf-8" async defer></script>
```

The `src-min-noconflict` version is used, which loads modules on demand without conflicts. This allows the application to access only the necessary modules (`assembly_x86` mode and `twilight` theme) without loading all available modes and themes.

**Sources:** [app/index/index.html:10](), [app/static/js/libs/ace/ace-modules.d.ts:31](), [app/static/js/libs/ace/ace-modules.d.ts:166](), [app/static/js/libs/ace/ace-modules.d.ts:217]()

---

## Change Detection and Event Handling

Both editors register session change listeners that trigger processing operations and persist content to `localStorage`. A mutex lock prevents infinite update loops when one editor programmatically updates the other.

```mermaid
sequenceDiagram
    participant User
    participant AsmEditor as "asm_editor"
    participant MutexLock as "mutex_lock"
    participant Storage as "localStorage"
    participant Assemble as "send_asm_update()"
    participant MachEditor as "machine_editor"
    
    User->>AsmEditor: Types assembly code
    AsmEditor->>AsmEditor: session.on('change') fires
    AsmEditor->>MutexLock: Check mutex_lock
    
    alt mutex_lock == false
        AsmEditor->>Storage: global_settings.asm_code = getValue()
        AsmEditor->>Storage: global_settings.last_focus = 0
        AsmEditor->>Assemble: send_asm_update()
        Assemble-->>MachEditor: Update via WebSocket
        MachEditor->>MutexLock: mutex_lock = true
        MachEditor->>MachEditor: setValue(new_content)
        MachEditor->>MachEditor: session.on('change') fires
        MachEditor->>MutexLock: Check mutex_lock
        MachEditor->>MutexLock: mutex_lock = true, return
        MachEditor->>MutexLock: mutex_lock = false
    else mutex_lock == true
        AsmEditor->>AsmEditor: return (skip processing)
    end
```

### Change Listener Implementation

The assembly editor change handler in [app/static/js/index.js:50-55]():
- Persists current content to `global_settings.asm_code`
- Checks `mutex_lock` to prevent recursive updates
- Sets `last_focus = 0` to track which editor was last edited
- Calls `send_asm_update()` to trigger assembly operation

The machine code editor change handler in [app/static/js/index.js:57-62]():
- Persists current content to `global_settings.machine_code`
- Checks `mutex_lock` to prevent recursive updates
- Sets `last_focus = 1` to track which editor was last edited
- Calls `send_machine_update()` to trigger disassembly operation

**Sources:** [app/static/js/index.js:50-62](), [app/static/js/index.js:8]()

---

## State Persistence Architecture

Editor content and configuration are persisted in the browser's `localStorage` under the `global_settings` object, enabling session recovery across page reloads.

```mermaid
graph TB
    subgraph "localStorage Keys [index.js:4,80-83]"
        AsmCode["asm_code<br/>'mov rax, 0x0\n'"]
        MachCode["machine_code<br/>'48 C7 C0 00 00 00 00\n'"]
        MachBytes["machine_code_bytes<br/>'[[0x48, 0xC7, ...]]'"]
        LastFocus["last_focus<br/>0 or 1"]
        Settings["ARCH, MODE, ENDIAN,<br/>OFFSET, VIEW"]
    end
    
    subgraph "Editor State"
        AsmEditorState["asm_editor.getValue()"]
        MachEditorState["machine_editor.getValue()"]
    end
    
    subgraph "Initialization [index.js:71-85]"
        CheckStorage["Check if ARCH exists"]
        SetDefaults["Set default values if new"]
        LoadContent["Load persisted content"]
    end
    
    AsmEditorState -->|"on change"| AsmCode
    MachEditorState -->|"on change"| MachCode
    
    CheckStorage --> SetDefaults
    SetDefaults --> LoadContent
    LoadContent --> AsmCode
    LoadContent --> MachCode
    LoadContent --> Settings
```

### Initial State Values

Default values set for new sessions in [app/static/js/index.js:74-83]():

| Key | Default Value | Purpose |
|-----|--------------|---------|
| `ARCH` | `'ARCH_X86'` | Default architecture |
| `MODE` | `'MODE_64'` | Default 64-bit mode |
| `ENDIAN` | `'MODE_LITTLE_ENDIAN'` | Default endianness |
| `OFFSET` | `'0x0'` | Default base address |
| `VIEW` | `'1'` | Prettified view format |
| `asm_code` | `"mov rax, 0x0\n"` | Example assembly |
| `machine_code` | `"48 C7 C0 00 00 00 00\n"` | Example hex output |
| `machine_code_bytes` | `"[[0x48, 0xC7, 0xC0, 0x00, 0x00, 0x00, 0x00]]"` | Byte array format |
| `last_focus` | `0` | Assembly editor focused |

**Sources:** [app/static/js/index.js:4](), [app/static/js/index.js:73-83]()

---

## Mutex Lock Mechanism

The `mutex_lock` variable prevents infinite update loops when editors programmatically update each other's content. This is critical because Ace Editor fires `change` events even when content is set via `setValue()`.

```mermaid
flowchart TD
    Start["User edits asm_editor"]
    CheckLock1{"mutex_lock?"}
    Process1["Process assembly<br/>Send to backend"]
    Response1["Backend returns<br/>machine code"]
    SetLock["mutex_lock = true"]
    UpdateMach["machine_editor.setValue()"]
    FireChange["machine_editor fires<br/>'change' event"]
    CheckLock2{"mutex_lock?"}
    Return["Return early"]
    ClearLock["mutex_lock = false"]
    End["Update complete"]
    
    Start --> CheckLock1
    CheckLock1 -->|"false"| Process1
    CheckLock1 -->|"true"| Return
    Process1 --> Response1
    Response1 --> SetLock
    SetLock --> UpdateMach
    UpdateMach --> FireChange
    FireChange --> CheckLock2
    CheckLock2 -->|"true"| Return
    CheckLock2 -->|"false"| Process1
    Return --> ClearLock
    ClearLock --> End
```

### Mutex Implementation Details

The mutex is declared as a global variable in [app/static/js/index.js:8]():
```javascript
let mutex_lock = false;
```

It is checked at the beginning of each change handler:
- [app/static/js/index.js:52](): `if (mutex_lock) return;` in assembly editor handler
- [app/static/js/index.js:59](): `if (mutex_lock) return;` in machine code editor handler

The mutex is set and cleared in the update functions defined in `assemble.js` and `disassemble.js` (see [Assembly Process](#4.1) and [Disassembly Process](#4.2) for details).

**Sources:** [app/static/js/index.js:8](), [app/static/js/index.js:52](), [app/static/js/index.js:59]()

---

## Integration with Processing Pipeline

The editors serve as input sources for the assembly and disassembly pipeline. Changes trigger WebSocket events that process the content and update the opposite editor.

```mermaid
graph LR
    subgraph "User Input"
        UserAsm["User types in<br/>asm_editor"]
        UserMach["User types in<br/>machine_editor"]
    end
    
    subgraph "Change Handlers [index.js:50-62]"
        AsmChange["asm_editor.session.on('change')"]
        MachChange["machine_editor.session.on('change')"]
    end
    
    subgraph "Processing Scripts"
        SendAsm["send_asm_update()<br/>[assemble.js]"]
        SendMach["send_machine_update()<br/>[disassemble.js]"]
    end
    
    subgraph "Update Functions"
        UpdateAsm["update_assembled_code()<br/>[index.js:13]"]
        UpdateDisasm["update_disassembled_code()<br/>[index.js:15]"]
    end
    
    subgraph "Editor Updates"
        SetMach["machine_editor.setValue()"]
        SetAsm["asm_editor.setValue()"]
    end
    
    UserAsm --> AsmChange
    UserMach --> MachChange
    
    AsmChange --> SendAsm
    MachChange --> SendMach
    
    SendAsm -.->|"WebSocket 'assemble'"| UpdateAsm
    SendMach -.->|"WebSocket 'disassemble'"| UpdateDisasm
    
    UpdateAsm --> SetMach
    UpdateDisasm --> SetAsm
```

### Socket Event Registration

Editor update handlers are registered in [app/static/js/index.js:13-15]():
- `socket.on('assembled', update_assembled_code)` - Receives machine code from backend
- `socket.on('disassembled', update_disassembled_code)` - Receives assembly from backend

These handlers are implemented in `assemble.js` and `disassemble.js` respectively, and they use the global `machine_editor` and `asm_editor` references to update content.

**Sources:** [app/static/js/index.js:13-15](), [app/static/js/index.js:50-62]()

---

## Editor Configuration Summary

The following table summarizes all configuration differences between the two editors:

| Configuration | `asm_editor` | `machine_editor` |
|--------------|--------------|------------------|
| Theme | `twilight` | `twilight` |
| Mode | `assembly_x86` | `text` |
| Font Size | `16px` | `16px` |
| Font Family | `Courier New, Courier, monospace` | `Courier New, Courier, monospace` |
| Print Margin | Hidden | Hidden |
| Gutter (Line Numbers) | Visible | Hidden |
| Auto Indent | Default (enabled) | Disabled |
| Indented Soft Wrap | Default | Disabled |
| Purpose | User input for assembly | Display/input machine code |
| Change Handler | Calls `send_asm_update()` | Calls `send_machine_update()` |
| localStorage Key | `asm_code` | `machine_code` |
| Last Focus Value | `0` | `1` |

**Sources:** [app/static/js/index.js:88-105]()

---

# Page: Styling System

# Styling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/static/css/beanstalk.css](app/static/css/beanstalk.css)
- [app/static/css/dark.css](app/static/css/dark.css)
- [app/static/css/index.css](app/static/css/index.css)
- [app/static/css/libs/w3.css](app/static/css/libs/w3.css)

</details>



## Purpose and Scope

This document describes the CSS architecture and styling system used in disasm.pro. It covers the organization of stylesheets, the integration of the W3.CSS framework, the custom dark theme implementation, component-specific styles for the dual-editor layout and controls, and responsive design considerations. For information about the HTML structure and layout, see [Main Interface Layout](#5.1). For details on how Ace Editor styling is configured, see [Code Editors](#5.2).

---

## CSS Architecture Overview

The application uses a layered CSS architecture with four distinct stylesheets that are loaded in sequence, each serving a specific purpose.

```mermaid
graph TD
    HTML[index.html]
    
    subgraph "CSS Load Order"
        W3[w3.css<br/>Base Framework]
        Dark[dark.css<br/>Global Dark Theme]
        Index[index.css<br/>Application Components]
        Bean[beanstalk.css<br/>Dropdown Component]
    end
    
    subgraph "Style Targets"
        Layout[Grid Layout<br/>w3-col classes]
        Theme[Body Background<br/>Font Settings]
        Editors[.editor<br/>.errorbox<br/>.headercontainer]
        Dropdowns[.edd-root<br/>.edd-head<br/>.edd-body]
    end
    
    HTML --> W3
    W3 --> Dark
    Dark --> Index
    Index --> Bean
    
    W3 --> Layout
    Dark --> Theme
    Index --> Editors
    Bean --> Dropdowns
```

**Sources:** [app/static/css/libs/w3.css](), [app/static/css/dark.css](), [app/static/css/index.css](), [app/static/css/beanstalk.css]()

### Stylesheet Loading Sequence

| Order | File | Purpose | Size | Specificity |
|-------|------|---------|------|-------------|
| 1 | `w3.css` | Base CSS framework with grid system, utility classes, and default element styles | ~12KB | Low |
| 2 | `dark.css` | Global dark theme overrides for body background and text colors | ~400B | Medium |
| 3 | `index.css` | Application-specific component styles (editors, containers, layout) | ~6KB | High |
| 4 | `beanstalk.css` | EasyDropdown component styling with custom dark theme integration | ~5KB | Highest |

The cascade order ensures that base framework styles are established first, then themed, then customized for specific components.

**Sources:** [app/static/css/dark.css:1-17](), [app/static/css/index.css:1-307](), [app/static/css/beanstalk.css:1-232]()

---

## W3.CSS Framework Integration

The application uses W3.CSS version 4.12 as its base CSS framework, providing a responsive grid system, utility classes, and normalized browser styles.

### Key Framework Features Used

```mermaid
graph LR
    subgraph "W3.CSS Components Used"
        Grid["Grid System<br/>w3-col, w3-row"]
        Container["Containers<br/>w3-container"]
        Helpers["Helper Classes<br/>w3-hide, w3-show"]
        Responsive["Responsive Classes<br/>w3-col.s*, w3-col.m*, w3-col.l*"]
    end
    
    subgraph "Application Usage"
        Header[".headercontainer<br/>Configuration Controls"]
        Content["Content Area<br/>Split Editors"]
        Footer[".bottomcontainer<br/>Status Messages"]
    end
    
    Grid --> Header
    Grid --> Content
    Container --> Header
    Container --> Footer
    Helpers --> Content
    Responsive --> Content
```

**Sources:** [app/static/css/libs/w3.css:72-81](), [app/static/css/libs/w3.css:110]()

### Grid System Configuration

The W3.CSS grid provides a 12-column responsive layout with three breakpoints:

| Breakpoint | Class Prefix | Width | Columns |
|------------|--------------|-------|---------|
| Small | `.w3-col.s*` | All sizes | 1-12 (8.33% increments) |
| Medium | `.w3-col.m*` | ≥ 601px | 1-12 (8.33% increments) |
| Large | `.w3-col.l*` | ≥ 993px | 1-12 (8.33% increments) |

**Sources:** [app/static/css/libs/w3.css:73-81]()

### Normalized Browser Styles

W3.CSS includes extracted styles from normalize.css to ensure consistent rendering across browsers:

- Box-sizing set to `border-box` for all elements [app/static/css/libs/w3.css:2]()
- Text size adjustment disabled for mobile browsers [app/static/css/libs/w3.css:4]()
- Semantic HTML5 elements set to `display: block` [app/static/css/libs/w3.css:5]()
- Form elements inherit font properties [app/static/css/libs/w3.css:14]()

**Sources:** [app/static/css/libs/w3.css:1-27]()

---

## Dark Theme Implementation

The dark theme is implemented through a minimal global stylesheet that overrides default light colors.

### Theme Color Palette

```mermaid
graph TB
    subgraph "Dark Theme Colors"
        BG["Body Background<br/>#222<br/>Dark Gray"]
        Text["Body Text<br/>#aaa<br/>Light Gray"]
        Font["Font Family<br/>Helvetica"]
    end
    
    subgraph "Applied To"
        Body["body element"]
    end
    
    BG --> Body
    Text --> Body
    Font --> Body
```

**Sources:** [app/static/css/dark.css:3-9]()

### Theme Specifications

The dark theme consists of only three style rules:

| Property | Value | Purpose |
|----------|-------|---------|
| `background-color` | `#222` | Dark gray background for reduced eye strain |
| `color` | `#aaa` | Light gray text for contrast (9:1 ratio) |
| `font-family` | `Helvetica` | Clean sans-serif font |
| `line-height` | `1.75em` | Increased spacing for readability |
| `font-size` | `16px` (18px @ ≥1921px) | Base font size with responsive scaling |

**Sources:** [app/static/css/dark.css:3-16]()

### Responsive Font Sizing

The theme includes a media query for high-resolution displays:

```css
@media (min-width: 1921px) {
    body {
        font-size: 18px;
    }
}
```

This increases the base font size to 18px on displays wider than 1920px (4K monitors).

**Sources:** [app/static/css/dark.css:12-16]()

---

## Application Component Styles

The main application stylesheet (`index.css`) defines styles for the dual-editor layout, configuration controls, and status message display.

### Component Style Hierarchy

```mermaid
graph TD
    Root[index.css]
    
    subgraph "Layout Components"
        Header[.headercontainer]
        Content[Content Area]
        Footer[.bottomcontainer]
    end
    
    subgraph "Editor Components"
        Editor[.editor]
    end
    
    subgraph "Control Components"
        SelectBox[.container-select-box]
        Inputs[.simple-style-inputs]
    end
    
    subgraph "Message Components"
        ErrorBox[.errorbox]
        FooterRight[.footerright]
    end
    
    Root --> Header
    Root --> Content
    Root --> Footer
    
    Content --> Editor
    Header --> SelectBox
    Header --> Inputs
    Footer --> ErrorBox
    Footer --> FooterRight
```

**Sources:** [app/static/css/index.css:86-136]()

### Editor Styling

The `.editor` class defines the appearance and dimensions of both the assembly and machine code editor panes:

| Property | Value | Purpose |
|----------|-------|---------|
| `width` | `100%` | Full width of container |
| `height` | `83vh` | 83% of viewport height |
| `border-radius` | `5px` | Rounded corners |
| `border` | `1px solid black` | Visual separation |

This creates two side-by-side editors that fill the available space while leaving room for header and footer.

**Sources:** [app/static/css/index.css:86-91]()

### Header Container Layout

The `.headercontainer` class uses flexbox to arrange configuration controls horizontally:

```css
.headercontainer {
    display: flex;
    justify-content: space-around;
    padding: 10px;
}
```

This distributes the architecture, mode, endianness, offset, and view dropdowns evenly across the header.

**Sources:** [app/static/css/index.css:112-116]()

### Dropdown Container Sizing

The `.container-select-box` class defines dimensions for each configuration dropdown:

| Property | Value | Purpose |
|----------|-------|---------|
| `margin-right` | `5%` | Spacing between dropdowns |
| `width` | `15%` | Fixed percentage width |

**Sources:** [app/static/css/index.css:97-100]()

### Error Message Box

The `.errorbox` class styles the status/error message container at the bottom of the page:

```mermaid
graph LR
    ErrorBox[.errorbox]
    
    subgraph "Visual Properties"
        BG["background-color:<br/>rgb(20,20,20)"]
        Color["color:<br/>rgb(218,218,218)"]
        Shadow["box-shadow:<br/>0px 4px 10px rgba(0,0,0,0.2)"]
        Radius["border-radius: 5px"]
        Border["border: 1px solid black"]
    end
    
    subgraph "Layout Properties"
        MinWidth["min-width: 25%"]
        MaxWidth["max-width: 40%"]
        Align["text-align: center"]
    end
    
    ErrorBox --> BG
    ErrorBox --> Color
    ErrorBox --> Shadow
    ErrorBox --> Radius
    ErrorBox --> Border
    ErrorBox --> MinWidth
    ErrorBox --> MaxWidth
    ErrorBox --> Align
```

The error box maintains a minimum width of 25% and maximum width of 40% of the footer container, with centered text and a subtle drop shadow.

**Sources:** [app/static/css/index.css:118-127]()

### Bottom Container Layout

The `.bottomcontainer` class arranges footer elements with space between:

```css
.bottomcontainer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px;
    padding-right: 15px;
    padding-left: 15px;
}
```

This creates a footer with the error box on the left and additional information (`.footerright`) on the right.

**Sources:** [app/static/css/index.css:103-110]()

### Helper Classes

The stylesheet includes standard helper classes for element visibility and layout control:

| Class | Purpose |
|-------|---------|
| `.hidden` | Completely hide element with `display: none !important` |
| `.visuallyhidden` | Hide visually but keep accessible for screen readers |
| `.invisible` | Hide with `visibility: hidden` (maintains layout space) |
| `.clearfix` | Clear floats for container elements |

**Sources:** [app/static/css/index.css:146-210]()

---

## EasyDropdown Component Styling

The EasyDropdown library uses a custom theme defined in `beanstalk.css`, which has been modified to integrate with the dark theme.

### Dropdown Component Structure

```mermaid
graph TD
    Root[.edd-root<br/>Container]
    
    subgraph "Visible Elements"
        Head[.edd-head<br/>Display Button]
        Arrow[.edd-arrow<br/>Chevron Icon]
        Value[.edd-value<br/>Selected Text]
    end
    
    subgraph "Dropdown Menu"
        Body[.edd-body<br/>Options Container]
        List[.edd-items-list<br/>Scrollable List]
        Options[.edd-option<br/>Individual Items]
        Selected[.edd-option-selected<br/>Current Selection]
        Focused[.edd-option-focused<br/>Hover State]
    end
    
    subgraph "Hidden Element"
        Select[.edd-select<br/>Native select]
    end
    
    Root --> Head
    Root --> Body
    Root --> Select
    
    Head --> Value
    Head --> Arrow
    
    Body --> List
    List --> Options
    Options --> Selected
    Options --> Focused
```

**Sources:** [app/static/css/beanstalk.css:14-22](), [app/static/css/beanstalk.css:29-38](), [app/static/css/beanstalk.css:120-133]()

### Dark Theme Integration

The dropdown head has been customized with dark theme colors:

| Property | Value | Purpose |
|----------|-------|---------|
| `background-color` | `#171616` | Near-black background |
| `color` | `white` | White text for contrast |
| `text-shadow` | `2px 3px 4px #1b7579` | Cyan shadow for visual depth |
| `border` | `1px solid #eee` | Light border for definition |

**Sources:** [app/static/css/beanstalk.css:34-37]()

### Dropdown States and Transitions

The component supports multiple states with smooth transitions:

| State Class | Trigger | Visual Change |
|-------------|---------|---------------|
| `.edd-root-focused` | Keyboard/mouse focus | Blue glow box-shadow |
| `.edd-root-invalid` | Validation error | Red glow box-shadow |
| `.edd-root-open` | Click to expand | Arrow rotates 180°, body appears |
| `.edd-root-disabled` | Disabled state | Gray color, not-allowed cursor |

**Sources:** [app/static/css/beanstalk.css:45-55](), [app/static/css/beanstalk.css:88-90]()

### Dropdown Animation

The dropdown menu uses CSS transitions for smooth open/close animations:

```css
.edd-body {
    opacity: 0;
    transform: scale(0.95);
    transition: opacity 200ms, transform 100ms cubic-bezier(0.25, 0.46, 0.45, 0.94);
}

.edd-root-open .edd-body {
    opacity: 1;
    transform: scale(1);
}
```

The menu scales from 95% to 100% size while fading in, using a custom easing function for a natural feel.

**Sources:** [app/static/css/beanstalk.css:120-140]()

### Scrollable List with Gradient Overlays

When the dropdown list exceeds maximum height, gradient overlays indicate scrollable content:

```mermaid
graph TB
    Body[.edd-body<br/>Dropdown Container]
    
    subgraph "Gradient Elements"
        Top[.edd-gradient-top<br/>Top Fade Overlay]
        Bottom[.edd-gradient-bottom<br/>Bottom Fade Overlay]
    end
    
    subgraph "Scroll States"
        AtTop[.edd-body-at-top<br/>Top gradient hidden]
        AtBottom[.edd-body-at-bottom<br/>Bottom gradient hidden]
        Scrollable[.edd-body-scrollable<br/>Gradients visible]
    end
    
    Body --> Top
    Body --> Bottom
    
    Scrollable --> Top
    Scrollable --> Bottom
    
    AtTop -.->|opacity: 0| Top
    AtBottom -.->|opacity: 0| Bottom
```

The gradients use a white-to-transparent linear gradient positioned at the top and bottom edges of the scrollable area.

**Sources:** [app/static/css/beanstalk.css:192-232]()

---

## Responsive Design Considerations

The application uses a combination of W3.CSS responsive utilities and custom responsive styles.

### Viewport Breakpoints

```mermaid
graph LR
    Mobile["Mobile<br/>< 600px<br/>w3-hide-small"]
    Tablet["Tablet<br/>601px - 992px<br/>w3-hide-medium"]
    Desktop["Desktop<br/>≥ 993px<br/>w3-hide-large"]
    UHD["4K Display<br/>≥ 1921px<br/>18px font"]
    
    Mobile -->|Increase| Tablet
    Tablet -->|Increase| Desktop
    Desktop -->|Increase| UHD
```

**Sources:** [app/static/css/libs/w3.css:87-95](), [app/static/css/dark.css:12-16]()

### Responsive Behavior Matrix

| Viewport Width | Grid Columns | Font Size | Modal Width | Dropdown Behavior |
|----------------|--------------|-----------|-------------|-------------------|
| < 600px | `.w3-col.s*` (mobile) | 16px | 90% width | Full width, centered |
| 601px - 992px | `.w3-col.m*` (tablet) | 16px | 500px | Standard width |
| 993px+ | `.w3-col.l*` (desktop) | 16px | 900px | Standard width |
| 1921px+ | `.w3-col.l*` | 18px | 900px | Standard width |

**Sources:** [app/static/css/libs/w3.css:76-78](), [app/static/css/libs/w3.css:88-93]()

### Mobile-Specific Adjustments

At mobile breakpoints (< 600px), W3.CSS applies the following changes:

- Block display for dropdowns and buttons (`.w3-mobile`)
- Full width for bar items and modal content
- Centered text alignment for mobile elements
- Relative positioning for dropdown content

**Sources:** [app/static/css/libs/w3.css:88-91]()

### Print Styles

The stylesheet includes comprehensive print styles for documentation purposes:

| Print Adjustment | Purpose |
|------------------|---------|
| Black text only | Faster printing |
| No box/text shadows | Clean output |
| Link URLs printed after links | Reference preservation |
| Page break avoidance | Keep content together |
| 1px borders on pre/blockquote | Visual structure |

**Sources:** [app/static/css/index.css:235-302]()

---

## Custom Component Width Override

The application includes a custom override for the MODE dropdown to accommodate longer text values:

```css
.custom-mode > .edd-root {
    width: 230px;
}
```

This increases the dropdown width from the default 180px to 230px for the MODE selector, which contains values like "MODE_ARM", "MODE_THUMB", etc.

**Sources:** [app/static/css/index.css:304-306](), [app/static/css/beanstalk.css:17]()

---

## Summary

The styling system employs a four-layer architecture:

1. **W3.CSS Framework** provides the responsive grid system and base utility classes
2. **Dark Theme** applies a minimal global color scheme optimized for reduced eye strain
3. **Application Styles** define component-specific layouts for the dual-editor interface
4. **Component Theme** customizes the EasyDropdown library to match the dark aesthetic

The system prioritizes:
- **Consistency** through framework utilities and standardized spacing
- **Readability** with high-contrast dark theme and generous line heights
- **Responsiveness** with mobile-first design and adaptive layouts
- **Performance** through minimal custom CSS and efficient selectors

**Sources:** [app/static/css/libs/w3.css](), [app/static/css/dark.css](), [app/static/css/index.css](), [app/static/css/beanstalk.css]()

---

# Page: External Dependencies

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

# Page: Keystone Assembly Engine

# Keystone Assembly Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [app/assemble.py](app/assemble.py)

</details>



## Purpose and Scope

This document explains the integration of the Keystone assembly engine into disasm.pro. Keystone is the core library responsible for converting assembly language code into machine code bytes. This page covers the custom fork used by the project, the git submodule setup, the build and installation process, and how Keystone instances are created and invoked during assembly operations.

For information about the assembly process workflow and user interaction, see [Assembly Process](#4.1). For details on architecture configuration constants, see [Multi-Architecture Support](#4.3). For comparison with the disassembly engine, see [Capstone Disassembly Engine](#6.2).

---

## Overview

disasm.pro uses a custom fork of Keystone located at `https://github.com/ret2got/keystone` rather than the upstream Keystone library. This fork provides enhanced line-to-line assembly correlation, which allows the system to assemble code line-by-line while maintaining accurate address references and label resolution.

The line-to-line correlation feature is critical for the real-time assembly feedback that disasm.pro provides. When users type assembly code in the editor, each line can be assembled independently while still resolving references to labels defined on other lines.

**Sources:** [README.md:1-5](), [.gitmodules:1-3]()

---

## Submodule Configuration

Keystone is integrated as a git submodule rather than a standard Python package dependency. This allows the project to use a specific fork version and build it from source.

The submodule configuration in `.gitmodules`:

```
[submodule "keystone"]
    path = keystone
    url = https://github.com/ret2got/keystone
```

To clone the repository with the Keystone submodule, users must use the `--recursive` flag:

```bash
git clone https://github.com/ret2got/disasm.pro.git --recursive
```

This ensures the `keystone/` directory is populated with the forked source code.

**Submodule Structure Diagram**

```mermaid
graph TB
    MainRepo["disasm.pro repository<br/>(main project)"]
    Submodule["keystone/ directory<br/>(git submodule)"]
    Fork["github.com/ret2got/keystone<br/>(forked repository)"]
    
    MainRepo -->|"references via<br/>.gitmodules"| Submodule
    Submodule -->|"tracks commit from"| Fork
    
    Clone["git clone --recursive"]
    Clone -->|"populates"| MainRepo
    Clone -->|"fetches"| Submodule
```

**Sources:** [.gitmodules:1-4](), [README.md:24-29]()

---

## Build and Installation Process

Keystone must be built from source before the Python application can use it. The build process consists of three stages: compiling the shared library, installing it system-wide, and installing Python bindings.

### Stage 1: Build Shared Library

The Keystone source is compiled using CMake and a custom build script:

```bash
cd keystone
mkdir build
cd build
../make-share.sh
sudo make install
```

The `make-share.sh` script configures CMake to build Keystone as a shared library that can be dynamically linked by Python bindings.

### Stage 2: Install Python Bindings

After the core library is installed, the Python3 bindings are installed separately:

```bash
cd bindings/python
sudo make install3
```

This makes the `keystone` module importable in Python code via `from keystone import *`.

### Stage 3: Verify Installation

Once installed, the application can import Keystone classes and constants:

```python
from keystone import *
```

This import statement appears in [app/assemble.py:7]() and provides access to the `Ks` class and architecture constants.

**Build and Installation Flow**

```mermaid
graph TB
    Source["keystone/ source<br/>(C/C++ code)"]
    
    Build["../make-share.sh<br/>(CMake build)"]
    SharedLib["libkeystone.so<br/>(shared library)"]
    SystemLib["/usr/local/lib/<br/>(system installation)"]
    
    PyBindings["bindings/python/<br/>(Python wrapper)"]
    PyInstall["make install3<br/>(Python setup)"]
    PyModule["keystone module<br/>(importable)"]
    
    AppImport["app/assemble.py:7<br/>from keystone import *"]
    
    Source --> Build
    Build --> SharedLib
    SharedLib -->|"sudo make install"| SystemLib
    
    PyBindings --> PyInstall
    SystemLib --> PyInstall
    PyInstall --> PyModule
    
    PyModule --> AppImport
```

**Sources:** [README.md:31-46](), [app/assemble.py:7]()

---

## Python API and Core Classes

After installation, the Python bindings provide access to Keystone functionality through the `keystone` module. The primary class used by disasm.pro is `Ks`, which represents a Keystone engine instance configured for a specific architecture, mode, and endianness.

### The Ks Class

The `Ks` class is instantiated with two parameters:

```python
Ks(architecture, mode_flags)
```

- **architecture**: An integer constant representing the CPU architecture (e.g., `KS_ARCH_X86`, `KS_ARCH_ARM`)
- **mode_flags**: A bitwise OR combination of mode and endianness flags (e.g., `KS_MODE_64 + KS_MODE_LITTLE_ENDIAN`)

Example instantiation from [app/assemble.py:58]():

```python
current_keystone = Ks(current_arch['VAL'], current_mode['VAL'] + current_endian['VAL'])
```

### The asm_new() Method

The `asm_new()` method performs the actual assembly operation:

```python
assembled_bytes, instruction_count = keystone_instance.asm_new(code, starting_address)
```

Parameters:
- **code**: String containing assembly instructions (can be single-line or multi-line)
- **starting_address**: Integer representing the base address for assembly (affects relative addressing and labels)

Returns:
- **assembled_bytes**: Byte array containing the machine code
- **instruction_count**: Number of instructions assembled

The method is invoked in [app/assemble.py:59]():

```python
assembled_code = current_keystone.asm_new(code['code'], current_offset)[0]
```

Note that only the first return value (assembled bytes) is used, as indicated by the `[0]` index.

**Sources:** [app/assemble.py:58-59]()

---

## Architecture Configuration Integration

Keystone instances must be configured with the correct architecture, mode, and endianness values. These configurations are defined in `app/constants.py` in the `keystone_modes` dictionary structure (referenced by the high-level architecture diagrams).

The configuration hierarchy follows this structure:

```
keystone_modes = {
    'ARCH_NAME': {
        'VAL': <keystone architecture constant>,
        'MODES': {
            'MODE_NAME': {
                'VAL': <keystone mode constant>,
                'ENDIAN': {
                    'ENDIAN_NAME': {
                        'VAL': <keystone endianness constant>
                    }
                }
            }
        }
    }
}
```

When assembling code, the current settings are retrieved and used to navigate this structure in [app/assemble.py:54-56]():

```python
current_arch = keystone_modes[current_settings['ARCH']]
current_mode = current_arch['MODES'][current_settings['MODE']]
current_endian = current_mode['ENDIAN'][current_settings['ENDIAN']]
```

These values are then combined to create a Keystone instance with the appropriate configuration.

**Configuration Resolution Flow**

```mermaid
graph LR
    Settings["session['settings']<br/>ARCH, MODE, ENDIAN"]
    
    Constants["keystone_modes dict<br/>(app/constants.py)"]
    
    ArchLookup["current_arch = <br/>keystone_modes[ARCH]"]
    ModeLookup["current_mode = <br/>current_arch['MODES'][MODE]"]
    EndianLookup["current_endian = <br/>current_mode['ENDIAN'][ENDIAN]"]
    
    Values["current_arch['VAL']<br/>current_mode['VAL']<br/>current_endian['VAL']"]
    
    Instance["Ks(arch_val,<br/>mode_val + endian_val)"]
    
    Settings --> Constants
    Constants --> ArchLookup
    ArchLookup --> ModeLookup
    ModeLookup --> EndianLookup
    EndianLookup --> Values
    Values --> Instance
```

**Sources:** [app/assemble.py:54-58]()

---

## Instance Creation Strategy

The codebase contains commented-out code for pre-initializing all possible Keystone instances in [app/assemble.py:12-32](). This commented code shows the intended pattern of creating a `keystone_instances` dictionary indexed by architecture, mode, and endianness:

```python
keystone_instances[ARCH][MODE][ENDIAN] = Ks(...)
```

However, the current implementation creates a fresh Keystone instance for each assembly request in [app/assemble.py:58]():

```python
current_keystone = Ks(current_arch['VAL'], current_mode['VAL']+current_endian['VAL'])
```

This just-in-time instantiation approach trades initialization time for lower memory usage, as only the currently needed Keystone configuration exists in memory at any given time.

The global `keystone_instances` dictionary declared in [app/assemble.py:9]() exists but remains empty in the current implementation:

```python
keystone_instances = {}
```

**Comparison Table: Instance Strategies**

| Strategy | Memory Usage | Initialization Time | Switching Speed | Implementation Status |
|----------|--------------|---------------------|-----------------|----------------------|
| Pre-initialized (commented) | High - all instances in memory | Slow startup | Fast switching | Not active |
| Just-in-time (current) | Low - single instance | Fast startup | Slower switching | Active in [app/assemble.py:58]() |

**Sources:** [app/assemble.py:9-32](), [app/assemble.py:58]()

---

## Assembly Request Handler

The `assemble()` function in [app/assemble.py:38-65]() is the main entry point for assembly operations. It is decorated with `@ninja_socketio.on('assemble')`, making it a WebSocket event handler.

### Handler Flow

1. **Retrieve Settings**: Get current architecture configuration from the session via `get_settings()` [app/assemble.py:41]()

2. **Parse Offset**: Convert the starting address offset from hex or decimal string to integer [app/assemble.py:43-47]()

3. **Resolve Configuration**: Navigate the `keystone_modes` structure to get architecture/mode/endianness values [app/assemble.py:54-56]()

4. **Instantiate Engine**: Create a `Ks` instance with the resolved configuration [app/assemble.py:58]()

5. **Assemble Code**: Call `asm_new()` with the code and offset, extracting only the byte array [app/assemble.py:59]()

6. **Emit Result**: Send the assembled bytes back to the client via `emit('assembled', assembled_code)` [app/assemble.py:61]()

7. **Error Handling**: Catch exceptions and emit error messages, truncating Keystone's verbose error output [app/assemble.py:62-65]()

**Assembly Request Handler Diagram**

```mermaid
graph TB
    Client["Client WebSocket<br/>emit('assemble', code)"]
    
    Handler["@ninja_socketio.on('assemble')<br/>assemble(code)"]
    
    GetSettings["get_settings()<br/>(app/assemble.py:41)"]
    ParseOffset["Parse OFFSET<br/>(app/assemble.py:43-47)"]
    ResolveConfig["Resolve from keystone_modes<br/>(app/assemble.py:54-56)"]
    CreateKs["Ks(arch, mode+endian)<br/>(app/assemble.py:58)"]
    Assemble["asm_new(code, offset)<br/>(app/assemble.py:59)"]
    EmitResult["emit('assembled', bytes)<br/>(app/assemble.py:61)"]
    EmitError["emit('error', message)<br/>(app/assemble.py:64)"]
    
    Client --> Handler
    Handler --> GetSettings
    GetSettings --> ParseOffset
    ParseOffset --> ResolveConfig
    ResolveConfig --> CreateKs
    CreateKs --> Assemble
    Assemble --> EmitResult
    EmitResult --> Client
    
    Assemble -.->|"Exception"| EmitError
    EmitError -.-> Client
```

**Sources:** [app/assemble.py:38-65]()

---

## Label Resolution Strategy

The comment in [app/assemble.py:49-52]() describes a critical implementation detail for supporting labels in line-by-line assembly:

```python
#We are gonna do an hack to support labels, since I want line by line assembly and also support labels
#And labels won't work if we assemble it line by line cuz labels will be on a different lien
#So, I'm gonna first assemble it all at once, and then assemble each line, catching any symbol exceptions for labels
#I'll then disassemble the originally assembled code code at that point to get the the instruction that uses the label and add it
```

### The Challenge

Line-by-line assembly is required for real-time feedback, but labels (jump targets, data references) require knowing addresses that may not yet be defined when processing earlier lines.

### The Solution

1. **Full Assembly**: First, assemble the entire code block at once to resolve all label references
2. **Line-by-Line Re-assembly**: Then assemble each line individually
3. **Exception Handling**: Catch symbol resolution errors for lines containing label references
4. **Disassembly Fallback**: For problematic lines, disassemble the corresponding bytes from the full assembly to get the correct instruction encoding

This strategy allows the system to maintain line-to-line correlation while still supporting forward and backward label references.

### Current Implementation

The current code in [app/assemble.py:59]() only performs the full assembly step:

```python
assembled_code = current_keystone.asm_new(code['code'], current_offset)[0]
```

The line-by-line re-assembly logic described in the comments is not present in the provided code, suggesting either:
- It is implemented in the forked Keystone library itself
- It is handled elsewhere in the codebase
- The feature is planned but not yet fully implemented

**Label Resolution Concept Diagram**

```mermaid
graph TB
    Input["Multi-line assembly code<br/>with label definitions and references"]
    
    Pass1["Pass 1: Full Assembly<br/>asm_new(full_code, offset)"]
    FullBytes["Complete byte array<br/>with resolved labels"]
    
    Pass2["Pass 2: Line-by-Line Assembly<br/>(described in comments)"]
    
    LineOK["Lines without labels<br/>assemble individually"]
    LineLabel["Lines with label refs<br/>catch exceptions"]
    
    Disasm["Disassemble bytes<br/>from Pass 1 result"]
    
    FinalResult["Line-correlated output<br/>with label support"]
    
    Input --> Pass1
    Pass1 --> FullBytes
    
    FullBytes --> Pass2
    
    Pass2 --> LineOK
    Pass2 --> LineLabel
    
    LineLabel --> Disasm
    FullBytes --> Disasm
    
    LineOK --> FinalResult
    Disasm --> FinalResult
```

**Sources:** [app/assemble.py:49-59]()

---

## Error Handling

When Keystone encounters an error during assembly (invalid instruction, syntax error, undefined symbol), it raises an exception. The handler in [app/assemble.py:62-65]() catches these exceptions and processes them:

```python
except Exception as e:
    print(e)
    emit('error', str(e).split("(")[0])  # Super hack to get the first part of a Keystone error message
    return
```

The error processing performs two operations:

1. **Log to Console**: Print the full exception for debugging via `print(e)`
2. **Send to Client**: Extract and emit only the first part of the error message before the first `(` character

This truncation is necessary because Keystone error messages often include verbose internal details in parentheses that are not useful for end users.

**Error Flow Diagram**

```mermaid
graph LR
    Assembly["asm_new(code, offset)"]
    
    Exception["Keystone Exception<br/>(syntax error, invalid instruction, etc.)"]
    
    Print["print(e)<br/>(server console log)"]
    
    Parse["str(e).split('(')[0]<br/>(extract user-friendly part)"]
    
    Emit["emit('error', message)<br/>(send to client)"]
    
    Client["Client displays error<br/>in msg-box element"]
    
    Assembly -.->|"raises"| Exception
    Exception --> Print
    Exception --> Parse
    Parse --> Emit
    Emit --> Client
```

**Sources:** [app/assemble.py:62-65]()

---

## Integration with Session Management

The assembly handler retrieves the current user's architecture settings from Flask session storage via the `get_settings()` function imported from `app.settings` [app/assemble.py:4]():

```python
from .settings import get_settings
```

This function is called at the start of each assembly request in [app/assemble.py:41]():

```python
current_settings = get_settings()
```

The returned settings dictionary contains keys for `ARCH`, `MODE`, `ENDIAN`, and `OFFSET`, which determine how the Keystone instance should be configured.

For details on how settings are managed and synchronized, see [Settings Management](#4.4).

**Sources:** [app/assemble.py:4](), [app/assemble.py:41]()

---

## Summary

The Keystone Assembly Engine integration in disasm.pro consists of several key components:

| Component | Location | Purpose |
|-----------|----------|---------|
| Fork Repository | `https://github.com/ret2got/keystone` | Custom version with line-to-line correlation |
| Submodule Config | [.gitmodules:1-4]() | Tracks fork as git submodule |
| Build Scripts | `keystone/make-share.sh` | Compiles shared library |
| Python Bindings | `keystone/bindings/python` | Provides Python API |
| Import Statement | [app/assemble.py:7]() | Makes Keystone classes available |
| Instance Creation | [app/assemble.py:58]() | Just-in-time `Ks` instantiation |
| Assembly Method | [app/assemble.py:59]() | `asm_new()` converts code to bytes |
| Event Handler | [app/assemble.py:38-65]() | WebSocket handler for assembly requests |
| Configuration | `app/constants.py` (keystone_modes) | Architecture/mode/endianness definitions |

The system creates Keystone instances dynamically based on user settings, performs assembly with offset support, handles errors gracefully, and uses a sophisticated label resolution strategy to enable line-by-line assembly with full symbol support.

**Sources:** [app/assemble.py:1-66](), [README.md:1-63](), [.gitmodules:1-4]()

---

# Page: Capstone Disassembly Engine

# Capstone Disassembly Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/__init__.py](app/__init__.py)
- [app/disassemble.py](app/disassemble.py)

</details>



## Purpose and Scope

This document describes the integration of the Capstone disassembly framework into disasm.pro. Capstone is a lightweight multi-platform, multi-architecture disassembly framework that converts machine code bytes into human-readable assembly instructions. This document covers how Capstone instances are initialized, managed, and used to perform real-time disassembly operations.

For information about the assembly process using Keystone, see [Keystone Assembly Engine](#6.1). For the end-to-end disassembly workflow including input parsing and UI updates, see [Disassembly Process](#4.2). For details on architecture configuration constants, see [Multi-Architecture Support](#4.3).

---

## Overview

Capstone is a multi-architecture disassembly engine that supports the same CPU families as Keystone (x86, ARM, MIPS, SPARC, PowerPC). The disasm.pro application uses Capstone as a Python library, installed via pip as listed in `requirements.txt`. Unlike Keystone (which uses a custom fork as a git submodule), Capstone is used as a standard library dependency without modifications.

The Capstone integration follows a pre-initialization pattern where all possible architecture/mode/endian combinations are instantiated at application startup, enabling fast switching between configurations without instantiation overhead during user interactions.

**Sources:** [app/disassemble.py:1-56](), [app/__init__.py:1-18]()

---

## Integration Architecture

The Capstone integration consists of three primary components:

1. **Instance Storage** - A nested dictionary structure (`capstone_instances`) that stores pre-initialized Capstone objects
2. **Initialization Function** - `init_capstone()` creates all instances at application startup
3. **WebSocket Handler** - `disassemble()` processes disassembly requests via SocketIO

### Component Diagram

```mermaid
graph TB
    subgraph "Application Initialization"
        AppInit["asm_ninja Flask app<br/>app/__init__.py"]
        InitCall["disassemble.init_capstone()"]
    end
    
    subgraph "Capstone Module (app/disassemble.py)"
        CapstoneDict["capstone_instances dict<br/>{ARCH: {MODE: {ENDIAN: Cs}}}"]
        InitFunc["init_capstone() function"]
        DisasmHandler["@ninja_socketio.on('disassemble')<br/>disassemble() function"]
        GetSettings["get_settings() from settings module"]
    end
    
    subgraph "External Dependencies"
        CapstoneLib["from capstone import *<br/>Cs class"]
        Constants["capstone_modes dict<br/>from constants module"]
    end
    
    subgraph "Runtime Components"
        SessionMgmt["Flask session<br/>User settings"]
        SocketIO["ninja_socketio<br/>Flask-SocketIO instance"]
    end
    
    AppInit --> InitCall
    InitCall --> InitFunc
    
    InitFunc --> Constants
    InitFunc --> CapstoneLib
    InitFunc --> CapstoneDict
    
    DisasmHandler --> SocketIO
    DisasmHandler --> GetSettings
    DisasmHandler --> CapstoneDict
    DisasmHandler --> SessionMgmt
    
    GetSettings --> SessionMgmt
    
    CapstoneLib -.->|"Creates instances"| CapstoneDict
```

**Sources:** [app/__init__.py:14-17](), [app/disassemble.py:1-8]()

---

## Instance Initialization

The `init_capstone()` function is called once during application startup [app/__init__.py:17](). It creates a three-level nested dictionary structure containing pre-initialized Capstone disassembler instances for every valid combination of architecture, mode, and endianness.

### Initialization Process

```mermaid
graph TB
    Start["init_capstone() called"]
    GlobalDict["Initialize empty<br/>capstone_instances = {}"]
    
    Start --> GlobalDict
    
    IterArch["For each ARCH in<br/>capstone_modes"]
    GlobalDict --> IterArch
    
    CreateArchDict["capstone_instances[ARCH] = {}"]
    IterArch --> CreateArchDict
    
    IterMode["For each MODE in<br/>current_arch['MODES']"]
    CreateArchDict --> IterMode
    
    CreateModeDict["capstone_instances[ARCH][MODE] = {}"]
    IterMode --> CreateModeDict
    
    IterEndian["For each ENDIAN in<br/>current_mode['ENDIAN']"]
    CreateModeDict --> IterEndian
    
    CreateInstance["Cs(arch_val, mode_val + endian_val)"]
    IterEndian --> CreateInstance
    
    StoreInstance["capstone_instances[ARCH][MODE][ENDIAN]<br/>= Cs instance"]
    CreateInstance --> StoreInstance
    
    Complete["All instances initialized"]
    StoreInstance --> Complete
```

The initialization logic [app/disassemble.py:10-27]() follows this pattern:

| Level | Key | Value | Source |
|-------|-----|-------|--------|
| 1 | Architecture string (e.g., "KS_ARCH_X86") | Dictionary of modes | `capstone_modes[ARCH]` |
| 2 | Mode string (e.g., "KS_MODE_64") | Dictionary of endiannesses | `current_arch['MODES'][MODE]` |
| 3 | Endianness string (e.g., "KS_MODE_LITTLE_ENDIAN") | Capstone `Cs` instance | Created via `Cs()` constructor |

Each `Cs` instance is created by combining:
- `current_arch['VAL']` - The Capstone architecture constant
- `current_mode['VAL']` - The Capstone mode constant
- `current_endian['VAL']` - The Capstone endianness constant

These values are added together using the `+` operator, as Capstone uses bitwise flags for configuration.

**Sources:** [app/disassemble.py:10-27]()

---

## Disassembly Request Handling

The `disassemble()` function is a SocketIO event handler that processes incoming disassembly requests from the client. It executes when the client emits a `'disassemble'` event.

### Request Processing Flow

```mermaid
sequenceDiagram
    participant Client as "Browser Client<br/>(disassemble.js)"
    participant SocketIO as "ninja_socketio"
    participant Handler as "disassemble()<br/>Event Handler"
    participant Settings as "get_settings()"
    participant Instances as "capstone_instances dict"
    participant Capstone as "Cs instance"
    
    Client->>SocketIO: emit('disassemble', {code: [[bytes]]})
    SocketIO->>Handler: Call disassemble(code)
    
    Handler->>Settings: get_settings()
    Settings-->>Handler: {ARCH, MODE, ENDIAN, OFFSET}
    
    Handler->>Instances: capstone_instances[ARCH][MODE][ENDIAN]
    Instances-->>Handler: current_capstone (Cs instance)
    
    Handler->>Handler: Parse OFFSET to integer
    Handler->>Handler: Flatten code array to bytes
    
    Handler->>Capstone: disasm(code_bytes, offset)
    
    loop For each instruction
        Capstone-->>Handler: Instruction object
        Handler->>Handler: Format "{mnemonic} {op_str}\n"
    end
    
    Handler->>SocketIO: emit('disassembled', output_string)
    SocketIO-->>Client: Disassembled instructions
    
    alt Error Occurs
        Handler->>SocketIO: emit('error', error_message)
        SocketIO-->>Client: Error display
    end
```

**Sources:** [app/disassemble.py:29-51]()

### Request Processing Steps

The disassembly handler [app/disassemble.py:29-51]() performs the following operations:

1. **Retrieve Settings** [app/disassemble.py:32]()
   - Calls `get_settings()` to get current user configuration
   - Extracts `ARCH`, `MODE`, `ENDIAN`, and `OFFSET` from session

2. **Select Capstone Instance** [app/disassemble.py:34]()
   - Uses triple dictionary lookup: `capstone_instances[ARCH][MODE][ENDIAN]`
   - Retrieves the pre-initialized instance matching user settings

3. **Parse Offset** [app/disassemble.py:36-38]()
   - Attempts to parse offset as hexadecimal first
   - Falls back to decimal parsing if hex parsing fails
   - Offset determines the starting address for disassembly

4. **Flatten Input Array** [app/disassemble.py:40]()
   - Input format: `code['code']` contains a list of byte arrays
   - Uses list comprehension to flatten: `bytes([X for Y in code['code'] for X in Y])`
   - Creates a single `bytes` object for Capstone

5. **Disassemble** [app/disassemble.py:44-45]()
   - Calls `current_capstone.disasm(code_to_disassemble, current_offset)`
   - Returns an iterator of instruction objects
   - Each instruction has `mnemonic` (opcode) and `op_str` (operands)

6. **Format Output** [app/disassemble.py:42-45]()
   - Builds output string by concatenating: `"{mnemonic} {op_str}\n"`
   - Creates newline-separated list of instructions

7. **Emit Result** [app/disassemble.py:47]()
   - Sends `'disassembled'` event with output string back to client

**Sources:** [app/disassemble.py:29-47]()

---

## Instance Selection Logic

The selection of the appropriate Capstone instance is based on user settings stored in the Flask session. The following diagram shows how settings map to specific instances:

```mermaid
graph LR
    subgraph "Session Settings"
        Setting["session['settings']<br/>{ARCH: str, MODE: str,<br/>ENDIAN: str, OFFSET: str}"]
    end
    
    subgraph "Instance Dictionary Structure"
        Level1["capstone_instances[ARCH]"]
        Level2["[ARCH][MODE]"]
        Level3["[ARCH][MODE][ENDIAN]"]
        Instance["Cs instance"]
    end
    
    subgraph "Disassembly Operation"
        Disasm["current_capstone.disasm(<br/>bytes, offset)"]
        Result["Iterator of<br/>Instruction objects"]
    end
    
    Setting -->|"ARCH key"| Level1
    Level1 -->|"MODE key"| Level2
    Level2 -->|"ENDIAN key"| Level3
    Level3 --> Instance
    
    Instance --> Disasm
    Disasm --> Result
```

The instance selection code [app/disassemble.py:34]() uses direct dictionary access:

```python
current_capstone = capstone_instances[current_settings['ARCH']][current_settings['MODE']][current_settings['ENDIAN']]
```

This assumes that:
- All settings keys exist in the nested dictionary
- Settings values exactly match the keys used during initialization
- The `constants.capstone_modes` structure is synchronized with client-side architecture definitions

**Sources:** [app/disassemble.py:32-34](), [app/disassemble.py:4]()

---

## Data Structures

### Input Format

The `code` parameter received by the disassembly handler has the following structure:

```python
{
    'code': [
        [byte, byte, ...],  # First chunk
        [byte, byte, ...],  # Second chunk
        # ... more chunks
    ]
}
```

This nested array structure is flattened before passing to Capstone [app/disassemble.py:40]().

### Output Format

The disassembly output is a plain text string with one instruction per line:

```
mnemonic operands
mnemonic operands
mnemonic operands
```

For example:
```
push rbp
mov rbp, rsp
sub rsp, 0x10
```

Each line is formatted as `"{} {}\n".format(instr.mnemonic, instr.op_str)` [app/disassemble.py:45]().

**Sources:** [app/disassemble.py:40-45]()

---

## Error Handling

The disassembly handler wraps all processing in a try-except block [app/disassemble.py:31-51]() to catch and handle errors gracefully:

| Error Type | Handling | Client Notification |
|------------|----------|---------------------|
| Capstone exceptions | Caught by outer try-except | Error message emitted via `'error'` event |
| Invalid offset format | Caught during int parsing | Falls back to decimal, continues processing |
| Dictionary key errors | Not explicitly caught | Would propagate to outer except |
| Invalid machine code | Capstone returns empty iterator | Results in empty output string |

When an error occurs:
1. Exception is caught at [app/disassemble.py:48-51]()
2. Exception is converted to string: `str(e)`
3. First part of error message extracted: `.split("(")[0]`
4. Error emitted to client: `emit('error', error_message)`

The comment at [app/disassemble.py:50]() notes this is a "Super hack to get the first part of a Keystone error message," suggesting the error handling was initially copied from the Keystone handler and may parse error messages incorrectly for Capstone exceptions.

**Sources:** [app/disassemble.py:48-51]()

---

## Module Imports and Dependencies

The `app/disassemble.py` module has the following dependencies:

| Import | Purpose | Usage |
|--------|---------|-------|
| `from . import ninja_socketio` | SocketIO app instance | Decorator for event handler registration |
| `from .settings import get_settings` | Settings retrieval | Get current user architecture configuration |
| `from flask import session` | Session management | Imported but not directly used (accessed via `get_settings`) |
| `from .constants import capstone_modes` | Architecture definitions | Define valid architecture/mode/endian combinations |
| `from capstone import *` | Capstone library | `Cs` class for disassembler instances |
| `from flask_socketio import emit` | Event emission | Send results back to client |

The wildcard import `from capstone import *` [app/disassemble.py:5]() makes all Capstone constants and classes available, though only the `Cs` class is explicitly used in the module.

**Sources:** [app/disassemble.py:1-6]()

---

## Comparison with Keystone Integration

While both Keystone and Capstone integrations follow similar patterns, there are key differences:

| Aspect | Keystone | Capstone |
|--------|----------|----------|
| Installation | Git submodule, custom fork, manual build | Standard pip package |
| Modifications | Forked for line-to-line correlation | Unmodified library |
| Instance creation | `Ks()` constructor | `Cs()` constructor |
| Primary method | `ks.asm()` | `cs.disasm()` |
| Output format | Returns bytes and instruction count | Returns iterator of instruction objects |
| Initialization call | Commented out in current version | Active: `disassemble.init_capstone()` |

The fact that `assemble.init_keystone()` is commented out at [app/__init__.py:16]() while `disassemble.init_capstone()` is active [app/__init__.py:17]() suggests that Keystone instances may be initialized lazily or through a different mechanism, while Capstone instances are always pre-initialized at startup.

**Sources:** [app/__init__.py:14-17]()

---

# Page: Ace Editor Integration

# Ace Editor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/static/js/index.js](app/static/js/index.js)
- [app/static/js/libs/ace/README.md](app/static/js/libs/ace/README.md)
- [app/static/js/libs/ace/ace-modules.d.ts](app/static/js/libs/ace/ace-modules.d.ts)

</details>



This document describes the integration of the Ace Editor library into disasm.pro, covering the specific build variant used, how the two editor instances (`asm_editor` and `machine_editor`) are initialized and configured, the available modules and themes, and how the application handles editor events. For information about the overall frontend architecture and how editors fit into the UI layout, see [Frontend Architecture](#3.2) and [Code Editors](#5.2).

## Overview

Ace Editor is a standalone code editor written in JavaScript that provides syntax highlighting, code editing, and text manipulation capabilities. The disasm.pro application uses Ace Editor to create two distinct editor instances: one for assembly code input and one for machine code output/input. The library is served as a static asset from the local filesystem at [app/static/js/libs/ace/]().

**Sources:** [app/static/js/libs/ace/README.md:1-24]()

### Build Variant

The Ace Editor library provides four build variants:

| Variant | Description |
|---------|-------------|
| `src` | Concatenated but not minified |
| `src-min` | Concatenated and minified with uglify.js |
| `src-noconflict` | Uses `ace.require` instead of `require` |
| `src-min-noconflict` | Concatenated, minified, uses `ace.require` |

The disasm.pro application uses pre-built Ace Editor files without specifying a particular variant explicitly. The core Ace library is loaded via a script tag in the HTML, making the `ace.edit()` function globally available.

**Sources:** [app/static/js/libs/ace/README.md:12-17]()

## Editor Instances

### Architecture Overview

```mermaid
graph TB
    subgraph "HTML_Elements"
        AsmDiv["div#asm_editor<br/>(Assembly Input Container)"]
        MachDiv["div#machine_editor<br/>(Machine Code Container)"]
    end
    
    subgraph "Ace_Editor_Instances"
        AsmEditor["asm_editor<br/>(ace.Editor instance)"]
        MachEditor["machine_editor<br/>(ace.Editor instance)"]
    end
    
    subgraph "Ace_Library_Components"
        AceCore["ace.edit()<br/>(Factory function)"]
        TwilightTheme["ace/theme/twilight"]
        Asmx86Mode["ace/mode/assembly_x86"]
        TextMode["ace/mode/text"]
        SessionObj["ace.EditSession"]
    end
    
    subgraph "Event_Handlers"
        AsmChange["asm_editor.session.on('change')<br/>(Lines 50-55)"]
        MachChange["machine_editor.session.on('change')<br/>(Lines 57-62)"]
    end
    
    subgraph "Application_Logic"
        SendAsm["send_asm_update()"]
        SendMach["send_machine_update()"]
        GlobalStorage["global_settings<br/>(localStorage)"]
    end
    
    AsmDiv -->|"ace.edit('asm_editor')"| AceCore
    MachDiv -->|"ace.edit('machine_editor')"| AceCore
    
    AceCore --> AsmEditor
    AceCore --> MachEditor
    
    TwilightTheme --> AsmEditor
    TwilightTheme --> MachEditor
    Asmx86Mode --> AsmEditor
    TextMode --> MachEditor
    
    AsmEditor --> SessionObj
    MachEditor --> SessionObj
    
    SessionObj --> AsmChange
    SessionObj --> MachChange
    
    AsmChange --> GlobalStorage
    MachChange --> GlobalStorage
    
    AsmChange --> SendAsm
    MachChange --> SendMach
```

**Sources:** [app/static/js/index.js:88-105](), [app/static/js/index.js:50-62]()

### asm_editor Configuration

The `asm_editor` instance is configured for editing assembly language code. It is initialized in the `init_settings()` function with the following configuration:

```
asm_editor = ace.edit("asm_editor")
```

**Configuration Options:**

| Property | Value | Description |
|----------|-------|-------------|
| Theme | `"ace/theme/twilight"` | Dark theme for visual consistency |
| Mode | `"ace/mode/assembly_x86"` | Syntax highlighting for x86 assembly |
| Show Print Margin | `false` | Disables vertical line indicator |
| Font Size | `"16px"` | Larger font for readability |
| Font Family | `"Courier New", Courier, monospace` | Monospace font for code alignment |
| Initial Value | `global_settings.asm_code` | Restored from localStorage |

The assembly editor uses the x86 assembly mode regardless of the selected architecture. This mode provides basic keyword highlighting and comment support suitable for assembly syntax across different architectures.

**Sources:** [app/static/js/index.js:88-94]()

### machine_editor Configuration

The `machine_editor` instance displays and accepts machine code in hexadecimal format. It is configured as a plain text editor with specific formatting requirements:

```
machine_editor = ace.edit("machine_editor")
```

**Configuration Options:**

| Property | Value | Description |
|----------|-------|-------------|
| Theme | `"ace/theme/twilight"` | Matches asm_editor theme |
| Mode | `"ace/mode/text"` | Plain text, no syntax highlighting |
| Auto Indent | `false` | Prevents automatic indentation |
| Show Print Margin | `false` | Disables vertical line indicator |
| Show Gutter | `false` | Hides line numbers for cleaner display |
| Font Size | `"16px"` | Matches asm_editor size |
| Font Family | `"Courier New", Courier, monospace` | Monospace for hex alignment |
| Indented Soft Wrap | `false` | Prevents wrapped line indentation |
| Initial Value | `global_settings.machine_code` | Restored from localStorage |

The machine editor is intentionally configured as plain text because it displays hexadecimal bytes in a custom prettified format that doesn't correspond to standard syntax highlighting patterns.

**Sources:** [app/static/js/index.js:96-105]()

## Available Components

The Ace Editor build included in disasm.pro contains a comprehensive set of components that could be utilized for future enhancements. The [app/static/js/libs/ace/ace-modules.d.ts]() file provides TypeScript module declarations for all available components.

### Extensions

The following extensions are available but not currently used in the application:

| Extension | Module Path |
|-----------|-------------|
| Beautify | `ace-builds/src-noconflict/ext-beautify` |
| Elastic Tabstops | `ace-builds/src-noconflict/ext-elastic_tabstops_lite` |
| Emmet | `ace-builds/src-noconflict/ext-emmet` |
| Error Marker | `ace-builds/src-noconflict/ext-error_marker` |
| Keybinding Menu | `ace-builds/src-noconflict/ext-keybinding_menu` |
| Language Tools | `ace-builds/src-noconflict/ext-language_tools` |
| Linking | `ace-builds/src-noconflict/ext-linking` |
| Mode List | `ace-builds/src-noconflict/ext-modelist` |
| Options | `ace-builds/src-noconflict/ext-options` |
| RTL Support | `ace-builds/src-noconflict/ext-rtl` |
| Search Box | `ace-builds/src-noconflict/ext-searchbox` |
| Settings Menu | `ace-builds/src-noconflict/ext-settings_menu` |
| Spellcheck | `ace-builds/src-noconflict/ext-spellcheck` |
| Split View | `ace-builds/src-noconflict/ext-split` |
| Static Highlight | `ace-builds/src-noconflict/ext-static_highlight` |
| Status Bar | `ace-builds/src-noconflict/ext-statusbar` |
| Textarea | `ace-builds/src-noconflict/ext-textarea` |
| Theme List | `ace-builds/src-noconflict/ext-themelist` |
| Whitespace | `ace-builds/src-noconflict/ext-whitespace` |

**Sources:** [app/static/js/libs/ace/ace-modules.d.ts:1-19]()

### Language Modes

The build includes 160+ language modes. The application currently uses only two:

**Active Modes:**

| Mode | Module Path | Used By |
|------|-------------|---------|
| Assembly x86 | `ace-builds/src-noconflict/mode-assembly_x86` | `asm_editor` |
| Plain Text | `ace-builds/src-noconflict/mode-text` | `machine_editor` |

**Other Relevant Modes Available:**

The build includes other assembly and low-level modes that could be utilized for multi-architecture syntax support:

- `mode-c_cpp` - C/C++ syntax
- `mode-makefile` - Makefile syntax  
- `mode-python` - Python syntax (used by backend)
- `mode-sh` - Shell script syntax

**Sources:** [app/static/js/libs/ace/ace-modules.d.ts:22-182](), [app/static/js/index.js:90](), [app/static/js/index.js:98]()

### Themes

The build includes 37 themes. The application uses the "twilight" dark theme for both editors:

**Active Theme:**

| Theme | Module Path | Description |
|-------|-------------|-------------|
| Twilight | `ace-builds/src-noconflict/theme-twilight` | Dark theme used by both editors |

**Other Available Dark Themes:**

| Theme | Module Path |
|-------|-------------|
| Ambiance | `ace-builds/src-noconflict/theme-ambiance` |
| Chaos | `ace-builds/src-noconflict/theme-chaos` |
| Clouds Midnight | `ace-builds/src-noconflict/theme-clouds_midnight` |
| Cobalt | `ace-builds/src-noconflict/theme-cobalt` |
| Dracula | `ace-builds/src-noconflict/theme-dracula` |
| Gruvbox | `ace-builds/src-noconflict/theme-gruvbox` |
| Idle Fingers | `ace-builds/src-noconflict/theme-idle_fingers` |
| Monokai | `ace-builds/src-noconflict/theme-monokai` |
| Pastel on Dark | `ace-builds/src-noconflict/theme-pastel_on_dark` |
| Solarized Dark | `ace-builds/src-noconflict/theme-solarized_dark` |
| Terminal | `ace-builds/src-noconflict/theme-terminal` |
| Tomorrow Night | `ace-builds/src-noconflict/theme-tomorrow_night` |
| Tomorrow Night Blue | `ace-builds/src-noconflict/theme-tomorrow_night_blue` |
| Tomorrow Night Bright | `ace-builds/src-noconflict/theme-tomorrow_night_bright` |
| Tomorrow Night Eighties | `ace-builds/src-noconflict/theme-tomorrow_night_eighties` |
| Vibrant Ink | `ace-builds/src-noconflict/theme-vibrant_ink` |

**Sources:** [app/static/js/libs/ace/ace-modules.d.ts:183-219](), [app/static/js/index.js:89](), [app/static/js/index.js:97]()

### Keybindings

The build includes alternative keybinding schemes, though the default keybindings are used in the application:

| Keybinding | Module Path | Description |
|------------|-------------|-------------|
| Emacs | `ace-builds/src-noconflict/keybinding-emacs` | Emacs-style key bindings |
| Vim | `ace-builds/src-noconflict/keybinding-vim` | Vim-style key bindings |

**Sources:** [app/static/js/libs/ace/ace-modules.d.ts:20-21]()

## Event Handling and State Management

### Change Event Flow

```mermaid
sequenceDiagram
    participant User
    participant AsmEditor as "asm_editor<br/>(Ace Editor)"
    participant AsmHandler as "asm_editor.session<br/>change handler<br/>(Lines 50-55)"
    participant MachEditor as "machine_editor<br/>(Ace Editor)"
    participant MachHandler as "machine_editor.session<br/>change handler<br/>(Lines 57-62)"
    participant MutexLock as "mutex_lock<br/>(Boolean)"
    participant Storage as "global_settings<br/>(localStorage)"
    participant WebSocket as "socket.emit()"
    
    User->>AsmEditor: "Type assembly code"
    AsmEditor->>AsmHandler: "Fires 'change' event"
    AsmHandler->>MutexLock: "Check mutex_lock"
    alt mutex_lock is false
        AsmHandler->>Storage: "global_settings.asm_code = getValue()"
        AsmHandler->>Storage: "global_settings.last_focus = 0"
        AsmHandler->>WebSocket: "send_asm_update()"
    else mutex_lock is true
        AsmHandler->>AsmHandler: "return (prevent loop)"
    end
    
    User->>MachEditor: "Type machine code"
    MachEditor->>MachHandler: "Fires 'change' event"
    MachHandler->>MutexLock: "Check mutex_lock"
    alt mutex_lock is false
        MachHandler->>Storage: "global_settings.machine_code = getValue()"
        MachHandler->>Storage: "global_settings.last_focus = 1"
        MachHandler->>WebSocket: "send_machine_update()"
    else mutex_lock is true
        MachHandler->>MachHandler: "return (prevent loop)"
    end
```

**Sources:** [app/static/js/index.js:50-62](), [app/static/js/index.js:8]()

### Change Event Listeners

Both editors register change event listeners on their sessions to track user input and trigger processing:

**asm_editor Change Handler:**

The assembly editor's change handler fires whenever the user modifies the assembly code. It performs the following actions:

1. Saves the current editor content to `global_settings.asm_code`
2. Checks `mutex_lock` to prevent infinite update loops (when programmatically setting editor content)
3. Sets `global_settings.last_focus = 0` to indicate the assembly editor has focus
4. Calls `send_asm_update()` to trigger assembly processing

**machine_editor Change Handler:**

The machine code editor's change handler mirrors the assembly editor's behavior:

1. Saves the current editor content to `global_settings.machine_code`
2. Checks `mutex_lock` to prevent infinite update loops
3. Sets `global_settings.last_focus = 1` to indicate the machine editor has focus
4. Calls `send_machine_update()` to trigger disassembly processing

**Sources:** [app/static/js/index.js:50-62]()

### Mutex Lock Pattern

The `mutex_lock` variable is a critical synchronization mechanism that prevents infinite update loops between the two editors:

```mermaid
graph TB
    subgraph "Update_Cycle_Without_Mutex"
        UserTypes1["User types in asm_editor"]
        Assembles1["Assembly triggered"]
        UpdateMach1["machine_editor.setValue() called"]
        FiresChange1["Fires machine_editor change event"]
        Disassembles1["Disassembly triggered"]
        UpdateAsm1["asm_editor.setValue() called"]
        FiresChange2["Fires asm_editor change event"]
        Loop1["Infinite loop continues..."]
        
        UserTypes1 --> Assembles1
        Assembles1 --> UpdateMach1
        UpdateMach1 --> FiresChange1
        FiresChange1 --> Disassembles1
        Disassembles1 --> UpdateAsm1
        UpdateAsm1 --> FiresChange2
        FiresChange2 --> Loop1
    end
    
    subgraph "Update_Cycle_With_Mutex"
        UserTypes2["User types in asm_editor"]
        Assembles2["Assembly triggered"]
        SetMutex["mutex_lock = true"]
        UpdateMach2["machine_editor.setValue() called"]
        FiresChange3["Fires machine_editor change event"]
        CheckMutex["Handler checks mutex_lock"]
        Return["Handler returns immediately"]
        ClearMutex["mutex_lock = false"]
        
        UserTypes2 --> Assembles2
        Assembles2 --> SetMutex
        SetMutex --> UpdateMach2
        UpdateMach2 --> FiresChange3
        FiresChange3 --> CheckMutex
        CheckMutex --> Return
        Return --> ClearMutex
    end
```

**Sources:** [app/static/js/index.js:8](), [app/static/js/index.js:52](), [app/static/js/index.js:59]()

### Value Setting and Retrieval

The application uses standard Ace Editor APIs for reading and writing editor content:

**Reading Values:**

| Function | Usage | Location |
|----------|-------|----------|
| `asm_editor.getValue()` | Retrieve current assembly code | Change handler |
| `machine_editor.getValue()` | Retrieve current machine code | Change handler |

**Writing Values:**

| Function | Usage | Location |
|----------|-------|----------|
| `asm_editor.session.setValue()` | Set initial assembly code | [app/static/js/index.js:92]() |
| `machine_editor.session.setValue()` | Set initial machine code | [app/static/js/index.js:105]() |

The `setValue()` method is called through the session object rather than directly on the editor, following Ace Editor best practices. Note that calling `setValue()` triggers the `change` event, which is why the mutex lock is necessary when updating editors programmatically.

**Sources:** [app/static/js/index.js:51](), [app/static/js/index.js:58](), [app/static/js/index.js:92](), [app/static/js/index.js:105]()

## Configuration Reference

### Complete Editor Configuration Matrix

```mermaid
graph LR
    subgraph "asm_editor_Configuration"
        AsmCore["ace.edit('asm_editor')"]
        AsmTheme["setTheme('ace/theme/twilight')"]
        AsmMode["setMode('ace/mode/assembly_x86')"]
        AsmMargin["setShowPrintMargin(false)"]
        AsmFont["setFontSize('16px')"]
        AsmFamily["setOptions(fontFamily: Courier)"]
        AsmValue["setValue(global_settings.asm_code)"]
        
        AsmCore --> AsmTheme
        AsmCore --> AsmMode
        AsmCore --> AsmMargin
        AsmCore --> AsmFont
        AsmCore --> AsmFamily
        AsmCore --> AsmValue
    end
    
    subgraph "machine_editor_Configuration"
        MachCore["ace.edit('machine_editor')"]
        MachTheme["setTheme('ace/theme/twilight')"]
        MachMode["setMode('ace/mode/text')"]
        MachIndent["autoIndent = false"]
        MachMargin["setShowPrintMargin(false)"]
        MachGutter["renderer.setShowGutter(false)"]
        MachFont["setFontSize('16px')"]
        MachFamily["setOptions(fontFamily: Courier)"]
        MachWrap["setOption('indentedSoftWrap', false)"]
        MachValue["setValue(global_settings.machine_code)"]
        
        MachCore --> MachTheme
        MachCore --> MachMode
        MachCore --> MachIndent
        MachCore --> MachMargin
        MachCore --> MachGutter
        MachCore --> MachFont
        MachCore --> MachFamily
        MachCore --> MachWrap
        MachCore --> MachValue
    end
```

**Sources:** [app/static/js/index.js:88-105]()

### Editor Options Summary

| Option Category | asm_editor | machine_editor |
|----------------|------------|----------------|
| **Theme** | twilight | twilight |
| **Mode** | assembly_x86 | text |
| **Font Size** | 16px | 16px |
| **Font Family** | Courier New | Courier New |
| **Print Margin** | Hidden | Hidden |
| **Line Numbers** | Visible (default) | Hidden |
| **Auto Indent** | Enabled (default) | Disabled |
| **Soft Wrap Indent** | Enabled (default) | Disabled |

The key difference between the two editors is that `machine_editor` is configured to be more minimal: it hides line numbers (gutter), disables auto-indent, and uses plain text mode instead of syntax highlighting. This reflects its role as a display area for formatted hexadecimal output rather than a traditional code editor.

**Sources:** [app/static/js/index.js:88-105]()

## Integration Patterns

### Initialization Sequence

The Ace Editor instances are initialized as part of the `init_settings()` function, which is called during the page load event:

1. Check if settings exist in localStorage
2. Initialize default settings if needed
3. Create `asm_editor` instance by calling `ace.edit("asm_editor")`
4. Configure `asm_editor` theme, mode, and options
5. Set initial value from `global_settings.asm_code`
6. Create `machine_editor` instance by calling `ace.edit("machine_editor")`
7. Configure `machine_editor` theme, mode, and options
8. Set initial value from `global_settings.machine_code`
9. Register change event listeners on both editor sessions
10. Synchronize settings with server

This initialization occurs before any WebSocket communication, ensuring the editors are ready to display results when assembly/disassembly responses arrive.

**Sources:** [app/static/js/index.js:71-112]()

### Storage Integration

Both editors integrate with the browser's localStorage through the `global_settings` object to persist editor content across page reloads:

| Storage Key | Purpose | Updated By |
|-------------|---------|------------|
| `global_settings.asm_code` | Persisted assembly code | asm_editor change handler |
| `global_settings.machine_code` | Persisted machine code display | machine_editor change handler |
| `global_settings.last_focus` | Tracks which editor was last edited | Both change handlers |

The `last_focus` field (0 for assembly, 1 for machine code) is used to determine which operation to trigger when settings are updated, ensuring the appropriate editor's content is reprocessed with the new architecture configuration.

**Sources:** [app/static/js/index.js:51](), [app/static/js/index.js:58](), [app/static/js/index.js:80-83](), [app/static/js/index.js:123-125]()

---

# Page: Development Guide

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

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [app/.gitignore](app/.gitignore)
- [app/__init__.py](app/__init__.py)

</details>



## Purpose and Scope

This document describes the directory layout and file organization of the disasm.pro codebase. It provides a roadmap for developers to understand where different components are located and how the project is structured on disk. For information about the runtime architecture and component interactions, see [System Architecture](#3). For details on configuration files and version control setup, see [Configuration and Version Control](#7.2).

---

## Root Directory Structure

The project follows a standard Flask application layout with additional directories for static assets and the Keystone submodule.

```mermaid
graph TB
    Root["/"]
    
    Root --> NinjaPy["ninja.py<br/>(Main Entry Point)"]
    Root --> AppDir["app/<br/>(Flask Application)"]
    Root --> StaticDir["static/<br/>(Frontend Assets)"]
    Root --> KeystoneDir["keystone/<br/>(Git Submodule)"]
    Root --> ReqFile["requirements.txt"]
    Root --> ReadmeFile["README.md"]
    Root --> GitIgnore[".gitignore"]
    Root --> FlaskSession["flask_session/<br/>(Session Storage)"]
    
    AppDir --> InitPy["__init__.py<br/>(Flask Setup)"]
    AppDir --> IndexPy["index.py<br/>(Route Handler)"]
    AppDir --> AsmPy["assemble.py<br/>(Assembly Logic)"]
    AppDir --> DisasmPy["disassemble.py<br/>(Disassembly Logic)"]
    AppDir --> SettingsPy["settings.py<br/>(Config Management)"]
    AppDir --> ConstantsPy["constants.py<br/>(Architecture Defs)"]
    AppDir --> AppGitIgnore[".gitignore"]
    
    StaticDir --> CSSDir["css/"]
    StaticDir --> JSDir["js/"]
    StaticDir --> AceDir["ace/"]
    StaticDir --> EasyDD["easydropdown/"]
    
    CSSDir --> DarkCSS["dark.css"]
    CSSDir --> W3CSS["w3.css"]
    
    JSDir --> IndexJS["index.js"]
    JSDir --> AsmJS["assemble.js"]
    JSDir --> DisasmJS["disassemble.js"]
    JSDir --> ConstJS["constants.js"]
```

**Sources:** [README.md:1-63](), [.gitignore:1-2](), [app/.gitignore:1-2](), [app/__init__.py:1-18]()

### Key Components

| Path | Type | Purpose |
|------|------|---------|
| `ninja.py` | Entry Point | Main application launcher that starts the Flask server |
| `app/` | Directory | Flask application package containing all backend logic |
| `static/` | Directory | Frontend assets (CSS, JavaScript, libraries) |
| `keystone/` | Submodule | Forked Keystone assembly engine (see [Keystone Assembly Engine](#6.1)) |
| `flask_session/` | Directory | Server-side session storage (ignored by git) |
| `requirements.txt` | Config | Python package dependencies |
| `.gitignore` | Config | Git ignore patterns for session files |

**Sources:** [README.md:1-63](), [.gitignore:1-2]()

---

## Flask Application Directory (`app/`)

The `app/` directory contains all backend Python modules organized as a Flask application package.

```mermaid
graph LR
    subgraph "app/ Package"
        InitPy["__init__.py"]
        IndexPy["index.py"]
        AsmPy["assemble.py"]
        DisasmPy["disassemble.py"]
        SettingsPy["settings.py"]
        ConstantsPy["constants.py"]
        AppIgnore[".gitignore"]
    end
    
    subgraph "Initialization Flow"
        FlaskInit["Flask(&#95;&#95;name&#95;&#95;)"]
        SocketIOInit["SocketIO(asm_ninja)"]
        SessionInit["Session(asm_ninja)"]
    end
    
    subgraph "Module Imports"
        Import1["from . import index"]
        Import2["from . import assemble"]
        Import3["from . import disassemble"]
        Import4["from . import settings"]
    end
    
    subgraph "Engine Initialization"
        InitCapstone["disassemble.init_capstone()"]
    end
    
    InitPy --> FlaskInit
    InitPy --> SocketIOInit
    InitPy --> SessionInit
    InitPy --> Import1
    InitPy --> Import2
    InitPy --> Import3
    InitPy --> Import4
    InitPy --> InitCapstone
    
    Import1 -.-> IndexPy
    Import2 -.-> AsmPy
    Import3 -.-> DisasmPy
    Import4 -.-> SettingsPy
```

**Sources:** [app/__init__.py:1-18]()

### Module Organization

| Module | Purpose | Key Exports |
|--------|---------|-------------|
| `__init__.py` | Package initialization | `asm_ninja` (Flask app), `ninja_socketio` (SocketIO instance) |
| `index.py` | Route handlers | Serves `index.html` template |
| `assemble.py` | Assembly operations | SocketIO handler for `'assemble'` event, Keystone instance management |
| `disassemble.py` | Disassembly operations | SocketIO handler for `'disassemble'` event, Capstone instance management |
| `settings.py` | Configuration management | SocketIO handlers for `'get_settings'` and `'update_settings'` events |
| `constants.py` | Architecture definitions | `keystone_modes`, `capstone_modes` dictionaries |
| `.gitignore` | Version control | Ignores `__pycache__` directory |

**Sources:** [app/__init__.py:1-18](), [app/.gitignore:1-2]()

### Application Initialization Sequence

The [`app/__init__.py:1-18`]() module executes the following initialization steps:

1. **Flask Instance Creation** - Creates `asm_ninja` Flask application object ([app/__init__.py:5]())
2. **Configuration** - Sets `SECRET_KEY` and `SESSION_TYPE` ([app/__init__.py:8-9]())
3. **Session Setup** - Initializes filesystem-based session storage ([app/__init__.py:11]())
4. **SocketIO Integration** - Creates `ninja_socketio` WebSocket handler ([app/__init__.py:12]())
5. **Module Imports** - Imports route and event handlers ([app/__init__.py:14]())
6. **Engine Initialization** - Calls `disassemble.init_capstone()` ([app/__init__.py:17]())

Note: Line 16 shows a commented-out call to `assemble.init_keystone()`, suggesting Keystone instances may be initialized lazily or on-demand rather than at startup.

**Sources:** [app/__init__.py:1-18]()

---

## Static Assets Directory (`static/`)

The `static/` directory contains all frontend resources served to the browser.

```mermaid
graph TB
    StaticRoot["static/"]
    
    StaticRoot --> Templates["templates/<br/>(HTML)"]
    StaticRoot --> CSS["css/<br/>(Stylesheets)"]
    StaticRoot --> JS["js/<br/>(JavaScript)"]
    StaticRoot --> Ace["ace/<br/>(Editor Library)"]
    StaticRoot --> EasyDD["easydropdown/<br/>(UI Component)"]
    
    Templates --> IndexHTML["index.html<br/>(Main UI)"]
    
    CSS --> W3CSS["w3.css<br/>(Framework)"]
    CSS --> DarkCSS["dark.css<br/>(Custom Theme)"]
    
    JS --> IndexJS["index.js<br/>(Main Controller)"]
    JS --> AssembleJS["assemble.js<br/>(Assembly Handler)"]
    JS --> DisassembleJS["disassemble.js<br/>(Disassembly Handler)"]
    JS --> ConstantsJS["constants.js<br/>(Architecture Config)"]
    
    Ace --> AceCore["ace.js<br/>(Core Editor)"]
    Ace --> AceModes["mode-assembly.js<br/>ext-language_tools.js"]
    Ace --> AceThemes["theme-tomorrow_night.js"]
    
    EasyDD --> EDDJS["easydropdown.min.js"]
    EasyDD --> EDDCSS["easydropdown.min.css"]
```

**Sources:** Inferred from system architecture diagrams

### Directory Structure

| Directory | Purpose | Contents |
|-----------|---------|----------|
| `static/templates/` | HTML templates | `index.html` - main application interface |
| `static/css/` | Stylesheets | `w3.css` framework, `dark.css` custom theme |
| `static/js/` | JavaScript modules | Application logic for assembly/disassembly operations |
| `static/ace/` | Editor library | Ace Editor core, modes, themes, and extensions |
| `static/easydropdown/` | UI component | EasyDropdown library for enhanced select elements |

**Sources:** System architecture diagrams (Diagram 4, Diagram 6)

### Frontend Module Responsibilities

```mermaid
graph LR
    subgraph "JavaScript Modules"
        IndexJS["index.js"]
        AssembleJS["assemble.js"]
        DisassembleJS["disassemble.js"]
        ConstantsJS["constants.js"]
    end
    
    subgraph "State Management"
        LocalStorage["localStorage<br/>(global_settings)"]
        EditorState["Ace Editor State"]
    end
    
    subgraph "External APIs"
        SocketIO["ninja_socketio<br/>(WebSocket)"]
        AceAPI["Ace Editor API"]
    end
    
    IndexJS --> LocalStorage
    IndexJS --> SocketIO
    IndexJS --> AceAPI
    IndexJS --> ConstantsJS
    
    AssembleJS --> SocketIO
    AssembleJS --> EditorState
    
    DisassembleJS --> SocketIO
    DisassembleJS --> EditorState
    
    ConstantsJS --> IndexJS
```

**Sources:** System architecture diagrams (Diagram 4, Diagram 5)

| Module | Responsibilities |
|--------|-----------------|
| `index.js` | Main controller, application initialization, settings synchronization, UI event handling |
| `assemble.js` | Handles assembly editor changes, emits `'assemble'` events, updates machine code editor |
| `disassemble.js` | Handles machine code editor changes, parses input formats, emits `'disassemble'` events |
| `constants.js` | Defines architecture constants mirroring server-side definitions (see [Multi-Architecture Support](#4.3)) |

**Sources:** System architecture diagrams (Diagram 1, Diagram 4)

---

## Configuration and Dependency Files

### Root-Level Configuration

| File | Purpose | Key Contents |
|------|---------|--------------|
| `.gitignore` | Git ignore patterns | Excludes `flask_session/*` directory ([.gitignore:1]()) |
| `requirements.txt` | Python dependencies | Flask, Flask-SocketIO, Flask-Session, Capstone, Keystone |
| `README.md` | Project documentation | Installation instructions, supported architectures, usage notes |

**Sources:** [.gitignore:1-2](), [README.md:1-63]()

### Application-Level Configuration

The Flask application is configured in [`app/__init__.py:8-9`]():

```
asm_ninja.config['SECRET_KEY'] = 'topsecrethacker'
asm_ninja.config['SESSION_TYPE'] = 'filesystem'
```

| Configuration Key | Value | Purpose |
|-------------------|-------|---------|
| `SECRET_KEY` | `'topsecrethacker'` | Flask session encryption key |
| `SESSION_TYPE` | `'filesystem'` | Stores sessions in `flask_session/` directory |

**Sources:** [app/__init__.py:8-9]()

### Python Package Ignore Patterns

The [`app/.gitignore:1-2`]() file excludes compiled Python bytecode:

```
__pycache__/*
```

This prevents committing bytecode cache files generated by Python's import system.

**Sources:** [app/.gitignore:1-2]()

---

## Keystone Submodule Integration

The `keystone/` directory is a Git submodule pointing to a forked version of the Keystone assembly engine.

```mermaid
graph TB
    subgraph "Repository Structure"
        MainRepo["disasm.pro<br/>(Main Repository)"]
        SubmoduleRef[".gitmodules<br/>(Submodule Config)"]
        KeystoneDir["keystone/<br/>(Submodule)"]
    end
    
    subgraph "Build Process"
        BuildScript["make-share.sh"]
        MakeInstall["sudo make install"]
        PythonBindings["bindings/python/<br/>make install3"]
    end
    
    subgraph "Integration Points"
        AppAssemble["app/assemble.py"]
        ImportKeystone["import keystone"]
    end
    
    MainRepo --> SubmoduleRef
    SubmoduleRef --> KeystoneDir
    
    KeystoneDir --> BuildScript
    BuildScript --> MakeInstall
    MakeInstall --> PythonBindings
    
    PythonBindings -.->|Provides| ImportKeystone
    ImportKeystone -.->|Used by| AppAssemble
```

**Sources:** [README.md:20-58]()

### Submodule Characteristics

| Aspect | Details |
|--------|---------|
| **Location** | `keystone/` directory at project root |
| **Source** | Fork at `https://github.com/ret2got/keystone` |
| **Clone Method** | `git clone --recursive` ([README.md:27-29]()) |
| **Reason for Fork** | Provides line-to-line assembly correlation feature (see [Keystone Assembly Engine](#6.1)) |
| **Build Process** | Manual compilation required before running application ([README.md:31-46]()) |

The submodule is not a pure dependency—it must be built and installed system-wide before the Python bindings become available to the Flask application.

**Sources:** [README.md:20-58]()

---

## Entry Point and Execution Flow

The application launches through `ninja.py` at the project root.

```mermaid
graph LR
    CLI["python3 ninja.py"]
    NinjaPy["ninja.py<br/>(Entry Script)"]
    AppInit["app/__init__.py<br/>(Package Init)"]
    FlaskObj["asm_ninja<br/>(Flask Instance)"]
    SocketIOObj["ninja_socketio<br/>(SocketIO Instance)"]
    ServerStart["socketio.run()<br/>(Start Server)"]
    
    CLI --> NinjaPy
    NinjaPy --> AppInit
    AppInit --> FlaskObj
    AppInit --> SocketIOObj
    NinjaPy --> ServerStart
    ServerStart --> FlaskObj
    ServerStart --> SocketIOObj
```

**Sources:** [README.md:54-58](), [app/__init__.py:1-18]()

### Execution Steps

1. **Script Execution** - User runs `python3 ninja.py` ([README.md:57]())
2. **Package Import** - `ninja.py` imports the `app` package
3. **Flask Initialization** - `app/__init__.py` creates and configures `asm_ninja` ([app/__init__.py:5-11]())
4. **SocketIO Setup** - Creates `ninja_socketio` instance ([app/__init__.py:12]())
5. **Module Registration** - Imports route and event handlers ([app/__init__.py:14]())
6. **Engine Initialization** - Calls `disassemble.init_capstone()` ([app/__init__.py:17]())
7. **Server Launch** - `ninja.py` calls `ninja_socketio.run()` with `asm_ninja` app

The application then listens for HTTP requests and WebSocket connections.

**Sources:** [README.md:54-58](), [app/__init__.py:1-18]()

---

## Summary of Key Paths

For quick reference, here are the most commonly accessed paths when developing disasm.pro:

| Path | Description |
|------|-------------|
| `ninja.py` | Application entry point |
| `app/__init__.py` | Flask and SocketIO initialization |
| `app/assemble.py` | Assembly event handler and Keystone integration |
| `app/disassemble.py` | Disassembly event handler and Capstone integration |
| `app/constants.py` | Server-side architecture definitions |
| `static/js/index.js` | Client-side main controller |
| `static/js/constants.js` | Client-side architecture definitions |
| `static/templates/index.html` | Main UI template |
| `keystone/` | Forked Keystone assembly engine submodule |

**Sources:** [app/__init__.py:1-18](), [README.md:1-63]()

---

# Page: Configuration and Version Control

# Configuration and Version Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [app/.gitignore](app/.gitignore)

</details>



## Purpose and Scope

This document describes the version control configuration and file organization that manages disasm.pro's dependencies and development workflow. It covers the git repository structure, submodule integration for the Keystone fork, and gitignore patterns that exclude generated files from version control.

For information about the runtime configuration of architecture settings and user preferences, see [Settings Management](#4.4). For details on the overall project file organization, see [Project Structure](#7.1).

---

## Version Control Structure

The disasm.pro project uses git for version control with a critical design decision: the Keystone assembly engine is integrated as a git submodule pointing to a forked repository. This approach allows the project to maintain custom modifications to Keystone while still tracking upstream changes.

### Git Repository Structure

```mermaid
graph TB
    MainRepo["disasm.pro<br/>Main Repository"]
    SubmoduleConfig[".gitmodules<br/>Submodule Configuration"]
    KeystoneDir["keystone/<br/>Submodule Directory"]
    KeystoneFork["ret2got/keystone<br/>Forked Repository"]
    
    MainRepo --> SubmoduleConfig
    SubmoduleConfig --> KeystoneDir
    KeystoneDir -.->|"tracks"| KeystoneFork
    
    MainRepo --> GitIgnoreRoot[".gitignore<br/>Root Level"]
    MainRepo --> GitIgnoreApp["app/.gitignore<br/>App Level"]
```

**Sources:** [.gitmodules:1-4](), [.gitignore:1-2](), [app/.gitignore:1-2]()

### Submodule Configuration

The submodule is defined in [.gitmodules:1-4]() with the following configuration:

| Property | Value | Purpose |
|----------|-------|---------|
| `path` | `keystone` | Local directory where submodule is checked out |
| `url` | `https://github.com/ret2got/keystone` | Fork location with custom modifications |

The fork (`ret2got/keystone`) contains modifications that enable **line-to-line correlation** between assembly source and machine code output. This feature is essential for the real-time assembly workflow described in [Assembly Process](#4.1).

### Cloning Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Client
    participant MainRepo as disasm.pro Repository
    participant SubRepo as keystone Fork
    
    Dev->>Git: git clone --recursive
    Git->>MainRepo: Clone main repository
    Git->>MainRepo: Read .gitmodules
    MainRepo-->>Git: Submodule configuration
    Git->>SubRepo: Clone keystone submodule
    SubRepo-->>Git: Submodule contents
    Git-->>Dev: Complete repository with submodule
    
    alt Without --recursive flag
        Dev->>Git: git clone
        Git->>MainRepo: Clone main repository only
        Git-->>Dev: Empty keystone/ directory
        Dev->>Git: git submodule init
        Dev->>Git: git submodule update
        Git->>SubRepo: Clone submodule
        SubRepo-->>Git: Submodule contents
        Git-->>Dev: Submodule populated
    end
```

**Sources:** [.gitmodules:1-4]()

The `--recursive` flag is required during cloning to automatically initialize and populate the submodule. Without it, the `keystone/` directory will be empty and manual submodule initialization is necessary.

---

## Gitignore Configuration

The project uses a two-level gitignore structure to exclude generated files and runtime artifacts from version control. This prevents unnecessary files from being committed while preserving the source code and configuration.

### Gitignore Hierarchy

```mermaid
graph TB
    Root["Repository Root"]
    RootIgnore[".gitignore"]
    AppDir["app/ directory"]
    AppIgnore["app/.gitignore"]
    
    Root --> RootIgnore
    Root --> AppDir
    AppDir --> AppIgnore
    
    RootIgnore --> FlaskSessionPattern["flask_session/*<br/>Session storage files"]
    AppIgnore --> PycachePattern["__pycache__/*<br/>Python bytecode cache"]
```

**Sources:** [.gitignore:1-2](), [app/.gitignore:1-2]()

### Root Level Patterns

The root [.gitignore:1-2]() excludes:

| Pattern | Excludes | Reason |
|---------|----------|--------|
| `flask_session/*` | All files in `flask_session/` directory | Runtime session storage managed by Flask-Session |

Flask-Session stores user session data (architecture settings, mode, endianness) in the filesystem. These files are:
- **Ephemeral**: Created and destroyed during application runtime
- **User-specific**: Contain session-specific state that shouldn't be versioned
- **Environment-specific**: Different on each deployment/development machine

The session storage mechanism is documented in [Settings Management](#4.4).

### Application Level Patterns

The [app/.gitignore:1-2]() excludes:

| Pattern | Excludes | Reason |
|---------|----------|--------|
| `__pycache__/*` | Python bytecode cache files | Generated by Python interpreter |

Python automatically creates `__pycache__/` directories containing `.pyc` files (compiled bytecode) for faster module loading. These files are:
- **Generated artifacts**: Automatically recreated from `.py` source files
- **Python version-specific**: Vary between Python versions
- **Non-portable**: May differ across operating systems

---

## Configuration File Management

The project maintains configuration in several locations, each serving a distinct purpose. This separation keeps version-controlled configuration separate from runtime-generated state.

### Configuration File Locations

```mermaid
graph TB
    subgraph "Version Controlled"
        GitModules[".gitmodules<br/>Submodule tracking"]
        RequirementsTxt["requirements.txt<br/>Python dependencies"]
        Constants["app/constants.py<br/>Architecture definitions"]
        ClientConstants["static/js/constants.js<br/>Client-side config"]
    end
    
    subgraph "Excluded from Version Control"
        FlaskSession["flask_session/<br/>User session state"]
        Pycache["app/__pycache__/<br/>Python bytecode"]
    end
    
    subgraph "Runtime State"
        LocalStorage["Browser localStorage<br/>Client-side persistence"]
    end
    
    GitModules -.->|"defines"| KeystoneSubmodule["keystone/ submodule"]
    RequirementsTxt -.->|"specifies"| PythonDeps["Flask, Capstone, etc."]
    Constants -.->|"configures"| BackendInstances["Keystone/Capstone instances"]
    ClientConstants -.->|"configures"| ClientDropdowns["UI dropdowns"]
    FlaskSession -.->|"stores"| UserSettings["ARCH, MODE, ENDIAN, OFFSET"]
    
    style FlaskSession fill:#f5f5f5
    style Pycache fill:#f5f5f5
```

**Sources:** [.gitmodules:1-4](), [.gitignore:1-2](), [app/.gitignore:1-2]()

### Configuration Categories

#### Version-Controlled Configuration

Files committed to the repository:

- **`.gitmodules`**: Defines the Keystone submodule location and tracking
- **`requirements.txt`**: Specifies Python package dependencies and versions
- **`app/constants.py`**: Backend architecture constants for Keystone and Capstone modes
- **`static/js/constants.js`**: Frontend architecture constants mirroring backend definitions

#### Runtime-Generated State

Files excluded via `.gitignore`:

- **`flask_session/*`**: Per-user session data containing selected architecture, mode, endianness, and offset
- **`app/__pycache__/*`**: Python bytecode cache for faster module loading

#### Client-Side Persistence

Not managed by git:

- **Browser localStorage**: Client-side storage for editor contents and UI preferences

---

## Dependency Version Management

The project manages dependencies at two levels: Python packages via `requirements.txt` and the Keystone submodule via git.

### Dependency Tracking Strategy

```mermaid
graph LR
    subgraph "Python Dependencies"
        RequirementsTxt["requirements.txt"]
        PipInstall["pip install -r requirements.txt"]
        PythonPackages["Flask<br/>Flask-SocketIO<br/>Flask-Session<br/>python-capstone"]
        
        RequirementsTxt --> PipInstall
        PipInstall --> PythonPackages
    end
    
    subgraph "Native Dependencies"
        GitSubmodule[".gitmodules"]
        SubmoduleUpdate["git submodule update"]
        KeystoneSource["keystone/ source code"]
        BuildProcess["make-share.sh"]
        SystemLib["/usr/local/lib/libkeystone.so"]
        
        GitSubmodule --> SubmoduleUpdate
        SubmoduleUpdate --> KeystoneSource
        KeystoneSource --> BuildProcess
        BuildProcess --> SystemLib
    end
    
    subgraph "Frontend Dependencies"
        StaticAssets["static/ directory"]
        CDNAssets["CDN-hosted libraries<br/>Ace Editor, W3.CSS"]
        LocalAssets["Local copies<br/>dark.css, easydropdown"]
        
        StaticAssets --> LocalAssets
        StaticAssets -.->|"references"| CDNAssets
    end
```

**Sources:** [.gitmodules:1-4]()

### Version Control Workflow

| Dependency Type | Management Method | Update Process |
|----------------|-------------------|----------------|
| Python packages | `requirements.txt` | `pip install --upgrade` + update file |
| Keystone submodule | Git submodule reference | `git submodule update --remote` |
| Frontend libraries | CDN + local copies | Manual update of CDN URLs or local files |

The Keystone submodule is pinned to a specific commit in the fork. To update:

1. Navigate to `keystone/` directory
2. Fetch upstream changes from fork
3. Checkout desired commit
4. Return to main repository root
5. Commit the updated submodule reference

---

## Development Workflow Considerations

### Initial Setup

New developers must follow this sequence:

1. **Clone with submodules**: `git clone --recursive https://github.com/ret2jazzy/disasm.pro`
2. **Build Keystone**: Execute `keystone/make-share.sh` to compile the library
3. **Install Keystone**: Run `sudo make install` in `keystone/build` directory
4. **Install Python dependencies**: `pip install -r requirements.txt`

### Maintenance Operations

```mermaid
graph TB
    DevTask["Developer Task"]
    
    DevTask --> UpdateDeps["Update Python<br/>Dependencies"]
    DevTask --> UpdateKeystone["Update Keystone<br/>Submodule"]
    DevTask --> CleanArtifacts["Clean Generated<br/>Artifacts"]
    
    UpdateDeps --> EditRequirements["Edit requirements.txt"]
    UpdateDeps --> TestInstall["Test pip install"]
    
    UpdateKeystone --> CDKeystone["cd keystone/"]
    CDKeystone --> GitPull["git pull origin main"]
    GitPull --> CDBack["cd .."]
    CDBack --> CommitSubmodule["git add keystone"]
    CommitSubmodule --> CommitMsg["git commit -m 'Update keystone'"]
    
    CleanArtifacts --> RemoveSession["rm -rf flask_session/*"]
    CleanArtifacts --> RemovePycache["find . -type d -name __pycache__ -exec rm -rf {} +"]
```

**Sources:** [.gitignore:1-2](), [app/.gitignore:1-2](), [.gitmodules:1-4]()

### Commit Guidelines

When working with this configuration:

- **Never commit** files matching gitignore patterns
- **Always verify** submodule commits are intentional (use `git status` to check for modified submodules)
- **Update both** backend and frontend constants together when adding architecture support
- **Test submodule changes** by rebuilding Keystone before committing the reference update

---

## Summary

The disasm.pro configuration and version control strategy emphasizes:

1. **Submodule isolation**: Custom Keystone modifications tracked separately via fork
2. **Clean repository**: Generated files excluded via two-level gitignore structure
3. **Explicit dependencies**: Python packages in `requirements.txt`, native libraries via submodule
4. **Separation of concerns**: Version-controlled code vs. runtime-generated state

This structure ensures developers can reliably reproduce the build environment while keeping the repository free of artifacts and environment-specific files.

**Sources:** [.gitignore:1-2](), [.gitmodules:1-4](), [app/.gitignore:1-2]()
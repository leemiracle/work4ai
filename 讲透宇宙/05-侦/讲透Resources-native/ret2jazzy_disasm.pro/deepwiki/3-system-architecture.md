<!-- source: DeepWiki mcp.deepwiki.com · repo ret2jazzy/disasm.pro · page 3 System Architecture · fetched 2026-11-16 -->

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


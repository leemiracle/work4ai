<!-- source: DeepWiki mcp.deepwiki.com · repo m0bilesecurity/RMS-Runtime-Mobile-Security · page 7 Python to Node.js Migration · fetched 2026-11-16 -->

# Python to Node.js Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.deepsource.toml](.deepsource.toml)
- [.gitattributes](.gitattributes)
- [.npmignore](.npmignore)
- [README.md](README.md)
- [mobilesecurity.py](mobilesecurity.py)
- [package.json](package.json)

</details>



This document provides guidance for users transitioning from the legacy Python version of Runtime Mobile Security (RMS) to the current Node.js implementation. It covers installation differences, architectural changes, and steps to ensure a smooth migration.

## Migration Overview

RMS has undergone a complete rewrite from Python to Node.js. The original `mobilesecurity.py` entry point now serves exclusively as a redirection script, informing users that the Python mode is no longer supported and providing instructions for the new npm-based installation [mobilesecurity.py:1-19]().

### Architectural Evolution

The migration involves a shift from a synchronous Flask-based backend to an asynchronous Node.js environment using Express and Socket.io.

**Natural Language to Code Entity Space: Architecture Transition**
```mermaid
flowchart LR
    subgraph "Legacy Python Version"
        PythonRuntime["Python 3.x Interpreter"]
        PyFrida["frida-python Bindings"]
        PyWebServer["Flask (Python)"]
        EntryPy["mobilesecurity.py"]
    end
    
    subgraph "Current Node.js Version"
        NodeRuntime["Node.js 18+ Runtime"]
        NodeFrida["frida (npm package)"]
        NodeWebServer["Express.js (rms.js)"]
        SocketIO["socket.io (Real-time)"]
        EntryJS["rms.js"]
    end
    
    User["RMS User"] --> EntryPy
    EntryPy --> |"Redirects User"| EntryJS
    
    EntryJS --> NodeFrida
    EntryJS --> NodeWebServer
```
Sources: [mobilesecurity.py:6-11](), [package.json:41-51](), [rms.js:1-10]()

## Installation Differences

### Legacy Python Installation
The legacy version required manual cloning of the repository and installation of dependencies via `pip`. It often suffered from environment conflicts between Python 2 and 3.

### New npm-based Installation
The Node.js version is distributed as a global npm package, simplifying the setup process significantly [package.json:6-9]().

1. **Global Install**:
   ```bash
   npm install -g rms-runtime-mobile-security
   ```
   *Source: [mobilesecurity.py:10](), [README.md:65]()*

2. **Execution**:
   The package registers two binary aliases: `rms` and `RMS-Runtime-Mobile-Security` [package.json:6-9]().
   ```bash
   rms
   ```

3. **Port Change (5000 → 5491)**:
   The default port was changed from `5000` to `5491`. This was necessary because macOS Ventura uses port `5000` for the AirPlay Receiver (Control Center), which caused conflicts for mobile security researchers on macOS [README.md:74-75]().

Sources: [package.json:1-10](), [README.md:63-75](), [mobilesecurity.py:9-11]()

## Key Technical Changes

### Server-Side Stack
- **Web Framework**: Replaced Flask with **Express** [package.json:43]().
- **Templating Engine**: Replaced Jinja2 with **Nunjucks** [package.json:49]().
- **Communication**: Integrated **Socket.io** to handle real-time log streaming to the web interface, replacing the polling or standard HTTP methods used previously [package.json:50]().

### Agent Compilation Pipeline
Unlike the Python version which often loaded raw JS strings, the Node.js version uses a build pipeline. The source agent `agent/RMS_core.js` is compiled into `agent/compiled_RMS_core.js` using `frida-compile` [package.json:10-14](). This allows for modularity and the use of external dependencies like `frida-fs`, `frida-java-bridge`, and `frida-objc-bridge` [package.json:45-47]().

**Natural Language to Code Entity Space: Build & Runtime Flow**
```mermaid
flowchart TD
    subgraph "Development/Build Phase"
        Src["agent/RMS_core.js"] -- "npm run compile" --> Comp["frida-compile"]
        Comp --> Out["agent/compiled_RMS_core.js"]
    end

    subgraph "Execution Phase (rms.js)"
        Server["rms.js (Express Server)"]
        Frida["frida-node Bindings"]
        TargetApp["Target Mobile App"]
        
        Server -- "Reads" --> Out
        Server -- "Injects via" --> Frida
        Frida -- "Attaches to" --> TargetApp
    end
```
Sources: [package.json:10-14](), [README.md:97](), [rms.js:5-20]()

## Feature Parity and Improvements

| Feature | Python Version | Node.js Version | Implementation Change |
| :--- | :--- | :--- | :--- |
| **Default Port** | 5000 | 5491 | Updated for macOS Ventura compatibility [README.md:75]() |
| **Real-time Logs** | Limited | High Performance | Uses `socket.io` for console streaming [package.json:50]() |
| **File Manager** | Basic | Advanced (BETA) | Uses `frida-fs` for device filesystem access [package.json:45]() |
| **API Monitor** | Static | Dynamic | Improved JSON-based configuration [README.md:144-154]() |
| **Installation** | Git/Pip | NPM Global | `npm install -g rms-runtime-mobile-security` [package.json:1-9]() |

## Migration Steps for Users

1. **Remove Old Files**: The file `mobilesecurity.py` is now deprecated and only prints a migration message [mobilesecurity.py:1-19](). You can safely delete the old repository folder.
2. **Update Node.js**: Ensure you are using Node.js 18+ [package.json:38]().
3. **Install via NPM**: Use the command `npm install -g rms-runtime-mobile-security` [README.md:65]().
4. **Check Frida Server**: Ensure your `frida-server` on the mobile device matches the version used by the Node.js bindings (currently `^17.5.1`) [package.json:44]().
5. **Launch**: Run `rms` and navigate to `http://127.0.0.1:5491` [README.md:70-71]().

## Custom Scripts Compatibility
The custom scripts located in `custom_scripts/` remain compatible because the underlying Frida JavaScript API has not changed. However, the Node.js version now uses `frida-compile` for its core agent, so if you are modifying `agent/RMS_core.js`, you **must** run `npm run compile` to see changes [package.json:12](), [README.md:97]().

Sources: [package.json:10-14](), [README.md:86-98](), [mobilesecurity.py:1-19]()

---


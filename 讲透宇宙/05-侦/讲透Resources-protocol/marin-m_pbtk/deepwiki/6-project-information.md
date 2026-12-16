<!-- source: DeepWiki mcp.deepwiki.com · repo marin-m/pbtk · page 6 Project Information · fetched 2026-11-16 -->

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document covers the licensing, development setup, dependencies, and project metadata for pbtk (Protocol Buffer Toolkit). For information about the overall system architecture and plugin system, see [Architecture and Development](#5). For details about external tool integration, see [External Tool Integration](#5.3).

## License

pbtk is licensed under the GNU General Public License version 3 (GPL-3.0). This is a copyleft license that ensures the software remains free and open source.

### License Details

| Aspect | Details |
|--------|---------|
| License Type | GNU General Public License v3.0 |
| Permissions | Commercial use, modification, distribution, patent use, private use |
| Conditions | License and copyright notice, state changes, disclose source, same license |
| Limitations | Liability, warranty |

The full license text is available in the project root and grants users the freedom to:
- Run the program for any purpose
- Study and modify the source code
- Redistribute copies
- Distribute modified versions

**Sources:** [LICENSE:1-675]()

## Project Structure and File Organization

The following diagram shows the key project files and their relationships to the codebase structure:

```mermaid
graph TB
    subgraph "Project Root"
        LICENSE["LICENSE<br/>GPL-3.0 license text"]
        GITIGNORE[".gitignore<br/>Python build artifacts<br/>__pycache__, *.pyc, *.log"]
    end
    
    subgraph "Source Code Organization"
        GUI["gui.py<br/>Main PyQt5 application<br/>Entry point"]
        EXTRACTORS["Extractor Modules<br/>jar_extract.py<br/>web_extract.py<br/>from_binary.py"]
        UTILS["utils/<br/>common.py<br/>Plugin registration<br/>Protobuf compilation"]
        VIEWS["views/<br/>fuzzer.py<br/>Interactive UI components"]
        TRANSPORTS["transports.py<br/>HTTP protocol handlers"]
    end
    
    subgraph "Runtime Data"
        PBTK_DIR["~/.pbtk/<br/>User data directory"]
        PROTOS["~/.pbtk/protos/<br/>Extracted .proto files"]
        ENDPOINTS["~/.pbtk/endpoints/<br/>API endpoint configs"]
    end
    
    LICENSE --> GUI
    GITIGNORE --> EXTRACTORS
    GITIGNORE --> VIEWS
    GITIGNORE --> UTILS
    
    GUI --> UTILS
    EXTRACTORS --> UTILS
    VIEWS --> UTILS
    TRANSPORTS --> UTILS
    
    UTILS --> PBTK_DIR
    EXTRACTORS --> PROTOS
    GUI --> ENDPOINTS
    
    style LICENSE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style UTILS fill:#e8f4f8,stroke:#1976d2,stroke-width:2px
    style PBTK_DIR fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

**Sources:** [LICENSE:1-675](), [.gitignore:1-5]()

## External Dependencies and Tool Integration

This diagram maps the natural language descriptions of external tools to their specific code integration points:

```mermaid
graph LR
    subgraph "System Dependencies"
        PYTHON["Python 3.x<br/>Runtime environment"]
        PYQT5["PyQt5<br/>GUI framework"]
        PROTOBUF["python-protobuf<br/>Message serialization"]
    end
    
    subgraph "Java Ecosystem Tools"
        JAVA_RT["Java Runtime<br/>JVM execution"]
        JAD["JAD Decompiler<br/>Bytecode analysis"]
        DEX2JAR["dex2jar<br/>Android DEX conversion"]
        PROTOC["protoc<br/>Protocol buffer compiler"]
    end
    
    subgraph "Browser Automation"
        CHROME["Chrome/Chromium<br/>Remote debugging API"]
        CHROMEDRIVER["WebDriver<br/>Browser control"]
    end
    
    subgraph "Code Integration Points"
        GUI_PY["gui.py<br/>PyQt5 main window<br/>QApplication"]
        JAVA_WRAPPER["java_wrapper.py<br/>JAD subprocess calls<br/>dex2jar execution"]
        WEB_EXTRACT["web_extract.py<br/>Chrome DevTools Protocol<br/>WebSocket automation"]
        COMMON_PY["utils/common.py<br/>protoc subprocess<br/>Message compilation"]
        TRANSPORTS_PY["transports.py<br/>HTTP requests<br/>urllib3/requests"]
    end
    
    PYTHON --> GUI_PY
    PYQT5 --> GUI_PY
    PROTOBUF --> COMMON_PY
    
    JAVA_RT --> JAVA_WRAPPER
    JAD --> JAVA_WRAPPER
    DEX2JAR --> JAVA_WRAPPER
    PROTOC --> COMMON_PY
    
    CHROME --> WEB_EXTRACT
    CHROMEDRIVER --> WEB_EXTRACT
    
    style GUI_PY fill:#e1f5fe,stroke:#1976d2,stroke-width:2px
    style JAVA_WRAPPER fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style WEB_EXTRACT fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    style COMMON_PY fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

**Sources:** [.gitignore:1-5]()

## Development Environment Setup

### Required Dependencies

| Category | Tool/Library | Purpose | Integration Point |
|----------|-------------|---------|-------------------|
| Python Runtime | Python 3.x | Core interpreter | All `.py` files |
| GUI Framework | PyQt5 | Desktop application UI | `gui.py` |
| Protobuf Support | python-protobuf | Message serialization | `utils/common.py` |
| Java Tools | Java Runtime (JRE/JDK) | Execute Java decompilers | `java_wrapper.py` |
| Decompilation | JAD decompiler | Java bytecode analysis | `java_wrapper.py` |
| Android Support | dex2jar | DEX to JAR conversion | `java_wrapper.py` |
| Protocol Buffers | protoc compiler | .proto file compilation | `utils/common.py` |
| Web Automation | Chrome/Chromium | Browser automation | `web_extract.py` |

### Build Artifacts and Ignoring

The project uses standard Python build artifact patterns:

```mermaid
graph TB
    subgraph "Ignored Artifacts"
        PYCACHE["__pycache__/<br/>Python bytecode cache<br/>Generated at runtime"]
        PYCODE["*.py[cod]<br/>Compiled Python files<br/>.pyc, .pyo, .pyd"]
        LOGS["*.log<br/>Application log files<br/>Runtime debugging"]
        GSTREAM[".goutputstream-*<br/>GNOME temp files<br/>File operation artifacts"]
    end
    
    subgraph "Source Control"
        GITIGNORE[".gitignore<br/>Artifact exclusion rules"]
    end
    
    GITIGNORE --> PYCACHE
    GITIGNORE --> PYCODE
    GITIGNORE --> LOGS
    GITIGNORE --> GSTREAM
    
    style GITIGNORE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [.gitignore:1-5]()

## Data Storage Locations

pbtk uses a user-specific directory structure for storing extracted protobuf definitions and endpoint configurations:

### Directory Structure

| Path | Purpose | Created By |
|------|---------|------------|
| `~/.pbtk/` | Main user data directory | Core application initialization |
| `~/.pbtk/protos/` | Extracted .proto files | Extractor plugins |
| `~/.pbtk/endpoints/` | API endpoint configurations | GUI workflow |

This structure allows multiple users on the same system to maintain separate pbtk configurations and extracted data without conflicts.

**Sources:** [.gitignore:1-5]()
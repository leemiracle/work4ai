<!-- source: DeepWiki mcp.deepwiki.com · repo zinja-coder/jadx-ai-mcp · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/java-api.md](docs/java-api.md)
- [docs/python-api.md](docs/python-api.md)
- [pom.xml](pom.xml)

</details>



This guide provides comprehensive information for developers who want to extend, modify, or contribute to the JADX-AI-MCP system. It covers development environment setup, building from source, understanding the project structure, and best practices for extending the plugin functionality.

For installation and usage instructions, see [Installation and Setup](#3) and [Usage Guide](#4). For API reference documentation, see [HTTP API Reference](#5).

## Prerequisites

Before beginning development on JADX-AI-MCP, ensure you have the following:

- **Java 11+**: Required for the `jadx-ai-mcp` Java plugin [CONTRIBUTING.md:72]().
- **Python 3.10+**: Required for the `jadx-mcp-server` [CONTRIBUTING.md:74]().
- **Maven 3.6+**: For building the Java project [pom.xml:1-3]().
- **UV Package Manager**: Recommended for managing the Python environment [docs/python-api.md:33]().
- **JADX "All" JAR**: You must have a local copy of `jadx-all` (e.g., version 1.5.3) to install as a Maven dependency [pom.xml:20-24]().

Sources: [pom.xml:11-12](), [CONTRIBUTING.md:70-75](), [docs/python-api.md:33]()

## Setting Up the Development Environment

### 1. Clone the Repositories
The system is split into the Java plugin and the Python MCP server.
```bash
git clone https://github.com/zinja-coder/jadx-ai-mcp.git
git clone https://github.com/zinja-coder/jadx-mcp-server.git
```
Sources: [CONTRIBUTING.md:12-14]()

### 2. Install JADX Dependency
Since `jadx-all` is not in Maven Central, you must install it to your local `.m2` repository manually:
```bash
mvn install:install-file -Dfile=path/to/jadx-1.5.3-all.jar \
                         -DgroupId=io.github.skylot \
                         -DartifactId=jadx-all \
                         -Dversion=1.5.3 \
                         -Dpackaging=jar
```
Sources: [CONTRIBUTING.md:19-31](), [pom.xml:20-24]()

## System Architecture: Code-to-Logic Mapping

The following diagrams bridge the "Natural Language" requirements of an AI agent to the specific "Code Entities" in the codebase.

### Bridge: AI Tool Request to Java Execution
This diagram shows how a request for class source code flows from the Python MCP tool to the Java Route handler.

```mermaid
graph TD
    subgraph "Python: jadx-mcp-server"
        T["@mcp.tool: get_class_source"] -- "calls" --> G["config.get_from_jadx"]
    end

    subgraph "Java: jadx-ai-mcp"
        G -- "HTTP GET /class-source" --> PS["PluginServer"]
        PS -- "routes to" --> CR["ClassRoutes::getClassSource"]
        CR -- "interacts with" --> JW["JadxWrapper"]
        JW -- "returns" --> JC["JavaClass.getCode()"]
    end
```
Sources: [docs/java-api.md:62](), [docs/java-api.md:89-101](), [docs/python-api.md:131-162](), [docs/java-api.md:232-236]()

### Bridge: Plugin Lifecycle and UI
This diagram maps the internal Java classes responsible for initializing the system and the UI within JADX.

```mermaid
graph LR
    subgraph "Lifecycle: com.zin.jadxaimcp"
        J["JadxAIMCP (Main)"] -- "implements" --> JP["JadxPlugin"]
        J -- "initializes" --> PM["PluginMenu (UI)"]
        J -- "starts" --> S["ScheduledExecutorService"]
        S -- "triggers" --> PS["PluginServer (Javalin)"]
    end

    subgraph "State & Data"
        PS -- "uses" --> PU["PaginationUtils"]
        J -- "persists" --> PREF["Java Preferences API"]
    end
```
Sources: [docs/java-api.md:9-28](), [docs/java-api.md:33-41](), [docs/java-api.md:47-51](), [docs/java-api.md:166-178]()

## Building from Source

For a deep dive into the build process, including dependency shading and relocation strategies, see **[Building from Source](#6.1)**.

### High-Level Build Process
1. **Compilation**: Uses `maven-compiler-plugin` targeting Java 11 [pom.xml:45-53]().
2. **Shading**: Uses `maven-shade-plugin` to bundle dependencies like `javalin`, `gson`, and `jackson` [pom.xml:68-76]().
3. **Relocation**: Dependencies are moved to `com.zin.jadxaimcp.deps.*` to prevent classpath conflicts with JADX or other plugins [pom.xml:85-102]().
4. **Exclusion**: The `jadx-all` artifact is explicitly excluded from the final JAR to keep the plugin lightweight [pom.xml:78-83]().

Sources: [pom.xml:43-106]()

## Project Structure

For a detailed breakdown of the package layout and instructions on how to add new routes or tools, see **[Project Structure](#6.2)**.

### Java Plugin Layout
- `com.zin.jadxaimcp`: Core plugin logic and server lifecycle [docs/java-api.md:9-51]().
- `com.zin.jadxaimcp.routes`: HTTP endpoint definitions (Class, Search, Xrefs, Refactoring) [docs/java-api.md:70-162]().
- `com.zin.jadxaimcp.utils`: Helper classes like `PaginationUtils` [docs/java-api.md:166-178]().

### Python Server Layout
- `jadx_mcp_server.py`: Main entry point and tool registration [docs/python-api.md:5-73]().
- `src.server.config`: Connection management and health checks [docs/python-api.md:77-162]().
- `src.PaginationUtils`: Python implementation of the pagination framework [docs/python-api.md:166-240]().

Sources: [docs/java-api.md:1-249](), [docs/python-api.md:1-240]()

## Contributing Guidelines

- **Atomic Commits**: Keep changes focused and small [CONTRIBUTING.md:40]().
- **Backward Compatibility**: Maintain existing API behavior where possible [CONTRIBUTING.md:68]().
- **Documentation**: Update the relevant `.md` files in `docs/` if you change tool behavior or add endpoints [CONTRIBUTING.md:44]().
- **Pull Requests**: Open an issue for large features before submitting code [CONTRIBUTING.md:80]().

Sources: [CONTRIBUTING.md:1-83]()

---


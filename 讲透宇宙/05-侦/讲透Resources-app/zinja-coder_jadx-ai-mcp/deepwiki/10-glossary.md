<!-- source: DeepWiki mcp.deepwiki.com · repo zinja-coder/jadx-ai-mcp · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pom.xml](pom.xml)
- [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java](src/main/java/com/zin/jadxaimcp/JadxAIMCP.java)
- [src/main/java/com/zin/jadxaimcp/server/PluginServer.java](src/main/java/com/zin/jadxaimcp/server/PluginServer.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/GeneralRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/GeneralRoutes.java)
- [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java](src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java)
- [src/main/java/com/zin/jadxaimcp/utils/PaginationUtils.java](src/main/java/com/zin/jadxaimcp/utils/PaginationUtils.java)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used within the JADX-AI-MCP project. It serves as a reference for onboarding engineers to understand how high-level reverse engineering concepts map to specific implementation details in the Java and Python components.

## Core System Concepts

### Model Context Protocol (MCP)
The **Model Context Protocol** is an open standard that enables LLMs (like Claude) to interact with external tools and data sources. In this project, the MCP serves as the communication layer between the AI and the JADX decompiler.
*   **MCP Server**: A Python-based intermediary that implements the MCP protocol and translates LLM tool calls into HTTP requests for the JADX plugin [README.md:166-168]().
*   **MCP Tool**: A specific capability exposed to the LLM (e.g., `get_class_source`). Each tool corresponds to a specific HTTP route in the plugin [README.md:177-186]().

### JADX-AI-MCP Plugin
The Java-based component that runs inside the JADX GUI. it acts as an HTTP server, exposing JADX's internal APIs (like `JadxWrapper` and `MainWindow`) to the MCP Server [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java:29-30]().

### Delayed Initialization
A lifecycle management strategy used by the plugin to ensure it only starts its HTTP server after JADX has fully loaded the APK and decompiled the initial classes. This prevents the server from returning empty data to the LLM during the initial JADX load [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java:122-153]().

---

## Technical Terms & Implementation Details

### Node Renaming (Refactoring)
The process of renaming obfuscated classes, methods, or fields. The plugin achieves this by sending a `NodeRenamedByUser` event to the JADX event bus.
*   **Code Pointer**: `RefactoringRoutes` handles these requests [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:27-33]().
*   **Mechanism**: Uses `mainWindow.events().send(event)` to update the JADX UI and internal decompiler state [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:62-62]().

### Pagination Logic
To handle large APKs with thousands of classes, the system implements a custom pagination strategy to avoid hitting LLM context limits or causing HTTP timeouts.
*   **Offset**: The starting index for a data subset [src/main/java/com/zin/jadxaimcp/utils/PaginationUtils.java:129-131]().
*   **Limit**: The maximum number of items to return in a single request (Default: 100, Max: 10,000) [src/main/java/com/zin/jadxaimcp/utils/PaginationUtils.java:22-23]().
*   **Implementation**: `PaginationUtils` calculates boundaries and transforms `JavaClass` or `JavaMethod` lists into JSON-friendly maps [src/main/java/com/zin/jadxaimcp/utils/PaginationUtils.java:69-74]().

### Cross-ClassLoader Cleanup
A specialized mechanism to prevent "Address already in use" errors when the plugin is reloaded (e.g., during development or after a JADX "Reset Code Cache" action).
*   **Mechanism**: The plugin stores the underlying `ServerSocketChannel` in the JVM-wide `System.getProperties()` [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:106-108]().
*   **Cleanup**: On restart, the new plugin instance retrieves this channel and closes it directly at the OS level [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:120-138]().

---

## Mapping: Natural Language to Code Entities

The following diagrams bridge the gap between human-readable reverse engineering tasks and the specific code entities that handle them.

### Diagram 1: Analysis Request Flow
This diagram shows how a natural language request from a user is routed through the system components to the specific Java classes responsible for the data.

```mermaid
graph TD
    User["'Analyze the current class'"] -- "Natural Language" --> LLM["Claude / LLM Client"]
    LLM -- "Call fetch_current_class()" --> MCPServer["JADX MCP Server (Python)"]
    MCPServer -- "GET /current-class" --> Javalin["Javalin (PluginServer)"]
    
    subgraph "JADX AI MCP Plugin (Java)"
        Javalin --> CR["ClassRoutes.java"]
        CR --> MW["MainWindow (JADX API)"]
        MW --> Tab["getSelectedTabTitle()"]
        MW --> Code["extractTextFromCurrentTab()"]
    end
    
    Tab --> Result["Source Code Content"]
    Code --> Result
    Result -- "JSON Response" --> MCPServer
```
**Sources:** [README.md:124-134](), [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:98-113](), [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:161-161]()

### Diagram 2: Refactoring Entity Mapping
This diagram maps the high-level concept of "Renaming" to the internal JADX event system used by the plugin.

```mermaid
graph LR
    subgraph "MCP Tool Space"
        T1["rename_class"]
        T2["rename_method"]
        T3["rename_field"]
    end

    subgraph "Code Implementation (RefactoringRoutes.java)"
        T1 --> H1["handleRenameClass()"]
        T2 --> H2["handleRenameMethod()"]
        T3 --> H3["handleRenameField()"]
    end

    subgraph "JADX Core Space"
        H1 & H2 & H3 --> Event["NodeRenamedByUser"]
        Event --> Bus["mainWindow.events()"]
        Bus --> UI["JADX GUI Refresh"]
    end
```
**Sources:** [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:47-74](), [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:89-128](), [src/main/java/com/zin/jadxaimcp/server/routes/RefactoringRoutes.java:143-167]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **JadxWrapper** | The primary entry point for accessing decompiled code and resources programmatically. | [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:129-130]() |
| **Shading** | The process of bundling dependencies (like Javalin or Gson) into the plugin JAR while renaming their packages to avoid conflicts with JADX's own versions. | [pom.xml:68-106]() |
| **PluginMenu** | The UI component that adds the "AI MCP" menu to the JADX top bar, allowing users to configure the port or restart the server. | [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java:87-88]() |
| **SearchLocation** | An Enum defining where a keyword search should occur (Class Name, Method Name, Code, or Comments). | [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:52-59]() |
| **JVM_SERVER_KEY** | A unique string key used to store the server socket in System properties for cross-classloader persistence. | [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:15-15]() |

**Sources:** [pom.xml:68-106](), [src/main/java/com/zin/jadxaimcp/JadxAIMCP.java:87-88](), [src/main/java/com/zin/jadxaimcp/server/routes/ClassRoutes.java:52-59](), [src/main/java/com/zin/jadxaimcp/server/PluginServer.java:15-15]()
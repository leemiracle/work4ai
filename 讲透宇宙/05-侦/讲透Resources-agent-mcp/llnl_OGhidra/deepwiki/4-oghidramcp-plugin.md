<!-- source: DeepWiki mcp.deepwiki.com · repo llnl/OGhidra · page 4 OGhidraMCP Plugin · fetched 2026-11-16 -->

# OGhidraMCP Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OGhidraMCP/build.gradle](OGhidraMCP/build.gradle)
- [OGhidraMCP/extension.properties](OGhidraMCP/extension.properties)
- [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java](OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java)
- [OGhidraMCP/src/main/resources/META-INF/MANIFEST.MF](OGhidraMCP/src/main/resources/META-INF/MANIFEST.MF)
- [OGhidraMCP/src/main/resources/extension.properties](OGhidraMCP/src/main/resources/extension.properties)
- [src/context_manager.py](src/context_manager.py)

</details>



This page introduces the OGhidraMCP Ghidra plugin: what it is, how it is structured at a high level, and how it connects the OGhidra Python application to Ghidra's internal program model. For detailed documentation on specific aspects, see:

- [Plugin Architecture](#4.1)
- [HTTP API Reference](#4.2)
- [Multi-Instance Support](#4.3)
- [Building and Installing](#4.4)

---

## What It Is

The OGhidraMCP plugin is a Java Ghidra plugin that embeds a lightweight HTTP server inside a running Ghidra instance. It exposes Ghidra's internal program model — functions, memory, symbols, cross-references, and more — as a set of HTTP REST endpoints. The OGhidra Python application communicates with Ghidra exclusively through this HTTP interface.

The plugin is a modified fork of the original [LaurieWired/GhidraMCP](https://github.com/LaurieWired/GhidraMCP) project. The primary additions over the original are:

- A `read_bytes` endpoint for raw memory access [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:8-10]()
- Multi-instance port allocation (multiple Ghidra instances on different ports) [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:88-93]()

The single source file is [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1-14]().

---

## Plugin Identity

The plugin is declared with the `@PluginInfo` annotation and metadata in the manifest:

| Field | Value |
|---|---|
| Class | `GhidraMCPPlugin` [OGhidraMCP/src/main/resources/META-INF/MANIFEST.MF:2]() |
| Package | `com.lauriewired` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:15]() |
| Status | `PluginStatus.RELEASED` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:77]() |
| Category | `PluginCategoryNames.ANALYSIS` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:77]() |
| Default port | `8080` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:86]() |
| Dynamic port range | `8192–8201` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:91-92]() |

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:77-92](), [OGhidraMCP/src/main/resources/META-INF/MANIFEST.MF:1-7]()

---

## System Position

The plugin sits at the boundary between the Python application and Ghidra's internal data. The Python client `GhidraMCPClient` sends HTTP requests to the plugin, which translates them into calls against Ghidra's program APIs.

**Diagram: OGhidraMCP in the three-system topology**

```mermaid
graph LR
    PY["GhidraMCPClient\n(src/ghidra_client.py)"]
    PY -->|"HTTP REST\nlocalhost:8080 or 8192+"| PLUGIN["GhidraMCPPlugin\n(com.lauriewired)"]

    subgraph GhidraRuntime ["Ghidra Runtime"]
        PLUGIN --> PM["ProgramManager\n(getCurrentProgram)"]
        PLUGIN --> FM["FunctionManager"]
        PLUGIN --> ST["SymbolTable"]
        PLUGIN --> RM["ReferenceManager"]
        PLUGIN --> MEM["Memory"]
        PLUGIN --> CV["CodeViewerService\n(getCurrentAddress)"]
        PLUGIN --> DI["DecompInterface\n(decompileFunction)"]
    end
```

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:17-75]()

---

## HTTP Server Lifecycle

On plugin load, the constructor calls `startServer()`, which:

1. Reads the configured port from Ghidra Tool Options under the `GhidraMCP HTTP Server` category [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:99-103]().
2. Calls `findAvailablePort()` to find a free port, starting with `DEFAULT_PORT` (`8080`) and falling back to `DYNAMIC_PORT_START` (`8192`) through `8201` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:129]().
3. Registers the instance in the static `activeInstances` `ConcurrentHashMap<Integer, GhidraMCPPlugin>` [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:132]().
4. Creates a `com.sun.net.httpserver.HttpServer` and registers all endpoint contexts [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:134-145]().

On plugin unload (`cleanup()`), the server is stopped and the instance is removed from `activeInstances`.

[OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:94-421]()

**Diagram: GhidraMCPPlugin startup sequence**

```mermaid
sequenceDiagram
    participant Ghidra
    participant PLUGIN as "GhidraMCPPlugin(tool)"
    participant OPTIONS as "tool.getOptions(\"GhidraMCP HTTP Server\")"
    participant PORT as "findAvailablePort(configuredPort)"
    participant MAP as "activeInstances (ConcurrentHashMap)"
    participant SERVER as "HttpServer"

    Ghidra->>PLUGIN: "construct"
    PLUGIN->>OPTIONS: "getInt(\"Server Port\", 8080)"
    OPTIONS-->>PLUGIN: "configuredPort"
    PLUGIN->>PORT: "findAvailablePort(configuredPort)"
    PORT-->>PLUGIN: "currentPort (8080 or 8192+)"
    PLUGIN->>MAP: "put(currentPort, this)"
    PLUGIN->>SERVER: "HttpServer.create(InetSocketAddress(currentPort))"
    PLUGIN->>SERVER: "createContext() for each endpoint"
    PLUGIN->>SERVER: "start()"
```

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:94-421]()

---

## Endpoint Surface Summary

All endpoints are registered in `startServer()`. The table below groups them by function. Full parameter and response documentation is in [HTTP API Reference](#4.2).

| Category | Endpoints |
|---|---|
| **Discovery** | `/plugin-version`, `/program` |
| **Listing / Read** | `/methods`, `/classes`, `/segments`, `/imports`, `/exports`, `/namespaces`, `/data`, `/strings` |
| **Decompile / Disassemble** | `/decompile`, `/decompile_function`, `/disassemble_function` |
| **Navigation** | `/get_current_address`, `/get_current_function`, `/get_function_by_address`, `/searchFunctions`, `/list_functions` |
| **Cross-References** | `/xrefs_to`, `/xrefs_from`, `/function_xrefs` |
| **Write / Rename** | `/renameFunction`, `/renameData`, `/renameVariable`, `/rename_function_by_address` |
| **Types / Prototypes** | `/set_function_prototype`, `/set_local_variable_type` |
| **Comments** | `/set_decompiler_comment`, `/set_disassembly_comment` |
| **Raw Bytes** | `/read_bytes` |

Listing endpoints accept `offset` and `limit` query parameters for pagination [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:158-161]().

[OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:136-408]()

---

## Key Internal Classes and Methods

**Diagram: GhidraMCPPlugin internal structure**

```mermaid
graph TD
    PLUGIN["GhidraMCPPlugin\nextends Plugin"]

    PLUGIN --> SS["startServer()\n- registers all HttpContexts\n- sets currentPort\n- starts server thread"]
    PLUGIN --> FAP["findAvailablePort(basePort)\n- checks DEFAULT_PORT=8080\n- falls back to DYNAMIC_PORT_START=8192+"]
    PLUGIN --> IPA["isPortAvailable(port)\n- checks activeInstances map\n- tries ServerSocket bind"]

    PLUGIN --> READ["Read methods\ngetAllFunctionNames()\ndecompileFunctionByName()\ndisassembleFunction()\nreadBytesFromAddress()\ngetXrefsTo() / getXrefsFrom()"]
    PLUGIN --> WRITE["Write methods\nrenameFunction()\nrenameDataAtAddress()\nrenameVariableInFunction()\nrenameFunctionByAddress()\nsetFunctionPrototype()\nsetLocalVariableType()\nsetDecompilerComment()"]

    PLUGIN --> PR["PrototypeResult (inner class)\n- success: boolean\n- errorMessage: String"]
    PLUGIN --> AI["activeInstances\nstatic ConcurrentHashMap\nInteger -> GhidraMCPPlugin"]

    WRITE --> SWING["SwingUtilities.invokeAndWait()\n(all write ops use this)"]
    SWING --> TX["program.startTransaction()\nprogram.endTransaction()"]
```

Sources: [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:81-457]()

The `PrototypeResult` inner class is used to return both a success flag and a detailed error/warning message from `setFunctionPrototype()`. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:1080-1096]()

All write operations (rename, comment, prototype, variable type) execute inside `SwingUtilities.invokeAndWait()` to comply with Ghidra's threading model, wrapped in a `program.startTransaction()` / `program.endTransaction()` pair. [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:675-697]()

---

## Build Artifacts

| Artifact | Location |
|---|---|
| Compiled plugin JAR | `OGhidraMCP/build/libs/OGhidraMCP.jar` |
| Source distribution ZIP | `OGhidraMCP/build/tmp/src/OGhidraMCP-src-1.0.zip` |

The build is managed via Gradle, targeting Java 21 to match Ghidra 12 requirements [OGhidraMCP/build.gradle:30-34](). The JAR is installed into Ghidra via its Extension Manager. See [Building and Installing](#4.4) for full build instructions.

---

## Multi-Instance Support

Multiple Ghidra instances can run simultaneously. Each instance attempts to bind to `8080` first; if that port is occupied (either by another instance registered in `activeInstances` or by an OS-level socket check), it steps through `8192`, `8193`, … up to `8201`. The Python client has matching discovery logic to enumerate and switch between instances.

See [Multi-Instance Support](#4.3) for full details.

[OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:88-92](), [OGhidraMCP/src/main/java/com/lauriewired/GhidraMCPPlugin.java:434-467]()

---


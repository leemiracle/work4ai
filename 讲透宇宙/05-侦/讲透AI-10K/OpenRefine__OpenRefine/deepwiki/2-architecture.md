<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRefine/OpenRefine · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/pom.xml](benchmark/pom.xml)
- [extensions/database/pom.xml](extensions/database/pom.xml)
- [extensions/jython/pom.xml](extensions/jython/pom.xml)
- [extensions/pc-axis/pom.xml](extensions/pc-axis/pom.xml)
- [extensions/pom.xml](extensions/pom.xml)
- [main/pom.xml](main/pom.xml)
- [main/src/com/google/refine/commands/GetVersionCommand.java](main/src/com/google/refine/commands/GetVersionCommand.java)
- [main/src/com/google/refine/commands/workspace/GetAllProjectMetadataCommand.java](main/src/com/google/refine/commands/workspace/GetAllProjectMetadataCommand.java)
- [main/webapp/modules/core/MOD-INF/controller.js](main/webapp/modules/core/MOD-INF/controller.js)
- [main/webapp/modules/core/scripts/index.js](main/webapp/modules/core/scripts/index.js)
- [main/webapp/modules/core/scripts/index/edit-metadata-dialog.js](main/webapp/modules/core/scripts/index/edit-metadata-dialog.js)
- [main/webapp/modules/core/scripts/index/open-project-ui.js](main/webapp/modules/core/scripts/index/open-project-ui.js)
- [main/webapp/modules/core/scripts/preferences.js](main/webapp/modules/core/scripts/preferences.js)
- [main/webapp/modules/core/scripts/project.js](main/webapp/modules/core/scripts/project.js)
- [main/webapp/modules/core/scripts/project/browsing-engine.js](main/webapp/modules/core/scripts/project/browsing-engine.js)
- [main/webapp/modules/core/scripts/project/edit-metadata-dialog.html](main/webapp/modules/core/scripts/project/edit-metadata-dialog.html)
- [main/webapp/modules/core/scripts/project/process-panel.js](main/webapp/modules/core/scripts/project/process-panel.js)
- [main/webapp/modules/core/scripts/project/progress-panel.html](main/webapp/modules/core/scripts/project/progress-panel.html)
- [packaging/pom.xml](packaging/pom.xml)
- [pom.xml](pom.xml)
- [refine](refine)
- [refine.bat](refine.bat)
- [refine.ini](refine.ini)
- [server/pom.xml](server/pom.xml)
- [server/src/com/google/refine/Refine.java](server/src/com/google/refine/Refine.java)

</details>



This page provides a high-level overview of OpenRefine's overall system architecture, covering its client-server design, Java backend, JavaScript frontend, build system, and extension architecture. For detailed technical information, refer to the child pages linked throughout.

## System Overview

OpenRefine is structured as a single-user desktop application featuring a client-server architecture. A Java-based backend runs locally via an embedded Jetty server, serving both REST-like HTTP command endpoints and static web UI assets to a browser-based JavaScript frontend.

```mermaid
graph TB
    subgraph "Execution Scripts"
        RefineScript["refine"]
        RefineBat["refine.bat"]
    end
    
    subgraph "com.google.refine"
        RefineMain["Refine.main()"]
        RefineServer["RefineServer"]
        RefineServlet["RefineServlet"]
    end
    
    subgraph "Frontend Client"
        IndexJS["index.js"]
        ProjectJS["project.js"]
    end
    
    RefineScript --> RefineMain
    RefineBat --> RefineMain
    RefineMain --> RefineServer
    RefineServer --> RefineServlet
    RefineServer --> IndexJS
    RefineServer --> ProjectJS
```
Sources: [refine:1-733](), [refine.bat:1-288](), [server/src/com/google/refine/Refine.java:89-162]()

## 2.1. Build System

OpenRefine uses a Maven multi-module build system defined in the root `pom.xml` [pom.xml:59-67](), organizing code into libraries like `modules/core` and `modules/grel`, backend components, extensions, and a packaging module (`packaging/pom.xml`) that produces platform-specific distributions for Linux, macOS, and Windows.

For detailed documentation on multi-module builds, library dependencies, and platform packaging, see [Build System](#2.1).
Sources: [pom.xml:59-67](), [packaging/pom.xml:1-120]()

## 2.2. Extension System

OpenRefine relies on the Butterfly module architecture to load extensions dynamically. Each extension contains a `MOD-INF/controller.js` script [main/webapp/modules/core/MOD-INF/controller.js:34-105]() and `module.properties` file that register custom commands, operations, and UI extensions with the core backend registries.

For detailed information on Butterfly modules, controllers, and extension loading, see [Extension System](#2.2).
Sources: [main/webapp/modules/core/MOD-INF/controller.js:34-105]()

## 2.3. Application Entry Points

Application startup is initiated via shell scripts like `refine` [refine:1-733]() and `refine.bat` [refine.bat:1-288](), which read configuration parameters from `refine.ini` and invoke `com.google.refine.Refine.main()` [server/src/com/google/refine/Refine.java:89-121]() to initialize the embedded Jetty server (`RefineServer`) [server/src/com/google/refine/Refine.java:166-172](), configure logging via Log4j2, and bind to the workspace directory.

For comprehensive details on entry scripts, Jetty initialization, configuration settings, and logging, see [Application Entry Points](#2.3).
Sources: [refine:1-733](), [refine.bat:1-288](), [server/src/com/google/refine/Refine.java:89-162]()

## 2.4. Core Backend Library (`modules/core`)

The core business logic resides in the core Java library, centered around `RefineServlet` [main/webapp/modules/core/MOD-INF/controller.js:54](), `ProjectManager`, and core domain entities like `Project`, `Row`, `Cell`, and `ColumnModel`. It manages the command execution framework, history/undo-redo, process queues, and file-based project persistence.

For an in-depth breakdown of the core Java library, project models, and persistence, see [Core Backend Library (modules/core)](#2.4).
Sources: [main/webapp/modules/core/MOD-INF/controller.js:54-105]()

## 2.5. HTTP Command API

Communication between the frontend client and Java backend occurs via HTTP command endpoints under `command/core/*`, registered dynamically via controller scripts [main/webapp/modules/core/MOD-INF/controller.js:53-105](). These endpoints cover project creation, row/column/cell operations, browsing, history, reconciliation, expressions, preferences, and internationalization, protected by CSRF token validation (`Refine.wrapCSRF`) [main/webapp/modules/core/scripts/project.js:47-59]().

```mermaid
graph TD
    subgraph "Code Entity Space: HTTP Commands"
        CommandRegistry["RefineServlet.registerCommand()"]
        GetVersion["GetVersionCommand<br/>command/core/get-version"]
        CreateProj["CreateProjectCommand<br/>command/core/create-project-from-upload"]
        GetRows["GetRowsCommand<br/>command/core/get-rows"]
        TextTransform["TextTransformCommand<br/>command/core/text-transform"]
    end

    CommandRegistry --> GetVersion
    CommandRegistry --> CreateProj
    CommandRegistry --> GetRows
    CommandRegistry --> TextTransform
```
Sources: [main/webapp/modules/core/MOD-INF/controller.js:53-105]()

For a full catalog of command endpoints and CSRF handling mechanisms, see [HTTP Command API](#2.5).
Sources: [main/webapp/modules/core/MOD-INF/controller.js:53-105](), [main/webapp/modules/core/scripts/project.js:47-59]()

---


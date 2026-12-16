<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRefine/OpenRefine · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.well-known/funding-manifest-urls](.well-known/funding-manifest-urls)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [funding.yml](funding.yml)
- [graphics/icon/open-refine-320px.png](graphics/icon/open-refine-320px.png)

</details>



This document provides a high-level overview of OpenRefine, explaining its purpose, architecture, and key capabilities. For detailed information on specific components, please refer to the corresponding wiki pages.

## What is OpenRefine?

OpenRefine is an open-source Java application that enables users to load, clean, transform, and enrich messy data. It operates as a local web application that runs on your computer, providing a browser-based interface while maintaining data privacy and security.

```mermaid
graph TD
    subgraph "User Interaction"
        Data["Data Source"] --> Import["Import Data"]
        Import --> Clean["Clean & Transform"]
        Clean --> Reconcile["Reconcile & Enrich"]
        Reconcile --> Export["Export Data"]
    end
```
Sources: [README.md:10-12]()

## Key Features

OpenRefine provides powerful data manipulation capabilities including:

- Importing data from various formats (CSV, TSV, Excel, JSON, XML, etc.)
- Cleaning and transforming data with GREL (Google Refine Expression Language)
- Clustering similar data for normalization
- Faceted browsing for data exploration
- Reconciliation with external knowledge bases
- Data augmentation from web services
- Exporting to various formats

For more details on core data processing capabilities, see [Core Functionality](#3).

Sources: [README.md:10-12]()

## System Architecture

**High-Level Architecture Overview**

OpenRefine follows a client-server architecture implemented through the `com.google.refine.Refine` main class, which starts an embedded Jetty server to serve a JavaScript-based web application.

```mermaid
graph TB
    subgraph "Application Entry"
        refine_script["refine"]
        refine_bat["refine.bat"]
        refine_main["com.google.refine.Refine.main()"]
    end
    
    subgraph "Server Layer"
        RefineServer["com.google.refine.RefineServer"]
        WebAppContext["org.eclipse.jetty.webapp.WebAppContext"]
        RefineServlet["com.google.refine.RefineServlet"]
        ValidateHostHandler["com.google.refine.ValidateHostHandler"]
    end
    
    subgraph "Web Application"
        index_js["modules/core/scripts/index.js"]
        project_js["modules/core/scripts/project.js"]
        ui_dataTableView["ui.dataTableView"]
        ui_browsingEngine["ui.browsingEngine"]
    end
    
    subgraph "Extension System"
        extension_wikibase["extensions/wikibase"]
        extension_database["extensions/database"] 
        extension_jython["extensions/jython"]
        ExtensionRegistry["com.google.refine.ExtensionRegistry"]
    end
    
    refine_script --> refine_main
    refine_bat --> refine_main
    refine_main --> RefineServer
    RefineServer --> WebAppContext
    WebAppContext --> RefineServlet
    RefineServer --> ValidateHostHandler
    
    WebAppContext --> index_js
    WebAppContext --> project_js
    project_js --> ui_dataTableView
    project_js --> ui_browsingEngine
    
    RefineServlet --> extension_wikibase
    RefineServlet --> extension_database
    RefineServlet --> extension_jython
    ExtensionRegistry --> extension_wikibase
```

The architecture consists of:

1. **Entry Points**: Shell scripts (`refine`, `refine.bat`) that launch the main Java application [server/src/com/google/refine/Refine.java:75-154]()
2. **Server Layer**: `RefineServer` class that extends Jetty's `Server` and manages web application context [server/src/com/google/refine/Refine.java:75-154]()
3. **Web Application**: JavaScript frontend served from `main/webapp` with modular UI components [main/webapp/modules/core/scripts/index.js]()
4. **Extension System**: Modular extensions loaded via the butterfly framework [server/src/com/google/refine/ExtensionRegistry.java]()

For more detailed information on the architecture, see [Architecture](#2).

Sources: [server/src/com/google/refine/Refine.java:75-154](), [refine:524](), [refine.bat:251](), [server/src/com/google/refine/ValidateHostHandler.java:45-101]()

## Data Processing Pipeline

**Core Data Processing Components**

```mermaid
graph TD
    subgraph "Import Layer"
        ImportingUtilities["com.google.refine.importing.ImportingUtilities"]
        SeparatorBasedImporter["com.google.refine.importers.SeparatorBasedImporter"]
        ExcelImporter["com.google.refine.importers.ExcelImporter"]
        JsonImporter["com.google.refine.importers.JsonImporter"] 
        XmlImporter["com.google.refine.importers.XmlImporter"]
    end
    
    subgraph "Project Management"
        ProjectManager["com.google.refine.ProjectManager"]
        ProjectMetadata["com.google.refine.ProjectMetadata"]
        Project["com.google.refine.model.Project"]
        History["com.google.refine.history.History"]
    end
    
    subgraph "Data Transformation"
        GREL_Engine["com.google.refine.grel.*"]
        Operations["com.google.refine.operations.*"]
        ReconciliationManager["com.google.refine.recon.ReconciliationManager"]
        ClusteringSystem["com.google.refine.clustering.*"]
    end
    
    subgraph "User Interface"
        DataTableView["ui.dataTableView"]
        BrowsingEngine["ui.browsingEngine"]
        HistoryPanel["ui.HistoryPanel"]
    end
    
    ImportingUtilities --> SeparatorBasedImporter
    ImportingUtilities --> ExcelImporter
    ImportingUtilities --> JsonImporter
    ImportingUtilities --> XmlImporter
    
    SeparatorBasedImporter --> ProjectManager
    ExcelImporter --> ProjectManager
    JsonImporter --> ProjectManager
    XmlImporter --> ProjectManager
    
    ProjectManager --> Project
    ProjectManager --> ProjectMetadata
    Project --> History
    
    Project --> Operations
    Operations --> GREL_Engine
    Operations --> ReconciliationManager
    Operations --> ClusteringSystem
    
    Project --> DataTableView
    Project --> BrowsingEngine
    History --> HistoryPanel
```

The data processing pipeline in OpenRefine:

1. **Import**: Various importer classes handle different file formats through `ImportingUtilities` [main/src/com/google/refine/importing/ImportingUtilities.java]()
2. **Storage**: Data is managed by `ProjectManager` and stored in `Project` instances [main/src/com/google/refine/ProjectManager.java]()
3. **Transformation**: Operations modify data using GREL expressions, reconciliation, and clustering [main/src/com/google/refine/operations/]()
4. **Interface**: UI components provide interactive data manipulation and visualization [main/webapp/modules/core/scripts/index/index.js]()

For detailed information on each component, see [Data Import System](#3.1), [Data Cleaning and Transformation](#3.2), and [Client-Side Architecture](#4.1).

Sources: [main/src/com/google/refine/importing/ImportingUtilities.java](), [main/src/com/google/refine/ProjectManager.java](), [main/src/com/google/refine/operations/]()

## Extension System

**Extension Architecture and Integration Points**

OpenRefine's extension system allows modular functionality through the butterfly framework, with extensions discovered via `MOD-INF/controller.js` files and registered through servlet initialization.

```mermaid
graph TD
    subgraph "Core Extension Framework"
        RefineServlet["com.google.refine.RefineServlet"]
        ClientSideResourceManager["com.google.refine.ClientSideResourceManager"]
        ButterflyModule["butterfly module discovery"]
        MOD_INF["MOD-INF/controller.js"]
    end
    
    subgraph "Bundled Extensions" 
        wikibase_ext["extensions/wikibase/"]
        database_ext["extensions/database/"]
        jython_ext["extensions/jython/"]
    end
    
    subgraph "Extension Integration Points"
        CustomCommands["Custom Command Registration"]
        CustomOperations["Custom Operation Classes"]
        CustomImporters["Custom Importer Classes"]
        ClientResources["Client-side JS/CSS Resources"]
        ReconServices["Reconciliation Service Endpoints"]
    end
    
    subgraph "Example: Wikibase Extension"
        SchemaAlignment["schema-alignment.js"]
        WikibaseCommands["Wikibase commands"]
        WikibaseRecon["Wikibase reconciliation"]
        schema_css["schema-alignment.css"]
    end
    
    RefineServlet --> ButterflyModule
    ButterflyModule --> MOD_INF
    ClientSideResourceManager --> ClientResources
    
    MOD_INF --> wikibase_ext
    MOD_INF --> database_ext
    MOD_INF --> jython_ext
    
    wikibase_ext --> CustomCommands
    wikibase_ext --> CustomOperations
    wikibase_ext --> CustomImporters
    wikibase_ext --> ClientResources
    wikibase_ext --> ReconServices
    
    wikibase_ext --> SchemaAlignment
    wikibase_ext --> WikibaseCommands
    wikibase_ext --> WikibaseRecon
    wikibase_ext --> schema_css
```

Extensions integrate with OpenRefine core through several mechanisms:

| Integration Point | Purpose | Example |
|------------------|---------|---------|
| Custom Commands | Server-side request handlers | Wikibase schema operations |
| Custom Operations | Data transformation operations | Database import operations |
| Custom Importers | New file format support | PC-Axis statistical data |
| Client Resources | Frontend JavaScript/CSS | Wikibase schema alignment UI |
| Reconciliation Services | External data matching | Wikidata entity reconciliation |

For detailed information on extension development, see [Extension Architecture](#6.1).

Sources: [extensions/wikibase/module/scripts/schema-alignment.js:56-127](), [extensions/wikibase/module/styles/schema-alignment.css:1-690](), [main/webapp/modules/core/scripts/index/manage-extensions-ui.js:35-48]()

## Running OpenRefine

OpenRefine can be run in several ways:

1. Using pre-built binaries from releases
2. Building and running from source
3. Using snapshot releases for development versions

### Running from Source

To run OpenRefine from source, you need:
- JDK 11 or newer
- Apache Maven
- Node.js 18 or newer

Commands:
- On Mac OS and Linux: `./refine`
- On Windows: `refine.bat`

### Configuration Options

OpenRefine can be configured through command-line options or the `refine.ini` configuration file. The configuration system in `Refine.java` reads these parameters during startup.

| Option | Description | Default Value | Code Reference |
|--------|-------------|---------------|----------------|
| `-p <port>` | Port that OpenRefine will listen to | 3333 | `DEFAULT_PORT` in `Refine.java` |
| `-i <interface>` | Network interface OpenRefine should bind to | 127.0.0.1 | `DEFAULT_IFACE` in `Refine.java` |
| `-m <memory>` | JVM min and max memory heap size | 1400M | `REFINE_MEMORY` in refine.ini |
| `-d <path>` | Path to the data directory | OS dependent | Configured in `getDataDir()` method |
| `-v <level>` | Verbosity level [error,warn,info,debug,trace] | info | Log4j configuration |
| `-H <host>` | Expected host header value | `<interface>` | Validated by `ValidateHostHandler` |
| `--debug` | Enable JVM debugging on port 8000 | disabled | JVM debug options |
| `--jmx` | Enable JMX monitoring | disabled | JMX system properties |

**Configuration File Structure**

The `refine.ini` file uses shell variable syntax and supports:
- Memory settings (`REFINE_MEMORY`, `REFINE_MIN_MEMORY`) 
- Network configuration (`REFINE_PORT`, `REFINE_INTERFACE`, `REFINE_HOST`)
- Data directory (`REFINE_DATA_DIR`)
- JVM options (`JAVA_OPTIONS`)

For a complete list of options, run `./refine -h` or `refine.bat /?`.

Sources: [refine:29-58](), [refine.bat:34-58](), [refine.ini:8-29](), [server/src/com/google/refine/Refine.java:77-108]()

## History

OpenRefine was originally created by Metaweb Technologies, Inc. and initially written by David Huynh. Metaweb was acquired by Google in 2010, and the product was renamed Google Refine. In 2012, it was renamed OpenRefine as it transitioned to a community-driven project. Since 2020, OpenRefine has been fiscally sponsored by Code for Science and Society (CS&S).

Sources: [README.md:67-72](), [LICENSE.txt:1-2]()

## License

OpenRefine is open source software licensed under the BSD license.

Sources: [LICENSE.txt:1-12](), [README.md:56-59]()

---


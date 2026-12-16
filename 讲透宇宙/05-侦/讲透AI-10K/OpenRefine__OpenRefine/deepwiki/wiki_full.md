# Page: Overview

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

# Page: Getting Started and Contributing

# Getting Started and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/SUPPORT.md](.github/SUPPORT.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GOVERNANCE.md](GOVERNANCE.md)
- [main/src/com/google/refine/commands/GetVersionCommand.java](main/src/com/google/refine/commands/GetVersionCommand.java)
- [refine](refine)
- [refine.bat](refine.bat)
- [refine.ini](refine.ini)
- [server/src/com/google/refine/Refine.java](server/src/com/google/refine/Refine.java)

</details>



## Purpose and Scope
This page documents the prerequisite environment setup, execution lifecycle via control scripts (`refine` and `refine.bat`), server initialization via `com.google.refine.Refine`, development workflows, and project governance models for OpenRefine. It bridges high-level developer processes with concrete code structures, configuration files, and build targets.

Sources: `[refine:1-60]`, `[refine.bat:1-58]`, `[server/src/com/google/refine/Refine.java:73-122]`, `[GOVERNANCE.md:1-62]`, `[CONTRIBUTING.md:1-45]`

---

## Development Prerequisites
Before building or executing OpenRefine from source, developers must provision the following foundational runtime and build dependencies:
1. **Java Development Kit (JDK)**: OpenRefine targets Java 11+. The `JAVA_HOME` environment variable must point to a valid JDK installation [refine.bat:19-20] as verified during startup configuration [refine.bat:114-124].
2. **Apache Maven**: Used for multi-module project compilation, dependency resolution, and test execution. Maven tasks are invoked through control wrappers or directly via `mvn`.
3. **Node.js and Package Management**: Required for frontend asset bundling, dependency management under `modules/core/src/main/webapp`, and running end-to-end test suites.

Sources: `[refine.bat:16-20]`, `[CONTRIBUTING.md:32-45]`

---

## Control Scripts and Server Initialization
OpenRefine provides shell and batch control scripts at the repository root (`./refine` for Unix/macOS environments and `refine.bat` for Windows) to manage server lifecycles, configuration loading, compilation, and testing.

### Configuration Loading and Execution Flow
The control scripts parse environment configurations from `refine.ini` (or a developer-supplied `refine-dev.ini`), establish JVM heap sizing (`REFINE_MEMORY`), network binding (`REFINE_INTERFACE` and `REFINE_PORT`), and pass system properties to the Java entry point `com.google.refine.Refine` [server/src/com/google/refine/Refine.java:89-121].

```mermaid
graph TD
    A["Shell Script: refine"] -->|Loads Options| B["Configuration File: refine.ini"]
    C["Batch Script: refine.bat"] -->|Reads Settings| B
    B -->|Defines JAVA_OPTIONS & Memory| D["Java Virtual Machine"]
    D --> E["Main Entry Point: com.google.refine.Refine.main()"]
    E --> F["Server Bootstrap: RefineServer.init()"]
    F --> G["Embedded Jetty Container: org.eclipse.jetty.server.Server"]
    G --> H["Servlet Dispatcher: com.google.refine.RefineServlet"]
```
*Diagram 1: Control Script Execution to Java Backend Infrastructure*

Sources: `[refine:1-60]`, `[refine.bat:33-58]`, `[refine.ini:1-38]`, `[server/src/com/google/refine/Refine.java:89-121]`

### Server Bootstrapping and Jetty Integration
When the `run` action is invoked, `com.google.refine.Refine.main()` configures SLF4J logging, sets up verbosity levels via `Configurator.setAllLevels()` [server/src/com/google/refine/Refine.java:104-107], parses port and network configurations, and initializes `RefineServer` [server/src/com/google/refine/Refine.java:123-126]. 

`RefineServer` extends `org.eclipse.jetty.server.Server` to set up connectors (such as standard `ServerConnector` or `UnixDomainServerConnector` [server/src/com/google/refine/Refine.java:60-69]), registers the web application context (`WebAppContext`), and hooks up shutdown signal handlers.

Sources: `[server/src/com/google/refine/Refine.java:73-162]`

---

## Contribution Workflow and Development Tasks
OpenRefine accepts contributions through GitHub Pull Requests. Developers interact with the codebase using standard Git workflows paired with build and lint targets defined in the control scripts.

### Build and Test Targets
The control scripts (`refine` and `refine.bat`) expose several routine development actions:
* `build`: Compiles all Maven modules and packages the application [refine:47], [refine.bat:51].
* `clean`: Removes compiled classes and target artifacts [refine:48], [refine.bat:52].
* `test`: Executes all unit and integration test suites [refine:49], [refine.bat:56].
* `server_test`: Runs backend server-side tests under `main/tests/server` and module test directories [refine:51], [refine.bat:55].
* `lint`: Automatically formats and checks source code formatting conventions [refine:53], [refine.bat:57].

```mermaid
graph TD
    A["Contributor Workspace: Git Branch"] -->|Implements Feature / Bugfix| B["Code Formatting Check: ./refine lint"]
    B -->|Executes Test Suite| C["Testing Framework: ./refine test"]
    C -->|Submits Pull Request| D["GitHub Pull Request: CONTRIBUTING.md"]
    D --> E["Automated CI: GitHub Actions & CodeQL"]
    E --> F["Maintainer Review & Merge: GOVERNANCE.md"]
```
*Diagram 2: Developer Contribution and Quality Assurance Pipeline*

Sources: `[refine:45-60]`, `[refine.bat:33-58]`, `[CONTRIBUTING.md:46-61]`

---

## Project Governance and Code of Conduct
OpenRefine operates as a meritocratic, consensus-based community project following the Apache Decision-Making process [GOVERNANCE.md:7].

### Governance Roles and Responsibilities
* **Users**: Community members who utilize OpenRefine, report bugs, provide feedback, and write tutorials [GOVERNANCE.md:13-24].
* **Contributors**: Participants who submit patches, translate UI strings via Weblate, improve documentation, or answer support requests on the forum [GOVERNANCE.md:25-35], [CONTRIBUTING.md:5-45].
* **Committers**: Trusted community members with direct repository access, issue triage privileges, and voting rights for new members [GOVERNANCE.md:36-50].
* **Core Developer Group**: Trusted developers responsible for technical direction, security reviews, pulling requests, and publishing releases [GOVERNANCE.md:52-66].
* **Code of Conduct Committee**: Designated individuals responsible for investigating and enforcing the project's behavioral standards [GOVERNANCE.md:74-78], [CODE_OF_CONDUCT.md:55-63].

### Code of Conduct
All participants, contributors, and maintainers agree to adhere to the OpenRefine `CODE_OF_CONDUCT.md`, fostering a harassment-free experience regardless of background, identity, or experience level [CODE_OF_CONDUCT.md:1-11]. Unacceptable behaviors (such as personal attacks, trolling, or publishing private user information) are strictly monitored and enforced by the Code of Conduct Committee [CODE_OF_CONDUCT.md:23-45], [CODE_OF_CONDUCT.md:55-68].

Sources: `[GOVERNANCE.md:1-93]`, `[CONTRIBUTING.md:1-45]`, `[CODE_OF_CONDUCT.md:1-83]`

---

# Page: Repository Layout

# Repository Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/pom.xml](benchmark/pom.xml)
- [benchmark/src/main/java/org/openrefine/benchmark/ApacheLevenshteinBenchmark.java](benchmark/src/main/java/org/openrefine/benchmark/ApacheLevenshteinBenchmark.java)
- [benchmark/src/main/java/org/openrefine/benchmark/KNNLevenshteinClusteringBenchmark.java](benchmark/src/main/java/org/openrefine/benchmark/KNNLevenshteinClusteringBenchmark.java)
- [extensions/database/pom.xml](extensions/database/pom.xml)
- [extensions/jython/pom.xml](extensions/jython/pom.xml)
- [extensions/pc-axis/pom.xml](extensions/pc-axis/pom.xml)
- [extensions/pom.xml](extensions/pom.xml)
- [main/pom.xml](main/pom.xml)
- [main/tests/data/acm_large.txt](main/tests/data/acm_large.txt)
- [main/tests/server/src/com/google/refine/commands/browsing/GetClusteringFunctionsAndDistancesCommandTest.java](main/tests/server/src/com/google/refine/commands/browsing/GetClusteringFunctionsAndDistancesCommandTest.java)
- [modules/core/pom.xml](modules/core/pom.xml)
- [modules/core/src/main/java/com/google/refine/RefineServlet.java](modules/core/src/main/java/com/google/refine/RefineServlet.java)
- [modules/core/src/main/java/com/google/refine/clustering/knn/ApacheLevenshteinDistance.java](modules/core/src/main/java/com/google/refine/clustering/knn/ApacheLevenshteinDistance.java)
- [modules/core/src/test/java/com/google/refine/clustering/knn/kNNClustererTests.java](modules/core/src/test/java/com/google/refine/clustering/knn/kNNClustererTests.java)
- [modules/grel/pom.xml](modules/grel/pom.xml)
- [packaging/pom.xml](packaging/pom.xml)
- [pom.xml](pom.xml)
- [server/pom.xml](server/pom.xml)

</details>



This page provides a detailed technical map of the OpenRefine repository layout (`1.2`), detailing the role, implementation, and build structure of each top-level directory and multi-module component. OpenRefine is structured as a Maven multi-module project, separating core business logic, expression languages, web application assets, embedded server configuration, extensions, packaging pipelines, and performance benchmarks.

---

## 1. Top-Level Directory Overview

The root of the repository houses the master project configuration (`pom.xml`) which aggregates all sub-modules [`pom.xml:59-67`](). The project enforces a minimum Java version of 21 (`java.minversion`) and manages centralized dependency versions for third-party libraries such as Jackson, Jetty, and Apache Commons [`pom.xml:70-118`].

| Directory | Maven Artifact ID | Description |
| :--- | :--- | :--- |
| `modules/core` | `core` | Core data model, storage persistence, command framework, and engine components [`modules/core/pom.xml:5-9`]() |
| `modules/grel` | `grel` | General Refine Expression Language parser, evaluators, and function registry [`modules/grel/pom.xml:5-9`]() |
| `main` | `main` | Web application servlet controllers, UI templates, static web resources, and core server test suites [`main/pom.xml:5-9`]() |
| `server` | `server` | Embedded Jetty HTTP server initialization, command-line bootstrapper (`Refine.java`), and startup routines [`server/pom.xml:5-9`]() |
| `extensions/` | `extensions` | Bundled extensions (`jython`, `wikibase`, `database`, `pc-axis`) providing additional importers and languages [`extensions/pom.xml:5-11`]() |
| `packaging/` | `packaging` | Platform-specific assembly descriptors, launcher configurations, and OS installers [`packaging/pom.xml:4-6`]() |
| `benchmark/` | `benchmark` | Java JMH (Java Microbenchmark Harness) performance test suites for string distance and clustering algorithms [`benchmark/pom.xml:12-15`]() |

```mermaid
graph TD
    Root["pom.xml Root Project"] --> Core["modules/core"]
    Root --> Grel["modules/grel"]
    Root --> Main["main/"]
    Root --> Server["server/"]
    Root --> Extensions["extensions/"]
    Root --> Packaging["packaging/"]
    Root --> Benchmark["benchmark/"]

    Core --> CoreArtifact["org.openrefine:core"]
    Grel --> GrelArtifact["org.openrefine:grel"]
    Main --> MainArtifact["org.openrefine:main"]
    Server --> ServerArtifact["org.openrefine:server"]
    Extensions --> ExtJython["jython"]
    Extensions --> ExtWikibase["wikibase"]
    Extensions --> ExtDatabase["database"]
    Extensions --> ExtPcAxis["pc-axis"]
```
*Sources: [pom.xml:59-67](), [modules/core/pom.xml:5-9](), [modules/grel/pom.xml:5-9](), [main/pom.xml:5-9](), [server/pom.xml:5-9](), [extensions/pom.xml:5-11](), [packaging/pom.xml:4-6](), [benchmark/pom.xml:12-15]()*

---

## 2. Core Business Logic and Expression Libraries (`modules/`)

The `modules/` directory contains extracted libraries that define OpenRefine's data model, transformation engines, and language evaluators.

### Core Backend Library (`modules/core`)
The `modules/core` module defines the foundational architecture of OpenRefine without depending on the web server or UI container. It implements:
* **Data Model**: `Project`, `Row`, `Cell`, `Column`, and `RecordModel` structures.
* **History & Process Management**: Undo-redo history stacks, asynchronous process queues, and command dispatchers.
* **Clustering**: Binning keyers (fingerprint, n-gram, phonetic) and kNN distance metrics (Apache Levenshtein, etc.) [`modules/core/src/main/java/com/google/refine/clustering/knn/ApacheLevenshteinDistance.java`]()].

### GREL Expression Library (`modules/grel`)
The `modules/grel` module implements the General Refine Expression Language. It provides:
* **Parser & AST**: Abstract syntax tree generation and evaluation contexts.
* **Function Registry**: Built-in string, array, date, and math functions registered into OpenRefine's global function repository.
* **Integration**: Relies on `modules/core` for base expression interfaces [`modules/grel/pom.xml:58-61`]().

```mermaid
graph LR
    CoreLib["modules/core (org.openrefine:core)"] --> GrelLib["modules/grel (org.openrefine:grel)"]
    GrelLib --> ExpressionEngine["Expression Evaluator Registry"]
    CoreLib --> DataModel["Project / Row / Cell Model"]
```
*Sources: [modules/core/pom.xml:5-9](), [modules/grel/pom.xml:5-61]()*

---

## 3. Web Application and Server Integration (`main/` and `server/`)

### Main Web Application (`main/`)
The `main/` module houses the web application frontend assets, Velocity templates, servlets, and server-side integration tests. During compilation, it packages dependent libraries into `webapp/WEB-INF/lib` to satisfy Butterfly module requirements [`main/pom.xml:75-89`](). It also executes server integration test suites under `tests/server/src` [`main/pom.xml:39`]().

### Embedded Server (`server/`)
The `server/` module contains the standalone launcher and embedded Jetty server configuration. It invokes `com.google.refine.Refine` as its main class via the `exec-maven-plugin` [`server/pom.xml:82`](). It configures Jetty connectors, UNIX domain sockets, servlet handlers, and Butterfly module reloading flags for local development [`server/pom.xml:82-83,164-182`]().

```mermaid
graph TD
    ServerMod["server/ (Embedded Jetty)"] --> MainMod["main/ (Servlets & Webapp)"]
    MainMod --> ButterflyLoader["Butterfly Module Framework"]
    ButterflyLoader --> CoreMod["modules/core"]
    ButterflyLoader --> ExtMods["extensions/*"]
```
*Sources: [main/pom.xml:39-89](), [server/pom.xml:82-182]()*

---

## 4. Extensions, Packaging, and Benchmarking

### Extensions (`extensions/`)
The `extensions/` directory contains modular plugins that add domain-specific features without altering core source code. It includes:
* **`jython`**: Python expression language support via Jython standalone [`extensions/jython/pom.xml:10-79`]().
* **`wikibase`**: Schema alignment, QA scrutinizers, and batch editing for Wikibase instances [`extensions/pom.xml:22`]().
* **`database`**: JDBC connectors (MySQL, PostgreSQL, MariaDB, SQLite) for SQL data import and export [`extensions/database/pom.xml:8-133`]().
* **`pc-axis`**: PC-Axis statistical file format importer [`extensions/pc-axis/pom.xml:8-9`]().

Each extension builds a `MOD-INF/lib` structure containing its runtime dependencies [`extensions/database/pom.xml:46-58`]().

### Packaging (`packaging/`)
The `packaging/` module aggregates compiled artifacts from `server`, `main`, and `extensions` to construct platform-specific distributions for Linux, macOS (`macosappbundler-maven-plugin`), and Windows (`launch4j-maven-plugin`) [`packaging/pom.xml:54-164`]().

### Benchmarks (`benchmark/`)
The `benchmark/` module uses JMH (`org.openjdk.jmh:jmh-core`) to measure performance bottlenecks in string matching algorithms, Levenshtein distance calculations, and JSON serialization [`benchmark/pom.xml:15-43`](). It compiles a shaded uber-JAR with `org.openjdk.jmh.Main` as its entry point [`benchmark/pom.xml:92-109`]().

```mermaid
graph TD
    Artifacts["Compiled Modules"] --> PackagingModule["packaging/"]
    PackagingModule --> Linux["Linux Assembly Tarball"]
    PackagingModule --> MacOS["macOS App Bundle (.dmg)"]
    PackagingModule --> Windows["Windows Executable (.exe)"]
    
    BenchmarkModule["benchmark/"] --> JMH["JMH Uber-JAR (openrefine-benchmarks.jar)"]
```
*Sources: [packaging/pom.xml:54-164](), [benchmark/pom.xml:12-109]()*

---

# Page: Architecture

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

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release/add_apple_keys.sh](.github/workflows/release/add_apple_keys.sh)
- [benchmark/pom.xml](benchmark/pom.xml)
- [extensions/database/pom.xml](extensions/database/pom.xml)
- [extensions/jython/pom.xml](extensions/jython/pom.xml)
- [extensions/pc-axis/pom.xml](extensions/pc-axis/pom.xml)
- [extensions/pom.xml](extensions/pom.xml)
- [main/pom.xml](main/pom.xml)
- [modules/core/pom.xml](modules/core/pom.xml)
- [modules/core/src/main/java/com/google/refine/RefineServlet.java](modules/core/src/main/java/com/google/refine/RefineServlet.java)
- [modules/grel/pom.xml](modules/grel/pom.xml)
- [packaging/Entitlements.plist](packaging/Entitlements.plist)
- [packaging/apple_certs/AppleWWDRCA.cer](packaging/apple_certs/AppleWWDRCA.cer)
- [packaging/apple_certs/apple_cert.cer.enc](packaging/apple_certs/apple_cert.cer.enc)
- [packaging/apple_certs/apple_cert.p12.enc](packaging/apple_certs/apple_cert.p12.enc)
- [packaging/apple_certs/codesign.sh](packaging/apple_certs/codesign.sh)
- [packaging/pom.xml](packaging/pom.xml)
- [pom.xml](pom.xml)
- [server/pom.xml](server/pom.xml)

</details>



The build system for OpenRefine is a Maven-based multi-module build infrastructure that coordinates compilation, testing, and packaging across a modular architecture. It manages the dependencies of a client-server web application and its extension ecosystem, supporting Java 21+ (`[pom.xml:71-71]()`) and producing native platform distributions for Linux, Windows, and macOS. For details on how extensions hook into the runtime environment, see [Extension System](#2.2).

## Maven Multi-Module Structure

OpenRefine is structured as a Maven multi-module project where the root POM defines module execution order, global properties, and dependency management configurations for all sub-projects (`[pom.xml:59-67]()`).

**Maven Module Hierarchy**

```mermaid
graph TD
    RootPOM["org.openrefine:openrefine (Root POM)"] --> CoreModule["modules/core"]
    RootPOM --> GRELModule["modules/grel"] 
    RootPOM --> MainModule["main"]
    RootPOM --> ServerModule["server"]
    RootPOM --> ExtensionsParent["extensions"]
    RootPOM --> PackagingModule["packaging"]
    RootPOM --> BenchmarkModule["benchmark"]
    
    MainModule --> CoreModule
    MainModule --> GRELModule
    ServerModule --> MainModule
    PackagingModule --> ServerModule
    
    ExtensionsParent --> DatabaseExt["extensions/database"]
    ExtensionsParent --> WikibaseExt["extensions/wikibase"] 
    ExtensionsParent --> JythonExt["extensions/jython"]
    ExtensionsParent --> PcAxisExt["extensions/pc-axis"]
    
    DatabaseExt --> MainModule
    WikibaseExt --> MainModule
    JythonExt --> MainModule
    PcAxisExt --> MainModule
```

Sources: `[pom.xml:59-67]()`, `[pom.xml:70-132]()`, `[extensions/pom.xml:20-26]()`

---

## Core Module Dependencies

The build system enforces a layered dependency topology where lower-level libraries (`modules/core`, `modules/grel`) are compiled before the web application assembly (`main`) and standalone runner (`server`).

**Build Dependency Flow**

```mermaid
graph LR
    CoreSrc["modules/core/src"] --> CoreJar["openrefine-core.jar"]
    GRELSrc["modules/grel/src"] --> GRELJar["openrefine-grel.jar"] 
    MainSrc["main/src"] --> MainCompile["main compile phase"]
    ServerSrc["server/src"] --> ServerJar["openrefine-server.jar"]
    
    CoreJar --> MainCompile
    GRELJar --> MainCompile
    MainCompile --> MainJar["openrefine-main.jar"]
    MainJar --> ServerCompile["server compile phase"]
    ServerCompile --> ServerJar
    
    MainJar --> WebappLib["main/webapp/WEB-INF/lib/"]
    ExtensionJars["Extension JARs"] --> ExtensionLib["extensions/*/module/MOD-INF/lib/"]
```

The `main` module utilizes the `maven-dependency-plugin` to bundle runtime dependencies into `webapp/WEB-INF/lib/` during the compilation cycle (`[main/pom.xml:75-89]()`).

Sources: `[main/pom.xml:75-89]()`, `[main/pom.xml:91-115]()`, `[modules/core/pom.xml:21-54]()`, `[modules/grel/pom.xml:21-54]()`

---

## Build Process and Key Plugins

Key Maven plugins govern code compilation, resource filtering, artifact generation, and quality checks across the project life cycle (`[pom.xml:143-351]()`).

| Plugin | Purpose | Key Configuration |
|--------|---------|------------------|
| `maven-compiler-plugin` | Java compilation targeting Java 21+ | `<release>${java.minversion}</release>` (`[pom.xml:149-149]()`) |
| `maven-dependency-plugin` | Copy runtime library dependencies to deployment targets | `outputDirectory: webapp/WEB-INF/lib` (`[main/pom.xml:84-84]()`) |
| `maven-jar-plugin` | Produce component JARs with implementation manifests | Used in `modules/core`, `modules/grel`, and extensions |
| `jacoco-maven-plugin` | Code coverage aggregation and reporting | Excludes generated code like Metaphone3 (`[main/pom.xml:165-174]()`) |
| `git-commit-id-plugin` | Embed VCS tracking metadata into builds | Generates `git.properties` (`[main/pom.xml:132-162]()`) |
| `localizer-maven-plugin` | Compile localized resource bundles | Used for multi-language string management |

**Build Lifecycle Integration**

```mermaid
graph TD
    GenerateSources["generate-sources"] --> ProcessSources["process-sources"]
    ProcessSources --> Compile["compile"]
    Compile --> ProcessTestResources["process-test-resources"]
    ProcessTestResources --> TestCompile["test-compile"]
    TestCompile --> Test["test"]
    Test --> Package["package"]
    
    GenerateSources --> LocalizerGen["localizer-maven-plugin"]
    GenerateSources --> GitProps["git-commit-id-plugin"]
    Compile --> CopyDeps["maven-dependency-plugin:copy-dependencies"]
    Compile --> CreateJar["maven-jar-plugin:jar"]
    ProcessTestResources --> JacocoAgent["jacoco-maven-plugin:prepare-agent"]
    Test --> JacocoReport["jacoco-maven-plugin:report"]
```

Sources: `[pom.xml:143-168]()`, `[main/pom.xml:45-175]()`

---

## Platform-Specific Packaging

The `packaging` module leverages platform profiles, the `maven-assembly-plugin`, and packaging utilities (such as `launch4j` for Windows) to assemble distribution archives (`[packaging/pom.xml:43-120]()`).

**Packaging Workflow**

```mermaid
graph TD
    PreparePackage["prepare-package phase"] --> DownloadJRE["Download Platform JREs"]
    PreparePackage --> PrepareMacBundle["Prepare Mac Bundle Structure"]
    PreparePackage --> SetMainArtifact["Configure Artifacts"]
    
    DownloadJRE --> MacJRE["curl: ${mac.jre.url}"]
    DownloadJRE --> WindowsJRE["curl: ${windows.jre.url}"]
    
    PrepareMacBundle --> CopyWebapp["Copy webapp to Mac bundle"]
    CopyWebapp --> CopyExtensions["Copy extensions"]
    CopyExtensions --> CopyLicenses["Copy dependency licenses"]
    
    Package["package phase"] --> AssemblyPlugin["maven-assembly-plugin"]
    Package --> Launch4j["launch4j-maven-plugin"]
    
    AssemblyPlugin --> LinuxTarGz["Linux: assembly-linux.xml"]
    AssemblyPlugin --> WindowsZip["Windows: assembly-windows.xml"]
    
    Launch4j --> WindowsExe["Windows Executable EXE"]
```

- **Linux:** Packages an installation archive via `assembly-linux.xml` (`[packaging/pom.xml:66-66]()`).
- **Windows:** Packages a ZIP distribution containing an executable compiled by `launch4j-maven-plugin` with an embedded JRE (`[packaging/pom.xml:113-166]()`).
- **macOS:** Assembles a macOS `.app` bundle structure with native signing profiles (`[packaging/pom.xml:21-41](), [.github/workflows/release/add_apple_keys.sh:1-21]()`).

Sources: `[packaging/pom.xml:43-166](), [.github/workflows/release/add_apple_keys.sh:1-21]()`

---

## Extension Build Integration

Extensions are isolated modules under `extensions/` that declare dependencies on core APIs with `<scope>provided</scope>` (`[extensions/database/pom.xml:68-68](), [extensions/jython/pom.xml:62-62]()`).

**Extension Build Pattern**

```mermaid
graph TD
    ExtensionSrc["Extension Source Code"] --> ExtensionCompile["maven-compiler-plugin:compile"]
    ExtensionCompile --> ExtensionJar["maven-jar-plugin:jar"]
    ExtensionJar --> ModInfLib["Output: module/MOD-INF/lib/"]
    
    ExtensionDeps["Extension Dependencies"] --> CopyDependencies["maven-dependency-plugin:copy-dependencies"]
    CopyDependencies --> ModInfLib
    
    MainProvided["core.jar / main.jar (provided scope)"] --> ExtensionCompile
    ServletAPI["javax.servlet-api (provided scope)"] --> ExtensionCompile
    
    ModInfLib --> PackagingCopy["Distribution Packaging"]
```

Extensions write their compilation outputs and required runtime dependencies into `module/MOD-INF/lib/`, allowing Butterfly classloaders to discover them dynamically at startup.

Sources: `[extensions/pom.xml:28-65]()`, `[extensions/database/pom.xml:30-61]()`, `[extensions/jython/pom.xml:37-54]()`

---

## Development and Testing Support

The build configuration contains utilities for continuous integration, code quality inspection, and local developer execution profiles.

**Testing and Quality Tools**

```mermaid
graph LR
    SurefirePlugin["maven-surefire-plugin"] --> TestNG["TestNG Test Execution"]
    JacocoPlugin["jacoco-maven-plugin"] --> CoverageReports["Code Coverage Reports"]
    
    TestNG --> TestResults["Test Results & Reports"]
    CoverageReports --> AggregatedCoverage["Multi-module Coverage"]
```

**Key Build Properties:**

| Property | Default Value | Purpose |
|----------|---------------|---------|
| `java.minversion` | 21 | Minimum supported JVM version (`[pom.xml:71-71]()`) |
| `java.maxversion` | 26 | Maximum supported JVM version (`[pom.xml:72-72]()`) |
| `jee.port` | 3333 | Embedded Jetty server port (`[pom.xml:74-74]()`) |
| `refine.data` | `/tmp/refine` | Local runtime workspace path (`[pom.xml:75-75]()`) |

Sources: `[pom.xml:70-77]()`, `[main/pom.xml:65-72]()`, `[benchmark/pom.xml:72-77]()`

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/jython/module/MOD-INF/controller.js](extensions/jython/module/MOD-INF/controller.js)
- [extensions/jython/module/MOD-INF/module.properties](extensions/jython/module/MOD-INF/module.properties)
- [main/src/com/google/refine/commands/workspace/GetAllProjectMetadataCommand.java](main/src/com/google/refine/commands/workspace/GetAllProjectMetadataCommand.java)
- [main/webapp/WEB-INF/butterfly.properties](main/webapp/WEB-INF/butterfly.properties)
- [main/webapp/WEB-INF/modules.properties](main/webapp/WEB-INF/modules.properties)
- [main/webapp/modules/core/MOD-INF/controller.js](main/webapp/modules/core/MOD-INF/controller.js)
- [main/webapp/modules/core/MOD-INF/module.properties](main/webapp/modules/core/MOD-INF/module.properties)
- [main/webapp/modules/core/scripts/index.js](main/webapp/modules/core/scripts/index.js)
- [main/webapp/modules/core/scripts/index/edit-metadata-dialog.js](main/webapp/modules/core/scripts/index/edit-metadata-dialog.js)
- [main/webapp/modules/core/scripts/index/open-project-ui.js](main/webapp/modules/core/scripts/index/open-project-ui.js)
- [main/webapp/modules/core/scripts/preferences.js](main/webapp/modules/core/scripts/preferences.js)
- [main/webapp/modules/core/scripts/project.js](main/webapp/modules/core/scripts/project.js)
- [main/webapp/modules/core/scripts/project/browsing-engine.js](main/webapp/modules/core/scripts/project/browsing-engine.js)
- [main/webapp/modules/core/scripts/project/edit-metadata-dialog.html](main/webapp/modules/core/scripts/project/edit-metadata-dialog.html)
- [main/webapp/modules/core/scripts/project/process-panel.js](main/webapp/modules/core/scripts/project/process-panel.js)
- [main/webapp/modules/core/scripts/project/progress-panel.html](main/webapp/modules/core/scripts/project/progress-panel.html)

</details>



This document describes OpenRefine's extension architecture, which allows modular addition of functionality through plugins. Extensions can add custom importers, exporters, commands, operations, reconciliation services, and client-side resources without modifying the core system using the Butterfly module framework, `MOD-INF` controllers, and `module.properties` metadata files.

For information about the overall build system architecture, see [Build System](#2.1). For details about application startup and server initialization, see [Application Entry Points](#2.3).

## Architecture Overview

OpenRefine's extension system is built on a modular Butterfly module architecture where extensions are separate Maven modules that integrate with the core system through well-defined registration points. Extensions are discovered and loaded at runtime using configuration parameters defined in `main/webapp/WEB-INF/modules.properties` [main/webapp/WEB-INF/modules.properties:1-8]() and individual extension metadata properties files such as `extensions/jython/module/MOD-INF/module.properties` [extensions/jython/module/MOD-INF/module.properties:1-4]().

```mermaid
graph TB
    subgraph "Core System"
        Core["MainModule"]
        Server["ServerModule"] 
        ButterflyFramework["ButterflyFramework"]
        RefineServlet["RefineServlet"]
        OperationRegistry["OperationRegistry"]
        ImportingManager["ImportingManager"]
        ClientSideResourceManager["ClientSideResourceManager"]
    end
    
    subgraph "Extensions"
        DatabaseExt["DatabaseExtension"]
        WikibaseExt["WikibaseExtension"] 
        JythonExt["JythonExtension"]
        PCAxisExt["PCAxisExtension"]
    end
    
    subgraph "Extension Integration Points"
        Commands["Commands"]
        Operations["Operations"]
        Importers["ImportersAndExporters"]
        ClientResources["ClientResources"]
    end
    
    ButterflyFramework --> DatabaseExt
    ButterflyFramework --> WikibaseExt
    ButterflyFramework --> JythonExt
    ButterflyFramework --> PCAxisExt
    
    DatabaseExt --> Commands
    WikibaseExt --> Operations
    JythonExt --> ClientResources
    PCAxisExt --> Importers
    
    Commands --> RefineServlet
    Operations --> OperationRegistry
    Importers --> ImportingManager
    ClientResources --> ClientSideResourceManager
    
    Core --> RefineServlet
    Core --> OperationRegistry
    Core --> ImportingManager
    Core --> ClientSideResourceManager
```

Sources: [main/webapp/WEB-INF/modules.properties:1-8](), [extensions/jython/module/MOD-INF/module.properties:1-4](), [main/webapp/modules/core/MOD-INF/controller.js:53-155]()

## Extension Discovery and Loading

Extensions are discovered through the Butterfly module configuration (`modules.properties`) and the `MOD-INF` directory structure. Each extension contains a `module.properties` specifying its name, description, and required modules, alongside a `controller.js` file that executes initialization logic and registers commands, operations, or language parsers during startup. For instance, the Jython extension initializes its Python path and registers its parser via `MetaParser.registerLanguageParser` in `extensions/jython/module/MOD-INF/controller.js` [extensions/jython/module/MOD-INF/controller.js:34-52]().

```mermaid
graph TD
    ModulesProps["modules.properties"] --> ExtensionDiscovery["ExtensionDiscovery"]
    
    ExtensionDiscovery --> ModInfScan["MODInfDirectoryScan"]
    
    ModInfScan --> ModuleProps["module.properties"]
    ModuleProps --> ControllerJS["controllerJSExecution"]
    
    ControllerJS --> RegisterCommands["registerCommands"]
    ControllerJS --> RegisterOperations["registerOperations"] 
    ControllerJS --> RegisterImporting["registerImporting"]
    ControllerJS --> RegisterLanguageParser["MetaParser.registerLanguageParser"]
    
    RegisterCommands --> RefineServletRegistry["RefineServlet.registerCommand"]
    RegisterOperations --> OperationRegistryReg["OperationRegistry.registerOperation"]
    RegisterImporting --> ImportingManagerReg["ImportingManager.registerFormat"]
    RegisterLanguageParser --> JythonEvaluable["JythonEvaluable.createParser"]
```

Sources: [main/webapp/WEB-INF/modules.properties:1-8](), [extensions/jython/module/MOD-INF/module.properties:1-4](), [extensions/jython/module/MOD-INF/controller.js:34-52](), [main/webapp/modules/core/MOD-INF/controller.js:53-105]()

## Maven Dependency Structure

Extensions are structured as separate Maven modules with `provided` scope dependencies on the core system, ensuring they can access core APIs without creating circular dependencies. Runtime dependencies are copied to `MOD-INF/lib` during build execution.

```mermaid
graph TB
    RootPOM["RootPomXml"]
    --> ExtensionsPOM["ExtensionsPomXml"]
    
    ExtensionsPOM --> DatabaseModule["DatabaseModule"]
    ExtensionsPOM --> WikibaseModule["WikibaseModule"]  
    ExtensionsPOM --> JythonModule["JythonModule"]
    ExtensionsPOM --> PCAxisModule["PCAxisModule"]
    
    DatabaseModule --> MainDependency1["MainProvidedDependency"]
    WikibaseModule --> MainDependency2["MainProvidedDependency"]
    JythonModule --> MainDependency3["MainProvidedDependency"]
    PCAxisModule --> MainDependency4["MainProvidedDependency"]
    
    MainDependency1 --> CoreAPIs["CoreAPIsAndClasses"]
    MainDependency2 --> CoreAPIs
    MainDependency3 --> CoreAPIs 
    MainDependency4 --> CoreAPIs
    
    DatabaseModule --> RuntimeDeps1["SqlDrivers"]
    JythonModule --> RuntimeDeps2["JythonStandalone"]
```

Sources: [extensions/jython/module/MOD-INF/module.properties:1-4](), [extensions/jython/module/MOD-INF/controller.js:34-52]()

## Extension Integration Points

Extensions integrate with the core system through four main registration mechanisms managed by core registries:

| Integration Point | Registry Class | Registration Method | Purpose |
|-------------------|----------------|-------------------|---------|
| Commands | `RefineServlet` [main/webapp/modules/core/MOD-INF/controller.js:54]() | `registerCommand()` [main/webapp/modules/core/MOD-INF/controller.js:56]() | HTTP endpoint handlers |
| Operations | `OperationRegistry` | `registerOperation()` | Data transformation operations |  
| Importers/Exporters | `ImportingManager` | `registerFormat()` | File format support |
| Client Resources | `ClientSideResourceManager` [main/webapp/modules/core/MOD-INF/controller.js:36]() | Resource discovery | JavaScript/CSS assets |

### Command Registration

Commands handle HTTP requests and are registered with the `RefineServlet`:

```javascript
// Example from controller.js
var RS = Packages.com.google.refine.RefineServlet;
RS.registerCommand(module, "get-version", new Packages.com.google.refine.commands.GetVersionCommand());
```

### Operation Registration  

Operations perform data transformations and are registered with the `OperationRegistry`.

### Importer Registration

File format importers are registered with the `ImportingManager`.

Sources: [main/webapp/modules/core/MOD-INF/controller.js:36-105]()

## Extension Module Structure

Each extension follows a standardized directory structure containing `MOD-INF/module.properties` [extensions/jython/module/MOD-INF/module.properties:1-4](), `MOD-INF/controller.js` [extensions/jython/module/MOD-INF/controller.js:34-52](), and library paths:

```
extension-name/
├── pom.xml                    # Maven configuration
├── module/
│   └── MOD-INF/
│       ├── module.properties  # Extension properties (name, requires)
│       ├── controller.js      # Extension registration logic
│       └── lib/              # Runtime dependencies
├── src/                      # Java source code  
└── tests/                    # Test files
```

Sources: [extensions/jython/module/MOD-INF/module.properties:1-4](), [extensions/jython/module/MOD-INF/controller.js:34-52]()

## Available Extensions

OpenRefine includes several built-in extensions configured via Butterfly modules:

| Extension | Artifact ID | Description | Key Dependencies |
|-----------|-------------|-------------|-----------------|
| Database | `database` | SQL database connectivity | PostgreSQL, MySQL, MariaDB, SQLite drivers |
| Wikibase | `wikibase` | Wikidata integration and reconciliation | Wikidata Toolkit |  
| Jython | `jython` | Python expression language support [extensions/jython/module/MOD-INF/controller.js:46-51]() | `jython-standalone:2.7.4` [extensions/jython/module/MOD-INF/controller.js:35]() |
| PC-Axis | `pc-axis` | PC-Axis statistical format support | PC-Axis parser |

Sources: [extensions/jython/module/MOD-INF/module.properties:1-4](), [extensions/jython/module/MOD-INF/controller.js:34-52]()

---

# Page: Application Entry Points

# Application Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/database/tests/log4j-test.properties](extensions/database/tests/log4j-test.properties)
- [extensions/jython/tests/src/tests.log4j.properties](extensions/jython/tests/src/tests.log4j.properties)
- [extensions/wikibase/tests/src/tests.log4j.properties](extensions/wikibase/tests/src/tests.log4j.properties)
- [main/src/com/google/refine/commands/GetVersionCommand.java](main/src/com/google/refine/commands/GetVersionCommand.java)
- [main/tests/server/src/tests.log4j.properties](main/tests/server/src/tests.log4j.properties)
- [refine](refine)
- [refine.bat](refine.bat)
- [refine.ini](refine.ini)
- [server/IDEs/eclipse/Refine with extensions.launch](server/IDEs/eclipse/Refine with extensions.launch)
- [server/src/com/google/refine/Refine.java](server/src/com/google/refine/Refine.java)
- [server/src/com/google/util/logging/IndentingLayout.java](server/src/com/google/util/logging/IndentingLayout.java)
- [server/src/log4j2.properties](server/src/log4j2.properties)

</details>



This document details OpenRefine's primary application entry points, including the shell scripts (`refine` and `refine.bat`), configuration handling (`refine.ini`), the Java entry class (`com.google.refine.Refine`), Jetty web server initialization, workspace/data directory resolution, and logging configurations.

For information about the build system that compiles these entry points, see [Build System](#2.1). For details about the extension loading mechanism, see [Extension System](#2.2).

## Overview

OpenRefine provides multiple entry points to accommodate different operating systems and execution contexts. The startup sequence follows a structured lifecycle: shell scripts validate environments and parse options from `refine.ini`, execute the JVM with specified memory heaps and system properties, and invoke `com.google.refine.Refine.main(String[] args)` to launch the embedded Jetty container.

Sources: [refine:1-206](), [refine.bat:1-202](), [server/src/com/google/refine/Refine.java:77-121]()

## Application Startup Flow

The following diagram illustrates the complete execution pipeline from user script invocation down to the running server instance and browser client integration.

Title: "Application Startup Sequence"
```mermaid
flowchart TD
    User["User invokes ./refine or refine.bat"] --> Script["Shell Script refine / refine.bat"]
    Script --> Config["Load refine.ini configuration"]
    Config --> Args["Parse command line arguments"]
    Args --> Action{"Action type?"}
    
    Action -->|"run (default)"| Java["Execute java -cp CLASSPATH com.google.refine.Refine"]
    Action -->|"build"| Maven["Execute Maven build"]
    Action -->|"test"| TestSuite["Run test suites"]
    Action -->|"clean"| Clean["Clean build artifacts"]
    
    Java --> RefineMain["Refine.main() method"]
    RefineMain --> ServerInit["RefineServer initialization"]
    ServerInit --> JettyConfig["Configure Jetty HTTP server"]
    JettyConfig --> WebApp["Setup WebAppContext"]
    WebApp --> ServerStart["server.start()"]
    ServerStart --> BrowserLaunch["RefineClient.openBrowser()"]
    BrowserLaunch --> Running["Application running on localhost:3333"]
```

Sources: [refine:1-206](), [refine.bat:1-202](), [server/src/com/google/refine/Refine.java:77-162]()

## Shell Script Entry Points and Configuration

### Unix Shell Script (`refine`)

The `refine` bash script serves as the primary orchestration interface on Unix-like environments. It defines actions such as `run`, `build`, `clean`, `test`, `e2e_tests`, and `lint` [refine:45-60](). It loads environment parameters via `load_configs()` [refine:69-77](), verifies downloaders and runtime health (`check_running`) [refine:94-141](), and constructs the Java classpath before executing `com.google.refine.Refine`.

Sources: [refine:1-206]()

### Windows Batch Script (`refine.bat`)

The Windows batch script performs equivalent initialization tasks for Windows environments. It reads configuration defaults from `refine.ini` using line-by-line parsing [refine:84-92](), parses options into Java system property flags (`OPTS`) [refine:96-184](), validates `JAVA_HOME` [refine:114-125](), sets heap bounds (`REFINE_MEMORY`, `REFINE_MIN_MEMORY`) [refine:134-141](), and executes `java.exe` [refine:1-202]().

Sources: [refine.bat:1-202]()

### Configuration File (`refine.ini`)

The `refine.ini` file provides default settings read by both shell scripts. It sets memory thresholds, network bindings, and developer options:
- `REFINE_MEMORY`: Maximum JVM heap allocation (default: `1400M`) [refine.ini:17]()
- `REFINE_MIN_MEMORY`: Minimum JVM heap size (default: `1400M`) [refine.ini:20]()
- `REFINE_PORT`: HTTP listening port [refine.ini:9]()
- `REFINE_INTERFACE`: Network interface binding [refine.ini:10]()
- `REFINE_HOST`: Expected host header value [refine.ini:11]()

Sources: [refine.ini:1-37]()

Title: "Script Configuration and Execution Flow"
```mermaid
flowchart TD
    Start["refine or refine.bat"] --> ReadIni["Read refine.ini"]
    ReadIni --> ParseCli["Parse CLI Arguments"]
    ParseCli --> SetProps["Build JVM System Properties (-Drefine.*)"]
    SetProps --> Exec["java com.google.refine.Refine"]
```

Sources: [refine:69-77](), [refine.bat:84-92](), [server/src/com/google/refine/Refine.java:104-115]()

## Java Main Class (`Refine.java`)

The `com.google.refine.Refine` class [server/src/com/google/refine/Refine.java:77-162]() contains the application's entry point (`main`) [server/src/com/google/refine/Refine.java:89-121]() and initializes the embedded web server via the inner/associated `RefineServer` class [server/src/com/google/refine/Refine.java:125-160]().

### Class Structure

Title: "Refine Java Architecture"
```mermaid
classDiagram
    class Refine {
        -static int port
        -static String host  
        -static String iface
        +static main(String[] args)
        +init(String[] args)
    }
    
    class RefineServer {
        -ThreadPoolExecutor threadPool
        +init(String iface, int port, String host, String socket)
        -static configure(WebAppContext context)
    }
    
    class RefineClient {
        -URI uri
        +init(String host, int port, String contextPath)
        -openBrowser()
    }
    
    class ShutdownSignalHandler {
        -Server _server
        +run()
    }
    
    Refine --> RefineServer : creates
    Refine --> RefineClient : creates
    Refine --> ShutdownSignalHandler : registers
    RefineServer --|> Server : extends Jetty Server
    ShutdownSignalHandler ..|> Runnable : implements
```

Sources: [server/src/com/google/refine/Refine.java:77-162]()

### Main Method and Initialization Sequence

The `main()` method configures system properties for logging and macOS windowing integrations, retrieves log levels via `Configurations.get("refine.verbosity")`, configures network parameters (`refine.port`, `refine.interface`, `refine.host`), and invokes `init()` [server/src/com/google/refine/Refine.java:89-121](). 

The `init()` method instantiates `RefineServer`, starts the Jetty container, launches `RefineClient` to open the web browser (unless running headless or on a Unix domain socket), adds a JVM shutdown hook (`ShutdownSignalHandler`), and calls `server.join()` [server/src/com/google/refine/Refine.java:123-161]().

Sources: [server/src/com/google/refine/Refine.java:89-161]()

## Logging System

OpenRefine utilizes Log4j 2 configured via `server/src/log4j2.properties` [server/src/log4j2.properties:1-41]() alongside a custom log layout plugin `com.google.util.logging.IndentingLayout` [server/src/com/google/util/logging/IndentingLayout.java:53-144](). 

`IndentingLayout` formats log events and dynamically adjusts indentation when log messages begin with tracking indicators like `> method()` and `< method()` [server/src/com/google/util/logging/IndentingLayout.java:48-86](). The configuration defines specific loggers and verbosity levels for modules such as `butterfly` [server/src/log4j2.properties:16-17](), `refine` [server/src/log4j2.properties:19-20](), `FileProjectManager` [server/src/log4j2.properties:22-23](), and `org.eclipse.jetty` [server/src/log4j2.properties:31-32]().

Sources: [server/src/log4j2.properties:1-41](), [server/src/com/google/util/logging/IndentingLayout.java:53-144]()

## Workspace Directory Resolution

Data persistence and project storage rely on workspace directory resolution. The application determines the data directory path using OS-specific paths (e.g., `AppData` on Windows, `Library/Application Support` on macOS, and `XDG_DATA_HOME` or `.local/share` on Linux/Unix), while supporting legacy folder migration (such as `Google Refine` or `Gridworks`) [server/src/com/google/refine/Refine.java:347-458]().

Sources: [server/src/com/google/refine.Refine.java:347-458]()

## Browser Integration and Security

OpenRefine launches the local UI via `RefineClient` using Java's `Desktop.browse()` API or platform fallback commands (`open`, `xdg-open`, `rundll32`) [server/src/com/google/refine/Refine.java:488-538](). When binding to explicit interfaces or hostnames, `ValidateHostHandler` ensures HTTP `Host` header validity to protect against DNS rebinding vulnerabilities [server/src/com/google/refine/ValidateHostHandler.java:45-101]().

Sources: [server/src/com/google/refine/Refine.java:488-538](), [server/src/com/google/refine/ValidateHostHandler.java:45-101]()

---

# Page: Core Backend Library (modules/core)

# Core Backend Library (modules/core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/src/com/google/refine/commands/history/GetHistoryCommand.java](main/src/com/google/refine/commands/history/GetHistoryCommand.java)
- [main/src/com/google/refine/commands/history/GetProcessesCommand.java](main/src/com/google/refine/commands/history/GetProcessesCommand.java)
- [main/src/com/google/refine/commands/project/GetModelsCommand.java](main/src/com/google/refine/commands/project/GetModelsCommand.java)
- [main/src/com/google/refine/commands/project/GetProjectMetadataCommand.java](main/src/com/google/refine/commands/project/GetProjectMetadataCommand.java)
- [main/src/com/google/refine/commands/row/GetRowsCommand.java](main/src/com/google/refine/commands/row/GetRowsCommand.java)
- [main/tests/cypress/cypress/e2e/project/grid/viewpanel-header/pagination.cy.js](main/tests/cypress/cypress/e2e/project/grid/viewpanel-header/pagination.cy.js)
- [main/tests/data/movies.7z](main/tests/data/movies.7z)
- [main/tests/data/movies.tar.gz](main/tests/data/movies.tar.gz)
- [main/tests/data/persons.csv.Z](main/tests/data/persons.csv.Z)
- [main/tests/data/persons.csv.lzma](main/tests/data/persons.csv.lzma)
- [main/tests/data/persons.csv.xz](main/tests/data/persons.csv.xz)
- [main/tests/data/persons.csv.zst](main/tests/data/persons.csv.zst)
- [main/tests/server/src/com/google/refine/commands/row/GetRowsCommandTest.java](main/tests/server/src/com/google/refine/commands/row/GetRowsCommandTest.java)
- [main/tests/server/src/com/google/refine/importing/ImportingUtilitiesTests.java](main/tests/server/src/com/google/refine/importing/ImportingUtilitiesTests.java)
- [main/webapp/modules/core/scripts/dialogs/http-headers-dialog.html](main/webapp/modules/core/scripts/dialogs/http-headers-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/http-headers-dialog.js](main/webapp/modules/core/scripts/dialogs/http-headers-dialog.js)
- [modules/core/pom.xml](modules/core/pom.xml)
- [modules/core/src/main/java/com/google/refine/RefineServlet.java](modules/core/src/main/java/com/google/refine/RefineServlet.java)
- [modules/core/src/main/java/com/google/refine/commands/Command.java](modules/core/src/main/java/com/google/refine/commands/Command.java)
- [modules/core/src/main/java/com/google/refine/importing/DefaultImportingController.java](modules/core/src/main/java/com/google/refine/importing/DefaultImportingController.java)
- [modules/core/src/main/java/com/google/refine/importing/ImportingUtilities.java](modules/core/src/main/java/com/google/refine/importing/ImportingUtilities.java)
- [modules/core/src/main/java/com/google/refine/io/FileProjectManager.java](modules/core/src/main/java/com/google/refine/io/FileProjectManager.java)
- [modules/grel/pom.xml](modules/grel/pom.xml)

</details>



The `modules/core` Maven module forms the backbone of OpenRefine's Java backend architecture. It establishes the core data structures, project management infrastructure, asynchronous process queues, history/undo-redo mechanisms, file persistence formats, and the extensible `Command` routing framework.

```
Sources: [modules/core/pom.xml:1-54]()
```

---

## 1. Servlet Architecture and the Command Framework

OpenRefine handles web client interactions via a custom servlet routing architecture centered around `RefineServlet` and the abstract `Command` class. Rather than relying on a traditional heavy MVC web framework, incoming HTTP requests are intercepted by `RefineServlet`, which delegates execution to registered `Command` implementations based on URL path matching.

The abstract base class `com.google.refine.commands.Command` defines standard HTTP method handlers (`doGet`, `doPost`, `doPut`, `doDelete`) which throw `UnsupportedOperationException` by default [modules/core/src/main/java/com/google/refine/commands/Command.java:78-106](). Subclasses override the relevant methods to implement specific backend behaviors (e.g., `GetRowsCommand` [main/src/com/google/refine/commands/row/GetRowsCommand.java:74-79]() or `GetModelsCommand` [main/src/com/google/refine/commands/project/GetModelsCommand.java:58-68]()).

```mermaid
graph TD
    Client["HTTP Client (Browser JS)"] -->|"POST /command/core/get-rows"| RefineServlet["RefineServlet"]
    RefineServlet -->|"Route Resolution"| GetRowsCommand["GetRowsCommand.doPost()"]
    GetRowsCommand -->|"Extract Engine Config"| EngineConfig["EngineConfig"]
    EngineConfig -->|"Initialize"| Engine["Engine"]
    Engine -->|"Query Rows"| Project["Project"]
    Project -->|"Return Rows/Metadata"| GetRowsCommand
    GetRowsCommand -->|"JSON Response"| Client
```
*Figure 1: Request processing and command dispatch workflow bridging HTTP routing to core execution classes.*

```
Sources: [modules/core/src/main/java/com/google/refine/commands/Command.java:64-114](), [main/src/com/google/refine/commands/row/GetRowsCommand.java:74-179](), [main/src/com/google/refine/commands/project/GetModelsCommand.java:58-100]()
```

---

## 2. Core Data Model (`Project`, `Row`, `Cell`, `ColumnModel`)

The in-memory data representation of a dataset in OpenRefine is structured around the `Project` class, which aggregates tabular data, metadata, and structural definitions:

- **`Project`**: Represents an active workspace table, containing a list of `Row` objects, a `ColumnModel`, a `RecordModel`, and maps for `overlayModels`.
- **`Row`**: Represents a single horizontal entry in the data grid, containing a list of `Cell` objects, alongside boolean flags for `starred` and `flagged` status.
- **`Cell`**: Contains a single scalar value (`v`) and an optional reference to a reconciliation configuration (`recon`).
- **`ColumnModel`**: Manages column metadata, ordering, unique identifiers (`cellIndex`), and the name-to-index mapping for columns.
- **`RecordModel`**: Groups rows into logical "records" based on multi-valued table structures and row grouping semantics.

```mermaid
graph TD
    Project["Project"] -->|"contains"| ColumnModel["ColumnModel"]
    Project -->|"contains"| RecordModel["RecordModel"]
    Project -->|"manages list of"| Row["Row"]
    Row -->|"contains array of"| Cell["Cell"]
    Cell -->|"holds value"| Value["Serializable v"]
    Cell -->|"optional metadata"| Recon["ReconConfig"]
```
*Figure 2: Hierarchical relationship of core data model entities within `modules/core`.*

```
Sources: [main/src/com/google/refine/commands/project/GetModelsCommand.java:58-100]()
```

---

## 3. Project Lifecycle and File-Based Persistence (`ProjectManager`)

Projects are managed centrally via the abstract `ProjectManager` singleton, with concrete file-system persistence implemented by `FileProjectManager`. 

`FileProjectManager` initializes workspace environments from a designated storage directory on disk [modules/core/src/main/java/com/google/refine/io/FileProjectManager.java:81-100](). It coordinates:
- **`workspace.json`**: Tracks global workspace metadata, global preferences (`PreferenceStore`), project summaries, and active tags.
- **Project Directories**: Each project is stored in a dedicated `<project-id>.project/` directory containing metadata (`project.json`) and compressed data blocks [modules/core/src/main/java/com/google/refine/io/FileProjectManager.java:70-134]().
- **Archive Import/Export**: Handles packaging, unpacking, and validation of project archives (`.tar`, `.tar.gz`, `.zip`), including security checks against path traversal exploits (e.g., Zip Slip protections) [modules/core/src/main/java/com/google/refine/io/FileProjectManager.java:135-180]().

```
Sources: [modules/core/src/main/java/com/google/refine/io/FileProjectManager.java:68-180]()
```

---

## 4. History, Undo-Redo, and Process Queues

Mutations to a `Project` are non-destructive and tracked through an undo-redo history framework:
- **`HistoryEntry`**: Encapsulates a specific transformation or operation applied to a project, storing the operation description, changes made, and pointers for reverting state.
- **`HistoryEntryManager`**: Manages the persistence and transactional history stack for projects.
- **Asynchronous Process Queue (`Process`, `ProcessManager`)**: Long-running transformations, imports, and batch operations implement the `Process` interface. They are enqueued in the project's background process queue, allowing clients to poll execution status asynchronously via commands like `GetProcessesCommand`.

```
Sources: [main/src/com/google/refine/commands/Command.java:53-62]()
```

---

# Page: HTTP Command API

# HTTP Command API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/src/com/google/refine/commands/GetPreferenceCommand.java](main/src/com/google/refine/commands/GetPreferenceCommand.java)
- [main/src/com/google/refine/commands/HttpHeadersSupport.java](main/src/com/google/refine/commands/HttpHeadersSupport.java)
- [main/src/com/google/refine/commands/cell/JoinMultiValueCellsCommand.java](main/src/com/google/refine/commands/cell/JoinMultiValueCellsCommand.java)
- [main/src/com/google/refine/commands/cell/KeyValueColumnizeCommand.java](main/src/com/google/refine/commands/cell/KeyValueColumnizeCommand.java)
- [main/src/com/google/refine/commands/cell/SplitMultiValueCellsCommand.java](main/src/com/google/refine/commands/cell/SplitMultiValueCellsCommand.java)
- [main/src/com/google/refine/commands/cell/TextTransformCommand.java](main/src/com/google/refine/commands/cell/TextTransformCommand.java)
- [main/src/com/google/refine/commands/cell/TransposeColumnsIntoRowsCommand.java](main/src/com/google/refine/commands/cell/TransposeColumnsIntoRowsCommand.java)
- [main/src/com/google/refine/commands/cell/TransposeRowsIntoColumnsCommand.java](main/src/com/google/refine/commands/cell/TransposeRowsIntoColumnsCommand.java)
- [main/src/com/google/refine/commands/column/AddColumnByFetchingURLsCommand.java](main/src/com/google/refine/commands/column/AddColumnByFetchingURLsCommand.java)
- [main/src/com/google/refine/commands/column/GetColumnsInfoCommand.java](main/src/com/google/refine/commands/column/GetColumnsInfoCommand.java)
- [main/src/com/google/refine/commands/column/MoveColumnCommand.java](main/src/com/google/refine/commands/column/MoveColumnCommand.java)
- [main/src/com/google/refine/commands/column/RemoveColumnCommand.java](main/src/com/google/refine/commands/column/RemoveColumnCommand.java)
- [main/src/com/google/refine/commands/column/RenameColumnCommand.java](main/src/com/google/refine/commands/column/RenameColumnCommand.java)
- [main/src/com/google/refine/commands/history/GetOperationsCommand.java](main/src/com/google/refine/commands/history/GetOperationsCommand.java)
- [main/src/com/google/refine/commands/importing/GetImportingConfigurationCommand.java](main/src/com/google/refine/commands/importing/GetImportingConfigurationCommand.java)
- [main/src/com/google/refine/commands/lang/GetLanguagesCommand.java](main/src/com/google/refine/commands/lang/GetLanguagesCommand.java)
- [main/src/com/google/refine/commands/project/DeleteProjectCommand.java](main/src/com/google/refine/commands/project/DeleteProjectCommand.java)
- [main/src/com/google/refine/commands/project/RenameProjectCommand.java](main/src/com/google/refine/commands/project/RenameProjectCommand.java)
- [main/src/com/google/refine/commands/project/SetProjectMetadataCommand.java](main/src/com/google/refine/commands/project/SetProjectMetadataCommand.java)
- [main/src/com/google/refine/commands/project/SetProjectTagsCommand.java](main/src/com/google/refine/commands/project/SetProjectTagsCommand.java)
- [main/src/com/google/refine/commands/recon/GuessTypesOfColumnCommand.java](main/src/com/google/refine/commands/recon/GuessTypesOfColumnCommand.java)
- [main/src/com/google/refine/commands/row/AddRowsCommand.java](main/src/com/google/refine/commands/row/AddRowsCommand.java)
- [main/src/com/google/refine/commands/workspace/GetAllProjectTagsCommand.java](main/src/com/google/refine/commands/workspace/GetAllProjectTagsCommand.java)
- [main/tests/server/src/com/google/refine/commands/OpenWorkspaceDirCommandTests.java](main/tests/server/src/com/google/refine/commands/OpenWorkspaceDirCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/cell/JoinMultiValueCellsCommandTests.java](main/tests/server/src/com/google/refine/commands/cell/JoinMultiValueCellsCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/column/RenameColumnCommandTests.java](main/tests/server/src/com/google/refine/commands/column/RenameColumnCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/project/RenameProjectCommandTests.java](main/tests/server/src/com/google/refine/commands/project/RenameProjectCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/project/SetProjectMetadataCommandTests.java](main/tests/server/src/com/google/refine/commands/project/SetProjectMetadataCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/project/SetProjectTagsCommandTests.java](main/tests/server/src/com/google/refine/commands/project/SetProjectTagsCommandTests.java)

</details>



## Purpose and Scope

This wiki page covers the **HTTP Command API** (Section 2.5) of OpenRefine. It serves as a technical catalog and architectural guide for the command endpoints routed under `command/core/*`. These endpoints manage project lifecycles, row and column manipulations, cell transformations, data browsing/engines, history and undo-redo stacks, reconciliation services, expression evaluations, preferences, and internationalization, along with robust Cross-Site Request Forgery (CSRF) protection handling.

---

## Command Routing and Execution Architecture

OpenRefine handles client requests via a centralized servlet framework built on top of the Butterfly module system and Jetty server initialization. Incoming HTTP requests matching `/command/*` are intercepted and dispatched to specific `Command` subclasses. 

```mermaid
graph TD
    Client["Client Browser / UI"] -->|"HTTP GET/POST /command/core/..."| Jetty["Jetty Server / RefineServlet"]
    Jetty -->|"Dispatcher"| Butterfly["Butterfly Module Controller"]
    Butterfly -->|"Route to Command"| Cmd["com.google.refine.commands.Command"]
    Cmd -->|"CSRF Verification"| CSRF{"Valid Token?"}
    CSRF -->|No| CSRFErr["respondCSRFError()"]
    CSRF -->|Yes| Exec["Execute doGet / doPost"]
    Exec -->|"ProjectManager / Model"| Model["Project / Row / Column / Cell"]
    Exec -->|"JSON Response"| Client
```
Sources: `main/src/com/google/refine/commands/project/SetProjectMetadataCommand.java:43-73]`, `main/src/com/google/refine/commands/column/RenameColumnCommand.java:89-122]()`

---

## CSRF Handling and Security

State-changing operations (typically HTTP `POST` requests) require a valid CSRF token to protect against cross-site request forgery attacks. The base `Command` class provides built-in validation methods:

- `hasValidCSRFToken(HttpServletRequest request)`: Checks the `csrf_token` request parameter against the session's active token.
- `respondCSRFServiceError(HttpServletResponse response)` or `respondCSRFError(HttpServletResponse response)`: Outputs a standard JSON error response indicating CSRF verification failure.

```mermaid
sequenceDiagram
    participant UI as Client UI
    participant SUT as Command (e.g., RenameColumnCommand)
    participant Base as com.google.refine.commands.Command

    UI->>SUT: POST /command/core/rename-column (csrf_token=XYZ)
    SUT->>Base: hasValidCSRFToken(request)
    alt Token Invalid / Missing
        Base-->>SUT: false
        SUT-->>UI: 403 Forbidden / JSON CSRF Error
    else Token Valid
        Base-->>SUT: true
        SUT->>SUT: Process Operation & Update Project
        SUT-->>UI: {"code":"ok"}
    end
```
Sources: `main/tests/server/src/com/google/refine/commands/column/RenameColumnCommandTests.java:109-122]`, `main/src/com/google/refine/commands/project/SetProjectMetadataCommand.java:44-49]()`

---

## Catalog of Core Command Endpoints (`command/core/*`)

The command endpoints are organized by functional domain within `modules/core`. Below is a comprehensive catalog of the command categories, their key classes, parameters, and behaviors.

### 1. Project Management Commands
Manage project instances, creation metadata, tags, and project deletion.
- **`create-project-from-upload` / `create-project-with-importing-controller`**: Handled via the importing framework pipelines.
- **`get-project-metadata` / `set-project-metadata`**:
  - *Class*: `com.google.refine.commands.project.SetProjectMetadataCommand` [main/src/com/google/refine/commands/project/SetProjectMetadataCommand.java:41-73]()
  - *Parameters*: `project` (ID), `name` (metadata field name, e.g. `subject`), `value` (string value).
  - *Behavior*: Updates project metadata fields or custom user metadata and persists them via `ProjectManager.singleton.saveMetadata()`.
- **`set-project-tags`**:
  - *Class*: `com.google.refine.commands.project.SetProjectTagsCommand` [main/src/com/google/refine/commands/project/SetProjectTagsCommand.java:40-77]()
  - *Parameters*: `project`, `old` (comma-separated old tags), `new` (space or comma-separated new tags).
  - *Behavior*: Updates tag mappings across the workspace and sets project metadata tags.
- **`delete-project`**: Removes a project from the workspace directory and unloads it from memory.

Sources: `main/src/com/google/refine/commands/project/SetProjectMetadataCommand.java:41-73]`, `main/src/com/google/refine/commands/project/SetProjectTagsCommand.java:40-77]`, `main/tests/server/src/com/google/refine/commands/project/SetProjectMetadataCommandTests.java:69-147]()`

### 2. Row Commands
Operations affecting row groupings, flags, and structural row insertions.
- **`add-rows`**: Inserts blank or modified rows into a project.
- **`flag-rows` / `star-rows`**: Toggles star or flag status on specified rows using an engine configuration filter.

Sources: `main/src/com/google/refine/commands/row/AddRowsCommand.java`()

### 3. Column Commands
Commands for structural column transformations, renaming, and moving.
- **`rename-column`**:
  - *Class*: `com.google.refine.commands.column.RenameColumnCommand`
  - *Parameters*: `project`, `oldColumnName`, `newColumnName`, optional `engine` config.
  - *Behavior*: Renames a column and updates any dependent JSON engine configurations referencing the old column name.
- **`remove-column`**: Deletes a column from the project schema.
- **`move-column`**: Changes the display and storage index of a column.
- **`add-column-by-fetching-urls`**:
  - *Class*: `com.google.refine.commands.column.AddColumnByFetchingURLsCommand` [main/src/com/google/refine/commands/column/AddColumnByFetchingURLsCommand.java:51-78]()
  - *Parameters*: `baseColumnName`, `urlExpression`, `newColumnName`, `columnInsertIndex`, `delay`, `onError`, `cacheResponses`, `httpHeaders`.
  - *Behavior*: Creates a column addition operation that fetches external HTTP endpoints asynchronously with rate limiting and header injection.

Sources: `main/src/com/google/refine/commands/column/AddColumnByFetchingURLsCommand.java:51-78]`, `main/tests/server/src/com/google/refine/commands/column/RenameColumnCommandTests.java:25-156]()`

### 4. Cell Commands
Transformations acting at individual cell or multi-value levels.
- **`text-transform`**: Applies GREL or Jython/Clojure expressions across cells matching engine filters.
- **`split-multi-value-cells`**:
  - *Class*: `com.google.refine.commands.cell.SplitMultiValueCellsCommand` [main/src/com/google/refine/commands/cell/SplitMultiValueCellsCommand.java:52-95]()
  - *Parameters*: `columnName`, `keyColumnName`, `separator`, `mode` (`separator` or `lengths`), `regex`, `fieldLengths` (JSON array).
  - *Behavior*: Splits delimited text or fixed-width string lengths into multiple rows.
- **`transpose-columns-into-rows`**:
  - *Class*: `com.google.refine.commands.cell.TransposeColumnsIntoRowsCommand` [main/src/com/google/refine/commands/cell/TransposeColumnsIntoRowsCommand.java:49-93]()
  - *Parameters*: `startColumnName`, `columnCount`, `ignoreBlankCells`, `fillDown`, `combinedColumnName`, `keyColumnName`, `valueColumnName`.
  - *Behavior*: Transposes wide column ranges into vertical row structures.

Sources: `main/src/com/google/refine/commands/cell/SplitMultiValueCellsCommand.java:52-95]`, `main/src/com/google/refine/commands/cell/TransposeColumnsIntoRowsCommand.java:49-93]()`

### 5. Browsing and Faceting Commands
- **`get-rows`**: Evaluates active `EngineConfig` and faceted criteria, returning paginated rows, records, and facet state metrics.

Sources: `main/tests/server/src/com/google/refine/commands/column/RenameColumnCommandTests.java:27-54]()`

### 6. History and Undo/Redo Commands
- **`get-operations` / `get-history`**: Retrieves the list of applied operations and undo/redo history trees.
- **`undo-redo`**: Rolls back or re-applies project changes to a specific history entry.

Sources: `main/src/com/google/refine/commands/history/GetOperationsCommand.java`()

### 7. Reconciliation Commands
- **`guess-types-of-column`**:
  - *Class*: `com.google.refine.commands.recon.GuessTypesOfColumnCommand` [main/src/com/google/refine/commands/recon/GuessTypesOfColumnCommand.java:70-120]()
  - *Parameters*: `columnName`, `service` (Reconciliation service URL).
  - *Behavior*: Samples non-blank cell values from a column, queries the reconciliation service for entity types, and returns aggregated type frequencies (`TypesResponse`).

Sources: `main/src/com/google/refine/commands/recon/GuessTypesOfColumnCommand.java:70-120]()`

### 8. Expression Commands
- **`compute-expression`**: Evaluates a GREL expression against a specific row index for live preview dialogs.

Sources: `main/tests/server/src/com/google/refine/commands/column/RenameColumnCommandTests.java:19-21]()`

### 9. Preference and Language Commands
- **`get-preferences` / `set-preference`**: Manages global user preferences stored in the workspace.
- **`get-languages`**:
  - *Class*: `com.google.refine.commands.lang.GetLanguagesCommand` [main/src/com/google/refine/commands/lang/GetLanguagesCommand.java:54-107]()
  - *Parameters*: `module` (optional module name, defaults to `core`).
  - *Behavior*: Scans module translation files (`translation-*.json`) under `langs/` and returns available language codes and localized labels.
- **`load-language`**: Loads specific localization dictionary bundles for the UI.

Sources: `main/src/com/google/refine/commands/GetPreferenceCommand.java]`, `main/src/com/google/refine/commands/lang/GetLanguagesCommand.java:54-107]()`

---

## Summary of Code Entities & Mappings

| Natural Language / API Domain | Key Java Class / Route Entity | Source File |
|-------------------------------|-------------------------------|-------------|
| Project Metadata Update | `SetProjectMetadataCommand` | `main/src/com/google/refine/commands/project/SetProjectMetadataCommand.java` |
| Project Tags Management | `SetProjectTagsCommand` | `main/src/com/google/refine/commands/project/SetProjectTagsCommand.java` |
| Column Renaming | `RenameColumnCommand` | `main/src/com/google/refine/commands/column/RenameColumnCommand.java` |
| URL Fetching Addition | `AddColumnByFetchingURLsCommand` | `main/src/com/google/refine/commands/column/AddColumnByFetchingURLsCommand.java` |
| Multi-value Cell Splitting | `SplitMultiValueCellsCommand` | `main/src/com/google/refine/commands/cell/SplitMultiValueCellsCommand.java` |
| Column-to-Row Transpose | `TransposeColumnsIntoRowsCommand` | `main/src/com/google/refine/commands/cell/TransposeColumnsIntoRowsCommand.java` |
| Reconciliation Type Guessing | `GuessTypesOfColumnCommand` | `main/src/com/google/refine/commands/recon/GuessTypesOfColumnCommand.java` |
| Localization Discovery | `GetLanguagesCommand` | `main/src/com/google/refine/commands/lang/GetLanguagesCommand.java` |
| HTTP Headers Registry | `HttpHeadersSupport` | `main/src/com/google/refine/commands/HttpHeadersSupport.java` |

Sources: `main/src/com/google/refine/commands/project/SetProjectMetadataCommand.java:41-73]`, `main/src/com/google/refine/commands/column/AddColumnByFetchingURLsCommand.java:51-78]`, `main/src/com/google/refine/commands/lang/GetLanguagesCommand.java:54-107]`

---

# Page: Core Functionality

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



OpenRefine's core functionality centers around a comprehensive data processing pipeline that enables users to import, clean, transform, reconcile, facet, and export data from various sources and formats. This system provides the fundamental capabilities for data wrangling through a unified, project-based web interface and robust Java backend.

This page provides a high-level overview of the major data processing subsystems. For detailed technical information about specific aspects, refer to the child pages:
- [Data Import System](#3.1)
- [Data Cleaning and Transformation](#3.2)
- [Reconciliation](#3.3)
- [Faceted Browsing and Filtering](#3.4)
- [Data Export](#3.5)

---

## Data Processing Pipeline Overview

The core architecture coordinates data flow across ingestion, tabular storage, interactive transformation, faceting, and serialization. Commands received via the HTTP command API [main/webapp/modules/core/MOD-INF/controller.js:53-105]() trigger backend operations managed by `ProjectManager` and executed against active `Project` instances.

```mermaid
graph TD
    subgraph "Code Entity Space: Ingestion & Storage"
        IU["com.google.refine.importing.ImportingUtilities"] --> CP["com.google.refine.commands.project.CreateProjectCommand"]
        CP --> PM["com.google.refine.ProjectManager"]
        PM --> PR["com.google.refine.model.Project"]
    end

    subgraph "Code Entity Space: Processing & Filtering"
        PR --> ENG["com.google.refine.browsing.Engine"]
        ENG --> FAC["com.google.refine.browsing.facets.*"]
        FAC --> GREL["com.google.refine.grel.*"]
        GREL --> OPS["com.google.refine.operations.*"]
    end

    subgraph "Code Entity Space: Output"
        OPS --> HIST["com.google.refine.history.History"]
        HIST --> EXP["com.google.refine.commands.project.ExportRowsCommand"]
    end
```
**Core Processing Architecture and Code Mapping**

Sources: [main/webapp/modules/core/MOD-INF/controller.js:53-105](), [main/src/com/google/refine/ProjectManager.java]()

---

## 3.1 Data Import System

The data import pipeline supports raw file uploads, URL downloads, and clipboard text ingestion. It performs format detection, parses structured or tabular contents through specialized importers (such as CSV/TSV, Excel, ODS, JSON, XML, RDF, and wikitext), and instantiates new project workspaces. 

For complete details on format guessing, importing jobs, and configuration options, see [Data Import System](#3.1).

Sources: [main/webapp/modules/core/MOD-INF/controller.js:59-64](), [main/src/com/google/refine/importing/ImportingUtilities.java:104-1370]()

---

## 3.2 Data Cleaning and Transformation

OpenRefine executes modifications through undo-able operations stored in a change `History`. Text manipulation and cell transformations are primarily driven by General Refine Expression Language (GREL) expressions, supplemented by auxiliary language evaluators and clustering algorithms (such as fingerprinting, n-grams, and kNN distance metrics) designed to merge variant values.

For detailed documentation on operations, recipes, GREL control functions, and clustering algorithms, see [Data Cleaning and Transformation](#3.2).

Sources: [main/webapp/modules/core/MOD-INF/controller.js:81-105](), [main/src/com/google/refine/history/History.java]()

---

## 3.3 Reconciliation

The reconciliation subsystem allows users to match local tabular cell values against external structured knowledge bases (such as Wikidata) using `StandardReconConfig`. It handles candidate matching, user judgments, property data extension, and service panel integration.

For detailed coverage of reconciliation configurations, operations, and extension APIs, see [Reconciliation](#3.3).

Sources: [main/webapp/modules/core/MOD-INF/controller.js:96-105]()

---

## 3.4 Faceted Browsing and Filtering

Data exploration relies on the `Engine` and `EngineConfig` model, which coordinates server-side facets (including list facets, numeric/date ranges, text searches, and scatterplots) across row-based and record-based operational modes.

```mermaid
graph TD
    subgraph "Code Entity Space: Faceted Browsing"
        EC["com.google.refine.browsing.EngineConfig"] --> ENG["com.google.refine.browsing.Engine"]
        ENG --> RMODE["Row / Record Mode Evaluation"]
        ENG --> SFAC["com.google.refine.browsing.facets.ListFacet"]
        ENG --> RFAC["com.google.refine.browsing.facets.RangeFacet"]
        ENG --> TFAC["com.google.refine.browsing.facets.TextSearchFacet"]
        ENG --> SCAT["com.google.refine.browsing.facets.ScatterplotFacet"]
    end
```
**Faceted Browsing Engine Architecture**

For detailed documentation on facet implementations, query filters, and engine execution, see [Faceted Browsing and Filtering](#3.4).

Sources: [main/webapp/modules/core/scripts/project/browsing-engine.js:34-67](), [main/webapp/modules/core/MOD-INF/controller.js:85-92]()

---

## 3.5 Data Export

Once data cleaning and transformation are complete, projects can be serialized into various formats. Exporters handle CSV/TSV, Excel/ODS spreadsheets, HTML tables, custom templating formats, and SQL database statements via specialized builders, alongside complete project archive exports.

For comprehensive documentation on export handlers and commands like `ExportRowsCommand`, see [Data Export](#3.5).

Sources: [main/webapp/modules/core/MOD-INF/controller.js:67-68](), [main/src/com/google/refine/commands/project/ExportRowsCommand.java]()

---

# Page: Data Import System

# Data Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/src/com/google/refine/commands/importing/ImportingControllerCommand.java](main/src/com/google/refine/commands/importing/ImportingControllerCommand.java)
- [main/src/com/google/refine/commands/project/CreateProjectCommand.java](main/src/com/google/refine/commands/project/CreateProjectCommand.java)
- [main/src/com/google/refine/commands/project/ImportProjectCommand.java](main/src/com/google/refine/commands/project/ImportProjectCommand.java)
- [main/src/com/google/refine/exporters/OdsExporter.java](main/src/com/google/refine/exporters/OdsExporter.java)
- [main/src/com/google/refine/importers/ExcelImporter.java](main/src/com/google/refine/importers/ExcelImporter.java)
- [main/src/com/google/refine/importers/FixedWidthImporter.java](main/src/com/google/refine/importers/FixedWidthImporter.java)
- [main/src/com/google/refine/importers/JsonImporter.java](main/src/com/google/refine/importers/JsonImporter.java)
- [main/src/com/google/refine/importers/LineBasedImporter.java](main/src/com/google/refine/importers/LineBasedImporter.java)
- [main/src/com/google/refine/importers/OdsImporter.java](main/src/com/google/refine/importers/OdsImporter.java)
- [main/src/com/google/refine/importers/RdfJsonldTripleImporter.java](main/src/com/google/refine/importers/RdfJsonldTripleImporter.java)
- [main/src/com/google/refine/importers/RdfTripleImporter.java](main/src/com/google/refine/importers/RdfTripleImporter.java)
- [main/src/com/google/refine/importers/RdfXmlTripleImporter.java](main/src/com/google/refine/importers/RdfXmlTripleImporter.java)
- [main/src/com/google/refine/importers/SeparatorBasedImporter.java](main/src/com/google/refine/importers/SeparatorBasedImporter.java)
- [main/src/com/google/refine/importers/WikitextImporter.java](main/src/com/google/refine/importers/WikitextImporter.java)
- [main/src/com/google/refine/importers/XmlImporter.java](main/src/com/google/refine/importers/XmlImporter.java)
- [main/tests/data/NoData_NoSpreadsheet.ods](main/tests/data/NoData_NoSpreadsheet.ods)
- [main/tests/data/films.ods](main/tests/data/films.ods)
- [main/tests/data/movies.7z](main/tests/data/movies.7z)
- [main/tests/data/movies.tar.gz](main/tests/data/movies.tar.gz)
- [main/tests/data/persons.csv.Z](main/tests/data/persons.csv.Z)
- [main/tests/data/persons.csv.lzma](main/tests/data/persons.csv.lzma)
- [main/tests/data/persons.csv.xz](main/tests/data/persons.csv.xz)
- [main/tests/data/persons.csv.zst](main/tests/data/persons.csv.zst)
- [main/tests/data/unsupportedPPMD.zip](main/tests/data/unsupportedPPMD.zip)
- [main/tests/server/src/com/google/refine/exporters/OdsExporterTests.java](main/tests/server/src/com/google/refine/exporters/OdsExporterTests.java)
- [main/tests/server/src/com/google/refine/importers/JsonImporterTests.java](main/tests/server/src/com/google/refine/importers/JsonImporterTests.java)
- [main/tests/server/src/com/google/refine/importers/OdsImporterTests.java](main/tests/server/src/com/google/refine/importers/OdsImporterTests.java)
- [main/tests/server/src/com/google/refine/importers/RdfTripleImporterTests.java](main/tests/server/src/com/google/refine/importers/RdfTripleImporterTests.java)
- [main/tests/server/src/com/google/refine/importers/XmlImportUtilitiesTests.java](main/tests/server/src/com/google/refine/importers/XmlImportUtilitiesTests.java)
- [main/tests/server/src/com/google/refine/importers/XmlImporterTests.java](main/tests/server/src/com/google/refine/importers/XmlImporterTests.java)
- [main/tests/server/src/com/google/refine/importing/ImportingUtilitiesTests.java](main/tests/server/src/com/google/refine/importing/ImportingUtilitiesTests.java)
- [main/webapp/modules/core/scripts/index/parser-interfaces/excel-parser-ui.html](main/webapp/modules/core/scripts/index/parser-interfaces/excel-parser-ui.html)
- [main/webapp/modules/core/scripts/index/parser-interfaces/fixed-width-parser-ui.html](main/webapp/modules/core/scripts/index/parser-interfaces/fixed-width-parser-ui.html)
- [main/webapp/modules/core/scripts/index/parser-interfaces/json-parser-ui.html](main/webapp/modules/core/scripts/index/parser-interfaces/json-parser-ui.html)
- [main/webapp/modules/core/scripts/index/parser-interfaces/line-based-parser-ui.html](main/webapp/modules/core/scripts/index/parser-interfaces/line-based-parser-ui.html)
- [main/webapp/modules/core/scripts/index/parser-interfaces/separator-based-parser-ui.html](main/webapp/modules/core/scripts/index/parser-interfaces/separator-based-parser-ui.html)
- [main/webapp/modules/core/scripts/index/parser-interfaces/wikitext-parser-ui.html](main/webapp/modules/core/scripts/index/parser-interfaces/wikitext-parser-ui.html)
- [main/webapp/modules/core/scripts/index/parser-interfaces/wikitext-parser-ui.js](main/webapp/modules/core/scripts/index/parser-interfaces/wikitext-parser-ui.js)
- [main/webapp/modules/core/scripts/index/parser-interfaces/xml-parser-ui.html](main/webapp/modules/core/scripts/index/parser-interfaces/xml-parser-ui.html)
- [modules/core/src/main/java/com/google/refine/importing/DefaultImportingController.java](modules/core/src/main/java/com/google/refine/importing/DefaultImportingController.java)
- [modules/core/src/main/java/com/google/refine/importing/ImportingUtilities.java](modules/core/src/main/java/com/google/refine/importing/ImportingUtilities.java)
- [modules/core/src/main/java/com/google/refine/io/FileProjectManager.java](modules/core/src/main/java/com/google/refine/io/FileProjectManager.java)
- [modules/core/src/main/java/com/google/refine/util/ParsingUtilities.java](modules/core/src/main/java/com/google/refine/util/ParsingUtilities.java)
- [modules/core/src/test/java/com/google/refine/util/ParsingUtilitiesTests.java](modules/core/src/test/java/com/google/refine/util/ParsingUtilitiesTests.java)

</details>



The Data Import System handles the ingestion of various file formats into OpenRefine projects, providing format detection, parsing configuration, and data transformation during the import process. This system supports multiple file formats including separated values (CSV/TSV), Excel spreadsheets, ODS spreadsheets, JSON, XML, RDF, Wikitext, and other specialized formats.

For information about data transformation operations after import, see [Data Cleaning and Transformation](#3.2). For details about the project creation workflow, see [Project Management Interface](#4.2).

## System Architecture

The import system follows a modular architecture with format-specific importers, shared utilities, and corresponding UI components for configuration.

```mermaid
graph TB
    subgraph "Import Frontend"
        DefaultImportingController["DefaultImportingController"]
        SeparatorBasedParserUI["SeparatorBasedParserUI"]
        ExcelParserUI["ExcelParserUI"] 
        JsonParserUI["JsonParserUI"]
        XmlParserUI["XmlParserUI"]
        WikitextParserUI["WikitextParserUI"]
    end
    
    subgraph "Import Backend"
        ImportingUtilities["com.google.refine.importing.ImportingUtilities"]
        SeparatorBasedImporter["com.google.refine.importers.SeparatorBasedImporter"]
        ExcelImporter["com.google.refine.importers.ExcelImporter"]
        OdsImporter["com.google.refine.importers.OdsImporter"]
        JsonImporter["com.google.refine.importers.JsonImporter"] 
        XmlImporter["com.google.refine.importers.XmlImporter"]
        WikitextImporter["com.google.refine.importers.WikitextImporter"]
        FixedWidthImporter["com.google.refine.importers.FixedWidthImporter"]
        LineBasedImporter["com.google.refine.importers.LineBasedImporter"]
    end
    
    subgraph "Core Infrastructure"
        ImportingJob["com.google.refine.importing.ImportingJob"]
        ImportingManager["com.google.refine.importing.ImportingManager"]
        TabularImportingParserBase["com.google.refine.importers.TabularImportingParserBase"]
        TreeImportingParserBase["com.google.refine.importers.tree.TreeImportingParserBase"]
    end
    
    DefaultImportingController --> ImportingUtilities
    SeparatorBasedParserUI --> SeparatorBasedImporter
    ExcelParserUI --> ExcelImporter
    JsonParserUI --> JsonImporter
    XmlParserUI --> XmlImporter
    WikitextParserUI --> WikitextImporter
    
    SeparatorBasedImporter --> TabularImportingParserBase
    ExcelImporter --> TabularImportingParserBase
    OdsImporter --> TabularImportingParserBase
    FixedWidthImporter --> TabularImportingParserBase
    LineBasedImporter --> TabularImportingParserBase
    
    JsonImporter --> TreeImportingParserBase
    XmlImporter --> TreeImportingParserBase
    WikitextImporter --> TabularImportingParserBase
    
    ImportingUtilities --> ImportingJob
    ImportingManager --> ImportingJob
```

Sources: [main/webapp/modules/core/scripts/index/default-importing-controller/controller.js](), [main/src/com/google/refine/importers/SeparatorBasedImporter.java](), [main/src/com/google/refine/importers/ExcelImporter.java](), [main/src/com/google/refine/importers/OdsImporter.java](), [main/src/com/google/refine/importers/JsonImporter.java](), [main/src/com/google/refine/importers/XmlImporter.java](), [main/src/com/google/refine/importers/WikitextImporter.java]()

## Import Process Flow

The import process follows a consistent workflow from file upload through format detection to project creation.

```mermaid
sequenceDiagram
    participant UI as "CreateProjectUI"
    participant Controller as "DefaultImportingController"
    participant Utilities as "ImportingUtilities"
    participant Importer as "FormatSpecificImporter"
    participant Job as "ImportingJob"
    
    UI->>Controller: startImportJob()
    Controller->>Utilities: createJob()
    Utilities->>Job: create ImportingJob
    
    Controller->>Utilities: retrieveContentFromPostRequest()
    Utilities->>Utilities: postProcessRetrievedFile()
    Utilities-->>Controller: file records created
    
    Controller->>Controller: prepareData()
    Controller->>Controller: ensureFormatParserUIHasInitializationData()
    Controller->>Importer: createParserUIInitializationData()
    Importer-->>Controller: parser options
    
    UI->>Controller: updateFormatAndOptions()
    Controller->>Importer: parseOneFile()
    Importer->>Job: readTable() / parseOneFile()
    Job-->>Importer: project data
    Importer-->>Controller: parsing complete
    
    UI->>Controller: createProject()
    Controller->>Utilities: createProject()
    Utilities-->>UI: projectID
```

Sources: [main/webapp/modules/core/scripts/index/default-importing-controller/controller.js:74-141](), [main/webapp/modules/core/scripts/index/create-project-ui.js:175-242](), [main/src/com/google/refine/importing/ImportingUtilities.java]()

## Format-Specific Importers

### Separator-Based Importer (CSV/TSV)

The `SeparatorBasedImporter` (`[main/src/com/google/refine/importers/SeparatorBasedImporter.java:70-354]()`) handles comma-separated values (CSV), tab-separated values (TSV), and other delimited text formats. It provides automatic separator detection and flexible parsing options.

Key features:
- **Automatic separator detection**: Uses `guessSeparator()` method to analyze file content `[main/src/com/google/refine/importers/SeparatorBasedImporter.java:88-90]()`
- **Quote handling**: Configurable quote character processing with `processQuotes` option `[main/src/com/google/refine/importers/SeparatorBasedImporter.java:115-119]()`
- **Column limits**: Supports up to `MAX_COLUMNS` (16,384) and `MAX_CHARACTERS_PER_CELL` (1MB) `[main/src/com/google/refine/importers/SeparatorBasedImporter.java:73-75]()`
- **Dual parser support**: Uses Univocity parsers (`CsvParser` and `TsvParser`) for fast and robust parsing `[main/src/com/google/refine/importers/SeparatorBasedImporter.java:53-61]()`

```mermaid
graph LR
    subgraph "SeparatorBasedImporter"
        guessSeparator["guessSeparator()"]
        parseOneFile["parseOneFile()"]
        CsvParser["CsvParser"]
        TsvParser["TsvParser"]
    end
    
    guessSeparator --> parseOneFile
    parseOneFile --> CsvParser
    parseOneFile --> TsvParser
    
    CsvParser --> TableDataReader["TableDataReader"]
    TsvParser --> TableDataReader
    TableDataReader --> readTable["TabularImportingParserBase.readTable()"]
```

Sources: [main/src/com/google/refine/importers/SeparatorBasedImporter.java:70-354](), [main/webapp/modules/core/scripts/index/parser-interfaces/separator-based-parser-ui.js]()

### Excel Importer

The `ExcelImporter` (`[main/src/com/google/refine/importers/ExcelImporter.java:71-396]()`) processes Microsoft Excel files (XLS and XLSX formats) with support for multiple worksheets and cell type detection.

Key components:
- **Format detection**: Uses Apache POI's `FileMagic.valueOf()` to distinguish OOXML from legacy binary formats `[main/src/com/google/refine/importers/ExcelImporter.java:99-99]()`
- **Sheet handling**: Processes multiple worksheets with `sheetRecords` configuration `[main/src/com/google/refine/importers/ExcelImporter.java:90-118]()`
- **Type preservation**: Maintains Excel data types including dates, numbers, formulas, and boolean values via `DataFormatter` `[main/src/com/google/refine/importers/ExcelImporter.java:74-74]()`

Sources: [main/src/com/google/refine/importers/ExcelImporter.java:71-396](), [main/webapp/modules/core/scripts/index/parser-interfaces/excel-parser-ui.js]()

### ODS Importer

The `OdsImporter` (`[main/src/com/google/refine/importers/OdsImporter.java:62-234]()`) processes OpenDocument Spreadsheet (.ods) files using the ODF Toolkit (`org.odftoolkit.odfdom.doc.OdfDocument`). It extracts table metadata and reads rows via `TableDataReader`.

Sources: [main/src/com/google/refine/importers/OdsImporter.java:62-234]()

### JSON Importer

The `JsonImporter` (`[main/src/com/google/refine/importers/JsonImporter.java:70-402]()`) extends `TreeImportingParserBase` to handle hierarchical JSON data structures, providing record path selection for flattening nested objects.

Architecture:
- **Tree parsing**: Uses Jackson `JsonParser` and streaming constructs `[main/src/com/google/refine/importers/JsonImporter.java:42-48]()`
- **Record path selection**: UI allows users to select which JSON path represents records `[main/tests/server/src/com/google/refine/importers/JsonImporterTests.java:147-152]()`
- **Preview generation**: `parseForPreview()` creates DOM-like representations for path selection `[main/src/com/google/refine/importers/JsonImporter.java:80-112]()`

Sources: [main/src/com/google/refine/importers/JsonImporter.java:70-402](), [main/webapp/modules/core/scripts/index/parser-interfaces/json-parser-ui.js]()

### XML Importer

The `XmlImporter` (`[main/src/com/google/refine/importers/XmlImporter.java:66-366]()`) handles XML documents by converting hierarchical structures into tabular data through record path selection using `XMLStreamReader`.

Key features:
- **Streaming parsing**: Uses StAX `XMLStreamReader` for memory-efficient processing `[main/src/com/google/refine/importers/XmlImporter.java:44-47]()`
- **Namespace support**: Extracts namespace prefixes and URIs `[main/src/com/google/refine/importers/XmlImporter.java:125-145]()`
- **Attribute handling**: Processes XML attributes alongside element text nodes `[main/src/com/google/refine/importers/XmlImporter.java:147-161]()`

Sources: [main/src/com/google/refine/importers/XmlImporter.java:66-366](), [main/webapp/modules/core/scripts/index/parser-interfaces/xml-parser-ui.js]()

### RDF Importers

OpenRefine includes specialized RDF importers such as `RdfTripleImporter`, `RdfXmlTripleImporter`, and `RdfJsonldTripleImporter` to parse semantic web triples and graphs into tabular or tree structures.

Sources: [main/src/com/google/refine/importers/RdfTripleImporter.java]()

### Wikitext Importer

The `WikitextImporter` (`[main/src/com/google/refine/importers/WikitextImporter.java:97-782]()`) processes Wikipedia markup tables with options for parsing references, links, and templates.

Specialized features:
- **Wikitext parsing**: Uses the Sweble library (`org.sweble.wikitext.parser`) for parsing Wikipedia markup syntax `[main/src/com/google/refine/importers/WikitextImporter.java:43-46]()`
- **Table extraction**: `WikitextTableVisitor` traverses the parsed Abstract Syntax Tree (AST) to locate and extract table data `[main/src/com/google/refine/importers/WikitextImporter.java:156-162]()`
- **Reference handling**: Extracts and processes citation references from table cells `[main/src/com/google/refine/importers/WikitextImporter.java:160-160]()`

Sources: [main/src/com/google/refine/importers/WikitextImporter.java:97-782](), [main/webapp/modules/core/scripts/index/parser-interfaces/wikitext-parser-ui.js]()

## Import Configuration UI

The frontend import system provides format-specific configuration panels through parser UI classes that correspond to backend importers.

### Parser UI Architecture

Each format has a corresponding UI class that manages import options and preview generation:

| Backend Importer | Frontend Parser UI | Configuration Focus |
|------------------|-------------------|---------------------|
| `SeparatorBasedImporter` | `SeparatorBasedParserUI` | Separator selection, quote handling, encoding |
| `ExcelImporter` | `ExcelParserUI` | Sheet selection, data type forcing |
| `OdsImporter` | `OdsImporter` (via UI) | Sheet selection |
| `JsonImporter` | `JsonImporter` / `JsonParserUI` | Record path selection, preview navigation |
| `XmlImporter` | `XmlImporter` / `XmlParserUI` | Element path selection, namespace handling |
| `WikitextImporter` | `WikitextParserUI` | Wiki URL, reconciliation options |

### Common UI Patterns

All parser UIs follow consistent patterns:
- **Preview updating**: `_updatePreview()` method triggers backend parsing with current options `[main/webapp/modules/core/scripts/index/parser-interfaces/wikitext-parser-ui.js:48-48]()`
- **Option retrieval**: `getOptions()` method serializes UI state for backend consumption `[main/webapp/modules/core/scripts/index/parser-interfaces/wikitext-parser-ui.js:63-111]()`
- **Auto-preview**: Configurable automatic preview updates on option changes

Sources: [main/webapp/modules/core/scripts/index/parser-interfaces/separator-based-parser-ui.js](), [main/webapp/modules/core/scripts/index/parser-interfaces/wikitext-parser-ui.js:34-111]()

## Import Job Management

The import system uses `ImportingJob` instances to manage the stateful import process, coordinating between file retrieval, format detection, parsing, and project creation.

### Job Lifecycle

```mermaid
stateDiagram-v2
    [*] --> JobCreated: ImportingManager.createJob()
    JobCreated --> DataLoaded: retrieveContentFromPostRequest()
    DataLoaded --> FormatDetected: prepareData()
    FormatDetected --> OptionsSet: ensureFormatParserUIHasInitializationData()
    OptionsSet --> Parsing: updateFormatAndOptions()
    Parsing --> Preview: getPreviewData()
    Preview --> Parsing: user adjusts options
    Preview --> ProjectCreation: createProject()
    ProjectCreation --> [*]: project created
    
    JobCreated --> [*]: cancel
    DataLoaded --> [*]: cancel
    FormatDetected --> [*]: cancel
    OptionsSet --> [*]: cancel
    Parsing --> [*]: cancel
```

### Job Components

- **Raw data storage**: `job.getRawDataDir()` provides temporary directories for uploaded files `[main/tests/server/src/com/google/refine/importers/JsonImporterTests.java:138-138]()`
- **Configuration management**: `job.getOrCreateDefaultConfig()` maintains parsing options `[main/src/com/google/refine/commands/project/CreateProjectCommand.java:75-75]()`
- **File record tracking**: Manages multiple files within archives or batch uploads

Sources: [main/src/com/google/refine/commands/project/CreateProjectCommand.java:74-137](), [main/tests/server/src/com/google/refine/importing/ImportingUtilitiesTests.java:116-121]()

## Format Detection and Guessing

OpenRefine employs multiple strategies for automatic format detection to provide intelligent defaults for import configuration.

### Detection Pipeline

Format detection occurs through several mechanisms:
1. **File extension analysis**: Initial hint from filename extensions
2. **MIME type detection**: Server-provided content type headers
3. **Content analysis**: Format-specific probing of file content via parser initialization routines

### Content-Based Detection

Format-specific detection methods:
- **Separator guessing**: `SeparatorBasedImporter` analyzes initial lines to determine whether comma, tab, or custom delimiters are most frequent `[main/src/com/google/refine/importers/SeparatorBasedImporter.java:88-90]()`
- **Excel format detection**: Uses Apache POI's `FileMagic.valueOf()` for binary format identification `[main/src/com/google/refine/importers/ExcelImporter.java:99-99]()`
- **JSON / XML validation**: Attempts stream parsing to verify well-formed structure during initialization `[main/src/com/google/refine/importers/JsonImporter.java:95-102](), [main/src/com/google/refine/importers/XmlImporter.java:90-97]()`

Sources: [main/src/com/google/refine/importers/SeparatorBasedImporter.java:88-90](), [main/src/com/google/refine/importers/ExcelImporter.java:97-105](), [main/src/com/google/refine/commands/project/CreateProjectCommand.java:90-109]()

## Error Handling and Validation

The import system provides comprehensive error handling throughout the import pipeline, from file upload through project creation.

### Exception Management

Each importer maintains an exceptions list that accumulates errors during parsing:
- **Format-specific errors**: Invalid file formats, corrupt data, or unexpected tokens `[main/tests/server/src/com/google/refine/importers/JsonImporterTests.java:143-146]()`
- **Size limitations**: Exceeding `MAX_COLUMNS` or `MAX_CHARACTERS_PER_CELL` limits `[main/src/com/google/refine/importers/SeparatorBasedImporter.java:73-75]()`
- **Security protections**: Path normalization checks to prevent vulnerabilities such as Zip Slip during archive extraction (`[main/tests/server/src/com/google/refine/importing/ImportingUtilitiesTests.java:116-120]()`)

Sources: [main/src/com/google/refine/importers/SeparatorBasedImporter.java:73-75](), [main/tests/server/src/com/google/refine/importing/ImportingUtilitiesTests.java:115-121](), [main/tests/server/src/com/google/refine/importers/JsonImporterTests.java:142-171]()

---

# Page: Data Cleaning and Transformation

# Data Cleaning and Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/src/com/google/refine/clustering/binning/UserDefinedKeyer.java](main/src/com/google/refine/clustering/binning/UserDefinedKeyer.java)
- [main/src/com/google/refine/clustering/knn/UserDefinedDistance.java](main/src/com/google/refine/clustering/knn/UserDefinedDistance.java)
- [main/src/com/google/refine/commands/browsing/ComputeClustersCommand.java](main/src/com/google/refine/commands/browsing/ComputeClustersCommand.java)
- [main/src/com/google/refine/commands/history/ApplyOperationsCommand.java](main/src/com/google/refine/commands/history/ApplyOperationsCommand.java)
- [main/src/com/google/refine/commands/history/GetColumnDependenciesCommand.java](main/src/com/google/refine/commands/history/GetColumnDependenciesCommand.java)
- [main/src/com/google/refine/expr/ClojureParser.java](main/src/com/google/refine/expr/ClojureParser.java)
- [main/src/com/google/refine/operations/ExpressionRenamingUtils.java](main/src/com/google/refine/operations/ExpressionRenamingUtils.java)
- [main/src/com/google/refine/operations/cell/MassEditOperation.java](main/src/com/google/refine/operations/cell/MassEditOperation.java)
- [main/src/com/google/refine/operations/cell/TextTransformOperation.java](main/src/com/google/refine/operations/cell/TextTransformOperation.java)
- [main/src/com/google/refine/operations/column/ColumnAdditionByFetchingURLsOperation.java](main/src/com/google/refine/operations/column/ColumnAdditionByFetchingURLsOperation.java)
- [main/src/com/google/refine/operations/column/ColumnAdditionOperation.java](main/src/com/google/refine/operations/column/ColumnAdditionOperation.java)
- [main/tests/cypress/cypress/e2e/project/grid/column/edit-cells/cluster-and-edit.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/edit-cells/cluster-and-edit.cy.js)
- [main/tests/server/src/com/google/refine/clustering/binning/UserDefinedKeyerTests.java](main/tests/server/src/com/google/refine/clustering/binning/UserDefinedKeyerTests.java)
- [main/tests/server/src/com/google/refine/clustering/knn/DistanceTests.java](main/tests/server/src/com/google/refine/clustering/knn/DistanceTests.java)
- [main/tests/server/src/com/google/refine/commands/browsing/ComputeClustersCommandTests.java](main/tests/server/src/com/google/refine/commands/browsing/ComputeClustersCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/history/ApplyOperationsCommandTests.java](main/tests/server/src/com/google/refine/commands/history/ApplyOperationsCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/history/GetColumnDependenciesCommandTest.java](main/tests/server/src/com/google/refine/commands/history/GetColumnDependenciesCommandTest.java)
- [main/tests/server/src/com/google/refine/commands/project/ExportRowsCommandTests.java](main/tests/server/src/com/google/refine/commands/project/ExportRowsCommandTests.java)
- [main/tests/server/src/com/google/refine/expr/ClojureParserTest.java](main/tests/server/src/com/google/refine/expr/ClojureParserTest.java)
- [main/tests/server/src/com/google/refine/operations/cell/MassOperationTests.java](main/tests/server/src/com/google/refine/operations/cell/MassOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/column/ColumnAdditionByFetchingURLsOperationTests.java](main/tests/server/src/com/google/refine/operations/column/ColumnAdditionByFetchingURLsOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/column/ColumnAdditionOperationTests.java](main/tests/server/src/com/google/refine/operations/column/ColumnAdditionOperationTests.java)
- [main/webapp/modules/core/scripts/dialogs/add-function-dialog.html](main/webapp/modules/core/scripts/dialogs/add-function-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/clustering-functions-dialog.html](main/webapp/modules/core/scripts/dialogs/clustering-functions-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/clustering-functions-dialog.js](main/webapp/modules/core/scripts/dialogs/clustering-functions-dialog.js)
- [main/webapp/modules/core/styles/dialogs/clustering-functions-dialog.css](main/webapp/modules/core/styles/dialogs/clustering-functions-dialog.css)
- [modules/core/src/main/java/com/google/refine/operations/Recipe.java](modules/core/src/main/java/com/google/refine/operations/Recipe.java)
- [modules/core/src/test/java/com/google/refine/operations/RecipeTests.java](modules/core/src/test/java/com/google/refine/operations/RecipeTests.java)

</details>



This page provides a high-level overview of OpenRefine's data cleaning and transformation subsystems. The data cleaning engine allows users to modify datasets through structured operations, custom expression languages, and automated clustering algorithms to group and merge similar values.

As a parent page, this overview outlines core concepts while delegating deep technical implementation details to dedicated child pages:
- For operation execution, the change model, and JSON recipes, see [Operations and Recipes](#3.2.1).
- For expression syntax, parsers, and evaluation engines (GREL, Clojure, Jython), see [GREL and Expression Languages](#3.2.2).
- For binning keyers, distance metrics, and cluster computation commands, see [Clustering Algorithms](#3.2.3).

Sources: `[main/src/com/google/refine/operations/Recipe.java:21-26]`, `[main/src/com/google/refine/commands/history/ApplyOperationsCommand.java:60-65]()`

## Operations and Recipes

OpenRefine structures data transformations around discrete operations that implement `AbstractOperation`. Each user action—such as text transforms, column additions, or mass edits—instantiates an operation class registered in the `OperationRegistry`. Operations generate background processes (`Process`) that apply atomic changes (`Change` or `CellChange`) to the `Project` model while generating history entries for undo/redo tracking.

Batch automation and reproducible workflows are managed via `Recipe` objects, which aggregate lists of `AbstractOperation` items. The `ApplyOperationsCommand` handles validation and sequential execution of these recipes, ensuring column dependencies are satisfied and naming conflicts are avoided.

For details on the operation registry, cell/column/row operations, change models, and recipe execution, see [Operations and Recipes](#3.2.1).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserAction["User Data Operation"] --> RecipeSubmission["Recipe Submission"]
    end

    subgraph "CodeEntitySpace"
        RecipeSubmission --> ApplyOperationsCommand["ApplyOperationsCommand.doPost()"]
        ApplyOperationsCommand --> Recipe["Recipe.validate()"]
        Recipe --> AbstractOp["AbstractOperation"]
        AbstractOp --> OperationRegistry["OperationRegistry"]
        AbstractOp --> Process["Process / LongRunningProcess"]
        Process --> HistoryEntry["HistoryEntry & Change Model"]
    end
```
Sources: `[main/src/com/google/refine/operations/Recipe.java:26-45]`, `[main/src/com/google/refine/commands/history/ApplyOperationsCommand.java:80-145]`, `[main/tests/server/src/com/google/refine/operations/column/ColumnAdditionByFetchingURLsOperationTests.java:126-132]()`

## GREL and Expression Languages

Data transformations frequently rely on expression evaluation to compute new cell values dynamically. The expression engine uses `MetaParser` to dispatch expressions to language-specific parsers. The primary language is the General Refine Expression Language (GREL), complemented by alternative language evaluators such as Clojure and Jython.

Expressions have access to execution contexts containing project metadata, column maps, and row references. They power features ranging from simple column additions (`ColumnAdditionOperation`) and text transformations (`TextTransformOperation`) to advanced URL fetching (`ColumnAdditionByFetchingURLsOperation`).

For details on expression parsing, control functions, function registries, and alternative language evaluators, see [GREL and Expression Languages](#3.2.2).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ExpressionInput["User Expression Input"] --> LanguageParser["Language Dispatch"]
    end

    subgraph "CodeEntitySpace"
        LanguageParser --> MetaParser["MetaParser.parse()"]
        MetaParser --> GRELParser["Parser.grelParser (GREL)"]
        MetaParser --> ClojureParser["ClojureParser"]
        MetaParser --> Evaluable["Evaluable Interface"]
        Evaluable --> TextTransformOperation["TextTransformOperation"]
        Evaluable --> ColumnAdditionOperation["ColumnAdditionOperation"]
    end
```
Sources: `[main/src/com/google/refine/expr/MetaParser.java]`, `[main/src/com/google/refine/operations/cell/TextTransformOperation.java:133-140]`, `[main/src/com/google/refine/operations/column/ColumnAdditionOperation.java:149-156]()`

## Clustering Algorithms

To resolve data entry inconsistencies, typos, and variations, OpenRefine provides a clustering subsystem accessible via `ComputeClustersCommand`. Clustering algorithms scan column values to identify groups of strings that represent the same entity, using either key-collision binning keyers (such as fingerprint, n-gram, or phonetic encoders) or nearest-neighbor distance metrics (such as Levenshtein distance).

Users can also define custom keyers or distances using user-defined functions (`UserDefinedKeyer`, `UserDefinedDistance`) driven by expressions. Once computed, cluster groups can be reviewed and merged in bulk using operations like `MassEditOperation`.

For details on binning keyers, kNN distance clusterers, user-defined functions, and cluster computation commands, see [Clustering Algorithms](#3.2.3).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ClusterRequest["Cluster Column Request"] --> ComputeCluster["Compute Clusters"]
    end

    subgraph "CodeEntitySpace"
        ComputeCluster --> ComputeClustersCommand["ComputeClustersCommand.doPost()"]
        ComputeClustersCommand --> ClustererConfig["ClustererConfig"]
        ClustererConfig --> Clusterer["Clusterer Interface"]
        Clusterer --> KeyerFactory["KeyerFactory / DistanceFactory"]
        KeyerFactory --> UserDefinedKeyer["UserDefinedKeyer"]
        ComputeClustersCommand --> MassEditOperation["MassEditOperation"]
    end
```
Sources: `[main/src/com/google/refine/commands/browsing/ComputeClustersCommand.java:57-104]`, `[main/src/com/google/refine/clustering/binning/UserDefinedKeyer.java]`, `[main/src/com/google/refine/operations/cell/MassEditOperation.java:69-80]()`

---

# Page: Operations and Recipes

# Operations and Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/resources/com/google/refine/operations/OperationDescription.properties](main/resources/com/google/refine/operations/OperationDescription.properties)
- [main/src/com/google/refine/commands/history/ApplyOperationsCommand.java](main/src/com/google/refine/commands/history/ApplyOperationsCommand.java)
- [main/src/com/google/refine/commands/history/GetColumnDependenciesCommand.java](main/src/com/google/refine/commands/history/GetColumnDependenciesCommand.java)
- [main/src/com/google/refine/commands/row/KeepMatchingRowsCommand.java](main/src/com/google/refine/commands/row/KeepMatchingRowsCommand.java)
- [main/src/com/google/refine/commands/row/RemoveDuplicateRowsCommand.java](main/src/com/google/refine/commands/row/RemoveDuplicateRowsCommand.java)
- [main/src/com/google/refine/commands/row/ReorderRowsCommand.java](main/src/com/google/refine/commands/row/ReorderRowsCommand.java)
- [main/src/com/google/refine/operations/ExpressionRenamingUtils.java](main/src/com/google/refine/operations/ExpressionRenamingUtils.java)
- [main/src/com/google/refine/operations/cell/BlankDownOperation.java](main/src/com/google/refine/operations/cell/BlankDownOperation.java)
- [main/src/com/google/refine/operations/cell/FillDownOperation.java](main/src/com/google/refine/operations/cell/FillDownOperation.java)
- [main/src/com/google/refine/operations/cell/KeyValueColumnizeOperation.java](main/src/com/google/refine/operations/cell/KeyValueColumnizeOperation.java)
- [main/src/com/google/refine/operations/cell/MassEditOperation.java](main/src/com/google/refine/operations/cell/MassEditOperation.java)
- [main/src/com/google/refine/operations/cell/MultiValuedCellJoinOperation.java](main/src/com/google/refine/operations/cell/MultiValuedCellJoinOperation.java)
- [main/src/com/google/refine/operations/cell/MultiValuedCellSplitOperation.java](main/src/com/google/refine/operations/cell/MultiValuedCellSplitOperation.java)
- [main/src/com/google/refine/operations/cell/TextTransformOperation.java](main/src/com/google/refine/operations/cell/TextTransformOperation.java)
- [main/src/com/google/refine/operations/cell/TransposeColumnsIntoRowsOperation.java](main/src/com/google/refine/operations/cell/TransposeColumnsIntoRowsOperation.java)
- [main/src/com/google/refine/operations/cell/TransposeRowsIntoColumnsOperation.java](main/src/com/google/refine/operations/cell/TransposeRowsIntoColumnsOperation.java)
- [main/src/com/google/refine/operations/column/ColumnAdditionByFetchingURLsOperation.java](main/src/com/google/refine/operations/column/ColumnAdditionByFetchingURLsOperation.java)
- [main/src/com/google/refine/operations/column/ColumnAdditionOperation.java](main/src/com/google/refine/operations/column/ColumnAdditionOperation.java)
- [main/src/com/google/refine/operations/column/ColumnMoveOperation.java](main/src/com/google/refine/operations/column/ColumnMoveOperation.java)
- [main/src/com/google/refine/operations/column/ColumnMultiRemovalOperation.java](main/src/com/google/refine/operations/column/ColumnMultiRemovalOperation.java)
- [main/src/com/google/refine/operations/column/ColumnRemovalOperation.java](main/src/com/google/refine/operations/column/ColumnRemovalOperation.java)
- [main/src/com/google/refine/operations/column/ColumnRenameOperation.java](main/src/com/google/refine/operations/column/ColumnRenameOperation.java)
- [main/src/com/google/refine/operations/column/ColumnReorderOperation.java](main/src/com/google/refine/operations/column/ColumnReorderOperation.java)
- [main/src/com/google/refine/operations/column/ColumnSplitOperation.java](main/src/com/google/refine/operations/column/ColumnSplitOperation.java)
- [main/src/com/google/refine/operations/row/RowAdditionOperation.java](main/src/com/google/refine/operations/row/RowAdditionOperation.java)
- [main/src/com/google/refine/operations/row/RowDuplicatesRemovalOperation.java](main/src/com/google/refine/operations/row/RowDuplicatesRemovalOperation.java)
- [main/src/com/google/refine/operations/row/RowFlagOperation.java](main/src/com/google/refine/operations/row/RowFlagOperation.java)
- [main/src/com/google/refine/operations/row/RowKeepMatchedOperation.java](main/src/com/google/refine/operations/row/RowKeepMatchedOperation.java)
- [main/src/com/google/refine/operations/row/RowRemovalOperation.java](main/src/com/google/refine/operations/row/RowRemovalOperation.java)
- [main/src/com/google/refine/operations/row/RowReorderOperation.java](main/src/com/google/refine/operations/row/RowReorderOperation.java)
- [main/src/com/google/refine/operations/row/RowStarOperation.java](main/src/com/google/refine/operations/row/RowStarOperation.java)
- [main/tests/server/src/com/google/refine/commands/history/ApplyOperationsCommandTests.java](main/tests/server/src/com/google/refine/commands/history/ApplyOperationsCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/history/GetColumnDependenciesCommandTest.java](main/tests/server/src/com/google/refine/commands/history/GetColumnDependenciesCommandTest.java)
- [main/tests/server/src/com/google/refine/commands/row/RemoveDuplicateRowsCommandTest.java](main/tests/server/src/com/google/refine/commands/row/RemoveDuplicateRowsCommandTest.java)
- [main/tests/server/src/com/google/refine/operations/cell/BlankDownTests.java](main/tests/server/src/com/google/refine/operations/cell/BlankDownTests.java)
- [main/tests/server/src/com/google/refine/operations/cell/FillDownTests.java](main/tests/server/src/com/google/refine/operations/cell/FillDownTests.java)
- [main/tests/server/src/com/google/refine/operations/cell/KeyValueColumnizeTests.java](main/tests/server/src/com/google/refine/operations/cell/KeyValueColumnizeTests.java)
- [main/tests/server/src/com/google/refine/operations/cell/MassOperationTests.java](main/tests/server/src/com/google/refine/operations/cell/MassOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/cell/MultiValuedCellJoinOperationTests.java](main/tests/server/src/com/google/refine/operations/cell/MultiValuedCellJoinOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/cell/MultiValuedCellSplitOperationTests.java](main/tests/server/src/com/google/refine/operations/cell/MultiValuedCellSplitOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/cell/TextTransformOperationTests.java](main/tests/server/src/com/google/refine/operations/cell/TextTransformOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/cell/TransposeColumnsIntoRowsOperationTest.java](main/tests/server/src/com/google/refine/operations/cell/TransposeColumnsIntoRowsOperationTest.java)
- [main/tests/server/src/com/google/refine/operations/cell/TransposeRowsIntoColumnsOperationTests.java](main/tests/server/src/com/google/refine/operations/cell/TransposeRowsIntoColumnsOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/column/ColumnAdditionByFetchingURLsOperationTests.java](main/tests/server/src/com/google/refine/operations/column/ColumnAdditionByFetchingURLsOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/column/ColumnAdditionOperationTests.java](main/tests/server/src/com/google/refine/operations/column/ColumnAdditionOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/column/ColumnMoveOperationTests.java](main/tests/server/src/com/google/refine/operations/column/ColumnMoveOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/column/ColumnMultiRemovalOperationTests.java](main/tests/server/src/com/google/refine/operations/column/ColumnMultiRemovalOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/column/ColumnRemovalOperationTests.java](main/tests/server/src/com/google/refine/operations/column/ColumnRemovalOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/column/ColumnRenameOperationTests.java](main/tests/server/src/com/google/refine/operations/column/ColumnRenameOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/column/ColumnReorderOperationTests.java](main/tests/server/src/com/google/refine/operations/column/ColumnReorderOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/column/ColumnSplitOperationTests.java](main/tests/server/src/com/google/refine/operations/column/ColumnSplitOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/row/RowAdditionOperationTests.java](main/tests/server/src/com/google/refine/operations/row/RowAdditionOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/row/RowDuplicatesRemovalOperationTests.java](main/tests/server/src/com/google/refine/operations/row/RowDuplicatesRemovalOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/row/RowFlagOperationTests.java](main/tests/server/src/com/google/refine/operations/row/RowFlagOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/row/RowKeepMatchedOperationTest.java](main/tests/server/src/com/google/refine/operations/row/RowKeepMatchedOperationTest.java)
- [main/tests/server/src/com/google/refine/operations/row/RowRemovalOperationTests.java](main/tests/server/src/com/google/refine/operations/row/RowRemovalOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/row/RowReorderOperationTests.java](main/tests/server/src/com/google/refine/operations/row/RowReorderOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/row/RowStarOperationTests.java](main/tests/server/src/com/google/refine/operations/row/RowStarOperationTests.java)
- [main/webapp/modules/core/scripts/dialogs/remove-duplicate-rows-dialog.html](main/webapp/modules/core/scripts/dialogs/remove-duplicate-rows-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/remove-duplicate-rows-dialog.js](main/webapp/modules/core/scripts/dialogs/remove-duplicate-rows-dialog.js)
- [main/webapp/modules/core/scripts/project/operation-icons.js](main/webapp/modules/core/scripts/project/operation-icons.js)
- [main/webapp/modules/core/styles/dialogs/remove-duplicate-rows-dialog.css](main/webapp/modules/core/styles/dialogs/remove-duplicate-rows-dialog.css)
- [modules/core/src/main/java/com/google/refine/operations/Recipe.java](modules/core/src/main/java/com/google/refine/operations/Recipe.java)
- [modules/core/src/test/java/com/google/refine/operations/RecipeTests.java](modules/core/src/test/java/com/google/refine/operations/RecipeTests.java)

</details>



### Purpose and Scope
This document provides a technical specification of OpenRefine's data wrangling operation subsystem. It details the `OperationRegistry`, the taxonomy of cell, column, and row operations extending `AbstractOperation`, the undo-able change and history tracking model, JSON-serializable `Recipe` execution pipelines via `ApplyOperationsCommand`, and the localization of operation descriptions.

---

## 1. Operation Registry and `AbstractOperation` Architecture

OpenRefine's transformation engine is built around serializable operation objects that encapsulate user intent. Every transformation is modeled as a subclass of `AbstractOperation` (or its specialized subclasses like `EngineDependentOperation` and `EngineDependentMassCellOperation`). 

Operations are registered globally via `OperationRegistry` during server or test initialization, mapping string identifiers (e.g., `"core/column-addition"`) to concrete Java classes.

```mermaid
graph TD
    subclass["ColumnAdditionOperation.java"] -->|extends| abstractOp["AbstractOperation.java"]
    subclassURL["ColumnAdditionByFetchingURLsOperation.java"] -->|extends| engineOp["EngineDependentOperation.java"]
    engineOp -->|extends| abstractOp
    massEdit["MassEditOperation.java"] -->|extends| engineMassOp["EngineDependentMassCellOperation.java"]
    engineMassOp -->|extends| engineOp
    
    registry["OperationRegistry.java"] -->|registers| subclass
    registry -->|registers| subclassURL
    registry -->|registers| massEdit
```
*Figure 1: Operation class hierarchy and registration in Code Entity Space.*

Operations support JSON serialization and deserialization via Jackson annotations (`@JsonCreator`, `@JsonProperty`), validation (`validate()`), dependency tracking (`getColumnDependencies()`), column schema diff calculation (`getColumnsDiff()`), and process creation (`createProcess()`).

Sources:
- `main/src/com/google/refine/operations/column/ColumnAdditionOperation.java:72-112`
- `main/src/com/google/refine/operations/column/ColumnAdditionByFetchingURLsOperation.java:83-149`
- `main/src/com/google/refine/operations/cell/MassEditOperation.java:69-121`
- `main/tests/server/src/com/google/refine/operations/column/ColumnAdditionByFetchingURLsOperationTests.java:126-131`

---

## 2. Cell, Column, and Row Operations

OpenRefine groups operations into three primary domains depending on their scope of mutation: **Cell Operations**, **Column Operations**, and **Row Operations**.

### Cell Operations
Cell operations modify cell values or restructure cell relationships within existing columns or across rows.
* `MassEditOperation`: Applies batch text replacements or edits to matching cell values based on an expression and edit map [main/src/com/google/refine/operations/cell/MassEditOperation.java:69-121]().
* `TextTransformOperation`: Evaluates a GREL/Jython/Clojure expression on filtered rows and updates cell values.
* `FillDownOperation` / `BlankDownOperation`: Propagates non-blank cell values downward across record groups or clears redundant duplicate values [main/src/com/google/refine/operations/cell/FillDownOperation.java:59-66](), [main/src/com/google/refine/operations/cell/BlankDownOperation.java:58-65]().
* `MultiValuedCellSplitOperation`: Splits multi-valued cells by a separator regex or fixed field lengths into multiple rows [main/src/com/google/refine/operations/cell/MultiValuedCellSplitOperation.java:60-91]().
* `KeyValueColumnizeOperation`: Pivots key-value rows into structured columns [main/src/com/google/refine/operations/cell/KeyValueColumnizeOperation.java:59-73]().

### Column Operations
Column operations alter the structural schema of the project by adding, removing, renaming, splitting, or reordering columns.
* `ColumnAdditionOperation`: Computes a new column by evaluating an expression against a base column [main/src/com/google/refine/operations/column/ColumnAdditionOperation.java:72-97]().
* `ColumnAdditionByFetchingURLsOperation`: Asynchronously fetches external URLs via an HTTP client with rate-delay and caching to populate a new column [main/src/com/google/refine/operations/column/ColumnAdditionByFetchingURLsOperation.java:83-149]().
* `ColumnRemovalOperation` / `ColumnRenameOperation` / `ColumnSplitOperation`: Structural schema modifications.

### Row Operations
Row operations manage row-level metadata, sorting, duplication, and filtering.
* `RowAdditionOperation` / `RowRemovalOperation`: Inserts or deletes rows based on engine filters.
* `RowReorderOperation`: Permanently reorders project rows.
* `RowDuplicatesRemovalOperation`: Deduplicates rows based on specific column keys.
* `RowFlagOperation` / `RowStarOperation`: Toggles boolean operational flags or star markers on rows.

| Operation Category | Representative Class | Core Responsibility |
| :--- | :--- | :--- |
| **Cell** | `MassEditOperation` | Batch value replacement via explicit mapping. |
| **Cell** | `FillDownOperation` | Propagate values down records. |
| **Column**| `ColumnAdditionOperation` | Derive new columns using expressions. |
| **Column**| `ColumnAdditionByFetchingURLsOperation`| Enrich data via HTTP endpoint requests. |
| **Row** | `RowReorderOperation` | Alter permanent row index order. |

Sources:
- `main/src/com/google/refine/operations/cell/MassEditOperation.java:69-121`
- `main/src/com/google/refine/operations/column/ColumnAdditionOperation.java:72-97`
- `main/src/com/google/refine/operations/column/ColumnAdditionByFetchingURLsOperation.java:83-149`
- `main/src/com/google/refine/operations/cell/FillDownOperation.java:59-66`
- `main/src/com/google/refine/operations/cell/BlankDownOperation.java:58-65`
- `main/src/com/google/refine/operations/cell/MultiValuedCellSplitOperation.java:60-91`
- `main/src/com/google/refine/operations/cell/KeyValueColumnizeOperation.java:59-73`

---

## 3. Undo-able Change Model and History

When an operation is executed, it generates a `Process` (either immediate or running asynchronously via `ProcessManager`). The process evaluates rows or columns using visitors, producing discrete `Change` objects (e.g., `CellChange`, `ColumnAdditionChange`, `MassRowChange`).

```mermaid
graph TD
    op["AbstractOperation.createProcess()"] -->|spawns| proc["Process / LongRunningProcess"]
    proc -->|executes| visitor["RowVisitor / ColumnVisitor"]
    visitor -->|generates| changes["List<Change> e.g. CellChange"]
    changes -->|packaged into| history["HistoryEntry"]
    history -->|stored in| historyLog["ProjectHistory / ProjectManager"]
```
*Figure 2: Data flow from operation execution to history entry persistence.*

Each `HistoryEntry` captures the old state diff and new state diff, allowing bidirectional undo and redo operations across the project lifecycle.

Sources:
- `main/src/com/google/refine/operations/column/ColumnAdditionByFetchingURLsOperation.java:67-81`
- `main/src/com/google/refine/operations/column/ColumnAdditionOperation.java:57-71`
- `main/src/com/google/refine/operations/cell/FillDownOperation.java:97-144`

---

## 4. Apply-Operations Recipes (`Recipe`) and Command Execution

A **Recipe** is an ordered sequence of `AbstractOperation` instances that can be serialized to JSON, exported, shared, and replayed against other projects via `ApplyOperationsCommand` [modules/core/src/main/java/com/google/refine/operations/Recipe.java](), [main/src/com/google/refine/commands/history/ApplyOperationsCommand.java:60-151]().

### Recipe Execution Lifecycle
1. **Request Reception**: `ApplyOperationsCommand.doPost()` receives the JSON-encoded `operations` parameter alongside optional column `renames` [main/src/com/google/refine/commands/history/ApplyOperationsCommand.java:81-100]().
2. **CSRF Validation**: Validates the request security token [main/src/com/google/refine/commands/history/ApplyOperationsCommand.java:83-86]().
3. **Recipe Deserialization & Validation**: Parses the JSON into a `Recipe` object, validates syntax, applies column renames, and checks for intermediate column collisions against the target project schema [main/src/com/google/refine/commands/history/ApplyOperationsCommand.java:102-130]().
4. **Prerequisite Checks**: Verifies that all required base columns exist and that newly generated columns do not already conflict with existing project columns [main/src/com/google/refine/commands/history/ApplyOperationsCommand.java:113-129]().
5. **Sequential Queueing**: Iterates through the operations list, instantiating processes via `operation.createProcess(project, properties)` and queueing them into `project.processManager` [main/src/com/google/refine/commands/history/ApplyOperationsCommand.java:131-139]().

```mermaid
sequenceDiagram
    participant Client as Web Frontend
    participant Cmd as ApplyOperationsCommand.java
    participant Recipe as Recipe.java
    participant Proj as Project.java
    participant PM as ProcessManager

    Client->>Cmd: POST /command/core/apply-operations (operations JSON)
    Cmd->>Cmd: hasValidCSRFToken(request)
    Cmd->>Recipe: ParsingUtilities.mapper.readValue(jsonString, Recipe.class)
    Cmd->>Recipe: recipe.validate() & renameColumns()
    Cmd->>Proj: Check required columns & column collisions
    loop For each AbstractOperation
        Cmd->>AbstractOperation: createProcess(project, properties)
        AbstractOperation-->>Cmd: Process
        Cmd->>PM: project.processManager.queueProcess(process)
    end
    Cmd-->>Client: JSON Response (historyEntries or pending status)
```
*Figure 3: Sequence diagram bridging client space and backend `ApplyOperationsCommand` execution.*

Sources:
- `main/src/com/google/refine/commands/history/ApplyOperationsCommand.java:60-152`
- `modules/core/src/main/java/com/google/refine/operations/Recipe.java`
- `main/tests/server/src/com/google/refine/commands/history/ApplyOperationsCommandTests.java:80-140`

---

## 5. Operation Descriptions and Localization

Operations generate human-readable descriptions for UI presentation in the history panel and undo/redo tree. These descriptions are defined using localized templates stored in property bundles and helper methods.

* `OperationDescription`: Central utility class providing static formatting methods for operation titles and descriptions (e.g., `OperationDescription.column_addition_brief(...)`, `OperationDescription.column_rename_brief(...)`) [main/src/com/google/refine/operations/OperationDescription.properties]().
* `operation-icons.js`: Frontend mapping that associates operation IDs (e.g., `core/mass-edit`, `core/column-addition`) with UI icons rendered in the history panel [main/webapp/modules/core/scripts/project/operation-icons.js]().

Sources:
- `main/src/com/google/refine/operations/OperationDescription.properties`
- `main/webapp/modules/core/scripts/project/operation-icons.js`
- `main/src/com/google/refine/operations/column/ColumnAdditionOperation.java:140-146`
- `main/src/com/google/refine/operations/column/ColumnAdditionByFetchingURLsOperation.java:78-88`

---

# Page: GREL and Expression Languages

# GREL and Expression Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/database/src/com/google/refine/extension/database/DatabaseConfiguration.java](extensions/database/src/com/google/refine/extension/database/DatabaseConfiguration.java)
- [extensions/database/tests/src/com/google/refine/extension/database/DatabaseConfigurationTest.java](extensions/database/tests/src/com/google/refine/extension/database/DatabaseConfigurationTest.java)
- [extensions/jython/src/com/google/refine/jython/JythonEvaluable.java](extensions/jython/src/com/google/refine/jython/JythonEvaluable.java)
- [extensions/jython/tests/src/com/google/refine/jython/JythonEvaluableTest.java](extensions/jython/tests/src/com/google/refine/jython/JythonEvaluableTest.java)
- [main/src/com/google/refine/commands/expr/GetExpressionHistoryCommand.java](main/src/com/google/refine/commands/expr/GetExpressionHistoryCommand.java)
- [main/src/com/google/refine/commands/expr/GetExpressionLanguageInfoCommand.java](main/src/com/google/refine/commands/expr/GetExpressionLanguageInfoCommand.java)
- [main/src/com/google/refine/commands/expr/GetStarredExpressionsCommand.java](main/src/com/google/refine/commands/expr/GetStarredExpressionsCommand.java)
- [main/src/com/google/refine/commands/expr/LogExpressionCommand.java](main/src/com/google/refine/commands/expr/LogExpressionCommand.java)
- [main/src/com/google/refine/commands/expr/PreviewExpressionCommand.java](main/src/com/google/refine/commands/expr/PreviewExpressionCommand.java)
- [main/src/com/google/refine/commands/expr/ToggleStarredExpressionCommand.java](main/src/com/google/refine/commands/expr/ToggleStarredExpressionCommand.java)
- [main/tests/cypress/cypress/e2e/project/grid/all-column/edit-all-columns.cy.js](main/tests/cypress/cypress/e2e/project/grid/all-column/edit-all-columns.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/edit-cells/transform.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/edit-cells/transform.cy.js)
- [main/tests/server/src/com/google/refine/commands/expr/ExpressionCommandTestBase.java](main/tests/server/src/com/google/refine/commands/expr/ExpressionCommandTestBase.java)
- [main/tests/server/src/com/google/refine/commands/expr/GetExpressionHistoryCommandTests.java](main/tests/server/src/com/google/refine/commands/expr/GetExpressionHistoryCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/expr/GetExpressionLanguageInfoCommandTests.java](main/tests/server/src/com/google/refine/commands/expr/GetExpressionLanguageInfoCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/expr/GetStarredExpressionsCommandTests.java](main/tests/server/src/com/google/refine/commands/expr/GetStarredExpressionsCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/expr/LogExpressionCommandTests.java](main/tests/server/src/com/google/refine/commands/expr/LogExpressionCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/expr/PreviewExpressionCommandTests.java](main/tests/server/src/com/google/refine/commands/expr/PreviewExpressionCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/expr/ToggleStarredExpressionCommandTests.java](main/tests/server/src/com/google/refine/commands/expr/ToggleStarredExpressionCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/util/CancelProcessesCommandTests.java](main/tests/server/src/com/google/refine/commands/util/CancelProcessesCommandTests.java)
- [main/webapp/modules/core/scripts/dialogs/common-transform-dialog.js](main/webapp/modules/core/scripts/dialogs/common-transform-dialog.js)
- [main/webapp/modules/core/scripts/dialogs/expression-column-dialog.html](main/webapp/modules/core/scripts/dialogs/expression-column-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/expression-column-dialog.js](main/webapp/modules/core/scripts/dialogs/expression-column-dialog.js)
- [modules/core/src/test/java/com/google/refine/util/TestUtils.java](modules/core/src/test/java/com/google/refine/util/TestUtils.java)
- [modules/grel/src/main/java/com/google/refine/expr/functions/strings/Escape.java](modules/grel/src/main/java/com/google/refine/expr/functions/strings/Escape.java)
- [modules/grel/src/main/java/com/google/refine/expr/functions/strings/Normalize.java](modules/grel/src/main/java/com/google/refine/expr/functions/strings/Normalize.java)
- [modules/grel/src/main/java/com/google/refine/expr/functions/strings/ToTitlecase.java](modules/grel/src/main/java/com/google/refine/expr/functions/strings/ToTitlecase.java)
- [modules/grel/src/main/java/com/google/refine/grel/ControlFunctionRegistry.java](modules/grel/src/main/java/com/google/refine/grel/ControlFunctionRegistry.java)
- [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription.properties](modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription.properties)
- [modules/grel/src/test/java/com/google/refine/expr/functions/strings/EscapeTests.java](modules/grel/src/test/java/com/google/refine/expr/functions/strings/EscapeTests.java)
- [modules/grel/src/test/java/com/google/refine/expr/functions/strings/NormalizeTests.java](modules/grel/src/test/java/com/google/refine/expr/functions/strings/NormalizeTests.java)
- [modules/grel/src/test/java/com/google/refine/grel/GrelTestBase.java](modules/grel/src/test/java/com/google/refine/grel/GrelTestBase.java)
- [modules/grel/src/test/java/com/google/refine/grel/controls/FilterTests.java](modules/grel/src/test/java/com/google/refine/grel/controls/FilterTests.java)
- [modules/grel/src/test/java/com/google/refine/grel/controls/ForEachIndexTests.java](modules/grel/src/test/java/com/google/refine/grel/controls/ForEachIndexTests.java)
- [modules/grel/src/test/java/com/google/refine/grel/controls/ForEachTests.java](modules/grel/src/test/java/com/google/refine/grel/controls/ForEachTests.java)
- [modules/grel/src/test/java/com/google/refine/grel/controls/ForRangeTests.java](modules/grel/src/test/java/com/google/refine/grel/controls/ForRangeTests.java)

</details>



This page documents the technical implementation of OpenRefine's expression evaluation framework, focusing on the Google Refine Expression Language (GREL) housed within `modules/grel`, alternative extension languages such as Jython (`extensions/jython`), control functions, function registries, and expression preview/transformation command handlers.

---

## 1. Expression Evaluation Architecture & MetaParser

OpenRefine decouples expression parsing from execution via the `Evaluable` interface and the `MetaParser` routing mechanism. Users can write expressions in GREL, Jython, or Clojure. The UI submits these expressions to backend servlets, which parse them into executable abstract syntax trees (ASTs) or interpreter wrappers.

```mermaid
graph TD
    sub5["UI Expression Input"] -->|"POST /command/core/preview-expressions"| sub6["PreviewExpressionCommand.java"]
    sub6 -->|"MetaParser.parse()"| sub7["LanguageSpecificParser"]
    sub7 -->|"GREL Parser /ANTLR or JavaCC"| sub8["GrelEvaluable"]
    sub7 -->|"JythonEvaluable.createParser()"| sub9["JythonEvaluable"]
    sub8 -->|"evaluate(Properties bindings)"| sub10["Object Result / EvalError"]
    sub9 -->|"evaluate(Properties bindings)"| sub10
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for the Expression Evaluation Pipeline.*

**Sources:**
- `main/src/com/google/refine/commands/expr/PreviewExpressionCommand.java:125-178` ()
- `extensions/jython/src/com/google/refine/jython/JythonEvaluable.java:68-81` ()

---

## 2. GREL Module (`modules/grel`)

The GREL module implements the default expression language used across OpenRefine transformations, facets, and clustering routines.

### Control Functions and Registry
GREL includes control structures (e.g., `forEach`, `filter`, `forRange`) that deviate from standard function calls by lazily evaluating or repeatedly evaluating argument expressions under modified variable bindings. These are registered in `ControlFunctionRegistry`.

```mermaid
graph TD
    sub11["ControlFunctionRegistry.java"] -->|"registers"| sub12["ForEach"]
    sub11 -->|"registers"| sub13["Filter"]
    sub11 -->|"registers"| sub14["Coalesce"]
    sub11 -->|"registers"| sub15["Cross"]
    sub12 -->|"implements"| sub16["ControlFunction"]
    sub13 -->|"implements"| sub16
    sub12 -->|"parses array & lambda"| sub17["ForEachTests.java"]
```
*Diagram 2: Natural Language Space to Code Entity Space mapping for GREL Control Functions.*

The `ControlFunctionRegistry` centralizes all native GREL functions and control structures, organizing them into logical categories:
* **Arrays**: `join`, `sort`, `uniques`, `zip`, `inArray` [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription.properties:3-9]()
* **Booleans**: `and`, `or`, `not`, `xor` [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription.properties:11-15]()
* **Dates**: `datePart`, `inc`, `now` [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription.properties:17-21]()
* **Math**: `abs`, `acos`, `asin`, `atan`, `ceil`, `floor`, `round`, `sum` [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription.properties:26-61]()
* **Strings**: `chomp`, `contains`, `decode`, `fingerprint`, `indexOf`, `replace`, `split` [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription.properties:63-74]()

**Sources:**
- `modules/grel/src/main/java/com/google/refine/grel/ControlFunctionRegistry.java:1-139` ()
- `modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription.properties:1-74` ()
- `modules/grel/src/test/java/com/google/refine/grel/controls/ForEachTests.java:45-108` ()

---

## 3. Alternative Expression Languages: Jython Evaluator

OpenRefine supports Jython via the `extensions/jython` module. The core integration point is `JythonEvaluable`, which embeds a `PythonInterpreter` and wraps user-supplied Python snippets inside a dynamically generated function scope.

### Execution and Binding Lifecycle
When `JythonEvaluable` is initialized, it wraps the user source code inside a Python `def` statement injecting OpenRefine row and cell context bindings (`value`, `cell`, `cells`, `row`, `rowIndex`, `value1`, `value2`):

```java
        StringBuffer sb = new StringBuffer(1024);
        sb.append("def ");
        sb.append(s_functionName);
        sb.append("(value, cell, cells, row, rowIndex, value1, value2):");
        for (String line : lines) {
            sb.append("\n  ");
            sb.append(line);
        }
        _engine.exec(sb.toString());
```
*Source: [extensions/jython/src/com/google/refine/jython/JythonEvaluable.java:130-143]()*

During evaluation, Java property bindings are converted into Jython-compatible `PyObject` wrappers (`JythonHasFieldsWrapper`), executed via `PyFunction.__call__()`, and unwrapped back into native Java types or `EvalError` instances on exception.

| Binding Key | Java Type | Jython Representation |
| :--- | :--- | :--- |
| `value` | `Object` (String, Number, etc.) | `PyObject` / Primitive wrapper |
| `cell` | `Cell` | `JythonHasFieldsWrapper` |
| `cells` | `CellTuple` | `JythonHasFieldsWrapper` |
| `row` | `Row` | `JythonHasFieldsWrapper` |
| `rowIndex` | `int` / `long` | `PyInteger` / `PyLong` |

**Sources:**
- `extensions/jython/src/com/google/refine/jython/JythonEvaluable.java:64-176` ()
- `extensions/jython/tests/src/com/google/refine/jython/JythonEvaluableTest.java:26-183` ()

---

## 4. Expression Preview and Command Endpoints

Previewing expressions interactively in transformation dialogs is managed by `PreviewExpressionCommand`.

### HTTP Request Flow
* **URL**: `/command/core/preview-expressions`
* **Method**: `POST` (requires CSRF token validation)
* **Parameters**:
  * `expression`: The GREL/Jython/Clojure expression string.
  * `cellIndex`: Target column cell index (`-1` if row-level).
  * `rowIndices`: JSON array of target row indices to evaluate against.
  * `repeat`: Boolean flag indicating whether to iteratively re-evaluate the expression.
  * `repeatCount`: Maximum iteration depth (bounded between 0 and 10).

`PreviewExpressionCommand` retrieves the project, iterates through the requested row indices, binds row/cell variables using `ExpressionUtils.bind()`, and invokes `eval.evaluate(bindings)`, returning a JSON array of serialized preview values or error messages.

```java
Evaluable eval = MetaParser.parse(expression);
List<ExpressionValue> evaluated = new ArrayList<>();
Properties bindings = ExpressionUtils.createBindings(project);
for (int i = 0; i < length; i++) {
    // ... binds row/cell and executes eval.evaluate(bindings)
}
```
*Source: [main/src/com/google/refine/commands/expr/PreviewExpressionCommand.java:161-176]()*

**Sources:**
- `main/src/com/google/refine/commands/expr/PreviewExpressionCommand.java:56-178` ()

---

## 5. UI Integration and End-to-End Testing

Client-side transformation dialogs (`expression-column-dialog.js`, `common-transform-dialog.js`) invoke backend operations like `core/text-transform` or `apply-operations`.

```javascript
var doTextTransform = function(columnName, expression, onError, repeat, repeatCount, onDone) {
    Refine.postCoreProcess(
      "text-transform",
      {
        columnName: columnName, 
        expression: expression, 
        onError: onError,
        repeat: repeat,
        repeatCount: repeatCount
      },
      null,
      { cellsChanged: true, rowIdsPreserved: true },
      { onDone }
    );
};
```
*Source: [main/webapp/modules/core/scripts/dialogs/expression-column-dialog.js:2-16]()*

### Automated Verification
End-to-end test suites validate syntax status indicators, error handling (`set-blank` vs `store-error`), and successful cell transformation updates:

```javascript
  it('Ensure cells are transformed', function () {
    cy.loadAndVisitProject(fixture);
    cy.columnActionClick('b', ['Edit cells', 'Transform']);
    cy.typeExpression('replace(value,"change","a")');
    cy.confirmDialogPanel();
    cy.assertNotificationContainingText('Text transform on 3 cells');
    cy.assertCellEquals(0, 'b', 'a');
  });
```
*Source: [main/tests/cypress/cypress/e2e/project/grid/column/edit-cells/transform.cy.js:45-66]()*

**Sources:**
- `main/webapp/modules/core/scripts/dialogs/expression-column-dialog.js:1-107` ()
- `main/webapp/modules/core/scripts/dialogs/common-transform-dialog.js:1-133` ()
- `main/tests/cypress/cypress/e2e/project/grid/column/edit-cells/transform.cy.js:1-115` ()

---

# Page: Clustering Algorithms

# Clustering Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/src/main/java/org/openrefine/benchmark/ApacheLevenshteinBenchmark.java](benchmark/src/main/java/org/openrefine/benchmark/ApacheLevenshteinBenchmark.java)
- [benchmark/src/main/java/org/openrefine/benchmark/KNNLevenshteinClusteringBenchmark.java](benchmark/src/main/java/org/openrefine/benchmark/KNNLevenshteinClusteringBenchmark.java)
- [main/src/com/google/refine/clustering/binning/UserDefinedKeyer.java](main/src/com/google/refine/clustering/binning/UserDefinedKeyer.java)
- [main/src/com/google/refine/clustering/knn/UserDefinedDistance.java](main/src/com/google/refine/clustering/knn/UserDefinedDistance.java)
- [main/src/com/google/refine/commands/browsing/ComputeClustersCommand.java](main/src/com/google/refine/commands/browsing/ComputeClustersCommand.java)
- [main/src/com/google/refine/expr/ClojureParser.java](main/src/com/google/refine/expr/ClojureParser.java)
- [main/tests/cypress/cypress/e2e/project/grid/column/edit-cells/cluster-and-edit.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/edit-cells/cluster-and-edit.cy.js)
- [main/tests/data/acm_large.txt](main/tests/data/acm_large.txt)
- [main/tests/server/src/com/google/refine/clustering/binning/UserDefinedKeyerTests.java](main/tests/server/src/com/google/refine/clustering/binning/UserDefinedKeyerTests.java)
- [main/tests/server/src/com/google/refine/clustering/knn/DistanceTests.java](main/tests/server/src/com/google/refine/clustering/knn/DistanceTests.java)
- [main/tests/server/src/com/google/refine/commands/browsing/ComputeClustersCommandTests.java](main/tests/server/src/com/google/refine/commands/browsing/ComputeClustersCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/browsing/GetClusteringFunctionsAndDistancesCommandTest.java](main/tests/server/src/com/google/refine/commands/browsing/GetClusteringFunctionsAndDistancesCommandTest.java)
- [main/tests/server/src/com/google/refine/commands/project/ExportRowsCommandTests.java](main/tests/server/src/com/google/refine/commands/project/ExportRowsCommandTests.java)
- [main/tests/server/src/com/google/refine/expr/ClojureParserTest.java](main/tests/server/src/com/google/refine/expr/ClojureParserTest.java)
- [main/webapp/modules/core/scripts/dialogs/add-function-dialog.html](main/webapp/modules/core/scripts/dialogs/add-function-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/clustering-dialog.html](main/webapp/modules/core/scripts/dialogs/clustering-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/clustering-dialog.js](main/webapp/modules/core/scripts/dialogs/clustering-dialog.js)
- [main/webapp/modules/core/scripts/dialogs/clustering-functions-dialog.html](main/webapp/modules/core/scripts/dialogs/clustering-functions-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/clustering-functions-dialog.js](main/webapp/modules/core/scripts/dialogs/clustering-functions-dialog.js)
- [main/webapp/modules/core/scripts/dialogs/custom-tabular-exporter-dialog.html](main/webapp/modules/core/scripts/dialogs/custom-tabular-exporter-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/custom-tabular-exporter-dialog.js](main/webapp/modules/core/scripts/dialogs/custom-tabular-exporter-dialog.js)
- [main/webapp/modules/core/scripts/dialogs/export-project-dialog.html](main/webapp/modules/core/scripts/dialogs/export-project-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/expression-preview-dialog.html](main/webapp/modules/core/scripts/dialogs/expression-preview-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/scatterplot-dialog.html](main/webapp/modules/core/scripts/dialogs/scatterplot-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/sql-exporter-dialog.js](main/webapp/modules/core/scripts/dialogs/sql-exporter-dialog.js)
- [main/webapp/modules/core/scripts/dialogs/templating-exporter-dialog.html](main/webapp/modules/core/scripts/dialogs/templating-exporter-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/templating-exporter-dialog.js](main/webapp/modules/core/scripts/dialogs/templating-exporter-dialog.js)
- [main/webapp/modules/core/scripts/project/exporters.js](main/webapp/modules/core/scripts/project/exporters.js)
- [main/webapp/modules/core/styles/dialogs/clustering-dialog.css](main/webapp/modules/core/styles/dialogs/clustering-dialog.css)
- [main/webapp/modules/core/styles/dialogs/clustering-functions-dialog.css](main/webapp/modules/core/styles/dialogs/clustering-functions-dialog.css)
- [modules/core/src/main/java/com/google/refine/clustering/knn/ApacheLevenshteinDistance.java](modules/core/src/main/java/com/google/refine/clustering/knn/ApacheLevenshteinDistance.java)
- [modules/core/src/test/java/com/google/refine/clustering/knn/kNNClustererTests.java](modules/core/src/test/java/com/google/refine/clustering/knn/kNNClustererTests.java)

</details>



## Purpose and Scope

This document details the architecture, implementation, and execution flow of clustering algorithms within OpenRefine. Clustering groups variant representations of identical entities (e.g., typos, whitespace differences, casing variations) into unified clusters for bulk editing. This page covers binning keyers (key-collision method), kNN distance clusterers (nearest-neighbor method), user-defined expressions, and the server-side `ComputeClustersCommand`.

---

## 1. Clustering Core Architecture

OpenRefine separates clustering configuration from runtime execution using the `ClustererConfig` and `Clusterer` interfaces. 

* `ClustererConfig` instances are deserialized from JSON payloads sent by the frontend and hold parameter definitions for a specific algorithm run.
* `Clusterer` instances receive a faceted `Engine` context and execute the clustering algorithm against project rows.

```mermaid
graph TD
    A["Client JSON Payload"] -->|Deserializes into| B["ClustererConfig"]
    B -->|Applies to project| C["Clusterer"]
    C -->|Evaluates rows via| D["Engine"]
    C -->|Produces clusters| E["JSON Response"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: High-level clustering configuration and execution flow.*

Sources: `[main/src/com/google/refine/commands/browsing/ComputeClustersCommand.java:47-48]()`

---

## 2. Binning Keyers (Key-Collision Method)

The key-collision method relies on transforming cell values into simplified keys. Values that generate identical keys are grouped into the same cluster. Keyers are managed via `KeyerFactory`.

### Available Keyers
* **Fingerprint Keyer**: Normalizes strings by stripping punctuation, sorting whitespace-separated tokens, and lowercasing.
* **N-Gram Fingerprint Keyer**: Generates n-grams of a specified size (`ngram-size`), sorts them, and fingerprints the result to catch minor spelling variations.
* **Phonetic Keyer**: Applies phonetic algorithms (e.g., Metaphone, Soundex) to group words that sound alike.

Sources: `[main/src/com/google/refine/commands/browsing/ComputeClustersCommand.java:49-50]`, `[main/webapp/modules/core/scripts/dialogs/clustering-dialog.html:29-33]()`

---

## 3. kNN Distance Clusterers (Nearest-Neighbor Method)

Nearest-neighbor clustering evaluates pairwise distances between values rather than relying strictly on identical derived keys. 

### Mechanism and Parameters
* **Distance Functions**: Algorithms such as Levenshtein distance, Jaro-Winkler, or P-Percent match calculate string similarity.
* **Blocking**: To avoid $O(N^2)$ comparisons across all unique values, a blocking algorithm (e.g., blocking n-grams of size `blocking-ngram-size`) partitions values into blocks. Distance calculations are restricted to items sharing at least one block.
* **Radius**: Pairs with a distance score exceeding the specified `radius` threshold are clustered together.

Sources: `[main/src/com/google/refine/commands/browsing/ComputeClustersCommand.java:51-52]`, `[main/webapp/modules/core/scripts/dialogs/clustering-dialog.html:34-45]()`

---

## 4. User-Defined Functions

Users can supply custom expressions (GREL or other registered expression languages) to serve as custom keyers or distance functions.

### Implementation Classes
* `UserDefinedKeyer`: Wraps a user expression to compute custom collision keys during runtime.
* `UserDefinedDistance`: Evaluates custom expressions to compute distance metrics between values.

```mermaid
graph TD
    subgraph "Code Entity Space"
        CC["ComputeClustersCommand.java"]
        KF["KeyerFactory.java"]
        DF["DistanceFactory.java"]
        UDK["UserDefinedKeyer.java"]
        UDD["UserDefinedDistance.java"]
    end

    CC -->|Registers expression| KF
    CC -->|Registers expression| DF
    KF -->|Instantiates| UDK
    DF -->|Instantiates| UDD

    classDef default stroke:#000,fill:none;
```
*Figure 2: Natural Language to Code Entity mapping for User-Defined Clustering Functions.*

Sources: `[main/src/com/google/refine/commands/browsing/ComputeClustersCommand.java:80-86]`, `[main/src/com/google/refine/clustering/binning/UserDefinedKeyer.java:1-1]()`, `[main/src/com/google/refine/clustering/knn/UserDefinedDistance.java:1-1]()`

---

## 5. The Compute Clusters Command

The `ComputeClustersCommand` handles HTTP POST requests to execute clustering calculations against a project.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Req["HttpServletRequest"] -->|POST /command/core/compute-clusters| CCC["ComputeClustersCommand.doPost()"]
        CCC -->|Validates CSRF| Val["hasValidCSRFToken()"]
        CCC -->|Parses JSON config| Parse["ParsingUtilities.mapper.readTree()"]
        Parse -->|Detects custom expr| Reg["KeyerFactory / DistanceFactory"]
        CCC -->|Builds config| CCConfig["ClustererConfig.apply(project)"]
        CCConfig -->|Computes clusters| Clust["Clusterer.computeClusters(engine)"]
        Clust -->|Responds with JSON| Resp["respondJSON()"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 3: Detailed execution pipeline of `ComputeClustersCommand`.*

### Request Handling Steps
1. **CSRF Validation**: `ComputeClustersCommand.doPost()` verifies the request token using `hasValidCSRFToken(request)` [main/src/com/google/refine/commands/browsing/ComputeClustersCommand.java:65-68]().
2. **Configuration Parsing**: Parses the incoming JSON `clusterer` configuration payload [main/src/com/google/refine/commands/browsing/ComputeClustersCommand.java:74-76]().
3. **Dynamic Function Registration**: If a user-defined expression is present, temporary keyers or distances are injected into `KeyerFactory` or `DistanceFactory` [main/src/com/google/refine/commands/browsing/ComputeClustersCommand.java:79-86]().
4. **Execution**: Deserializes the `ClustererConfig`, instantiates the `Clusterer`, and invokes `clusterer.computeClusters(engine)` [main/src/com/google/refine/commands/browsing/ComputeClustersCommand.java:88-92]().
5. **Cleanup & Response**: Removes temporary factories and writes the resulting cluster structures back to the client as JSON [main/src/com/google/refine/commands/browsing/ComputeClustersCommand.java:94-97]().

Sources: `[main/src/com/google/refine/commands/browsing/ComputeClustersCommand.java:57-104]()`

---

## 6. Client-Side Interface (`ClusteringDialog`)

The user interface dialog manages user interactions, method selection (Binning vs. kNN), keying/distance function choices, parameters, and auto-updating cluster previews.

```mermaid
graph TD
    subgraph "Code Entity Space"
        CD["clustering-dialog.js"] -->|Loads template| CDHTML["clustering-dialog.html"]
        CD -->|Binds DOM elements| DOMB["DOM.bind()"]
        CD -->|Toggles methods| MethodSel["methodSelector change event"]
        CD -->|Triggers computation| ClusterFn["ClusteringDialog._cluster()"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 4: Client-side initialization and event handling flow.*

### Key UI Components
* **Method Selector (`methodSelector`)**: Switches between key-collision (`binning`) and nearest-neighbor (`knn`) controls [main/webapp/modules/core/scripts/dialogs/clustering-dialog.js:79-92]().
* **Function Selectors**: Dropdowns for selecting specific keyers or distance functions [main/webapp/modules/core/scripts/dialogs/clustering-dialog.js:112-117]().
* **Parameter Inputs**: Dynamic inputs for n-gram size, radius, and blocking character limits [main/webapp/modules/core/scripts/dialogs/clustering-dialog.html:29-45]().

Sources: `[main/webapp/modules/core/scripts/dialogs/clustering-dialog.js:34-123]`, `[main/webapp/modules/core/scripts/dialogs/clustering-dialog.html:1-70]()`

---

# Page: Reconciliation

# Reconciliation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/wikibase/tests/src/org/openrefine/wikibase/editing/NewEntityLibraryTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/editing/NewEntityLibraryTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/exporters/QuickStatementsExporterTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/exporters/QuickStatementsExporterTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/schema/WbExpressionTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/schema/WbExpressionTest.java)
- [main/src/com/google/refine/commands/recon/ExtendDataCommand.java](main/src/com/google/refine/commands/recon/ExtendDataCommand.java)
- [main/src/com/google/refine/commands/recon/PreviewExtendDataCommand.java](main/src/com/google/refine/commands/recon/PreviewExtendDataCommand.java)
- [main/src/com/google/refine/commands/recon/ReconClearOneCellCommand.java](main/src/com/google/refine/commands/recon/ReconClearOneCellCommand.java)
- [main/src/com/google/refine/commands/recon/ReconJudgeOneCellCommand.java](main/src/com/google/refine/commands/recon/ReconJudgeOneCellCommand.java)
- [main/src/com/google/refine/commands/recon/ReconMatchSpecificTopicCommand.java](main/src/com/google/refine/commands/recon/ReconMatchSpecificTopicCommand.java)
- [main/src/com/google/refine/operations/recon/ExtendDataOperation.java](main/src/com/google/refine/operations/recon/ExtendDataOperation.java)
- [main/src/com/google/refine/operations/recon/ReconClearSimilarCellsOperation.java](main/src/com/google/refine/operations/recon/ReconClearSimilarCellsOperation.java)
- [main/src/com/google/refine/operations/recon/ReconCopyAcrossColumnsOperation.java](main/src/com/google/refine/operations/recon/ReconCopyAcrossColumnsOperation.java)
- [main/src/com/google/refine/operations/recon/ReconDiscardJudgmentsOperation.java](main/src/com/google/refine/operations/recon/ReconDiscardJudgmentsOperation.java)
- [main/src/com/google/refine/operations/recon/ReconJudgeSimilarCellsOperation.java](main/src/com/google/refine/operations/recon/ReconJudgeSimilarCellsOperation.java)
- [main/src/com/google/refine/operations/recon/ReconMarkNewTopicsOperation.java](main/src/com/google/refine/operations/recon/ReconMarkNewTopicsOperation.java)
- [main/src/com/google/refine/operations/recon/ReconMatchBestCandidatesOperation.java](main/src/com/google/refine/operations/recon/ReconMatchBestCandidatesOperation.java)
- [main/src/com/google/refine/operations/recon/ReconMatchSpecificTopicOperation.java](main/src/com/google/refine/operations/recon/ReconMatchSpecificTopicOperation.java)
- [main/src/com/google/refine/operations/recon/ReconOperation.java](main/src/com/google/refine/operations/recon/ReconOperation.java)
- [main/src/com/google/refine/operations/recon/ReconUseValuesAsIdentifiersOperation.java](main/src/com/google/refine/operations/recon/ReconUseValuesAsIdentifiersOperation.java)
- [main/tests/server/src/com/google/refine/commands/recon/GuessTypesOfColumnCommandTests.java](main/tests/server/src/com/google/refine/commands/recon/GuessTypesOfColumnCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/recon/ReconJudgeOneCellCommandTest.java](main/tests/server/src/com/google/refine/commands/recon/ReconJudgeOneCellCommandTest.java)
- [main/tests/server/src/com/google/refine/importers/WikitextImporterTests.java](main/tests/server/src/com/google/refine/importers/WikitextImporterTests.java)
- [main/tests/server/src/com/google/refine/operations/recon/ExtendDataOperationTests.java](main/tests/server/src/com/google/refine/operations/recon/ExtendDataOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/recon/ReconMarkNewTopicsOperationTests.java](main/tests/server/src/com/google/refine/operations/recon/ReconMarkNewTopicsOperationTests.java)
- [main/tests/server/src/com/google/refine/operations/recon/ReconOperationTests.java](main/tests/server/src/com/google/refine/operations/recon/ReconOperationTests.java)
- [main/webapp/modules/core/externals/suggest/css/suggest-4_3.css](main/webapp/modules/core/externals/suggest/css/suggest-4_3.css)
- [main/webapp/modules/core/scripts/reconciliation/add-standard-service-dialog.html](main/webapp/modules/core/scripts/reconciliation/add-standard-service-dialog.html)
- [main/webapp/modules/core/scripts/reconciliation/recon-dialog.html](main/webapp/modules/core/scripts/reconciliation/recon-dialog.html)
- [main/webapp/modules/core/scripts/reconciliation/recon-dialog.js](main/webapp/modules/core/scripts/reconciliation/recon-dialog.js)
- [main/webapp/modules/core/scripts/reconciliation/recon-manager.js](main/webapp/modules/core/scripts/reconciliation/recon-manager.js)
- [main/webapp/modules/core/scripts/reconciliation/standard-service-panel.html](main/webapp/modules/core/scripts/reconciliation/standard-service-panel.html)
- [main/webapp/modules/core/scripts/reconciliation/standard-service-panel.js](main/webapp/modules/core/scripts/reconciliation/standard-service-panel.js)
- [main/webapp/modules/core/scripts/util/custom-suggest.js](main/webapp/modules/core/scripts/util/custom-suggest.js)
- [main/webapp/modules/core/styles/reconciliation/standard-service-panel.css](main/webapp/modules/core/styles/reconciliation/standard-service-panel.css)
- [modules/core/src/main/java/com/google/refine/ProjectManager.java](modules/core/src/main/java/com/google/refine/ProjectManager.java)
- [modules/core/src/main/java/com/google/refine/model/recon/StandardReconConfig.java](modules/core/src/main/java/com/google/refine/model/recon/StandardReconConfig.java)
- [modules/core/src/test/java/com/google/refine/io/FileProjectManagerTests.java](modules/core/src/test/java/com/google/refine/io/FileProjectManagerTests.java)
- [modules/core/src/test/java/com/google/refine/model/recon/StandardReconConfigTests.java](modules/core/src/test/java/com/google/refine/model/recon/StandardReconConfigTests.java)

</details>



## Purpose and Scope

The Reconciliation system in OpenRefine enables users to link their data to external knowledge bases and authority files. This system helps resolve ambiguous text values by matching them against structured entities in services like Wikidata, providing confidence scores, allowing manual review of matches, and supporting data extension.

This document covers the reconciliation subsystem's architecture, user interface components, backend operations, and service management. For information about data transformation after reconciliation, see [Data Cleaning and Transformation](#3.2). For details about the extension system that provides additional reconciliation services, see [Extension System](#2.2).

## System Architecture

The reconciliation system follows a multi-layered architecture with clear separation between UI, business logic, and external service integration:

```mermaid
graph TB
    subgraph "Frontend Layer"
        ReconDialog["ReconDialog"]
        StandardServicePanel["ReconStandardServicePanel"] 
        ReconManager["ReconciliationManager"]
        CustomSuggest["CustomSuggest"]
    end
    
    subgraph "Backend Commands"
        ReconcileCommand["ReconcileCommand"]
        GuessTypesCommand["GuessTypesOfColumnCommand"]
        JudgeOneCellCommand["ReconJudgeOneCellCommand"]
    end
    
    subgraph "Operations Layer"
        ReconOperation["ReconOperation"]
        ReconProcess["ReconOperation.ReconProcess"]
        JudgeSimilarCells["ReconJudgeSimilarCellsOperation"]
        MatchSpecificTopic["ReconMatchSpecificTopicOperation"]
    end
    
    subgraph "Data Model"
        ReconConfig["ReconConfig"]
        StandardReconConfig["StandardReconConfig"] 
        Recon["Recon"]
        ReconCandidate["ReconCandidate"]
    end
    
    subgraph "External Services"
        WikidataAPI["Wikidata Reconciliation API"]
        CustomService["Custom Reconciliation Services"]
    end
    
    ReconDialog --> StandardServicePanel
    StandardServicePanel --> ReconManager
    ReconDialog --> ReconcileCommand
    ReconcileCommand --> ReconOperation
    ReconOperation --> ReconProcess
    ReconProcess --> StandardReconConfig
    StandardReconConfig --> WikidataAPI
    StandardReconConfig --> CustomService
    
    GuessTypesCommand --> WikidataAPI
    JudgeOneCellCommand --> Recon
    
    style ReconOperation fill:#e1f5fe
    style ReconManager fill:#f3e5f5
    style StandardReconConfig fill:#fff3e0
```

**Sources:** `[main/webapp/modules/core/scripts/reconciliation/recon-dialog.js:34-42]`, `[main/webapp/modules/core/scripts/reconciliation/standard-service-panel.js:34-41]`, `[main/src/com/google/refine/operations/recon/ReconOperation.java:76-91]()`

## User Workflow and Process Flow

The reconciliation process follows a structured workflow from service selection through result review:

```mermaid
flowchart TD
    Start["User selects 'Reconcile' on column"] --> ReconDialog["ReconDialog displays"]
    ReconDialog --> ServiceSelect["User selects reconciliation service"]
    ServiceSelect --> TypeGuess["GuessTypesOfColumnCommand analyzes column"]
    TypeGuess --> ConfigPanel["ReconStandardServicePanel shows"]
    ConfigPanel --> TypeSelect["User selects entity type"]
    TypeSelect --> StartRecon["User clicks 'Start Reconciling'"]
    
    StartRecon --> ReconOperation["ReconOperation.createProcess()"]
    ReconOperation --> PopulateEntries["populateEntries() filters rows"]
    PopulateEntries --> CreateJobs["createJob() for each unique value"]
    CreateJobs --> BatchProcess["batchRecon() processes jobs"]
    BatchProcess --> ServiceCall["HTTP calls to reconciliation service"]
    
    ServiceCall --> ProcessResults["Process ReconResult objects"]
    ProcessResults --> UpdateCells["Create Cell objects with Recon data"]
    UpdateCells --> ReconChange["ReconChange updates project history"]
    ReconChange --> ShowFacets["Auto-create judgment and score facets"]
    
    ShowFacets --> UserReview["User reviews matches in data table"]
    UserReview --> IndividualJudge{"Individual cell judgment?"}
    IndividualJudge -->|Yes| JudgeOneCell["ReconJudgeOneCellCommand"]
    IndividualJudge -->|No| MassJudge["Mass judgment operations"]
    
    JudgeOneCell --> Complete["Reconciliation complete"]
    MassJudge --> Complete
    
    style ReconOperation fill:#e1f5fe
    style ServiceCall fill:#fff3e0
```

**Sources:** `[main/webapp/modules/core/scripts/reconciliation/recon-dialog.js:44-84]`, `[main/src/com/google/refine/operations/recon/ReconOperation.java:94-99]()`

## Service Management and Configuration

The `ReconciliationManager` handles registration and management of reconciliation services:

| Component | Responsibility | Key Methods |
|-----------|---------------|-------------|
| `ReconciliationManager` | Service registry and lifecycle | `registerService()`, `getServiceFromUrl()`, `registerStandardService()` `[main/webapp/modules/core/scripts/reconciliation/recon-manager.js:50-63]()` |
| `StandardReconConfig` | Service configuration and job creation | `createJob()`, `batchRecon()` `[modules/core/src/main/java/com/google/refine/model/recon/StandardReconConfig.java]()` |
| `ReconStandardServicePanel` | UI for service configuration | `_guessTypes()`, `_constructUI()` `[main/webapp/modules/core/scripts/reconciliation/standard-service-panel.js:34-128]()` |

### Service Registration Process

```mermaid
sequenceDiagram
    participant User
    participant ReconDialog
    participant ReconciliationManager
    participant Service as "External Service"
    
    User->>ReconDialog: Click "Add Standard Service"
    ReconDialog->>ReconciliationManager: registerStandardService(url)
    ReconciliationManager->>Service: HTTP GET (CORS/JSON)
    alt CORS Success
        Service-->>ReconciliationManager: Service manifest
    else CORS Fails
        ReconciliationManager->>Service: HTTP GET (JSONP)
        Service-->>ReconciliationManager: Service manifest
    end
    ReconciliationManager->>ReconciliationManager: Store in standardServices array
    ReconciliationManager->>ReconciliationManager: save() to preferences
```

**Sources:** `[main/webapp/modules/core/scripts/reconciliation/recon-manager.js:65-130]`, `[main/webapp/modules/core/scripts/reconciliation/recon-dialog.js:186-212]()`

## Core Data Structures

The reconciliation system relies on several key data structures that maintain state throughout the process:

### Recon Object Structure
- **Purpose**: Stores reconciliation state for each cell (`com.google.refine.model.Recon`)
- **Key Fields**: `judgment`, `match`, `candidates`, `service`, `identifierSpace`
- **Judgments**: `None`, `Matched`, `New`, `Error`

### ReconJob and Batching
The system groups similar reconciliation requests into batches for efficiency via `ReconJob` and `StandardReconConfig`:

```mermaid
graph LR
    subgraph "Job Creation"
        CellValue["Cell: 'Barack Obama'"] --> ReconJob1["ReconJob{query:'Barack Obama'}"]
        CellValue2["Cell: 'Barack Obama'"] --> ReconJob1
        CellValue3["Cell: 'Joe Biden'"] --> ReconJob2["ReconJob{query:'Joe Biden'}"]
    end
    
    subgraph "Batch Processing"
        JobGroup1["JobGroup{job:ReconJob1, entries:[row0,row2]}"] 
        JobGroup2["JobGroup{job:ReconJob2, entries:[row1]}"]
        JobGroup1 --> BatchRecon["StandardReconConfig.batchRecon()"]
        JobGroup2 --> BatchRecon
    end
    
    subgraph "Results"
        BatchRecon --> ReconList["List<Recon>"]
        ReconList --> CellChanges["List<CellChange>"]
    end
```

**Sources:** `[main/src/com/google/refine/operations/recon/ReconOperation.java:140-161]`, `[modules/core/src/main/java/com/google/refine/model/recon/StandardReconConfig.java]()`

## UI Components and Interactions

### Standard Service Panel

The `ReconStandardServicePanel` (`[main/webapp/modules/core/scripts/reconciliation/standard-service-panel.js:34-41]()`) provides the main configuration interface defined by `[main/webapp/modules/core/scripts/reconciliation/standard-service-panel.html]()`:

| Element | Function | Implementation |
|---------|----------|---------------|
| Type Selection | Radio buttons for entity types | `_populatePanel()` creates dynamic options `[main/webapp/modules/core/scripts/reconciliation/standard-service-panel.js:147-157]()` |
| Property Mapping | Maps other columns to properties | `_populateProperties()` builds mapping table `[main/webapp/modules/core/scripts/reconciliation/standard-service-panel.js:114-114]()` |
| Auto-match Checkbox | Enables automatic high-confidence matches | Stored in user preferences `[main/webapp/modules/core/scripts/reconciliation/standard-service-panel.js:91-91]()` |
| Type Input | Manual type specification with autocomplete | Uses `CustomSuggest` for type suggestions `[main/webapp/modules/core/scripts/reconciliation/standard-service-panel.js:98-98]()` |

### Type and Property Suggestion

The system provides intelligent suggestions through the `CustomSuggest` framework (`[main/webapp/modules/core/scripts/util/custom-suggest.js:34-34]()`):

```mermaid
graph TB
    UserInput["User types in type field"] --> SuggestT["suggestT widget"]
    SuggestT --> ServiceCall["AJAX to service suggest API"]
    ServiceCall --> ResponseData["JSON response with suggestions"]
    ResponseData --> CreateItems["create_item() renders suggestions"]
    CreateItems --> UserSelect["User selects from dropdown"]
    UserSelect --> UpdateUI["fb-select event updates UI"]
```

**Sources:** `[main/webapp/modules/core/scripts/util/custom-suggest.js:124-170]`, `[main/webapp/modules/core/scripts/reconciliation/standard-service-panel.js:267-328]()`

## Backend Operations

### Primary Reconciliation Operation

The `ReconOperation` (`[main/src/com/google/refine/operations/recon/ReconOperation.java:76-91]`) orchestrates the reconciliation process via `ReconProcess`:

| Phase | Method / Class | Purpose |
|-------|--------|---------|
| Setup & Engine | `EngineDependentOperation` | Evaluates row/record constraints using `EngineConfig` `[main/src/com/google/refine/operations/recon/ReconOperation.java:83-91]()` |
| Process Execution | `ReconProcess` extends `LongRunningProcess` | Runs background batch processing of records `[main/src/com/google/refine/operations/recon/ReconOperation.java:162-168]()` |
| Result Application | `ReconChange` | Track modifications and create history entries `[main/src/com/google/refine/model/changes/ReconChange.java]()` |

### Specialized Operations

The system includes several specialized operations for post-reconciliation management:

```mermaid
graph TD
    ReconOperation["ReconOperation<br/>(Initial reconciliation)"] --> JudgeResults{"Manual Review"}
    
    JudgeResults --> JudgeSimilar["ReconJudgeSimilarCellsOperation<br/>(Apply judgment to similar values)"]
    JudgeResults --> MatchSpecific["ReconMatchSpecificTopicOperation<br/>(Match all to specific entity)"]
    JudgeResults --> MatchBest["ReconMatchBestCandidatesOperation<br/>(Auto-match high scores)"]
    JudgeResults --> DiscardJudgments["ReconDiscardJudgmentsOperation<br/>(Reset judgments)"]
    JudgeResults --> ClearData["ReconClearSimilarCellsOperation<br/>(Remove recon data)"]
    
    style ReconOperation fill:#e1f5fe
    style JudgeSimilar fill:#f3e5f5
    style MatchSpecific fill:#fff3e0
```

**Sources:** `[main/src/com/google/refine/operations/recon/ReconJudgeSimilarCellsOperation.java]`, `[main/src/com/google/refine/operations/recon/ReconMatchSpecificTopicOperation.java]`, `[main/src/com/google/refine/operations/recon/ReconMatchBestCandidatesOperation.java]()`

## Data Extension

Data extension allows users to fetch additional properties from reconciled entities into new columns using `ExtendDataOperation` (`[main/src/com/google/refine/operations/recon/ExtendDataOperation.java:74-114]`). 

- **Configuration**: Uses `DataExtensionConfig` which defines the target properties (IDs and property names) to fetch from the reconciliation service endpoint `[main/src/com/google/refine/model/recon/ReconciledDataExtensionJob.java:68-79]()`.
- **Execution**: `ExtendDataProcess` queries the service for each unique reconciled topic and populates new columns inserted at a specified index (`[main/src/com/google/refine/operations/recon/ExtendDataOperation.java:86-110]()`).

**Sources:** `[main/src/com/google/refine/operations/recon/ExtendDataOperation.java:74-114]`, `[main/tests/server/src/com/google/refine/operations/recon/ExtendDataOperationTests.java:87-134]()`

## Service Integration and Communication

### Standard Reconciliation API

OpenRefine communicates with reconciliation services using a standardized protocol:

1. **Service Discovery**: GET request to service endpoint returns manifest `[main/webapp/modules/core/scripts/reconciliation/recon-manager.js:103-111]()`.
2. **Type Guessing**: POST request to column type-guessing command (`GuessTypesOfColumnCommand`) `[main/webapp/modules/core/scripts/reconciliation/standard-service-panel.js:43-84]()`.
3. **Reconciliation**: POST with structured queries returning candidate matches via `StandardReconConfig`.
4. **Data Extension**: POST with topic IDs and property lists to fetch external properties (`ExtendDataCommand`) `[main/src/com/google/refine/commands/recon/ExtendDataCommand.java]()`.

### Default Service Configuration

The system includes built-in integration with Wikidata:

```javascript
// Default Wikidata service registration
var lang = $.i18n('core-recon/wd-recon-lang');
var url = "https://wikidata.reconci.link/"+lang+"/api";
ReconciliationManager.ensureDefaultServicePresent();
```

**Sources:** `[main/webapp/modules/core/scripts/reconciliation/recon-manager.js:182-187]()`

## Error Handling and Resilience

The reconciliation system includes robust error handling:

- **Service Timeout**: 5-second timeouts with fallback from standard JSON/CORS to JSONP `[main/webapp/modules/core/scripts/reconciliation/recon-manager.js:102-130]()`.
- **Retry Logic**: Built-in retry handling for failed service calls in `ReconOperation` batch execution groups.
- **Partial Results**: System continues processing even if individual reconciliation batches return errors.
- **Error State Preservation**: Failed reconciliations are marked with `Judgment.Error` (`[com.google.refine.model.Recon.Judgment]`).

**Sources:** `[main/webapp/modules/core/scripts/reconciliation/recon-manager.js:102-130]`, `[main/src/com/google/refine/operations/recon/ReconOperation.java:151-160]`, `[main/tests/server/src/com/google/refine/operations/recon/ReconOperationTests.java:342-406]()`

---

# Page: Faceted Browsing and Filtering

# Faceted Browsing and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/src/com/google/refine/commands/browsing/GetScatterplotCommand.java](main/src/com/google/refine/commands/browsing/GetScatterplotCommand.java)
- [main/tests/cypress/.prettierignore](main/tests/cypress/.prettierignore)
- [main/tests/cypress/.prettierrc.json](main/tests/cypress/.prettierrc.json)
- [main/tests/cypress/cypress/e2e/project/grid/column/facet/scatterplot-facet.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/facet/scatterplot-facet.cy.js)
- [main/tests/server/src/com/google/refine/browsing/facets/ListFacetTests.java](main/tests/server/src/com/google/refine/browsing/facets/ListFacetTests.java)
- [main/tests/server/src/com/google/refine/browsing/facets/RangeFacetTests.java](main/tests/server/src/com/google/refine/browsing/facets/RangeFacetTests.java)
- [main/tests/server/src/com/google/refine/browsing/facets/ScatterplotFacetTests.java](main/tests/server/src/com/google/refine/browsing/facets/ScatterplotFacetTests.java)
- [main/tests/server/src/com/google/refine/browsing/facets/TimeRangeFacetTests.java](main/tests/server/src/com/google/refine/browsing/facets/TimeRangeFacetTests.java)
- [main/tests/server/src/com/google/refine/commands/browsing/ScatterplotDrawCommandTests.java](main/tests/server/src/com/google/refine/commands/browsing/ScatterplotDrawCommandTests.java)
- [main/webapp/dependencies.json](main/webapp/dependencies.json)
- [main/webapp/modules/core/scripts/dialogs/scatterplot-dialog.js](main/webapp/modules/core/scripts/dialogs/scatterplot-dialog.js)
- [main/webapp/modules/core/scripts/facets/facet.js](main/webapp/modules/core/scripts/facets/facet.js)
- [main/webapp/modules/core/scripts/facets/list-facet.js](main/webapp/modules/core/scripts/facets/list-facet.js)
- [main/webapp/modules/core/scripts/facets/range-facet.js](main/webapp/modules/core/scripts/facets/range-facet.js)
- [main/webapp/modules/core/scripts/facets/scatterplot-facet.js](main/webapp/modules/core/scripts/facets/scatterplot-facet.js)
- [main/webapp/modules/core/scripts/facets/text-search-facet.js](main/webapp/modules/core/scripts/facets/text-search-facet.js)
- [main/webapp/modules/core/scripts/facets/timerange-facet.js](main/webapp/modules/core/scripts/facets/timerange-facet.js)
- [main/webapp/modules/core/scripts/views/data-table/menu-facets.js](main/webapp/modules/core/scripts/views/data-table/menu-facets.js)
- [main/webapp/package-lock.json](main/webapp/package-lock.json)
- [main/webapp/package.json](main/webapp/package.json)
- [modules/core/src/main/java/com/google/refine/browsing/EngineConfig.java](modules/core/src/main/java/com/google/refine/browsing/EngineConfig.java)
- [modules/core/src/main/java/com/google/refine/browsing/facets/FacetConfig.java](modules/core/src/main/java/com/google/refine/browsing/facets/FacetConfig.java)
- [modules/core/src/main/java/com/google/refine/browsing/facets/ListFacet.java](modules/core/src/main/java/com/google/refine/browsing/facets/ListFacet.java)
- [modules/core/src/main/java/com/google/refine/browsing/facets/RangeFacet.java](modules/core/src/main/java/com/google/refine/browsing/facets/RangeFacet.java)
- [modules/core/src/main/java/com/google/refine/browsing/facets/ScatterplotDrawingRowVisitor.java](modules/core/src/main/java/com/google/refine/browsing/facets/ScatterplotDrawingRowVisitor.java)
- [modules/core/src/main/java/com/google/refine/browsing/facets/ScatterplotFacet.java](modules/core/src/main/java/com/google/refine/browsing/facets/ScatterplotFacet.java)
- [modules/core/src/main/java/com/google/refine/browsing/facets/TextSearchFacet.java](modules/core/src/main/java/com/google/refine/browsing/facets/TextSearchFacet.java)
- [modules/core/src/main/java/com/google/refine/browsing/facets/TimeRangeFacet.java](modules/core/src/main/java/com/google/refine/browsing/facets/TimeRangeFacet.java)
- [modules/core/src/test/java/com/google/refine/browsing/EngineConfigTests.java](modules/core/src/test/java/com/google/refine/browsing/EngineConfigTests.java)

</details>



Faceted browsing and filtering is a core subsystem in OpenRefine that enables interactive data exploration across large datasets. The architecture couples a flexible client-side JavaScript UI [main/webapp/modules/core/scripts/facets/list-facet.js:34-54]() with a powerful server-side evaluation engine (`Engine` and `EngineConfig`) [modules/core/src/main/java/com/google/refine/browsing/Engine.java](), [modules/core/src/main/java/com/google/refine/browsing/EngineConfig.java](). This engine processes multiple concurrent facets—such as list, range, timerange, text search, and scatterplot facets—operating in either row or record mode.

---

## 1. Engine and EngineConfig Model

The core execution engine is managed by the `Engine` class [modules/core/src/main/java/com/google/refine/browsing/Engine.java](), which takes an `EngineConfig` [modules/core/src/main/java/com/google/refine/browsing/EngineConfig.java]() instance containing active facet configurations and the desired data mode (`row` vs. `record`).

### Row Mode vs. Record Mode
- **Row Mode**: Each row in the project table is evaluated independently against the active facet filters and row constraints.
- **Record Mode**: OpenRefine groups rows into logical "records" based on multi-valued cells in the first column. In record mode, a filter matches an entire record; if any row in a record satisfies the criteria (or if the record constraint holds), the entire record is included in filtered results.

```mermaid
classDiagram
    direction TB
    class Engine {
        +Project project
        +List~Facet~ facets
        +Mode mode
        +getFilteredRows() FilteredRows
        +getFilteredRecords() FilteredRecords
    }
    
    class EngineConfig {
        +String mode
        +List~FacetConfig~ facetConfigs
        +getEngine(Project project) Engine
    }
    
    class Facet {
        +getRowFilter(Engine engine) RowFilter
        +getRecordFilter(Engine engine) RecordFilter
        +computeChoices(Project project, FilteredRows filteredRows, List~Facet~ otherFacets) void
        +getJSONObject() JSONObject
    }

    EngineConfig --> Engine : "builds"
    Engine --> Facet : "contains"
```

Sources: [modules/core/src/main/java/com/google/refine/browsing/Engine.java](), [modules/core/src/main/java/com/google/refine/browsing/EngineConfig.java]()

---

## 2. Server-Side Facet Architecture and Types

OpenRefine implements several server-side facet classes under `com.google.refine.browsing.facets`. Each facet type provides filtering predicates (`RowFilter` / `RecordFilter`) and choice-counting algorithms used by the backend engine.

### Facet Types Overview

```mermaid
classDiagram
    direction TB
    class FacetConfig {
        <<interface>>
        +createFacet(JSONObject json) Facet
    }
    
    FacetConfig <|-- ListFacetConfig
    FacetConfig <|-- RangeFacetConfig
    FacetConfig <|-- TimeRangeFacetConfig
    FacetConfig <|-- TextSearchFacetConfig
    FacetConfig <|-- ScatterplotFacetConfig

    class ListFacet {
        +String columnName
        +Evaluable expression
        +List~SelectedValue~ selection
        +boolean invert
    }
    
    class RangeFacet {
        +String columnName
        +Evaluable expression
        +double from
        +double to
    }

    class TimeRangeFacet {
        +String columnName
        +Evaluable expression
        +long from
        +long to
    }

    class TextSearchFacet {
        +String columnName
        +String query
        +boolean caseSensitive
        +String mode
    }

    class ScatterplotFacet {
        +String columnNameX
        +String columnNameY
        +double fromX, toX, fromY, toY
    }
```

Sources: [modules/core/src/main/java/com/google/refine/browsing/facets/ListFacet.java](), [modules/core/src/main/java/com/google/refine/browsing/facets/RangeFacet.java](), [modules/core/src/main/java/com/google/refine/browsing/facets/TimeRangeFacet.java](), [modules/core/src/main/java/com/google/refine/browsing/facets/TextSearchFacet.java](), [modules/core/src/main/java/com/google/refine/browsing/facets/ScatterplotFacet.java]()

1. **List Facet (`ListFacet`)**: Computes distinct values resulting from an expression applied to a column, tracking choice frequencies, blank values, error values, and selection states. Supports inclusion/exclusion via inversion [main/webapp/modules/core/scripts/facets/list-facet.js:34-100]().
2. **Range Facet (`RangeFacet`)**: Analyzes numeric distributions across rows, integrating with a histogram index (`NumericBinIndex`) and slider range limits (`from`, `to`) [main/webapp/modules/core/scripts/facets/range-facet.js:34-111]().
3. **Time Range Facet (`TimeRangeFacet`)**: Specialized for temporal data, parsing date/time values into numeric timestamps and supplying histogram visualizations over time bins [main/webapp/modules/core/scripts/facets/timerange-facet.js:34-109]().
4. **Text Search Facet (`TextSearchFacet`)**: Provides substring or regular expression matching against column values with case-sensitivity controls [main/webapp/modules/core/scripts/facets/text-search-facet.js:34-78]().
5. **Scatterplot Facet (`ScatterplotFacet`)**: Evaluates two numeric expressions across rows to plot and filter 2D coordinate spaces, rendering PNG thumbnails via `GetScatterplotCommand` [main/src/com/google/refine/commands/browsing/GetScatterplotCommand.java:64-123](), [main/webapp/modules/core/scripts/facets/scatterplot-facet.js:34-80]().

Sources: [modules/core/src/main/java/com/google/refine/browsing/facets/ListFacet.java](), [modules/core/src/main/java/com/google/refine/browsing/facets/RangeFacet.java](), [modules/core/src/main/java/com/google/refine/browsing/facets/TimeRangeFacet.java](), [modules/core/src/main/java/com/google/refine/browsing/facets/TextSearchFacet.java](), [modules/core/src/main/java/com/google/refine/browsing/facets/ScatterplotFacet.java](), [main/src/com/google/refine/commands/browsing/GetScatterplotCommand.java:64-123]()

---

## 3. Client-Side Facet UI and Interaction Workflow

Facets are initiated from the data grid column header menus (`menu-facets.js`) [main/webapp/modules/core/scripts/views/data-table/menu-facets.js:34-102]() and managed within the browsing engine interface (`ui.browsingEngine`).

### Natural Language Space to Code Entity Space Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User Clicks Text Facet in Column Menu"] --> B["User Selects or Unselects Choices in Facet Sidebar"]
        C["User Adjusts Range Slider or Zooms Scatterplot"] --> D["User Resets or Deletes Facet"]
    end

    subgraph "CodeEntitySpace"
        E["DataTableColumnHeaderUI.extendMenu() \n main/webapp/modules/core/scripts/views/data-table/menu-facets.js"] --> F["Engine.addFacet() \n main/webapp/modules/core/scripts/facets/list-facet.js"]
        F --> G["ListFacet._updateRest() \n com.google.refine.browsing.Engine"]
        G --> H["GetScatterplotCommand.doGet() \n main/src/com/google/refine/commands/browsing/GetScatterplotCommand.java"]
        H --> I["ScatterplotFacet.updateState() \n main/webapp/modules/core/scripts/facets/scatterplot-facet.js"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> I
```

Sources: [main/webapp/modules/core/scripts/views/data-table/menu-facets.js:34-102](), [main/webapp/modules/core/scripts/facets/list-facet.js:34-60](), [main/src/com/google/refine/commands/browsing/GetScatterplotCommand.java:69-96](), [main/webapp/modules/core/scripts/facets/scatterplot-facet.js:34-45]()

---

## 4. Execution Data Flow

When a user interacts with any facet, the client updates its internal JSON configuration and triggers an asynchronous server request containing the serialized `EngineConfig`.

```mermaid
sequenceDiagram
    participant User as "User UI"
    participant FacetUI as "Facet Class (e.g. ListFacet)"
    participant EngineUI as "ui.browsingEngine"
    participant Server as "Command Endpoint (e.g. GetScatterplotCommand)"
    participant JavaEngine as "com.google.refine.browsing.Engine"

    User->>FacetUI: Interacts with Facet (Click / Filter / Range)
    FacetUI->>EngineUI: Triggers _updateRest()
    EngineUI->>Server: HTTP GET/POST with engine JSON config
    Server->>JavaEngine: EngineConfig.reconstruct(json)
    JavaEngine->>JavaEngine: Evaluate Row/Record Filters & Compute Choices
    Server->>EngineUI: Returns JSON Facet States & Filtered Counts
    EngineUI->>FacetUI: updateState(data)
    FacetUI->>FacetUI: render() / DOM Refresh
```

Sources: [main/webapp/modules/core/scripts/facets/list-facet.js:56-60](), [main/webapp/modules/core/scripts/facets/range-facet.js:122-181](), [main/src/com/google/refine/commands/browsing/GetScatterplotCommand.java:69-96]()

---

# Page: Data Export

# Data Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/src/com/google/refine/commands/project/ExportRowsCommand.java](main/src/com/google/refine/commands/project/ExportRowsCommand.java)
- [main/src/com/google/refine/exporters/CsvExporter.java](main/src/com/google/refine/exporters/CsvExporter.java)
- [main/src/com/google/refine/exporters/HtmlTableExporter.java](main/src/com/google/refine/exporters/HtmlTableExporter.java)
- [main/src/com/google/refine/exporters/TemplatingExporter.java](main/src/com/google/refine/exporters/TemplatingExporter.java)
- [main/src/com/google/refine/exporters/XlsExporter.java](main/src/com/google/refine/exporters/XlsExporter.java)
- [main/src/com/google/refine/exporters/sql/SqlCreateBuilder.java](main/src/com/google/refine/exporters/sql/SqlCreateBuilder.java)
- [main/src/com/google/refine/exporters/sql/SqlData.java](main/src/com/google/refine/exporters/sql/SqlData.java)
- [main/src/com/google/refine/exporters/sql/SqlExporter.java](main/src/com/google/refine/exporters/sql/SqlExporter.java)
- [main/src/com/google/refine/exporters/sql/SqlExporterException.java](main/src/com/google/refine/exporters/sql/SqlExporterException.java)
- [main/src/com/google/refine/exporters/sql/SqlInsertBuilder.java](main/src/com/google/refine/exporters/sql/SqlInsertBuilder.java)
- [main/tests/cypress/cypress/e2e/project/project-header/export_project.cy.js](main/tests/cypress/cypress/e2e/project/project-header/export_project.cy.js)
- [main/tests/server/src/com/google/refine/exporters/CsvExporterTests.java](main/tests/server/src/com/google/refine/exporters/CsvExporterTests.java)
- [main/tests/server/src/com/google/refine/exporters/TsvExporterTests.java](main/tests/server/src/com/google/refine/exporters/TsvExporterTests.java)
- [main/tests/server/src/com/google/refine/exporters/XlsExporterTests.java](main/tests/server/src/com/google/refine/exporters/XlsExporterTests.java)
- [main/tests/server/src/com/google/refine/exporters/XlsxExporterTests.java](main/tests/server/src/com/google/refine/exporters/XlsxExporterTests.java)
- [main/tests/server/src/com/google/refine/exporters/sql/SqlExporterTests.java](main/tests/server/src/com/google/refine/exporters/sql/SqlExporterTests.java)
- [main/tests/server/src/com/google/refine/expr/util/JsonValueConverterTests.java](main/tests/server/src/com/google/refine/expr/util/JsonValueConverterTests.java)
- [main/webapp/modules/core/scripts/dialogs/clustering-dialog.html](main/webapp/modules/core/scripts/dialogs/clustering-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/clustering-dialog.js](main/webapp/modules/core/scripts/dialogs/clustering-dialog.js)
- [main/webapp/modules/core/scripts/dialogs/custom-tabular-exporter-dialog.html](main/webapp/modules/core/scripts/dialogs/custom-tabular-exporter-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/custom-tabular-exporter-dialog.js](main/webapp/modules/core/scripts/dialogs/custom-tabular-exporter-dialog.js)
- [main/webapp/modules/core/scripts/dialogs/export-project-dialog.html](main/webapp/modules/core/scripts/dialogs/export-project-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/expression-preview-dialog.html](main/webapp/modules/core/scripts/dialogs/expression-preview-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/scatterplot-dialog.html](main/webapp/modules/core/scripts/dialogs/scatterplot-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/sql-exporter-dialog.html](main/webapp/modules/core/scripts/dialogs/sql-exporter-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/sql-exporter-dialog.js](main/webapp/modules/core/scripts/dialogs/sql-exporter-dialog.js)
- [main/webapp/modules/core/scripts/dialogs/templating-exporter-dialog.html](main/webapp/modules/core/scripts/dialogs/templating-exporter-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/templating-exporter-dialog.js](main/webapp/modules/core/scripts/dialogs/templating-exporter-dialog.js)
- [main/webapp/modules/core/scripts/project/exporters.js](main/webapp/modules/core/scripts/project/exporters.js)
- [main/webapp/modules/core/styles/dialogs/clustering-dialog.css](main/webapp/modules/core/styles/dialogs/clustering-dialog.css)
- [modules/core/src/main/java/com/google/refine/exporters/ExporterException.java](modules/core/src/main/java/com/google/refine/exporters/ExporterException.java)

</details>



## Purpose and Scope

This document details the data export architecture in OpenRefine. It covers the client-side exporter registry and dialog controllers, the server-side HTTP command pipeline (`ExportRowsCommand`), specific stream and writer exporters (CSV/TSV, Excel/ODS, HTML, and custom templating), SQL statement generation via `SqlCreateBuilder` and `SqlInsertBuilder`, and full project archive exports.

---

## 1. Client-Side Export Architecture and UI

The export feature set is initialized on the client via `ExporterManager` `[main/webapp/modules/core/scripts/project/exporters.js:32]`, which populates the export dropdown menu with standard formats and custom exporter dialogs `[main/webapp/modules/core/scripts/project/exporters.js:40-93]`.

```mermaid
graph TD
  A["User Click Exporter Button"] --> B["ExporterManager.MenuItems"]
  B --> C{"Export Type"}
  C -->|CSV/TSV/HTML/Excel| D["ExporterManager.handlers.exportRows()"]
  C -->|Custom Tabular| E["CustomTabularExporterDialog"]
  C -->|SQL Export| F["SqlExporterDialog"]
  C -->|Templating| G["TemplatingExporterDialog"]
  C -->|Project Archive| H["ExporterManager.handlers.exportProjectToLocal()"]
  
  D --> I["ExportRowsCommand"]
  E --> I
  F --> I
  G --> I
  H --> J["ExportProjectCommand"]

  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
  style G fill:none,stroke:#000,stroke-width:2px
  style I fill:none,stroke:#000,stroke-width:2px
```
*Sources: `main/webapp/modules/core/scripts/project/exporters.js`*

When a standard format (e.g., CSV, TSV, XLS, XLSX, ODS) is selected, `ExporterManager.prepareExportRowsForm()` constructs a dynamic hidden HTML `form` containing project ID, engine filtering state, formatting options, and a CSRF token, then submits it directly to the backend `[main/webapp/modules/core/scripts/project/exporters.js:146-172]`.

Custom exporters spawn dedicated modal dialogs:
- **Custom Tabular Exporter**: Managed by `CustomTabularExporterDialog` `[main/webapp/modules/core/scripts/dialogs/custom-tabular-exporter-dialog.js:34]`, allowing column selection/ordering, reconciliation rendering settings, and date formatting.
- **SQL Exporter**: Managed by `SqlExporterDialog` `[main/webapp/modules/core/scripts/dialogs/sql-exporter-dialog.js:30]`, mapping project columns to SQL data types, sizes, default values, and nullability rules.
- **Templating Exporter**: Managed by `TemplatingExporterDialog` `[main/webapp/modules/core/scripts/dialogs/templating-exporter-dialog.js:34]`, providing real-time debounced preview generation against `command/core/export-rows/preview.txt`.

*Sources: `main/webapp/modules/core/scripts/project/exporters.js`, `main/webapp/modules/core/scripts/dialogs/custom-tabular-exporter-dialog.js`, `main/webapp/modules/core/scripts/dialogs/sql-exporter-dialog.js`, `main/webapp/modules/core/scripts/dialogs/templating-exporter-dialog.js`*

---

## 2. HTTP Export Command Pipeline (`ExportRowsCommand`)

The primary backend endpoint for data export is handled by `ExportRowsCommand` `[main/src/com/google/refine/commands/project/ExportRowsCommand.java:65]`, mapped under `/command/core/export-rows/*`.

```mermaid
graph TD
  sub:Client["Client Side (JavaScript)"]
    JSForm["Form POST Request"]
  end

  sub:Server["Java Backend (Servlet / Command)"]
    RC["ExportRowsCommand.doPost()"]
    CSRF["hasValidCSRFToken()"]
    Reg["ExporterRegistry.getExporter(format)"]
    ExpExec{"Exporter Type?"}
    WExp["WriterExporter.export()"]
    SExp["StreamExporter.export()"]
  end

  JSForm --> RC
  RC --> CSRF
  CSRF -->|Valid| Reg
  Reg --> ExpExec
  ExpExec -->|WriterExporter| WExp
  ExpExec -->|StreamExporter| SExp

  style RC fill:none,stroke:#000,stroke-width:2px
  style Reg fill:none,stroke:#000,stroke-width:2px
  style WExp fill:none,stroke:#000,stroke-width:2px
  style SExp fill:none,stroke:#000,stroke-width:2px
```
*Sources: `main/src/com/google/refine/commands/project/ExportRowsCommand.java`*

### Request Lifecycle in `ExportRowsCommand`
1. **CSRF Verification**: `doPost` requires and validates a CSRF token to prevent expression evaluation exploits `[main/src/com/google/refine/commands/project/ExportRowsCommand.java:86-89]`.
2. **Engine & Project Resolution**: Extracts target project and browsing engine constraints (facets, sorting) from request parameters `[main/src/com/google/refine/commands/project/ExportRowsCommand.java:94-96]`.
3. **Exporter Dispatch**: Looks up the target format via `ExporterRegistry.getExporter(format)` `[main/src/com/google/refine/commands/project/ExportRowsCommand.java:98-99]`. If unmapped, defaults to a tab-separated `CsvExporter` `[main/src/com/google/refine/commands/project/ExportRowsCommand.java:100-102]`.
4. **Header Configuration**: Sets `Content-Type`, security policies (`Content-Security-Policy: script-src 'none'`), and `Content-Disposition` attachment headers with RFC 5987 filename encoding support `[main/src/com/google/refine/commands/project/ExportRowsCommand.java:104-128]`.
5. **Delegation**: Distinguishes between `WriterExporter` (text/character streams) and `StreamExporter` (binary byte streams) to stream output directly to the HTTP response `[main/src/com/google/refine/commands/project/ExportRowsCommand.java:131-148]`.

*Sources: `main/src/com/google/refine/commands/project/ExportRowsCommand.java`*

---

## 3. Tabular and Spreadsheet Exporters

### CSV / TSV Exporters (`CsvExporter`)
`CsvExporter` implements `WriterExporter` `[main/src/com/google/refine/exporters/CsvExporter.java:58]` and uses the Univocity parsers library (`CsvWriter` and `TsvWriter`) to handle tabular serialization.
- **Configuration**: Parses JSON configuration parameters (`separator`, `lineSeparator`, `quoteAll`) from request properties `[main/src/com/google/refine/exporters/CsvExporter.java:74-97]`.
- **Serialization Stream**: Uses a callback `TabularSerializer` implementation to convert rows and cell values into streamable text outputs `[main/src/com/google/refine/exporters/CsvExporter.java:138-157]`.

### Excel and ODS Exporters (`XlsExporter`)
`XlsExporter` implements `StreamExporter` `[main/src/com/google/refine/exporters/XlsExporter.java:60]` utilizing Apache POI to generate spreadsheets:
- **Binary Excel (`.xls`)**: Uses `HSSFWorkbook` (Excel 97-2003 format).
- **OOXML Excel (`.xlsx`)**: Uses streaming `SXSSFWorkbook` to handle large datasets efficiently without memory exhaustion.
- **Data Typing**: Inspects cell contents (`CellData`), mapping numbers, booleans, dates (`OffsetDateTime` converted via `ParsingUtilities.offsetDateTimeToCalendar()`), and hyperlink URLs to native spreadsheet cell structures `[main/src/com/google/refine/exporters/XlsExporter.java:119-148]`.

*Sources: `main/src/com/google/refine/exporters/CsvExporter.java`, `main/src/com/google/refine/exporters/XlsExporter.java`*

---

## 4. Templating and HTML Exporters

- **HTML Table Exporter (`HtmlTableExporter`)**: Outputs project data formatted as a standard HTML `<table>`, wrapping rows and column headers with proper escaping.
- **Templating Exporter (`TemplatingExporter`)**: Allows users to define custom prefix, row template, row separator, and suffix blocks. Expression evaluation uses GREL syntax within template tags (`{{...}}`).
- **Live Preview Integration**: The templating dialog asynchronously calls `command/core/export-rows/preview.txt` with `preview=true` and a row limit to render syntax feedback in real time `[main/webapp/modules/core/scripts/dialogs/templating-exporter-dialog.js:130-154]`.

*Sources: `main/webapp/modules/core/scripts/dialogs/templating-exporter-dialog.js`*

---

## 5. SQL Exporters and Builders

The SQL export feature translates project columns and row data into executable SQL `CREATE TABLE` and `INSERT INTO` statements via dedicated builder classes.

```mermaid
graph TD
  A["SqlExporter"] --> B["SqlCreateBuilder"]
  A --> C["SqlInsertBuilder"]
  
  B -->|getCreateSQL()| D["DROP / CREATE TABLE Statements"]
  C -->|getInsertSQL()| E["INSERT INTO Statements"]
  
  sub:Options["SQL Options Map"]
    F["Column Types (VARCHAR, INT, NUMERIC, DATE)"]
    G["Nullability & Default Values"]
    H["Trim Column Names & Quote Handling"]
  end
  
  F --> B
  F --> C
  G --> B
  G --> C
  H --> B

  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
```
*Sources: `main/src/com/google/refine/exporters/sql/SqlCreateBuilder.java`, `main/src/com/google/refine/exporters/sql/SqlInsertBuilder.java`*

### Key Classes
- **`SqlCreateBuilder`**: Constructs the table schema definition. It processes column type selections (`VARCHAR`, `TEXT`, `INT`, `NUMERIC`, `CHAR`, `DATE`, `TIMESTAMP`), configures size constraints, handles default values, and optionally prepends `DROP TABLE IF EXISTS` statements `[main/src/com/google/refine/exporters/sql/SqlCreateBuilder.java:60-160]`.
- **`SqlInsertBuilder`**: Iterates over project rows, validating cell values against target column data types (e.g., ensuring numeric strings match `NUMERIC` or `INT` requirements), escaping quotes (`''`), and handling null values with fallback defaults or empty string conversions `[main/src/com/google/refine/exporters/sql/SqlInsertBuilder.java:78-172]`.
- **`SqlExporterException`**: Thrown when a cell value is incompatible with the declared SQL column type `[main/src/com/google/refine/exporters/sql/SqlInsertBuilder.java:137]`.

*Sources: `main/src/com/google/refine/exporters/sql/SqlCreateBuilder.java`, `main/src/com/google/refine/exporters/sql/SqlInsertBuilder.java`*

---

## 6. Project Archive Export

In addition to tabular data and documents, OpenRefine supports exporting the entire project workspace as a bundled archive.
- **Trigger**: Invoked via `ExporterManager.handlers.exportProjectToLocal()` `[main/webapp/modules/core/scripts/project/exporters.js:174]`.
- **Endpoint**: Posts to `command/core/export-project/{name}.openrefine.tar.gz` `[main/webapp/modules/core/scripts/project/exporters.js:180]`.
- **Payload**: Bundles project metadata, column models, history logs, and row data into a compressed tarball archive for backup or migration across OpenRefine instances.

*Sources: `main/webapp/modules/core/scripts/project/exporters.js`*

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/src/com/google/refine/commands/workspace/GetAllProjectMetadataCommand.java](main/src/com/google/refine/commands/workspace/GetAllProjectMetadataCommand.java)
- [main/webapp/modules/core/MOD-INF/controller.js](main/webapp/modules/core/MOD-INF/controller.js)
- [main/webapp/modules/core/about.html](main/webapp/modules/core/about.html)
- [main/webapp/modules/core/about.js](main/webapp/modules/core/about.js)
- [main/webapp/modules/core/error.vt](main/webapp/modules/core/error.vt)
- [main/webapp/modules/core/index.vt](main/webapp/modules/core/index.vt)
- [main/webapp/modules/core/preferences.vt](main/webapp/modules/core/preferences.vt)
- [main/webapp/modules/core/project.vt](main/webapp/modules/core/project.vt)
- [main/webapp/modules/core/scripts/index.js](main/webapp/modules/core/scripts/index.js)
- [main/webapp/modules/core/scripts/index/edit-metadata-dialog.js](main/webapp/modules/core/scripts/index/edit-metadata-dialog.js)
- [main/webapp/modules/core/scripts/index/open-project-ui.js](main/webapp/modules/core/scripts/index/open-project-ui.js)
- [main/webapp/modules/core/scripts/preferences.js](main/webapp/modules/core/scripts/preferences.js)
- [main/webapp/modules/core/scripts/project.js](main/webapp/modules/core/scripts/project.js)
- [main/webapp/modules/core/scripts/project/browsing-engine.js](main/webapp/modules/core/scripts/project/browsing-engine.js)
- [main/webapp/modules/core/scripts/project/edit-metadata-dialog.html](main/webapp/modules/core/scripts/project/edit-metadata-dialog.html)
- [main/webapp/modules/core/scripts/project/process-panel.js](main/webapp/modules/core/scripts/project/process-panel.js)
- [main/webapp/modules/core/scripts/project/progress-panel.html](main/webapp/modules/core/scripts/project/progress-panel.html)
- [main/webapp/modules/core/styles/project.css](main/webapp/modules/core/styles/project.css)

</details>



This document provides a high-level overview of OpenRefine's web-based user interface architecture and introduces its child pages. OpenRefine's interface is divided into two primary modes: a project management home interface (`index.vt`) and a data-wrangling project workspace interface (`project.vt`). 

For details on specific UI subsystems, refer to the child pages listed below:
- **4.1** [Client-Side Architecture](#4.1) — JavaScript frontend architecture, Velocity templates, dependencies, and core utilities.
- **4.2** [Project Management Interface](#4.2) — Project creation, import sources, workspace project listing, tags, and metadata.
- **4.3** [Data Grid Interface](#4.3) — Data table view, cell UI/renderers, column headers, sorting, and pagination.
- **4.4** [Column Operations and History](#4.4) — Column menus, transformation dialogs, process panels, and undo/redo history.
- **4.5** [Internationalization](#4.5) — Translation JSON files, property bundles, language settings, and `i18n.js`.

---

## UI Architecture Overview

OpenRefine utilizes a hybrid client-server architecture where the Java backend (`RefineServlet` and Butterfly modules) serves HTML templates compiled via Velocity, and the client-side JavaScript (`project.js`, `index.js`) executes asynchronous commands (`command/core/*`) against the server.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Server["RefineServlet Backend"]
        Templates["Velocity Templates"]
        ClientJS["JavaScript Frontend"]
        ChildUIs["Child UI Modules"]
    end

    subgraph "Code Entity Space"
        RS["com.google.refine.RefineServlet<br/>(main/webapp/modules/core/MOD-INF/controller.js)"]
        VT1["index.vt<br/>(main/webapp/modules/core/index.vt)"]
        VT2["project.vt<br/>(main/webapp/modules/core/project.vt)"]
        JS1["index.js<br/>(main/webapp/modules/core/scripts/index.js)"]
        JS2["project.js<br/>(main/webapp/modules/core/scripts/project.js)"]
        OPUI["Refine.OpenProjectUI<br/>(main/webapp/modules/core/scripts/index/open-project-ui.js)"]
    end

    Server --> RS
    Templates --> VT1
    Templates --> VT2
    ClientJS --> JS1
    ClientJS --> JS2
    ChildUIs --> OPUI
```

**Sources:** [main/webapp/modules/core/MOD-INF/controller.js:39-51](), [main/webapp/modules/core/index.vt:34-80](), [main/webapp/modules/core/project.vt:34-93]()

---

## 4.1 Client-Side Architecture

The client-side architecture revolves around modular JavaScript files loaded via dependency configurations (`dependencies.json`) and injected into Velocity templates (`index.vt` and `project.vt`). The global `Refine` namespace manages shared utilities, CSRF protection wrappers (`Refine.wrapCSRF` and `Refine.postCSRF`), and lifecycle resizing functions (`resizeAll()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        Namespace["Refine Namespace"]
        DomUtils["DOM Bindings"]
        DialogSys["Dialog System"]
    end

    subgraph "Code Entity Space"
        RN["Refine<br/>(main/webapp/modules/core/scripts/project.js:38)"]
        DU["DOM.bind()<br/>(main/webapp/modules/core/scripts/project.js:150)"]
        DS["DialogSystem<br/>(main/webapp/modules/core/scripts/project/edit-metadata-dialog.js:104)"]
    end

    Namespace --> RN
    DomUtils --> DU
    DialogSys --> DS
```

For full details on dependency loading, the `Refine` namespace, dialog mechanisms, and DOM helpers, see [Client-Side Architecture](#4.1).

**Sources:** [main/webapp/modules/core/scripts/project.js:34-65](), [main/webapp/modules/core/scripts/project.js:150-151](), [main/webapp/modules/core/scripts/project/edit-metadata-dialog.js:100-106]()

---

## 4.2 Project Management Interface

The project management interface (`index.vt`) handles workspace navigation, opening existing projects, tagging, searching, and project creation. Managed by `Refine.OpenProjectUI`, it communicates with backend commands such as `get-all-project-metadata`, `set-project-tags`, and `delete-project`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ProjectManager["Open Project UI"]
        MetadataDialog["Metadata Editor"]
    end

    subgraph "Code EntitySpace"
        OPU["Refine.OpenProjectUI<br/>(main/webapp/modules/core/scripts/index/open-project-ui.js:34)"]
        EMD["EditMetadataDialog<br/>(main/webapp/modules/core/scripts/index/edit-metadata-dialog.js:3)"]
    end

    ProjectManager --> OPU
    MetadataDialog --> EMD
```

For details on project creation flows, import parsers, tag management, and metadata dialogs, see [Project Management Interface](#4.2).

**Sources:** [main/webapp/modules/core/scripts/index/open-project-ui.js:34-65](), [main/webapp/modules/core/scripts/index/edit-metadata-dialog.js:3-96]()

---

## 4.3 Data Grid Interface

The data grid interface renders tabular data within the workspace via `DataTableView`. It coordinates cell renderers, column headers, sorting, pagination, and dynamic grid resizing alongside the `BrowsingEngine` facet panel.

For complete coverage of the data table view, cell interactions, and rendering mechanics, see [Data Grid Interface](#4.3).

**Sources:** [main/webapp/modules/core/scripts/project.js:123-175](), [main/webapp/modules/core/project.vt:79-88]()

---

## 4.4 Column Operations and History

Column menus, transformation dialogs, and asynchronous background actions are coordinated through the `ProcessPanel` and history panels. The `ProcessPanel` polls for active background processes using `get-processes` and renders progress bars and undo notifications.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ProcessTracker["Process Tracking Panel"]
        HistoryManager["Undo/Redo History"]
    end

    subgraph "Code Entity Space"
        PP["ProcessPanel<br/>(main/webapp/modules/core/scripts/project/process-panel.js:34)"]
        HP["HistoryPanel<br/>(main/webapp/modules/core/scripts/project.js:174)"]
    end

    ProcessTracker --> PP
    HistoryManager --> HP
```

For details on the column menu system, transformation dialogs, and the undo/redo model, see [Column Operations and History](#4.4).

**Sources:** [main/webapp/modules/core/scripts/project/process-panel.js:34-63](), [main/webapp/modules/core/scripts/project.js:174]()

---

## 4.5 Internationalization

Internationalization across the OpenRefine interface is driven by `I18NUtil` combined with `jquery.i18n`. Translation strings are loaded from localization JSON files and property bundles via commands like `LoadLanguageCommand`.

For details on translation files, language configuration, and `i18n.js`, see [Internationalization](#4.5).

**Sources:** [main/webapp/modules/core/scripts/project.js:40](), [main/webapp/modules/core/scripts/index.js:40]()

---

# Page: Client-Side Architecture

# Client-Side Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/src/com/google/refine/commands/workspace/GetAllProjectMetadataCommand.java](main/src/com/google/refine/commands/workspace/GetAllProjectMetadataCommand.java)
- [main/tests/cypress/.prettierignore](main/tests/cypress/.prettierignore)
- [main/tests/cypress/.prettierrc.json](main/tests/cypress/.prettierrc.json)
- [main/webapp/dependencies.json](main/webapp/dependencies.json)
- [main/webapp/modules/core/MOD-INF/controller.js](main/webapp/modules/core/MOD-INF/controller.js)
- [main/webapp/modules/core/about.html](main/webapp/modules/core/about.html)
- [main/webapp/modules/core/about.js](main/webapp/modules/core/about.js)
- [main/webapp/modules/core/error.vt](main/webapp/modules/core/error.vt)
- [main/webapp/modules/core/images/favicon.png](main/webapp/modules/core/images/favicon.png)
- [main/webapp/modules/core/index.vt](main/webapp/modules/core/index.vt)
- [main/webapp/modules/core/preferences.vt](main/webapp/modules/core/preferences.vt)
- [main/webapp/modules/core/project.vt](main/webapp/modules/core/project.vt)
- [main/webapp/modules/core/scripts/dialogs/scatterplot-dialog.js](main/webapp/modules/core/scripts/dialogs/scatterplot-dialog.js)
- [main/webapp/modules/core/scripts/facets/facet.js](main/webapp/modules/core/scripts/facets/facet.js)
- [main/webapp/modules/core/scripts/facets/list-facet.js](main/webapp/modules/core/scripts/facets/list-facet.js)
- [main/webapp/modules/core/scripts/facets/range-facet.js](main/webapp/modules/core/scripts/facets/range-facet.js)
- [main/webapp/modules/core/scripts/facets/scatterplot-facet.js](main/webapp/modules/core/scripts/facets/scatterplot-facet.js)
- [main/webapp/modules/core/scripts/facets/text-search-facet.js](main/webapp/modules/core/scripts/facets/text-search-facet.js)
- [main/webapp/modules/core/scripts/facets/timerange-facet.js](main/webapp/modules/core/scripts/facets/timerange-facet.js)
- [main/webapp/modules/core/scripts/index.js](main/webapp/modules/core/scripts/index.js)
- [main/webapp/modules/core/scripts/index/create-project-ui-source-selection.html](main/webapp/modules/core/scripts/index/create-project-ui-source-selection.html)
- [main/webapp/modules/core/scripts/index/edit-metadata-dialog.js](main/webapp/modules/core/scripts/index/edit-metadata-dialog.js)
- [main/webapp/modules/core/scripts/index/open-project-ui.js](main/webapp/modules/core/scripts/index/open-project-ui.js)
- [main/webapp/modules/core/scripts/preferences.js](main/webapp/modules/core/scripts/preferences.js)
- [main/webapp/modules/core/scripts/project.js](main/webapp/modules/core/scripts/project.js)
- [main/webapp/modules/core/scripts/project/browsing-engine.js](main/webapp/modules/core/scripts/project/browsing-engine.js)
- [main/webapp/modules/core/scripts/project/edit-metadata-dialog.html](main/webapp/modules/core/scripts/project/edit-metadata-dialog.html)
- [main/webapp/modules/core/scripts/project/process-panel.js](main/webapp/modules/core/scripts/project/process-panel.js)
- [main/webapp/modules/core/scripts/project/progress-panel.html](main/webapp/modules/core/scripts/project/progress-panel.html)
- [main/webapp/modules/core/scripts/views/data-table/menu-facets.js](main/webapp/modules/core/scripts/views/data-table/menu-facets.js)
- [main/webapp/modules/core/styles/index.css](main/webapp/modules/core/styles/index.css)
- [main/webapp/modules/core/styles/index/create-project-ui.css](main/webapp/modules/core/styles/index/create-project-ui.css)
- [main/webapp/modules/core/styles/index/default-importing-file-selection-panel.css](main/webapp/modules/core/styles/index/default-importing-file-selection-panel.css)
- [main/webapp/modules/core/styles/index/default-importing-parsing-panel.css](main/webapp/modules/core/styles/index/default-importing-parsing-panel.css)
- [main/webapp/modules/core/styles/jquery-ui-overrides.css](main/webapp/modules/core/styles/jquery-ui-overrides.css)
- [main/webapp/modules/core/styles/project.css](main/webapp/modules/core/styles/project.css)
- [main/webapp/package-lock.json](main/webapp/package-lock.json)
- [main/webapp/package.json](main/webapp/package.json)

</details>



This document describes OpenRefine's client-side JavaScript architecture, including application entry points, Velocity templates, frontend package dependencies, the `Refine` namespace, global state management, component lifecycles, and DOM/menu utilities. This covers the browser-based user interface layer that communicates with the Java backend server via HTTP commands.

For information about the server-side architecture, see [Architecture](#2). For details about specific UI components like the data grid, see [Data Grid Interface](#4.3).

## Application Entry Points and Velocity Templates

OpenRefine serves its frontend through server-side Velocity templates (`.vt`) rendered via butterfly controllers [main/webapp/modules/core/MOD-INF/controller.js:39-51](). There are two primary client-side applications with distinct entry points and templates:

1. **Home Page / Project Management Application**: Uses [index.vt]() combined with [index.js]() [main/webapp/modules/core/scripts/index.js:36-38](). It manages action areas such as project creation and the open project list.
2. **Project Data Editor Application**: Uses [project.vt]() combined with [project.js]() [main/webapp/modules/core/scripts/project.js:34-36](). It initializes the main data grid, browsing facets, history panel, and toolbar controls.

```mermaid
graph TB
    Browser["Browser Request"] --> Controller["controller.js templatedFiles"]
    Controller --> IndexVT["index.vt"]
    Controller --> ProjectVT["project.vt"]
    
    IndexVT --> IndexJS["index.js"]
    ProjectVT --> ProjectJS["project.js"]
    
    IndexJS --> ActionAreas["Refine.actionAreas[]"]
    ProjectJS --> InitializeUI["initializeUI(uiState)"]
    InitializeUI --> BrowsingEngine["BrowsingEngine"]
    InitializeUI --> DataTableView["DataTableView"]
    InitializeUI --> HistoryPanel["HistoryPanel"]
```
Sources: [main/webapp/modules/core/MOD-INF/controller.js:39-51](), [main/webapp/modules/core/index.vt](), [main/webapp/modules/core/project.vt](), [main/webapp/modules/core/scripts/index.js:36-38](), [main/webapp/modules/core/scripts/project.js:34-36](), [main/webapp/modules/core/scripts/project.js:126-175]()

## Frontend Dependencies and Package Management

Client-side libraries and third-party dependencies are managed via Node and Yarn (`package.json`), and populated into the webapp directory [main/webapp/package.json:1-23](). The core frontend relies on established JavaScript libraries:

| Dependency | Version | Role in OpenRefine |
|---|---|---|
| `jquery` | 3.7.1 | DOM manipulation, event handling, and AJAX request wrappers [main/webapp/package.json:14]() |
| `jquery-ui` | 1.14.2 | UI widgets (tabs, sortable panels, dialogs) [main/webapp/package.json:16]() |
| `@wikimedia/jquery.i18n` | 1.0.9 | Internationalization and message bundles [main/webapp/package.json:13]() |
| `underscore` | 1.13.8 | Utility functions for data structures and de-duplication [main/webapp/package.json:20]() |
| `select2` | 4.1.0 | Enhanced select dropdowns [main/webapp/package.json:18]() |
| `tablesorter` | 2.32.0 | Table sorting utilities [main/webapp/package.json:19]() |

Sources: [main/webapp/package.json:1-23](), [main/webapp/package-lock.json:1-83]()

## The `Refine` Namespace and Global State

Global application state is anchored through the `Refine` namespace object along with several global state variables defined in [project.js]() and [index.js]():

| Global Symbol | Scope | Role |
|---|---|---|
| `Refine` | Global Namespace | Hosts utility functions, CSRF wrappers, and exception reporting [main/webapp/modules/core/scripts/project.js:38-65]() |
| `theProject` | Project View | Object containing project ID, column models, and record configuration [main/webapp/modules/core/project.vt:42-44](), [main/webapp/modules/core/scripts/project.js:34]() |
| `thePreferences` | Global | User preference cache loaded from the backend [main/webapp/modules/core/scripts/project.js:35]() |
| `ui` | Project View | Hash map storing active UI component instances bound to DOM elements [main/webapp/modules/core/scripts/project.js:36]() |

### CSRF Protection and AJAX Utilities
All state-modifying requests leverage CSRF helper functions attached to the `Refine` namespace to ensure secure communication with backend commands:
- `Refine.wrapCSRF(onCSRF)`: Fetches a CSRF token and passes it to the callback function [main/webapp/modules/core/scripts/project.js:47]()
- `Refine.postCSRF(url, data, success, dataType, failCallback)`: Executes a jQuery `$.post` request with an automatically attached CSRF token [main/webapp/modules/core/scripts/project.js:59]()

Sources: [main/webapp/modules/core/scripts/project.js:34-65](), [main/webapp/modules/core/project.vt:42-44]()

## Component Architecture and UI Initialization

In the project view, `initializeUI(uiState)` binds DOM nodes using `DOM.bind()` and instantiates core UI controllers [main/webapp/modules/core/scripts/project.js:126-175](). 

```mermaid
graph TB
    ProjectJS["project.js"] --> InitializeUI["initializeUI(uiState)"]
    InitializeUI --> DOMBind["DOM.bind($body)"]
    DOMBind --> ExtBar["ExtensionBar(ui.extensionBarDiv)"]
    DOMBind --> Exporter["ExporterManager(#export-button)"]
    DOMBind --> Summary["SummaryBar(ui.summaryBarDiv)"]
    DOMBind --> Engine["BrowsingEngine(ui.facetPanelDiv, uiState.facets)"]
    DOMBind --> Process["ProcessPanel(ui.processPanelDiv)"]
    DOMBind --> History["HistoryPanel(ui.historyPanelDiv)"]
    DOMBind --> TableView["DataTableView(ui.viewPanelDiv)"]
    
    Engine --> Facets["Facet Selection"]
    Facets --> ListFacet["ListFacet.reconstruct()"]
    Facets --> RangeFacet["RangeFacet.reconstruct()"]
```
Sources: [main/webapp/modules/core/scripts/project.js:126-175](), [main/webapp/modules/core/scripts/project/browsing-engine.js:34-67](), [main/webapp/modules/core/scripts/facets/list-facet.js:34-60]()

Each UI component follows a lifecycle contract:
- **Constructor / Initialization**: Attaches event listeners to bound container elements.
- **`resize()`**: Adjusts internal dimensions relative to parent panels and window resizing events [main/webapp/modules/core/scripts/project.js:67-124]().
- **`getJSON()` / `getUIState()`**: Serializes component state (e.g., facet configurations, selections) for persistence or server requests [main/webapp/modules/core/scripts/facets/list-facet.js:68-100]().

Sources: [main/webapp/modules/core/scripts/project.js:67-124](), [main/webapp/modules/core/scripts/facets/list-facet.js:34-100]()

## Dialogs, DOM, and Menu Utilities

OpenRefine relies on helper utilities for DOM element binding, dialog generation, and context menus:
- **`DOM.bind(elmt)`**: Scans container elements for attributes like `bind="someName"` and returns a structured object mapping property names to jQuery-wrapped DOM nodes [main/webapp/modules/core/scripts/index.js:40](), [main/webapp/modules/core/scripts/index/open-project-ui.js:40]().
- **Dialog Framework**: Built on top of jQuery UI dialog widgets, modal dialogs (such as project metadata editing [main/webapp/modules/core/scripts/index/edit-metadata-dialog.js](), scatterplot configuration [main/webapp/modules/core/scripts/dialogs/scatterplot-dialog.js](), and export dialogs) encapsulate their own HTML templates and submission logic.
- **Menu Systems**: Column headers and extension bars instantiate popup menus dynamically, managing positioning and keyboard/mouse event dismissal.

Sources: [main/webapp/modules/core/scripts/index/open-project-ui.js:34-40](), [main/webapp/modules/core/scripts/project.js:150-175]()

---

# Page: Project Management Interface

# Project Management Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/pc-axis/module/scripts/pc-axis-parser-ui.js](extensions/pc-axis/module/scripts/pc-axis-parser-ui.js)
- [main/tests/cypress/cypress/e2e/open-project/delete_multiple_projects.cy.js](main/tests/cypress/cypress/e2e/open-project/delete_multiple_projects.cy.js)
- [main/tests/cypress/cypress/e2e/open-project/filter_projects.cy.js](main/tests/cypress/cypress/e2e/open-project/filter_projects.cy.js)
- [main/webapp/modules/core/scripts/index/create-project-error-panel.html](main/webapp/modules/core/scripts/index/create-project-error-panel.html)
- [main/webapp/modules/core/scripts/index/create-project-progress-panel.html](main/webapp/modules/core/scripts/index/create-project-progress-panel.html)
- [main/webapp/modules/core/scripts/index/create-project-ui.js](main/webapp/modules/core/scripts/index/create-project-ui.js)
- [main/webapp/modules/core/scripts/index/default-importing-controller/controller.js](main/webapp/modules/core/scripts/index/default-importing-controller/controller.js)
- [main/webapp/modules/core/scripts/index/default-importing-controller/file-selection-panel.html](main/webapp/modules/core/scripts/index/default-importing-controller/file-selection-panel.html)
- [main/webapp/modules/core/scripts/index/default-importing-controller/file-selection-panel.js](main/webapp/modules/core/scripts/index/default-importing-controller/file-selection-panel.js)
- [main/webapp/modules/core/scripts/index/default-importing-controller/parsing-panel.html](main/webapp/modules/core/scripts/index/default-importing-controller/parsing-panel.html)
- [main/webapp/modules/core/scripts/index/default-importing-controller/parsing-panel.js](main/webapp/modules/core/scripts/index/default-importing-controller/parsing-panel.js)
- [main/webapp/modules/core/scripts/index/default-importing-sources/import-from-computer-form.html](main/webapp/modules/core/scripts/index/default-importing-sources/import-from-computer-form.html)
- [main/webapp/modules/core/scripts/index/default-importing-sources/import-from-web-form.html](main/webapp/modules/core/scripts/index/default-importing-sources/import-from-web-form.html)
- [main/webapp/modules/core/scripts/index/default-importing-sources/sources.js](main/webapp/modules/core/scripts/index/default-importing-sources/sources.js)
- [main/webapp/modules/core/scripts/index/import-project-ui.html](main/webapp/modules/core/scripts/index/import-project-ui.html)
- [main/webapp/modules/core/scripts/index/import-project-ui.js](main/webapp/modules/core/scripts/index/import-project-ui.js)
- [main/webapp/modules/core/scripts/index/open-project-ui.html](main/webapp/modules/core/scripts/index/open-project-ui.html)
- [main/webapp/modules/core/scripts/index/parser-interfaces/excel-parser-ui.js](main/webapp/modules/core/scripts/index/parser-interfaces/excel-parser-ui.js)
- [main/webapp/modules/core/scripts/index/parser-interfaces/fixed-width-parser-ui.js](main/webapp/modules/core/scripts/index/parser-interfaces/fixed-width-parser-ui.js)
- [main/webapp/modules/core/scripts/index/parser-interfaces/json-parser-ui.js](main/webapp/modules/core/scripts/index/parser-interfaces/json-parser-ui.js)
- [main/webapp/modules/core/scripts/index/parser-interfaces/line-based-parser-ui.js](main/webapp/modules/core/scripts/index/parser-interfaces/line-based-parser-ui.js)
- [main/webapp/modules/core/scripts/index/parser-interfaces/rdf-triples-parser-ui.html](main/webapp/modules/core/scripts/index/parser-interfaces/rdf-triples-parser-ui.html)
- [main/webapp/modules/core/scripts/index/parser-interfaces/rdf-triples-parser-ui.js](main/webapp/modules/core/scripts/index/parser-interfaces/rdf-triples-parser-ui.js)
- [main/webapp/modules/core/scripts/index/parser-interfaces/separator-based-parser-ui.js](main/webapp/modules/core/scripts/index/parser-interfaces/separator-based-parser-ui.js)
- [main/webapp/modules/core/scripts/index/parser-interfaces/xml-parser-ui.js](main/webapp/modules/core/scripts/index/parser-interfaces/xml-parser-ui.js)
- [main/webapp/modules/core/scripts/util/filter-lists-search.js](main/webapp/modules/core/scripts/util/filter-lists-search.js)
- [main/webapp/modules/core/scripts/util/i18n.js](main/webapp/modules/core/scripts/util/i18n.js)
- [main/webapp/modules/core/scripts/views/data-table/copy-recon-across-columns-dialog.html](main/webapp/modules/core/scripts/views/data-table/copy-recon-across-columns-dialog.html)
- [main/webapp/modules/core/scripts/views/data-table/key-value-columnize.html](main/webapp/modules/core/scripts/views/data-table/key-value-columnize.html)
- [main/webapp/modules/core/styles/index/default-importing-sources.css](main/webapp/modules/core/styles/index/default-importing-sources.css)
- [main/webapp/modules/core/styles/index/open-project-ui.css](main/webapp/modules/core/styles/index/open-project-ui.css)

</details>



OpenRefine's project management interface (Section 4.2) governs the initial user experience: creating projects, choosing import sources and parsing options, viewing and filtering the list of existing projects, and managing project metadata and tags. This page documents the client-side architecture, UI controllers, parser interfaces, and server integration points that drive these workflows.

---

## Project Creation & Import Architecture

The project creation workflow is anchored by `Refine.CreateProjectUI`, which manages distinct action areas and hosts importing controllers. The primary implementation is `Refine.DefaultImportingController`, which sequences file uploads, raw data loading, file selection, parsing options configuration, and final project instantiation.

### Import Sources and Controllers

When a user initiates project creation, `Refine.CreateProjectUI` queries `command/core/get-importing-configuration` and instantiates registered controllers [main/webapp/modules/core/scripts/index/create-project-ui.js:59-76](). `Refine.DefaultImportingController` registers source selection user interfaces for different ingestion channels [main/webapp/modules/core/scripts/index/default-importing-controller/controller.js:34-46]():
- **This Computer (`ThisComputerImportingSourceUI`)**: Local file uploads via multipart form submission [main/webapp/modules/core/scripts/index/default-importing-sources/sources.js:34-70]().
- **Web Address (`UrlImportingSourceUI`)**: URL download streams with validation (`isUrlValid`) and dynamic URL row addition [main/webapp/modules/core/scripts/index/default-importing-sources/sources.js:75-127]().
- **Clipboard (`ClipboardImportingSourceUI`)**: Direct pasted text ingestion [main/webapp/modules/core/scripts/index/default-importing-sources/sources.js:129-154]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User Selects Import Source"]
        SourceTab["Import Tab (Computer, Web, Clipboard)"]
    end

    subgraph "Code Entity Space"
        CreateUI["Refine.CreateProjectUI \n [main/webapp/modules/core/scripts/index/create-project-ui.js]"]
        Controller["Refine.DefaultImportingController \n [main/webapp/modules/core/scripts/index/default-importing-controller/controller.js]"]
        ComputerUI["ThisComputerImportingSourceUI \n [main/webapp/modules/core/scripts/index/default-importing-sources/sources.js]"]
        UrlUI["UrlImportingSourceUI \n [main/webapp/modules/core/scripts/index/default-importing-sources/sources.js]"]
        ClipboardUI["ClipboardImportingSourceUI \n [main/webapp/modules/core/scripts/index/default-importing-sources/sources.js]"]
        StartJob["startImportJob() \n [main/webapp/modules/core/scripts/index/default-importing-controller/controller.js:74]"]
    end

    UserAction --> SourceTab
    SourceTab --> CreateUI
    CreateUI -->|"instantiates"| Controller
    Controller -->|"registers"| ComputerUI
    Controller -->|"registers"| UrlUI
    Controller -->|"registers"| ClipboardUI
    ComputerUI -->|"submits form via"| StartJob
    UrlUI -->|"submits URL via"| StartJob
    ClipboardUI -->|"submits text via"| StartJob
```

Sources: [main/webapp/modules/core/scripts/index/default-importing-controller/controller.js:34-46](), [main/webapp/modules/core/scripts/index/create-project-ui.js:34-76](), [main/webapp/modules/core/scripts/index/default-importing-sources/sources.js:34-154]()

### Parser Interfaces

Once raw data is loaded into an importing job (`command/core/create-importing-job` and `command/core/importing-controller`), the controller transitions to the parsing panel where users select a format and adjust parser configurations [main/webapp/modules/core/scripts/index/default-importing-controller/controller.js:74-141](), [main/webapp/modules/core/scripts/index/default-importing-controller/parsing-panel.js:34-74]().

Supported format parser UIs include:
- `Refine.SeparatorBasedParserUI`: CSV/TSV and custom delimiter parsing [main/webapp/modules/core/scripts/index/parser-interfaces/separator-based-parser-ui.js:34-51]()
- `Refine.JsonParserUI`: JSON object/array navigation and record path selection [main/webapp/modules/core/scripts/index/parser-interfaces/json-parser-ui.js:34-52]()
- `Refine.XmlParserUI`: XML node selection and parsing options [main/webapp/modules/core/scripts/index/parser-interfaces/xml-parser-ui.js:34-51]()
- `Refine.ExcelParserUI`: Microsoft Excel / ODS sheet selection and cell type forcing [main/webapp/modules/core/scripts/index/parser-interfaces/excel-parser-ui.js:34-50]()
- `Refine.FixedWidthParserUI`: Column width configuration for fixed-width text [main/webapp/modules/core/scripts/index/parser-interfaces/fixed-width-parser-ui.js:34-51]()
- `Refine.LineBasedParserUI`: Line-by-line ingestion settings [main/webapp/modules/core/scripts/index/parser-interfaces/line-based-parser-ui.js:34-51]()

---

## Project List Interface (`Refine.OpenProjectUI`)

The landing page of OpenRefine displays the open-project listing interface handled by `Refine.OpenProjectUI`. It renders available projects, creator information, modification timestamps, row counts, and associated tags in a dynamic table [main/webapp/modules/core/scripts/index/open-project-ui.css:34-115]().

### Project List Architecture

```mermaid
graph TD
    subgraph "Client-Side View & Controller"
        OpenProjectUI["Refine.OpenProjectUI \n [main/webapp/modules/core/scripts/index/open-project-ui.js]"]
        FetchProjects["_buildTagsAndFetchProjects() \n [main/webapp/modules/core/scripts/index/open-project-ui.js]"]
        RenderProjects["_renderProjects() \n [main/webapp/modules/core/scripts/index/open-project-ui.js]"]
        FilterTags["_filterTags() \n [main/webapp/modules/core/scripts/index/open-project-ui.js]"]
    end

    subgraph "Server Commands"
        GetMeta["GetAllProjectMetadataCommand \n [GetAllProjectMetadataCommand.java]"]
        ProjManager["ProjectManager.singleton \n [ProjectManager.java]"]
    end

    OpenProjectUI -->|"initializes"| FetchProjects
    FetchProjects -->|"$.getJSON('/command/core/get-all-project-metadata')"| GetMeta
    GetMeta -->|"queries"| ProjManager
    ProjManager -->|"returns metadata JSON"| GetMeta
    GetMeta -->|"supplies JSON data"| RenderProjects
    RenderProjects -->|"builds DOM rows"| OpenProjectUI
    OpenProjectUI -->|"tag click event"| FilterTags
```

Sources: [main/webapp/modules/core/scripts/index/open-project-ui.js:34-131](), [main/src/com/google/refine/commands/workspace/GetAllProjectMetadataCommand.java:69-75]()

---

## Tags and Metadata Dialogs

Project metadata, such as project name, description, subject, creator, and custom user metadata, can be viewed and modified through dedicated dialogs.

### Metadata Schema & Management

Projects maintain standard fields and extensible user metadata properties:

```mermaid
classDiagram
    class ProjectMetadata {
        String name
        DateTime created
        DateTime modified
        String creator
        String subject
        String description
        int rowCount
        String[] tags
        UserMetadata[] userMetadata
    }
    
    class UserMetadata {
        String name
        boolean display
        String value
    }
    
    ProjectMetadata --> "0..*" UserMetadata: contains
```

Sources: [main/webapp/modules/core/scripts/index/open-project-ui.js:210-252](), [main/src/com/google/refine/commands/workspace/GetAllProjectMetadataCommand.java:54-67]()

Projects can be tagged flexibly. The tag management utility `Refine.TagsManager` aggregates all project tags across the workspace to populate the sidebar filter panel [main/webapp/modules/core/scripts/index/default-importing-controller/parsing-panel.js:109-113](). Users can assign, edit, or remove tags via the project metadata editing dialog, which persists changes using CSRF-protected backend endpoints like `/command/core/set-project-metadata` and `/command/core/set-project-tags`.

---

## Search Functionality

OpenRefine includes a real-time text search box on the open-project interface. 

### Search Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant SearchIcon as "$('#search-icon')"
    participant SearchInput as "$('#search-input')"
    participant TableBody as "$('#tableBody')"
    participant TypingTimer as "typingTimer (setTimeout)"

    User->>SearchIcon: Click magnifying glass
    SearchIcon->>SearchInput: show(), focus(), addClass("magnifying-glass-open")
    SearchInput->>User: Display search input box
    User->>SearchInput: keyup event with search query
    SearchInput->>TypingTimer: clearTimeout(), setTimeout(doneTyping, 500)

    alt Enter Key Pressed
        User->>SearchInput: keyup with 'Enter'
        SearchInput->>TableBody: filterListSearch(text) immediately
        TableBody->>User: Filter project rows
    else Escape Key Pressed
        User->>SearchInput: keyup with 'Escape'
        SearchInput->>SearchIcon: Close search & reset filter
    else Typing Timeout (500ms)
        TypingTimer->>TableBody: filterListSearch(input.val())
        TableBody->>User: Filter project rows
    end
```

Sources: [main/webapp/modules/core/scripts/index/open-project-ui.js:133-193]()

---

## Summary of Project Management Commands

| Operation / UI Action | Frontend Handler | Backend Command / Endpoint |
|---|---|---|
| Get All Project Metadata | `Refine.OpenProjectUI` | `GET /command/core/get-all-project-metadata` [GetAllProjectMetadataCommand.java]() |
| Create Importing Job | `Refine.DefaultImportingController` | `POST /command/core/create-importing-job` |
| Load Raw Data | `Refine.DefaultImportingController` | `POST /command/core/importing-controller?subCommand=load-raw-data` |
| Create Project | Parsing Panel (`_createProject`) | `POST /command/core/importing-controller?subCommand=create-project` |
| Delete Project | `Refine.OpenProjectUI` | `POST /command/core/delete-project` |
| Update Metadata | `EditMetadataDialog` | `POST /command/core/set-project-metadata` |
| Update Tags | `EditMetadataDialog` | `POST /command/core/set-project-tags` |

Sources: [main/webapp/modules/core/scripts/index/default-importing-controller/controller.js:74-141](), [main/webapp/modules/core/scripts/index/open-project-ui.js:196-327](), [main/src/com/google/refine/commands/workspace/GetAllProjectMetadataCommand.java:69-75]()

---

# Page: Data Grid Interface

# Data Grid Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/wikibase/module/scripts/dialogs/wikibase-dialog.html](extensions/wikibase/module/scripts/dialogs/wikibase-dialog.html)
- [main/src/com/google/refine/commands/row/GetRowsCommand.java](main/src/com/google/refine/commands/row/GetRowsCommand.java)
- [main/tests/cypress/cypress/e2e/extensions/wikibase/quickstatements_export.cy.js](main/tests/cypress/cypress/e2e/extensions/wikibase/quickstatements_export.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/reconcile/actions/add_column_with_URLs_of_matched_entities.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/reconcile/actions/add_column_with_URLs_of_matched_entities.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/reconcile/actions/cell-buttons.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/reconcile/actions/cell-buttons.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/viewpanel-header/pagination.cy.js](main/tests/cypress/cypress/e2e/project/grid/viewpanel-header/pagination.cy.js)
- [main/tests/cypress/cypress/fixtures/openrefine-demo-sandbox-csv.openrefine.tar.gz.zip](main/tests/cypress/cypress/fixtures/openrefine-demo-sandbox-csv.openrefine.tar.gz.zip)
- [main/tests/cypress/cypress/fixtures/reconciled-project-no-match.zip](main/tests/cypress/cypress/fixtures/reconciled-project-no-match.zip)
- [main/tests/cypress/cypress/fixtures/wikidata-schema.tar.gz.zip](main/tests/cypress/cypress/fixtures/wikidata-schema.tar.gz.zip)
- [main/tests/server/src/com/google/refine/commands/row/GetRowsCommandTest.java](main/tests/server/src/com/google/refine/commands/row/GetRowsCommandTest.java)
- [main/webapp/modules/core/images/menu-dropdown.png](main/webapp/modules/core/images/menu-dropdown.png)
- [main/webapp/modules/core/scripts/index/default-importing-sources/import-from-clipboard-form.html](main/webapp/modules/core/scripts/index/default-importing-sources/import-from-clipboard-form.html)
- [main/webapp/modules/core/scripts/util/menu.js](main/webapp/modules/core/scripts/util/menu.js)
- [main/webapp/modules/core/scripts/views/data-table/add-q-column-dialog.html](main/webapp/modules/core/scripts/views/data-table/add-q-column-dialog.html)
- [main/webapp/modules/core/scripts/views/data-table/cell-renderers/recon-renderer.js](main/webapp/modules/core/scripts/views/data-table/cell-renderers/recon-renderer.js)
- [main/webapp/modules/core/scripts/views/data-table/cell-ui.js](main/webapp/modules/core/scripts/views/data-table/cell-ui.js)
- [main/webapp/modules/core/scripts/views/data-table/column-header-ui.js](main/webapp/modules/core/scripts/views/data-table/column-header-ui.js)
- [main/webapp/modules/core/scripts/views/data-table/column-header.html](main/webapp/modules/core/scripts/views/data-table/column-header.html)
- [main/webapp/modules/core/scripts/views/data-table/column-join.html](main/webapp/modules/core/scripts/views/data-table/column-join.html)
- [main/webapp/modules/core/scripts/views/data-table/data-table-view.js](main/webapp/modules/core/scripts/views/data-table/data-table-view.js)
- [main/webapp/modules/core/scripts/views/data-table/menu-edit-cells.js](main/webapp/modules/core/scripts/views/data-table/menu-edit-cells.js)
- [main/webapp/modules/core/scripts/views/data-table/menu-edit-column.js](main/webapp/modules/core/scripts/views/data-table/menu-edit-column.js)
- [main/webapp/modules/core/scripts/views/data-table/menu-reconcile.js](main/webapp/modules/core/scripts/views/data-table/menu-reconcile.js)
- [main/webapp/modules/core/scripts/views/data-table/replace-dialog.html](main/webapp/modules/core/scripts/views/data-table/replace-dialog.html)
- [main/webapp/modules/core/styles/util/menu.css](main/webapp/modules/core/styles/util/menu.css)
- [main/webapp/modules/core/styles/views/data-table-view.css](main/webapp/modules/core/styles/views/data-table-view.css)
- [modules/core/src/main/java/com/google/refine/commands/Command.java](modules/core/src/main/java/com/google/refine/commands/Command.java)

</details>



## Overview and Purpose

The Data Grid Interface serves as OpenRefine's central tabular inspection and interaction panel. It enables users to view, sort, paginate, resize, and edit project data rows/records directly in the browser. 

This document details the frontend controllers (`DataTableView`, `DataTableColumnHeaderUI`, `DataTableCellUI`), backend data retrieval commands (`GetRowsCommand`), cell renderers (`ReconCellRenderer`), and CSS layout frameworks.

Sources: [main/webapp/modules/core/scripts/views/data-table/data-table-view.js:34-48](), [main/webapp/modules/core/scripts/views/data-table/cell-ui.js:34-43](), [main/src/com/google/refine/commands/row/GetRowsCommand.java:67-74]()

---

## Architecture & Component Hierarchy

The Data Grid UI is composed of several modular frontend classes operating on an underlying `Engine` and `Project` model.

```mermaid
graph TD
    subgraph "Natural Language Space: Data Grid UI"
        DTV["DataTableView"] --> Header["Viewpanel Header"]
        DTV --> TableContainer["Data Table Container"]
        Header --> PageControls["Pagination Controls"]
        Header --> SortControls["Sorting Controls"]
        TableContainer --> TableHeader["Table Header"]
        TableHeader --> ColumnHeaders["DataTableColumnHeaderUI"]
        TableContainer --> TableBody["Table Body"]
        TableBody --> CellUI["DataTableCellUI"]
        CellUI --> ReconRenderer["ReconCellRenderer"]
    end

    subgraph "Code Entity Space: Backend & Frontend Classes"
        DTV_CODE["DataTableView (data-table-view.js)"] --> GetRowsCmd["GetRowsCommand.java"]
        Header_CODE[".viewpanel-header (data-table-view.css)"] --> GetRowsJson["GetRowsCommand$JsonResult"]
        CellUI_CODE["DataTableCellUI (cell-ui.js)"] --> CellRenderer["CellRendererRegistry"]
        ReconRenderer_CODE["ReconCellRenderer (recon-renderer.js)"] --> ReconManager["ReconciliationManager"]
    end

    DTV -.-> DTV_CODE
    CellUI -.-> CellUI_CODE
    ReconRenderer -.-> ReconRenderer_CODE
```

Sources: [main/webapp/modules/core/scripts/views/data-table/data-table-view.js:34-48](), [main/webapp/modules/core/scripts/views/data-table/cell-ui.js:34-43](), [main/src/com/google/refine/commands/row/GetRowsCommand.java:105-171](), [main/webapp/modules/core/scripts/views/data-table/cell-renderers/recon-renderer.js:4-5]()

---

## Server Interaction: GetRowsCommand

To populate the grid, the frontend requests pagination slices from the backend via `GetRowsCommand`. This endpoint accepts pagination bounds, sorting criteria, facet filters, and the engine mode (rows vs records).

```mermaid
sequenceDiagram
    participant DTV as DataTableView (data-table-view.js)
    participant Servlet as RefineServlet
    participant GetRows as GetRowsCommand.java
    participant Engine as Engine.java
    participant Project as Project.java

    DTV->>Servlet: GET/POST command/core/get-rows?start=0&limit=25
    Servlet->>GetRows: doPost(request, response)
    GetRows->>Engine: createEngine(request, project)
    Engine->>Project: evaluate filtered/sorted rows
    Project-->>GetRows: List<Row>, totalCount, filteredCount
    GetRows-->>DTV: JsonResult (JSON rows, pool, pagination metadata)
```

Sources: [main/src/com/google/refine/commands/row/GetRowsCommand.java:74-103](), [main/src/com/google/refine/commands/row/GetRowsCommand.java:105-171]()

---

## Data Table View and Layout

`DataTableView` manages sizing, rendering, sticky headers, and column width persistence. Column resizing utilizes dynamic mouse event listeners (`DataTableView.resizingState`) converting pixel offsets to `em` units.

```mermaid
classDiagram
    class DataTableView {
        -_div: jQuery
        -_pageSize: number
        -_sorting: object
        -_columnHeaderUIs: array
        +resize()
        +render()
        +update(onDone, preservePage)
        +_startResizing(columnIndex, clickEvent)
    }

    class DataTableColumnHeaderUI {
        -_dataTableView: DataTableView
        -_column: object
        -_columnIndex: number
        -_td: DOM element
        +_render()
        +_createMenuForColumnHeader(elmt)
    }

    DataTableView --> DataTableColumnHeaderUI : manages
```

Sources: [main/webapp/modules/core/scripts/views/data-table/data-table-view.js:34-115](), [main/webapp/modules/core/scripts/views/data-table/column-header-ui.js:34-42]()

---

## Cell UI, Renderers, and Editing

Each table cell is initialized with `DataTableCellUI`, which checks `CellRendererRegistry` to render values (numeric, date, boolean, text, or reconciliation objects).

```mermaid
graph TD
    subgraph "Cell UI Processing Lifecycle"
        Start["DataTableCellUI._render()"] --> CreateDiv["Create .data-table-cell-content"]
        CreateDiv --> LoopRenderers["Iterate CellRendererRegistry.renderers"]
        LoopRenderers --> MatchRenderer{"Renderer matches?"}
        MatchRenderer -- Yes --> RenderCell["Execute renderer.render()"]
        MatchRenderer -- No --> Fallback["Default text display"]
        RenderCell --> AddEditButton["Attach edit button & hover handlers"]
        Fallback --> AddEditButton
        AddEditButton --> AppendTD["Append to <td> element"]
    end
```

Sources: [main/webapp/modules/core/scripts/views/data-table/cell-ui.js:64-104](), [main/webapp/modules/core/scripts/views/data-table/cell-renderers/recon-renderer.js:4-10]()

---

## Pagination, Sorting, and Resizing Controls

The viewpanel header houses global browsing controls:
- **Pagination**: Supports jumping to specific pages, modifying page size (`ui.browsing.pageSize`), and displaying filtered vs total counts.
- **Sorting**: Multi-criterion sorting config managed via columns menus.
- **Resizing**: Drag handles (`.column-header-resizer-left` / `.column-header-resizer-right`) adjust column bounds interactively.

Sources: [main/webapp/modules/core/scripts/views/data-table/data-table-view.js:34-48](), [main/webapp/modules/core/styles/views/data-table-view.css:154-171]()

---

# Page: Column Operations and History

# Column Operations and History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/src/com/google/refine/commands/cell/MassEditCommand.java](main/src/com/google/refine/commands/cell/MassEditCommand.java)
- [main/src/com/google/refine/commands/column/ReorderColumnsCommand.java](main/src/com/google/refine/commands/column/ReorderColumnsCommand.java)
- [main/tests/cypress/cypress/e2e/project/grid/all-column/edit-columns.cy.js](main/tests/cypress/cypress/e2e/project/grid/all-column/edit-columns.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/transpose/cell_accross_columns.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/transpose/cell_accross_columns.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/transpose/cells_in_rows.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/transpose/cells_in_rows.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/transpose/columnize.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/transpose/columnize.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/misc/proper-display.cy.js](main/tests/cypress/cypress/e2e/project/grid/misc/proper-display.cy.js)
- [main/tests/cypress/cypress/fixtures/recipe.json](main/tests/cypress/cypress/fixtures/recipe.json)
- [main/tests/cypress/cypress/fixtures/recipe_without_column_reference.json](main/tests/cypress/cypress/fixtures/recipe_without_column_reference.json)
- [main/tests/server/src/com/google/refine/commands/history/GetHistoryCommandTests.java](main/tests/server/src/com/google/refine/commands/history/GetHistoryCommandTests.java)
- [main/webapp/modules/core/scripts/dialogs/apply-operations-dialog.js](main/webapp/modules/core/scripts/dialogs/apply-operations-dialog.js)
- [main/webapp/modules/core/scripts/dialogs/column-mapping-dialog.html](main/webapp/modules/core/scripts/dialogs/column-mapping-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/column-mapping-dialog.js](main/webapp/modules/core/scripts/dialogs/column-mapping-dialog.js)
- [main/webapp/modules/core/scripts/dialogs/column-reordering-dialog.html](main/webapp/modules/core/scripts/dialogs/column-reordering-dialog.html)
- [main/webapp/modules/core/scripts/dialogs/column-reordering-dialog.js](main/webapp/modules/core/scripts/dialogs/column-reordering-dialog.js)
- [main/webapp/modules/core/scripts/project/history-entry.html](main/webapp/modules/core/scripts/project/history-entry.html)
- [main/webapp/modules/core/scripts/project/history-panel.html](main/webapp/modules/core/scripts/project/history-panel.html)
- [main/webapp/modules/core/scripts/project/history-panel.js](main/webapp/modules/core/scripts/project/history-panel.js)
- [main/webapp/modules/core/scripts/views/data-table/add-column-by-fetching-urls-dialog.html](main/webapp/modules/core/scripts/views/data-table/add-column-by-fetching-urls-dialog.html)
- [main/webapp/modules/core/scripts/views/data-table/add-column-dialog.html](main/webapp/modules/core/scripts/views/data-table/add-column-dialog.html)
- [main/webapp/modules/core/scripts/views/data-table/cell-editor.html](main/webapp/modules/core/scripts/views/data-table/cell-editor.html)
- [main/webapp/modules/core/scripts/views/data-table/cell-recon-preview-popup-header.html](main/webapp/modules/core/scripts/views/data-table/cell-recon-preview-popup-header.html)
- [main/webapp/modules/core/scripts/views/data-table/cell-recon-search-for-match.html](main/webapp/modules/core/scripts/views/data-table/cell-recon-search-for-match.html)
- [main/webapp/modules/core/scripts/views/data-table/sorting-criterion-dialog.html](main/webapp/modules/core/scripts/views/data-table/sorting-criterion-dialog.html)
- [main/webapp/modules/core/scripts/views/data-table/split-column-dialog.html](main/webapp/modules/core/scripts/views/data-table/split-column-dialog.html)
- [main/webapp/modules/core/scripts/views/data-table/split-multi-valued-cells-dialog.html](main/webapp/modules/core/scripts/views/data-table/split-multi-valued-cells-dialog.html)
- [main/webapp/modules/core/scripts/views/data-table/text-transform-dialog.html](main/webapp/modules/core/scripts/views/data-table/text-transform-dialog.html)
- [main/webapp/modules/core/scripts/views/data-table/transpose-columns-into-rows.html](main/webapp/modules/core/scripts/views/data-table/transpose-columns-into-rows.html)
- [main/webapp/modules/core/styles/dialogs/column-mapping-dialog.css](main/webapp/modules/core/styles/dialogs/column-mapping-dialog.css)
- [main/webapp/modules/core/styles/project/sidebar.css](main/webapp/modules/core/styles/project/sidebar.css)
- [modules/core/src/main/java/com/google/refine/history/HistoryEntry.java](modules/core/src/main/java/com/google/refine/history/HistoryEntry.java)
- [modules/core/src/test/java/com/google/refine/history/HistoryEntryTests.java](modules/core/src/test/java/com/google/refine/history/HistoryEntryTests.java)
- [modules/core/src/test/java/com/google/refine/history/HistoryTests.java](modules/core/src/test/java/com/google/refine/history/HistoryTests.java)

</details>



This document describes OpenRefine's column operations system, modal transformation dialogs, process execution panels, and history/undo-redo functionality. Column operations allow users to transform, reorganize, and manipulate data columns through dropdown menus accessible from column headers. The history system tracks all operations and provides undo/redo capabilities via client-side UI components and server-side change management.

For information about the broader data table interface, see [Data Grid Interface](#4.3). For details about faceted browsing and filtering, see [Faceted Browsing and Filtering](#3.4).

## Menu System Architecture

OpenRefine's column operations are organized into a hierarchical menu system extending from the column header dropdown menu. The menu system is built using a modular architecture where different operation categories are loaded through extension scripts attached to `DataTableColumnHeaderUI`.

```mermaid
graph TD
    classDef code fill:none,stroke:#000,stroke-width:1px;
    
    DataTableColumnHeaderUI["DataTableColumnHeaderUI (column-header-ui.js)"] --> MenuCreation["_createMenuForColumnHeader()"]
    MenuCreation --> MenuExtenders["Menu Extender Scripts"]
    
    MenuExtenders --> EditColumn["menu-edit-column.js"]
    MenuExtenders --> EditCells["menu-edit-cells.js"]
    MenuExtenders --> Reconcile["menu-reconcile.js"]
    
    EditColumn --> ColumnOps["Column Structure & Additions"]
    EditCells --> CellOps["Cell Transformations"] 
    Reconcile --> ReconOps["Reconciliation Operations"]
    
    ColumnOps --> SplitColumn["doSplitColumn()"]
    ColumnOps --> JoinColumns["doJoinColumns()"]
    ColumnOps --> AddColumn["doAddColumn()"]
    ColumnOps --> MoveColumn["doMoveColumnTo()"]
    
    CellOps --> TextTransform["doTextTransformPrompt()"]
    CellOps --> FillDown["doFillDown()"]
    CellOps --> Replace["doReplace()"]
    CellOps --> Clustering["ClusteringDialog"]
    
    ReconOps --> StartRecon["doReconcile()"]
    ReconOps --> MatchBest["doReconMatchBestCandidates()"]
    ReconOps --> AddIdColumn["doAddIdcolumn()"]

    class DataTableColumnHeaderUI,EditColumn,EditCells,Reconcile,SplitColumn,JoinColumns,AddColumn,MoveColumn,TextTransform,FillDown,Replace,Clustering,StartRecon,MatchBest,AddIdColumn code;
```
*Diagram 1: Column Header Menu Architecture and Code Entity Mapping*

**Sources:** [main/webapp/modules/core/scripts/views/data-table/column-header-ui.js:140-353](), [main/webapp/modules/core/scripts/views/data-table/menu-edit-column.js:34-578](), [main/webapp/modules/core/scripts/views/data-table/menu-edit-cells.js:34-767](), [main/webapp/modules/core/scripts/views/data-table/menu-reconcile.js:34-648]()

## Operation Categories

### Column-Level Operations

The `DataTableColumnHeaderUI.extendMenu` function allows different modules to contribute menu items. Column operations are organized into several major categories:

| Category | Description | Key Functions & Dialogs |
|----------|-------------|-------------------------|
| **Structure Operations** | Split, join, move, and reorder columns | `doSplitColumn()`, `doJoinColumns()`, `doMoveColumnTo()`, `ColumnReorderingDialog` [`main/webapp/modules/core/scripts/dialogs/column-reordering-dialog.js:34-127]() |
| **Data Addition** | Add new columns based on expressions, URLs, or recon | `doAddColumn()`, `doAddColumnByFetchingURLs()` [`main/webapp/modules/core/scripts/views/data-table/add-column-by-fetching-urls-dialog.html:1-42](), `doAddColumnByReconciliation()` |
| **Reconciliation** | Link data to external knowledge bases | `doReconcile()`, `doAddColumnByReconciliation()` |
| **Transposition** | Reshape data between rows and columns | `doTransposeColumnsIntoRows()` [`main/webapp/modules/core/scripts/views/data-table/transpose-columns-into-rows.html:1-70]`, `doKeyValueColumnize()` |

**Sources:** [main/webapp/modules/core/scripts/views/data-table/menu-edit-column.js:519-577](), [main/webapp/modules/core/scripts/dialogs/column-reordering-dialog.js:34-127]()

### Cell-Level Operations

Cell operations transform data within columns without altering column schema definitions:

| Operation Type | Examples | Implementation |
|----------------|----------|----------------|
| **Text Transforms** | Custom GREL expressions, common transforms | `doTextTransformPrompt()`, `doTextTransform()` [`main/webapp/modules/core/scripts/views/data-table/text-transform-dialog.html:1-28]() |
| **Data Movement** | Fill down, blank down | `doFillDown()`, `doBlankDown()` |
| **Cell Splitting** | Split multi-valued cells into rows | `doSplitMultiValueCells()` [`main/webapp/modules/core/scripts/views/data-table/split-multi-valued-cells-dialog.html:1-63]() |
| **Data Cleaning** | Find/replace, clustering | `doReplace()`, `ClusteringDialog` |

**Sources:** [main/webapp/modules/core/scripts/views/data-table/menu-edit-cells.js:392-524](), [main/webapp/modules/core/scripts/views/data-table/text-transform-dialog.html:1-28](), [main/webapp/modules/core/scripts/views/data-table/split-multi-valued-cells-dialog.html:1-62]()

## History System Architecture

The history system tracks all executed operations and provides undo/redo capabilities through a combination of client-side DOM rendering (`HistoryPanel`) and server-side history persistence (`HistoryEntry`).

```mermaid
graph TD
    classDef code fill:none,stroke:#000,stroke-width:1px;

    HistoryPanel["HistoryPanel (history-panel.js)"] --> HistoryData["_data: {past: [], future: []}"]
    HistoryPanel --> HistoryUI["History Panel DOM UI (history-panel.html)"]
    
    HistoryData --> PastEntries["Past Operations (Executed)"]
    HistoryData --> FutureEntries["Future Operations (Undone)"]
    
    HistoryUI --> FilterInput["Filter Input Field"]
    HistoryUI --> ExtractLink["Extract Operations JSON"]
    HistoryUI --> ApplyLink["Apply Operations Dialog"]
    
    PastEntries --> HistoryEntryObj["HistoryEntry (HistoryEntry.java)"]
    HistoryEntryObj --> EntryID["id: long"]
    HistoryEntryObj --> EntryDesc["description: String"]
    HistoryEntryObj --> EntryTime["time: Instant"]
    HistoryEntryObj --> Operation["operation: AbstractOperation"]
    
    UndoRedoAction["User Click History Entry"] --> PostCoreProcess["Refine.postCoreProcess('undo-redo')"]
    PostCoreProcess --> ServerUpdate["Server State Update & Command Execution"]

    class HistoryPanel,HistoryEntryObj,PostCoreProcess code;
```
*Diagram 2: History System Architecture and Undo-Redo Data Flow*

**Sources:** [main/webapp/modules/core/scripts/project/history-panel.js:34-201](), [main/webapp/modules/core/scripts/project/history-panel.html:1-19](), [modules/core/src/main/java/com/google/refine/history/HistoryEntry.java:63-199]()

## History Panel Components and Operations

The `HistoryPanel` class manages the undo/redo sidebar interface [main/webapp/modules/core/scripts/project/history-panel.js:34-201]().

### State Management

The history panel maintains project state transitions across three logical segments:
- **Past**: Operations successfully applied to the project that can be undone.
- **Present (`.history-now`)**: The active project state indicator.
- **Future (`.history-future`)**: Operations that were previously undone and remain available for redoing until a new operation branches the timeline.

### UI Controls and Features

| Element | Purpose | Implementation Code |
|---------|---------|---------------------|
| **Filter Input** | Real-time filtering of history entry descriptions | `elmts.filterInput.on("keyup change input")` [main/webapp/modules/core/scripts/project/history-panel.js:143-157]() |
| **Extract Operations** | Retrieves project operation recipes as JSON for reuse | `self._extractOperations()` [main/webapp/modules/core/scripts/project/history-panel.js:180-192]() |
| **Apply Operations** | Opens dialog to batch apply external operation JSON recipes | `self._showApplyOperationsDialog()` [main/webapp/modules/core/scripts/project/history-panel.js:164]() |
| **History Entries** | Clickable entry points to jump timeline state | `self._onClickHistoryEntry()` [main/webapp/modules/core/scripts/project/history-panel.js:169-178]() |

**Sources:** [main/webapp/modules/core/scripts/project/history-panel.js:34-201](), [main/webapp/modules/core/scripts/project/history-panel.html:1-19](), [main/webapp/modules/core/styles/project/sidebar.css:141-251]()

## Operation Execution Flow

When a user initiates an operation via a column menu or transformation dialog, requests follow a structured execution lifecycle handled by core AJAX endpoints and process queues.

```mermaid
sequenceDiagram
    participant User as "User"
    participant ColumnHeader as "DataTableColumnHeaderUI"
    participant Dialog as "Operation Dialog"
    participant Server as "Refine.postCoreProcess()"
    participant History as "HistoryPanel"
    
    User->>ColumnHeader: "Select menu item"
    ColumnHeader->>Dialog: "Render modal dialog"
    Dialog->>Dialog: "Collect parameters & evaluate preview"
    User->>Dialog: "Click OK / Commit"
    Dialog->>Server: "POST command / apply-operations"
    Server->>Server: "Execute AbstractOperation on Project"
    Server->>History: "Record HistoryEntry"
    History->>History: "Update UI sidebar (_render)"
    Server->>ColumnHeader: "Reload project data grid"
```
*Diagram 3: Operation Execution and Sequence Flow*

**Sources:** [main/webapp/modules/core/scripts/views/data-table/menu-edit-column.js:36-50](), [main/webapp/modules/core/scripts/views/data-table/menu-edit-cells.js:35-48](), [main/webapp/modules/core/scripts/project/history-panel.js:54-67]()

## Dialog System Integration

Most column operations and transformations rely on modal dialogs managed by `DialogSystem`.

### Expression Preview Integration

Transformations and column addition dialogs incorporate the `ExpressionPreviewDialog.Widget` for live reactive feedback:
- **Add Column Dialog** [main/webapp/modules/core/scripts/views/data-table/add-column-dialog.html:1-30]()
- **Text Transform Dialog** [main/webapp/modules/core/scripts/views/data-table/text-transform-dialog.html:1-28]()
- **Fetch URLs Dialog** [main/webapp/modules/core/scripts/views/data-table/add-column-by-fetching-urls-dialog.html:1-42]()

**Sources:** [main/webapp/modules/core/scripts/views/data-table/add-column-dialog.html:1-30](), [main/webapp/modules/core/scripts/views/data-table/text-transform-dialog.html:1-28](), [main/webapp/modules/core/scripts/views/data-table/add-column-by-fetching-urls-dialog.html:1-42]()

## History Entry Serialization

The backend `HistoryEntry` class serializes execution metadata differently depending on whether it is rendered for lightweight client inspection or saved within project metadata archive files [modules/core/src/main/java/com/google/refine/history/HistoryEntry.java:63-199]().

### JSON Serialization Formats

**Client Inspection Mode** (`get-history` response):
```json
{
  "id": 1533650900300,
  "description": "Transform cells in column name using expression value.trim()",
  "time": "2018-08-07T13:57:17Z",
  "operation_id": "core/text-transform"
}
```

**Project Persistence Mode** (`history.json` archive storage):
```json
{
  "id": 1533650900300,
  "description": "Transform cells in column name using expression value.trim()",
  "time": "2018-08-07T13:57:17Z",
  "operation": {
    "op": "core/text-transform",
    "columnName": "name",
    "expression": "value.trim()"
  }
}
```

**Sources:** [modules/core/src/main/java/com/google/refine/history/HistoryEntry.java:138-143](), [modules/core/src/test/java/com/google/refine/history/HistoryEntryTests.java:98-108]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/database/module/MOD-INF/controller.js](extensions/database/module/MOD-INF/controller.js)
- [extensions/database/module/langs/translation-gl.json](extensions/database/module/langs/translation-gl.json)
- [extensions/database/module/langs/translation-ja.json](extensions/database/module/langs/translation-ja.json)
- [extensions/database/module/scripts/database-extension.js](extensions/database/module/scripts/database-extension.js)
- [extensions/database/module/scripts/index/database-import-controller.js](extensions/database/module/scripts/index/database-import-controller.js)
- [extensions/database/module/scripts/index/database-source-ui.js](extensions/database/module/scripts/index/database-source-ui.js)
- [extensions/database/module/scripts/index/jquery.contextMenu.js](extensions/database/module/scripts/index/jquery.contextMenu.js)
- [extensions/database/module/scripts/project/database-exporters.js](extensions/database/module/scripts/project/database-exporters.js)
- [extensions/wikibase/module/langs/translation-cs.json](extensions/wikibase/module/langs/translation-cs.json)
- [extensions/wikibase/module/langs/translation-en_GB.json](extensions/wikibase/module/langs/translation-en_GB.json)
- [extensions/wikibase/module/langs/translation-es.json](extensions/wikibase/module/langs/translation-es.json)
- [extensions/wikibase/module/langs/translation-fi.json](extensions/wikibase/module/langs/translation-fi.json)
- [extensions/wikibase/module/langs/translation-gl.json](extensions/wikibase/module/langs/translation-gl.json)
- [extensions/wikibase/module/langs/translation-it.json](extensions/wikibase/module/langs/translation-it.json)
- [extensions/wikibase/module/langs/translation-ko.json](extensions/wikibase/module/langs/translation-ko.json)
- [extensions/wikibase/module/langs/translation-nb_NO.json](extensions/wikibase/module/langs/translation-nb_NO.json)
- [extensions/wikibase/module/langs/translation-nl.json](extensions/wikibase/module/langs/translation-nl.json)
- [main/resources/com/google/refine/operations/OperationDescription_cs.properties](main/resources/com/google/refine/operations/OperationDescription_cs.properties)
- [main/resources/com/google/refine/operations/OperationDescription_en-GB.properties](main/resources/com/google/refine/operations/OperationDescription_en-GB.properties)
- [main/resources/com/google/refine/operations/OperationDescription_gl.properties](main/resources/com/google/refine/operations/OperationDescription_gl.properties)
- [main/resources/com/google/refine/operations/OperationHistoryEntry_gl.properties](main/resources/com/google/refine/operations/OperationHistoryEntry_gl.properties)
- [main/src/com/google/refine/commands/lang/LoadLanguageCommand.java](main/src/com/google/refine/commands/lang/LoadLanguageCommand.java)
- [main/tests/server/src/com/google/refine/commands/lang/LoadLanguageCommandTests.java](main/tests/server/src/com/google/refine/commands/lang/LoadLanguageCommandTests.java)
- [main/webapp/modules/core/langs/translation-ceb.json](main/webapp/modules/core/langs/translation-ceb.json)
- [main/webapp/modules/core/langs/translation-cs.json](main/webapp/modules/core/langs/translation-cs.json)
- [main/webapp/modules/core/langs/translation-de.json](main/webapp/modules/core/langs/translation-de.json)
- [main/webapp/modules/core/langs/translation-en.json](main/webapp/modules/core/langs/translation-en.json)
- [main/webapp/modules/core/langs/translation-es.json](main/webapp/modules/core/langs/translation-es.json)
- [main/webapp/modules/core/langs/translation-fil.json](main/webapp/modules/core/langs/translation-fil.json)
- [main/webapp/modules/core/langs/translation-fr.json](main/webapp/modules/core/langs/translation-fr.json)
- [main/webapp/modules/core/langs/translation-gl.json](main/webapp/modules/core/langs/translation-gl.json)
- [main/webapp/modules/core/langs/translation-he.json](main/webapp/modules/core/langs/translation-he.json)
- [main/webapp/modules/core/langs/translation-hu.json](main/webapp/modules/core/langs/translation-hu.json)
- [main/webapp/modules/core/langs/translation-it.json](main/webapp/modules/core/langs/translation-it.json)
- [main/webapp/modules/core/langs/translation-pt_BR.json](main/webapp/modules/core/langs/translation-pt_BR.json)
- [main/webapp/modules/core/langs/translation-ru.json](main/webapp/modules/core/langs/translation-ru.json)
- [main/webapp/modules/core/langs/translation-tl.json](main/webapp/modules/core/langs/translation-tl.json)
- [main/webapp/modules/core/langs/translation-zh.json](main/webapp/modules/core/langs/translation-zh.json)
- [main/webapp/modules/core/scripts/index/lang-settings-ui.html](main/webapp/modules/core/scripts/index/lang-settings-ui.html)
- [main/webapp/modules/core/scripts/index/lang-settings-ui.js](main/webapp/modules/core/scripts/index/lang-settings-ui.js)
- [modules/core/src/main/resources/com/google/refine/messages/OpenRefineMessage_gl.properties](modules/core/src/main/resources/com/google/refine/messages/OpenRefineMessage_gl.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/ControlDescription_gl.properties](modules/grel/src/main/resources/com/google/refine/grel/ControlDescription_gl.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/ControlEvalError_gl.properties](modules/grel/src/main/resources/com/google/refine/grel/ControlEvalError_gl.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/EvalErrorMessage_gl.properties](modules/grel/src/main/resources/com/google/refine/grel/EvalErrorMessage_gl.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_ar.properties](modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_ar.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_bn.properties](modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_bn.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_bn_IN.properties](modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_bn_IN.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_ca.properties](modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_ca.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_ceb.properties](modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_ceb.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_cs.properties](modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_cs.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_da.properties](modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_da.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_de.properties](modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_de.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_el.properties](modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_el.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_en-GB.properties](modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_en-GB.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_es.properties](modules/grel/src/main/resources/com/google/refine/grel/FunctionDescription_es.properties)

</details>



OpenRefine provides a comprehensive internationalization (i18n) system that enables the user interface to be displayed in multiple languages. This page describes the architecture, organization, and implementation of clearContext-aware i18n features, including translation JSON files, property bundles, `LoadLanguageCommand`, `i18n.js`, and the language settings UI.

For information about how the UI components are structured, see [User Interface](#4).

## Overview of the Internationalization System

OpenRefine's internationalization system spans both client-side and server-side components. The system consists of:

1. Translation files for core UI elements (`main/webapp/modules/core/langs/translation-{lang}.json`)
2. Translation files for operations and GREL (`OperationDescription_{lang}.properties`, `EvalErrorMessage_{lang}.properties`)
3. Extension-specific translation files (`extensions/{extension}/module/langs/translation-{lang}.json`)
4. Language selection interface (`main/webapp/modules/core/scripts/index/lang-settings-ui.js`)
5. Translation loading mechanisms (`com.google.refine.commands.lang.LoadLanguageCommand`)

Sources: [main/webapp/modules/core/langs/translation-cs.json](), [main/src/com/google/refine/commands/lang/LoadLanguageCommand.java](), [main/webapp/modules/core/scripts/index/lang-settings-ui.js]()

## Translation File Structure and Organization

OpenRefine organizes translation files based on their purpose and location in the application:

| File Type | Location | Format | Example |
|-----------|----------|--------|---------|
| Core UI Translations | main/webapp/modules/core/langs/ | JSON | translation-cs.json |
| Operation Descriptions | main/resources/com/google/refine/operations/ | Properties | OperationDescription_cs.properties |
| Wikibase Extension | extensions/wikibase/module/langs/ | JSON | translation-cs.json |
| GREL Error Messages | modules/grel/src/main/resources/com/google/refine/grel/ | Properties | EvalErrorMessage_tr.properties |
| GREL Control Descriptions | modules/grel/src/main/resources/com/google/refine/grel/ | Properties | ControlDescription_tr.properties |

Sources: [main/webapp/modules/core/langs/translation-cs.json](), [main/resources/com/google/refine/operations/OperationDescription_cs.properties](), [extensions/wikibase/module/langs/translation-cs.json](), [modules/grel/src/main/resources/com/google/refine/grel/EvalErrorMessage_tr.properties](), [modules/grel/src/main/resources/com/google/refine/grel/ControlDescription_tr.properties]()

### Core UI Translation Files

Core UI translations are stored in JSON files with a hierarchical key structure. Each file represents a single language and begins with a "name" key specifying the language name in its native form.

Example from the Czech translation file:
```json
{
    "name": "Česky",
    "core-index/help": "Pomoc",
    "core-index/about": "O programu",
    "core-index/version": "Verze",
    "core-index/new-version": "Nová verze"
}
```

The translation keys follow a pattern of `module/element` where:
- `module` identifies the UI component or section (e.g., core-index, core-views, core-dialogs)
- `element` identifies the specific text element being translated

Sources: [main/webapp/modules/core/langs/translation-cs.json:110-112](), [main/webapp/modules/core/langs/translation-ja.json:1-3]()

### Operation Description Files

Operation descriptions are stored in properties files with keys that identify specific operations and values that provide translated descriptions. These files often include placeholders (like `{0}`, `{1}`) that are replaced with actual values at runtime.

Example from the Czech operation descriptions file:
```properties
cell_blank_down_brief=Vyčistit buňky ve sloupci {0}
cell_fill_down_brief=Vyplnit buňky ve sloupci {0}
```

Sources: [main/resources/com/google/refine/operations/OperationDescription_cs.properties:1-4](), [main/resources/com/google/refine/operations/OperationDescription_en-GB.properties:1-3]()

### Extension Translation Files

Extensions, such as the Wikibase extension, have their own translation files following a similar JSON structure but with keys specific to the extension's functionality.

Example from the Czech Wikibase extension translation file:
```json
{
    "wikibase-extension/menu-label": "Wikidata",
    "wikibase-extension/edit-wikibase-schema": "Upravit schéma Wikibase"
}
```

Sources: [extensions/wikibase/module/langs/translation-cs.json:1-9](), [extensions/wikibase/module/langs/translation-ja.json:1-5]()

## Translation Key Structure

OpenRefine uses a hierarchical structure for translation keys to organize translations by UI component or functionality. This makes it easier to locate and manage translations.

```mermaid
graph TD
    A["Translation Key"] --> B["Module/Component"]
    B --> C["Specific Element"]
    
    B --> D["Examples: core-index, core-views, core-dialogs"]
    C --> E["Examples: help, about, version"]
    
    A --> F["Concrete examples:"]
    F --> G["core-index/help"]
    F --> H["core-views/text-filter"]
    F --> I["core-dialogs/select-columns-dialog"]
```

Sources: [main/webapp/modules/core/langs/translation-cs.json:111-169](), [main/webapp/modules/core/langs/translation-ja.json:2-34]()

## Language Selection and Application

OpenRefine includes a language settings interface implemented in `main/webapp/modules/core/scripts/index/lang-settings-ui.js` that allows users to select their preferred language. The backend command `com.google.refine.commands.lang.LoadLanguageCommand` handles loading and switching language preferences.

```mermaid
sequenceDiagram
    participant User
    participant UI as "lang-settings-ui.js"
    participant Cmd as "LoadLanguageCommand.java"
    participant Storage as "User Preferences / Session"
    participant TransFiles as "translation-{lang}.json"
    
    User->>UI: Access language settings
    Note over UI: UI rendered via lang-settings-ui.html
    UI->>UI: Display language options
    User->>UI: Select language preference
    UI->>Cmd: HTTP request to load/set language
    Cmd->>Storage: Store language preference
    Cmd->>TransFiles: Read translation bundle
    TransFiles->>Cmd: Return translation strings JSON
    Cmd->>UI: Response with translations
    UI->>UI: Reload page (page-reload)
    UI->>User: Display UI in selected language
```

Sources: [main/src/com/google/refine/commands/lang/LoadLanguageCommand.java](), [main/webapp/modules/core/scripts/index/lang-settings-ui.js](), [main/webapp/modules/core/langs/translation-cs.json:116-119]()

## Internationalization Architecture & Code Mapping

The overall architecture bridges Natural Language Space concepts to Code Entity Space components:

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NLS1["Language Settings UI"]
        NLS2["Core UI Translations"]
        NLS3["Operation Descriptions"]
        NLS4["Language Command API"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        CES1["main/webapp/modules/core/scripts/index/lang-settings-ui.js"]
        CES2["main/webapp/modules/core/langs/translation-{lang}.json"]
        CES3["main/resources/com/google/refine/operations/OperationDescription_{lang}.properties"]
        CES4["com.google.refine.commands.lang.LoadLanguageCommand"]
    end

    NLS1 --> CES1
    NLS2 --> CES2
    NLS3 --> CES3
    NLS4 --> CES4
```

Sources: [main/src/com/google/refine/commands/lang/LoadLanguageCommand.java](), [main/webapp/modules/core/scripts/index/lang-settings-ui.js](), [main/webapp/modules/core/langs/translation-cs.json]()

## Adding or Modifying Translations

To add or modify translations in OpenRefine:

### Adding a New Language

1. Create a new core translation file: `main/webapp/modules/core/langs/translation-{language-code}.json`
   - Begin with the "name" key set to the language name in its native form
   - Copy all keys from an existing translation file and translate the values

2. Create a new operation description file: `main/resources/com/google/refine/operations/OperationDescription_{language-code}.properties`
   - Copy all keys from an existing file and translate the values, preserving placeholders

3. For each extension, create corresponding translation files:
   - Example: `extensions/wikibase/module/langs/translation-{language-code}.json`

### Modifying Existing Translations

1. Locate the appropriate translation file for the target language
2. Find the key corresponding to the text you want to modify
3. Update the translation value, being careful to preserve any placeholders
4. Test the change in the user interface

Sources: [main/webapp/modules/core/langs/translation-cs.json](), [main/resources/com/google/refine/operations/OperationDescription_cs.properties]()

## Working with Placeholders

Many translated strings contain placeholders that are replaced with dynamic content at runtime:

- In JSON files, placeholders take the form of `$1`, `$2`, etc.
- In properties files, placeholders take the form of `{0}`, `{1}`, etc.

When modifying translations, it's important to preserve these placeholders and their order, as they will be replaced with specific values in the application.

Example:
```properties
cell_blank_down_desc=Blank down {0} cells in column {1}
```

In this example, `{0}` might be replaced with a number and `{1}` with a column name.

Sources: [main/resources/com/google/refine/operations/OperationDescription_cs.properties:8-10](), [main/webapp/modules/core/langs/translation-cs.json:25]()

## Testing Translations

After adding or modifying translations, it's important to test them in the OpenRefine interface:

1. Start OpenRefine
2. Navigate to the language settings page using `lang-settings-ui.js`
3. Select the language you've modified
4. Verify server-side execution via unit tests such as `com.google.refine.commands.lang.LoadLanguageCommandTests`
5. Navigate through the UI to check your translations and test dynamic content placeholders

Sources: [main/tests/server/src/com/google/refine/commands/lang/LoadLanguageCommandTests.java](), [main/webapp/modules/core/scripts/index/lang-settings-ui.js]()

## Internationalization Implementation Details

Client-side translations (JSON files in the webapp directory) are loaded asynchronously by JavaScript modules, whereas server-side translations (properties files in the resources directory) are managed via Java ResourceBundles and exposed through commands like `LoadLanguageCommand.java`. This division ensures efficient localization across both the Jetty backend and the web frontend.

Sources: [main/src/com/google/refine/commands/lang/LoadLanguageCommand.java](), [main/webapp/modules/core/langs/translation-cs.json]()

## Conclusion

OpenRefine's internationalization system provides a flexible and comprehensive way to support multiple languages across all aspects of the application. The structured approach to translation files and keys, paired with `LoadLanguageCommand` and client-side UI handlers, makes it straightforward to add new languages or improve existing translations.

Sources: [main/src/com/google/refine/commands/lang/LoadLanguageCommand.java](), [main/webapp/modules/core/langs/translation-cs.json]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql_java.yml](.github/workflows/codeql_java.yml)
- [.github/workflows/codeql_javascript.yml](.github/workflows/codeql_javascript.yml)
- [.github/workflows/label_transfer.yml](.github/workflows/label_transfer.yml)
- [.github/workflows/label_transfer/requirements.txt](.github/workflows/label_transfer/requirements.txt)
- [.github/workflows/label_transfer/script.py](.github/workflows/label_transfer/script.py)
- [.github/workflows/pull_request_e2e.yml](.github/workflows/pull_request_e2e.yml)
- [.github/workflows/pull_request_server.yml](.github/workflows/pull_request_server.yml)
- [.github/workflows/snapshot_release.yml](.github/workflows/snapshot_release.yml)
- [.github/workflows/unassign_issues.yml](.github/workflows/unassign_issues.yml)
- [main/tests/cypress/cypress/e2e/project/grid/column/edit-column/add_columns_based_on_this_column.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/edit-column/add_columns_based_on_this_column.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/facet/facets.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/facet/facets.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/misc/expressions.cy.js](main/tests/cypress/cypress/e2e/project/grid/misc/expressions.cy.js)
- [main/tests/cypress/cypress/support/commands.js](main/tests/cypress/cypress/support/commands.js)
- [main/tests/cypress/package.json](main/tests/cypress/package.json)
- [main/tests/cypress/yarn.lock](main/tests/cypress/yarn.lock)
- [main/webapp/modules/core/scripts/dialogs/expression-preview-dialog.js](main/webapp/modules/core/scripts/dialogs/expression-preview-dialog.js)
- [main/webapp/modules/core/scripts/util/dialog.js](main/webapp/modules/core/scripts/util/dialog.js)

</details>



This page provides a high-level overview of OpenRefine's testing infrastructure, continuous integration workflows, package management, and development processes. OpenRefine employs a comprehensive multi-layered validation strategy encompassing backend server unit tests, frontend end-to-end (E2E) suites, static analysis, and automated CI/CD pipelines.

For detailed technical documentation on specific sub-topics, refer to the respective child pages:
- End-to-End testing: [End-to-End Testing with Cypress](#5.1)
- CI/CD automation and packaging: [Build and CI/CD Pipeline](#5.2)
- Frontend package management and linting: [Frontend Dependencies and Package Management](#5.3)
- Java unit testing and benchmarking: [Java Unit Tests and Benchmarks](#5.4)

## Testing and Development Architecture Overview

The development and testing lifecycle integrates Java backend compilation, Node.js/Yarn frontend tooling, containerized database services, and automated GitHub Actions workflows [.github/workflows/pull_request_e2e.yml:1-220] [.github/workflows/pull_request_server.yml:1-208].

```mermaid
graph TD
    subgraph "Development & Build"
        Maven["Apache Maven Build"]
        Yarn["Yarn Package Manager"]
        RefineScript["./refine Shell Script"]
    end
    
    subgraph "Testing Layers"
        JavaTests["Java Server Unit/Integration Tests"]
        CypressTests["Cypress E2E UI Tests"]
        Linting["ESLint, Prettier & Java Linter"]
    end
    
    subgraph "CI/CD & Quality Gates"
        GHActions["GitHub Actions Workflows"]
        CodeQL["CodeQL Static Analysis"]
        Coveralls["Coveralls Coverage Reporting"]
    end
    
    Maven --> JavaTests
    Yarn --> CypressTests
    RefineScript --> CypressTests
    
    JavaTests --> GHActions
    CypressTests --> GHActions
    Linting --> GHActions
    
    GHActions --> CodeQL
    GHActions --> Coveralls
```

Sources:
- [.github/workflows/pull_request_e2e.yml:1-220]()
- [.github/workflows/pull_request_server.yml:1-207]()
- [.github/workflows/codeql_java.yml:1-46]()
- [.github/workflows/codeql_javascript.yml:1-46]()

---

## 5.1 End-to-End Testing with Cypress

OpenRefine utilizes [Cypress](https://www.cypress.io/) to execute automated end-to-end tests across its web user interface. Tests are structured around functional areas such as project creation, data grids, column operations, facets, and reconciliation. The test suite uses custom Cypress commands defined in `main/tests/cypress/cypress/support/commands.js` to streamline user interactions, cell assertions, and data grid validations [main/tests/cypress/cypress/support/commands.js:14-184].

For detailed information on custom commands, API helpers, test fixtures, test matrix generation, and spec organization, see [End-to-End Testing with Cypress](#5.1).

Sources:
- [main/tests/cypress/package.json:1-31]()
- [main/tests/cypress/cypress/support/commands.js:14-184]()
- [.github/workflows/pull_request_e2e.yml:1-162]()

---

## 5.2 Build and CI/CD Pipeline

OpenRefine relies on GitHub Actions workflows to automate builds, execution of test matrices, security analysis, and artifact packaging [.github/workflows/pull_request_e2e.yml:1-220] [.github/workflows/pull_request_server.yml:1-208]. Workflows handle Linux and Windows server test suites, parallelized Cypress test shards, CodeQL static analysis for Java and JavaScript, and snapshot releases [.github/workflows/snapshot_release.yml:1-219] [.github/workflows/codeql_java.yml:1-47] [.github/workflows/codeql_javascript.yml:1-47].

For detailed documentation on GitHub Actions workflows, test parallelization matrices, code quality gates, and platform-specific packaging, see [Build and CI/CD Pipeline](#5.2).

Sources:
- [.github/workflows/snapshot_release.yml:1-219]()
- [.github/workflows/pull_request_e2e.yml:1-220]()
- [.github/workflows/pull_request_server.yml:1-207]()

---

## 5.3 Frontend Dependencies and Package Management

Frontend dependencies for the Cypress test framework and web application assets are managed via `yarn` and `npm` [main/tests/cypress/package.json:1-31]. Strict versioning is enforced through `yarn.lock` [main/tests/cypress/yarn.lock:1-189]. Code style, formatting, and linting are maintained using `eslint`, `eslint-config-google`, `eslint-config-prettier`, and `prettier` [main/tests/cypress/package.json:13-30].

For detailed information on dependency management configurations, linting rules, and formatting setup, see [Frontend Dependencies and Package Management](#5.3).

Sources:
- [main/tests/cypress/package.json:1-31]()
- [main/tests/cypress/yarn.lock:1-189]()

---

## 5.4 Java Unit Tests and Benchmarks

Server-side business logic, importers, commands, and data extensions are tested in Java using TestNG/JUnit test suites located under `main/tests/server/` and module-specific directories [root/pom.xml, main/tests/server/]. These suites execute against embedded services and containerized databases (such as PostgreSQL and MySQL) configured within GitHub Actions CI pipelines [.github/workflows/pull_request_server.yml:47-72]. Additionally, performance-critical components are evaluated using the JMH benchmark module.

For detailed documentation on server test suites, test utilities, logging configurations, database setup, and JMH benchmarks, see [Java Unit Tests and Benchmarks](#5.4).

Sources:
- [.github/workflows/pull_request_server.yml:40-103]()
- [main/tests/server/]().

---

# Page: End-to-End Testing with Cypress

# End-to-End Testing with Cypress

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/tests/cypress/cypress.config.js](main/tests/cypress/cypress.config.js)
- [main/tests/cypress/cypress/e2e/create-project/create_project.cy.js](main/tests/cypress/cypress/e2e/create-project/create_project.cy.js)
- [main/tests/cypress/cypress/e2e/create-project/preview_project.cy.js](main/tests/cypress/cypress/e2e/create-project/preview_project.cy.js)
- [main/tests/cypress/cypress/e2e/extensions/wikibase/select_wikibase_instance.cy.js](main/tests/cypress/cypress/e2e/extensions/wikibase/select_wikibase_instance.cy.js)
- [main/tests/cypress/cypress/e2e/import-project/import_project.cy.js](main/tests/cypress/cypress/e2e/import-project/import_project.cy.js)
- [main/tests/cypress/cypress/e2e/language/change_language.cy.js](main/tests/cypress/cypress/e2e/language/change_language.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/all-column/add-rows.cy.js](main/tests/cypress/cypress/e2e/project/grid/all-column/add-rows.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/edit-column/add_columns_based_on_this_column.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/edit-column/add_columns_based_on_this_column.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/edit-column/rename_remove_column.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/edit-column/rename_remove_column.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/facet/facets.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/facet/facets.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/facet/facets.numeric.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/facet/facets.numeric.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/reconcile/actions/clear_reconciliation_data.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/reconcile/actions/clear_reconciliation_data.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/reconcile/actions/create_new_item_for_each.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/reconcile/actions/create_new_item_for_each.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/reconcile/actions/discard_reconciliation_judgments.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/reconcile/actions/discard_reconciliation_judgments.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/reconcile/actions/match_to_best_candidate.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/reconcile/actions/match_to_best_candidate.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/reconcile/add_entity_identifiers.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/reconcile/add_entity_identifiers.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/reconcile/copy_reconciliation_data.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/reconcile/copy_reconciliation_data.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/reconcile/facets/by_judgment.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/reconcile/facets/by_judgment.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/column/sort.cy.js](main/tests/cypress/cypress/e2e/project/grid/column/sort.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/misc/expressions.cy.js](main/tests/cypress/cypress/e2e/project/grid/misc/expressions.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/row/edit_cells.cy.js](main/tests/cypress/cypress/e2e/project/grid/row/edit_cells.cy.js)
- [main/tests/cypress/cypress/e2e/project/grid/viewpanel-header/sort.cy.js](main/tests/cypress/cypress/e2e/project/grid/viewpanel-header/sort.cy.js)
- [main/tests/cypress/cypress/e2e/project/undo_redo/apply.cy.js](main/tests/cypress/cypress/e2e/project/undo_redo/apply.cy.js)
- [main/tests/cypress/cypress/e2e/project/undo_redo/undo_redo.cy.js](main/tests/cypress/cypress/e2e/project/undo_redo/undo_redo.cy.js)
- [main/tests/cypress/cypress/e2e/project/undo_redo/warn_for_history_deletion.cy.js](main/tests/cypress/cypress/e2e/project/undo_redo/warn_for_history_deletion.cy.js)
- [main/tests/cypress/cypress/e2e/project_management/project_metadata.cy.js](main/tests/cypress/cypress/e2e/project_management/project_metadata.cy.js)
- [main/tests/cypress/cypress/e2e/tutorial/importing-data-into-openrefine.cy.js](main/tests/cypress/cypress/e2e/tutorial/importing-data-into-openrefine.cy.js)
- [main/tests/cypress/cypress/support/commands.js](main/tests/cypress/cypress/support/commands.js)
- [main/tests/cypress/cypress/support/e2e.js](main/tests/cypress/cypress/support/e2e.js)
- [main/tests/cypress/cypress/support/openrefine_api.js](main/tests/cypress/cypress/support/openrefine_api.js)
- [main/tests/cypress/eslint.config.js](main/tests/cypress/eslint.config.js)
- [main/tests/cypress/package.json](main/tests/cypress/package.json)
- [main/tests/cypress/yarn.lock](main/tests/cypress/yarn.lock)
- [main/webapp/modules/core/scripts/dialogs/expression-preview-dialog.js](main/webapp/modules/core/scripts/dialogs/expression-preview-dialog.js)
- [main/webapp/modules/core/scripts/index/parser-interfaces/preview-table.js](main/webapp/modules/core/scripts/index/parser-interfaces/preview-table.js)
- [main/webapp/modules/core/scripts/util/dialog.js](main/webapp/modules/core/scripts/util/dialog.js)
- [main/webapp/modules/core/scripts/util/url.js](main/webapp/modules/core/scripts/util/url.js)

</details>



## Purpose and Scope

This document specifies the end-to-end (E2E) testing infrastructure for OpenRefine using the Cypress framework (`main/tests/cypress/`). It covers the technical implementation of test specifications, custom DOM/interaction commands [main/tests/cypress/cypress/support/commands.js](), direct HTTP API helpers [main/tests/cypress/cypress/support/openrefine_api.js](), test suite organization [main/tests/cypress/package.json](), and integration into the continuous integration (CI) test matrix.

---

## Overview and Test Architecture

OpenRefine leverages Cypress to execute browser-based black-box and grey-box tests. The test runner operates inside a headless browser (such as Electron or Chrome) configured via `main/tests/cypress/package.json` [main/tests/cypress/package.json:1-31](), interacting directly with a running instance of the OpenRefine Java backend and JavaScript frontend.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TestDesc[""UserCreatesProjectAndFiltersData""]
    end
    subgraph "CodeEntitySpace"
        CypressRunner[""cypress run --browser electron""[main/tests/cypress/package.json:14-14]]
        Browser[""Electron / Chrome Browser""]
        OpenRefineServer[""OpenRefine Java Servlet / Jetty""]
    end
    TestDesc --> CypressRunner
    CypressRunner --> Browser
    Browser --> OpenRefineServer
```
Sources:
- [main/tests/cypress/package.json:1-31]()

---

## Custom Commands and DOM Interactions

To maintain readability and reduce boilerplate across specs, custom Cypress commands are registered in `main/tests/cypress/cypress/support/commands.js`. These helper functions encapsulate complex multi-step DOM traversals, jQuery selections, and UI synchronizations.

### Key Custom Commands

| Custom Command Signature | Implementation Role & Target DOM Elements |
|--------------------------|------------------------------------------|
| `cy.visitOpenRefine(options)` | Wraps `cy.visit()` using `Cypress.expose('OPENREFINE_URL')` [main/tests/cypress/cypress/support/commands.js:62-64] |
| `cy.getCell(rowIndex, columnName)` | Calculates target cell index dynamically from `table.data-table thead th` and returns `td` [main/tests/cypress/cypress/support/commands.js:90-98] |
| `cy.assertGridEquals(values)` | Extracts headers and cell values from `table.data-table` using jQuery and validates against expected 2D arrays [main/tests/cypress/cypress/support/commands.js:134-170] |
| `cy.typeExpression(expression, options)` | Clears and inputs GREL/Python/Clojure expressions into `textarea.expression-preview-code` [main/tests/cypress/cypress/support/commands.js:182-185] |
| `cy.getFacetContainer(facetName)` | Locates facet containers inside `#refine-tabs-facets` by matching title spans [main/tests/cypress/cypress/support/commands.js:21-27] |

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AssertCell[""AssertCellEquals('0', 'Shrt_Desc', 'butter')""(main/tests/cypress/cypress/support/commands.js:103-120)]
    end
    subgraph "CodeEntitySpace"
        GetHeader[""cy.get(table.data-table thead th[title=Shrt_Desc])""(main/tests/cypress/cypress/support/commands.js:93-93)]
        ComputeIndex[""$elem.index() + 3""(main/tests/cypress/cypress/support/commands.js:95-95)]
        TargetCell[""cy.get(table.data-table tbody tr:nth-child(1) td:nth-child(columnIndex))""(main/tests/cypress/cypress/support/commands.js:96-96)]
        CheckText[""expect($cellSpan.text()).equals(value)""(main/tests/cypress/cypress/support/commands.js:116-116)]
    end
    AssertCell --> GetHeader
    GetHeader --> ComputeIndex
    ComputeIndex --> TargetCell
    TargetCell --> CheckText
```
Sources:
- [main/tests/cypress/cypress/support/commands.js:1-331]()

---

## API Helpers and Test Data Management

To bypass slow UI flows during test setup, direct backend REST API calls are implemented in `main/tests/cypress/cypress/support/openrefine_api.js`. These helpers handle CSRF token acquisition, project creation via multipart form uploads, preference configuration, and test fixture cleanup.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LoadFixture[""LoadFixtureAndCreateProjectViaAPI""(main/tests/cypress/cypress/support/openrefine_api.js:74-175)]
    end
    subgraph "CodeEntitySpace"
        CSRF["""/command/core/get-csrf-token""(main/tests/cypress/cypress/support/openrefine_api.js:18-18)]
        Upload["""/command/core/create-project-from-upload""(main/tests/cypress/cypress/support/openrefine_api.js:155-155)]
        StoreRef[""loadedProjectIds.push(projectId)""(main/tests/cypress/cypress/support/openrefine_api.js:166-166)]
        Cleanup["""/command/core/delete-project""(main/tests/cypress/cypress/support/openrefine_api.js:61-61)]
    end
    LoadFixture --> CSRF
    CSRF --> Upload
    Upload --> StoreRef
    StoreRef -.-> Cleanup
```

### Core API Helper Commands
- `cy.setPreference(preferenceName, preferenceValue)`: Fetches a CSRF token via `/command/core/get-csrf-token` and updates user configuration via POST to `/command/core/set-preference` [main/tests/cypress/cypress/support/openrefine_api.js:16-33]().
- `cy.loadProject(fixture, projectName, tagName)`: Converts JSON or CSV fixtures into CSV text, constructs multipart POST bodies, and invokes `/command/core/create-project-from-upload` [main/tests/cypress/cypress/support/openrefine_api.js:74-175]().
- `cy.cleanupProjects()`: Iterates over registered project identifiers and executes DELETE requests against `/command/core/delete-project` [main/tests/cypress/cypress/support/openrefine_api.js:54-72]().

Sources:
- [main/tests/cypress/cypress/support/openrefine_api.js:1-175]()

---

## Spec Organization and Test Matrix

Test specifications reside under `main/tests/cypress/cypress/e2e/`, structured hierarchically by feature domain (e.g., project creation, grid operations, facets, reconciliation, and undo/redo history).

```mermaid
graph TD
    subgraph "Test Organization"
        Root[""main/tests/cypress/cypress/e2e""(main/tests/cypress/build-test-matrix.js:1-102)]
        CreateProj[""create-project/""]
        ImportProj[""import-project/""]
        ProjectGrid[""project/grid/""]
        Columns[""project/grid/column/""]
        Facets[""column/facet/""]
        Reconcile[""column/reconcile/""]
        Expressions[""grid/misc/expressions.cy.js""(main/tests/cypress/cypress/e2e/project/grid/misc/expressions.cy.js:1-120)]
    end
    Root --> CreateProj
    Root --> ImportProj
    Root --> ProjectGrid
    ProjectGrid --> Columns
    Columns --> Facets
    Columns --> Reconcile
    ProjectGrid --> Expressions
```

Sources:
- [main/tests/cypress/build-test-matrix.js:1-100]()
- [main/tests/cypress/cypress/e2e/project/grid/misc/expressions.cy.js:1-120]()

---

## Test Execution and Configuration

The test suite environment is defined in `main/tests/cypress/package.json`. It specifies Node.js, npm, and Yarn engine constraints alongside linting and test scripts [main/tests/cypress/package.json:1-31]().

### Local Execution Commands
To execute the test suite locally:
1. Build the OpenRefine server distribution: `./refine build`
2. Change directory to the Cypress module: `cd main/tests/cypress`
3. Install dependencies using Yarn: `yarn install`
4. Run tests headlessly: `yarn test` [main/tests/cypress/package.json:13-17]()

Sources:
- [main/tests/cypress/package.json:1-31]()

---

# Page: Build and CI/CD Pipeline

# Build and CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/codeql_java.yml](.github/workflows/codeql_java.yml)
- [.github/workflows/codeql_javascript.yml](.github/workflows/codeql_javascript.yml)
- [.github/workflows/label_transfer.yml](.github/workflows/label_transfer.yml)
- [.github/workflows/label_transfer/requirements.txt](.github/workflows/label_transfer/requirements.txt)
- [.github/workflows/label_transfer/script.py](.github/workflows/label_transfer/script.py)
- [.github/workflows/pull_request_e2e.yml](.github/workflows/pull_request_e2e.yml)
- [.github/workflows/pull_request_server.yml](.github/workflows/pull_request_server.yml)
- [.github/workflows/release/add_apple_keys.sh](.github/workflows/release/add_apple_keys.sh)
- [.github/workflows/snapshot_release.yml](.github/workflows/snapshot_release.yml)
- [.github/workflows/unassign_issues.yml](.github/workflows/unassign_issues.yml)
- [extensions/wikibase/src/org/openrefine/wikibase/editing/EditBatchProcessor.java](extensions/wikibase/src/org/openrefine/wikibase/editing/EditBatchProcessor.java)
- [extensions/wikibase/src/org/openrefine/wikibase/editing/MediaFileUtils.java](extensions/wikibase/src/org/openrefine/wikibase/editing/MediaFileUtils.java)
- [extensions/wikibase/src/org/openrefine/wikibase/editing/NewEntityLibrary.java](extensions/wikibase/src/org/openrefine/wikibase/editing/NewEntityLibrary.java)
- [extensions/wikibase/src/org/openrefine/wikibase/operations/PerformWikibaseEditsOperation.java](extensions/wikibase/src/org/openrefine/wikibase/operations/PerformWikibaseEditsOperation.java)
- [extensions/wikibase/src/org/openrefine/wikibase/qa/scrutinizers/FileNameScrutinizer.java](extensions/wikibase/src/org/openrefine/wikibase/qa/scrutinizers/FileNameScrutinizer.java)
- [extensions/wikibase/src/org/openrefine/wikibase/updates/MediaInfoEdit.java](extensions/wikibase/src/org/openrefine/wikibase/updates/MediaInfoEdit.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/editing/EditBatchProcessorTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/editing/EditBatchProcessorTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/editing/MediaFileUtilsTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/editing/MediaFileUtilsTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/editing/ReconEntityRewriterTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/editing/ReconEntityRewriterTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/operations/PerformWikibaseEditsOperationTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/operations/PerformWikibaseEditsOperationTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/qa/scrutinizers/FileNameScrutinizerTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/qa/scrutinizers/FileNameScrutinizerTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/schema/WikibaseSchemaTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/schema/WikibaseSchemaTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/updates/MediaInfoEditTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/updates/MediaInfoEditTest.java)
- [modules/core/src/main/java/com/google/refine/model/ColumnModel.java](modules/core/src/main/java/com/google/refine/model/ColumnModel.java)
- [packaging/Entitlements.plist](packaging/Entitlements.plist)
- [packaging/apple_certs/AppleWWDRCA.cer](packaging/apple_certs/AppleWWDRCA.cer)
- [packaging/apple_certs/apple_cert.cer.enc](packaging/apple_certs/apple_cert.cer.enc)
- [packaging/apple_certs/apple_cert.p12.enc](packaging/apple_certs/apple_cert.p12.enc)
- [packaging/apple_certs/codesign.sh](packaging/apple_certs/codesign.sh)

</details>



This document outlines OpenRefine's build system and CI/CD pipeline. It describes the Maven-based build system, GitHub Actions workflows, automated testing infrastructure, and release processes that ensure code quality and streamline development. For information about end-to-end testing specifically, see [End-to-End Testing with Cypress](#5.1).

## Build System Architecture

OpenRefine uses a Maven-based multi-module build system with GitHub Actions for CI/CD automation. The build system compiles Java code, packages JavaScript resources, runs tests, and creates platform-specific distributions.

### Maven Module Structure

```mermaid
flowchart TD
    RootPOM["pom.xml (root)"] --> MainModule["main module"]
    RootPOM --> ServerModule["server module"]
    RootPOM --> ExtensionsParent["extensions module"]
    RootPOM --> PackagingModule["packaging module"]
    RootPOM --> BenchmarkModule["benchmark module"]
    RootPOM --> CoreModule["modules/core module"]
    RootPOM --> GrelModule["modules/grel module"]
    
    ExtensionsParent --> DatabaseExt["database extension"]
    ExtensionsParent --> WikibaseExt["wikibase extension"]
    ExtensionsParent --> JythonExt["jython extension"]
    ExtensionsParent --> PcAxisExt["pc-axis extension"]
    
    MainModule --> WebApp["webapp resources"]
    ServerModule --> JettyServer["com.google.refine.Refine"]
    PackagingModule --> Distributions["Platform distributions"]
```

Sources: [pom.xml:59-67](), [extensions/pom.xml:20-26](), [main/pom.xml](), [server/pom.xml](), [packaging/pom.xml]()

### CI/CD Pipeline Overview

```mermaid
flowchart TD
    subgraph "Triggers"
        PR["Pull Request"]
        Push["Push to master/4.0"]
        Release["Release Creation"]
    end

    subgraph "Build Process"
        MavenCompile["mvn compile"]
        MavenTest["mvn test"]
        MavenPackage["mvn package"]
        WebappDeps["npm install (webapp)"]
    end

    subgraph "Testing Workflows"
        E2E["cypress run"]
        ServerTests["Java unit tests"]
        CodeQL["CodeQL analysis"]
        Linting["formatter:validate impsort:check"]
    end

    subgraph "Packaging & Release"
        WindowsZip["windows-with-jre.zip"]
        MacDMG["mac.dmg (notarized)"]
        LinuxTar["linux.tar.gz"]
        WindowsInstaller["InnoSetup installer"]
    end

    PR --> MavenCompile
    Push --> MavenCompile
    Release --> MavenCompile
    
    MavenCompile --> WebappDeps
    WebappDeps --> MavenTest
    MavenTest --> E2E
    MavenTest --> ServerTests
    MavenTest --> CodeQL
    MavenTest --> Linting
    
    E2E --> MavenPackage
    ServerTests --> MavenPackage
    MavenPackage --> WindowsZip
    MavenPackage --> MacDMG
    MavenPackage --> LinuxTar
    WindowsZip --> WindowsInstaller
```

Sources: [.github/workflows/pull_request_e2e.yml:1-231](), [.github/workflows/pull_request_server.yml:1-207](), [.github/workflows/snapshot_release.yml:1-219](), [packaging/pom.xml]()

## GitHub Actions Workflows

OpenRefine utilizes several GitHub Actions workflows for different CI tasks:

### E2E Testing Workflow

The E2E testing workflow runs Cypress end-to-end tests on pull requests. It dynamically creates a test matrix to run tests in parallel for efficient execution.

```mermaid
flowchart TD
    PR["Pull Request"] --> Prepare["prepare_e2e_test_matrix job"]
    Prepare -- "Generates test matrix" --> TestJobs["e2e_test jobs (parallel)"]
    
    subgraph "e2e_test job"
        Checkout["actions/checkout@v7"]
        Java["Setup Java 21"]
        Build["./refine build"]
        Node["Setup Node.js"]
        Cache["Cache dependencies"]
        Install["Install test dependencies"]
        RunTests["Run Cypress tests"]
    end
    
    TestJobs --> Checkout
    Checkout --> Java
    Java --> Build
    Build --> Node
    Node --> Cache
    Cache --> Install
    Install --> RunTests
```

Sources: [.github/workflows/pull_request_e2e.yml:17-162]()

### Server Testing Workflow

The server testing workflow runs Java-based server tests across multiple platforms and generates code coverage reports.

```mermaid
flowchart TD
    PR["Pull Request"] --> LinuxJobs["linux_server_tests job"]
    PR --> WindowsJobs["windows_server_tests job"]
    
    subgraph "linux_server_tests"
        SetupLinux["Set up secrets"]
        CheckoutLinux["actions/checkout@v7"]
        JavaLinux["Setup Java"]
        LintingLinux["Java linting check"]
        ConfigDBLinux["Configure databases"]
        TestsLinux["Run Maven tests"]
        CoverageLinux["Generate coverage reports"]
    end
    
    subgraph "windows_server_tests"
        CheckoutWin["actions/checkout@v7"]
        JavaWin["Setup Java 26"]
        LintingWin["Java linting check"]
        TestsWin["Run Maven tests"]
    end
    
    LinuxJobs --> SetupLinux
    SetupLinux --> CheckoutLinux
    CheckoutLinux --> JavaLinux
    JavaLinux --> LintingLinux
    LintingLinux --> ConfigDBLinux
    ConfigDBLinux --> TestsLinux
    TestsLinux --> CoverageLinux
    
    WindowsJobs --> CheckoutWin
    CheckoutWin --> JavaWin
    JavaWin --> LintingWin
    LintingWin --> TestsWin
    
    LinuxJobs --> Finish["finish job"]
    WindowsJobs --> Finish
```

Sources: [.github/workflows/pull_request_server.yml:40-207]()

### Snapshot Release Workflow

The snapshot release workflow builds and publishes snapshot releases when code is pushed to the main branch or a release is created.

```mermaid
flowchart TD
    Trigger["Push to master or Release created"] --> E2E["Run E2E tests"]
    Trigger --> Build["build job"]
    Trigger --> Prepare["prepare_e2e_test_matrix"]
    
    subgraph "build job"
        Services["Setup database services"]
        BuildTest["Build and test"]
        Coverage["Generate coverage reports"]
        GenerateDist["Generate distribution files"]
    end
    
    Trigger --> Matrix["prepare_e2e_test_matrix job"]
    Matrix --> E2ETests["e2e_test job"]
    Matrix --> UnitTests["unit_test job"]
```

Sources: [.github/workflows/snapshot_release.yml:1-219]()

### Code Quality Workflows

OpenRefine uses CodeQL for code security analysis, with separate workflows for JavaScript and Java code.

```mermaid
flowchart TD
    JS["CodeQL JavaScript"]
    Java["CodeQL Java"]
    
    subgraph "Common Steps"
        Checkout["actions/checkout@v7"]
        Init["Initialize CodeQL"]
        Build["./refine build"]
        Analyze["Perform CodeQL Analysis"]
    end
    
    JS --> Checkout
    Java --> Checkout
    Checkout --> Init
    Init --> Build
    Build --> Analyze
```

Sources: [.github/workflows/codeql_javascript.yml:1-46](), [.github/workflows/codeql_java.yml:1-46]()

### Utility Workflows

OpenRefine uses additional workflows for repository maintenance tasks:

1. **Label Transfer Workflow**: Transfers labels from issues to pull requests (`.github/workflows/label_transfer.yml`) [sources: .github/workflows/label_transfer.yml:1-27]()
2. **Unassign Issues Workflow**: Automatically unassigns contributors from issues after inactivity

Sources: [.github/workflows/label_transfer.yml:1-26](), [.github/workflows/unassign_issues.yml]()

## Code Entity to Build System Mapping

The following diagram bridges natural language build processes to specific code entities and scripts in the repository:

```mermaid
flowchart TD
    BuildScript["refine (shell script)"] --> CompileJava["mvn compile"]
    BuildScript --> WebappInstall["npm install (main/webapp)"]
    CodesignScript["packaging/apple_certs/codesign.sh"] --> CodesignJars["codesignJarsInDir()"]
    KeyringScript[".github/workflows/snapshot_release.yml"] --> AddAppleKeys[".github/workflows/release/add_apple_keys.sh"]
    WorkflowPR[".github/workflows/pull_request_e2e.yml"] --> MatrixGen["main/tests/cypress/build-test-matrix.js"]

    CompileJava --> ServerClasses["server/classes"]
    CodesignJars --> SignedDylib["*.dylib / *.jnilib"]
    AddAppleKeys --> KeychainCreation["security create-keychain"]
    MatrixGen --> GithubOutput["$GITHUB_OUTPUT"]
```

Sources: [.github/workflows/pull_request_e2e.yml:92](), [.github/workflows/snapshot_release.yml:64](), [packaging/apple_certs/codesign.sh:7-41](), [.github/workflows/snapshot_release.yml:5-11]()

## Code Entity to CI Pipeline Execution

```mermaid
flowchart TD
    ServerCI[".github/workflows/pull_request_server.yml"] --> LintStep["formatter:validate impsort:check"]
    ServerCI --> TestScript[".github/scripts/run-unit-tests.sh"]
    ServerCI --> JacocoReport["server/target/site/jacoco/jacoco.xml"]
    
    CodeQLJava[".github/workflows/codeql_java.yml"] --> InitJava["github/codeql-action/init"]
    CodeQLJava --> AnalyzeJava["github/codeql-action/analyze"]

    LintStep --> MavenCompiler["maven-compiler-plugin"]
    TestScript --> Surefire["maven-surefire-plugin"]
    JacocoReport --> Coveralls["coverallsapp/github-action"]
```

Sources: [.github/workflows/pull_request_server.yml:90-108](), [.github/workflows/codeql_java.yml:34-45]()

## Testing Infrastructure

### Cypress End-to-End Testing

OpenRefine uses Cypress for end-to-end testing. The tests are organized in the `main/tests/cypress` directory.

```mermaid
flowchart TD
    E2ETests["E2E Tests"]
    
    subgraph "Cypress Test Groups"
        Project["Project Tests"]
        Column["Column Tests"]
        Facet["Facet Tests"]
        Reconcile["Reconcile Tests"]
        Misc["Misc Tests"]
        Undo["Undo Tests"]
    end
    
    E2ETests --> Project
    E2ETests --> Column
    E2ETests --> Facet
    E2ETests --> Reconcile
    E2ETests --> Misc
    E2ETests --> Undo
    
    Project --- ProjectSpecs["create-project/, extensions/, import-project/, language/, open-project/, preferences/, project_management/"]
    Column --- ColumnSpecs["grid/all-column/, grid/column/, grid/column/edit-cells/"]
    Facet --- FacetSpecs["grid/column/edit-column/, grid/column/facet/"]
    Reconcile --- ReconcileSpecs["grid/column/reconcile/, grid/column/transpose/, grid/column/view/"]
    Misc --- MiscSpecs["grid/misc/, grid/row/, grid/viewpanel-header/"]
    Undo --- UndoSpecs["project/project-header/, project/undo_redo/, tutorial/"]
```

Sources: [main/tests/cypress/build-test-matrix.js:4-56]()

## Maven Build Process

### Core Build Configuration

The root `pom.xml` defines the multi-module structure and common build properties. Key build settings include Java version constraints, dependency versions, and plugin configurations.

| Property | Value | Purpose |
|----------|-------|---------|
| `java.minversion` | 11 | Minimum Java version |
| `java.maxversion` | 21 | Maximum Java version |
| `jee.port` | 3333 | Default server port |
| `jackson.version` | 2.19.1 | JSON processing version |
| `jetty.version` | 10.0.16 | Embedded server version |

Sources: [pom.xml:70-86]()

### Module Dependencies

```mermaid
flowchart TD
    MainModule["main module"] --> CoreModule["modules/core"]
    MainModule --> GrelModule["modules/grel"] 
    MainModule --> ButterflyFramework["butterfly framework"]
    
    ServerModule["server module"] --> MainModule
    ServerModule --> JettyServer["jetty-server"]
    ServerModule --> JettyWebapp["jetty-webapp"]
    
    ExtensionModules["Extension modules"] --> MainModule
    ExtensionModules --> ServletAPI["javax.servlet-api (provided)"]
    
    PackagingModule["packaging module"] --> ServerModule
    PackagingModule --> JRE["Embedded JRE"]
```

Sources: [main/pom.xml:178-194](), [server/pom.xml:149-181](), [extensions/database/pom.xml:61-67]()

### Build Plugin Configuration

The build process uses several Maven plugins for compilation, testing, and packaging:

```mermaid
flowchart LR
    CompilerPlugin["maven-compiler-plugin"] --> JavaCompilation["Java compilation"]
    SurefirePlugin["maven-surefire-plugin"] --> TestExecution["TestNG execution"] 
    JacocoPlugin["jacoco-maven-plugin"] --> CodeCoverage["Coverage reports"]
    DependencyPlugin["maven-dependency-plugin"] --> LibCopy["Copy dependencies to webapp/WEB-INF/lib"]
    JarPlugin["maven-jar-plugin"] --> JarCreation["JAR artifact creation"]
```

Sources: [pom.xml:142-174](), [main/pom.xml:45-130]()

### Test Matrix Generation

To optimize CI performance, Cypress tests run in parallel using a dynamically generated test matrix. The `build-test-matrix.js` script creates test groups that execute in separate GitHub Actions jobs.

Sources: [main/tests/cypress/build-test-matrix.js:1-56]()

## Build and Release Process

### Compilation and Packaging Flow

```mermaid
flowchart TD
    MavenCompile["mvn compile"] --> JavaClasses["Java classes compiled"]
    MavenCompile --> ResourceCopy["Resources copied to target/"]
    
    WebappDeps["npm install"] --> JSLibsCopy["JS dependencies copied"]
    
    JavaClasses --> JarCreation["maven-jar-plugin creates JARs"]
    ResourceCopy --> JarCreation
    JSLibsCopy --> WebappBundle["webapp/ bundle created"]
    
    JarCreation --> DependencyCopy["maven-dependency-plugin copies JARs to webapp/WEB-INF/lib/"]
    WebappBundle --> DependencyCopy
    
    DependencyCopy --> MavenPackage["mvn package"]
    MavenPackage --> PlatformPackaging["Platform-specific packaging"]
```

Sources: [main/pom.xml:77-91](), [.github/workflows/snapshot_release.yml:62-72]()

### Platform-Specific Build Artifacts

OpenRefine generates multiple platform-specific distributions using different packaging strategies:

| Platform | Build Target | Assembly Descriptor | JRE Included |
|----------|--------------|-------------------|-------------|
| Linux | `linux.xml` | `tar.gz` | No |
| Windows | `windows-with-jre.xml` | `zip` | Yes |
| Windows | `windows-without-jre.xml` | `zip` | No |
| macOS | `appbundle-maven-plugin` | `dmg` | Yes |

Sources: [packaging/pom.xml:56-82]()

### macOS Build Process & Code Signing

The macOS build process includes code signing and notarization utilities such as `.github/workflows/release/add_apple_keys.sh` and `packaging/apple_certs/codesign.sh`. The codesigning script uses `codesignJarsInDir` to inspect JAR files, unpack them to temporary directories, sign `.dylib` and `.jnilib` binaries, and re-archive them [sources: packaging/apple_certs/codesign.sh:7-41]().

```mermaid
flowchart TD
    AppBundle["appbundle-maven-plugin creates .app"] --> WebappCopy["Copy webapp/ to .app/Contents/Resources/"]
    WebappCopy --> JREDownload["Download and extract JRE"]
    JREDownload --> JRECleanup["Remove man pages and legal/ for codesigning"]
    JRECleanup --> CodesignJRE["codesign JRE with Apple certificate"]
    CodesignJRE --> CodesignJars["codesign native JARs via codesign.sh"]
    CodesignJars --> CodesignApp["codesign .app bundle"]
    CodesignApp --> CreateDMG["dmgbuild creates .dmg"]
```

Sources: [packaging/apple_certs/codesign.sh:7-46](), [.github/workflows/release/add_apple_keys.sh:1-21]()

### Dependency Management with Dependabot

OpenRefine uses Dependabot to manage updates across Maven (`pom.xml`), npm (`main/webapp` and `main/tests/cypress`), and GitHub Actions [sources: .github/dependabot.yml:1-48]().

```yaml
version: 2
updates:
  - package-ecosystem: maven
    directory: "/"
    schedule:
      interval: "weekly"
  - package-ecosystem: "npm"
    directory: "main/webapp"
    schedule:
      interval: "weekly"
```

Sources: [.github/dependabot.yml:1-30]()

## Conclusion

OpenRefine's CI system provides automated testing and release management to ensure code quality and streamline development. By understanding the CI workflows, build scripts, and Dependabot policies, contributors can effectively maintain high-quality code across platforms.

---

# Page: Frontend Dependencies and Package Management

# Frontend Dependencies and Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [extensions/wikibase/src/org/openrefine/wikibase/editing/EditBatchProcessor.java](extensions/wikibase/src/org/openrefine/wikibase/editing/EditBatchProcessor.java)
- [extensions/wikibase/src/org/openrefine/wikibase/editing/MediaFileUtils.java](extensions/wikibase/src/org/openrefine/wikibase/editing/MediaFileUtils.java)
- [extensions/wikibase/src/org/openrefine/wikibase/editing/NewEntityLibrary.java](extensions/wikibase/src/org/openrefine/wikibase/editing/NewEntityLibrary.java)
- [extensions/wikibase/src/org/openrefine/wikibase/operations/PerformWikibaseEditsOperation.java](extensions/wikibase/src/org/openrefine/wikibase/operations/PerformWikibaseEditsOperation.java)
- [extensions/wikibase/src/org/openrefine/wikibase/qa/scrutinizers/FileNameScrutinizer.java](extensions/wikibase/src/org/openrefine/wikibase/qa/scrutinizers/FileNameScrutinizer.java)
- [extensions/wikibase/src/org/openrefine/wikibase/updates/MediaInfoEdit.java](extensions/wikibase/src/org/openrefine/wikibase/updates/MediaInfoEdit.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/editing/EditBatchProcessorTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/editing/EditBatchProcessorTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/editing/MediaFileUtilsTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/editing/MediaFileUtilsTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/editing/ReconEntityRewriterTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/editing/ReconEntityRewriterTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/operations/PerformWikibaseEditsOperationTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/operations/PerformWikibaseEditsOperationTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/qa/scrutinizers/FileNameScrutinizerTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/qa/scrutinizers/FileNameScrutinizerTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/schema/WikibaseSchemaTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/schema/WikibaseSchemaTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/updates/MediaInfoEditTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/updates/MediaInfoEditTest.java)
- [main/tests/cypress/.prettierignore](main/tests/cypress/.prettierignore)
- [main/tests/cypress/.prettierrc.json](main/tests/cypress/.prettierrc.json)
- [main/webapp/dependencies.json](main/webapp/dependencies.json)
- [main/webapp/modules/core/scripts/dialogs/scatterplot-dialog.js](main/webapp/modules/core/scripts/dialogs/scatterplot-dialog.js)
- [main/webapp/modules/core/scripts/facets/facet.js](main/webapp/modules/core/scripts/facets/facet.js)
- [main/webapp/modules/core/scripts/facets/list-facet.js](main/webapp/modules/core/scripts/facets/list-facet.js)
- [main/webapp/modules/core/scripts/facets/range-facet.js](main/webapp/modules/core/scripts/facets/range-facet.js)
- [main/webapp/modules/core/scripts/facets/scatterplot-facet.js](main/webapp/modules/core/scripts/facets/scatterplot-facet.js)
- [main/webapp/modules/core/scripts/facets/text-search-facet.js](main/webapp/modules/core/scripts/facets/text-search-facet.js)
- [main/webapp/modules/core/scripts/facets/timerange-facet.js](main/webapp/modules/core/scripts/facets/timerange-facet.js)
- [main/webapp/modules/core/scripts/views/data-table/menu-facets.js](main/webapp/modules/core/scripts/views/data-table/menu-facets.js)
- [main/webapp/package-lock.json](main/webapp/package-lock.json)
- [main/webapp/package.json](main/webapp/package.json)
- [modules/core/src/main/java/com/google/refine/model/ColumnModel.java](modules/core/src/main/java/com/google/refine/model/ColumnModel.java)

</details>



This document describes OpenRefine's frontend dependency management system, which uses npm and yarn for package management combined with a custom file copying mechanism to integrate JavaScript libraries into the webapp structure. The system manages third-party JavaScript libraries, CSS files, and internationalization resources that power OpenRefine's web-based user interface.

For information about the overall build system, see [Build System](#2.1). For details about the frontend architecture and JavaScript modules, see [Client-Side Architecture](#4.1).

## Package Configuration

OpenRefine's frontend dependencies are managed through a standard npm/yarn `package.json` configuration located in the webapp directory [main/webapp/package.json:1-23](). The project is configured as an ES module with specific engine requirements and package manager constraints.

```mermaid
graph TB
    subgraph "Package_Configuration"
        PackageJSON["main/webapp/package.json"]
        LockFile["main/webapp/package-lock.json"]
        EngineReqs["Engine_Requirements"]
    end
    
    subgraph "Core_Dependencies"
        jQuery["jquery@3.7.1"]
        jQueryMigrate["jquery-migrate@3.6.0"]
        jQueryUI["jquery-ui@1.14.2"]
        jQueryI18n["@wikimedia/jquery.i18n@1.0.9"]
        Select2["select2@4.1.0"]
        TableSorter["tablesorter@2.32.0"]
        Underscore["underscore@1.13.8"]
        JSCookie["js-cookie@3.0.8"]
    end
    
    PackageJSON --> jQuery
    PackageJSON --> jQueryMigrate
    PackageJSON --> jQueryUI
    PackageJSON --> jQueryI18n
    PackageJSON --> Select2
    PackageJSON --> TableSorter
    PackageJSON --> Underscore
    PackageJSON --> JSCookie
    
    EngineReqs --> NodeJS["Node.js_>=_24.0.0"]
    EngineReqs --> NPM["npm_>=_11.16.0"]
    EngineReqs --> Yarn["yarn_>=_4.17.1"]
```

The package configuration specifies exact version requirements and engine compatibility constraints to ensure consistent builds across development environments [main/webapp/package.json:1-23]().

Sources: [main/webapp/package.json:1-23](), [main/webapp/package-lock.json:1-83]()

## Dependency Installation and Processing

OpenRefine uses a custom dependency copying mechanism rather than traditional bundling. After package installation, a postinstall script executes `copy-dependencies.js` to selectively extract and organize files [main/webapp/package.json:7-9]().

```mermaid
flowchart TD
    NpmInstall["yarn_install"] --> NodeModules["node_modules/"]
    NpmInstall --> PostInstall["postinstall_script"]
    PostInstall --> CopyDeps["copy-dependencies.js"]
    CopyDeps --> DepsConfig["dependencies.json"]
    DepsConfig --> FileMapping["File_Mapping_Rules"]
    FileMapping --> WebappFiles["Webapp_File_Structure"]
    
    subgraph "File_Copy_Process"
        SourceFiles["Source_Files_in_node_modules"]
        TargetDirs["Target_Directories"]
        SpecificFiles["Individual_File_Copies"]
    end
    
    DepsConfig --> SourceFiles
    SourceFiles --> TargetDirs
    SourceFiles --> SpecificFiles
    TargetDirs --> WebappFiles
    SpecificFiles --> WebappFiles
```

The `dependencies.json` configuration file defines both directory structures to create and specific file mappings from the installed packages to the webapp directory structure.

Sources: [main/webapp/package.json:7-9](), [main/webapp/dependencies.json:1-40]()

## Dependency Mapping Configuration

The dependency copying process is controlled by a detailed mapping configuration that specifies exactly which files from each package should be copied and where they should be placed in the webapp structure.

| Package | Source Files | Target Location | Purpose |
|---------|-------------|-----------------|---------|
| `jquery` | `dist/jquery.js` | `jquery.js` | Core jQuery library [main/webapp/package.json:14]() |
| `jquery-migrate` | `dist/jquery-migrate.js` | `jquery-migrate.js` | jQuery compatibility layer [main/webapp/package.json:15]() |
| `jquery-ui` | `dist/jquery-ui.js` | `jquery-ui.js` | jQuery UI widgets [main/webapp/package.json:16]() |
| `tablesorter` | `dist/js/jquery.tablesorter.js` | `tablesorter/jquery.tablesorter.js` | Table sorting functionality [main/webapp/package.json:19]() |
| `tablesorter` | `dist/css/theme.blue.css` | `tablesorter/theme.blue.css` | Table sorting styles [main/webapp/package.json:19]() |
| `select2` | `dist/js/select2.js` | `select2/select2.js` | Advanced select controls [main/webapp/package.json:18]() |
| `select2` | `dist/css/select2.css` | `select2/select2.css` | Select2 styles [main/webapp/package.json:18]() |
| `underscore` | `underscore.js` | `underscore.js` | Utility functions [main/webapp/package.json:20]() |
| `js-cookie` | `dist/js.cookie.js` | `js.cookie.js` | Cookie management [main/webapp/package.json:17]() |
| `@wikimedia/jquery.i18n` | Multiple language files | `jquery.i18n/` directory | Internationalization support [main/webapp/package.json:13]() |

The system creates specific directories (`tablesorter`, `jquery.i18n`, `jquery.i18n/languages`, `select2`) and maps individual files from complex package structures into simplified paths within the webapp.

Sources: [main/webapp/package.json:12-21](), [main/webapp/dependencies.json:2-39]()

## Internationalization Dependencies

OpenRefine includes comprehensive internationalization support through the Wikimedia jQuery i18n library (`@wikimedia/jquery.i18n`) [main/webapp/package.json:13](). The dependency mapping includes numerous language-specific modules and core i18n functionality.

```mermaid
graph LR
    subgraph "i18n_Package_Structure"
        WikimediaI18n["@wikimedia/jquery.i18n"]
        CoreFiles["Core_i18n_Files"]
        LanguageFiles["Language_Specific_Files"]
        ParserFiles["Parser_Components"]
    end
    
    subgraph "Target_Structure"
        I18nDir["jquery.i18n/"]
        LanguagesDir["jquery.i18n/languages/"]
    end
    
    WikimediaI18n --> CoreFiles
    WikimediaI18n --> LanguageFiles
    WikimediaI18n --> ParserFiles
    
    CoreFiles --> I18nDir
    LanguageFiles --> LanguagesDir
    ParserFiles --> I18nDir
    
    subgraph "Language_Support"
        BS["bs.js"]
        FI["fi.js"]
        HE["he.js"]
        HU["hu.js"]
        RU["ru.js"]
        UK["uk.js"]
        Others["additional_languages"]
    end
    
    LanguageFiles --> BS
    LanguageFiles --> FI
    LanguageFiles --> HE
    LanguageFiles --> HU
    LanguageFiles --> RU
    LanguageFiles --> UK
    LanguageFiles --> Others
```

The internationalization system includes parser components for CLDR plural rules, bidirectional text support, fallback mechanisms, and language-specific formatting rules.

Sources: [main/webapp/package.json:13](), [main/webapp/dependencies.json:17-38]()

## Automated Dependency Updates

OpenRefine uses GitHub's Dependabot service to automatically monitor and update frontend dependencies [.github/dependabot.yml:1-47](). The system is configured to check for updates weekly and create pull requests for available updates.

```mermaid
graph TB
    subgraph "Dependabot_Configuration"
        DependabotYML[".github/dependabot.yml"]
        UpdateSchedule["Weekly_Schedule"]
        PackageEcosystems["Package_Ecosystems"]
    end
    
    subgraph "Monitored_Systems"
        WebappNPM["main/webapp_NPM"]
        CypressNPM["main/tests/cypress_NPM"]  
        MavenDeps["Maven_Dependencies"]
        GitHubActions["GitHub_Actions"]
    end
    
    subgraph "Update_Behavior"
        PRLimit["15_PR_Limit_for_Maven"]
        IgnoredDeps["Ignored_Dependencies"]
        GroupedUpdates["Grouped_Cypress_Updates"]
    end
    
    DependabotYML --> UpdateSchedule
    UpdateSchedule --> PackageEcosystems
    PackageEcosystems --> WebappNPM
    PackageEcosystems --> CypressNPM
    PackageEcosystems --> MavenDeps
    PackageEcosystems --> GitHubActions
    
    WebappNPM --> PRLimit
    MavenDeps --> IgnoredDeps
    CypressNPM --> GroupedUpdates
```

The Dependabot configuration includes specific rules for different package ecosystems, with weekly updates for npm dependencies (`main/webapp` and `main/tests/cypress`), monthly updates for GitHub Actions, and special handling for Cypress test dependencies through grouped updates [.github/dependabot.yml:22-47]().

Sources: [.github/dependabot.yml:1-47]()

## Integration with Build System

The frontend dependency management integrates with OpenRefine's broader Maven build system through the webapp module structure. The package-based dependency management operates independently during setup but coordinates with the overall build process.

```mermaid
sequenceDiagram
    participant Maven as "Maven_Build"
    participant WebApp as "main/webapp"
    participant NPM as "yarn_install"
    participant CopyScript as "copy-dependencies.js"
    participant WebFiles as "Webapp_Files"
    
    Maven->>WebApp: Process_webapp_module
    WebApp->>NPM: Execute_yarn_install
    NPM->>NPM: Download_to_node_modules
    NPM->>CopyScript: Trigger_postinstall_script
    CopyScript->>WebFiles: Copy_configured_files
    WebFiles->>Maven: Files_ready_for_packaging
```

The Maven build system processes the webapp module, which triggers package dependency installation and the custom file copying process, ensuring that all required JavaScript libraries and resources are properly positioned for the final application packaging [main/webapp/package.json:7-8]().

Sources: [main/webapp/package.json:7-8](), [main/webapp/dependencies.json:1-40]()

---

# Page: Java Unit Tests and Benchmarks

# Java Unit Tests and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/src/main/java/org/openrefine/benchmark/ApacheLevenshteinBenchmark.java](benchmark/src/main/java/org/openrefine/benchmark/ApacheLevenshteinBenchmark.java)
- [benchmark/src/main/java/org/openrefine/benchmark/KNNLevenshteinClusteringBenchmark.java](benchmark/src/main/java/org/openrefine/benchmark/KNNLevenshteinClusteringBenchmark.java)
- [extensions/database/tests/log4j-test.properties](extensions/database/tests/log4j-test.properties)
- [extensions/jython/tests/src/tests.log4j.properties](extensions/jython/tests/src/tests.log4j.properties)
- [extensions/wikibase/src/org/openrefine/wikibase/exporters/SchemaExporter.java](extensions/wikibase/src/org/openrefine/wikibase/exporters/SchemaExporter.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/commands/CommandTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/commands/CommandTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/exporters/SchemaExporterTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/exporters/SchemaExporterTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/functions/WikibaseIssuesFunctionTests.java](extensions/wikibase/tests/src/org/openrefine/wikibase/functions/WikibaseIssuesFunctionTests.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/operations/OperationTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/operations/OperationTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/schema/ExpressionContextTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/schema/ExpressionContextTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/testing/JacksonSerializationTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/testing/JacksonSerializationTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/testing/TestingData.java](extensions/wikibase/tests/src/org/openrefine/wikibase/testing/TestingData.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/testing/WikidataRefineTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/testing/WikidataRefineTest.java)
- [extensions/wikibase/tests/src/tests.log4j.properties](extensions/wikibase/tests/src/tests.log4j.properties)
- [main/tests/data/acm_large.txt](main/tests/data/acm_large.txt)
- [main/tests/data/persons_with_empty_column.csv](main/tests/data/persons_with_empty_column.csv)
- [main/tests/data/sample.ods](main/tests/data/sample.ods)
- [main/tests/server/src/com/google/refine/commands/browsing/GetClusteringFunctionsAndDistancesCommandTest.java](main/tests/server/src/com/google/refine/commands/browsing/GetClusteringFunctionsAndDistancesCommandTest.java)
- [main/tests/server/src/com/google/refine/commands/cell/EditOneCellCommandTests.java](main/tests/server/src/com/google/refine/commands/cell/EditOneCellCommandTests.java)
- [main/tests/server/src/com/google/refine/commands/expr/GetExpressionLanguageInfoCommandTests.java](main/tests/server/src/com/google/refine/commands/expr/GetExpressionLanguageInfoCommandTests.java)
- [main/tests/server/src/com/google/refine/importers/ExcelImporterTests.java](main/tests/server/src/com/google/refine/importers/ExcelImporterTests.java)
- [main/tests/server/src/com/google/refine/importers/FixedWidthImporterTests.java](main/tests/server/src/com/google/refine/importers/FixedWidthImporterTests.java)
- [main/tests/server/src/com/google/refine/importers/ImporterUtilitiesTests.java](main/tests/server/src/com/google/refine/importers/ImporterUtilitiesTests.java)
- [main/tests/server/src/com/google/refine/importers/LineBasedImporterTests.java](main/tests/server/src/com/google/refine/importers/LineBasedImporterTests.java)
- [main/tests/server/src/com/google/refine/importers/SeparatorBasedImporterTests.java](main/tests/server/src/com/google/refine/importers/SeparatorBasedImporterTests.java)
- [main/tests/server/src/tests.log4j.properties](main/tests/server/src/tests.log4j.properties)
- [modules/core/src/main/java/com/google/refine/clustering/knn/ApacheLevenshteinDistance.java](modules/core/src/main/java/com/google/refine/clustering/knn/ApacheLevenshteinDistance.java)
- [modules/core/src/main/java/com/google/refine/importers/ImporterUtilities.java](modules/core/src/main/java/com/google/refine/importers/ImporterUtilities.java)
- [modules/core/src/main/java/com/google/refine/importers/ImportingParserBase.java](modules/core/src/main/java/com/google/refine/importers/ImportingParserBase.java)
- [modules/core/src/main/java/com/google/refine/importers/TabularImportingParserBase.java](modules/core/src/main/java/com/google/refine/importers/TabularImportingParserBase.java)
- [modules/core/src/main/java/com/google/refine/importers/tree/TreeImportingParserBase.java](modules/core/src/main/java/com/google/refine/importers/tree/TreeImportingParserBase.java)
- [modules/core/src/test/java/com/google/refine/clustering/knn/kNNClustererTests.java](modules/core/src/test/java/com/google/refine/clustering/knn/kNNClustererTests.java)
- [modules/core/src/test/java/com/google/refine/importers/ImporterTest.java](modules/core/src/test/java/com/google/refine/importers/ImporterTest.java)
- [modules/core/src/test/java/com/google/refine/util/TestUtils.java](modules/core/src/test/java/com/google/refine/util/TestUtils.java)
- [modules/grel/src/test/java/com/google/refine/grel/GrelTestBase.java](modules/grel/src/test/java/com/google/refine/grel/GrelTestBase.java)
- [modules/grel/src/test/java/com/google/refine/grel/controls/FilterTests.java](modules/grel/src/test/java/com/google/refine/grel/controls/FilterTests.java)
- [modules/grel/src/test/java/com/google/refine/grel/controls/ForEachIndexTests.java](modules/grel/src/test/java/com/google/refine/grel/controls/ForEachIndexTests.java)
- [modules/grel/src/test/java/com/google/refine/grel/controls/ForEachTests.java](modules/grel/src/test/java/com/google/refine/grel/controls/ForEachTests.java)
- [modules/grel/src/test/java/com/google/refine/grel/controls/ForRangeTests.java](modules/grel/src/test/java/com/google/refine/grel/controls/ForRangeTests.java)
- [server/src/com/google/util/logging/IndentingLayout.java](server/src/com/google/util/logging/IndentingLayout.java)
- [server/src/log4j2.properties](server/src/log4j2.properties)

</details>



This page documents OpenRefine's Java testing infrastructure, covering the TestNG-based server test suites located in `main/tests/server` and `modules/*/src/test`, key test utility classes, logging configuration for tests, and performance measurement via the JMH benchmark module.

---

## 1. Test Suite Organization and TestNG Framework

OpenRefine uses **TestNG** as its primary testing framework for Java backend testing. The test suites are partitioned across multiple modules to mirror the build structure:
- **Server and Core Tests**: Located in `main/tests/server/src/com/google/refine/`, covering commands (`[main/tests/server/src/com/google/refine/commands/cell/EditOneCellCommandTests.java:26-117]()`), importers (`[main/tests/server/src/com/google/refine/importers/SeparatorBasedImporterTests.java:63-105]()`, `[main/tests/server/src/com/google/refine/importers/ExcelImporterTests.java:83-130]()`), browsing, and expression evaluations.
- **Module-Specific Tests**: Located under individual modules, such as GREL tests in `modules/grel/src/test/java/com/google/refine/grel/controls/ForEachTests.java` (`[modules/grel/src/test/java/com/google/refine/grel/controls/ForEachTests.java:43-108]()`).
- **Extension Tests**: Located within extensions, such as Wikibase tests in `extensions/wikibase/tests/src/`.

Base test classes provide boilerplate setup, mock servlet requests/responses, and temporary project environments. For example, `ImporterTest` and `RefineTest` handle lifecycle management before and after methods run.

```mermaid
graph TD
    subcode["Code Entity Space"]
        RT["RefineTest (Base Class)"] --> IT["ImporterTest"]
        IT --> SBIT["SeparatorBasedImporterTests"]
        IT --> EIT["ExcelImporterTests"]
        GTB["GrelTestBase"] --> FET["ForEachTests"]
        RT --> EOCT["EditOneCellCommandTests"]
    end

    subdiagram["TestNG Execution Scope"]
        TestNG["TestNG Runner"] --> RT
        TestNG --> GTB
    end

    Sources: "main/tests/server/src/com/google/refine/importers/SeparatorBasedImporterTests.java:63-90", "main/tests/server/src/com/google/refine/importers/ExcelImporterTests.java:83-130", "modules/grel/src/test/java/com/google/refine/grel/controls/ForEachTests.java:43-55", "main/tests/server/src/com/google/refine/commands/cell/EditOneCellCommandTests.java:26-49"
```

Sources: `[main/tests/server/src/com/google/refine/importers/SeparatorBasedImporterTests.java:63-90](), [main/tests/server/src/com/google/refine/importers/ExcelImporterTests.java:83-130](), [modules/grel/src/test/java/com/google/refine/grel/controls/ForEachTests.java:43-55](), [main/tests/server/src/com/google/refine/commands/cell/EditOneCellCommandTests.java:26-49]()`

---

## 2. Test Utilities and Assertions (`TestUtils`)

The `TestUtils` class (`[modules/core/src/test/java/com/google/refine/util/TestUtils.java:53-62]`) provides helper methods for JSON comparison, serialization validation, and temporary directory management.

Key utility methods include:
- `TestUtils.assertEqualsAsJson(String actual, String expected)`: Parses both strings into Jackson `JsonNode` instances and compares them while enforcing key ordering and strict duplicate detection (`[modules/core/src/test/java/com/google/refine/util/TestUtils.java:83-94]`).
- `TestUtils.isSerializedTo(Object o, String targetJson)`: Validates that a model or command object serializes into the exact expected JSON layout (`[modules/core/src/test/java/com/google/refine/util/TestUtils.java:111-134]`).
- `TestUtils.createTempDirectory(String name)`: Generates isolated temporary directories for file operation tests (`[modules/core/src/test/java/com/google/refine/util/TestUtils.java:72-78]`).

```mermaid
graph TD
    subcode["Code Entity Space"]
        TU["TestUtils"] --> AAI["assertEqualsAsJson()"]
        TU --> IST["isSerializedTo()"]
        TU --> CTD["createTempDirectory()"]
        AAI --> JN["JsonNode Parser"]
        IST --> SW["ParsingUtilities.saveWriter"]
    end

    Sources: "modules/core/src/test/java/com/google/refine/util/TestUtils.java:53-134"
```

Sources: `[modules/core/src/test/java/com/google/refine/util/TestUtils.java:53-134]()`

---

## 3. Logging Configuration and IndentingLayout

OpenRefine test suites use Log4j2 configuration files (such as `tests.log4j.properties` under test resources) to control verbosity during test execution. 

A specialized log formatter, `IndentingLayout` (`[server/src/com/google/util/logging/IndentingLayout.java:48-54]()`), monitors log messages for entering (`> `) and exiting (`< `) markers, automatically adjusting indentation depth to visually trace call trees during debugging.

```mermaid
graph TD
    subcode["Code Entity Space"]
        LE["LogEvent"] --> IL["IndentingLayout.toSerializable()"]
        IL --> CheckMsg{"Message starts with '< ' or '> ' ?"}
        CheckMsg -->|"> "| Inc["indentation++"]
        CheckMsg -->|"< "| Dec["indentation--"]
        IL --> Format["Format Timestamp & Logger Context"]
        Format --> ApplyIndent["Apply Indentation Padding"]
        ApplyIndent --> Out["Return Formatted Log String"]
    end

    Sources: "server/src/com/google/util/logging/IndentingLayout.java:48-138"
```

Sources: `[server/src/com/google/util/logging/IndentingLayout.java:48-138]()`

---

## 4. JMH Benchmark Module

Performance-critical algorithms (such as string distance metrics and kNN clustering) are benchmarked using the **Java Microbenchmark Harness (JMH)** located in the `benchmark/` module (`[benchmark/README.md]`).

### Benchmark Classes
- `org.openrefine.benchmark.ApacheLevenshteinBenchmark`: Measures execution throughput and latency for Levenshtein distance calculations.
- `org.openrefine.benchmark.KNNLevenshteinClusteringBenchmark`: Evaluates performance characteristics of clustering datasets using kNN algorithms.

```mermaid
graph TD
    subcode["Code Entity Space"]
        JMH["JMH Harness Engine"] --> ALB["ApacheLevenshteinBenchmark"]
        JMH --> KLCB["KNNLevenshteinClusteringBenchmark"]
        ALB --> ALD["ApacheLevenshteinDistance"]
        KLCB --> KNC["kNNClusterer"]
    end

    Sources: "benchmark/src/main/java/org/openrefine/benchmark/ApacheLevenshteinBenchmark.java", "benchmark/src/main/java/org/openrefine/benchmark/KNNLevenshteinClusteringBenchmark.java"
```

Sources: `[benchmark/README.md]`, `[benchmark/src/main/java/org/openrefine/benchmark/ApacheLevenshteinBenchmark.java]`, `[benchmark/src/main/java/org/openrefine/benchmark/KNNLevenshteinClusteringBenchmark.java]()`

---

# Page: Extensions

# Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/pom.xml](benchmark/pom.xml)
- [extensions/database/pom.xml](extensions/database/pom.xml)
- [extensions/jython/module/MOD-INF/controller.js](extensions/jython/module/MOD-INF/controller.js)
- [extensions/jython/module/MOD-INF/module.properties](extensions/jython/module/MOD-INF/module.properties)
- [extensions/jython/pom.xml](extensions/jython/pom.xml)
- [extensions/pc-axis/pom.xml](extensions/pc-axis/pom.xml)
- [extensions/pom.xml](extensions/pom.xml)
- [main/pom.xml](main/pom.xml)
- [main/webapp/WEB-INF/butterfly.properties](main/webapp/WEB-INF/butterfly.properties)
- [main/webapp/WEB-INF/modules.properties](main/webapp/WEB-INF/modules.properties)
- [main/webapp/modules/core/MOD-INF/module.properties](main/webapp/modules/core/MOD-INF/module.properties)
- [packaging/pom.xml](packaging/pom.xml)
- [pom.xml](pom.xml)
- [server/pom.xml](server/pom.xml)

</details>



This document provides a high-level overview of OpenRefine's extension system and its bundled extensions. OpenRefine utilizes a modular architecture built on top of the Butterfly framework, enabling developers to plug in custom data importers, exporters, expression languages, and integration services without modifying core classes [main/webapp/WEB-INF/modules.properties:1-8]().

For deep technical details on specific child topics, refer to the following child pages:
- [Extension Architecture](#6.1)
- [Wikibase Extension](#6.2)
- [Database Extension](#6.3)
- [Other Extensions](#6.4)

---

## Extension System Overview

OpenRefine extensions reside inside the `extensions/` directory [pom.xml:64-67]() and are automatically discovered and initialized during application startup. Each extension package configures its module metadata through `module.properties` [extensions/jython/module/MOD-INF/module.properties:1-4]() and initializes its runtime hooks via `controller.js` [extensions/jython/module/MOD-INF/controller.js:34-52]().

Diagram: Extension Lifecycle and Configuration Integration
```mermaid
graph TB
    subgraph "Natural Language Space"
        ExtensionFolder["Extension Directory Folder"]
        ExtensionConfig["Extension Properties File"]
    end

    subgraph "Code Entity Space"
        ModINF["MOD-INF/"]
        PropFile["module.properties"]
        Controller["controller.js init()"]
        Servlet["com.google.refine.RefineServlet"]
    end

    ExtensionFolder --> ModINF
    ExtensionConfig --> PropFile
    ModINF --> Controller
    Controller --> Servlet
```
Sources: `extensions/jython/module/MOD-INF/module.properties`, `extensions/jython/module/MOD-INF/controller.js`, `main/webapp/WEB-INF/modules.properties`

For details on how extensions are structured, built via Maven, and registered with core registries, see [Extension Architecture](#6.1).

---

## Bundled Extensions Overview

OpenRefine bundles several primary extensions providing advanced reconciliation, database integration, alternative scripting engines, and statistical data import.

Diagram: Bundled Extension Implementations
```mermaid
graph LR
    subgraph "Natural Language Space"
        PythonLang["Python Expression Language"]
        DatabaseConn["SQL Database Connector"]
        StatisticalData["PC-Axis Statistical Importer"]
    end

    subgraph "Code Entity Space"
        JythonModule["extensions/jython/module/MOD-INF/controller.js"]
        DatabaseModule["extensions/database/pom.xml"]
        PCAxisModule["extensions/pc-axis/pom.xml"]
    end

    PythonLang --> JythonModule
    DatabaseConn --> DatabaseModule
    StatisticalData --> PCAxisModule
```
Sources: `extensions/jython/module/MOD-INF/controller.js`, `extensions/database/pom.xml`, `extensions/pc-axis/pom.xml`

### Wikibase Extension
The Wikibase extension adds schema alignment, quality assurance scrutinizers, edit batch processing, media uploads, and QuickStatements export capabilities targeting Wikidata and custom Wikibase installations. For details, see [Wikibase Extension](#6.2).
Sources: `extensions/pom.xml:20-26`

### Database Extension
The Database extension manages connections to SQL databases (MySQL, MariaDB, PostgreSQL, and SQLite) and provides dedicated import controllers, saved connection profiles, and database exporters [extensions/database/pom.xml:1-179](). For details, see [Database Extension](#6.3).
Sources: `extensions/database/pom.xml:1-179`

### Jython and PC-Axis Extensions
OpenRefine also bundles specialized integrations including the Jython extension for Python-based expression evaluation [extensions/jython/module/MOD-INF/controller.js:34-52]() and the PC-Axis importer for statistical datasets [extensions/pc-axis/pom.xml:1-94](). For details, see [Other Extensions](#6.4).
Sources: `extensions/jython/pom.xml:1-105`, `extensions/pc-axis/pom.xml:1-94`

---

# Page: Extension Architecture

# Extension Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/pom.xml](benchmark/pom.xml)
- [extensions/database/pom.xml](extensions/database/pom.xml)
- [extensions/jython/module/MOD-INF/controller.js](extensions/jython/module/MOD-INF/controller.js)
- [extensions/jython/module/MOD-INF/module.properties](extensions/jython/module/MOD-INF/module.properties)
- [extensions/jython/pom.xml](extensions/jython/pom.xml)
- [extensions/pc-axis/pom.xml](extensions/pc-axis/pom.xml)
- [extensions/pom.xml](extensions/pom.xml)
- [extensions/wikibase/pom.xml](extensions/wikibase/pom.xml)
- [main/pom.xml](main/pom.xml)
- [main/webapp/WEB-INF/butterfly.properties](main/webapp/WEB-INF/butterfly.properties)
- [main/webapp/WEB-INF/modules.properties](main/webapp/WEB-INF/modules.properties)
- [main/webapp/modules/core/MOD-INF/module.properties](main/webapp/modules/core/MOD-INF/module.properties)
- [packaging/pom.xml](packaging/pom.xml)
- [pom.xml](pom.xml)
- [server/pom.xml](server/pom.xml)

</details>



This document describes OpenRefine's extension architecture, including how extensions are structured, loaded, and integrate with the core system. For information about specific extensions like Wikibase or Database, see [Wikibase Extension](#6.2) and [Database Extension](#6.3).

## Overview

OpenRefine's extension system allows additional functionality to be added without modifying the core codebase. Extensions can contribute commands, operations, importers, exporters, and client-side resources. The system uses the Butterfly framework for module discovery and lifecycle management.

Sources: [extensions/pom.xml:10-12](), [main/webapp/WEB-INF/modules.properties:1-8]()

## Extension Structure

Extensions follow a standardized directory structure and Maven-based build system. Each extension is a separate Maven module with specific integration points under the `extensions/` directory.

### Directory Layout

```mermaid
graph TD
    ext["extensions/pom.xml"] --> db["extensions/database/"]
    ext --> wiki["extensions/wikibase/"]
    ext --> jyt["extensions/jython/"]
    ext --> pca["extensions/pc-axis/"]
    
    db --> dbpom["pom.xml"]
    db --> dbsrc["src/"]
    db --> dbmod["module/MOD-INF/"]
    
    dbmod --> ctrl["controller.js"]
    dbmod --> prop["module.properties"]
    dbmod --> lib["lib/"]
    
    lib --> jar["openrefine-database.jar & runtime deps"]
```

**Extension Directory and Build Structure**

Sources: [extensions/pom.xml:20-26](), [extensions/database/pom.xml:1-10](), [extensions/database/pom.xml:21-30]()

### Maven Configuration

Extensions use a parent-child Maven relationship defined in `extensions/pom.xml` and individual extension `pom.xml` files with specific dependency scoping:

| Dependency | Scope | Purpose |
|------------|-------|---------|
| `core` (`org.openrefine`) | `provided` | Core OpenRefine backend services and APIs |
| `main` (`org.openrefine`) | `provided` | Main webapp module |
| `javax.servlet-api` | `provided` | Servlet container API |
| Extension-specific deps | `compile` / `runtime` | Extension libraries (JDBC drivers, client SDKs) |

The Maven build process uses the `maven-dependency-plugin` to automatically copy runtime dependencies into `module/MOD-INF/lib/` during compilation.

Sources: [extensions/database/pom.xml:11-16](), [extensions/database/pom.xml:43-58](), [extensions/database/pom.xml:63-75]()

## Extension Integration Points

Extensions integrate with OpenRefine through four primary programmatic mechanisms executed via `controller.js` and core service registries:

```mermaid
graph TB
    subgraph "Extension Code Entity Space"
        ctrl["extensions/*/module/MOD-INF/controller.js"]
    end
    
    subgraph "Core Registry Space"
        ctrl --> |"registerCommand"| rs["com.google.refine.RefineServlet"]
        ctrl --> |"registerOperation"| org["com.google.refine.operations.OperationRegistry"]
        ctrl --> |"registerFormat"| im["com.google.refine.importing.ImportingManager"]
        ctrl --> |"register"| csr["com.google.refine.client.ClientSideResourceManager"]
    end
    
    rs --> cmd["HTTP Command Handlers"]
    org --> hist["Project History & Undo/Redo"]
    im --> parsers["Data Format Parsers"]
    csr --> webapp["Web UI JavaScript/CSS Bundles"]
```

**Extension Integration Architecture and Code Mappings**

### Commands

Extensions register HTTP command handlers using `RefineServlet.registerCommand()` to process client requests:

```javascript
// Example from extension controller.js
var RS = Packages.com.google.refine.RefineServlet;
RS.registerCommand(module, "command-name", new CommandClass());
```

Commands handle custom backend endpoints for database connections, schema updates, or extended data processing.

### Operations

Operations represent data transformation steps that register with `OperationRegistry` and support project history undo/redo:

```javascript
var OR = Packages.com.google.refine.operations.OperationRegistry;
OR.registerOperation(module, "operation-type", OperationClass);
```

### Importers and Formats

Extensions can register new data formats, parser UIs, and format extensions via `ImportingManager`:

```javascript
var IM = Packages.com.google.refine.importing.ImportingManager;
IM.registerFormat("format-id", "format-label", "ParserUI", new ImporterClass());
IM.registerExtension(".ext", "format-id");
IM.registerMimeType("mime/type", "format-id");
```

### Client Resources

Extensions contribute JavaScript, CSS, and template files that are loaded and served dynamically through Butterfly and `ClientSideResourceManager`.

Sources: [extensions/database/pom.xml:21-61](), [extensions/jython/module/MOD-INF/module.properties:1-4]()

## Extension Loading Mechanism

OpenRefine uses the Butterfly framework (configured via `modules.properties` and `butterfly.properties`) to discover and load extensions at server startup:

```mermaid
sequenceDiagram
    participant Refine as "com.google.refine.Refine"
    participant Butterfly as "Butterfly Framework"
    participant ExtDir as "extensions/"
    participant Controller as "MOD-INF/controller.js"
    
    Refine->>Butterfly: Initialize Servlet Context & Modules
    Butterfly->>ExtDir: Scan submodules for MOD-INF/
    ExtDir->>Butterfly: Discovered module directories
    
    loop For each Extension Module
        Butterfly->>Controller: Evaluate MOD-INF/controller.js
        Controller->>RefineServlet: Register Commands & Operations
        Controller->>ImportingManager: Register Importers & Formats
    end
    
    Butterfly->>Refine: All modules loaded and wired
```

**Extension Loading Sequence and Component Registration**

### Discovery Process

1. **Module Scanning**: Butterfly scans the classpath and web application module directories (such as `extensions/`) for `MOD-INF/` descriptors.
2. **Configuration Reading**: `module.properties` specifies module metadata, required dependencies (e.g., `requires = core`), and templating flags.
3. **Controller Execution**: The Butterfly container executes `MOD-INF/controller.js` within the module context.
4. **Registry Binding**: Classes within the extension bind to core registries (`RefineServlet`, `OperationRegistry`, `ImportingManager`).

### Configuration Files

Each extension contains standard descriptors under `module/MOD-INF/`:

| File | Purpose |
|------|---------|
| `MOD-INF/controller.js` | Nashorn/Rhino JavaScript integration script executed at startup |
| `MOD-INF/module.properties` | Module metadata, versioning, and dependency declarations (`requires`) |
| `pom.xml` | Maven build specification and dependency tree |

Sources: [extensions/jython/module/MOD-INF/module.properties:1-4](), [main/webapp/WEB-INF/modules.properties:1-8]()

## Extension Lifecycle

Extensions follow a structured build, package, and runtime loading lifecycle within the Maven multi-module environment:

```mermaid
graph LR
    dev["Extension Source Code"] --> maven["mvn clean install (extensions/pom.xml)"]
    maven --> copy["maven-dependency-plugin Copies Libs"]
    copy --> target["module/MOD-INF/lib/"]
    target --> pack["Packaging Module (packaging/)"]
    pack --> boot["Server Startup (com.google.refine.Refine)"]
    boot --> load["Butterfly Module Loader"]
    load --> active["Active Runtime Extension"]

    style dev fill:#f9f
    style active fill:#9f9
```

**Extension Build and Runtime Lifecycle**

### Build Process

1. **Compilation**: Maven compiles Java source files under each extension's `src/` directory.
2. **Dependency Staging**: The `maven-dependency-plugin` execution phase copies runtime scope dependencies directly into the extension's `module/MOD-INF/lib/` folder.
3. **Packaging**: The server assembly bundles the main webapp alongside fully populated extension module directories.

### Runtime Integration

At server boot, Butterfly mounts each module (e.g., at `/extension/<modulename>/`), executes `controller.js`, and exposes extension endpoints to HTTP clients.

Sources: [extensions/pom.xml:20-26](), [extensions/database/pom.xml:40-60](), [server/pom.xml:78-86]()

## Creating New Extensions

To develop a new extension:

1. **Register Module**: Add the new artifact directory name to the `<modules>` list in `extensions/pom.xml`.
2. **Create Project Structure**: Set up an extension directory with `src/`, `tests/`, `pom.xml`, and `module/MOD-INF/`.
3. **Configure `module.properties`**: Define module properties including `name`, `description`, and `requires = core`.
4. **Implement Controller**: Create `module/MOD-INF/controller.js` to register commands, operations, and importers with core singletons.
5. **Build and Test**: Run `mvn clean install` from the root directory to compile and verify extension wiring.

Sources: [extensions/pom.xml:20-26](), [extensions/database/pom.xml:1-20](), [extensions/jython/module/MOD-INF/module.properties:1-4]()

---

# Page: Wikibase Extension

# Wikibase Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [extensions/database/module/langs/translation-br.json](extensions/database/module/langs/translation-br.json)
- [extensions/wikibase/module/MOD-INF/controller.js](extensions/wikibase/module/MOD-INF/controller.js)
- [extensions/wikibase/module/images/refresh-icon.svg](extensions/wikibase/module/images/refresh-icon.svg)
- [extensions/wikibase/module/images/wikibase-black-icon.svg](extensions/wikibase/module/images/wikibase-black-icon.svg)
- [extensions/wikibase/module/images/wikibase-upload-icon.svg](extensions/wikibase/module/images/wikibase-upload-icon.svg)
- [extensions/wikibase/module/langs/translation-en.json](extensions/wikibase/module/langs/translation-en.json)
- [extensions/wikibase/module/langs/translation-fr.json](extensions/wikibase/module/langs/translation-fr.json)
- [extensions/wikibase/module/scripts/menu-bar-extension.js](extensions/wikibase/module/scripts/menu-bar-extension.js)
- [extensions/wikibase/module/scripts/preview-tab.html](extensions/wikibase/module/scripts/preview-tab.html)
- [extensions/wikibase/module/scripts/schema-alignment-tab.html](extensions/wikibase/module/scripts/schema-alignment-tab.html)
- [extensions/wikibase/module/scripts/schema-alignment.js](extensions/wikibase/module/scripts/schema-alignment.js)
- [extensions/wikibase/module/scripts/warnings-renderer.js](extensions/wikibase/module/scripts/warnings-renderer.js)
- [extensions/wikibase/module/scripts/wikibase-manager.js](extensions/wikibase/module/scripts/wikibase-manager.js)
- [extensions/wikibase/module/scripts/wikibase-suggest.js](extensions/wikibase/module/scripts/wikibase-suggest.js)
- [extensions/wikibase/module/scripts/wikibase-ui.js](extensions/wikibase/module/scripts/wikibase-ui.js)
- [extensions/wikibase/module/styles/schema-alignment.css](extensions/wikibase/module/styles/schema-alignment.css)
- [extensions/wikibase/src/org/openrefine/wikibase/commands/ConnectionManager.java](extensions/wikibase/src/org/openrefine/wikibase/commands/ConnectionManager.java)
- [extensions/wikibase/src/org/openrefine/wikibase/commands/FetchManifestCommand.java](extensions/wikibase/src/org/openrefine/wikibase/commands/FetchManifestCommand.java)
- [extensions/wikibase/src/org/openrefine/wikibase/editing/EditBatchProcessor.java](extensions/wikibase/src/org/openrefine/wikibase/editing/EditBatchProcessor.java)
- [extensions/wikibase/src/org/openrefine/wikibase/editing/MediaFileUtils.java](extensions/wikibase/src/org/openrefine/wikibase/editing/MediaFileUtils.java)
- [extensions/wikibase/src/org/openrefine/wikibase/editing/NewEntityLibrary.java](extensions/wikibase/src/org/openrefine/wikibase/editing/NewEntityLibrary.java)
- [extensions/wikibase/src/org/openrefine/wikibase/operations/PerformWikibaseEditsOperation.java](extensions/wikibase/src/org/openrefine/wikibase/operations/PerformWikibaseEditsOperation.java)
- [extensions/wikibase/src/org/openrefine/wikibase/qa/EditInspector.java](extensions/wikibase/src/org/openrefine/wikibase/qa/EditInspector.java)
- [extensions/wikibase/src/org/openrefine/wikibase/qa/scrutinizers/EditScrutinizer.java](extensions/wikibase/src/org/openrefine/wikibase/qa/scrutinizers/EditScrutinizer.java)
- [extensions/wikibase/src/org/openrefine/wikibase/qa/scrutinizers/FileNameScrutinizer.java](extensions/wikibase/src/org/openrefine/wikibase/qa/scrutinizers/FileNameScrutinizer.java)
- [extensions/wikibase/src/org/openrefine/wikibase/qa/scrutinizers/ItemRequiresScrutinizer.java](extensions/wikibase/src/org/openrefine/wikibase/qa/scrutinizers/ItemRequiresScrutinizer.java)
- [extensions/wikibase/src/org/openrefine/wikibase/qa/scrutinizers/LabelScrutinizer.java](extensions/wikibase/src/org/openrefine/wikibase/qa/scrutinizers/LabelScrutinizer.java)
- [extensions/wikibase/src/org/openrefine/wikibase/updates/MediaInfoEdit.java](extensions/wikibase/src/org/openrefine/wikibase/updates/MediaInfoEdit.java)
- [extensions/wikibase/src/org/openrefine/wikibase/utils/HttpClient.java](extensions/wikibase/src/org/openrefine/wikibase/utils/HttpClient.java)
- [extensions/wikibase/tests/data/entitycache/entitycache-P17.json](extensions/wikibase/tests/data/entitycache/entitycache-P17.json)
- [extensions/wikibase/tests/data/entitycache/entitycache-P18.json](extensions/wikibase/tests/data/entitycache/entitycache-P18.json)
- [extensions/wikibase/tests/data/entitycache/entitycache-P633.json](extensions/wikibase/tests/data/entitycache/entitycache-P633.json)
- [extensions/wikibase/tests/data/entitycache/entitycache-Q16.json](extensions/wikibase/tests/data/entitycache/entitycache-Q16.json)
- [extensions/wikibase/tests/data/schema/warning_data_test.json](extensions/wikibase/tests/data/schema/warning_data_test.json)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/commands/LoginCommandTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/commands/LoginCommandTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/commands/PreviewWikibaseSchemaCommandTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/commands/PreviewWikibaseSchemaCommandTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/editing/EditBatchProcessorTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/editing/EditBatchProcessorTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/editing/MediaFileUtilsTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/editing/MediaFileUtilsTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/editing/ReconEntityRewriterTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/editing/ReconEntityRewriterTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/operations/PerformWikibaseEditsOperationTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/operations/PerformWikibaseEditsOperationTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/qa/EditInspectorTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/qa/EditInspectorTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/qa/scrutinizers/FileNameScrutinizerTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/qa/scrutinizers/FileNameScrutinizerTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/qa/scrutinizers/ItemRequiresScrutinizerTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/qa/scrutinizers/ItemRequiresScrutinizerTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/qa/scrutinizers/LabelScrutinizerTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/qa/scrutinizers/LabelScrutinizerTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/qa/scrutinizers/ScrutinizerTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/qa/scrutinizers/ScrutinizerTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/schema/WikibaseSchemaTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/schema/WikibaseSchemaTest.java)
- [extensions/wikibase/tests/src/org/openrefine/wikibase/updates/MediaInfoEditTest.java](extensions/wikibase/tests/src/org/openrefine/wikibase/updates/MediaInfoEditTest.java)
- [main/resources/com/google/refine/operations/OperationDescription_fr.properties](main/resources/com/google/refine/operations/OperationDescription_fr.properties)
- [main/src/com/google/refine/commands/OpenExtensionsDirCommand.java](main/src/com/google/refine/commands/OpenExtensionsDirCommand.java)
- [main/src/com/google/refine/commands/OpenWorkspaceDirCommand.java](main/src/com/google/refine/commands/OpenWorkspaceDirCommand.java)
- [main/src/com/google/refine/commands/browsing/ComputeFacetsCommand.java](main/src/com/google/refine/commands/browsing/ComputeFacetsCommand.java)
- [main/src/com/google/refine/commands/cell/EditOneCellCommand.java](main/src/com/google/refine/commands/cell/EditOneCellCommand.java)
- [main/webapp/modules/core/langs/translation-ar.json](main/webapp/modules/core/langs/translation-ar.json)
- [main/webapp/modules/core/langs/translation-br.json](main/webapp/modules/core/langs/translation-br.json)
- [main/webapp/modules/core/scripts/index/manage-extensions-ui.html](main/webapp/modules/core/scripts/index/manage-extensions-ui.html)
- [main/webapp/modules/core/scripts/index/manage-extensions-ui.js](main/webapp/modules/core/scripts/index/manage-extensions-ui.js)
- [main/webapp/modules/core/scripts/util/host.js](main/webapp/modules/core/scripts/util/host.js)
- [main/webapp/modules/core/styles/common.css](main/webapp/modules/core/styles/common.css)
- [modules/core/src/main/java/com/google/refine/model/ColumnModel.java](modules/core/src/main/java/com/google/refine/model/ColumnModel.java)
- [modules/core/src/main/java/com/google/refine/util/OpenDirectoryUtilities.java](modules/core/src/main/java/com/google/refine/util/OpenDirectoryUtilities.java)
- [modules/grel/src/main/resources/com/google/refine/grel/ControlDescription_fr.properties](modules/grel/src/main/resources/com/google/refine/grel/ControlDescription_fr.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/ControlEvalError_fr.properties](modules/grel/src/main/resources/com/google/refine/grel/ControlEvalError_fr.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/EvalErrorMessage.properties](modules/grel/src/main/resources/com/google/refine/grel/EvalErrorMessage.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/EvalErrorMessage_cs.properties](modules/grel/src/main/resources/com/google/refine/grel/EvalErrorMessage_cs.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/EvalErrorMessage_es.properties](modules/grel/src/main/resources/com/google/refine/grel/EvalErrorMessage_es.properties)
- [modules/grel/src/main/resources/com/google/refine/grel/EvalErrorMessage_fr.properties](modules/grel/src/main/resources/com/google/refine/grel/EvalErrorMessage_fr.properties)

</details>



The Wikibase extension for OpenRefine bridges tabular data wrangling with linked data repositories by enabling project-wide reconciliation against Wikibase instances, visual schema alignment, quality assurance (QA) inspection via scrutinizers, and automated batch editing. This document provides a full technical reference for the extension's internal architecture, data flow, and core classes.

For broader context on OpenRefine's module system, consult [Extension Architecture](#6.1).

## Overview and Extension Structure

The Wikibase extension is packaged as a standard Butterfly module located under `extensions/wikibase/`. It initializes via `MOD-INF/controller.js` and registers UI components, menu bindings, and backend commands that integrate deeply with OpenRefine's core export and reconciliation pipelines.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        MenuSystem["Menu System"]
        SchemaEditor["Schema Editor"]
        EditBatchProc["Edit Batch Processor"]
    end
    
    subgraph "CodeEntitySpace"
        MenuCtrl["extensions/wikibase/module/scripts/menu-bar-extension.js"]
        SchemaAlignment["extensions/wikibase/module/scripts/schema-alignment.js"]
        BatchProcJava["extensions/wikibase/src/org/openrefine/wikibase/editing/EditBatchProcessor.java"]
    end
    
    MenuSystem --> MenuCtrl
    SchemaEditor --> SchemaAlignment
    EditBatchProc --> BatchProcJava
```
*Figure 1: Bridging natural language capabilities to concrete code entities in the Wikibase extension.*

Sources: extensions/wikibase/module/scripts/schema-alignment.js, extensions/wikibase/module/scripts/menu-bar-extension.js

---

## Schema Alignment

Schema alignment allows users to map project columns and reconciled entities into Wikibase item and media structures (`ItemEdit`, `MediaInfoEdit`). The frontend schema interface is managed primarily via `extensions/wikibase/module/scripts/schema-alignment.js`, which constructs tab panels for schema configuration, issues (warnings), and edits preview [extensions/wikibase/module/scripts/schema-alignment.js:64-140]().

The schema editor supports binding column names, items, properties, qualifiers, and references, serialized into JSON structures that can be saved within the project metadata or exported via `WikibaseExporterMenuBar` [extensions/wikibase/module/scripts/menu-bar-extension.js:30-78]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SchemaTab["Schema Alignment Tab"]
        IssuesTab["Issues/Warnings Tab"]
        PreviewTab["Edits Preview Tab"]
    end
    
    subgraph "CodeEntitySpace"
        SchemaAlignmentJS["extensions/wikibase/module/scripts/schema-alignment.js"]
        SchemaHtml["extensions/wikibase/module/scripts/schema-alignment-tab.html"]
        PreviewHtml["extensions/wikibase/module/scripts/preview-tab.html"]
    end
    
    SchemaTab --> SchemaAlignmentJS
    SchemaAlignmentJS --> SchemaHtml
    IssuesTab --> SchemaAlignmentJS
    PreviewTab --> SchemaAlignmentJS
    SchemaAlignmentJS --> PreviewHtml
```
*Figure 2: Schema alignment frontend component architecture.*

Sources: extensions/wikibase/module/scripts/schema-alignment.js, extensions/wikibase/module/scripts/menu-bar-extension.js

---

## QA Scrutinizers and Edit Analysis

Before any edits are pushed to a Wikibase target, OpenRefine passes proposed entity updates through an inspection framework (`EditInspector` and specialized scrutinizers like `FileNameScrutinizer` and `ItemRequiresScrutinizer`). These scrutinizers analyze candidate edits against Wikibase constraints and domain rules, populating the warnings tab with actionable issue messages (such as missing descriptions or invalid filename formats).

| Scrutinizer Class / Component | Role & Function |
|-------------------------------|-----------------|
| `EditInspector` | Coordinates evaluation of all entity updates against registered QA scrutinizers. |
| `FileNameScrutinizer` | Validates media file names and upload paths against namespace constraints. |
| `ItemRequiresScrutinizer` | Checks whether newly created items include required statements (e.g., instance of `P31`). |

Sources: extensions/wikibase/src/org/openrefine/wikibase/qa/EditInspector.java, extensions/wikibase/src/org/openrefine/wikibase/qa/scrutinizers/FileNameScrutinizer.java

---

## Edit Batch Processing and Execution

Once schemas are aligned and validated, `EditBatchProcessor` takes over the execution lifecycle. It communicates with Wikibase via Wikidata Toolkit (WDTK) bindings (`WikibaseDataFetcher`, `WikibaseDataEditor`) to create new entities, update statements, handle rate-limiting parameters (`maxlag`), and track progress.

```mermaid
sequenceDiagram
    participant UI as PerformEditsDialog
    participant Proc as EditBatchProcessor
    participant Fetcher as WikibaseDataFetcher
    participant Editor as WikibaseDataEditor
    participant Wiki as Wikibase Instance

    UI->>Proc: performEdit()
    Proc->>Fetcher: Get existing entity state
    Fetcher-->>Proc: EntityDocument / null
    Proc->>Editor: createEntityDocument() / editEntityDocument()
    Editor->>Wiki: Submit API edit request
    Wiki-->>Editor: EditingResult / MediaWikiApiErrorException
    Editor-->>Proc: Return revision/page ID
    Proc-->>UI: Update progress & status
```
*Figure 3: Edit batch execution flow handled by EditBatchProcessor.*

Sources: extensions/wikibase/src/org/openrefine/wikibase/editing/EditBatchProcessor.java, extensions/wikibase/tests/src/org/openrefine/wikibase/editing/EditBatchProcessorTest.java

---

## Media Uploads

MediaInfo entities (such as files on Wikimedia Commons) are managed via `MediaInfoEdit` and `MediaFileUtils`. The extension supports uploading local or fetched files alongside structured metadata statements, captions, and wikitext descriptions [extensions/wikibase/src/org/openrefine/wikibase/updates/MediaInfoEdit.java:34-86]().

Key functions and classes involved in media handling:
- `MediaInfoEdit`: Represents candidate edits on MediaInfo entities, wrapping file paths, filenames, wikitext overrides, and statement updates [extensions/wikibase/src/org/openrefine/wikibase/updates/MediaInfoEdit.java:40-86]().
- `MediaFileUtils`: Handles binary file stream transfers and multipart media upload responses to the MediaWiki API [extensions/wikibase/src/org/openrefine/wikibase/editing/MediaFileUtils.java]().

Sources: extensions/wikibase/src/org/openrefine/wikibase/updates/MediaInfoEdit.java, extensions/wikibase/src/org/openrefine/wikibase/editing/MediaFileUtils.java

---

## QuickStatements Export

In addition to direct API uploads, the Wikibase extension supports exporting project schemas into the QuickStatements batch format (TSV syntax) or native JSON schema representations [extensions/wikibase/module/scripts/menu-bar-extension.js:30-78]().

The export action is triggered via the extension menu (`WikibaseExporterMenuBar.exportTo`), sending project engine configurations and export format selectors to the backend export framework [extensions/wikibase/module/scripts/menu-bar-extension.js:32-65]().

Sources: extensions/wikibase/module/scripts/menu-bar-extension.js, extensions/wikibase/module/langs/translation-en.json

---

## Wikibase Manifests

To support arbitrary Wikibase instances beyond Wikidata, the extension relies on a JSON manifest system. Manifests specify endpoint URLs, MediaWiki API paths, reconciliation service bindings, and supported entity types. Users can discover manifests or add custom instances via `WikibaseDialog` and `FetchManifestCommand` [extensions/wikibase/module/scripts/menu-bar-extension.js:83-141]().

Sources: extensions/wikibase/module/scripts/wikibase-manager.js, extensions/wikibase/src/org/openrefine/wikibase/commands/FetchManifestCommand.java

---

# Page: Database Extension

# Database Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/database/module/langs/translation-es.json](extensions/database/module/langs/translation-es.json)
- [extensions/database/module/langs/translation-fa.json](extensions/database/module/langs/translation-fa.json)
- [extensions/database/module/langs/translation-uk.json](extensions/database/module/langs/translation-uk.json)
- [extensions/database/src/com/google/refine/extension/database/DBQueryResultImportReader.java](extensions/database/src/com/google/refine/extension/database/DBQueryResultImportReader.java)
- [extensions/database/src/com/google/refine/extension/database/DBQueryResultPreviewReader.java](extensions/database/src/com/google/refine/extension/database/DBQueryResultPreviewReader.java)
- [extensions/database/src/com/google/refine/extension/database/DatabaseImportController.java](extensions/database/src/com/google/refine/extension/database/DatabaseImportController.java)
- [extensions/database/src/com/google/refine/extension/database/DatabaseModuleImpl.java](extensions/database/src/com/google/refine/extension/database/DatabaseModuleImpl.java)
- [extensions/database/src/com/google/refine/extension/database/DatabaseService.java](extensions/database/src/com/google/refine/extension/database/DatabaseService.java)
- [extensions/database/src/com/google/refine/extension/database/DatabaseServiceException.java](extensions/database/src/com/google/refine/extension/database/DatabaseServiceException.java)
- [extensions/database/src/com/google/refine/extension/database/DatabaseUtils.java](extensions/database/src/com/google/refine/extension/database/DatabaseUtils.java)
- [extensions/database/src/com/google/refine/extension/database/cmd/ConnectCommand.java](extensions/database/src/com/google/refine/extension/database/cmd/ConnectCommand.java)
- [extensions/database/src/com/google/refine/extension/database/cmd/DatabaseCommand.java](extensions/database/src/com/google/refine/extension/database/cmd/DatabaseCommand.java)
- [extensions/database/src/com/google/refine/extension/database/cmd/ExecuteQueryCommand.java](extensions/database/src/com/google/refine/extension/database/cmd/ExecuteQueryCommand.java)
- [extensions/database/src/com/google/refine/extension/database/cmd/SavedConnectionCommand.java](extensions/database/src/com/google/refine/extension/database/cmd/SavedConnectionCommand.java)
- [extensions/database/src/com/google/refine/extension/database/cmd/TestConnectCommand.java](extensions/database/src/com/google/refine/extension/database/cmd/TestConnectCommand.java)
- [extensions/database/src/com/google/refine/extension/database/cmd/TestQueryCommand.java](extensions/database/src/com/google/refine/extension/database/cmd/TestQueryCommand.java)
- [extensions/database/src/com/google/refine/extension/database/mariadb/MariaDBConnectionManager.java](extensions/database/src/com/google/refine/extension/database/mariadb/MariaDBConnectionManager.java)
- [extensions/database/src/com/google/refine/extension/database/mariadb/MariaDBDatabaseService.java](extensions/database/src/com/google/refine/extension/database/mariadb/MariaDBDatabaseService.java)
- [extensions/database/src/com/google/refine/extension/database/mysql/MySQLConnectionManager.java](extensions/database/src/com/google/refine/extension/database/mysql/MySQLConnectionManager.java)
- [extensions/database/src/com/google/refine/extension/database/mysql/MySQLDatabaseService.java](extensions/database/src/com/google/refine/extension/database/mysql/MySQLDatabaseService.java)
- [extensions/database/src/com/google/refine/extension/database/pgsql/PgSQLConnectionManager.java](extensions/database/src/com/google/refine/extension/database/pgsql/PgSQLConnectionManager.java)
- [extensions/database/src/com/google/refine/extension/database/pgsql/PgSQLDatabaseService.java](extensions/database/src/com/google/refine/extension/database/pgsql/PgSQLDatabaseService.java)
- [extensions/database/src/com/google/refine/extension/database/sqlite/SQLiteConnectionManager.java](extensions/database/src/com/google/refine/extension/database/sqlite/SQLiteConnectionManager.java)
- [extensions/database/src/com/google/refine/extension/database/sqlite/SQLiteDatabaseService.java](extensions/database/src/com/google/refine/extension/database/sqlite/SQLiteDatabaseService.java)
- [extensions/database/tests/src/com/google/refine/extension/database/DBExtensionTests.java](extensions/database/tests/src/com/google/refine/extension/database/DBExtensionTests.java)
- [extensions/database/tests/src/com/google/refine/extension/database/DBQueryResultImportReaderTest.java](extensions/database/tests/src/com/google/refine/extension/database/DBQueryResultImportReaderTest.java)
- [extensions/database/tests/src/com/google/refine/extension/database/DatabaseImportControllerTest.java](extensions/database/tests/src/com/google/refine/extension/database/DatabaseImportControllerTest.java)
- [extensions/database/tests/src/com/google/refine/extension/database/DatabaseModuleImplTest.java](extensions/database/tests/src/com/google/refine/extension/database/DatabaseModuleImplTest.java)
- [extensions/database/tests/src/com/google/refine/extension/database/DatabaseServiceTest.java](extensions/database/tests/src/com/google/refine/extension/database/DatabaseServiceTest.java)
- [extensions/database/tests/src/com/google/refine/extension/database/cmd/ConnectCommandTest.java](extensions/database/tests/src/com/google/refine/extension/database/cmd/ConnectCommandTest.java)
- [extensions/database/tests/src/com/google/refine/extension/database/cmd/ExecuteQueryCommandTest.java](extensions/database/tests/src/com/google/refine/extension/database/cmd/ExecuteQueryCommandTest.java)
- [extensions/database/tests/src/com/google/refine/extension/database/cmd/SavedConnectionCommandTest.java](extensions/database/tests/src/com/google/refine/extension/database/cmd/SavedConnectionCommandTest.java)
- [extensions/database/tests/src/com/google/refine/extension/database/cmd/TestConnectCommandTest.java](extensions/database/tests/src/com/google/refine/extension/database/cmd/TestConnectCommandTest.java)
- [extensions/database/tests/src/com/google/refine/extension/database/cmd/TestQueryCommandTest.java](extensions/database/tests/src/com/google/refine/extension/database/cmd/TestQueryCommandTest.java)
- [extensions/database/tests/src/com/google/refine/extension/database/mariadb/MariaDBConnectionManagerTest.java](extensions/database/tests/src/com/google/refine/extension/database/mariadb/MariaDBConnectionManagerTest.java)
- [extensions/database/tests/src/com/google/refine/extension/database/mariadb/MariaDBDatabaseServiceTest.java](extensions/database/tests/src/com/google/refine/extension/database/mariadb/MariaDBDatabaseServiceTest.java)
- [extensions/database/tests/src/com/google/refine/extension/database/mysql/MySQLConnectionManagerTest.java](extensions/database/tests/src/com/google/refine/extension/database/mysql/MySQLConnectionManagerTest.java)
- [extensions/database/tests/src/com/google/refine/extension/database/mysql/MySQLDatabaseServiceTest.java](extensions/database/tests/src/com/google/refine/extension/database/mysql/MySQLDatabaseServiceTest.java)
- [extensions/database/tests/src/com/google/refine/extension/database/pgsql/PgSQLConnectionManagerTest.java](extensions/database/tests/src/com/google/refine/extension/database/pgsql/PgSQLConnectionManagerTest.java)
- [extensions/database/tests/src/com/google/refine/extension/database/pgsql/PgSQLDatabaseServiceTest.java](extensions/database/tests/src/com/google/refine/extension/database/pgsql/PgSQLDatabaseServiceTest.java)
- [extensions/database/tests/src/com/google/refine/extension/database/sqlite/SQLiteConnectionManagerTest.java](extensions/database/tests/src/com/google/refine/extension/database/sqlite/SQLiteConnectionManagerTest.java)
- [extensions/database/tests/src/com/google/refine/extension/database/sqlite/SQLiteDatabaseServiceTest.java](extensions/database/tests/src/com/google/refine/extension/database/sqlite/SQLiteDatabaseServiceTest.java)
- [main/resources/com/google/refine/operations/OperationDescription_fa.properties](main/resources/com/google/refine/operations/OperationDescription_fa.properties)
- [main/resources/com/google/refine/operations/OperationHistoryEntry_fa.properties](main/resources/com/google/refine/operations/OperationHistoryEntry_fa.properties)
- [main/webapp/modules/core/langs/translation-uk.json](main/webapp/modules/core/langs/translation-uk.json)

</details>



## 1. Overview and Scope

The Database Extension (`extensions/database/`) enables OpenRefine to connect directly to relational database management systems (RDBMS) for data import and querying. It implements the Butterfly module architecture via `DatabaseModuleImpl` [extensions/database/src/com/google/refine/extension/database/DatabaseModuleImpl.java:43](), integrates into OpenRefine's importing pipeline using `DatabaseImportController` [extensions/database/src/com/google/refine/extension/database/DatabaseImportController.java:61](), and provides dedicated database services and connection managers for MySQL, MariaDB, PostgreSQL, and SQLite.

Sources: [extensions/database/src/com/google/refine/extension/database/DatabaseModuleImpl.java:43-160](), [extensions/database/src/com/google/refine/extension/database/DatabaseImportController.java:61-111]()

---

## 2. Supported Database Systems and Services

The extension abstracts database operations through the `DatabaseService` base class, with specialized service implementations and connection managers for each supported RDBMS:

| Database System | Service Class | Connection Manager Class | Default Driver |
|-----------------|---------------|--------------------------|----------------|
| **MySQL** | `MySQLDatabaseService` [extensions/database/src/com/google/refine/extension/database/mysql/MySQLDatabaseService.java:51]() | `MySQLConnectionManager` | `com.mysql.cj.jdbc.Driver` |
| **MariaDB** | `MariaDBDatabaseService` [extensions/database/src/com/google/refine/extension/database/mariadb/MariaDBDatabaseService.java:52]() | `MariaDBConnectionManager` | `org.mariadb.jdbc.Driver` |
| **SQLite** | `SQLiteDatabaseService` [extensions/database/src/com/google/refine/extension/database/sqlite/SQLiteDatabaseService.java:52]() | `SQLiteConnectionManager` | `org.sqlite.JDBC` |
| **PostgreSQL** | `PgSQLDatabaseService` | `PgSQLConnectionManager` | `org.postgresql.Driver` |

Each service class registers its SQL driver during static initialization (e.g., `SQLType.registerSQLDriver(...)`), connects using configured `DatabaseConfiguration` objects, and executes queries to retrieve `DatabaseInfo` containing metadata, `DatabaseColumn` definitions, and `DatabaseRow` values.

### Class Architecture: Code Entity Space

```mermaid
graph TD
    subgraph "com.google.refine.extension.database"
        DBService["DatabaseService"]
        DBConfig["DatabaseConfiguration"]
        DBUtils["DatabaseUtils"]
        DBModule["DatabaseModuleImpl"]
    end

    subgraph "com.google.refine.extension.database.mysql"
        MySQLSvc["MySQLDatabaseService"]
        MySQLMgr["MySQLConnectionManager"]
    end

    subgraph "com.google.refine.extension.database.mariadb"
        MariaSvc["MariaDBDatabaseService"]
        MariaMgr["MariaDBConnectionManager"]
    end

    subgraph "com.google.refine.extension.database.sqlite"
        SQLiteSvc["SQLiteDatabaseService"]
        SQLiteMgr["SQLiteConnectionManager"]
    end

    subgraph "com.google.refine.extension.database.pgsql"
        PgSvc["PgSQLDatabaseService"]
        PgMgr["PgSQLConnectionManager"]
    end

    MySQLSvc -- "extends" --> DBService
    MariaSvc -- "extends" --> DBService
    SQLiteSvc -- "extends" --> DBService
    PgSvc -- "extends" --> DBService

    MySQLSvc --> MySQLMgr
    MariaSvc --> MariaMgr
    SQLiteSvc --> SQLiteMgr
    PgSvc --> PgMgr

    MySQLMgr --> DBConfig
    MariaMgr --> DBConfig
    SQLiteMgr --> DBConfig
    PgMgr --> DBConfig

    DBModule --> DBUtils
```

Sources: [extensions/database/src/com/google/refine/extension/database/DatabaseModuleImpl.java:43-160](), [extensions/database/src/com/google/refine/extension/database/mysql/MySQLDatabaseService.java:51-73](), [extensions/database/src/com/google/refine/extension/database/mariadb/MariaDBDatabaseService.java:52-73](), [extensions/database/src/com/google/refine/extension/database/sqlite/SQLiteDatabaseService.java:52-74]()

---

## 3. Connection Management and Saved Connections

Database connection configurations (`DatabaseConfiguration`) can be persistently stored, retrieved, and managed via `SavedConnectionCommand` and helper utilities in `DatabaseUtils`.

### Saved Connection Persistence Flow

```mermaid
sequenceDiagram
    participant Client as "HTTP Client / UI"
    participant Cmd as "SavedConnectionCommand"
    participant Utils as "DatabaseUtils"
    participant Storage as ".saved-db-connections.json"

    Client->>Cmd: POST / GET / DELETE connection
    Cmd->>Utils: getSavedConnection(connectionName) / addToSavedConnections()
    Utils->>Storage: Read/Write SavedConnectionContainer
    Storage-->>Utils: JSON Data
    Utils->>Utils: Encrypt/Decrypt Passwords (SimpleTextEncryptor)
    Utils-->>Cmd: DatabaseConfiguration list / object
    Cmd-->>Client: JSON Response (savedConnections)
```

- **Encryption**: Passwords are secured using `SimpleTextEncryptor` (`DatabaseUtils.encrypt()` / `DatabaseUtils.decrypt()`) [extensions/database/src/com/google/refine/extension/database/DatabaseUtils.java:56-144]().
- **Storage Location**: Saved connection metadata is serialized into `.saved-db-connections.json` within the workspace database extension directory (`dbextension/`) [extensions/database/src/com/google/refine/extension/database/DatabaseUtils.java:52-54]().

Sources: [extensions/database/src/com/google/refine/extension/database/cmd/SavedConnectionCommand.java:51-158](), [extensions/database/src/com/google/refine/extension/database/DatabaseUtils.java:48-173]()

---

## 4. Import Pipeline and `DatabaseImportController`

Data import from relational databases is orchestrated by `DatabaseImportController`, which implements OpenRefine's `ImportingController` interface [extensions/database/src/com/google/refine/extension/database/DatabaseImportController.java:61]().

### Importing Lifecycle

```mermaid
sequenceDiagram
    participant UI as "Import UI"
    participant Controller as "DatabaseImportController"
    participant Job as "ImportingJob"
    participant Service as "DatabaseService"
    participant DB as "RDBMS"

    UI->>Controller: doPost(subCommand=initialize-parser-ui)
    Controller-->>UI: Return default parsing options (skipDataLines, storeBlankRows)
    
    UI->>Controller: doPost(subCommand=parse-preview)
    Controller->>Service: executeQuery(dbConfig, query)
    Service->>DB: Run SQL Query
    DB-->>Service: ResultSet
    Service-->>Controller: DatabaseInfo (Columns & Rows)
    Controller-->>UI: JSON Preview Data
    
    UI->>Controller: doPost(subCommand=create-project)
    Controller->>Job: Finalize import and build project
    Job-->>UI: Project created successfully
```

### Key Sub-commands in `DatabaseImportController`
- `initialize-parser-ui`: Sets up default parsing configurations such as `skipDataLines`, `storeBlankRows`, and `storeBlankCellsAsNulls` [extensions/database/src/com/google/refine/extension/database/DatabaseImportController.java:134-155]().
- `parse-preview`: Connects to the target database via `DatabaseService.executeQuery()`, fetching schema and initial row previews.
- `create-project`: Converts the resulting database rows into an OpenRefine project workspace.

Sources: [extensions/database/src/com/google/refine/extension/database/DatabaseImportController.java:61-174]()

---

## 5. Command API and Database Commands

The extension exposes several HTTP endpoints under `/command/database/` handled by subclasses of `DatabaseCommand`:

- `SavedConnectionCommand` [extensions/database/src/com/google/refine/extension/database/cmd/SavedConnectionCommand.java:51](): Manages CRUD operations for saved database connection profiles.
- `ExecuteQueryCommand` [extensions/database/src/com/google/refine/extension/database/cmd/ExecuteQueryCommand.java:56](): *(Deprecated since 3.10)* Executes ad-hoc SQL queries against registered database connections.
- `ConnectCommand`, `TestConnectCommand`, `TestQueryCommand`: Validate database connection parameters and test query syntax prior to importing.

Sources: [extensions/database/src/com/google/refine/extension/database/cmd/SavedConnectionCommand.java:51-113](), [extensions/database/src/com/google/refine/extension/database/cmd/ExecuteQueryCommand.java:52-120]()

---

# Page: Other Extensions

# Other Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions/database/src/com/google/refine/extension/database/DatabaseConfiguration.java](extensions/database/src/com/google/refine/extension/database/DatabaseConfiguration.java)
- [extensions/database/tests/src/com/google/refine/extension/database/DatabaseConfigurationTest.java](extensions/database/tests/src/com/google/refine/extension/database/DatabaseConfigurationTest.java)
- [extensions/jython/src/com/google/refine/jython/JythonEvaluable.java](extensions/jython/src/com/google/refine/jython/JythonEvaluable.java)
- [extensions/jython/tests/src/com/google/refine/jython/JythonEvaluableTest.java](extensions/jython/tests/src/com/google/refine/jython/JythonEvaluableTest.java)
- [extensions/pc-axis/module/scripts/pc-axis-parser-ui.js](extensions/pc-axis/module/scripts/pc-axis-parser-ui.js)
- [main/src/com/google/refine/commands/expr/PreviewExpressionCommand.java](main/src/com/google/refine/commands/expr/PreviewExpressionCommand.java)
- [main/tests/server/src/com/google/refine/commands/expr/PreviewExpressionCommandTests.java](main/tests/server/src/com/google/refine/commands/expr/PreviewExpressionCommandTests.java)
- [main/webapp/modules/core/scripts/index/create-project-progress-panel.html](main/webapp/modules/core/scripts/index/create-project-progress-panel.html)
- [main/webapp/modules/core/scripts/index/create-project-ui.js](main/webapp/modules/core/scripts/index/create-project-ui.js)
- [main/webapp/modules/core/scripts/index/parser-interfaces/excel-parser-ui.js](main/webapp/modules/core/scripts/index/parser-interfaces/excel-parser-ui.js)
- [main/webapp/modules/core/scripts/index/parser-interfaces/fixed-width-parser-ui.js](main/webapp/modules/core/scripts/index/parser-interfaces/fixed-width-parser-ui.js)
- [main/webapp/modules/core/scripts/index/parser-interfaces/json-parser-ui.js](main/webapp/modules/core/scripts/index/parser-interfaces/json-parser-ui.js)
- [main/webapp/modules/core/scripts/index/parser-interfaces/line-based-parser-ui.js](main/webapp/modules/core/scripts/index/parser-interfaces/line-based-parser-ui.js)
- [main/webapp/modules/core/scripts/index/parser-interfaces/rdf-triples-parser-ui.js](main/webapp/modules/core/scripts/index/parser-interfaces/rdf-triples-parser-ui.js)
- [main/webapp/modules/core/scripts/index/parser-interfaces/separator-based-parser-ui.js](main/webapp/modules/core/scripts/index/parser-interfaces/separator-based-parser-ui.js)
- [main/webapp/modules/core/scripts/index/parser-interfaces/xml-parser-ui.js](main/webapp/modules/core/scripts/index/parser-interfaces/xml-parser-ui.js)

</details>



## Purpose and Scope

OpenRefine includes several bundled extensions that provide specialized functionality beyond the core data wrangling engine. These extensions add support for alternative scripting languages (Jython/Python), specific data format importers (PC-Axis), and relational database connectivity. 

This page documents the architecture, key classes, and implementation details of these bundled extensions:
- **Jython Extension** (`extensions/jython`)
- **PC-Axis Importer Extension** (`extensions/pc-axis`)
- **Database Extension** (`extensions/database`)

---

## Jython/Python Extension (`extensions/jython`)

The Jython extension embeds a Python interpreter within OpenRefine, enabling users to write cell transformations, custom clustering distance metrics, and expressions using Python syntax instead of GREL (Google Refine Expression Language).

### Architecture and Evaluation Flow

The extension implements the core `Evaluable` interface through `JythonEvaluable`, which compiles and executes Python source snippets inside a shared `PythonInterpreter` instance.

```mermaid
graph TD
    subgraph "Core Expression System"
        MetaParser["MetaParser / UI"] -->|Parses expression| JythonEval["JythonEvaluable"]
    end

    subgraph "Jython Extension Layer"
        JythonEval -->|Initializes python.path| PyInit["PythonInterpreter.initialize()"]
        JythonEval -->|Wraps into function| PyFunc["__temp_XYZ__(value, cell, cells, row, rowIndex, value1, value2)"]
        PyFunc -->|Executes via Jython| Engine["PythonInterpreter"]
        Engine -->|Unwraps results| Unrap["Java Objects / EvalError"]
    end

    Sources: [extensions/jython/src/com/google/refine/jython/JythonEvaluable.java:64-165]()
```

### Key Classes and Methods

- **`com.google.refine.jython.JythonEvaluable`**: Defined in `extensions/jython/src/com/google/refine/jython/JythonEvaluable.java` [extensions/jython/src/com/google/refine/jython/JythonEvaluable.java:34-64](). It acts as the bridge between OpenRefine's expression binding framework and the Jython runtime.
  - **Static Initialization**: Locates the Jython lib path (`webapp/WEB-INF/lib/jython` or `main/webapp/WEB-INF/lib/jython`) and initializes the Python path properties [extensions/jython/src/com/google/refine/jython/JythonEvaluable.java:95-112]().
  - **Constructor**: Dynamically wraps user-provided script lines into a Python function [extensions/jython/src/com/google/refine/jython/JythonEvaluable.java:119-143]():
    ```python
    def __temp_XYZ__(value, cell, cells, row, rowIndex, value1, value2):
      # user lines
    ```
  - **`evaluate(Properties bindings)`**: Binds execution context variables (`value`, `cell`, `cells`, `row`, `rowIndex`, `value1`, `value2`), invokes the temporary `PyFunction`, and unwraps the resulting `PyObject` back into Java types [extensions/jython/src/com/google/refine/jython/JythonEvaluable.java:146-165]().

Sources: [extensions/jython/src/com/google/refine/jython/JythonEvaluable.java:34-176]()

---

## PC-Axis Importer Extension (`extensions/pc-axis`)

The PC-Axis extension provides parsing support for `.px` files, a statistical data format commonly used by national statistical institutes in Nordic countries and elsewhere.

### Client-Side Parser UI

The user interface for configuring PC-Axis imports is implemented as a parser UI plugin that hooks into OpenRefine's importing controller architecture.

```mermaid
graph TD
    subgraph "Importing Pipeline"
        ImportController["DefaultImportingController"] -->|Selects format| PCAxisUI["Refine.PCAxisParserUI"]
    end

    subgraph "PC-Axis UI Component"
        PCAxisUI -->|_initialize| RenderHTML["Load pc-axis-parser-ui.html"]
        PCAxisUI -->|getOptions| CollectOpts["Collect encoding, limit, skipDataLines"]
        PCAxisUI -->|_updatePreview| PreviewCall["updateFormatAndOptions() & getPreviewData()"]
        PreviewCall -->|Renders| PreviewTable["Refine.PreviewTable"]
    end

    Sources: [extensions/pc-axis/module/scripts/pc-axis-parser-ui.js:36-173]()
```

### Key JavaScript Controller

- **`Refine.PCAxisParserUI`**: Defined in `extensions/pc-axis/module/scripts/pc-axis-parser-ui.js` [extensions/pc-axis/module/scripts/pc-axis-parser-ui.js:36-53](). Manages parser configuration options such as character encoding, row limits, skipped header lines, and live data previews:
  - **`getOptions()`**: Gathers configuration parameters from DOM input bindings [extensions/pc-axis/module/scripts/pc-axis-parser-ui.js:66-99]().
  - **`_updatePreview()`**: Communicates with the server importing controller to refresh tabular previews [extensions/pc-axis/module/scripts/pc-axis-parser-ui.js:159-173]().

Sources: [extensions/pc-axis/module/scripts/pc-axis-parser-ui.js:36-173]()

---

## Database Extension (`extensions/database`)

The Database extension enables OpenRefine to connect directly to external relational database management systems (MySQL, MariaDB, PostgreSQL, SQLite) via JDBC, allowing users to import table data or execute SQL queries.

### Configuration Management

Connection profiles are managed through configuration beans that abstract database-specific connection parameters and construct JDBC URIs.

```mermaid
graph TD
    subgraph "Database Extension"
        Config["DatabaseConfiguration"] -->|Stores properties| Props["host, port, user, password, name, schema, useSSL"]
        Config -->|toURI()| JDBCUri["JDBC URI: jdbc:mysql://host:port/database"]
    end

    subgraph "Relational Databases"
        JDBCUri --> MySQL["MySQL / MariaDB"]
        JDBCUri --> Postgres["PostgreSQL"]
        JDBCUri --> SQLite["SQLite"]
    end

    Sources: [extensions/database/src/com/google/refine/extension/database/DatabaseConfiguration.java:35-147]()
```

### Key Classes

- **`com.google.refine.extension.database.DatabaseConfiguration`**: Defined in `extensions/database/src/com/google/refine/extension/database/DatabaseConfiguration.java` [extensions/database/src/com/google/refine/extension/database/DatabaseConfiguration.java:35-48]().
  - Validates and stores database connection settings [extensions/database/src/com/google/refine/extension/database/DatabaseConfiguration.java:49-126]().
  - **`setDatabaseHost(String)`**: Validates host strings to prevent injection or invalid JDBC URL formatting (forbids parentheses or assignment characters) [extensions/database/src/com/google/refine/extension/database/DatabaseConfiguration.java:69-78]().
  - **`toURI()`**: Generates a standard `URI` object representing the JDBC connection string [extensions/database/src/com/google/refine/extension/database/DatabaseConfiguration.java:136-147]().

Sources: [extensions/database/src/com/google/refine/extension/database/DatabaseConfiguration.java:35-147]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/pom.xml](benchmark/pom.xml)
- [extensions/database/pom.xml](extensions/database/pom.xml)
- [extensions/jython/pom.xml](extensions/jython/pom.xml)
- [extensions/pc-axis/pom.xml](extensions/pc-axis/pom.xml)
- [extensions/pom.xml](extensions/pom.xml)
- [main/pom.xml](main/pom.xml)
- [main/src/com/google/refine/commands/workspace/GetAllProjectMetadataCommand.java](main/src/com/google/refine/commands/workspace/GetAllProjectMetadataCommand.java)
- [main/webapp/modules/core/MOD-INF/controller.js](main/webapp/modules/core/MOD-INF/controller.js)
- [main/webapp/modules/core/langs/translation-ceb.json](main/webapp/modules/core/langs/translation-ceb.json)
- [main/webapp/modules/core/langs/translation-de.json](main/webapp/modules/core/langs/translation-de.json)
- [main/webapp/modules/core/langs/translation-en.json](main/webapp/modules/core/langs/translation-en.json)
- [main/webapp/modules/core/langs/translation-es.json](main/webapp/modules/core/langs/translation-es.json)
- [main/webapp/modules/core/langs/translation-fil.json](main/webapp/modules/core/langs/translation-fil.json)
- [main/webapp/modules/core/langs/translation-fr.json](main/webapp/modules/core/langs/translation-fr.json)
- [main/webapp/modules/core/langs/translation-he.json](main/webapp/modules/core/langs/translation-he.json)
- [main/webapp/modules/core/langs/translation-hu.json](main/webapp/modules/core/langs/translation-hu.json)
- [main/webapp/modules/core/langs/translation-it.json](main/webapp/modules/core/langs/translation-it.json)
- [main/webapp/modules/core/langs/translation-pt_BR.json](main/webapp/modules/core/langs/translation-pt_BR.json)
- [main/webapp/modules/core/langs/translation-ru.json](main/webapp/modules/core/langs/translation-ru.json)
- [main/webapp/modules/core/langs/translation-tl.json](main/webapp/modules/core/langs/translation-tl.json)
- [main/webapp/modules/core/langs/translation-zh.json](main/webapp/modules/core/langs/translation-zh.json)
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
- [server/pom.xml](server/pom.xml)

</details>



## Purpose and Scope

This glossary defines the codebase-specific terms, architectural jargon, and abbreviations used throughout the OpenRefine project. It bridges high-level domain concepts (such as data wrangling, reconciliation, and faceting) with their concrete Java classes, JavaScript components, module structures, and HTTP command endpoints.

---

## Architecture & Infrastructure Terminology

### Butterfly
**Butterfly** is the custom modular web application framework embedded within OpenRefine. It manages class loading, request dispatching, template rendering via Apache Velocity, and module lifecycle events across the core library and extensions.
- Sources: `server/pom.xml:189-192`

### MOD-INF
**MOD-INF** is the mandatory configuration and resource directory structure located at the root of every OpenRefine module and extension (e.g., `modules/core/MOD-INF/` or `extensions/database/module/MOD-INF/`). It typically contains `module.properties`, `controller.js`, and static assets or libraries.
- Sources: `extensions/database/pom.xml:53-56`, `main/webapp/modules/core/MOD-INF/controller.js:1-51`

### Process & ProcessManager
A **Process** represents a long-running, asynchronous background task (such as bulk data transformation, clustering computation, or importing) managed by the server's `ProcessManager`. Processes can be inspected or cancelled via dedicated history endpoints.
- Sources: `main/webapp/modules/core/MOD-INF/controller.js:81-90`

```mermaid
graph TD
    subcode["Natural Language Space to Code Entity Space"]
        Butterfly["Butterfly Framework"] --> JettyServer["org.eclipse.jetty.server.Server"]
        ModInf["MOD-INF Directory"] --> ControllerJs["controller.js & module.properties"]
        Process["Background Process"] --> ProcessManager["com.google.refine.history.ProcessManager"]
    end
```
*Sources: `server/pom.xml:165-192`, `main/webapp/modules/core/MOD-INF/controller.js:81-90`*

---

## Data Processing & Expression Languages

### GREL (Google Refine Expression Language)
**GREL** is OpenRefine's native expression language used in text transforms, custom facets, and cross-column computations. It includes a parser, built-in string/array/math functions, and a function registry defined in the `grel` module.
- Sources: `pom.xml:61-61`, `main/pom.xml:193-195`

### Engine & Facet
The **Engine** (`Engine` and `EngineConfig`) is the server-side browsing and filtering subsystem that evaluates multi-dimensional query parameters against a project's rows and records. A **Facet** is a specific filter view (such as text search, numerical range, list selection, or scatterplot) implemented on top of the Engine framework.
- Sources: `main/webapp/modules/core/MOD-INF/controller.js:85-92`, `main/webapp/modules/core/scripts/project/browsing-engine.js:1-30`

### Recipe
A **Recipe** is a serialized JSON sequence of `Operation` objects representing all data transformation steps applied to a project. Recipes can be exported, shared, or re-applied to new projects via the `ApplyOperationsCommand`.
- Sources: `main/webapp/modules/core/MOD-INF/controller.js:88-88`

```mermaid
graph TD
    subcode2["Natural Language Space to Code Entity Space"]
        Grel["GREL Engine"] --> GrelModule["org.openrefine.grel package"]
        EngineFacet["Browsing Engine & Facets"] --> ComputeFacets["com.google.refine.commands.browsing.ComputeFacetsCommand"]
        Recipe["Transformation Recipe"] --> ApplyOps["com.google.refine.commands.history.ApplyOperationsCommand"]
    end
```
*Sources: `pom.xml:60-61`, `main/webapp/modules/core/MOD-INF/controller.js:88-92`*

---

## Clustering, Reconciliation & Quality Assurance

### Keyer
A **Keyer** is a binning algorithm component (such as fingerprint, n-gram, or phonetic keyers like Metaphone3) that transforms cell values into normalized keys to group typos and textual variations together during clustering.
- Sources: `main/webapp/modules/core/MOD-INF/controller.js:93-94`, `main/main/java/com/google/refine/clustering/binning/Metaphone3.java:1-30`

### kNN (k-Nearest Neighbors)
**kNN** refers to the distance-based clustering algorithms (powered by the `vicino` library) that measure string similarity (e.g., Levenshtein distance or Jaccard distance) to cluster records without relying strictly on binning keys.
- Sources: `pom.xml:103-103`, `benchmark/pom.xml:52-54`

### Recon (Reconciliation)
**Recon** is the entity-matching subsystem (`StandardReconConfig`, reconciliation services) that links cell values to external semantic data registries (such as Wikidata or custom SPARQL endpoints), assigning unique entity IDs, scores, and judgment states.
- Sources: `main/webapp/modules/core/MOD-INF/controller.js:53-110`

### Scrutinizer
A **Scrutinizer** is a specialized data quality assurance rule validator used primarily in the Wikibase extension. Scrutinizers inspect proposed statement edits and schema alignments against known constraints before batch editing or uploading data.
- Sources: `extensions/pom.xml:1-20`
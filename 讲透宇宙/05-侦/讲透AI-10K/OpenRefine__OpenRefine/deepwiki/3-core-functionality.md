<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRefine/OpenRefine · page 3 Core Functionality · fetched 2026-11-19 -->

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


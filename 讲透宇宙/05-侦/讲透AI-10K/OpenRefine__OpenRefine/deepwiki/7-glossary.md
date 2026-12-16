<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRefine/OpenRefine · page 7 Glossary · fetched 2026-11-19 -->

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
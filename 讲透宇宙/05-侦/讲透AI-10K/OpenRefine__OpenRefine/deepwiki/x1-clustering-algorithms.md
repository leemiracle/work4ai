<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRefine/OpenRefine · extra page Clustering Algorithms · fetched 2026-11-19 -->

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


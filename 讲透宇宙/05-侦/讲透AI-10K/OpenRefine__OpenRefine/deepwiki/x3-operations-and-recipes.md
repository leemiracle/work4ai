<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRefine/OpenRefine · extra page Operations and Recipes · fetched 2026-11-19 -->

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


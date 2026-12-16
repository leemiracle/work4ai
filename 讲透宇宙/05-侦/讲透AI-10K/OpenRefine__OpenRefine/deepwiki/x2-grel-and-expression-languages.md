<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRefine/OpenRefine · extra page GREL and Expression Languages · fetched 2026-11-19 -->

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


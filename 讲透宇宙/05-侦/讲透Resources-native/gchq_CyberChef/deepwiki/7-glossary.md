<!-- source: DeepWiki mcp.deepwiki.com · repo gchq/CyberChef · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Gruntfile.js](Gruntfile.js)
- [babel.config.js](babel.config.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/core/Chef.mjs](src/core/Chef.mjs)
- [src/core/ChefWorker.js](src/core/ChefWorker.js)
- [src/core/Dish.mjs](src/core/Dish.mjs)
- [src/core/Ingredient.mjs](src/core/Ingredient.mjs)
- [src/core/Operation.mjs](src/core/Operation.mjs)
- [src/core/Recipe.mjs](src/core/Recipe.mjs)
- [src/core/Utils.mjs](src/core/Utils.mjs)
- [src/core/config/Categories.json](src/core/config/Categories.json)
- [src/core/config/scripts/generateConfig.mjs](src/core/config/scripts/generateConfig.mjs)
- [src/core/config/scripts/generateOpsIndex.mjs](src/core/config/scripts/generateOpsIndex.mjs)
- [src/core/config/scripts/newMinorVersion.mjs](src/core/config/scripts/newMinorVersion.mjs)
- [src/core/lib/Colossus.mjs](src/core/lib/Colossus.mjs)
- [src/core/lib/DateTime.mjs](src/core/lib/DateTime.mjs)
- [src/core/lib/FileSignatures.mjs](src/core/lib/FileSignatures.mjs)
- [src/core/lib/FileType.mjs](src/core/lib/FileType.mjs)
- [src/core/lib/Lorenz.mjs](src/core/lib/Lorenz.mjs)
- [src/core/lib/Magic.mjs](src/core/lib/Magic.mjs)
- [src/core/lib/Stream.mjs](src/core/lib/Stream.mjs)
- [src/core/lib/Typex.mjs](src/core/lib/Typex.mjs)
- [src/core/operations/CSVToJSON.mjs](src/core/operations/CSVToJSON.mjs)
- [src/core/operations/Colossus.mjs](src/core/operations/Colossus.mjs)
- [src/core/operations/DetectFileType.mjs](src/core/operations/DetectFileType.mjs)
- [src/core/operations/ExtractFiles.mjs](src/core/operations/ExtractFiles.mjs)
- [src/core/operations/GetTime.mjs](src/core/operations/GetTime.mjs)
- [src/core/operations/Lorenz.mjs](src/core/operations/Lorenz.mjs)
- [src/core/operations/Magic.mjs](src/core/operations/Magic.mjs)
- [src/core/operations/PlayMedia.mjs](src/core/operations/PlayMedia.mjs)
- [src/core/operations/ROT13BruteForce.mjs](src/core/operations/ROT13BruteForce.mjs)
- [src/core/operations/ROT47BruteForce.mjs](src/core/operations/ROT47BruteForce.mjs)
- [src/core/operations/RandomizeColourPalette.mjs](src/core/operations/RandomizeColourPalette.mjs)
- [src/core/operations/ScanForEmbeddedFiles.mjs](src/core/operations/ScanForEmbeddedFiles.mjs)
- [src/core/operations/ToHexdump.mjs](src/core/operations/ToHexdump.mjs)
- [src/core/operations/ToTable.mjs](src/core/operations/ToTable.mjs)
- [src/core/operations/Typex.mjs](src/core/operations/Typex.mjs)
- [src/core/operations/YARARules.mjs](src/core/operations/YARARules.mjs)
- [src/node/NodeDish.mjs](src/node/NodeDish.mjs)
- [src/node/NodeRecipe.mjs](src/node/NodeRecipe.mjs)
- [src/node/api.mjs](src/node/api.mjs)
- [src/node/apiUtils.mjs](src/node/apiUtils.mjs)
- [src/node/config/excludedOperations.mjs](src/node/config/excludedOperations.mjs)
- [src/node/config/scripts/generateNodeIndex.mjs](src/node/config/scripts/generateNodeIndex.mjs)
- [src/node/repl.mjs](src/node/repl.mjs)
- [src/node/wrapper.js](src/node/wrapper.js)
- [src/web/App.mjs](src/web/App.mjs)
- [src/web/HTMLCategory.mjs](src/web/HTMLCategory.mjs)
- [src/web/HTMLIngredient.mjs](src/web/HTMLIngredient.mjs)
- [src/web/HTMLOperation.mjs](src/web/HTMLOperation.mjs)
- [src/web/Manager.mjs](src/web/Manager.mjs)
- [src/web/html/index.html](src/web/html/index.html)
- [src/web/index.js](src/web/index.js)
- [src/web/stylesheets/components/_button.css](src/web/stylesheets/components/_button.css)
- [src/web/stylesheets/components/_list.css](src/web/stylesheets/components/_list.css)
- [src/web/stylesheets/components/_pane.css](src/web/stylesheets/components/_pane.css)
- [src/web/stylesheets/layout/_io.css](src/web/stylesheets/layout/_io.css)
- [src/web/stylesheets/utils/_general.css](src/web/stylesheets/utils/_general.css)
- [src/web/utils/copyOverride.mjs](src/web/utils/copyOverride.mjs)
- [src/web/utils/statusBar.mjs](src/web/utils/statusBar.mjs)
- [src/web/waiters/BindingsWaiter.mjs](src/web/waiters/BindingsWaiter.mjs)
- [src/web/waiters/ControlsWaiter.mjs](src/web/waiters/ControlsWaiter.mjs)
- [src/web/waiters/HighlighterWaiter.mjs](src/web/waiters/HighlighterWaiter.mjs)
- [src/web/waiters/InputWaiter.mjs](src/web/waiters/InputWaiter.mjs)
- [src/web/waiters/OperationsWaiter.mjs](src/web/waiters/OperationsWaiter.mjs)
- [src/web/waiters/OptionsWaiter.mjs](src/web/waiters/OptionsWaiter.mjs)
- [src/web/waiters/OutputWaiter.mjs](src/web/waiters/OutputWaiter.mjs)
- [src/web/waiters/RecipeWaiter.mjs](src/web/waiters/RecipeWaiter.mjs)
- [src/web/waiters/SeasonalWaiter.mjs](src/web/waiters/SeasonalWaiter.mjs)
- [src/web/waiters/TabWaiter.mjs](src/web/waiters/TabWaiter.mjs)
- [src/web/waiters/WorkerWaiter.mjs](src/web/waiters/WorkerWaiter.mjs)
- [src/web/workers/InputWorker.mjs](src/web/workers/InputWorker.mjs)
- [tests/node/consumers/cjs-consumer.js](tests/node/consumers/cjs-consumer.js)
- [tests/node/consumers/esm-consumer.mjs](tests/node/consumers/esm-consumer.mjs)
- [tests/node/tests/nodeApi.mjs](tests/node/tests/nodeApi.mjs)
- [tests/node/tests/operations.mjs](tests/node/tests/operations.mjs)
- [tests/operations/index.mjs](tests/operations/index.mjs)
- [tests/operations/tests/Lorenz.mjs](tests/operations/tests/Lorenz.mjs)
- [tests/operations/tests/YARA.mjs](tests/operations/tests/YARA.mjs)
- [webpack.config.js](webpack.config.js)

</details>



This glossary defines codebase-specific terms, architectural concepts, and jargon used within the CyberChef project. It is intended to help onboarding engineers navigate the relationships between domain concepts and their technical implementations.

## Core Domain Concepts

### Bake
The process of executing a **Recipe** on an **Input** to produce an **Output**. In the web application, this is managed by the `ChefWorker`.
*   **Web Implementation:** `App.bake()` [src/web/App.mjs:144-162]() calls `WorkerWaiter.bake()` [src/web/waiters/WorkerWaiter.mjs:156-161]().
*   **Node.js Implementation:** The `bake` function in the Node API [src/node/api.mjs:27-27]().

### Recipe
A sequence of **Operations** and their associated **Ingredients** (arguments).
*   **Class:** `Recipe` [src/core/Recipe.mjs:18-18]().
*   **Node.js Wrapper:** `NodeRecipe` [src/node/NodeRecipe.mjs:16-16]().
*   **UI Representation:** Managed by `RecipeWaiter` [src/web/waiters/RecipeWaiter.mjs:23-23]().

### Dish
The data container used to pass information between operations in a pipeline. It abstracts the underlying data format (e.g., ArrayBuffer, String, Number).
*   **Class:** `Dish` [src/core/Dish.mjs:20-20]().
*   **Node.js Implementation:** `NodeDish` [src/node/api.mjs:11-11]().

### Ingredient
A configuration parameter or argument for an **Operation**.
*   **Class:** `Ingredient` [src/core/Ingredient.mjs:13-13]().
*   **UI Component:** `HTMLIngredient` [src/web/HTMLIngredient.mjs:16-16]().

### Operation
A single discrete unit of data transformation (e.g., "Base64 Decode").
*   **Base Class:** `Operation` [src/core/Operation.mjs:17-17]().
*   **UI Component:** `HTMLOperation` [src/web/HTMLOperation.mjs:18-18]().

---

## Architectural Entities

### Waiter
A pattern used in the web application to handle event listeners and DOM interactions for specific functional areas. All waiters are managed by the `Manager` class.
*   **Manager:** `Manager` [src/web/Manager.mjs:26-26]().
*   **Key Waiters:**
    *   `InputWaiter`: Manages the input area and CodeMirror instance [src/web/waiters/InputWaiter.mjs:51-51]().
    *   `OutputWaiter`: Manages the output display and file downloads [src/web/waiters/OutputWaiter.mjs:30-30]().
    *   `RecipeWaiter`: Handles the recipe list and drag-and-drop [src/web/waiters/RecipeWaiter.mjs:23-23]().
    *   `WorkerWaiter`: Orchestrates communication with the `ChefWorker` [src/web/waiters/WorkerWaiter.mjs:26-26]().

### Worker
CyberChef uses Web Workers to keep the UI responsive during heavy processing.
*   **ChefWorker:** The main background thread for running recipes [src/core/ChefWorker.js:15-15]().
*   **InputWorker:** Handles loading large files into the input area [src/web/workers/InputWorker.mjs:15-15]().

### Natural Language to Code Entity Mapping

The following diagram bridges the gap between common UI/Domain terms and the specific classes or files that implement them.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Domain Concept"
        A["'Baking' a Recipe"]
        B["Input Data"]
        C["Operation Step"]
    end

    subgraph "Code Entity Space"
        A -->|Triggers| AW["WorkerWaiter.mjs"]
        AW -->|Sends Message| CW["ChefWorker.js"]
        CW -->|Executes| CH["Chef.mjs"]
        
        B -->|Managed by| IW["InputWaiter.mjs"]
        IW -->|Loads via| IWK["InputWorker.mjs"]
        
        C -->|Defined in| OP["Operation.mjs"]
        OP -->|Uses| DS["Dish.mjs"]
    end
```
*Sources: [src/web/waiters/WorkerWaiter.mjs:156-161](), [src/core/ChefWorker.js:15-15](), [src/core/Chef.mjs:18-18](), [src/web/waiters/InputWaiter.mjs:51-51](), [src/core/Operation.mjs:17-17]()*

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BOM** | Byte Order Mark. CyberChef often strips or handles these in text encoding. | [Gruntfile.js:21-21]() |
| **CJS / ESM** | CommonJS and ECMAScript Modules. CyberChef supports both for its Node API. | [Gruntfile.js:51-53]() |
| **EOL** | End of Line. Refers to `\n`, `\r\n`, etc. | [src/web/waiters/InputWaiter.mjs:65-65]() |
| **Magic** | The automated detection system for identifying data formats. | [src/core/lib/Magic.mjs:18-18]() |
| **Newop** | A scaffolding script for creating new operations. | [package.json:207-207]() |
| **Stale Indicator** | A UI element showing that the input has changed but the output hasn't been re-baked. | [src/web/App.mjs:184-184]() |

---

## Data Flow & Lifecycle

The lifecycle of a data transformation involves multiple workers and the `Chef` engine.

**Execution Lifecycle Diagram**
```mermaid
sequenceDiagram
    participant UI as "App / RecipeWaiter"
    participant WW as "WorkerWaiter"
    participant CW as "ChefWorker"
    participant C as "Chef"

    UI->>WW: bake()
    WW->>CW: postMessage("bake", recipeConfig)
    CW->>C: bake(input, recipe)
    loop For each Operation
        C->>C: execute(dish, operation)
        Note right of C: Dish data type pivots<br/>(e.g. String to ArrayBuffer)
    end
    C-->>CW: Result Dish
    CW-->>WW: postMessage("bakeComplete", result)
    WW->>UI: updateOutput(result)
```
*Sources: [src/web/App.mjs:144-162](), [src/web/waiters/WorkerWaiter.mjs:156-180](), [src/core/ChefWorker.js:45-70](), [src/core/Chef.mjs:57-90]()*

### Implementation Details:
1.  **Chef:** The `Chef` class is the actual engine that iterates through the recipe [src/core/Chef.mjs:18-18]().
2.  **Dish Pivot:** Operations can change the type of the `Dish`. For example, a "To Hex" operation might receive a `String` and return an `ArrayBuffer` [src/core/Dish.mjs:50-80]().
3.  **Stream:** Used for reading binary data sequentially within operations, especially for file analysis [src/core/lib/Stream.mjs:14-14]().

---

## Build & Test Terminology

*   **Config Generation:** The process of scanning the `src/core/operations` directory to build `OpModules.mjs` and other configuration files.
    *   **Script:** `generateConfig` [Gruntfile.js:26-26]().
*   **Test Register:** A centralized system for registering and running operation tests.
    *   **File:** `tests/operations/index.mjs` [tests/operations/index.mjs:17-17]().
*   **Nightwatch:** The framework used for end-to-end browser testing.
    *   **Command:** `npm run testui` [package.json:202-202]().

*Sources: [Gruntfile.js:19-50](), [package.json:195-212](), [tests/operations/index.mjs:1-20]()*
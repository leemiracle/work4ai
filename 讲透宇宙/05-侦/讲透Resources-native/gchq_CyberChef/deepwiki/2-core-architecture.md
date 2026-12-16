<!-- source: DeepWiki mcp.deepwiki.com · repo gchq/CyberChef · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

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
- [src/core/operations/GetTime.mjs](src/core/operations/GetTime.mjs)
- [src/core/operations/RandomizeColourPalette.mjs](src/core/operations/RandomizeColourPalette.mjs)
- [src/core/operations/YARARules.mjs](src/core/operations/YARARules.mjs)
- [src/node/NodeDish.mjs](src/node/NodeDish.mjs)
- [src/node/NodeRecipe.mjs](src/node/NodeRecipe.mjs)
- [src/node/api.mjs](src/node/api.mjs)
- [src/node/apiUtils.mjs](src/node/apiUtils.mjs)
- [src/node/config/excludedOperations.mjs](src/node/config/excludedOperations.mjs)
- [src/node/config/scripts/generateNodeIndex.mjs](src/node/config/scripts/generateNodeIndex.mjs)
- [src/node/repl.mjs](src/node/repl.mjs)
- [src/node/wrapper.js](src/node/wrapper.js)
- [src/web/HTMLIngredient.mjs](src/web/HTMLIngredient.mjs)
- [src/web/index.js](src/web/index.js)
- [tests/node/consumers/cjs-consumer.js](tests/node/consumers/cjs-consumer.js)
- [tests/node/consumers/esm-consumer.mjs](tests/node/consumers/esm-consumer.mjs)
- [tests/node/tests/nodeApi.mjs](tests/node/tests/nodeApi.mjs)
- [tests/node/tests/operations.mjs](tests/node/tests/operations.mjs)
- [tests/operations/index.mjs](tests/operations/index.mjs)
- [tests/operations/tests/YARA.mjs](tests/operations/tests/YARA.mjs)
- [webpack.config.js](webpack.config.js)

</details>



This document provides an overview of CyberChef's core architectural components and how they work together to enable data transformation and analysis. It covers the fundamental design patterns, key classes, and system interactions that form the backbone of the application.

For detailed information about specific subsystems, see [Data Processing Engine](#2.1), [Web Application Architecture](#2.2), [Input/Output System](#2.3), and [Node.js API](#2.4). For information about the operations system, see [Operations System](#4). For build and development details, see [Build and Development](#3).

## System Overview

CyberChef follows a layered architecture with clear separation between data processing, user interface, and deployment concerns. The system is designed to work both as a web application and as a Node.js library, with shared core components and platform-specific adapters.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Build System"
        Grunt["Grunt (Gruntfile.js)"]
        Webpack["Webpack (webpack.config.js)"]
        ConfigGen["Config Generation Scripts"]
    end
    
    subgraph "Core Processing Engine"
        Chef["Chef.mjs"]
        Recipe["Recipe.mjs"]
        Dish["Dish.mjs"]
        Utils["Utils.mjs"]
        Operations["Operation Classes"]
    end
    
    subgraph "Web Application"
        AppMjs["App.mjs"]
        ManagerMjs["Manager.mjs"]
        ChefWorker["ChefWorker.js"]
        InputWorker["InputWorker.js"]
    end
    
    subgraph "Node.js API"
        NodeAPI["src/node/index.mjs"]
        NodeRecipe["NodeRecipe.mjs"]
        NodeDish["NodeDish.mjs"]
    end
    
    subgraph "Configuration"
        OperationConfig["OperationConfig.json"]
        Categories["Categories.json"]
        OpModules["OpModules.mjs"]
    end
    
    ConfigGen --> OperationConfig
    ConfigGen --> OpModules
    Categories --> AppMjs
    
    Grunt --> Webpack
    Webpack --> AppMjs
    Webpack --> NodeAPI
    
    Chef --> Recipe
    Chef --> Dish
    Recipe --> Operations
    Recipe --> OperationConfig
    
    AppMjs --> ManagerMjs
    ManagerMjs --> ChefWorker
    ChefWorker --> Chef
    
    NodeAPI --> Chef
    NodeAPI --> NodeRecipe
    NodeAPI --> NodeDish
    
    Operations --> Utils
    
    style Chef fill:none
    style Recipe fill:none
    style Dish fill:none
    style AppMjs fill:none
```

Sources: [src/core/Chef.mjs:1-11](), [src/core/Recipe.mjs:1-15](), [src/core/Dish.mjs:1-22](), [Gruntfile.js:19-59](), [webpack.config.js:40-116](), [src/core/config/OperationConfig.json:1-10](), [src/core/config/Categories.json:1-8]()

## Data Processing Pipeline

The core data processing follows a linear pipeline where data flows through standardized containers and transformations. The `Chef` class orchestrates the execution of a `Recipe` on a `Dish`.

### Data Flow Architecture

```mermaid
graph TD
    Input["Input Data"]
    DishCreate["new Dish(input, type)"]
    RecipeCreate["new Recipe(recipeConfig)"]
    ChefBake["chef.bake()"]
    RecipeExecute["recipe.execute(dish)"]
    OpRun["operation.run()"]
    DishTranslate["dish._translate()"]
    Output["Output Data"]
    
    Input --> DishCreate
    DishCreate --> RecipeCreate
    RecipeCreate --> ChefBake
    ChefBake --> RecipeExecute
    RecipeExecute --> OpRun
    OpRun --> DishTranslate
    DishTranslate --> OpRun
    RecipeExecute --> Output
    
    subgraph "Code Entity Space"
        ChefClass["Chef"]
        RecipeClass["Recipe"] 
        DishClass["Dish"]
        OperationClass["Operation"]
    end
    
    ChefBake -.-> ChefClass
    RecipeExecute -.-> RecipeClass
    DishTranslate -.-> DishClass
    OpRun -.-> OperationClass
```

Sources: [src/core/Chef.mjs:40-82](), [src/core/Recipe.mjs:179-259](), [src/core/Dish.mjs:133-158](), [src/core/ChefWorker.js:103-107]()

## Core Components

### Chef Class
The `Chef` class serves as the main orchestrator for recipe execution. It manages the overall baking process and coordinates between recipes and dishes.

Key methods:
- `bake(input, recipeConfig, options)` - Main entry point for processing data [src/core/Chef.mjs:40-82]()
- `silentBake(recipeConfig)` - Background processing for performance optimization [src/core/Chef.mjs:125-132]()
- `calculateHighlights(recipeConfig, direction, pos)` - Handles UI highlighting [src/core/Chef.mjs:220-252]()

### Dish Class
The `Dish` class acts as a type-aware data container that handles automatic type conversion between different data formats. It defaults to `ARRAY_BUFFER` for performance.

Supported types:
- `BYTE_ARRAY`, `STRING`, `NUMBER`, `HTML`, `ARRAY_BUFFER`, `BIG_NUMBER`, `JSON`, `FILE`, `LIST_FILE` [src/core/Dish.mjs:63-90]()

Key methods:
- `get(type)` - Retrieves data in specified format with automatic conversion [src/core/Dish.mjs:133-158]()
- `set(value, type)` - Sets data and validates type compatibility [src/core/Dish.mjs:169-182]()
- `valid()` - Validates current data against its declared type [src/core/Dish.mjs:283-305]()

### Recipe Class  
The `Recipe` class manages a sequence of operations and handles their execution over a dish.

Key properties:
- `opList` - Array of operation configurations or instances [src/core/Recipe.mjs:21-25]()

Key methods:
- `execute(dish, startFrom, forkState)` - Executes operations sequentially [src/core/Recipe.mjs:179-259]()
- `_hydrateOpList()` - Converts operation configs to instances via dynamic imports [src/core/Recipe.mjs:301-322]()

### Utils Class
The `Utils` class provides common utility functions used throughout the system for data manipulation, such as `hex()`, `bin()`, and character conversion. [src/core/Utils.mjs:18-178]()

Sources: [src/core/Chef.mjs:16](), [src/core/Dish.mjs:27](), [src/core/Recipe.mjs:20](), [src/core/Utils.mjs:18]()

## Configuration System

CyberChef uses an automated configuration generation system that creates metadata and module definitions from the operation classes.

### Configuration Generation Flow

```mermaid
graph LR
    Operations["Operation Classes\n(src/core/operations/*.mjs)"]
    GenScript["generateConfig.mjs"]
    OpConfig["OperationConfig.json"]
    Modules["Module Files\n(*.mjs)"]
    OpModules["OpModules.mjs"]
    Categories["Categories.json"]
    
    Operations --> GenScript
    GenScript --> OpConfig
    GenScript --> Modules
    GenScript --> OpModules
    Categories --> WebApp["Web Application UI"]
    OpConfig --> Recipe["Recipe Execution"]
    OpModules --> WebApp
```

The configuration system automatically:
- Scans operation classes and extracts metadata [src/core/config/scripts/generateConfig.mjs:28-62]()
- Generates `OperationConfig.json` with operation specifications [src/core/config/scripts/generateOpsIndex.mjs:24-60]()
- Creates module files for dynamic loading [src/core/config/scripts/generateConfig.mjs:45-55]()
- Organizes operations into logical categories for the UI [src/core/config/Categories.json:1-8]()

Sources: [src/core/config/scripts/generateConfig.mjs:28-62](), [src/core/config/scripts/generateOpsIndex.mjs:24-60](), [src/core/config/Categories.json:1-8]()

## Platform Adaptations

### Web Application
The web application uses a manager-worker architecture with separate threads for computation to maintain UI responsiveness.

Key components:
- `App.mjs` - Main application controller.
- `Manager.mjs` - Event coordination and state management.
- `ChefWorker.js` - Background thread for recipe execution. It listens for `bake` actions and calls `self.chef.bake`. [src/core/ChefWorker.js:54-56]()

### Node.js API
The Node.js API provides a wrapper around the core processing engine with simplified interfaces for server-side environments.

Key components:
- `src/node/index.mjs` - Main API entry point [package.json:32]().
- `NodeRecipe.mjs` - Node-specific recipe interface.
- `NodeDish.mjs` - Node-specific dish interface.
- `_wrap(OpClass)` - Function to wrap core operations for Node consumption [src/node/api.mjs:175-213]().

Sources: [src/core/ChefWorker.js:15-16](), [package.json:30-34](), [src/node/api.mjs:175-213]()

## Build System Integration

The build system coordinates multiple tools to produce different distribution formats:

- **Webpack** - Bundles the web application, handles dynamic module loading, and provides polyfills for browser environments. [webpack.config.js:40-116]()
- **Grunt** - Orchestrates build tasks, configuration generation, and testing pipelines. [Gruntfile.js:19-59]()
- **Babel** - Transpiles modern JavaScript for compatibility with older browsers. [package.json:42-46]()

The build process automatically generates configurations, bundles assets, and creates both web and Node.js distributions from the same codebase.

Sources: [Gruntfile.js:19-59](), [webpack.config.js:40-116](), [package.json:42-46]()

---


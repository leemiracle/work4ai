# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/workflows/master.yml](.github/workflows/master.yml)
- [.github/workflows/pull_requests.yml](.github/workflows/pull_requests.yml)
- [.github/workflows/releases.yml](.github/workflows/releases.yml)
- [.gitignore](.gitignore)
- [.nvmrc](.nvmrc)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Gruntfile.js](Gruntfile.js)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/core/Dish.mjs](src/core/Dish.mjs)
- [src/core/Utils.mjs](src/core/Utils.mjs)
- [src/core/config/Categories.json](src/core/config/Categories.json)
- [src/core/config/scripts/newMinorVersion.mjs](src/core/config/scripts/newMinorVersion.mjs)
- [src/core/operations/GetTime.mjs](src/core/operations/GetTime.mjs)
- [src/core/operations/RandomizeColourPalette.mjs](src/core/operations/RandomizeColourPalette.mjs)
- [src/node/NodeDish.mjs](src/node/NodeDish.mjs)
- [src/node/NodeRecipe.mjs](src/node/NodeRecipe.mjs)
- [src/node/api.mjs](src/node/api.mjs)
- [src/node/apiUtils.mjs](src/node/apiUtils.mjs)
- [src/node/config/excludedOperations.mjs](src/node/config/excludedOperations.mjs)
- [src/node/config/scripts/generateNodeIndex.mjs](src/node/config/scripts/generateNodeIndex.mjs)
- [src/node/repl.mjs](src/node/repl.mjs)
- [src/node/wrapper.js](src/node/wrapper.js)
- [tests/node/consumers/cjs-consumer.js](tests/node/consumers/cjs-consumer.js)
- [tests/node/consumers/esm-consumer.mjs](tests/node/consumers/esm-consumer.mjs)
- [tests/node/tests/nodeApi.mjs](tests/node/tests/nodeApi.mjs)
- [tests/node/tests/operations.mjs](tests/node/tests/operations.mjs)
- [tests/operations/index.mjs](tests/operations/index.mjs)
- [webpack.config.js](webpack.config.js)

</details>



CyberChef is a web-based data transformation and analysis tool designed as "The Cyber Swiss Army Knife" for performing various encoding, encryption, compression, and data manipulation operations. This document provides a high-level overview of CyberChef's architecture, core concepts, and system components.

For detailed information about specific subsystems, see [Core Architecture](#2), [Operations System](#4), [Build and Development](#3), and [Testing Architecture](#5).

## System Architecture

CyberChef consists of several interconnected systems that work together to provide data transformation capabilities across multiple deployment targets, including browsers and Node.js environments.

### System Component Map
The following diagram bridges the high-level system concepts to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Build System"
        Grunt["grunt (Gruntfile.js)"]
        Webpack["webpack (webpack.config.js)"]
    end
    
    subgraph "Core Engine (src/core/)"
        Chef["Chef.mjs"]
        Recipe["Recipe.mjs"]
        Dish["Dish.mjs"]
        Utils["Utils.mjs"]
    end
    
    subgraph "Web Application (src/web/)"
        App["App.mjs"]
        Manager["Manager.mjs"]
        Workers["ChefWorker.js / InputWorker.js"]
    end
    
    subgraph "Node API (src/node/)"
        NodeAPI["index.mjs"]
        Wrapper["wrapper.js"]
        NodeRecipe["NodeRecipe.mjs"]
        NodeDish["NodeDish.mjs"]
    end
    
    subgraph "Configuration (src/core/config/)"
        Categories["Categories.json"]
        GenScripts["scripts/generateConfig.mjs"]
    end
    
    Grunt --> Webpack
    Webpack --> App
    Webpack --> NodeAPI
    GenScripts --> Categories
    
    Chef --> Recipe
    Recipe --> Dish
    Recipe --> Utils
    
    App --> Manager
    Manager --> Workers
    Workers --> Chef
    
    NodeAPI --> NodeRecipe
    NodeRecipe --> Recipe
    Wrapper --> NodeAPI
```

Sources: [Gruntfile.js:19-57](), [webpack.config.js:40-138](), [package.json:30-34](), [src/core/Utils.mjs:18](), [src/core/config/Categories.json:1-10]()

## Core Data Processing Concepts

CyberChef's data processing is built around three fundamental classes that form the core processing pipeline: the `Dish` (data), the `Recipe` (instructions), and the `Chef` (orchestrator).

### Data Flow Architecture
This diagram illustrates how data moves from input to output through the core classes.

```mermaid
graph LR
    Input["Input Data"] --> Dish_Ent["Dish.mjs"]
    Dish_Ent --> Chef_Ent["Chef.mjs"]
    Recipe_Ent["Recipe.mjs"] --> Chef_Ent
    
    subgraph "Execution Loop"
        Chef_Ent --> Op_Run["Operation.run()"]
        Op_Run --> Dish_Ent
    end
    
    Dish_Ent --> Output["Output Data"]
```

| Component | Purpose | Key Methods / File |
|-----------|---------|-------------|
| `Dish` | Data container with type conversion (ArrayBuffer, String, etc.) | `[src/core/Dish.mjs]()` |
| `Recipe` | Manages operation sequence and execution logic | `[src/core/Recipe.mjs]()` |
| `Chef` | Orchestrates recipe execution and manages workers | `[src/core/Chef.mjs]()` |
| `Utils` | Static utility functions for data manipulation | `[src/core/Utils.mjs]()` |

Sources: [src/core/Recipe.mjs:18-20](), [src/core/Utils.mjs:18-188](), [README.md:55-63]()

## Operation Categories and Organization

CyberChef provides over 1000 operations organized into functional categories. Operations are defined in `Categories.json` and categorized for the UI and Node.js API.

| Category | Description | Examples |
|----------|-------------|----------|
| **Data format** | Conversion between raw formats | Hex, Base64, Binary, BCD, Protobuf |
| **Encryption / Encoding** | Modern and historical ciphers | AES, ChaCha, Enigma, Vigenère |
| **Public Key** | Asymmetric cryptography and PKI | RSA, ECDSA, X.509, PGP |
| **Arithmetic / Logic** | Mathematical and bitwise operations | XOR, Bit shift, Sum, Modular Inverse |
| **Networking** | Protocol parsing and IP utilities | IPv6, HTTP request, Parse TCP/UDP |

Sources: [src/core/config/Categories.json:7-245](), [README.md:11-12]()

## Deployment Targets

CyberChef supports multiple deployment environments with different entry points, defined in `package.json` and handled by the Grunt build system.

| Target | Entry Point | Description |
|--------|-------------|-------------|
| **Web Application** | `src/web/index.js` | Browser-based interface with full UI and Web Workers. |
| **Node.js (ESM)** | `src/node/index.mjs` | Native ES module export for modern Node.js environments. |
| **Node.js (CJS)** | `src/node/wrapper.js` | CommonJS wrapper for backward compatibility. |
| **Standalone** | `build/prod/index.html` | A single, portable HTML file containing all assets. |

Sources: [package.json:30-34](), [Gruntfile.js:35-39](), [Gruntfile.js:107-151]()

## Key Features and Capabilities

### Performance and Scale
- **Large File Support**: Files up to 2GB can be loaded directly into the browser [README.md:82-82]().
- **Multi-threading**: Uses Web Workers to prevent the UI from freezing during heavy "bakes" [README.md:83-85]().
- **Memory Management**: Configurable Node.js heap sizes for large data processing [package.json:210-211]().

### Analysis and Automation
- **Magic Detection**: Automatic detection of nested encodings and file formats [README.md:86-87]().
- **Deep Linking**: Recipes and inputs can be shared via URL fragments (e.g., `#recipe=...&input=...`) [README.md:105-112]().
- **Automated Testing**: Comprehensive suite covering operations, Node API, and UI [tests/operations/index.mjs:18-200](), [package.json:200-203]().

### Security and Privacy
- **Client-side Execution**: No data is sent to a server; all processing occurs locally in the user's environment [README.md:100-102]().
- **Air-gap Compatibility**: The standalone build allows deployment in secure, isolated networks [README.md:102-103]().

Sources: [README.md:78-112](), [package.json:200-211](), [tests/operations/index.mjs:1-215]()

---

# Page: Core Architecture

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

# Page: Data Processing Engine

# Data Processing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [babel.config.js](babel.config.js)
- [src/core/Chef.mjs](src/core/Chef.mjs)
- [src/core/ChefWorker.js](src/core/ChefWorker.js)
- [src/core/Dish.mjs](src/core/Dish.mjs)
- [src/core/Ingredient.mjs](src/core/Ingredient.mjs)
- [src/core/Operation.mjs](src/core/Operation.mjs)
- [src/core/Recipe.mjs](src/core/Recipe.mjs)
- [src/core/Utils.mjs](src/core/Utils.mjs)
- [src/core/config/scripts/generateConfig.mjs](src/core/config/scripts/generateConfig.mjs)
- [src/core/config/scripts/generateOpsIndex.mjs](src/core/config/scripts/generateOpsIndex.mjs)
- [src/core/dishTypes/DishByteArray.mjs](src/core/dishTypes/DishByteArray.mjs)
- [src/core/dishTypes/DishFile.mjs](src/core/dishTypes/DishFile.mjs)
- [src/core/dishTypes/DishHTML.mjs](src/core/dishTypes/DishHTML.mjs)
- [src/core/dishTypes/DishListFile.mjs](src/core/dishTypes/DishListFile.mjs)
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
- [tests/node/tests/NodeDish.mjs](tests/node/tests/NodeDish.mjs)
- [tests/node/tests/nodeApi.mjs](tests/node/tests/nodeApi.mjs)
- [tests/operations/tests/YARA.mjs](tests/operations/tests/YARA.mjs)

</details>



The Data Processing Engine forms the core of CyberChef's data transformation capabilities. This system handles the fundamental operations of data ingestion, type management, operation execution, and result generation. It consists of four primary components: the `Chef` orchestrator, the `Dish` data container with its type system, the `Recipe` operation sequencer, and the `Utils` utility library.

## Architecture Overview

The Data Processing Engine operates on a pipeline model where data flows through a series of transformations managed by the core components.

```mermaid
graph TD
    Input["Input Data"] --> Chef["Chef.mjs<br/>(Main Orchestrator)"]
    Chef --> Recipe["Recipe.mjs<br/>(Operation Sequence)"]
    Chef --> Dish["Dish.mjs<br/>(Data Container)"]
    Recipe --> Operations["Individual Operations"]
    Operations --> Dish
    Dish --> TypeSystem["Type Translation System"]
    TypeSystem --> Utils["Utils.mjs<br/>(Utility Functions)"]
    Utils --> Dish
    Recipe --> Output["Processed Output"]
```

**Data Processing Pipeline**
Sources: [src/core/Chef.mjs:15-22](), [src/core/Dish.mjs:27-54](), [src/core/Recipe.mjs:20-33]()

## Chef Class - Main Orchestrator

The `Chef` class serves as the primary controller that coordinates the entire data processing pipeline. It manages recipe execution, error handling, and result presentation.

### Core Responsibilities

| Method | Purpose | Input Types | Output |
|--------|---------|-------------|---------|
| `bake()` | Main execution method | `string \| ArrayBuffer` | Result object with data, type, progress, duration, and error status |
| `silentBake()` | Background execution for performance optimization | Recipe configuration | Execution time in milliseconds |
| `calculateHighlights()` | Computes highlighting offsets for UI | Recipe config, direction, position | Highlight position data |
| `getDishAs()` | Translates a dish to a specified type | `Dish`, `string` | Converted value |

### Execution Flow

The `bake()` method implements the complete processing pipeline, converting input into a `Dish`, executing the `Recipe`, and presenting results.

```mermaid
graph TD
    Start["bake() called"] --> LoadData["this.dish.set(input, type)"]
    LoadData --> CreateRecipe["recipe = new Recipe(recipeConfig)"]
    CreateRecipe --> CheckFC["recipe.containsFlowControl()"]
    CheckFC --> Execute["recipe.execute(this.dish)"]
    Execute --> Clone["rawDish = this.dish.clone()"]
    Clone --> Present["recipe.present(this.dish)"]
    Present --> Return["Return response object"]
    
    Execute -->|Error| ErrorHandle["Handle execution error"]
    ErrorHandle --> Return
```

**Chef Execution Flow**
Sources: [src/core/Chef.mjs:40-89](), [src/core/ChefWorker.js:98-133]()

## Dish Class - Data Container and Type System

The `Dish` class provides a unified container for data of different types, handling automatic type conversions and validation. It supports nine distinct data types with translation between them.

### Supported Data Types

| Enum | Type Name | Implementation Class |
|------|-----------|----------------------|
| `Dish.BYTE_ARRAY` | byteArray | `DishByteArray.mjs` |
| `Dish.STRING` | string | `DishString.mjs` |
| `Dish.NUMBER` | number | `DishNumber.mjs` |
| `Dish.HTML` | html | `DishHTML.mjs` |
| `Dish.ARRAY_BUFFER` | ArrayBuffer | (Native) |
| `Dish.BIG_NUMBER` | BigNumber | `DishBigNumber.mjs` |
| `Dish.JSON` | JSON | `DishJSON.mjs` |
| `Dish.FILE` | File | `DishFile.mjs` |
| `Dish.LIST_FILE` | List\<File\> | `DishListFile.mjs` |

Sources: [src/core/Dish.mjs:14-21](), [src/core/Dish.mjs:63-90]()

### ArrayBuffer Pivot Architecture

The `Dish` class implements a hub-and-spoke translation model. Internally, the value is often pivoted through `ArrayBuffer` or specific `dishTypes` to ensure compatibility between operations that expect different formats.

```mermaid
graph TD
    subgraph "Dish.mjs"
        Value["this.value"]
        Type["this.type"]
    end

    subgraph "Translation Hub"
        DishString["DishString.mjs"]
        DishByteArray["DishByteArray.mjs"]
        DishJSON["DishJSON.mjs"]
        DishFile["DishFile.mjs"]
    end

    Value --> DishString
    Value --> DishByteArray
    Value --> DishJSON
    DishString --> Value
    DishByteArray --> Value
```

**Dish Translation Hub**
Sources: [src/core/Dish.mjs:133-158](), [src/core/Dish.mjs:417-508]()

## Recipe Class - Operation Pipeline

The `Recipe` class controls the sequence of `Operation` instances and their execution logic, including support for breakpoints and flow control (e.g., Fork, Jump).

### Hydration and Execution

Recipes are initialized with a configuration object and then "hydrated" to instantiate the actual operation classes from `OpModules.mjs`.

- `_hydrateOpList()`: Dynamically imports operation modules to avoid cyclic dependencies [src/core/Recipe.mjs:61-84]().
- `execute(dish)`: Iterates through the `opList`, calling `op.run()` on each. It handles `flowControl` operations by passing a `state` object instead of raw data [src/core/Recipe.mjs:183-233]().

### Flow Control Lifecycle
When an operation has `flowControl: true`, the recipe passes the entire execution state (progress, dish, opList, registers) to the operation's `run` method, allowing the operation to modify the execution pointer (`i`) [src/core/Recipe.mjs:215-229]().

Sources: [src/core/Recipe.mjs:20-233]()

## Utils Class - Utility Functions

The `Utils` class provides low-level primitives used by operations and the core engine for data manipulation.

### Key Utilities

- **Character Handling**: `chr(o)` and `ord(c)` for Unicode/astral symbol support [src/core/Utils.mjs:30-69]().
- **Formatting**: `hex(c)` and `bin(c)` for converting values to hex/binary strings [src/core/Utils.mjs:144-167]().
- **Data Sanitization**: `printable(str)` for replacing non-printable characters with dots [src/core/Utils.mjs:178-180]().
- **Padding**: `padBytesRight(arr, numBytes, padByte)` for byte array alignment [src/core/Utils.mjs:95-104]().

Sources: [src/core/Utils.mjs:18-180]()

## Operation Execution Lifecycle

The interaction between `ChefWorker`, `Chef`, `Recipe`, and `Dish` defines the execution lifecycle.

```mermaid
sequenceDiagram
    participant Worker as ChefWorker.js
    participant Chef as Chef.mjs
    participant Recipe as Recipe.mjs
    participant Dish as Dish.mjs
    participant Op as Operation.mjs

    Worker->>Chef: bake(input, config)
    Chef->>Dish: set(input, initialType)
    Chef->>Recipe: new Recipe(config)
    Chef->>Recipe: execute(dish)
    
    loop Each Operation
        Recipe->>Dish: get(op.inputType)
        Dish-->>Recipe: inputData
        Recipe->>Op: run(inputData, args)
        Op-->>Recipe: outputData
        Recipe->>Dish: set(outputData, op.outputType)
        Note over Recipe,Dish: Optional: Worker.sendStatusMessage()
    end
    
    Recipe-->>Chef: progress
    Chef->>Dish: get(returnType)
    Chef-->>Worker: bakeComplete(result)
```

**Operation Execution Lifecycle**
Sources: [src/core/ChefWorker.js:98-133](), [src/core/Chef.mjs:40-89](), [src/core/Recipe.mjs:183-233]()

---

# Page: Web Application Architecture

# Web Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [babel.config.js](babel.config.js)
- [src/core/Chef.mjs](src/core/Chef.mjs)
- [src/core/ChefWorker.js](src/core/ChefWorker.js)
- [src/core/Ingredient.mjs](src/core/Ingredient.mjs)
- [src/core/Operation.mjs](src/core/Operation.mjs)
- [src/core/Recipe.mjs](src/core/Recipe.mjs)
- [src/core/config/scripts/generateConfig.mjs](src/core/config/scripts/generateConfig.mjs)
- [src/core/config/scripts/generateOpsIndex.mjs](src/core/config/scripts/generateOpsIndex.mjs)
- [src/core/operations/YARARules.mjs](src/core/operations/YARARules.mjs)
- [src/web/App.mjs](src/web/App.mjs)
- [src/web/HTMLIngredient.mjs](src/web/HTMLIngredient.mjs)
- [src/web/Manager.mjs](src/web/Manager.mjs)
- [src/web/html/index.html](src/web/html/index.html)
- [src/web/index.js](src/web/index.js)
- [src/web/stylesheets/components/_pane.css](src/web/stylesheets/components/_pane.css)
- [src/web/stylesheets/layout/_io.css](src/web/stylesheets/layout/_io.css)
- [src/web/utils/fileDetails.mjs](src/web/utils/fileDetails.mjs)
- [src/web/utils/sidePanel.mjs](src/web/utils/sidePanel.mjs)
- [src/web/utils/statusBar.mjs](src/web/utils/statusBar.mjs)
- [src/web/waiters/BackgroundWorkerWaiter.mjs](src/web/waiters/BackgroundWorkerWaiter.mjs)
- [src/web/waiters/BindingsWaiter.mjs](src/web/waiters/BindingsWaiter.mjs)
- [src/web/waiters/ControlsWaiter.mjs](src/web/waiters/ControlsWaiter.mjs)
- [src/web/waiters/HighlighterWaiter.mjs](src/web/waiters/HighlighterWaiter.mjs)
- [src/web/waiters/InputWaiter.mjs](src/web/waiters/InputWaiter.mjs)
- [src/web/waiters/OptionsWaiter.mjs](src/web/waiters/OptionsWaiter.mjs)
- [src/web/waiters/OutputWaiter.mjs](src/web/waiters/OutputWaiter.mjs)
- [src/web/waiters/SeasonalWaiter.mjs](src/web/waiters/SeasonalWaiter.mjs)
- [src/web/waiters/TabWaiter.mjs](src/web/waiters/TabWaiter.mjs)
- [src/web/waiters/TimingWaiter.mjs](src/web/waiters/TimingWaiter.mjs)
- [src/web/waiters/WorkerWaiter.mjs](src/web/waiters/WorkerWaiter.mjs)
- [src/web/workers/DishWorker.mjs](src/web/workers/DishWorker.mjs)
- [src/web/workers/InputWorker.mjs](src/web/workers/InputWorker.mjs)
- [src/web/workers/LoaderWorker.js](src/web/workers/LoaderWorker.js)
- [src/web/workers/ZipWorker.mjs](src/web/workers/ZipWorker.mjs)
- [tests/operations/tests/YARA.mjs](tests/operations/tests/YARA.mjs)

</details>



This document covers CyberChef's web application frontend architecture, including the HTML structure, JavaScript components, event handling system, and worker orchestration. This architecture enables the interactive web interface that users interact with to manipulate data through operations.

For information about the core data processing pipeline, see [Data Processing Engine](2.1). For server-side usage, see [Node.js API](2.4).

## Architecture Overview

CyberChef's web application follows a Manager-Waiter pattern where a central `Manager` coordinates specialized `Waiter` classes that handle different aspects of the user interface. The application uses Web Workers for background processing to maintain UI responsiveness.

### Main Application Flow

```mermaid
graph TD
    HTML["index.html<br/>DOM Structure"] --> App["App (App.mjs)"]
    App --> Manager["Manager (Manager.mjs)"]
    
    Manager --> InputWaiter["InputWaiter (InputWaiter.mjs)"]
    Manager --> OutputWaiter["OutputWaiter (OutputWaiter.mjs)"] 
    Manager --> RecipeWaiter["RecipeWaiter (RecipeWaiter.mjs)"]
    Manager --> ControlsWaiter["ControlsWaiter (ControlsWaiter.mjs)"]
    Manager --> WorkerWaiter["WorkerWaiter (WorkerWaiter.mjs)"]
    Manager --> OperationsWaiter["OperationsWaiter (OperationsWaiter.mjs)"]
    Manager --> OptionsWaiter["OptionsWaiter (OptionsWaiter.mjs)"]
    Manager --> TabWaiter["TabWaiter (TabWaiter.mjs)"]
    Manager --> HighlighterWaiter["HighlighterWaiter (HighlighterWaiter.mjs)"]
    
    InputWaiter --> InputWorker["InputWorker (InputWorker.mjs)"]
    InputWaiter --> LoaderWorker["LoaderWorker (LoaderWorker.js)"]
    WorkerWaiter --> ChefWorker["ChefWorker (ChefWorker.js)"]
    OutputWaiter --> ZipWorker["ZipWorker (ZipWorker.mjs)"]
```

Sources: [src/web/index.js:59-60](), [src/web/App.mjs:38](), [src/web/Manager.mjs:63-76]()

## Application Controller (App.mjs)

The `App` class serves as the main application controller, responsible for initialization, state management, and coordinating high-level operations like baking.

### Key Responsibilities

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Setup & Initialization | Configure UI components and load saved state | `setup()`, `loaded()` |
| Recipe Management | Handle recipe configuration and URL state | `getRecipeConfig()`, `loadURIParams()` |
| Baking Control | Coordinate data processing operations | `bake()`, `autoBake()`, `step()` |
| Error Handling | Centralized error reporting to UI | `handleError()` |

### Application Lifecycle

```mermaid
sequenceDiagram
    participant DOM as "Browser DOM"
    participant App as "App.mjs"
    participant Manager as "Manager.mjs"
    participant ChefWorker as "ChefWorker.js"
    
    DOM->>App: DOMContentLoaded
    App->>App: setup()
    App->>Manager: setup()
    Manager->>ChefWorker: setupChefWorker()
    ChefWorker-->>App: workerLoaded
    App->>App: loaded()
    App->>DOM: Remove #loader-wrapper
    App->>Manager: bakeAll()
```

Sources: [src/web/App.mjs:66-82](), [src/web/App.mjs:90-122](), [src/web/Manager.mjs:88-100](), [src/web/index.js:59-69]()

## Manager and Event System

The `Manager` class implements a centralized event routing system that coordinates all UI components through specialized "Waiter" classes.

### Manager Architecture

```mermaid
graph LR
    Events["Browser Events<br/>(click, resize, popstate)"] --> Manager["Manager.mjs"]
    Manager --> StaticListeners["initialiseEventListeners()"]
    
    Manager --> CustomEvents["Custom Events<br/>(appstart, statechange, etc.)"]
    CustomEvents --> App["App.mjs"]
    CustomEvents --> Waiters["Waiter Classes"]
```

The `Manager` initializes all specialized waiters in its constructor [src/web/Manager.mjs:63-76]() and attaches global listeners to the `window` and `document` [src/web/Manager.mjs:121-160]().

Sources: [src/web/Manager.mjs:26-82](), [src/web/Manager.mjs:121-160]()

## Waiter Pattern

Each Waiter class handles a specific aspect of the user interface, managing both the DOM elements and the background workers associated with that section.

### Core Waiters

| Waiter Class | Responsibility | Key DOM Elements |
|--------------|----------------|------------------|
| `InputWaiter` | Input area, file loading, encoding | `#input-text` [src/web/waiters/InputWaiter.mjs:63]() |
| `OutputWaiter` | Output display, saving, character encoding | `#output-text` [src/web/waiters/OutputWaiter.mjs:60]() |
| `WorkerWaiter` | ChefWorker and DishWorker orchestration | N/A (manages workers) |
| `RecipeWaiter` | Operation management and drag-and-drop | `#rec-list` |
| `ControlsWaiter` | Bake, Step, and Recipe controls | `#bake`, `#auto-bake` [src/web/Manager.mjs:131-132]() |

### Input/Output Architecture

The Input and Output areas use CodeMirror 6 editors with custom extensions.

```mermaid
graph TD
    InputWaiter["InputWaiter.mjs"] --> InputEditor["EditorView (#input-text)"]
    InputWaiter --> InputWorker["InputWorker.mjs"]
    
    InputEditor --> CM_StatusBar["statusBar() extension"]
    InputEditor --> CM_Update["EditorView.updateListener"]
    
    OutputWaiter["OutputWaiter.mjs"] --> OutputEditor["EditorView (#output-text)"]
    OutputEditor --> CM_HTML["htmlPlugin() extension"]
```

Sources: [src/web/waiters/InputWaiter.mjs:89-186](), [src/web/waiters/OutputWaiter.mjs:81-150]()

## Worker Coordination

CyberChef uses a multi-threaded design to keep the UI responsive during heavy data processing.

### Worker Systems

| Worker | Purpose | Source |
|--------|---------|--------|
| `ChefWorker` | Executes the `Chef.bake()` process in a background thread. | [src/core/ChefWorker.js]() |
| `InputWorker` | Manages input storage, retrieval, and multi-tab state. | [src/web/workers/InputWorker.mjs]() |
| `DishWorker` | Performs heavy data type conversions (e.g. `getDishAs`). | [src/web/workers/DishWorker.mjs]() |
| `LoaderWorker` | Handles asynchronous file reading from the local filesystem. | [src/web/workers/LoaderWorker.js]() |

### Multi-threaded Communication

```mermaid
sequenceDiagram
    participant WW as "WorkerWaiter.mjs"
    participant IW as "InputWorker.mjs"
    participant CW as "ChefWorker.js"
    
    WW->>IW: postMessage({action: "bakeNext"})
    IW-->>WW: postMessage({action: "queueInput", data: buffer})
    WW->>CW: postMessage({action: "bake", data: {input: buffer}})
    CW->>CW: self.chef.bake()
    CW-->>WW: postMessage({action: "bakeComplete"})
    WW->>WW: updateOutput()
```

Sources: [src/web/waiters/WorkerWaiter.mjs:186-217](), [src/web/workers/InputWorker.mjs:214-238](), [src/core/ChefWorker.js:98-133]()

## HTML Structure and Layout

The main HTML structure [src/web/html/index.html]() defines the skeleton of the application, which is then manipulated by `App` and `Manager`.

### Main Workspace
The workspace is divided into three main columns using `split.js` [src/web/App.mjs:69]():
1. **Operations Pane**: Contains the search bar and category list [src/web/html/index.html:171-205]().
2. **Recipe Pane**: Contains the current operation list and bake controls [src/web/html/index.html:207-264]().
3. **I/O Pane**: Contains the input and output editors [src/web/html/index.html:266-343]().

### UI Components (HTMLIngredient)
Operations are rendered dynamically. Each operation's arguments (ingredients) are generated by the `HTMLIngredient` class, which supports types like `string`, `number`, `boolean`, and `option` [src/web/HTMLIngredient.mjs:54-159]().

Sources: [src/web/html/index.html:149-350](), [src/web/HTMLIngredient.mjs:12-41](), [src/web/App.mjs:69]()

## State Management and Baking

Baking is the process of executing a recipe. It can be manual or automatic.

- **Manual Bake**: Triggered by `App.bake()` [src/web/App.mjs:144]().
- **Auto Bake**: Triggered when the input or recipe changes, if enabled [src/web/App.mjs:168]().
- **Step**: Executes only the next operation in the recipe [src/web/App.mjs:192]().

### Baking Data Flow
1. `App.bake()` calls `WorkerWaiter.bake()`.
2. `WorkerWaiter` requests the input data from `InputWorker`.
3. `InputWorker` returns the data via `queueInput`.
4. `WorkerWaiter` sends the input and recipe configuration to an available `ChefWorker`.
5. `ChefWorker` uses the core `Chef` class to process the data and returns the result.

Sources: [src/web/App.mjs:144-162](), [src/web/waiters/WorkerWaiter.mjs:246-285](), [src/web/workers/InputWorker.mjs:214-238]()

---

# Page: Input/Output System

# Input/Output System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/lib/ChrEnc.mjs](src/core/lib/ChrEnc.mjs)
- [src/core/operations/CitrixCTX1Decode.mjs](src/core/operations/CitrixCTX1Decode.mjs)
- [src/core/operations/CitrixCTX1Encode.mjs](src/core/operations/CitrixCTX1Encode.mjs)
- [src/core/operations/DecodeText.mjs](src/core/operations/DecodeText.mjs)
- [src/core/operations/EncodeText.mjs](src/core/operations/EncodeText.mjs)
- [src/core/operations/NormaliseUnicode.mjs](src/core/operations/NormaliseUnicode.mjs)
- [src/core/operations/TextEncodingBruteForce.mjs](src/core/operations/TextEncodingBruteForce.mjs)
- [src/web/App.mjs](src/web/App.mjs)
- [src/web/Manager.mjs](src/web/Manager.mjs)
- [src/web/html/index.html](src/web/html/index.html)
- [src/web/stylesheets/components/_pane.css](src/web/stylesheets/components/_pane.css)
- [src/web/stylesheets/layout/_io.css](src/web/stylesheets/layout/_io.css)
- [src/web/utils/editorUtils.mjs](src/web/utils/editorUtils.mjs)
- [src/web/utils/htmlWidget.mjs](src/web/utils/htmlWidget.mjs)
- [src/web/utils/statusBar.mjs](src/web/utils/statusBar.mjs)
- [src/web/waiters/BindingsWaiter.mjs](src/web/waiters/BindingsWaiter.mjs)
- [src/web/waiters/ControlsWaiter.mjs](src/web/waiters/ControlsWaiter.mjs)
- [src/web/waiters/HighlighterWaiter.mjs](src/web/waiters/HighlighterWaiter.mjs)
- [src/web/waiters/InputWaiter.mjs](src/web/waiters/InputWaiter.mjs)
- [src/web/waiters/OptionsWaiter.mjs](src/web/waiters/OptionsWaiter.mjs)
- [src/web/waiters/OutputWaiter.mjs](src/web/waiters/OutputWaiter.mjs)
- [src/web/waiters/SeasonalWaiter.mjs](src/web/waiters/SeasonalWaiter.mjs)
- [src/web/waiters/TabWaiter.mjs](src/web/waiters/TabWaiter.mjs)
- [src/web/waiters/WorkerWaiter.mjs](src/web/waiters/WorkerWaiter.mjs)
- [src/web/workers/InputWorker.mjs](src/web/workers/InputWorker.mjs)
- [tests/operations/tests/NormaliseUnicode.mjs](tests/operations/tests/NormaliseUnicode.mjs)

</details>



The Input/Output System manages all data entry, processing coordination, and result display within CyberChef's web application. This system handles user input through various channels (text entry, file uploads, drag-and-drop), coordinates data processing through web workers, and presents results with appropriate encoding and formatting options.

For information about the core data processing pipeline itself, see [Data Processing Engine](#2.1). For details about the web application's overall architecture, see [2.2 Web Application Architecture]().

## Architecture Overview

The Input/Output System consists of several interconnected components that work together to provide a seamless data handling experience:

```mermaid
graph TB
    subgraph "UI_Layer"
        InputWaiter["InputWaiter"]
        OutputWaiter["OutputWaiter"]
        TabWaiter["TabWaiter"]
        StatusBar["StatusBarPanel"]
        HighlighterWaiter["HighlighterWaiter"]
    end
    
    subgraph "Worker_Layer"
        InputWorker["InputWorker.mjs"]
        LoaderWorker["LoaderWorker.js"]
        WorkerWaiter["WorkerWaiter"]
        ChefWorker["ChefWorker.js"]
    end
    
    subgraph "Data_Storage"
        InputData["self.inputs (InputWorker)"]
        OutputData["this.outputs (OutputWaiter)"]
    end
    
    InputWaiter --> InputWorker
    InputWaiter --> LoaderWorker
    InputWorker --> WorkerWaiter
    WorkerWaiter --> ChefWorker
    ChefWorker --> OutputWaiter
    OutputWaiter --> OutputData
    InputWorker --> InputData
    TabWaiter --> InputWaiter
    TabWaiter --> OutputWaiter
    StatusBar --> InputWaiter
    StatusBar --> OutputWaiter
    HighlighterWaiter --> InputWaiter
    HighlighterWaiter --> OutputWaiter
```

**Sources:** [src/web/waiters/InputWaiter.mjs:51-84](), [src/web/waiters/OutputWaiter.mjs:48-76](), [src/web/waiters/WorkerWaiter.mjs:15-49](), [src/web/Manager.mjs:63-76]()

## Input Handling Subsystem

The input subsystem is centered around the `InputWaiter` class, which manages all user input interactions and delegates processing to background workers. It integrates the CodeMirror editor for text manipulation.

### InputWaiter Components

The `InputWaiter` manages several key responsibilities:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| CodeMirror Editor | Text input interface | `initEditor()`, `setInput()`, `getInput()` |
| File Handling | Drag-and-drop, file picker | `inputDrop()`, `loadUIFiles()` |
| Character Encoding | Text encoding management | `chrEncChange()`, `getChrEnc()` |
| EOL Handling | Line ending detection/setting | `eolChange()`, `getEOLSeq()` |
| Worker Coordination | Background processing | `setupInputWorker()`, `handleInputWorkerMessage()` |

**Sources:** [src/web/waiters/InputWaiter.mjs:51-84](), [src/web/waiters/InputWaiter.mjs:87-168](), [src/web/waiters/InputWaiter.mjs:189-210]()

### File Loading Architecture

The file loading system uses a multi-worker architecture to handle large files without blocking the UI. Multiple `LoaderWorker` instances are created based on hardware concurrency, calculated as `navigator.hardwareConcurrency - 1`.

```mermaid
graph LR
    User["User_Action"] --> InputWaiter["InputWaiter.loadUIFiles()"]
    InputWaiter --> LoaderWorker1["LoaderWorker.js #1"]
    InputWaiter --> LoaderWorker2["LoaderWorker.js #2"]
    LoaderWorker1 --> InputWorker["InputWorker.mjs"]
    LoaderWorker2 --> InputWorker
    InputWorker --> DataStore["self.inputs"]
```

**Sources:** [src/web/waiters/InputWaiter.mjs:77-84](), [src/web/workers/InputWorker.mjs:63-65](), [src/web/workers/InputWorker.mjs:40-47]()

### InputWorker Data Management

The `InputWorker` maintains a centralized data store `self.inputs` for all inputs, supporting both text and binary file data.

```javascript
// Input data structure definition in InputWorker
/**
 * @typedef {Object} Input
 * @property {string} type
 * @property {ArrayBuffer} buffer
 * @property {string} stringSample
 * @property {Object} file
 * @property {string} status
 * @property {number} progress
 * @property {number} encoding
 * @property {string} eolSequence
 */
```

**Sources:** [src/web/workers/InputWorker.mjs:25-40](), [src/web/workers/InputWorker.mjs:751-795]()

## Output Handling Subsystem

The output subsystem manages result display, character encoding, and file downloads through the `OutputWaiter` class. It uses CodeMirror for text display and a custom `htmlPlugin` for rendering HTML outputs.

### OutputWaiter Architecture

```mermaid
graph TB
    subgraph "Output_Processing"
        WorkerWaiter["WorkerWaiter.handleChefMessage()"] --> OutputWaiter["OutputWaiter.updateOutput()"]
        OutputWaiter --> DetectEncoding["detectEncoding()"]
        OutputWaiter --> DetectEOL["detectEOLSequence()"]
        OutputWaiter --> SetOutput["setOutput()"]
    end
    
    subgraph "Display_Layer"
        SetOutput --> CodeMirrorEditor["CodeMirror View"]
        SetOutput --> HTMLOutput["htmlPlugin()"]
        CodeMirrorEditor --> StatusBar["StatusBarPanel"]
    end
    
    subgraph "Export_Functions"
        OutputWaiter --> FileSaver["FileSaver.saveAs()"]
        OutputWaiter --> ZipWorker["ZipWorker.mjs"]
    end
```

**Sources:** [src/web/waiters/OutputWaiter.mjs:276-346](), [src/web/waiters/OutputWaiter.mjs:889-912](), [src/web/waiters/OutputWaiter.mjs:119-120]()

### Output Data Flow

The output system processes results through several stages:
1. **Data Reception**: Receives `bakeComplete` messages from `WorkerWaiter`.
2. **Encoding Detection**: Checks if data is UTF-8 or raw bytes using `isUTF8`.
3. **EOL Detection**: Analyzes line ending patterns (`\n`, `\r\n`).
4. **Display**: Renders in CodeMirror with `readOnly` state enabled.

**Sources:** [src/web/waiters/OutputWaiter.mjs:448-472](), [src/web/waiters/OutputWaiter.mjs:400-441](), [src/web/waiters/OutputWaiter.mjs:93]()

## Worker Coordination System

The `WorkerWaiter` orchestrates the execution of recipes by managing multiple `ChefWorker` instances and coordinating input/output flow.

### ChefWorker Management

The system maintains a pool of `ChefWorker` instances. Each worker is assigned an `inputNum` and processes its assigned data independently.

```mermaid
graph TB
    WorkerWaiter["WorkerWaiter"] --> AddWorker["addChefWorker()"]
    WorkerWaiter --> GetInactive["getInactiveChefWorker()"]
    
    AddWorker --> ChefWorker1["ChefWorker.js #1"]
    AddWorker --> ChefWorker2["ChefWorker.js #2"]
    
    ChefWorker1 --> HandleMessage["handleChefMessage()"]
    HandleMessage --> UpdateOutput["OutputWaiter.updateOutput()"]
```

**Sources:** [src/web/waiters/WorkerWaiter.mjs:90-127](), [src/web/waiters/WorkerWaiter.mjs:186-223](), [src/web/waiters/WorkerWaiter.mjs:463-519]()

### Baking Process Flow

The flow from input change to output display involves multiple worker transitions:

1. `InputWaiter` detects change in CodeMirror and notifies `InputWorker`.
2. `InputWorker` sends `bakeInputs` to `WorkerWaiter`.
3. `WorkerWaiter` requests the input data from `InputWorker` via `bakeNext`.
4. `InputWorker` sends the raw `ArrayBuffer` back to `WorkerWaiter` via `queueInput`.
5. `WorkerWaiter` posts the data to an available `ChefWorker`.

**Sources:** [src/web/waiters/WorkerWaiter.mjs:592-623](), [src/web/workers/InputWorker.mjs:172-206](), [src/web/waiters/InputWaiter.mjs:143-149]()

## Tab Management System

The `TabWaiter` provides a multi-tab interface for handling multiple inputs and outputs simultaneously.

| Method | Responsibility |
|-----------|----------------|
| `calcMaxTabs()` | Determines max tabs based on `document.getElementById("IO").offsetWidth` |
| `refreshTabs()` | Updates DOM elements for the tab bar |
| `changeTab()` | Switches the active tab index |
| `showTabBar()` | Toggles CSS classes `show-tabs` on wrapper elements |

**Sources:** [src/web/waiters/TabWaiter.mjs:28-33](), [src/web/waiters/TabWaiter.mjs:151-183](), [src/web/waiters/TabWaiter.mjs:123-140]()

## Status Bar and Encoding Management

The `StatusBarPanel` is a CodeMirror extension providing real-time metadata and configuration for the active editor.

### Status Bar Components

```mermaid
graph LR
    subgraph "Left_Side"
        Length["updateStats()"]
        Selection["updateSelection()"]
    end
    
    subgraph "Right_Side"
        Timing["TimingWaiter"]
        Encoding["chrEncHandler()"]
        EOL["eolHandler()"]
    end
    
    StatusBar["StatusBarPanel.mjs"] --> Length
    StatusBar --> Selection
    StatusBar --> Timing
    StatusBar --> Encoding
    StatusBar --> EOL
```

**Sources:** [src/web/utils/statusBar.mjs:14-35](), [src/web/utils/statusBar.mjs:149-161](), [src/web/utils/statusBar.mjs:216-246]()

## Highlighting Synchronization

The `HighlighterWaiter` maintains synchronized text selection between input and output panes. It calculates character offsets and translates them across panes when the recipe supports highlighting.

**Sources:** [src/web/waiters/HighlighterWaiter.mjs:40-73](), [src/web/waiters/HighlighterWaiter.mjs:99-134]()

---

# Page: Node.js API

# Node.js API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/core/Dish.mjs](src/core/Dish.mjs)
- [src/core/Utils.mjs](src/core/Utils.mjs)
- [src/core/dishTypes/DishByteArray.mjs](src/core/dishTypes/DishByteArray.mjs)
- [src/core/dishTypes/DishFile.mjs](src/core/dishTypes/DishFile.mjs)
- [src/core/dishTypes/DishHTML.mjs](src/core/dishTypes/DishHTML.mjs)
- [src/core/dishTypes/DishListFile.mjs](src/core/dishTypes/DishListFile.mjs)
- [src/core/lib/BigIntUtils.mjs](src/core/lib/BigIntUtils.mjs)
- [src/core/operations/PGPSign.mjs](src/core/operations/PGPSign.mjs)
- [src/node/NodeDish.mjs](src/node/NodeDish.mjs)
- [src/node/NodeRecipe.mjs](src/node/NodeRecipe.mjs)
- [src/node/api.mjs](src/node/api.mjs)
- [src/node/apiUtils.mjs](src/node/apiUtils.mjs)
- [src/node/config/excludedOperations.mjs](src/node/config/excludedOperations.mjs)
- [src/node/config/scripts/generateNodeIndex.mjs](src/node/config/scripts/generateNodeIndex.mjs)
- [src/node/repl.mjs](src/node/repl.mjs)
- [src/node/wrapper.js](src/node/wrapper.js)
- [tests/node/consumers/cjs-consumer.js](tests/node/consumers/cjs-consumer.js)
- [tests/node/consumers/esm-consumer.mjs](tests/node/consumers/esm-consumer.mjs)
- [tests/node/index.mjs](tests/node/index.mjs)
- [tests/node/tests/NodeDish.mjs](tests/node/tests/NodeDish.mjs)
- [tests/node/tests/PGP.mjs](tests/node/tests/PGP.mjs)
- [tests/node/tests/lib/BigIntUtils.mjs](tests/node/tests/lib/BigIntUtils.mjs)
- [tests/node/tests/nodeApi.mjs](tests/node/tests/nodeApi.mjs)
- [tests/operations/tests/PGP.mjs](tests/operations/tests/PGP.mjs)

</details>



The Node.js API provides a programmatic interface for using CyberChef operations in server-side Node.js environments. It wraps the core CyberChef processing engine to enable recipe execution, operation discovery, and data transformation outside of the browser environment. For information about the web application interface, see [Web Application Architecture](#2.2). For details about the core processing engine, see [Data Processing Engine](#2.1).

## Architecture Overview

The Node.js API consists of wrapper functions that adapt CyberChef's browser-focused operations for programmatic use. The system automatically generates exports for all available operations while excluding browser-specific functionality.

```mermaid
graph TB
    subgraph "Node.js API Layer"
        api["api.mjs"]
        nodeIndex["index.mjs (generated)"]
        nodeRecipe["NodeRecipe.mjs"]
        nodeDish["NodeDish.mjs"]
    end
    
    subgraph "Core CyberChef Engine"
        chef["Chef.mjs"]
        recipe["Recipe.mjs"] 
        dish["Dish.mjs"]
        operations["Operations"]
    end
    
    subgraph "Code Generation"
        generator["generateNodeIndex.mjs"]
        excludedOps["excludedOperations.mjs"]
        operationConfig["OperationConfig.json"]
    end
    
    subgraph "API Functions"
        bake["bake()"]
        help["help()"]
        wrappedOps["wrapped operations"]
    end
    
    generator --> nodeIndex
    excludedOps --> generator
    operationConfig --> generator
    
    api --> bake
    api --> help
    api --> wrappedOps
    
    nodeIndex --> api
    nodeRecipe --> recipe
    nodeDish --> dish
    
    wrappedOps --> operations
    bake --> nodeRecipe
    help --> operationConfig
```

**Node.js API Architecture**

Sources: [src/node/api.mjs:1-351](), [src/node/config/scripts/generateNodeIndex.mjs:1-128]()

## Core API Functions

The Node.js API exposes three primary ways to interact with CyberChef operations:

| Function | Purpose | Usage |
|----------|---------|-------|
| `bake(input, recipe)` | Execute a recipe on input data | Main execution function |
| `help(searchTerm)` | Find operations by name or description | Operation discovery |
| Individual operations | Direct operation execution | Fine-grained control |

### The bake Function

The `bake()` function serves as the primary entry point for executing CyberChef recipes programmatically. It accepts input data and a recipe configuration, returning the processed result.

```mermaid
graph LR
    input["Input Data"]
    recipe["Recipe Config"]
    
    subgraph "bake() Processing"
        ensureDish["ensureIsDish()"]
        nodeRecipeCreate["new NodeRecipe()"]
        execute["recipe.execute()"]
    end
    
    output["NodeDish Result"]
    
    input --> ensureDish
    recipe --> nodeRecipeCreate
    ensureDish --> execute
    nodeRecipeCreate --> execute
    execute --> output
```

**bake() Function Flow**

The function implementation handles multiple recipe formats [src/node/api.mjs:327-331]():

- Single operation name as string
- Single operation function
- Array of operation names/functions
- Mixed arrays of names and functions

Sources: [src/node/api.mjs:318-331]()

### Operation Discovery with help

The `help()` function provides operation discovery by searching through operation names and descriptions. It returns configuration objects for matching operations.

The search algorithm [src/node/api.mjs:274-306]():
1. Sanitizes the search term (removes spaces, converts to lowercase)
2. Searches operation names and descriptions
3. Prioritizes exact name matches
4. Returns sorted results with name matches first

Sources: [src/node/api.mjs:250-315]()

## Operation Wrapping System

Each CyberChef operation is wrapped using the `_wrap()` function to create a Node.js-compatible interface. The wrapper handles type conversion, argument transformation, and execution context.

```mermaid
graph TD
    opClass["Operation Class"]
    
    subgraph "_wrap() Process"
        instantiate["new OpClass()"]
        checkAsync["Check if Async"]
        checkFlowControl["Check Flow Control"]
        createWrapper["Create Wrapper Function"]
    end
    
    subgraph "Wrapper Function"
        prepareOp["prepareOp()"]
        transformArgs["transformArgs()"]
        ensureDish["ensureIsDish()"]
        execute["operation.run()"]
        returnDish["new NodeDish()"]
    end
    
    wrappedOp["Wrapped Operation"]
    
    opClass --> instantiate
    instantiate --> checkAsync
    checkAsync --> checkFlowControl
    checkFlowControl --> createWrapper
    
    createWrapper --> prepareOp
    prepareOp --> transformArgs
    prepareOp --> ensureDish
    prepareOp --> execute
    execute --> returnDish
    returnDish --> wrappedOp
```

**Operation Wrapping Process**

The wrapper function includes metadata for operation discovery [src/node/api.mjs:241-245]():
- `opName`: Original operation class name
- `args`: Argument configuration information
- `flowControl`: Boolean indicating flow control capability

Sources: [src/node/api.mjs:175-247]()

## Argument Transformation

The Node.js API supports both array-style and object-style argument specification. The `transformArgs()` function handles conversion between formats.

### Object-Style Arguments

Object-style arguments allow named parameter specification. The system matches keys to argument names using case and space-insensitive matching [src/node/api.mjs:47-52]().

```javascript
// Array style (original)
operation(input, ["value1", "value2", true])

// Object style (Node.js API)
operation(input, {
    "parameter name": "value1",
    "another parameter": "value2",
    "boolean flag": true
})
```

### Argument Type Handling

The transformation handles various argument types and sanitizes inputs [src/node/api.mjs:56-91]():

| Type | Handling |
|------|----------|
| `option` | Selects default if not specified |
| `editableOption` | Handles both string and object formats |
| `toggleString` | Manages string and toggle state |
| `Standard types` | Direct value assignment |

Sources: [src/node/api.mjs:31-93]()

## Type System Integration

The Node.js API integrates with CyberChef's type system through `NodeDish` and automatic type conversion.

```mermaid
graph LR
    subgraph "Input Types"
        string["String"]
        buffer["Buffer"]
        arrayBuffer["ArrayBuffer"]
        file["File"]
        number["Number"]
    end
    
    subgraph "Type Conversion"
        ensureIsDish["ensureIsDish()"]
        nodeDish["NodeDish"]
        getDishType["dish.get(type)"]
    end
    
    subgraph "Operation Processing"
        operation["Operation.run()"]
        result["Result"]
        outputDish["new NodeDish()"]
    end
    
    string --> ensureIsDish
    buffer --> ensureIsDish
    arrayBuffer --> ensureIsDish
    file --> ensureIsDish
    number --> ensureIsDish
    
    ensureIsDish --> nodeDish
    nodeDish --> getDishType
    getDishType --> operation
    operation --> result
    result --> outputDish
```

**Type Conversion Flow**

The `ensureIsDish()` function [src/node/api.mjs:100-110]() ensures all inputs are properly wrapped in `NodeDish` objects. `NodeDish` specifically handles Node.js `Buffer` objects by converting them to `BYTE_ARRAY` format [src/node/NodeDish.mjs:27-30]().

Sources: [src/node/api.mjs:97-126](), [src/node/NodeDish.mjs:15-32]()

## Code Generation System

The Node.js API uses automated code generation to create the main index file with all available operations.

### Generation Process

The `generateNodeIndex.mjs` script [src/node/config/scripts/generateNodeIndex.mjs:1-128]():

1. **Import Operations**: Loads all operations from the core module [src/node/config/scripts/generateNodeIndex.mjs:16]().
2. **Filter Excluded**: Removes operations listed in `excludedOperations.mjs` [src/node/config/scripts/generateNodeIndex.mjs:20]().
3. **Generate Exports**: Creates wrapped versions of included operations [src/node/config/scripts/generateNodeIndex.mjs:68-70]().
4. **Create Chef Object**: Builds the main chef object with all operations [src/node/config/scripts/generateNodeIndex.mjs:64-77]().
5. **Generate Index**: Writes the complete index file to `src/node/index.mjs` [src/node/config/scripts/generateNodeIndex.mjs:124-127]().

### Excluded Operations

Certain operations are excluded from the Node.js API [src/node/config/excludedOperations.mjs:8-24]():

| Category | Operations | Reason |
|----------|------------|---------|
| Flow Control | Fork, Merge, Jump, ConditionalJump, Label, Comment | Better handled with native JS control flow |
| JavaScript Tools | JavaScriptBeautify, JavaScriptMinify, JavaScriptParser | esprima incompatibility with ESM/Node environment |
| UI-Specific | SyntaxHighlighter | Irrelevant in terminal/server context |

Sources: [src/node/config/scripts/generateNodeIndex.mjs:30-127](), [src/node/config/excludedOperations.mjs:8-24]()

## Async Operation Support

The wrapping system automatically detects and handles both synchronous and asynchronous operations.

### Async Detection

The wrapper checks if an operation's `run` method is an `AsyncFunction` [src/node/api.mjs:178-179]():

```javascript
const isAsync = opInstance.run.constructor.name === "AsyncFunction";
```

### Flow Control Operations

Special handling exists for flow control operations like Magic [src/node/api.mjs:196-213](). Unlike standard operations that take data, these receive a state object containing the `dish` and the `opList` [src/node/api.mjs:201-205]().

Sources: [src/node/api.mjs:185-221]()

## Error Handling

The Node.js API provides consistent error handling through specialized error classes and excluded operation messaging.

### Excluded Operation Errors

Operations not available in Node.js throw `ExcludedOperationError` with helpful messages [src/node/api.mjs:340-350](). This occurs when a user attempts to call a function that exists in the browser version but was explicitly excluded in the Node build [src/node/config/scripts/generateNodeIndex.mjs:72-74]().

Sources: [src/node/api.mjs:335-350](), [src/node/config/scripts/generateNodeIndex.mjs:72-74]()

---

# Page: Build and Development

# Build and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/workflows/master.yml](.github/workflows/master.yml)
- [.github/workflows/pull_requests.yml](.github/workflows/pull_requests.yml)
- [.github/workflows/releases.yml](.github/workflows/releases.yml)
- [.nvmrc](.nvmrc)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Gruntfile.js](Gruntfile.js)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/core/config/Categories.json](src/core/config/Categories.json)
- [src/core/config/scripts/newMinorVersion.mjs](src/core/config/scripts/newMinorVersion.mjs)
- [src/core/operations/GetTime.mjs](src/core/operations/GetTime.mjs)
- [src/core/operations/RandomizeColourPalette.mjs](src/core/operations/RandomizeColourPalette.mjs)
- [tests/node/tests/operations.mjs](tests/node/tests/operations.mjs)
- [tests/operations/index.mjs](tests/operations/index.mjs)
- [webpack.config.js](webpack.config.js)

</details>



This document covers CyberChef's build system, development workflow, and deployment processes. It explains how the codebase is compiled from source into deployable artifacts for web browsers, Node.js, and Docker containers. For information about the application architecture and core components, see [Core Architecture](#2). For testing procedures, see [Testing Architecture](#5).

## Build System Architecture

CyberChef uses a multi-layered build system orchestrated by Grunt, with Webpack handling module bundling and Babel providing JavaScript transpilation. The build process supports multiple output targets: web applications, Node.js modules, and standalone packages.

### Build Tool Chain

```mermaid
graph TB
    subgraph "Build_Orchestration"
        Grunt["Grunt_Task_Runner"]
        Scripts["NPM_Scripts"]
    end
    
    subgraph "Compilation_Pipeline"
        Webpack["Webpack_Bundler"]
        Babel["Babel_Transpiler"]
        PostCSS["PostCSS_Processor"]
    end
    
    subgraph "Code_Generation"
        ConfigGen["generateConfig"]
        NodeIndex["generateNodeIndex"]
    end
    
    subgraph "Quality_Tools"
        ESLint["ESLint_Linter"]
        Tests["Test_Runners"]
    end
    
    subgraph "Output_Artifacts"
        WebBuild["Web_Application"]
        NodeBuild["Node.js_Module"]
        StandaloneBuild["Standalone_ZIP"]
        DockerImage["Docker_Image"]
    end
    
    Scripts --> Grunt
    Grunt --> ConfigGen
    Grunt --> Webpack
    Grunt --> ESLint
    
    ConfigGen --> NodeIndex
    
    Webpack --> Babel
    Webpack --> PostCSS
    
    Webpack --> WebBuild
    Webpack --> NodeBuild
    Webpack --> StandaloneBuild
    
    DockerImage --> WebBuild
    
    Grunt --> Tests
    Tests --> WebBuild
```

Sources: [Gruntfile.js:19-58](), [webpack.config.js:40-116](), [package.json:195-212]()

### Core Build Configuration

The build system is configured through several key files:

| File | Purpose | Key Responsibilities |
|------|---------|---------------------|
| `Gruntfile.js` | Main build orchestration | Task definition, workflow coordination [Gruntfile.js:19-58]() |
| `webpack.config.js` | Module bundling configuration | Asset processing, code splitting [webpack.config.js:40-116]() |
| `package.json` | Project configuration | Dependencies, scripts, engine requirements [package.json:1-216]() |

The `Gruntfile.js` defines several primary tasks accessed through npm scripts:

- **`dev`**: A persistent task for development builds with file watching [Gruntfile.js:24-26]().
- **`prod`**: Creates an optimized production-ready build, including linting, zipping, and hashing [Gruntfile.js:28-33]().
- **`node`**: Compiles CyberChef into a single Node.js module [Gruntfile.js:35-39]().
- **`configTests`**: Configures config files in preparation for tests [Gruntfile.js:41-45]().

Sources: [Gruntfile.js:24-59](), [webpack.config.js:40-242](), [package.json:195-212]()

## Development Workflow

### Configuration Generation System

CyberChef employs an automated configuration generation system that scans the operations directory and creates necessary configuration files and module indices. This is critical for maintaining synchronization between operation implementations and the UI/API.

```mermaid
graph LR
    subgraph "Source_Scanning"
        OpFiles["src/core/operations/*.mjs"]
    end
    
    subgraph "Config_Generation"
        ConfigScript["generateConfig"]
        NodeScript["generateNodeIndex"]
    end
    
    subgraph "Generated_Artifacts"
        OpConfig["OperationConfig.json"]
        Categories["Categories.json"]
        OpModules["OpModules.mjs"]
        NodeIndexFile["src/node/index.mjs"]
    end
    
    OpFiles --> ConfigScript
    ConfigScript --> OpConfig
    ConfigScript --> OpModules
    
    OpFiles --> NodeScript
    NodeScript --> NodeIndexFile
    
    Categories --> ConfigScript
```

The configuration generation process runs via `grunt exec` tasks. For example, `exec:generateConfig` and `exec:generateNodeIndex` are standard prerequisites for most build targets [Gruntfile.js:26-45]().

Sources: [Gruntfile.js:24-45](), [src/core/config/Categories.json:1-249]()

### Development Commands

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `npm start` | Start development workflow | `npx grunt dev` [package.json:196]() |
| `npm run build` | Production build | `npx grunt prod` [package.json:197]() |
| `npm test` | Run all tests | `npx grunt configTests` + Node test runners [package.json:200]() |
| `npm run lint` | Code quality check | `npx grunt lint` [package.json:204]() |
| `npm run newop` | Scaffold new operation | `node src/core/config/scripts/newOperation.mjs` [package.json:207]() |

Sources: [package.json:195-212](), [Gruntfile.js:24-59]()

## Module and Dependency Management

### Webpack Configuration Structure

The Webpack configuration handles complex module resolution and asset processing. CyberChef relies on dynamic module loading for operations to keep the initial bundle size manageable.

Key Webpack features:
- **ProvidePlugin**: Polyfills Node.js globals like `Buffer` and `process` for the browser [webpack.config.js:47-56]().
- **Dynamic Entries**: Grunt dynamically identifies module entry points via `listEntryModules()` and updates Webpack config [Gruntfile.js:61-72]().
- **Asset Processing**: Handles WebAssembly (Wasm) and worker scripts for libraries like Tesseract and Node-forge [webpack.config.js:84-104]().
- **Compression**: Generates Gzip and Brotli versions of assets [webpack.config.js:69-83]().

Sources: [webpack.config.js:40-138](), [Gruntfile.js:61-72](), [Gruntfile.js:157-167]()

### Dependency Management

CyberChef has an extensive dependency tree, requiring specific Node.js versions (`>=24 <25`) [package.json:213-215]().

- **Post-install Fixes**: The `postinstall` script runs `fixCryptoApiImports` and `fixSnackbarMarkup` to resolve third-party library issues [package.json:206]().
- **Environment Handling**: Webpack uses `fallback` to provide browser-compatible versions of Node modules like `crypto`, `stream`, and `zlib` [webpack.config.js:122-137]().

Sources: [package.json:96-194](), [package.json:206](), [webpack.config.js:122-137]()

## CI/CD and Deployment

CyberChef uses GitHub Actions for automated validation and deployment. For deep technical details on the pipeline, see [CI/CD and Deployment](#3.2).

### Workflow Implementation Overview

1. **Pull Requests** [.github/workflows/pull_requests.yml:1-75](): Validates changes by running linting, unit tests, a production build, and UI tests using Chrome [pull_requests.yml:48-61]().
2. **Master Branch** [.github/workflows/master.yml:1-73](): Upon merging to master, the site is built, a sitemap is generated [master.yml:45](), and the result is deployed to GitHub Pages [master.yml:65-72]().
3. **Releases** [.github/workflows/releases.yml:1-129](): Triggered by version tags. It publishes the Node.js API to NPM [releases.yml:106-128](), pushes Docker images to GHCR [releases.yml:86-94](), and uploads standalone ZIP artifacts to GitHub [releases.yml:95-104]().

### Docker Deployment

The project provides a Dockerized environment, now using `nginx-unprivileged` for improved security and Kubernetes support [CHANGELOG.md:22](). The container exposes port `8080` [README.md:39]().

Sources: [.github/workflows/pull_requests.yml:1-75](), [.github/workflows/master.yml:1-73](), [.github/workflows/releases.yml:1-129](), [README.md:31-53]()

---

For more detailed information, see the following child pages:
- [Build System and Configuration](#3.1)
- [CI/CD and Deployment](#3.2)

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Gruntfile.js](Gruntfile.js)
- [babel.config.js](babel.config.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/core/Chef.mjs](src/core/Chef.mjs)
- [src/core/ChefWorker.js](src/core/ChefWorker.js)
- [src/core/Ingredient.mjs](src/core/Ingredient.mjs)
- [src/core/Operation.mjs](src/core/Operation.mjs)
- [src/core/Recipe.mjs](src/core/Recipe.mjs)
- [src/core/config/Categories.json](src/core/config/Categories.json)
- [src/core/config/scripts/generateConfig.mjs](src/core/config/scripts/generateConfig.mjs)
- [src/core/config/scripts/generateOpsIndex.mjs](src/core/config/scripts/generateOpsIndex.mjs)
- [src/core/config/scripts/newMinorVersion.mjs](src/core/config/scripts/newMinorVersion.mjs)
- [src/core/operations/GetTime.mjs](src/core/operations/GetTime.mjs)
- [src/core/operations/RandomizeColourPalette.mjs](src/core/operations/RandomizeColourPalette.mjs)
- [src/core/operations/YARARules.mjs](src/core/operations/YARARules.mjs)
- [src/web/HTMLIngredient.mjs](src/web/HTMLIngredient.mjs)
- [src/web/index.js](src/web/index.js)
- [tests/node/tests/operations.mjs](tests/node/tests/operations.mjs)
- [tests/operations/index.mjs](tests/operations/index.mjs)
- [tests/operations/tests/YARA.mjs](tests/operations/tests/YARA.mjs)
- [webpack.config.js](webpack.config.js)

</details>



This document provides a technical deep dive into CyberChef's automated build system, configuration generation processes, and development toolchain. It explains how source code is transformed into deployable artifacts for web browsers, Node.js environments, and standalone distributions using Grunt and Webpack.

## Build System Architecture

CyberChef uses a multi-stage build system orchestrated by Grunt, with Webpack handling module bundling and Babel providing JavaScript transpilation. The system automatically generates configuration files from the operations codebase and produces multiple build targets.

### Build System Overview

```mermaid
graph TB
    subgraph "Source Files"
        ops["src/core/operations/**/*.mjs"]
        core["src/core/"]
        web["src/web/"]
        node["src/node/"]
    end
    
    subgraph "Configuration Generation"
        genConfig["generateConfig.mjs"]
        genOpsIndex["generateOpsIndex.mjs"]
        genNodeIndex["generateNodeIndex.mjs"]
        
        opConfig["OperationConfig.json"]
        categories["Categories.json"]
        modules["config/modules/*.mjs"]
    end
    
    subgraph "Build Tools"
        grunt["Gruntfile.js"]
        webpack["webpack.config.js"]
        babel["babel.config.js"]
    end
    
    subgraph "Build Targets"
        webBuild["build/prod/ (Web App)"]
        nodeBuild["Node.js Module"]
        standalone["CyberChef_vX.X.X.html"]
        zipFile["CyberChef_vX.X.X.zip"]
    end
    
    ops --> genOpsIndex
    genOpsIndex --> ops
    ops --> genConfig
    genConfig --> opConfig
    genConfig --> modules
    categories --> opConfig
    
    opConfig --> grunt
    grunt --> webpack
    grunt --> babel
    
    core --> webpack
    web --> webpack
    node --> genNodeIndex
    
    webpack --> webBuild
    webpack --> standalone
    webBuild --> zipFile
    genNodeIndex --> nodeBuild
```

Sources: [Gruntfile.js:1-434](), [webpack.config.js:1-243](), [package.json:195-212]()

## Grunt Task Runner

Grunt serves as the primary task orchestrator, defining build workflows for development, production, testing, and Node.js targets. The main tasks are defined in `Gruntfile.js` and coordinate the entire build process.

### Core Grunt Tasks

| Task | Purpose | Key Steps |
|------|---------|-----------|
| `dev` | Development build with watch | `clean:dev` → `clean:config` → `exec:generateConfig` → `concurrent:dev` [Gruntfile.js:24-26]() |
| `prod` | Production web build | `eslint` → `clean:prod` → `exec:generateConfig` → `findModules` → `webpack:web` → `copy:standalone` → `zip:standalone` [Gruntfile.js:28-33]() |
| `node` | Node.js module build | `clean:node` → `clean:config` → `exec:generateConfig` → `exec:generateNodeIndex` [Gruntfile.js:35-39]() |
| `configTests` | Prepare test environment | `clean:config` → `clean:nodeConfig` → `exec:generateConfig` → `exec:generateNodeIndex` [Gruntfile.js:41-45]() |

### Build Task Flow

```mermaid
graph LR
    subgraph "Development Flow"
        devStart["`npm start`"]
        devClean["clean:dev"]
        devConfig["exec:generateConfig"]
        devWatch["watch:config"]
        devServer["webpack-dev-server:start"]
    end
    
    subgraph "Production Flow"
        prodStart["`npm run build`"]
        prodLint["eslint"]
        prodClean["clean:prod"]
        prodConfig["exec:generateConfig"]
        prodWebpack["webpack:web"]
        prodCopy["copy:standalone"]
        prodZip["zip:standalone"]
    end
    
    devStart --> devClean
    devClean --> devConfig
    devConfig --> devWatch
    devConfig --> devServer
    
    prodStart --> prodLint
    prodLint --> prodClean
    prodClean --> prodConfig
    prodConfig --> prodWebpack
    prodWebpack --> prodCopy
    prodCopy --> prodZip
```

Sources: [Gruntfile.js:24-58](), [package.json:196-198]()

## Configuration Generation System

CyberChef automatically generates configuration files by scanning the operations directory. This system ensures that all operations are properly registered and categorized without manual maintenance.

### Configuration Generation Scripts

The build system uses three key scripts to generate configurations:

1. **`generateOpsIndex.mjs`** - Scans operations and creates module imports.
2. **`generateConfig.mjs`** - Creates `OperationConfig.json` with operation metadata and individual module files in `src/core/config/modules/`.
3. **`generateNodeIndex.mjs`** - Generates Node.js API entry points and configurations.

### Configuration Generation Flow

```mermaid
graph TB
    subgraph "Input Sources"
        opsDir["src/core/operations/**/*.mjs"]
        categoriesJson["Categories.json"]
    end
    
    subgraph "Generation Scripts"
        genOpsIndex["generateOpsIndex.mjs"]
        genConfig["generateConfig.mjs"]
        genNodeIndex["generateNodeIndex.mjs"]
    end
    
    subgraph "Generated Configs"
        opsIndex["src/core/operations/index.mjs"]
        opConfig["OperationConfig.json"]
        modules["src/core/config/modules/*.mjs"]
        nodeIndex["src/node/index.mjs"]
    end
    
    opsDir --> genOpsIndex
    genOpsIndex --> opsIndex
    
    opsDir --> genConfig
    categoriesJson --> genConfig
    genConfig --> opConfig
    genConfig --> modules
    
    opsDir --> genNodeIndex
    genNodeIndex --> nodeIndex
```

The generation process is triggered by the `exec:generateConfig` task:

```javascript
// From Gruntfile.js [361-370]
generateConfig: {
    command: chainCommands([
        "echo '--- Regenerating config files. ---'",
        "echo [] > src/core/config/OperationConfig.json",
        `node ${nodeFlags} src/core/config/scripts/generateOpsIndex.mjs`,
        `node ${nodeFlags} src/core/config/scripts/generateConfig.mjs`,
        "echo '--- Config scripts finished. ---'"
    ])
}
```

Sources: [Gruntfile.js:361-370](), [src/core/config/Categories.json:1-87](), [Gruntfile.js:35-39]()

## Webpack Build Configuration

Webpack handles module bundling, asset processing, and optimization. The configuration supports multiple entry points and generates separate chunks for dynamic loading of operation modules.

### Module Chunking and Dynamic Imports

CyberChef uses a dynamic loading system for operations to keep the initial bundle size small. The `ChefWorker` loads required modules on demand.

```mermaid
graph TD
    subgraph "Webpack Entry Generation"
        findModules["findModules task"]
        listEntryModules["listEntryModules()"]
    end

    subgraph "Dynamic Loading"
        chefWorker["ChefWorker.js"]
        loadRequired["loadRequiredModules()"]
        importScripts["self.importScripts()"]
    end

    listEntryModules --> findModules
    findModules --> webpackEntries["webpack.config.entry"]
    loadRequired --> chefWorker
    chefWorker --> importScripts
```

- **`listEntryModules`**: Scans `src/core/config/modules/*.mjs` and creates an entry point for each [Gruntfile.js:157-167]().
- **`findModules`**: Updates the Grunt Webpack configuration with these entry points [Gruntfile.js:61-72]().
- **`ChefWorker.loadRequiredModules`**: When a recipe is baked, the worker checks `OperationConfig` to see which module an operation belongs to. If not already loaded in the worker global scope (`OpModules`), it calls `importScripts` to load the corresponding Webpack chunk [src/core/ChefWorker.js:205-220]().

### Key Webpack Features

| Feature | Configuration | Purpose |
|---------|---------------|---------|
| **Polyfills** | `resolve.fallback` | Provides browser versions of Node modules like `buffer`, `crypto`, and `stream` [webpack.config.js:122-137](). |
| **Asset Processing** | `CopyWebpackPlugin` | Copies Tesseract.js workers and WASM files to the assets directory [webpack.config.js:84-104](). |
| **Compression** | `CompressionPlugin` | Generates `.gz` and `.br` (Brotli) versions of all JS, CSS, and HTML files [webpack.config.js:69-83](). |
| **Global Provision** | `ProvidePlugin` | Automatically loads `jquery` as `$`, `loglevel` as `log`, and `Buffer` [webpack.config.js:47-56](). |

Sources: [webpack.config.js:40-242](), [Gruntfile.js:105-151](), [src/core/ChefWorker.js:205-220]()

## Scaffolding New Operations

CyberChef includes a script to automate the creation of new operations, ensuring they follow the correct directory structure and include necessary metadata.

### The `newop` Script

The script is located at `src/core/config/scripts/newOperation.mjs` and can be invoked via NPM:

```bash
npm run newop
```

This script prompts the developer for the operation name and category, then:
1. Creates the operation file in `src/core/operations/`.
2. Adds the operation to `src/core/config/Categories.json`.
3. Scaffolds a basic test file in `tests/operations/tests/`.

Sources: [package.json:207](), [src/core/config/Categories.json:1-87]()

## Build Targets and Outputs

The build system generates multiple distribution formats:

| Target | Output Path | Description |
|--------|-------------|-------------|
| **Web App** | `build/prod/` | Full web application including all assets and modules [Gruntfile.js:115](). |
| **Standalone** | `build/prod/CyberChef_vX.X.X.html` | A single HTML file containing the entire app (excluding some large assets like Tesseract) [Gruntfile.js:32, 92](). |
| **Node.js** | `src/node/index.mjs` | Entry point for using CyberChef as a library in Node.js [package.json:32](). |

### Production Output Structure

```mermaid
graph TD
    build["build/prod/"]
    index["index.html"]
    assets["assets/"]
    modules["modules/"]
    
    build --> index
    build --> assets
    build --> modules
    
    assets --> mainJs["main.js"]
    assets --> mainCss["main.css"]
    assets --> vendor["tesseract/, forge/"]
    
    modules --> opModules["*.js (Chunked Operations)"]
```

Sources: [Gruntfile.js:107-151](), [webpack.config.js:41-45](), [package.json:31-34]()

## Babel Transpilation

Babel ensures that modern JavaScript code runs on older browsers. CyberChef targets browsers like Chrome >= 50 and Firefox >= 38 [package.json:36-40]().

The configuration uses `@babel/preset-env` with `core-js` version 3 for polyfilling [package.json:45, 61](). It is configured to preserve ES modules for Webpack's tree-shaking while transforming syntax like dynamic imports and class properties [package.json:42-46]().

Sources: [package.json:36-46](), [webpack.config.js:143-153]()

---

# Page: CI/CD and Deployment

# CI/CD and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/operation-request.md](.github/ISSUE_TEMPLATE/operation-request.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/master.yml](.github/workflows/master.yml)
- [.github/workflows/pull_requests.yml](.github/workflows/pull_requests.yml)
- [.github/workflows/releases.yml](.github/workflows/releases.yml)
- [.nvmrc](.nvmrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [src/core/errors/index.mjs](src/core/errors/index.mjs)
- [src/core/operations/AvroToJSON.mjs](src/core/operations/AvroToJSON.mjs)
- [src/core/operations/BSONDeserialise.mjs](src/core/operations/BSONDeserialise.mjs)
- [src/core/operations/BSONSerialise.mjs](src/core/operations/BSONSerialise.mjs)
- [src/core/operations/FromMessagePack.mjs](src/core/operations/FromMessagePack.mjs)
- [src/core/operations/ParseObjectIDTimestamp.mjs](src/core/operations/ParseObjectIDTimestamp.mjs)
- [src/core/operations/ToMessagePack.mjs](src/core/operations/ToMessagePack.mjs)
- [tests/operations/tests/AvroToJSON.mjs](tests/operations/tests/AvroToJSON.mjs)
- [tests/operations/tests/ParseObjectIDTimestamp.mjs](tests/operations/tests/ParseObjectIDTimestamp.mjs)

</details>



This document covers CyberChef's continuous integration, continuous deployment, and containerization systems. It details the GitHub Actions workflows that handle automated testing, building, and deployment processes, as well as the Docker containerization strategy used for production deployments.

For information about the underlying build system and configuration that these workflows utilize, see [Build System and Configuration](3.1). For details about the testing infrastructure that these workflows execute, see [Testing Architecture](5).

## CI/CD Pipeline Overview

CyberChef uses GitHub Actions for its CI/CD pipeline, with different workflows handling various stages of the development and release process. The system follows a standard branching strategy with separate workflows for pull requests, master branch commits, and tagged releases.

### CI/CD Workflow Architecture

```mermaid
graph TB
    subgraph "Development Workflows"
        PR["pull_requests.yml<br/>PR Validation"]
        MASTER["master.yml<br/>Master Build & Deploy"]
        RELEASE["releases.yml<br/>Release & Publish"]
    end
    
    subgraph "Build Stages"
        LINT["Lint Check<br/>npx grunt lint"]
        UNITTEST["Unit Tests<br/>npm test"]
        PRODBUILD["Production Build<br/>npx grunt prod"]
        UITEST["UI Tests<br/>npx grunt testui"]
    end
    
    subgraph "Docker Build Process"
        DOCKERFILE["Dockerfile<br/>Multi-stage Build"]
        DOCKERBX["docker/setup-buildx-action<br/>Multi-platform Images"]
        GHCR["GitHub Container Registry<br/>Image Storage"]
    end
    
    subgraph "Deployment Targets"
        GHPAGES["GitHub Pages<br/>Web Deployment"]
        NPM["NPM Registry<br/>Package Distribution"]
        RELEASES["GitHub Releases<br/>Asset Distribution"]
    end
    
    PR --> LINT
    PR --> UNITTEST
    PR --> PRODBUILD
    PR --> DOCKERFILE
    PR --> UITEST
    
    MASTER --> LINT
    MASTER --> UNITTEST
    MASTER --> PRODBUILD
    MASTER --> UITEST
    MASTER --> GHPAGES
    
    RELEASE --> LINT
    RELEASE --> UNITTEST
    RELEASE --> PRODBUILD
    RELEASE --> UITEST
    RELEASE --> DOCKERBX
    RELEASE --> GHCR
    RELEASE --> NPM
    RELEASE --> RELEASES
    
    DOCKERBX --> DOCKERFILE
```

Sources: [.github/workflows/pull_requests.yml:1-75](), [.github/workflows/master.yml:1-73](), [.github/workflows/releases.yml:1-129]()

## Pull Request Workflow

The `pull_requests.yml` workflow validates incoming changes by running the complete test suite and build process without deploying. This ensures code quality and prevents regressions from being merged.

### Pull Request Pipeline Stages

| Stage | Command | Purpose |
|-------|---------|---------|
| Setup | `npm ci && npm run setheapsize` | Clean install and configure memory |
| Lint | `npx grunt lint` | Code style and syntax validation |
| Unit Tests | `npm test && npm run testnodeconsumer` | Core and Node consumer testing |
| Production Build | `npx grunt prod` | Verify buildability |
| UI Tests | `npx grunt testui` | End-to-end browser testing with Puppeteer |
| Docker Build | `docker/build-push-action` | Validate containerization |

The workflow uses conditional execution with `if: success()` to ensure each stage only runs if previous stages pass, providing fast failure feedback to developers.

```mermaid
graph LR
    subgraph "Pull Request Triggers"
        SYNC["synchronize"]
        OPEN["opened"]
        REOPEN["reopened"]
    end
    
    subgraph "Validation Pipeline"
        CHECKOUT["actions/checkout@v6.0.2"]
        NODESETUP["actions/setup-node@v6.4.0<br/>Node 24"]
        INSTALL["npm ci"]
        HEAP["npm run setheapsize"]
    end
    
    subgraph "Quality Gates"
        LINTGATE["npx grunt lint"]
        TESTGATE["npm test<br/>npm run testnodeconsumer"]
        BUILDGATE["npx grunt prod"]
        UIGATE["xvfb-run npx grunt testui"]
        DOCKERGATE["Production Image Build"]
    end
    
    SYNC --> CHECKOUT
    OPEN --> CHECKOUT
    REOPEN --> CHECKOUT
    
    CHECKOUT --> NODESETUP
    NODESETUP --> INSTALL
    INSTALL --> HEAP
    
    HEAP --> LINTGATE
    LINTGATE --> TESTGATE
    TESTGATE --> BUILDGATE
    BUILDGATE --> UIGATE
    UIGATE --> DOCKERGATE
```

Sources: [.github/workflows/pull_requests.yml:1-75](), [.github/workflows/pull_requests.yml:23-26](), [.github/workflows/pull_requests.yml:29-35](), [.github/workflows/pull_requests.yml:51-60](), [.github/workflows/pull_requests.yml:62-75]()

## Master Branch Workflow

The `master.yml` workflow handles continuous deployment to GitHub Pages when changes are pushed to the `master` branch. It includes the same validation steps as the PR workflow plus deployment-specific tasks.

### Master Branch Deployment Process

The master workflow adds several deployment-specific steps:

- **Sitemap Generation**: `npx grunt exec:sitemap` creates search engine optimization files.
- **GitHub Pages Preparation**: `npx grunt copy:ghPages` prepares static files for deployment.
- **Conditional Deployment**: Only deploys when running on the actual master branch and all tests pass.

The workflow uses the `crazy-max/ghaction-github-pages@v5.0.0` action to deploy the contents of `./build/prod` to the `gh-pages` branch.

Sources: [.github/workflows/master.yml:44-46](), [.github/workflows/master.yml:61-63](), [.github/workflows/master.yml:65-73]()

## Release Workflow

The `releases.yml` workflow is the most comprehensive, handling tagged releases by building, testing, containerizing, and publishing CyberChef to multiple distribution channels.

### Multi-Platform Docker Build

The release workflow uses `docker/setup-buildx-action` and `docker/build-push-action` to create multi-platform Docker images supporting `linux/amd64`, `linux/arm64`, and `linux/arm/v7`.

```mermaid
graph TB
    subgraph "Release Triggers"
        TAG["Git Tag (v*)"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "Container Registry Setup"
        REGISTRY["REGISTRY: ghcr.io"]
        REGUSER["REGISTRY_USER: actor"]
        IMAGE["IMAGE_NAME: repository"]
    end
    
    subgraph "Multi-Platform Build"
        METADATA["docker/metadata-action<br/>Semver Tags"]
        BUILDX["docker/build-push-action<br/>Multi-architecture"]
        PLATFORMS["amd64, arm64, arm/v7"]
    end
    
    subgraph "Distribution Channels"
        GHCR["GitHub Container Registry"]
        GHREL["GitHub Releases ZIP"]
        NPM["NPM Registry"]
    end
    
    TAG --> REGISTRY
    MANUAL --> REGISTRY
    
    REGISTRY --> METADATA
    METADATA --> BUILDX
    BUILDX --> PLATFORMS
    
    BUILDX --> GHCR
    GHREL --> TAG
    NPM --> TAG
```

Sources: [.github/workflows/releases.yml:6-7](), [.github/workflows/releases.yml:12-16](), [.github/workflows/releases.yml:63-94]()

### Release Asset Management

The release workflow creates three types of distribution artifacts:

| Asset Type | Location | Purpose |
|------------|----------|---------|
| Container Images | `ghcr.io` | Docker deployment (latest, major, minor, version tags) |
| ZIP Archives | GitHub Releases | Static file distribution (bundled production build) |
| NPM Package | NPM Registry | Node.js integration via `npm publish` |

The `svenstaro/upload-release-action@v2` uploads build artifacts from `build/prod/*.zip` with automatic changelog links to the GitHub release page.

Sources: [.github/workflows/releases.yml:74-77](), [.github/workflows/releases.yml:86-94](), [.github/workflows/releases.yml:95-104](), [.github/workflows/releases.yml:106-128]()

## Docker Containerization

CyberChef uses a multi-stage `Dockerfile` optimized for both build efficiency and runtime performance.

### Multi-Stage Build Process

```mermaid
graph TB
    subgraph "Stage 1: builder (node:24-alpine)"
        BPLAT["--platform=$BUILDPLATFORM"]
        COPYDEPS["COPY package.json package-lock.json"]
        NPMCI["npm ci --ignore-scripts"]
        COPYALL["COPY . ."]
        POSTINSTALL["npm run postinstall (grunt)"]
        BUILD["npm run build"]
    end
    
    subgraph "Stage 2: cyberchef (nginx-unprivileged)"
        NGINXCOPY["COPY --from=builder<br/>/app/build/prod → /usr/share/nginx/html/"]
        SERVE["Static Nginx Server"]
    end
    
    BPLAT --> COPYDEPS
    COPYDEPS --> NPMCI
    NPMCI --> COPYALL
    COPYALL --> POSTINSTALL
    POSTINSTALL --> BUILD
    BUILD --> NGINXCOPY
    NGINXCOPY --> SERVE
```

The Dockerfile implements several optimization strategies:
- **Platform Compatibility**: Uses `--platform=$BUILDPLATFORM` for the builder stage to avoid issues with `chromedriver` during multi-platform builds.
- **Dependency Layer Caching**: `package.json` files are copied and installed with `--ignore-scripts` before the rest of the source code.
- **Unprivileged Execution**: Uses `nginxinc/nginx-unprivileged:stable-alpine` as the base for the final image to enhance security.

Sources: [Dockerfile:7](), [Dockerfile:11-16](), [Dockerfile:21-25](), [Dockerfile:30-34]()

## Dependency Management

CyberChef uses Dependabot to maintain up-to-date dependencies while managing the risks of major version breaking changes.

### Dependabot Configuration

- **NPM Updates**: Checked weekly on Fridays.
- **Version Strategy**: Minor and patch versions are automatically updated and grouped into `patch-updates` and `minor-updates` PRs.
- **Exclusions**: Major version updates for specific sensitive packages (e.g., `jimp`, `bootstrap`, `eslint`) are ignored to be handled manually.
- **GitHub Actions & Docker**: Also monitored weekly for updates.

Sources: [.github/dependabot.yml:10-21](), [.github/dependabot.yml:24-43](), [.github/dependabot.yml:44-61](), [.github/dependabot.yml:63-96]()

## Environment Configuration

All workflows share common environment setup patterns:

### Node.js Environment Setup

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Node Version | `24` | Current active LTS version used across all environments. |
| Memory Management | `npm run setheapsize` | Increases `max-old-space-size` for memory-intensive Grunt tasks. |
| Chrome Setup | `chrome@148` | Specific Puppeteer browser version installed for UI tests. |
| Virtual Display | `xvfb-run` | Required for running browser-based tests in headless CI environments. |

Sources: [.nvmrc:1](), [.github/workflows/releases.yml:30](), [.github/workflows/releases.yml:36](), [.github/workflows/releases.yml:53](), [.github/workflows/releases.yml:61]()

---

# Page: Operations System

# Operations System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Gruntfile.js](Gruntfile.js)
- [babel.config.js](babel.config.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/core/Chef.mjs](src/core/Chef.mjs)
- [src/core/ChefWorker.js](src/core/ChefWorker.js)
- [src/core/Ingredient.mjs](src/core/Ingredient.mjs)
- [src/core/Operation.mjs](src/core/Operation.mjs)
- [src/core/Recipe.mjs](src/core/Recipe.mjs)
- [src/core/config/Categories.json](src/core/config/Categories.json)
- [src/core/config/scripts/generateConfig.mjs](src/core/config/scripts/generateConfig.mjs)
- [src/core/config/scripts/generateOpsIndex.mjs](src/core/config/scripts/generateOpsIndex.mjs)
- [src/core/config/scripts/newMinorVersion.mjs](src/core/config/scripts/newMinorVersion.mjs)
- [src/core/operations/GetTime.mjs](src/core/operations/GetTime.mjs)
- [src/core/operations/RandomizeColourPalette.mjs](src/core/operations/RandomizeColourPalette.mjs)
- [src/core/operations/YARARules.mjs](src/core/operations/YARARules.mjs)
- [src/web/HTMLIngredient.mjs](src/web/HTMLIngredient.mjs)
- [src/web/index.js](src/web/index.js)
- [tests/node/tests/operations.mjs](tests/node/tests/operations.mjs)
- [tests/operations/index.mjs](tests/operations/index.mjs)
- [tests/operations/tests/YARA.mjs](tests/operations/tests/YARA.mjs)
- [webpack.config.js](webpack.config.js)

</details>



CyberChef provides over 300 operations spanning cryptography, data encoding, file analysis, network protocols, and text processing. This document provides an overview of the operation system architecture and the major categories of transformations available.

The operations system is built around a modular architecture where each operation is a self-contained transformation that can be chained together in recipes. Operations range from simple text encoding to complex cryptographic algorithms and file format analysis.

For detailed information about operation structure and UI, see [Operation Structure and UI](#4.1). For information about how operations are executed together, see [Data Processing Engine](#2.1).

## Operation Architecture Overview

Operations in CyberChef are built around a base `Operation` class that defines a consistent interface for data transformations. Each operation declares its input/output types, configuration parameters (called "ingredients"), and core transformation logic.

### Core Operation Structure

```mermaid
graph TD
    Operation["Operation Base Class"] --> Components["Core Components"]
    
    Components --> Name["name: Display name"]
    Components --> Module["module: Category grouping"]  
    Components --> Types["inputType/outputType: Data types"]
    Components --> Args["args[]: Configuration parameters"]
    Components --> Run["run(): Transformation logic"]
    
    Operation --> Categories["Operation Categories"]
    Categories --> Crypto["Cryptographic Operations<br/>AES, DES, RSA, Hashing"]
    Categories --> DataFormat["Data Format Operations<br/>Base64, Hex, JSON, XML"]
    Categories --> FileAnalysis["File Analysis Operations<br/>Extract, Parse, Detect"]
    Categories --> Network["Network Operations<br/>DNS, HTTP, IP analysis"]
    Categories --> Text["Text Processing<br/>Regex, Search, Transform"]
```

The operation system supports diverse transformation types, from simple text encoding to complex cryptographic operations and file format analysis.

Sources: [src/core/Operation.mjs:9-34](), [tests/node/tests/operations.mjs:23-36]()

## Major Operation Categories

CyberChef organizes operations into logical categories based on their functionality. Each category contains dozens of related operations that work with similar data types or solve related problems.

### Cryptographic Operations

Modern and historical cryptographic algorithms for encryption, decryption, and key derivation.

```mermaid
graph TD
    CryptoOps["Cryptographic Operations"] --> Modern["Modern Algorithms"]
    CryptoOps --> Historic["Historic Ciphers"]
    CryptoOps --> Hashing["Hashing Functions"]
    CryptoOps --> KeyDerivation["Key Derivation"]
    
    Modern --> AES["AES Encrypt/Decrypt<br/>AESDecrypt, AESEncrypt"]
    Modern --> Blowfish["blowfishEncrypt<br/>blowfishDecrypt"]
    Modern --> DES["DESEncrypt, DESDecrypt<br/>tripleDESEncrypt"]
    
    Historic --> ROT13["ROT13, Caesar Cipher"]
    Historic --> Atbash["atbashCipher"]
    Historic --> Affine["affineCipherEncode<br/>affineCipherDecode"]
    
    Hashing --> Standard["MD5, SHA1, SHA256<br/>SHA3, BLAKE2"]
    Hashing --> Specialized["HMAC, PBKDF2<br/>Argon2, bcrypt"]
```

Examples include `AESDecrypt`, `blowfishEncrypt`, `MD5`, `SHA256`, `HMAC`, `bcrypt`, and `scrypt` operations.

Sources: [src/core/config/Categories.json:89-174](), [tests/node/tests/operations.mjs:72-84](), [tests/node/tests/operations.mjs:186-214]()

### Data Format Operations

Operations for encoding, decoding, and converting between different data representations.

```mermaid
graph TD
    DataFormat["Data Format Operations"] --> TextEncoding["Text Encoding"]
    DataFormat --> BinaryFormat["Binary Formats"]
    DataFormat --> Structured["Structured Data"]
    
    TextEncoding --> Base64["toBase64, fromBase64"]
    TextEncoding --> Hex["toHex, fromHex"]
    TextEncoding --> URL["URL Encode/Decode"]
    
    BinaryFormat --> BCD["toBCD, fromBCD"]
    BinaryFormat --> Binary["fromBinary, toBinary"]
    BinaryFormat --> Decimal["fromDecimal, toDecimal"]
    
    Structured --> JSON["JSONBeautify, JSONMinify"]
    Structured --> XML["XMLBeautify, XMLMinify"]
    Structured --> BSON["BSONSerialise, BSONDeserialise"]
```

Examples include `toBase64`, `fromHex`, `JSONBeautify`, `URLDecode`, and format conversion operations.

Sources: [src/core/config/Categories.json:7-87](), [tests/node/tests/operations.mjs:33-34](), [tests/node/tests/operations.mjs:216-221]()

### File Analysis Operations

Operations for analyzing file formats, extracting metadata, and detecting file types.

```mermaid
graph TD
    FileAnalysis["File Analysis Operations"] --> Detection["File Type Detection"]
    FileAnalysis --> Extraction["Data Extraction"]
    FileAnalysis --> Metadata["Metadata Analysis"]
    
    Detection --> MagicBytes["scanForEmbeddedFiles<br/>File signature detection"]
    Detection --> FileType["Detect File Type"]
    
    Extraction --> Archives["Extract archive contents"]
    Extraction --> Embedded["Extract embedded files"]
    
    Metadata --> EXIF["removeEXIF<br/>Extract image metadata"]
    Metadata --> Headers["Parse file headers"]
```

Examples include `scanForEmbeddedFiles`, `removeEXIF`, and various file format parsers like `ELF Info`.

Sources: [src/core/config/Categories.json:284-332](), [tests/operations/index.mjs:70-78]()

### Network Operations

Operations for analyzing network protocols, parsing network data, and performing network-related transformations.

```mermaid
graph TD
    NetworkOps["Network Operations"] --> DNS["DNS Operations"]
    NetworkOps --> HTTP["HTTP Analysis"]
    NetworkOps --> IPAnalysis["IP Address Analysis"]
    
    DNS --> DNSLookup["DNS over HTTPS<br/>DNS queries"]
    
    HTTP --> Headers["Parse HTTP headers"]
    HTTP --> Cookies["Cookie analysis"]
    
    IPAnalysis --> IPFormat["changeIPFormat<br/>IP format conversion"]
    IPAnalysis --> SubnetCalc["Subnet calculations"]
    IPAnalysis --> NetBIOS["decodeNetBIOSName"]
```

Examples include `DNS over HTTPS`, `changeIPFormat`, and `decodeNetBIOSName` operations.

Sources: [src/core/config/Categories.json:247-282](), [tests/node/tests/operations.mjs:48-50]()

## Text Processing and Analysis Operations

Operations for manipulating, analyzing, and transforming text data.

```mermaid
graph TD
    TextOps["Text Processing Operations"] --> StringOps["String Manipulation"]
    TextOps --> RegexOps["Regular Expressions"]
    TextOps --> Analysis["Text Analysis"]
    TextOps --> Extraction["Data Extraction"]
    
    StringOps --> CaseOps["toCamelCase, toKebabCase<br/>toSnakeCase"]
    StringOps --> Escape["escapeString<br/>escapeUnicodeCharacters"]
    StringOps --> LineOps["addLineNumbers<br/>Sort, Reverse"]
    
    RegexOps --> FindReplace["findReplace"]
    RegexOps --> RegexMatch["regularExpression"]
    RegexOps --> Filter["filter operations"]
    
    Analysis --> Stats["Frequency analysis<br/>entropy, chiSquare"]
    Analysis --> Diff["diff operations"]
    Analysis --> Checksum["CRC, Adler32<br/>fletcher8Checksum"]
    
    Extraction --> ExtractData["extractDates<br/>Extract IP, Email, URLs"]
    Extraction --> Parse["Parse timestamps<br/>parseDateTime"]
```

Examples include `findReplace`, `entropy`, `extractDates`, `frequencyDistribution`, and `chiSquare` operations.

Sources: [src/core/config/Categories.json:334-432](), [tests/node/tests/operations.mjs:62-65](), [tests/node/tests/operations.mjs:67-70]()

## Specialized Operation Categories

### Mathematical and Utility Operations

```mermaid
graph TD
    MathUtils["Mathematical & Utility Operations"] --> Math["Mathematical Operations"]
    MathUtils --> Conversion["Unit Conversion"] 
    MathUtils --> Comparison["Comparison Operations"]
    
    Math --> Arithmetic["ADD, divide<br/>Basic arithmetic"]
    Math --> Bitwise["bitShiftLeft, bitShiftRight<br/>XOR, AND, OR"]
    
    Conversion --> Units["convertArea, convertMass<br/>convertSpeed, convertDistance"]
    Conversion --> DataUnits["convertDataUnits"]
    
    Comparison --> HashCompare["compareCTPHHashes<br/>compareSSDEEPHashes"]
    Comparison --> TextCompare["countOccurrences<br/>String comparison"]
```

Examples include `ADD`, `XOR`, `divide`, `convertArea`, and `compareCTPHHashes` operations.

Sources: [src/core/config/Categories.json:213-245](), [tests/node/tests/operations.mjs:44-60](), [tests/node/tests/operations.mjs:120-128]()

### Security and Analysis Tools

Advanced security analysis operations including YARA rules, vulnerability scanning, and specialized analysis tools.

```mermaid
graph TD
    SecurityOps["Security & Analysis Operations"] --> PatternMatch["Pattern Matching"]
    SecurityOps --> Forensics["Digital Forensics"]
    SecurityOps --> Validation["Data Validation"]
    
    PatternMatch --> YARA["YARARules<br/>Pattern detection"]
    PatternMatch --> Strings["strings operation<br/>Extract readable strings"]
    
    Forensics --> HashAnalysis["analyzeHash<br/>Hash identification"]
    Forensics --> FileCarving["File carving operations"]
    
    Validation --> UUID["generateUUID, analyseUUID"]
    Validation --> Checksums["CTPH, SSDEEP<br/>Integrity verification"]
```

Examples include `YARARules`, `analyzeHash`, `analyseUUID`, `CTPH`, and `strings` operations.

Sources: [src/core/config/Categories.json:434-450](), [tests/node/tests/operations.mjs:103-118](), [tests/operations/index.mjs:20-21]()

## Operation Configuration and Parameters

Operations use an "ingredient" system to define their configuration parameters. These ingredients automatically generate appropriate UI controls and handle parameter validation.

### Parameter Types and UI Controls

```mermaid
graph TD
    Ingredients["Operation Ingredients"] --> ParamTypes["Parameter Types"]
    
    ParamTypes --> BasicTypes["Basic Input Types"]
    ParamTypes --> SelectTypes["Selection Types"]
    ParamTypes --> AdvancedTypes["Advanced Types"]
    
    BasicTypes --> StringInput["string: Text input fields"]
    BasicTypes --> NumberInput["number: Numeric input"]
    BasicTypes --> BooleanInput["boolean: Checkboxes"]
    BasicTypes --> TextArea["text: Multi-line textarea"]
    
    SelectTypes --> OptionSelect["option: Dropdown selection"]
    SelectTypes --> EditableOption["editableOption: Editable dropdown"]
    SelectTypes --> PopulateOption["populateOption: Auto-populate"]
    
    AdvancedTypes --> ToggleString["toggleString: Multi-format input"]
    AdvancedTypes --> ArgSelector["argSelector: Conditional parameters"]
```

### Example Operation Configurations

| Operation | Key Parameters | Parameter Types |
|-----------|----------------|-----------------|
| `AESDecrypt` | Key, IV, Mode | toggleString, toggleString, option |
| `Bifid Cipher Encode` | Keyword | string |
| `Bcrypt` | Rounds | number |
| `YARARules` | Rules | text |

Sources: [src/web/HTMLIngredient.mjs:54-161](), [tests/node/tests/operations.mjs:72-84](), [tests/node/tests/operations.mjs:136-141](), [src/core/operations/YARARules.mjs:29-67]()

## Runtime Operation Execution

### Recipe Integration

Operations are executed within the context of a `Recipe`, which manages the sequence of transformations and data flow between operations.

```mermaid
sequenceDiagram
    participant Recipe as "Recipe"
    participant OpList as "opList[]"
    participant Operation as "Operation Instance"
    participant Dish as "Dish (Data Container)"
    
    Recipe->>Recipe: _hydrateOpList()
    Recipe->>OpList: Load operation modules
    OpList-->>Recipe: Hydrated operations
    
    loop For each operation
        Recipe->>Operation: Check disabled/breakpoint
        Recipe->>Dish: dish.get(op.inputType)
        Dish-->>Recipe: Formatted input
        Recipe->>Operation: op.run(input, args)
        Operation-->>Recipe: Output data
        Recipe->>Dish: dish.set(output, op.outputType)
    end
```

Sources: [src/core/Recipe.mjs:61-84](), [src/core/Recipe.mjs:183-234]()

### Error Handling

The operations system includes structured error handling through `OperationError` for user-facing errors and graceful degradation.

```mermaid
graph TD
    OpRun["Operation.run()"] --> TryCatch["try/catch block"]
    TryCatch --> OperationError["OperationError<br/>User-facing message"]
    TryCatch --> DishError["DishError<br/>Data type issue"]
    TryCatch --> GenericError["Generic Error<br/>Unexpected failure"]
    
    OperationError --> DisplayError["Display to user"]
    DishError --> DisplayError
    GenericError --> EnhanceError["Add operation context"]
    EnhanceError --> DisplayError
```

Sources: [src/core/Recipe.mjs:235-254](), [src/core/errors/OperationError.mjs:8-10]()

## UI Integration

### Operation Rendering

Operations are rendered in the web UI through `HTMLOperation` and `HTMLIngredient` classes that convert operation definitions into interactive form elements.

```mermaid
graph TD
    Operation["Operation Definition"] --> HTMLOperation["HTMLOperation"]
    HTMLOperation --> OperationHTML["Operation HTML Container"]
    
    ArgsArray["args[]"] --> HTMLIngredient["HTMLIngredient instances"]
    HTMLIngredient --> FormControls["HTML Form Controls"]
    
    OperationHTML --> OpTitle["Operation Title"]
    OperationHTML --> Ingredients["Ingredients Container"]
    OperationHTML --> RecipeIcons["Recipe Icons"]
    
    Ingredients --> FormControls
    FormControls --> TextInputs["Text Inputs"]
    FormControls --> Dropdowns["Select Dropdowns"]  
    FormControls --> Checkboxes["Boolean Checkboxes"]
    FormControls --> Textareas["Multi-line Text"]
```

Sources: [src/web/HTMLIngredient.mjs:49-161](), [src/web/index.js:19-21]()

### Operation State Management

Operation state changes in the UI trigger recipe execution through the application's event handling system.

```mermaid
sequenceDiagram
    participant User as "User Interaction"
    participant HTMLIngredient as "HTMLIngredient"
    participant App as "App / Manager"
    participant ChefWorker as "ChefWorker"
    participant Recipe as "Recipe"
    
    User->>HTMLIngredient: Change ingredient value
    HTMLIngredient->>App: Update State
    App->>ChefWorker: postMessage({action: 'bake'})
    ChefWorker->>Recipe: execute(dish)
```

Sources: [src/core/ChefWorker.js:53-56](), [src/core/ChefWorker.js:98-133](), [src/web/HTMLIngredient.mjs:21-41]()

---

# Page: Operation Structure and UI

# Operation Structure and UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [babel.config.js](babel.config.js)
- [src/core/Chef.mjs](src/core/Chef.mjs)
- [src/core/ChefWorker.js](src/core/ChefWorker.js)
- [src/core/Ingredient.mjs](src/core/Ingredient.mjs)
- [src/core/Operation.mjs](src/core/Operation.mjs)
- [src/core/Recipe.mjs](src/core/Recipe.mjs)
- [src/core/config/scripts/generateConfig.mjs](src/core/config/scripts/generateConfig.mjs)
- [src/core/config/scripts/generateOpsIndex.mjs](src/core/config/scripts/generateOpsIndex.mjs)
- [src/core/lib/FlowControl.mjs](src/core/lib/FlowControl.mjs)
- [src/core/operations/Comment.mjs](src/core/operations/Comment.mjs)
- [src/core/operations/ConditionalJump.mjs](src/core/operations/ConditionalJump.mjs)
- [src/core/operations/DecodeNetBIOSName.mjs](src/core/operations/DecodeNetBIOSName.mjs)
- [src/core/operations/EncodeNetBIOSName.mjs](src/core/operations/EncodeNetBIOSName.mjs)
- [src/core/operations/EscapeString.mjs](src/core/operations/EscapeString.mjs)
- [src/core/operations/Filter.mjs](src/core/operations/Filter.mjs)
- [src/core/operations/FindReplace.mjs](src/core/operations/FindReplace.mjs)
- [src/core/operations/Fork.mjs](src/core/operations/Fork.mjs)
- [src/core/operations/Head.mjs](src/core/operations/Head.mjs)
- [src/core/operations/Jump.mjs](src/core/operations/Jump.mjs)
- [src/core/operations/Label.mjs](src/core/operations/Label.mjs)
- [src/core/operations/Merge.mjs](src/core/operations/Merge.mjs)
- [src/core/operations/OffsetChecker.mjs](src/core/operations/OffsetChecker.mjs)
- [src/core/operations/Register.mjs](src/core/operations/Register.mjs)
- [src/core/operations/Return.mjs](src/core/operations/Return.mjs)
- [src/core/operations/Split.mjs](src/core/operations/Split.mjs)
- [src/core/operations/Subsection.mjs](src/core/operations/Subsection.mjs)
- [src/core/operations/YARARules.mjs](src/core/operations/YARARules.mjs)
- [src/web/HTMLCategory.mjs](src/web/HTMLCategory.mjs)
- [src/web/HTMLIngredient.mjs](src/web/HTMLIngredient.mjs)
- [src/web/HTMLOperation.mjs](src/web/HTMLOperation.mjs)
- [src/web/index.js](src/web/index.js)
- [src/web/stylesheets/components/_button.css](src/web/stylesheets/components/_button.css)
- [src/web/stylesheets/components/_list.css](src/web/stylesheets/components/_list.css)
- [src/web/stylesheets/utils/_general.css](src/web/stylesheets/utils/_general.css)
- [src/web/waiters/OperationsWaiter.mjs](src/web/waiters/OperationsWaiter.mjs)
- [src/web/waiters/RecipeWaiter.mjs](src/web/waiters/RecipeWaiter.mjs)
- [tests/operations/tests/Comment.mjs](tests/operations/tests/Comment.mjs)
- [tests/operations/tests/Fork.mjs](tests/operations/tests/Fork.mjs)
- [tests/operations/tests/Subsection.mjs](tests/operations/tests/Subsection.mjs)
- [tests/operations/tests/YARA.mjs](tests/operations/tests/YARA.mjs)

</details>



This document explains how CyberChef operations are structured as code entities and how they are rendered and managed in the web user interface. It covers the core `Operation` and `Ingredient` classes, the UI rendering system that converts operation definitions into interactive HTML forms, and the recipe management system that handles operation lifecycle within the recipe editor.

## Operation Structure

CyberChef operations are implemented as classes that extend the base `Operation` class. Each operation defines its metadata, arguments (called "ingredients"), and processing logic.

### Core Operation Architecture

```mermaid
classDiagram
    class Operation {
        +number _inputType
        +number _outputType
        +boolean _breakpoint
        +boolean _disabled
        +boolean _flowControl
        +Ingredient[] _ingList
        +run(input, args)
        +present(data, args)
        +highlight(pos, args)
        +addIngredient(ingredient)
        +set args(conf)
        +get config()
    }
    
    class Ingredient {
        +string name
        +string type
        +* _value
        +string hint
        +boolean disabled
        +prepare(data, type)$
    }
    
    class HTMLIngredient {
        +string id
        +number ingId
        +App app
        +Manager manager
        +toHtml() string
    }
    
    Operation "1" --> "0..*" Ingredient : contains
    Ingredient "1" --> "1" HTMLIngredient : renders_to
    
    class Subsection {
        +constructor()
        +run(state)
    }
    
    class Fork {
        +constructor() 
        +run(state)
    }
    
    Operation <|-- Subsection
    Operation <|-- Fork
```

Sources: [src/core/Operation.mjs:14-35](), [src/core/Ingredient.mjs:14-39](), [src/web/HTMLIngredient.mjs:12-41](), [src/core/operations/Subsection.mjs:14-51](), [src/core/operations/Fork.mjs:14-48]()

### Operation Definition Pattern

Operations follow a consistent structure pattern where the constructor sets metadata and arguments. The `args` property is an array of configuration objects that the base `Operation` class converts into `Ingredient` instances.

| Property | Purpose | Example |
|----------|---------|---------|
| `name` | Display name in UI | `"Subsection"` |
| `module` | Logical grouping for loading | `"Default"` |
| `description` | Help text with HTML | `"Select a part of the input data..."` |
| `inputType` | Expected input data type (as string) | `"string"` |
| `outputType` | Produced output data type (as string) | `"string"` |
| `flowControl` | Indicates special recipe execution logic | `true` |
| `args` | Array of ingredient configurations | `[{name: "Section (regex)", type: "string", ...}]` |

Sources: [src/core/operations/Subsection.mjs:22-50](), [src/core/Operation.mjs:157-167]()

## UI Rendering System

The UI rendering system converts operation definitions into interactive HTML forms through a multi-stage pipeline.

### Operation to HTML Rendering Pipeline

```mermaid
flowchart TD
    OpClass["Operation Class Definition"] --> OpInstance["Operation Instance"]
    OpInstance --> IngList["Ingredient List (_ingList)"]
    IngList --> HTMLOp["HTMLOperation.toFullHtml()"]
    HTMLOp --> HTMLIng["HTMLIngredient.toHtml()"]
    HTMLIng --> DOM["DOM Elements"]
    
    OpStub["Operation Stub Element"] --> BuildOp["RecipeWaiter.buildRecipeOperation()"]
    BuildOp --> HTMLOp
    
    IngConfig["Ingredient Config"] --> HTMLIngInstance["HTMLIngredient Instance"]
    HTMLIngInstance --> HTMLIng
    
    HTMLIng --> TypeSwitch{Ingredient Type}
    TypeSwitch -->|"string"| StringHTML["Text Input HTML"]
    TypeSwitch -->|"number"| NumberHTML["Number Input HTML"] 
    TypeSwitch -->|"boolean"| BoolHTML["Checkbox HTML"]
    TypeSwitch -->|"option"| SelectHTML["Select Dropdown HTML"]
    TypeSwitch -->|"toggleString"| ToggleHTML["Input + Dropdown HTML"]
```

Sources: [src/web/waiters/RecipeWaiter.mjs:149-151](), [src/web/HTMLOperation.mjs:82-99](), [src/web/HTMLIngredient.mjs:49-160]()

### Ingredient Type to UI Component Mapping

The `HTMLIngredient.toHtml()` method maps internal types to specific HTML structures using Bootstrap-compatible classes:

| Ingredient Type | UI Component | CSS Classes |
|----------------|--------------|-------------|
| `string`, `binaryString`, `byteArray` | Wide text input | `ing-wide` |
| `shortString`, `binaryShortString` | Short text input | `ing-short` |
| `toggleString` | Input with type dropdown | `ing-wide` + `toggle-string` |
| `number` | Number input with min/max/step | `ing-medium` |
| `boolean` | Checkbox | `boolean-arg ing-flexible` |
| `option` | Select dropdown | `ing-medium` |
| `text` | Large textarea | `ing-very-wide` |

Sources: [src/web/HTMLIngredient.mjs:54-160]()

## Recipe Management System

The `RecipeWaiter` and `OperationsWaiter` classes manage the lifecycle of operations within the recipe editor and the operations list.

### Recipe Operation Lifecycle

```mermaid
stateDiagram-v2
    [*] --> OpStub : "Sortable.js drag from .op-list"
    OpStub --> Building : "RecipeWaiter.buildRecipeOperation()"
    Building --> HTMLOpCreation : "new HTMLOperation(name, config)"
    HTMLOpCreation --> FullHTML : "op.toFullHtml()"
    FullHTML --> Active : "Injected into #rec-list"
    
    Active --> Disabled : ".disable-icon click"
    Disabled --> Active : ".disable-icon click"
    
    Active --> Breakpoint : ".breakpoint click" 
    Breakpoint --> Active : ".breakpoint click"
    
    Active --> Modified : ".arg change -> ingChange()"
    Modified --> StateChange : "manager.statechange event"
    
    Active --> [*] : "drag outside #rec-list"
```

Sources: [src/web/waiters/RecipeWaiter.mjs:128-151](), [src/web/waiters/RecipeWaiter.mjs:214-225](), [src/web/HTMLOperation.mjs:82-99]()

### Fuzzy Search and Filtering

The `OperationsWaiter` handles search functionality using a fuzzy matching algorithm. It filters the global `app.operations` list and renders "stub" versions of matching operations.

1.  **Search Input**: Triggered on `keyup` or `search` events in the search box [src/web/waiters/OperationsWaiter.mjs:37-50]().
2.  **Fuzzy Match**: Uses `fuzzyMatch` to score operation names against the query string [src/web/waiters/OperationsWaiter.mjs:131-137]().
3.  **Highlighting**: Matching substrings are wrapped in `<b>` tags via `HTMLOperation.highlightSearchStrings()` [src/web/HTMLOperation.mjs:108-150]().
4.  **Stub Rendering**: Operations are rendered as simple list items without ingredients for the search results pane [src/web/HTMLOperation.mjs:50-74]().

Sources: [src/web/waiters/OperationsWaiter.mjs:125-160](), [src/web/HTMLOperation.mjs:108-150]()

## Flow Control and Execution

Operations with `flowControl = true` (like `Subsection`, `Fork`, `Jump`) do not simply transform data; they manipulate the recipe's execution state.

### Flow Control State Object

When a flow control operation's `run()` method is called by the `Recipe`, it receives a `state` object instead of a simple input:

*   `progress`: Current index in the operation list [src/core/Recipe.mjs:218]().
*   `dish`: The current data container [src/core/Recipe.mjs:219]().
*   `opList`: The full list of operations in the recipe [src/core/Recipe.mjs:220]().
*   `numJumps`: Counter to prevent infinite loops [src/core/Recipe.mjs:221]().
*   `numRegisters`: Count of active registers [src/core/Recipe.mjs:222]().

### Breakpoints and Registers

*   **Breakpoints**: If `op.breakpoint` is true, the `Recipe.execute()` loop pauses and returns the current index [src/core/Recipe.mjs:201-204]().
*   **Registers**: The `Register` operation stores values that can be accessed by subsequent operations. Flow control operations like `Subsection` reset ingredient values between iterations to ensure registers are isolated per match [src/core/operations/Subsection.mjs:127-130]().

Sources: [src/core/Recipe.mjs:215-233](), [src/core/operations/Subsection.mjs:60-67](), [src/core/operations/Register.mjs:14-30]()

## Interactive UI Components

### Drag and Drop System

CyberChef uses `Sortable.js` to manage moving operations from the library to the recipe and reordering within the recipe.

*   **Seed Lists**: The operations list (`.op-list`) uses `pull: "clone"` so that dragging an operation doesn't remove it from the library [src/web/waiters/RecipeWaiter.mjs:92-95]().
*   **Recipe List**: The `#rec-list` allows sorting and accepts items from the operation group [src/web/waiters/RecipeWaiter.mjs:39-43]().
*   **Removal**: Dragging an operation out of the `#rec-list` sets `removeIntent = true`, causing the operation to be deleted on drop [src/web/waiters/RecipeWaiter.mjs:66-69]().

Sources: [src/web/waiters/RecipeWaiter.mjs:35-82](), [src/web/waiters/RecipeWaiter.mjs:90-117]()

---

# Page: File Analysis Operations

# File Analysis Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/lib/FileSignatures.mjs](src/core/lib/FileSignatures.mjs)
- [src/core/lib/FileType.mjs](src/core/lib/FileType.mjs)
- [src/core/lib/Stream.mjs](src/core/lib/Stream.mjs)
- [src/core/operations/Bzip2Decompress.mjs](src/core/operations/Bzip2Decompress.mjs)
- [src/core/operations/DetectFileType.mjs](src/core/operations/DetectFileType.mjs)
- [src/core/operations/ELFInfo.mjs](src/core/operations/ELFInfo.mjs)
- [src/core/operations/ExtractEXIF.mjs](src/core/operations/ExtractEXIF.mjs)
- [src/core/operations/ExtractFiles.mjs](src/core/operations/ExtractFiles.mjs)
- [src/core/operations/FromHexdump.mjs](src/core/operations/FromHexdump.mjs)
- [src/core/operations/Gunzip.mjs](src/core/operations/Gunzip.mjs)
- [src/core/operations/Gzip.mjs](src/core/operations/Gzip.mjs)
- [src/core/operations/PlayMedia.mjs](src/core/operations/PlayMedia.mjs)
- [src/core/operations/RawDeflate.mjs](src/core/operations/RawDeflate.mjs)
- [src/core/operations/RawInflate.mjs](src/core/operations/RawInflate.mjs)
- [src/core/operations/RemoveEXIF.mjs](src/core/operations/RemoveEXIF.mjs)
- [src/core/operations/RenderImage.mjs](src/core/operations/RenderImage.mjs)
- [src/core/operations/ScanForEmbeddedFiles.mjs](src/core/operations/ScanForEmbeddedFiles.mjs)
- [src/core/operations/Tar.mjs](src/core/operations/Tar.mjs)
- [src/core/operations/Untar.mjs](src/core/operations/Untar.mjs)
- [src/core/operations/Unzip.mjs](src/core/operations/Unzip.mjs)
- [src/core/operations/Zip.mjs](src/core/operations/Zip.mjs)
- [src/core/operations/ZlibDeflate.mjs](src/core/operations/ZlibDeflate.mjs)
- [src/core/operations/ZlibInflate.mjs](src/core/operations/ZlibInflate.mjs)
- [src/node/File.mjs](src/node/File.mjs)
- [tests/node/assertionHandler.mjs](tests/node/assertionHandler.mjs)
- [tests/node/tests/File.mjs](tests/node/tests/File.mjs)
- [tests/operations/tests/ELFInfo.mjs](tests/operations/tests/ELFInfo.mjs)
- [tests/operations/tests/Hexdump.mjs](tests/operations/tests/Hexdump.mjs)
- [tests/samples/Executables.mjs](tests/samples/Executables.mjs)

</details>



File Analysis Operations in CyberChef provide capabilities for file type detection, scanning for embedded files within data streams, and extracting those embedded files. These operations leverage file signatures (also known as "magic bytes") and binary parsing logic to identify and carve different file formats regardless of file extension or naming.

## Core Components

The file analysis system is built around several key components that work together to detect and extract files from binary data.

### File Analysis System Architecture

The following diagram bridges the natural language operations to the underlying code entities that perform the analysis.

```mermaid
graph TD
    subgraph "Core Libraries [src/core/lib/]"
        FS["FILE_SIGNATURES (FileSignatures.mjs)"] -- "provides signature definitions" --> FT["FileType.mjs"]
        SM["Stream class (Stream.mjs)"] -- "provides binary parsing" --> EX["extractor functions"]
    end
    
    subgraph "Core Functions [src/core/lib/FileType.mjs]"
        FT -- "exports" --> DTF["detectFileType()"]
        FT -- "exports" --> STF["scanForFileTypes()"]
        FT -- "exports" --> EXF["extractFile()"]
        FT -- "internal" --> SM_FUNC["signatureMatches()"]
    end
    
    subgraph "Operations [src/core/operations/]"
        DFT_OP["DetectFileType.mjs"] -- "calls" --> DTF
        SFE_OP["ScanForEmbeddedFiles.mjs"] -- "calls" --> STF
        EF_OP["ExtractFiles.mjs"] -- "calls" --> STF
        EF_OP -- "calls" --> EXF
        PM_OP["PlayMedia.mjs"] -- "calls" --> DTF
        ELF_OP["ELFInfo.mjs"] -- "uses" --> SM
    end
    
    Input["ArrayBuffer"] --> DFT_OP
    Input --> SFE_OP
    Input --> EF_OP
    Input --> PM_OP
    Input --> ELF_OP
```

Sources: [src/core/lib/FileSignatures.mjs:15](), [src/core/lib/FileType.mjs:86-114](), [src/core/lib/Stream.mjs:15](), [src/core/operations/DetectFileType.mjs:21](), [src/core/operations/ScanForEmbeddedFiles.mjs:15](), [src/core/operations/ExtractFiles.mjs:16](), [src/core/operations/PlayMedia.mjs:17](), [src/core/operations/ELFInfo.mjs:15]()

### File Signatures Database

At the heart of the file analysis system is the `FILE_SIGNATURES` database [src/core/lib/FileSignatures.mjs:15](), which contains detailed definitions for various file types. This database categorizes files into sections such as Images, Video, Audio, Documents, and Applications.

Each file signature object includes:

| Property | Description |
|----------|-------------|
| `name` | Human-readable name of the file type. |
| `extension` | Common file extensions separated by commas. |
| `mime` | MIME type for the file. |
| `signature` | Byte patterns that identify the file type. Can be an object (offset: value), an array of objects, or a function. |
| `extractor` | Optional function to extract the complete file (e.g., `extractJPEG`, `extractPNG`). |

Example signature for JPEG files:
[src/core/lib/FileSignatures.mjs:16-29]()
```javascript
{
    name: "Joint Photographic Experts Group image",
    extension: "jpg,jpeg,jpe,thm,mpo",
    mime: "image/jpeg",
    signature: {
        0: 0xff,
        1: 0xd8,
        2: 0xff,
        3: [0xc0, 0xc4, 0xdb, 0xdd, 0xe0, 0xe1, 0xe2, 0xe3, 0xe4, 0xe5, 0xe7, 0xe8, 0xea, 0xeb, 0xec, 0xed, 0xee, 0xfe]
    },
    extractor: extractJPEG
}
```

Sources: [src/core/lib/FileSignatures.mjs:11-30]()

### File Type Detection System

The `FileType.mjs` library provides the logic for matching these signatures against buffers.

*   `signatureMatches(sig, buf, offset)`: High-level check that handles single signatures or arrays of potential signatures [src/core/lib/FileType.mjs:23-37]().
*   `bytesMatch(sig, buf, offset)`: Performs the low-level comparison. It supports static numbers, arrays of options, or custom functions for complex validation [src/core/lib/FileType.mjs:50-71]().
*   `locatePotentialSig(buf, sig, offset)`: An optimization function that uses `indexOf` to quickly find the first byte of a signature before performing a full check [src/core/lib/FileType.mjs:183-203]().

Sources: [src/core/lib/FileType.mjs:23-203]()

### Stream Class - Binary Data Parser

The `Stream` class is a utility for traversing binary blobs, interpreting sections as various data types. It is heavily used in complex extractors and operations like `ELFInfo`.

| Method | Purpose |
|--------|---------|
| `getBytes(numBytes)` | Extracts a `Uint8Array` and advances `position` [src/core/lib/Stream.mjs:46-56](). |
| `readString(numBytes)` | Reads bytes as a string until a null byte or limit [src/core/lib/Stream.mjs:65-79](). |
| `readInt(numBytes, endianness)` | Interprets bytes as an integer (supports "be" and "le") [src/core/lib/Stream.mjs:88-106](). |
| `readBits(numBits, endianness)` | Reads a specific number of bits across byte boundaries [src/core/lib/Stream.mjs:115-161](). |
| `continueUntil(val)` | Advances `position` until a specific byte or sequence is found (uses a skip table for sequences) [src/core/lib/Stream.mjs:168-226](). |

Sources: [src/core/lib/Stream.mjs:15-226]()

## File Analysis Operations

### Detect File Type
This operation uses `detectFileType()` [src/core/lib/FileType.mjs:86]() to identify magic bytes at the **start** of the input (offset 0). It is used for quick identification of the primary file format.

Sources: [src/core/operations/DetectFileType.mjs:19-81]()

### Scan for Embedded Files
Unlike `Detect File Type`, this operation uses `scanForFileTypes()` [src/core/lib/FileType.mjs:131]() to iterate through every offset in the input buffer. It reports the offset, name, and MIME type for every signature match found.

Sources: [src/core/operations/ScanForEmbeddedFiles.mjs:15-78]()

### Extract Files
The `ExtractFiles` operation performs "file carving." It first scans for signatures and then, for each match, checks if an `extractor` function is defined in `FILE_SIGNATURES` [src/core/operations/ExtractFiles.mjs:81-91]().
*   It supports a `minSize` argument to filter out false positives [src/core/operations/ExtractFiles.mjs:74]().
*   It returns a `List<File>`, which the UI renders as downloadable file objects [src/core/operations/ExtractFiles.mjs:44]().

Sources: [src/core/operations/ExtractFiles.mjs:16-121]()

### ELF Info
A specialized analysis operation that uses the `Stream` class to parse the Executable and Linkable Format (ELF). It extracts:
*   **ELF Header**: Magic, Format (32/64-bit), Endianness, ABI [src/core/operations/ELFInfo.mjs:80-193]().
*   **Program Headers**: Type, Offset, Virtual Address, Flags [src/core/operations/ELFInfo.mjs:25-30]().
*   **Section Headers & Symbol Tables**: Parses the string table to resolve section and symbol names [src/core/operations/ELFInfo.mjs:46-54]().

Sources: [src/core/operations/ELFInfo.mjs:15-193]()

### Play Media
This operation detects if the input is an audio or video file using `isType()` [src/core/operations/PlayMedia.mjs:69](). If valid, it generates a Data URI and returns an HTML `<audio>` or `<video>` tag to the `present` method for rendering in the CyberChef output pane [src/core/operations/PlayMedia.mjs:83-98]().

Sources: [src/core/operations/PlayMedia.mjs:17-101]()

## Cross-Platform Compatibility (Node.js)

For Node.js environments, CyberChef provides a `File` shim [src/node/File.mjs:18]() that mimics the Browser's File API. This ensures that file analysis operations behave consistently across both web and server-side environments. The constructor automatically calls `detectFileType()` to populate the `type` property (MIME) [src/node/File.mjs:52-57]().

Sources: [src/node/File.mjs:1-74]()

---

# Page: Cryptographic Operations

# Cryptographic Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/lib/Blowfish.mjs](src/core/lib/Blowfish.mjs)
- [src/core/lib/CipherSaber2.mjs](src/core/lib/CipherSaber2.mjs)
- [src/core/lib/Crypt.mjs](src/core/lib/Crypt.mjs)
- [src/core/lib/JWT.mjs](src/core/lib/JWT.mjs)
- [src/core/lib/LS47.mjs](src/core/lib/LS47.mjs)
- [src/core/lib/PGP.mjs](src/core/lib/PGP.mjs)
- [src/core/lib/RSA.mjs](src/core/lib/RSA.mjs)
- [src/core/lib/SM2.mjs](src/core/lib/SM2.mjs)
- [src/core/lib/SM4.mjs](src/core/lib/SM4.mjs)
- [src/core/lib/Salsa20.mjs](src/core/lib/Salsa20.mjs)
- [src/core/operations/AESDecrypt.mjs](src/core/operations/AESDecrypt.mjs)
- [src/core/operations/AESEncrypt.mjs](src/core/operations/AESEncrypt.mjs)
- [src/core/operations/Adler32Checksum.mjs](src/core/operations/Adler32Checksum.mjs)
- [src/core/operations/BLAKE2b.mjs](src/core/operations/BLAKE2b.mjs)
- [src/core/operations/BLAKE2s.mjs](src/core/operations/BLAKE2s.mjs)
- [src/core/operations/BLAKE3.mjs](src/core/operations/BLAKE3.mjs)
- [src/core/operations/BlowfishDecrypt.mjs](src/core/operations/BlowfishDecrypt.mjs)
- [src/core/operations/BlowfishEncrypt.mjs](src/core/operations/BlowfishEncrypt.mjs)
- [src/core/operations/CMAC.mjs](src/core/operations/CMAC.mjs)
- [src/core/operations/CRCChecksum.mjs](src/core/operations/CRCChecksum.mjs)
- [src/core/operations/ChaCha.mjs](src/core/operations/ChaCha.mjs)
- [src/core/operations/CipherSaber2Decrypt.mjs](src/core/operations/CipherSaber2Decrypt.mjs)
- [src/core/operations/CipherSaber2Encrypt.mjs](src/core/operations/CipherSaber2Encrypt.mjs)
- [src/core/operations/DESDecrypt.mjs](src/core/operations/DESDecrypt.mjs)
- [src/core/operations/DESEncrypt.mjs](src/core/operations/DESEncrypt.mjs)
- [src/core/operations/DerivePBKDF2Key.mjs](src/core/operations/DerivePBKDF2Key.mjs)
- [src/core/operations/DisassembleX86.mjs](src/core/operations/DisassembleX86.mjs)
- [src/core/operations/ECDSASign.mjs](src/core/operations/ECDSASign.mjs)
- [src/core/operations/ECDSASignatureConversion.mjs](src/core/operations/ECDSASignatureConversion.mjs)
- [src/core/operations/ECDSAVerify.mjs](src/core/operations/ECDSAVerify.mjs)
- [src/core/operations/FernetDecrypt.mjs](src/core/operations/FernetDecrypt.mjs)
- [src/core/operations/FernetEncrypt.mjs](src/core/operations/FernetEncrypt.mjs)
- [src/core/operations/Fletcher16Checksum.mjs](src/core/operations/Fletcher16Checksum.mjs)
- [src/core/operations/Fletcher32Checksum.mjs](src/core/operations/Fletcher32Checksum.mjs)
- [src/core/operations/Fletcher64Checksum.mjs](src/core/operations/Fletcher64Checksum.mjs)
- [src/core/operations/Fletcher8Checksum.mjs](src/core/operations/Fletcher8Checksum.mjs)
- [src/core/operations/GOSTDecrypt.mjs](src/core/operations/GOSTDecrypt.mjs)
- [src/core/operations/GOSTEncrypt.mjs](src/core/operations/GOSTEncrypt.mjs)
- [src/core/operations/GOSTKeyUnwrap.mjs](src/core/operations/GOSTKeyUnwrap.mjs)
- [src/core/operations/GOSTKeyWrap.mjs](src/core/operations/GOSTKeyWrap.mjs)
- [src/core/operations/GOSTSign.mjs](src/core/operations/GOSTSign.mjs)
- [src/core/operations/GOSTVerify.mjs](src/core/operations/GOSTVerify.mjs)
- [src/core/operations/GenerateAllChecksums.mjs](src/core/operations/GenerateAllChecksums.mjs)
- [src/core/operations/GenerateAllHashes.mjs](src/core/operations/GenerateAllHashes.mjs)
- [src/core/operations/GeneratePGPKeyPair.mjs](src/core/operations/GeneratePGPKeyPair.mjs)
- [src/core/operations/GenerateRSAKeyPair.mjs](src/core/operations/GenerateRSAKeyPair.mjs)
- [src/core/operations/HAS160.mjs](src/core/operations/HAS160.mjs)
- [src/core/operations/JWTDecode.mjs](src/core/operations/JWTDecode.mjs)
- [src/core/operations/JWTSign.mjs](src/core/operations/JWTSign.mjs)
- [src/core/operations/JWTVerify.mjs](src/core/operations/JWTVerify.mjs)
- [src/core/operations/JavaScriptMinify.mjs](src/core/operations/JavaScriptMinify.mjs)
- [src/core/operations/LMHash.mjs](src/core/operations/LMHash.mjs)
- [src/core/operations/LS47Decrypt.mjs](src/core/operations/LS47Decrypt.mjs)
- [src/core/operations/LS47Encrypt.mjs](src/core/operations/LS47Encrypt.mjs)
- [src/core/operations/LuhnChecksum.mjs](src/core/operations/LuhnChecksum.mjs)
- [src/core/operations/MD2.mjs](src/core/operations/MD2.mjs)
- [src/core/operations/MurmurHash3.mjs](src/core/operations/MurmurHash3.mjs)
- [src/core/operations/NTHash.mjs](src/core/operations/NTHash.mjs)
- [src/core/operations/PGPDecrypt.mjs](src/core/operations/PGPDecrypt.mjs)
- [src/core/operations/PGPDecryptAndVerify.mjs](src/core/operations/PGPDecryptAndVerify.mjs)
- [src/core/operations/PGPEncrypt.mjs](src/core/operations/PGPEncrypt.mjs)
- [src/core/operations/PGPEncryptAndSign.mjs](src/core/operations/PGPEncryptAndSign.mjs)
- [src/core/operations/PGPVerify.mjs](src/core/operations/PGPVerify.mjs)
- [src/core/operations/RC2Decrypt.mjs](src/core/operations/RC2Decrypt.mjs)
- [src/core/operations/RC2Encrypt.mjs](src/core/operations/RC2Encrypt.mjs)
- [src/core/operations/RSADecrypt.mjs](src/core/operations/RSADecrypt.mjs)
- [src/core/operations/RSAEncrypt.mjs](src/core/operations/RSAEncrypt.mjs)
- [src/core/operations/RSASign.mjs](src/core/operations/RSASign.mjs)
- [src/core/operations/RSAVerify.mjs](src/core/operations/RSAVerify.mjs)
- [src/core/operations/RisonDecode.mjs](src/core/operations/RisonDecode.mjs)
- [src/core/operations/RisonEncode.mjs](src/core/operations/RisonEncode.mjs)
- [src/core/operations/SHA0.mjs](src/core/operations/SHA0.mjs)
- [src/core/operations/SHA1.mjs](src/core/operations/SHA1.mjs)
- [src/core/operations/SHA2.mjs](src/core/operations/SHA2.mjs)
- [src/core/operations/SM2Decrypt.mjs](src/core/operations/SM2Decrypt.mjs)
- [src/core/operations/SM2Encrypt.mjs](src/core/operations/SM2Encrypt.mjs)
- [src/core/operations/SM3.mjs](src/core/operations/SM3.mjs)
- [src/core/operations/SM4Decrypt.mjs](src/core/operations/SM4Decrypt.mjs)
- [src/core/operations/SM4Encrypt.mjs](src/core/operations/SM4Encrypt.mjs)
- [src/core/operations/Salsa20.mjs](src/core/operations/Salsa20.mjs)
- [src/core/operations/Snefru.mjs](src/core/operations/Snefru.mjs)
- [src/core/operations/TripleDESDecrypt.mjs](src/core/operations/TripleDESDecrypt.mjs)
- [src/core/operations/TripleDESEncrypt.mjs](src/core/operations/TripleDESEncrypt.mjs)
- [src/core/operations/Whirlpool.mjs](src/core/operations/Whirlpool.mjs)
- [src/core/operations/XSalsa20.mjs](src/core/operations/XSalsa20.mjs)
- [tests/operations/tests/BLAKE2b.mjs](tests/operations/tests/BLAKE2b.mjs)
- [tests/operations/tests/BLAKE2s.mjs](tests/operations/tests/BLAKE2s.mjs)
- [tests/operations/tests/BLAKE3.mjs](tests/operations/tests/BLAKE3.mjs)
- [tests/operations/tests/CMAC.mjs](tests/operations/tests/CMAC.mjs)
- [tests/operations/tests/CRCChecksum.mjs](tests/operations/tests/CRCChecksum.mjs)
- [tests/operations/tests/ChaCha.mjs](tests/operations/tests/ChaCha.mjs)
- [tests/operations/tests/Charts.mjs](tests/operations/tests/Charts.mjs)
- [tests/operations/tests/CipherSaber2.mjs](tests/operations/tests/CipherSaber2.mjs)
- [tests/operations/tests/Colossus.mjs](tests/operations/tests/Colossus.mjs)
- [tests/operations/tests/Crypt.mjs](tests/operations/tests/Crypt.mjs)
- [tests/operations/tests/ECDSA.mjs](tests/operations/tests/ECDSA.mjs)
- [tests/operations/tests/Fernet.mjs](tests/operations/tests/Fernet.mjs)
- [tests/operations/tests/FletcherChecksum.mjs](tests/operations/tests/FletcherChecksum.mjs)
- [tests/operations/tests/GOST.mjs](tests/operations/tests/GOST.mjs)
- [tests/operations/tests/GenerateAllChecksums.mjs](tests/operations/tests/GenerateAllChecksums.mjs)
- [tests/operations/tests/GenerateAllHashes.mjs](tests/operations/tests/GenerateAllHashes.mjs)
- [tests/operations/tests/JWTSign.mjs](tests/operations/tests/JWTSign.mjs)
- [tests/operations/tests/JWTVerify.mjs](tests/operations/tests/JWTVerify.mjs)
- [tests/operations/tests/LS47.mjs](tests/operations/tests/LS47.mjs)
- [tests/operations/tests/LuhnChecksum.mjs](tests/operations/tests/LuhnChecksum.mjs)
- [tests/operations/tests/MurmurHash3.mjs](tests/operations/tests/MurmurHash3.mjs)
- [tests/operations/tests/NTLM.mjs](tests/operations/tests/NTLM.mjs)
- [tests/operations/tests/RSA.mjs](tests/operations/tests/RSA.mjs)
- [tests/operations/tests/Register.mjs](tests/operations/tests/Register.mjs)
- [tests/operations/tests/RisonEncodeDecode.mjs](tests/operations/tests/RisonEncodeDecode.mjs)
- [tests/operations/tests/SM2.mjs](tests/operations/tests/SM2.mjs)
- [tests/operations/tests/SM4.mjs](tests/operations/tests/SM4.mjs)
- [tests/operations/tests/Salsa20.mjs](tests/operations/tests/Salsa20.mjs)
- [tests/operations/tests/XSalsa20.mjs](tests/operations/tests/XSalsa20.mjs)

</details>



This document covers CyberChef's modern cryptographic operations, including block ciphers (AES, DES, Blowfish, SM4), stream ciphers (ChaCha), asymmetric cryptography (RSA, ECDSA), JSON Web Tokens (JWT), PGP, and various key derivation functions (KDFs). It also covers hashing algorithms and checksums.

For historical cipher emulations like Enigma, see [Historical Cipher Operations](#4.4).

## Architecture Overview

CyberChef's cryptographic operations extend the base `Operation` class and utilize both external libraries (like `node-forge`, `jsonwebtoken`, and `kbpgp`) and custom internal implementations (like `SM4.mjs` and `Blowfish.mjs`).

### Cryptographic Operation Flow

```mermaid
graph TD
    UserInput["User Input Data"] --> Dish["Dish Container"]
    Dish --> Recipe["Recipe Execution"]
    Recipe --> CryptoOp["Cryptographic Operation"]
    
    subgraph "Core Logic"
    CryptoOp --> KeyProcessing["Key Processing"]
    CryptoOp --> IVProcessing["IV Processing"]
    CryptoOp --> ModeSelection["Mode Selection"]
    end
    
    KeyProcessing --> Utils["Utils.convertToByteString()"]
    IVProcessing --> Utils
    
    ModeSelection --> Implementation["Implementation Layer"]
    
    subgraph "Provider Space"
    Implementation --> ForgeLib["node-forge Library"]
    Implementation --> CustomImpl["Custom Implementation"]
    Implementation --> ExternalLib["External Libraries"]
    end
    
    ForgeLib --> AESCipher["AES Operations"]
    ForgeLib --> DESCipher["DES/3DES Operations"]
    ForgeLib --> PKI["RSA PKI Operations"]
    
    CustomImpl --> BlowfishImpl["Blowfish.mjs"]
    CustomImpl --> SM4Impl["SM4.mjs"]
    CustomImpl --> LS47Impl["LS47.mjs"]
    
    ExternalLib --> JWT["jsonwebtoken"]
    ExternalLib --> PGP["kbpgp"]
    
    AESCipher --> Output["Encrypted/Decrypted Output"]
    PKI --> Output
    JWT --> Output
    PGP --> Output
```

Sources: [src/core/operations/AESEncrypt.mjs:1-161](), [src/core/operations/BlowfishEncrypt.mjs:1-100](), [src/core/operations/JWTSign.mjs:1-71](), [src/core/operations/GeneratePGPKeyPair.mjs:1-124]()

## Symmetric Block Ciphers

### AES (Advanced Encryption Standard)
AES is implemented using `node-forge`. It supports 128, 192, and 256-bit keys based on the input key length [src/core/operations/AESEncrypt.mjs:115-122]().

| Mode | Features | Padding |
|------|----------|---------|
| CBC, ECB | Standard block modes | PKCS#7 [src/core/operations/AESEncrypt.mjs:25-25]() |
| CFB, OFB, CTR | Stream-like modes | No padding required |
| GCM | Authenticated encryption | Supports AAD and Tag [src/core/operations/AESEncrypt.mjs:144-155]() |

### Blowfish
Blowfish is implemented via a custom library `Blowfish.mjs`. It supports key lengths from 4 to 56 bytes [src/core/operations/BlowfishEncrypt.mjs:73-77](). Unlike AES, it uses an 8-byte block size [src/core/operations/BlowfishEncrypt.mjs:79-81]().

### DES and Triple DES
Legacy ciphers used for compatibility. DES uses an 8-byte key [src/core/operations/DESDecrypt.mjs:72-76](), while Triple DES (3DES) uses a 24-byte key for EDE (Encrypt-Decrypt-Encrypt) operations [src/core/operations/TripleDESDecrypt.mjs:73-77]().

## Asymmetric Cryptography and Identity

### RSA and ECDSA
CyberChef supports RSA and Elliptic Curve Digital Signature Algorithm (ECDSA) for signing and verification.

*   **RSA**: Uses `node-forge` for PKI operations. Supports PEM-encoded keys and various message digest algorithms (MD5, SHA1, SHA256, etc.) [src/core/operations/RSASign.mjs:55-66]().
*   **ECDSA**: Provides operations for signing, verifying, and converting signature formats (e.g., DER to P1363).
*   **Key Generation**: Separate operations exist for `Generate RSA Key Pair` and `Generate PGP Key Pair` [src/core/operations/GeneratePGPKeyPair.mjs:21-35]().

### JSON Web Tokens (JWT)
JWT operations leverage the `jsonwebtoken` library.
*   **JWTSign**: Takes a JSON object and signs it using a secret or PEM private key [src/core/operations/JWTSign.mjs:25-27]().
*   **JWTVerify**: Validates a token against a key and returns the decoded payload [src/core/operations/JWTVerify.mjs:43-59]().

### PGP (Pretty Good Privacy)
Implemented using the `kbpgp` library.
*   **Generate PGP Key Pair**: Supports RSA and ECC (NIST curves) [src/core/operations/GeneratePGPKeyPair.mjs:39-40]().
*   **PGP Decrypt and Verify**: Handles multi-part PGP messages, decrypting with private keys and verifying signatures with public keys.

## Hashes and Checksums

CyberChef provides a wide array of hashing functions, from legacy MD algorithms to modern BLAKE3.

### Hashing Pipeline

```mermaid
graph LR
    Input["Input (ArrayBuffer/String)"] --> GenAll["Generate all hashes"]
    GenAll --> MD_Family["MD2, MD4, MD5, MD6"]
    GenAll --> SHA_Family["SHA0, SHA1, SHA2, SHA3"]
    GenAll --> BLAKE_Family["BLAKE2b, BLAKE2s"]
    GenAll --> NIST_Family["Keccak, Shake"]
    GenAll --> Specialized["RIPEMD, Whirlpool, SSDEEP, CTPH"]
    
    subgraph "Logic: GenerateAllHashes.run()"
    MD_Family
    SHA_Family
    BLAKE_Family
    end
```

Sources: [src/core/operations/GenerateAllHashes.mjs:64-108](), [src/core/operations/GenerateAllHashes.mjs:116-130]()

### Checksums
Checksum operations are typically used for integrity checks rather than security.
*   **Luhn Checksum**: Used for credit card numbers and identification strings. Supports custom radices [src/core/operations/LuhnChecksum.mjs:24-35]().
*   **CRC**: Cyclic Redundancy Checks (CRC-16, CRC-32, etc.).
*   **Adler-32**: Fast checksum algorithm.

## Key Derivation Functions (KDF)

KDFs are used to turn passwords into high-entropy cryptographic keys.

| Algorithm | File | Use Case |
|-----------|------|----------|
| **PBKDF2** | `DerivePBKDF2Key.mjs` | Standard password hashing with salt and iterations. |
| **Argon2** | `Argon2.mjs` | Modern memory-hard function (winner of PHC). |
| **Scrypt** | `Scrypt.mjs` | Memory-hard KDF designed to resist ASIC attacks. |
| **HKDF** | `HKDF.mjs` | HMAC-based Extract-and-Expand KDF. |
| **EVP_BytesToKey** | `EVP_BytesToKey.mjs` | Legacy OpenSSL key derivation. |

## Testing and Validation

Cryptographic operations are validated against known-answer tests (KATs).

*   **Crypt Tests**: `tests/operations/tests/Crypt.mjs` contains over 100 tests for AES, DES, and Blowfish using OpenSSL-generated vectors [tests/operations/tests/Crypt.mjs:11-100]().
*   **JWT Tests**: `tests/operations/tests/JWTVerify.mjs` and `tests/operations/tests/JWTSign.mjs` ensure compatibility with the JWT standard [src/core/operations/JWTVerify.mjs:1-64]().
*   **Hash Tests**: `tests/operations/tests/GenerateAllHashes.mjs` verifies the output of the aggregate hashing operation [src/core/operations/GenerateAllHashes.mjs:1-130]().

Sources: [tests/operations/tests/Crypt.mjs:1-182](), [tests/operations/tests/JWTVerify.mjs:1-20](), [tests/operations/tests/LuhnChecksum.mjs:1-20]()

---

# Page: Historical Cipher Operations

# Historical Cipher Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/lib/Bacon.mjs](src/core/lib/Bacon.mjs)
- [src/core/lib/Bombe.mjs](src/core/lib/Bombe.mjs)
- [src/core/lib/Ciphers.mjs](src/core/lib/Ciphers.mjs)
- [src/core/lib/Colossus.mjs](src/core/lib/Colossus.mjs)
- [src/core/lib/Enigma.mjs](src/core/lib/Enigma.mjs)
- [src/core/lib/Lorenz.mjs](src/core/lib/Lorenz.mjs)
- [src/core/lib/Rotate.mjs](src/core/lib/Rotate.mjs)
- [src/core/lib/SIGABA.mjs](src/core/lib/SIGABA.mjs)
- [src/core/lib/Typex.mjs](src/core/lib/Typex.mjs)
- [src/core/operations/A1Z26CipherDecode.mjs](src/core/operations/A1Z26CipherDecode.mjs)
- [src/core/operations/A1Z26CipherEncode.mjs](src/core/operations/A1Z26CipherEncode.mjs)
- [src/core/operations/AffineCipherDecode.mjs](src/core/operations/AffineCipherDecode.mjs)
- [src/core/operations/AffineCipherEncode.mjs](src/core/operations/AffineCipherEncode.mjs)
- [src/core/operations/AtbashCipher.mjs](src/core/operations/AtbashCipher.mjs)
- [src/core/operations/BaconCipherDecode.mjs](src/core/operations/BaconCipherDecode.mjs)
- [src/core/operations/BaconCipherEncode.mjs](src/core/operations/BaconCipherEncode.mjs)
- [src/core/operations/BifidCipherDecode.mjs](src/core/operations/BifidCipherDecode.mjs)
- [src/core/operations/BifidCipherEncode.mjs](src/core/operations/BifidCipherEncode.mjs)
- [src/core/operations/Bombe.mjs](src/core/operations/Bombe.mjs)
- [src/core/operations/Colossus.mjs](src/core/operations/Colossus.mjs)
- [src/core/operations/DechunkHTTPResponse.mjs](src/core/operations/DechunkHTTPResponse.mjs)
- [src/core/operations/DefangIPAddresses.mjs](src/core/operations/DefangIPAddresses.mjs)
- [src/core/operations/Enigma.mjs](src/core/operations/Enigma.mjs)
- [src/core/operations/Lorenz.mjs](src/core/operations/Lorenz.mjs)
- [src/core/operations/MultipleBombe.mjs](src/core/operations/MultipleBombe.mjs)
- [src/core/operations/ParseSSHHostKey.mjs](src/core/operations/ParseSSHHostKey.mjs)
- [src/core/operations/RC4.mjs](src/core/operations/RC4.mjs)
- [src/core/operations/RC4Drop.mjs](src/core/operations/RC4Drop.mjs)
- [src/core/operations/ROT13.mjs](src/core/operations/ROT13.mjs)
- [src/core/operations/ROT47.mjs](src/core/operations/ROT47.mjs)
- [src/core/operations/ROT8000.mjs](src/core/operations/ROT8000.mjs)
- [src/core/operations/RailFenceCipherDecode.mjs](src/core/operations/RailFenceCipherDecode.mjs)
- [src/core/operations/RailFenceCipherEncode.mjs](src/core/operations/RailFenceCipherEncode.mjs)
- [src/core/operations/RotateLeft.mjs](src/core/operations/RotateLeft.mjs)
- [src/core/operations/RotateRight.mjs](src/core/operations/RotateRight.mjs)
- [src/core/operations/SIGABA.mjs](src/core/operations/SIGABA.mjs)
- [src/core/operations/Substitute.mjs](src/core/operations/Substitute.mjs)
- [src/core/operations/Typex.mjs](src/core/operations/Typex.mjs)
- [src/core/vendor/gost/gostRandom.mjs](src/core/vendor/gost/gostRandom.mjs)
- [tests/operations/tests/A1Z26CipherDecode.mjs](tests/operations/tests/A1Z26CipherDecode.mjs)
- [tests/operations/tests/BaconCipher.mjs](tests/operations/tests/BaconCipher.mjs)
- [tests/operations/tests/Bombe.mjs](tests/operations/tests/Bombe.mjs)
- [tests/operations/tests/Ciphers.mjs](tests/operations/tests/Ciphers.mjs)
- [tests/operations/tests/Enigma.mjs](tests/operations/tests/Enigma.mjs)
- [tests/operations/tests/Lorenz.mjs](tests/operations/tests/Lorenz.mjs)
- [tests/operations/tests/MultipleBombe.mjs](tests/operations/tests/MultipleBombe.mjs)
- [tests/operations/tests/ParseSSHHostKey.mjs](tests/operations/tests/ParseSSHHostKey.mjs)
- [tests/operations/tests/Rotate.mjs](tests/operations/tests/Rotate.mjs)
- [tests/operations/tests/SIGABA.mjs](tests/operations/tests/SIGABA.mjs)
- [tests/operations/tests/Typex.mjs](tests/operations/tests/Typex.mjs)

</details>



This document covers CyberChef's emulation of historical cipher machines from the World War II era, including the Enigma, Lorenz, Bombe, Colossus, SIGABA, and Typex machines, as well as classical ciphers like Vigenère, Affine, and Rail Fence. These operations provide cryptographically accurate implementations of the actual hardware and algorithms used historically.

## System Overview

The historical cipher operations form an interconnected ecosystem representing the cat-and-mouse game of wartime cryptography. The German Enigma and Lorenz machines encrypted communications, while the British Bombe and Colossus machines were designed to break them.

```mermaid
graph TB
    subgraph "German Cipher Machines"
        Enigma["Enigma Operation<br/>Enigma.mjs"]
        Lorenz["Lorenz Operation<br/>Lorenz.mjs"]
    end
    
    subgraph "British Breaking Machines"
        Bombe["Bombe Operation<br/>Bombe.mjs"]
        MultiBombe["Multiple Bombe<br/>MultipleBombe.mjs"]
        Colossus["Colossus Operation<br/>Colossus.mjs"]
    end
    
    subgraph "British/US Cipher Machines"
        Typex["Typex Operation<br/>Typex.mjs"]
        SIGABA["SIGABA Operation<br/>SIGABA.mjs"]
    end
    
    subgraph "Shared Components"
        EnigmaLib["EnigmaMachine<br/>lib/Enigma.mjs"]
        BombeLib["BombeMachine<br/>lib/Bombe.mjs"]
        ColossusLib["ColossusComputer<br/>lib/Colossus.mjs"]
        LorenzLib["INIT_PATTERNS<br/>lib/Lorenz.mjs"]
        TypexLib["TypexMachine<br/>lib/Typex.mjs"]
        SigabaLib["SigabaMachine<br/>lib/SIGABA.mjs"]
    end
    
    Enigma --> EnigmaLib
    Bombe --> BombeLib
    Bombe --> EnigmaLib
    MultiBombe --> BombeLib
    MultiBombe --> EnigmaLib
    Lorenz --> LorenzLib
    Colossus --> ColossusLib
    Colossus --> LorenzLib
    Typex --> TypexLib
    Typex --> EnigmaLib
    SIGABA --> SigabaLib
    
    Bombe -.->|"attacks"| Enigma
    MultiBombe -.->|"attacks"| Enigma
    Colossus -.->|"attacks"| Lorenz
```

**Historical Cipher Operations Architecture**

Sources: `[src/core/operations/Enigma.mjs:14-14]()`, `[src/core/operations/Bombe.mjs:15-16]()`, `[src/core/operations/Lorenz.mjs:12-13]()`, `[src/core/operations/Colossus.mjs:14-15]()`, `[src/core/operations/Typex.mjs:14-15]()`, `[src/core/operations/SIGABA.mjs:10-11]()`

## Core Implementation Architecture

```mermaid
graph TB
    subgraph "Operation Layer"
        EnigmaOp["Enigma"]
        BombeOp["Bombe"]
        LorenzOp["Lorenz"]
        ColossusOp["Colossus"]
        TypexOp["Typex"]
        SigabaOp["SIGABA"]
    end
    
    subgraph "Machine Implementation Layer"
        EnigmaMachine["EnigmaMachine<br/>cryptographic engine"]
        BombeMachine["BombeMachine<br/>crib analysis engine"]
        ColossusComputer["ColossusComputer<br/>statistical analysis engine"]
        TypexMachine["TypexMachine<br/>extended Enigma engine"]
        SigabaMachine["SigabaMachine<br/>15-rotor simulation"]
    end
    
    subgraph "Component Layer"
        Rotor["Rotor<br/>stepping wheel logic"]
        Reflector["Reflector<br/>letter pair mapping"]
        Plugboard["Plugboard<br/>wire connection logic"]
        SharedScrambler["SharedScrambler<br/>optimization cache"]
        CRRotor["CRRotor<br/>SIGABA cipher/control"]
        IRotor["IRotor<br/>SIGABA index"]
    end
    
    EnigmaOp --> EnigmaMachine
    BombeOp --> BombeMachine
    LorenzOp --> LorenzPatterns["lib/Lorenz.mjs"]
    ColossusOp --> ColossusComputer
    TypexOp --> TypexMachine
    SigabaOp --> SigabaMachine
    
    EnigmaMachine --> Rotor
    EnigmaMachine --> Reflector
    EnigmaMachine --> Plugboard
    
    BombeMachine --> SharedScrambler
    BombeMachine --> Rotor
    
    SigabaMachine --> CRRotor
    SigabaMachine --> IRotor
```

**Code Architecture and Component Relationships**

Sources: `[src/core/lib/Enigma.mjs:14-14]()`, `[src/core/lib/Bombe.mjs:12-12]()`, `[src/core/lib/Colossus.mjs:13-13]()`, `[src/core/lib/Typex.mjs:15-15]()`, `[src/core/lib/SIGABA.mjs:11-11]()`

## Enigma Machine Implementation

The `Enigma` operation emulates the German Enigma machine using the `EnigmaMachine` class. The implementation supports both 3-rotor and 4-rotor configurations with historically accurate rotor wirings and stepping behavior.

### Core Components

| Component | Class | Purpose |
|-----------|-------|---------|
| Rotors | `Rotor` | Implements letter substitution and stepping logic |
| Reflector | `Reflector` | Terminal letter pair swapping |
| Plugboard | `Plugboard` | Front-panel wire connections |
| Machine | `EnigmaMachine` | Orchestrates encryption/decryption process |

The `Rotor` class handles the complex stepping mechanism including the double-stepping anomaly where the middle rotor steps twice in certain positions. The `Enigma` operation uses `parseRotorStr` to handle custom rotor wirings and stepping points.

Sources: `[src/core/lib/Enigma.mjs:14-14]()`, `[src/core/operations/Enigma.mjs:139-147]()`, `[src/core/operations/Enigma.mjs:175-176]()`

## Bombe Machine Implementation

The `Bombe` operation emulates the electromechanical codebreaking machine used at Bletchley Park. The `BombeMachine` class creates a menu from known plaintext (crib) and attempts to determine Enigma settings.

### Menu Construction and Processing

The Bombe constructs a menu graph where `Node` objects represent letters and `Edge` objects represent Enigma transformations at different rotor positions.

```mermaid
graph TB
    subgraph "Bombe Data Entities"
        NodeEntity["Node class<br/>lib/Bombe.mjs:43"]
        EdgeEntity["Edge class<br/>lib/Bombe.mjs:60"]
        SharedScramblerEntity["SharedScrambler class<br/>lib/Bombe.mjs:90"]
        BombeMachineEntity["BombeMachine class<br/>lib/Bombe.mjs:276"]
    end
    
    subgraph "Execution Flow"
        RunMethod["run()<br/>lib/Bombe.mjs:304"]
        StepMethod["step()<br/>lib/Bombe.mjs:123"]
        CacheGen["cacheGen()<br/>lib/Bombe.mjs:138"]
    end
    
    BombeMachineEntity --> RunMethod
    RunMethod --> SharedScramblerEntity
    SharedScramblerEntity --> CacheGen
    CacheGen --> StepMethod
    NodeEntity --> EdgeEntity
```

**Bombe Logic and Code Entities**

Sources: `[src/core/lib/Bombe.mjs:43-53]()`, `[src/core/lib/Bombe.mjs:60-84]()`, `[src/core/lib/Bombe.mjs:90-171]()`, `[src/core/lib/Bombe.mjs:276-285]()`

## Lorenz Cipher and Colossus

The `Lorenz` operation emulates the SZ40/42 cipher attachment. It uses `ITA2` encoding and supports models SZ40, SZ42a, and SZ42b. The `Colossus` operation simulates the computer used to break it.

### Colossus Processing Architecture

The `ColossusComputer` class implements the programmable logic using Q-bus switches to match bit patterns and accumulate statistics. It processes a `ciphertext` against patterns of Chi, Mu, and Psi wheels.

Sources: `[src/core/lib/Colossus.mjs:13-63]()`, `[src/core/operations/Colossus.mjs:20-25]()`, `[src/core/operations/Lorenz.mjs:18-28]()`

## SIGABA Machine Implementation

The `SIGABA` operation emulates the American ECM Mark II machine. It features a highly complex 15-rotor system:
- 5 Cipher Rotors
- 5 Control Rotors
- 5 Index Rotors

The `SigabaMachine` class uses `CRRotor` (Cipher/Control) and `IRotor` (Index) to simulate the three banks of rotors.

Sources: `[src/core/operations/SIGABA.mjs:16-26]()`, `[src/core/lib/SIGABA.mjs:11-11]()`

## Classical Ciphers

Beyond machines, CyberChef implements numerous classical ciphers using the `Operation` base class.

### Implementation Examples

| Cipher | Operation Class | Key Functions/Logic |
|--------|-----------------|---------------------|
| Rail Fence | `RailFenceCipherDecode` | Calculates `cycle = (key - 1) * 2` for zigzag mapping. |
| Affine | `AffineCipherEncode` | Uses modular arithmetic `(a * x + b) % 26`. |
| Bacon | `BaconCipherEncode` | Maps letters to 5-bit `A/B` sequences. |
| Bifid | `BifidCipherEncode` | Combines Polybius square with transposition. |

Sources: `[src/core/operations/RailFenceCipherDecode.mjs:13-21]()`, `[src/core/operations/RailFenceCipherDecode.mjs:61-75]()`, `[src/core/operations/BaconCipherEncode.mjs:17-25]()`

## Testing and Validation

The historical cipher implementations include comprehensive test suites that validate against known plaintext/ciphertext pairs and historical examples.

| Operation | Test File | Primary Focus |
|-----------|-----------|----------------|
| Enigma | `tests/operations/tests/Enigma.mjs` | Rotor stepping, ring settings, plugboard. |
| Bombe | `tests/operations/tests/Bombe.mjs` | Crib analysis, checking machine validation. |
| Multiple Bombe | `tests/operations/tests/MultipleBombe.mjs` | Brute-forcing rotor configurations. |
| Lorenz | `tests/operations/tests/Lorenz.mjs` | Lug settings and ITA2 formatting. |
| SIGABA | `tests/operations/tests/SIGABA.mjs` | 15-rotor stepping complexity. |

Sources: `[tests/operations/tests/Bombe.mjs:9-28]()`, `[tests/operations/tests/Bombe.mjs:89-106]()`, `[src/core/operations/MultipleBombe.mjs:49-56]()`

---

# Page: Magic Operation

# Magic Operation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/lib/Base64.mjs](src/core/lib/Base64.mjs)
- [src/core/lib/DateTime.mjs](src/core/lib/DateTime.mjs)
- [src/core/lib/Magic.mjs](src/core/lib/Magic.mjs)
- [src/core/operations/CSVToJSON.mjs](src/core/operations/CSVToJSON.mjs)
- [src/core/operations/Entropy.mjs](src/core/operations/Entropy.mjs)
- [src/core/operations/FrequencyDistribution.mjs](src/core/operations/FrequencyDistribution.mjs)
- [src/core/operations/FromBase64.mjs](src/core/operations/FromBase64.mjs)
- [src/core/operations/IndexOfCoincidence.mjs](src/core/operations/IndexOfCoincidence.mjs)
- [src/core/operations/Magic.mjs](src/core/operations/Magic.mjs)
- [src/core/operations/ROT13BruteForce.mjs](src/core/operations/ROT13BruteForce.mjs)
- [src/core/operations/ROT47BruteForce.mjs](src/core/operations/ROT47BruteForce.mjs)
- [src/core/operations/ShowOnMap.mjs](src/core/operations/ShowOnMap.mjs)
- [src/core/operations/ToHexdump.mjs](src/core/operations/ToHexdump.mjs)
- [src/core/operations/ToTable.mjs](src/core/operations/ToTable.mjs)
- [src/core/operations/ToUpperCase.mjs](src/core/operations/ToUpperCase.mjs)
- [src/web/utils/copyOverride.mjs](src/web/utils/copyOverride.mjs)
- [tests/operations/tests/Magic.mjs](tests/operations/tests/Magic.mjs)
- [tests/samples/Ciphers.mjs](tests/samples/Ciphers.mjs)
- [tests/samples/files/mp3example.mp3](tests/samples/files/mp3example.mp3)

</details>



The Magic Operation is CyberChef's automatic data analysis and transformation detection system. It analyzes input data to identify likely encodings, file types, languages, and suggests appropriate operations to decode or process the data. The system combines statistical analysis, pattern matching, and speculative execution to provide intelligent recommendations for data transformation workflows.

For information about individual operations that Magic might suggest, see other operation categories like [Cryptographic Operations](#4.3) and [Text Encoding Operations](#4.7).

## System Architecture

The Magic system consists of two primary components: the analysis engine and the operation interface.

```mermaid
graph TB
    subgraph "Magic Operation Interface [src/core/operations/Magic.mjs]"
        MagicOp["Magic Class"]
        Args["ingValues<br/>- depth<br/>- intensive<br/>- extLang<br/>- crib"]
        Presenter["present() method"]
    end
    
    subgraph "Analysis Engine [src/core/lib/Magic.mjs]"
        MagicLib["Magic Class"]
        OpCriteria["_generateOpCriteria()"]
        SpecExec["speculativeExecution()"]
    end
    
    subgraph "Detection Components"
        FileDetect["detectFileType()"]
        LangDetect["detectLanguage()"]
        EntropyCalc["calcEntropy()"]
        PatternMatch["outputCheckPasses()"]
    end
    
    subgraph "Data Sources"
        OpConfig["OperationConfig.json"]
        FileType["FileType.mjs"]
        LangFreqs["EXTENSIVE_LANG_FREQS"]
    end
    
    MagicOp --> MagicLib
    Args --> MagicLib
    MagicLib --> OpCriteria
    MagicLib --> SpecExec
    MagicLib --> FileDetect
    MagicLib --> LangDetect
    MagicLib --> EntropyCalc
    MagicLib --> PatternMatch
    
    OpCriteria --> OpConfig
    FileDetect --> FileType
    LangDetect --> LangFreqs
    
    SpecExec --> Presenter
    MagicOp --> Presenter
```

Sources: [src/core/operations/Magic.mjs:15-53](), [src/core/lib/Magic.mjs:17-31]()

## Detection Process Flow

The Magic system follows a multi-stage analysis process that combines static analysis with dynamic execution testing.

```mermaid
flowchart TD
    Input["Input Data<br/>(ArrayBuffer)"] --> InitMagic["Magic Constructor<br/>new Magic(buf, opCriteria)"]
    
    InitMagic --> StaticAnalysis["Static Analysis Phase"]
    StaticAnalysis --> FindOps["findMatchingInputOps()"]
    StaticAnalysis --> DetectFile["detectFileType()"]
    StaticAnalysis --> DetectLang["detectLanguage()"]
    StaticAnalysis --> CalcEnt["calcEntropy()"]
    
    FindOps --> SpecExec["speculativeExecution()"]
    DetectFile --> SpecExec
    DetectLang --> SpecExec
    CalcEnt --> SpecExec
    
    SpecExec --> RunOp["_runRecipe()"]
    RunOp --> CheckOutput["outputCheckPasses()"]
    CheckOutput --> Recurse["Recursive Analysis<br/>(depth > 0)"]
    
    Recurse --> BruteForce["bruteForce()<br/>(intensive mode)"]
    BruteForce --> Score["Score & Sort Results"]
    
    Score --> Present["present() HTML Output"]
```

Sources: [src/core/lib/Magic.mjs:26-31](), [src/core/lib/Magic.mjs:243-361](), [src/core/operations/Magic.mjs:62-80]()

## Core Analysis Components

### Entropy Calculation

The `calcEntropy()` method computes Shannon entropy to measure data randomness, helping distinguish between encrypted/compressed data and readable text.

| Entropy Range | Data Type | Typical Examples |
|---------------|-----------|------------------|
| 0-3 | Low entropy | Repetitive text, zeros |
| 3-5 | Normal text | English, source code |
| 5-7 | Compressed | ZIP, images |
| 7-8 | Encrypted | AES, random data |

Sources: [src/core/lib/Magic.mjs:120-135]()

### File Type Detection

The system leverages the `FileType.mjs` library to identify file formats using magic bytes signature matching.

```mermaid
graph LR
    Input["Input Bytes"] --> DetectFile["detectFileType()"]
    DetectFile --> FileTypeLib["FileType.mjs"]
    FileTypeLib --> MagicBytes["detectFileType()"]
    MagicBytes --> Result["File Type Result<br/>- name<br/>- extension<br/>- mime<br/>- description"]
```

Sources: [src/core/lib/Magic.mjs:103-113](), [src/core/lib/Magic.mjs:5]()

### Language Detection

Language identification uses Chi-squared statistical testing comparing input byte frequencies against known language frequency distributions.

```mermaid
graph TB
    Input["Input Data"] --> FreqDist["_freqDist()<br/>Calculate Byte Frequencies"]
    FreqDist --> LangFreqs["Language Frequency Tables<br/>COMMON_LANG_FREQS<br/>EXTENSIVE_LANG_FREQS"]
    LangFreqs --> ChiSqr["_chiSqr()<br/>Chi-Squared Test"]
    ChiSqr --> Score["Language Scores<br/>Sorted by Probability"]
```

Sources: [src/core/lib/Magic.mjs:67-93](), [src/core/lib/Magic.mjs:465-478](), [src/core/lib/Magic.mjs:803-809]()

## Operation Criteria System

The Magic system generates operation criteria from `OperationConfig.json` to identify which operations might be applicable to given input data.

### Criteria Generation

```mermaid
graph TD
    OpConfig["OperationConfig.json"] --> GenCriteria["_generateOpCriteria()"]
    GenCriteria --> Checks["Operation Checks<br/>- pattern (regex)<br/>- entropyRange<br/>- args<br/>- useful flag<br/>- output criteria"]
    Checks --> OpCriteria["Compiled Operation Criteria Array"]
    
    OpCriteria --> FindMatch["findMatchingInputOps()"]
    FindMatch --> EntropyCheck["Entropy Range Check"]
    FindMatch --> PatternCheck["Pattern Matching"]
    EntropyCheck --> Matches["Matching Operations"]
    PatternCheck --> Matches
```

Sources: [src/core/lib/Magic.mjs:430-453](), [src/core/lib/Magic.mjs:38-57]()

### Pattern Matching Process

The `findMatchingInputOps()` method filters operations based on:

1. **Entropy Range**: Input entropy must fall within operation's expected range `check.entropyRange` [src/core/lib/Magic.mjs:44-47]().
2. **Pattern Matching**: Input must match operation's regex patterns `check.pattern` [src/core/lib/Magic.mjs:49-51]().
3. **Previous Operation**: The system can track `this.prevOp` to avoid repeating the same transformation [src/core/lib/Magic.mjs:30]().

Sources: [src/core/lib/Magic.mjs:38-57]()

## Speculative Execution Engine

The core intelligence of Magic lies in its `speculativeExecution()` method, which recursively applies operations and analyzes results.

### Execution Flow

```mermaid
graph TD
    Start["speculativeExecution(depth, extLang, intensive, recipeConfig, useful, crib)"] --> DepthCheck["depth < 0?"]
    DepthCheck -->|Yes| Return["return []"]
    DepthCheck -->|No| FindOps["findMatchingInputOps()"]
    
    FindOps --> RecordProps["Record Current Data Properties<br/>- languageScores<br/>- fileType<br/>- isUTF8<br/>- entropy<br/>- matchingOps"]
    
    RecordProps --> ExecOps["Execute Each Matching Operation"]
    ExecOps --> RunRecipe["_runRecipe([opConfig])"]
    RunRecipe --> ValidateOutput["outputCheckPasses()"]
    
    ValidateOutput -->|Pass| Recurse["Recursive speculativeExecution(depth-1)"]
    ValidateOutput -->|Fail| Skip["Skip Operation"]
    
    Recurse --> Intensive["intensive mode?"]
    Intensive -->|Yes| BruteForce["bruteForce()"]
    Intensive -->|No| Prune["Prune Results"]
    
    BruteForce --> Prune
    Prune --> Sort["Sort by Score"]
    Sort --> Result["Sorted Results Array"]
```

Sources: [src/core/lib/Magic.mjs:243-361]()

### Recipe Execution

The `_runRecipe()` method executes operation sequences using the core CyberChef processing pipeline:

```mermaid
graph LR
    Input["Input ArrayBuffer"] --> Dish["new Dish()"]
    Dish --> Recipe["new Recipe(recipeConfig)"]
    Recipe --> Execute["recipe.execute(dish)"]
    Execute --> CheckComplete["recipe.lastRunOp === last operation?"]
    CheckComplete -->|Yes| GetResult["dish.get(Dish.ARRAY_BUFFER)"]
    CheckComplete -->|No| EmptyBuffer["return new ArrayBuffer()"]
```

Sources: [src/core/lib/Magic.mjs:370-390]()

## Brute Force Analysis

In intensive mode, Magic performs brute force analysis using common transformations. To maintain performance, only the first 100 bytes are sampled [src/core/lib/Magic.mjs:143]().

### Brute Force Operations

| Operation Type | Method | Range |
|---------------|--------|-------|
| XOR | 1-byte XOR | 1-255 [src/core/lib/Magic.mjs:147-155]() |
| Bit Rotation | Right rotation | 1-7 bits [src/core/lib/Magic.mjs:158-166]() |
| Character Encoding | Encode/Decode text | All supported encodings [src/core/lib/Magic.mjs:169-199]() |

```mermaid
graph TD
    BruteForce["bruteForce()"] --> Sample["Take 100-byte Sample"]
    Sample --> XORLoop["1-byte XOR (1-255)"]
    Sample --> RotateLoop["Bit Rotation (1-7)"]
    Sample --> EncLoop["Character Encodings"]
    
    XORLoop --> TestXOR["Test XOR Results"]
    RotateLoop --> TestRotate["Test Rotation Results"]
    EncLoop --> TestEnc["Test Encoding Results"]
    
    TestXOR --> ValidResults["Valid Results Array"]
    TestRotate --> ValidResults
    TestEnc --> ValidResults
```

Sources: [src/core/lib/Magic.mjs:142-201]()

## Output Analysis and Scoring

### Scoring Algorithm

The Magic system scores results based on multiple factors to rank the most likely successful transformations:

```mermaid
graph TD
    Results["Analysis Results"] --> BaseScore["Base Language Score<br/>(Chi-squared test)"]
    BaseScore --> UTF8Check["Valid UTF8?<br/>score -= 100"]
    UTF8Check --> FileCheck["File Type Detected?<br/>score = min(score, 500)"]
    FileCheck --> UsefulCheck["Useful Operation?<br/>score = min(score, 100)"]
    UsefulCheck --> RecipeLength["Add Recipe Length"]
    RecipeLength --> Entropy["Add Entropy Value"]
    Entropy --> FinalScore["Final Score"]
```

The scoring logic prioritizes:
1. **Language Detection**: Lower Chi-squared scores indicate better language matches [src/core/lib/Magic.mjs:332]().
2. **UTF-8 Validity**: Valid UTF-8 receives significant score boost (-100) [src/core/lib/Magic.mjs:336]().
3. **File Type Detection**: Detected files get capped scores (min 500) [src/core/lib/Magic.mjs:341]().
4. **Useful Operations**: Operations marked as "useful" get priority (min 100) [src/core/lib/Magic.mjs:345]().
5. **Recipe Complexity**: Shorter recipes preferred [src/core/lib/Magic.mjs:351]().
6. **Lower Entropy**: Less random data preferred [src/core/lib/Magic.mjs:352]().

Sources: [src/core/lib/Magic.mjs:328-360]()

### Output Validation

The `outputCheckPasses()` method validates operation results against criteria:

```mermaid
graph LR
    OutputData["Operation Output"] --> PatternCheck["Pattern Matching<br/>(regex test)"]
    OutputData --> EntropyCheck["Entropy Range Check"]
    OutputData --> MimeCheck["MIME Type Check<br/>(isType validation)"]
    
    PatternCheck --> Combine["Combine Results"]
    EntropyCheck --> Combine
    MimeCheck --> Combine
    Combine --> Pass["Pass/Fail Decision"]
```

Sources: [src/core/lib/Magic.mjs:210-227]()

## User Interface and Presentation

### Magic Operation Interface

The Magic operation provides user controls for customizing analysis behavior:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `Depth` | number | Maximum recursion levels [src/core/operations/Magic.mjs:33-36]() |
| `Intensive mode` | boolean | Enable brute force analysis [src/core/operations/Magic.mjs:38-41]() |
| `Extensive language support` | boolean | Use full language database [src/core/operations/Magic.mjs:43-46]() |
| `Crib` | string | Filter results by known plaintext [src/core/operations/Magic.mjs:48-51]() |

Sources: [src/core/operations/Magic.mjs:31-52]()

### Results Presentation

The `present()` method generates an interactive HTML table displaying analysis results:

```mermaid
graph TD
    Results["Magic Results Array"] --> TableGen["Generate HTML Table"]
    TableGen --> RecipeURL["Generate Recipe URLs<br/>Utils.encodeURIFragment"]
    TableGen --> Properties["Format Properties<br/>- Language scores<br/>- File type<br/>- Entropy<br/>- Valid UTF8"]
    
    RecipeURL --> ClickableLinks["Clickable Recipe Links"]
    Properties --> Tooltips["Bootstrap Tooltips"]
    
    ClickableLinks --> HTMLTable["Interactive HTML Table"]
    Tooltips --> HTMLTable
```

The presentation includes:
- **Clickable recipes**: Each result links to a URL that loads the suggested recipe [src/core/operations/Magic.mjs:115-118]().
- **Result snippets**: Truncated output preview [src/core/operations/Magic.mjs:152]().
- **Property analysis**: Language detection, file type, entropy scores [src/core/operations/Magic.mjs:153]().
- **Visual indicators**: Color-coded entropy levels and validation status [src/core/operations/Magic.mjs:124-125]().

Sources: [src/core/operations/Magic.mjs:88-164]()

---

# Page: Image Processing Operations

# Image Processing Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/config/scripts/newOperation.mjs](src/core/config/scripts/newOperation.mjs)
- [src/core/operations/BlurImage.mjs](src/core/operations/BlurImage.mjs)
- [src/core/operations/ContainImage.mjs](src/core/operations/ContainImage.mjs)
- [src/core/operations/CoverImage.mjs](src/core/operations/CoverImage.mjs)
- [src/core/operations/CropImage.mjs](src/core/operations/CropImage.mjs)
- [src/core/operations/DitherImage.mjs](src/core/operations/DitherImage.mjs)
- [src/core/operations/ExtractLSB.mjs](src/core/operations/ExtractLSB.mjs)
- [src/core/operations/FlipImage.mjs](src/core/operations/FlipImage.mjs)
- [src/core/operations/GenerateImage.mjs](src/core/operations/GenerateImage.mjs)
- [src/core/operations/ImageBrightnessContrast.mjs](src/core/operations/ImageBrightnessContrast.mjs)
- [src/core/operations/ImageFilter.mjs](src/core/operations/ImageFilter.mjs)
- [src/core/operations/ImageHueSaturationLightness.mjs](src/core/operations/ImageHueSaturationLightness.mjs)
- [src/core/operations/ImageOpacity.mjs](src/core/operations/ImageOpacity.mjs)
- [src/core/operations/InvertImage.mjs](src/core/operations/InvertImage.mjs)
- [src/core/operations/ResizeImage.mjs](src/core/operations/ResizeImage.mjs)
- [src/core/operations/RotateImage.mjs](src/core/operations/RotateImage.mjs)
- [src/core/operations/SharpenImage.mjs](src/core/operations/SharpenImage.mjs)
- [src/core/operations/Streebog.mjs](src/core/operations/Streebog.mjs)
- [src/core/operations/ViewBitPlane.mjs](src/core/operations/ViewBitPlane.mjs)
- [tests/operations/tests/ByteRepr.mjs](tests/operations/tests/ByteRepr.mjs)
- [tests/operations/tests/Hash.mjs](tests/operations/tests/Hash.mjs)
- [tests/operations/tests/Image.mjs](tests/operations/tests/Image.mjs)

</details>



This document covers CyberChef's image processing operations that provide comprehensive image manipulation capabilities using the Jimp library. These operations enable users to resize, filter, transform, and enhance images directly within the CyberChef interface.

For information about QR code and barcode operations, see [QR Code and Barcode Operations](#4.9). For file analysis including image metadata extraction, see [File Analysis Operations](#4.2).

## Architecture Overview

CyberChef's image processing operations are built around a consistent architecture that leverages the Jimp JavaScript image processing library. All image operations follow the standard CyberChef operation pattern while providing specialized image handling capabilities.

```mermaid
graph TB
    subgraph "Image Operation Flow"
        Input["ArrayBuffer Input"]
        Validation["Image Type Validation"]
        JimpLoad["Jimp.read()"]
        Processing["Image Processing"]
        OutputBuffer["ArrayBuffer Output"]
        HTMLPresent["HTML Presentation"]
    end
    
    subgraph "Core Dependencies"
        Jimp["Jimp Library"]
        FileType["isImage() Validation"]
        Base64["Base64 Encoding"]
        Worker["Worker Environment"]
    end
    
    subgraph "Error Handling"
        ValidationError["File Type Error"]
        LoadError["Image Load Error"]
        ProcessError["Processing Error"]
    end
    
    Input --> Validation
    Validation --> JimpLoad
    JimpLoad --> Processing
    Processing --> OutputBuffer
    OutputBuffer --> HTMLPresent
    
    Validation --> FileType
    JimpLoad --> Jimp
    Processing --> Jimp
    Processing --> Worker
    HTMLPresent --> Base64
    
    Validation -->|"Invalid Format"| ValidationError
    JimpLoad -->|"Load Failure"| LoadError
    Processing -->|"Processing Failure"| ProcessError
```

Sources: [src/core/operations/ResizeImage.mjs:17-149](), [src/core/operations/BlurImage.mjs:17-108](), [src/core/operations/RotateImage.mjs:17-94]()

## Core Dependencies and Libraries

### Jimp Library Integration

All image processing operations depend on the Jimp library, which provides comprehensive image manipulation capabilities in JavaScript. The operations import Jimp and use its methods for various transformations.

| Capability | Jimp Methods | Operations Using |
|------------|--------------|------------------|
| Resizing | `resize()`, `scaleToFit()`, `contain()`, `cover()` | `ResizeImage`, `ContainImage`, `CoverImage` |
| Filters | `blur()`, `greyscale()`, `sepia()`, `invert()`, `gaussian()` | `BlurImage`, `ImageFilter`, `InvertImage`, `SharpenImage` |
| Transformations | `rotate()`, `flip()`, `crop()` | `RotateImage`, `FlipImage`, `CropImage` |
| Adjustments | `brightness()`, `contrast()`, `opacity()`, `color()` | `ImageBrightnessContrast`, `ImageOpacity`, `ImageHueSaturationLightness` |
| Effects | `dither()` | `DitherImage` |
| Low-level Access | `scan()`, `setPixelColor()`, `bitmap` | `SharpenImage`, `GenerateImage`, `ViewBitPlane`, `ExtractLSB` |

### Supporting Utilities

```mermaid
graph LR
    subgraph "Utility Functions"
        FileTypeValidation["isImage()"]
        Base64Encoding["toBase64()"]
        WorkerDetection["isWorkerEnvironment()"]
        BinConversion["Utils.bin()"]
    end
    
    subgraph "File Paths"
        FileTypePath["src/core/lib/FileType.mjs"]
        Base64Path["src/core/lib/Base64.mjs"]
        UtilsPath["src/core/Utils.mjs"]
    end
    
    FileTypeValidation --> FileTypePath
    Base64Encoding --> Base64Path
    WorkerDetection --> UtilsPath
    BinConversion --> UtilsPath
```

Sources: [src/core/operations/ResizeImage.mjs:9-12](), [src/core/operations/BlurImage.mjs:9-12](), [src/core/operations/GenerateImage.mjs:9-13]()

## Common Operation Pattern

### Standard Operation Structure

All image processing operations follow a consistent structure that extends the base `Operation` class:

```mermaid
graph TB
    subgraph "Operation Class Structure"
        Constructor["constructor()"]
        RunMethod["async run(input, args)"]
        PresentMethod["present(data)"]
    end
    
    subgraph "Constructor Properties"
        Name["this.name"]
        Module["this.module = 'Image'"]
        Description["this.description"]
        InputType["this.inputType = 'ArrayBuffer'"]
        OutputType["this.outputType = 'ArrayBuffer'"]
        PresentType["this.presentType = 'html'"]
        Args["this.args[]"]
    end
    
    subgraph "Processing Flow"
        InputValidation["isImage(input)"]
        JimpRead["await Jimp.read(input)"]
        ImageProcessing["Jimp operations"]
        BufferOutput["image.getBuffer(mime)"]
        ErrorHandling["try/catch blocks"]
    end
    
    Constructor --> Name
    Constructor --> Module
    Constructor --> InputType
    Constructor --> OutputType
    Constructor --> PresentType
    Constructor --> Args
    
    RunMethod --> InputValidation
    RunMethod --> JimpRead
    RunMethod --> ImageProcessing
    RunMethod --> BufferOutput
    RunMethod --> ErrorHandling
```

Sources: [src/core/operations/ResizeImage.mjs:17-68](), [src/core/operations/BlurImage.mjs:17-45](), [src/core/operations/RotateImage.mjs:17-39]()

### GIF Format Handling

A notable pattern across all operations is special handling for GIF files, which are converted to PNG format during processing because Jimp's GIF support is often read-only or limited for manipulation:

```mermaid
graph LR
    subgraph "Output Buffer Logic"
        CheckMIME["image.mime"]
        IsGIF{"mime === 'image/gif'"}
        PNGBuffer["getBuffer(JimpMime.png)"]
        OriginalBuffer["getBuffer(image.mime)"]
        ReturnBuffer["return imageBuffer.buffer"]
    end
    
    CheckMIME --> IsGIF
    IsGIF -->|"Yes"| PNGBuffer
    IsGIF -->|"No"| OriginalBuffer
    PNGBuffer --> ReturnBuffer
    OriginalBuffer --> ReturnBuffer
```

Sources: [src/core/operations/ResizeImage.mjs:123-128](), [src/core/operations/BlurImage.mjs:80-85](), [src/core/operations/RotateImage.mjs:65-70]()

## Operation Categories

### Geometric Transformations

These operations modify the size, shape, or orientation of images:

| Operation | Primary Function | Key Parameters |
|-----------|------------------|----------------|
| `ResizeImage` | Resize to specific dimensions | Width, Height, Unit Type, Aspect Ratio, Algorithm |
| `RotateImage` | Rotate by degrees | Rotation Amount |
| `FlipImage` | Mirror horizontally/vertically | Axis (Horizontal/Vertical) |
| `CropImage` | Extract image region | X/Y Position, Width/Height |
| `ContainImage` | Scale with letterboxing | Width, Height, Alignment, Algorithm, Opaque Background |
| `CoverImage` | Scale to fill, may clip | Width, Height, Alignment, Algorithm |

### Color and Tone Adjustments

These operations modify the color characteristics of images:

| Operation | Primary Function | Key Parameters |
|-----------|------------------|----------------|
| `ImageBrightnessContrast` | Adjust brightness/contrast | Brightness (-100 to 100), Contrast (-100 to 100) |
| `ImageHueSaturationLightness` | Adjust HSL values | Hue, Saturation, Lightness |
| `ImageOpacity` | Adjust transparency | Opacity (0-100%) |
| `InvertImage` | Invert colors | No parameters |

### Filters and Effects

These operations apply visual filters and effects:

| Operation | Primary Function | Key Parameters |
|-----------|------------------|----------------|
| `BlurImage` | Apply blur effect | Amount, Type (Fast/Gaussian) |
| `ImageFilter` | Apply color filters | Filter Type (Greyscale/Sepia) |
| `DitherImage` | Apply dithering effect | No parameters |
| `SharpenImage` | Unsharp mask sharpening | Radius, Amount, Threshold |

Sources: [src/core/operations/ResizeImage.mjs:25-27](), [src/core/operations/BlurImage.mjs:25-27](), [src/core/operations/SharpenImage.mjs:25-27]()

## Resizing Algorithms

CyberChef supports multiple resizing algorithms through Jimp's `ResizeStrategy` constants:

```mermaid
graph TB
    subgraph "Resize Algorithm Mapping"
        NearestNeighbor["'Nearest Neighbour'"]
        Bilinear["'Bilinear'"]
        Bicubic["'Bicubic'"]
        Hermite["'Hermite'"]
        Bezier["'Bezier'"]
    end
    
    subgraph "Jimp Constants"
        JimpNearest["ResizeStrategy.NEAREST_NEIGHBOR"]
        JimpBilinear["ResizeStrategy.BILINEAR"]
        JimpBicubic["ResizeStrategy.BICUBIC"]
        JimpHermite["ResizeStrategy.HERMITE"]
        JimpBezier["ResizeStrategy.BEZIER"]
    end
    
    NearestNeighbor --> JimpNearest
    Bilinear --> JimpBilinear
    Bicubic --> JimpBicubic
    Hermite --> JimpHermite
    Bezier --> JimpBezier
```

Sources: [src/core/operations/ResizeImage.mjs:82-88](), [src/core/operations/ContainImage.mjs:91-97]()

## Steganography and Rendering

### Image Rendering and Generation
`GenerateImage` allows creating an image from raw bytes, supporting various modes like Greyscale, RGB, and Bits.
`Render Image` (as seen in tests) is used to display various formats (Raw, Hex, Base64) as HTML `<img>` tags.

### Steganography Operations
*   **ExtractLSB**: Extracts the Least Significant Bits from pixel data to reveal hidden information.
*   **ViewBitPlane**: Visualizes specific bit planes of an image to detect anomalies or hidden patterns.

Sources: [src/core/operations/GenerateImage.mjs:18-50](), [tests/operations/tests/Image.mjs:14-47]()

## Input Validation and Error Handling

### File Type Validation
All image operations use the `isImage()` function to validate input before processing. If validation fails, an `OperationError` is thrown.

### Error Handling Pattern
Each operation implements comprehensive error handling with specific error messages for loading and processing stages.

| Error Type | Trigger | Example Message |
|------------|---------|-----------------|
| File Type Error | Invalid input format | "Invalid file type." |
| Image Load Error | `Jimp.read()` failure | "Error loading image. (${err})" |
| Processing Error | Operation-specific failure | "Error resizing image. (${err})" |

Sources: [src/core/operations/ResizeImage.mjs:90-99](), [src/core/operations/BlurImage.mjs:55-64](), [src/core/operations/RotateImage.mjs:49-58]()

## Worker Environment Support

Image processing operations support execution in web worker environments and provide status updates using `self.sendStatusMessage()`. This is crucial for long-running operations like Gaussian blur or image sharpening.

```mermaid
graph TB
    subgraph "Worker Support Pattern"
        WorkerCheck["isWorkerEnvironment()"]
        SendStatus["self.sendStatusMessage()"]
    end
    
    subgraph "Status Message Examples"
        ResizingMsg["'Resizing image...'"]
        BlurringMsg["'Fast blurring image...'"]
        GeneratingMsg["'Generating image from data...'"]
        SharpeningMsg["'Sharpening image... (Cloning image)'"]
    end
    
    WorkerCheck --> SendStatus
    SendStatus --> ResizingMsg
    SendStatus --> BlurringMsg
    SendStatus --> GeneratingMsg
    SendStatus --> SharpeningMsg
```

Sources: [src/core/operations/ResizeImage.mjs:106-107](), [src/core/operations/BlurImage.mjs:68-69](), [src/core/operations/GenerateImage.mjs:88-89](), [src/core/operations/SharpenImage.mjs:75-76]()

## HTML Presentation

All image operations implement a `present()` method that generates HTML for displaying processed images in the web interface using Data URIs.

```mermaid
graph LR
    subgraph "Presentation Flow"
        ArrayBufferData["ArrayBuffer data"]
        CreateUint8Array["new Uint8Array(data)"]
        ValidateType["isImage(dataArray)"]
        Base64Encode["toBase64(dataArray)"]
        GenerateHTML["<img src='data:${type};base64,${base64}'>"]
    end
    
    ArrayBufferData --> CreateUint8Array
    CreateUint8Array --> ValidateType
    ValidateType --> Base64Encode
    Base64Encode --> GenerateHTML
```

Sources: [src/core/operations/ResizeImage.mjs:139-149](), [src/core/operations/BlurImage.mjs:97-107](), [src/core/operations/RotateImage.mjs:81-91]()

---

# Page: Text Encoding Operations

# Text Encoding Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/lib/Base45.mjs](src/core/lib/Base45.mjs)
- [src/core/lib/Base64.mjs](src/core/lib/Base64.mjs)
- [src/core/lib/Base85.mjs](src/core/lib/Base85.mjs)
- [src/core/lib/Binary.mjs](src/core/lib/Binary.mjs)
- [src/core/lib/BitwiseOp.mjs](src/core/lib/BitwiseOp.mjs)
- [src/core/lib/Braille.mjs](src/core/lib/Braille.mjs)
- [src/core/lib/ChrEnc.mjs](src/core/lib/ChrEnc.mjs)
- [src/core/lib/Decimal.mjs](src/core/lib/Decimal.mjs)
- [src/core/lib/Hex.mjs](src/core/lib/Hex.mjs)
- [src/core/operations/ADD.mjs](src/core/operations/ADD.mjs)
- [src/core/operations/AND.mjs](src/core/operations/AND.mjs)
- [src/core/operations/CitrixCTX1Decode.mjs](src/core/operations/CitrixCTX1Decode.mjs)
- [src/core/operations/CitrixCTX1Encode.mjs](src/core/operations/CitrixCTX1Encode.mjs)
- [src/core/operations/DecodeText.mjs](src/core/operations/DecodeText.mjs)
- [src/core/operations/EncodeText.mjs](src/core/operations/EncodeText.mjs)
- [src/core/operations/EscapeUnicodeCharacters.mjs](src/core/operations/EscapeUnicodeCharacters.mjs)
- [src/core/operations/FromBCD.mjs](src/core/operations/FromBCD.mjs)
- [src/core/operations/FromBase.mjs](src/core/operations/FromBase.mjs)
- [src/core/operations/FromBase45.mjs](src/core/operations/FromBase45.mjs)
- [src/core/operations/FromBase58.mjs](src/core/operations/FromBase58.mjs)
- [src/core/operations/FromBase64.mjs](src/core/operations/FromBase64.mjs)
- [src/core/operations/FromBase85.mjs](src/core/operations/FromBase85.mjs)
- [src/core/operations/FromBinary.mjs](src/core/operations/FromBinary.mjs)
- [src/core/operations/FromBraille.mjs](src/core/operations/FromBraille.mjs)
- [src/core/operations/FromCaseInsensitiveRegex.mjs](src/core/operations/FromCaseInsensitiveRegex.mjs)
- [src/core/operations/FromCharcode.mjs](src/core/operations/FromCharcode.mjs)
- [src/core/operations/FromDecimal.mjs](src/core/operations/FromDecimal.mjs)
- [src/core/operations/FromHTMLEntity.mjs](src/core/operations/FromHTMLEntity.mjs)
- [src/core/operations/FromHex.mjs](src/core/operations/FromHex.mjs)
- [src/core/operations/FromHexContent.mjs](src/core/operations/FromHexContent.mjs)
- [src/core/operations/FromOctal.mjs](src/core/operations/FromOctal.mjs)
- [src/core/operations/FromQuotedPrintable.mjs](src/core/operations/FromQuotedPrintable.mjs)
- [src/core/operations/MIMEDecoding.mjs](src/core/operations/MIMEDecoding.mjs)
- [src/core/operations/NOT.mjs](src/core/operations/NOT.mjs)
- [src/core/operations/NormaliseUnicode.mjs](src/core/operations/NormaliseUnicode.mjs)
- [src/core/operations/OR.mjs](src/core/operations/OR.mjs)
- [src/core/operations/ParseTCP.mjs](src/core/operations/ParseTCP.mjs)
- [src/core/operations/SUB.mjs](src/core/operations/SUB.mjs)
- [src/core/operations/Scrypt.mjs](src/core/operations/Scrypt.mjs)
- [src/core/operations/StripHTMLTags.mjs](src/core/operations/StripHTMLTags.mjs)
- [src/core/operations/TextEncodingBruteForce.mjs](src/core/operations/TextEncodingBruteForce.mjs)
- [src/core/operations/ToBCD.mjs](src/core/operations/ToBCD.mjs)
- [src/core/operations/ToBase.mjs](src/core/operations/ToBase.mjs)
- [src/core/operations/ToBase45.mjs](src/core/operations/ToBase45.mjs)
- [src/core/operations/ToBase58.mjs](src/core/operations/ToBase58.mjs)
- [src/core/operations/ToBase85.mjs](src/core/operations/ToBase85.mjs)
- [src/core/operations/ToBinary.mjs](src/core/operations/ToBinary.mjs)
- [src/core/operations/ToBraille.mjs](src/core/operations/ToBraille.mjs)
- [src/core/operations/ToCaseInsensitiveRegex.mjs](src/core/operations/ToCaseInsensitiveRegex.mjs)
- [src/core/operations/ToCharcode.mjs](src/core/operations/ToCharcode.mjs)
- [src/core/operations/ToDecimal.mjs](src/core/operations/ToDecimal.mjs)
- [src/core/operations/ToHTMLEntity.mjs](src/core/operations/ToHTMLEntity.mjs)
- [src/core/operations/ToHex.mjs](src/core/operations/ToHex.mjs)
- [src/core/operations/ToHexContent.mjs](src/core/operations/ToHexContent.mjs)
- [src/core/operations/ToOctal.mjs](src/core/operations/ToOctal.mjs)
- [src/core/operations/ToQuotedPrintable.mjs](src/core/operations/ToQuotedPrintable.mjs)
- [src/core/operations/ToUpperCase.mjs](src/core/operations/ToUpperCase.mjs)
- [src/core/operations/UnescapeUnicodeCharacters.mjs](src/core/operations/UnescapeUnicodeCharacters.mjs)
- [src/core/operations/XOR.mjs](src/core/operations/XOR.mjs)
- [src/core/operations/XORBruteForce.mjs](src/core/operations/XORBruteForce.mjs)
- [src/web/utils/editorUtils.mjs](src/web/utils/editorUtils.mjs)
- [src/web/utils/htmlWidget.mjs](src/web/utils/htmlWidget.mjs)
- [tests/lib/TestRegister.mjs](tests/lib/TestRegister.mjs)
- [tests/lib/utils.mjs](tests/lib/utils.mjs)
- [tests/node/sampleData/pic.jpg](tests/node/sampleData/pic.jpg)
- [tests/operations/tests/Base45.mjs](tests/operations/tests/Base45.mjs)
- [tests/operations/tests/Base85.mjs](tests/operations/tests/Base85.mjs)
- [tests/operations/tests/Hex.mjs](tests/operations/tests/Hex.mjs)
- [tests/operations/tests/MIMEDecoding.mjs](tests/operations/tests/MIMEDecoding.mjs)
- [tests/operations/tests/Magic.mjs](tests/operations/tests/Magic.mjs)
- [tests/operations/tests/NormaliseUnicode.mjs](tests/operations/tests/NormaliseUnicode.mjs)
- [tests/operations/tests/ToFromInsensitiveRegex.mjs](tests/operations/tests/ToFromInsensitiveRegex.mjs)
- [tests/samples/Ciphers.mjs](tests/samples/Ciphers.mjs)

</details>



## Purpose and Scope

Text encoding operations in CyberChef facilitate conversion between diverse text representation formats. This includes standard binary-to-text encodings (Base64, Base85, Base58, Base45, Base32), character set transformations (UTF, EBCDIC, OEM), and specialized notations such as Braille, Morse code, and Punycode. These operations are critical for data normalization, protocol analysis, and bypassing environment-specific character restrictions.

This section details the implementation of text-based encoding operations. For binary file format operations, see [4.2 File Analysis Operations](). For cryptographic encoding operations, see [4.3 Cryptographic Operations]().

## Operation Architecture

Text encoding operations extend the base `Operation` class [src/core/Operation.mjs:15](). They leverage specialized library files (e.g., `Base64.mjs`, `Hex.mjs`, `ChrEnc.mjs`) to perform the underlying transformations.

### Natural Language to Code Entity Space: Encodings
This diagram maps common encoding concepts to their specific implementation classes and library utilities.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        B64["Base64 Encoding"]
        HEX["Hexadecimal String"]
        CHRENC["Character Encodings (UTF-8, EBCDIC)"]
        MIME["MIME Header Decoding"]
    end

    subgraph "Code Entity Space (Operations)"
        OpB64["FromBase64 / ToBase64"]
        OpHex["FromHex / ToHex"]
        OpEnc["EncodeText / DecodeText"]
        OpMIME["MIMEDecoding"]
    end

    subgraph "Code Entity Space (Libraries)"
        LibB64["Base64.mjs"]
        LibHex["Hex.mjs"]
        LibChr["ChrEnc.mjs"]
    end

    B64 --> OpB64
    HEX --> OpHex
    CHRENC --> OpEnc
    MIME --> OpMIME

    OpB64 --> LibB64
    OpHex --> LibHex
    OpEnc --> LibChr
    OpMIME --> LibB64
    OpMIME --> LibHex
```

Sources: [src/core/operations/FromBase64.mjs](), [src/core/operations/ToHex.mjs](), [src/core/operations/MIMEDecoding.mjs](), [src/core/lib/Base64.mjs](), [src/core/lib/Hex.mjs](), [src/core/lib/ChrEnc.mjs]()

## Base Encoding Implementations

### Base64
CyberChef provides a flexible Base64 implementation supporting various alphabets (RFC 4648, URL safe, itoa64, etc.) [src/core/lib/Base64.mjs:165-183](). The `fromBase64` function includes a `strictMode` that validates padding placement and input length (4n+1 rejection) [src/core/lib/Base64.mjs:104-125]().

### Base85 (Ascii85)
Base85 processes data in 5-character blocks, converting them to 32-bit integers [src/core/operations/FromBase85.mjs:132-137]().
- **Alphabet Variants**: Standard (`!-u`), Z85 (ZeroMQ), and IPv6 [src/core/lib/Base85.mjs:14-27]().
- **Zero Grouping**: Supports the `z` character to represent four null bytes [src/core/operations/FromBase85.mjs:116-118]().
- **Delimiters**: Handles Adobe-style `<~` and `~>` markers [src/core/operations/FromBase85.mjs:99-100]().

### Hexadecimal
Hex operations manage conversion between byte arrays and string representations.
- **`toHex`**: Supports various delimiters (Space, Percent, 0x, etc.) and line sizing for formatting [src/core/lib/Hex.mjs:31-60]().
- **`toHexFast`**: An optimized version for raw conversion without delimiters [src/core/lib/Hex.mjs:73-85]().
- **Highlighting**: `ToHex` implements complex `highlight` and `highlightReverse` logic to map character positions between raw bytes and delimited hex strings, accounting for line feeds and variable delimiter lengths [src/core/operations/ToHex.mjs:69-129]().

Sources: [src/core/lib/Base64.mjs](), [src/core/operations/FromBase85.mjs](), [src/core/lib/Hex.mjs](), [src/core/operations/ToHex.mjs]()

## Character Encoding and Brute Force

CyberChef supports a vast array of character encodings via the `codepage` library, mapped in `ChrEnc.mjs` [src/core/lib/ChrEnc.mjs:14-166]().

### Text Encoding Brute Force
The `TextEncodingBruteForce` operation iterates through all supported `CHR_ENC_CODE_PAGES` to attempt decoding or encoding of the input [src/core/operations/TextEncodingBruteForce.mjs:57-67]().

**Brute Force Data Flow**

```mermaid
graph TD
    Input["Input String"]
    Mode{"Mode: Encode/Decode?"}
    Loop["Iterate CHR_ENC_CODE_PAGES"]
    CP["cptable.utils.decode/encode"]
    Table["present(encodings)"]
    Result["HTML Table Output"]

    Input --> Mode
    Mode --> Loop
    Loop --> CP
    CP --> Table
    Table --> Result
```

Sources: [src/core/operations/TextEncodingBruteForce.mjs:52-88](), [src/core/lib/ChrEnc.mjs]()

## Specialized Text Operations

### MIME Decoding
`MIMEDecoding` processes RFC 2047 header extensions [src/core/operations/MIMEDecoding.mjs:28](). It identifies encoded words (e.g., `=?utf-8?Q?...?=`), determines the encoding type ('B' for Base64 or 'Q' for Quoted-Printable), and converts the resulting bytes using the specified charset [src/core/operations/MIMEDecoding.mjs:63-107]().

### Case Insensitive Regex
`ToCaseInsensitiveRegex` transforms a standard regex into a version that uses character classes (e.g., `[aA]`) to simulate case-insensitivity when flags are unavailable [src/core/operations/ToCaseInsensitiveRegex.mjs:24](). It uses a series of complex replacements to handle ranges like `[A-Z]` becoming `[A-Za-z]` [src/core/operations/ToCaseInsensitiveRegex.mjs:65-90]().

### Braille
Conversion between ASCII and Unicode Braille symbols (6-dot) is performed via index mapping in `Braille.mjs` [src/core/lib/Braille.mjs:12-15]().

Sources: [src/core/operations/MIMEDecoding.mjs](), [src/core/operations/ToCaseInsensitiveRegex.mjs](), [src/core/lib/Braille.mjs]()

## Validation and Testing

Operations include `checks` arrays containing regex patterns to enable the "Magic" operation and automatic UI suggestions [src/core/operations/FromBase85.mjs:47-75]().

The `TestRegister` class is used to define and execute unit tests for these operations, ensuring output matches expected values or regex patterns [tests/lib/TestRegister.mjs:68-131]().

**Example Test Case (Base85)**:
Tests verify standard Wikipedia examples, null-byte compression ('z'), and error handling for invalid characters [tests/operations/tests/Base85.mjs:23-70]().

Sources: [src/core/operations/FromBase85.mjs:47-75](), [tests/lib/TestRegister.mjs](), [tests/operations/tests/Base85.mjs]()

---

# Page: Data Extraction Operations

# Data Extraction Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [src/core/errors/index.mjs](src/core/errors/index.mjs)
- [src/core/lib/Arithmetic.mjs](src/core/lib/Arithmetic.mjs)
- [src/core/lib/Charts.mjs](src/core/lib/Charts.mjs)
- [src/core/lib/Code.mjs](src/core/lib/Code.mjs)
- [src/core/lib/ConvertCoordinates.mjs](src/core/lib/ConvertCoordinates.mjs)
- [src/core/lib/Extract.mjs](src/core/lib/Extract.mjs)
- [src/core/lib/IP.mjs](src/core/lib/IP.mjs)
- [src/core/lib/JA4.mjs](src/core/lib/JA4.mjs)
- [src/core/lib/LoremIpsum.mjs](src/core/lib/LoremIpsum.mjs)
- [src/core/lib/Protobuf.mjs](src/core/lib/Protobuf.mjs)
- [src/core/lib/PublicKey.mjs](src/core/lib/PublicKey.mjs)
- [src/core/lib/Sort.mjs](src/core/lib/Sort.mjs)
- [src/core/lib/TLS.mjs](src/core/lib/TLS.mjs)
- [src/core/operations/AlternatingCaps.mjs](src/core/operations/AlternatingCaps.mjs)
- [src/core/operations/AnalyseUUID.mjs](src/core/operations/AnalyseUUID.mjs)
- [src/core/operations/AvroToJSON.mjs](src/core/operations/AvroToJSON.mjs)
- [src/core/operations/BSONDeserialise.mjs](src/core/operations/BSONDeserialise.mjs)
- [src/core/operations/BSONSerialise.mjs](src/core/operations/BSONSerialise.mjs)
- [src/core/operations/Bzip2Compress.mjs](src/core/operations/Bzip2Compress.mjs)
- [src/core/operations/CBORDecode.mjs](src/core/operations/CBORDecode.mjs)
- [src/core/operations/CBOREncode.mjs](src/core/operations/CBOREncode.mjs)
- [src/core/operations/CSSBeautify.mjs](src/core/operations/CSSBeautify.mjs)
- [src/core/operations/CSSMinify.mjs](src/core/operations/CSSMinify.mjs)
- [src/core/operations/CartesianProduct.mjs](src/core/operations/CartesianProduct.mjs)
- [src/core/operations/ChangeIPFormat.mjs](src/core/operations/ChangeIPFormat.mjs)
- [src/core/operations/ConvertCoordinateFormat.mjs](src/core/operations/ConvertCoordinateFormat.mjs)
- [src/core/operations/DNSOverHTTPS.mjs](src/core/operations/DNSOverHTTPS.mjs)
- [src/core/operations/DateTimeDelta.mjs](src/core/operations/DateTimeDelta.mjs)
- [src/core/operations/DeriveEVPKey.mjs](src/core/operations/DeriveEVPKey.mjs)
- [src/core/operations/Divide.mjs](src/core/operations/Divide.mjs)
- [src/core/operations/ExtractDates.mjs](src/core/operations/ExtractDates.mjs)
- [src/core/operations/ExtractDomains.mjs](src/core/operations/ExtractDomains.mjs)
- [src/core/operations/ExtractEmailAddresses.mjs](src/core/operations/ExtractEmailAddresses.mjs)
- [src/core/operations/ExtractFilePaths.mjs](src/core/operations/ExtractFilePaths.mjs)
- [src/core/operations/ExtractHashes.mjs](src/core/operations/ExtractHashes.mjs)
- [src/core/operations/ExtractIPAddresses.mjs](src/core/operations/ExtractIPAddresses.mjs)
- [src/core/operations/ExtractMACAddresses.mjs](src/core/operations/ExtractMACAddresses.mjs)
- [src/core/operations/ExtractURLs.mjs](src/core/operations/ExtractURLs.mjs)
- [src/core/operations/FangURL.mjs](src/core/operations/FangURL.mjs)
- [src/core/operations/FileTree.mjs](src/core/operations/FileTree.mjs)
- [src/core/operations/FromFloat.mjs](src/core/operations/FromFloat.mjs)
- [src/core/operations/FromMessagePack.mjs](src/core/operations/FromMessagePack.mjs)
- [src/core/operations/FromUNIXTimestamp.mjs](src/core/operations/FromUNIXTimestamp.mjs)
- [src/core/operations/GenerateDeBruijnSequence.mjs](src/core/operations/GenerateDeBruijnSequence.mjs)
- [src/core/operations/GenerateHOTP.mjs](src/core/operations/GenerateHOTP.mjs)
- [src/core/operations/GenerateLoremIpsum.mjs](src/core/operations/GenerateLoremIpsum.mjs)
- [src/core/operations/GenerateTOTP.mjs](src/core/operations/GenerateTOTP.mjs)
- [src/core/operations/GenerateUUID.mjs](src/core/operations/GenerateUUID.mjs)
- [src/core/operations/GroupIPAddresses.mjs](src/core/operations/GroupIPAddresses.mjs)
- [src/core/operations/HTMLToText.mjs](src/core/operations/HTMLToText.mjs)
- [src/core/operations/HeatmapChart.mjs](src/core/operations/HeatmapChart.mjs)
- [src/core/operations/HexDensityChart.mjs](src/core/operations/HexDensityChart.mjs)
- [src/core/operations/HexToObjectIdentifier.mjs](src/core/operations/HexToObjectIdentifier.mjs)
- [src/core/operations/HexToPEM.mjs](src/core/operations/HexToPEM.mjs)
- [src/core/operations/IPv6TransitionAddresses.mjs](src/core/operations/IPv6TransitionAddresses.mjs)
- [src/core/operations/JA4Fingerprint.mjs](src/core/operations/JA4Fingerprint.mjs)
- [src/core/operations/JA4ServerFingerprint.mjs](src/core/operations/JA4ServerFingerprint.mjs)
- [src/core/operations/JPathExpression.mjs](src/core/operations/JPathExpression.mjs)
- [src/core/operations/JSONBeautify.mjs](src/core/operations/JSONBeautify.mjs)
- [src/core/operations/JSONMinify.mjs](src/core/operations/JSONMinify.mjs)
- [src/core/operations/JSONToCSV.mjs](src/core/operations/JSONToCSV.mjs)
- [src/core/operations/JavaScriptBeautify.mjs](src/core/operations/JavaScriptBeautify.mjs)
- [src/core/operations/JavaScriptParser.mjs](src/core/operations/JavaScriptParser.mjs)
- [src/core/operations/LZ4Compress.mjs](src/core/operations/LZ4Compress.mjs)
- [src/core/operations/LZ4Decompress.mjs](src/core/operations/LZ4Decompress.mjs)
- [src/core/operations/LZMACompress.mjs](src/core/operations/LZMACompress.mjs)
- [src/core/operations/LZMADecompress.mjs](src/core/operations/LZMADecompress.mjs)
- [src/core/operations/Mean.mjs](src/core/operations/Mean.mjs)
- [src/core/operations/Median.mjs](src/core/operations/Median.mjs)
- [src/core/operations/Multiply.mjs](src/core/operations/Multiply.mjs)
- [src/core/operations/Numberwang.mjs](src/core/operations/Numberwang.mjs)
- [src/core/operations/ObjectIdentifierToHex.mjs](src/core/operations/ObjectIdentifierToHex.mjs)
- [src/core/operations/PEMToHex.mjs](src/core/operations/PEMToHex.mjs)
- [src/core/operations/PHPDeserialize.mjs](src/core/operations/PHPDeserialize.mjs)
- [src/core/operations/PLISTViewer.mjs](src/core/operations/PLISTViewer.mjs)
- [src/core/operations/ParseASN1HexString.mjs](src/core/operations/ParseASN1HexString.mjs)
- [src/core/operations/ParseCSR.mjs](src/core/operations/ParseCSR.mjs)
- [src/core/operations/ParseDateTime.mjs](src/core/operations/ParseDateTime.mjs)
- [src/core/operations/ParseEthernetFrame.mjs](src/core/operations/ParseEthernetFrame.mjs)
- [src/core/operations/ParseIPRange.mjs](src/core/operations/ParseIPRange.mjs)
- [src/core/operations/ParseIPv4Header.mjs](src/core/operations/ParseIPv4Header.mjs)
- [src/core/operations/ParseIPv6Address.mjs](src/core/operations/ParseIPv6Address.mjs)
- [src/core/operations/ParseObjectIDTimestamp.mjs](src/core/operations/ParseObjectIDTimestamp.mjs)
- [src/core/operations/ParseUDP.mjs](src/core/operations/ParseUDP.mjs)
- [src/core/operations/ParseUNIXFilePermissions.mjs](src/core/operations/ParseUNIXFilePermissions.mjs)
- [src/core/operations/ParseX509CRL.mjs](src/core/operations/ParseX509CRL.mjs)
- [src/core/operations/ParseX509Certificate.mjs](src/core/operations/ParseX509Certificate.mjs)
- [src/core/operations/PowerSet.mjs](src/core/operations/PowerSet.mjs)
- [src/core/operations/ProtobufDecode.mjs](src/core/operations/ProtobufDecode.mjs)
- [src/core/operations/ProtobufEncode.mjs](src/core/operations/ProtobufEncode.mjs)
- [src/core/operations/RAKE.mjs](src/core/operations/RAKE.mjs)
- [src/core/operations/RegularExpression.mjs](src/core/operations/RegularExpression.mjs)
- [src/core/operations/RenderMarkdown.mjs](src/core/operations/RenderMarkdown.mjs)
- [src/core/operations/SQLBeautify.mjs](src/core/operations/SQLBeautify.mjs)
- [src/core/operations/SQLMinify.mjs](src/core/operations/SQLMinify.mjs)
- [src/core/operations/ScatterChart.mjs](src/core/operations/ScatterChart.mjs)
- [src/core/operations/SeriesChart.mjs](src/core/operations/SeriesChart.mjs)
- [src/core/operations/SetDifference.mjs](src/core/operations/SetDifference.mjs)
- [src/core/operations/SetIntersection.mjs](src/core/operations/SetIntersection.mjs)
- [src/core/operations/SetUnion.mjs](src/core/operations/SetUnion.mjs)
- [src/core/operations/Sleep.mjs](src/core/operations/Sleep.mjs)
- [src/core/operations/Sort.mjs](src/core/operations/Sort.mjs)
- [src/core/operations/StandardDeviation.mjs](src/core/operations/StandardDeviation.mjs)
- [src/core/operations/Strings.mjs](src/core/operations/Strings.mjs)
- [src/core/operations/Subtract.mjs](src/core/operations/Subtract.mjs)
- [src/core/operations/Sum.mjs](src/core/operations/Sum.mjs)
- [src/core/operations/SymmetricDifference.mjs](src/core/operations/SymmetricDifference.mjs)
- [src/core/operations/TCPIPChecksum.mjs](src/core/operations/TCPIPChecksum.mjs)
- [src/core/operations/ToCamelCase.mjs](src/core/operations/ToCamelCase.mjs)
- [src/core/operations/ToFloat.mjs](src/core/operations/ToFloat.mjs)
- [src/core/operations/ToKebabCase.mjs](src/core/operations/ToKebabCase.mjs)
- [src/core/operations/ToMessagePack.mjs](src/core/operations/ToMessagePack.mjs)
- [src/core/operations/ToSnakeCase.mjs](src/core/operations/ToSnakeCase.mjs)
- [src/core/operations/ToUNIXTimestamp.mjs](src/core/operations/ToUNIXTimestamp.mjs)
- [src/core/operations/TranslateDateTimeFormat.mjs](src/core/operations/TranslateDateTimeFormat.mjs)
- [src/core/operations/UNIXTimestampToWindowsFiletime.mjs](src/core/operations/UNIXTimestampToWindowsFiletime.mjs)
- [src/core/operations/Unique.mjs](src/core/operations/Unique.mjs)
- [src/core/operations/VarIntDecode.mjs](src/core/operations/VarIntDecode.mjs)
- [src/core/operations/VarIntEncode.mjs](src/core/operations/VarIntEncode.mjs)
- [src/core/operations/WindowsFiletimeToUNIXTimestamp.mjs](src/core/operations/WindowsFiletimeToUNIXTimestamp.mjs)
- [src/core/operations/XMLBeautify.mjs](src/core/operations/XMLBeautify.mjs)
- [src/core/operations/XMLMinify.mjs](src/core/operations/XMLMinify.mjs)
- [src/core/vendor/gost/gostCipher.mjs](src/core/vendor/gost/gostCipher.mjs)
- [src/core/vendor/gost/gostCoding.mjs](src/core/vendor/gost/gostCoding.mjs)
- [src/core/vendor/gost/gostCrypto.mjs](src/core/vendor/gost/gostCrypto.mjs)
- [src/core/vendor/gost/gostDigest.mjs](src/core/vendor/gost/gostDigest.mjs)
- [src/core/vendor/gost/gostSign.mjs](src/core/vendor/gost/gostSign.mjs)
- [src/web/stylesheets/operations/json.css](src/web/stylesheets/operations/json.css)
- [tests/operations/tests/AlternatingCaps.mjs](tests/operations/tests/AlternatingCaps.mjs)
- [tests/operations/tests/AnalyseUUID.mjs](tests/operations/tests/AnalyseUUID.mjs)
- [tests/operations/tests/AvroToJSON.mjs](tests/operations/tests/AvroToJSON.mjs)
- [tests/operations/tests/CBORDecode.mjs](tests/operations/tests/CBORDecode.mjs)
- [tests/operations/tests/CBOREncode.mjs](tests/operations/tests/CBOREncode.mjs)
- [tests/operations/tests/ChangeIPFormat.mjs](tests/operations/tests/ChangeIPFormat.mjs)
- [tests/operations/tests/Code.mjs](tests/operations/tests/Code.mjs)
- [tests/operations/tests/Compress.mjs](tests/operations/tests/Compress.mjs)
- [tests/operations/tests/ExtractEmailAddresses.mjs](tests/operations/tests/ExtractEmailAddresses.mjs)
- [tests/operations/tests/ExtractHashes.mjs](tests/operations/tests/ExtractHashes.mjs)
- [tests/operations/tests/ExtractIPAddresses.mjs](tests/operations/tests/ExtractIPAddresses.mjs)
- [tests/operations/tests/FileTree.mjs](tests/operations/tests/FileTree.mjs)
- [tests/operations/tests/GenerateDeBruijnSequence.mjs](tests/operations/tests/GenerateDeBruijnSequence.mjs)
- [tests/operations/tests/IPv6Transition.mjs](tests/operations/tests/IPv6Transition.mjs)
- [tests/operations/tests/IndexOfCoincidence.mjs](tests/operations/tests/IndexOfCoincidence.mjs)
- [tests/operations/tests/JA4.mjs](tests/operations/tests/JA4.mjs)
- [tests/operations/tests/JSONBeautify.mjs](tests/operations/tests/JSONBeautify.mjs)
- [tests/operations/tests/JSONtoCSV.mjs](tests/operations/tests/JSONtoCSV.mjs)
- [tests/operations/tests/PEMtoHex.mjs](tests/operations/tests/PEMtoHex.mjs)
- [tests/operations/tests/ParseCSR.mjs](tests/operations/tests/ParseCSR.mjs)
- [tests/operations/tests/ParseEthernetFrame.mjs](tests/operations/tests/ParseEthernetFrame.mjs)
- [tests/operations/tests/ParseIPv4Header.mjs](tests/operations/tests/ParseIPv4Header.mjs)
- [tests/operations/tests/ParseObjectIDTimestamp.mjs](tests/operations/tests/ParseObjectIDTimestamp.mjs)
- [tests/operations/tests/ParseUDP.mjs](tests/operations/tests/ParseUDP.mjs)
- [tests/operations/tests/ParseX509CRL.mjs](tests/operations/tests/ParseX509CRL.mjs)
- [tests/operations/tests/Protobuf.mjs](tests/operations/tests/Protobuf.mjs)
- [tests/operations/tests/RAKE.mjs](tests/operations/tests/RAKE.mjs)
- [tests/operations/tests/RegularExpression.mjs](tests/operations/tests/RegularExpression.mjs)
- [tests/operations/tests/RenderMarkdown.mjs](tests/operations/tests/RenderMarkdown.mjs)
- [tests/operations/tests/SQLBeautify.mjs](tests/operations/tests/SQLBeautify.mjs)

</details>



Data extraction operations automatically identify and extract structured information patterns from unstructured text input. These operations use regular expressions to locate specific data types like IP addresses, email addresses, domains, URLs, file paths, MAC addresses, dates, and general strings. This category also encompasses network protocol parsing and specialized data format operations like Protobuf, CBOR, and MessagePack.

For information about file analysis and binary data extraction, see [File Analysis Operations](#4.2). For text encoding and decoding operations, see [Text Encoding Operations](#4.7).

## Operation Architecture

The data extraction system is built around a shared library infrastructure that provides common search, filtering, and sorting capabilities used by all extraction operations.

### Core Components

```mermaid
graph TD
    subgraph "Extraction_Operations"
        ExtractIP["ExtractIPAddresses.mjs"]
        ExtractEmail["ExtractEmailAddresses.mjs"] 
        ExtractDomains["ExtractDomains.mjs"]
        ExtractURLs["ExtractURLs.mjs"]
        ExtractFiles["ExtractFilePaths.mjs"]
        ExtractMAC["ExtractMACAddresses.mjs"]
        ExtractDates["ExtractDates.mjs"]
        Strings["Strings.mjs"]
        ExtractHashes["ExtractHashes.mjs"]
    end
    
    subgraph "Shared_Libraries"
        Extract_Lib["Extract.mjs"]
        Sort_Lib["Sort.mjs"]
        Op_Base["Operation.mjs"]
    end
    
    subgraph "Logic_Entities"
        search_fn["search()"]
        ipSort_fn["ipSort()"]
        caseSort_fn["caseInsensitiveSort()"]
    end
    
    ExtractIP --> Extract_Lib
    ExtractEmail --> Extract_Lib
    ExtractHashes --> Extract_Lib
    
    ExtractIP --> Sort_Lib
    ExtractEmail --> Sort_Lib
    
    Extract_Lib --> search_fn
    Sort_Lib --> ipSort_fn
    Sort_Lib --> caseSort_fn
    
    ExtractIP --> Op_Base
    ExtractHashes --> Op_Base
```

Sources: [src/core/operations/ExtractIPAddresses.mjs:1-122](), [src/core/operations/ExtractHashes.mjs:1-84](), [src/core/lib/Extract.mjs:1-71](), [src/core/lib/Sort.mjs:1-118]()

### Data Processing Flow

```mermaid
graph TD
    Input["Input Text"] --> Regex_Match["Regular Expression Matching"]
    Regex_Match --> search_call["search() function"]
    search_call --> Filter_Logic["removeRegex filtering"]
    Filter_Logic --> Sort_Logic["sortBy function"]
    Sort_Logic --> Unique_Dedupe["unique() deduplication"]
    Unique_Dedupe --> Output_Format["Output formatting"]
    Output_Format --> Result_String["Extracted Results"]
    
    subgraph "Processing_Options"
        DisplayTotal["Display total count"]
        SortOption["Sort results"]
        UniqueOption["Remove duplicates"]
    end
    
    DisplayTotal --> Output_Format
    SortOption --> Sort_Logic
    UniqueOption --> Unique_Dedupe
```

Sources: [src/core/lib/Extract.mjs:21-46](), [src/core/operations/ExtractIPAddresses.mjs:105-118]()

## Common Functionality

### Search Function

All extraction operations use the centralized `search` function in [src/core/lib/Extract.mjs:21-46]() which provides:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `input` | string | Text to search |
| `searchRegex` | RegExp | Pattern to match |
| `removeRegex` | RegExp | Optional filter to exclude results |
| `sortBy` | Function | Optional sorting function |
| `unique` | boolean | Whether to deduplicate results |

The function executes regex matches iteratively, handles edge cases like empty string matches, applies filtering and sorting, and returns an array of results.

Sources: [src/core/lib/Extract.mjs:21-46]()

### Standard Operation Arguments

Most extraction operations share these common arguments:

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| Display total | boolean | false | Show count of results found |
| Sort | boolean | false | Sort results alphabetically |
| Unique | boolean | false | Remove duplicate entries |

Sources: [src/core/operations/ExtractIPAddresses.mjs:44-57](), [src/core/operations/ExtractHashes.mjs:39-42]()

## Individual Operations

### IP Address Extraction

The `ExtractIPAddresses` class [src/core/operations/ExtractIPAddresses.mjs:14-122]() supports both IPv4 and IPv6 addresses with advanced filtering options:

- **IPv4 Support**: Decimal and octal notation with proper validation using `ipv4DecimalByte` and `ipv4OctalByte` patterns [src/core/operations/ExtractIPAddresses.mjs:69-82]().
- **IPv6 Support**: Full IPv6 regex pattern including compressed addresses [src/core/operations/ExtractIPAddresses.mjs:83]().
- **Local Address Filtering**: Removes private IP ranges (10.x.x.x, 192.168.x.x, 172.16-31.x.x, 127.x.x.x) via `removeRegex` [src/core/operations/ExtractIPAddresses.mjs:98-103]().
- **IP-Specific Sorting**: Uses `ipSort` function from `Sort.mjs` for numerical IP ordering [src/core/operations/ExtractIPAddresses.mjs:109]().

### Hash Extraction

The `ExtractHashes` class [src/core/operations/ExtractHashes.mjs:13-84]() identifies potential cryptographic hashes based on their hexadecimal length.

- **Dynamic Lengths**: Users can specify a character length or search for all common hash lengths (MD5, SHA1, SHA256, etc.) [src/core/operations/ExtractHashes.mjs:55-60]().
- **Bit Conversion**: Automatically converts bit lengths to character lengths (e.g., 256 bits = 64 characters) [src/core/operations/ExtractHashes.mjs:64]().

### Network Protocol Parsing

CyberChef includes several operations for parsing low-level network data:

- **Parse Ethernet Frame**: Decodes MAC addresses and EtherType [src/core/operations/ParseEthernetFrame.mjs]().
- **Parse IPv4 Header**: Extracts TTL, Protocol, Source/Destination IPs, and Checksum [src/core/operations/ParseIPv4Header.mjs]().
- **Parse UDP**: Decodes Source/Destination ports and payload length [src/core/operations/ParseUDP.mjs]().
- **DNS over HTTPS**: Performs live DNS lookups via Google or Cloudflare APIs [src/core/operations/DNSOverHTTPS.mjs:12-121]().

### IP Utilities

- **IPv6 Transition Addresses**: Converts between IPv4 and various IPv6 transition formats (6to4, Mapped, Translated, NAT64) and handles MAC to EUI-64 conversion [src/core/operations/IPv6TransitionAddresses.mjs:12-176]().
- **Parse IP Range**: Expands CIDR notation or hyphenated ranges into a list of individual IP addresses [src/core/operations/ParseIPRange.mjs]().

## Specialized Data Formats

The extraction suite includes parsers for structured binary and text formats:

- **Protobuf**: Decodes Protocol Buffer messages into a readable tree structure or JSON [src/core/lib/Protobuf.mjs]().
- **CBOR/MessagePack/BSON**: Converts these binary serialization formats to JSON [src/core/operations/ToMessagePack.mjs]().
- **X.509 Certificates**: The `ParseX509Certificate` class uses the `jsrsasign` library to extract serial numbers, issuer/subject DNs, and public key metadata [src/core/operations/ParseX509Certificate.mjs:58-207]().

## Sorting and Utilities

### IP Address Sorting

The `ipSort` function [src/core/lib/Sort.mjs:29-41]() provides numerical ordering for IPv4 addresses.

```mermaid
graph LR
    IP_Str["IP String"] --> Split_Octets["split('.')"]
    Split_Octets --> Num_Conv["Convert to 32-bit int"]
    Num_Conv --> Comp_Logic["Numeric comparison"]
    Comp_Logic --> Final_Order["Sorted order"]
    
    NaN_Check["NaN check"] --> Fallback["String comparison"]
    Num_Conv --> NaN_Check
    Fallback --> Final_Order
```

Sources: [src/core/lib/Sort.mjs:29-41]()

### Coordinate Conversion

The `ConvertCoordinateFormat` operation [src/core/operations/ConvertCoordinateFormat.mjs:13-93]() utilizes the `ConvertCoordinates.mjs` library to translate between formats like DMS, DDM, Geohash, MGRS, and UTM [src/core/lib/ConvertCoordinates.mjs:29-37](). It relies on the `geodesy` and `ngeohash` packages for ellipsoidal calculations [src/core/lib/ConvertCoordinates.mjs:10-24]().

### Date and Time Extraction

- **Translate DateTime Format**: Uses `moment-timezone` to parse a datetime string in one format and rewrite it in another [src/core/operations/TranslateDateTimeFormat.mjs:15-79]().
- **Generate UUID**: Creates RFC 9562 compliant identifiers (v1, v3, v4, v5, v6, v7) using the `uuid` package [src/core/operations/GenerateUUID.mjs:13-75]().

Sources: [src/core/operations/TranslateDateTimeFormat.mjs:9-10](), [src/core/operations/GenerateUUID.mjs:8-36](), [src/core/lib/ConvertCoordinates.mjs:10-24]()

---

# Page: QR Code and Barcode Operations

# QR Code and Barcode Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/lib/QRCode.mjs](src/core/lib/QRCode.mjs)
- [src/core/operations/GenerateQRCode.mjs](src/core/operations/GenerateQRCode.mjs)
- [src/core/operations/ParseQRCode.mjs](src/core/operations/ParseQRCode.mjs)
- [tests/operations/tests/GenerateQRCode.mjs](tests/operations/tests/GenerateQRCode.mjs)

</details>



This document covers CyberChef's QR code generation and parsing capabilities. The system provides operations to create QR codes from text input and extract data from QR code images. Currently, only QR codes are supported - general barcode formats are not implemented.

For image processing operations beyond QR codes, see [4.6 Image Processing Operations](). For general file analysis and format detection, see [4.2 File Analysis Operations]().

## System Overview

CyberChef's QR code system consists of two primary operations in the `Image` module that handle bidirectional QR code processing. The operations integrate with external JavaScript libraries to provide robust QR code functionality within the browser environment.

### Code Entity Relationship Diagram

This diagram maps the high-level system components to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Operations (Natural Language Space)"
        ParseQR["Parse QR Code"]
        GenerateQR["Generate QR Code"]
    end
    
    subgraph "Code Entity Space (Implementation)"
        ParseOp["ParseQRCode.mjs"]
        GenOp["GenerateQRCode.mjs"]
        QRLib["lib/QRCode.mjs"]
        
        jsQR["jsQR library"]
        qrImage["qr-image library"]
        Jimp["Jimp library"]
    end
    
    ParseQR --- ParseOp
    GenerateQR --- GenOp
    
    ParseOp -->|"calls parseQrCode()"| QRLib
    GenOp -->|"calls generateQrCode()"| QRLib
    
    QRLib -->|"uses"| jsQR
    QRLib -->|"uses"| qrImage
    QRLib -->|"uses"| Jimp
```

Sources: [src/core/operations/ParseQRCode.mjs:1-62](), [src/core/operations/GenerateQRCode.mjs:1-94](), [src/core/lib/QRCode.mjs:1-113]()

## QR Code Generation

The `GenerateQRCode` operation creates QR codes from text input with configurable output formats and error correction levels.

### Generation Architecture

```mermaid
graph LR
    Input["string input"] --> GenOp["GenerateQRCode.run()"]
    GenOp --> QRLib["generateQrCode()"]
    QRLib --> qrImage["qr.imageSync()"]
    
    subgraph "qr-image.imageSync Options"
        Type["type: format"]
        Size["size: moduleSize"]
        Margin["margin: margin"]
        EC["ec_level: errorCorrection"]
    end
    
    qrImage --> Type
    qrImage --> Size
    qrImage --> Margin
    qrImage --> EC
    
    QRLib --> BufferProc["Buffer slicing / Str conversion"]
    BufferProc --> Output["ArrayBuffer output"]
```

Sources: [src/core/operations/GenerateQRCode.mjs:64-68](), [src/core/lib/QRCode.mjs:74-113]()

### Configuration Parameters

The generation operation accepts several configuration parameters defined in the `constructor` [src/core/operations/GenerateQRCode.mjs:22-56]():

| Parameter | Type | Options | Default | Purpose |
|-----------|------|---------|---------|---------|
| Image Format | option | PNG, SVG, EPS, PDF | PNG | Output file format |
| Module size (px) | number | ≥1 | 5 | Size of QR modules in pixels |
| Margin (num modules) | number | ≥0 | 4 | Margin size in modules |
| Error correction | option | Low, Medium, Quartile, High | Medium | Error correction level (L, M, Q, H) |

Sources: [src/core/operations/GenerateQRCode.mjs:32-56](), [src/core/lib/QRCode.mjs:93-93]()

### Output Presentation

The `present()` method [src/core/operations/GenerateQRCode.mjs:76-90]() handles display formatting for the CyberChef UI. If the format is `PNG`, it validates the image using `isImage()` [src/core/operations/GenerateQRCode.mjs:81-84]() and returns a base64-encoded Data URI inside an `<img>` tag [src/core/operations/GenerateQRCode.mjs:86-86](). For vector formats (SVG, EPS, PDF), it returns the raw string representation [src/core/operations/GenerateQRCode.mjs:89-89]().

Sources: [src/core/operations/GenerateQRCode.mjs:76-90]()

## QR Code Parsing

The `ParseQRCode` operation extracts data from QR code images using computer vision techniques via the `jsQR` and `Jimp` libraries.

### Parsing Pipeline

The data flow from an image file to extracted text involves several image manipulation steps to ensure the `jsQR` library can process the input.

```mermaid
graph TB
    Input["ArrayBuffer (Image)"] --> isImg["isImage() Check"]
    isImg --> JimpRead["Jimp.read(input)"]
    
    subgraph "Normalization (lib/QRCode.mjs)"
        JimpRead --> NormCheck{"normalise == true?"}
        NormCheck -->|"Yes"| Greyscale["image.greyscale()"]
        Greyscale --> Normalize["image.normalize()"]
        Normalize --> AlphaProc["Alpha/Transparency Removal"]
        NormCheck -->|"No"| AlphaProc
    end
    
    AlphaProc --> ReBuffer["image.getBuffer(JimpMime.jpeg)"]
    ReBuffer --> jsQRScan["jsQR(bitmap, width, height)"]
    jsQRScan --> Result["qrData.data (string)"]
```

Sources: [src/core/operations/ParseQRCode.mjs:51-59](), [src/core/lib/QRCode.mjs:22-62]()

### Image Pre-processing

The parsing operation includes critical pre-processing steps in `parseQrCode()` to improve reliability:

1.  **Normalization**: If enabled, `greyscale()` and `normalize()` are applied to adjust contrast and brightness [src/core/lib/QRCode.mjs:31-34]().
2.  **Transparency Handling**: `jsQR` cannot handle transparency. The operation uses `image.scan()` to iterate through pixels; fully transparent pixels are converted to opaque white, and all other pixels are made fully opaque [src/core/lib/QRCode.mjs:40-49]().
3.  **Buffer Conversion**: The image is re-read into a buffer as a JPEG to ensure a clean bitmap for `jsQR` [src/core/lib/QRCode.mjs:50-50]().

Sources: [src/core/lib/QRCode.mjs:30-50]()

### File Type Detection

The `ParseQRCode` operation includes a regex pattern in its `checks` property to identify common image headers:

```javascript
"pattern": "^(?:\\xff\\xd8\\xff|\\x89\\x50\\x4e\\x47|\\x47\\x49\\x46|.{8}\\x57\\x45\\x42\\x50|\\x42\\x4d)"
```

This pattern matches:
- **JPEG**: `\xff\xd8\xff`
- **PNG**: `\x89\x50\x4e\x47`
- **GIF**: `\x47\x49\x46`
- **WebP**: `\x57\x45\x42\x50` (at offset 8)
- **BMP**: `\x42\x4d`

Sources: [src/core/operations/ParseQRCode.mjs:36-44]()

## Error Handling

Both operations use `OperationError` for consistent error reporting:

- **Invalid Input**: `ParseQRCode` throws "Invalid file type" if `isImage()` returns false [src/core/operations/ParseQRCode.mjs:55-57]().
- **Parsing Failures**: If `jsQR` returns null, the operation throws "Could not read a QR code from the image" [src/core/lib/QRCode.mjs:57-61]().
- **Library Exceptions**: Errors during `Jimp.read()` or `qr.imageSync()` are caught and re-thrown with descriptive messages [src/core/lib/QRCode.mjs:24-28](), [src/core/lib/QRCode.mjs:87-97]().

Sources: [src/core/operations/ParseQRCode.mjs:55-57](), [src/core/lib/QRCode.mjs:24-61](), [src/core/lib/QRCode.mjs:87-97]()

---

# Page: Testing Architecture

# Testing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Gruntfile.js](Gruntfile.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/core/config/Categories.json](src/core/config/Categories.json)
- [src/core/config/scripts/newMinorVersion.mjs](src/core/config/scripts/newMinorVersion.mjs)
- [src/core/lib/Base85.mjs](src/core/lib/Base85.mjs)
- [src/core/lib/Braille.mjs](src/core/lib/Braille.mjs)
- [src/core/operations/FromBase85.mjs](src/core/operations/FromBase85.mjs)
- [src/core/operations/FromBraille.mjs](src/core/operations/FromBraille.mjs)
- [src/core/operations/GetTime.mjs](src/core/operations/GetTime.mjs)
- [src/core/operations/RandomizeColourPalette.mjs](src/core/operations/RandomizeColourPalette.mjs)
- [src/core/operations/ToBase85.mjs](src/core/operations/ToBase85.mjs)
- [src/core/operations/ToBraille.mjs](src/core/operations/ToBraille.mjs)
- [tests/lib/TestRegister.mjs](tests/lib/TestRegister.mjs)
- [tests/lib/utils.mjs](tests/lib/utils.mjs)
- [tests/node/sampleData/pic.jpg](tests/node/sampleData/pic.jpg)
- [tests/node/tests/operations.mjs](tests/node/tests/operations.mjs)
- [tests/operations/index.mjs](tests/operations/index.mjs)
- [webpack.config.js](webpack.config.js)

</details>



This document covers CyberChef's comprehensive testing system, which validates functionality across multiple environments including Node.js API, browser-based operations, and core data processing components. The testing architecture ensures both individual operations and integrated workflows function correctly across different execution contexts.

For information about the specific operations being tested, see [Operations System](#4). For details about the Node.js API being validated, see [Node.js API](#2.4).

## Overview

CyberChef employs a multi-layered testing strategy that validates functionality across three primary domains:

| Testing Domain | Purpose | Test Runner | Target Environment |
|---|---|---|---|
| **Node API Tests** | Validate server-side operation execution and API functionality | Custom test runner | Node.js runtime |
| **Operation Tests** | Unit testing of individual operations and core components | Custom test runner | Node.js runtime |
| **Browser Tests** | End-to-end testing of web interface and user interactions | Nightwatch.js | Chrome browser |

The testing system is triggered via various NPM scripts defined in `package.json`, such as `npm test` for core logic and `npm run testui` for browser automation [package.json:200-203]().

## Test Architecture Overview

The following diagram illustrates how the various test runners interact with the core codebase and the registration system.

```mermaid
graph TB
    subgraph "Test Execution Layer"
        NodeRunner["tests/operations/index.mjs<br/>Operation Test Runner"]
        NodeAPIRunner["tests/node/index.mjs<br/>Node API Test Runner"]
        BrowserRunner["Gruntfile.js<br/>testui task"]
        TestRegister["tests/lib/TestRegister.mjs<br/>Test Registration System"]
    end
    
    subgraph "Node API Testing"
        NodeAPITests["tests/node/tests/operations.mjs<br/>API Functionality Tests"]
    end
    
    subgraph "Operation Testing"
        OpTests["tests/operations/tests/*.mjs<br/>Operation Unit Tests"]
    end
    
    subgraph "Browser Testing"
        NightwatchTests["tests/browser/*.js<br/>E2E UI Tests"]
    end
    
    subgraph "Target Systems"
        NodeAPI["src/node/index.mjs<br/>Node API Entry Point"]
        CoreChef["src/core/Chef.mjs<br/>Core Processing Engine"]
        Operations["src/core/operations/*<br/>Individual Operations"]
    end
    
    NodeRunner --> TestRegister
    NodeAPIRunner --> TestRegister
    TestRegister --> NodeAPITests
    TestRegister --> OpTests
    
    BrowserRunner --> NightwatchTests
    
    NodeAPITests --> NodeAPI
    OpTests --> Operations
    NodeAPI --> CoreChef
    CoreChef --> Operations
```

**Sources:** [tests/operations/index.mjs:1-215](), [tests/lib/TestRegister.mjs:1-206](), [package.json:200-203](), [Gruntfile.js:47-53]()

## Node API Testing Framework

The Node API testing system validates server-side functionality by exercising the `chef` object and its exported operation wrappers. These tests ensure that arguments (like `toggleString` or numeric inputs) are handled correctly when passed from a Node environment [tests/node/tests/operations.mjs:8-12]().

For details, see [Node API Testing](#5.1).

### API Test Registration
Tests are registered using `TestRegister.addApiTests()`, which accepts an array of test cases defined using a custom assertion handler [tests/node/tests/operations.mjs:42-44]().

**Sources:** [tests/node/tests/operations.mjs:1-42](), [tests/lib/TestRegister.mjs:42-48]()

## Operation Testing Framework

The operation testing framework provides unit and integration tests for the hundreds of operations available in CyberChef. It uses a centralized `TestRegister` to manage a massive suite of test files, covering everything from `AES Key Wrap` to `Z85` encoding [tests/operations/index.mjs:18-200]().

For details, see [Operation Testing](#5.2).

### Test Infrastructure Components

The `TestRegister` class is the heart of the non-browser testing system. It manages two main types of tests:
1.  **Operation Tests**: Executed via `Chef.bake()`, validating that specific inputs produce expected outputs through the core engine [tests/lib/TestRegister.mjs:73-78]().
2.  **API Tests**: Executed directly as functions to validate the Node.js wrapper logic [tests/lib/TestRegister.mjs:166-167]().

It includes a progress reporting system using `cli-progress` to provide feedback during long test runs [tests/lib/TestRegister.mjs:182-202]().

**Sources:** [tests/lib/TestRegister.mjs:23-178](), [tests/operations/index.mjs:17-215]()

## Browser Testing with Nightwatch.js

The browser testing framework uses Nightwatch.js to perform end-to-end (E2E) testing of the web interface. This ensures that UI components like CodeMirror, the recipe builder, and the input/output panes function correctly in a real browser environment [package.json:82, 202-203]().

For details, see [Browser Testing](#5.3).

### UI Test Execution
Browser tests are typically run via Grunt tasks which spin up a local server before executing the Nightwatch suite [Gruntfile.js:47-49]().

**Sources:** [package.json:202-203](), [Gruntfile.js:47-49]()

## Build System Integration

The testing architecture is tightly coupled with the Grunt-based build system. Grunt tasks are used to generate configuration files required for testing and to manage the execution of different test suites [Gruntfile.js:41-54]().

| Grunt Task | Purpose |
|---|---|
| `configTests` | Prepares configuration files for Node and Operation tests [Gruntfile.js:41-45]() |
| `testui` | Runs UI tests using `connect` and `browserTests` [Gruntfile.js:47-49]() |
| `testnodeconsumer` | Validates that the build works when imported as CJS or ESM [Gruntfile.js:51-53]() |

**Sources:** [Gruntfile.js:41-53](), [package.json:198-204]()

---

# Page: Node API Testing

# Node API Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/core/Dish.mjs](src/core/Dish.mjs)
- [src/core/Utils.mjs](src/core/Utils.mjs)
- [src/core/dishTypes/DishByteArray.mjs](src/core/dishTypes/DishByteArray.mjs)
- [src/core/dishTypes/DishFile.mjs](src/core/dishTypes/DishFile.mjs)
- [src/core/dishTypes/DishHTML.mjs](src/core/dishTypes/DishHTML.mjs)
- [src/core/dishTypes/DishListFile.mjs](src/core/dishTypes/DishListFile.mjs)
- [src/core/lib/BigIntUtils.mjs](src/core/lib/BigIntUtils.mjs)
- [src/core/operations/Bzip2Decompress.mjs](src/core/operations/Bzip2Decompress.mjs)
- [src/core/operations/PGPSign.mjs](src/core/operations/PGPSign.mjs)
- [src/core/operations/Tar.mjs](src/core/operations/Tar.mjs)
- [src/core/operations/Untar.mjs](src/core/operations/Untar.mjs)
- [src/node/File.mjs](src/node/File.mjs)
- [src/node/NodeDish.mjs](src/node/NodeDish.mjs)
- [src/node/NodeRecipe.mjs](src/node/NodeRecipe.mjs)
- [src/node/api.mjs](src/node/api.mjs)
- [src/node/apiUtils.mjs](src/node/apiUtils.mjs)
- [src/node/config/excludedOperations.mjs](src/node/config/excludedOperations.mjs)
- [src/node/config/scripts/generateNodeIndex.mjs](src/node/config/scripts/generateNodeIndex.mjs)
- [src/node/repl.mjs](src/node/repl.mjs)
- [src/node/wrapper.js](src/node/wrapper.js)
- [tests/node/assertionHandler.mjs](tests/node/assertionHandler.mjs)
- [tests/node/consumers/cjs-consumer.js](tests/node/consumers/cjs-consumer.js)
- [tests/node/consumers/esm-consumer.mjs](tests/node/consumers/esm-consumer.mjs)
- [tests/node/index.mjs](tests/node/index.mjs)
- [tests/node/tests/File.mjs](tests/node/tests/File.mjs)
- [tests/node/tests/NodeDish.mjs](tests/node/tests/NodeDish.mjs)
- [tests/node/tests/PGP.mjs](tests/node/tests/PGP.mjs)
- [tests/node/tests/lib/BigIntUtils.mjs](tests/node/tests/lib/BigIntUtils.mjs)
- [tests/node/tests/nodeApi.mjs](tests/node/tests/nodeApi.mjs)
- [tests/operations/tests/PGP.mjs](tests/operations/tests/PGP.mjs)

</details>



This document covers the testing framework and architecture for CyberChef's Node.js API. It explains how the Node.js wrapper components (`NodeRecipe`, `NodeDish`, and the main `chef` API) are validated through comprehensive test suites, including ESM/CJS consumer tests and BigInt utility validation.

## Test Architecture Overview

The Node API testing system validates the Node.js-specific wrapper components that provide a programmatic interface to CyberChef's operations outside of the web browser environment.

```mermaid
graph TB
    subgraph "Test Entry Point"
        TestRunner["tests/node/index.mjs"]
    end
    
    subgraph "Test Registration System"
        TestRegister["tests/lib/TestRegister.mjs"]
        ApiTests["TestRegister.apiTests[]"]
        TestExecution["TestRegister.runApiTests()"]
    end
    
    subgraph "Node API Test Files"
        NodeApiTests["tests/node/tests/nodeApi.mjs"]
        NodeDishTests["tests/node/tests/NodeDish.mjs"]
        FileTests["tests/node/tests/File.mjs"]
        OperationTests["tests/node/tests/operations.mjs"]
        BigIntTests["tests/node/tests/lib/BigIntUtils.mjs"]
    end
    
    subgraph "Components Under Test"
        ChefAPI["chef object (src/node/index.mjs)"]
        NodeRecipe["src/node/NodeRecipe.mjs"]
        NodeDish["src/node/NodeDish.mjs"]
        BigIntUtils["src/core/lib/BigIntUtils.mjs"]
    end
    
    TestRunner --> TestRegister
    TestRegister --> ApiTests
    TestRegister --> TestExecution
    
    NodeApiTests --> ApiTests
    NodeDishTests --> ApiTests
    FileTests --> ApiTests
    OperationTests --> ApiTests
    BigIntTests --> ApiTests
    
    TestExecution --> ChefAPI
    TestExecution --> NodeRecipe
    TestExecution --> NodeDish
    TestExecution --> BigIntUtils
```

Sources: [tests/node/index.mjs:13-27](), [tests/lib/TestRegister.mjs:142-178](), [tests/node/tests/nodeApi.mjs:22-30]()

## Core API Testing Components

### Chef Object Validation

The `chef` object, generated by `generateNodeIndex.mjs`, provides wrapped operations that can be called directly. Tests ensure that these operations are correctly exported and handle arguments as expected.

```mermaid
graph TD
    subgraph "Chef API Interface"
        ChefObject["chef object"]
        WrapFn["_wrap() (src/node/api.mjs)"]
        ArgTrans["transformArgs()"]
    end
    
    subgraph "Test Cases"
        DirectCall["chef.toBase32('input')"]
        NamedArgs["chef.setUnion('data', {itemDelimiter: ' '})"]
        BakeRecipe["chef.bake('input', recipe)"]
    end
    
    subgraph "Validation"
        InstanceCheck["instanceof NodeDish"]
        Coercion["String(result) / +result"]
        MethodCheck["result.to() / result.get()"]
    end
    
    ChefObject --> WrapFn
    WrapFn --> ArgTrans
    
    DirectCall --> InstanceCheck
    NamedArgs --> InstanceCheck
    BakeRecipe --> InstanceCheck
    
    InstanceCheck --> Coercion
    InstanceCheck --> MethodCheck
```

Sources: [src/node/api.mjs:31-93](), [src/node/config/scripts/generateNodeIndex.mjs:64-77](), [tests/node/tests/nodeApi.mjs:61-98]()

### Recipe System Testing

`NodeRecipe` manages the sequential execution of operations in Node.js. Testing ensures it correctly validates ingredients and handles both string-based and function-based operation definitions.

| Test Category | File/Logic | Key Validations |
|---------------|------------|-----------------|
| **Ingredient Validation** | `NodeRecipe._validateIngredient` | Rejects `flowControl` operations, validates against `operations` register. |
| **Config Parsing** | `NodeRecipe._parseConfig` | Handles single ops, arrays of ops, and objects with `op`/`args`. |
| **Execution** | `NodeRecipe.execute` | Ensures `NodeDish` is passed through the pipeline correctly. |
| **Error Handling** | `tests/node/tests/nodeApi.mjs` | Throws `TypeError` for invalid operation names or non-Chef functions. |

Sources: [src/node/NodeRecipe.mjs:33-66](), [src/node/NodeRecipe.mjs:91-102](), [tests/node/tests/nodeApi.mjs:183-195]()

## Specialized Testing

### Node-Specific Dish Handling
`NodeDish` extends the core `Dish` class to provide Node.js-friendly features. Tests validate:
- **Buffer Integration**: Automatic conversion of Node.js `Buffer` to `ArrayBuffer` [src/node/NodeDish.mjs:27-30]().
- **Console Inspection**: Custom inspection via `util.inspect.custom` for clean logging [src/node/NodeDish.mjs:63-65]().
- **Coercion**: Validation of `toString()` and `valueOf()` to return strings and numbers respectively [src/node/NodeDish.mjs:56-81]().

### Consumer Compatibility
The framework includes tests for different Node.js module systems to ensure CyberChef can be consumed by various environments:
- **ESM Consumer**: Validates `import chef from "cyberchef"` [tests/node/consumers/esm-consumer.mjs]().
- **CJS Consumer**: Validates `const chef = require("cyberchef")` via the `wrapper.js` bridge [tests/node/consumers/cjs-consumer.js]().

### BigInt Utilities
Tests in `tests/node/tests/lib/BigIntUtils.mjs` validate the cryptographic and mathematical utility functions used in operations that require large integer arithmetic, ensuring precision and performance in the Node.js environment.

## Test Execution Framework

### TestRunner and Assertion Handler
The Node API test runner uses a custom assertion handler and registration system rather than a standard library like Mocha.

1. **`assertionHandler.mjs`**: Provides the `it` wrapper for defining tests and handling failures [tests/node/assertionHandler.mjs]().
2. **`TestRegister`**: Aggregates tests via `addApiTests()` and executes them asynchronously via `runApiTests()` [tests/lib/TestRegister.mjs:142-152]().
3. **`index.mjs`**: The main entry point that imports all test suites and triggers the run [tests/node/index.mjs:13-43]().

```mermaid
sequenceDiagram
    participant TR as TestRunner (index.mjs)
    participant REG as TestRegister
    participant SUITE as Test Suites (nodeApi.mjs, etc)
    participant AH as AssertionHandler
    
    TR->>SUITE: Import suite
    SUITE->>AH: it("should...")
    AH->>REG: addApiTests(testFunction)
    TR->>REG: runApiTests()
    loop For each test
        REG->>AH: Execute testFunction
        alt Success
            AH-->>REG: Return true
        else Failure
            AH-->>REG: Throw/Return error
        end
    end
    REG->>TR: Return results
    TR->>TR: logTestReport(results)
```

Sources: [tests/node/index.mjs:40-43](), [tests/lib/TestRegister.mjs:154-176](), [tests/node/assertionHandler.mjs:1-20]()

---

# Page: Operation Testing

# Operation Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/lib/Base64.mjs](src/core/lib/Base64.mjs)
- [src/core/lib/Base85.mjs](src/core/lib/Base85.mjs)
- [src/core/lib/Braille.mjs](src/core/lib/Braille.mjs)
- [src/core/lib/Extract.mjs](src/core/lib/Extract.mjs)
- [src/core/lib/SM4.mjs](src/core/lib/SM4.mjs)
- [src/core/lib/Sort.mjs](src/core/lib/Sort.mjs)
- [src/core/operations/AESDecrypt.mjs](src/core/operations/AESDecrypt.mjs)
- [src/core/operations/AESEncrypt.mjs](src/core/operations/AESEncrypt.mjs)
- [src/core/operations/ExtractDates.mjs](src/core/operations/ExtractDates.mjs)
- [src/core/operations/ExtractDomains.mjs](src/core/operations/ExtractDomains.mjs)
- [src/core/operations/ExtractEmailAddresses.mjs](src/core/operations/ExtractEmailAddresses.mjs)
- [src/core/operations/ExtractFilePaths.mjs](src/core/operations/ExtractFilePaths.mjs)
- [src/core/operations/ExtractIPAddresses.mjs](src/core/operations/ExtractIPAddresses.mjs)
- [src/core/operations/ExtractMACAddresses.mjs](src/core/operations/ExtractMACAddresses.mjs)
- [src/core/operations/ExtractURLs.mjs](src/core/operations/ExtractURLs.mjs)
- [src/core/operations/FromBase64.mjs](src/core/operations/FromBase64.mjs)
- [src/core/operations/FromBase85.mjs](src/core/operations/FromBase85.mjs)
- [src/core/operations/FromBraille.mjs](src/core/operations/FromBraille.mjs)
- [src/core/operations/RegularExpression.mjs](src/core/operations/RegularExpression.mjs)
- [src/core/operations/SM4Decrypt.mjs](src/core/operations/SM4Decrypt.mjs)
- [src/core/operations/SM4Encrypt.mjs](src/core/operations/SM4Encrypt.mjs)
- [src/core/operations/Sort.mjs](src/core/operations/Sort.mjs)
- [src/core/operations/Strings.mjs](src/core/operations/Strings.mjs)
- [src/core/operations/ToBase85.mjs](src/core/operations/ToBase85.mjs)
- [src/core/operations/ToBraille.mjs](src/core/operations/ToBraille.mjs)
- [src/core/operations/ToUpperCase.mjs](src/core/operations/ToUpperCase.mjs)
- [src/core/operations/Unique.mjs](src/core/operations/Unique.mjs)
- [tests/lib/TestRegister.mjs](tests/lib/TestRegister.mjs)
- [tests/lib/utils.mjs](tests/lib/utils.mjs)
- [tests/node/sampleData/pic.jpg](tests/node/sampleData/pic.jpg)
- [tests/operations/tests/Colossus.mjs](tests/operations/tests/Colossus.mjs)
- [tests/operations/tests/Crypt.mjs](tests/operations/tests/Crypt.mjs)
- [tests/operations/tests/ExtractEmailAddresses.mjs](tests/operations/tests/ExtractEmailAddresses.mjs)
- [tests/operations/tests/ExtractIPAddresses.mjs](tests/operations/tests/ExtractIPAddresses.mjs)
- [tests/operations/tests/Magic.mjs](tests/operations/tests/Magic.mjs)
- [tests/operations/tests/Register.mjs](tests/operations/tests/Register.mjs)
- [tests/operations/tests/RegularExpression.mjs](tests/operations/tests/RegularExpression.mjs)
- [tests/operations/tests/SM4.mjs](tests/operations/tests/SM4.mjs)
- [tests/samples/Ciphers.mjs](tests/samples/Ciphers.mjs)

</details>



This document covers CyberChef's comprehensive testing system for individual operations and their functionality. Operation testing ensures that the 1000+ operations work correctly across different input types, argument configurations, and execution contexts. For broader testing architecture including browser testing, see [Browser Testing](#5.3). For Node.js API testing, see [Node API Testing](#5.1).

## Testing Architecture Overview

CyberChef employs multiple testing strategies to validate operation functionality across different execution environments and use cases. The central hub for these tests is the `TestRegister` class, which aggregates tests for both the core engine and the Node.js API.

```mermaid
graph TB
    subgraph "Test Types"
        NodeAPITests["Node API Tests"]
        RecipeTests["Recipe-based Tests"]
        UnitTests["Operation Unit Tests"]
    end
    
    subgraph "Test Infrastructure"
        TestRegister["TestRegister.mjs"]
        CLIProgress["cli-progress"]
        ChefCore["Chef.mjs"]
    end
    
    subgraph "Operation Execution"
        ChefBake["Chef.bake()"]
        OperationClass["Operation.run()"]
        RecipeConfig["Recipe Configuration"]
    end
    
    subgraph "Test Files"
        CryptMjs["tests/operations/tests/Crypt.mjs"]
        MagicMjs["tests/operations/tests/Magic.mjs"]
        IPExtractMjs["tests/operations/tests/ExtractIPAddresses.mjs"]
    end
    
    NodeAPITests --> TestRegister
    RecipeTests --> TestRegister
    
    TestRegister --> ChefBake
    ChefBake --> OperationClass
    
    CryptMjs --> RecipeTests
    MagicMjs --> RecipeTests
    IPExtractMjs --> RecipeTests
    
    RecipeTests --> RecipeConfig
    RecipeConfig --> ChefBake
```

Sources: [tests/lib/TestRegister.mjs:23-31](), [tests/lib/TestRegister.mjs:73-78](), [tests/operations/tests/Crypt.mjs:9-11](), [tests/operations/tests/Magic.mjs:12-13]()

## The TestRegister Framework

The `TestRegister` class [tests/lib/TestRegister.mjs:23-179]() is a singleton utility that stores and executes test suites. It distinguishes between standard operation tests (which run through the `Chef` core) and API tests (which validate the Node.js wrapper).

### Operation Test Execution Flow
When `runTests()` is called [tests/lib/TestRegister.mjs:53-137](), the framework:
1. Iterates through the `tests` array.
2. Instantiates a new `Chef` object for each test [tests/lib/TestRegister.mjs:73]().
3. Calls `chef.bake()` with the test's `input` and `recipeConfig` [tests/lib/TestRegister.mjs:74-78]().
4. Compares the result against `expectedOutput`, `expectedMatch` (Regex), or `expectedError` [tests/lib/TestRegister.mjs:87-127]().

### Test Object Schema
A standard operation test object follows this structure:
* **name**: A descriptive string for the test case.
* **input**: The raw input data.
* **expectedOutput**: The string expected after processing.
* **expectedMatch**: A RegExp to check against the output (useful for dynamic content like Magic results) [tests/operations/tests/Magic.mjs:27]().
* **recipeConfig**: An array of operation configurations, mirroring the internal JSON format of a CyberChef recipe.

Sources: [tests/lib/TestRegister.mjs:68-85](), [tests/operations/tests/Magic.mjs:13-23]()

## Operation-Specific Testing Patterns

### Cryptographic Operations
Cryptographic tests, such as those for AES [tests/operations/tests/Crypt.mjs:61-181](), require precise validation against known-answer tests (KAT). These tests often include complex `recipeConfig` objects with `toggleString` arguments for keys and IVs.

```javascript
{
    name: "AES Encrypt: AES-128-CBC with IV0, ASCII",
    input: "The quick brown fox jumps over the lazy dog.",
    expectedOutput: "2ef6c3fdb1314b5c2c326a2087fe1a82...",
    recipeConfig: [
        {
            "op": "AES Encrypt",
            "args": [
                {"option": "Hex", "string": "00112233445566778899aabbccddeeff"},
                {"option": "Hex", "string": "00000000000000000000000000000000"},
                "CBC", "Raw", "Hex",
                {"option": "Hex", "string": ""}
            ]
        }
    ],
}
```

Sources: [tests/operations/tests/Crypt.mjs:83-97](), [src/core/operations/AESEncrypt.mjs:29-96]()

### Extraction and Regex Operations
Operations like `Extract IP addresses` [src/core/operations/ExtractIPAddresses.mjs:14]() are tested for their ability to parse unstructured text. Tests validate edge cases such as invalid IP octets (e.g., 256) and different formats like Octal [tests/operations/tests/ExtractIPAddresses.mjs:67-131]().

| Test Case | Input | Expected Output |
|-----------|-------|-----------------|
| Valid IPv4 | `10.10.10.10` | `10.10.10.10` |
| Invalid Octet | `255.256.255.255` | `""` |
| Octal Format | `01.01.01.01` | `01.01.01.01` |
| Overlapping | `1.2.3.4.5.6.7.8` | `1.2.3.4\n5.6.7.8` |

Sources: [tests/operations/tests/ExtractIPAddresses.mjs:23-32](), [tests/operations/tests/ExtractIPAddresses.mjs:67-76](), [tests/operations/tests/ExtractIPAddresses.mjs:100-109]()

### Magic Operation Testing
The `Magic` operation [tests/operations/tests/Magic.mjs:12]() is unique because it uses `expectedMatch` with Regular Expressions. This is necessary because the `Magic` operation returns descriptive HTML summaries that may contain variable metadata or specific recipe links [src/core/operations/RegularExpression.mjs:29]().

```mermaid
graph LR
    subgraph "Magic Test Logic"
        Input["Raw Bytes (JPG_RAW)"]
        MagicOp["Magic.run()"]
        RegexMatch["expectedMatch: /Render_Image/"]
    end
    
    subgraph "Extraction Test Logic"
        InputStr["'1.2.3.4'"]
        ExtractOp["ExtractIP.run()"]
        StringMatch["expectedOutput: '1.2.3.4'"]
    end
    
    Input --> MagicOp --> RegexMatch
    InputStr --> ExtractOp --> StringMatch
```

Sources: [tests/operations/tests/Magic.mjs:36-45](), [tests/operations/tests/ExtractIPAddresses.mjs:12-21]()

## Implementation of Testable Operations

For an operation to be effectively tested, it must inherit from the `Operation` base class and implement the `run` method correctly.

### Argument Handling
Operations define their arguments in the `constructor` [src/core/operations/AESEncrypt.mjs:20-97](). The `run` method receives these as an array. Testing ensures that `toggleString` objects (containing `string` and `option`) are correctly converted using `Utils.convertToByteString` [src/core/operations/AESEncrypt.mjs:107-113]().

### Error Propagation
Tests also validate that operations throw `OperationError` when encountering invalid parameters, such as incorrect AES key lengths [src/core/operations/AESEncrypt.mjs:115-122](). The `TestRegister` catches these and compares the `displayStr` against the `expectedOutput` if `expectedError` is set to true [tests/lib/TestRegister.mjs:88-99]().

Sources: [src/core/operations/AESEncrypt.mjs:106-122](), [tests/lib/TestRegister.mjs:87-103]()

## Utility and Library Testing
Beyond high-level operation tests, CyberChef tests underlying libraries like `Base64.mjs` and `Base85.mjs`. These libraries often include `strictMode` checks and alphabet validation that are critical for the reliability of multiple operations [src/core/lib/Base64.mjs:85-125]().

Sources: [src/core/lib/Base64.mjs:94-96](), [src/core/lib/Base64.mjs:104-125](), [src/core/operations/FromBase85.mjs:89-96]()

---

# Page: Browser Testing

# Browser Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nightwatch.json](nightwatch.json)
- [src/core/operations/AddTextToImage.mjs](src/core/operations/AddTextToImage.mjs)
- [src/core/operations/Jq.mjs](src/core/operations/Jq.mjs)
- [src/core/operations/OpticalCharacterRecognition.mjs](src/core/operations/OpticalCharacterRecognition.mjs)
- [src/web/static/fonts/bmfonts/RobotoMono72White.fnt](src/web/static/fonts/bmfonts/RobotoMono72White.fnt)
- [tests/browser/00_nightwatch.js](tests/browser/00_nightwatch.js)
- [tests/browser/01_io.js](tests/browser/01_io.js)
- [tests/browser/02_ops.js](tests/browser/02_ops.js)
- [tests/browser/browserUtils.js](tests/browser/browserUtils.js)
- [tests/operations/tests/Jq.mjs](tests/operations/tests/Jq.mjs)
- [tests/samples/Images.mjs](tests/samples/Images.mjs)
- [tests/samples/files/testocr.png](tests/samples/files/testocr.png)

</details>



The browser testing system provides end-to-end validation of CyberChef's web application functionality through automated browser testing. This system tests user interactions, operation execution, file handling, and complete user workflows in a real browser environment. For testing individual operation logic and core functionality, see [Operation Testing](5.2).

## Testing Framework Architecture

CyberChef's browser testing is built on Nightwatch.js, providing automated browser testing with Chrome WebDriver [nightwatch.json:10-18](). The system supports multiple deployment environments and includes comprehensive utilities for common testing operations.

Title: Nightwatch.js Testing Framework Architecture
```mermaid
graph TB
    subgraph "Configuration_Layer"
        nightwatch_json["nightwatch.json<br/>src_folders: tests/browser<br/>chromedriver configuration"]
        launch_urls["Launch URLs<br/>dev: localhost:8080<br/>prod: localhost:8000"]
    end
    
    subgraph "Test_Files"
        nightwatch_00["00_nightwatch.js<br/>Foundation tests"]
        io_01["01_io.js<br/>Input/Output tests"]
        ops_02["02_ops.js<br/>Operations sanity checks"]
        browserUtils["browserUtils.js<br/>Utility functions"]
    end
    
    subgraph "Test_Execution"
        before_hook["before() hook<br/>resizeWindow(1280, 800)<br/>waitForElementNotPresent('#preloader')"]
        test_methods["Test methods<br/>module.exports functions"]
    end
    
    nightwatch_json --> launch_urls
    nightwatch_json --> nightwatch_00
    nightwatch_json --> io_01
    nightwatch_json --> ops_02
    
    browserUtils --> nightwatch_00
    browserUtils --> io_01
    browserUtils --> ops_02
    
    before_hook --> test_methods
```

Sources: [nightwatch.json:1-32](), [tests/browser/00_nightwatch.js:12-16](), [tests/browser/01_io.js:94-101](), [tests/browser/02_ops.js:19-26]()

## Test Categories and Structure

The browser testing suite is organized into three main categories, each targeting specific aspects of the application functionality.

Title: Test Category Structure
```mermaid
graph TD
    subgraph "Foundation_Tests"
        FT["00_nightwatch.js"]
        LOAD["App Loading Validation"]
        UI["UI Element Presence"]
        OPS_LOAD["Operations Loading"]
        BASIC["Basic Recipe Execution"]
        NAV["UI Navigation"]
    end
    
    subgraph "Input_Output_Tests"
        IOT["01_io.js"]
        CM["CodeMirror Initialization"]
        CHARS["Special Character Handling"]
        ENC["Character Encoding"]
        EOL["Line Ending Support"]
        FILES["File Upload/Handling"]
    end
    
    subgraph "Operations_Tests"
        OT["02_ops.js"]
        CRYPTO["Cryptographic Operations"]
        TEXT["Text Processing"]
        IMAGE["Image Operations"]
        ANALYSIS["File Analysis"]
        HISTORICAL["Historical Ciphers"]
    end
    
    FT --> LOAD
    FT --> UI
    FT --> OPS_LOAD
    FT --> BASIC
    FT --> NAV
    
    IOT --> CM
    IOT --> CHARS
    IOT --> ENC
    IOT --> EOL
    IOT --> FILES
    
    OT --> CRYPTO
    OT --> TEXT
    OT --> IMAGE
    OT --> ANALYSIS
    OT --> HISTORICAL
```

| Test File | Purpose | Key Functions |
|-----------|---------|---------------|
| `00_nightwatch.js` | Foundation functionality | `"Loading screen"`, `"App loaded"`, `"Operations loaded"`, `"Recipe can be run"` [tests/browser/00_nightwatch.js:18-61]() |
| `01_io.js` | Input/output handling | `"CodeMirror has loaded correctly"`, `"Adding content"`, `"Special content"`, `"Character encoding"` [tests/browser/01_io.js:103-247]() |
| `02_ops.js` | Operation validation | `"Sanity check operations"` using `testOp()` [tests/browser/02_ops.js:28-30]() |

Sources: [tests/browser/00_nightwatch.js:11-182](), [tests/browser/01_io.js:93-146](), [tests/browser/02_ops.js:18-30]()

## Browser Utilities System

The `browserUtils.js` module provides standardized helper functions for common testing operations, ensuring consistency across test files and reducing code duplication.

Title: browserUtils.js Function Architecture
```mermaid
graph TB
    subgraph "browserUtils_Functions"
        clear_func["clear(browser)<br/>.click('#clr-recipe')<br/>.click('#clr-io')"]
        setInput_func["setInput(browser, input, type)<br/>.sendKeys('#input-text .cm-content')<br/>window.app.setInput(text)"]
        bake_func["bake(browser)<br/>.click('#bake')<br/>.waitForElementNotVisible('#stale-indicator')"]
        loadRecipe_func["loadRecipe(browser, opName, input, args)<br/>.urlHash('recipe=' + recipeConfig)"]
    end
    
    subgraph "UI_Element_Selectors"
        input_selectors["Input Elements<br/>'#input-text .cm-content'<br/>'#input-text .cm-status-bar'"]
        output_selectors["Output Elements<br/>'#output-text .cm-content'<br/>'#output-text .cm-status-bar'"]
        control_selectors["Control Elements<br/>'#bake'<br/>'#stale-indicator'"]
    end
    
    subgraph "Validation_Functions"
        expectOutput_func["expectOutput(browser, expected)<br/>window.app.manager.output.outputEditorView"]
        expectInput_func["expectInput(browser, expected)<br/>window.app.manager.input.inputEditorView"]
    end
    
    clear_func --> input_selectors
    setInput_func --> input_selectors
    bake_func --> control_selectors
    loadRecipe_func --> control_selectors
    
    expectOutput_func --> output_selectors
    expectInput_func --> input_selectors
```

**Key Utility Functions**

| Function | Purpose | Usage Pattern |
|----------|---------|---------------|
| `clear()` | Reset application state by clicking `#clr-recipe` and `#clr-io` [tests/browser/browserUtils.js:14-21]() | Called before each test to ensure a clean state. |
| `setInput()` | Set input text via `sendKeys` or direct `window.app.setInput()` [tests/browser/browserUtils.js:31-45]() | Used to populate the input editor. |
| `loadRecipe()` | Configure operation recipe via URL hash [tests/browser/browserUtils.js:153-178]() | Handles single strings or arrays of operations. |
| `bake()` | Triggers recipe execution via `#bake` button [tests/browser/browserUtils.js:52-65]() | Waits for `#stale-indicator` and `#output-loader` to disappear. |
| `expectOutput()` | Validate output content from `outputEditorView` [tests/browser/browserUtils.js:188-207]() | Supports string and regex matching. |

Sources: [tests/browser/browserUtils.js:14-207]()

## Special Character and Encoding Testing

The browser tests validate CyberChef's handling of special characters and various text encodings to ensure data integrity.

Title: Character and Encoding Test Space
```mermaid
graph TB
    subgraph "Character_Constants"
        SPECIAL_CHARS["SPECIAL_CHARS<br/>\\u0000-\\u001f, \\u007f-\\u009f<br/>\\u00ad, \\u061c, \\u200b"]
        ALL_BYTES["ALL_BYTES<br/>\\x00-\\xff complete range"]
        CONTROL_CHAR_NAMES["CONTROL_CHAR_NAMES object<br/>0: 'null', 7: 'bell', 10: 'line feed'"]
    end
    
    subgraph "CodeMirror_Elements"
        cm_specialChar["'.cm-specialChar' elements<br/>Control character rendering"]
        cm_status_bar["'.cm-status-bar' elements<br/>Encoding and EOL display"]
    end
    
    subgraph "Test_Logic"
        setChrEnc_test["setChrEnc(browser, io, enc)<br/>browserUtils.js:74"]
        setEOLSeq_test["setEOLSeq(browser, io, eol)<br/>browserUtils.js:93"]
    end
    
    SPECIAL_CHARS --> cm_specialChar
    ALL_BYTES --> cm_specialChar
    CONTROL_CHAR_NAMES --> cm_specialChar
    
    setChrEnc_test --> cm_status_bar
    setEOLSeq_test --> cm_status_bar
```

**Special Character and Encoding Test Implementation**

The system validates:
- **Control Characters**: Proper rendering of ASCII control characters (0x00-0x1F) with descriptive names defined in `CONTROL_CHAR_NAMES` [tests/browser/01_io.js:69-91]().
- **Encoding Detection**: Automatic detection and conversion between character encodings using `setChrEnc` [tests/browser/browserUtils.js:74-84]().
- **Line Ending Support**: Correct handling of `LF`, `CRLF`, and `CR` sequences using `setEOLSeq` [tests/browser/browserUtils.js:93-103]().

Sources: [tests/browser/01_io.js:26-91](), [tests/browser/browserUtils.js:74-103]()

## Operations Sanity Checks

The `02_ops.js` file contains a broad suite of "sanity checks" for operations. These ensure that operations are not completely broken after dependency updates or UI changes [tests/browser/02_ops.js:3-9]().

**Sanity Check Examples**

| Operation | Input | Expected Output | Args |
|-----------|-------|-----------------|------|
| `AES Decrypt` | `b443f7f7...` | `test output` | `[{"option": "Hex", "string": "0011..."}, ...]` [tests/browser/02_ops.js:33]() |
| `Bcrypt` | `test input` | `/^\$2b\$06\$.{53}$/` | `[6]` [tests/browser/02_ops.js:67]() |
| `Add Text To Image` | `PNG_HEX` | SHA2 Hash | `[[], ["Chef", "Center", ...], []]` [tests/browser/02_ops.js:37]() |

**Image Operation Testing**
Image operations like `Add Text To Image` or `Dither Image` are validated by checking the SHA2 hash of the resulting image output to ensure consistency [tests/browser/02_ops.js:37-44](). This involves complex arguments including font faces like "Roboto Mono" [src/core/operations/AddTextToImage.mjs:74]() and alignment options [src/core/operations/AddTextToImage.mjs:48]().

Sources: [tests/browser/02_ops.js:1-77](), [src/core/operations/AddTextToImage.mjs:39-104]()

## Nightwatch Configuration

The `nightwatch.json` file configures the test runner environment.

- **Source Folders**: Tests are located in `tests/browser` [nightwatch.json:2]().
- **Exclusions**: `browserUtils.js` is excluded from direct execution [nightwatch.json:3]().
- **Webdriver**: Uses `chromedriver` on port 9515 [nightwatch.json:12-13]().
- **Environments**:
    - `default`: Points to `http://localhost:8080` [nightwatch.json:9]().
    - `prod`: Points to `http://localhost:8000/index.html` [nightwatch.json:27]().

Sources: [nightwatch.json:1-31]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/web/App.mjs](src/web/App.mjs)
- [src/web/HTMLCategory.mjs](src/web/HTMLCategory.mjs)
- [src/web/HTMLOperation.mjs](src/web/HTMLOperation.mjs)
- [src/web/Manager.mjs](src/web/Manager.mjs)
- [src/web/html/index.html](src/web/html/index.html)
- [src/web/stylesheets/components/_button.css](src/web/stylesheets/components/_button.css)
- [src/web/stylesheets/components/_list.css](src/web/stylesheets/components/_list.css)
- [src/web/stylesheets/components/_pane.css](src/web/stylesheets/components/_pane.css)
- [src/web/stylesheets/layout/_io.css](src/web/stylesheets/layout/_io.css)
- [src/web/stylesheets/utils/_general.css](src/web/stylesheets/utils/_general.css)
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

</details>



CyberChef's web interface is a single-page application (SPA) designed for high-performance data transformation. The UI is built using standard HTML5, CSS3, and modern JavaScript, leveraging a custom "Waiter" pattern for event management and a modular CSS architecture for theming.

For detailed information about the CSS architecture and theming implementation, see [Styling System](#6.1). For the underlying web application architecture and event handling, see [Web Application Architecture](#2.2).

## UI Layout Architecture

The interface is divided into functional panes managed by the `App` class and organized via `split.js` for resizable layouts [src/web/App.mjs:69](). The DOM structure is defined in `index.html` [src/web/html/index.html:149-160]().

### Visual Component Map
The following diagram maps the logical UI regions to their primary managing classes and DOM identifiers.

```mermaid
graph TB
    subgraph UI_Manager["App & Manager Control"]
        App["App.mjs"]
        Manager["Manager.mjs"]
    end

    subgraph Panes["UI Layout Panes"]
        OpsPane["Operations Pane<br/>#operations<br/>(OperationsWaiter.mjs)"]
        RecipePane["Recipe Pane<br/>#recipe<br/>(RecipeWaiter.mjs)"]
        InputPane["Input Pane<br/>#input-text<br/>(InputWaiter.mjs)"]
        OutputPane["Output Pane<br/>#output-text<br/>(OutputWaiter.mjs)"]
    end

    UI_Manager --> OpsPane
    UI_Manager --> RecipePane
    UI_Manager --> InputPane
    UI_Manager --> OutputPane

    subgraph Interactions["User Interactions"]
        Drag["Sortable.js (Drag & Drop)"]
        Editor["CodeMirror 6 (Editors)"]
    end

    RecipePane -.-> Drag
    InputPane -.-> Editor
    OutputPane -.-> Editor
```
**Sources:** [src/web/App.mjs:31-38](), [src/web/Manager.mjs:63-76](), [src/web/waiters/InputWaiter.mjs:181-185](), [src/web/waiters/RecipeWaiter.mjs:35-40]()

## Core UI Components

### Input & Output Editors
CyberChef utilizes **CodeMirror 6** for both input and output fields to handle large datasets efficiently. These are managed by `InputWaiter` and `OutputWaiter` respectively.

*   **InputWaiter**: Handles file loading, character encoding detection, and EOL (End of Line) normalization [src/web/waiters/InputWaiter.mjs:63-68](). It supports multi-threaded file loading via `LoaderWorker` [src/web/waiters/InputWaiter.mjs:70-84]().
*   **OutputWaiter**: Manages the read-only output display, including specialized "HTML Output" modes for operations that render rich content [src/web/waiters/OutputWaiter.mjs:93-120]().
*   **Status Bar**: Both editors include a custom status bar extension that displays character counts, line counts, and encoding options [src/web/utils/statusBar.mjs:14-35]().

### Recipe Management
The Recipe pane allows users to chain operations.
*   **Drag and Drop**: Managed by `RecipeWaiter` using the `Sortable` library, allowing operations to be moved from the list into the recipe or reordered [src/web/waiters/RecipeWaiter.mjs:35-60]().
*   **Operation Rendering**: `HTMLOperation` handles the conversion of operation metadata into interactive HTML elements, including "ingredients" (arguments) [src/web/HTMLOperation.mjs:15-40]().

| Component | Class | Responsibility |
| :--- | :--- | :--- |
| **Operations List** | `OperationsWaiter` | Fuzzy search, category filtering, and populating the left pane [src/web/waiters/OperationsWaiter.mjs](). |
| **Ingredients** | `HTMLIngredient` | Rendering specific input types (strings, numbers, toggles) within an operation [src/web/HTMLOperation.mjs:36-39](). |
| **Controls** | `ControlsWaiter` | Managing the "Bake", "Step", and "Auto-Bake" buttons [src/web/waiters/ControlsWaiter.mjs:76-99](). |

**Sources:** [src/web/waiters/InputWaiter.mjs:51-84](), [src/web/waiters/OutputWaiter.mjs:48-76](), [src/web/waiters/RecipeWaiter.mjs:17-30](), [src/web/HTMLOperation.mjs:82-99]()

## User Experience Utilities

### Theming and Loading
CyberChef implements a theme-switching system that applies CSS classes to the document root.
*   **Preloader**: A randomized loading message system entertains users while the large `ChefWorker` scripts initialize [src/web/html/index.html:45-94]().
*   **Theme Application**: Themes are loaded from `localStorage` immediately in the `<head>` to prevent Flash of Unstyled Content (FOUC) [src/web/html/index.html:38-42]().

### State Synchronization
The UI state (recipe, input, and options) can be synchronized with the URL fragment, allowing for shareable links. This is handled by `ControlsWaiter.generateStateUrl` [src/web/waiters/ControlsWaiter.mjs:138-183]().

```mermaid
sequenceDiagram
    participant U as User
    participant CW as ControlsWaiter
    participant A as App
    participant URL as Browser URL

    U->>CW: Clicks "Save"
    CW->>A: getRecipeConfig()
    A-->>CW: Config Object
    CW->>CW: generateStateUrl(includeRecipe, includeInput)
    CW->>URL: Update window.location.hash
```
**Sources:** [src/web/waiters/ControlsWaiter.mjs:115-125](), [src/web/App.mjs:144-162]()

## Styling System

CyberChef uses a modular CSS approach where layout, components, and themes are separated.

| Directory | Purpose |
| :--- | :--- |
| `stylesheets/layout/` | Defines the skeleton (banner, panes, I/O areas) [src/web/stylesheets/layout/_io.css](). |
| `stylesheets/components/` | Styles for buttons, lists, and individual operation cards [src/web/stylesheets/components/_pane.css](). |
| `stylesheets/themes/` | Defines CSS variables for colors and fonts (Classic, Dark, etc.). |

For details on how to add new themes or modify component styles, see [Styling System](#6.1).

**Sources:** [src/web/stylesheets/layout/_io.css:1-18](), [src/web/stylesheets/components/_pane.css:1-10]()

---

# Page: Styling System

# Styling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [postcss.config.js](postcss.config.js)
- [src/core/operations/CSSSelector.mjs](src/core/operations/CSSSelector.mjs)
- [src/core/operations/Diff.mjs](src/core/operations/Diff.mjs)
- [src/core/operations/XPathExpression.mjs](src/core/operations/XPathExpression.mjs)
- [src/web/static/images/bombe.svg](src/web/static/images/bombe.svg)
- [src/web/stylesheets/components/_operation.css](src/web/stylesheets/components/_operation.css)
- [src/web/stylesheets/index.css](src/web/stylesheets/index.css)
- [src/web/stylesheets/layout/_banner.css](src/web/stylesheets/layout/_banner.css)
- [src/web/stylesheets/layout/_controls.css](src/web/stylesheets/layout/_controls.css)
- [src/web/stylesheets/layout/_modals.css](src/web/stylesheets/layout/_modals.css)
- [src/web/stylesheets/layout/_operations.css](src/web/stylesheets/layout/_operations.css)
- [src/web/stylesheets/layout/_recipe.css](src/web/stylesheets/layout/_recipe.css)
- [src/web/stylesheets/layout/_structure.css](src/web/stylesheets/layout/_structure.css)
- [src/web/stylesheets/operations/diff.css](src/web/stylesheets/operations/diff.css)
- [src/web/stylesheets/preloader.css](src/web/stylesheets/preloader.css)
- [src/web/stylesheets/themes/_classic.css](src/web/stylesheets/themes/_classic.css)
- [src/web/stylesheets/themes/_dark.css](src/web/stylesheets/themes/_dark.css)
- [src/web/stylesheets/themes/_geocities.css](src/web/stylesheets/themes/_geocities.css)
- [src/web/stylesheets/themes/_solarizedDark.css](src/web/stylesheets/themes/_solarizedDark.css)
- [src/web/stylesheets/themes/_solarizedLight.css](src/web/stylesheets/themes/_solarizedLight.css)
- [src/web/stylesheets/utils/_overrides.css](src/web/stylesheets/utils/_overrides.css)
- [src/web/waiters/WindowWaiter.mjs](src/web/waiters/WindowWaiter.mjs)
- [tests/operations/tests/StrUtils.mjs](tests/operations/tests/StrUtils.mjs)

</details>



This document describes CyberChef's CSS architecture, which provides theming capabilities and component-based styling for the web interface. The styling system uses CSS custom properties (CSS variables) to enable multiple themes and maintainable component styles.

For information about the overall web application architecture, see [Web Application Architecture](#2.2).

## CSS Architecture Overview

CyberChef's styling system is organized into three main layers: themes, component layouts, and vendor overrides. The architecture uses CSS custom properties to enable dynamic theming while maintaining consistent component styling.

```mermaid
graph TB
    subgraph "Theme Layer"
        Classic["_classic.css"]
        Dark["_dark.css"] 
        SolarizedLight["_solarizedLight.css"]
        SolarizedDark["_solarizedDark.css"]
        Geocities["_geocities.css"]
    end
    
    subgraph "CSS Custom Properties"
        FontVars[":root font variables"]
        ColorVars[":root color variables"]
        SizeVars[":root size variables"]
    end
    
    subgraph "Component Layout Layer"
        Pane["_pane.css"]
        Controls["_controls.css"]
        Operations["_operations.css"]
        Recipe["_recipe.css"]
        Banner["_banner.css"]
        Modals["_modals.css"]
    end
    
    subgraph "Vendor Override Layer"
        Overrides["_overrides.css"]
        Bootstrap["Bootstrap overrides"]
        CodeMirror["CodeMirror overrides"]
        Sortable["Sortable overrides"]
    end
    
    Classic --> FontVars
    Dark --> ColorVars
    SolarizedLight --> SizeVars
    SolarizedDark --> FontVars
    Geocities --> ColorVars
    
    FontVars --> Pane
    ColorVars --> Controls
    SizeVars --> Operations
    FontVars --> Recipe
    ColorVars --> Banner
    SizeVars --> Modals
    
    Pane --> Bootstrap
    Controls --> CodeMirror
    Operations --> Sortable
    Bootstrap --> Overrides
    CodeMirror --> Overrides
    Sortable --> Overrides
```

Sources: [src/web/stylesheets/themes/_classic.css:9-135](), [src/web/stylesheets/themes/_dark.css:9-131](), [src/web/stylesheets/utils/_overrides.css:1-265]()

## Theme System

The theme system uses CSS custom properties defined on the `:root` selector to enable runtime theme switching. Each theme file defines the same set of variables with theme-appropriate values.

### CSS Custom Property Categories

The theming system organizes CSS variables into logical categories:

| Category | Purpose | Example Variables |
|----------|---------|-------------------|
| Typography | Font families, sizes, weights | `--primary-font-family`, `--fixed-width-font-family` |
| Colors | Background, border, text colors | `--primary-background-colour`, `--primary-font-colour` |
| Operation Colors | Operation list styling | `--op-list-operation-bg-colour`, `--rec-list-operation-font-colour` |
| Button Colors | Button state styling | `--btn-default-bg-colour`, `--btn-success-hover-font-colour` |
| UI Elements | Scrollbars, highlights, misc | `--scrollbar-thumb`, `--input-highlight-colour` |

### Theme Implementation Structure

```mermaid
graph LR
    subgraph "Theme Selection"
        RootClass[":root.themeName"]
        ClassicRoot[":root.classic"]
        DarkRoot[":root.dark"]
        SolarizedRoot[":root.solarizedLight"]
    end
    
    subgraph "Variable Categories"
        Typography["Font Variables"]
        PrimaryColors["Primary Colors"]
        OperationColors["Operation Colors"]
        ButtonColors["Button Colors"]
        UIElements["UI Elements"]
    end
    
    subgraph "Component Usage"
        PaneComponent[".title background-color"]
        OperationComponent[".operation color"]
        ButtonComponent[".btn color"]
        ControlsComponent["#controls border"]
    end
    
    RootClass --> Typography
    ClassicRoot --> PrimaryColors
    DarkRoot --> OperationColors
    SolarizedRoot --> ButtonColors
    
    Typography --> PaneComponent
    PrimaryColors --> OperationComponent
    OperationColors --> ButtonComponent
    ButtonColors --> ControlsComponent
    UIElements --> ControlsComponent
```

Sources: [src/web/stylesheets/themes/_classic.css:9-10](), [src/web/stylesheets/themes/_dark.css:9](), [src/web/stylesheets/themes/_solarizedLight.css:9]()

### Core Typography Variables

All themes define consistent typography variables:

- `--primary-font-family`: Main UI font stack [src/web/stylesheets/themes/_classic.css:11-12]()
- `--primary-font-colour`: Primary text color [src/web/stylesheets/themes/_classic.css:13]()
- `--primary-font-size`: Base font size (14px) [src/web/stylesheets/themes/_classic.css:14]()
- `--fixed-width-font-family`: Monospace font for code/data [src/web/stylesheets/themes/_classic.css:17-18]()
- `--subtext-font-colour`: Secondary text color [src/web/stylesheets/themes/_classic.css:22]()

### Color System Variables

The color system uses semantic naming for maintainability:

- `--primary-background-colour`: Main background [src/web/stylesheets/themes/_classic.css:25]()
- `--secondary-background-colour`: Panel backgrounds [src/web/stylesheets/themes/_classic.css:26]()
- `--primary-border-colour`: Border colors [src/web/stylesheets/themes/_classic.css:28]()
- `--title-colour`: Section title colors [src/web/stylesheets/themes/_classic.css:31]()
- `--banner-font-colour`: Banner text color [src/web/stylesheets/themes/_classic.css:36]()

## Component Layout System

Component stylesheets use the CSS custom properties defined by themes to style specific UI areas.

### Operation Component Styling

Operations and their ingredients use a flexible grid-like system based on flexbox.

- `.operation`: The base container for an operation in the recipe or list [src/web/stylesheets/components/_operation.css:9-19]().
- `.ingredients`: A flex container for operation arguments [src/web/stylesheets/components/_operation.css:29-35]().
- **Ingredient Widths**: Managed via flex-grow and basis classes:
    - `.ing-very-wide`: `flex: 4 400px` [src/web/stylesheets/components/_operation.css:37-39]().
    - `.ing-wide`: `flex: 3 200px` [src/web/stylesheets/components/_operation.css:41-43]().
    - `.ing-medium`: `flex: 2 120px` [src/web/stylesheets/components/_operation.css:45-47]().
    - `.ing-short`: `flex: 1 80px` [src/web/stylesheets/components/_operation.css:49-51]().
- **State Styling**:
    - `.disabled`: Uses `--disabled-font-colour` [src/web/stylesheets/components/_operation.css:123-129]().
    - `.break`: Uses `--breakpoint-font-colour` for breakpoints [src/web/stylesheets/components/_operation.css:131-137]().

### Controls Layout System

The controls area handles the "Bake" functionality and automatic execution settings.

- `#controls`: Positioned at the bottom with a top border [src/web/stylesheets/layout/_controls.css:9-16]().
- `#controls-content`: Uses `flex-flow: row nowrap` to align bake buttons and auto-bake toggles [src/web/stylesheets/layout/_controls.css:18-23]().
- `.spin`: An animation used for loading states or processing [src/web/stylesheets/layout/_controls.css:59-69]().

### Banner Area

The banner provides global links and notices at the top of the application.

- `#banner`: Fixed height of 30px with theme-dependent background and font colors [src/web/stylesheets/layout/_banner.css:9-18]().
- `#notice-wrapper`: Handles scrolling or truncated notices [src/web/stylesheets/layout/_banner.css:59-64]().

## Vendor Library Overrides

CyberChef heavily customizes third-party libraries to ensure they adhere to the active theme.

### Bootstrap Overrides

Extensive overrides are applied to Bootstrap 4 components:

- **Buttons**: `.btn.btn-raised.btn-secondary` and `.btn.btn-raised.btn-success` are mapped to theme variables like `--btn-default-bg-colour` and `--btn-success-bg-colour` [src/web/stylesheets/utils/_overrides.css:45-83]().
- **Form Controls**: `.form-control` uses linear gradients for the focus underline effect, utilizing `--input-highlight-colour` [src/web/stylesheets/utils/_overrides.css:109-114]().
- **Modals**: `.modal-content` background is driven by `--primary-background-colour` [src/web/stylesheets/layout/_modals.css:9-11]().

### CodeMirror and Material Icons

- **Material Icons**: A custom `@font-face` is defined to load icons locally [src/web/stylesheets/utils/_overrides.css:12-17]().
- **CodeMirror**: Overrides for special characters (`.cm-specialChar`) ensure visibility across dark and light themes [src/web/stylesheets/utils/_overrides.css:261-264]().

## Preloader System

The preloader handles the visual state while the application bundles are loading.

- `#loader-wrapper`: A full-screen fixed overlay [src/web/stylesheets/preloader.css:9-17]().
- `.loader`: A CSS-animated spinning circle using three colors: `--loader-outer-colour`, `--loader-middle-colour`, and `--loader-inner-colour` [src/web/stylesheets/preloader.css:19-60]().
- `.loaded`: A state class applied to the body once loading is complete, triggering fade-out transitions and "bump" animations for recipe items [src/web/stylesheets/preloader.css:87-144]().

Sources: [src/web/stylesheets/preloader.css:1-163](), [src/web/stylesheets/components/_operation.css:1-200](), [src/web/stylesheets/layout/_controls.css:1-70]()

## Theme-Specific Implementations

### Classic Theme
The default theme. Defines `:root` and `:root.classic`. Uses a light color palette (green for recipe, blue for operations) [src/web/stylesheets/themes/_classic.css:9-135]().

### Dark Theme
Optimized for low-light environments. Uses dark grays (`#1e1e1e`) and high-contrast blues for highlights [src/web/stylesheets/themes/_dark.css:9-131]().

### Solarized (Light & Dark)
Based on the Solarized color palette by Ethan Schoonover. Defines base variables like `--base03` through `--base3` and maps them to UI elements [src/web/stylesheets/themes/_solarizedLight.css:9-150](), [src/web/stylesheets/themes/_solarizedDark.css:9-148]().

### Geocities Theme
A novelty theme that overrides font families to Comic Sans and uses bright, saturated colors typical of 90s web design [src/web/stylesheets/themes/_geocities.css:9-131]().

Sources: [src/web/stylesheets/themes/_classic.css:1-136](), [src/web/stylesheets/themes/_dark.css:1-132](), [src/web/stylesheets/themes/_solarizedDark.css:1-149](), [src/web/stylesheets/themes/_solarizedLight.css:1-151]()

---

# Page: Glossary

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
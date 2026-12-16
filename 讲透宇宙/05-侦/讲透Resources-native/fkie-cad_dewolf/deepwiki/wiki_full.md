# Page: dewolf Decompiler — Project Overview

# dewolf Decompiler — Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [decompiler/backend/codegenerator.py](decompiler/backend/codegenerator.py)
- [decompiler/frontend/binaryninja/frontend.py](decompiler/frontend/binaryninja/frontend.py)
- [decompiler/pipeline/pipeline.py](decompiler/pipeline/pipeline.py)
- [decompiler/task.py](decompiler/task.py)
- [plugin.json](plugin.json)
- [update_for_release.py](update_for_release.py)

</details>



dewolf is a research decompiler developed through a collaboration between Fraunhofer FKIE and DSO National Laboratories [README.md:10-12](). It is designed to transform binary executables into a structured, readable C-like representation. While it functions as a standalone tool, it is primarily integrated as a plugin for **Binary Ninja**, leveraging its Medium-Level Intermediate Language (MLIL) as the foundation for decompilation [README.md:14-15]().

## Research Foundations
The core restructuring logic of dewolf is based on the **DREAM/DREAM++** research [README.md:12-13](). This approach focuses on pattern-independent control flow restructuring, allowing the decompiler to recover high-level control structures (like loops and complex conditionals) from arbitrary graphs without relying solely on rigid pattern matching.

## System Architecture

The dewolf architecture is centered around the `DecompilerTask` [decompiler/task.py:18-30](), which acts as a container for a single function's lifecycle: from its initial lifting via a frontend to its final C code emission.

### High-Level Component Interaction
The following diagram illustrates how the major system components bridge the gap between Binary Ninja's MLIL and the final C output.

**Diagram: Dataflow from Binary Ninja to C Code**
```mermaid
graph TD
    subgraph "Binary Ninja Space"
        BN_MLIL["MLIL SSA Form"]
        BN_Types["BN Type System"]
    end

    subgraph "dewolf Frontend [decompiler/frontend/]"
        Frontend["BinaryninjaFrontend"]
        Lifter["BinaryninjaLifter"]
        Parser["BinaryninjaParser"]
    end

    subgraph "dewolf Core [decompiler/pipeline/]"
        Task["DecompilerTask"]
        Pipeline["DecompilerPipeline"]
        CFG["ControlFlowGraph"]
        AST["AbstractSyntaxTree"]
    end

    subgraph "dewolf Backend [decompiler/backend/]"
        CodeGen["CodeGenerator"]
        CExprGen["CExpressionGenerator"]
        Visitor["CodeVisitor"]
    end

    BN_MLIL --> Parser
    BN_Types --> Lifter
    Parser --> CFG
    Lifter --> Task
    CFG --> Pipeline
    Pipeline --> AST
    AST --> Visitor
    Visitor --> CodeGen
    CodeGen --> OUT["C Source Code"]

    style Task stroke-dasharray: 5 5
```
Sources: [decompiler/frontend/binaryninja/frontend.py:21-83](), [decompiler/pipeline/pipeline.py:47-73](), [decompiler/backend/codegenerator.py:14-38]()

## Integration with Binary Ninja
dewolf is implemented as a Binary Ninja UI and Helper plugin [plugin.json:3-4](). It registers a custom dock widget (`DewolfWidget`) that allows users to view decompiled code side-by-side with the Binary Ninja linear or graph views [plugin.json:7]().

- **Frontend:** The `BinaryninjaFrontend` class manages the interaction with the Binary Ninja API, handling function resolution by name or address [decompiler/frontend/binaryninja/frontend.py:141-166]().
- **GUI:** The plugin provides asynchronous decompilation using a worker model to keep the UI responsive.
- **Configuration:** Settings can be managed directly within Binary Ninja via **Edit > Preferences > Settings** [README.md:105-107]().

For more details, see [Binary Ninja GUI Plugin and Widget](#1.2).

## The Decompilation Pipeline
The `DecompilerPipeline` coordinates the transformation of code through several distinct phases [decompiler/pipeline/pipeline.py:47-53]().

| Phase | Description | Key Stages |
| :--- | :--- | :--- |
| **Preprocessing** | Cleans up compiler-specific idioms and stack protections. | `RemoveStackCanary`, `CompilerIdiomHandling` [decompiler/pipeline/pipeline.py:31-42]() |
| **CFG Optimization** | Simplifies the graph and propagates expressions. | `ExpressionPropagation`, `DeadCodeElimination` [decompiler/pipeline/default.py]() |
| **Restructuring** | Converts the CFG into a structured AST. | `OutOfSsaTranslation`, `PatternIndependentRestructuring` [decompiler/pipeline/pipeline.py:44-45]() |
| **AST Refinement** | Polishes the AST for readability. | `ReadabilityBasedRefinement`, `VariableNameGeneration` [decompiler/pipeline/default.py]() |

**Diagram: Pipeline Stage Execution**
```mermaid
graph LR
    subgraph "Pipeline Execution [decompiler/pipeline/pipeline.py]"
        Start["run(DecompilerTask)"] --> Pre["PREPROCESSING_STAGES"]
        Pre --> CFG["CFG_STAGES (Optimization)"]
        CFG --> SSA["OutOfSsaTranslation"]
        SSA --> Restruct["PatternIndependentRestructuring"]
        Restruct --> AST["AST_STAGES (Refinement)"]
        AST --> End["generate_function()"]
    end

    subgraph "Task State [decompiler/task.py]"
        T_CFG["task.cfg"]
        T_AST["task.ast"]
    end

    Pre -.-> T_CFG
    CFG -.-> T_CFG
    Restruct -.-> T_AST
    AST -.-> T_AST
```
Sources: [decompiler/pipeline/pipeline.py:88-118](), [decompiler/task.py:18-30]()

## Subsystem Map

- **`decompiler.frontend`**: Ingests MLIL from Binary Ninja and builds the initial internal `ControlFlowGraph`.
- **`decompiler.structures`**: Defines the internal Pseudo IR, including `DataflowObject`, `Expression`, and the `Type` system.
- **`decompiler.pipeline`**: The engine that executes `PipelineStage` instances to transform the `DecompilerTask`.
- **`decompiler.backend`**: Translates the refined `AbstractSyntaxTree` into formatted C code using `CodeVisitor` and `CExpressionGenerator`.
- **`decompiler.util`**: Contains the `Options` system, serialization, and visualization tools.

## Child Pages
For deeper technical exploration, please refer to the following child pages:
- [Getting Started: Installation, Configuration, and Usage](#1.1) — Requirements, setup, and CLI/GUI usage instructions.
- [Binary Ninja GUI Plugin and Widget](#1.2) — Details on the UI implementation and asynchronous interaction model.

---
**Sources:**
- [README.md:1-131]()
- [plugin.json:1-32]()
- [decompiler/task.py:1-64]()
- [decompiler/pipeline/pipeline.py:1-159]()
- [decompiler/frontend/binaryninja/frontend.py:1-180]()
- [decompiler/backend/codegenerator.py:1-63]()

---

# Page: Getting Started: Installation, Configuration, and Usage

# Getting Started: Installation, Configuration, and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile.venv](Makefile.venv)
- [README.md](README.md)
- [config.json](config.json)
- [decompile.py](decompile.py)
- [decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py](decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py)
- [decompiler/util/bugfinder/bugfinder.py](decompiler/util/bugfinder/bugfinder.py)
- [decompiler/util/commandline.py](decompiler/util/commandline.py)
- [decompiler/util/options.py](decompiler/util/options.py)
- [example-config.json](example-config.json)
- [plugin.json](plugin.json)
- [pytest.ini](pytest.ini)
- [requirements.txt](requirements.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/frontend/test-lifting.py](tests/frontend/test-lifting.py)
- [tests/pipeline/dataflowanalysis/test_common_subexpression_elimination.py](tests/pipeline/dataflowanalysis/test_common_subexpression_elimination.py)
- [tests/util/test_commandline.py](tests/util/test_commandline.py)
- [update_for_release.py](update_for_release.py)

</details>



This page provides a comprehensive guide to setting up and using the **dewolf** decompiler. It covers environment preparation, installation as a Binary Ninja plugin, command-line interface (CLI) usage, and the hierarchical configuration system.

## System Requirements and Dependencies

dewolf relies on several external tools and libraries to perform code formatting, graph visualization, and logic solving.

### Core Dependencies
*   **Python (>= 3.10):** The primary runtime environment `[README.md:26-26]()`.
*   **Binary Ninja (>= 3.4):** Required for the lifting frontend and GUI integration `[README.md:27-27]()`.
*   **astyle:** Used for indentation and formatting of the generated C code `[README.md:28-28]()`.
*   **libgraph-easy-perl:** Optional; used for rendering ASCII representations of Control Flow Graphs (CFGs) in logs or debug views `[README.md:29-29]()`.
*   **Z3 Solver:** Used by the logic engine for path elimination and condition simplification `[requirements.txt:10-10]()`.

### Python Environment
The `requirements.txt` file specifies the necessary Python packages:
*   `delogic` and `dewolf-idioms`: Custom logic and idiom handling libraries `[requirements.txt:1-2]()`.
*   `networkx`: Core graph library for CFG and AST manipulation `[requirements.txt:5-5]()`.
*   `pygments`: Syntax highlighting for the `DecoratedCode` utility `[requirements.txt:7-7]()`.

**Sources:** `[README.md:23-37]()`, `[requirements.txt:1-11]()`, `[plugin.json:13-17]()`.

---

## Installation

### GUI Plugin Installation
To use dewolf within the Binary Ninja GUI, the repository must be placed in the Binary Ninja user plugins directory.

1.  **Locate Plugin Folder:**
    *   **Linux:** `~/.binaryninja/plugins`
    *   **MacOS:** `~/Library/Application Support/Binary Ninja`
    *   **Windows:** `%APPDATA%\Binary Ninja`
2.  **Clone Repository:** Clone the dewolf source into this directory `[README.md:43-48]()`.
3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
4.  **Install API:** Ensure the Binary Ninja Python API is accessible to your environment using the `install_api.py` script provided with Binary Ninja `[README.md:60-64]()`.

### Docker Installation
A `Dockerfile` is provided for headless or containerized environments. It automates the setup of Ubuntu 22.04, installs system dependencies (including Binary Ninja's requirements), and configures a virtual environment via `Makefile.venv` `[Dockerfile:1-51]()`.

**Sources:** `[README.md:39-67]()`, `[Dockerfile:1-51]()`, `[Makefile.venv:1-27]()`.

---

## Configuration System

dewolf utilizes a hierarchical configuration system managed by the `Options` class `[decompiler/util/options.py:43-43]()`. Settings are loaded and overridden in a specific order of precedence.

### Configuration Sources
1.  **`default.json`**: Contains the baseline settings and schema definitions (titles, descriptions, types) `[decompiler/util/options.py:47-47]()`.
2.  **`config.json`**: A user-provided file in the root directory for persistent CLI overrides `[decompiler/util/options.py:48-48]()`.
3.  **Binary Ninja Settings**: If running in GUI mode, settings are registered in the "dewolf" group and retrieved via the Binary Ninja `Settings` API `[decompiler/util/options.py:94-106]()`.
4.  **CLI Arguments**: Command-line flags (e.g., `--verbose`) take ultimate precedence for a single execution `[decompiler/util/commandline.py:51-51]()`.

### The Options System Data Flow
The following diagram illustrates how the `Options` class aggregates settings from different environments.

**Diagram: Options Initialization and Data Flow**
```mermaid
graph TD
    subgraph "Storage_Space"
        DF["default.json"]
        UC["config.json"]
        BN_SET["Binary Ninja Settings DB"]
    end

    subgraph "Code_Entity_Space"
        OPT["Options Class (decompiler/util/options.py)"]
        CLI["parse_commandline() (decompiler/util/commandline.py)"]
    end

    DF -->|"_defaults"| OPT
    UC -->|"_load_user_config()"| OPT
    BN_SET -->|"_register_gui_settings()"| OPT
    CLI -->|"from_cli()"| OPT

    OPT -->|"getboolean() / getint()"| STAGES["Pipeline Stages"]
```
**Sources:** `[decompiler/util/options.py:43-168]()`, `[decompiler/util/commandline.py:28-52]()`.

---

## Usage

### GUI Integration
Once installed, dewolf adds a dock widget to Binary Ninja.
*   **Activation:** Enable via **Tools > dewolf decompiler** or **View > Other Docks > Show Dewolf** `[README.md:75-75](), [plugin.json:7-7]()`.
*   **Follow Mode:** Toggling the "follow" button automatically decompiles the function currently selected in the Binary Ninja linear or graph view `[README.md:78-78]()`.
*   **Navigation:** Double-clicking function names within the dewolf widget triggers navigation and decompilation of the target symbol `[README.md:76-76]()`.

### Command Line Interface (CLI)
The `decompile.py` script serves as the entry point for batch processing or standalone usage.

| Command | Description |
| :--- | :--- |
| `python decompile.py <bin>` | Decompile all functions in the binary `[README.md:88-88]()`. |
| `python decompile.py <bin> <func>` | Decompile a specific function by name or address `[README.md:94-94]()`. |
| `--output / -o` | Write the decompiled C code to a file `[decompiler/util/commandline.py:47-47]()`. |
| `--verbose / -v` | Increase logging level (up to `-vvv` for DEBUG) `[decompiler/util/commandline.py:44-45]()`. |
| `--print-config` | Display the current active configuration `[decompiler/util/commandline.py:49-49]()`. |

### Bulk Analysis and Bugfinding
For research and regression testing, the `bugfinder.py` utility allows for bulk decompilation across large corpora. It captures exceptions and stores results (success/failure, timing, code) in a SQLite database via the `DBConnector` class `[decompiler/util/bugfinder/bugfinder.py:53-75]()`.

**Diagram: CLI and Bugfinder Execution Flow**
```mermaid
graph LR
    subgraph "Input"
        BIN["Binary File"]
    end

    subgraph "CLI_Execution"
        D_PY["decompile.py"]
        CMD["parse_commandline()"]
    end

    subgraph "Bulk_Analysis"
        BF["bugfinder.py"]
        REP["DecompilerReporter"]
        DB["DBConnector (SQLite)"]
    end

    BIN --> D_PY
    D_PY --> CMD
    CMD -->|"Options.from_cli()"| PIPE["Decompiler Pipeline"]

    BIN --> BF
    BF --> REP
    REP -->|"iter_function_reports()"| PIPE
    PIPE -->|"Capture Exception/Result"| DB
```
**Sources:** `[decompile.py:1-10]()`, `[decompiler/util/commandline.py:55-88]()`, `[decompiler/util/bugfinder/bugfinder.py:158-201]()`.

---

## Developer and Testing Tools

dewolf includes a robust testing infrastructure to ensure pipeline stability.
*   **Pytest Integration:** Tests are managed via `pytest`. The `conftest.py` file handles test discovery for system tests and coreutils integration tests `[tests/conftest.py:29-47]()`.
*   **Visualization:** The `DecoratedCode` class uses `pygments` for terminal colorization and `astyle` for formatting before outputting to the user `[decompiler/util/commandline.py:76-78](), [decompiler/util/decoration.py:1-20]()`.

**Sources:** `[tests/conftest.py:1-135]()`, `[README.md:28-37]()`.

---

# Page: Binary Ninja GUI Plugin and Widget

# Binary Ninja GUI Plugin and Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [__init__.py](__init__.py)
- [decompiler/frontend/frontend.py](decompiler/frontend/frontend.py)
- [decompiler/util/decoration.py](decompiler/util/decoration.py)
- [decompiler/util/widget.py](decompiler/util/widget.py)
- [plugin.json](plugin.json)
- [tests/samples/src/systemtests/test_condition.c](tests/samples/src/systemtests/test_condition.c)
- [tests/samples/src/systemtests/test_goto.c](tests/samples/src/systemtests/test_goto.c)
- [tests/samples/src/systemtests/test_loop.c](tests/samples/src/systemtests/test_loop.c)
- [tests/util/test_closeable_named_temporary_file.py](tests/util/test_closeable_named_temporary_file.py)
- [update_for_release.py](update_for_release.py)

</details>



The dewolf decompiler is primarily interfaced through its Binary Ninja GUI plugin. This integration provides a dockable widget for viewing decompiled C-like code, interactive navigation, and background decompilation to ensure the UI remains responsive during complex analysis tasks.

### Plugin Registration and Entry Point

The plugin registers itself with Binary Ninja via the `__init__.py` script. It performs several key registration tasks when the Binary Ninja UI is enabled:

1.  **Plugin Command**: It registers a function-level command "Decompile" using `PluginCommand.register_for_function` [[__init__.py:61-61]](). This allows users to right-click a function in the linear or graph view and trigger a decompilation report.
2.  **Options Registration**: It initializes the dewolf configuration system within the Binary Ninja Settings UI by calling `Options.from_gui()` [[__init__.py:62-62]]().
3.  **Widget Initialization**: It attempts to load and add the `DewolfWidget` to the Binary Ninja interface [[__init__.py:67-67]]().

The following diagram illustrates the initialization flow:

**Plugin Registration Flow**
```mermaid
graph TD
    subgraph "Binary Ninja Loading"
        A["__init__.py"] --> B{"core_ui_enabled()"}
    end

    subgraph "Registration"
        B -- "Yes" --> C["PluginCommand.register_for_function('Decompile')"]
        B -- "Yes" --> D["Options.from_gui()"]
        B -- "Yes" --> E["add_dewolf_widget()"]
    end

    subgraph "Widget Creation"
        E --> F["DewolfWidget.__init__"]
        F --> G["WidgetPane.register_widget"]
    end
```
Sources: [[__init__.py:58-70]](), [[decompiler/util/widget.py:10-11]]()

### The DewolfWidget Dock Pane

The `DewolfWidget` is a custom `QWidget` that serves as the primary interface for dewolf within Binary Ninja. It is managed as a `WidgetPane` [[decompiler/util/widget.py:181-183]]().

#### Key Components:
*   **CodeDisplay**: A `QPlainTextEdit` subclass used to render the decompiled code. It handles custom font settings (bold, italic, size) fetched from Binary Ninja preferences [[decompiler/util/widget.py:71-99]]().
*   **Navigation Controls**: A toolbar containing a "Decompile" button (to force refresh) and a "Follow" button [[decompiler/util/widget.py:200-210]]().
*   **Follow Mode**: When enabled, the widget tracks the user's location in the Binary Ninja `ViewFrame`. If the user clicks a different function, the widget automatically triggers decompilation for that function [[decompiler/util/widget.py:236-241]]().

### Asynchronous Decompilation Model

To prevent the Binary Ninja GUI from freezing during long-running decompilation tasks, dewolf utilizes a `QThreadPool` and a `Worker`/`Signal` pattern.

1.  **Worker Class**: Inherits from `QRunnable`. It encapsulates the call to `Decompiler.decompile` [[decompiler/util/widget.py:28-44]]().
2.  **Execution**: When a decompilation is requested, a `Worker` is instantiated and passed to the global `QThreadPool`.
3.  **Signals**: The `Worker` communicates back to the `DewolfWidget` using a `Signals` object (subclass of `QObject`) [[decompiler/util/widget.py:31-37]]():
    *   `task_name`: Emitted when starting.
    *   `result`: Emitted with the generated code string upon success [[decompiler/util/widget.py:57-57]]().
    *   `error`: Emitted with traceback information if an exception occurs [[decompiler/util/widget.py:55-55]]().
    *   `finished`: Emitted regardless of success/failure to cleanup state [[decompiler/util/widget.py:59-59]]().

**Asynchronous Execution Flow**
```mermaid
sequenceDiagram
    participant W as DewolfWidget
    participant T as QThreadPool
    participant R as Worker (QRunnable)
    participant D as Decompiler

    W->>R: Instantiate(BinaryView, Function)
    W->>T: start(Worker)
    T->>R: run()
    activate R
    R->>D: decompile_for_widget()
    activate D
    D-->>R: DecoratedCode (string)
    deactivate D
    R->>W: signal.result.emit(code)
    R->>W: signal.finished.emit()
    deactivate R
    W->>W: update_code_display()
```
Sources: [[decompiler/util/widget.py:28-60]](), [[decompiler/util/widget.py:308-330]]()

### Syntax Highlighting and Formatting

The code displayed in the widget is processed for readability and visual clarity:

*   **Formatting**: The decompiler output is passed through `astyle` (if installed) to ensure consistent C indentation [[decompiler/util/decoration.py:47-50]]().
*   **Syntax Highlighting**: The `DewolfHighlighter` class (a `QSyntaxHighlighter`) applies theme-aware coloring. It uses `CppLexer` from the `pygments` library to tokenize the code and maps pygments tokens to Binary Ninja `ThemeColor` values (e.g., `KeywordColor`, `NameColor`, `NumberColor`) [[decompiler/util/widget.py:433-460]]().
*   **DecoratedCode**: The `DecoratedCode.formatted_plain` method handles the final string preparation before it is handed to the `CodeDisplay` [[decompiler/util/widget.py:68-68]]().

### Interactive Navigation

The `CodeDisplay` widget supports interaction to bridge the decompiled view with Binary Ninja's other views:

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Double-Click** | `mouseDoubleClickEvent` | Captures the word under the cursor and emits `double_click_word` [[decompiler/util/widget.py:107-109]](). |
| **Jump to Symbol** | `jump_to_symbol` | The widget searches for the symbol name in the `BinaryView`. If found, it updates the Binary Ninja `ViewFrame` to that address [[decompiler/util/widget.py:378-385]](). |
| **Token Selection** | `mousePressEvent` | Emits `select_token` to highlight occurrences of the variable/symbol within the widget [[decompiler/util/widget.py:111-113]](). |

Sources: [[decompiler/util/widget.py:71-125]](), [[decompiler/util/widget.py:378-390]]()

---

# Page: Core Architecture: The Decompilation Pipeline

# Core Architecture: The Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/backend/codegenerator.py](decompiler/backend/codegenerator.py)
- [decompiler/frontend/binaryninja/frontend.py](decompiler/frontend/binaryninja/frontend.py)
- [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py](decompiler/pipeline/controlflowanalysis/readability_based_refinement.py)
- [decompiler/pipeline/pipeline.py](decompiler/pipeline/pipeline.py)
- [decompiler/task.py](decompiler/task.py)
- [decompiler/util/default.json](decompiler/util/default.json)
- [tests/pipeline/controlflowanalysis/test_readability_based_refinement.py](tests/pipeline/controlflowanalysis/test_readability_based_refinement.py)

</details>



The `dewolf` decompilation pipeline is a multi-stage transformation engine that converts low-level lifted IR into structured C source code. The architecture is centered around a linear execution model where a `DecompilerTask` container is passed through a sequence of `PipelineStage` implementations.

## High-Level Pipeline Flow

The transformation process follows a structured sequence from binary ingestion to code emission. The pipeline is orchestrated by the `DecompilerPipeline` class [decompiler/pipeline/pipeline.py:47-48](), which manages four distinct categories of stages.

```mermaid
graph TD
    subgraph "Frontend"
        A["BinaryninjaFrontend"]
    end

    subgraph "DecompilerPipeline"
        B["PREPROCESSING_STAGES"]
        C["CFG_STAGES (Optimizations)"]
        D["POSTPROCESSING_STAGES (Restructuring)"]
        E["AST_STAGES (Refinement)"]
    end

    subgraph "Backend"
        F["CodeGenerator"]
    end

    A -- "Lifts MLIL to CFG" --> B
    B --> C
    C -- "OutOfSsaTranslation" --> D
    D -- "PatternIndependentRestructuring" --> E
    E -- "AbstractSyntaxTree" --> F
    F -- "C Source" --> G["Output"]

    Sources["Sources: [decompiler/pipeline/pipeline.py:31-45](), [decompiler/backend/codegenerator.py:14-15]()"]
```

### 1. Frontend: Ingestion and Lifting
The `BinaryninjaFrontend` [decompiler/frontend/binaryninja/frontend.py:21-22]() is responsible for interfacing with the Binary Ninja API. It uses a `BinaryninjaParser` [decompiler/frontend/binaryninja/frontend.py:17]() to lift Medium Level IL (MLIL) SSA form into the `dewolf` internal Control Flow Graph (`CFG`) representation.
*   **For details, see [Frontend: Binary Ninja Lifting](#3).**

### 2. The DecompilerTask
All data related to a single function's decompilation is encapsulated in a `DecompilerTask` [decompiler/task.py:18-19](). This object serves as the shared state for all pipeline stages, containing:
*   `cfg`: The current Control Flow Graph [decompiler/task.py:25]().
*   `ast`: The Abstract Syntax Tree (populated during restructuring) [decompiler/task.py:26]().
*   `complex_types`: Metadata about structs, unions, and enums [decompiler/task.py:30]().
*   `options`: Configuration settings for the pipeline [decompiler/task.py:24]().

### 3. Pipeline Execution Engine
The `DecompilerPipeline` executes stages defined in `PREPROCESSING_STAGES`, `CFG_STAGES`, `POSTPROCESSING_STAGES`, and `AST_STAGES` [decompiler/pipeline/pipeline.py:58-73]().

| Category | Purpose | Key Components |
| :--- | :--- | :--- |
| **Preprocessing** | Normalize the graph after lifting. | `RemoveStackCanary`, `MemPhiConverter` [decompiler/pipeline/pipeline.py:31-42]() |
| **CFG Optimizations** | Dataflow and graph-level simplification. | `ExpressionPropagation`, `DeadCodeElimination` [decompiler/pipeline/default.py]() |
| **Postprocessing** | Structural transformation. | `OutOfSsaTranslation`, `PatternIndependentRestructuring` [decompiler/pipeline/pipeline.py:44]() |
| **AST Refinement** | Polish the structured code for readability. | `ReadabilityBasedRefinement`, `ExpressionSimplification` [decompiler/pipeline/default.py]() |

*   **For details, see [DecompilerTask and Pipeline Execution](#2.1).**

### 4. Configuration and Options
The behavior of the pipeline is highly configurable via `default.json` [decompiler/util/default.json:1](). This file defines thresholds for optimizations (e.g., `common-subexpression-elimination.threshold` [decompiler/util/default.json:27]()) and toggles for specific stages like `remove-stack-canary` [decompiler/util/default.json:103]().
*   **For details, see [Pipeline Configuration (default.json and Options)](#2.2).**

### 5. Backend: Code Generation
The final stage is the `CodeGenerator` [decompiler/backend/codegenerator.py:14](). It uses a `CodeVisitor` [decompiler/backend/codegenerator.py:7]() to traverse the `AbstractSyntaxTree` and emit formatted C code using a predefined `TEMPLATE` [decompiler/backend/codegenerator.py:17]().

## Pipeline Stage Interface

Every transformation in the pipeline implements the `PipelineStage` interface. This ensures a consistent contract where each stage can validate its dependencies and run its logic against the `DecompilerTask` [decompiler/pipeline/pipeline.py:107-111]().

```mermaid
classDiagram
    class PipelineStage {
        <<interface>>
        +name: str
        +dependencies: List[str]
        +run(task: DecompilerTask)
    }
    class DecompilerTask {
        +cfg: ControlFlowGraph
        +ast: AbstractSyntaxTree
        +options: Options
        +fail(origin: str, ex: Exception)
    }
    class DecompilerPipeline {
        +stages: List[PipelineStage]
        +run(task: DecompilerTask)
        +validate()
    }

    DecompilerPipeline --> PipelineStage : executes
    PipelineStage ..> DecompilerTask : modifies
    
    Sources: [decompiler/pipeline/stage.py](), [decompiler/pipeline/pipeline.py:47-119](), [decompiler/task.py:18-50]()
```

## Error Handling and Debugging
If a stage encounters an unrecoverable error, it calls `task.fail()` [decompiler/task.py:44](). This marks the task as failed and records the `failure_origin` [decompiler/task.py:62](). The pipeline then halts execution for that task [decompiler/pipeline/pipeline.py:115-118]().

In debug mode, the pipeline can validate that no `DataflowObject` duplicates exist across instructions [decompiler/pipeline/pipeline.py:150-159](), ensuring IR integrity between stages.

---
**Sources:**
*   Pipeline definitions and stage categories: [decompiler/pipeline/pipeline.py:31-45]()
*   DecompilerTask structure: [decompiler/task.py:18-31]()
*   Code Generation logic: [decompiler/backend/codegenerator.py:40-53]()
*   Pipeline configuration schema: [decompiler/util/default.json:1-111]()

---

# Page: DecompilerTask and Pipeline Execution

# DecompilerTask and Pipeline Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/backend/codegenerator.py](decompiler/backend/codegenerator.py)
- [decompiler/frontend/binaryninja/frontend.py](decompiler/frontend/binaryninja/frontend.py)
- [decompiler/pipeline/controlflowanalysis/__init__.py](decompiler/pipeline/controlflowanalysis/__init__.py)
- [decompiler/pipeline/controlflowanalysis/loop_name_generator.py](decompiler/pipeline/controlflowanalysis/loop_name_generator.py)
- [decompiler/pipeline/controlflowanalysis/loop_utility_methods.py](decompiler/pipeline/controlflowanalysis/loop_utility_methods.py)
- [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py](decompiler/pipeline/controlflowanalysis/readability_based_refinement.py)
- [decompiler/pipeline/default.py](decompiler/pipeline/default.py)
- [decompiler/pipeline/pipeline.py](decompiler/pipeline/pipeline.py)
- [decompiler/task.py](decompiler/task.py)
- [decompiler/util/default.json](decompiler/util/default.json)
- [tests/pipeline/controlflowanalysis/test_loop_name_generator.py](tests/pipeline/controlflowanalysis/test_loop_name_generator.py)
- [tests/pipeline/controlflowanalysis/test_readability_based_refinement.py](tests/pipeline/controlflowanalysis/test_readability_based_refinement.py)

</details>



The core of the `dewolf` decompiler revolves around the `DecompilerTask`, a container that holds the state of a single function's decompilation, and the `DecompilerPipeline`, the execution engine that orchestrates transformations from a Control Flow Graph (CFG) to an Abstract Syntax Tree (AST) and finally to C code.

## The DecompilerTask

The `DecompilerTask` represents a single unit of work for the pipeline. It is initialized by a frontend (e.g., Binary Ninja) and contains the evolving intermediate representations of the function.

### Key Components
*   **`cfg`**: The `ControlFlowGraph` currently being processed. It is initially populated by the frontend [decompiler/task.py:25-25]().
*   **`ast`**: The `AbstractSyntaxTree` generated during the restructuring phase. Once this is set, the pipeline shifts from CFG-based stages to AST-based stages [decompiler/task.py:26-26]().
*   **`options`**: A container for configuration settings that influence stage behavior (e.g., timeouts, thresholds) [decompiler/task.py:24-24]().
*   **`complex_types`**: A `ComplexTypeMap` storing structures, unions, and enums discovered or used within the function [decompiler/task.py:30-30]().
*   **`function_parameters`**: A list of `Variable` objects representing the function's arguments [decompiler/task.py:28-28]().

### Failure Handling
A task can be marked as failed using the `fail()` method. This records the `failure_origin` (the name of the stage that crashed) and stops subsequent pipeline execution for that task [decompiler/task.py:44-50]().

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `name` | `str` | The function name. |
| `function_identifier` | `object` | Frontend-specific ID (e.g., address or BN function object). |
| `failed` | `bool` | Property indicating if decompilation was aborted. |
| `syntax_tree` | `AbstractSyntaxTree` | Alias for `ast` for backward compatibility. |

**Sources:** [decompiler/task.py:18-64]()

---

## DecompilerPipeline Execution Engine

The `DecompilerPipeline` manages a sequence of `PipelineStage` instances. It ensures that dependencies between stages are satisfied and handles the transition between different IR representations.

### Pipeline Stages Organization
The pipeline is divided into four logical segments:

1.  **`PREPROCESSING_STAGES`**: Fixed stages that clean up the initial CFG (e.g., removing stack canaries, handling Go prologues, resolving register pairs) [decompiler/pipeline/pipeline.py:31-42]().
2.  **`CFG_STAGES`**: Dataflow and control flow optimizations performed on the graph, such as expression propagation and dead code elimination [decompiler/pipeline/default.py:26-45]().
3.  **`POSTPROCESSING_STAGES`**: Critical structural transitions, specifically `OutOfSsaTranslation` and `PatternIndependentRestructuring` [decompiler/pipeline/pipeline.py:44-44]().
4.  **`AST_STAGES`**: Refinements performed on the AST to improve readability, such as loop recovery and variable renaming [decompiler/pipeline/default.py:47-47]().

### Execution Flow and Validation
Before execution, the pipeline calls `validate()` to check if all `stage.dependencies` are present in the current execution order [decompiler/pipeline/pipeline.py:79-86](). During the `run()` loop, each stage's `run(task)` method is called. If a stage raises an exception, the task is marked as failed [decompiler/pipeline/pipeline.py:107-118]().

### Data Flow Diagram: Task through Pipeline
This diagram illustrates how the `DecompilerTask` is transformed by the `DecompilerPipeline` components.

```mermaid
graph TD
    subgraph "Frontend Space"
        A["BinaryninjaFrontend.lift()"] --> B["DecompilerTask"]
    end

    subgraph "DecompilerPipeline.run()"
        B --> PRE["PREPROCESSING_STAGES"]
        PRE --> CFG["CFG_STAGES (Optimizations)"]
        CFG --> SSA["OutOfSsaTranslation"]
        SSA --> PIR["PatternIndependentRestructuring"]
        PIR --> AST["AST_STAGES (Readability)"]
    end

    subgraph "Backend Space"
        AST --> CG["CodeGenerator.generate()"]
        CG --> Final["C Source Code"]
    end

    style B stroke-width:2px
    style AST stroke-width:2px
```
**Sources:** [decompiler/pipeline/pipeline.py:88-125](), [decompiler/frontend/binaryninja/frontend.py:59-86](), [decompiler/backend/codegenerator.py:28-38]()

---

## Debugging and Validation Features

The pipeline includes several mechanisms for developer introspection and IR integrity:

### Debug Mode
If `pipeline.debug` is enabled in the options, exceptions in pipeline stages are re-raised immediately instead of just marking the task as failed, allowing for easier traceback analysis [decompiler/pipeline/pipeline.py:116-117]().

### Dataflow Duplicate Detection
To prevent memory corruption or logic errors where the same `DataflowObject` instance exists in multiple places in the IR, the pipeline can perform duplicate detection if `pipeline.validate_no_dataflow_dup` is set [decompiler/pipeline/pipeline.py:97-97]().
*   **`_assert_no_dataflow_duplicates`**: Iterates through all instructions and their subexpressions, using a set of Python object IDs to ensure every object is unique [decompiler/pipeline/pipeline.py:150-159]().

### Visual Inspection
The pipeline can output the state of the CFG or AST after specific stages using `_show_stage`. This supports ASCII output to the console or rendering as a FlowGraph tab in Binary Ninja [decompiler/pipeline/pipeline.py:127-139]().

---

## Readability and Refinement Logic

The `AST_STAGES` focus on transforming the structured but often "raw" AST into idiomatic C.

### ReadabilityBasedRefinement
This stage includes the `WhileLoopReplacer`, which attempts to convert `WhileLoopNode` structures into `ForLoopNode` structures [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:47-57](). It analyzes:
*   **Continuation**: Finding the instruction that modifies the loop variable (e.g., `i++`) [decompiler/pipeline/controlflowanalysis/loop_utility_methods.py:113-115]().
*   **Initialization**: Finding where the loop variable was first defined [decompiler/pipeline/controlflowanalysis/loop_utility_methods.py:146-152]().
*   **Complexity**: Checking if the condition or modification exceeds user-defined thresholds (e.g., `max_condition_complexity_for_loop_recovery`) [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:68-73]().

### Loop Name Generation
The `LoopNameGenerator` stage renames generic variables to standard counters like `i`, `j`, `k` or `counter`, `counter1` [decompiler/pipeline/controlflowanalysis/loop_name_generator.py:108-115]().

### Code Entity Mapping
This diagram bridges the structural AST nodes to the specific logic classes that refine them.

```mermaid
graph LR
    subgraph "AST Node Entities"
        WN["WhileLoopNode"]
        FN["ForLoopNode"]
        CN["ConditionNode"]
    end

    subgraph "Refinement Logic Space"
        WLR["WhileLoopReplacer"]
        LNG["LoopNameGenerator"]
        WVR["WhileLoopVariableRenamer"]
        FVR["ForLoopVariableRenamer"]
    end

    WLR -- "transforms" --> WN
    WLR -- "creates" --> FN
    LNG --> WVR
    LNG --> FVR
    WVR -- "renames variables in" --> WN
    FVR -- "renames variables in" --> FN
```
**Sources:** [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:47-112](), [decompiler/pipeline/controlflowanalysis/loop_name_generator.py:17-124]()

---

## Configuration Summary
The behavior of the pipeline and its stages is governed by `default.json`. Key categories include:
*   **Code Elimination**: Thresholds for CSE and logic engine timeouts for dead path/loop elimination [decompiler/util/default.json:3-67]().
*   **SSA Translation**: Modes for out-of-SSA (e.g., `lift_minimal`, `sreedhar`) [decompiler/util/default.json:69-97]().
*   **Readability**: Toggles for removing stack canaries, Go prologues, and Rust string detection [decompiler/util/default.json:99-151]().

**Sources:** [decompiler/util/default.json:1-151]()

---

# Page: Pipeline Configuration (default.json and Options)

# Pipeline Configuration (default.json and Options)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py](decompiler/pipeline/controlflowanalysis/readability_based_refinement.py)
- [decompiler/util/bugfinder/bugfinder.py](decompiler/util/bugfinder/bugfinder.py)
- [decompiler/util/commandline.py](decompiler/util/commandline.py)
- [decompiler/util/default.json](decompiler/util/default.json)
- [decompiler/util/options.py](decompiler/util/options.py)
- [tests/frontend/test-lifting.py](tests/frontend/test-lifting.py)
- [tests/pipeline/controlflowanalysis/test_readability_based_refinement.py](tests/pipeline/controlflowanalysis/test_readability_based_refinement.py)

</details>



The dewolf decompiler utilizes a multi-layered configuration system to manage the complexity of its transformation stages. Configuration is centralized in the `Options` class, which aggregates settings from default schemas, user-defined JSON files, command-line arguments, and Binary Ninja's native settings environment.

## The Options System

The `Options` class `[decompiler/util/options.py:43-55]()` serves as the primary interface for all pipeline stages to query parameters. It supports various data types including strings, booleans, integers, and lists, providing type-safe getters like `getboolean` and `getint`.

### Configuration Sources and Priority
The system resolves configuration values in a specific order of precedence:
1.  **Binary Ninja Settings**: If running as a GUI plugin, values modified in the Binary Ninja "Settings" UI take precedence `[decompiler/util/options.py:120-121]()`.
2.  **CLI Arguments**: Explicit flags passed to the decompiler script (e.g., `--ssa-translation-mode`) `[decompiler/util/options.py:215-220]()`.
3.  **User Config**: A `config.json` file located in the project root `[decompiler/util/options.py:80-89]()`.
4.  **Defaults**: The schema defined in `default.json` `[decompiler/util/options.py:47-47]()`.

### Data Flow Diagram: Configuration Resolution

The following diagram illustrates how the `Options` class aggregates data from various entities into a unified state used by the `DecompilerTask`.

"Configuration Aggregation Flow"
```mermaid
graph TD
    subgraph "External Inputs"
        CLI["argparse.Namespace (CLI)"]
        BN_SET["Binary Ninja Settings"]
        USER_JSON["config.json"]
    end

    subgraph "Core System"
        DEF_JSON["default.json Schema"]
        OPT_CLASS["Options Class"]
        D_TASK["DecompilerTask"]
    end

    DEF_JSON -- "Load Defaults" --> OPT_CLASS
    USER_JSON -- "_load_user_config()" --> OPT_CLASS
    CLI -- "from_cli()" --> OPT_CLASS
    BN_SET -- "is_gui = True" --> OPT_CLASS
    
    OPT_CLASS -- "Passed to" --> D_TASK
    D_TASK -- "getboolean/getint" --> STAGES["PipelineStages"]
```
Sources: `[decompiler/util/options.py:43-112]()`, `[decompiler/util/commandline.py:57-60]()`.

## Schema Definition (default.json)

The `default.json` file defines the structure, descriptions, and default values for every configurable aspect of the decompiler. Each entry is mapped to a `dest` key used internally by the code.

### SSA Translation Modes
The `out-of-ssa-translation.mode` key `[decompiler/util/default.json:73-95]()` controls how SSA variables are renamed back to standard variables:
| Mode | Description |
| :--- | :--- |
| `simple` | Appends SSA labels directly to names. |
| `min` | Minimizes the total number of non-SSA variables before lifting phis. |
| `lift_minimal` | (Default) Lifts phis first, then renames for near-minimal variable count. |
| `conditional` | Renames based on variable dependencies. |
| `sreedhar` | Implements the Sreedhar et al. out-of-SSA algorithm. |

### Readability and Refinement Thresholds
Many stages use "complexity thresholds" to decide whether to apply a transformation. For example, the `WhileLoopReplacer` `[decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:47-57]()` uses:
*   `max_condition_complexity_for_loop_recovery`: Prevents creating `for` loops with overly complex conditions `[decompiler/util/default.json:3576-3576]()`.
*   `force_for_loops`: If true, ignores complexity and forces `while` to `for` conversions `[decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:114-115]()`.

### Logic Engine Settings
For stages requiring formal verification (like `DeadPathElimination`), dewolf uses logic engines (Z3 or delogic). These are governed by timeouts:
*   `dead-path-elimination.timeout_satisfiable`: Timeout in ms for path verification `[decompiler/util/default.json:7-15]()`.
*   `dead-loop-elimination.timeout_satisfiable`: Timeout in ms for loop termination verification `[decompiler/util/default.json:17-25]()`.

Sources: `[decompiler/util/default.json:1-96]()`, `[decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:59-73]()`.

## Implementation Details

### Binary Ninja Integration
When `Options.is_gui` is set to `True`, the decompiler registers its settings into the Binary Ninja environment `[decompiler/util/options.py:94-106]()`.

"Binary Ninja Settings Registration"
```mermaid
sequenceDiagram
    participant P as Plugin (BinaryninjaFrontend)
    participant O as Options Class
    participant BN as Binary Ninja API (Settings)

    P->>O: set is_gui = True
    O->>O: _register_gui_settings()
    loop For each option in default.json
        O->>BN: register_group("dewolf")
        O->>BN: register_setting("dewolf.<dest>", properties)
    end
    Note over O, BN: Settings now appear in BN Preferences
```
Sources: `[decompiler/util/options.py:69-75]()`, `[decompiler/util/options.py:94-106]()`.

### Command Line Integration
The `commandline.py` module uses `Options.register_defaults_in_argument_parser(parser)` `[decompiler/util/commandline.py:51-51]()` to dynamically generate CLI flags from the `default.json` schema. This ensures that any new option added to the JSON is automatically available as a command-line argument (e.g., `--ssa-translation-mode`).

### Use in Pipeline Stages
Stages receive the `Options` object via the `DecompilerTask`. For instance, `ReadabilityBasedRefinement` initializes its internal logic based on these values:

```python
# Example from readability_based_refinement.py
self._restructure_for_loops = options.getboolean("readability-based-refinement.restructure_for_loops", fallback=True)
self._condition_max_complexity = options.getint("readability-based-refinement.max_condition_complexity_for_loop_recovery", fallback=100)
```
Sources: `[decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:59-73]()`.

## Configuration Keys Summary

| Category | Key Prefix | Purpose |
| :--- | :--- | :--- |
| **Code Elimination** | `common-subexpression-elimination.*` | Thresholds for CSE and string elimination `[decompiler/util/default.json:27-65]()`. |
| **SSA** | `out-of-ssa-translation.*` | Renaming and phi-lifting strategies `[decompiler/util/default.json:73-95]()`. |
| **Readability** | `remove-stack-canary.*` | Toggle removal of compiler-inserted security checks `[decompiler/util/default.json:103-111]()`. |
| **Readability** | `readability-based-refinement.*` | Controls `for` loop recovery and complexity limits `[decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:61-73]()`. |
| **Logic** | `dead-path-elimination.*` | Z3 solver timeouts for path pruning `[decompiler/util/default.json:7-15]()`. |

Sources: `[decompiler/util/default.json:1-151]()`, `[decompiler/util/options.py:43-170]()`.

---

# Page: Frontend: Binary Ninja Lifting

# Frontend: Binary Ninja Lifting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/backend/codegenerator.py](decompiler/backend/codegenerator.py)
- [decompiler/frontend/binaryninja/frontend.py](decompiler/frontend/binaryninja/frontend.py)
- [decompiler/frontend/binaryninja/lifter.py](decompiler/frontend/binaryninja/lifter.py)
- [decompiler/frontend/binaryninja/parser.py](decompiler/frontend/binaryninja/parser.py)
- [decompiler/frontend/lifter.py](decompiler/frontend/lifter.py)
- [decompiler/pipeline/pipeline.py](decompiler/pipeline/pipeline.py)
- [decompiler/task.py](decompiler/task.py)
- [tests/frontend/test_parser.py](tests/frontend/test_parser.py)

</details>



The Binary Ninja frontend is the primary ingestion point for `dewolf`. It is responsible for interfacing with the Binary Ninja API, extracting Medium Level IL (MLIL) in SSA form, and transforming it into the internal Pseudo IR used by the decompiler pipeline. This process involves lifting architectural types, variables, constants, and control flow structures into a platform-independent representation.

## Overview of the Lifting Process

The lifting process is orchestrated by the `BinaryninjaFrontend`, which coordinates the interaction between the Binary Ninja `BinaryView` and the internal `DecompilerTask`.

1.  **Function Retrieval**: The frontend locates the target function within the `BinaryView` using a string name or hex address [[decompiler/frontend/binaryninja/frontend.py:113-139]()] [[decompiler/frontend/binaryninja/frontend.py:141-166]()].
2.  **Lifting & Parsing**: It initializes a `BinaryninjaLifter` to convert individual IL expressions and a `BinaryninjaParser` to reconstruct the Control Flow Graph (CFG) [[decompiler/frontend/binaryninja/frontend.py:71-81]()].
3.  **Metadata Extraction**: Function signatures, return types, and parameter locations are lifted and stored in the `DecompilerTask` [[decompiler/frontend/binaryninja/frontend.py:76-83]()].

### Frontend Component Interaction

The following diagram illustrates how the frontend components bridge the gap between Binary Ninja's internal representation and the `dewolf` IR.

**Frontend Data Flow**
```mermaid
graph TD
    subgraph "Binary Ninja Space"
        BV["binaryninja.BinaryView"]
        BN_FUNC["binaryninja.function.Function"]
        MLIL_SSA["MLIL SSA Form"]
    end

    subgraph "Dewolf Frontend"
        BN_FRONT["BinaryninjaFrontend"]
        BN_PARSER["BinaryninjaParser"]
        BN_LIFTER["BinaryninjaLifter"]
        HANDLERS["MLIL Handlers"]
    end

    subgraph "Dewolf IR Space"
        TASK["DecompilerTask"]
        CFG["ControlFlowGraph"]
        PSEUDO_IR["Pseudo IR (Expressions)"]
    end

    BV -->|resolves| BN_FUNC
    BN_FRONT -->|invokes| BN_PARSER
    BN_PARSER -->|iterates| MLIL_SSA
    BN_PARSER -->|calls| BN_LIFTER
    BN_LIFTER -->|dispatches to| HANDLERS
    HANDLERS -->|produces| PSEUDO_IR
    BN_PARSER -->|constructs| CFG
    CFG -->|stored in| TASK
    PSEUDO_IR -->|stored in| CFG
```
**Sources:**
- `BinaryninjaFrontend` definition: [[decompiler/frontend/binaryninja/frontend.py:21-39]()]
- `BinaryninjaParser` and `BinaryninjaLifter` instantiation: [[decompiler/frontend/binaryninja/frontend.py:167-175]()]
- `DecompilerTask` structure: [[decompiler/task.py:18-30]()]

## The Handler Registration Pattern

`dewolf` uses an observer-based pattern to lift MLIL instructions. The `BinaryninjaLifter` maintains a registry of handlers, where each handler is responsible for a specific subset of MLIL instruction types.

- **`ObserverLifter`**: A base class that dispatches MLIL expressions to registered callables based on their class type [[decompiler/frontend/lifter.py:24-32]()].
- **`Handler`**: A base class for specific implementation categories (e.g., `AssignmentHandler`, `TypeHandler`). Upon initialization, these handlers register their specific MLIL-to-IR mapping into the lifter's `HANDLERS` dictionary [[decompiler/frontend/lifter.py:44-52]()] [[decompiler/frontend/binaryninja/lifter.py:22-23]()].
- **Unknown Expressions**: If no handler is registered for a specific IL type, the lifter falls back to `lift_unknown`, which generates an `UnknownExpression` to prevent pipeline failure [[decompiler/frontend/binaryninja/lifter.py:38-44]()].

**Handler Registry Logic**
```mermaid
graph LR
    subgraph "Registry Mechanism"
        LIFTER["BinaryninjaLifter"]
        REG["HANDLERS Dict"]
    end

    subgraph "MLIL Handlers"
        TH["TypeHandler"]
        VH["VariableHandler"]
        AH["AssignmentHandler"]
        CH["ConstantHandler"]
    end

    TH -->|register| REG
    VH -->|register| REG
    AH -->|register| REG
    CH -->|register| REG

    MLIL_INST["MLIL Instruction"] --> LIFTER
    LIFTER -->|lookup| REG
    REG -->|dispatch| AH
    AH -->|return| IR_EXPR["Pseudo IR Expression"]
```
**Sources:**
- `BinaryninjaLifter` initialization and handler registration: [[decompiler/frontend/binaryninja/lifter.py:14-23]()]
- `ObserverLifter.lift` dispatch logic: [[decompiler/frontend/lifter.py:29-32]()]

## Sub-System Details

The lifting process is divided into three major functional areas, detailed in the following child pages:

### [Parser and Lifter: CFG Construction from MLIL](#3.1)
Details the `BinaryninjaParser`, which performs a two-pass construction of the `ControlFlowGraph`. It covers the resolution of control flow edges (True/False, Unconditional, and Indirect), switch table extraction using Binary Ninja's `LookupTableValue`, and tail-call recovery.
For details, see [Parser and Lifter: CFG Construction from MLIL](#3.1).

### [MLIL Handlers: Types, Variables, and Assignments](#3.2)
Focuses on the core data movement handlers. This includes the `TypeHandler` for lifting primitive and complex types, the `VariableHandler` for SSA variables and register pairs, and the `AssignmentHandler` for handling memory stores and variable sets.
For details, see [MLIL Handlers: Types, Variables, and Assignments](#3.2).

### [MLIL Handlers: Constants, Globals, Calls, and Control Flow](#3.3)
Covers the lifting of static data and execution flow. This includes `ConstantHandler` for literals, `GlobalHandler` for data variables and recursive struct resolution, and handlers for function calls and branch instructions.
For details, see [MLIL Handlers: Constants, Globals, Calls, and Control Flow](#3.3).

## Key Classes and Interfaces

| Class | Role |
| :--- | :--- |
| `BinaryninjaFrontend` | Entry point; manages Binary Ninja interaction and high-level lifting task orchestration [[decompiler/frontend/binaryninja/frontend.py:21]()] |
| `BinaryninjaParser` | Converts MLIL basic blocks and edges into a `ControlFlowGraph` [[decompiler/frontend/binaryninja/parser.py:26]()] |
| `BinaryninjaLifter` | Dispatches individual MLIL instructions to specific `Handler` implementations [[decompiler/frontend/binaryninja/lifter.py:14]()] |
| `DecompilerTask` | Data container holding the resulting `CFG`, `Type` information, and `ComplexTypeMap` [[decompiler/task.py:18]()] |

**Sources:**
- `BinaryninjaFrontend`: [[decompiler/frontend/binaryninja/frontend.py:21-166]()]
- `BinaryninjaParser`: [[decompiler/frontend/binaryninja/parser.py:26-150]()]
- `BinaryninjaLifter`: [[decompiler/frontend/binaryninja/lifter.py:14-54]()]
- `DecompilerTask`: [[decompiler/task.py:18-30]()]

---

# Page: Parser and Lifter: CFG Construction from MLIL

# Parser and Lifter: CFG Construction from MLIL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [Makefile](Makefile)
- [decompiler/frontend/binaryninja/lifter.py](decompiler/frontend/binaryninja/lifter.py)
- [decompiler/frontend/binaryninja/parser.py](decompiler/frontend/binaryninja/parser.py)
- [decompiler/frontend/binaryninja/rust_string_detection.py](decompiler/frontend/binaryninja/rust_string_detection.py)
- [decompiler/frontend/binaryninja/tagging.py](decompiler/frontend/binaryninja/tagging.py)
- [decompiler/frontend/lifter.py](decompiler/frontend/lifter.py)
- [decompiler/pipeline/preprocessing/__init__.py](decompiler/pipeline/preprocessing/__init__.py)
- [decompiler/pipeline/preprocessing/remove_go_prologue.py](decompiler/pipeline/preprocessing/remove_go_prologue.py)
- [decompiler/pipeline/preprocessing/remove_noreturn_boilerplate.py](decompiler/pipeline/preprocessing/remove_noreturn_boilerplate.py)
- [decompiler/pipeline/preprocessing/util.py](decompiler/pipeline/preprocessing/util.py)
- [tests/frontend/test_parser.py](tests/frontend/test_parser.py)

</details>



The frontend of `dewolf` translates Binary Ninja's Medium Level Intermediate Language (MLIL) in SSA form into a high-level Control Flow Graph (CFG) populated with internal Pseudo-IR expressions. This process is orchestrated by the `BinaryninjaParser`, which utilizes a `BinaryninjaLifter` to transform individual MLIL instructions into `DataflowObject` instances.

## CFG Construction Overview

The `BinaryninjaParser` performs a two-pass construction of the `ControlFlowGraph` [decompiler/frontend/binaryninja/parser.py:44-55]().

1.  **Instruction Lifting Pass**: Iterates through all MLIL SSA basic blocks, lifting each instruction into the internal IR and creating corresponding `BasicBlock` nodes [decompiler/frontend/binaryninja/parser.py:48-50]().
2.  **Edge Resolution Pass**: Iterates through the blocks again to resolve and create edges between the internal `BasicBlock` nodes based on MLIL branch types [decompiler/frontend/binaryninja/parser.py:51-52]().

### Parser Data Flow

The following diagram illustrates the transformation from Binary Ninja's MLIL entities to the internal CFG structure.

**CFG Construction Data Flow**
```mermaid
graph TD
    subgraph "Binary Ninja Space"
        BN_Func["binaryninja.Function"]
        BN_MLIL["MLIL SSA Form"]
        BN_BB["MediumLevelILBasicBlock"]
        BN_Edge["BasicBlockEdge"]
    end

    subgraph "Code Entity: BinaryninjaParser"
        P_Parse["parse()"]
        P_Lift["_lift_instructions()"]
        P_Edges["_add_basic_block_edges()"]
    end

    subgraph "Internal IR Space"
        IR_CFG["ControlFlowGraph"]
        IR_BB["BasicBlock"]
        IR_Instr["Instruction"]
        IR_Edge["Edge (TrueCase, FalseCase, etc.)"]
    end

    BN_Func --> P_Parse
    P_Parse --> BN_MLIL
    BN_MLIL --> BN_BB
    BN_BB --> P_Lift
    P_Lift --> IR_Instr
    IR_Instr --> IR_BB
    IR_BB --> IR_CFG
    
    BN_BB --> BN_Edge
    BN_Edge --> P_Edges
    P_Edges --> IR_Edge
    IR_Edge --> IR_CFG
```
Sources: [decompiler/frontend/binaryninja/parser.py:26-55](), [decompiler/frontend/binaryninja/parser.py:145-149]()

## Lifting Mechanism

The `BinaryninjaLifter` inherits from `ObserverLifter` and implements a handler-based registry for MLIL instruction types [decompiler/frontend/binaryninja/lifter.py:14-23]().

### Handler Registry and Dispatch
The lifter populates its `HANDLERS` dictionary by instantiating various `Handler` classes (e.g., `AssignmentHandler`, `CallHandler`) which register themselves during initialization [decompiler/frontend/binaryninja/lifter.py:22-23](). 
- **Dispatch**: When `lift()` is called, it retrieves the handler corresponding to the MLIL instruction class [decompiler/frontend/binaryninja/lifter.py:32]().
- **Fallback**: If no specific handler exists, `lift_unknown` is called, returning an `UnknownExpression` to preserve the instruction's string representation for debugging [decompiler/frontend/binaryninja/lifter.py:38-44]().

### Tag Lifting
During lifting, `BinaryninjaLifter` also captures metadata from the Binary Ninja `BinaryView` via `lift_tags` [decompiler/frontend/binaryninja/lifter.py:46-53](). This includes "compiler idiom" tags generated by the `CompilerIdiomsTagging` utility [decompiler/frontend/binaryninja/tagging.py:10-21]().

**Lifter Component Architecture**
```mermaid
graph LR
    subgraph "ObserverLifter Base"
        OL_Handlers["HANDLERS Dict"]
        OL_Lift["lift()"]
    end

    subgraph "BinaryninjaLifter"
        BNL_Init["__init__"]
        BNL_Unknown["lift_unknown()"]
        BNL_Tags["lift_tags()"]
    end

    subgraph "MLIL Handlers"
        H_Type["TypeHandler"]
        H_Var["VariableHandler"]
        H_Assign["AssignmentHandler"]
    end

    BNL_Init --> H_Type
    BNL_Init --> H_Var
    BNL_Init --> H_Assign
    H_Type -- "register()" --> OL_Handlers
    OL_Lift -- "lookup" --> OL_Handlers
    OL_Lift -- "fallback" --> BNL_Unknown
    OL_Lift --> BNL_Tags
```
Sources: [decompiler/frontend/lifter.py:24-32](), [decompiler/frontend/binaryninja/lifter.py:14-36]()

## Edge Resolution and Special Cases

The `BinaryninjaParser` maps MLIL `BranchType` to internal edge classes [decompiler/frontend/binaryninja/parser.py:29-34]():
- `UnconditionalBranch` → `UnconditionalEdge`
- `FalseBranch` → `FalseCase`
- `TrueBranch` → `TrueCase`
- `IndirectBranch` → `IndirectEdge`

### Switch Table Extraction
For indirect jumps, the parser attempts to extract switch case information. It uses Binary Ninja's `LookupTableValue` [decompiler/frontend/binaryninja/parser.py:132]().
- **`_get_lookup_table`**: Inspects the `possible_values` of the jump destination. If a lookup table is found, it maps target addresses to lists of `Constant` case values [decompiler/frontend/binaryninja/parser.py:125-139]().
- **Tailcall Recovery**: If a tailcall has destroyed the direct edge mapping, `_recover_switch_edge_cases` attempts to find the target address by inspecting `MediumLevelILTailcallSsa` instructions within the target block [decompiler/frontend/binaryninja/parser.py:62-78]().

### Control Flow Normalization
- **Unconditional Jumps**: The parser detects blocks ending in `MediumLevelILJumpTo` a constant address. If there is only one outgoing edge, it converts the jump to a simple `UnconditionalEdge` and removes the jump instruction from the block to simplify the IR [decompiler/frontend/binaryninja/parser.py:81-85](), [decompiler/frontend/binaryninja/parser.py:105-117]().
- **Undetermined Jumps**: Blocks ending in a jump with no resolved edges are flagged via `_has_undetermined_jump` [decompiler/frontend/binaryninja/parser.py:141-143]().

## Preprocessing Integration

Before the CFG is passed to the decompiler pipeline, several frontend-specific detections can occur:
- **Rust String Detection**: Identifies Rust-specific string slices and assigns types before lifting [decompiler/frontend/binaryninja/rust_string_detection.py:8-16]().
- **Compiler Idioms**: The `CompilerIdiomsTagging` class matches known assembly patterns and tags them in the `BinaryView`, which are later lifted as instruction tags [decompiler/frontend/binaryninja/tagging.py:10-25]().

Sources:
- `decompiler/frontend/binaryninja/parser.py:26-150`
- `decompiler/frontend/binaryninja/lifter.py:14-54`
- `decompiler/frontend/lifter.py:9-52`
- `decompiler/frontend/binaryninja/tagging.py:10-55`
- `decompiler/frontend/binaryninja/rust_string_detection.py:8-36`

---

# Page: MLIL Handlers: Types, Variables, and Assignments

# MLIL Handlers: Types, Variables, and Assignments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/frontend/binaryninja/handlers/assignments.py](decompiler/frontend/binaryninja/handlers/assignments.py)
- [decompiler/frontend/binaryninja/handlers/binary.py](decompiler/frontend/binaryninja/handlers/binary.py)
- [decompiler/frontend/binaryninja/handlers/conditions.py](decompiler/frontend/binaryninja/handlers/conditions.py)
- [decompiler/frontend/binaryninja/handlers/phi.py](decompiler/frontend/binaryninja/handlers/phi.py)
- [decompiler/frontend/binaryninja/handlers/types.py](decompiler/frontend/binaryninja/handlers/types.py)
- [decompiler/frontend/binaryninja/handlers/variables.py](decompiler/frontend/binaryninja/handlers/variables.py)
- [tests/structures/pseudo/test_expressions.py](tests/structures/pseudo/test_expressions.py)

</details>



The MLIL Handlers are responsible for the translation of Binary Ninja's Medium Level Intermediate Language (MLIL) and SSA form into dewolf's internal Pseudo IR. This stage is critical for bridging the gap between binary-centric representations and high-level source-like structures. This page focuses on the lifting of data types, variable representations, and assignment logic.

## TypeHandler: Type Lifting and Resolution

The `TypeHandler` class [decompiler/frontend/binaryninja/handlers/types.py:30-31]() maps Binary Ninja's native type system to the dewolf `Pseudo IR` type hierarchy. It handles primitive types (integers, floats, voids), complex types (structs, unions, enums), and pointers.

### Type Mapping and Registration
The handler registers callbacks for specific Binary Ninja type classes:
| Binary Ninja Type | Handler Method | dewolf IR Type |
| :--- | :--- | :--- |
| `IntegerType` / `CharType` | `lift_integer` | `Integer` |
| `FloatType` | `lift_float` | `Float` |
| `ArrayType` | `lift_array` | `PseudoArrayType` |
| `PointerType` | `lift_pointer` | `Pointer` |
| `StructureType` | `lift_struct` | `Struct`, `Union_`, or `Class` |
| `NamedTypeReferenceType` | `lift_named_type_reference_type` | Resolved via `BinaryView` |

### Complex Type Resolution
For complex types like `StructureType` or `EnumerationType`, the handler uses a caching mechanism based on the hash of the Binary Ninja object [decompiler/frontend/binaryninja/handlers/types.py:98-101](). This prevents redundant lifting and handles potential name collisions.

**NamedTypeReference Resolution:**
When Binary Ninja uses a `NamedTypeReferenceType` (e.g., a `typedef` or a forward declaration), the `TypeHandler` attempts to retrieve the full definition from the `BinaryView` using `view.get_type_by_name(custom.name)` [decompiler/frontend/binaryninja/handlers/types.py:71-73]().

### Unique Name Provider
To ensure that generated C code is valid, the `_get_data_type_name` method ensures that anonymous types are assigned a name (e.g., `__anonymous_struct`) and that all names are unique within the decompilation context via the `UniqueNameProvider` [decompiler/frontend/binaryninja/handlers/types.py:122-138]().

**Sources:**
- [decompiler/frontend/binaryninja/handlers/types.py:30-149]()

---

## VariableHandler: SSA and Register Pairs

The `VariableHandler` [decompiler/frontend/binaryninja/handlers/variables.py:20-21]() converts MLIL variables and SSA variables into dewolf `Variable` objects.

### SSA Variable Lifting
In SSA form, variables are uniquely identified by their name and version. The `lift_variable_ssa` method extracts these components to create a `Variable` with an `ssa_label` [decompiler/frontend/binaryninja/handlers/variables.py:51-53]().

### Register Pairs (Split SSA)
Architectures often use pairs of registers to hold larger values (e.g., `edx:eax` for a 64-bit return value on x86). The `lift_register_pair` method handles `MediumLevelILVarSplitSsa` by creating a `RegisterPair` object, which combines the high and low parts and resizes the resulting type [decompiler/frontend/binaryninja/handlers/variables.py:67-73]().

### Aliased Variables
Variables that may be accessed via pointers or memory offsets are marked as `is_aliased`. This flag is crucial for later stages like `DeadCodeElimination` to avoid removing stores that might be accessed indirectly [decompiler/frontend/binaryninja/handlers/variables.py:55-57]().

### Data Flow: Variable Lifting
The following diagram illustrates how different Binary Ninja variable entities are unified into the dewolf `Variable` class.

**Title: Variable Lifting Data Flow**
```mermaid
graph TD
    subgraph "Binary Ninja Space"
        BN_Var["binaryninja.Variable"]
        BN_SSAVar["binaryninja.SSAVariable"]
        BN_Split["MediumLevelILVarSplitSsa"]
        BN_Param["FunctionParameter"]
    end

    subgraph "VariableHandler"
        L_Var["lift_variable()"]
        L_SSA["lift_variable_ssa()"]
        L_Pair["lift_register_pair()"]
        L_Func["lift_function_parameter()"]
    end

    subgraph "dewolf IR Space"
        DW_Var["decompiler.structures.pseudo.Variable"]
        DW_Pair["decompiler.structures.pseudo.RegisterPair"]
    end

    BN_Var --> L_Var
    BN_SSAVar --> L_SSA
    BN_Split --> L_Pair
    BN_Param --> L_Func

    L_Var --> DW_Var
    L_SSA --> DW_Var
    L_Func --> DW_Var
    L_Pair --> DW_Pair
```
**Sources:**
- [decompiler/frontend/binaryninja/handlers/variables.py:23-73]()
- [decompiler/structures/pseudo/expressions.py:24-84]()

---

## AssignmentHandler: Stores and Field Access

The `AssignmentHandler` [decompiler/frontend/binaryninja/handlers/assignments.py:26-27]() manages the lifting of `SetVar`, `Store`, and field-specific operations.

### Struct and Field Access
When an assignment targets a field (e.g., `MediumLevelILSetVarField`), the handler distinguishes between several cases:
1.  **Struct Member:** If the destination is a struct or class, it lifts the operation as a `MemberAccess` using the field offset to look up the member name [decompiler/frontend/binaryninja/handlers/assignments.py:71-80]().
2.  **Contraction:** If the offset is 0 and the size is smaller than the variable (e.g., writing to `al` within `eax`), it is lifted as a `contraction` (type cast) [decompiler/frontend/binaryninja/handlers/assignments.py:83-85]().
3.  **Bit Masking:** If the write targets an offset within a register (e.g., `ah`), the handler generates a bit-masking expression: `eax = (eax & mask) | (value << offset)` [decompiler/frontend/binaryninja/handlers/assignments.py:87-89]().

### Memory Stores
`MediumLevelILStore` operations are lifted to `Assignment` objects where the destination is either a `UnaryOperation` (representing a dereference) or a `GlobalVariable` [decompiler/frontend/binaryninja/handlers/assignments.py:130-135]().

### Assignment Logic Logic
The following diagram maps the MLIL instruction types to the handler logic that produces dewolf `Assignment` and `MemberAccess` objects.

**Title: Assignment and Field Lifting Logic**
```mermaid
graph TD
    subgraph "MLIL Instructions"
        SetVar["MediumLevelILSetVar"]
        SetField["MediumLevelILSetVarField"]
        Store["MediumLevelILStore"]
        VarField["MediumLevelILVarField"]
    end

    subgraph "AssignmentHandler Logic"
        L_Assign["lift_assignment()"]
        L_SetField["lift_set_field()"]
        L_Store["lift_store()"]
        L_GetField["lift_get_field()"]
        
        CheckStruct{"is Struct/Class?"}
        CheckOffset{"offset == 0?"}
    end

    subgraph "Pseudo IR Entities"
        DW_Assign["Assignment"]
        DW_MemAcc["MemberAccess"]
        DW_Cast["UnaryOperation (cast)"]
    end

    SetVar --> L_Assign
    SetField --> L_SetField
    Store --> L_Store
    VarField --> L_GetField

    L_SetField --> CheckStruct
    CheckStruct -- "Yes" --> DW_MemAcc
    CheckStruct -- "No" --> CheckOffset
    
    CheckOffset -- "Yes" --> DW_Cast
    CheckOffset -- "No" -- "Bit Masking" --> DW_Assign

    L_Assign --> DW_Assign
    L_Store --> DW_Assign
    L_GetField --> DW_MemAcc
```
**Sources:**
- [decompiler/frontend/binaryninja/handlers/assignments.py:29-112]()
- [decompiler/structures/pseudo/operations.py:23-23]() (MemberAccess definition)

---

## Specialized Handlers

### PhiHandler
The `PhiHandler` [decompiler/frontend/binaryninja/handlers/phi.py:10-11]() lifts SSA Phi functions. It also handles `MediumLevelILMemPhi`, which tracks versions of the entire memory state. dewolf stores these in a `MemPhi` class to facilitate the generation of individual Phi functions for aliased variables during the Out-of-SSA phase [decompiler/frontend/binaryninja/handlers/phi.py:26-36]().

### BinaryOperationHandler
Maps MLIL arithmetic and logic operations (Add, Sub, Mul, Div, Lsl, etc.) to `BinaryOperation` objects in the IR [decompiler/frontend/binaryninja/handlers/binary.py:10-45](). It specifically handles instructions with carry/borrow (like `Adc` or `Sbb`) by nesting binary operations [decompiler/frontend/binaryninja/handlers/binary.py:56-63]().

### ConditionHandler
Lifts comparison operations (Equal, NotEqual, GreaterThan, etc.) into `Condition` objects, which are specialized `BinaryOperation` types used for control flow decisions [decompiler/frontend/binaryninja/handlers/conditions.py:10-43]().

**Sources:**
- [decompiler/frontend/binaryninja/handlers/phi.py:1-37]()
- [decompiler/frontend/binaryninja/handlers/binary.py:1-64]()
- [decompiler/frontend/binaryninja/handlers/conditions.py:1-43]()

---

# Page: MLIL Handlers: Constants, Globals, Calls, and Control Flow

# MLIL Handlers: Constants, Globals, Calls, and Control Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/frontend/binaryninja/handlers/__init__.py](decompiler/frontend/binaryninja/handlers/__init__.py)
- [decompiler/frontend/binaryninja/handlers/calls.py](decompiler/frontend/binaryninja/handlers/calls.py)
- [decompiler/frontend/binaryninja/handlers/constants.py](decompiler/frontend/binaryninja/handlers/constants.py)
- [decompiler/frontend/binaryninja/handlers/controlflow.py](decompiler/frontend/binaryninja/handlers/controlflow.py)
- [decompiler/frontend/binaryninja/handlers/globals.py](decompiler/frontend/binaryninja/handlers/globals.py)
- [decompiler/frontend/binaryninja/handlers/symbols.py](decompiler/frontend/binaryninja/handlers/symbols.py)
- [decompiler/pipeline/preprocessing/coherence.py](decompiler/pipeline/preprocessing/coherence.py)
- [decompiler/util/serialization/bytes_serializer.py](decompiler/util/serialization/bytes_serializer.py)
- [tests/pipeline/dataflowanalysis/test_redundant_cast_elimination.py](tests/pipeline/dataflowanalysis/test_redundant_cast_elimination.py)
- [tests/pipeline/preprocessing/test-coherence.py](tests/pipeline/preprocessing/test-coherence.py)
- [tests/samples/src/systemtests/globals.c](tests/samples/src/systemtests/globals.c)
- [tests/test_sample_binaries.py](tests/test_sample_binaries.py)

</details>



This page details the specialized handlers within the `BinaryninjaLifter` responsible for translating Binary Ninja Medium Level IL (MLIL) instructions related to data access, function invocation, and execution flow into the internal Pseudo IR.

## ConstantHandler

The `ConstantHandler` manages the lifting of immediate values, literal integers, and pointers to external or internal data.

### Implementation Details
The handler registers several MLIL instruction types to specific lifting methods [decompiler/frontend/binaryninja/handlers/constants.py:24-36]():
*   **`MediumLevelILConst` / `MediumLevelILFloatConst`**: Handled by `lift_constant`. It converts MLIL constants into `Constant` IR objects. It includes checks for non-usable values like `inf` or `nan`, which are converted to `NotUseableConstant` [decompiler/frontend/binaryninja/handlers/constants.py:38-44]().
*   **`MediumLevelILConstData`**: Lifted as a `NotUseableConstant` representing register strings or raw data blobs [decompiler/frontend/binaryninja/handlers/constants.py:51-53]().
*   **`MediumLevelILConstPtr` / `MediumLevelILExternPtr` / `MediumLevelILImport`**: Handled by `lift_constant_pointer`.

### Constant Pointer Resolution
`lift_constant_pointer` attempts to resolve a memory address to a high-level entity [decompiler/frontend/binaryninja/handlers/constants.py:55-89]():
1.  **Data Variables**: If a `DataVariable` exists at the address, it delegates to the `GlobalHandler` [decompiler/frontend/binaryninja/handlers/constants.py:59-60]().
2.  **Symbols**: If a symbol exists (and is not a simple `DataSymbol`), it lifts it as a `FunctionSymbol` or `ImportedFunctionSymbol` [decompiler/frontend/binaryninja/handlers/constants.py:62-69]().
3.  **Functions**: If the address corresponds to a function start, it resolves the function's symbol and properties like `can_return` [decompiler/frontend/binaryninja/handlers/constants.py:71-74]().
4.  **Fallback**: If no metadata exists, it creates a `void` `DataVariable` and lifts it as a global [decompiler/frontend/binaryninja/handlers/constants.py:77]().

Sources: [decompiler/frontend/binaryninja/handlers/constants.py:1-90]()

## GlobalHandler

The `GlobalHandler` is responsible for lifting `DataVariable` objects into `GlobalVariable` IR expressions. It handles complex data structures, strings, and cross-references.

### Recursive Type Lifting
The handler uses a dispatch table `_lift_datavariable_by_type` to handle different Binary Ninja types [decompiler/frontend/binaryninja/handlers/globals.py:90-101]():

| Type Category | Method | Logic |
| :--- | :--- | :--- |
| Basic Types | `_lift_basic_type` | Lifts `int`, `float`, `char`, `bool` using their raw values. |
| Void | `_lift_void_type` | Lifts as `void*` with escaped raw bytes [decompiler/frontend/binaryninja/handlers/globals.py:49-53](). |
| Arrays | `_lift_array_type` | Handles strings and fixed-size buffers. |
| Pointers | `_lift_pointer_type` | Recursively resolves the pointed-to address. |
| Structures | `_lift_structure_type` | Recursively lifts members and handles cycle detection. |

### Cycle Detection and Caching
To prevent infinite recursion during struct or pointer resolution (e.g., a linked list node pointing to itself), the handler maintains `self._lifted_globals` [decompiler/frontend/binaryninja/handlers/globals.py:102-104]().
*   **Cache Key**: A tuple of `(address, type)` is used to distinguish a structure from its first member at the same address [decompiler/frontend/binaryninja/handlers/globals.py:164]().
*   **Section Check**: The `addr_in_section` utility ensures the address is within a valid binary segment; otherwise, it is treated as a numeric constant [decompiler/frontend/binaryninja/handlers/globals.py:160-161]().

### Global Variable Construction
The `_build_global_variable` method generates unique names and determines if a variable is `is_constant` based on whether it resides in a Read-Only section (via `addr_in_ro_section`) [decompiler/frontend/binaryninja/handlers/globals.py:129-144]().

Sources: [decompiler/frontend/binaryninja/handlers/globals.py:1-170]()

## CallHandler

The `CallHandler` translates MLIL call sites into IR `Call` expressions wrapped in `Assignment` instructions.

### Call Types
It handles standard calls, syscalls, and intrinsics [decompiler/frontend/binaryninja/handlers/calls.py:14-33]():
*   **Standard Calls**: Lifts destination and parameters. It extracts parameter names from the destination's function type for better readability [decompiler/frontend/binaryninja/handlers/calls.py:35-46]().
*   **Syscalls**: Uses a specialized `ImportedFunctionSymbol` named "Syscall" and attempts to resolve the syscall name (e.g., `sys_open`) from the MLIL string representation [decompiler/frontend/binaryninja/handlers/calls.py:48-59]().
*   **Intrinsics**: Lifts architecture-specific operations (e.g., SIMD instructions) as `IntrinsicSymbol` [decompiler/frontend/binaryninja/handlers/calls.py:61-73]().

### Tail Calls
Tail calls are identified by checking if the MLIL instruction is an instance of `Tailcall`. The resulting IR `Call` is marked with `is_tailcall` in its metadata [decompiler/frontend/binaryninja/handlers/calls.py:44]().

Sources: [decompiler/frontend/binaryninja/handlers/calls.py:1-90]()

## ControlFlowHandler

The `FlowHandler` (referred to as `FlowHandler` in code) processes instructions that terminate basic blocks.

### Control Flow Mapping

| MLIL Instruction | IR Counterpart | Class |
| :--- | :--- | :--- |
| `MediumLevelILIf` | `Branch` | `FlowHandler.lift_branch` |
| `MediumLevelILJumpTo` | `IndirectBranch` | `FlowHandler.lift_branch_indirect` |
| `MediumLevelILRet` | `Return` | `FlowHandler.lift_return` |

### Branch Lifting
`lift_branch` extracts the condition from the `if` instruction. If the condition is not already a `Condition` object (e.g., a simple variable check `if (x)`), it implicitly creates a "not equal to zero" comparison [decompiler/frontend/binaryninja/handlers/controlflow.py:24-29]().

Sources: [decompiler/frontend/binaryninja/handlers/controlflow.py:1-38]()

## SymbolHandler

The `SymbolHandler` maps Binary Ninja `CoreSymbol` types to Pseudo IR symbol classes.

### Symbol Mapping Logic
The handler maintains a `SYMBOL_MAP` to select the appropriate IR class [decompiler/frontend/binaryninja/handlers/symbols.py:21-34]():
*   `FunctionSymbol`: Standard internal functions.
*   `ImportedFunctionSymbol`: Symbols from the IAT/GOT or external libraries.
*   `Symbol`: Generic data symbols.

It includes a `_purge_symbol_name` utility to clean invalid characters (spaces, quotes) and truncate excessively long PDB names (over 64 chars) to prevent code generation issues [decompiler/frontend/binaryninja/handlers/symbols.py:56-67]().

Sources: [decompiler/frontend/binaryninja/handlers/symbols.py:1-68]()

## Data Flow: From MLIL to Pseudo IR

The following diagram illustrates how the handlers interact during the lifting of a complex instruction involving globals and calls.

### Diagram: Call and Global Resolution Flow
Title: Call and Global Resolution Flow
```mermaid
graph TD
    subgraph "Binary Ninja MLIL Space"
        MLIL_CALL["MediumLevelILCall"]
        MLIL_CONST_PTR["MediumLevelILConstPtr"]
        MLIL_DV["DataVariable (at 0x4020)"]
    end

    subgraph "Frontend Handlers"
        CH["CallHandler.lift_call"]
        CONST_H["ConstantHandler.lift_constant_pointer"]
        GH["GlobalHandler.lift_global_variable"]
    end

    subgraph "Pseudo IR Space"
        IR_ASSIGN["Assignment"]
        IR_CALL["Call"]
        IR_GVAR["GlobalVariable"]
    end

    MLIL_CALL --> CH
    CH --> IR_ASSIGN
    IR_ASSIGN --> IR_CALL
    
    MLIL_CALL -- "dest" --> MLIL_CONST_PTR
    MLIL_CONST_PTR --> CONST_H
    CONST_H -- "get_data_var_at" --> MLIL_DV
    
    CONST_H -- "delegate" --> GH
    MLIL_DV --> GH
    GH --> IR_GVAR
    
    IR_GVAR -- "dest expression" --> IR_CALL
```
Sources: [decompiler/frontend/binaryninja/handlers/calls.py:35-46](), [decompiler/frontend/binaryninja/handlers/constants.py:55-60](), [decompiler/frontend/binaryninja/handlers/globals.py:146-154]()

### Diagram: Global Type Dispatching
Title: Global Type Dispatching Logic
```mermaid
graph TD
    subgraph "Input: DataVariable"
        DV["DataVariable"]
        DV_TYPE["DV.type"]
    end

    subgraph "GlobalHandler Dispatch"
        GH_LIFT["lift_global_variable"]
        TABLE["_lift_datavariable_by_type"]
    end

    subgraph "Specialized Lifters"
        L_BASIC["_lift_basic_type"]
        L_STRUCT["_lift_structure_type"]
        L_PTR["_lift_pointer_type"]
    end

    DV --> GH_LIFT
    GH_LIFT -- "lookup" --> DV_TYPE
    DV_TYPE --> TABLE
    TABLE -- "StructureType" --> L_STRUCT
    TABLE -- "IntegerType" --> L_BASIC
    TABLE -- "PointerType" --> L_PTR

    L_STRUCT -- "recursive member lift" --> GH_LIFT
    L_PTR -- "recursive value lift" --> GH_LIFT
```
Sources: [decompiler/frontend/binaryninja/handlers/globals.py:82-101](), [decompiler/frontend/binaryninja/handlers/globals.py:146-170]()

---

# Page: Intermediate Representation (Pseudo IR)

# Intermediate Representation (Pseudo IR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/structures/pseudo/__init__.py](decompiler/structures/pseudo/__init__.py)
- [decompiler/structures/pseudo/expressions.py](decompiler/structures/pseudo/expressions.py)
- [decompiler/structures/pseudo/operations.py](decompiler/structures/pseudo/operations.py)
- [decompiler/structures/visitors/ast_dataflowobjectvisitor.py](decompiler/structures/visitors/ast_dataflowobjectvisitor.py)
- [decompiler/structures/visitors/interfaces.py](decompiler/structures/visitors/interfaces.py)
- [decompiler/structures/visitors/substitute_visitor.py](decompiler/structures/visitors/substitute_visitor.py)

</details>



The Pseudo IR is the internal language used by `dewolf` to represent program logic throughout the decompilation pipeline. It is designed to be expressive enough to capture low-level semantics from the frontend while being high-level enough to facilitate control flow restructuring and C code generation.

The IR is primarily centered around the `DataflowObject` hierarchy, which encompasses both executable instructions and the expressions they contain.

### IR Class Hierarchy

The IR is organized into a formal hierarchy where `DataflowObject` serves as the root interface [decompiler/structures/pseudo/expressions.py:56-57]().

```mermaid
classDiagram
    class DataflowObject {
        <<abstract>>
        +complexity int
        +requirements List~Variable~
        +subexpressions() Iterator
        +accept(visitor)
    }
    class Expression {
        <<abstract>>
        +type Type
    }
    class Instruction {
        <<abstract>>
    }
    class Operation {
        <<abstract>>
        +operation OperationType
        +operands List~Expression~
    }

    DataflowObject <|-- Expression
    DataflowObject <|-- Instruction
    Expression <|-- Constant
    Expression <|-- Variable
    Expression <|-- Operation
    Operation <|-- UnaryOperation
    Operation <|-- BinaryOperation
    Operation <|-- Call
    Instruction <|-- Assignment
    Instruction <|-- Branch
    Instruction <|-- Return
    Instruction <|-- Phi
```

**Sources:** [decompiler/structures/pseudo/expressions.py:56-112](), [decompiler/structures/pseudo/operations.py:180-181](), [decompiler/structures/pseudo/instructions.py:27-28]()

---

### Expressions and Operations

Expressions are `DataflowObject`s that evaluate to a value and possess a `Type` [decompiler/structures/pseudo/expressions.py:111-130]().

*   **Terminals:** These include `Variable` (representing SSA labels or registers), `Constant` (numeric, string, or enum values), and `Symbol` (representing functions or intrinsics) [decompiler/structures/pseudo/expressions.py:165-422]().
*   **Operations:** Complex expressions composed of an `OperationType` and one or more operands. This includes `BinaryOperation` (e.g., addition, bitwise AND), `UnaryOperation` (e.g., negate, cast, member access), and `Call` (function invocations) [decompiler/structures/pseudo/operations.py:24-78]().
*   **Complexity:** Every IR object calculates a `complexity` score used by restructuring algorithms to determine if an expression should be simplified or inlined [decompiler/structures/pseudo/expressions.py:72-76]().

For details, see [Expressions and Operations](#4.1).

**Sources:** [decompiler/structures/pseudo/expressions.py:3-28](), [decompiler/structures/pseudo/operations.py:24-78]()

---

### Type System

The `dewolf` type system tracks the data types of all expressions. It supports primitive types, pointers, and complex user-defined types.

*   **Primitives:** `Integer`, `Float`, and `UnknownType` [decompiler/structures/pseudo/typing.py:34]().
*   **Derived Types:** `Pointer` (pointing to other types) and `ArrayType` [decompiler/structures/pseudo/typing.py:34]().
*   **Complex Types:** The `ComplexType` system handles `Struct`, `Union`, and `Enum` definitions. These are managed via a `ComplexTypeMap` that allows the decompiler to resolve field offsets to named members [decompiler/structures/pseudo/complextypes.py:1-10]().

For details, see [Type System](#4.2).

**Sources:** [decompiler/structures/pseudo/typing.py:34](), [decompiler/structures/pseudo/complextypes.py:1-10]()

---

### Visitor Infrastructure

Traversal and transformation of the IR are handled by a robust visitor pattern. This decouples the logic of the pipeline stages (like expression propagation or code generation) from the structure of the IR itself.

*   **DataflowObjectVisitorInterface:** The base interface for traversing expressions and instructions [decompiler/structures/visitors/interfaces.py:58-60]().
*   **AstDataflowObjectVisitor:** A specialized visitor that can traverse an entire `AbstractSyntaxTree`, finding all nested IR objects within code nodes and conditions [decompiler/structures/visitors/ast_dataflowobjectvisitor.py:23-25]().
*   **Substitution:** The `SubstituteVisitor` is a critical utility used throughout the optimization phases to replace variables with their definitions or to simplify expressions in-place [decompiler/structures/visitors/substitute_visitor.py:40-42]().

```mermaid
graph TD
    subgraph "Visitor Infrastructure"
        BaseIF["DataflowObjectVisitorInterface"]
        AstVisitor["AstDataflowObjectVisitor"]
        SubVisitor["SubstituteVisitor"]
        CodeGen["CExpressionGenerator"]
    end

    subgraph "Code Entities"
        DFO["DataflowObject (expressions.py)"]
        Instr["Instruction (instructions.py)"]
        Expr["Expression (expressions.py)"]
    end

    BaseIF -->|defines| visit_methods["visit_variable(), visit_assignment(), etc."]
    DFO -->|accepts| BaseIF
    AstVisitor --|> BaseIF
    SubVisitor --|> BaseIF
    CodeGen --|> BaseIF

    style BaseIF stroke-dasharray: 5 5
```

For details, see [Visitor Infrastructure and Substitution](#4.3).

**Sources:** [decompiler/structures/visitors/interfaces.py:58-144](), [decompiler/structures/visitors/ast_dataflowobjectvisitor.py:23-30](), [decompiler/structures/visitors/substitute_visitor.py:40-55]()

---

### IR Components Overview

| Component | Role | Primary Classes |
| :--- | :--- | :--- |
| **Terminals** | Leaf nodes of expression trees | `Variable`, `Constant`, `GlobalVariable` |
| **Operations** | Transformations of data | `BinaryOperation`, `UnaryOperation`, `Call` |
| **Instructions** | High-level operations with side effects | `Assignment`, `Branch`, `Return`, `Phi` |
| **Types** | Semantic meaning of data | `Integer`, `Pointer`, `Struct`, `Enum` |
| **Visitors** | Logic for analyzing/modifying IR | `SubstituteVisitor`, `CExpressionGenerator` |

**Sources:** [decompiler/structures/pseudo/__init__.py:1-35]()

---

# Page: Expressions and Operations

# Expressions and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/frontend/binaryninja/handlers/unary.py](decompiler/frontend/binaryninja/handlers/unary.py)
- [decompiler/pipeline/dataflowanalysis/expressionpropagationfunctioncall.py](decompiler/pipeline/dataflowanalysis/expressionpropagationfunctioncall.py)
- [decompiler/structures/pseudo/complextypes.py](decompiler/structures/pseudo/complextypes.py)
- [decompiler/structures/pseudo/expressions.py](decompiler/structures/pseudo/expressions.py)
- [decompiler/structures/pseudo/instructions.py](decompiler/structures/pseudo/instructions.py)
- [decompiler/structures/pseudo/operations.py](decompiler/structures/pseudo/operations.py)
- [tests/pipeline/dataflowanalysis/test_expression_propagation_function_call.py](tests/pipeline/dataflowanalysis/test_expression_propagation_function_call.py)
- [tests/structures/pseudo/test_complextypes.py](tests/structures/pseudo/test_complextypes.py)
- [tests/structures/pseudo/test_requirements.py](tests/structures/pseudo/test_requirements.py)

</details>



This page provides a technical deep dive into the internal Intermediate Representation (IR) used by dewolf. The IR is built upon a hierarchical structure of `DataflowObject` classes, categorized into expressions and operations that model the data flow and semantics of the decompiled binary.

## DataflowObject Hierarchy

The base of all IR elements is the `DataflowObject`. It defines the interface for objects relevant to data-flow analysis, including complexity scoring, variable requirement tracking, and visitor pattern support.

### Class Relationship Diagram

The following diagram illustrates the relationship between the core IR classes, bridging the gap between high-level IR concepts and the implementation in the `pseudo` module.

"Core IR Hierarchy"
```mermaid
classDiagram
    class DataflowObject {
        <<abstract>>
        +tags: Tuple[Tag]
        +complexity: int
        +requirements: List[Variable]
        +accept(visitor)
        +substitute(replacee, replacement)
    }

    class Expression {
        <<abstract>>
        +type: Type
    }

    class Instruction {
        <<abstract>>
        +definitions: List[Variable]
    }

    class Operation {
        <<abstract>>
        +operation: OperationType
        +operands: List[Expression]
    }

    DataflowObject <|-- Expression
    DataflowObject <|-- Instruction
    Expression <|-- Operation
    Expression <|-- Variable
    Expression <|-- Constant
    Operation <|-- UnaryOperation
    Operation <|-- BinaryOperation
    Operation <|-- Call
    Instruction <|-- Assignment
```
Sources: [decompiler/structures/pseudo/expressions.py:56-111](), [decompiler/structures/pseudo/operations.py:180-195](), [decompiler/structures/pseudo/instructions.py:22-38]()

## Expressions

Expressions represent values within the IR. Every expression must define its `type` and has a base complexity of 1 (for terminals like constants and variables).

### Variables and Symbols
*   **Variable**: Represents a storage location (register or stack). In SSA form, these are uniquely identified by their name and `ssa_label` [decompiler/structures/pseudo/expressions.py:273-301]().
    *   `is_aliased`: Indicates if the variable's address is taken, meaning it can be modified via memory operations [decompiler/structures/pseudo/expressions.py:328-331]().
    *   `unsubscript`: A property used during code generation to decide if the SSA subscript should be hidden [decompiler/structures/pseudo/expressions.py:341-344]().
*   **GlobalVariable**: A specialization of `Variable` that represents a memory location in a specific binary section [decompiler/structures/pseudo/expressions.py:440-455]().
*   **RegisterPair**: Used to model high/low register combinations (e.g., `edx:eax`) as a single entity [decompiler/structures/pseudo/expressions.py:488-500]().
*   **FunctionSymbol / IntrinsicSymbol**: Terminals representing function addresses or built-in compiler intrinsics [decompiler/structures/pseudo/expressions.py:535-570]().

### Constants
The `Constant` class holds literal values (integers, floats, strings, or bytes). It also supports a `pointee` attribute to model pointers to other constants, which is critical for resolving string literals and global data structures [decompiler/structures/pseudo/expressions.py:165-181]().

Sources: [decompiler/structures/pseudo/expressions.py:111-570]()

## Operations

Operations are expressions that transform or combine other expressions. They are defined by an `OperationType` and a list of `operands`.

### Operation Categories

| Category | Classes | Examples |
| :--- | :--- | :--- |
| **Unary** | `UnaryOperation` | `negate`, `bitwise_not`, `address`, `cast` |
| **Binary** | `BinaryOperation` | `plus`, `minus`, `multiply`, `logical_and`, `equal` |
| **Special** | `MemberAccess`, `ArrayInfo` | Struct field access, Array indexing |
| **Calls** | `Call` | Function invocations |

### MemberAccess and Contraction
*   **MemberAccess**: A specialized `UnaryOperation` that models struct or class field access using an `offset` and `member_name` [decompiler/structures/pseudo/operations.py:533-548]().
*   **Contraction**: A boolean flag on `UnaryOperation` (typically used with `cast`). It indicates that the operation is used on the left-hand side of an assignment to modify only a portion of a variable (e.g., `(uint16_t)var = val`) [decompiler/structures/pseudo/operations.py:444-450]().

### Call Operations
The `Call` class represents function calls. It tracks the target (a `Symbol` or `Expression`), the arguments, and the memory version (`writes_memory`) produced by the call to maintain SSA coherence for aliased variables [decompiler/structures/pseudo/operations.py:648-675]().

Sources: [decompiler/structures/pseudo/operations.py:24-79](), [decompiler/structures/pseudo/operations.py:444-675]()

## Complexity Scoring

Complexity is a heuristic used by pipeline stages (like `ExpressionPropagation`) to decide whether to collapse or expand expressions for better readability.

*   **Terminals**: `Variable` and `Constant` have a complexity of `1` [decompiler/structures/pseudo/expressions.py:118-120]().
*   **Operations**: The complexity is the sum of the complexities of all its operands [decompiler/structures/pseudo/operations.py:231-233]().
*   **Instructions**: For an `Assignment`, complexity is `destination.complexity + value.complexity` [decompiler/structures/pseudo/instructions.py:112-113]().

The pipeline uses thresholds (e.g., `maximum_assignment_complexity`) to prevent the generation of deeply nested, unreadable expressions [decompiler/pipeline/dataflowanalysis/expressionpropagationfunctioncall.py:218-221]().

Sources: [decompiler/structures/pseudo/expressions.py:73-76](), [decompiler/structures/pseudo/instructions.py:112-113]()

## Data Flow and Requirements

The IR tracks data dependencies through the `requirements_iter` property. This allows the decompiler to determine which variables must be defined before an instruction can execute.

"Variable Requirement Flow"
```mermaid
graph TD
    subgraph "Assignment: x = y + z"
        A[Assignment] --> D["Destination (x)"]
        A --> V["Value (y + z)"]
        V --> Op["BinaryOperation (+)"]
        Op --> O1["Operand 1 (y)"]
        Op --> O2["Operand 2 (z)"]
    end

    D -- "Is terminal Variable?" --> D_Yes[Exclude from requirements]
    O1 -- "Is terminal Variable?" --> O1_Yes[Add y to requirements]
    O2 -- "Is terminal Variable?" --> O2_Yes[Add z to requirements]
    
    A -- "requirements_iter" --> O1_Yes
    A -- "requirements_iter" --> O2_Yes
```

In an `Assignment`, the `destination` is generally not considered a requirement unless it involves a dereference (e.g., `*p = 5`, where `p` is a requirement) [decompiler/structures/pseudo/instructions.py:136-143]().

Sources: [decompiler/structures/pseudo/expressions.py:78-89](), [decompiler/structures/pseudo/instructions.py:136-146](), [tests/structures/pseudo/test_requirements.py:21-37]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/frontend/binaryninja/handlers/unary.py](decompiler/frontend/binaryninja/handlers/unary.py)
- [decompiler/structures/pseudo/complextypes.py](decompiler/structures/pseudo/complextypes.py)
- [decompiler/structures/pseudo/typing.py](decompiler/structures/pseudo/typing.py)
- [tests/structures/pseudo/test_complextypes.py](tests/structures/pseudo/test_complextypes.py)
- [tests/structures/pseudo/test_typing.py](tests/structures/pseudo/test_typing.py)

</details>



The `dewolf` type system provides a robust framework for representing and manipulating C-style types within the internal Pseudo IR. It bridges the gap between raw binary sizes and high-level semantic types like pointers, arrays, and complex structures.

## Type Hierarchy

All types in `dewolf` inherit from the `Type` base class [decompiler/structures/pseudo/typing.py:13-30](). This base class enforces a `size` attribute (in bits) and a string representation method used for code generation.

### Primitive Types

| Type Class | Description | C-style Representation |
| :--- | :--- | :--- |
| `Integer` | Represents signed/unsigned integers. | `int`, `unsigned short`, `uint32_t`, etc. |
| `Float` | IEEE 754 floating point numbers. | `float`, `double`, `long double`. |
| `Pointer` | A pointer to another `Type`. | `type *` |
| `ArrayType` | A contiguous collection of types. | `type [elements]` |
| `CustomType` | Non-basic types like `void` or `bool`. | `void`, `bool`. |
| `UnknownType`| Used primarily for testing/fallback. | `unknown type` |

**Implementation Details:**
- **Integer**: Supports arbitrary bit sizes. It includes factory methods like `int32_t()` or `uint64_t()` [decompiler/structures/pseudo/typing.py:74-110]().
- **Float**: Maps bit sizes to standard IEEE names (e.g., 32: "float", 64: "double") [decompiler/structures/pseudo/typing.py:128-142]().
- **Pointer**: Wraps a base type and stores the pointer size (default 32 or 64 depending on architecture) [decompiler/structures/pseudo/typing.py:151-166]().
- **ArrayType**: Stores both the base type and the element count. Its total size is calculated as `basetype.size * elements` [decompiler/structures/pseudo/typing.py:175-180]().

**Sources:**
- [decompiler/structures/pseudo/typing.py:12-224]()
- [tests/structures/pseudo/test_typing.py:9-35]()

---

## Complex Type System

Complex types represent aggregate data structures. They are managed through the `ComplexType` hierarchy [decompiler/structures/pseudo/complextypes.py:17-30]().

### Complex Type Classes

- **`Struct`**: Represents a C structure. Members are stored in a dictionary keyed by their byte offset [decompiler/structures/pseudo/complextypes.py:88-90]().
- **`Union`**: Represents a C union where all members share the same memory start. Members are stored in a list [decompiler/structures/pseudo/complextypes.py:98-100]().
- **`Enum`**: Represents an enumeration. Members are stored in a dictionary keyed by their integer value [decompiler/structures/pseudo/complextypes.py:130-132]().
- **`Class`**: Similar to `Struct`, but used to denote C++ class structures [decompiler/structures/pseudo/complextypes.py:93-94]().

### ComplexTypeMember
A `ComplexTypeMember` describes an individual field within a `Struct`, `Union`, or `Enum`. It contains the field's `name`, `offset`, and its associated `Type` [decompiler/structures/pseudo/complextypes.py:33-44]().

### Management Utilities

- **`ComplexTypeMap`**: A registry that stores complex types by name and ID to prevent redundant lifting and handle recursive type definitions (e.g., a struct containing a pointer to itself) [decompiler/structures/pseudo/complextypes.py:185-202]().
- **`UniqueNameProvider`**: Ensures that types with identical names (common in anonymous structs) are disambiguated by appending suffixes like `__2`, `__3` [decompiler/structures/pseudo/complextypes.py:161-183]().

**Sources:**
- [decompiler/structures/pseudo/complextypes.py:9-160]()
- [tests/structures/pseudo/test_complextypes.py:16-158]()

---

## Type Resolution and Parsing

The `TypeParser` utility converts C-style type strings into the internal `Type` hierarchy [decompiler/structures/pseudo/typing.py:227-247](). It utilizes a `KNOWN_TYPES` dictionary for quick lookup of primitives.

### Lifting from Binary Ninja
During the frontend stage, the `UnaryHandler` and `TypeHandler` translate Binary Ninja types into `dewolf` types. For example, `_lift_load_struct` resolves structure member names by querying the `ComplexType` definition using the instruction's offset [decompiler/frontend/binaryninja/handlers/unary.py:98-105]().

### Type Data Flow Diagram

The following diagram illustrates how raw binary information is transformed into the internal Type System.

**Type Transformation Flow**
```mermaid
graph TD
    subgraph "Binary Ninja Space"
        BN_Type["binaryninja.types.Type"]
        BN_MLIL["MLIL_LOAD_STRUCT"]
    end

    subgraph "dewolf Frontend (Lifting)"
        Lifter["BinaryninjaLifter"]
        UHandler["UnaryOperationHandler"]
    end

    subgraph "dewolf Type System"
        P_Type["decompiler.structures.pseudo.typing.Type"]
        C_Map["ComplexTypeMap"]
        S_Def["Struct / Class Definition"]
    end

    BN_Type -- "lifted via" --> P_Type
    BN_MLIL -- "offset query" --> UHandler
    UHandler -- "get_member_name_by_offset()" --> S_Def
    S_Def -- "lookup" --> C_Map
```
**Sources:**
- [decompiler/frontend/binaryninja/handlers/unary.py:98-106]()
- [decompiler/structures/pseudo/complextypes.py:185-202]()
- [decompiler/structures/pseudo/typing.py:227-247]()

---

## Type Operations

### Resizing
The `resize()` method allows the pipeline to adjust types during propagation or simplification (e.g., when a 32-bit integer is cast to 64-bit). For most types, this uses `dataclasses.replace` [decompiler/structures/pseudo/typing.py:23-25](). Pointers and Arrays require custom implementations to maintain consistency of their base types [decompiler/structures/pseudo/typing.py:156-160]().

### String Representation and Declarations
The type system is responsible for generating valid C syntax for variable declarations.
- **Primitives**: Use the `__str__` method to return standard C names [decompiler/structures/pseudo/typing.py:117-122]().
- **Complex Types**: Use the `declaration()` method to generate multi-line C structure/union/enum definitions, including all members [decompiler/structures/pseudo/complextypes.py:78-80]().

### Type Hierarchy Diagram

This diagram maps the class relationships within the `pseudo` typing module.

**Type Class Hierarchy**
```mermaid
classDiagram
    class Type {
        <<abstract>>
        +int size
        +resize(new_size)
        +is_boolean()
    }
    class Integer {
        +bool signed
        +char()
        +int32_t()
    }
    class Float {
        +float()
        +double()
    }
    class Pointer {
        +Type type
    }
    class ComplexType {
        +str name
        +declaration()
    }
    class _BaseStruct {
        +Dict members
        +add_member()
    }

    Type <|-- Integer
    Type <|-- Float
    Type <|-- Pointer
    Type <|-- ArrayType
    Type <|-- CustomType
    Type <|-- ComplexType
    ComplexType <|-- _BaseStruct
    _BaseStruct <|-- Struct
    _BaseStruct <|-- Class
    ComplexType <|-- Union
    ComplexType <|-- Enum
```

**Sources:**
- [decompiler/structures/pseudo/typing.py:12-195]()
- [decompiler/structures/pseudo/complextypes.py:17-150]()
- [tests/structures/pseudo/test_typing.py:54-60]()

---

# Page: Visitor Infrastructure and Substitution

# Visitor Infrastructure and Substitution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/structures/pseudo/__init__.py](decompiler/structures/pseudo/__init__.py)
- [decompiler/structures/visitors/ast_dataflowobjectvisitor.py](decompiler/structures/visitors/ast_dataflowobjectvisitor.py)
- [decompiler/structures/visitors/interfaces.py](decompiler/structures/visitors/interfaces.py)
- [decompiler/structures/visitors/substitute_visitor.py](decompiler/structures/visitors/substitute_visitor.py)
- [tests/structures/visitors/test_substitute_visitor.py](tests/structures/visitors/test_substitute_visitor.py)

</details>



The visitor infrastructure in `dewolf` provides a standardized mechanism for traversing and transforming the internal Intermediate Representation (IR). It separates the logic of dataflow analysis, code generation, and variable substitution from the underlying IR structures. This system is primarily built around the `DataflowObjectVisitorInterface` for expression-level traversal and the `AstDataflowObjectVisitor` for combined AST and dataflow traversal.

## Core Visitor Interfaces

The visitor pattern is implemented using two primary abstract base classes that define the contract for traversing different parts of the decompilation state.

### DataflowObjectVisitorInterface
Defined in `decompiler/structures/visitors/interfaces.py`, this interface specifies visit methods for every concrete subclass of `DataflowObject`, including `Expression`, `Operation`, and `Instruction` [decompiler/structures/visitors/interfaces.py:58-144]().

| Method Category | Key Methods | Purpose |
| :--- | :--- | :--- |
| **Expressions** | `visit_variable`, `visit_constant`, `visit_global_variable` | Leaf nodes in the dataflow tree. |
| **Operations** | `visit_unary_operation`, `visit_binary_operation`, `visit_call` | Recursive nodes containing sub-expressions. |
| **Instructions** | `visit_assignment`, `visit_phi`, `visit_return` | Top-level statements within a basic block or AST node. |

### ASTVisitorInterface
This interface focuses on the structural nodes of the Abstract Syntax Tree (AST), such as loops and conditionals [decompiler/structures/visitors/interfaces.py:14-55]().

### Visitor Dispatch Mechanism
The infrastructure uses a double-dispatch mechanism where each `DataflowObject` or `AbstractSyntaxTreeNode` implements an `accept()` method. This method calls the corresponding `visit_*` method on the visitor instance [decompiler/structures/visitors/interfaces.py:19,63]().

**Sources:**
- [decompiler/structures/visitors/interfaces.py:14-144]()
- [decompiler/structures/pseudo/__init__.py:3-32]()

---

## AstDataflowObjectVisitor

The `AstDataflowObjectVisitor` bridges the gap between the AST structure and the dataflow objects contained within it. It allows a single visitor to traverse the entire decompiled function by descending from AST nodes into the instructions they contain [decompiler/structures/visitors/ast_dataflowobjectvisitor.py:23-79]().

### Traversal Logic
1. **AST Level**: The visitor iterates through `ast.nodes` (e.g., `SeqNode`, `LoopNode`) [decompiler/structures/visitors/ast_dataflowobjectvisitor.py:28-29]().
2. **Instruction Level**: In `visit_code_node`, it iterates through all instructions within that block [decompiler/structures/visitors/ast_dataflowobjectvisitor.py:38-41]().
3. **Dataflow Level**: For each instruction, `visit_subexpressions` is called, which performs a breadth-first traversal of the expression tree using a queue (`unvisited_objects`) [decompiler/structures/visitors/ast_dataflowobjectvisitor.py:31-36]().

### AST to Code Entity Mapping

The following diagram illustrates how the `AstDataflowObjectVisitor` maps high-level AST constructs to the underlying IR instructions.

**Visitor Traversal Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (AST Structure)"
        A["AbstractSyntaxTree"] --> B["SeqNode"]
        B --> C["CodeNode"]
        B --> D["LoopNode"]
    end

    subgraph "Code Entity Space (Pseudo IR)"
        C -- "visit_code_node" --> E["Instruction (Assignment)"]
        D -- "visit_loop_node" --> F["ForLoopNode.modification"]
        E -- "visit_subexpressions" --> G["BinaryOperation"]
        G --> H["Variable"]
        G --> I["Constant"]
    end

    classDef interface fill:none,stroke-dasharray: 5 5;
    class A,B,C,D,E,F,G,H,I interface;
```

**Sources:**
- [decompiler/structures/visitors/ast_dataflowobjectvisitor.py:23-41]()
- [decompiler/structures/visitors/ast_dataflowobjectvisitor.py:65-70]()

---

## Substitution Infrastructure

Substitution is a critical operation for expression propagation, variable renaming, and out-of-SSA translation. The `SubstituteVisitor` provides a robust way to perform these updates in-place or via copying [decompiler/structures/visitors/substitute_visitor.py:40-55]().

### Mapping Strategies
The `SubstituteVisitor` supports different matching strategies via class methods:
*   **`identity(replacee, replacement)`**: Replaces objects only if they are the exact same instance (`is` comparison) [decompiler/structures/visitors/substitute_visitor.py:57-74]().
*   **`equality(replacee, replacement)`**: Replaces objects based on value equality (`==`). It automatically creates a `.copy()` of the replacement to avoid structural sharing issues [decompiler/structures/visitors/substitute_visitor.py:76-92]().

### Implementation Details
The visitor recursively visits all operands of an operation. If a sub-expression is replaced (the `visit` method returns a non-None value), the parent operation updates its internal operand list [decompiler/structures/visitors/substitute_visitor.py:125-131]().

Special care is taken for complex objects:
*   **`ArrayInfo`**: When substituting inside a `UnaryOperation` (like a dereference), the visitor also checks and updates the `ArrayInfo` metadata (base and index) [decompiler/structures/visitors/substitute_visitor.py:136-144]().
*   **`RegisterPair`**: Both `low` and `high` variables are visited and updated [decompiler/structures/visitors/substitute_visitor.py:116-123]().
*   **`Phi`**: Substitutions are applied to the `dest` variable and all source variables in the `values` mapping [decompiler/structures/visitors/substitute_visitor.py:195-207]().

**Substitution Data Flow**
```mermaid
graph LR
    subgraph "Substitution Logic"
        M["Mapper Function"] --> V["SubstituteVisitor"]
    end

    subgraph "IR Modification"
        V -- "visit_assignment" --> A["Assignment"]
        A -- "update _value" --> E["Expression"]
        V -- "visit_unary_operation" --> U["UnaryOperation"]
        U -- "update array_info" --> AI["ArrayInfo"]
    end
```

**Sources:**
- [decompiler/structures/visitors/substitute_visitor.py:40-207]()
- [tests/structures/visitors/test_substitute_visitor.py:30-138]()

---

## Usage in the Pipeline

The visitor infrastructure is used extensively throughout the `dewolf` pipeline for analysis and transformation:

1.  **Code Generation**: The `CodeVisitor` (and `CExpressionGenerator`) implements these interfaces to transform the IR into C source code strings.
2.  **Expression Propagation**: Uses visitors to find uses of variables and replace them with their definitions.
3.  **Simplification**: The rule-based simplification engine uses visitors to identify patterns (like `x + 0`) and substitute them with simplified forms.
4.  **Variable Renaming**: Used at the end of the pipeline to apply final names (Hungarian notation, etc.) to all `Variable` objects within the AST.

**Sources:**
- [decompiler/structures/visitors/ast_dataflowobjectvisitor.py:80-139]()
- [decompiler/structures/visitors/substitute_visitor.py:40-55]()

---

# Page: Control Flow Graph (CFG) Structures

# Control Flow Graph (CFG) Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/abnormal_loops.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/abnormal_loops.py)
- [decompiler/pipeline/dataflowanalysis/dead_loop_elimination.py](decompiler/pipeline/dataflowanalysis/dead_loop_elimination.py)
- [decompiler/structures/graphs/basicblock.py](decompiler/structures/graphs/basicblock.py)
- [decompiler/structures/graphs/cfg.py](decompiler/structures/graphs/cfg.py)
- [decompiler/structures/graphs/restructuring_graph/transition_cfg.py](decompiler/structures/graphs/restructuring_graph/transition_cfg.py)
- [tests/structures/graphs/test_basicblock.py](tests/structures/graphs/test_basicblock.py)
- [tests/structures/graphs/test_transition_cfg.py](tests/structures/graphs/test_transition_cfg.py)

</details>



The Control Flow Graph (CFG) layer is the primary structural representation used during the middle and late stages of the dewolf decompilation pipeline. It bridges the gap between the initial IR lifting and the final high-level Abstract Syntax Tree (AST). This layer manages the relationships between code blocks, tracks dataflow dependencies, and provides the infrastructure for both optimization and structural restructuring.

## Core Graph Hierarchy

The CFG system is built upon a layered inheritance model designed to provide both generic graph algorithms (via NetworkX) and domain-specific semantics for decompilation.

*   **`NxGraph`**: The base wrapper for a NetworkX `DiGraph`, providing basic node and edge management [decompiler/structures/graphs/classifiedgraph.py:20-22]().
*   **`ClassifiedGraph`**: Extends the base graph to support edge classification (e.g., back-edges, tree-edges) and dominator analysis, which are essential for loop detection and restructuring [decompiler/structures/graphs/classifiedgraph.py:22-24]().
*   **`ControlFlowGraph`**: The standard CFG used during the optimization phase. It contains `BasicBlock` nodes and `BasicBlockEdge` connections [decompiler/structures/graphs/cfg.py:25-35]().
*   **`TransitionCFG`**: A specialized graph used during the restructuring process. It wraps AST nodes within `TransitionBlock` objects to facilitate the transformation from a graph of instructions to a tree of control structures [decompiler/structures/graphs/restructuring_graph/transition_cfg.py:131-146]().

### Graph Entity Mapping

The following diagram associates the conceptual graph components with their specific implementation classes in the codebase.

```mermaid
graph TD
    subgraph "Code Entity Space"
        CFG["ControlFlowGraph (cfg.py)"]
        BB["BasicBlock (basicblock.py)"]
        BBE["BasicBlockEdge (branches.py)"]
        TCFG["TransitionCFG (transition_cfg.py)"]
        TB["TransitionBlock (transition_cfg.py)"]
    end

    subgraph "Natural Language Concepts"
        Function["Function Flow"]
        Block["Code Block"]
        Jump["Control Transfer"]
        Region["Structural Region"]
    end

    Function -.-> CFG
    Block -.-> BB
    Jump -.-> BBE
    Region -.-> TCFG
    TB -.-> Block
```
Sources: [decompiler/structures/graphs/cfg.py:25-35](), [decompiler/structures/graphs/basicblock.py:16-23](), [decompiler/structures/graphs/restructuring_graph/transition_cfg.py:131-146]().

## BasicBlock and Edges

A `BasicBlock` is a sequence of pseudo-IR instructions that execute atomically (no jumps into or out of the middle) [decompiler/structures/graphs/basicblock.py:16-30](). It maintains internal maps for variable definitions and usages to support fast dataflow queries [decompiler/structures/graphs/basicblock.py:33-37]().

Edges in the CFG are "rich" objects that carry semantic meaning about the branch type:
*   **`UnconditionalEdge`**: A simple fall-through or direct jump.
*   **`TrueCase` / `FalseCase`**: The two outcomes of a conditional `Branch` instruction.
*   **`SwitchCase`**: Represents one or more constant values targeting a specific block in a switch statement [decompiler/structures/graphs/branches.py:12-21]().
*   **`IndirectEdge`**: Used for computed jumps where the target is not a single static address.

For a deep dive into block internals and edge semantics, see **[BasicBlock, Edges, and Graph Interfaces](#5.1)**.

## Preprocessing and Optimization

Before the CFG can be restructured into C code, it undergoes a series of transformations. These are divided into two primary categories:

1.  **Preprocessing Stages**: These stages clean up compiler-specific idioms and prepare the IR for analysis. Examples include `RemoveStackCanary`, `RemoveGoPrologue`, and `MemPhiConversion` [decompiler/pipeline/pipeline.py:PREPROCESSING_STAGES]().
2.  **CFG Optimization Stages**: These stages perform standard compiler optimizations like `DeadCodeElimination`, `ExpressionPropagation`, and `TypePropagation` to improve the readability of the recovered logic [decompiler/pipeline/pipeline.py:CFG_STAGES]().

For details on the initial cleanup passes, see **[Preprocessing Pipeline Stages](#5.2)**.

## Transition to AST

The `TransitionCFG` serves as the bridge between the graph-based IR and the tree-based AST. It allows the decompiler to "collapse" regions of the graph into single nodes containing partial AST structures (like loops or if-statements) [decompiler/structures/graphs/restructuring_graph/transition_cfg.py:175-180]().

### Restructuring Flow

```mermaid
graph LR
    subgraph "Optimization Phase"
        CFG["ControlFlowGraph"]
        BB["BasicBlock"]
    end

    subgraph "Restructuring Phase"
        TCFG["TransitionCFG"]
        TB["TransitionBlock"]
        AST["AbstractSyntaxTree"]
    end

    CFG -- "generate()" --> TCFG
    BB -- "Lifts to" --> TB
    TCFG -- "collapse_region()" --> AST
```
Sources: [decompiler/structures/graphs/restructuring_graph/transition_cfg.py:149-162](), [decompiler/structures/graphs/restructuring_graph/transition_cfg.py:175-180]().

The restructuring process often involves handling "abnormal" control flow, such as loops with multiple entries or exits. The `AbnormalLoopRestructurer` manages these by introducing synthetic state variables and dispatcher blocks to normalize the graph into a structure that can be expressed in standard C [decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/abnormal_loops.py:13-16]().

---

### Related Pages
*   **[BasicBlock, Edges, and Graph Interfaces](#5.1)**: Detailed API reference for graph components.
*   **[Preprocessing Pipeline Stages](#5.2)**: Explanation of the initial IR cleanup passes.
*   **[CFG Analysis and Optimization Stages](#6)**: How the graph is optimized for readability.
*   **[Control Flow Restructuring (CFG → AST)](#8)**: The logic behind converting graphs into structured code.

---

# Page: BasicBlock, Edges, and Graph Interfaces

# BasicBlock, Edges, and Graph Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/abnormal_loops.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/abnormal_loops.py)
- [decompiler/pipeline/expressions/deadcomponentpruner.py](decompiler/pipeline/expressions/deadcomponentpruner.py)
- [decompiler/pipeline/expressions/edgepruner.py](decompiler/pipeline/expressions/edgepruner.py)
- [decompiler/pipeline/expressions/expressionfolding.py](decompiler/pipeline/expressions/expressionfolding.py)
- [decompiler/structures/graphs/basicblock.py](decompiler/structures/graphs/basicblock.py)
- [decompiler/structures/graphs/expressiongraph.py](decompiler/structures/graphs/expressiongraph.py)
- [decompiler/structures/graphs/nxgraph.py](decompiler/structures/graphs/nxgraph.py)
- [decompiler/structures/graphs/restructuring_graph/transition_cfg.py](decompiler/structures/graphs/restructuring_graph/transition_cfg.py)
- [decompiler/structures/logic/z3_implementations.py](decompiler/structures/logic/z3_implementations.py)
- [decompiler/structures/logic/z3_logic.py](decompiler/structures/logic/z3_logic.py)
- [tests/structures/graphs/test_basicblock.py](tests/structures/graphs/test_basicblock.py)
- [tests/structures/graphs/test_graph_interface.py](tests/structures/graphs/test_graph_interface.py)
- [tests/structures/graphs/test_transition_cfg.py](tests/structures/graphs/test_transition_cfg.py)

</details>



This page details the core graph structures used throughout the `dewolf` pipeline. It covers the hierarchy of graph classes, the semantics of control flow edges, and the `BasicBlock` container which bridges the gap between the graph topology and the Pseudo IR instructions.

## Graph Interface Hierarchy

`dewolf` uses a layered graph architecture built on top of the `networkx` library. This hierarchy provides a unified interface for graph traversal while allowing specialized graph types (CFG, AST Forest, Expression Graph) to implement specific logic.

### ClassifiedGraph and NxGraph
The base of the hierarchy is `NetworkXGraph`, which implements the `GraphInterface` [decompiler/structures/graphs/nxgraph.py:26-27](). It provides standard graph operations like `add_node`, `get_successors`, and various iterators (DFS, BFS, Post-order, Topological) [decompiler/structures/graphs/nxgraph.py:35-111]().

`ClassifiedGraph` extends this by adding the concept of **Edge Properties** (e.g., Back-edges, Tree-edges), which are essential for loop detection and restructuring [decompiler/structures/graphs/classifiedgraph.py:11-12]().

### TransitionCFG
The `TransitionCFG` is a specialized graph used during the restructuring phase (CFG to AST). It maps `BasicBlock` nodes to `TransitionBlock` nodes, where each node contains a pointer to an evolving `AbstractSyntaxTreeNode` [decompiler/structures/graphs/restructuring_graph/transition_cfg.py:18-29]().

### ExpressionGraph
The `ExpressionGraph` is a dependency graph where nodes are `Expression` or `Instruction` objects [decompiler/structures/graphs/expressiongraph.py:10-11](). Edges represent data flow:
*   An edge from an `Assignment` to its `value` expression.
*   An edge from a `Variable` definition to the `Instruction` that defines it [decompiler/structures/graphs/expressiongraph.py:23-29]().

This graph is used for optimizations like `EdgePruner` (Common Subexpression Elimination) [decompiler/pipeline/expressions/edgepruner.py:35-37]() and `GraphExpressionFolding` [decompiler/pipeline/expressions/expressionfolding.py:21-25]().

**Sources:** [decompiler/structures/graphs/nxgraph.py](), [decompiler/structures/graphs/restructuring_graph/transition_cfg.py](), [decompiler/structures/graphs/expressiongraph.py]().

## BasicBlock

A `BasicBlock` is a sequence of `Instruction` objects with a single entry point and one or more exit points. It serves as the primary node type in the `ControlFlowGraph`.

### Key Attributes and Functions
| Attribute / Method | Description |
| :--- | :--- |
| `address` | The entry memory address of the block [decompiler/structures/graphs/basicblock.py:97-99](). |
| `instructions` | A list of Pseudo IR instructions (Assignments, Phis, Branches) [decompiler/structures/graphs/basicblock.py:86-89](). |
| `definitions` | Returns a set of `Variable` objects defined within this block [decompiler/structures/graphs/basicblock.py:116-118](). |
| `dependencies` | Returns a set of `Variable` objects used in this block but defined elsewhere [decompiler/structures/graphs/basicblock.py:121-123](). |
| `condition` | Categorizes the block's exit as `direct`, `conditional`, or `indirect` [decompiler/structures/graphs/basicblock.py:107-114](). |

### Instruction Management
`BasicBlock` maintains internal maps (`_var_to_definitions` and `_var_to_usages`) to efficiently track data flow within the block [decompiler/structures/graphs/basicblock.py:36-37](). The method `add_instruction_where_possible` is used to insert instructions (like `Phi` nodes) at the correct topological location within the block's sequence [decompiler/structures/graphs/basicblock.py:139-153]().

**Sources:** [decompiler/structures/graphs/basicblock.py](), [tests/structures/graphs/test_basicblock.py]().

## Edge Types and Semantics

Edges in `dewolf` represent the flow of control and are often "tagged" with logic conditions.

### CFG Edge Types
In the `ControlFlowGraph`, edges inherit from `BasicBlockEdge` and represent different branching behaviors:
*   **UnconditionalEdge**: Standard sequential flow.
*   **TrueCase / FalseCase**: The two outcomes of a `Branch` instruction [tests/structures/graphs/test_transition_cfg.py:51]().
*   **SwitchCase**: Associated with a list of `Constant` values that trigger the branch [tests/structures/graphs/test_transition_cfg.py:83-85]().
*   **IndirectEdge**: Used for computed jumps.

### TransitionEdge and Logic Tags
In the `TransitionCFG`, every `TransitionEdge` carries a `tag` of type `LogicCondition` [decompiler/structures/graphs/restructuring_graph/transition_cfg.py:80-93](). This tag represents the symbolic condition required to traverse that edge. For example, a `TrueCase` edge from a block ending in `if (x == 1)` will be tagged with a symbolic representation of `x == 1`.

### Edge Properties
Edges are classified into categories to assist restructuring algorithms:
*   `EdgeProperty.non_loop`: Standard forward flow.
*   `EdgeProperty.back_edge`: Flowing from a node to one of its dominators, indicating a loop.
*   `EdgeProperty.retreating_edge`: A DFS back-edge that is not necessarily a natural loop back-edge.

**Sources:** [decompiler/structures/graphs/restructuring_graph/transition_cfg.py](), [tests/structures/graphs/test_transition_cfg.py](), [decompiler/structures/graphs/classifiedgraph.py]().

## Graph Data Structures Diagram

The following diagram illustrates the relationship between the high-level graph interfaces and the concrete implementations used in the pipeline.

**Entity Mapping: Graph Interfaces to Code Entities**
```mermaid
graph TD
    subgraph "Interface Space"
        GI["GraphInterface"]
        GNI["GraphNodeInterface"]
        GEI["GraphEdgeInterface"]
    end

    subgraph "Implementation Space (Code Entities)"
        NXG["NetworkXGraph (nxgraph.py)"]
        CG["ClassifiedGraph (classifiedgraph.py)"]
        BB["BasicBlock (basicblock.py)"]
        TB["TransitionBlock (transition_cfg.py)"]
        TE["TransitionEdge (transition_cfg.py)"]
        EG["ExpressionGraph (expressiongraph.py)"]
    end

    GI --> NXG
    NXG --> CG
    GNI --> BB
    GNI --> TB
    GEI --> TE
    NXG -- uses --> BB
    CG -- uses --> TB
    CG -- uses --> TE
    NXG <|-- EG
```
**Sources:** [decompiler/structures/graphs/interface.py](), [decompiler/structures/graphs/nxgraph.py](), [decompiler/structures/graphs/classifiedgraph.py](), [decompiler/structures/graphs/basicblock.py](), [decompiler/structures/graphs/restructuring_graph/transition_cfg.py]().

## Logic and Condition Integration

The `TransitionCFG` relies heavily on `Z3LogicCondition` to manage edge tags. This allows the restructuring engine to perform logical queries (e.g., "Does condition A imply condition B?") to recover complex control flow structures like nested switches or short-circuit logic.

### Z3 Implementation
The `Z3Implementation` class handles the conversion of Pseudo IR `Condition` objects into Z3 `BoolRef` expressions [decompiler/structures/logic/z3_implementations.py:34-46](). It provides utilities for:
*   **Simplification**: Reducing complex boolean expressions [decompiler/structures/logic/z3_implementations.py:173]().
*   **CNF/DNF Conversion**: Transforming logic into Normal Forms for restructuring [decompiler/structures/logic/z3_implementations.py:138-169]().
*   **Implication Checking**: Determining if one control flow path is a subset of another [decompiler/structures/logic/z3_implementations.py:134-136]().

**Sources:** [decompiler/structures/logic/z3_logic.py](), [decompiler/structures/logic/z3_implementations.py]().

## Restructuring Logic Flow

The following diagram shows how the graph structures evolve during the restructuring process.

**Process Flow: CFG to Structured AST**
```mermaid
graph LR
    subgraph "CFG Phase"
        CFG["ControlFlowGraph"]
        BB_NODE["BasicBlock"]
    end

    subgraph "Restructuring Phase"
        TCFG["TransitionCFG"]
        T_BLOCK["TransitionBlock"]
        TAG["LogicCondition (Z3)"]
    end

    subgraph "AST Phase"
        ASF["AbstractSyntaxForest"]
        AST_NODE["AbstractSyntaxTreeNode"]
    end

    CFG -- "TransitionCFG.generate()" --> TCFG
    BB_NODE -- "wrapped in" --> T_BLOCK
    T_BLOCK -- "points to" --> AST_NODE
    TCFG -- "manages" --> ASF
    TAG -- "defines edges in" --> TCFG
```
**Sources:** [decompiler/structures/graphs/restructuring_graph/transition_cfg.py:149-162](), [decompiler/structures/graphs/restructuring_graph/transition_cfg.py:21-29](), [decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/abnormal_loops.py:16-23]().

---

# Page: Preprocessing Pipeline Stages

# Preprocessing Pipeline Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/frontend/binaryninja/handlers/calls.py](decompiler/frontend/binaryninja/handlers/calls.py)
- [decompiler/frontend/binaryninja/handlers/controlflow.py](decompiler/frontend/binaryninja/handlers/controlflow.py)
- [decompiler/pipeline/expressions/bitfieldcomparisonunrolling.py](decompiler/pipeline/expressions/bitfieldcomparisonunrolling.py)
- [decompiler/pipeline/preprocessing/coherence.py](decompiler/pipeline/preprocessing/coherence.py)
- [decompiler/pipeline/preprocessing/mem_phi_conversion.py](decompiler/pipeline/preprocessing/mem_phi_conversion.py)
- [decompiler/pipeline/preprocessing/missing_definitions.py](decompiler/pipeline/preprocessing/missing_definitions.py)
- [decompiler/pipeline/preprocessing/phi_predecessors.py](decompiler/pipeline/preprocessing/phi_predecessors.py)
- [decompiler/pipeline/preprocessing/register_pair_handling.py](decompiler/pipeline/preprocessing/register_pair_handling.py)
- [decompiler/pipeline/preprocessing/remove_stack_canary.py](decompiler/pipeline/preprocessing/remove_stack_canary.py)
- [decompiler/pipeline/preprocessing/switch_variable_detection.py](decompiler/pipeline/preprocessing/switch_variable_detection.py)
- [tests/pipeline/dataflowanalysis/test_redundant_cast_elimination.py](tests/pipeline/dataflowanalysis/test_redundant_cast_elimination.py)
- [tests/pipeline/preprocessing/test-coherence.py](tests/pipeline/preprocessing/test-coherence.py)
- [tests/pipeline/preprocessing/test-register_pairs_handling.py](tests/pipeline/preprocessing/test-register_pairs_handling.py)
- [tests/pipeline/preprocessing/test_insert_missing_definition.py](tests/pipeline/preprocessing/test_insert_missing_definition.py)
- [tests/pipeline/preprocessing/test_mem_phi_converter.py](tests/pipeline/preprocessing/test_mem_phi_converter.py)
- [tests/pipeline/preprocessing/test_remove_stack_canary.py](tests/pipeline/preprocessing/test_remove_stack_canary.py)
- [tests/pipeline/preprocessing/test_switch_variable_detection.py](tests/pipeline/preprocessing/test_switch_variable_detection.py)
- [tests/structures/pseudo/test_instructions.py](tests/structures/pseudo/test_instructions.py)

</details>



The preprocessing pipeline consists of several `PipelineStage` implementations executed early in the decompilation process. These stages are responsible for cleaning up compiler-specific artifacts (like stack canaries), handling architectural peculiarities (like register pairs), and ensuring the Intermediate Representation (IR) is coherent and mathematically sound before structural analysis begins.

## Overview of Preprocessing Stages

The `PREPROCESSING_STAGES` operate on the `ControlFlowGraph` and its `BasicBlock` instructions. They often rely on `DefMap` and `UseMap` to track variable lifecycles.

### Data Flow and Entity Mapping

The following diagram illustrates how raw architectural features and compiler idioms are transformed into clean IR structures during preprocessing.

**Diagram: Architectural to IR Mapping**
```mermaid
graph TD
    subgraph "Natural Language / Binary Concepts"
        SC["Stack Canary Check"]
        RP["Register Pairs (e.g., EDX:EAX)"]
        PH["SSA Phi Functions"]
        BI["Bitfield Comparisons"]
    end

    subgraph "Code Entity Space (dewolf IR)"
        RS["RemoveStackCanary Stage"]
        RPH["RegisterPairHandling Stage"]
        PFF["PhiFunctionFixer Stage"]
        BFC["BitFieldComparisonUnrolling Stage"]
        
        V["Variable"]
        RP_EX["RegisterPair Expression"]
        PHI_INST["Phi Instruction"]
    end

    SC --> RS
    RP --> RPH
    PH --> PFF
    BI --> BFC

    RS -->|Removes| PHI_INST
    RPH -->|Converts| RP_EX
    RPH -->|To| V
    PFF -->|Updates| PHI_INST
```
Sources: [decompiler/pipeline/preprocessing/remove_stack_canary.py:14-23](), [decompiler/pipeline/preprocessing/register_pair_handling.py:22-26](), [decompiler/pipeline/preprocessing/phi_predecessors.py:15-22]()

---

## Security and Compiler Idiom Removal

### RemoveStackCanary
This stage identifies and removes ELF stack canary checks based on the `__stack_chk_fail()` symbol [decompiler/pipeline/preprocessing/remove_stack_canary.py:22](). It searches for leaf nodes containing calls to this function or nodes reached by a failed canary comparison (typically involving `fsbase+0x28`) [decompiler/pipeline/preprocessing/remove_stack_canary.py:61-67](). When found, it patches the preceding branch to be unconditional and removes the failure block [decompiler/pipeline/preprocessing/remove_stack_canary.py:81-88]().

### RemoveGoPrologue
*(Implementation details for GoPrologue were not provided in the source context but it follows the standard `PipelineStage` interface for removing Go-specific stack split checks).*

### BitFieldComparisonUnrolling
Compilers often optimize `switch` statements or multiple `if` checks into bitwise operations (e.g., `if ((1 << var) & 0x11010)`). This stage unrolls these into a chain of readable comparisons (`var == 1 || var == 3 ...`) [decompiler/pipeline/expressions/bitfieldcomparisonunrolling.py:42-57](). It requires `expression-propagation` as a dependency [decompiler/pipeline/expressions/bitfieldcomparisonunrolling.py:60]().

---

## SSA and Variable Harmonization

### Coherence Check
The `Coherence` stage ensures that variables with the same name and SSA label are consistent across the entire function.
*   **Type Harmonization**: Enforces that all instances of `var#N` share the same `Type` [decompiler/pipeline/preprocessing/coherence.py:47-56]().
*   **Aliased Harmonization**: If any instance of a variable is marked as aliased (memory-backed), all instances are updated to `is_aliased = True` [decompiler/pipeline/preprocessing/coherence.py:58-71]().

### RegisterPairHandling
Architectures like x86-32 often use pairs of registers (e.g., `edx:eax`) to return 64-bit values. This stage transforms `RegisterPair` expressions into a single compound `Variable` [decompiler/pipeline/preprocessing/register_pair_handling.py:24-26]().
1.  It generates a replacement variable `loc_n` [decompiler/pipeline/preprocessing/register_pair_handling.py:122-124]().
2.  It replaces the pair definition with an assignment to `loc_n` followed by bitwise extractions for the original registers [decompiler/pipeline/preprocessing/register_pair_handling.py:141-150]().

### PhiPredecessors (PhiFunctionFixer)
In Conventional SSA-Form, this stage computes the specific predecessor block from which a variable in a `Phi` instruction originates [decompiler/pipeline/preprocessing/phi_predecessors.py:15-22](). It uses the `dominator_tree` to map each `Phi` argument to the basic block where that version of the variable was defined [decompiler/pipeline/preprocessing/phi_predecessors.py:37-45]().

---

## IR Integrity and Missing Definitions

### InsertMissingDefinitions
This stage ensures every variable usage has a corresponding definition.
*   **Aliased Variables**: Definitions are inserted after the instruction where the corresponding memory version is set [decompiler/pipeline/preprocessing/missing_definitions.py:99-100]().
*   **Non-Aliased Variables**: The stage finds a node that dominates all usages to place the definition [decompiler/pipeline/preprocessing/missing_definitions.py:100-101]().
*   **VariableCopyPool**: A helper class `_VariableCopyPool` manages different SSA labels for the same variable name to determine the correct source for the new definition [decompiler/pipeline/preprocessing/missing_definitions.py:20-35]().

### MemPhiConversion
*(Implementation details for MemPhiConversion were not provided in full, but it handles the conversion of memory-versioning Phi nodes into standard IR assignments or relations).*

---

## Pipeline Execution Logic

The preprocessing stages are executed by the `DecompilerPipeline`. The relationship between the task, the graph, and the stages is shown below.

**Diagram: Preprocessing Stage Execution Flow**
```mermaid
graph LR
    subgraph "DecompilerTask [decompiler/task.py]"
        G["graph (ControlFlowGraph)"]
        OPT["options (Options)"]
    end

    subgraph "Preprocessing Pipeline"
        S1["Coherence"]
        S2["RegisterPairHandling"]
        S3["InsertMissingDefinitions"]
        S4["RemoveStackCanary"]
    end

    G --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    OPT -->|Configures| S4
    S4 -->|Modified CFG| G
```
Sources: [decompiler/pipeline/preprocessing/coherence.py:18-22](), [decompiler/pipeline/preprocessing/register_pair_handling.py:38-43](), [decompiler/pipeline/preprocessing/missing_definitions.py:107-111](), [decompiler/pipeline/preprocessing/remove_stack_canary.py:24-30]()

### Key Classes and Functions

| Class | Key Function | Purpose |
| :--- | :--- | :--- |
| `InsertMissingDefinitions` | `run()` | Fixes undefined variables by inserting dominating definitions. |
| `_VariableCopyPool` | `get_sorted_copies_of()` | Manages SSA labels for definition tracking. |
| `RemoveStackCanary` | `_is_stack_chk_fail()` | Detects the `__stack_chk_fail` pattern. |
| `RegisterPairHandling` | `_handle_register_pairs()` | Converts `edx:eax` style pairs to IR variables. |
| `Coherence` | `enforce_same_types()` | Synchronizes types across SSA versions. |
| `PhiFunctionFixer` | `extend_phi_functions()` | Maps Phi arguments to their source `BasicBlock`. |

Sources: [decompiler/pipeline/preprocessing/missing_definitions.py:95](), [decompiler/pipeline/preprocessing/missing_definitions.py:41](), [decompiler/pipeline/preprocessing/remove_stack_canary.py:41](), [decompiler/pipeline/preprocessing/register_pair_handling.py:62](), [decompiler/pipeline/preprocessing/coherence.py:47](), [decompiler/pipeline/preprocessing/phi_predecessors.py:33]()

---

# Page: CFG Analysis and Optimization Stages

# CFG Analysis and Optimization Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/pipeline/commons/expressionpropagationcommons.py](decompiler/pipeline/commons/expressionpropagationcommons.py)
- [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py](decompiler/pipeline/controlflowanalysis/readability_based_refinement.py)
- [decompiler/util/default.json](decompiler/util/default.json)
- [decompiler/util/iteration_util.py](decompiler/util/iteration_util.py)
- [tests/pipeline/controlflowanalysis/test_readability_based_refinement.py](tests/pipeline/controlflowanalysis/test_readability_based_refinement.py)
- [tests/pipeline/dataflowanalysis/test_expression_propagation.py](tests/pipeline/dataflowanalysis/test_expression_propagation.py)

</details>



After the initial lifting and preprocessing, the decompiler enters the `CFG_STAGES` phase. These stages perform dataflow analysis and graph transformations on the internal IR to simplify expressions, resolve types, and eliminate redundant control flow before the graph is restructured into an Abstract Syntax Tree (AST).

The `DecompilerPipeline` executes these stages in a specific sequence to ensure that optimizations like Expression Propagation can feed into Dead Code Elimination, and Type Propagation can inform later simplification rules [decompiler/pipeline/pipeline.py:15-40]().

## High-Level Workflow

The CFG optimization process is generally iterative. Some stages, like `ExpressionPropagationBase`, utilize a fixed-point iteration approach where the stage repeats until no further changes are detected in the graph [decompiler/pipeline/commons/expressionpropagationcommons.py:43-49]().

### Code Entity Relationship
The following diagram illustrates how the core CFG optimization classes interact with the `DecompilerTask` and the `ControlFlowGraph`.

**CFG Optimization Architecture**
```mermaid
graph TD
    subgraph "Pipeline Execution"
        Task["DecompilerTask"]
        CFG["ControlFlowGraph"]
        Task --> CFG
    end

    subgraph "CFG_STAGES (Examples)"
        EP["ExpressionPropagation"]
        DCE["DeadCodeElimination"]
        TP["TypePropagation"]
        CSE["CommonSubexpressionElimination"]
    end

    CFG --> EP
    EP --> DCE
    DCE --> TP
    TP --> CSE
    CSE --> CFG

    EP -.->|"substitute()"| Instr["Instruction"]
    DCE -.->|"remove_node() / remove_instruction()"| CFG
    TP -.->|"set_type()"| Var["Variable"]
```
Sources: [decompiler/pipeline/commons/expressionpropagationcommons.py:30-49](), [decompiler/task.py:10-30](), [decompiler/pipeline/pipeline.py:15-40]().

---

## 6.1 Expression Propagation
Expression Propagation (EP) is a fundamental optimization that replaces variable usages with their assigned definitions. This reduces the number of intermediate variables and collapses complex calculations into single instructions.

*   **Fixed-Point Iteration:** The `ExpressionPropagationBase` class manages a `DefMap` and `UseMap` to track where variables are defined and used [decompiler/pipeline/commons/expressionpropagationcommons.py:9-15]().
*   **Safety Constraints:** Propagation is restricted for aliased variables or "dangerous" memory operations to prevent incorrect reordering of side effects [decompiler/pipeline/commons/expressionpropagationcommons.py:144-165]().
*   **Specializations:** Includes `ExpressionPropagationMemory` (EPM) for memory-specific logic and `ExpressionPropagationFunctionCall` for handling return values.

For details, see [Expression Propagation](#6.1).

## 6.2 Dead Code, Dead Loop, and Dead Path Elimination
These stages remove unreachable or non-functional parts of the code to produce a cleaner output.

*   **Dead Code Elimination (DCE):** Performs a backward pass from "sinks" (like `Return` or `Call`) to identify variables that are defined but never used [decompiler/pipeline/dataflowanalysis/dead_code_elimination.py:10-40]().
*   **Dead Path Elimination:** Uses logic engines (Z3 or Delogic) to determine if certain branch conditions are mathematically impossible, allowing the removal of "dead" edges [decompiler/util/default.json:7-15]().
*   **Identity Elimination:** Removes trivial assignments like `x = x` that may result from earlier propagation rounds.

For details, see [Dead Code, Dead Loop, and Dead Path Elimination](#6.2).

## 6.3 Type Propagation, CSE, and Other Optimizations
This category covers specialized refinements that improve the quality of the IR and the accuracy of the final C representation.

*   **Type Propagation:** Constructs a `TypeGraph` to resolve types for SSA variables by propagating constraints from function signatures, global variables, and operator requirements.
*   **Common Subexpression Elimination (CSE):** Identifies identical sub-calculations and replaces them with a single temporary variable to improve readability [decompiler/util/default.json:27-35]().
*   **Array Access Detection:** Analyzes pointer arithmetic to recover high-level array indexing (`ptr[i]`) from low-level address offsets [decompiler/structures/pseudo/operations.py:10-25]().
*   **Graph Expression Folding:** Simplifies the graph structure by merging blocks or folding simple expressions across basic block boundaries.

For details, see [Type Propagation, CSE, and Other CFG Optimizations](#6.3).

---

### System Integration Map
This diagram maps the configuration settings found in `default.json` to the specific logic components they control within the CFG stages.

**Configuration to Logic Mapping**
```mermaid
graph LR
    subgraph "default.json (Options)"
        DPE_TO["dead-path-elimination.timeout_satisfiable"]
        CSE_TH["common-subexpression-elimination.threshold"]
        CANARY["remove-stack-canary.remove_canary"]
    end

    subgraph "Code Logic"
        DPE["DeadPathElimination Stage"]
        CSE_Logic["CommonSubexpressionElimination"]
        RSC["RemoveStackCanary Stage"]
    end

    DPE_TO --> DPE
    CSE_TH --> CSE_Logic
    CANARY --> RSC
```
Sources: [decompiler/util/default.json:7-35](), [decompiler/util/default.json:103-111]().

**Sources:**
* [decompiler/pipeline/commons/expressionpropagationcommons.py:1-125]()
* [decompiler/util/default.json:1-130]()
* [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:47-74]()
* [decompiler/pipeline/pipeline.py:15-40]()

---

# Page: Expression Propagation

# Expression Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/pipeline/commons/expressionpropagationcommons.py](decompiler/pipeline/commons/expressionpropagationcommons.py)
- [decompiler/pipeline/dataflowanalysis/expressionpropagation.py](decompiler/pipeline/dataflowanalysis/expressionpropagation.py)
- [decompiler/pipeline/dataflowanalysis/expressionpropagationfunctioncall.py](decompiler/pipeline/dataflowanalysis/expressionpropagationfunctioncall.py)
- [decompiler/pipeline/dataflowanalysis/expressionpropagationmemory.py](decompiler/pipeline/dataflowanalysis/expressionpropagationmemory.py)
- [decompiler/structures/maps.py](decompiler/structures/maps.py)
- [decompiler/structures/pseudo/instructions.py](decompiler/structures/pseudo/instructions.py)
- [decompiler/util/iteration_util.py](decompiler/util/iteration_util.py)
- [tests/pipeline/dataflowanalysis/test_expression_propagation.py](tests/pipeline/dataflowanalysis/test_expression_propagation.py)
- [tests/pipeline/dataflowanalysis/test_expression_propagation_function_call.py](tests/pipeline/dataflowanalysis/test_expression_propagation_function_call.py)
- [tests/pipeline/dataflowanalysis/test_expression_propagation_mem.py](tests/pipeline/dataflowanalysis/test_expression_propagation_mem.py)
- [tests/samples/src/extended/test_memory.c](tests/samples/src/extended/test_memory.c)
- [tests/structures/pseudo/test_requirements.py](tests/structures/pseudo/test_requirements.py)
- [tests/structures/test_maps.py](tests/structures/test_maps.py)

</details>



Expression Propagation is a core optimization phase in the `dewolf` pipeline that simplifies the Control Flow Graph (CFG) by substituting variable uses with their corresponding definitions. This process reduces the number of temporary variables, collapses complex expressions, and is essential for recovering high-level C constructs from the flattened SSA (Static Single Assignment) form.

The system is implemented as a fixed-point iteration process that continues until no further substitutions can be made. It consists of a base class providing the iteration logic and specialized subclasses that implement specific propagation rules for memory, function calls, and general expressions.

## Architecture and Inheritance

The expression propagation framework is built on a hierarchy of classes, each targeting different types of dataflow patterns.

### System Class Diagram

The following diagram shows the relationship between the propagation classes and the data structures they utilize.

Title: Expression Propagation Class Hierarchy
```mermaid
classDiagram
    class PipelineStage {
        <<interface>>
        +run(task: DecompilerTask)
    }
    class ExpressionPropagationBase {
        <<abstract>>
        #_def_map: DefMap
        #_use_map: UseMap
        #_blocks_map: DefaultDict
        #_pointers_info: Pointers
        +run(task: DecompilerTask)
        +perform(graph, iteration) bool
        #_definition_can_be_propagated_into_target(definition, target)* bool
    }
    class ExpressionPropagation {
        +name: "expression-propagation"
        #_definition_can_be_propagated_into_target(definition, target) bool
    }
    class ExpressionPropagationMemory {
        +name: "expression-propagation-memory"
        #_definition_can_be_propagated_into_target(definition, target) bool
        #_propagate_postponed_aliased_definitions()
    }
    class ExpressionPropagationFunctionCall {
        +name: "expression-propagation-function-call"
        #_definition_can_be_propagated_into_target(definition, target) bool
    }

    PipelineStage <|-- ExpressionPropagationBase
    ExpressionPropagationBase <|-- ExpressionPropagation
    ExpressionPropagationBase <|-- ExpressionPropagationMemory
    ExpressionPropagationBase <|-- ExpressionPropagationFunctionCall
    ExpressionPropagationBase ..> DefMap : uses
    ExpressionPropagationBase ..> UseMap : uses
```
Sources: [decompiler/pipeline/commons/expressionpropagationcommons.py:30-42](), [decompiler/pipeline/dataflowanalysis/expressionpropagation.py:5-9](), [decompiler/pipeline/dataflowanalysis/expressionpropagationmemory.py:9-13](), [decompiler/pipeline/dataflowanalysis/expressionpropagationfunctioncall.py:9-13]()

## Core Implementation: ExpressionPropagationBase

The `ExpressionPropagationBase` class [decompiler/pipeline/commons/expressionpropagationcommons.py:30-42]() manages the lifecycle of the propagation process.

### Fixed-Point Iteration
The `run` method executes the `perform` method repeatedly until no more changes are detected in the CFG [decompiler/pipeline/commons/expressionpropagationcommons.py:43-50]().

### Data Flow Mapping
Before propagation, the stage initializes two critical maps:
1.  **DefMap**: Maps a `Variable` to the `Instruction` that defines it [decompiler/structures/maps.py:5-6]().
2.  **UseMap**: Maps a `Variable` to a set of `Instruction` objects that consume it [decompiler/structures/maps.py:5-6]().

### The Propagation Pass
The `perform` method iterates through all `BasicBlock` objects and their `Instruction` sequences. For each instruction, it checks the `requirements` (variables used). If a variable has a known definition in the `DefMap`, the stage calls `_definition_can_be_propagated_into_target` to validate the substitution against safety rules [decompiler/pipeline/commons/expressionpropagationcommons.py:51-78]().

### Phi Node Cleanup
At the start of every iteration, `_remove_redundant_phis` is called to invoke `PhiFunctionCleaner`, which removes trivial Phi functions (e.g., `x = Phi(y, y)`) to enable further propagation [decompiler/pipeline/commons/expressionpropagationcommons.py:80-82]().

Sources: [decompiler/pipeline/commons/expressionpropagationcommons.py:43-82](), [decompiler/structures/maps.py:5-10]()

## Propagation Variants

### ExpressionPropagation (EP)
This is the standard propagation stage. It focuses on register-to-register and register-to-constant movements. It prohibits propagating definitions that involve:
*   Memory dereferences (handled by EPM) [decompiler/pipeline/dataflowanalysis/expressionpropagation.py:37-37]().
*   Function calls (handled by EPFC) [decompiler/pipeline/dataflowanalysis/expressionpropagation.py:30-30]().
*   Aliased variables [decompiler/pipeline/dataflowanalysis/expressionpropagation.py:32-32]().

### ExpressionPropagationMemory (EPM)
EPM extends the base logic to handle variables that may be modified via memory access.
*   **Pointer Analysis**: It initializes pointer information using `Pointers().from_cfg(graph)` to track which variables might be aliased [decompiler/pipeline/dataflowanalysis/expressionpropagationmemory.py:62-64]().
*   **Memory Safety**: It checks if a definition's value could be modified via a memory access between the definition and the target instruction [decompiler/pipeline/dataflowanalysis/expressionpropagationmemory.py:58-59]().
*   **Postponed Aliased Propagation**: EPM handles "aliased" variables (variables whose address has been taken). These are often postponed to a separate round to avoid breaking the connection between different SSA versions of the same memory location [decompiler/pipeline/dataflowanalysis/expressionpropagationmemory.py:86-111]().

### ExpressionPropagationFunctionCall (EPFC)
This stage specifically targets the propagation of function return values into their uses.
*   **Call Substitution**: If a function call return value is used exactly once, EPFC propagates the `Call` expression directly into the target instruction and replaces the original assignment with a dummy constant assignment (e.g., `var = 0x0`) to maintain CFG structure while effectively removing the variable [decompiler/pipeline/dataflowanalysis/expressionpropagationfunctioncall.py:44-55]().

Sources: [decompiler/pipeline/dataflowanalysis/expressionpropagation.py:11-38](), [decompiler/pipeline/dataflowanalysis/expressionpropagationmemory.py:32-60](), [decompiler/pipeline/dataflowanalysis/expressionpropagationfunctioncall.py:83-117]()

## Safety Rules and Restrictions

Propagation is governed by a strict set of rules to prevent incorrect decompilation.

| Rule | Description | Implementation |
| :--- | :--- | :--- |
| **SSA Integrity** | Phi functions cannot be propagated as it would violate SSA properties. | `_is_phi` |
| **Dangerous Use** | Prevents propagation if the variable's value might change between def and use (e.g., via a function call or pointer dereference). | `_definition_value_could_be_modified...` |
| **Address Restrictions** | Prohibits propagation that would result in invalid address operations (e.g., taking the address of a non-variable). | `_is_invalid_propagation_into_address_operation` |
| **Complexity Limits** | Limits propagation if the resulting expression exceeds complexity thresholds defined in `Options`. | `_is_propagation_limit_exceeded` |
| **Aliasing** | Postpones propagation for variables whose address is taken (`is_aliased`). | `_is_aliased_postponed_for_propagation` |

### Address-Operation Restrictions
A critical safety check is `_is_invalid_propagation_into_address_operation` [decompiler/pipeline/commons/expressionpropagationcommons.py:228-245](). If a target instruction is an address-of operation (`&x`), we cannot propagate a definition like `x = y + 5` into it, as C does not allow taking the address of a computed expression.

Sources: [decompiler/pipeline/commons/expressionpropagationcommons.py:144-245](), [decompiler/pipeline/dataflowanalysis/expressionpropagation.py:28-38]()

## Data Flow Diagram

The following diagram illustrates how an instruction is transformed during a single propagation step.

Title: Expression Propagation Data Flow
```mermaid
flowchart TD
    Start["perform() Loop"] --> GetInstr["Get Instruction from BasicBlock"]
    GetInstr --> CheckReq["Iterate Requirements (Variables)"]
    CheckReq --> FindDef["Lookup Variable in DefMap"]
    FindDef -- "Found" --> Validate["_definition_can_be_propagated_into_target()"]
    Validate -- "Allowed" --> Substitute["instruction.substitute(var, definition.copy())"]
    Substitute --> Update["Update UseMap & BlocksMap"]
    Update --> Changed["Set is_changed = True"]
    Validate -- "Denied" --> NextReq["Next Requirement"]
    FindDef -- "Not Found" --> NextReq["Next Requirement"]
    NextReq --> GetInstr
```
Sources: [decompiler/pipeline/commons/expressionpropagationcommons.py:51-78](), [decompiler/structures/pseudo/instructions.py:187-193]()

## Contraction Propagation

The engine handles "contractions"—operations that extract a sub-part of a register (e.g., accessing `al` from `eax`). If an instruction uses a contraction of a variable, and the definition of that variable is also a contraction of the same type, the stage collapses them [decompiler/pipeline/commons/expressionpropagationcommons.py:122-142]().

Example:
*   Input: `ebx = (:1) eax#2` where `(:1) eax#2 = var_10`
*   Result: `ebx = var_10`

Sources: [decompiler/pipeline/commons/expressionpropagationcommons.py:122-142](), [tests/pipeline/dataflowanalysis/test_expression_propagation.py:26-57]()

---

# Page: Dead Code, Dead Loop, and Dead Path Elimination

# Dead Code, Dead Loop, and Dead Path Elimination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/extended-pipeline.yml](.github/workflows/extended-pipeline.yml)
- [.github/workflows/pipeline.yml](.github/workflows/pipeline.yml)
- [decompiler/pipeline/dataflowanalysis/dead_loop_elimination.py](decompiler/pipeline/dataflowanalysis/dead_loop_elimination.py)
- [decompiler/pipeline/dataflowanalysis/dead_path_elimination.py](decompiler/pipeline/dataflowanalysis/dead_path_elimination.py)
- [decompiler/pipeline/dataflowanalysis/deadcodeelimination.py](decompiler/pipeline/dataflowanalysis/deadcodeelimination.py)
- [decompiler/pipeline/dataflowanalysis/identity_elimination.py](decompiler/pipeline/dataflowanalysis/identity_elimination.py)
- [decompiler/structures/graphs/cfg.py](decompiler/structures/graphs/cfg.py)
- [decompiler/structures/pseudo/delogic_logic.py](decompiler/structures/pseudo/delogic_logic.py)
- [decompiler/structures/pseudo/logic.py](decompiler/structures/pseudo/logic.py)
- [decompiler/structures/pseudo/z3_logic.py](decompiler/structures/pseudo/z3_logic.py)
- [tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring_blackbox.py](tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring_blackbox.py)
- [tests/pipeline/dataflowanalysis/test-delogic_dead_loop_elimination.py](tests/pipeline/dataflowanalysis/test-delogic_dead_loop_elimination.py)
- [tests/pipeline/dataflowanalysis/test-delogic_dead_path_elimination.py](tests/pipeline/dataflowanalysis/test-delogic_dead_path_elimination.py)
- [tests/pipeline/dataflowanalysis/test-z3_dead_loop_elimination.py](tests/pipeline/dataflowanalysis/test-z3_dead_loop_elimination.py)
- [tests/pipeline/dataflowanalysis/test-z3_dead_path_elimination.py](tests/pipeline/dataflowanalysis/test-z3_dead_path_elimination.py)
- [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py](tests/pipeline/dataflowanalysis/test_dead-code-elimination.py)
- [tests/pipeline/dataflowanalysis/test_identity_elimination.py](tests/pipeline/dataflowanalysis/test_identity_elimination.py)
- [tests/structures/ast/test_syntaxforest.py](tests/structures/ast/test_syntaxforest.py)
- [tests/structures/ast/test_syntaxgraph.py](tests/structures/ast/test_syntaxgraph.py)
- [tests/structures/ast/test_syntaxtree.py](tests/structures/ast/test_syntaxtree.py)
- [tests/structures/logic/test_z3_logic_converter.py](tests/structures/logic/test_z3_logic_converter.py)
- [tests/structures/pseudo/test_delogic_converter.py](tests/structures/pseudo/test_delogic_converter.py)
- [tests/structures/pseudo/test_z3_converter.py](tests/structures/pseudo/test_z3_converter.py)

</details>



This section describes the pipeline stages responsible for removing redundant instructions, unreachable control flow paths, and infinite loops that have no side effects. These optimizations are critical for reducing the complexity of the Intermediate Representation (IR) before control flow restructuring.

## Dead Code Elimination (DCE)

The `DeadCodeElimination` stage performs a backward dataflow analysis to identify and remove instructions whose results are never consumed by "sinks" (e.g., `Return`, `Call`, or `Branch` instructions) [decompiler/pipeline/dataflowanalysis/deadcodeelimination.py:1]().

### Implementation Details
- **Backward Pass**: The algorithm starts from known side-effect instructions (sinks) and marks all variables required by these instructions as "live" [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py:55-61]().
- **Phi Node Handling**: `Phi` functions are treated as dependencies. If the variable defined by a `Phi` is dead, the `Phi` and its operands are candidates for removal [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py:114-124]().
- **Aliased Variables**: Variables marked as `is_aliased` (e.g., their address has been taken) are treated conservatively and generally not eliminated if there is a risk of memory-based access [decompiler/pipeline/dataflowanalysis/identity_elimination.py:120-121]().

### Dataflow Sinks and Necessary Instructions
| Instruction Type | Retention Logic |
| :--- | :--- |
| `Return` | Always a sink; all operands are marked live [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py:91-94](). |
| `Branch` | Conditions are sinks; operands used in conditions are live [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py:79-82](). |
| `Call` | Function calls are considered to have side effects. Even if the return value is unused, the call remains [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py:64-70](). |

Sources: [decompiler/pipeline/dataflowanalysis/deadcodeelimination.py:1](), [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py:36-160](), [decompiler/pipeline/dataflowanalysis/identity_elimination.py:120-125]()

---

## Dead Loop and Dead Path Elimination

These stages use formal logic engines (Z3 or Delogic) to evaluate branch conditions and prune unreachable edges in the `ControlFlowGraph`.

### Dead Path Elimination (DPE)
`DeadPathElimination` identifies branch conditions that can be statically determined to be always true or always false.
- **Logic Engines**: It supports `Z3Converter` and `DelogicConverter` to evaluate `Condition` objects [decompiler/pipeline/dataflowanalysis/dead_loop_elimination.py:32-44]().
- **Edge Pruning**: If a `TrueCase` is found to be `UNSAT`, the edge is removed, and the `Branch` instruction is converted into an `UnconditionalEdge` to the other target [decompiler/pipeline/dataflowanalysis/dead_path_elimination.py:1]().

### Dead Loop Elimination (DLE)
`DeadLoopElimination` extends DPE to detect loops that cannot be exited or loops whose exit conditions are never met based on upstream constants [decompiler/pipeline/dataflowanalysis/dead_loop_elimination.py:22-28]().

**Logic Flow for DLE:**
1. **Phi Dependency**: Detect if a branch condition depends on a `Phi` function [decompiler/pipeline/dataflowanalysis/dead_loop_elimination.py:78-79]().
2. **Value Resolution**: Attempt to resolve unique upstream constants for those `Phi` nodes using the `DefMap` and `UseMap` [decompiler/pipeline/dataflowanalysis/dead_loop_elimination.py:126-138]().
3. **Z3 Evaluation**: Evaluate the "patched" condition with the logic engine [decompiler/pipeline/dataflowanalysis/dead_loop_elimination.py:95-99]().
4. **Reachability Check**: If an edge is unsatisfiable and the block is not reachable again from the satisfiable path, the edge is pruned [decompiler/pipeline/dataflowanalysis/dead_loop_elimination.py:85-87]().

### DLE/DPE System Architecture
The following diagram bridges the logic engine selection with the elimination classes.

Title: Logic Engine Integration for Path Elimination
```mermaid
graph TD
    subgraph "Logic Engine Space"
        Z3["Z3Converter (z3_logic.py)"]
        DL["DelogicConverter (delogic_logic.py)"]
        Base["BaseConverter (logic.py)"]
    end

    subgraph "Pipeline Space"
        DLE["DeadLoopElimination"]
        DPE["DeadPathElimination"]
        Task["DecompilerTask"]
    end

    Task -- "options: logic-engine.engine" --> DLE
    DLE -- "inherits" --> DPE
    DLE -- "uses" --> Base
    Base -- "implements" --> Z3
    Base -- "implements" --> DL
    
    DLE -- "find_prunable_edges()" --> CFG["ControlFlowGraph"]
    Z3 -- "check(SAT/UNSAT)" --> DLE
```
Sources: [decompiler/pipeline/dataflowanalysis/dead_loop_elimination.py:22-50](), [decompiler/structures/pseudo/z3_logic.py:52-171](), [decompiler/structures/pseudo/logic.py:16-50]()

---

## Identity Elimination

`IdentityElimination` removes congruent variables—variables that are assigned the value of another variable without modification (e.g., `a = b`). It uses an `IdentityGraph` to track these relationships [decompiler/pipeline/dataflowanalysis/identity_elimination.py:1-12]().

### Implementation Components
- **IdentityGraph**: A `DiGraph` where nodes are `Variable` objects and edges represent identities (direct assignments or Phi functions) [decompiler/pipeline/dataflowanalysis/identity_elimination.py:53-70]().
- **Phi Pruning**: The stage prunes Phi functions if their operands are not identities, ensuring that only true congruences are merged [decompiler/pipeline/dataflowanalysis/identity_elimination.py:96-122]().
- **Aliased Awareness**: Variables that are aliased are excluded from identification to prevent incorrect substitutions where memory might be modified via a pointer [decompiler/pipeline/dataflowanalysis/identity_elimination.py:78-79](), [tests/pipeline/dataflowanalysis/test_identity_elimination.py:18-47]().

### Mapping Identities to Code Entities
This diagram shows how `IdentityElimination` interacts with the IR and CFG.

Title: Identity Elimination Dataflow
```mermaid
graph LR
    subgraph "IR Entities"
        Assign["Assignment (instructions.py)"]
        PhiNode["Phi (instructions.py)"]
        Var["Variable (expressions.py)"]
    end

    subgraph "Analysis Classes"
        IE["IdentityElimination"]
        IG["_IdentityGraph"]
        ID["_IdentityDataflow"]
    end

    IE -- "uses" --> IG
    IE -- "parses" --> ID
    ID -- "populates _def_map" --> Var
    IG -- "add_assignment()" --> Assign
    IG -- "prune_non_identity_phi_functions()" --> PhiNode
    IE -- "run(DecompilerTask)" --> CFG["ControlFlowGraph"]
```

Sources: [decompiler/pipeline/dataflowanalysis/identity_elimination.py:19-140](), [tests/pipeline/dataflowanalysis/test_identity_elimination.py:18-112](), [decompiler/structures/graphs/cfg.py:25-106]()

---

# Page: Type Propagation, CSE, and Other CFG Optimizations

# Type Propagation, CSE, and Other CFG Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/backend/codevisitor.py](decompiler/backend/codevisitor.py)
- [decompiler/pipeline/commons/cast_simplification_functions.py](decompiler/pipeline/commons/cast_simplification_functions.py)
- [decompiler/pipeline/dataflowanalysis/array_access_detection.py](decompiler/pipeline/dataflowanalysis/array_access_detection.py)
- [decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py](decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py)
- [decompiler/pipeline/dataflowanalysis/type_propagation.py](decompiler/pipeline/dataflowanalysis/type_propagation.py)
- [decompiler/pipeline/expressions/__init__.py](decompiler/pipeline/expressions/__init__.py)
- [pytest.ini](pytest.ini)
- [requirements.txt](requirements.txt)
- [tests/backend/test_codegenerator.py](tests/backend/test_codegenerator.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/pipeline/dataflowanalysis/test_array_access_detection.py](tests/pipeline/dataflowanalysis/test_array_access_detection.py)
- [tests/pipeline/dataflowanalysis/test_array_access_detection_confidence_false.py](tests/pipeline/dataflowanalysis/test_array_access_detection_confidence_false.py)
- [tests/pipeline/dataflowanalysis/test_common_subexpression_elimination.py](tests/pipeline/dataflowanalysis/test_common_subexpression_elimination.py)
- [tests/pipeline/expressions/__init__.py](tests/pipeline/expressions/__init__.py)
- [tests/pipeline/expressions/test_bitfieldcomparisonunrolling.py](tests/pipeline/expressions/test_bitfieldcomparisonunrolling.py)
- [tests/structures/ast/test_ast_node.py](tests/structures/ast/test_ast_node.py)
- [tests/structures/pseudo/test_operations.py](tests/structures/pseudo/test_operations.py)

</details>



This page details the optimization stages within the `CFG_STAGES` pipeline that focus on refining expressions and types before the control flow restructuring phase. These stages aim to improve code readability by identifying high-level patterns such as array accesses, eliminating redundant computations, and propagating type information across the graph.

## Type Propagation

The `TypePropagation` stage implements horizontal type propagation using heuristics to resolve `UnknownType` instances by observing how variables and expressions interact via assignments and operations.

### Implementation and TypeGraph
The propagation is driven by the `TypeGraph` class [decompiler/pipeline/dataflowanalysis/type_propagation.py:20-21](), which models type relations between expressions as a directed graph. 
*   **Nodes**: Represent expressions (using variable names or object IDs) [decompiler/pipeline/dataflowanalysis/type_propagation.py:83-87]().
*   **Edges**: Labeled as `assignment` (equivalence) or `subexpression` (hierarchical) [decompiler/pipeline/dataflowanalysis/type_propagation.py:23-27]().

### Equivalence Groups and Type Selection
The core logic identifies "equivalence groups"—sets of expressions connected by assignment edges [decompiler/pipeline/dataflowanalysis/type_propagation.py:64-70](). For each group, a `common_type` is selected based on a frequency histogram, prioritizing non-primitive types (e.g., specific Structs or Pointers over generic Integers) [decompiler/pipeline/dataflowanalysis/type_propagation.py:121-131]().

| Step | Action | Code Reference |
| :--- | :--- | :--- |
| 1 | Construct `TypeGraph` from CFG instructions | [decompiler/pipeline/dataflowanalysis/type_propagation.py:34-39]() |
| 2 | Identify connected components in the assignment subgraph | [decompiler/pipeline/dataflowanalysis/type_propagation.py:66-69]() |
| 3 | Filter out `UnknownType` and calculate type frequency | [decompiler/pipeline/dataflowanalysis/type_propagation.py:123-126]() |
| 4 | Apply the most specific `common_type` to all members | [decompiler/pipeline/dataflowanalysis/type_propagation.py:114-118]() |

**Sources:** [decompiler/pipeline/dataflowanalysis/type_propagation.py:1-141]()

## Common Subexpression Elimination (CSE)

The `CommonSubexpressionElimination` stage identifies redundant calculations and replaces them with a temporary variable.

### Data Flow and Replacement
The system uses the `ExistingSubexpressionReplacer` [decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py:83-85]() to traverse the CFG in an order informed by the dominator tree. If an expression has already been computed and its definition dominates the current usage, it is substituted with the variable holding the previous result [decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py:110-126]().

### CSE Constraints
To maintain correctness, certain expressions are excluded from elimination:
*   **Calls**: Functions are not eliminated to avoid side-effect issues [decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py:76-81]().
*   **Dereferences**: Expressions containing memory dereferences are skipped to avoid aliasing issues [decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py:68-74]().
*   **Complexity Threshold**: Only expressions exceeding a specific complexity (defined in `Options`) are considered for replacement [decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py:26-30]().

**Sources:** [decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py:1-152](), [tests/pipeline/dataflowanalysis/test_common_subexpression_elimination.py:1-160]()

## Array Access Detection

The `ArrayAccessDetection` stage converts pointer arithmetic (e.g., `*(base + (index << 2))`) into structured `ArrayInfo` operations (e.g., `base[index]`).

### Detection Logic
The stage identifies `UnaryOperation` nodes with the `dereference` type [decompiler/pipeline/dataflowanalysis/array_access_detection.py:97-98](). It categorizes offsets into three classes [decompiler/pipeline/dataflowanalysis/array_access_detection.py:18-23]():
1.  **CONST**: Fixed offsets (e.g., `struct.member` or `array[5]`).
2.  **MUL**: Multiplied or shifted offsets (e.g., `index * 4`).
3.  **VAR**: Direct variable offsets.

### Confidence and Consistency
Detection is marked as "confident" if the `base` has a known pointer type and the offsets match the size of the pointed-to type [decompiler/pipeline/dataflowanalysis/array_access_detection.py:70-74](). If pointer types are missing, the system can operate in an "aggressive" mode, assuming consistent `MUL` constants represent the array element size [decompiler/pipeline/dataflowanalysis/array_access_detection.py:75-79]().

### Array Access Logic Mapping
```mermaid
graph TD
    subgraph "Logic Space"
        Pattern["Pointer Arithmetic Pattern"]
        Check["Consistency Check"]
        Decision["Confidence Score"]
    end

    subgraph "Code Space"
        Pattern --> |finds| DEREF["_find_dereference_subexpressions()"]
        DEREF --> |uses| OFFSET["_parse_offset()"]
        OFFSET --> |populates| CAND["Candidate Class"]
        CAND --> |analyzed by| CONSIST["_mark_candidates_if_consistent_offsets()"]
        CONSIST --> |creates| ARRAY_INFO["ArrayInfo Operation"]
    end
    
    style ARRAY_INFO stroke-width:4px
```
**Sources:** [decompiler/pipeline/dataflowanalysis/array_access_detection.py:1-156](), [tests/pipeline/dataflowanalysis/test_array_access_detection.py:1-111]()

## Other CFG Optimizations

Several smaller stages perform targeted cleanup of the graph and expressions.

### BitField Comparison Unrolling
This stage targets bitwise operations used for comparison (common in bitfield checks). It attempts to unroll complex masks and shifts back into logical comparisons against field values.

### Redundant Casts Elimination
Removes type casts that are unnecessary given the context of the operation (e.g., casting an `int32` to an `int32`). It relies on `cast_simplification_functions.py` to determine if a cast preserves the semantic value and width.

### Edge and Component Pruning
*   **EdgePruner**: Removes edges that are determined to be unreachable based on static analysis of branch conditions.
*   **DeadComponentPruner**: Identifies and removes disconnected components in the CFG that cannot be reached from the function entry point.

### CFG Optimization System Architecture
```mermaid
graph LR
    CFG["ControlFlowGraph"] --> TP["TypePropagation"]
    TP --> CSE["CommonSubexpressionElimination"]
    CSE --> AAD["ArrayAccessDetection"]
    AAD --> OTHERS["Misc CFG Stages"]
    
    subgraph "Misc CFG Stages"
        OTHERS --> EP["EdgePruner"]
        OTHERS --> DCP["DeadComponentPruner"]
        OTHERS --> RCE["RedundantCastsElimination"]
    end

    EP --> OUT["Optimized CFG"]
    DCP --> OUT
    RCE --> OUT
```

**Sources:** [decompiler/pipeline/dataflowanalysis/type_propagation.py:89-94](), [decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py:11-17](), [decompiler/pipeline/dataflowanalysis/array_access_detection.py:45-46]()

---

# Page: SSA Translation (Out-of-SSA)

# SSA Translation (Out-of-SSA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/pipeline/ssa/dependency_graph.py](decompiler/pipeline/ssa/dependency_graph.py)
- [decompiler/pipeline/ssa/outofssatranslation.py](decompiler/pipeline/ssa/outofssatranslation.py)
- [decompiler/pipeline/ssa/phi_lifting.py](decompiler/pipeline/ssa/phi_lifting.py)
- [decompiler/pipeline/ssa/variable_renaming.py](decompiler/pipeline/ssa/variable_renaming.py)
- [decompiler/util/closeable_named_temporary_file.py](decompiler/util/closeable_named_temporary_file.py)
- [decompiler/util/to_dot_converter.py](decompiler/util/to_dot_converter.py)
- [tests/pipeline/SSA/test_out_of_ssa_phi_lifting.py](tests/pipeline/SSA/test_out_of_ssa_phi_lifting.py)
- [tests/pipeline/SSA/test_out_of_ssa_renaming.py](tests/pipeline/SSA/test_out_of_ssa_renaming.py)
- [tests/pipeline/SSA/test_phi_dependency_graph.py](tests/pipeline/SSA/test_phi_dependency_graph.py)
- [tests/util/test_decoration.py](tests/util/test_decoration.py)

</details>



The `OutOfSsaTranslation` stage is responsible for transforming the Intermediate Representation (IR) from Static Single Assignment (SSA) form into a form suitable for standard C-style variable representation. This process involves resolving circular dependencies between `Phi` functions, lifting assignments to predecessor blocks, and renaming variables to minimize the total count or preserve logical flow.

## Overview of the Translation Process

The translation is implemented as a `PipelineStage` [decompiler/pipeline/ssa/outofssatranslation.py:30-47](). The process generally follows four major steps:
1.  **Circular Dependency Resolution**: Breaking cycles where `Phi` functions in the same block depend on each other.
2.  **Phi Lifting**: Moving the logic of `Phi` functions into predecessor blocks as standard `Assignment` instructions.
3.  **Variable Renaming**: Mapping multiple SSA-labeled variables to a single non-SSA variable name.
4.  **CFG Update**: Applying the renaming map across all instructions in the Control Flow Graph.

### SSA Translation Strategies
The decompiler supports several strategies for Out-of-SSA translation, selectable via the `out-of-ssa-translation.mode` option [decompiler/pipeline/ssa/outofssatranslation.py:49-57]():

| Mode | Description | Class / Method |
| :--- | :--- | :--- |
| `simple` | Renames SSA variables by appending their label to the name. | `_simple_out_of_ssa` |
| `min` | Minimizes the number of variables using interference graph coloring before lifting. | `_minimization_out_of_ssa` |
| `lift_minimal` | Lifts `Phi` functions first, then renames (almost minimal). | `_lift_minimal_out_of_ssa` |
| `conditional` | Renames variables based on their dependencies. | `_conditional_out_of_ssa` |
| `sreedhar` | Implementation based on Sreedhar et al. | `_sreedhar_out_of_ssa` |

Sources: [decompiler/pipeline/ssa/outofssatranslation.py:20-57](), [decompiler/pipeline/ssa/outofssatranslation.py:109-147]()

## The Phi Function Lifecycle

The removal of `Phi` functions is handled by a sequence of specialized utility classes.

### 1. PhiFunctionCleaner
Before translation, the `PhiFunctionCleaner` removes redundant `Phi` functions where the destination variable is the same as all source variables (e.g., `a#1 = ϕ(a#1, a#1)`) [decompiler/pipeline/ssa/outofssatranslation.py:69-69]().

### 2. PhiDependencyResolver
Circular dependencies occur when the definition of one `Phi` function is used as an operand in another `Phi` function within the same basic block. The `PhiDependencyResolver` uses a `PhiDependencyGraph` to detect these cycles [decompiler/pipeline/ssa/phi_dependency_graph.py:6-10]().
- It computes a **Directed Feedback Vertex Set (DFVS)** to identify which `Phi` functions must be broken [tests/pipeline/SSA/test_phi_dependency_graph.py:142-149]().
- Cycles are broken by inserting temporary variables to store intermediate values, ensuring that lifting can occur in a linear order [decompiler/pipeline/ssa/outofssatranslation.py:116-118]().

### 3. PhiFunctionLifter
The `PhiFunctionLifter` transforms `Phi` instructions into standard `Assignment` instructions [decompiler/pipeline/ssa/phi_lifting.py:12-13]().
- **Unconditional Edges**: If the predecessor edge is unconditional, assignments are appended to the predecessor block's instruction list [decompiler/pipeline/ssa/phi_lifting.py:51-53]().
- **Conditional Edges**: If the edge is conditional (e.g., `TrueCase`), a new `BasicBlock` is inserted between the predecessor and the current block to host the assignments [decompiler/pipeline/ssa/phi_lifting.py:54-59]().
- **Interference Update**: As variables are moved, the `InterferenceGraph` is updated to reflect new local interferences created by the lifted assignments [decompiler/pipeline/ssa/phi_lifting.py:82-94]().

Sources: [decompiler/pipeline/ssa/phi_lifting.py:25-61](), [decompiler/pipeline/ssa/phi_dependency_resolver.py:10-11](), [decompiler/pipeline/ssa/phi_dependency_graph.py:40-57]()

## Variable Renaming and Interference

The `InterferenceGraph` is a critical structure that tracks which variables are "alive" at the same time and therefore cannot share the same name [decompiler/structures/interferencegraph.py:15-16]().

### Renaming Strategies
Variable renaming is handled by subclasses of `VariableRenamer` [decompiler/pipeline/ssa/variable_renaming.py:89-91]():

1.  **SimpleVariableRenamer**: Directly maps SSA variables to names like `var_label`.
2.  **MinimalVariableRenamer**: Uses graph coloring on the `InterferenceGraph`. Since SSA interference graphs are chordal, this produces an optimal (minimal) number of variables [decompiler/pipeline/ssa/outofssatranslation.py:121-129]().
3.  **ConditionalVariableRenamer**: Leverages a `dependency_graph_from_cfg` to group variables that frequently interact or are assigned to one another [decompiler/pipeline/ssa/dependency_graph.py:40-47]().

### Variable Replacement Flow
The renaming process iterates through all instructions and uses a `renaming_map` to substitute `Variable` objects [decompiler/pipeline/ssa/variable_renaming.py:115-122](). After renaming, a cleanup pass removes redundant assignments such as `var_1 = var_1` [decompiler/pipeline/ssa/variable_renaming.py:136-149]().

Sources: [decompiler/pipeline/ssa/variable_renaming.py:89-149](), [decompiler/pipeline/ssa/outofssatranslation.py:109-147]()

## Technical Architecture Diagrams

### Out-of-SSA Pipeline Flow
This diagram maps the natural language steps to the specific code entities responsible for the transformation.

```mermaid
graph TD
    subgraph "OutOfSsaTranslation Stage"
        Start["run(task)"] --> Setup["_setup()"]
        Setup --> Clean["PhiFunctionCleaner.clean_up()"]
        Clean --> StrategyChoice{"Strategy?"}
        
        StrategyChoice -- "simple" --> Simple["_simple_out_of_ssa()"]
        StrategyChoice -- "lift_minimal" --> LiftMin["_lift_minimal_out_of_ssa()"]
        
        Simple --> Resolve["PhiDependencyResolver.resolve()"]
        Resolve --> Lifter["PhiFunctionLifter.lift()"]
        Lifter --> Renamer["SimpleVariableRenamer.rename()"]
    end

    subgraph "Graph Infrastructure"
        Lifter --> CFG["ControlFlowGraph"]
        Renamer --> IG["InterferenceGraph"]
    end
```
Sources: [decompiler/pipeline/ssa/outofssatranslation.py:59-85](), [decompiler/pipeline/ssa/outofssatranslation.py:109-119]()

### Phi Lifting Logic
This diagram details how the `PhiFunctionLifter` interacts with the CFG to move instructions.

```mermaid
graph TD
    subgraph "PhiFunctionLifter._lift_phi_functions_of(block)"
        GetPreds["_get_predecessors(basic_block)"] --> LoopPreds["For each predecessor"]
        LoopPreds --> CalcInstr["_compute_instructions_for(predecessor)"]
        CalcInstr --> EdgeType{"Is UnconditionalEdge?"}
        
        EdgeType -- "Yes" --> ExtendPred["predecessor.instructions.extend()"]
        EdgeType -- "No" --> NewBlock["_insert_basic_block_before()"]
        
        ExtendPred --> UpdateIG["_update_interference_graph_after_lifting()"]
        NewBlock --> UpdateIG
    end
    
    subgraph "CFG Entities"
        ExtendPred -.-> BB["BasicBlock"]
        NewBlock -.-> CFG_API["ControlFlowGraph.create_block()"]
    end
```
Sources: [decompiler/pipeline/ssa/phi_lifting.py:37-61](), [decompiler/pipeline/ssa/phi_lifting.py:73-80]()

## Implementation Details: Dependency Scoring
The `ConditionalVariableRenamer` uses a scoring mechanism to decide which variables should be merged. The `dependency_graph_from_cfg` calculates these scores:
- **Base Score**: Direct assignments give a high dependency score.
- **Nesting Penalty**: An `OPERATION_PENALTY` (0.9) is applied to nested operations to prioritize simpler variable relationships [decompiler/pipeline/ssa/dependency_graph.py:15-16]().
- **Exclusions**: Operations like `address`, `dereference`, and `member_access` are typically excluded from direct dependency scoring to avoid incorrect aliasing during renaming [decompiler/pipeline/ssa/dependency_graph.py:91-97]().

Sources: [decompiler/pipeline/ssa/dependency_graph.py:15-115]()

---

# Page: Control Flow Restructuring (CFG → AST)

# Control Flow Restructuring (CFG → AST)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/extended-pipeline.yml](.github/workflows/extended-pipeline.yml)
- [.github/workflows/pipeline.yml](.github/workflows/pipeline.yml)
- [decompiler/pipeline/controlflowanalysis/restructuring.py](decompiler/pipeline/controlflowanalysis/restructuring.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_options.py](decompiler/pipeline/controlflowanalysis/restructuring_options.py)
- [tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring_blackbox.py](tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring_blackbox.py)
- [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py](tests/pipeline/dataflowanalysis/test_dead-code-elimination.py)
- [tests/structures/ast/test_syntaxforest.py](tests/structures/ast/test_syntaxforest.py)
- [tests/structures/ast/test_syntaxgraph.py](tests/structures/ast/test_syntaxgraph.py)
- [tests/structures/ast/test_syntaxtree.py](tests/structures/ast/test_syntaxtree.py)

</details>



The **Control Flow Restructuring** phase is the bridge between the graph-based Intermediate Representation (CFG) and the tree-based representation (AST) required for C code generation. Unlike traditional decompilers that rely on rigid pattern matching, `dewolf` employs a **Pattern-Independent Restructuring** approach. This allows it to recover complex control flow structures—including nested loops, multi-entry/multi-exit regions, and complex switch-case logic—by analyzing reaching conditions and graph topology.

## Overview of the Restructuring Pipeline

The restructuring process is encapsulated in the `PatternIndependentRestructuring` pipeline stage [[decompiler/pipeline/controlflowanalysis/restructuring.py:24-28]](). It transforms a `ControlFlowGraph` into a `TransitionCFG`, which is then incrementally collapsed into an `AbstractSyntaxTree` (AST).

### The Transformation Flow

1.  **Graph Preparation**: Empty basic blocks are removed, and the CFG is converted into a `TransitionCFG` [[decompiler/pipeline/controlflowanalysis/restructuring.py:46-47]]().
2.  **Forest Initialization**: An `AbstractSyntaxForest` is created, initially containing `CodeNode` objects for every block in the transition graph [[decompiler/pipeline/controlflowanalysis/restructuring.py:48-49]]().
3.  **Cyclic Restructuring**: The algorithm identifies loop heads and uses the `CyclicRegionStructurer` to recover loop nodes (While, Do-While, Endless) [[decompiler/pipeline/controlflowanalysis/restructuring.py:77-85]]().
4.  **Acyclic Restructuring**: The remaining acyclic regions (sequences, if-then-else, switches) are structured using the `AcyclicRegionRestructurer` [[decompiler/pipeline/controlflowanalysis/restructuring.py:87-87]]().
5.  **AST Finalization**: The final restructured graph (now containing a single root node) is converted into a formal `AbstractSyntaxTree` [[decompiler/pipeline/controlflowanalysis/restructuring.py:53-56]]().

### Restructuring Architecture

The following diagram illustrates the relationship between the graph-processing entities and the resulting AST structures.

**Restructuring System Overview**
```mermaid
graph TD
    subgraph "Control Flow Space"
        CFG["ControlFlowGraph"]
        TCFG["TransitionCFG"]
        TB["TransitionBlock"]
    end

    subgraph "Restructuring Logic"
        PIR["PatternIndependentRestructuring"]
        CRS["CyclicRegionStructurer"]
        ARS["AcyclicRegionRestructurer"]
        RF["RegionFinder"]
    end

    subgraph "Syntax Space"
        ASF["AbstractSyntaxForest"]
        AST["AbstractSyntaxTree"]
        Nodes["AST Nodes (SeqNode, LoopNode, etc.)"]
    end

    CFG -->|generate| TCFG
    PIR -->|manages| TCFG
    PIR -->|populates| ASF
    
    CRS -->|identifies| RF
    ARS -->|identifies| RF
    
    TCFG -->|nodes contain| TB
    TB -->|references| Nodes
    
    ASF -->|finalizes to| AST
    
    CRS -.->|collapses cycles| TCFG
    ARS -.->|collapses branches| TCFG
```
Sources: [decompiler/pipeline/controlflowanalysis/restructuring.py:24-87](), [decompiler/structures/graphs/restructuring_graph/transition_cfg.py:10-19]()

## Core Components

### 1. Abstract Syntax Tree Nodes and Forest
The `AbstractSyntaxForest` is a specialized graph structure that allows for the manipulation of AST nodes before they are finalized into a single tree. It tracks sibling reachability and manages the lifecycle of various node types, such as `SeqNode` (sequences), `ConditionNode` (if/else), and `LoopNode` variants.

For details, see [Abstract Syntax Tree Nodes and Forest](#8.1).

### 2. Reaching Conditions and Logic System
Restructuring relies heavily on "Reaching Conditions"—logical expressions that define when a specific block of code is executed. `dewolf` uses a `ConditionHandler` to register these expressions and a logic backend (often Z3) to simplify and compare conditions to determine branch membership.

For details, see [Reaching Conditions and Logic Condition System](#8.2).

### 3. Acyclic and Cyclic Region Restructuring
The restructuring is split into two primary phases:
*   **Cyclic**: Identifies back-edges and transforms them into loop constructs. It handles "abnormal" loops (e.g., those with multiple exits) by introducing break or continue statements.
*   **Acyclic**: Processes the resulting Directed Acyclic Graph (DAG) to recover sequences and conditional branches.

For details, see [Acyclic and Cyclic Region Restructuring](#8.3).

### 4. Condition-Aware Refinement (CAR)
The CAR framework is a late-stage restructuring optimization. It uses Z3-based implication checking to identify missing cases in switch statements or to merge complex conditional chains that were not fully captured by the initial restructuring pass.

For details, see [Condition-Aware Refinement and Switch Recovery](#8.4).

## Data Structure Transition
The following table shows how entities are transformed during this stage:

| From (CFG Entity) | To (AST Entity) | Responsible Class |
| :--- | :--- | :--- |
| `BasicBlock` | `CodeNode` | `TransitionCFG.generate` |
| `Back-edge` | `LoopNode` | `CyclicRegionStructurer` |
| `Branch (True/False)` | `ConditionNode` | `AcyclicRegionRestructurer` |
| `Switch-edge` | `SwitchNode` / `CaseNode` | `AcyclicRegionRestructurer` |
| `Edge Sequence` | `SeqNode` | `AcyclicRegionRestructurer` |

**Code Entity Relationship**
```mermaid
graph LR
    subgraph "Input: CFG"
        B1["BasicBlock (0x400)"]
        B2["BasicBlock (0x410)"]
        E1["TrueCase"]
        E2["FalseCase"]
    end

    subgraph "Processing: TransitionCFG"
        T1["TransitionBlock (T1)"]
        T2["TransitionBlock (T2)"]
    end

    subgraph "Output: AST"
        CN1["CodeNode (stmts)"]
        CN2["CodeNode (stmts)"]
        IFN["ConditionNode"]
    end

    B1 --> T1
    B2 --> T2
    T1 --> CN1
    T2 --> CN2
    CN1 -.-> IFN
    CN2 -.-> IFN
```
Sources: [decompiler/pipeline/controlflowanalysis/restructuring.py:42-58](), [decompiler/structures/ast/syntaxforest.py:8-18]()

## Restructuring Options
The behavior of this stage is controlled by `RestructuringOptions`, which are derived from the global `Options` system [[decompiler/pipeline/controlflowanalysis/restructuring_options.py:16-20]](). Key options include:
*   `reconstruct_switch`: Whether to attempt switch-case recovery [[decompiler/pipeline/controlflowanalysis/restructuring_options.py:24]]().
*   `min_switch_cases`: Minimum number of cases required to form a `SwitchNode` (defaults to 2) [[decompiler/pipeline/controlflowanalysis/restructuring_options.py:26]]().
*   `loop_break_strategy`: How to handle breaks from within switches inside loops (e.g., using a structural variable) [[decompiler/pipeline/controlflowanalysis/restructuring_options.py:27]]().

Sources: [decompiler/pipeline/controlflowanalysis/restructuring.py:1-140](), [decompiler/pipeline/controlflowanalysis/restructuring_options.py:1-33](), [tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring_blackbox.py:1-100]()

---

# Page: Abstract Syntax Tree Nodes and Forest

# Abstract Syntax Tree Nodes and Forest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/extended-pipeline.yml](.github/workflows/extended-pipeline.yml)
- [.github/workflows/pipeline.yml](.github/workflows/pipeline.yml)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/ast_processor.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/ast_processor.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/loop_structuring_rules.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/loop_structuring_rules.py)
- [decompiler/structures/ast/ast_nodes.py](decompiler/structures/ast/ast_nodes.py)
- [decompiler/structures/ast/reachability_graph.py](decompiler/structures/ast/reachability_graph.py)
- [decompiler/structures/ast/syntaxforest.py](decompiler/structures/ast/syntaxforest.py)
- [decompiler/structures/ast/syntaxgraph.py](decompiler/structures/ast/syntaxgraph.py)
- [decompiler/util/insertion_ordered_set.py](decompiler/util/insertion_ordered_set.py)
- [tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring_blackbox.py](tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring_blackbox.py)
- [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py](tests/pipeline/dataflowanalysis/test_dead-code-elimination.py)
- [tests/structures/ast/test_syntaxforest.py](tests/structures/ast/test_syntaxforest.py)
- [tests/structures/ast/test_syntaxgraph.py](tests/structures/ast/test_syntaxgraph.py)
- [tests/structures/ast/test_syntaxtree.py](tests/structures/ast/test_syntaxtree.py)
- [tests/util/test_insertion_ordered_set.py](tests/util/test_insertion_ordered_set.py)

</details>



The Abstract Syntax Tree (AST) layer represents the structured control flow of a function after the restructuring of the Control Flow Graph (CFG). It transitions from a graph of basic blocks to a hierarchical tree of high-level programming constructs like loops, conditionals, and sequences.

## Abstract Syntax Tree Nodes

All nodes in the AST inherit from `BaseAbstractSyntaxTreeNode` [decompiler/structures/ast/ast_nodes.py:38-45](). Every node is associated with a `reaching_condition` (a `LogicCondition`) which defines the logical requirements to execute that node [decompiler/structures/ast/ast_nodes.py:53]().

### Node Hierarchy and Classification

The hierarchy is divided into several functional categories:

| Class | Purpose | Key Attributes |
| :--- | :--- | :--- |
| `CodeNode` | Contains a linear sequence of IR instructions. | `instructions: List[Instruction]` |
| `SeqNode` | A sequence of child nodes executed in order. | `_sorted_children: Tuple[AbstractSyntaxTreeNode]` |
| `ConditionNode` | Represents an `if-then-else` structure. | `condition: LogicCondition`, `true_branch`, `false_branch` |
| `LoopNode` | Base for cyclic structures. | `body: SeqNode`, `condition: LogicCondition` |
| `SwitchNode` | Represents a multi-way branch. | `expression: Expression`, `cases: Tuple[CaseNode]` |
| `CaseNode` | A single branch within a switch. | `constant: Constant`, `break_case: bool` |
| `VirtualRootNode` | Internal root for a syntax tree within a forest. | `child: AbstractSyntaxTreeNode` |

Sources: [decompiler/structures/ast/ast_nodes.py:92-750](), [decompiler/structures/ast/syntaxforest.py:6-17]()

### Node Lifecycle and `clean()`
The `clean()` method is used to standardize the AST by removing redundant nodes or simplifying structures [decompiler/structures/ast/ast_nodes.py:179-181](). For example, `ConditionNode.clean()` handles cases where branches are empty or can be simplified into single-branch `if` statements [decompiler/structures/ast/ast_nodes.py:343-358]().

### Reachability and End Nodes
Nodes provide methods to analyze control flow termination:
*   `get_end_nodes()`: Yields nodes where a subtree can terminate [decompiler/structures/ast/ast_nodes.py:174-178]().
*   `does_end_with_break`: Checks if all paths in a subtree terminate in a `Break()` [decompiler/structures/ast/ast_nodes.py:127-129]().
*   `is_empty`: Returns `True` if the node or its subtree contains no instructions (except for loop/case nodes which are never considered empty) [decompiler/structures/ast/ast_nodes.py:96-104]().

## Abstract Syntax Forest

The `AbstractSyntaxForest` represents a collection of ASTs during the restructuring process. It implements the `AbstractSyntaxInterface` [decompiler/structures/ast/syntaxforest.py:25-26]().

### Forest Manipulation API
The forest provides a high-level API for transforming the graph during restructuring:
*   **Node Insertion**: Methods like `add_seq_node_with_reaching_condition_before` [decompiler/structures/ast/syntaxforest.py:102-104]() and `add_loop_node_before` [decompiler/structures/ast/syntaxforest.py:126]() allow the `PatternIndependentRestructuring` stage to group nodes into higher-level structures.
*   **Switch Refinement**: `add_default_case` [decompiler/structures/ast/syntaxforest.py:137]() and `add_case_nodes_with_one_child` [decompiler/structures/ast/syntaxforest.py:149]() are used to build switch structures incrementally.
*   **Branch Extraction**: `extract_branch_from_condition_node` [decompiler/structures/ast/syntaxforest.py:251]() moves a branch's contents out of a condition node, often used when one branch ends in a `return` or `break`.

### Data Flow: From CFG to Forest
The initial forest is generated from `CodeNode` objects that correspond to the original CFG's `BasicBlock` entities.

**Entity Association Diagram**
```mermaid
graph TD
    subgraph "Control Flow Space"
        BB["BasicBlock [decompiler/structures/graphs/cfg.py]"]
        Edge["CFG Edge [decompiler/structures/graphs/cfg.py]"]
    end

    subgraph "AST Entity Space"
        CN["CodeNode [decompiler/structures/ast/ast_nodes.py]"]
        ASF["AbstractSyntaxForest [decompiler/structures/ast/syntaxforest.py]"]
        RC["LogicCondition [decompiler/structures/logic/logic_condition.py]"]
    end

    BB -- "converted to" --> CN
    Edge -- "becomes" --> RC
    CN -- "added to" --> ASF
    ASF -- "manages" --> CN
```
Sources: [decompiler/structures/ast/syntaxforest.py:49-60](), [decompiler/structures/ast/ast_nodes.py:92-120]()

## Reachability Graph and Sibling Reachability

The `ReachabilityGraph` tracks which `CodeNode` instances can reach others [decompiler/structures/ast/reachability_graph.py:116-121](). This is critical for maintaining correct execution order when restructuring acyclic regions.

### Sibling Reachability
When nodes are grouped under a `SeqNode`, the `SiblingReachability` class determines the valid topological orderings [decompiler/structures/ast/reachability_graph.py:16-19]().
*   **Computation**: It uses the `ReachabilityGraph` to check if any `CodeNode` inside one sibling reaches any `CodeNode` inside another [decompiler/structures/ast/reachability_graph.py:37-51]().
*   **Sorting**: The `sorted_nodes()` method uses `networkx.topological_sort` to determine the sequence order [decompiler/structures/ast/reachability_graph.py:99-104]().

### Fall-through and Switch Dependencies
The `CaseDependencyGraph` manages reachability specifically for switch cases, accounting for C-style fall-through behavior where one case flows into the next [decompiler/structures/ast/reachability_graph.py:228-232]().

**Reachability Data Flow**
```mermaid
graph LR
    subgraph "Reachability Analysis"
        RG["ReachabilityGraph [decompiler/structures/ast/reachability_graph.py]"]
        SR["SiblingReachability [decompiler/structures/ast/reachability_graph.py]"]
        CDG["CaseDependencyGraph [decompiler/structures/ast/reachability_graph.py]"]
    end

    subgraph "AST Structures"
        SN["SeqNode [decompiler/structures/ast/ast_nodes.py]"]
        SWN["SwitchNode [decompiler/structures/ast/ast_nodes.py]"]
    end

    RG -- "provides code-node paths" --> SR
    SR -- "sorts children for" --> SN
    RG -- "detects fall-through" --> CDG
    CDG -- "validates cases for" --> SWN
```
Sources: [decompiler/structures/ast/reachability_graph.py:16-250](), [decompiler/structures/ast/ast_nodes.py:566-575]()

## Processor and Refinement
The `Processor` class in `ast_processor.py` provides utility methods to refine the forest after structural changes:
*   `_extract_conditional_breaks()`: Identifies `if (cond) { break; }` patterns and simplifies the surrounding logic [decompiler/pipeline/controlflowanalysis/restructuring_commons/ast_processor.py:58-64]().
*   `_combine_break_nodes()`: Merges multiple conditional breaks at the start or end of a sequence into a single condition [decompiler/pipeline/controlflowanalysis/restructuring_commons/ast_processor.py:79-83]().
*   `_update_condition_for_nodes_reachable_from_break()`: Adjusts the `reaching_condition` of subsequent nodes in a sequence to account for the fact that they are only reached if a preceding `break` was *not* taken [decompiler/pipeline/controlflowanalysis/restructuring_commons/ast_processor.py:111-120]().

Sources: [decompiler/pipeline/controlflowanalysis/restructuring_commons/ast_processor.py:14-121]()

---

# Page: Reaching Conditions and Logic Condition System

# Reaching Conditions and Logic Condition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/pipeline/dataflowanalysis/dead_path_elimination.py](decompiler/pipeline/dataflowanalysis/dead_path_elimination.py)
- [decompiler/structures/ast/condition_symbol.py](decompiler/structures/ast/condition_symbol.py)
- [decompiler/structures/graphs/nxgraph.py](decompiler/structures/graphs/nxgraph.py)
- [decompiler/structures/logic/custom_logic.py](decompiler/structures/logic/custom_logic.py)
- [decompiler/structures/logic/interface_decorators.py](decompiler/structures/logic/interface_decorators.py)
- [decompiler/structures/logic/logic_condition.py](decompiler/structures/logic/logic_condition.py)
- [decompiler/structures/logic/logic_interface.py](decompiler/structures/logic/logic_interface.py)
- [decompiler/structures/logic/z3_implementations.py](decompiler/structures/logic/z3_implementations.py)
- [decompiler/structures/logic/z3_logic.py](decompiler/structures/logic/z3_logic.py)
- [decompiler/structures/pseudo/delogic_logic.py](decompiler/structures/pseudo/delogic_logic.py)
- [decompiler/structures/pseudo/logic.py](decompiler/structures/pseudo/logic.py)
- [decompiler/structures/pseudo/z3_logic.py](decompiler/structures/pseudo/z3_logic.py)
- [tests/structures/graphs/test_graph_interface.py](tests/structures/graphs/test_graph_interface.py)
- [tests/structures/logic/test_custom_logic.py](tests/structures/logic/test_custom_logic.py)
- [tests/structures/logic/test_logic_condition.py](tests/structures/logic/test_logic_condition.py)
- [tests/structures/logic/test_z3_logic.py](tests/structures/logic/test_z3_logic.py)
- [tests/structures/logic/test_z3_logic_converter.py](tests/structures/logic/test_z3_logic_converter.py)
- [tests/structures/pseudo/test_delogic_converter.py](tests/structures/pseudo/test_delogic_converter.py)
- [tests/structures/pseudo/test_z3_converter.py](tests/structures/pseudo/test_z3_converter.py)

</details>



The logic condition system in **dewolf** is responsible for representing, simplifying, and reasoning about the boolean expressions that govern control flow. It provides a bridge between the high-level logic used during AST restructuring (reaching conditions) and the underlying SMT solvers or custom logic engines.

## LogicCondition and Normal Forms

The `LogicCondition` class is the primary interface for boolean formulas. It supports standard logical operations and ensures that conditions can be transformed into specific normal forms required by restructuring algorithms.

### Implementation and Simplification
`LogicCondition` wraps an underlying logic implementation (e.g., Z3 or a custom engine) and provides properties to inspect the structure of the formula.

*   **CNF/DNF Transformation**: Algorithms like `to_cnf()` and `to_dnf()` convert formulas into Conjunctive Normal Form or Disjunctive Normal Form [decompiler/structures/logic/logic_interface.py:182-188]().
*   **Simplification**: The `simplify_to_shortest` method (often used via decorators) attempts to find the most readable representation of a condition for code generation [decompiler/structures/logic/logic_condition.py:175-195]().
*   **Decorators**: The `ensure_cnf` decorator is used to automatically maintain CNF state across operations [decompiler/structures/logic/interface_decorators.py:9-15]().

### Data Flow: Condition Transformation
The following diagram shows how a raw `Condition` from the Pseudo IR is transformed into a `LogicCondition` for analysis.

**Logic Transformation Pipeline**
```mermaid
graph TD
    subgraph "Pseudo IR Space"
        A["Condition (OperationType.equal, ...)"]
    end

    subgraph "Logic System"
        B["Z3Converter.convert()"]
        C["LogicCondition (Wrapper)"]
        D["Z3Implementation / CustomLogic"]
    end

    subgraph "AST Restructuring"
        E["Reaching Conditions"]
    end

    A --> B
    B --> C
    C --> D
    D --> C
    C --> E
```
Sources: [decompiler/structures/pseudo/z3_logic.py:53-85](), [decompiler/structures/logic/logic_condition.py:11-25](), [decompiler/structures/logic/logic_interface.py:73-82]()

## ConditionHandler and Symbol Management

The `ConditionHandler` manages the mapping between logical symbols (abstract boolean variables like `x1`, `x2`) and the actual IR expressions they represent.

### Key Components
*   **Symbol Registration**: As the decompiler encounters branches, it registers the branch conditions as symbols in the `ConditionHandler` [decompiler/structures/ast/condition_symbol.py:129-138]().
*   **Deduplication**: The handler ensures that equivalent IR expressions map to the same logical symbol to prevent redundant logic [decompiler/structures/ast/condition_symbol.py:115-118]().
*   **CaseNodeProperties**: Used during switch recovery to associate a logical symbol with a specific comparison (e.g., `var == constant`) [decompiler/structures/ast/condition_symbol.py:67-80]().
*   **SwitchHandler**: A specialized component that tracks "zero-case" conditions and potential switch expressions to assist in structured switch recovery [decompiler/structures/ast/condition_symbol.py:121-125]().

Sources: [decompiler/structures/ast/condition_symbol.py:67-140]()

## Logic Backends: Z3 vs. Custom

**dewolf** supports multiple backends for logic operations, allowing a trade-off between absolute precision (Z3) and performance/simplicity (Custom).

### Z3LogicCondition
Uses the Z3 SMT solver. It is the most powerful backend, capable of proving implications and satisfiability for complex bit-vector arithmetic [decompiler/structures/logic/z3_implementations.py:34-48]().
*   **Implication**: `does_imply(cond1, cond2)` uses Z3 to check if `cond1` logically necessitates `cond2` [decompiler/structures/logic/z3_implementations.py:134-136]().
*   **Conversion**: `Z3Converter` translates `DataflowObject` hierarchies into `z3.BoolRef` or `z3.BitVecRef` [decompiler/structures/pseudo/z3_logic.py:53-61]().

### CustomLogicCondition
A lighter-weight backend used when full SMT solving is not required. It relies on a internal `World` and `WorldObject` system for simpler rule-based simplifications [decompiler/structures/logic/custom_logic.py:23-32]().

### Logic Backend Hierarchy
The following diagram bridges the abstract interfaces to the concrete solver implementations.

**Logic Backend Implementation Map**
```mermaid
classDiagram
    class LogicInterface {
        <<interface>>
        +__and__(other)
        +__or__(other)
        +__invert__()
    }
    class ConditionInterface {
        <<abstract>>
        +to_cnf()
        +to_dnf()
        +simplify()
    }
    class Z3LogicCondition {
        -_condition: BoolRef
        +does_imply()
    }
    class CustomLogicCondition {
        -_variable: WorldObject
        +simplify()
    }
    class Z3Implementation {
        +z3_to_cnf()
        +is_equal()
    }

    LogicInterface <|-- ConditionInterface
    ConditionInterface <|-- Z3LogicCondition
    ConditionInterface <|-- CustomLogicCondition
    Z3LogicCondition --> Z3Implementation : uses
```
Sources: [decompiler/structures/logic/logic_interface.py:14-160](), [decompiler/structures/logic/z3_logic.py:18-26](), [decompiler/structures/logic/custom_logic.py:23-32](), [decompiler/structures/logic/z3_implementations.py:34-48]()

## PseudoLogicInterface

The `PseudoLogicInterface` extends the logic system to handle conditions that contain actual IR expressions rather than just abstract symbols.

*   **Z3Converter**: Implements the conversion logic to turn `BinaryOperation`, `UnaryOperation`, and `Variable` objects into Z3 bit-vectors [decompiler/structures/pseudo/z3_logic.py:53-115]().
*   **Satisfiability**: The `check()` method interfaces with the Z3 solver to return `SAT`, `UNSAT`, or `UNKNOWN` for a given set of terms [decompiler/structures/pseudo/z3_logic.py:159-172]().
*   **Sort Management**: `_ensure_same_sort` and `_ensure_bitvec_sort` handle the complexities of mixing boolean logic with bit-vector arithmetic (e.g., treating a 1-bit bit-vector as a boolean) [decompiler/structures/pseudo/z3_logic.py:117-144]().

Sources: [decompiler/structures/pseudo/z3_logic.py:53-172](), [decompiler/structures/pseudo/logic.py:16-37]()

---

# Page: Acyclic and Cyclic Region Restructuring

# Acyclic and Cyclic Region Restructuring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/pipeline/controlflowanalysis/restructuring_commons/acyclic_restructuring.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/acyclic_restructuring.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/ast_processor.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/ast_processor.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/base_class_car.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/base_class_car.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_intersecting_constants.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_intersecting_constants.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/switch_extractor.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/switch_extractor.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/cyclic_restructuring.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/cyclic_restructuring.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/loop_structuring_rules.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/loop_structuring_rules.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/__init__.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/__init__.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/acyclic_region_finder.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/acyclic_region_finder.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/cyclic_region_finder.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/cyclic_region_finder.py)
- [decompiler/structures/ast/syntaxgraph.py](decompiler/structures/ast/syntaxgraph.py)
- [tests/pipeline/controlflowanalysis/restructuring_commons/test_loop_structurer.py](tests/pipeline/controlflowanalysis/restructuring_commons/test_loop_structurer.py)

</details>



This page details the mechanisms used by `dewolf` to transform a structured `TransitionCFG` into an `AbstractSyntaxForest`. The process is split into two primary methodologies: **Acyclic Restructuring** (handling branching and sequences) and **Cyclic Restructuring** (recovering loops and handling abnormal control flow).

## Overview of the Restructuring Pipeline

The restructuring process operates on a `TransitionCFG`, which contains `TransitionBlock` nodes. These blocks wrap `AbstractSyntaxTreeNode` entities. The goal is to collapse the graph until only a single root AST node remains.

| Component | Responsibility | Key Classes |
| :--- | :--- | :--- |
| **Region Finder** | Identifies subgraphs that can be collapsed into a single AST structure. | `AcyclicRegionFinder`, `CyclicRegionFinder` |
| **Acyclic Restructurer** | Handles sequences, `if-else` conditions, and `switch` statements. | `AcyclicRegionRestructurer`, `ConditionBasedRefinement` |
| **Cyclic Restructurer** | Handles loops, including abnormal entries (multi-entry) and exits. | `CyclicRegionStructurer`, `LoopStructurer` |
| **AST Processor** | Post-processes recovered ASTs to simplify breaks, continues, and returns. | `AcyclicProcessor`, `Processor` |

Sources: [decompiler/pipeline/controlflowanalysis/restructuring_commons/acyclic_restructuring.py:23-38](), [decompiler/pipeline/controlflowanalysis/restructuring_commons/cyclic_restructuring.py:19-35]()

## Acyclic Region Restructuring

Acyclic restructuring is driven by the `AcyclicRegionRestructurer`. It iteratively finds restructurable regions using a strategy-based `AcyclicRegionFinder` and collapses them into `SeqNode`, `ConditionNode`, or `SwitchNode` structures.

### Region Finding Strategy
The `AcyclicRegionFinderFactory` [decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/acyclic_region_finder.py:22-29]() provides two strategies:
1.  **DREAM**: Based on the "DREAM" decompiler paper, identifying regions using dominance [decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/acyclic_region_finder.py:89-101]().
2.  **Improved DREAM**: An optimization that attempts to find smaller sub-regions within a dominance region by identifying "exit nodes" that separate the region into smaller sets [decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/acyclic_region_finder.py:104-130]().

### The Restructuring Flow
1.  **Graph Slice**: For a identified region, a `GraphSlice` is computed to isolate the relevant nodes [decompiler/pipeline/controlflowanalysis/restructuring_commons/acyclic_restructuring.py:59-59]().
2.  **Reaching Conditions**: `compute_reaching_conditions` determines the logic required to reach each block [decompiler/pipeline/controlflowanalysis/restructuring_commons/acyclic_restructuring.py:61-61]().
3.  **Initial AST Construction**: The `AbstractSyntaxForest` creates an initial sequence of nodes based on reachability [decompiler/pipeline/controlflowanalysis/restructuring_commons/acyclic_restructuring.py:64-64]().
4.  **Refinement**: The initial AST is refined through:
    *   `ConditionBasedRefinement`: Recovers `if-else` structures [decompiler/pipeline/controlflowanalysis/restructuring_commons/acyclic_restructuring.py:94-94]().
    *   `ConditionAwareRefinement`: Recovers `switch` statements by analyzing constants and logic implications [decompiler/pipeline/controlflowanalysis/restructuring_commons/acyclic_restructuring.py:97-97]().

### Acyclic Data Flow Diagram
This diagram shows how `TransitionCFG` nodes are processed into `AbstractSyntaxTreeNode` structures.

```mermaid
graph TD
    subgraph "Transition Graph Space"
        T_CFG["TransitionCFG"]
        T_Block["TransitionBlock"]
        G_Slice["GraphSlice"]
    end

    subgraph "Logic & AST Space"
        RC["compute_reaching_conditions()"]
        ASF["AbstractSyntaxForest"]
        CBR["ConditionBasedRefinement"]
        CAR["ConditionAwareRefinement"]
    end

    T_CFG -->|"AcyclicRegionFinder"| T_Block
    T_Block --> G_Slice
    G_Slice --> RC
    RC -->|"construct_initial_ast_for_region"| ASF
    ASF --> CBR
    CBR --> CAR
    CAR -->|"collapse_region"| T_CFG
```
Sources: [decompiler/pipeline/controlflowanalysis/restructuring_commons/acyclic_restructuring.py:40-73](), [decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/acyclic_region_finder.py:31-42]()

---

## Cyclic Region Restructuring

The `CyclicRegionStructurer` handles loops. It first identifies the loop body and then treats the body as an acyclic region to be structured before wrapping it in a loop node.

### Abnormal Loop Handling
The `CyclicRegionFinderDream` handles two complex scenarios:
*   **Abnormal Entry**: Loops with multiple entry points. The `AbnormalEntryRestructurer` uses node duplication or state variables to transform these into natural loops [decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/cyclic_region_finder.py:63-65]().
*   **Abnormal Exit**: Loops with multiple exits. The `AbnormalExitRestructurer` unifies exits to a single successor [decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/cyclic_region_finder.py:68-70]().

### Loop Structuring Rules
Once a cyclic region is identified, the `LoopStructurer` applies rules to determine the loop type:

| Rule Class | Target Structure | Condition |
| :--- | :--- | :--- |
| `WhileLoopRule` | `while(cond) { ... }` | Endless loop where the first child is a `break` condition [decompiler/pipeline/controlflowanalysis/restructuring_commons/loop_structuring_rules.py:32-46](). |
| `DoWhileLoopRule` | `do { ... } while(cond)` | Endless loop where the last child is a `break` condition [decompiler/pipeline/controlflowanalysis/restructuring_commons/loop_structuring_rules.py:76-88](). |
| `SequenceRule` | `SeqNode` | A loop that only executes once (ends with an unconditional break) [decompiler/pipeline/controlflowanalysis/restructuring_commons/loop_structuring_rules.py:149-166](). |

### Cyclic Restructuring Logic
```mermaid
graph TD
    Start["CyclicRegionStructurer.restructure(head)"]
    Finder["CyclicRegionFinder.find()"]
    EntryRes["AbnormalEntryRestructurer"]
    ExitRes["AbnormalExitRestructurer"]
    AcyclicRes["AcyclicRegionRestructurer (on body)"]
    LoopRefine["LoopStructurer.refine_loop()"]
    
    Start --> Finder
    Finder --> EntryRes
    EntryRes --> ExitRes
    ExitRes --> AcyclicRes
    AcyclicRes --> LoopRefine
    LoopRefine -->|"collapse_region"| End["Updated TransitionCFG"]
```
Sources: [decompiler/pipeline/controlflowanalysis/restructuring_commons/cyclic_restructuring.py:36-57](), [decompiler/pipeline/controlflowanalysis/restructuring_commons/region_finder/cyclic_region_finder.py:52-60]()

---

## Condition-Aware Refinement (CAR)

`ConditionAwareRefinement` (CAR) is a specialized framework for recovering `SwitchNode` structures from complex conditional branches. Unlike simple pattern matching, it uses the `LogicCondition` system (often backed by Z3) to prove that certain conditions are mutually exclusive or cover a range of constants.

### CAR Pipeline
The refinement follows a specific sequence of stages:
1.  **InitialSwitchNodeConstructor**: Creates `SwitchNode` from obvious equality checks [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement.py:34-34]().
2.  **MissingCaseFinderCondition**: Identifies `ConditionNode` branches that can be integrated as new cases into an existing switch [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement.py:35-35]().
3.  **SwitchExtractor**: Pulls `SwitchNode` out of `ConditionNode` branches if the condition is redundant for the switch logic [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement.py:36-36]().
4.  **MissingCaseFinderSequence**: Merges sequential code blocks into a switch if they are guarded by conditions related to the switch expression [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement.py:37-37]().

### Key Utility: SwitchExtractor
The `SwitchExtractor` [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/switch_extractor.py:12-14]() is critical for cleaning up nested structures. It checks if a `branch_condition` is redundant for a `SwitchNode` using `_condition_is_redundant_for_switch_node` [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/switch_extractor.py:42-44](). If redundant, it replaces the parent `ConditionNode` with the `SwitchNode` directly [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/switch_extractor.py:49-65]().

Sources: [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement.py:30-48](), [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/base_class_car.py:58-65]()

---

## AST Processor Utilities

After restructuring, the `Processor` class and its subclasses (`AcyclicProcessor`) perform structural cleanup.

### Key Processing Functions
*   **`_extract_conditional_interruption`**: Finds `ConditionNode` branches ending in `break`, `return`, or `continue` and pulls the non-interruption branch out to reduce nesting [decompiler/pipeline/controlflowanalysis/restructuring_commons/ast_processor.py:20-34]().
*   **`_combine_cascading_breaks`**: Merges multiple `if(cond) break;` statements into a single `if(cond1 || cond2) break;` [decompiler/pipeline/controlflowanalysis/restructuring_commons/ast_processor.py:35-47]().
*   **`_combine_break_nodes`**: Uses `SiblingReachability` to identify `ConditionNode` siblings that only contain breaks and combines them [decompiler/pipeline/controlflowanalysis/restructuring_commons/ast_processor.py:79-89]().

### Sibling Reachability
The `SiblingReachability` class [decompiler/structures/ast/reachability_graph.py:17-17]() (queried via `AbstractSyntaxInterface.get_sibling_reachability_of_children_of`) provides a graph-based view of which nodes in a `SeqNode` can reach others. This is used to ensure that moving or combining nodes does not violate the original control flow [decompiler/pipeline/controlflowanalysis/restructuring_commons/ast_processor.py:92-101]().

Sources: [decompiler/pipeline/controlflowanalysis/restructuring_commons/ast_processor.py:14-18](), [decompiler/structures/ast/syntaxgraph.py:107-113]()

---

# Page: Condition-Aware Refinement and Switch Recovery

# Condition-Aware Refinement and Switch Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/pipeline/controlflowanalysis/restructuring_commons/acyclic_restructuring.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/acyclic_restructuring.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/base_class_car.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/base_class_car.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/initial_switch_node_constructer.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/initial_switch_node_constructer.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_condition.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_condition.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_intersecting_constants.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_intersecting_constants.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_sequence.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_sequence.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/switch_extractor.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/switch_extractor.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_based_refinement.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_based_refinement.py)
- [tests/pipeline/controlflowanalysis/restructuring_commons/test_condition_aware_refinement.py](tests/pipeline/controlflowanalysis/restructuring_commons/test_condition_aware_refinement.py)
- [tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring.py](tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring.py)

</details>



The Condition-Aware Refinement (CAR) framework is a specialized stage within the Pattern-Independent Restructuring process. Its primary purpose is to recover high-level `SwitchNode` structures from complex acyclic regions by analyzing `LogicCondition` implications and identifying missing case candidates that were not captured during initial Control Flow Graph (CFG) lifting.

CAR operates on the `AbstractSyntaxForest` and utilizes Z3-based implication checking to determine if specific branch conditions or sequence siblings logically belong to a switch statement based on a common expression.

## CAR Pipeline Architecture

The CAR framework is implemented as a sequence of specialized refinement stages defined in `ConditionAwareRefinement.REFINEMENT_PIPELINE` [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement.py:33-38](). It is executed during acyclic restructuring after initial condition-based refinement [decompiler/pipeline/controlflowanalysis/restructuring_commons/acyclic_restructuring.py:95-97]().

### The Refinement Pipeline

| Stage | Class | Responsibility |
| :--- | :--- | :--- |
| **Initial Construction** | `InitialSwitchNodeConstructor` | Identifies primary switch structures and creates initial `SwitchNode` objects. |
| **Condition Recovery** | `MissingCaseFinderCondition` | Recovers switch cases hidden inside `ConditionNode` branches. |
| **Extraction** | `SwitchExtractor` | Extracts `SwitchNode` from redundant `ConditionNode` or `SeqNode` wrappers. |
| **Sequence Recovery** | `MissingCaseFinderSequence` | Identifies siblings in a `SeqNode` that logically function as switch cases. |

### Data Flow and Code Entity Mapping

The following diagram illustrates how CAR bridges the gap between raw `LogicCondition` logic and structured `SwitchNode` entities.

**Diagram: CAR Entity Mapping**
```mermaid
graph TD
    subgraph "Logic Space"
        LC["LogicCondition (reaching_condition)"]
        PLC["PseudoLogicCondition (Z3)"]
    end

    subgraph "CAR Framework"
        CAR["ConditionAwareRefinement"]
        MCF["MissingCaseFinder (Base Class)"]
        SE["SwitchExtractor"]
    end

    subgraph "AST Space"
        SN["SwitchNode"]
        CN["CaseNode"]
        SQ["SeqNode"]
        COND["ConditionNode"]
    end

    LC -->|Converted via| PLC
    PLC -->|Implication Check| MCF
    MCF -->|Identifies| SN
    SE -->|Lifts from| SQ
    SE -->|Lifts from| COND
    SN -->|Contains| CN
```
**Sources:** [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement.py:30-48](), [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/base_class_car.py:58-65](), [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/switch_extractor.py:12-22]()

---

## Switch Node Construction

The `InitialSwitchNodeConstructor` (and its helper `SwitchNodeProcessor`) is responsible for the first pass of switch recovery. It evaluates `SwitchNodeCandidate` objects to ensure they meet reachability and complexity requirements.

### SwitchNodeProcessor Logic
1.  **Reachability Cleanup**: Removes reachability edges between case candidates that have no common constants, as their relative order is irrelevant [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/initial_switch_node_constructer.py:85-97]().
2.  **Conflict Resolution**: Uses a `Graph` where edges represent "interfering cases" (cases that cannot coexist in the same switch) to determine the optimal set of cases to include [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/initial_switch_node_constructer.py:112-124]().
3.  **Nesting Control**: Prevents the creation of overly nested switch-case logic [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/initial_switch_node_constructer.py:76-76]().

**Sources:** [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/initial_switch_node_constructer.py:36-83]()

---

## Missing Case Identification

Missing cases are identified using two primary strategies: `MissingCaseFinderCondition` and `MissingCaseFinderSequence`. Both inherit from `MissingCaseFinder` and use Z3 to check if a candidate's condition implies the switch's reaching condition.

### Condition-Based Recovery
`MissingCaseFinderCondition` looks for patterns where one branch of a `ConditionNode` contains a `SwitchNode` and the other branch's condition matches the switch's expression [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_condition.py:23-28]().

### Sequence-Based Recovery
`MissingCaseFinderSequence` analyzes `SeqNode` children. It attempts to combine multiple `SwitchNode` siblings that share the same expression and identifies non-switch siblings that logically belong to a neighboring switch [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_sequence.py:22-28]().

### Z3 Implication Checking
The core logic for case insertion relies on `_condition_is_redundant_for_switch_node`. It converts `LogicCondition` objects into `PseudoLogicCondition` (Z3) to verify that a candidate condition is logically encompassed by the switch's execution path [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/base_class_car.py:131-142]().

**Diagram: Missing Case Logic Flow**
```mermaid
flowchart TD
    Start["Find Missing Cases"] --> LoopNodes["Iterate Post-Order Nodes"]
    LoopNodes --> IsCond{"Is ConditionNode?"}
    IsCond -- Yes --> MCF_Cond["MissingCaseFinderCondition"]
    IsCond -- No --> IsSeq{"Is SeqNode?"}
    IsSeq -- Yes --> MCF_Seq["MissingCaseFinderSequence"]
    
    MCF_Cond --> Z3Check["Z3 Implication Check: does_imply()"]
    MCF_Seq --> Z3Check
    
    Z3Check -- "True" --> ValidExpr{"Same Expression?"}
    ValidExpr -- Yes --> InsertCase["Insert CaseNode into SwitchNode"]
    InsertCase --> UpdateForest["Update AbstractSyntaxForest"]
```
**Sources:** [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_condition.py:31-43](), [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_sequence.py:41-61](), [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/base_class_car.py:121-122]()

---

## Intersecting Constants Recovery

`MissingCaseFinderIntersectingConstants` handles complex scenarios where a new case candidate shares constants with existing cases in a `SwitchNode`.

*   **Before Insertion**: If the candidate reaches the switch, its constants are inserted as the first fallthrough cases [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_intersecting_constants.py:45-47]().
*   **After Insertion**: If the candidate is reached by the switch, it is appended to the end of a fallthrough block [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_intersecting_constants.py:48-49]().
*   **Resorting**: The system uses `__resort_cases` to maintain logical correctness when inserting intersecting constants [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_intersecting_constants.py:105-105]().

**Sources:** [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_intersecting_constants.py:29-52]()

---

## Condition-Based Refinement (CBR) Interaction

CAR works in tandem with `ConditionBasedRefinement`. While CAR focuses on `SwitchNode` recovery, CBR handles the clustering of `ConditionNode` structures into `if-else` chains.

### CBR Logic Graph
CBR uses a `DiGraph` (logic_graph) to represent logic formulas, clauses, and symbols [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_based_refinement.py:114-115](). It identifies symbols that appear in multiple formulas to group siblings into logical branches [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_based_refinement.py:117-137]().

| Entity | Role |
| :--- | :--- |
| `Formula` | Wraps an AST node and its `reaching_condition` [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_based_refinement.py:20-27](). |
| `Clause` | A component of a formula in CNF form [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_based_refinement.py:64-71](). |
| `Symbol` | A logic symbol (e.g., variable state) used for grouping [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_based_refinement.py:83-89](). |

**Sources:** [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_based_refinement.py:92-115](), [decompiler/pipeline/controlflowanalysis/restructuring_commons/acyclic_restructuring.py:94-100]()

---

# Page: AST Refinement Stages

# AST Refinement Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/pipeline/controlflowanalysis/instruction_length_handler.py](decompiler/pipeline/controlflowanalysis/instruction_length_handler.py)
- [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py](decompiler/pipeline/controlflowanalysis/readability_based_refinement.py)
- [decompiler/pipeline/controlflowanalysis/variable_name_generation.py](decompiler/pipeline/controlflowanalysis/variable_name_generation.py)
- [decompiler/util/default.json](decompiler/util/default.json)
- [tests/pipeline/controlflowanalysis/test_readability_based_refinement.py](tests/pipeline/controlflowanalysis/test_readability_based_refinement.py)
- [tests/pipeline/controlflowanalysis/test_variable_name_generation.py](tests/pipeline/controlflowanalysis/test_variable_name_generation.py)

</details>



The **AST Refinement Stages** represent the final phase of the decompilation pipeline. After the `PatternIndependentRestructuring` stage transforms the Control Flow Graph (CFG) into an initial Abstract Syntax Tree (AST), these stages polish the resulting code for human readability. This includes recovering high-level loop constructs (like `for` loops), simplifying complex arithmetic expressions, and generating meaningful variable names.

### AST Stage Overview

The `DecompilerPipeline` executes these stages in a specific sequence to ensure that structural recovery precedes cosmetic refinements.

| Stage Class | Responsibility | Key File |
| :--- | :--- | :--- |
| `ReadabilityBasedRefinement` | Recovers `for` loops and eliminates guarded `do-while` patterns. | [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:17-143]() |
| `ExpressionSimplificationAst` | Applies rule-based algebraic simplifications to AST expressions. | [decompiler/pipeline/controlflowanalysis/expression_simplification.py:1-10]() |
| `InstructionLengthHandler` | Splits overly complex nested expressions into multiple assignments. | [decompiler/pipeline/controlflowanalysis/instruction_length_handler.py:6-24]() |
| `VariableNameGeneration` | Renames variables using schemes like Hungarian notation. | [decompiler/pipeline/controlflowanalysis/variable_name_generation.py:143-166]() |
| `LoopNameGenerator` | Assigns standard names (e.g., `i`, `j`, `k`) to loop iterators. | [decompiler/util/default.json:1-10]() |

### System Flow: From Restructured AST to Refined Code

The following diagram illustrates how the `DecompilerTask` transitions through the refinement stages.

**AST Refinement Workflow**
```mermaid
graph TD
    subgraph "AST_STAGES Pipeline"
        A["Restructured AST"] --> B["ReadabilityBasedRefinement"]
        B --> C["ExpressionSimplificationAst"]
        C --> D["InstructionLengthHandler"]
        D --> E["VariableNameGeneration"]
        E --> F["Refined AST"]
    end

    subgraph "Code Entity Space"
        B -- "Transforms" --> B1["WhileLoopNode -> ForLoopNode"]
        C -- "Uses" --> C1["Rule-based Engine"]
        D -- "Generates" --> D1["Temporary Variables"]
        E -- "Applies" --> E1["HungarianScheme"]
    end
```
Sources: [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:47-57](), [decompiler/pipeline/controlflowanalysis/variable_name_generation.py:143-152]()

---

### Readability-Based Refinement: Loop Recovery
The `ReadabilityBasedRefinement` stage focuses on structural improvements that cannot be easily determined during initial restructuring. Its primary component, the `WhileLoopReplacer`, analyzes `WhileLoopNode` instances to see if they follow the pattern of a `for` loop (initialization, condition, and modification).

*   **Loop Transformation**: Converts `WhileLoopNode` to `ForLoopNode` by identifying continuation instructions and variable initializations [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:75-112]().
*   **Guarded Loops**: Detects `if` statements wrapping `do-while` loops and collapses them into standard `while` loops if the conditions match [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:31-45]().

For details, see [Readability-Based Refinement: Loop Recovery](#9.1).

### Expression Simplification Rules
Expression simplification is performed both on the CFG and the AST. The `ExpressionSimplificationAst` stage uses a rule-based framework to reduce the complexity of mathematical and logical expressions.

*   **Rules**: Includes `constant_folding`, `simplify_trivial_arithmetic`, and `collapse_nested_constants` [decompiler/pipeline/controlflowanalysis/expression_simplification.py:1-10]().
*   **Goal**: To turn compiler-generated idioms (like `x + 1 - 1`) back into their simplest forms (`x`).

For details, see [Expression Simplification Rules](#9.2).

### Variable and Loop Name Generation
Once the structure is finalized, the decompiler assigns names to variables.

*   **VariableNameGeneration**: Supports multiple naming conventions. The `HungarianScheme` generates names based on the variable's type (e.g., `iVar1` for an integer, `fVar1` for a float) [decompiler/pipeline/controlflowanalysis/variable_name_generation.py:55-89]().
*   **InstructionLengthHandler**: If an expression remains too complex for a single line (exceeding `max_assignment_complexity`), this stage breaks it down by introducing temporary variables [decompiler/pipeline/controlflowanalysis/instruction_length_handler.py:114-124]().

**Naming and Complexity Mapping**
```mermaid
graph LR
    subgraph "Naming Logic"
        VNG["VariableNameGeneration"]
        HS["HungarianScheme"]
        VNG --> HS
    end

    subgraph "Complexity Logic"
        ILH["InstructionLengthHandler"]
        TS["TargetSimplifier"]
        ILH --> TS
    end

    HS -- "Renames" --> V["Variable Entity"]
    TS -- "Splits" --> I["Assignment Entity"]
```
Sources: [decompiler/pipeline/controlflowanalysis/variable_name_generation.py:143-166](), [decompiler/pipeline/controlflowanalysis/instruction_length_handler.py:97-113]()

For details, see [Variable and Loop Name Generation](#9.3).

---
**Child Pages:**
- [Readability-Based Refinement: Loop Recovery](#9.1)
- [Expression Simplification Rules](#9.2)
- [Variable and Loop Name Generation](#9.3)

---

# Page: Readability-Based Refinement: Loop Recovery

# Readability-Based Refinement: Loop Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/pipeline/controlflowanalysis/__init__.py](decompiler/pipeline/controlflowanalysis/__init__.py)
- [decompiler/pipeline/controlflowanalysis/loop_name_generator.py](decompiler/pipeline/controlflowanalysis/loop_name_generator.py)
- [decompiler/pipeline/controlflowanalysis/loop_utility_methods.py](decompiler/pipeline/controlflowanalysis/loop_utility_methods.py)
- [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py](decompiler/pipeline/controlflowanalysis/readability_based_refinement.py)
- [decompiler/pipeline/default.py](decompiler/pipeline/default.py)
- [decompiler/util/default.json](decompiler/util/default.json)
- [tests/pipeline/controlflowanalysis/test_loop_name_generator.py](tests/pipeline/controlflowanalysis/test_loop_name_generator.py)
- [tests/pipeline/controlflowanalysis/test_readability_based_refinement.py](tests/pipeline/controlflowanalysis/test_readability_based_refinement.py)

</details>



The `ReadabilityBasedRefinement` stage is a critical post-restructuring phase in the `AST_STAGES` pipeline [decompiler/pipeline/default.py:47-47](). Its primary objective is to transform logically correct but low-level control flow structures (like `WhileLoopNode` or guarded `DoWhileLoopNode`) into more idiomatic high-level constructs, such as `ForLoopNode`. This transformation relies on dataflow analysis to identify loop counters, initialization sites, and modification increments.

## Loop Recovery Lifecycle

The recovery process is primarily managed by the `WhileLoopReplacer` class [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:47-57](). It traverses the Abstract Syntax Tree (AST) and evaluates loop candidates based on complexity thresholds and variable usage patterns.

### For-Loop Recovery Logic
The transformation from a `WhileLoopNode` to a `ForLoopNode` follows a specific sequence of checks and extractions:

1.  **Topological Traversal**: The replacer iterates through while-loops in topological order [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:89-89]().
2.  **Complexity Validation**: It checks if the condition complexity exceeds the `max_condition_complexity_for_loop_recovery` threshold [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:97-98]().
3.  **Variable Analysis**: For each variable in the loop condition, the engine searches for:
    *   **Continuation Instruction**: A definition of the variable inside the loop body that acts as an increment/modification [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:101-102]().
    *   **Initialization**: A definition of the variable that reaches the loop entry [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:103-104]().
4.  **Substitution**: If valid components are found, the `WhileLoopNode` is replaced with a `ForLoopNode`, moving the initialization to the `declaration` field and the continuation to the `modification` field [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:126-140]().

### Guarded Do-While Elimination
The function `remove_guarded_do_while` handles a specific pattern where an `if` statement wraps a `do-while` loop with an identical condition [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:31-37]().

| Feature | Description |
| :--- | :--- |
| **Detection** | Identifies `DoWhileLoopNode` where the parent is a `ConditionNode` [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:27-28](). |
| **Constraint** | The `if` must have only a true branch and the conditions must match [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:39-42](). |
| **Action** | Replaces the outer `ConditionNode` and inner `DoWhileLoopNode` with a single `WhileLoopNode` [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:43-44](). |

Sources: [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:25-45](), [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:87-113]()

## Analysis Components

The refinement stage utilizes specialized utility methods to analyze the relationship between instructions and the loop structure.

### Continuation Instruction Analysis
The function `_find_continuation_instruction` searches for a valid loop increment [decompiler/pipeline/controlflowanalysis/loop_utility_methods.py:113-115](). A valid continuation must define the loop variable and must not be followed by any instructions that require that variable within the same scope [decompiler/pipeline/controlflowanalysis/loop_utility_methods.py:140-143]().

### Variable Initialization
The `_get_variable_initialisation` helper scans `CodeNode`s in topological order to find the first assignment to a specific variable [decompiler/pipeline/controlflowanalysis/loop_utility_methods.py:146-157](). To ensure safety, `_single_defininition_reaches_node` verifies that this initialization is not redefined or used in a conflicting manner before the loop entry [decompiler/pipeline/controlflowanalysis/loop_utility_methods.py:159-182]().

### Complexity Thresholds
The behavior of the recovery engine is governed by several configuration options defined in the `Options` system:

*   `max_condition_complexity_for_loop_recovery`: Maximum allowed complexity score for a loop condition to be considered for `for-loop` conversion [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:68-70]().
*   `force_for_loops`: If enabled, ignores complexity checks and forces all while-loops into the for-loop format, potentially with empty fields [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:114-124]().
*   `forbidden_condition_types_in_simple_for_loops`: A blacklist of operation types (e.g., specific bitwise ops) that prevent for-loop recovery [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:65-67]().

Sources: [decompiler/pipeline/controlflowanalysis/loop_utility_methods.py:113-182](), [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:59-73]()

## Data Flow: Loop Recovery Process

The following diagram illustrates the flow from detecting a while-loop to its transformation into a for-loop.

**While-to-For Transformation Flow**
```mermaid
graph TD
    subgraph "AST Traversal"
        START["WhileLoopReplacer.run()"] --> GET_WHILE["ast.get_while_loop_nodes_topological_order()"]
    end

    subgraph "Validation Logic"
        GET_WHILE --> CHECK_COMPLEX["Check condition.get_complexity()"]
        CHECK_COMPLEX -- "Within Threshold" --> FIND_INIT["_get_variable_initialisation()"]
        FIND_INIT -- "Found AstInstruction" --> FIND_CONT["_find_continuation_instruction()"]
    end

    subgraph "Transformation"
        FIND_CONT -- "Found Modification" --> SUB["ast.substitute_loop_node()"]
        SUB --> NEW_NODE["Create ForLoopNode"]
        NEW_NODE --> MOVE_INIT["Move init to ForLoopNode.declaration"]
        NEW_NODE --> MOVE_MOD["Move continuation to ForLoopNode.modification"]
    end
```
Sources: [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:89-113](), [decompiler/pipeline/controlflowanalysis/loop_utility_methods.py:113-157]()

## Loop Variable Renaming

After loops are recovered, the `LoopNameGenerator` stage (consisting of `WhileLoopVariableRenamer` and `ForLoopVariableRenamer`) applies standardized naming conventions to the loop counters [decompiler/pipeline/controlflowanalysis/loop_name_generator.py:108-115]().

*   **For-Loops**: Variables are renamed to idiomatic names like `i`, `j`, `k`. If nested, it appends indices (e.g., `i1`) [decompiler/pipeline/controlflowanalysis/loop_name_generator.py:92-98]().
*   **While-Loops**: If a clear counter is identified, it is renamed to `counter`, `counter1`, etc [decompiler/pipeline/controlflowanalysis/loop_name_generator.py:61-64]().

**Entity Mapping: Natural Language to Code Symbols**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        INC["Loop Increment"]
        INIT["Loop Initializer"]
        RENAME["Standardized Naming"]
    end

    subgraph "Code Entities"
        INC_CODE["_find_continuation_instruction()"]
        INIT_CODE["_get_variable_initialisation()"]
        FOR_RENAMER["ForLoopVariableRenamer"]
        WHILE_RENAMER["WhileLoopVariableRenamer"]
    end

    INC --> INC_CODE
    INIT --> INIT_CODE
    RENAME --> FOR_RENAMER
    RENAME --> WHILE_RENAMER
```
Sources: [decompiler/pipeline/controlflowanalysis/loop_name_generator.py:17-106](), [decompiler/pipeline/controlflowanalysis/loop_utility_methods.py:113-158]()

---

# Page: Expression Simplification Rules

# Expression Simplification Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/pipeline/controlflowanalysis/expression_simplification/constant_folding.py](decompiler/pipeline/controlflowanalysis/expression_simplification/constant_folding.py)
- [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/collapse_add_neg.py](decompiler/pipeline/controlflowanalysis/expression_simplification/rules/collapse_add_neg.py)
- [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/collapse_constants.py](decompiler/pipeline/controlflowanalysis/expression_simplification/rules/collapse_constants.py)
- [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/collapse_nested_constants.py](decompiler/pipeline/controlflowanalysis/expression_simplification/rules/collapse_nested_constants.py)
- [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/positive_constants.py](decompiler/pipeline/controlflowanalysis/expression_simplification/rules/positive_constants.py)
- [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/rule.py](decompiler/pipeline/controlflowanalysis/expression_simplification/rules/rule.py)
- [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/simplify_redundant_reference.py](decompiler/pipeline/controlflowanalysis/expression_simplification/rules/simplify_redundant_reference.py)
- [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/simplify_trivial_arithmetic.py](decompiler/pipeline/controlflowanalysis/expression_simplification/rules/simplify_trivial_arithmetic.py)
- [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/sub_to_add.py](decompiler/pipeline/controlflowanalysis/expression_simplification/rules/sub_to_add.py)
- [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/term_order.py](decompiler/pipeline/controlflowanalysis/expression_simplification/rules/term_order.py)
- [decompiler/pipeline/controlflowanalysis/expression_simplification/stages.py](decompiler/pipeline/controlflowanalysis/expression_simplification/stages.py)
- [decompiler/util/integer_util.py](decompiler/util/integer_util.py)
- [tests/pipeline/controlflowanalysis/expression_simplification/rules/test_collapse_add_neg.py](tests/pipeline/controlflowanalysis/expression_simplification/rules/test_collapse_add_neg.py)
- [tests/pipeline/controlflowanalysis/expression_simplification/rules/test_positive_constants.py](tests/pipeline/controlflowanalysis/expression_simplification/rules/test_positive_constants.py)
- [tests/pipeline/controlflowanalysis/expression_simplification/test_constant_folding.py](tests/pipeline/controlflowanalysis/expression_simplification/test_constant_folding.py)
- [tests/pipeline/controlflowanalysis/expression_simplification/test_stage.py](tests/pipeline/controlflowanalysis/expression_simplification/test_stage.py)

</details>



Expression simplification is a rule-based framework used to improve the readability of the decompiled code by reducing algebraic complexity, folding constants, and normalizing the structure of expressions. This process occurs at two distinct points in the pipeline: during CFG analysis and after AST construction.

## Simplification Framework

The framework is built around the `SimplificationRule` abstract base class and a driver stage that iteratively applies these rules until a fixed point is reached or a maximum iteration threshold is exceeded.

### The Rule Interface
Every simplification rule implements the `apply` method. This method takes an `Operation` and returns a list of substitutions (pairs of original and replacement expressions).

- **Class**: `SimplificationRule` [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/rule.py:6-22]()
- **Method**: `apply(operation: Operation) -> list[tuple[Expression, Expression]]` [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/rule.py:12-22]()

### Pipeline Stages
There are two primary stages that utilize this framework:
1.  **ExpressionSimplificationCfg**: Operates on the `ControlFlowGraph` instructions before restructuring. [decompiler/pipeline/controlflowanalysis/expression_simplification/stages.py:124-133]()
2.  **ExpressionSimplificationAst**: Operates on the `AbstractSyntaxTree` instructions after restructuring and refinement. [decompiler/pipeline/controlflowanalysis/expression_simplification/stages.py:135-148]()

### Execution Logic
The driver class `_ExpressionSimplificationBase` manages the execution flow. Rules are organized into three sets: `pre-rules`, `rules`, and `post-rules` [decompiler/pipeline/controlflowanalysis/expression_simplification/stages.py:41-41]().

**Simplification Flow Diagram**
Title: Expression Simplification Execution Flow
```mermaid
graph TD
    subgraph "Pipeline Stage"
        "ExpressionSimplificationCfg" --> "run()"
        "ExpressionSimplificationAst" --> "run()"
    end

    "run()" --> "simplify_instructions()"
    "simplify_instructions()" --> "Loop: Rule Sets (Pre/Main/Post)"
    
    subgraph "Iteration Logic"
        "Loop: Rule Sets (Pre/Main/Post)" --> "simplify_instructions_with_rule_set()"
        "simplify_instructions_with_rule_set()" --> "While: Changes & Iter < Max"
        "While: Changes & Iter < Max" --> "simplify_instruction_with_rule()"
    end

    subgraph "Substitution Engine"
        "simplify_instruction_with_rule()" --> "Rule.apply(Expression)"
        "Rule.apply(Expression)" -- "Substitutions Found" --> "SubstituteVisitor"
        "SubstituteVisitor" --> "Update Instruction Tree"
    end
```
Sources: [decompiler/pipeline/controlflowanalysis/expression_simplification/stages.py:28-121]()

---

## Constant Folding Engine

At the core of many rules is the `constant_fold` utility. It performs actual arithmetic on `Constant` objects based on their IR `OperationType`.

### Supported Operations
The engine supports a wide range of operations including arithmetic (`plus`, `minus`, `multiply`, `divide`), bitwise (`bitwise_and`, `bitwise_or`, `bitwise_xor`, `bitwise_not`), and shifts (`left_shift`, `right_shift`) [decompiler/pipeline/controlflowanalysis/expression_simplification/constant_folding.py:149-165]().

### Integer Normalization
Because the decompiler works with fixed-size integers (e.g., 8, 16, 32, 64 bits), all folded results are passed through `normalize_int`. This ensures that overflows and signedness are handled correctly according to the target architecture's bitness [decompiler/util/integer_util.py:1-20]().

**Constant Folding Components**
Title: Constant Folding Code Entities
```mermaid
classDiagram
    class constant_fold {
        +OperationType operation
        +list[Constant] constants
        +Type result_type
    }
    class normalize_int {
        +int v
        +int size
        +bool signed
    }
    class _OPERATION_TO_FOLD_FUNCTION {
        +dict mapping
    }

    constant_fold ..> _OPERATION_TO_FOLD_FUNCTION : uses
    constant_fold ..> normalize_int : finalizes result
    _OPERATION_TO_FOLD_FUNCTION ..> operator : python builtins
```
Sources: [decompiler/pipeline/controlflowanalysis/expression_simplification/constant_folding.py:37-65](), [decompiler/util/integer_util.py:1-20]()

---

## Simplification Rules

### 1. Constant Folding and Collapsing
- **CollapseConstants**: Folds operations where all operands are already constants (e.g., `5 + 2 -> 7`) [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/collapse_constants.py:12-28]().
- **CollapseNestedConstants**: Exploits associativity in commutative operations. It traverses subtrees to collect all constants and fold them into a single value, replacing the rest with identity elements (e.g., `(x + 5) + 2 -> x + 7`) [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/collapse_nested_constants.py:17-43]().

### 2. Arithmetic Normalization
- **TermOrder**: Swaps constants in commutative operations to the right side (e.g., `5 + x -> x + 5`). This is a prerequisite for many other rules [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/term_order.py:6-28]().
- **PositiveConstants**: Converts additions/subtractions so that the right-hand constant is positive (e.g., `x + -5 -> x - 5` or `x - -5 -> x + 5`) [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/positive_constants.py:6-43]().
- **SubToAdd**: Normalizes subtractions into additions with negated values to facilitate further folding [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/sub_to_add.py:1-10]().
- **CollapseAddNeg**: Simplifies combinations of addition and negation:
    - `e0 + -(e1) -> e0 - e1`
    - `-(e0) + e1 -> e1 - e0`
    - `-(e0) - e1 -> -(e0 + e1)`
    [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/collapse_add_neg.py:7-35]()

### 3. Trivial Identities
These rules eliminate operations that do not change the value of the expression:
- **SimplifyTrivialArithmetic**: Handles `x + 0 -> x`, `x * 1 -> x`, `x * 0 -> 0`, etc [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/simplify_trivial_arithmetic.py:1-15]().
- **SimplifyTrivialBitArithmetic**: Handles `x & 0 -> 0`, `x | 0 -> x`, `x ^ x -> 0`, `x & -1 -> x` [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/simplify_trivial_bit_arithmetic.py:1-15]().
- **SimplifyTrivialShift**: Handles `x << 0 -> x`, `x >> 0 -> x`, and `0 << x -> 0` [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/simplify_trivial_shift.py:1-15]().
- **SimplifyTrivialLogicArithmetic**: Simplifies logical comparisons and boolean arithmetic (e.g., `x == x -> 1`, `x != x -> 0`) [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/simplify_trivial_logic_arithmetic.py:1-15]().

### 4. Reference Simplification
- **SimplifyRedundantReference**: Removes unnecessary address-of/dereference pairs (e.g., `&*x -> x`) [decompiler/pipeline/controlflowanalysis/expression_simplification/rules/simplify_redundant_reference.py:1-10]().

---

## Rule Application Summary

| Rule | Input Example | Output Example |
| :--- | :--- | :--- |
| `CollapseConstants` | `10 - 3` | `7` |
| `CollapseNestedConstants` | `(a + 2) + 3` | `a + 5` |
| `TermOrder` | `10 + a` | `a + 10` |
| `PositiveConstants` | `a + -1` | `a - 1` |
| `CollapseAddNeg` | `a + -b` | `a - b` |
| `SimplifyTrivialArithmetic` | `a * 0` | `0` |
| `SimplifyTrivialBitArithmetic`| `a ^ a` | `0` |

Sources: [decompiler/pipeline/controlflowanalysis/expression_simplification/stages.py:5-20](), [tests/pipeline/controlflowanalysis/expression_simplification/test_stage.py:48-59]()

---

# Page: Variable and Loop Name Generation

# Variable and Loop Name Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/pipeline/controlflowanalysis/__init__.py](decompiler/pipeline/controlflowanalysis/__init__.py)
- [decompiler/pipeline/controlflowanalysis/instruction_length_handler.py](decompiler/pipeline/controlflowanalysis/instruction_length_handler.py)
- [decompiler/pipeline/controlflowanalysis/loop_name_generator.py](decompiler/pipeline/controlflowanalysis/loop_name_generator.py)
- [decompiler/pipeline/controlflowanalysis/loop_utility_methods.py](decompiler/pipeline/controlflowanalysis/loop_utility_methods.py)
- [decompiler/pipeline/controlflowanalysis/variable_name_generation.py](decompiler/pipeline/controlflowanalysis/variable_name_generation.py)
- [decompiler/pipeline/default.py](decompiler/pipeline/default.py)
- [tests/pipeline/controlflowanalysis/test_instruction_length_handler.py](tests/pipeline/controlflowanalysis/test_instruction_length_handler.py)
- [tests/pipeline/controlflowanalysis/test_loop_name_generator.py](tests/pipeline/controlflowanalysis/test_loop_name_generator.py)
- [tests/pipeline/controlflowanalysis/test_variable_name_generation.py](tests/pipeline/controlflowanalysis/test_variable_name_generation.py)

</details>



The **Variable and Loop Name Generation** stage is part of the AST refinement pipeline (`AST_STAGES`). It focuses on improving the readability of the decompiled output by applying structured naming conventions to variables and loops, and by breaking down overly complex expressions into manageable temporary assignments.

### 1. Variable Name Generation

The `VariableNameGeneration` stage renames variables based on user-configured schemes. It primarily supports "Hungarian notation," which encodes type information directly into the variable name.

#### Implementation and Data Flow
The stage uses a `VariableCollector` (derived from `BaseAstDataflowObjectVisitor`) to gather all variables within the AST [decompiler/pipeline/controlflowanalysis/variable_name_generation.py:16-24](). It then applies a `RenamingScheme` using a `SubstituteVisitor` to update the variable names throughout the tree [decompiler/pipeline/controlflowanalysis/variable_name_generation.py:168-173]().

**Key Classes:**
- `VariableNameGeneration`: The pipeline stage entry point [decompiler/pipeline/controlflowanalysis/variable_name_generation.py:143-149]().
- `HungarianScheme`: Implements Hungarian notation by mapping types (Integer, Float, Pointer, etc.) to specific prefixes [decompiler/pipeline/controlflowanalysis/variable_name_generation.py:55-61]().
- `VariableIdentifier`: A dataclass used to uniquely identify variables by name and SSA label during the renaming process [decompiler/pipeline/controlflowanalysis/variable_name_generation.py:33-40]().

#### Hungarian Notation Mapping
The `HungarianScheme` uses a mapping to determine prefixes based on the `Type` and size of the variable:

| Type | Size (bits) | Prefix |
| :--- | :--- | :--- |
| `Integer` (Signed) | 8, 16, 32, 64 | `ch`, `s`, `i`, `l` |
| `Integer` (Unsigned) | 8, 16, 32, 64 | `uch`, `us`, `ui`, `ul` |
| `Float` | 32, 64, 80 | `f`, `d`, `ld` |
| `Pointer` | N/A | Base prefix + `p` (e.g., `ip` for `int*`) |
| `ArrayType` | N/A | `arr` + Base prefix |
| `CustomType` (bool) | N/A | `b` |

Sources: [decompiler/pipeline/controlflowanalysis/variable_name_generation.py:58-61](), [decompiler/pipeline/controlflowanalysis/variable_name_generation.py:107-127]().

#### Renaming Strategy Diagram
This diagram shows how a raw SSA variable is transformed into a Hungarian-notated identifier.

**Variable Renaming Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (User Config)"
        CONF["Options: notation=system_hungarian"]
    end

    subgraph "Code Entity Space (IR Objects)"
        VAR["Variable(name='var_1', type=Integer(32))"]
        VNG["VariableNameGeneration.run()"]
        SCHEME["HungarianScheme._hungarian_prefix()"]
        MAP["type_prefix mapping"]
        SUB["SubstituteVisitor"]
        NEWVAR["Variable(name='iVar0', type=Integer(32))"]
    end

    CONF --> VNG
    VAR --> VNG
    VNG --> SCHEME
    SCHEME --> MAP
    MAP --> SUB
    SUB --> NEWVAR
```
Sources: [decompiler/pipeline/controlflowanalysis/variable_name_generation.py:151-165](), [decompiler/pipeline/controlflowanalysis/variable_name_generation.py:168-173]().

---

### 2. Loop Name Generator

The `LoopNameGenerator` stage identifies counter variables used in `WhileLoopNode` and `ForLoopNode` structures and renames them to standard conventions (e.g., `i`, `j`, `k` or `counter`).

#### Renaming Logic
1.  **While Loops**: The `WhileLoopVariableRenamer` looks for variables in the loop condition that are modified within the body. If the variable is initialized exactly once before the loop, it is renamed to `counter`, `counter1`, etc [decompiler/pipeline/controlflowanalysis/loop_name_generator.py:17-46]().
2.  **For Loops**: The `ForLoopVariableRenamer` targets `ForLoopNode` declarations. It iterates through a candidate list (default: `i, j, k, l, m, n`) and renames the induction variable [decompiler/pipeline/controlflowanalysis/loop_name_generator.py:67-98]().

#### Loop Variable Recovery Diagram
This diagram illustrates the association between AST loop nodes and the naming generator.

**Loop Variable Association**
```mermaid
graph LR
    subgraph "AST Entities"
        FLN["ForLoopNode"]
        WLN["WhileLoopNode"]
        DECL["loop_node.declaration"]
        COND["loop_node.condition"]
    end

    subgraph "Naming Logic"
        LNG["LoopNameGenerator"]
        WVR["WhileLoopVariableRenamer"]
        FVR["ForLoopVariableRenamer"]
        UTIL["loop_utility_methods.py"]
    end

    FLN --> LNG
    WLN --> LNG
    LNG --> WVR
    LNG --> FVR
    WVR --> UTIL
    FVR --> UTIL
    UTIL -- "find_continuation_instruction" --> WLN
```
Sources: [decompiler/pipeline/controlflowanalysis/loop_name_generator.py:108-129](), [decompiler/pipeline/controlflowanalysis/loop_utility_methods.py:113-127]().

---

### 3. Instruction Length Handler

The `InstructionLengthHandler` is a complexity-reduction stage. It prevents the generation of deeply nested or overly long C statements by splitting them into multiple instructions using temporary variables.

#### Complexity Bounds
The handler uses thresholds defined in `Options` to decide when to split an instruction:
- `max_assignment_complexity`: Threshold for standard assignments [decompiler/pipeline/controlflowanalysis/instruction_length_handler.py:44]().
- `max_call_complexity`: Threshold for function call arguments [decompiler/pipeline/controlflowanalysis/instruction_length_handler.py:45]().
- `max_return_complexity`: Threshold for return expressions [decompiler/pipeline/controlflowanalysis/instruction_length_handler.py:46]().

#### Simplification Process
The `TargetSimplifier` recursively inspects expressions. If an expression's `complexity` property exceeds the threshold, the simplifier:
1.  Identifies the largest sub-expression [decompiler/pipeline/controlflowanalysis/instruction_length_handler.py:135-138]().
2.  Creates a new `Assignment` to a temporary variable (e.g., `tmp_0`) [decompiler/pipeline/controlflowanalysis/instruction_length_handler.py:186-193]().
3.  Substitutes the sub-expression in the original instruction with the new temporary variable [decompiler/pipeline/controlflowanalysis/instruction_length_handler.py:195-197]().

**Key Functions:**
- `_simplify_binary_operation`: Splits operations like `(a + b) * (c + d)` if the total complexity is too high [decompiler/pipeline/controlflowanalysis/instruction_length_handler.py:125-138]().
- `_simplify_operands`: Specifically handles `Call` and `Return` operations by extracting complex arguments into temporary variables [decompiler/pipeline/controlflowanalysis/instruction_length_handler.py:150-168]().

Sources: [decompiler/pipeline/controlflowanalysis/instruction_length_handler.py:97-113](), [decompiler/pipeline/controlflowanalysis/instruction_length_handler.py:182-198]().

---

# Page: Backend: Code Generation

# Backend: Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/backend/cexpressiongenerator.py](decompiler/backend/cexpressiongenerator.py)
- [decompiler/backend/codegenerator.py](decompiler/backend/codegenerator.py)
- [decompiler/backend/variabledeclarations.py](decompiler/backend/variabledeclarations.py)
- [decompiler/frontend/binaryninja/frontend.py](decompiler/frontend/binaryninja/frontend.py)
- [decompiler/pipeline/pipeline.py](decompiler/pipeline/pipeline.py)
- [decompiler/task.py](decompiler/task.py)

</details>



The **Backend** is the final stage of the dewolf decompilation pipeline. Its primary responsibility is to transform the structured `AbstractSyntaxTree` (AST) into human-readable C source code. This process involves translating internal IR expressions into C syntax, generating appropriate variable declarations (both local and global), and formatting the control flow structures recovered during the restructuring phase.

### Overview of the Backend Layer

The backend is orchestrated by the `CodeGenerator` class, which utilizes several specialized components to handle different aspects of the C emission process.

#### Core Components
*   **`CodeGenerator`**: The high-level coordinator that assembles function signatures, declarations, and bodies into a final string.
*   **`CodeVisitor`**: Traverses the `AbstractSyntaxTree` to emit statements (loops, conditions, assignments).
*   **`CExpressionGenerator`**: A stateless visitor that converts `DataflowObject` expressions (like arithmetic, calls, and memory accesses) into C strings.
*   **Declaration Generators**: `LocalDeclarationGenerator` and `GlobalDeclarationGenerator` handle the emission of variable definitions.

#### Data Flow in the Backend
The following diagram illustrates how a `DecompilerTask` is processed by the backend components to produce C code.

**Backend Architecture and Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        C_Code["Final C Source Code"]
    end

    subgraph "Code Entity Space"
        Task["DecompilerTask"]
        CG["CodeGenerator"]
        CV["CodeVisitor"]
        CEG["CExpressionGenerator"]
        LDG["LocalDeclarationGenerator"]
        GDG["GlobalDeclarationGenerator"]
        AST["AbstractSyntaxTree"]
    end

    Task -->|"contains"| AST
    CG -->|"calls"| GDG
    CG -->|"calls"| LDG
    CG -->|"invokes"| CV
    CV -->|"uses"| CEG
    LDG -->|"uses"| CEG
    GDG -->|"uses"| CEG
    
    CV -->|"traverses"| AST
    CG -->|"produces"| C_Code
```
Sources: [decompiler/backend/codegenerator.py:14-53](), [decompiler/task.py:18-30]()

---

### CodeGenerator: The Entry Point

The `CodeGenerator` class [decompiler/backend/codegenerator.py:14-15]() manages the overall emission process. It uses a `string.Template` [decompiler/backend/codegenerator.py:17-17]() to define the structure of a C function, filling in the return type, function name, parameters, local declarations, and the function body.

Key features include:
*   **Multi-Task Support**: It can generate code for multiple `DecompilerTask` objects simultaneously, allowing for shared global variable declarations [decompiler/backend/codegenerator.py:28-38]().
*   **Failure Handling**: If a task is marked as failed, it emits a standardized failure message instead of partial code [decompiler/backend/codegenerator.py:56-62]().
*   **AST Cleanup**: Optionally triggers `syntax_tree.clean_up()` before emission to ensure the tree is in a valid state [decompiler/backend/codegenerator.py:34-35]().

For details, see [Variable Declarations and Global Definitions](#10.3).

---

### CExpressionGenerator: Expression-to-C Translation

The `CExpressionGenerator` [decompiler/backend/cexpressiongenerator.py:84-89]() is a visitor responsible for the low-level translation of IR expressions into C. It maintains a mapping of internal `OperationType` to C operators (e.g., `OperationType.bitwise_xor` to `^`) [decompiler/backend/cexpressiongenerator.py:92-152]().

It handles:
*   **Operator Precedence**: Ensures correct bracketing by comparing operator levels defined in a `PRECEDENCE` table [decompiler/backend/cexpressiongenerator.py:158-208]().
*   **Type Casting**: Emits explicit C casts when required by the IR.
*   **Literal Normalization**: Formats integer constants based on their context (e.g., hex vs decimal) [decompiler/backend/cexpressiongenerator.py:21-21]().

For details, see [CExpressionGenerator: Expression-to-C Translation](#10.1).

---

### CodeVisitor: Statement Emission

The `CodeVisitor` [decompiler/backend/codevisitor.py]() (covered in child pages) traverses the AST nodes (`SeqNode`, `LoopNode`, `ConditionNode`, etc.) and produces the corresponding C control flow statements.

It implements logic for:
*   **Compound Assignments**: Detecting patterns to emit `+=`, `-=`, `++`, and `--` [decompiler/backend/codevisitor.py]().
*   **Branch Optimization**: Deciding which branch of an `if-else` should be the "true" branch to minimize negations [decompiler/backend/codevisitor.py]().
*   **Array Recovery**: Refinement of memory accesses into `array[index]` syntax using `ArrayInfo` metadata [decompiler/backend/codevisitor.py]().

For details, see [CodeVisitor: AST Traversal and Statement Emission](#10.2).

---

### Variable and Global Declarations

The backend ensures that all variables used in the code are properly declared at the appropriate scope.

*   **`LocalDeclarationGenerator`**: Extracts all `Variable` objects from the AST nodes and groups them by type to produce compact declarations at the top of the function [decompiler/backend/variabledeclarations.py:22-58]().
*   **`GlobalDeclarationGenerator`**: Identifies `GlobalVariable` instances across one or more ASTs and generates `extern` definitions, including complex initializers for structs and arrays [decompiler/backend/variabledeclarations.py:60-111]().

**Variable Generation Logic**
```mermaid
graph LR
    subgraph "Input"
        AST["AbstractSyntaxTree"]
        Task["DecompilerTask"]
    end

    subgraph "Processing"
        LDG["LocalDeclarationGenerator"]
        GDG["GlobalDeclarationGenerator"]
    end

    subgraph "Output"
        LocalDecl["int a, b;"]
        GlobalDecl["extern int g_var = 10;"]
    end

    AST --> LDG
    Task --> LDG
    AST --> GDG
    LDG --> LocalDecl
    GDG --> GlobalDecl
```
Sources: [decompiler/backend/variabledeclarations.py:22-24](), [decompiler/backend/variabledeclarations.py:60-61]()

For details, see [Variable Declarations and Global Definitions](#10.3).

---

# Page: CExpressionGenerator: Expression-to-C Translation

# CExpressionGenerator: Expression-to-C Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/backend/cexpressiongenerator.py](decompiler/backend/cexpressiongenerator.py)
- [decompiler/backend/codevisitor.py](decompiler/backend/codevisitor.py)
- [decompiler/backend/variabledeclarations.py](decompiler/backend/variabledeclarations.py)
- [decompiler/pipeline/dataflowanalysis/type_propagation.py](decompiler/pipeline/dataflowanalysis/type_propagation.py)
- [tests/backend/test_codegenerator.py](tests/backend/test_codegenerator.py)
- [tests/structures/ast/test_ast_node.py](tests/structures/ast/test_ast_node.py)
- [tests/structures/pseudo/test_operations.py](tests/structures/pseudo/test_operations.py)

</details>



The `CExpressionGenerator` is a specialized visitor class responsible for converting the internal Pseudo-IR (Intermediate Representation) expressions into valid C source code strings. Unlike the `CodeVisitor`, which manages high-level AST structures like loops and conditionals, the `CExpressionGenerator` focuses exclusively on the syntax and semantics of individual expressions, constants, and variable declarations.

## Core Implementation and Syntax Mapping

The generator implements the `DataflowObjectVisitorInterface` to traverse expression trees [decompiler/backend/cexpressiongenerator.py:84-89](). It utilizes two primary mapping tables to ensure correct C syntax and operator precedence.

### Operator Mapping (`C_SYNTAX`)
The `C_SYNTAX` dictionary maps internal `OperationType` enums to their C character representations [decompiler/backend/cexpressiongenerator.py:92-152]().

| Operation Category | Pseudo-IR Types | C Operator |
| :--- | :--- | :--- |
| **Arithmetic** | `plus`, `minus`, `multiply`, `divide`, `modulo` | `+`, `-`, `*`, `/`, `%` |
| **Bitwise** | `bitwise_or`, `bitwise_and`, `bitwise_xor`, `bitwise_not` | `\|`, `&`, `^`, `~` |
| **Logical** | `logical_or`, `logical_and`, `logical_not` | `\|\|`, `&&`, `!` |
| **Comparison** | `equal`, `not_equal`, `less`, `greater`, etc. | `==`, `!=`, `<`, `>` |
| **Memory** | `dereference`, `address`, `member_access` | `*`, `&`, `.` |

### Precedence and Bracketing
To prevent ambiguity and ensure correctness, the `PRECEDENCE` table defines the binding strength of operators [decompiler/backend/cexpressiongenerator.py:158-208](). The method `_has_lower_precedence` compares the precedence of a parent operation against its children to determine if parentheses are required [decompiler/backend/cexpressiongenerator.py:230-246]().

Sources: [decompiler/backend/cexpressiongenerator.py:84-246]()

## Constant Handling and Inlining

The `visit_constant` method handles the transformation of literal values into C-compatible formats, including complex global initializers.

### Integer Literal Normalization
Integer constants are processed via `normalize_int` to handle signedness and bit-width [decompiler/backend/cexpressiongenerator.py:21-21](). The generator can output hex or decimal based on the `int_representation_scope` option [decompiler/backend/codevisitor.py:39-40]().

### Global Initialization and Struct String Inlining
Dewolf implements specialized logic for "struct strings"—common patterns where a struct contains a pointer to a char array and a length field.
*   **Detection**: `get_struct_string_address_offset` identifies structs with exactly two members: an `Integer` and a `Pointer(Integer(size=8))` [decompiler/backend/cexpressiongenerator.py:28-51]().
*   **Inlining**: If `INLINE_STRUCT_STRINGS` is enabled, these globals are inlined as simple string literals during code generation [decompiler/backend/cexpressiongenerator.py:68-81]().
*   **Length Limits**: The `MAX_GLOBAL_INIT_LENGTH` constant (default 128) prevents excessively long array initializers from cluttering the output [decompiler/backend/cexpressiongenerator.py:23-23]().

Sources: [decompiler/backend/cexpressiongenerator.py:23-81](), [decompiler/backend/codevisitor.py:39-40]()

## Operation Specializations

### Unary Operations
The generator handles several critical C constructs via `visit_unary_operation` [decompiler/backend/cexpressiongenerator.py:343-380]():
1.  **MemberAccess**: Translates to `.member_name` or `->member_name` depending on the base expression [decompiler/structures/pseudo/operations.py:19-19]().
2.  **Casts**: Emits `(type)expression`. It detects "contractions" where a cast is implicit in the IR but must be explicit in C [decompiler/backend/cexpressiongenerator.py:365-368]().
3.  **Dereference**: Prepends `*` or uses array syntax `[]` if `ArrayInfo` metadata is present [decompiler/backend/cexpressiongenerator.py:355-358]().

### Binary Operations and Rotate Expansion
C does not have native rotate operators. When `visit_binary_operation` encounters `left_rotate` or `right_rotate`, it expands them into bitwise shifts and ORs [decompiler/backend/cexpressiongenerator.py:403-430]().
*   **Example**: `x <<< n` becomes `(x << n) | (x >> (sizeof(x)*8 - n))`.

### Call Expressions
`visit_call` handles function invocations. It checks for `meta_data` to identify special labels or "tail-call" optimizations that might require specific formatting [decompiler/backend/cexpressiongenerator.py:444-469]().

Sources: [decompiler/backend/cexpressiongenerator.py:343-469](), [decompiler/structures/pseudo/operations.py:19-19]()

## Variable Declaration Formatting

The `format_variables_declaration` static method provides a unified way to emit C-style declarations for both local and global scopes [decompiler/backend/cexpressiongenerator.py:471-488]().

### Logic Flow: From AST to Declaration
The `LocalDeclarationGenerator` and `GlobalDeclarationGenerator` use the `CExpressionGenerator` to produce strings.

**Code Entity Mapping: Declaration Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Local Variable Scope"]
        B["Global Variable Scope"]
        C["Function Parameters"]
    end

    subgraph "Code Entity Space"
        D["LocalDeclarationGenerator.from_task"]
        E["GlobalDeclarationGenerator.from_asts"]
        F["CExpressionGenerator.format_variables_declaration"]
        G["task.function_parameters"]
    end

    A --> D
    B --> E
    C --> G
    D --> F
    E --> F
    G -- "Filtered out of locals" --> D
```
Sources: [decompiler/backend/variabledeclarations.py:22-60](), [decompiler/backend/cexpressiongenerator.py:471-488]()

## Data Flow: Expression to String

The following diagram illustrates how a `DataflowObject` (like a `BinaryOperation`) is processed by the generator to produce a C string.

**System Process: Expression Translation**
```mermaid
graph LR
    subgraph "Input: IR Objects"
        Expr["BinaryOperation (plus)"]
        Left["Variable (v1)"]
        Right["Constant (10)"]
    end

    subgraph "CExpressionGenerator Logic"
        Visit["visit()"]
        Prec["_has_lower_precedence()"]
        Syntax["C_SYNTAX Map"]
        Norm["normalize_int()"]
    end

    subgraph "Output: C Source"
        Result["'v1 + 10'"]
    end

    Expr --> Visit
    Visit --> Prec
    Visit --> Syntax
    Right --> Norm
    Prec -- "True" --> Result
    Syntax -- "'+'" --> Result
```

### Implementation Details in `variabledeclarations.py`
*   **Grouping**: `LocalDeclarationGenerator` groups variables by their `Type` to emit declarations like `int a, b, c;` [decompiler/backend/variabledeclarations.py:44-47]().
*   **Chunking**: The `vars_per_line` option (from `default.json`) controls how many variables appear in a single declaration line [decompiler/backend/variabledeclarations.py:25-25]().
*   **Global Externs**: `GlobalDeclarationGenerator` prepends `extern` and handles `const` qualifiers for global data [decompiler/backend/variabledeclarations.py:68-70]().

Sources: [decompiler/backend/variabledeclarations.py:22-95](), [decompiler/backend/cexpressiongenerator.py:230-246]()

---

# Page: CodeVisitor: AST Traversal and Statement Emission

# CodeVisitor: AST Traversal and Statement Emission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/backend/codevisitor.py](decompiler/backend/codevisitor.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder.py)
- [decompiler/pipeline/dataflowanalysis/type_propagation.py](decompiler/pipeline/dataflowanalysis/type_propagation.py)
- [decompiler/structures/ast/ast_nodes.py](decompiler/structures/ast/ast_nodes.py)
- [decompiler/structures/ast/syntaxforest.py](decompiler/structures/ast/syntaxforest.py)
- [tests/backend/test_codegenerator.py](tests/backend/test_codegenerator.py)
- [tests/structures/ast/test_ast_node.py](tests/structures/ast/test_ast_node.py)
- [tests/structures/pseudo/test_operations.py](tests/structures/pseudo/test_operations.py)

</details>



The `CodeVisitor` is the primary component responsible for traversing the finalized Abstract Syntax Tree (AST) and emitting C source code. It inherits from `CExpressionGenerator` to handle expression-level translation while providing the logic for statement-level emission, control flow structure formatting, and high-level code optimizations like compound assignment recovery.

### Implementation and Class Hierarchy

The `CodeVisitor` class implements the `ASTVisitorInterface`, allowing it to dispatch calls to specific "visit" methods based on the type of AST node encountered (e.g., `SeqNode`, `LoopNode`, `ConditionNode`).

| Class | Role |
| :--- | :--- |
| `CodeVisitor` | Main visitor for statement emission and AST traversal [decompiler/backend/codevisitor.py:26-43](). |
| `CExpressionGenerator` | Base class providing expression-to-C translation [decompiler/backend/codevisitor.py:26](). |
| `ASTVisitorInterface` | Defines the visitor pattern interface for AST nodes [decompiler/backend/codevisitor.py:20](). |

**Sources:** [decompiler/backend/codevisitor.py:20-43]()

### AST Traversal and Statement Emission

The visitor processes the tree starting from the root, recursively generating strings for each node and its children.

#### Sequence and Code Nodes
*   **`visit_seq_node`**: Concatenates the results of visiting all children in a sequence [decompiler/backend/codevisitor.py:45-47]().
*   **`visit_code_node`**: Iterates through the list of `Instruction` objects within a `CodeNode`. It distinguishes between `Comment` objects and other statements, appending semicolons to the latter [decompiler/backend/codevisitor.py:130-139]().

#### Control Flow Structures
*   **`visit_loop_node`**: Handles `While`, `DoWhile`, and `For` loops. It uses the `node.loop_type` to determine the C keyword and formats the body within braces. For `ForLoopNode`, it specifically emits the declaration, condition, and modification expressions within the `for(...)` header [decompiler/backend/codevisitor.py:49-67]().
*   **`visit_condition_node`**: Generates `if-else` blocks. It includes logic for branch optimization and condition simplification [decompiler/backend/codevisitor.py:69-100]().
*   **`visit_switch_node`**: Emits the `switch(expression)` header and iterates through `CaseNode` children [decompiler/backend/codevisitor.py:114-117]().
*   **`visit_case_node`**: Emits `case <value>:` or `default:` labels. If the case ends with a break (determined by `node.break_case`), it appends the `break;` statement [decompiler/backend/codevisitor.py:119-128]().

**Sources:** [decompiler/backend/codevisitor.py:45-139](), [decompiler/structures/ast/ast_nodes.py:32-35]()

### Branch Optimization and Condition Simplification

The `CodeVisitor` implements logic to improve the readability of conditional branches based on user options and node characteristics.

#### Preferred True Branch
When a `ConditionNode` has both a true and false branch, the visitor decides whether to swap them to improve readability. This is controlled by the `code-generator.preferred_true_branch` option [decompiler/backend/codevisitor.py:42]().
1.  **Structure-based**: If only one branch is itself a `ConditionNode`, the visitor prefers to keep the non-conditional branch as the "true" branch to avoid deep nesting [decompiler/backend/codevisitor.py:84-85]().
2.  **Length-based**: If both are similar, it can swap based on string length (`smallest` or `largest`) [decompiler/backend/codevisitor.py:89-90]().
3.  **Swapping**: If a swap is decided, the condition is negated (`~condition`), and the branch strings are interchanged [decompiler/backend/codevisitor.py:92-95]().

#### Condition Formatting
The internal `_condition_string` method is used to convert `LogicCondition` objects into C expressions. It utilizes `simplify_to_shortest` to ensure the emitted boolean logic is as concise as possible [decompiler/backend/codevisitor.py:168-171]().

**Sources:** [decompiler/backend/codevisitor.py:42-100](), [decompiler/backend/codevisitor.py:168-171]()

### Compound Assignment and Increment Detection

The visitor attempts to recover idiomatic C assignments like `+=`, `-=`, `++`, and `--` from standard `Assignment` IR.

#### Detection Logic
The method `_is_compoundable` checks if an assignment `target = target <op> value` can be simplified [decompiler/backend/codevisitor.py:148-158]().
*   It verifies the operation is not in `NON_COMPOUNDABLE_OPERATIONS` [decompiler/backend/codevisitor.py:151]().
*   It ensures the target of the assignment is identical to one of the operands of the binary operation [decompiler/backend/codevisitor.py:152-158]().

#### Emission
If enabled via options (`use_compound_assignment`, `use_increment_int`, `use_increment_float`), the visitor emits:
*   **Increments**: `target++` or `target--` if the value is a constant `1` [decompiler/backend/codevisitor.py:145-146]().
*   **Compound**: `target <op>= value` for other cases [decompiler/backend/codevisitor.py:147]().

**Sources:** [decompiler/backend/codevisitor.py:34-36](), [decompiler/backend/codevisitor.py:141-158]()

### Array Access Recovery

The `CodeVisitor` leverages `ArrayInfo` metadata attached to `UnaryOperation` (dereference) or `MemberAccess` objects to emit `array[index]` syntax instead of pointer arithmetic (e.g., `*(ptr + index)`).

1.  **Metadata Check**: During expression generation, the visitor checks if an operation has an associated `ArrayInfo` object [decompiler/structures/pseudo/operations.py:158-160]().
2.  **Aggressive Detection**: If `code-generator.aggressive_array_detection` is enabled, the visitor is more lenient in accepting pointer-arithmetic-as-array patterns [decompiler/backend/codevisitor.py:41]().
3.  **Formatting**: If valid `ArrayInfo` exists, it emits `base[index]` [decompiler/backend/cexpressiongenerator.py:270-272]().

**Sources:** [decompiler/backend/codevisitor.py:41](), [decompiler/structures/pseudo/operations.py:158-160](), [decompiler/backend/cexpressiongenerator.py:270-272]()

### Data Flow: AST to Source Code

The following diagram illustrates how the `CodeVisitor` interacts with the `DecompilerTask` and various generators to produce the final output.

**Code Generation Data Flow**
```mermaid
graph TD
    subgraph "Task Context"
        Task["DecompilerTask"]
        Options["Options"]
        AST["AbstractSyntaxTree"]
    end

    subgraph "CodeVisitor (Backend)"
        CV["CodeVisitor"]
        CEG["CExpressionGenerator"]
        Compound["Compound Assignment Detector"]
    end

    Task --> CV
    Options --> CV
    AST --> CV
    
    CV -- "traverses" --> AST
    CV -- "uses" --> CEG
    CV -- "calls" --> Compound
    
    CV -- "emits" --> SourceCode["C Source Code"]
    
    subgraph "Node Handling"
        CV -- "visit_seq_node" --> SeqNode
        CV -- "visit_loop_node" --> LoopNode
        CV -- "visit_condition_node" --> ConditionNode
        CV -- "visit_code_node" --> CodeNode
    end
```
**Sources:** [decompiler/backend/codevisitor.py:26-43](), [decompiler/task.py:20-40]()

### Logic Space to Code Space Mapping

This diagram maps the high-level AST node types to the specific emission logic within the `CodeVisitor`.

**AST Node to C Statement Mapping**
```mermaid
graph LR
    subgraph "AST Node Space"
        SN["SeqNode"]
        LN["LoopNode (While/For)"]
        CN["ConditionNode"]
        SwitchN["SwitchNode"]
        CodeN["CodeNode"]
    end

    subgraph "CodeVisitor Emission Methods"
        VSN["visit_seq_node()"]
        VLN["visit_loop_node()"]
        VCN["visit_condition_node()"]
        VSWN["visit_switch_node()"]
        VCN_STMT["visit_code_node()"]
    end

    SN --> VSN
    LN --> VLN
    CN --> VCN
    SwitchN --> VSWN
    CodeN --> VCN_STMT

    VSN -- "Concatenation" --> Out["C String Output"]
    VLN -- "while/for/do-while" --> Out
    VCN -- "if (...) { } else { }" --> Out
    VSWN -- "switch (x) { case... }" --> Out
    VCN_STMT -- "stmt1; stmt2;" --> Out
```
**Sources:** [decompiler/backend/codevisitor.py:45-139](), [decompiler/structures/ast/ast_nodes.py:32-174]()

---

# Page: Variable Declarations and Global Definitions

# Variable Declarations and Global Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/backend/cexpressiongenerator.py](decompiler/backend/cexpressiongenerator.py)
- [decompiler/backend/variabledeclarations.py](decompiler/backend/variabledeclarations.py)
- [decompiler/frontend/binaryninja/handlers/constants.py](decompiler/frontend/binaryninja/handlers/constants.py)
- [decompiler/frontend/binaryninja/handlers/globals.py](decompiler/frontend/binaryninja/handlers/globals.py)
- [tests/test_sample_binaries.py](tests/test_sample_binaries.py)

</details>



The final stage of the decompilation backend involves transforming internal IR variables and global references into valid C-style declarations. This process is split between the `LocalDeclarationGenerator`, which handles stack and register-based variables within a function scope, and the `GlobalDeclarationGenerator`, which manages external references and data structures.

### LocalDeclarationGenerator

The `LocalDeclarationGenerator` is responsible for emitting variable declarations at the start of a function body. It ensures that local variables are grouped by type to produce clean, idiomatic C code.

#### Implementation and Data Flow
The generator extracts all `Variable` instances from the `AbstractSyntaxTree` by traversing every node and its associated dataflow objects [decompiler/backend/variabledeclarations.py:33-39](). It filters out variables that are already present in the function's parameter list to avoid duplicate declarations [decompiler/backend/variabledeclarations.py:45-47]().

#### Key Features:
*   **Variable Grouping**: Variables are stored in a `defaultdict(list)` where the key is the `Type`. This allows the generator to emit a single line for multiple variables of the same type (e.g., `int a, b, c;`) [decompiler/backend/variabledeclarations.py:44-47]().
*   **Declarations Per Line**: The system respects the `code-generator.variable_declarations_per_line` option. If set to a value greater than 1, it chunks variables into groups before formatting [decompiler/backend/variabledeclarations.py:25-30]().
*   **Formatting**: It utilizes `CExpressionGenerator.format_variables_declaration` to produce the final string for each type group [decompiler/backend/variabledeclarations.py:51-51]().

**Sources:**
* `decompiler/backend/variabledeclarations.py:22-58` (Class definition and generation logic)
* `decompiler/task.py` (Source of `DecompilerTask` and `function_parameters`)

---

### GlobalDeclarationGenerator

The `GlobalDeclarationGenerator` identifies and defines variables that exist outside the local function scope. It handles complex data structures, such as arrays and structs, and determines whether a global should be declared or inlined.

#### Implementation Details
The class inherits from `BaseAstDataflowObjectVisitor` to traverse the AST and collect `GlobalVariable` expressions [decompiler/backend/variabledeclarations.py:60-63]().

#### Logic and Transformations:
*   **SSA Label Stripping**: Global variables in the IR often carry SSA labels (memory versions). To prevent the same global from being declared multiple times under different versions, the generator strips these labels by calling `expr.copy(ssa_label=0, ssa_name=None)` before adding them to an `InsertionOrderedSet` [decompiler/backend/variabledeclarations.py:105-107]().
*   **Inlining Logic**: The generator uses `inline_global_variable()` to decide if a variable should be emitted as a declaration. Constants like simple character arrays (strings) are often inlined directly into the code where they are used rather than being declared as `extern` [decompiler/backend/cexpressiongenerator.py:68-81]().
*   **Designated Initializers**: For `Struct` types, the generator produces C99-style designated initializers (e.g., `.member = value;`) by iterating through the struct members and their corresponding initial values [decompiler/backend/variabledeclarations.py:80-85]().
*   **Struct String Handling**: dewolf detects "struct strings" (structures containing a length and a pointer). If detected, it simplifies the definition to point directly to the data [decompiler/backend/variabledeclarations.py:77-79]().

#### Global Definition Generation Flow
The following diagram illustrates how a `GlobalVariable` in the IR space is transformed into a C string.

**Diagram: Global Entity to C Space**
```mermaid
graph TD
    "GlobalVariable(IR)" -- "visit_global_variable()" --> "Filter_Inlining"
    "Filter_Inlining" -- "inline_global_variable() == False" --> "Strip_SSA"
    "Strip_SSA" -- "expr.copy(ssa_label=0)" --> "Global_Set(InsertionOrderedSet)"
    "Global_Set" -- "from_asts()" --> "Definition_Loop"
    "Definition_Loop" -- "Match ArrayType" --> "Array_Formatter"
    "Definition_Loop" -- "Match Struct" --> "Designated_Initializer"
    "Array_Formatter" --> "C_Output_String"
    "Designated_Initializer" --> "C_Output_String"
```
**Sources:**
* `decompiler/backend/variabledeclarations.py:60-111` (Global generator implementation)
* `decompiler/backend/cexpressiongenerator.py:28-81` (Inlining and struct-string logic)

---

### CodeGenerator Template and Integration

The `CodeGenerator` acts as the orchestrator, utilizing both local and global generators to assemble the final source file.

| Component | Responsibility | Key Function |
| :--- | :--- | :--- |
| `LocalDeclarationGenerator` | Local scope variables, parameter exclusion. | `from_task(task)` |
| `GlobalDeclarationGenerator` | Extern definitions, struct initializers, SSA normalization. | `from_asts(asts)` |
| `CExpressionGenerator` | Low-level formatting of types and constant values. | `format_variables_declaration()` |

#### Data Flow Diagram: Code Generation Pipeline
This diagram bridges the system components to the code entities involved in generating the final output.

**Diagram: Code Generation Pipeline Architecture**
```mermaid
graph LR
    subgraph "Input Space"
        "DecompilerTask"
        "AbstractSyntaxTree"
    end

    subgraph "Generation Logic"
        "LocalDeclarationGenerator"
        "GlobalDeclarationGenerator"
        "CExpressionGenerator"
    end

    "DecompilerTask" --> "LocalDeclarationGenerator"
    "AbstractSyntaxTree" --> "GlobalDeclarationGenerator"
    
    "LocalDeclarationGenerator" -- "calls" --> "CExpressionGenerator"
    "GlobalDeclarationGenerator" -- "calls" --> "CExpressionGenerator"

    "LocalDeclarationGenerator" --> "Local_Decls_String"
    "GlobalDeclarationGenerator" --> "Global_Defs_String"
    
    "Local_Decls_String" --> "Final_C_Source"
    "Global_Defs_String" --> "Final_C_Source"
```

**Sources:**
* `decompiler/backend/variabledeclarations.py:24-30` (Local integration)
* `decompiler/backend/variabledeclarations.py:90-95` (Global integration)
* `decompiler/backend/cexpressiongenerator.py:84-90` (Expression generator role)

### Special Handling: Struct Strings
The backend includes specific logic to identify "struct strings" — a common pattern where a structure encapsulates a string pointer and a length.
* `is_struct_string(vartype)`: Checks if a `Struct` has exactly two members: a `Pointer` to an 8-bit `Integer` and an `Integer` (length) [decompiler/backend/cexpressiongenerator.py:54-59]().
* If identified, `get_data_of_struct_string` extracts the actual data address for cleaner output [decompiler/backend/cexpressiongenerator.py:61-66]().

**Sources:**
* `decompiler/backend/cexpressiongenerator.py:28-59` (Struct string detection)
* `decompiler/backend/variabledeclarations.py:77-79` (Usage in definitions)

---

# Page: Utilities and Developer Tools

# Utilities and Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [decompiler/util/bugfinder/bugfinder.py](decompiler/util/bugfinder/bugfinder.py)
- [decompiler/util/commandline.py](decompiler/util/commandline.py)
- [decompiler/util/decoration.py](decompiler/util/decoration.py)
- [decompiler/util/options.py](decompiler/util/options.py)
- [tests/frontend/test-lifting.py](tests/frontend/test-lifting.py)
- [tests/samples/src/systemtests/test_condition.c](tests/samples/src/systemtests/test_condition.c)
- [tests/samples/src/systemtests/test_goto.c](tests/samples/src/systemtests/test_goto.c)
- [tests/samples/src/systemtests/test_loop.c](tests/samples/src/systemtests/test_loop.c)
- [tests/util/test_closeable_named_temporary_file.py](tests/util/test_closeable_named_temporary_file.py)

</details>



The **Utilities and Developer Tools** layer provides the supporting infrastructure for the `dewolf` decompiler. This includes mechanisms for visualizing intermediate results (CFGs and ASTs), a robust serialization framework for state persistence, a configuration management system, and the "Bugfinder" tool used for large-scale regression testing and error reporting.

## Visualization and Code Decoration

The decompiler provides extensive utilities for rendering internal data structures into human-readable formats. This is primarily handled by classes in `decompiler.util.decoration.py` [decompiler/util/decoration.py:1-51]().

*   **`DecoratedGraph`**: A base class for graph visualization using `networkx`. It supports exporting to DOT format, ASCII (via `graph-easy`), and image formats like PNG/PDF [decompiler/util/decoration.py:53-100]().
*   **`DecoratedCFG`**: Specializes in rendering Control Flow Graphs. It maps `BasicBlockEdgeCondition` types to specific visual styles (e.g., green for true branches, red for false) [decompiler/util/decoration.py:101-153](). It also provides integration with Binary Ninja's `FlowGraph` for native UI debugging [decompiler/util/decoration.py:163-172]().
*   **`DecoratedCode`**: Handles the final C output. It utilizes `astyle` for code formatting and `pygments` for syntax highlighting in both terminal and HTML formats [decompiler/util/decoration.py:35-38]().
*   **`ToDotConverter`**: A utility used by the graph decorators to transform internal graph representations into Graphviz-compatible DOT syntax [decompiler/util/to_dot_converter.py:1-33]().

For details, see [Visualization and Code Decoration](#11.1).

### Visualization Workflow
The following diagram illustrates how internal entities are transformed into visual representations.

```mermaid
graph TD
    subgraph "Code Entity Space"
        CFG["ControlFlowGraph (cfg.py)"]
        AST["AbstractSyntaxTree (syntaxtree.py)"]
        Code["Generated C String"]
    end

    subgraph "Natural Language Space"
        Visual["Visual Representation"]
    end

    CFG -->|DecoratedCFG.from_cfg| DCFG["DecoratedCFG (decoration.py)"]
    AST -->|DecoratedAST.from_ast| DAST["DecoratedAST (decoration.py)"]
    Code -->|DecoratedCode.format| DCode["DecoratedCode (decoration.py)"]

    DCFG -->|export_ascii| GE["graph-easy (CLI Tool)"]
    DCFG -->|export_flowgraph| BN["Binary Ninja FlowGraph"]
    DCode -->|highlight| PYG["Pygments (Syntax Highlighting)"]
    DCode -->|run astyle| ASTYLE["astyle (Formatter)"]

    GE --> Visual
    BN --> Visual
    PYG --> Visual
    ASTYLE --> Visual
```
Sources: [decompiler/util/decoration.py:53-172](), [decompiler/util/to_dot_converter.py:1-33]()

## Serialization Framework

The serialization system allows `dewolf` to save and restore the state of various pipeline objects. This is critical for debugging long-running decompilation tasks and for caching results.

*   **`Serializer` / `SerializerGroup`**: Interfaces for converting complex objects into serializable formats (often JSON or byte streams).
*   **Specific Serializers**:
    *   **`AstSerializer`**: Persists the structure of the `AbstractSyntaxTree`.
    *   **`PseudoSerializer`**: Handles the internal Pseudo IR (`DataflowObject` hierarchy).
    *   **`Z3Serializer`**: Serializes logic conditions and Z3 solver states used in restructuring.
    *   **`BytesSerializer`**: For raw binary data handling.

For details, see [Serialization Framework](#11.2).

## Bugfinder and Regression Testing Tool

The **Bugfinder** is a standalone developer tool located in `decompiler/util/bugfinder/bugfinder.py` [decompiler/util/bugfinder/bugfinder.py:1-12](). It is designed for bulk decompilation across large binary corpora to identify crashes, performance regressions, or restructuring failures.

*   **`DBConnector`**: Manages a SQLite database (typically `bugs.db`) to store decompilation results. The schema tracks function metadata, execution time, successful code, and detailed tracebacks for failures [decompiler/util/bugfinder/bugfinder.py:53-156]().
*   **`DecompilerReporter`**: A specialized subclass of `Decompiler` that iterates through functions in a binary and records reports. It includes logic to skip functions based on complexity thresholds, such as `function_max_basic_blocks` [decompiler/util/bugfinder/bugfinder.py:158-198]().
*   **Error Capture**: The tool automatically captures `dewolf_exception` and `dewolf_traceback` strings, enabling developers to group and prioritize bug fixes based on frequency [decompiler/util/bugfinder/bugfinder.py:150-155]().

For details, see [Bugfinder and Regression Testing Tool](#11.3).

### Bugfinder Data Flow
The following diagram maps the Bugfinder system components to the data they process.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Corpus["Binary Corpus"]
        Report["Regression Report"]
    end

    subgraph "Code Entity Space"
        BF["bugfinder.py (CLI)"]
        DR["DecompilerReporter (bugfinder.py)"]
        DBC["DBConnector (bugfinder.py)"]
        DB[("SQLite (dewolf table)")]
        DT["DecompilerTask (task.py)"]
    end

    Corpus --> BF
    BF --> DR
    DR -->|iter_function_reports| DT
    DT -->|Success/Failure| DBC
    DBC -->|INSERT INTO dewolf| DB
    DB --> Report
```
Sources: [decompiler/util/bugfinder/bugfinder.py:53-156](), [decompiler/util/bugfinder/bugfinder.py:158-201]()

## Configuration and Options

The `Options` class in `decompiler/util/options.py` serves as the central configuration hub [decompiler/util/options.py:43-55]().

*   **Hierarchical Loading**: Options are merged from `default.json`, an optional `config.json`, environment variables, and CLI arguments [decompiler/util/options.py:80-89]().
*   **Binary Ninja Integration**: When running as a plugin, `Options` synchronizes with Binary Ninja's `Settings` system, allowing users to modify decompiler behavior via the GUI [decompiler/util/options.py:94-107]().
*   **Type-Safe Access**: Provides methods like `getboolean`, `getint`, and `getstring` to ensure configuration values match expected types [decompiler/util/options.py:114-170]().

Sources: [decompiler/util/options.py:43-170](), [decompiler/util/commandline.py:28-52]()

---

# Page: Visualization and Code Decoration

# Visualization and Code Decoration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/pipeline/ssa/dependency_graph.py](decompiler/pipeline/ssa/dependency_graph.py)
- [decompiler/pipeline/ssa/outofssatranslation.py](decompiler/pipeline/ssa/outofssatranslation.py)
- [decompiler/pipeline/ssa/variable_renaming.py](decompiler/pipeline/ssa/variable_renaming.py)
- [decompiler/util/closeable_named_temporary_file.py](decompiler/util/closeable_named_temporary_file.py)
- [decompiler/util/decoration.py](decompiler/util/decoration.py)
- [decompiler/util/to_dot_converter.py](decompiler/util/to_dot_converter.py)
- [tests/pipeline/SSA/test_out_of_ssa_renaming.py](tests/pipeline/SSA/test_out_of_ssa_renaming.py)
- [tests/samples/src/systemtests/test_condition.c](tests/samples/src/systemtests/test_condition.c)
- [tests/samples/src/systemtests/test_goto.c](tests/samples/src/systemtests/test_goto.c)
- [tests/samples/src/systemtests/test_loop.c](tests/samples/src/systemtests/test_loop.c)
- [tests/util/test_closeable_named_temporary_file.py](tests/util/test_closeable_named_temporary_file.py)
- [tests/util/test_decoration.py](tests/util/test_decoration.py)

</details>



The dewolf decompiler provides a comprehensive suite of tools for visualizing intermediate representations and decorating the final emitted code. This system bridges the gap between the internal graph-based structures (CFG, AST) and human-readable output, supporting multiple formats including ASCII, DOT, and syntax-highlighted HTML or terminal text.

## Code Decoration and Formatting

The `DecoratedCode` class serves as the primary interface for transforming raw decompiled strings into formatted and highlighted code.

### Syntax Highlighting and Formatting
`DecoratedCode` utilizes external tools and libraries to enhance code readability:
*   **astyle**: If installed, it is used to apply consistent C-style formatting to the raw decompiler output [decompiler/util/decoration.py:46-50]().
*   **Pygments**: Used for syntax highlighting. It supports `TerminalFormatter` for CLI output and `HtmlFormatter` for web-based or GUI reports [decompiler/util/decoration.py:35-38]().
*   **CppLexer**: The C++ lexer is used to tokenize the generated C code for highlighting [decompiler/util/decoration.py:38]().

### Key Methods
*   `format()`: Applies `astyle` formatting if available [decompiler/util/decoration.py:228-237]().
*   `highlight_terminal()`: Returns a string with ANSI color codes for terminal display [decompiler/util/decoration.py:239-241]().
*   `highlight_html()`: Returns an HTML snippet with CSS classes for syntax highlighting [decompiler/util/decoration.py:243-245]().

**Sources:** [decompiler/util/decoration.py:215-245]()

---

## Graph Visualization

Dewolf supports visualizing both the Control Flow Graph (CFG) and the Abstract Syntax Tree (AST) through the `DecoratedGraph` hierarchy.

### The DecoratedGraph Base
The `DecoratedGraph` class wraps a `networkx.DiGraph` and provides methods for exporting it to various formats [decompiler/util/decoration.py:53-56]().

| Export Method | Tool Used | Output Description |
| :--- | :--- | :--- |
| `export_ascii()` | `graph-easy` | A text-based representation of the graph [decompiler/util/decoration.py:67-77](). |
| `export_dot()` | Internal | A standard Graphviz DOT file [decompiler/util/decoration.py:79-82](). |
| `export_plot()` | `dot` (Graphviz) | Raster or vector images (PNG, PDF) [decompiler/util/decoration.py:84-98](). |

### DecoratedCFG
`DecoratedCFG` specializes in rendering the decompiler's internal `ControlFlowGraph`. It applies specific colors to edges based on their branch type:
*   **Unconditional**: Blue [decompiler/util/decoration.py:107]().
*   **True Case**: Dark Green [decompiler/util/decoration.py:108]().
*   **False Case**: Dark Red [decompiler/util/decoration.py:109]().
*   **Switch Case**: Orange [decompiler/util/decoration.py:111]().

It also provides `export_flowgraph()`, which converts the internal CFG into a Binary Ninja `FlowGraph` object, allowing dewolf to render intermediate pipeline results directly within the Binary Ninja UI [decompiler/util/decoration.py:163-172]().

### DecoratedAST
`DecoratedAST` visualizes the `AbstractSyntaxTree`. It assigns different background colors and highlight styles to AST nodes (e.g., `SeqNode`, `ConditionNode`, `LoopNode`) to help developers debug the restructuring process [decompiler/util/decoration.py:175-190]().

### Pipeline Visualization Flow
The following diagram illustrates how internal code entities are transformed into visual representations.

**Title: Decompiler Visualization Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        CFG["ControlFlowGraph (cfg.py)"]
        AST["AbstractSyntaxTree (syntaxtree.py)"]
        RawCode["Raw C String (CodeGenerator)"]
    end

    subgraph "Visualization Space"
        DCFG["DecoratedCFG"]
        DAST["DecoratedAST"]
        DCode["DecoratedCode"]
    end

    subgraph "Output Formats"
        BNGraph["Binary Ninja FlowGraph"]
        ASCII["ASCII Art (graph-easy)"]
        PNG["Image (Graphviz dot)"]
        HTML["Highlighted HTML (pygments)"]
    end

    CFG -->|from_cfg| DCFG
    AST -->|from_ast| DAST
    RawCode -->|init| DCode

    DCFG -->|export_flowgraph| BNGraph
    DCFG -->|export_ascii| ASCII
    DAST -->|export_plot| PNG
    DCode -->|highlight_html| HTML
```
**Sources:** [decompiler/util/decoration.py:123-145](), [decompiler/util/decoration.py:163-172](), [decompiler/util/decoration.py:215-245]()

---

## Technical Utilities

### ToDotConverter
The `ToDotConverter` class is a utility that iterates over a `networkx.DiGraph` and generates a string in the Graphviz DOT format. It handles the escaping of labels and the mapping of node/edge attributes like `color`, `fillcolor`, and `shape` [decompiler/util/to_dot_converter.py:9-41]().

### CloseableNamedTemporaryFile
Since many visualization tools (like `graph-easy` and `dot`) require file inputs, dewolf uses `CloseableNamedTemporaryFile`. This utility allows the decompiler to:
1.  Create a temporary file.
2.  Write DOT data to it.
3.  **Close** the file handle (allowing external processes to read it on systems like Windows).
4.  Keep the file on disk until the context manager exits, at which point it is deleted [decompiler/util/closeable_named_temporary_file.py:7-29]().

**Sources:** [decompiler/util/to_dot_converter.py:1-41](), [decompiler/util/closeable_named_temporary_file.py:1-30]()

---

## Dependency Visualization
Dewolf can also visualize the variable dependency graph used during the `OutOfSsaTranslation` stage. The `decorate_dependency_graph` function combines the dependency graph (directed edges showing variable definitions) with the `InterferenceGraph` (undirected red edges showing overlapping live ranges) [decompiler/pipeline/ssa/dependency_graph.py:18-37]().

**Title: Out-of-SSA Dependency and Interference Visualization**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Dep["Variable Dependency"]
        Intf["Variable Interference"]
    end

    subgraph "Code Entity Space"
        V1["Variable A"]
        V2["Variable B"]
        DG["dependency_graph_from_cfg"]
        IG["InterferenceGraph"]
    end

    V1 -- "Directed Edge (Score)" --> V2
    V1 -- "Red Undirected Edge" --- V2

    DG -->|Nodes/Edges| V1
    IG -->|Conflict| V1
```
**Sources:** [decompiler/pipeline/ssa/dependency_graph.py:18-37](), [decompiler/pipeline/ssa/outofssatranslation.py:117-119]()

---

# Page: Serialization Framework

# Serialization Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/frontend/binaryninja/handlers/__init__.py](decompiler/frontend/binaryninja/handlers/__init__.py)
- [decompiler/frontend/binaryninja/handlers/symbols.py](decompiler/frontend/binaryninja/handlers/symbols.py)
- [decompiler/util/serialization/bytes_serializer.py](decompiler/util/serialization/bytes_serializer.py)
- [decompiler/util/serialization/demo.py](decompiler/util/serialization/demo.py)
- [tests/samples/src/systemtests/globals.c](tests/samples/src/systemtests/globals.c)

</details>



The serialization framework in `dewolf` provides a robust mechanism for converting complex decompiler state—including Abstract Syntax Trees (AST), Pseudo IR expressions, and logic conditions—into a structured, serializable format (typically JSON-compatible dictionaries). This system is essential for saving/restoring decompiler state, facilitating remote analysis, and enabling regression testing via the Bugfinder tool.

## Core Interfaces and Architecture

The framework is built around a modular architecture where specific serializers handle different layers of the internal representation.

### Serializer and SerializerGroup
The base `Serializer` class defines the interface for all serialization components. A `SerializerGroup` acts as a container that orchestrates multiple sub-serializers, allowing for the recursive serialization of complex nested structures like an AST containing Pseudo IR expressions.

### Data Flow Overview
The serialization process typically follows a top-down traversal of the object graph:
1. **Initiation**: A high-level serializer (e.g., `AstSerializer`) is called on a root object.
2. **Recursive Dispatch**: The serializer identifies the types of child objects and dispatches them to specialized serializers (e.g., `PseudoSerializer` for expressions).
3. **Primitive Conversion**: Objects are reduced to Python primitives (dicts, lists, strings, ints).
4. **Restoration**: The `deserialize` methods perform the inverse, using factory methods and type maps to reconstruct the original class instances.

### System Architecture Diagram
The following diagram illustrates the relationship between the different serializers and the decompiler entities they manage.

"Serialization System Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Decompiler State"]
        B["Saved Session"]
    end

    subgraph "Code Entity Space"
        C["AstSerializer"]
        D["AstNodeSerializer"]
        E["PseudoSerializer"]
        F["Z3Serializer"]
        G["BytesSerializer"]
        
        H["AbstractSyntaxTree"]
        I["AbstractSyntaxTreeNode"]
        J["DataflowObject (IR)"]
        K["LogicCondition"]
    end

    H --> C
    I --> D
    J --> E
    K --> F
    
    C --> D
    D --> E
    E --> G
    
    subgraph "Output Format"
        JSON["JSON / Dictionary"]
    end
    
    C -.-> JSON
    D -.-> JSON
    E -.-> JSON
    F -.-> JSON
```
**Sources:** [decompiler/util/serialization/ast_serializer.py:11-14](), [decompiler/util/serialization/bytes_serializer.py:7-18]()

---

## Specialized Serializers

### AstSerializer and AstNodeSerializer
These components handle the high-level structure of the decompiled code.
*   **AstSerializer**: Manages the `AbstractSyntaxTree` container, including metadata and the root node [decompiler/util/serialization/ast_serializer.py:11-14]().
*   **AstNodeSerializer**: Handles the recursive structure of the AST nodes (e.g., `SeqNode`, `ConditionNode`, `LoopNode`). It preserves the hierarchical relationships and node-specific attributes like branch conditions.

### PseudoSerializer
The `PseudoSerializer` is responsible for the Intermediate Representation (Pseudo IR). It iterates through `DataflowObject` hierarchies, including:
*   **Expressions**: `BinaryOperation`, `UnaryOperation`, `Call`.
*   **Leaf Nodes**: `Variable`, `Constant`, `GlobalVariable`, `Symbol`.

It ensures that type information associated with every expression is preserved during the transition to a serializable format.

### Z3Serializer and Logic Conditions
For stages involving complex control flow restructuring, `dewolf` uses logic conditions. The `Z3Serializer` (and associated logic serializers) handles the conversion of Z3 solver expressions or custom `LogicCondition` objects into a format that can be reloaded without re-running the heavy logic engines.

### BytesSerializer
The `BytesSerializer` provides utility functions to convert raw byte strings from the binary into human-readable or numeric representations based on the target variable type [decompiler/util/serialization/bytes_serializer.py:7-18]().

| Function | Input | Logic | Output |
| :--- | :--- | :--- | :--- |
| `convert_bytes` | `bytes`, `Type` | Checks if `Pointer` and if printable [decompiler/util/serialization/bytes_serializer.py:9-12]() | `str` (utf-8) or hex-encoded string [decompiler/util/serialization/bytes_serializer.py:13-16]() |
| `convert_bytes` | `bytes`, `Type` | Fallback for non-pointers | `int` (via `from_bytes`) [decompiler/util/serialization/bytes_serializer.py:18-18]() |

**Sources:** [decompiler/util/serialization/bytes_serializer.py:1-19]()

---

## Implementation Details: AST Serialization

The serialization of an AST involves capturing the state of the `DecompilerTask`'s syntax tree. This is demonstrated in the internal demo utilities.

### Serialization Workflow
"AST Serialization Data Flow"
```mermaid
sequenceDiagram
    participant D as Decompiler
    participant S as AstSerializer
    participant F as FileSystem
    
    D->>S: serialize(task.syntax_tree)
    activate S
    S->>S: Traverse AST Nodes
    S->>S: Serialize Pseudo Expressions
    S-->>D: return data (dict)
    deactivate S
    D->>F: gzip.open("ast.gz") + json.dump(data)
    
    Note over D,F: Restoration
    
    F->>D: json.load(buffer)
    D->>S: deserialize(data)
    activate S
    S-->>D: return AbstractSyntaxTree
    deactivate S
```
**Sources:** [decompiler/util/serialization/demo.py:7-30]()

### Key Classes and Functions
*   `AstSerializer.serialize(ast)`: Entry point for converting a full tree [decompiler/util/serialization/demo.py:14-14]().
*   `AstSerializer.deserialize(data)`: Reconstructs the tree and validates it against the original state [decompiler/util/serialization/demo.py:30-38]().

---

## Integration with Symbols and Globals

The serialization framework interacts closely with the frontend's symbol lifting. When a `GlobalVariable` or `Symbol` is serialized, the framework relies on the naming and addressing conventions established during the lifting phase.

*   **Symbol Mapping**: The `SymbolHandler` maps Binary Ninja symbol types (e.g., `FunctionSymbol`, `DataSymbol`) to internal `Pseudo` structures [decompiler/frontend/binaryninja/handlers/symbols.py:21-29]().
*   **Name Purging**: Invalid characters in symbols are sanitized before serialization to ensure compatibility with downstream code generators and serializers [decompiler/frontend/binaryninja/handlers/symbols.py:56-67]().

| Symbol Type | Internal Class | Description |
| :--- | :--- | :--- |
| `FunctionSymbol` | `FunctionSymbol` | Standard function entry points [decompiler/frontend/binaryninja/handlers/symbols.py:22-22]() |
| `ImportAddressSymbol` | `ImportedFunctionSymbol` | External library calls [decompiler/frontend/binaryninja/handlers/symbols.py:23-23]() |
| `DataSymbol` | `Symbol` | Generic data references [decompiler/frontend/binaryninja/handlers/symbols.py:25-25]() |

**Sources:** [decompiler/frontend/binaryninja/handlers/symbols.py:16-68](), [decompiler/frontend/binaryninja/handlers/__init__.py:17-30]()

---

# Page: Bugfinder and Regression Testing Tool

# Bugfinder and Regression Testing Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [config.json](config.json)
- [decompile.py](decompile.py)
- [decompiler/util/bugfinder/bugfinder.py](decompiler/util/bugfinder/bugfinder.py)
- [decompiler/util/commandline.py](decompiler/util/commandline.py)
- [decompiler/util/options.py](decompiler/util/options.py)
- [example-config.json](example-config.json)
- [tests/frontend/test-lifting.py](tests/frontend/test-lifting.py)
- [tests/util/test_commandline.py](tests/util/test_commandline.py)

</details>



The Bugfinder is a specialized utility designed for bulk decompilation, error reporting, and regression testing across large binary corpora. It automates the process of running the `dewolf` pipeline against multiple functions and binaries, capturing execution metrics, success rates, and detailed error tracebacks in a structured database.

## Overview and Purpose

The primary goal of the Bugfinder is to identify edge cases, crashes, and performance bottlenecks in the decompiler by subjecting it to a wide variety of binary samples [decompiler/util/bugfinder/bugfinder.py:1-12](). It serves as a regression testing suite where developers can compare results across different Git commits to ensure that new features or optimizations do not introduce regressions [decompiler/util/bugfinder/bugfinder.py:36-39]().

### Key Features
*   **Bulk Decompilation**: Iterates through all functions in a binary that meet specific complexity criteria [decompiler/util/bugfinder/bugfinder.py:177-187]().
*   **Structured Reporting**: Stores results in a SQLite database for easy querying and analysis [decompiler/util/bugfinder/bugfinder.py:54-75]().
*   **Error Capture**: Automatically catches exceptions and records full Python tracebacks to pinpoint pipeline failures [decompiler/util/bugfinder/bugfinder.py:150-156]().
*   **Performance Tracking**: Measures decompilation time per function [decompiler/util/bugfinder/bugfinder.py:142-147]().

---

## Data Flow and System Architecture

The Bugfinder orchestrates the interaction between the `BinaryninjaFrontend`, the `Decompiler` engine, and a SQLite backend managed by `DBConnector`.

### Bugfinder Component Interaction
The following diagram illustrates how the `DecompilerReporter` drives the decompilation process and persists data.

**Diagram: Bugfinder Lifecycle**
```mermaid
graph TD
    subgraph "Input Space"
        Binary["Binary Sample"]
    end

    subgraph "Code Entity Space: decompiler/util/bugfinder/bugfinder.py"
        DR["DecompilerReporter"]
        DB["DBConnector"]
        Iter["iter_function_reports()"]
    end

    subgraph "Code Entity Space: decompile.py"
        Engine["Decompiler"]
    end

    subgraph "Persistence"
        SQLite[("SQLite: dewolf table")]
    end

    Binary --> DR
    DR -- "uses" --> Engine
    DR -- "invokes" --> Iter
    Iter -- "yields record" --> DB
    DB -- "SQL INSERT" --> SQLite
    
    style DR stroke-width:2px
    style DB stroke-width:2px
    style Engine stroke-width:2px
```
**Sources:** [decompiler/util/bugfinder/bugfinder.py:53-158](), [decompile.py:15-26]()

---

## Core Implementation Details

### DecompilerReporter
The `DecompilerReporter` class extends the base `Decompiler` class to add reporting and filtering capabilities [decompiler/util/bugfinder/bugfinder.py:158-163]().

*   **Function Filtering**: It uses `_function_max_basic_blocks` to skip overly complex functions that might hang the pipeline during testing (defaulting to 15 blocks) [decompiler/util/bugfinder/bugfinder.py:164-175]().
*   **Blacklist Support**: It respects the `Frontend.BLACKLIST` to avoid known problematic functions [decompiler/util/bugfinder/bugfinder.py:183-185]().
*   **Reporting Loop**: The `iter_function_reports` method manages the lifecycle of a single binary sample, yielding a dictionary for every function processed [decompiler/util/bugfinder/bugfinder.py:188-196]().

### DBConnector and Schema
The `DBConnector` manages the SQLite database where all telemetry is stored [decompiler/util/bugfinder/bugfinder.py:53-75]().

**Table: `dewolf` Schema Definition**
| Column | Type | Description |
| :--- | :--- | :--- |
| `function_name` | TEXT | Name of the decompiled function [decompiler/util/bugfinder/bugfinder.py:56]() |
| `function_basic_block_count` | INTEGER | Number of basic blocks in the CFG [decompiler/util/bugfinder/bugfinder.py:57]() |
| `sample_hash` | TEXT | SHA256 of the input binary [decompiler/util/bugfinder/bugfinder.py:61]() |
| `dewolf_current_commit` | TEXT | 8-character Git commit hash [decompiler/util/bugfinder/bugfinder.py:65]() |
| `dewolf_exception` | TEXT | Exception message if decompilation failed [decompiler/util/bugfinder/bugfinder.py:68]() |
| `dewolf_traceback` | TEXT | Full Python traceback for debugging [decompiler/util/bugfinder/bugfinder.py:69]() |
| `is_successful` | INTEGER | Boolean (1/0) indicating success [decompiler/util/bugfinder/bugfinder.py:72]() |

**Sources:** [decompiler/util/bugfinder/bugfinder.py:54-75]()

---

## Bulk Decompilation Lifecycle

When running the bugfinder, the following steps are executed for each function found in the binary:

1.  **Metadata Extraction**: Gathers function info (arch, platform, size) via `DBConnector.get_function_info` [decompiler/util/bugfinder/bugfinder.py:128-139]().
2.  **Execution**: Calls `self.decompile(function)` [decompiler/util/bugfinder/bugfinder.py:199-201]().
3.  **Error Handling**:
    *   If successful: Captures the generated C code and execution time [decompiler/util/bugfinder/bugfinder.py:142-147]().
    *   If failure: Catches the exception, formats the traceback using `traceback.format_tb`, and sets `is_successful` to 0 [decompiler/util/bugfinder/bugfinder.py:150-156]().
4.  **Database Commit**: The resulting record is inserted into the `dewolf` table [decompiler/util/bugfinder/bugfinder.py:96-102]().

**Diagram: Error Capture Logic**
```mermaid
flowchart TD
    Start["Start Decompilation Task"] --> Try["Try: decompiler.decompile()"]
    Try --> Success{"Success?"}
    Success -- "Yes" --> RecordSuccess["get_successful_info()
    Store code + time"]
    Success -- "No (Exception)" --> RecordError["get_error_info()
    Capture traceback.format_tb"]
    RecordSuccess --> DBInsert["DBConnector.add(record)"]
    RecordError --> DBInsert
    DBInsert --> End["Commit to SQLite"]

    subgraph "Code Entities"
        RecordSuccess
        RecordError
        DBInsert
    end
```
**Sources:** [decompiler/util/bugfinder/bugfinder.py:141-156](), [decompiler/util/bugfinder/bugfinder.py:196-205]()

---

## Regression Testing Usage

The bugfinder is typically used to compare the stability of the decompiler across different versions.

1.  **Baseline Generation**: Run the bugfinder on a corpus of binaries using a "stable" commit.
2.  **Feature Testing**: Apply changes to the codebase.
3.  **Comparison**: Run the bugfinder again on the same corpus.
4.  **Analysis**: Query the SQLite database to find functions that succeeded in the baseline but fail in the new version, or functions where `dewolf_exception` has changed.

The `get_git_commit()` function ensures that every record is tagged with the specific version of the code that produced it, facilitating exact reproduction of bugs [decompiler/util/bugfinder/bugfinder.py:36-39]().

**Sources:** [decompiler/util/bugfinder/bugfinder.py:36-40](), [decompiler/util/bugfinder/bugfinder.py:123]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [.github/ISSUE_TEMPLATE/question.yaml](.github/ISSUE_TEMPLATE/question.yaml)
- [.github/workflows/extended-pipeline.yml](.github/workflows/extended-pipeline.yml)
- [.github/workflows/pipeline.yml](.github/workflows/pipeline.yml)
- [.github/workflows/pull_request_board.yml](.github/workflows/pull_request_board.yml)
- [decompiler/frontend/binaryninja/handlers/constants.py](decompiler/frontend/binaryninja/handlers/constants.py)
- [decompiler/frontend/binaryninja/handlers/globals.py](decompiler/frontend/binaryninja/handlers/globals.py)
- [decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py](decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py)
- [pytest.ini](pytest.ini)
- [requirements.txt](requirements.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring_blackbox.py](tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring_blackbox.py)
- [tests/pipeline/dataflowanalysis/test_common_subexpression_elimination.py](tests/pipeline/dataflowanalysis/test_common_subexpression_elimination.py)
- [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py](tests/pipeline/dataflowanalysis/test_dead-code-elimination.py)
- [tests/structures/ast/test_syntaxforest.py](tests/structures/ast/test_syntaxforest.py)
- [tests/structures/ast/test_syntaxgraph.py](tests/structures/ast/test_syntaxgraph.py)
- [tests/structures/ast/test_syntaxtree.py](tests/structures/ast/test_syntaxtree.py)
- [tests/test_sample_binaries.py](tests/test_sample_binaries.py)

</details>



The `dewolf` testing infrastructure is designed to ensure correctness across multiple layers of the decompilation process, from initial MLIL lifting to final C code generation. The suite combines fine-grained unit tests for individual pipeline stages with large-scale integration tests using real-world binaries.

## Infrastructure Overview

The testing environment is centered around `pytest` and is organized into three primary categories:

1.  **Unit Tests**: Located in `tests/`, these target specific subsystems like the IR, CFG manipulation, and AST restructuring. They often use synthetic graphs or mocked components to isolate logic.
2.  **Integration Tests**: Found in `test_sample_binaries.py` [tests/test_sample_binaries.py:10-21](), these run the full decompiler against specific binaries and verify output properties (e.g., absence of crashes, correct symbol resolution).
3.  **System Tests**: A corpus of C source files (e.g., `coreutils`, `systemtests`) that are compiled into various architectures and optimization levels to verify the decompiler's end-to-end robustness [tests/conftest.py:61-73]().

### Code-to-System Mapping: Test Organization

The following diagram maps the testing code entities to their functional roles in the infrastructure.

```mermaid
graph TD
    subgraph "Testing Infrastructure"
        CON["conftest.py"] -- "Configures" --> PYT["pytest"]
        PYT -- "Executes" --> UNIT["Unit Tests (tests/pipeline/*)"]
        PYT -- "Executes" --> INT["Integration (test_sample_binaries.py)"]
        
        UNIT -- "Uses" --> MOCK["MockDecompilerTask"]
        INT -- "Spawns" --> CLI["decompile.py (Subprocess)"]
    end

    subgraph "Data Sources"
        SRC["C Samples (tests/samples/src)"] -- "Compiled to" --> BIN["Binaries (tests/samples/bin)"]
        BIN -- "Input for" --> INT
        COR["Coreutils (tests/coreutils/binaries)"] -- "Input for" --> INT
    end

    [tests/conftest.py] --> CON
    [tests/test_sample_binaries.py] --> INT
    [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py:15-19] --> MOCK
```
Sources: [tests/conftest.py:11-46](), [tests/test_sample_binaries.py:10-21](), [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py:15-19]()

---

## Unit and Integration Patterns

`dewolf` utilizes several specialized patterns to test complex pipeline logic without requiring a full Binary Ninja environment for every test case.

*   **Mocking**: The `MockDecompilerTask` [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py:15-19]() is frequently used to provide a minimal environment containing only a `ControlFlowGraph` for dataflow analysis tests.
*   **Synthetic Graph Construction**: Tests for restructuring and optimization manually construct `BasicBlock` and `Edge` objects to create specific topological challenges for the decompiler [tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring_blackbox.py:49-96]().
*   **Regression Tracking**: The `test_sample_binaries.py` suite includes specific tests for reported issues (e.g., `test_issue_70`) and verifies that complex structures like WinAPI IAT entries are handled correctly [tests/test_sample_binaries.py:77-89]().

For details, see [Unit and Integration Test Patterns](#12.1).

---

## CI/CD and Automation

The project uses GitHub Actions to automate testing and releases. The workflows are designed to handle the dependency on Binary Ninja by utilizing a Docker-based execution environment.

### Workflow Execution Flow

The CI system manages the lifecycle from code push to artifact generation.

```mermaid
graph LR
    PUSH["Push / PR"] --> PIPE["pipeline.yml"]
    PIPE --> DOCKER["Build Docker (dewolf)"]
    DOCKER --> FMT["make check-format"]
    DOCKER --> TEST["make (pytest)"]
    TEST -- "Failure" --> ARTI["Upload Crash Reports"]
    
    CRON["Scheduled (Daily)"] --> EXT["extended-pipeline.yml"]
    EXT --> EXTEST["make extendedtests"]
```
Sources: [.github/workflows/pipeline.yml:1-39](), [.github/workflows/extended-pipeline.yml:1-35]()

*   **Standard Pipeline**: Triggered on every push/PR, it runs format checks and the core test suite [.github/workflows/pipeline.yml:3-7]().
*   **Extended Pipeline**: A daily scheduled workflow that runs the decompiler against a larger corpus (e.g., `coreutils`) to find edge-case crashes [.github/workflows/extended-pipeline.yml:4-5]().
*   **Release Automation**: Handles versioning and automated quarterly releases.

For details, see [CI/CD Workflows and Release Automation](#12.2).

---

## Test Configuration

The suite is configured via `pytest.ini` and `conftest.py`. Key features include:
*   **Custom CLI Options**: Options like `--fulltests`, `--systemtests`, and `--coreutils` allow developers to toggle between fast unit tests and slow, exhaustive binary analysis [tests/conftest.py:11-19]().
*   **Dynamic Test Generation**: `pytest_generate_tests` automatically discovers C source files in the `tests/samples` directory, ensuring that new samples are tested across all supported architectures (x86/x64) and optimization levels (O0-O3) [tests/conftest.py:29-41]().

Sources: [tests/conftest.py:11-41](), [pytest.ini](), [requirements.txt:8-9]()

---

# Page: Unit and Integration Test Patterns

# Unit and Integration Test Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/frontend/binaryninja/handlers/constants.py](decompiler/frontend/binaryninja/handlers/constants.py)
- [decompiler/frontend/binaryninja/handlers/globals.py](decompiler/frontend/binaryninja/handlers/globals.py)
- [decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py](decompiler/pipeline/dataflowanalysis/common_subexpression_elimination.py)
- [pytest.ini](pytest.ini)
- [requirements.txt](requirements.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/pipeline/dataflowanalysis/test_common_subexpression_elimination.py](tests/pipeline/dataflowanalysis/test_common_subexpression_elimination.py)
- [tests/samples/others/issue-70.bin](tests/samples/others/issue-70.bin)
- [tests/samples/src/systemtests/test_switch.c](tests/samples/src/systemtests/test_switch.c)
- [tests/test_sample_binaries.py](tests/test_sample_binaries.py)

</details>



The dewolf test infrastructure is designed to validate the decompiler pipeline across multiple levels of abstraction, from individual IR transformations to full-scale binary decompilation. The suite leverages `pytest` and a set of specialized mock objects and fixtures to ensure correctness in control flow restructuring, expression propagation, and C code generation.

## Mocking and Pipeline Fixtures

Most unit tests for pipeline stages utilize a `MockDecompilerTask` pattern. Since pipeline stages require a `DecompilerTask` context (containing the CFG, AST, and options), tests construct synthetic graphs and wrap them in a task object to isolate the logic of a specific stage.

### The DecompilerTask Context
A `DecompilerTask` acts as the primary data container throughout the pipeline execution. In a test environment, it is initialized with a manually constructed `ControlFlowGraph` and a set of `Options`.

| Component | Role in Testing |
| :--- | :--- |
| `ControlFlowGraph` | Built using `BasicBlock` and `Edge` objects to simulate specific code structures. |
| `Options` | Configured via `options.set(key, value)` to test different optimization thresholds or SSA modes. |
| `DecompilerTask` | The container passed to the `.run()` method of a `PipelineStage`. |

```mermaid
graph TD
    subgraph "Test Setup"
        A["Synthetic CFG Construction"] --> B["Options Configuration"]
        B --> C["DecompilerTask(cfg, options)"]
    end
    subgraph "Execution"
        C --> D["PipelineStage.run(task)"]
    end
    subgraph "Validation"
        D --> E["Assert CFG/AST State"]
    end
```
Sources: [decompiler/task.py:1-50](), [tests/pipeline/dataflowanalysis/test_common_subexpression_elimination.py:33-36]()

## Synthetic Graph Construction

Tests for CFG-based optimizations (like CSE or Dead Code Elimination) programmatically build `ControlFlowGraph` instances. This allows for precise targeting of edge cases, such as complex loop headers or aliased memory access.

### CFG Test Pattern
1.  **Node Creation**: Instantiate `BasicBlock` objects with a list of `Instruction` subclasses (e.g., `Assignment`, `Call`, `Phi`).
2.  **Edge Definition**: Use `TrueCase`, `FalseCase`, and `UnconditionalEdge` to define the topology.
3.  **Transformation**: Run the stage.
4.  **Inspection**: Compare the resulting instruction list or graph structure against expected `pseudo` IR objects.

```python
# Example from CSE tests
def test_trivial_cse():
    cfg = ControlFlowGraph()
    node = BasicBlock(0, instructions=[
        Assignment(Variable("a"), expr1),
        Assignment(Variable("b"), expr1) # Redundant
    ])
    cfg.add_node(node)
    _run_cse(cfg)
    # Validate that 'b' now uses the replacement variable
```
Sources: [tests/pipeline/dataflowanalysis/test_common_subexpression_elimination.py:144-160](), [decompiler/structures/graphs/cfg.py:1-100]()

## Integration Tests: test_sample_binaries.py

Integration tests perform end-to-end validation by invoking the decompiler on actual binaries and checking the emitted C code for specific patterns. These tests ensure that the frontend (Binary Ninja lifting), pipeline, and backend (Code Generation) work in unison.

### Key Integration Patterns
*   **Deduplication**: Ensuring symbols or function arguments are not declared multiple times [tests/test_sample_binaries.py:49-56]().
*   **Symbol Resolution**: Verifying that IAT/GOT entries (like WinAPI `GetModuleHandleW`) are correctly identified as function calls rather than raw pointers [tests/test_sample_binaries.py:83-89]().
*   **Struct Member Access**: Validating that pointer offsets are correctly recovered as named struct members (e.g., `->_IO_read_ptr`) [tests/test_sample_binaries.py:66-75]().
*   **Tailcall Recovery**: Checking that the decompiler emits `return function(...)` for tail-optimized calls [tests/test_sample_binaries.py:58-65]().

### Integration Test Flow
```mermaid
graph LR
    subgraph "test_sample_binaries.py"
        Binary["Binary Sample (.bin/.exe)"] --> CLI["subprocess: decompile.py"]
        CLI --> Output["C Source String"]
        Output --> Regex["Regex/String Match"]
        Regex --> Result["Assertion"]
    end
```
Sources: [tests/test_sample_binaries.py:10-89]()

## Test Corpus and Discovery

The test suite uses a tiered approach to binary testing, managed via `conftest.py` and custom `pytest` markers.

### Coreutils Corpus
The `coreutils` test set uses a predefined list of functions from standard Linux utilities (e.g., `sha224sum`, `ls`).
*   **Discovery**: `_discover_coreutils_tests()` reads from `tests/coreutils/functions.txt` [tests/conftest.py:85-93]().
*   **Execution**: These are often marked to be skipped in standard CI unless `--coreutils` is specified [tests/conftest.py:21-27]().

### System and Full Tests
*   **System Tests**: Focus on specific C features (switches, loops, gotos) compiled with `-O0` on x86 [tests/conftest.py:75-83]().
*   **Full Tests**: Run across all optimization levels and architectures [tests/conftest.py:61-73]().
*   **Source-to-Binary Mapping**: The `_parse_makefile()` function extracts paths from the project `Makefile` to locate the corresponding compiled binaries for given C source files [tests/conftest.py:120-135]().

### Crash Reporting
When an integration test fails, the `__add_sample_to_crashed_sample_folder` helper copies the offending binary to a `crash_reports/` directory to facilitate manual debugging with the Binary Ninja GUI [tests/test_sample_binaries.py:23-29]().

Sources: [tests/conftest.py:11-135](), [tests/test_sample_binaries.py:1-30]()

---

# Page: CI/CD Workflows and Release Automation

# CI/CD Workflows and Release Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/issue-branch.yml](.github/issue-branch.yml)
- [.github/workflows/create-issue-branch.yml](.github/workflows/create-issue-branch.yml)
- [.github/workflows/extended-pipeline.yml](.github/workflows/extended-pipeline.yml)
- [.github/workflows/pipeline.yml](.github/workflows/pipeline.yml)
- [.github/workflows/pull_request_board.yml](.github/workflows/pull_request_board.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [plugin.json](plugin.json)
- [tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring_blackbox.py](tests/pipeline/controlflowanalysis/test_pattern_independent_restructuring_blackbox.py)
- [tests/pipeline/dataflowanalysis/test_dead-code-elimination.py](tests/pipeline/dataflowanalysis/test_dead-code-elimination.py)
- [tests/structures/ast/test_syntaxforest.py](tests/structures/ast/test_syntaxforest.py)
- [tests/structures/ast/test_syntaxgraph.py](tests/structures/ast/test_syntaxgraph.py)
- [tests/structures/ast/test_syntaxtree.py](tests/structures/ast/test_syntaxtree.py)
- [update_for_release.py](update_for_release.py)

</details>



This page describes the automated processes governing the dewolf decompiler's lifecycle, including continuous integration (CI), extended regression testing, and the quarterly release mechanism. The automation is primarily implemented via GitHub Actions and custom Python scripts for version management.

## Continuous Integration Pipelines

The dewolf project maintains two distinct CI pipelines to balance fast feedback for developers with exhaustive testing against large binary corpora.

### Standard Pipeline (`pipeline.yml`)
The standard pipeline is triggered on every push to the `main` branch and on every pull request [ .github/workflows/pipeline.yml:3-8](). Its primary goal is to ensure code quality and basic functional correctness.

1.  **Environment Setup**: Initializes an Ubuntu runner and decodes the Binary Ninja license from GitHub Secrets [ .github/workflows/pipeline.yml:11-18]().
2.  **Binary Ninja Download**: Retrieves the Binary Ninja headless environment required for lifting [ .github/workflows/pipeline.yml:19-21]().
3.  **Dockerization**: Builds a Docker image using the project's `Dockerfile` to ensure a consistent execution environment [ .github/workflows/pipeline.yml:22-24]().
4.  **Format Check**: Executes `make check-format`, which utilizes `black` to verify PEP8 compliance [ .github/workflows/pipeline.yml:25-27]().
5.  **Test Execution**: Runs the default test suite via `make`. If failures occur, artifacts (crash reports and tracebacks) are uploaded for debugging [ .github/workflows/pipeline.yml:28-38]().

### Extended Pipeline (`extended-pipeline.yml`)
Due to the computational cost of decompiling large binary corpora (e.g., coreutils), extended tests are separated into a daily scheduled workflow [ .github/workflows/extended-pipeline.yml:3-6]().

*   **Schedule**: Runs at 00:00 UTC daily.
*   **Command**: Executes `make extendedtests` inside the Docker container [ .github/workflows/extended-pipeline.yml:27]().
*   **Artifacts**: Similar to the standard pipeline, it captures crash reports from `artifacts/*` for up to 7 days [ .github/workflows/extended-pipeline.yml:28-35]().

Sources: [ .github/workflows/pipeline.yml:1-39](), [ .github/workflows/extended-pipeline.yml:1-35]()

## Release Automation

Dewolf follows a quarterly automated release cycle. The automation ensures that version numbers are consistent across the codebase and GitHub tags.

### Quarterly Release Workflow (`release.yml`)
This workflow is scheduled to run on the 1st day of every 3rd month (`0 0 1 */3 *`) [ .github/workflows/release.yml:6]().

| Step | Action | Code Entity |
| :--- | :--- | :--- |
| **1. Versioning** | Calculates new version based on current date. | `update_for_release.py` |
| **2. Metadata Update** | Updates `version` field in `plugin.json`. | `update_for_release.py` |
| **3. Git Commit** | Commits updated `plugin.json` to `main`. | `release.yml` [ .github/workflows/release.yml:31-36]() |
| **4. Tagging** | Creates a git tag (e.g., `v2024-01-01`). | `release.yml` [ .github/workflows/release.yml:35]() |
| **5. GitHub Release** | Generates a formal GitHub Release entry. | `softprops/action-gh-release` |

### Date-Based Versioning Logic
The `update_for_release.py` script manages version strings using the format `YYYY-MM-DD`. If multiple releases occur on the same day, it appends a patch increment (e.g., `2024-01-01.1`) [ update_for_release.py:12-18]().

**Workflow Data Flow:**
```mermaid
graph TD
    A["release.yml (Cron/Manual)"] --> B["update_for_release.py"]
    B --> C["Read plugin.json"]
    C --> D["Calculate Date-based Version"]
    D --> E["Check existing git tags"]
    E --> F["Increment patch if needed"]
    F --> G["Write new version to plugin.json"]
    G --> H["Print version to GITHUB_OUTPUT"]
    H --> I["Git Commit & Tag"]
    I --> J["Create GitHub Release"]
```
Sources: [ .github/workflows/release.yml:1-43](), [ update_for_release.py:1-31]()

## Project Management Workflows

### Issue to Branch Automation
The project uses `create-issue-branch.yml` to streamline the transition from bug report to development.
*   **Mode**: `chatops` [ .github/issue-branch.yml:1]().
*   **Behavior**: When a developer triggers the branch creation from an issue, it automatically creates a branch, opens a draft PR, and syncs labels, assignees, and milestones [ .github/issue-branch.yml:3-8]().

### Pull Request Board
The `pull_request_board.yml` workflow automates the movement of PRs across the project's internal Kanban board, ensuring that "Ready for Review" or "Changes Requested" statuses are reflected in the project management view.

Sources: [ .github/issue-branch.yml:1-9]()

## Infrastructure and Tooling

### Docker Environment
The CI pipelines rely on a `Dockerfile` that encapsulates all system dependencies, including:
*   **Python 3.10+**: Core execution environment [ README.md:26]().
*   **astyle**: Used for formatting decompiled C code [ README.md:28]().
*   **libgraph-easy-perl**: Used for ASCII graph visualization in tests [ README.md:29]().

### Version Synchronization
The version defined in `plugin.json` is the single source of truth for the decompiler version, used by both the Binary Ninja plugin manager and the CLI [ update_for_release.py:20-27]().

**System-Code Association Map:**
```mermaid
graph LR
    subgraph "CI Space"
        P["pipeline.yml"]
        EP["extended-pipeline.yml"]
    end

    subgraph "Code Entity Space"
        P -->|"calls"| M["Makefile (make)"]
        EP -->|"calls"| MET["Makefile (make extendedtests)"]
        M -->|"runs"| PYT["pytest"]
        MET -->|"runs"| TS["test_sample_binaries.py"]
    end

    subgraph "Release Space"
        R["release.yml"] -->|"executes"| UFR["update_for_release.py"]
        UFR -->|"updates"| PJ["plugin.json"]
    end
```

Sources: [ README.md:21-35](), [ .github/workflows/pipeline.yml:27-31](), [ update_for_release.py:20-27]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/backend/codegenerator.py](decompiler/backend/codegenerator.py)
- [decompiler/frontend/binaryninja/frontend.py](decompiler/frontend/binaryninja/frontend.py)
- [decompiler/pipeline/commons/expressionpropagationcommons.py](decompiler/pipeline/commons/expressionpropagationcommons.py)
- [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py](decompiler/pipeline/controlflowanalysis/readability_based_refinement.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder.py)
- [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_condition.py](decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_condition.py)
- [decompiler/pipeline/pipeline.py](decompiler/pipeline/pipeline.py)
- [decompiler/structures/ast/ast_nodes.py](decompiler/structures/ast/ast_nodes.py)
- [decompiler/structures/ast/condition_symbol.py](decompiler/structures/ast/condition_symbol.py)
- [decompiler/structures/ast/syntaxforest.py](decompiler/structures/ast/syntaxforest.py)
- [decompiler/structures/logic/custom_logic.py](decompiler/structures/logic/custom_logic.py)
- [decompiler/structures/logic/interface_decorators.py](decompiler/structures/logic/interface_decorators.py)
- [decompiler/structures/logic/logic_condition.py](decompiler/structures/logic/logic_condition.py)
- [decompiler/structures/logic/logic_interface.py](decompiler/structures/logic/logic_interface.py)
- [decompiler/structures/pseudo/expressions.py](decompiler/structures/pseudo/expressions.py)
- [decompiler/structures/pseudo/operations.py](decompiler/structures/pseudo/operations.py)
- [decompiler/structures/pseudo/typing.py](decompiler/structures/pseudo/typing.py)
- [decompiler/task.py](decompiler/task.py)
- [decompiler/util/default.json](decompiler/util/default.json)
- [decompiler/util/iteration_util.py](decompiler/util/iteration_util.py)
- [tests/pipeline/controlflowanalysis/restructuring_commons/test_condition_aware_refinement.py](tests/pipeline/controlflowanalysis/restructuring_commons/test_condition_aware_refinement.py)
- [tests/pipeline/controlflowanalysis/test_readability_based_refinement.py](tests/pipeline/controlflowanalysis/test_readability_based_refinement.py)
- [tests/pipeline/dataflowanalysis/test_expression_propagation.py](tests/pipeline/dataflowanalysis/test_expression_propagation.py)
- [tests/structures/logic/test_custom_logic.py](tests/structures/logic/test_custom_logic.py)
- [tests/structures/logic/test_logic_condition.py](tests/structures/logic/test_logic_condition.py)
- [tests/structures/logic/test_z3_logic.py](tests/structures/logic/test_z3_logic.py)
- [tests/structures/pseudo/test_typing.py](tests/structures/pseudo/test_typing.py)

</details>



This glossary defines the technical terms, abbreviations, and domain-specific concepts used throughout the **dewolf** decompiler. It serves as a reference for onboarding engineers to understand the internal vocabulary and the associated code entities.

## Core Decompiler Pipeline Concepts

### DecompilerTask
The primary container for a single function's decompilation lifecycle. It holds the input (Binary Ninja function), the intermediate states (CFG, AST), and the final output (C code). If an error occurs, the task is marked as failed via `fail()`.
*   **Implementation:** `DecompilerTask` in [decompiler/task.py:20-110]()
*   **Key Attributes:** `cfg`, `ast`, `complex_types`, `options`.

### Pipeline (DecompilerPipeline)
 The engine that orchestrates the transformation of a `DecompilerTask` through successive stages. It categorizes stages into `PREPROCESSING_STAGES`, `CFG_STAGES`, `POSTPROCESSING_STAGES`, and `AST_STAGES`.
*   **Implementation:** `DecompilerPipeline` in [decompiler/pipeline/pipeline.py:15-100]()
*   **Execution Flow:** `Pipeline.run()` iterates through stages, passing the `DecompilerTask` to each.

### PipelineStage
An abstract interface representing a single transformation or analysis pass in the pipeline.
*   **Implementation:** `PipelineStage` in [decompiler/pipeline/stage.py:1-20]()

---

## Intermediate Representation (IR) Concepts

### DataflowObject
The base class for all objects participating in the IR, including expressions and instructions.
*   **Implementation:** `DataflowObject` in [decompiler/structures/pseudo/expressions.py:56-109]()
*   **Method:** `accept(visitor)` implements the visitor pattern for IR traversal.

### Expression
A `DataflowObject` that represents a value (e.g., Variable, Constant, Operation). Every expression must have a `Type`.
*   **Implementation:** `Expression` in [decompiler/structures/pseudo/expressions.py:111-131]()

### Variable
Represents a storage location, often derived from SSA (Static Single Assignment) form. It includes metadata like `ssa_name` and whether it is `is_aliased`.
*   **Implementation:** `Variable` in [decompiler/structures/pseudo/expressions.py:270-350]()

### Operation
An expression representing a transformation on one or more operands (e.g., `plus`, `minus`, `dereference`).
*   **Implementation:** `Operation` in [decompiler/structures/pseudo/operations.py:180-230]()
*   **Enum:** `OperationType` defines all valid opcodes [decompiler/structures/pseudo/operations.py:24-78]().

### Complexity
A heuristic score assigned to `DataflowObjects` to guide readability optimizations (e.g., loop recovery).
*   **Calculation:** `Operation.complexity` is the sum of its operands' complexities [decompiler/structures/pseudo/operations.py:231-234]().

**IR Hierarchy Diagram:**

```mermaid
graph TD
    subgraph "Code Entity Space"
        DFO["DataflowObject (expressions.py)"]
        EXPR["Expression (expressions.py)"]
        INSTR["Instruction (instructions.py)"]
        OP["Operation (operations.py)"]
        VAR["Variable (expressions.py)"]
        CONST["Constant (expressions.py)"]
        ASSIGN["Assignment (instructions.py)"]
    end

    DFO --> EXPR
    DFO --> INSTR
    EXPR --> OP
    EXPR --> VAR
    EXPR --> CONST
    INSTR --> ASSIGN
```
Sources: [decompiler/structures/pseudo/expressions.py:56-131](), [decompiler/structures/pseudo/operations.py:180-195]()

---

## Control Flow & Restructuring Concepts

### ControlFlowGraph (CFG)
A directed graph where nodes are `BasicBlocks` and edges represent control flow transitions.
*   **Implementation:** `ControlFlowGraph` in [decompiler/structures/graphs/cfg.py:10-150]()

### Reaching Condition (LogicCondition)
A boolean formula representing the logical requirements to reach a specific point in the code. dewolf uses logic engines (Z3 or a custom engine) to simplify these conditions.
*   **Implementation:** `LogicCondition` in [decompiler/structures/logic/logic_condition.py:10-200]()
*   **Context:** Managed by `ConditionHandler` [decompiler/structures/ast/condition_symbol.py:8-50]().

### Abstract Syntax Tree (AST)
The tree representation of the program structure (loops, conditionals, sequences) generated after restructuring the CFG.
*   **Implementation:** `AbstractSyntaxTree` in [decompiler/structures/ast/syntaxtree.py:10-100]()
*   **Nodes:** `SeqNode`, `CodeNode`, `ConditionNode`, `LoopNode`, `SwitchNode` defined in [decompiler/structures/ast/ast_nodes.py:38-180]().

### Abstract Syntax Forest
A collection of disjoint ASTs used during the restructuring process before they are merged into a single root.
*   **Implementation:** `AbstractSyntaxForest` in [decompiler/structures/ast/syntaxforest.py:25-150]()

**Restructuring Flow Diagram:**

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        CFG_L["Control Flow Graph"]
        STRUCT["Restructuring"]
        AST_L["Syntax Tree"]
    end

    subgraph "Code Entity Space"
        CFG_C["ControlFlowGraph (cfg.py)"]
        PIR["PatternIndependentRestructuring (restructuring.py)"]
        ASF["AbstractSyntaxForest (syntaxforest.py)"]
        AST_C["AbstractSyntaxTree (syntaxtree.py)"]
    end

    CFG_L -- implements --> CFG_C
    STRUCT -- implements --> PIR
    AST_L -- implements --> AST_C

    CFG_C --> PIR
    PIR --> ASF
    ASF --> AST_C
```
Sources: [decompiler/structures/graphs/cfg.py:10-20](), [decompiler/structures/ast/syntaxforest.py:25-50](), [decompiler/structures/ast/syntaxtree.py:10-20]()

---

## Analysis & Optimization Terms

### Expression Propagation (EP)
The process of substituting variable uses with their definitions to simplify code and recover complex expressions.
*   **Implementation:** `ExpressionPropagation` in [decompiler/pipeline/controlflowanalysis/expressionpropagation.py:10-100]()
*   **Base Class:** `ExpressionPropagationBase` [decompiler/pipeline/commons/expressionpropagationcommons.py:30-80]().

### Condition-Aware Refinement (CAR)
A framework for refining the AST structure by using logic engines to prove implications between reaching conditions, primarily used for `SwitchNode` recovery.
*   **Implementation:** `ConditionBasedRefinement` in [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement.py:1-50]()
*   **Utility:** `MissingCaseFinderCondition` [decompiler/pipeline/controlflowanalysis/restructuring_commons/condition_aware_refinement_commons/missing_case_finder_condition.py:22-44]().

### Readability-Based Refinement
Post-restructuring stages that transform low-level constructs (like `while(true) { if(c) break; ... }`) into high-level C constructs (like `for` loops).
*   **Implementation:** `ReadabilityBasedRefinement` in [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:1-30]()
*   **Logic:** `WhileLoopReplacer` [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py:47-112]().

---

## Type System Terms

### Integer / Float / Pointer / ArrayType
Concrete implementations of the `Type` interface representing standard C-style types.
*   **Implementation:** `Integer`, `Float`, `Pointer`, `ArrayType` in [decompiler/structures/pseudo/typing.py:46-190]()

### CustomType
A type defined by a string name, used for `void`, `bool`, or user-defined structs.
*   **Implementation:** `CustomType` in [decompiler/structures/pseudo/typing.py:191-220]()

### ComplexType
Represents high-level data structures like `Struct`, `Union`, or `Enum`.
*   **Implementation:** `ComplexType` in [decompiler/structures/pseudo/complextypes.py:1-100]()

---

## Abbreviations & Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **BN** | Binary Ninja | `decompiler/frontend/binaryninja/` |
| **MLIL** | Medium Level Intermediate Language (Binary Ninja IR) | `decompiler/frontend/binaryninja/parser.py` |
| **SSA** | Static Single Assignment | `decompiler/pipeline/ssa/` |
| **RC** | Reaching Condition | `AbstractSyntaxTreeNode.reaching_condition` |
| **CSE** | Common Subexpression Elimination | `CommonSubexpressionElimination` |
| **EPM** | Expression Propagation Memory | `ExpressionPropagationMemory` |
| **CAR** | Condition-Aware Refinement | `ConditionBasedRefinement` |

Sources: [decompiler/util/default.json:27-31](), [decompiler/structures/ast/ast_nodes.py:53-54](), [decompiler/pipeline/commons/expressionpropagationcommons.py:30-50]()
# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [main.go](main.go)

</details>



Poryscript is a higher-level domain-specific language (DSL) designed to streamline the creation of scripts for Pokémon GBA decompilation projects, such as [pokeemerald](https://github.com/pret/pokeemerald), [pokefirered](https://github.com/pret/pokefirered), and [pokeruby](https://github.com/pret/pokeruby) [README.md:8-8](). It functions as a transpiler that converts Poryscript source (typically `.pory` files) into standard GBA assembly macros (`.inc` files) used by the `as` assembler [README.md:84-87]().

By providing high-level control flow constructs and automated data management, Poryscript eliminates the need for manual label management and the "spaghetti code" often associated with raw GBA scripting.

### Key Advantages
*   **Modern Control Flow**: Support for `if`, `elif`, `else`, `while`, `do...while`, and `switch` statements [README.md:9-9]().
*   **Automated Formatting**: Inline text and movement data with automatic line-break calculation and pixel-width validation [README.md:10-11]().
*   **Map Script Organization**: A dedicated `mapscripts` block for structured map-level logic [README.md:12-12]().
*   **Compile-Time Logic**: Constant evaluation and conditional compilation switches via `poryswitch` [README.md:42-45]().

Sources: [README.md:1-13](), [README.md:84-87]()

---

### Role in the Toolchain

Poryscript sits between the developer and the project's assembly build process. It is typically integrated into the project `Makefile` to automatically generate `.inc` files from `.pory` files before the main assembly phase [README.md:100-124]().

#### Data Flow Diagram
This diagram shows how the `main.go` entry point coordinates the transformation from Poryscript source to GBA assembly.

```mermaid
graph LR
    subgraph "Input Space"
        A[".pory Source File"]
        B["font_config.json"]
        C["command_config.json"]
    end

    subgraph "poryscript Tool"
        direction TB
        D["lexer.New"] --> E["parser.New"]
        E --> F["parser.ParseProgram"]
        F --> G["emitter.New"]
        G --> H["emitter.Emit"]
    end

    subgraph "Output Space"
        I[".inc Assembly File"]
    end

    A --> D
    B --> E
    C --> E
    H --> I
```

Sources: [main.go:131-155](), [README.md:100-124]()

---

### System Architecture

The Poryscript compiler is structured as a classic pipeline. The `main` function initializes the `lexer`, which feeds the `parser` to produce an Abstract Syntax Tree (AST). The `emitter` then walks this tree to generate the final assembly [main.go:140-147]().

#### Code Entity Map
The following diagram maps the logical stages of compilation to the specific internal packages and primary functions responsible for the transformation.

```mermaid
graph TD
    subgraph "Frontend (lexer/parser)"
        L["lexer.Lexer"] -- "tokens" --> P["parser.Parser"]
        P -- "AST (ast.Program)" --> AST["ast.Node Tree"]
    end

    subgraph "Backend (emitter)"
        AST -- "Walk" --> EM["emitter.Emitter"]
        EM -- "Optimization Pass" --> OPT["emitter.optimize"]
        OPT -- "String Output" --> OUT["Assembly Code"]
    end

    subgraph "Configuration"
        FC["font_config.json"] -.-> P
        CC["command_config.json"] -.-> P
    end
```

Sources: [main.go:13-16](), [main.go:140-150]()

---

### Wiki Map

The documentation is organized to support both users of the language and developers looking to modify the compiler.

#### [Getting Started](#1.1)
Provides instructions for installing the binary, setting up the tool as a Git submodule, and modifying the `pokeemerald` or `pokefirered` `Makefile` to automate the build process. For details, see [Getting Started](#1.1).

#### [CLI Reference](#1.2)
A complete technical reference for the `poryscript` command-line interface, including flags for optimization (`-optimize`), line markers (`-lm`), and font configuration (`-fc`). For details, see [CLI Reference](#1.2).

#### Language Reference
Comprehensive guides on Poryscript syntax, including:
*   **[Script Blocks and Control Flow](#2.1)**: Logic blocks and branching.
*   **[Data Blocks: text, movement, mart, and raw](#2.2)**: Defining `text`, `movement`, `mart`, and `raw` data.
*   **[mapscripts Block](#2.3)**: Handling `mapscripts` table entries.
*   **[Operators and Expressions](#2.4)**: Using `var()`, `flag()`, and the `format()` text engine.

#### Internal Architecture
For developers contributing to the Go codebase:
*   **[Compiler Architecture](#3)**: Details on the `lexer`, `parser`, and `ast` packages.
*   **[Emitter](#3.3)**: How the compiler decomposes high-level logic into assembly chunks and branches.
*   **[Text Formatting Engine](#5)**: Deep dive into pixel-width calculations and word-wrapping logic.

Sources: [README.md:16-53]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/go-dev.yml](.github/workflows/go-dev.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [go.mod](go.mod)
- [install.sh](install.sh)

</details>



This page provides a technical guide for setting up `poryscript` within a Pokémon GBA decompilation environment. It covers installation from pre-built binaries, building from source using the Go toolchain, and integrating the compiler into a project's `Makefile` for automated build pipelines.

## Installation Methods

### Binary Installation (Recommended)
The fastest way to get started is to download the platform-specific release (Linux, macOS, or Windows) from the [Releases](https://github.com/huderlem/poryscript/releases) page [README.md:14-14](). 

A standard installation requires three files in the `tools/poryscript/` directory of your decompilation project [README.md:91-97]():
1. The `poryscript` executable (or `poryscript.exe` for Windows/WSL).
2. `font_config.json`: Defines pixel widths and line constraints for text formatting.
3. `command_config.json`: Defines `AutoVar` command behaviors for conditional logic.

### Building from Source
Poryscript is written in Go (requires version 1.13+) [go.mod:1-3](). Building from source is useful for development or when using Poryscript as a Git submodule.

The `Makefile` manages the build process by identifying all non-test source files across the core packages [Makefile:13-15]().

```bash
# Clone and build
git clone https://github.com/huderlem/poryscript
cd poryscript
make
```

The build process follows this flow:

**Source to Binary Data Flow**
```mermaid
graph TD
    subgraph "Go Toolchain"
        main["main.go"]
        pkg_ast["ast/*.go"]
        pkg_lexer["lexer/*.go"]
        pkg_parser["parser/*.go"]
        pkg_emitter["emitter/*.go"]
        go_build["'go build'"]
    end

    main --> go_build
    pkg_ast --> go_build
    pkg_lexer --> go_build
    pkg_parser --> go_build
    pkg_emitter --> go_build
    
    go_build --> bin["poryscript (Executable)"]
    
    subgraph "External Dependencies"
        bin -.-> font_cfg["font_config.json"]
        bin -.-> cmd_cfg["command_config.json"]
    end
```
**Sources:** [Makefile:7-25](), [go.mod:1-3](), [.github/workflows/go-dev.yml:29-30]()

## Project Integration

To automate the compilation of `.pory` files into `.inc` assembly files during the ROM build process, the project's `Makefile` must be modified.

### 1. Define the Tool Path
Add the `SCRIPT` variable to the tools section of the `Makefile` [README.md:101-106]().
```makefile
SCRIPT := $(TOOLS_DIR)/poryscript/poryscript$(EXE)
```

### 2. Register Generated Targets
Tell the build system to look for `.pory` files in the `data/` directory and treat their corresponding `.inc` files as build targets [README.md:107-113]().
```makefile
AUTO_GEN_TARGETS += $(patsubst %.pory,%.inc,$(shell find data/ -type f -name '*.pory'))

generated: $(AUTO_GEN_TARGETS)
```

### 3. Define the Pattern Rule
Create a rule that invokes `poryscript` whenever a `.pory` file is updated. This ensures that `font_config.json` and `command_config.json` are passed to the CLI [README.md:121-124]().
```makefile
data/%.inc: data/%.pory; $(SCRIPT) -i $< -o $@ -fc tools/poryscript/font_config.json -cc tools/poryscript/command_config.json
```

**Sources:** [README.md:89-124]()

## Running the CLI

The `poryscript` CLI operates as a pipe or a file-to-file translator. By default, it reads from `stdin` and writes to `stdout` [README.md:57-76]().

### Basic Command Usage
```bash
# Manual compilation
./poryscript -i data/scripts/myscript.pory -o data/scripts/myscript.inc
```

### Key CLI Flags
| Flag | Description | Default |
| :--- | :--- | :--- |
| `-i` | Input `.pory` file path | `stdin` |
| `-o` | Output `.inc` file path | `stdout` |
| `-cc` | Path to `command_config.json` | `command_config.json` |
| `-fc` | Path to `font_config.json` | `font_config.json` |
| `-optimize` | Enables size optimization of compiled bytecode | `true` |
| `-lm` | Includes line markers for better ROM compilation errors | `true` |

**Sources:** [README.md:59-82]()

## System Architecture Overview

When the CLI is executed, it initializes the compilation pipeline. The following diagram bridges the high-level installation concepts to the internal code entities.

**CLI Execution and Component Initialization**
```mermaid
graph LR
    subgraph "Natural Language Space"
        CLI_Call["CLI Execution"]
        Input["Source Code (.pory)"]
        Config["Configuration Files"]
        Output["Assembly (.inc)"]
    end

    subgraph "Code Entity Space"
        main_go["main.go"]
        parser_pkg["parser.Parser"]
        lexer_pkg["lexer.Lexer"]
        emitter_pkg["emitter.Emitter"]
        
        CLI_Call --> main_go
        Input --> lexer_pkg
        Config --> parser_pkg
        
        main_go --> lexer_pkg
        lexer_pkg --> parser_pkg
        parser_pkg --> emitter_pkg
        emitter_pkg --> Output
    end
```
**Sources:** [main.go:1-30](), [Makefile:13-15](), [README.md:56-82]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.go](main.go)

</details>



Poryscript is a command-line utility designed to be integrated into the build systems of Pokémon GBA decompilation projects (pokeemerald, pokefirered, pokeruby). It operates as a compiler that transforms Poryscript source code into GBA assembly (`.inc`) files.

## Command-Line Options Reference

The following table summarizes all available flags supported by the `poryscript` binary.

| Flag | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `-i` | `string` | `stdin` | Path to the input `.pory` file. |
| `-o` | `string` | `stdout` | Path for the generated `.inc` assembly file. |
| `-cc` | `string` | `command_config.json` | Path to the [AutoVar command configuration](4.2) file. |
| `-fc` | `string` | `font_config.json` | Path to the [font configuration](4.1) file. |
| `-f` | `string` | (from config) | Overrides the default font ID for text formatting. |
| `-l` | `int` | (from config) | Overrides the default line length (pixels) for text formatting. |
| `-s` | `key=val` | (empty) | Defines a compile-time switch for `poryswitch` blocks. |
| `-optimize` | `bool` | `true` | Enables/disables script size optimization. |
| `-lm` | `bool` | `true` | Includes `#line` markers in output for better assembler error reporting. |
| `-v` | `flag` | N/A | Prints the current version of Poryscript. |
| `-h` | `flag` | N/A | Displays help information. |

Sources: [main.go:47-83](), [README.md:61-82]()

---

## Data Flow and Implementation

The CLI entry point is located in `main.go`. It orchestrates the flow of data from raw input to the finalized assembly output.

### CLI Execution Logic
1. **Option Parsing**: The `parseOptions()` function uses the standard Go `flag` package to populate an `options` struct [main.go:35-45]().
2. **Configuration Loading**: The `readCommandConfig()` function unmarshals the JSON file into a `parser.CommandConfig` object [main.go:114-129]().
3. **Pipeline Initialization**:
    - A `lexer.Lexer` is created with the raw input string [main.go:140]().
    - A `parser.Parser` consumes the lexer and the configurations [main.go:140]().
    - The `parser.ParseProgram()` method generates an Abstract Syntax Tree (AST) [main.go:141]().
    - An `emitter.Emitter` takes the AST and applies optimization/line-marker settings [main.go:146]().
4. **Output**: The resulting string from `emitter.Emit()` is written to the file specified by `-o` or to `stdout` [main.go:151-154]().

### CLI Component Diagram
This diagram bridges the CLI flags to the internal Go entities that consume them.

"CLI to Internal Logic Mapping"
```mermaid
graph TD
    subgraph "CLI Space"
        I["-i (Input)"]
        O["-o (Output)"]
        S["-s (Switches)"]
        OPT["-optimize"]
        LM["-lm (Line Markers)"]
    end

    subgraph "Code Entity Space (main.go)"
        OPTS["options struct"]
        MAIN["main()"]
        GET_IN["getInput()"]
        WRITE_OUT["writeOutput()"]
    end

    subgraph "Compiler Packages"
        LEX["lexer.New()"]
        PAR["parser.New()"]
        EMT["emitter.New()"]
    end

    I --> GET_IN
    GET_IN --> OPTS
    S --> OPTS
    OPT --> OPTS
    LM --> OPTS
    
    OPTS --> MAIN
    MAIN --> LEX
    MAIN --> PAR
    MAIN --> EMT
    
    EMT -- "Emit()" --> WRITE_OUT
    WRITE_OUT --> O
```
Sources: [main.go:35-45](), [main.go:131-155]()

---

## Detailed Flag Descriptions

### Input and Output (`-i`, `-o`)
Poryscript defaults to standard streams if these are omitted.
- **Implementation**: `getInput` uses `ioutil.ReadAll(os.Stdin)` if the path is empty [main.go:88-95](). `writeOutput` uses `fmt.Print(output)` if no path is provided [main.go:98-112]().

### Compile-Time Switches (`-s`)
Switches allow for conditional compilation using the `poryswitch` statement.
- **Usage**: `-s VERSION=RUBY -s LANGUAGE=GERMAN`
- **Implementation**: Handled by a custom `mapOption` type that implements the `flag.Value` interface, splitting strings on the `=` character [main.go:20-33](). These are passed to the `parser.New` function [main.go:140]().

### Optimization (`-optimize`)
When enabled (default), the emitter attempts to reduce the number of `goto` and `return` commands by analyzing block fallthrough.
- **Implementation**: The boolean is passed to `emitter.New` [main.go:146](). To disable, you must use the explicit syntax `-optimize=false` [README.md:78]().

### Line Markers (`-lm`)
Line markers insert `#line <number> "<file>"` directives into the output assembly. This allows the assembler (like `as` or `arm-none-eabi-as`) to report errors pointing back to the original `.pory` file rather than the generated `.inc` file.
- **Implementation**: Passed to `emitter.New` [main.go:146](). Default is `true` [main.go:57]().

### Command and Font Configs (`-cc`, `-fc`)
These point to JSON files required for the parser to understand game-specific commands and the text-formatting engine to calculate pixel widths.
- **Data Flow**:
    - `-cc` is loaded via `readCommandConfig` [main.go:114-129]().
    - `-fc` is passed as a string path directly to `parser.New` [main.go:140]().

---

## Usage Examples

### Basic Compilation
Standard usage in a manual workflow:
```bash
poryscript -i data/scripts/myscript.pory -o data/scripts/myscript.inc
```

### Advanced Build with Switches
Compiling for a specific version while disabling optimizations for debugging:
```bash
poryscript -i scripts.pory -o scripts.inc -s GAME_VERSION=EMERALD -optimize=false
```

### Integration in Makefile
The CLI is designed to be used in a `Makefile` pattern rule. The following diagram shows how the CLI flags map to Makefile variables.

"Makefile Integration Data Flow"
```mermaid
graph LR
    subgraph "Makefile Context"
        PORY_FILE["data/%.pory"]
        INC_FILE["data/%.inc"]
        SCRIPT_VAR["$(SCRIPT)"]
    end

    subgraph "CLI Invocation"
        CMD["poryscript"]
        FLAG_I["-i $<"]
        FLAG_O["-o $@"]
        FLAG_CC["-cc tools/poryscript/command_config.json"]
    end

    PORY_FILE --> FLAG_I
    INC_FILE --> FLAG_O
    SCRIPT_VAR --> CMD
```
Sources: [README.md:101-124]()

---

# Page: Poryscript Language Reference

# Poryscript Language Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



Poryscript is a high-level domain-specific language (DSL) designed to streamline script creation for GBA Pokémon decompilation projects (`pokeemerald`, `pokefirered`, `pokeruby`). It abstracts away the complexities of assembly-level branching and manual string formatting, providing a C-like syntax for game logic. [README.md:8-12]()

## Language Overview

The language is composed of top-level statement blocks that define different types of game data and logic. These blocks are parsed into an Abstract Syntax Tree (AST) before being lowered into GBA assembly by the emitter. [ast/ast.go:12-25]()

### Core Syntax Entities

The following diagram illustrates the relationship between Poryscript language constructs and their internal representation within the compiler.

**Language Construct to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Logic Block"]
        B["Data Definitions"]
        C["Map Entry Points"]
        D["Logic Gates"]
    end

    subgraph "Code Entity Space"
        A --> E["ast.ScriptStatement"]
        B --> F["ast.TextStatement"]
        B --> G["ast.MovementStatement"]
        B --> H["ast.MartStatement"]
        C --> I["ast.MapScriptsStatement"]
        D --> J["ast.BooleanExpression"]
    end

    E --> K["emitter.emitScript"]
    F --> L["emitter.emitText"]
    G --> M["emitter.emitMovement"]
    I --> N["emitter.emitMapScripts"]
```
Sources: [ast/ast.go:12-60](), [emitter/emitter.go:130-160]()

## Top-Level Statement Types

Poryscript organizes code into distinct blocks based on the type of data or logic being defined.

| Statement | Purpose | Child Page |
| :--- | :--- | :--- |
| `script` | Defines executable logic with control flow (if, while, switch). | [Script Blocks and Control Flow](#2.1) |
| `text` | Defines string data with optional auto-formatting. | [Data Blocks: text, movement, mart, and raw](#2.2) |
| `movement` | Defines NPC/Object movement sequences using `*` repeaters. | [Data Blocks: text, movement, mart, and raw](#2.2) |
| `mart` | Defines item lists for `pokemart` commands. | [Data Blocks: text, movement, mart, and raw](#2.2) |
| `mapscripts` | Organizes map-level triggers (OnFrame, OnTransition). | [mapscripts Block](#2.3) |
| `raw` | Passes literal assembly through to the output. | [Data Blocks: text, movement, mart, and raw](#2.2) |

Sources: [README.md:22-40](), [CHANGELOG.md:87-89](), [CHANGELOG.md:136-137]()

## Control Flow and Logic

Poryscript replaces manual `goto` and `compare` assembly patterns with structured control flow. The `script` block supports standard programming constructs that the `emitter` package decomposes into branch instructions. [README.md:9]()

*   **Conditionals:** `if`, `elif`, and `else` blocks allow for complex branching. [README.md:24]()
*   **Loops:** `while` and `do...while` loops are supported, including infinite loops. [CHANGELOG.md:92-93]()
*   **Switch:** `switch` statements facilitate multi-way branching based on variable values. [README.md:29]()

For details on implementation and usage, see [Script Blocks and Control Flow](#2.1).

## Expressions and Operators

The language provides built-in operators to evaluate game state within logic blocks.

*   **Boolean Operators:** `var(V)`, `flag(F)`, and `defeated(T)` are used to check variables, flags, and trainer status. [README.md:24-26]()
*   **Inline Operators:** The `format()` operator calculates pixel-perfect line breaks for text, while `moves()` allows inlining movement data directly into command arguments. [CHANGELOG.md:30-36](), [CHANGELOG.md:144-146]()

For details, see [Operators and Expressions](#2.4).

## Compile-Time Features

Poryscript includes features that execute during the compilation phase rather than at runtime on the GBA.

*   **Constants:** The `const` keyword allows defining identifiers for values (e.g., `const ITEM_COUNT = 5`). [CHANGELOG.md:127-128]()
*   **Conditional Compilation:** The `poryswitch` statement enables including or excluding code based on flags passed via the CLI `-s` switch. [CHANGELOG.md:125-126]()

For details, see [Compile-Time Features: poryswitch and const](#2.5).

## System Flow: From Source to Assembly

The following diagram tracks how a `script` statement moves through the system components.

**Poryscript Compilation Pipeline**
```mermaid
graph LR
    subgraph "Input"
        SRC["Source.pory"]
    end

    subgraph "Compiler Internals"
        LX["lexer.Lexer"]
        PS["parser.Parser"]
        AST["ast.Program"]
        EM["emitter.Emitter"]
    end

    subgraph "Output"
        ASM["Output.inc"]
    end

    SRC --> LX
    LX -- "Tokens" --> PS
    PS -- "Nodes" --> AST
    AST --> EM
    EM --> ASM
```
Sources: [README.md:56-57](), [ast/ast.go:12-15]()

---

# Page: Script Blocks and Control Flow

# Script Blocks and Control Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [emitter/emitter_test.go](emitter/emitter_test.go)
- [parser/parser.go](parser/parser.go)

</details>



This page details the primary executable unit in Poryscript, the `script` block, and the control-flow constructs that enable complex branching logic within those blocks. Poryscript abstracts the underlying GBA assembly `goto` and `compare` instructions into high-level syntax.

## The `script` Block

The `script` statement is the fundamental container for game logic. Each script block is compiled into a global or local label in assembly, followed by a sequence of commands.

### Syntax and Scope
A script is defined using the `script` keyword followed by an optional scope modifier and a name.

```poryscript
script MyGlobalScript {
    lock
    faceplayer
    release
}

script(local) MyLocalScript {
    // Logic here
}
```

*   **Global Scope (Default):** Uses the `::` label suffix in assembly, making the script accessible from other files [emitter/emitter.go:374-376]().
*   **Local Scope:** Uses the `script(local)` syntax and renders with a single `:` suffix, restricting its visibility to the current translation unit [emitter/emitter.go:374-376]().

### Compilation Lifecycle
1.  **Parsing:** The `Parser` identifies the `token.SCRIPT` [parser/parser.go:15](). It creates an `ast.ScriptStatement` containing a `ast.BlockStatement` [ast/ast.go:39-47]().
2.  **Emission:** The `Emitter` processes the script. It automatically appends a `return` command if the script logic does not end in a terminal statement (like `release` or `end`), ensuring the script engine does not "run off" the end of the script [emitter/emitter.go:384-386]().

---

## Control Flow Constructs

Poryscript supports standard imperative control flow. During emission, these are decomposed into "Chunks" and connected via branching instructions.

### Conditional Branching: `if`, `elif`, `else`
Conditional logic allows for complex decision trees based on boolean expressions.

| Construct | Behavior |
| :--- | :--- |
| `if (expr)` | Evaluates `expr`. If true, executes the following block. |
| `elif (expr)` | Evaluates `expr` only if preceding `if`/`elif` conditions were false. |
| `else` | Executes if all preceding conditions in the chain were false. |

**Implementation Detail:**
The `Emitter` uses a `brancher` interface to handle the logic of jumping between code chunks based on the result of `compare` or `goto_if_set/unset` commands [emitter/emitter.go:445-450]().

### Loops: `while` and `do-while`
Loops allow repeating a block of code based on a condition.

*   **`while (expr)`**: Checks the condition *before* executing the block [ast/ast.go:132-137]().
*   **`do { ... } while (expr)`**: Executes the block at least once, then checks the condition [ast/ast.go:142-147]().

The `Parser` maintains a `breakStack` and `continueStack` to track the current loop context, allowing nested loops to correctly resolve `break` and `continue` targets [parser/parser.go:82-83]().

### Selection: `switch`
The `switch` statement compares a variable or expression against multiple `case` values.

```poryscript
switch (var(VAR_TEMP_0)) {
    case 1: msgbox("It's one")
    case 2: 
        msgbox("It's two")
        break
    default: msgbox("Default")
}
```

**Implementation:**
The `switch` statement is parsed into an `ast.SwitchStatement` [ast/ast.go:152-159](). During emission, it is lowered into a series of `compare` and `goto_if_eq` assembly instructions [emitter/emitter_test.go:158-160]().

---

## Sub-Labels and Early Exits

### Sub-Labels
Within a `script` block, you can define labels to serve as targets for manual `goto` or `call` commands. These are rendered as local labels within the script's namespace.

### `break` and `continue`
*   **`break`**: Exits the innermost `while`, `do-while`, or `switch` block [ast/ast.go:176-179]().
*   **`continue`**: Jumps to the start of the next iteration of the innermost loop [ast/ast.go:183-186]().

---

## Technical Architecture: Control Flow Emission

The following diagram illustrates how a Poryscript `if/else` block is transformed from the AST into assembly Chunks.

### Control Flow Decomposition
```mermaid
graph TD
    subgraph "Natural Language Space (Poryscript Source)"
        Source["if (flag(FLAG_A)) { Command1 } else { Command2 }"]
    end

    subgraph "Code Entity Space (Compiler Internals)"
        AST["ast.IfStatement"]
        Parser["parser.Parser.parseIfStatement()"]
        Emitter["emitter.Emitter.emitIfStatement()"]
        ChunkA["Chunk (True Branch)"]
        ChunkB["Chunk (False Branch)"]
        ChunkC["Chunk (Merge Point)"]
        
        Parser --> AST
        AST --> Emitter
        Emitter --> ChunkA
        Emitter --> ChunkB
        Emitter --> ChunkC
    end

    Source -.-> Parser
    ChunkA -.-> ASM1["goto_if_set FLAG_A, Label_True"]
    ChunkB -.-> ASM2["Label_False: Command2"]
```
**Sources:** [ast/ast.go:95-104](), [parser/parser.go:616-640](), [emitter/emitter.go:445-470]()

### Logic Flow for Loop Constructs
This diagram tracks how `breakStack` and `continueStack` are used during parsing to ensure control flow integrity.

```mermaid
graph TD
    subgraph "parser.Parser"
        Push["pushBreakStack(statement)"]
        Pop["popBreakStack()"]
        Peek["peekBreakStack()"]
    end

    subgraph "ast.Statement"
        While["ast.WhileStatement"]
        Switch["ast.SwitchStatement"]
        Break["ast.BreakStatement"]
    end

    While --> Push
    Switch --> Push
    Break --> Peek
    Peek -- "Resolves Target" --> While
    Peek -- "Resolves Target" --> Switch
    Pop -- "On Block Exit" --> While
```
**Sources:** [parser/parser.go:203-231](), [parser/parser.go:670-685](), [ast/ast.go:132-137]()

## Data Flow Table: Control Flow Emission

| AST Node Type | Parser Function | Emitter Logic | Assembly Result |
| :--- | :--- | :--- | :--- |
| `ast.IfStatement` | `parseIfStatement` | `splitChunkForBranch` | `compare` + `goto_if` |
| `ast.WhileStatement` | `parseWhileStatement` | Creates loop-back chunk | `Label:` ... `goto Label` |
| `ast.SwitchStatement` | `parseSwitchStatement` | Iterates `ast.SwitchCase` | Sequence of `compare` |
| `ast.BreakStatement` | `parseBreakStatement` | Jumps to `breakStack` top | `goto EndLabel` |

**Sources:** [parser/parser.go:616-750](), [emitter/emitter.go:445-550](), [ast/ast.go:95-186]()

---

# Page: Data Blocks: text, movement, mart, and raw

# Data Blocks: text, movement, mart, and raw

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [emitter/emitter_test.go](emitter/emitter_test.go)
- [parser/parser.go](parser/parser.go)

</details>



Poryscript provides four specialized top-level statement types designed to handle data definitions that exist outside of logic-heavy `script` blocks. These blocks allow for the definition of strings, NPC movement sequences, shop inventories, and literal assembly pass-through.

## Data Block Overview

The Poryscript parser recognizes specific top-level tokens to route data to their respective AST nodes.

| Block Type | Purpose | AST Node |
| :--- | :--- | :--- |
| `text` | Defines a named string with optional auto-formatting. | `ast.TextStatement` |
| `movement` | Defines a sequence of movement commands for NPCs. | `ast.MovementStatement` |
| `mart` | Defines a list of items for a shop interface. | `ast.MartStatement` |
| `raw` | Passes literal text directly to the assembly output. | `ast.RawStatement` |

**Sources:** [parser/parser.go:14-22](), [ast/ast.go:328-368]()

---

## The `text` Block

The `text` block is used to define global or local string constants. It supports various string styles and can automatically handle line breaks and pixel-width validation based on `font_config.json`.

### Implementation Details
When the `Parser` encounters `token.TEXT`, it invokes `parseTextStatement`. This process involves:
1.  **Scope Parsing**: Checking for `(local)` or `(global)` modifiers [parser/parser.go:440-450]().
2.  **String Processing**: Handling "Auto Strings" (multi-line, auto-wrapped) vs "Manual Strings" (single-line or concatenated) [parser/parser.go:1210-1230]().
3.  **Validation**: If diagnostic warnings are enabled, it calls `validateTextLineWidth` to ensure the string fits the game's text box [parser/parser.go:134-184]().

### Data Flow for Text
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["text MyLabel { 'Hello World' }"]
    end

    subgraph "Code Entity Space"
        P["parser.Parser.parseTextStatement()"]
        AST["ast.TextStatement"]
        EM["emitter.Emitter.emitText()"]
        OUT[".string 'Hello World'"]
    end

    Input --> P
    P --> AST
    AST --> EM
    EM --> OUT
```
**Sources:** [parser/parser.go:434-475](), [emitter/emitter.go:277-295]()

---

## The `movement` Block

`movement` blocks define sequences of commands used by the `applymovement` script command.

### Syntax and Parsing
A movement block consists of a label and a list of movement identifiers. The parser consumes these as a slice of `token.Token` objects within an `ast.MovementStatement`.
-   **Local Scope**: Defaults to global unless `(local)` is specified [parser/parser.go:483-491]().
-   **Termination**: The emitter automatically appends the `step_end` command (or equivalent) to the end of the sequence [emitter/emitter.go:310-313]().

### Movement Structure
| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Label** | `ast.MovementStatement.Name` | The assembly label for the movement data. |
| **Commands** | `ast.MovementStatement.Movements` | A list of movement constants (e.g., `walk_up`, `face_down`). |

**Sources:** [parser/parser.go:477-512](), [ast/ast.go:343-351]()

---

## The `mart` Block

The `mart` block simplifies the creation of shop item lists, which are traditionally handled as arrays of 16-bit values in assembly.

### Parsing Logic
The `Parser.parseMartStatement` function:
1.  Identifies the mart name [parser/parser.go:518]().
2.  Collects item identifiers inside the curly braces `{}` [parser/parser.go:529-536]().
3.  Ensures the list is terminated (usually by `ITEM_NONE` or a zero-value) during emission [emitter/emitter.go:323-326]().

### Mart Entity Mapping
```mermaid
graph LR
    subgraph "Poryscript Source"
        M["mart MyShop { ITEM_POTION, ITEM_BALL }"]
    end

    subgraph "AST Entities"
        Node["ast.MartStatement"]
        Items["ast.MartStatement.Items"]
    end

    subgraph "Assembly Output"
        Asm[".align 2\nMyShop:\n.2byte ITEM_POTION\n.2byte ITEM_BALL"]
    end

    M --> Node
    Node --> Items
    Items --> Asm
```
**Sources:** [parser/parser.go:514-543](), [emitter/emitter.go:316-328]()

---

## The `raw` Block

The `raw` statement provides an "escape hatch" for developers to include arbitrary assembly code that Poryscript does not natively support.

### Behavior
-   **No Transformation**: The content inside the backticks `` ` `` is captured as a literal string [parser/parser.go:545-562]().
-   **Direct Emission**: The `Emitter` writes the content directly to the output buffer without any processing or optimization [emitter/emitter.go:330-333]().
-   **Line Markers**: If `-lm` is enabled, the emitter preserves line markers to ensure that errors reported by the assembler point back to the correct line in the `.pory` file [emitter/emitter.go:331]().

**Sources:** [parser/parser.go:545-562](), [emitter/emitter.go:330-333]()

---

## Implicit Data Handling

A unique feature of Poryscript is **Implicit Data**. When a `script` block uses an inline string or movement sequence instead of a label, the parser generates "implicit" data blocks.

1.  **Detection**: `parser.Parser` tracks these in `implicitData` (struct `impData`) [parser/parser.go:39-42]().
2.  **Naming**: Labels are automatically generated using the parent script name and a counter (e.g., `ScriptLabel_Text_0`) [parser/parser.go:1056-1065]().
3.  **Collection**: These are appended to the end of the generated assembly file after all explicit blocks are processed [emitter/emitter.go:94-105]().

**Sources:** [parser/parser.go:74-81](), [parser/parser.go:1030-1070]()

---

# Page: mapscripts Block

# mapscripts Block

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [emitter/emitter.go](emitter/emitter.go)
- [parser/parser.go](parser/parser.go)

</details>



The `mapscripts` block is a top-level statement used to define the script entries for a map's header. It automates the generation of map script structures required by the Pokémon GBA decompilation projects (`pokeemerald`, `pokefirered`, `pokeruby`).

## Overview

A `mapscripts` block consists of a name (matching the map's script label in the map header) and a collection of script entries. These entries can be "simple" map scripts (single commands/scripts) or "table" map scripts (lists of conditional script triggers).

### Key Features
*   **Automatic Table Generation**: Handles the `.2byte 0` or `.byte 0` terminators automatically [emitter/emitter.go:127-144]().
*   **Inline Scripting**: Allows defining the logic for a map script directly inside the block using curly braces `{}` [parser/parser.go:765-778]().
*   **Conditional Tables**: Simplifies `MAP_SCRIPT_ON_FRAME_TABLE` and `MAP_SCRIPT_ON_TRANSITION` entries that require a variable comparison table.

## Technical Implementation

The `mapscripts` block is parsed into an `ast.MapScriptsStatement` [ast/ast.go:375-381](). During the emission phase, the `Emitter` transforms this node into the specific assembly format expected by the engine's map script processor.

### Data Flow: Parsing to Emission

The following diagram illustrates how the `Parser` identifies map script components and how the `Emitter` organizes them into the final `.inc` file.

**MapScript Processing Pipeline**
```mermaid
graph TD
    subgraph "Parser Space (parser/parser.go)"
        A["parseMapScriptsStatement()"] --> B{"Identify Type"}
        B -- "Simple (e.g. ON_RESUME)" --> C["ast.MapScript"]
        B -- "Table (e.g. ON_FRAME)" --> D["ast.TableMapScript"]
        C --> E["parseMapScript()"]
        D --> F["parseTableMapScript()"]
    end

    subgraph "AST Space (ast/ast.go)"
        E --> G["MapScriptsStatement.MapScripts"]
        F --> H["MapScriptsStatement.TableMapScripts"]
    end

    subgraph "Emitter Space (emitter/emitter.go)"
        G --> I["emitMapScriptStatement()"]
        H --> I
        I --> J["Output Assembly"]
    end

    style A stroke-width:2px
    style I stroke-width:2px
```
Sources: [parser/parser.go:732-750](), [ast/ast.go:375-408](), [emitter/emitter.go:112-157]()

## Simple Map Scripts

Simple map scripts are entries that point to a single script label. Poryscript allows these to be referenced by an existing label or defined inline.

| Map Script Type | Description |
| :--- | :--- |
| `MAP_SCRIPT_ON_LOAD` | Runs when the map is loaded into memory (before tiles are drawn). |
| `MAP_SCRIPT_ON_RESUME` | Runs when returning to the map from a menu or battle. |
| `MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE` | Runs when the player warps to the map. |

### Inline vs. Label Reference
If a script is defined inline, Poryscript generates a unique label for the script and places the compiled bytecode immediately after the map script header [emitter/emitter.go:129-137]().

Sources: [parser/parser.go:765-778](), [emitter/emitter.go:121-122]()

## Table Map Scripts

Table map scripts (primarily `MAP_SCRIPT_ON_FRAME_TABLE` and `MAP_SCRIPT_ON_TRANSITION`) consist of a list of conditions. Each entry in the table checks a game variable against a value; if they match, the associated script executes.

### Structure of a Table Entry
Each entry in a table map script follows this syntax:
`get_word [COMPARISON_VALUE] : [SCRIPT_LABEL_OR_BLOCK]`

The `Emitter` translates these into `map_script_2` macros in assembly [emitter/emitter.go:142]().

### Assembly Generation Format
The generated assembly follows a specific order to satisfy the engine's pointer requirements:
1.  **Main Header**: Lists all map script types and pointers to their respective tables/scripts [emitter/emitter.go:114-127]().
2.  **Table Definitions**: For table scripts, the list of `map_script_2` entries [emitter/emitter.go:139-144]().
3.  **Script Bytecode**: The actual logic for any scripts defined inline within the block [emitter/emitter.go:145-154]().

**Entity Mapping: Poryscript to Assembly**
```mermaid
graph LR
    subgraph "Poryscript Source"
        PS_MS["mapscripts MyMap_MapScripts"]
        PS_TYPE["MAP_SCRIPT_ON_FRAME_TABLE"]
        PS_ENTRY["VAR_TEMP_0, 0: MyScript"]
    end

    subgraph "Generated Assembly (emitter/emitter.go)"
        ASM_HEADER["MyMap_MapScripts::"]
        ASM_MS["map_script MAP_SCRIPT_ON_FRAME_TABLE, MyMap_OnFrame"]
        ASM_TERM1[".byte 0"]
        
        ASM_TABLE["MyMap_OnFrame:"]
        ASM_MS2["map_script_2 VAR_TEMP_0, 0, MyScript"]
        ASM_TERM2[".2byte 0"]
    end

    PS_MS --> ASM_HEADER
    PS_TYPE --> ASM_MS
    PS_ENTRY --> ASM_MS2
    ASM_MS -.-> ASM_TABLE
```
Sources: [emitter/emitter.go:112-157](), [ast/ast.go:394-408]()

## Grammar and Parsing logic

The parser handles `mapscripts` by looking for the `MAPSCRIPTS` token [parser/parser.go:20](). It expects:
1.  An identifier for the map script name [parser/parser.go:737]().
2.  A block enclosed in braces `{}` [parser/parser.go:742]().
3.  Inside the block, it looks for valid map script constants (e.g., `MAP_SCRIPT_ON_TRANSITION`).
4.  If the constant is a table type, it calls `parseTableMapScript` [parser/parser.go:785-816]().
5.  If the constant is a simple type, it calls `parseMapScript` [parser/parser.go:752-783]().

### Termination
*   The main map script list is terminated with `.byte 0` [emitter/emitter.go:127]().
*   Table scripts (the `map_script_2` lists) are terminated with `.2byte 0` [emitter/emitter.go:144]().

Sources: [parser/parser.go:732-816](), [emitter/emitter.go:112-157]()

---

# Page: Operators and Expressions

# Operators and Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [emitter/branch.go](emitter/branch.go)

</details>



This page serves as a technical reference for the built-in boolean operators, inline data operators, and text formatting expressions in Poryscript. These features allow for complex branching logic and streamlined data definition within `script` blocks.

## Boolean Expressions and Truthiness

Poryscript evaluates boolean expressions within `if`, `elif`, `while`, and `do...while` statements. The compiler lowers these expressions into a series of `compare`, `goto_if`, and specialized branching commands in GBA assembly [emitter/branch.go:146-156]().

### Logical Operators
Poryscript supports standard logical operators for combining expressions:
*   **NOT (`!`)**: Negates a boolean expression. It can be applied to individual operators or nested expressions [README.md:108-111]().
*   **AND (`&&`)**: Short-circuiting logical AND.
*   **OR (`||`)**: Short-circuiting logical OR.

### Comparison Operators
For variable comparisons, the following operators are supported [emitter/branch.go:173-186]():
*   `==` (Equal)
*   `!=` (Not Equal)
*   `<` (Less Than)
*   `<=` (Less Than or Equal)
*   `>` (Greater Than)
*   `>=` (Greater Than or Equal)

### Implicit Truthiness
Poryscript supports implicit truthiness for certain operators. For example, `if (flag(FLAG_A))` is equivalent to `if (flag(FLAG_A) == TRUE)` [emitter/branch.go:159-165]().

## Built-in Boolean Operators

These operators interact with the game engine's state and are translated into specific assembly instructions.

| Operator | Assembly Mapping | Description |
| :--- | :--- | :--- |
| `flag(ID)` | `goto_if_set` / `goto_if_unset` | Checks if a game flag is set [emitter/branch.go:158-165](). |
| `var(ID)` | `compare` / `compare_var_to_value` | Compares a variable's value [emitter/branch.go:167-187](). |
| `defeated(ID)` | `checktrainerflag` | Checks if a trainer has been defeated [emitter/branch.go:189-193](). |

### The `value()` Operator
The `value()` operator is used on the right-hand side of a `var()` comparison. It forces the emitter to use the `compare_var_to_value` command instead of the standard `compare`. This is required when comparing a variable to a literal value that falls within the variable ID range (`0x4000` to `0x40FF` or `0x8000` to `0x8015`), preventing the game engine from misinterpreting the literal as a second variable ID [CHANGELOG.md:91-92]().

**Data Flow: Expression to Assembly**
The following diagram illustrates how the `emitter` package processes an `ast.OperatorExpression` into GBA bytecode commands.

**Boolean Expression Emission Logic**
```mermaid
graph TD
    Node_AST["ast.OperatorExpression"] --> Brancher["emitter.brancher interface"]
    Brancher --> Render["renderBranchComparison()"]
    
    Render --> FlagCheck{"Type == token.FLAG?"}
    FlagCheck -- "Yes" --> RenderFlag["renderFlagComparison()"]
    RenderFlag --> ASM_Flag["goto_if_set / goto_if_unset"]
    
    Render --> VarCheck{"Type == token.VAR?"}
    VarCheck -- "Yes" --> RenderVar["renderVarComparison()"]
    RenderVar --> StrictCheck{"ast.StrictValueComparison?"}
    StrictCheck -- "Yes (value() used)" --> ASM_Var_Strict["compare_var_to_value"]
    StrictCheck -- "No" --> ASM_Var_Std["compare"]
    
    Render --> DefeatedCheck{"Type == token.DEFEATED?"}
    DefeatedCheck -- "Yes" --> RenderDefeated["renderDefeatedComparison()"]
    RenderDefeated --> ASM_Defeated["checktrainerflag"]
```
Sources: [emitter/branch.go:11-15](), [emitter/branch.go:146-156](), [emitter/branch.go:158-165](), [emitter/branch.go:167-187]()

## Inline Data Operators

Poryscript provides operators to define data blocks (text and movement) inline within command arguments, improving readability by keeping data close to its usage.

### `format()` Text Operator
The `format()` operator invokes the text formatting engine at compile-time. It automatically word-wraps text to fit within the in-game text box based on pixel widths defined in `font_config.json` [CHANGELOG.md:79-81]().

*   **Syntax**: `format("string", fontId="id", maxLineLength=120, numLines=2)`
*   **Behavior**: It calculates pixel widths for every character, handles control codes (e.g., `{COLOR BLUE}`), and inserts line breaks (`\n`) or automatic line breaks (`\N`) where appropriate [CHANGELOG.md:61-64](), [CHANGELOG.md:51-52]().

### `moves()` Movement Operator
The `moves()` operator allows defining movement sequences directly within commands like `applymovement`.
*   **Syntax**: `applymovement(ID, moves(walk_left * 4, face_down))`
*   **Behavior**: The parser creates an implicit `movement` data block and passes its generated label as the argument to the command [CHANGELOG.md:29-36]().

## System Architecture: Operator Parsing

The `parser` package identifies these operators during the recursive descent pass and constructs the corresponding AST nodes.

**Parser to AST Mapping**
```mermaid
graph LR
    subgraph "Natural Language / Source Space"
        S_Var["var(VAR_TEMP_0)"]
        S_Format["format('Hello...')"]
        S_Moves["moves(walk_up)"]
    end

    subgraph "Code Entity Space (ast package)"
        S_Var --> AST_Op["ast.OperatorExpression"]
        S_Format --> AST_Cmd["ast.CommandStatement"]
        S_Moves --> AST_Move["ast.MovementStatement"]
    end

    subgraph "Parser Logic (parser package)"
        P_Logic["parser.parseExpression()"]
        P_Cmd["parser.parseCommandStatement()"]
    end

    AST_Op -.-> P_Logic
    AST_Cmd -.-> P_Cmd
```
Sources: [ast/ast.go:1-30](), [CHANGELOG.md:29-36](), [README.md:22-30]()

### AutoVar Commands
Defined in `command_config.json`, AutoVar commands allow custom script commands to behave like boolean operators in conditionals. For example, if a command is configured to return its result in `VAR_RESULT`, the parser can automatically generate the comparison logic when that command is used inside an `if` statement [CHANGELOG.md:44-47]().

Sources:
*   [README.md:108-111]() (NOT operator)
*   [CHANGELOG.md:29-36]() (moves operator)
*   [CHANGELOG.md:44-47]() (AutoVar commands)
*   [CHANGELOG.md:51-52]() (format numLines)
*   [CHANGELOG.md:61-64]() (format cursorOverlapWidth)
*   [CHANGELOG.md:79-81]() (font_config.json)
*   [CHANGELOG.md:91-92]() (value operator)
*   [emitter/branch.go:11-15]() (brancher interface)
*   [emitter/branch.go:146-156]() (renderBranchComparison)
*   [emitter/branch.go:158-165]() (renderFlagComparison)
*   [emitter/branch.go:167-187]() (renderVarComparison)
*   [emitter/branch.go:189-193]() (renderDefeatedComparison)

---

# Page: Compile-Time Features: poryswitch and const

# Compile-Time Features: poryswitch and const

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [parser/parser.go](parser/parser.go)
- [parser/parser_test.go](parser/parser_test.go)

</details>



Poryscript provides two primary compile-time features that allow developers to manage complex project configurations and reusable numeric values without impacting the runtime performance of the GBA script engine. `poryswitch` enables conditional compilation based on external flags, while `const` allows for compile-time arithmetic and symbolic constants.

## Compile-Time Switches: poryswitch

The `poryswitch` statement is a pre-processing directive evaluated during the parsing stage. Unlike a standard `switch` statement that generates branching assembly code, `poryswitch` is resolved entirely by the compiler. Only the branch matching the provided compile-time switch is included in the final Abstract Syntax Tree (AST) [parser/parser.go:1100-1105]().

### Usage and Syntax
`poryswitch` can be used inside `script`, `text`, `movement`, and `mart` blocks [parser/parser_test.go:131-196](). It compares a switch name against values provided via the CLI `-s` flag [README.md:79-80]().

```poryscript
poryswitch(GAME_VERSION) {
    RUBY: lock
    SAPPHIRE {
        lock
        faceplayer
    }
    _: release // Default case
}
```

### Evaluation Logic
The `Parser` maintains a `compileSwitches` map [parser/parser.go:89](). When `parsePoryswitch` is called:
1. It identifies the switch name (e.g., `GAME_VERSION`) [parser/parser.go:1081-1083]().
2. It retrieves the value assigned to that switch from the CLI arguments [parser/parser.go:1091]().
3. It iterates through the cases. If a case matches the value, or if a default case `_` is found when no other cases match, that block is parsed and its statements are returned [parser/parser.go:1100-1105]().
4. All other branches are discarded and never reach the emitter.

### Data Flow: Switch Resolution
The following diagram illustrates how a switch value moves from the CLI to the final AST.

**Switch Evaluation Path**
```mermaid
graph TD
    subgraph "CLI Space"
        A["main.go"] -- "flag.Var(&switches, 's', ...)" --> B["poryscript CLI"]
    end

    subgraph "Parser Space (parser/parser.go)"
        B -- "New(..., compileSwitches)" --> C["Parser.compileSwitches"]
        D["parsePoryswitch()"] -- "Look up value" --> C
        D -- "Match Case" --> E["parseStatement() / parseText()"]
        E -- "Return Nodes" --> F["ast.Program"]
    end

    subgraph "Logic Entities"
        C["map[string]string"]
        D["func parsePoryswitch"]
        F["ast.Program"]
    end
```
Sources: [parser/parser.go:89-94](), [parser/parser.go:1078-1120](), [README.md:79-82]()

---

## Compile-Time Constants: const

The `const` keyword defines symbolic names for numeric values or expressions. These are evaluated at compile-time using a recursive arithmetic parser, allowing developers to use basic math (addition, subtraction, multiplication, division) for constant definitions [parser/parser.go:1140-1160]().

### Scope Modifiers
Constants support scope modifiers to control their visibility across different files in the decompilation project [README.md:43]():
*   **`local const`**: (Default) The constant is only available within the current file being compiled.
*   **`global const`**: The constant is emitted as a global symbol in the output assembly (e.g., `NAME = VALUE`), making it available to other assembly files [ast/ast.go:124-132]().

### Implementation of Evaluation
Constants are stored in the `Parser.constants` map [parser/parser.go:90](). When the parser encounters a `const` declaration, it calls `parseConstDeclaration` [parser/parser.go:1122]().

1. **Expression Parsing**: The value following the `=` is parsed by `parseExpression` [parser/parser.go:1140]().
2. **Recursive Evaluation**: The function `evaluateExpression` recursively processes the expression tree [parser/parser.go:1145-1160]().
3. **Substitution**: When an identifier is encountered later in a script (e.g., as a command argument), the parser checks the `constants` map and replaces the identifier with its calculated string value [parser/parser.go:1133-1138]().

### Constant Resolution Architecture
This diagram shows the relationship between the `Parser`, the expression evaluator, and the `ast.ConstDefinition` nodes.

**Constant Evaluation System**
```mermaid
graph TD
    subgraph "Code Entities (parser/parser.go)"
        P["Parser.constants"]
        PC["parseConstDeclaration()"]
        PE["parseExpression()"]
        EV["evaluateExpression()"]
    end

    subgraph "AST Entities (ast/ast.go)"
        CD["ast.ConstDefinition"]
    end

    PC -- "1. Parse Name" --> CD
    PC -- "2. Parse Value" --> PE
    PE -- "3. Calculate" --> EV
    EV -- "4. Store Result" --> P
    P -- "5. Replace Identifiers" --> S["ast.CommandStatement"]
```
Sources: [parser/parser.go:1122-1165](), [ast/ast.go:124-135]()

### Arithmetic Support
The `evaluateExpression` function supports the following operators [parser/parser.go:1145-1160]():
| Operator | Description |
| :--- | :--- |
| `+` | Addition |
| `-` | Subtraction |
| `*` | Multiplication |
| `/` | Division |
| `()` | Grouping |

If an expression contains an identifier that is not in the `constants` map, the parser treats it as a literal string to be resolved by the assembler (e.g., a reference to a map constant like `MAP_LITTLEROOT_TOWN`) [parser/parser.go:1133-1135]().

Sources:
* [parser/parser.go:89-114]() (Parser state and initialization)
* [parser/parser.go:1078-1120]() (Poryswitch logic)
* [parser/parser.go:1122-1165]() (Const logic and expression evaluation)
* [ast/ast.go:124-135]() (Const AST nodes)
* [parser/parser_test.go:130-223]() (Poryswitch test cases)
* [README.md:79-82]() (CLI switch documentation)

---

# Page: Compiler Architecture

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/ast.go](ast/ast.go)
- [main.go](main.go)

</details>



Poryscript utilizes a classic four-stage compilation pipeline to transform high-level script DSL into GBA-compatible assembly. The process is linear, starting with raw source text and ending with optimized assembly code.

### Pipeline Overview

The `main` function in `main.go` orchestrates the flow of data between the core packages: `lexer`, `parser`, and `emitter`.

1.  **Lexing**: The `lexer` package consumes raw `string` input and produces a stream of `token.Token` objects.
2.  **Parsing**: The `parser` package consumes the token stream and constructs an Abstract Syntax Tree (AST) represented by the `ast.Program` structure.
3.  **Emission**: The `emitter` package traverses the AST to generate the final assembly string.

#### Data Flow Diagram
This diagram illustrates how data transforms from Natural Language/Source space into the Code Entity space managed by the compiler.

```mermaid
graph TD
    subgraph "Source Space"
        Input["Source Text (Poryscript)"]
    end

    subgraph "lexer package"
        Lexer["lexer.New()"]
        TokenStream["[]token.Token"]
    end

    subgraph "parser package"
        Parser["parser.New()"]
        AST["ast.Program"]
    end

    subgraph "emitter package"
        Emitter["emitter.New()"]
        ASM["Assembly Output"]
    end

    Input --> Lexer
    Lexer --> TokenStream
    TokenStream --> Parser
    Parser --> AST
    AST --> Emitter
    Emitter --> ASM
```
Sources: [main.go:131-155]()

---

### 1. Lexer
The Lexer is the first stage of the pipeline. It performs lexical analysis, breaking the input string into meaningful symbols called tokens. It handles low-level concerns such as:
*   Identifying keywords, identifiers, and operators.
*   Handling multi-line strings and comments.
*   Tracking UTF-8 positions for error reporting.

For details, see [Lexer](#3.1).

Sources: [main.go:140](), [lexer/lexer.go]()

---

### 2. Parser and AST
The Parser performs syntactic analysis using a recursive descent strategy. It consumes the tokens provided by the Lexer and organizes them into a hierarchical **Abstract Syntax Tree (AST)**.

*   **Recursive Descent**: The `parser.ParseProgram()` function serves as the entry point [main.go:141]().
*   **AST Nodes**: Every language construct (e.g., `if`, `while`, `script`) has a corresponding node type in the `ast` package, such as `ast.ScriptStatement` or `ast.IfStatement` [ast/ast.go:66-100]().
*   **Constant Evaluation**: The parser handles compile-time constant substitution and `poryswitch` evaluation during the tree construction.

For details, see [Parser and AST](#3.2).

#### AST Hierarchy (Partial)
```mermaid
graph TD
    Program["ast.Program"]
    TopLevel["ast.Statement (Interface)"]
    Script["ast.ScriptStatement"]
    Block["ast.BlockStatement"]
    Command["ast.CommandStatement"]
    Text["ast.TextStatement"]

    Program -->|"TopLevelStatements[]"| TopLevel
    TopLevel --> Script
    TopLevel --> Text
    Script -->|"Body"| Block
    Block -->|"Statements[]"| Command
    Block -->|"Statements[]"| Block
```
Sources: [ast/ast.go:49-110]()

---

### 3. Emitter
The Emitter is the final stage of the pipeline. It takes the `ast.Program` and "lowers" it into GBA assembly code. 

*   **Control Flow Decomposition**: Complex structures like `while` loops and nested `if` statements are broken down into basic blocks and jump instructions.
*   **Label Management**: It automatically generates and manages local labels to ensure unique branching targets.
*   **Optimization**: If enabled via the `-optimize` flag [main.go:56](), the emitter performs passes to remove redundant jumps and optimize fallthrough behavior.

For details, see [Emitter](#3.3).

Sources: [main.go:146-147](), [emitter/emitter.go]()

---

### Configuration Integration
The compiler's behavior is influenced by two external JSON configurations which are injected into the parser and emitter during initialization:
*   `parser.CommandConfig`: Defines how specific engine commands interact with control flow (e.g., `autovar` commands) [main.go:114-129]().
*   `font_config.json`: Provides pixel-width data for the text formatting engine used by the `format()` operator.

Sources: [main.go:139-140]()

---

# Page: Lexer

# Lexer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lexer/lexer.go](lexer/lexer.go)
- [lexer/lexer_test.go](lexer/lexer_test.go)
- [token/token.go](token/token.go)

</details>



The Lexer is the first stage of the Poryscript compilation pipeline. Its responsibility is to transform the raw UTF-8 input string into a stream of tokens that the parser can consume. It handles complex tasks such as tracking source positions across multi-line strings, identifying keywords, and stripping comments while maintaining precise location metadata for error reporting.

## Tokenization Architecture

The lexer is implemented in the `lexer` package and operates as a stateful iterator. It consumes UTF-8 characters one by one, using a lookahead mechanism to distinguish between similar operators (e.g., `=` vs `==`).

### The Lexer Structure
The `Lexer` struct maintains several pointers to track its progress through the source buffer:
- `position`: The current byte offset.
- `readPosition`: The next byte offset to read.
- `ch`: The current UTF-8 `rune` under examination.
- `lineNumber`, `charNumber`, `utf8CharNumber`: Used for tracking the exact location for the `token.Token` metadata.

### Data Flow Diagram
The following diagram illustrates how the `Lexer` processes input text into `token.Token` objects.

**Lexer Tokenization Flow**
```mermaid
graph TD
    "InputString" --> "New(input)"["Lexer.New(input)"]
    "New(input)" --> "NextToken()"["Lexer.NextToken()"]
    "NextToken()" --> "skipWhitespaceAndComments()"["Lexer.skipWhitespaceAndComments()"]
    "skipWhitespaceAndComments()" --> "Switch(l.ch)"{"Switch(l.ch)"}
    
    "Switch(l.ch)" -- "Double Quotes" --> "readStringToken()"["Lexer.readStringToken()"]
    "Switch(l.ch)" -- "Backtick" --> "readRaw()"["Lexer.readRaw()"]
    "Switch(l.ch)" -- "Letter/Underscore" --> "readIdentifier()"["Lexer.readIdentifier()"]
    "Switch(l.ch)" -- "Digit/Minus" --> "readNumber()"["Lexer.readNumber()"]
    "Switch(l.ch)" -- "Operators" --> "newSingleCharToken()"["newSingleCharToken()"]
    
    "readIdentifier()" --> "GetIdentType()"["token.GetIdentType()"]
    "readStringToken()" --> "TokenOutput"["token.Token"]
    "readRaw()" --> "TokenOutput"
    "GetIdentType()" --> "TokenOutput"
    "newSingleCharToken()" --> "TokenOutput"
```
**Sources:** [lexer/lexer.go:13-24](), [lexer/lexer.go:73-221](), [token/token.go:140-145]()

---

## Position Tracking and UTF-8 Support

Poryscript supports UTF-8 characters in identifiers and strings (e.g., `giveitém_std`). To ensure error messages point to the correct visual column, the lexer tracks both byte offsets and UTF-8 rune offsets.

| Field | Description |
| :--- | :--- |
| `LineNumber` | The 1-based line count, incremented on `\n`. |
| `StartCharIndex` | The byte-offset from the start of the line. |
| `StartUtf8CharIndex`| The rune-offset from the start of the line. |

When `readChar()` encounters a newline, it resets the character counters and increments `lineNumber`.

**Sources:** [lexer/lexer.go:33-59](), [lexer/lexer_test.go:86-89]()

---

## String Handling Logic

Poryscript features three distinct string behaviors handled during tokenization:

### 1. Auto-Strings and Multi-line Logic
Strings enclosed in double quotes `"` can span multiple lines. The lexer automatically converts literal newlines within these quotes into `\n` characters in the token's literal.
- **Concatenation**: If the lexer sees a string immediately followed by another string (with only whitespace/comments between), it merges them into a single `AUTOSTRING` or `STRING` token.
- **Position Mapping**: For multi-line strings, the `OriginalLines` slice in `token.Token` stores a mapping of each logical line back to its physical source coordinates.

### 2. Raw Strings
Raw strings are enclosed in backticks `` ` ``. These are typically used for `raw` blocks or `movement` data where the lexer should not escape any characters. The lexer consumes everything until the next backtick.

### 3. String Types
The lexer identifies "string types" (like `braille`) when an identifier immediately follows a closing quote without intervening whitespace.

**Sources:** [lexer/lexer.go:204-215](), [token/token.go:6-30](), [lexer/lexer_test.go:47-58]()

---

## Token Type System

The `token` package defines the vocabulary of the language. It distinguishes between literal values, operators, and reserved keywords.

### Code Entity Association
This diagram maps the internal `token.Type` constants to the source patterns they recognize.

**Token Mapping Logic**
```mermaid
graph LR
    subgraph "Natural Language / Source"
        "src_ident"["my_script_label"]
        "src_int"["0x4001"]
        "src_kw"["poryswitch"]
        "src_op"["&&"]
    end

    subgraph "Code Entity Space (token/token.go)"
        "IDENT"["token.IDENT"]
        "INT"["token.INT"]
        "PORYSWITCH"["token.PORYSWITCH"]
        "AND"["token.AND"]
    end

    "src_ident" --> "IDENT"
    "src_int" --> "INT"
    "src_kw" --> "PORYSWITCH"
    "src_op" --> "AND"
```
**Sources:** [token/token.go:33-98](), [token/token.go:106-137]()

### Keyword Resolution
Identifiers are initially read as generic `IDENT` tokens. The `GetIdentType` function checks a internal map to determine if the identifier is a reserved keyword like `script`, `if`, or `mart`.

| Keyword | Token Type |
| :--- | :--- |
| `script` | `token.SCRIPT` |
| `poryswitch` | `token.PORYSWITCH` |
| `value` | `token.VALUE` |
| `defeated` | `token.DEFEATED` |

**Sources:** [token/token.go:106-145]()

---

## Comment Handling

The lexer supports two styles of comments:
1.  **Line Comments**: Starting with `//`, extending to the end of the line.
2.  **Poryscript Comments**: Starting with `#`.

The `skipWhitespaceAndComments` function is called at the start of `NextToken`. It discards these characters so the parser never sees them. Note that `#` inside a string literal is treated as part of the string, not a comment.

**Sources:** [lexer/lexer.go:85](), [lexer/lexer_test.go:17-22]()

---

# Page: Parser and AST

# Parser and AST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/ast.go](ast/ast.go)
- [parser/parser.go](parser/parser.go)
- [parser/parser_test.go](parser/parser_test.go)

</details>



The `parser` package is responsible for transforming the stream of tokens produced by the `lexer` into an Abstract Syntax Tree (AST). It employs a recursive descent parsing strategy with a lookahead buffer to handle the Poryscript grammar. Beyond structural parsing, this stage handles compile-time logic such as `poryswitch` evaluation, constant substitution, and the automatic extraction of implicit data (like inline text and movements).

## Recursive Descent Parsing

The `Parser` struct maintains the current state of the parse, including a lookahead buffer of five tokens (`curToken` through `peek4Token`) [parser/parser.go:67-73](). The entry point for parsing is `ParseProgram`, which iterates through the source file and dispatches to specific parsing functions based on top-level keywords like `script`, `text`, `movement`, or `mart` [parser/parser.go:14-22]().

### Lookahead and State Management
To handle complex grammar rules, the parser uses several helper methods:
* `nextToken()`: Advances the lookahead buffer [parser/parser.go:233-241]().
* `expectPeek(token.Type)`: Asserts that the next token is of a specific type, advancing if true [parser/parser.go:275-283]().
* `peekTokenIs(token.Type)`: Checks the next token without advancing [parser/parser.go:263-265]().

### Parser Context and Entities
The following diagram illustrates how the `Parser` interacts with source tokens to produce AST entities.

**Parser Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Source["Poryscript Source Text"]
        Logic["Conditional Compilation"]
        Data["Implicit Data Extraction"]
    end

    subgraph "Code Entity Space"
        P["Parser struct"]
        L["Lexer struct"]
        AST["Program (ast.Program)"]
        PS["poryswitch evaluation"]
        ID["impData (implicit data)"]
    end

    Source -- "Tokenized by" --> L
    L -- "Feeds" --> P
    P -- "Evaluates" --> PS
    P -- "Collects" --> ID
    P -- "Produces" --> AST
    
    style P stroke-width:2px
    style AST stroke-width:2px
```
Sources: [parser/parser.go:67-94](), [ast/ast.go:49-54]()

## Compile-Time Evaluation

The parser does not just map tokens to nodes; it performs several transformations during the parse phase to simplify the work for the `emitter`.

### Poryswitch Evaluation
The `poryswitch` construct is evaluated entirely at parse-time. The parser checks the provided `-s` compile switches against the cases in the `poryswitch` block [parser/parser.go:89](). Only the branch that matches the switch value is parsed into the AST; all other branches are discarded [parser/parser_test.go:130-196]().

### Constant Substitution
The parser maintains a map of `constants` defined via the `const` keyword [parser/parser.go:90](). When an identifier is encountered in a context where a constant is expected, the parser substitutes the value before creating the AST node.

### Implicit Data (impText and impMovement)
Poryscript allows defining text and movements inline within a script. The parser automatically extracts these into `impText` and `impMovement` structures [parser/parser.go:24-42]().
* **Inline Text**: Text defined within a command (e.g., `msgbox("Hello")`) is extracted, assigned a generated label, and stored in `inlineTexts` [parser/parser.go:74-77]().
* **Inline Movement**: Movements defined with curly braces inside a command are similarly extracted into `inlineMovements` [parser/parser.go:78-80]().

## AST Node Hierarchy

The result of the parsing phase is an `ast.Program` node, which contains a slice of `TopLevelStatements` [ast/ast.go:49-54](). All nodes implement the `Node` interface, while statements implement the `Statement` interface [ast/ast.go:9-19]().

**AST Structure Overview**
```mermaid
graph TD
    "ast.Program" --> "ast.ScriptStatement"
    "ast.Program" --> "ast.TextStatement"
    "ast.Program" --> "ast.MovementStatement"
    "ast.Program" --> "ast.MapScriptsStatement"
    
    "ast.ScriptStatement" --> "ast.BlockStatement"
    "ast.BlockStatement" --> "ast.CommandStatement"
    "ast.BlockStatement" --> "ast.IfStatement"
    "ast.BlockStatement" --> "ast.WhileStatement"
    "ast.BlockStatement" --> "ast.SwitchStatement"
    
    "ast.IfStatement" --> "ast.BooleanExpression"
    "ast.BooleanExpression" --> "ast.BinaryExpression"
    "ast.BooleanExpression" --> "ast.OperatorExpression"
```
Sources: [ast/ast.go:49-231]()

For a complete catalog of all node types and their fields, see **[AST Node Reference](#3.2.1)**.

## Error and Warning Handling

The parser is designed to be resilient where possible but will stop and report errors for syntax violations. It also supports a "linting" mode via `NewLintParser` which enables diagnostic warnings, such as checking if a line of text exceeds the maximum pixel width for a specific GBA font [parser/parser.go:126-132]().

* **Parse Errors**: Reported via a `ParseError` type that includes line and character offsets for precise debugging.
* **Warnings**: Non-fatal diagnostics stored in the `Program.Warnings` slice [ast/ast.go:53]().

For details on the error reporting infrastructure and UTF-8-aware position tracking, see **[Error Reporting](#3.2.2)**.

## Related Pages
- **[Lexer](#3.1)**: How the source text is broken into tokens for the parser.
- **[AST Node Reference](#3.2.1)**: Detailed breakdown of every node type in the AST.
- **[Error Reporting](#3.2.2)**: How the parser handles and surfaces syntax and logic errors.
- **[Emitter](#3.3)**: How the AST produced by this package is converted into assembly.

Sources: [parser/parser.go:1-133](), [ast/ast.go:1-54](), [parser/parser_test.go:20-67]()

---

# Page: AST Node Reference

# AST Node Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast/ast.go](ast/ast.go)
- [parser/parser_test.go](parser/parser_test.go)

</details>



The Abstract Syntax Tree (AST) is the central data structure in Poryscript, representing the parsed structure of the source code before it is lowered into assembly by the emitter. All AST nodes are defined in `ast/ast.go` and implement the base `Node` interface.

### Core Interfaces and Root

Every node in the tree must satisfy the `Node` interface, while statements must additionally satisfy the `Statement` interface to be included in block bodies.

| Interface | Method | Description |
| :--- | :--- | :--- |
| `Node` | `TokenLiteral() string` | Returns the literal string value of the associated token. |
| `Statement` | `AllChildren() []Statement` | Recursively retrieves all child statements for traversal. |
| `Statement` | `statementNode()` | A dummy method used for type safety to distinguish statements from expressions. |

#### Program
The `Program` node is the root of the AST. It aggregates all top-level constructs parsed from a single source file or compilation unit.

*   **`TopLevelStatements`**: A slice of `Statement` containing scripts, texts, marts, etc. [[ast/ast.go:51-51]]()
*   **`Texts`**: A collection of `Text` objects, often populated by the parser when encountering "auto-strings" (implicit text) within scripts. [[ast/ast.go:52-52]]()
*   **`Warnings`**: Non-fatal diagnostics (e.g., line length warnings) collected during the parsing phase. [[ast/ast.go:53-53]]()

**Sources:** [ast/ast.go:9-62]()

---

### Control Flow and Scripting Nodes

These nodes represent the executable logic of Poryscript, defining how the engine should branch and execute commands.

#### ScriptStatement and BlockStatement
A `ScriptStatement` defines a named entry point in the generated assembly. Its logic is contained within a `BlockStatement`.

*   **`Name`**: An `Identifier` representing the script's label. [[ast/ast.go:68-68]]()
*   **`Scope`**: Determines if the script is global (`::`) or local (`:`). [[ast/ast.go:70-70]]()
*   **`Body`**: A `BlockStatement` containing a slice of `Statements`. [[ast/ast.go:86-86]]()

#### CommandStatement
Represents a direct call to a script command (e.g., `lock`, `faceplayer`).
*   **`Name`**: The command identifier. [[ast/ast.go:106-106]]()
*   **`Args`**: A slice of strings representing the arguments passed to the command. [[ast/ast.go:107-107]]()

#### Control Flow Nodes (If, While, Switch)
These nodes represent high-level Poryscript constructs that the emitter must decompose into labels and `goto`/`call` commands.

| Node Type | Key Fields | Description |
| :--- | :--- | :--- |
| `IfStatement` | `Condition`, `Consequence`, `Alternative` | Represents `if/elif/else` logic. [[ast/ast.go:273-278]]() |
| `WhileStatement` | `Condition`, `Body` | Represents a loop that continues while a condition is true. [[ast/ast.go:292-295]]() |
| `DoWhileStatement` | `Condition`, `Body` | Represents a loop that executes at least once. [[ast/ast.go:309-312]]() |
| `SwitchStatement` | `Condition`, `Cases`, `Default` | Represents a multi-way branch based on a variable's value. [[ast/ast.go:326-330]]() |

**Sources:** [ast/ast.go:64-117](), [ast/ast.go:273-330]()

---

### Data and Definition Nodes

These nodes handle the definition of data structures like movement sequences, item lists, and raw assembly.

#### MovementStatement
Stores a sequence of movement commands for the `applymovement` command.
*   **`MovementCommands`**: A slice of `token.Token` representing individual movement constants (e.g., `walk_up`). [[ast/ast.go:188-188]]()

#### MartStatement
Defines a list of items for use with the `pokemart` command.
*   **`Items`**: A slice of strings representing the item identifiers. [[ast/ast.go:207-207]]()

#### MapScriptsStatement
A specialized block for defining map-related triggers. It contains `MapScriptEntry` nodes, which can be simple commands or table-based scripts like `MAP_SCRIPT_ON_FRAME_TABLE`. [[ast/ast.go:244-257]]()

#### RawStatement
Contains a string of literal assembly code to be passed through to the output without modification. [[ast/ast.go:150-153]()

**Sources:** [ast/ast.go:150-218](), [ast/ast.go:244-269]()

---

### Expressions and Boolean Logic

Poryscript uses a dedicated expression system for `if`, `while`, and `switch` conditions.

#### OperatorExpression
The most common leaf node in a boolean expression. It represents a check against the game state.
*   **`Type`**: The operator type (e.g., `flag()`, `var()`, `defeated()`). [[ast/ast.go:375-375]]()
*   **`Operand`**: The primary target (e.g., `FLAG_TEMP_1`). [[ast/ast.go:376-376]]()

#### BinaryExpression
Combines two `BooleanExpression` nodes using logical operators like `&&` or `||`. [[ast/ast.go:227-231]]()

#### Logic Flow Diagram: Parser to AST
This diagram illustrates how the `Parser` maps Poryscript syntax into the `ast/ast.go` structures.

```mermaid
graph TD
    subgraph "Natural Language Space (Source Code)"
        S["script MyScript { ... }"]
        I["if (flag(FLAG_1)) { ... }"]
        M["movement MyMove { walk_up }"]
    end

    subgraph "Code Entity Space (ast/ast.go)"
        P["ast.Program"]
        SS["ast.ScriptStatement"]
        BS["ast.BlockStatement"]
        IS["ast.IfStatement"]
        OE["ast.OperatorExpression"]
        MS["ast.MovementStatement"]
    end

    S -->|parsed by| SS
    SS -->|contains| BS
    I -->|parsed by| IS
    IS -->|condition| OE
    M -->|parsed by| MS
    SS & MS -->|appended to| P
```

**Sources:** [ast/ast.go:221-243](), [ast/ast.go:366-384](), [parser/parser_test.go:20-67]()

---

### AST Structural Hierarchy

The following diagram shows the relationship between the base interfaces and the concrete implementations used for control flow.

```mermaid
classDiagram
    class Node {
        <<interface>>
        +TokenLiteral() string
    }
    class Statement {
        <<interface>>
        +AllChildren() Statement[]
        +statementNode()
    }
    class BooleanExpression {
        <<interface>>
        +booleanExpressionNode()
        +String() string
    }

    Node <|-- Statement
    Statement <|-- ScriptStatement
    Statement <|-- BlockStatement
    Statement <|-- IfStatement
    Statement <|-- CommandStatement
    
    BooleanExpression <|-- BinaryExpression
    BooleanExpression <|-- OperatorExpression

    ScriptStatement *-- BlockStatement : Body
    BlockStatement o-- Statement : Statements
    IfStatement o-- BooleanExpression : Condition
    IfStatement o-- BlockStatement : Consequence
```

**Sources:** [ast/ast.go:9-25](), [ast/ast.go:66-108](), [ast/ast.go:221-231]()

### Diagnostic Nodes

#### Warning
The `Warning` struct tracks non-fatal issues. Unlike `ParseError`, these do not halt the compilation but are reported to the user.
*   **`Type`**: Currently supports `WarningLineTooLong`. [[ast/ast.go:34-34]]()
*   **`LineNumberStart/End`**: Tracks the physical location in the source file. [[ast/ast.go:40-41]]()
*   **`Message`**: Human-readable description of the warning. [[ast/ast.go:46-46]]()

**Sources:** [ast/ast.go:30-47]()

---

# Page: Error Reporting

# Error Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parser/parse_error.go](parser/parse_error.go)
- [parser/parser_test.go](parser/parser_test.go)

</details>



Poryscript utilizes a structured error reporting system designed to provide precise feedback during the parsing stage. Errors are captured as specialized `ParseError` objects that retain spatial metadata about where the error occurred in the source text, including support for multi-line ranges and UTF-8 character offsets.

## The ParseError Structure

The core of the error reporting infrastructure is the `ParseError` struct defined in the `parser` package. Unlike a standard string-based error, `ParseError` stores comprehensive positional data derived from the lexer's tokens.

### Data Fields
| Field | Type | Description |
| :--- | :--- | :--- |
| `LineNumberStart` | `int` | The starting line of the error (1-indexed). |
| `LineNumberEnd` | `int` | The ending line of the error (for multi-line issues). |
| `CharStart` | `int` | The byte-offset start position on the starting line. |
| `Utf8CharStart` | `int` | The UTF-8-aware character index on the starting line. |
| `CharEnd` | `int` | The byte-offset end position on the ending line. |
| `Utf8CharEnd` | `int` | The UTF-8-aware character index on the ending line. |
| `Message` | `string` | The human-readable error description. |

Sources: [parser/parse_error.go:9-17]()

## Error Generation Functions

The parser provides two primary constructors for creating errors, allowing developers to report issues associated with a single token or a span of multiple tokens.

### NewParseError
`NewParseError(tok token.Token, message string)` is used when an error is localized to a specific token. It maps the token's positional attributes directly to the `ParseError` fields.
*   **Call Example:** Reporting an unexpected token type during recursive descent.
*   **Source:** [parser/parse_error.go:19-29]()

### NewRangeParseError
`NewRangeParseError(tok1, tok2 token.Token, message string)` is used to highlight a range of code. It takes the start position from `tok1` and the end position from `tok2`. This is particularly useful for reporting malformed blocks or invalid expressions that span multiple tokens.
*   **Call Example:** Reporting an invalid condition within an `if` statement where the entire expression is at fault.
*   **Source:** [parser/parse_error.go:31-41]()

## Infrastructure Flow

The following diagram illustrates how spatial data flows from the source text through the lexer into the error reporting system.

### Spatial Data Flow Diagram
"Source Text to ParseError Mapping"
```mermaid
graph TD
    subgraph "Lexer Space"
        L["lexer.Lexer"] -- "Scans UTF-8" --> T["token.Token"]
        T -- "LineNumber" --> P1["Line Metadata"]
        T -- "StartUtf8CharIndex" --> P2["UTF-8 Metadata"]
    end

    subgraph "Parser Space"
        P["parser.Parser"] -- "Detects Syntax Error" --> NPE["NewParseError()"]
        P -- "Detects Range Error" --> NRPE["NewRangeParseError()"]
        
        NPE -- "Extracts Metadata" --> PE["parser.ParseError"]
        NRPE -- "Extracts Metadata" --> PE
    end

    subgraph "Output Space"
        PE -- "Error() string" --> CLI["CLI Output"]
    end

    T -.->|Provides| NPE
    T -.->|Provides| NRPE
```
Sources: [parser/parse_error.go:1-41](), [lexer/lexer.go:1-50]()

## Implementation Detail: UTF-8 Awareness

Poryscript distinguishes between raw byte offsets (`CharStart`/`CharEnd`) and UTF-8 character indices (`Utf8CharStart`/`Utf8CharEnd`). This is critical for accurate error highlighting in IDEs or editors when the source file contains non-ASCII characters (e.g., special symbols or international characters in `text` blocks).

The `Error()` method of the `ParseError` struct implements the standard Go `error` interface, returning a string formatted as `line <N>: <message>`.

Sources: [parser/parse_error.go:43-45]()

## Integration with CLI and Testing

When the `parser.Parser` encounters an error during `ParseProgram()`, it returns the `ParseError` to the caller. In the CLI context, this is typically caught and printed to `stderr`. In the testing suite, these errors are used to validate that the parser correctly identifies invalid syntax.

### Error Reporting Logic
"Parser to CLI Data Flow"
```mermaid
graph LR
    subgraph "parser/parser.go"
        Parser["Parser.ParseProgram()"]
    end

    subgraph "parser/parse_error.go"
        NewParseError["NewParseError"]
        ParseError["ParseError struct"]
    end

    subgraph "main.go (CLI)"
        Cmd["main()"]
        Print["fmt.Fprintln(os.Stderr, err)"]
    end

    Parser -->|Calls| NewParseError
    NewParseError -->|Returns| ParseError
    ParseError -->|Bubble up| Parser
    Parser -->|Return err| Cmd
    Cmd -->|Output| Print
```
Sources: [parser/parser_test.go:38-41](), [parser/parse_error.go:19-45]()

### Example Usage in Tests
The test suite validates that errors are correctly propagated. If `p.ParseProgram()` returns a non-nil error, the test fails and prints the formatted error message using `err.Error()`.

Sources: [parser/parser_test.go:38-41](), [parser/parser_test.go:209-212]()

---

# Page: Emitter

# Emitter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [emitter/emitter.go](emitter/emitter.go)
- [emitter/emitter_test.go](emitter/emitter_test.go)

</details>



The `emitter` package is responsible for the final stage of the Poryscript compilation pipeline. It transforms the Abstract Syntax Tree (AST) produced by the parser into GBA-compatible assembly code. This process involves lowering high-level control flow (like `if`, `while`, and `switch`) into a flat structure of labels and `goto` commands, managing script chunking, and applying optional assembly-level optimizations.

### Core Workflow

The entry point for the emission process is the `Emitter.Emit` method [emitter/emitter.go:33-110](). The emitter iterates through all top-level statements in the `ast.Program` (scripts, maps scripts, movement, marts, and raw blocks) and calls specialized emission functions for each type.

1.  **Label Collection**: It first builds a collection of text labels to ensure proper cross-referencing [emitter/emitter.go:37-40]().
2.  **Statement Processing**: It processes `MapScriptsStatement`, `ScriptStatement`, `RawStatement`, `MovementStatement`, and `MartStatement` [emitter/emitter.go:55-97]().
3.  **Text Emission**: Finally, it appends all `TextStatement` blocks at the end of the output [emitter/emitter.go:101-108]().

### System Architecture

The following diagram illustrates how the `Emitter` bridges the gap between the AST nodes and the final assembly output.

**Emitter Data Flow**
```mermaid
graph TD
    subgraph "AST Space"
        Program["ast.Program"]
        ScriptStmt["ast.ScriptStatement"]
        IfStmt["ast.IfStatement"]
        WhileStmt["ast.WhileStatement"]
    end

    subgraph "Emitter Space"
        New["emitter.New()"]
        Emit["Emitter.Emit()"]
        Chunker["Chunk System"]
        Brancher["Branching Logic"]
        Optimizer["Optimization Pass"]
    end

    subgraph "Output Space"
        ASM[".s Assembly File"]
    end

    Program --> New
    New --> Emit
    Emit --> ScriptStmt
    ScriptStmt --> Chunker
    Chunker --> Brancher
    Brancher --> Optimizer
    Optimizer --> ASM
```
Sources: [emitter/emitter.go:15-30](), [emitter/emitter.go:33-110](), [emitter/emitter.go:159-165]()

---

### Control Flow Decomposition

Poryscript handles complex nesting by decomposing scripts into a collection of self-contained `chunk` objects [emitter/emitter.go:160-165]().

*   **Chunking**: The `emitScriptStatement` function uses a queue-based approach (`remainingChunks`) to break down a script [emitter/emitter.go:167-175](). When the emitter encounters a branching statement (like `if` or `while`), it splits the current chunk, creates new chunks for the branch bodies, and manages a `returnID` to ensure the code eventually jumps back to the shared logic following the branch [emitter/emitter.go:219-222]().
*   **Label Management**: Labels are automatically generated based on the parent script's name and a unique ID (e.g., `Route29_EventScript_WaitingMan_1`) [emitter/emitter_test.go:81-84](). Global vs. local scope is handled by appending `::` or `:` respectively [emitter/emitter.go:114-118]().

For details, see [Chunk System](#3.3.1).

### Branching and Boolean Logic

The emitter translates high-level Poryscript expressions into the limited instruction set of the GBA script engine.

*   **Short-circuiting**: Logic like `&&` and `||` is lowered into a series of `goto_if` checks that skip unnecessary evaluations [emitter/emitter_test.go:136-143]().
*   **Comparisons**: The system uses a `brancher` interface to handle different types of conditions, such as `compare` for variables, `goto_if_set` for flags, and `call_if_defeated` for trainer battles [emitter/emitter_test.go:93-94](), [emitter/emitter_test.go:141]().

For details, see [Branching and Boolean Logic Emission](#3.3.2).

### Optimization Pass

When the `-optimize` flag is enabled [emitter/emitter.go:26](), the emitter performs a post-processing pass on the generated chunks.

**Optimization Logic**
```mermaid
graph TD
    subgraph "Code Entities"
        FinalChunks["finalChunks map[int]*chunk"]
        OptimizeFunc["Emitter.Emit() with optimize=true"]
    end

    subgraph "Transformations"
        Fallthrough["Fallthrough Optimization"]
        JumpThread["Jump Threading"]
        DeadLabel["Label Consolidation"]
    end

    OptimizeFunc --> FinalChunks
    FinalChunks --> Fallthrough
    Fallthrough --> JumpThread
    JumpThread --> DeadLabel
```
Sources: [emitter/emitter.go:23-30](), [emitter/emitter_test.go:192-214]()

The optimizer reduces the assembly footprint by:
1.  **Removing Redundant Gotos**: If a `goto` points to the very next line, it is removed to allow natural "fallthrough" [emitter/emitter_test.go:195-204]().
2.  **Consolidating Labels**: Multiple labels pointing to the same sequence of commands are merged [emitter/emitter_test.go:199-200]().
3.  **Branch Inversion**: Inverting comparison logic to eliminate extra jumps [emitter/emitter_test.go:219-223]().

Sources: [emitter/emitter.go:13-30](), [emitter/emitter.go:159-222](), [emitter/emitter_test.go:75-214]()

---

# Page: Chunk System

# Chunk System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [emitter/chunk.go](emitter/chunk.go)
- [emitter/emitter.go](emitter/emitter.go)

</details>



The **Chunk System** is the core abstraction used by the `emitter` package to lower high-level Poryscript control flow (like `if`, `while`, and `switch`) into linear GBA assembly. Instead of attempting to emit assembly in a single pass, Poryscript decomposes scripts into discrete `chunk` objects that logically branch to one another.

## The Chunk Abstraction

A `chunk` represents a contiguous sequence of assembly commands that ends in either a branch (jump), a terminal command (`end`/`return`), or a fallthrough to another chunk.

### Chunk Structure
The `chunk` struct is defined in `emitter/chunk.go` and contains the following key fields:
*   **`id`**: A unique integer identifying the chunk within a script. `id: 0` is reserved for the main script entrypoint [emitter/chunk.go:22-25]().
*   **`returnID`**: The ID of the chunk that this chunk should return to after completing its logic. If `-1`, the chunk ends the script execution [emitter/chunk.go:15](), [emitter/chunk.go:74-76]().
*   **`statements`**: A slice of `ast.Statement` (specifically commands and labels) that make up the body of the chunk [emitter/chunk.go:17]().
*   **`branchBehavior`**: An implementation of the `brancher` interface that defines how this chunk branches to other chunks (e.g., `if` conditions or `switch` cases) [emitter/chunk.go:18]().

### Data Flow: AST to Chunks
The `Emitter.emitScriptStatement` function initializes the process by creating the first chunk from the script's body [emitter/emitter.go:167-169](). It then iterates through statements, splitting the current chunk whenever it encounters a control-flow statement [emitter/emitter.go:172-218]().

#### Mapping Poryscript to Chunk Entities
The following diagram shows how the `Emitter` transforms high-level Poryscript constructs into `chunk` objects.

**Entity Mapping: Poryscript Source to Chunk Objects**
```mermaid
graph TD
    subgraph "Natural Language / Source Space"
        P_SCRIPT["script MyScript { ... }"]
        P_IF["if (flag(FLAG_A)) { ... }"]
        P_CMD["message('Hello')"]
    end

    subgraph "Code Entity Space (emitter package)"
        E_EMITTER["Emitter.emitScriptStatement"]
        E_CHUNK_0["chunk (id: 0)"]
        E_CHUNK_IF["chunk (id: 1, branchBehavior: jump)"]
        E_CHUNK_POST["chunk (id: 2, returnID: -1)"]
    end

    P_SCRIPT --> E_EMITTER
    E_EMITTER --> E_CHUNK_0
    P_IF --> E_CHUNK_IF
    P_CMD --> E_CHUNK_0
    E_CHUNK_0 -.->|"splitChunkForBranch"| E_CHUNK_IF
    E_CHUNK_IF -.->|"returnID"| E_CHUNK_POST
```
Sources: [emitter/emitter.go:159-172](), [emitter/chunk.go:13-19](), [emitter/chunk.go:94-111]()

---

## Splitting and Branching

### `splitChunkForBranch`
When the emitter encounters a control-flow node (like an `IfStatement`), it must split the current sequence of statements. The function `splitChunkForBranch` handles this logic [emitter/chunk.go:94-111]().

1.  **Check Position**: If the control-flow statement is the last in the current chunk, the `returnID` remains the same as the current chunk's `returnID` [emitter/chunk.go:96-99]().
2.  **Create Post-Logic Chunk**: If there are statements following the branch, `createPostLogicChunk` is called to wrap the remaining statements into a new chunk [emitter/chunk.go:104-108]().
3.  **Update Links**: The current chunk's `returnID` is updated to point to this new "post-logic" chunk, ensuring that once the branch logic finishes, execution resumes at the correct point [emitter/chunk.go:108]().

### ReturnID Semantics
The `returnID` is critical for maintaining the call stack of nested blocks.
*   **`returnID = -1`**: Signals that the chunk should emit a terminal command (`end` or `return`) [emitter/chunk.go:74-76]().
*   **`returnID > 0`**: Signals that the chunk should `goto` the specified chunk ID unless it can fall through [emitter/chunk.go:77-81]().

---

## Label Rendering and Collision Avoidance

### Label Formats
Chunks are rendered into assembly labels using the script name and the chunk ID [emitter/chunk.go:21-27]().
*   **Main Entrypoint**: Rendered as `ScriptName::` (Global) or `ScriptName:` (Local) [emitter/chunk.go:31-37]().
*   **Sub-Chunks**: Rendered as `ScriptName_ID:`. These are always rendered with a single colon as they are internal to the script [emitter/chunk.go:35]().

### User-Defined Labels
Poryscript allows users to define their own labels within a `script` block. To prevent conflicts with the auto-generated chunk system:
1.  The `Emitter` maintains a map of `chunkLabels` and `textLabels` [emitter/chunk.go:39]().
2.  During `renderStatements`, if a `LabelStatement` matches an existing auto-generated label, a `ParseError` is thrown [emitter/chunk.go:51-56]().
3.  User labels support scope modifiers: `label::` renders as a global assembly label, while `label:` renders as local [emitter/chunk.go:136-144]().

---

## Optimization and Fallthrough

The emitter attempts to minimize the number of `goto` commands in the final output by utilizing **Fallthrough Optimization**.

### Fallthrough Logic
In `renderBranching`, the emitter checks if the `returnID` of the current chunk is equal to the `nextChunkID` (the ID of the chunk immediately following it in the emission order) [emitter/chunk.go:77-81]().
*   If `returnID == nextChunkID`, no `goto` is emitted, and the code "falls through" naturally into the next label [emitter/chunk.go:84-85]().
*   If they differ, an explicit `goto ScriptName_ID` is emitted [emitter/chunk.go:79]().

**Chunk Emission Flow**
```mermaid
graph LR
    subgraph "Emitter.Emit()"
        C0["Chunk 0"]
        C1["Chunk 1"]
        C2["Chunk 2"]
    end

    C0 -->|renderStatements| S0["ASM: commands..."]
    C0 -->|renderBranching| B0{ReturnID == Next?}
    B0 -- Yes --> FT["Fallthrough (No Goto)"]
    B0 -- No --> GT["ASM: goto Script_1"]
    
    S0 --> B0
    FT --> C1
    GT --> C1
```
Sources: [emitter/chunk.go:67-85](), [emitter/emitter.go:160-172]()

### Terminator Selection
Chunks determine their termination command via `getTerminatorCommand` [emitter/chunk.go:87-92](). 
*   If the chunk was terminated by an explicit `end` in the source, it uses `end` [emitter/chunk.go:88-90]().
*   Otherwise, it defaults to `return` [emitter/chunk.go:91]().

Sources:
* [emitter/emitter.go:159-218]() (Chunk generation loop)
* [emitter/chunk.go:13-19]() (Chunk struct definition)
* [emitter/chunk.go:21-37]() (Label rendering logic)
* [emitter/chunk.go:39-65]() (Statement rendering and collision check)
* [emitter/chunk.go:67-85]() (Branching and fallthrough logic)
* [emitter/chunk.go:94-111]() (Chunk splitting logic)

---

# Page: Branching and Boolean Logic Emission

# Branching and Boolean Logic Emission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [emitter/branch.go](emitter/branch.go)
- [emitter/emitter.go](emitter/emitter.go)

</details>



The branching and boolean logic emission system is responsible for lowering high-level Poryscript control flow (like `if`, `while`, and `switch`) into GBA assembly jump commands (`goto`, `goto_if_eq`, etc.). This process involves decomposing complex boolean expressions into a series of linear script chunks connected by a branching interface.

## The Brancher Interface

The core of branching emission is the `brancher` interface. It abstracts how a script chunk decides where to go next after its primary statements have executed.

| Implementation | Purpose |
| :--- | :--- |
| `jump` | A simple unconditional jump to a destination chunk. |
| `breakContext` | Handles `break` statements, jumping to the end of a loop or returning if no chunk remains. |
| `leafExpressionBranch` | Handles a single boolean comparison (e.g., `flag(FLAG_A)`) within an expression. |
| `switchBranch` | Handles `switch` statement logic using `switch` and `case` assembly commands. |

Sources: `[emitter/branch.go:12-15]()`, `[emitter/branch.go:24-26]()`, `[emitter/branch.go:44-46]()`, `[emitter/branch.go:67-71]()`, `[emitter/branch.go:102-107]()`

### Brancher Data Flow

The following diagram illustrates how the `Emitter` uses the `brancher` interface to resolve the destination of script chunks.

**Brancher Implementation Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'If FLAG_A is set, go to... '"]
        B["'Break out of the loop'"]
        C["'Switch based on VAR_TEMP'"]
    end

    subgraph "Code Entity Space"
        A --> LEB["leafExpressionBranch (emitter/branch.go)"]
        B --> BC["breakContext (emitter/branch.go)"]
        C --> SB["switchBranch (emitter/branch.go)"]

        LEB -- "calls" --> RFC["renderFlagComparison"]
        BC -- "emits" --> GOTO["goto [label]"]
        SB -- "emits" --> SW["switch [var]"]
    end
```
Sources: `[emitter/branch.go:49-59]()`, `[emitter/branch.go:74-89]()`, `[emitter/branch.go:110-136]()`, `[emitter/branch.go:158-165]()`

## Boolean Expression Emission

Poryscript supports compound boolean logic using `&&` (AND) and `||` (OR) operators. These are emitted using short-circuit evaluation logic.

### Comparison Rendering
When a `leafExpressionBranch` is rendered via `renderBranchComparison`, it dispatches to specific functions based on the `ast.OperatorExpression` type:

1.  **Flags**: Uses `goto_if_set` or `goto_if_unset` based on whether the expression checks for `TRUE` or `FALSE`.
2.  **Variables**: Emits a `compare` (or `compare_var_to_value` for strict comparisons) followed by a conditional jump command like `goto_if_eq`, `goto_if_lt`, etc.
3.  **Defeated**: Emits `checktrainerflag` followed by `goto_if 1` or `goto_if 0`.

Sources: `[emitter/branch.go:146-156]()`, `[emitter/branch.go:158-165]()`, `[emitter/branch.go:167-187]()`, `[emitter/branch.go:189-195]()`

### Short-Circuit Logic
Boolean logic is handled by creating "truthy" and "falsey" destinations for every leaf.
*   **AND (`&&`)**: If the first leaf is false, it immediately jumps to the `falsey` destination (short-circuit).
*   **OR (`||`)**: If the first leaf is true, it immediately jumps to the `truthy` destination (short-circuit).

This logic is implemented during the chunk creation phase in `emitter.go`, where `createBooleanExpressionChunks` recursively breaks down the `ast.BooleanExpression` tree.

Sources: `[emitter/emitter.go:503-518]()`, `[emitter/emitter.go:520-561]()`

## Switch Statement Emission

The `switchBranch` implementation handles the emission of `switch` blocks. It maps an `ast.SwitchStatement` to the engine's native `switch` and `case` assembly macros.

### Switch Logic Flow
1.  **Operand**: The variable being checked is emitted with the `switch` command.
2.  **Cases**: Each case is emitted as `case [value], [label]`.
3.  **Default**: If a `default` block exists, it is rendered as a `goto` at the end of the case list.
4.  **Fallthrough**: If no default exists and no cases match, the script jumps to the `destChunkID` (the logic following the switch).

**Switch Emission Architecture**
```mermaid
graph TD
    subgraph "AST Representation"
        SS["ast.SwitchStatement"]
        SS --> OP["Operand (token.Token)"]
        SS --> CS["Cases ([]*ast.Case)"]
    end

    subgraph "Emitter Logic"
        SB["switchBranch (emitter/branch.go)"]
        OP -- "populates" --> SB
        CS -- "populates" --> SCB["switchCaseBranch"]
    end

    subgraph "Assembly Output"
        SB -- "renderBranchConditions" --> SW_OUT["switch VAR_TEMP"]
        SCB -- "renderBranchConditions" --> CASE_OUT["case 1, label_1"]
    end
```
Sources: `[emitter/branch.go:102-107]()`, `[emitter/branch.go:110-124]()`, `[emitter/emitter.go:348-378]()`

## Implementation Details

### Jump Registration
The `brancher` interface methods accept a `registerJumpChunk func(int)` callback. This is critical for the `Emitter` to track which chunks are actually reachable. When a brancher renders a `goto` to a specific chunk ID, it calls this function to ensure that chunk is marked for inclusion in the final assembly output.

Sources: `[emitter/branch.go:13]()`, `[emitter/branch.go:31]()`, `[emitter/branch.go:54]()`, `[emitter/branch.go:75]()`

### Line Markers
If line markers are enabled (`-l` flag), the brancher calls `tryEmitLineMarker` before rendering comparison commands. This ensures that the generated assembly can be traced back to the specific line in the `.pory` source file where the `if` or `switch` condition was defined.

Sources: `[emitter/branch.go:111]()`, `[emitter/branch.go:115]()`, `[emitter/branch.go:147]()`

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [command_config.json](command_config.json)
- [font_config.json](font_config.json)

</details>



Poryscript utilizes two JSON configuration files to customize its behavior for different Pokémon decompilation projects. These files allow the compiler to understand game-specific font metrics for text formatting and command-specific variable assignments for control flow.

The configuration files are typically passed to the CLI via the `-fc` (`--font-config`) and `-cc` (`--command-config`) flags [poryscript.go:42-43]().

## Configuration Architecture

The following diagram illustrates how the configuration files bridge the gap between high-level Poryscript source code and the generated assembly.

### System Configuration Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Source)"
        [InputSource] -- "format()" --> [TextFormatting]
        [InputSource] -- "if(cmd())" --> [ConditionalLogic]
     graph TD
    subgraph "Code Entity Space (Internal)"
        [font_config.json] -- "Informs" --> [FormatText]
        [command_config.json] -- "Informs" --> [CommandConfig]
        
        [FormatText] -- "Uses" --> [widths]
        [FormatText] -- "Uses" --> [textReplacements]
        
        [CommandConfig] -- "Maps" --> [autovar_commands]
        [CommandConfig] -- "Identifies" --> [VAR_RESULT]
    end
```
Sources: [font_config.json:1-353](), [command_config.json:1-97]()

## font_config.json

The `font_config.json` file is the primary driver for the `format()` operator and the text formatting engine. It defines the pixel widths of every character, allowing Poryscript to perform accurate word-wrapping and line-length validation during compilation.

Key components include:
*   **`defaultFontId`**: Specifies which font to use if none is provided in the `format()` call [font_config.json:2]().
*   **`fonts`**: A map of font identifiers (e.g., `1_latin_rse`) containing `maxLineLength`, `numLines`, and a comprehensive `widths` table for runes and control codes [font_config.json:3-178]().
*   **`textReplacements`**: A pipeline of regex patterns and replacements (e.g., converting `\e` to `é`) applied before width calculation [font_config.json:348-353]().

For a complete reference on font metrics and replacement pipelines, see [font_config.json](#4.1).

## command_config.json

The `command_config.json` file enables "AutoVar" functionality. In Poryscript, you can use certain commands directly within `if` or `switch` statements. To do this, the compiler must know which script variable (like `VAR_RESULT`) the game engine uses to store that command's output.

### AutoVar Mapping Logic
```mermaid
graph LR
    subgraph "command_config.json Schema"
        [autovar_commands] --> [StaticAssignment]
        [autovar_commands] --> [DynamicAssignment]
    end

    [StaticAssignment] -- "var_name" --> [VAR_RESULT_or_0x8004]
    [DynamicAssignment] -- "var_name_arg_position" --> [ArgIndex]

    subgraph "Parser Logic"
        [CommandConfig] -- "lookUp" --> [Parser]
    end
```
Sources: [command_config.json:2-96]()

This file defines two types of assignments:
1.  **Static Assignments**: Commands like `additem` or `random` always store their result in `VAR_RESULT` [command_config.json:9-11, 66-68]().
2.  **Dynamic Assignments**: Commands like `specialvar` or `checkcoins` take a variable as an argument; the config specifies which argument index contains that variable [command_config.json:3-5, 78-80]().

For details on the `autovar_commands` schema and parser integration, see [command_config.json](#4.2).

Sources:
*   [font_config.json:1-353]()
*   [command_config.json:1-97]()

---

# Page: font_config.json

# font_config.json

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [font_config.json](font_config.json)
- [parser/formattext.go](parser/formattext.go)
- [parser/formattext_test.go](parser/formattext_test.go)

</details>



The `font_config.json` file is a critical configuration component that drives the Poryscript text formatting engine. It defines the pixel widths for characters across different fonts, specifies engine-wide text replacement rules, and sets constraints for line length and line counts. This data is consumed primarily by the `FormatText` and `ValidateLineWidths` functions to ensure that scripts containing the `format()` operator or `autostring` literals fit within the GBA's graphical limitations.

## Schema Definition

The configuration is structured into three primary top-level keys: `defaultFontId`, `fonts`, and `textReplacements` [parser/formattext.go:28-33]().

### FontConfig Object
| Field | Type | Description |
| :--- | :--- | :--- |
| `defaultFontId` | `string` | The key of the font to use if no `fontId` is specified in a `format()` call [parser/formattext.go:29](). |
| `fonts` | `map[string]Fonts` | A dictionary of font definitions, keyed by a unique string ID [parser/formattext.go:30](). |
| `textReplacements` | `[]TextReplacement` | A pipeline of substitution rules applied to all string literals during parsing [parser/formattext.go:31](). |

### Fonts Object
Each entry in the `fonts` map defines the physical constraints of a specific GBA font [parser/formattext.go:35-40]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `widths` | `map[string]int` | A table mapping characters (runes) or control codes (e.g., `{PLAYER}`) to their pixel widths [parser/formattext.go:36](). |
| `cursorOverlapWidth` | `int` | Pixels reserved for the "next page" prompt cursor. This reduces the effective `maxLineLength` for lines ending in `\l` or `\p` [parser/formattext.go:37](). |
| `maxLineLength` | `int` | The maximum total pixel width allowed for a single line of text [parser/formattext.go:38](). |
| `numLines` | `int` | The standard number of lines visible in a text box before a scroll or page break is required [parser/formattext.go:39](). |

**Sources:** [parser/formattext.go:28-40](), [font_config.json:1-347]()

---

## Text Replacements Pipeline

The `textReplacements` array defines a preprocessing pipeline. When `LoadFontConfig` is called, these rules are compiled into a internal list of `compiledTextReplacement` objects [parser/formattext.go:61-78]().

### TextReplacement Structure
- **Pattern**: The string to search for.
- **Replacement**: The string to substitute.
- **IsRegex**: If `true`, the pattern is treated as a Go regular expression [parser/formattext.go:13-17]().

### Execution Order
Rules are applied sequentially in the order they appear in the JSON file [parser/formattext.go:81-90](). For example, the default config converts `\e` to `é` and `\au` to `{UP_ARROW}` [font_config.json:348-353]().

### Data Flow: Config Loading to Application
The following diagram illustrates how `font_config.json` is ingested and used to transform raw script text.

**Text Replacement Pipeline Flow**
```mermaid
graph TD
    subgraph "Initialization"
        A["font_config.json"] --> B["LoadFontConfig()"]
        B --> C["compileReplacements()"]
        C --> D["compiledTextReplacement list"]
    end

    subgraph "Processing Pipeline"
        E["Raw String Literal"] --> F["ApplyTextReplacements()"]
        F --> G{"Is Regex?"}
        G -- "Yes" --> H["Regexp.ReplaceAllString()"]
        G -- "No" --> I["strings.ReplaceAll()"]
        H --> J["Transformed Text"]
        I --> J
    end
    
    D -. "Stored in FontConfig.compiled" .-> F
```
**Sources:** [parser/formattext.go:43-91](), [font_config.json:348-354]()

---

## RSE vs. FRLG Font Differences

The default `font_config.json` provides specific profiles for Ruby/Sapphire/Emerald (`1_latin_rse`) and FireRed/LeafGreen (`1_latin_frlg`).

| Feature | RSE (`1_latin_rse`) | FRLG (`1_latin_frlg`) |
| :--- | :--- | :--- |
| **Space Width** | 3 pixels [font_config.json:9]() | 6 pixels [font_config.json:184]() |
| **Cursor Overlap** | 0 pixels [font_config.json:7]() | 10 pixels [font_config.json:182]() |
| **Lowercase 'i'** | 4 pixels [font_config.json:136]() | 4 pixels [font_config.json:310]() |
| **Exclamation '!'** | 4 pixels [font_config.json:86]() | 6 pixels [font_config.json:260]() |

The `cursorOverlapWidth` is particularly important for FRLG. In FRLG, the game renders a blinking cursor at the end of the line when a `\l` (line scroll) or `\p` (new page) is encountered. Poryscript accounts for this by subtracting the `cursorOverlapWidth` from the `maxLineLength` during validation for those specific segments [parser/formattext.go:124-140]().

**Sources:** [font_config.json:4-346](), [parser/formattext.go:112-115]()

---

## Consumer Functions: FormatText and ValidateLineWidths

The `FontConfig` struct provides two primary methods for text processing.

### 1. FormatText
This function implements the word-wrapping algorithm. It uses the `widths` table to calculate how many words can fit on a line before inserting an escape sequence (`\n`, `\l`, or `\p`) [parser/formattext.go:230-240]().
- **Word Tokenization**: Uses `getNextWord` to identify boundaries, treating control codes like `{PLAYER}` as atomic units [parser/formattext_test.go:47-85]().
- **Dynamic Calculation**: If a character is missing from the `widths` table, it defaults to a fallback width (usually 6 pixels) [parser/formattext.go:250-260]().

### 2. ValidateLineWidths
Used as a linting step, this function checks if existing text (often after manual formatting or replacements) exceeds the font's `maxLineLength`.

- **Segment Splitting**: It uses `splitOnLineBreakEscapes` to break text into sub-segments based on `\n`, `\l`, and `\p` [parser/formattext.go:178-228]().
- **Context-Aware Limits**: If a segment ends in `\l` or `\p`, it validates against `maxWidth - cursorOverlapWidth` [parser/formattext.go:137-140]().
- **Error Reporting**: Returns a slice of `LineTooLongError` containing the pixel width, max width, and the exact character offsets for error reporting [parser/formattext.go:94-103]().

**Validation Logic Association**
```mermaid
graph LR
    subgraph "parser/formattext.go"
        A["ValidateLineWidths()"] --> B["splitOnLineBreakEscapes()"]
        B --> C["lineSegment"]
        C --> D["computeLinePixelWidth()"]
        D --> E["getRunePixelWidth()"]
        E -. "Lookup" .-> F[("FontConfig.Fonts.Widths")]
    end

    subgraph "Error Reporting"
        D --> G{"Width > Limit?"}
        G -- "Yes" --> H["LineTooLongError"]
    end
```
**Sources:** [parser/formattext.go:119-158](), [parser/formattext.go:170-176](), [parser/formattext_test.go:87-182]()

---

# Page: command_config.json

# command_config.json

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [command_config.json](command_config.json)
- [main.go](main.go)
- [parser/parser.go](parser/parser.go)

</details>



The `command_config.json` file is a critical configuration component that defines how Poryscript handles "AutoVar" commands. These are scripting commands that implicitly or explicitly store a return value into a script variable (like `VAR_RESULT`), allowing them to be used directly within Poryscript control flow expressions (e.g., `if (checkitem(ITEM_POTION))`).

## Overview and Purpose

In standard GBA script assembly, many commands perform an action and store the result in a specific RAM variable. To use these in a conditional, a scripter would normally need two lines: the command itself, followed by a comparison command like `compare VAR_RESULT, 1`.

Poryscript automates this via the `autovar_commands` schema. When the parser encounters a command defined in `command_config.json` inside a boolean expression, it automatically knows which variable to check to determine the "truthiness" of that command's execution.

### Data Flow: Config to Parser

The configuration is loaded during the initial execution phase and passed into the `Parser` instance.

1.  **Loading**: `main.go` calls `readCommandConfig` [main.go:114-129](), which unmarshals the JSON into a `parser.CommandConfig` struct.
2.  **Initialization**: The `parser.New` function receives this `CommandConfig` [parser/parser.go:97-124]().
3.  **Consumption**: The `Parser` uses the `commandConfig` field [parser/parser.go:84]() to validate and transform `CommandStatement` nodes during expression parsing.

## Schema Reference

The configuration consists of a single top-level object `autovar_commands`, which maps command names to their return-variable behavior.

### `AutoVarCommand` Struct
The structure is defined in `parser/parser.go`:
| Field | Type | Description |
| :--- | :--- | :--- |
| `var_name` | `string` | A static variable name (e.g., `VAR_RESULT`) where the command always stores its result. |
| `var_name_arg_position` | `*int` | A 0-based index pointing to which argument in the command call specifies the destination variable. |

Sources: [parser/parser.go:57-64](), [command_config.json:1-97]()

---

## Command Assignment Types

### 1. Static Assignment (`var_name`)
This is used for commands that have a hard-coded destination variable in the engine's C code. Most commands in `command_config.json` use this pattern.

**Example: `getpartysize`**
```json
"getpartysize": {
  "var_name": "VAR_RESULT"
}
```
In Poryscript: `if (getpartysize == 6)`
Generated Assembly:
```assembly
getpartysize
compare VAR_RESULT, 6
```
Sources: [command_config.json:6-8]()

### 2. Dynamic Assignment (`var_name_arg_position`)
Some commands allow the scripter to provide the variable name as an argument. Poryscript needs to know which argument that is to correctly generate the comparison.

**Example: `specialvar`**
```json
"specialvar": {
  "var_name_arg_position": 0
}
```
In Poryscript: `if (specialvar(VAR_0x8004, SPECIAL_CHECK_SOMETHING))`
The parser identifies `VAR_0x8004` as the variable to compare against because it is at index `0`.

Sources: [command_config.json:3-5](), [command_config.json:78-80]()

---

## Implementation Details

### Parser Integration
When the parser processes a `BooleanExpression`, it checks if a `CommandStatement` is being used as an operand. It uses the `CommandConfig` to determine if the command is "AutoVar-compatible."

**Logic Flow in `parser/parser.go`**:
1.  The parser identifies a command name.
2.  It looks up the name in `p.commandConfig.AutoVarCommands` [parser/parser.go:58]().
3.  If `VarName` is set, it uses that string for the comparison.
4.  If `VarNameArgPosition` is set, it retrieves the token text at that specific index from the command's arguments list.

### Natural Language to Code Entity Mapping

The following diagrams illustrate how the JSON configuration values map to the internal Go structures and how they are utilized during the parsing of a script.

**Configuration Mapping**
Title: Mapping JSON Schema to parser.CommandConfig
```mermaid
graph TD
    subgraph "JSON Space (command_config.json)"
        J_Root["{ 'autovar_commands': { ... } }"]
        J_Cmd["'specialvar': { 'var_name_arg_position': 0 }"]
    end

    subgraph "Code Space (parser/parser.go)"
        C_CC["type CommandConfig struct"]
        C_AVC["type AutoVarCommand struct"]
        C_VN["VarName string"]
        C_VNAP["VarNameArgPosition *int"]
    end

    J_Root -- "unmarshals to" --> C_CC
    J_Cmd -- "defines entry in" --> C_CC
    C_CC -- "contains map of" --> C_AVC
    C_AVC -- "maps to" --> C_VN
    C_AVC -- "maps to" --> C_VNAP
```
Sources: [parser/parser.go:57-64](), [main.go:114-129]()

**Expression Parsing Data Flow**
Title: AutoVar Resolution Flow in Parser
```mermaid
graph TD
    A["Parser.parseExpression()"] --> B{"Is Command?"}
    B -- "Yes" --> C["Lookup in CommandConfig"]
    C --> D{"Assignment Type?"}
    D -- "Static (var_name)" --> E["Use fixed VAR_RESULT/VAR_0x8004"]
    D -- "Dynamic (arg_pos)" --> F["Extract variable from CommandStatement.Args[pos]"]
    E --> G["Create ast.ComparisonExpression"]
    F --> G
    G --> H["Emitter uses variable for 'compare' opcode"]
```
Sources: [parser/parser.go:108](), [emitter/emitter.go:13-15]() (Note: Emitter logic consumes the resolved AST produced by Parser).

## Common Static Assignments
The default `command_config.json` includes several standard mappings for the Pokeemerald/Pokefirered expansion environments:

| Command | Variable |
| :--- | :--- |
| `yesnobox` | `VAR_RESULT` |
| `multichoice` | `VAR_RESULT` |
| `random` | `VAR_RESULT` |
| `checkmoney` | `VAR_RESULT` |
| `choosecontestmon` | `VAR_0x8004` |
| `checkitem` | `VAR_RESULT` |

Sources: [command_config.json:42-44](), [command_config.json:63-65](), [command_config.json:69-71]()

---

# Page: Text Formatting Engine

# Text Formatting Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [parser/formattext.go](parser/formattext.go)
- [parser/formattext_test.go](parser/formattext_test.go)

</details>



The Text Formatting Engine is a core subsystem of Poryscript responsible for transforming raw strings into game-ready text. It handles the automatic insertion of line-break control codes (`\n`, `\l`, `\p`) based on pixel-width calculations and provides a linting mechanism to ensure manually formatted text does not overflow the in-game text box.

The engine relies on `font_config.json` to define font metrics, including character widths and line limits [parser/formattext.go:26-40]().

## System Architecture

The formatting process is a pipeline that begins with text replacement and ends with either automated word-wrapping or width validation.

### Text Formatting Pipeline
Title: Text Replacement and Formatting Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        "RawString"["Raw Poryscript String"]
    end

    subgraph "Code Entity Space"
        "ApplyTextReplacements"["FontConfig.ApplyTextReplacements()"]
        "FormatText"["FontConfig.FormatText()"]
        "ValidateLineWidths"["FontConfig.ValidateLineWidths()"]
        "ComputeWidth"["FontConfig.computeLinePixelWidth()"]
    end

    "RawString" --> "ApplyTextReplacements"
    "ApplyTextReplacements" --> "FormatText"
    "ApplyTextReplacements" --> "ValidateLineWidths"
    "FormatText" --> "ComputeWidth"
    "ValidateLineWidths" --> "ComputeWidth"
```
**Sources:** [parser/formattext.go:82-91](), [parser/formattext.go:119-158](), [parser/formattext.go:268-292]()

## The format() Operator

The `format()` operator is the primary user interface for the formatting engine. When the compiler encounters this operator, it invokes the `FormatText` logic to automatically wrap text to fit within specified pixel bounds. It supports named parameters to override default font settings and line counts.

For a detailed guide on syntax and usage, see [format() Operator Usage](#5.1).

**Sources:** [parser/formattext.go:268-275](), [parser/formattext_test.go:5-45]()

## Pixel-Width Calculation

At the heart of the engine is the pixel-width calculator. Unlike simple character counting, Poryscript calculates the actual rendered width of strings using font-specific width tables.

*   **Rune Widths:** Individual characters (runes) are looked up in the `Widths` map [parser/formattext.go:36]().
*   **Control Codes:** Text inside braces (e.g., `{PLAYER}`) is treated as a single unit. Its width is calculated based on specific game logic or a fallback value [parser/formattext.go:230-266]().
*   **Cursor Overlap:** The engine accounts for the "waiting" cursor in games like *Emerald*, which reduces the available width on lines ending in `\l` or `\p` [parser/formattext.go:124-140]().

For technical details on the calculation algorithms and font configuration, see [Font Configuration and Width Calculation Internals](#5.2).

**Sources:** [parser/formattext.go:119-125](), [parser/formattext.go:230-240]()

## Word-Wrapping Algorithm

The `FormatText` function implements a greedy word-wrapping algorithm. It tokenizes the input into "words" using `getNextWord`, which respects control codes and existing escape sequences [parser/formattext_test.go:47-85]().

### Wrapping Logic
1.  **Tokenization:** Splits text into words, treating `{...}` blocks as non-breaking units [parser/formattext.go:328-368]().
2.  **Width Check:** Measures the `wordPixelWidth`. If adding the word exceeds the `maxWidth`, a line break is inserted [parser/formattext.go:268-280]().
3.  **Break Selection:** The engine chooses between `\n` (new line), `\l` (scroll line), or `\p` (new page) based on the `numLines` configuration for the selected font [parser/formattext.go:35-40]().

**Sources:** [parser/formattext.go:268-326](), [parser/formattext.go:328-368]()

## Text Replacement Pipeline

Before formatting or validation occurs, Poryscript passes all strings through a replacement pipeline. This allows developers to define global aliases or shorthand for common strings or control codes in `font_config.json`.

*   **Literal Replacements:** Simple string-to-string substitution [parser/formattext.go:87-89]().
*   **Regex Replacements:** Pattern-based substitution for complex transformations [parser/formattext.go:84-86]().

**Sources:** [parser/formattext.go:11-24](), [parser/formattext.go:82-91]()

## Line Width Validation (Linting)

For strings that do not use the `format()` operator (manual strings), the engine provides `ValidateLineWidths`. This function acts as a linter, checking if any segment of the text exceeds the maximum pixel width of the target font.

*   **Segmenting:** Text is split by manual escape codes (`\n`, `\l`, `\p`) [parser/formattext.go:181-228]().
*   **Error Reporting:** If a segment is too long, the engine returns a `LineTooLongError` containing the exact pixel width and character offset [parser/formattext.go:94-103]().

### Validation Logic Entity Map
Title: ValidateLineWidths Internal Logic
```mermaid
graph LR
    subgraph "Code Entity Space"
        "V"["ValidateLineWidths"]
        "S"["splitOnLineBreakEscapes"]
        "C"["computeLinePixelWidth"]
        "E"["LineTooLongError"]
    end

    "V" --> "S"
    "S" -- "Yields lineSegment" --> "C"
    "C" -- "If width > maxWidth" --> "E"
```
**Sources:** [parser/formattext.go:119-158](), [parser/formattext.go:181-187]()

---

# Page: format() Operator Usage

# format() Operator Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [parser/formattext.go](parser/formattext.go)

</details>



The `format()` operator is a built-in Poryscript feature designed to automate the word-wrapping of text to fit within the constraints of in-game text boxes. It calculates pixel widths based on a provided font configuration and inserts the appropriate line-break control codes (`\n`, `\l`, `\p`) automatically.

### Syntax and Parameters

The `format()` operator can be used anywhere a string is expected, most commonly within `msgbox` commands or `text` blocks [README.md:30-35](). It supports both positional and named parameters.

```poryscript
// Basic usage (positional)
format("This is a long string that will be wrapped.")

// Named parameters for granular control
format(
    "This text uses a specific font and custom line limits.",
    fontId = "1_latin_frlg",
    maxLineLength = 200,
    numLines = 3
)
```

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `text` | `string` | The input text to be formatted. |
| `fontId` | `string` | The ID of the font to use for width calculations, defined in `font_config.json` [parser/formattext.go:28-33](). |
| `maxLineLength`| `int` | The maximum width of a single line in pixels [parser/formattext.go:38](). |
| `numLines` | `int` | The number of lines displayed before a page break (`\p`) or scroll (`\l`) is required [parser/formattext.go:39](). |

Sources: [README.md:30-35](), [parser/formattext.go:26-40](), [CHANGELOG.md:51-53]()

---

### Data Flow: From String to Formatted Output

When the parser encounters a `format()` operator, it passes the text and parameters to the `FormatText` subsystem. This system uses the `FontConfig` to determine the exact pixel width of every character and control code.

#### Implementation Logic
1.  **Text Replacement**: Before formatting, global replacements defined in `font_config.json` are applied [parser/formattext.go:82-91]().
2.  **Tokenization**: The text is split into "words" (including spaces and control codes) [parser/formattext.go:263-280]().
3.  **Width Calculation**: The engine calculates the width of each word using character-specific widths from the config [parser/formattext.go:230-245]().
4.  **Line Breaking**:
    *   If a word exceeds the remaining `maxLineLength`, a line break is inserted.
    *   The first break is `\n` (new line).
    *   Subsequent breaks up to `numLines` use `\n`.
    *   Once `numLines` is reached, the engine inserts `\l` (scroll) or `\p` (page break) depending on the context and configuration [parser/formattext.go:137-141]().

#### Natural Language to Code Entity Space: Formatting Pipeline
This diagram maps the conceptual formatting steps to the internal functions in `parser/formattext.go`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Poryscript String"]
        Rules["Formatting Rules (Font, Widths)"]
    end

    subgraph "Code Entity Space (parser/formattext.go)"
        ApplyRepl["ApplyTextReplacements()"]
        Format["FormatText()"]
        CalcWidth["computeLinePixelWidth()"]
        GetWord["getNextWord()"]
        Config["FontConfig Struct"]
    end

    Input --> ApplyRepl
    Rules --> Config
    ApplyRepl --> Format
    Config --> Format
    Format --> GetWord
    GetWord --> CalcWidth
    CalcWidth --> Format
```
Sources: [parser/formattext.go:82-91](), [parser/formattext.go:119-158](), [parser/formattext.go:230-261]()

---

### Interaction with Auto-Strings

Poryscript supports "Auto-Strings"—multi-line string literals that automatically handle indentation and basic concatenation. When `format()` is used with an Auto-String, the `format()` operator's logic takes precedence for line breaks, while the Auto-String logic handles the stripping of source-file newlines [README.md:31-33]().

*   **Manual Breaks**: If you include `\N` inside a `format()` string, the engine treats it as a forced "logical" newline, resetting the line counter for `numLines` [CHANGELOG.md:64-65]().
*   **Cursor Overlap**: The engine accounts for the `cursorOverlapWidth` (the space taken by the blinking red arrow in text boxes) when deciding if a line followed by `\l` or `\p` will fit [parser/formattext.go:37](), [CHANGELOG.md:61-63]().

#### Implementation Mapping: Text Validation
The following diagram shows how the system validates that text fits within the UI boundaries.

```mermaid
graph LR
    subgraph "System: Text Validation"
        direction TB
        V1["ValidateLineWidths()"]
        V2["splitOnLineBreakEscapes()"]
        V3["computeLinePixelWidth()"]
        V4["LineTooLongError"]
    end

    subgraph "Code Identifier"
        V1 --- f1["parser/formattext.go:119"]
        V2 --- f2["parser/formattext.go:181"]
        V3 --- f3["parser/formattext.go:230"]
        V4 --- f4["parser/formattext.go:94"]
    end

    V1 --> V2
    V2 --> V3
    V3 --> V1
    V1 -- "returns list of" --> V4
```
Sources: [parser/formattext.go:94-103](), [parser/formattext.go:119-158](), [parser/formattext.go:181-228]()

---

### Configuration Dependency

The `format()` operator relies heavily on `font_config.json`. This file must be present at compile time (specified via `-fc`) and contains:
*   **Widths**: A map of every character to its pixel width [parser/formattext.go:36]().
*   **MaxLineLength**: Default pixel limit for the font [parser/formattext.go:38]().
*   **NumLines**: Default number of lines before a scroll/page break [parser/formattext.go:39]().
*   **CursorOverlapWidth**: Pixels reserved for the "next page" prompt [parser/formattext.go:37]().

If `numLines` is omitted in the config, the compiler defaults to `2` and issues a warning [CHANGELOG.md:37-38]().

Sources: [parser/formattext.go:28-40](), [CHANGELOG.md:80-81](), [README.md:66-67]()

---

# Page: Font Configuration and Width Calculation Internals

# Font Configuration and Width Calculation Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [font_config.json](font_config.json)
- [parser/formattext.go](parser/formattext.go)
- [parser/formattext_test.go](parser/formattext_test.go)

</details>



This page provides a technical deep-dive into the `parser` package's logic for calculating pixel widths of text strings. This system is critical for the `format()` operator and the line-length validation linting, ensuring that Poryscript can accurately predict how text will render on the Game Boy Advance.

## Width Calculation Core Functions

The calculation of text width is handled by several specialized functions within `parser/formattext.go`. These functions account for variable-width glyphs, control codes (e.g., `{PLAYER}`), and manual escape sequences.

### getRunePixelWidth
This function determines the width of a single UTF-8 character (rune) for a specific font.
- It first attempts to look up the character in the font's `widths` map [parser/formattext.go:253-255]().
- If the character is not found, it applies a **fallback mechanism**: if the character is within the basic ASCII range (space to `~`), it defaults to a width of 6 pixels [parser/formattext.go:257-259]().
- Otherwise, it returns 0 [parser/formattext.go:261-261]().

### getControlCodePixelWidth
Control codes are strings enclosed in curly braces, such as `{COLOR RED}` or `{PLAYER}`.
- If the entire control code (including braces) exists in the font's `widths` table, that value is used [parser/formattext.go:268-270]().
- This is particularly important for placeholders like `{PLAYER}`, which are assigned a fixed "worst-case" width in `font_config.json` (e.g., 42 pixels) [font_config.json:163-163]().
- If the code is not in the table, it is treated as a zero-width non-rendering command [parser/formattext.go:272-272]().

### computeLinePixelWidth
This is the high-level aggregator that calculates the total width of a string segment.
- It iterates through the string, identifying control codes and standard characters [parser/formattext.go:235-245]().
- It accumulates widths by calling `getControlCodePixelWidth` for braced content and `getRunePixelWidth` for everything else [parser/formattext.go:240-244]().

**Data Flow for Width Calculation**
```mermaid
graph TD
    subgraph "Width Calculation Logic"
        A["computeLinePixelWidth(text, fontID)"] --> B{"Is '{'?"}
        B -- "Yes" --> C["getControlCodePixelWidth"]
        B -- "No" --> D["getRunePixelWidth"]
        C --> E["FontConfig.Fonts[fontID].Widths"]
        D --> E
        D --> F["Fallback: 6px (ASCII)"]
    end
    
    Sources["Sources: [parser/formattext.go:230-273]()"]
```

Sources: [parser/formattext.go:230-273](), [font_config.json:163-163]()

## Word Tokenization and Look-ahead

To perform word-wrapping, the engine must identify "words" and predict if they fit on the current line.

### getNextWord Tokenizer
The `getNextWord` function serves as a specialized tokenizer for the formatting engine. It identifies the next chunk of text that should be treated as a single unit during wrapping [parser/formattext.go:503-503]().
- It skips leading whitespace [parser/formattext.go:508-511]().
- It treats control codes (e.g., `{COLOR BLUE}`) as part of the following word so they don't get separated by a line break [parser/formattext.go:513-524]().
- It stops at spaces or manual line-break escapes (`\n`, `\l`, `\p`) [parser/formattext.go:526-531]().

### getWordPixelWidth
This calculates the width of the token returned by `getNextWord`. Crucially, it handles the logic of "attaching" a word to the current line [parser/formattext.go:486-486]().

### cursorOverlapWidth Look-ahead
In some games (notably FireRed/LeafGreen), the game engine renders a blinking cursor at the end of a line if it is followed by a `\l` (scroll) or `\p` (page) break.
- The `FontConfig` defines `cursorOverlapWidth` for each font [parser/formattext.go:37-37]().
- When `FormatText` or `ValidateLineWidths` processes a segment, it checks the `trailingEscape` character [parser/formattext.go:138-140]().
- If the escape is `l` or `p`, the effective `maxWidth` for that line is reduced by the `cursorOverlapWidth` [parser/formattext.go:124-124]().

**Tokenizer to Code Entity Mapping**
```mermaid
graph TD
    subgraph "parser/formattext.go"
        A["FormatText()"] --> B["getNextWord()"]
        B --> C["getWordPixelWidth()"]
        C --> D["computeLinePixelWidth()"]
        A --> E["splitOnLineBreakEscapes()"]
    end

    subgraph "font_config.json"
        F["cursorOverlapWidth"]
        G["widths"]
    end

    D -- "Look up" --> G
    A -- "Adjust MaxWidth" --> F
    
    Sources["Sources: [parser/formattext.go:119-140](), [parser/formattext.go:503-531]()"]
```

Sources: [parser/formattext.go:37-37](), [parser/formattext.go:119-140](), [parser/formattext.go:503-531]()

## Implementation Details: ValidateLineWidths

The `ValidateLineWidths` function is used for linting strings that are *not* processed by the `format()` operator (or to verify the output of it). Unlike `FormatText`, which collapses multiple spaces into one, `ValidateLineWidths` counts every space because the text is rendered as-is in the final assembly [parser/formattext.go:116-118]().

### Segment Splitting Logic
Validation occurs in two stages:
1. **Logical Lines**: The text is split by real newline characters (`\n`), which are typically inserted by the lexer for `AUTOSTRING` types [parser/formattext.go:126-129]().
2. **Sub-segments**: Within each logical line, the text is further split by manual escape sequences (`\n`, `\l`, `\p`) using `splitOnLineBreakEscapes` [parser/formattext.go:135-135](). This function is "braces-aware," meaning it ignores backslashes found inside control codes like `{COLOR BLUE}` [parser/formattext.go:183-217]().

| Feature | `FormatText` | `ValidateLineWidths` |
| :--- | :--- | :--- |
| **Space Handling** | Collapses multiple spaces [parser/formattext.go:116-117]() | Counts every space [parser/formattext.go:117-118]() |
| **Max Width** | Dynamic based on word-wrap [parser/formattext.go:343-345]() | Fixed per sub-segment [parser/formattext.go:137-140]() |
| **Cursor Awareness** | Yes [parser/formattext.go:351-353]() | Yes [parser/formattext.go:138-140]() |

Sources: [parser/formattext.go:116-158](), [parser/formattext.go:181-228]()

## Configuration Data Flow

The `FontConfig` struct is populated from `font_config.json`. This file defines the metrics used by the functions described above.

- **Default Font**: Specified by `defaultFontId` [parser/formattext.go:29-29]().
- **Font Metrics**: Each font entry in the `Fonts` map contains `maxLineLength`, `numLines`, and `cursorOverlapWidth` [parser/formattext.go:35-40]().
- **Text Replacements**: A pipeline of regex or literal substitutions applied via `ApplyTextReplacements` before any width calculation occurs [parser/formattext.go:82-91]().

**Configuration Loading and Usage**
```mermaid
graph LR
    JSON[("font_config.json")] -- "json.Unmarshal" --> FC["FontConfig struct"]
    FC -- "compileReplacements()" --> CFC["Compiled Regex/Literals"]
    
    CFC -- "ApplyTextReplacements()" --> Input["Raw String"]
    Input -- "computeLinePixelWidth()" --> Output["Final Pixel Width"]

    Sources["Sources: [parser/formattext.go:43-91]()"]
```

Sources: [parser/formattext.go:28-40](), [parser/formattext.go:43-78](), [font_config.json:1-10]()

---

# Page: Refactor Package (LSP / IDE Tooling)

# Refactor Package (LSP / IDE Tooling)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refactor/refactor.go](refactor/refactor.go)
- [refactor/refactor_test.go](refactor/refactor_test.go)

</details>



The `refactor` package provides the logic necessary for modern IDE integrations and Language Server Protocol (LSP) features. It specializes in the spatial analysis of source code and the structural transformation of Poryscript strings. While the core compiler focuses on lowering code to assembly, this package enables features like "Convert String Style" code actions and precise token-to-cursor mapping.

### System Overview

The package bridges the gap between raw source text and the tokenized representation used by the compiler. It provides utilities to detect how a user has formatted a string and allows for lossless conversion between the three supported Poryscript string styles.

#### Natural Language to Code Entity Mapping

The following diagram illustrates how conceptual IDE actions map to specific entities within the `refactor` package.

**IDE Integration Mapping**
```mermaid
graph TD
    subgraph "IDE / LSP Layer"
        "CursorPosition"["Cursor Position (Line/Char)"]
        "CodeAction"["Code Action: Change String Style"]
    end

    subgraph "refactor package"
        "FindToken"["FindStringTokenAtPosition()"]
        "ExtractText"["ExtractTokenSourceText()"]
        "DetectStyle"["DetectStringStyle()"]
        "Convert"["ConvertString()"]
        "Segments"["segment IR (text + breakType)"]
    end

    "CursorPosition" --> "FindToken"
    "FindToken" --> "ExtractText"
    "ExtractText" --> "DetectStyle"
    "CodeAction" --> "Convert"
    "Convert" --> "Segments"
```
Sources: [refactor/refactor.go:10-86](), [refactor/token_query.go:13-40]()

---

### String Style Conversion

Poryscript supports three distinct styles for defining text data. The `refactor` package defines these in the `StringStyle` enum:

| Style | Description | Code Symbol |
| :--- | :--- | :--- |
| **Auto** | Multi-line string where `\n`, `\l`, and `\p` are derived from source newlines. | `StyleAuto` |
| **Concatenated** | Multiple adjacent quoted strings with explicit break codes. | `StyleConcatenated` |
| **Single Line** | A single quoted string with explicit inline break codes. | `StyleSingleLine` |

The conversion process uses an intermediate representation called `segment`, which pairs a string of text with a `breakType` (`breakNewline`, `breakScroll`, or `breakPage`).

For details on the conversion logic and segment emitters, see [String Style Conversion](#6.1).

Sources: [refactor/refactor.go:10-35]()

---

### Token Spatial Queries

To support IDE features like hovering or code actions, the package provides utilities to map 0-based line and character coordinates back to specific tokens in the source file.

#### Spatial Logic Flow

The following diagram shows how the package resolves a cursor position to a refactorable string.

**Token Resolution Flow**
```mermaid
graph LR
    "Position"["Line/Char Position"] --> "Find"["FindStringTokenAtPosition()"]
    "Find" --> "Filter"{"Is String or Format?"}
    "Filter" -- "Yes" --> "Extract"["ExtractTokenSourceText()"]
    "Extract" --> "Indent"["ComputeConversionIndent()"]
    "Indent" --> "Result"["Source Text + Indentation"]
```
Sources: [refactor/token_query.go:13-80]()

#### Key Utilities
*   **`FindStringTokenAtPosition`**: Iterates through a slice of tokens to find which one encompasses a specific line and character offset [refactor/token_query.go:13-31]().
*   **`ExtractTokenSourceText`**: Reconstructs the raw source text for a token, which is essential for multi-line "Auto" strings where the token value differs from the literal source [refactor/token_query.go:40-62]().
*   **`ComputeConversionIndent`**: Analyzes the start of a line to determine the appropriate whitespace for indented continuation lines during refactoring [refactor/token_query.go:80-92]().
*   **`IsFormatStringToken`**: Identifies if a token represents a string within a `format()` operator, which requires special handling during conversion [refactor/token_query.go:104-114]().

For details on coordinate mapping and source extraction, see [Token Spatial Queries](#6.2).

Sources: [refactor/token_query.go:1-114]()

---

### Child Pages
*   [String Style Conversion](#6.1) — Details the segment intermediate representation and the logic for parsing and emitting different string formats.
*   [Token Spatial Queries](#6.2) — Covers the utilities for mapping IDE cursor positions to source tokens and calculating indentation.

---

# Page: String Style Conversion

# String Style Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refactor/refactor.go](refactor/refactor.go)
- [refactor/refactor_test.go](refactor/refactor_test.go)

</details>



The `refactor` package provides tools for detecting and converting between the three source-level string formats supported by Poryscript. This functionality is primarily used by IDE integrations and LSP (Language Server Protocol) features to allow developers to toggle between different text representations without altering the compiled output.

## String Styles

Poryscript supports three distinct styles for defining strings in `.pory` files:

| Style | Name | Description |
| :--- | :--- | :--- |
| `StyleAuto` | **Auto-String** | A multi-line string where line-break codes (`\n`, `\l`, `\p`) are automatically derived from source newlines and blank lines [refactor/refactor.go:14-16](). |
| `StyleConcatenated` | **Concatenated** | Multiple adjacent quoted strings, where each line contains explicit break codes [refactor/refactor.go:17-19](). |
| `StyleSingleLine` | **Single-Line** | A single quoted string with all break codes written explicitly inline [refactor/refactor.go:20-22](). |

### Intermediate Representation: The `segment`

To facilitate conversion, the package uses an intermediate representation called a `segment`. A `segment` consists of a text body and an associated `breakType` that follows it [refactor/refactor.go:32-35]().

```mermaid
classDiagram
    class StringStyle {
        <<enumeration>>
        StyleAuto
        StyleConcatenated
        StyleSingleLine
    }
    class breakType {
        <<enumeration>>
        breakNewline
        breakScroll
        breakPage
    }
    class segment {
        +string text
        +breakType brk
    }
    segment --> breakType
```
**Sources:** [refactor/refactor.go:11-35]()

---

## Data Flow: Conversion Pipeline

The conversion process follows a three-step pipeline: detection, parsing to segments, and emitting the target style.

```mermaid
graph TD
    subgraph "Input Space"
    A["Raw Source Text"]
    end

    subgraph "Logic Space"
    B["DetectStringStyle()"]
    C["parseToSegments()"]
    D["parseAutoString()"]
    E["parseManualString()"]
    F["splitOnBreakCodes()"]
    end

    subgraph "Intermediate Representation"
    G["[]segment"]
    end

    subgraph "Output Space"
    H["emitFromSegments()"]
    I["emitAutoString()"]
    J["emitConcatenatedString()"]
    K["emitSingleLineString()"]
    end

    A --> B
    B --> C
    C -->|StyleAuto| D
    C -->|StyleManual/Concat| E
    E --> F
    D --> G
    F --> G
    G --> H
    H -->|Target Style| I
    H -->|Target Style| J
    H -->|Target Style| K
```
**Sources:** [refactor/refactor.go:60-86](), [refactor/refactor.go:115-124]()

### 1. Detection
`DetectStringStyle` examines the raw source text. If it contains multiple quoted parts, it is `StyleConcatenated`. If it is a single part containing literal newlines, it is `StyleAuto`. Otherwise, it is `StyleSingleLine` [refactor/refactor.go:60-69]().

### 2. Parsing to Segments
The parser logic differs based on whether the source uses automatic or manual break codes:

*   **`parseAutoString`**: This mimics the lexer's behavior. It splits the string by literal newlines, strips leading whitespace from continuation lines, and determines the break code for the previous line based on whether the current line is blank (indicating a paragraph break `\p`) or whether it is the second line of a block (indicating a newline `\n` vs. a scroll `\l`) [refactor/refactor.go:128-210]().
*   **`parseManualString`**: This joins all quoted segments into one body and calls `splitOnBreakCodes` [refactor/refactor.go:212-224]().
*   **`splitOnBreakCodes`**: This iterates through the text, looking for the escape sequences `\n`, `\l`, and `\p`. When found, it slices the preceding text into a new `segment` and assigns the corresponding `breakType` [refactor/refactor.go:227-257]().

### 3. Emission
The final stage converts the `[]segment` slice back into a string using one of three emitters:

*   **`emitAutoString`**: Converts `breakNewline` and `breakScroll` into literal newlines. `breakPage` is converted into two literal newlines (a blank line) to represent a paragraph break [refactor/refactor.go:285-312]().
*   **`emitConcatenatedString`**: Wraps each segment text in quotes, appends the explicit break code (e.g., `\n`), and places each on a new line prefixed by the requested `indent` [refactor/refactor.go:315-330]().
*   **`emitSingleLineString`**: Joins all segments into a single line, appending the explicit break codes between them [refactor/refactor.go:333-344]().

**Sources:** [refactor/refactor.go:128-344]()

---

## Implementation Details

### Handling Escapes
The `splitOnBreakCodes` function is careful to only split on valid break codes. It ignores other escape sequences (like `\v` or `{PLAYER}`) by checking if the character following the backslash is `n`, `l`, or `p` [refactor/refactor.go:237-248](). If it is not a break code, the backslash and character are preserved as-is in the segment text [refactor/refactor.go:254-257]().

### Indentation Logic
When converting to `StyleAuto` or `StyleConcatenated`, the `indent` parameter is crucial for maintaining code alignment. 
*   In `StyleAuto`, the indentation is applied to every line after the first one [refactor/refactor.go:300-305]().
*   In `StyleConcatenated`, the indentation is applied to every quoted segment after the first one [refactor/refactor.go:323-326]().

### Segment Rules for Auto-Strings
The `parseAutoString` function applies specific heuristics to match the Poryscript Lexer's behavior:
1.  **First Line**: Leading whitespace is preserved [refactor/refactor.go:150-152]().
2.  **Continuation Lines**: Leading whitespace is stripped [refactor/refactor.go:155-157]().
3.  **Trailing Newlines**: Blank lines at the end of the string (often caused by the closing quote being on its own line) are discarded [refactor/refactor.go:161-163]().

**Sources:** [refactor/refactor.go:148-163](), [refactor/refactor.go:227-257](), [refactor/refactor.go:285-330]()

---

# Page: Token Spatial Queries

# Token Spatial Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refactor/refactor.go](refactor/refactor.go)
- [refactor/refactor_test.go](refactor/refactor_test.go)
- [token/token.go](token/token.go)

</details>



Token spatial queries provide the infrastructure necessary for IDE integrations and language server protocol (LSP) features. These utilities map 0-based coordinate systems (lines and characters) to discrete lexer tokens and facilitate the extraction and transformation of source text based on token boundaries.

## Token Mapping and Selection

The primary entry point for spatial queries is `FindStringTokenAtPosition`, which allows a consumer to determine if a specific cursor position resides within a string-like token.

### FindStringTokenAtPosition
This function iterates through a slice of tokens to find a `token.STRING` or `token.AUTOSTRING` that encapsulates the provided line and character coordinates [refactor/refactor.go:344-361]().

*   **Logic**: It performs a range check using the token's `LineNumber`, `EndLineNumber`, `StartCharIndex`, and `EndCharIndex` [token/token.go:17-25]().
*   **Coordinate System**: It uses 0-based indexing for both lines and characters, matching the standard used by most modern editors and the LSP specification.

### IsFormatStringToken
A specialized query used to determine if a token is a string literal being passed as the primary argument to a `format()` operator [refactor/refactor.go:363-380](). This is critical for IDEs to provide specialized formatting previews or linting only where the Poryscript text formatter is active.

```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        "CursorPos"["Cursor Position (Line 5, Col 10)"]
    end

    subgraph "Code Entity Space (poryscript/token)"
        "TokenList"["[]token.Token"]
        "TargetToken"["token.Token {Type: AUTOSTRING}"]
    end

    "CursorPos" -->|"Input to"| "FindStringTokenAtPosition"["refactor.FindStringTokenAtPosition()"]
    "TokenList" -->|"Scanned by"| "FindStringTokenAtPosition"
    "FindStringTokenAtPosition" -->|"Matches"| "TargetToken"
```
Sources: [refactor/refactor.go:344-361](), [token/token.go:17-30]()

## Source Text Extraction

Extracting text for refactoring requires handling multi-line tokens, especially `AUTOSTRING` types which may span dozens of lines.

### ExtractTokenSourceText
This utility extracts the raw source text associated with a token from the original source buffer [refactor/refactor.go:382-410](). 

1.  **Single-line Extraction**: If the token starts and ends on the same line, it performs a simple slice of that line's string [refactor/refactor.go:391-393]().
2.  **Multi-line Extraction**: For tokens spanning multiple lines (like `AUTOSTRING`), it joins the full lines between the start and end, while carefully slicing the first and last lines to respect the `StartCharIndex` and `EndCharIndex` [refactor/refactor.go:395-409]().

### ComputeConversionIndent
When converting between string styles (e.g., `StyleSingleLine` to `StyleConcatenated`), the tool must maintain the user's indentation levels. `ComputeConversionIndent` calculates the leading whitespace of the line where a token begins [refactor/refactor.go:412-422](). This ensures that generated continuation lines in `StyleConcatenated` or `StyleAuto` align with the existing code structure.

Sources: [refactor/refactor.go:382-422](), [token/token.go:17-25]()

## Multi-Line Position Tracking

Poryscript's lexer tracks complex spatial data for tokens that represent logical units composed of multiple physical lines.

| Field | Description |
| :--- | :--- |
| `LineNumber` | The 0-based index of the line where the token begins. |
| `EndLineNumber` | The 0-based index of the line where the token ends. |
| `OriginalLines` | A slice of `SourceLinePosition` used for `AUTOSTRING` and multi-segment tokens. |

### SourceLinePosition Structure
The `SourceLinePosition` struct allows the compiler to map indices within a processed string literal back to specific UTF-8 character offsets in the original source file [token/token.go:8-14]().

```mermaid
classDiagram
    class Token {
        +Type Type
        +string Literal
        +int LineNumber
        +int StartCharIndex
        +int EndLineNumber
        +int EndCharIndex
        +SourceLinePosition[] OriginalLines
    }
    class SourceLinePosition {
        +int Line
        +int StartChar
        +int StartUtf8Char
        +int EndChar
        +int EndUtf8Char
    }
    Token "1" *-- "many" SourceLinePosition : tracks
```
Sources: [token/token.go:8-30]()

## Implementation Data Flow

The following diagram illustrates how spatial queries facilitate the "Convert String Style" refactoring action in an IDE.

```mermaid
sequenceDiagram
    participant IDE as IDE/LSP Client
    participant RF as refactor.FindStringTokenAtPosition
    participant EXT as refactor.ExtractTokenSourceText
    participant CNV as refactor.ConvertString

    IDE->>RF: Request Action at (Line, Col)
    RF-->>IDE: Return token.Token (AUTOSTRING)
    IDE->>EXT: Request Source for Token
    EXT-->>IDE: Return raw text: "Hello\n  World"
    IDE->>CNV: Convert to StyleConcatenated
    CNV-->>IDE: Return "\"Hello\\n\"\n\"  World\""
```
Sources: [refactor/refactor.go:74-86](), [refactor/refactor.go:344-361](), [refactor/refactor.go:382-410]()

---

# Page: Development and CI/CD

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/go-dev.yml](.github/workflows/go-dev.yml)
- [Makefile](Makefile)
- [go.mod](go.mod)
- [install.sh](install.sh)

</details>



This section provides a high-level overview of the development lifecycle for `poryscript`, including the local build environment, testing strategies, and the automated pipelines that handle cross-platform distribution.

## Build System

The `poryscript` build system is designed to integrate seamlessly into Pokémon decompilation projects (such as `pokeemerald`) while maintaining a simple standalone interface for developers. It uses a `Makefile` to orchestrate the Go compiler.

The build process identifies core logic within specific sub-packages: `ast`, `emitter`, `lexer`, and `parser` [Makefile:13-13](). The `Makefile` logic automatically filters out test files (`*_test.go`) from the production build to ensure a lean binary [Makefile:15-15](). It also handles cross-platform naming conventions, appending `.exe` when building on Windows [Makefile:8-10]().

For details, see [Build System](#7.1).

### Development Environment Map
The following diagram illustrates how the build system transforms source files into the final executable.

**Build Artifact Generation**
```mermaid
graph TD
    subgraph "Source Files"
        "main.go"["main.go"]
        "pkg_src"["*.go (in ast, emitter, lexer, parser)"]
        "pkg_tests"["*_test.go (excluded)"]
    end

    subgraph "Build Orchestration"
        "Makefile"["Makefile (target: all)"]
        "GoCompiler"["go build"]
    end

    subgraph "Output"
        "Binary"["poryscript / poryscript.exe"]
    end

    "main.go" --> "Makefile"
    "pkg_src" --> "Makefile"
    "Makefile" -- "filters out pkg_tests" --> "GoCompiler"
    "GoCompiler" --> "Binary"
```
**Sources:** [Makefile:7-25](), [go.mod:1-4]()

## CI/CD and Release Pipeline

`poryscript` utilizes GitHub Actions to maintain high code quality and automate the distribution of releases across Linux, macOS, and Windows.

### Automated Testing and Quality
Every push and pull request to the `master` branch triggers a comprehensive suite of tests [ .github/workflows/go-dev.yml:2-10](). The Linux runner specifically executes tests with the `-race` flag to detect concurrency issues and generates a `coverage.txt` report for Codecov [ .github/workflows/go-dev.yml:34-35]().

### Release Bundling
When a new Git tag is pushed, the CI/CD pipeline transitions into a release mode [ .github/workflows/go-dev.yml:38-38](). It compiles the binary for all three major operating systems and bundles them with essential configuration files (`font_config.json`, `command_config.json`) and documentation [ .github/workflows/go-dev.yml:40-45]().

### Deployment
For local installation into a decompilation project, an `install.sh` script is provided. It automates the creation of the `tools/poryscript` directory and ensures both the binary and the required JSON configurations are placed correctly for the compiler to function [install.sh:3-14]().

For details, see [CI/CD and Release Pipeline](#7.2).

### Release Pipeline Flow
This diagram maps the GitHub Action jobs to the resulting release assets.

**Workflow to Artifact Mapping**
```mermaid
graph LR
    subgraph "GitHub Actions (go-dev.yml)"
        "JobLinux"["build-linux"]
        "JobMac"["build-mac"]
        "JobWin"["build-windows"]
    end

    subgraph "Release Bundles"
        "AssetLinux"["poryscript-linux.zip"]
        "AssetMac"["poryscript-mac.zip"]
        "AssetWin"["poryscript-windows.zip"]
    end

    subgraph "Required Configs"
        "FC"["font_config.json"]
        "CC"["command_config.json"]
    end

    "JobLinux" -- "tags/*" --> "AssetLinux"
    "JobMac" -- "tags/*" --> "AssetMac"
    "JobWin" -- "tags/*" --> "AssetWin"
    "FC" -. "Included in all" .-> "Release Bundles"
    "CC" -. "Included in all" .-> "Release Bundles"
```
**Sources:** [.github/workflows/go-dev.yml:12-145](), [install.sh:1-18]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [go.mod](go.mod)

</details>



The `poryscript` build system is managed via a standard `Makefile` designed for compatibility with Pokémon GBA decompilation projects (such as `pokeemerald`, `pokefirered`, and `pokeruby`). It leverages the Go toolchain to compile the source code into a single executable while handling cross-platform naming conventions and filtering out development-only files.

## Build Configuration and Targets

The build process is centered around a few key variables and two primary targets: `all` and `clean`.

### Executable Naming
The build system automatically detects the host operating system to determine the correct binary extension. If the environment variable `$(OS)` is set to `Windows_NT`, the build system appends the `.exe` suffix to the output binary name.

| Platform | Binary Name |
| :--- | :--- |
| Linux / macOS | `poryscript` |
| Windows | `poryscript.exe` |

Sources: [Makefile:7-10]()

### Makefile Targets
The `Makefile` enforces a contract suitable for use as a subproject within larger decompilation repositories.

*   **`all`**: The default target. It triggers the compilation of the `$(TARGET)` binary if any source files have changed. [Makefile:20-20]()
*   **`clean`**: Removes the compiled binary and executes `go clean` to remove any temporary build artifacts or cached objects. [Makefile:22-24]()

## Source Management and Package Discovery

The build system explicitly manages the Go packages that constitute the `poryscript` compiler. This ensures that changes in any of the core logic directories trigger a rebuild.

### The PACKAGES Variable
The `PACKAGES` variable defines the internal directories that contain the compiler's logic. Adding a new directory to this list automatically includes its `.go` files in the build's dependency tracking.
*   `ast`: Abstract Syntax Tree definitions.
*   `emitter`: Logic for lowering AST to assembly.
*   `lexer`: Tokenization logic.
*   `parser`: Recursive descent parsing logic.

Sources: [Makefile:13-13]()

### Test File Exclusion
To ensure the production binary is lean and only contains functional code, the `Makefile` uses a filter to exclude Go test files. Files ending in `_test.go` (the standard Go convention for unit tests) are omitted from the `SOURCES` variable used for the build command.

Sources: [Makefile:14-15]()

## Build Logic Diagram

The following diagram illustrates how the `Makefile` variables resolve into the final `go build` command.

### Build Dependency Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Source Code Files"]
        N2["Build Target"]
        N3["OS Detection"]
    end

    subgraph "Code Entity Space"
        E1["PACKAGES := ast emitter lexer parser"]
        E2["GOFILES := main.go + wildcard(package/*.go)"]
        E3["SOURCES := filter-out %_test.go, GOFILES"]
        E4["TARGET := poryscript or poryscript.exe"]
        E5["go build -o TARGET"]
    end

    N1 --> E1
    E1 --> E2
    E2 --> E3
    N3 --> E4
    E3 --> E5
    E4 --> E5
    E5 --> N2
```
Sources: [Makefile:7-18]()

## Implementation Details

The build system relies on the following logic within the `Makefile`:

| Logic Component | Implementation | Description |
| :--- | :--- | :--- |
| **Module Definition** | `module github.com/huderlem/poryscript` | Defined in `go.mod` to establish the project namespace. [go.mod:1-1]() |
| **Go Version** | `go 1.13` | Minimum required Go version for compilation. [go.mod:3-3]() |
| **Source Gathering** | `$(wildcard $(package)/*.go)` | Dynamically finds all Go source files within the defined packages. [Makefile:14-14]() |
| **Exclusion Filter** | `$(filter-out %_test.go,$(GOFILES))` | Removes test suites from the dependency list to prevent unnecessary recompilation or inclusion. [Makefile:15-15]() |
| **Compiler Invocation** | `go build -o $@` | Invokes the Go compiler to produce the output binary defined by the `TARGET` variable. [Makefile:18-18]() |

### Data Flow: Source to Binary
The diagram below maps the file system structure to the build variables.

```mermaid
graph LR
    subgraph "Filesystem"
        F1["main.go"]
        F2["lexer/lexer.go"]
        F3["lexer/lexer_test.go"]
        F4["parser/parser.go"]
    end

    subgraph "Makefile Processing"
        V1["GOFILES"]
        V2["SOURCES"]
    end

    F1 --> V1
    F2 --> V1
    F3 --> V1
    F4 --> V1

    V1 -- "filter-out %_test.go" --> V2
    V2 -- "go build" --> BIN["poryscript (Executable)"]

    style F3 stroke-dasharray: 5 5
```
Sources: [Makefile:13-18]()

---

# Page: CI/CD and Release Pipeline

# CI/CD and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/go-dev.yml](.github/workflows/go-dev.yml)
- [.gitignore](.gitignore)
- [install.sh](install.sh)

</details>



The Poryscript project utilizes GitHub Actions to automate the building, testing, and distribution of the compiler across multiple operating systems. The pipeline ensures code quality through automated testing and code coverage reporting, while providing a streamlined release process that bundles the executable with necessary configuration files.

## GitHub Actions Workflow Structure

The primary CI/CD logic is defined in `.github/workflows/go-dev.yml` [[.github/workflows/go-dev.yml:1-1]](). The workflow is triggered by:
*   Pushes to the `master` branch [[.github/workflows/go-dev.yml:3-5]]().
*   Pull requests targeting the `master` branch [[.github/workflows/go-dev.yml:8-10]]().
*   Creation of any tag [[.github/workflows/go-dev.yml:6-7]]().

The workflow consists of three parallel jobs targeting different operating systems: `build-linux` (Ubuntu), `build-mac` (macOS), and `build-windows` (Windows) [[.github/workflows/go-dev.yml:13-105]]().

### CI/CD Pipeline Flow
The following diagram illustrates the flow from code commit to release artifact generation.

**Diagram: Pipeline Execution Flow**
```mermaid
graph TD
    subgraph "Trigger [github/workflows/go-dev.yml]"
        "Push/PR"["Push / Pull Request"]
        "Tag"["Tag Created '*'"]
    end

    subgraph "CI_Jobs [Parallel]"
        "Ubuntu"["build-linux (ubuntu-latest)"]
        "MacOS"["build-mac (macos-latest)"]
        "Windows"["build-windows (windows-latest)"]
    end

    subgraph "Steps [Linux Example]"
        "Setup"["Set up Go 1.19"]
        "Deps"["go get ./..."]
        "Build"["go build -v ."]
        "Test"["go test -race"]
        "Coverage"["Upload to Codecov"]
    end

    subgraph "Release_Phase [if tag]"
        "Prep"["Prep Release Directory"]
        "Zip"["Bundle (Zip)"]
        "Upload"["softprops/action-gh-release"]
    end

    "Push/PR" --> "CI_Jobs"
    "Tag" --> "CI_Jobs"
    "Ubuntu" --> "Setup"
    "Setup" --> "Deps"
    "Deps" --> "Build"
    "Build" --> "Test"
    "Test" --> "Coverage"
    "Coverage" --> "Prep"
    "Prep" --> "Zip"
    "Zip" --> "Upload"
```
**Sources:** [[.github/workflows/go-dev.yml:1-146]]()

## Build and Test Jobs

Every job follows a standardized sequence to ensure the binary is valid and the codebase remains stable.

### Multi-Platform Support
*   **Linux:** Runs on `ubuntu-latest`. It performs the primary testing with race condition detection and coverage reporting [[.github/workflows/go-dev.yml:13-36]]().
*   **macOS:** Runs on `macos-latest` [[.github/workflows/go-dev.yml:61-62]]().
*   **Windows:** Runs on `windows-latest`. This job specifically handles the `.exe` extension required for Windows binaries [[.github/workflows/go-dev.yml:104-129]]().

### Quality Assurance
The Linux job executes advanced testing flags to ensure thread safety and monitor code health:
*   **Race Condition Testing:** Uses `go test -race` to detect potential data races [[.github/workflows/go-dev.yml:34-34]]().
*   **Code Coverage:** Generates a `coverage.txt` file using `-coverprofile` and `-covermode=atomic` [[.github/workflows/go-dev.yml:34-34]]().
*   **Coverage Upload:** Reports the results to Codecov using the `CODECOV_TOKEN` secret [[.github/workflows/go-dev.yml:35-35]]().

**Sources:** [[.github/workflows/go-dev.yml:13-146]]()

## Release Pipeline and Artifact Bundling

When a tag is pushed, the workflow enters the release phase. This phase bundles the compiled binary with the essential configuration files required for the compiler to function correctly in a Pokémon decompilation project.

### Artifact Composition
For each platform, a specific directory is created (e.g., `poryscript-linux`, `poryscript-windows`) containing:
1.  The compiled binary (`poryscript` or `poryscript.exe`) [[.github/workflows/go-dev.yml:41-41]](), [[.github/workflows/go-dev.yml:129-129]]().
2.  `font_config.json`: Required for text formatting and width calculation [[.github/workflows/go-dev.yml:42-42]]().
3.  `command_config.json`: Required for parsing `autovar` commands [[.github/workflows/go-dev.yml:43-43]]().
4.  Documentation: `CHANGELOG.md` and `README.md` [[.github/workflows/go-dev.yml:44-45]]().

### Release Diagram
The following diagram shows how the build artifacts and configuration files are mapped to the final release zip.

**Diagram: Release Artifact Mapping**
```mermaid
graph LR
    subgraph "Build_Outputs"
        "Bin"["poryscript / poryscript.exe"]
    end

    subgraph "Static_Configs"
        "Font"["font_config.json"]
        "Cmd"["command_config.json"]
    end

    subgraph "Docs"
        "CL"["CHANGELOG.md"]
        "RM"["README.md"]
    end

    subgraph "Release_Zip [poryscript-PLATFORM.zip]"
        "Dir"["poryscript-PLATFORM/"]
    end

    "Bin" --> "Dir"
    "Font" --> "Dir"
    "Cmd" --> "Dir"
    "CL" --> "Dir"
    "RM" --> "Dir"
```
**Sources:** [[.github/workflows/go-dev.yml:37-59]](), [[.github/workflows/go-dev.yml:82-102]](), [[.github/workflows/go-dev.yml:125-145]]()

## Local Deployment: install.sh

For developers building from source locally, the `install.sh` script provides a mechanism to deploy the binary and its configuration files into a target Pokémon decompilation project.

### Implementation Details
The script requires a path to the root of a decompilation project as its first argument [[install.sh:3-3]](). It performs the following actions:
1.  Creates a directory at `PATH/tools/poryscript` [[install.sh:4-4]]().
2.  Detects the presence of either `poryscript` (Unix) or `poryscript.exe` (Windows/WSL) [[install.sh:5-9]]().
3.  Copies the binary to the target directory [[install.sh:6-8]]().
4.  Copies the mandatory `font_config.json` and `command_config.json` files to the same directory [[install.sh:13-14]]().

If no executable is found, the script exits with an error message advising the user to build the project first [[install.sh:10-11]]().

**Sources:** [[install.sh:1-18]]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [ast/ast.go](ast/ast.go)
- [command_config.json](command_config.json)
- [emitter/branch.go](emitter/branch.go)
- [emitter/chunk.go](emitter/chunk.go)
- [emitter/emitter.go](emitter/emitter.go)
- [font_config.json](font_config.json)
- [parser/formattext.go](parser/formattext.go)
- [refactor/refactor.go](refactor/refactor.go)
- [refactor/refactor_test.go](refactor/refactor_test.go)
- [token/token.go](token/token.go)

</details>



This glossary defines technical terms, jargon, and domain-specific concepts used throughout the Poryscript codebase. It serves as a reference for onboarding engineers to understand the implementation details and the relationship between Poryscript's high-level constructs and the generated GBA assembly.

## Core Compilation Concepts

### AST (Abstract Syntax Tree)
The intermediate representation of the Poryscript source code after parsing. It is a tree of nodes defined in the `ast` package that represent the logical structure of the script before it is lowered into assembly chunks.
*   **Key Entity:** `Program` struct [ast/ast.go:50-54]() is the root of the tree.
*   **Key Entity:** `Node` [ast/ast.go:9-12]() and `Statement` [ast/ast.go:15-19]() interfaces.

### Chunk
An internal abstraction used by the `emitter` to represent a contiguous block of script commands that ends with a branch or a terminator. Chunks are used to decompose high-level control flow (like `if` or `while`) into assembly labels and `goto` commands.
*   **Key Entity:** `chunk` struct [emitter/chunk.go:13-19]().
*   **Key Function:** `splitChunkForBranch` [emitter/chunk.go:94-111]() handles the creation of new chunks when control flow branches.

### Brancher
An interface used during emission to determine how a `chunk` should exit. Different implementations handle `if` logic, `switch` cases, and `break` statements.
*   **Key Entity:** `brancher` interface [emitter/branch.go:12-15]().
*   **Implementations:** `jump` [emitter/branch.go:24-26](), `breakContext` [emitter/branch.go:44-46](), `leafExpressionBranch` [emitter/branch.go:67-71](), and `switchBranch` [emitter/branch.go:102-107]().

### AutoVar Command
A script command configured in `command_config.json` that implicitly interacts with game variables (like `VAR_RESULT`). The parser uses this configuration to allow these commands to be used directly inside boolean expressions.
*   **Key Configuration:** `autovar_commands` [command_config.json:2-96]().

---

## Language Features & Jargon

### Auto-String
A multi-line string literal where Poryscript automatically determines the appropriate line-break characters (`\n`, `\l`, `\p`) based on newlines and blank lines in the source.
*   **Token Type:** `AUTOSTRING` [token/token.go:41]().
*   **Refactor Logic:** `StyleAuto` [refactor/refactor.go:16]().

### Implicit Text/Movement
Data blocks (text or movement) that are defined inline within a command (e.g., `msgbox("Hello")`) rather than being explicitly declared with a `text` or `movement` statement. The compiler generates unique labels for these.
*   **Implementation:** Handled during parsing and tracked in the `Program` struct [ast/ast.go:52]().

### Poryswitch
A compile-time conditional directive that allows including or excluding code blocks based on switches passed via the `-s` CLI flag.
*   **Token Type:** `PORYSWITCH` [token/token.go:94]().

### Scope Modifier
Keywords (`global` or `local`) applied to top-level statements to control whether the generated assembly labels use the `::` (global) or `:` (local) operator.
*   **Implementation:** `Scope` field in `ScriptStatement` [ast/ast.go:70]() and `TextStatement` [ast/ast.go:171]().

---

## System Architecture Diagrams

### From Source to Assembly Chunks
The following diagram illustrates how the `Emitter` processes an `ast.ScriptStatement` by breaking it into `chunk` entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Source["Poryscript Source"]
    end

    subgraph "Code Entity Space: emitter package"
        E["Emitter.Emit()"]
        ESS["emitScriptStatement()"]
        C0["chunk (ID 0: Entry)"]
        C1["chunk (ID 1: Branch)"]
        BB["brancher interface"]
        
        E -->|Calls| ESS
        ESS -->|Initializes| C0
        C0 -->|splitChunkForBranch| C1
        C1 -->|Uses| BB
        BB -->|Implementation| JB["jump"]
        BB -->|Implementation| LEB["leafExpressionBranch"]
    end

    Source -.->|Parsed into| ESS
```
**Sources:** [emitter/emitter.go:159-172](), [emitter/chunk.go:94-111](), [emitter/branch.go:12-15]()

### Text Formatting & Width Validation
This diagram shows how the `FontConfig` and `FormatText` logic bridges the gap between raw string tokens and the pixel-perfect constraints of the GBA hardware.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserText["'Hello {PLAYER}...'"]
        Config["font_config.json"]
    end

    subgraph "Code Entity Space: parser package"
        FC["FontConfig struct"]
        LFC["LoadFontConfig()"]
        VWL["ValidateLineWidths()"]
        ATR["ApplyTextReplacements()"]
        CLPW["computeLinePixelWidth()"]
        
        Config -->|Unmarshaled by| LFC
        LFC --> FC
        UserText --> ATR
        ATR --> VWL
        VWL -->|Calculates via| CLPW
        CLPW -->|Lookups| FC
    end
```
**Sources:** [parser/formattext.go:28-40](), [parser/formattext.go:43-59](), [parser/formattext.go:82-91](), [parser/formattext.go:119-158]()

---

## Technical Definitions Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Return ID** | The ID of the chunk that execution should jump to after the current chunk finishes. | [emitter/chunk.go:15]() |
| **Terminator** | The assembly command (`end` or `return`) that stops script execution. | [emitter/chunk.go:87-92]() |
| **Strict Value Comparison** | A comparison mode (using `compare_var_to_value`) that forces a value to be treated as a literal even if it falls in the variable address range. | [ast/ast.go:246](), [emitter/branch.go:169-172]() |
| **Line Marker** | C-style preprocessor directives (`#line`) inserted into output to map assembly errors back to `.pory` files. | [emitter/emitter.go:18](), [token/token.go:6-14]() |
| **Cursor Overlap** | The pixel width of the "scrolling cursor" in a textbox, which reduces the effective available width for text. | [parser/formattext.go:37](), [font_config.json:182]() |

**Sources:** [emitter/chunk.go:13-19](), [emitter/chunk.go:87-92](), [ast/ast.go:245-247](), [emitter/branch.go:167-172](), [parser/formattext.go:35-40]()
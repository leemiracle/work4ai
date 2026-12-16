# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [builder/src/Build.hs](builder/src/Build.hs)
- [builder/src/Deps/Bump.hs](builder/src/Deps/Bump.hs)
- [builder/src/Elm/Details.hs](builder/src/Elm/Details.hs)
- [builder/src/Elm/Outline.hs](builder/src/Elm/Outline.hs)
- [builder/src/Generate.hs](builder/src/Generate.hs)
- [builder/src/Reporting/Exit.hs](builder/src/Reporting/Exit.hs)
- [builder/src/Stuff.hs](builder/src/Stuff.hs)
- [compiler/src/Data/Name.hs](compiler/src/Data/Name.hs)
- [compiler/src/Data/Utf8.hs](compiler/src/Data/Utf8.hs)
- [compiler/src/Elm/Float.hs](compiler/src/Elm/Float.hs)
- [compiler/src/Elm/String.hs](compiler/src/Elm/String.hs)
- [compiler/src/Parse/Variable.hs](compiler/src/Parse/Variable.hs)
- [elm.cabal](elm.cabal)
- [installers/linux/Dockerfile](installers/linux/Dockerfile)
- [terminal/src/Bump.hs](terminal/src/Bump.hs)
- [terminal/src/Develop.hs](terminal/src/Develop.hs)
- [terminal/src/Develop/Generate/Help.hs](terminal/src/Develop/Generate/Help.hs)
- [terminal/src/Develop/Generate/Index.hs](terminal/src/Develop/Generate/Index.hs)
- [terminal/src/Develop/Socket.hs](terminal/src/Develop/Socket.hs)
- [terminal/src/Develop/StaticFiles.hs](terminal/src/Develop/StaticFiles.hs)
- [terminal/src/Develop/StaticFiles/Build.hs](terminal/src/Develop/StaticFiles/Build.hs)
- [terminal/src/Diff.hs](terminal/src/Diff.hs)
- [terminal/src/Install.hs](terminal/src/Install.hs)
- [terminal/src/Make.hs](terminal/src/Make.hs)
- [terminal/src/Publish.hs](terminal/src/Publish.hs)
- [terminal/src/Repl.hs](terminal/src/Repl.hs)

</details>



This document provides a technical overview of the Elm compiler repository, explaining its architecture, core components, and how they interact to transform Elm code into JavaScript for web applications. For detailed information about specific subsystems, refer to their dedicated pages in the wiki.

## Repository Structure

The Elm compiler is organized into several key directories:

```
elm-compiler/
├── builder/src/     # Build system and dependency management
├── compiler/src/    # Core compiler implementation 
├── terminal/src/    # Command-line interface tools
├── reactor/         # Development server implementation
└── installers/      # Platform-specific installation scripts
```

The repository implements a complete compiler pipeline, from parsing Elm source code to generating optimized JavaScript, along with related tools for package management, development, and testing.

Sources: [elm.cabal:42-47](), [.travis.yml:8-11]()

## Core Architecture

The Elm compiler follows a modular architecture that allows for a clear separation of concerns between different stages of compilation and supporting tooling.

```mermaid
graph TD
    subgraph "Elm Compiler Architecture"
        CLI["Command Line Interface"]
        Build["Build System"]
        Parser["Parser & Syntax Analysis"]
        TypeCheck["Type Checker"]
        Optimize["Optimizer"]
        CodeGen["JavaScript Generator"]
        
        CLI --> Build
        Build --> Parser
        Parser --> TypeCheck
        TypeCheck --> Optimize
        Optimize --> CodeGen
        
        PkgMgmt["Package Management"]
        ErrReport["Error Reporting"]
        
        CLI --> PkgMgmt
        PkgMgmt --> Build
        Parser --> ErrReport
        TypeCheck --> ErrReport
    end
```

The diagram above illustrates the major components and their relationships. User interaction begins with the CLI, which invokes the build system that manages the compilation process through various stages.

Sources: [builder/src/Build.hs:1-40](), [elm.cabal:94-198](), [terminal/src/Make.hs:35-67]()

## Compilation Pipeline

The Elm compiler follows a traditional compilation pipeline architecture, transforming source code through multiple representations before producing JavaScript output.

```mermaid
flowchart LR
    src["Elm Source (.elm)"] --> Parse["Parse.Module"]
    Parse --> AST["AST.Source"]
    AST --> Canon["Canonicalize.Module"]
    Canon --> CAN["AST.Canonical"]
    CAN --> Type["Type.Constrain.Module"]
    Type --> Opt["Optimize.Module"]
    Opt --> OPT["AST.Optimized"]
    OPT --> Gen["Generate.JavaScript"]
    Gen --> JS["JavaScript Output"]
    
    SyntaxErr["Syntax Errors"] -.-> Report["Reporting.Error"]
    TypeErr["Type Errors"] -.-> Report
    Report -.-> User["User-friendly Messages"]
```

Each stage transforms the code into increasingly refined representations:
1. **Parsing**: Converts source code into an abstract syntax tree (AST)
2. **Canonicalization**: Resolves imports and qualifies names
3. **Type Checking**: Verifies type correctness
4. **Optimization**: Applies code transformations for performance
5. **Code Generation**: Produces JavaScript output

Sources: [builder/src/Build.hs:702-738](), [elm.cabal:127-198]()

## Build System

The build system is the central coordinator of the Elm compiler, responsible for managing the compilation process and tracking dependencies between modules.

```mermaid
graph TD
    subgraph "Build System Components"
        Build["Build.hs"]
        
        FromPaths["fromPaths()"]
        FromExposed["fromExposed()"]
        FromRepl["fromRepl()"]
        
        Check["checkModule()"]
        Compile["compile()"]
        
        FromPaths --> Check
        FromExposed --> Check
        FromRepl --> Check
        Check --> Compile
    end
    
    subgraph "Artifacts"
        I["Interfaces (.elmi)"]
        O["Objects (.elmo)"]
        D["Details (d.dat)"]
    end
    
    Build --> FromPaths
    Build --> FromExposed
    Build --> FromRepl
    
    Compile --> I
    Compile --> O
    Compile --> D
    
    Make["Make.hs"] --> Build
    Repl["Repl.hs"] --> Build
    Dev["Develop.hs"] --> Build
```

The build system provides several entry points depending on the context:
- `fromPaths`: Compiles specific files (used by `elm make`)
- `fromExposed`: Compiles exposed modules (used for package builds)
- `fromRepl`: Compiles code for the interactive REPL

The system produces three key types of artifacts:
- **Interfaces**: Type information for each module
- **Objects**: Compiled code for each module
- **Details**: Project metadata and dependency information

Sources: [builder/src/Build.hs:137-187](), [builder/src/Build.hs:188-220](), [builder/src/Build.hs:873-886](), [builder/src/Stuff.hs:37-62]()

## Package Management

Elm has a sophisticated package management system that handles installation, dependencies, versioning, and publishing.

```mermaid
graph TD
    subgraph "Package Management System"
        Install["Install.hs"]
        Publish["Publish.hs"]
        Bump["Bump.hs"]
        Diff["Diff.hs"]
        
        Registry["Registry.hs"]
        Solver["Solver.hs"]
        Outline["Outline.hs"]
        Details["Details.hs"]
        
        ElmJson["elm.json"]
        
        Install --> Solver
        Publish --> Registry
        Bump --> Diff
        Diff --> Registry
        
        Solver --> Registry
        Solver --> Outline
        Outline <--> ElmJson
        Outline --> Details
    end
```

Key components of the package management system:
- **Outline**: Parses and validates the elm.json file
- **Solver**: Resolves package dependencies
- **Registry**: Interfaces with the Elm package registry
- **Details**: Loads and caches package information

Sources: [terminal/src/Install.hs:32-64](), [terminal/src/Publish.hs:87-112](), [builder/src/Elm/Outline.hs:48-74](), [builder/src/Elm/Details.hs:65-75]()

## Command Line Interface

The Elm compiler provides several command-line tools for different development tasks:

| Command | Module | Purpose |
|---------|--------|---------|
| `elm make` | Make.hs | Compile Elm code to JavaScript |
| `elm repl` | Repl.hs | Interactive Elm environment |
| `elm reactor` | Develop.hs | Development server |
| `elm install` | Install.hs | Install packages |
| `elm publish` | Publish.hs | Publish packages |
| `elm diff` | Diff.hs | Compare package versions |
| `elm bump` | Bump.hs | Update package version |

Sources: [elm.cabal:54-63](), [terminal/src/Make.hs:35-67](), [terminal/src/Repl.hs:83-115]()

## Error Reporting System

The Elm compiler is known for its helpful error messages. The error reporting system transforms internal error representations into user-friendly messages with context and suggestions.

```mermaid
graph TD
    subgraph "Error Types"
        Syntax["Syntax.Error"]
        Type["Type.Error"]
        Import["Import.Error"]
        Pattern["Pattern.Error"]
    end
    
    subgraph "Reporting System"
        Exit["Exit.hs"]
        Doc["Doc.hs"]
        Code["Render/Code.hs"]
        Report["Report.hs"]
    end
    
    Syntax --> Exit
    Type --> Exit
    Import --> Exit
    Pattern --> Exit
    
    Exit --> Report
    Doc --> Report
    Code --> Report
    
    Report --> Terminal["Terminal Output"]
    Report --> JSON["JSON Output"]
```

The error reporting system handles various error types:
- **Syntax errors**: Problems with Elm syntax
- **Type errors**: Type mismatches and other type-related issues
- **Import errors**: Issues with module imports
- **Pattern errors**: Pattern matching problems

Each error is converted to a user-friendly report with:
- Clear error description
- Relevant code snippets with highlighting
- Helpful suggestions for fixing the issue

Sources: [builder/src/Reporting/Exit.hs:65-82](), [builder/src/Reporting/Exit.hs:124-137](), [elm.cabal:172-188]()

## UTF-8 and Name Handling

The Elm compiler has specialized handling for names and UTF-8 strings, which are fundamental to many parts of the compiler.

```mermaid
graph TD
    subgraph "Name and String Utilities"
        Name["Data.Name"]
        Utf8["Data.Utf8"]
        ElmString["Elm.String"]
        
        Utf8 --> Name
        Utf8 --> ElmString
    end
    
    Name --> Parser["Parse.Variable"]
    Name --> ModuleName["Elm.ModuleName"]
    Utf8 --> Parser
```

The `Data.Name` and `Data.Utf8` modules provide efficient handling of identifiers and strings throughout the compiler:
- Compact UTF-8 representation
- Fast comparison operations
- Special handling for module names, variables, and kernel code

Sources: [compiler/src/Data/Name.hs:65-69](), [compiler/src/Data/Utf8.hs:75-76](), [compiler/src/Parse/Variable.hs:36-67]()

## Installation and Distribution

The Elm compiler is distributed through multiple channels, including npm packages and platform-specific binaries.

```mermaid
graph TD
    subgraph "Build & Distribution"
        Source["Source Code"]
        Travis["Travis CI"]
        Docker["Docker Build"]
        
        Releases["GitHub Releases"]
        NPM["NPM Package"]
        Linux["Linux Binary"]
        Mac["macOS Binary"]
        Windows["Windows Binary"]
        
        Source --> Travis
        Travis --> Docker
        Docker --> Linux
        
        Linux --> Releases
        Releases --> NPM
        Releases --> Mac
        Releases --> Windows
    end
```

The repository includes:
- A Dockerfile for building Linux binaries
- Travis CI configuration for automated builds
- NPM installation scripts for platform detection and binary selection

Sources: [installers/linux/Dockerfile:1-40](), [.travis.yml:1-29]()

## Summary

The Elm compiler repository implements a complete system for compiling Elm code to JavaScript, managing packages, and providing development tools. Its modular architecture separates concerns across different stages of compilation, with a strong focus on providing helpful error messages and a smooth developer experience.

The build system acts as the central coordinator, with various CLI tools providing different user interfaces to the core functionality. Error reporting is a key focus, with extensive systems for generating helpful, context-rich error messages.

For more detailed information on specific subsystems, see the dedicated wiki pages for each component.

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [compiler/src/Data/Name.hs](compiler/src/Data/Name.hs)
- [compiler/src/Data/Utf8.hs](compiler/src/Data/Utf8.hs)
- [compiler/src/Elm/Float.hs](compiler/src/Elm/Float.hs)
- [compiler/src/Elm/String.hs](compiler/src/Elm/String.hs)
- [compiler/src/Parse/Variable.hs](compiler/src/Parse/Variable.hs)
- [elm.cabal](elm.cabal)
- [installers/linux/Dockerfile](installers/linux/Dockerfile)

</details>



This document describes the organization of the Elm compiler codebase, explaining the main directories, key components, and the relationships between them. For information about the high-level architecture and design principles, please refer to [Architectural Overview](#1.2).

## Repository Layout

The Elm compiler repository is organized into four main directories, each responsible for a specific aspect of the Elm system:

```mermaid
graph TD
    root["Elm Compiler Repository"] --> compiler["compiler/"]
    root --> builder["builder/"]
    root --> terminal["terminal/"]
    root --> reactor["reactor/"]
    
    compiler --> compiler_src["src/ - Core compiler functionality"]
    builder --> builder_src["src/ - Build system and package management"]
    terminal --> terminal_src["src/ - CLI interface"]
    terminal --> terminal_impl["impl/ - Implementation details"]
    reactor --> reactor_src["src/ - Development server"]
```

Sources: [elm.cabal:42-46](), [installers/linux/Dockerfile:27-31]()

### Directory Purposes

Each main directory serves a distinct purpose:

| Directory | Purpose |
|-----------|---------|
| `compiler/` | Contains the core compiler pipeline: parsing, type checking, optimization, and JavaScript code generation |
| `builder/` | Provides build system functionality: project building, dependency resolution, and package management |
| `terminal/` | Implements the command-line interface with commands like `elm make`, `elm repl`, etc. |
| `reactor/` | Contains the development server for interactive development |

## Source Organization

Looking at the contents of these directories reveals further structure:

```mermaid
flowchart TD
    compiler_src["compiler/src/"] --> AST["AST/"]
    compiler_src --> Parse["Parse/"]
    compiler_src --> Type["Type/"]
    compiler_src --> Optimize["Optimize/"]
    compiler_src --> Generate["Generate/"]
    compiler_src --> Reporting["Reporting/"]
    compiler_src --> Data["Data/"]
    compiler_src --> Elm["Elm/"]
    compiler_src --> Json["Json/"]
    compiler_src --> Canonicalize["Canonicalize/"]
    
    builder_src["builder/src/"] --> Build["Build.hs"]
    builder_src --> Deps["Deps/"]
    builder_src --> Generate_b["Generate.hs"]
    builder_src --> Reporting_b["Reporting/"]
    builder_src --> File["File.hs"]
    builder_src --> Stuff["Stuff.hs"]
    
    terminal_src["terminal/src/"] --> Terminal["Terminal.hs"]
    terminal_src --> Terminal_sub["Terminal/"]
```

Sources: [elm.cabal:94-198]()

## Core Components and Module Structure

The Elm compiler's functionality is distributed across many modules. Here are the key components and their corresponding module paths:

```mermaid
flowchart LR
    source["Elm Source"] --> Parse_Module["Parse.Module"]
    Parse_Module --> AST_Source["AST.Source"]
    AST_Source --> Type_Constrain["Type.Constrain.Module"]
    Type_Constrain --> Canonicalize_Module["Canonicalize.Module"]
    Canonicalize_Module --> AST_Canonical["AST.Canonical"]
    AST_Canonical --> Optimize_Module["Optimize.Module"]
    Optimize_Module --> AST_Optimized["AST.Optimized"]
    AST_Optimized --> Generate_JS["Generate.JavaScript"]
    Generate_JS --> js["JavaScript Output"]
```

Sources: [elm.cabal:128-171]()

### Command-Line Interface

The `elm` executable provides several commands implemented in different modules:

```mermaid
graph TD
    elm["elm executable"] --> make["elm make\n(Make.hs)"]
    elm --> repl["elm repl\n(Repl.hs)"]
    elm --> install["elm install\n(Install.hs)"]
    elm --> publish["elm publish\n(Publish.hs)"]
    elm --> bump["elm bump\n(Bump.hs)"]
    elm --> diff["elm diff\n(Diff.hs)"]
    elm --> init["elm init\n(Init.hs)"]
    elm --> develop["elm reactor\n(Develop.hs)"]
```

Sources: [elm.cabal:51-62](), [elm.cabal:72-75]()

## Data Structure Modules

The codebase contains several important data structure modules:

### UTF-8 and Name Handling

A core part of the compiler is its handling of UTF-8 strings and names:

```mermaid
graph TD
    Data_Utf8["Data.Utf8"] --> utf8_ops["UTF-8 operations"]
    utf8_ops --> toChars["toChars"]
    utf8_ops --> fromChars["fromChars"]
    utf8_ops --> startsWith["startsWith"]
    utf8_ops --> contains["contains"]
    utf8_ops --> split["split"]
    
    Data_Name["Data.Name"] --> name_ops["Name operations"]
    name_ops --> isKernel["isKernel"]
    name_ops --> hasDot["hasDot"]
    name_ops --> splitDots["splitDots"]
    name_ops --> fromVarIndex["fromVarIndex"]
    
    Data_Utf8 --> Data_Name
```

Sources: [compiler/src/Data/Name.hs:1-40](), [compiler/src/Data/Utf8.hs:1-35]()

## Variable Parsing

The compiler includes specialized modules for parsing different types of variables and names:

```mermaid
graph TD
    Parse_Variable["Parse.Variable"] --> parse_ops["Parsing operations"]
    parse_ops --> lower["lower - Parse lowercase vars"]
    parse_ops --> upper["upper - Parse uppercase vars"]
    parse_ops --> moduleName["moduleName - Parse module names"]
    parse_ops --> foreignUpper["foreignUpper - Parse qualified names"]
```

Sources: [compiler/src/Parse/Variable.hs:1-16]()

## Build Process and Configuration

The repository includes configuration for building and deploying Elm:

### Cabal Configuration

The `elm.cabal` file defines the project structure, dependencies, and executable:

```mermaid
graph TD
    elm_cabal["elm.cabal"] --> metadata["Project metadata"]
    elm_cabal --> executable["Executable definition"]
    elm_cabal --> modules["Module listing"]
    elm_cabal --> dependencies["Dependencies"]
    
    executable --> cli["Command-line interface"]
    modules --> compiler_modules["Compiler modules"]
    modules --> builder_modules["Builder modules"]
    modules --> terminal_modules["Terminal modules"]
```

Sources: [elm.cabal:1-27](), [elm.cabal:37-235]()

### Build and Deployment

```mermaid
flowchart LR
    source["Source Code"] --> travis["Travis CI\n(.travis.yml)"]
    source --> docker["Docker Build\n(Dockerfile)"]
    
    travis --> linux_binary["Linux Binary"]
    docker --> docker_image["Docker Image"]
    docker_image --> extract["Extract Binary"]
    
    linux_binary --> release["GitHub Release"]
    extract --> release
```

Sources: [.travis.yml:1-29](), [installers/linux/Dockerfile:1-40]()

## Key Files

| File | Purpose |
|------|---------|
| `elm.cabal` | Defines project structure, dependencies, and executable |
| `README.md` | Contains basic information and installation instructions |
| `.travis.yml` | Configuration for continuous integration and deployment |
| `.gitignore` | Specifies files ignored by version control |
| `installers/linux/Dockerfile` | Docker configuration for building Linux version |

Sources: [elm.cabal](), [README.md](), [.travis.yml](), [.gitignore](), [installers/linux/Dockerfile]()

## String and UTF-8 Handling

The Elm compiler has a sophisticated system for handling strings and UTF-8 encoding:

```mermaid
graph TD
    string_system["String Handling System"] --> Data_Utf8["Data.Utf8"]
    string_system --> Elm_String["Elm.String"]
    string_system --> Data_Name["Data.Name"]
    string_system --> Elm_Float["Elm.Float"]
    
    Data_Utf8 --> utf8_type["Utf8 type"]
    Data_Name --> name_type["Name type"]
    Elm_String --> string_type["String type"]
    Elm_Float --> float_type["Float type"]
    
    utf8_type --> name_type
    utf8_type --> string_type
    utf8_type --> float_type
```

Sources: [compiler/src/Data/Utf8.hs:75-76](), [compiler/src/Data/Name.hs:66-67](), [compiler/src/Elm/String.hs:29-30](), [compiler/src/Elm/Float.hs:23-24]()

This structure provides a type-safe way to handle different kinds of strings in the compiler, all based on the common `Utf8` type but with different phantom type parameters for type safety.

## Conclusion

The Elm compiler repository is organized into logical directories that separate different concerns:

1. Core compiler functionality in `compiler/`
2. Build system in `builder/`
3. Command-line interface in `terminal/`
4. Development server in `reactor/`

Each of these components is composed of modules that work together to provide the functionality of the Elm language compiler and development tools. The code organization follows the compilation pipeline from parsing to code generation, with supporting modules for data structures, error reporting, and various utilities.

---

# Page: Architectural Overview

# Architectural Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/src/Build.hs](builder/src/Build.hs)
- [builder/src/Deps/Bump.hs](builder/src/Deps/Bump.hs)
- [builder/src/Elm/Details.hs](builder/src/Elm/Details.hs)
- [builder/src/Elm/Outline.hs](builder/src/Elm/Outline.hs)
- [builder/src/Generate.hs](builder/src/Generate.hs)
- [builder/src/Reporting/Exit.hs](builder/src/Reporting/Exit.hs)
- [builder/src/Stuff.hs](builder/src/Stuff.hs)
- [compiler/src/Generate/JavaScript.hs](compiler/src/Generate/JavaScript.hs)
- [compiler/src/Generate/JavaScript/Builder.hs](compiler/src/Generate/JavaScript/Builder.hs)
- [compiler/src/Generate/JavaScript/Expression.hs](compiler/src/Generate/JavaScript/Expression.hs)
- [compiler/src/Generate/JavaScript/Name.hs](compiler/src/Generate/JavaScript/Name.hs)
- [compiler/src/Parse/Declaration.hs](compiler/src/Parse/Declaration.hs)
- [compiler/src/Parse/Expression.hs](compiler/src/Parse/Expression.hs)
- [compiler/src/Parse/Keyword.hs](compiler/src/Parse/Keyword.hs)
- [compiler/src/Parse/Module.hs](compiler/src/Parse/Module.hs)
- [compiler/src/Parse/Number.hs](compiler/src/Parse/Number.hs)
- [compiler/src/Parse/Shader.hs](compiler/src/Parse/Shader.hs)
- [compiler/src/Parse/Space.hs](compiler/src/Parse/Space.hs)
- [compiler/src/Parse/Symbol.hs](compiler/src/Parse/Symbol.hs)
- [compiler/src/Parse/Type.hs](compiler/src/Parse/Type.hs)
- [compiler/src/Reporting/Error/Syntax.hs](compiler/src/Reporting/Error/Syntax.hs)
- [terminal/src/Bump.hs](terminal/src/Bump.hs)
- [terminal/src/Develop.hs](terminal/src/Develop.hs)
- [terminal/src/Develop/Generate/Help.hs](terminal/src/Develop/Generate/Help.hs)
- [terminal/src/Develop/Generate/Index.hs](terminal/src/Develop/Generate/Index.hs)
- [terminal/src/Develop/Socket.hs](terminal/src/Develop/Socket.hs)
- [terminal/src/Develop/StaticFiles.hs](terminal/src/Develop/StaticFiles.hs)
- [terminal/src/Develop/StaticFiles/Build.hs](terminal/src/Develop/StaticFiles/Build.hs)
- [terminal/src/Diff.hs](terminal/src/Diff.hs)
- [terminal/src/Install.hs](terminal/src/Install.hs)
- [terminal/src/Make.hs](terminal/src/Make.hs)
- [terminal/src/Publish.hs](terminal/src/Publish.hs)
- [terminal/src/Repl.hs](terminal/src/Repl.hs)

</details>



This page provides a comprehensive overview of the Elm compiler's architecture, explaining how its major components interact to transform Elm source code into JavaScript. We'll explore the compilation pipeline, build system, and package management infrastructure.

## Core Architecture

The Elm compiler follows a traditional compiler architecture, with specialized components handling different aspects of the compilation process. Here's the high-level structure:

```mermaid
flowchart TD
    subgraph "Compilation Pipeline"
        Parse["Parser & Syntax Analysis"] --> TypeCheck["Type Checking"]
        TypeCheck --> Optimize["Optimization"]
        Optimize --> CodeGen["JavaScript Generation"]
    end
    
    subgraph "Build System"
        Project["Project Management"] --> Deps["Dependency Solver"]
        Deps --> Build["Build Process"]
        Build --> Cache["Cache Management"]
        Project --> Build
    end
    
    subgraph "Package Management"
        Registry["Package Registry"] --> Publish["Package Publishing"]
        Registry --> Install["Package Installation"]
        Publish --> Versioning["Version Management"]
    end
    
    Project --> Parse
    Build --> Parse
    CodeGen --> Output["JavaScript Output"]
    
    CLI["Command Line Interface"] --> Project
    CLI --> Build
    CLI --> Publish
    CLI --> Install
```

Sources: [compiler/src/Generate/JavaScript.hs:1-100](). [builder/src/Build.hs:1-50](). [builder/src/Reporting/Exit.hs:1-30](). [terminal/src/Publish.hs:1-30]().

## Compilation Pipeline

The compilation pipeline transforms Elm source code into JavaScript through several well-defined stages:

```mermaid
flowchart LR
    src["Elm Source"] --> A["Parse Source"]
    A -->|"AST"| B["Type Check"]
    B -->|"Typed AST"| C["Optimize"]
    C -->|"Optimized AST"| D["Generate JavaScript"]
    D --> js["JavaScript"]
    
    A -.->|"Error"| E1["Syntax Error Reporting"]
    B -.->|"Error"| E2["Type Error Reporting"]
    
    E1 --> user["User-friendly Error Messages"]
    E2 --> user
```

Sources: [compiler/src/Parse/Module.hs:1-50](). [compiler/src/Generate/JavaScript.hs:35-60](). [compiler/src/Reporting/Error/Syntax.hs:1-60]().

### Parsing

The parsing stage converts Elm source code into an Abstract Syntax Tree (AST), handled primarily by modules in the `Parse` namespace.

```mermaid
flowchart TD
    src["Source Code"] --> lexer["Lexical Analysis"]
    lexer --> parser["Parser"]
    parser --> moduleParser["Module Parser"]
    moduleParser --> declParser["Declaration Parser"]
    moduleParser --> exprParser["Expression Parser"]
    
    parser --> AST["Source AST"]
```

The parser has specialized components for different language constructs:

| Component | Purpose | Key File |
|-----------|---------|----------|
| Module Parser | Parses module declarations | `Parse.Module` |
| Declaration Parser | Parses type and value declarations | `Parse.Declaration` |
| Expression Parser | Parses expressions | `Parse.Expression` |
| Pattern Parser | Parses patterns | `Parse.Pattern` |
| Type Parser | Parses type annotations | `Parse.Type` |

Sources: [compiler/src/Parse/Module.hs:65-128](). [compiler/src/Parse/Expression.hs:30-120](). [compiler/src/Parse/Declaration.hs:1-30]().

### Type Checking

Type checking validates the AST against Elm's type system, catching type errors before runtime. This results in a typed AST.

### Optimization

The optimization phase transforms the typed AST to improve runtime performance. This includes constant folding, dead code elimination, and other optimizations.

### JavaScript Generation

The final compilation stage generates JavaScript from the optimized AST:

```mermaid
flowchart LR
    AST["Optimized AST"] --> JS["JavaScript Builder"]
    JS --> Mode{"Mode"}
    Mode -->|"Dev"| DevJS["Development JS\n(with debug info)"]
    Mode -->|"Prod"| ProdJS["Production JS\n(optimized)"]
    DevJS --> Output
    ProdJS --> Output
```

The JavaScript generation is handled by the `Generate.JavaScript` module. It traverses the optimized AST and produces JavaScript code with different characteristics based on the compilation mode:

```javascript
// Example generated code structure
(function(scope){
'use strict';
// Functions (F2, F3, etc.)
// Kernel code
// Module definitions
// Main exports
}(this));
```

Sources: [compiler/src/Generate/JavaScript.hs:40-100](). [compiler/src/Generate/JavaScript/Expression.hs:45-200](). [compiler/src/Generate/JavaScript/Builder.hs:1-40]().

## Build System

The build system manages the compilation of Elm projects, handling dependencies, interfaces, and artifacts.

```mermaid
flowchart TD
    Root["Project Root"] --> Details["Load Details\n(elm.json + artifacts)"]
    Details --> Outline["Validate Outline"]
    Outline --> SolveGraph["Solve Dependency Graph"]
    SolveGraph --> BuildGraph["Build Module Graph"]
    BuildGraph --> Crawl["Crawl Modules"]
    Crawl --> Compile["Compile Modules"]
    Compile --> CacheResults["Cache Results"]
    
    subgraph "Per Module"
        Parse["Parse Module"] --> CheckDeps["Check Dependencies"]
        CheckDeps --> LoadInterfaces["Load Interfaces"]
        LoadInterfaces --> CompileModule["Compile Module"]
        CompileModule --> SaveModule["Save Artifacts"]
    end
    
    Crawl --> Parse
    Compile --> CompileModule
```

Key build system components:

| Component | Purpose | Key File |
|-----------|---------|----------|
| Details | Loads and validates project details | `Elm.Details` |
| Build | Coordinates the build process | `Build` |
| Cache | Manages cached artifacts | `Stuff` |

The build system manages several types of artifacts:

1. `.elmi` files - Elm interfaces (type information)
2. `.elmo` files - Elm objects (compiled code)
3. `d.dat` - Project details
4. `i.dat` - Interfaces
5. `o.dat` - Object graph

Sources: [builder/src/Build.hs:60-150](). [builder/src/Elm/Details.hs:65-100](). [builder/src/Stuff.hs:30-100]().

## Package Management

Elm's package management system ensures reproducible builds and semantic versioning:

```mermaid
flowchart TD
    subgraph "Package Installation"
        Install["Install Command"] --> Solver["Dependency Solver"]
        Solver --> Registry["Query Registry"]
        Registry --> Download["Download Packages"]
        Download --> Cache["Store in Cache"]
    end
    
    subgraph "Package Publishing"
        Validate["Validate Package"] --> Test["Test Package"]
        Test --> Verify["Verify Version"]
        Verify --> Upload["Upload to Registry"]
    end
    
    Client["Elm CLI"] --> Install
    Client --> Publish["Publish Command"]
    Publish --> Validate
```

Package management involves several key processes:

1. **Resolution**: Finding compatible versions of dependencies
2. **Installation**: Downloading and caching packages
3. **Verification**: Ensuring package quality and compatibility
4. **Publishing**: Making packages available to the community

Sources: [terminal/src/Install.hs:30-80](). [terminal/src/Publish.hs:85-150](). [builder/src/Deps/Solver.hs]().

## Error Reporting System

The Elm compiler is known for its high-quality error messages:

```mermaid
flowchart TD
    subgraph "Error Types"
        Syntax["Syntax Errors"]
        Type["Type Errors"]
        Pattern["Pattern Errors"]
        Package["Package Errors"]
        Build["Build Errors"]
    end
    
    subgraph "Error Processing"
        Detect["Error Detection"] --> Convert["Convert to Report"]
        Convert --> Render["Render to Human-Readable"]
        Render --> Format["Format Output"]
    end
    
    Syntax --> Detect
    Type --> Detect
    Pattern --> Detect
    Package --> Detect
    Build --> Detect
    
    Format -->|"Terminal"| Color["Colorized Output"]
    Format -->|"JSON"| Json["JSON Output"]
```

The error reporting system has these main components:

| Component | Purpose | Key File |
|-----------|---------|----------|
| Error Types | Define error structures | `Reporting.Error.*` |
| Reporting | Convert errors to reports | `Reporting.Report` |
| Rendering | Format errors for output | `Reporting.Render.*` |

Sources: [compiler/src/Reporting/Error/Syntax.hs:65-150](). [builder/src/Reporting/Exit.hs:30-100]().

## Command-Line Interface

The CLI ties everything together, providing commands for various Elm operations:

```mermaid
flowchart LR
    CLI["Elm CLI"] --> Make["elm make"]
    CLI --> Repl["elm repl"]
    CLI --> Reactor["elm reactor"]
    CLI --> Install["elm install"]
    CLI --> Publish["elm publish"]
    CLI --> Bump["elm bump"]
    CLI --> Diff["elm diff"]
    
    Make --> Build["Build System"]
    Repl --> Interpreter["REPL Interpreter"]
    Reactor --> Server["Development Server"]
    Install --> PackageManager["Package Manager"]
    Publish --> PackageManager
    Bump --> VersionControl["Version Control"]
    Diff --> VersionControl
```

Each command is implemented as a separate module in the `terminal/src` directory:

| Command | Purpose | Key File |
|---------|---------|----------|
| `elm make` | Compile Elm code | `Make.hs` |
| `elm repl` | Interactive REPL | `Repl.hs` |
| `elm reactor` | Development server | `Develop.hs` |
| `elm install` | Install packages | `Install.hs` |
| `elm publish` | Publish packages | `Publish.hs` |
| `elm bump` | Update version | `Bump.hs` |
| `elm diff` | Compare versions | `Diff.hs` |

Sources: [terminal/src/Make.hs:60-120](). [terminal/src/Repl.hs:80-150](). [terminal/src/Install.hs:30-60](). [terminal/src/Publish.hs:50-100]().

## Caching and Performance

Elm uses extensive caching to improve compilation speed:

```mermaid
flowchart TD
    ElmHome["Elm Home Directory"] --> PackageCache["Package Cache"]
    ElmHome --> ReplCache["REPL Cache"]
    
    Project["Project Directory"] --> ElmStuff["elm-stuff"]
    ElmStuff --> Interfaces["Interface Files (.elmi)"]
    ElmStuff --> Objects["Object Files (.elmo)"]
    ElmStuff --> Details["Project Details"]
    
    PackageCache --> RegistryCache["Registry Cache"]
    PackageCache --> DependencyCache["Dependency Cache"]
```

The caching system uses these key directories:

1. **Elm Home**: Central cache for packages and REPL data
2. **elm-stuff**: Project-specific cache for build artifacts

Sources: [builder/src/Stuff.hs:40-180]().

## Module Relationships

This diagram shows the relationships between key modules in the codebase:

```mermaid
graph TD
    subgraph "Terminal Commands"
        Make["Make.hs"] --> Build["Build.hs"]
        Repl["Repl.hs"] --> Build
        Install["Install.hs"] --> Details["Details.hs"]
        Publish["Publish.hs"] --> Build
        Bump["Bump.hs"] --> Diff["Diff.hs"]
    end
    
    subgraph "Build System"
        Build --> Parse["Parse/Module.hs"]
        Build --> Generate["Generate/JavaScript.hs"]
        Build --> Details
        Details --> Outline["Outline.hs"]
        Details --> Stuff["Stuff.hs"]
    end
    
    subgraph "Compiler Core"
        Parse --> Syntax["Reporting/Error/Syntax.hs"]
        Generate --> Expression["Generate/JavaScript/Expression.hs"]
        Expression --> Builder["Generate/JavaScript/Builder.hs"]
        Expression --> Name["Generate/JavaScript/Name.hs"]
    end
```

Sources: [builder/src/Build.hs:1-30](). [compiler/src/Generate/JavaScript.hs:1-30](). [terminal/src/Make.hs:1-30](). [builder/src/Elm/Details.hs:1-30]().

## Conclusion

The Elm compiler architecture demonstrates a well-organized, modular design that separates concerns effectively. The distinct stages of compilation, coupled with the careful integration of build systems and package management, create a compiler that prioritizes both performance and developer experience.

The error reporting system, in particular, showcases Elm's commitment to user-friendly development tools, providing clear, actionable feedback when compilation issues arise.

For more detailed information about specific components, refer to:
- Compilation Pipeline: [Compilation Pipeline](#2)
- Package Management: [Build and Package Management](#3)
- Error Handling: [Error Reporting System](#4)
- Installation: [Installation and Distribution](#5)

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/Generate/JavaScript.hs](compiler/src/Generate/JavaScript.hs)
- [compiler/src/Generate/JavaScript/Builder.hs](compiler/src/Generate/JavaScript/Builder.hs)
- [compiler/src/Generate/JavaScript/Expression.hs](compiler/src/Generate/JavaScript/Expression.hs)
- [compiler/src/Generate/JavaScript/Name.hs](compiler/src/Generate/JavaScript/Name.hs)
- [compiler/src/Parse/Declaration.hs](compiler/src/Parse/Declaration.hs)
- [compiler/src/Parse/Expression.hs](compiler/src/Parse/Expression.hs)
- [compiler/src/Parse/Keyword.hs](compiler/src/Parse/Keyword.hs)
- [compiler/src/Parse/Module.hs](compiler/src/Parse/Module.hs)
- [compiler/src/Parse/Number.hs](compiler/src/Parse/Number.hs)
- [compiler/src/Parse/Shader.hs](compiler/src/Parse/Shader.hs)
- [compiler/src/Parse/Space.hs](compiler/src/Parse/Space.hs)
- [compiler/src/Parse/Symbol.hs](compiler/src/Parse/Symbol.hs)
- [compiler/src/Parse/Type.hs](compiler/src/Parse/Type.hs)
- [compiler/src/Reporting/Doc.hs](compiler/src/Reporting/Doc.hs)
- [compiler/src/Reporting/Error/Canonicalize.hs](compiler/src/Reporting/Error/Canonicalize.hs)
- [compiler/src/Reporting/Error/Docs.hs](compiler/src/Reporting/Error/Docs.hs)
- [compiler/src/Reporting/Error/Main.hs](compiler/src/Reporting/Error/Main.hs)
- [compiler/src/Reporting/Error/Pattern.hs](compiler/src/Reporting/Error/Pattern.hs)
- [compiler/src/Reporting/Error/Syntax.hs](compiler/src/Reporting/Error/Syntax.hs)
- [compiler/src/Reporting/Error/Type.hs](compiler/src/Reporting/Error/Type.hs)
- [compiler/src/Reporting/Render/Code.hs](compiler/src/Reporting/Render/Code.hs)
- [compiler/src/Reporting/Render/Type.hs](compiler/src/Reporting/Render/Type.hs)
- [compiler/src/Reporting/Warning.hs](compiler/src/Reporting/Warning.hs)
- [hints/comparing-custom-types.md](hints/comparing-custom-types.md)
- [hints/comparing-records.md](hints/comparing-records.md)

</details>



This document provides a comprehensive overview of the Elm compiler's compilation pipeline, explaining how Elm source code is transformed into JavaScript. The compilation pipeline represents the core transformation process that occurs when running `elm make`, converting your Elm code into optimized JavaScript that runs in the browser.

For information about the build system and package management, see [Build and Package Management](#3).

## Pipeline Overview

The Elm compiler follows a traditional compilation pipeline architecture with several distinct phases that transform the source code incrementally.

```mermaid
flowchart LR
    subgraph "Compilation Pipeline"
        A["Parsing"] --> B["Canonicalization"]
        B --> C["Type Checking"]
        C --> D["Optimization"]
        D --> E["JavaScript Generation"]
    end
    
    F["Elm Source Code (.elm)"] --> A
    E --> G["JavaScript Output (.js)"]
    
    H["Error Reporting"] -.-> A
    H -.-> B
    H -.-> C
    H -.-> D
    H -.-> E
```

Sources: [compiler/src/Parse/Module.hs:34-38](). [compiler/src/Generate/JavaScript.hs:43-53]().

Each phase of the pipeline has a specific responsibility:

1. **Parsing**: Converts Elm source code text into an abstract syntax tree (AST)
2. **Canonicalization**: Resolves imports, variable references, and module names
3. **Type Checking**: Verifies types and builds a typed AST
4. **Optimization**: Performs various optimizations on the typed AST
5. **JavaScript Generation**: Converts the optimized AST into JavaScript code

## Parsing

The parsing phase is responsible for converting Elm source code text into an abstract syntax tree (AST) that represents the structure of the program.

```mermaid
flowchart TD
    A["elm source code"] --> B["Parse.Module.fromByteString"]
    B --> C["chompModule"]
    C --> D["chompHeader"]
    C --> E["chompImports"]
    C --> F["chompInfixes"]
    C --> G["chompDecls"]
    
    H["Parse.Expression.expression"] --> I["term"]
    I --> J["variable/string/number/list/etc."]
    
    K["Parse/Pattern/Type"] -.-> C
    
    C --> L["AST.Source.Module"]
```

Sources: [compiler/src/Parse/Module.hs:34-106](). [compiler/src/Parse/Expression.hs:31-45]().

The parsing process begins with `Parse.Module.fromByteString`, which takes raw source code and applies `chompModule` to parse the entire module. This includes:

- Module header (module name, exposing list)
- Imports
- Infix operators (for kernel modules)
- Declarations (types, type aliases, values, ports)

Expressions are parsed using `Parse.Expression.expression`, which handles:

- Let expressions
- If expressions
- Case expressions
- Functions
- Lists, records, and tuples
- Operators and function application

The parser uses a custom monad defined in `Parse.Primitives` that provides error reporting and context tracking capabilities.

### Handling Special Syntax

The parser has specialized components for different language constructs:

| Construct | Handler Module | Responsibilities |
|-----------|---------------|------------------|
| Types | Parse.Type | Type expressions, type variables |
| Patterns | Parse.Pattern | Pattern matching syntax |
| Strings | Parse.String | String literals, character literals |
| Shaders | Parse.Shader | WebGL shader syntax |
| Spaces/Comments | Parse.Space | Whitespace, comments, layout |

Sources: [compiler/src/Parse/Declaration.hs:40-48](). [compiler/src/Parse/Shader.hs:31-38](). [compiler/src/Parse/Space.hs:40-110]().

## Canonicalization

Canonicalization is the process of resolving names and references across modules, ensuring that all identifiers are fully qualified.

```mermaid
flowchart LR
    A["AST.Source.Module"] --> B["Canonicalizer"]
    B --> C["Resolve Imports"]
    C --> D["Resolve Variables"]
    D --> E["Resolve Types"]
    E --> F["Check Completeness"]
    F --> G["AST.Canonical.Module"]
    
    H["Reporting.Error.Canonicalize"] -.-> B
```

Sources: [compiler/src/Reporting/Error/Canonicalize.hs:40-78]().

During canonicalization, the compiler:

1. Resolves imported module names
2. Links variable references to their definitions
3. Resolves type references 
4. Verifies that all exported names exist
5. Checks for name conflicts and other issues

Canonicalization errors include:

- Ambiguous references to names imported from multiple modules
- Missing variable or type references
- Bad arity in constructors or type declarations
- Duplicate declarations
- Recursive definitions

The output is a `Canonical` version of the AST where all references are fully resolved and qualified with their module path.

## Type Checking

Type checking verifies that the program follows Elm's type system rules and annotates the AST with type information.

```mermaid
flowchart TD
    A["AST.Canonical.Module"] --> B["Type Checker"]
    B --> C["Infer Types"]
    C --> D["Unify Types"]
    D --> E["Check Annotations"]
    E --> F["Typed AST"]
    
    G["Reporting.Error.Type"] -.-> B
    H["Type.Error"] -.-> B
```

Sources: [compiler/src/Reporting/Error/Type.hs:43-164](). [compiler/src/Reporting/Error/Type.hs:169-812]().

Type checking involves:

1. **Type Inference**: Determining types for expressions without explicit annotations
2. **Type Unification**: Ensuring that types are compatible when combined
3. **Annotation Checking**: Verifying that explicit type annotations match inferred types

Type checking errors include:

- Type mismatches (expecting one type but got another)
- Infinite types (recursive type definitions)
- Missing field access
- Incorrect function application
- Bad pattern matches

The type checker uses a constraint-based approach to infer types and can provide detailed error messages when types don't match.

## JavaScript Generation

The final phase converts the optimized Elm AST into JavaScript code that can run in browsers.

```mermaid
flowchart LR
    A["Optimized AST"] --> B["Generate.JavaScript.generate"]
    B --> C["Add Main Functions"]
    C --> D["Process Global Graph"]
    D --> E["Generate JS Expressions"]
    E --> F["JavaScript Output"]
    
    G["Generate.JavaScript.Expression"] -.-> E
    H["Generate.JavaScript.Functions"] -.-> D
    I["Generate.JavaScript.Builder"] -.-> F
```

Sources: [compiler/src/Generate/JavaScript.hs:43-53](). [compiler/src/Generate/JavaScript/Expression.hs:44-197]().

JavaScript generation includes:

1. **Graph Processing**: Walking through the optimized dependency graph
2. **Expression Generation**: Converting Elm expressions to JavaScript 
3. **Function Generation**: Handling function definitions and applications
4. **Module Export**: Creating the module exports structure

### Key JavaScript Generation Functions

| Function | Purpose |
|----------|---------|
| `generate` | Main entry point, generates complete JavaScript output |
| `generateForRepl` | Special generator for REPL environments |
| `generateCtor` | Generates JavaScript for type constructors |
| `generateTailDef` | Handles tail-call optimization |
| `generateMain` | Creates the main entry point for an Elm application |

Sources: [compiler/src/Generate/JavaScript.hs:43-53](). [compiler/src/Generate/JavaScript/Expression.hs:264-326]().

The JavaScript generation process can run in two modes:

1. **Dev Mode**: Includes more debugging information and extra runtime checks
2. **Production Mode**: Generates more optimized and compact code

### JavaScript Expression Generation

```mermaid
flowchart TD
    A["Opt.Expr"] --> B["Generate.JavaScript.Expression.generate"]
    B --> C{Expression Type}
    
    C -->|"Literal"| D["Generate JS Literal"]
    C -->|"Variable"| E["Generate JS Reference"]
    C -->|"List/Record/Tuple"| F["Generate JS Data Structure"]
    C -->|"Function"| G["Generate JS Function"]
    C -->|"Call"| H["Generate JS Function Call"]
    C -->|"If/Case"| I["Generate JS Control Flow"]
    
    J["Generate.JavaScript.Builder"] -.-> D & E & F & G & H & I
    K["JS Output"] <-- L["JS.Builder"] --- D & E & F & G & H & I
```

Sources: [compiler/src/Generate/JavaScript/Expression.hs:50-198](). [compiler/src/Generate/JavaScript/Builder.hs:133-342]().

The `Generate.JavaScript.Expression` module is responsible for converting Elm expressions into equivalent JavaScript. It handles:

- Literals (strings, numbers, booleans)
- Data structures (lists, records, tuples)
- Functions and function calls
- Control flow (if/else, case expressions)
- Special cases for core libraries and built-in operations

The `Generate.JavaScript.Builder` module then takes these representations and produces the final JavaScript code as a ByteString.

## UTF-8 Handling

The Elm compiler carefully handles UTF-8 throughout the compilation pipeline to ensure proper character encoding.

```mermaid
flowchart LR
    A["Elm Source (UTF-8)"] --> B["Parse.Primitives"]
    B --> C["UTF-8 Decoding"]
    C --> D["Internal AST"]
    D --> E["Generate.JavaScript"]
    E --> F["UTF-8 Encoding"]
    F --> G["JavaScript (UTF-8)"]
```

Sources: [compiler/src/Generate/JavaScript/Expression.hs:65-66](). [compiler/src/Parse/Primitives.hs]().

The compiler handles UTF-8 in several key areas:

1. **Parsing**: UTF-8 byte sequences are properly decoded during parsing
2. **Names**: Identifiers are stored and manipulated as UTF-8
3. **String Literals**: String content is preserved in UTF-8
4. **JavaScript Generation**: Proper escaping of non-ASCII characters in generated JavaScript

## Error Reporting System Integration

The compilation pipeline integrates with a sophisticated error reporting system that provides detailed, context-aware error messages at each stage.

```mermaid
flowchart TD
    A["Compilation Pipeline"] --> B{Error Type}
    
    B -->|"Syntax Error"| C["Reporting.Error.Syntax"]
    B -->|"Type Error"| D["Reporting.Error.Type"]
    B -->|"Canonicalize Error"| E["Reporting.Error.Canonicalize"]
    B -->|"Pattern Error"| F["Reporting.Error.Pattern"]
    
    C & D & E & F --> G["Reporting.Render.Code"]
    G --> H["Code Snippets"]
    
    I["Reporting.Doc"] -.-> C & D & E & F
    J["Reporting.Report"] -.-> C & D & E & F
```

Sources: [compiler/src/Reporting/Error/Syntax.hs:66-622](). [compiler/src/Reporting/Error/Type.hs:169-186](). [compiler/src/Reporting/Render/Code.hs:50-62]().

Error reporting features include:

1. **Contextualized Errors**: Errors include the relevant source code context
2. **Helpful Suggestions**: Many errors suggest fixes or alternative approaches
3. **Color-Coded Output**: Terminal output uses colors to highlight important parts
4. **Location Information**: Precise file, line, and column information

Each stage of the pipeline generates its own specialized error types, but they all feed into the common reporting infrastructure to provide a consistent user experience.

## Performance Considerations

The compilation pipeline includes several optimizations to ensure good performance:

1. **Incremental Compilation**: Only recompiles what's necessary
2. **Caching**: Caches intermediate results where possible
3. **Optimized Data Structures**: Uses efficient internal representations
4. **Parallel Processing**: Some operations can be performed in parallel

Sources: [compiler/src/Generate/JavaScript.hs:61-75]().

In development mode, the compiler includes warnings about performance:

```
console.warn('Compiled in DEV mode. Follow the advice at https://elm-lang.org/optimize for better performance and smaller assets.');
```

In production mode (`elm make --optimize`), additional optimizations are applied to generate smaller and faster JavaScript code.

---

# Page: Parser and Syntax Analysis

# Parser and Syntax Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/Parse/Declaration.hs](compiler/src/Parse/Declaration.hs)
- [compiler/src/Parse/Expression.hs](compiler/src/Parse/Expression.hs)
- [compiler/src/Parse/Keyword.hs](compiler/src/Parse/Keyword.hs)
- [compiler/src/Parse/Module.hs](compiler/src/Parse/Module.hs)
- [compiler/src/Parse/Number.hs](compiler/src/Parse/Number.hs)
- [compiler/src/Parse/Shader.hs](compiler/src/Parse/Shader.hs)
- [compiler/src/Parse/Space.hs](compiler/src/Parse/Space.hs)
- [compiler/src/Parse/Symbol.hs](compiler/src/Parse/Symbol.hs)
- [compiler/src/Parse/Type.hs](compiler/src/Parse/Type.hs)
- [compiler/src/Reporting/Error/Syntax.hs](compiler/src/Reporting/Error/Syntax.hs)

</details>



This document describes the parser subsystem within the Elm compiler, which is responsible for transforming raw Elm source code into an Abstract Syntax Tree (AST). This is the first major phase in the compilation pipeline, occurring before type checking ([Type Checking](#2.2)) and JavaScript code generation ([JavaScript Code Generation](#2.3)).

## Overview

The Elm parser is a hand-written recursive descent parser implemented in Haskell. It takes raw Elm source code as a `ByteString` and produces an AST representation (`Src.Module`). The parser also handles error detection and reporting for syntax-related issues.

```mermaid
flowchart LR
    src["Elm Source\n(.elm files)"] --> parser["Parser System"]
    parser --> ast["Abstract Syntax Tree\n(Src.Module)"]
    parser -.-> errors["Syntax Errors"]
    
    subgraph "Parser Components"
        modParser["Module Parser"]
        exprParser["Expression Parser"]
        declParser["Declaration Parser"]
        typeParser["Type Parser"] 
        spaceParser["Space & Indentation"]
    end
```

Sources: [compiler/src/Parse/Module.hs:3-26]()

## Parser Architecture

The parser system is organized into a collection of specialized parsers for different syntactic elements of the Elm language:

```mermaid
flowchart TD
    modParser["Parse.Module\n(fromByteString)"] --> checkModule["checkModule"]
    modParser --> chompModule["chompModule"]
    
    chompModule --> chompHeader["chompHeader"]
    chompModule --> chompImports["chompImports"]
    chompModule --> chompDecls["chompDecls"]
    
    chompHeader --> exposing["exposing"]
    chompImports --> chompImport["chompImport"]
    
    chompDecls --> declParser["Parse.Declaration\n(declaration)"]
    
    declParser --> valueDecl["valueDecl"]
    declParser --> typeDecl["typeDecl"]
    declParser --> portDecl["portDecl"]
    
    valueDecl --> exprParser["Parse.Expression\n(expression)"]
    typeDecl --> typeParser["Parse.Type\n(expression)"]
    
    exprParser --> term["term"]
    exprParser --> if_["if_"]
    exprParser --> case_["case_"]
    exprParser --> let_["let_"]
    exprParser --> function["function"]
    
    term --> list["list"]
    term --> tuple["tuple"]
    term --> record["record"]
    term --> variable["variable"]
    term --> string["string"]
    term --> number["number"]
    term --> shader["shader"]
```

Sources: 
- [compiler/src/Parse/Module.hs:34-38]()
- [compiler/src/Parse/Module.hs:77-83]()
- [compiler/src/Parse/Expression.hs:250-262]()
- [compiler/src/Parse/Declaration.hs:40-48]()

## Primitive Parsing

The Elm parser is built on top of a set of low-level primitives that operate directly on `ByteString` data, using techniques for efficient parsing:

1. **Direct Memory Access**: Uses pointers and foreign memory access for efficient traversal
2. **Whitespace Handling**: Special handling for significant whitespace and indentation
3. **Combinator Pattern**: Higher-level parsers composed from simpler ones

Core parser primitives include:

| Primitive | Purpose |
|-----------|---------|
| `Parser` | The basic parser type, parameterized by error and result types |
| `getPosition` | Gets the current position in the source |
| `addLocation` | Annotates a parsed result with source location |
| `oneOf` | Tries multiple parsers until one succeeds |
| `oneOfWithFallback` | Like `oneOf` but with a default result |
| `specialize` | Runs a parser with a more specific error type |
| `inContext` | Sets a context for error reporting |
| `word1`, `word2` | Match one or two specific bytes |

Sources:
- [compiler/src/Parse/Expression.hs:21-25]()
- [compiler/src/Parse/Module.hs:13-25]()

## Module Parsing

The module parser is the entry point to the parsing process. It handles the overall structure of an Elm module:

```mermaid
graph TD
    subgraph "Module Structure"
        A["Module Header\n(optional)"] --> B["Imports"]
        B --> C["Declarations"]
    end
    
    subgraph "Header Variants"
        H1["module X exposing (..)"]
        H2["port module X exposing (..)"]
        H3["effect module X where {...} exposing (..)"]
    end
    
    subgraph "Declaration Types"
        D1["Value Declarations"]
        D2["Type Declarations"]
        D3["Type Alias Declarations"]
        D4["Port Declarations"]
    end
```

The main function `fromByteString` in `Parse/Module.hs` initiates the parsing process by:

1. Calling `chompModule` to parse the module structure
2. Calling `checkModule` to validate the parsed module

Sources:
- [compiler/src/Parse/Module.hs:34-38]()
- [compiler/src/Parse/Module.hs:77-83]()
- [compiler/src/Parse/Module.hs:90-105]()

## Expression Parsing

Expression parsing handles the core Elm expressions like function calls, conditionals, operators, and data literals:

```mermaid
graph TD
    subgraph "Expressions"
        E1["Variables\n(x, List.map)"]
        E2["Literals\n(\"hello\", 42, [1,2])"]
        E3["If Expressions"]
        E4["Case Expressions"]
        E5["Let Expressions"]
        E6["Lambda Functions"]
        E7["Function Application"]
        E8["Binary Operations"]
        E9["Records and Access"]
    end
    
    expression["Parse.Expression.expression"] --> E1
    expression --> E2
    expression --> E3
    expression --> E4
    expression --> E5
    expression --> E6
    expression --> E7
    expression --> E8
    expression --> E9
```

Expression parsing uses a state machine approach to handle operator precedence and function application. The `chompExprEnd` function accumulates function arguments and builds up operator chains.

Sources:
- [compiler/src/Parse/Expression.hs:30-44]()
- [compiler/src/Parse/Expression.hs:250-262]()
- [compiler/src/Parse/Expression.hs:274-332]()

## Space and Indentation Handling

The Elm language uses significant whitespace for structure (similar to Python but with different rules). The `Parse/Space.hs` module provides specialized handling for:

1. **Whitespace Chomping**: Consuming spaces, tabs, and newlines
2. **Indentation Checking**: Ensuring proper indentation levels
3. **Comment Handling**: Parsing line and block comments
4. **Documentation Comments**: Capturing documentation strings

```mermaid
graph LR
    subgraph "Space Handlers"
        chomp["chomp\nConsume whitespace"]
        chompAndCheck["chompAndCheckIndent\nConsume + check indentation"]
        checkIndent["checkIndent\nVerify indentation level"]
        checkAligned["checkAligned\nVerify exact alignment"]
        checkFresh["checkFreshLine\nVerify column=1"]
    end
    
    subgraph "Comment Types"
        C1["-- Line comments"]
        C2["{- Block comments -}"]
        C3["{-| Documentation comments -}"]
    end
    
    chomp --> eatSpaces["eatSpaces"]
    eatSpaces --> eatLineComment["eatLineComment"]
    eatSpaces --> eatMultiComment["eatMultiCommentHelp"]
```

Sources:
- [compiler/src/Parse/Space.hs:41-111]()
- [compiler/src/Parse/Space.hs:123-235]()

## Declaration Parsing

Declarations are the top-level constructs in an Elm module, including:

- **Value Declarations**: Function and value definitions
- **Type Declarations**: Custom type definitions
- **Type Alias Declarations**: Type synonyms
- **Port Declarations**: External JavaScript interfaces

```mermaid
graph TD
    declaration["declaration"] --> chompDocComment["chompDocComment"]
    declaration --> typeDecl["typeDecl"]
    declaration --> portDecl["portDecl"]
    declaration --> valueDecl["valueDecl"]
    
    typeDecl --> alias["Type Aliases\ntype alias Model = {...}"]
    typeDecl --> union["Custom Types\ntype Msg = Login | Logout | ..."]
    
    valueDecl --> defType["Type Annotations\nfoo : Int -> String"]
    valueDecl --> defImpl["Implementations\nfoo n = toString n"]
    
    portDecl --> port["Ports\nport receiveData : (String -> msg) -> Sub msg"]
```

Sources:
- [compiler/src/Parse/Declaration.hs:33-48]()
- [compiler/src/Parse/Declaration.hs:132-151]()
- [compiler/src/Parse/Declaration.hs:217-229]()

## Error Handling and Reporting

The parser provides detailed error messages for syntax issues, emphasizing user-friendly reporting:

```mermaid
graph TD
    error["Syntax Error"] --> toReport["toReport"]
    toReport --> Code.toSnippet["Code.toSnippet\nFormatter"]
    
    error --> errorTypes["Error Types"]
    
    errorTypes --> modErr["Module Errors"]
    errorTypes --> exprErr["Expression Errors"]
    errorTypes --> declErr["Declaration Errors"]
    errorTypes --> typeErr["Type Errors"]
    errorTypes --> spaceErr["Space Errors"]
    
    modErr --> E1["ModuleNameUnspecified"]
    modErr --> E2["ModuleNameMismatch"]
    exprErr --> E3["String/Char errors"]
    exprErr --> E4["Number errors"]
    exprErr --> E5["Structure errors"]
```

When a syntax error is encountered, the parser:

1. Identifies the precise location of the error
2. Categorizes the error type
3. Generates a human-readable error message
4. Includes code context and suggestions for fixing

Sources:
- [compiler/src/Reporting/Error/Syntax.hs:67-75]()
- [compiler/src/Reporting/Error/Syntax.hs:491-642]()

## Type Parsing

Type expressions have their own dedicated parser in `Parse/Type.hs`, handling:

- **Basic Types**: `Int`, `String`, etc.
- **Type Variables**: `a`, `model`, etc.
- **Type Application**: `List Int`, `Maybe User`
- **Function Types**: `Int -> String`
- **Record Types**: `{ name : String, age : Int }`
- **Tuple Types**: `(Int, String)`

```mermaid
graph TD
    typeExpr["Type Expression"] --> typeTerm["Type Term"]
    typeExpr --> typeApp["Type Application"]
    typeExpr --> typeFn["Function Type"]
    
    typeTerm --> typeName["Type Name\n(Int, String, etc)"]
    typeTerm --> typeVar["Type Variable\n(a, b, model)"]
    typeTerm --> typeRecord["Record Type"]
    typeTerm --> typeTuple["Tuple Type"]
    
    typeApp --> qualifiedType["Qualified Type\n(Html.Attribute)"]
```

Sources:
- [compiler/src/Parse/Type.hs:24-78]()
- [compiler/src/Parse/Type.hs:85-104]()

## Special Parsing Features

The Elm parser includes support for some specialized language features:

### Shader Parsing

WebGL shaders can be embedded directly in Elm code using `[glsl|...|]` syntax. A dedicated parser handles this:

```mermaid
graph TD
    shader["Parse.Shader.shader"] --> parseBlock["parseBlock"]
    parseBlock --> eatShader["eatShader"]
    
    shader --> parseGlsl["parseGlsl"]
    parseGlsl --> addInput["addInput"]
    parseGlsl --> extractInputs["extractInputs"]
```

Sources:
- [compiler/src/Parse/Shader.hs:32-38]()
- [compiler/src/Parse/Shader.hs:45-100]()

### Operator Handling

Operators are parsed using specialized code in `Parse/Symbol.hs`:

```mermaid
graph LR
    operator["operator"] --> chompOps["chompOps"]
    operator --> badOps["Error checks for\nBadOperator types"]
    
    chompOps --> isBinopCharHelp["isBinopCharHelp"]
    isBinopCharHelp --> binopCharSet["binopCharSet\n+-/*=.<>:&|^?%!"]
```

Sources:
- [compiler/src/Parse/Symbol.hs:34-53]()
- [compiler/src/Parse/Symbol.hs:56-62]()
- [compiler/src/Parse/Symbol.hs:77-79]()

## Conclusion

The Elm parser is a carefully crafted system that balances performance with excellent error reporting. Its recursive descent approach allows for precise control over parsing behavior and error generation.

The parser acts as the first major phase in the Elm compiler pipeline, transforming source code into a well-structured AST that can be processed by subsequent compiler phases like [Type Checking](#2.2) and [JavaScript Code Generation](#2.3).

---

# Page: Type Checking

# Type Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/Reporting/Doc.hs](compiler/src/Reporting/Doc.hs)
- [compiler/src/Reporting/Error/Canonicalize.hs](compiler/src/Reporting/Error/Canonicalize.hs)
- [compiler/src/Reporting/Error/Docs.hs](compiler/src/Reporting/Error/Docs.hs)
- [compiler/src/Reporting/Error/Main.hs](compiler/src/Reporting/Error/Main.hs)
- [compiler/src/Reporting/Error/Pattern.hs](compiler/src/Reporting/Error/Pattern.hs)
- [compiler/src/Reporting/Error/Type.hs](compiler/src/Reporting/Error/Type.hs)
- [compiler/src/Reporting/Render/Code.hs](compiler/src/Reporting/Render/Code.hs)
- [compiler/src/Reporting/Render/Type.hs](compiler/src/Reporting/Render/Type.hs)
- [compiler/src/Reporting/Warning.hs](compiler/src/Reporting/Warning.hs)
- [hints/comparing-custom-types.md](hints/comparing-custom-types.md)
- [hints/comparing-records.md](hints/comparing-records.md)

</details>



This page documents the type checking system in the Elm compiler. Type checking is the phase where the compiler verifies that all expressions in your Elm program have compatible types. It ensures type safety before runtime, catching type-related errors during compilation.

For information about how the compiler generates JavaScript code from type-checked code, see [JavaScript Code Generation](#2.3).

## Overview of Type Checking in the Compilation Pipeline

Type checking is a critical phase in the Elm compiler pipeline, occurring after parsing and canonicalization but before optimization and code generation.

```mermaid
flowchart TD
    Parser["Parse/Module.hs: <br> Source to AST"] --> Canon["Canonicalization: <br> Resolve names and imports"]
    Canon --> TypeCheck["Type Checking: <br> Infer and verify types"]
    TypeCheck --> Opt["Optimization: <br> Optimize AST"]
    Opt --> CodeGen["Code Generation: <br> Generate JavaScript"]
    
    TypeCheck -- "Error" --> Report["Reporting/Error/Type.hs: <br> Type error reporting"]
    Report --> User["User-friendly Error Messages"]
```

Sources: [compiler/src/Reporting/Error/Type.hs:1-50]()

## Type Checking Process

The type checking process involves several key steps:

1. **Type Inference**: The compiler infers the types of expressions when not explicitly annotated
2. **Type Verification**: Checks that expressions have compatible types with their contexts
3. **Type Unification**: Ensures type variables are consistent throughout the program
4. **Error Reporting**: Generates detailed error messages when type inconsistencies are found

```mermaid
flowchart TD
    AST["Canonical AST"] --> Infer["Type Inference"]
    Infer --> Verify["Type Verification"]
    Verify --> Unify["Type Unification"]
    
    Unify -- "Success" --> TypedAST["Typed AST"]
    Unify -- "Error" --> Error["Type Error Detection"]
    
    Error --> Categorize["Error Categorization<br>BadExpr, BadPattern, InfiniteType"]
    Categorize --> Context["Context Collection"]
    Context --> Format["Error Formatting<br>toReport function"]
    Format --> Message["User Error Message"]
```

Sources: [compiler/src/Reporting/Error/Type.hs:166-180]()

## Type Error Representation

Type errors in the Elm compiler are represented by the `Error` data type in the `Reporting.Error.Type` module, which classifies errors into three main categories:

```mermaid
classDiagram
    class Error {
        BadExpr
        BadPattern
        InfiniteType
    }
    
    class BadExpr {
        Region
        Category
        ActualType
        Expected Type
    }
    
    class BadPattern {
        Region
        PCategory
        ActualType
        PExpected Type
    }
    
    class InfiniteType {
        Region
        Name
        Type
    }
    
    Error -- BadExpr
    Error -- BadPattern
    Error -- InfiniteType
```

Sources: [compiler/src/Reporting/Error/Type.hs:43-47]()

## Error Contexts and Categories

The compiler tracks detailed context information to generate helpful error messages. This context helps pinpoint exactly where and why a type error occurred.

### Expression Contexts

Context is tracked for expressions to understand where type mismatches occur:

| Context Type | Description | Example |
|--------------|-------------|---------|
| `ListEntry` | Element in a list | Item doesn't match other list elements |
| `IfCondition` | Condition in an if-expression | Non-boolean in a condition |
| `IfBranch` | Branch of an if-expression | Different types in if/else branches |
| `CaseBranch` | Branch of a case-expression | Different types in case branches |
| `CallArg` | Function argument | Wrong type for function parameter |
| `RecordAccess` | Record field access | Accessing non-existent field |
| `OpLeft/OpRight` | Operator arguments | Wrong types for an operator |

Sources: [compiler/src/Reporting/Error/Type.hs:59-73]()

### Expression Categories

Expressions are categorized to provide more specific error messages:

| Category | Description |
|----------|-------------|
| `List` | List expressions |
| `Number`, `Float` | Numeric expressions |
| `String`, `Char` | Text-related expressions |
| `If`, `Case` | Control flow expressions |
| `Lambda` | Function expressions |
| `Record`, `Tuple` | Composite data structures |
| `CallResult` | Function call results |
| `Local`, `Foreign` | Variable references |

Sources: [compiler/src/Reporting/Error/Type.hs:88-107]()

## Error Reporting Flow

The error reporting process transforms internal error representations into user-friendly messages:

```mermaid
flowchart LR
    Error["Type Error"] --> toReport["toReport function"]
    toReport --> Context["Context Analysis"]
    Context --> Snippet["Code Snippet<br>Extraction"]
    Snippet --> Problem["Problem Identification"]
    Problem --> Hint["Hint Generation"]
    Hint --> Doc["Rendered Error<br>Document"]
```

Sources: [compiler/src/Reporting/Error/Type.hs:166-180](), [compiler/src/Reporting/Render/Code.hs:50-59]()

## Problem-Specific Hints

The Elm compiler provides specialized hints for common type errors:

| Problem | Hint |
|---------|------|
| `IntFloat` | Explicit conversion needed between Int and Float |
| `StringFromInt` | Suggests using `String.fromInt` |
| `StringToInt` | Suggests using `String.toInt` |
| `AnythingToBool` | Explains Elm doesn't have JavaScript-style "truthiness" |
| `ArityMismatch` | Identifies function argument count mismatches |
| `FieldsMissing` | Lists missing record fields |
| `FieldTypo` | Suggests corrections for field name typos |

Sources: [compiler/src/Reporting/Error/Type.hs:371-516]()

## Special Type Cases

### Numeric Type Handling

Unlike many languages, Elm doesn't implicitly convert between `Int` and `Float` values. The compiler detects these issues and suggests explicit conversions:

```mermaid
flowchart TD
    Int["Int Value"] -- "toFloat" --> Float["Float Value"]
    Float -- "round/floor/ceiling/truncate" --> Int
    
    Int -- "Invalid Implicit Conversion" --> Error["Type Error:<br>IntFloat Problem"]
    Error --> Hint["Hint: Use explicit conversion"]
```

Sources: [compiler/src/Reporting/Error/Type.hs:381-390]()

### Type Constraints in Elm

Elm has special type constraints for certain operations:

| Constraint | Description | Operations |
|------------|-------------|------------|
| `comparable` | Types that can be compared | `<`, `>`, `<=`, `>=`, `compare` |
| `appendable` | Types that can be appended | `++` |
| `number` | Numeric types | `+`, `-`, `*`, `/`, etc. |

The compiler provides specific error messages when these constraints are violated.

Sources: [compiler/src/Reporting/Error/Type.hs:549-607]()

## Record Type Errors

Record type errors are common in Elm programs. The compiler has sophisticated handling for these errors:

```mermaid
flowchart TD
    RecordErr["Record Type Error"] --> FieldMissing["Missing Field Error"]
    RecordErr --> FieldTypo["Field Name Typo"]
    RecordErr --> WrongType["Wrong Field Type"]
    
    FieldTypo --> Suggest["Suggest Similar Fields<br>via Suggest.sort"]
    FieldMissing --> List["List Missing Fields"]
    WrongType --> Compare["Compare Expected vs Actual"]
    
    Suggest --> Format["Format Error Message<br>toNearbyRecord"]
    List --> Format
    Compare --> Format
```

Sources: [compiler/src/Reporting/Error/Type.hs:842-926](), [compiler/src/Reporting/Error/Type.hs:968-982]()

## Type Error Rendering

The compiler transforms type errors into readable reports through several steps:

1. **Error Detection**: Identifies the specific type error
2. **Context Collection**: Gathers information about where and why the error occurred
3. **Code Extraction**: Retrieves the relevant source code
4. **Type Comparison**: Formats the expected and actual types
5. **Hint Generation**: Adds helpful suggestions
6. **Report Assembly**: Combines all elements into a user-friendly report

Sources: [compiler/src/Reporting/Error/Type.hs:169-179](), [compiler/src/Reporting/Render/Code.hs:51-57]()

## Type Annotation Errors

Type annotation issues are handled separately from regular type errors:

```mermaid
flowchart TD
    Anno["Type Annotation Error"] --> Mismatch["Annotation/Definition Mismatch"]
    Anno --> RigidVar["Bad Rigid Type Variable"]
    Anno --> FlexSuper["Bad Type Constraint"]
    
    Mismatch --> Hint1["Hint: Check argument count"]
    RigidVar --> Hint2["Hint: Make annotation more specific<br>or code more general"]
    FlexSuper --> Hint3["Hint: Type constraint violated"]
```

Sources: [compiler/src/Reporting/Error/Type.hs:523-642](), [compiler/src/Reporting/Error/Canonicalize.hs:150-168]()

## Type Checker Integration

The type checker interacts with other parts of the compiler:

```mermaid
flowchart TD
    TypeChecker["Type Checker"] --> ErrorReporter["Type Error Reporter<br>Reporting/Error/Type.hs"]
    TypeChecker --> TypeLocalizer["Type Localizer<br>Render/Type/Localizer"]
    TypeChecker --> CodeRenderer["Code Renderer<br>Render/Code.hs"]
    
    ErrorReporter --> DocGenerator["Doc Generator<br>Reporting/Doc.hs"]
    TypeLocalizer --> TypeRenderer["Type Renderer<br>Render/Type.hs"]
    
    DocGenerator --> UserMessage["User Error Message"]
    TypeRenderer --> UserMessage
    CodeRenderer --> UserMessage
```

Sources: [compiler/src/Reporting/Error/Type.hs:29-36](), [compiler/src/Reporting/Render/Type.hs:200-244]()

## Pattern Matching Type Errors

Pattern matching errors have specific handling:

```mermaid
flowchart TD
    Pattern["Pattern Type Error"] --> Context["Pattern Context<br>PContext"]
    Pattern --> Category["Pattern Category<br>PCategory"]
    
    Context --> Message["Context-Specific<br>Error Message"]
    Category --> Render["Category-Specific<br>Rendering"]
    
    Message --> Report["Pattern Error<br>Report"]
    Render --> Report
```

Sources: [compiler/src/Reporting/Error/Type.hs:110-135](), [compiler/src/Reporting/Error/Type.hs:186-271](), [compiler/src/Reporting/Error/Pattern.hs:23-196]()

## Conclusion

The type checking system in the Elm compiler is a sophisticated component that ensures type safety while providing detailed, helpful error messages. It balances technical accuracy with user-friendly guidance, helping programmers quickly identify and fix type-related issues.

The system handles a wide variety of type checking scenarios, from basic type mismatches to complex issues with records, pattern matching, and type constraints, all while maintaining Elm's commitment to clear, actionable error messages.

---

# Page: JavaScript Code Generation

# JavaScript Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/Generate/JavaScript.hs](compiler/src/Generate/JavaScript.hs)
- [compiler/src/Generate/JavaScript/Builder.hs](compiler/src/Generate/JavaScript/Builder.hs)
- [compiler/src/Generate/JavaScript/Expression.hs](compiler/src/Generate/JavaScript/Expression.hs)
- [compiler/src/Generate/JavaScript/Name.hs](compiler/src/Generate/JavaScript/Name.hs)

</details>



This page documents the JavaScript code generation phase of the Elm compiler, which is the final stage in the compilation pipeline. This subsystem takes an optimized abstract syntax tree (AST) and produces executable JavaScript code. This transformation happens after the parsing and type checking phases ([Type Checking](#2.2)), and makes the compiler's output ready for execution in browsers or Node.js environments.

## Overview

The JavaScript generation system handles:
- Transforming Elm's optimized AST into valid JavaScript code
- Properly resolving and including dependencies
- Managing name conversions between Elm and JavaScript
- Applying optimizations for core functions
- Handling special cases like cyclic references and kernel code
- Supporting both development and production modes

```mermaid
flowchart TD
    OptAST["Optimized AST"] --> Generator["generate"]
    Generator --> Dependencies["Add Dependencies<br>addGlobal/addGlobalHelp"]
    Dependencies --> JSExpr["Generate JS Expressions<br>Expression.generate"]
    JSExpr --> JSBuilder["Build JS Code<br>Builder.stmtToBuilder/exprToBuilder"]
    JSBuilder --> JSCode["JavaScript Code"]
    
    Mode["Mode (Dev/Prod)"] -.-> Generator
    StateTracking["State Tracking"] -.-> Dependencies
    NameGen["Name Generation"] -.-> JSExpr
```

Sources: [compiler/src/Generate/JavaScript.hs:43-53](), [compiler/src/Generate/JavaScript/Expression.hs:45-49]()

## Core Generation Pipeline

### The `generate` Function

The main entry point for JavaScript generation is the `generate` function in `Generate.JavaScript.hs`. It takes:
- A compilation mode (development or production)
- An optimized global graph (`Opt.GlobalGraph`)
- A map of main modules (`Mains`)

The function returns a `ByteString.Builder` containing the generated JavaScript.

```mermaid
flowchart TD
    Input["Input:<br>Mode, GlobalGraph, Mains"] --> Generate["generate"]
    Generate --> IIFE["Create IIFE<br>(Immediately Invoked Function Expression)"]
    IIFE --> AddFuncs["Add Helper Functions"]
    AddFuncs --> AddPerfNote["Add Performance Note<br>(in dev mode)"]
    AddPerfNote --> ProcessMains["Process Main Modules<br>addMain"]
    ProcessMains --> AddExports["Add Main Exports<br>toMainExports"]
    AddExports --> Output["Output: JavaScript Code"]
```

The generated JavaScript is wrapped in an immediately invoked function expression (IIFE) to avoid polluting the global scope.

Sources: [compiler/src/Generate/JavaScript.hs:43-53](), [compiler/src/Generate/JavaScript.hs:56-58]()

### State Management

During JavaScript generation, the system maintains state using the `State` data structure:

```
data State =
  State
    { _revKernels :: [B.Builder]
    , _revBuilders :: [B.Builder]
    , _seenGlobals :: Set.Set Opt.Global
    }
```

This tracks:
- List of kernel code snippets (in reverse order)
- List of regular code snippets (in reverse order)
- Set of globals that have already been processed

The state is built incrementally as the dependency graph is traversed, and is ultimately converted into a single JavaScript output.

Sources: [compiler/src/Generate/JavaScript.hs:150-155](), [compiler/src/Generate/JavaScript.hs:158-170]()

### Dependency Resolution

The compiler traverses the dependency graph to ensure all required definitions are included in the output. This process starts with the `addGlobal` function:

```mermaid
flowchart TD
    AddGlobal["addGlobal"] -->|"Check if seen"| SeenCheck{{"Already seen?"}}
    
    SeenCheck -->|"Yes"| ReturnState["Return current state"]
    SeenCheck -->|"No"| AddToSeen["Add to seen set"]
    
    AddToSeen --> AddGlobalHelp["addGlobalHelp"]
    AddGlobalHelp --> DependencyType{{"Definition type?"}}
    
    DependencyType -->|"Define"| ProcessDefine["Process regular definition"]
    DependencyType -->|"Ctor"| ProcessCtor["Process constructor"]
    DependencyType -->|"Link"| ProcessLink["Process linked global"]
    DependencyType -->|"Cycle"| ProcessCycle["Process cyclic definition"]
    DependencyType -->|"Kernel"| ProcessKernel["Process kernel code"]
    DependencyType -->|"Other"| ProcessOther["Process other definition types"]
    
    ProcessDefine --> AddDeps["Add dependencies"]
    ProcessCtor --> ReturnState2["Return updated state"]
    ProcessLink --> RecursiveCall["Recursive call to addGlobal"]
    ProcessCycle --> AddDeps
    ProcessKernel --> AddDeps
    ProcessOther --> AddDeps
    
    AddDeps --> ReturnState2
    RecursiveCall --> ReturnState2
```

This ensures that:
1. Every global is processed exactly once
2. All dependencies are included before they're needed
3. The order of definitions in the output respects dependencies

Sources: [compiler/src/Generate/JavaScript.hs:177-235]()

## Expression Generation

The `Expression.generate` function translates Elm expressions into JavaScript code. This is where the core of the transformation happens.

### Basic Expressions

Here's how basic Elm expressions are translated to JavaScript:

| Elm Expression | JavaScript Output |
|----------------|-------------------|
| `Bool true/false` | `true/false` |
| `Chr 'c'` | `'c'` (with special handling in dev mode) |
| `Str "text"` | `'text'` |
| `Int 42` | `42` |
| `Float 3.14` | `3.14` |
| `VarLocal name` | Local variable reference |
| `VarGlobal name` | Global variable reference (with name mangling) |
| `List [1,2,3]` | Call to list constructor with array |
| `Record {x=1, y=2}` | JavaScript object `{x: 1, y: 2}` |
| `Function args body` | JavaScript function |

Sources: [compiler/src/Generate/JavaScript/Expression.hs:50-197]()

### Control Flow

Control flow expressions receive special treatment:

```mermaid
flowchart TD
    ElmExpr["Elm Expression"] --> ExprType{{"Expression Type"}}
    
    ExprType -->|"If"| GenIf["Generate If Expression<br>- Convert branches<br>- Handle blocks vs. expressions"]
    ExprType -->|"Let"| GenLet["Generate Let Expression<br>- Define variables<br>- Generate body"]
    ExprType -->|"Case"| GenCase["Generate Case Expression<br>- Create switch statement<br>- Handle complex patterns"]
    
    GenIf --> CheckForm{{"Form?"}}
    CheckForm -->|"Expression form"| JSIf["JavaScript ternary:<br>cond ? then : else"]
    CheckForm -->|"Statement form"| JSIfStmt["JavaScript if-else:<br>if (cond) {...} else {...}"]
    
    GenLet --> JSLet["JavaScript variable declaration<br>and block"]
    
    GenCase --> JSSwitch["JavaScript switch statement<br>with clever pattern matching"]
```

Complex pattern matching in `case` expressions is transformed into efficient JavaScript code using a combination of `if` statements and `switch` statements.

Sources: [compiler/src/Generate/JavaScript/Expression.hs:126-139](), [compiler/src/Generate/JavaScript/Expression.hs:762-796](), [compiler/src/Generate/JavaScript/Expression.hs:827-868]()

### Core Library Optimizations

Many Elm core library functions are translated directly to JavaScript operators or inline code for efficiency:

| Elm Function | JavaScript Output |
|--------------|-------------------|
| `Basics.add a b` | `a + b` |
| `Basics.mul a b` | `a * b` |
| `Basics.eq a b` | `a === b` or utility function call |
| `Basics.not a` | `!a` |
| `Bitwise.and a b` | `a & b` |
| `Bitwise.shiftLeftBy n a` | `a << n` |
| `Tuple.first t` | `t.a` |

These optimizations significantly improve performance by avoiding unnecessary function calls.

Sources: [compiler/src/Generate/JavaScript/Expression.hs:386-407](), [compiler/src/Generate/JavaScript/Expression.hs:442-497](), [compiler/src/Generate/JavaScript/Expression.hs:502-544]()

## Name Generation

Elm identifiers must be transformed into valid JavaScript identifiers. This is handled by the `Name` module.

### Name Types and Transformations

```mermaid
flowchart TD
    ElmName["Elm Name"] --> NameType{{"Name Type"}}
    
    NameType -->|"Local"| LocalName["fromLocal<br>- Check reserved words<br>- Add '_' prefix if needed"]
    NameType -->|"Global"| GlobalName["fromGlobal<br>- Format: author$project$module$name"]
    NameType -->|"Kernel"| KernelName["fromKernel<br>- Format: _home_name"]
    NameType -->|"Cycle"| CycleName["fromCycle<br>- Format: home$cyclic$name"]
    
    LocalName --> JSName["JavaScript Name"]
    GlobalName --> JSName
    KernelName --> JSName
    CycleName --> JSName
```

The naming conventions ensure:
1. No conflicts with JavaScript reserved words
2. Globally unique identifiers across modules
3. Special handling for different types of definitions
4. Valid JavaScript syntax in all cases

Sources: [compiler/src/Generate/JavaScript/Name.hs:46-76](), [compiler/src/Generate/JavaScript/Name.hs:134-147]()

### Reserved Word Handling

JavaScript reserved words (like `if`, `function`, `class`) can't be used as identifiers. The Elm compiler handles this by prefixing them with an underscore when necessary.

```javascript
// Elm: let if = 5 in ...
// JavaScript:
var _if = 5;
// ...
```

Sources: [compiler/src/Generate/JavaScript/Name.hs:56-61](), [compiler/src/Generate/JavaScript/Name.hs:134-147]()

## JavaScript Builder

The JavaScript builder subsystem provides a structured way to generate JavaScript code with proper formatting.

### Builder Structure

The builder uses a set of data types to represent JavaScript syntax:

```mermaid
flowchart TD
    JSBuilder["JavaScript Builder"] --> Expr["Expr<br>- Literals (String, Number, etc.)<br>- Containers (Array, Object)<br>- Operations (Call, Infix, etc.)"]
    
    JSBuilder --> Stmt["Stmt<br>- Control flow (If, Switch, etc.)<br>- Declarations (Var, Function)<br>- Other (Return, Break, etc.)"]
    
    JSBuilder --> Operators["Operators<br>- InfixOp (+, -, *, etc.)<br>- PrefixOp (!, -, ~)"]
    
    Expr --> ToBuilder["exprToBuilder"]
    Stmt --> ToBuilder2["stmtToBuilder"]
    
    ToBuilder --> JSText["JavaScript Text"]
    ToBuilder2 --> JSText
```

This approach ensures:
1. Proper indentation and formatting
2. Correct operator precedence
3. Clean and readable output code

Sources: [compiler/src/Generate/JavaScript/Builder.hs:44-61](), [compiler/src/Generate/JavaScript/Builder.hs:74-89](), [compiler/src/Generate/JavaScript/Builder.hs:101-126]()

### Code and Expression Types

The `Code` data type bridges between expressions and statements:

```
data Code
    = JsExpr JS.Expr
    | JsBlock [JS.Stmt]
```

This allows the system to handle code that might need to be represented as either an expression or a block of statements, enabling flexible code generation.

Sources: [compiler/src/Generate/JavaScript/Expression.hs:204-248]()

## Special Cases

### Cyclic Dependencies

Elm allows for cyclic dependencies between definitions, which requires special handling during code generation:

```mermaid
flowchart TD
    Cycle["Cycle Definition"] --> GenFuncs["Generate Regular Functions"]
    GenFuncs --> GenSafeCycles["Generate Safe Cycles<br>(Functions returning initial values)"]
    GenSafeCycles --> GenRealCycles["Generate Real Cycles<br>(Functions updating references)"]
    GenRealCycles --> AddErrorHandling["Add Error Handling<br>(in dev mode)"]
```

When the compiler encounters mutually recursive definitions, it generates:
1. Function definitions first
2. "Safe" versions that return initial values
3. Code to update references once all definitions are available
4. Error detection for infinite recursion in development mode

Sources: [compiler/src/Generate/JavaScript.hs:274-337]()

### Kernel Code

Kernel code is native JavaScript included directly in Elm packages. It's processed differently:

```mermaid
flowchart TD
    KernelChunks["Kernel Chunks"] --> ProcessChunks["Process Each Chunk"]
    
    ProcessChunks --> ChunkType{{"Chunk Type"}}
    
    ChunkType -->|"JS"| DirectJS["Include JavaScript directly"]
    ChunkType -->|"ElmVar"| ElmVar["Convert Elm variable"]
    ChunkType -->|"JsVar"| JsVar["Convert JS variable"]
    ChunkType -->|"ElmField"| ElmField["Convert field access"]
    ChunkType -->|"Debug/Prod"| ModeCheck["Check compilation mode"]
    
    DirectJS --> Result["Combined JavaScript"]
    ElmVar --> Result
    JsVar --> Result
    ElmField --> Result
    ModeCheck -->|"Matching mode"| Include["Include code"]
    ModeCheck -->|"Non-matching"| Exclude["Replace with _UNUSED"]
    
    Include --> Result
    Exclude --> Result
```

Kernel code allows for mode-specific chunks that only execute in development or production mode.

Sources: [compiler/src/Generate/JavaScript.hs:344-386]()

### Main Exports

The final JavaScript exports the Elm program's entry points:

```mermaid
flowchart TD
    Mains["Main Modules"] --> BuildTrie["Build Export Trie"]
    BuildTrie --> GenerateExports["Generate Exports"]
    GenerateExports --> Output["JavaScript Object<br>{init: function...}"]
```

The exports provide JavaScript access to Elm's functionality, particularly the `init` function that starts the Elm program.

Sources: [compiler/src/Generate/JavaScript.hs:504-540](), [compiler/src/Generate/JavaScript/Expression.hs:1037-1070]()

## Development vs. Production Mode

The JavaScript generator supports two modes that affect the output:

| Feature | Development Mode | Production Mode |
|---------|------------------|-----------------|
| Performance note | Includes warning about optimization | None |
| Constructor tags | String names (`"Just"`) | Integer codes |
| Debug code | Included | Excluded or replaced with `_UNUSED` |
| Error messages | Detailed with helpful links | Minimal |
| Enum values | Constructor functions | Plain integers |

This allows for a better development experience while still providing optimized production code.

Sources: [compiler/src/Generate/JavaScript.hs:61-75](), [compiler/src/Generate/JavaScript/Expression.hs:80-86](), [compiler/src/Generate/JavaScript/Expression.hs:264-275]()

## Summary

The JavaScript code generation phase transforms Elm's optimized AST into valid, efficient JavaScript code that can run in browsers or Node.js environments. It handles a wide range of Elm language features, optimizes core functions, manages name conversions, and provides different outputs for development and production.

This system is the final step in the compilation pipeline, producing the JavaScript code that users will ultimately deploy in their applications.

---

# Page: UTF-8 and Name Handling

# UTF-8 and Name Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/Data/Name.hs](compiler/src/Data/Name.hs)
- [compiler/src/Data/Utf8.hs](compiler/src/Data/Utf8.hs)
- [compiler/src/Elm/Float.hs](compiler/src/Elm/Float.hs)
- [compiler/src/Elm/String.hs](compiler/src/Elm/String.hs)
- [compiler/src/Parse/Variable.hs](compiler/src/Parse/Variable.hs)
- [elm.cabal](elm.cabal)

</details>



This document describes how the Elm compiler handles UTF-8 encoding for identifiers, strings, and other textual elements. It covers the core UTF-8 data structures, name handling mechanisms, and how variable names are parsed and processed within the compiler.

## Core UTF-8 Implementation

The Elm compiler implements its own UTF-8 handling through the `Data.Utf8` module, which provides an efficient representation and operations for UTF-8 encoded text.

### UTF-8 Data Structure

The foundation of UTF-8 handling is the `Utf8` type:

```mermaid
graph TD
    A["Utf8 tipe"] --> B["ByteArray# (Raw bytes)"]
    A -.-> C["tipe (Phantom type)"]
    
    C --> C1["ELM_NAME (for identifiers)"]
    C --> C2["ELM_STRING (for strings)"]
    C --> C3["ELM_FLOAT (for numeric literals)"]
    
    B --> D["UTF-8 encoded bytes"]
```

The `Utf8` type is a wrapper around a raw `ByteArray#` containing UTF-8 encoded bytes. It uses a phantom type parameter to provide type safety for different uses of UTF-8 strings:

Sources: [compiler/src/Data/Utf8.hs:75-76]()

### UTF-8 Operations

The `Data.Utf8` module provides numerous operations for working with UTF-8 data:

```mermaid
flowchart TD
    subgraph "Utf8 Operations"
        A1["Creation"] --> B1["fromChars: [Char] → Utf8"]
        A1 --> B2["fromPtr: Ptr → Utf8"]
        
        A2["Conversion"] --> C1["toChars: Utf8 → [Char]"]
        A2 --> C2["toBuilder: Utf8 → Builder"]
        
        A3["Manipulation"] --> D1["contains: Word8 → Utf8 → Bool"]
        A3 --> D2["startsWith: Utf8 → Utf8 → Bool"]
        A3 --> D3["split: Word8 → Utf8 → [Utf8]"]
        A3 --> D4["join: Word8 → [Utf8] → Utf8"]
        
        A4["Binary"] --> E1["getUnder256/putUnder256"]
        A4 --> E2["getVeryLong/putVeryLong"]
    end
```

Sources: [compiler/src/Data/Utf8.hs:4-34]()

### UTF-8 Character Handling

The Elm compiler includes specialized functions for handling multi-byte UTF-8 sequences. UTF-8 is a variable-width encoding that uses 1 to 4 bytes per character:

```mermaid
flowchart TD
    A["UTF-8 Character"] --> B["Byte Width Detection"]
    
    B --> C1["1 byte (0x00-0x7F)"]
    B --> C2["2 bytes (0xC0-0xDF)"]
    B --> C3["3 bytes (0xE0-0xEF)"]
    B --> C4["4 bytes (0xF0-0xF7)"]
    
    C1 --> D1["ASCII Character"]
    C2 --> D2["chr2 function"]
    C3 --> D3["chr3 function"]
    C4 --> D4["chr4 function"]
```

The compiler includes specialized decoders (`chr2`, `chr3`, `chr4`) for multi-byte UTF-8 sequences:

Sources: [compiler/src/Data/Utf8.hs:368-407]()

## Name Handling

Names (identifiers) in Elm are represented using the `Data.Name` module. The `Name` type is defined as a UTF-8 string with a specific phantom type:

```haskell
type Name = Utf8.Utf8 ELM_NAME
```

Sources: [compiler/src/Data/Name.hs:66-67]()

### Name Operations

The `Data.Name` module provides operations for working with names:

```mermaid
flowchart LR
    subgraph "Name Operations"
        A1["Conversion"] --> B1["toChars: Name → [Char]"]
        A1 --> B2["toBuilder: Name → Builder"]
        A1 --> B3["toElmString: Name → String"]
        
        A2["Creation"] --> C1["fromChars: [Char] → Name"]
        A2 --> C2["fromPtr: Ptr → Name"]
        A2 --> C3["fromVarIndex: Int → Name"]
        A2 --> C4["fromTypeVariable: Name → Int → Name"]
        A2 --> C5["fromManyNames: [Name] → Name"]
        
        A3["Analysis"] --> D1["hasDot: Name → Bool"]
        A3 --> D2["splitDots: Name → [Name]"]
        A3 --> D3["isKernel: Name → Bool"]
        A3 --> D4["isNumberType: Name → Bool"]
    end
```

Sources: [compiler/src/Data/Name.hs:4-33]()

### Special Name Types

The compiler recognizes special types of names:

1. **Kernel names**: Names that start with "Elm.Kernel." prefix
2. **Type class names**: Special handling for "number", "comparable", "appendable", etc.
3. **Predefined names**: Common names like "Int", "Float", "List", etc. are predefined as constants

```mermaid
flowchart TD
    subgraph "Special Name Types"
        A1["Kernel Names"] --> B1["isKernel: Name → Bool"]
        A1 --> B2["getKernel: Name → Name"]
        
        A2["Type Classes"] --> C1["isNumberType: Name → Bool"]
        A2 --> C2["isComparableType: Name → Bool"]
        A2 --> C3["isAppendableType: Name → Bool"]
        
        A3["Predefined Names"] --> D1["int, float, bool, char, string"]
        A3 --> D2["maybe, result, list, array, dict"]
        A3 --> D3["cmd, sub, task, platform"]
    end
```

Sources: [compiler/src/Data/Name.hs:161-174](), [compiler/src/Data/Name.hs:433-610]()

## Variable Parsing with UTF-8 Support

The `Parse.Variable` module handles parsing of variables with full UTF-8 support. It differentiates between uppercase and lowercase identifiers and handles module names and qualified variables.

```mermaid
flowchart TD
    subgraph "Variable Parsing"
        A1["Identifier Types"] --> B1["lower: Parser Name"]
        A1 --> B2["upper: Parser Name"]
        A1 --> B3["moduleName: Parser Name"]
        A1 --> B4["foreignUpper: Parser Upper"]
        
        A2["Character Width"] --> C1["getUpperWidth: determines byte width of uppercase letter"]
        A2 --> C2["getLowerWidth: determines byte width of lowercase letter"]
        A2 --> C3["getInnerWidth: determines byte width of inner character"]
        
        A3["Character Chomping"] --> D1["chompUpper: consumes uppercase identifier"]
        A3 --> D2["chompLower: consumes lowercase identifier"]
        A3 --> D3["chompInnerChars: consumes remaining identifier characters"]
    end
```

Sources: [compiler/src/Parse/Variable.hs:4-15]()

### UTF-8 Character Classification

The variable parser includes functions to classify and handle UTF-8 characters:

1. For ASCII characters, direct byte comparisons are used:
   - Uppercase letters: 0x41 (`A`) to 0x5A (`Z`)
   - Lowercase letters: 0x61 (`a`) to 0x7A (`z`)
   - Digits: 0x30 (`0`) to 0x39 (`9`)
   - Underscore: 0x5F (`_`)

2. For non-ASCII characters, the proper UTF-8 sequence is decoded and the `Char.isUpper`, `Char.isLower`, or `Char.isAlpha` functions are used to determine character class.

Sources: [compiler/src/Parse/Variable.hs:261-336]()

## String and UTF-8 Interaction

The Elm compiler uses the UTF-8 infrastructure for both names (identifiers) and strings. The `Elm.String` module defines the String type:

```haskell
type String = Utf8.Utf8 ELM_STRING
```

Sources: [compiler/src/Elm/String.hs:29-30]()

### String Creation from Chunks

The `Elm.String` module provides a mechanism to create strings from different chunks:

```haskell
data Chunk
  = Slice (Ptr Word8) Int
  | Escape Word8
  | CodePoint Int
```

This allows creating strings from:
- Raw byte slices (`Slice`)
- Escape sequences (`Escape`)
- Unicode code points (`CodePoint`)

Sources: [compiler/src/Elm/String.hs:55-58]()

## UTF-8 Flow Through the Compiler

The following diagram illustrates how UTF-8 text flows through the Elm compiler pipeline:

```mermaid
flowchart TD
    A["Elm Source Code (UTF-8)"] --> B["Parse.Variable"]
    
    B --> C1["Names (Data.Name)"]
    B --> C2["Strings (Elm.String)"]
    
    C1 --> D["Type Checking"]
    C2 --> D
    
    D --> E["Code Generation"]
    E --> F["JavaScript Output"]
    
    subgraph "UTF-8 Handling"
        G["Data.Utf8"] -.supports.-> B
        G -.supports.-> C1
        G -.supports.-> C2
    end
```

## Performance Considerations

The Elm compiler's UTF-8 implementation is optimized for performance:

1. **Unboxed types**: It uses unboxed GHC primitives (`ByteArray#`, `MutableByteArray#`) for efficient memory representation.

2. **Minimal conversions**: It avoids unnecessary conversions between UTF-8 and other encodings.

3. **Direct byte manipulation**: For ASCII range characters, it performs direct byte comparisons instead of decoding.

4. **Variable width handling**: It efficiently handles UTF-8's variable-width encoding with specialized functions.

5. **Phantom types**: It uses phantom types to ensure type safety without runtime overhead.

Sources: [compiler/src/Data/Utf8.hs:563-618](), [compiler/src/Data/Name.hs:390-426]()

## Name Creation Examples

Below are examples of how different types of names are created and handled:

| Function | Purpose | Example |
|----------|---------|---------|
| `fromChars` | Create name from characters | `fromChars "main"` |
| `fromVarIndex` | Generate unique variable name | `fromVarIndex 5` → `"_v5"` |
| `fromTypeVariable` | Generate type variable | `fromTypeVariable "a" 1` → `"a1"` |
| `fromTypeVariableScheme` | Generate scheme variable | `fromTypeVariableScheme 0` → `"a"` |
| `fromManyNames` | Combine multiple names | `fromManyNames ["x","y"]` → `"_M$x"` |

Sources: [compiler/src/Data/Name.hs:198-336]()

## UTF-8 in Elm's Source Code

When writing Elm source code, developers can use Unicode characters in:

1. **Variable names**: Both lowercase and uppercase identifiers can contain non-ASCII letters
2. **Strings**: String literals can contain any valid UTF-8 sequences
3. **Comments**: Comments can contain any UTF-8 characters

The compiler's UTF-8 handling ensures that all of these use cases are properly supported across the entire compilation pipeline.

---

# Page: Build and Package Management

# Build and Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/src/Build.hs](builder/src/Build.hs)
- [builder/src/Deps/Bump.hs](builder/src/Deps/Bump.hs)
- [builder/src/Elm/Details.hs](builder/src/Elm/Details.hs)
- [builder/src/Elm/Outline.hs](builder/src/Elm/Outline.hs)
- [builder/src/Generate.hs](builder/src/Generate.hs)
- [builder/src/Reporting/Exit.hs](builder/src/Reporting/Exit.hs)
- [builder/src/Stuff.hs](builder/src/Stuff.hs)
- [terminal/src/Bump.hs](terminal/src/Bump.hs)
- [terminal/src/Develop.hs](terminal/src/Develop.hs)
- [terminal/src/Develop/Generate/Help.hs](terminal/src/Develop/Generate/Help.hs)
- [terminal/src/Develop/Generate/Index.hs](terminal/src/Develop/Generate/Index.hs)
- [terminal/src/Develop/Socket.hs](terminal/src/Develop/Socket.hs)
- [terminal/src/Develop/StaticFiles.hs](terminal/src/Develop/StaticFiles.hs)
- [terminal/src/Develop/StaticFiles/Build.hs](terminal/src/Develop/StaticFiles/Build.hs)
- [terminal/src/Diff.hs](terminal/src/Diff.hs)
- [terminal/src/Install.hs](terminal/src/Install.hs)
- [terminal/src/Make.hs](terminal/src/Make.hs)
- [terminal/src/Publish.hs](terminal/src/Publish.hs)
- [terminal/src/Repl.hs](terminal/src/Repl.hs)

</details>



This document explains the build system and package management infrastructure in Elm, covering how Elm projects are configured, built, and how dependencies are managed. For information about the actual compilation pipeline that transforms Elm code to JavaScript, see [Compilation Pipeline](#2).

## Overview

The build and package management system in Elm handles several core responsibilities:

1. Reading and interpreting project configuration (`elm.json`)
2. Resolving and managing dependencies between packages
3. Building projects by compiling Elm modules in the correct order
4. Installing, publishing, and versioning packages

This infrastructure provides the foundation for the `elm make`, `elm install`, `elm publish`, and other CLI commands that developers use to work with Elm projects.

```mermaid
flowchart TD
    elmjson["elm.json"] --> Outline["Outline\n(Project Configuration)"]
    Outline --> Details["Details\n(Validated Project)"]
    Details --> Build["Build Process"]
    
    Registry["Package Registry"] --> Solver["Dependency Solver"]
    Solver --> Details
    
    Build -->|"Produces"| elmi["*.elmi\n(Interfaces)"]
    Build --> |"Produces"| elmo["*.elmo\n(Objects)"]
    Build --> |"Produces"| JS["JavaScript Output"]
    
    Details --> |"Used by"| Make["elm make"]
    Details --> |"Used by"| Install["elm install"]
    Details --> |"Used by"| Publish["elm publish"]
    Details --> |"Used by"| Bump["elm bump"]
    Details --> |"Used by"| REPL["elm repl"]
```

Sources: builder/src/Build.hs, builder/src/Elm/Details.hs, terminal/src/Make.hs, terminal/src/Install.hs, terminal/src/Publish.hs

## Project Configuration

Elm projects are configured via an `elm.json` file that defines the project structure, dependencies, and other metadata. The file is parsed and represented internally by the `Outline` type.

### Application vs Package Projects

Elm supports two types of projects:

```mermaid
classDiagram
    class "Outline" {
        App AppOutline
        Pkg PkgOutline
    }
    
    class "AppOutline" {
        _app_elm_version: Version
        _app_source_dirs: List[SrcDir]
        _app_deps_direct: Map[Name, Version]
        _app_deps_indirect: Map[Name, Version]
        _app_test_direct: Map[Name, Version]
        _app_test_indirect: Map[Name, Version]
    }
    
    class "PkgOutline" {
        _pkg_name: Name
        _pkg_summary: String
        _pkg_license: License
        _pkg_version: Version
        _pkg_exposed: Exposed
        _pkg_deps: Map[Name, Constraint]
        _pkg_test_deps: Map[Name, Constraint]
        _pkg_elm_version: Constraint
    }
    
    Outline --> "1" AppOutline : contains
    Outline --> "1" PkgOutline : contains
```

Sources: builder/src/Elm/Outline.hs:48-74

#### Application Projects

Application projects (`type: "application"`) are meant for Elm applications that will be compiled to JavaScript and run in a browser or Node.js. Key features:

- List dependencies with exact versions
- Distinguish between direct and indirect dependencies
- Store source code in one or more source directories
- Not publishable to the Elm package registry

Example `elm.json` for an application:

```json
{
  "type": "application",
  "source-directories": ["src"],
  "elm-version": "0.19.1",
  "dependencies": {
    "direct": {
      "elm/core": "1.0.5",
      "elm/html": "1.0.0"
    },
    "indirect": {
      "elm/virtual-dom": "1.0.2"
    }
  },
  "test-dependencies": {
    "direct": {},
    "indirect": {}
  }
}
```

Sources: builder/src/Elm/Outline.hs:53-61, builder/src/Elm/Outline.hs:286-294

#### Package Projects

Package projects (`type: "package"`) are meant for reusable libraries that can be published to the Elm package registry. Key features:

- List dependencies with version constraints rather than exact versions
- Expose specific modules for other packages to use
- Require a license, summary, and semantic versioning
- Source code must be in a `src` directory

Example `elm.json` for a package:

```json
{
  "type": "package",
  "name": "author/package",
  "summary": "A useful package for Elm",
  "license": "BSD-3-Clause",
  "version": "1.0.0",
  "exposed-modules": ["Module1", "Module2"],
  "elm-version": "0.19.0 <= v < 0.20.0",
  "dependencies": {
    "elm/core": "1.0.0 <= v < 2.0.0"
  },
  "test-dependencies": {}
}
```

Sources: builder/src/Elm/Outline.hs:64-74, builder/src/Elm/Outline.hs:295-307

## The Build System

The build system is responsible for compiling Elm modules in the correct order, managing dependencies, and producing the final JavaScript output.

### Build Process Flow

```mermaid
flowchart TD
    Start["Start Build"] --> ReadConfig["Read elm.json\n(Outline.read)"]
    ReadConfig --> ValidateConfig["Validate Project\n(Details.load)"]
    ValidateConfig --> Crawling["Module Crawling\n(Build.fromPaths/fromExposed)"]
    Crawling --> CheckCycles["Check for Cycles\n(checkForCycles)"]
    CheckCycles --> CompileModules["Compile Modules\n(compile)"]
    CompileModules --> WriteArtifacts["Write Artifacts\n(writeDetails)"]
    WriteArtifacts --> End["End Build"]
```

Sources: builder/src/Build.hs:137-187, builder/src/Build.hs:612-633, builder/src/Build.hs:702-768

### Key Components

#### The Build Module

The `Build` module (`builder/src/Build.hs`) is the heart of the build system. It provides two main entry points:

- `fromExposed`: Builds a package by compiling its exposed modules
- `fromPaths`: Builds an application by compiling specific entry point modules

Both functions follow a similar process:
1. Crawl the module dependency graph
2. Check for dependency cycles
3. Compile modules in the correct order
4. Write built artifacts to disk

Sources: builder/src/Build.hs:137-164, builder/src/Build.hs:188-220, builder/src/Build.hs:268-334

#### The Module Crawling Process

Module crawling is how the compiler discovers all modules to compile. Starting from entry points (exposed modules for packages, or specific modules for applications), it:

1. Finds each module file on disk
2. Parses the module to extract imports
3. Recursively crawls imported modules
4. Identifies any import cycles or missing modules

```mermaid
flowchart TD
    StartCrawl["Start Crawl"] --> FindFile["Find Module File"]
    FindFile --> ParseFile["Parse Module"]
    ParseFile --> ExtractImports["Extract Imports"]
    ExtractImports --> ForEachImport{For each import}
    ForEachImport --> |"Recurse"| FindFile
    ForEachImport --> |"Done"| BuildGraph["Build Dependency Graph"]
    BuildGraph --> DetectCycles["Detect Cycles"]
    DetectCycles --> EndCrawl["End Crawl"]
```

Sources: builder/src/Build.hs:268-334, builder/src/Build.hs:612-650

#### Compilation Phase

After crawling, the build system compiles modules starting from those with no dependencies, and works up the dependency graph:

1. Check if a module's dependencies are compiled
2. If dependencies have changed, recompile the module
3. Otherwise, use the cached version if available
4. Write compiled artifacts to disk

Sources: builder/src/Build.hs:366-482, builder/src/Build.hs:702-738

#### Build Artifacts

The build process generates several types of files:

| File Extension | Description | Location |
|----------------|-------------|----------|
| `.elmi` | Module interfaces (types, exposed values) | `elm-stuff/{compiler-version}/` |
| `.elmo` | Optimized module objects | `elm-stuff/{compiler-version}/` |
| `d.dat` | Project details | `elm-stuff/{compiler-version}/` |
| `i.dat` | Interface cache | `elm-stuff/{compiler-version}/` |
| `o.dat` | Object cache | `elm-stuff/{compiler-version}/` |

Sources: builder/src/Stuff.hs:38-84

## Dependency Management

Elm has a sophisticated dependency management system that handles package resolution, installation, and version compatibility.

### Dependency Resolution Process

```mermaid
flowchart TD
    Start["Dependency Resolution"] --> ReadElmJson["Read elm.json"]
    ReadElmJson --> GetConstraints["Extract Dependency Constraints"]
    GetConstraints --> CheckRegistry["Query Package Registry"]
    CheckRegistry --> SolveDeps["Solve Dependencies\n(Solver.verify)"]
    SolveDeps --> CheckCache["Check Package Cache"]
    CheckCache --> MissingPkgs{Missing Packages?}
    MissingPkgs --> |"Yes"| DownloadPkgs["Download Packages"]
    MissingPkgs --> |"No"| UpdateElmJson["Update elm.json"]
    DownloadPkgs --> UpdateElmJson
    UpdateElmJson --> End["End Resolution"]
```

Sources: builder/src/Elm/Details.hs:214-296, terminal/src/Install.hs:125-144

### Key Components

#### Details and ValidOutline

The `Details` type represents a fully validated project with its dependencies resolved. It's built from an `Outline` through the validation process in `Details.load`.

```mermaid
classDiagram
    class "Details" {
        _outlineTime: File.Time
        _outline: ValidOutline
        _buildID: BuildID
        _locals: Map[ModuleName, Local]
        _foreigns: Map[ModuleName, Foreign]
        _extras: Extras
    }
    
    class "ValidOutline" {
        ValidApp(NE.List SrcDir)
        ValidPkg(Name, [ModuleName], Map[Name, Version])
    }
    
    Details --> "1" ValidOutline : contains
```

Sources: builder/src/Elm/Details.hs:67-85

#### Package Installation

The `Install` module (`terminal/src/Install.hs`) handles the `elm install` command, which:

1. Parses the package name to install
2. Resolves the package and its dependencies
3. Updates the `elm.json` file with the new dependencies
4. Verifies that the updated project builds correctly

Sources: terminal/src/Install.hs:53-63, terminal/src/Install.hs:125-144

#### Dependency Solver

The dependency solver resolves version constraints to determine compatible sets of packages. For applications, it uses a constraint solver to find a valid set of package versions that satisfies all constraints.

Sources: builder/src/Elm/Details.hs:214-296, terminal/src/Install.hs:188-206

## Package Publishing

Elm has a strict package publication process to maintain quality and compatibility.

### Publication Process

```mermaid
flowchart TD
    Start["elm publish"] --> ReadOutline["Read elm.json"]
    ReadOutline --> ValidatePkg["Validate Package\n(verifyVersion, verifyReadme, etc.)"]
    ValidatePkg --> BuildPkg["Build Package\n(verifyBuild)"]
    BuildPkg --> ComputeVersion["Compute Version\n(getDocs + diff + bump)"]
    ComputeVersion --> VerifyGitTag["Verify Git Tag"]
    VerifyGitTag --> VerifyNoChanges["Verify No Local Changes"]
    VerifyNoChanges --> VerifyDownload["Verify Download & Build"]
    VerifyDownload --> Register["Register Package\n(register)"]
    Register --> End["Success!"]
```

Sources: terminal/src/Publish.hs:87-112, terminal/src/Publish.hs:222-241, terminal/src/Publish.hs:337-382

### Key Components

#### Package Validation

Before publication, a package undergoes extensive validation:

- Has a README.md with at least 300 bytes
- Has a LICENSE file
- Has a valid summary under 80 characters
- Has at least one exposed module
- Builds successfully with no errors
- Has semantic versioning consistent with API changes

Sources: terminal/src/Publish.hs:138-158, terminal/src/Publish.hs:337-354

#### Version Bumping

The `Bump` module (`terminal/src/Bump.hs`) calculates the appropriate version bump (major, minor, or patch) based on API changes:

- MAJOR: Breaking changes to the API
- MINOR: New functionality, no breaking changes
- PATCH: Bug fixes, no API changes

The `Diff` module (`terminal/src/Diff.hs`) compares package versions to detect API changes:

Sources: terminal/src/Bump.hs:119-148, terminal/src/Diff.hs:196-236, builder/src/Deps/Bump.hs:17-37

## Development Tools

The build and package management system supports several development tools:

### REPL (Read-Eval-Print Loop)

The REPL (implemented in `Repl.hs`) provides an interactive environment for evaluating Elm expressions:

1. Maintains a state of imported modules and defined values
2. Compiles user input on-the-fly
3. Executes compiled code through a JavaScript interpreter

Sources: terminal/src/Repl.hs:83-112, terminal/src/Repl.hs:446-534

### Elm Reactor

The development server (`Develop.hs`) provides:

1. A web server for viewing Elm files and projects
2. Automatic compilation of Elm files when viewed
3. A project dashboard showing available modules

Sources: terminal/src/Develop.hs:47-56, terminal/src/Develop.hs:136-166

## Caching System

Elm uses a sophisticated caching system to speed up builds:

### Package Cache

The package cache stores downloaded packages:

```
~/.elm/0.19.1/packages/{author}/{package}/{version}/
```

This allows packages to be reused across projects and avoids repeated downloads.

Sources: builder/src/Stuff.hs:142-154, builder/src/Elm/Details.hs:431-482

### Build Cache

The build cache stores compiled modules and artifacts:

```
{project}/elm-stuff/0.19.1/
```

The build system detects which modules need recompilation based on:
1. File modification times
2. Changes to dependencies
3. Build IDs that track when modules were last compiled or changed

Sources: builder/src/Stuff.hs:38-59, builder/src/Build.hs:97-106, builder/src/Build.hs:366-417

## Conclusion

The build and package management system in Elm is designed to provide a reliable, predictable, and user-friendly development experience. By handling dependency resolution, compilation, and caching in a structured way, it ensures that Elm projects are easy to build, share, and maintain.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/src/Build.hs](builder/src/Build.hs)
- [builder/src/Deps/Bump.hs](builder/src/Deps/Bump.hs)
- [builder/src/Elm/Details.hs](builder/src/Elm/Details.hs)
- [builder/src/Elm/Outline.hs](builder/src/Elm/Outline.hs)
- [builder/src/Generate.hs](builder/src/Generate.hs)
- [builder/src/Reporting/Exit.hs](builder/src/Reporting/Exit.hs)
- [builder/src/Stuff.hs](builder/src/Stuff.hs)
- [terminal/src/Bump.hs](terminal/src/Bump.hs)
- [terminal/src/Develop.hs](terminal/src/Develop.hs)
- [terminal/src/Develop/Generate/Help.hs](terminal/src/Develop/Generate/Help.hs)
- [terminal/src/Develop/Generate/Index.hs](terminal/src/Develop/Generate/Index.hs)
- [terminal/src/Develop/Socket.hs](terminal/src/Develop/Socket.hs)
- [terminal/src/Develop/StaticFiles.hs](terminal/src/Develop/StaticFiles.hs)
- [terminal/src/Develop/StaticFiles/Build.hs](terminal/src/Develop/StaticFiles/Build.hs)
- [terminal/src/Diff.hs](terminal/src/Diff.hs)
- [terminal/src/Install.hs](terminal/src/Install.hs)
- [terminal/src/Make.hs](terminal/src/Make.hs)
- [terminal/src/Publish.hs](terminal/src/Publish.hs)
- [terminal/src/Repl.hs](terminal/src/Repl.hs)

</details>



The Elm compiler's build system is responsible for compiling Elm source files into JavaScript. It handles module crawling, dependency resolution, compilation, and artifact generation. This page explains how the build system works and how it interacts with other parts of the Elm compiler.

For information about package management and dependencies, see [Dependency Solver](#3.3).

## Architecture Overview

The build system acts as the bridge between the user-facing interfaces (CLI commands, REPL, Reactor) and the core compiler functionality (parsing, type checking, code generation).

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["make, repl, reactor"]
        Terminal["install, publish, bump, diff"]
    end

    subgraph "Build System"
        Builder["Build.hs"]
        Details["Elm.Details.hs"]
        Stuff["Stuff.hs"]
    end

    subgraph "Compiler Pipeline"
        Parser["Parser"]
        TypeChecker["Type Checker"]
        Optimizer["Optimizer"]
        CodeGen["JS Generator"]
    end

    CLI --> Builder
    Terminal --> Builder
    Builder --> Parser
    Builder --> Details
    Builder --> Stuff
    Parser --> TypeChecker
    TypeChecker --> Optimizer
    Optimizer --> CodeGen
```

Sources: [builder/src/Build.hs:1-10](), [builder/src/Elm/Details.hs:1-10](), [builder/src/Stuff.hs:1-10](), [terminal/src/Make.hs:1-10]()

## Key Components

### Main Entry Points

The build system provides three main entry points for different use cases:

```mermaid
flowchart LR
    subgraph "Entry Points"
        fromExposed["fromExposed\nFor package builds"]
        fromPaths["fromPaths\nFor application builds"]
        fromRepl["fromRepl\nFor REPL sessions"]
    end

    subgraph "Build Pipeline"
        Crawl["Module Crawling"]
        Check["Dependency Checking"]
        Compile["Module Compilation"]
        Generate["Artifact Generation"]
    end

    fromExposed --> Crawl
    fromPaths --> Crawl
    fromRepl --> Crawl
    Crawl --> Check
    Check --> Compile
    Compile --> Generate
```

Sources: [builder/src/Build.hs:137-164](), [builder/src/Build.hs:188-220](), [builder/src/Build.hs:888-917]()

### Directory and File Management

The build system uses `Stuff.hs` to manage file paths and directories:

```mermaid
flowchart TD
    Root["Project Root"]
    ElmStuff["elm-stuff"]
    Details["details (d.dat)"]
    Interfaces["interfaces (i.dat)"]
    Objects["objects (o.dat)"]
    Modules["Module artifacts"]
    ElmHome["ELM_HOME"]
    Packages["packages"]

    Root --> ElmStuff
    ElmStuff --> Details
    ElmStuff --> Interfaces
    ElmStuff --> Objects
    ElmStuff --> Modules
    ElmHome --> Packages
```

Sources: [builder/src/Stuff.hs:38-84](), [builder/src/Stuff.hs:167-179]()

## Build Process

### 1. Environment Initialization

The build process begins by initializing the environment with project information:

```mermaid
flowchart TD
    A["Start Build"] --> B["Load elm.json"]
    B --> C["Create Environment"]
    C --> D["Parse Project Type"]
    D --> E["Determine Source Directories"]
    E --> F["Load Previous Build Details"]
```

Sources: [builder/src/Build.hs:77-87](), [builder/src/Elm/Details.hs:177-188]()

### 2. Module Crawling

After initialization, the build system crawls through modules to determine dependencies:

```mermaid
flowchart TD
    Start["Start Crawling"] --> CheckType{"Module Type?"}
    CheckType -->|"Local Module"| FindPath["Find Module Path"]
    CheckType -->|"Foreign Module"| LoadForeign["Load Foreign Interface"]
    CheckType -->|"Kernel Module"| LoadKernel["Load Kernel Code"]
    
    FindPath --> ReadFile["Read Module Source"]
    ReadFile --> ParseModule["Parse Module"]
    ParseModule --> ExtractDeps["Extract Dependencies"]
    ExtractDeps --> CrawlDeps["Crawl Dependencies"]
```

Sources: [builder/src/Build.hs:268-334](), [builder/src/Elm/Details.hs:571-586]()

### 3. Dependency Checking

The build system checks dependencies for cycles and ensures all dependencies can be resolved:

```mermaid
flowchart TD
    Start["Start Checking"] --> BuildGraph["Build Dependency Graph"]
    BuildGraph --> CheckCycles["Check for Cycles"]
    CheckCycles --> CheckDeps["Check Dependencies Status"]
    
    CheckDeps -->|"Changed"| NeedRebuild["Need Rebuild"]
    CheckDeps -->|"Same"| CanReuse["Can Reuse Cached"]
    CheckDeps -->|"Blocked"| Blocked["Dependency Blocked"]
    CheckDeps -->|"Not Found"| Missing["Missing Dependency"]
```

Sources: [builder/src/Build.hs:444-501](), [builder/src/Build.hs:612-650]()

### 4. Module Compilation

The system compiles modules that need updating:

```mermaid
flowchart TD
    Start["Start Compilation"] --> CheckCache["Check Cache Status"]
    CheckCache -->|"Need Rebuild"| Compile["Compile Module"]
    CheckCache -->|"Can Reuse"| LoadCache["Load Cached Interface"]
    
    Compile --> GenerateInterface["Generate Interface"]
    Compile --> GenerateObjects["Generate Objects"]
    Compile --> GenerateDocs["Generate Documentation"]
    
    GenerateInterface --> WriteInterface["Write Interface File"]
    GenerateObjects --> WriteObjects["Write Objects File"]
```

Sources: [builder/src/Build.hs:366-432](), [builder/src/Build.hs:702-734]()

### 5. Artifact Generation

Finally, the build system generates the final artifacts:

```mermaid
flowchart TD
    Start["Generate Artifacts"] --> GatherInterfaces["Gather Interfaces"]
    GatherInterfaces --> GatherObjects["Gather Objects"]
    GatherObjects --> GenerateJS["Generate JavaScript"]
    
    GenerateJS -->|"Debug Mode"| DebugJS["Debug JavaScript"]
    GenerateJS -->|"Dev Mode"| DevJS["Development JavaScript"]
    GenerateJS -->|"Prod Mode"| ProdJS["Production JavaScript"]
```

Sources: [builder/src/Generate.hs:50-84](), [terminal/src/Make.hs:95-118]()

## Artifacts

The build system produces several types of artifacts:

| Artifact | File Type | Purpose |
|----------|-----------|---------|
| Details | d.dat | Project details and build configuration |
| Interfaces | i.dat, .elmi | Module interfaces for type checking |
| Objects | o.dat, .elmo | Optimized code for JavaScript generation |
| JavaScript | .js | Generated JavaScript code |
| Documentation | .json | Package documentation |

Sources: [builder/src/Stuff.hs:43-51](), [builder/src/Build.hs:750-767]()

## Caching Mechanism

The build system uses a sophisticated caching mechanism to avoid unnecessary recompilation:

```mermaid
flowchart TD
    Start["Check Module"] --> FileDiff{"File Changed?"}
    FileDiff -->|"Yes"| Recompile["Recompile Module"]
    FileDiff -->|"No"| DepCheck{"Dependencies Changed?"}
    
    DepCheck -->|"Yes"| Recompile
    DepCheck -->|"No"| Reuse["Reuse Cached Version"]
    
    Recompile --> SaveCache["Save to Cache"]
    Reuse --> Done["Done"]
    SaveCache --> Done
```

Sources: [builder/src/Build.hs:284-290](), [builder/src/Elm/Details.hs:169-171]()

### Cache Invalidation

The system uses two key signals to detect when a module needs recompilation:

1. **Time Comparison**: Detects file saves and external changes by comparing file modification times.
2. **Build ID Tracking**: Uses a build ID system to track when interfaces change and propagate those changes to dependent modules.

Sources: [builder/src/Elm/Details.hs:86-97]()

## Error Handling

The build system uses a comprehensive error reporting system:

```mermaid
flowchart TD
    Error["Build Error"] --> Project{"Error Type"}
    
    Project -->|"Project Error"| PE["Project Problem"]
    Project -->|"Module Error"| ME["Module Problem"]
    
    PE --> Cycle["Dependency Cycle"]
    PE --> Missing["Missing Dependencies"]
    PE --> Load["Can't Load Dependencies"]
    
    ME --> Syntax["Syntax Error"]
    ME --> TypeCheck["Type Error"]
    ME --> Import["Import Error"]
    ME --> Docs["Documentation Error"]
```

Sources: [builder/src/Reporting/Exit.hs:574-597](), [builder/src/Build.hs:782-789]()

## Integration with Other Systems

### CLI Integration

The build system is invoked by the `elm make` command, which handles command-line arguments and output options:

```mermaid
flowchart TD
    Input["elm make command"] --> Parse["Parse Arguments"]
    Parse --> FindRoot["Find Project Root"]
    FindRoot --> LoadDetails["Load Project Details"]
    LoadDetails --> BuildTarget["Build Target"]
    BuildTarget -->|"HTML Output"| HTML["Generate HTML"]
    BuildTarget -->|"JS Output"| JS["Generate JS"]
    BuildTarget -->|"No Output"| Verify["Verify Only"]
```

Sources: [terminal/src/Make.hs:66-118]()

### Package Publishing

When publishing packages, the build system verifies that the package compiles correctly:

```mermaid
flowchart TD
    Publish["elm publish"] --> VerifyReadme["Verify README"]
    VerifyReadme --> VerifyLicense["Verify LICENSE"]
    VerifyLicense --> VerifyBuild["Verify Build"]
    VerifyBuild --> VerifyVersion["Verify Version"]
    VerifyVersion --> VerifyTag["Verify Git Tag"]
    VerifyTag --> VerifyZip["Verify Zip Build"]
    VerifyZip --> Register["Register Package"]
```

Sources: [terminal/src/Publish.hs:87-113](), [terminal/src/Publish.hs:171-188]()

## Build IDs and Change Tracking

The build system uses build IDs to track changes and determine when modules need to be recompiled:

```mermaid
flowchart TD
    Module["Module Changes"] --> UpdateTime["Update Time Stamp"]
    UpdateTime --> IncrementBuildID["Increment Build ID"]
    IncrementBuildID --> UpdateLastChange["Update Last Change"]
    UpdateLastChange --> UpdateDeps["Update Dependencies"]
    UpdateDeps --> PropagateChange["Propagate Change to Dependents"]
```

Sources: [builder/src/Elm/Details.hs:86-97](), [builder/src/Build.hs:725-733]()

## Key Data Structures

### Artifacts

The `Artifacts` data structure captures the result of a build:

```mermaid
classDiagram
    class Artifacts{
        _name: Pkg.Name
        _deps: Dependencies
        _roots: NE.List Root
        _modules: [Module]
    }
    
    class Module{
        Fresh: ModuleName + Interface + LocalGraph
        Cached: ModuleName + Bool + CachedInterface
    }
    
    class Root{
        Inside: ModuleName
        Outside: ModuleName + FilePath + LocalGraph
    }
    
    Artifacts --> "1..*" Root
    Artifacts --> "*" Module
```

Sources: [builder/src/Build.hs:170-182]()

### Build Environment and Status

The environment and status tracking system:

```mermaid
classDiagram
    class Env{
        _key: BKey
        _root: FilePath
        _project: ProjectType
        _srcDirs: [AbsoluteSrcDir]
        _buildID: BuildID
        _locals: Map ModuleName Local
        _foreigns: Map ModuleName Foreign
    }
    
    class Status{
        SCached: Local
        SChanged: Local + ByteString + Module + DocsNeed
        SBadImport: ImportProblem
        SBadSyntax: FilePath + Time + ByteString + Error
        SForeign: Pkg.Name
        SKernel
    }
    
    class Result{
        RNew: Local + Interface + LocalGraph + Docs
        RSame: Local + Interface + LocalGraph + Docs
        RCached: Bool + BuildID + CachedInterface
        RProblem: Error
        RForeign: Interface
        RKernel
    }
    
    Env --> "*" Status
    Status --> "*" Result
```

Sources: [builder/src/Build.hs:65-74](), [builder/src/Build.hs:246-253](), [builder/src/Build.hs:349-358]()

## Summary

The Elm build system provides a robust framework for compiling Elm code, with features for incremental compilation, dependency management, error reporting, and artifact generation. It works closely with other parts of the Elm ecosystem, including the package manager, REPL, and development server.

Sources: [builder/src/Build.hs:1-15](), [builder/src/Elm/Details.hs:1-15](), [builder/src/Stuff.hs:1-15]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/src/Build.hs](builder/src/Build.hs)
- [builder/src/Deps/Bump.hs](builder/src/Deps/Bump.hs)
- [builder/src/Elm/Details.hs](builder/src/Elm/Details.hs)
- [builder/src/Elm/Outline.hs](builder/src/Elm/Outline.hs)
- [builder/src/Generate.hs](builder/src/Generate.hs)
- [builder/src/Reporting/Exit.hs](builder/src/Reporting/Exit.hs)
- [builder/src/Stuff.hs](builder/src/Stuff.hs)
- [terminal/src/Bump.hs](terminal/src/Bump.hs)
- [terminal/src/Develop.hs](terminal/src/Develop.hs)
- [terminal/src/Develop/Generate/Help.hs](terminal/src/Develop/Generate/Help.hs)
- [terminal/src/Develop/Generate/Index.hs](terminal/src/Develop/Generate/Index.hs)
- [terminal/src/Develop/Socket.hs](terminal/src/Develop/Socket.hs)
- [terminal/src/Develop/StaticFiles.hs](terminal/src/Develop/StaticFiles.hs)
- [terminal/src/Develop/StaticFiles/Build.hs](terminal/src/Develop/StaticFiles/Build.hs)
- [terminal/src/Diff.hs](terminal/src/Diff.hs)
- [terminal/src/Install.hs](terminal/src/Install.hs)
- [terminal/src/Make.hs](terminal/src/Make.hs)
- [terminal/src/Publish.hs](terminal/src/Publish.hs)
- [terminal/src/Repl.hs](terminal/src/Repl.hs)

</details>



This document explains how Elm projects are configured using the `elm.json` file. The `elm.json` file is a critical component in any Elm project, as it defines the project's structure, dependencies, and metadata. Understanding this configuration is essential for developing, building, and publishing Elm applications and packages.

For information about the build system that uses this configuration, see [Build System](#3.1).
For information about dependency solving, see [Dependency Solver](#3.3).

## Project Types and Structure

Elm supports two distinct project types, each with its own configuration structure:

1. **Applications** - Projects that compile to executable programs
2. **Packages** - Reusable code libraries published to the Elm package registry

### Project Configuration Types

```mermaid
graph TD
    elmjson["elm.json"] --> ptype{"Project Type"}
    ptype -->|"type: application"| app["Application Configuration"]
    ptype -->|"type: package"| pkg["Package Configuration"]
    
    app --> appElmVer["elm-version: exact compiler version"]
    app --> appSrcDirs["source-directories: array of paths"]
    app --> appDeps["dependencies: 
    { direct: {pkg: version}, 
      indirect: {pkg: version} }"]
    app --> appTestDeps["test-dependencies:
    { direct: {pkg: version},
      indirect: {pkg: version} }"]
    
    pkg --> pkgName["name: author/project"]
    pkg --> pkgSummary["summary: package description"]
    pkg --> pkgLicense["license: type of license"]
    pkg --> pkgVersion["version: semver"]
    pkg --> pkgExposed["exposed-modules: 
    modules available to consumers"]
    pkg --> pkgDeps["dependencies: 
    {pkg: constraint}"]
    pkg --> pkgTestDeps["test-dependencies:
    {pkg: constraint}"]
    pkg --> pkgElmVer["elm-version: constraint"]
```

Sources: [builder/src/Elm/Outline.hs:48-84]()

## Application Configuration

Application projects are created with `elm init` and are meant to be compiled into HTML, JS, and CSS for end-users. The essential fields in an application's `elm.json` are:

| Field | Description | Type |
| ----- | ----------- | ---- |
| `type` | Must be `"application"` | String |
| `source-directories` | Directories containing Elm source files | Array of Strings |
| `elm-version` | Exact compiler version | String (e.g., "0.19.1") |
| `dependencies` | Required packages | Object with `direct` and `indirect` |
| `test-dependencies` | Packages needed for tests | Object with `direct` and `indirect` |

### Example Application Configuration

```json
{
    "type": "application",
    "source-directories": [
        "src"
    ],
    "elm-version": "0.19.1",
    "dependencies": {
        "direct": {
            "elm/browser": "1.0.2",
            "elm/core": "1.0.5",
            "elm/html": "1.0.0"
        },
        "indirect": {
            "elm/json": "1.1.3",
            "elm/time": "1.0.0",
            "elm/url": "1.0.0",
            "elm/virtual-dom": "1.0.2"
        }
    },
    "test-dependencies": {
        "direct": {
            "elm-explorations/test": "1.2.2"
        },
        "indirect": {
            "elm/random": "1.0.0"
        }
    }
}
```

Sources: [builder/src/Elm/Outline.hs:53-61](), [terminal/src/Install.hs:149-165]()

## Package Configuration

Package projects are libraries meant to be published and reused across multiple Elm applications. The essential fields in a package's `elm.json` are:

| Field | Description | Type |
| ----- | ----------- | ---- |
| `type` | Must be `"package"` | String |
| `name` | Package name in format `author/project` | String |
| `summary` | Short description (< 80 chars) | String |
| `license` | License identifier | String |
| `version` | Semantic version | String |
| `exposed-modules` | Modules available to users | Array or Object |
| `elm-version` | Compatible compiler version range | String (constraint) |
| `dependencies` | Required packages | Object mapping package names to constraints |
| `test-dependencies` | Packages needed for tests | Object mapping package names to constraints |

### Example Package Configuration

```json
{
    "type": "package",
    "name": "elm/http",
    "summary": "Make HTTP requests",
    "license": "BSD-3-Clause",
    "version": "2.0.0",
    "exposed-modules": [
        "Http"
    ],
    "elm-version": "0.19.0 <= v < 0.20.0",
    "dependencies": {
        "elm/core": "1.0.0 <= v < 2.0.0",
        "elm/json": "1.0.0 <= v < 2.0.0"
    },
    "test-dependencies": {
        "elm-explorations/test": "1.0.0 <= v < 2.0.0"
    }
}
```

Sources: [builder/src/Elm/Outline.hs:64-74](), [terminal/src/Publish.hs:93-114]()

## Project Configuration Processing Flow

The Elm compiler processes project configuration through several stages:

```mermaid
flowchart LR
    elmjson["elm.json file"] --> outline["Outline.read"]
    outline --> validation["Validation"]
    
    subgraph validation["Validation Process"]
        checkType["Check project type"] --> checkFields["Validate required fields"]
        checkFields --> checkSrcDirs["Validate source directories"]
        checkSrcDirs --> checkDeps["Check required dependencies"]
    end
    
    validation --> details["Details.load"]
    details --> solver["Dependency Solver"]
    solver --> artifacts["Generate build artifacts"]
```

Sources: [builder/src/Elm/Outline.hs:188-223](), [builder/src/Elm/Details.hs:177-223]()

## Source Directory Resolution

The `source-directories` field in an application project requires special handling to ensure directories exist and are properly resolved:

```mermaid
flowchart TD
    srcDirs["Source Directories in elm.json"] --> checkExists["Check directories exist"]
    checkExists -->|"Missing directories"| exitMissing["Exit.OutlineHasMissingSrcDirs"]
    checkExists -->|"All exist"| checkDups["Check for duplicates"]
    checkDups -->|"Duplicates found"| exitDups["Exit.OutlineHasDuplicateSrcDirs"]
    checkDups -->|"No duplicates"| valid["Valid source directories"]
    
    valid --> toAbsolute["Convert to absolute paths"]
    toAbsolute --> moduleSearch["Ready for module search"]
```

Sources: [builder/src/Elm/Outline.hs:226-262](), [builder/src/Build.hs:89-110]()

## Dependency Management

Dependencies in Elm projects are managed differently based on project type:

```mermaid
flowchart LR
    config["Dependencies in elm.json"] --> constraintType{"Project Type"}
    
    constraintType -->|"Application"| exactVers["Exact Versions 
    {pkg: version}"]
    constraintType -->|"Package"| constraints["Version Constraints
    {pkg: constraint}"]
    
    exactVers --> registry["Check package registry"]
    constraints --> registry
    
    registry --> solver["Dependency Solver 
    (Deps/Solver.hs)"]
    
    solver --> solution["Final Dependency Solution"]
    
    solution --> interfaces["Load Package Interfaces"]
    interfaces --> compile["Ready to Compile"]
```

Key differences in dependency specifications:

- **Applications** specify exact versions for direct and indirect dependencies
- **Packages** specify version constraints (e.g., "1.0.0 <= v < 2.0.0")

Sources: [builder/src/Elm/Details.hs:314-354](), [terminal/src/Install.hs:186-207](), [terminal/src/Install.hs:214-263]()

## Finding the Project Root

The Elm compiler locates the project by searching for an `elm.json` file in the current directory and parent directories:

```mermaid
flowchart TD
    start["Start in current directory"] --> find["Look for elm.json"]
    find -->|"Found"| success["Use this directory as project root"]
    find -->|"Not found"| parent["Move to parent directory"]
    parent --> check{"At filesystem root?"}
    check -->|"No"| find
    check -->|"Yes"| fail["No project found"]
```

Sources: [builder/src/Stuff.hs:100-116]()

## Exposed Modules Configuration

Packages require an `exposed-modules` field that can be structured in two ways:

1. **Flat list** - A simple array of all exposed module names
2. **Categorized** - An object where keys are category names and values are arrays of module names

Example of categorized exposed modules:

```json
"exposed-modules": {
    "Http": ["Http"],
    "Helpers": ["Http.Detailed", "Http.Progress"]
}
```

This structure helps organize modules by their purpose, which improves documentation and usability.

Sources: [builder/src/Elm/Outline.hs:77-82](), [builder/src/Elm/Outline.hs:352-361]()

## Project Artifacts

When Elm builds a project, it stores artifacts in the `elm-stuff` directory:

| File | Purpose |
| ---- | ------- |
| `elm-stuff/0.19.1/d.dat` | Project details and metadata |
| `elm-stuff/0.19.1/i.dat` | Module interfaces |
| `elm-stuff/0.19.1/o.dat` | Compiled object code |
| `elm-stuff/0.19.1/*.elmi` | Individual module interfaces |
| `elm-stuff/0.19.1/*.elmo` | Individual module object code |

These artifacts are used to cache build results and enable incremental compilation.

Sources: [builder/src/Stuff.hs:38-84](), [builder/src/Build.hs:746-767]()

## Common Operations on Project Configuration

### Adding Dependencies

When adding a dependency with `elm install`:

1. Adds the package to the appropriate section in `elm.json`
2. For applications: 
   - Adds exact version numbers to `direct` dependencies
   - Adds necessary transitive dependencies to `indirect`
3. For packages:
   - Adds version constraints to `dependencies`
4. Validates the change ensures all dependencies are compatible

Sources: [terminal/src/Install.hs:53-64](), [terminal/src/Install.hs:125-144]()

### Publishing Packages

When publishing a package with `elm publish`, the system performs extensive validation of the `elm.json` file:

1. Checks that type is `"package"`
2. Validates summary is present and under 80 characters
3. Ensures `exposed-modules` list is not empty
4. Verifies version follows semantic versioning rules
5. Validates dependencies are compatible
6. Checks that license is present and valid

The system also ensures that actual API changes match the version number change according to semantic versioning.

Sources: [terminal/src/Publish.hs:87-113](), [terminal/src/Publish.hs:338-374]()

## Project Configuration and Development Tools

The `elm reactor` development server uses the project configuration to:

1. Find source directories to watch for changes
2. Determine which modules can be compiled as standalone pages
3. Locate dependencies for compilation

The `elm repl` tool also uses the project configuration to:

1. Load project dependencies
2. Import modules from source directories
3. Enable interactive testing in the context of the project

Sources: [terminal/src/Develop/Generate/Index.hs:64-84](), [terminal/src/Repl.hs:605-638]()

---

# Page: Dependency Solver

# Dependency Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/src/Build.hs](builder/src/Build.hs)
- [builder/src/Deps/Bump.hs](builder/src/Deps/Bump.hs)
- [builder/src/Elm/Details.hs](builder/src/Elm/Details.hs)
- [builder/src/Elm/Outline.hs](builder/src/Elm/Outline.hs)
- [builder/src/Generate.hs](builder/src/Generate.hs)
- [builder/src/Reporting/Exit.hs](builder/src/Reporting/Exit.hs)
- [builder/src/Stuff.hs](builder/src/Stuff.hs)
- [terminal/src/Bump.hs](terminal/src/Bump.hs)
- [terminal/src/Develop.hs](terminal/src/Develop.hs)
- [terminal/src/Develop/Generate/Help.hs](terminal/src/Develop/Generate/Help.hs)
- [terminal/src/Develop/Generate/Index.hs](terminal/src/Develop/Generate/Index.hs)
- [terminal/src/Develop/Socket.hs](terminal/src/Develop/Socket.hs)
- [terminal/src/Develop/StaticFiles.hs](terminal/src/Develop/StaticFiles.hs)
- [terminal/src/Develop/StaticFiles/Build.hs](terminal/src/Develop/StaticFiles/Build.hs)
- [terminal/src/Diff.hs](terminal/src/Diff.hs)
- [terminal/src/Install.hs](terminal/src/Install.hs)
- [terminal/src/Make.hs](terminal/src/Make.hs)
- [terminal/src/Publish.hs](terminal/src/Publish.hs)
- [terminal/src/Repl.hs](terminal/src/Repl.hs)

</details>



The Dependency Solver is a core component of Elm's package management system responsible for resolving package dependencies. It ensures that all packages in a project have compatible versions that satisfy the constraints specified in `elm.json`. This page explains how the solver works, its integration with other system components, and how it handles various dependency resolution scenarios.

For information about installing packages, see [Install](#3.2). For information about publishing packages with their dependencies, see [Package Publishing](#3.4).

## Purpose and Architecture

The Dependency Solver resolves package dependencies by finding a set of package versions that satisfies all constraints specified in an Elm project. It can work in both online mode (with access to the Elm package registry) and offline mode (using only locally cached packages).

```mermaid
flowchart TD
    subgraph "Dependency Solver System"
        A["Solver.verify"] --> B["Constraint Resolution"]
        B --> C["Version Selection"]
        C --> D["Solution Generation"]
        
        E["Solver.addToApp"] --> B
        F["Registry"] --> C
        G["Package Cache"] --> C
    end
    
    subgraph "Inputs"
        H["Constraints Map"] --> A
        I["New Package"] --> E
        J["Outline"] --> E
    end
    
    subgraph "Outputs"
        D --> K["Solution\n(Map Pkg.Name Solver.Details)"]
        D --> L["NoSolution"]
        D --> M["NoOfflineSolution"]
        D --> N["Error"]
    end
```

Sources: [builder/src/Elm/Details.hs:268-278](), [terminal/src/Install.hs:193-207]()

## Solver Environment and Connection Types

The solver operates within an environment that includes the package cache, registry information, and connection status. The connection status determines whether the solver can access the online package registry or must work with locally cached packages only.

```mermaid
classDiagram
    class "Solver.Env" {
        PackageCache cache
        Http.Manager manager
        Solver.Connection connection
        Registry.Registry registry
    }
    
    class "Solver.Connection" {
        Online Http.Manager
        Offline
    }
    
    class "PackageCache" {
        FilePath
    }
    
    class "Registry.Registry" {
        Map Pkg.Name KnownVersions
    }
    
    "Solver.Env" --> "PackageCache" : contains
    "Solver.Env" --> "Solver.Connection" : contains
    "Solver.Env" --> "Registry.Registry" : contains
```

Sources: [builder/src/Elm/Details.hs:268-278](), [terminal/src/Install.hs:54-63]()

## Core Operations

The dependency solver provides several key operations to support package management in Elm.

### Constraint Verification

The `Solver.verify` function takes a set of constraints (e.g., "elm/json": "1.0.0 <= v < 2.0.0") and attempts to find a set of package versions that satisfies all constraints simultaneously.

```mermaid
sequenceDiagram
    participant Application
    participant Solver
    participant Registry
    participant Cache
    
    Application->>Solver: verify(constraints)
    Solver->>Registry: getVersions(pkg)
    Solver->>Cache: getCachedVersions(pkg)
    
    Note over Solver: Attempt to find solution
    
    alt Solution Found
        Solver-->>Application: Ok details
    else No Solution Possible
        Solver-->>Application: NoSolution
    else No Offline Solution
        Solver-->>Application: NoOfflineSolution
    else Error Occurred
        Solver-->>Application: Err exit
    end
```

Sources: [builder/src/Elm/Details.hs:268-278]()

### Adding Packages to Applications

The `Solver.addToApp` function adds a new package to an application while ensuring all constraints remain satisfied.

```
Application -> Solver.addToApp(pkg, outline) -> Ok/NoSolution/Error
```

Sources: [terminal/src/Install.hs:195-207]()

## Solver Results

The solver can return several types of results:

| Result Type | Description |
|-------------|-------------|
| `Solver.Ok details` | A solution was found with the specified details |
| `Solver.NoSolution` | No solution exists that satisfies all constraints |
| `Solver.NoOfflineSolution` | No solution could be found using just the local cache |
| `Solver.Err exit` | An error occurred during solving (e.g., HTTP error) |

Sources: [builder/src/Elm/Details.hs:273-275](), [terminal/src/Install.hs:199-207]()

## Integration with Other Components

The dependency solver is integrated with several other components of the Elm compiler system.

### Package Installation

During package installation, the solver is used to determine if adding a new package is possible without breaking existing constraints.

```mermaid
flowchart TD
    subgraph "Install Process"
        A["`elm install`"] --> B["Get Environment"]
        B --> C["Read Outline"]
        C --> D["Check if Already Installed"]
        
        D -- "Not installed" --> E["Invoke Solver.addToApp"]
        E -- "Solution found" --> F["Apply Changes to elm.json"]
        E -- "No solution" --> G["Report Error"]
        
        F --> H["Verify Install"]
        H -- "Success" --> I["Installation Complete"]
        H -- "Failure" --> J["Revert Changes"]
    end
```

Sources: [terminal/src/Install.hs:52-207]()

### Project Verification

When building a project, the solver verifies that all dependencies can be resolved.

```
Build Process -> Elm.Details.load -> verifyConstraints -> Build
```

Sources: [builder/src/Elm/Details.hs:268-278](), [builder/src/Build.hs:137-149]()

### Package Publishing

When publishing a package, the solver ensures that the package's dependencies are valid.

```
Publish Process -> verifyVersion -> Solver.verify -> Publish
```

Sources: [terminal/src/Publish.hs:337-374]()

## Error Handling

The dependency solver can encounter several types of errors:

### Solver Problems

```haskell
data Solver
  = SolverBadCacheData Pkg.Name V.Version
  | SolverBadHttpData Pkg.Name V.Version String
  | SolverBadHttp Pkg.Name V.Version Http.Error
```

Sources: [builder/src/Reporting/Exit.hs:902-906]()

### Error Reporting

When the solver encounters an error, detailed error messages are generated:

```haskell
toSolverReport :: Solver -> Help.Report
toSolverReport problem =
  case problem of
    SolverBadCacheData pkg vsn ->
      Help.report "PROBLEM SOLVING PACKAGE CONSTRAINTS" Nothing
        (
          "I need the elm.json of " ++ Pkg.toChars pkg ++ " " ++ V.toChars vsn ++ " to\
          \ help me search for a set of compatible packages. I had it cached locally, but\
          \ it looks like the file was corrupted!"
        )
        [ D.reflow $
            "I deleted the cached version, so the next run should download a fresh copy.\
            \ Hopefully that will get you unstuck, but it will not resolve the root\
            \ problem if a 3rd party tool is modifing cached files for some reason."
        ]
    -- More cases...
```

Sources: [builder/src/Reporting/Exit.hs:908-942]()

## Common Use Cases

### Installing a New Package

When installing a new package, the solver ensures that the package is compatible with existing dependencies.

```
elm install elm/json
  -> Read elm.json
  -> Check if elm/json is already installed
  -> If not, call Solver.addToApp
  -> If solution found, update elm.json
  -> Verify the updated project builds
```

Sources: [terminal/src/Install.hs:184-207]()

### Verifying Project Dependencies

During project verification, the solver ensures that all dependencies can be resolved.

```
Elm.Details.load
  -> verifyApp/verifyPkg
  -> verifyConstraints
  -> Check if solution exists
  -> If not, report error
```

Sources: [builder/src/Elm/Details.hs:232-278]()

## Caching and Performance

The solver uses a local package cache to improve performance and support offline operation.

### Package Cache

```haskell
verifyDep :: Env -> MVar (Map.Map Pkg.Name (MVar Dep)) -> Map.Map Pkg.Name Solver.Details -> Pkg.Name -> Solver.Details -> IO Dep
verifyDep (Env key _ _ cache manager _ _) depsMVar solution pkg details@(Solver.Details vsn directDeps) =
  do  let fingerprint = Map.intersectionWith (\(Solver.Details v _) _ -> v) solution directDeps
      exists <- Dir.doesDirectoryExist (Stuff.package cache pkg vsn </> "src")
      if exists
        then
          do  Reporting.report key Reporting.DCached
              maybeCache <- File.readBinary (Stuff.package cache pkg vsn </> "artifacts.dat")
              -- More code...
```

Sources: [builder/src/Elm/Details.hs:379-408]()

### Fingerprinting

The solver uses fingerprints to determine when cached results are valid.

```haskell
data ArtifactCache =
  ArtifactCache
    { _fingerprints :: Set.Set Fingerprint
    , _artifacts :: Artifacts
    }

type Fingerprint =
  Map.Map Pkg.Name V.Version
```

Sources: [builder/src/Elm/Details.hs:414-424]()

## Conclusion

The Dependency Solver is a critical component of Elm's package management system that ensures compatibility between packages. It works both online and offline, handles various error conditions gracefully, and integrates with other parts of the build and package management system.

By resolving dependencies and providing detailed error messages when resolution fails, the solver helps maintain a reliable and consistent ecosystem of Elm packages.

---

# Page: Package Publishing

# Package Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/src/Build.hs](builder/src/Build.hs)
- [builder/src/Deps/Bump.hs](builder/src/Deps/Bump.hs)
- [builder/src/Elm/Details.hs](builder/src/Elm/Details.hs)
- [builder/src/Elm/Outline.hs](builder/src/Elm/Outline.hs)
- [builder/src/Generate.hs](builder/src/Generate.hs)
- [builder/src/Reporting/Exit.hs](builder/src/Reporting/Exit.hs)
- [builder/src/Stuff.hs](builder/src/Stuff.hs)
- [terminal/src/Bump.hs](terminal/src/Bump.hs)
- [terminal/src/Develop.hs](terminal/src/Develop.hs)
- [terminal/src/Develop/Generate/Help.hs](terminal/src/Develop/Generate/Help.hs)
- [terminal/src/Develop/Generate/Index.hs](terminal/src/Develop/Generate/Index.hs)
- [terminal/src/Develop/Socket.hs](terminal/src/Develop/Socket.hs)
- [terminal/src/Develop/StaticFiles.hs](terminal/src/Develop/StaticFiles.hs)
- [terminal/src/Develop/StaticFiles/Build.hs](terminal/src/Develop/StaticFiles/Build.hs)
- [terminal/src/Diff.hs](terminal/src/Diff.hs)
- [terminal/src/Install.hs](terminal/src/Install.hs)
- [terminal/src/Make.hs](terminal/src/Make.hs)
- [terminal/src/Publish.hs](terminal/src/Publish.hs)
- [terminal/src/Repl.hs](terminal/src/Repl.hs)

</details>



This document explains the process of publishing Elm packages to the official Elm package registry. We cover the entire publishing workflow from validation checks to registration with the package website. For managing package dependencies, see [Dependency Solver](#3.3), and for general build system information, see [Build System](#3.1).

## Overview of the Publishing Process

Package publishing in Elm involves a careful validation process to ensure high-quality packages reach the registry. The system enforces semantic versioning, verifies documentation, builds the package from scratch, and checks Git tags before allowing publication.

```mermaid
flowchart TD
    subgraph "Package Publishing Process"
        A["Local Package"] --> B["Validation Checks"]
        B --> C["Version Verification"]
        C --> D["Build & Test"]
        D --> E["Git Tag Verification"]
        E --> F["Remote Zip Verification"]
        F --> G["Package Registration"]
    end
```

Sources: [terminal/src/Publish.hs:87-112](), [terminal/src/Publish.hs:368-379]()

## Prerequisites and Requirements

Before attempting to publish, your package must meet certain requirements:

### Project Structure Requirements

- Package defined in `elm.json` (not an application)
- Must expose at least one module
- Must have a proper summary in `elm.json`
- Module names must match file paths

### Required Files

| File | Requirements |
|------|--------------|
| `elm.json` | Valid package outline with name, summary, license, version, exposed modules |
| `README.md` | At least 300 bytes, clearly describing the package purpose |
| `LICENSE` | Valid OSI-approved license must be present |
| `src/` | Directory containing your Elm modules |

Sources: [terminal/src/Publish.hs:93-105](), [terminal/src/Publish.hs:138-166](), [builder/src/Reporting/Exit.hs:504-524]()

### Git Requirements

- Package must be in a Git repository
- Version must be tagged in Git
- Tag must be pushed to GitHub
- Local code must match the tagged version with no uncommitted changes

```mermaid
flowchart LR
    subgraph "Git Requirements Process"
        A["Local Package"] --> B["Check Git Tag"]
        B -->|"Exists"| C["Verify Remote Tag"]
        C -->|"Found"| D["Check Local Changes"]
        D -->|"No Changes"| E["Ready to Publish"]
        
        B -->|"Missing"| F["Error: Missing Tag"]
        C -->|"Not Found"| G["Error: Tag Not on GitHub"]
        D -->|"Has Changes"| H["Error: Local Changes"]
    end
```

Sources: [terminal/src/Publish.hs:192-264](), [builder/src/Reporting/Exit.hs:530-640]()

## Version Validation Process

Elm enforces semantic versioning (MAJOR.MINOR.PATCH) strictly based on actual API changes.

### Version Rules

- New packages must start with version 1.0.0
- Version increments must follow semantic versioning:
  - PATCH: No API changes, just implementation improvements
  - MINOR: Only additions to the API, no breaking changes
  - MAJOR: Breaking changes to the API

```mermaid
flowchart TD
    subgraph "Version Validation"
        A["Analyze Package"] --> B{"New Package?"}
        B -->|"Yes"| C["Must be 1.0.0"]
        B -->|"No"| D["Get Previous Version"]
        D --> E["Compare APIs"]
        E --> F{"API Changes?"}
        F -->|"No Changes"| G["PATCH Bump"]
        F -->|"Additions Only"| H["MINOR Bump"]
        F -->|"Breaking Changes"| I["MAJOR Bump"]
        G --> J["Validate Version Number"]
        H --> J
        I --> J
    end
```

Sources: [terminal/src/Publish.hs:337-374](), [builder/src/Reporting/Exit.hs:375-450]()

### API Diff Detection

The system automatically compares the API of your new version with the previous published version to determine the appropriate version bump. It analyzes:

- Added/removed modules
- Added/removed/changed values, types, and operators
- Changes to type signatures

Sources: [terminal/src/Diff.hs:223-239](), [builder/src/Deps/Bump.hs:16-37]()

## Publishing Workflow

The complete publishing workflow consists of these main phases:

### 1. Initial Validation

```mermaid
flowchart TD
    subgraph "Initial Validation Phase"
        A["Parse elm.json"] --> B{"Is Package?"}
        B -->|"No"| C["Error: Cannot Publish Applications"]
        B -->|"Yes"| D{"Has Summary?"}
        D -->|"No"| E["Error: No Summary"]
        D -->|"Yes"| F{"Has Exposed Modules?"}
        F -->|"No"| G["Error: No Exposed Modules"]
        F -->|"Yes"| H["Check README/LICENSE"]
    end
```

Sources: [terminal/src/Publish.hs:90-105](), [builder/src/Reporting/Exit.hs:376-502]()

### 2. Building and Documentation Generation

```mermaid
flowchart TD
    subgraph "Build Verification"
        H["Check README/LICENSE"] --> I["Build Package"]
        I -->|"Success"| J["Generate Documentation"]
        J -->|"Success"| K["Verify Version"]
        I -->|"Fails"| L["Error: Build Failure"]
        J -->|"Fails"| M["Error: Docs Problem"]
    end
```

Sources: [terminal/src/Publish.hs:171-188](), [builder/src/Build.hs:137-164]()

### 3. Version and Git Validation

```mermaid
flowchart TD
    subgraph "Git and Version Validation"
        K["Verify Version"] --> N["Check Git Tag"]
        N --> O["Verify No Local Changes"]
        O --> P["Download & Build from GitHub"]
        P --> Q["Register Package"]
    end
```

Sources: [terminal/src/Publish.hs:222-264](), [terminal/src/Publish.hs:271-325]()

## Detailed Code Flow During Publishing

The primary functions involved in package publishing are:

1. `Publish.run` - Entry point for the publish command
2. `publish` - Main function orchestrating the publishing process
3. Various verification functions:
   - `verifyReadme`
   - `verifyLicense`
   - `verifyBuild`
   - `verifyTag`
   - `verifyNoChanges`
   - `verifyZip`
   - `verifyVersion`

```mermaid
flowchart TD
    subgraph "Code Flow Entities"
        run["Publish.run()"] --> getEnv["getEnv()"]
        getEnv --> publish["publish()"]
        
        publish --> verifyReadme["verifyReadme()"]
        publish --> verifyLicense["verifyLicense()"]
        publish --> verifyBuild["verifyBuild()"]
        publish --> verifyVersion["verifyVersion()"]
        publish --> getGit["getGit()"]
        publish --> verifyTag["verifyTag()"]
        publish --> verifyNoChanges["verifyNoChanges()"]
        publish --> verifyZip["verifyZip()"]
        publish --> register["register()"]
        
        verifyZip --> withPrepublishDir["withPrepublishDir()"]
        verifyBuild --> fromExposed["Build.fromExposed()"]
    end
```

Sources: [terminal/src/Publish.hs:53-112](), [terminal/src/Publish.hs:381-397]()

## The Registration Process

Once all validations pass, your package is registered with the Elm package website:

```mermaid
flowchart LR
    subgraph "Registration Process"
        A["Local Package"] --> B["HTTP Upload Request"]
        B --> C["Elm Package Server"]
        C -->|"Success"| D["Package Published"]
        C -->|"Failure"| E["Error: Cannot Register"]
        
        B --> F["Files Uploaded:"]
        F --> F1["elm.json"]
        F --> F2["docs.json"]
        F --> F3["README.md"]
        F --> F4["GitHub Zip Hash"]
    end
```

Sources: [terminal/src/Publish.hs:381-397](), [builder/src/Reporting/Exit.hs:611-624]()

## User Feedback During Publishing

The system provides detailed feedback during the publishing process:

```mermaid
flowchart TD
    subgraph "User Feedback Flow"
        A["Start Publish"] --> B["Report: Looking for README"]
        B --> C["Report: Found README"]
        C --> D["Report: Looking for LICENSE"]
        D --> E["Report: Found LICENSE"]
        E --> F["Report: Verifying Documentation"]
        F --> G["Report: Verified Documentation"]
        G --> H["Report: Checking Version"]
        H --> I["Report: Version Validated"]
        I --> J["Report: Checking for Tag"]
        J --> K["Report: Tag Verified"]
        K --> L["Report: Checking for Changes"]
        L --> M["Report: No Changes"]
        M --> N["Report: Downloading Code"]
        N --> O["Report: Verifying Downloaded Code"]
        O --> P["Report: Downloaded Code Compiles"]
        P --> Q["Report: Success!"]
    end
```

Sources: [terminal/src/Publish.hs:404-517](), [terminal/src/Publish.hs:495-517]()

## Common Publishing Errors

The Elm package publishing system is designed to prevent various issues through its validation process. Here are common errors you might encounter:

| Error | Description | Solution |
|-------|-------------|----------|
| No README/Short README | Missing or insufficient README.md | Create a comprehensive README (>300 bytes) |
| No LICENSE | Missing LICENSE file | Add an OSI-approved license file |
| No exposed modules | No modules in the "exposed-modules" field | Add at least one module to expose |
| Build problems | Package fails to compile | Fix compilation errors in your code |
| Missing Git tag | Version not tagged in Git | Tag your version with `git tag -a X.Y.Z -m "message"` |
| Tag not on GitHub | Local tag not pushed | Push tag with `git push origin X.Y.Z` |
| Local changes | Working directory has changes | Commit all changes or revert to tagged version |
| Invalid version | Incorrect version number | Use the recommended version from `elm bump` |

Sources: [builder/src/Reporting/Exit.hs:362-679]()

## Integration with Elm Package Registry

The final step of publishing sends your package to the Elm package registry at package.elm-lang.org:

```mermaid
flowchart LR
    subgraph "Package Registry Integration"
        A["Local Package"] --> B["validate()"]
        B --> C["Package Files"]
        C --> D["HTTP Upload Request"]
        D --> E["package.elm-lang.org/register"]
        E --> F["Package Database"]
        F --> G["Available to Community"]
    end
```

Sources: [terminal/src/Publish.hs:381-397]()

This endpoint on the server side will perform additional verification before adding the package to the registry. Once accepted, your package will be available to the Elm community through `elm install`.

---

# Page: Error Reporting System

# Error Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/src/Build.hs](builder/src/Build.hs)
- [builder/src/Deps/Bump.hs](builder/src/Deps/Bump.hs)
- [builder/src/Elm/Details.hs](builder/src/Elm/Details.hs)
- [builder/src/Elm/Outline.hs](builder/src/Elm/Outline.hs)
- [builder/src/Generate.hs](builder/src/Generate.hs)
- [builder/src/Reporting/Exit.hs](builder/src/Reporting/Exit.hs)
- [builder/src/Stuff.hs](builder/src/Stuff.hs)
- [compiler/src/Parse/Declaration.hs](compiler/src/Parse/Declaration.hs)
- [compiler/src/Parse/Expression.hs](compiler/src/Parse/Expression.hs)
- [compiler/src/Parse/Keyword.hs](compiler/src/Parse/Keyword.hs)
- [compiler/src/Parse/Module.hs](compiler/src/Parse/Module.hs)
- [compiler/src/Parse/Number.hs](compiler/src/Parse/Number.hs)
- [compiler/src/Parse/Shader.hs](compiler/src/Parse/Shader.hs)
- [compiler/src/Parse/Space.hs](compiler/src/Parse/Space.hs)
- [compiler/src/Parse/Symbol.hs](compiler/src/Parse/Symbol.hs)
- [compiler/src/Parse/Type.hs](compiler/src/Parse/Type.hs)
- [compiler/src/Reporting/Doc.hs](compiler/src/Reporting/Doc.hs)
- [compiler/src/Reporting/Error/Canonicalize.hs](compiler/src/Reporting/Error/Canonicalize.hs)
- [compiler/src/Reporting/Error/Docs.hs](compiler/src/Reporting/Error/Docs.hs)
- [compiler/src/Reporting/Error/Main.hs](compiler/src/Reporting/Error/Main.hs)
- [compiler/src/Reporting/Error/Pattern.hs](compiler/src/Reporting/Error/Pattern.hs)
- [compiler/src/Reporting/Error/Syntax.hs](compiler/src/Reporting/Error/Syntax.hs)
- [compiler/src/Reporting/Error/Type.hs](compiler/src/Reporting/Error/Type.hs)
- [compiler/src/Reporting/Render/Code.hs](compiler/src/Reporting/Render/Code.hs)
- [compiler/src/Reporting/Render/Type.hs](compiler/src/Reporting/Render/Type.hs)
- [compiler/src/Reporting/Warning.hs](compiler/src/Reporting/Warning.hs)
- [hints/comparing-custom-types.md](hints/comparing-custom-types.md)
- [hints/comparing-records.md](hints/comparing-records.md)
- [terminal/src/Bump.hs](terminal/src/Bump.hs)
- [terminal/src/Develop.hs](terminal/src/Develop.hs)
- [terminal/src/Develop/Generate/Help.hs](terminal/src/Develop/Generate/Help.hs)
- [terminal/src/Develop/Generate/Index.hs](terminal/src/Develop/Generate/Index.hs)
- [terminal/src/Develop/Socket.hs](terminal/src/Develop/Socket.hs)
- [terminal/src/Develop/StaticFiles.hs](terminal/src/Develop/StaticFiles.hs)
- [terminal/src/Develop/StaticFiles/Build.hs](terminal/src/Develop/StaticFiles/Build.hs)
- [terminal/src/Diff.hs](terminal/src/Diff.hs)
- [terminal/src/Install.hs](terminal/src/Install.hs)
- [terminal/src/Make.hs](terminal/src/Make.hs)
- [terminal/src/Publish.hs](terminal/src/Publish.hs)
- [terminal/src/Repl.hs](terminal/src/Repl.hs)

</details>



Elm is renowned for its helpful and user-friendly error messages. The error reporting system is responsible for detecting errors during compilation or command execution, transforming them into structured reports, and rendering them as human-readable messages with relevant code context. This system is a key differentiator for Elm, making the language more approachable and reducing debugging time.

## Purpose and Scope

This document covers:
- The structure of error reports
- The error reporting pipeline from detection to display
- Different types of errors handled by the system
- How code snippets are generated for error messages
- How errors are rendered for different outputs (terminal, JSON)
- How the error reporting system integrates with the build process

For information about specific compiler phases, see [Compilation Pipeline](#2).

## Error Report Structure

At the core of the error reporting system is the concept of a "Report" - a standardized representation of all errors before they're displayed to the user.

```mermaid
classDiagram
    class "Report" {
        title: String
        region: Region
        suggestions: [String]
        message: (Doc, Doc)
    }
    
    class "Region" {
        start: Position
        end: Position
    }
    
    class "Position" {
        row: Word16
        col: Word16
    }
    
    "Report" *-- "Region"
    "Region" *-- "Position": has start/end
```

A report consists of:
- A **title** that concisely describes the error type
- A **region** indicating the source code location of the error
- Optional **suggestions** for similar names in case of typos
- A **message** consisting of:
  - Problem description explaining what went wrong
  - Helpful hints suggesting how to fix the issue

This standardized format ensures consistency across all error types.

Sources: [compiler/src/Reporting/Report.hs]()

## Error Types

The Elm compiler handles various error types throughout its compilation pipeline:

```mermaid
flowchart TD
    "Errors" --> "Syntax.Error"
    "Errors" --> "Type.Error"
    "Errors" --> "Pattern.Error"
    "Errors" --> "Canonicalize.Error"
    "Errors" --> "Docs.Error"
    "Errors" --> "Exit.Error"
    
    "Syntax.Error" --> "ModuleNameUnspecified"
    "Syntax.Error" --> "ModuleNameMismatch"
    "Syntax.Error" --> "ParseError"
    
    "Type.Error" --> "BadExpr"
    "Type.Error" --> "BadPattern" 
    "Type.Error" --> "InfiniteType"
    
    "Exit.Error" --> "BuildProblem"
    "Exit.Error" --> "PublishProblem"
    "Exit.Error" --> "InstallProblem"
```

Key error modules include:

1. **Syntax Errors** (`Reporting.Error.Syntax`): Handles parsing and syntax errors
2. **Type Errors** (`Reporting.Error.Type`): Handles type checking errors
3. **Pattern Errors** (`Reporting.Error.Pattern`): Handles pattern matching errors
4. **Canonicalization Errors** (`Reporting.Error.Canonicalize`): Handles name resolution errors
5. **Documentation Errors** (`Reporting.Error.Docs`): Handles documentation errors
6. **Exit Errors** (`Reporting.Exit`): Handles build and command errors

Each module defines its own error types and provides `toReport` functions that convert these specialized errors into standardized reports.

Sources: 
- [compiler/src/Reporting/Error/Syntax.hs:67-76]()
- [compiler/src/Reporting/Error/Type.hs:43-47]()
- [builder/src/Reporting/Exit.hs:86-93]()

## Error Reporting Pipeline

The error reporting process follows a pipeline from error detection to user output:

```mermaid
flowchart LR
    "Detection" --> "SpecificError"
    "SpecificError" -->|"toReport"| "StandardReport"
    "StandardReport" -->|"toString"| "StringOutput"
    "StandardReport" -->|"toStderr"| "TerminalOutput"
    "StandardReport" -->|"toJson"| "JsonOutput"
```

1. **Error Detection**: Errors are detected at various stages of compilation
2. **Error Creation**: Specialized error types capture context-specific details
3. **Report Generation**: `toReport` functions convert errors to standardized reports
4. **Rendering**: Reports are rendered as terminal output, JSON, or plain strings

This pipeline ensures that all errors, regardless of their origin, are presented consistently to the user.

Sources:
- [compiler/src/Reporting/Error/Syntax.hs:491-642]()
- [compiler/src/Reporting/Error/Type.hs:169-419]()
- [builder/src/Reporting/Exit.hs:69-82]()

## Code Snippet Generation

A key feature of Elm's error messages is the inclusion of relevant code snippets with highlighted regions indicating where the error occurred:

```mermaid
flowchart TD
    "Report" --> "toSource"["Code.toSource"]
    "toSource" --> "toSnippet"["Code.toSnippet"]
    "toSnippet" --> "drawLines"
    "drawLines" --> "drawLine"
    "drawLine" --> "addLineNumber"
    "addLineNumber" --> "FinalSnippet"
```

The `Reporting.Render.Code` module handles this process:
- `toSource`: Converts source code into a format suitable for rendering
- `toSnippet`: Extracts the relevant code region and adds highlighting
- `drawLines`: Renders multiple lines of code with proper formatting
- `addLineNumber`: Adds line numbers and highlights error lines

This creates clear, contextual code snippets that help users quickly identify the source of the problem.

Sources:
- [compiler/src/Reporting/Render/Code.hs:51-58]()
- [compiler/src/Reporting/Render/Code.hs:93-132]()

## Error Detection in the Compilation Pipeline

Errors are detected at different stages of the compilation process:

```mermaid
sequenceDiagram
    participant "Source" as "Source Code"
    participant "Parse.Module" as "Parser"
    participant "Canonicalize" as "Canonicalizer"
    participant "Type" as "Type Checker"
    participant "Pattern" as "Pattern Checker" 
    participant "Build" as "Build System"
    participant "Report" as "Error Reporting"
    
    "Source"->"Parse.Module": Parse
    "Parse.Module"-->"Report": Syntax.Error
    "Parse.Module"->"Canonicalize": Valid AST
    "Canonicalize"-->"Report": Canonicalize.Error
    "Canonicalize"->"Type": Canonical AST
    "Type"-->"Report": Type.Error
    "Type"->"Pattern": Typed AST
    "Pattern"-->"Report": Pattern.Error
    "Pattern"->"Build": Valid Module
    "Build"-->"Report": Exit.Error
```

1. **Parsing**: `Parse.Module.fromByteString` detects syntax errors
2. **Canonicalization**: Name resolution and import validation errors
3. **Type Checking**: Type mismatch and inference errors
4. **Pattern Checking**: Redundant or missing pattern cases
5. **Build System**: Project structure and dependency errors

Each stage uses specialized error types that capture the context needed for meaningful error messages.

Sources:
- [compiler/src/Parse/Module.hs:34-38]()
- [builder/src/Build.hs:366-397]()

## Error Transformation

Error types are converted to standardized reports through `toReport` functions in each error module:

```mermaid
flowchart LR
    "Syntax.Error" -->|"Syntax.toReport"| "Report"
    "Type.Error" -->|"Type.toReport"| "Report"
    "Pattern.Error" -->|"Pattern.toReport"| "Report" 
    "Canonicalize.Error" -->|"Canonicalize.toReport"| "Report"
    "Docs.Error" -->|"Docs.toReport"| "Report"
    "Exit.Error" -->|"Exit.toReport"| "Report"
```

These functions typically take:
1. The original source code for context
2. Additional information (like type localizers) when needed
3. The specific error instance

They produce a standardized report with a title, region, and formatted message.

For example, the `toReport` function in `Reporting.Error.Type` transforms type errors:

```haskell
toReport :: Code.Source -> L.Localizer -> Error -> Report.Report
toReport source localizer err =
  case err of
    BadExpr region category actualType expected ->
      toExprReport source localizer region category actualType expected

    BadPattern region category tipe expected ->
      toPatternReport source localizer region category tipe expected

    InfiniteType region name overallType ->
      toInfiniteReport source localizer region name overallType
```

Sources:
- [compiler/src/Reporting/Error/Syntax.hs:491-492]()
- [compiler/src/Reporting/Error/Type.hs:169-179]()
- [builder/src/Reporting/Exit.hs:69-82]()

## Terminal Output Rendering

Terminal output is carefully designed for readability with colors and formatting:

```mermaid
flowchart TD
    "Report" -->|"reportToDoc"| "Doc"
    "Doc" -->|"toString"| "String"
    "Doc" -->|"toStderr"| "Terminal"
    "Doc" -->|"toAnsi"| "ANSITerminal"
```

Key components:
- `Reporting.Doc`: Provides document formatting primitives
- `Reporting.Render.Code.toSnippet`: Renders code snippets with highlighting
- `Reporting.Exit.Help`: Converts reports to terminal-friendly formats

The rendered output includes:
1. A bold error title
2. The relevant code snippet with line numbers
3. The error location highlighted with markers (^ or >)
4. A clear explanation of the problem
5. Hints and suggestions for fixing the error

For example, a syntax error might be rendered like this:

```
-- SYNTAX PROBLEM ---------------------------------------------------------------

I ran into a problem with indentation while parsing your code:

12|   case maybeFoo of
13|       Just foo ->
14|      let bar = foo + 1
   |      ^
   |      This part should be aligned with the pattern above it.
```

Sources:
- [compiler/src/Reporting/Doc.hs:97-109]()
- [compiler/src/Reporting/Render/Code.hs:51-58]()

## JSON Rendering for Tools

For editor integration and tooling, errors can be rendered as JSON:

```mermaid
flowchart LR
    "Report" -->|"toJson"| "Json.Value"
    "Json.Value" --> "EditorIntegration"
```

This is handled by:
- `Reporting.Exit.toJson`: Converts exit reports to JSON
- Helper functions in `Reporting.Exit.Help` that structure error data for external consumption

The JSON format includes all the information needed for IDEs and editors to display errors in context, enabling features like error highlighting in editor UIs.

Sources:
- [builder/src/Reporting/Exit.hs:79-81]()

## Integration with Build System

The error reporting system integrates with Elm's build process:

```mermaid
flowchart TD
    "Build.fromExposed" -->|"attempt build"| "Reporting.trackBuild"
    "Build.fromPaths" -->|"attempt build"| "Reporting.trackBuild"
    "Reporting.trackBuild" -->|"on error"| "toReport"
    "toReport" -->|"style specific"| "Report"
    "Report" -->|"render"| "Output"
```

Key integration points:
- `Build.fromExposed` and `Build.fromPaths`: Orchestrate the build process
- `Reporting.attempt`: Wraps operations that may produce errors
- `Reporting.trackBuild`: Tracks build progress and collects errors
- `Reporting.Style`: Determines how errors are presented (terminal, JSON)

This integration ensures that errors are consistently reported regardless of the command being executed.

Sources:
- [builder/src/Build.hs:137-163]()
- [builder/src/Build.hs:188-219]()
- [terminal/src/Make.hs:66-73]()

## Error Reporting for CLI Commands

CLI commands like `elm make`, `elm install`, and `elm publish` use the error reporting system to handle command-specific errors:

```mermaid
flowchart TD
    "Command" -->|"run"| "Task"
    "Task" -->|"attempt"| "Exit.Error" 
    "Exit.Error" -->|"commandToReport"| "Report"
    "Report" -->|"render"| "UserOutput"
```

Each command module defines its own error types in `Reporting.Exit` and provides conversion functions to standardized reports:

| Command | Error Type | Converter Function |
|---------|------------|-------------------|
| make    | Exit.Make  | makeToReport      |
| install | Exit.Install | installToReport |
| publish | Exit.Publish | publishToReport |
| diff    | Exit.Diff  | diffToReport      |
| bump    | Exit.Bump  | bumpToReport      |

Sources:
- [terminal/src/Make.hs:66-73]()
- [terminal/src/Install.hs:40-42]()
- [terminal/src/Publish.hs:55-56]()
- [builder/src/Reporting/Exit.hs:96-162]()

## Problem-Specific Help and Suggestions

A distinctive feature of Elm's error reporting is its ability to provide specific help and suggestions based on the exact error encountered:

```mermaid
flowchart TD
    "Error" --> "SpecificAnalysis"
    "SpecificAnalysis" --> "ProblemToHint"
    "ProblemToHint" --> "HelpfulMessage"
    "HelpfulMessage" --> "UserOutput"
```

For example, when encountering a type error related to implicit conversion between Int and Float, the system provides targeted help:

```haskell
problemToHint :: T.Problem -> [D.Doc]
problemToHint problem =
  case problem of
    T.IntFloat ->
      [ D.fancyLink "Note" ["Read"] "implicit-casts"
          ["to","learn","why","Elm","does","not","implicitly","convert"
          ,"Ints","to","Floats.","Use",D.green "toFloat","and"
          ,D.green "round","to","do","explicit","conversions."
          ]
      ]
```

This targeted help system makes Elm's error messages not just reports of problems, but educational tools that guide users toward solutions.

Sources:
- [compiler/src/Reporting/Error/Type.hs:372-432]()
- [compiler/src/Reporting/Doc.hs:175-187]()

## User Experience Design Principles

Elm's error messages are designed with several key principles in mind:

1. **Specificity**: Errors precisely identify the issue location and nature
2. **Context**: Include relevant code snippets and surrounding context
3. **Suggestions**: Offer possible fixes or alternatives when applicable
4. **Education**: Provide explanations that help users understand the error
5. **Consistency**: Maintain a consistent format across all error types

These principles help Elm achieve its goal of user-friendly error messages that guide developers toward solutions rather than just pointing out problems.

Sources:
- [compiler/src/Reporting/Error/Type.hs:432-516]()
- [compiler/src/Reporting/Error/Syntax.hs:624-642]()

## Summary

Elm's error reporting system is a critical component that differentiates the language from others. By providing clear, contextual, and helpful error messages, it significantly improves the developer experience and reduces debugging time. The system's consistent structure and careful integration with the build process ensure that all errors, regardless of their origin, are presented in a way that helps users quickly understand and fix issues.

Sources:
- [compiler/src/Reporting/Error/Syntax.hs]()
- [compiler/src/Reporting/Error/Type.hs]()
- [compiler/src/Reporting/Render/Code.hs]()
- [compiler/src/Reporting/Doc.hs]()
- [builder/src/Reporting/Exit.hs]()

---

# Page: Syntax Error Reporting

# Syntax Error Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/Parse/Declaration.hs](compiler/src/Parse/Declaration.hs)
- [compiler/src/Parse/Expression.hs](compiler/src/Parse/Expression.hs)
- [compiler/src/Parse/Keyword.hs](compiler/src/Parse/Keyword.hs)
- [compiler/src/Parse/Module.hs](compiler/src/Parse/Module.hs)
- [compiler/src/Parse/Number.hs](compiler/src/Parse/Number.hs)
- [compiler/src/Parse/Shader.hs](compiler/src/Parse/Shader.hs)
- [compiler/src/Parse/Space.hs](compiler/src/Parse/Space.hs)
- [compiler/src/Parse/Symbol.hs](compiler/src/Parse/Symbol.hs)
- [compiler/src/Parse/Type.hs](compiler/src/Parse/Type.hs)
- [compiler/src/Reporting/Error/Syntax.hs](compiler/src/Reporting/Error/Syntax.hs)

</details>



The Elm compiler includes a sophisticated syntax error reporting system that transforms parse errors into user-friendly, actionable error messages. This page documents how syntax errors are detected during parsing and presented to users with specific suggestions for resolution. For information about other types of errors, see [Type Error Reporting](#4.2) and [Build Error Reporting](#4.3).

## Error Type Hierarchy

The error reporting system defines a hierarchy of error types to represent different kinds of syntax errors:

```mermaid
graph TD
    Error["Error"] --> ModuleNameUnspecified["ModuleNameUnspecified"]
    Error --> ModuleNameMismatch["ModuleNameMismatch"]
    Error --> UnexpectedPort["UnexpectedPort"]
    Error --> NoPorts["NoPorts"]
    Error --> NoPortsInPackage["NoPortsInPackage"]
    Error --> NoPortModulesInPackage["NoPortModulesInPackage"]
    Error --> NoEffectsOutsideKernel["NoEffectsOutsideKernel"]
    Error --> ParseError["ParseError Module"]

    subgraph "Specific Parse Errors"
        Module["Module"] --> ModuleSpace["ModuleSpace"]
        Module --> ModuleBadEnd["ModuleBadEnd"]
        Module --> ModuleProblem["ModuleProblem"]
        Module --> ModuleName["ModuleName"]
        Module --> ImportStart["ImportStart"]
        Module --> ImportEnd["ImportEnd"]
        Module --> Declarations["Declarations"]
        
        Expr["Expr"] --> Let["Let"]
        Expr --> Case["Case"]
        Expr --> If["If"]
        Expr --> Start["Start"]
        Expr --> Space["Space"]
        
        Decl["Decl"] --> DeclStart["DeclStart"]
        Decl --> DeclSpace["DeclSpace"]
        
        Type["Type"] --> TStart["TStart"]
        Type --> TSpace["TSpace"]
    end
```

The main `Error` type (defined in [compiler/src/Reporting/Error/Syntax.hs:67-75]()) represents top-level syntax errors, while the `ParseError` variant contains more specific errors for different syntactic constructs.

Sources: [compiler/src/Reporting/Error/Syntax.hs]()

## Error Detection Process

Errors are detected during parsing by functions in `Parse/Module.hs`, `Parse/Expression.hs`, and other parsing modules. The parser uses a pattern where it tries different parsing strategies using functions like `oneOf` and `oneOfWithFallback`, and if none succeed, it returns an appropriate error.

```mermaid
flowchart TD
    Source["Source Code"] --> Parser["Parser Functions"]
    Parser --> |"Success"| AST["Abstract Syntax Tree"]
    Parser --> |"Failure"| ErrorDetection["Error Detection"]
    ErrorDetection --> ErrorType["Error Type Creation"]
    ErrorType --> toReport["toReport Function"]
    toReport --> Report["Report Generation"]
    Report --> UserMessage["User-friendly Error Message"]
```

For example, in `Parse/Module.hs`, the `fromByteString` function parses a module and returns either a valid module or a syntax error:

```haskell
fromByteString :: ProjectType -> BS.ByteString -> Either E.Error Src.Module
fromByteString projectType source =
  case P.fromByteString (chompModule projectType) E.ModuleBadEnd source of
    Right modul -> checkModule projectType modul
    Left err    -> Left (E.ParseError err)
```

If parsing fails, it wraps the error in `E.ParseError`. The error is generated at the point where the parser fails to make progress, and includes information about what was expected and what was found instead.

Sources: [compiler/src/Parse/Module.hs](), [compiler/src/Parse/Expression.hs]()

## Error Reporting Process

Once an error is detected, it's passed to the `toReport` function in `Reporting/Error/Syntax.hs`. This function converts the error to a `Report` type that includes:

1. A title describing the error
2. A region in the source code where the error occurred
3. A list of suggestions
4. A detailed message explaining the error and how to fix it

```mermaid
flowchart TD
    Error["Error Type"] --> toReport["toReport Function"]
    Code["Source Code"] --> toReport
    toReport --> Report["Report"]
    Report --> Title["Error Title"]
    Report --> Region["Source Region"]
    Report --> Suggestions["List of Suggestions"]
    Report --> Message["Detailed Message with Code Snippets"]
```

The `toReport` function (defined in [compiler/src/Reporting/Error/Syntax.hs:491-1111]()) handles each error type with a specific pattern match, generating a customized report for each type of error. Many reports include code snippets with the error highlighted, using `Code.toSnippet` from `Reporting/Render/Code.hs`.

For example, for a module name mismatch error:

```haskell
ModuleNameMismatch expectedName (A.At region actualName) ->
  Report.Report "MODULE NAME MISMATCH" region [ModuleName.toChars expectedName] $
    Code.toSnippet source region Nothing
      (
        "It looks like this module name is out of sync:"
      ,
        D.stack
          [ D.reflow $
              "I need it to match the file path, so I was expecting to see `"
              ++ ModuleName.toChars expectedName
              ++ "` here. Make the following change, and you should be all set!"
          , D.indent 4 $
              D.dullyellow (D.fromName actualName) <> " -> " <> D.green (D.fromName expectedName)
          , D.toSimpleNote $
              "I require that module names correspond to file paths. This makes it much\
              \ easier to explore unfamiliar codebases! So if you want to keep the current\
              \ module name, try renaming the file instead."
          ]
      )
```

Sources: [compiler/src/Reporting/Error/Syntax.hs]()

## Parse Error Handling Flow

```mermaid
sequenceDiagram
    participant Source as "Source Code"
    participant Module as "Parse.Module.fromByteString"
    participant Parser as "Parser Functions"
    participant SyntaxError as "Reporting.Error.Syntax"
    participant Report as "Reporting.Report"
    participant User as "User"

    Source->>Module: Parse source code
    Module->>Parser: Call parser primitives
    
    alt Parsing succeeds
        Parser-->>Module: Return AST
        Module-->>User: Continue compilation
    else Parsing fails
        Parser-->>Module: Return error
        Module->>SyntaxError: Create ParseError
        SyntaxError->>SyntaxError: Call toReport
        SyntaxError->>Report: Generate formatted report
        Report->>User: Display user-friendly error message
    end
```

The error handling flow begins when source code is parsed by `Parse.Module.fromByteString`. If parsing fails, an appropriate error type is created and wrapped in a `ParseError`. This error is then passed to `toReport` in `Reporting/Error/Syntax.hs`, which generates a user-friendly error message that is displayed to the user.

Sources: [compiler/src/Parse/Module.hs](), [compiler/src/Reporting/Error/Syntax.hs]()

## Common Error Types and Their Reports

Here's a table of some common syntax error types and how they're reported to users:

| Error Type | Report Title | Description | Example Suggestion |
|------------|--------------|-------------|-------------------|
| ModuleNameUnspecified | MODULE NAME MISSING | Module declaration is missing at top of file | "Try adding `module X exposing (..)` as the first line" |
| ModuleNameMismatch | MODULE NAME MISMATCH | Module name doesn't match file path | "Change `module X` to `module Y`" |
| UnexpectedPort | UNEXPECTED PORTS | Port declared in normal module | "Change to `port module` instead" |
| FreshLine | TOO MUCH INDENTATION | Indentation at beginning of file | "Delete spaces before `module`" |
| ModuleProblem | UNFINISHED MODULE DECLARATION | Incomplete module declaration | Examples of valid module declarations |
| ImportStart | UNFINISHED IMPORT | Incomplete import statement | Examples of valid import declarations |
| ExposingValue | EXPECTING VALUE | Missing value in exposing list | Examples of valid exposing lists |

Sources: [compiler/src/Reporting/Error/Syntax.hs]()

## Special Cases in Error Reporting

### Indentation and Whitespace Errors

Elm's syntax is indentation-sensitive, and the error reporting system includes specific handling for indentation errors. The `Parse/Space.hs` module provides functions like `checkIndent`, `checkAligned`, and `checkFreshLine` to verify proper indentation. When indentation issues are detected, specific error types are generated.

For example, the `checkFreshLine` function ensures that certain constructs (like module declarations) start at the beginning of a line:

```haskell
checkFreshLine :: (Row -> Col -> x) -> P.Parser x ()
checkFreshLine toError =
  P.Parser $ \state@(P.State _ _ _ _ row col) _ eok _ eerr ->
    if col == 1
    then eok () state
    else eerr row col toError
```

Sources: [compiler/src/Parse/Space.hs]()

### Shader Errors

The Elm compiler supports WebGL shaders, which have their own syntax and error reporting. The `Parse/Shader.hs` module handles parsing GLSL code embedded in Elm, and generates specific error types for shader-related issues.

For example, if a shader block is not properly closed:

```haskell
eatShader :: Ptr Word8 -> Ptr Word8 -> Row -> Col -> (# Status, Ptr Word8, Row, Col #)
eatShader pos end row col =
  if pos >= end then
    (# Unending, pos, row, col #)
  else
    -- ...
```

This produces an `EndlessShader` error, which is reported as "ENDLESS SHADER" to the user.

Sources: [compiler/src/Parse/Shader.hs]()

## Design Philosophy

The Elm compiler's error reporting system is designed to provide user-friendly, actionable error messages. This philosophy is evident in the implementation of `toReport`, which generates detailed error messages with:

1. **Specific identification**: Pinpointing exactly what went wrong and where
2. **Actionable suggestions**: Providing concrete steps to fix the issue
3. **Educational explanations**: Including notes on language concepts and best practices

For example, when reporting a missing module name, the system not only indicates the problem but also provides a template for the correct syntax and explains the benefits of explicit exports over using `(..)`.

This focus on user-friendly error messages aligns with Elm's overall design goal of creating a language that prioritizes developer experience and productivity.

Sources: [compiler/src/Reporting/Error/Syntax.hs]()

## Implementation Details

The syntax error reporting system is implemented across several files:

- `Reporting/Error/Syntax.hs`: Defines error types and the `toReport` function
- `Parse/*.hs` modules: Detect errors during parsing
- `Reporting/Report.hs`: Defines the `Report` type structure
- `Reporting/Render/Code.hs`: Renders code snippets in error messages

The system uses Elm's positioning information (Region, Row, Col) to locate errors precisely within source files. The parser keeps track of its position as it processes the source code, which allows it to generate accurate error locations.

Several helper functions in `Reporting/Error/Syntax.hs` assist with common reporting patterns, such as:

- `toParseErrorReport`: Handles specific parse errors
- `toImportReport`: Generates reports for import-related errors
- `toExposingReport`: Creates reports for exposing-list errors
- `toWeirdEndReport`: Produces reports for unexpected tokens

These functions ensure consistency in error reporting across different types of syntax errors.

Sources: [compiler/src/Reporting/Error/Syntax.hs](), [compiler/src/Parse/Module.hs](), [compiler/src/Parse/Declaration.hs](), [compiler/src/Parse/Expression.hs](), [compiler/src/Parse/Space.hs](), [compiler/src/Parse/Symbol.hs](), [compiler/src/Parse/Number.hs](), [compiler/src/Parse/Type.hs](), [compiler/src/Parse/Shader.hs](), [compiler/src/Parse/Keyword.hs]()

---

# Page: Type Error Reporting

# Type Error Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/Reporting/Doc.hs](compiler/src/Reporting/Doc.hs)
- [compiler/src/Reporting/Error/Canonicalize.hs](compiler/src/Reporting/Error/Canonicalize.hs)
- [compiler/src/Reporting/Error/Docs.hs](compiler/src/Reporting/Error/Docs.hs)
- [compiler/src/Reporting/Error/Main.hs](compiler/src/Reporting/Error/Main.hs)
- [compiler/src/Reporting/Error/Pattern.hs](compiler/src/Reporting/Error/Pattern.hs)
- [compiler/src/Reporting/Error/Type.hs](compiler/src/Reporting/Error/Type.hs)
- [compiler/src/Reporting/Render/Code.hs](compiler/src/Reporting/Render/Code.hs)
- [compiler/src/Reporting/Render/Type.hs](compiler/src/Reporting/Render/Type.hs)
- [compiler/src/Reporting/Warning.hs](compiler/src/Reporting/Warning.hs)
- [hints/comparing-custom-types.md](hints/comparing-custom-types.md)
- [hints/comparing-records.md](hints/comparing-records.md)

</details>



This page documents the Type Error Reporting system in the Elm compiler, which is responsible for detecting type mismatches and generating clear, helpful error messages that guide users toward fixes. Unlike traditional compiler error messages, Elm's type errors are designed to be user-friendly with detailed explanations and suggestions.

For information about syntax error reporting, see [Syntax Error Reporting](#4.1). For information about build error reporting, see [Build Error Reporting](#4.3).

## System Overview

The Type Error Reporting system sits at a critical junction in the Elm compiler pipeline. It takes raw type inconsistencies detected during type checking and transforms them into human-readable diagnostic messages that help developers understand what went wrong and how to fix it.

```mermaid
flowchart TD
    TypeCheck["Type Checker"] -->|"Detects mismatch"| Error["Error.Type"]
    Error -->|"Processed by"| ToReport["toReport function"]
    ToReport -->|"Creates"| Report["User-friendly Report"]
    Report -->|"Rendered to"| CLI["Command Line Output"]
    
    subgraph "Type Error Data"
        Error --- Actual["Actual Type"]
        Error --- Expected["Expected Type"]
        Error --- Region["Code Region"]
        Error --- Context["Error Context"]
    end
    
    subgraph "Report Components"
        Report --- Title["Error Title"]
        Report --- Message["Error Message"]
        Report --- Snippet["Code Snippet"]
        Report --- Hints["Hints & Suggestions"]
    end
```

Sources: [compiler/src/Reporting/Error/Type.hs:43-47](), [compiler/src/Reporting/Error/Type.hs:169-179]()

## Error Types

The type error system handles three primary categories of type errors:

| Error Type | Description | When It Occurs |
|------------|-------------|----------------|
| BadExpr    | Expression with incorrect type | When a value doesn't match the expected type |
| BadPattern | Pattern with incorrect type | When a pattern match has type inconsistencies |
| InfiniteType | Recursive type definition | When a type refers to itself creating an infinite type |

```mermaid
classDiagram
    class Error {
        BadExpr(region, category, actualType, expectedType)
        BadPattern(region, category, actualType, expectedType)
        InfiniteType(region, name, overallType)
    }
    
    class Expected {
        NoExpectation(type)
        FromContext(region, context, type)
        FromAnnotation(name, arity, subContext, type)
    }
    
    class Context {
        ListEntry
        Negate
        OpLeft/OpRight
        IfCondition
        IfBranch
        CaseBranch
        CallArity
        CallArg
        RecordAccess
        RecordUpdate
        etc...
    }
    
    Error --> Expected : uses
    Error --> Context : uses
```

Sources: [compiler/src/Reporting/Error/Type.hs:43-47](), [compiler/src/Reporting/Error/Type.hs:53-57](), [compiler/src/Reporting/Error/Type.hs:59-72]()

## Error Contexts

The context in which a type error occurs is crucial for generating meaningful error messages. The system tracks detailed information about where and how the error happened:

| Context Category | Examples | Purpose |
|------------------|----------|---------|
| Expression | Function calls, operators, conditionals | Pinpoint where expression types don't match |
| Pattern | Destructuring, case matches | Identify pattern matching type issues |
| Annotation | Function definitions, type signatures | Compare implementation vs. declaration |

For each context, the system uses specialized formatting to explain the mismatch in a way that makes sense for that specific situation. For example, errors in function arguments will highlight parameter position, while errors in list elements will reference the index.

Sources: [compiler/src/Reporting/Error/Type.hs:59-72](), [compiler/src/Reporting/Error/Type.hs:118-124]()

## The Error Reporting Process

```mermaid
flowchart LR
    Error["Error Object"] --> toReport["toReport"]
    toReport --> Analysis{"Error Type?"}
    Analysis -->|"BadExpr"| toExprReport["toExprReport"]
    Analysis -->|"BadPattern"| toPatternReport["toPatternReport"]
    Analysis -->|"InfiniteType"| toInfiniteReport["toInfiniteReport"]
    
    toExprReport --> FormatType["Type Comparison"]
    toPatternReport --> FormatType
    toInfiniteReport --> FormatType
    
    FormatType --> AddHints["Add Hints"]
    AddHints --> RenderCode["Render Code Snippet"]
    RenderCode --> FinalReport["Final Report"]
```

When a type error is detected, the following process occurs:

1. An `Error` value is created with the region, context, actual type, and expected type
2. The `toReport` function routes the error to a specialized handler based on its type
3. The handler creates a user-friendly message with contextual information
4. Type information is formatted in a readable way using the localizer
5. Specific hints and suggestions are added based on the error context
6. Code snippets are rendered to show exactly where the error occurred
7. The final report is formatted and displayed to the user

Sources: [compiler/src/Reporting/Error/Type.hs:169-179](), [compiler/src/Reporting/Error/Type.hs:649-704](), [compiler/src/Reporting/Error/Type.hs:186-272]()

## Type Comparison and Display

A critical part of the error reporting is showing the difference between expected and actual types. The system uses sophisticated formatting to make type differences clear:

```mermaid
flowchart TD
    TypeComparison["typeComparison function"] --> Formatting["Format Types"]
    Formatting --> Highlight["Highlight Differences"]
    Highlight --> AddCategory["Add Category Context"]
    AddCategory --> AddHints["Add Problem-Specific Hints"]
    
    subgraph "Problem Hints"
        IntFloat["Int vs Float conversion"]
        StringConversion["String conversion hints"]
        ArityMismatch["Argument count mismatch"]
        FieldMissing["Missing record fields"]
        FieldTypo["Field name typos"]
    end
    
    AddHints --> Problem{"Problem Type?"}
    Problem --> IntFloat
    Problem --> StringConversion
    Problem --> ArityMismatch
    Problem --> FieldMissing
    Problem --> FieldTypo
```

The type comparison process:

1. Takes the actual and expected types
2. Creates side-by-side documentation of both types
3. Highlights where they differ
4. Adds contextual explanation based on the category of value
5. Adds specific hints based on common type errors (e.g., Int/Float conversion)

Sources: [compiler/src/Reporting/Error/Type.hs:313-326](), [compiler/src/Reporting/Error/Type.hs:371-442]()

## Special Error Handling

The system includes specialized handling for common error patterns:

### Record Field Errors

When a record doesn't have an expected field, the system suggests similar field names that might be typos:

```mermaid
flowchart LR
    RecordError["Record Field Error"] --> CheckFields["Check Available Fields"]
    CheckFields --> FindSimilar["Find Similar Names"]
    FindSimilar --> Suggest["Suggest Corrections"]
    Suggest --> Format["Format With Record Example"]
```

Sources: [compiler/src/Reporting/Error/Type.hs:842-918](), [compiler/src/Reporting/Error/Type.hs:968-986]()

### Operator Type Mismatches

For operators like `+`, `-`, `*`, the system provides specialized messages with appropriate suggestions:

```mermaid
flowchart TD
    OperatorError["Operator Error"] --> WhichOp{"Which Operator?"}
    WhichOp -->|"+"| Addition["Addition Context"]
    WhichOp -->|"*"| Multiplication["Multiplication Context"]
    WhichOp -->|"-"| Subtraction["Subtraction Context"]
    WhichOp -->|"/"| Division["Division Context"]
    
    Addition --> CheckTypes{"Types?"}
    CheckTypes -->|"String"| StringAdd["String Concatenation Hint"]
    CheckTypes -->|"List"| ListAdd["List Concatenation Hint"]
    CheckTypes -->|"Number"| NumberAdd["Numeric Addition Hint"]
```

Sources: [compiler/src/Reporting/Error/Type.hs:996-1084]()

## Code Snippet Rendering

An important aspect of the error reporting is showing the relevant code with highlighting:

```mermaid
flowchart LR
    Region["Error Region"] --> LoadSource["Load Source Code"]
    LoadSource --> ExtractLines["Extract Relevant Lines"]
    ExtractLines --> FormatLineNumbers["Format Line Numbers"]
    FormatLineNumbers --> HighlightError["Highlight Error Location"]
    HighlightError --> RenderSnippet["Render Final Snippet"]
```

The code snippet rendering:
1. Takes the region where the error occurred
2. Extracts the relevant lines from the source code
3. Formats them with line numbers
4. Adds highlighting to show exactly where the error is
5. Combines with the error message to create a clear visual indication of the problem

Sources: [compiler/src/Reporting/Render/Code.hs:51-58](), [compiler/src/Reporting/Render/Code.hs:93-112]()

## Problem-Specific Hints

The system provides specialized hints for common type problems:

| Problem | Hint |
|---------|------|
| Int/Float mismatch | Explains Elm doesn't implicitly convert between them, suggests `toFloat` or `round` |
| String/Int conversion | Suggests using `String.fromInt` or `String.toInt` functions |
| Missing record fields | Lists which fields are missing from a record |
| Field name typos | Suggests similar field names that might be what the user intended |
| Arity mismatches | Explains when functions have too many or too few arguments |

Sources: [compiler/src/Reporting/Error/Type.hs:371-517]()

## Advanced Type Error Handling

For more complex type errors, the system includes specialized handling:

### Infinite Type Errors

When a type would lead to an infinite recursion:

```mermaid
flowchart TD
    InfiniteType["InfiniteType Error"] --> toInfiniteReport["toInfiniteReport"]
    toInfiniteReport --> ShowRecursive["Show Recursive Reference"]
    ShowRecursive --> ExplainProblem["Explain Infinite Type Problem"]
    ExplainProblem --> SuggestFix["Suggest How To Fix"]
```

### Rigid Type Variables

When type variables have conflicting constraints:

```mermaid
flowchart TD
    RigidVar["Rigid Type Variable Error"] --> badRigidVar["badRigidVar"]
    badRigidVar --> ExplainTypeVar["Explain Type Variable Constraints"]
    ExplainTypeVar --> SuggestAnnotation["Suggest Type Annotation Changes"]
```

Sources: [compiler/src/Reporting/Error/Type.hs:523-642]()

## Integration with Type Checker

The Type Error Reporting system is tightly integrated with the type checker. When the type checker encounters a mismatch, it creates an `Error` object that captures all the necessary context, which is then passed to the error reporting system.

While the details of the type checking algorithm are outside the scope of this document (see [Type Checking](#2.2)), it's important to understand that the quality of error messages depends on the information captured during type checking.

## Conclusion

The Type Error Reporting system in Elm is designed to provide clear, helpful error messages that go beyond simply stating that types don't match. By capturing rich contextual information and providing specialized handling for common error patterns, it helps users understand and fix type errors quickly.

The combination of:
- Precise error localization
- Clear type comparisons
- Contextual hints and suggestions
- Rendered code snippets

Creates an error reporting experience that significantly improves the developer experience when working with Elm's type system.

---

# Page: Build Error Reporting

# Build Error Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/src/Build.hs](builder/src/Build.hs)
- [builder/src/Deps/Bump.hs](builder/src/Deps/Bump.hs)
- [builder/src/Elm/Details.hs](builder/src/Elm/Details.hs)
- [builder/src/Elm/Outline.hs](builder/src/Elm/Outline.hs)
- [builder/src/Generate.hs](builder/src/Generate.hs)
- [builder/src/Reporting/Exit.hs](builder/src/Reporting/Exit.hs)
- [builder/src/Stuff.hs](builder/src/Stuff.hs)
- [terminal/src/Bump.hs](terminal/src/Bump.hs)
- [terminal/src/Develop.hs](terminal/src/Develop.hs)
- [terminal/src/Develop/Generate/Help.hs](terminal/src/Develop/Generate/Help.hs)
- [terminal/src/Develop/Generate/Index.hs](terminal/src/Develop/Generate/Index.hs)
- [terminal/src/Develop/Socket.hs](terminal/src/Develop/Socket.hs)
- [terminal/src/Develop/StaticFiles.hs](terminal/src/Develop/StaticFiles.hs)
- [terminal/src/Develop/StaticFiles/Build.hs](terminal/src/Develop/StaticFiles/Build.hs)
- [terminal/src/Diff.hs](terminal/src/Diff.hs)
- [terminal/src/Install.hs](terminal/src/Install.hs)
- [terminal/src/Make.hs](terminal/src/Make.hs)
- [terminal/src/Publish.hs](terminal/src/Publish.hs)
- [terminal/src/Repl.hs](terminal/src/Repl.hs)

</details>



This page documents how the Elm compiler captures, formats, and reports errors that occur during the build process. The build error reporting system is responsible for translating internal compiler errors into helpful, user-friendly messages that assist developers in resolving issues in their code.

For information about error reporting specific to syntax errors, see [Syntax Error Reporting](#4.1), and for type errors, see [Type Error Reporting](#4.2).

## Overview of Build Error Reporting

The Elm compiler is known for its user-friendly error messages. When a build error occurs, it is captured by the build system, transformed into a structured report, and displayed to the user with contextual information and suggestions for how to fix the issue.

### Error Reporting Flow

```mermaid
graph TD
    Command["Command (elm make, elm reactor)"] --> Make["Make.run"]
    Make --> Build["Build.fromPaths / Build.fromExposed"]
    Build --> Error["Error Detection"]
    Error --> Capture["Error captured as BuildProblem"]
    Capture --> Convert["makeToReport converts to Report"]
    Convert --> Display["Report displayed to user"]
```

Sources: [terminal/src/Make.hs:66-73](), [builder/src/Build.hs:137-163](), [builder/src/Reporting/Exit.hs:69-81]()

## Types of Build Errors

The build system handles several categories of errors, each with its own specialized handling and reporting logic.

```mermaid
graph TD
    MakeErr["Make Error"] --> MakeNoOutline["MakeNoOutline: No elm.json found"]
    MakeErr --> MakeBadDetails["MakeBadDetails: Invalid project details"]
    MakeErr --> MakeCannotBuild["MakeCannotBuild: Build process failed"]
    MakeErr --> MakeOther["Other specific errors"]
    
    MakeCannotBuild --> BuildProblem["BuildProblem"]
    
    BuildProblem --> BuildProjectProblem["BuildProjectProblem: Project structure issues"]
    BuildProblem --> BuildBadModules["BuildBadModules: Module compilation errors"]
    
    BuildProjectProblem --> BP_Cycle["BP_Cycle: Cyclic dependencies"]
    BuildProjectProblem --> BP_MissingExposed["BP_MissingExposed: Missing exposed modules"]
    BuildProjectProblem --> BP_RootNameDuplicate["BP_RootNameDuplicate: Duplicate module names"]
    BuildProjectProblem --> BP_CannotLoadDependencies["BP_CannotLoadDependencies: Dependency loading failed"]
```

Sources: [builder/src/Reporting/Exit.hs:85-118](), [builder/src/Reporting/Exit.hs:574-586](), [builder/src/Reporting/Exit.hs:774-783]()

### Major Error Categories

1. **Project Structure Errors**:
   - Missing `elm.json` file
   - Invalid `elm.json` format
   - Cyclic module dependencies
   - Missing exposed modules
   - Duplicate module names

2. **Module Compilation Errors**:
   - Syntax errors
   - Type errors
   - Import errors
   - Dependency resolution errors

3. **Build Configuration Errors**:
   - Conflicting build flags (e.g., both `--optimize` and `--debug`)
   - Incorrect application/package structure
   - Missing main module when generating HTML

Sources: [builder/src/Build.hs:612-632](), [builder/src/Build.hs:774-783](), [terminal/src/Make.hs:134-135]()

## Error Report Structure

Error reports in Elm are designed to be informative and actionable. Each report follows a consistent structure to help users quickly understand and resolve issues.

```mermaid
graph TD
    Report["Error Report"] --> Title["Title: Short error description"]
    Report --> Location["Location: File path (if applicable)"]
    Report --> Description["Description: What went wrong"]
    Report --> Details["Details: Context information"]
    Report --> Suggestions["Suggestions: How to fix the issue"]
```

Sources: [builder/src/Reporting/Exit.hs:100-108](), [builder/src/Reporting/Exit.hs:126-132]()

### Example Error Report Structure

For a `MakeNoOutline` error (when no `elm.json` file is found), the report includes:
- Title: "WHAT ARE YOU TRYING TO DO?"
- Description: Explanation that `elm.json` is missing
- Suggestions: Instructions to run `elm init` to create a new project

For a module dependency cycle error, the report includes:
- Title: "IMPORT CYCLE"
- Description: Details about the circular dependency
- A visualization of the dependency cycle
- Suggestions for breaking the cycle

Sources: [builder/src/Reporting/Exit.hs:85-93](), [builder/src/Reporting/Exit.hs:574-586]()

## Error Reporting Implementation

### Error Capture and Transformation

At the core of the build error reporting system is the transformation from internal error representations to user-friendly reports. This happens through a series of functions that convert specific error types to error reports.

```mermaid
graph TD
    Error["Error Detection"] --> BuildProblem["BuildProblem / Make"]
    BuildProblem --> makeToReport["makeToReport"]
    makeToReport --> toBuildProblemReport["toBuildProblemReport (for BuildProblem)"]
    toBuildProblemReport --> Report["Help.report / Help.docReport"]
    Report --> renderReport["Report Rendering"]
    renderReport --> toString["toString: Text format"] 
    renderReport --> toStderr["toStderr: Terminal output"]
    renderReport --> toJson["toJson: JSON format"]
```

Sources: [builder/src/Reporting/Exit.hs:69-81](), [builder/src/Reporting/Exit.hs:25-27]()

Key functions involved in this process:
- `makeToReport`: Converts `Make` errors to reports
- `toBuildProblemReport`: Converts `BuildProblem` to reports 
- `Help.report` and `Help.docReport`: Create structured error reports
- `toString`, `toStderr`, and `toJson`: Format reports for different output methods

Sources: [builder/src/Reporting/Exit.hs:69-81](), [builder/src/Reporting/Exit.hs:25-27]()

## Integration with Build System

The build error reporting system is tightly integrated with the build system to ensure that errors at any stage of compilation are properly captured and reported.

1. **Initial Build Setup**:
   - When the build process starts with `Make.run`, it sets up error handling using `Reporting.attemptWithStyle`
   - This function captures all errors and processes them with `Exit.makeToReport`

2. **Module Compilation**:
   - During module compilation in `Build.fromExposed` or `Build.fromPaths`, errors at various stages are captured
   - These errors are converted to `BuildProblem` types

3. **Report Generation**:
   - The captured errors are processed through `makeToReport` and related functions
   - The resulting reports are displayed to the user

Sources: [terminal/src/Make.hs:66-73](), [builder/src/Build.hs:137-163](), [builder/src/Build.hs:774-783]()

## Report Formatting and Display

The final stage of build error reporting is formatting the report for display to the user. Elm supports multiple output formats:

1. **Terminal Output** (via `toStderr`):
   - Formatted with color-coding (when supported)
   - Clear visual separation between error sections
   - Aligned code snippets with error indicators

2. **Plain Text** (via `toString`):
   - Unformatted text for non-terminal environments
   - Maintains the same structural information as terminal output

3. **JSON** (via `toJson`):
   - Machine-readable format for integration with editors and tools
   - Contains all the same information as the human-readable formats

Sources: [builder/src/Reporting/Exit.hs:69-81]()

## Table of Build Error Types and Their Handling

| Error Type | Description | Reporting Function | Example Situation |
|------------|-------------|-------------------|-------------------|
| `MakeNoOutline` | No elm.json file found | `Help.report` | Running `elm make` outside a project directory |
| `MakeBadDetails` | Invalid project details | `Help.report` | Malformed elm.json file |
| `MakeCannotBuild` | Failure during build process | `toBuildProblemReport` | Syntax errors, type errors, etc. |
| `BP_Cycle` | Cyclic module dependencies | Custom report | Module A imports B, B imports C, C imports A |
| `BP_MissingExposed` | Missing exposed modules | Custom report | elm.json declares modules that don't exist |
| `BuildBadModules` | Module compilation errors | `toBadModulesReport` | Syntax or type errors in modules |

Sources: [builder/src/Reporting/Exit.hs:85-118](), [builder/src/Reporting/Exit.hs:612-632]()

## Error Detection Points

The build process has several key points where errors may be detected:

```mermaid
graph TD
    Build["Build Process"] --> Parse["1. Parse source files"]
    Parse --> Crawl["2. Crawl dependencies"]
    Crawl --> Check["3. Check for cycles"]
    Check --> Compile["4. Compile modules"]
    Compile --> Finalize["5. Finalize artifacts"]
    
    Parse -->|"Syntax errors"| Error1["SyntaxError"]
    Crawl -->|"Missing modules"| Error2["ImportError"]
    Check -->|"Cyclic dependencies"| Error3["CycleError"]
    Compile -->|"Type errors"| Error4["TypeError"]
    Finalize -->|"Build config errors"| Error5["ConfigError"]
    
    Error1 --> Report["Error Report"]
    Error2 --> Report
    Error3 --> Report
    Error4 --> Report
    Error5 --> Report
```

Sources: [builder/src/Build.hs:313-334](), [builder/src/Build.hs:574-586](), [builder/src/Build.hs:702-737]()

Each detection point has specialized error handling that captures contextual information to create more helpful error messages.

## Conclusion

The build error reporting system in Elm is designed to help developers quickly understand and fix issues in their code. By providing clear, contextual, and helpful error messages at each stage of the build process, it significantly improves the development experience. 

The system's design ensures that errors are captured with enough context to generate informative reports, which are then formatted appropriately for the output medium. This approach helps maintain Elm's reputation for excellent developer experience and friendly error messages.

---

# Page: Installation and Distribution

# Installation and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [installers/linux/Dockerfile](installers/linux/Dockerfile)
- [installers/npm/.gitignore](installers/npm/.gitignore)
- [installers/npm/PUBLISHING.md](installers/npm/PUBLISHING.md)
- [installers/npm/bin/elm](installers/npm/bin/elm)
- [installers/npm/binary.js](installers/npm/binary.js)
- [installers/npm/install.js](installers/npm/install.js)
- [installers/npm/package.json](installers/npm/package.json)

</details>



This document explains how the Elm compiler is packaged, distributed, and installed across different platforms. It covers the architecture of the installation system, the npm package structure, and the binary distribution process.

For details about package publishing and the package registry, see [Package Publishing](#3.4).

## 1. Distribution Architecture Overview

The Elm compiler is distributed through two primary methods:
1. Pre-built binaries for different platforms via GitHub releases
2. An npm package system that downloads the appropriate binary for the user's platform

The distribution system aims to make installation as simple as possible while supporting multiple platforms (macOS x64/ARM, Linux x64/ARM, Windows x64).

```mermaid
flowchart TD
    subgraph "Distribution Architecture"
        A["GitHub Release"] --> B1["Linux Binary"]
        A --> B2["macOS Intel Binary"]
        A --> B3["macOS ARM Binary"]
        A --> B4["Windows Binary"]
        
        B1 --> C1["@elm_binaries/linux_x64"]
        B2 --> C2["@elm_binaries/darwin_x64"]
        B3 --> C3["@elm_binaries/darwin_arm64"]
        B4 --> C4["@elm_binaries/win32_x64"]
        
        C1 --> D["Main NPM Package (elm)"]
        C2 --> D
        C3 --> D
        C4 --> D
        
        D --> E["Global 'elm' Command"]
    end
```

Sources: [installers/npm/package.json](), [installers/npm/PUBLISHING.md:1-84]()

## 2. Binary Package System

The Elm distribution uses a two-tier npm package system consisting of:

1. A main `elm` package that contains the installer logic
2. Platform-specific binary packages that contain the actual Elm executable

### 2.1 Binary Packages

Each binary package is scoped under `@elm_binaries` and named according to the platform it supports:

| Binary Package | Platform | CPU Architecture |
|----------------|----------|------------------|
| `@elm_binaries/darwin_arm64` | macOS | ARM64 (Apple Silicon) |
| `@elm_binaries/darwin_x64` | macOS | x64 (Intel) |
| `@elm_binaries/linux_x64` | Linux | x64 |
| `@elm_binaries/win32_x64` | Windows | x64 |

Each binary package specifies its OS and CPU compatibility in its package.json, ensuring that npm only installs the appropriate package for the user's platform.

Sources: [installers/npm/package.json:37-43](), [installers/npm/PUBLISHING.md:7-26]()

### 2.2 Main npm Package Structure

The main `elm` npm package has the following structure:

```mermaid
graph TD
    subgraph "Main npm Package (elm)"
        A["package.json"] --> B["install.js"]
        B --> C["binary.js"]
        A --> D["bin/elm"]
        C --> D
    end
```

Key files:
- `package.json`: Declares the package metadata and optional dependencies on binary packages
- `install.js`: A simple entry point that runs the binary setup logic
- `binary.js`: Core logic for platform detection and binary setup
- `bin/elm`: Script that serves as the entry point for running the Elm compiler

Sources: [installers/npm/package.json:1-44](), [installers/npm/install.js](), [installers/npm/binary.js](), [installers/npm/bin/elm]()

## 3. NPM Installation Process

The npm installation process is designed to handle different platforms and provide helpful error messages when installation fails.

```mermaid
flowchart TD
    subgraph "NPM Installation Process"
        A["npm install elm"] --> B["Run install.js"]
        B --> C["Call binary.js"]
        C --> D{"Platform\nSupported?"}
        
        D -- "No" --> E["Show Error\nwith Platform Info"]
        D -- "Yes" --> F["Find Binary\nPackage"]
        
        F --> G{"Package\nFound?"}
        G -- "No" --> H["Show Error\nabout Missing Package"]
        G -- "Yes" --> I{"Platform is\nWindows?"}
        
        I -- "Yes" --> J["Return Binary Path"]
        I -- "No" --> K["Replace JS script\nwith Hard Link\nto Binary"]
    end
```

### 3.1 Platform Detection

The installation process first checks if the user's platform is supported by examining the platform and architecture:

```javascript
var subPackageName = '@elm_binaries/' + process.platform + '_' + process.arch;
```

The function `verifyPlatform()` checks if this combination exists in the `optionalDependencies` section of package.json. If not, it displays an error message recommending alternative installation methods.

Sources: [installers/npm/binary.js:16-90]()

### 3.2 Binary Setup

For supported platforms, the system:

1. Determines the filename (`elm` or `elm.exe` for Windows)
2. Finds the path to the binary in the installed binary package
3. For non-Windows platforms:
   - Creates a hard link to the binary in the `bin` directory
   - This optimization reduces startup time by directly executing the native binary instead of going through the Node.js script

Sources: [installers/npm/binary.js:21-66]()

### 3.3 Binary Execution

The `bin/elm` script serves as the entry point for the Elm command. It handles platform-specific differences:

- On Mac and Linux, after the first run, npm's symlink will point directly to the hard-linked binary
- On Windows, the script is always executed first and then calls the actual binary

This ensures consistent behavior across platforms while optimizing for performance where possible.

Sources: [installers/npm/bin/elm:1-28]()

## 4. Building Platform-Specific Binaries

The Elm compiler is built for different platforms to create the binaries distributed through GitHub releases and the npm packages.

### 4.1 Linux Build Process

For Linux, a Docker-based build process is used:

```mermaid
flowchart TD
    subgraph "Linux Build Process"
        A["Alpine Linux\nDocker Image"] --> B["Install GHC and\nBuild Dependencies"]
        B --> C["Copy Elm Source Code"]
        C --> D["Build with Cabal"]
        D --> E["Create Statically\nLinked Binary"]
        E --> F["Strip Debug Symbols"]
        F --> G["Export Binary from\nDocker Container"]
        G --> H["Compress with gzip"]
    end
```

The Linux build uses Alpine Linux with GHC 8.6.5, creating a statically linked binary that works across different Linux distributions. Debug symbols are stripped to reduce the file size.

Sources: [installers/linux/Dockerfile:1-40](), [.travis.yml:1-22]()

### 4.2 Continuous Integration

Travis CI is used to automate the Linux build and release process:

1. When a tag is pushed to the master branch, Travis builds the Linux binary using Docker
2. The binary is compressed with gzip
3. The compressed binary is automatically deployed to GitHub releases

The automated process ensures consistency in the build environment and simplifies releasing new versions.

Sources: [.travis.yml:1-29]()

## 5. Publishing Process

The process of publishing new Elm versions involves several steps to ensure that all platforms are properly supported.

### 5.1 GitHub Release Creation

First, a GitHub release is created with binary files for all supported platforms:

1. `binary-for-mac-64-bit.gz`
2. `binary-for-mac-arm-64-bit.gz`
3. `binary-for-linux-64-bit.gz`
4. `binary-for-linux-arm-64-bit.gz`
5. `binary-for-windows-64-bit.gz`

Each binary is created by compressing the executable for that platform using gzip.

Sources: [installers/npm/PUBLISHING.md:31-41]()

### 5.2 Binary Package Publishing

Next, each binary package is updated and published:

1. Place the correct binary file in each package directory
2. Update the version of each binary package
3. Update the main package's `optionalDependencies` to point to the new binary package versions
4. Publish each binary package to npm with `--access=public`

This staged approach allows for individually updating specific platform binaries if needed.

Sources: [installers/npm/PUBLISHING.md:42-84]()

### 5.3 Main Package Publishing

Finally, the main `elm` package is published:

1. A beta version is published first for testing
2. After validation, the final version is published
3. A version tag (e.g., `latest-0.19.1`) is created to provide a stable reference for that major version

This process ensures that users can easily install the latest version or a specific previous version if needed.

Sources: [installers/npm/PUBLISHING.md:85-132]()

## 6. Alternative Installation Methods

While the npm installer is the most common installation method, direct binary downloads are also supported:

1. Users can download the appropriate binary from GitHub releases
2. Platform-specific installation methods (e.g., package managers) may be available

These alternative methods are useful for:
- Users with platforms not supported by the npm installer
- Development environments where npm is not available or preferred
- Users who need multiple Elm versions installed

Sources: [README.md:10-14](), [installers/npm/binary.js:96-108]()

---

# Page: NPM Installation System

# NPM Installation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [installers/npm/.gitignore](installers/npm/.gitignore)
- [installers/npm/PUBLISHING.md](installers/npm/PUBLISHING.md)
- [installers/npm/bin/elm](installers/npm/bin/elm)
- [installers/npm/binary.js](installers/npm/binary.js)
- [installers/npm/install.js](installers/npm/install.js)
- [installers/npm/package.json](installers/npm/package.json)

</details>



## Purpose and Scope

This document explains the npm installation system for the Elm compiler, focusing on how the Elm binaries are distributed through npm and executed on a user's machine. It covers the package structure, installation process, and command execution flow. For information about binary releases themselves, see [Binary Releases](#5.2).

## System Overview

The npm installation system for Elm uses a two-tier package approach: a main npm package (`elm`) that users install, and a set of platform-specific binary packages that contain the actual Elm compiler executable. This architecture leverages npm's optional dependencies feature to ensure only the appropriate binary for the user's platform is downloaded.

```mermaid
flowchart TB
    subgraph "npm install elm"
        User["User runs npm install"]
        Main["Main npm package (elm)"]
        Detect["Platform detection"]
        Binary["Platform-specific binary package"]
        Install["Install script (install.js)"]
        
        User --> Main
        Main --> Detect
        Detect --> Binary
        Main --> Install
        Binary --> Install
    end
    
    Install --> Elm["Elm binary ready to use"]
```

Sources: [installers/npm/package.json:1-44](), [installers/npm/install.js:1-2](), [installers/npm/binary.js:1-123]()

## Package Architecture

The Elm npm installation system consists of the following components:

```mermaid
flowchart TB
    subgraph "Main Package (elm)"
        package["/package.json"]
        install["/install.js"]
        binary["/binary.js"]
        bin["/bin/elm"]
    end
    
    subgraph "Binary Packages"
        darwin_arm64["@elm_binaries/darwin_arm64"]
        darwin_x64["@elm_binaries/darwin_x64"]
        linux_x64["@elm_binaries/linux_x64"]
        win32_x64["@elm_binaries/win32_x64"]
    end
    
    package --> |"optionalDependencies"| darwin_arm64
    package --> |"optionalDependencies"| darwin_x64
    package --> |"optionalDependencies"| linux_x64
    package --> |"optionalDependencies"| win32_x64
    
    package --> |"scripts.install"| install
    install --> binary
    bin --> binary
```

Sources: [installers/npm/package.json:1-44](), [installers/npm/binary.js:1-123](), [installers/npm/bin/elm:1-29]()

### Main Package

The main `elm` package defines:

1. The entry point for users (`bin/elm`)
2. The installation script (`install.js`)
3. Optional dependencies for each supported platform

```
{
  "name": "elm",
  "bin": { "elm": "bin/elm" },
  "scripts": {
    "install": "node install.js"
  },
  "optionalDependencies": {
    "@elm_binaries/darwin_arm64": "0.19.1-0",
    "@elm_binaries/darwin_x64": "0.19.1-0",
    "@elm_binaries/linux_x64": "0.19.1-0",
    "@elm_binaries/win32_x64": "0.19.1-0"
  }
}
```

Sources: [installers/npm/package.json:1-44]()

### Binary Packages

Each platform-specific binary package contains:
- An Elm executable for a specific platform (OS + CPU architecture)
- Package metadata that specifies which platform it works with

For example, a binary package for macOS on ARM64 would declare:

```
{
  "os": ["darwin"],
  "cpu": ["arm64"]
}
```

Sources: [installers/npm/PUBLISHING.md:1-133]()

## Installation Process

When a user runs `npm install elm`, the following process occurs:

```mermaid
sequenceDiagram
    participant User
    participant npm
    participant Main as Main Package
    participant Binary as Binary Package
    participant install.js
    participant binary.js
    
    User->>npm: npm install elm
    npm->>Main: Download main package
    npm->>npm: Determine platform (OS + arch)
    npm->>Binary: Download matching binary package
    npm->>install.js: Run post-install script
    install.js->>binary.js: Require and execute
    binary.js->>binary.js: Verify platform
    binary.js->>binary.js: Find binary path
    
    alt Non-Windows platforms
        binary.js->>binary.js: Create hard link to binary
        binary.js->>binary.js: Replace bin/elm with binary
    end
    
    binary.js-->>install.js: Return binary path
    install.js-->>npm: Complete installation
    npm-->>User: Installation complete
```

Sources: [installers/npm/install.js:1-2](), [installers/npm/binary.js:1-123]()

### Platform Detection and Binary Selection

The system uses npm's optional dependency resolution to download only the binary package that matches the user's platform:

1. The main package declares optional dependencies on all binary packages
2. npm checks the user's platform (OS + CPU architecture)
3. npm only downloads the binary package that matches the platform
4. If no matching binary exists, npm still considers the installation successful, but the system will show an error when the user tries to run `elm`

The platform detection code in `binary.js` verifies that the current platform has a supported binary:

```javascript
var subPackageName = '@elm_binaries/' + process.platform + '_' + process.arch;

verifyPlatform(version, subPackageName);
```

Sources: [installers/npm/binary.js:13-19]()

### Post-Installation Optimization

After installation, the system optimizes command execution on Unix-like platforms (macOS, Linux) by:

1. Finding the binary in the downloaded package
2. Creating a hard link to replace the Node.js script in `bin/elm` with the actual binary
3. This allows for direct execution of the Elm binary without Node.js overhead

This optimization is skipped on Windows (where binaries must have `.exe` extension) and when using Yarn Berry (which always invokes Node).

Sources: [installers/npm/binary.js:39-65]()

## Command Execution Flow

When a user runs the `elm` command, the execution flow depends on the platform and installation conditions:

```mermaid
flowchart TD
    User["User runs 'elm' command"]
    
    subgraph "Command Resolution"
        npm["npm bin resolution"]
        direction LR
        
        subgraph "Optimized path (Unix)"
            direct["Direct binary execution"]
        end
        
        subgraph "Standard path"
            node["Node.js invocation"]
            wrapper["bin/elm wrapper"]
            find["binary.js finds binary"]
            spawn["Spawn binary process"]
        end
    end
    
    User --> npm
    npm --> direct
    npm --> node
    node --> wrapper
    wrapper --> find
    find --> spawn
```

Sources: [installers/npm/bin/elm:1-29](), [installers/npm/binary.js:1-123]()

### Optimized Execution (Unix-like platforms)

If the post-installation optimization succeeded:
1. The `bin/elm` file is replaced with a hard link to the actual binary
2. When the user runs `elm`, the binary executes directly
3. No Node.js process is involved, resulting in faster startup

Sources: [installers/npm/binary.js:54-58]()

### Standard Execution

If the optimization couldn't be applied (Windows, Yarn Berry, or `--ignore-scripts`):
1. When the user runs `elm`, npm executes the Node.js script at `bin/elm`
2. This script calls `binary.js` to find the appropriate binary
3. It then spawns a child process to execute that binary with the provided arguments

```javascript
var binaryPath = require('../binary.js')();
child_process
    .spawn(binaryPath, process.argv.slice(2), { stdio: 'inherit' })
    .on('exit', process.exit);
```

Sources: [installers/npm/bin/elm:25-28]()

## Platform-Specific Considerations

### Windows Considerations

On Windows:
- Binaries must have the `.exe` extension
- npm creates both `.cmd` and bash wrapper scripts
- The Node.js script is always used (no direct binary execution)

Sources: [installers/npm/bin/elm:15-22](), [installers/npm/binary.js:21-46]()

### Package Manager Considerations

Different behavior occurs with different package managers:

| Package Manager | Behavior |
|----------------|----------|
| npm | Full optimization possible on Unix platforms |
| Yarn 1.x | Full optimization possible on Unix platforms |
| Yarn Berry (2+) | Always uses Node.js wrapper (no optimization) |
| npm with `--ignore-scripts` | Uses Node.js wrapper; shows helpful message on first run |

The system detects Yarn Berry through user agent detection:

```javascript
var isYarnBerry = /\byarn\/(?!1\.)/.test(process.env.npm_config_user_agent || "");
```

Sources: [installers/npm/binary.js:40-41](), [installers/npm/bin/elm:6-8]()

## Error Handling

The system provides helpful error messages in various failure scenarios:

1. **Unsupported platform**: If the user's platform doesn't match any available binary
2. **Missing binary package**: If the binary package could not be installed (e.g., with `--no-optional` flag)
3. **Permission issues**: If there are problems writing the binary to disk

All error messages include a link to the GitHub releases page, so users can download the binary directly.

Sources: [installers/npm/binary.js:72-122]()

## Publishing Process

The npm installer publishing process involves:

1. Creating platform-specific binaries
2. Publishing each binary package separately
3. Updating the main package to reference the correct binary versions
4. Publishing the main package

See [PUBLISHING.md](installers/npm/PUBLISHING.md) for detailed instructions on the publishing workflow.

Sources: [installers/npm/PUBLISHING.md:1-133]()

---

# Page: Binary Releases

# Binary Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [installers/linux/Dockerfile](installers/linux/Dockerfile)
- [installers/npm/.gitignore](installers/npm/.gitignore)
- [installers/npm/PUBLISHING.md](installers/npm/PUBLISHING.md)
- [installers/npm/bin/elm](installers/npm/bin/elm)
- [installers/npm/binary.js](installers/npm/binary.js)
- [installers/npm/install.js](installers/npm/install.js)
- [installers/npm/package.json](installers/npm/package.json)

</details>



This page documents how the Elm compiler is built, packaged, and distributed as platform-specific binaries. It covers the build process, distribution channels, and installation mechanisms. For information about the npm installation system specifically, see [NPM Installation System](#5.1).

## Overview

The Elm compiler is distributed as platform-specific binary executables for different operating systems and architectures. These binaries are created from the Haskell source code and packaged for distribution through GitHub releases and npm.

```mermaid
flowchart TD
    subgraph "Source Code"
        A["Elm Compiler Source"]
    end

    subgraph "Build Process"
        B["Build System"]
        C["Travis CI"]
    end

    subgraph "Distribution"
        D["GitHub Releases"]
        E["npm Packages"]
    end

    subgraph "Installation"
        F["Direct Download"]
        G["npm install elm"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
```

Sources: [.travis.yml](), [installers/npm/PUBLISHING.md:1-132]()

## Binary Formats and Platforms

Elm compiler binaries are built for the following platforms:

| Platform | Architecture | File Name | Package Name |
|----------|--------------|-----------|--------------|
| macOS | x64 | binary-for-mac-64-bit.gz | @elm_binaries/darwin_x64 |
| macOS | ARM64 | binary-for-mac-arm-64-bit.gz | @elm_binaries/darwin_arm64 |
| Linux | x64 | binary-for-linux-64-bit.gz | @elm_binaries/linux_x64 |
| Linux | ARM64 | binary-for-linux-arm-64-bit.gz | @elm_binaries/linux_arm64 |
| Windows | x64 | binary-for-windows-64-bit.gz | @elm_binaries/win32_x64 |

Each binary is a compiled executable that contains the entire Elm compiler toolchain, including the parser, type checker, and JavaScript code generator.

Sources: [installers/npm/package.json:37-43](), [installers/npm/PUBLISHING.md:31-38]()

## Build Process

### Linux Build Process

The Linux binary is built using Docker with a specific Alpine Linux environment. This ensures consistent builds regardless of the host system.

```mermaid
flowchart TD
    A["Elm Source Code"] --> B["Docker Build Process"]
    B --> C["Alpine Linux<br>Container"]
    C --> D["GHC & Cabal<br>Installation"]
    D --> E["Compile Elm<br>with Static Linking"]
    E --> F["Strip Debug<br>Symbols"]
    F --> G["Linux Binary"]
    G --> H["Compress with gzip"]
    H --> I["binary-for-linux-64-bit.gz"]
```

The Dockerfile specifies:
1. Alpine Linux 3.11 as the base image with GHC 8.6.5
2. Installation of required build dependencies
3. Compilation with static linking for portability
4. Stripping of debug symbols to optimize binary size

Sources: [installers/linux/Dockerfile:1-40](), [.travis.yml:1-22]()

### Continuous Integration

The Travis CI configuration handles building and releasing the Linux binary:

```mermaid
flowchart TD
    A["Travis CI<br>Triggered on Tag"] --> B["Build Docker Image"]
    B --> C["Extract Binary<br>from Container"]
    C --> D["Compress Binary<br>with gzip"]
    D --> E["Deploy to<br>GitHub Releases"]
```

When a new tag is pushed, Travis builds the Docker image, extracts the binary, compresses it, and deploys it to GitHub releases.

Sources: [.travis.yml:1-22]()

## Distribution Architecture

The Elm compiler uses a two-tier distribution system through npm:

```mermaid
flowchart TD
    subgraph "Main npm Package (elm)"
        A["package.json"]
        B["install.js"]
        C["binary.js"]
        D["bin/elm"]
    end

    subgraph "Binary npm Packages"
        E["@elm_binaries/darwin_x64"]
        F["@elm_binaries/darwin_arm64"]
        G["@elm_binaries/linux_x64"]
        H["@elm_binaries/linux_arm64"]
        I["@elm_binaries/win32_x64"]
    end

    A -->|"Optional<br>Dependencies"| E
    A -->|"Optional<br>Dependencies"| F
    A -->|"Optional<br>Dependencies"| G
    A -->|"Optional<br>Dependencies"| H
    A -->|"Optional<br>Dependencies"| I
    
    B --> C
    C -->|"Platform<br>Detection"| J["Select Appropriate<br>Binary Package"]
    J --> K["Install Binary"]
    D -->|"Execute"| K
```

This architecture has several advantages:
1. Only the binary for the user's platform is downloaded
2. Users can install Elm with a simple `npm install elm` command
3. Version management is handled through npm

Sources: [installers/npm/package.json:1-44](), [installers/npm/binary.js:1-123](), [installers/npm/PUBLISHING.md:5-26]()

## Binary Selection Process

When a user installs Elm via npm, the installer needs to select the appropriate binary for their platform:

```mermaid
flowchart TD
    A["npm install elm"] --> B["install.js"]
    B --> C["binary.js"]
    C --> D{"Verify<br>Platform"}
    D -->|"Unsupported"| E["Exit with<br>Error Message"]
    D -->|"Supported"| F["Determine<br>Platform & Architecture"]
    F --> G{"Windows?"}
    G -->|"Yes"| H["Use elm.exe"]
    G -->|"No"| I["Use elm binary"]
    H --> J["Return Binary Path"]
    I --> J
    J --> K["Run Elm Command"]
```

The `binary.js` module:
1. Detects the user's platform and architecture
2. Verifies that a compatible binary package exists
3. Resolves the path to the appropriate binary
4. Optimizes the installation on Unix platforms

Sources: [installers/npm/binary.js:13-66](), [installers/npm/binary.js:73-89]()

## Publishing Process

The process for publishing new Elm binary releases involves several steps:

```mermaid
flowchart TD
    A["Build Binaries<br>for All Platforms"] --> B["Create GitHub Release<br>with Binary Files"]
    B --> C["Place Binaries<br>in npm Package Folders"]
    C --> D["Update Version in<br>Binary Package.json"]
    D --> E["Publish Binary<br>Packages to npm"]
    E --> F["Update Main Package<br>Dependencies"]
    F --> G["Publish Beta<br>for Testing"]
    G --> H["Publish Final<br>Release"]
    H --> I["Add Latest-X.Y.Z<br>Tag"]
```

This process ensures that:
1. All platform binaries are properly built and tested
2. Binary packages are published with correct platform metadata
3. The main package points to the correct binary versions
4. Users can access specific Elm versions through npm tags

Sources: [installers/npm/PUBLISHING.md:30-132]()

## Error Handling

The binary selection process includes comprehensive error handling to help users resolve installation issues:

1. Unsupported platform detection
2. Missing binary package detection
3. File system permission errors
4. Alternative installation methods suggestion

When errors occur, users are directed to the GitHub releases page where they can download binaries directly.

Sources: [installers/npm/binary.js:94-122]()

## Platform-Specific Optimizations

The npm installer includes optimizations for different platforms:

### Unix-Like Systems (macOS/Linux)
On Unix-like systems, the installer creates a hard link from the shell script to the actual binary, allowing direct execution without the Node.js overhead after the first run.

### Windows
On Windows, the binary must be named `elm.exe`, and due to npm's Windows behavior, the Node.js process is always started first before delegating to the binary.

Sources: [installers/npm/bin/elm:1-28](), [installers/npm/binary.js:39-65]()

## Conclusion

The binary distribution system for Elm provides a robust, platform-specific approach to delivering the compiler to users. By leveraging both GitHub releases and npm, it offers flexibility while ensuring that users only download what they need for their specific platform.

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/src/Build.hs](builder/src/Build.hs)
- [builder/src/Deps/Bump.hs](builder/src/Deps/Bump.hs)
- [builder/src/Elm/Details.hs](builder/src/Elm/Details.hs)
- [builder/src/Elm/Outline.hs](builder/src/Elm/Outline.hs)
- [builder/src/Generate.hs](builder/src/Generate.hs)
- [builder/src/Reporting/Exit.hs](builder/src/Reporting/Exit.hs)
- [builder/src/Stuff.hs](builder/src/Stuff.hs)
- [terminal/src/Bump.hs](terminal/src/Bump.hs)
- [terminal/src/Develop.hs](terminal/src/Develop.hs)
- [terminal/src/Develop/Generate/Help.hs](terminal/src/Develop/Generate/Help.hs)
- [terminal/src/Develop/Generate/Index.hs](terminal/src/Develop/Generate/Index.hs)
- [terminal/src/Develop/Socket.hs](terminal/src/Develop/Socket.hs)
- [terminal/src/Develop/StaticFiles.hs](terminal/src/Develop/StaticFiles.hs)
- [terminal/src/Develop/StaticFiles/Build.hs](terminal/src/Develop/StaticFiles/Build.hs)
- [terminal/src/Diff.hs](terminal/src/Diff.hs)
- [terminal/src/Install.hs](terminal/src/Install.hs)
- [terminal/src/Make.hs](terminal/src/Make.hs)
- [terminal/src/Publish.hs](terminal/src/Publish.hs)
- [terminal/src/Repl.hs](terminal/src/Repl.hs)
- [worker/elm.cabal](worker/elm.cabal)
- [worker/elm.json](worker/elm.json)
- [worker/outlines/compile/elm.json](worker/outlines/compile/elm.json)
- [worker/outlines/repl/elm.json](worker/outlines/repl/elm.json)
- [worker/src/Artifacts.hs](worker/src/Artifacts.hs)
- [worker/src/Cors.hs](worker/src/Cors.hs)
- [worker/src/Endpoint/Compile.hs](worker/src/Endpoint/Compile.hs)
- [worker/src/Endpoint/Quotes.hs](worker/src/Endpoint/Quotes.hs)
- [worker/src/Endpoint/Repl.hs](worker/src/Endpoint/Repl.hs)
- [worker/src/Errors.elm](worker/src/Errors.elm)
- [worker/src/Main.hs](worker/src/Main.hs)

</details>



This document provides an overview of the development tools included in the Elm compiler suite. These tools facilitate Elm development through interactive execution environments, local development servers, and web-based components. For information about installation and distribution of Elm itself, see [Installation and Distribution](#5).

## Overview of Development Tools

The Elm compiler includes several development tools designed to streamline the programming experience:

1. **REPL (Read-Eval-Print Loop)** - An interactive console for testing Elm expressions, declarations, and modules
2. **Reactor** - A local development server that helps with viewing and testing Elm files
3. **Web-based Components** - Tools that enable online compilation and code evaluation

```mermaid
flowchart TD
    subgraph "Elm Development Tools"
        REPL["REPL\n(terminal/src/Repl.hs)"]
        Reactor["Reactor\n(terminal/src/Develop.hs)"]
        WebTools["Web-based Tools\n(worker/src/Main.hs)"]
    end

    REPL --> ReplCLI["Command-line Interface"]
    REPL --> ReplState["State Management"]
    
    Reactor --> Server["Dev Server"]
    Reactor --> FileServe["Static File Serving"]
    Reactor --> ElmCompile["On-demand Compilation"]
    
    WebTools --> OnlineCompiler["Online Compiler\n(Endpoint/Compile.hs)"]
    WebTools --> WebRepl["Web REPL\n(Endpoint/Repl.hs)"]
    WebTools --> OtherServices["Other Services"]
```

Sources: [terminal/src/Repl.hs:1-894](), [terminal/src/Develop.hs:1-201](), [worker/src/Main.hs:1-80]()

## REPL (Read-Eval-Print Loop)

The REPL provides an interactive environment for evaluating Elm code. It maintains a state of imports, type definitions, and value declarations throughout a session.

### Usage and Commands

The REPL is accessed through the `elm repl` command in the terminal and supports several commands:

| Command | Description |
|---------|-------------|
| `:help` | Display help information |
| `:reset` | Reset the REPL state |
| `:exit` or `:quit` | Exit the REPL |

It accepts four main types of input:

1. **Expressions** - Evaluated and displayed immediately
2. **Declarations** - Added to the current session state
3. **Type definitions** - Added to the type environment
4. **Import statements** - Make modules available in the session

### Architecture

```mermaid
flowchart TD
    Input["User Input"] --> Categorize["categorize()"]
    Categorize --> InputType{"Input Type"}
    
    InputType -->|"Expression"| Expr["Expr ByteString"]
    InputType -->|"Declaration"| Decl["Decl Name ByteString"]
    InputType -->|"Type"| Type["Type Name ByteString"]
    InputType -->|"Import"| Import["Import ModuleName ByteString"]
    InputType -->|"Command"| Command["Command (Reset/Exit/Help)"]
    
    Expr --> Evaluate["eval()"]
    Decl --> Evaluate
    Type --> Evaluate
    Import --> Evaluate
    Command --> HandleCommand["handleCommand()"]
    
    Evaluate --> Compile["compile()"]
    Compile --> Output["Output Result"]
    
    subgraph "State Management"
        ReplState["State\n- imports\n- types\n- decls"]
    end
    
    Evaluate --> ReplState
    ReplState --> Evaluate
```

Sources: [terminal/src/Repl.hs:130-326](), [terminal/src/Repl.hs:426-539]()

The REPL implementation:

1. Reads user input through a loop
2. Categorizes the input as an expression, declaration, type, import, or command
3. Evaluates the input by:
   - Compiling the combined state with the new input
   - Updating the state with new declarations/imports
   - Rendering output to the user
4. Maintains persistent state between inputs

### Web-based REPL

The Elm ecosystem also includes a web-based REPL, implemented as part of the worker package and exposed through an HTTP endpoint.

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant Server as "Repl Endpoint"
    participant Compiler as "Elm Compiler"
    participant Artifacts as "Cached Artifacts"
    
    Client->>Server: POST /repl (state, entry)
    Server->>Compiler: compile(artifacts, state, entry)
    Compiler->>Artifacts: fetch interfaces & objects
    Artifacts-->>Compiler: return cached results
    Compiler-->>Server: return outcome
    
    alt Success with new definition
        Server-->>Client: Return JavaScript
    else Success with new import or type
        Server-->>Client: Return notification
    else Error
        Server-->>Client: Return error report
    end
```

Sources: [worker/src/Endpoint/Repl.hs:1-222](), [worker/src/Main.hs:38-46]()

## Reactor

The Reactor is a local development server that provides a convenient way to view and test Elm files without manual compilation steps.

### Features

- File system navigation through a web interface
- On-demand compilation of Elm files
- Automatic display of compilation errors
- Static file serving
- Live code highlighting for non-Elm files

### Architecture

```mermaid
flowchart TD
    Request["HTTP Request"] --> Router["Request Router"]
    
    Router --> ServeFiles["serveFiles()"]
    Router --> ServeDir["serveDirectoryWith()"]
    Router --> ServeAssets["serveAssets()"]
    Router --> Error404["error404()"]
    
    ServeFiles --> IsElm{"Is .elm file?"}
    
    IsElm -->|"Yes"| ServeElm["serveElm()"]
    IsElm -->|"No"| ServePretty["serveFilePretty()"]
    
    ServeElm --> Compile["compile()"]
    Compile --> BuildArtifacts["Build.fromPaths()"]
    BuildArtifacts --> GenerateJS["Generate.dev()"]
    GenerateJS --> WriteHTML["writeBuilder HTML"]
    
    subgraph "Error Handling"
        CompileError["Compilation Error"]
        CompileError --> RenderError["Help.makePageHtml()"]
    end
    
    Compile --> CompileError
```

Sources: [terminal/src/Develop.hs:50-166](), [terminal/src/Develop/Generate/Index.hs:1-195]()

### UI Components

The Reactor includes several UI components:

1. **Index page** - A directory listing with links to files and folders
2. **Error display** - Rich error messages with code highlighting
3. **Code viewer** - Syntax highlighting for various file types
4. **Application view** - Compiled Elm applications displayed in the browser

These components are built using a combination of server-side HTML generation and Elm code for the frontend.

Sources: [terminal/src/Develop/Generate/Help.hs:1-50](), [terminal/src/Develop/StaticFiles/Build.hs:1-74]()

## Web-based Components

The Elm toolchain includes web-based components that enable online development environments.

### Online Compiler

The online compiler allows Elm code to be compiled and run in the browser, without requiring a local installation.

```mermaid
flowchart TD
    Request["HTTP Request"] --> CompileEndpoint["compile endpoint"]
    
    CompileEndpoint --> ParseSource["Parse Source Code"]
    ParseSource --> CheckImports["Check Imports"]
    CheckImports --> CompileCode["Compile Code"]
    CompileCode --> GenerateJS["Generate JavaScript"]
    
    CompileCode -->|"Error"| RenderError["Render Error"]
    
    GenerateJS --> ResponseV1["HTML Response (V1)"]
    GenerateJS --> ResponseV2["JSON Response (V2)"]
    RenderError --> ErrorResponseV1["Error HTML (V1)"]
    RenderError --> ErrorResponseV2["Error JSON (V2)"]
```

Sources: [worker/src/Endpoint/Compile.hs:70-305](), [worker/src/Main.hs:38-46]()

The online compiler supports two versions of its API:
- **V1** - Returns HTML with embedded JavaScript
- **V2** - Returns JSON that can be processed by client applications

### Worker Architecture

The web-based components are implemented as a worker service with multiple endpoints:

```mermaid
flowchart LR
    Server["HTTP Server\n(worker/src/Main.hs)"] --> Endpoints
    
    subgraph Endpoints
        Compile["Compile (/compile, /compile/v2)"]
        Repl["REPL (/repl)"]
        Quotes["Quotes (/quotes)"]
        Slack["Slack Invites (/slack-invite)"]
        Static["Static Assets"]
    end
    
    subgraph "Shared Components"
        Artifacts["Artifacts\n- Interfaces\n- Object Code"]
        CORS["CORS Handling"]
    end
    
    Compile --> Artifacts
    Repl --> Artifacts
    Endpoints --> CORS
```

Sources: [worker/src/Main.hs:1-80](), [worker/src/Artifacts.hs:1-156](), [worker/src/Cors.hs:1-49]()

### Integration with Elm Websites

These web components are used on official Elm websites to provide interactive experiences:

- **Online Editor** - Allows writing and running Elm code in the browser
- **Package Documentation** - Interactive examples in package documentation
- **Elm Guide** - Code examples that can be modified and run

The worker service is designed with cross-origin resource sharing (CORS) controls to allow these interactions from approved domains.

Sources: [worker/src/Endpoint/Compile.hs:58-64](), [worker/src/Endpoint/Repl.hs:48-54]()

## Common Infrastructure

The development tools share common infrastructure components:

### Package Caching

Both REPL and Reactor use a package caching system to store downloaded packages and precomputed artifacts:

```mermaid
flowchart LR
    subgraph "Package Cache System"
        Cache["Stuff.PackageCache"]
        ElmHome["Elm Home Directory"]
        
        Cache --> Details["details()"]
        Cache --> Interfaces["interfaces()"]
        Cache --> Objects["objects()"]
        Cache --> ElmHome
    end
    
    REPL --> Cache
    Reactor --> Cache
    Worker --> Cache
```

Sources: [builder/src/Stuff.hs:1-180](), [worker/src/Artifacts.hs:44-50]()

### Build Process

All tools leverage the common build system for compilation:

1. **Build.fromPaths** - Compiles specific file paths (used by Reactor)
2. **Build.fromExposed** - Compiles all exposed modules (used by Make)
3. **Build.fromRepl** - Specialized for REPL compilation

Sources: [builder/src/Build.hs:187-219](), [builder/src/Build.hs:137-163](), [builder/src/Build.hs:872-917]()

## Backend Implementation Details

The development tools are implemented in Haskell using the following key components:

| Component | Purpose | Primary Files |
|-----------|---------|--------------|
| REPL | Interactive code evaluation | terminal/src/Repl.hs |
| Reactor | Development server | terminal/src/Develop.hs |
| Web Worker | Online compilation services | worker/src/Main.hs and worker/src/Endpoint/* |
| Build System | Compilation and artifacts | builder/src/Build.hs |
| Package Management | Dependency handling | builder/src/Elm/Details.hs, builder/src/Stuff.hs |

All these tools interact with the core Elm compiler components to provide a cohesive development experience.

---

# Page: REPL

# REPL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/src/Build.hs](builder/src/Build.hs)
- [builder/src/Deps/Bump.hs](builder/src/Deps/Bump.hs)
- [builder/src/Elm/Details.hs](builder/src/Elm/Details.hs)
- [builder/src/Elm/Outline.hs](builder/src/Elm/Outline.hs)
- [builder/src/Generate.hs](builder/src/Generate.hs)
- [builder/src/Reporting/Exit.hs](builder/src/Reporting/Exit.hs)
- [builder/src/Stuff.hs](builder/src/Stuff.hs)
- [terminal/src/Bump.hs](terminal/src/Bump.hs)
- [terminal/src/Develop.hs](terminal/src/Develop.hs)
- [terminal/src/Develop/Generate/Help.hs](terminal/src/Develop/Generate/Help.hs)
- [terminal/src/Develop/Generate/Index.hs](terminal/src/Develop/Generate/Index.hs)
- [terminal/src/Develop/Socket.hs](terminal/src/Develop/Socket.hs)
- [terminal/src/Develop/StaticFiles.hs](terminal/src/Develop/StaticFiles.hs)
- [terminal/src/Develop/StaticFiles/Build.hs](terminal/src/Develop/StaticFiles/Build.hs)
- [terminal/src/Diff.hs](terminal/src/Diff.hs)
- [terminal/src/Install.hs](terminal/src/Install.hs)
- [terminal/src/Make.hs](terminal/src/Make.hs)
- [terminal/src/Publish.hs](terminal/src/Publish.hs)
- [terminal/src/Repl.hs](terminal/src/Repl.hs)
- [worker/elm.cabal](worker/elm.cabal)
- [worker/elm.json](worker/elm.json)
- [worker/outlines/compile/elm.json](worker/outlines/compile/elm.json)
- [worker/outlines/repl/elm.json](worker/outlines/repl/elm.json)
- [worker/src/Artifacts.hs](worker/src/Artifacts.hs)
- [worker/src/Cors.hs](worker/src/Cors.hs)
- [worker/src/Endpoint/Compile.hs](worker/src/Endpoint/Compile.hs)
- [worker/src/Endpoint/Quotes.hs](worker/src/Endpoint/Quotes.hs)
- [worker/src/Endpoint/Repl.hs](worker/src/Endpoint/Repl.hs)
- [worker/src/Errors.elm](worker/src/Errors.elm)
- [worker/src/Main.hs](worker/src/Main.hs)

</details>



The Elm REPL (Read-Eval-Print Loop) provides an interactive environment for testing Elm code snippets, exploring library functions, and trying out ideas. This document explains how the REPL is implemented in the Elm compiler codebase, covering both the terminal-based REPL and the web-based REPL endpoint. For information about the Reactor development server, see [Reactor](#6.2).

## Overview

The REPL allows users to incrementally build up definitions, evaluate expressions, and explore Elm's type system. It maintains state across evaluations, enabling developers to define and use functions, types, and imports in subsequent evaluations.

```mermaid
flowchart TD
    subgraph "REPL System"
        Terminal["Terminal REPL"]
        WebREPL["Web-based REPL"]
        BuildSystem["Build System"]
        
        Terminal --> BuildSystem
        WebREPL --> BuildSystem
        
        BuildSystem --> Compiler["Elm Compiler"]
    end
    
    User["User"] <--> Terminal
    WebClient["Web Client"] <--> WebREPL
```

Sources:
- [terminal/src/Repl.hs:82-91]()
- [worker/src/Endpoint/Repl.hs:58-72]()
- [worker/src/Main.hs:39-40]()

## REPL Architecture

The REPL is implemented in two primary forms:

1. A terminal-based interactive REPL (`terminal/src/Repl.hs`)
2. A web-based REPL endpoint (`worker/src/Endpoint/Repl.hs`)

Both implementations share core functionality through the `Build.fromRepl` function, which handles the compilation of REPL inputs.

```mermaid
flowchart TB
    subgraph "Terminal REPL"
        TRead["Read Input"]
        TEval["Evaluate Input"]
        TOutput["Output Result"]
        
        TRead --> TEval
        TEval --> TOutput
        TOutput --> TRead
        
        TState[(REPL State)]
        TEval <--> TState
    end
    
    subgraph "Web REPL"
        WRequest["HTTP Request"]
        WParse["Parse Input"]
        WEval["Evaluate Input"]
        WResponse["HTTP Response"]
        
        WRequest --> WParse
        WParse --> WEval
        WEval --> WResponse
    end
    
    subgraph "Shared Build System"
        BuildFromRepl["Build.fromRepl"]
        ToParsed["Parse.fromByteString"]
        LoadInterfaces["Details.loadInterfaces"]
        Compile["Compile.compile"]
        
        BuildFromRepl --> ToParsed
        BuildFromRepl --> LoadInterfaces
        BuildFromRepl --> Compile
    end
    
    TEval --> BuildFromRepl
    WEval --> BuildFromRepl
    BuildFromRepl --> TEval
    BuildFromRepl --> WEval
```

Sources:
- [terminal/src/Repl.hs:142-155]() - REPL loop implementation
- [worker/src/Endpoint/Repl.hs:58-72]() - Web REPL endpoint
- [builder/src/Build.hs:888-916]() - `fromRepl` function

## Input Processing

### Terminal REPL Input Processing

The terminal REPL processes user input through the following steps:

1. Reading raw input using Haskeline
2. Categorizing the input as an import, type declaration, function declaration, expression, or command
3. Handling multi-line input for incomplete statements
4. Processing the input based on its category

```mermaid
flowchart TD
    Input["User Input"] --> Read["REPL.read"]
    Read --> Categorize["REPL.categorize"]
    
    Categorize -->|Import| ImportHandler["Import Handler"]
    Categorize -->|Type| TypeHandler["Type Handler"]
    Categorize -->|Declaration| DeclHandler["Declaration Handler"]
    Categorize -->|Expression| ExprHandler["Expression Handler"]
    Categorize -->|Command| CommandHandler["Command Handler"]
    
    ImportHandler --> StateUpdate["Update REPL State"]
    TypeHandler --> StateUpdate
    DeclHandler --> StateUpdate
    ExprHandler --> Evaluate["Evaluate Expression"]
    CommandHandler --> Process["Process Command"]
    
    Evaluate --> Output["Output Result"]
    Process --> Output
    StateUpdate --> Output
```

The REPL also supports special commands prefixed with a colon, such as:
- `:reset` - Reset the REPL state
- `:exit` or `:quit` - Exit the REPL
- `:help` - Display help information

Sources:
- [terminal/src/Repl.hs:176-204]() - Reading input
- [terminal/src/Repl.hs:287-361]() - Categorizing input
- [terminal/src/Repl.hs:371-378]() - Command handling

### Web-based REPL Input Processing

The web-based REPL accepts HTTP POST requests with a JSON payload containing:
- The current REPL state
- The input to evaluate

It processes this input similarly to the terminal REPL but returns the result as an HTTP response instead of printing it directly.

Sources:
- [worker/src/Endpoint/Repl.hs:58-72]() - HTTP endpoint handling
- [worker/src/Endpoint/Repl.hs:159-183]() - Input compilation
- [worker/src/Endpoint/Repl.hs:224-242]() - JSON body parsing

## REPL State Management

The REPL maintains a state across evaluations, storing:

1. **Imports** - Module imports for use in later evaluations
2. **Types** - Type definitions for use in later evaluations
3. **Declarations** - Function declarations for use in later evaluations

```mermaid
classDiagram
    class "REPL State" {
        +Map.Map N.Name B.Builder imports
        +Map.Map N.Name B.Builder types
        +Map.Map N.Name B.Builder decls
    }
    
    class "Input" {
        +Import
        +Type
        +Port
        +Decl
        +Expr
        +Reset
        +Exit
        +Skip
        +Help
    }
    
    class "Outcome" {
        +Loop State
        +End ExitCode
    }
    
    "Input" --> "Outcome" : eval()
    "REPL State" --> "REPL State" : update
```

When evaluating new input, the REPL:
1. Combines the input with the current state to form a complete module
2. Compiles this module using the Elm compiler
3. Updates the state with any new definitions
4. Returns the result to the user

Sources:
- [terminal/src/Repl.hs:431-444]() - State definition
- [terminal/src/Repl.hs:446-535]() - Evaluation and state updating

## Compilation Process

The core of both REPL implementations is the `Build.fromRepl` function, which:

1. Parses the source code
2. Loads interfaces for required dependencies
3. Compiles the code to check for errors
4. Returns either errors or compilation artifacts

```mermaid
flowchart LR
    Input["REPL Input"] --> Parse["Parse.fromByteString"]
    Parse -->|Success| LoadDeps["Load Dependencies"]
    Parse -->|Error| ErrorReport["Error Report"]
    
    LoadDeps --> Compile["Compile Module"]
    Compile -->|Success| Return["Return Artifacts"]
    Compile -->|Error| ErrorReport
    
    subgraph "ReplArtifacts"
        Home["Module Home"]
        Modules["Compiled Modules"]
        Localizer["Type Localizer"]
        Annotations["Type Annotations"]
    end
    
    Return --> ReplArtifacts
```

The compilation produces `ReplArtifacts` containing:
- The module's canonical name
- Compiled modules
- A type localizer for rendering types
- Type annotations for values in the module

Sources:
- [builder/src/Build.hs:888-916]() - `fromRepl` function
- [terminal/src/Repl.hs:560-619]() - Evaluation implementation using `Build.fromRepl`
- [worker/src/Endpoint/Repl.hs:159-183]() - Web REPL compilation process

## Web REPL Endpoint

The web-based REPL is implemented as an HTTP endpoint in the worker application. It:

1. Accepts POST requests with a JSON payload containing the REPL state and input
2. Compiles the input using the same core functionality as the terminal REPL
3. Returns the result as an HTTP response

```mermaid
sequenceDiagram
    participant Client as Web Client
    participant Endpoint as REPL Endpoint
    participant Builder as Build System
    participant Compiler as Elm Compiler
    
    Client->>Endpoint: POST /repl with JSON payload
    Note right of Endpoint: { state, entry }
    
    Endpoint->>Builder: toOutcome(artifacts, state, entry)
    Builder->>Compiler: compile(artifacts, state, entry)
    Compiler-->>Builder: Compilation result
    Builder-->>Endpoint: Outcome (NewWork, NewImport, etc.)
    
    alt Success (expression)
        Endpoint-->>Client: JavaScript code
    else Success (import)
        Endpoint-->>Client: "add-import:{name}"
    else Success (type)
        Endpoint-->>Client: "add-type:{name}"
    else Error
        Endpoint-->>Client: JSON error report
    end
```

The web REPL is served by the worker application, which routes REPL requests to the appropriate endpoint handler.

Sources:
- [worker/src/Endpoint/Repl.hs:58-72]() - HTTP endpoint handler
- [worker/src/Endpoint/Repl.hs:123-139]() - Response generation
- [worker/src/Main.hs:39-40]() - HTTP routing configuration

## Terminal REPL Usage Flow

The terminal REPL follows this flow:

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> ReadInput
    ReadInput --> CategorizeInput
    
    state CategorizeInput {
        [*] --> CheckType
        CheckType --> Import : import statement
        CheckType --> Type : type definition
        CheckType --> Decl : declaration
        CheckType --> Expr : expression
        CheckType --> Command : starts with ':'
    }
    
    Import --> UpdateState
    Type --> UpdateState
    Decl --> UpdateState
    Expr --> Evaluate
    Command --> ProcessCommand
    
    UpdateState --> DisplayResult
    Evaluate --> DisplayResult
    ProcessCommand --> DisplayResult
    
    DisplayResult --> ReadInput : continue
    DisplayResult --> [*] : exit command
```

Sources:
- [terminal/src/Repl.hs:142-155]() - REPL loop
- [terminal/src/Repl.hs:446-620]() - Evaluation flow

## Key Differences Between Terminal and Web REPLs

The terminal and web REPLs have some important differences:

| Feature | Terminal REPL | Web REPL |
|---------|--------------|----------|
| State management | Maintained across evaluations | Passed with each request |
| Input handling | Interactive with multi-line support | Single request/response |
| Output format | Terminal output | HTTP response (JavaScript/JSON) |
| Error handling | Printed to terminal | Returned as JSON |
| Special commands | Supported (`:reset`, `:help`, etc.) | Not supported |
| CORS | N/A | Restricted to specific origins |

Sources:
- [terminal/src/Repl.hs:446-535]() - Terminal REPL evaluation
- [worker/src/Endpoint/Repl.hs:58-72]() - Web REPL handling
- [worker/src/Endpoint/Repl.hs:49-53]() - CORS allowed origins

## Conclusion

The Elm REPL provides a powerful way to interactively explore Elm code, both through a terminal interface and a web-based endpoint. It shares core functionality with the rest of the Elm compiler but adds special handling for incremental compilation and state management.

The REPL is a key tool for Elm developers to test ideas, explore the language, and learn about library functions without having to create and build complete applications.

Sources:
- [terminal/src/Repl.hs]()
- [worker/src/Endpoint/Repl.hs]()
- [builder/src/Build.hs:888-916]() - `fromRepl` function

---

# Page: Reactor

# Reactor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/src/Build.hs](builder/src/Build.hs)
- [builder/src/Deps/Bump.hs](builder/src/Deps/Bump.hs)
- [builder/src/Elm/Details.hs](builder/src/Elm/Details.hs)
- [builder/src/Elm/Outline.hs](builder/src/Elm/Outline.hs)
- [builder/src/Generate.hs](builder/src/Generate.hs)
- [builder/src/Reporting/Exit.hs](builder/src/Reporting/Exit.hs)
- [builder/src/Stuff.hs](builder/src/Stuff.hs)
- [terminal/src/Bump.hs](terminal/src/Bump.hs)
- [terminal/src/Develop.hs](terminal/src/Develop.hs)
- [terminal/src/Develop/Generate/Help.hs](terminal/src/Develop/Generate/Help.hs)
- [terminal/src/Develop/Generate/Index.hs](terminal/src/Develop/Generate/Index.hs)
- [terminal/src/Develop/Socket.hs](terminal/src/Develop/Socket.hs)
- [terminal/src/Develop/StaticFiles.hs](terminal/src/Develop/StaticFiles.hs)
- [terminal/src/Develop/StaticFiles/Build.hs](terminal/src/Develop/StaticFiles/Build.hs)
- [terminal/src/Diff.hs](terminal/src/Diff.hs)
- [terminal/src/Install.hs](terminal/src/Install.hs)
- [terminal/src/Make.hs](terminal/src/Make.hs)
- [terminal/src/Publish.hs](terminal/src/Publish.hs)
- [terminal/src/Repl.hs](terminal/src/Repl.hs)

</details>



Elm Reactor is a development server tool that provides a convenient way to build Elm applications without needing to manually compile files or set up a build system. It offers a project dashboard, automatic compilation of Elm files, and live reloading during development.

For information about the REPL (Read-Eval-Print Loop) interactive environment, see [REPL](#6.1). For web-based compiler components, see [Web-based Components](#6.3).

## Overview

Elm Reactor serves as a simple development server that allows you to navigate your project's files through a web interface and instantly compile Elm code on demand. When you visit an Elm file in your browser through Reactor, it automatically compiles the file and shows either the running application or any compilation errors.

```mermaid
flowchart TD
    A["User"] -->|"http://localhost:8000"| B["Elm Reactor"]
    B --> C["Project Dashboard"]
    B --> D["Automatic Compilation"]
    B --> E["Error Reporting"]
    B --> F["Static File Serving"]
    
    C -->|"Click on .elm file"| D
    D -->|"Success"| G["Rendered Application"]
    D -->|"Failure"| E
```

Sources: [terminal/src/Develop.hs:38-55]()

## Architecture

Elm Reactor consists of several components working together to provide a seamless development experience:

```mermaid
flowchart TD
    subgraph "Elm Reactor System"
        HTTP["HTTP Server"]
        Dashboard["Project Dashboard"]
        Compiler["On-demand Compiler"]
        StaticFiles["Static File Server"]
        
        HTTP --> Dashboard
        HTTP --> Compiler
        HTTP --> StaticFiles
    end
    
    Browser["Web Browser"] <--> HTTP
    Project["Project Files"] --> Compiler
    ElmCompiler["Elm Compiler"] <-- |"Integration"| Compiler
```

Sources: [terminal/src/Develop.hs:38-55](), [terminal/src/Develop.hs:58-106]()

### HTTP Server

Reactor uses the Snap HTTP server framework to handle web requests. The server is configured with:

- Default port: 8000 (configurable)
- No access or error logging (quiet operation)
- No verbose output
- Handlers for file serving, directory listing, static assets, and 404 errors

Sources: [terminal/src/Develop.hs:58-62](), [terminal/src/Develop.hs:38-55]()

### Project Dashboard

When you visit the root URL of Reactor (http://localhost:8000), it displays a dashboard showing:

- Current directory structure
- Available Elm files (with indication of which ones are runnable)
- README.md content (if available)
- Project metadata from elm.json (if available)

This dashboard is generated dynamically based on the current directory contents.

Sources: [terminal/src/Develop.hs:65-76](), [terminal/src/Develop/Generate/Index.hs:32-85]()

### On-demand Compilation

When you click on an Elm file in the dashboard, Reactor:

1. Reads the file
2. Attempts to find the project root (containing elm.json)
3. Compiles the Elm code
4. Generates HTML that includes the compiled JavaScript
5. Sends the HTML to the browser

If compilation fails, it displays formatted error messages instead.

```mermaid
sequenceDiagram
    participant Browser
    participant Reactor as "Elm Reactor"
    participant Compiler as "Elm Compiler"
    participant FS as "File System"
    
    Browser->>Reactor: Request /path/to/file.elm
    Reactor->>FS: Read file.elm
    Reactor->>FS: Find project root
    Reactor->>Compiler: Compile file.elm
    
    alt Successful compilation
        Compiler->>Reactor: Return JavaScript
        Reactor->>Browser: Send HTML with embedded JS
    else Compilation error
        Compiler->>Reactor: Return error details
        Reactor->>Browser: Send formatted error page
    end
```

Sources: [terminal/src/Develop.hs:137-165]()

### Static File Serving

Reactor serves different types of files:

1. **Elm Files**: Compiled on-the-fly to JavaScript and embedded in HTML
2. **Code Files**: Displayed with syntax highlighting
3. **Static Assets**: Served directly with appropriate MIME types
4. **UI Resources**: CSS, JavaScript, fonts for the Reactor interface

Sources: [terminal/src/Develop.hs:94-134](), [terminal/src/Develop/StaticFiles.hs:30-44]()

## Implementation Details

### Server Configuration

Reactor uses a minimalist server configuration focused on development convenience:

```haskell
config :: Int -> Config Snap a
config port =
  setVerbose False $ setPort port $
    setAccessLog ConfigNoLog $ setErrorLog ConfigNoLog $ defaultConfig
```

Sources: [terminal/src/Develop.hs:58-62]()

### Compilation Process

When compiling an Elm file, Reactor follows these steps:

1. Locate the project root containing elm.json
2. Load project details (dependencies, modules)
3. Build artifacts from the source file
4. Generate development-mode JavaScript
5. Create HTML that embeds the JavaScript

If any step fails, Reactor catches the error and formats it for display.

```mermaid
flowchart TD
    A["serveElm"] --> B["Find project root"]
    B --> C["Load project details"]
    C --> D["Build from paths"]
    D --> E["Generate JavaScript"]
    E --> F["Create HTML"]
    
    B -.->|"Not found"| ERR["Return error"]
    C -.->|"Error"| ERR
    D -.->|"Build error"| ERR
    E -.->|"Generation error"| ERR
```

Sources: [terminal/src/Develop.hs:137-165]()

### Asset Management

Reactor embeds its static assets (JavaScript, CSS, fonts) into the executable for easy distribution. These assets include:

| Asset | Purpose |
|-------|---------|
| elm.js | Frontend JavaScript for the Reactor UI |
| styles.css | Styling for Reactor UI |
| source-code-pro.ttf | Font for code display |
| source-sans-pro.ttf | Font for UI text |
| favicon.ico | Browser tab icon |

Sources: [terminal/src/Develop/StaticFiles.hs:30-123](), [terminal/src/Develop/StaticFiles/Build.hs:1-74]()

### Error Handling

Reactor converts compiler errors into user-friendly HTML pages. The error reporting process:

1. Captures compilation errors from the build process
2. Transforms errors into JSON format
3. Embeds the error JSON into an HTML page that renders them nicely

Sources: [terminal/src/Develop.hs:146-150](), [builder/src/Reporting/Exit.hs:626-675]()

## Usage

### Starting Reactor

Reactor is started with the `elm reactor` command. You can optionally specify a port with the `--port` flag:

```
elm reactor
elm reactor --port 3000
```

When started, Reactor displays a message like:
```
Go to http://localhost:8000 to see your project dashboard.
```

Sources: [terminal/src/Develop.hs:47-56]()

### Navigating the Dashboard

The dashboard shows:
- Directory structure (folders and files)
- README.md content (if present)
- Project metadata from elm.json (if present)

Clicking on:
- A folder navigates into that directory
- An Elm file compiles and runs it
- Any other file displays it (with syntax highlighting for code files)

Sources: [terminal/src/Develop/Generate/Index.hs:32-85](), [terminal/src/Develop.hs:65-76]()

### Working with Elm Files

When you click on an Elm file, Reactor:
1. Compiles it using the Elm compiler
2. Generates HTML with embedded JavaScript
3. Displays the running application if compilation succeeds
4. Shows formatted error messages if compilation fails

Sources: [terminal/src/Develop.hs:137-165]()

## Key Components

### Request Handling

Reactor's request handling pipeline:

```mermaid
flowchart LR
    subgraph "Request Handlers"
        A["serveFiles"]
        B["serveDirectoryWith"]
        C["serveAssets"]
        D["error404"]
    end
    
    Request["HTTP Request"] --> A
    A -->|"Not handled"| B
    B -->|"Not handled"| C
    C -->|"Not handled"| D
    
    A -->|"File exists"| A1["serveElm"]
    A -->|"File exists"| A2["serveFilePretty"]
    A1 -->|".elm file"| A11["Compile and serve"]
    A2 -->|"Other file"| A21["Serve with MIME type"]
```

Sources: [terminal/src/Develop.hs:51-55](), [terminal/src/Develop.hs:94-134]()

### Integration with Elm Compiler

Reactor integrates with the main Elm compiler via:

1. **Finding the project root**: Locates elm.json to determine project structure
2. **Loading project details**: Reads dependencies and module information
3. **Building artifacts**: Compiles Elm code to optimized internal representations
4. **Generating JavaScript**: Converts compiler artifacts to JavaScript

This integration allows seamless on-demand compilation without requiring a separate build step.

Sources: [terminal/src/Develop.hs:152-165]()

## Limitations and Advanced Usage

While Reactor is convenient for development, it has some limitations:

1. It doesn't optimize code for production (use `elm make` instead)
2. It doesn't support advanced build configurations
3. Custom HTML or JavaScript integration requires additional setup

For more complex projects, you might use Reactor during early development and then switch to a dedicated build system like `elm-live` or webpack with `elm-webpack-loader` as your project grows.

Sources: [terminal/src/Develop.hs:137-165]()

## Error Reporting

Reactor provides detailed error reporting through the Elm compiler's error formatting system. When compilation fails, Reactor:

1. Captures the error information from the compiler
2. Converts it to JSON format
3. Embeds it in an HTML page that displays the errors in a user-friendly way

This provides a good development experience with clear error messages showing where problems occur and how to fix them.

```mermaid
flowchart TD
    A["Compile Elm file"] -->|"Error"| B["Exit.reactorToReport"]
    B --> C["Convert to JSON"]
    C --> D["Embed in HTML"]
    D --> E["Send to browser"]
    
    F["Help.makePageHtml"] --> D
```

Sources: [terminal/src/Develop.hs:146-150](), [builder/src/Reporting/Exit.hs:626-675]()

## Relationship to Other Elm Tools

Elm Reactor is part of a suite of development tools that work together:

| Tool | Purpose | Relationship to Reactor |
|------|---------|-------------------------|
| elm make | Compiles Elm files to JS/HTML | Reactor uses this internally |
| elm repl | Interactive environment | Separate tool for exploring code |
| elm install | Manages dependencies | Reactor reads installed dependencies |
| elm publish | Publishes packages | Not directly related |

Reactor focuses on providing a convenient development server while leveraging the core compilation functionality shared across all Elm tools.

Sources: [terminal/src/Make.hs:1-320](), [terminal/src/Repl.hs:1-683]()

---

# Page: Web-based Components

# Web-based Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [worker/elm.cabal](worker/elm.cabal)
- [worker/elm.json](worker/elm.json)
- [worker/outlines/compile/elm.json](worker/outlines/compile/elm.json)
- [worker/outlines/repl/elm.json](worker/outlines/repl/elm.json)
- [worker/src/Artifacts.hs](worker/src/Artifacts.hs)
- [worker/src/Cors.hs](worker/src/Cors.hs)
- [worker/src/Endpoint/Compile.hs](worker/src/Endpoint/Compile.hs)
- [worker/src/Endpoint/Quotes.hs](worker/src/Endpoint/Quotes.hs)
- [worker/src/Endpoint/Repl.hs](worker/src/Endpoint/Repl.hs)
- [worker/src/Errors.elm](worker/src/Errors.elm)
- [worker/src/Main.hs](worker/src/Main.hs)

</details>



This document describes the web-based components of the Elm compiler, which provide online services for compiling, evaluating, and interacting with Elm code. These components enable the Elm playground, online editor, and other web-based development tools.

For information about local development tools like the CLI-based REPL, see [REPL](#6.1) and [Reactor](#6.2).

## Overview

The Elm compiler provides several web services that allow developers to compile and run Elm code directly in the browser without installing any local tooling. These services are implemented as a Haskell-based HTTP server that exposes various endpoints for compilation, code evaluation, and other functionality.

Diagram: Web-based Components Architecture

```mermaid
flowchart TD
    subgraph "Elm Web Services"
        Worker["worker/Main.hs"]
        Compile["Endpoint.Compile"]
        Repl["Endpoint.Repl"]
        Quotes["Endpoint.Quotes"]
        Slack["Endpoint.Slack"]
        Artifacts["Artifacts"]
        Cors["Cors"]
    end

    User["Browser/Client"] --> |"HTTP Request"| Worker
    
    Worker --> |"/compile"| Compile
    Worker --> |"/repl"| Repl
    Worker --> |"/quotes"| Quotes
    Worker --> |"/slack-invite"| Slack
    
    Compile --> Artifacts
    Repl --> Artifacts
    
    Worker --> |"CORS settings"| Cors
    Compile --> |"Error formatting"| ErrorJS["errors.js"]
    
    Compile --> |"Response"| User
    Repl --> |"Response"| User
    Quotes --> |"Response"| User
    Slack --> |"Response"| User
```

Sources: [worker/src/Main.hs:28-47](), [worker/elm.cabal:36-51]()

The web services include:
1. An online compiler that converts Elm code to JavaScript
2. A web-based REPL for interactive code evaluation
3. Supplementary services (quotes API, Slack invite)

## Server Implementation

The web service is implemented as a Snap HTTP server that runs on port 8000. The server defines several endpoints that handle specific functionality and enforces CORS policies to restrict which origins can access the services.

Diagram: HTTP Endpoint Structure

```mermaid
classDiagram
    class "Main" {
        +main() - Main entry point
        +config - Server configuration
        +status - Status endpoint
        +notFound - 404 handler
    }
    
    class "Endpoints" {
        +"/repl" - REPL functionality
        +"/compile" - Compilation V1
        +"/compile/v2" - Compilation V2
        +"/compile/errors.js" - Error JavaScript
        +"/compile/deps-info.json" - Dependencies info
        +"/quotes" - Random quotes
        +"/slack-invite" - Slack invitations
    }
    
    Main --> Endpoints : routes requests to
```

Sources: [worker/src/Main.hs:28-47]()

The server is initialized with several artifacts (precompiled interfaces and object code) that are loaded during startup:

```
main :: IO ()
main =
  do  manager    <- newTlsManager
      slackToken <- Env.getEnv "SLACK_TOKEN"
      rArtifacts <- Artifacts.loadRepl
      cArtifacts <- Artifacts.loadCompile
      errorJS    <- Compile.loadErrorJS
      let depsInfo = Artifacts.toDepsInfo cArtifacts
      
      httpServe config $ msum $
        [ ifTop $ status
        , path "repl" $ Repl.endpoint rArtifacts
        , path "compile" $ Compile.endpoint_V1 cArtifacts
        , path "compile/v2" $ Compile.endpoint_V2 cArtifacts
        , path "compile/errors.js" $ serveJavaScript errorJS
        , path "compile/deps-info.json" $ serveDepsInfo depsInfo
        , path "quotes" $ Quotes.endpoint
        , path "slack-invite" $ Slack.endpoint slackToken manager
        , notFound
        ]
```

Sources: [worker/src/Main.hs:28-47]()

## Online Compilation Service

The online compilation service allows compilation of Elm code directly in the browser. It provides two API versions with different response formats.

### Compilation Flow

Diagram: Compilation Request/Response Flow

```mermaid
sequenceDiagram
    participant Client as "Browser Client"
    participant Server as "Compiler Server"
    participant Parser as "Parse Module"
    participant TypeCheck as "Type Checking"
    participant CodeGen as "JavaScript Generation"
    
    Client->>Server: POST /compile with Elm source code
    Server->>Parser: Parse source code
    alt Parsing Error
        Parser-->>Server: Return syntax error
        Server-->>Client: Return formatted error
    else Parsing Success
        Parser->>TypeCheck: Check imports and types
        alt Type Error
            TypeCheck-->>Server: Return type error
            Server-->>Client: Return formatted error
        else Type Success
            TypeCheck->>CodeGen: Generate JavaScript
            CodeGen-->>Server: Return JavaScript code
            Server-->>Client: Return HTML with embedded JS
        end
    end
```

Sources: [worker/src/Endpoint/Compile.hs:70-119](), [worker/src/Endpoint/Compile.hs:137-167]()

### Compilation Endpoints

The compilation service offers two endpoint versions:

1. `/compile` (V1) - Returns HTML with embedded JavaScript for immediate execution
2. `/compile/v2` (V2) - Returns a more structured response for external handling

Both endpoints accept Elm source code via a POST request and perform the same compilation process, but format their responses differently.

The compilation process involves:
1. Parsing the Elm code
2. Checking imports against available interfaces
3. Compiling to optimized AST
4. Generating JavaScript code

If any errors occur during this process, they're formatted into user-friendly HTML with detailed error messages.

### Error Reporting

The compilation service includes sophisticated error reporting. When compilation fails, the service returns HTML with embedded error information that's rendered by `errors.js`. This provides a user-friendly display of error messages, including:

- Syntax errors
- Type errors
- Missing module errors
- Missing `main` function warnings

Sources: [worker/src/Endpoint/Compile.hs:194-211](), [worker/src/Endpoint/Compile.hs:262-276](), [worker/src/Errors.elm:1-218]()

## Web-based REPL

The web-based REPL (Read-Eval-Print Loop) allows for interactive evaluation of Elm code. It's designed to maintain state across multiple evaluations, enabling incremental development.

Diagram: REPL Interaction Model

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    state "REPL State" as State {
        Imports: Map of imports
        Types: Map of type definitions
        Decls: Map of declarations
    }
    
    Idle --> Processing: Submit code
    Processing --> Idle: Return result
    
    state "Entry Types" as Entry {
        Import: Add module import
        Type: Define type
        Decl: Define function
        Expr: Evaluate expression
    }
    
    Processing --> State: Update state
    Entry --> Processing: Determine entry type
```

Sources: [worker/src/Endpoint/Repl.hs:61-72](), [worker/src/Endpoint/Repl.hs:94-116](), [worker/src/Endpoint/Repl.hs:159-183]()

### REPL Endpoint

The REPL endpoint (`/repl`) accepts POST requests with JSON bodies containing:
- Current imports
- Type definitions
- Function declarations
- New code to evaluate

Based on the submitted code, the REPL either:
1. Adds a new import
2. Adds a new type definition
3. Adds a new function declaration
4. Evaluates an expression and returns the result

The endpoint compiles the combined code (previous state + new input) and returns the result, which can be:
- JavaScript code to execute (for successful evaluations)
- Error information (for compilation failures)
- State update instructions (for imports, types, etc.)

Sources: [worker/src/Endpoint/Repl.hs:61-72](), [worker/src/Endpoint/Repl.hs:123-146]()

### CORS Configuration

The REPL endpoint is configured to allow requests only from specific origins:
- `https://guide.elm-lang.org`
- `https://guide.elm-lang.jp`
- `http://localhost:8007`

This restricts which websites can use the REPL service.

Sources: [worker/src/Endpoint/Repl.hs:49-54](), [worker/src/Cors.hs:18-21]()

## Additional Services

### Quotes API

The server includes a simple quotes endpoint (`/quotes`) that returns random programming-related quotes. This is primarily a utility service used by various Elm websites.

Sources: [worker/src/Endpoint/Quotes.hs:22-27](), [worker/src/Endpoint/Quotes.hs:79-111]()

### Slack Invite

The server provides a Slack invitation endpoint (`/slack-invite`) that facilitates joining the Elm Slack community. This endpoint requires a Slack API token to function.

Sources: [worker/src/Main.hs:45]()

## Artifact Loading and Management

The web services depend on pre-compiled artifacts that contain:
1. Module interfaces - Type information for available modules
2. Global object graphs - Optimized code representations

These artifacts are loaded at server startup from the `outlines/compile` and `outlines/repl` directories, which contain pre-built Elm packages.

Diagram: Artifact Loading Process

```mermaid
flowchart TD
    Start["Server Startup"] --> LoadRepl["Artifacts.loadRepl"]
    Start --> LoadCompile["Artifacts.loadCompile"]
    
    LoadRepl --> LoadDir["Load from outlines/repl"]
    LoadCompile --> LoadDir2["Load from outlines/compile"]
    
    LoadDir --> LoadElmJson["Load elm.json"]
    LoadDir2 --> LoadElmJson
    
    LoadElmJson --> LoadInterfaces["Load interfaces"]
    LoadElmJson --> LoadObjects["Load object code"]
    
    LoadInterfaces --> CreateArtifacts["Create Artifacts structure"]
    LoadObjects --> CreateArtifacts
    
    CreateArtifacts --> ServeRequests["Ready to serve requests"]
```

Sources: [worker/src/Artifacts.hs:46-53](), [worker/src/Artifacts.hs:60-81](), [worker/outlines/compile/elm.json:1-32](), [worker/outlines/repl/elm.json:1-19]()

The artifacts include:
- Core Elm libraries
- Browser-specific functionality
- Common packages like HTML, SVG, and JSON

These artifacts are crucial for the compilation and REPL services, as they provide the base libraries and types that user code depends on.

## Cross-Origin Resource Sharing (CORS)

To maintain security while allowing specific websites to use these services, the server implements strict CORS policies. Each endpoint specifies which origins are allowed to access it:

| Endpoint | Allowed Origins |
|----------|----------------|
| `/compile` | `https://elm-lang.org`, `https://package.elm-lang.org` |
| `/repl` | `https://guide.elm-lang.org`, `https://guide.elm-lang.jp`, `http://localhost:8007` |
| `/quotes` | All origins (`*`) |

This ensures that only authorized websites can use these services while preventing potential abuse.

Sources: [worker/src/Endpoint/Compile.hs:59-63](), [worker/src/Endpoint/Repl.hs:49-54](), [worker/src/Cors.hs:18-21](), [worker/src/Endpoint/Quotes.hs:26]()

## Summary

The web-based components of the Elm compiler provide essential online services for the Elm ecosystem, enabling browser-based compilation, code evaluation, and other functionality without requiring local installation. These services power tools like the online Elm editor, playground, and interactive guides, making Elm more accessible to beginners and facilitating rapid prototyping for experienced developers.
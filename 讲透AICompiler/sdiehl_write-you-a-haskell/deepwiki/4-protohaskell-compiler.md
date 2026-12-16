<!-- source: DeepWiki mcp.deepwiki.com · repo sdiehl/write-you-a-haskell · page 4 ProtoHaskell Compiler · fetched 2026-11-17 -->

# ProtoHaskell Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [001_basics.md](001_basics.md)
- [007_path.md](007_path.md)

</details>



## Purpose and Scope

The ProtoHaskell Compiler is the main compiler implementation that provides a complete pipeline from source code to evaluation. It represents the core system that transforms Haskell-like source code through multiple intermediate representations, ultimately producing evaluated results through an interpreter.

This document covers the overall architecture, compilation pipeline, and key components of the ProtoHaskell compiler. For detailed information about specific subsystems, see [Compiler Pipeline Overview](#4.1), [Frontend Processing](#4.2), [Type Inference](#4.3), [Core Language](#4.4), and [Evaluation and Interpretation](#4.5). For theoretical foundations, see [Theoretical Foundations](#3).

## Compiler Architecture Overview

The ProtoHaskell compiler follows a traditional multi-pass compiler design with four distinct intermediate representations. Unlike production compilers that target machine code, ProtoHaskell evaluates programs through interpretation using Haskell's runtime system.

### Compilation Pipeline

The compiler transforms programs through a series of well-defined passes, each operating on specific intermediate representations:

```mermaid
graph TD
    A["Source Text"] --> B["parseP"]
    B --> C["Frontend AST"]
    C --> D["dataP"]
    D --> E["groupP"] 
    E --> F["renameP"]
    F --> G["desugarP"]
    G --> H["Core AST"]
    H --> I["inferP"]
    I --> J["evalP"]
    J --> K["PHOAS Evaluation"]
    
    subgraph "Frontend Processing"
        B
        D
        E
        F
        G
    end
    
    subgraph "Type System"
        I
    end
    
    subgraph "Evaluation"
        J
        K
    end
```

**ProtoHaskell Compilation Pipeline**

Sources: [007_path.md:137-180]()

The pipeline consists of these transformation functions:

| Pass Function | Input Type | Output Type | Purpose |
|---------------|------------|-------------|---------|
| `parseP` | `Text` | `Syn.Module` | Parse source into AST |
| `dataP` | `Syn.Module` | `Syn.Module` | Process data declarations |
| `groupP` | `Syn.Module` | `Syn.Module` | Group function definitions |
| `renameP` | `Syn.Module` | `Syn.Module` | Resolve and rename variables |
| `desugarP` | `Syn.Module` | `Syn.Module` | Eliminate syntactic sugar |
| `inferP` | `Syn.Module` | `Core.Module` | Type inference and checking |
| `evalP` | `Core.Module` | `()` | Evaluate expressions |

Sources: [007_path.md:218-226]()

## Compiler Monad Structure

The entire compilation pipeline operates within the `CompilerMonad`, which provides error handling, state management, and IO capabilities through a monad transformer stack.

### CompilerMonad Definition

```mermaid
graph TB
    A["CompilerMonad"] --> B["ExceptT Msg"]
    B --> C["StateT CompilerState"]
    C --> D["IO"]
    
    E["CompilerState"] --> F["_fname: Maybe FilePath"]
    E --> G["_imports: [FilePath]"]
    E --> H["_src: Maybe L.Text"]
    E --> I["_ast: Maybe Syn.Module"]
    E --> J["_tenv: Env.Env"]
    E --> K["_kenv: Map Name Kind"]
    E --> L["_cenv: ClassEnv.ClassEnv"]
    E --> M["_cast: Maybe Core.Module"]
    E --> N["_flags: Flags.Flags"]
    E --> O["_venv: CoreEval.ValEnv"]
    E --> P["_denv: DataEnv.DataEnv"]
    E --> Q["_clenv: ClassEnv.ClassHier"]
```

**Compiler Monad and State Structure**

The `CompilerState` maintains all necessary context throughout compilation:

- **_fname, _imports, _src**: Source file management
- **_ast, _cast**: AST storage for different phases
- **_tenv, _kenv**: Type and kind environments
- **_cenv, _clenv**: Typeclass environment and hierarchy
- **_venv**: Core interpreter environment
- **_denv**: Entity dictionary for data constructors
- **_flags**: Compiler configuration flags

Sources: [007_path.md:182-209]()

## Intermediate Representations

The compiler uses four distinct intermediate representations, each serving specific purposes in the compilation pipeline:

```mermaid
graph LR
    A["Source<br/>Text.Text"] --> B["Frontend<br/>Frontend.Expr"]
    B --> C["Core<br/>Core.Expr"] 
    C --> D["PHOAS<br/>CoreEval.ExprP"]
    
    subgraph "Source Processing"
        A
    end
    
    subgraph "Syntactic Analysis"
        B
    end
    
    subgraph "Type System"
        C
    end
    
    subgraph "Evaluation"
        D
    end
```

**Intermediate Representation Flow**

### Representation Characteristics

1. **Source**: Raw textual input requiring parsing
2. **Frontend**: Untyped AST with full syntactic sugar
3. **Core**: Explicitly typed, desugared System-F expressions
4. **PHOAS**: Type-erased expressions mapped to Haskell functions

The Core language serves as the primary intermediate representation, similar to GHC's Core, providing a small, well-defined target for type checking and optimization.

Sources: [007_path.md:134-165]()

## Module Entry Points

The compiler provides two primary entry points for different usage patterns:

### Module Compilation (`modl`)

The `modl` function compiles complete modules by composing all transformation passes using Kleisli composition:

```haskell
modl :: FilePath -> L.Text -> CompilerM ()
modl fname
    = parseP fname
  >=> dataP
  >=> groupP  
  >=> renameP
  >=> desugarP
  >=> inferP
  >=> evalP
```

### Expression Evaluation (`expr`)

The `expr` entry point handles interactive evaluation of individual expressions, integrating results into the accumulated interactive environment.

Sources: [007_path.md:211-248]()

## Key Language Features

ProtoHaskell implements a substantial subset of Haskell functionality:

### Implemented Features
- Indentation sensitive grammar
- Pattern matching with desugaring
- Algebraic datatypes
- Recursive functions and datatypes
- Hindley-Milner type inference
- Typeclasses (single parameter)
- Do-notation
- Custom operators and fixity
- Monadic IO

### Scope Limitations
- No GADTs or advanced type extensions
- No module namespaces
- No overloaded literals
- Single parameter typeclasses only

Sources: [007_path.md:80-122]()

## Interactive Development Environment

The compiler includes a REPL with extensive debugging capabilities, following GHCi conventions:

### Debug Commands
- `:core` - Show Core representation
- `:type` - Display expression types
- `:constraints` - Show type checker reasoning
- `:set`/`:unset` - Configure compiler flags

### Compiler Flags
- `-ddump-parsed`, `-ddump-desugar`, `-ddump-core` - Dump intermediate forms
- `-ddump-infer`, `-ddump-types` - Type system debugging

Sources: [007_path.md:253-339]()

---


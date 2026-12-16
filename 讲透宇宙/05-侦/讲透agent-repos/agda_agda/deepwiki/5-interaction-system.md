<!-- source: DeepWiki mcp.deepwiki.com · repo agda/agda · page 5 Interaction System · fetched 2026-11-19 -->

# Interaction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fix-whitespace.yaml](fix-whitespace.yaml)
- [src/full/Agda/Compiler/Backend.hs](src/full/Agda/Compiler/Backend.hs)
- [src/full/Agda/Compiler/Common.hs](src/full/Agda/Compiler/Common.hs)
- [src/full/Agda/Interaction/Base.hs](src/full/Agda/Interaction/Base.hs)
- [src/full/Agda/Interaction/CommandLine.hs](src/full/Agda/Interaction/CommandLine.hs)
- [src/full/Agda/Interaction/EmacsCommand.hs](src/full/Agda/Interaction/EmacsCommand.hs)
- [src/full/Agda/Interaction/EmacsTop.hs](src/full/Agda/Interaction/EmacsTop.hs)
- [src/full/Agda/Interaction/FindFile.hs](src/full/Agda/Interaction/FindFile.hs)
- [src/full/Agda/Interaction/Highlighting/Common.hs](src/full/Agda/Interaction/Highlighting/Common.hs)
- [src/full/Agda/Interaction/Highlighting/Emacs.hs](src/full/Agda/Interaction/Highlighting/Emacs.hs)
- [src/full/Agda/Interaction/Highlighting/JSON.hs](src/full/Agda/Interaction/Highlighting/JSON.hs)
- [src/full/Agda/Interaction/Imports.hs](src/full/Agda/Interaction/Imports.hs)
- [src/full/Agda/Interaction/InteractionTop.hs](src/full/Agda/Interaction/InteractionTop.hs)
- [src/full/Agda/Interaction/JSON.hs](src/full/Agda/Interaction/JSON.hs)
- [src/full/Agda/Interaction/JSONTop.hs](src/full/Agda/Interaction/JSONTop.hs)
- [src/full/Agda/Interaction/Library.hs](src/full/Agda/Interaction/Library.hs)
- [src/full/Agda/Interaction/Library/Base.hs](src/full/Agda/Interaction/Library/Base.hs)
- [src/full/Agda/Interaction/Library/Parse.hs](src/full/Agda/Interaction/Library/Parse.hs)
- [src/full/Agda/Interaction/Options.hs](src/full/Agda/Interaction/Options.hs)
- [src/full/Agda/Interaction/Response.hs](src/full/Agda/Interaction/Response.hs)
- [src/full/Agda/Interaction/Response/Base.hs](src/full/Agda/Interaction/Response/Base.hs)
- [src/full/Agda/Main.hs](src/full/Agda/Main.hs)
- [src/full/Agda/Mimer/Options.hs](src/full/Agda/Mimer/Options.hs)
- [src/full/Agda/Syntax/Common/Aspect.hs](src/full/Agda/Syntax/Common/Aspect.hs)
- [src/full/Agda/Syntax/Common/Pretty.hs](src/full/Agda/Syntax/Common/Pretty.hs)
- [src/full/Agda/Syntax/Common/Pretty/ANSI.hs](src/full/Agda/Syntax/Common/Pretty/ANSI.hs)
- [src/full/Agda/Syntax/Parser.hs](src/full/Agda/Syntax/Parser.hs)
- [src/full/Agda/Syntax/Parser/Literate.hs](src/full/Agda/Syntax/Parser/Literate.hs)
- [src/full/Agda/Syntax/Parser/Monad.hs](src/full/Agda/Syntax/Parser/Monad.hs)
- [src/full/Agda/Syntax/Position.hs](src/full/Agda/Syntax/Position.hs)
- [src/full/Agda/TypeChecking/Monad/Options.hs](src/full/Agda/TypeChecking/Monad/Options.hs)
- [src/full/Agda/TypeChecking/Monad/State.hs](src/full/Agda/TypeChecking/Monad/State.hs)
- [src/full/Agda/TypeChecking/Pretty/Constraint.hs](src/full/Agda/TypeChecking/Pretty/Constraint.hs)
- [src/full/Agda/TypeChecking/Serialise/Instances/General.hs](src/full/Agda/TypeChecking/Serialise/Instances/General.hs)
- [src/full/Agda/Utils/DocTree.hs](src/full/Agda/Utils/DocTree.hs)
- [src/full/Agda/Utils/FileName.hs](src/full/Agda/Utils/FileName.hs)
- [src/full/Agda/Utils/IO.hs](src/full/Agda/Utils/IO.hs)
- [src/full/Agda/Utils/IO/Terminal.hs](src/full/Agda/Utils/IO/Terminal.hs)
- [src/full/Agda/Utils/Monoid.hs](src/full/Agda/Utils/Monoid.hs)
- [src/full/Agda/Utils/Range.hs](src/full/Agda/Utils/Range.hs)
- [src/full/Agda/Utils/RangeMap.hs](src/full/Agda/Utils/RangeMap.hs)
- [test/Internal/Syntax/Position.hs](test/Internal/Syntax/Position.hs)
- [test/Internal/Utils/FileName.hs](test/Internal/Utils/FileName.hs)
- [test/Internal/Utils/RangeMap.hs](test/Internal/Utils/RangeMap.hs)

</details>



This page provides a high-level overview of Agda's interactive systems: the entry-point dispatch logic, the frontend interaction protocol, the command processing pipeline, the module loading mechanism, library management, and command-line option handling. For detailed treatment of each subsystem, see the child pages:

- **Emacs integration, installation, keybindings, and the `agda2-highlight` protocol** → see [Emacs Integration](#5.1)
- **`typeCheckMain`, `getInterface`, parallel checking with `TCWorkers`, and interface file management** → see [Import and Module Loading](#5.2)
- **`AgdaLibFile`, `.agda-lib` format, `LibM`, and project root resolution** → see [Library Management](#5.3)
- **`CommandLineOptions`, `PragmaOptions`, warning configuration, and option parsing** → see [Command-Line Options and Warnings](#5.4)
- **`mimer` entry point, cost-based branch search, and proof search strategies** → see [Auto Proof Search (Mimer)](#5.5)
- **Pretty printing infrastructure, `DocTree`, ANSI output, and error rendering** → see [Error Messages and Pretty Printing](#5.6)

---

## Role of the Interaction System

The Interaction System sits between Agda's type-checking core (the `TCM` monad and all type-checking rules) and external consumers: an Emacs buffer, a JSON-speaking editor plugin, a build script, or the plain command line. It is responsible for:

- Selecting the operational mode (`--interaction`, `--interaction-json`, `--interactive`, `--build-library`, or direct file check) [src/full/Agda/Main.hs:181-198]().
- Accepting and queuing commands from the frontend [src/full/Agda/Interaction/InteractionTop.hs:119-155]().
- Dispatching commands to the type-checker and collecting responses [src/full/Agda/Interaction/InteractionTop.hs:492-710]().
- Generating and delivering syntax-highlighting data [src/full/Agda/Interaction/Highlighting/Generate.hs:1-100]() (via [src/full/Agda/Interaction/EmacsTop.hs:73-75]()).
- Resolving library paths and loading interface files [src/full/Agda/TypeChecking/Monad/Options.hs:144-171]().
- Parsing and applying command-line and pragma options [src/full/Agda/TypeChecking/Monad/Options.hs:54-123]().
- Invoking the **Mimer** auto-proof search facility for goal-filling [src/full/Agda/Mimer/Mimer.hs:1-100]() (entry point in [src/full/Agda/Interaction/InteractionTop.hs:78-78]()).

Sources: [src/full/Agda/Main.hs:181-198](), [src/full/Agda/Interaction/InteractionTop.hs:78-155](), [src/full/Agda/TypeChecking/Monad/Options.hs:54-171](), [src/full/Agda/Interaction/EmacsTop.hs:73-75](), [src/full/Agda/Highlighting/Generate.hs:1-100](), [src/full/Agda/Mimer/Mimer.hs:1-100]()

---

## Architecture Overview

Title: "Interaction System Architecture"
```mermaid
graph TD
  CLI["CommandLineArguments"] --> Main["runAgdaArgs (Main.hs:93)"]
  Main --> GI["getInteractor"]
  GI -->|"--interaction"| EmacsTop["mimicGHCi (EmacsTop.hs:65)"]
  GI -->|"--interaction-json"| JSONTop["jsonREPL (JSONTop.hs:70)"]
  GI -->|"--interactive"| REPL["runInteractionLoop (CommandLine.hs:114)"]
  GI -->|"--build-library"| Build["buildLibraryInteractor (BuildLibrary.hs)"]
  GI -->|"default"| Default["backendInteraction (Backend.hs:135)"]
  EmacsTop --> AgdaTop["AgdaTop.hs"]
  JSONTop --> AgdaTop
  AgdaTop --> IT["interpret (InteractionTop.hs:492)"]
  IT --> Imp["typeCheckMain (Imports.hs:20)"]
  IT --> Ops["BasicOps.hs"]
  IT --> MC["MakeCase.hs"]
  IT --> Mim["mimer (Mimer.hs:78)"]
  Imp --> Lib["Library.hs"]
  Imp --> TCM["TypeChecking Core (TCM)"]
  IT --> HL["Highlighting/Generate.hs"]
  IT --> Resp["Response (Response.hs:21)"]
  Resp --> EmacsTop
  Resp --> JSONTop
```

Sources: [src/full/Agda/Main.hs:71-284](), [src/full/Agda/Interaction/EmacsTop.hs:65-67](), [src/full/Agda/Interaction/JSONTop.hs:70-72](), [src/full/Agda/Interaction/CommandLine.hs:114-116](), [src/full/Agda/Interaction/InteractionTop.hs:1-130](), [src/full/Agda/Interaction/Imports.hs:1-50](), [src/full/Agda/Compiler/Backend.hs:135-148]()

---

## Entry Point and Frontend Selection

`runAgda` in [src/full/Agda/Main.hs:71-92]() is the top-level entry point, called from the `agda` executable. It delegates to `runAgda'`, which parses arguments and calls `runAgdaArgs`.

`runAgdaArgs` calls `getInteractor` to choose how Agda will operate:

```haskell
getInteractor :: [Backend] -> Maybe AbsolutePath -> CommandLineOptions
              -> m (Maybe (Interactor ()))
```

The `Interactor` type [src/full/Agda/Main.hs:171-178]() is a function taking a setup action and a file-checking action, and returning the main computation. `getInteractor` selects from the following `FrontendType` values:

| `FrontendType` | Flag | Handler |
|---|---|---|
| `FrontEndInteraction InteractionEmacs` | `--interaction` | `mimicGHCi` in [src/full/Agda/Interaction/EmacsTop.hs:65-67]() |
| `FrontEndInteraction InteractionJson` | `--interaction-json` | `jsonREPL` in [src/full/Agda/Interaction/JSONTop.hs:70-72]() |
| `FrontEndRepl` | `--interactive` | `runInteractionLoop` in [src/full/Agda/Interaction/CommandLine.hs:114-116]() |
| `FrontEndBuildLibrary` | `--build-library` | `buildLibraryInteractor` |
| _(none)_ | _(file argument)_ | `defaultInteractor` or backend |

Sources: [src/full/Agda/Main.hs:171-284](), [src/full/Agda/Interaction/EmacsTop.hs:65-67](), [src/full/Agda/Interaction/JSONTop.hs:70-72](), [src/full/Agda/Interaction/CommandLine.hs:114-116]()

---

## Command Processing Pipeline

### IOTCM, CommandM, and CommandState

All interactive commands (from Emacs or JSON) are delivered as `IOTCM` values. The `runInteraction` function in [src/full/Agda/Interaction/InteractionTop.hs]() processes commands sequentially.

The command monad is `CommandM`, defined as `StateT CommandState TCM`. Its state, `CommandState`, tracks session variables, open interaction points, and scopes [src/full/Agda/Interaction/Base.hs:1-100]().

Sources: [src/full/Agda/Interaction/InteractionTop.hs:1-122](), [src/full/Agda/Interaction/Base.hs:1-100]()

### Command Queue and Abort

Title: "Command Execution and Abort Flow"
```mermaid
sequenceDiagram
  participant "Editor" as Editor
  participant "Frontend" as Frontend
  participant "Queue" as Queue
  participant "runInteraction" as RunInteraction
  participant "interpret" as Interpret
  participant "TCM" as TCM
  participant "Response" as Response

  Editor->>Frontend: "Send Command"
  Frontend->>Queue: "Write IOTCM"
  Queue->>RunInteraction: "Read TChan"
  RunInteraction->>Interpret: "interpret cmd"
  Interpret->>TCM: "Type-check / Query"
  TCM-->>Interpret: "Result"
  Interpret->>Response: "putResponse"
  Response-->>Frontend: "Resp_* value"
  Frontend->>Editor: "Format Response"
```

Sources: [src/full/Agda/Interaction/InteractionTop.hs:119-408](), [src/full/Agda/Interaction/EmacsTop.hs:68-163]()

### The `interpret` Function

`interpret :: Interaction -> CommandM ()` in [src/full/Agda/Interaction/InteractionTop.hs]() serves as the central dispatch table for interactive commands such as `Cmd_load`, `Cmd_give`, `Cmd_refine`, `Cmd_make_case`, and `Cmd_autoOne`. For details on Emacs communication and formatting, see [Emacs Integration](#5.1).

Sources: [src/full/Agda/Interaction/InteractionTop.hs:1-710]()

---

## Module Loading Overview

When `Cmd_load` is received, the import system resolves files, parses pragmas, and loads interface files (`.agdai`). The core logic resides in `Agda.Interaction.Imports`.

Title: "Module Import and Loading Flow"
```mermaid
flowchart TD
  CL["Cmd_load"] --> TCM_main["typeCheckMain (Imports.hs:20)"]
  TCM_main --> opts["setOptionsFromSourcePragmas (Imports.hs:31)"]
  TCM_main --> prim["importPrimitiveModules (Imports.hs:30)"]
  TCM_main --> par{"Parallel checking?"}
  par -->|"yes"| CT["chaseModule / TCWorkers (Imports.hs:30,28)"]
  par -->|"no"| GI2["getInterface (Imports.hs:29)"]
  CT --> GI2
  GI2 --> vis{"Interface cached?"}
  vis -->|"yes"| MI["Return ModuleInfo"]
  vis -->|"no"| SI["Read .agdai file"]
  SI -->|"stale/missing"| CI["createInterface"]
  CI --> MI
  MI --> CR["CheckResult (Imports.hs:10)"]
```

For detailed discussion on import cycles, interface file management, parallel type checking with `TCWorkers`, and `MainInterface` modes, see [Import and Module Loading](#5.2).

Sources: [src/full/Agda/Interaction/Imports.hs:1-700]()

---

## Library Management Overview

The library system maps Agda files to `.agda-lib` project files and resolves include paths via `LibM` [src/full/Agda/TypeChecking/Monad/Options.hs:37-37](). The `Agda.Interaction.Library` module provides the core functionalities.

| Function | Module | Purpose |
|---|---|---|
| `getAgdaLibFiles` | `Agda.TypeChecking.Monad.Options` | Returns library files for a given file and module [src/full/Agda/TypeChecking/Monad/Options.hs:144-151]() |
| `setLibraryPaths` | `Agda.TypeChecking.Monad.Options` | Resolves include paths based on defaults and libraries files [src/full/Agda/TypeChecking/Monad/Options.hs:115-115]() |
| `checkLibraryFileNotTooFarDown` | `Agda.TypeChecking.Monad.Options` | Validates project root relative to module name [src/full/Agda/TypeChecking/Monad/Options.hs:176-181]() |
| `findProjectRoot` | `Agda.Interaction.Library` | Locates the project root directory [src/full/Agda/Interaction/Library.hs:24-24]() |
| `getInstalledLibraries` | `Agda.Interaction.Library` | Retrieves a list of installed libraries [src/full/Agda/Interaction/Library.hs:26-26]() |
| `getPrimitiveLibDir` | `Agda.Interaction.Library` | Returns the absolute path to the directory containing primitive modules [src/full/Agda/Interaction/Library.hs:112-112]() |
| `builtinModules` | `Agda.Interaction.Library` | Defines the set of built-in modules [src/full/Agda/Interaction/Library.hs:32-32]() |

For details on the `.agda-lib` format, global defaults, and `findProjectRoot`, see [Library Management](#5.3).

Sources: [src/full/Agda/TypeChecking/Monad/Options.hs:124-190](), [src/full/Agda/Interaction/Library.hs:24-33](), [src/full/Agda/Interaction/Library.hs:112-112]()

---

## Syntax Highlighting

Highlighting is generated and sent to the frontend as `Resp_HighlightingInfo` [src/full/Agda/Interaction/EmacsTop.hs:73-75]() using precise range maps and aspect annotations. The `Agda.Interaction.Highlighting.Generate` module is responsible for creating this highlighting information. For details on syntax highlighting faces and the `agda2-highlight` system, see [Emacs Integration](#5.1).

Sources: [src/full/Agda/Interaction/EmacsTop.hs:73-75](), [src/full/Agda/Interaction/Highlighting/Generate.hs:1-100]()

---

## Command-Line Options and Warnings

Agda uses a dual-layered option system managed through `CommandLineOptions` and `PragmaOptions` [src/full/Agda/TypeChecking/Monad/Options.hs:54-123](). Options can be set globally from the command line or locally via pragmas in source files. The `Agda.Interaction.Options` module defines the data structures and parsing logic for these options. For full details on option parsing, warning configurations, and flags like `--safe` and `--without-K`, see [Command-Line Options and Warnings](#5.4).

Sources: [src/full/Agda/Interaction/Options.hs:1-11](), [src/full/Agda/TypeChecking/Monad/Options.hs:54-123]()

---


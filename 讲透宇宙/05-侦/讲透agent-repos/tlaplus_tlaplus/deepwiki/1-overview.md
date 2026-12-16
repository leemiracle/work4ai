<!-- source: DeepWiki mcp.deepwiki.com · repo tlaplus/tlaplus · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPING.md](DEVELOPING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [USE.md](USE.md)
- [general/docs/current-tools.md](general/docs/current-tools.md)
- [general/docs/done.txt](general/docs/done.txt)
- [general/docs/roadmap.txt](general/docs/roadmap.txt)
- [general/docs/todo.txt](general/docs/todo.txt)
- [tlatools/org.lamport.tlatools/README.md](tlatools/org.lamport.tlatools/README.md)
- [tlatools/org.lamport.tlatools/src/tlc2/output/SpecWriterUtilities.java](tlatools/org.lamport.tlatools/src/tlc2/output/SpecWriterUtilities.java)
- [toolbox/org.lamport.tla.toolbox.doc/html/model/tlc-options-page.html](toolbox/org.lamport.tla.toolbox.doc/html/model/tlc-options-page.html)

</details>



This page provides a technical overview of the TLA+ Tools repository, which implements the core tooling for the TLA+ formal specification language. These tools comprise the TLC model checker, the SANY parser and semantic analyzer, the PlusCal algorithm translator, the TLA+ Toolbox integrated development environment (IDE), along with supporting utilities such as the TLA+ to LaTeX translator and interactive REPL.

The primary repository is organized around delivering these tools both as command-line utilities and as an Eclipse RCP-based IDE. For detailed development and build information, see [Repository Structure](#1.1).

---

## Repository Purpose and Structure

The repository hosts the core TLA+ CLI tools and the Toolbox IDE [README.md:6-7](). The key directories are:

| Directory      | Purpose                                                                                   |
| -------------- | ----------------------------------------------------------------------------------------- |
| `tlatools/`    | Core TLA+ tools source code, including TLC (model checker), SANY (parser), REPL, and tests [DEVELOPING.md:19-29]() |
| `toolbox/`     | Source code and resources for the Eclipse-based TLA+ Toolbox IDE [DEVELOPING.md:18-18]() |
| `general/`     | Documentation, plans, TODOs, roadmaps, and release process ([general/docs/roadmap.txt](general/docs/roadmap.txt)) |
| `.github/`     | Continuous Integration (CI) workflows and repository policies [DEVELOPING.md:30-34]()      |

Executed via `tla2tools.jar`, the repository provides multiple command-line tools, including:

- **TLC**: The state space model checker and simulator (`tlc2.TLC`)
- **SANY**: The TLA+ parser and semantic analyzer (`tla2sany.SANY`)
- **PlusCal Translator**: The translator from PlusCal algorithms to TLA+ (`pcal.trans`)
- **REPL**: An interactive Read-Eval-Print Loop for evaluating TLA+ expressions (`tlc2.REPL`)
- **TLA+ Toolbox**: An Eclipse RCP-based IDE for editing and verifying TLA+ specs

### High-Level Component Diagram: Natural Language vs. Code Entities

```mermaid
graph TD
  User["User"]
  ToolboxIDE["TLA+ Toolbox (Eclipse RCP IDE)"]
  CLI["tla2tools.jar (Command-Line Interface)"]
  TLCChecker["tlc2.TLC (Model Checker)"]
  SANYParser["tla2sany.SANY (Parser/Semantic Analyzer)"]
  PlusCalTrans["pcal.trans (PlusCal Translator)"]
  REPLTool["tlc2.REPL (Interactive REPL)"]

  User -->|"interacts with"| ToolboxIDE
  User -->|"invokes via `java -cp tla2tools.jar`"| CLI

  ToolboxIDE -->|"launches"| TLCChecker
  CLI -->|"runs"| TLCChecker
  CLI -->|"runs"| SANYParser
  CLI -->|"runs"| PlusCalTrans
  CLI -->|"runs"| REPLTool

  TLCChecker -->|"depends on"| SANYParser
  PlusCalTrans -->|"uses for parsing"| SANYParser
```

Sources:
- [README.md:23-35]()
- [DEVELOPING.md:19-29]()
- [USE.md:8-18]()

---

## TLC: The TLA+ Model Checker

TLC is the core engine that performs exhaustive or randomized verification of TLA+ specifications by exploring their state spaces [general/docs/current-tools.md:9-13]().

It operates in two primary modes:

- **Model Checking Mode:** Exhaustive exploration using BFS or DFS with multi-threaded workers [general/docs/current-tools.md:33-36]().
- **Simulation Mode:** Random trace generation to produce sample behaviors, often useful for debugging [general/docs/done.txt:8-11]().

TLC also provides a special set of internal operators via the `TLC` module, notably `TLCGet` and `TLCSet`, enabling specifications to interact with TLC's internal state or control its execution (e.g., pausing, aborting) [general/docs/current-tools.md:71-128]().

### TLC Core Architecture: Code Entities Interaction

```mermaid
graph TD
  TLCMain["tlc2.TLC.main()"]
  SANYParse["tla2sany.drivers.SANY.parse()"]
  SpecObj["tla2sany.modanalyzer.SpecObj (Parsed Spec)"]
  Config["Model Configuration (MC.cfg)"]
  WorkerThreads["ExplorationWorker Threads"]
  ValueSystem["tlc2.value.Value hierarchy"]

  TLCMain -->|"parse spec"| SANYParse
  SANYParse -->|"populates"| SpecObj
  TLCMain -->|"loads"| Config
  TLCMain -->|"spawns"| WorkerThreads
  WorkerThreads -->|"manipulate"| ValueSystem
```

Sources:
- [USE.md:28-36]()
- [general/docs/current-tools.md:67-136]()
- [tlatools/org.lamport.tlatools/src/tlc2/output/SpecWriterUtilities.java:104-117]()

---

## SANY: The Parser and Semantic Analyzer

SANY handles parsing TLA+ modules, constructing the abstract syntax tree (AST), performing semantic checks, and preparing a semantic graph of the specification. It produces a `SpecObj` that fully describes the parsed specification and integrates with TLC and other tools.

The parser is implemented using JavaCC and produces a rich syntax tree repesented by `SyntaxTreeNode` objects. Semantic analysis includes scope resolution, level checking, symbol table management, and error reporting.

For further details, see child pages on Parsing and Semantic Analysis.

---

## TLA+ Toolbox IDE: An Eclipse RCP Application

The Toolbox offers a graphical interface built on the Eclipse Rich Client Platform (RCP). It integrates SANY and TLC for editing specifications, configuring models, running verification, and debugging.

Key components include:

- **Model Editor:** Provides pages (`MainModelPage`, `AdvancedModelPage`, `ResultPage`) for configuring models, invariants, and viewing results.
- **Spec Lifecycle Management:** Via `SpecLifecycleParticipant` extension points that handle spec opening, parsing, and closing.
- **Validation and Change Detection:** Methods like `ModelEditor.validate()` ensure model settings are consistent with the current spec.

### Toolbox Component Relationships

```mermaid
graph TD
  EclipseRCP["Eclipse Rich Client Platform"]
  ToolboxApp["TLA+ Toolbox Application"]
  ModelEditor["ModelEditor (multi-page editor)"]
  SpecLifecycle["SpecLifecycleParticipant (extensions)"]
  Validation["ModelEditor.validate()"]

  EclipseRCP --> ToolboxApp
  ToolboxApp --> ModelEditor
  ToolboxApp --> SpecLifecycle
  ModelEditor --> Validation
```

Sources:
- [general/docs/roadmap.txt:19-48]()
- [general/docs/todo.txt:33-55]()

---

## Build and Release System

The project employs a dual build system:

- **Apache Ant** governs building the core Java tools in `tlatools/` and produces `tla2tools.jar`, including compilation, testing, and packaging [DEVELOPING.md:23-24,45-49]().
- **Maven/Tycho** manages the Toolbox IDE modules in `toolbox/`, handling Eclipse dependencies and producing platform-specific distributables [DEVELOPING.md:17-18,72-78]().

Continuous Integration uses GitHub Actions workflows (`.github/workflows/`) to build, test, and publish artifacts automatically [DEVELOPING.md:30-34]().

---

## Additional Resources

- For repository layout and build system details, see the child page [Repository Structure](#1.1).
- Developer onboarding and future plans are documented in `general/docs/roadmap.txt`.
- Known limitations and enhancements compared to the TLA+ book specification are detailed in `general/docs/current-tools.md`.

---

This overview is meant to orient developers and contributors to the structure, scope, and primary components of the TLA+ Tools codebase. Detailed developer and architectural information resides in the child pages listed in the main Table of Contents.

---

Sources:

- [README.md:6-43]()
- [DEVELOPING.md:7-98]()
- [USE.md:3-54]()
- [general/docs/current-tools.md:1-137]()
- [general/docs/roadmap.txt:1-48]()
- [general/docs/todo.txt:33-55]()
- [tlatools/org.lamport.tlatools/src/tlc2/output/SpecWriterUtilities.java:104-117]()

---


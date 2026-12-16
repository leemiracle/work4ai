# Page: Overview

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

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPING.md](DEVELOPING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [USE.md](USE.md)
- [pom.xml](pom.xml)
- [tlatools/org.lamport.tlatools/.classpath](tlatools/org.lamport.tlatools/.classpath)
- [tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF](tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF)
- [tlatools/org.lamport.tlatools/README.md](tlatools/org.lamport.tlatools/README.md)
- [tlatools/org.lamport.tlatools/customBuild.xml](tlatools/org.lamport.tlatools/customBuild.xml)
- [tlatools/org.lamport.tlatools/lib/gson/gson-2.14.0.jar](tlatools/org.lamport.tlatools/lib/gson/gson-2.14.0.jar)
- [tlatools/org.lamport.tlatools/lib/javax.mail/mailapi-1.6.8.jar](tlatools/org.lamport.tlatools/lib/javax.mail/mailapi-1.6.8.jar)
- [tlatools/org.lamport.tlatools/lib/javax.mail/smtp-1.6.8.jar](tlatools/org.lamport.tlatools/lib/javax.mail/smtp-1.6.8.jar)
- [tlatools/org.lamport.tlatools/lib/vendored-jars.json](tlatools/org.lamport.tlatools/lib/vendored-jars.json)
- [tlatools/org.lamport.tlatools/ossrh.xml](tlatools/org.lamport.tlatools/ossrh.xml)
- [tlatools/org.lamport.tlatools/pom.xml](tlatools/org.lamport.tlatools/pom.xml)
- [tlatools/org.lamport.tlatools/src/tlc2/output/SpecWriterUtilities.java](tlatools/org.lamport.tlatools/src/tlc2/output/SpecWriterUtilities.java)
- [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml](toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml)
- [toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml](toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml)
- [toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip](toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip)
- [toolbox/org.lamport.tla.toolbox.p2repository/category.xml](toolbox/org.lamport.tla.toolbox.p2repository/category.xml)
- [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target](toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target)
- [toolbox/org.lamport.tla.toolbox.product.product/pom.xml](toolbox/org.lamport.tla.toolbox.product.product/pom.xml)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java)
- [toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF](toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF)

</details>



This document describes the high-level directory organization of the TLA+ Tools repository, explaining how the Maven multi-module build is structured and how the various directories relate to the two main components: the standalone TLA+ tools (TLC, SANY, etc.) and the Eclipse-based TLA+ Toolbox IDE.

---

## Top-Level Directory Layout

The repository is organized into three main directories at the root level:

| Directory   | Purpose                                              | Primary Build System      |
|-------------|------------------------------------------------------|---------------------------|
| `tlatools/` | TLA+ command-line tools (TLC, SANY, PlusCal, etc.)  | Ant (`customBuild.xml`) + Maven |
| `toolbox/`  | Eclipse RCP-based IDE and related plugins            | Maven/Tycho               |
| `general/`  | Documentation, examples, and performance benchmarks  | N/A (resources only)      |

The root `pom.xml` defines a Maven multi-module build that orchestrates compilation of both `tlatools/` and `toolbox/` components. It declares over 30 modules, including core tools, distributed TLC implementations, the Toolbox IDE plugins, features, and update sites. This multi-module setup coordinates builds across modules and plugins, ultimately producing:

- The standalone `tla2tools.jar` artifact for CLI usage, containing TLC, SANY, PlusCal translator, and other tools.
- Platform-specific Toolbox distributions as `.zip` files or Eclipse update sites for IDE users.

This ensures a streamlined build pipeline supporting both standalone CLI tools and the Eclipse-based IDE [pom.xml:28-68]().

**Sources:** [pom.xml:1-68](), [DEVELOPING.md:7-35]()

---

## Directory Structure Diagram

```mermaid
graph TB
    Root["Repository Root"]

    Root --> POM["pom.xml<br>(Maven parent)"]
    Root --> GH[".github/workflows/<br>(CI/CD)"]
    Root --> TLATools["tlatools/"]
    Root --> Toolbox["toolbox/"]
    Root --> General["general/"]

    TLATools --> TLAToolsMain["org.lamport.tlatools/<br>(main module)"]
    TLATools --> TLAToolsAPI["org.lamport.tlatools.api/<br>(OSGi API)"]
    TLATools --> TLAToolsDist["org.lamport.tlatools.impl.distributed/<br>(distributed TLC)"]
    TLATools --> TLAToolsConsumer["org.lamport.tlatools.consumer.distributed/<br>(distributed consumer)"]
    TLATools --> TLAToolsFeature["org.lamport.tlatools.feature/<br>(Eclipse feature)"]

    TLAToolsMain --> SrcDir["src/<br>(tlc2, tla2sany, pcal, tla2tex)"]
    TLAToolsMain --> TestDirs["test/, test-model/<br>(Unit tests and models)"]
    TLAToolsMain --> LibDir["lib/<br>(dependencies like JavaCC, JLine, JGit)"]
    TLAToolsMain --> CustomBuild["customBuild.xml<br>(Ant build)"]
    TLAToolsMain --> DistDir["dist/<br>(tla2tools.jar)"]

    Toolbox --> TBCore["org.lamport.tla.toolbox/<br>(core plugin)"]
    Toolbox --> TBDoc["org.lamport.tla.toolbox.doc/<br>(help system)"]
    Toolbox --> TBEditor["org.lamport.tla.toolbox.editor.basic/<br>(TLA+ editor)"]
    Toolbox --> TBProver["org.lamport.tla.toolbox.tool.prover/<br>(TLAPS integration)"]
    Toolbox --> TBTLC["org.lamport.tla.toolbox.tool.tlc/<br>(TLC integration)"]
    Toolbox --> TBStandalone["org.lamport.tla.toolbox.product.standalone/<br>(Standalone product)"]
    Toolbox --> TBProduct["org.lamport.tla.toolbox.product.product/<br>(product packaging)"]
    Toolbox --> TBP2["org.lamport.tla.toolbox.p2repository/<br>(update site)"]

    General --> Perf["performance/<br>(regression tests and benchmarks)"]
```

**Sources:** [pom.xml:28-68](), [DEVELOPING.md:11-35](), [tlatools/org.lamport.tlatools/customBuild.xml:145-175]()

---

## tlatools/ Directory Structure

The `tlatools/` directory contains the core TLA+ tools implementation. The primary Maven module inside this directory is `org.lamport.tlatools/`, which houses the Java source code for all command-line tools and also provides libraries leveraged by Toolbox plugins and other tools.

### org.lamport.tlatools Module Layout

```mermaid
graph LR
    OrgLamportTLATools["org.lamport.tlatools/"]

    OrgLamportTLATools --> Src["src/"]
    OrgLamportTLATools --> Tests["test/"]
    OrgLamportTLATools --> TestModel["test-model/"]
    OrgLamportTLATools --> Lib["lib/"]
    OrgLamportTLATools --> Build["build files"]

    Src --> TLC2["tlc2/<br>(TLC model checker)"]
    Src --> TLA2SANY["tla2sany/<br>(SANY parser & semantic analyzer)"]
    Src --> PCal["pcal/<br>(PlusCal translator)"]
    Src --> TLA2Tex["tla2tex/<br>(LaTeX pretty printer)"]

    Lib --> JavaCC["javacc-4.0.jar<br>(parser generator dependency)"]
    Lib --> JLine["jline/*.jar<br>(REPL terminal support)"]
    Lib --> JGit["org.eclipse.jgit*.jar<br>(Git revision info)"]

    Build --> CustomBuildXML["customBuild.xml<br>(Ant build script)"]
    Build --> PomXML["pom.xml<br>(Maven wrapper to invoke Ant)"]
```

- The **src/** directory organizes code into subsystems:
  - `tlc2/`: TLC model checker implementation including simulation and debugging features.
  - `tla2sany/`: Parser and semantic analyzer (SANY), with generated parser source in `tla2sany/parser/`.
  - `pcal/`: PlusCal language translator to TLA+.
  - `tla2tex/`: TLA+ to LaTeX pretty printer.

- The **test/** directories contain unit and integration tests for these components, along with models for validation under `test-model/`.

- The **lib/** folder holds pre-packaged external dependencies such as JavaCC (parser generator), JLine (for CLI interactive shell), and JGit (for embedding git revision info).

- The build of these tools is driven by `customBuild.xml` (Ant) and invoked via Maven using the antrun plugin defined in the `pom.xml`.

**Sources:** [DEVELOPING.md:19-29](), [tlatools/org.lamport.tlatools/customBuild.xml:48-56](), [README.md:23-33]()

### Ant-Based Build Flow for tla2tools.jar

The Ant `customBuild.xml` defines several targets, controlling parsing generation, compilation, testing, and packaging.

```mermaid
graph TB
    JavaCCGenerate["generate<br>(JavaCC parser generation)"]
    CompileSrc["compile<br>(compile Java src to class files)"]
    CompileTest["compile-test<br>(compile test Java sources)"]
    TestRun["test<br>(JUnit test execution)"]
    CreateDist["dist<br>(package tla2tools.jar)"]

    JavaCCGenerate --> CompileSrc
    CompileSrc --> CompileTest
    CompileSrc --> CreateDist
    CompileTest --> TestRun

    CreateDist --> DistJar["dist/tla2tools.jar"]
```

- The `generate` target leverages JavaCC to generate parser code in `src/tla2sany/parser`.
- Compilation outputs to `class/`, followed by compilation of tests.
- Tests execute via JUnit, producing test reports.
- The `dist` target produces `tla2tools.jar`, which encapsulates all TLA+ CLI tools and libraries.

This standalone JAR is the main CLI distribution artifact for users invoking TLC, SANY, PlusCal translation, and related TLA+ tools [tlatools/org.lamport.tlatools/customBuild.xml:106-122]().

**Sources:** [tlatools/org.lamport.tlatools/customBuild.xml:67-74](), [tlatools/org.lamport.tlatools/customBuild.xml:106-122]()

---

## toolbox/ Directory Structure

The `toolbox/` directory contains the Eclipse Rich Client Platform (RCP) plugins that implement the TLA+ Toolbox IDE along with integrations for TLC, TLAPS, and related tooling. This ecosystem follows OSGi bundle conventions and is built using the Maven Tycho plugin for Eclipse plugin support.

### Core Plugins and Features Structure

```mermaid
graph TB
    subgraph "Core Infrastructure"
        TBCore["org.lamport.tla.toolbox<br>(core plugin providing platform framework)"]
        TBDoc["org.lamport.tla.toolbox.doc<br>(help/documentation system)"]
    end

    subgraph "Editors and Tools"
        TBEditor["org.lamport.tla.toolbox.editor.basic<br>(TLA+ editor UI)"]
        TBProver["org.lamport.tla.toolbox.tool.prover<br>(TLAPS proof system integration)"]
        TBTLC["org.lamport.tla.toolbox.tool.tlc<br>(embedding TLC model checker)"]
        TBUI["org.lamport.tla.toolbox.tool.tlc.ui<br>(TLC UI support)"]
    end

    subgraph "Product & Packaging"
        TBStandalone["org.lamport.tla.toolbox.product.standalone<br>(main application entry point and packaging)"]
        TBProduct["org.lamport.tla.toolbox.product.product<br>(.product config & target platform)"]
        TBP2["org.lamport.tla.toolbox.p2repository<br>(Eclipse update site repository)"]
    end

    subgraph "Features and Tests"
        TBFeatureBase["org.lamport.tla.toolbox.feature.base<br>(base feature aggregation)"]
        TBFeatureEditor["org.lamport.tla.toolbox.feature.editor<br>(editor feature)"]
        TBFeatureTLC["org.lamport.tla.toolbox.feature.tlc<br>(TLC feature)"]
        TBFeatureStandalone["org.lamport.tla.toolbox.feature.standalone<br>(top-level standalone feature)"]
        TBTest["org.lamport.tla.toolbox.test<br>(unit tests for Toolbox)"]
        TBTLCTest["org.lamport.tla.toolbox.tool.tlc.test<br>(TLC tests)"]
    end

    TBFeatureStandalone --> TBCore
    TBFeatureStandalone --> TBEditor
    TBFeatureStandalone --> TBTLC
    TBProduct --> TBFeatureStandalone
```

Each plugin serves a modular purpose:
- `org.lamport.tla.toolbox` is the base platform plugin.
- Editor packages provide source editing and navigation features for TLA+.
- `org.lamport.tla.toolbox.tool.tlc` integrates the TLC model checker with the IDE.
- Feature projects assemble multiple plugins into cohesive Eclipse features.
- Products and update site projects define final distributable units and update infrastructure.

**Sources:** [pom.xml:38-68](), [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml:1-47]()

### Target Platform and Product Configuration

The product definition in `org.lamport.tla.toolbox.product.product` uses:

- A target platform defined by `TLAToolbox.target`, specifying dependencies such as:
  - JustJ OpenJDK JRE 17 for embedded Java runtime.
  - Eclipse Orbit bundles (e.g., Gson, Commons IO, Collections).
  - Additional features/plugins like PDF4Eclipse and GraphViz integration.
- An Eclipse product `.product` file describing application and packaging.

This configuration supports producing cross-platform native packages and a p2 repository for IDE updates [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:1-54](), [pom.xml:109-112]().

**Sources:** [pom.xml:109-112](), [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:1-54]()

---

## Build System Organization

The repository uses a dual build system approach integrating:

- **Ant** (`customBuild.xml`) within `tlatools/org.lamport.tlatools/` to build the core standalone TLA+ tools JAR.
- **Maven with Tycho plugin** at the root level and within `toolbox/` to orchestrate OSGi/Eclipse plugin builds, features, and product packaging.

### Maven Multi-Module and Ant Integration

```mermaid
graph TB
    RootPOM["Root pom.xml<br>(parent POM)"]

    RootPOM -->|"module"| TLAToolsPOM["tlatools/org.lamport.tlatools/pom.xml"]
    RootPOM -->|"module"| ToolboxModules["toolbox/*/pom.xml"]

    TLAToolsPOM -->|"maven-antrun-plugin"| CustomBuildXML["customBuild.xml<br>(Ant build)"]
    CustomBuildXML -->|"compile, test, dist"| TLAToolsJAR["dist/tla2tools.jar"]

    ToolboxModules -->|"Tycho Maven plugin"| EclipseBundles["Eclipse OSGi plugins & features"]

    TBProductPOM["toolbox/org.lamport.tla.toolbox.product.product/pom.xml"] --> ProductOutputs["TLAToolbox-*.zip archives"]

```

- The root `pom.xml` serves as the parent managing all submodules, enforcing Java 11 as the minimum compiler version [pom.xml:124-145]().
- The `tlatools/org.lamport.tlatools/pom.xml` mainly invokes the Ant build via Maven's antrun plugin, bridging Ant’s targets with Maven lifecycle.
- The `toolbox/` uses Maven's Tycho plugin for building Eclipse plugins and features, supporting incremental builds and partial rebuilds of OSGi bundles.
- Final Toolbox distributions are packaged as Eclipse product zip archives or p2 repositories for updates.

This hybrid approach leverages both Ant for legacy and complex tasks (parser generation, single JAR packaging) and Maven for modern dependency and Eclipse artifact management.

**Sources:** [pom.xml:124-152](), [tlatools/org.lamport.tlatools/pom.xml:61-87]()

---

## CI/CD Integration Overview

The project uses GitHub Actions workflows located in `.github/workflows/` to automate builds, tests, and releases across platforms:

- **main.yml**: Builds and tests on the `master` branch on macOS and Ubuntu runners. Runs full builds including performance benchmarks and releases artifacts [`.github/workflows/main.yml:1-158`]().

- **pr.yml**: Runs for pull requests only, focusing on fast validation through Ant test execution and basic Maven-based Toolbox build [`.github/workflows/pr.yml:1-146`]().

- **perf.yml**: Runs performance regression tests of TLA+ specifications by invoking `measure.tla` under the built `tla2tools.jar` [`.github/workflows/perf.yml:69-74`]().

This ensures quality assurance and integration testing are performed consistently with each change.

**Sources:** [.github/workflows/main.yml:1-158](), [.github/workflows/pr.yml:1-146](), [.github/workflows/perf.yml:69-74]()

---

# Summary

The TLA+ Tools repository is methodically organized to separate concerns between the command-line tools (`tlatools/`) and the Eclipse Toolbox IDE (`toolbox/`).

- The `tlatools/` directory holds the core codebase for the TLC model checker, the SANY parser, PlusCal translator, and related tools implemented in Java. It uses an Ant-driven build layered under Maven.

- The `toolbox/` directory contains Eclipse RCP plugins and features implementing the TLA+ Toolbox, including UI editors, integrations with TLC and proof tools, and distribution packaging using Maven Tycho.

- The overall build is managed via a Maven multi-module parent `pom.xml` that builds both components, producing standalone CLI `tla2tools.jar` and full IDE distributions as zipped products.

- The repository is equipped with CI/CD automation and a mature dual build system to maintain and distribute high-quality artifacts.

This structure optimally supports continued modular development, testing, and deployment across the TLA+ tools ecosystem.

---

# References

- [pom.xml:1-68]()
- [tlatools/org.lamport.tlatools/customBuild.xml:1-150]()
- [tlatools/org.lamport.tlatools/pom.xml:1-167]()
- [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml:1-47]()
- [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:1-54]()
- [DEVELOPING.md:7-130]()
- [.github/workflows/main.yml:1-158]()
- [.github/workflows/pr.yml:1-146]()

---

# Page: TLC: The TLA+ Model Checker

# TLC: The TLA+ Model Checker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_DotTrace.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_DotTrace.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_JsonTrace.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_JsonTrace.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLAPlusCounterExample.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLAPlusCounterExample.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCActionTrace.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCActionTrace.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTESpec.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTESpec.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTrace.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTrace.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTracePlain.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTracePlain.tla)
- [tlatools/org.lamport.tlatools/src/tlc2/TLC.java](tlatools/org.lamport.tlatools/src/tlc2/TLC.java)
- [tlatools/org.lamport.tlatools/src/tlc2/module/TLCGetSet.java](tlatools/org.lamport.tlatools/src/tlc2/module/TLCGetSet.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/AbstractChecker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/AbstractChecker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/ITool.java](tlatools/org.lamport.tlatools/src/tlc2/tool/ITool.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/ModelChecker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/ModelChecker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/RLActionSimulationWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/RLActionSimulationWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java](tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/StateVec.java](tlatools/org.lamport.tlatools/src/tlc2/tool/StateVec.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/Worker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/Worker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModel.java](tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModel.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModelNode.java](tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModelNode.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemList.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemList.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemListExt.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemListExt.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Tool.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Tool.java)
- [tlatools/org.lamport.tlatools/src/tlc2/util/IdThread.java](tlatools/org.lamport.tlatools/src/tlc2/util/IdThread.java)
- [tlatools/org.lamport.tlatools/test-model/TLCSet.tla](tlatools/org.lamport.tlatools/test-model/TLCSet.tla)
- [tlatools/org.lamport.tlatools/test-model/TLCSetPost.cfg](tlatools/org.lamport.tlatools/test-model/TLCSetPost.cfg)
- [tlatools/org.lamport.tlatools/test-model/TLCSetSim.tla](tlatools/org.lamport.tlatools/test-model/TLCSetSim.tla)
- [tlatools/org.lamport.tlatools/test-model/debug/Debug05.tla](tlatools/org.lamport.tlatools/test-model/debug/Debug05.tla)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/Debug05SimTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/Debug05SimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetMultiSimTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetMultiSimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetSimTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetSimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/simulation/SimulationWorkerTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/simulation/SimulationWorkerTest.java)

</details>



## Purpose and Scope

TLC is the core engine for verifying TLA+ specifications by either exhaustively exploring their state space (model checking) or generating random execution traces (simulation). This page gives a high-level overview of TLC’s architecture, its execution modes, and how TLC processes TLA+ specifications. It serves as an entry point to detailed child pages focused on specific components and features of TLC.

This is a **parent page**. For detailed technical information, refer to these child pages:
- [TLC Core Architecture](#2.1)
- [Specification Processing](#2.2)
- [Model Checking Mode](#2.3)
- [Simulator Mode](#2.4)
- [Debugging Infrastructure](#2.5)
- [Value System and State Representation](#2.6)
- [Trace Management and Serialization](#2.7)
- [Built-in Modules and Extensions](#2.8)

---

## Execution Entry Point: The TLC Class

The `tlc2.TLC` class is the main entry point for running TLC. It parses command-line arguments, configures runtime parameters, and determines the main mode of execution: model checking or simulation.

- **RunMode selection:** TLC supports two primary modes:
  - `MODEL_CHECK` for exhaustive state space exploration.
  - `SIMULATE` for generating random execution traces.
- **Parameter handling:** Command-line options include specification/config files, checkpoint recovery, worker thread count, seed for randomness, liveness checking flags, and trace files.
- **Mode dispatch:** After setting up, TLC dispatches execution to either the `ModelChecker` class (model checking) or the `Simulator` class (simulation).

```mermaid
graph TB
    Main["TLC.main()"] --> HandleParams["handleParameters()"]
    HandleParams --> Process["process()"]
    Process --> Decision{"RunMode?"}
    Decision -->|MODEL_CHECK| MC["ModelChecker.modelCheckImpl()"]
    Decision -->|SIMULATE| Sim["Simulator.simulate()"]
    
    MC --> Workers["Spawn Worker threads"]
    Sim --> SimWorkers["Spawn SimulationWorker threads"]
    
    Workers --> Exploration["State space exploration and checking"]
    SimWorkers --> RandomTraces["Random trace generation"]
```

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/TLC.java:87-237](), [tlatools/org.lamport.tlatools/src/tlc2/TLC.java:301-377]()  

For detailed mechanisms of argument parsing and run mode setup, see [TLC Core Architecture](#2.1).

---

## TLC Specification Processing

TLC relies on the `Tool` abstraction (`tlc2.tool.impl.Tool` and subclasses like `FastTool`) to represent and evaluate TLA+ specifications. Specification files are parsed and processed by SANY, the TLA+ front-end, and then loaded and prepared by `SpecProcessor`.

- **Parsing and semantic analysis** are handled externally by SANY, producing an internal semantic graph.
- **SpecProcessor** applies configuration overrides, identifies constants, invariants, temporal formulas, and properties.
- Tool implementations encapsulate the initial states predicate, next-state relations, invariants, and safety/liveness properties.
- TLC operators such as `TLCGet`/`TLCSet` enable interaction with TLC’s internal runtime state from the specification.

This abstraction enables TLC to evaluate initial/next states and check properties during exploration.

**Sources:** Indirectly referenced in `tlc2.tool.impl.Tool` [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Tool.java:112-294]()

For an in-depth explanation, see [Specification Processing](#2.2).

---

## Model Checking Mode Architecture

The model checker explores the full reachable state space of a TLA+ specification by enumerating states and checking properties.

### Key Components

```mermaid
graph TB
    subgraph ModelChecker
        MC["tlc2.tool.ModelChecker"]
        FPSet["tlc2.tool.fp.FPSet"]
        StateQueue["tlc2.tool.queue.IStateQueue"]
        Trace["ConcurrentTLCTrace"]
    end
    
    subgraph WorkerThreads
        W0["Worker Thread 0"]
        W1["Worker Thread 1"]
        Wn["Worker Thread N"]
    end
    
    subgraph SpecEval
        Tool["tlc2.tool.impl.Tool / FastTool"]
        SpecProc["tlc2.tool.impl.SpecProcessor"]
    end
    
    MC --> FPSet
    MC --> StateQueue
    MC --> Trace
    
    W0 --> StateQueue
    W0 --> FPSet
    W0 --> Tool
    
    W1 --> StateQueue
    W1 --> FPSet
    W1 --> Tool
    
    Wn --> StateQueue
    Wn --> FPSet
    Wn --> Tool
    
    Tool --> SpecProc
```

- **`ModelChecker`**: Orchestrates state space search, manages workers, fingerprints, trace files.
- **`Worker` threads**: Each worker dequeues states, computes successor states via `Tool.getNextStates()`, checks invariants, detects deadlocks, and updates coverage statistics.
- **Fingerprint set (`FPSet`)**: Efficiently stores fingerprints of visited states to prevent re-exploration.
- **State queue (`IStateQueue`)**: Maintains states whose successors are yet to be explored.
- **Trace management**: `ConcurrentTLCTrace` stores the path for counterexample reconstruction.
- **Tool instance**: Provides evaluation of next-state relation and predicates.

### Liveness and Deadlock Checking

- Liveness properties are checked by specialized algorithms integrated with model checking.
- Deadlocks are detected when a state has no successors.
- Workers update and consult these checks dynamically during exploration.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/ModelChecker.java:48-117](), [tlatools/org.lamport.tlatools/src/tlc2/tool/Worker.java:40-158]()

For more, see [Model Checking Mode](#2.3).

---

## Simulator Mode Architecture

The simulator (`tlc2.tool.Simulator`) executes simulations by generating random execution traces instead of exhaustive exploration.

### Architecture Overview

```mermaid
graph TB
    Sim["tlc2.tool.Simulator"]
    Tool["tlc2.tool.impl.Tool / FastTool"]
    LiveCheck["tlc2.tool.liveness.ILiveCheck"]
    WorkerQueue["BlockingQueue<SimulationWorkerResult>"]
    
    subgraph SimulationWorkers ["SimulationWorker Threads"]
        SW0["SimulationWorker 0"]
        SW1["SimulationWorker 1"]
        SWn["SimulationWorker N"]
    end
    
    Sim --> Tool
    Sim --> LiveCheck
    Sim --> WorkerQueue
    
    SW0 --> Tool
    SW0 --> LiveCheck
    SW0 --> WorkerQueue
    
    SW1 --> Tool
    SW1 --> LiveCheck
    SW1 --> WorkerQueue
    
    SWn --> Tool
    SWn --> LiveCheck
    SWn --> WorkerQueue
```

### Core Concepts

- Simulation workers generate random traces guided by the next-state relation.
- Workers track encountered errors such as invariant or liveness violations and report results asynchronously.
- The simulation supports multiple workers to parallelize trace generation.
- Liveness checking (`ILiveCheck`) is optionally integrated to validate temporal properties along traces.
- Special variants include reinforcement learning-based simulators that adjust trace generation strategies.

### TLCGet and TLCSet Operators

- The simulation environment supports TLC’s built-in `TLCGet` and `TLCSet` operators to inspect and modify runtime parameters dynamically.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:66-166](), [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:83-134]()

For an extensive description, see [Simulator Mode](#2.4).

---

## State Representation and the Value System

TLC represents states and values with a dedicated hierarchy of `Value` classes, enabling efficient evaluation and manipulation of TLA+ data structures.

### Value Type Hierarchy

```mermaid
graph TD
    Value["tlc2.value.impl.Value"]
    RecordValue["RecordValue"]
    FcnRcdValue["FcnRcdValue"]
    TupleValue["TupleValue"]
    SetEnumValue["SetEnumValue"]
    IntValue["IntValue"]
    StringValue["StringValue"]
    
    Value --> RecordValue
    Value --> FcnRcdValue
    Value --> TupleValue
    Value --> SetEnumValue
    Value --> IntValue
    Value --> StringValue
```

- `TLCState` encapsulates a full TLA+ state as mappings from variable names to `Value` instances.
- States are fingerprinted to 64-bit hashes for fast comparison and storage in sets (`FPSet`).
- Value normalization ensures consistent and canonical forms for equivalence testing.
- Serialization and deserialization of states are supported via `ValueOutputStream` and `ValueInputStream`.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Tool.java:65-100](), (inferred from knowledge of TLCState and value classes)

For more information, see [Value System and State Representation](#2.6).

---

## Trace Management and Serialization

TLC stores and reconstructs counterexample traces as sequences of states and transitions.

- **Trace Dumping**: On error, TLC writes traces to files in various formats:
  - Binary trace: via `_TLCTrace.tla` module.
  - JSON trace: via `_JsonTrace.tla`.
  - Graph visualization: via `_DotTrace.tla`.
  - TLA+ specification generation: via `_TLCTESpec.tla`.
- **Trace Loading**: TLC can load saved traces to replay or check behavior.
- Trace constraints ensure loaded traces represent valid execution fragments.

**Sources:** [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTrace.tla:1-88](), [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_JsonTrace.tla:1-79]()

See [Trace Management and Serialization](#2.7) for full details.

---

## Debugging and Extensions

### Debugging Infrastructure

- The TLC debugger offers an integrated development experience using the Debug Adapter Protocol.
- `TLCDebugger` acts as the DAP server and integrates with tools like the TLA+ Toolbox.
- Debugging features include breakpoints, stepping, stack frames, and external debugger integration.

### Built-in Modules and Extensions

- TLC ships with built-in implementations of key TLA+ modules:
  - `TLC.tla`
  - `Sequences.tla`
  - `Naturals.tla`
  - `Integers.tla`
- These modules are optimized with Java overrides to improve performance.
- The `TLCGet` and `TLCSet` operators provide access to TLC’s internal runtime data.
- Coverage statistics for checking specification completeness are enabled via `CostModelCreator`.
- Action flow graphs assist in understanding action dependencies in the specification.

For more details, see [Debugging Infrastructure](#2.5) and [Built-in Modules and Extensions](#2.8).

---

## Checkpointing and Recovery

TLC periodically saves its current progress to a checkpoint, capturing the state queue, set of visited states, and trace information. This enables recovery and continuation after an interruption.

- The `ModelChecker` controls checkpoint creation and recovery.
- On recovery, TLC restores data structures such as the state queue and fingerprint set from checkpoint files.
- This feature ensures that long-running model checking sessions can be resumed efficiently.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/ModelChecker.java:108-133](), [tlatools/org.lamport.tlatools/src/tlc2/TLC.java:150-160]()

---

# Summary

TLC provides a robust and extensible framework for verifying TLA+ specifications through two primary modes: exhaustive model checking and randomized simulation. Its architecture cleanly separates specification evaluation, state management, and concurrency control, supported by rich debugging, trace management, and checkpointing features.

For further technical details, explore the dedicated child pages listed at the top of this document.

---

# Page: TLC Core Architecture

# TLC Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_DotTrace.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_DotTrace.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_JsonTrace.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_JsonTrace.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLAPlusCounterExample.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLAPlusCounterExample.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCActionTrace.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCActionTrace.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTESpec.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTESpec.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTrace.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTrace.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTracePlain.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTracePlain.tla)
- [tlatools/org.lamport.tlatools/src/tlc2/TLC.java](tlatools/org.lamport.tlatools/src/tlc2/TLC.java)
- [tlatools/org.lamport.tlatools/src/tlc2/TLCGlobals.java](tlatools/org.lamport.tlatools/src/tlc2/TLCGlobals.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/CheckImplFile.java](tlatools/org.lamport.tlatools/src/tlc2/tool/CheckImplFile.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/ExplorationWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/ExplorationWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/INextStateFunctor.java](tlatools/org.lamport.tlatools/src/tlc2/tool/INextStateFunctor.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/IStateFunctor.java](tlatools/org.lamport.tlatools/src/tlc2/tool/IStateFunctor.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/distributed/TLCServer.java](tlatools/org.lamport.tlatools/src/tlc2/tool/distributed/TLCServer.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/distributed/TLCWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/distributed/TLCWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/distributed/fp/DistributedFPSet.java](tlatools/org.lamport.tlatools/src/tlc2/tool/distributed/fp/DistributedFPSet.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/management/TLCStandardMBean.java](tlatools/org.lamport.tlatools/src/tlc2/tool/management/TLCStandardMBean.java)
- [tlatools/org.lamport.tlatools/test-model/Test2.tla](tlatools/org.lamport.tlatools/test-model/Test2.tla)
- [tlatools/org.lamport.tlatools/test-model/debug/Debug05.tla](tlatools/org.lamport.tlatools/test-model/debug/Debug05.tla)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/Debug05SimTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/Debug05SimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/SimulationTest2PostCondition.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/SimulationTest2PostCondition.java)

</details>



TLC is the model checker for the TLA+ tools suite. Its architecture supports two main modes: exhaustive state-space exploration (Model Checking) and random behavior sampling (Simulation). This page provides a detailed technical explanation of TLC’s core entry point, command-line argument handling, selection of the run mode, and the integration of key functors (`IStateFunctor` and `INextStateFunctor`) used for state exploration.

## Core Entry Point and Configuration

### Main Class: `tlc2.TLC`

The `tlc2.TLC` class is the primary entry point and orchestrator of the TLC verification process. It handles initialization, command-line argument processing, selection of the execution mode (`RunMode`), and the setup of model checking or simulation runs.

- **Initialization**: The `TLC` class is instantiated dynamically (non-static), initializing default parameters such as default run mode (`MODEL_CHECK`), random seed generation, initial file paths, and configuration options.

- **Run Modes**: `TLC` defines an inner enum `RunMode` with two values:
  - `MODEL_CHECK`: Perform exhaustive state-space exploration.
  - `SIMULATE`: Generate random traces up to a configurable depth.

The run mode defaults to `MODEL_CHECK` but can be overridden by command-line argument `-simulate` to switch to simulation.

- **Key Fields**: The class maintains fields for various configurations:
  - File names (`mainFile`, `configFile`), metadata directory.
  - Fingerprint index and configuration for state storage.
  - Flags for cleanup and deadlock detection.
  - Random number seed management.
  - Parameters map for extensibility.
  - Trace configuration: trace file name, actions filter, and maximum depth.
  - State writers for outputting explored states (`IStateWriter`).

- **Command-Line Argument Processing**: The method responsible for parsing and handling CLI arguments, `processArgs`, sets the internal state accordingly, especially `runMode`.

### RunMode Selection Flow

During startup, the application parses command-line arguments to decide which run mode to operate in:

```mermaid
flowchart TD
    Main["tlc2.TLC.main()"] --> Instantiate["Instantiate TLC instance"]
    Instantiate --> Args["Invoke processArgs() for CLI parsing"]
    
    subgraph "RunMode Selection"
        Args -->|Contains '-simulate'| SimulateMode["Set runMode = SIMULATE"]
        Args -->|Otherwise| ModelCheckMode["Set runMode = MODEL_CHECK"]
    end
    
    SimulateMode --> InitSim["Initialize Simulator"]
    ModelCheckMode --> InitMC["Initialize ModelChecker"]
    
    InitSim --> Run["TLC.process()"]
    InitMC --> Run
```

The main control then routes to either simulation or model checking initialization depending on the set mode.

### Worker Management and Fingerprint Configuration

TLC’s concurrency is configured globally via `TLCGlobals`, which manages the number of worker threads (default 1). The fingerprint set (FPSet) configuration — critical for detecting repeated states — is managed via `FPSetConfiguration` and instantiated through `FPSetFactory` based on the selected fingerprint polynomial index.

### Summary of Initialization Steps

1. Parse arguments, set `runMode`.
2. Initialize fingerprint set configuration.
3. Instantiate either `Simulator` (for simulation) or `ModelChecker` (for model checking).
4. Execute the main process loop (`process()`).

Sources:
- [tlatools/org.lamport.tlatools/src/tlc2/TLC.java:87-108]() (RunMode enum and fields)
- [tlatools/org.lamport.tlatools/src/tlc2/TLC.java:214-236]() (Constructor initialization)
- [tlatools/org.lamport.tlatools/src/tlc2/TLCGlobals.java:162-190]() (Worker management methods)

---

## Exploration and Functors

### Exploration Interfaces

TLC abstracts state exploration and generation logic via two related interfaces:

- `IStateFunctor`
- `INextStateFunctor`

These are implemented by classes handling discovered states and transitions, allowing TLC’s core `Tool` to delegate state processing flexibly.

#### `IStateFunctor`

The base interface defines:

- `addElement(TLCState state)`: Called when a new state is generated or discovered.
- Optionally, `setElement(TLCState state)` to reset to a specific state.
- `getStates()`: Returns the collection of states processed.
- `incrementStatesGenerated(long)`: For statistical tracking.
- `halt()`: To signal halting state exploration.

#### `INextStateFunctor`

Extends `IStateFunctor` and adds:

- `addElement(TLCState s, Action a, TLCState t)`: Called when a transition from state `s` via action `a` to state `t` is generated.
- Supports exception signaling when invariants are violated during state additions.

The separation allows different stages of state exploration (initial generation vs. successor computation) to be handled distinctly.

---

### Integration with `tlc2.tool.ExplorationWorker`

`ExplorationWorker` is a key class for simulation-based state exploration. It:

- Implements both `IStateFunctor` and `INextStateFunctor`.
- Collects initial states.
- In the main trace generation loop, retrieves successor states using `tool.getNextStates(this, curState)`, where `this` is the `INextStateFunctor`.
- Detects deadlocks when no successors are available.
- Randomly selects successors for exploration.
- Integrates liveness checking after trace completion.

```mermaid
flowchart LR
    subgraph CodeEntities
        Tool["tlc2.tool.impl.Tool"]
        ExplorationWorker["tlc2.tool.ExplorationWorker"]
        IStateFunctor["tlc2.tool.IStateFunctor"]
        INextStateFunctor["tlc2.tool.INextStateFunctor"]
        TLCState["tlc2.tool.TLCState"]
        Action["tlc2.tool.Action"]
    end
    
    subgraph Logic
        StateGeneration["Generate Initial States"]
        SuccessorGeneration["Generate Successor States"]
    end
    
    Tool -- calls addElement(state) --> IStateFunctor
    Tool -- calls addElement(s, a, t) --> INextStateFunctor
    ExplorationWorker -- implements --> INextStateFunctor
    INextStateFunctor -- extends --> IStateFunctor
    
    StateGeneration -- uses --> Tool
    SuccessorGeneration -- uses --> Tool
    
    ExplorationWorker -- "passes self as visitor" --> Tool
    
    IStateFunctor -- processes --> TLCState
    INextStateFunctor -- processes --> TLCState & Action
```

---

### Data Flow in State Exploration

- The tool generates initial states and notifies `IStateFunctor` via `addElement`.
- During exploration, successor computations invoke `INextStateFunctor.addElement` with `(sourceState, action, nextState)` triplets.
- The worker collects and manages these states, applying validity checks, recording successors for simulation or model checking traversal.

Sources:
- [tlatools/org.lamport.tlatools/src/tlc2/tool/IStateFunctor.java:1-48]() (IStateFunctor interface)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/INextStateFunctor.java:28-49]() (INextStateFunctor interface)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/ExplorationWorker.java:38-165]() (ExplorationWorker implementation and main loop)

---

## Trace and Counterexample Generation

When TLC detects a property violation (invariant, liveness, etc.), it generates a counterexample trace. TLC supports multiple serialization formats for these traces to meet different use cases such as debugging, external analysis, or graphical visualization.

### Supported Trace Serialization Modules

The following TLA+ standard modules provide trace serialization capabilities. Each module is backed by Java code overrides implementing the required input/output behaviors.

| Format | Module            | Key Java Module                                      | Purpose                           |
|--------|-------------------|-----------------------------------------------------|----------------------------------|
| Binary | `_TLCTrace`       | `tlc2.module._TLCTrace`                              | Efficient binary trace serialize/load for fast replay and debugging. |
| JSON   | `_JsonTrace`      | `tlc2.module._JsonTrace`                             | JSON output for external tool integration and human-readable traces. |
| DOT    | `_DotTrace`       | `tlc2.module._DotTrace`                              | Produces GraphViz DOT graphs for visualization of state/action graphs. |
| TLA+   | `_TLCTESpec`      | `tlc2.module._TLCTESpec`                             | Generates a TLA+ specification replay of the counterexample trace. |

Each module defines constants like `_TLCTraceFile` or `_JsonTraceFile` and corresponding operators (e.g., `_TLCTraceSerialize`) which are overridden by Java modules for actual I/O.

### Trace Generation Workflow

1. When a property violation occurs during exploration, TLC instantiates a `CounterExample`.
2. The chosen serialization module formats the trace:
   - States, actions, and transitions are dumped.
   - Liveness loop detection is encoded where applicable.
3. The serialized trace can be loaded later with `-loadTrace`.

This multi-format approach supports diverse debugging scenarios and IDE integrations.

Sources:
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTrace.tla:1-32]()
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_JsonTrace.tla:1-16]()
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_DotTrace.tla:1-27]()
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTESpec.tla:28-56]()

---

## Summary Diagram: TLC Core Architecture Overview

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace
        User["User"]
        CLI["TLC Command-Line"]
        Spec["TLA+ Specification file"]
        TraceStorage["Trace files (binary, JSON, DOT, TLA+)"]
    end
    
    subgraph CodeEntitySpace
        TLCMain["tlc2.TLC"]
        RunModeEnum["TLC.RunMode {MODEL_CHECK, SIMULATE}"]
        Tool["tlc2.tool.impl.Tool"]
        ExplorationWorker["tlc2.tool.ExplorationWorker"]
        Simulator["tlc2.tool.Simulator"]
        ModelChecker["tlc2.tool.ModelChecker"]
        IStateFunctor["tlc2.tool.IStateFunctor"]
        INextStateFunctor["tlc2.tool.INextStateFunctor"]
        TraceModules["_TLCTrace, _JsonTrace, _DotTrace, _TLCTESpec"]
    end
    
    User --> CLI
    CLI -->|Arguments (e.g. -simulate)| TLCMain
    Spec --> TLCMain
    
    TLCMain --> RunModeEnum
    RunModeEnum -->|SIMULATE| Simulator
    RunModeEnum -->|MODEL_CHECK| ModelChecker
    
    Simulator --> ExplorationWorker
    ModelChecker --> Tool
    
    ExplorationWorker -- implements --> INextStateFunctor
    Tool -- calls --> IStateFunctor
    INextStateFunctor -- extends --> IStateFunctor
    
    Tool --> ExplorationWorker
    
    ModelChecker --> TraceModules
    Simulator --> TraceModules
    TraceModules --> TraceStorage
```

---

This page documented the core architecture of TLC, focusing on the main entry point, run mode selection, command-line handling, and the integration of functors for state exploration, as well as trace serialization infrastructure.

Sources:
- [tlatools/org.lamport.tlatools/src/tlc2/TLC.java:1-237]()
- [tlatools/org.lamport.tlatools/src/tlc2/tool/IStateFunctor.java:1-49]()
- [tlatools/org.lamport.tlatools/src/tlc2/tool/INextStateFunctor.java:1-49]()
- [tlatools/org.lamport.tlatools/src/tlc2/tool/ExplorationWorker.java:38-165]()
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTrace.tla:1-32]()
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_JsonTrace.tla:1-16]()
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_DotTrace.tla:1-27]()
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTESpec.tla:1-59]()

---

# Page: Specification Processing

# Specification Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/module-coverage-statistics.md](docs/module-coverage-statistics.md)
- [tlatools/org.lamport.tlatools/src/model/InJarFilenameToStream.java](tlatools/org.lamport.tlatools/src/model/InJarFilenameToStream.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/modanalyzer/SpecObj.java](tlatools/org.lamport.tlatools/src/tla2sany/modanalyzer/SpecObj.java)
- [tlatools/org.lamport.tlatools/src/tlc2/output/EC.java](tlatools/org.lamport.tlatools/src/tlc2/output/EC.java)
- [tlatools/org.lamport.tlatools/src/tlc2/output/MP.java](tlatools/org.lamport.tlatools/src/tlc2/output/MP.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModelCreator.java](tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModelCreator.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/fp/MemFPSet.java](tlatools/org.lamport.tlatools/src/tlc2/tool/fp/MemFPSet.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ModelConfig.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ModelConfig.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ParameterizedSpecObj.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ParameterizedSpecObj.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Spec.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Spec.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/SpecProcessor.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/SpecProcessor.java)
- [tlatools/org.lamport.tlatools/src/tlc2/util/statistics/CountDistinct.java](tlatools/org.lamport.tlatools/src/tlc2/util/statistics/CountDistinct.java)
- [tlatools/org.lamport.tlatools/src/util/ClasspathResourceLocator.java](tlatools/org.lamport.tlatools/src/util/ClasspathResourceLocator.java)
- [tlatools/org.lamport.tlatools/src/util/FilenameToStream.java](tlatools/org.lamport.tlatools/src/util/FilenameToStream.java)
- [tlatools/org.lamport.tlatools/src/util/FilesystemResourceLocator.java](tlatools/org.lamport.tlatools/src/util/FilesystemResourceLocator.java)
- [tlatools/org.lamport.tlatools/src/util/ResourceLocator.java](tlatools/org.lamport.tlatools/src/util/ResourceLocator.java)
- [tlatools/org.lamport.tlatools/src/util/SequentialResourceLocator.java](tlatools/org.lamport.tlatools/src/util/SequentialResourceLocator.java)
- [tlatools/org.lamport.tlatools/src/util/SimpleFilenameToStream.java](tlatools/org.lamport.tlatools/src/util/SimpleFilenameToStream.java)
- [tlatools/org.lamport.tlatools/test-model/PostConditionsTest.cfg](tlatools/org.lamport.tlatools/test-model/PostConditionsTest.cfg)
- [tlatools/org.lamport.tlatools/test-model/PostConditionsTest.tla](tlatools/org.lamport.tlatools/test-model/PostConditionsTest.tla)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailActionTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailActionTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailMixedTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailMixedTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailNoTransTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailNoTransTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailStateTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailStateTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleTest.java)
- [tlatools/org.lamport.tlatools/test/util/SimpleFilenameToStreamTest.java](tlatools/org.lamport.tlatools/test/util/SimpleFilenameToStreamTest.java)
- [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/util/RCPNameToFileIStream.java](toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/util/RCPNameToFileIStream.java)

</details>



## Purpose and Scope

Specification Processing is the crucial phase in TLC where a parsed TLA+ specification is transformed into a fully instantiated, executable model. The class `SpecProcessor` [tlc2/tool/impl/SpecProcessor.java:129-1650]() is the heart of this phase. It accepts the semantic graph generated by the SANY parser (`SpecObj` and related classes), applies the user's model configuration (constant assignments, overrides, invariants, properties, etc.), performs operator pre-evaluation, and ultimately produces the objects used by the TLC model checker during state space exploration.

This page provides an in-depth technical description of `SpecProcessor`'s role in parsing, processing, and preparing the specification for verification tasks, including constant processing, override application, and invariants/properties management.

---

## Overview

The transformation flow from the raw TLA+ specification text to TLC's internal structures passes through several key artifacts and stages:

- **Parsing & Semantic Analysis (SANY):** Produces a `SpecObj` comprising the semantic graph (`ModuleNode`, `OpDefNode`, etc.).
- **Configuration Parsing (ModelConfig):** Reads the model configuration file (.cfg), providing constant assignments and property declarations.
- **Specification Processing (SpecProcessor):** Binds everything together by applying configurations, processing constants and overrides, pre-instantiating definitions, and extracting predicates.

The following diagram captures the flow of data and key processing stages inside `SpecProcessor`:

### SpecProcessor Data Flow Diagram

```mermaid
graph TB
    SANY["SpecObj<br/>(SANY Output)"]
    CFG["ModelConfig<br/>(User Configuration)"]
    SP["SpecProcessor"]

    subgraph "SpecProcessor Phases"
        VAREX["Variable Extraction<br/>and Module Setup"]
        CONSTPROC["Constant Processing<br/>and Overrides"]
        PREDEF["Pre-evaluation of Constant-level Definitions"]
        CONFPROC["Configuration-based Extraction of<br/>Predicates (Init/Next/Props)"]
    end

    OUT_INIT["Vect&lt;Action&gt; initPredVec"]
    OUT_NEXT["Action nextPred"]
    OUT_INV["Action[] invariants"]
    OUT_TEMP["Action[] temporals"]
    OUT_DEFNS["Defns (Definition Table)"]
    OUT_VARS["OpDeclNode[] variablesNodes"]

    SANY --> SP
    CFG --> SP
    SP --> VAREX
    VAREX --> CONSTPROC
    CONSTPROC --> PREDEF
    PREDEF --> CONFPROC

    CONFPROC --> OUT_INIT
    CONFPROC --> OUT_NEXT
    CONFPROC --> OUT_INV
    CONFPROC --> OUT_TEMP
    CONFPROC --> OUT_DEFNS
    CONFPROC --> OUT_VARS
```

**Sources:** [tlc2/tool/impl/SpecProcessor.java:129-195](), [tlc2/tool/impl/Spec.java:87-114](), [tla2sany/modanalyzer/SpecObj.java:40-180]()

---

## Core Data Structures

The `SpecProcessor` class holds several critical fields that form the state of specification processing:

| Field | Type | Description |
| --- | --- | --- |
| `rootModule` | `ModuleNode` | The root TLA+ module node parsed by SANY [tlc2/tool/impl/SpecProcessor.java:143]() |
| `moduleTbl` | `ExternalModuleTable` | All reachable modules from the root [tlc2/tool/impl/SpecProcessor.java:142]() |
| `config` | `ModelConfig` | The model configuration derived from the `.cfg` file [tlc2/tool/impl/SpecProcessor.java:136]() |
| `defns` | `Defns` | Global definition table, mapping operator names to values or expressions [tlc2/tool/impl/SpecProcessor.java:135]() |
| `variablesNodes` | `OpDeclNode[]` | Array of declared state variable operator declaration nodes [tlc2/tool/impl/SpecProcessor.java:141]() |
| `initPredVec` | `Vect<Action>` | Collection of initialization predicates, converted to `Action` objects [tlc2/tool/impl/SpecProcessor.java:149]() |
| `nextPred` | `Action` | The next-state action predicate [tlc2/tool/impl/SpecProcessor.java:150]() |
| `temporals` | `Action[]` | Temporal properties and fairness conditions [tlc2/tool/impl/SpecProcessor.java:151]() |
| `invariants` | `Action[]` | Invariant predicates to be checked during verification [tlc2/tool/impl/SpecProcessor.java:155]() |
| `possiblePostConditions` | `List<Action>` | Post-condition predicates possibly provided via extensions [tlc2/tool/impl/SpecProcessor.java:165]() |

**Sources:** [tlc2/tool/impl/SpecProcessor.java:129-176]()

---

## Processing Pipeline

### 1. Parsing and Variable Extraction

- `SpecProcessor` relies on `SpecObj` [tla2sany/modanalyzer/SpecObj.java:43-180]() to access the semantic graph (root module and external modules).
- It retrieves the declared state variables by invoking `rootModule.getVariableDecls()`.
- The symbol lookup context (`Context` object) is initialized to assist evaluation and substitution steps [tlc2/util/Context.java:34]().

This stage establishes the foundational variable environment and module tables used during subsequent processing.

**Sources:** [tlc2/tool/impl/SpecProcessor.java:378-456](), [tla2sany/modanalyzer/SpecObj.java:177-180]()

---

### 2. Constant Assignment

- User-declared constants in the specification must be assigned concrete values or operators, specified in `.cfg`.
- `SpecProcessor` reads these from the `ModelConfig` instance [tlc2/tool/impl/ModelConfig.java:160-250]() and binds them as `ModelValue` instances [tlc2/tool/impl/Spec.java:96-101]() where applicable.
- Constants can be assigned literal values, or overridden by operators for more dynamic or symbolic instantiation.
- If a declared constant parameter has no assignment, the system throws an error with code `EC.TLC_CONFIG_VALUE_NOT_ASSIGNED_TO_CONSTANT_PARAM` [tlc2/output/EC.java:302]().

Constants are systematically added to the definition table (`defns`) either as concrete values or lazily-evaluated expressions.

**Sources:** [tlc2/tool/impl/SpecProcessor.java:516-560](), [tlc2/tool/impl/Spec.java:87-111]()

---

### 3. Module Overrides via Java Implementations

For performance, TLC allows replacement of TLA+ operator definitions with optimized Java code:

- `SpecProcessor` consults the `TLAClass` instance which loads Java classes matching module names [tlc2/tool/impl/Spec.java:92]().
- Legacy overrides use reflective method name matching to operators.
- Modern overrides use annotations like `@TLAPlusOperator` and `@Evaluation` to identify applicable Java methods [tlc2/overrides/TLAPlusOperator.java](), [tlc2/overrides/Evaluation.java]().
- If multiple overrides apply, the system wraps them with `PriorityEvaluatingValue` to prioritize the Java implementations [tlc2/value/impl/PriorityEvaluatingValue.java:24]().

Overrides replace original definitions in the `defns` table with specialized `MethodValue` wrappers, preserving consistent semantics while accelerating evaluation.

**Sources:** [tlc2/tool/impl/SpecProcessor.java:570-780](), [tlc2/tool/impl/Spec.java:90-100]()

---

### 4. Constant Definition Pre-Evaluation and Caching

- To reduce runtime overhead, constant-level operator definitions—those without state variables or primes—are evaluated eagerly into corresponding values.
- This pre-evaluation occurs in `processConstantDefns` and `processUnprocessedDefns` methods [tlc2/tool/impl/SpecProcessor.java:200-380]().
- Constant caching is controlled by the flag `aggressiveConstantCaching` [tlc2/tool/impl/SpecProcessor.java:297]().
- Operators explicitly marked as "vetoed" (like `RandomElement`) to prevent constant folding maintain their original definition to preserve nondeterminism.
- `preConstantSnapshot` and `snapshot` are `Defns` objects that capture the pre- and post-constant evaluation state of the definitions, serving as checkpoints for possible rollback or debug inspection.

The result is a `Defns` table with many operator definitions replaced by constant values, improving model checking efficiency.

**Sources:** [tlc2/tool/impl/SpecProcessor.java:200-369]()

---

### 5. Configuration-Based Extraction of Predicates

Using the user configuration (`ModelConfig`), `SpecProcessor` extracts and translates key predicates and properties:

- **Initial Predicates (`initPredVec`)**: Predicates representing initialization conditions (`INIT`).
- **Next-State Predicate (`nextPred`)**: The `NEXT` action predicate.
- **Invariants (`invariants`)**: The set of state invariants from `INVARIANT`.
- **Temporal Properties (`temporals`)**: Properties declared as `PROPERTY` or fairness conditions.
- **Implied Properties and Constraints**: Additional properties implicitly inferred or explicitly stated in the `.cfg` file.
- **Model and Action Constraints (`modelConstraints`, `actionConstraints`)**: Restrict state and action spaces further.
- **Periodic, RL Reward, and Possible Constraints**: Extensions for specialized behaviors.

These are converted into `Action` objects encapsulating their semantics, ready for checking during model exploration.

**Sources:** [tlc2/tool/impl/SpecProcessor.java:900-1372](), [tlc2/tool/impl/ModelConfig.java:160-200]()

---

## Advanced Feature: Parameterized Specifications

`ParameterizedSpecObj` [tlc2/tool/impl/ParameterizedSpecObj.java:56-125]() extends the core parsing results to support dynamically injected constraints such as additional invariants, post-conditions, or views:

- Used by tools like the TLC Debugger or REPL to evaluate expressions within the current state context without modifying the original `.tla` source.
- Adds "extendees" to the root module's sibling modules list dynamically to incorporate these additional modules.
- Processes constant definitions and overrides for these injected modules to integrate seamlessly with the base specification.

This flexibility supports interactive use cases where the specification is extended on the fly.

**Sources:** [tlc2/tool/impl/ParameterizedSpecObj.java:56-125]()

---

## Code Entity Mapping

The following diagram aligns the natural language concepts in TLA+ specification processing with the key implementation classes and data structures:

### From Specification Concepts to Code Entities

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        VAR["State Variables"]
        CONST["Constant Assignments"]
        INV["Invariants/Properties"]
        JAVA["Java Operator Overrides"]
    end

    subgraph "Code Entities in tlc2.tool.impl and tla2sany.semantic"
        ODN["OpDeclNode<br/>(tla2sany.semantic)"]
        MV["ModelValue<br/>(tlc2.value.impl)"]
        ACT["Action<br/>(tlc2.tool)"]
        MVAL["MethodValue<br/>(tlc2.value.impl)"]
        SP["SpecProcessor<br/>(tlc2.tool.impl)"]
    end

    VAR --- ODN
    CONST --- MV
    INV --- ACT
    JAVA --- MVAL
    SP -.->|"processes variables"| ODN
    SP -.->|"installs constants as"| MV
    SP -.->|"populates invariants as"| ACT
    SP -.->|"loads overrides as"| MVAL
```

**Sources:** [tlc2/tool/impl/SpecProcessor.java:129-176](), [tlc2/tool/Action.java:30](), [tlc2/value/impl/ModelValue.java:45]()

---

## Configuration Keyword Mapping

| Configuration Keyword | Field in `SpecProcessor` | Node Type from Semantic Graph |
| :-------------------- | :----------------------- | :---------------------------- |
| `INIT`                | `initPredVec`            | `ExprNode` or `Action`        |
| `NEXT`                | `nextPred`               | `OpApplNode`                  |
| `INVARIANT`           | `invariants`             | `Action`                     |
| `PROPERTY` (PROPERTIES)| `temporals`              | `Action`                     |
| `CONSTRAINT`           | `modelConstraints`       | `ExprNode`                   |

This shows how user model configuration declarations correspond to processed predicate/action fields within `SpecProcessor`.

**Sources:** [tlc2/tool/impl/SpecProcessor.java:149-166](), [tlc2/tool/impl/ModelConfig.java:160-200]()

---

## Error Handling and Reporting

- If the underlying `SpecObj` signals parsing or semantic errors (`getErrorLevel()` > 0), `SpecProcessor` aborts immediately, reporting error code `EC.TLC_PARSING_FAILED` [tlc2/output/EC.java:123-138]().
- Configuration errors such as missing constant assignments raise user-understandable errors like `EC.TLC_CONFIG_VALUE_NOT_ASSIGNED_TO_CONSTANT_PARAM`.
- Error reporting is standardized via the `MP` (Message Printer) logger [tlc2/output/MP.java:85]().

This consistent handling ensures that specification or configuration faults terminate processing with clear diagnostics.

**Sources:** [tlc2/tool/impl/SpecProcessor.java:445-460](), [tlc2/output/EC.java:16](), [tlc2/output/MP.java:85]()

---

## Summary

The `SpecProcessor` is a central synthesis component bridging the gap between the parsed specification and the runtime semantics checked by TLC. Its responsibilities include:

- Managing the semantic modules and variable declarations from SANY's `SpecObj`.
- Applying user configurations such as constants, overrides, and properties.
- Pre-processing and optimizing operator definitions for efficient evaluation.
- Extracting predicates and temporal properties which are model checked.

Through these transformations, it prepares an internal model representation that is accurate, efficient, and ready for state space exploration and verification.

---

**Sources:**

- [tlc2/tool/impl/SpecProcessor.java:129-1650]()
- [tla2sany/modanalyzer/SpecObj.java:40-180]()
- [tlc2/tool/impl/Spec.java:87-114]()
- [tlc2/tool/impl/ParameterizedSpecObj.java:56-125]()
- [tlc2/tool/impl/ModelConfig.java:160-250]()
- [tlc2/output/EC.java:16-180]()
- [tlc2/output/MP.java:85-155]()
- [tlc2/tool/Action.java:20-60]()
- [tlc2/value/impl/ModelValue.java:40-60]()

---

# Page: Model Checking Mode

# Model Checking Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/src/tlc2/module/TLCGetSet.java](tlatools/org.lamport.tlatools/src/tlc2/module/TLCGetSet.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/AbstractChecker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/AbstractChecker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/ITool.java](tlatools/org.lamport.tlatools/src/tlc2/tool/ITool.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/ModelChecker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/ModelChecker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/RLActionSimulationWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/RLActionSimulationWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java](tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/StateVec.java](tlatools/org.lamport.tlatools/src/tlc2/tool/StateVec.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/Worker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/Worker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModel.java](tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModel.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModelNode.java](tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModelNode.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/fp/OffHeapDiskFPSet.java](tlatools/org.lamport.tlatools/src/tlc2/tool/fp/OffHeapDiskFPSet.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemList.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemList.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemListExt.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemListExt.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Tool.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Tool.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/AbstractDiskGraph.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/AbstractDiskGraph.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/DebugTableauDiskGraph.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/DebugTableauDiskGraph.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/DiskGraph.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/DiskGraph.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/GraphNode.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/GraphNode.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNAction.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNAction.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNAll.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNAll.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNBool.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNBool.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNConj.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNConj.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNDisj.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNDisj.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNEven.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNEven.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNNeg.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNNeg.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNNext.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNNext.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNState.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LNState.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LiveCheck.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LiveCheck.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LiveExprNode.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LiveExprNode.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LiveWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LiveWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/Liveness.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/Liveness.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/TBGraphNode.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/TBGraphNode.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/TBPar.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/TBPar.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/TableauDiskGraph.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/TableauDiskGraph.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/TableauNodePtrTable.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/TableauNodePtrTable.java)
- [tlatools/org.lamport.tlatools/src/tlc2/util/IdThread.java](tlatools/org.lamport.tlatools/src/tlc2/util/IdThread.java)
- [tlatools/org.lamport.tlatools/test-benchmark/tlc2/tool/fp/OffHeapIndexerBenchmark-1738204827-939925801.json](tlatools/org.lamport.tlatools/test-benchmark/tlc2/tool/fp/OffHeapIndexerBenchmark-1738204827-939925801.json)
- [tlatools/org.lamport.tlatools/test-benchmark/tlc2/tool/fp/OffHeapIndexerBenchmark.java](tlatools/org.lamport.tlatools/test-benchmark/tlc2/tool/fp/OffHeapIndexerBenchmark.java)
- [tlatools/org.lamport.tlatools/test-model/TLCSet.tla](tlatools/org.lamport.tlatools/test-model/TLCSet.tla)
- [tlatools/org.lamport.tlatools/test-model/TLCSetPost.cfg](tlatools/org.lamport.tlatools/test-model/TLCSetPost.cfg)
- [tlatools/org.lamport.tlatools/test-model/TLCSetSim.tla](tlatools/org.lamport.tlatools/test-model/TLCSetSim.tla)
- [tlatools/org.lamport.tlatools/test-verify/tlc2/tool/fp/OffHeapDiskFPSetJPFTest.java](tlatools/org.lamport.tlatools/test-verify/tlc2/tool/fp/OffHeapDiskFPSetJPFTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetMultiSimTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetMultiSimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetSimTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetSimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/LongArraysTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/LongArraysTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapBitshiftingIndexerParameterizedTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapBitshiftingIndexerParameterizedTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapBitshiftingIndexerTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapBitshiftingIndexerTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapIndexerEquivalenceTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapIndexerEquivalenceTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapIndexerParameterizedTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapIndexerParameterizedTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapInfPrecisionIndexerParameterizedTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapInfPrecisionIndexerParameterizedTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapIteratorTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapIteratorTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapMult1024IndexerParameterizedTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapMult1024IndexerParameterizedTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/DiskGraphTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/DiskGraphTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/TableauDiskGraphTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/TableauDiskGraphTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/TableauNodePtrTableTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/TableauNodePtrTableTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/simulation/SimulationWorkerTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/simulation/SimulationWorkerTest.java)

</details>



## Purpose and Scope

This page documents TLC's **model checking mode**, the primary verification mode where TLC exhaustively explores the entire reachable state space of a TLA+ specification to check safety and liveness properties. Unlike the simulation mode, which generates random traces for approximate checking, model checking systematically generates all states reachable from the initial states defined by the spec, enabling thorough verification.

The model checker supports two exploration strategies: **breadth-first search (BFS)** as the standard mode implemented by `ModelChecker` and **depth-first iterative deepening (DFID)** implemented by `DFIDModelChecker`. The mode also supports multi-threaded exploration via parallel worker threads, explicit deadlock detection, invariant checking, and complex liveness property verification.

For a detailed description of specifications parsing and preparation before model checking, see [Specification Processing](#2.2).

---

## Overview of Model Checking Execution

Model checking is the default run mode (`Mode.MODEL_CHECK`) selected by TLC (see `tla2.tool.impl.Tool.Mode`) when `-simulate` is not specified. The process consists of the following key phases:

1. **Initialization**: Compute initial states satisfying the `Init` predicate.
2. **State Space Exploration**: Iteratively generate successors of each state by applying the `Next` action(s).
3. **Invariant and Deadlock Checking**: Check all invariants hold for each generated state, and optionally detect deadlocks if no successor states exist.
4. **Liveness Checking**: After or during exploration, verify temporal liveness properties by analyzing cycles in the behavior graph.

---

## Architecture

Model checking is orchestrated mainly by the class `ModelChecker` (for BFS). It initializes multiple `Worker` threads to explore states in parallel, leveraging a shared **state queue** and a **fingerprint set (FPSet)** to avoid redundant state visits.

```mermaid
graph TB
    subgraph ControlSpace
        TLC["TLC (Main entry point)"]
        ModelChecker["ModelChecker"]
        DFIDModelChecker["DFIDModelChecker"]
    end

    subgraph ExecutionSpace
        WorkerThreads["Worker threads (Worker.java)"]
        StateQueue["IStateQueue (state queue)"]
        FingerprintSet["FPSet (Fingerprint set)"]
    end

    subgraph VerificationSpace
        Tool["Tool (Tool.java)"]
        LiveCheck["LiveCheck (Liveness checking)"]
        Trace["ConcurrentTLCTrace (trace file)"]
    end

    TLC --> ModelChecker
    TLC --> DFIDModelChecker
    ModelChecker --> WorkerThreads
    ModelChecker --> StateQueue
    ModelChecker --> FingerprintSet
    WorkerThreads --> Tool
    WorkerThreads --> FingerprintSet
    WorkerThreads --> Trace
    ModelChecker --> LiveCheck
```

- **TLC main** launches either `ModelChecker` or `DFIDModelChecker` based on the mode.
- **ModelChecker** manages worker threads, the state queue, fingerprint set, and liveness checking.
- **Worker** threads repeatedly dequeue states and generate their successors using the **Tool** abstraction that evaluates the spec's `Next` action(s).
- **FPSet** stores 64-bit state fingerprints to detect duplicates efficiently.
- **LiveCheck** handles liveness property verification by analyzing the behavior graph.
- **ConcurrentTLCTrace** records state fingerprints and transitions for error trace reconstruction.

**Sources:**  
- [tlc2/tool/ModelChecker.java:48-49, 74-100]()  
- [tlc2/tool/Worker.java:40-158]()  
- [tlc2/tool/ITool.java:52-64]()  

---

## Exploration Strategy and Worker Threads

### Worker Thread Lifecycle

`Worker` threads implement the core loop of the BFS exploration:

1. **Dequeue:** Retrieve a state from the shared `IStateQueue`. If no state is available, the worker signals completion [tlc2/tool/Worker.java:96-101]().
2. **Generate successors:** Call `Tool.getNextStates()` to enumerate all possible next states from the current state [tlc2/tool/Worker.java:116]().
3. **Fingerprint & duplicate detection:** Each successor's fingerprint is computed and checked against the global `FPSet`. Already visited states are not re-enqueued.
4. **Enqueue new states:** Unseen states are added back to the queue and written to the trace file [tlc2/tool/Worker.java:142-143]().
5. **Deadlock detection:** If no successors are generated, and deadlock checking is enabled, report a deadlock error [tlc2/tool/Worker.java:125-130]().

This multi-threaded design exploits multi-core processors and achieves near-linear speedup with the number of workers.

### Breadth-First Search (BFS)

The BFS approach, implemented by `ModelChecker`, explores states level-by-level, ensuring shortest counterexample traces. It creates a fixed thread pool of `Worker`s equal to the configured `TLCGlobals.getNumWorkers()` [tlc2/tool/ModelChecker.java:80-85]().

### Depth-First Iterative Deepening (DFID)

The class `DFIDModelChecker` implements DFID, repeatedly deepening the search limit. It currently supports only a single worker thread and does not perform liveness checking [tlc2/tool/DFIDModelChecker.java:57-77]().

---

## Safety Property Verification

### Invariant Checking and Deadlock Detection

- **Invariant checking:** Each worker validates the generated states satisfy all invariants (`Tool.getInvariants()`) immediately upon generation [tlc2/tool/ITool.java:175]() and [tlc2/tool/Worker.java:116-117]().

- **Deadlock detection:** Enabled optionally, a deadlock is detected if a state yields no successor states (i.e., `getNextStates` returns empty). The worker signals a deadlock error in that case [tlc2/tool/Worker.java:125-130]().

### Data Flow for Safety Checking

```mermaid
graph LR
    Worker["Worker.run()"]
    GetNextStates["tool.getNextStates()"]
    NoSuccessors{"Successor set empty?"}
    DeadlockError["Error: TLC_DEADLOCK_REACHED"]
    FPSetPut["FPSet.put(fp)"]
    
    Worker --> GetNextStates
    GetNextStates --> NoSuccessors
    NoSuccessors -- Yes --> DeadlockError
    NoSuccessors -- No --> FPSetPut
```

When no successors are generated, the deadlock error is raised. Otherwise, new states' fingerprints are added to the `FPSet`.

**Sources:**  
- [tlc2/tool/Worker.java:116-130]()  
- [tlc2/tool/ITool.java:175-185]()  

---

## Liveness Checking

TLC's liveness checking verifies temporal properties that require analyzing infinite behaviors, typically by detecting cycles in the state graph.

### Core Concepts

- **Behavior graph:** Nodes are states, edges are transitions.
- **Strongly Connected Components (SCCs):** Cycles in the graph that may violate liveness properties.
- **Tableau construction:** For complex temporal formulas, TLC transforms properties into tableaux for graph analysis.

### Liveness Checking Workflow

1. **Graph Construction:** The workers add states and their transitions to a persistent **DiskGraph** (via `LiveCheck`) during exploration [tlc2/tool/liveness/LiveCheck.java:95-140]().
2. **SCC Search:** After or during exploration, multiple `LiveWorker` threads run a depth-first search implementing Tarjan's SCC algorithm iteratively to detect cycles [tlc2/tool/liveness/LiveWorker.java:151-181]().
3. **Property Checking:** Each SCC is checked for possible liveness violations; a violation triggers counterexample reconstruction and error reporting.
4. **Multi-threading:** `LiveWorker` instances operate concurrently for efficient liveness checks in large graphs.

### Liveness Related Classes and Roles

| Component            | Class                   | Description                                                     |
|----------------------|-------------------------|-----------------------------------------------------------------|
| Liveness Orchestrator | `LiveCheck`             | Coordinates updates and triggers consistency checks [LiveCheck.java:49()] |
| Behavior Graph Storage| `AbstractDiskGraph`     | Stores the on-disk liveness graph representation                |
| SCC Search           | `LiveWorker`            | Performs SCC search and violation detection                     |
| Graph Nodes          | `GraphNode` / `TBGraphNode` | Represents individual states/nodes in the liveness graph       |

### Diagram: Liveness Checking Overview

```mermaid
graph TB
    subgraph WorkerThread
        AddNextState["LiveCheck.addNextState(...)"]
        WriteToDiskGraph["Update DiskGraph"]
    end
    subgraph LivenessCheck
        LiveWorker["LiveWorker threads"]
        SCCAlgorithm["Tarjan's SCC Search"]
        ViolationCheck["Liveness Violation Check"]
        ErrorTrace["Counterexample Reconstruction"]
    end

    WorkerThread --> WriteToDiskGraph
    WriteToDiskGraph --> LiveWorker
    LiveWorker --> SCCAlgorithm
    SCCAlgorithm --> ViolationCheck
    ViolationCheck --> ErrorTrace
```

**Sources:**  
- [tlc2/tool/liveness/LiveCheck.java:49-140]()  
- [tlc2/tool/liveness/LiveWorker.java:44-181]()  
- [tlc2/tool/liveness/Liveness.java:49-130]()  

---

## State Management and Fingerprinting

### Fingerprint Sets (FPSet)

TLC uses 64-bit fingerprints to represent states uniquely. The fingerprints are stored in an FPSet, which supports fast duplicate detection to prune the state space.

- **Off-heap implementations:** For large models, `OffHeapDiskFPSet` allows memory management outside Java heap space to reduce garbage collection and increase scalability [tlc2/tool/fp/OffHeapDiskFPSet.java:43-167]().
- **Indexer strategies:** Specialized indexers like `BitshiftingIndexer` optimize mapping fingerprints to memory buckets based on the number of bits allocated for indexing [tlc2/tool/fp/OffHeapDiskFPSet.java:140-158]().
- **Eviction:** When the cache fills, the FPSet flushes data to disk; multiple workers synchronize eviction to avoid bottlenecks [tlc2/tool/fp/OffHeapDiskFPSet.java:190-201]().

### Trace Management

- TLC records explored states and transitions in a **ConcurrentTLCTrace** that allows reconstructing the full trace leading to an error.
- Trace management handles concurrent writes from multiple workers [tlc2/tool/ModelChecker.java:58-60]().

**Sources:**  
- [tlc2/tool/fp/OffHeapDiskFPSet.java:43-201]()  
- [tlc2/tool/ModelChecker.java:58-60]()  
- [tlc2/tool/Worker.java:83-85]()  

---

## Worker Threads and ModelChecker Association

### Natural Language to Code Entities Diagram

```mermaid
graph TB
    TLC["TLC (tla2.tool.impl.Tool)"] -->|Selects run mode| ModelChecker["ModelChecker (tlc2.tool.ModelChecker)"]
    ModelChecker -->|Starts| WorkerThreads["Worker Threads (tlc2.tool.Worker)"]
    WorkerThreads -->|Invoke| Tool["Tool (tlc2.tool.impl.Tool)"]
    WorkerThreads -->|Store fingerprints| FPSet["FPSet Storage (tlc2.tool.fp.FPSet)"]
    WorkerThreads -->|Write trace| Trace["ConcurrentTLCTrace"]
    ModelChecker --> LiveCheck["LiveCheck (tlc2.tool.liveness.LiveCheck)"]
```

This diagram maps natural language terms for the components in model checking mode to their code entities.

---

### Exploration Workflow Diagram

```mermaid
graph TD
    Worker[Worker Thread (tlc2.tool.Worker)] --> StateQueue["IStateQueue: Dequeue State"]
    Worker -->|Get next states| Tool["Tool.getNextStates()"]
    Tool -->|Evaluate Next action| TLCState["Next states (TLCState)"]
    Worker -->|Fingerprint states| FPSet["FPSet: Check and Insert"]
    FPSet -- New State --> StateQueue["IStateQueue: Enqueue State"]
    Worker -->|Check invariants and deadlocks| ErrorHandling["Error Handling"]
    Worker -->|Add transitions to| LiveCheck["LiveCheck: Add state and next states"]
    LiveCheck --> LiveWorker["LiveWorker: SCC search & violation detection"]
    LiveWorker -- Find violation --> CounterExample["Counterexample Construction"]
```

---

## Deadlock Detection Details

Deadlocks are detected when a state has zero successor states. This is signaled as a violation (error code `TLC_DEADLOCK_REACHED`). The check is performed in each worker after generating successors and before enqueuing new states.

---

## Summary

TLC's model checking mode exhaustively explores reachable states using multiple worker threads in BFS or iterative deepening DFS modes. It checks safety properties dynamically during exploration through invariants and deadlock detection, while liveness checking is performed by maintaining a behavior graph analyzed for cycles that violate temporal properties. The architecture balances concurrency, efficient state management via fingerprint sets, and proven graph algorithms for property verification.

---

**Key Classes and Files**

| Concept               | Code Entity/Class                      | File Location                              |
|-----------------------|--------------------------------------|--------------------------------------------|
| ModelChecker Main     | `ModelChecker`                       | `tlc2/tool/ModelChecker.java`               |
| Exploration Worker     | `Worker`                            | `tlc2/tool/Worker.java`                      |
| State Queue            | `IStateQueue`                       | `tlc2/tool/queue/IStateQueue.java`          |
| Fingerprint Set        | `FPSet` (e.g., `OffHeapDiskFPSet`) | `tlc2/tool/fp/OffHeapDiskFPSet.java`        |
| Liveness Checking      | `LiveCheck`, `LiveWorker`           | `tlc2/tool/liveness/LiveCheck.java` and `LiveWorker.java` |
| Tool Interface         | `Tool` (and `ITool` abstraction)   | `tlc2/tool/impl/Tool.java` and `ITool.java` |
| Deadlock Checking      | in `Worker.run()`                   | `tlc2/tool/Worker.java`                      |
| Trace Management       | `ConcurrentTLCTrace`                | `tlc2/tool/ModelChecker.java`                |

---

**Sources:**  
- [tlc2/tool/ModelChecker.java:40-100]()  
- [tlc2/tool/Worker.java:40-158]()  
- [tlc2/tool/ITool.java:52-64]()  
- [tlc2/tool/liveness/LiveCheck.java:49-140]()  
- [tlc2/tool/liveness/LiveWorker.java:44-181]()  
- [tlc2/tool/fp/OffHeapDiskFPSet.java:43-201]()  
- [tlc2/tool/ModelChecker.java:58-60]()

---

# Page: Simulator Mode

# Simulator Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/src/tlc2/module/TLCGetSet.java](tlatools/org.lamport.tlatools/src/tlc2/module/TLCGetSet.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/AbstractChecker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/AbstractChecker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/ITool.java](tlatools/org.lamport.tlatools/src/tlc2/tool/ITool.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/ModelChecker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/ModelChecker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/RLActionSimulationWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/RLActionSimulationWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java](tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/StateVec.java](tlatools/org.lamport.tlatools/src/tlc2/tool/StateVec.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/Worker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/Worker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModel.java](tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModel.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModelNode.java](tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModelNode.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemList.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemList.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemListExt.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemListExt.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Tool.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Tool.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/ILiveCheck.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/ILiveCheck.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LiveCheck1.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LiveCheck1.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/NoOpLiveCheck.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/NoOpLiveCheck.java)
- [tlatools/org.lamport.tlatools/src/tlc2/util/IdThread.java](tlatools/org.lamport.tlatools/src/tlc2/util/IdThread.java)
- [tlatools/org.lamport.tlatools/test-model/TLCSet.tla](tlatools/org.lamport.tlatools/test-model/TLCSet.tla)
- [tlatools/org.lamport.tlatools/test-model/TLCSetPost.cfg](tlatools/org.lamport.tlatools/test-model/TLCSetPost.cfg)
- [tlatools/org.lamport.tlatools/test-model/TLCSetSim.tla](tlatools/org.lamport.tlatools/test-model/TLCSetSim.tla)
- [tlatools/org.lamport.tlatools/test-model/simulation/Example1.cfg](tlatools/org.lamport.tlatools/test-model/simulation/Example1.cfg)
- [tlatools/org.lamport.tlatools/test-model/simulation/Example1.tla](tlatools/org.lamport.tlatools/test-model/simulation/Example1.tla)
- [tlatools/org.lamport.tlatools/test-model/simulation/Example2.cfg](tlatools/org.lamport.tlatools/test-model/simulation/Example2.cfg)
- [tlatools/org.lamport.tlatools/test-model/simulation/Example2.tla](tlatools/org.lamport.tlatools/test-model/simulation/Example2.tla)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetMultiSimTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetMultiSimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetSimTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetSimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/AbstractExampleTestCase.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/AbstractExampleTestCase.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/AbstractExample_TTrace.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/AbstractExample_TTrace.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/Example1Test.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/Example1Test.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/Example2Test.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/Example2Test.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/LiveCheckExample1Test.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/LiveCheckExample1Test.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/LiveCheckExample2Test.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/LiveCheckExample2Test.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/LiveCheckSimulationTest2a.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/LiveCheckSimulationTest2a.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/SimulationTest2a.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/simulation/SimulationTest2a.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/simulation/SimulationWorkerTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/simulation/SimulationWorkerTest.java)

</details>



## Purpose and Scope

This page documents TLC's Simulator Mode, which generates random traces through the state space instead of performing exhaustive exploration. Simulator Mode is useful for quickly finding counterexamples in large or infinite state spaces where exhaustive model checking is impractical. For information about exhaustive state space exploration, see [Model Checking Mode](2.3). For the overall TLC architecture, see [TLC: The TLA+ Model Checker](2).

---

## Overview and Comparison to Model Checking

Simulator Mode generates random behaviors (traces) by probabilistically selecting initial states and successor states. Unlike Model Checking Mode, which exhaustively explores all reachable states using BFS or DFS, Simulator Mode trades completeness for scalability:

| Aspect | Model Checking Mode | Simulator Mode |
|--------|--------------------|----------------|
| **Exploration Strategy** | Exhaustive BFS/DFS | Random trace generation |
| **Completeness** | Finds all reachable errors | May miss errors |
| **Memory Usage** | Bounded by state space size | Bounded by trace depth |
| **Termination** | When state space exhausted | When trace limit reached |
| **Use Case** | Small/medium state spaces | Large/infinite state spaces |

The core entry point is the `Simulator` class, which coordinates multiple `SimulationWorker` threads that independently generate random traces.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:66-165]()

---

## Core Architecture

### Component Overview

```mermaid
graph TB
    Simulator["Simulator<br/>(Main Coordinator)"]
    Tool["ITool<br/>(Spec Processing)"]
    
    subgraph "Worker Pool"
        SW1["SimulationWorker 0<br/>seed: S0"]
        SW2["SimulationWorker 1<br/>seed: S1"]
        SWN["SimulationWorker N<br/>seed: SN"]
    end
    
    ResultQueue["BlockingQueue&lt;SimulationWorkerResult&gt;<br/>(Shared Result Channel)"]
    
    InitStates["StateVec initStates<br/>(Computed Once)"]
    
    Statistics["Shared Statistics<br/>numOfGenStates: LongAdder<br/>numOfGenTraces: AtomicLong<br/>welfordM2AndMean: AtomicLong"]
    
    ProgressReport["ProgressReport Thread<br/>(Periodic Updates)"]
    
    Simulator --> Tool
    Simulator --> InitStates
    Simulator --> SW1
    Simulator --> SW2
    Simulator --> SWN
    Simulator --> ResultQueue
    Simulator --> Statistics
    Simulator --> ProgressReport
    
    SW1 --> InitStates
    SW2 --> InitStates
    SWN --> InitStates
    
    SW1 --> Tool
    SW2 --> Tool
    SWN --> Tool
    
    SW1 --> ResultQueue
    SW2 --> ResultQueue
    SWN --> ResultQueue
    
    SW1 --> Statistics
    SW2 --> Statistics
    SWN --> Statistics
```

The `Simulator` class [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:66-165]() creates and manages multiple `SimulationWorker` threads, each with its own `RandomGenerator` seeded differently. Workers share access to the initial states (`StateVec initStates`), the specification tool (`ITool`), a result queue, and statistics counters.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:91-165](), [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:83-119]()

---

### Simulator Class Responsibilities

The `Simulator` class coordinates simulation execution:

```mermaid
graph LR
    Init["Initialize<br/>Simulator"]
    ComputeInit["Compute Initial States<br/>tool.getInitStates()"]
    CreateWorkers["Create N SimulationWorker<br/>instances with unique seeds"]
    StartWorkers["Start all workers<br/>worker.start(initStates)"]
    ConsumeResults["Consume results from<br/>workerResultQueue"]
    HandleError["Handle error:<br/>printBehavior()"]
    HandleOK["Worker terminated OK"]
    Shutdown["shutdownAndJoinWorkers()"]
    Summary["printSummary()"]
    
    Init --> ComputeInit
    ComputeInit --> CreateWorkers
    CreateWorkers --> StartWorkers
    StartWorkers --> ConsumeResults
    ConsumeResults --> HandleError
    ConsumeResults --> HandleOK
    ConsumeResults --> ConsumeResults
    HandleError --> ConsumeResults
    HandleOK --> Shutdown
    Shutdown --> Summary
```

The `Simulator.simulate()` method [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:246-435]() orchestrates the simulation process:

1. **Check assumptions** via `tool.checkAssumptions()` [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:254]()
2. **Compute initial states** once via `tool.getInitStates()` [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:266]()
3. **Validate initial states** against invariants [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:276-313]()
4. **Create and start workers** [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:355-362]()
5. **Consume worker results** from `workerResultQueue` [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:367-435]()
6. **Handle errors** by printing behaviors or continuing based on `TLCGlobals.continuation`
7. **Shut down workers** when complete or on fatal error [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:220-237]()

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:246-435]()

---

### SimulationWorker Thread Execution

Each `SimulationWorker` [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:83]() operates independently:

```mermaid
graph TB
    Start["Worker.run()"]
    Loop["simulateAndReport()"]
    PreTrace["collectPreTrace()"]
    SimTrace["simulateRandomTrace()"]
    PostTrace["Push result to queue"]
    CheckCount["traceCnt >= maxTraceNum?"]
    CheckInterrupt["Thread interrupted?"]
    PushOK["Push OK result"]
    
    Start --> Loop
    Loop --> PreTrace
    PreTrace --> SimTrace
    SimTrace --> PostTrace
    PostTrace --> CheckCount
    CheckCount -->|No| CheckInterrupt
    CheckInterrupt -->|No| Loop
    CheckCount -->|Yes| PushOK
    CheckInterrupt -->|Yes| PushOK
```

The worker's main loop [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:467-507]() generates traces until reaching `maxTraceNum` or being interrupted. Each trace generation is independent, allowing the worker to continue after errors if `TLCGlobals.continuation` is enabled.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:467-507]()

---

## Random Trace Generation

### Trace Generation Algorithm

The `SimulationWorker.simulateRandomTrace()` method [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:660-728]() implements the core trace generation logic:

```mermaid
graph TB
    SelectInit["a) Randomly select initial state<br/>curState = randomState(initStates)"]
    LoopStart["For i = 0 to maxTraceDepth"]
    CheckInterrupt["checkForInterrupt()"]
    ClearNext["nextStates.clear()"]
    FilterActions["filterActions(allActions)"]
    SelectAction["b) Select action index randomly<br/>index = getNextActionIndex()"]
    GenNext["c) Generate successors<br/>tool.getNextStates(curState, action)"]
    CheckEmpty["nextStates.empty()?"]
    CheckDeadlock["checkDeadlock enabled?"]
    ReturnDeadlock["Return DEADLOCK error"]
    Break["Break (end trace)"]
    SelectSucc["d) Randomly select successor<br/>s1 = randomState(nextStates)"]
    UpdateCur["curState = s1"]
    PostTrace["postTrace(curState)"]
    CheckLive["liveCheck.addNextState()"]
    Return["Return OK"]
    
    SelectInit --> LoopStart
    LoopStart --> CheckInterrupt
    CheckInterrupt --> ClearNext
    ClearNext --> FilterActions
    FilterActions --> SelectAction
    SelectAction --> GenNext
    GenNext --> CheckEmpty
    CheckEmpty -->|Yes| CheckDeadlock
    CheckDeadlock -->|Yes| ReturnDeadlock
    CheckDeadlock -->|No| Break
    CheckEmpty -->|No| SelectSucc
    SelectSucc --> UpdateCur
    UpdateCur --> CheckLive
    CheckLive --> LoopStart
    LoopStart -->|Done| PostTrace
    PostTrace --> Return
```

The algorithm follows four key steps labeled (a)-(d) in the code comments:

- **(a)** Randomly select an initial state from `initStates` [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:664]()
- **(b)** Randomly select an action from the available actions [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:682]()
- **(c)** Generate successor states for the current state and selected action [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:685]()
- **(d)** Randomly select one successor to continue the trace [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:701]()

If all actions are disabled (no successors generated), the trace terminates. If `checkDeadlock` is enabled, this results in a deadlock error [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:693]().

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:660-728]()

---

### Random State Selection

The `randomState()` method [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:537-544]() uses the worker's local `RandomGenerator` to select a state uniformly at random:

```java
public final TLCState randomState(StateVec states) {
    if (states.size() == 1) return states.elementAt(0);
    return states.elementAt(Math.abs(this.localRng.nextInt()) % states.size());
}
```

This ensures each state in a `StateVec` has equal probability of selection, maintaining randomness across the trace generation.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:537-544]()

---

### Action Selection Strategies

The base `SimulationWorker` selects actions uniformly at random [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:637-644]():

```java
protected int getNextActionIndex(final RandomGenerator rng, final Action[] actions, final TLCState state) {
    return Math.abs(rng.nextInt()) % actions.length;
}
```

If the selected action produces no successors, the worker tries alternative actions using a prime-based offset [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:641-644]():

```java
protected int getNextActionAltIndex(final int index, final int p, final Action[] actions, final TLCState curState) {
    return (index + p) % actions.length;
}
```

This ensures all actions are eventually tried if the initial selection is disabled.

**Advanced variants** override this behavior:
- **`RLSimulationWorker`** [tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java:103-148]() uses Q-learning with softmax action selection.
- **`RLActionSimulationWorker`** [tlatools/org.lamport.tlatools/src/tlc2/tool/RLActionSimulationWorker.java:34-61]() applies reinforcement learning at the action level.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:637-644](), [tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java:43-148]()

---

## Error Detection and Checking

### Successor State Validation

The `SimulationWorker.addElement()` method [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:554-622]() validates each successor state before adding it to `nextStates`:

```mermaid
graph TB
    AddElem["addElement(s, a, t)"]
    SetPred["t.setPredecessor(s).setAction(a)"]
    CheckGood["tool.isGoodState(t)?"]
    ThrowUnspec["Throw STATE_NOT_COMPLETELY_SPECIFIED"]
    CheckInv["Check all invariants"]
    InvViol["Throw INVARIANT_VIOLATED"]
    CheckActProp["Check all action properties"]
    ActPropViol["Throw ACTION_PROPERTY_VIOLATED"]
    CheckModel["tool.isInModel(t) &&<br/>tool.isInActions(s, t)?"]
    AddState["nextStates.addElement(t)"]
    Return["Return this"]
    
    AddElem --> SetPred
    SetPred --> CheckGood
    CheckGood -->|No| ThrowUnspec
    CheckGood -->|Yes| CheckInv
    CheckInv -->|Violation| InvViol
    CheckInv -->|OK| CheckActProp
    CheckActProp -->|Violation| ActPropViol
    CheckActProp -->|OK| CheckModel
    CheckModel -->|Yes| AddState
    CheckModel -->|No| Return
    AddState --> Return
```

The validation sequence ensures:
1. **State completeness**: All variables are assigned (`tool.isGoodState()`) [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:563]()
2. **Invariant satisfaction**: All invariants evaluate to true [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:568-580]()
3. **Action property satisfaction**: All action properties (implied actions) evaluate to true [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:582-595]()
4. **Constraint satisfaction**: State and action constraints are satisfied [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:598-600]()

Any violation throws a `SimulationWorkerError` with the appropriate error code and the trace leading to the violating state.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:554-622]()

---

### Error Result Structure

`SimulationWorkerError` [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:124-174]() encapsulates error information:

| Field | Type | Description |
|-------|------|-------------|
| `errorCode` | `int` | EC error code (e.g., `EC.TLC_INVARIANT_VIOLATED_BEHAVIOR`) |
| `parameters` | `String[]` | Additional context (e.g., invariant name) |
| `stateTrace` | `StateVec` | Sequence of states leading to the error |
| `exception` | `Exception` | Optional exception (e.g., `LiveException`) |

The `stateTrace` preserves the full path from an initial state to the error state, including action names via `state.getAction()`. This trace is used by `Simulator.printBehavior()` [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:450-520]() to display counterexamples.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:124-174](), [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:450-520]()

---

### Error Handling and Continuation

The `Simulator.simulate()` method [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:367-435]() processes worker results:

```mermaid
graph TB
    TakeResult["result = workerResultQueue.take()"]
    CheckWorkerID["result.workerId() == -1?"]
    TerminateAll["runningWorkers.clear()<br/>break"]
    IsError["result.isError()?"]
    HandleException["Has exception?"]
    PrintException["Print exception<br/>and stateTrace"]
    PrintTrace["printBehavior(error)"]
    CheckNonCont["isNonContinuableError()?"]
    BreakNonCont["break"]
    CheckContinuation["TLCGlobals.continuation?"]
    BreakCont["break"]
    RemoveWorker["runningWorkers.remove(workerId)"]
    CheckEmpty["runningWorkers.isEmpty()?"]
    BreakEmpty["break"]
    Continue["continue loop"]
    
    TakeResult --> CheckWorkerID
    CheckWorkerID -->|Yes| TerminateAll
    CheckWorkerID -->|No| IsError
    IsError -->|Yes| HandleException
    HandleException -->|Yes| PrintException
    HandleException -->|No| PrintTrace
    PrintException --> CheckNonCont
    PrintTrace --> CheckNonCont
    CheckNonCont -->|Yes| BreakNonCont
    CheckNonCont -->|No| CheckContinuation
    CheckContinuation -->|No| BreakCont
    CheckContinuation -->|Yes| Continue
    IsError -->|No| RemoveWorker
    RemoveWorker --> CheckEmpty
    CheckEmpty -->|Yes| BreakEmpty
    CheckEmpty -->|No| Continue
```

Three error categories determine behavior:
1. **Non-continuable errors** (e.g., `TLC_INVARIANT_EVALUATION_FAILED`): Always terminate [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:211-215]()
2. **Continuable errors with continuation disabled**: Terminate on first error [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:414]()
3. **Continuable errors with continuation enabled**: Print error and continue generating traces [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:411]()

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:367-435](), [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:211-215]()

---

## Statistics and Monitoring

### Statistics Collection

The `SimulationWorkerStatistics` class [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:226-339]() tracks simulation metrics:

```mermaid
graph TB
    subgraph "Shared Statistics (Atomic)"
        NumStates["numOfGenStates<br/>(LongAdder)"]
        NumTraces["numOfGenTraces<br/>(AtomicLong)"]
        WelfordM2["welfordM2AndMean<br/>(AtomicLong)<br/>High 32 bits: M2<br/>Low 32 bits: Mean"]
    end
    
    subgraph "Per-Worker Statistics"
        ActionStats["actionStats[i][j]<br/>(long[][] matrix)<br/>Transitions from action i to j"]
    end
    
    CollectPre["collectPreSuccessor()"]
    CollectPost["collectPostSuccessor()"]
    CollectPreTrace["collectPreTrace()"]
    CollectPostTrace["collectPostTrace()"]
    
    CollectPre --> NumStates
    CollectPost --> ActionStats
    CollectPreTrace --> NumTraces
    CollectPostTrace --> WelfordM2
```

The base statistics are **inexpensive** (constant overhead per state):
- **`numOfGenStates`**: Total states generated across all workers (using `LongAdder` for low contention) [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:237]()
- **`numOfGenTraces`**: Total traces generated [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:238]()
- **`welfordM2AndMean`**: Running mean and variance of trace lengths using Welford's online algorithm [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:289-299]()

The **`ExtendedSimulationWorkerStatistics`** subclass [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:341-431]() adds expensive tracking (enabled via `-Dtlc2.tool.Simulator.extendedStatistics=true`):
- **Distinct states**: HyperLogLog or exact count [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:346]()
- **Distinct values per variable**: HyperLogLog or exact count per variable [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:347]()
- **Action occurrence counts**: Exact count per action [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:350]()

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:226-431]()

---

### Progress Reporting

The `Simulator.ProgressReport` thread [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:600-642]() periodically reports simulation progress:

```mermaid
graph TB
    Start["ProgressReport.run()"]
    Wait["wait(TLCGlobals.progressInterval)"]
    CheckRunning["isRunning?"]
    ReadStats["Read numOfGenStates,<br/>numOfGenTraces,<br/>welfordM2AndMean"]
    CalcStats["Calculate mean and<br/>standard deviation"]
    PrintProgress["MP.printMessage(TLC_PROGRESS_SIMU)"]
    CheckCoverageInterval["Count > coverageInterval?"]
    ReportCoverage["reportCoverage()"]
    WriteActionGraph["writeActionFlowGraph()"]
    CheckPeriodic["periodic != null &&<br/>eval(periodic) == FALSE?"]
    SignalStop["workerResultQueue.add(OK(-1))"]
    
    Start --> Wait
    Wait --> CheckRunning
    CheckRunning -->|No| Exit["Exit"]
    CheckRunning -->|Yes| ReadStats
    ReadStats --> CalcStats
    CalcStats --> PrintProgress
    PrintProgress --> CheckCoverageInterval
    CheckCoverageInterval -->|Yes| ReportCoverage
    CheckCoverageInterval -->|No| WriteActionGraph
    ReportCoverage --> WriteActionGraph
    WriteActionGraph --> CheckPeriodic
    CheckPeriodic -->|Yes| SignalStop
    CheckPeriodic -->|No| Wait
    SignalStop --> Exit
```

Progress reports occur every `TLCGlobals.progressInterval` milliseconds (default: 60 seconds), printing:
- Total states generated
- Total traces generated
- Mean trace length
- Variance and standard deviation of trace lengths

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:600-642]()

---

## Advanced Features

### Action Flow Graph Generation

When invoked with `-traceactions BASIC` or `-traceactions FULL`, the simulator generates GraphViz DOT files visualizing action transition statistics [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:644-803]().

#### BASIC Mode

The BASIC mode [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:728-803]() collapses actions with the same name (but different contexts) into a single node:

```mermaid
graph TB
    GetActions["Get all actions from tool"]
    CreateMapping["Create mapping from<br/>Location -> Distinct ID"]
    AggregateStats["Aggregate actionStats[i][j]<br/>by distinct action IDs"]
    WriteDOT["Write DOT file with<br/>action nodes and<br/>weighted edges"]
    
    GetActions --> CreateMapping
    CreateMapping --> AggregateStats
    AggregateStats --> WriteDOT
```

The edge weights are log-log transformed for readability: `weight = log10(log10(count + 1))` [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:791]().

#### FULL Mode

The FULL mode [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:652-726]() preserves action instances with different contexts, grouping them by context clusters in the DOT file using GraphViz subgraphs [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:673-685]().

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:644-803]()

---

### Reinforcement Learning Variants

Two RL-based simulation workers learn to select actions based on rewards:

#### RLSimulationWorker

`RLSimulationWorker` [tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java:43]() implements Q-learning:

```mermaid
graph TB
    QTable["Q-table: Map&lt;Action, Map&lt;StateHash, Double&gt;&gt;"]
    SelectAction["Select action using<br/>softmax over Q-values"]
    TakeAction["Generate successors"]
    GetReward["Compute reward<br/>getReward(s, a, t)"]
    UpdateQ["Update Q-value:<br/>Q(s,a) = (1-α)Q(s,a) + α(r + γ*maxQ(s'))"]
    
    QTable --> SelectAction
    SelectAction --> TakeAction
    TakeAction --> GetReward
    GetReward --> UpdateQ
    UpdateQ --> QTable
```

Parameters (configurable via system properties):
- **α (ALPHA)**: Learning rate (default: 0.3) [tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java:46]()
- **γ (GAMMA)**: Discount factor (default: 0.7) [tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java:48]()
- **REWARD**: Default reward value (default: -10.0) [tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java:49]()

The action selection uses softmax with exponential weights [tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java:103-148]():

```
weight[i] = exp(Q[action[i]][state])
probability[i] = weight[i] / sum(weights)
```

After each trace, Q-values are updated backwards through the trace [tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java:151-170]().

#### RLActionSimulationWorker

`RLActionSimulationWorker` [tlatools/org.lamport.tlatools/src/tlc2/tool/RLActionSimulationWorker.java:34]() applies RL at the action level rather than state level, hashing by action instead of state fingerprint [tlatools/org.lamport.tlatools/src/tlc2/tool/RLActionSimulationWorker.java:43-46]().

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java:43-170](), [tlatools/org.lamport.tlatools/src/tlc2/tool/RLActionSimulationWorker.java:34-61]()

---

### Liveness Checking in Simulation

Liveness checking is **experimental** in Simulator Mode (enabled via `-Dtlc2.tool.Simulator.experimentalLiveness=true`). Each worker creates an `ILiveCheck` instance [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:114-127]():

```mermaid
graph TB
    CheckFlag["EXPERIMENTAL_LIVENESS_SIMULATION?"]
    CreateLiveCheck["LiveCheck with temp directory"]
    CreateLiveCheck1["LiveCheck1 with shared errorFound"]
    NoOpLiveCheck["NoOpLiveCheck"]
    
    CheckFlag -->|Yes| CreateLiveCheck
    CheckFlag -->|No| CreateLiveCheck1
    CheckFlag -->|checkLiveness=false| NoOpLiveCheck
```

- **`NoOpLiveCheck`**: Default, performs no liveness checking [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:115]()
- **`LiveCheck1`**: Simplified liveness checker for simulation [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:126]()
- **`LiveCheck`**: Full disk-based liveness checker (experimental) [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:124]()

Workers call `liveCheck.addNextState()` after each state transition [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:705-710]().

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:114-127](), [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:705-710]()

---

## TLCGet/TLCSet Integration

### Simulation-Specific TLCGet Operators

`TLCGet` [tlatools/org.lamport.tlatools/src/tlc2/module/TLCGetSet.java:153-180]() provides access to simulation state:

| Operator Call | Returns | Description |
|---------------|---------|-------------|
| `TLCGet("config")` | Record | Configuration: mode, depth, traces, deadlock, seed, aril, worker, sched |
| `TLCGet("stats")` | Record | Statistics: duration, generated, traces, behavior, distinct, distinctvalues, retries, levelmean, levelvariance |
| `TLCGet("diameter")` | Int | Current trace count for this worker |
| `TLCGet("level")` | Int | Current state level in the trace |
| `TLCGet("action")` | Record | Current action being evaluated |

The `"config"` record for simulation mode [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:902-934]() includes:
- `mode`: "simulate" or "generate" (probabilistic mode)
- `depth`: Maximum trace depth (`traceDepth`)
- `traces`: Maximum number of traces (`numWorkers * traceNum`)
- `seed`: Random seed as string
- `aril`: Average run-in length (ARIL) as string
- `sched`: Scheduler type ("random", "rl", or "rlaction")

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/module/TLCGetSet.java:153-180](), [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:902-934]()

---

### Simulation Statistics via TLCGet

The `"stats"` record [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:854-896]() aggregates worker statistics:

```mermaid
graph TB
    GetStats["TLCGet('stats')"]
    
    subgraph "Returned Record Fields"
        Traces["traces: Total traces generated"]
        Duration["duration: Elapsed seconds"]
        Generated["generated: Total states generated"]
        Behavior["behavior: Current behavior stats"]
        Worker["worker: Current worker ID"]
        Distinct["distinct: Distinct states (if enabled)"]
        DistinctVals["distinctvalues: Distinct values per var"]
        Retries["retries: Next-state retries"]
        Actions["actions: Action occurrence counts"]
        LevelMean["levelmean: Mean trace length"]
        LevelVariance["levelvariance: Variance of trace length"]
    end
    
    GetStats --> Traces
    GetStats --> Duration
    GetStats --> Generated
    GetStats --> Behavior
    GetStats --> Worker
    GetStats --> Distinct
    GetStats --> DistinctVals
    GetStats --> Retries
    GetStats --> Actions
    GetStats --> LevelMean
    GetStats --> LevelVariance
```

The `behavior` field [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:304-322]() contains per-trace statistics:
- `actions`: Record mapping action names to occurrence counts in the current trace
- `id`: Global trace count for this trace

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:854-896](), [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java:304-322]()

---

### TLCSet for Simulation Control

`TLCSet("exit", TRUE)` [tlatools/org.lamport.tlatools/src/tlc2/module/TLCGetSet.java:466-475]() gracefully terminates simulation by calling `Simulator.stop()`, which interrupts all workers [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:825-830]().

This allows specifications to programmatically terminate simulation based on conditions, as demonstrated in test specifications [test-model/TLCSetSim.tla:22]().

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/module/TLCGetSet.java:466-475](), [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java:825-830]()

---

# Summary

Simulator Mode in TLC provides a scalable approach to simulate TLA+ specifications by generating random traces to detect errors quickly. This mode is implemented in the `Simulator` class coordinating multiple `SimulationWorker` threads, integrated with liveness checking modules and supports extended statistics and reinforcement learning variants for smart action selection. The mode also supports the TLCGet/TLCSet operators to programmatically observe and control the simulation process.

---

# Page: Debugging Infrastructure

# Debugging Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/lib/lsp/org.eclipse.lsp4j.debug_0.21.1.v20230829-0012.jar](tlatools/org.lamport.tlatools/lib/lsp/org.eclipse.lsp4j.debug_0.21.1.v20230829-0012.jar)
- [tlatools/org.lamport.tlatools/lib/lsp/org.eclipse.lsp4j.jsonrpc.debug_0.21.1.v20230829-0012.jar](tlatools/org.lamport.tlatools/lib/lsp/org.eclipse.lsp4j.jsonrpc.debug_0.21.1.v20230829-0012.jar)
- [tlatools/org.lamport.tlatools/lib/lsp/org.eclipse.lsp4j.jsonrpc_0.21.1.v20230829-0012.jar](tlatools/org.lamport.tlatools/lib/lsp/org.eclipse.lsp4j.jsonrpc_0.21.1.v20230829-0012.jar)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/AbstractDebugger.java](tlatools/org.lamport.tlatools/src/tlc2/debug/AbstractDebugger.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/AttachingDebugger.java](tlatools/org.lamport.tlatools/src/tlc2/debug/AttachingDebugger.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/GotoStateEvent.java](tlatools/org.lamport.tlatools/src/tlc2/debug/GotoStateEvent.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/IDebugTarget.java](tlatools/org.lamport.tlatools/src/tlc2/debug/IDebugTarget.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCActionStackFrame.java](tlatools/org.lamport.tlatools/src/tlc2/debug/TLCActionStackFrame.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCCapabilities.java](tlatools/org.lamport.tlatools/src/tlc2/debug/TLCCapabilities.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCDebugger.java](tlatools/org.lamport.tlatools/src/tlc2/debug/TLCDebugger.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCDebuggerExpression.java](tlatools/org.lamport.tlatools/src/tlc2/debug/TLCDebuggerExpression.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCInitStatesStackFrame.java](tlatools/org.lamport.tlatools/src/tlc2/debug/TLCInitStatesStackFrame.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCNextStatesStackFrame.java](tlatools/org.lamport.tlatools/src/tlc2/debug/TLCNextStatesStackFrame.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCSourceBreakpoint.java](tlatools/org.lamport.tlatools/src/tlc2/debug/TLCSourceBreakpoint.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCStackFrame.java](tlatools/org.lamport.tlatools/src/tlc2/debug/TLCStackFrame.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCStateStackFrame.java](tlatools/org.lamport.tlatools/src/tlc2/debug/TLCStateStackFrame.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCSyntheticStateStackFrame.java](tlatools/org.lamport.tlatools/src/tlc2/debug/TLCSyntheticStateStackFrame.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/DebugTool.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/DebugTool.java)
- [tlatools/org.lamport.tlatools/test-model/EWD998/EWD998Chan.tla](tlatools/org.lamport.tlatools/test-model/EWD998/EWD998Chan.tla)
- [tlatools/org.lamport.tlatools/test-model/debug/Debug03.tla](tlatools/org.lamport.tlatools/test-model/debug/Debug03.tla)
- [tlatools/org.lamport.tlatools/test-model/debug/Debug04.tla](tlatools/org.lamport.tlatools/test-model/debug/Debug04.tla)
- [tlatools/org.lamport.tlatools/test-model/debug/ExpressionBreakpointTest.tla](tlatools/org.lamport.tlatools/test-model/debug/ExpressionBreakpointTest.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/IncrementalSemanticParseTests.java](tlatools/org.lamport.tlatools/test/tla2sany/semantic/IncrementalSemanticParseTests.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/TestLevelChecking.java](tlatools/org.lamport.tlatools/test/tla2sany/semantic/TestLevelChecking.java)
- [tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecDeadlockTest.java](tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecDeadlockTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecLassoTest.java](tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecLassoTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecRuntimeTest.java](tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecRuntimeTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecSafetyBFSTest.java](tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecSafetyBFSTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecSafetySimTest.java](tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecSafetySimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecSafetyTest.java](tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecSafetyTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecTest.java](tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/Debug02Test.java](tlatools/org.lamport.tlatools/test/tlc2/debug/Debug02Test.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/Debug03SimTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/Debug03SimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/Debug03Test.java](tlatools/org.lamport.tlatools/test/tlc2/debug/Debug03Test.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/Debug04SimTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/Debug04SimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/EWD840DebuggerSimTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/EWD840DebuggerSimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/EWD840DebuggerTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/EWD840DebuggerTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/EWD998ChanDebuggerTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/EWD998ChanDebuggerTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/EchoDebuggerTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/EchoDebuggerTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/ExpressionBreakpointTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/ExpressionBreakpointTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/GetScopedIdentifiersTests.java](tlatools/org.lamport.tlatools/test/tlc2/debug/GetScopedIdentifiersTests.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/TLCDebuggerTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/TLCDebuggerTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/TLCDebuggerTestCase.java](tlatools/org.lamport.tlatools/test/tlc2/debug/TLCDebuggerTestCase.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/ModelCheckerTestCase.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/ModelCheckerTestCase.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/TTraceModelCheckerTestCase.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/TTraceModelCheckerTestCase.java)

</details>



## Purpose and Scope

The TLC debugging infrastructure provides an interactive environment to debug TLA+ specifications during model checking or simulation runs. It implements the Debug Adapter Protocol (DAP), allowing integration with common IDEs like VSCode and Eclipse. Users can set breakpoints (including conditional and hit-count-based), step through expression evaluation, examine call stacks, and inspect variables at different abstraction levels.

This page documents the implementation of the TLC debugger backend located primarily in the `tlc2.debug` package, covering the DAP server `TLCDebugger`, the instrumentation layer via `DebugTool`, the stack frame hierarchy, the breakpoint system, stepping and execution control, and integration points with external debuggers.

---

## Architecture Overview

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Debug Client (IDE)"
        VSCode["VSCode / Eclipse<br/>DAP Client"]
        DAPClient["DAP JSON-RPC<br/>over TCP Socket"]
    end
    
    subgraph "TLC Process"
        AttachingDebugger["AttachingDebugger<br/>ServerSocket Listener<br/>Port 4712"]
        TLCDebugger["TLCDebugger<br/>DAP Request Handlers:<br/>Capabilities, Breakpoints"]
        DebugTool["DebugTool<br/>Wraps Tool.evalImpl<br/>Pushes and Pops StackFrames"]
        Tool["Tool<br/>Expression Evaluator"]
        
        subgraph "Stack Frames"
            TLCStackFrame["TLCStackFrame<br/>base frame"]
            TLCStateStackFrame["TLCStateStackFrame<br/>state-level frame"]
            TLCActionStackFrame["TLCActionStackFrame<br/>action-level frame"]
            TLCInitStatesStackFrame["TLCInitStatesStackFrame<br/>initial states selection"]
            TLCNextStatesStackFrame["TLCNextStatesStackFrame<br/>successor states selection"]
        end
        
        subgraph "Breakpoint System"
            TLCSourceBreakpoint["TLCSourceBreakpoint<br/>location + condition + hit count"]
            BreakpointMap["breakpoints<br/>(Map<String,<br/>List<TLCSourceBreakpoint>>)<br/>Module->Breakpoints"]
        end
        
        subgraph "Execution Control"
            haltExecution["haltExecution()<br/>wait/notify Thread Sync"]
            StepEnum["Step Enum<br/>In/Out/Over/Continue/Reset"]
        end
    end
    
    VSCode --> DAPClient
    DAPClient -->|TCP| AttachingDebugger
    AttachingDebugger --> TLCDebugger
    TLCDebugger --> BreakpointMap
    TLCDebugger --> StepEnum
    TLCDebugger --> haltExecution
    
    DebugTool --> Tool
    DebugTool -->|creates| TLCStackFrame
    DebugTool -->|creates| TLCStateStackFrame
    DebugTool -->|creates| TLCActionStackFrame
    DebugTool -->|creates| TLCInitStatesStackFrame
    DebugTool -->|creates| TLCNextStatesStackFrame
    
    TLCStackFrame --> TLCDebugger
    haltExecution -->|consults| BreakpointMap
    haltExecution -->|blocks on| StepEnum
```

**Description:**  
- The debugger is a DAP server implemented by `TLCDebugger` which handles incoming requests from the IDE client over JSON-RPC via the `AttachingDebugger` which listens on a TCP port.  
- `DebugTool` instruments TLC's `Tool.evalImpl` method to create stack frames corresponding to nested evaluation contexts and to invoke `haltExecution` to coordinate debugging pauses.  
- Execution control maintains the current step mode and breakpoint state, using `wait`/`notify` synchronization to pause and resume the TLC evaluation thread.  
- Breakpoints are stored per module in a map to efficiently check if execution should break at a given location.

**Sources:**  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCDebugger.java:103-104]()  
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/DebugTool.java:60-95]()  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/IDebugTarget.java:39-155]()  

---

## Debug Adapter Protocol Integration

### DAP Server Lifecycle and Request Handling

```mermaid
graph LR
    subgraph "DAP Request/Response Lifecycle"
        Initialize["initialize()<br/>Declare Capabilities"]
        ConfigDone["configurationDone()<br/>Ready for Debugging"]
        SetBreakpoints["setBreakpoints()<br/>Register Breakpoints"]
        Launch["Debugger Attaches<br/>(TLC already running)"]
        Stopped["stopped Event<br/>Breakpoint Hit"]
        StackTrace["stackTrace()<br/>Return Stack Frames"]
        Continue["continue_()<br/>Resume Execution"]
        Disconnect["disconnect()<br/>Detach Debugger"]
    end
    
    Initialize --> ConfigDone
    ConfigDone --> SetBreakpoints
    SetBreakpoints --> Launch
    Launch --> Stopped
    Stopped --> StackTrace
    StackTrace --> Continue
    Continue --> Stopped
    Continue --> Disconnect
```

**Description:**  
- The DAP server begins by responding to an `initialize` request declaring its supported capabilities, including conditional breakpoints, step-back, evaluate-for-hovers, and exception breakpoint filters.  
- The IDE configures breakpoints through `setBreakpoints`, which parses and stores breakpoints internally.  
- The debugger monitors TLC execution, suspending and sending `stopped` events when breakpoints or step conditions are met.  
- The IDE inspects stack frames (`stackTrace`), variable scopes (`scopes`, `variables`), and evaluates expressions (`evaluate`) on demand.  
- Stepping commands (`continue_`, `stepIn`, `stepOut`, `next`) update the current step mode, controlling how TLC resumes execution.  
- The debugger process detaches cleanly via `disconnect`.

### Key Capabilities Supported

| Capability                      | Description                                  | Implementation Details                               |
|--------------------------------|----------------------------------------------|-----------------------------------------------------|
| `supportsConditionalBreakpoints` | Breakpoints can be conditional on TLA+ expressions | Conditions parsed into `OpDefNode` in `TLCSourceBreakpoint` via `TLCDebuggerExpression.process()`  |
| `supportsHitConditionalBreakpoints`| Supports hit count based breakpoints          | Hits are counted and matched before halting in `haltExecution()` |
| `supportsStepBack`             | Allow stepping backwards (rewinding evaluation) | Implemented via `ResetEvalException` to unwind and re-evaluate frames |
| `supportsEvaluateForHovers`   | Evaluate expressions on hover or watch           | `TLCStackFrame.evaluate()` called from evaluate requests |
| `supportsTerminateRequest`    | Can terminate execution on request               | Calls `TLCGlobals.mainChecker.stop()`               |
| `supportsExceptionBreakpointsFilter` | Support breakpoint filters for exceptions, invariants, unsatisfied formulae | Breakpoint filters implemented and checked in `TLCDebugger` |

**Sources:**  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCDebugger.java:142-247]()  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCDebugger.java:419-504]()  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCDebugger.java:253-290]()  

---

## Stack Frame System

### Frame Hierarchy and Roles

```mermaid
graph TB
    TLCStackFrame["TLCStackFrame<br/>node: SemanticNode<br/>context: Context<br/>tool: Tool<br/>value: Value"]
    
    TLCStateStackFrame["TLCStateStackFrame<br/>state: TLCState<br/>Scope: State + Trace"]
    
    TLCActionStackFrame["TLCActionStackFrame<br/>predecessor: TLCState<br/>successor: TLCState<br/>action: Action<br/>Scope: Action"]
    
    TLCInitStatesStackFrame["TLCInitStatesStackFrame<br/>functor: IStateFunctor<br/>Scope: Initial States"]
    
    TLCNextStatesStackFrame["TLCNextStatesStackFrame<br/>functor: INextStateFunctor<br/>state: TLCState<br/>action: Action<br/>Scope: Successors"]
    
    TLCSyntheticStateStackFrame["TLCSyntheticStateStackFrame<br/>Display-Only<br/>Wraps TLCStateInfo,<br/>successor"]
    
    TLCStackFrame -->|extends| TLCStateStackFrame
    TLCStateStackFrame -->|extends| TLCActionStackFrame
    TLCStackFrame -->|extends| TLCInitStatesStackFrame
    TLCStateStackFrame -->|extends| TLCNextStatesStackFrame
    TLCStackFrame -->|extends| TLCSyntheticStateStackFrame
```

**Description:**  
- `TLCStackFrame` is the base class representing a generic evaluation frame for a TLA+ expression, holding the `SemanticNode` and evaluation context.  
- `TLCStateStackFrame` adds the concept of a TLC state; it represents evaluation at the state level (e.g., invariants, state constraints).  
- `TLCActionStackFrame` further models action-level evaluation, incorporating predecessor and successor states along with the action being evaluated.  
- `TLCInitStatesStackFrame` and `TLCNextStatesStackFrame` represent interactive collections of initial states and next-state transitions, respectively, allowing the debugger to select among multiple possible states.  
- `TLCSyntheticStateStackFrame` is a display-only frame that shows pre-computed state information (like trace states) without further evaluation.

### Creation of StackFrames in DebugTool

| Evaluation Level       | Method in DebugTool       | Created StackFrame Type         | Key Fields                      |
|-----------------------|--------------------------|--------------------------------|--------------------------------|
| Constant-level         | `constLevelEval()`       | `TLCStackFrame`                | `node`, `context`              |
| State-level           | `stateLevelEval()`        | `TLCStateStackFrame`            | `node`, `context`, `state`     |
| Action-level          | `actionLevelEval()`       | `TLCActionStackFrame`           | `node`, `context`, `predecessor`, `action`, `successor`      |
| Initial states selection| `pushInitStatesFrame()`  | `TLCInitStatesStackFrame`       | `functor`                      |
| Next states selection  | `pushNextStatesFrame()`   | `TLCNextStatesStackFrame`       | `functor`, `state`, `action`   |

### Variable Scopes

```mermaid
graph LR
    subgraph "TLCStackFrame Scopes"
        ContextScope["Context<br/>LET bindings, parameters"]
        ConstantsScope["Constants<br/>Spec constant definitions"]
        StackScope["Stack<br/>Intermediate expression values"]
    end
    
    subgraph "TLCStateStackFrame Scopes"
        StateScope["State<br/>Current state variables"]
        TraceScope["Trace<br/>Execution trace states"]
    end
    
    subgraph "TLCActionStackFrame Scopes"
        ActionScope["Action<br/>Predecessor and successor variables"]
    end
    
    subgraph "TLCNextStatesStackFrame Scopes"
        SuccessorsScope["Successors<br/>All generated successor states"]
    end
    
    subgraph "TLCInitStatesStackFrame Scopes"
        InitialsScope["Initials<br/>All initial states"]
    end
```

**Description:** Each frame exposes scopes which the IDE can browse to inspect variables. The `getScopes()` method returns an array of scopes, each linked to a set of variables accessible using a `variablesReference` ID. Expanding variables is lazy and recursive via these variable references.

**Sources:**  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCStackFrame.java:87-114]()  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCStateStackFrame.java:64-127]()  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCActionStackFrame.java:46-73]()  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCInitStatesStackFrame.java:49-80]()  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCNextStatesStackFrame.java:54-89]()  
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/DebugTool.java:291-346]()  

---

## DebugTool Instrumentation

### Wrapping Tool.evalImpl for Debugging

```mermaid
flowchart TB
    Entry["DebugTool.evalImpl(expr, c, s0, s1, control, cm)"]
    CheckMode{"mode == Debugger?"}
    FastPath["fastTool.evalImpl() - no debug frames"]
    
    CheckLevel{"EvalMode?"}
    ConstLevel["constLevelEval() -> TLCStackFrame"]
    StateLevel["stateLevelEval() -> TLCStateStackFrame"]
    ActionLevel["actionLevelEval() -> TLCActionStackFrame"]
    
    Exit["return Value"]
    
    tryCatch["try/catch for EvalException, TLCRuntimeException"]
    PushFrame["target.pushFrame(tool, expr, c, ...)"]
    SuperEval["super.evalImpl()"]
    PopFrame["target.popFrame(tool, expr, c, v, ...)"]
    
    PushExceptionFrame["target.pushExceptionFrame(...)"]
    PopExceptionFrame["target.popExceptionFrame(...)"]
    
    Entry --> CheckMode
    CheckMode -->|yes| FastPath --> Exit
    CheckMode -->|no| CheckLevel
    CheckLevel -->|Const| ConstLevel
    CheckLevel -->|State| StateLevel
    CheckLevel -->|Action| ActionLevel
    
    ConstLevel --> PushFrame --> SuperEval --> PopFrame --> Exit
    StateLevel --> PushFrame --> SuperEval --> PopFrame --> Exit
    ActionLevel --> PushFrame --> SuperEval --> PopFrame --> Exit
    
    PushFrame --> tryCatch
    SuperEval --> tryCatch
    tryCatch -->|exception| PushExceptionFrame --> PopExceptionFrame --> Exit
```

**Description:** `DebugTool` extends `Tool` and overrides `evalImpl` to add debugging. It distinguishes the evaluation mode:
- `Const` for constants and assumptions
- `State` for state-level expressions
- `Action` for action-level expressions
- `Debugger` mode disables debugging to avoid recursion when the debugger evaluates expressions itself.

Each evaluation creates the appropriate stack frame via `pushFrame`, delegates to `super.evalImpl`, and finally calls `popFrame` with the evaluation result. Exceptions during evaluation are caught and wrapped into exception frames using `pushExceptionFrame` and `popExceptionFrame`.

### Evaluation Mode Determination

```mermaid
flowchart TB
    EvalCall["eval(expr, c, s0, s1, control, cm)"]
    CheckPrimed{"EvalControl.isPrimed()?"}
    CheckEnabled{"EvalControl.isEnabled()?"}
    CheckInit{"EvalControl.isInit()?"}
    CheckConst{"EvalControl.isConst()?"}
    CheckS1Assigned{"s1 != null && !s1.noneAssigned()?"}
    
    SetConst["mode = Const"]
    SetState["mode = State"]
    SetAction["mode = Action"]
    
    EvalCall --> CheckPrimed
    CheckPrimed -->|yes| FastToolPath["fastTool.evalImpl without debug"]
    CheckPrimed -->|no| CheckEnabled
    CheckEnabled -->|yes| FastToolPath
    CheckEnabled -->|no| CheckInit
    CheckInit -->|yes| SetState
    CheckInit -->|no| CheckConst
    CheckConst -->|yes| SetConst
    CheckConst -->|no| CheckS1Assigned
    CheckS1Assigned -->|yes| SetAction
    CheckS1Assigned -->|no| SetState
```

**Description:**  
This logic infers the evaluation mode from `EvalControl` flags and the presence/assignments in `s1`. Primed or enabled expressions delegate to the fast path with no instrumentation. `Init` sets state evaluation. `Const` sets constant evaluation. Otherwise, if `s1` has assigned values, uses action mode; else state mode.

**Sources:**  
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/DebugTool.java:75-89]()  
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/DebugTool.java:159-196]()  
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/DebugTool.java:198-231]()  
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/DebugTool.java:291-346]()  

---

## Breakpoint System

### TLCSourceBreakpoint Representation and Matching

```mermaid
graph TB
    subgraph "TLCSourceBreakpoint Fields"
        Module["module: String"]
        SourceBreakpoint["sbp: SourceBreakpoint<br/>line, column, condition, hitCondition"]
        ModuleNode["moduleNode: ModuleNode"]
        Condition["condition: OpDefNode<br/>(parsed TLA+ expression)"]
        ConditionException["conditionException: Exception on parse"]
    end
    
    subgraph "Breakpoint Matching Logic"
        matchesLocation["matchesLocation(Location):<br/>checks if location matches"]
        matchesExpression["matchesExpression(tool, s0, s1, ctxt, fire):<br/>evaluates condition expression"]
        matches["matches(Location, tool, s0, s1, ctxt, fire):<br/>combines location and condition"]
    end
    
    subgraph "TLCDebugger Breakpoint Storage"
        BreakpointsMap["Map<String,<br/>List<TLCSourceBreakpoint>> breakpoints"]
        SetBreakpoints["setBreakpoints(SetBreakpointsArguments):<br/>parse condition, verify location"]
    end
    
    SetBreakpoints -->|creates| TLCSourceBreakpoint
    TLCSourceBreakpoint --> Module
    TLCSourceBreakpoint --> SourceBreakpoint
    TLCSourceBreakpoint --> ModuleNode
    TLCSourceBreakpoint --> Condition
    
    TLCSourceBreakpoint -->|stored in| BreakpointsMap
    
    matchesLocation -->|uses| Module
    matchesLocation -->|uses| SourceBreakpoint
    
    matchesExpression -->|evaluates with| Tool
    matchesExpression -->|uses| s0, s1, ctxt
```

**Description:**  
- Breakpoints are created upon the `setBreakpoints` command and stored in a map keyed by module name. Each breakpoint embeds the source location, an optional parsed TLA+ condition, and a hit count.  
- `matchesLocation()` checks if given code location matches the breakpoint's source location.  
- `matchesExpression()` evaluates the breakpoint condition (if any) against the current evaluation context (`s0`, `s1`, and `ctxt`).  
- Both must succeed for the breakpoint to trigger.

### Breakpoint Types and Filters

| Type                | Filter ID                        | Description                      | Implementation Location                     |
|---------------------|---------------------------------|----------------------------------|---------------------------------------------|
| Source breakpoint   | N/A                             | Simple line/column breakpoint    | [TLCDebugger.java:419-504]()                 |
| Conditional breakpoint | N/A                           | Source + condition expression    | Condition evaluation in `TLCSourceBreakpoint` |
| Hit count breakpoint | N/A                            | Trigger after N hits             | Counting logic in `TLCDebugger.haltExecution()` and `TLCSourceBreakpoint` |
| Exception breakpoint | `ExceptionBreakpointsFilter`   | Break on exceptions              | [TLCDebugger.java:253-258]()                 |
| Invariant breakpoint | `InvariantBreakpointsFilter`   | Break on invariant violations    | [TLCDebugger.java:285-290]()                 |
| Specification breakpoint | `SpecBreakpointsFilter`     | Break after Init or Next          | [TLCDebugger.java:269-276]()                 |
| Unsatisfied breakpoint | `UnsatisfiedBreakpointsFilter` | Break on unsatisfied Next state | [TLCDebugger.java:260-267]()                 |

**Sources:**  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCDebugger.java:419-504]()  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCDebugger.java:250-312]()  

---

## Stepping and Execution Control

### haltExecution() and Thread Synchronization

```mermaid
graph TB
    subgraph "TLC Worker Thread"
        PushFrame["pushFrame(tool, expr, c, ...)"]
        HaltExecution["haltExecution(frame, depth)"]
        CheckBreakpoint["If breakpoint matches current location"]
        CheckStep["Check current step mode and frame relation"]
        Wait["this.wait(); // block TLC thread"]
        PopFrame["popFrame(tool, expr, c, v, ...)"]
    end
    
    subgraph "Debugger Control Thread"
        DAPRequests["DAP Requests (continue, stepIn, etc)"]
        SetStep["Set Step enum (Continue, In, Out, Over, Reset)"]
        Notify["this.notify(); // wake TLC thread"]
    end
    
    subgraph "Halt Conditions"
        BreakpointHit["Breakpoint hit (pause)"]
        StepIn["step == In (pause on every frame)"]
        StepOut["step == Out (pause when returning to parent frame)"]
        StepOver["step == Over (pause after current frame's siblings)"]
        StepContinue["step == Continue (don't pause except breakpoint)"]
    end
    
    PushFrame --> HaltExecution
    HaltExecution --> CheckBreakpoint
    CheckBreakpoint -->|true| BreakpointHit
    CheckBreakpoint -->|false| CheckStep
    
    CheckStep --> StepIn
    CheckStep --> StepOut
    CheckStep --> StepOver
    CheckStep --> StepContinue
    
    BreakpointHit --> SendStoppedEvent["Send stopped event to DAP client"]
    StepIn --> SendStoppedEvent
    StepOut --> SendStoppedEvent
    StepOver --> SendStoppedEvent
    
    SendStoppedEvent --> Wait
    DAPRequests --> SetStep
    SetStep --> Notify
    Notify --> Wait
    Wait --> PopFrame
```

**Description:**  
- After every `pushFrame`, `haltExecution` checks if TLC should pause either due to hitting a breakpoint or satisfying the current stepping mode.  
- If halt conditions apply, a `stopped` event is sent to the connected debugger client, and TLC's evaluation thread blocks on `wait()`.  
- The debugger control thread reacts to DAP requests by setting the step mode and calling `notify()` to resume TLC's thread execution.  
- Step modes control how fine-grained stepping behaves: stepping in evaluates every sub-expression; stepping out returns to the parent frame; stepping over executes the current expression and halts after; continue runs freely except when breakpoints hit.

### Step Back Implementation: ResetEvalException

```mermaid
flowchart TB
    StepBack["User clicks Step Back"]
    ThrowReset["Set step = Reset or Reset_Start<br/>Throw ResetEvalException(target frame)"]
    CatchInEval["Catch in DebugTool.evalImpl"]
    CheckTarget["exception.isTarget(expr)?"]
    Rethrow["Re-throw"]
    Reevaluate["Re-call evalImpl(expr, ...)"]
    
    StepBack --> ThrowReset
    ThrowReset --> CatchInEval
    CatchInEval --> CheckTarget
    CheckTarget -->|No| Rethrow
    CheckTarget -->|Yes| Reevaluate
    Rethrow --> CatchInEval
```

**Description:**  
- Step backward is implemented by throwing a `ResetEvalException` that unwinds the call stack until the target frame is found.  
- Each frame's `evalImpl` catches the exception and verifies whether its expression is the target.  
- If it is, the expression is re-evaluated, realizing the step back. If not, the exception propagates upwards.

**Sources:**  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCDebugger.java:1023-1177]()  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/IDebugTarget.java:64-81]()  
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/DebugTool.java:190-195]()  

---

## Interactive State Selection

### TLCInitStatesStackFrame and TLCNextStatesStackFrame Mechanisms

```mermaid
graph TB
    subgraph "TLCInitStatesStackFrame"
        InitFunctor["IStateFunctor functor<br/>collects initial states"]
        InitStates["functor.getStates().toSet()"]
        InitialScope["Scope: Initial states"]
        StepIn["stepIn(): select min Hamming distance state"]
        StepOver["stepOver(): select max Hamming distance state"]
    end
    
    subgraph "TLCNextStatesStackFrame"
        NextFunctor["INextStateFunctor functor<br/>collects next successor states"]
        NextStates["functor.getStates().toSet()"]
        SuccessorsScope["Scope: Successors"]
        StepInNS["stepIn(): select min Hamming distance state"]
        StepOverNS["stepOver(): select max Hamming distance state"]
    end
    
    InitFunctor --> InitStates
    InitStates --> InitialScope
    
    NextFunctor --> NextStates
    NextStates --> SuccessorsScope
```

**Description:**  
- The `IStateFunctor` collects all possible initial states when evaluating `Init`. These are wrapped in a `TLCInitStatesStackFrame` exposing an interactive scope letting the user pick which initial state to continue with.  
- Similarly, `INextStateFunctor` collects successor states of the current state during `Next` evaluation, represented by `TLCNextStatesStackFrame`.  
- Users can step in or over these frames to choose the "nearest" or farthest successor state for continuation, helping interactive exploration.

**Sources:**  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCInitStatesStackFrame.java:49-80]()  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCNextStatesStackFrame.java:54-89]()  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCNextStatesStackFrame.java:227-267]()  

---

## Variable Inspection and Expression Evaluation

### Variable Scopes and Lazy Expansion

```mermaid
graph TB
    subgraph "Scope Types"
        ContextScope["Context Scope<br/>LET bindings, parameters (ctxtId)"]
        ConstantsScope["Constants Scope<br/>Constant definitions (ctxtId + 1)"]
        StackScope["Stack Scope<br/>Intermediate expression variables (ctxtId + 3)"]
        StateScope["State Scope<br/>Current TLCState variables (stateId)"]
        TraceScope["Trace Scope<br/>Execution trace states (stateId + 1)"]
        ActionScope["Action Scope<br/>Predecessor + Successor state vars (stateId)"]
    end
    
    subgraph "Variable references"
        VariableRef["variablesReference: int<br/>unique identifier per scope"]
        GetVariables["getVariables(variablesReference)"]
    end
    
    ContextScope --> VariableRef
    ConstantsScope --> VariableRef
    StackScope --> VariableRef
    StateScope --> VariableRef
    TraceScope --> VariableRef
    ActionScope --> VariableRef
    
    VariableRef --> GetVariables
```

**Description:**  
- Each scope has a unique integer `variablesReference` ID that the debug client uses to request variables in that scope.  
- Variables include TLC values, constants, evaluation results, or nested values that are themselves expandable (records, tuples, sets).  
- To support lazy expansion for collections or nested structures, variables are stored in maps with integer IDs that the debugger can resolve when requested.  
- `TLCStackFrame` and subclasses manage these variable hierarchies and provide values on demand.

### Expression Evaluation on Demand

- The `evaluate` request enables users to query arbitrary TLA+ expressions in the current frame context.  
- Evaluation is performed using the `TLCStackFrame.evaluate(String expr)` method, which parses and evaluates the expression with the current `context` and `state` as environment.  
- Errors are reported back with detailed messages including location and type.

**Sources:**  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCStackFrame.java:261-351]()  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCStackFrame.java:569-594]()  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCStateStackFrame.java:220-302]()  

---

## Testing Infrastructure

### TLCDebuggerTestCase Pattern

```mermaid
graph TB
    subgraph "Test Framework"
        TLCDebuggerTestCase["TLCDebuggerTestCase<br/>extends ModelCheckerTestCase"]
        TestTLCDebugger["TestTLCDebugger<br/>implements IDebugProtocolClient"]
        Phaser["Phaser<br/>Syncs main and test threads"]
    end
    
    subgraph "Test Lifecycle"
        Setup["setUp()<br/>Launch TLC in single thread<br/>Register debugger instance"]
        WaitInitialBreakpoint["Wait for initial pause"]
        TestExecution["Run test steps:<br/>Set breakpoints, step, assert frames"]
    end
    
    subgraph "Verification Methods"
        assertTLCFrame["assertTLCFrame()<br/>Verify frame source and location"]
        assertTLCStateFrame["assertTLCStateFrame()"]
        assertTLCActionFrame["assertTLCActionFrame()"]
    end
    
    TLCDebuggerTestCase --> TestTLCDebugger
    TLCDebuggerTestCase --> Phaser
    Setup --> WaitInitialBreakpoint
    WaitInitialBreakpoint --> TestExecution
```

**Description:**  
- Unit tests run TLC in a separate thread controlled via the debugger instrumenting the evaluation.  
- The `TestTLCDebugger` class implements the DAP protocol client for testing purposes, enabling simulation of stepping and breakpoint setting.  
- Synchronization between test thread and TLC thread is done via `Phaser` and blocking waits.  
- Tests verify the correctness of stack frames, breakpoint triggering, and variable inspection.

**Sources:**  
- [tlatools/org.lamport.tlatools/test/tlc2/debug/TLCDebuggerTestCase.java:87-146]()  
- [tlatools/org.lamport.tlatools/test/tlc2/debug/EWD840DebuggerTest.java:41-175]()  
- [tlatools/org.lamport.tlatools/test/tlc2/debug/EWD998ChanDebuggerTest.java:63-291]()  

---

## Summary

The TLC Debugging Infrastructure consists of:

- **TLCDebugger:** A DAP server implemented to handle debugger requests, manage breakpoints, stepping, and variable inspection.  
- **DebugTool:** An instrumentation layer wrapping the TLC expression evaluator (`Tool.evalImpl`) inserting stack frames and providing hooks for halting execution.  
- **Stack Frames:** Structured into a hierarchy representing evaluation scopes (constants, states, actions, initial/successor states) enabling rich inspection.  
- **Breakpoint System:** Supporting location-based, conditional, and hit-count breakpoints with runtime evaluation of conditions.  
- **Stepping Control:** Using `haltExecution` with thread synchronization and a sophisticated `Step` enum controlling execution pause semantics. Step-back is realized by a custom exception mechanism.  
- **Variable Inspection:** Exposing scopes and lazy nested expansion of TLC values, supporting evaluation requests at runtime.  
- **Testing:** Comprehensive test cases based on a custom DAP client and multi-thread synchronization ensure debugger correctness and reliability.

Together, these components provide an advanced debugging experience for TLA+ spec authors, integrated with standard IDEs through the Debug Adapter Protocol.

**Sources:**  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCDebugger.java]()  
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/DebugTool.java]()  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCStackFrame.java]()  
- [tlatools/org.lamport.tlatools/src/tlc2/debug/IDebugTarget.java]()

---

# Page: Value System and State Representation

# Value System and State Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/src/tlc2/debug/DebugTLCVariable.java](tlatools/org.lamport.tlatools/src/tlc2/debug/DebugTLCVariable.java)
- [tlatools/org.lamport.tlatools/src/tlc2/module/Integers.java](tlatools/org.lamport.tlatools/src/tlc2/module/Integers.java)
- [tlatools/org.lamport.tlatools/src/tlc2/module/Naturals.java](tlatools/org.lamport.tlatools/src/tlc2/module/Naturals.java)
- [tlatools/org.lamport.tlatools/src/tlc2/module/Sequences.java](tlatools/org.lamport.tlatools/src/tlc2/module/Sequences.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/TLCState.java](tlatools/org.lamport.tlatools/src/tlc2/tool/TLCState.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/TLCStateFun.java](tlatools/org.lamport.tlatools/src/tlc2/tool/TLCStateFun.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/TLCStateMut.java](tlatools/org.lamport.tlatools/src/tlc2/tool/TLCStateMut.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/TLCStateMutExt.java](tlatools/org.lamport.tlatools/src/tlc2/tool/TLCStateMutExt.java)
- [tlatools/org.lamport.tlatools/src/tlc2/util/SetOfStates.java](tlatools/org.lamport.tlatools/src/tlc2/util/SetOfStates.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/ValueInputStream.java](tlatools/org.lamport.tlatools/src/tlc2/value/ValueInputStream.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/ValueOutputStream.java](tlatools/org.lamport.tlatools/src/tlc2/value/ValueOutputStream.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/BoolValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/BoolValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/FcnLambdaValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/FcnLambdaValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/FcnRcdValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/FcnRcdValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/IntValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/IntValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/KSubsetValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/KSubsetValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/ModelValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/ModelValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/RecordValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/RecordValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/SetEnumValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/SetEnumValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/StringValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/StringValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/SubsetValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/SubsetValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/TLCVariable.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/TLCVariable.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/TupleValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/TupleValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/UserObj.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/UserObj.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/UserValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/UserValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/Value.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/Value.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/ValueExcept.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/ValueExcept.java)
- [tlatools/org.lamport.tlatools/src/util/UniqueString.java](tlatools/org.lamport.tlatools/src/util/UniqueString.java)
- [tlatools/org.lamport.tlatools/test-model/Echo/Echo.tla](tlatools/org.lamport.tlatools/test-model/Echo/Echo.tla)
- [tlatools/org.lamport.tlatools/test-model/Echo/MCEcho.cfg](tlatools/org.lamport.tlatools/test-model/Echo/MCEcho.cfg)
- [tlatools/org.lamport.tlatools/test-model/Echo/MCEcho.tla](tlatools/org.lamport.tlatools/test-model/Echo/MCEcho.tla)
- [tlatools/org.lamport.tlatools/test-model/Echo/Relation.tla](tlatools/org.lamport.tlatools/test-model/Echo/Relation.tla)
- [tlatools/org.lamport.tlatools/test-model/Github1145.cfg](tlatools/org.lamport.tlatools/test-model/Github1145.cfg)
- [tlatools/org.lamport.tlatools/test-model/Github1145.tla](tlatools/org.lamport.tlatools/test-model/Github1145.tla)
- [tlatools/org.lamport.tlatools/test-model/Github1145b.cfg](tlatools/org.lamport.tlatools/test-model/Github1145b.cfg)
- [tlatools/org.lamport.tlatools/test-model/Github1145b.tla](tlatools/org.lamport.tlatools/test-model/Github1145b.tla)
- [tlatools/org.lamport.tlatools/test-model/Github1302.tla](tlatools/org.lamport.tlatools/test-model/Github1302.tla)
- [tlatools/org.lamport.tlatools/test-model/Github696b.cfg](tlatools/org.lamport.tlatools/test-model/Github696b.cfg)
- [tlatools/org.lamport.tlatools/test-model/Github696b.tla](tlatools/org.lamport.tlatools/test-model/Github696b.tla)
- [tlatools/org.lamport.tlatools/test-model/IncompatibleTypesLive.tla](tlatools/org.lamport.tlatools/test-model/IncompatibleTypesLive.tla)
- [tlatools/org.lamport.tlatools/test-model/StringDeserialize.cfg](tlatools/org.lamport.tlatools/test-model/StringDeserialize.cfg)
- [tlatools/org.lamport.tlatools/test-model/StringDeserialize.tla](tlatools/org.lamport.tlatools/test-model/StringDeserialize.tla)
- [tlatools/org.lamport.tlatools/test-model/StringDeserialize.vos](tlatools/org.lamport.tlatools/test-model/StringDeserialize.vos)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/DebugTLCVariableTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/DebugTLCVariableTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/module/SequencesTest.java](tlatools/org.lamport.tlatools/test/tlc2/module/SequencesTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/BugzillaBug279Test.java](tlatools/org.lamport.tlatools/test/tlc2/tool/BugzillaBug279Test.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/FingerprintExceptionInitTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/FingerprintExceptionInitTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/FingerprintExceptionNextTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/FingerprintExceptionNextTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/Github1145Test.java](tlatools/org.lamport.tlatools/test/tlc2/tool/Github1145Test.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/Github1145bTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/Github1145bTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/Github1302Test.java](tlatools/org.lamport.tlatools/test/tlc2/tool/Github1302Test.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/coverage/Github377CoverageTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/coverage/Github377CoverageTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/IncompatibleTypesLiveTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/IncompatibleTypesLiveTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/queue/DummyTLCState.java](tlatools/org.lamport.tlatools/test/tlc2/tool/queue/DummyTLCState.java)
- [tlatools/org.lamport.tlatools/test/tlc2/value/StringDeserializeTLCTest.java](tlatools/org.lamport.tlatools/test/tlc2/value/StringDeserializeTLCTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/value/impl/FcnLambdaValueTest.java](tlatools/org.lamport.tlatools/test/tlc2/value/impl/FcnLambdaValueTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/value/impl/KSubsetValueTest.java](tlatools/org.lamport.tlatools/test/tlc2/value/impl/KSubsetValueTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/value/impl/RecordValueTest.java](tlatools/org.lamport.tlatools/test/tlc2/value/impl/RecordValueTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/value/impl/SubsetValueTest.java](tlatools/org.lamport.tlatools/test/tlc2/value/impl/SubsetValueTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/value/impl/TupleValueTest.java](tlatools/org.lamport.tlatools/test/tlc2/value/impl/TupleValueTest.java)

</details>



## Purpose and Scope

This document explains the TLA+ Tools repository's value system and how states are represented internally during TLC model checking. It details the hierarchy and implementation of the core `Value` types used to model TLA+ constructs such as records, functions, tuples, and sets. Furthermore, it presents how a `TLCState` captures the snapshot of a TLA+ state, the process of normalization for value canonicalization, fingerprinting for unique state identification, and the serialization mechanisms employed by TLC via `ValueOutputStream` and `ValueInputStream`.

## Value Type Hierarchy

TLC represents all TLA+ values through the abstract class `Value` and its concrete subclasses, each representing a kind of TLA+ data structure. The core types relevant to state representation include:

- `RecordValue`: Models TLA+ records as field name–value pairs.
- `FcnRcdValue`: Models finite functions or partial functions implemented as domain–value pairs.
- `TupleValue`: Represents tuples as ordered lists of values.
- `SetEnumValue`: Represents explicit enumerations of set elements.
- `IntValue`: Represents integer constants.
- `StringValue`: Represents string constants.

These types implement various interfaces like `FunctionValue` (for function-like application semantics) and `Enumerable` (for types that can enumerate elements), facilitating polymorphic manipulation.

### Mapping of Conceptual TLA+ Constructs to Code Entities

```mermaid
graph TB
    Value["Value (abstract)<br/>tlc2.value.impl.Value"]
    
    RecordValue["RecordValue<br/>names: UniqueString[]<br/>values: Value[]"]
    FcnRcdValue["FcnRcdValue<br/>domain: Value[]<br/>values: Value[]<br/>intv: IntervalValue"]
    TupleValue["TupleValue<br/>elems: Value[]"]
    SetEnumValue["SetEnumValue<br/>elems: ValueVec"]
    IntValue["IntValue<br/>val: int"]
    StringValue["StringValue<br/>val: UniqueString"]
    BoolValue["BoolValue<br/>val: boolean"]
    IntervalValue["IntervalValue<br/>low: int<br/>high: int"]
    ModelValue["ModelValue<br/>Uninterpreted constants"]
    UndefValue["UndefValue<br/>Undefined values"]
    LazyValue["LazyValue<br/>Unexpanded expressions"]
    
    Value --> RecordValue
    Value --> FcnRcdValue
    Value --> TupleValue
    Value --> SetEnumValue
    Value --> IntValue
    Value --> StringValue
    Value --> BoolValue
    Value --> IntervalValue
    Value --> ModelValue
    Value --> UndefValue
    Value --> LazyValue
    
    FunctionValue["FunctionValue (interface)<br/>apply(), select()"]
    Enumerable["Enumerable (interface)<br/>elements(), size()"]

    RecordValue -.implements.-> FunctionValue
    FcnRcdValue -.implements.-> FunctionValue
    TupleValue -.implements.-> FunctionValue
    SetEnumValue -.implements.-> Enumerable
    SubsetValue -.-> Enumerable
```

This mapping highlights the close alignment between TLA+ value constructs and their Java implementations in the `tlc2.value.impl` package.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/value/impl/RecordValue.java:43-56](), [tlatools/org.lamport.tlatools/src/tlc2/value/impl/FcnRcdValue.java:32-47](), [tlatools/org.lamport.tlatools/src/tlc2/value/impl/TupleValue.java:30-35](), [tlatools/org.lamport.tlatools/src/tlc2/value/impl/SetEnumValue.java:28-32](), [tlatools/org.lamport.tlatools/src/tlc2/value/impl/LazyValue.java:72-105]()

---

## Core Value Types

| Type       | Java Class     | TLA+ Construct                  | Key Fields                                                             |
|------------|----------------|--------------------------------|------------------------------------------------------------------------|
| Record     | `RecordValue`  | `[f1 |-> v1, ..., fn |-> vn]`  | `names: UniqueString[]`, `values: Value[]`  [RecordValue.java:55-56]() |
| Function   | `FcnRcdValue`  | `(d1 :> e1 @@ ... @@ dn :> en)` | `domain: Value[]`, `values: Value[]`, `intv: IntervalValue`            |
| Tuple      | `TupleValue`   | `<<v1, v2, ..., vn>>`           | `elems: Value[]` [TupleValue.java:31-31]()                            |
| Set        | `SetEnumValue` | `{v1, ..., vN}`                 | `elems: ValueVec` [SetEnumValue.java:30-30]()                         |
| Integer    | `IntValue`     | `42`                           | `val: int`                                                            |
| String     | `StringValue`  | `"str"`                        | `val: UniqueString`                                                   |

### Special Constructors in RecordValue

`RecordValue` includes multiple specialized constructors used internally to create records representing semantic entities like locations, operators, and actions:

- **Locations**: Constructs a record with fields `beginLine`, `beginColumn`, `endLine`, `endColumn`, and `module` to describe source code location [RecordValue.java:102-122]().
- **Operator Definitions**: Wraps an operator's name and location into a record [RecordValue.java:124-135]().
- **Actions**: Generates records containing action names, locations, contexts, and parameters [RecordValue.java:166-190]().
  
These constructors facilitate rich metadata representation of TLA+ model elements within the value system.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/value/impl/RecordValue.java:55-56](), [tlatools/org.lamport.tlatools/src/tlc2/value/impl/RecordValue.java:102-122](), [tlatools/org.lamport.tlatools/src/tlc2/value/impl/RecordValue.java:124-190]()

---

## State Representation

TLC models a TLA+ state as an immutable or mutable mapping from variable names to values. This abstraction is encapsulated in the `TLCState` class hierarchy.

### TLCState Class Hierarchy

```mermaid
graph TB
    TLCState["TLCState (abstract)<br/>tlc2.tool.TLCState"]
    TLCStateMut["TLCStateMut<br/>Mutable, optimized for performance<br/>values: IValue[]"]
    TLCStateMutExt["TLCStateMutExt<br/>Extension with callable, predecessor, action"]

    TLCState --> TLCStateMut
    TLCState --> TLCStateMutExt
    
    TLCStateMut -->|"variables[]"<br/>vars: OpDeclNode[]"| OpDeclNode["OpDeclNode<br/>Variable declarations"]
    TLCStateMut -->|"values[]"<br/>IValue[]| IValue["IValue<br/>Value interface"]
```

- `TLCState` is the abstract representation of a TLA+ state.
- `TLCStateMut` is a mutable implementation used for efficiency, storing values in an array indexed by variable declarations.
- `TLCStateMutExt` extends `TLCStateMut` with additional state information like executable callables, predecessors (for trace reconstruction), and the action that led to the state.

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/TLCState.java:28-49](), [tlatools/org.lamport.tlatools/src/tlc2/tool/TLCStateMut.java:39-41](), [tlatools/org.lamport.tlatools/src/tlc2/tool/TLCStateMutExt.java:39-40]()

### Key Operations in TLCState

- **Binding**: `bind(UniqueString name, IValue value)` associates a variable with a value in the state. This uses `name.getVarLoc()` to determine the index in the values array [TLCStateMut.java:103-108]().
- **Lookup**: `lookup(UniqueString var)` retrieves the value mapped to a variable [TLCStateMut.java:120-124]().
- **Copying**: Both shallow (`copy()`) and deep copies (`deepCopy()`) of states are supported, with deep copies duplicating sub-values [TLCStateMut.java:130-146]().
- **Fingerprinting**: Computes a 64-bit hash representing a state's unique identity by hashing the normalized values in order [TLCStateMut.java:171-201]().

### TLCState Fingerprinting

Fingerprinting plays a critical role in model checking to detect visited states efficiently. The process involves:

1. Optionally applying user-defined view functions or symmetry permutations to get canonical states.
2. Normalizing values to ensure semantically equivalent values generate identical fingerprints.
3. Hashing the series of `IValue` elements (state variables) deterministically using `FP64` hashing.

If the model uses symmetry, permutations of the state are considered to find the lexicographically smallest representative before fingerprinting to reduce the search space.

---

## Normalization and Fingerprinting

### Value Normalization

Normalization produces a canonical form for values so that semantically equal values have a unique representation.

- **RecordValue** normalizes its fields by sorting the field names and associated values in lexicographic order [RecordValue.java:569-585]().
- **SetEnumValue** normalizes its elements by sorting them according to their natural order defined by `compareTo()` [SetEnumValue.java:264-280]().
- **FcnRcdValue** normalizes via sorting the domain and associated values or through interval optimization [FcnRcdValue.java:656-670]().

Proper normalization guarantees that fingerprinting produces consistent results and is essential for state equality detection.

### Fingerprinting Algorithm in Values

Each `Value` subtype overrides a `fingerPrint(long fp)` method that updates a running 64-bit fingerprint by incorporating the structure and content of the value.

Example: `RecordValue.fingerPrint(fp)` processes:

- The number of fields.
- For each field, fingerprints the field name's hash and then the value's fingerprint recursively.  
This is layered and deterministic.

The fingerprint values use the FP64 hashing utility class that mixes bits well to reduce collisions.

---

## Serialization Mechanism

TLC implements optimized serialization and deserialization of values to persist and restore states.

### Serialization Architecture

```mermaid
graph LR
    V["Value Implementation (e.g., RecordValue, FcnRcdValue)"]
    VOS["ValueOutputStream (implements IValueOutputStream)"]
    VIS["ValueInputStream (implements IValueInputStream)"]

    V -- "write(IValueOutputStream)" --> VOS
    VIS -- "read()" --> V

    VOS -- "Handles duplicates via HandleTable" --> Disk["Binary Format (disk or network)"]
```

- `ValueOutputStream` and `ValueInputStream` implement `IValueOutputStream` and `IValueInputStream` respectively.
- Values serialize themselves by writing a kind tag and then field data.
- To save space, objects already serialized are tracked with a `HandleTable` to avoid duplicate serialization; repeated values are written as references.

### Serialization Details

- The serialization writes a type byte (e.g., `RECORDVALUE`, `FCNRCDVALUE`, `INTVALUE`) before value data to identify the value type during deserialization.
- Each concrete value class implements a `write(IValueOutputStream vos)` method to serialize its fields in a predefined order [RecordValue.java:665-687](), [FcnRcdValue.java:762-810]().
- Reading reverses this process, reading the tag byte first and then invoking the corresponding deserialization constructor in `ValueInputStream` [ValueInputStream.java:90-150]().

This serialization mechanism enables efficient dumping and reloading of states, crucial for state space exploration and trace management.

---

# Summary

This section has described:

- The **value system** in TLC, detailing the main `Value` types (`RecordValue`, `FcnRcdValue`, `TupleValue`, `SetEnumValue`, `IntValue`, `StringValue`) and their roles modeling TLA+ constructs.
- The abstract **state representation** in `TLCState`, with efficient mutable implementations storing variable-value mappings and performing fast copying, lookup, and binding operations.
- **Normalization** methods to ensure consistent canonical forms of values, enabling reliable state equality checking.
- **Fingerprinting** techniques extending 64-bit fingerprints for states and values to uniquely identify states during model checking.
- The **serialization framework** with `ValueOutputStream` and `ValueInputStream` providing binary serialization/deserialization of values with deduplication.

Together, these components provide a scalable and robust foundation for TLC’s state space exploration and analysis.

---

# Additional Diagrams Bridging Concepts to Code

## Diagram 1: From TLA+ Value Concepts to Code Entities in the Value System

```mermaid
graph LR
    TLA_Record["TLA+ Record: [f1 |-> v1, ..., fn |-> vn]"]
    TLA_Function["TLA+ Function: [d1 :> e1 @@ ... @@ dn :> en]"]
    TLA_Tuple["TLA+ Tuple: <<v1, v2, ..., vn>>"]
    TLA_Set["TLA+ Set: {v1, v2, ..., vN}"]
    TLA_Int["TLA+ Integer: 42"]
    TLA_String["TLA+ String: \"foo\""]

    RecordValue["RecordValue<br/>Java Class: RecordValue"]
    FcnRcdValue["FcnRcdValue<br/>Java Class: FcnRcdValue"]
    TupleValue["TupleValue<br/>Java Class: TupleValue"]
    SetEnumValue["SetEnumValue<br/>Java Class: SetEnumValue"]
    IntValue["IntValue<br/>Java Class: IntValue"]
    StringValue["StringValue<br/>Java Class: StringValue"]

    TLA_Record --> RecordValue
    TLA_Function --> FcnRcdValue
    TLA_Tuple --> TupleValue
    TLA_Set --> SetEnumValue
    TLA_Int --> IntValue
    TLA_String --> StringValue
```

## Diagram 2: TLCState's Role and Operations in State Management

```mermaid
graph LR
    TLCState["TLCState (abstract)"]
    TLCStateMut["TLCStateMut<br/>values: IValue[]"]
    vars["vars: OpDeclNode[]<br/>Variable Declarations"]
    IValue["IValue<br/>Variable Values"]

    TLCStateMut --> TLCState
    TLCStateMut --> vals["values[]: IValue[]"]
    TLCStateMut --> vars

    TLCStateMut -.-> bind["bind(UniqueString, IValue)"]
    TLCStateMut -.-> lookup["lookup(UniqueString)"]
    TLCStateMut -.-> copy["copy()"]
    TLCStateMut -.-> deepNormalize["deepNormalize()"]
    TLCStateMut -.-> fingerPrint["fingerPrint()"]

    vars -->|Index for binding and lookup| vals
```

**Sources:** [tlatools/org.lamport.tlatools/src/tlc2/tool/TLCState.java](), [tlatools/org.lamport.tlatools/src/tlc2/tool/TLCStateMut.java]()

---

# References for Source Code

- `RecordValue.java`: Lines 43-190 (definition, constructors, normalization, fingerprinting, serialization)
- `FcnRcdValue.java`: Lines 32-70 (core fields and constructors), 656-670 (normalization), 762-810 (serialization)
- `TupleValue.java`: Lines 30-50 (core fields and constructors)
- `SetEnumValue.java`: Lines 28-60 (core fields and constructors), 264-280 (normalization)
- `TLCState.java`: Lines 28-49 (abstract class definition)
- `TLCStateMut.java`: Lines 39-201 (mutable state implementation, fingerprinting, binding, lookup)
- `ValueInputStream.java`: Lines 90-150 (deserialization)
- `ValueOutputStream.java`: Serialization methods (e.g., RecordValue: 665-687)

---

# Conclusion

The TLC value system combined with `TLCState` provides a high-performance, well-structured mechanism for representing and manipulating TLA+ states. Value normalization ensures semantically equivalent values share identical representations, while fingerprinting enables fast state uniqueness checks during model checking. Efficient serialization underpins the persistence and communication of states in state space exploration.

This layered architecture is essential to the robust and scalable operation of the TLC model checker within the TLA+ Toolbox ecosystem.

---

**Sources:**  
[tlatools/org.lamport.tlatools/src/tlc2/value/impl/RecordValue.java:43-190, 665-687](),  
[tlatools/org.lamport.tlatools/src/tlc2/value/impl/FcnRcdValue.java:32-70, 656-670, 762-810](),  
[tlatools/org.lamport.tlatools/src/tlc2/value/impl/TupleValue.java:30-50](),  
[tlatools/org.lamport.tlatools/src/tlc2/value/impl/SetEnumValue.java:28-60, 264-280](),  
[tlatools/org.lamport.tlatools/src/tlc2/tool/TLCState.java:28-49](),  
[tlatools/org.lamport.tlatools/src/tlc2/tool/TLCStateMut.java:39-201](),  
[tlatools/org.lamport.tlatools/src/tlc2/value/ValueInputStream.java:90-150](),  
[tlatools/org.lamport.tlatools/src/tlc2/value/ValueOutputStream.java:90-110]()

---

# Page: Trace Management and Serialization

# Trace Management and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_DotTrace.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_DotTrace.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_JsonTrace.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_JsonTrace.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLAPlusCounterExample.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLAPlusCounterExample.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCActionTrace.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCActionTrace.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTESpec.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTESpec.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTrace.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTrace.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTracePlain.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTracePlain.tla)
- [tlatools/org.lamport.tlatools/src/tlc2/TLC.java](tlatools/org.lamport.tlatools/src/tlc2/TLC.java)
- [tlatools/org.lamport.tlatools/src/tlc2/TraceExplorationSpec.java](tlatools/org.lamport.tlatools/src/tlc2/TraceExplorationSpec.java)
- [tlatools/org.lamport.tlatools/src/tlc2/module/Json.java](tlatools/org.lamport.tlatools/src/tlc2/module/Json.java)
- [tlatools/org.lamport.tlatools/src/tlc2/module/_TLCTrace.java](tlatools/org.lamport.tlatools/src/tlc2/module/_TLCTrace.java)
- [tlatools/org.lamport.tlatools/src/tlc2/output/AbstractSpecWriter.java](tlatools/org.lamport.tlatools/src/tlc2/output/AbstractSpecWriter.java)
- [tlatools/org.lamport.tlatools/src/tlc2/output/SpecTraceExpressionWriter.java](tlatools/org.lamport.tlatools/src/tlc2/output/SpecTraceExpressionWriter.java)
- [tlatools/org.lamport.tlatools/src/tlc2/output/StatePrinter.java](tlatools/org.lamport.tlatools/src/tlc2/output/StatePrinter.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/ConcurrentTLCTrace.java](tlatools/org.lamport.tlatools/src/tlc2/tool/ConcurrentTLCTrace.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/DFIDModelChecker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/DFIDModelChecker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/DFIDWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/DFIDWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/TLCTrace.java](tlatools/org.lamport.tlatools/src/tlc2/tool/TLCTrace.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/DotLivenessStateWriter.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/DotLivenessStateWriter.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/ILivenessStateWriter.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/ILivenessStateWriter.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/NoopLivenessStateWriter.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/NoopLivenessStateWriter.java)
- [tlatools/org.lamport.tlatools/src/tlc2/util/DotStateWriter.java](tlatools/org.lamport.tlatools/src/tlc2/util/DotStateWriter.java)
- [tlatools/org.lamport.tlatools/src/tlc2/util/IStateWriter.java](tlatools/org.lamport.tlatools/src/tlc2/util/IStateWriter.java)
- [tlatools/org.lamport.tlatools/src/tlc2/util/NoopStateWriter.java](tlatools/org.lamport.tlatools/src/tlc2/util/NoopStateWriter.java)
- [tlatools/org.lamport.tlatools/src/tlc2/util/StateWriter.java](tlatools/org.lamport.tlatools/src/tlc2/util/StateWriter.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/RandomEnumerableValues.java](tlatools/org.lamport.tlatools/src/tlc2/value/RandomEnumerableValues.java)
- [tlatools/org.lamport.tlatools/src/util/TLAConstants.java](tlatools/org.lamport.tlatools/src/util/TLAConstants.java)
- [tlatools/org.lamport.tlatools/test-model/Alias.tla](tlatools/org.lamport.tlatools/test-model/Alias.tla)
- [tlatools/org.lamport.tlatools/test-model/AliasLasso.cfg](tlatools/org.lamport.tlatools/test-model/AliasLasso.cfg)
- [tlatools/org.lamport.tlatools/test-model/AliasStuttering.cfg](tlatools/org.lamport.tlatools/test-model/AliasStuttering.cfg)
- [tlatools/org.lamport.tlatools/test-model/DieHardAlias.tla](tlatools/org.lamport.tlatools/test-model/DieHardAlias.tla)
- [tlatools/org.lamport.tlatools/test-model/DieHardAliasSub.cfg](tlatools/org.lamport.tlatools/test-model/DieHardAliasSub.cfg)
- [tlatools/org.lamport.tlatools/test-model/DieHardAliasSub2.cfg](tlatools/org.lamport.tlatools/test-model/DieHardAliasSub2.cfg)
- [tlatools/org.lamport.tlatools/test-model/DieHardAliasSup.cfg](tlatools/org.lamport.tlatools/test-model/DieHardAliasSup.cfg)
- [tlatools/org.lamport.tlatools/test-model/Github849.tla](tlatools/org.lamport.tlatools/test-model/Github849.tla)
- [tlatools/org.lamport.tlatools/test-model/JsonTests.tla](tlatools/org.lamport.tlatools/test-model/JsonTests.tla)
- [tlatools/org.lamport.tlatools/test-model/debug/Debug05.tla](tlatools/org.lamport.tlatools/test-model/debug/Debug05.tla)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/Debug05SimTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/Debug05SimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/AliasLivenessLassoTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/AliasLivenessLassoTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/AliasLivenessStutteringTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/AliasLivenessStutteringTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/AliasSafetySimuTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/AliasSafetySimuTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/AliasSafetyTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/AliasSafetyTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/DumpAsDotTest.dot](tlatools/org.lamport.tlatools/test/tlc2/tool/DumpAsDotTest.dot)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/DumpAsDotTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/DumpAsDotTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/DumpLoadTraceTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/DumpLoadTraceTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/Github849Test.java](tlatools/org.lamport.tlatools/test/tlc2/tool/Github849Test.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/editor/page/advanced/AdvancedTLCOptionsPage.java](toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/editor/page/advanced/AdvancedTLCOptionsPage.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCJob.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCJob.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/IConfigurationConstants.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/IConfigurationConstants.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/IConfigurationDefaults.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/IConfigurationDefaults.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/IModelConfigurationConstants.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/IModelConfigurationConstants.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/TLCModelLaunchDelegate.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/TLCModelLaunchDelegate.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/TraceExplorerDelegate.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/TraceExplorerDelegate.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/model/Model.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/model/Model.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/util/ModelHelper.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/util/ModelHelper.java)

</details>





## Purpose and Scope

This document describes TLC's trace management and serialization infrastructure, which allows TLC to dump counterexample traces to files in various formats and load them back to constrain subsequent model checking runs. The system includes:

- Value serialization mechanisms ([tlc2/value/ValueOutputStream.java:1-50](), [tlc2/value/ValueInputStream.java:1-50]())
- Multiple trace output formats: binary (`_TLCTrace`), JSON (`_JsonTrace`), GraphViz (`_DotTrace`), TLA+ specifications (`_TLCTESpec`)
- Trace loading and replay via trace constraints and module overrides ([tlc2/module/_TLCTrace.java:1-30]())
- Command-line options `-dumpTrace` and `-loadTrace` ([tlc2/TLC.java:172-177]())
- Test infrastructure for validating dump/load functionality ([tlc2/tool/DumpLoadTraceTest.java:54-110]())

For information about the Value type hierarchy and state representation, see [Value System and State Representation](#2.6).

---

## Trace Management Architecture

The architecture bridges high-level TLA+ trace concepts with Java-level serialization.

```mermaid
graph TB
    subgraph "TLC Execution Space"
        TLC["TLC.java<br/>Main entry point"]
        MC["ModelChecker.java<br/>BFS/DFS exploration"]
        Sim["Simulator.java<br/>Random traces"]
    end
    
    subgraph "Counterexample Entities"
        CE["CounterExample.java<br/>state: sequence of states<br/>action: sequence of actions"]
        ToTrace["ToTrace operator<br/>(TLCExt.tla)"]
    end
    
    subgraph "Serialization Formats (StandardModules)"
        BinaryTrace["_TLCTrace.tla<br/>Binary format"]
        JsonTrace["_JsonTrace.tla<br/>JSON format"]
        DotTrace["_DotTrace.tla<br/>GraphViz DOT"]
        TESpec["_TLCTESpec.tla<br/>TLA+ spec generation"]
    end
    
    subgraph "Code Implementation Layer"
        TLCTraceJava["_TLCTrace.java<br/>ioSerialize/ioDeserialize"]
        JsonJava["Json.java<br/>JsonSerialize/Deserialize"]
        VOS["ValueOutputStream.java<br/>Binary write"]
        VIS["ValueInputStream.java<br/>Binary read"]
    end
    
    subgraph "Trace Replay Mechanism"
        LoadTrace["TLC -loadTrace"]
        TraceConstraint["_TLCTraceConstraint<br/>State matching"]
        TLCStateOp["_TLCState operator<br/>(tlcState override)"]
    end
    
    TLC --> MC
    TLC --> Sim
    MC --> CE
    Sim --> CE
    CE --> ToTrace
    
    ToTrace --> BinaryTrace
    ToTrace --> JsonTrace
    ToTrace --> DotTrace
    ToTrace --> TESpec
    
    BinaryTrace --> TLCTraceJava
    TLCTraceJava --> VOS
    JsonTrace --> JsonJava
    
    LoadTrace --> TraceConstraint
    TraceConstraint --> TLCStateOp
    TLCStateOp --> VIS
```

**Sources:**
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTrace.tla:1-66]()
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_JsonTrace.tla:1-48]()
- [tlatools/org.lamport.tlatools/src/tlc2/module/_TLCTrace.java:1-50]()
- [tlatools/org.lamport.tlatools/src/tlc2/TLC.java:105-210]()

---

## Value Serialization System

TLC's trace serialization is built on a general-purpose value serialization system that can serialize any TLA+ value to a binary format. This system is used both for trace dumping and for internal state management.

### Core Serialization Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `ValueOutputStream` | Serializes values to binary format | `write(IValue)`, `writeByte()`, `writeInt()`, `writeNat()` |
| `ValueInputStream` | Deserializes values from binary format | `read()`, `readExternal()`, `readByte()`, `readInt()`, `readNat()` |
| `HandleTable` | Manages object references during serialization | `put(Object)`, `getValue(int)`, `assign(Object, int)` |

### Reference Management

The `HandleTable` class prevents duplicate serialization of values that appear multiple times in a structure. When a value is first serialized, it's assigned an index in the handle table. Subsequent references to the same value write a special `DUMMYVALUE` marker followed by the index to indicate shared references.

### Examples of Value Serialization

#### RecordValue Serialization

`RecordValue` uses the marker `RECORDVALUE` to start serialization. It writes the number of fields, then for each field, writes the field name and the serialized value recursively. It uses the `HandleTable` to avoid duplicating strings for field names.

```java
// Pseudocode of serialization in RecordValue (lines 666-687)
writeByte(RECORDVALUE)
writeNat(number_of_fields)
for each (fieldName, fieldValue):
    if HandleTable contains fieldName:
        writeByte(DUMMYVALUE)
        writeNat(handle_index_of_fieldName)
    else
        writeString(fieldName)
    write(fieldValue)
```

#### FcnRcdValue Serialization

`FcnRcdValue` writes marker `FCNRCDVALUE` and the domain size. If the domain is an interval, it writes that interval compactly, otherwise it writes explicit domain elements and their corresponding values.

```java
// Pseudocode of serialization in FcnRcdValue (lines 762-787)
writeByte(FCNRCDVALUE)
writeInt(domain_size)
if domain is IntervalValue:
    writeByte(1)
    writeInt(interval_from)
    writeInt(interval_to)
else:
    writeByte(0)
    for each domain element:
        write(element)
    for each corresponding value:
        write(value)
```

#### TupleValue Serialization

`TupleValue` uses marker `TUPLEVALUE` and writes the length, then serializes all elements one by one.

```java
// Pseudocode of serialization in TupleValue (lines 309-322)
writeByte(TUPLEVALUE)
writeNat(length)
for each element in elems:
    write(element)
```

These implementations ensure consistent and memory-efficient serialization of TLC values to the binary trace format.

**Sources:**
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/RecordValue.java:666-687]()
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/FcnRcdValue.java:762-787]()
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/TupleValue.java:309-322]()

---

## Trace Output Formats

TLC supports multiple trace output formats, each implemented as a TLA+ module in the `StandardModules` directory. These modules use Java module overrides to perform file I/O.

### Binary Format: _TLCTrace

The binary format provides the most compact and efficient serialization. It is implemented via module overrides in `tlc2.module._TLCTrace`.

| Operator | Purpose | Java Override |
|----------|---------|---------------|
| `_TLCTraceSerialize(val, file)` | Write trace to binary file | `tlc2.module._TLCTrace#ioSerialize` |
| `_TLCTraceDeserialize(file)` | Read trace from binary file | `tlc2.module._TLCTrace#ioDeserialize` |
| `_TLCState(level)` | Access trace state at a given level | `tlc2.module._TLCTrace#tlcState` |

The module also defines:
- `_TLCTraceConstraint`, a temporal formula constraining the model checker to follow the loaded trace.
- `_TLCTraceLassoTarget`, which identifies the target state of a liveness counterexample cycle in the trace.

This binary trace dumping is triggered in TLC via the `-dumpTrace` option, and replay is enabled by `-loadTrace`.

**Sources:**
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTrace.tla:1-66]()
- [tlatools/org.lamport.tlatools/src/tlc2/module/_TLCTrace.java:1-50]()

### JSON Format: _JsonTrace

The JSON format outputs human-readable traces with richer structure leveraging JSON arrays and objects. This format is defined in `_JsonTrace.tla` and uses the module `Json` for serialization and deserialization.

| Operator | Purpose | Usage |
|----------|---------|-------|
| `_JsonTrace` | Dumps the counterexample trace as JSON | Invokes JsonSerialize on the trace record |
| `_JsonTraceConstraint` | Provides the temporal constraint for trace replay using JSON input | Enforces state equality between specification and JSON-loaded states |
| `_TLCState(level)` | Fetches the state at the given level from the JSON deserialized trace | Overridden by Java implementation referencing parsed JSON |

Implementation uses Google's Gson library for JSON operations, converting between TLC `Value` objects and JSON elements. The `deserialize` method reads the entire JSON file and converts it to TLC values, enabling trace replay.

**Sources:**
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_JsonTrace.tla:1-48]()
- [tlatools/org.lamport.tlatools/src/tlc2/module/Json.java:146-150]()

### GraphViz Format: _DotTrace

The `_DotTrace` module (not listed fully here) produces trace output in GraphViz DOT format for visualization of the execution graph.

Its Java support is in `DotStateWriter`, which writes state nodes and edges as DOT language constructs. It supports options such as coloring by action and labeling edges. This output is primarily used for offline visualization of the explored state space graph.

**Sources:**
- [tlatools/org.lamport.tlatools/src/tlc2/util/DotStateWriter.java:54-185]()

### TLA+ Specification Format: _TLCTESpec

The `_TLCTESpec` module generates a complete TLA+ specification representation of the counterexample trace.

The module builds:

- A `Trace` variable as a sequence of states
- Initialization predicate `_init` asserting the initial state matches the first in the trace
- Next-state predicate `_next` constrained by the trace progression
- `TraceConstant` and `TraceVariables` declarations

This format enables the user to load a counterexample as a standalone TLA+ specification and further analyze or simulate it.

**Sources:**
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTESpec.tla:1-59]()

---

## Trace Loading and Replay

TLC's `-loadTrace` option allows loading previously dumped traces to constrain the model checker to follow a particular trace.

### Trace Constraint

The core mechanism uses a temporal constraint operator (e.g., `_TLCTraceConstraint`) that enforces equality of the current state with the corresponding state in the loaded trace at the current trace level. This constraint is formulated to:

- Only check variables that exist both in the dumped trace and the current spec (allowing for variable renaming or omission)
- Handle liveness product traces by mapping levels beyond the trace length to the lasso entry state

### Example TLA+ constraint from `_TLCTrace` module:

```tla
_TLCTraceConstraint ==
    LET level == TLCGet("level")
        dump  == _TLCTraceFileDeserialized
        trace == dump["counterexample"]["state"]
        vars  == dump["vars"]
    IN \A pair \in trace:
            pair[1] = level =>
                \A v \in vars \cap DOMAIN _TLCState(level):
                        _TLCState(level)[v] = pair[2][v]
```

This operator prevents exploration outside the states recorded in the trace.

### Loading Flow

- The file specified by `-loadTrace` is deserialized using overrides like `_TLCTraceDeserialize` or `_JsonTraceDump`
- `TLCState` operator retrieves trace states according to the current level in replay
- The model checker applies the trace constraint predicate to prune the search space to only trace-consistent transitions

**Sources:**
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_TLCTrace.tla:44-87]()
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_JsonTrace.tla:40-78]()

---

## Trace Management Infrastructure

The core Java classes `TLCTrace` and `ConcurrentTLCTrace` implement trace dumping to disk.

### TLCTrace

`TLCTrace` writes a sequence of pairs `<predecessorLoc, fingerprint>` to a `.st` binary file representing the execution trace:

- Each state is recorded with its predecessor's file location and its fingerprint.
- Provides methods to retrieve state fingerprints and predecessor info
- Implements level (or "height") approximation of the trace by backwards traversal from the last written record

```java
class TLCTrace {
    // Writes a state and returns its file location
    synchronized long writeState(long predecessorLoc, long fingerprint) { ... }

    // Gets level (trace depth) by traversing backward from last record
    synchronized int getLevel(long startLoc) { ... }
}
```

### ConcurrentTLCTrace

In multi-threaded BFS mode, a single shared trace file can become a bottleneck. `ConcurrentTLCTrace` addresses this by:

- Maintaining a separate `TLCTrace` instance per worker thread (each writing to distinct files)
- Aggregates reported levels from all workers to compute global trace depth

This avoids concurrency contention and improves scalability.

**Sources:**
- [tlatools/org.lamport.tlatools/src/tlc2/tool/TLCTrace.java:32-171]()
- [tlatools/org.lamport.tlatools/src/tlc2/tool/ConcurrentTLCTrace.java:40-83]()

---

## Testing Infrastructure: DumpLoadTraceTest

The `DumpLoadTraceTest` test class validates the correctness of dumping and loading counterexample traces.

### Isolated Class Loading

Because TLC maintains static caches (e.g., `UniqueString` tables) that must not interfere across runs, the test uses isolated class loaders:

- `DumpLoadIsolatedClassLoader` isolates TLC-specific packages to ensure fresh class state
- Runs TLC twice:
  - First, to dump a trace (`-dumpTrace`)
  - Second, to load that trace (`-loadTrace`)
- This mimics running TLC in separate JVMs but more efficiently

### Trace Equality Assertions

The test compares error traces from both runs to ensure correctness:

- `assertTracesEqual`: Checks that both traces have the same length and matching states line-by-line ([tlc2/tool/DumpLoadTraceTest.java:164-179]())
- `assertTraceIsPrefix`: Allows for tolerance of prefix matching when multi-worker runs produce shorter but valid traces ([tlc2/tool/DumpLoadTraceTest.java:186-210]())

```mermaid
graph LR
    subgraph "Test Execution"
        TestRunner["DumpLoadTraceTest.java"]
        
        subgraph "Isolated Run 1 (Dump)"
            CL1["DumpLoadIsolatedClassLoader"]
            TLC1["tlc2.TLC.main()"]
            DumpFile["trace.bin"]
        end
        
        subgraph "Isolated Run 2 (Load)"
            CL2["DumpLoadIsolatedClassLoader"]
            TLC2["tlc2.TLC.main()"]
        end
        
        TestRunner --> CL1
        CL1 --> TLC1
        TLC1 --> DumpFile
        
        TestRunner --> CL2
        CL2 --> TLC2
        DumpFile -.-> TLC2
    end
```

This test ensures the end-to-end serialization and deserialization mechanism preserves trace integrity.

**Sources:**
- [tlatools/org.lamport.tlatools/test/tlc2/tool/DumpLoadTraceTest.java:54-110]()
- [tlatools/org.lamport.tlatools/test/tlc2/tool/DumpLoadTraceTest.java:164-210]()

---

# Summary

The trace management subsystem in TLC consists of modular trace dumping mechanisms supporting multiple formats, backed by a robust binary serialization framework capable of handling arbitrary TLA+ values with reference tracking. The system enables trace persistence, replay, and deeper trace exploration by generating TLA+ specs from traces.

Trace loading constrains the model checker to explore the given behavior only, significantly aiding debugging and analysis workflows. The comprehensive test suite ensures the fidelity of trace dump/load cycles even under complex concurrency and isolation scenarios.

---

# Page: Built-in Modules and Extensions

# Built-in Modules and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/module-coverage-statistics.md](docs/module-coverage-statistics.md)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/TLCExt.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/TLCExt.tla)
- [tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_Possible.tla](tlatools/org.lamport.tlatools/src/tla2sany/StandardModules/_Possible.tla)
- [tlatools/org.lamport.tlatools/src/tlc2/module/Bags.java](tlatools/org.lamport.tlatools/src/tlc2/module/Bags.java)
- [tlatools/org.lamport.tlatools/src/tlc2/module/BuiltInModuleHelper.java](tlatools/org.lamport.tlatools/src/tlc2/module/BuiltInModuleHelper.java)
- [tlatools/org.lamport.tlatools/src/tlc2/module/TLC.java](tlatools/org.lamport.tlatools/src/tlc2/module/TLC.java)
- [tlatools/org.lamport.tlatools/src/tlc2/module/TLCBuiltInOverrides.java](tlatools/org.lamport.tlatools/src/tlc2/module/TLCBuiltInOverrides.java)
- [tlatools/org.lamport.tlatools/src/tlc2/module/TLCExt.java](tlatools/org.lamport.tlatools/src/tlc2/module/TLCExt.java)
- [tlatools/org.lamport.tlatools/src/tlc2/module/_JsonTrace.java](tlatools/org.lamport.tlatools/src/tlc2/module/_JsonTrace.java)
- [tlatools/org.lamport.tlatools/src/tlc2/module/_Possible.java](tlatools/org.lamport.tlatools/src/tlc2/module/_Possible.java)
- [tlatools/org.lamport.tlatools/src/tlc2/output/EC.java](tlatools/org.lamport.tlatools/src/tlc2/output/EC.java)
- [tlatools/org.lamport.tlatools/src/tlc2/output/MP.java](tlatools/org.lamport.tlatools/src/tlc2/output/MP.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/Action.java](tlatools/org.lamport.tlatools/src/tlc2/tool/Action.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/PossibleAction.java](tlatools/org.lamport.tlatools/src/tlc2/tool/PossibleAction.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModelCreator.java](tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModelCreator.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/fp/MemFPSet.java](tlatools/org.lamport.tlatools/src/tlc2/tool/fp/MemFPSet.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/SpecProcessor.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/SpecProcessor.java)
- [tlatools/org.lamport.tlatools/src/tlc2/util/DotActionWriter.java](tlatools/org.lamport.tlatools/src/tlc2/util/DotActionWriter.java)
- [tlatools/org.lamport.tlatools/src/tlc2/util/statistics/CountDistinct.java](tlatools/org.lamport.tlatools/src/tlc2/util/statistics/CountDistinct.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/FunctionValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/FunctionValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/IntervalValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/IntervalValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/OpValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/OpValue.java)
- [tlatools/org.lamport.tlatools/test-model/ConstantContextTLCCache.cfg](tlatools/org.lamport.tlatools/test-model/ConstantContextTLCCache.cfg)
- [tlatools/org.lamport.tlatools/test-model/ConstantContextTLCCache.tla](tlatools/org.lamport.tlatools/test-model/ConstantContextTLCCache.tla)
- [tlatools/org.lamport.tlatools/test-model/DieHardTLA.cfg](tlatools/org.lamport.tlatools/test-model/DieHardTLA.cfg)
- [tlatools/org.lamport.tlatools/test-model/Github807.tla](tlatools/org.lamport.tlatools/test-model/Github807.tla)
- [tlatools/org.lamport.tlatools/test-model/Github866.tla](tlatools/org.lamport.tlatools/test-model/Github866.tla)
- [tlatools/org.lamport.tlatools/test-model/PossibleCountsTest.cfg](tlatools/org.lamport.tlatools/test-model/PossibleCountsTest.cfg)
- [tlatools/org.lamport.tlatools/test-model/PossibleCountsTest.tla](tlatools/org.lamport.tlatools/test-model/PossibleCountsTest.tla)
- [tlatools/org.lamport.tlatools/test-model/TLCExtTrace.tla](tlatools/org.lamport.tlatools/test-model/TLCExtTrace.tla)
- [tlatools/org.lamport.tlatools/test-model/TLCExtTraceAlias.cfg](tlatools/org.lamport.tlatools/test-model/TLCExtTraceAlias.cfg)
- [tlatools/org.lamport.tlatools/test-model/TLCGetLevel.cfg](tlatools/org.lamport.tlatools/test-model/TLCGetLevel.cfg)
- [tlatools/org.lamport.tlatools/test-model/TLCGetLevel.tla](tlatools/org.lamport.tlatools/test-model/TLCGetLevel.tla)
- [tlatools/org.lamport.tlatools/test/tlc2/module/ConstantContextTLCCacheTest.java](tlatools/org.lamport.tlatools/test/tlc2/module/ConstantContextTLCCacheTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/module/TLCExtTraceAliasTest.java](tlatools/org.lamport.tlatools/test/tlc2/module/TLCExtTraceAliasTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/module/TLCExtTraceTest.java](tlatools/org.lamport.tlatools/test/tlc2/module/TLCExtTraceTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/Github807Test.java](tlatools/org.lamport.tlatools/test/tlc2/tool/Github807Test.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/Github866Test.java](tlatools/org.lamport.tlatools/test/tlc2/tool/Github866Test.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleCountsTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleCountsTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailActionTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailActionTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailMixedTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailMixedTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailNoTransTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailNoTransTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailStateTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailStateTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCExtTraceSimTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCExtTraceSimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCGetLevelTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCGetLevelTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/doinitfunctor/DoInitFunctorInvariantMinimalErrorStackTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/doinitfunctor/DoInitFunctorInvariantMinimalErrorStackTest.java)

</details>



This page documents TLC's built-in modules, the `TLCGet`/`TLCSet` operators for runtime introspection and control, coverage statistics collection via `CostModelCreator`, and action flow graph generation for visualizing specification behavior. For information about trace management and serialization, see [Trace Management and Serialization](#2.7). For details on TLC's core execution model, see [TLC Core Architecture](#2.1).

---

## Overview

TLC extends TLA+ with several built-in modules and operators that enable:

- **Standard mathematical modules**: `Naturals`, `Integers`, `Sequences`, `Reals` (partial), and others.
- **TLC-specific operators**: The `TLC` module includes debugging, randomization, and Java interop functionality.
- **Runtime introspection and control**: `TLCGet` provides read access to execution state and configuration, while `TLCSet` enables runtime modification of execution behavior.
- **Coverage analysis**: `CostModelCreator` instruments and collects execution coverage data for specification expressions and actions.
- **Visualization**: Action flow graphs help visualize the state transitions generated by actions during simulation or model checking.

These extensions are loaded and initialized during specification processing and are active in both model checking and simulation modes.

---

## Standard Modules and Initialization

### Built-in TLA+ Modules

TLC includes built-in TLA+ modules implemented in Java or with TLAPS-compatible definitions. Among the primary ones are:

- **TLC.tla**: Provides TLC-specific operators like `Print`, `Assert`, and others, implemented in Java in the `tlc2.module.TLC` class.
- **Sequences.tla**: Implements sequence operations (concatenation, subsequences, etc.).
- **Naturals.tla** and **Integers.tla**: Provide definitions and operations on natural numbers and integers respectively.

These modules are automatically instantiated and loaded by the `SpecProcessor` during `processSpec()` to make their operators available to all user specifications.

### Initialization in SpecProcessor

When a specification is processed, `SpecProcessor.processSpec()` initializes the global definitions table (`defns`) with predefined values, such as Boolean values:

```java
defns.put(UniqueString.uniqueStringOf("BOOLEAN"), SetEnumValue.BoolEnum);
defns.put(UniqueString.uniqueStringOf("TRUE"), BoolValue.ValTrue);
defns.put(UniqueString.uniqueStringOf("FALSE"), BoolValue.ValFalse);
```

Additionally, Java classes that implement built-in modules are loaded via reflection:

- Example: The `Strings` class is loaded, and its static methods are wrapped as `MethodValue` and inserted into the definitions table.

This approach is extensible and supports built-in operations implemented as Java methods.

```mermaid
graph TB
  SProc[SpecProcessor.processSpec()]
  DefnsTable[Defns Table]
  
  BoolDefs[Boolean Constants: BOOLEAN, TRUE, FALSE]
  JavaModuleLoad[Load Java Module Classes (e.g. Strings)]
  ReflectMethods[Reflect Static Methods -> MethodValue]
  
  SProc --> DefnsTable
  DefnsTable --> BoolDefs
  SProc --> JavaModuleLoad
  JavaModuleLoad --> ReflectMethods
  ReflectMethods --> DefnsTable
```

**Sources:** [tlc2/tool/impl/SpecProcessor.java:250-280](), [tlc2/tool/impl/SpecProcessor.java:480-520]()

---

## TLC Module Operators

The `TLC` module provides several essential operators with Java implementations enabling debugging, assertions, printing, and function construction.

### Main Operators and Their Java Implementation

- **`Print(value1, value2)`**  
  Prints the textual representations of `value1` and `value2` (normalized and pretty-printed) to the standard error output and returns `value2`.  
  Implemented as `TLC.Print(Value v1, Value v2)`.

- **`PrintT(value)`**  
  Prints the textual representation of `value` (normalized) and returns `TRUE`.  
  Implemented as `TLC.PrintT(Value v)`.

- **`Assert(value, errorMsg)`**  
  If boolean `value` is false, throws an evaluation exception with `errorMsg`. Otherwise, returns the value.  
  Implemented as `TLC.Assert(Value v1, Value v2)`.

- **`JavaTime()`**  
  Returns the current wall-clock time as an integer (seconds since epoch).  
  Implemented as `TLC.JavaTime()`.

- **`ToString(value)`**  
  Converts any value to its string representation.  
  Implemented as `TLC.ToString(Value v)`.

- **Infix operators**:  
  - `:>` for creating single-element functions: `[d :> e]` via `TLC.MakeFcn`.  
  - `@@` for combining functions: `f @@ g` via `TLC.CombineFcn`.

These operators are registered in `TLARegistry` so TLC associates the TLA+ operator names with Java methods, e.g.:

```java
TLARegistry.put("MakeFcn", ":>");
TLARegistry.put("CombineFcn", "@@");
```

### Implementation Details

- Before printing, values are deep-copied and normalized to avoid inconsistent output ordering e.g., sets are printed with elements in sorted order.  
- The `Assert` method throws runtime exceptions on failure, supporting TLC’s verification error detection.

```mermaid
graph TB
  TLCModule[TLC Java Module]
  Operators["Print, PrintT, Assert, JavaTime, ToString, MakeFcn(:>), CombineFcn(@@)"]
  TLARegistry["TLARegistry.put(operator)"]
  
  TLCModule --> Operators
  Operators --> TLARegistry
```

**Sources:** [tlc2/module/TLC.java:37-213]()

---

## TLCGet and TLCSet Operators

The `TLCGet` and `TLCSet` operators provide a powerful bridge between a running TLC process and the specification, enabling introspection and runtime behavioral modification.

### Architecture

- Both operators are implemented as Java overrides in the class `TLCGetSet`.
- `TLCGet` accepts string keys or indices and returns values like model configuration, statistics, or thread-local storage.
- `TLCSet` accepts commands or thread-local storage indices along with values to alter TLC's behavior or store per-worker values.

```mermaid
graph LR
  Spec[TLA+ Spec using TLCGet/TLCSet]
  TLCGetSet[TLCGetSet.TLCGetEval / TLCSetEval]
  Runtime[TLC Runtime State]
  WorkerThreads[Worker Thread Local Values]
  
  Spec --> TLCGetSet
  TLCGetSet --> Runtime
  TLCGetSet --> WorkerThreads
```

**Sources:** [tlc2/module/TLCGetSet.java:60-120]()

### Supported TLCGet Keys

#### "config" — Current Configuration

Returns a `RecordValue` with fields representing the active configuration of TLC, such as:

| Key        | Description                 |
|------------|-----------------------------|
| mode       | Execution mode string       |
| deadlock   | Boolean - is deadlock check active |
| worker     | Number of worker threads    |
| seed       | Random seed for simulation  |
| fingerprint| Fingerprint function used   |

This data helps specifications dynamically react to TLC's environment. This record is constructed in `AbstractChecker` [tlc2/tool/AbstractChecker.java:150]().

#### "stats" — Runtime Statistics

Returns a record containing TLC's progress statistics, e.g.:

| Key       | Description                            |
|-----------|--------------------------------------|
| duration  | Execution duration (seconds)          |
| generated | Number of states generated            |
| distinct  | Number of distinct states (BFS mode) |
| diameter  | Longest behavior length or number of traces |
| level     | The current state's level             |

The `level` key is explicitly documented in `TLCGetSet` [tlc2/module/TLCGetSet.java:123-128]().

#### "spec" — Specification Description

Returns a record describing the specification structure with fields:

- `variables`: List of variable names and coverage
- `inits`: Initial predicates with coverage
- `actions`: Actions with coverage and location info
- `invariants`: Invariants and coverage

Each action or predicate entry contains:

- `name`: The name of the action/predicate
- `location`: A record with line/column/module information
- `coverage`: Coverage data summaries such as counts of generated and distinct states

```mermaid
graph TB
  SpecRec["TLCGet('spec') Record"]
  Vars["variables"]
  Inits["inits"]
  Actions["actions"]
  Invs["invariants"]
  
  SpecRec --> Vars
  SpecRec --> Inits
  SpecRec --> Actions
  SpecRec --> Invs
  
  ActionItem["Action Record"]
  ActionItem --> Name["name: String"]
  ActionItem --> Loc["location: (beginLine, column, module)"]
  ActionItem --> Cov["coverage: (generated, distinct)"]
  
  Actions --> ActionItem
```

**Sources:** [tlc2/module/TLCGetSet.java:100-119]()

---

### TLCSet Commands and Usage

`TLCSet` serves two main purposes:

1. **Control commands via string keys**, including:

   - `"exit"`: If set to `TRUE`, requests TLC to exit gracefully.
   - `"pause"`: If set to `TRUE`, causes the state space exploration to pause.
   
2. **Thread-local storage using integer keys**:

   - `TLCSet(idx, value)` stores a value in the current worker thread's register at the given index.
   - Corresponding `TLCGet(idx)` retrieves the stored thread-local value.
   
```mermaid
graph LR
  TLCSetCall["TLCSet(key, value)"]
  CommandHandler["Command or Thread-Local Storage Handler"]
  WorkerRegister["Worker Thread's Register Map"]
  ExitFlag["exit = TRUE -> Terminate TLC"]
  PauseFlag["pause = TRUE -> Pause Exploration"]
  
  TLCSetCall --> CommandHandler
  CommandHandler --> ExitFlag
  CommandHandler --> PauseFlag
  CommandHandler --> WorkerRegister
```

This mechanism enables highly dynamic interaction at runtime, such as cooperative stopping, debugging, or simulation steering.

**Sources:** [tlc2/module/TLCGetSet.java:70-75](), [tlc2/module/TLCGetSet.java:87-90]()

---

## Coverage Analysis via CostModelCreator

TLC supports collecting coverage statistics about specification expressions and actions through the `CostModelCreator` component.

### Cost Model Purpose

- TLC does not store coverage metrics in the semantic graph because nodes are shared between different actions.
- Instead, `CostModelCreator` generates a *forest* of trees, each rooted at an action, reflecting how expressions are nested in action bodies.
- This forest enables counting evaluation invocations per expression **per action** during checking or simulation.

### Creation and Usage

- `CostModelCreator.create(ITool tool)` initializes the root `CostModel` structure for coverage collection.
- When coverage is enabled (`-coverage`), the model checker integrates this cost model into the evaluation process.
- The cost model tracks:
  1. *Invocations*: How many times each node (expression or action) is evaluated.
  2. *Secondary*: Additional data such as the number of states generated by an action.

```mermaid
graph TB
  CostModelCreator[CostModelCreator.create(tool)]
  RootCostModel[Root CostModel Tree per Action]
  EvalTracking["Instrumented Expr Evaluation"]
  
  CostModelCreator --> RootCostModel
  RootCostModel --> EvalTracking
```

Coverage data generated by `CostModel` can help users identify which parts of their specification are exercised during model checking or simulation, providing important insights for analysis and debugging.

**Sources:** [tlc2/tool/coverage/CostModelCreator.java:30-184](), [tlc2/tool/AbstractChecker.java:110-120]()

---

## Action Flow Graphs: Visualization of Transitions

TLC can create action flow graphs to visualize the transitions between actions during simulation or model checking.

### Overview

- During simulation (`Simulator` class), each worker (`SimulationWorker`) collects statistics about action transitions using an `actionStats` matrix.
- The matrix records counts of transitions from one action to another encountered during state space exploration.
- The `Simulator` aggregates these matrices across all workers at the end of execution.
- The collected data can be output as a GraphViz DOT file to visualize the action transition graph.

### Data Flow for Action Flow Graph Generation

```mermaid
graph TD
  Worker1[SimulationWorker #1]
  Worker2[SimulationWorker #2]
  ...MoreWorkers["..."]
  Simulator[Simulator Aggregator]
  DotWriter[DotActionWriter / GraphViz Output]
  
  Worker1 --> Simulator
  Worker2 --> Simulator
  ...MoreWorkers --> Simulator
  Simulator --> DotWriter
  DotWriter --> "actionFlow.dot"
```

- Each `SimulationWorker` maintains a 2D array `actionStats` that counts transitions between actions.
- The `Simulator` sums these arrays to produce a global transition count matrix.
- This matrix is serialized into a `.dot` file, which tools like GraphViz can render into visual transition graphs.

This feature enables users to better understand behavioral patterns and action interactions.

**Sources:** [tlc2/tool/Simulator.java:120-150](), [tlc2/tool/SimulationWorker.java:80-180]()

---

## Experimental Extensions: The TLCExt Module

The `TLCExt` module provides experimental operators that enable advanced debugging, interaction, and control features in TLC.

### Key Operators in TLCExt

| Operator        | Java Implementation          | Description                                                                                   |
|-----------------|------------------------------|-----------------------------------------------------------------------------------------------|
| `AssertError`   | `TLCExt.assertError`          | Checks if an expression fails with an expected error string.                                 |
| `PickSuccessor` | `TLCExt.pickSuccessor`        | Allows user to interactively select the next state during exploration (via console input).   |

### Details on `PickSuccessor`

- The operator evaluates a guard expression.
- If the guard evaluates to `FALSE`, prompts the user via the console to confirm extending the behavior with the proposed successor state.
- Provides commands like "Yes", "No", showing explored states, diff, or terminating exploration.
- Uses a synchronized `Scanner(System.in)` for thread-safe console input.
- Useful primarily in single-worker setups for manual exploration.

```mermaid
graph TD
  TLCSpec["TLA+ Spec: PickSuccessor(guard)"]
  EvaluateGuard["TLCExt.pickSuccessor evaluates guard"]
  ConsoleInput["Console Input Prompt"]
  UserResponse["User Commands: yes, no, explored, diff, exit"]
  ExplorationControl["Extend or Reject Successor State"]
  
  TLCSpec --> EvaluateGuard
  EvaluateGuard --> ConsoleInput
  ConsoleInput --> UserResponse
  UserResponse --> ExplorationControl
```

### Usage Caveats

- These are experimental features often used for debugging or interactive simulation.
- TLC’s distributed or parallel modes do not support safe use of some TLCExt operators like `PickSuccessor` due to their reliance on console I/O.

**Sources:** [tlc2/module/TLCExt.java:70-175](), [tla2sany/StandardModules/TLCExt.tla:1-120]()

---

# Summary

TLC extends the TLA+ language ecosystem with carefully implemented built-in modules and operators to support:

- Standard arithmetic and sequence operations.
- Debugging and runtime introspection through the `TLC` module.
- Interactive runtime control and thread-local storage via `TLCGet` and `TLCSet`.
- Collection of detailed coverage statistics through the `CostModelCreator`.
- Visualization of action transitions via action flow graphs.
- Experimental interactive control extensions in the `TLCExt` module.

Understanding these built-in modules and extensions is essential for advanced usage of TLC, including debugging complex specifications, customizing execution, and analyzing verification coverage.

---

# References to Code

- Built-in Java implementations of the TLC module operators: [tlc2/module/TLC.java:37-213]()
- SpecProcessor built-in types and module initialization: [tlc2/tool/impl/SpecProcessor.java:240-280](), [tlc2/tool/impl/SpecProcessor.java:465-525]()
- TLCGet/TLCSet: [tlc2/module/TLCGetSet.java:60-120]()
- CostModelCreator (coverage statistics): [tlc2/tool/coverage/CostModelCreator.java:30-184]()
- SimulationWorker and Simulator action statistics: [tlc2/tool/SimulationWorker.java:80-180](), [tlc2/tool/Simulator.java:120-150]()
- TLCExt experimental operators: [tlc2/module/TLCExt.java:70-175](), [tla2sany/StandardModules/TLCExt.tla:1-120]()

---

**Sources:**  
- tlc2/tool/impl/SpecProcessor.java  
- tlc2/module/TLC.java  
- tlc2/module/TLCGetSet.java  
- tlc2/tool/coverage/CostModelCreator.java  
- tlc2/tool/SimulationWorker.java  
- tlc2/tool/Simulator.java  
- tlc2/module/TLCExt.java  
- tla2sany/StandardModules/TLCExt.tla

---

# Page: SANY: Parser and Semantic Analyzer

# SANY: Parser and Semantic Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANYExitException.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANYExitException.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanyExitCode.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanyExitCode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanySettings.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanySettings.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/Generator.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/Generator.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/ModuleNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/ModuleNode.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/drivers/IllegalOperatorTest.java](tlatools/org.lamport.tlatools/test/tla2sany/drivers/IllegalOperatorTest.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsTest.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsTest.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarning2Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarning2Test.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarning3Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarning3Test.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarningTest.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarningTest.tla)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest1.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest1.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest16.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest16.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest2.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest2.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest5.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest5.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test210.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test210.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test212.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test212.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test213.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test213.java)
- [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java](toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java)

</details>



## Purpose and Scope

SANY (Semantic ANalYzer) is the TLA+ front-end responsible for parsing `.tla` source files, constructing the semantic graph that models the specification, and performing level checking to ensure the specification's correctness according to TLA+ rules. It operates as the initial stage before model checking or other analysis, taking raw text and transforming it into a richly structured semantic representation suitable for subsequent tools such as the TLC model checker or the TLA+ Toolbox IDE.

SANY's processing is divided into three major phases:

1. Parsing the concrete syntax into a syntax tree.
2. Semantic analysis which resolves identifiers, types, scopes, and builds the semantic graph.
3. Level checking that verifies consistent usage of operators in temporal contexts.

This page provides a high-level overview of the SANY architecture and its principal components. Detailed explanations of parsing internals, semantic analysis structure, and error handling are provided in the child pages:
- [Parser Architecture](#3.1)
- [Semantic Analysis and Code Generation](#3.2)
- [Error Handling and Reporting](#3.3)

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java:37-42](), [tlatools/org.lamport.tlatools/src/tla2sany/semantic/Generator.java:39-51]()

---

## Architecture Overview

SANY functions as a coordinated multi-phase pipeline orchestrated by the main driver class `SANY`. It transforms input `.tla` files through successive stages:

```mermaid
graph LR
    Input["Input: .tla Files"]
    FrontEndParse["SANY.frontEndParse()"]
    FrontEndSemanticAnalysis["SANY.frontEndSemanticAnalysis()"]
    FrontEndLinting["SANY.frontEndLinting()"]

    TLAplusParser["TLAplusParser (JavaCC)"]
    Generator["Generator (Semantic Analyzer)"]
    Linter["Linter"]

    ParseTree["SyntaxTreeNode Tree"]
    ModuleNode["ModuleNode Semantic Graph"]
    ExternalModuleTable["ExternalModuleTable"]

    Input --> FrontEndParse
    FrontEndParse --> TLAplusParser
    TLAplusParser --> ParseTree

    ParseTree --> FrontEndSemanticAnalysis
    FrontEndSemanticAnalysis --> Generator
    Generator --> ModuleNode
    ModuleNode --> ExternalModuleTable

    ExternalModuleTable --> FrontEndLinting
    FrontEndLinting --> Linter

    Errors["Errors Object"]
    TLAplusParser -.->|"ParseException"| Errors
    Generator -.->|"AbortException"| Errors
    Linter -.-> Errors
```

- The input `.tla` files are first parsed into syntax trees by `TLAplusParser`.
- The `Generator` performs semantic analysis over these trees, creating a semantic graph, rooted in `ModuleNode` objects representing modules.
- The `ExternalModuleTable` manages references across modules during semantic analysis.
- Finally, the `Linter` optionally inspects the semantic graph to produce style warnings.
- Errors and warnings accumulate into `Errors` objects linked to the specification.

This pipeline ensures that specifications are thoroughly analyzed and validated before any downstream processing by TLC or the Toolbox.

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java:142-195](), [tlatools/org.lamport.tlatools/src/tla2sany/semantic/Generator.java:52-82]()

---

## Main Components

### SANY Driver Class

The `SANY` class ([SANY.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java)) is the principal orchestrator of the parsing and semantic analysis process. It exposes several methods for running the pipeline on a TLA+ specification, supporting both legacy and modern usage through flexible settings.

| Method                           | Role                                                     |
|---------------------------------|----------------------------------------------------------|
| `parse(SpecObj, String, SanyOutput, SanySettings)` | Primary entry accepting a specification object, root filename, output sink, and settings object to control phases and behavior. |
| `frontEndInitialize()`           | Resets global parsing and semantic state before a new run. |
| `frontEndParse(SpecObj, SanyOutput, boolean)` | Performs syntax parsing for the root module and all dependencies, producing parse trees. |
| `frontEndSemanticAnalysis(SpecObj, SanyOutput, boolean)` | Runs semantic analysis and level checking, building the semantic graph. |
| `frontEndLinting(SpecObj, SanyOutput)` | Optionally performs linting on the semantic graph. |
| `SANYmain(String[])`             | Legacy command-line entry point for SANY (deprecated in favor of `parse`). |

Settings controlling which phases run, and other behaviors like error severity, are encapsulated in the immutable `SanySettings` class.

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java:115-175](), [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanySettings.java:30-90]()

---

### SpecObj: Specification State Container

The `SpecObj` class manages global state during parsing and semantic analysis. It holds collections of parsed modules, semantic graphs, error objects, and module dependencies accumulated while processing the entire specification.

```mermaid
graph TB
    SpecObj["SpecObj"]
    ParseUnitContext["parseUnitContext<br/>Hashtable<ModuleName, ParseUnit>"]
    SemanticVector["semanticAnalysisVector<br/>Vector<ModuleNode>"]
    ExternalModuleTable["externalModuleTable<br/>ExternalModuleTable"]
    ParseErrors["parseErrors: Errors"]
    SemanticErrors["semanticErrors: Errors"]

    SpecObj --> ParseUnitContext
    SpecObj --> SemanticVector
    SpecObj --> ExternalModuleTable
    SpecObj --> ParseErrors
    SpecObj --> SemanticErrors
```

- `parseUnitContext` holds syntax trees (`ParseUnit`) keyed by module name.
- `semanticAnalysisVector` collects the `ModuleNode` semantic graphs.
- `externalModuleTable` manages external module references.
- `parseErrors` and `semanticErrors` accumulate reported problems from parsing and semantic phases.

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/modanalyzer/SpecObj.java:1-50](), [tlatools/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java:144-181]()

---

### ParseUnit: Per-Module Parsing Unit

Each module `.tla` file is represented by a `ParseUnit`, which contains the root of the syntax tree for the module.

- It encapsulates the `SyntaxTreeNode` tree generated by the parser.
- Acts as a handle to the syntactic form of the module for subsequent semantic processing.

This decouples the parsing phase from semantic analysis and allows incremental or modular processing.

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/modanalyzer/ParseUnit.java:1-100](), [tlatools/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java:29-30]()

---

## Processing Phases

### Phase 1: Parsing (`frontEndParse`)

Parsing is performed by the `TLAplusParser` class, which is generated using JavaCC. It constructs a concrete syntax tree:

- Raw `.tla` source text is parsed into a tree of `SyntaxTreeNode` objects.
- This phase enforces grammar correctness but does not resolve names or types.
- Syntax errors during parsing throw `ParseException`.

This phase results in `ParseUnit` instances stored in the `SpecObj`.

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java:153-160](), [tlatools/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java:157]()

---

### Phase 2: Semantic Analysis (`frontEndSemanticAnalysis`)

Semantic analysis is handled by the `Generator` class, which converts syntax trees into detailed semantic graphs:

```mermaid
graph TB
    Generator["Generator.generate()"]
    SymbolTable["SymbolTable<br/>(Scope Management)"]
    Context["Context<br/>(Identifier Resolution)"]
    ModuleNode["ModuleNode<br/>(Semantic Graph Root)"]

    Generator --> SymbolTable
    SymbolTable --> Context
    Generator --> ModuleNode

    OpDefNode["OpDefNode"]
    OpApplNode["OpApplNode"]
    ModuleNode --> OpDefNode
    ModuleNode --> OpApplNode
```

- `Generator` visits parse trees and fills symbol tables representing nested scopes.
- Constructs semantic nodes like `ModuleNode` (modules), `OpDefNode` (operator definitions), and `OpApplNode` (operator applications).
- Cross-module references are managed via `ExternalModuleTable`.
- This phase raises errors if definitions are inconsistent or unresolved.

Upon completion, the semantic graph is a navigable representation of the entire TLA+ specification suitable for analysis and tooling.

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/semantic/Generator.java:58-82](), [tlatools/org.lamport.tlatools/src/tla2sany/semantic/ModuleNode.java:41-80]()

---

### Phase 3: Level Checking

Level checking is integrated into semantic analysis or performed immediately after, ensuring temporal correctness of expressions:

- Checks that constant expressions do not erroneously include variables or primed variables.
- Validates that action-level and temporal-level operators follow TLA+ temporal semantics.
- Ensures constructs like state components, variables, and temporal operators appear only at valid levels.

This verification step is essential for correct TLA+ specifications, preventing subtle semantic errors.

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanySettings.java:53-59](), [tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsTest.tla:6-11]()

---

## Error Handling Overview

SANY reports errors and warnings through the `Errors` class, distinguishing between parsing and semantic problems:

| Error Type | Reporter Component | Example Test Case                             | Description                          |
|------------|--------------------|----------------------------------------------|------------------------------------|
| Syntax     | `TLAplusParser`    | `ETest5`                                     | Grammar violations, unknown tokens |
| Semantic   | `Generator`        | `ETest1`                                     | Type errors, unknown or misused identifiers |
| Level      | `ModuleNode`       | `Test213`                                    | Temporal level violations           |

All errors accumulate in the `Errors` instance within `SpecObj`, alongside rich metadata to support tooling diagnostics.

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/semantic/Errors.java:1-50](), [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest5.java:42-47](), [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest1.java:39-44]()

---

## Tool Integration

### SANY in External Tools

SANY is invoked by several TLA+ ecosystem components, notably the Toolbox IDE and TLC model checker. The following diagram relates SANY to its clients:

```mermaid
graph TB
    SANY["tla2sany.drivers.SANY.parse()"]

    ModuleParserLauncher["Toolbox ModuleParserLauncher"]
    SpecProcessor["TLC SpecProcessor"]

    IMarker["Eclipse IMarker System"]

    ModuleParserLauncher -->|Calls| SANY
    SpecProcessor -->|Calls| SANY

    ModuleParserLauncher -->|Maps Errors to Markers| IMarker
```

- The Toolbox uses `ModuleParserLauncher` to parse and semantically analyze modules through SANY, converting errors into Eclipse problem markers.
- TLC uses SANY to build semantic graphs before performing model checking.
- Both consumers rely on accurate error reporting and semantic graph construction from SANY.

Sources: [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java:124-163](), [tlatools/org.lamport.tla.tools/src/tla2sany/drivers/SANY.java:318-332]()

---

# References for detailed topics

- For a comprehensive explanation of the parsing internals, including the JavaCC-generated `TLAplusParser` and the parse tree structure `SyntaxTreeNode`, see the child page: [Parser Architecture](#3.1).
- To understand the semantic graph construction process, the role of `Generator`, symbol tables, and `ModuleNode`, consult: [Semantic Analysis and Code Generation](#3.2).
- For in-depth coverage of error message handling, standardized error codes, and exception mechanisms in SANY, please refer to: [Error Handling and Reporting](#3.3).

---

# Summary

SANY is an essential foundational component of the TLA+ toolchain, bridging raw TLA+ source text to a fully annotated semantic graph necessary for model checking, proof management, and IDE features. Its clear separation of parsing, semantic analysis, and error reporting phases enables modular development and integration with other tools in the TLA+ environment.

---

Sources:  
[tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java:37-195](),  
[tlatools/org.lamport.tlatools/src/tla2sany/semantic/Generator.java:39-82](),  
[tlatools/org.lamport.tlatools/src/tla2sany/semantic/ModuleNode.java:41-80](),  
[tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanySettings.java:30-90](),  
[tlatools/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java:124-163]()

---

# Page: Parser Architecture

# Parser Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/javacc/tla+.html](tlatools/org.lamport.tlatools/javacc/tla+.html)
- [tlatools/org.lamport.tlatools/javacc/tla+.jj](tlatools/org.lamport.tlatools/javacc/tla+.jj)
- [tlatools/org.lamport.tlatools/src/tla2sany/modanalyzer/ParseUnit.java](tlatools/org.lamport.tlatools/src/tla2sany/modanalyzer/ParseUnit.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/modanalyzer/SpecObj.java](tlatools/org.lamport.tlatools/src/tla2sany/modanalyzer/SpecObj.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/modanalyzer/SyntaxTreePrinter.java](tlatools/org.lamport.tlatools/src/tla2sany/modanalyzer/SyntaxTreePrinter.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/parser/SyntaxTreeNode.java](tlatools/org.lamport.tlatools/src/tla2sany/parser/SyntaxTreeNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/parser/TLAplusParser.java](tlatools/org.lamport.tlatools/src/tla2sany/parser/TLAplusParser.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/parser/TLAplusParserConstants.java](tlatools/org.lamport.tlatools/src/tla2sany/parser/TLAplusParserConstants.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/parser/TLAplusParserTokenManager.java](tlatools/org.lamport.tlatools/src/tla2sany/parser/TLAplusParserTokenManager.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/SymbolTable.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/SymbolTable.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/st/SyntaxTreeConstants.java](tlatools/org.lamport.tlatools/src/tla2sany/st/SyntaxTreeConstants.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/st/TreeNode.java](tlatools/org.lamport.tlatools/src/tla2sany/st/TreeNode.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ModelConfig.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ModelConfig.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ParameterizedSpecObj.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ParameterizedSpecObj.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Spec.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Spec.java)
- [tlatools/org.lamport.tlatools/test-model/PostConditionsTest.cfg](tlatools/org.lamport.tlatools/test-model/PostConditionsTest.cfg)
- [tlatools/org.lamport.tlatools/test-model/PostConditionsTest.tla](tlatools/org.lamport.tlatools/test-model/PostConditionsTest.tla)
- [tlatools/org.lamport.tlatools/test/pcal/parser/PlusCalParserOutputTranslator.java](tlatools/org.lamport.tlatools/test/pcal/parser/PlusCalParserOutputTranslator.java)
- [tlatools/org.lamport.tlatools/test/pcal/parser/PlusCalSyntaxCorpusTests.java](tlatools/org.lamport.tlatools/test/pcal/parser/PlusCalSyntaxCorpusTests.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/corpus/assume.txt](tlatools/org.lamport.tlatools/test/tla2sany/corpus/assume.txt)
- [tlatools/org.lamport.tlatools/test/tla2sany/corpus/functions.txt](tlatools/org.lamport.tlatools/test/tla2sany/corpus/functions.txt)
- [tlatools/org.lamport.tlatools/test/tla2sany/corpus/labels.txt](tlatools/org.lamport.tlatools/test/tla2sany/corpus/labels.txt)
- [tlatools/org.lamport.tlatools/test/tla2sany/corpus/modules.txt](tlatools/org.lamport.tlatools/test/tla2sany/corpus/modules.txt)
- [tlatools/org.lamport.tlatools/test/tla2sany/corpus/old_syntax.txt](tlatools/org.lamport.tlatools/test/tla2sany/corpus/old_syntax.txt)
- [tlatools/org.lamport.tlatools/test/tla2sany/corpus/records.txt](tlatools/org.lamport.tlatools/test/tla2sany/corpus/records.txt)
- [tlatools/org.lamport.tlatools/test/tla2sany/corpus/string.txt](tlatools/org.lamport.tlatools/test/tla2sany/corpus/string.txt)
- [tlatools/org.lamport.tlatools/test/tla2sany/parser/CanonicalOperatorTests.java](tlatools/org.lamport.tlatools/test/tla2sany/parser/CanonicalOperatorTests.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/parser/OperatorAssociativityTests.java](tlatools/org.lamport.tlatools/test/tla2sany/parser/OperatorAssociativityTests.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/parser/OperatorPrecedenceTests.java](tlatools/org.lamport.tlatools/test/tla2sany/parser/OperatorPrecedenceTests.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/parser/TlaPlusParserOutputTranslator.java](tlatools/org.lamport.tlatools/test/tla2sany/parser/TlaPlusParserOutputTranslator.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/parser/TlaPlusSyntaxCorpusTests.java](tlatools/org.lamport.tlatools/test/tla2sany/parser/TlaPlusSyntaxCorpusTests.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/TestBuiltInOperatorInitialization.java](tlatools/org.lamport.tlatools/test/tla2sany/semantic/TestBuiltInOperatorInitialization.java)
- [tlatools/org.lamport.tlatools/test/util/SyntaxCorpusFileParser.java](tlatools/org.lamport.tlatools/test/util/SyntaxCorpusFileParser.java)
- [tlatools/org.lamport.tlatools/test/util/SyntaxCorpusRunner.java](tlatools/org.lamport.tlatools/test/util/SyntaxCorpusRunner.java)

</details>



## Purpose and Scope

This page documents the architecture of the SANY parser, which forms the syntactic front-end for the TLA+ Tools repository. The parser translates TLA+ source code text into an abstract syntax tree structure (`SyntaxTreeNode`), laying the groundwork for subsequent semantic analysis phases.

The SANY parser is implemented using JavaCC, a parser generator that converts a formal grammar into executable Java code. This page details the key components involved in this lexical and syntactic processing, including:

- The JavaCC grammar and generated parser classes
- The internal representation of the concrete syntax tree nodes (`SyntaxTreeNode`)
- Management of parse units via `ParseUnit`
- Coordination of a specification-wide parse context in `SpecObj`
- The overall flow from source text input to the parse tree output

For semantic analysis details, see [Semantic Analysis and Code Generation](3.2). For error reporting mechanisms, see [Error Handling and Reporting](3.3).

---

## JavaCC Grammar and Parser Generation

SANY's parser is generated from the JavaCC grammar defined in the file:

- `tlatools/org.lamport.tlatools/javacc/tla+.jj` [1-187628]()

### Grammar File Overview

- **Lexical token definitions** encompass keywords, operators, and symbols [60-67]().
- **Syntactic productions** define rules for the full TLA+ syntax.
- **Embedded Java code**, placed inline in the grammar, constructs syntax tree nodes while parsing.
- **Parser configuration** options control the parser's behavior with parameters like `LOOKAHEAD=1`, `UNICODE_INPUT=true`, and more [79-87]().

The grammar file produces multiple Java classes as output via JavaCC:

- `TLAplusParser.java`: main parsing class [src/tla2sany/parser/TLAplusParser.java:16-150]()
- `TLAplusParserTokenManager.java`: lexical analyzer (token manager) [src/tla2sany/parser/TLAplusParserTokenManager.java:14-151]()
- `TLAplusParserConstants.java`: integer constants for token kinds
- `Token.java` and `ParseException.java`: token representation and parse errors

### Parser Generation Flow

```mermaid
graph TD
    Grammar["tla+.jj (JavaCC Grammar File)"]
    JavaCC["JavaCC Parser Generator"]
    
    Parser["TLAplusParser.java (Parser)"]
    TokenMgr["TLAplusParserTokenManager.java (Lexer)"]
    Constants["TLAplusParserConstants.java (Token Kinds)"]
    Token["Token.java (Token representation)"]
    ParseException["ParseException.java (Parsing Errors)"]
    
    Grammar -->|"Input" | JavaCC
    JavaCC -->|"Generates"| Parser
    JavaCC -->|"Generates"| TokenMgr
    JavaCC -->|"Generates"| Constants
    JavaCC -->|"Generates"| Token
    JavaCC -->|"Generates"| ParseException
    
    Parser -->|"Uses"| TokenMgr
    Parser -->|"Uses"| Constants
    TokenMgr -->|"Outputs"| Token
    Parser -->|"Throws"| ParseException
```

Sources: [tlatools/org.lamport.tlatools/javacc/tla+.jj:1-100](), [tlatools/org.lamport.tlatools/src/tla2sany/parser/TLAplusParser.java:1-150]()

---

## Generated Parser Components

### TLAplusParser Class

The main parser `TLAplusParser` [src/tla2sany/parser/TLAplusParser.java:16-150]() serves as the entry point to the syntactic analysis. Core responsibilities and members include:

| Component                    | Purpose                                    | Location                          |
|-----------------------------|--------------------------------------------|----------------------------------|
| `ParseTree`                 | Root of the constructed syntax tree.       | Line 43-46                       |
| `parse()`                   | Parses the input, returns success status.  | Line 73-120                     |
| `PErrors`                   | Collects parse errors found during parsing.| Line 63                        |
| `OperatorStack`             | Manages operator precedence during parse. | Line 65                        |
| `dependencyList`             | Keeps track of extended modules.           | Line 48                        |
| `mn`                        | Stores the parsed module's name.            | Line 50                        |
| `junctionListCtx`           | Context for bulleted list parsing.           | Line 67-71                    |

The `parse()` method wraps the top-level production `CompilationUnit()` and gracefully handles exceptions, pushing errors onto `PErrors`. The overall parse tree is a `SyntaxTreeNode` instance held in `ParseTree`.

### TLAplusParserTokenManager Class

The lexical scanner (`TLAplusParserTokenManager`) matches input characters to tokens based on the grammar's token specs, employing deterministic finite automata (DFA) to identify various TLA+ language elements [src/tla2sany/parser/TLAplusParserTokenManager.java:14-151]().

It tracks nested structures such as brackets and supports Unicode input. Tokens are linked into a chain to facilitate parser lookahead.

### Token Kinds and Constants

`TLAplusParserConstants.java` enumerates token kinds (keywords, operators, literals) with integer IDs [javacc/tla+.jj:60-67]().

Sources: [src/tla2sany/parser/TLAplusParser.java:1-150](), [src/tla2sany/parser/TLAplusParserTokenManager.java:1-151](), [javacc/tla+.jj:1-100]()

---

## Token Management and Lexical Analysis

### Token Structure and Lookahead

Tokens carry information:

- Kind (integer constant)
- Image (string text)
- Location (line and column info)

The parser uses methods like `getNextPreviewToken` to implement lookahead, ensuring tokens can be peeked without full consumption [TLAplusParser.java:131-138]().

### Disambiguation of Operator Definitions: `belchDEF()` Method

Since `==` can mark either an assignment to a variable or the start of an operator definition, the parser invokes a special lookahead scanner `belchDEF()` [TLAplusParser.java:152-315]().

This function scans ahead over tokens to locate the `==` that finalizes a left-hand side expression, inserting synthetic tokens (like `DEF`) and marking them for parser disambiguation, enabling correct parse tree construction.

### Overall Token Processing Flow

```mermaid
graph LR
    Source["TLA+ Source Code<br/>Character Stream"]
    TokenMgr["TLAplusParserTokenManager<br/>Lexical Analyzer (Lexer)"]
    
    TokenSeq["Token Sequence<br/>(Linked via 'next')"]
    
    BelchDEF["belchDEF() - Specialized Lookahead"]
    
    Parser["TLAplusParser<br/>Syntactic Analysis"]
    
    SyntaxTree["SyntaxTreeNode<br/>Parse Tree Root"]
    
    Source -->|"Read characters"| TokenMgr
    TokenMgr -->|"Emit tokens"| TokenSeq
    TokenSeq -->|"Scan for '==' tokens and insert markers"| BelchDEF
    BelchDEF -->|"Feeds tokens"| Parser
    Parser -->|"Builds"| SyntaxTree
```

Sources: [src/tla2sany/parser/TLAplusParser.java:152-315](), [src/tla2sany/parser/TLAplusParserTokenManager.java:1-151]()

---

## Syntax Tree Generation

### SyntaxTreeNode Structure

The concrete syntax tree nodes are instances of the `SyntaxTreeNode` class [src/tla2sany/parser/SyntaxTreeNode.java:44-96]().

Key features include:

- Two arrays of children nodes: `zero[]` (often holds optional `LOCAL` token nodes) and `one[]` (rest of children), allowing easy detection of optional presence [48-64]().

- `kind`: Integer token or node kind, discriminated from token kinds by distinct ranges [65-74]().

- `image`: The `UniqueString` token or node text [75-79]().

- `location[4]`: Stores starting and ending line and column numbers for good error reporting and tooling support [96-116]().

This flexible representation enables the parser to construct comprehensive syntax trees reflecting TLA+ source constructs.

### Tree Construction in Grammar

Each production rule in the JavaCC grammar constructs instances of `SyntaxTreeNode` using Java actions embedded inline. For example, the top-level `CompilationUnit()` produces a root `N_Module` node linking child subtree nodes representing module contents.

### Example Major Node Types

```mermaid
graph TD
    Module["N_Module (Root)"] 
    
    Extends["N_Extends (Module dependencies)"]
    Body["N_ModuleBody (Definitions)"]
    
    OpDef["N_OpDefinition (Operator Definitions)"]
    VariableDec["N_VariableDeclaration (VARIABLE)"]
    ConstDec["N_ConstantDeclaration (CONSTANT)"]
    
    OpApp["N_OpApplication (Operator Applications)"]
    
    Module --> Extends
    Module --> Body
    
    Body --> OpDef
    Body --> VariableDec
    Body --> ConstDec
    
    OpDef --> OpApp
```

Sources: [src/tla2sany/parser/SyntaxTreeNode.java:44-116](), [src/tla2sany/st/TreeNode.java:9-36](), [javacc/tla+.jj:31-64]()

---

## Parse Process Flow

### Entry Point and Parse Invocation

The `parse()` method on `TLAplusParser` is the main entry point, wrapping the call to the grammar's top-level production `CompilationUnit()`. It handles exceptions gracefully, recording errors in `PErrors` and returning `true` on success [src/tla2sany/parser/TLAplusParser.java:73-120]().

### Integration with ParseUnit and SpecObj

- **`ParseUnit`** represents the parse state of a single TLA+ file/module, managing its source stream, parse tree, and references to related modules [src/tla2sany/modanalyzer/ParseUnit.java:46-157]().

- It keeps track of timestamps to avoid unnecessary reparsing via `isLoaded()`.

- **`SpecObj`** collects information about the entire TLA+ specification parse, including the root module, all top-level and external modules, and error accumulators [src/tla2sany/modanalyzer/SpecObj.java:43-161]().

### Sequence Diagram of Parsing Invocation

```mermaid
sequenceDiagram
    participant SpecObj as "SpecObj"
    participant ParseUnit as "ParseUnit"
    participant Parser as "TLAplusParser"
    participant TokenMgr as "TLAplusParserTokenManager"
    
    SpecObj->>ParseUnit: parseFile()
    ParseUnit->>Parser: instantiate with source input stream
    ParseUnit->>Parser: parse()
    Parser->>Parser: invoke CompilationUnit()
    Parser->>TokenMgr: request tokens (getNextToken())
    TokenMgr-->>Parser: tokens
    Parser->>Parser: construct SyntaxTreeNode tree
    Parser-->>ParseUnit: parse success status
    ParseUnit-->>SpecObj: update parse tree
```

This workflow ensures that each file is parsed independently but integrated into a global spec structure through `SpecObj`.

Sources: [src/tla2sany/parser/TLAplusParser.java:73-120](), [src/tla2sany/modanalyzer/ParseUnit.java:50-157](), [src/tla2sany/modanalyzer/SpecObj.java:43-161]()

---

## Operator Precedence and Associativity Handling

TLA+ syntax includes complex operator precedence rules and associativity, which influence the parse tree shape.

- The `OperatorStack` in `TLAplusParser` manages precedence and associativity constraints dynamically during parsing [src/tla2sany/parser/TLAplusParser.java:65]().

- Tests in the repo verify these rules, such as evaluating correct binding of unary and binary operators [test/tla2sany/parser/OperatorPrecedenceTests.java:63-148](), [test/tla2sany/parser/OperatorAssociativityTests.java:87-105]()

---

## Error Reporting During Parsing

### Two Primary Error Handling Mechanisms

- Throwing a JavaCC-generated `ParseException` instantly halts parse and is used for unrecoverable syntax errors.

- Errors can also be pushed onto the `ParseErrors` stack (`PErrors`) allowing the parser to continue past minor issues and report all errors at once [javacc/tla+.jj:37-54]().

### Lexical Errors

- Lexical errors, such as unclosed comments or invalid tokens, are captured as `TokenMgrError` exceptions.

- The parser captures these and pushes a corresponding parse error with location details [src/tla2sany/parser/TLAplusParser.java:83-117]()

### Error Examples Logged

- EOF inside a comment block
- Unexpected tokens during parsing rules
- Syntax errors in operator definitions or modules

This error handling framework enables users to obtain precise feedback about syntactic correctness and error locations.

Sources: [javacc/tla+.jj:37-54](), [src/tla2sany/parser/TLAplusParser.java:83-117]()

---

# Summary Diagram: From Source Text to Parse Tree in SANY

```mermaid
graph TD
  Source["TLA+ Source Text"]
  InputStream["InputStream with Encoding"]
  SpecObj["SpecObj: Spec-wide context"]
  ParseUnit["ParseUnit: Single .tla file context"]
  TokenMgr["TLAplusParserTokenManager: Lexer"]
  BelchDEF["belchDEF() Lookahead & Disambiguation"]
  Parser["TLAplusParser: JavaCC Parser"]
  SyntaxTree["SyntaxTreeNode Parse Tree"]
  
  Source --> InputStream
  SpecObj --> ParseUnit
  ParseUnit -->|provides stream| TokenMgr
  TokenMgr -->|tokens| BelchDEF
  BelchDEF -->|token source| Parser
  Parser -->|build tree| SyntaxTree
  SyntaxTree -->|attached back to| ParseUnit
  ParseUnit -->|aggregated in| SpecObj
```

This diagram illustrates the relationships and data flows from raw TLA+ source text to the finalized parse tree representation within the SANY module.

---

# References and Sources

- `tlatools/org.lamport.tlatools/javacc/tla+.jj` [1-187628]()
- `tlatools/org.lamport.tlatools/src/tla2sany/parser/TLAplusParser.java` [16-150](), [73-120](), [152-315]()
- `tlatools/org.lamport.tlatools/src/tla2sany/parser/TLAplusParserTokenManager.java` [14-151]()
- `tlatools/org.lamport.tlatools/src/tla2sany/parser/SyntaxTreeNode.java` [44-116]()
- `tlatools/org.lamport.tlatools/src/tla2sany/modanalyzer/ParseUnit.java` [46-157]()
- `tlatools/org.lamport.tlatools/src/tla2sany/modanalyzer/SpecObj.java` [43-161]()
- `tlatools/org.lamport.tlatools/test/tla2sany/parser/OperatorPrecedenceTests.java` [63-148]()
- `tlatools/org.lamport.tlatools/test/tla2sany/parser/OperatorAssociativityTests.java` [87-105]()
- `tlatools/org.lamport.tlatools/javacc/tla+.jj` [37-54]()

---

This completes the detailed explanation of the TLA+ parser architecture within the SANY subsystem.

---

# Page: Semantic Analysis and Code Generation

# Semantic Analysis and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/APSubstInNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/APSubstInNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/AssumeNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/AssumeNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/AssumeProveNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/AssumeProveNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/AtNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/AtNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/BuiltInOperators.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/BuiltInOperators.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/Context.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/Context.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/DecimalNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/DecimalNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/DefStepNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/DefStepNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/FormalParamNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/FormalParamNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/Generator.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/Generator.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/InstanceNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/InstanceNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/LabelNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/LabelNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/LeafProofNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/LeafProofNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/LetInNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/LetInNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/LevelNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/LevelNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/ModuleNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/ModuleNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/NonLeafProofNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/NonLeafProofNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/OpApplNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/OpApplNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/OpDeclNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/OpDeclNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/OpDefNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/OpDefNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/SemanticNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/SemanticNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/SubstInNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/SubstInNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/ThmOrAssumpDefNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/ThmOrAssumpDefNode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/st/Location.java](tlatools/org.lamport.tlatools/src/tla2sany/st/Location.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/xml/XMLExporter.java](tlatools/org.lamport.tlatools/src/tla2sany/xml/XMLExporter.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/xml/XMLExporterExitCode.java](tlatools/org.lamport.tlatools/src/tla2sany/xml/XMLExporterExitCode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/xml/XMLExportingException.java](tlatools/org.lamport.tlatools/src/tla2sany/xml/XMLExportingException.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/xml/sany.xsd](tlatools/org.lamport.tlatools/src/tla2sany/xml/sany.xsd)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/Specs.java](tlatools/org.lamport.tlatools/src/tlc2/tool/Specs.java)
- [tlatools/org.lamport.tlatools/test-model/CaseOtherXml.tla](tlatools/org.lamport.tlatools/test-model/CaseOtherXml.tla)
- [tlatools/org.lamport.tlatools/test-model/Decimal.tla](tlatools/org.lamport.tlatools/test-model/Decimal.tla)
- [tlatools/org.lamport.tlatools/test-model/TLACommentStyles.tla](tlatools/org.lamport.tlatools/test-model/TLACommentStyles.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsTest.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsTest.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarning2Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarning2Test.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarning3Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarning3Test.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarningTest.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarningTest.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/st/LocationTest.java](tlatools/org.lamport.tlatools/test/tla2sany/st/LocationTest.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/xml/TestDecimalXMLExport.java](tlatools/org.lamport.tlatools/test/tla2sany/xml/TestDecimalXMLExport.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/xml/TestXMLExporterErrors.java](tlatools/org.lamport.tlatools/test/tla2sany/xml/TestXMLExporterErrors.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/xml/TestXMLExporterHelpText.java](tlatools/org.lamport.tlatools/test/tla2sany/xml/TestXMLExporterHelpText.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/xml/TestXMLExporterModule.java](tlatools/org.lamport.tlatools/test/tla2sany/xml/TestXMLExporterModule.java)

</details>



## Purpose and Scope

This page documents SANY's semantic analysis phase, which transforms the concrete syntax tree (CST) produced by the parser into a semantic graph (AST) suitable for further processing by TLC and other tools. The semantic analysis phase is implemented primarily by the `Generator` class [tla2sany/semantic/Generator.java:58-174] and occurs after successful parsing but before level checking.

For information about the parsing phase that precedes semantic analysis, see [Parser Architecture](#3.1). For information about error handling during semantic analysis, see [Error Handling and Reporting](#3.3).

---

## Semantic Analysis Pipeline

```mermaid
graph TB
    subgraph "Input: Parse Tree"
        ParseTree["ParseTree<br/>(SyntaxTreeNode)"]
        STN_NModule["SyntaxTreeNode<br/>N_Module"]
        STN_OpDef["SyntaxTreeNode<br/>N_OperatorDefinition"]
        STN_Tokens["SyntaxTreeNode<br/>Tokens & Operators"]
        ParseTree --> STN_NModule
        STN_NModule --> STN_OpDef
        STN_OpDef --> STN_Tokens
    end

    subgraph "Semantic Analysis Driver"
        SANY["SANY.frontEndSemanticAnalysis()"]
        SpecObj["SpecObj<br/>semanticAnalysisVector"]
        Generator["Generator<br/>generate(TreeNode)"]
        SANY --> SpecObj
        SpecObj --> Generator
    end

    subgraph "Symbol Management"
        SymbolTable["SymbolTable<br/>Context stack managing scopes"]
        Context["Context<br/>Symbol mappings"]
        EMT["ExternalModuleTable<br/>All parsed modules"]
        SymbolTable --> Context
        Generator --> SymbolTable
        Generator --> EMT
    end

    subgraph "Output: Semantic Graph"
        ModuleNode["ModuleNode<br/>Module definitions, contexts"]
        OpDefNode["OpDefNode<br/>Operator definitions"]
        OpApplNode["OpApplNode<br/>Operator applications"]
        ExprNode["ExprNode hierarchy<br/>Expressions"]
        ModuleNode --> OpDefNode
        OpDefNode --> OpApplNode
        OpApplNode --> ExprNode
    end

    ParseTree --> Generator
    Generator --> ModuleNode

    style Generator fill:#ffe1e1
    style SymbolTable fill:#e1f5ff
    style ModuleNode fill:#e1ffe1
```

**Sources:** [tla2sany/semantic/Generator.java:39-56](), [tla2sany/semantic/SemanticNode.java:38-57](), [tla2sany/semantic/ModuleNode.java:41-113]()

The semantic analysis pipeline works module-wise and in dependency order. It processes a parse tree into a semantic graph by resolving identifiers, constructing scopes, and building semantic nodes that represent TLA+ constructs. The semantic graph's root is a `ModuleNode`, containing definitions and declarations.

---

## Generator Class Architecture

The `Generator` class [tla2sany/semantic/Generator.java:58-174] is the core of semantic analysis. It converts `TreeNode` parse subtrees into semantic nodes (`SemanticNode` subclasses). The class maintains state such as symbol tables and module tables and performs constructs translations like operator definitions and applications.

### Main Data Structures and State

```mermaid
graph TB
    subgraph "Generator Runtime State"
        Generator["Generator"]

        subgraph "Symbol Management"
            symbolTable["symbolTable: SymbolTable<br/>Stack of Contexts managing scopes"]
            context["context: Context<br/>Current semantic context"]
        end

        subgraph "Module Management"
            moduleTable["moduleTable: ExternalModuleTable<br/>All semantic modules"]
        end
        
        subgraph "Error Handling"
            errors["errors: Errors<br/>Accumulates semantic errors"]
        end
        
        subgraph "Special Stacks & Helpers"
            excStack["excStack: Deque<OpApplNode><br/>Tracking EXCEPT operator applications"]
            excSpecStack["excSpecStack: Deque<OpApplNode><br/>Tracking EXCEPT expression specs"]
            functions["functions: Function<br/>Recursive function detection"]
        end
        
        Generator --> symbolTable
        Generator --> context
        Generator --> moduleTable
        Generator --> errors
        Generator --> excStack
        Generator --> excSpecStack
        Generator --> functions
    end

    subgraph "Helper Classes"
        GenID["GenID<br/>Generalized identifier (A!B(x)!C)"]
        Selector["Selector<br/>Navigation of subexpressions, ops and args"]
    end

    Generator -.uses.-> GenID
    Generator -.uses.-> Selector

    style Generator fill:#ffe1e1
    style symbolTable fill:#e1f5ff
```

**Sources:** [tla2sany/semantic/Generator.java:60-105](), [tla2sany/semantic/Generator.java:115-171]()

### Symbol Table and Context

The `symbolTable` represents a **stack of `Context` objects**, each mapping symbol names to `SymbolNode`s (definitions or declarations). It models scope nesting:

- All currently visible symbols are stored across stacked contexts.
- When entering constructs with local scope (e.g., LET expressions, quantifiers), new contexts are pushed onto the stack.
- When leaving scope, contexts are popped.
- Only one `Context` remains after processing a complete module.

The `context` field holds the currently active context during semantic generation.

**Sources:** [tla2sany/semantic/Generator.java:61-78](), [tla2sany/semantic/Context.java:43-60]()

### Module Table

The `moduleTable` (`ExternalModuleTable`) contains semantic graphs for **all modules** parsed, including dependencies. It enables resolving symbols derived from `EXTENDS` or `INSTANCE` statements.

---

## Semantic Graph Construction

The semantic graph is a structured tree of `SemanticNode` instances representing the semantics of TLA+ specs. It starts at a `ModuleNode` root and expands into definitions, declarations, expressions, and operator applications.

```mermaid
graph TB
    SemanticNode["SemanticNode<br/>Abstract base for all semantic nodes"]

    subgraph "Symbols"
        SymbolNode["SymbolNode<br/>Named entities"]
        ModuleNode["ModuleNode<br/>Module definition:<br/>context & members"]
        OpDefNode["OpDefNode<br/>User-defined or built-in operator<br/>definitions"]
        OpDeclNode["OpDeclNode<br/>CONSTANT/VARIABLE operator declarations"]
        FormalParamNode["FormalParamNode<br/>Operator parameters"]
    end

    subgraph "Expressions"
        ExprNode["ExprNode<br/>Expressions"]
        OpApplNode["OpApplNode<br/>Operator applications"]
        LetInNode["LetInNode<br/>LET-IN expressions"]
        SubstInNode["SubstInNode<br/>INSTANCE substitutions"]
    end

    subgraph "Proof & Assumptions"
        AssumeNode["AssumeNode<br/>ASSUME statements"]
        TheoremNode["TheoremNode<br/>THEOREM statements"]
        InstanceNode["InstanceNode<br/>INSTANCE statements"]
    end

    SemanticNode --> SymbolNode
    SemanticNode --> ExprNode
    SemanticNode --> AssumeNode
    SemanticNode --> TheoremNode
    SemanticNode --> InstanceNode

    SymbolNode --> ModuleNode
    SymbolNode --> OpDefNode
    SymbolNode --> OpDeclNode
    SymbolNode --> FormalParamNode

    ExprNode --> OpApplNode
    ExprNode --> LetInNode
    ExprNode --> SubstInNode

    style ModuleNode fill:#e1ffe1
    style OpDefNode fill:#ffe1e1
    style OpApplNode fill:#e1f5ff
```

**Sources:** [tla2sany/semantic/SemanticNode.java:38-57](), [tla2sany/semantic/ModuleNode.java:41-113](), [tla2sany/semantic/OpDefNode.java:58-178](), [tla2sany/semantic/OpApplNode.java:56-174]()

### ModuleNode

The `ModuleNode` encapsulates all semantic information of a parsed TLA+ module:

- Holds the **flat context** of known symbols (including built-ins, CONSTANT/VARIABLE declarations, extended and instantiated operators).
- Provides access to its definitions (`OpDefNode`s), constants, variables, assumptions, theorems, and inner modules.
- Maintains the order of declarations and dependencies.

This structure enables tools like TLC to access meaningful semantic details for verification.

**Sources:** [tla2sany/semantic/ModuleNode.java:41-113]()

### OpDefNode: Operator Definitions

`OpDefNode` distinguishes several kinds of operator representations [tla2sany/semantic/OpDefNode.java:59-178]:

| Kind                     | Description                                |
|--------------------------|--------------------------------------------|
| **ModuleInstanceKind**   | Module instantiation name (e.g., `M` in `M == INSTANCE ...`) |
| **UserDefinedOpKind**    | User-defined operator (e.g., `Foo(x) == expr`)         |
| **BuiltInKind**          | Built-in operators (e.g., `\cup`, `$Except`)         |
| **NumberedProofStepKind**| Numbered proof steps or assertions          |

Built-in operators represented as `OpDefNode` kinds handle syntactic sugar and complex constructs like record construction, tuples, and EXCEPT expressions by defining special operator symbols such as `$RcdConstructor` and `$Except`.

**Sources:** [tla2sany/semantic/OpDefNode.java:59-129]()

### OpApplNode: Operator Applications

`OpApplNode` instances represent all kinds of operator applications, including:

- Built-in and user-defined operators applied to operands.
- Quantifiers, choose expressions, and lambda abstractions with bound variables.
- Complex constructs like tuples, records, EXCEPTs, and function applications.

It maintains structures for bound symbols (formal parameters) with or without bounding sets and tracks the operator and argument expressions.

**Sources:** [tla2sany/semantic/OpApplNode.java:56-174]()

---

## Symbol Resolution and Scope Management

### Context

A `Context` manages a mapping of symbols (`UniqueString` names) to their semantics (`SymbolNode` instances). It is implemented as a linked list of `Pair` objects internally for efficient representation of symbol chains and allows merging contexts when combining modules or extending scopes.

An **initial global context** contains built-in operators and is shared across modules. It is initialized once and reinitialized per specification parse session.

Key features of `Context` include symbol lookup, addition, and iteration.

**Sources:** [tla2sany/semantic/Context.java:43-175]()

### SymbolTable

`SymbolTable` acts as a **stack of `Context` instances**, modeling nested scopes:

- New levels of scope push a new `Context`.
- Lookups search from the top of the stack downwards.
- Used by `Generator` during traversal of parse tree nodes that introduce new scopes (e.g., LET).

This layered structure enables lexical scoping and proper symbol resolution for nested constructs.

```mermaid
graph TB
    SymbolTable["SymbolTable"]

    subgraph "Context Stack"
        C_TOP["Context: LET scope<br/>(local variables)"]
        C_MID["Context: Module scope<br/>(OpDefs, constants, variables)"]
        C_BASE["Context: Built-ins<br/>(+, \\cup, etc.)"]

        C_TOP --> C_MID
        C_MID --> C_BASE
    end

    SymbolTable --> C_TOP
```

**Sources:** [tla2sany/semantic/Generator.java:61-78](), [tla2sany/semantic/Context.java:43-60]()

---

## Processing Module Dependencies and Recursion

### ExternalModuleTable

`ExternalModuleTable` maintains records of all semantic modules loaded during parsing, enabling symbol resolution across module boundaries (through `EXTENDS` and `INSTANCE`). Each `ModuleNode` is registered here, and the system uses this global registry for cross-module semantic analysis.

**Sources:** [tla2sany/semantic/Generator.java:80-81]()

### Recursive Function Detection

The `Generator` includes a nested `Function` class [tla2sany/semantic/Generator.java:115-171] to track recursive function definitions:

- Maintains a stack (`funcStack`) of `(UniqueString, OpApplNode)` pairs for functions currently being defined.
- The `recursionCheck` method detects if a function name reappears in the stack, indicating recursion.
- If recursion is detected, the operator kind is reset to `OP_rfs` (recursive function spec) to mark the node accordingly.

```mermaid
graph TD
    subgraph Recursive Function Detection
        FuncStack["funcStack: Deque<(UniqueString, OpApplNode)>"]

        NewFuncDef[/"New function definition"/] --> pushFunc["push(UniqueString, OpApplNode)"]
        pushFunc --> RecursionCheck["recursionCheck(UniqueString)"]
        RecursionCheck -- If recursive --> ResetOpKind["Reset operator kind to OP_rfs"]
        RecursionCheck -- Else --> Continue
        popFunc["pop()"] -.-> FuncStack
    end
```

**Sources:** [tla2sany/semantic/Generator.java:115-171]()

### EXCEPT Operator Stack Tracking

For correct construction and semantic analysis of EXCEPT expressions, the Generator maintains two stacks:

- `excStack`: Stack of `OpApplNode` representing the `$Except` operator applications.
- `excSpecStack`: Stack of `OpApplNode` representing the paired expressions (`$Pair`) used in EXCEPT specifications.

These stacks help manage the potentially nested and complex EXCEPT semantics during graph generation [tla2sany/semantic/Generator.java:86-93]().

---

## Context Handling in Semantic Analysis

The `Generator` initializes, pushes, and pops contexts as it traverses parse nodes:

- When generating a **module**, a fresh symbol table stack is created.
- When generating **operator definitions**, parameter and local definitions get new contexts.
- New contexts isolate symbols bound by quantifiers, LET, or INSTANCE substitutions.
- The final module context encapsulates all visible symbols.

This ensures semantic nodes have access to accurate symbol resolution environments.

---

## Semantic Linter and Warnings

While not detailed in the code excerpts above, SANY includes a **Linter** component running checks on the semantic graph after generation to detect semantic warnings such as unused definitions or suspicious constructs.

The linter uses the semantic graph nodes (`ModuleNode`, `OpDefNode`, etc.) and symbol tables to analyze properties of the TLA+ spec for improved user feedback.

---

## Code Generation: XML Export

After semantic analysis, the **XMLExporter** converts the semantic graph into XML for tooling and analysis [tla2sany/xml/XMLExporter.java:60-148].

### XML Export Pipeline

```mermaid
graph LR
    Modules["ExternalModuleTable<br/>Semantic modules"]
    XMLExporter["XMLExporter.specToXMLString(Modules)"]
    DOM["DOM Document<br/>W3C DOM model"]
    XMLOutput["Serialized XML"]
    
    Modules --> XMLExporter --> DOM --> XMLOutput
```

The exporter emits a semantically rich XML representation conforming to the `sany.xsd` schema [tla2sany/xml/sany.xsd:2-136] that includes:

- The root module name.
- A UID-indexed context table of all semantic definitions.
- The list of modules and their semantic nodes.

This enables integration with other tools and persistent storage of semantic info.

### XML Schema Overview

- `<modules>` root element contains:
  - `<RootModule>`: name of the outermost module.
  - `<context>`: definitions indexed by unique IDs.
  - `<ModuleNodeRef>`s: transitively included modules.

The schema carefully encapsulates all semantic information and identity for nodes.

**Sources:** [tla2sany/xml/XMLExporter.java:45-54](), [tla2sany/xml/XMLExporter.java:158-162](), [tla2sany/xml/sany.xsd:41-136]()

---

## Summary

This phase transforms the parsed concrete syntax tree into a structured semantic graph representing the full TLA+ module semantics. Key components:

- `Generator` builds the semantic graph using symbol tables and contexts managing symbol scopes.
- `ModuleNode`, `OpDefNode`, and `OpApplNode` model modules, operator definitions, and applications.
- `SymbolTable` stacks scopes; `Context` maps symbol names to definitions.
- Cross-module dependencies managed with `ExternalModuleTable`.
- Recursion detection and EXCEPT operator tracking handled during generation.
- The semantic graph is exported as XML via `XMLExporter` validated against a detailed schema.

This foundation enables TLC and associated tools to operate on semantically meaningful TLA+ specifications.

---

**Sources:**

- [tla2sany/semantic/Generator.java:58-174]()
- [tla2sany/semantic/SemanticNode.java:38-57]()
- [tla2sany/semantic/ModuleNode.java:41-113]()
- [tla2sany/semantic/OpDefNode.java:58-178]()
- [tla2sany/semantic/OpApplNode.java:56-174]()
- [tla2sany/semantic/Context.java:43-175]()
- [tla2sany/xml/XMLExporter.java:60-148]()
- [tla2sany/xml/sany.xsd:2-136]()

---

# Page: Error Handling and Reporting

# Error Handling and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/module-coverage-statistics.md](docs/module-coverage-statistics.md)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/ErrorCode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/ErrorCode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/Errors.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/Errors.java)
- [tlatools/org.lamport.tlatools/src/tlc2/output/EC.java](tlatools/org.lamport.tlatools/src/tlc2/output/EC.java)
- [tlatools/org.lamport.tlatools/src/tlc2/output/MP.java](tlatools/org.lamport.tlatools/src/tlc2/output/MP.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModelCreator.java](tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModelCreator.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/fp/MemFPSet.java](tlatools/org.lamport.tlatools/src/tlc2/tool/fp/MemFPSet.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/SpecProcessor.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/SpecProcessor.java)
- [tlatools/org.lamport.tlatools/src/tlc2/util/statistics/CountDistinct.java](tlatools/org.lamport.tlatools/src/tlc2/util/statistics/CountDistinct.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/api/SANYFrontend.java](tlatools/org.lamport.tlatools/test/tla2sany/api/SANYFrontend.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/drivers/WarningControlTest.java](tlatools/org.lamport.tlatools/test/tla2sany/drivers/WarningControlTest.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/output/RecordedSanyOutput.java](tlatools/org.lamport.tlatools/test/tla2sany/output/RecordedSanyOutput.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/parser/ParseErrorTests.java](tlatools/org.lamport.tlatools/test/tla2sany/parser/ParseErrorTests.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/SemanticCorpusTests.java](tlatools/org.lamport.tlatools/test/tla2sany/semantic/SemanticCorpusTests.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/SemanticErrorCorpusTests.java](tlatools/org.lamport.tlatools/test/tla2sany/semantic/SemanticErrorCorpusTests.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/TestErrors.java](tlatools/org.lamport.tlatools/test/tla2sany/semantic/TestErrors.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/ProofsTest.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/ProofsTest.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4802_Pre_Test.cfg](tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4802_Pre_Test.cfg)
- [tlatools/org.lamport.tlatools/test/tlc2/output/SpecTraceExpressionWriterTest.java](tlatools/org.lamport.tlatools/test/tlc2/output/SpecTraceExpressionWriterTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/output/WarningControlTest.java](tlatools/org.lamport.tlatools/test/tlc2/output/WarningControlTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/ElevatedSanyWarning.java](tlatools/org.lamport.tlatools/test/tlc2/tool/ElevatedSanyWarning.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailActionTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailActionTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailMixedTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailMixedTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailNoTransTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailNoTransTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailStateTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleFailStateTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/PossibleTest.java)

</details>



## Purpose and Scope

This page documents the standardized error reporting system used across the TLA+ tools, specifically focusing on the **MP (Message Printer)** and **EC (Error Codes)** infrastructure used by TLC, and the **Errors** accumulation system used by SANY. These systems provide a unified way to identify, categorize, and report issues during parsing, semantic analysis, and model checking.

---

## Error Handling Architecture

The codebase utilizes two primary systems for error management:

1. **SANY Errors System**: An accumulation-based logging system that collects errors during the parsing and semantic analysis phases without immediately halting execution, enabling comprehensive error reporting.

2. **TLC MP/EC System**: A message resolution and standardized error reporting system that maps numeric error codes to parameterized, human-readable templates, used primarily during model checking runtime.

### High-Level Data Flow

```mermaid
graph TD
    subgraph "SANY Front-End"
        SpecObj["SpecObj"]
        SANY_Errors["Errors Object"]
        SanyExit["SanyExitCode"]
    end

    subgraph "TLC Back-End"
        EC["EC (Error Codes)"]
        MP["MP (Message Printer)"]
        Assert["util.Assert"]
    end

    SpecObj -->|contains| SANY_Errors
    SANY_Errors -->|reported via| SanyExit

    Assert -->|calls| MP
    MP -->|resolves| EC
    MP -->|outputs to| ToolIO["util.ToolIO"]
```

This architecture cleanly separates concerns. SANY accumulates errors and warnings during front-end parsing and semantic checking, while TLC uses the MP/EC system for runtime error reporting.

**Sources:**  
[tla2sany/modanalyzer/SpecObj.java:104-110](),  
[tlc2/output/MP.java:28-34](),  
[tla2sany/drivers/SanyExitCode.java:1-50]()

---

## SANY: Error Accumulation and Status

SANY (Semantic Analyzer) collects errors and warnings in an `Errors` object associated with a `SpecObj`. This allows semantic checking to continue to gather more errors without immediate termination.

### The `Errors` and `ErrorDetails` Classes

- **ErrorDetails**: Immutable data structure pairing an `ErrorCode`, a spec `Location`, a message format string, and parameters, representing a single error or warning.  
- **Errors**: Maintains a list of `ErrorDetails`. Provides methods to add messages, filter by error level, query success/failure, and format messages.

| Method                      | Description |
|-----------------------------|-------------|
| `addMessage(ErrorCode, Location, String, Object...)` | Appends a unique `ErrorDetails` to the log; optionally throws an `AbortException` for fatal errors. Convenient for fluent error reporting. [tla2sany/semantic/Errors.java:151-159]() |
| `isFailure()`               | Returns true if any error-level messages have been recorded. [tla2sany/semantic/Errors.java:181-183]() |
| `getMessagesOfLevel(ErrorLevel)` | Retrieves all messages of a specific severity level (e.g., ERROR, WARNING). [tla2sany/semantic/Errors.java:106-110]() |
| `getWarnings()` / `getErrors()`| Returns warnings or errors as an array of formatted strings. |

### Example

```java
Errors errors = new Errors();
errors.addMessage(ErrorCode.SYMBOL_UNDEFINED, someLocation, "Symbol %s is not defined", symbolName);

if (errors.isFailure()) {
  // Handle failure or report errors.
  System.err.println(errors.toString());
}
```

### SANY Exit Mapping

The execution of SANY returns a `SanyExitCode` which summarizes the outcome based on error accumulation:

| Exit Code                         | Meaning                                                |
|----------------------------------|--------------------------------------------------------|
| `OK`                             | No errors detected; warnings may exist.               |
| `SYNTAX_ERROR`                   | Syntax parsing failed during the JavaCC phase.        |
| `SEMANTIC_ERROR`                 | Semantic analysis or level checking failed.           |

The SANY driver checks `Errors` after each processing phase and returns the highest severity exit code accordingly.

**Sources:**  
[tla2sany/semantic/Errors.java:39-159](),  
[tla2sany/drivers/SANY.java:142-175](),  
[tla2sany/modanalyzer/SpecObj.java:104-113]()

---

## TLC: The MP and EC System

TLC employs a **standardized error reporting system** defined by:

- **EC (Error Codes)**: A large interface defining integer constants, each representing a specific error or warning scenario.  
- **MP (Message Printer)**: A class that resolves these numeric codes into human-readable message templates with optional parameter substitution.

### Error Codes (`EC` Interface)

- The interface `tlc2.output.EC` declares thousands of constants for error categories including general errors, system failures, model-specific errors, and invariant violations.
- Instead of hardcoding messages, TLC uses these codes to enable localization, IDE integration, and consistent error handling.

| Error Code Example                | Description                                      |
|---------------------------------|-------------------------------------------------|
| `EC.GENERAL` (1000)             | General error.                                  |
| `EC.TLC_INVARIANT_VIOLATED_BEHAVIOR` (2110) | Invariant violated in behavior.                 |
| `EC.SYSTEM_OUT_OF_MEMORY` (1001)| System ran out of memory.                        |

### Message Printer (`MP` Class)

- Resolves an integer error code to a message template string.
- Supports parameter placeholders like `%1%`, `%2%`, etc., which are replaced by runtime values for contextual messages.
- Centralizes all formatted messages for maintainability.

#### Typical Usage Flow:

1. A failure occurs (e.g., invariant violation).
2. Code calls `Assert.fail(EC.SOME_ERROR_CODE, params)`.
3. `MP.getMessage(code, params)` resolves the corresponding error string.
4. The parsed message is output to the user console or log through `ToolIO`.

### Entity Association Diagram

```mermaid
classDiagram
    class EC {
        <<interface>>
        +int TLC_DEADLOCK_REACHED
        +int SYSTEM_STACK_OVERFLOW
    }
    class MP {
        +getMessage(int code, String[] params)
        +printError(int code, String[] params)
    }
    class Assert {
        +fail(int code, String[] params)
    }

    Assert ..> MP : uses to format failure
    MP ..> EC : resolves constants from
```

### Message Resolution Example

```java
switch(code) {
  case EC.TLC_INVARIANT_VIOLATED_INITIAL:
    b.append("Invariant %1% is violated by the initial state");
    break;
  case EC.TLC_DEADLOCK_REACHED:
    b.append("Deadlock has been reached in the state space");
    break;
  // ...
}
```

**Sources:**  
[tlc2/output/MP.java:85-342](),  
[tlc2/output/EC.java:1-352](),  
[util/Assert.java:1-50]()

---

## Standardized Reporting Flow

The combined workflow for error reporting integrates SANY and TLC components:

```mermaid
flowchart TD
    subgraph SANY_Processing
        StartSANY["Start Parsing"]
        AccumulateErrors["Accumulate Errors (Errors Object)"]
        CheckErrorState["Check Errors for Exit"]
    end

    subgraph TLC_Runtime
        DetectError["Detect Failure (e.g. Invariant)"]
        CallAssertFail["Call Assert.fail(EC_CODE, params)"]
        MPResolve["MP.getMessage(EC_CODE, params)"]
        OutputMessage["Output to console/log"]
    end

    StartSANY --> AccumulateErrors --> CheckErrorState -->|Exit code based on errors| EndSANY["End Parsing"]
    DetectError --> CallAssertFail --> MPResolve --> OutputMessage --> TLCTerminate["Terminate or Continue"]
```

- SANY's Errors object accumulates and summarizes errors.
- TLC uses strongly-typed error codes and message templates to enforce uniform message formatting.
- The MP class separates message contents from code logic, enabling consistent error reporting.

**Sources:**  
[tla2sany/semantic/Errors.java:151-159](),  
[tlc2/output/MP.java:32-50]()

---

## SanySettings and Error Control

The `SanySettings` class allows users of the SANY API (such as the Toolbox IDE or custom frontends) to configure error reporting policies:

- **Strict Error Codes (`doStrictErrorCodes`)**: If enabled, SANY returns specific error codes instead of a generic failure state, improving integration with other tools.  
- **Message Suppression (`suppressedCodes`)**: A set of `ErrorCode`s for which reporting is suppressed, silencing less important warnings or errors.  
- **Promotion of Warnings (`messagesAsErrorCodes`)**: A set of warnings promoted to errors, causing stricter failure criteria.

### Relationship Diagram

```mermaid
graph LR
    SanySettings["SanySettings"]
    SANY_Driver["SANY Driver"]
    ErrorsLog["Errors Log"]

    SanySettings -->|configures| SANY_Driver
    SANY_Driver -->|filters messages according to| ErrorsLog
    ErrorsLog -->|observes suppression and elevation rules defined in| SanySettings
```

These settings allow flexible user control over error handling during specification processing.

**Sources:**  
[tla2sany/drivers/SanySettings.java:34-170](),  
[tla2sany/drivers/SANY.java:129-138]()

---

## Testing Error Reporting

Both SANY and TLC error handling are tested thoroughly.

### SANY Semantic Error Corpus Tests

- A parameterized JUnit test `SemanticErrorCorpusTests` executes parsing on `.tla` files designed to trigger specific errors.
- Error codes are encoded in filenames (e.g., `E4200_Test.tla` for error code 4200).
- The test asserts that the expected error code is present in the error log after parsing.  
- Ensures error codes and messages remain stable and cover regressions.

### Errors Unit Testing

- `TestErrors` verifies the `Errors` class mechanisms for collecting, categorizing, and formatting error and warning messages.
- Checks that message filtering by severity, idempotency, and string output behave as expected.

**Sources:**  
[test/tla2sany/semantic/SemanticErrorCorpusTests.java:65-137](),  
[test/tla2sany/semantic/TestErrors.java:38-135]()

---

# Summary

| System / Concept       | Description                                 | Key Classes / Interfaces          | Source Files / Lines                    |
|-----------------------|---------------------------------------------|---------------------------------|---------------------------------------|
| SANY Error Accumulation | Collects errors/warnings without aborting   | `Errors`, `ErrorDetails`, `ErrorCode` | `tla2sany/semantic/Errors.java:39-159`, `ErrorCode.java` |
| SANY Exit Status       | Maps error logs to standardized exit codes  | `SanyExitCode`                   | `tla2sany/drivers/SanyExitCode.java` |
| TLC Error Codes        | Numeric constants representing error types  | `EC`                            | `tlc2/output/EC.java:1-352`           |
| TLC Message Printer    | Maps codes to parameterized, localized messages | `MP`                            | `tlc2/output/MP.java:85-342`          |
| Assert Integration     | Calls `MP` for fail messages                  | `Assert`                        | `util/Assert.java`                    |
| Error Configuration    | Allows suppression/promotion of messages     | `SanySettings`                  | `tla2sany/drivers/SanySettings.java` |
| Testing                | Tests for error codes, message formatting    | `SemanticErrorCorpusTests`, `TestErrors` | `test/tla2sany/semantic/*.java`       |

This layered error reporting system provides a robust, maintainable, and consistent framework for error detection, reporting, and user feedback throughout the TLA+ toolchain.

---

**End of Page**

---

# Page: TLA+ Toolbox

# TLA+ Toolbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [general/docs/changelogs/ch1_8_0.md](general/docs/changelogs/ch1_8_0.md)
- [general/docs/changelogs/gh-1_8_0.jq](general/docs/changelogs/gh-1_8_0.jq)
- [general/docs/done.txt](general/docs/done.txt)
- [general/docs/roadmap.txt](general/docs/roadmap.txt)
- [general/docs/todo.txt](general/docs/todo.txt)
- [pom.xml](pom.xml)
- [toolbox/org.lamport.tla.toolbox.doc/META-INF/MANIFEST.MF](toolbox/org.lamport.tla.toolbox.doc/META-INF/MANIFEST.MF)
- [toolbox/org.lamport.tla.toolbox.doc/pom.xml](toolbox/org.lamport.tla.toolbox.doc/pom.xml)
- [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml](toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml)
- [toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml](toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml)
- [toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip](toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip)
- [toolbox/org.lamport.tla.toolbox.p2repository/category.xml](toolbox/org.lamport.tla.toolbox.p2repository/category.xml)
- [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target](toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target)
- [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product](toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product)
- [toolbox/org.lamport.tla.toolbox.product.product/pom.xml](toolbox/org.lamport.tla.toolbox.product.product/pom.xml)
- [toolbox/org.lamport.tla.toolbox.product.standalone/plugin.xml](toolbox/org.lamport.tla.toolbox.product.standalone/plugin.xml)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/preferences/AutomaticUpdatesPreferencePage.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/preferences/AutomaticUpdatesPreferencePage.java)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ui/intro/ToolboxIntroPart.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ui/intro/ToolboxIntroPart.java)
- [toolbox/org.lamport.tla.toolbox.product.uitest/pom.xml](toolbox/org.lamport.tla.toolbox.product.uitest/pom.xml)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java)
- [toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF](toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF)

</details>



The TLA+ Toolbox is an Integrated Development Environment (IDE) built on the Eclipse Rich Client Platform (RCP) designed to support the development, analysis, and verification of TLA+ specifications. It tightly integrates core TLA+ tools—namely, the SANY parser, TLC model checker, PlusCal algorithm translator, and TLATeX typesetter—into a cohesive and user-friendly interface.

This page provides a high-level overview of the Toolbox, its key architectural aspects, and main functional components. Detailed technical explanations and implementation specifics are available in dedicated child pages.

## Overview

The Toolbox simplifies TLA+ toolchain usage by embedding command-line tools within an Eclipse-based GUI, facilitating editing, model configuration, and execution flow management. The Toolbox codebase is structured as a Maven multi-module project located primarily in the `toolbox/` directory, which houses all IDE-specific components, while core tools TLC and SANY reside under `tlatools/` [pom.xml:30-68]().

The diagram below shows the interaction between the Toolbox and core TLA+ tools in code terms:

```mermaid
graph TD
    User["User"]
    ToolboxApp["org.lamport.tla.toolbox (Base)"]
    Editor["org.lamport.tla.toolbox.editor.basic"]
    TLCUI["org.lamport.tla.toolbox.tool.tlc.ui"]
    TLCCore["tlatools/org.lamport.tlatools (TLC core)"]
    SANY["tlatools/org.lamport.tlatools (SANY parser)"]
    PlusCal["toolbox/org.lamport.tla.toolbox.editor.basic/PlusCal translator"]

    User --> ToolboxApp
    ToolboxApp --> Editor
    ToolboxApp --> TLCUI
    TLCUI --> TLCCore
    Editor --> SANY
    Editor --> PlusCal
```

Sources:  
- `pom.xml:30-68`  
- `toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:4-44`  
- `general/docs/roadmap.txt:32-36`

## Toolbox Architecture

The Toolbox is built atop Eclipse RCP, leveraging its extensible plugin system, window management, and update infrastructure.

Key architectural highlights include:

- **Eclipse RCP Foundation:** The core application lifecycle and UI framework are managed through standard Eclipse RCP classes, notably `ApplicationWorkbenchWindowAdvisor` which configures the main window size, status line, and registers listeners for drag-and-drop support [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java:22-99]().  
- **Target Platform:** Dependencies and Eclipse bundle versions are pinned via the `TLAToolbox.target` target platform definition file. This file also declares inclusion of key third-party features like PDF4Eclipse and the JustJ JRE bundle to ensure a consistent runtime environment [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:3-53]().  
- **Welcome Screen:** The `ToolboxIntroPart` class implements a customized introductory screen displayed on startup, including branding and a deprecated maintenance warning to inform users of the Toolbox status [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ui/intro/ToolboxIntroPart.java:81-255]().  
- **Automatic Updates:** Toolbox supports automatic update checking and installation using Eclipse's p2 update mechanism, configured through preference pages and update site URLs hosted by INRIA and GitHub [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:94-97]().  
- **Bundled JRE:** To ensure platform consistency, a Java Runtime Environment is bundled via the JustJ project, eliminating dependencies on user-installed JREs and simplifying launch configuration [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:49-50]().

For detailed architectural design, module interactions, and UI framework internals, see [Toolbox Architecture](#4.1).

Sources:  
- `toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java:22-99`  
- `toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:3-53`  
- `toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:94-97`  
- `toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ui/intro/ToolboxIntroPart.java:81-255`

## TLA+ Editor

The TLA+ Editor is specialized for `.tla` files, providing rich editing capabilities tailored to the TLA+ language syntax and semantics.

Important features include:

- **Syntax Highlighting and Parsing:** Implemented as part of the `org.lamport.tla.toolbox.editor.basic` plugin, it leverages incremental parsing via the `ModuleParserLauncher` to underline syntax errors and manage parse state [pom.xml:40]().  
- **Navigation and Hyperlinks:** The `TLAHyperlinkDetector` enables navigation to definitions and operator declarations within modules and imported files, facilitating code comprehension and exploration [general/docs/roadmap.txt:140-142]().  
- **Open Declaration and Usage:** Actions like `OpenDeclarationAction` and `ShowUsesHandler` provide quick and contextual access to operator declarations and their usage locations within the project.  
- **Unicode Conversion:** The editor supports rendering of Unicode symbols, improving readability of mathematical operators in the spec files.  
- **PlusCal Integration:** The editor also integrates the PlusCal-to-TLA+ translator, providing syntax support and translation capabilities for embedded PlusCal algorithms [general/docs/roadmap.txt:123-125]().  

For comprehensive details on editor components, parsing, and customizations, see [TLA+ Editor](#4.2).

Sources:  
- `pom.xml:40`  
- `general/docs/roadmap.txt:140-142,123-125`

## Model Editor and Configuration

The Model Editor handles the creation and management of TLC "models," which instantiate and parameterize a TLA+ specification for model checking or simulation.

Key components include:

- **Multi-Page Interface:** The editor itself is composed of multiple pages—`MainModelPage`, `AdvancedModelPage`, and `ResultPage`—which collectively present model constants, TLC options, and verification results [general/docs/roadmap.txt:21-25]().  
- **Assignment Objects and Wizards:** The user can create and edit assignments such as constant instantiations and definition overrides. Wizards assist in constructing these assignments and validating their correctness before launching TLC.  
- **Validation:** Upon changes, the model editor triggers validation checks to ensure the model is consistent with the current spec and its constants have assigned values [general/docs/roadmap.txt:27-30]().  
- **Execution Integration:** TLC is launched as an external process encapsulated by `TLCProcessJob`, which manages lifecycle, output streaming, and error parsing [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java:1-1]().  

For in-depth discussion of model editing widgets, validation logic, and launch coordination, see [Model Editor and Configuration](#4.3).

Sources:  
- `general/docs/roadmap.txt:21-25,27-30`  
- `toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java:1-1`

## Specification Lifecycle Management

The Toolbox supports a managed lifecycle for TLA+ specifications, tracking their state from creation through parsing, checking, and execution.

Highlights:

- **Extension Point:** The `SpecLifecycleParticipant` interface provides hooks for components to respond to spec lifecycle events (open, close, parse) [general/docs/roadmap.txt:32-36]().  
- **Change Detection:** File changes are monitored using `IResourceDeltaVisitor`, which triggers reparsing and UI updates when the underlying spec files are modified externally [general/docs/roadmap.txt:40-42]().  
- **Status Reporting:** The `ParseStatusContributionItem` updates the workbench status bar to show parse success or failure, integrating with error markers and views [general/docs/roadmap.txt:46-48]().  
- **Preference Management:** Constants and preferences for the spec lifecycle and parsing process are defined by `IXPreferenceConstants`, ensuring consistent configuration and saved settings across sessions [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:42-42]().  

For comprehensive workflows and extension usage, see [Specification Lifecycle Management](#4.4).

Sources:  
- `general/docs/roadmap.txt:32-42,46-48`  
- `toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:42-42`

## Build and Release System

The Toolbox build and release infrastructure is based on a hybrid Maven + Tycho system that produces Eclipse plug-in products, with additional Ant scripts used for standalone tooling.

Architecture overview:

```mermaid
graph LR
    Maven["Apache Maven (with Tycho)"]
    ProductConfig["Product Configuration (standalone.product)"]
    P2Repo["P2 Update Repository"]
    PlatformZips["Platform ZIP Distributions (.zip, .tar.gz)"]
    
    Maven --> ProductConfig
    ProductConfig --> PlatformZips
    Maven --> P2Repo
```

- **Multi-Platform Support:** The build produces platform-specific binaries for Windows, Linux, and macOS, using Eclipse product export wizards and Tycho packaging [general/docs/microsoft-release.txt:99-104]().  
- **Automatic Signing and Notarization:** The CI pipeline executes signing of Windows and Linux binaries (using Comodo certificates) and macOS notarization for distribution security [pom.xml:147-171](), [general/docs/microsoft-release.txt:77-109]().  
- **Release Artifacts:** Packed archives and update-site p2 repositories are generated for public distribution through GitHub Releases and INRIA servers.  
- **Testing Integration:** Includes JUnit test suites and RCPTT UI tests executed via Maven and Ant to validate build health and UI functionality.

For extensive build details and instructions, see [Build and Release System](#5).

Sources:  
- `pom.xml:147-171`  
- `general/docs/microsoft-release.txt:77-109`  

---

This page provides a structured, conceptual view of the TLA+ Toolbox as an IDE and integrated environment. For focused deep dives, please consult the following child pages:

- [Toolbox Architecture](#4.1)  
- [TLA+ Editor](#4.2)  
- [Model Editor and Configuration](#4.3)  
- [Specification Lifecycle Management](#4.4)

---

# Page: Toolbox Architecture

# Toolbox Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [general/docs/changelogs/ch1_8_0.md](general/docs/changelogs/ch1_8_0.md)
- [general/docs/changelogs/gh-1_8_0.jq](general/docs/changelogs/gh-1_8_0.jq)
- [pom.xml](pom.xml)
- [toolbox/org.lamport.tla.toolbox.doc/META-INF/MANIFEST.MF](toolbox/org.lamport.tla.toolbox.doc/META-INF/MANIFEST.MF)
- [toolbox/org.lamport.tla.toolbox.doc/pom.xml](toolbox/org.lamport.tla.toolbox.doc/pom.xml)
- [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml](toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml)
- [toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml](toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml)
- [toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip](toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip)
- [toolbox/org.lamport.tla.toolbox.p2repository/category.xml](toolbox/org.lamport.tla.toolbox.p2repository/category.xml)
- [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target](toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target)
- [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product](toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product)
- [toolbox/org.lamport.tla.toolbox.product.product/pom.xml](toolbox/org.lamport.tla.toolbox.product.product/pom.xml)
- [toolbox/org.lamport.tla.toolbox.product.standalone/plugin.xml](toolbox/org.lamport.tla.toolbox.product.standalone/plugin.xml)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/preferences/AutomaticUpdatesPreferencePage.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/preferences/AutomaticUpdatesPreferencePage.java)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ui/intro/ToolboxIntroPart.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ui/intro/ToolboxIntroPart.java)
- [toolbox/org.lamport.tla.toolbox.product.uitest/pom.xml](toolbox/org.lamport.tla.toolbox.product.uitest/pom.xml)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java)
- [toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF](toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF)

</details>



This page documents the Eclipse RCP-based architecture of the TLA+ Toolbox IDE. It covers the product definition, target platform configuration, application lifecycle management, welcome screen, automatic update mechanism, and JustJ JRE bundling. For information about the TLA+ Editor and specification management, see [TLA+ Editor](#4.2). For model configuration and TLC integration, see [Model Editor and Configuration](#4.3).

## Overview

The TLA+ Toolbox is built on the Eclipse Rich Client Platform (RCP). It provides an integrated development environment for writing TLA+ specifications, configuring and running TLC model checks, and integrating with the TLAPS proof system. The Toolbox uses Eclipse's extension point mechanism to integrate various features and tools, and bundles a complete Java runtime environment (JustJ JRE 17) to ensure consistent execution across platforms.

The architecture follows Eclipse RCP conventions: a product definition references features, which contain bundles (plugins), and the application is configured through extension points declared in `plugin.xml` files.

## Eclipse RCP Foundation and Product Definition

The Toolbox is defined as an Eclipse product in the file [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:1-106](). This XML file specifies:

- The application entry point: `org.lamport.tla.toolbox.application`.
- The initial window images for splash and icons.
- The features included, such as the `org.lamport.tla.toolbox.feature.standalone` top-level feature and the `org.eclipse.justj.openjdk.hotspot.jre.full` feature for the bundled JRE.
- Update repositories for automatic updates.
- Preferred JVM execution parameters including the required Java version 17.
- The intro (welcome screen) part: `org.lamport.tla.toolbox.product.standalone.intro`.
- Launcher arguments and VM arguments (e.g., max heap size, workspace location).

### Code-to-System Mapping: Product Structure

The following diagram represents the high-level organization of the product definition in relation to included features and the application entry point:

```mermaid
graph TB
    Product["org.lamport.tla.toolbox.product.product<br/>(Product Definition)"]
    Application["org.lamport.tla.toolbox.application<br/>(Application Entry Point)"]
    StandaloneFeature["org.lamport.tla.toolbox.feature.standalone<br/>(Top-level Feature)"]
    JustJFeature["org.eclipse.justj.openjdk.hotspot.jre.full<br/>(Bundled JRE Feature)"]
    
    BaseFeature["org.lamport.tla.toolbox.feature.base"]
    EditorFeature["org.lamport.tla.toolbox.feature.editor"]
    TLCFeature["org.lamport.tla.toolbox.feature.tlc"]
    ProverFeature["org.lamport.tla.toolbox.feature.prover"]
    BrandingFeature["org.lamport.tla.toolbox.feature.branding"]
    
    Product -->|references| Application
    Product -->|includes| StandaloneFeature
    Product -->|bundles| JustJFeature
    
    StandaloneFeature -->|includes| BaseFeature
    StandaloneFeature -->|includes| EditorFeature
    StandaloneFeature -->|includes| TLCFeature
    StandaloneFeature -->|includes| ProverFeature
    StandaloneFeature -->|includes| BrandingFeature
```

### Product Configuration Properties

Relevant properties and configurations from the product file are:

| Property           | Value                               | Purpose                                          |
|--------------------|-----------------------------------|-------------------------------------------------|
| `version`          | `1.8.0.qualifier`                  | Product version synchronized with Maven [pom.xml:112]() |
| `application`      | `org.lamport.tla.toolbox.application` | Main application entry point                     |
| `intro`            | `org.lamport.tla.toolbox.product.standalone.intro` | Welcome screen intro part                         |
| `windowImages`     | Various sizes of `tla_launch_check_wiz_*.png` | Window icons and splash images                   |
| VM arguments       | `-Xmx1024m`, `-Dosgi.instance.area.default=@user.home/.tlaplus/`, `-Dosgi.clean=true`, `-Dosgi.requiredJavaVersion=17.0` | Heap size, workspace location, clean OSGi cache, and required Java version |

**Sources:**
- [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:1-106]()
- [pom.xml:112]()

## Target Platform Definition

The target platform is specified in the file [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:1-54](). This file declares the Eclipse framework versions and third-party libraries used to build the Toolbox and its dependencies.

Key elements of the target platform include:

- **Eclipse Platform 4.29**: Core runtime, UI platform, and SDK features [lines 33-34].
- **Eclipse Orbit repositories**: Hosting third-party libraries like `com.google.gson`, `org.apache.commons.io`, `org.apache.commons.lang3`, `org.easymock` [lines 5-17].
- **Additional Features**:
  - `de.vonloesch.pdf4eclipse.feature.feature.group` for PDF viewing [lines 36-37].
  - `com.abstratt.eclipsegraphviz.feature.feature.group` for GraphViz integration [lines 40-41].
  - `org.eclipse.mylyn.commons.*` for task management [lines 44-46].
- **JustJ JRE Bundling**:
  - Inclusion of `org.eclipse.justj.openjdk.hotspot.jre.full.feature.group` to bundle OpenJDK 17 with the product [lines 49-50].
- The target also defines the target JRE path for JavaSE-17 compliance [line 53].

**Sources:**
- [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:1-54]()

## Application Lifecycle and Window Configuration

The main application window setup and lifecycle hooks are implemented in `ApplicationWorkbenchWindowAdvisor` located at [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java:1-99](). 

This class extends Eclipse's `WorkbenchWindowAdvisor` and overrides several methods:

- `preWindowOpen()`:
  - Sets the initial window size to 800x600 pixels.
  - Enables the status line and the progress indicator.
  - Disables the "cool bar" (toolbar).
  - Registers a drop target adapter for drag and drop support in the editor area.

- `postWindowOpen()`:
  - Filters out several Eclipse preference pages that are unnecessary or intrusive for the Toolbox user, including:
    - `org.eclipse.compare`
    - `org.eclipse.team.ui`, `org.eclipse.team.core`
    - Third-party plugins like PDF4Eclipse and GraphViz preferences.
  - Invokes `ToolboxLifecycleParticipantManger.postWorkbenchWindowOpen()` to perform additional lifecycle setup after UI instantiation.

### Workbench Initialization Flow

```mermaid
graph TB
    Application["Application<br/>(org.lamport.tla.toolbox.application)"]
    WindowAdvisor["ApplicationWorkbenchWindowAdvisor"]
    
    Application -->|creates| WindowAdvisor
    WindowAdvisor -->|configures| PreWindowOpen["preWindowOpen()"]
    WindowAdvisor -->|configures| PostWindowOpen["postWindowOpen()"]
    
    PreWindowOpen -->|sets size| InitialSize["800x600"]
    PreWindowOpen -->|enables| StatusLine["setShowStatusLine(true)"]
    
    PostWindowOpen -->|removes| PrefPages["Unwanted Preference Pages"]
    PostWindowOpen -->|init| Lifecycle["ToolboxLifecycleParticipantManger"]
```

**Sources:**
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java:1-99]()

## Welcome Screen (ToolboxIntroPart)

The Toolbox provides a custom welcome screen implemented by the class `ToolboxIntroPart` in [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ui/intro/ToolboxIntroPart.java:81-437](). This class extends Eclipse's `IntroPart` and implements the welcome UI shown at startup.

### Key Components

- **Logo and Welcome Header**:
  - Displays the TLA+ logo loaded from plugin resources (`images/splash_small.bmp`).
  - Shows a large, blue-colored welcome text "Welcome to the TLA⁺ Toolbox".

- **Deprecation Notice**:
  - A yellow-boxed composite warning the user that the Toolbox is no longer actively maintained.
  - Recommends alternative actively-maintained tools such as the VS Code extension and the command line TLC.
  - Includes clickable links and formatted styled text for readability.

- **Example Specifications Buttons**:
  - Provides buttons to import example TLA+ specifications such as "Missionaries and Cannibals" and "Dijkstra's Mutex".
  - These buttons extract bundled `.toolbox` example archives into the user's workspace.

- **Resource Management**:
  - Uses a `LocalResourceManager` to properly manage SWT resources like colors, fonts, and images to avoid memory leaks.

### UI Data Flow

The welcome screen UI is created via `createControl(Composite)`. It sets layout properties, colors, images, and event listeners for button actions to import example specs. The intro part is integrated via the `org.eclipse.ui.intro` extension point in `plugin.xml`.

**Sources:**
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ui/intro/ToolboxIntroPart.java:81-437]()
- [toolbox/org.lamport.tla.toolbox.product.standalone/plugin.xml:66]()

## Automatic Update Mechanism

The Toolbox relies on Eclipse P2 provisioning infrastructure to provide automatic updates.

- The product definition declares update site URLs:
  - A **release update site** (enabled): `http://dl.tlapl.us/tlatoolbox/branches/1.8.0/toolboxUpdate/`.
  - A **CI update site** (disabled by default): `http://dl.tlapl.us/tlatoolbox/ci/toolboxUpdate/`.

- The class `AutomaticUpdatesPreferencePage` (at [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/preferences/AutomaticUpdatesPreferencePage.java:63-246]()) manages a preference page for users to control automatic update behavior.
  
- The preference page allows toggling an experimental feature which enables the CI update site repository, giving users access to the latest CI builds if desired.

- Update scheduling is handled internally in the Toolbox via P2 APIs, integrated with Eclipse’s UI to notify users of available updates and allow installation.

**Sources:**
- [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:94-97]()
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/preferences/AutomaticUpdatesPreferencePage.java:63-246]()

## JustJ JRE Bundling

The Toolbox bundles an embedded Java Runtime Environment (JRE) using Eclipse JustJ, ensuring a consistent and validated Java environment.

### Integration Points

- The feature `org.eclipse.justj.openjdk.hotspot.jre.full` is included in the target platform ([toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:49-51]()) and declared in the product with `installMode="root"` ([toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:79]()).

- The product enforces Java 17 as the required runtime via the VM argument `-Dosgi.requiredJavaVersion=17.0` ([toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:41]()).

### Build and Run Flow

```mermaid
graph LR
    subgraph TargetPlatform
        Target["TLAToolbox.target"]
        JustJFeature["org.eclipse.justj.openjdk.hotspot.jre.full"]
    end

    subgraph ProductDefinition
        Product["org.lamport.tla.toolbox.product.product.product"]
        VMArgs["-Dosgi.requiredJavaVersion=17.0"]
    end

    Target -->|includes| JustJFeature
    Product -->|includes| JustJFeature
    Product -->|sets| VMArgs
```

This embedding removes dependency on user-installed JVMs and prevents runtime mismatches, improving portability and installation ease.

**Sources:**
- [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:49-51]()
- [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:41,79]()

## Build System Overview

The Toolbox build system is managed by Maven and Tycho, orchestrating OSGi/Eclipse artifact builds and packaging.

### Key Properties and Configuration

| Property           | Value          | Role                                         |
|--------------------|----------------|----------------------------------------------|
| `tycho-version`    | `4.0.13`       | Maven plugin to build Eclipse plugins and features [pom.xml:81]() |
| `toolbox.version`  | `1.8.0`        | Global version string synchronized across modules [pom.xml:112]() |
| Java compiler release | `11`         | Java language level used for compilation [pom.xml:158]() |

### Module Structure

The primary modules involved include:

- Core tools and supporting libraries under `tlatools/org.lamport.tlatools` [pom.xml:30]().
- Toolbox UI and features under `toolbox/org.lamport.tla.toolbox.*` [pom.xml:38-68]().
- Feature assemblies such as `org.lamport.tla.toolbox.feature.standalone` and the product assembly `org.lamport.tla.toolbox.product.product`.
- P2 repository packaging for automatic updates in `toolbox/org.lamport.tla.toolbox.p2repository`.

This multi-module build ensures proper dependency resolution and packaging of the Eclipse RCP-based Toolbox and its plugins.

**Sources:**
- [pom.xml:1-120]()
- [pom.xml:28-68]()

---

This page provides a deep technical overview of the core architectural elements behind the TLA+ Toolbox's Eclipse RCP implementation, its startup configuration, user interface components like the welcome screen, and critical infrastructure such as update management and embedded runtime bundling.

**All sources are referenced inline with file paths and line ranges.**

---

# Page: TLA+ Editor

# TLA+ Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [general/docs/done.txt](general/docs/done.txt)
- [general/docs/roadmap.txt](general/docs/roadmap.txt)
- [general/docs/todo.txt](general/docs/todo.txt)
- [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANYExitException.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANYExitException.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanyExitCode.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanyExitCode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanySettings.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanySettings.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/drivers/IllegalOperatorTest.java](tlatools/org.lamport.tlatools/test/tla2sany/drivers/IllegalOperatorTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest1.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest1.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest16.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest16.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest2.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest2.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest5.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest5.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test210.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test210.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test212.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test212.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test213.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test213.java)
- [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java](toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java)

</details>



The **TLA+ Editor** is a core component of the TLA+ Toolbox IDE, designed to provide a rich, integrated editing environment specialized for TLA+ specifications. It extends the Eclipse text editing framework and incorporates features such as syntax highlighting, semantic parsing via SANY, intuitive navigation via hyperlinks, and integrated PlusCal translation support. The editor also supports Unicode operator conversion for richer source legibility and a responsive developer experience.

---

## Architecture Overview

The TLA+ Editor builds on top of the Eclipse RCP text editor framework by introducing modular components adapted to the syntax and semantics of TLA+. It integrates closely with the SANY semantic analyzer and the ModuleParserLauncher to provide on-the-fly validation, error marking, and symbol navigation.

```mermaid
graph TD
    subgraph "TLA+ Editor Stack"
        TLAEditor["TLAEditor (extends Eclipse TextEditor)"]
        SourceViewer["SourceViewer"]
        Document["IDocument"]
        TLAFastPartitioner["TLAFastPartitioner"]
        TLAPartitionScanner["TLAPartitionScanner"]
        TLASourceViewerConfig["TLASourceViewerConfiguration"]
        TLAColorProvider["TLAColorProvider"]
        TLAReconcilingStrategy["TLAReconcilingStrategy"]
        TLAHyperlinkDetector["TLAHyperlinkDetector"]
        OpenDeclarationAction["OpenDeclarationAction"]
        ShowUsesHandler["ShowUsesHandler"]
        UnicodeConverter["UnicodeConverter"]
        ModuleParserLauncher["ModuleParserLauncher"]
        SANY["SANY Parser (tla2sany.drivers.SANY)"]
    end
    
    subgraph "Eclipse Framework"
        EclipseTextEditor["Eclipse TextEditor"]
        ColorManager["ColorManager"]
    end

    TLAEditor -->|"extends"| EclipseTextEditor
    TLAEditor -->|"uses"| SourceViewer
    SourceViewer --> Document
    Document --> TLAFastPartitioner
    TLAFastPartitioner --> TLAPartitionScanner
    SourceViewer --> TLASourceViewerConfig
    TLASourceViewerConfig --> TLAColorProvider
    TLAColorProvider --> ColorManager
    TLASourceViewerConfig --> TLAHyperlinkDetector
    TLAEditor --> TLAReconcilingStrategy
    TLAEditor --> OpenDeclarationAction
    TLAEditor --> ShowUsesHandler
    TLAEditor --> UnicodeConverter
    TLAEditor --> ModuleParserLauncher
    ModuleParserLauncher --> SANY
```

**Key components:**

- **TLAEditor**: The main editor class extending Eclipse's `TextEditor` and orchestrating editor behavior.
- **TLAFastPartitioner & TLAPartitionScanner**: Parse and partition the document into syntactic regions such as comments, strings, and TLA+ code for coloring.
- **TLASourceViewerConfiguration & TLAColorProvider**: Configure source viewer with color schemes and control syntax highlighting.
- **TLAReconcilingStrategy**: Performs incremental parsing and semantic validation of open TLA+ files.
- **TLAHyperlinkDetector**: Detects hyperlinks on TLA+ identifiers enabling navigation to related definitions (`OpDefNode` or `ModuleNode`).
- **OpenDeclarationAction**: Provides "go-to-definition" functionality bound to keyboard shortcuts like F3.
- **ShowUsesHandler**: Highlights all references/occurrences of a symbol within the module.
- **UnicodeConverter**: Supports conversion of ASCII TLA+ symbols (e.g., `/\` to `∧`) on-the-fly.
- **ModuleParserLauncher**: Initiates asynchronous parsing and semantic analysis invoking the SANY parser backend.
- **SANY**: The semantic analyzer/parser backend used for parsing, semantic checks, and level checking.

Sources: [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java:50-245](), [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java:40-180]()

---

## Syntax Highlighting and Document Partitioning

The editor uses a fast partitioner combined with a partition scanner to classify regions in the document:

- **Comments** (`(* ... *)`), including nested comments, are identified and colored accordingly.
- **Strings** – all TLA+ string literals are handled.
- Remaining text is considered TLA+ code and is scanned for keywords, operators, and identifiers to apply syntax coloring.

The highlighting rules are configured via the `TLASourceViewerConfiguration` class, which supplies the scanner and sets up the color strategy through `TLAColorProvider`. The `TLAColorProvider` obtains colors from Eclipse's `ColorManager` and associates them with the predefined tokens.

### Data Flow for Highlighting

```mermaid
sequenceDiagram
    participant Editor as TLAEditor
    participant Document as IDocument
    participant Partitioner as TLAFastPartitioner
    participant Scanner as TLAPartitionScanner
    participant ViewConfig as TLASourceViewerConfiguration
    participant ColorProv as TLAColorProvider

    Editor->>Document: Notify text change
    Document->>Partitioner: Partition document into token types
    Partitioner->>Scanner: Use scanner rules for tokenizing
    Scanner-->>Partitioner: Return token types (comments, strings, code)
    Partitioner-->>Document: Update partitions
    Document->>ViewConfig: Request syntax coloring rules
    ViewConfig->>ColorProv: Get color for tokens
    ColorProv->>ViewConfig: Return color info
    ViewConfig-->>Editor: Apply syntax highlighting
```

Sources: [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java:50-70](), [tlatools/org.lamport.tlatools/src/pcal/TLAExpr.java:9-37]()

---

## Semantic Parsing and ModuleParserLauncher Integration

The editor delegates the parsing and semantic validation tasks to the `ModuleParserLauncher`, which uses the SANY parser backend.

### Parsing Workflow

- When a `.tla` file is saved or manually parsed, the editor calls `ModuleParserLauncher.parseModule()`.
- This sets up parsing context, including workspace resources and progress monitoring.
- `ModuleParserLauncher` invokes the SANY frontend methods:
  - `SANY.frontEndParse` for syntactic parsing.
  - `SANY.frontEndSemanticAnalysis` for semantic checks.
- Any parsing or semantic errors are collected into `Errors` structures.
- These errors are converted into Eclipse markers for display within the editor.
- The editor provides asynchronous updates and cancels the parse job if requested by the user.

### Error Marker Creation

- The launcher removes previous markers before parsing.
- Errors and warnings are installed as problem markers tied to file regions.
- These markers enable quick error location and integrated problem views.

```mermaid
flowchart TD
    Editor-->ModuleParserLauncher
    ModuleParserLauncher-->SANY
    SANY-->|Parsing/Semantic errors|ModuleParserLauncher
    ModuleParserLauncher-->|Eclipse Markers|Editor
    Editor-->|Shows errors|User
```

Sources: [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java:50-245](), [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java:42-180]()

---

## Navigation Features

### TLAHyperlinkDetector

This class detects when the cursor hovers over or clicks on definable identifiers and creates hyperlinks to their definitions. With the CTRL key pressed, it underlines identifiers that resolve to:

- **OpDefNode**: Operator definitions.
- **ModuleNode**: Module definitions.

The detection uses semantic information obtained from the SANY parse result linked to the editor document.

### OpenDeclarationAction

This action is typically bound to the F3 key. On trigger, it attempts to open the location where the selected symbol is declared. It resolves the corresponding semantic `OpDefNode` or `ModuleNode` and opens the editor at the line number of the declaration.

### ShowUsesHandler

This handler highlights all the usages of the identifier currently selected by the user inside the editor. It scans the semantic graph and adds temporary highlight markers on all occurrences, facilitating code comprehension.

```mermaid
flowchart LR
    Editor-->|User clicks on identifier|TLAHyperlinkDetector
    TLAHyperlinkDetector-->|Find OpDefNode / ModuleNode|SemanticGraph
    SemanticGraph-->|Return definition location|TLAHyperlinkDetector
    TLAHyperlinkDetector-->|Open hyperlink|Editor

    Editor-->|User presses F3|OpenDeclarationAction
    OpenDeclarationAction-->|Query semantic node|SemanticGraph
    OpenDeclarationAction-->|Open definition location|Editor

    Editor-->|User triggers 'Show uses'|ShowUsesHandler
    ShowUsesHandler-->|Locate occurrences|SemanticGraph
    ShowUsesHandler-->|Highlight occurrences|Editor
```

Sources: [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java:77-105](), [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java:28-56]()

---

## Unicode Conversion

The editor performs automatic, in-line conversion of ASCII keyboard operator sequences to their Unicode counterparts in the source document, enhancing readability. For example:

| ASCII Operator | Unicode Symbol |
|----------------|----------------|
| `/\`           | `∧`            |
| `\/`           | `∨`            |
| `->`           | `→`            |

This is implemented as a document listener attached to the editor's document. It monitors keystrokes and replaces possible sequences with Unicode symbols dynamically without disturbing the user's flow.

This feature significantly improves the legibility of specifications by using mathematically common logical connectors.

Sources: (Implicit from editor integration; no explicit single source file provided.)

---

## PlusCal Translation Integration

The TLA+ Editor integrates seamlessly with PlusCal translation components to enable editing of PlusCal algorithms within TLA+ modules.

### Key Classes and Data Flow

- **pcal.trans** – Contains code to translate PlusCal algorithms into TLA+ specification fragments.
- **TPObject** – Represents the translation mapping elements between PlusCal and TLA+ source.
  - `TLAToken` objects represent token regions of the TLA+ translation.
  - `Paren` marks parenthetical regions of PlusCal source.
  - `Break` covers code fragments that do not map directly.
- **pcal.Validator** – Validates that the PlusCal source and its TLA+ translation are consistent by checking checksums and issuing divergence warnings:

| Validation Result         | Meaning                                              |
|--------------------------|------------------------------------------------------|
| `TLA_DIVERGENCE_EXISTS`  | TLA+ translation modified manually, conflicting      |
| `PCAL_DIVERGENCE_EXISTS` | PlusCal source changed without re-translation        |
| `NO_DIVERGENCE`          | Translation matches source, no inconsistencies       |

```mermaid
sequenceDiagram
    participant Editor as TLAEditor
    participant PlusCalTrans as pcal.trans
    participant Validator as pcal.Validator
    participant Module as TLA+ Module

    Editor->>PlusCalTrans: Trigger PlusCal translation
    PlusCalTrans->>Module: Generate TLA+ from PlusCal
    Editor->>Validator: Validate translation consistency
    Validator-->>Editor: Return divergence status (NO_DIVERGENCE, etc.)
```

This integration enables users to edit PlusCal algorithms with the confidence that the translation stays synchronized or be warned otherwise.

Sources: [tlatools/org.lamport.tlatools/src/pcal/trans.java:1-64](), [tlatools/org.lamport.tlatools/src/pcal/Validator.java:30-64]()

---

## Summary Table of Core Editor Capabilities

| Feature               | Description                                                                                 | Key Classes/Methods                                             |
|-----------------------|---------------------------------------------------------------------------------------------|----------------------------------------------------------------|
| Syntax Highlighting   | Colors TLA+ code, comments, strings by partitioning and scanning                            | `TLAFastPartitioner`, `TLAPartitionScanner`, `TLASourceViewerConfiguration`, `TLAColorProvider` |
| Semantic Parsing     | Incremental TLA+ semantic validation and error marker installation                         | `ModuleParserLauncher.parseModule()`, `SANY.frontEndParse()`, `SANY.frontEndSemanticAnalysis()` |
| Navigation           | Hyperlinks on identifiers and go-to-definition support via keyboard                         | `TLAHyperlinkDetector`, `OpenDeclarationAction`, `ShowUsesHandler`                        |
| Unicode Conversion   | Converts ASCII TLA+ operators to Unicode symbols inline                                    | Document listener in `TLAEditor` (implicit)                   |
| PlusCal Translation  | Integration with PlusCal translator and validation of translation synchronization           | `pcal.trans`, `pcal.Validator`                                 |

---

# References and Sources

- `ModuleParserLauncher.java` [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java:43-245]()
- `SANY.java` [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java:40-180]()
- `pcal.trans.java` [tlatools/org.lamport.tlatools/src/pcal/trans.java:1-64]()
- `pcal.Validator.java` [tlatools/org.lamport.tlatools/src/pcal/Validator.java:30-64]()
- `pcal.TLAExpr.java` [tlatools/org.lamport.tlatools/src/pcal/TLAExpr.java:9-37]()

The above components cooperatively form the TLA+ Editor subsystem, ensuring smooth authoring, parsing, and validation of TLA+ specifications and facilitating efficient developer workflow inside the Toolbox IDE.

---

# Page: Model Editor and Configuration

# Model Editor and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [general/docs/done.txt](general/docs/done.txt)
- [general/docs/roadmap.txt](general/docs/roadmap.txt)
- [general/docs/todo.txt](general/docs/todo.txt)
- [pom.xml](pom.xml)
- [tlatools/org.lamport.tlatools/src/tlc2/TraceExplorationSpec.java](tlatools/org.lamport.tlatools/src/tlc2/TraceExplorationSpec.java)
- [tlatools/org.lamport.tlatools/src/tlc2/output/AbstractSpecWriter.java](tlatools/org.lamport.tlatools/src/tlc2/output/AbstractSpecWriter.java)
- [tlatools/org.lamport.tlatools/src/tlc2/output/SpecTraceExpressionWriter.java](tlatools/org.lamport.tlatools/src/tlc2/output/SpecTraceExpressionWriter.java)
- [tlatools/org.lamport.tlatools/src/util/TLAConstants.java](tlatools/org.lamport.tlatools/src/util/TLAConstants.java)
- [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml](toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml)
- [toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml](toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml)
- [toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip](toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip)
- [toolbox/org.lamport.tla.toolbox.p2repository/category.xml](toolbox/org.lamport.tla.toolbox.p2repository/category.xml)
- [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target](toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target)
- [toolbox/org.lamport.tla.toolbox.product.product/pom.xml](toolbox/org.lamport.tla.toolbox.product.product/pom.xml)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/output/data/TLCError.java](toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/output/data/TLCError.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/traceexplorer/TraceExplorerComposite.java](toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/traceexplorer/TraceExplorerComposite.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/editor/page/advanced/AdvancedTLCOptionsPage.java](toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/editor/page/advanced/AdvancedTLCOptionsPage.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/view/ErrorTraceTreeViewer.java](toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/view/ErrorTraceTreeViewer.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/view/TLCErrorView.java](toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/view/TLCErrorView.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCJob.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCJob.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/IConfigurationConstants.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/IConfigurationConstants.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/IConfigurationDefaults.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/IConfigurationDefaults.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/IModelConfigurationConstants.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/IModelConfigurationConstants.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/TLCModelLaunchDelegate.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/TLCModelLaunchDelegate.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/TraceExplorerDelegate.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/TraceExplorerDelegate.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/model/Model.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/model/Model.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/util/ModelHelper.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/util/ModelHelper.java)
- [toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF](toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF)

</details>



The Model Editor is a core component of the TLA+ Toolbox that allows users to configure and run TLC (the TLA+ Model Checker) on TLA+ specifications. This page documents the architecture, implementation, and data flow of the Model Editor, explaining how models are configured, validated, and launched.

## Overview of Model Editor

The Model Editor provides a graphical interface for configuring all aspects of model checking in TLC. A model in the TLA+ Toolbox represents a specific configuration for checking a TLA+ specification, including constant values, properties to verify, behavioral specifications, and various TLC options.

When a model is run, the Toolbox generates specialized files (`MC.tla` and `MC.cfg`) that TLC uses to perform the actual model checking [util/TLAConstants.java:29-33](). The Model Editor validates configurations before running and provides detailed feedback about errors and model checking results.

**Key Functions:**
- Configure constants and variables for model checking.
- Specify behavioral aspects (Init/Next or temporal formula).
- Define properties to check (invariants, temporal properties).
- Set advanced TLC options (worker threads, memory allocation, etc.) [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/editor/page/advanced/AdvancedTLCOptionsPage.java:80-133]().
- Launch and monitor TLC execution via `TLCProcessJob` [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java:1-20]().

Sources: [util/TLAConstants.java:29-33](), [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/editor/page/advanced/AdvancedTLCOptionsPage.java:80-133](), [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java:1-20]()

## Model Editor Architecture

The `ModelEditor` is an Eclipse multi-page editor composed of several `BasicFormPage` implementations [general/docs/roadmap.txt:21-25]().

### Component Structure Diagram
Title: Model Editor Component Interaction
```mermaid
graph TD
    subgraph "ModelEditor (Eclipse Editor)"
        ME["ModelEditor"]
        MP["MainModelPage"]
        AP["AdvancedTLCOptionsPage"]
        RP["ResultPage"]
    end
    
    ME -->|"manages"| MP
    ME -->|"manages"| AP
    ME -->|"manages"| RP
    
    subgraph "Data & Launch"
        Model["Model (Domain Object)"]
        TLCJob["TLCProcessJob"]
        SpecWriter["AbstractSpecWriter"]
    end
    
    MP -->|"binds to"| Model
    AP -->|"binds to"| Model
    ME -->|"triggers launch"| TLCJob
    TLCJob -->|"uses"| SpecWriter
    SpecWriter -->|"generates"| MC_TLA["MC.tla"]
    SpecWriter -->|"generates"| MC_CFG["MC.cfg"]
```

### Key Classes
- **`ModelEditor`**: The main editor container for a model configuration. It handles initialization via `loadData()` and validation via `validate()` [general/docs/roadmap.txt:26-31]().
- **`MainModelPage`**: Handles basic configuration like constants, invariants, and properties.
- **`AdvancedTLCOptionsPage`**: Manages TLC performance settings, JVM arguments, and fingerprint seeds [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/editor/page/advanced/AdvancedTLCOptionsPage.java:74-133]().
- **`ResultPage`**: Displays TLC execution progress, state space statistics, and error summaries [general/docs/roadmap.txt:24]().

Sources: [general/docs/roadmap.txt:21-31](), [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/editor/page/advanced/AdvancedTLCOptionsPage.java:74-142]()

## Model Configuration and Assignment

The configuration of a model involves mapping TLA+ constants and definitions to specific values or overrides. This is handled by `Assignment` objects.

### Assignment Objects
An `Assignment` represents a mapping in the model checker configuration [tlatools/org.lamport.tlatools/src/tlc2/model/Assignment.java:1-10]().
- **Constant Assignment**: Maps a TLA+ `CONSTANT` to a value (e.g., `N <- 5`).
- **Definition Override**: Replaces a definition in the spec with a new one for model checking.

The `AbstractSpecWriter` and its subclasses (like `SpecTraceExpressionWriter`) use these assignments to populate the `.cfg` file [tlatools/org.lamport.tlatools/src/tlc2/output/AbstractSpecWriter.java:30-50]().

Title: Assignment and Spec Writing Entities
```mermaid
classDiagram
    class Assignment {
        +getLabel() String
        +getRight() String
        +isModelValue() boolean
        +getParametrizedLabel(id) String
    }
    class AbstractSpecWriter {
        +addPrimer(module, extends)
        +addSpecDefinition(def, attr)
        +addArrowAssignmentToBuffers(tlaBuf, cfgBuf, assignment, schema)
        +addArrowAssignmentIdToBuffers(tlaBuf, cfgBuf, assignment, id, configId)
    }
    AbstractSpecWriter ..> Assignment : processes
```

Sources: [tlatools/org.lamport.tlatools/src/tlc2/output/AbstractSpecWriter.java:13-50](), [tlatools/org.lamport.tlatools/src/tlc2/output/SpecTraceExpressionWriter.java:9-14]()

## Model Validation

Before launching TLC, the Toolbox performs validation to ensure the configuration is semantically sound and the TLA+ expressions are syntactically correct.

1. **Syntax Checking**: Expressions entered in sections (Invariants, Properties) are checked against the SANY parser.
2. **Resource Validation**: `ModelEditor.validate()` is triggered when the spec is parsed or the user modifies model fields [general/docs/roadmap.txt:27-31]().
3. **Parameter Validation**: In `AdvancedTLCOptionsPage`, it validates memory settings (heap size) and worker thread counts [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/editor/page/advanced/AdvancedTLCOptionsPage.java:148-185]().
4. **Symmetry Validation**: The `MainModelPage` validates that symmetry sets do not contain conflicting model value types [general/docs/done.txt:120-133]().

Sources: [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/editor/page/advanced/AdvancedTLCOptionsPage.java:148-185](), [general/docs/roadmap.txt:27-31](), [general/docs/done.txt:120-133]()

## Launching TLC: TLCProcessJob

The execution of TLC is encapsulated in `TLCProcessJob`, which manages the lifecycle of the external Java process.

### Process Lifecycle
1. **Preparation**: `TLCModelLaunchDelegate` (or `TraceExplorerDelegate` for trace exploration) prepares the workspace, creates the model directory, and generates `MC.tla`/`MC.cfg` [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/TraceExplorerDelegate.java:94-113]().
2. **Execution**: `TLCProcessJob` starts the JVM with parameters like `-Xmx` (heap size) and `-workers` [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/editor/page/advanced/AdvancedTLCOptionsPage.java:80-83]().
3. **Monitoring**: The job parses the output stream of TLC to update the `ResultPage` in real-time. Closing the Toolbox will kill any running `TLCProcessJob` [general/docs/todo.txt:112-115]().

### Trace Exploration
When an error is found, the `TraceExplorerDelegate` can be used to generate a Trace Exploration (TE) spec [tlatools/org.lamport.tlatools/src/tlc2/TraceExplorationSpec.java:34-46](). This involves:
- Capturing the error trace via `ErrorTraceMessagePrinterRecorder` [tlatools/org.lamport.tlatools/src/tlc2/TraceExplorationSpec.java:39-40]().
- Generating a new TLA module (e.g., `TE.tla`) that "replays" the trace [tlatools/org.lamport.tlatools/src/tlc2/TraceExplorationSpec.java:93-97]().
- Using `SpecTraceExpressionWriter` to add `init`, `next`, and `actionConstraint` identifiers to the TE buffers [tlatools/org.lamport.tlatools/src/tlc2/output/SpecTraceExpressionWriter.java:38-47]().
- Allowing the user to evaluate new expressions against the existing trace [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/TraceExplorerDelegate.java:104-110]().

Sources: [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/launch/TraceExplorerDelegate.java:94-113](), [tlatools/org.lamport.tlatools/src/tlc2/TraceExplorationSpec.java:34-101](), [tlatools/org.lamport.tlatools/src/tlc2/output/SpecTraceExpressionWriter.java:38-47](), [general/docs/todo.txt:112-115]()

## Trace Management and Error Visualization

When TLC detects a violation, the error trace is visualized in the `ErrorTraceTreeViewer`.

Title: Error Trace Visualization Flow
```mermaid
graph LR
    subgraph "Error Visualization"
        TLCError["TLCError (Data Model)"]
        TreeViewer["ErrorTraceTreeViewer"]
        LabelProv["StateLabelProvider"]
    end
    
    TLCError -->|"input for"| TreeViewer
    TreeViewer -->|"uses"| LabelProv
    TreeViewer -->|"interacts with"| ModelEditor
```

### Error Trace Tree Viewer
The `ErrorTraceTreeViewer` displays the sequence of states. It supports:
- **Sorting**: Reversing the trace order (1-to-N or N-to-1) [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/view/ErrorTraceTreeViewer.java:106-114]().
- **Lazy Loading**: Handling large traces by loading states on demand [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/view/ErrorTraceTreeViewer.java:81-82]().
- **Source Coupling**: Double-clicking a state or variable can jump to the corresponding location in the TLA+ source code [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/view/ErrorTraceTreeViewer.java:68-69]().
- **Trace Expression Generation**: `SpecTraceExpressionWriter` generates TLA+ identifiers for trace exploration variables like `TraceExp` [tlatools/org.lamport.tlatools/src/tlc2/output/SpecTraceExpressionWriter.java:22-23]().

Sources: [toolbox/org.lamport.tla.toolbox.tool.tlc.ui/src/org/lamport/tla/toolbox/tool/tlc/ui/view/ErrorTraceTreeViewer.java:77-132](), [tlatools/org.lamport.tlatools/src/tlc2/output/SpecTraceExpressionWriter.java:22-47]()

---

# Page: Specification Lifecycle Management

# Specification Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [general/docs/changelogs/ch1_7_1.md](general/docs/changelogs/ch1_7_1.md)
- [general/docs/changelogs/gh-1_7_1.jq](general/docs/changelogs/gh-1_7_1.jq)
- [general/docs/done.txt](general/docs/done.txt)
- [general/docs/roadmap.txt](general/docs/roadmap.txt)
- [general/docs/todo.txt](general/docs/todo.txt)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/plugin.xml](toolbox/org.lamport.tla.toolbox.tool.tlc/plugin.xml)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/model/TLCModelFactory.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/model/TLCModelFactory.java)
- [toolbox/org.lamport.tla.toolbox/plugin.xml](toolbox/org.lamport.tla.toolbox/plugin.xml)
- [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/util/AdapterFactory.java](toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/util/AdapterFactory.java)

</details>



## Purpose and Scope

This document describes how the TLA+ Toolbox manages specifications throughout their lifecycle, including opening, parsing, closing, and broadcasting results to interested components. It details the extension points for lifecycle participation, the listener pattern for parse notifications, resource change detection via Eclipse visitors, and preference management.

---

## Specification Lifecycle

The Toolbox manages the state of TLA+ specifications as they transition from initial creation to active development and model checking. The `SpecManager` serves as the central coordinator for these transitions.

### Specification State Machine
Title: Specification Lifecycle Transitions
```mermaid
stateDiagram-v2
    [*] --> Unopened
    Unopened --> Opened: createSpec() / openSpec()
    Opened --> Parsing: Module save triggers parse
    Parsing --> ParsedSuccess: SANY completes without errors
    Parsing --> ParsedError: SANY reports errors
    ParsedSuccess --> Parsing: User modifies module
    ParsedError --> Parsing: User corrects errors
    ParsedSuccess --> Closed: closeSpec()
    ParsedError --> Closed: closeSpec()
    Opened --> Closed: closeSpec()
    Closed --> [*]
    
    note right of Parsing
        ModuleParserLauncher
        invokes SANY front-end
    end note
    
    note right of ParsedSuccess
        ParseResultBroadcaster
        notifies IParseResultListener
    end note
```

### SpecLifecycleParticipant Extension Point

The Toolbox defines the `org.lamport.tla.toolbox.spec` extension point to allow plugins to react to specification events [toolbox/org.lamport.tla.toolbox/plugin.xml:4-4](). Components extending `SpecLifecycleParticipant` are notified during the following events:
*   **Spec Open**: When a specification is loaded into the Toolbox.
*   **Spec Close**: When the current specification is closed.
*   **Spec Parse**: When the root module or dependencies are parsed.

For example, the TLC tool integrates with this lifecycle via `TLCSpecLifeCycleParticipant` to ensure models are validated against the current state of the specification [toolbox/org.lamport.tla.toolbox.tool.tlc/plugin.xml:103-107]().

**Sources:** [toolbox/org.lamport.tla.toolbox/plugin.xml:4-4](), [toolbox/org.lamport.tla.toolbox.tool.tlc/plugin.xml:103-107](), [general/docs/roadmap.txt:32-42]()

---

## Module Parsing and Status Reporting

Parsing is triggered by user actions or resource changes and is managed by the `ModuleParserLauncher`.

### Parse Result Broadcasting
The Toolbox uses a decoupled notification system to inform the UI and other tools of parse results.

| Interface/Class | Role |
| :--- | :--- |
| `IParseResultListener` | Interface for components that need to react to new parse results (e.g., updating error views). |
| `ParseResultBroadcaster` | Singleton that manages the list of listeners and executes the broadcast. |
| `ParseStatusContributionItem` | Updates the status bar in the lower-right corner of the Toolbox window [general/docs/roadmap.txt:46-48](). |
| `IParseConstants` | Defines integer status codes (e.g., `PARSED`, `SYNTAX_ERROR`, `UNPARSED`) [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/util/AdapterFactory.java:182-197](). |

### Parse Status Mapping
The `AdapterFactory.getStatusAsString` method converts internal `IParseConstants` into human-readable strings for the UI [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/util/AdapterFactory.java:182-197]().

**Sources:** [general/docs/roadmap.txt:46-48](), [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/util/AdapterFactory.java:182-197](), [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/IParseConstants.java:20-20]()

---

## Change Detection and Resource Monitoring

The Toolbox monitors the workspace for file changes to ensure the specification state remains synchronized with the filesystem.

### IResourceDeltaVisitor Implementation
Title: Resource Change Detection Flow
```mermaid
graph TD
    subgraph "Eclipse Resource System"
        Delta["IResourceDelta"]
    end

    subgraph "Toolbox Monitoring"
        Visitor["IResourceDeltaVisitor.visit()"]
        Filter["Check if .tla file in current Spec"]
    end

    subgraph "Lifecycle Actions"
        Reparse["Trigger ModuleParserLauncher"]
        Validate["ModelEditor.validate()"]
    end

    Delta --> Visitor
    Visitor --> Filter
    Filter -- "Change Detected" --> Reparse
    Reparse -- "Success" --> Validate
```

The Toolbox utilizes `IResourceDeltaVisitor` to traverse workspace changes. When a `.tla` file is saved, the visitor identifies the change and triggers a re-parse. This ensures that `ModelEditor.validate()` is called to update model configurations according to the new specification state [general/docs/roadmap.txt:27-31]().

**Sources:** [general/docs/roadmap.txt:27-31](), [general/docs/roadmap.txt:100-107]()

---

## Preference Management

Specification and parsing behavior is configurable via the Eclipse preference system, identified by `IXPreferenceConstants`.

### Key Preferences
*   **Automatic Parsing**: Controls whether the Toolbox automatically parses a module when it is saved.
*   **PlusCal Translation**: Preferences for the PlusCal translator, such as whether to translate on save [general/docs/todo.txt:20-21]().
*   **Parser UI**: Category for parser-specific settings in the preference pages [toolbox/org.lamport.tla.toolbox/plugin.xml:172-177]().

**Sources:** [toolbox/org.lamport.tla.toolbox/plugin.xml:164-183](), [general/docs/todo.txt:20-21]()

---

## Model and Resource Adaptation

The Toolbox uses the Eclipse Adapter pattern to convert between domain objects (like `Spec` and `Model`) and Eclipse resources (`IResource`, `IFile`).

### TLCModelFactory
The `TLCModelFactory` implements `IAdapterFactory` to bridge the gap between TLC launch configurations and the Toolbox's `Model` objects [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/model/TLCModelFactory.java:44-44]().

*   **Model to IResource**: Converts a `Model` instance to an `IResource` (either the model folder or the `.launch` file) to support features like "Show in System Explorer" [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/model/TLCModelFactory.java:57-67]().
*   **ILaunchConfiguration to Model**: Maps Eclipse launch configurations to Toolbox `Model` instances using the underlying file as a key to handle working copies [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/model/TLCModelFactory.java:71-83]().

### AdapterFactory (General)
The general `AdapterFactory` handles adaptations for `Spec` and `Module` objects [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/util/AdapterFactory.java:29-30]().
*   **Spec to IResource**: Returns the root file of the specification [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/util/AdapterFactory.java:60-62]().
*   **Module to IResource**: Returns the `.tla` file resource [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/util/AdapterFactory.java:57-59]().

**Sources:** [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/model/TLCModelFactory.java:44-85](), [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/util/AdapterFactory.java:29-64]()

---

# Page: Build and Release System

# Build and Release System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/perf.yml](.github/workflows/perf.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/rrsync-inria.yml](.github/workflows/rrsync-inria.yml)
- [.gitignore](.gitignore)
- [general/performance/Bloemen/BloemenSCC.tla](general/performance/Bloemen/BloemenSCC.tla)
- [general/performance/Bloemen/MC.cfg](general/performance/Bloemen/MC.cfg)
- [general/performance/Bloemen/MC.tla](general/performance/Bloemen/MC.tla)
- [general/performance/EWD840/EWD840.tla](general/performance/EWD840/EWD840.tla)
- [general/performance/EWD840/MC.cfg](general/performance/EWD840/MC.cfg)
- [general/performance/EWD840/MC.tla](general/performance/EWD840/MC.tla)
- [general/performance/Ghostferry/MC.cfg](general/performance/Ghostferry/MC.cfg)
- [general/performance/Ghostferry/MC.tla](general/performance/Ghostferry/MC.tla)
- [general/performance/Ghostferry/README.md](general/performance/Ghostferry/README.md)
- [general/performance/Ghostferry/ghostferry.tla](general/performance/Ghostferry/ghostferry.tla)
- [general/performance/Grid5k/Grid5k.tla](general/performance/Grid5k/Grid5k.tla)
- [general/performance/Grid5k/MC.cfg](general/performance/Grid5k/MC.cfg)
- [general/performance/Grid5k/MC.tla](general/performance/Grid5k/MC.tla)
- [pom.xml](pom.xml)
- [tlatools/org.lamport.tlatools/.classpath](tlatools/org.lamport.tlatools/.classpath)
- [tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF](tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF)
- [tlatools/org.lamport.tlatools/customBuild.xml](tlatools/org.lamport.tlatools/customBuild.xml)
- [tlatools/org.lamport.tlatools/lib/gson/gson-2.14.0.jar](tlatools/org.lamport.tlatools/lib/gson/gson-2.14.0.jar)
- [tlatools/org.lamport.tlatools/lib/javacc-4.0.jar](tlatools/org.lamport.tlatools/lib/javacc-4.0.jar)
- [tlatools/org.lamport.tlatools/lib/javax.mail/mailapi-1.6.8.jar](tlatools/org.lamport.tlatools/lib/javax.mail/mailapi-1.6.8.jar)
- [tlatools/org.lamport.tlatools/lib/javax.mail/smtp-1.6.8.jar](tlatools/org.lamport.tlatools/lib/javax.mail/smtp-1.6.8.jar)
- [tlatools/org.lamport.tlatools/lib/vendored-jars.json](tlatools/org.lamport.tlatools/lib/vendored-jars.json)
- [tlatools/org.lamport.tlatools/ossrh.xml](tlatools/org.lamport.tlatools/ossrh.xml)
- [tlatools/org.lamport.tlatools/pom.xml](tlatools/org.lamport.tlatools/pom.xml)
- [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml](toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml)
- [toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml](toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml)
- [toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip](toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip)
- [toolbox/org.lamport.tla.toolbox.p2repository/category.xml](toolbox/org.lamport.tla.toolbox.p2repository/category.xml)
- [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target](toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target)
- [toolbox/org.lamport.tla.toolbox.product.product/entitlements.plist](toolbox/org.lamport.tla.toolbox.product.product/entitlements.plist)
- [toolbox/org.lamport.tla.toolbox.product.product/pom.xml](toolbox/org.lamport.tla.toolbox.product.product/pom.xml)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java)
- [toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF](toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF)

</details>



The TLA+ Tools repository employs a dual build system: **Maven/Tycho** for Eclipse-based Toolbox artifacts and **Ant** for standalone tools. This system generates platform-specific packages for Linux, macOS (x86_64 and ARM64), and Windows, distributing them through GitHub Releases, INRIA servers (dl.tlapl.us), and Maven Central. This page documents the build infrastructure, CI/CD pipeline, code signing process, and release procedures.

## Build System Architecture

The TLA+ Tools repository uses a hybrid build approach combining Maven/Tycho and Ant. Maven coordinates the overall multi-module build and generates Eclipse-based Toolbox products, while Ant handles compilation and packaging of standalone tools like `tla2tools.jar`.

**Build System Architecture**

```mermaid
graph TB
    subgraph "Maven Multi-Module Build"
        [ParentPOM]["pom.xml (parent POM)"]
        [TychoPlugin]["Tycho Maven Plugin v4.0.13"]
        [TargetPlatform]["TLAToolbox.target (Eclipse 4.29)"]
        
        [ParentPOM] --> [TychoPlugin]
        [TychoPlugin] --> [TargetPlatform]
    end
    
    subgraph "Ant Build System"
        [CustomBuild]["customBuild.xml"]
        [JavaCC]["JavaCC Parser Generation"]
        [Compile]["Java Compilation"]
        [TestExec]["Test Execution"]
        [TLA2Tools]["tla2tools.jar"]
        
        [CustomBuild] --> [JavaCC]
        [CustomBuild] --> [Compile]
        [CustomBuild] --> [TestExec]
        [CustomBuild] --> [TLA2Tools]
    end
    
    subgraph "Build Products"
        [ToolboxZips]["Toolbox ZIP Files (Linux/Windows/macOS)"]
        [DebPackage]["Debian Package TLAToolbox-1.8.0.deb"]
        [P2Repo]["P2 Repository (Update Site)"]
        [StandaloneJar]["tla2tools.jar (Standalone)"]
    end
    
    [ParentPOM] -->|"invokes"| [CustomBuild]
    [TychoPlugin] --> [ToolboxZips]
    [TychoPlugin] --> [P2Repo]
    [CustomBuild] --> [StandaloneJar]
    [ToolboxZips] -->|"repackaged"| [DebPackage]
```

**Maven Module Structure**: The parent POM at [pom.xml:1-68]() defines 31+ modules including core tools (`org.lamport.tlatools`), OSGi bundles, Eclipse features, and the product definition. Tycho version 4.0.13 provides OSGi/Eclipse build capabilities [pom.xml:81-81]().

**Target Platform**: [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:1-54]() specifies Eclipse 4.29 as the base platform, pulling dependencies from Eclipse Update Sites, Eclipse Orbit, and JustJ JRE 17 [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:49-51]().

For details, see [Build System Overview](#5.1).

Sources: [pom.xml:1-81](), [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:1-54](), [tlatools/org.lamport.tlatools/customBuild.xml:1-84]()

## Maven/Tycho Build Process

The Maven build orchestrates compilation across multiple modules using Tycho for OSGi/Eclipse integration. The build configuration includes code signing, platform-specific product generation, and P2 repository creation.

**Maven Build Flow**

```mermaid
flowchart TD
    [MavenCommand]["mvn verify"] --> [Enforcer]["maven-enforcer-plugin (Verify Java 11+)"]
    [Enforcer] --> [AntRun]["maven-antrun-plugin (Execute customBuild.xml)"]
    [AntRun] --> [TychoCompile]["tycho-compiler-plugin (Compile OSGi bundles)"]
    [TychoCompile] --> [JarSigner]["maven-jarsigner-plugin (Sign JARs)"]
    [JarSigner] --> [P2Metadata] ["tycho-p2-plugin (Generate P2 metadata)"]
    [P2Metadata] --> [ProductBuild]["tycho-p2-director-plugin (Materialize products)"]
    [ProductBuild] --> [Archive]["Archive products (Create ZIPs)"]
    
    [Archive] --> [LinuxZip]["TLAToolbox-1.8.0-linux.gtk.x86_64.zip"]
    [Archive] --> [WindowsZip]["TLAToolbox-1.8.0-win32.win32.x86_64.zip"]
    [Archive] --> [MacZip]["TLAToolbox-1.8.0-macosx.cocoa.x86_64.zip"]
```

**Key Maven Plugins**:

| Plugin | Purpose | Configuration |
|--------|---------|---------------|
| `tycho-maven-plugin` | Enables Tycho extensions | Version 4.0.13 [pom.xml:148-152]() |
| `tycho-compiler-plugin` | Compiles with Java 11 target | Uses `<release>11</release>` [pom.xml:158-158]() |
| `maven-jarsigner-plugin` | Signs JARs with certs | Configured at [pom.xml:173-180]() |
| `maven-antrun-plugin` | Invokes Ant `customBuild.xml` | Defined in [tlatools/org.lamport.tlatools/pom.xml:61-112]() |

For details, see [Maven/Tycho Multi-Module Build](#5.2).

Sources: [pom.xml:122-180](), [tlatools/org.lamport.tlatools/pom.xml:61-166]()

## Ant Build System

The Ant build system in [tlatools/org.lamport.tlatools/customBuild.xml]() handles JavaCC parser generation, Java compilation, and standalone packaging for the `tla2tools.jar` artifact.

**Ant Build Targets**

```mermaid
flowchart LR
    subgraph "Primary Targets"
        [default] --> [compile]
        [default] --> [compile-test]
        [default] --> [test]
        [default] --> [dist]
    end
    
    subgraph "Supporting Targets"
        [generate] ["generate (JavaCC)"]
        [clean]
        [dist-mixed-zip] ["dist-mixed-zip (Release)"]
    end
    
    [compile] --> [generate]
    [compile] --> [clean]
    [dist] --> [compile]
```

**Key Ant Targets**:

| Target | Description | Key Operations |
|--------|-------------|----------------|
| `generate` | Run JavaCC parser generator | Generates `TLAplusParser.java` from `tla+.jj` [tlatools/org.lamport.tlatools/customBuild.xml:106-122]() |
| `compile` | Compile Java sources | Compiles `src` to `class` with Java 11 target [tlatools/org.lamport.tlatools/customBuild.xml:145-165]() |
| `dist` | Create `tla2tools.jar` | Bundles classes and libraries like `jline` and `gson` [tlatools/org.lamport.tlatools/customBuild.xml:67-74]() |
| `test` | Run JUnit tests | Executes test suites with optional `test.halt` [tlatools/org.lamport.tlatools/customBuild.xml:137-141]() |

For details, see [Ant Build System](#5.3).

Sources: [tlatools/org.lamport.tlatools/customBuild.xml:67-165]()

## CI/CD Pipeline

The GitHub Actions workflows at [.github/workflows/main.yml]() and [.github/workflows/pr.yml]() implement continuous integration and deployment.

**CI/CD Workflow**

```mermaid
flowchart TB
    [Trigger]["Push/PR to master"] --> [Matrix]["Matrix (Ubuntu, macOS, Windows)"]
    [Matrix] --> [Setup]["Setup JDK 17"]
    [Setup] --> [AntTests]["Run Ant Tests (customBuild.xml)"]
    [AntTests] --> [MavenBuild]["Run Maven Build (Tycho)"]
    [MavenBuild] --> [Signing]["Code Signing & Notarization"]
    [Signing] --> [Artifacts]["Upload Release Artifacts"]
```

**Workflow Features**:
- **Matrix Build**: Runs on `ubuntu-latest`, `macos-latest`, and `windows-latest` [.github/workflows/main.yml:26-26]().
- **Code Signing**: Uses Comodo for Windows/Linux [.github/workflows/main.yml:103-124]() and Apple Developer ID for macOS.
- **Integration Testing**: Triggers builds for downstream projects like `tlaplus/CommunityModules` [.github/workflows/pr.yml:86-99]().

For details, see [CI/CD Pipeline](#5.4).

Sources: [.github/workflows/main.yml:18-38](), [.github/workflows/pr.yml:8-20](), [.github/workflows/pr.yml:86-99]()

## Release Process and Distribution

Distribution is handled through GitHub Releases, an INRIA server (dl.tlapl.us), and Maven Central.

**Release Procedures**:
- **Version Updates**: Versions are synchronized in `pom.xml` via the `<toolbox.version>` property [pom.xml:112-112]().
- **P2 Repository**: A P2 repository is generated for the Toolbox's internal update mechanism [pom.xml:63-64]().
- **Maven Central**: The `ossrh.xml` file configures distribution to Sonatype/Maven Central for the `tla2tools` artifact [tlatools/org.lamport.tlatools/ossrh.xml:47-56]().

For details, see [Release Process and Distribution](#5.5).

Sources: [pom.xml:63-112](), [tlatools/org.lamport.tlatools/ossrh.xml:1-90]()

## Testing Infrastructure

The testing infrastructure includes unit tests, long-running model checking tests, and UI validation.

- **JUnit Suites**: Covers core model checker logic and parser semantics executed via Ant [tlatools/org.lamport.tlatools/customBuild.xml:67-74]().
- **Performance Tests**: Scheduled workflows monitor TLC performance regressions by running against a baseline of examples [.github/workflows/perf.yml:1-82]().
- **Verification Tests**: Uses JPF (Java PathFinder) for formal verification of tool components [.github/workflows/pr.yml:101-116]().

For details, see [Testing Infrastructure](#5.6).

Sources: [tlatools/org.lamport.tlatools/customBuild.xml:91-103](), [.github/workflows/perf.yml:69-74](), [.github/workflows/pr.yml:101-116]()

---

# Page: Build System Overview

# Build System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pom.xml](pom.xml)
- [tlatools/org.lamport.tlatools/.classpath](tlatools/org.lamport.tlatools/.classpath)
- [tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF](tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF)
- [tlatools/org.lamport.tlatools/customBuild.xml](tlatools/org.lamport.tlatools/customBuild.xml)
- [tlatools/org.lamport.tlatools/lib/gson/gson-2.14.0.jar](tlatools/org.lamport.tlatools/lib/gson/gson-2.14.0.jar)
- [tlatools/org.lamport.tlatools/lib/javax.mail/mailapi-1.6.8.jar](tlatools/org.lamport.tlatools/lib/javax.mail/mailapi-1.6.8.jar)
- [tlatools/org.lamport.tlatools/lib/javax.mail/smtp-1.6.8.jar](tlatools/org.lamport.tlatools/lib/javax.mail/smtp-1.6.8.jar)
- [tlatools/org.lamport.tlatools/lib/vendored-jars.json](tlatools/org.lamport.tlatools/lib/vendored-jars.json)
- [tlatools/org.lamport.tlatools/ossrh.xml](tlatools/org.lamport.tlatools/ossrh.xml)
- [tlatools/org.lamport.tlatools/pom.xml](tlatools/org.lamport.tlatools/pom.xml)
- [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml](toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml)
- [toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml](toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml)
- [toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip](toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip)
- [toolbox/org.lamport.tla.toolbox.p2repository/category.xml](toolbox/org.lamport.tla.toolbox.p2repository/category.xml)
- [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target](toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target)
- [toolbox/org.lamport.tla.toolbox.product.product/pom.xml](toolbox/org.lamport.tla.toolbox.product.product/pom.xml)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java)
- [toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF](toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF)

</details>



## Purpose and Scope

This document describes the build infrastructure of the TLA+ Tools repository, explaining how source code is compiled, packaged, and distributed as both standalone command-line tools and Eclipse-based Toolbox applications. The build system coordinates Maven/Tycho for Eclipse artifacts and Ant for standalone tools, ensuring consistent versioning and multi-platform support.

For information about the CI/CD automation that executes these build systems, see [CI/CD Pipeline](#5.4). For release procedures and distribution channels, see [Release Process and Distribution](#5.5).

## Dual Build System Architecture

The repository employs two complementary build systems that share source code but produce different artifacts:

- **Maven/Tycho**: Builds the Eclipse RCP-based Toolbox application with OSGi bundles, features, and platform-specific installers. It manages 31+ modules [pom.xml:28-68]().
- **Ant**: Builds the standalone `tla2tools.jar` with embedded dependencies for command-line usage and provides specialized targets for parser generation via JavaCC [tlatools/org.lamport.tlatools/customBuild.xml:106-122]().

### Build System Overview Diagram

```mermaid
graph TB
    subgraph "Source Code"
        TLATools["tlatools/<br/>Java source"]
        Toolbox["toolbox/<br/>Eclipse plugins"]
        Tests["Test suites"]
    end
    
    subgraph "Maven/Tycho Build"
        ParentPOM["pom.xml<br/>Parent POM"]
        TychoPlugin["tycho-maven-plugin<br/>Eclipse build"]
        TargetPlatform["TLAToolbox.target<br/>Platform definition"]
        Features["Features<br/>31+ modules"]
    end
    
    subgraph "Ant Build"
        CustomBuild["customBuild.xml"]
        JavaCC["JavaCC parser generation"]
        Compile["Java compilation"]
        Dist["JAR packaging"]
    end
    
    subgraph "Build Artifacts"
        TLA2Tools["tla2tools.jar"]
        ToolboxZips["TLAToolbox-*.zip<br/>Linux/Win/Mac x86/ARM"]
        P2Repo["P2 repository"]
    end
    
    subgraph "Version Management"
        ToolboxVersion["toolbox.version<br/>property"]
        ProductVersion["product.version"]
        ManifestMF["MANIFEST.MF<br/>Bundle-Version"]
    end
    
    TLATools --> CustomBuild
    TLATools --> ParentPOM
    Toolbox --> ParentPOM
    
    CustomBuild --> JavaCC
    JavaCC --> Compile
    Compile --> Dist
    Dist --> TLA2Tools
    
    ParentPOM --> TychoPlugin
    TargetPlatform --> TychoPlugin
    TychoPlugin --> Features
    Features --> ToolboxZips
    Features --> P2Repo
    
    ToolboxVersion --> ProductVersion
    ToolboxVersion --> ManifestMF
    
    style TLA2Tools fill:#f9f9f9
    style ToolboxZips fill:#f9f9f9
```

**Sources:**
- [pom.xml:1-68]()
- [tlatools/org.lamport.tlatools/customBuild.xml:1-100]()
- [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:1-54]()

## Maven Parent POM Configuration

The root `pom.xml` orchestrates the multi-module build using Tycho version 4.0.13 [pom.xml:81-81](). It defines shared configuration for all child modules including compiler settings, signing credentials, and target platform resolution.

### Key Parent POM Properties

| Property | Value | Purpose |
|----------|-------|---------|
| `tycho-version` | 4.0.13 | Eclipse/OSGi build plugin version [pom.xml:81-81]() |
| `toolbox.version` | 1.8.0 | Current Toolbox release version [pom.xml:112-112]() |
| `project.build.sourceEncoding` | UTF-8 | Source file encoding [pom.xml:78-78]() |
| `keystore.path` | `${project.basedir}/../../keystore` | Code signing keystore location [pom.xml:89-89]() |
| `java.release` | 11 | Target Java version for Tycho compiler [pom.xml:158-158]() |

### Module Structure

The parent POM declares modules organized into core tools, OSGi bundles, and features [pom.xml:28-68]().

```mermaid
graph LR
    subgraph "Core Tools (non-OSGi)"
        TLAToolsModule["org.lamport.tlatools"]
    end
    
    subgraph "OSGi Bundles"
        TLAToolsAPI["org.lamport.tlatools.api"]
        TLAToolsDistributed["org.lamport.tlatools.impl.distributed"]
        Toolbox["org.lamport.tla.toolbox"]
        EditorBasic["org.lamport.tla.toolbox.editor.basic"]
        ToolTLC["org.lamport.tla.toolbox.tool.tlc"]
    end
    
    subgraph "Features"
        BaseFeature["org.lamport.tla.toolbox.feature.base"]
        StandaloneFeature["org.lamport.tla.toolbox.feature.standalone"]
    end
    
    subgraph "Product & Repository"
        Product["org.lamport.tla.toolbox.product.product"]
        P2Repository["org.lamport.tla.toolbox.p2repository"]
    end
    
    TLAToolsModule --> TLAToolsAPI
    Toolbox --> BaseFeature
    BaseFeature --> StandaloneFeature
    StandaloneFeature --> Product
    Product --> P2Repository
```

**Sources:**
- [pom.xml:28-68]()
- [pom.xml:76-120]()

## Tycho Configuration

Tycho extends Maven to build Eclipse RCP applications by resolving OSGi dependencies from P2 repositories instead of Maven Central.

### Target Platform Definition

The file `TLAToolbox.target` defines all Eclipse platform dependencies required for building the Toolbox, including Eclipse 4.29 [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:33-33](), Orbit dependencies like `com.google.gson` and `org.apache.commons.io` [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:13-14](), and specialized features like `de.vonloesch.pdf4eclipse` [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:36-36]() and JustJ JRE 17 [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:49-51]().

### Multi-Platform Build Configuration

The parent POM configures target platform environments for cross-platform builds, ensuring compatibility across different operating systems and architectures [pom.xml:252-290]().

**Sources:**
- [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:1-54]()

## Ant Build System for tla2tools.jar

The `customBuild.xml` Ant script builds the standalone `tla2tools.jar` containing TLC, SANY, PlusCal translator, and TLATeX. This script is used both for local development and within CI workflows [tlatools/org.lamport.tlatools/customBuild.xml:1-100]().

### Build Targets Flow

```mermaid
graph TD
    Info["info<br/>Display build info"]
    GitRevision["git-revision<br/>Get git metadata"]
    Clean["clean<br/>Delete class dirs"]
    Generate["generate<br/>JavaCC parser"]
    Compile["compile<br/>Java compilation"]
    Dist["dist<br/>Package JAR"]
    
    Info --> GitRevision
    GitRevision --> Clean
    Clean --> Generate
    Generate --> Compile
    Compile --> Dist
    
    style Dist fill:#f9f9f9
```

### Key Build Targets

- **`generate`**: Runs JavaCC to generate parser code from `javacc/tla+.jj` and normalizes line endings to LF [tlatools/org.lamport.tlatools/customBuild.xml:106-122]().
- **`compile`**: Compiles Java sources targeting Java 11 [tlatools/org.lamport.tlatools/customBuild.xml:145-168]().
- **`dist`**: Creates `tla2tools.jar` with manifest attributes including the short git revision and implementation title [tlatools/org.lamport.tlatools/customBuild.xml:348-405]().

**Sources:**
- [tlatools/org.lamport.tlatools/customBuild.xml:106-122]()
- [tlatools/org.lamport.tlatools/customBuild.xml:145-168]()
- [tlatools/org.lamport.tlatools/customBuild.xml:348-405]()

## Integration Between Maven and Ant

The Maven build for the `org.lamport.tlatools` module delegates to Ant using the `maven-antrun-plugin` during the `compile` and `clean` phases [tlatools/org.lamport.tlatools/pom.xml:61-112]().

```xml
<plugin>
    <groupId>org.apache.maven.plugins</groupId>
    <artifactId>maven-antrun-plugin</artifactId>
    <executions>
        <execution>
            <id>compile</id>
            <phase>compile</phase>
            <configuration>
                <target>
                    <ant antfile="customBuild.xml" inheritRefs="true">
                        <target name="default-maven" />
                    </ant>
                </target>
            </configuration>
            <goals>
                <goal>run</goal>
            </goals>
        </execution>
    </executions>
</plugin>
```

This integration ensures that the `tla2tools.jar` embedded in the Toolbox is consistent with the standalone version [tlatools/org.lamport.tlatools/pom.xml:125-131]().

**Sources:**
- [tlatools/org.lamport.tlatools/pom.xml:61-112]()

## Version Synchronization

Version consistency is maintained across multiple configuration files. The `toolbox.version` property in the parent POM [pom.xml:112-112]() must align with the version in the Eclipse product definition and other manifest files.

| File | Entity | Purpose |
|------|--------|---------|
| `pom.xml` | `toolbox.version` | Maven/Tycho build version [pom.xml:112-112]() |
| `MANIFEST.MF` | `Bundle-Version` | OSGi bundle version [tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF:5-5]() |
| `ossrh.xml` | `version` | Maven Central deployment version [tlatools/org.lamport.tlatools/ossrh.xml:20-20]() |

**Sources:**
- [pom.xml:109-112]()
- [tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF:5-5]()
- [tlatools/org.lamport.tlatools/ossrh.xml:20-20]()

## Code Signing Configuration

The build system supports code signing for secure distribution. The parent POM configures the `maven-jarsigner-plugin` with properties for keystore paths and aliases [pom.xml:172-181]().

**Sources:**
- [pom.xml:87-103]()
- [pom.xml:172-181]()

---

# Page: Maven/Tycho Multi-Module Build

# Maven/Tycho Multi-Module Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [general/docs/changelogs/ch1_8_0.md](general/docs/changelogs/ch1_8_0.md)
- [general/docs/changelogs/gh-1_8_0.jq](general/docs/changelogs/gh-1_8_0.jq)
- [pom.xml](pom.xml)
- [toolbox/org.lamport.tla.toolbox.doc/META-INF/MANIFEST.MF](toolbox/org.lamport.tla.toolbox.doc/META-INF/MANIFEST.MF)
- [toolbox/org.lamport.tla.toolbox.doc/pom.xml](toolbox/org.lamport.tla.toolbox.doc/pom.xml)
- [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml](toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml)
- [toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml](toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml)
- [toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip](toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip)
- [toolbox/org.lamport.tla.toolbox.p2repository/category.xml](toolbox/org.lamport.tla.toolbox.p2repository/category.xml)
- [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target](toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target)
- [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product](toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product)
- [toolbox/org.lamport.tla.toolbox.product.product/pom.xml](toolbox/org.lamport.tla.toolbox.product.product/pom.xml)
- [toolbox/org.lamport.tla.toolbox.product.standalone/plugin.xml](toolbox/org.lamport.tla.toolbox.product.standalone/plugin.xml)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/preferences/AutomaticUpdatesPreferencePage.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/preferences/AutomaticUpdatesPreferencePage.java)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ui/intro/ToolboxIntroPart.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ui/intro/ToolboxIntroPart.java)
- [toolbox/org.lamport.tla.toolbox.product.uitest/pom.xml](toolbox/org.lamport.tla.toolbox.product.uitest/pom.xml)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java)
- [toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF](toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF)

</details>



## Purpose and Scope

This document describes the Maven/Tycho-based build system that produces the Eclipse RCP-based TLA+ Toolbox and its associated plugins. The build generates platform-specific product distributions for Linux, Windows, and macOS (both x86_64 and aarch64).

For information about the Ant-based build of standalone `tla2tools.jar`, see [Ant Build System](#5.3). For details on the CI/CD pipeline that orchestrates both build systems, see [CI/CD Pipeline](#5.4).

## Module Structure

The build is organized as a Maven multi-module project with 31+ modules declared in the parent POM [pom.xml:28-68](). The module hierarchy consists of three main categories:

**Core Tool Modules** (non-OSGi and OSGi workers):
- `tlatools/org.lamport.tlatools`: Core TLA+ tools (SANY, TLC) [pom.xml:30-30]().
- `tlatools/org.lamport.tlatools.api`: OSGi API for distributed workers [pom.xml:33-33]().
- `tlatools/org.lamport.tlatools.impl.distributed`: Distributed worker implementation [pom.xml:34-34]().
- `tlatools/org.lamport.tlatools.consumer.distributed`: Worker consumer for distributed model checking [pom.xml:35-35]().

**Toolbox Bundle Modules**:
- `toolbox/org.lamport.tla.toolbox`: Base Toolbox plugin [pom.xml:38-38]().
- `toolbox/org.lamport.tla.toolbox.doc`: Help documentation [pom.xml:39-39]().
- `toolbox/org.lamport.tla.toolbox.editor.basic`: TLA+ editor [pom.xml:40-40]().
- `toolbox/org.lamport.tla.toolbox.tool.prover`: TLAPS integration [pom.xml:41-41]().
- `toolbox/org.lamport.tla.toolbox.tool.tla2tex`: LaTeX pretty-printer integration [pom.xml:42-42]().
- `toolbox/org.lamport.tla.toolbox.tool.tlc`: TLC model checker backend [pom.xml:43-43]().
- `toolbox/org.lamport.tla.toolbox.tool.tlc.ui`: TLC UI components [pom.xml:44-44]().
- `toolbox/org.lamport.tla.toolbox.product.standalone`: Standalone product definition [pom.xml:45-45]().

**Feature Modules** (aggregate bundles into installable units):
- `tlatools/org.lamport.tlatools.feature` [pom.xml:53-53]().
- `toolbox/org.lamport.tla.toolbox.feature.standalone`: Top-level assembly point for the Toolbox [pom.xml:61-61]().

**Product and Repository Modules**:
- `toolbox/org.lamport.tla.toolbox.p2repository`: P2 update site for distribution [pom.xml:64-64]().
- `toolbox/org.lamport.tla.toolbox.product.product`: Product materialization and packaging [pom.xml:67-67]().

### Build Entity Relationship
The following diagram illustrates how Maven modules relate to the final product assembly.

```mermaid
graph TD
    Parent["Parent POM (pom.xml)"]
    
    subgraph "Core Tools"
        TTools["org.lamport.tlatools"]
        TAPI["org.lamport.tlatools.api"]
        TDist["org.lamport.tlatools.impl.distributed"]
    end
    
    subgraph "Bundles"
        TBox["org.lamport.tla.toolbox"]
        TEditor["org.lamport.tla.toolbox.editor.basic"]
        TLCUI["org.lamport.tla.toolbox.tool.tlc.ui"]
    end
    
    subgraph "Features"
        FBase["org.lamport.tla.toolbox.feature.base"]
        FStandalone["org.lamport.tla.toolbox.feature.standalone"]
    end
    
    subgraph "Output"
        P2Repo["org.lamport.tla.toolbox.p2repository"]
        Product["org.lamport.tla.toolbox.product.product"]
    end
    
    Parent --> TTools
    Parent --> TBox
    Parent --> FStandalone
    Parent --> Product
    
    TTools --> FStandalone
    TBox --> FBase
    FBase --> FStandalone
    FStandalone --> Product
    FStandalone --> P2Repo
```
Sources: [pom.xml:28-68](), [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml:13-48]()

## Tycho Plugin Configuration

Tycho version 4.0.13 bridges Maven and Eclipse PDE (Plugin Development Environment) [pom.xml:81-81](). The parent POM configures several Tycho plugins to handle the OSGi lifecycle:

*   **tycho-maven-plugin**: Enables Tycho extensions for artifact types like `eclipse-plugin`, `eclipse-feature`, and `eclipse-repository` [pom.xml:148-152]().
*   **tycho-compiler-plugin**: Compiles Java code with OSGi bundle awareness, enforcing Java 11 release targets [pom.xml:154-161]().
*   **tycho-packaging-plugin**: Packages OSGi bundles and manages `MANIFEST.MF` metadata [pom.xml:163-171]().

The build enforces Maven 3.0+ and Java 11+ via the `maven-enforcer-plugin` [pom.xml:71-73](), [pom.xml:126-145]().

Sources: [pom.xml:71-73](), [pom.xml:126-171]()

## Target Platform Definition

The target platform (`TLAToolbox.target`) defines the environment against which the Toolbox is built and run. It specifies external dependencies from various P2 repositories:

*   **Eclipse Platform**: Version 4.29 (2023-09) [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:33-33]().
*   **Eclipse Orbit**: Provides third-party libraries like `gson`, `commons-io`, and `easymock` [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:10-17]().
*   **JustJ JRE**: Bundles a full OpenJDK 17 runtime into the final product via the `org.eclipse.justj.openjdk.hotspot.jre.full.feature.group` [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:49-50]().
*   **External Features**: Includes `Pdf4Eclipse` for PDF viewing and `EclipseGraphviz` for graph rendering [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:36-41]().

The target platform is configured in the parent POM to resolve dependencies during the build [pom.xml:219-250]().

Sources: [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:1-54](), [pom.xml:219-250]()

## Feature Assembly

Features aggregate related plugins and fragments into logical installable units. The `org.lamport.tla.toolbox.feature.standalone` feature serves as the top-level assembly point [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml:2-10]().

It includes:
*   **Internal features**: `base`, `editor`, `help`, `tlc`, `tla2tex`, `prover`, and `branding` [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml:13-48]().
*   **External features**: `org.eclipse.rcp`, `org.eclipse.emf.core`, `de.vonloesch.pdf4eclipse.feature`, and `com.abstratt.eclipsegraphviz.feature` [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml:30-87]().
*   **Platform-specific fragments**: Native filesystem fragments for Windows, Linux, and macOS (e.g., `org.eclipse.core.filesystem.macosx`) [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml:96-124]().

Sources: [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml:1-275]()

## Product Generation

The product definition (`org.lamport.tla.toolbox.product.product.product`) specifies the final application configuration, including the application ID `org.lamport.tla.toolbox.application` [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:4-4]().

### Configuration and Packaging
*   **VM Arguments**: Configures heap size (`-Xmx1024m`), garbage collection (`-XX:+UseParallelGC`), and the default workspace location (`-Dosgi.instance.area.default=@user.home/.tlaplus/`) [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:36-44]().
*   **JRE Bundling**: The product is configured to include a Java 17 JRE via the `org.eclipse.justj.openjdk.hotspot.jre.full` feature [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:79-79]().
*   **Materialization**: The `tycho-p2-director-plugin` materializes the product for multiple platforms during the `package` phase [toolbox/org.lamport.tla.toolbox.product.product/pom.xml:55-67]().
*   **Archiving**: Product binaries are archived into `.zip` files. For macOS, it is packaged as a `.app` bundle named `TLA+ Toolbox.app` [toolbox/org.lamport.tla.toolbox.product.product/pom.xml:69-93]().

### Code Entity to Product Mapping
This diagram shows how specific Java classes and configuration files map to the materialized Toolbox product.

```mermaid
graph LR
    subgraph "Source Entities"
        Adv["ApplicationWorkbenchWindowAdvisor.java"]
        Intro["ToolboxIntroPart.java"]
        ProdFile["org.lamport.tla.toolbox.product.product.product"]
        TargFile["TLAToolbox.target"]
    end
    
    subgraph "Build Process"
        Tycho["Tycho P2 Director"]
        JDeb["jdeb (Debian)"]
    end
    
    subgraph "Materialized Product"
        EXE["toolbox executable"]
        JRE["Bundled JRE 17 (JustJ)"]
        DEB["TLAToolbox.deb"]
    end
    
    Adv --> Tycho
    Intro --> Tycho
    ProdFile --> Tycho
    TargFile --> Tycho
    Tycho --> EXE
    Tycho --> JRE
    EXE --> JDeb
    JDeb --> DEB
```
Sources: [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java:22-23](), [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ui/intro/ToolboxIntroPart.java:81-81](), [toolbox/org.lamport.tla.toolbox.product.product/pom.xml:54-104](), [toolbox/org.lamport.tla.toolbox.product.product/pom.xml:107-118]()

## Multi-Platform Support

The build supports platform/architecture combinations defined in the `target-platform-configuration` [pom.xml:252-290]():
1.  **Linux**: `gtk/x86_64`.
2.  **Windows**: `win32/x86_64`.
3.  **macOS**: `cocoa/x86_64`.

Special handling for Linux includes the generation of a Debian package (`.deb`) using the `jdeb` plugin [toolbox/org.lamport.tla.toolbox.product.product/pom.xml:107-118](). This package excludes P2 metadata (`p2/`) to prevent conflicts between the OS package manager and the Toolbox's internal update manager [toolbox/org.lamport.tla.toolbox.product.product/pom.xml:174-174]().

Sources: [pom.xml:252-290](), [toolbox/org.lamport.tla.toolbox.product.product/pom.xml:106-186]()

## Code Signing and Versioning

*   **Signing**: JAR files are signed using the `maven-jarsigner-plugin`. Default credentials point to a dummy keystore [pom.xml:87-92](), which is overridden during production builds [pom.xml:172-199]().
*   **Versioning**: Versions are synchronized across multiple files. The `toolbox.version` property (e.g., `1.8.0`) [pom.xml:112-112]() must align with the product version in the `.product` file [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:4-4]().
*   **P2 Repository**: A P2 update site is generated in the `org.lamport.tla.toolbox.p2repository` module, allowing the Toolbox to discover and install updates via the `category.xml` definition [toolbox/org.lamport.tla.toolbox.p2repository/category.xml:1-19]().

Sources: [pom.xml:87-112](), [toolbox/org.lamport.tla.toolbox.product.product/org.lamport.tla.toolbox.product.product.product:4-4](), [toolbox/org.lamport.tla.toolbox.p2repository/category.xml:1-19]()

---

# Page: Ant Build System

# Ant Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/.classpath](tlatools/org.lamport.tlatools/.classpath)
- [tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF](tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF)
- [tlatools/org.lamport.tlatools/customBuild.xml](tlatools/org.lamport.tlatools/customBuild.xml)
- [tlatools/org.lamport.tlatools/lib/gson/gson-2.14.0.jar](tlatools/org.lamport.tlatools/lib/gson/gson-2.14.0.jar)
- [tlatools/org.lamport.tlatools/lib/javax.mail/mailapi-1.6.8.jar](tlatools/org.lamport.tlatools/lib/javax.mail/mailapi-1.6.8.jar)
- [tlatools/org.lamport.tlatools/lib/javax.mail/smtp-1.6.8.jar](tlatools/org.lamport.tlatools/lib/javax.mail/smtp-1.6.8.jar)
- [tlatools/org.lamport.tlatools/lib/vendored-jars.json](tlatools/org.lamport.tlatools/lib/vendored-jars.json)
- [tlatools/org.lamport.tlatools/ossrh.xml](tlatools/org.lamport.tlatools/ossrh.xml)
- [tlatools/org.lamport.tlatools/pom.xml](tlatools/org.lamport.tlatools/pom.xml)

</details>



## Purpose and Scope

The Ant Build System in the TLA+ Tools repository is responsible for building the standalone `tla2tools.jar` artifact, which packages TLC, SANY, and other core tools into a single executable JAR file. Unlike the Maven/Tycho build system which handles Eclipse plugin artifacts and the Toolbox, the Ant build focuses on creating command-line tools for standalone use and release to Maven Central via OSSRH.

The Ant build is defined in `tlatools/org.lamport.tlatools/customBuild.xml` and provides targets for compilation, testing, distribution packaging, JavaCC parser generation, and GraalVM native image compilation.

**Sources:** [tlatools/org.lamport.tlatools/customBuild.xml:1-117](), [tlatools/org.lamport.tlatools/pom.xml:18-36](), [tlatools/org.lamport.tlatools/ossrh.xml:17-22]()

## Build System Architecture

The following diagram shows how the Ant build system integrates with the overall build infrastructure and the external dependencies.

**Diagram: Build System Data Flow**
```mermaid
graph TB
    subgraph "Maven Build (Entry Point)"
        MavenPOM["pom.xml (Parent)"]
        TlaPOM["org.lamport.tlatools/pom.xml"]
        AntRunPlugin["maven-antrun-plugin"]
    end
    
    subgraph "Ant Build System (customBuild.xml)"
        Properties["project.properties"]
        
        subgraph "Key Build Targets"
            Generate["generate (JavaCC)"]
            Compile["compile (javac)"]
            Dist["dist (jar)"]
            Test["test (junit)"]
        end
    end
    
    subgraph "External Dependencies (lib/)"
        JavaCCJar["javacc-4.0.jar"]
        JLineJars["jline-*.jar"]
        GsonJar["gson-2.14.0.jar"]
        LSP4JJars["org.eclipse.lsp4j.*.jar"]
    end
    
    subgraph "Output Artifacts"
        ClassDir["class/"]
        DistJar["dist/tla2tools.jar"]
        TestReports["target/surefire-reports/"]
    end
    
    TlaPOM -->|invokes| AntRunPlugin
    AntRunPlugin -->|executes| AntCompile["ant default-maven"]
    AntCompile --> Generate
    AntCompile --> Compile
    AntCompile --> Dist
    
    Generate -->|uses| JavaCCJar
    Compile -->|outputs| ClassDir
    Dist -->|embeds| JLineJars
    Dist -->|embeds| GsonJar
    Dist -->|embeds| LSP4JJars
    Dist -->|creates| DistJar
    
    Test -->|generates| TestReports
```

**Sources:** [tlatools/org.lamport.tlatools/customBuild.xml:1-117](), [tlatools/org.lamport.tlatools/pom.xml:61-112](), [tlatools/org.lamport.tlatools/lib/vendored-jars.json:31-35]()

## Build Targets and Dependencies

The `customBuild.xml` file defines several key targets with specific dependency chains.

| Target | Description | Dependencies |
| :--- | :--- | :--- |
| `default` | Standard build for local development | `info`, `compile`, `compile-test`, `test`, `dist`, `test-dist` |
| `default-maven` | Invoked by Maven during the build lifecycle | `info`, `compile`, `compile-test`, `dist`, `test-dist` |
| `generate` | Runs JavaCC to generate SANY parser files | None |
| `compile` | Compiles Java source code to `class/` | `clean`, `generate` |
| `dist` | Creates the standalone `tla2tools.jar` | `compile` |
| `test` | Runs the JUnit test suite | `compile-test` |
| `dist-mixed-zip` | Produces a release zip with tools and modules | `compile` |
| `default-release` | Produces a release distribution | `compile`, `dist-mixed-zip` |

**Sources:** [tlatools/org.lamport.tlatools/customBuild.xml:67-89]()

## Parser Generation

The `generate` target uses JavaCC 4.0 to generate the TLA+ parser from the grammar file `javacc/tla+.jj`.

**Diagram: SANY Parser Generation Pipeline**
```mermaid
graph LR
    Grammar["javacc/tla+.jj"]
    JavaCC["lib/javacc-4.0.jar"]
    
    Grammar -->|input| Generate["ant generate"]
    JavaCC -->|tool| Generate
    
    Generate -->|outputs| ParserCode["src/tla2sany/parser/TLAplusParser.java"]
    Generate -->|outputs| TokenManager["src/tla2sany/parser/TLAplusParserTokenManager.java"]
    Generate -->|outputs| Constants["src/tla2sany/parser/TLAplusParserConstants.java"]
    Generate -->|docs| ParserHTML["javacc/tla+.html"]
    
    ParserCode -->|normalize| FixCRLF["fixcrlf (LF)"]
```

Because JavaCC emits platform-native line endings, the build system uses `fixcrlf` to normalize generated files to `LF` to ensure consistency across Windows, macOS, and Linux [tlatools/org.lamport.tlatools/customBuild.xml:117-122](). This is critical for CI/CD checks that verify if the grammar and generated code are in sync.

**Sources:** [tlatools/org.lamport.tlatools/customBuild.xml:106-122](), [tlatools/org.lamport.tlatools/lib/vendored-jars.json:46-50]()

## Compilation Process

The `compile` target handles the Java compilation with specific settings:
* **Java Release**: 11 [tlatools/org.lamport.tlatools/customBuild.xml:11]().
* **Encoding**: UTF-8 [tlatools/org.lamport.tlatools/customBuild.xml:164]().
* **Unsafe Access**: The build explicitly acknowledges the use of `sun.misc.Unsafe` in `tlc2.tool.fp.LongArray` for manual memory management [tlatools/org.lamport.tlatools/customBuild.xml:147-156](). The `tycho-compiler-plugin` is also configured to ignore forbidden `sun.misc.Unsafe` imports [tlatools/org.lamport.tlatools/pom.xml:114-123]().

After compilation, non-Java resources (standard modules `.tla`, configuration files `.cfg`) are copied from `src/` to `class/` to be included in the final JAR [tlatools/org.lamport.tlatools/customBuild.xml:170-181]().

**Sources:** [tlatools/org.lamport.tlatools/customBuild.xml:134-182](), [tlatools/org.lamport.tlatools/.classpath:1-37](), [tlatools/org.lamport.tlatools/pom.xml:114-123]()

## Distribution and `tla2tools.jar` Creation

The `dist` target creates the standalone `tla2tools.jar` by extracting external library JARs and repacking them with the compiled TLA+ tools classes.

### Dependency Embedding
The build system extracts the following libraries into the final JAR:
* **JLine**: `jline-terminal`, `jline-console`, `jline-builtins`, and `jline-reader` (v3.25.0) for the TLC REPL [tlatools/org.lamport.tlatools/customBuild.xml:213-231]().
* **Gson**: `gson-2.14.0.jar` for JSON trace serialization [tlatools/org.lamport.tlatools/customBuild.xml:233-237](), [tlatools/org.lamport.tlatools/lib/vendored-jars.json:31-35]().
* **LSP4J**: For the TLC Debugger (DAP support) [tlatools/org.lamport.tlatools/customBuild.xml:291-346]().
* **Mail API**: `javax.mail` for distributed TLC notifications [tlatools/org.lamport.tlatools/customBuild.xml:191-211]().

### Manifest Configuration
The JAR manifest is configured with:
* **Main-Class**: `tlc2.TLC` [tlatools/org.lamport.tlatools/customBuild.xml:381]().
* **Git Metadata**: `X-Git-ShortRevision`, `X-Git-Branch`, and `X-Git-Tag` are extracted using the `jgit-buildnumber` task and written to the manifest [tlatools/org.lamport.tlatools/customBuild.xml:48-56](), [tlatools/org.lamport.tlatools/customBuild.xml:390-394]().

**Sources:** [tlatools/org.lamport.tlatools/customBuild.xml:185-406](), [tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF:1-57](), [tlatools/org.lamport.tlatools/lib/vendored-jars.json:66-70]()

## GraalVM Native Image Support

The build system includes an experimental target `dist-sany-graal-native` to compile the SANY parser into a native executable using GraalVM.

**Diagram: Native Image Compilation**
```mermaid
graph LR
    Jar["dist/tla2tools.jar"]
    GraalTool["native-image (GraalVM)"]
    
    Jar -->|input| GraalTool
    GraalTool -->|Main: tla2sany.SANY| NativeBinary["sany (executable)"]
    
    subgraph "Native Options"
        Opt1["-H:+UnlockExperimentalVMOptions"]
        Opt2["-H:IncludeResources=tla2sany/.*"]
        Opt3["-Os (Optimize for size)"]
    end
    
    Opt1 --> GraalTool
    Opt2 --> GraalTool
    Opt3 --> GraalTool
```

**Sources:** [tlatools/org.lamport.tlatools/customBuild.xml:408-421]()

## Test Infrastructure

The Ant build system manages a complex test suite divided into several categories:

1. **Sequential Tests**: Distributed TLC tests that require exclusive port binding [tlatools/org.lamport.tlatools/customBuild.xml:482-531]().
2. **Parallel Tests**: Standard unit tests run using multiple threads (controlled by the `threads` property, defaulting to available processors) [tlatools/org.lamport.tlatools/customBuild.xml:602-669]().
3. **Long-running Tests**: Specifically identified slow tests (e.g., `Test27`, `OffHeapDiskFPSetTest`) [tlatools/org.lamport.tlatools/customBuild.xml:585-599]().
4. **Verification Tests**: Integration tests utilizing specialized test folders [tlatools/org.lamport.tlatools/customBuild.xml:94](), [tlatools/org.lamport.tlatools/.classpath:7-8]().

**Sources:** [tlatools/org.lamport.tlatools/customBuild.xml:473-701](), [tlatools/org.lamport.tlatools/.classpath:4-8](), [tlatools/org.lamport.tlatools/pom.xml:24-30]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/perf.yml](.github/workflows/perf.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/rrsync-inria.yml](.github/workflows/rrsync-inria.yml)
- [general/performance/Bloemen/BloemenSCC.tla](general/performance/Bloemen/BloemenSCC.tla)
- [general/performance/Bloemen/MC.cfg](general/performance/Bloemen/MC.cfg)
- [general/performance/Bloemen/MC.tla](general/performance/Bloemen/MC.tla)
- [general/performance/EWD840/EWD840.tla](general/performance/EWD840/EWD840.tla)
- [general/performance/EWD840/MC.cfg](general/performance/EWD840/MC.cfg)
- [general/performance/EWD840/MC.tla](general/performance/EWD840/MC.tla)
- [general/performance/Ghostferry/MC.cfg](general/performance/Ghostferry/MC.cfg)
- [general/performance/Ghostferry/MC.tla](general/performance/Ghostferry/MC.tla)
- [general/performance/Ghostferry/README.md](general/performance/Ghostferry/README.md)
- [general/performance/Ghostferry/ghostferry.tla](general/performance/Ghostferry/ghostferry.tla)
- [general/performance/Grid5k/Grid5k.tla](general/performance/Grid5k/Grid5k.tla)
- [general/performance/Grid5k/MC.cfg](general/performance/Grid5k/MC.cfg)
- [general/performance/Grid5k/MC.tla](general/performance/Grid5k/MC.tla)
- [tlatools/org.lamport.tlatools/lib/javacc-4.0.jar](tlatools/org.lamport.tlatools/lib/javacc-4.0.jar)
- [toolbox/org.lamport.tla.toolbox.product.product/entitlements.plist](toolbox/org.lamport.tla.toolbox.product.product/entitlements.plist)

</details>



This page documents the GitHub Actions-based continuous integration and continuous deployment (CI/CD) pipeline for the TLA+ Tools repository. The pipeline automates building, testing, signing, and distributing both the TLC command-line tools and the Eclipse-based TLA+ Toolbox across multiple platforms.

For information about the Maven/Tycho build system itself, see [5.2](). For the Ant build system, see [5.3](). For the complete release process, see [5.5]().

## Workflow Overview

The CI/CD pipeline consists of several GitHub Actions workflows that orchestrate building, testing, and deploying the TLA+ Tools across multiple platforms.

**Main CI/CD Workflow Architecture**

```mermaid
graph TB
    Trigger["Workflow Triggers"]
    PushMaster["push to master"]
    WorkflowDispatch["workflow_dispatch"]
    RepoDispatch["repository_dispatch"]
    
    Matrix["Build Matrix"]
    Ubuntu["ubuntu-latest"]
    MacOS["macos-latest"]
    Windows["windows-latest"]
    
    Setup["Environment Setup"]
    JDK17["JDK 17"]
    Cache["Maven Cache"]
    Credentials["Credentials Setup"]
    
    Test["Test Phase"]
    AntTests["Ant TLC Tests"]
    JUnitReport["JUnit Reports"]
    
    Build["Build Phase"]
    MavenBuild["Maven/Tycho Build"]
    AntBuild["Ant tla2tools.jar"]
    
    Sign["Code Signing"]
    ComodoCert["Comodo Certificate<br/>Windows/Linux"]
    AppleCert["Apple Developer ID<br/>macOS"]
    Notarization["Apple Notarization"]
    
    Artifacts["Artifacts"]
    TLA2Tools["tla2tools.jar"]
    ToolboxZips["Toolbox Platform ZIPs"]
    DebPackage[".deb Package"]
    
    Deploy["Deployment"]
    GitHubReleases["GitHub Releases"]
    INRIA["INRIA Server<br/>dl.tlapl.us"]
    MavenCentral["Maven Central"]
    
    Trigger --> PushMaster
    Trigger --> WorkflowDispatch
    Trigger --> RepoDispatch
    
    PushMaster --> Matrix
    WorkflowDispatch --> Matrix
    RepoDispatch --> Matrix
    
    Matrix --> Ubuntu
    Matrix --> MacOS
    Matrix --> Windows
    
    Ubuntu --> Setup
    MacOS --> Setup
    Windows --> Setup
    
    Setup --> JDK17
    Setup --> Cache
    Setup --> Credentials
    
    Credentials --> Test
    
    Test --> AntTests
    AntTests --> JUnitReport
    
    JUnitReport --> Build
    
    Build --> MavenBuild
    Build --> AntBuild
    
    MavenBuild --> Sign
    
    Sign --> ComodoCert
    Sign --> AppleCert
    AppleCert --> Notarization
    
    ComodoCert --> Artifacts
    Notarization --> Artifacts
    
    Artifacts --> TLA2Tools
    Artifacts --> ToolboxZips
    
    Ubuntu --> Deploy
    Deploy --> GitHubReleases
    Deploy --> INRIA
    Deploy --> MavenCentral
```

**Sources:**
- [.github/workflows/main.yml:1-38]()
- [.github/workflows/pr.yml:1-16]()

## Workflow Triggers and Contexts

The pipeline uses distinct workflows with different triggering mechanisms and execution contexts.

### main.yml: Production CI/CD

The primary workflow executes on pushes to the `master` branch and handles full build, test, sign, and deploy operations.

**Triggers:**
- `push` events to the `master` branch [.github/workflows/main.yml:11-14]()
- `workflow_dispatch` for manual execution with optional `failfast` parameter [.github/workflows/main.yml:5-10]()
- `repository_dispatch` for external triggers [.github/workflows/main.yml:4]()

**Matrix Configuration:** [.github/workflows/main.yml:24-37]()

| Operating System | Maven Command | Toolbox Products Generated |
|-----------------|---------------|---------------------------|
| `ubuntu-latest` | `xvfb-run mvn` | Linux x86_64, Linux ARM64, Windows x86_64 |
| `macos-latest` | `mvn -Dmaven.test.skip=true` | macOS x86_64, macOS ARM64 |
| `windows-latest`| Default `mvn` | Validation only |

### pr.yml: Pull Request Validation

A streamlined workflow for validating pull requests.

**Key Features:**
- Runs on `pull_request` events [.github/workflows/pr.yml:2]()
- Includes `concurrency` group for automatic cancellation of outdated builds [.github/workflows/pr.yml:3-5]()
- Verifies grammar synchronization via `ant generate` and `git status` [.github/workflows/pr.yml:35-41]()
- Performs integration testing by building `tlaplus/CommunityModules` [.github/workflows/pr.yml:86-100]()

### perf.yml: Performance Regression

Executes TLC performance tests on a schedule or manual trigger [.github/workflows/perf.yml:1-10](). It uses a specialized ARM64 runner (`c7gd.4xlarge`) [.github/workflows/perf.yml:14-17]() and compares current results against previous runs [.github/workflows/perf.yml:43-56]().

## Environment Setup and Dependencies

### Java Configuration

The pipeline standardizes on JDK 17 for builds [.github/workflows/main.yml:57-62](). However, specialized jobs like JPF verification use JDK 11 [.github/workflows/pr.yml:109-114]().

### Maven Repository Caching

To accelerate builds, the Maven repository cache (`~/.m2/repository`) is restored and saved [.github/workflows/main.yml:67-73]().

### Line Ending Normalization

On Windows runners, git is configured to use `input` for `core.autocrlf` [.github/workflows/main.yml:40-46](). This is critical because the `generate` target in `customBuild.xml` (invoked via `ant generate`) normalizes JavaCC output to LF, and mismatches would cause the grammar sync check to fail [.github/workflows/pr.yml:35-41]().

## Credential and Secret Management

### Comodo Code Signing Certificate Setup

The Comodo certificate is stored as a combined PEM secret and converted to PKCS12 format for use by the `keytool` and Maven `jarsigner` plugin.

**Ubuntu Implementation:** [.github/workflows/main.yml:109-115]()
1. Export PEM to PKCS12 using `openssl pkcs12 -legacy`.
2. Import PKCS12 into a JKS keystore at `~/.m2/ComodoCertificate.jks`.

**macOS Implementation:** [.github/workflows/main.yml:116-123]()
Similar to Ubuntu but without the `-legacy` flag.

### Maven Settings

The workflow injects a custom `settings.xml` into the environment to provide credentials for code signing and repository uploads [.github/workflows/main.yml:98-102]().

## Test Execution

### TLC Unit Tests

Tests are executed using Ant's `customBuild.xml`.

```bash
ant -f tlatools/org.lamport.tlatools/customBuild.xml info compile compile-test test \
  -Dtest.halt=${{ inputs.failfast || 'false' }}
```

**Sources:**
- [.github/workflows/main.yml:137-141]()
- [.github/workflows/pr.yml:52-57]()

### JUnit Report Generation

The pipeline uses `ant test-report` to generate a consolidated HTML report [.github/workflows/main.yml:142-144](). Results are published as GitHub check runs using `mikepenz/action-junit-report` [.github/workflows/main.yml:155-159]().

## Build Process

### Ant Build (tla2tools.jar)

The standalone tools are built via the `dist` target in `customBuild.xml` [.github/workflows/pr.yml:52-53](). This produces the `tla2tools.jar` artifact used by the CLI and distributed via Maven Central.

### Maven/Tycho Build (Toolbox)

The Eclipse-based Toolbox is built using Maven and the Tycho plugin [.github/workflows/pr.yml:141-146]().

## Code Signing and Notarization

### macOS Signing Architecture

macOS builds require a specialized signing and notarization process to run on modern macOS versions without security warnings.

```mermaid
graph TD
    subgraph "macOS Runner"
        A["Unzip Product"] --> B["codesign --entitlements entitlements.plist"]
        B --> C["ditto (re-zip)"]
        C --> D["xcrun notarytool submit"]
        D --> E["xcrun notarytool wait"]
    end
    
    subgraph "Code Entities"
        PLIST["entitlements.plist"]
        MACOS_WORKFLOW[".github/workflows/main.yml"]
    end
    
    MACOS_WORKFLOW -- "uses" --> PLIST
```

**Entitlements:**
The `entitlements.plist` file grants specific permissions required by the embedded JRE, such as JIT compilation (`com.apple.security.cs.allow-jit`) and debugger support (`com.apple.security.cs.debugger`) [toolbox/org.lamport.tla.toolbox.product.product/entitlements.plist:5-16]().

**Sources:**
- [toolbox/org.lamport.tla.toolbox.product.product/entitlements.plist:1-18]()
- [.github/workflows/main.yml:117-123]()

## Artifact Generation and Distribution

### Artifact Mapping

| Artifact | Source Path | Target Distribution |
|----------|-------------|---------------------|
| `tla2tools.jar` | `tlatools/org.lamport.tlatools/dist/` | GitHub Releases, INRIA, Maven Central |
| Toolbox ZIPs | `toolbox/org.lamport.tla.toolbox.product.product/target/products/` | GitHub Releases, INRIA |
| Unit Test Results| `tlatools/org.lamport.tlatools/target/surefire-reports/` | GitHub Action Artifacts |

### Distribution Channels

1. **GitHub Releases:** Artifacts are uploaded to a draft release [.github/workflows/main.yml:33]().
2. **INRIA Server:** Files are uploaded to `upload.tlapl.us` using `rsync` over SSH [.github/workflows/rrsync-inria.yml:34-37]().

**Sources:**
- [.github/workflows/main.yml:145-154]()
- [.github/workflows/pr.yml:80-85]()
- [.github/workflows/rrsync-inria.yml:19-37]()

---

# Page: Release Process and Distribution

# Release Process and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/perf.yml](.github/workflows/perf.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/rrsync-inria.yml](.github/workflows/rrsync-inria.yml)
- [general/docs/git.txt](general/docs/git.txt)
- [general/docs/microsoft-release.txt](general/docs/microsoft-release.txt)
- [general/performance/Bloemen/BloemenSCC.tla](general/performance/Bloemen/BloemenSCC.tla)
- [general/performance/Bloemen/MC.cfg](general/performance/Bloemen/MC.cfg)
- [general/performance/Bloemen/MC.tla](general/performance/Bloemen/MC.tla)
- [general/performance/EWD840/EWD840.tla](general/performance/EWD840/EWD840.tla)
- [general/performance/EWD840/MC.cfg](general/performance/EWD840/MC.cfg)
- [general/performance/EWD840/MC.tla](general/performance/EWD840/MC.tla)
- [general/performance/Ghostferry/MC.cfg](general/performance/Ghostferry/MC.cfg)
- [general/performance/Ghostferry/MC.tla](general/performance/Ghostferry/MC.tla)
- [general/performance/Ghostferry/README.md](general/performance/Ghostferry/README.md)
- [general/performance/Ghostferry/ghostferry.tla](general/performance/Ghostferry/ghostferry.tla)
- [general/performance/Grid5k/Grid5k.tla](general/performance/Grid5k/Grid5k.tla)
- [general/performance/Grid5k/MC.cfg](general/performance/Grid5k/MC.cfg)
- [general/performance/Grid5k/MC.tla](general/performance/Grid5k/MC.tla)
- [tlatools/org.lamport.tlatools/lib/javacc-4.0.jar](tlatools/org.lamport.tlatools/lib/javacc-4.0.jar)
- [toolbox/org.lamport.tla.toolbox.product.product/entitlements.plist](toolbox/org.lamport.tla.toolbox.product.product/entitlements.plist)

</details>



This document describes the release process for TLA+ Tools and the TLA+ Toolbox, including version management, build pipeline, code signing, artifact packaging, and distribution across various channels.

## Overview

The TLA+ project produces multiple artifacts for different platforms and distribution channels. The release process is primarily automated through GitHub Actions, with manual steps required for version updates and final release publication. Releases target three main distribution channels:

- **GitHub Releases**: Primary download location for end users.
- **INRIA Server** (`upload.tlapl.us`): Update site for Eclipse P2 and mirrors.
- **Maven Central**: Repository for `tla2tools.jar` dependency consumers.

## Version Management

Version numbers must be synchronized across multiple files before initiating a release build to ensure consistency across the IDE and command-line tools.

### Version Locations

```mermaid
graph TB
    subgraph "Version Definitions"
        POM["pom.xml<br/>product.version property"]
        PRODUCT["org.lamport.tla.toolbox.product.product.product<br/>product version attribute"]
        MANIFEST["MANIFEST.MF files<br/>Bundle-Version"]
        PLUGIN["plugin.xml<br/>aboutText property"]
        INTRO["ToolboxWelcomeView.java<br/>version string"]
    end
    
    subgraph "Build Artifacts"
        JAR["tla2tools.jar"]
        TOOLBOX["TLAToolbox-{version}-{platform}.zip"]
        DEB["TLAToolbox-{version}.deb"]
        P2["P2 Repository"]
    end
    
    POM -->|Maven property| TOOLBOX
    POM -->|Maven property| DEB
    PRODUCT -->|Product definition| TOOLBOX
    PRODUCT -->|P2 metadata| P2
    MANIFEST -->|OSGi bundle| TOOLBOX
    
    style POM stroke-dasharray: 5 5
    style PRODUCT stroke-dasharray: 5 5
```

**Sources:** [general/docs/microsoft-release.txt:38-71](), [tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF:5]()

### Required Version Updates

| File Path | Location | Format |
|-----------|----------|--------|
| `toolbox/org.lamport.tla.toolbox.product.product/pom.xml` | `product.version` property (line 55) | `X.Y.Z` |
| `org.lamport.tla.toolbox.product.product.product` | Overview/Branding tabs | `X.Y.Z` |
| `org.lamport.tla.toolbox.product.standalone/plugin.xml` | `aboutText` property (line 41) | Human-readable with date |
| `ToolboxWelcomeView.java` | Update date and version | Human-readable with date |
| `META-INF/MANIFEST.MF` | `Bundle-Version` (line 5) | `X.Y.Z.qualifier` |

**Sources:** [general/docs/microsoft-release.txt:41-71](), [tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF:5]()

### Maven and OSGi Versioning
- **SNAPSHOT Builds**: Use `-SNAPSHOT` suffix for Maven POM versions during development.
- **Qualifiers**: The `.qualifier` segment in OSGi bundle versions is automatically replaced by Tycho during build [general/docs/microsoft-release.txt:59]().
- **Validation**: Do not manually set the qualifier segment (e.g., `.f`) as it breaks SNAPSHOT builds requiring the literal `.qualifier` string [general/docs/microsoft-release.txt:63-66]().

## Build Pipeline

The release build is orchestrated by GitHub Actions running on Linux, macOS, and Windows to produce platform-specific artifacts.

### Pipeline Architecture

```mermaid
graph TB
    subgraph "Trigger"
        PUSH["Push to master"]
        DISPATCH["Workflow dispatch"]
    end
    
    subgraph "Ubuntu Build"
        L_SETUP["Setup JDK 17<br/>GPG & SSH Keys<br/>Comodo Cert"]
        L_TEST["Run TLC Tests<br/>ant test"]
        L_BUILD["Maven Build<br/>xvfb-run mvn verify"]
        L_TOOLS["tla2tools.jar<br/>ant dist"]
        L_SIGN["Sign JARs<br/>maven-jarsigner-plugin"]
    end
    
    subgraph "macOS Build"
        M_SETUP["Setup JDK 17<br/>Apple Certs"]
        M_BUILD["Maven Build<br/>mvn -Dmaven.test.skip=true"]
        M_NOTARIZE["Notarize<br/>xcrun notarytool"]
    end
    
    subgraph "Upload"
        GH_REL["GitHub Release<br/>The Clarke release"]
        INRIA["INRIA Server<br/>rsync to upload.tlapl.us"]
        MAVEN["Maven Central"]
    end
    
    PUSH --> L_SETUP
    DISPATCH --> L_SETUP
    L_SETUP --> L_TEST --> L_BUILD
    L_BUILD --> L_TOOLS --> L_SIGN
    L_SIGN --> GH_REL
    L_SIGN --> INRIA
    
    M_SETUP --> M_BUILD --> M_NOTARIZE --> GH_REL
```

**Sources:** [.github/workflows/main.yml:18-124](), [.github/workflows/main.yml:31-37]()

### Build Steps by Platform

#### Linux (Ubuntu) Build
1. **Environment Setup**: Configures JDK 17, imports GPG private keys for APT signing, and sets up SSH keys for INRIA uploads [.github/workflows/main.yml:57-91]().
2. **Comodo Code Signing**: Imports the Comodo certificate into a JKS keystore for Maven to sign artifacts [.github/workflows/main.yml:93-115]().
3. **TLC Testing**: Executes the full test suite via `ant -f tlatools/org.lamport.tlatools/customBuild.xml test` [.github/workflows/main.yml:137-141]().
4. **Toolbox Build**: Runs Maven with `xvfb-run` to handle UI-related tests during the Tycho build [.github/workflows/main.yml:32]().

#### macOS Build
1. **Toolbox Compilation**: Runs Maven with `mvn -Dmaven.test.skip=true` to generate the macOS application bundle [.github/workflows/main.yml:29]().
2. **JRE Bundling**: Uses JustJ to bundle a JRE with the Toolbox.
3. **Notarization**: The application is signed and submitted to Apple's notarization service [.github/workflows/main.yml:117-123]().

## Code Signing and Notarization

Code signing ensures artifact authenticity and enables platform security features like Gatekeeper on macOS.

### Signing Methods

| Artifact | Tool | Identity/Key |
|----------|------|--------------|
| `tla2tools.jar` | `maven-jarsigner-plugin` | Comodo Certificate [.github/workflows/main.yml:114]() |
| `.deb` Package | `gpg` | GPG Private Key [.github/workflows/main.yml:79]() |
| macOS App | `codesign` | Developer ID Application (entitlements.plist) |
| Linux/Windows Zips | Comodo | ComodoCertificate.jks [.github/workflows/main.yml:114]() |

**Sources:** [.github/workflows/main.yml:77-124](), [toolbox/org.lamport.tla.toolbox.product.product/entitlements.plist:1-18]()

## Artifact Packaging

### Toolbox Distributions
The Toolbox is packaged for multiple platforms using the Eclipse Product Export Wizard or Maven/Tycho [.github/workflows/main.yml:34-36]().

- **Linux (x86_64)**: `TLAToolbox-1.8.0-linux.gtk.x86_64.zip`
- **Linux (AArch64)**: `TLAToolbox-1.8.0-linux.gtk.aarch64.zip`
- **Windows**: `TLAToolbox-1.8.0-win32.win32.x86_64.zip`
- **macOS**: `TLAToolbox-1.8.0-macosx.cocoa.x86_64.zip`

### Command-Line Tools (tla2tools.jar)
Built using the `dist` target in `customBuild.xml` [.github/workflows/pr.yml:53](). This JAR contains TLC, SANY, and PlusCal. The artifact is uploaded during CI for validation [.github/workflows/pr.yml:80-85]().

## Distribution Channels

### GitHub Releases
Automated via GitHub Actions. The pipeline queries for a draft release (typically named "The Clarke release"), and uploads fresh binaries [.github/workflows/main.yml:33]().

### INRIA Server
Used for hosting the P2 update repository. Uploads are performed via `rsync` to `upload.tlapl.us` using restricted SSH keys (`rrsync`) [.github/workflows/rrsync-inria.yml:19-37]().

### Maven Central
The project deploys `tla2tools.jar` to Maven Central to support downstream projects like `CommunityModules`.

### APT Repository
For Debian/Ubuntu users, an APT repository is maintained, allowing for `apt-get install tlatoolbox` using the GPG key imported during the build [.github/workflows/main.yml:77-83]().

## Testing Infrastructure

Before distribution, several test suites are executed:
- **Unit Tests**: JUnit tests for TLC core logic via Ant [.github/workflows/main.yml:137-141]().
- **Integration Tests**: Building `CommunityModules` against the new `tla2tools.jar` [.github/workflows/pr.yml:94-99]().
- **Performance Tests**: Scheduled regression tests for TLC, comparing current results against previous runs [.github/workflows/perf.yml:69-74]().
- **JPF Verification**: Model checking the tools themselves using Java PathFinder [.github/workflows/pr.yml:115-116]().

**Sources:** [.github/workflows/main.yml:137-147](), [.github/workflows/pr.yml:94-99](), [.github/workflows/perf.yml:69-74](), [.github/workflows/pr.yml:115-116]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [general/ide/TLA.setup](general/ide/TLA.setup)
- [general/performance/Grid5k.tla](general/performance/Grid5k.tla)
- [general/performance/measure.sh](general/performance/measure.sh)
- [general/performance/measureFPSet.sh](general/performance/measureFPSet.sh)
- [tlatools/org.lamport.tlatools/.classpath](tlatools/org.lamport.tlatools/.classpath)
- [tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF](tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF)
- [tlatools/org.lamport.tlatools/customBuild.xml](tlatools/org.lamport.tlatools/customBuild.xml)
- [tlatools/org.lamport.tlatools/lib/gson/gson-2.14.0.jar](tlatools/org.lamport.tlatools/lib/gson/gson-2.14.0.jar)
- [tlatools/org.lamport.tlatools/lib/javax.mail/mailapi-1.6.8.jar](tlatools/org.lamport.tlatools/lib/javax.mail/mailapi-1.6.8.jar)
- [tlatools/org.lamport.tlatools/lib/javax.mail/smtp-1.6.8.jar](tlatools/org.lamport.tlatools/lib/javax.mail/smtp-1.6.8.jar)
- [tlatools/org.lamport.tlatools/lib/vendored-jars.json](tlatools/org.lamport.tlatools/lib/vendored-jars.json)
- [tlatools/org.lamport.tlatools/ossrh.xml](tlatools/org.lamport.tlatools/ossrh.xml)
- [tlatools/org.lamport.tlatools/pom.xml](tlatools/org.lamport.tlatools/pom.xml)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/AttachingDebugger.java](tlatools/org.lamport.tlatools/src/tlc2/debug/AttachingDebugger.java)
- [tlatools/org.lamport.tlatools/test-benchmark/tlc2/value/FcnRcd-1637645570.json](tlatools/org.lamport.tlatools/test-benchmark/tlc2/value/FcnRcd-1637645570.json)
- [tlatools/org.lamport.tlatools/test-benchmark/tlc2/value/FcnRcd-1637815297.json](tlatools/org.lamport.tlatools/test-benchmark/tlc2/value/FcnRcd-1637815297.json)
- [tlatools/org.lamport.tlatools/test-benchmark/tlc2/value/impl/FcnRcdBenchmark.java](tlatools/org.lamport.tlatools/test-benchmark/tlc2/value/impl/FcnRcdBenchmark.java)
- [tlatools/org.lamport.tlatools/test-model/Github696.cfg](tlatools/org.lamport.tlatools/test-model/Github696.cfg)
- [tlatools/org.lamport.tlatools/test-model/Github696.tla](tlatools/org.lamport.tlatools/test-model/Github696.tla)
- [tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecDeadlockTest.java](tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecDeadlockTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecLassoTest.java](tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecLassoTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecRuntimeTest.java](tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecRuntimeTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecSafetyBFSTest.java](tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecSafetyBFSTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecSafetySimTest.java](tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecSafetySimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecSafetyTest.java](tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecSafetyTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecTest.java](tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/TLCDebuggerTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/TLCDebuggerTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/CommonTestCase.java](tlatools/org.lamport.tlatools/test/tlc2/tool/CommonTestCase.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/DepthFirstDieHardTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/DepthFirstDieHardTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/DepthFirstErrorTraceTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/DepthFirstErrorTraceTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/Github432Test.java](tlatools/org.lamport.tlatools/test/tlc2/tool/Github432Test.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/Github696Test.java](tlatools/org.lamport.tlatools/test/tlc2/tool/Github696Test.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/IncompleteNextTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/IncompleteNextTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/RandomSubsetTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/RandomSubsetTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TraceWithLargeSetOfInitialStatesTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TraceWithLargeSetOfInitialStatesTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/distributed/TLCServerTestCase.java](tlatools/org.lamport.tlatools/test/tlc2/tool/distributed/TLCServerTestCase.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/CodePlexBug08EWD840FL2FromCheckpointTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/CodePlexBug08EWD840FL2FromCheckpointTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/ModelCheckerTestCase.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/ModelCheckerTestCase.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/TTraceModelCheckerTestCase.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/TTraceModelCheckerTestCase.java)
- [tlatools/org.lamport.tlatools/test/tlc2/value/impl/FcnRcdValueTest.java](tlatools/org.lamport.tlatools/test/tlc2/value/impl/FcnRcdValueTest.java)

</details>



This page documents the testing infrastructure for the TLA+ Tools and Toolbox codebase, including unit tests, integration tests, and UI tests. It describes test organization, execution frameworks, and how tests are run in the CI/CD pipeline.

---

## Test Categories

The TLA+ repository contains three primary categories of tests:

| Test Type | Framework | Target | Execution Context |
|-----------|-----------|--------|-------------------|
| Unit Tests | JUnit | TLA+ Tools (tlatools) | Ant via `customBuild.xml` or Maven |
| Integration Tests | Python scripts + TLC | Examples repository, CommunityModules | CI workflows |
| UI Tests | RCPTT | Eclipse Toolbox | Maven Tycho |

**Sources:**
- [tlatools/org.lamport.tlatools/customBuild.xml:67-84]()
- [tlatools/org.lamport.tlatools/pom.xml:61-112]()

---

## Unit Testing with JUnit

### Test Directory Structure

The `tlatools` project organizes tests into several source folders to separate standard unit tests from long-running or performance-sensitive tests. These are defined as source folders in the Eclipse classpath.

```mermaid
graph TB
    tlatools["tlatools/org.lamport.tlatools/"]
    
    test["test/<br/>Standard unit tests"]
    testlong["test-long/<br/>Long-running tests"]
    testconcurrent["test-concurrent/<br/>Concurrency tests"]
    testverify["test-verify/<br/>Verification tests"]
    testbenchmark["test-benchmark/<br/>Performance benchmarks"]
    testmodel["test-model/<br/>TLA+ specs for testing"]
    
    tlatools --> test
    tlatools --> testlong
    tlatools --> testconcurrent
    tlatools --> testverify
    tlatools --> testbenchmark
    tlatools --> testmodel
    
    test --> tlc2tests["tlc2/tool/*Test.java"]
    test --> sanyTests["tla2sany/*Test.java"]
    test --> pcalTests["pcal/*Test.java"]
    
    testmodel --> specs["*.tla files"]
    testmodel --> configs["*.cfg files"]
```

**Sources:**
- [tlatools/org.lamport.tlatools/.classpath:3-8]()
- [tlatools/org.lamport.tlatools/test-benchmark/tlc2/value/impl/FcnRcdBenchmark.java:1-20]()
- [general/performance/Grid5k.tla:1-37]()

### Core Test Base Classes

TLC tests leverage a hierarchy of base classes to automate model checker setup and output verification. Most tests run using the `IsolatedTestCaseRunner` to ensure a clean state between runs.

```mermaid
classDiagram
    class CommonTestCase {
        +TestMPRecorder recorder
        +String BASE_PATH
        +assertTraceWith()
        +assertStuttering()
        +assertBackToState()
    }
    
    class ModelCheckerTestCase {
        +TLC tlc
        +String spec
        +setUp()
        +runWithDebugger()
        +checkDeadLock()
    }
    
    class TraceExpressionSpecTest {
        +doTest(Tool tool, String id)
        +getTESpecOutDir()
    }
    
    CommonTestCase <|-- ModelCheckerTestCase
    ModelCheckerTestCase <|-- TraceExpressionSpecTest
    CommonTestCase <|-- FcnRcdValueTest
```

*   **`CommonTestCase`**: Provides the `TestMPRecorder` to capture and verify messages printed by `MP.java`. It includes utility methods like `assertTraceWith` to validate error traces and `assertStuttering` for liveness violations [tlatools/org.lamport.tlatools/test/tlc2/tool/CommonTestCase.java:55-139]().
*   **`ModelCheckerTestCase`**: The primary base class for model checking tests. It handles the instantiation of `tlc2.TLC`, configures command-line arguments (e.g., `-workers`, `-metadir`, `-deadlock`, `-coverage`), and manages the test lifecycle [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/ModelCheckerTestCase.java:54-205]().
*   **`TraceExpressionSpecTest`**: Specialized for testing the generation and evaluation of Trace Exploration (TE) specifications [tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecTest.java:38-87]().

**Sources:**
- [tlatools/org.lamport.tlatools/test/tlc2/tool/CommonTestCase.java:54-185]()
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/ModelCheckerTestCase.java:54-205]()
- [tlatools/org.lamport.tlatools/test/tlc2/TraceExpressionSpecTest.java:38-87]()

### Model Checker Test Implementation

Individual tests extend `ModelCheckerTestCase` and provide the specification name and path. They use JUnit `@Test` methods to assert that specific error codes (EC) were recorded. For example, a test might verify that `EC.TLC_BACK_TO_STATE` was triggered for a lasso trace [tlatools/org.lamport.tlatools/test/tlc2/tool/CommonTestCase.java:150-168]().

**Sources:**
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/ModelCheckerTestCase.java:92-97]()
- [tlatools/org.lamport.tlatools/test/tlc2/tool/CommonTestCase.java:150-168]()

---

## Debugger Testing Infrastructure

The testing infrastructure includes specific support for the TLA+ Debugger (DAP server).

### `TLCDebuggerTest`
This class tests the debugger's internal state management, specifically stack frame pagination and behavior when the model checker is running vs. halted [tlatools/org.lamport.tlatools/test/tlc2/debug/TLCDebuggerTest.java:41-161]().

### `AttachingDebugger`
Used for integration scenarios where a debugger front-end attaches to a running TLC process. It wraps `ToolIO.out` to redirect TLC output to the debugger console via `OutputEventArguments` [tlatools/org.lamport.tlatools/src/tlc2/debug/AttachingDebugger.java:50-105](). It listens on a specific port for LSP4J debug connections [tlatools/org.lamport.tlatools/src/tlc2/debug/AttachingDebugger.java:112-128]().

**Sources:**
- [tlatools/org.lamport.tlatools/test/tlc2/debug/TLCDebuggerTest.java:41-161]()
- [tlatools/org.lamport.tlatools/src/tlc2/debug/AttachingDebugger.java:50-128]()

---

## Performance and Benchmarking

The repository includes scripts and TLA+ models specifically designed to measure TLC's performance across different hardware configurations and `FPSet` implementations.

### Performance Measurement Scripts
*   **`measure.sh`**: Runs the `Grid5k.tla` model with varying worker counts and memory settings, capturing performance data using `/usr/bin/time` and Java Flight Recorder (JFR) [general/performance/measure.sh:1-72]().
*   **`measureFPSet.sh`**: Focuses on benchmarking `FPSet` implementations like `OffHeapDiskFPSet` by executing `MultiThreadedMSBDiskFPSetTest` with large insertion counts (up to 34 billion) [general/performance/measureFPSet.sh:60-70]().

### Benchmark Models
*   **`Grid5k.tla`**: A synthetic model used to stress state space exploration. It allows tuning the state computation time (via `L`) and the total state space size (via `K` and `N`) [general/performance/Grid5k.tla:22-36]().

**Sources:**
- [general/performance/measure.sh:1-72]()
- [general/performance/measureFPSet.sh:1-76]()
- [general/performance/Grid5k.tla:1-37]()

---

## UI and Integration Testing

### RCPTT UI Tests
The TLA+ Toolbox is tested using RCPTT (Rich Client Platform Test Tool). The IDE setup includes the `TLA+ToolboxTests` working set for organizing these projects [general/ide/TLA.setup:123-130]().

### Downstream Integration
The build system is designed to facilitate integration with downstream projects like `CommunityModules`. The `customBuild.xml` includes a `TLA-Library` property to include external TLA+ modules during tests [tlatools/org.lamport.tlatools/customBuild.xml:13-14]().

**Sources:**
- [general/ide/TLA.setup:123-130]()
- [tlatools/org.lamport.tlatools/customBuild.xml:13-14]()

---

## Test Execution Summary

Tests can be executed via Ant for standalone development or Maven for CI/CD and Toolbox integration.

| Tool | Entry Point / Target | Purpose |
| :--- | :--- | :--- |
| **Ant** | `customBuild.xml` target `test` | Runs standard JUnit suites [tlatools/org.lamport.tlatools/customBuild.xml:70]() |
| **Ant** | `customBuild.xml` target `longtests` | Runs long-running suites from `test-long` [tlatools/org.lamport.tlatools/customBuild.xml:98-103]() |
| **Maven** | `pom.xml` phase `compile` | Triggers Ant `default-maven` which runs `test-dist` [tlatools/org.lamport.tlatools/pom.xml:79-81]() |
| **JUnit** | `tlc2.tool.liveness.ModelCheckerTestCase` | Java base for specification-based testing [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/ModelCheckerTestCase.java:54]() |

**Sources:**
- [tlatools/org.lamport.tlatools/customBuild.xml:67-103]()
- [tlatools/org.lamport.tlatools/pom.xml:61-112]()
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/ModelCheckerTestCase.java:54-205]()

---

# Page: Interactive Tools

# Interactive Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/src/pcal/PcalParams.java](tlatools/org.lamport.tlatools/src/pcal/PcalParams.java)
- [tlatools/org.lamport.tlatools/src/pcal/Translator.java](tlatools/org.lamport.tlatools/src/pcal/Translator.java)
- [tlatools/org.lamport.tlatools/src/pcal/ValidationCallBack.java](tlatools/org.lamport.tlatools/src/pcal/ValidationCallBack.java)
- [tlatools/org.lamport.tlatools/src/pcal/Validator.java](tlatools/org.lamport.tlatools/src/pcal/Validator.java)
- [tlatools/org.lamport.tlatools/src/pcal/trans.java](tlatools/org.lamport.tlatools/src/pcal/trans.java)
- [tlatools/org.lamport.tlatools/src/tlc2/REPL.java](tlatools/org.lamport.tlatools/src/tlc2/REPL.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/fp/FPSetFactory.java](tlatools/org.lamport.tlatools/src/tlc2/tool/fp/FPSetFactory.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/fp/LongArray.java](tlatools/org.lamport.tlatools/src/tlc2/tool/fp/LongArray.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/fp/OpenAddressing.ConcurrentFlusher.tla](tlatools/org.lamport.tlatools/src/tlc2/tool/fp/OpenAddressing.ConcurrentFlusher.tla)
- [tlatools/org.lamport.tlatools/src/util/TLCRuntime.java](tlatools/org.lamport.tlatools/src/util/TLCRuntime.java)
- [tlatools/org.lamport.tlatools/test/pcal/DivergenceTest.java](tlatools/org.lamport.tlatools/test/pcal/DivergenceTest.java)
- [tlatools/org.lamport.tlatools/test/pcal/PcalParamsTest.java](tlatools/org.lamport.tlatools/test/pcal/PcalParamsTest.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4803_Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4803_Test.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4804_Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4804_Test.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4805_Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4805_Test.tla)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/FPSetFactoryTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/FPSetFactoryTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/LongArrayTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/LongArrayTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapDiskFPSetTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapDiskFPSetTest.java)
- [toolbox/org.lamport.tla.toolbox.editor.basic/src/org/eclipse/jface/dialogs/ForkedProgressMonitorDialog.java](toolbox/org.lamport.tla.toolbox.editor.basic/src/org/eclipse/jface/dialogs/ForkedProgressMonitorDialog.java)
- [toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/PCalTranslator.java](toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/PCalTranslator.java)
- [toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/ValidationProgressMonitorDialog.java](toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/ValidationProgressMonitorDialog.java)

</details>



This document describes the interactive tools in the TLA+ Tools repository, focusing on the REPL (Read-Eval-Print Loop) for evaluating TLA+ expressions and the PlusCal translator. For information about running TLC model checking via the command line, see [TLC: The TLA+ Model Checker](#2). For information about the Toolbox IDE's interactive features, see [TLA+ Toolbox](#4).

## Overview

The TLA+ Tools provide a command-line REPL that allows users to evaluate constant-level TLA+ expressions interactively without creating full specifications. Additionally, the repository contains the PlusCal-to-TLA+ translator, which converts algorithmic PlusCal code into TLA+ specifications.

**Key capabilities:**
- **TLC REPL**: Interactive evaluation of TLA+ expressions with persistent history and standard module support via `tlc2.REPL` [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:47-47]().
- **PlusCal Translator**: Source-to-source translation of PlusCal algorithms embedded in TLA+ files, managed by the `pcal.trans` entry point [tlatools/org.lamport.tlatools/src/pcal/trans.java:30-30]().

Sources: [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:1-80](), [tlatools/org.lamport.tlatools/src/pcal/trans.java:1-115]()

## TLC REPL

The TLC REPL provides a command-line interface for evaluating TLA+ expressions. It dynamically generates a temporary specification to leverage the existing TLC evaluation engine.

### Architecture

The REPL system consists of several components that work together to provide an interactive TLA+ evaluation environment:

Title: TLA+ REPL Expression Evaluation Flow
```mermaid
graph TB
    subgraph "User Interface"
        CLI["Command Line<br/>java -jar tla2tools.jar REPL"]
        Terminal["JLine Terminal<br/>TerminalBuilder"]
        LineReader["LineReader<br/>History + Parsing"]
    end
    
    subgraph "REPL Core"
        REPLMain["REPL.main()<br/>Entry Point"]
        ProcessInput["REPL.processInput()<br/>Expression Handler"]
        TempMgr["Temp Directory<br/>replTempDir"]
    end
    
    subgraph "Spec Generation"
        TempSpec["tlarepl.tla<br/>Generated Spec"]
        TempCfg["tlarepl.cfg<br/>Dummy Config"]
        ModuleExt["Module Extensions<br/>Reals,Sequences,Bags,..."]
    end
    
    subgraph "Evaluation Engine"
        Resolver["SimpleFilenameToStream<br/>Path Resolver"]
        FastTool["tlc2.tool.impl.FastTool<br/>Spec Processor"]
        ModuleNode["tla2sany.semantic.ModuleNode<br/>Root Module"]
        Evaluator["Tool.eval()<br/>Expression Evaluation"]
    end
    
    subgraph "Output"
        TLCOutput["tlc2.module.TLC.OUTPUT<br/>Print Redirection"]
        Writer["PrintWriter<br/>System.out"]
        Result["tlc2.value.impl.Value<br/>Result String"]
    end
    
    CLI --> REPLMain
    REPLMain --> Terminal
    Terminal --> LineReader
    LineReader --> ProcessInput
    
    ProcessInput --> TempMgr
    TempMgr --> TempSpec
    TempMgr --> TempCfg
    ProcessInput --> ModuleExt
    
    TempSpec --> Resolver
    Resolver --> FastTool
    FastTool --> ModuleNode
    ModuleNode --> Evaluator
    
    Evaluator --> TLCOutput
    TLCOutput --> Writer
    Evaluator --> Result
    Result --> LineReader
```

Sources: [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:80-152](), [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:19-26]()

### REPL Class Structure

The `REPL` class provides the core implementation of the interactive shell:

| Field | Type | Purpose |
|-------|------|---------|
| `HISTORY_PATH` | String | `~/.tlaplus/history.repl` - persistent history file [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:49]() |
| `specFile` | File | Optional spec file to extend in REPL context [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:52]() |
| `TEMP_DIR_PREFIX` | String | `"tlarepl"` - prefix for temporary directories [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:55]() |
| `REPL_SPEC_NAME` | String | `"tlarepl"` - name of generated spec [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:58]() |
| `replWriter` | Writer | PrintWriter to System.out [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:62]() |
| `replTempDir` | Path | Temporary directory for auxiliary files [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:65]() |

For details, see [TLC REPL](#6.1).

Sources: [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:47-73]()

## PlusCal Translator

PlusCal is a language for writing algorithms that is translated into TLA+ for model checking. The translator is a source-to-source compiler that parses PlusCal code embedded in a TLA+ file's comments and generates the corresponding TLA+ definitions.

### Translation and Validation Pipeline

The translation process involves several stages, from parsing the PlusCal algorithm to generating the TLA+ mapping, while the `Validator` ensures that the translation is in sync with the source.

Title: PlusCal Translation Pipeline
```mermaid
graph TD
    subgraph "Natural Language & Input"
        InputFile["TLA+ File (.tla)<br/>Contains PlusCal Algorithm"]
        CLI_Args["String[] args<br/>Command Line Options"]
    end

    subgraph "Code Entity Space: pcal.trans"
        TransMain["pcal.trans.main()<br/>Entry Point"]
        Params["pcal.PcalParams<br/>Configuration Flags"]
        TransImpl["pcal.trans.performTranslation()<br/>Core Logic"]
    end

    subgraph "Code Entity Space: pcal.Validator"
        Validator["pcal.Validator.validate()<br/>Checksum Comparison"]
        CRC["java.util.zip.CRC32<br/>Divergence Detection"]
    end

    subgraph "Output Generation"
        TLAMapping["TLA+ Definitions<br/>VARIABLES, Init, Next"]
        TranslationBlock["\* BEGIN TRANSLATION<br/>(chksum markers)<br/>\* END TRANSLATION"]
    end

    InputFile --> TransMain
    CLI_Args --> TransMain
    TransMain --> Params
    TransMain --> Validator
    Validator --> CRC
    TransMain --> TransImpl
    TransImpl --> TLAMapping
    TLAMapping --> TranslationBlock
    TranslationBlock --> InputFile
```

The translator detects PlusCal code between specific delimiters, processes it according to the specified algorithm (C-syntax or P-syntax), and inserts the resulting TLA+ between `\* BEGIN TRANSLATION` and `\* END TRANSLATION` markers [tlatools/org.lamport.tlatools/src/pcal/Validator.java:59-63](). The `pcal.Validator` class checks for `PCAL_DIVERGENCE_EXISTS` or `TLA_DIVERGENCE_EXISTS` by comparing current hashes against those stored in the translation block [tlatools/org.lamport.tlatools/src/pcal/Validator.java:31-49]().

For details, see [PlusCal Translator](#6.2).

Sources: [tlatools/org.lamport.tlatools/src/pcal/trans.java:1-115](), [tlatools/org.lamport.tlatools/src/pcal/Validator.java:29-63](), [tlatools/org.lamport.tlatools/src/pcal/PcalParams.java:16-64]()

## Execution Statistics

Both interactive and batch tools use the `ExecutionStatisticsCollector` to report usage metrics. This collection is designed to be minimally invasive and runs asynchronously to avoid blocking tool execution.

The collector respects user privacy settings defined in `~/.tlaplus/esc.txt` and can be configured to wait for completion via the system property `util.ExecutionStatisticsCollector.waitForCompletion`.

Sources: [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:37-37](), [tlatools/org.lamport.tlatools/src/tlc2/REPL.java:40-40]()

---

# Page: TLC REPL

# TLC REPL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/src/tlc2/REPL.java](tlatools/org.lamport.tlatools/src/tlc2/REPL.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/fp/FPSetFactory.java](tlatools/org.lamport.tlatools/src/tlc2/tool/fp/FPSetFactory.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/fp/LongArray.java](tlatools/org.lamport.tlatools/src/tlc2/tool/fp/LongArray.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/fp/OpenAddressing.ConcurrentFlusher.tla](tlatools/org.lamport.tlatools/src/tlc2/tool/fp/OpenAddressing.ConcurrentFlusher.tla)
- [tlatools/org.lamport.tlatools/src/util/TLCRuntime.java](tlatools/org.lamport.tlatools/src/util/TLCRuntime.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/FPSetFactoryTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/FPSetFactoryTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/LongArrayTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/LongArrayTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapDiskFPSetTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapDiskFPSetTest.java)

</details>



## Purpose and Scope

The TLC REPL (Read-Eval-Print Loop) provides an interactive command-line interface for evaluating constant-level TLA+ expressions. It allows users to experiment with TLA+ operators, test expressions, and explore specifications interactively without creating full model checker configurations. It is implemented primarily in the `tlc2.REPL` class [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:47-47]]().

## Architecture Overview

The REPL uses JLine 3 for terminal features such as command history, line editing, and user interaction. Expression evaluation is achieved by dynamically generating temporary TLA+ specification files (`tlarepl.tla` and `tlarepl.cfg`) and using `FastTool` to evaluate them [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:103-143]]().

### System to Code Mapping: Interaction Flow
The following diagram maps high-level system operations to specific code entities and method calls within the `tlc2.REPL` implementation.

```mermaid
graph TB
    User["User Terminal"]
    LineReader["JLine LineReader<br/>LineReaderBuilder"]
    REPL["tlc2.REPL<br/>main loop"]
    ProcessInput["tlc2.REPL.processInput(String)<br/>Expression Handler"]
    TempSpec["Temporary Spec Files<br/>tlarepl.tla + tlarepl.cfg"]
    FastTool["tlc2.tool.impl.FastTool<br/>Expression Evaluator"]
    SANY["SANY Parser<br/>Semantic Analysis"]
    Output["Pretty-printed Result"]
    History["~/.tlaplus/history.repl<br/>DefaultHistory"]
    
    User -->|"Enter expression"| LineReader
    LineReader -->|"readLine(prompt)"| REPL
    REPL -->|"processInput(expr)"| ProcessInput
    ProcessInput -->|"Generate files"| TempSpec
    TempSpec -->|"Parse & evaluate"| FastTool
    FastTool -->|"tool.getSpecProcessor()"| SANY
    FastTool -->|"tool.eval()"| Output
    Output -->|"Display"| User
    LineReader -->|"save()"| History
```

**Sources:**
- [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:1-279]]()
- [[tlatools/org.lamport.tlatools/src/tlc2/tool/impl/FastTool.java:33-33]]()

## Core Components

### REPL Class Structure

The `tlc2.REPL` class manages the interactive session lifecycle and temporary file generation.

| Component | Type | Purpose |
|-----------|------|---------|
| `REPL_SPEC_NAME` | `String` | Name used for temporary spec files: `"tlarepl"` [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:58-58]]() |
| `TEMP_DIR_PREFIX` | `String` | Prefix for temporary directory: `"tlarepl"` [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:55-55]]() |
| `HISTORY_PATH` | `String` | Location of command history: `~/.tlaplus/history.repl` [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:49-49]]() |
| `replTempDir` | `Path` | Working directory for temporary files [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:65-65]]() |
| `specFile` | `File` | Optional external specification to load [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:52-52]]() |
| `replWriter` | `Writer` | Output writer for TLC Print output [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:62-62]]() |

**Sources:**
- [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:47-74]]()

### Main Entry Point

The `main` method [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:218-251]]() handles the initialization of the REPL environment.

```mermaid
graph LR
    main["REPL.main(String[] args)"]
    createTempDir["Files.createTempDirectory<br/>TEMP_DIR_PREFIX"]
    singleExpr["Single expression mode<br/>args[0]"]
    interactiveMode["runREPL()"]
    
    main -->|"Create"| createTempDir
    createTempDir -->|"args.length == 1"| singleExpr
    createTempDir -->|"No args"| interactiveMode
    singleExpr -->|"System.exit(0)"| End["Exit"]
    interactiveMode -->|"User interrupt"| End
```

**Sources:**
- [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:218-251]]()

## Expression Evaluation Process

The `processInput` method [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:80-187]]() transforms user expressions into evaluable TLA+ specifications.

### Temporary Specification Generation

For a given input string, the REPL creates a temporary module named `tlarepl`.

1.  **EXTENDS Clause**: It includes `Reals, Sequences, Bags, FiniteSets, TLC, Randomization` [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:83-83]]().
2.  **Community Modules**: It attempts to load popular community modules via reflection on `tlc2.overrides.CommunityModules` [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:88-92]]().
3.  **Variable/State Definitions**: It adds a dummy `VARIABLE replvar` and simple `replinit`/`replnext` predicates to satisfy TLC requirements [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:119-122]]().
4.  **Expression Mapping**: The user input is assigned to an operator `replvalue` [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:124-124]]().

**tlarepl.tla structure:**
```tla
---- MODULE tlarepl ----
EXTENDS Reals,Sequences,Bags,FiniteSets,TLC,Randomization, ...
VARIABLE replvar
replinit == replvar = 0
replnext == replvar' = 0
replvalue == <USER_INPUT>
====
```

**Sources:**
- [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:80-133]]()

## FastTool and Evaluation

The REPL utilizes `tlc2.tool.impl.FastTool` [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:143-143]]() for rapid evaluation without full model checking overhead.

### System to Code Mapping: Evaluation Logic
This diagram details how the REPL translates a user string into a `Value` object using the Tool infrastructure.

```mermaid
graph TB
    REPL_PI["REPL.processInput()"]
    Res["SimpleFilenameToStream<br/>resolver"]
    FT["tlc2.tool.impl.FastTool"]
    MN["tla2sany.semantic.ModuleNode"]
    ODN["tla2sany.semantic.OpDefNode"]
    Eval["tool.eval(valueNode.getBody())"]
    Val["tlc2.value.impl.Value"]
    
    REPL_PI -->|"Path to temp dir"| Res
    Res -->|"Constructor"| FT
    FT -->|"tool.getSpecProcessor().getRootModule()"| MN
    MN -->|"module.getOpDef('replvalue')"| ODN
    ODN -->|"valueNode.getBody()"| Eval
    Eval -->|"Returns"| Val
    Val -->|"val.toString()"| REPL_PI
```

**Sources:**
- [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:142-152]]()

## JLine Integration

The REPL integrates JLine for terminal features:
- **Parser**: Uses `DefaultParser` with escape characters disabled to prevent interference with TLA+ backslashes [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:234-234]]().
- **History**: Implements `DefaultHistory` pointing to `HISTORY_PATH` [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:237-239]]().
- **Terminal**: Created via `TerminalBuilder.builder().build()` [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:235-235]]().

**Sources:**
- [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:233-240]]()
- [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:49-49]]()

## Error Handling and Output

The REPL captures and cleans up errors during evaluation:
- **TLC.OUTPUT Redirection**: `tlc2.module.TLC.OUTPUT` is set to the `replWriter` so that `Print` and `PrintT` operators output directly to the REPL console [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:150-150]]().
- **EvalException/TLCRuntimeException**: The REPL catches these and strips location information (e.g., "line X, col Y of module tlarepl") to provide cleaner feedback to the user [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:153-178]]().

**Sources:**
- [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:147-151]]()
- [[tlatools/org.lamport.tlatools/src/tlc2/REPL.java:171-172]]()

---

# Page: PlusCal Translator

# PlusCal Translator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [general/docs/TLAToPCal.cfg](general/docs/TLAToPCal.cfg)
- [general/docs/TLAToPCal.tla](general/docs/TLAToPCal.tla)
- [general/docs/TLAToPCal.toolbox/Model_2/MC.cfg](general/docs/TLAToPCal.toolbox/Model_2/MC.cfg)
- [general/docs/TLAToPCal.toolbox/Model_2/MC.out](general/docs/TLAToPCal.toolbox/Model_2/MC.out)
- [general/docs/TLAToPCal.toolbox/Model_2/MC.tla](general/docs/TLAToPCal.toolbox/Model_2/MC.tla)
- [general/docs/TLAToPCal.toolbox/Model_2/MC_TE.out](general/docs/TLAToPCal.toolbox/Model_2/MC_TE.out)
- [general/docs/TLAToPCal.toolbox/Model_2/TLAToPCal.tla](general/docs/TLAToPCal.toolbox/Model_2/TLAToPCal.tla)
- [general/docs/TLAToPCal.toolbox/TLAToPCal___Model_1.launch](general/docs/TLAToPCal.toolbox/TLAToPCal___Model_1.launch)
- [general/docs/TLAToPCal.toolbox/TLAToPCal___Model_2.launch](general/docs/TLAToPCal.toolbox/TLAToPCal___Model_2.launch)
- [general/docs/pcal-tla-to-code.txt](general/docs/pcal-tla-to-code.txt)
- [tlatools/org.lamport.tlatools/src/pcal/ParseAlgorithm.java](tlatools/org.lamport.tlatools/src/pcal/ParseAlgorithm.java)
- [tlatools/org.lamport.tlatools/src/pcal/PcalBuiltInSymbols.java](tlatools/org.lamport.tlatools/src/pcal/PcalBuiltInSymbols.java)
- [tlatools/org.lamport.tlatools/src/pcal/PcalCharReader.java](tlatools/org.lamport.tlatools/src/pcal/PcalCharReader.java)
- [tlatools/org.lamport.tlatools/src/pcal/PcalParams.java](tlatools/org.lamport.tlatools/src/pcal/PcalParams.java)
- [tlatools/org.lamport.tlatools/src/pcal/PcalSymTab.java](tlatools/org.lamport.tlatools/src/pcal/PcalSymTab.java)
- [tlatools/org.lamport.tlatools/src/pcal/PcalTranslate.java](tlatools/org.lamport.tlatools/src/pcal/PcalTranslate.java)
- [tlatools/org.lamport.tlatools/src/pcal/TLAExpr.java](tlatools/org.lamport.tlatools/src/pcal/TLAExpr.java)
- [tlatools/org.lamport.tlatools/src/pcal/Tokenize.java](tlatools/org.lamport.tlatools/src/pcal/Tokenize.java)
- [tlatools/org.lamport.tlatools/src/pcal/Translator.java](tlatools/org.lamport.tlatools/src/pcal/Translator.java)
- [tlatools/org.lamport.tlatools/src/pcal/ValidationCallBack.java](tlatools/org.lamport.tlatools/src/pcal/ValidationCallBack.java)
- [tlatools/org.lamport.tlatools/src/pcal/Validator.java](tlatools/org.lamport.tlatools/src/pcal/Validator.java)
- [tlatools/org.lamport.tlatools/src/pcal/trans.java](tlatools/org.lamport.tlatools/src/pcal/trans.java)
- [tlatools/org.lamport.tlatools/src/tla2tex/Misc.java](tlatools/org.lamport.tlatools/src/tla2tex/Misc.java)
- [tlatools/org.lamport.tlatools/test-model/pcal/Github136.cfg](tlatools/org.lamport.tlatools/test-model/pcal/Github136.cfg)
- [tlatools/org.lamport.tlatools/test-model/pcal/Github136.tla](tlatools/org.lamport.tlatools/test-model/pcal/Github136.tla)
- [tlatools/org.lamport.tlatools/test-model/pcal/Github136Inner.tla](tlatools/org.lamport.tlatools/test-model/pcal/Github136Inner.tla)
- [tlatools/org.lamport.tlatools/test/pcal/DivergenceTest.java](tlatools/org.lamport.tlatools/test/pcal/DivergenceTest.java)
- [tlatools/org.lamport.tlatools/test/pcal/Github136Test.java](tlatools/org.lamport.tlatools/test/pcal/Github136Test.java)
- [tlatools/org.lamport.tlatools/test/pcal/PcalParamsTest.java](tlatools/org.lamport.tlatools/test/pcal/PcalParamsTest.java)
- [tlatools/org.lamport.tlatools/test/pcal/parser/corpus/structure.txt](tlatools/org.lamport.tlatools/test/pcal/parser/corpus/structure.txt)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4803_Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4803_Test.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4804_Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4804_Test.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4805_Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4805_Test.tla)
- [tlatools/org.lamport.tlatools/test/util/AstNode.java](tlatools/org.lamport.tlatools/test/util/AstNode.java)
- [toolbox/org.lamport.tla.toolbox.editor.basic/src/org/eclipse/jface/dialogs/ForkedProgressMonitorDialog.java](toolbox/org.lamport.tla.toolbox.editor.basic/src/org/eclipse/jface/dialogs/ForkedProgressMonitorDialog.java)
- [toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/PCalTranslator.java](toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/PCalTranslator.java)
- [toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/ValidationProgressMonitorDialog.java](toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/ValidationProgressMonitorDialog.java)

</details>



The PlusCal Translator is a multi-stage pipeline responsible for converting PlusCal algorithm specifications, embedded within TLA+ comments, into semantic equivalent TLA+ definitions. This process involves parsing the PlusCal syntax, constructing an Abstract Syntax Tree (AST), expanding control flow constructs (like `while`, `call`, and `return`) into TLA+ actions, and maintaining a mapping between the source and the generated output.

## Pipeline Architecture

The translation pipeline is orchestrated by the `pcal.trans` class, which serves as the primary entry point for both the standalone command-line tool and the Toolbox integration [tlatools/org.lamport.tlatools/src/pcal/trans.java:28-30]().

### Translation Stages

| Stage | Class/Component | Description |
| :--- | :--- | :--- |
| **Ingestion** | `trans.performTranslation` | Reads the `.tla` file and extracts the PlusCal block between `--algorithm` and `end algorithm` [tlatools/org.lamport.tlatools/src/pcal/trans.java:233-245](). |
| **Parsing** | `ParseAlgorithm` | Performs recursive-descent parsing to build an initial AST of the algorithm [tlatools/org.lamport.tlatools/src/pcal/ParseAlgorithm.java:25-38](). |
| **Expansion** | `PcalTranslate` | "Explodes" the AST by replacing high-level constructs (Call, Return, While) with explicit `pc` (program counter) and stack manipulations [tlatools/org.lamport.tlatools/src/pcal/PcalTranslate.java:6-13](). |
| **Generation** | `PcalTLAGen` | Serializes the exploded AST into TLA+ code, formatting the output for inclusion in the module [tlatools/org.lamport.tlatools/src/pcal/PcalParams.java:60-61](). |
| **Mapping** | `TLAExpr` | Tracks tokens and locations to support the "Goto PlusCal Source" feature in the Toolbox [tlatools/org.lamport.tlatools/src/pcal/TLAExpr.java:28-37](). |

### Data Flow and Entity Mapping
The following diagram maps the logical translation flow to the internal Java classes and data structures.

**Translation Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        TLA_FILE["Source .tla File"]
    end

    subgraph "Code Entity Space (pcal.*)"
        TRANS["trans.java (Entry)"]
        PARSER["ParseAlgorithm.java"]
        AST["AST.java (Data Structure)"]
        EXPLODER["PcalTranslate.java"]
        GEN["PcalTLAGen.java"]
    end

    TLA_FILE -->|"ReadLines"| TRANS
    TRANS -->|"GetAlgorithm"| PARSER
    PARSER -->|"Builds"| AST
    AST -->|"Explode"| EXPLODER
    EXPLODER -->|"Transformed AST"| GEN
    GEN -->|"Generate TLA+" | TRANS
    TRANS -->|"Injects between BEGIN/END TRANSLATION"| TLA_FILE
```
Sources: [tlatools/org.lamport.tlatools/src/pcal/trans.java:233-250](), [tlatools/org.lamport.tlatools/src/pcal/ParseAlgorithm.java:17-23](), [tlatools/org.lamport.tlatools/src/pcal/PcalTranslate.java:6-13]().

## Configuration and Parameters (`PcalParams`)

The translator's behavior is governed by `PcalParams`, a collection of static fields that store options parsed from the command line or the "PlusCal options" block within the file [tlatools/org.lamport.tlatools/src/pcal/PcalParams.java:1-6]().

*   **Fairness**: `FairnessOption` (wf, sf) and `FairAlgorithm` determine the generated fairness properties [tlatools/org.lamport.tlatools/src/pcal/PcalParams.java:129-132]().
*   **Labels**: `LabelRoot` (default "Lbl_") and `LabelFlag` control how the translator automatically inserts labels into the algorithm [tlatools/org.lamport.tlatools/src/pcal/PcalParams.java:110-124]().
*   **Mapping**: `tlaPcalMapping` stores the coordinate mapping used to correlate TLA+ error locations back to PlusCal source lines [tlatools/org.lamport.tlatools/src/pcal/PcalParams.java:62]().

The `resetParams()` method is critical for reentrancy, ensuring that static configuration state is cleared between translation runs, which is particularly important for the Toolbox environment [tlatools/org.lamport.tlatools/src/pcal/PcalParams.java:29-64]().

Sources: [tlatools/org.lamport.tlatools/src/pcal/PcalParams.java:39-64](), [tlatools/org.lamport.tlatools/src/pcal/trans.java:80-91]().

## Divergence Detection and Validation

To ensure the TLA+ translation is synchronized with the PlusCal source, the translator uses a checksum-based validation mechanism.

### The `Validator` Class
The `Validator` checks for "divergence"—cases where the PlusCal algorithm has been modified but the TLA+ translation has not been updated. It calculates CRC32 checksums for both the PlusCal block and the resulting TLA+ translation [tlatools/org.lamport.tlatools/src/pcal/Validator.java:29-52]().

The checksums are embedded in the TLA+ file within the translation header:
`\* BEGIN TRANSLATION (chksum(pcal) = "..." /\ chksum(tla) = "...")` [tlatools/org.lamport.tlatools/src/pcal/Validator.java:57-63]().

### Validation Workflow
```mermaid
graph TD
    SANY["SANY Parser"] -->|"ParseUnit"| VAL["Validator.validate"]
    VAL -->|"Extract Lines"| FIND_ALGO["Find --algorithm"]
    FIND_ALGO -->|"Found"| CHKSUM["Compute CRC32"]
    CHKSUM -->|"Compare with Header"| RESULT{"Match?"}
    RESULT -->|"No"| DIV["TLA_DIVERGENCE_EXISTS"]
    RESULT -->|"Yes"| OK["NO_DIVERGENCE"]
```
Sources: [tlatools/org.lamport.tlatools/src/pcal/Validator.java:67-116](), [tlatools/org.lamport.tlatools/src/pcal/Validator.java:31-49](), [tlatools/org.lamport.tlatools/test/pcal/DivergenceTest.java:129-151]().

## Source Mapping and Toolbox Integration

The translator maintains a mapping between the generated TLA+ code and the original PlusCal source to support IDE features in the TLA+ Toolbox.

### Mapping Data Structure
The mapping is defined as a sequence of `TPObject` elements, which include:
*   **TLAToken**: Represents a region of text in the TLA+ specification [general/docs/TLAToPCal.tla:48-52]().
*   **Paren**: Delimits regions in the PlusCal code (matching pairs) [general/docs/TLAToPCal.tla:53-56]().
*   **Break**: Indicates PlusCal code that does not have a direct TLA+ translation (e.g., macros or comments) [general/docs/TLAToPCal.tla:57-65]().

### Error Mapping
When TLC reports an error in a generated TLA+ action, the Toolbox uses this mapping to highlight the corresponding PlusCal statement.
*   **Initial Predicate**: Maps directly to the declaration location [general/docs/pcal-tla-to-code.txt:5-8]().
*   **Assertions**: Failure locations are mapped via the `TPMap` [general/docs/pcal-tla-to-code.txt:27-28]().
*   **Action Bodies**: The mapping handles complex translations of `IF-THEN-ELSE` and `ASSIGNMENT` constructs [general/docs/pcal-tla-to-code.txt:48-70]().

### Toolbox Integration
The Toolbox invokes the translator via `PCalTranslator.java`. This integration includes a `ValidationProgressMonitorDialog` to provide feedback during long-running translations of large specifications [toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/PCalTranslator.java](), [toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/ValidationProgressMonitorDialog.java]().

Sources: [general/docs/pcal-tla-to-code.txt:30-75](), [general/docs/TLAToPCal.tla:13-66](), [tlatools/org.lamport.tlatools/src/pcal/trans.java:108-111]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/src/pcal/PcalParams.java](tlatools/org.lamport.tlatools/src/pcal/PcalParams.java)
- [tlatools/org.lamport.tlatools/src/pcal/Translator.java](tlatools/org.lamport.tlatools/src/pcal/Translator.java)
- [tlatools/org.lamport.tlatools/src/pcal/ValidationCallBack.java](tlatools/org.lamport.tlatools/src/pcal/ValidationCallBack.java)
- [tlatools/org.lamport.tlatools/src/pcal/Validator.java](tlatools/org.lamport.tlatools/src/pcal/Validator.java)
- [tlatools/org.lamport.tlatools/src/pcal/trans.java](tlatools/org.lamport.tlatools/src/pcal/trans.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANYExitException.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANYExitException.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanyExitCode.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanyExitCode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanySettings.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanySettings.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/DebugTLCVariable.java](tlatools/org.lamport.tlatools/src/tlc2/debug/DebugTLCVariable.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/IDebugTarget.java](tlatools/org.lamport.tlatools/src/tlc2/debug/IDebugTarget.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCActionStackFrame.java](tlatools/org.lamport.tlatools/src/tlc2/debug/TLCActionStackFrame.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCDebugger.java](tlatools/org.lamport.tlatools/src/tlc2/debug/TLCDebugger.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCStackFrame.java](tlatools/org.lamport.tlatools/src/tlc2/debug/TLCStackFrame.java)
- [tlatools/org.lamport.tlatools/src/tlc2/debug/TLCStateStackFrame.java](tlatools/org.lamport.tlatools/src/tlc2/debug/TLCStateStackFrame.java)
- [tlatools/org.lamport.tlatools/src/tlc2/module/TLCGetSet.java](tlatools/org.lamport.tlatools/src/tlc2/module/TLCGetSet.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/AbstractChecker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/AbstractChecker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/ITool.java](tlatools/org.lamport.tlatools/src/tlc2/tool/ITool.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/ModelChecker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/ModelChecker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/RLActionSimulationWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/RLActionSimulationWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/RLSimulationWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/SimulationWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java](tlatools/org.lamport.tlatools/src/tlc2/tool/Simulator.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/StateVec.java](tlatools/org.lamport.tlatools/src/tlc2/tool/StateVec.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/Worker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/Worker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModel.java](tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModel.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModelNode.java](tlatools/org.lamport.tlatools/src/tlc2/tool/coverage/CostModelNode.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/fp/OffHeapDiskFPSet.java](tlatools/org.lamport.tlatools/src/tlc2/tool/fp/OffHeapDiskFPSet.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemList.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemList.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemListExt.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/ActionItemListExt.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/DebugTool.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/DebugTool.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Tool.java](tlatools/org.lamport.tlatools/src/tlc2/tool/impl/Tool.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/AbstractDiskGraph.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/AbstractDiskGraph.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/DebugTableauDiskGraph.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/DebugTableauDiskGraph.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/DiskGraph.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/DiskGraph.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/GraphNode.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/GraphNode.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LiveCheck.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LiveCheck.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LiveWorker.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/LiveWorker.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/TBGraphNode.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/TBGraphNode.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/TBPar.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/TBPar.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/TableauDiskGraph.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/TableauDiskGraph.java)
- [tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/TableauNodePtrTable.java](tlatools/org.lamport.tlatools/src/tlc2/tool/liveness/TableauNodePtrTable.java)
- [tlatools/org.lamport.tlatools/src/tlc2/util/IdThread.java](tlatools/org.lamport.tlatools/src/tlc2/util/IdThread.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/FcnRcdValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/FcnRcdValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/RecordValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/RecordValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/SetEnumValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/SetEnumValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/TLCVariable.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/TLCVariable.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/TupleValue.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/TupleValue.java)
- [tlatools/org.lamport.tlatools/src/tlc2/value/impl/Value.java](tlatools/org.lamport.tlatools/src/tlc2/value/impl/Value.java)
- [tlatools/org.lamport.tlatools/test-benchmark/tlc2/tool/fp/OffHeapIndexerBenchmark-1738204827-939925801.json](tlatools/org.lamport.tlatools/test-benchmark/tlc2/tool/fp/OffHeapIndexerBenchmark-1738204827-939925801.json)
- [tlatools/org.lamport.tlatools/test-benchmark/tlc2/tool/fp/OffHeapIndexerBenchmark.java](tlatools/org.lamport.tlatools/test-benchmark/tlc2/tool/fp/OffHeapIndexerBenchmark.java)
- [tlatools/org.lamport.tlatools/test-model/TLCSet.tla](tlatools/org.lamport.tlatools/test-model/TLCSet.tla)
- [tlatools/org.lamport.tlatools/test-model/TLCSetPost.cfg](tlatools/org.lamport.tlatools/test-model/TLCSetPost.cfg)
- [tlatools/org.lamport.tlatools/test-model/TLCSetSim.tla](tlatools/org.lamport.tlatools/test-model/TLCSetSim.tla)
- [tlatools/org.lamport.tlatools/test-verify/tlc2/tool/fp/OffHeapDiskFPSetJPFTest.java](tlatools/org.lamport.tlatools/test-verify/tlc2/tool/fp/OffHeapDiskFPSetJPFTest.java)
- [tlatools/org.lamport.tlatools/test/pcal/DivergenceTest.java](tlatools/org.lamport.tlatools/test/pcal/DivergenceTest.java)
- [tlatools/org.lamport.tlatools/test/pcal/PcalParamsTest.java](tlatools/org.lamport.tlatools/test/pcal/PcalParamsTest.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/drivers/IllegalOperatorTest.java](tlatools/org.lamport.tlatools/test/tla2sany/drivers/IllegalOperatorTest.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4803_Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4803_Test.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4804_Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4804_Test.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4805_Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/error_corpus/W4805_Test.tla)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/Debug02Test.java](tlatools/org.lamport.tlatools/test/tlc2/debug/Debug02Test.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/Debug03Test.java](tlatools/org.lamport.tlatools/test/tlc2/debug/Debug03Test.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/DebugTLCVariableTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/DebugTLCVariableTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/EWD840DebuggerSimTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/EWD840DebuggerSimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/EWD840DebuggerTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/EWD840DebuggerTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/EWD998ChanDebuggerTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/EWD998ChanDebuggerTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/EchoDebuggerTest.java](tlatools/org.lamport.tlatools/test/tlc2/debug/EchoDebuggerTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/debug/TLCDebuggerTestCase.java](tlatools/org.lamport.tlatools/test/tlc2/debug/TLCDebuggerTestCase.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetMultiSimTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetMultiSimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetSimTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetSimTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/TLCSetTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/LongArraysTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/LongArraysTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapBitshiftingIndexerParameterizedTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapBitshiftingIndexerParameterizedTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapBitshiftingIndexerTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapBitshiftingIndexerTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapIndexerEquivalenceTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapIndexerEquivalenceTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapIndexerParameterizedTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapIndexerParameterizedTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapInfPrecisionIndexerParameterizedTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapInfPrecisionIndexerParameterizedTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapIteratorTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapIteratorTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapMult1024IndexerParameterizedTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/fp/OffHeapMult1024IndexerParameterizedTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/DiskGraphTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/DiskGraphTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/TableauDiskGraphTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/TableauDiskGraphTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/TableauNodePtrTableTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/liveness/TableauNodePtrTableTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/simulation/SimulationWorkerTest.java](tlatools/org.lamport.tlatools/test/tlc2/tool/simulation/SimulationWorkerTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest1.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest1.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest16.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest16.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest2.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest2.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest5.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest5.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test210.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test210.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test212.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test212.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test213.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test213.java)
- [tlatools/org.lamport.tlatools/test/tlc2/value/impl/RecordValueTest.java](tlatools/org.lamport.tlatools/test/tlc2/value/impl/RecordValueTest.java)
- [tlatools/org.lamport.tlatools/test/tlc2/value/impl/TupleValueTest.java](tlatools/org.lamport.tlatools/test/tlc2/value/impl/TupleValueTest.java)
- [toolbox/org.lamport.tla.toolbox.editor.basic/src/org/eclipse/jface/dialogs/ForkedProgressMonitorDialog.java](toolbox/org.lamport.tla.toolbox.editor.basic/src/org/eclipse/jface/dialogs/ForkedProgressMonitorDialog.java)
- [toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/PCalTranslator.java](toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/PCalTranslator.java)
- [toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/ValidationProgressMonitorDialog.java](toolbox/org.lamport.tla.toolbox.editor.basic/src/org/lamport/tla/toolbox/editor/basic/pcal/ValidationProgressMonitorDialog.java)
- [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java](toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java)

</details>



This page provides definitions and technical context for terms, abbreviations, and domain-specific concepts used across the TLA+ Tools and Toolbox codebase. It serves as a reference for onboarding engineers to understand how abstract TLA+ concepts map to Java implementation.

## Core Domain Concepts

| Term | Definition | Code Entities |
| :--- | :--- | :--- |
| **Semantic Graph** | The internal representation of a TLA+ specification after parsing and semantic analysis. | `tla2sany.semantic.ModuleNode`, `tla2sany.semantic.OpDefNode` |
| **Fingerprint** | A 64-bit hash of a state used to uniquely identify it and detect if it has been previously explored. | `tlc2.util.FP64`, `tlc2.tool.fp.FPSet` |
| **Model Value** | A special type of value in TLC that is only equal to itself, used to represent abstract elements of a set. | `tlc2.value.impl.ModelValue` |
| **Parse Unit** | A single TLA+ module/file handled by the parser. | `tla2sany.modanalyzer.ParseUnit` |
| **Spec Object** | The container for a full specification, including its parse units and semantic errors. | `tla2sany.modanalyzer.SpecObj` |
| **TLCState** | The representation of a single state in the state space, mapping variables to values. | `tlc2.tool.TLCState`, `tlc2.tool.TLCStateMutExt` |

**Sources:** [tlc2/tool/impl/Tool.java:49-53](), [tlc2/value/impl/ModelValue.java:78-79](), [tlc2/tool/fp/FPSet.java:22-22](), [tlc2/debug/TLCStateStackFrame.java:50-52]()

---

## Technical Jargon & Abbreviations

### SANY (Semantic Analyzer and Parser)
SANY is the front-end for TLA+. It transforms source text into a semantic graph.
*   **Level Checking**: The process of ensuring that expressions follow TLA+ rules regarding constant, state, and temporal levels.
*   **Semantic Node**: The base class for all nodes in the semantic graph produced by SANY.

### TLC (Temporal Logic Checker)
TLC is the model checker and simulator.
*   **Liveness**: The property that "something good eventually happens." TLC checks this using a liveness graph and Tableau-based algorithms. `LiveCheck` coordinates this process [tlc2/tool/liveness/LiveCheck.java:1-20]().
*   **Safety**: The property that "something bad never happens." Checked via invariants during state space exploration.
*   **Simulation Mode**: A mode where TLC generates random traces rather than exhaustive state space exploration. Managed by `Simulator` [tlc2/tool/Simulator.java:66-85]().
*   **Debugger**: A DAP-compliant server allowing interactive inspection of TLA+ evaluations. `TLCDebugger` serves as the core [tlc2/debug/TLCDebugger.java:103-124]().

### Toolbox
The Eclipse RCP-based Integrated Development Environment (IDE).
*   **Target Platform**: A set of Eclipse plugins and features that the Toolbox is built against.
*   **Spec Lifecycle**: The series of events (Open, Parse, Close) that Toolbox components listen to.

**Sources:** [tlc2/tool/Simulator.java:94-110](), [tlc2/debug/TLCDebugger.java:142-162](), [tlc2/tool/liveness/LiveCheck.java:1-20](), [tla2sany/drivers/SANY.java:37-42]()

---

## System Mapping: From Concepts to Code

The following diagrams illustrate how high-level system operations and TLA+ concepts are represented within the Java class hierarchy.

### Model Checking Execution Flow
This diagram bridges the "Natural Language" intent of running a model to the specific "Code Entities" responsible for execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Start Model Check"] --> B["Evaluate Spec"]
        B --> C["Generate States"]
        C --> D["Check Invariants"]
    end

    subgraph "Code Entity Space"
        direction LR
        Entry["tlc2.TLC"] -- "selects" --> Mode["tlc2.tool.impl.Tool.Mode.MC"]
        Mode -- "initializes" --> Proc["tlc2.tool.impl.SpecProcessor"]
        Proc -- "loads" --> Tool["tlc2.tool.impl.Tool"]
        Tool -- "spawns" --> Checker["tlc2.tool.ModelChecker"]
        Checker -- "uses" --> Workers["tlc2.tool.Worker"]
    end

    A -.-> Entry
    B -.-> Proc
    C -.-> Workers
    D -.-> Tool
```
**Sources:** [tlc2/tool/impl/Tool.java:161-163](), [tlc2/tool/Worker.java:51-60](), [tlc2/tool/ModelChecker.java:1-20]()

### Value Representation Hierarchy
TLA+ values (Integers, Records, Sets) are implemented as a class hierarchy under a common base class.

```mermaid
graph TD
    subgraph "TLA+ Value Space"
        V1["{1, 2, 3}"]
        V2["[a |-> 1, b |-> 2]"]
        V3["<< 1, 2 >>"]
        V4["'string'"]
    end

    subgraph "Code Entity Space"
        Base["tlc2.value.impl.Value"]
        Base <|-- Set["tlc2.value.impl.SetEnumValue"]
        Base <|-- Rcd["tlc2.value.impl.RecordValue"]
        Base <|-- Tuple["tlc2.value.impl.TupleValue"]
        Base <|-- Str["tlc2.value.impl.StringValue"]
        Base <|-- Fcn["tlc2.value.impl.FcnRcdValue"]
    end

    V1 -.-> Set
    V2 -.-> Rcd
    V3 -.-> Tuple
    V4 -.-> Str
```
**Sources:** [tlc2/value/impl/RecordValue.java:43-58](), [tlc2/value/impl/StringValue.java:1-10](), [tlc2/value/impl/SetEnumValue.java:1-10](), [tlc2/value/impl/TupleValue.java:1-10](), [tlc2/value/impl/FcnRcdValue.java:1-10]()

---

## Detailed Component Definitions

### DebugTool
`DebugTool` is a decorator for `Tool` that enables instrumentation for the TLA+ debugger. It intercepts calls to `eval` and `isValid` to notify the `TLCDebugger` of execution steps.
*   **EvalMode**: Tracks whether TLC is currently evaluating a constant, state, or action-level expression [tlc2/tool/impl/DebugTool.java:87-90]().
*   **Instrumentation**: Overrides `evalImpl` to provide hooks for breakpoints and stepping [tlc2/tool/impl/DebugTool.java:199-210]().

**Sources:** [tlc2/tool/impl/DebugTool.java:60-95]()

### TLCStackFrame Hierarchy
Used by the debugger to represent the evaluation state.
*   **TLCStackFrame**: Base class representing a semantic node and its context [tlc2/debug/TLCStackFrame.java:86-112]().
*   **TLCStateStackFrame**: A frame that includes a `TLCState`, allowing the debugger to show variable values in a specific state [tlc2/debug/TLCStateStackFrame.java:64-102]().
*   **TLCActionStackFrame**: A frame for action evaluation involving both a current state and a successor state.

**Sources:** [tlc2/debug/TLCStackFrame.java:127-150](), [tlc2/debug/TLCStateStackFrame.java:103-116]()

### MP and EC (Messaging System)
The codebase uses a centralized error and message reporting system.
*   **EC (Error Codes)**: A class containing static integer constants representing unique error messages [tlc2/output/EC.java:1-20]().
*   **MP (Message Printer)**: A utility class that resolves `EC` constants into human-readable strings, supporting parameter substitution.

**Sources:** [tlc2/output/MP.java:1-85](), [tlc2/module/TLCGetSet.java:42-42]()

---

## Glossary Table of Code Pointers

| Term | File Path | Purpose |
| :--- | :--- | :--- |
| **Action** | [tlc2/tool/Action.java:1-20]() | Represents a TLA+ action (e.g., `Next`) with its context. |
| **Record Value** | [tlc2/value/impl/RecordValue.java:61-70]() | Implements TLA+ record structures. |
| **Simulator** | [tlc2/tool/Simulator.java:66-85]() | Coordinates random trace generation. |
| **SimulationWorker** | [tlc2/tool/SimulationWorker.java:83-110]() | Thread-based worker for simulation mode. |
| **TLCGet/TLCSet** | [tlc2/module/TLCGetSet.java:69-90]() | Implementation of the TLC module's operators for meta-programming. |
| **PlusCal Translator** | [pcal/trans.java:1-20]() | Entry point for translating PlusCal code to TLA+. |

**Sources:** [tlc2/tool/Action.java:1-20](), [tlc2/value/impl/RecordValue.java:61-70](), [tlc2/tool/Simulator.java:66-85](), [tlc2/tool/SimulationWorker.java:83-110](), [tlc2/module/TLCGetSet.java:69-90](), [pcal/trans.java:1-20]()
<!-- source: DeepWiki mcp.deepwiki.com · repo chipsalliance/chisel · page 8 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.scalafmt.conf](.scalafmt.conf)
- [README.md](README.md)
- [SETUP.md](SETUP.md)

</details>



This document provides an overview for contributing to the Chisel project itself—the compiler, standard library, and associated tooling. It covers setting up your development environment, understanding the contribution workflow, and testing your changes locally.

**Scope**: This page focuses on contributing to the Chisel repository at https://github.com/chipsalliance/chisel. For information about using Chisel in your own hardware projects, see [Getting Started](#2). For detailed information about the build system, see [Build System](#8.1); for CI/CD infrastructure, see [CI/CD Pipeline](#8.2); for code contribution guidelines, see [Contributing Code](#8.3); and for repository organization, see [Repository Structure](#8.4).

## Prerequisites

To develop Chisel locally, you need several tools installed on your system:

| Tool | Purpose | Version Guidance |
|------|---------|------------------|
| JDK | Run Scala compiler and build tools | Java 8 or later |
| SBT or Mill | Build Chisel from source | Latest stable |
| firtool | Generate Verilog from FIRRTL | Version specified in `etc/circt.json` |
| Verilator | Run simulation tests | v5.0+ recommended |
| Yosys | Required for some tests | Latest from OSS CAD Suite |
| Espresso | Logic minimization tests | v2.4+ |
| Slang | SystemVerilog parsing tests | v7.0+ |
| FileCheck | Verify test outputs | LLVM 12+ |

Sources: [SETUP.md:1-141](), [README.md:293-309](), [.github/workflows/test.yml:51-65]()

### Installation Quick Start

**Ubuntu/Debian:**
```bash
# Install JDK and SBT
sudo apt-get install default-jdk
# Follow https://www.scala-sbt.org/download.html for SBT

# Install firtool
wget -q -O - https://github.com/llvm/circt/releases/download/firtool-1.56.1/circt-full-shared-linux-x64.tar.gz | tar -zx
export PATH=$PATH:$PWD/firtool-1.56.1/bin

# Install FileCheck
sudo apt install llvm-19-tools
export PATH=$PATH:/usr/lib/llvm-19/bin
```

**macOS:**
```bash
brew install sbt verilator
# Download firtool as shown above for Linux
```

Sources: [SETUP.md:14-87](), [SETUP.md:107-140]()

## Getting the Source Code

Clone the repository and verify you can build it:

```bash
git clone https://github.com/chipsalliance/chisel.git
cd chisel
./mill chisel[].compile
```

The Mill build tool (referenced via `./mill`) will automatically download dependencies and compile the project. The `chisel[]` syntax refers to all cross-compiled Scala versions (typically 2.13 and 3).

Sources: [README.md:295-301]()

## Development Workflow

```mermaid
graph TB
    Fork["Fork Repository on GitHub"]
    Clone["Clone Your Fork Locally"]
    Branch["Create Feature Branch"]
    Develop["Make Changes to Source Code"]
    Format["Run scalafmt"]
    Test["Run Tests Locally"]
    Commit["Commit Changes"]
    Push["Push to Your Fork"]
    PR["Open Pull Request"]
    Review["Code Review Process"]
    Merge["Merge to main"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Develop
    Develop --> Format
    Format --> Test
    Test --> Commit
    Commit --> Push
    Push --> PR
    PR --> Review
    Review --> Merge
    
    Test -.-> Develop
    Review -.-> Develop
```

**Contributor Workflow Diagram**: Shows the complete cycle from forking the repository through code review to merging.

Sources: [README.md:244-246]()

### Step-by-Step Contribution Process

1. **Fork and Clone**: Fork the repository on GitHub, then clone your fork locally

2. **Create a Branch**: Create a feature branch for your changes
   ```bash
   git checkout -b my-feature-branch
   ```

3. **Make Changes**: Edit source files in the appropriate module directories (see [Repository Structure](#8.4))

4. **Format Code**: Run the Scalafmt code formatter
   ```bash
   ./mill __.checkFormat  # Check formatting
   ./mill __.reformat     # Auto-format all files
   ```

5. **Test Locally**: Run the test suite (see Testing section below)

6. **Commit and Push**: Commit your changes and push to your fork

7. **Open Pull Request**: Create a PR on GitHub targeting the `main` branch

Sources: [.scalafmt.conf:1-33](), [.github/workflows/test.yml:208-211]()

## Project Structure

Chisel consists of multiple sub-projects compiled separately:

```mermaid
graph TB
    subgraph "Core Modules"
        macros["macros<br/>(Scala macros)"]
        firrtl["firrtl<br/>(Legacy FIRRTL compiler remnants)"]
        svsim["svsim<br/>(SystemVerilog simulation)"]
        core["core<br/>(Main Chisel compiler)"]
    end
    
    subgraph "Build Outputs"
        plugin["plugin<br/>(Scala compiler plugin)"]
        main["src/main<br/>(Standard library + util)"]
        stdlib["stdlib<br/>(Experimental std library)"]
        chisel["chisel<br/>(Unified artifact)"]
    end
    
    subgraph "Testing"
        tests["Test Suites"]
        integration["Integration Tests"]
        lit["Lit Tests"]
    end
    
    core --> firrtl
    core --> svsim
    core --> macros
    main --> core
    stdlib --> core
    chisel --> core
    chisel --> plugin
    chisel --> main
    chisel --> firrtl
    chisel --> svsim
    
    tests --> core
    tests --> main
    integration --> chisel
    lit --> chisel
```

**Project Module Dependencies**: Shows how the sub-projects depend on each other and aggregate into the final `chisel` artifact.

| Module | Path | Purpose |
|--------|------|---------|
| `macros` | [macros/]() | Scala macros used throughout Chisel |
| `firrtl` | [firrtl/]() | Vestigial Scala FIRRTL compiler code |
| `svsim` | [svsim/]() | SystemVerilog simulation backend |
| `core` | [core/]() | Core Chisel language implementation |
| `plugin` | [plugin/]() | Scalac compiler plugin |
| `src/main` | [src/main/]() | Standard library and utilities |
| `stdlib` | [stdlib/]() | Experimental standard library |

Sources: [README.md:354-365]()

### Key Directories

The repository is organized as follows:

```
chisel/
├── core/              # Core compiler (Builder, Data types, FIRRTL generation)
├── firrtl/            # Legacy FIRRTL compiler remnants
├── macros/            # Scala macro definitions
├── plugin/            # Scala compiler plugin
├── svsim/             # Simulation infrastructure
├── src/main/          # Standard library (chisel3.util.*)
├── stdlib/            # Experimental standard library
├── .github/           # CI/CD workflow definitions
│   └── workflows/
│       ├── test.yml   # Main testing workflow
│       └── ...
├── build.mill         # Mill build configuration
└── README.md          # Project documentation
```

Sources: [README.md:354-365](), [.github/workflows/test.yml:1-338]()

## Testing Your Changes

Chisel has a comprehensive test suite covering multiple aspects:

```mermaid
graph LR
    subgraph "Test Types"
        Unit["Unit Tests<br/>(ScalaTest)"]
        Lit["Lit Tests<br/>(FileCheck)"]
        Integration["Integration Tests"]
        Mima["Binary Compatibility<br/>(MiMa)"]
        Format["Code Formatting<br/>(scalafmt)"]
    end
    
    subgraph "Test Commands"
        MillTest["./mill chisel[_].test"]
        LitTest["./mill lit.cross[].run"]
        IntTest["./mill integration-tests.cross[].test"]
        MimaTest["./mill __.mimaReportBinaryIssues"]
        FmtTest["./mill __.checkFormat"]
    end
    
    subgraph "Dependencies"
        Verilator["Verilator"]
        FileCheck["FileCheck"]
        Yosys["Yosys"]
        Espresso["Espresso"]
        Slang["Slang"]
    end
    
    Unit --> MillTest
    Lit --> LitTest
    Integration --> IntTest
    Mima --> MimaTest
    Format --> FmtTest
    
    MillTest --> Verilator
    MillTest --> Yosys
    LitTest --> FileCheck
    IntTest --> Verilator
```

**Testing Infrastructure**: Shows the different test types, their corresponding commands, and required external dependencies.

Sources: [.github/workflows/test.yml:1-338](), [README.md:303-315]()

### Running Tests Locally

**All Unit Tests:**
```bash
./mill chisel[].test
```
This runs the main test suite across all Scala versions. Note that `chisel[]` expands to cross-compiled versions (e.g., `chisel[2.13]`, `chisel[3]`).

**Specific Test Suite:**
```bash
./mill core.cross[2.13].test
./mill svsim.cross[2.13].test
```

**With Full Output:**
```bash
./mill -j0 chisel[_].test -oF
```
The `-j0` flag disables parallelism, and `-oF` shows full test output.

**Lit Tests** (require FileCheck):
```bash
./mill lit.cross[].run
```

**Format Check:**
```bash
./mill __.checkFormat
```

**Binary Compatibility:**
```bash
./mill __.mimaReportBinaryIssues
```

Sources: [README.md:311-315](), [.github/workflows/test.yml:92-93](), [.github/workflows/test.yml:138](), [.github/workflows/test.yml:155](), [.github/workflows/test.yml:211]()

### CI Test Matrix

The CI system runs tests across multiple configurations:

| Job | Purpose | Command |
|-----|---------|---------|
| `ci` | Unit tests across Scala versions | `./mill -j0 firrtl.cross[].test + svsim.cross[].test + chisel[_].test` |
| `lit` | FileCheck-based tests | `./mill lit.cross[].run` |
| `mima` | Binary compatibility | `./mill __.mimaReportBinaryIssues` |
| `mill` | Build verification | `./mill compileAll` |
| `doc` | Format checking | `./mill __.checkFormat` |
| `integration` | Integration tests | `./mill -j0 integration-tests.cross[].test` |
| `benchmark` | Performance tests | `./mill benchmark.runJmh` |
| `std` | Standard library | `./mill stdlib.cross[_].compile` |
| `website` | Website build | `make -C website build` |

Sources: [.github/workflows/test.yml:41-332]()

## Publishing Local Versions

To test Chisel changes in other projects, publish a local SNAPSHOT version:

```bash
# Publish to local Ivy repository
./mill unipublish.publishLocal
```

This places compiled artifacts in `~/.ivy2/local/org.chipsalliance/`. The version string is automatically determined by Git state and appears as `<version>+<n>-<commit>-SNAPSHOT`.

**Check Current Version:**
```bash
./mill show unipublish.publishVersion
# Example output: 7.1.1+16-767b9eb3-SNAPSHOT
```

**Use in Other Projects:**

In your downstream project's `build.sbt`:
```scala
val chiselVersion = "7.1.1+16-767b9eb3-SNAPSHOT"
addCompilerPlugin("org.chipsalliance" % "chisel-plugin" % chiselVersion cross CrossVersion.full)
libraryDependencies += "org.chipsalliance" %% "chisel" % chiselVersion
```

**Clean Local Cache:**
```bash
rm -rf ~/.ivy2/local/org.chipsalliance/
```

Sources: [README.md:317-338]()

## Code Style and Formatting

Chisel uses Scalafmt for consistent code formatting. The configuration is in [.scalafmt.conf:1-33]().

**Key Style Rules:**
- Maximum line length: 120 characters
- Scala 2.13 source compatibility with Scala 3 dialect
- Alignment enabled for most constructs
- Rewrite rules: `SortImports`, `PreferCurlyFors`, `AvoidInfix`

**Format Configuration:**
```scala
version = 3.8.5
runner.dialect = scala213source3
maxColumn = 120
align = most
rewrite.rules = [SortImports, PreferCurlyFors, AvoidInfix]
```

The CI system automatically checks formatting in all pull requests via the `doc` job.

Sources: [.scalafmt.conf:1-33](), [.github/workflows/test.yml:196-211]()

## Development Environment Tips

**Ignored Files:**

The [.gitignore:1-28]() file specifies which files Git should ignore:
- Build outputs: `out/`, `target/`, `build/`
- Generated files: `*.fir`, `*.v`, `test_run_dir/`
- IDE files: `.idea`, `.vscode`, `.metals`, `.bloop`
- Mill artifacts: `.scala-build`, `.bsp`

**IDE Setup:**

Most contributors use IntelliJ IDEA or Metals (VS Code). After cloning:
1. Import as an SBT or Mill project
2. Let the IDE index the codebase
3. Install Scala plugin if not already present

Sources: [.gitignore:1-28]()

## Understanding the Architecture

Before contributing, understanding Chisel's three-phase architecture helps:

```mermaid
graph TB
    subgraph "Phase 1: Elaboration"
        UserCode["User Chisel Code"]
        Builder["Builder<br/>(chisel3.internal.Builder)"]
        DynamicContext["DynamicContext<br/>(Global state)"]
    end
    
    subgraph "Phase 2: FIRRTL Generation"
        ChiselIR["Chisel Internal IR<br/>(chisel3.firrtl.*)"]
        Converter["FIRRTL Converter"]
        FirrtlIR["FIRRTL IR"]
        Serializer["FIRRTL Serializer"]
    end
    
    subgraph "Phase 3: Hardware Generation"
        ChiselStage["ChiselStage"]
        CIRCTStage["CIRCTStage"]
        Firtool["firtool<br/>(CIRCT binary)"]
        Verilog["SystemVerilog Output"]
    end
    
    UserCode --> Builder
    Builder --> DynamicContext
    DynamicContext --> ChiselIR
    ChiselIR --> Converter
    Converter --> FirrtlIR
    FirrtlIR --> Serializer
    Serializer --> ChiselStage
    ChiselStage --> CIRCTStage
    CIRCTStage --> Firtool
    Firtool --> Verilog
```

**Chisel Compilation Architecture**: The three-phase compilation flow from user code to hardware.

**Phase 1 - Elaboration**: The `Builder` in `chisel3.internal.Builder` maintains global elaboration state, constructing the hardware graph as user code executes.

**Phase 2 - FIRRTL Generation**: The `Converter` transforms Chisel's internal IR (`chisel3.firrtl.*`) into standard FIRRTL IR, which the `Serializer` outputs as text.

**Phase 3 - Hardware Compilation**: `ChiselStage` and `CIRCTStage` invoke the external `firtool` binary to generate SystemVerilog.

Sources: [README.md:340-352]()

### Component Responsibilities

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `Builder` | `chisel3.internal.Builder` | Global state management during elaboration |
| `Module` | `chisel3.Module` | Base class for hardware modules |
| `Data` | `chisel3.Data` | Base class for hardware types |
| IR Classes | `chisel3.firrtl.*` | Internal representation of circuits |
| `Converter` | `chisel3.firrtl.Converter` | Transform Chisel IR to FIRRTL IR |
| `Emitter` | `chisel3.firrtl.Emitter` | Serialize FIRRTL to text |
| `ChiselStage` | `chisel3.stage.ChiselStage` | High-level compilation API |

For deeper architectural details, see the [Compilation Pipeline](#6) documentation.

Sources: [README.md:340-352]()

## Getting Help

If you encounter issues or have questions:

1. **Check Documentation**: Review the [README.md:255-280]() and website documentation
2. **Search Issues**: Look for similar problems in GitHub Issues
3. **Gitter Chat**: Join the [Chisel Gitter channel](https://gitter.im/freechipsproject/chisel3) for quick questions
4. **Dev Meetings**: Chisel development meetings occur Mondays 9-10am PT, with notes at the link in [README.md:269-273]()
5. **File an Issue**: For bugs or feature requests, open a GitHub issue with a minimal reproduction

Sources: [README.md:255-273]()

## Next Steps

- **Build System Details**: See [Build System](#8.1) for SBT/Mill configuration and cross-compilation
- **CI/CD Infrastructure**: See [CI/CD Pipeline](#8.2) for GitHub Actions workflows and release process
- **Contribution Guidelines**: See [Contributing Code](#8.3) for PR guidelines and code review process
- **Repository Layout**: See [Repository Structure](#8.4) for detailed module organization

Sources: [README.md:1-385]()

---


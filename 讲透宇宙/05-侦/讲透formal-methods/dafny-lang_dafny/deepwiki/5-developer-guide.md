<!-- source: DeepWiki mcp.deepwiki.com · repo dafny-lang/dafny · page 5 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Scripts/git-cp.sh](Scripts/git-cp.sh)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/README.md](Source/IntegrationTests/TestFiles/LitTests/LitTest/README.md)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/allow-warnings.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/allow-warnings.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/allow-warnings.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/cli/allow-warnings.dfy.expect)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/CoinductiveProofs.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/CoinductiveProofs.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/SubsetTypes.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny0/SubsetTypes.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny1/SchorrWaite.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/dafny1/SchorrWaite.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5283.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5283.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5283.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5283.dfy.expect)

</details>



The Developer Guide provides high-level guidance for contributors working on the Dafny project. It covers building the codebase from source, executing tests, understanding the continuous integration and delivery pipelines, and contributing to documentation and release workflows.

For detailed technical instructions on specific sub-topics, consult the following child pages:
- **Building and developing locally**: See [Building from Source](#5.1) for Makefile targets, dependency setup (`.NET SDK`, `Z3`), and pre-commit hooks.
- **Testing infrastructure**: See [Testing Infrastructure](#5.2) for `XUnit` unit tests, `LitTests` integration framework, and `XUnitExtensions` commands.
- **CI/CD pipelines**: See [CI/CD Pipeline](#5.3) for GitHub Actions workflows, test sharding, coverage thresholds, and release automation.
- **Documentation workflows**: See [Documentation System](#5.4) for the Jekyll documentation site, DafnyRef reference manual, error catalog, and syntax highlighting.

---

## Repository and Build Architecture

The Dafny repository organizes its C# source files, language components, test suites, and automation scripts under a standard directory layout. Developers interact with these modules via standard `.NET` CLI tools and the top-level `Makefile`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["Command Line Interface"]
        Pipeline["Verification Pipeline"]
        Tests["Integration Tests"]
    end

    subgraph "CodeEntitySpace"
        DafnyDriver["Source/Dafny/DafnyDriver.cs"]
        ExecutionEngine["Source/DafnyPipeline/ExecutionEngine.cs"]
        IntegrationTests["Source/IntegrationTests/TestFiles/LitTests/LitTest/"]
    end

    CLI --> DafnyDriver
    Pipeline --> ExecutionEngine
    Tests --> IntegrationTests
```

**Architecture to Code Mapping**: Associates high-level system functions with their corresponding C# entry points and test directories.

Sources: [CONTRIBUTING.md:41-45](), [Source/IntegrationTests/TestFiles/LitTests/LitTest/README.md:1-10]()

---

## 5.1 Building from Source

Building Dafny locally requires the `.NET 8.0` SDK and the `Z3` SMT solver. The project utilizes a `Makefile` to simplify common development commands, manage code formatting, and handle code generation bootstraps.

- **Dependencies**: Developers must install `dotnet` SDK 8.0.x and configure `Z3` binaries (`Makefile`, [.github/workflows/msbuild.yml:14]()).
- **Bootstrap and Generation**: The build system processes parser grammars using Coco/R and compiles embedded Dafny modules into C# files like `GeneratedFromDafny.cs` (CONTRIBUTING.md:88).
- **Code Style**: Dafny enforces formatting consistency using `dotnet format` via `make format` (`Makefile:94-95`).

For complete build instructions, toolchain versions, and troubleshooting, see [Building from Source](#5.1).

Sources: [CONTRIBUTING.md:85-90](), [Makefile:10-95](), [.github/workflows/msbuild.yml:14]()

---

## 5.2 Testing Infrastructure

Dafny employs a multi-layered testing strategy combining unit tests, integration tests via the `Lit` framework, and language server verification tests.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UnitTesting["Unit Testing"]
        IntegrationTesting["Lit Integration Tests"]
        MultiBackend["Multi-Compiler Testing"]
    end

    subgraph "CodeEntitySpace"
        XUnitRunner["Source/XUnitExtensions/"]
        LitRunner["Source/IntegrationTests/"]
        TestDafny["Source/TestDafny/"]
    end

    UnitTesting --> XUnitRunner
    IntegrationTesting --> LitRunner
    MultiBackend --> TestDafny
```

**Testing Framework Mapping**: Connects testing methodologies to the corresponding C# test projects and runners.

- **Unit Tests**: Implemented with `XUnit` across various `*.Test` directories under `Source/` (CONTRIBUTING.md:43).
- **Integration Tests**: Managed via the `IntegrationTests` project using `Lit` headers and `.expect` output comparisons (`Source/IntegrationTests/TestFiles/LitTests/LitTest/README.md:1-15`).
- **Uniform Backend Testing**: Uses `%testDafnyForEachCompiler` to run integration tests across multiple target languages (`Source/IntegrationTests/TestFiles/LitTests/LitTest/README.md:51-63`).

For detailed instructions on running, debugging, and writing tests, see [Testing Infrastructure](#5.2).

Sources: [CONTRIBUTING.md:36-46](), [Source/IntegrationTests/TestFiles/LitTests/LitTest/README.md:1-69]()

---

## 5.3 CI/CD Pipeline

Continuous Integration and Continuous Deployment are managed through GitHub Actions workflows that automate testing, code coverage analysis, and release packaging.

- **Workflows**: Main validation occurs via `msbuild.yml`, while unit and integration tests are handled by reusable workflows like `xunit-tests-reusable.yml` and `integration-tests-reusable.yml`.
- **Sharding**: To optimize execution time, test suites are sharded across multiple CI runners using environment variables (`.github/workflows/xunit-tests-reusable.yml:112-113`).
- **Coverage**: The pipeline enforces code coverage thresholds using `dotnet-coverage` and `reportgenerator`.
- **Releases**: Nightly builds and formal releases are packaged using `Scripts/package.py` to bundle binaries, Z3 solvers, and runtime assets.

For comprehensive details on workflow configuration, sharding, and release publication, see [CI/CD Pipeline](#5.3).

Sources: [.github/workflows/msbuild.yml:1-193](), [.github/workflows/xunit-tests-reusable.yml:1-168](), [.github/workflows/integration-tests-reusable.yml:1-203](), [Scripts/package.py:1-40]()

---

## 5.4 Documentation System

Dafny's documentation workflow supports the main Jekyll-based documentation site, the DafnyRef reference manual, automated error catalog generation, and syntax definitions.

- **Jekyll Site**: Located in the `docs/` directory and built using Bundler for local preview and publication.
- **Reference Manual**: Built using Pandoc and Tectonic toolchains (`docs/DafnyRef/Makefile:1-27`).
- **Options and Catalogs**: Command-line options and error catalogs are dynamically generated to keep user guides synchronized with DafnyDriver implementations.

For instructions on building documentation locally and updating reference materials, see [Documentation System](#5.4).

Sources: [CONTRIBUTING.md:32-34](), [docs/Gemfile:1-32](), [docs/DafnyRef/Makefile:1-26]()

---


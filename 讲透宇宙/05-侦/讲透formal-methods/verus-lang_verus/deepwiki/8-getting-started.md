<!-- source: DeepWiki mcp.deepwiki.com · repo verus-lang/verus · page 8 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [source/.envrc](source/.envrc)
- [tools/activate](tools/activate)
- [tools/activate.fish](tools/activate.fish)
- [tools/shell.nix](tools/shell.nix)

</details>



This page serves as a guide for new users and contributors entering the Verus project. Verus is a verification tool for Rust code that relies on powerful SMT solvers to statically check correctness without runtime overhead [README.md:5-14](). 

For detailed instructions and tutorials, explore the child pages below:
- **[Installation and Setup](#8.1)**: Installing prebuilt binaries, building from source, and setting up editors.
- **[Contributing to Verus](#8.2)**: Contributing code, running tests, formatting requirements, and PR guidelines.
- **[Tutorial Examples](#8.3)**: Exploring the `examples/` directory, guides, and exercises.

Sources: [README.md:5-33]()

---

## 8.1. Installation and Setup

Getting Verus running on your system depends on whether you are an end-user or a developer building from source. End-users can quickly download pre-built binary releases for major operating systems (macOS, Linux, and Windows) [INSTALL.md:1-16](). Developers who want to modify the verifier itself must build Verus from source using the `vargo` build wrapper [BUILD.md:1-30](), [tools/activate:1-25]().

Editor configuration—particularly for VS Code via `rust-analyzer`—ensures smooth development workflows with syntax highlighting and LSP integration [CONTRIBUTING.md:74-80](). For detailed instructions on installing toolchains, handling OS-specific requirements like macOS Gatekeeper, and configuring your environment, see [Installation and Setup](#8.1).

Diagram: Installation and Environment Architecture
```mermaid
graph TB
    subgraph "Installation Options"
        Binary["BinaryReleases"]
        Source["SourceBuild"]
    end
    
    subgraph "Environment Setup"
        Toolchain["RustupToolchain"]
        Z3["SMTSolverZ3"]
        Editor["EditorConfig"]
    end
    
    subgraph "Verification and Use"
        VerusCli["verusCommand"]
        VstdLib["vstdStandardLibrary"]
    end
    
    Binary --> Toolchain
    Source --> Toolchain
    Source --> Z3
    Toolchain --> Editor
    Editor --> VerusCli
    VerusCli --> VstdLib
```
Sources: [INSTALL.md:1-88](), [BUILD.md:1-80](), [CONTRIBUTING.md:74-80]()

---

## 8.2. Contributing to Verus

Verus welcomes open-source contributions, ranging from bug reports and documentation to new verifier features and standard library modules [CONTRIBUTING.md:1-5](). Because the verifier is complex and critical for correctness, contributions adhere to strict quality standards, human-written pull request descriptions, and disclosure rules for AI-assisted code [CONTRIBUTING.md:19-40]().

Before submitting code, contributors must ensure proper formatting using `verusfmt` and `rustfmt`, and run test suites via `vargo test` [CONTRIBUTING.md:45-73](), [CONTRIBUTING.md:124-141](). For complete guidelines on PR expectations, test execution, and internal code documentation, see [Contributing to Verus](#8.2).

Diagram: Contribution Workflow
```mermaid
graph LR
    subgraph "Contribution Workflow"
        Issue["IdentifyIssue"]
        Code["ImplementChanges"]
        Format["CheckAndFormat"]
        Test["RunTestSuite"]
        PR["SubmitPullRequest"]
    end
    
    Issue --> Code
    Code --> Format
    Format --> Test
    Test --> PR
```
Sources: [CONTRIBUTING.md:1-141]()

---

## 8.3. Tutorial Examples

To understand how to write verified Rust code, Verus provides a rich collection of examples spanning basic functions, data structures, loops, and advanced concurrent state machines [README.md:47-54](). Navigating the `examples/` directory and unit test files offers concrete demonstrations of specifications (`requires`, `ensures`), proof blocks, and the `vstd` library [README.md:47-54]().

For a structured tour of guide examples, state machine tutorials, iterators, integer rings, and summer school exercises, see [Tutorial Examples](#8.3).

Diagram: Example Categories and Resources
```mermaid
graph TB
    subgraph "Example Resources"
        ExDir["ExamplesDirectory"]
        Tests["RustVerifyTests"]
        Playground["VerusPlayground"]
    end
    
    subgraph "Verification Topics"
        Basic["BasicSpecs"]
        Collections["CollectionsSeqMap"]
        Concurrency["StateMachines"]
    end
    
    ExDir --> Basic
    ExDir --> Collections
    Tests --> Concurrency
    Playground --> Basic
```
Sources: [README.md:28-54]()

---


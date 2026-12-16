<!-- source: DeepWiki mcp.deepwiki.com · repo semgrep/semgrep · page 8 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/nightly.jsonnet](.github/workflows/nightly.jsonnet)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/test-e2e-semgrep-ci.jsonnet](.github/workflows/test-e2e-semgrep-ci.jsonnet)
- [.github/workflows/test-e2e-semgrep-ci.yml](.github/workflows/test-e2e-semgrep-ci.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [changelog.d/uv.changed](changelog.d/uv.changed)
- [cli/Makefile](cli/Makefile)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/setup.py](cli/setup.py)
- [cli/src/semgrep/__init__.py](cli/src/semgrep/__init__.py)
- [cli/tests/check-markers](cli/tests/check-markers)
- [cli/uv.lock](cli/uv.lock)
- [dune-project](dune-project)
- [opam-lockfiles/semgrep.opam.linux-amd64.locked](opam-lockfiles/semgrep.opam.linux-amd64.locked)
- [opam-lockfiles/semgrep.opam.linux-arm64.locked](opam-lockfiles/semgrep.opam.linux-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-arm64.locked](opam-lockfiles/semgrep.opam.mac-arm64.locked)
- [opam-lockfiles/semgrep.opam.mac-x86.locked](opam-lockfiles/semgrep.opam.mac-x86.locked)
- [opam-lockfiles/semgrep.opam.windows-x86.locked](opam-lockfiles/semgrep.opam.windows-x86.locked)
- [perf/README.md](perf/README.md)
- [release_changes.md](release_changes.md)
- [scripts/pick-lockfile.sh](scripts/pick-lockfile.sh)
- [scripts/release/bump](scripts/release/bump)
- [scripts/release/linuxbrew.Dockerfile](scripts/release/linuxbrew.Dockerfile)
- [semgrep.opam](semgrep.opam)
- [semgrep.opam.template](semgrep.opam.template)
- [setup.py](setup.py)
- [src/configuring/dune](src/configuring/dune)
- [src/core/Version.ml](src/core/Version.ml)

</details>



This document provides resources and information for developers working on the Semgrep codebase. It covers development environment setup, building, testing, debugging, and dogfooding practices. For more specific information on related topics, see [Development Environment](#6.1), [Metrics and Telemetry](#6.2), [Dogfooding](#6.3), and [Git Integration](#6.4).

## Development Environment Setup

Semgrep development is well-supported in Visual Studio Code with pre-configured tasks and debugging configurations to streamline the development workflow.

### VS Code Configuration

```mermaid
graph TD
    VSCodeIDE["VS Code IDE"] --> TasksJSON["tasks.json"]
    VSCodeIDE --> LaunchJSON["launch.json"]
    
    TasksJSON --> MakeCommand["make"]
    TasksJSON --> MakeCoreCommand["make core"]
    TasksJSON --> MakeCoreBCCommand["make core-bc"]
    TasksJSON --> MakeTestBCCommand["make test-bc"]
    TasksJSON --> MakeTestCommand["make test"]
    
    LaunchJSON --> OcamlEarlybird["type: ocaml.earlybird"]
    OcamlEarlybird --> SemgrepCoreConfig["name: Semgrep Core: Help"]
    OcamlEarlybird --> OSemgrepConfig["name: OSemgrep: Help"]
    OcamlEarlybird --> OSemgrepLSPConfig["name: OSemgrep: LSP"]
    OcamlEarlybird --> TestLSConfig["name: Test: LS"]
    
    SemgrepCoreConfig --> SemgrepCoreBCPath["program: bin/semgrep-core.bc"]
    OSemgrepConfig --> OSemgrepBCPath["program: bin/osemgrep.bc"]
    OSemgrepLSPConfig --> OSemgrepBCPath
    TestLSConfig --> TestBCPath["program: _build/default/src/tests/test.bc"]
```

Sources: [.vscode/tasks.json:1-47](), [.vscode/launch.json:1-37]()

### Build Tasks

VS Code is configured with the following build tasks in `tasks.json`:

| Task | Command | Description |
|------|---------|-------------|
| Build | `make` | Build the entire project |
| Build Core | `make core` | Build just the core engine |
| Build Core Bytecode | `make core-bc` | Build core as bytecode for debugging |
| Build Test Bytecode | `make test-bc` | Build tests as bytecode for debugging |
| Test | `make test` | Run the test suite |

Sources: [.vscode/tasks.json:5-46]()

## Build System

Semgrep uses a Make-based build system to build various components of the codebase. The build system compiles both native executables for regular use and bytecode versions for debugging.

```mermaid
graph TD
    BuildSystem["Build System"] --> MakeFile["Makefile"]
    MakeFile --> MakeAll["make (all targets)"]
    MakeFile --> MakeCore["make core (core engine only)"]
    MakeFile --> MakeCoreBytecode["make core-bc (bytecode for debugging)"]
    MakeFile --> MakeTestBytecode["make test-bc (test bytecode)"]
    
    MakeAll --> NativeArtifacts["Native Executables"]
    MakeAll --> BytecodeArtifacts["Bytecode Executables"]
    
    NativeArtifacts --> SemgrepCoreBin["bin/semgrep-core"]
    NativeArtifacts --> OSemgrepBin["bin/osemgrep"]
    
    BytecodeArtifacts --> SemgrepCoreBC["bin/semgrep-core.bc"]
    BytecodeArtifacts --> OSemgrepBC["bin/osemgrep.bc"]
    BytecodeArtifacts --> TestBC["_build/default/src/tests/test.bc"]
```

Sources: [.vscode/tasks.json:5-28]()

## Debugging

Semgrep can be debugged using VS Code's OCaml Earlybird debugger with pre-configured launch configurations.

### Debug Configurations

```mermaid
graph TD
    EarlybirdDebugger["ocaml.earlybird debugger"] --> BuildCoreBCTask["preLaunchTask: Build Core Bytecode"]
    EarlybirdDebugger --> BuildTestBCTask["preLaunchTask: Build Test Bytecode"]
    
    BuildCoreBCTask --> SemgrepCoreBinary["bin/semgrep-core.bc"]
    BuildCoreBCTask --> OSemgrepBinary["bin/osemgrep.bc"]
    BuildTestBCTask --> TestBinary["_build/default/src/tests/test.bc"]
    
    SemgrepCoreBinary --> HelpArgument["arguments: ['--help']"]
    OSemgrepBinary --> HelpArgument
    OSemgrepBinary --> LSPArgument["arguments: ['lsp', '--experimental']"]
    TestBinary --> LSTestArgument["arguments: ['test', 'Language Server']"]
```

VS Code is configured with the following debug configurations in `launch.json`:

| Configuration | Program | Arguments | Pre-Launch Task |
|---------------|---------|-----------|----------------|
| Semgrep Core: Help | `bin/semgrep-core.bc` | `--help` | Build Core Bytecode |
| OSemgrep: Help | `bin/osemgrep.bc` | `--help` | Build Core Bytecode |
| OSemgrep: LSP | `bin/osemgrep.bc` | `lsp --experimental` | Build Core Bytecode |
| Test: LS | `_build/default/src/tests/test.bc` | `test "Language Server"` | Build Test Bytecode |

Each configuration requires building the corresponding bytecode file before launching the debugger.

Sources: [.vscode/launch.json:1-37]()

## Dogfooding

Semgrep practices "dogfooding" (running Semgrep on itself) as part of its development and benchmarking process. This helps ensure quality and identify performance issues in real-world codebases.

### Dogfooding Preparation Script

```mermaid
graph TD
    DogfoodPrepScript["perf/bench/dogfood/prep script"] --> InputDir["mkdir -p input"]
    InputDir --> YmlExtract["gunzip -c semgrep_r_all.yml.gz > input/semgrep.yml"]
    YmlExtract --> InputCD["cd input"]
    InputCD --> ShallowCloneFunction["shallow_clone() bash function"]
    
    ShallowCloneFunction --> SemgrepAppRepo["name: semgrep-app"]
    ShallowCloneFunction --> SemgrepRepo["name: semgrep"]
    
    SemgrepAppRepo --> GitHubURL["url: git@github.com:returntocorp/semgrep-app.git"]
    SemgrepRepo --> GitHubURL2["url: git@github.com:returntocorp/semgrep-app.git"]
    
    SemgrepAppRepo --> CommitHash["commit: a660afb6bdb397862cab5b54221540a58698f55b"]
    SemgrepRepo --> CommitHash
    
    GitHubURL --> GitCommands["git commands (init, remote add, fetch, checkout)"]
    GitHubURL2 --> GitCommands
```

The `perf/bench/dogfood/prep` script prepares the environment for running Semgrep against its own codebase:

1. Creates an `input` directory
2. Extracts compressed ruleset (`semgrep_r_all.yml.gz`) to `input/semgrep.yml`
3. Defines a `shallow_clone` function for efficiently cloning specific commits
4. Clones the following repositories at specific commits:
   - `semgrep-app` from `git@github.com:returntocorp/semgrep-app.git` (commit: `a660afb6bdb397862cab5b54221540a58698f55b`)
   - `semgrep` from the same repository and commit

This preparation enables benchmarking Semgrep's performance when scanning its own codebase.

Sources: [perf/bench/dogfood/prep:1-44]()

## Development Workflow

Based on the provided configuration files, a typical Semgrep development workflow involves the following steps:

```mermaid
graph TD
    Development["Development Process"] --> MakeCommand["make (build all)"]
    MakeCommand --> MakeCoreCommand["make core (build core only)"]
    MakeCoreCommand --> MakeCoreBCCommand["make core-bc (build bytecode for debugging)"]
    MakeCoreBCCommand --> MakeTestCommand["make test (run tests)"]
    
    MakeTestCommand --> DebugComponents["Debug Components (if needed)"]
    DebugComponents --> EarlybirdSemgrepCore["Debug bin/semgrep-core.bc"]
    DebugComponents --> EarlybirdOSemgrep["Debug bin/osemgrep.bc"]
    DebugComponents --> EarlybirdTestBC["Debug test.bc"]
    
    MakeTestCommand --> DogfoodTesting["Dogfooding Testing"]
    DogfoodTesting --> PrepScript["perf/bench/dogfood/prep"]
    PrepScript --> SemgrepRun["Run Semgrep on Semgrep"]
    SemgrepRun --> AnalyzeResults["Analyze Results"]
    AnalyzeResults --> FixIssues["Fix Issues"]
    FixIssues --> MakeCommand
```

This development cycle involves:

1. Building components with Make commands
2. Testing functionality with `make test`
3. Debugging issues using bytecode compilation and the VS Code Earlybird debugger
4. Dogfooding by running Semgrep on itself
5. Iterating based on results

Sources: [.vscode/tasks.json:1-47](), [.vscode/launch.json:1-37](), [perf/bench/dogfood/prep:1-44]()

## Core Development Components

The Semgrep development environment centers around these key components:

| Component | File Path | Description |
|-----------|-----------|-------------|
| Semgrep Core | `bin/semgrep-core.bc` | Core pattern matching engine (OCaml bytecode) |
| OSemgrep | `bin/osemgrep.bc` | OCaml CLI implementation (bytecode) |
| Language Server | `bin/osemgrep.bc lsp --experimental` | Language Server Protocol implementation |
| Test Framework | `_build/default/src/tests/test.bc` | Test suite for Semgrep components |
| Dogfooding Script | `perf/bench/dogfood/prep` | Script for testing Semgrep on itself |

These components comprise the core building blocks of the Semgrep development ecosystem.

Sources: [.vscode/launch.json:1-37](), [.vscode/tasks.json:1-47](), [perf/bench/dogfood/prep:1-44]()

## Best Practices for Semgrep Development

Based on the configuration files and build system, several best practices emerge for Semgrep development:

1. **Use the provided VS Code tasks** for building and testing
2. **Build bytecode versions** (`make core-bc`, `make test-bc`) when debugging is needed
3. **Use the OCaml Earlybird debugger** for stepping through OCaml code
4. **Run the test suite** (`make test`) after making changes
5. **Test Semgrep against itself** using the dogfooding scripts to verify both functionality and performance

Following these practices ensures a smoother development experience and helps maintain code quality throughout the project.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo crystal-lang/crystal · page 6 Development Infrastructure · fetched 2026-11-17 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/forward-compatibility.yml](.github/workflows/forward-compatibility.yml)
- [.github/workflows/interpreter.yml](.github/workflows/interpreter.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/llvm.yml](.github/workflows/llvm.yml)
- [.github/workflows/openssl.yml](.github/workflows/openssl.yml)
- [.github/workflows/regex-engine.yml](.github/workflows/regex-engine.yml)
- [.github/workflows/wasm32.yml](.github/workflows/wasm32.yml)
- [.github/workflows/win.yml](.github/workflows/win.yml)
- [.github/workflows/win_build_portable.yml](.github/workflows/win_build_portable.yml)
- [.github/workflows/xml.yml](.github/workflows/xml.yml)
- [.gitignore](.gitignore)
- [.mbake.toml](.mbake.toml)
- [Makefile](Makefile)
- [Makefile.win](Makefile.win)
- [bin/ci](bin/ci)
- [bin/crystal](bin/crystal)
- [bin/crystal.bat](bin/crystal.bat)
- [bin/crystal.ps1](bin/crystal.ps1)
- [lib/sanitize/Makefile](lib/sanitize/Makefile)
- [samples/Makefile](samples/Makefile)
- [samples/Makefile.win](samples/Makefile.win)
- [scripts/generate_data.mk](scripts/generate_data.mk)
- [shell.nix](shell.nix)
- [spec/std/data/zoneinfo.zip](spec/std/data/zoneinfo.zip)
- [spec/std/data/zoneinfo/Foo/Bar](spec/std/data/zoneinfo/Foo/Bar)

</details>



## Purpose and Scope

This page documents the development infrastructure for Crystal, providing an overview of the build systems, CI/CD pipelines, developer tooling, and release workflows. It coordinates compilation across Unix-like systems, Windows, and WebAssembly, leveraging automated scripts and containerized environments.

For detailed information on specific subsystems, see the child pages:
- [Build System](#6.1) — Explain the Makefile-based build system, bin/crystal wrapper, LLVM integration, cross-platform compilation, and Windows build scripts in etc/win-ci/
- [CI/CD Pipeline](#6.2) — Document CircleCI and GitHub Actions workflows for testing, building, and distributing Crystal across platforms
- [Documentation Generation](#6.3) — Explain the crystal docs command, Doc::Generator, HTML/JSON output formats, doc comment syntax, and the markd Markdown renderer
- [Maintenance Scripts, Samples and Test Suites](#6.4) — Document scripts/ (changelog, unicode/data generators, release automation), etc/ shell completions and debugger helpers, samples/, and the layout of the spec/ test suites

---

## Infrastructure Overview

The development infrastructure integrates local developer tooling, version control metadata, and automated continuous integration pipelines. It supports building the compiler binary (`crystal`), running test suites (`_spec`), generating documentation, and creating platform-specific distribution packages.

**Infrastructure Flow Diagram**

```mermaid
graph TB
    subgraph LocalDev["Local Development"]
        Dev["Developer"]
        Makefile["Makefile"]
        MakefileWin["Makefile.win"]
        BinCrystal["bin/crystal"]
        BinCI["bin/ci"]
    end

    subgraph VersionControl["Version Control"]
        Git["Git Repository"]
        VERSION["src/VERSION"]
    end

    subgraph TestingInfra["Testing Infrastructure"]
        GitHubActions["GitHub Actions<br/>.github/workflows/linux.yml"]
        CircleCI["CircleCI<br/>.circleci/config.yml"]
        NixShell["shell.nix"]
    end

    subgraph BuildArtifacts["Build Artifacts"]
        Compiler[".build/crystal"]
        Specs[".build/*_spec"]
        Docs["docs/"]
    end

    Dev --> Makefile
    Dev --> MakefileWin
    Dev --> BinCrystal
    Makefile --> Compiler
    Makefile --> Specs
    Makefile --> Docs

    Git --> GitHubActions
    Git --> CircleCI
    GitHubActions --> Specs
    CircleCI --> Compiler

    VERSION --> Compiler
    BinCI --> GitHubActions
    BinCI --> CircleCI
    NixShell --> Dev
```

Sources: [Makefile:1-176](), [Makefile.win:1-177](), [bin/crystal:1-200](), [bin/ci:1-281](), [.circleci/config.yml:1-214](), [.github/workflows/linux.yml:1-113](), [shell.nix:1-105]()

---

## 6.1 Build System

The build system relies on GNU Make for Unix-like environments (`Makefile`) and NMAKE/cmd-based makefiles for Windows (`Makefile.win`). It handles dependency discovery (such as `llvm-config` via [Makefile:83-88]() or [Makefile.win:81-84]()), C extension compilation (`src/llvm/ext/`), and compiler bootstrapping.

The wrapper script `bin/crystal` acts as the primary entry point for developers, intercepting compiler execution to ensure `CRYSTAL_PATH` [bin/crystal:136]() points correctly to the repository's source tree and preferring a locally compiled compiler binary at `.build/crystal` [bin/crystal:192-195]() over system installations.

For detailed documentation, see [Build System](#6.1).

Sources: [Makefile:1-176](), [Makefile.win:1-177](), [bin/crystal:1-200]()

---

## 6.2 CI/CD Pipeline

Crystal utilizes a multi-provider CI/CD architecture combining GitHub Actions and CircleCI to guarantee cross-platform stability and automated releases.

- **GitHub Actions**: Manages pull request validation, matrix testing across Linux (`.github/workflows/linux.yml`), Windows (`.github/workflows/win.yml`), LLVM versions (`.github/workflows/llvm.yml`), WebAssembly (`.github/workflows/wasm32.yml`), and OpenSSL runtime environments (`.github/workflows/openssl.yml`).
- **CircleCI**: Orchestrates nightly builds, tagging verification, container publishing, and release asset generation using workflow configurations defined in [.circleci/config.yml:1-214]().

**CI/CD Pipeline Architecture**

```mermaid
graph TB
    subgraph GHA["GitHub Actions Workflows"]
        LinuxWorkflow[".github/workflows/linux.yml"]
        WinWorkflow[".github/workflows/win.yml"]
        LLVMWorkflow[".github/workflows/llvm.yml"]
        WasmWorkflow[".github/workflows/wasm32.yml"]
    end

    subgraph Circle["CircleCI Workflows"]
        ConfigCircle[".circleci/config.yml"]
        JobLinux["test_linux"]
        JobAlpine["test_alpine"]
        JobDarwin["test_darwin"]
    end

    subgraph Helpers["Execution Helpers"]
        BinCI["bin/ci"]
        BuildScript["bin/ci build"]
    end

    LinuxWorkflow --> BinCI
    WinWorkflow --> BinCI
    LLVMWorkflow --> BinCI
    WasmWorkflow --> BinCI
    ConfigCircle --> JobLinux
    ConfigCircle --> JobAlpine
    ConfigCircle --> JobDarwin
    JobLinux --> BuildScript
    JobAlpine --> BuildScript
    JobDarwin --> BuildScript
```

For detailed documentation, see [CI/CD Pipeline](#6.2).

Sources: [.circleci/config.yml:1-214](), [.github/workflows/linux.yml:1-113](), [.github/workflows/win.yml:1-30](), [.github/workflows/llvm.yml:1-53](), [.github/workflows/wasm32.yml:1-54](), [bin/ci:1-281]()

---

## 6.3 Documentation Generation

API documentation is generated using the built-in compiler subcommand `crystal docs`, driven by `src/docs_main.cr` and `Doc::Generator`. It parses source code and doc comments, leveraging the `markd` Markdown parser/renderer vendored in the project to convert inline documentation into comprehensive HTML and JSON payloads.

For detailed documentation, see [Documentation Generation](#6.3).

Sources: [Makefile.win:153-157]()

---

## 6.4 Maintenance Scripts, Samples and Test Suites

The repository contains auxiliary tooling and resource trees to assist core developers:
- `scripts/`: Maintenance scripts for changelog updates, Unicode data generators, and release automation.
- `samples/`: Example programs validating compiler features and standard library modules, built via `make samples` [Makefile.win:149-151]().
- `spec/`: Comprehensive test suites including standard library specs (`std_spec`), compiler specs (`compiler_spec`), and primitive tests (`primitives_spec`) orchestrated by the Makefile [Makefile:143-164]().

For detailed documentation, see [Maintenance Scripts, Samples and Test Suites](#6.4).

Sources: [Makefile:143-164](), [Makefile.win:149-151]()

---


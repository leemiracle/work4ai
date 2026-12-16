# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



Kaitai Struct (KS) is a declarative language and toolset for parsing binary data structures. It allows developers to describe a format once and automatically generate parser code for a wide variety of programming languages. This document provides a high-level introduction to the project purpose, its umbrella architecture, and how the various components fit together.

## What is Kaitai Struct?

Kaitai Struct is a declarative language used to describe various binary data structures laid out in files or memory, such as binary file formats and network stream packet formats [README.md:12-14](). 

The core philosophy is to replace repetitive, error-prone manual parsing code with a single source of truth: the `.ksy` file [README.md:26-33](). Once a format is described, the Kaitai Struct Compiler (`ksc`) generates source files in a target programming language [README.md:16-19](). These generated modules provide a clean API to access parsed data [README.md:19-22]().

### The Development Workflow

Using Kaitai Struct typically follows a standard lifecycle:
1. **Describe**: Create a `.ksy` file defining the structure [README.md:45]().
2. **Debug**: Use the [Web IDE](https://ide.kaitai.io/) or the console visualizer `ksv` to verify the format [README.md:46-49]().
3. **Compile**: Use `ksc` to generate source code for your target language [README.md:50-51]().
4. **Integrate**: Include the generated code and the small language-specific KS runtime library in your project [README.md:52-54]().
5. **Parse**: Use the generated classes to read binary data [README.md:55-56]().

For a deeper dive into these steps and the underlying logic, see **[Key Concepts](#1.1)**.

## High-Level Architecture

Kaitai Struct is not a single monolithic application but an ecosystem of tools and libraries.

### System Components Diagram

The following diagram illustrates how the system bridges the gap between a declarative `.ksy` specification and a running application.

```mermaid
graph TD
    subgraph "Natural Language / Design Space"
        KSY_FILE["'.ksy' Format Specification"]
    end

    subgraph "Code Entity Space: Tooling"
        KSC["'ksc' (kaitai_struct_compiler)"]
        VISUALIZER["'ksv' (kaitai_struct_visualizer)"]
    end

    subgraph "Code Entity Space: Runtimes & Output"
        GEN_PARSER["Generated Parser Code (e.g., '.py', '.java', '.cpp')"]
        RUNTIME["'KaitaiStream' Runtime Library"]
    end

    KSY_FILE --> KSC
    KSY_FILE --> VISUALIZER
    KSC --> GEN_PARSER
    GEN_PARSER -.->|"depends on"| RUNTIME
    RUNTIME -->|"reads"| BINARY_DATA["Binary Data (File/Stream)"]
```

**Sources:** [README.md:10-22](), [README.md:42-56](), [.gitmodules:1-57]()

## The Umbrella Repository

The `kaitai_struct` repository functions as an **umbrella repository** [README.md:8](). It does not contain the source code for the compiler or runtimes directly; instead, it organizes them as Git submodules [README.md:6-8]().

### Repository Structure

| Component | Submodule Path | Role |
|-----------|----------------|------|
| **Compiler** | `compiler` | The Scala-based compiler (`ksc`) [.gitmodules:13-15]() |
| **Formats** | `formats` | A library of community-contributed `.ksy` files [.gitmodules:25-27]() |
| **Runtimes** | `runtime/*` | Language-specific implementations of the `KaitaiStream` interface [.gitmodules:1-9, 16-24, 31-36, 43-57]() |
| **Tests** | `tests` | Cross-language test suite [.gitmodules:10-12]() |
| **Visualizer** | `visualizer` | The Ruby-based console visualizer (`ksv`) [.gitmodules:28-30]() |

For details on how these submodules are managed and why contributors should fork individual component repos, see **[Project Structure](#1.2)**.

## Supported Languages

The project supports a vast array of target languages through its runtime libraries:

*   **Compiled/Static:** C++/STL, C#, Go, Java, Nim, Rust, Zig.
*   **Scripting/Dynamic:** JavaScript, Lua, Perl, PHP, Python, Ruby.

**Sources:** [.gitmodules:1-57](), [README.md:58-59]()

## Licensing

Kaitai Struct uses a dual-licensing approach to ensure the tooling remains open while the generated code can be used in diverse environments:
*   **Compiler (`ksc`)**: GPLv3+ [README.md:219-220]()
*   **Runtime Libraries**: Typically MIT or Apache 2.0 (permissive), allowing generated parsers to be used in proprietary projects [README.md:221-224]()

---
**Next Steps:**
*   Learn about the `.ksy` format and the `KaitaiStream` contract in **[Key Concepts](#1.1)**.
*   Understand the repository layout and submodule management in **[Project Structure](#1.2)**.

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/README.md](runtime/README.md)

</details>



This document introduces the fundamental concepts of Kaitai Struct, explaining the core components that make up the system and how they work together. It covers the .ksy format descriptions, the compiler, runtime libraries, and how generated parsers are used in applications. For information about the overall project structure and organization, see [Project Structure](#1.2).

## What is Kaitai Struct?

Kaitai Struct is a declarative language and toolset designed for parsing binary data structures. It allows developers to describe binary file formats or network protocol structures once in a `.ksy` file and then generate parser code in multiple programming languages.

The primary purpose of Kaitai Struct is to replace error-prone, repetitive code for binary parsing with a standardized, cross-language approach that is both maintainable and reusable.

Sources: [README.md:9-21]()

## Core Components

Kaitai Struct consists of four main components that work together to make binary parsing easier:

```mermaid
graph TD
    subgraph "Development Space"
    KSY["'.ksy' Format Description"]
    KSC["'ksc' Compiler"]
    end

    subgraph "Code Entity Space"
    GEN["Generated Parser Code"]
    RT["Runtime Libraries ('KaitaiStream')"]
    end

    KSY --> KSC
    KSC --> GEN
    RT -.->|"Interface Contract"| GEN
    GEN --> APP["Application Logic"]
    BIN[("Binary Data Source")] --> RT
```

1. **`.ksy` Format Description Files** - YAML-based declarations that describe the structure of binary data.
2. **Kaitai Struct Compiler (`ksc`)** - Translates `.ksy` files into source code in target languages.
3. **Runtime Libraries** - Language-specific support libraries that implement the `KaitaiStream` interface used by generated parsers.
4. **Generated Parsers** - The output source code that provides APIs to parse and access binary data.

Sources: [README.md:11-20](), [README.md:184-199](), [runtime/README.md:3-5]()

## .ksy Format Description Files

The `.ksy` file is the core concept in Kaitai Struct. It's a YAML-based declaration that describes binary data structure in a language-neutral way.

### Key Elements of a .ksy File

```mermaid
graph LR
    A["meta section"] --> KSY[".ksy file"]
    B["seq section"] --> KSY
    C["types section"] --> KSY
    D["instances section"] --> KSY
    E["enums section"] --> KSY
    
    A --> A1["id"]
    A --> A2["endian"]
    A --> A3["file-extension"]
    
    B --> B1["Field definitions"]
    
    C --> C1["User-defined types"]
    
    D --> D1["Calculated fields"]
    
    E --> E1["Enumeration values"]
```

A `.ksy` file typically contains these main sections:

1. **`meta`** - Contains metadata about the format (name, file extension, endianness).
2. **`seq`** - Describes a sequence of fields that appear in the binary data.
3. **`types`** - Defines user-defined types that can be reused.
4. **`instances`** - Defines calculated fields and relationships between parts of the data.
5. **`enums`** - Defines enumeration values for better readability.

Sources: [README.md:40-72]()

## Kaitai Struct Compiler (ksc)

The Kaitai Struct Compiler (`ksc`) is a tool that transforms `.ksy` format descriptions into usable source code in various programming languages.

### Supported Target Languages

The compiler currently supports generating code for:

- C# / C++ (STL)
- Java / JavaScript
- Lua / Nim / PHP
- Python / Ruby / Rust
- Go / Perl / Zig

Sources: [README.md:16-17](), [README.md:161-171](), [.gitmodules:1-54]()

## Runtime Libraries and the KaitaiStream Contract

Runtime libraries provide the supporting functionality needed by generated parsers. Every runtime must implement the `KaitaiStream` class (or its language-equivalent), which serves as the interface contract between the generated code and the underlying data source.

### The KaitaiStream Interface

The `KaitaiStream` interface defines a standard set of methods for navigating and reading binary data.

| Category | Key Methods |
| :--- | :--- |
| **Positioning** | `pos`, `size`, `seek(n)`, `eof?` |
| **Integers** | `read_u1`, `read_s2le`, `read_u4be`, `read_s8le`, etc. |
| **Floats** | `read_f4be`, `read_f4le`, `read_f8be`, `read_f8le` |
| **Bits** | `read_bits_int(n)`, `read_bits_array(n)`, `align_to_byte()` |
| **Bytes** | `read_bytes(n)`, `read_bytes_full`, `ensure_fixed_contents(expected)` |
| **Processing** | `process_xor`, `process_rotate_left`, `process_zlib` |

### Data Flow through Runtime

```mermaid
graph LR
    subgraph "KaitaiStream Implementation"
    STREAM["'KaitaiStream' Class"]
    POS["'pos' / 'seek(n)'"]
    READ["'read_u4le()' / 'read_bytes(n)'"]
    PROC["'process_zlib()'"]
    end

    DATA[("Raw Binary Data")] --> STREAM
    STREAM --> POS
    POS --> READ
    READ --> PROC
    PROC --> PARSER["Generated Parser Entity"]
```

Sources: [runtime/README.md:3-87]()

## Using Generated Parsers

After compiling a `.ksy` file, the generated parser is used in your application to parse binary data. The parser acts as a high-level wrapper around `KaitaiStream`.

### Workflow

1. **Create a format description**: Write a `.ksy` file.
2. **Compile**: Use `ksc` to generate code (e.g., `MyFormat.java`).
3. **Integrate**: Add the generated code and the language-specific runtime library (e.g., `kaitai-struct-runtime-java`) to your project.
4. **Instantiate**: Create a `KaitaiStream` from a file or byte array, then pass it to the parser's constructor.

### Example Usage (Python)
```python
# The generated class 'Gif' uses the Python runtime's KaitaiStream
from gif import Gif

# 'from_file' is a helper that creates the KaitaiStream internally
g = Gif.from_file("path/to/some.gif")
print(f"Width: {g.logical_screen.image_width}")
```

Sources: [README.md:92-153](), [README.md:202-214](), [runtime/README.md:3-5]()

## Format Library

Kaitai Struct includes a growing collection of existing format descriptions in the `formats` repository. These can be used directly or as reference when creating new format descriptions.

The format library includes descriptions for common file formats such as:
- Archive formats (ZIP, TAR)
- Image formats (PNG, GIF, JPEG)
- Audio formats (MP3, WAV)
- Document formats (PDF)

Sources: [README.md:32-36](), [.gitmodules:25-27]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [trigger-kaitai_struct_python_docker](trigger-kaitai_struct_python_docker)

</details>



This document details the organization and structure of the Kaitai Struct project repository and its components. It provides an overview of how the various parts of the project relate to each other within the umbrella repository structure.

## Overview

Kaitai Struct is organized as an **umbrella repository** that contains multiple submodules, each representing a specific component of the project. This modular approach allows for independent development and maintenance of each component while providing an easy way to check out the entire project at once.

```mermaid
graph TD
    A["kaitai_struct<br/>Umbrella Repository"] --> B["compiler<br/>kaitai_struct_compiler"]
    A --> C["runtime/*<br/>Runtime Libraries"]
    A --> D["formats<br/>Format Descriptions"]
    A --> E["tests<br/>Test Suite"]
    A --> F["visualizer<br/>Binary Visualizer"]
    A --> G["benchmarks<br/>Performance Tests"]
    A --> H["doc<br/>Documentation"]
    A --> I["trigger-kaitai_struct_python_docker<br/>CI Helper"]
    
    C --> C1["java"]
    C --> C2["python"]
    C --> C3["ruby"]
    C --> C4["javascript"]
    C --> C5["cpp_stl"]
    C --> C6["csharp"]
    C --> C7["php"]
    C --> C8["perl"]
    C --> C9["go"]
    C --> C10["lua"]
    C --> C11["nim"]
    C --> C12["rust"]
    C --> C13["zig"]
```

Sources: [README.md:5-9](), [.gitmodules:1-57]()

## Repository Organization

The main Kaitai Struct repository does not contain the actual code for most components but instead references other repositories through Git submodules. This allows the project to scale across dozens of target languages and hundreds of format specifications without creating a monolithic codebase.

### The Umbrella Concept
The umbrella repository serves as a "snapshot" of the ecosystem. It ensures that when a developer clones the project, they receive a compatible set of compiler, runtimes, and tests.

```mermaid
flowchart LR
    subgraph Umbrella [kaitai_struct Repo]
        M[".gitmodules"]
        T["trigger-kaitai_struct_python_docker"]
    end
    
    subgraph Submodules [Individual Component Repos]
        direction TB
        C["compiler/"]
        R["runtime/"]
        F["formats/"]
        TS["tests/"]
    end

    M -.->|"references"| C
    M -.->|"references"| R
    M -.->|"references"| F
    M -.->|"references"| TS
```

Sources: [README.md:5-9](), [.gitmodules:1-57]()

## Main Components

### 1. Compiler (`compiler/`)
The core component written in Scala that translates `.ksy` (Kaitai Struct YAML) files into source code for parsers in various programming languages. It is located in the `compiler` submodule.

Sources: [README.md:16-22](), [.gitmodules:13-15]()

### 2. Runtime Libraries (`runtime/`)
Runtime libraries provide the `KaitaiStream` implementation and support code for generated parsers. Each language has its own implementation to handle stream positioning, integer/float reading, and byte array processing.

| Runtime | Path | Repository |
|---------|------|------------|
| Java | `runtime/java` | `kaitai_struct_java_runtime` |
| Python | `runtime/python` | `kaitai_struct_python_runtime` |
| Ruby | `runtime/ruby` | `kaitai_struct_ruby_runtime` |
| JavaScript | `runtime/javascript` | `kaitai_struct_javascript_runtime` |
| C++/STL | `runtime/cpp_stl` | `kaitai_struct_cpp_stl_runtime` |
| C# | `runtime/csharp` | `kaitai_struct_csharp_runtime` |
| PHP | `runtime/php` | `kaitai_struct_php_runtime` |
| Perl | `runtime/perl` | `kaitai_struct_perl_runtime` |
| Go | `runtime/go` | `kaitai_struct_go_runtime` |
| Lua | `runtime/lua` | `kaitai_struct_lua_runtime` |
| Nim | `runtime/nim` | `kaitai_struct_nim_runtime` |
| Rust | `runtime/rust` | `kaitai_struct_rust_runtime` |
| Zig | `runtime/zig` | `kaitai_struct_zig_runtime` |

Sources: [.gitmodules:1-9](), [.gitmodules:16-24](), [.gitmodules:31-36](), [.gitmodules:43-57]()

### 3. Formats Library (`formats/`)
A community-driven collection of `.ksy` files describing hundreds of binary formats (archives, executables, filesystems, etc.).

Sources: [README.md:35-38](), [.gitmodules:25-27]()

### 4. Test Suite (`tests/`)
A comprehensive cross-language test suite. It includes `.ksy` files, sample binary data, and expected results used to verify that the compiler and all runtimes behave consistently.

Sources: [.gitmodules:10-12]()

### 5. Visualizer (`visualizer/`)
Tools for interactive binary debugging, including the console visualizer (`ksv`).

Sources: [README.md:46-49](), [.gitmodules:28-30]()

### 6. CI/CD Helpers
- **trigger-kaitai_struct_python_docker**: A script that triggers a GitLab CI pipeline to build a new Docker image whenever a fresh unstable `.deb` of the compiler is published. It uses the `KAITAI_STRUCT_PYTHON_DOCKER_TOKEN` to authenticate with the GitLab API.

Sources: [trigger-kaitai_struct_python_docker:1-12]()

## Contribution Workflow

### Forking Individual Repositories
Contributors should **not** fork the umbrella `kaitai_struct` repository for code changes. Instead, they must fork the specific component repository (e.g., `kaitai_struct_compiler` or `kaitai_struct_python_runtime`) and submit Pull Requests there.

```mermaid
graph TD
    User["Contributor"] --> Action{"Action"}
    Action -->|"Change Compiler Logic"| C["Fork kaitai_struct_compiler"]
    Action -->|"Fix Python Runtime"| R["Fork kaitai_struct_python_runtime"]
    Action -->|"Add New Format"| F["Fork kaitai_struct_formats"]
    Action -->|"Update Umbrella README"| U["Fork kaitai_struct"]
```

Sources: [README.md:5-9]()

### Data Flow and Integration
The following diagram illustrates how the submodules interact during the development and testing cycle.

```mermaid
graph TD
    subgraph Input
        KSY[".ksy file in formats/"]
    end

    subgraph Build
        KSC["compiler/ (ksc)"]
        RT["runtime/ (KaitaiStream)"]
    end

    subgraph Validation
        TEST["tests/ (Test Runners)"]
        VIZ["visualizer/ (ksv / Web IDE)"]
    end

    KSY --> KSC
    KSC -->|"generates code"| OUT["Generated Parser"]
    RT -->|"linked to"| OUT
    OUT --> TEST
    KSY --> VIZ
```

Sources: [README.md:16-22](), [README.md:40-56]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/run-zizmor.yml](.github/workflows/run-zizmor.yml)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline for Kaitai Struct. It covers the automated processes that build, test, package, and distribute the Kaitai Struct compiler and related components.

## Pipeline Overview

The Kaitai Struct project uses GitHub Actions as its primary CI/CD platform, replacing the legacy Travis CI infrastructure. The pipeline automatically builds the compiler for multiple targets (JVM and JavaScript), packages it in various formats (Debian `.deb`, universal `.zip`, and npm), and publishes these packages to appropriate repositories.

```mermaid
graph TD
    subgraph "GitHub Actions (main.yml)"
        direction TB
        KSC_JOB["job: ksc"]
        BUILD_COMP["step: build-compiler"]
        PUBLISH_ARTIFACTS["step: publish ksc to artifacts"]
        PUBLISH_APT["step: publish deb to repo"]
        BUILD_FORMATS["step: build-formats"]
        PUBLISH_CI_TARGETS["step: publish formats to ci_targets"]

        KSC_JOB --> BUILD_COMP
        BUILD_COMP --> PUBLISH_ARTIFACTS
        BUILD_COMP --> PUBLISH_APT
        BUILD_COMP --> BUILD_FORMATS
        BUILD_FORMATS --> PUBLISH_CI_TARGETS
    end

    subgraph "Code Entities"
        SBT["sbt (compile, fastOptJS, etc.)"]
        APT_ACTION["kaitai-io/repo-apt-handle"]
        FORMAT_SCRIPT["tests/build-formats"]
        PUBLISH_SCRIPT["tests/push_artifacts/publish"]
    end

    BUILD_COMP -.-> SBT
    PUBLISH_APT -.-> APT_ACTION
    BUILD_FORMATS -.-> FORMAT_SCRIPT
    PUBLISH_CI_TARGETS -.-> PUBLISH_SCRIPT
```

Sources: [.github/workflows/main.yml:16-93]()

## Travis CI Configuration

While GitHub Actions is the current primary CI, the project maintains historical context and legacy configurations within Travis CI. This infrastructure was historically responsible for the initial automation of compiler builds and publication.

For details, see [Travis CI Configuration](#2.1).

## GitHub Actions Workflow

The modern CI/CD pipeline is defined in `.github/workflows/main.yml`. This workflow manages the end-to-end lifecycle of the compiler and format validation.

### Main Workflow (`main.yml`)
The main workflow runs on every push to `master` and on all pull requests [.github/workflows/main.yml:3-7](). It leverages `sbt` to build the compiler for the JVM and JS targets, including specialized tasks like `buildNpmJsFile` and `compilerJVM/debian:packageBin` [.github/workflows/main.yml:37-44]().

### Security and Maintenance
- **Zizmor**: The project uses `run-zizmor.yml` to perform security analysis on the GitHub Actions workflows themselves [.github/workflows/run-zizmor.yml:1-19]().
- **Dependabot**: Automated dependency management for GitHub Actions is configured to check for updates weekly [.github/dependabot.yml:1-10]().

For details, see [GitHub Actions Workflow](#2.2).

## Build and Distribution Flow

The pipeline orchestrates several distinct distribution channels to ensure Kaitai Struct is available across different ecosystems.

| Target | Mechanism | Code Reference |
| :--- | :--- | :--- |
| **JVM (Generic)** | Universal `.zip` artifact | `compilerJVM/universal:packageBin` [.github/workflows/main.yml:44-44]() |
| **Debian/Ubuntu** | `.deb` via Apt repository | `kaitai-io/repo-apt-handle` [.github/workflows/main.yml:61-68]() |
| **JavaScript/Web** | npm package & JS file | `fastOptJS`, `buildNpmPackage` [.github/workflows/main.yml:40-42]() |
| **Regenerated Code** | Git push to `ci_targets` | `tests/push_artifacts/publish` [.github/workflows/main.yml:83-91]() |

```mermaid
flowchart LR
    subgraph "Build System"
        SBT_RUN["sbt build"]
    end

    subgraph "Distribution Targets"
        GH_ARTIFACTS["GitHub Artifacts"]
        AZURE_APT["Azure Storage (Apt Repo)"]
        CI_TARGETS_REPO["kaitai-io/ci_targets"]
    end

    SBT_RUN -- "upload-artifact" --> GH_ARTIFACTS
    SBT_RUN -- "repo-apt-handle" --> AZURE_APT
    SBT_RUN -- "git push (kaitai-bot)" --> CI_TARGETS_REPO
```

Sources: [.github/workflows/main.yml:48-93]()

## Format Validation and `ci_targets`

A critical part of the CI pipeline is ensuring that changes to the compiler do not break the generation of existing formats. The `build-formats` step [.github/workflows/main.yml:72-75]() executes the `tests/build-formats` script, which compiles all `.ksy` files in the `formats` submodule. 

On successful builds of the `master` branch, the resulting source code for all target languages is pushed to the `ci_targets` repository [.github/workflows/main.yml:77-93](). This allows for tracking "diffs" in compiler output over time and provides a central location for language-specific CI suites to pull generated code for testing.

Sources: [.github/workflows/main.yml:72-93]()

---

# Page: Travis CI Configuration

# Travis CI Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)

</details>



## Purpose and Scope

This document details the Travis CI configuration used in the Kaitai Struct project. It serves as a historical and technical reference for the legacy CI setup that was responsible for building and publishing the Kaitai Struct compiler. While the project has largely migrated to **GitHub Actions** for modern CI/CD needs (see [GitHub Actions Workflow](#2.2)), certain historical configurations and trigger logic originated here.

The Travis CI setup focuses on:
1.  Building the Scala-based compiler for JVM and JS targets.
2.  Packaging artifacts (Debian packages, ZIP files, NPM modules).
3.  Orchestrating downstream triggers to update the Web IDE and Docker images.

## Travis CI Role in the Build Pipeline

### CI Pipeline Overview

The following diagram illustrates how the CI system (historically Travis, now largely GitHub Actions) processes code changes into distributable artifacts.

```mermaid
graph TD
    subgraph "Source Space"
        Code["kaitai_struct/compiler source"]
    end

    subgraph "CI Entity Space (Travis/GHA)"
        SBT["sbt (Scala Build Tool)"]
        JVM_Task["compilerJVM/stage"]
        JS_Task["fastOptJS"]
        Deb_Task["compilerJVM/debian:packageBin"]
        NPM_Task["buildNpmPackage"]
    end

    subgraph "Distribution Space"
        APT["APT Repository (packages.kaitai.io)"]
        NPM_Registry["NPM Registry"]
        GitHub_Artifacts["GitHub Release/Artifacts"]
    end

    Code --> SBT
    SBT --> JVM_Task
    SBT --> JS_Task
    
    JVM_Task --> Deb_Task
    JS_Task --> NPM_Task
    
    Deb_Task --> APT
    NPM_Task --> NPM_Registry
    JVM_Task --> GitHub_Artifacts
```

Sources: [.github/workflows/main.yml:32-45](), [.github/workflows/main.yml:48-57]()

## Trigger System Integration

### Trigger System Workflow

A critical component of the CI configuration is the "trigger" mechanism. Once the compiler is built, the CI environment notifies external repositories to synchronize their versions.

```mermaid
sequenceDiagram
    participant CI as "CI (Travis/GHA)"
    participant KSC as "kaitai-struct-compiler"
    participant Trig as "trigger-kaitai_struct_python_docker"
    participant External as "GitLab / External CI"
    
    CI->>KSC: Compile & Package
    CI->>Trig: Execute Trigger Script
    Note over Trig: Check KAITAI_STRUCT_PYTHON_DOCKER_TOKEN
    Trig->>External: POST /api/v4/projects/.../trigger/pipeline
    External->>External: Rebuild Python Docker Image
```

Sources: [.github/workflows/main.yml:60-70](), `trigger-kaitai_struct_python_docker` script

## Python Docker Image Trigger

The `trigger-kaitai_struct_python_docker` submodule contains logic to ensure that the Kaitai Struct Python environment stays current. This is triggered after the JVM compiler is successfully published to the APT repository.

### Trigger Implementation Detail

The script logic follows these steps:
1.  **Authentication Check**: It verifies the existence of `KAITAI_STRUCT_PYTHON_DOCKER_TOKEN`.
2.  **API Call**: It uses `curl` to send a trigger signal to the GitLab API, which hosts the Python Docker build pipeline.
3.  **Synchronization**: This ensures that when a user pulls `kaitai-struct` from a Docker registry, they receive the compiler version just produced by the CI.

Sources: `trigger-kaitai_struct_python_docker:1-12]()

## Legacy Configuration and Migration

The historical Travis configuration (`.travis.yml`) defined the build matrix for various Scala and Java versions. In the current architecture, these responsibilities have shifted to `.github/workflows/main.yml`.

### Comparison of CI Tasks

| Task | Legacy (Travis) | Current (GitHub Actions) |
| :--- | :--- | :--- |
| **Compiler Build** | `sbt compile` | `sbt compile` [.github/workflows/main.yml:37-38]() |
| **JS Optimization** | `sbt fastOptJS` | `sbt fastOptJS` [.github/workflows/main.yml:40]() |
| **Debian Packaging** | `sbt debian:packageBin` | `sbt compilerJVM/debian:packageBin` [.github/workflows/main.yml:43]() |
| **Artifact Storage** | Travis Build S3 | `actions/upload-artifact` [.github/workflows/main.yml:49-57]() |
| **APT Publishing** | Custom Scripts | `kaitai-io/repo-apt-handle` [.github/workflows/main.yml:61-68]() |

Sources: [.github/workflows/main.yml:32-70]()

## Format Validation and `ci_targets`

A major part of the CI process involves the `tests` submodule. After the compiler is built, the CI runs `./build-formats` within the `tests` directory [.github/workflows/main.yml:72-75](). 

This script:
1.  Uses the newly built `ksc` to compile all `.ksy` files in the `formats` repository.
2.  The generated source code for all target languages is then pushed to the `ci_targets` repository via the `kaitai-bot` [.github/workflows/main.yml:77-92]().

This ensures that any change in the compiler is immediately reflected in the generated code across the entire ecosystem, allowing for regression testing in individual runtime repositories.

Sources: [.github/workflows/main.yml:72-92]()

---

# Page: GitHub Actions Workflow

# GitHub Actions Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/run-zizmor.yml](.github/workflows/run-zizmor.yml)

</details>



This document describes the GitHub Actions workflows used for continuous integration and delivery (CI/CD) in the Kaitai Struct project. These workflows automate the building, testing, and deployment of the Kaitai Struct Compiler (KSC) and related components across JVM and JavaScript targets.

## Workflow Overview

The primary CI workflow is defined in `.github/workflows/main.yml`. It handles the core build pipeline, artifact generation, and distribution. Additionally, the project utilizes `zizmor` for security analysis and `Dependabot` for dependency maintenance.

### Workflow Architecture

```mermaid
flowchart TD
    subgraph "CI Triggers"
        T1["Push to master"]
        T2["Pull Request"]
    end

    subgraph "main.yml (Job: ksc)"
        direction TB
        B1["setup-java (v5.2.0)"]
        B2["setup-sbt (v1.1.22)"]
        B3["build-compiler (SBT)"]
        B4["build-formats (tests/build-formats)"]
    end

    subgraph "Outputs & Distribution"
        D1["Artifacts: .deb, .zip, .js"]
        D2["Apt Repo (Azure Storage)"]
        D3["ci_targets (GitHub Repo)"]
    end

    T1 & T2 --> B1
    B1 --> B2 --> B3 --> B4
    B3 --> D1
    B3 -- "if master" --> D2
    B4 -- "if master" --> D3
```

Sources: [.github/workflows/main.yml:3-17](), [.github/workflows/main.yml:27-31]()

## The Main CI Workflow (main.yml)

The `main.yml` workflow is the central hub for the compiler's lifecycle. It is configured with concurrency groups to cancel in-progress runs of the same branch, optimizing resource usage [[.github/workflows/main.yml:9-12]]().

### Compiler Build Process

The `build-compiler` step utilizes the Scala Build Tool (SBT) to generate multiple targets. It initializes the environment via `setup_env.sh` and executes a chain of SBT tasks [[.github/workflows/main.yml:32-44]]().

| SBT Task | Description |
|----------|-------------|
| `compile` | Standard Scala compilation of the source code. |
| `compilerJVM/stage` | Prepares the JVM application for execution. |
| `fastOptJS` | Generates the optimized JavaScript version of the compiler. |
| `buildNpmJsFile` | Packages the JS output for Node.js/Web environments. |
| `buildNpmPackage` | Creates the final NPM distribution package. |
| `compilerJVM/debian:packageBin` | Generates the `.deb` installer for Debian-based Linux. |
| `compilerJVM/universal:packageBin` | Creates a universal `.zip` distribution. |

Sources: [.github/workflows/main.yml:37-44]()

### Artifact Distribution

The workflow distinguishes between general artifact storage and production distribution.

1.  **GitHub Artifacts**: All successful builds upload the JS compiler, NPM package, Debian package, and Universal ZIP to GitHub's internal storage for inspection [[.github/workflows/main.yml:48-56]]().
2.  **Apt Repository**: For pushes to the `master` branch, the `.deb` package is published to the `packageskaitai` Azure Storage account using the `kaitai-io/repo-apt-handle` action [[.github/workflows/main.yml:60-70]](). This requires `AZURE_STORAGE_SAS_TOKEN` and GPG signing keys [[.github/workflows/main.yml:63-68]]().
3.  **CI Targets**: The workflow runs `tests/build-formats` to regenerate parsers from `.ksy` files [[.github/workflows/main.yml:72-76]](). If on `master`, these regenerated outputs are pushed to the `ci_targets` repository using the `kaitai-bot` SSH key [[.github/workflows/main.yml:77-92]]().

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        SBT["SBT Tasks"]
        BF["tests/build-formats"]
        PA["tests/push_artifacts/publish"]
    end

    subgraph "System Targets"
        DEB["Debian Repo (Azure)"]
        CIT["kaitai-io/ci_targets"]
        JS["JS/NPM Artifacts"]
    end

    SBT -- "compilerJVM/debian:packageBin" --> DEB
    SBT -- "fastOptJS" --> JS
    BF -- "generates" --> OUT["compiled/"]
    OUT -- "handled by PA" --> CIT
```

Sources: [.github/workflows/main.yml:37-44](), [.github/workflows/main.yml:72-91]()

## Security and Maintenance

### Static Analysis with Zizmor
The project includes `run-zizmor.yml`, which performs static analysis on the GitHub Actions workflows themselves to identify security misconfigurations [[.github/workflows/run-zizmor.yml:1-19]](). It uses a shared workflow from the `kaitai-io/.github` repository and requires `security-events: write` permissions to upload results to the GitHub Security tab [[.github/workflows/run-zizmor.yml:14-16]]().

### Dependabot Configuration
Dependabot is configured in `.github/dependabot.yml` to monitor `github-actions` dependencies [[.github/dependabot.yml:1-5]](). It checks for updates weekly and maintains a 7-day cooldown between automated PRs to prevent noise [[.github/dependabot.yml:6-9]]().

## Environment and Secrets

The `ksc` job operates within the `unstable` environment [[.github/workflows/main.yml:18]](). Access to sensitive deployment targets is controlled via the following secrets:

| Secret Name | Usage |
|-------------|-------|
| `AZURE_STORAGE_SAS_TOKEN` | Authentication for the Apt repository storage. |
| `GPG_PRIV_KEY` / `GPG_PASSPHRASE` | Used by `repo-apt-handle` to sign Debian packages. |
| `BOT_SSH_KEY` | SSH private key for `kaitai-bot` to push to `ci_targets`. |

Sources: [.github/workflows/main.yml:63-79]()

---

# Page: Deployment and Distribution

# Deployment and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)

</details>



This page documents how the Kaitai Struct compiler (`ksc`) and related tools are packaged and distributed to end users. It covers the various package formats, distribution channels, and the automated processes that deliver new versions of Kaitai Struct to users and dependent systems.

For details on the specific publishing mechanics, see [Package Publishing](#3.1). For details on containerized distribution, see [Docker Image Building](#3.2).

## Package Formats and Distribution Channels

Kaitai Struct compiler is distributed in several formats to accommodate different platforms and use cases. The primary build tool used is `sbt`, which handles the cross-compilation for JVM and JS targets.

### JavaScript (npm) Package

The JavaScript version of the compiler is generated using Scala.js. It is packaged to allow web applications (like the Web IDE) and Node.js tools to integrate the compiler directly.

```mermaid
flowchart TD
    subgraph "sbt_tasks [sbt]"
        A["fastOptJS"]
        B["buildNpmJsFile"]
        C["buildNpmPackage"]
    end
    
    A --> C
    B --> C
    C --> D["compiler/js/npm"]
    D --> E["npm Registry"]
```

Sources: [.github/workflows/main.yml:40-42]()

### Debian Package

A Debian package (`.deb`) is built for Linux users. The CI pipeline uses a specialized action to sign and upload this package to a custom APT repository.

```mermaid
flowchart TD
    subgraph "sbt_debian [sbt]"
        A["compilerJVM/debian:packageBin"]
    end
    
    A --> B["kaitai-struct-compiler_*_all.deb"]
    B --> C["kaitai-io/repo-apt-handle"]
    C --> D["Azure Storage (packageskaitai)"]
```

Sources: [.github/workflows/main.yml:43](), [.github/workflows/main.yml:61-68]()

### Universal Package

A platform-independent ZIP archive is created for users on platforms without native package managers or for those who prefer manual installation.

```mermaid
flowchart TD
    subgraph "sbt_universal [sbt]"
        A["compilerJVM/universal:packageBin"]
    end
    
    A --> B["kaitai-struct-compiler-*.zip"]
    B --> C["GitHub Actions Artifacts"]
```

Sources: [.github/workflows/main.yml:44](), [.github/workflows/main.yml:56]()

## Artifact Summary

When the CI/CD pipeline runs on the `master` branch, it creates and distributes the following artifacts:

| Artifact | Build Command | Distribution Channel | CI Path |
|----------|---------------|----------------------|------|
| **JS Compiler** | `fastOptJS` | GitHub Artifacts | `compiler/js/target/scala-*/kaitai-struct-compiler-fastopt.js` |
| **npm Package** | `buildNpmPackage` | npm Registry | `compiler/js/npm` |
| **Debian Package** | `compilerJVM/debian:packageBin` | APT Repository | `compiler/jvm/target/kaitai-struct-compiler_*_all.deb` |
| **Universal ZIP** | `compilerJVM/universal:packageBin` | GitHub Artifacts | `compiler/jvm/target/universal/kaitai-struct-compiler-*.zip` |

Sources: [.github/workflows/main.yml:37-44](), [.github/workflows/main.yml:49-57]()

## Automated Integration Triggers

Kaitai Struct's deployment process includes "downstream" triggers to ensure the ecosystem stays in sync.

### Web IDE and JS Targets
The `fastOptJS` and `buildNpmJsFile` tasks produce the core logic used by the Kaitai Struct Web IDE. When new versions are pushed, the JS artifacts are updated to ensure the IDE has the latest language features and bug fixes. For details, see [Package Publishing](#3.1).

### Python Docker Image
The repository manages a submodule or helper mechanism (historically `trigger-kaitai_struct_python_docker`) to initiate rebuilds of Docker environments. This ensures that the Python-based tools and runtimes are available in a pre-configured container with the latest compiler version. For details, see [Docker Image Building](#3.2).

## Deployment Pipeline Overview

The high-level flow from code push to distributed package is managed by GitHub Actions.

```mermaid
flowchart TD
    push["git push origin master"] --> CI["GitHub Actions (main.yml)"]
    
    subgraph "Build Phase"
        CI --> compile["sbt compile"]
        compile --> JVM["JVM Artifacts"]
        compile --> JS["JS Artifacts"]
    end
    
    subgraph "Distribution Phase"
        JVM --> DEB["APT Repo (Azure)"]
        JVM --> ZIP["GitHub Artifacts"]
        JS --> NPM["npm Registry"]
    end
    
    subgraph "Downstream"
        DEB --> Docker["Python Docker Image"]
        NPM --> IDE["Web IDE"]
    end
```

Sources: [.github/workflows/main.yml:4-7](), [.github/workflows/main.yml:37-44](), [.github/workflows/main.yml:61-68]()

## Security and Signing
To ensure the integrity of distributed packages, the deployment process utilizes several secrets:
*   `AZURE_STORAGE_SAS_TOKEN`: Used to upload `.deb` packages to the APT host.
*   `GPG_PRIV_KEY` & `GPG_PASSPHRASE`: Used by `repo-apt-handle` to sign the Debian repository metadata.

Sources: [.github/workflows/main.yml:63-68]()

---

# Page: Package Publishing

# Package Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)

</details>



This page documents the package publishing process for the Kaitai Struct compiler (KSC). It explains how the compiler is built in various formats and published to different distribution channels including npm and APT repositories.

## Overview

The Kaitai Struct compiler is packaged and distributed in multiple formats to support various platforms and use cases. The process is automated through the `CI` workflow in GitHub Actions, which handles the compilation of both JVM and JavaScript targets.

```mermaid
flowchart TD
    subgraph "Build Phase (sbt)"
        A["Scala Source"] --> B["compilerJVM/stage"]
        A --> C["fastOptJS"]
        B --> D["Debian Package (.deb)"]
        B --> E["Universal Zip (.zip)"]
        C --> F["buildNpmPackage"]
    end

    subgraph "Distribution Phase"
        D --> G["Apt Repository (Azure)"]
        F --> H["npm Registry"]
        E --> I["GitHub Artifacts"]
    end

    style A stroke-dasharray: 5 5
```

Sources: [.github/workflows/main.yml:17-45]()

## Build Process Implementation

The build process is orchestrated by `sbt` within the `ksc` job of the main CI workflow. It utilizes a specific environment and Java distribution to ensure consistency.

### Compilation Targets

The workflow executes several `sbt` tasks to generate the necessary artifacts:

| Task | Output Description |
| :--- | :--- |
| `compilerJVM/stage` | Prepares the JVM executable environment. |
| `fastOptJS` | Compiles Scala code to optimized JavaScript. |
| `buildNpmJsFile` | Generates the core JS file for the npm package. |
| `buildNpmPackage` | Structures the JS files into a deployable npm directory format. |
| `compilerJVM/debian:packageBin` | Generates a `.deb` installer for Debian/Ubuntu. |
| `compilerJVM/universal:packageBin` | Generates a platform-independent `.zip` distribution. |

Sources: [.github/workflows/main.yml:37-44]()

### Environment Setup
The build runs on `ubuntu-latest` using the `temurin` distribution of Java 25. Before running `sbt`, the environment is initialized via `setup_env.sh` in the compiler directory.

Sources: [.github/workflows/main.yml:19-35]()

## Distribution Channels

### Debian (APT) Repository
The compiler is published to a private APT repository hosted on Azure Storage. This is handled by the `kaitai-io/repo-apt-handle` action.

**Data Flow for APT Publishing:**
```mermaid
flowchart LR
    deb["compiler/jvm/target/*.deb"] -- "Upload" --> action["kaitai-io/repo-apt-handle"]
    
    subgraph "Secrets & Auth"
        SAS["AZURE_STORAGE_SAS_TOKEN"]
        GPG["GPG_PRIV_KEY / GPG_PASSPHRASE"]
    end
    
    action -- "Sign with GPG" --> signed["Signed Metadata"]
    action -- "Store" --> Azure["Azure Storage: packageskaitai/unstable"]
    
    SAS -.-> action
    GPG -.-> action
```

The publication only occurs on pushes to the `master` branch. The action requires three critical secrets:
1. `AZURE_STORAGE_SAS_TOKEN`: For write access to the `packageskaitai` storage account.
2. `GPG_PRIV_KEY`: To sign the Debian package metadata.
3. `GPG_PASSPHRASE`: To unlock the private key for signing.

Sources: [.github/workflows/main.yml:60-69]()

### JavaScript & npm
The JavaScript target is prepared via `fastOptJS` and `buildNpmPackage`. The resulting artifacts are located in `compiler/js/npm`.

**Key Entities in JS Build:**
```mermaid
flowchart TD
    subgraph "Code Entity Space"
        SBT["sbt"]
        FJS["fastOptJS"]
        BNP["buildNpmPackage"]
        OUT["compiler/js/npm"]
    end

    SBT -- "invokes" --> FJS
    FJS -- "produces" --> JS["kaitai-struct-compiler-fastopt.js"]
    BNP -- "wraps" --> JS
    BNP -- "outputs to" --> OUT
```

Sources: [.github/workflows/main.yml:40-42](), [.github/workflows/main.yml:53-54]()

### GitHub Artifacts
As part of every CI run (including Pull Requests), the workflow uploads the compiled artifacts to GitHub's internal storage using `actions/upload-artifact`. This includes:
* The optimized JS compiler: `compiler/js/target/scala-*/kaitai-struct-compiler-fastopt.js`
* The npm package directory: `compiler/js/npm`
* The Debian package: `compiler/jvm/target/kaitai-struct-compiler_*_all.deb`
* The Universal zip: `compiler/jvm/target/universal/kaitai-struct-compiler-*.zip`

Sources: [.github/workflows/main.yml:48-56]()

## Downstream Integrations

Once the compiler is built, the workflow triggers the regeneration of format parsers. This ensures that the `ci_targets` repository is always in sync with the latest compiler logic.

1. **Format Building**: The `tests/build-formats` script is executed to run the new compiler against all `.ksy` files in the `tests` directory.
2. **Artifact Push**: The `tests/push_artifacts/publish` script pushes the resulting `compiled` code to the `kaitai-io/ci_targets` repository. This process uses a `BOT_SSH_KEY` for authentication.

Sources: [.github/workflows/main.yml:72-91]()

## Summary of Required Secrets

| Secret Name | Purpose | Used In |
| :--- | :--- | :--- |
| `AZURE_STORAGE_SAS_TOKEN` | Authentication for Azure Storage (APT hosting) | `repo-apt-handle` action |
| `GPG_PRIV_KEY` | Private key for signing Debian repository metadata | `repo-apt-handle` action |
| `GPG_PASSPHRASE` | Passphrase for the GPG private key | `repo-apt-handle` action |
| `BOT_SSH_KEY` | SSH key for pushing to `ci_targets` | `publish` script |

Sources: [.github/workflows/main.yml:63-79]()

---

# Page: Docker Image Building

# Docker Image Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [trigger-kaitai_struct_python_docker](trigger-kaitai_struct_python_docker)

</details>



This document details how Docker images containing Kaitai Struct are built and maintained as part of the project's deployment infrastructure. For information about other distribution methods, see [Package Publishing](#3.1).

## Purpose and Scope

Kaitai Struct provides Docker images to simplify the use of the compiler and runtime tools in containerized environments. This page explains the automated processes that build and update these Docker images whenever new versions of the compiler are released, with a focus on the Python Docker image.

## Docker Image Overview

Kaitai Struct maintains Docker images that package the compiler and runtime environments together, allowing users to compile `.ksy` files and parse binary data without installing the tools directly on their system.

### Python Docker Image

The main Docker image documented here is built and hosted on GitLab. It includes:
- The Kaitai Struct compiler (installed from a Debian package) [trigger-kaitai_struct_python_docker:4-6]()
- Python runtime library
- Necessary dependencies for compiling and running parsers

This containerized environment enables users to compile `.ksy` format descriptions to Python parsers and execute them within a single container.

### Build Trigger Architecture

The build process relies on a fresh unstable `.deb` package being published to the repository [trigger-kaitai_struct_python_docker:4-6](). Once the compiler is built and the package is available, a trigger script initiates the external build.

```mermaid
graph TD
    subgraph "GitHub Actions [main.yml]"
        A["ksc-job"] --> B["sbt compilerJVM/debian:packageBin"]
        B --> C["publish deb to repo"]
    end

    subgraph "External GitLab CI"
        D["GitLab Pipeline [ID: 10444125]"] --> E["Python Docker Image"]
    end

    C -.-> |"Requirement"| D
    F["trigger-kaitai_struct_python_docker"] --> |"curl -F token=..."| D
```

Title: Docker Image Build Trigger Architecture

Sources: [.github/workflows/main.yml:37-44](), [.github/workflows/main.yml:60-70](), [trigger-kaitai_struct_python_docker:1-11]()

## Automated Build Process

The Docker image building process is fully automated. This ensures that Docker images are updated with the latest compiler version whenever a new release is made.

### Trigger Mechanism

When a new version of the Kaitai Struct compiler is built and published as a Debian package via the `compilerJVM/debian:packageBin` task [.github/workflows/main.yml:43-43](), the CI/CD pipeline facilitates the trigger to the GitLab-hosted Docker project.

```mermaid
sequenceDiagram
    participant CI as "GitHub Actions (main.yml)"
    participant Script as "trigger-kaitai_struct_python_docker"
    participant GitLabAPI as "GitLab API (v4)"
    participant DockerCI as "GitLab CI Pipeline"
    
    CI->>CI: sbt compilerJVM/debian:packageBin
    CI->>CI: publish deb to unstable repo
    CI->>Script: Run trigger script
    Script->>GitLabAPI: POST /projects/10444125/trigger/pipeline
    GitLabAPI->>DockerCI: Start build with fresh .deb
    DockerCI->>DockerCI: Build & Push Image
```

Title: Docker Image Build Sequence

Sources: [.github/workflows/main.yml:43-43](), [.github/workflows/main.yml:60-70](), [trigger-kaitai_struct_python_docker:1-11]()

### Python Docker Image Trigger

The specific trigger mechanism for the Python Docker image is implemented in the shell script `trigger-kaitai_struct_python_docker`. This script:

1. Checks for the environment variable `KAITAI_STRUCT_PYTHON_DOCKER_TOKEN` [trigger-kaitai_struct_python_docker:9-9]().
2. Uses `curl` to send a multipart form request to the GitLab API [trigger-kaitai_struct_python_docker:10-10]().
3. Targets project ID `10444125` on the `master` branch [trigger-kaitai_struct_python_docker:10-10]().
4. Appends `|| true` to ensure that a failure in the trigger does not necessarily halt the main pipeline [trigger-kaitai_struct_python_docker:10-10]().

## Docker Image Components

The Python Docker image is designed to consume the latest "unstable" compiler build [trigger-kaitai_struct_python_docker:4-6]().

```mermaid
graph TD
    subgraph "Docker Image Entity"
        PDI["kaitai_struct_python_docker"]
        KSC["ksc (.deb package)"]
        PYR["python-runtime"]
    end

    KSC --- PDI
    PYR --- PDI

    PDI --> |"uses"| DEB["compilerJVM/debian:packageBin output"]
```

Title: Python Docker Image Components and Source Entities

Sources: [.github/workflows/main.yml:43-43](), [trigger-kaitai_struct_python_docker:3-6]()

## Maintenance

The Docker image is automatically updated through the trigger mechanism. This ensures that:

1. The image always contains the latest compiler version built by the `ksc` job in GitHub Actions [.github/workflows/main.yml:17-45]().
2. The image reflects changes in the `unstable` Debian repository container [.github/workflows/main.yml:65-65]().

For the most current information about available Docker images and their usage, users should refer to the official Kaitai Struct documentation and the GitLab repository `kaitai_struct_python_docker` referenced in the trigger script [trigger-kaitai_struct_python_docker:3-3]().

Sources: [.github/workflows/main.yml:17-70](), [trigger-kaitai_struct_python_docker:1-12]()

---

# Page: Integration with Dependent Systems

# Integration with Dependent Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [trigger-kaitai_struct_python_docker](trigger-kaitai_struct_python_docker)

</details>



This page documents how Kaitai Struct integrates with its dependent systems, specifically how updates to the core Kaitai Struct components automatically trigger rebuilds of dependent projects. For information about the CI/CD pipeline itself, see [CI/CD Pipeline](#2).

## Overview

The Kaitai Struct ecosystem includes several interdependent systems that need to be updated whenever the core compiler changes. To maintain synchronization, Kaitai Struct employs an automated trigger system that notifies dependent projects when new compiler versions are available, initiating their rebuild processes.

```mermaid
graph TD
    subgraph "Kaitai Struct Core"
        [ksc_main]:::code --> [buildNpmJsFile]:::code
        [ksc_main]:::code --> [packageBin_deb]:::code
    end

    subgraph "Artifacts"
        [buildNpmJsFile]:::code --> [npm_Package]
        [packageBin_deb]:::code --> [Debian_Package]
    end

    subgraph "Dependent Systems"
        [npm_Package] -.-> [WebIDE_Integration]
        [Debian_Package] -.-> [Python_Docker_Trigger]
    end

    [WebIDE_Integration] --> [ide_kaitai_io]
    [Python_Docker_Trigger] --> [Python_Docker_Image]

    classDef code font-family:monospace
```

**Diagram: Kaitai Struct Dependent Systems Integration**

Sources: [.github/workflows/main.yml:37-44](), [.github/workflows/main.yml:48-56](), [trigger-kaitai_struct_python_docker:3-6]()

## Trigger System Architecture

The trigger system consists of specialized scripts and workflow steps that are called by the CI pipeline after successful builds and deployments. These mechanisms use API calls to initiate builds in the dependent systems.

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| Main CI Workflow | Orchestrates the build and artifact publication | [.github/workflows/main.yml:1-93]() |
| Python Docker Trigger | Script to initiate GitLab CI for Python Docker images | [trigger-kaitai_struct_python_docker:1-12]() |
| JS/npm Build Path | Prepares the compiler for Web IDE consumption | [.github/workflows/main.yml:40-42]() |

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions (.github/workflows/main.yml)"
    participant SBT as "sbt (compiler build)"
    participant APT as "kaitai-io/repo-apt-handle"
    participant PY_DOCKER as "trigger-kaitai_struct_python_docker"
    participant GL as "GitLab API"

    GHA->>SBT: run [fastOptJS], [buildNpmJsFile], [packageBin]
    SBT-->>GHA: compiler artifacts (.js, .deb, .zip)
    GHA->>APT: publish .deb to [packageskaitai] storage
    GHA->>PY_DOCKER: execute trigger script
    PY_DOCKER->>GL: curl -F [token] to [projects/10444125/trigger]
```

**Diagram: Trigger System Workflow**

Sources: [.github/workflows/main.yml:37-44](), [.github/workflows/main.yml:60-68](), [trigger-kaitai_struct_python_docker:8-11]()

## Web IDE Integration

The Web IDE integration ensures that the online development environment at `ide.kaitai.io` always uses the latest compiler version. This is achieved by compiling the Scala source code into JavaScript.

For details, see [Web IDE Integration](#4.1).

### Build Process
The integration relies on the Scala.js target of the compiler. The CI pipeline executes specific `sbt` tasks to generate these artifacts:
* `fastOptJS`: Compiles the Scala code to a optimized JavaScript file [[.github/workflows/main.yml:40-40]()].
* `buildNpmJsFile`: Generates the primary JavaScript entry point for the compiler [[.github/workflows/main.yml:41-41]()].
* `buildNpmPackage`: Packages the resulting JS and metadata for distribution [[.github/workflows/main.yml:42-42]()].

Sources: [.github/workflows/main.yml:37-44](), [.github/workflows/main.yml:53-54]()

## Python Docker Image Integration

The Python Docker Image integration ensures that Docker containers using Kaitai Struct for Python include the latest unstable compiler build.

For details, see [Python Docker Image Trigger](#4.2).

### Trigger Process
1. **Debian Publication**: The CI workflow publishes the latest `.deb` package to the unstable repository using the `kaitai-io/repo-apt-handle` action [[.github/workflows/main.yml:60-68]()].
2. **Trigger Execution**: The `trigger-kaitai_struct_python_docker` script is invoked [[trigger-kaitai_struct_python_docker:1-12]()].
3. **GitLab Notification**: The script uses a `curl` command to send a POST request to the GitLab API for project `10444125`, passing a secure `KAITAI_STRUCT_PYTHON_DOCKER_TOKEN` [[trigger-kaitai_struct_python_docker:9-11]()].
4. **Image Rebuild**: The GitLab CI pipeline pulls the fresh `.deb` from the APT repository and rebuilds the image [[trigger-kaitai_struct_python_docker:3-6]()].

Sources: [.github/workflows/main.yml:60-68](), [trigger-kaitai_struct_python_docker:1-12]()

## Environment Variables and Secrets

The following table lists the environment variables and secrets used by the trigger system:

| Name | Type | Purpose | Used In |
|------|------|---------|---------|
| `KAITAI_STRUCT_PYTHON_DOCKER_TOKEN` | Secret | Authentication for GitLab API trigger | [trigger-kaitai_struct_python_docker:9-10]() |
| `AZURE_STORAGE_SAS_TOKEN` | Secret | Permission to upload .deb to apt repository | [.github/workflows/main.yml:63-63]() |
| `GPG_PRIV_KEY` / `GPG_PASSPHRASE` | Secret | Signing the Debian packages | [.github/workflows/main.yml:67-68]() |

Sources: [.github/workflows/main.yml:63-68](), [trigger-kaitai_struct_python_docker:9-10]()

---

# Page: Web IDE Integration

# Web IDE Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)

</details>



This document details how the Kaitai Struct Web IDE (ide.kaitai.io) is automatically updated when a new compiler version is released. It covers the JavaScript build path and the CI/CD pipeline that feeds the compiled artifacts into the web-based environment.

## Purpose

The Kaitai Struct Web IDE provides a browser-based interface for creating, editing, and testing `.ksy` specifications. To function entirely in the browser, it requires a version of the Kaitai Struct Compiler (KSC) compiled to JavaScript. The integration ensures that every commit to the compiler's master branch results in an updated version of the IDE at [ide.kaitai.io/devel](https://ide.kaitai.io/devel).

## JavaScript Build Path

The compiler is written in Scala. To support the Web IDE, it is cross-compiled to JavaScript using Scala.js. This process is managed by `sbt` (Scala Build Tool) within the CI environment.

### Key Build Tasks

The build process involves several specific tasks defined in the Scala build configuration:

*   **`fastOptJS`**: Generates optimized JavaScript code from the Scala source.
*   **`buildNpmJsFile`**: Packages the compiled JavaScript into a single file suitable for use in Node.js or browser environments.
*   **`buildNpmPackage`**: Prepares the full npm package structure, including the `package.json` and necessary metadata.

Sources: [.github/workflows/main.yml:37-42]()

### Artifact Generation

The following diagram illustrates the transformation from Scala source code to the JavaScript artifacts consumed by the Web IDE:

```mermaid
flowchart TD
    subgraph "SBT Build Process (compiler/)"
        A["Scala Source Code"] -->|"sbt compile"| B["JVM Bytecode"]
        A -->|"sbt fastOptJS"| C["kaitai-struct-compiler-fastopt.js"]
        C -->|"sbt buildNpmJsFile"| D["npm/kaitai-struct-compiler.js"]
        D -->|"sbt buildNpmPackage"| E["compiler/js/npm/package.json"]
    end

    subgraph "CI Artifacts"
        F["JS Compiler Artifact"]
        G["NPM Package Artifact"]
    end

    C --> F
    E --> G
```

Sources: [.github/workflows/main.yml:37-44](), [.github/workflows/main.yml:49-54]()

## CI/CD Integration Workflow

The integration is driven by the GitHub Actions `main.yml` workflow. When a push occurs on the `master` branch, the compiler is built and the resulting JavaScript artifacts are staged for the Web IDE.

### Data Flow and Entity Mapping

The following diagram maps the logical integration steps to specific code entities and file paths:

```mermaid
flowchart LR
    subgraph "kaitai-io/kaitai_struct"
        direction TB
        WF[".github/workflows/main.yml"]
        SBT["sbt buildNpmPackage"]
        JS_OUT["compiler/js/target/scala-*/kaitai-struct-compiler-fastopt.js"]
        NPM_OUT["compiler/js/npm"]
    end

    subgraph "GitHub Actions Environment"
        direction TB
        UPLOAD["actions/upload-artifact"]
    end

    subgraph "Web IDE Environment"
        direction TB
        IDE["ide.kaitai.io"]
    end

    WF -->|"triggers"| SBT
    SBT -->|"produces"| JS_OUT
    SBT -->|"produces"| NPM_OUT
    JS_OUT -->|"input to"| UPLOAD
    NPM_OUT -->|"input to"| UPLOAD
    UPLOAD -->|"publishes as"| ARTIFACT["kaitai-struct-compiler"]
    ARTIFACT -.->|"consumed by"| IDE
```

Sources: [.github/workflows/main.yml:37-44](), [.github/workflows/main.yml:48-54]()

## Implementation Details

### Compiler Environment Setup
Before building, the environment is initialized using a setup script which configures necessary paths and variables for the Scala/SBT environment.
*   **File**: `compiler/setup_env.sh`
*   **Invocation**: `cd compiler && . ./setup_env.sh` [[.github/workflows/main.yml:34-35]()]

### Artifact Upload
Once the JS build tasks complete, the CI workflow uploads the artifacts. This makes the latest compiler build available to the Web IDE's deployment scripts.

| Artifact Path | Description |
|---|---|
| `compiler/js/target/scala-*/kaitai-struct-compiler-fastopt.js` | The raw compiled Scala.js output. |
| `compiler/js/npm` | The directory containing the prepared npm package, including `package.json`. |

Sources: [.github/workflows/main.yml:51-54]()

### Versioning
The version of the compiler used by the Web IDE is tracked via the `package.json` generated during the `buildNpmPackage` step. This file resides in `compiler/js/npm/package.json`.

## Summary of Integration Steps

1.  **Trigger**: A developer pushes code to `kaitai_struct` master.
2.  **Compilation**: GitHub Actions runs `sbt fastOptJS buildNpmJsFile buildNpmPackage`. [[.github/workflows/main.yml:40-42]()]
3.  **Artifact Storage**: The JS files and npm metadata are uploaded as a GitHub Action artifact named `kaitai-struct-compiler`. [[.github/workflows/main.yml:49-51]()]
4.  **IDE Update**: The Web IDE deployment process (managed in the `kaitai_struct_webide` repository) fetches these artifacts to update the "devel" version of the IDE.

Sources: [.github/workflows/main.yml:1-54]()

---

# Page: Python Docker Image Trigger

# Python Docker Image Trigger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trigger-kaitai_struct_python_docker](trigger-kaitai_struct_python_docker)

</details>



## Purpose and Scope

The `trigger-kaitai_struct_python_docker` submodule provides a specialized shell script designed to maintain synchronization between the Kaitai Struct compiler releases and the downstream Python Docker image. This process ensures that the Dockerized environment for Python developers always contains the most recent "unstable" build of the compiler.

Sources: [trigger-kaitai_struct_python_docker:1-12]()

## Trigger Mechanism

The integration is implemented as a shell script that interfaces with the GitLab CI/CD API. The trigger is intended to be executed immediately after a new `.deb` package for the compiler has been successfully published to the unstable repository.

The script relies on the `KAITAI_STRUCT_PYTHON_DOCKER_TOKEN` environment variable to authenticate the request against the GitLab project responsible for the Docker image.

```mermaid
sequenceDiagram
    participant CI as "Main CI Pipeline"
    participant Script as "trigger-kaitai_struct_python_docker"
    participant GitLab as "GitLab API (v4)"
    participant DockerRepo as "kaitai_struct_python_docker Repo"

    Note over CI: Compiler .deb published
    CI->>Script: sh -ef trigger-kaitai_struct_python_docker
    activate Script
    Script->>Script: Check $KAITAI_STRUCT_PYTHON_DOCKER_TOKEN
    Script->>GitLab: POST /projects/10444125/trigger/pipeline
    deactivate Script
    GitLab->>DockerRepo: Start Pipeline (ref: master)
    Note over DockerRepo: Pulls latest .deb & rebuilds image
```

Title: "Natural Language to Code Entity: CI Trigger Flow"

Sources: [trigger-kaitai_struct_python_docker:3-6](), [trigger-kaitai_struct_python_docker:9-11]()

## Implementation Details

The script is a minimalist POSIX-compliant shell script located at the root of the submodule. It utilizes `curl` to perform the API handshake.

### Key Logic and Constants

The script targets a specific project ID on GitLab: `10444125`, which corresponds to the `kaitai_struct_python_docker` project.

| Entity | Value / Implementation | Reference |
| :--- | :--- | :--- |
| **Project ID** | `10444125` | [trigger-kaitai_struct_python_docker:10]() |
| **Git Ref** | `master` | [trigger-kaitai_struct_python_docker:10]() |
| **API Endpoint** | `https://gitlab.com/api/v4/projects/10444125/trigger/pipeline` | [trigger-kaitai_struct_python_docker:10]() |
| **Auth Variable** | `KAITAI_STRUCT_PYTHON_DOCKER_TOKEN` | [trigger-kaitai_struct_python_docker:9]() |

### Control Flow

The script is configured with `-ef` flags. The `-e` ensures the script exits on errors, while `-f` disables globbing. However, the specific call to `curl` is appended with `|| true` to ensure that a failure in the downstream trigger does not halt the upstream compiler release pipeline.

```mermaid
graph TD
    Start["Start trigger-kaitai_struct_python_docker"] --> CheckEnv{"[ -n '$KAITAI_STRUCT_PYTHON_DOCKER_TOKEN' ]"}
    CheckEnv -- "False" --> Exit["Exit (No action)"]
    CheckEnv -- "True" --> CurlCall["curl -F token=... -F ref=master ..."]
    CurlCall --> Finalize["|| true (Suppress Exit Code)"]
    Finalize --> Exit
```

Title: "Code Entity Space: trigger-kaitai_struct_python_docker Logic"

Sources: [trigger-kaitai_struct_python_docker:1](), [trigger-kaitai_struct_python_docker:9-11]()

## Dependency Chain

The build for the Python Docker image is explicitly dependent on the availability of a fresh unstable `.deb` package. The Dockerfile in the target repository is configured to pull the latest version from the Kaitai Struct APT repository. Therefore, the sequence of operations is strictly:

1.  **Compiler Build**: The `ksc` is compiled into a JVM artifact.
2.  **Debian Packaging**: The artifact is wrapped into a `.deb` package.
3.  **Apt Publication**: The package is uploaded to the unstable repository.
4.  **Trigger Execution**: The `trigger-kaitai_struct_python_docker` script is invoked to notify GitLab that a rebuild is required.

Sources: [trigger-kaitai_struct_python_docker:3-6]()

## Security and Authentication

Authentication is handled via a GitLab Pipeline Trigger Token. 

1.  **Token Privacy**: The token is never hardcoded in the repository. It must be provided by the CI environment (e.g., GitHub Actions Secrets).
2.  **Conditional Execution**: The script performs a null-check on the token variable before attempting the `curl` command, preventing malformed requests or noise in logs when run in environments without the secret.

Sources: [trigger-kaitai_struct_python_docker:9-11]()

---

# Page: Runtime Libraries

# Runtime Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [runtime/README.md](runtime/README.md)

</details>



The Kaitai Struct runtime libraries are small, language-specific support modules required to run the code generated by the `kaitai-struct-compiler` (`ksc`). While the compiler generates the logic for parsing specific binary formats, it delegates low-level stream operations—such as reading integers, handling endianness, and performing bit-level manipulation—to the `KaitaiStream` class provided by the runtime [README.md:16-22]().

## The KaitaiStream Contract

Every runtime library must implement a standard interface known as the `KaitaiStream` contract. This ensures that the generated code remains consistent and readable across all supported target languages [README.md:52-54](). The contract specifies a set of mandatory methods for stream positioning, numeric parsing, and data processing [runtime/README.md:3-6]().

### Core Interface Components

| Category | Key Methods | Description |
| --- | --- | --- |
| **Stream Positioning** | `pos`, `seek(n)`, `size`, `eof?` | Manages the current pointer and boundaries within the binary data [runtime/README.md:9-12](). |
| **Integers** | `read_u1`, `read_s4be`, `read_u8le` | Reads signed/unsigned integers of 1, 2, 4, or 8 bytes in Big or Little Endian [runtime/README.md:14-46](). |
| **Floats** | `read_f4be`, `read_f8le` | Reads IEEE 754 single and double precision floating point numbers [runtime/README.md:48-58](). |
| **Bit Manipulation** | `read_bits_int(n)`, `align_to_byte` | Handles unaligned bit-level reading from the stream [runtime/README.md:60-64](). |
| **Byte Arrays** | `read_bytes(n)`, `ensure_fixed_contents` | Reads raw bytes or validates "magic" signatures [runtime/README.md:66-71](). |
| **Processing** | `process_xor`, `process_zlib` | Handles on-the-fly transformations like XOR decryption or Zlib decompression [runtime/README.md:76-82](). |

### System Mapping: API to Implementation
The following diagram illustrates how the abstract `KaitaiStream` contract defined in the runtime documentation maps to specific language submodules within the repository.

**KaitaiStream Contract Implementation Map**
```mermaid
graph TD
    subgraph "Natural Language Space (Contract)"
        Contract["KaitaiStream Interface Specification"]
    end

    subgraph "Code Entity Space (Submodules)"
        Contract -->|Implemented by| Java["runtime/java"]
        Contract -->|Implemented by| Python["runtime/python"]
        Contract -->|Implemented by| CPP["runtime/cpp_stl"]
        Contract -->|Implemented by| JS["runtime/javascript"]
        Contract -->|Implemented by| CS["runtime/csharp"]
    end

    subgraph "Standard Methods"
        Java -.-> read_u1["read_u1()"]
        Python -.-> read_s2be["read_s2be()"]
        CPP -.-> read_bits_int["read_bits_int(n)"]
    end
```
Sources: [.gitmodules:1-24](), [runtime/README.md:1-87]()

## Implementation Groups

The runtime libraries are distributed across several submodules, categorized primarily by the type of language they target.

### JVM and Compiled Language Runtimes
These runtimes target statically-typed or compiled languages where performance and memory safety are often paramount. They provide robust implementations for languages like Java, C++, C#, Go, Rust, Nim, and Zig. Each implementation must bridge the `KaitaiStream` interface with the language's native I/O primitives (e.g., `java.nio.ByteBuffer` or `std::istream`).

For details, see [JVM and Compiled Language Runtimes](#5.1).

### Scripting and Dynamic Language Runtimes
These runtimes target dynamic languages such as Python, Ruby, JavaScript, PHP, Perl, and Lua. They often focus on ease of distribution via package managers (like `pip`, `npm`, or `gem`) and handle the dynamic nature of these languages while maintaining the strict performance requirements of binary parsing.

For details, see [Scripting and Dynamic Language Runtimes](#5.2).

## Runtime Distribution Architecture
The following diagram shows how the `kaitai_struct` umbrella repository manages the various runtime implementations as independent units of code.

**Submodule Distribution Hierarchy**
```mermaid
graph BT
    subgraph "Individual Repositories"
        R_JAVA["kaitai_struct_java_runtime"]
        R_PY["kaitai_struct_python_runtime"]
        R_CPP["kaitai_struct_cpp_stl_runtime"]
        R_JS["kaitai_struct_javascript_runtime"]
    end

    subgraph "Umbrella Repository (kaitai_struct)"
        S_JAVA["runtime/java"]
        S_PY["runtime/python"]
        S_CPP["runtime/cpp_stl"]
        S_JS["runtime/javascript"]
    end

    R_JAVA --- S_JAVA
    R_PY --- S_PY
    R_CPP --- S_CPP
    R_JS --- S_JS

    style S_JAVA stroke-dasharray: 5 5
    style S_PY stroke-dasharray: 5 5
    style S_CPP stroke-dasharray: 5 5
    style S_JS stroke-dasharray: 5 5
```
Sources: [README.md:5-9](), [.gitmodules:1-57]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)

</details>



The Kaitai Struct test suite is a multi-stage validation system designed to ensure the correctness of the compiler across all supported target languages. It operates by compiling a standardized set of `.ksy` format specifications into source code for every target language, which is then executed against a set of input data files and validated by language-specific test runners.

## Overview and Structure

The testing infrastructure is primarily contained within the `tests` submodule ([.gitmodules:11-13]()). This submodule acts as the central hub for format specifications, sample data, and the orchestration scripts required to verify compiler output.

The core components of the test suite include:
*   **Format Specifications**: A collection of `.ksy` files that exercise various features of the Kaitai Struct language.
*   **Sample Data**: Binary files used as input for the generated parsers.
*   **Target Code**: The source code generated by the compiler for languages such as Java, Python, C++, JavaScript, etc.
*   **Test Runners**: Language-specific scripts that instantiate the generated parsers, feed them sample data, and assert that the resulting object tree matches expected values.

### Data Flow Diagram

The following diagram illustrates how a `.ksy` file moves through the CI pipeline to become a validated artifact in the `ci_targets` repository.

**Compiler Validation and Artifact Flow**
```mermaid
graph TD
    subgraph "Kaitai Struct Umbrella Repo"
        KSC["Compiler (ksc)"]
        TESTS["tests submodule"]
        BF["build-formats script"]
    end

    subgraph "CI Pipeline (GitHub Actions)"
        MAIN["main.yml"]
        MAIN -->|runs| KSC_BUILD["sbt compile"]
        KSC_BUILD -->|produces| BIN["ksc binary"]
        BIN -->|invoked by| BF
    end

    subgraph "Output Generation"
        KSY["spec/*.ksy"]
        BF -->|compiles| KSY
        KSY -->|results in| COMPILED["tests/compiled/"]
    end

    subgraph "External Storage"
        BOT["kaitai-bot"]
        CIT["ci_targets repo"]
        COMPILED -->|push_artifacts/publish| BOT
        BOT -->|commits to| CIT
    end

    style KSC stroke-width:2px
    style BIN stroke-width:2px
    style CIT stroke-width:2px
```
Sources: [.github/workflows/main.yml:72-91](), [.gitmodules:11-13]()

## The build-formats Script

The `build-formats` script is the primary entry point for regenerating test artifacts. It is executed during the CI process after the compiler has been successfully built [.github/workflows/main.yml:72-75]().

### Functionality
1.  **Environment Setup**: It ensures the local environment has access to the newly built `ksc` binary.
2.  **Batch Compilation**: It iterates through the collection of `.ksy` files located in the `tests` directory.
3.  **Multi-Target Generation**: For each `.ksy` file, it invokes the compiler once for every supported target language (e.g., `--target python`, `--target java`, `--target cpp_stl`).
4.  **Output Organization**: The generated source files are placed into a structured directory tree under `tests/compiled/`, organized by language.

Sources: [.github/workflows/main.yml:72-75]()

## Artifact Distribution via ci_targets

Once `build-formats` completes, the `tests/compiled/` directory contains the latest source code produced by the current version of the compiler. To facilitate testing across different environments and CI runners, these artifacts are pushed to a dedicated repository: `kaitai-io/ci_targets`.

### The Kaitai-Bot Workflow
The publication process is handled by a set of scripts within the `tests/push_artifacts/` directory [.github/workflows/main.yml:81-91]().

1.  **Identity Configuration**: The `git_config_kaitai_bot` script configures the local Git environment with the credentials for `kaitai-bot` using a provided SSH key (`BOT_SSH_KEY`) [.github/workflows/main.yml:79-82]().
2.  **Publishing**: The `publish` script is invoked with parameters specifying the destination organization (`-o kaitai-io`) and repository (`-r ci_targets`) [.github/workflows/main.yml:83-85]().
3.  **Synchronization**: The script synchronizes the `compiled` directory to the target repository, excluding internal Git and CI metadata [.github/workflows/main.yml:88-91]().
4.  **Traceability**: Every commit to `ci_targets` includes a message referencing the original SHA of the `kaitai_struct` umbrella repository that triggered the update [.github/workflows/main.yml:86]().

### Code Entity Association

**CI to Script Mapping**
```mermaid
graph LR
    subgraph "GitHub Actions (main.yml)"
        STEP_BF["step: build-formats"]
        STEP_PUB["step: publish formats to ci_targets"]
    end

    subgraph "Shell Scripts (tests/)"
        SCRIPT_BF["./build-formats"]
        SCRIPT_CONF["./push_artifacts/git_config_kaitai_bot"]
        SCRIPT_PUB["./push_artifacts/publish"]
    end

    STEP_BF --> SCRIPT_BF
    STEP_PUB --> SCRIPT_CONF
    STEP_PUB --> SCRIPT_PUB

    subgraph "Variables"
        SSH["BOT_SSH_KEY"]
        REF["GITHUB_REF"]
        SHA["GITHUB_SHA"]
    end

    SCRIPT_CONF -.-> SSH
    SCRIPT_PUB -.-> REF
    SCRIPT_PUB -.-> SHA
```
Sources: [.github/workflows/main.yml:72-93]()

## Integration with Target Language Tests

The `ci_targets` repository serves as the "source of truth" for the individual runtime test suites. Each runtime repository (e.g., `runtime_python`, `runtime_java`) contains its own CI configuration that:
1.  Clones the `ci_targets` repository.
2.  Locates the compiled source code for its specific language.
3.  Runs its native test runner (e.g., `pytest` for Python, `JUnit` for Java) against the generated code and the shared sample data.

This decoupled architecture allows the compiler to be updated and verified independently of the specific complexities of each target language's environment, while ensuring that any regression in compiler output is immediately caught by the language-specific test suites.

Sources: [.github/workflows/main.yml:77-93]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [runtime/README.md](runtime/README.md)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Kaitai Struct project. It serves as a technical reference for onboarding engineers to understand the relationships between the declarative language, the compiler, and the multi-language runtime ecosystem.

## Core Concepts

### .ksy
The declarative YAML-based language used to describe binary data structures [README.md:12-14](). A `.ksy` file contains the schema for a format, which is then processed by the compiler to generate source code [README.md:16-22]().

### ksc (Kaitai Struct Compiler)
The core component responsible for translating `.ksy` specifications into executable parser code in various target languages [README.md:17-18](). It is implemented in Scala and supports multiple output targets including JVM and JavaScript [compiler/.gitmodules:13-15](), [.github/workflows/main.yml:37-44]().

### KaitaiStream
The abstract interface contract that every runtime library must implement [runtime/README.md:1-5](). It defines the primitive operations for reading data, such as seeking, reading integers (signed/unsigned, big/little endian), and handling bitstreams [runtime/README.md:7-65]().

### Umbrella Repository
The `kaitai_struct` repository functions as an "umbrella" that aggregates all project components (compiler, runtimes, tests, formats) as Git submodules [.gitmodules:1-57](). Contributors are advised to fork individual component repositories rather than the umbrella [README.md:5-9]().

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **fastOptJS** | An sbt task used to produce an optimized JavaScript version of the compiler. | [.github/workflows/main.yml:40]() |
| **build-formats** | A script in the `tests` submodule that invokes the compiler to regenerate parser code for all supported formats. | [.github/workflows/main.yml:72-76]() |
| **ci_targets** | A dedicated repository used to store the output of the compiler during CI runs for regression tracking. | [.github/workflows/main.yml:77-91]() |
| **Kaitai Bot** | An automated entity (`kaitai-bot`) used to push regenerated artifacts to the `ci_targets` repository. | [.github/workflows/main.yml:82]() |
| **Processors** | Runtime methods that handle data transformations like `process_zlib` or `process_xor`. | [runtime/README.md:76-83]() |

---

## System Architecture Diagrams

### From Specification to Executable Code
The following diagram illustrates the flow from a natural language concept (the format description) into the code entities managed by the compiler.

```mermaid
graph TD
    subgraph "Natural Language & Spec Space"
        A["Format Description (.ksy)"]
    end

    subgraph "Code Entity Space (Compiler)"
        B["ksc (Kaitai Struct Compiler)"]
        C["compilerJVM/stage"]
        D["fastOptJS"]
    end

    subgraph "Output Artifacts"
        E["Generated Parser (Java/Python/etc.)"]
        F["JS Compiler (kaitai-struct-compiler-fastopt.js)"]
    end

    A -->|"Input to"| B
    B -->|"SBT Task"| C
    B -->|"SBT Task"| D
    C -->|"Produces"| E
    D -->|"Produces"| F
```
**Sources:** [README.md:16-22](), [.github/workflows/main.yml:37-44](), [.github/workflows/main.yml:53]()

### Runtime Interface Contract
This diagram maps the logical requirements of a binary parser to the specific method signatures required in the `KaitaiStream` implementation.

```mermaid
graph LR
    subgraph "Logical Requirement"
        R1["Navigate Stream"]
        R2["Read Numbers"]
        R3["Handle Bits"]
        R4["Transform Data"]
    end

    subgraph "Code Entity: KaitaiStream"
        M1["seek(n) / pos()"]
        M2["read_u4le() / read_s8be()"]
        M3["read_bits_int(n)"]
        M4["process_xor(data, key)"]
    end

    R1 -.-> M1
    R2 -.-> M2
    R3 -.-> M3
    R4 -.-> M4
```
**Sources:** [runtime/README.md:7-12](), [runtime/README.md:38-46](), [runtime/README.md:63](), [runtime/README.md:78]()

---

## Directory & Submodule Reference

| Path | Purpose | Source |
| :--- | :--- | :--- |
| `compiler/` | The Scala source for `ksc`. | [.gitmodules:13-15]() |
| `formats/` | Community-contributed `.ksy` format library. | [.gitmodules:25-27]() |
| `runtime/` | Subdirectories for language-specific `KaitaiStream` implementations (e.g., `runtime/cpp_stl`, `runtime/python`). | [.gitmodules:1-9, 16-24, 31-36, 43-57]() |
| `tests/` | Integration tests and the `build-formats` regression suite. | [.gitmodules:10-12]() |
| `visualizer/` | The `ksv` tool for inspecting binary data. | [.gitmodules:28-30]() |
| `benchmarks/` | Performance measurement suite across languages. | [.gitmodules:37-39]() |

**Sources:** [.gitmodules:1-57](), [README.md:35-38](), [README.md:47-49]()
<!-- source: DeepWiki mcp.deepwiki.com · repo google/draco · page 7 Developer Information · fetched 2026-11-12 -->

# Developer Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .clang-format
- .cmake-format.py
- CONTRIBUTING.md
- SECURITY.md

</details>



This page provides essential information for developers who want to contribute to the Draco 3D compression library. It covers development workflow, contribution guidelines, security models, and the internal documentation systems.

## Development Workflow

The following diagram illustrates the typical development workflow for contributing to Draco, from forking to merging.

```mermaid
flowchart LR
    subgraph "Setup"
        [Fork] --> [Clone]
        [Clone] --> [Remote]
    end
    
    subgraph "Development"
        [Branch] --> [Code]
        [Code] --> [Test]
    end
    
    subgraph "Contribution"
        [Push] --> [PR]
        [PR] --> [Review]
        [PR] --> [CI]
        [PR] --> [CLA]
        [Review] --> [Merge]
        [CI] --> [Merge]
        [CLA] --> [Merge]
    end
    
    [Remote] --> [Branch]
    [Test] --> [Push]
```

Sources: [CONTRIBUTING.md:1-27]()

## Security Model

Draco maintains a distinction between hardened components safe for untrusted input and components intended for trusted environments.

*   **Hardened (Safe for Untrusted Data):** The `draco::Decoder` class [SECURITY.md:8-9]() and the `draco_decoder` binary [SECURITY.md:8-9]() are designed to be robust against malicious or malformed input data [SECURITY.md:9-11]().
*   **Non-Hardened (Trusted Input Only):** All other components, including `draco::Encoder`, `draco_encoder`, and `draco_transcoder`, are not hardened and should only be used on trusted data to avoid memory corruption or crashes [SECURITY.md:13-17]().

Vulnerabilities should be reported via [https://g.co/vulnz](https://g.co/vulnz) [SECURITY.md:21-21]().

Sources: [SECURITY.md:1-29]()

## Contributing Guidelines

For detailed requirements, see [Contributing Guidelines](#7.1).

### Contributor License Agreement (CLA)
Before code can be merged, contributors must sign the Google Individual Contributor License Agreement [CONTRIBUTING.md:4-6](). Corporate contributions require the Software Grant and Corporate Contributor License Agreement [CONTRIBUTING.md:25-27]().

### Code Review and Style
All submissions, including those from project members, require a GitHub Pull Request review [CONTRIBUTING.md:18-20](). Draco follows the **Google C++ Style Guide** [CONTRIBUTING.md:21-22](). 

Formatting is enforced/assisted via:
*   `.clang-format`: Based on Google style with right-aligned pointers [ .clang-format:1-5]().
*   `.cmake-format.py`: Configures structure for custom CMake functions like `draco_add_library` and `draco_add_executable` [.cmake-format.py:22-53]().

Sources: [CONTRIBUTING.md:1-27](), [.clang-format:1-5](), [.cmake-format.py:1-138]()

## Continuous Integration

Draco utilizes an extensive CI system to verify builds across platforms and configurations. For details, see [Continuous Integration](#7.2).

The build system is driven by CMake, and the CI matrix tests various combinations of:
*   **Compilers:** MSVC, Clang, GCC.
*   **Platforms:** Windows, macOS, Ubuntu, and Emscripten for WebAssembly.
*   **Build Types:** Static vs. Shared libraries (`BUILD_SHARED_LIBS`).

The `.cmake-format.py` file defines the structure for specialized CI-related CMake commands, such as `draco_add_emscripten_executable` [.cmake-format.py:4-21]().

Sources: [.cmake-format.py:4-67]()

## Documentation System

Draco's documentation system manages both general project info and the technical bitstream specification. For details, see [Documentation System](#7.3).

The system uses a Jekyll-based static site generator. The specification authoring process involves specific formatting rules for syntax tables to ensure consistency across the bitstream documentation.

### Code-to-System Mapping: Documentation and Build Tools

The following diagram maps high-level developer tasks to the specific code entities and files that manage them.

```mermaid
flowchart TD
    subgraph "Build System Configuration"
        ["CMakeLists.txt"]
        ["draco_add_library"]
        ["draco_add_executable"]
        ["draco_option"]
    end

    subgraph "Coding Standards"
        [".clang-format"]
        [".cmake-format.py"]
    end

    subgraph "Contribution Logic"
        ["CONTRIBUTING.md"]
        ["SECURITY.md"]
    end

    ["Developer"] --> |"Defines Build Rules"| ["draco_add_library"]
    ["Developer"] --> |"Formats Code"| [".clang-format"]
    ["Developer"] --> |"Checks Policy"| ["CONTRIBUTING.md"]
    
    ["draco_add_library"] -.-> |"Validated by"| [".cmake-format.py"]
    ["draco_option"] -.-> |"Parsed by"| [".cmake-format.py"]
```

Sources: [.cmake-format.py:22-75](), [.clang-format:1-5](), [CONTRIBUTING.md:1-27]()

### Component Hardening Map

This diagram associates system components with their security status as defined in the project security model.

```mermaid
flowchart TD
    subgraph "Untrusted Input (Safe)"
        ["draco::Decoder"]
        ["draco_decoder (binary)"]
    end

    subgraph "Trusted Input Only (Unsafe)"
        ["draco::Encoder"]
        ["draco_encoder (binary)"]
        ["draco_transcoder (binary)"]
    end

    ["Input Data"] --> |"Safe Path"| ["draco::Decoder"]
    ["Input Data"] --> |"Unsafe Path"| ["draco::Encoder"]
```

Sources: [SECURITY.md:8-17]()

---


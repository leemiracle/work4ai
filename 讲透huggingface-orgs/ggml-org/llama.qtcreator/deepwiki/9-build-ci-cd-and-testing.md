<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.qtcreator · page 9 Build, CI/CD, and Testing · fetched 2026-11-18 -->

# Build, CI/CD, and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_cmake.yml](.github/workflows/build_cmake.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/llamatools_test.cpp](tests/llamatools_test.cpp)
- [tools/askuser_tool.h](tools/askuser_tool.h)
- [tools/editfile_tool.h](tools/editfile_tool.h)
- [tools/listdir_tool.h](tools/listdir_tool.h)
- [translations/CMakeLists.txt](translations/CMakeLists.txt)
- [translations/llamacpp_en.ts](translations/llamacpp_en.ts)

</details>



This section provides a high-level overview of the infrastructure supporting the `llama.qtcreator` plugin. It covers the CMake-based build system, the automated GitHub Actions pipeline for multi-platform distribution, and the test suite used to verify LLM-driven file operations.

## Build System Overview

The plugin uses **CMake** (minimum version 3.20) as its primary build system [CMakeLists.txt:1](). It is designed to be built against the Qt Creator plugin API and requires **C++20** [CMakeLists.txt:8-9](). 

The build is structured around a main plugin target, `LlamaCpp`, and two internal static libraries:
*   `md4c`: A C-based Markdown parser used for rendering LLM responses [CMakeLists.txt:32-38]().
*   `LlamaSpinner`: A specialized Qt static plugin providing the animated loading indicator [CMakeLists.txt:40-46]().

The system integrates with `Qt6` (Widgets, Sql, Test, Linguist) and `QtCreator` (Core, TextEditor, ProjectExplorer) components [CMakeLists.txt:12-13]().

### Build Configuration Logic
The following diagram illustrates the relationship between the CMake targets and the external dependencies:

**Build Target Hierarchy**
```mermaid
graph TD
    subgraph ["External Dependencies"]
        Qt6["Qt6::Widgets/Sql/Test"]
        QTC["QtCreator::Core/TextEditor/ProjectExplorer"]
        KSYN["QtCreator::KSyntaxHighlighting"]
    end

    subgraph ["Internal Static Libs"]
        MD4C["md4c (3rdparty/md4c)"]
        SPIN["LlamaSpinner (llamaspinner.cpp)"]
    end

    subgraph ["Main Plugin"]
        PLUGIN["LlamaCpp Plugin (llamaplugin.cpp)"]
    end

    PLUGIN --> MD4C
    PLUGIN --> SPIN
    PLUGIN --> Qt6
    PLUGIN --> QTC
    PLUGIN --> KSYN
    
    TEST["llamatools_test"] -.-> PLUGIN
    TEST --> Qt6
```
Sources: [CMakeLists.txt:1-61](), [tests/CMakeLists.txt:1-14]()

For details on configuration flags and library linking, see [CMake Build System](#9.1).

---

## CI/CD Pipeline

The project utilizes **GitHub Actions** to automate the build and packaging process across different operating systems and architectures. The workflow is triggered on every push [ .github/workflows/build_cmake.yml:3]().

### Matrix Strategy
The pipeline uses a build matrix to generate binaries for:
*   **Windows**: x64 and arm64 (using MSVC 2022) [ .github/workflows/build_cmake.yml:22-35]().
*   **Linux**: x64 and arm64 (using GCC on Ubuntu) [ .github/workflows/build_cmake.yml:37-47]().
*   **macOS**: Universal binaries (using Clang) [ .github/workflows/build_cmake.yml:49-53]().

The CI environment pins specific versions of tools to ensure reproducibility, including **Qt 6.10.2** and **Qt Creator 19.0.0** [ .github/workflows/build_cmake.yml:7-8]().

For details on the packaging logic and artifact generation, see [CI/CD Pipeline](#9.2).

---

## Testing Infrastructure

Testing is centered around verifying the reliability of the **LLM Tool System**, specifically the filesystem operations that the AI can perform. Tests are enabled by passing `-DWITH_TESTS=ON` to CMake [CMakeLists.txt:18-19]().

### LlamaToolsTest
The primary test suite, `LlamaToolsTest`, focuses on the `EditFileTool` and associated utility functions [tests/llamatools_test.cpp:40-58](). It uses `QTemporaryDir` to create a sandboxed environment for file manipulations, ensuring that tests do not affect the host system [tests/llamatools_test.cpp:62-71]().

**Tool Testing Flow**
```mermaid
sequenceDiagram
    participant T as "LlamaToolsTest"
    participant E as "EditFileTool"
    participant D as "Core::DocumentManager"
    participant F as "Filesystem"

    T->>T: "initTestCase()" (Creates QTemporaryDir)
    T->>D: "setProjectsDirectory(tempPath)"
    T->>E: "run(operation: 'replace', line: 2, ...)"
    E->>F: "Read/Write File"
    F-->>E: "Success"
    E-->>T: "Done callback (output, ok)"
    T->>T: "QCOMPARE(fileContent, expected)"
```
Sources: [tests/llamatools_test.cpp:62-109](), [tools/editfile_tool.h:6-15]()

### Test Coverage
The suite includes tests for:
*   **File Modification**: Creating, replacing, inserting, and deleting text within files [tests/llamatools_test.cpp:79-140]().
*   **Diff Generation**: Verifying that `diffForEditFile` produces valid unified diff headers and hunks for LLM feedback [tests/llamatools_test.cpp:153-202]().
*   **Mocking**: The tests use `Core::DocumentManager` stubs to redirect IDE file operations to the temporary test directory [tests/llamatools_test.cpp:70]().

For details on running the test suite and adding new test cases, see [Testing Infrastructure](#9.3).

---

## Internationalization (i18n)

The build system integrates the **Qt Linguist** workflow. Translation source files (`.ts`) are managed in the `translations/` directory and compiled into `.qm` files during the build [translations/CMakeLists.txt:1-8]().

*   **Supported Locales**: Includes `zh_CN`, `ja`, `de`, `fr`, `ru`, and others [translations/CMakeLists.txt:1]().
*   **English Source**: A manual `llamacpp_en.ts` is maintained for fixing spelling errors in default strings [translations/llamacpp_en.ts:1-14]().

Sources: [translations/CMakeLists.txt:1-9](), [translations/llamacpp_en.ts:1-14]()

---


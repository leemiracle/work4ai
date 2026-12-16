<!-- source: DeepWiki mcp.deepwiki.com · repo andreasfertig/cppinsights · page 7 Developer Guide · fetched 2026-11-17 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ClangCompat.h](ClangCompat.h)
- [Readme.md](Readme.md)
- [Readme_Windows.md](Readme_Windows.md)
- [TODO.md](TODO.md)
- [artwork/logo.png](artwork/logo.png)
- [codecov.yml](codecov.yml)
- [docs/CMakeLists.txt](docs/CMakeLists.txt)
- [docs/Doxyfile.in](docs/Doxyfile.in)
- [docs/DoxygenLayout.xml](docs/DoxygenLayout.xml)
- [docs/Readme.md](docs/Readme.md)
- [docs/footer.html](docs/footer.html)
- [docs/header.html](docs/header.html)
- [docs/style.css](docs/style.css)
- [scripts/github-run-make-tidy.sh](scripts/github-run-make-tidy.sh)
- [scripts/llvm-coverage.py](scripts/llvm-coverage.py)
- [scripts/prepare-release.py](scripts/prepare-release.py)
- [tests/Readme.md](tests/Readme.md)
- [tests/runTest.py](tests/runTest.py)
- [version.h.in](version.h.in)

</details>



This guide provides instructions and best practices for developers who want to contribute to C++ Insights. It covers the build process, architecture, testing framework, and contribution workflow to help you get started with development and make meaningful contributions to the project.

## Project Overview

C++ Insights is a Clang-based tool that performs source-to-source transformation to reveal how the compiler "sees" your C++ code. It makes implicit behavior explicit, showing features like template instantiations, lambda conversions, and auto type deduction in an educational and insightful way.

```mermaid
flowchart TB
    subgraph "C++ Insights System"
        Input["C++ Source Code"] --> Transform["Transformation Engine"]
        Transform --> Output["Transformed C++ Code"]
        
        subgraph "Core Components"
            CodeGen["CodeGenerator"]
            CfrontGen["CfrontCodeGenerator"]
            OutputHelper["OutputFormatHelper"]
            Helpers["InsightsHelpers"]
        end
        
        Transform --> CodeGen
        Transform --> CfrontGen
        CodeGen --> OutputHelper
        CfrontGen --> OutputHelper
        CodeGen --> Helpers
        CfrontGen --> Helpers
    end
```

Sources: [CodeGenerator.cpp](), [CfrontCodeGenerator.cpp](), [OutputFormatHelper.cpp](), [InsightsHelpers.cpp]()

## Building C++ Insights

### Prerequisites

- C++ compiler with C++17 support (GCC ≥ 7.3, Clang ≥ 6.0, or MSVC ≥ 19.25)
- CMake ≥ 3.20
- LLVM/Clang libraries (≥ 19.0)
- Ninja build system (recommended)

### Building Outside of LLVM (Recommended for Contributors)

This is the most common setup for contributors:

```bash
git clone https://github.com/andreasfertig/cppinsights.git
mkdir build && cd build
cmake -G "Ninja" ../cppinsights
ninja
```

### Building Inside LLVM

For specialized cases, you can build inside the LLVM source tree:

```bash
git clone https://github.com/llvm/llvm-project.git
git clone https://github.com/andreasfertig/cppinsights.git
mkdir build && cd build
cmake -G Ninja -D=CMAKE_BUILD_TYPE=Release -DLLVM_EXTERNAL_PROJECTS=cppinsights \
      -DLLVM_EXTERNAL_CPPINSIGHTS_SOURCE_DIR=<PATH/TO/cppinsights> ../llvm-project/llvm
ninja
```

### CMake Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `INSIGHTS_STRIP` | Strip the binary after build | ON |
| `INSIGHTS_STATIC` | Use static linking | OFF |
| `INSIGHTS_COVERAGE` | Enable code coverage | OFF |
| `INSIGHTS_USE_LIBCPP` | Use libc++ for tests | OFF |
| `DEBUG` | Enable debug mode | OFF |
| `INSIGHTS_TIDY` | Run clang-tidy during build | OFF |
| `INSIGHTS_IWYU` | Run include-what-you-use | OFF |

Example:
```bash
cmake -DINSIGHTS_STATIC=ON -DDEBUG=ON ../cppinsights
```

Sources: [CMakeLists.txt:15-27](), [CMakeLists.txt:29-31]()

## Project Architecture

### Core Components and Flow

```mermaid
classDiagram
    class CodeGenerator {
        +OutputFormatHelper& mOutputFormatHelper
        +InsertArg(const Decl* stmt)
        +InsertArg(const Stmt* stmt)
        +InsertTemplateArgs(const T& t)
    }
    
    class CfrontCodeGenerator {
        +InsertArg(const CXXThisExpr*)
        +InsertArg(const CXXDeleteExpr*)
        +InsertCXXMethodDecl()
        +FormatCast()
        +VtableData()
    }
    
    class OutputFormatHelper {
        +Append(const char*)
        +AppendNewLine()
        +Indent()
        +Unindent()
        +GetString()
    }
    
    class InsightsHelpers {
        +MakeName(...)
        +DPrint(...)
        +GetQualifiedName(...)
    }
    
    class FeatureHandlers {
        +TemplateHandler
        +StructuredBindingsHandler
        +CoroutinesCodeGenerator
        +LambdaCodeGenerator
    }
    
    CodeGenerator <|-- CfrontCodeGenerator
    CodeGenerator --> OutputFormatHelper : uses
    CodeGenerator --> InsightsHelpers : uses
    CodeGenerator --> FeatureHandlers : manages
    CfrontCodeGenerator --> OutputFormatHelper : uses
    CfrontCodeGenerator --> InsightsHelpers : uses
```

The architecture of C++ Insights consists of the following key components:

1. **CodeGenerator** - The base class that traverses the Clang AST and transforms it into readable C++ code. This class handles most standard C++ constructs.

2. **CfrontCodeGenerator** - A specialized generator that produces C-like code with explicit vtable handling, useful for educational purposes.

3. **OutputFormatHelper** - Manages the formatting of the generated code with indentation, spacing, and structure.

4. **InsightsHelpers** - Provides utility functions for name mangling, type handling, and AST manipulation.

5. **Feature Handlers** - Specialized classes that handle specific C++ language features:
   - TemplateHandler - Processes template instantiations
   - StructuredBindingsHandler - Converts structured bindings to explicit variables
   - CoroutinesCodeGenerator - Transforms coroutines into state machines
   - LambdaCodeGenerator - Converts lambdas into function objects

Sources: [CodeGenerator.cpp](), [CfrontCodeGenerator.cpp](), [CoroutinesCodeGenerator.cpp](), [InsightsHelpers.cpp](), [OutputFormatHelper.cpp]()

### Transformation Pipeline

```mermaid
flowchart LR
    A["C++ Source Code"] -->|"Clang Parser"| B["Clang AST"]
    B -->|"AST Traversal"| C["CodeGenerator"]
    C -->|"Process Templates"| D["TemplateHandler"]
    C -->|"Process Lambdas"| E["LambdaCodeGenerator"]
    C -->|"Process Structured Bindings"| F["StructuredBindingsHandler"]
    C -->|"Process Coroutines"| G["CoroutinesCodeGenerator"]
    C -->|"Process Other Nodes"| H["Standard Transforms"]
    D & E & F & G & H -->|"Format"| I["OutputFormatHelper"]
    I -->|"Generate"| J["Transformed C++ Code"]
```

The transformation pipeline consists of these steps:

1. Input C++ code is parsed by Clang to generate an Abstract Syntax Tree (AST)
2. The `CodeGenerator` traverses the AST nodes
3. For each node, the appropriate handler is invoked based on the node type
4. The handler transforms the node into explicit code showing compiler behavior
5. `OutputFormatHelper` formats the output with proper indentation and spacing
6. The final transformed code is generated and returned to the user

Sources: [Insights.cpp](), [CodeGenerator.cpp](), [OutputFormatHelper.cpp]()

## Testing Framework

### Test System Overview

C++ Insights uses an end-to-end testing system that validates transformations and ensures the transformed code compiles correctly.

```mermaid
flowchart TD
    A["Test File (.cpp)"] --> B["runTest.py"]
    C["Expected Output (.expect)"] --> B
    D["Expected Error (.cerr)"] --> B
    
    B -->|"Run"| E["C++ Insights Binary"]
    E -->|"Transform"| F["Actual Output"]
    
    F -->|"Compare"| G{"Output Matches?"}
    G -->|"Yes"| H["Test Passed"]
    G -->|"No"| I["Test Failed"]
    
    F -->|"Compile"| J{"Compiles?"}
    J -->|"Yes"| K["Compilation Passed"]
    J -->|"No"| L["Compilation Failed"]
    
    M["update-tests Target"] -->|"Update"| C
    M -->|"Update"| D
```

Each test consists of:
- A `.cpp` file containing the input code
- An `.expect` file containing the expected transformation output
- Optionally, a `.cerr` file containing expected compiler errors

Sources: [tests/runTest.py:119-263](), [tests/Readme.md:18-39]()

### Running Tests

Tests can be run using the `runTest.py` script directly or via the CMake target:

```bash
# Direct execution
./tests/runTest.py --insights=build/insights --cxx=path/to/compiler

# Using CMake target
cmake --build . --target tests
```

To run a specific test:

```bash
./tests/runTest.py --insights=build/insights --cxx=path/to/compiler TestName.cpp
```

Sources: [tests/runTest.py:3-14](), [CMakeLists.txt:652-663]()

### Creating Tests

When adding a new feature or fixing a bug, you should create a corresponding test:

1. For bug fixes, create `Issue<NUMBER>.cpp` and `Issue<NUMBER>.expect`
2. For features, create `<FeatureName>Test.cpp` and `<FeatureName>Test.expect`

The `.cpp` file should contain a minimal example that demonstrates the feature or bug. The `.expect` file should contain the expected transformed output.

Sources: [tests/Readme.md:38-60](), [CONTRIBUTING.md:22-24]()

### Updating Tests

If a change intentionally modifies the transformation output, you can update all failing tests with:

```bash
cmake --build . --target update-tests
```

This automatically updates the `.expect` files with the new transformation output. Be sure to review the changes to ensure they are correct.

Sources: [tests/Readme.md:52-60](), [CMakeLists.txt:666-673]()

## Continuous Integration

C++ Insights uses GitHub Actions for continuous integration, ensuring code quality and compatibility across platforms.

```mermaid
flowchart TB
    A["Push to Repository"] --> B["GitHub Actions"]
    
    B --> C["Format Check"]
    B --> D["Build Matrix"]
    
    D --> E["Linux (GCC)"]
    D --> F["Linux (Clang)"]
    D --> G["macOS (Clang)"]
    D --> H["Windows (MSVC)"]
    
    E & F & G & H --> I["Run Tests"]
    E --> J["Code Coverage"]
    
    I & J --> K["Success/Failure Notification"]
    
    L["Release Tag"] --> M["Release Build"]
    M --> N["Binary Packages"]
    M --> O["Documentation"]
```

The CI pipeline performs the following tasks:
- Clang format check to ensure consistent code style
- Building on multiple platforms (Linux, macOS, Windows)
- Running the test suite
- Generating code coverage reports
- Building documentation
- Creating release packages for tagged versions

Sources: [.github/workflows/ci.yml:22-788]()

## Contributing to C++ Insights

### Making Changes

1. Fork the repository on GitHub
2. Clone your fork locally
3. Create a new branch for your changes
4. Make your changes, following the coding style of the project
5. Add tests for new features or bug fixes
6. Ensure all tests pass
7. Commit your changes with a descriptive message
8. Push your branch to your fork
9. Create a pull request

Sources: [CONTRIBUTING.md:16-30](), [CODE_OF_CONDUCT.md:1-76]()

### Coding Standards

- Follow the existing code style in the project
- Use meaningful variable and function names
- Add comments for complex logic
- Document public APIs

### Pull Request Process

When submitting a pull request:
1. Include a clear description of the changes
2. Reference any related issues
3. Ensure the CI pipeline passes
4. Be responsive to feedback and review comments

For bug fixes, use this format in your commit message:
```
Fixed #<ISSUE_NUMBER>: <SHORT EXPLANATION>

<DETAILED EXPLANATION>
```

Sources: [CONTRIBUTING.md:21-30]()

## Debugging

### Debug Build

To build with debug symbols and additional debugging information:

```bash
cmake -DDEBUG=ON ../cppinsights
ninja
```

With debug mode enabled, C++ Insights will output additional information that can help diagnose issues.

Sources: [CMakeLists.txt:310-314]()

### Common Debugging Points

- `CodeGenerator::InsertArg()` methods - Main entry points for AST node transformation
- `OutputFormatHelper` methods - For debugging formatting issues
- Feature-specific handlers - For debugging transformation of specific language features

## Release Process

C++ Insights follows the LLVM/Clang version it's compatible with. The current minimum LLVM version is 19.0.

The release process is semi-automated using `scripts/prepare-release.py`, which:
1. Updates version numbers in `version.h.in`
2. Updates CI configuration in `.github/workflows/ci.yml`
3. Creates a Git tag for the release

Sources: [scripts/prepare-release.py:14-82](), [version.h.in:1-20]()

## Documentation

API documentation is generated using Doxygen and can be built with:

```bash
cmake --build . --target doc
```

The documentation is available online at [docs.cppinsights.io](https://docs.cppinsights.io).

Sources: [docs/Doxyfile.in:1-1958](), [docs/CMakeLists.txt:1-14](), [CMakeLists.txt:608-620]()

## Troubleshooting

### Common Issues

1. **Missing LLVM/Clang libraries**: Make sure you have the correct version of LLVM/Clang libraries installed.

2. **Include path issues**: If C++ Insights cannot find standard headers, use `scripts/getinclude.py` to determine the correct include paths:
   ```bash
   ./insights <YOUR_CPP_FILE> -- -std=c++17 `./scripts/getinclude.py`
   ```

3. **Test failures on different platforms**: The transformation output may differ between platforms due to differences in standard library implementations (libstdc++ vs libc++).

4. **Build failures with newer LLVM versions**: C++ Insights aims to support the latest LLVM version, but there might be compatibility issues with very recent releases.

## Getting Help

If you encounter issues or have questions:
- Check the existing GitHub issues
- Open a new issue with a detailed description of your problem
- Contact the project maintainer at andy@cppinsights.io
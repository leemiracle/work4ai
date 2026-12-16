<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rizin · page 8 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/code-analysis.yml](.github/workflows/code-analysis.yml)
- [.github/workflows/coverity-scan.yml](.github/workflows/coverity-scan.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.github/workflows/muon.yml](.github/workflows/muon.yml)
- [.github/workflows/rzshell-treesitter-tests.yml](.github/workflows/rzshell-treesitter-tests.yml)
- [.github/workflows/tcc.yml](.github/workflows/tcc.yml)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [binrz/man/rz-sign.1](binrz/man/rz-sign.1)
- [doc/PACKAGERS.md](doc/PACKAGERS.md)
- [librz/arch/isa_gnu/arc/arc-dis.c](librz/arch/isa_gnu/arc/arc-dis.c)
- [librz/arch/isa_gnu/arc/arcompact-dis.c](librz/arch/isa_gnu/arc/arcompact-dis.c)
- [librz/core/analysis_objc.c](librz/core/analysis_objc.c)
- [librz/core/cmd/cmd_math.c](librz/core/cmd/cmd_math.c)
- [librz/core/cmd/cmd_shell.c](librz/core/cmd/cmd_shell.c)
- [librz/core/cmd_descs/cmd_math.yaml](librz/core/cmd_descs/cmd_math.yaml)
- [librz/core/cmd_descs/cmd_shell.yaml](librz/core/cmd_descs/cmd_shell.yaml)
- [librz/include/meson.build](librz/include/meson.build)
- [librz/include/rz_types.h](librz/include/rz_types.h)
- [librz/include/rz_userconf.h.in](librz/include/rz_userconf.h.in)
- [librz/include/rz_util.h](librz/include/rz_util.h)
- [librz/include/rz_util/rz_sys.h](librz/include/rz_util/rz_sys.h)
- [librz/meson.build](librz/meson.build)
- [librz/socket/run.c](librz/socket/run.c)
- [librz/util/meson.build](librz/util/meson.build)
- [librz/util/sys.c](librz/util/sys.c)
- [librz/util/syscmd.c](librz/util/syscmd.c)
- [librz/util/w32-sys.c](librz/util/w32-sys.c)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [subprojects/rizin-shell-parser/corpus/quoted_args.txt](subprojects/rizin-shell-parser/corpus/quoted_args.txt)
- [test/db/cmd/cmd_system](test/db/cmd/cmd_system)
- [test/unit/meson.build](test/unit/meson.build)
- [travis-extract-var.sh](travis-extract-var.sh)
- [travis-script](travis-script)

</details>



This page provides an overview of the development process and tools for contributors to the Rizin reverse engineering framework. It covers the development workflow, setup, code organization, and contribution guidelines. For more specific details about building Rizin, refer to [Build System](#8.1), or for testing information, see [Testing Framework](#8.2).

## Environment Setup

Before contributing to Rizin, you'll need to set up your development environment correctly. This includes installing necessary dependencies, cloning the repository, and configuring your build environment.

### Required Dependencies

Rizin has several dependencies needed for development:

- C compiler (GCC or Clang)
- Python 3 (for build scripts and tools)
- Meson build system (0.57.0 or newer)
- Ninja build tool
- Git

Additional dependencies used during development:

- Various linters (clang-format, pylint, etc.)
- PyYAML (for command descriptions generation)
- Other development tools based on your platform

### Repository Setup

```bash
# Clone the repository
git clone https://github.com/rizinorg/rizin.git
cd rizin

# Initialize subprojects (alternative to meson subprojects download)
meson subprojects download
```

### Build Environment

Rizin uses the Meson build system, which provides a convenient way to configure and build the project:

```bash
# Configure the build
meson setup build

# Compile
ninja -C build

# Install locally (optional)
ninja -C build install
```

For development, you may want to use additional configuration options:

```bash
# Development build with debug symbols
meson setup -Dbuildtype=debug build

# Enable address sanitizer
meson setup -Dbuildtype=debugoptimized -Db_sanitize=address build
```

Sources:
- [meson.build:1-43]()
- [meson_options.txt:1-47]()
- [librz/meson.build:1-117]()

## Development Workflow

The Rizin development workflow follows a typical open source contribution model using Git and GitHub.

```mermaid
graph TD
    subgraph "Development Workflow"
        START["Choose Issue to Work On"] --> FORK["Fork Repository"]
        FORK --> BRANCH["Create Feature Branch"]
        BRANCH --> CODE["Write Code"]
        CODE --> TEST["Test Changes"]
        TEST --> COMMIT["Commit Changes"]
        COMMIT --> PR["Create Pull Request"]
        PR --> REVIEW["Code Review"]
        REVIEW --> REVISE["Address Feedback"]
        REVISE --> TEST
        REVIEW --> MERGE["Merge to Main Branch"]
    end
```

### Coding Standards

Rizin follows specific coding standards to maintain consistency throughout the codebase:

1. **Code Formatting**: Uses clang-format for C code formatting
2. **Naming Conventions**:
   - Functions: `rz_[module]_[name]` (e.g., `rz_core_cmd_execute`)
   - Structs/Types: `Rz[Name]` (e.g., `RzCore`, `RzAnalysis`)
   - Avoid abbreviations unless common
3. **Documentation**: Function and structure documentation using C comments
4. **Code Structure**: Clear separation of concerns between modules

The linter workflow ensures code consistency:

```mermaid
graph TD
    subgraph "Code Quality Checks"
        COMMIT["Commit Code"] --> ACTIONS["GitHub Actions"]
        ACTIONS --> CLANG_FORMAT["clang-format Check"]
        ACTIONS --> BINDGEN["bindgen Linter"]
        ACTIONS --> PRETTIER["Prettier (JS files)"]
        ACTIONS --> PYLINT["Python Linting"]
        ACTIONS --> LICENSES["License Compliance"]
        
        CLANG_FORMAT -->|Pass/Fail| RESULTS["CI Results"]
        BINDGEN -->|Pass/Fail| RESULTS
        PRETTIER -->|Pass/Fail| RESULTS
        PYLINT -->|Pass/Fail| RESULTS
        LICENSES -->|Pass/Fail| RESULTS
    end
```

Sources:
- [.github/workflows/linter.yml:1-169]()
- [.github/workflows/code-analysis.yml:1-82]()

## Project Structure

Rizin's codebase is organized into logical modules that correspond to different aspects of the reverse engineering framework:

```mermaid
graph TD
    subgraph "Rizin Project Structure"
        ROOT["Rizin Repository"] --> LIBRZ["librz/ (Core Libraries)"]
        ROOT --> BINRZ["binrz/ (Executables)"]
        ROOT --> TEST["test/ (Test Suite)"]
        ROOT --> DOC["doc/ (Documentation)"]
        ROOT --> SYS["sys/ (Build Scripts)"]
        
        LIBRZ --> CORE["core (Main Engine)"]
        LIBRZ --> IO["io (I/O Subsystem)"]
        LIBRZ --> BIN["bin (Binary Parsing)"]
        LIBRZ --> ANALYSIS["analysis (Code Analysis)"]
        LIBRZ --> DEBUG["debug (Debugger)"]
        LIBRZ --> UTIL["util (Utilities)"]
        LIBRZ --> INCLUDE["include (Headers)"]
        
        BINRZ --> RIZIN["rizin (Main CLI)"]
        BINRZ --> RZBIN["rz-bin (Binary Tool)"]
        BINRZ --> RZTEST["rz-test (Test Runner)"]
        BINRZ --> OTHER_TOOLS["Other Tools"]
    end
```

The `librz/` directory contains the core functionality of Rizin, organized into modules:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| core | Core functionality | Command processing, user interface |
| bin | Binary file parsing | Format handlers (ELF, PE, etc.) |
| analysis | Code analysis | Function detection, data flow analysis |
| io | Input/Output | File access abstraction |
| debug | Debugging | Process control, memory examination |
| util | Utilities | Common data structures, algorithms |
| arch | Architecture | CPU architecture definitions |
| type | Type system | Type management and analysis |

Sources:
- [librz/include/meson.build:1-196]()
- [librz/meson.build:1-117]()

## Build System

Rizin uses Meson as its build system, which provides a flexible and powerful way to configure and build the project across multiple platforms. For detailed information, see the [Build System](#8.1) page. Below is an overview of the build architecture:

```mermaid
graph TD
    subgraph "Build System Architecture"
        SRC["Source Files"] --> MESON["Meson Configuration"]
        MESON_OPTIONS["meson_options.txt"] --> MESON
        WRAP_FILES["Subproject Wrap Files"] --> SUBPROJECTS["Subproject Management"]
        SUBPROJECTS --> MESON
        
        MESON --> NINJA["Ninja Build Tool"]
        NINJA --> COMPILE["Compilation"]
        COMPILE --> LINK["Linking"]
        LINK --> BINARIES["Binaries & Libraries"]
        
        TESTS["Test Definitions"] --> TEST_BUILD["Test Compilation"]
        TEST_BUILD --> TEST_EXEC["Test Execution"]
    end
```

Key build system features:

1. **Cross-Platform Support**: Linux, macOS, Windows, BSD, etc.
2. **Architecture Support**: x86, ARM, MIPS, PowerPC, etc.
3. **Dependency Management**: Both system and bundled libraries
4. **Build Variants**: Debug, release, with/without specific features
5. **Testing Integration**: Unit and integration tests

Sources:
- [meson.build:44-118]()
- [meson_options.txt:1-47]()

## Testing

Rizin has a comprehensive testing framework to ensure code quality and prevent regressions. For detailed information, see the [Testing Framework](#8.2) page.

The test suite includes:

1. **Unit Tests**: Testing individual components
2. **Integration Tests**: Testing interactions between components
3. **Command Tests**: Testing CLI commands and outputs
4. **Architecture Tests**: Testing assembly/disassembly
5. **Fuzz Tests**: Finding bugs through automated input generation

```mermaid
graph TD
    subgraph "Testing Framework"
        BUILD["Build System"] --> UNIT["Unit Tests (meson test)"]
        BUILD --> RZTEST["rz-test Framework"]
        
        RZTEST --> CMD_TESTS["Command Tests"]
        RZTEST --> ASM_TESTS["Assembly Tests"]
        RZTEST --> FUZZ_TESTS["Fuzz Tests"]
        
        UNIT --> RESULTS["Test Results"]
        CMD_TESTS --> RESULTS
        ASM_TESTS --> RESULTS
        FUZZ_TESTS --> RESULTS
        
        RESULTS --> CI["CI Pipeline"]
    end
```

To run tests during development:

```bash
# Run unit tests
ninja -C build test

# Run integration tests
meson test -C build --suite integration

# Run full test suite
cd test
rz-test -L
```

Sources:
- [test/unit/meson.build:1-161]()
- [.github/workflows/ci.yml:47-169]()

## Continuous Integration

Rizin employs a robust continuous integration (CI) pipeline to ensure code quality. For detailed information, see the [CI/CD Pipeline](#8.3) page.

The CI system runs on every pull request and commit to the main branches, performing:

1. **Compilation**: On multiple platforms with different compilers
2. **Testing**: Running the test suite
3. **Static Analysis**: Code quality checks
4. **Coverage Analysis**: Measuring test coverage

Below is an overview of the CI architecture:

```mermaid
graph TD
    subgraph "CI/CD Pipeline"
        PR["Pull Request/Push"] --> CHANGES["Check Changed Files"]
        CHANGES --> BUILD_MATRIX["Build Matrix"]
        
        BUILD_MATRIX --> LINUX_GCC["Linux GCC Build"]
        BUILD_MATRIX --> LINUX_CLANG["Linux Clang Build"]
        BUILD_MATRIX --> MACOS["macOS Build"]
        BUILD_MATRIX --> WINDOWS["Windows Build"]
        BUILD_MATRIX --> STATIC["Static Analysis"]
        BUILD_MATRIX --> SPECIAL["Special Configurations"]
        
        LINUX_GCC --> TESTS["Run Tests"]
        LINUX_CLANG --> TESTS
        MACOS --> TESTS
        WINDOWS --> TESTS
        
        TESTS --> COVERAGE["Code Coverage"]
        TESTS --> ARTIFACT["Build Artifacts"]
        
        COVERAGE --> CODECOV["Upload to Codecov"]
    end
```

Additional CI platforms are used for specific targets:

- **AppVeyor**: Windows-specific testing
- **Travis CI**: Testing on special architectures (PowerPC, ARM, etc.)
- **TinyCC build**: Ensuring compatibility with TCC compiler
- **Coverity Scan**: Advanced static analysis

Sources:
- [.github/workflows/ci.yml:1-343]()
- [.appveyor.yml:1-137]()
- [.travis.yml:1-55]()
- [.github/workflows/tcc.yml:1-105]()
- [.github/workflows/coverity-scan.yml:1-66]()

## Command System Development

Rizin has a well-defined command system that forms the backbone of its user interface. Commands are defined in YAML files and automatically generated into C code.

```mermaid
graph LR
    subgraph "Command System Development"
        YAML["YAML Command Definitions"] --> GENERATOR["Python Generator"]
        GENERATOR --> C_HEADER["C Header Files"]
        GENERATOR --> C_SOURCE["C Source Files"]
        C_HEADER --> BUILD["Build System"]
        C_SOURCE --> BUILD
        BUILD --> RIZIN["Rizin CLI"]
    end
```

To add a new command:

1. Edit the appropriate YAML file in `librz/core/cmd_descs/`
2. Run the generator script or let it run during build
3. Implement the command handler function in the corresponding C file
4. Update documentation if necessary

Sources:
- [librz/core/cmd_descs/cmd_shell.yaml:1-14]()
- [librz/core/cmd_descs/cmd_math.yaml:1-5]()
- [librz/core/cmd/cmd_shell.c:1-75]()
- [librz/core/cmd/cmd_math.c:1-36]()

## System Integration

Rizin provides system integration capabilities for executing shell commands, managing files, and interacting with the operating system. These functionalities are implemented in the `rz_util` module.

Key system integration files:

- `librz/util/sys.c`: Core system functions
- `librz/util/syscmd.c`: Command execution
- `librz/socket/run.c`: Process spawning and management

The system module provides platform-independent APIs for:

1. **Process Management**: Creating and controlling processes
2. **File Operations**: Reading, writing, and managing files
3. **Environment Variables**: Getting and setting environment variables
4. **Terminal Control**: Managing terminal settings
5. **System Information**: Retrieving system details

Sources:
- [librz/util/sys.c:1-150]()
- [librz/util/syscmd.c:1-9]()
- [librz/socket/run.c:1-77]()
- [librz/include/rz_util/rz_sys.h:1-92]()

## Contributing

To contribute to Rizin, follow these steps:

1. **Find an Issue**: Look for open issues on the [GitHub repository](https://github.com/rizinorg/rizin/issues)
2. **Fork & Clone**: Fork the repository and clone it locally
3. **Create a Branch**: Create a feature branch for your changes
4. **Make Changes**: Implement your changes following the coding standards
5. **Test**: Ensure your changes pass all tests
6. **Submit PR**: Create a pull request with a clear description of your changes

Important contribution guidelines:

- Follow the coding style and conventions
- Include tests for new functionality
- Update documentation as needed
- Keep pull requests focused on a single issue
- Respond to feedback from code reviewers

Sources:
- [.gitignore:1-140]()
- [.github/workflows/labeler.yml:1-19]()

## Documentation

Documentation is a crucial part of Rizin development. The project uses several forms of documentation:

1. **Code Comments**: In-line documentation of functions and structures
2. **Man Pages**: Command-line tool documentation
3. **Wiki Pages**: User and developer guides (like this one)
4. **README Files**: High-level overviews

Good documentation practices include:

- Documenting all public APIs
- Keeping documentation up-to-date with code changes
- Using clear and precise language
- Including examples where appropriate
- Documenting both "how" and "why"

Sources:
- [binrz/man/rz-sign.1:1-3]()
- [doc/PACKAGERS.md:1-87]()

---


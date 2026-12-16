<!-- source: DeepWiki mcp.deepwiki.com · repo ctubio/Krypto-trading-bot · page 7 Development and Testing · fetched 2026-11-12 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/hooks/.prepare-commit-msg](.github/hooks/.prepare-commit-msg)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [etc/K.sh.dist](etc/K.sh.dist)
- [src/lib/Krypto.ninja-apis.h](src/lib/Krypto.ninja-apis.h)
- [src/lib/Krypto.ninja-bots.h](src/lib/Krypto.ninja-bots.h)
- [src/lib/Krypto.ninja-data.h](src/lib/Krypto.ninja-data.h)
- [src/lib/Krypto.ninja-lang.h](src/lib/Krypto.ninja-lang.h)
- [src/lib/Krypto.ninja-test.h](src/lib/Krypto.ninja-test.h)
- [src/lib/Makefile](src/lib/Makefile)

</details>



This page provides comprehensive guidance for developers contributing to the Krypto-trading-bot project. It covers development environment setup, build processes, testing frameworks, and continuous integration workflows. For information about the system architecture, see [Architecture](#2).

## Development Environment Setup

### Prerequisites

To develop Krypto-trading-bot, you need the following tools installed on your system:

- **g++** (version 12 or greater)
- **make**
- **git** (for version control)
- Additional dependencies that will be automatically managed by the build system

```mermaid
graph TD
    subgraph "Development Prerequisites"
        A["g++ v12+"] --> D[Development Environment]
        B["make"] --> D
        C["git"] --> D
        E["Required Libraries"] --> D
    end
    D --> F["Ready for Development"]
```

Sources: [Makefile:35-36]()

### Directory Structure

The project follows a well-defined directory structure that separates core libraries, bots, and test code:

```mermaid
graph TD
    Root["Repository Root"] --> SrcDir["src/"]
    Root --> Test["test/"]
    Root --> Doc["doc/"]
    Root --> Etc["etc/"]
    
    SrcDir --> LibDir["src/lib/"]
    SrcDir --> BinDir["src/bin/"]
    
    LibDir --> CoreLib["Krypto.ninja-*.h<br/>(Core Libraries)"]
    BinDir --> BotDir["*/"]
    
    BotDir --> TradingBot["trading-bot/"]
    BotDir --> ScalingBot["scaling-bot/"]
    BotDir --> StableBot["stable--bot/"]
    BotDir --> Portfolios["+portfolios/"]
    BotDir --> HelloWorld["hello-world/"]
```

Sources: [Makefile:17](), [README.md:11-62]()

## Build System

The project uses a sophisticated Makefile-based build system that handles dependencies, compilation, and cross-platform builds.

### Build Targets

| Target | Description |
|--------|-------------|
| `make` or `make K` | Compile all K sources |
| `make lib` | Compile K dependencies |
| `make packages` | Install system dependencies |
| `make install` | Install K application |
| `make docker` | Install K application in Docker |
| `make test` | Run tests |
| `make test-c` | Run static code analysis |

Sources: [Makefile:79-121]()

### Build Process Flow

```mermaid
flowchart TD
    Start["Developer Workstation"] --> Deps["Dependencies"]
    Deps -->|"make lib"| Zlib["zlib"]
    Deps -->|"make lib"| OpenSSL["OpenSSL"]
    Deps -->|"make lib"| Curl["curl"]
    Deps -->|"make lib"| SQLite["SQLite"]
    Deps -->|"make lib"| JSON["JSON Library"]
    Deps -->|"make lib"| Catch["Catch2 Test Framework"]
    Deps -->|"make lib"| UV["libuv (if needed)"]
    
    Start -->|"make K"| CompileK["Compile K Source"]
    CompileK --> KTypes["K Binary Types"]
    KTypes --> TradingBot["K-trading-bot"]
    KTypes --> ScalingBot["K-scaling-bot"]
    KTypes --> StableBot["K-stable--bot"]
    KTypes --> Portfolios["K-+portfolios"]
    KTypes --> HelloWorld["K-hello-world"]
    
    Zlib & OpenSSL & Curl & SQLite & JSON & Catch & UV --> CompileK
```

Sources: [Makefile:134-188](), [src/lib/Makefile:5-11]()

### Cross-Platform Compilation

The build system supports multiple target architectures:

```mermaid
graph LR
    A[Build System] --> B["x86_64-linux-gnu"]
    A --> C["arm-linux-gnueabihf"]
    A --> D["aarch64-linux-gnu"]
    A --> E["x86_64-apple-darwin"]
    A --> F["x86_64-w64-mingw32"]
```

Sources: [Makefile:18-22]()

## Testing Framework

The project employs multiple testing approaches to ensure code quality, including unit testing and static code analysis.

### Unit Testing with Catch2

The project uses the Catch2 framework for unit testing. Tests are defined in test header files and can be executed with the `make test` command.

```mermaid
graph TD
    TestRun["make test"] --> Catch2["Catch2 Framework"]
    Catch2 --> TestFiles["Test Files"]
    TestFiles --> KryptoTest["src/lib/Krypto.ninja-test.h"]
    TestFiles --> BotTest["src/bin/*/*.test.h"]
    KryptoTest --> TestScenarios["Test Scenarios"]
    TestScenarios --> ConnectivityTests["Connectivity Tests"]
    TestScenarios --> LevelTests["Level Tests"]
    TestScenarios --> LevelsTests["Levels Tests"]
```

Sources: [src/lib/Krypto.ninja-test.h:1-106](), [Makefile:123-124]()

### Static Code Analysis

Static code analysis is performed with PVS-Studio and clang-tidy:

```mermaid
flowchart TD
    StaticAnalysis["make test-c"] --> PVS["PVS-Studio Analyzer"]
    StaticAnalysis --> ClangTidy["clang-tidy"]
    
    PVS --> Warnings["Static Analysis Warnings"]
    ClangTidy --> Modernize["Modernize C++ Code"]
    
    Warnings --> Report["Analysis Report"]
    Modernize --> Report
```

Sources: [Makefile:283-294]()

## CI/CD Pipeline

The project utilizes GitHub Actions for continuous integration and testing. The workflow builds the project, runs tests, and reports code coverage.

```mermaid
flowchart TD
    Start["Code Push/PR"] --> GHActions["GitHub Actions Workflow"]
    GHActions --> Setup["Setup Environment"]
    Setup --> InstallDeps["Install Dependencies"]
    InstallDeps --> Build["Build with KUNITS=1"]
    Build --> RunTests["Run Tests"]
    RunTests --> TestC["make test-c<br/>(Static Analysis)"]
    RunTests --> TestUnit["make test<br/>(Unit Tests)"]
    TestC & TestUnit --> Coverage["Code Coverage Analysis"]
    Coverage --> CoverallsReport["Report to Coveralls"]
    Coverage --> CodacyReport["Report to Codacy"]
```

Sources: [.github/workflows/test.yml:1-59]()

## Writing Tests

When contributing to the project, it's important to write tests for new functionality. This section provides guidance on writing effective tests.

### Unit Test Structure

Unit tests should follow the Catch2 BDD-style format with `SCENARIO`, `GIVEN`, `WHEN`, and `THEN` sections:

```
SCENARIO("component name") {
  GIVEN("initial state") {
    // Setup code
    WHEN("action occurs") {
      // Action code
      THEN("expected outcome") {
        // Assertions
        REQUIRE(condition);
      }
    }
  }
}
```

Sources: [src/lib/Krypto.ninja-test.h:8-106]()

### Test Compilation

Tests are automatically compiled when building with `KUNITS=1`:

```
KUNITS=1 make K
```

This causes test units to be executed before the application exits.

Sources: [Makefile:274-278](), [README.md:274-278]()

## Development Workflow

### Code Contribution Process

1. Fork the repository
2. Make your changes in a feature branch
3. Ensure tests pass with `make test`
4. Run static analysis with `make test-c`
5. Submit a pull request

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Repo as Local Repository
    participant CI as CI/CD Pipeline
    participant GitHub as GitHub Repository
    
    Dev->>Repo: Fork repository
    Dev->>Repo: Create feature branch
    Dev->>Repo: Make code changes
    Dev->>Repo: Run tests locally
    Dev->>Repo: Run static analysis
    Dev->>GitHub: Push changes & create PR
    GitHub->>CI: Trigger CI workflow
    CI->>CI: Build project
    CI->>CI: Run tests
    CI->>CI: Run static analysis
    CI->>CI: Generate code coverage
    CI->>GitHub: Report results
    GitHub->>Dev: Provide feedback
```

Sources: [README.md:446-452](), [.github/hooks/.prepare-commit-msg:1-17]()

### Version Management

The project uses semantic versioning with the following components:

| Component | Purpose |
|-----------|---------|
| MAJOR | Major version for incompatible API changes |
| MINOR | Minor version for backwards-compatible functionality |
| PATCH | Patch version for backwards-compatible bug fixes |
| BUILD | Build number for incremental changes |

Sources: [Makefile:2-5](), [Makefile:302-322]()

## Debugging and Profiling

### Debug Build

To build a debug version of the application:

```
make KTEST="-DCATCH_CONFIG_FAST_COMPILE test/unit_testing_framework.cxx"
```

This builds the application with test units and debug symbols.

Sources: [Makefile:169-170]()

### Monitoring Performance

The application includes built-in latency checks that can be run with:

```
./K.sh --latency
```

This measures HTTP request/response time to evaluate network performance.

Sources: [Makefile:424-439]()

## Development Tools

### IDE Integration

The project can be integrated with various IDEs and code editors. Key files to configure for proper integration:

- `Makefile` - Main build configuration
- `.github/workflows/test.yml` - CI pipeline configuration
- `src/lib/Krypto.ninja-test.h` - Test framework

### Useful Make Commands for Development

| Command | Description |
|---------|-------------|
| `make help` | Show available make commands |
| `make diff` | Show commits and versions |
| `make changelog` | Show commits |
| `make upgrade` | Show commits and reinstall |

Sources: [Makefile:81-121]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/manticore · page 6 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.github/workflows/pip-audit.yml](.github/workflows/pip-audit.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [mypy.ini](mypy.ini)
- [tests/other/test_tui_api.py](tests/other/test_tui_api.py)

</details>



This page provides information for developers who want to contribute to Manticore. It covers development environment setup, building and testing procedures, continuous integration workflows, and best practices for contributing to the project. For information about using Manticore's features, see [Using Manticore](#4).

## Development Environment Setup

Setting up a development environment for Manticore requires installing dependencies and configuring the development tools. Manticore supports Python 3.7 and above.

```mermaid
flowchart TD
    subgraph "Development Environment Setup"
        direction LR
        A["Clone Repository"] --> B["Install Dependencies"]
        B --> C["Configure Development Tools"]
        C --> D["Setup SMT Solvers"]
    end
    
    subgraph "Install Dependencies"
        B --> B1["pip install -e .[dev]"]
        B --> B2["pip install -e .[dev-noks]"]
    end
    
    subgraph "Development Tools"
        C --> C1["mypy - Type Checking"]
        C --> C2["black - Code Formatting"]
    end
    
    subgraph "SMT Solvers"
        D --> D1["Z3"]
        D --> D2["CVC4"]
        D --> D3["Yices"]
        D --> D4["Boolector"]
    end
```

### Basic Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/trailofbits/manticore.git
   cd manticore
   ```

2. Install Manticore in development mode:
   ```bash
   # Install with development dependencies
   pip install -e ".[dev]"
   
   # For environments without a KS library
   pip install -e ".[dev-noks]"
   ```

3. Install SMT solvers:
   - Z3 (required)
   - CVC4 (optional)
   - Yices (optional)
   - Boolector (optional)

4. For Ethereum smart contract analysis, install Solidity compiler:
   ```bash
   # Install a specific version of solc
   sudo wget -O /usr/bin/solc https://github.com/ethereum/solidity/releases/download/v0.4.24/solc-static-linux
   sudo chmod +x /usr/bin/solc
   ```

Sources: [.github/workflows/ci.yml:56-93]()

## Building and Testing

Manticore uses a comprehensive test suite to ensure the reliability of the system. The tests are organized into different categories based on the component being tested.

### Test Categories

The test suite is divided into the following categories:

| Test Category | Description |
|---------------|-------------|
| ethereum_truffle | Tests for Truffle integration |
| ethereum_bench | Performance benchmarks for Ethereum |
| examples | Tests for examples provided in the repo |
| ethereum | General Ethereum tests |
| ethereum_vm | Ethereum VM-specific tests |
| native | Tests for native binary analysis |
| wasm | WebAssembly tests |
| wasm_sym | WebAssembly symbolic execution tests |
| other | Miscellaneous tests |

### Running Tests

Tests can be run using the provided script:

```bash
./scripts/run_tests.sh
```

To run a specific test category:

```bash
TEST_TYPE=ethereum ./scripts/run_tests.sh
```

```mermaid
flowchart TD
    subgraph "Testing Process"
        direction TB
        A["run_tests.sh"] --> B{"Test Type?"}
        B --> C["ethereum"]
        B --> D["native"]
        B --> E["wasm"]
        B --> F["other"]
        C --> G["Execute Tests"]
        D --> G
        E --> G
        F --> G
        G --> H["Generate Coverage"]
    end
    
    subgraph "Test Execution"
        G --> G1["pytest"]
        G1 --> G2["Unit Tests"]
        G1 --> G3["Integration Tests"]
    end
```

### MyPy Type Checking

Manticore uses MyPy for static type checking. The configuration is defined in `mypy.ini`. To run type checking:

```bash
mypy
```

Sources: [.github/workflows/ci.yml:37-40](), [mypy.ini:1-12]()

## Continuous Integration

Manticore uses GitHub Actions for continuous integration. The CI workflow is defined in `.github/workflows/ci.yml`.

```mermaid
flowchart TD
    subgraph "CI Pipeline"
        direction TB
        A["Push to master/PR"] --> B["Lint"]
        A --> C["Run Tests"]
        C --> C1["ethereum_truffle"]
        C --> C2["ethereum_bench"]
        C --> C3["examples"]
        C --> C4["ethereum"]
        C --> C5["ethereum_vm"]
        C --> C6["native"]
        C --> C7["wasm"]
        C --> C8["wasm_sym"]
        C --> C9["other"]
        C1 & C2 & C3 & C4 & C5 & C6 & C7 & C8 & C9 --> D["Coverage Report"]
        C1 & C2 & C3 & C4 & C5 & C6 & C7 & C8 & C9 --> E["Upload to PyPI"]
    end
    
    subgraph "Lint Process"
        B --> B1["black - Code Formatting"]
        B --> B2["mypy - Type Checking"]
    end
```

### CI Workflow Components

The CI workflow includes the following components:

1. **Linting**: Checks code formatting using `black` and type checking using `mypy`.
2. **Tests**: Runs all test categories.
3. **Coverage**: Collects and reports test coverage.
4. **Upload**: Uploads build artifacts to PyPI (only on scheduled runs).

Additionally, there are separate workflows for:

- MacOS testing (`osx.yml`)
- Dependency vulnerability scanning (`pip-audit.yml`)
- Release publishing (`release.yml`)

Sources: [.github/workflows/ci.yml:1-177](), [.github/workflows/pip-audit.yml:1-26](), [.github/workflows/osx.yml:1-47](), [.github/workflows/release.yml:1-79]()

## Cross-Platform Support

Manticore supports development on multiple platforms, with specific workflows for Linux and macOS.

```mermaid
flowchart LR
    subgraph "Platform Support"
        direction TB
        A["Manticore Development"] --> B["Linux"]
        A --> C["macOS"]
        
        B --> B1["Primary Development Platform"]
        B --> B2["Full CI Testing"]
        
        C --> C1["Daily Testing"]
        C --> C2["Limited Native Binary Support"]
    end
```

### macOS Development

For macOS development, additional steps are required:

```bash
# Install dependencies with Homebrew
brew install bash wabt
brew install SRI-CSL/sri-csl/yices2
brew tap cvc4/cvc4
brew install cvc4/cvc4/cvc4

# Install and configure solc
pip install solc-select
solc-select install 0.4.26
solc-select use 0.4.26
```

Sources: [.github/workflows/osx.yml:31-40]()

## Manticore Server Development

Manticore includes a gRPC server component that allows remote execution. Testing for this component is handled separately in the CI pipeline.

```mermaid
flowchart TD
    subgraph "Manticore Server Components"
        direction TB
        A["gRPC Server"] --> B["State Management API"]
        A --> C["Log Management API"]
        
        B --> D["StateList Protocol Buffer"]
        C --> E["MessageList Protocol Buffer"]
        
        F["Client"] --> |"Connect to PORT"| C
        F --> |"Connect to PORT+1"| B
    end
    
    subgraph "Server Testing"
        G["test_tui_api.py"] --> H["Start Manticore Process"]
        G --> I["Connect to Server"]
        I --> J["Verify Logs"]
        I --> K["Verify State Updates"]
    end
```

The server component is tested in `tests/other/test_tui_api.py`, which verifies that state updates and logs are correctly transmitted through the gRPC interface.

For more detailed information about the Manticore Server, see [Manticore Server](#5.3).

Sources: [tests/other/test_tui_api.py:1-144](), [.github/workflows/ci.yml:119-146]()

## Release Process

Manticore releases follow a standardized process defined in `.github/workflows/release.yml`. The release workflow is triggered automatically when a new release is published on GitHub.

```mermaid
flowchart TD
    subgraph "Release Process"
        direction TB
        A["Release Published on GitHub"] --> B["Run Test Suite"]
        B --> C["Build Distribution Packages"]
        C --> D["Upload to PyPI"]
    end
    
    subgraph "Distribution Packages"
        C --> C1["Source Distribution (sdist)"]
        C --> C2["Wheel Distribution (bdist_wheel)"]
    end
```

### Creating a Release

To create a new release:

1. Update version information in the codebase
2. Create a new release on GitHub
3. The workflow will automatically:
   - Run all tests to verify the release
   - Build distribution packages
   - Upload packages to PyPI

Sources: [.github/workflows/release.yml:1-79]()

## Development Best Practices

When contributing to Manticore, follow these best practices:

1. **Code Formatting**: Use `black` for code formatting.
2. **Type Annotations**: Use type annotations and verify with `mypy`.
3. **Testing**: Add tests for new features and ensure existing tests pass.
4. **Documentation**: Update documentation to reflect changes.
5. **PR Guidelines**: Keep pull requests focused on a single topic.

```mermaid
flowchart LR
    subgraph "Contribution Workflow"
        direction TB
        A["Fork Repository"] --> B["Create Feature Branch"]
        B --> C["Implement Changes"]
        C --> D["Run Tests"]
        D --> E["Format Code"]
        E --> F["Type Check"]
        F --> G["Create Pull Request"]
    end
```

Sources: [.github/workflows/ci.yml:14-40](), [mypy.ini:1-12]()

## Debugging Manticore

Manticore provides a logging system for debugging purposes. For detailed information on logging and debugging capabilities, see [Logging and Debugging](#6.2).

---


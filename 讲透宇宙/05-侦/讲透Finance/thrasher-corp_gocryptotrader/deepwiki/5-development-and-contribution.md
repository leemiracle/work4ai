<!-- source: DeepWiki mcp.deepwiki.com · repo thrasher-corp/gocryptotrader · page 5 Development and Contribution · fetched 2026-11-12 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/amd64.Dockerfile](.github/workflows/amd64.Dockerfile)
- [.github/workflows/linter.yml](.github/workflows/linter.yml)
- [.github/workflows/proto-lint.yml](.github/workflows/proto-lint.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.golangci.yml](.golangci.yml)
- [Makefile](Makefile)
- [common/common.go](common/common.go)
- [common/common_test.go](common/common_test.go)
- [currency/coinmarketcap/coinmarketcap.go](currency/coinmarketcap/coinmarketcap.go)
- [database/testhelpers/test_helpers.go](database/testhelpers/test_helpers.go)
- [gctscript/vm/vm_test.go](gctscript/vm/vm_test.go)
- [portfolio/portfolio.go](portfolio/portfolio.go)
- [portfolio/portfolio_test.go](portfolio/portfolio_test.go)
- [portfolio/portfolio_types.go](portfolio/portfolio_types.go)

</details>



This document provides guidance for developers who want to contribute to the GoCryptoTrader project. It covers development environment setup, coding standards, testing procedures, and contribution workflows.

## Setting Up Development Environment

### Prerequisites

To contribute to GoCryptoTrader, you'll need:

- Go 1.24.x or later
- Git
- Make (optional, but recommended)
- PostgreSQL (for database-related development and testing)

### Getting the Code

```bash
# Clone the repository
git clone https://github.com/thrasher-corp/gocryptotrader.git

# Change to project directory
cd gocryptotrader

# Download dependencies
go mod download
```

### Building the Project

GoCryptoTrader provides several Make targets for common development tasks:

```bash
# Build the project
make build

# Install the binary
make install

# Run tests
make test

# Run linter and tests
make check

# Format code
make fmt

# Update dependencies
make update_deps
```

You can also build with Sonic JSON support for improved performance:

```bash
make sonic
```

Sources: [Makefile:1-84]()

## Code Standards and Guidelines

### Linting and Code Style

GoCryptoTrader uses golangci-lint to enforce coding standards. The configured linters are defined in `.golangci.yml`. Run the linter using:

```bash
make linter
```

The project enforces consistent formatting through the CI/CD pipeline. Before submitting a pull request, make sure to run:

```bash
make fmt
```

### Custom JSON Package

The project uses a custom JSON package that allows switching between the standard encoding/json package and the high-performance sonic JSON library. When handling JSON, always import:

```go
import "github.com/thrasher-corp/gocryptotrader/encoding/json"
```

instead of `encoding/json`.

Sources: [.golangci.yml:1-204]()

## Testing Framework

### Running Tests

Tests can be run using:

```bash
# Run all tests
make test

# Run with race detection (default for most platforms)
go test -race ./...

# Run tests for a specific package
go test ./path/to/package

# Run specific test
go test ./path/to/package -run TestName
```

### Test Database Setup

For tests requiring a database, the project provides helper functions in the `database/testhelpers` package:

```go
// Get a test database connection
dbConn, err := testhelpers.ConnectToDatabase(testhelpers.PostgresTestDatabase)
```

The CI pipeline uses a PostgreSQL instance for test execution.

Sources: [database/testhelpers/test_helpers.go:1-94](), [.github/workflows/tests.yml:1-184]()

## Contribution Process

### Contribution Workflow

```mermaid
flowchart TB
    subgraph Development["Development Process"]
        direction TB
        Fork["Fork Repository"]
        Clone["Clone Locally"]
        Branch["Create Feature Branch"]
        Code["Implement Changes"]
        Test["Run Tests Locally"]
        Lint["Run Linter"]
        Commit["Commit Changes"]
        Push["Push to Fork"]
        PR["Create Pull Request"]
    end
    
    subgraph CI["Continuous Integration"]
        direction TB
        TestCI["Run Tests"]
        LintCI["Run Linter"]
        ProtoBuf["Check Protocol Buffers"]
        CheckGo["Check Go Version"]
        DockerTest["Run Docker Tests"]
        FrontendTest["Check Frontend"]
    end
    
    subgraph Review["Review Process"]
        direction TB
        CodeReview["Code Review"]
        Address["Address Feedback"]
        Approve["Approval"]
        Merge["Merge to Main"]
    end
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Code
    Code --> Test
    Test --> Lint
    Lint --> Commit
    Commit --> Push
    Push --> PR
    
    PR --> CI
    TestCI --> LintCI
    LintCI --> ProtoBuf
    ProtoBuf --> CheckGo
    CheckGo --> DockerTest
    DockerTest --> FrontendTest
    
    CI --> Review
    CodeReview --> Address
    Address --> Approve
    Approve --> Merge
```

Sources: [.github/workflows/tests.yml:1-184](), [.github/workflows/linter.yml:1-15](), [.github/workflows/proto-lint.yml:1-47]()

### Pull Request Guidelines

When submitting a pull request:

1. Ensure all tests pass locally
2. Make sure linting checks pass
3. Write tests for new functionality
4. Document any new features or changes
5. Keep changes focused on a single issue
6. Follow the existing code style and structure

## CI/CD Pipeline

GoCryptoTrader uses GitHub Actions for continuous integration. The main workflows include:

### Test Workflow

The test workflow runs on every push and pull request, testing the code on multiple operating systems and architectures:

- Ubuntu (amd64, 386, arm64)
- macOS (arm64)
- Windows (amd64)
- With and without Sonic JSON optimization

Tests are run with race detection (except on 386 architecture). Code coverage is reported to Codecov.

### Linting Workflow

The lint workflow runs golangci-lint to check code quality:

```yaml
name: golangci-lint
on: [push, pull_request]
jobs:
  golangci:
    name: lint
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version: '1.24.x'
      - name: golangci-lint
        uses: golangci/golangci-lint-action@v7
        with:
          version: v2.0.2
```

### Protocol Buffer Checks

For gRPC-related changes, a separate workflow checks protocol buffer files:

```yaml
name: proto-checks
on:
  - push
  - pull_request
jobs:
  proto-lint:
    name: proto-checks
    runs-on: ubuntu-latest
    steps:
      # ... steps for checking protocol buffers ...
```

Sources: [.github/workflows/tests.yml:1-184](), [.github/workflows/linter.yml:1-15](), [.github/workflows/proto-lint.yml:1-47]()

## Key Components for Development

```mermaid
graph TB
    subgraph CommonUtilities["Common Utilities (common/)"]
        direction TB
        HTTPClient["HTTP Client"]
        ErrorHandling["Error Handling"]
        FileOperations["File Operations"]
        StringUtils["String Utilities"]
        TypeHelpers["Type Helpers"]
    end
    
    subgraph TestingTools["Testing Tools"]
        direction TB
        TestHelpers["Database Test Helpers"]
        MockData["Mock Data Generation"]
        TestConfigs["Test Configurations"]
    end
    
    subgraph BuildSystem["Build System"]
        direction TB
        Makefile["Makefile Commands"]
        GolangCI["golangci-lint Config"]
        Docker["Docker Support"]
        GoModules["Go Modules"]
    end
    
    subgraph CISystem["CI System"]
        direction TB
        GithubActions["GitHub Actions"]
        TestMatrix["Test Matrix"]
        CodeCoverage["Code Coverage"]
    end
    
    Developer[("Developer")] --> CommonUtilities
    Developer --> TestingTools
    Developer --> BuildSystem
    Developer --> CISystem
```

Sources: [common/common.go:1-683](), [Makefile:1-84](), [.github/workflows/tests.yml:1-184](), [database/testhelpers/test_helpers.go:1-94]()

## Common Utilities for Development

The `common` package provides many utilities that will help with contributions. Here are some of the most useful ones:

### HTTP Client and Request Functions

The package provides a centralized HTTP client with configurable timeouts and helper functions for making HTTP requests:

```go
// Make an HTTP request
contents, err := common.SendHTTPRequest(ctx, http.MethodGet, url, headers, body, verbose)
```

### Error Handling

The package includes robust error handling with helper functions:

```go
// Append errors together
err = common.AppendError(existingErr, newErr)

// Check for nil pointers
err = common.NilGuard(ptr1, ptr2, ptr3)
```

### File System Operations

Helpers for common file system operations:

```go
// Get default data directory
dir := common.GetDefaultDataDir(runtime.GOOS)

// Create directory
err := common.CreateDir(path)
```

Sources: [common/common.go:108-309](), [common/common.go:354-404](), [common/common.go:486-545]()

## Portfolio Package as Example

The portfolio package provides a good example of the project's code structure and patterns. It demonstrates:

- Proper error handling with custom error types
- Thread-safe operations with mutex protection
- Clean API design with well-defined methods
- Comprehensive test coverage

Looking at this package can help understand the coding conventions used throughout the project.

Sources: [portfolio/portfolio.go:1-586](), [portfolio/portfolio_test.go:1-397](), [portfolio/portfolio_types.go:1-177]()

## Running Tests in Docker

For consistent test environments across different platforms, you can use Docker:

```bash
docker build -t gct-test -f .github/workflows/amd64.Dockerfile .
docker run --rm gct-test
```

Sources: [.github/workflows/amd64.Dockerfile:1-13](), [.github/workflows/tests.yml:121-159]()

## Virtual Machine and Scripting Support

GoCryptoTrader includes a custom scripting system (GCTScript). When making changes that affect the scripting system, be sure to test script execution thoroughly.

Sources: [gctscript/vm/vm_test.go:1-580]()

## Documentation Standards

### Code Comments

All exported functions, types, and constants should have proper documentation comments. Follow Go standard practices:

```go
// FunctionName does something specific.
// It returns an error if something goes wrong.
func FunctionName() error {
    // Implementation
}
```

### Writing Tests

Tests should cover both successful and error cases. Use the standard `testing` package and assertions from the `testify` package:

```go
func TestSomething(t *testing.T) {
    result, err := SomeFunction()
    assert.NoError(t, err)
    assert.Equal(t, expectedValue, result)
    
    // Test error case
    _, err = SomeFunction(invalidInput)
    assert.Error(t, err)
}
```

Sources: [common/common_test.go:1-748](), [portfolio/portfolio_test.go:1-397]()

## Additional Development Tools

### Profiling

The Makefile includes commands for profiling:

```bash
# Profile heap
make profile_heap

# Profile CPU
make profile_cpu
```

### Database Model Generation

For changes to database schema:

```bash
# Generate database models for PostgreSQL
make gen_db_models DRIVER=psql

# Generate database models for SQLite
make gen_db_models DRIVER=sqlite3
```

Sources: [Makefile:43-63]()

## Continuous Integration Matrix

The CI system tests on a diverse set of platforms and configurations:

| OS | Architecture | PostgreSQL | Skip Wrapper Tests | Sonic |
|----|--------------|------------|-------------------|-------|
| Ubuntu | amd64 | Yes | No | No |
| Ubuntu | 386 | Yes | Yes | No |
| Ubuntu | arm64 | No | Yes | No |
| macOS | arm64 | Yes | Yes | No |
| Windows | amd64 | Yes | Yes | No |
| Ubuntu | amd64 | Yes | No | Yes |

This ensures the code works consistently across different environments.

Sources: [.github/workflows/tests.yml:6-41]()

Remember that contributions are welcome and the maintainers are committed to providing feedback and assistance. By following these guidelines, you can help improve GoCryptoTrader for everyone.

---


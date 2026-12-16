<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/katana · page 9 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/lint-test.yml](.github/workflows/lint-test.yml)
- [go.mod](go.mod)

</details>



This guide provides detailed information for developers who want to contribute to or extend the Katana web crawler. It covers setting up a development environment, understanding the project structure, contribution guidelines, and common development tasks.

For information about using Katana as a library in other Go applications, see [Using Katana as a Library](#10).

## Setting Up a Development Environment

### Prerequisites

- Go 1.21 or later
- Git
- For headless browser functionality: Chrome/Chromium installed
- golangci-lint (for code quality checks)

### Getting the Source Code

```bash
git clone https://github.com/projectdiscovery/katana.git
cd katana
```

### Building from Source

```bash
# Build the main binary
cd cmd/katana
go build .

# For development with race condition detection
go build -race .

# Install to GOPATH
go install
```

Sources: [.github/workflows/build-test.yml:32-48]()

## Project Structure

Katana follows a modular architecture with clear separation of concerns. The high-level project structure is organized as follows:

```mermaid
graph TD
    A["cmd/katana"] --> B["internal/runner"]
    B --> C["pkg/engine"]
    C --> D["pkg/engine/standard"]
    C --> E["pkg/engine/hybrid"]
    C --> F["pkg/engine/common"]
    B --> G["pkg/types"]
    F --> H["pkg/engine/parser"]
    F --> I["pkg/navigation"]
    F --> J["pkg/output"]
    H --> I
    D --> H
    E --> H
```

Key directories:

| Directory | Purpose |
|-----------|---------|
| `cmd/katana` | Main executable entry point |
| `internal/runner` | Orchestrates the crawling process |
| `pkg/engine` | Contains crawler engines |
| `pkg/engine/standard` | HTTP-based crawling engine |
| `pkg/engine/hybrid` | Headless browser-based crawling engine |
| `pkg/engine/common` | Shared functionality between engines |
| `pkg/engine/parser` | Response parsing functionality |
| `pkg/navigation` | URL processing and request handling |
| `pkg/output` | Results formatting and output |
| `pkg/types` | Common data structures and interfaces |
| `integration_tests` | Integration testing framework |

Sources: [.github/workflows/build-test.yml:27-40](), [go.mod:1-151]()

## Development Workflow

The recommended workflow for contributing to Katana is illustrated in the following diagram:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests Locally"]
    E -->|Tests Pass| F["Create Pull Request"]
    E -->|Tests Fail| D
    F --> G["Code Review"]
    G -->|Changes Requested| D
    G -->|Approved| H["Merge to Dev"]
```

Sources: [.github/workflows/lint-test.yml:1-30](), [.github/workflows/build-test.yml:1-51]()

## Continuous Integration

Katana uses GitHub Actions for continuous integration, which automatically runs on pull requests:

```mermaid
flowchart TD
    A["Pull Request Created"] --> B["Lint Tests"]
    A --> C["Build Tests"]
    C --> D["Unit Tests"]
    C --> E["Integration Tests"]
    C --> F["Race Condition Tests"]
    B -->|All Pass| G["Ready for Review"]
    D -->|All Pass| G
    E -->|All Pass| G
    F -->|All Pass| G
```

Sources: [.github/workflows/lint-test.yml:1-30](), [.github/workflows/build-test.yml:1-51]()

## Code Architecture for Developers

The following diagram shows the key components and their relationships in the Katana codebase:

```mermaid
classDiagram
    class Runner {
        +Options *Options
        +CrawlerOptions *CrawlerOptions
        +ExecuteCrawling()
        +Close()
    }
    
    class Engine {
        <<interface>>
        +Crawl(url) error
        +Close() error
    }
    
    class StandardEngine {
        +makeRequest()
    }
    
    class HybridEngine {
        +browser *rod.Browser
        +navigateRequest()
    }
    
    class Parser {
        +ParseResponse()
        +extractURLs()
        +extractForms()
    }
    
    class Navigation {
        +Request struct
        +Response struct
    }
    
    class Options {
        +URLs []string
        +Depth int
        +Timeout int
        +Headers map[string]string
        +Scope []string
        +OutputFile string
    }
    
    Runner --> Engine : creates
    Engine <|.. StandardEngine : implements
    Engine <|.. HybridEngine : implements
    StandardEngine --> Parser : uses
    HybridEngine --> Parser : uses
    Parser --> Navigation : creates
    Runner --> Options : configures
```

Sources: [go.mod:1-151]()

## Adding New Features

When adding new features to Katana, follow these general steps:

1. **Identify Component**: Determine which component needs to be modified
2. **Interface Compatibility**: Ensure changes maintain interface compatibility
3. **Testing**: Add appropriate unit and integration tests
4. **Documentation**: Update documentation to reflect changes

### Extending Crawling Capabilities

To extend crawling capabilities, you will typically work with one of the following components:

```mermaid
flowchart TD
    A["New Crawling Feature"] --> B{"Feature Type?"}
    B -->|"URL Discovery"| C["Modify pkg/engine/parser"]
    B -->|"Browser Interactions"| D["Modify pkg/engine/hybrid"]
    B -->|"HTTP Handling"| E["Modify pkg/engine/standard"]
    B -->|"Output Format"| F["Modify pkg/output"]
    B -->|"Request Filtering"| G["Modify pkg/navigation"]
```

Sources: [go.mod:1-151]()

## Testing Your Changes

Katana has several levels of tests that should be run when making changes:

### Unit Tests

```bash
# Run all unit tests
go test ./...

# Run tests for a specific package
go test ./pkg/engine/parser
```

### Integration Tests

```bash
# Run integration tests
cd integration_tests
bash run.sh
```

Sources: [.github/workflows/build-test.yml:28-40]()

## Dependency Management

Katana uses Go modules for dependency management. Key dependencies include:

| Dependency | Purpose |
|------------|---------|
| github.com/go-rod/rod | Headless browser automation |
| github.com/PuerkitoBio/goquery | HTML document parsing |
| github.com/BishopFox/jsluice | JavaScript analysis |
| github.com/projectdiscovery/retryablehttp-go | Resilient HTTP client |
| github.com/projectdiscovery/gologger | Logging functionality |
| github.com/projectdiscovery/wappalyzergo | Technology detection |

To add a new dependency:

```bash
go get github.com/example/dependency
```

To update dependencies:

```bash
go get -u ./...
# Or for a specific dependency
go get -u github.com/example/dependency
```

Sources: [go.mod:5-30]()

## Pull Request Guidelines

When submitting pull requests to Katana:

1. **Branch from Dev**: Always branch from and target the `dev` branch
2. **Lint Your Code**: Ensure code passes linting checks
3. **Test Coverage**: Include tests for new functionality
4. **Descriptive PR**: Provide a clear description of changes
5. **Focused Changes**: Keep PRs focused on a single issue/feature

Sources: [.github/workflows/lint-test.yml:3-10]()

## Common Development Tasks

### Implementing a New URL Discovery Method

1. Add the URL extraction logic to `pkg/engine/parser`
2. Ensure proper URL filtering and validation
3. Add tests for the new extraction method
4. Update documentation

### Adding Support for New Output Format

1. Extend the output writer in `pkg/output`
2. Implement format-specific writer
3. Add option to select the new format
4. Add tests for the new format

### Modifying Browser Behavior

1. Update the browser handling code in `pkg/engine/hybrid`
2. Consider browser compatibility across platforms
3. Test with various configurations and websites
4. Document any new browser-specific options

Sources: [go.mod:1-151]()

## Code Quality Checks

Katana uses golangci-lint for code quality checks. Run it locally before submitting PRs:

```bash
golangci-lint run
```

The specific lint configuration used in CI is defined in the workflow file.

Sources: [.github/workflows/lint-test.yml:25-29]()

## Performance Considerations

When developing for Katana, keep these performance considerations in mind:

1. **Memory Usage**: Crawling can consume significant memory, especially with large sites
2. **Concurrency**: Properly manage goroutines to avoid resource exhaustion
3. **Rate Limiting**: Respect the rate limiting settings to avoid overloading targets
4. **Resource Cleanup**: Ensure all resources (connections, files, etc.) are properly closed

## Building for Distribution

To build Katana for distribution:

```bash
# For the current platform
cd cmd/katana
go build .

# For a specific platform (example: Linux)
GOOS=linux GOARCH=amd64 go build .
```

Sources: [.github/workflows/build-test.yml:32-34]()

## Troubleshooting Development Issues

Common development issues and their solutions:

| Issue | Solution |
|-------|----------|
| Build errors | Ensure Go 1.21+ is installed and GOPATH is correctly set |
| Test failures | Check if Chrome/Chromium is installed for headless browser tests |
| Linting errors | Run `golangci-lint run` locally to identify and fix issues |
| Dependency issues | Run `go mod tidy` to clean up and organize dependencies |

For additional troubleshooting information, see [Troubleshooting and FAQs](#11).

---


<!-- source: DeepWiki mcp.deepwiki.com · repo ibnaleem/gosearch · page 7 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This document provides essential information for developers who want to contribute to the GoSearch project. It covers the development environment setup, codebase structure, dependencies, and guidelines for contributing to the project. For information about using GoSearch as an end-user, see [GoSearch Overview](#1) and [Installation and Usage](#1.1).

## Development Environment Setup

To contribute to GoSearch, you'll need to set up a proper development environment:

1. Install Go version 1.24.1 or later
2. Clone the repository: `git clone https://github.com/ibnaleem/gosearch`
3. Install the required dependencies using `go get`

### Recommended Tools

The following tools are recommended for GoSearch development:

| Tool | Purpose |
|------|---------|
| Visual Studio Code or GoLand | Code editing with Go support |
| Go linter (e.g., golangci-lint) | Code quality checking |
| Git | Version control |

Sources: [go.mod:1-20]()

## Project Structure and Architecture

GoSearch follows a modular architecture where different functionalities are separated into distinct components. The following diagram illustrates the key code components and their relationships:

```mermaid
graph TD
    subgraph "GoSearch Code Structure"
        main["main.go (Entry Point)"]
        websiteSearch["Search Function"]
        apiIntegrations["External API Integrations"]
        domainSearch["Domain Search"]
        utils["Utility Functions"]
    end

    main --> websiteSearch
    main --> apiIntegrations
    main --> domainSearch
    
    websiteSearch --> utils
    apiIntegrations --> utils
    domainSearch --> utils

    subgraph "API Integration Components"
        hudsonrock["HudsonRock Function"]
        breachdir["BreachDirectory Function"]
        proxynova["ProxyNova Function"]
    end

    apiIntegrations --> hudsonrock
    apiIntegrations --> breachdir
    apiIntegrations --> proxynova

    subgraph "Website Search Components"
        reqErrorCode["MakeRequestWithErrorCode"]
        reqErrorMsg["MakeRequestWithErrorMsg"]
        reqProfilePresence["MakeRequestWithProfilePresence"]
        reqResponseURL["MakeRequestWithResponseURL"]
    end

    websiteSearch --> reqErrorCode
    websiteSearch --> reqErrorMsg
    websiteSearch --> reqProfilePresence
    websiteSearch --> reqResponseURL
```

The core functionality is divided into three main areas:
1. Website profile searching
2. External API integrations
3. Domain name checking

Each component is designed to operate concurrently using goroutines, which allows for efficient processing of multiple requests simultaneously.

Sources: [go.mod:1-20]()

## Development Workflow

The following diagram illustrates the recommended development workflow for contributing to GoSearch:

```mermaid
flowchart LR
    subgraph "Development Workflow"
        fork["Fork Repository"]
        clone["Clone Locally"]
        branch["Create Feature Branch"]
        develop["Implement Changes"]
        test["Run Tests"]
        commit["Commit Changes"]
        push["Push to Fork"]
        pr["Create Pull Request"]
    end

    fork --> clone
    clone --> branch
    branch --> develop
    develop --> test
    test -- "Tests Pass" --> commit
    test -- "Tests Fail" --> develop
    commit --> push
    push --> pr
```

When working on new features or bug fixes:

1. Always create a feature branch from the main branch
2. Write tests for your changes
3. Ensure all tests pass before submitting a pull request
4. Follow the Go coding standards and project conventions

Sources: [.gitignore:1-30]()

## Dependencies

GoSearch relies on several external libraries to provide its functionality. The following table lists the main dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| github.com/bytedance/sonic | v1.13.2 | High-performance JSON library |
| github.com/ibnaleem/gobreach | v0.0.0-20250116204935-7ddbbc80aa72 | BreachDirectory API client |
| github.com/inancgumus/screen | v0.0.0-20190314163918-06e984b86ed3 | Terminal screen manipulation |

The project also has several indirect dependencies listed in the `go.mod` file.

Sources: [go.mod:1-20](), [go.sum:1-45]()

## Contributing Guidelines

### Code Style and Standards

GoSearch follows standard Go coding conventions:

1. Use `gofmt` to format your code
2. Follow idiomatic Go practices
3. Write meaningful comments and documentation
4. Include tests for new functionality

### Pull Request Process

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Fork as "Personal Fork"
    participant CI as "CI/CD Pipeline"
    participant Main as "Main Repository"

    Dev->>Fork: Create feature branch
    Dev->>Fork: Implement changes
    Dev->>Fork: Commit and push
    Fork->>Main: Submit pull request
    Main->>CI: Trigger tests
    CI-->>Main: Return test results
    alt Tests Pass
        Main->>Main: Review process
        alt Approved
            Main->>Main: Merge PR
        else Needs Changes
            Main->>Dev: Request changes
            Dev->>Fork: Make changes
            Fork->>Main: Update PR
        end
    else Tests Fail
        Main->>Dev: Notify of failures
        Dev->>Fork: Fix issues
        Fork->>Main: Update PR
    end
```

1. Create a descriptive pull request explaining your changes
2. Ensure all tests pass
3. Request a code review from maintainers
4. Address any feedback before the PR is merged

### Issue Tracking

When contributing to GoSearch:

1. Check existing issues before creating a new one
2. Use issue templates if available
3. Link issues to pull requests when resolving them
4. Be descriptive when reporting bugs (environment, steps to reproduce, etc.)

Sources: [LICENSE:1-675]()

## License Information

GoSearch is licensed under the GNU General Public License v3.0 (GPLv3). This has important implications for contributors:

1. Your contributions will be subject to the same license
2. Derivative works must also be licensed under GPLv3
3. You must maintain copyright notices and license information in your contributions

For the full license terms, see the LICENSE file in the repository.

Sources: [LICENSE:1-675]()

## Testing

Testing is an essential part of the development process for GoSearch. The project uses Go's built-in testing framework.

### Running Tests

To run the tests:

```
go test ./...
```

For more information on testing GoSearch functionality, see [Testing GoSearch](#6).

Sources: [.gitignore:12-14]()

## Troubleshooting Common Development Issues

| Issue | Solution |
|-------|----------|
| API rate limiting | Use mock responses during development |
| Concurrent test failures | Ensure proper synchronization in test code |
| Dependency conflicts | Update to the latest versions in go.mod |
| Long-running tests | Use build tags to separate integration tests |

## Code Organization and Module Interaction

The following diagram shows how different code modules interact during execution:

```mermaid
graph TD
    subgraph "Code Entity Organization"
        main["main.go (Main Function)"]
        wg["waitgroup (Concurrency Control)"]
        data["data.json (Website Configs)"]
        
        subgraph "Request Functions"
            reqErr["MakeRequestWithErrorMsg"]
            reqStatus["MakeRequestWithErrorCode"]
            reqProfile["MakeRequestWithProfilePresence"]
            reqURL["MakeRequestWithResponseURL"]
        end
        
        subgraph "External Services"
            hudson["HudsonRock()"]
            breach["SearchBreachDirectory()"]
            proxy["SearchProxyNova()"]
        end
        
        subgraph "Domain Functions"
            domain["SearchDomains()"]
        end
        
        subgraph "Utilities"
            output["WriteToFile()"]
            unmarshal["UnmarshalJSON()"]
            build["BuildURL()"]
        end
    end
    
    main --> unmarshal
    unmarshal --> data
    
    main --> wg
    wg --> hudson
    wg --> breach
    wg --> proxy
    wg --> domain
    
    hudson --> output
    breach --> output
    proxy --> output
    domain --> output
    
    reqErr --> build
    reqStatus --> build
    reqProfile --> build
    reqURL --> build
```

This diagram maps directly to the code entities in the GoSearch repository, showing the relationships between different functions and modules.

Sources: [go.mod:1-20]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo xpzouying/xiaohongshu-mcp · page 8 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DONATIONS.md](DONATIONS.md)
- [README_EN.md](README_EN.md)
- [donate/DONATIONS2025.md](donate/DONATIONS2025.md)
- [middleware.go](middleware.go)

</details>



This page serves as the high-level guide for contributing to the `xiaohongshu-mcp` project. It outlines the developer workflow, coding standards, and the testing strategies used to maintain the reliability of the MCP server and its browser automation capabilities.

For detailed instructions on setting up your environment, see [Development Environment](#8.1). For specifics on test implementations, see [Testing](#8.2).

## Contributor Workflow and Standards

The project follows a strict set of guidelines to ensure code quality and maintainability. Contributors are expected to follow a feature-branch workflow and adhere to specific formatting and review policies.

### Key Development Rules
*   **Code Formatting**: All Go source files must be formatted using `gofmt` after modifications [CLAUDE.md:5-5](), [CONTRIBUTING.md:53-53]().
*   **Review Policy**: The project enforces a two-gate review process: first a local review by the developer, followed by a remote Pull Request (PR) review [CLAUDE.md:9-9]().
*   **Automation Constraints**: To keep the codebase maintainable, developers must use the `go-rod` API for browser automation. Large blocks of injected JavaScript are prohibited unless absolutely necessary [CLAUDE.md:15-16](), [CONTRIBUTING.md:41-45]().
*   **Clean Workspace**: Any temporary test scripts or build artifacts generated during development should be removed before submitting code [CLAUDE.md:6-6]().

### Development Process Bridge

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["Feature Request / Bug Fix"]
        Review["PR Review Process"]
    end

    subgraph "Code Entity Space"
        Branch["Feature Branch"]
        Gofmt["gofmt / go mod tidy"]
        GoRod["go-rod API Usage"]
        McpTool["mcp.AddTool()"]
    end

    UserReq --> Branch
    Branch --> GoRod
    GoRod --> Gofmt
    Gofmt --> McpTool
    McpTool --> Review

    Sources: [CLAUDE.md:1-16](), [CONTRIBUTING.md:9-13]()
```

For details, see [Development Environment](#8.1).

## Testing Strategy

The testing suite validates the system across three main dimensions: integration with the live Xiaohongshu platform, data structure integrity, and utility logic.

### Test Categories
*   **Integration Tests**: Validates real-world actions like content publishing against a live browser instance (e.g., `publish_test.go`).
*   **Data Validation**: Ensures that complex structures returned by the platform, such as the `Feed` and `NoteCard` models, are correctly parsed and populated (e.g., `feeds_test.go`).
*   **Unit Tests**: Focuses on isolated logic, such as the `ImageDownloader`'s ability to handle anti-hotlinking and generate valid filenames (e.g., `images_test.go`).

### Testing Infrastructure Bridge

```mermaid
graph LR
    subgraph "Platform Concepts"
        PublishAction["Publishing Content"]
        FeedList["Recommendation Feed"]
        ImgDownload["Image Handling"]
    end

    subgraph "Test Entities"
        PublishTest["publish_test.go"]
        FeedsTest["feeds_test.go"]
        ImagesTest["images_test.go"]
        Testify["github.com/stretchr/testify"]
    end

    PublishAction --> PublishTest
    FeedList --> FeedsTest
    ImgDownload --> ImagesTest
    
    PublishTest --> Testify
    FeedsTest --> Testify
    ImagesTest --> Testify

    Sources: [xiaohongshu/feeds_test.go:1-10](), [go.mod:11-11]()
```

For details, see [Testing](#8.2).

## Build and Artifact Management

The project uses standard Go modules and maintains a clean repository by ignoring environment-specific files and build outputs.

| Category | Managed Entities |
| :--- | :--- |
| **Dependencies** | `github.com/go-rod/rod`, `github.com/gin-gonic/gin`, `github.com/sirupsen/logrus` [go.mod:6-12]() |
| **Ignored Files** | `cookies.json`, `*.test`, `xiaohongshu-mcp` (binary), `data/` directory [.gitignore:14-35]() |
| **CI/CD** | Automated builds for macOS, Linux, and Windows (ARM64/AMD64) via GitHub Actions. |

Sources: [go.mod:1-50](), [.gitignore:1-39]()

---


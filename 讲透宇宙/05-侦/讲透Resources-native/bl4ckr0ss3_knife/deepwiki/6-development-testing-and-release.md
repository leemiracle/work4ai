<!-- source: DeepWiki mcp.deepwiki.com · repo bl4ckr0ss3/knife · page 6 Development, Testing and Release · fetched 2026-11-16 -->

# Development, Testing and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [src/api.rs](src/api.rs)
- [src/api/binary_summary.rs](src/api/binary_summary.rs)

</details>



This page provides a high-level overview of the development workflow, testing infrastructure, continuous integration/delivery (CI/CD) pipelines, and demo tooling for the `knife` codebase. It outlines how contributors can engage with the project, how code quality is maintained, and how releases and demonstrations are managed. Deeper technical details for each topic are covered in dedicated child pages.

## Contributor Workflow

Contributors are encouraged to submit bug reports, feature ideas, and pull requests. Before submitting a pull request, contributors should ensure their changes pass local checks for formatting, linting, and testing. The project maintains a clear layout for its source code, with `src/main.rs` handling CLI and TUI rendering, `src/model.rs` defining the format-neutral `Binary` model, `src/formats/` containing format-specific parsers, and `src/analysis/` housing the core analysis engine [CONTRIBUTING.md:19-26](). `knife` is designed as a static analyzer and must never execute the files it analyzes [CONTRIBUTING.md:30-31]().

## Testing

The `knife` project employs a comprehensive test suite to ensure correctness and robustness. This includes unit tests for new analysis logic, which are typically found within `#[cfg(test)]` modules in the `src/analysis/` directory [CONTRIBUTING.md:16-17](). The test suite covers various aspects of the application, from API boundaries to format-specific parsing and CLI interactions.

For details, see [Testing and Robustness](#6.1).

## CI/CD and Release Management

The project utilizes GitHub Actions for its continuous integration and delivery pipeline. This automates the process of testing, linting, and building releases across multiple operating systems. The CI workflow ensures that all pushed code and pull requests adhere to quality standards before being merged. Release builds are triggered by specific Git tags and artifacts are uploaded for distribution.

For details, see [CI, Release and Demo Assets](#6.2).

## Demo Tooling

To facilitate demonstrations and showcase `knife`'s capabilities, a set of specialized tools and scripts are provided. These tools enable recording interactive TUI sessions, rasterizing frames into visual assets, and managing demo-specific configurations.

For details, see [CI, Release and Demo Assets](#6.2).

### Development Workflow Diagram

```mermaid
graph TD
    A[Contributor] --> B{Code Changes};
    B --> C[Run Local Checks];
    C --> D{cargo fmt --check};
    C --> E{cargo clippy -- -D warnings};
    C --> F{cargo test};
    D & E & F -- Pass --> G[Create Pull Request];
    G --> H[GitHub Actions CI];
    H -- Test & Lint --> I{Build Release};
    I -- If Tagged --> J[Publish Release Artifacts];
    I -- Else --> K[Merge to main];

    subgraph Local Development
        C
        D
        E
        F
    end

    subgraph CI/CD Pipeline
        H
        I
        J
        K
    end
```
Sources:
- [CONTRIBUTING.md:10-14]()
- [.github/workflows/ci.yml:1-54]()

### Core Codebase Layout

```mermaid
graph TD
    A[src/main.rs] --> B[CLI and TUI Rendering];
    A --> C[src/model.rs];
    C --> D[Format-Neutral Binary Model];
    A --> E[src/formats/];
    E --> F[PE / ELF / Mach-O Parsing];
    A --> G[src/analysis/];
    G --> H[Analysis Engine];

    subgraph Core Components
        B
        D
        F
        H
    end
```
Sources:
- [CONTRIBUTING.md:21-26]()
- [src/api.rs:1-65]()
- [src/api/binary_summary.rs:1-208]()

---


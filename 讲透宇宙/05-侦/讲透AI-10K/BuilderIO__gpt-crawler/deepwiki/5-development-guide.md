<!-- source: DeepWiki mcp.deepwiki.com · repo BuilderIO/gpt-crawler · page 5 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [Dockerfile](Dockerfile)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document provides comprehensive information for developers who want to contribute to or modify the GPT Crawler codebase. It covers setting up a development environment, building and testing the project, and understanding the CI/CD pipeline and release process.

For information about using the crawler, refer to [Getting Started](#2) or [Basic Usage](#2.1).

## Project Setup

To set up the GPT Crawler project for development:

1. Ensure you have Node.js (version 16 or higher) installed on your system
2. Clone the repository from GitHub
3. Install dependencies:
   ```bash
   npm install
   ```
   This will also run the preinstall script which installs Playwright browser binaries automatically.

### Project Structure

The project follows a standard Node.js/TypeScript structure:

```
gpt-crawler/
├── .github/workflows/    # GitHub Actions workflow definitions
├── containerapp/         # Docker container application code
├── src/                  # Main source code
│   ├── cli.ts            # Command-line interface
│   ├── main.ts           # Main entry point
│   ├── server.ts         # API server
│   └── config.ts         # Configuration schema
├── config.ts             # Default configuration
├── Dockerfile            # Docker configuration
├── package.json          # NPM package definition
├── tsconfig.json         # TypeScript configuration
```

Sources: [package.json:1-60](), [tsconfig.json:1-16]()

## Build Process

The project is written in TypeScript and must be compiled to JavaScript before running:

```bash
npm run build
```

This runs the TypeScript compiler (`tsc`) which generates JavaScript files in the `dist/` directory according to the configuration in `tsconfig.json`.

The most important npm scripts for development include:

| Script | Description |
|--------|-------------|
| `npm run build` | Compiles TypeScript to JavaScript |
| `npm run start:dev` | Builds and runs the main crawler in development mode |
| `npm run start:cli` | Builds and runs the CLI version in development mode |
| `npm run start:server` | Builds and runs the API server in development mode |
| `npm run fmt` | Formats the code using Prettier |

Sources: [package.json:43-56](), [tsconfig.json:1-16]()

### Development Workflow

Below is the typical development workflow for contributing to the GPT Crawler project:

```mermaid
flowchart TD
    subgraph "Local Development"
        Clone["Clone Repository"] --> Install["npm install"]
        Install --> Build["npm run build"]
        Build --> RunDev["Run Development"]
        RunDev --> ModifyCode["Modify Code"]
        ModifyCode --> Build
    end
    
    subgraph "Contribution Process"
        ModifyCode --> CommitChanges["Commit Changes with\nConventional Commits"]
        CommitChanges --> CreatePR["Create Pull Request"]
        CreatePR --> CIChecks["CI Checks Run"]
        CIChecks --> PRReview["PR Review"]
        PRReview --> MergePR["Merge PR"]
    end
    
    subgraph "Release Process"
        MergePR --> SemanticRelease["semantic-release runs"]
        SemanticRelease --> BumpVersion["Version Bump"]
        BumpVersion --> UpdateChangelog["Update CHANGELOG.md"]
        UpdateChangelog --> CreateRelease["Create GitHub Release"]
        CreateRelease --> PublishNPM["Publish to npm"]
    end
```

Sources: [package.json:1-60](), [.github/workflows/pr.yml:1-58]()

## Testing

Currently, the project has limited formal testing infrastructure. The repository includes a placeholder test script:

```bash
npm run test
```

When adding new features or making changes:

1. Manually test your changes with different configurations
2. Run `npm run prettier:check` to ensure consistent code formatting
3. Build the project with `npm run build` to verify there are no TypeScript errors

Sources: [package.json:52]()

## CI/CD Pipeline

The project uses GitHub Actions for continuous integration and deployment. The main workflow is defined in `.github/workflows/pr.yml` and runs for every pull request.

### Pull Request Workflow

```mermaid
flowchart TD
    PR["Pull Request Created/Updated"] --> GHActions["GitHub Actions Triggered"]
    
    GHActions --> Build["build job\n- Setup Node.js\n- Install dependencies\n- Build project\n- Run tests"]
    GHActions --> StaticTests["static-tests job\n- Run Prettier check"]
    GHActions --> DockerBuild["build-docker job\n- Build Docker image"]
    GHActions --> SemanticPR["semantic-pr job\n- Validate PR title format"]
    
    Build --> PRChecks["All Checks Pass?"]
    StaticTests --> PRChecks
    DockerBuild --> PRChecks
    SemanticPR --> PRChecks
    
    PRChecks -->|"Yes"| ReadyForReview["Ready for Review"]
    PRChecks -->|"No"| FixIssues["Fix Issues"]
    FixIssues --> PR
```

Sources: [.github/workflows/pr.yml:1-58]()

## Release Process

The project uses `semantic-release` for managing releases with the following plugins:
- `@semantic-release/changelog`: Generates changelog files
- `@semantic-release/git`: Commits version changes back to the repository
- `@semantic-release/release-notes-generator`: Generates release notes

The workflow follows these steps:

1. Commit messages must follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:
   - `feat:` for new features (minor version bump)
   - `fix:` for bug fixes (patch version bump)
   - `BREAKING CHANGE:` for breaking changes (major version bump)

2. Pull request titles are validated to ensure they follow this convention

3. When merged to the main branch, `semantic-release` automatically:
   - Determines the next version based on commit types
   - Updates the `CHANGELOG.md` file
   - Creates a new GitHub release
   - Publishes the package to npm

Sources: [package.json:25-28](), [package.json:44](), [.github/workflows/pr.yml:51-57]()

## Docker Development

The project includes Docker support for containerized development and deployment:

1. Build the Docker image:
   ```bash
   docker build -t gpt-crawler .
   ```

2. Run the Docker container:
   ```bash
   docker run -it gpt-crawler
   ```

### Dockerfile Structure

The Dockerfile uses a multi-stage build process:

1. Builder stage:
   - Uses `apify/actor-node-playwright-chrome:18` as base image
   - Installs all dependencies
   - Builds the TypeScript code

2. Final stage:
   - Uses the same base image
   - Copies only the built files from the builder stage
   - Installs only production dependencies
   - Configures the runtime environment

This approach creates a smaller final image with only the required runtime components.

Sources: [Dockerfile:1-54]()

## Code Organization

The GPT Crawler project is organized around these key components:

```mermaid
flowchart TD
    subgraph "Entry Points"
        Main["main.ts\nDirect crawler execution"]
        CLI["cli.ts\nCommand-line interface"]
        Server["server.ts\nREST API server"]
    end
    
    subgraph "Core Components"
        Config["config.ts\nConfiguration schema"]
        Core["GPTCrawlerCore\nCrawler implementation"]
        Storage["Dataset storage"]
        Writer["Output writer"]
    end
    
    subgraph "External Dependencies"
        Playwright["Playwright\nBrowser automation"]
        Crawlee["Crawlee\nCrawling framework"]
    end
    
    Main --> Core
    CLI --> Core
    Server --> Core
    
    Core --> Config
    Core --> Storage
    Core --> Writer
    Core --> Crawlee
    Crawlee --> Playwright
```

Sources: [package.json:8-23](), [tsconfig.json:14]()

## Code Formatting and Style

The project uses Prettier for code formatting:

1. Format your code before committing:
   ```bash
   npm run fmt
   ```

2. Verify formatting:
   ```bash
   npm run prettier:check
   ```

The project also uses Husky for Git hooks, which is set up during the `prepare` script to enforce coding standards.

Sources: [package.json:54-56](), [package.json:36]()

---


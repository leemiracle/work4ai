<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · page 10 Development & Testing · fetched 2026-11-19 -->

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PR_TITLE_GUIDE.md](.github/PR_TITLE_GUIDE.md)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/pr-checks-run.yml](.github/workflows/pr-checks-run.yml)
- [.github/workflows/pr-checks.yml](.github/workflows/pr-checks.yml)

</details>



## Purpose and Scope

This page provides a comprehensive guide for developers contributing to NOFX. It covers the development environment setup, testing infrastructure, CI/CD pipelines, and development workflow. For details on environment variables and database setup, see [Authentication & User Management](#2.3). For production deployment options, see [Installation & Deployment](#2.1).

## Testing Architecture Overview

NOFX employs a comprehensive testing strategy spanning both backend and frontend components, with automated CI/CD pipelines ensuring code quality.

```mermaid
graph TB
    subgraph "Development Workflow"
        Dev["Developer"]
        LocalTest["Local Testing"]
        Commit["Git Commit/Push"]
    end
    
    subgraph "Backend Testing"
        GoTest["go test"]
        BackendTests["Backend Test Suites"]
        CoverageGen["Coverage Generation"]
    end
    
    subgraph "Frontend Testing"
        Vitest["Vitest Runner"]
        FrontendTests["Frontend Test Suites"]
        JSDOM["jsdom Environment"]
        RTL["@testing-library/react"]
    end
    
    subgraph "CI/CD Pipeline"
        GHA["GitHub Actions"]
        BackendJob["backend-checks job"]
        FrontendJob["frontend-checks job"]
        PRChecks["pr-checks.yml"]
    end
    
    subgraph "Test Utilities"
        Makefile["Makefile Commands"]
        PackageJSON["web/package.json Scripts"]
        SetupFiles["web/src/test/setup.ts"]
    end
    
    Dev --> LocalTest
    LocalTest --> Makefile
    LocalTest --> PackageJSON
    
    Makefile --> GoTest
    Makefile --> Vitest
    
    GoTest --> BackendTests
    GoTest --> CoverageGen
    
    Vitest --> FrontendTests
    Vitest --> JSDOM
    FrontendTests --> RTL
    FrontendTests --> SetupFiles
    
    Commit --> GHA
    GHA --> BackendJob
    GHA --> FrontendJob
    GHA --> PRChecks
    
    BackendJob --> GoTest
    FrontendJob --> Vitest
```

**Sources:** [Makefile:1-153](), [.github/workflows/test.yml:1-55](), [web/vitest.config.ts:1-12](), [web/package.json:1-73]()

### Testing Stack

| Component | Backend | Frontend |
|-----------|---------|----------|
| **Test Runner** | `go test` | `vitest` [web/package.json:62]() |
| **Assertions** | Standard `testing` package | `@testing-library/jest-dom` [web/package.json:40]() |
| **Environment** | Native Go | `jsdom` [web/vitest.config.ts:8]() |
| **Testing Library** | Standard library | `@testing-library/react` [web/package.json:41]() |
| **CI/CD** | GitHub Actions | GitHub Actions |

**Sources:** [web/package.json:38-63](), [.github/workflows/test.yml:1-55](), [web/vitest.config.ts:1-12]()

## Development Environment Setup

For a detailed step-by-step guide on setting up your local environment, IDE configuration, and toolchains, see [Development Environment & Contribution Workflow](#10.1).

### Prerequisites

The following tools are required for NOFX development:

| Tool | Version | Purpose |
|------|---------|---------|
| **Go** | 1.21+ | Backend runtime [.github/workflows/pr-checks.yml:182]() |
| **Node.js** | 18+ | Frontend build tooling [.github/workflows/pr-checks-run.yml:110]() |
| **npm** | Latest | Package management |
| **Git** | Latest | Version control |

**Sources:** [.github/workflows/test.yml:22,46](), [.github/workflows/pr-checks.yml:182](), [.github/workflows/pr-checks-run.yml:110]()

### Initial Setup

1.  **Clone Repository:**
    ```bash
    git clone https://github.com/NoFxAiOS/nofx.git
    cd nofx
    ```

2.  **Install Backend Dependencies:**
    ```bash
    make deps
    # or
    go mod download
    ```

3.  **Install Frontend Dependencies:**
    ```bash
    make deps-frontend
    # or
    cd web && npm install
    ```

**Sources:** [Makefile:137-153]()

## Backend Testing

For details on writing backend tests, using mocks, and analyzing coverage, see [Backend Testing](#10.2).

### Running Backend Tests

**Run All Backend Tests:**
```bash
make test-backend
# or
go test -v ./...
```

**Generate Coverage Report:**
```bash
make test-coverage
# or
go test -coverprofile=coverage.out ./...
go tool cover -html=coverage.out -o coverage.html
```

**Sources:** [Makefile:36-50](), [.github/workflows/test.yml:27-32]()

## Frontend Testing

For details on Vitest configuration, component testing patterns, and API mocking, see [Frontend Testing](#10.3).

### Vitest Configuration

The frontend uses Vitest configured with `jsdom` for a browser-like testing environment [web/vitest.config.ts:1-12](). Global setup, including a `localStorageMock` utility, is handled in [web/src/test/setup.ts:1-32]().

### Running Frontend Tests

**Run All Frontend Tests:**
```bash
make test-frontend
# or
cd web && npm run test
```

**Sources:** [Makefile:41-43](), [web/package.json:14]()

## CI/CD Pipelines

For details on automated workflows, branch protection, and deployment automation, see [CI/CD Pipelines](#10.4).

### GitHub Actions Workflows

NOFX utilizes a multi-layered workflow strategy to ensure code quality while safely handling contributions from forks [ .github/workflows/README.md:24-110 ]():

| Workflow | Purpose | Trigger |
|----------|---------|---------|
| `test.yml` | Core functional testing | Push/PR to `main`, `dev` [.github/workflows/test.yml:3-7]() |
| `pr-checks.yml` | Strict format & size validation | Pull Requests [.github/workflows/pr-checks.yml:3-8]() |
| `pr-checks-run.yml` | Advisory checks (read-only) for forks | Pull Requests [.github/workflows/pr-checks-run.yml:11-14]() |
| `pr-checks-comment.yml` | Results reporting for forks | `workflow_run` completion [.github/workflows/pr-checks-comment.yml:11-13]() |

**Sources:** [.github/workflows/test.yml:1-55](), [.github/workflows/pr-checks.yml:1-210](), [.github/workflows/README.md:24-110]()

### PR Quality Enforcement

The system checks for **Conventional Commits** format in PR titles (e.g., `feat(trader): description`) [ .github/workflows/pr-checks.yml:32-61 ](). Automated checks also label PRs by size:
*   **Small**: < 300 lines [ .github/workflows/pr-checks.yml:131-133 ]()
*   **Medium**: < 1000 lines [ .github/workflows/pr-checks.yml:134-136 ]()
*   **Large**: > 1000 lines [ .github/workflows/pr-checks.yml:137-140 ]()

**Sources:** [.github/workflows/pr-checks.yml:115-167]()

### PR Title Guide

The project follows a recommended Conventional Commits format for PR titles to maintain consistency and enable automated changelog generation. While not mandatory, adhering to this format is encouraged. The `pr-checks.yml` workflow uses `amannn/action-semantic-pull-request@v5` to validate PR titles against defined types and scopes [ .github/workflows/pr-checks.yml:28-61 ](). If a PR title doesn't follow the format, an automated comment is posted with suggestions, but it does not block the PR from being merged [ .github/workflows/pr-checks.yml:64-113 ]().

#### PR Title Format Diagram
```mermaid
graph TD
    A[PR Title] --> B{Matches "type(scope): description"?};
    B -- Yes --> C[✅ Valid Title];
    B -- No --> D[⚠️ Invalid Title];
    D --> E[Automated Comment Posted];
    E --> F[PR Not Blocked];
    F --> G[Review & Merge Possible];

    subgraph "Conventional Commits"
        type[Type: feat, fix, docs, style, refactor, perf, test, chore, ci, security, build]
        scope[Scope: exchange, trader, ai, api, ui, frontend, backend, security, deps, workflow, github, actions, config, docker, build, release]
        description[Description: present tense, lowercase, no period]
    end

    B -- No --> type;
    B -- No --> scope;
    B -- No --> description;
```
**Sources:** [.github/PR_TITLE_GUIDE.md:1-252](), [.github/workflows/pr-checks.yml:28-61]()

## Makefile Command Reference

The [Makefile:1-153]() provides a unified interface for development tasks.

| Command | Action |
|---------|--------|
| `make test` | Run all tests (Backend + Frontend) [ Makefile:27-33 ]() |
| `make build` | Compile backend binary [ Makefile:57-60 ]() |
| `make run` | Start backend development server [ Makefile:73-75 ]() |
| `make fmt` | Format Go code [ Makefile:83-86 ]() |
| `make docker-up` | Launch system via Docker Compose [ Makefile:117-120 ]() |

**Sources:** [Makefile:1-153]()

---


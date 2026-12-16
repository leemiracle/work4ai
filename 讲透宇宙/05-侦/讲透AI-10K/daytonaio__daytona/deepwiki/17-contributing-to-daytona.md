<!-- source: DeepWiki mcp.deepwiki.com · repo daytonaio/daytona · page 17 Contributing to Daytona · fetched 2026-11-19 -->

# Contributing to Daytona

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.build.json](.devcontainer/devcontainer.build.json)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/actions/install-gh-cli/action.yml](.github/actions/install-gh-cli/action.yml)
- [.github/actions/setup-toolchain/action.yml](.github/actions/setup-toolchain/action.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build_devcontainer.yaml](.github/workflows/build_devcontainer.yaml)
- [.github/workflows/default_image_publish.yaml](.github/workflows/default_image_publish.yaml)
- [.github/workflows/e2e_pr_tests.yaml](.github/workflows/e2e_pr_tests.yaml)
- [.github/workflows/pr_checks.yaml](.github/workflows/pr_checks.yaml)
- [.github/workflows/pr_docker_build.yaml](.github/workflows/pr_docker_build.yaml)
- [.github/workflows/prepare-release.yaml](.github/workflows/prepare-release.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/sdk_publish.yaml](.github/workflows/sdk_publish.yaml)
- [.github/workflows/translate.yaml](.github/workflows/translate.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [PREPARING_YOUR_CHANGES.md](PREPARING_YOUR_CHANGES.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [libs/sdk-python/README.md](libs/sdk-python/README.md)
- [libs/sdk-ruby/LICENSE](libs/sdk-ruby/LICENSE)
- [libs/sdk-ruby/README.md](libs/sdk-ruby/README.md)
- [libs/sdk-typescript/README.md](libs/sdk-typescript/README.md)
- [libs/sdk-typescript/package.json](libs/sdk-typescript/package.json)
- [tsconfig.base.json](tsconfig.base.json)

</details>



This document provides an overview of how to contribute to the Daytona project, including guidelines for submitting feedback, participating in the community, and contributing code. It outlines the code contribution workflow, coding conventions, and legal requirements for contributors.

For detailed information on specific aspects of contributing:
- Development environment setup and tooling: see [Development Environment Setup](#17.1)
- Detailed code contribution workflow and PR process: see [Code Contribution Workflow](#17.2)
- Monorepo structure, naming conventions, and coding standards: see [Project Structure and Conventions](#17.3)
- CI/CD pipeline and release automation: see [Release and Build Process](#17.4)

## Ways to Contribute

The Daytona team welcomes various forms of contribution beyond code:

### Provide Feedback

Submit a GitHub issue when you encounter:
- Feature requests or enhancements that improve utility or usability.
- Crashes or bugs requiring restart to resolve.
- Unrecoverable errors causing sandbox integrity problems or data loss.

Before creating an issue, verify that a similar issue does not already exist [CONTRIBUTING.md:30-30]().

**Sources:** [CONTRIBUTING.md:22-32]()

### Participate in the Community

Engage with the Daytona community through:
- Helping users on Daytona Community Slack (`https://go.daytona.io/slack`) [CONTRIBUTING.md:38-38]().
- Improving documentation at `github.com/daytonaio/docs` [CONTRIBUTING.md:39-39]().
- Participating in development and DevOps discussions.
- Authoring and sharing Daytona plugins or dev container examples [CONTRIBUTING.md:41-42]().

**Sources:** [CONTRIBUTING.md:34-43]()

### Support the Project

Non-code contributions include:
- Starring the GitHub repository [CONTRIBUTING.md:9-9]().
- Sharing about Daytona on social media [CONTRIBUTING.md:10-10]().
- Contributing to documentation [CONTRIBUTING.md:11-11]().
- Referencing Daytona in project READMEs [CONTRIBUTING.md:12-12]().

**Sources:** [CONTRIBUTING.md:6-14]()

## Code of Conduct

All participants must adhere to the Daytona Code of Conduct. Report unacceptable behavior to `info@daytona.io` [CONTRIBUTING.md:20-20]().

**Sources:** [CONTRIBUTING.md:15-21]()

## Code Contribution Overview

### Contribution Workflow

```mermaid
flowchart TD
    Start["Contributor<br/>Idea/Bug"]
    Discuss["Discuss on Slack<br/>or GitHub Issue"]
    Fork["Fork Repository<br/>github.com/daytonaio/daytona"]
    DevEnv["Setup Dev Environment<br/>setup-toolchain action"]
    Issue["Create/Reference<br/>GitHub Issue"]
    Code["Make Changes<br/>with DCO signoff"]
    
    GenDocs["Update CLI Docs<br/>update-cli-reference.js"]
    GenAPI["Generate API Client<br/>yarn generate:api-client"]
    Lint["Run Linter<br/>golangci-lint run"]
    
    Commit["Squash to Single Commit<br/>git rebase -i"]
    PR["Create Pull Request<br/>or Draft PR"]
    Review["Team Review<br/>(3 business days)"]
    
    Changes{"Changes<br/>Requested?"}
    Ready["Mark Ready for Review"]
    Approve["Approval"]
    CI["CI Tests Run<br/>pr_checks.yaml"]
    Merge["Merge to main<br/>Auto-release created"]
    
    Start --> Discuss
    Discuss --> Fork
    Fork --> DevEnv
    DevEnv --> Issue
    Issue --> Code
    
    Code --> GenDocs
    GenDocs --> GenAPI
    GenAPI --> Lint
    Lint --> Commit
    Commit --> PR
    
    PR --> Review
    Review --> Changes
    Changes -->|Yes| Code
    Changes -->|No| Ready
    Ready --> Approve
    Approve --> CI
    CI --> Merge
```

**Diagram: Code Contribution Workflow**

All code contributions follow this process:
1. Discuss proposed changes on Slack or in a GitHub issue [CONTRIBUTING.md:52-52]().
2. Fork the repository and configure development environment [CONTRIBUTING.md:62-62]().
3. Create or reference a GitHub issue [CONTRIBUTING.md:63-63]().
4. Make changes with proper DCO signoff [CONTRIBUTING.md:65-65]().
5. Generate updated documentation and API clients as needed [CONTRIBUTING.md:66-67]().
6. Ensure no linting errors [CONTRIBUTING.md:69-69]().
7. Squash commits and create pull request [CONTRIBUTING.md:70-70]().
8. Address review feedback and mark PR ready for final review [CONTRIBUTING.md:73-73]().
9. Pass CI checks defined in `.github/workflows/pr_checks.yaml` and merge to `main` [CONTRIBUTING.md:75-75]().

**Sources:** [CONTRIBUTING.md:56-76](), [.github/workflows/pr_checks.yaml:1-7]()

### Pre-Commit Requirements

Before submitting a pull request, ensure the following tools and scripts are run to keep the monorepo in sync:

| Requirement | Command/Action | Description |
|-------------|----------------|-------------|
| **CLI Documentation** | `node tools/update-cli-reference.js --local` | Update CLI reference docs in `apps/docs` [.github/workflows/pr_checks.yaml:64-64]() |
| **API Client** | `yarn generate:api-client` | Regenerate multi-language API clients [.github/workflows/pr_checks.yaml:171-171]() |
| **Linting** | `golangci-lint run` | No linting errors in Go code [CONTRIBUTING.md:69-69]() |
| **Go Workspace** | `go work sync` | Sync Go module dependencies [.github/workflows/pr_checks.yaml:37-37]() |
| **DCO Signoff** | `git commit --signoff` | All commits must include DCO signoff [CONTRIBUTING.md:65-65]() |

**Sources:** [CONTRIBUTING.md:64-69](), [.github/workflows/pr_checks.yaml:35-177]()

## Development Environment Architecture

```mermaid
graph TD
    subgraph Toolchain["Toolchain Setup<br/>.github/actions/setup-toolchain"]
        Go["Go 1.23+<br/>go.work"]
        Node["Node.js 22<br/>Yarn 4+"]
        Python["Python 3.12<br/>Poetry 2.1.3"]
        Ruby["Ruby 3.4.5"]
        Java["Java 21<br/>Temurin"]
    end

    subgraph BuildTools["Build & Generate"]
        Swag["swag CLI<br/>OpenAPI spec generator"]
        OpenAPI["openapi-generator-cli<br/>Client generation"]
        NX["NX Cloud<br/>Build orchestration"]
    end

    subgraph CI_CD["CI/CD Workflows"]
        PR_Checks["pr_checks.yaml<br/>Lint, Format, Test"]
        E2E["e2e_pr_tests.yaml<br/>Sandbox Lifecycle"]
        Release["release.yaml<br/>Production Build"]
        SDK_Publish["sdk_publish.yaml<br/>SDK Publishing"]
        Default_Image_Publish["default_image_publish.yaml<br/>Default Sandbox Images"]
    end

    subgraph Artifacts["Release Artifacts"]
        Runner["daytona-runner<br/>.deb / binary"]
        CLI["daytona-cli<br/>Cross-platform binaries"]
        SDKs["SDKs<br/>NPM, PyPI, RubyGems, Maven"]
        Sandbox_Images["daytonaio/sandbox<br/>Docker Images"]
    end

    Toolchain --> BuildTools
    BuildTools --> CI_CD
    CI_CD --> Artifacts
```

**Diagram: Tooling and CI/CD Architecture**

Daytona uses a multi-language toolchain managed by NX. The setup involves:
- **Go Workspace**: Orchestrated via `go.work` for `apps/daemon`, `apps/runner`, and `apps/cli` [.github/actions/setup-toolchain/action.yml:57-57]().
- **Node/Yarn**: Primary package manager for `apps/api`, `apps/dashboard`, and `libs/sdk-typescript` [.github/actions/setup-toolchain/action.yml:84-88]().
- **Poetry**: Manages Python environments and `libs/sdk-python` [.github/actions/setup-toolchain/action.yml:102-102]().
- **NX**: Handles build dependencies, caching, and task execution across the monorepo [nx.json:1-102]().

For details on setting up your local development environment, see [Development Environment Setup](#17.1).

**Sources:** [.github/actions/setup-toolchain/action.yml:1-148](), [nx.json:1-102](), [.github/workflows/release.yaml:145-163]()

## Coding Conventions

### API and Service Method Naming

Follow these conventions for consistency across the codebase:

1. **Avoid model names in service methods**: Use `Create` instead of `CreateSandbox` [CONTRIBUTING.md:89-89]().
2. **Use appropriate verbs in UI**: Use `Create API Key` instead of `Generate API Key` [CONTRIBUTING.md:91-91]().
3. **HTTP Method to Service Method Mapping** [CONTRIBUTING.md:94-99]():

| HTTP Method | Controller / Service / Store Method |
|-------------|-------------------------------------|
| `POST` | `Create` or `Update` |
| `DELETE` | `Delete` |
| `PUT` | `Save` |
| `GET` | `Find` or `List` |

For more details on project structure and coding standards, see [Project Structure and Conventions](#17.3).

**Sources:** [CONTRIBUTING.md:79-99]()

## Developer Certificate of Origin (DCO)

### DCO Requirement

All contributions must be signed off with the Developer Certificate of Origin (DCO) v1.1. This certifies that you have the legal right to contribute the code [CONTRIBUTING.md:65-65]().

Sign all commits using the `--signoff` flag:
```bash
git commit --signoff --message "This is the commit message"
```

For more information on the DCO and commit message guidelines, see [Code Contribution Workflow](#17.2).

**Sources:** [CONTRIBUTING.md:65-65]()

## Release and Build Process

Every merge to `main` triggers an automated release process:
1. **Preparation**: The `prepare-release.yaml` workflow creates a release branch and bumps versions [.github/workflows/prepare-release.yaml:49-67]().
2. **Publishing**: The `release.yaml` workflow tags Go modules, runs `nx release`, and builds production binaries for the CLI, Runner, and Daemon [.github/workflows/release.yaml:58-100]().
3. **Distribution**: Binaries for the CLI and Runner are uploaded to GitHub Release assets [.github/workflows/release.yaml:165-185](). SDKs are published to NPM, PyPI, RubyGems, and Maven via the `sdk_publish.yaml` workflow [.github/workflows/sdk_publish.yaml:86-89](). Default sandbox Docker images are built and pushed by `default_image_publish.yaml` [.github/workflows/default_image_publish.yaml:68-120]().

For comprehensive details on the CI/CD pipeline, Docker builds, SDK publishing, and release automation, see [Release and Build Process](#17.4).

**Sources:** [.github/workflows/release.yaml:1-184](), [.github/workflows/sdk_publish.yaml:1-89](), [.github/workflows/prepare-release.yaml:1-67](), [.github/workflows/default_image_publish.yaml:1-200]()

---


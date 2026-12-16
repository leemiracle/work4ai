<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTNextWeb/NextChat · page 9 Infrastructure & CI/CD · fetched 2026-11-19 -->

# Infrastructure & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/app.yml](.github/workflows/app.yml)
- [.github/workflows/deploy_preview.yml](.github/workflows/deploy_preview.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/remove_deploy_preview.yml](.github/workflows/remove_deploy_preview.yml)
- [.github/workflows/sync.yml](.github/workflows/sync.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [scripts/delete-deployment-preview.sh](scripts/delete-deployment-preview.sh)

</details>



This section documents the development infrastructure, automated pipelines, and testing frameworks that support the NextChat lifecycle. The project utilizes GitHub Actions for continuous integration, automated cross-platform builds, and deployment orchestration.

## CI/CD Pipeline Overview

NextChat employs a comprehensive suite of GitHub Actions to automate everything from code quality checks to multi-platform distribution. The infrastructure handles three primary distribution channels: Web (Vercel), Docker, and Desktop (Tauri).

### Workflow Architecture

The following diagram illustrates how code changes trigger various infrastructure components:

**Pipeline Execution Flow**
```mermaid
graph TD
    "PR_Event"["Pull Request"] --> "Test_WF"["Run Tests (.github/workflows/test.yml)"]
    "PR_Event" --> "Preview_WF"["Vercel Preview (.github/workflows/deploy_preview.yml)"]
    
    "Main_Push"["Push to Main"] --> "Test_WF"
    
    "Release_Event"["Release Published"] --> "Docker_WF"["Docker Publish (.github/workflows/docker.yml)"]
    "Release_Event" --> "App_WF"["Tauri App Build (.github/workflows/app.yml)"]
    
    "Schedule"["Daily Schedule"] --> "Sync_WF"["Upstream Sync (.github/workflows/sync.yml)"]

    subgraph "Verification"
        "Test_WF" --> "Jest"["yarn test:ci"]
    end

    subgraph "Artifacts"
        "Docker_WF" --> "DockerHub"["yidadaa/chatgpt-next-web"]
        "App_WF" --> "GitHub_Release"["Binary Assets (dmg, exe, deb)"]
    end
```
**Sources:** [.github/workflows/test.yml:1-12](), [.github/workflows/deploy_preview.yml:1-6](), [.github/workflows/docker.yml:1-6](), [.github/workflows/app.yml:1-6](), [.github/workflows/sync.yml:1-9]()

## GitHub Actions & Workflows

The automation suite is divided into operational workflows (syncing and translating) and deployment workflows (building and shipping).

*   **Preview Deployments**: Triggered on `pull_request_target`, this workflow uses the Vercel CLI to create isolated environments for feature testing [.github/workflows/deploy_preview.yml:40-75]().
*   **Cleanup**: When a PR is closed, `scripts/delete-deployment-preview.sh` is invoked to prune orphaned Vercel deployments [scripts/delete-deployment-preview.sh:6-34]().
*   **Multi-Arch Docker**: Builds and pushes images for both `linux/amd64` and `linux/arm64` to Docker Hub [.github/workflows/docker.yml:42-49]().
*   **Desktop Releases**: A matrix-based build system that compiles the Tauri application for macOS (Universal), Windows (x64), and Linux (x64) [.github/workflows/app.yml:39-52]().
*   **Upstream Sync**: A specialized workflow for forks that automatically pulls the latest changes from the main `ChatGPTNextWeb/ChatGPT-Next-Web` repository [.github/workflows/sync.yml:23-30]().

For details, see [GitHub Actions & Workflows](#9.1).

**Sources:** [.github/workflows/deploy_preview.yml:4-6](), [.github/workflows/app.yml:41-51](), [.github/workflows/docker.yml:46-46](), [.github/workflows/sync.yml:27-29](), [scripts/delete-deployment-preview.sh:10-14]()

## Testing Infrastructure

NextChat uses **Jest** as its primary testing engine. The test suite is designed to validate critical logic such as model configuration, API provider compatibility, and vision capability detection.

**Test Execution Context**
```mermaid
graph LR
    "yarn_test_ci"["yarn test:ci"] --> "Jest_Runner"["Jest"]
    "Jest_Runner" --> "Model_Tests"["Model Availability Tests"]
    "Jest_Runner" --> "Provider_Tests"["Provider Logic Tests"]
    "Jest_Runner" --> "Vision_Tests"["Vision Model Checker"]
    
    subgraph "Environment"
        "Node_18"["Node.js 18"]
        "Yarn_Cache"["Yarn Cache"]
    end
    "Jest_Runner" -.-> "Node_18"
```
**Sources:** [.github/workflows/test.yml:21-39]()

The testing environment is standardized in the `test.yml` workflow, ensuring consistency between local development and CI by using Node.js 18 and cached `node_modules` [.github/workflows/test.yml:21-34](). Tests are executed via the `yarn test:ci` command [.github/workflows/test.yml:39-39]().

For details, see [Testing](#9.2).

**Sources:** [.github/workflows/test.yml:24-24](), [.github/workflows/test.yml:31-31](), [.github/workflows/test.yml:39-39]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo ToolJet/ToolJet · page 5 CI/CD and Testing · fetched 2026-11-13 -->

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build-slack-payload.js](.github/scripts/build-slack-payload.js)
- [.github/workflows/code-coverage.yml](.github/workflows/code-coverage.yml)
- [.github/workflows/cypress-appbuilder.yml](.github/workflows/cypress-appbuilder.yml)
- [.github/workflows/cypress-marketplace.yml](.github/workflows/cypress-marketplace.yml)
- [.github/workflows/cypress-platform.yml](.github/workflows/cypress-platform.yml)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [.github/workflows/merging-pr.yml](.github/workflows/merging-pr.yml)
- [.github/workflows/packer-build.yml](.github/workflows/packer-build.yml)
- [.github/workflows/release-automation.yml](.github/workflows/release-automation.yml)
- [cypress-tests/.suite-fix/STATUS.md](cypress-tests/.suite-fix/STATUS.md)
- [cypress-tests/cy-ci-run.js](cypress-tests/cy-ci-run.js)
- [cypress-tests/cypress/constants/selectors/datePicker.js](cypress-tests/cypress/constants/selectors/datePicker.js)
- [cypress-tests/cypress/plugins/index.js](cypress-tests/cypress/plugins/index.js)
- [deploy/ec2/ee/.env](deploy/ec2/ee/.env)
- [deploy/ec2/ee/nest.service](deploy/ec2/ee/nest.service)
- [deploy/ec2/ee/setup_app](deploy/ec2/ee/setup_app)
- [deploy/ec2/ee/setup_machine.sh](deploy/ec2/ee/setup_machine.sh)
- [deploy/ec2/ee/tooljet_ubuntu_focal.pkr.hcl](deploy/ec2/ee/tooljet_ubuntu_focal.pkr.hcl)
- [deploy/ec2/ee/variables.pkr.hcl](deploy/ec2/ee/variables.pkr.hcl)
- [docker/postgrest.render.Dockerfile](docker/postgrest.render.Dockerfile)

</details>



This document provides a comprehensive guide to the continuous integration, continuous deployment, and testing infrastructure in the ToolJet codebase. It covers the GitHub Actions workflows, automated testing frameworks, and deployment strategies used to ensure code quality and streamline the release process.

## CI/CD Pipeline Overview

ToolJet implements a robust CI/CD pipeline that automates testing, building, and deploying the application across Community (CE) and Enterprise (EE) editions. The pipeline is primarily built using GitHub Actions, leveraging matrix strategies to handle multiple editions and configurations.

```mermaid
graph TD
    subgraph "Triggers"
        PR["Pull Request Labeled"]
        Release["Release Published"]
        Manual["Workflow Dispatch"]
    end

    subgraph "CI/CD Orchestration (GitHub Actions)"
        CI["ci.yml"]
        Cypress["cypress-platform.yml<br/>cypress-appbuilder.yml<br/>cypress-marketplace.yml"]
        DockerRel["docker-release.yml"]
        Packer["packer-build.yml"]
    end

    subgraph "Test Suites"
        Lint["Linting"]
        Jest["Jest Unit Tests"]
        CypressRun["Cypress E2E"]
    end

    subgraph "Artifacts & Deployments"
        DockerHub["Docker Hub Images"]
        AWS_AMI["AWS AMI (Packer)"]
        Render["Render Preview Apps"]
    end

    PR --> CI
    PR --> Cypress
    CI --> Lint
    CI --> Jest
    Cypress --> CypressRun
    Release --> DockerRel
    Release --> Packer
    DockerRel --> DockerHub
    Packer --> AWS_AMI
```

Sources:
- [.github/workflows/cypress-platform.yml:5-8]()
- [.github/workflows/docker-release.yml:3-5]()
- [.github/workflows/packer-build.yml:3-8]()

## GitHub Actions Workflows

ToolJet uses specialized workflows to manage the lifecycle of code from pull request to production release.

### CI and Linting
The core CI process handles environment setup, dependency installation, and building core components. It enforces code standards across the `frontend`, `server`, and `plugins` packages.
- For details, see [GitHub Actions Workflows](#5.2).

### Cypress E2E Test Orchestration
End-to-end testing is split into three primary workflows to allow parallel execution and targeted testing based on PR labels:
- **Cypress Platform**: Validates core workspace, user management, and Git Sync features [[.github/workflows/cypress-platform.yml:21-28]()].
- **Cypress AppBuilder**: Focuses on the drag-and-drop editor and widget functionality [[.github/workflows/cypress-appbuilder.yml:20-24]()].
- **Cypress Marketplace**: Validates plugin installation and marketplace operations [[.github/workflows/cypress-marketplace.yml:20-24]()].

### Release and Infrastructure
- **Docker Release**: Automates the building of production-ready images for CE, EE, and Cloud editions, pushing them to Docker Hub upon a new release [[.github/workflows/docker-release.yml:8-166]()].
- **Packer Build**: Generates AWS AMIs for ToolJet Enterprise using Packer templates [[deploy/ec2/ee/tooljet_ubuntu_focal.pkr.hcl:1-91]()]. It extracts version information to determine if a patch release is AMI-eligible [[.github/workflows/packer-build.yml:29-46]()].
- **Submodule Management**: The `merging-pr.yml` workflow automates the synchronization of EE submodules (`frontend/ee` and `server/ee`) when base PRs are merged [[.github/workflows/merging-pr.yml:1-125]()].

Sources:
- [.github/workflows/cypress-platform.yml:21-42]()
- [.github/workflows/packer-build.yml:29-46]()
- [.github/workflows/merging-pr.yml:54-62]()

## Testing Framework

ToolJet employs a multi-layered testing strategy ranging from unit tests to complex E2E scenarios.

### Cypress E2E Framework
The E2E suite is the primary gatekeeper for functional regressions. It uses a custom Docker-based setup (`cypress-lts.Dockerfile`) to ensure a consistent environment [[.github/workflows/cypress-platform.yml:117-117]()].
- **Custom Orchestration**: The `cy-ci-run.js` script manages the execution of Cypress tests in CI environments.
- **Reporting**: Results are aggregated into a Slack notification payload using `build-slack-payload.js`, which provides a breakdown by browser and test status [[.github/scripts/build-slack-payload.js:1-188]()].
- For details, see [Cypress E2E Test Framework](#5.1).

### Server and Frontend Tests
- **Jest**: Used for unit and integration testing.
- **Code Coverage**: The `code-coverage.yml` workflow tracks and reports test coverage metrics.

Sources:
- [.github/scripts/build-slack-payload.js:142-188]()
- [.github/workflows/cypress-platform.yml:117-123]()

## Infrastructure as Code and Deployment

The codebase includes configurations for various deployment targets, managed through CI.

### Docker Image Strategy
ToolJet maintains separate Dockerfiles for Community and Enterprise editions:
- **CE**: `docker/ce-production.Dockerfile` [[.github/workflows/cypress-platform.yml:98-98]()].
- **EE**: `docker/pre-release/ee/ee-production.Dockerfile` and `docker/LTS/ee/ee-production.Dockerfile` [[.github/workflows/docker-release.yml:132-148]()].

### Packer and AMI Setup
For Enterprise customers using AWS, ToolJet provides pre-built AMIs. The setup is automated via `packer-build.yml` and a shell script `setup_machine.sh` that installs dependencies like OpenResty, PostgreSQL 14, and PostgREST [[deploy/ec2/ee/setup_machine.sh:75-139]()]. It also handles security mitigations such as updating OpenSSL for CVE-2025-15467 [[deploy/ec2/ee/setup_machine.sh:63-68]()].

### Code to Entity Mapping

```mermaid
classDiagram
    class GitHub_Workflow {
        +cypress-platform.yml
        +docker-release.yml
        +packer-build.yml
        +merging-pr.yml
    }
    class Docker_Build {
        +ce-production.Dockerfile
        +ee-production.Dockerfile
        +cypress-lts.Dockerfile
    }
    class Packer_Config {
        +tooljet_ubuntu_focal.pkr.hcl
        +variables.pkr.hcl
    }
    class Provisioning_Script {
        +setup_machine.sh
        +setup_app
    }

    GitHub_Workflow --|> Docker_Build : "builds images"
    GitHub_Workflow --|> Packer_Config : "runs packer init/build"
    Packer_Config --|> Provisioning_Script : "executes during build"
```

Sources:
- [.github/workflows/packer-build.yml:76-110]()
- [deploy/ec2/ee/setup_machine.sh:75-90]()
- [deploy/ec2/ee/setup_app:1-186]()
- [deploy/ec2/ee/variables.pkr.hcl:1-33]()

## Best Practices

- **Labels for Testing**: E2E tests are expensive; use labels like `run-cypress` or `run-cypress-platform-ce` to trigger them selectively [[.github/workflows/cypress-platform.yml:24-28]()].
- **Security Scanning**: Workflows include steps to mitigate CVEs, such as explicitly updating `openssl` and `libssl3` during machine setup [[deploy/ec2/ee/setup_machine.sh:63-68]()].
- **Disk Management**: CI runners frequently clean up Docker caches and unnecessary packages (e.g., `.net`, `php`, `android`) to prevent "No space left on device" errors [[.github/workflows/cypress-platform.yml:52-73]()].
- **Environment Bootstrapping**: The `setup_app` script automates the generation of `LOCKBOX_MASTER_KEY` and `SECRET_KEY_BASE` for new EC2 deployments [[deploy/ec2/ee/setup_app:6-40]()].

Sources:
- [.github/workflows/cypress-platform.yml:52-73]()
- [deploy/ec2/ee/setup_machine.sh:63-68]()
- [deploy/ec2/ee/setup_app:6-40]()

---


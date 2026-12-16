<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/OpenClaw-RL · page 7 CI/CD Infrastructure · fetched 2026-11-13 -->

# CI/CD Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/cicd-main.yml](Megatron-LM/.github/workflows/cicd-main.yml)
- [Megatron-LM/.gitlab-ci.yml](Megatron-LM/.gitlab-ci.yml)

</details>



## Purpose and Scope

This document provides a high-level overview of the continuous integration and deployment infrastructure for the Megatron-LM repository within OpenClaw-RL. The CI/CD system is a dual-platform architecture utilizing both GitHub Actions and GitLab CI to orchestrate code quality checks, container builds, multi-node test execution, and result aggregation.

The primary GitHub workflow is defined in [Megatron-LM/.github/workflows/cicd-main.yml:15-27](), while the internal high-performance testing is managed via [Megatron-LM/.gitlab-ci.yml:145-150](). This page covers the overall architecture, entry points, and coordination between these two systems.

For detailed information about specific subsystems, see:
- [Main CI/CD Pipeline](#7.1) for detailed workflow stages, GitHub/GitLab integration, and job dependencies.
- [Test Execution Framework](#7.2) for test runner implementation, unit/integration/functional test stages, and test scopes.
- [API Backward Compatibility Checking](#7.3) for automated API validation against breaking changes.
- [Installation Testing and Copyright Compliance](#7.4) for package installation validation and license verification.

**Sources:** [Megatron-LM/.github/workflows/cicd-main.yml:1-180](), [Megatron-LM/.gitlab-ci.yml:1-150]()

---

## Dual-Platform Architecture

The infrastructure leverages GitHub for public-facing contributor checks and linting, while offloading resource-intensive training tests to a GitLab-managed cluster.

### System Interaction Diagram
This diagram maps the CI/CD system names to the core configuration files and stages.

```mermaid
graph TD
    subgraph "GitHub Actions Space"
        GHA_ENTRY["cicd-main.yml"]
        LINT["linting stage"]
        BUILD["cicd-container-build"]
        UNIT_PARSE["cicd-parse-unit-tests"]
    end

    subgraph "GitLab CI Space"
        GL_ENTRY[".gitlab-ci.yml"]
        GL_UNIT["test stage (Unit)"]
        GL_INTEG["integration_tests stage"]
        GL_FUNC["functional_tests stage"]
    end

    subgraph "Shared Resources"
        ECR["AWS ECR Registry"]
        ASSETS["Unit Test Datasets"]
    end

    GHA_ENTRY --> LINT
    GHA_ENTRY --> BUILD
    BUILD --> ECR
    UNIT_PARSE --> GL_UNIT
    ECR --> GL_UNIT
    GL_UNIT --> GL_INTEG
    GL_INTEG --> GL_FUNC
```

**Sources:** [Megatron-LM/.github/workflows/cicd-main.yml:136-210](), [Megatron-LM/.gitlab-ci.yml:145-150]()

---

## Workflow Entry Points and Triggers

The CI/CD system supports multiple trigger mechanisms to accommodate different development workflows, including merge trains and scheduled regressions.

### GitHub Triggers
| Trigger Type | Configuration | Purpose |
|-------------|---------------|---------|
| `schedule` | `cron: 0 0 * * *` | Daily regression testing [Megatron-LM/.github/workflows/cicd-main.yml:17-18]() |
| `push` | `dev`, `main` | Branch validation [Megatron-LM/.github/workflows/cicd-main.yml:19-22]() |
| `merge_group` | `checks_requested` | Merge queue validation [Megatron-LM/.github/workflows/cicd-main.yml:25-26]() |

### GitLab Workflow Rules
GitLab uses a complex rule system to determine test intensity based on the event type, such as `merge_train` or specific labels like `Run tests` or `Run functional tests`.

```mermaid
graph TD
    MR_EVENT{"CI_MERGE_REQUEST_EVENT_TYPE"}
    LABEL_CHECK{"Labels?"}
    
    MR_EVENT -- "merge_train" --> FAST_TRACK{"'fast-track' label?"}
    FAST_TRACK -- "Yes" --> SLIM_VARS["UNIT_TEST: yes<br/>FUNCTIONAL_TEST: no"]
    FAST_TRACK -- "No" --> STD_TRAIN["UNIT_TEST: yes<br/>FUNCTIONAL_TEST: yes (mr-slim)"]
    
    MR_EVENT -- "merged_result" --> LABEL_CHECK
    LABEL_CHECK -- "Run nightly" --> NIGHTLY["FUNCTIONAL_TEST_SCOPE: nightly<br/>REPEAT: 5"]
    LABEL_CHECK -- "Run weekly" --> WEEKLY["FUNCTIONAL_TEST_SCOPE: weekly<br/>TIME_LIMIT: 9000s"]
    LABEL_CHECK -- "Run functional tests" --> FUNC_MR["FUNCTIONAL_TEST_SCOPE: mr<br/>REPEAT: 1"]
```

**Sources:** [Megatron-LM/.gitlab-ci.yml:52-128]()

---

## Test Scopes and Matrices

Testing is categorized into three main tiers, each with dynamic matrix generation to optimize execution time.

| Tier | Job/Stage | Scope Options | Description |
|------|-----------|---------------|-------------|
| **Unit** | `test` | N/A | Fast-running logic tests [Megatron-LM/.gitlab-ci.yml:147]() |
| **Integration** | `integration_tests` | `mr`, `nightly`, `weekly` | Validates component interactions [Megatron-LM/.gitlab-ci.yml:179-187]() |
| **Functional** | `functional_tests` | `mr-slim`, `mr`, `nightly`, `weekly` | Full-scale model training runs on A100/H100 clusters [Megatron-LM/.gitlab-ci.yml:200-208]() |

### Code-to-Entity Mapping: Test Configuration
This diagram bridges the configuration logic to the execution entities.

```mermaid
graph LR
    subgraph "Code Definitions"
        RECIPE["unit-tests.yaml"]
        AUTOFORMAT["tools/autoformat.sh"]
        DOCKER_CI["Dockerfile.ci.dev"]
    end

    subgraph "Execution Entities"
        UNIT_BUCKET["Unit Test Bucket"]
        LINT_PROC["Linting Process"]
        CONT_IMAGE["CI Container Image"]
    end

    RECIPE -- "defines" --> UNIT_BUCKET
    AUTOFORMAT -- "executes" --> LINT_PROC
    DOCKER_CI -- "builds" --> CONT_IMAGE
```

**Sources:** [Megatron-LM/.github/workflows/cicd-main.yml:177](), [Megatron-LM/.github/workflows/cicd-main.yml:193-210](), [Megatron-LM/.gitlab-ci.yml:1-13]()

---

## Runner Selection and Security

The system implements a dynamic runner selection mechanism to protect internal infrastructure from external contributor code while maintaining efficiency for maintainers.

- **Internal Maintainers**: Use persistent `nvidia-ci-aws-gpu-x8` runners [Megatron-LM/.github/workflows/cicd-main.yml:48]().
- **External Contributors**: Use `nvidia-ci-aws-gpu-x8-ephemeral` runners for isolation [Megatron-LM/.github/workflows/cicd-main.yml:48]().
- **SSO Verification**: Membership is verified via the `check-nvidia-sso-membership` action [Megatron-LM/.github/workflows/cicd-main.yml:66-72]().

**Sources:** [Megatron-LM/.github/workflows/cicd-main.yml:41-93]()

---

## Result Aggregation and Quality Gates

The CI/CD infrastructure includes several automated gates to ensure code quality and stability.

- **Linting**: Uses `uv` to manage linting tools and runs `tools/autoformat.sh` in check-only mode [Megatron-LM/.github/workflows/cicd-main.yml:154-178]().
- **Merge Trains**: Implements `merge_train_rule` to enforce specific test suites before code is merged [Megatron-LM/.gitlab-ci.yml:1-13]().
- **Resource Management**: Uses `cicd-wait-in-queue` to manage job concurrency and environments [Megatron-LM/.github/workflows/cicd-main.yml:179-182]().

**Sources:** [Megatron-LM/.github/workflows/cicd-main.yml:136-192](), [Megatron-LM/.gitlab-ci.yml:1-65]()

---


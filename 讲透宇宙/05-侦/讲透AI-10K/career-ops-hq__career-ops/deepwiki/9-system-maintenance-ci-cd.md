<!-- source: DeepWiki mcp.deepwiki.com · repo career-ops-hq/career-ops · page 9 System Maintenance & CI/CD · fetched 2026-11-19 -->

# System Maintenance & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/career-ops/SKILL.md](.agents/skills/career-ops/SKILL.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [DATA_CONTRACT.md](DATA_CONTRACT.md)
- [docs/SCRIPTS.md](docs/SCRIPTS.md)
- [test-all.mjs](test-all.mjs)
- [tests/updater-migration-fixture-cleanup.test.mjs](tests/updater-migration-fixture-cleanup.test.mjs)
- [update-system.mjs](update-system.mjs)
- [updater-migration-tests.mjs](updater-migration-tests.mjs)

</details>



This section provides a high-level overview of how the **career-ops** ecosystem maintains itself through automated updates, ensures quality via a multi-layered test suite, and manages its release lifecycle using GitHub Actions.

The system is designed with a strict **Data Contract** that separates "System Layer" files (logic, templates, and core scripts) from "User Layer" files (personal CVs, trackers, and configuration). This separation allows for seamless updates without risking user PII or customizations. [AGENTS.md:9-15]()

## System Update Mechanism

The system includes a self-updating engine, `update-system.mjs`, which synchronizes the local installation with the upstream repository. It uses a **self-reexec pattern** to ensure that even the updater itself can be updated safely during a run. [update-system.mjs:30-37]()

### Core Logic & Safety
*   **Path Allowlisting**: Only files defined in `SYSTEM_PATHS` and `BOOTSTRAP_PATHS` are updated [update-system.mjs:128-156](). User files like `cv.md` or `config/profile.yml` are explicitly ignored [update-system.mjs:7-8](). The `DATA_CONTRACT.md` provides a comprehensive list of user-layer files that are never auto-updated. [DATA_CONTRACT.md:5-50]()
*   **Atomic Materialization**: Updates are applied by checking out files into a temporary state and then moving them into place to prevent partial failures.
*   **Local Modification Detection**: If a system file has been edited locally, the updater detects the mismatch and preserves the local version as a `.bak` file unless `--force` is used [update-system.mjs:13-16](). The `.gitignore` file also includes patterns to ignore various backup files, ensuring they are not accidentally committed. [.gitignore:108-110]()
*   **Rollback**: The system creates a backup branch (e.g., `backup-pre-update-vX.Y.Z`) before applying changes, allowing for immediate recovery via `node update-system.mjs rollback` [update-system.mjs:17]().

For a deep dive into the update logic, see **[Self-Update System](#9.1)**.

**Sources:** [update-system.mjs:1-38](), [DATA_CONTRACT.md:1-5](), [.gitignore:108-110]()

---

## Test Suite & Quality Gates

Quality is enforced through `test-all.mjs`, a comprehensive runner that discovers and executes tests across the entire codebase. New tests are designed to be auto-discovered by placing them in `tests/**/*.test.mjs` files, avoiding merge conflicts from editing a central test file. [test-all.mjs:21-33]()

### Test Categories
*   **Syntax & Integrity**: Validates that all `.mjs` files are syntactically correct and follow project conventions.
*   **Hermetic Execution**: Tests are run in isolated environments to ensure they don't depend on or modify the user's actual data. Helpers like `hermeticGitEnv` [test-all.mjs:58]() assist in this.
*   **Visual Regression**: Uses Playwright to verify that CV PDF generation remains visually consistent.
*   **Migration Safety**: A specialized suite, `updater-migration-tests.mjs`, ensures that new versions of the system can be pulled by older versions of the updater without breaking the installation [updater-migration-tests.mjs:3-8](). This suite also includes cleanup logic to prevent test fixtures from interfering with subsequent runs. [tests/updater-migration-fixture-cleanup.test.mjs:1-21]()

For details on writing and running tests, see **[Test Suite & Quality Gates](#9.2)**.

**Sources:** [test-all.mjs:1-34](), [updater-migration-tests.mjs:1-13](), [tests/updater-migration-fixture-cleanup.test.mjs:1-21]()

---

## CI/CD Pipeline & Releases

The project uses GitHub Actions to automate testing and the release process.

### Workflow Overview
*   **Continuous Integration (`test.yml`)**: Runs the full test suite across Ubuntu, macOS, and Windows for every Pull Request. It also includes a `cv-visual` job for PDF rendering checks.
*   **Automated Releases (`release.yml`)**: Uses `release-please` to manage versioning, generate changelogs, and publish the `scaffolder` package to npm.
*   **Security & Maintenance**: Includes CodeQL scanning, Renovate for dependency updates, and SBOM (Software Bill of Materials) generation.

### Entity Mapping: Release & Test Infrastructure

The following diagram bridges the high-level CI/CD concepts to the specific files and workflows that implement them.

```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        test_yml["test.yml"]
        release_yml["release.yml"]
        codeql_yml["codeql.yml"]
    end

    subgraph "Core Code Entities"
        test_all_mjs["test-all.mjs"]
        update_system_mjs["update-system.mjs"]
        upgrade_tests_mjs["upgrade-tests.mjs"]
        release_please_config_json["release-please-config.json"]
    end

    test_yml -->|Invokes| test_all_mjs
    test_yml -->|Invokes| upgrade_tests_mjs
    release_yml -->|Reads config from| release_please_config_json
    release_yml -->|Manages versions for| update_system_mjs
```

For detailed workflow documentation, see **[GitHub Actions Workflows & Release Process](#9.3)**.

**Sources:** [.github/workflows/test.yml:1-48](), [.github/workflows/release.yml:1-25](), [release-please-config.json:1-7]()

---

## Deployment & Environments

While primarily a local-first tool, **career-ops** supports containerized environments for consistent execution and dashboard hosting.

*   **Docker**: A `Dockerfile` and `docker-compose.yml` are provided for users who prefer not to install Node.js or Go locally.
*   **The `cops` Wrapper**: A shell utility that simplifies running commands inside the container environment.
*   **Project Root Resolution**: The system is designed to resolve its `PROJECT_ROOT` dynamically, ensuring that scripts and data paths are correctly located even when run from a nested checkout or subdirectory. [AGENTS.md:19-23]()

### Entity Mapping: Environment Setup

This diagram shows how system scripts interact with deployment configurations.

```mermaid
graph LR
    subgraph "System Operations"
        ContainerSetup["Container Setup"]
        PrerequisiteCheck["Prerequisite Check"]
        SystemUpdate["System Update"]
        ProjectRootResolution["Project Root Resolution"]
    end

    subgraph "Code Entities"
        Dockerfile["Dockerfile"]
        doctor_mjs["doctor.mjs"]
update_system_mjs["update-system.mjs"]
        AGENTS_md["AGENTS.md"]
    end

    ContainerSetup --- Dockerfile
    PrerequisiteCheck --- doctor_mjs
    SystemUpdate --- update_system_mjs
    ProjectRootResolution --- AGENTS_md
```

For container guidance, see **[Docker & Containerized Deployment](#9.4)**.

**Sources:** [docs/SCRIPTS.md:59-67](), [AGENTS.md:19-23]()

---


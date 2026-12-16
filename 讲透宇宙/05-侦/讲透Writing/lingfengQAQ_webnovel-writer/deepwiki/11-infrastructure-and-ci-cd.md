<!-- source: DeepWiki mcp.deepwiki.com · repo lingfengQAQ/webnovel-writer · page 11 Infrastructure and CI/CD · fetched 2026-11-12 -->

# Infrastructure and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .coveragerc
- .github/workflows/plugin-release.yml
- CHANGELOG.md
- docs/operations/plugin-release.md
- pytest.ini
- releases/README.md
- releases/v6.2.0.md
- webnovel-writer/scripts/data_modules/tests/test_coverage_boost.py
- webnovel-writer/scripts/tests/__init__.py

</details>



This section documents the development infrastructure supporting the `webnovel-writer` project. It covers the automated testing environment, continuous integration (CI) workflows for version consistency, and the automated release pipeline. The infrastructure ensures that the dual-agent architecture and data modules remain stable across updates while maintaining strict version synchronization across the plugin ecosystem.

## Testing Infrastructure

The project utilizes `pytest` as its primary testing framework to validate the logic of data modules, state management, and workflow transitions. The configuration is designed to enforce high code quality standards, specifically targeting a minimum of 90% test coverage [pytest.ini:5-5]().

The testing environment is orchestrated through several configuration files and scripts:
*   **`pytest.ini`**: Defines the test paths within `webnovel-writer/scripts/data_modules/tests` and `webnovel-writer/scripts/tests`, setting the `pythonpath` to ensure modules are importable [pytest.ini:2-3]().
*   **Coverage Enforcement**: Uses `.coveragerc` to control the scope of coverage reporting, omitting test files themselves to ensure accurate metrics [ .coveragerc:1-8]().
*   **Behavior Evaluation**: Beyond unit tests, the system uses `run_behavior_evals.py` to validate AI agent behavior against specific fixtures [CHANGELOG.md:28-28]().
*   **Execution Modes**: A PowerShell runner (`run_tests.ps1`) supports different testing tiers, ranging from rapid "smoke" tests to full suites exercising complex workflow managers like `test_workflow_manager.py`.

For details on test suites and runner configurations, see [Testing](#11.1).

### Infrastructure Component Map

The following diagram illustrates the relationship between the testing tools and the code entities they validate.

**Test-to-Entity Mapping**
```mermaid
graph TD
    subgraph "TestingTools"
        ["pytest.ini"] --> ["pytest_runner"]
        ["run_tests.ps1"] --> ["pytest_runner"]
        ["run_behavior_evals.py"] --> ["eval_engine"]
    end

    subgraph "CodeEntities"
        ["pytest_runner"] -- "validates" --> ["WorkflowManager"]
        ["pytest_runner"] -- "validates" --> ["UnifiedCLI"]
        ["pytest_runner"] -- "validates" --> ["StateManager"]
        ["eval_engine"] -- "checks" --> ["ContextAgent"]
    end

    subgraph "TestSuites"
        ["test_workflow_manager.py"] -- "targets" --> ["WorkflowManager"]
        ["test_webnovel_unified_cli.py"] -- "targets" --> ["UnifiedCLI"]
        ["test_coverage_boost.py"] -- "covers" --> ["ScratchpadManager"]
    end
```
Sources: [pytest.ini:1-6](), [webnovel-writer/scripts/data_modules/tests/test_coverage_boost.py:14-18](), [CHANGELOG.md:28-30]()

## Release and Version Management

The project employs a multi-file versioning strategy to ensure that Claude plugin metadata, marketplace listings, and user documentation stay in sync. This is managed by the `sync_plugin_version.py` utility, which coordinates three primary files:
1.  `webnovel-writer/.claude-plugin/plugin.json`: The local plugin manifest [docs/operations/plugin-release.md:49-49]().
2.  `.claude-plugin/marketplace.json`: The global marketplace entry [docs/operations/plugin-release.md:50-50]().
3.  `README.md`: The user-facing version history and badges [docs/operations/plugin-release.md:51-52]().

### CI/CD Pipelines

Automated workflows are implemented via GitHub Actions to maintain repository integrity:

*   **Consistency Checks**: The `plugin-version.yml` workflow triggers on pushes or PRs affecting metadata. It executes `sync_plugin_version.py --check` to verify that all version strings across the three files match exactly [docs/operations/plugin-release.md:84-89]().
*   **Automated Release**: The `plugin-release.yml` workflow automates the creation of GitHub Releases. It validates release notes in `releases/vX.Y.Z.md`, checks the plugin package structure via `validate_plugin_package.py`, and automatically creates git tags (e.g., `v6.2.0`) [.github/workflows/plugin-release.yml:54-113]().

For details on the synchronization logic and release steps, see [Release Pipeline](#11.2).

### Release Automation Logic

This diagram bridges the CI/CD logic to the specific files and functions that manage the release state.

**Release Automation Logic**
```mermaid
graph TD
    subgraph "CICD_Trigger"
        ["workflow_dispatch"] --> ["plugin-release.yml"]
        ["push_master"] --> ["plugin-release.yml"]
    end

    subgraph "Logic_Scripts"
        ["plugin-release.yml"] -- "calls" --> ["sync_plugin_version.py"]
        ["plugin-release.yml"] -- "calls" --> ["validate_release_notes.py"]
        ["plugin-release.yml"] -- "calls" --> ["validate_plugin_package.py"]
    end

    subgraph "Code_Entity_Space_Files"
        ["sync_plugin_version.py"] -- "updates" --> ["plugin.json"]
        ["sync_plugin_version.py"] -- "updates" --> ["marketplace.json"]
        ["validate_release_notes.py"] -- "reads" --> ["releases/vX.Y.Z.md"]
        ["plugin-release.yml"] -- "creates" --> ["GitHub_Release"]
    end
```
Sources: [.github/workflows/plugin-release.yml:58-70](), [docs/operations/plugin-release.md:28-29](), [docs/operations/plugin-release.md:71-78]()

## Infrastructure Summary Table

| Component | Responsibility | Key Files |
| :--- | :--- | :--- |
| **Testing** | Unit/Integration testing with 90% coverage gate | `pytest.ini`, `run_tests.ps1`, `.coveragerc` |
| **Behavior Eval** | Validating AI agent output quality and consistency | `run_behavior_evals.py`, `evals/fixtures/` |
| **Consistency CI** | Validates version alignment across metadata files | `plugin-version.yml`, `sync_plugin_version.py` |
| **Release CD** | Tags releases and creates GitHub Release entries | `plugin-release.yml`, `validate_release_notes.py` |
| **Documentation** | Versioned release notes for authors and maintainers | `CHANGELOG.md`, `releases/vX.Y.Z.md` |

Sources: [pytest.ini:1-5](), [.github/workflows/plugin-release.yml:1-16](), [docs/operations/plugin-release.md:28-31](), [CHANGELOG.md:5-25]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo mindfold-ai/Trellis · page 7 Testing and CI/CD · fetched 2026-11-13 -->

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/inject-subagent-context.py](.claude/hooks/inject-subagent-context.py)
- [.codex/hooks/inject-subagent-context.py](.codex/hooks/inject-subagent-context.py)
- [.cursor/hooks/inject-subagent-context.py](.cursor/hooks/inject-subagent-context.py)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.husky/pre-commit](.husky/pre-commit)
- [.lintstagedrc](.lintstagedrc)
- [.trellis/scripts/common/task_context.py](.trellis/scripts/common/task_context.py)
- [.trellis/scripts/common/task_store.py](.trellis/scripts/common/task_store.py)
- [.trellis/scripts/task.py](.trellis/scripts/task.py)
- [.trellis/spec/cli/backend/platform-integration.md](.trellis/spec/cli/backend/platform-integration.md)
- [.trellis/spec/cli/unit-test/conventions.md](.trellis/spec/cli/unit-test/conventions.md)
- [.trellis/spec/cli/unit-test/index.md](.trellis/spec/cli/unit-test/index.md)
- [.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/check.jsonl](.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/check.jsonl)
- [.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/implement.jsonl](.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/implement.jsonl)
- [.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/prd.md](.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/prd.md)
- [.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/task.json](.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/task.json)
- [.trellis/tasks/archive/2026-07/07-27-fallback-session-cleanup/check.jsonl](.trellis/tasks/archive/2026-07/07-27-fallback-session-cleanup/check.jsonl)
- [packages/cli/src/templates/shared-hooks/inject-subagent-context.py](packages/cli/src/templates/shared-hooks/inject-subagent-context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_context.py](packages/cli/src/templates/trellis/scripts/common/task_context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_store.py](packages/cli/src/templates/trellis/scripts/common/task_store.py)
- [packages/cli/src/templates/trellis/scripts/task.py](packages/cli/src/templates/trellis/scripts/task.py)
- [packages/cli/test/regression.test.ts](packages/cli/test/regression.test.ts)
- [packages/cli/test/scripts/context-injection-limits.integration.test.ts](packages/cli/test/scripts/context-injection-limits.integration.test.ts)
- [pyrightconfig.json](pyrightconfig.json)

</details>



Trellis employs a comprehensive, multi-layered testing approach to guarantee the robustness of both the TypeScript-based CLI package (`@mindfoldhq/trellis`) and the Python agent orchestration scripts projected into user environments. The strategies span unit, integration, regression, and golden output tests across TypeScript and Python codebases, orchestrated within automated CI/CD workflows.

---

## Test Infrastructure Overview

The test infrastructure is divided primarily into two domains of responsibility:

- **TypeScript Tests**: Utilize Vitest to validate CLI commands, platform configurators, the migration system, and template integrity. These tests are located under `packages/cli/test/` [packages/cli/test/regression.test.ts:1-20]().
- **Python Tests**: Leverage Pytest-style harnesses executed on Python scripts generated into `.trellis/` directories. These tests validate task management scripts, context injection limits, and use golden output files for regression verification.

A core concern is cross-platform and encoding consistency, especially for Windows environments, where path handling and output encoding bugs have historically occurred [packages/cli/test/regression.test.ts:81-125]().

| Test Category       | Primary Tool         | Location               | Focus                                              |
|---------------------|----------------------|------------------------|----------------------------------------------------|
| **TypeScript Tests** | Vitest               | `packages/cli/test/`   | CLI workflows, migrations, template fidelity       |
| **Python Tests**     | Pytest-compatible TS harness | `packages/cli/test/` (driver), `.trellis/` (scripts) | Python agent orchestration, context injection, golden outputs |
| **CI/CD Pipeline**   | GitHub Actions       | `.github/workflows/`   | Cross-platform automation, build, test, and release|

### Testing System Map: Natural Language Space to Code Entity Space Bridge

```mermaid
graph TD
    subgraph "TypeScript_Verification"
        vitest["VitestRunner"] --> regTest["regressionTestFile"]
        regTest --> migrations["migrationsIndex"]
        regTest --> configurators["configuratorsIndex"]
        regTest --> fileWriter["fileWriterUtil"]
    end

    subgraph "Python_Verification"
        pytestRunner["PytestLikeRunner"] --> trellisIndex["trellisTemplateIndex"]
        trellisIndex --> taskScript["taskScriptPy"]
        trellisIndex --> addSessionScript["addSessionScriptPy"]
        trellisIndex --> commonCliAdapter["commonCliAdapter"]
    end

    subgraph "Golden_Testing_Data"
        goldenEngine["GoldenRegressionEngine"] --> stdoutFiles["StdoutFiles"]
        goldenEngine --> stderrFiles["StderrFiles"]
        goldenEngine --> exitCodeFiles["ExitCodeFiles"]
    end
```
*Figure 1: Bridge between testing concepts and code entity modules.*

Sources: [packages/cli/test/regression.test.ts:1-20](), [packages/cli/test/regression.test.ts:46-58](), [packages/cli/src/templates/trellis/index.ts:20-58]()

---

## TypeScript Test Suite

The TypeScript test suite forms the backbone of CLI validation, with tests organized by historically important regression categories to prevent recurrence of past bugs. These are managed using Vitest under `packages/cli/test/`.

- **Regression Testing**: Organized by known bug classes, such as Windows encoding issues, path handling, migration engine correctness, template integrity, and platform registry consistency [packages/cli/test/regression.test.ts:1-13]().
- **Windows Encoding and Platform Consistency**: Tests confirm the presence of `_configure_stream` and reconfiguration patterns in `common/__init__.py` to enforce UTF-8 encoding on Windows subprocesses, mitigating `UnicodeEncodeError` risks [packages/cli/test/regression.test.ts:81-92]().
- **Migration Engine Validation**: Using methods like `getAllMigrations()` and `hasPendingMigrations()`, the suite ensures correct detection and application of workspace migrations throughout version updates [packages/cli/test/regression.test.ts:21-27]().

For full structure, regression categories, and individual test suites, see [TypeScript Test Suite](#7.1).

Sources: [packages/cli/test/regression.test.ts:1-160](), [packages/cli/src/templates/trellis/index.ts:20-58]()

---

## Python Script Tests and Golden Tests

The Python test harnesses live in the `.trellis` workflow directories and are triggered from the TypeScript suite, verifying the behavior of task management and context injection scripts:

- **Task Management Validation**: Tests target the command implementations of `task.py` such as `cmd_start`, `cmd_create`, and `cmd_archive` that govern task lifecycle state [packages/cli/src/templates/trellis/scripts/task.py:171-172](), [.trellis/scripts/common/task_store.py:1-190]().
- **Context File Hygiene and Validation**: The `cmd_validate` function scans JSONL manifest files (`implement.jsonl`, `check.jsonl`) to ensure they contain valid entries and warn on potential issues like code files incorrectly included in AI context [packages/cli/src/templates/trellis/scripts/common/task_context.py:157-158](), [.trellis/scripts/common/task_context.py:35-56]().
- **Context Injection Limits**: Integration tests confirm Python hooks (e.g. `inject-subagent-context.py`) correctly enforce file size limits to avoid AI context overflow during sub-agent calls [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:177-185]().

For detailed patterns, harness structures, and golden test descriptions, see [Python Script Tests and Golden Tests](#7.2).

Sources: [.trellis/scripts/task.py:1-189](), [packages/cli/src/templates/trellis/scripts/common/task_context.py:1-197](), [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:1-188]()

---

## CI/CD Pipeline

Trellis leverages GitHub Actions workflows defined under `.github/workflows/` to automate the build, test, and release processes on Linux, macOS, and Windows runners.

### CI/CD Workflow Architecture

```mermaid
graph TD
    subgraph "Local_Prehook_Checks"
        husky["HuskyPreCommitHook"] --> lintStaged["LintStagedTask"]
        husky --> testsLocal["VitestLocalRun"]
    end

    subgraph "GitHub_Actions_CI"
        trigger["GitPushOrPR"] --> setupNode["SetupNodeAction"]
        setupNode --> setupPython["SetupPythonAction"]
        setupPython --> pyCompile["PyCompileStep"]
        pyCompile --> build["PnpmBuildStep"]
        build --> test["PnpmTestStep"]
    end

    subgraph "Release_Pipeline"
        tagPush["PushVersionTag"] --> preflight["ReleasePreflightScript"]
        preflight --> publishCore["PublishCoreSdk"]
        publishCore --> publishCli["PublishCliPackage"]
    end
```
*Figure 2: CI/CD pipeline and release workflow integration.*

- **Syntax Verification**: The Python code is verified with `python -m py_compile` to detect syntax errors early [`.github/workflows/ci.yml:46-50`]().
- **Environment Setup**: Uses Node.js 20 and Python 3.9 to ensure consistent build and test environments across platforms [`.github/workflows/ci.yml:36-54`]().
- **Type Checking**: Runs both TypeScript checks with `pnpm typecheck` and Python static analysis via Pyright for rigorous validation [`.github/workflows/ci.yml:59-64`]().

Sources: [.github/workflows/ci.yml:1-85](), [.github/workflows/publish.yml:1-92](), [pyrightconfig.json:1-14]()

---

## Summary

- Trellis testing harnesses Vitest for robust CLI testing and carefully constructed Python test harnesses for integration and golden output verification.
- Cross-platform encoding and environment isolation are critical and explicitly tested to prevent regressions [packages/cli/test/regression.test.ts:81-125]().
- The platform registry and migration systems have targeted regression suites to avoid breakdowns in the complex initialization and update workflows [packages/cli/test/regression.test.ts:21-28]().
- The CI/CD workflows use GitHub Actions to orchestrate multi-platform builds, tests, and publishing ensuring continuous integration and stable releases [`.github/workflows/ci.yml:1-85`]().

---

## Navigating Further

- For comprehensive details on Vitest test structure, regression categories, and CLI command tests, see [TypeScript Test Suite](#7.1).
- For an in-depth exploration of the Python test harness, golden test methodology, and context injection testing, see [Python Script Tests and Golden Tests](#7.2).

Sources: [packages/cli/test/regression.test.ts:1-160](), [.github/workflows/ci.yml:1-85]()

---


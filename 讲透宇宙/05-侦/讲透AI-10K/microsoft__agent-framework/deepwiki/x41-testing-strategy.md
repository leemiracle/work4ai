<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Testing Strategy · fetched 2026-11-19 -->

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/python-setup/action.yml](.github/actions/python-setup/action.yml)
- [.github/actions/sample-validation-setup/action.yml](.github/actions/sample-validation-setup/action.yml)
- [.github/workflows/agent-skills.yml](.github/workflows/agent-skills.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/devflow-fix-ci.yml](.github/workflows/devflow-fix-ci.yml)
- [.github/workflows/devflow-pr-review.yml](.github/workflows/devflow-pr-review.yml)
- [.github/workflows/dotnet-build-and-test.yml](.github/workflows/dotnet-build-and-test.yml)
- [.github/workflows/dotnet-format.yml](.github/workflows/dotnet-format.yml)
- [.github/workflows/dotnet-integration-tests.yml](.github/workflows/dotnet-integration-tests.yml)
- [.github/workflows/dotnet-verify-samples.yml](.github/workflows/dotnet-verify-samples.yml)
- [.github/workflows/github-automation-tests.yml](.github/workflows/github-automation-tests.yml)
- [.github/workflows/integration-tests-manual.yml](.github/workflows/integration-tests-manual.yml)
- [.github/workflows/markdown-link-check.yml](.github/workflows/markdown-link-check.yml)
- [.github/workflows/python-api-compatibility.yml](.github/workflows/python-api-compatibility.yml)
- [.github/workflows/python-code-quality.yml](.github/workflows/python-code-quality.yml)
- [.github/workflows/python-integration-tests.yml](.github/workflows/python-integration-tests.yml)
- [.github/workflows/python-lab-tests.yml](.github/workflows/python-lab-tests.yml)
- [.github/workflows/python-merge-tests.yml](.github/workflows/python-merge-tests.yml)
- [.github/workflows/python-release.yml](.github/workflows/python-release.yml)
- [.github/workflows/python-sample-validation.yml](.github/workflows/python-sample-validation.yml)
- [.github/workflows/python-test-coverage.yml](.github/workflows/python-test-coverage.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [python/PACKAGE_STATUS.md](python/PACKAGE_STATUS.md)
- [python/scripts/sample_validation/README.md](python/scripts/sample_validation/README.md)
- [python/scripts/sample_validation/__init__.py](python/scripts/sample_validation/__init__.py)
- [python/scripts/sample_validation/__main__.py](python/scripts/sample_validation/__main__.py)
- [python/scripts/sample_validation/const.py](python/scripts/sample_validation/const.py)
- [python/scripts/sample_validation/create_dynamic_workflow_executor.py](python/scripts/sample_validation/create_dynamic_workflow_executor.py)
- [python/scripts/sample_validation/discovery.py](python/scripts/sample_validation/discovery.py)
- [python/scripts/sample_validation/models.py](python/scripts/sample_validation/models.py)
- [python/scripts/sample_validation/report.py](python/scripts/sample_validation/report.py)
- [python/scripts/sample_validation/run_dynamic_validation_workflow_executor.py](python/scripts/sample_validation/run_dynamic_validation_workflow_executor.py)
- [python/scripts/sample_validation/workflow.py](python/scripts/sample_validation/workflow.py)

</details>



This document describes the comprehensive testing strategy employed in the Microsoft Agent Framework, covering test organization, execution workflows, coverage requirements, sample validation infrastructure, and matrix testing for both Python and .NET implementations.

---

## Purpose and Scope

The testing strategy ensures code quality, API stability, and end-to-end reliability through:

- **Multi-language Testing**: Parallel test execution pipelines for Python and .NET implementations.
- **Multi-level Testing**: Unit tests, integration tests, specialized lab tests, and automated sample verification.
- **Matrix Testing**: Cross-platform (Ubuntu, Windows) and cross-version (Python 3.11-3.15, .NET 8.0-10.0) compatibility validation.
- **Coverage Enforcement**: Minimum coverage thresholds (80% for .NET [.github/workflows/dotnet-build-and-test.yml:20](), 85% for Python [.github/workflows/python-test-coverage.yml:24]()) with automated reporting pipelines.
- **Sample Validation Infrastructure**: Dedicated automated tools (`verify-samples` for .NET [.github/workflows/dotnet-verify-samples.yml:81-96]() and `sample_validation` for Python [.github/workflows/python-sample-validation.yml:49]()) that execute and verify sample code using deterministic checks and AI-powered output verification.

The strategy balances fast feedback loops during pull request validation with thorough, heavy integration and sample verification checks on merge or scheduled runs.

Sources: [.github/workflows/dotnet-verify-samples.yml:8-42](), [.github/workflows/python-sample-validation.yml:1-12]()

---

## Test Organization

### Python Test Organization

Python tests are organized in a monorepo structure with package-specific test directories and a shared test suite. The framework utilizes `uv` and `poe` (Poe the Poet) for task orchestration across the workspace [.github/workflows/python-tests.yml:99]().

**Python Code-to-Test Mapping**
```mermaid
graph TB
subgraph "Python Package Space [python/packages/]"
    CorePkg["core/agent_framework/"]
    OpenAIPkg["openai/agent_framework_openai/"]
    FoundryPkg["foundry/agent_framework_foundry/"]
    LabPkg["lab/"]
end

subgraph "Python Test Space"
    CoreTests["packages/core/tests/"]
    OpenAITests["packages/openai/tests/"]
    FoundryTests["packages/foundry/tests/"]
    LabTests["packages/lab/tests/"]
    SampleTests["python/tests/samples/"]
end

CorePkg -.->|"Validated by"| CoreTests
OpenAIPkg -.->|"Validated by"| OpenAITests
FoundryPkg -.->|"Validated by"| FoundryTests
LabPkg -.->|"Validated by"| LabTests
```

Sources: [.github/workflows/python-merge-tests.yml:54-88](), [.github/workflows/python-lab-tests.yml:33-36](), [.github/workflows/python-tests.yml:31-33]()

Each package contains its own tests. For example, the OpenAI package integration tests are located in `packages/openai/tests` [.github/workflows/python-integration-tests.yml:191-193](), while experimental lab features have their own test runners in `packages/lab` [.github/workflows/python-lab-tests.yml:74-78](). Python sample validation is managed via script runners in `python/scripts/sample_validation/` [.github/workflows/python-sample-validation.yml:49]().

### .NET Test Organization

.NET tests follow a project-based structure separating unit and integration tests, often filtered via solution files (`.slnx`) [.github/workflows/dotnet-build-and-test.yml:2-134]().

**Dotnet Code-to-Test Mapping**
```mermaid
graph TB
subgraph "Dotnet Source Space [dotnet/src/]"
    AISrc["Microsoft.Agents.AI/"]
    CosmosSrc["Microsoft.Agents.AI.CosmosNoSql/"]
    FoundrySrc["Microsoft.Agents.AI.Foundry/"]
end

subgraph "Dotnet Test Space [dotnet/tests/]"
    UnitTests["*.UnitTests.csproj"]
    IntegrationTests["*IntegrationTests.csproj"]
    FoundryIT["Foundry.Hosting.IntegrationTests/"]
end

AISrc -.->|"Tested in"| UnitTests
CosmosSrc -.->|"Tested in"| IntegrationTests
FoundrySrc -.->|"Validated by"| FoundryIT
```

Sources: [.github/workflows/dotnet-build-and-test.yml:48-78](), [.github/workflows/dotnet-build-and-test.yml:59-74]()

The framework uses path filters to determine which test suites to execute based on modified components. For example, changes to `foundryHosting` trigger specific integration tests for hosting services and dependencies [.github/workflows/dotnet-build-and-test.yml:63-74](). Sample verification suites are organized under `dotnet/eng/verify-samples/` [.github/workflows/dotnet-verify-samples.yml:70-96]().

Sources: [.github/workflows/dotnet-build-and-test.yml:48-85](), [.github/workflows/dotnet-verify-samples.yml:70-96]()

---

## Test Types and Levels

### Unit Tests

Unit tests execute on every pull request to test individual components in isolation without external service dependencies.

- **Python Unit Tests**: Executed via `uv run poe test -A`, which runs the workspace-wide test suite while explicitly omitting integration tests via `-m "not integration"` [.github/workflows/python-integration-tests.yml:156-161](). Matrix validation runs across Python versions on Ubuntu and Windows [.github/workflows/python-tests.yml:68-71]().
- **.NET Unit Tests**: Discovered by searching for project files under `dotnet/` and building/testing via solution configurations [.github/workflows/dotnet-build-and-test.yml:131-137](). Code coverage is collected specifically for target framework `net10.0` [.github/workflows/dotnet-build-and-test.yml:21]().

Sources: [.github/workflows/python-integration-tests.yml:156-161](), [.github/workflows/python-tests.yml:68-71](), [.github/workflows/dotnet-build-and-test.yml:21-137]()

### Integration Tests

Integration tests validate interactions with external AI providers and cloud services. These are excluded from standard fast PR runs to optimize CI runtime and cost, running instead on `merge_group`, schedules, or manual triggers [.github/workflows/python-merge-tests.yml:8-15](), [.github/workflows/python-integration-tests.yml:12-18]().

| Provider | Python Trigger Path | .NET Trigger Path |
| :--- | :--- | :--- |
| **OpenAI** | `python/packages/openai/**` | `dotnet/src/Microsoft.Agents.AI.OpenAI/**` |
| **Azure AI / Foundry** | `python/packages/foundry/**` | `dotnet/src/Microsoft.Agents.AI.Foundry/**` |
| **Cosmos DB** | `python/packages/azure-cosmos/**` | `dotnet/src/Microsoft.Agents.AI.CosmosNoSql/**` |

Sources: [.github/workflows/python-merge-tests.yml:59-88](), [.github/workflows/dotnet-build-and-test.yml:51-73]()

### Sample Validation and Verification Tooling

A core component of the framework's integration and regression testing is automated sample verification. Samples are treated as living integration tests to ensure that getting-started guides, agent code, and workflow examples remain functional across releases.

- **.NET Sample Verification (`verify-samples`)**: Located in `dotnet/eng/verify-samples/`, this automated utility builds and runs sample projects (e.g., `01-get-started`, `02-agents`, `03-workflows`) [.github/workflows/dotnet-verify-samples.yml:70-96](). It supports:
  - **Deterministic Checks (`MustContain`)**: Verifies exact string markers and required section outputs [.github/workflows/dotnet-verify-samples.yml:81-96]().
  - **AI-Powered Verification (`ExpectedOutputDescription`)**: Employs an `AIAgent` verifier instance initialized via client configurations to semantically evaluate stdout/stderr against natural language expectations [.github/workflows/dotnet-verify-samples.yml:91-112]().
  - **Interactive Inputs**: Feeds predefined console inputs with configurable delays for interactive agent loops [.github/workflows/dotnet-verify-samples.yml:91-99]().
  - **Artifact Generation**: Outputs detailed sequential logs (`results.log`), CSV summaries (`results.csv`), and Markdown reports (`results.md`) suitable for GitHub job summaries [.github/workflows/dotnet-verify-samples.yml:91-132]().

**Dotnet Sample Verification Execution Architecture** (Bridging Natural Language Space to Code Entity Space)
```mermaid
graph TB
subgraph "Natural Language Space"
    NLStart["Sample Verification Request"]
    NLVerify["Semantic Verification Engine"]
end

subgraph "Code Entity Space [dotnet/eng/verify-samples/]"
    ProgramMain["Program.cs"]
    VerifyOptions["VerifyOptions.Parse()"]
    Orchestration["AgentsSamples.cs"]
    ConsoleRep["ConsoleReporter"]
    LogWriter["LogFileWriter"]
end

NLStart --> ProgramMain
ProgramMain --> VerifyOptions
VerifyOptions --> Orchestration
Orchestration --> ConsoleRep
Orchestration --> LogWriter
NLVerify -.->|"Evaluates output"| Orchestration
```

Sources: [.github/workflows/dotnet-verify-samples.yml:81-135]()

- **Python Sample Validation (`sample_validation`)**: Located in `python/scripts/sample_validation/`, this utility validates Python sample subdirectories (e.g., `01-get-started`, `02-agents`, `harness`) [.github/workflows/python-sample-validation.yml:49-163](). It uses dynamic workflow executors and playbook records to test sample execution deterministically or via AI-assisted validation [.github/workflows/python-sample-validation.yml:47-50]().

**Python Sample Validation Code Space Bridge** (Bridging Natural Language Space to Code Entity Space)
```mermaid
graph TB
subgraph "Natural Language Space"
    NLPPlaybook["Sample Playbook Generation"]
    NLEval["AI Behavior Validation"]
end

subgraph "Code Entity Space [python/scripts/sample_validation/]"
    MainModule["__main__.py"]
    DiscoveryMod["discovery.py"]
    WorkflowMod["workflow.py"]
    ExecutorMod["create_dynamic_workflow_executor.py"]
    ModelsMod["models.py"]
end

NLPPlaybook --> MainModule
MainModule --> DiscoveryMod
MainModule --> WorkflowMod
WorkflowMod --> ExecutorMod
ExecutorMod --> ModelsMod
NLEval -.->|"Evaluates run results"| WorkflowMod
```

Sources: [.github/workflows/python-sample-validation.yml:47-60](), [.github/workflows/python-sample-validation.yml:114-117]()

---

## Coverage Requirements

### Thresholds and Enforcement

The framework enforces strict code coverage requirements to maintain quality standards:
- **.NET Threshold**: Minimum 80% coverage requirement [.github/workflows/dotnet-build-and-test.yml:20]().
- **Python Threshold**: Minimum 85% coverage requirement [.github/workflows/python-test-coverage.yml:24]().

### Reporting Pipeline

1. **Collection**: Test runs execute with coverage flags yielding XML coverage reports [.github/workflows/python-test-coverage.yml:50]().
2. **Persistence**: Coverage XML reports are uploaded as build artifacts [.github/workflows/python-test-coverage.yml:53-61]().
3. **Posting**: Reports are checked against thresholds via `.github/scripts/python_check_coverage.py` and uploaded to GitHub Code Coverage [.github/workflows/python-test-coverage.yml:51-84]().

Sources: [.github/workflows/dotnet-build-and-test.yml:19-21](), [.github/workflows/python-test-coverage.yml:20-84]()

---

## Matrix Testing

The framework utilizes GitHub Actions strategy matrices to ensure multi-environment compatibility.

### .NET Matrix
- **Operating Systems**: `ubuntu-latest`, `windows-latest` [.github/workflows/dotnet-build-and-test.yml:106-109]().
- **Frameworks**: `net10.0`, `net9.0`, `net8.0`, and `net472` [.github/workflows/dotnet-build-and-test.yml:106-109]().
- **Configurations**: `Debug` and `Release` [.github/workflows/dotnet-build-and-test.yml:106-109]().

### Python Matrix
- **Python Versions**: `3.11`, `3.12`, `3.13`, `3.14`, `3.15` [.github/workflows/python-tests.yml:69]().
- **Operating Systems**: `ubuntu-latest`, `windows-latest` [.github/workflows/python-tests.yml:71]().

Sources: [.github/workflows/dotnet-build-and-test.yml:106-109](), [.github/workflows/python-tests.yml:67-76]()

---

## Code Quality Standards

Static analysis, linting, and formatting checks complement functional testing:

- **Python Quality Tools**: Pre-commit hooks via `j178/prek-action` [.github/workflows/python-code-quality.yml:49-55](), static type checking with Pyright (`poe check-packages`) [.github/workflows/python-code-quality.yml:82-83](), type checking with `mypy` [.github/workflows/python-code-quality.yml:142-143](), and markdown code snippet linting [.github/workflows/python-code-quality.yml:113-114]().
- **.NET Quality Tools**: `dotnet format` verification in CI [.github/workflows/dotnet-build-and-test.yml:131-137](), alongside automated CodeQL security scanning for C# and Python [.github/workflows/codeql-analysis.yml:24-27]().

Sources: [.github/workflows/python-code-quality.yml:19-144](), [.github/workflows/codeql-analysis.yml:24-27]()

---

## Release Process and Asset Validation

Automated workflows ensure published artifacts are valid and installable:
- **Package Install Check**: Temporary .NET console applications verify that `dotnet pack` outputs install and reference cleanly [.github/workflows/dotnet-build-and-test.yml:138-154]().
- **Python Release Assets**: Workflows trigger on version tags to build distributions and verify meta-package installation robustness across supported Python versions [.github/workflows/python-tests.yml:113-187]().

Sources: [.github/workflows/dotnet-build-and-test.yml:138-154](), [.github/workflows/python-tests.yml:113-187]()

---


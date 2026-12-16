<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Release Process · fetched 2026-11-13 -->

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-dependency-bounds.yml](.github/workflows/python-dependency-bounds.yml)
- [.github/workflows/python-dependency-maintenance.yml](.github/workflows/python-dependency-maintenance.yml)
- [dotnet/nuget/nuget-package.props](dotnet/nuget/nuget-package.props)
- [dotnet/src/Microsoft.Agents.AI.Abstractions/Microsoft.Agents.AI.Abstractions.csproj](dotnet/src/Microsoft.Agents.AI.Abstractions/Microsoft.Agents.AI.Abstractions.csproj)
- [dotnet/src/Microsoft.Agents.AI.OpenAI/Microsoft.Agents.AI.OpenAI.csproj](dotnet/src/Microsoft.Agents.AI.OpenAI/Microsoft.Agents.AI.OpenAI.csproj)
- [dotnet/src/Microsoft.Agents.AI.Workflows.Declarative/Microsoft.Agents.AI.Workflows.Declarative.csproj](dotnet/src/Microsoft.Agents.AI.Workflows.Declarative/Microsoft.Agents.AI.Workflows.Declarative.csproj)
- [dotnet/src/Microsoft.Agents.AI.Workflows.Generators/Microsoft.Agents.AI.Workflows.Generators.csproj](dotnet/src/Microsoft.Agents.AI.Workflows.Generators/Microsoft.Agents.AI.Workflows.Generators.csproj)
- [dotnet/src/Microsoft.Agents.AI.Workflows/Microsoft.Agents.AI.Workflows.csproj](dotnet/src/Microsoft.Agents.AI.Workflows/Microsoft.Agents.AI.Workflows.csproj)
- [dotnet/src/Microsoft.Agents.AI/Microsoft.Agents.AI.csproj](dotnet/src/Microsoft.Agents.AI/Microsoft.Agents.AI.csproj)
- [dotnet/tests/Microsoft.Agents.AI.UnitTests/Microsoft.Agents.AI.UnitTests.csproj](dotnet/tests/Microsoft.Agents.AI.UnitTests/Microsoft.Agents.AI.UnitTests.csproj)
- [python/.github/skills/agent-framework-py-release/SKILL.md](python/.github/skills/agent-framework-py-release/SKILL.md)
- [python/scripts/dependencies/README.md](python/scripts/dependencies/README.md)
- [python/scripts/dependencies/_dependency_bounds_lower_impl.py](python/scripts/dependencies/_dependency_bounds_lower_impl.py)
- [python/scripts/dependencies/_dependency_bounds_release_impl.py](python/scripts/dependencies/_dependency_bounds_release_impl.py)
- [python/scripts/dependencies/_dependency_bounds_runtime.py](python/scripts/dependencies/_dependency_bounds_runtime.py)
- [python/scripts/dependencies/_dependency_bounds_upper_impl.py](python/scripts/dependencies/_dependency_bounds_upper_impl.py)
- [python/scripts/dependencies/detect_version_bumps.py](python/scripts/dependencies/detect_version_bumps.py)
- [python/scripts/dependencies/tests/test_dependency_bounds_release.py](python/scripts/dependencies/tests/test_dependency_bounds_release.py)
- [python/scripts/dependencies/tests/test_dependency_bounds_runtime.py](python/scripts/dependencies/tests/test_dependency_bounds_runtime.py)
- [python/scripts/dependencies/tests/test_detect_version_bumps.py](python/scripts/dependencies/tests/test_detect_version_bumps.py)
- [python/scripts/dependencies/validate_dependency_bounds.py](python/scripts/dependencies/validate_dependency_bounds.py)
- [python/scripts/prepare_release.py](python/scripts/prepare_release.py)
- [python/scripts/tests/test_prepare_release.py](python/scripts/tests/test_prepare_release.py)
- [python/shared_tasks.toml](python/shared_tasks.toml)

</details>



This document details the release process for the Microsoft Agent Framework across both .NET and Python implementations. It covers versioning schemes, package building, automated API compatibility validation checks, dependency range enforcement, and release workflows.

---

## 1. Release Overview and Architecture

The framework maintains parallel release pipelines for Python and .NET, sharing common goals of strict API compatibility, automated regression testing, dependency bound enforcement, and consistent packaging targets (PyPI for Python, NuGet.org for .NET).

- **.NET Packages**: Centrally versioned via `dotnet/nuget/nuget-package.props` [dotnet/nuget/nuget-package.props:1-11](), utilizing MSBuild package validation, SourceLink integration, and Roslyn public API analyzers [dotnet/nuget/nuget-package.props:16-24, 53-69]().
- **Python Packages**: Managed in a monorepo structure with `uv`-based dependency management and automated release-gate validation via `python/scripts/dependencies/validate_dependency_bounds.py` [python/scripts/dependencies/README.md:1-29](), governed by change detection scripts and release workflow validation [python/.github/skills/agent-framework-py-release/SKILL.md:1-60]().

Sources: `[dotnet/nuget/nuget-package.props:1-24]`, `[python/scripts/dependencies/README.md:1-29]`, `[python/.github/skills/agent-framework-py-release/SKILL.md:1-60]`

---

## 2. Version Numbering and Configuration

### .NET Centralized Versioning
All .NET projects derive their package properties, version prefixes, and validation baselines from `dotnet/nuget/nuget-package.props` [dotnet/nuget/nuget-package.props:1-12](). 

- **Version Properties**: Defines `<VersionPrefix>`, `<RCNumber>`, and conditional `<PackageVersion>` generation based on release candidate flags (`IsReleaseCandidate`) or release states (`IsReleased`) [dotnet/nuget/nuget-package.props:4-10]().
- **Baseline Configuration**: Sets `<PackageValidationBaselineVersion>` to track backwards compatibility against published NuGet versions [dotnet/nuget/nuget-package.props:15-17]().

```mermaid
graph TD
    subgraph "Natural Language Space: .NET Centralized Versioning Configuration"
        A["Version Prefix & Release Candidate Flags"]
        B["API Compatibility Baseline Tracking"]
    end

    subgraph "Code Entity Space [dotnet/nuget/nuget-package.props]"
        VP["VersionPrefix 1.28.0"]
        RC["RCNumber 1"]
        DS["DateSuffix 261106"]
        Cond["PackageVersion Conditional Evaluator"]
        Base["PackageValidationBaselineVersion 1.0.0"]
    end

    subgraph "Build Targets Space"
        Build["dotnet build / pack"]
        Validate["ValidatePublicApiBaselineFiles"]
        Audit["NuGetAudit"]
    end

    A --> VP
    A --> RC
    A --> DS
    VP --> Cond
    RC --> Cond
    DS --> Cond
    Cond --> Build
    B --> Base
    Base --> Validate
    Build --> Validate
    Build --> Audit
```
Sources: `[dotnet/nuget/nuget-package.props:1-32]`, `[dotnet/src/Microsoft.Agents.AI/Microsoft.Agents.AI.csproj:1-6]`

### Python Package Status Tracking and Versioning
Python releases rely on CHANGELOG-driven selective bumping as defined in `python/.github/skills/agent-framework-py-release/SKILL.md` [python/.github/skills/agent-framework-py-release/SKILL.md:13-20]() and validated by scripts under `python/scripts/dependencies/` [python/scripts/dependencies/README.md:13-28](). Unlike uniform lockstep releases, individual packages only bump their versions when they contain active changelog entries, with exceptions for core-coupled root packages [python/.github/skills/agent-framework-py-release/SKILL.md:17-20]().

Sources: `[python/.github/skills/agent-framework-py-release/SKILL.md:13-60]`, `[python/scripts/dependencies/README.md:13-28]`

---

## 3. API Compatibility and Quality Gates

### Python Release Validation and Dependency Probes
Python release validation is orchestrated through `python/scripts/dependencies/validate_dependency_bounds.py` and `_dependency_bounds_release_impl.py` [python/scripts/dependencies/README.md:13-31]().

```mermaid
graph TB
    subgraph "Natural Language Space: Python Release Quality Gate"
        P1["Changelog-driven version change detection"]
        P2["Dependency lower and upper bound verification"]
    end

    subgraph "Code Entity Space [python/scripts/dependencies/validate_dependency_bounds.py]"
        CLI["validate_dependency_bounds.py --mode release"]
        ReleaseImpl["_dependency_bounds_release_impl.py"]
    end

    subgraph "Validation & Probe Space [python/scripts/dependencies/_dependency_bounds_runtime.py]"
        Discover["Discover changed package metadata"]
        Resolve["Resolve lowest-direct and highest strategies"]
        Probe["Run isolated import and type-check probes"]
        Report["Generate JSON results"]
    end

    P1 --> CLI
    P2 --> CLI
    CLI --> ReleaseImpl
    ReleaseImpl --> Discover
    Discover --> Resolve
    Resolve --> Probe
    Probe --> Report
```
Sources: `[python/scripts/dependencies/README.md:13-31]`, `[python/scripts/dependencies/_dependency_bounds_runtime.py:1-64]`, `[python/scripts/dependencies/tests/test_dependency_bounds_release.py:1-24]`

- **Release Mode Probes**: The `release` mode refreshes `uv.lock`, finds changed package metadata relative to the base reference, and verifies lower and upper bounds via `lowest-direct` and `highest` import strategies [python/scripts/dependencies/README.md:20-31]().
- **Concurrency**: Probes execute concurrently under a strict execution deadline [python/scripts/dependencies/README.md:39-39]().

Sources: `[python/scripts/dependencies/README.md:20-39]`

### .NET Public API Validation
.NET projects enforce compatibility during `dotnet build` and `dotnet pack` using Roslyn-based analyzers configured in `dotnet/nuget/nuget-package.props` [dotnet/nuget/nuget-package.props:65-82]().

```mermaid
graph TD
    subgraph "Build System Space [dotnet/nuget/nuget-package.props]"
        Prop["PackageValidationBaselineVersion"]
        Analyzer["Microsoft.CodeAnalysis.PublicApiAnalyzers"]
        Shipped["PublicAPI.Shipped.txt"]
        Unshipped["PublicAPI.Unshipped.txt"]
    end

    subgraph "Compilation & Validation"
        CoreCompile["CoreCompile Target"]
        ValidateApi["ValidatePublicApiBaselineFiles Target"]
        PackTarget["Pack Target (ValidateNoUnshippedPublicApis)"]
    end

    Prop --> CoreCompile
    Analyzer --> CoreCompile
    Shipped --> ValidateApi
    Unshipped --> ValidateApi
    ValidateApi --> CoreCompile
    CoreCompile --> PackTarget
```
Sources: `[dotnet/nuget/nuget-package.props:16-24]`, `[dotnet/nuget/nuget-package.props:65-82]`, `[dotnet/src/Microsoft.Agents.AI/Microsoft.Agents.AI.csproj:1-6]`

- **PublicAPI Shipped/Unshipped Files**: Released projects reference `PublicAPI.Shipped.txt` and `PublicAPI.Unshipped.txt` to track public APIs [dotnet/nuget/nuget-package.props:67-70]().
- **API Baseline Validation**: The `ValidatePublicApiBaselineFiles` target ensures required baseline files exist before compilation [dotnet/nuget/nuget-package.props:72-78]().

Sources: `[dotnet/nuget/nuget-package.props:67-82]`, `[dotnet/src/Microsoft.Agents.AI/Microsoft.Agents.AI.csproj:1-6]`

---

## 4. Release Automation and Dependency Maintenance

Releases and dependency upgrades are coordinated through automated GitHub Actions workflows and local Poe tasks (`python/shared_tasks.toml` [python/shared_tasks.toml:21-31]()).

- **Dependency Maintenance**: `.github/workflows/python-dependency-maintenance.yml` runs automated checks to repin dev dependencies, refresh `uv.lock`, run dependency bounds test scenarios, and validate upper bounds [.github/workflows/python-dependency-maintenance.yml:46-78]().
- **Report Generation**: Results are uploaded as workflow artifacts (`dependency-bounds-test-results.json` and `dependency-range-results.json`), creating issues or PRs when failures or updates occur [.github/workflows/python-dependency-maintenance.yml:79-157]().

Sources: `[.github/workflows/python-dependency-maintenance.yml:46-157]`, `[python/scripts/dependencies/README.md:81-95]`, `[python/shared_tasks.toml:21-31]`

---


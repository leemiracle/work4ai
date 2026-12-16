<!-- source: DeepWiki mcp.deepwiki.com · repo secdev/scapy · page 6 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/ci/check_commits.sh](.config/ci/check_commits.sh)
- [.config/ci/install.sh](.config/ci/install.sh)
- [.config/ci/test.sh](.config/ci/test.sh)
- [.config/mypy/mypy.ini](.config/mypy/mypy.ini)
- [.config/mypy/mypy_check.py](.config/mypy/mypy_check.py)
- [.config/mypy/mypy_deployment_stats.py](.config/mypy/mypy_deployment_stats.py)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/unittests.yml](.github/workflows/unittests.yml)
- [.readthedocs.yml](.readthedocs.yml)
- [.travis.yml](.travis.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scapy/autorun.py](scapy/autorun.py)
- [scapy/tools/UTscapy.py](scapy/tools/UTscapy.py)
- [tox.ini](tox.ini)

</details>



This page provides a comprehensive overview of the development and testing infrastructure used in the Scapy project. It covers the custom UTScapy framework, the environment matrix managed via Tox, the CI/CD pipeline details, and contribution guidelines for the codebase.

## Testing Framework

Scapy employs a dedicated testing system called **UTScapy** (Unit Test Scapy), purpose-built to test packet manipulation and protocol dissections. Unlike generic testing frameworks, UTScapy is tailored for networking protocols, supporting features like root-level tests, virtual CAN interfaces, and diverse output formats.

### UTScapy Test Organization

UTScapy structures tests hierarchically to manage thousands of test cases efficiently:

- **TestCampaign**: Represents a top-level test collection or test file (`.uts`), encapsulating the overall test run.  
- **TestSet**: Logical subgroupings within a campaign grouping related tests (e.g., "IPv4 Tests").  
- **UnitTest**: Atomic test units containing Scapy commands and assertions.  

This layered design allows grouping, selective execution based on keywords (like `needs_root` or `vcan_socket`), and extensive customization of test output formats including TEXT, ANSI, HTML, LaTeX, and XUNIT reports.

### Test Hierarchy Mapping

The diagram below illustrates the relationship between these test classes implemented in the UTScapy tool:

```mermaid
classDiagram
    class "TestCampaign" {
        +title: String
        +filename: String
        +campaign: List[TestSet]
        +keywords: Set
        +preexec: String
        +add_testset(ts)
    }
    
    class "TestSet" {
        +name: String
        +tests: List[UnitTest]
        +keywords: Set
        +add_test(ut)
    }
    
    class "UnitTest" {
        +name: String
        +test: String
        +result: String
        +duration: Float
        +keywords: Set
        +prepare()
    }
    
    "TestCampaign" "1" *-- "many" "TestSet" : contains
    "TestSet" "1" *-- "many" "UnitTest" : contains
```

UTScapy executes tests using a customized interactive interpreter (`ScapyAutorunInterpreter`), which runs Scapy commands within a controlled environment capturing output. Output capture uses the `StringWriter` utility, which mocks `sys.stdout` and `sys.stderr` to store session output and facilitate report generation.  

For comprehensive details on the .uts file format, test campaign structure, keywords, output formats, and the autorun interpreter, please see the dedicated page [UTScapy Testing Framework](#6.1).

Sources: [scapy/tools/UTscapy.py:223-305](), [scapy/autorun.py:45-168]()

---

## Tox Environment Matrix

Scapy leverages the Python tool **Tox** to orchestrate its testing environments, ensuring coverage over a broad matrix of Python versions, operating systems, and privilege levels.

### Matrix Dimensions

- **Python Versions**: Supports Python 3.7 through 3.14, including PyPy 3.11 (noted in tox but currently commented).  
- **Operating Systems**: Linux, BSD variants (including macOS, FreeBSD, OpenBSD, NetBSD), and Windows.  
- **Privilege Modes**: Tests executed as root (via `sudo`) or non-root user.  

The `tox.ini` configuration defines this environment matrix, as well as managing dependencies, platform-specific modifiers, and the commands to invoke UTScapy runs with appropriate `.utsc` configuration files per platform.

### Specialized Environments

- The `py38-isotp_kernel_module` environment installs Linux kernel modules (`can`, `can-isotp`) and supporting tools (`can-utils`) to enable automotive protocol tests that require kernel-level support.

- Various environments exist for code quality checks: `flake8` (style), `spell` (grammar), `twine` (package checks), and `gitarchive` (source archive testing).

```mermaid
flowchart TD
    tox_ini_toxfile["tox.ini: envlist and testenv"]
    tox_ini_toxfile --> env_matrix["Matrix: py{37..314}-{linux,bsd,windows}-{non_root,root}"]
    env_matrix --> ut_scapy_test["Invokes: scapy.tools.UTscapy with platform config"]
    env_matrix --> isotp_kernel["py38-isotp_kernel_module: kernel module install & UTScapy run"]
    env_matrix --> quality_checks["flake8, spell, twine, gitarchive..."]
```

For more information on the environment specifics per platform, see [Platform-Specific Testing](#6.2).

Sources: [tox.ini:7-83]()

---

## CI/CD Pipeline

Scapy's Continuous Integration and Delivery leverages **GitHub Actions** combined with `tox` and specialized scripts to automate testing and validation on every push or pull request.

### CI Workflow Overview

- Triggered on pushes and pull requests targeting the `master` branch.  
- Multiple jobs coordinate static checks and test runs:  

    - **Commit**: Validates commit quality and commit message trailers.  
    - **SPDX**: Verifies SPDX license identifiers in files.  
    - **Health**: Runs code style (`flake8`), grammar (`codespell`), packaging checks (`twine`), and source archive tests.  
    - **Docs**: Builds HTML documentation via Sphinx.  
    - **Mypy**: Executes static typing analysis with `mypy`.  
    - **UTScapy**: Runs the core test matrix across Linux, macOS, and Windows with various Python versions and modes (root/non-root).  
    - **Cryptography**: Runs tests specific to the `pyca/cryptography` variant to ensure interoperability.  

### CI to Code Relation Diagram

Below, the relationship between workflow jobs, their execution environment, and the invoked scripts/tools is mapped:

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow (.github/workflows/unittests.yml)"
        TR["Trigger: push/PR on master"] --> CM["Commit Validation Job"]
        TR --> SPDX["SPDX Check Job"]
        TR --> HLTH["Health Check Job"]
        TR --> DOCS["Documentation Build Job"]
        TR --> MYPY["Mypy Type Checking Job"]
        TR --> UTS["UTScapy Matrix Test Job"]
        TR --> CRYPTO["Cryptography Integration Test"]
        
        UTS --> LINUX["Linux/macOS Runner"]
        UTS --> WINDOWS["Windows Runner"]
    end
    
    subgraph "Code Entity"
        CM --> CHECK_COMMITS[".config/ci/check_commits.sh"]
        HLTH --> FLK8["tox -e flake8"]
        HLTH --> SPELL["tox -e spell"]
        HLTH --> TWINE["tox -e twine"]
        HLTH --> GITARC["tox -e gitarchive"]
        MYPY --> MYPY_CHECK[".config/mypy/mypy_check.py"]
        LINUX --> TEST_SH[".config/ci/test.sh"]
        WINDOWS --> TEST_PS1[".config/ci/test.ps1"]
        TEST_SH --> UTSCAPY["scapy.tools.UTscapy"]
        TEST_PS1 --> UTSCAPY
    end
```

The `.config/ci/test.sh` script sets up environment variables and invokes `tox` in the appropriate environment. It detects platform characteristics (like virtual CAN availability and kernel modules) to adjust UTScapy flags dynamically. On Linux, it verifies `vcan` module availability, handles firewall peculiarities, and configures OpenSSL for tests. [ .github/workflows/unittests.yml:1-190 ](), [ .config/ci/test.sh:1-121 ]()

For an in-depth explanation of the CI/CD tools and workflows, see [CI/CD Pipeline](#6.3).

Sources: [.github/workflows/unittests.yml:1-190](), [.config/ci/test.sh:1-121]()

---

## Platform-Specific Testing

Scapy adapts its tests to the capabilities and quirks of different operating systems. Separate configuration files (`.utsc` files) specify tests relevant for:

- Linux: Using `linux.utsc` with options like TShark integration, virtual CAN socket checks.  
- Windows: `windows.utsc` and `windows2.utsc` cater to Windows-specific networking and limitations.  
- BSD/macOS/Solaris: `bsd.utsc` covers available features and disables tests for unsupported interfaces or kernel module loads.  

A test socket mockup framework is included to emulate socket behaviors not natively supported on certain platforms, enabling consistent testing of complex features like CAN or ISOTP protocols.

Performance and benchmark tests are also part of the suites, adjusting to environment constraints.

For full details, see [Platform-Specific Testing](#6.2).

---

## Type Checking and Static Analysis

Scapy maintains type safety and code correctness by integrating **MyPy** static typing into the development workflow.

- A dedicated MyPy config file `.config/mypy/mypy.ini` disables checks on internal or problematic modules.  
- `tox` environments run MyPy across code variants and platforms.  
- The `.config/mypy/mypy_check.py` script orchestrates platform-specific invocation of MyPy to detect typing regressions or errors.  
- Statistics on typing coverage are generated by `.config/mypy/mypy_deployment_stats.py` to monitor progress.

This process helps maintain code quality amid dynamic protocol dissections and complex inheritance hierarchies.

Sources: [.config/mypy/mypy.ini](), [.config/mypy/mypy_check.py](), [.config/mypy/mypy_deployment_stats.py]()

---

## Contribution Guidelines

The project adopts a rigorous but collaborative approach to accepting contributions. Guidelines include:

- **AI Assistance Disclosure**: All commits must include an `AI-Assisted: (yes/no) [tool]` tag in commit messages to disclose usage of AI tools. This improves transparency and code review accuracy.  
- **Testing Requirements**: New features and bug fixes must include corresponding UTScapy tests, even very simple ones, to ensure long-term stability. Tests must avoid using the underscore `_` variable to prevent interference.  
- **Performance Sensitivity**: Core components (e.g., `Packet.__init__`) are performance-critical; contributors must avoid expensive operations that could degrade packet dissection speed or memory usage.  
- **Coding Style**: Code must conform to PEP-8 and pass `flake8` checks. Tools like `pylint` are encouraged.  
- **Logging Practices**: Use `log_interactive` for console-only debug logs, `log_runtime` for runtime events, and keep packet dissection logs at `INFO` level or below unless security-critical.  
- **Protocol Location**: New protocols should go into `scapy/layers` (common networks) or `scapy/contrib` (specialized).  
- **Documentation**: Contributions should be documented and include API reference updates via Sphinx tools.  

For full recommendations and contribution process details, see the `CONTRIBUTING.md` and the PR template.

Sources: [CONTRIBUTING.md:1-155](), [.github/PULL_REQUEST_TEMPLATE.md:1-16]()

---

## Summary

The development and testing ecosystem in Scapy is carefully designed to address:

- Complexity of network protocol testing using the customized **UTScapy Testing Framework**.  
- Comprehensive multi-platform coverage orchestrated via **Tox** with platform-specific `.utsc` test configuration files.  
- Rigorous automation through **GitHub Actions** combined with Tox and shell scripts that interface with UTScapy.  
- Continuous static type checking and code style enforcement.  
- Clear guidelines and expectations for contributors to maintain high code quality and performance.  

For detailed technical explanations and usage instructions for each of these subsystems, please see the child pages:

- [UTScapy Testing Framework](#6.1)  
- [Platform-Specific Testing](#6.2)  
- [CI/CD Pipeline](#6.3)  

---

# Diagram: Bridge between Natural Language Topics and Code Entities

```mermaid
flowchart TD
    NL_UTScapy["UTScapy Testing Framework"]
    NL_Tox["Tox Environment Matrix"]
    NL_CICD["CI/CD Pipeline"]
    NL_Contribution["Contribution Guidelines"]
    
    CE_UTScapy["scapy.tools.UTscapy (TestCampaign, TestSet, UnitTest)"]
    CE_Autorun["scapy.autorun (ScapyAutorunInterpreter, StringWriter)"]
    CE_ToxIni["tox.ini"]
    CE_TestShell[".config/ci/test.sh"]
    CE_GHA[".github/workflows/unittests.yml"]
    CE_ContribMD["CONTRIBUTING.md"]

    NL_UTScapy --> CE_UTScapy
    NL_UTScapy --> CE_Autorun
    NL_Tox --> CE_ToxIni
    NL_Tox --> CE_TestShell
    NL_CICD --> CE_GHA
    NL_CICD --> CE_TestShell
    NL_Contribution --> CE_ContribMD
```

Sources: [scapy/tools/UTscapy.py](), [scapy/autorun.py](), [tox.ini](), [.config/ci/test.sh](), [.github/workflows/unittests.yml](), [CONTRIBUTING.md]()

---

# Diagram: Detailed CI/CD Pipeline Flow to Code Execution

```mermaid
flowchart TD
    GA["GitHub Actions (unittests.yml)"]
    GA --> CheckCommits["Commit Validation (.config/ci/check_commits.sh)"]
    GA --> SPDXCheck["SPDX License Check (bash scripts)"]
    GA --> HealthChecks["Health Checks"]
    GA --> Docs["Docs Build (tox -e docs)"]
    GA --> MypyCheck["MyPy Type Checks (.config/mypy/mypy_check.py)"]
    GA --> UTScapyMatrix["UTScapy Matrix Jobs"]
    GA --> Cryptography["Cryptography variant tests"]

    HealthChecks --> Flake8["tox -e flake8"]
    HealthChecks --> Spell["tox -e spell"]
    HealthChecks --> Twine["tox -e twine"]
    HealthChecks --> GitArchive["tox -e gitarchive"]

    UTScapyMatrix --> LinuxTest["Linux/macOS tests: .config/ci/test.sh"]
    UTScapyMatrix --> WinTest["Windows tests: .config/ci/test.ps1"]

    LinuxTest --> ToxExec["tox -e pyXX-linux-{root,non_root}"]
    WinTest --> ToxExecWin["tox -e pyXX-windows-{root,non_root}"]

    ToxExec --> UTScapyRun["scapy.tools.UTscapy -c platform.utsc"]

    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class CheckCommits,SPDXCheck,Flake8,Spell,Twine,GitArchive,MypyCheck,ToxExec,ToxExecWin,UTScapyRun codeEntity
```

This flow demonstrates the orchestration from GitHub Actions trigger to the test execution scripts and eventually to the UTScapy Python tool performing the actual tests.

Sources: [.github/workflows/unittests.yml](), [.config/ci/test.sh](), [tox.ini](), [scapy/tools/UTscapy.py]()

---

This page provides the top-level overview for Scapy's development and testing infrastructure. Please consult the linked child pages for detailed technical explanations and instructions.

---


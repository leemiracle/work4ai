<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx · page 9 CI/CD and Release Process · fetched 2026-11-19 -->

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/copilot-setup-steps.yml](.github/workflows/copilot-setup-steps.yml)
- [.github/workflows/create_release.yml](.github/workflows/create_release.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/preview_source_dist_test.yml](.github/workflows/preview_source_dist_test.yml)
- [.github/workflows/release_linux_cibw.yml](.github/workflows/release_linux_cibw.yml)
- [.github/workflows/release_macos_cibw.yml](.github/workflows/release_macos_cibw.yml)
- [.github/workflows/release_pyodide_cibw.yml](.github/workflows/release_pyodide_cibw.yml)
- [.github/workflows/release_sdist.yml](.github/workflows/release_sdist.yml)
- [.github/workflows/release_windows_cibw.yml](.github/workflows/release_windows_cibw.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/win_no_exception_ci.yml](.github/workflows/win_no_exception_ci.yml)

</details>



This document provides a high-level overview of ONNX's continuous integration, automated testing, code quality enforcement, release orchestration, and security compliance workflows. The ONNX repository utilizes GitHub Actions to automate code validation, cross-platform wheel building, security scanning, and package publishing.

For information about the underlying build system (CMake configuration, protobuf code generation, Python extensions), see [Build System](#8). For details on the test execution framework, see [Testing ONNX Models and Backends](#7).

## Big Picture: CI/CD Architecture

The ONNX automation pipeline is structured into several interconnected workflows that handle everything from pull request validation to weekly previews and official PyPI releases.

```mermaid
graph TB
    PR["Pull Request / Push"] --> MainCI["Main CI Workflow<br/>.github/workflows/main.yml"]
    PR --> Lint["Lint & Style Check<br/>.github/workflows/lint.yml"]
    PR --> CodeQL["Security Analysis<br/>.github/workflows/codeql.yml"]
    
    MainBranch["Push to main / rel-* / Schedule"] --> Release["Release Orchestration<br/>.github/workflows/create_release.yml"]
    
    Release --> LinuxBuild["Linux Release<br/>.github/workflows/release_linux_cibw.yml"]
    Release --> WinBuild["Windows Release<br/>.github/workflows/release_windows_cibw.yml"]
    Release --> MacBuild["macOS Release<br/>.github/workflows/release_macos_cibw.yml"]
    Release --> PyodideBuild["Pyodide Build<br/>.github/workflows/release_pyodide_cibw.yml"]
    Release --> SdistBuild["Source Dist<br/>.github/workflows/release_sdist.yml"]
    
    LinuxBuild --> Attest["SLSA Provenance<br/>actions/attest-build-provenance"]
    WinBuild --> Attest
    MacBuild --> Attest
    
    Attest --> Publish["PyPI / TestPyPI Publishing"]
```

**Sources**: [.github/workflows/main.yml:1-35](), [.github/workflows/lint.yml:5-22](), [.github/workflows/codeql.yml:1-17](), [.github/workflows/create_release.yml:5-60]()

---

## 9.1 Continuous Integration Workflows

The continuous integration pipeline validates every pull request and push across a comprehensive test matrix covering multiple operating systems, architectures, and Python versions (including free-threaded variants and release candidates). Workflows such as `.github/workflows/main.yml` execute test suites, build debug configurations with sanitizers, and verify static code expectations.

For detailed documentation on the main CI workflow, the test matrix (OS/Python/Architecture), pixi builds, downstream ONNX Runtime compatibility checks, and platform-specific testing configurations, see [Continuous Integration Workflows](#9.1).

**Sources**: [.github/workflows/main.yml:33-131](), [.github/workflows/win_no_exception_ci.yml:20-81]()

---

## 9.2 Release Orchestration and PyPI Publishing

Release orchestration manages the complex task of compiling binary wheels across diverse target environments (`cibuildwheel`), generating source distributions, building WebAssembly/Pyodide packages, producing SLSA build provenance attestations, and safely publishing to PyPI or TestPyPI via OpenSSF OIDC trusted publishers.

For detailed documentation on release workflows (`.github/workflows/create_release.yml`, `.github/workflows/release_linux_cibw.yml`, etc.), platform wheel compilation, artifact management, build provenance attestation, and publishing pipelines, see [Release Orchestration and PyPI Publishing](#9.2).

**Sources**: [.github/workflows/create_release.yml:70-151](), [.github/workflows/release_linux_cibw.yml:24-118](), [.github/workflows/release_sdist.yml:23-66]()

---

## 9.3 Code Quality and Linting Infrastructure

To maintain high code standards, the repository uses strict static analysis and formatting checks. The linting infrastructure runs tools such as `lintrunner`, `ruff`, `mypy`, `clang-format`, and `clang-tidy`, alongside custom repository scripts that verify auto-generated protocol buffer files, documentation, and operator code coverage.

For detailed documentation on `lintrunner` integration, style enforcement, pre-commit hooks, and custom tools under `tools/` and `onnx/defs/gen_doc.py`, see [Code Quality and Linting Infrastructure](#9.3).

**Sources**: [.github/workflows/lint.yml:38-118]()

---

## 9.4 Security and Compliance Automation

Security and compliance are continuously verified through automated scanning tools. This includes GitHub CodeQL code scanning for C++ and Python, OpenSSF Scorecard supply-chain security evaluation, CycloneDX Software Bill of Materials (SBOM) validation, and dependency reviews.

For detailed documentation on CodeQL analysis (`.github/workflows/codeql.yml`), OpenSSF Scorecard (`.github/workflows/scorecard.yml`), REUSE compliance, vulnerability scanning, and fuzzing workflows, see [Security and Compliance Automation](#9.4).

**Sources**: [.github/workflows/codeql.yml:26-88](), [.github/workflows/scorecard.yml:15-48](), [.github/workflows/lint.yml:23-37]()

---


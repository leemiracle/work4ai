<!-- source: DeepWiki mcp.deepwiki.com · repo lief-project/LIEF · page 7 Development & Testing · fetched 2026-11-16 -->

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/deploy.py](.github/deploy.py)
- [.github/workflows/android.yml](.github/workflows/android.yml)
- [.github/workflows/linux-x86-64.yml](.github/workflows/linux-x86-64.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/windows-all.yml](.github/workflows/windows-all.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [api/python/CMakeLists.txt](api/python/CMakeLists.txt)
- [cmake/LIEFDependencies.cmake](cmake/LIEFDependencies.cmake)
- [cmake/LIEFOptions.cmake](cmake/LIEFOptions.cmake)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [include/LIEF/config.h.in](include/LIEF/config.h.in)
- [scripts/windows/package_sdk.py](scripts/windows/package_sdk.py)
- [scripts/windows/py-x64.toml](scripts/windows/py-x64.toml)
- [scripts/windows/py-x86.toml](scripts/windows/py-x86.toml)
- [scripts/windows/run_ctest.py](scripts/windows/run_ctest.py)
- [src/ELF/Note.cpp](src/ELF/Note.cpp)
- [src/PE/signature/SignatureParser.cpp](src/PE/signature/SignatureParser.cpp)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/api/test_python.py](tests/api/test_python.py)
- [tests/elf/test_core.py](tests/elf/test_core.py)
- [tests/elf/test_notes.py](tests/elf/test_notes.py)
- [tests/macho/test_library_injection.py](tests/macho/test_library_injection.py)
- [tests/pe/test_exports_mod.py](tests/pe/test_exports_mod.py)
- [tests/pe/test_imports_mod.py](tests/pe/test_imports_mod.py)
- [tests/pe/test_tls_mod.py](tests/pe/test_tls_mod.py)
- [tests/utils.py](tests/utils.py)

</details>



This document covers LIEF's development infrastructure, testing frameworks, and continuous integration/continuous deployment (CI/CD) pipeline. The development infrastructure ensures code quality, cross-platform compatibility, and automated testing across multiple architectures and operating systems.

For information about the CMake build system and dependency management, see [Build System & Dependencies](#7.1). For details about testing frameworks and quality assurance processes, see [Testing Infrastructure](#7.2). For information about the CI/CD pipeline implementation, see [CI/CD Pipeline](#7.3).

---

## CI/CD Pipeline Architecture

LIEF employs a comprehensive multi-platform CI/CD pipeline implemented with GitHub Actions. The pipeline covers Linux, macOS, Windows, Android platforms, and pull request validations, ensuring cross-platform compatibility and automated quality assurance.

### Platform Coverage Matrix

The following diagram maps the natural language CI/CD workflows to their corresponding code artifacts and tools:

```mermaid
graph TB
    subgraph "GitHub_Actions_Workflows_(Natural_Language_Space)"
        LinuxX64["linux-x86-64.yml<br/>manylinux_2_28_x86_64"]
        MacOS["osx.yml<br/>macos-14 (x64 + arm64)"]
        Windows["windows-all.yml<br/>windows-2022 (x64 + x86)"]
        Android["android.yml<br/>Android (arm + arm64)"]
        PR["pr.yml<br/>Pull Request Validation"]
    end
    
    subgraph "Code_Entities_(Code_Space)"
        SDK["SDK_Artifacts<br/>.tar.gz / .zip"]
        Wheels["Python_Wheels<br/>api/python"]
        TestRunner["tests/run_pytest.py"]
        Deployer[".github/deploy.py"]
    end
    
    LinuxX64 --> SDK
    LinuxX64 --> Wheels
    LinuxX64 --> TestRunner
    LinuxX64 --> Deployer
    
    MacOS --> SDK
    MacOS --> Wheels
    MacOS --> TestRunner
    
    Windows --> SDK
    Windows --> Wheels
    Windows --> TestRunner
    
    Android --> SDK
    
    PR --> TestRunner
```

This design allows artifact production (SDKs and Python wheels), testing execution, and deployment automation to operate coordinated across platforms.

### Workflow Trigger Strategy

The pipeline’s workflows are triggered based on events and branch/commit criteria:

| Workflow           | Trigger                    | Skip Condition                      |
|--------------------|----------------------------|-----------------------------------|
| linux-x86-64.yml   | Push to `main`             | Skip if commit message includes `[skip-test]` |
| windows-all.yml     | Push to `main`             | Skip if commit message includes `[skip-test]` |
| windows-quick.yml   | All branches except `main` | No skip condition                 |
| pr.yml              | Pull request, manual dispatch | No skip condition                |

This strategy helps reduce redundant test runs while protecting `main` with rigorous automated testing.

---

## Testing Infrastructure

LIEF's testing infrastructure integrates several frameworks and strategies to uphold robust quality assurance for all supported formats and platforms.

### Test Execution Pipeline

Testing relies on environment variables to manage sample locations and build artifacts, orchestrating Python and C++ tests through multiple tools:

```mermaid
graph LR
    subgraph "Test_Configuration_(Code_Space)"
        Samples["tests/dl_samples.py"]
        Reqs["tests/requirements.txt"]
        PyConf["PYLIEF_CONF (TOML)"]
    end
    
    subgraph "Test_Execution"
        PyTest["python tests/run_pytest.py"]
        CTest["ctest --test-dir"]
        ToolsCheck["python tests/run_tools_check.py"]
        Fuzz["python tests/elf/fuzzing.py"]
    end
    
    subgraph "Environment_Variables"
        SDIR["LIEF_SAMPLES_DIR"]
        BDIR["LIEF_BUILD_DIR"]
    end
    
    Samples --> SDIR
    SDIR --> PyTest
    SDIR --> Fuzz
    BDIR --> CTest
    BDIR --> ToolsCheck
    Reqs --> PyTest
    PyConf --> PyTest
```

- **Python Testing** is mainly executed through `tests/run_pytest.py`, benefitting from sample binaries downloaded via `tests/dl_samples.py`.
- **C++ Testing** runs through `ctest` with build directory specified by `LIEF_BUILD_DIR`.
- **Tools Check** scripts validate supporting utilities.
- **Fuzz Testing** targets critical components (notably ELF parser) using `tests/elf/fuzzing.py` and the Melkor fuzzer.

### Fuzzing Integration

Automated fuzzing is integrated using the Melkor ELF fuzzer:

- The CMake `tests/CMakeLists.txt` includes an `ExternalProject_Add` for Melkor setup, triggering `make` to build the fuzzer.
- The python fuzzing script runs in CI to validate ELF parser robustness, consuming seeds like `ls`, `openssl`, and `nm` binaries.

### Test Sample Management

Large binary samples are stored outside the repository and dynamically downloaded at test time:

- The `tests/dl_samples.py` script downloads and caches the test fuzzing samples in `LIEF_SAMPLES_DIR`.
- This avoids bloating the repository while maintaining reproducible test environments.

---

## Build Caching and Optimization

The CI/CD pipeline utilizes caching layers and compiler launchers to speed up build times:

- **Linux/macOS:** Use `ccache` controlled by `CCACHE_DIR` (example: `/home/pylief/.ccache`), cached persistently in GitHub workflows for enhanced incremental build speed.
- **Windows:** Use `sccache` with dedicated cache directories and a persistent background server controlled by workflow steps (`sccache --start-server` and `sccache --stop-server`).

These optimizations significantly reduce build latency during CI runs.

---

## Deployment System

LIEF deployment automates the upload and distribution of built artifacts (SDK tarballs, Python wheels) to S3-compatible object storage, enabling public availability.

### Deployment Architecture Overview

The deployment is orchestrated by the `.github/deploy.py` script managing uploads via the `S3Manager` class:

| Method           | Purpose                                   | Code Location                  |
|------------------|-------------------------------------------|-------------------------------|
| `push_wheel()`   | Upload Python `.whl` files                | `.github/deploy.py:100-107`   |
| `push_sdk()`     | Upload SDK `.zip` or `.tar.gz`            | `.github/deploy.py:109-116`   |
| `upload_wheels_sdk()` | Traverse directories and upload matching files | `.github/deploy.py:145-162`  |
| `generate_index()`| Generate HTML index listing of artifacts | `.github/deploy.py:169-177`   |

This deployment tool is invoked at the end of platform-specific workflows inside Docker containers prepared for deployment, e.g., `liefproject/deploy`.

The deployment system creates artifact indexes and keeps the storage organized under `/sdk` and `/lief` prefixes.

---

## Summary Diagram: Development & Testing Infrastructure

```mermaid
graph TD
    subgraph "Natural_Language_Space"
      DevInfra["Development Infrastructure"]
      TestingFrameworks["Testing Frameworks"]
      CICD["CI/CD Pipeline"]
    end

    subgraph "Code_Entity_Space"
      CMakeLists["CMakeLists.txt (Build Configuration)"]
      ExternalDeps["cmake/LIEFDependencies.cmake (Third-party libs)"]
      PyBindingsCMake["api/python/CMakeLists.txt (Python Bindings)"]
      LinuxWorkflow[".github/workflows/linux-x86-64.yml"]
      MacOSWorkflow[".github/workflows/osx.yml"]
      WinWorkflow[".github/workflows/windows-all.yml"]
      TestsCMake["tests/CMakeLists.txt (Testing Setup)"]
      DeployPy[".github/deploy.py (Deployment Script)"]
      Fuzzing["Melkor Fuzzer (ExternalProject in tests/CMakeLists.txt)"]
      TestScripts["tests/run_pytest.py & tests/elf/fuzzing.py"]
    end

    DevInfra --> CMakeLists
    DevInfra --> ExternalDeps
    DevInfra --> PyBindingsCMake

    CICD --> LinuxWorkflow
    CICD --> MacOSWorkflow
    CICD --> WinWorkflow
    CICD --> DeployPy

    TestingFrameworks --> TestsCMake
    TestingFrameworks --> TestScripts
    TestingFrameworks --> Fuzzing

    LinuxWorkflow --> DeployPy
    MacOSWorkflow --> DeployPy
    WinWorkflow --> DeployPy
```

---

## References

- CMake build setup and dependencies: [CMakeLists.txt:1-180](), [cmake/LIEFDependencies.cmake:1-130](), [api/python/CMakeLists.txt:1-159]()
- GitHub Actions workflows: [.github/workflows/linux-x86-64.yml:1-179](), [.github/workflows/osx.yml:1-213](), [.github/workflows/windows-all.yml:1-191](), [.github/workflows/pr.yml:1-92]()
- Testing framework CMake and fuzzing integration: [tests/CMakeLists.txt:1-46]()
- Python testing utilities and sample management: [tests/utils.py:1-232]()
- Deployment Python script: [.github/deploy.py:1-180]()

---

For deep dives into the specific components described here, navigate to the child pages:

- [Build System & Dependencies](#7.1)
- [Testing Infrastructure](#7.2)
- [CI/CD Pipeline](#7.3)

---


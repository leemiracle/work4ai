<!-- source: DeepWiki mcp.deepwiki.com · repo iree-org/iree · page 8 Release, Packaging, and Ecosystem Integrations · fetched 2026-11-28 -->

# Release, Packaging, and Ecosystem Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/pkgci/build_linux_packages.sh](build_tools/pkgci/build_linux_packages.sh)
- [build_tools/python_deploy/README.md](build_tools/python_deploy/README.md)
- [build_tools/python_deploy/build_linux_packages.sh](build_tools/python_deploy/build_linux_packages.sh)
- [build_tools/python_deploy/build_macos_packages.sh](build_tools/python_deploy/build_macos_packages.sh)
- [build_tools/python_deploy/build_windows_packages.ps1](build_tools/python_deploy/build_windows_packages.ps1)
- [build_tools/python_deploy/compute_common_version.py](build_tools/python_deploy/compute_common_version.py)
- [build_tools/python_deploy/compute_local_version.py](build_tools/python_deploy/compute_local_version.py)
- [build_tools/python_deploy/generate_release_index.py](build_tools/python_deploy/generate_release_index.py)
- [build_tools/python_deploy/install_macos_deps.sh](build_tools/python_deploy/install_macos_deps.sh)
- [build_tools/python_deploy/install_windows_deps.ps1](build_tools/python_deploy/install_windows_deps.ps1)
- [build_tools/python_deploy/promote_whl_from_rc_to_final.py](build_tools/python_deploy/promote_whl_from_rc_to_final.py)
- [build_tools/python_deploy/pypi_deploy.sh](build_tools/python_deploy/pypi_deploy.sh)
- [build_tools/python_deploy/pypi_deploy_requirements.txt](build_tools/python_deploy/pypi_deploy_requirements.txt)
- [compiler/setup.py](compiler/setup.py)
- [compiler/version.json](compiler/version.json)
- [docs/website/.gitignore](docs/website/.gitignore)
- [integrations/tensorflow/python_projects/iree_tf/setup.py](integrations/tensorflow/python_projects/iree_tf/setup.py)
- [integrations/tensorflow/python_projects/iree_tflite/setup.py](integrations/tensorflow/python_projects/iree_tflite/setup.py)
- [runtime/setup.py](runtime/setup.py)
- [runtime/version.json](runtime/version.json)

</details>



This page provides a high-level overview of the IREE release process, the types of Python packages produced, the versioning scheme used, key framework integrations, and the sample projects available in the repository. For detailed information about each sub-topic, please refer to the linked child pages.

---

## Overview of the Release Process

IREE follows a structured, mostly automated release pipeline triggered by either a daily scheduler or manual dispatch. The release pipeline starts by identifying a stable commit and computing version information. A draft GitHub release and associated tags are created which triggers parallel builds of various package artifacts across multiple platforms and Python versions. Once all builds complete successfully, validation jobs run against these built artifacts to ensure package integrity and functionality. Finally, the draft release is published, and version pointers such as the `latest-snapshot` branch are updated accordingly.

This process enables continuous integration and delivery of stable or experimental releases with robust quality assurance. For detailed pipeline logic and all workflow scripts, see [Package Building and Distribution](#8.1).

### Release Pipeline Diagram

```mermaid
flowchart TD
    Schedule["schedule_candidate_release.yml\n(daily cron: 05:00 UTC)"]
    Oneshot["oneshot_candidate_release.yml\n(manual dispatch)"]
    GetGreen["get_latest_green.sh\n(find stable commit)"]
    
    ComputeCommon["compute_common_version.py\n(compute common package version)"]
    ComputeLocal["compute_local_version.py\n(compiler/runtime versions)"]
    
    GitTag["git tag: iree-{version}\n(create draft GitHub release)"]
    BuildPackages["build_package.yml\n(build binaries and packages)"]
    ValidatePublish["validate_and_publish_release.yml\n(validate packages and publish)"]
    
    PyPi["PyPI / GitHub Releases\n(published artifacts)"]

    Schedule --> GetGreen
    GetGreen --> ComputeCommon
    GetGreen --> ComputeLocal
    Oneshot --> ComputeCommon
    Oneshot --> ComputeLocal

    ComputeCommon --> GitTag
    ComputeLocal --> GitTag

    GitTag --> BuildPackages
    BuildPackages --> ValidatePublish
    ValidatePublish --> PyPi
```

Sources: [.github/workflows/schedule_candidate_release.yml:1-95](), [.github/workflows/oneshot_candidate_release.yml:1-97](), [.github/workflows/build_package.yml:366-375](), [.github/workflows/validate_and_publish_release.yml:114-126]()

---

## Python Package Types and Artifacts

IREE produces a variety of release artifacts per version, serving different purposes and audiences:

| Package Name            | Type                | Description                                                   |
|------------------------|---------------------|---------------------------------------------------------------|
| `iree-dist-{version}-linux-x86_64.tar.xz` | Binary tarball      | CMake `install` output containing compiled binaries and headers (Linux only)           |
| `iree-base-compiler`   | Native Python wheel  | Platform-specific Python bindings for the IREE compiler subsystem                    |
| `iree-base-runtime`    | Native Python wheel  | Platform-specific Python bindings for the IREE runtime subsystem                     |
| `iree-tools-tf`        | Pure Python wheel    | TensorFlow compiler tools (importers and conversions), cross-platform                 |
| `iree-tools-tflite`    | Pure Python wheel    | TensorFlow Lite compiler tools (importers), cross-platform                           |

The pure Python wheels (`iree-tools-tf` and `iree-tools-tflite`) do not include native code and thus are built once per release and reused for all Python versions/platforms. Native wheels require per-platform builds, handled inside manylinux containers for Linux and via native system builds on macOS and Windows.

The native Python wheels use environment variables and CMake build flags to toggle backend and driver support, such as CUDA and ROCm.

Sources: [.github/workflows/build_package.yml:1-10](), [runtime/setup.py:1-194](), [compiler/setup.py:1-193]()

---

## Versioning Scheme

IREE uses both a component versioning scheme and a legacy calendar versioning (CalVer) for different parts of the codebase:

- **Component Versions (Current)**  
  The native packages `iree-base-compiler` and `iree-base-runtime` each have independent version numbers derived by `compute_local_version.py`, reflecting their individual stabilization and release cycles. A common cross-component version is computed by `compute_common_version.py` to represent overall product releases.

- **Legacy CalVer (for `iree-tools-*`)**  
  The `iree-tools-tf` and `iree-tools-tflite` packages use date-based semantic versions like `YYYYMMDD.<run_number>`. This older system remains for the pure Python tools.

- **Version Files**  
  During the release workflow, a set of JSON files encapsulate version information and are passed to build jobs:

  | File                                | Used By                              |
  |-----------------------------------|------------------------------------|
  | `version_info.json`                | Legacy CalVer tooling (`iree-tools-*`) |
  | `version_local.json`               | `iree-dist` binary tarball          |
  | `compiler/version_local.json`     | `iree-base-compiler` wheel          |
  | `runtime/version_local.json`      | `iree-base-runtime` wheel           |

These files include keys like `package-suffix`, `package-version`, and `iree-revision` (Git SHA). They allow consistent version propagation across all packaging artifacts.

Sources: [.github/workflows/build_package.yml:46-109](), [.github/workflows/schedule_candidate_release.yml:40-58](), [compiler/version.json:1-3](), [runtime/version.json:1-3]()

---

## Framework Integrations

IREE integrates closely with popular machine learning frameworks, providing seamless model import and execution capabilities. Key framework integration projects are located under the `integrations/` directory.

- **PJRT Plugin for JAX/XLA**  
  Supports execution of JAX programs via the PJRT interface using IREE as a backend. This plugin is modular with CPU, GPU, and CUDA variants tailored for different hardware. Integration tests rely on CTS (Conformance Test Suite) tooling.  
  Path: `integrations/pjrt/`

- **TensorFlow and TFLite Importers**  
  Provide tools to convert TensorFlow and TFLite models into IREE input formats for compilation. These tools include:  

  - `iree-import-tf` for TensorFlow models  
  - `iree-import-tflite` for TensorFlow Lite models  

  Testing uses Lit-based integration tests ensuring correctness and stability.  
  Path: `integrations/tensorflow/`

These integrations are distributed as separate Python packages with well-defined CLI entry points and dependencies, facilitating streamlined use alongside IREE core packages.

For full documentation on these frameworks and plugins, see [Framework Integrations (PJRT and TensorFlow)](#8.2).

Sources: [integrations/tensorflow/python_projects/iree_tf/setup.py:1-82](), [integrations/tensorflow/python_projects/iree_tflite/setup.py:1-81]()

---

## Sample and Experimental Projects

IREE includes a diverse set of sample projects and experimental code contained in these directories:

- `samples/` — Includes Colab notebooks, small demo programs such as `custom_dispatch`, `custom_module`, `simple_embedding`, `static_library`, `emitc_modules`, `webgpu`, and `vision_inference`. These serve as documentation-by-example to help understand usage patterns and API semantics.

- `experimental/` — Holds ongoing experimental features and proof-of-concept implementations under active development.

All sample projects are integrated into the build and test infrastructure, ensuring they stay functional and provide reference implementations for real use cases.

For a detailed survey of samples and experimental projects, including their build and test strategies, see [Samples and Experimental Projects](#8.3).

---

## Summary Diagram of Release and Packaging Workflow

This diagram connects the natural language concepts—such as "release pipeline," "packages," and "versioning"—to code entities and scripts managing those tasks:

```mermaid
flowchart TD
    subgraph "Release Scheduling"
        ScheduleCandidate["schedule_candidate_release.yml"]
        OneShotCandidate["oneshot_candidate_release.yml"]
        GetGreen["build_tools/scripts/get_latest_green.sh"]
        ComputeCommonVersion["build_tools/python_deploy/compute_common_version.py"]
        ComputeLocalVersion["build_tools/python_deploy/compute_local_version.py"]
        GitTag["git tag: iree-{version}"]
    end
    
    subgraph "Package Building"
        BuildPackageWorkflow[".github/workflows/build_package.yml"]
        BuildLinuxPackages["build_tools/python_deploy/build_linux_packages.sh"]
        BuildMacPackages["build_tools/python_deploy/build_macos_packages.sh"]
        BuildWinPackages["build_tools/python_deploy/build_windows_packages.ps1"]
        CompilerSetupPy["compiler/setup.py"]
        RuntimeSetupPy["runtime/setup.py"]
        TfSetupPy["integrations/tensorflow/python_projects/iree_tf/setup.py"]
        TfliteSetupPy["integrations/tensorflow/python_projects/iree_tflite/setup.py"]
    end
    
    subgraph "Validation and Publishing"
        ValidatePublishWorkflow[".github/workflows/validate_and_publish_release.yml"]
        PyPiPublishing["build_tools/python_deploy/pypi_deploy.sh"]
    end

    ScheduleCandidate --> GetGreen
    GetGreen --> ComputeCommonVersion
    GetGreen --> ComputeLocalVersion
    OneShotCandidate --> ComputeCommonVersion
    OneShotCandidate --> ComputeLocalVersion
    ComputeCommonVersion --> GitTag
    ComputeLocalVersion --> GitTag
    GitTag --> BuildPackageWorkflow
    BuildPackageWorkflow --> BuildLinuxPackages
    BuildPackageWorkflow --> BuildMacPackages
    BuildPackageWorkflow --> BuildWinPackages
    BuildLinuxPackages --> CompilerSetupPy
    BuildLinuxPackages --> RuntimeSetupPy
    BuildMacPackages --> CompilerSetupPy
    BuildMacPackages --> RuntimeSetupPy
    BuildWinPackages --> CompilerSetupPy
    BuildWinPackages --> RuntimeSetupPy
    BuildPackageWorkflow --> TfSetupPy
    BuildPackageWorkflow --> TfliteSetupPy
    BuildPackageWorkflow --> ValidatePublishWorkflow
    ValidatePublishWorkflow --> PyPiPublishing
```

---

## Links to Detailed Child Pages

- **[Package Building and Distribution](#8.1)**  
  Detailed documentation of the build workflows (`build_package.yml`), release scheduling workflows, container images, Python package builds, version propagation, and pre-commit plus clang-tidy quality checks.

- **[Framework Integrations (PJRT and TensorFlow)](#8.2)**  
  In-depth look at the PJRT plugin for JAX and the TensorFlow/TFLite import tools, including architecture, plugin variations, and their respective test suites.

- **[Samples and Experimental Projects](#8.3)**  
  Survey of the sample applications and experimental code, their integration into the build/test system, and usage examples.

---

This parent page provides the conceptual and structural overview needed to navigate IREE's release, packaging, and ecosystem integration landscape effectively. The child pages contain the granular implementation details and workflows referenced herein.

---

Sources:  
[runtime/setup.py:1-194](), [compiler/setup.py:1-193](), [build_tools/python_deploy/build_linux_packages.sh:1-181](), [build_tools/python_deploy/build_macos_packages.sh:1-93](), [integrations/tensorflow/python_projects/iree_tf/setup.py:1-82](), [integrations/tensorflow/python_projects/iree_tflite/setup.py:1-81](),  
[.github/workflows/build_package.yml:1-375](), [.github/workflows/schedule_candidate_release.yml:1-95](), [.github/workflows/oneshot_candidate_release.yml:1-97](), [.github/workflows/validate_and_publish_release.yml:1-154]()

---


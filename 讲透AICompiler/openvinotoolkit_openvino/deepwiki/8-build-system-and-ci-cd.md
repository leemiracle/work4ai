<!-- source: DeepWiki mcp.deepwiki.com · repo openvinotoolkit/openvino · page 8 Build System and CI/CD · fetched 2026-11-17 -->

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android.yml](.github/workflows/android.yml)
- [.github/workflows/assign_issue.yml](.github/workflows/assign_issue.yml)
- [.github/workflows/build_doc.yml](.github/workflows/build_doc.yml)
- [.github/workflows/code_snippets.yml](.github/workflows/code_snippets.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/coverity.yml](.github/workflows/coverity.yml)
- [.github/workflows/dev_cpu_linux_snippets_libxsmm.yml](.github/workflows/dev_cpu_linux_snippets_libxsmm.yml)
- [.github/workflows/job_build_linux.yml](.github/workflows/job_build_linux.yml)
- [.github/workflows/job_build_windows.yml](.github/workflows/job_build_windows.yml)
- [.github/workflows/job_cpu_functional_tests.yml](.github/workflows/job_cpu_functional_tests.yml)
- [.github/workflows/job_cxx_unit_tests.yml](.github/workflows/job_cxx_unit_tests.yml)
- [.github/workflows/job_gpu_tests.yml](.github/workflows/job_gpu_tests.yml)
- [.github/workflows/job_jax_layer_tests.yml](.github/workflows/job_jax_layer_tests.yml)
- [.github/workflows/job_jax_models_tests.yml](.github/workflows/job_jax_models_tests.yml)
- [.github/workflows/job_onnx_models_tests.yml](.github/workflows/job_onnx_models_tests.yml)
- [.github/workflows/job_onnx_runtime.yml](.github/workflows/job_onnx_runtime.yml)
- [.github/workflows/job_openvino_js.yml](.github/workflows/job_openvino_js.yml)
- [.github/workflows/job_python_unit_tests.yml](.github/workflows/job_python_unit_tests.yml)
- [.github/workflows/job_pytorch_fx_layer_tests.yml](.github/workflows/job_pytorch_fx_layer_tests.yml)
- [.github/workflows/job_pytorch_layer_tests.yml](.github/workflows/job_pytorch_layer_tests.yml)
- [.github/workflows/job_pytorch_models_tests.yml](.github/workflows/job_pytorch_models_tests.yml)
- [.github/workflows/job_samples_tests.yml](.github/workflows/job_samples_tests.yml)
- [.github/workflows/job_tensorflow_layer_tests.yml](.github/workflows/job_tensorflow_layer_tests.yml)
- [.github/workflows/job_tensorflow_models_tests.yml](.github/workflows/job_tensorflow_models_tests.yml)
- [.github/workflows/job_tokenizers.yml](.github/workflows/job_tokenizers.yml)
- [.github/workflows/linux_arm64.yml](.github/workflows/linux_arm64.yml)
- [.github/workflows/linux_conditional_compilation.yml](.github/workflows/linux_conditional_compilation.yml)
- [.github/workflows/linux_riscv.yml](.github/workflows/linux_riscv.yml)
- [.github/workflows/linux_sanitizers.yml](.github/workflows/linux_sanitizers.yml)
- [.github/workflows/mac_arm64.yml](.github/workflows/mac_arm64.yml)
- [.github/workflows/manylinux_2_28.yml](.github/workflows/manylinux_2_28.yml)
- [.github/workflows/ovc.yml](.github/workflows/ovc.yml)
- [.github/workflows/py_checks.yml](.github/workflows/py_checks.yml)
- [.github/workflows/ubuntu_22.yml](.github/workflows/ubuntu_22.yml)
- [.github/workflows/ubuntu_22_dpcpp.yml](.github/workflows/ubuntu_22_dpcpp.yml)
- [.github/workflows/ubuntu_24.yml](.github/workflows/ubuntu_24.yml)
- [.github/workflows/update_pyapi_stubs.yml](.github/workflows/update_pyapi_stubs.yml)
- [.github/workflows/webassembly.yml](.github/workflows/webassembly.yml)
- [.github/workflows/windows_conditional_compilation.yml](.github/workflows/windows_conditional_compilation.yml)
- [.github/workflows/windows_vs2022_debug.yml](.github/workflows/windows_vs2022_debug.yml)
- [.github/workflows/windows_vs2022_release.yml](.github/workflows/windows_vs2022_release.yml)
- [.github/workflows/workflows_scans.yml](.github/workflows/workflows_scans.yml)
- [cmake/developer_package/api_validator/api_validator.cmake](cmake/developer_package/api_validator/api_validator.cmake)
- [cmake/developer_package/packaging/debian/post_build.cmake](cmake/developer_package/packaging/debian/post_build.cmake)
- [cmake/features.cmake](cmake/features.cmake)
- [src/plugins/intel_gpu/CMakeLists.txt](src/plugins/intel_gpu/CMakeLists.txt)
- [src/plugins/intel_gpu/src/graph/CMakeLists.txt](src/plugins/intel_gpu/src/graph/CMakeLists.txt)
- [src/plugins/intel_gpu/src/graph/impls/cm/CMakeLists.txt](src/plugins/intel_gpu/src/graph/impls/cm/CMakeLists.txt)
- [src/plugins/intel_gpu/src/graph/impls/common/CMakeLists.txt](src/plugins/intel_gpu/src/graph/impls/common/CMakeLists.txt)
- [src/plugins/intel_gpu/src/graph/impls/cpu/CMakeLists.txt](src/plugins/intel_gpu/src/graph/impls/cpu/CMakeLists.txt)
- [src/plugins/intel_gpu/src/graph/impls/ocl/CMakeLists.txt](src/plugins/intel_gpu/src/graph/impls/ocl/CMakeLists.txt)
- [src/plugins/intel_gpu/src/graph/impls/ocl_v2/CMakeLists.txt](src/plugins/intel_gpu/src/graph/impls/ocl_v2/CMakeLists.txt)
- [src/plugins/intel_gpu/src/graph/impls/onednn/CMakeLists.txt](src/plugins/intel_gpu/src/graph/impls/onednn/CMakeLists.txt)
- [src/plugins/intel_gpu/src/graph/impls/sycl/CMakeLists.txt](src/plugins/intel_gpu/src/graph/impls/sycl/CMakeLists.txt)
- [src/plugins/intel_gpu/src/kernel_selector/CMakeLists.txt](src/plugins/intel_gpu/src/kernel_selector/CMakeLists.txt)
- [src/plugins/intel_gpu/src/runtime/CMakeLists.txt](src/plugins/intel_gpu/src/runtime/CMakeLists.txt)
- [src/plugins/intel_gpu/tests/functional/CMakeLists.txt](src/plugins/intel_gpu/tests/functional/CMakeLists.txt)
- [src/plugins/intel_gpu/tests/functional/subgraph_tests/dynamic/dynamic_batch_convolution_byxf.cpp](src/plugins/intel_gpu/tests/functional/subgraph_tests/dynamic/dynamic_batch_convolution_byxf.cpp)
- [src/plugins/intel_gpu/tests/unit/CMakeLists.txt](src/plugins/intel_gpu/tests/unit/CMakeLists.txt)
- [src/plugins/intel_gpu/tests/unit/dynamic_execution/conv_dynamic_batch_per_node_byxf_test.cpp](src/plugins/intel_gpu/tests/unit/dynamic_execution/conv_dynamic_batch_per_node_byxf_test.cpp)

</details>



This page describes the build infrastructure and continuous integration system for OpenVINO: how the CMake build is organized, how GitHub Actions workflows run, what Docker images are used, and how packages are produced. For details on specific subsystems being built (e.g., CPU plugin internals), see the relevant subsystem pages (pages [Intel CPU Plugin](#4), [Intel GPU Plugin](#5), [Intel NPU Plugin](#6)). For documentation build infrastructure, see page [Documentation Infrastructure](#9).

Sources: [.github/workflows/ubuntu_22.yml:1-168](), [cmake/features.cmake:1-257]()

---

## CMake Build System

OpenVINO uses CMake as its build system, targeting cross-platform compilation on Linux, Windows, macOS, and Android. The primary generator used in CI is `Ninja Multi-Config` [.github/workflows/ubuntu_22.yml:163](). Top-level configuration coordinates dependency resolution, feature flag toggles, and component registration via `CMakeLists.txt` and `cmake/features.cmake`.

For deep technical details on the top-level `CMakeLists.txt` structure, feature flags in `cmake/features.cmake` (`ENABLE_INTEL_CPU`, `ENABLE_INTEL_GPU`, `ENABLE_ONEDNN_FOR_GPU`, etc.), the `ov_add_plugin` macro, cross-compilation support, dependency resolution (Conan/vcpkg, oneDNN, ACL, Level Zero, xbyak_riscv), and compile flag management, see [CMake Build System](#8.1).

**CMake Build System and Component Architecture**

```mermaid
graph TD
    Root["CMakeLists.txt"] --> Features["cmake/features.cmake"]
    Root --> Thirdparty["thirdparty/dependencies.cmake"]
    Root --> Src["src/CMakeLists.txt"]
    Src --> CpuPlugin["src/plugins/intel_cpu/CMakeLists.txt"]
    Src --> GpuPlugin["src/plugins/intel_gpu/CMakeLists.txt"]
    Src --> NpuPlugin["src/plugins/intel_npu/CMakeLists.txt"]
    CpuPlugin --> Macro["ov_add_plugin(NAME openvino_intel_cpu_plugin)"]
```

Sources: [cmake/features.cmake:1-50](), [.github/workflows/ubuntu_22.yml:162-168]()

---

## CI/CD Workflows

All CI/CD is implemented with GitHub Actions, defined in `.github/workflows/`. Pipelines are triggered by pull requests, pushes, schedules, and manual dispatches, relying heavily on the `Smart_CI` mechanism (`.github/actions/smart-ci`) to determine affected components [.github/workflows/ubuntu_22.yml:46-90](). Compilation is accelerated using `ccache` [.github/workflows/windows_conditional_compilation.yml:74-76]() and `sccache` [.github/workflows/job_build_linux.yml:128-129]().

For deep technical details on platform-specific top-level pipelines (`ubuntu_22.yml`, `windows_vs2022_release.yml`, `linux_arm64.yml`, `mac_arm64.yml`, sanitizers, conditional compilation), `Smart_CI` affected components detection, reusable job workflows, caching mechanisms, artifact storage, code style checks, and agentic CI-doctor workflows, see [CI/CD Workflows](#8.2).

**CI/CD Pipeline Orchestration and Smart CI Actions**

```mermaid
graph TD
    SmartCI[".github/actions/smart-ci"] -->|affected_components| UbuntuWorkflow[".github/workflows/ubuntu_22.yml"]
    SmartCI -->|affected_components| WindowsWorkflow[".github/workflows/windows_vs2022_release.yml"]
    SmartCI -->|affected_components| ArmWorkflow[".github/workflows/linux_arm64.yml"]
    UbuntuWorkflow --> BuildLinux[".github/workflows/job_build_linux.yml"]
    WindowsWorkflow --> BuildWindows[".github/workflows/job_build_windows.yml"]
```

Sources: [.github/workflows/ubuntu_22.yml:46-150](), [.github/workflows/linux_arm64.yml:33-114](), [.github/workflows/windows_vs2022_release.yml:36-93](), [.github/workflows/job_build_linux.yml:1-110]()

---

## Docker Build Environments

Linux CI jobs execute within containerized Docker environments managed by the `handle_docker` action [.github/workflows/ubuntu_22.yml:128-140](). These images encapsulate all necessary system libraries, toolchains, and driver packages required for consistent build and test execution across architectures.

For deep technical details on the Docker container images used in CI—including build images (`ubuntu_22_04_x64`, `ubuntu_20_04_x64`, `ubuntu_24_04_x64`, `fedora_29`, `debian_10_arm`, `riscv`, `dpcpp`, `nvidia` variants), test images, installed toolchains, and the `docker_tag` versioning file—see [Docker Build Environments](#8.3).

Sources: [.github/workflows/ubuntu_22.yml:108-140](), [.github/workflows/linux_arm64.yml:65-95]()

---

## Packaging and Distribution

OpenVINO leverages CPack and custom scripts to generate distribution packages across multiple formats, ensuring correct artifact versioning and dependency tracking [.github/workflows/ubuntu_22.yml:156]().

For deep technical details on how OpenVINO is packaged for distribution—including Debian and RPM package definitions, archive packaging, NSIS Windows installers, NPM packaging, Python wheels, licensing/third-party programs files, version management (`version.cmake`, `version.hpp`, `ov::util::Version`), and artifact store/restore/manifest workflows—see [Packaging and Distribution](#8.4).

Sources: [.github/workflows/ubuntu_22.yml:155-158](), [.github/workflows/windows_vs2022_release.yml:80-85]()

---


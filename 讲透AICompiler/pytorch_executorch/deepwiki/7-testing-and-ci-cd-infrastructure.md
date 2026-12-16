<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/executorch · page 7 Testing and CI/CD Infrastructure · fetched 2026-11-17 -->

# Testing and CI/CD Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/docker/common/install_openssl.sh](.ci/docker/common/install_openssl.sh)
- [.ci/scripts/gather_test_models.py](.ci/scripts/gather_test_models.py)
- [.ci/scripts/setup-windows.ps1](.ci/scripts/setup-windows.ps1)
- [.ci/scripts/test_model.ps1](.ci/scripts/test_model.ps1)
- [.ci/scripts/test_model.sh](.ci/scripts/test_model.sh)
- [.ci/scripts/tests/test_link_check_diff_selection.py](.ci/scripts/tests/test_link_check_diff_selection.py)
- [.ci/scripts/unittest-windows.ps1](.ci/scripts/unittest-windows.ps1)
- [.ci/scripts/wheel/test_base.py](.ci/scripts/wheel/test_base.py)
- [.ci/scripts/wheel/test_cuda_windows.py](.ci/scripts/wheel/test_cuda_windows.py)
- [.ci/scripts/wheel/test_linux.py](.ci/scripts/wheel/test_linux.py)
- [.ci/scripts/wheel/test_macos.py](.ci/scripts/wheel/test_macos.py)
- [.ci/scripts/wheel/test_windows.py](.ci/scripts/wheel/test_windows.py)
- [.ci/scripts/wheel/vc_env_helper.bat](.ci/scripts/wheel/vc_env_helper.bat)
- [.github/workflows/_link_check.yml](.github/workflows/_link_check.yml)
- [.github/workflows/_unittest.yml](.github/workflows/_unittest.yml)
- [.github/workflows/doc-build.yml](.github/workflows/doc-build.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/periodic.yml](.github/workflows/periodic.yml)
- [.github/workflows/pull.yml](.github/workflows/pull.yml)
- [.github/workflows/trunk.yml](.github/workflows/trunk.yml)
- [docs/source/kernel-library-custom-aten-kernel.md](docs/source/kernel-library-custom-aten-kernel.md)
- [docs/source/success-stories.md](docs/source/success-stories.md)
- [examples/apple/coreml/scripts/build_executor_runner.sh](examples/apple/coreml/scripts/build_executor_runner.sh)
- [examples/models/__init__.py](examples/models/__init__.py)
- [examples/models/yolo26/requirements.txt](examples/models/yolo26/requirements.txt)
- [examples/xnnpack/__init__.py](examples/xnnpack/__init__.py)
- [examples/xnnpack/quantization/utils.py](examples/xnnpack/quantization/utils.py)
- [scripts/lint_file_size.sh](scripts/lint_file_size.sh)
- [scripts/lint_urls.sh](scripts/lint_urls.sh)
- [scripts/lint_xrefs.sh](scripts/lint_xrefs.sh)

</details>



## Purpose and Scope

This document provides a high-level overview of the testing and continuous integration/continuous deployment (CI/CD) infrastructure for ExecuTorch. The testing system ensures correctness, performance, and stability across multiple hardware backends (XNNPACK, QNN, Arm, Vulkan, CoreML, CUDA) and operating systems (Linux, macOS, Windows) by combining automated GitHub Actions pipelines, model export test harnesses, backend validation suites, and device benchmarking.

For detailed information, refer to the child pages:
- For CI/CD workflows, runners, and Docker infrastructure, see [CI/CD Workflows](#7.1).
- For model testing scripts and registries, see [Model Testing Framework](#7.2).
- For backend validation and testing harnesses, see [Backend Testing and Validation](#7.3).
- For performance benchmarking and profiling tools, see [Performance Benchmarking and Profiling](#7.4).

---

## 1. CI/CD Workflows and Infrastructure Overview

ExecuTorch uses GitHub Actions to run automated checks ranging from lightweight syntax linters to full-scale cross-platform model verification and device testing. Workflows are partitioned by event type (pull requests, nightly cron, trunk pushes, and manual dispatches).

The CI/CD orchestration layer relies on modular helper workflows such as `.github/workflows/_get-changed-files.yml` and `.github/workflows/_docker-image.yml` to minimize resource consumption and reuse pre-built Docker environments [ .github/workflows/trunk.yml:22-44 ](), [ .github/workflows/pull.yml:16-38 ]().

```mermaid
graph TB
    subgraph "Code Entity Space: Workflows"
        trunk["trunk.yml"]
        pull["pull.yml"]
        lint["lint.yml"]
        doc["doc-build.yml"]
    end
    
    subgraph "Code Entity Space: Helpers & Scripts"
        changed["_get-changed-files.yml"]
        docker["_docker-image.yml"]
        gather["gather_test_models.py"]
    end
    
    subgraph "Execution Environment"
        ci_runner["Test-Infra Linux/macOS Runners"]
        docker_img["Docker Images (ubuntu-22.04-*)"]
    end
    
    trunk --> changed
    pull --> changed
    trunk --> docker
    pull --> docker
    lint --> changed
    docker --> docker_img
    gather --> trunk
    changed --> ci_runner
```
Sources: [ .github/workflows/trunk.yml:1-44 ](), [ .github/workflows/pull.yml:1-38 ](), [ .github/workflows/lint.yml:1-35 ]()

For details on trunk gating, pull request policies, linting (`lint.yml`), documentation builds (`doc-build.yml`), and platform-specific workflows, see [CI/CD Workflows](#7.1).

---

## 2. Model Testing Framework

The model testing framework provides scripts that execute end-to-end model validation, taking models from PyTorch definitions through export, lowering, serialization to `.pte`, and execution via C++ runners.

Key components include the model test execution script [.ci/scripts/test_model.sh]() and the language model test script [.ci/scripts/test_llama.sh](). Test matrices are dynamically generated using [.ci/scripts/gather_test_models.py](), which queries the central model registry defined by `MODEL_NAME_TO_MODEL` in [examples/models/__init__.py:68-121]().

```mermaid
graph TB
    subgraph "Code Entity Space: Registry & Matrix"
        registry["examples/models/__init__.py<br/>MODEL_NAME_TO_MODEL"]
        matrix_gen["-ci/scripts/gather_test_models.py<br/>export_models_for_ci()"]
    end
    
    subgraph "Code Entity Space: Test Scripts"
        test_model[".ci/scripts/test_model.sh<br/>test_model()"]
        test_llama[".ci/scripts/test_llama.sh<br/>LLM pipeline"]
    end
    
    subgraph "Code Entity Space: Runtimes"
        runner["examples/portable/executor_runner<br/>C++ Runtime"]
    end
    
    registry --> matrix_gen
    matrix_gen --> test_model
    test_model --> runner
    test_llama --> runner
```
Sources: [ .ci/scripts/gather_test_models.py:1-125 ](), [ examples/models/__init__.py:68-121 ](), [ .ci/scripts/test_model.sh:1-138 ]()

For details on test scripts, dynamic test matrix generation, wheel test suites (`.ci/scripts/wheel/test_linux.py`), and the portable `executor_runner`, see [Model Testing Framework](#7.2).

---

## 3. Backend Testing and Validation

ExecuTorch supports multiple hardware backends, each requiring dedicated validation flows to ensure correct operator lowering, delegation tagging, and numerical parity with PyTorch. 

The shared backend testing infrastructure under [backends/test/]() coordinates test discovery, execution, and reporting. Backend-specific verification is driven by dedicated test scripts and tester classes such as `TestQNN`, `ArmTester`, `XNNPACKTester`, and Vulkan delegate test suites.

```mermaid
graph TB
    subgraph "Code Entity Space: Backend Test Harness"
        shared_test["backends/test/<br/>Shared Test Suite"]
        script_test[".ci/scripts/test_backend.sh<br/>Workflow Driver"]
    end
    
    subgraph "Code Entity Space: Backend Testers"
        xnnpack_test["XNNPACKTester<br/>XNNPACK Delegate"]
        qnn_test["TestQNN<br/>Qualcomm QNN"]
        arm_test["ArmTester<br/>Arm TOSA / Ethos-U"]
        vulkan_test["test_vulkan_delegate<br/>Vulkan GPU"]
    end
    
    script_test --> shared_test
    shared_test --> xnnpack_test
    shared_test --> qnn_test
    shared_test --> arm_test
    shared_test --> vulkan_test
```
Sources: [ .github/workflows/pull.yml:39-66 ](), [ .ci/scripts/test_model.sh:140-188 ]()

For details on backend test runners, execution flows, and numerical validation, see [Backend Testing and Validation](#7.3).

---

## 4. Performance Benchmarking and Profiling

To measure and prevent regressions in execution latency, memory footprint, and binary size, ExecuTorch integrates performance benchmarking pipelines alongside device farm execution.

The infrastructure coordinates configuration generation, AWS Device Farm integration for physical devices, workflow execution scripts (`android-perf`, `apple-perf`), and result extraction. Framework overhead ("framework tax") is analyzed using the profiler and `ETDump` parsing tools.

```mermaid
graph TB
    subgraph "Performance Pipeline"
        config["Benchmark Configuration Generator"]
        device_farm["AWS Device Farm Integration"]
        perf_wf["android-perf / apple-perf Workflows"]
    end
    
    subgraph "Profiling & Analysis"
        etdump["ETDump Parsing Tools"]
        profiler["Profiler / ETRecord"]
        db["Benchmark Database Schema"]
    end
    
    config --> device_farm
    device_farm --> perf_wf
    perf_wf --> etdump
    etdump --> profiler
    profiler --> db
```
Sources: [ .github/workflows/periodic.yml:1-100 ]()

For details on AWS Device Farm setup, performance workflows, profiling utilities, and result storage, see [Performance Benchmarking and Profiling](#7.4).

---


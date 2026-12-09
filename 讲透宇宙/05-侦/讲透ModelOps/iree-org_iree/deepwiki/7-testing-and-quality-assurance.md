<!-- source: DeepWiki mcp.deepwiki.com · repo iree-org/iree · page 7 Testing and Quality Assurance · fetched 2026-11-28 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_clang_tidy.yml](.github/workflows/build_clang_tidy.yml)
- [.github/workflows/build_package.yml](.github/workflows/build_package.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/clang_tidy.yml](.github/workflows/clang_tidy.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/oneshot_candidate_release.yml](.github/workflows/oneshot_candidate_release.yml)
- [.github/workflows/pkgci.yml](.github/workflows/pkgci.yml)
- [.github/workflows/pkgci_build_packages.yml](.github/workflows/pkgci_build_packages.yml)
- [.github/workflows/pkgci_test_amd_w7900.yml](.github/workflows/pkgci_test_amd_w7900.yml)
- [.github/workflows/pkgci_test_android.yml](.github/workflows/pkgci_test_android.yml)
- [.github/workflows/pkgci_test_nvidia_t4.yml](.github/workflows/pkgci_test_nvidia_t4.yml)
- [.github/workflows/pkgci_test_onnx.yml](.github/workflows/pkgci_test_onnx.yml)
- [.github/workflows/pkgci_test_pjrt.yml](.github/workflows/pkgci_test_pjrt.yml)
- [.github/workflows/pkgci_test_riscv64.yml](.github/workflows/pkgci_test_riscv64.yml)
- [.github/workflows/pkgci_test_sharktank.yml](.github/workflows/pkgci_test_sharktank.yml)
- [.github/workflows/pkgci_test_tensorflow.yml](.github/workflows/pkgci_test_tensorflow.yml)
- [.github/workflows/pkgci_test_torch.yml](.github/workflows/pkgci_test_torch.yml)
- [.github/workflows/pkgci_unit_test.yml](.github/workflows/pkgci_unit_test.yml)
- [.github/workflows/publish_website.yml](.github/workflows/publish_website.yml)
- [.github/workflows/samples.yml](.github/workflows/samples.yml)
- [.github/workflows/schedule_candidate_release.yml](.github/workflows/schedule_candidate_release.yml)
- [.github/workflows/validate_and_publish_release.yml](.github/workflows/validate_and_publish_release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [compiler/src/iree/compiler/Codegen/Common/test/bufferize_copy_only_dispatches.mlir](compiler/src/iree/compiler/Codegen/Common/test/bufferize_copy_only_dispatches.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/iree_comprehensive_bufferize.mlir](compiler/src/iree/compiler/Codegen/Common/test/iree_comprehensive_bufferize.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/VectorExt/Transforms/BufferizationInterfaces.cpp](compiler/src/iree/compiler/Codegen/Dialect/VectorExt/Transforms/BufferizationInterfaces.cpp)
- [compiler/src/iree/compiler/Codegen/Interfaces/BufferizationInterfaces.cpp](compiler/src/iree/compiler/Codegen/Interfaces/BufferizationInterfaces.cpp)
- [compiler/src/iree/compiler/Codegen/Interfaces/PartitionableLoopsInterface.cpp](compiler/src/iree/compiler/Codegen/Interfaces/PartitionableLoopsInterface.cpp)
- [compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/convert_to_online_attention.mlir](compiler/src/iree/compiler/Dialect/LinalgExt/Transforms/test/convert_to_online_attention.mlir)
- [tests/e2e/linalg/BUILD.bazel](tests/e2e/linalg/BUILD.bazel)
- [tests/e2e/linalg/CMakeLists.txt](tests/e2e/linalg/CMakeLists.txt)
- [tests/e2e/linalg/narrow_n_matmuls.mlir](tests/e2e/linalg/narrow_n_matmuls.mlir)
- [tests/e2e/linalg_ext_ops/BUILD.bazel](tests/e2e/linalg_ext_ops/BUILD.bazel)
- [tests/e2e/linalg_ext_ops/CMakeLists.txt](tests/e2e/linalg_ext_ops/CMakeLists.txt)
- [tests/e2e/linalg_ext_ops/attention.mlir](tests/e2e/linalg_ext_ops/attention.mlir)
- [tests/e2e/regression/BUILD.bazel](tests/e2e/regression/BUILD.bazel)
- [tests/e2e/regression/CMakeLists.txt](tests/e2e/regression/CMakeLists.txt)
- [tests/e2e/stablehlo_ops/BUILD.bazel](tests/e2e/stablehlo_ops/BUILD.bazel)
- [tests/e2e/stablehlo_ops/CMakeLists.txt](tests/e2e/stablehlo_ops/CMakeLists.txt)
- [tests/e2e/tosa_ops/BUILD.bazel](tests/e2e/tosa_ops/BUILD.bazel)
- [tests/e2e/tosa_ops/CMakeLists.txt](tests/e2e/tosa_ops/CMakeLists.txt)
- [tests/transform_dialect/cpu/matmul_library_call.mlir](tests/transform_dialect/cpu/matmul_library_call.mlir)

</details>



This page provides an overview of IREE's multi-level testing strategy, covering C++ unit tests, LIT-based IR verification tests, end-to-end hardware execution tests, and the GitHub Actions CI system that orchestrates them. It introduces the various categories of tests, how they are registered, and how the CI system dynamically selects and runs appropriate jobs.

For CI workflow and automation details including job structure, Docker images, and runner types, see [CI/CD Workflows and Automation](#7.1). For detailed infrastructure on end-to-end tests and benchmarks, see [End-to-End Testing Infrastructure](#7.2). For the GPU matrix multiplication test generation system, see [GPU Matrix Multiplication Testing](#7.3). For package CI workflows and external framework testing, see [Package CI and External Framework Testing](#7.4).

---

## Testing Levels

IREE organizes tests into four distinct levels that collectively ensure compiler correctness, IR transformation validity, and backend correctness on hardware.

**Testing Level Overview**

```mermaid
graph TD
  A["Unit / C++ Tests\n(iree_cc_test, CTest)"] --> E["CTest runner\n(bash build_tools/cmake/ctest_all.sh)"]
  B["LIT / FileCheck Tests\n(iree_lit_test_suite)"] --> F["iree-opt, FileCheck\n(// RUN: directives)"]
  C["End-to-End Tests\n(iree_generated_e2e_runner_test)"] --> G["iree-compile + iree-run-module\non real or simulated hardware"]
  D["CI Integration\n(.github/workflows/ci.yml, pkgci.yml)"] --> H["GitHub Actions runners\n(self-hosted + GitHub-hosted)"]
  A & B & C --> D
```

Sources: [.github/workflows/ci.yml:1-177](), [tests/e2e/matmul/CMakeLists.txt:13-40](), [build_tools/cmake/ctest_all.sh:1-24]()

---

### Unit and C++ Tests

Unit tests written in C++ use the `iree_cc_test` macro for defining test targets. These are registered with CTest and run by the helper script `build_tools/cmake/ctest_all.sh` which aggregates all tests [build_tools/cmake/ctest_all.sh:1-16]().

In CI, the `runtime` job builds the runtime components (often disabling compiler backends) and runs these unit tests on multiple platforms including Ubuntu x86_64, Ubuntu ARM64, Windows 2022, and macOS 14 [.github/workflows/ci.yml:52-124](). The job configures platform-specific HAL drivers such as CUDA, HIP, Vulkan, or Metal with CMake flags (e.g., `-DIREE_HAL_DRIVER_CUDA=ON`) [.github/workflows/ci.yml:66-75]().

```bash
# Example CI step snippet executing unit tests
cmake --build ${BUILD_DIR} -- -k 0
bash ./build_tools/cmake/ctest_all.sh "${BUILD_DIR}"
```

Sources: [.github/workflows/ci.yml:52-124](), [build_tools/cmake/ctest_all.sh:1-24]()

---

### LIT / FileCheck Tests

IREE employs MLIR-style LIT tests to verify compiler IR transformations and dialect semantics without requiring runtime execution. These tests are generally located within `test/` directories of compiler components and validate passes using `iree-opt` and `FileCheck` against `// RUN:` directives in the test files.

Such test suites are registered using the `iree_lit_test_suite` macro in CMake build files, integrating them into the build system so they run automatically as part of CI workflows, for example in the `linux_x64_clang` job [.github/workflows/validate_and_publish_release.yml:94-96](). Selective disabling or exclusion of certain tests or platforms is controlled via label filtering macros, e.g., in `build_tools/cmake/iree_check_test.cmake` [build_tools/cmake/iree_check_test.cmake:7-45]().

Sources: [build_tools/cmake/iree_check_test.cmake:7-45](), [.github/workflows/validate_and_publish_release.yml:94-96]()

---

### End-to-End Tests

End-to-end (E2E) tests exercise the complete flow: compiling MLIR to an IREE executable for a target backend and running it to verify correctness. The tests typically compare outputs against reference implementations.

The main macro to register these tests is `iree_generated_e2e_runner_test`, which leverages Python generators to produce a matrix of tests varying by input shapes, data types, and target backends [tests/e2e/matmul/CMakeLists.txt:13-40]().

| Field                  | Purpose                                                       |
|------------------------|---------------------------------------------------------------|
| `GENERATOR`            | Python generator script that emits test MLIR (e.g., `generate_e2e_matmul_tests.py`) [tests/e2e/matmul/CMakeLists.txt:19]() |
| `GENERATOR_ARGS`       | Arguments for shaping the test MLIR (e.g., data types) [tests/e2e/matmul/CMakeLists.txt:21]() |
| `TEST_RUNNER`          | Binary that runs the compiled test (e.g., `iree-e2e-matmul-test`) [tests/e2e/matmul/CMakeLists.txt:24]() |
| `TARGET_BACKENDS`      | Set of compiler backends targeted (e.g., `llvm-cpu`) [tests/e2e/matmul/CMakeLists.txt:26]() |
| `DRIVERS`              | Runtime HAL drivers used (e.g., `local-task`) [tests/e2e/matmul/CMakeLists.txt:28]() |
| `COMPILER_FLAGS`       | Additional `iree-compile` flags for test variations [tests/e2e/matmul/CMakeLists.txt:29-34]() |
| `TARGET_CPU_FEATURES_VARIANTS` | Variants of CPU features to run under [tests/e2e/matmul/CMakeLists.txt:37-38]() |

Sources: [tests/e2e/matmul/CMakeLists.txt:13-40](), [tests/e2e/matmul/BUILD.bazel:10-26]()

---

### Example: Overview of End-to-End Matmul Test Generation

```mermaid
graph LR
  gen_script["generate_e2e_matmul_tests.py"] --> shapes["get_test_shapes()\n(SMALL, LARGE, CUSTOM)"]
  shapes --> gen_functions["generate_function()\n(Data Types, Accumulation)"]
  gen_functions --> cmake_reg["iree_generated_e2e_runner_test macro\n(CMake)"]
```

The test shapes include:
- `SMALL`: Variety of shapes with power-of-two and rectangular matrices like 1x1x1, 9x9x9 [tests/e2e/matmul/generate_e2e_matmul_tests.py:33-61]()
- `LARGE`: Large and unaligned dimensions ideal for stress-testing compilation and runtime [tests/e2e/matmul/generate_e2e_matmul_tests.py:62-83]()
- `CUSTOM_MNK`: User-defined dimensions supplied via CLI flags like `--mnk` for specialized coverage [tests/e2e/matmul/generate_e2e_matmul_tests.py:89-101]()

Sources: [tests/e2e/matmul/generate_e2e_matmul_tests.py:19-103](), [tests/e2e/matmul/BUILD.bazel:17-26]()

---

## Continuous Integration System (CI)

### Workflow Structure

The core CI workflow is `.github/workflows/ci.yml`, which defines multiple jobs running on various platforms. All jobs depend on a `setup` job responsible for environment preparation and dynamic job selection using `configure_ci.py` [`.github/workflows/ci.yml:45-176`](). This orchestration allows selecting which tests and builds to run depending on PR status, git trailers, and path filters.

```mermaid
graph TD
  setup["setup\n(build_tools/github_actions/configure_ci.py)"] --> runtime["runtime\n(ubuntu-24.04, ubuntu-24.04-arm,\nwindows-2022, macos-14)"]
  setup --> runtime_small["runtime_small\n(MinSizeRel Build)"]
  setup --> runtime_tracing["runtime_tracing\n(tracy & console builds)"]
  setup --> linux_x64_clang["linux_x64_clang\n(full build + tests)"]
  setup --> pkgci["PkgCI\n(pkgci.yml Testing workflow)"]
  
  runtime & runtime_small & runtime_tracing & linux_x64_clang --> ci_summary["ci_summary\n(aggregate status)"]
```

Sources: [.github/workflows/ci.yml:45-176](), [.github/workflows/pkgci.yml:29-31]()

---

### Dynamic Job Selection with `configure_ci.py`

The `setup` job runs `configure_ci.py` which analyzes the event type (pull request vs. push), PR labels, changed files, and git trailers to determine which CI jobs to enable.

**Simplified Job Selection Logic**

```mermaid
flowchart TD
  A["Event: Pull Request?"] -- No --> B["Run Postsubmit Jobs (e.g., full CI)"]
  A -- Yes --> C["Check Git Trailers"]
  C -- "skip-ci" --> D["Skip All CI Jobs"]
  C -- "ci-extra" --> E["Enable Additional Jobs Specified"]
  C -- "None" --> F["Check Path Filters (SKIP_PATH_PATTERNS)"]
  F -- Matches --> G["Skip CI"]
  F -- No Match --> H["Enable Default Presubmit Jobs (PRESUBMIT_TOUCH_ONLY_JOBS)"]
```

The system responds to these trailers in PR descriptions with the following effects:

| Trailer    | Effect                                                              |
|------------|---------------------------------------------------------------------|
| `skip-ci`  | Skip all CI jobs for the PR, short-circuiting job scheduling.      |
| `ci-skip`  | Skip specific jobs selectively (not full CI).                      |
| `ci-extra` | Add explicitly named jobs in addition to normal selection.         |
| `ci-exactly` | Run only the explicitly listed jobs, ignoring defaults.          |

This dynamic approach allows rapid testing iterations by running only what is needed and skipping heavy jobs when appropriate.

Sources: [build_tools/github_actions/configure_ci.py:8-35](), [build_tools/github_actions/configure_ci.py:57-81](), [build_tools/github_actions/configure_ci.py:142-199]()

---

## Package CI and External Framework Testing

IREE maintains a specialized package CI (`pkgci.yml`) that orchestrates hardware-specific tests and external framework validation after building release packages [.github/workflows/pkgci.yml:7-130]().

This workflow includes tests grouped as:

| Category        | Jobs / Workflows                                                |
|-----------------|----------------------------------------------------------------|
| **Hardware**    | Tests targeting AMD GPUs (W7900, R9700), Android devices, RISC-V boards, etc. [.github/workflows/pkgci.yml:49-92]() |
| **Frameworks**   | Regression and compatibility tests for ONNX, Torch, TensorFlow/PJRT integrations [.github/workflows/pkgci.yml:88-130]() |
| **Validation**  | Package sanity checks verifying the Python wheels for `iree-base-compiler` and `iree-base-runtime` [.github/workflows/validate_and_publish_release.yml:28-66]() |

This layered testing ensures that hardware targets and language frontends work as expected when integrated with IREE’s runtime and compiler.

Sources: [.github/workflows/pkgci.yml:49-130](), [.github/workflows/validate_and_publish_release.yml:28-66]()

---

# Diagrams Bridging Natural Language Concepts to Code Entities

### How Testing Types Map to Registration Macros and Files

```mermaid
graph TD
  UnitTests["Unit Tests\n(C++ code)"] -->|Defined by| IreeCC_Test["`iree_cc_test` Macro\n(build_tools/cmake/iree_cc_test.cmake)"]
  UnitTests -->|Registered in| CTest["CTest\n(CTestLists + ctest_all.sh)"]

  LITTests["LIT / FileCheck Tests\n(IR & Passthrough)"] -->|Defined by| IreeLitTestSuite["`iree_lit_test_suite` Macro\n(tests/e2e/regression/CMakeLists.txt, other test dirs)"]
  LITTests -->|Run by| IreeOpt["`iree-opt` CLI + `FileCheck`"]

  E2ETests["End-to-End Tests\n(IR -> executable -> runtime)"] -->|Defined by| IreeE2ERunnerTest["`iree_generated_e2e_runner_test` Macro\n(tests/e2e/matmul/CMakeLists.txt)"]
  E2ETests -->|Generated by| PythonGenerators["Python scripts\n(generate_e2e_matmul_tests.py, etc.)"]

  CI["Continuous Integration\n(GitHub Actions)"] -->|Configured by| CIYML[".github/workflows/ci.yml\n& pkgci.yml"]
  CI -->|Dynamic Selection| ConfigureCI["configure_ci.py\n(build_tools/github_actions/configure_ci.py)"]
  CI -->|Executes| RuntimeJobs["runtime, runtime_small, runtime_wasm, etc."]
  CI -->|Executes| PackageCIJobs["pkgci hardware and framework tests"]
```

Sources: [.github/workflows/ci.yml:1-177](), [tests/e2e/matmul/CMakeLists.txt:13-40](), [build_tools/github_actions/configure_ci.py:1-200](), [tests/e2e/matmul/generate_e2e_matmul_tests.py:10-103]()

---

### CI Job Selection Logic Linking Natural Language to Code

```mermaid
flowchart TD
  Event["GitHub Event\n(push, pull_request)"] -->|Handled by| SetupJob["Job: setup\n(runs configure_ci.py)"]
  SetupJob -->|Enables jobs| EnabledJobs["Enabled Jobs List"]
  EnabledJobs -->|Controls| RuntimeJobs["runtime, runtime_small, runtime_wasm"]
  EnabledJobs -->|Controls| LinuxClangJob["linux_x64_clang"]
  EnabledJobs -->|Controls| PkgCIJob["pkgci workflow"]
  EnabledJobs -->|Controls| OtherJobs["Other platform-specific jobs"]

  configure_ci_py["build_tools/github_actions/configure_ci.py"]
  SetupJob -.-> configure_ci_py
  configure_ci_py -.-> EnabledJobs

  # Job labels from git trailers
  GitTrailers["Git Trailers\n(skip-ci, ci-extra, ci-skip, ci-exactly)"] -.-> configure_ci_py
```

Sources: [.github/workflows/ci.yml:45-177](), [build_tools/github_actions/configure_ci.py:8-199]()

---

This overview should assist contributors and integrators in understanding how IREE ensures code quality with a layered testing strategy and automated workflows. For implementation and deeper technical details, please consult the child pages linked at the start of this document.

---


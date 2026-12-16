<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · page 5 Development Infrastructure · fetched 2026-11-17 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CITATION.cff](CITATION.cff)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.compiler](Dockerfile.compiler)
- [Dockerfile.manylinux](Dockerfile.manylinux)
- [Jenkinsfile](Jenkinsfile)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [dev-requirements.txt](dev-requirements.txt)
- [docs/conceptual/Composable-Kernel-math.rst](docs/conceptual/Composable-Kernel-math.rst)
- [docs/conceptual/Composable-Kernel-structure.rst](docs/conceptual/Composable-Kernel-structure.rst)
- [example/CMakeLists.txt](example/CMakeLists.txt)
- [groovy/vars/ck.groovy](groovy/vars/ck.groovy)
- [include/ck/config.h.in](include/ck/config.h.in)
- [library/src/tensor_operation_instance/gpu/CMakeLists.txt](library/src/tensor_operation_instance/gpu/CMakeLists.txt)
- [library/src/tensor_operation_instance/gpu/gemm_bilinear/device_gemm_bilinear_xdl_c_shuffle_f16_f16_f16_f16_mk_nk_mn_mn_instance.cpp](library/src/tensor_operation_instance/gpu/gemm_bilinear/device_gemm_bilinear_xdl_c_shuffle_f16_f16_f16_f16_mk_nk_mn_mn_instance.cpp)
- [profiler/CMakeLists.txt](profiler/CMakeLists.txt)
- [profiler/src/CMakeLists.txt](profiler/src/CMakeLists.txt)
- [profiler/src/profiler.cpp](profiler/src/profiler.cpp)
- [script/process_perf_data.py](script/process_perf_data.py)
- [script/process_perf_data.sh](script/process_perf_data.sh)
- [script/process_qa_data.sh](script/process_qa_data.sh)
- [script/profile_batched_gemm.sh](script/profile_batched_gemm.sh)
- [script/profile_grouped_conv_bwd_data.sh](script/profile_grouped_conv_bwd_data.sh)
- [script/profile_grouped_conv_bwd_weight.sh](script/profile_grouped_conv_bwd_weight.sh)
- [script/profile_grouped_conv_fwd.sh](script/profile_grouped_conv_fwd.sh)
- [script/profile_grouped_gemm.sh](script/profile_grouped_gemm.sh)
- [script/profile_mixed_gemm.sh](script/profile_mixed_gemm.sh)
- [script/profile_reduce_no_index.sh](script/profile_reduce_no_index.sh)
- [script/profile_reduce_with_index.sh](script/profile_reduce_with_index.sh)
- [script/profile_resnet50.sh](script/profile_resnet50.sh)
- [script/profile_splitK_gemm.sh](script/profile_splitK_gemm.sh)
- [script/run_full_performance_tests.sh](script/run_full_performance_tests.sh)
- [script/run_gemm_performance_tests.sh](script/run_gemm_performance_tests.sh)
- [script/run_performance_tests.sh](script/run_performance_tests.sh)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



The development infrastructure supporting the Composable Kernel (CK) library encompasses automated CI/CD pipelines, robust testing frameworks, performance profiling via `ckProfiler`, and Sphinx-based documentation systems. These tools ensure code quality, performance portability, and rapid iteration across multiple AMD GPU architectures.

For deeper technical details on each topic, please refer to the corresponding child pages:
- [CI/CD Pipeline and Jenkins System](#5.1)
- [Testing Framework](#5.2)
- [Performance Profiling and ckProfiler](#5.3)
- [Documentation System](#5.4)

Sources: [Jenkinsfile:1-36](), [README.md:1-16]()

---

## 5.1 CI/CD Pipeline and Jenkins System

The project uses a Jenkins-based CI/CD pipeline orchestrated via `Jenkinsfile` and Groovy shared libraries located in [groovy/vars/ck.groovy:1-128](). The pipeline incorporates intelligent dependency analysis, smart build selection (`compile_commands.json` parsing and `git diff`), and Docker-based execution environments defined by [Dockerfile:1-25]() and [Dockerfile.compiler:1-15](). 

For a comprehensive review of Jenkins jobs, selective build analysis, Groovy helpers, and repository management, see [CI/CD Pipeline and Jenkins System](#5.1).

Diagram: CI/CD Pipeline Architecture
```mermaid
graph TD
    GitPush["Git Push or PR"] --> Pipeline["Jenkinsfile Pipeline"]
    Pipeline --> SmartBuild["Smart Build Dependency Analysis"]
    Pipeline --> DockerEnv["Docker Build / Pull Dockerfile"]
    SmartBuild --> NinjaBuild["Ninja Selective Build"]
    DockerEnv --> NinjaBuild
    NinjaBuild --> CTestRun["CTest Execution"]
```

Sources: [Jenkinsfile:1-29](), [groovy/vars/ck.groovy:115-128](), [Dockerfile:1-25]()

---

## 5.2 Testing Framework

The testing framework organizes verification suites into smoke tests and regression tests defined in [test/CMakeLists.txt:15-123](). Tests are filtered at build time by target data types (`DTYPES`) and GPU architectures (`SUPPORTED_GPU_TARGETS`), utilizing the Google Test framework for parallel execution via CTest [test/CMakeLists.txt:138-196](). 

For detailed information on test categorization, labels, reference datasets, and validation strategies, see [Testing Framework](#5.2).

Diagram: Testing Framework Overview
```mermaid
graph TD
    CMakeConfig["test/CMakeLists.txt"] --> AddTest["add_test_executable()"]
    AddTest --> TypeFilter["Filter by DTYPES & GPU Target"]
    TypeFilter --> CTest["CTest Suite"]
    CTest --> SmokeReg["Smoke vs Regression Tests"]
```

Sources: [test/CMakeLists.txt:1-15](), [test/CMakeLists.txt:138-196]()

---

## 5.3 Performance Profiling and ckProfiler

Performance analysis and benchmarking are driven by `ckProfiler`, configured via [profiler/src/CMakeLists.txt:1-16]() and implemented across various profile sources like [profiler/src/profiler.cpp:1-30](). Performance scripts and processing utilities ([script/process_perf_data.py:1-41]()) automate metric extraction, TFlops measurement, and baseline comparisons. 

For a complete guide on Profiler structure, per-op profiling routines, and data analysis, see [Performance Profiling and ckProfiler](#5.3).

Diagram: Performance Profiling Infrastructure
```mermaid
graph TD
    ProfilerCMake["profiler/src/CMakeLists.txt"] --> CKProfiler["ckProfiler Executable"]
    CKProfiler --> ProfileOps["profile_gemm.cpp / profile_reduce.cpp"]
    ProfileOps --> PerfScripts["script/process_perf_data.py"]
    PerfScripts --> Database["MySQL Storage & Regression Analysis"]
```

Sources: [profiler/src/CMakeLists.txt:1-16](), [profiler/src/profiler.cpp:1-30](), [script/process_perf_data.py:1-41]()

---

## 5.4 Documentation System

Documentation is generated using a Sphinx-based documentation framework with conceptual guides and Doxygen-integrated API references. Source files reside in the `docs/` directory, supporting local builds and online publication as noted in [README.md:1-16]() and [README.md:41-45](). 

For instructions on building docs locally, contributing content, and exploring conceptual `ck_tile` guides, see [Documentation System](#5.4).

Diagram: Documentation System Structure
```mermaid
graph TD
    DocsDir["docs/ Directory"] --> Sphinx["Sphinx Documentation Engine"]
    Sphinx --> Conceptual["Conceptual Guides & ck_tile Docs"]
    Sphinx --> API["Doxygen API References"]
```

Sources: [README.md:1-16](), [README.md:41-45]()

---

**Page Sources:**  
[Jenkinsfile:1-36](),  
[groovy/vars/ck.groovy:115-128](),  
[Dockerfile:1-25](),  
[test/CMakeLists.txt:1-15](),  
[test/CMakeLists.txt:138-196](),  
[profiler/src/CMakeLists.txt:1-16](),  
[profiler/src/profiler.cpp:1-30](),  
[script/process_perf_data.py:1-41](),  
[README.md:1-16](),  
[README.md:41-45]()

---


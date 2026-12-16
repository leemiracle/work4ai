<!-- source: DeepWiki mcp.deepwiki.com · repo jax-ml/jax · page 8 System Infrastructure · fetched 2026-11-19 -->

# System Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD.bazel](BUILD.bazel)
- [CHANGELOG.md](CHANGELOG.md)
- [MODULE.bazel](MODULE.bazel)
- [WORKSPACE](WORKSPACE)
- [benchmarks/mosaic/BUILD](benchmarks/mosaic/BUILD)
- [benchmarks/mosaic/matmul_bench.py](benchmarks/mosaic/matmul_bench.py)
- [build_wheel.py](build_wheel.py)
- [docs/jax.rst](docs/jax.rst)
- [jax/BUILD](jax/BUILD)
- [jax/__init__.py](jax/__init__.py)
- [jax/_src/config.py](jax/_src/config.py)
- [jax/experimental/jax2tf/tests/BUILD](jax/experimental/jax2tf/tests/BUILD)
- [jax/experimental/mosaic/gpu/examples/BUILD](jax/experimental/mosaic/gpu/examples/BUILD)
- [jax/tools/colab_tpu.py](jax/tools/colab_tpu.py)
- [jax/version.py](jax/version.py)
- [jaxlib/jax.bzl](jaxlib/jax.bzl)
- [jaxlib/jax_python_wheel.bzl](jaxlib/jax_python_wheel.bzl)
- [jaxlib/tools/BUILD.bazel](jaxlib/tools/BUILD.bazel)
- [jaxlib/tools/build_gpu_kernels_wheel.py](jaxlib/tools/build_gpu_kernels_wheel.py)
- [jaxlib/tools/build_gpu_plugin_wheel.py](jaxlib/tools/build_gpu_plugin_wheel.py)
- [jaxlib/tools/build_utils.py](jaxlib/tools/build_utils.py)
- [setup.py](setup.py)
- [tests/BUILD](tests/BUILD)
- [tests/mosaic/BUILD](tests/mosaic/BUILD)
- [tests/pallas/BUILD](tests/pallas/BUILD)
- [tests/version_test.py](tests/version_test.py)
- [third_party/external_deps/BUILD.bazel](third_party/external_deps/BUILD.bazel)
- [third_party/external_deps/external_deps.bzl.tpl](third_party/external_deps/external_deps.bzl.tpl)
- [third_party/external_deps/workspace.bzl](third_party/external_deps/workspace.bzl)
- [third_party/xla/revision.bzl](third_party/xla/revision.bzl)
- [third_party/xla/workspace.bzl](third_party/xla/workspace.bzl)

</details>



## Purpose and Scope

This document covers JAX's system infrastructure, including the build system (Bazel), runtime configuration management, version management, package distribution, testing framework, and dependency management. For information about the compilation pipeline and XLA integration details, see [XLA Compiler Integration](#2.4). For testing utilities and test harnesses, see [Testing Framework](#8.3).

---

## Build System Architecture

JAX uses Bazel as its primary build system, with a modular dependency structure that integrates XLA, Python dependencies, and hardware-specific backends.

### Bazel Workspace Structure

```mermaid
graph TB
    subgraph "Root Configuration"
        WORKSPACE["WORKSPACE<br/>(legacy)"]
        MODULE["MODULE.bazel<br/>(bzlmod)"]
    end
    
    subgraph "Third-Party Dependencies"
        XLA_WS["third_party/xla/workspace.bzl"]
        XLA_REV["third_party/xla/revision.bzl<br/>XLA_COMMIT, XLA_SHA256"]
        FLATBUF["third_party/flatbuffers"]
        EXT_DEPS["third_party/external_deps"]
    end
    
    subgraph "Build Rules & Macros"
        JAX_BZL["jaxlib/jax.bzl<br/>jax_multiplatform_test<br/>jax_wheel<br/>py_deps"]
        BUILD_TOOLS["jaxlib/tools/BUILD.bazel<br/>build_wheel_tool<br/>jaxlib_wheel<br/>jax_cuda_plugin_wheel"]
    end
    
    subgraph "Package Targets"
        JAX_BUILD["jax/BUILD<br/>:jax library"]
        ROOT_BUILD["BUILD.bazel<br/>:jax_wheel<br/>:jax_sources"]
        JAXLIB_BUILD["jaxlib/BUILD<br/>:jaxlib binaries"]
    end
    
    MODULE --> XLA_WS
    MODULE --> XLA_REV
    WORKSPACE --> XLA_WS
    XLA_WS --> XLA_REV
    
    JAX_BZL --> BUILD_TOOLS
    BUILD_TOOLS --> ROOT_BUILD
    BUILD_TOOLS --> JAX_BUILD
    BUILD_TOOLS --> JAXLIB_BUILD
    
    style XLA_REV fill:#f9f9f9
    style JAX_BZL fill:#f9f9f9
```

**Diagram: Bazel Build System Organization**

The build system uses both legacy `WORKSPACE` and modern `MODULE.bazel` (bzlmod) approaches. Key integration point is XLA version pinning through `third_party/xla/revision.bzl`.

Sources: [WORKSPACE:1-202](), [MODULE.bazel:1-169](), [third_party/xla/workspace.bzl:1-39](), [third_party/xla/revision.bzl:1-26]()

### XLA Version Pinning

JAX pins a specific XLA commit to ensure reproducible builds:

```mermaid
graph LR
    subgraph "Version Control"
        REV["revision.bzl<br/>XLA_COMMIT=11991b81<br/>XLA_SHA256=6bc16cf1"]
        WS["workspace.bzl<br/>tf_http_archive()"]
    end
    
    subgraph "Downloaded XLA"
        ARCHIVE["xla-{commit}.tar.gz"]
        XLA_SRC["@xla repository"]
    end
    
    subgraph "JAX Integration"
        JAX_COMPILE["JAX compilation<br/>uses XLA"]
        JAXLIB["jaxlib binaries<br/>link XLA"]
    end
    
    REV --> WS
    WS --> ARCHIVE
    ARCHIVE --> XLA_SRC
    XLA_SRC --> JAX_COMPILE
    XLA_SRC --> JAXLIB
    
    style REV fill:#f9f9f9
```

**Diagram: XLA Version Pinning Mechanism**

The `XLA_COMMIT` and `XLA_SHA256` constants in [third_party/xla/revision.bzl:24-25]() specify the exact XLA version. This is fetched via `tf_http_archive` in [third_party/xla/workspace.bzl:20-25]().

Sources: [third_party/xla/revision.bzl:17-26](), [third_party/xla/workspace.bzl:19-25]()

### Build Configuration Flags

```mermaid
graph TB
    subgraph "JAX Build Flags"
        BUILD_JAX["//jax:build_jax<br/>values: true/false/wheel"]
        BUILD_JAXLIB["//jax:build_jaxlib<br/>values: true/false/wheel"]
    end
    
    subgraph "Configuration Paths"
        TRUE["build_jax=true<br/>Build from source"]
        FALSE["build_jax=false<br/>Use PyPI wheel"]
        WHEEL["build_jax=wheel<br/>Use local wheel"]
    end
    
    subgraph "Test Dependencies"
        CPU_DEPS["_cpu_test_deps()<br/>jaxlib or py_import"]
        GPU_DEPS["_gpu_test_deps()<br/>cuda plugin deps"]
        TEST_TARGETS["jax_multiplatform_test"]
    end
    
    BUILD_JAX --> TRUE
    BUILD_JAX --> FALSE
    BUILD_JAX --> WHEEL
    
    TRUE --> CPU_DEPS
    FALSE --> CPU_DEPS
    WHEEL --> CPU_DEPS
    
    CPU_DEPS --> TEST_TARGETS
    GPU_DEPS --> TEST_TARGETS
    
    style BUILD_JAX fill:#f9f9f9
```

**Diagram: Build Configuration System**

The flags `build_jax` and `build_jaxlib` control whether JAX/jaxlib are built from source or used as pre-built wheels. This is implemented in [jax/BUILD:36-108]() and used by test infrastructure in [jaxlib/jax.bzl:186-242]().

Sources: [jax/BUILD:36-108](), [jaxlib/jax.bzl:186-242]()

---

## Configuration Management System

JAX provides a comprehensive runtime configuration system through `jax.config`, supporting both global settings and thread-local contexts.

### Configuration State Architecture

```mermaid
graph TB
    subgraph "User API"
        CONFIG["jax.config<br/>Config instance"]
        GETATTR["config.jax_enable_x64<br/>property access"]
        CONTEXT["enable_x64(True)<br/>context manager"]
    end
    
    subgraph "State Management"
        STATE["State[T]<br/>config_ext.Config"]
        GLOBAL["global value<br/>set_global()"]
        LOCAL["thread-local value<br/>swap_local()"]
    end
    
    subgraph "Hook System"
        GLOBAL_HOOK["update_global_hook<br/>Callable[[T], None]"]
        LOCAL_HOOK["update_thread_local_hook<br/>Callable[[T | None], None]"]
    end
    
    subgraph "Backend Integration"
        XLA_CLIENT["xla_client._xla.config<br/>C++ config system"]
        JIT_KEY["include_in_jit_key<br/>compilation cache"]
        TRACE_CTX["include_in_trace_context<br/>trace tracking"]
    end
    
    CONFIG --> GETATTR
    CONFIG --> CONTEXT
    GETATTR --> STATE
    CONTEXT --> STATE
    
    STATE --> GLOBAL
    STATE --> LOCAL
    
    STATE --> GLOBAL_HOOK
    STATE --> LOCAL_HOOK
    
    STATE --> XLA_CLIENT
    STATE --> JIT_KEY
    STATE --> TRACE_CTX
    
    style STATE fill:#f9f9f9
    style XLA_CLIENT fill:#f9f9f9
```

**Diagram: Configuration State Architecture**

The configuration system uses `State` objects [jax/_src/config.py:239-298]() that wrap C++ config storage [jax/_src/config.py:35]() and support both global and thread-local values with optional hooks.

Sources: [jax/_src/config.py:103-158](), [jax/_src/config.py:239-298](), [jax/_src/config.py:300-333]()

### Configuration Option Types

| Function | Type | Default Handling | Example |
|----------|------|------------------|---------|
| `bool_state()` | Boolean | Environment variable `JAX_*` | `jax_enable_x64` |
| `enum_state()` | String enum | Environment variable | `jax_default_prng_impl` |
| `optional_enum_state()` | String or None | Environment variable | `jax_platforms` |
| `enum_class_state()` | Enum class | Environment variable | `EffortLevel` |

Sources: [jax/_src/config.py:344-436](), [jax/_src/config.py:438-505](), [jax/_src/config.py:507-563](), [jax/_src/config.py:565-632]()

### Configuration Creation Pattern

```python
# Example from config.py
jax_enable_x64 = bool_state(
    name='jax_enable_x64',
    default=False,
    help='Enable 64-bit types...',
    update_global_hook=_update_x64_global,
    update_thread_local_hook=_update_x64_thread_local,
    include_in_jit_key=True,
)
```

Each configuration option is created via helper functions that:
1. Parse environment variables using `bool_env()` or `os.getenv()` [jax/_src/config.py:65-88]()
2. Create a `State` instance with hooks [jax/_src/config.py:239-273]()
3. Register with the `Config` singleton [jax/_src/config.py:134-138]()
4. Expose as a property [jax/_src/config.py:434]()

Sources: [jax/_src/config.py:344-436](), [jax/_src/config.py:65-88]()

### Absl Flags Integration

```mermaid
graph LR
    subgraph "JAX Config"
        JAX_STATE["State instances<br/>in config._value_holders"]
        META["config.meta<br/>type and help info"]
    end
    
    subgraph "Absl Integration"
        CONFIG_WITH_ABSL["config.config_with_absl()<br/>called at startup"]
        DEFINE["absl_flags.DEFINE_bool/enum<br/>creates flags"]
        PARSE["FLAGS parsing<br/>argv processing"]
    end
    
    subgraph "Flag Updates"
        COMPLETE["complete_absl_config()<br/>after flag parsing"]
        UPDATE["holder._set(flag.value)<br/>if flag.present"]
    end
    
    JAX_STATE --> CONFIG_WITH_ABSL
    META --> CONFIG_WITH_ABSL
    CONFIG_WITH_ABSL --> DEFINE
    DEFINE --> PARSE
    PARSE --> COMPLETE
    COMPLETE --> UPDATE
    UPDATE --> JAX_STATE
    
    style CONFIG_WITH_ABSL fill:#f9f9f9
```

**Diagram: Absl Flags Integration Flow**

The `config_with_absl()` method [jax/_src/config.py:140-179]() registers JAX config options as absl flags, allowing command-line configuration via `--jax_enable_x64=true` style arguments.

Sources: [jax/_src/config.py:140-179](), [jax/_src/config.py:181-196]()

---

## Version Management and Release Process

JAX uses a sophisticated version string generation system that adapts to different build contexts (development, nightly, release).

### Version String Construction

```mermaid
graph TB
    subgraph "Version Sources"
        BASE["_version = '0.9.1'<br/>jax/version.py:24"]
        RELEASE["_release_version<br/>None or set by build"]
        GIT["_git_hash<br/>None or set by build"]
    end
    
    subgraph "Environment Variables"
        ENV_SUFFIX["WHEEL_VERSION_SUFFIX"]
        ENV_RELEASE["JAX_RELEASE/JAXLIB_RELEASE"]
        ENV_NIGHTLY["JAX_NIGHTLY/JAXLIB_NIGHTLY"]
        ENV_CUSTOM["JAX_CUSTOM_VERSION_SUFFIX"]
    end
    
    subgraph "Version Calculation"
        CHECK_RELEASE{"_release_version set?"}
        CHECK_SUFFIX{"WHEEL_VERSION_SUFFIX?"}
        CHECK_ENV{"JAX_RELEASE?"}
        CHECK_NIGHTLY{"JAX_NIGHTLY?"}
        GIT_VER["_version_from_git_tree()<br/>dev{date}+{hash}"]
        DATE_VER["_version_from_todays_date()<br/>dev{date}"]
    end
    
    subgraph "Output"
        FINAL["__version__<br/>0.9.1.dev20250120+ge58560f"]
    end
    
    BASE --> CHECK_RELEASE
    RELEASE --> CHECK_RELEASE
    
    CHECK_RELEASE -->|Yes| FINAL
    CHECK_RELEASE -->|No| CHECK_SUFFIX
    
    ENV_SUFFIX --> CHECK_SUFFIX
    CHECK_SUFFIX -->|Yes| FINAL
    CHECK_SUFFIX -->|No| CHECK_ENV
    
    ENV_RELEASE --> CHECK_ENV
    CHECK_ENV -->|Yes| FINAL
    CHECK_ENV -->|No| CHECK_NIGHTLY
    
    ENV_NIGHTLY --> CHECK_NIGHTLY
    CHECK_NIGHTLY -->|Yes| DATE_VER
    CHECK_NIGHTLY -->|No| GIT_VER
    
    DATE_VER --> FINAL
    GIT_VER --> FINAL
    ENV_CUSTOM --> GIT_VER
    
    style CHECK_RELEASE fill:#f9f9f9
    style FINAL fill:#f9f9f9
```

**Diagram: Version String Construction Logic**

The version calculation in `_get_version_string()` [jax/version.py:33-40]() follows a priority chain: release version → environment suffix → release flag → nightly flag → git tree → today's date.

Sources: [jax/version.py:24-69](), [jax/version.py:33-40](), [jax/version.py:48-69](), [jax/version.py:72-93]()

### Jaxlib Compatibility

JAX maintains compatibility requirements with jaxlib versions:

```python
# From version.py
_minimum_jaxlib_version = '0.9.0'

# From setup.py
install_requires=[
    f'jaxlib >={_minimum_jaxlib_version}, <={_jax_version}',
    # ... other deps
]
```

The version bounds are defined in [jax/version.py:159]() and used in [setup.py:64]() to ensure compatible jaxlib versions. For pre-release builds, "rc0" suffix is appended [setup.py:44-46]().

Sources: [jax/version.py:159](), [setup.py:22-46](), [setup.py:63-69]()

### Build-Time Version Injection

```mermaid
graph LR
    subgraph "Setup Process"
        SETUP["setup.py<br/>_build_py/_sdist"]
        VERSION_MODULE["load_version_module()"]
        CMDCLASS["_get_cmdclass()"]
    end
    
    subgraph "Version Writing"
        GET_VER["_get_version_for_build()"]
        WRITE["_write_version(fname)<br/>replace _release_version"]
        BUILD_DIR["build tree<br/>version.py modified"]
    end
    
    subgraph "Environment Context"
        ENV_BUILD["JAX_RELEASE=1<br/>JAX_NIGHTLY=1<br/>WHEEL_VERSION_SUFFIX"]
        GIT_HASH["JAX_GIT_HASH"]
    end
    
    SETUP --> VERSION_MODULE
    VERSION_MODULE --> CMDCLASS
    CMDCLASS --> GET_VER
    ENV_BUILD --> GET_VER
    GET_VER --> WRITE
    GIT_HASH --> WRITE
    WRITE --> BUILD_DIR
    
    style GET_VER fill:#f9f9f9
    style WRITE fill:#f9f9f9
```

**Diagram: Build-Time Version Injection Process**

During wheel building, `setup.py` loads the version module [setup.py:28-33](), calculates the build version [jax/version.py:72-93](), and writes it into the source tree [jax/version.py:102-122]() via custom build commands [jax/version.py:124-155]().

Sources: [setup.py:28-38](), [jax/version.py:72-93](), [jax/version.py:102-122](), [jax/version.py:124-155]()

---

## Package and Distribution System

JAX is distributed as multiple wheel packages: `jax` (Python code), `jaxlib` (compiled binaries), and platform-specific plugin wheels (CUDA, ROCm).

### Wheel Package Architecture

```mermaid
graph TB
    subgraph "Core Packages"
        JAX_WHL["jax wheel<br/>Pure Python<br/>jax/*.py"]
        JAXLIB_WHL["jaxlib wheel<br/>Platform-specific<br/>_jax.so, libjax_common.so"]
    end
    
    subgraph "Plugin Packages"
        CUDA12["jax-cuda12-plugin<br/>CUDA 12.x support<br/>_cuda12_plugin.so"]
        CUDA13["jax-cuda13-plugin<br/>CUDA 13.x support<br/>_cuda13_plugin.so"]
        ROCM["jax-rocm7-plugin<br/>ROCm 7.x support<br/>_rocm_plugin.so"]
    end
    
    subgraph "Optional Extras"
        WITH_CUDA["[with-cuda]<br/>CUDA redistributions<br/>libcudart, libcublas, etc"]
        LOCAL["[cuda12-local]<br/>Use system CUDA"]
    end
    
    subgraph "Dependencies"
        ML_DTYPES["ml_dtypes>=0.5.0"]
        NUMPY["numpy>=2.0"]
        SCIPY["scipy>=1.13"]
        OPT_EINSUM["opt_einsum"]
    end
    
    JAX_WHL -->|requires| JAXLIB_WHL
    JAX_WHL -->|requires| ML_DTYPES
    JAX_WHL -->|requires| NUMPY
    JAX_WHL -->|requires| SCIPY
    JAX_WHL -->|requires| OPT_EINSUM
    
    CUDA12 -->|optional| WITH_CUDA
    CUDA12 -->|optional| LOCAL
    
    style JAX_WHL fill:#f9f9f9
    style JAXLIB_WHL fill:#f9f9f9
```

**Diagram: JAX Package Distribution Structure**

The package architecture separates Python code (`jax`) from compiled binaries (`jaxlib`) and hardware-specific plugins. Dependencies are specified in [setup.py:63-69]() and extras in [setup.py:70-131]().

Sources: [setup.py:51-143](), [setup.py:63-69](), [setup.py:89-102]()

### Wheel Build Targets

| Target | Purpose | Output | Platform-Specific |
|--------|---------|--------|-------------------|
| `:jax_wheel` | JAX Python package | `jax-{version}-py3-none-any.whl` | No |
| `:jaxlib_wheel` | Core binaries | `jaxlib-{version}-{platform}.whl` | Yes |
| `:jax_cuda12_plugin_wheel` | CUDA 12 support | `jax_cuda12_plugin-{version}.whl` | Yes |
| `:jax_cuda12_pjrt_wheel` | CUDA 12 PJRT | `jax_cuda12_pjrt-{version}.whl` | Yes |
| `:jax_rocm_plugin_wheel` | ROCm support | `jax_rocm7_plugin-{version}.whl` | Yes |

Sources: [BUILD.bazel:27-117](), [jaxlib/tools/BUILD.bazel:138-182](), [jaxlib/tools/BUILD.bazel:283-349]()

### Build Process

```mermaid
graph TB
    subgraph "Source Collection"
        WHEEL_SRC["wheel_sources()<br/>py_srcs, data_srcs, static_srcs"]
        JAX_SRC["jax_sources target<br/>collects //jax tree"]
        JAXLIB_SRC["jaxlib_sources target<br/>collects //jaxlib binaries"]
    end
    
    subgraph "Wheel Building"
        BUILD_TOOL["build_wheel_tool<br/>py_binary"]
        BUILD_SCRIPT["build_wheel.py<br/>uses setuptools"]
        SETUP_PY["setup.py<br/>package metadata"]
    end
    
    subgraph "Wheel Assembly"
        JAX_WHEEL["jax_wheel rule<br/>bazel macro"]
        PLATFORM_TAG["platform_tags.py<br/>manylinux_2_27_x86_64"]
        VERSION_INJECT["_write_version()<br/>inject build version"]
    end
    
    subgraph "Output"
        DIST["dist/ directory<br/>.whl files"]
    end
    
    WHEEL_SRC --> JAX_SRC
    WHEEL_SRC --> JAXLIB_SRC
    
    JAX_SRC --> JAX_WHEEL
    JAXLIB_SRC --> JAX_WHEEL
    
    BUILD_TOOL --> BUILD_SCRIPT
    BUILD_SCRIPT --> SETUP_PY
    SETUP_PY --> VERSION_INJECT
    
    JAX_WHEEL --> BUILD_TOOL
    JAX_WHEEL --> PLATFORM_TAG
    
    JAX_WHEEL --> DIST
    
    style JAX_WHEEL fill:#f9f9f9
```

**Diagram: Wheel Build Process Flow**

The build process uses the `wheel_sources` macro [BUILD.bazel:28-93]() to collect files, then `jax_wheel` macro [jaxlib/jax.bzl:2267-2342]() to build wheels via `build_wheel.py` [jaxlib/tools/BUILD.bazel:139-150]().

Sources: [BUILD.bazel:28-93](), [jaxlib/tools/BUILD.bazel:138-150](), [jaxlib/tools/build_wheel.py:1-19]()

### GPU Plugin Wheel Build

GPU plugins have specialized build scripts:

```mermaid
graph TB
    subgraph "Plugin Components"
        PLUGIN_SO["_cuda12_plugin.so<br/>GPU runtime library"]
        PJRT_SO["_pjrt_cuda.so<br/>PJRT plugin"]
        KERNELS["GPU kernels<br/>compiled PTX/CUBIN"]
    end
    
    subgraph "Build Scripts"
        GPU_PLUGIN["build_gpu_plugin_wheel.py<br/>plugin package builder"]
        GPU_KERNELS["build_gpu_kernels_wheel.py<br/>kernels package builder"]
        BUILD_UTILS["build_utils.py<br/>shared utilities"]
    end
    
    subgraph "Dependencies"
        NVIDIA_DEPS["nvidia-requirements.txt<br/>CUDA redistributions"]
        VERSION_DATA["nvidia_wheel_versions_data<br/>version mapping"]
        SETUP_UTIL["setup_py_nvidia_dependencies_util<br/>from XLA"]
    end
    
    subgraph "Output Packages"
        PLUGIN_WHL["jax-cuda12-plugin wheel<br/>with [with-cuda] extra"]
        KERNELS_WHL["jax-cuda12-kernels wheel<br/>kernel binaries"]
    end
    
    PLUGIN_SO --> GPU_PLUGIN
    PJRT_SO --> GPU_PLUGIN
    KERNELS --> GPU_KERNELS
    
    GPU_PLUGIN --> BUILD_UTILS
    GPU_KERNELS --> BUILD_UTILS
    
    NVIDIA_DEPS --> VERSION_DATA
    VERSION_DATA --> SETUP_UTIL
    SETUP_UTIL --> GPU_PLUGIN
    
    GPU_PLUGIN --> PLUGIN_WHL
    GPU_KERNELS --> KERNELS_WHL
    
    style GPU_PLUGIN fill:#f9f9f9
    style GPU_KERNELS fill:#f9f9f9
```

**Diagram: GPU Plugin Wheel Build System**

GPU plugins are built with specialized scripts [jaxlib/tools/build_gpu_plugin_wheel.py:1-80]() and [jaxlib/tools/build_gpu_kernels_wheel.py:1-50]() that handle CUDA/ROCm-specific dependencies and version management.

Sources: [jaxlib/tools/build_gpu_plugin_wheel.py:1-152](), [jaxlib/tools/build_gpu_kernels_wheel.py:1-143](), [jaxlib/tools/build_utils.py:1-30]()

---

## Testing Framework

JAX uses a multi-backend testing infrastructure that runs tests across CPU, GPU, and TPU platforms with backend-specific configurations.

### Test Macro System

```mermaid
graph TB
    subgraph "Test Definition"
        USER_TEST["test file<br/>foo_test.py"]
        TEST_MACRO["jax_multiplatform_test<br/>name, srcs, deps"]
    end
    
    subgraph "Backend Configuration"
        ENABLE_BACKENDS["enable_backends<br/>['cpu', 'gpu', 'tpu']"]
        ENABLE_CONFIGS["enable_configs<br/>['gpu_h100', 'tpu_v5e']"]
        DISABLE_CONFIGS["disable_configs<br/>exclude specific configs"]
    end
    
    subgraph "Test Variants"
        CPU_TEST["foo_test_cpu"]
        GPU_TEST["foo_test_gpu"]
        TPU_TEST["foo_test_tpu"]
        GPU_H100["foo_test_gpu_h100"]
    end
    
    subgraph "Dependencies"
        CPU_DEPS["_cpu_test_deps()<br/>jaxlib"]
        GPU_DEPS["_gpu_test_deps()<br/>cuda plugins"]
        JAX_DEPS["_get_jax_test_deps()<br/>jax package"]
    end
    
    subgraph "Execution"
        BACKEND_SUITE["backend test suites<br/>:cpu_tests, :gpu_tests"]
        SHARD_COUNT["shard_count<br/>parallel execution"]
    end
    
    USER_TEST --> TEST_MACRO
    TEST_MACRO --> ENABLE_BACKENDS
    TEST_MACRO --> ENABLE_CONFIGS
    TEST_MACRO --> DISABLE_CONFIGS
    
    ENABLE_BACKENDS --> CPU_TEST
    ENABLE_BACKENDS --> GPU_TEST
    ENABLE_BACKENDS --> TPU_TEST
    ENABLE_CONFIGS --> GPU_H100
    
    CPU_TEST --> CPU_DEPS
    GPU_TEST --> GPU_DEPS
    TPU_TEST --> CPU_DEPS
    
    CPU_DEPS --> JAX_DEPS
    GPU_DEPS --> JAX_DEPS
    
    CPU_TEST --> BACKEND_SUITE
    GPU_TEST --> BACKEND_SUITE
    TPU_TEST --> BACKEND_SUITE
    
    TEST_MACRO --> SHARD_COUNT
    
    style TEST_MACRO fill:#f9f9f9
    style BACKEND_SUITE fill:#f9f9f9
```

**Diagram: Multi-Backend Test Infrastructure**

The `jax_multiplatform_test` macro [jaxlib/jax.bzl:245-449]() generates multiple test variants for different backends and configurations, with appropriate dependencies and sharding.

Sources: [jaxlib/jax.bzl:245-449](), [jaxlib/jax.bzl:186-210](), [jaxlib/jax.bzl:212-242]()

### Test Suite Generation

```mermaid
graph LR
    subgraph "Generator Macro"
        GEN["jax_generate_backend_suites()<br/>automatic suite creation"]
    end
    
    subgraph "Generated Suites"
        CPU_SUITE[":cpu_tests<br/>tags=['cpu']"]
        GPU_SUITE[":gpu_tests<br/>tags=['gpu']"]
        TPU_SUITE[":tpu_tests<br/>tags=['tpu']"]
        ALL["test suite aggregation"]
    end
    
    subgraph "Test Discovery"
        TAGS["test tags<br/>from test definitions"]
        BACKENDS["ALL_BACKENDS<br/>['cpu', 'gpu', 'tpu']"]
    end
    
    GEN --> TAGS
    GEN --> BACKENDS
    
    TAGS --> CPU_SUITE
    TAGS --> GPU_SUITE
    TAGS --> TPU_SUITE
    
    CPU_SUITE --> ALL
    GPU_SUITE --> ALL
    TPU_SUITE --> ALL
    
    style GEN fill:#f9f9f9
```

**Diagram: Test Suite Generation**

The `jax_generate_backend_suites` macro [jaxlib/jax.bzl:451-464]() automatically creates test suites for each backend by collecting tests with appropriate tags. Used in [tests/BUILD:32]().

Sources: [jaxlib/jax.bzl:451-464](), [tests/BUILD:32]()

### Backend-Specific Test Configuration

Example test configuration from `tests/BUILD`:

```python
jax_multiplatform_test(
    name = "api_test",
    srcs = ["api_test.py"],
    enable_configs = ["tpu_v3_x4"],
    shard_count = {
        "cpu": 5,
        "gpu": 5,
        "tpu": 5,
    },
    deps = py_deps(["absl/testing", "numpy"]),
)
```

Configuration options:
- `enable_backends`: Explicit backend list [jaxlib/jax.bzl:254]()
- `enable_configs`: Specific hardware configs [jaxlib/jax.bzl:258]()
- `disable_configs`: Exclude configs [jaxlib/jax.bzl:257]()
- `shard_count`: Parallel test shards [jaxlib/jax.bzl:252]()
- `backend_tags`: Backend-specific tags [jaxlib/jax.bzl:256]()

Sources: [tests/BUILD:34-50](), [jaxlib/jax.bzl:245-260]()

### Test Dependencies Management

```mermaid
graph TB
    subgraph "Dependency Resolution"
        GET_DEPS["_get_jax_test_deps(deps)<br/>resolve jax deps"]
        BUILD_JAX_FLAG["--//jax:build_jax flag"]
    end
    
    subgraph "JAX Source Path"
        BUILD_TRUE["build_jax=true<br/>use source deps"]
        SOURCE_DEPS["//jax build targets<br/>+ pypi transitive deps"]
    end
    
    subgraph "JAX Wheel Path"
        BUILD_FALSE["build_jax=false<br/>use PyPI wheel"]
        BUILD_WHEEL["build_jax=wheel<br/>use local wheel"]
        JAX_WHEEL_DEP["//:jax_wheel_with_internal_test_util"]
        JAX_PY_IMPORT["//:jax_py_import"]
    end
    
    subgraph "Common Transitive"
        TRANSITIVE["ml_dtypes, scipy<br/>opt_einsum, flatbuffers<br/>+ test-specific deps"]
    end
    
    GET_DEPS --> BUILD_JAX_FLAG
    BUILD_JAX_FLAG --> BUILD_TRUE
    BUILD_JAX_FLAG --> BUILD_FALSE
    BUILD_JAX_FLAG --> BUILD_WHEEL
    
    BUILD_TRUE --> SOURCE_DEPS
    BUILD_FALSE --> JAX_WHEEL_DEP
    BUILD_WHEEL --> JAX_PY_IMPORT
    
    SOURCE_DEPS --> TRANSITIVE
    JAX_WHEEL_DEP --> TRANSITIVE
    JAX_PY_IMPORT --> TRANSITIVE
    
    style GET_DEPS fill:#f9f9f9
```

**Diagram: Test Dependency Resolution**

Test dependencies are resolved based on the `build_jax` flag, either using source targets or wheel imports, with transitive dependencies added [jaxlib/jax.bzl:212-242]().

Sources: [jaxlib/jax.bzl:212-242](), [jaxlib/jax.bzl:166-184]()

---

## Dependency Management

JAX manages dependencies through multiple mechanisms: Python package dependencies, XLA version pinning, and hardware-specific plugin dependencies.

### Python Dependency Mapping

```mermaid
graph TB
    subgraph "Dependency Registry"
        PY_DEPS["_py_deps dict<br/>package -> bazel targets"]
    end
    
    subgraph "Core Dependencies"
        NUMPY["numpy -> @pypi//numpy"]
        ML_DTYPES["ml_dtypes -> @pypi//ml_dtypes"]
        SCIPY["scipy -> @pypi//scipy"]
        OPT_EINSUM["opt_einsum -> @pypi//opt_einsum"]
    end
    
    subgraph "Optional Dependencies"
        TENSORFLOW["tensorflow -> @pypi//tensorflow<br/>excluded in 3.13-ft, 3.14*"]
        TENSORSTORE["tensorstore -> @pypi//tensorstore"]
        CLOUDPICKLE["cloudpickle -> @pypi//cloudpickle"]
        ZSTANDARD["zstandard<br/>excluded in 3.13+, 3.14*"]
    end
    
    subgraph "Test Dependencies"
        ABSL["absl/* -> @pypi//absl_py"]
        HYPOTHESIS["hypothesis -> @pypi//hypothesis"]
        PORTPICKER["portpicker -> @pypi//portpicker"]
    end
    
    subgraph "Helper Functions"
        GET_OPTIONAL["get_optional_dep()<br/>check Python version"]
        PY_DEPS_FN["py_deps(package)<br/>return targets"]
    end
    
    PY_DEPS --> NUMPY
    PY_DEPS --> ML_DTYPES
    PY_DEPS --> SCIPY
    PY_DEPS --> OPT_EINSUM
    
    PY_DEPS --> TENSORFLOW
    PY_DEPS --> TENSORSTORE
    PY_DEPS --> CLOUDPICKLE
    PY_DEPS --> ZSTANDARD
    
    PY_DEPS --> ABSL
    PY_DEPS --> HYPOTHESIS
    PY_DEPS --> PORTPICKER
    
    GET_OPTIONAL --> TENSORFLOW
    GET_OPTIONAL --> ZSTANDARD
    
    PY_DEPS_FN --> PY_DEPS
    
    style PY_DEPS fill:#f9f9f9
    style PY_DEPS_FN fill:#f9f9f9
```

**Diagram: Python Dependency Resolution System**

The `py_deps()` function [jaxlib/jax.bzl:116-127]() maps package names to Bazel targets using the `_py_deps` dictionary [jaxlib/jax.bzl:80-108](), with version-specific handling via `get_optional_dep()` [jaxlib/jax.bzl:72-78]().

Sources: [jaxlib/jax.bzl:72-127](), [jaxlib/jax.bzl:80-108]()

### Requirements Lock Files

JAX maintains separate requirements lock files for each Python version:

| File | Python Version | Purpose |
|------|---------------|---------|
| `requirements_lock_3_11.txt` | 3.11 | Standard dependencies |
| `requirements_lock_3_12.txt` | 3.12 | Standard dependencies |
| `requirements_lock_3_13.txt` | 3.13 | Standard dependencies |
| `requirements_lock_3_14.txt` | 3.14 | Standard dependencies |
| `requirements_lock_3_13_ft.txt` | 3.13 free-threaded | Free-threading build |
| `requirements_lock_3_14_ft.txt` | 3.14 free-threaded | Free-threading build |

These are referenced in [WORKSPACE:66-72]() and [MODULE.bazel:110-125]() for hermetic Python builds.

Sources: [WORKSPACE:50-73](), [MODULE.bazel:96-128]()

### XLA Dependency Integration

```mermaid
graph TB
    subgraph "XLA Source Control"
        XLA_COMMIT["XLA_COMMIT<br/>11991b81799e9f54"]
        XLA_SHA256["XLA_SHA256<br/>6bc16cf102ea9666"]
        REV_FILE["third_party/xla/revision.bzl"]
    end
    
    subgraph "Repository Setup"
        WS_FUNC["repo() in workspace.bzl<br/>tf_http_archive()"]
        ARCHIVE_URL["github.com/openxla/xla<br/>/archive/{commit}.tar.gz"]
        XLA_REPO["@xla repository<br/>extracted source"]
    end
    
    subgraph "XLA Workspace Files"
        XLA_WS0["@xla//:workspace0.bzl"]
        XLA_WS1["@xla//:workspace1.bzl"]
        XLA_WS2["@xla//:workspace2.bzl"]
        XLA_WS3["@xla//:workspace3.bzl"]
        XLA_WS4["@xla//:workspace4.bzl"]
    end
    
    subgraph "JAX Integration"
        JAXLIB_DEPS["//jaxlib dependencies<br/>link XLA libraries"]
        COMPILE_TARGETS["JAX compilation<br/>uses XLA compiler"]
    end
    
    XLA_COMMIT --> REV_FILE
    XLA_SHA256 --> REV_FILE
    REV_FILE --> WS_FUNC
    
    WS_FUNC --> ARCHIVE_URL
    ARCHIVE_URL --> XLA_REPO
    
    XLA_REPO --> XLA_WS0
    XLA_REPO --> XLA_WS1
    XLA_REPO --> XLA_WS2
    XLA_REPO --> XLA_WS3
    XLA_REPO --> XLA_WS4
    
    XLA_WS0 --> JAXLIB_DEPS
    XLA_WS0 --> COMPILE_TARGETS
    
    style REV_FILE fill:#f9f9f9
    style XLA_REPO fill:#f9f9f9
```

**Diagram: XLA Dependency Integration**

XLA is pinned via commit hash and checksum [third_party/xla/revision.bzl:24-25](), downloaded via `tf_http_archive` [third_party/xla/workspace.bzl:20-25](), and its workspace files are loaded sequentially [WORKSPACE:8-96]().

Sources: [third_party/xla/revision.bzl:17-26](), [third_party/xla/workspace.bzl:16-38](), [WORKSPACE:1-202]()

### GPU Plugin Dependencies

GPU plugins have complex dependency chains including CUDA redistributions:

```mermaid
graph TB
    subgraph "Plugin Package"
        PLUGIN["jax-cuda12-plugin"]
        WITH_CUDA["[with-cuda] extra"]
        LOCAL["[cuda12-local] extra"]
    end
    
    subgraph "CUDA Redistributions"
        NVIDIA_REQ["nvidia-requirements.txt<br/>version specifications"]
        NVIDIA_VERS["@nvidia_wheel_versions<br/>version repository"]
        CUDA_DEPS["cuda-cudart<br/>cuda-cublas<br/>cuda-cufft<br/>cuda-cusolver, etc"]
    end
    
    subgraph "Plugin Binaries"
        PLUGIN_SO["_cuda12_plugin.so<br/>runtime library"]
        PJRT_SO["_pjrt_cuda.so<br/>PJRT plugin"]
    end
    
    subgraph "Dependency Resolution"
        SETUP_UTIL["setup_py_nvidia_dependencies_util<br/>from XLA"]
        GET_DEPS["get_nvidia_dependencies()<br/>runtime resolution"]
    end
    
    PLUGIN --> WITH_CUDA
    PLUGIN --> LOCAL
    
    WITH_CUDA --> CUDA_DEPS
    
    NVIDIA_REQ --> NVIDIA_VERS
    NVIDIA_VERS --> SETUP_UTIL
    SETUP_UTIL --> GET_DEPS
    GET_DEPS --> CUDA_DEPS
    
    PLUGIN_SO --> PLUGIN
    PJRT_SO --> PLUGIN
    
    style PLUGIN fill:#f9f9f9
    style SETUP_UTIL fill:#f9f9f9
```

**Diagram: GPU Plugin Dependency System**

GPU plugins use `nvidia-requirements.txt` to specify CUDA redistribution versions, which are resolved via `setup_py_nvidia_dependencies_util` [jaxlib/tools/build_utils.py:29]() and included in the `[with-cuda]` extra.

Sources: [jaxlib/tools/build_gpu_plugin_wheel.py:20-80](), [WORKSPACE:127-134]()

### External Test Dependencies

For ROCm testing, external dependencies are managed via repository rules:

```python
# From workspace.bzl
external_deps_repository(name = "rocm_external_test_deps")
```

This generates a `.bzl` file with `EXTERNAL_DEPS` list [third_party/external_deps/workspace.bzl:29-62](), used in test targets [tests/pallas/BUILD:25]().

Sources: [third_party/external_deps/workspace.bzl:29-62](), [WORKSPACE:105](), [tests/pallas/BUILD:25]()

---

## Summary

JAX's system infrastructure integrates multiple components:

1. **Bazel Build System**: Modular build using `MODULE.bazel` with XLA pinned to specific commits via `third_party/xla/revision.bzl`

2. **Configuration Management**: Thread-safe `State[T]` objects with global/local values, hooks, and absl flags integration via `jax.config`

3. **Version Management**: Dynamic version string generation adapting to development/nightly/release contexts, with jaxlib compatibility constraints

4. **Package Distribution**: Multiple wheel types (jax, jaxlib, GPU plugins) with platform-specific builds and optional CUDA redistributions

5. **Testing Framework**: Multi-backend test infrastructure using `jax_multiplatform_test` macro with automatic suite generation and dependency resolution

6. **Dependency Management**: Hermetic Python dependencies via lock files, XLA version pinning, and hardware-specific plugin dependencies

The infrastructure supports reproducible builds, multi-platform testing, and flexible deployment options across different hardware backends.

---


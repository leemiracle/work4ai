<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/rocBLAS · page 9 Testing Framework · fetched 2026-11-17 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/benchmarks/client.cpp](clients/benchmarks/client.cpp)
- [clients/cmake/client-build-options.cmake](clients/cmake/client-build-options.cmake)
- [clients/common/gtest_helpers.cpp](clients/common/gtest_helpers.cpp)
- [clients/common/rocblas_arguments.cpp](clients/common/rocblas_arguments.cpp)
- [clients/common/rocblas_gentest.py](clients/common/rocblas_gentest.py)
- [clients/common/rocblas_parse_data.cpp](clients/common/rocblas_parse_data.cpp)
- [clients/gtest/blas1_gtest.yaml](clients/gtest/blas1_gtest.yaml)
- [clients/gtest/get_solutions_gtest.yaml](clients/gtest/get_solutions_gtest.yaml)
- [clients/gtest/multiheaded_gtest.cpp](clients/gtest/multiheaded_gtest.cpp)
- [clients/gtest/rocblas_gtest.yaml](clients/gtest/rocblas_gtest.yaml)
- [clients/gtest/rocblas_gtest_main.cpp](clients/gtest/rocblas_gtest_main.cpp)
- [clients/gtest/rocblas_test.cpp](clients/gtest/rocblas_test.cpp)
- [clients/include/blas_ex/testing_gemm_batched_ex_get_solutions.hpp](clients/include/blas_ex/testing_gemm_batched_ex_get_solutions.hpp)
- [clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp](clients/include/blas_ex/testing_gemm_ex_get_solutions.hpp)
- [clients/include/blas_ex/testing_gemm_strided_batched_ex_get_solutions.hpp](clients/include/blas_ex/testing_gemm_strided_batched_ex_get_solutions.hpp)
- [clients/include/cblas_interface.hpp](clients/include/cblas_interface.hpp)
- [clients/include/flops.hpp](clients/include/flops.hpp)
- [clients/include/gtest_helpers.hpp](clients/include/gtest_helpers.hpp)
- [clients/include/rocblas.hpp](clients/include/rocblas.hpp)
- [clients/include/rocblas_arguments.hpp](clients/include/rocblas_arguments.hpp)
- [clients/include/rocblas_common.yaml](clients/include/rocblas_common.yaml)
- [clients/include/rocblas_data.hpp](clients/include/rocblas_data.hpp)
- [clients/include/rocblas_template.yaml](clients/include/rocblas_template.yaml)
- [clients/include/rocblas_test.hpp](clients/include/rocblas_test.hpp)
- [clients/include/testing_ostream_threadsafety.hpp](clients/include/testing_ostream_threadsafety.hpp)
- [clients/include/type_dispatch.hpp](clients/include/type_dispatch.hpp)
- [library/src/blas_ex/rocblas_gemm_ex_kernels.cpp](library/src/blas_ex/rocblas_gemm_ex_kernels.cpp)
- [library/src/hipblaslt_host.cpp](library/src/hipblaslt_host.cpp)
- [library/src/include/definitions.hpp](library/src/include/definitions.hpp)
- [library/src/include/hipblaslt_host.hpp](library/src/include/hipblaslt_host.hpp)
- [library/src/include/rocblas_ostream.hpp](library/src/include/rocblas_ostream.hpp)
- [library/src/include/tuple_helper.hpp](library/src/include/tuple_helper.hpp)
- [library/src/rocblas_ostream.cpp](library/src/rocblas_ostream.cpp)

</details>



The rocBLAS testing framework provides comprehensive infrastructure for validating the correctness and performance of all BLAS operations across multiple data types, problem sizes, and hardware configurations. The framework consists of four major subsystems: YAML-based test configuration, Google Test integration for unit testing, CBLAS reference validation, and performance benchmarking tools.

## Overview

The testing framework is built on Google Test and uses a data-driven approach where test cases are defined declaratively in YAML files, converted to binary test data, and executed through parameterized test instantiation. This architecture enables systematic testing across the large parameter space of BLAS operations.

**High-level Testing Architecture**

```mermaid
flowchart TB
    subgraph "Test Definition Layer"
        YAML["YAML Test Files<br/>blas1_gtest.yaml<br/>blas2_gtest.yaml<br/>blas3_gtest.yaml"]
        CommonYAML["rocblas_common.yaml<br/>Data Types<br/>Argument Definitions"]
        GenTest["rocblas_gentest.py<br/>Python Generator"]
    end
    
    subgraph "Test Data Layer"
        BinaryData["Binary Test Data<br/>rocblas_gtest.data"]
        Arguments["Arguments Structure<br/>C-compatible Layout"]
    end
    
    subgraph "Test Execution Layer"
        GTestMain["rocblas_gtest_main.cpp<br/>Initialization<br/>Signal Handling"]
        TestData["RocBLAS_TestData<br/>Test Stream Iterator"]
        TypeDispatch["Type Dispatch<br/>rocblas_simple_dispatch<br/>rocblas_gemm_dispatch"]
    end
    
    subgraph "Test Implementation Layer"
        TestingFunctions["testing_*.hpp<br/>testing_gemm&lt;T&gt;<br/>testing_scal&lt;T&gt;"]
        CBLASRef["CBLAS Reference<br/>cblas_interface.hpp<br/>ref_gemm, ref_scal"]
        Validation["Result Validation<br/>unit_check_general<br/>norm_check_general"]
    end
    
    subgraph "Benchmarking Layer"
        BenchClient["client.cpp<br/>rocblas-bench"]
        PerfMetrics["flops.hpp<br/>GFLOP Calculations"]
        Timing["get_time_us_sync<br/>Microsecond Timer"]
    end
    
    YAML --> GenTest
    CommonYAML --> GenTest
    GenTest --> BinaryData
    BinaryData --> Arguments
    
    Arguments --> GTestMain
    GTestMain --> TestData
    TestData --> TypeDispatch
    TypeDispatch --> TestingFunctions
    
    TestingFunctions --> CBLASRef
    TestingFunctions --> Validation
    
    Arguments --> BenchClient
    BenchClient --> PerfMetrics
    BenchClient --> Timing
```

Sources:
- [clients/gtest/rocblas_gtest_main.cpp:1-349]()
- [clients/common/rocblas_gentest.py:1-678]()
- [clients/include/rocblas_test.hpp:1-446]()
- [clients/benchmarks/client.cpp:1-1850]()

## Core Components

The testing framework is built around several key data structures and abstractions that enable systematic testing across the large parameter space of BLAS operations.

**Core Testing Components**

```mermaid
classDiagram
    class Arguments {
        +char function[64]
        +char name[64]
        +char category[64]
        +rocblas_datatype a_type
        +rocblas_datatype b_type
        +rocblas_datatype c_type
        +rocblas_datatype d_type
        +int64_t M, N, K
        +int64_t lda, ldb, ldc
        +double alpha, beta
        +char transA, transB
        +int8_t norm_check
        +int8_t unit_check
        +int8_t timing
        +validate() bool
        +init() void
    }
    
    class RocBLAS_TestData {
        +set_filename(string)
        +begin(filter) iterator
        +end() iterator
        -binary_file: ifstream
        -signature: array
    }
    
    class RocBLAS_Test~TEST~ {
        +type_filter_functor
        +PrintToStringParamName
        +function_filter(Arguments) bool
        +type_filter(Arguments) bool
    }
    
    class TypeDispatch {
        +rocblas_simple_dispatch()
        +rocblas_blas1_dispatch()
        +rocblas_blas2_dispatch()
        +rocblas_gemm_dispatch()
        +rocblas_gemm_ex_dispatch()
    }
    
    class ConfigurableEventListener {
        -eventListener: TestEventListener
        -skipped_tests: atomic_size_t
        +OnTestStart(TestInfo)
        +OnTestPartResult(TestPartResult)
        +OnTestEnd(TestInfo)
    }
    
    RocBLAS_TestData --> Arguments : streams
    RocBLAS_Test --> Arguments : receives
    RocBLAS_Test --> TypeDispatch : dispatches via
    ConfigurableEventListener --> RocBLAS_Test : monitors
```

Sources:
- [clients/include/rocblas_arguments.hpp:70-342]()
- [clients/include/rocblas_data.hpp:1-166]()
- [clients/include/rocblas_test.hpp:306-388]()
- [clients/include/type_dispatch.hpp:88-380]()
- [clients/gtest/rocblas_gtest_main.cpp:35-175]()

### Arguments Structure

The `Arguments` structure ([clients/include/rocblas_arguments.hpp:70-190]()) is a C-compatible POD structure that encapsulates all test parameters. It is layout-compatible with the binary test data format generated by `rocblas_gentest.py`, enabling efficient deserialization.

**Arguments Structure Layout**

| Field Category | Fields | Type | Description |
|---------------|--------|------|-------------|
| **Function Identity** | function | char[64] | BLAS function name (e.g., "gemm", "axpy") |
| | name | char[64] | Test case name |
| | category | char[64] | Test category (quick, pre_checkin, nightly) |
| **Data Types** | a_type, b_type, c_type, d_type | rocblas_datatype | Input/output data types |
| | compute_type | rocblas_datatype | Computation precision |
| **Scalars** | alpha, alphai | double | Complex alpha (real, imag) |
| | beta, betai | double | Complex beta (real, imag) |
| **Dimensions** | M, N, K | int64_t | Matrix dimensions |
| | lda, ldb, ldc, ldd | int64_t | Leading dimensions |
| | incx, incy | int64_t | Vector increments |
| **Batching** | batch_count | int64_t | Number of batched operations |
| | stride_a, stride_b, stride_c, stride_d | rocblas_stride | Batch strides |
| **Transpose** | transA, transB | char | Transpose operations ('N', 'T', 'C') |
| | side, uplo, diag | char | Matrix properties |
| **Validation** | unit_check | int8_t | Enable unit testing (exact comparison) |
| | norm_check | int8_t | Enable norm checking (tolerance-based) |
| | timing | int8_t | Enable performance timing |
| **Performance** | iters | int32_t | Number of hot iterations |
| | cold_iters | int32_t | Number of cold iterations |
| **Platform** | api | rocblas_client_api | API variant (C, C_64, FORTRAN, etc.) |
| | gpu_arch | char[4] | Target GPU architecture filter |

The structure includes helper methods:
- `init()`: Initialize to default values matching [clients/include/rocblas_common.yaml]()
- `validate()`: Apply scan values and validation rules
- `get_alpha<T>()`, `get_beta<T>()`: Type-safe scalar conversion

Sources:
- [clients/include/rocblas_arguments.hpp:70-342]()
- [clients/common/rocblas_arguments.cpp:52-244]()
- [clients/include/rocblas_common.yaml:1-662]()

## Test Execution Flow

Tests are executed through a parameterized Google Test framework that reads binary test data, dispatches to type-specific test implementations, and validates results.

**Test Execution Pipeline**

```mermaid
sequenceDiagram
    participant Main as rocblas_gtest_main
    participant Parser as rocblas_parse_data
    participant GTest as Google Test
    participant Listener as ConfigurableEventListener
    participant TestData as RocBLAS_TestData
    participant Dispatch as Type Dispatch
    participant TestFunc as testing_gemm&lt;T&gt;
    participant Validation as unit_check/norm_check

    Main->>Main: rocblas_client_init()
    Main->>Main: rocblas_set_test_device()
    Main->>Parser: rocblas_parse_data(argv, "rocblas_gtest.data")
    Parser->>TestData: set_filename()
    Parser-->>Main: Data loaded
    
    Main->>GTest: InitGoogleTest(&argc, argv)
    Main->>Listener: Set ConfigurableEventListener
    Main->>GTest: RUN_ALL_TESTS()
    
    loop For each test case
        GTest->>TestData: begin(filter_function)
        TestData-->>GTest: Arguments iterator
        GTest->>Listener: OnTestStart(test_info)
        GTest->>Dispatch: rocblas_simple_dispatch(arg)
        Dispatch->>TestFunc: operator()(arg)
        TestFunc->>TestFunc: Allocate memory
        TestFunc->>TestFunc: Initialize data
        TestFunc->>TestFunc: Call rocBLAS API
        TestFunc->>Validation: Compare results
        Validation-->>TestFunc: Pass/Fail
        TestFunc-->>Dispatch: Test result
        Dispatch-->>GTest: Test status
        GTest->>Listener: OnTestEnd(test_info)
    end
    
    GTest-->>Main: All tests complete
    Main->>Main: print_rocblas_version_string()
    Main->>Main: rocblas_client_shutdown()
```

Sources:
- [clients/gtest/rocblas_gtest_main.cpp:294-349]()
- [clients/common/rocblas_parse_data.cpp:35-130]()
- [clients/include/rocblas_data.hpp:1-166]()
- [clients/include/type_dispatch.hpp:88-380]()

### Test Initialization

The `rocblas_gtest_main.cpp` entry point ([clients/gtest/rocblas_gtest_main.cpp:294-349]()) performs several initialization steps:

1. **Client Initialization**: `rocblas_client_init()` sets up the testing environment
2. **Command-line Parsing**: Captures arguments and applies default filters (e.g., auto-excludes stress tests)
3. **Signal Handling**: Installs signal handlers via `rocblas_test_sigaction()` unless disabled
4. **Device Setup**: `rocblas_set_test_device()` queries and selects GPU device
5. **Test Data Loading**: `rocblas_parse_data()` loads binary test data from `rocblas_gtest.data`
6. **Google Test Setup**: `InitGoogleTest()` initializes the test framework
7. **Event Listener**: Installs `ConfigurableEventListener` for customized test output

**Default Test Filtering**

The framework automatically filters out stress tests unless explicitly requested:

```cpp
// From rocblas_gtest_main.cpp:251-268
if(filter_str.empty() || only_less_known_bugs) {
    if(!filter_removal_pos)
        filter_str += "-";
    filter_str += ":*stress*";
    rocblas_client_set_gtest_filter(filter_str.c_str());
}
```

This prevents long-running stress tests from executing by default during development.

Sources:
- [clients/gtest/rocblas_gtest_main.cpp:294-349]()
- [clients/gtest/rocblas_gtest_main.cpp:225-271]()
- [clients/gtest/rocblas_test.cpp:125-151]()

### Type Dispatching System

The type dispatch system ([clients/include/type_dispatch.hpp:1-480]()) maps runtime `rocblas_datatype` values to compile-time template instantiations. This enables testing all type combinations without code duplication.

**Type Dispatch Architecture**

```mermaid
flowchart TB
    subgraph "Runtime Arguments"
        Args["Arguments struct"]
        atype["a_type: rocblas_datatype"]
        btype["b_type: rocblas_datatype"]
        ctype["c_type: rocblas_datatype"]
    end
    
    subgraph "Dispatch Functions"
        SimpleDispatch["rocblas_simple_dispatch&lt;TEST&gt;<br/>Single type param"]
        Blas1Dispatch["rocblas_blas1_dispatch&lt;TEST&gt;<br/>Two type params (Tx, Ta)"]
        GemmDispatch["rocblas_gemm_dispatch&lt;TEST&gt;<br/>Three type params (Ti, To, Tc)"]
        GemmExDispatch["rocblas_gemm_ex_dispatch&lt;TEST&gt;<br/>Five type params"]
    end
    
    subgraph "Template Instantiation"
        TestFloat["TEST&lt;float&gt;"]
        TestDouble["TEST&lt;double&gt;"]
        TestHalf["TEST&lt;rocblas_half&gt;"]
        TestComplex["TEST&lt;rocblas_float_complex&gt;"]
        TestMixed["TEST&lt;Ti=int8_t, To=int32_t, Tc=int32_t&gt;"]
    end
    
    Args --> SimpleDispatch
    Args --> Blas1Dispatch
    Args --> GemmDispatch
    Args --> GemmExDispatch
    
    SimpleDispatch --> TestFloat
    SimpleDispatch --> TestDouble
    SimpleDispatch --> TestHalf
    
    Blas1Dispatch --> TestMixed
    
    GemmDispatch --> TestComplex
    
    GemmExDispatch --> TestMixed
```

**Dispatch Function Categories**

| Function | Type Parameters | Use Case |
|----------|----------------|----------|
| `rocblas_simple_dispatch` | T | Single data type (e.g., GEMV, TRSV) |
| `rocblas_blas1_dispatch` | Tx, Ta | BLAS-1 with potential type mixing (e.g., SCAL) |
| `rocblas_blas1_ex_dispatch` | Ta, Tx, Ty, Tex | Extended BLAS-1 (e.g., AXPY_EX with mixed precision) |
| `rocblas_blas2_dispatch` | T, U | BLAS-2 operations |
| `rocblas_gemm_dispatch` | Ti, To, Tc | GEMM with input, output, compute types |
| `rocblas_gemm_ex_dispatch` | Ti, To, Tc, TScal | GEMM_EX with scalar type override |

**Type Filtering**

Each test template can inherit from `rocblas_test_valid` or `rocblas_test_invalid` to indicate whether a type combination is supported:

```cpp
// From type_dispatch.hpp example
template <typename T>
struct testing_gemm : rocblas_test_valid {
    void operator()(const Arguments& arg) {
        // Test implementation for valid type T
    }
};

template <>
struct testing_gemm<void> : rocblas_test_invalid {
    // Invalid type combination - TEST<void> called for unrecognized types
};
```

Sources:
- [clients/include/type_dispatch.hpp:88-380]()
- [clients/include/rocblas_test.hpp:398-445]()
- [clients/benchmarks/client.cpp:136-186]()

### Multi-threading and Multi-GPU Support

The framework supports concurrent execution across multiple threads, streams, and GPUs to validate thread safety and multi-device correctness.

**Multi-threading Infrastructure**

```mermaid
flowchart TB
    subgraph "Thread Management"
        ThreadPool["thread_pool<br/>Worker thread queue"]
        OMPManager["client_omp_manager<br/>OpenMP control"]
    end
    
    subgraph "Stream Management"
        StreamPool["stream_pool<br/>Per-device stream vectors"]
        Device0["Device 0<br/>streams[0]"]
        Device1["Device 1<br/>streams[1]"]
        DeviceN["Device N<br/>streams[N]"]
    end
    
    subgraph "Test Execution"
        LaunchOnThreads["LAUNCH_TEST_ON_THREADS<br/>Thread pool dispatch"]
        LaunchOnStreams["LAUNCH_TEST_ON_STREAMS<br/>Stream pool dispatch"]
        TestImpl["Test Implementation<br/>Per-thread/stream instance"]
    end
    
    ThreadPool --> LaunchOnThreads
    OMPManager --> LaunchOnThreads
    LaunchOnThreads --> TestImpl
    
    StreamPool --> Device0
    StreamPool --> Device1
    StreamPool --> DeviceN
    
    Device0 --> LaunchOnStreams
    Device1 --> LaunchOnStreams
    DeviceN --> LaunchOnStreams
    
    LaunchOnStreams --> TestImpl
```

**Multi-GPU Test Invocation**

Tests can specify thread, stream, and device counts via the `Arguments` structure:

```cpp
// From rocblas_test.hpp:223-260
#define RUN_TEST_ON_THREADS_STREAMS(test)
    const auto& arg = GetParam();
    size_t threads = arg.threads;
    size_t streams = arg.streams;
    size_t devices = arg.devices;
    
    // Validate device availability
    CHECK_HIP_ERROR(hipGetDeviceCount(&availDevices));
    if(devices > availDevices) {
        GTEST_SKIP() << TOO_FEW_DEVICES_PRESENT_STRING;
    }
    
    g_stream_pool.reset(devices, streams);
    if(threads) {
        client_omp_manager manager(threads);
        LAUNCH_TEST_ON_THREADS(test, threads, streams, devices);
    } else {
        LAUNCH_TEST_ON_STREAMS(test, streams, devices);
    }
```

Sources:
- [clients/include/rocblas_test.hpp:223-298]()
- [clients/gtest/rocblas_test.cpp:40-151]()
- [clients/gtest/multiheaded_gtest.cpp:1-315]()

### Test Output and Event Handling

The `ConfigurableEventListener` ([clients/gtest/rocblas_gtest_main.cpp:35-175]()) customizes Google Test output to reduce verbosity while preserving essential diagnostic information.

**Event Listener Configuration**

| Environment Variable | Effect |
|---------------------|--------|
| `GTEST_LISTENER=PASS_LINE_IN_LOG` | Show individual test pass lines |
| `GTEST_LISTENER=NO_PASS_LINE_IN_LOG` | Hide pass lines (default) |

**Skipped Test Handling**

The listener tracks and categorizes skipped tests:

| Skip Reason | Message Constant | Display Behavior |
|------------|-----------------|------------------|
| Limited RAM | `LIMITED_RAM_STRING` | Show inline if `showInlineSkips=true` |
| Limited VRAM | `LIMITED_VRAM_STRING` | Show inline if `showInlineSkips=true` |
| HMM unsupported | `HMM_NOT_SUPPORTED_STRING` | Show inline if `showInlineSkips=true` |
| Too few GPUs | `TOO_FEW_DEVICES_PRESENT_STRING` | Show in summary only (default) |

At test completion, the listener displays a summary:
```
[ SKIPPED  ] N tests.
[ PASSED   ] M tests.
[ FAILED   ] K tests.
```

Sources:
- [clients/gtest/rocblas_gtest_main.cpp:35-175]()
- [clients/gtest/rocblas_gtest_main.cpp:177-215]()

### Command-line Interface

The test executables (`rocblas-test`, `rocblas-bench`) accept various command-line options for controlling test execution and filtering.

**Google Test Options**

| Option | Description |
|--------|-------------|
| `--gtest_filter=<pattern>` | Run only tests matching pattern (supports wildcards) |
| `--gtest_list_tests` | List all available tests without running |
| `--gtest_repeat=<n>` | Repeat tests N times |
| `--gtest_output=<format>` | Output format (xml, json) |

**rocBLAS-specific Options**

| Option | Description |
|--------|-------------|
| `--yaml <path>` | Load YAML test file directly (bypasses binary data) |
| `--data <path>` | Specify binary test data file path |
| `-I <path>` | Add include path for YAML processing |

**Environment Variables**

| Variable | Effect |
|----------|--------|
| `GTEST_LISTENER` | Control test output verbosity |
| `ROCBLAS_TEST_NO_SIGACTION` | Disable signal handlers |
| `ROCBLAS_VERBOSE_HIPBLASLT_ERROR` | Show hipBLASLt errors |

**Example Usage**

```bash
# Run only GEMM tests on single precision
./rocblas-test --gtest_filter="*gemm*single_precision*"

# Run pre_checkin tests excluding known bugs
./rocblas-test --gtest_filter="pre_checkin*:-*known_bug*"

# Benchmark GEMM with custom parameters
./rocblas-bench -f gemm -m 1024 -n 1024 -k 1024 --precision f32_r
```

Sources:
- [clients/gtest/rocblas_gtest_main.cpp:225-277]()
- [clients/gtest/rocblas_gtest_main.cpp:303-312]()
- [clients/common/rocblas_parse_data.cpp:67-130]()

## Test Categories and Filtering

Tests are organized into categories that correspond to different testing tiers in the CI/CD pipeline.

**Test Categories**

| Category | Purpose | Typical Size | Run Frequency |
|----------|---------|--------------|---------------|
| `quick` | Smoke tests, basic functionality | Small problems | Every build |
| `pre_checkin` | Comprehensive correctness | Medium problems | Before merge |
| `nightly` | Extended parameter coverage | Large problems | Nightly |
| `stress` | Memory/edge cases | Extreme sizes | Weekly |
| `multi_gpu` | Multi-device validation | Varies | CI matrix |
| `HMM` | Heterogeneous memory tests | Varies | CI matrix |
| `known_bug` | Documented failures | Varies | Tracked separately |

**Category Filtering**

Test names are prefixed with their category, enabling pattern-based filtering:

```cpp
// From rocblas_test.cpp match_test_category
bool match_test_category(const Arguments& arg, const char* category) {
    if(!rocblas_client_global_filters(arg))
        return false;
    
    // Match category prefix
    return !strcmp(arg.category, category) 
           || (arg.category[0] == '\0' && category[0] == '_');
}
```

**Platform-specific Filtering**

Tests can specify platform restrictions via `os_flags` and `gpu_arch`:

```cpp
// From rocblas_arguments.hpp
rocblas_client_os os_flags;  // LINUX=1, WINDOWS=2, ALL=3
char gpu_arch[4];             // "942", "90a", etc. ('?' is wildcard)
```

The `gpu_arch_match()` function validates whether a test should run on the current GPU architecture.

Sources:
- [clients/gtest/rocblas_test.cpp:198-212]()
- [clients/common/rocblas_arguments.cpp:33-50]()
- [clients/include/rocblas_arguments.hpp:140-144]()

## Specialized Testing Components

### Performance Testing

The framework includes specialized components for performance testing:

- Timer functions for accurate measurement
- Support for iteration to reduce noise
- Cold runs vs. hot runs

```mermaid
flowchart TD
    subgraph "Performance Testing"
        coldIters["Cold Iterations"]
        hotIters["Hot Iterations"]
        timer["get_time_us_sync()"]
        results["Performance Results"]
    end
    
    coldIters --> hotIters
    hotIters --> timer
    timer --> results
```

Sources:
- [clients/common/client_utility.cpp:248-283]()
- [clients/include/rocblas_arguments.hpp:120-121]()

### Thread Safety Testing

The framework includes specialized tests for thread safety, particularly for output streams:

- Multi-threaded testing with concurrent output
- Signature verification to detect garbled output

Sources:
- [clients/include/testing_ostream_threadsafety.hpp]()

## Integration with CI/CD

The testing framework is integrated with a CI/CD pipeline for automated testing on different hardware configurations.

Sources:
- [clients/gtest/rocblas_gtest_main.cpp:293-349]()

In summary, the rocBLAS Testing Framework provides a robust, flexible, and comprehensive system for ensuring the correctness and performance of the rocBLAS library across various operations, data types, and hardware configurations.

---


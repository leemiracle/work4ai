<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/vsag · page 5 Development Guide · fetched 2026-11-22 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/fresh_ci_cache.commit](.circleci/fresh_ci_cache.commit)
- [.github/workflows/asan_build_and_test.yml](.github/workflows/asan_build_and_test.yml)
- [.github/workflows/asan_with_simd_option.yml](.github/workflows/asan_with_simd_option.yml)
- [.github/workflows/check_compatibility.yml](.github/workflows/check_compatibility.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/daily_test.yml](.github/workflows/daily_test.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/tsan_build_and_test.yml](.github/workflows/tsan_build_and_test.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [include/vsag/vsag.h](include/vsag/vsag.h)
- [tests/fixtures/fixtures.cpp](tests/fixtures/fixtures.cpp)
- [tests/fixtures/fixtures.h](tests/fixtures/fixtures.h)
- [tests/fixtures/test_dataset.cpp](tests/fixtures/test_dataset.cpp)
- [tests/fixtures/test_dataset.h](tests/fixtures/test_dataset.h)
- [tests/fixtures/test_dataset_pool.cpp](tests/fixtures/test_dataset_pool.cpp)
- [tests/fixtures/test_dataset_pool.h](tests/fixtures/test_dataset_pool.h)

</details>



This guide provides comprehensive information for developers contributing to the vsag project. It covers the build system architecture, testing framework, and continuous integration/deployment pipeline. For information about using vsag as a library, see [Getting Started](#1.1). For API documentation, see [API Reference](#6).

## Build System Architecture

The vsag build system uses a two-tier approach: a developer-friendly Makefile provides convenient targets, while CMake handles the actual build configuration and dependency management.

### Build System Overview

```mermaid
graph TB
    Dev["Developer"]
    Makefile["Makefile<br/>User Interface"]
    CMake["CMakeLists.txt<br/>Build Configuration"]
    
    subgraph "Build Types"
        Debug["Debug Build<br/>-O0 -g"]
        Release["Release Build<br/>-Ofast"]
        Sanitize["Sanitize Build<br/>-O2 + ASan/TSan"]
    end
    
    subgraph "Output Artifacts"
        LibStatic["libvsag_static.a"]
        LibShared["libvsag.so"]
        Tests["Test Executables<br/>unittests, functests"]
        Tools["Tools<br/>Optional"]
        PyBinds["_pyvsag.so<br/>Python Bindings"]
    end
    
    subgraph "Configuration Options"
        ASan["ENABLE_ASAN"]
        TSan["ENABLE_TSAN"]
        Coverage["ENABLE_COVERAGE"]
        CCache["ENABLE_CCACHE"]
        MKL["ENABLE_INTEL_MKL"]
        ABI["ENABLE_CXX11_ABI"]
    end
    
    Dev --> Makefile
    Makefile --> CMake
    CMake --> Debug
    CMake --> Release
    CMake --> Sanitize
    
    Debug --> LibStatic
    Debug --> LibShared
    Debug --> Tests
    Release --> LibStatic
    Release --> LibShared
    Release --> Tools
    Release --> PyBinds
    
    CMake -.configures.-> ASan
    CMake -.configures.-> TSan
    CMake -.configures.-> Coverage
    CMake -.configures.-> CCache
    CMake -.configures.-> MKL
    CMake -.configures.-> ABI
```

Sources: [Makefile:1-171](), [CMakeLists.txt:1-383]()

### Makefile Targets

The Makefile provides the primary developer interface with categorized targets for different workflows.

| Category | Target | Description |
|----------|--------|-------------|
| **Development** | `debug` | Build with debug symbols, no optimization |
| | `test` | Build and run all unit tests |
| | `asan` | Build with AddressSanitizer |
| | `test_asan` | Run tests with AddressSanitizer |
| | `tsan` | Build with ThreadSanitizer |
| | `test_tsan` | Run tests with ThreadSanitizer |
| | `clean` | Remove build directory |
| **Integration** | `fmt` | Format code with clang-format |
| | `cov` | Build with code coverage enabled |
| | `lint` | Run clang-tidy checks |
| | `fix-lint` | Auto-fix lint issues (use with caution) |
| | `test_parallel` | Run tests in parallel (for CI) |
| **Distribution** | `release` | Build optimized release version |
| | `dist-pre-cxx11-abi` | Build with pre-C++11 ABI |
| | `dist-cxx11-abi` | Build with C++11 ABI |
| | `dist-libcxx` | Build with libc++ |
| | `pyvsag` | Build Python wheel for specific version |
| | `pyvsag-all` | Build wheels for all Python versions |
| | `install` | Install release build to system |

Sources: [Makefile:35-171]()

### Environment Variables

The Makefile respects several environment variables for customization:

```
CMAKE_GENERATOR ?= "Unix Makefiles"    # or "Ninja" for faster builds
CMAKE_INSTALL_PREFIX ?= "/usr/local/"  # Installation directory
COMPILE_JOBS ?= 6                      # Parallel compilation jobs
DEBUG_BUILD_DIR ?= "./build/"          # Debug build output
RELEASE_BUILD_DIR ?= "./build-release/" # Release build output
VSAG_ENABLE_TESTS ?= ON                # Build tests
VSAG_ENABLE_PYBINDS ?= ON              # Build Python bindings
VSAG_ENABLE_TOOLS ?= ON                # Build tools
VSAG_ENABLE_EXAMPLES ?= ON             # Build examples
VSAG_ENABLE_INTEL_MKL ?= ON            # Use Intel MKL
VSAG_ENABLE_LIBAIO ?= ON               # Use libaio
```

Sources: [Makefile:2-13]()

### CMake Configuration Options

CMake provides fine-grained control over the build process through numerous options:

**Memory Safety Options:**
- `ENABLE_ASAN` - AddressSanitizer for memory error detection
- `ENABLE_TSAN` - ThreadSanitizer for race condition detection
- `ENABLE_COVERAGE` - Code coverage instrumentation

**Performance Options:**
- `ENABLE_THIN_LTO` - Thin Link Time Optimization
- `ENABLE_FRAME_POINTER` - Keep frame pointers for debugging
- `ENABLE_CCACHE` - Use ccache for faster rebuilds

**ABI/Library Options:**
- `ENABLE_CXX11_ABI` - Use C++11 ABI (default ON)
- `ENABLE_LIBCXX` - Use libc++ instead of libstdc++ (Clang only)
- `ENABLE_INTEL_MKL` - Use Intel MKL for BLAS operations

**SIMD Control Options:**
- `DISABLE_SSE_FORCE` - Disable SSE and higher
- `DISABLE_AVX_FORCE` - Disable AVX and higher
- `DISABLE_AVX2_FORCE` - Disable AVX2 and higher
- `DISABLE_AVX512_FORCE` - Disable AVX512
- `DISABLE_NEON_FORCE` - Disable ARM NEON
- `DISABLE_SVE_FORCE` - Disable ARM SVE

Sources: [CMakeLists.txt:52-76]()

## Building the Project

### Basic Build Commands

```bash
# Clone the repository
git clone https://github.com/antgroup/vsag.git
cd vsag

# Debug build (for development)
make debug

# Run tests
make test

# Release build (optimized)
make release

# Build with specific options
export CMAKE_GENERATOR="Ninja"
export COMPILE_JOBS=8
make debug
```

### Build Types Explained

The project supports three primary build types, each configured in [CMakeLists.txt:262-270]():

**Debug Build:**
- Flags: `-g -O0`
- Use: Development and debugging
- All assertions enabled
- No optimization for accurate debugging

**Release Build:**
- Flags: `-g -Ofast`
- Use: Production deployment
- Maximum optimization
- Debug symbols retained for profiling

**Sanitize Build:**
- Flags: `-g -O2`
- Use: Testing with sanitizers
- Moderate optimization to catch bugs
- Compatible with ASan/TSan

### Using ccache

ccache dramatically speeds up rebuilds by caching compilation results:

```bash
# Enable ccache
export ENABLE_CCACHE=ON
make debug

# ccache is automatically detected and enabled if installed
```

The build system automatically uses ccache when available and `ENABLE_CCACHE=ON` is set, as configured in [CMakeLists.txt:157-162]().

### Distribution Builds

The project provides three distribution variants for different deployment scenarios:

```bash
# Pre-C++11 ABI (compatible with older systems)
make dist-pre-cxx11-abi

# C++11 ABI (modern systems)
make dist-cxx11-abi

# libc++ build (Clang with libc++)
make dist-libcxx
```

Each distribution build:
1. Disables Intel MKL for portability
2. Runs the full test suite
3. Validates the build with `run-dist-tests`

Sources: [Makefile:133-151](), [CMakeLists.txt:77-134]()

## Testing Framework

The testing framework provides comprehensive utilities for generating test data, computing ground truth, and validating index behavior.

### Test Structure

```mermaid
graph TB
    subgraph "Test Executables"
        Unittests["unittests<br/>Unit Tests"]
        Functests["functests<br/>Functional Tests"]
        MockTests["tests_mockimpl<br/>Mock Implementation Tests"]
    end
    
    subgraph "Test Fixtures"
        Fixtures["fixtures.cpp<br/>Vector Generation"]
        TestDataset["TestDataset<br/>Complete Test Scenario"]
        TestPool["TestDatasetPool<br/>Dataset Caching"]
    end
    
    subgraph "Test Utilities"
        GenVec["GenerateVectors<br/>Float/Int8/Sparse"]
        BruteForce["brute_force<br/>Ground Truth"]
        GenAttr["generate_attributes<br/>Attribute Sets"]
        TempDir["TempDir<br/>Temporary Files"]
    end
    
    Unittests --> Fixtures
    Functests --> TestDataset
    MockTests --> Fixtures
    
    TestDataset --> Fixtures
    TestPool --> TestDataset
    
    Fixtures --> GenVec
    Fixtures --> BruteForce
    Fixtures --> GenAttr
    Fixtures --> TempDir
```

Sources: [tests/fixtures/fixtures.h:1-355](), [tests/fixtures/test_dataset.h:1-71]()

### Test Fixtures

The `fixtures` namespace provides fundamental test data generation utilities:

**Vector Generation:**
- `GenerateVectors<T>()` - Generate random vectors (float, int8, etc.)
- `GenerateSparseVectors()` - Generate sparse vectors with random dimensions
- `GenerateBinaryVectorsAndCodes()` - Generate binary vectors and codes
- `generate_vectors()` - Convenience wrapper for float vectors
- `generate_int8_codes()` - Generate int8 quantized vectors

**Ground Truth Computation:**
- `brute_force()` - Compute exact k-NN ground truth
- Supports L2, inner product, and cosine metrics
- Handles both dense and sparse vectors

**Test Data Helpers:**
- `generate_ids_and_vectors()` - Generate ID/vector pairs
- `generate_extra_infos()` - Generate extra info metadata
- `generate_attributes()` - Generate attribute sets for filtering
- `TempDir` - RAII temporary directory management

Sources: [tests/fixtures/fixtures.cpp:27-632](), [tests/fixtures/fixtures.h:31-355]()

### TestDataset Class

`TestDataset` encapsulates a complete test scenario with queries, ground truth, and filtering:

```mermaid
graph LR
    subgraph "TestDataset Components"
        Base["base_<br/>Base Vectors"]
        Query["query_<br/>Query Vectors"]
        GT["ground_truth_<br/>Top-k Results"]
        FilterGT["filter_ground_truth_<br/>Filtered Results"]
        RangeGT["range_ground_truth_<br/>Range Search Results"]
    end
    
    subgraph "Creation Methods"
        Create["CreateTestDataset<br/>Standard Dataset"]
        CreateNan["CreateNanDataset<br/>NaN Test Cases"]
    end
    
    Create --> Base
    Create --> Query
    Create --> GT
    Create --> FilterGT
    Create --> RangeGT
    
    CreateNan --> Base
    CreateNan --> Query
```

**Key Features:**
- Pre-computed ground truth for multiple query types
- Support for path-based filtering (Pyramid index)
- Configurable filter ratios and extra info
- Range search test data with computed radius

**Creation Parameters:**
- `dim` - Vector dimensionality
- `count` - Number of base vectors (queries are fixed at 100)
- `metric_str` - Distance metric ("l2", "ip", "cosine")
- `with_path` - Enable path-based filtering
- `valid_ratio` - Fraction of vectors passing filter (default 0.8)
- `vector_type` - "dense" or "sparse"
- `extra_info_size` - Size of extra info metadata

Sources: [tests/fixtures/test_dataset.cpp:321-407](), [tests/fixtures/test_dataset.h:24-71]()

### TestDatasetPool

`TestDatasetPool` caches `TestDataset` instances to avoid regenerating expensive test data:

```cpp
// Usage example
fixtures::TestDatasetPool pool;

// First call creates and caches the dataset
auto dataset1 = pool.GetDatasetAndCreate(128, 1000, "l2");

// Second call with same parameters returns cached instance
auto dataset2 = pool.GetDatasetAndCreate(128, 1000, "l2");
// dataset1 == dataset2 (same shared_ptr)

// Different parameters create new dataset
auto dataset3 = pool.GetDatasetAndCreate(256, 1000, "ip");
```

**Methods:**
- `GetDatasetAndCreate()` - Get or create standard dataset
- `GetDuplicateDataset()` - Get dataset with duplicate vectors
- `GetNanDataset()` - Get dataset with NaN values
- `GetSparseDatasetAndCreate()` - Get sparse vector dataset

Sources: [tests/fixtures/test_dataset_pool.cpp:1-82](), [tests/fixtures/test_dataset_pool.h:23-67]()

### Running Tests

**Basic Test Execution:**
```bash
# Run all tests
make test

# Run with AddressSanitizer
make test_asan

# Run with ThreadSanitizer
make test_tsan

# Run specific test case
export CASE="[test_name]"
make test

# Run tests in parallel (CI mode)
make test_parallel
```

**Test Filtering:**
The test executables use Catch2, supporting tag-based filtering:
- `[daily]` - Expensive tests run only in daily CI
- `[concurrent]` - Concurrency tests for ThreadSanitizer
- `[pr]` - Tests excluded from pull request checks

Sources: [Makefile:49-118](), [tests/fixtures/fixtures.cpp:1-632]()

### Test Data Generation Patterns

**Common Dimensions:**
The test suite uses carefully selected dimensions to exercise different SIMD code paths:

```cpp
// From fixtures.cpp:59-71
get_common_used_dims() returns:
{
    7, 8, 9,        // generic (dim < 32)
    32, 33, 48,     // SSE(32) + generic(dim < 16)
    64, 65, 70,     // AVX(64) + generic(dim < 16)
    96, 97, 109,    // AVX(64) + SSE(32) + generic(dim < 16)
    128, 129,       // AVX512(128) + generic(dim < 16)
    160, 161,       // AVX512(128) + SSE(32) + generic(dim < 16)
    192, 193,       // AVX512(128) + AVX(64) + generic(dim < 16)
    224, 225,       // AVX512(128) + AVX(64) + SSE(32) + generic(dim < 16)
    256, 512,       // common used dims
    784, 960,       // common used dims (960 is minimum for RaBitQ)
    1024, 1536      // common used dims
}
```

Sources: [tests/fixtures/fixtures.cpp:57-72]()

## Continuous Integration Pipeline

The CI/CD pipeline ensures code quality through comprehensive automated testing across multiple platforms and configurations.

### CI/CD Architecture

```mermaid
graph TB
    subgraph "Triggers"
        PR["Pull Request"]
        Push["Push to main"]
        Daily["Daily Schedule"]
        Manual["Workflow Dispatch"]
    end
    
    subgraph "GitHub Actions"
        ASan["ASan Build & Test<br/>x86 + aarch64"]
        TSan["TSan Build & Test<br/>Concurrency"]
        SIMD["SIMD Variants<br/>AVX/SSE/Generic"]
        Coverage["Code Coverage<br/>Codecov Upload"]
        Lint["Static Analysis<br/>clang-tidy"]
        DailyTests["Daily Tests<br/>Extended Suite"]
    end
    
    subgraph "CircleCI"
        PRCheck["PR Check<br/>Fast Validation"]
        MainCheck["Main Check<br/>Full Validation"]
    end
    
    subgraph "Quality Gates"
        MemSafety["Memory Safety<br/>No Leaks/Races"]
        CodeQuality["Code Quality<br/>No Lint Issues"]
        TestPass["Test Pass<br/>All Tests Green"]
        CovTarget["Coverage Target<br/>Track Coverage"]
    end
    
    PR --> ASan
    PR --> TSan
    PR --> SIMD
    PR --> Coverage
    PR --> Lint
    PR --> PRCheck
    
    Push --> ASan
    Push --> TSan
    Push --> Coverage
    Push --> Lint
    Push --> MainCheck
    
    Daily --> DailyTests
    Manual --> DailyTests
    
    ASan --> MemSafety
    TSan --> MemSafety
    Lint --> CodeQuality
    Coverage --> CovTarget
    ASan --> TestPass
    TSan --> TestPass
```

Sources: [.github/workflows/asan_build_and_test.yml:1-182](), [.circleci/config.yml:1-86]()

### GitHub Actions Workflows

The project uses multiple GitHub Actions workflows for comprehensive testing:

#### ASan Build & Test Parallel

**File:** [.github/workflows/asan_build_and_test.yml:1-182]()

Runs AddressSanitizer checks on both x86 and aarch64 architectures with parallel test execution.

**Job Structure:**
1. `build_asan_x86` - Build with ASan on x86 container
2. `build_asan_aarch64` - Build with ASan on ARM64 runner
3. `test_asan_x86` - Run tests in parallel (unittests, functests)
4. `test_asan_aarch64` - Run tests in parallel on ARM64
5. `clean_up` - Remove artifacts after completion

**Key Features:**
- Parallel test execution via matrix strategy
- Artifact upload/download for test binaries
- ccache for faster rebuilds
- Leak suppression for OpenMP (`omp.supp`)

#### TSan Build & Test

**File:** [.github/workflows/tsan_build_and_test.yml:1-68]()

Detects race conditions and thread safety issues.

**Configuration:**
- Runs only `[concurrent]` tagged tests
- Suppressions for known OpenMP and fmt false positives
- Single-threaded build, parallel test execution

#### SIMD Variants Testing

**File:** [.github/workflows/asan_with_simd_option.yml:1-123]()

Tests different SIMD instruction set builds to ensure fallback code paths work correctly.

**Matrix Strategy:**
```yaml
simd_option:
  - "avx;-DDISABLE_AVX2_FORCE=1"
  - "sse;-DDISABLE_AVX_FORCE=1"
  - "generic;-DDISABLE_SSE_FORCE=1"
```

Each variant builds and tests with progressively fewer SIMD instructions, validating the dispatch hierarchy.

#### Code Coverage

**File:** [.github/workflows/coverage.yml:1-53]()

Generates code coverage reports and uploads to Codecov.

**Process:**
1. Build with coverage flags (`--coverage`)
2. Run all tests
3. Collect coverage with `lcov`
4. Upload to Codecov with cpp flag

#### Lint Checks

**File:** [.github/workflows/lint.yml:1-33]()

Runs static analysis with clang-tidy.

**Configuration:**
- Uses clang-tidy-15
- Filters source files with regex: `^.*vsag/src.*(?<!_test)\.cpp$`
- Runs on release build for accurate analysis

Sources: [.github/workflows/asan_build_and_test.yml:1-182](), [.github/workflows/tsan_build_and_test.yml:1-68](), [.github/workflows/asan_with_simd_option.yml:1-123](), [.github/workflows/coverage.yml:1-53](), [.github/workflows/lint.yml:1-33]()

### CircleCI Configuration

**File:** [.circleci/config.yml:1-86]()

CircleCI provides fast validation for pull requests and main branch changes.

**Workflows:**
- `pull-request-workflow` - Fast checks on PR branches
- `main-branch-workflow` - Full validation on main/release branches

**Key Features:**
- Uses ubuntu-2204:2025.09.1 machine image
- Creates swap file for memory-intensive builds
- Caches build artifacts keyed by CMakeLists.txt and cache commit
- Runs parallel tests via `test_parallel` target
- Disables Intel MKL for faster CI builds

Sources: [.circleci/config.yml:1-86]()

### Caching Strategy

The CI pipeline uses sophisticated caching to minimize build times:

**Cache Key Components:**
```
build-{architecture}-{CMakeLists.txt hash}-{cache commit hash}
```

The cache commit hash (`.circleci/fresh_ci_cache.commit`) allows manual cache invalidation when dependencies change significantly.

**GitHub Actions ccache:**
- Max size: 2-5GB depending on workflow
- Saved on non-PR events (push to main)
- Restored on all events
- Uses `hendrikmuhs/ccache-action@v1.2`

**CircleCI cache:**
- Keyed separately for fork PRs vs main branch
- Stores entire `./build` directory
- Invalidated via fresh_ci_cache.commit

Sources: [.github/workflows/asan_build_and_test.yml:25-30](), [.circleci/config.yml:29-31](), [.circleci/fresh_ci_cache.commit:1-2]()

### Test Parallelization

Test execution is parallelized to reduce CI time:

**Parallel Test Script:**
[scripts/testing/test_parallel_by_name.sh]() executes tests with sharding:
- Divides test cases across multiple processes
- Aggregates results and logs
- Fails fast on first error

**Matrix Parallelization:**
GitHub Actions uses job matrices for parallel execution:
```yaml
strategy:
  matrix:
    test_type: [unittests, functests]
    # Runs 2 jobs in parallel
```

Sources: [.github/workflows/asan_build_and_test.yml:88-90]()

### Daily Testing

**File:** [.github/workflows/daily_test.yml:1-348]()

Runs extended test suite daily at 14:00 UTC (schedule: `'0 14 * * *'`).

**Additional Coverage:**
- Tests tagged `[daily]` not run in PR checks
- Full SIMD variant matrix
- Extended timeout limits
- TSan with concurrent tests
- Aarch64 architecture validation

**Test Exclusion:**
Daily tests filter out `[pr]` tagged tests to focus on expensive long-running scenarios.

Sources: [.github/workflows/daily_test.yml:1-348]()

### Debugging CI Failures

**Accessing Logs:**
1. GitHub Actions: Click on failed job → Expand failed step
2. CircleCI: Click on failed build → View log output
3. Downloaded artifacts contain detailed test logs

**Common Issues:**

| Issue | Symptom | Solution |
|-------|---------|----------|
| Memory leak | ASan detects leak | Check allocation/deallocation pairs |
| Race condition | TSan reports race | Review concurrent access patterns |
| Test timeout | Job times out | Optimize test or increase timeout |
| Cache corruption | Unexpected build failures | Update fresh_ci_cache.commit |
| Dependency failure | CMake configure fails | Update extern/ submodule |

**Reproducing Locally:**
```bash
# ASan build
make asan
./build/tests/unittests

# TSan with concurrent tests
make tsan
./build/tests/functests "[concurrent]"

# Coverage build
make cov
./scripts/coverage/collect_cpp_coverage.sh
```

Sources: [Makefile:58-77](), [.github/workflows/asan_build_and_test.yml:106-112]()

### Adding New Tests

When contributing new tests:

1. **Choose Test Type:**
   - Unit tests: Test individual components in isolation
   - Functional tests: Test end-to-end scenarios

2. **Use Fixtures:**
   ```cpp
   #include "fixtures.h"
   
   TEST_CASE("My Test") {
       auto vectors = fixtures::generate_vectors(100, 128);
       auto dataset = fixtures::TestDataset::CreateTestDataset(128, 1000);
       // Test implementation
   }
   ```

3. **Tag Appropriately:**
   ```cpp
   TEST_CASE("Expensive Test", "[daily]") {
       // Only runs in daily CI
   }
   
   TEST_CASE("Concurrent Test", "[concurrent]") {
       // Runs with TSan
   }
   ```

4. **Verify Locally:**
   ```bash
   # Run new test
   export CASE="[My Test]"
   make test
   
   # Check with sanitizers
   make test_asan
   ```

Sources: [tests/fixtures/fixtures.h:1-355]()

---


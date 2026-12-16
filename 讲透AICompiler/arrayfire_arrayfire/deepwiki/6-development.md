<!-- source: DeepWiki mcp.deepwiki.com · repo arrayfire/arrayfire · page 6 Development · fetched 2026-11-17 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ACKNOWLEDGEMENTS.md](ACKNOWLEDGEMENTS.md)
- [README.md](README.md)
- [docs/pages/README.md](docs/pages/README.md)
- [docs/pages/configuring_arrayfire_environment.md](docs/pages/configuring_arrayfire_environment.md)
- [docs/pages/debugging.md](docs/pages/debugging.md)
- [docs/pages/getting_started.md](docs/pages/getting_started.md)
- [docs/pages/gfor.md](docs/pages/gfor.md)
- [docs/pages/install.md](docs/pages/install.md)
- [docs/pages/jit.md](docs/pages/jit.md)
- [docs/pages/release_notes.md](docs/pages/release_notes.md)
- [docs/pages/timing.md](docs/pages/timing.md)
- [docs/pages/tutorials.md](docs/pages/tutorials.md)
- [docs/pages/unified_backend.md](docs/pages/unified_backend.md)
- [docs/pages/using_on_linux.md](docs/pages/using_on_linux.md)
- [docs/pages/using_on_osx.md](docs/pages/using_on_osx.md)
- [docs/pages/using_on_windows.md](docs/pages/using_on_windows.md)
- [examples/unified/basic.cpp](examples/unified/basic.cpp)
- [include/af/compatible.h](include/af/compatible.h)
- [src/api/c/gaussian_kernel.cpp](src/api/c/gaussian_kernel.cpp)
- [src/api/c/reduce.cpp](src/api/c/reduce.cpp)
- [src/api/cpp/gaussian_kernel.cpp](src/api/cpp/gaussian_kernel.cpp)
- [src/api/cpp/reduce.cpp](src/api/cpp/reduce.cpp)
- [src/backend/cpu/ireduce.cpp](src/backend/cpu/ireduce.cpp)
- [src/backend/cpu/ireduce.hpp](src/backend/cpu/ireduce.hpp)
- [src/backend/cuda/ireduce.cpp](src/backend/cuda/ireduce.cpp)
- [src/backend/cuda/ireduce.hpp](src/backend/cuda/ireduce.hpp)
- [src/backend/cuda/kernel/ireduce.cuh](src/backend/cuda/kernel/ireduce.cuh)
- [src/backend/opencl/ireduce.cpp](src/backend/opencl/ireduce.cpp)
- [src/backend/opencl/ireduce.hpp](src/backend/opencl/ireduce.hpp)
- [src/backend/opencl/kernel/iops.cl](src/backend/opencl/kernel/iops.cl)
- [src/backend/opencl/kernel/ireduce_dim.cl](src/backend/opencl/kernel/ireduce_dim.cl)
- [src/backend/opencl/kernel/ireduce_first.cl](src/backend/opencl/kernel/ireduce_first.cl)
- [test/imageio.cpp](test/imageio.cpp)
- [test/reduce.cpp](test/reduce.cpp)
- [test/testHelpers.hpp](test/testHelpers.hpp)

</details>



This page provides guidance for developers who want to work with or extend the ArrayFire library. It covers development workflows, testing, debugging, and how to add new functionality to ArrayFire.

## Development Environment Setup

Before you can contribute to ArrayFire, you'll need to set up your development environment. The following steps outline the basic setup process:

1. Clone the ArrayFire repository from GitHub:
   ```bash
   git clone https://github.com/arrayfire/arrayfire.git
   cd arrayfire
   ```

2. Install dependencies according to your operating system:
   - Linux: CMake, CUDA/OpenCL/oneAPI SDKs, and build essentials
   - Windows: Visual Studio, CMake, and CUDA/OpenCL/oneAPI SDKs
   - macOS: XCode command-line tools, CMake, and OpenCL

3. Configure the build with CMake:
   ```bash
   mkdir build
   cd build
   cmake ..
   ```

4. Build the library:
   ```bash
   cmake --build . --config Release
   ```

5. Run tests to verify your build:
   ```bash
   ctest -C Release
   ```

Sources: [README.md:134-148](), [docs/pages/using_on_linux.md:29-68]()

## Development Workflow

The ArrayFire development workflow follows a standard open-source contribution model:

```mermaid
flowchart TD
    subgraph "Development Workflow"
        A["Fork Repository"] --> B["Clone Locally"]
        B --> C["Create Branch"]
        C --> D["Make Changes"]
        D --> E["Run Tests"]
        E -->|"Failures"| D
        E -->|"Success"| F["Create Pull Request"]
        F --> G["Code Review"]
        G -->|"Changes Requested"| D
        G -->|"Approved"| H["Merge"]
    end
```

Sources: [README.md:134-154](), [test/testHelpers.hpp:241-253]()

## ArrayFire Architecture for Developers

When developing for ArrayFire, understanding its architecture is crucial. The following diagram illustrates the main components and their relationships:

```mermaid
graph TD
    subgraph "Implementation Layers"
        User["User Code"]
        CPP["C++ API Layer"]
        C["C API Layer"]
        Unified["Unified Backend"]
        BackendMgr["af::Backend Manager"]
        
        subgraph "Backends"
            CPU["CPU Backend (libafcpu)"]
            CUDA["CUDA Backend (libafcuda)"]
            OpenCL["OpenCL Backend (libafopencl)"]
            OneAPI["oneAPI Backend (libafoneapi)"]
        end
        
        subgraph "Core Components"
            Array["Array System"]
            JIT["JIT Engine"]
            Memory["Memory Manager"]
            DeviceMgr["Device Manager"]
            Testing["Testing Framework"]
            Build["Build System"]
        end
        
        User --> CPP
        User --> C
        CPP --> Unified
        C --> Unified
        Unified --> BackendMgr
        BackendMgr --> CPU
        BackendMgr --> CUDA
        BackendMgr --> OpenCL
        BackendMgr --> OneAPI
        
        CPU --> Array
        CUDA --> Array
        OpenCL --> Array
        OneAPI --> Array
        
        CPU --> JIT
        CUDA --> JIT
        OpenCL --> JIT
        OneAPI --> JIT
        
        Array --> Memory
        Array --> DeviceMgr
    end
```

### Implementation Flow for Functions

When adding new functionality to ArrayFire, code needs to be implemented at multiple layers:

```mermaid
flowchart TD
    subgraph "Function Implementation Flow"
        A["Public C++ API\nsrc/api/cpp/*.cpp"] --> B["C API\nsrc/api/c/*.cpp"]
        B --> C["Template Specialization\nsrc/api/c/*.cpp"]
        C --> D{Backend Dispatch}
        D --> E["CPU Implementation\nsrc/backend/cpu/"]
        D --> F["CUDA Implementation\nsrc/backend/cuda/"]
        D --> G["OpenCL Implementation\nsrc/backend/opencl/"]
        D --> H["oneAPI Implementation\nsrc/backend/oneapi/"]
        A --> I["Add Tests\ntest/*.cpp"]
    end
```

Sources: [src/api/c/reduce.cpp:9-228](), [src/api/cpp/reduce.cpp:1-180](), [src/backend/cpu/ireduce.cpp:1-132](), [src/backend/opencl/ireduce.cpp:1-131]()

## Testing in ArrayFire

ArrayFire uses Google Test for its testing framework. The following diagram shows the testing architecture:

```mermaid
graph TD
    subgraph "Testing System"
        Test["Test File\ntest/*.cpp"]
        TestHelpers["testHelpers.hpp"]
        Fixtures["Test Fixtures"]
        Assertions["Custom Assertions"]
        DataGen["Test Data Generation"]
        
        Test --> TestHelpers
        TestHelpers --> Fixtures
        TestHelpers --> Assertions
        TestHelpers --> DataGen
        
        subgraph "Key Testing Components"
            ArrayEq["assertArrayEq()"]
            ArrayNear["assertArrayNear()"]
            PrintContext["printContext()"]
            ReadTests["readTests()"]
        end
        
        Assertions --> ArrayEq
        Assertions --> ArrayNear
        Assertions --> PrintContext
        DataGen --> ReadTests
    end
```

### Writing Tests

When writing tests for ArrayFire, you can use the following pattern:

1. Create a test fixture for your data type
2. Use the TYPED_TEST_SUITE macro to register your types
3. Write tests using the TYPED_TEST macro
4. Use assertion macros like ASSERT_ARRAYS_EQ or ASSERT_ARRAYS_NEAR

Example test structure:
```cpp
// 1. Create test fixture
template<typename T>
class MyTest : public ::testing::Test {};

// 2. Register types
typedef ::testing::Types<float, double, int> TestTypes;
TYPED_TEST_SUITE(MyTest, TestTypes);

// 3. Write test
TYPED_TEST(MyTest, MyFunctionTest) {
    // Create test arrays
    array a = randu(5, 5, (af::dtype)dtype_traits<TypeParam>::af_type);
    array b = myFunction(a);
    
    // 4. Use assertion
    ASSERT_ARRAYS_EQ(expected, b);
}
```

Sources: [test/testHelpers.hpp:25-100](), [test/testHelpers.hpp:282-399](), [test/reduce.cpp:35-46](), [test/reduce.cpp:179-188]()

## Adding New Functions to ArrayFire

Adding a new function to ArrayFire involves implementing it at multiple layers:

1. **C++ API**: Create user-facing function in src/api/cpp/
2. **C API**: Implement C interface in src/api/c/
3. **Backend Implementation**: Implement for each backend (CPU, CUDA, OpenCL, OneAPI)
4. **Testing**: Write tests to verify functionality
5. **Documentation**: Document the function in headers and examples

### Example: Implementing a Reduction Function

To implement a new reduction function like `sumByKey`, you would need to:

1. Define the C++ API in src/api/cpp/reduce.cpp:
   ```cpp
   void sumByKey(array &keys_out, array &vals_out, const array &keys,
                const array &vals, const int dim) {
       af_array okeys, ovals;
       AF_THROW(af_sum_by_key(&okeys, &ovals, keys.get(), vals.get(),
                             getFNSD(dim, vals.dims())));
       keys_out = array(okeys);
       vals_out = array(ovals);
   }
   ```

2. Implement the C API in src/api/c/reduce.cpp with type dispatching:
   ```cpp
   template<af_op_t op, typename Ti, typename Tk, typename To>
   static inline void reduce_by_key(af_array *keys_out, af_array *vals_out,
                                   const af_array keys, const af_array vals,
                                   const int dim, bool change_nan,
                                   double nanval) {
       Array<Tk> oKeyArray = createEmptyArray<Tk>(dim4());
       Array<To> oValArray = createEmptyArray<To>(dim4());
       reduce_by_key<op, Ti, Tk, To>(oKeyArray, oValArray, getArray<Tk>(keys),
                                    getArray<Ti>(vals), dim, change_nan, nanval);
       *keys_out = getHandle(oKeyArray);
       *vals_out = getHandle(oValArray);
   }
   ```

3. Implement backend-specific versions in respective directories

4. Write tests in test/reduce.cpp

Sources: [src/api/cpp/reduce.cpp:29-45](), [src/api/c/reduce.cpp:45-59](), [test/reduce.cpp:356-392]()

## Debugging ArrayFire Code

ArrayFire provides several environment variables to aid in debugging:

| Environment Variable | Purpose |
|---------------------|---------|
| AF_PRINT_ERRORS=1 | Makes exceptions more verbose and detailed |
| AF_TRACE=all | Logs detailed information about operations |
| AF_JIT_KERNEL_TRACE=stdout | Prints generated JIT kernels to stdout |
| AF_OPENCL_SHOW_BUILD_INFO=1 | Shows OpenCL kernel compilation details |
| AF_MEM_DEBUG=1 | Disables memory caching for easier debugging |
| AF_MAX_BUFFERS | Controls memory buffer threshold for garbage collection |

### Using Tracing for Debugging

When debugging ArrayFire code, enabling tracing can provide valuable information:

```bash
AF_TRACE=mem,jit ./myprogram
```

This will show memory allocations/deallocations and JIT kernel compilation information.

Sources: [docs/pages/configuring_arrayfire_environment.md:9-267](), [docs/pages/debugging.md:1-26]()

## Testing System Details

The ArrayFire testing system uses Google Test and provides custom assertions and utilities specifically for testing array operations.

### Key Testing Utilities

- `ASSERT_ARRAYS_EQ`: Compare arrays for exact equality
- `ASSERT_ARRAYS_NEAR`: Compare arrays with tolerance
- `ASSERT_VEC_ARRAY_EQ`: Compare vectors with arrays
- `ASSERT_SUCCESS`: Check if an ArrayFire function succeeded

### Customizing Tests for Different Backends

Tests can be skipped for specific backends or when certain features are not available:

```cpp
UNSUPPORTED_BACKEND(AF_BACKEND_CUDA)  // Skip test on CUDA backend
LAPACK_ENABLED_CHECK()  // Skip if LAPACK is not available
IMAGEIO_ENABLED_CHECK()  // Skip if Image I/O is not available
```

Sources: [test/testHelpers.hpp:401-537](), [test/testHelpers.hpp:241-264]()

## Configuration for Development

ArrayFire can be configured through environment variables for a better development experience:

### Environment Variables for Backend Selection

```bash
# Select the default backend
AF_CUDA_DEFAULT_DEVICE=0  # Use first CUDA device
AF_OPENCL_DEFAULT_DEVICE=1  # Use second OpenCL device
AF_ONEAPI_DEFAULT_DEVICE=0  # Use first oneAPI device

# Restrict OpenCL device types
AF_OPENCL_DEVICE_TYPE=CPU  # Use only CPU OpenCL devices
```

### JIT Configuration for Development

```bash
# Control JIT tree height
AF_CUDA_MAX_JIT_LEN=50  # Force evaluation after 50 operations
AF_OPENCL_MAX_JIT_LEN=50  # Force evaluation after 50 operations
AF_CPU_MAX_JIT_LEN=50  # Force evaluation after 50 operations

# Trace JIT kernels
AF_JIT_KERNEL_TRACE=/tmp/kernels  # Save kernels to directory
```

Sources: [docs/pages/configuring_arrayfire_environment.md:31-99](), [docs/pages/configuring_arrayfire_environment.md:207-229](), [docs/pages/configuring_arrayfire_environment.md:243-266]()

## Using Multiple Backends in Development

When developing with multiple backends, the Unified backend allows runtime switching between backends:

```cpp
// Example of using multiple backends in development/testing code
try {
    af::setBackend(AF_BACKEND_CPU);
    // Test with CPU backend
} catch (af::exception& e) {
    fprintf(stderr, "CPU backend test failed: %s\n", e.what());
}

try {
    af::setBackend(AF_BACKEND_CUDA);
    // Test with CUDA backend
} catch (af::exception& e) {
    fprintf(stderr, "CUDA backend test failed: %s\n", e.what());
}
```

When using the Unified backend during development, it's important not to mix arrays created with different backends:

```cpp
// This will throw an exception
af::setBackend(AF_BACKEND_CUDA);
af::array A = af::randu(5, 5);

af::setBackend(AF_BACKEND_OPENCL);
af::array B = af::constant(10, 5, 5);
af::array C = af::matmul(A, B);  // Error: Backend mismatch
```

Sources: [examples/unified/basic.cpp:35-65](), [docs/pages/unified_backend.md:168-193]()

---


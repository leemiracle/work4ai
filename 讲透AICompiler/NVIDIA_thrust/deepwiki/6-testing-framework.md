<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/thrust · page 6 Testing Framework · fetched 2026-11-17 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [testing/out_of_memory_recovery.cu](testing/out_of_memory_recovery.cu)
- [testing/unittest/testframework.h](testing/unittest/testframework.h)
- [testing/zip_iterator_reduce_by_key.cu](testing/zip_iterator_reduce_by_key.cu)

</details>



## Purpose and Scope

The Thrust testing framework provides a comprehensive set of tools for validating the functionality, performance, and robustness of the Thrust library. This document explains the architecture and components of the testing system, and provides guidance on how to write new tests for Thrust. The framework is designed to test algorithms and containers across different memory spaces (host, device, and universal) and with various data types.

Sources: [testing/unittest/testframework.h:1-10]()

## Core Components

The testing framework is built around the following core components:

```mermaid
graph TD
    subgraph "Thrust Testing Framework Core"
        A["UnitTest Base Class"] --> B["Unit Test Implementation Classes"]
        C["UnitTestDriver"] --> D["Test Registration"]
        C --> E["Test Execution"]
        C --> F["Test Result Tracking"]
        
        G["Test Declaration Macros"] --> B
        G --> D
        
        H["Type Lists"] --> B
        I["Test Utilities"] --> B
        I --> E
    end
    
    B --> C
```

Sources: [testing/unittest/testframework.h:311-350]()

### UnitTest Base Class

The `UnitTest` class serves as the base class for all unit tests in Thrust. It provides the common interface and functionality that all tests must implement.

```mermaid
classDiagram
    class UnitTest {
        +std::string name
        +UnitTest()
        +UnitTest(const char* name)
        +virtual ~UnitTest()
        +virtual void run()
        +bool operator<(const UnitTest&)
    }
    
    UnitTest <|-- SimpleUnitTest
    UnitTest <|-- VariableUnitTest
    UnitTest <|-- VectorUnitTest
    
    class SimpleUnitTest {
        +SimpleUnitTest()
        +SimpleUnitTest(const char* name)
        +void run()
    }
    
    class VariableUnitTest {
        +VariableUnitTest()
        +VariableUnitTest(const char* name)
        +void run()
    }
    
    class VectorUnitTest {
        +VectorUnitTest()
        +VectorUnitTest(const char* name)
        +void run()
    }
```

Key features of the `UnitTest` class:
- A string `name` that identifies the test
- A virtual `run()` method that contains the test implementation
- Comparison operator for test ordering

Sources: [testing/unittest/testframework.h:311-323]()

### UnitTestDriver

The `UnitTestDriver` class manages the execution of unit tests. It maintains a map of registered tests and provides methods to run and list them.

```cpp
class UnitTestDriver {
  typedef std::map<std::string, UnitTest*> TestMap;
  TestMap test_map;
  // ...
public:
  void register_test(UnitTest* test);
  virtual bool run_tests(const ArgumentSet& args, const ArgumentMap& kwargs);
  void list_tests(void);
  static UnitTestDriver &s_driver();
};
```

Sources: [testing/unittest/testframework.h:327-350]()

## Test Declaration Macros

The testing framework provides a variety of macros for declaring different types of tests. These macros abstract away the boilerplate code required to create and register test classes.

### Simple Unit Tests

```mermaid
graph TD
    A["DECLARE_UNITTEST(TEST)"] --> B["Creates TEST##UnitTest class"]
    B --> C["Derives from UnitTest"]
    B --> D["Implements run() method"]
    B --> E["Creates instance that auto-registers"]
    
    F["DECLARE_UNITTEST_WITH_NAME(TEST, NAME)"] --> G["Similar to DECLARE_UNITTEST but with custom name"]
```

The `DECLARE_UNITTEST` macro creates a class that derives from `UnitTest` and implements the `run()` method to call the test function. It also creates an instance of the class, which automatically registers with the `UnitTestDriver`.

Sources: [testing/unittest/testframework.h:353-371]()

### Vector Tests

```mermaid
graph TD
    A["DECLARE_VECTOR_UNITTEST(VTEST)"] --> B["Creates three test functions"]
    B --> C["VTEST##Host for host_vector"]
    B --> D["VTEST##Device for device_vector"]
    B --> E["VTEST##Universal for universal_vector"]
    
    F["DECLARE_INTEGRAL_VECTOR_UNITTEST(VTEST)"] --> G["Similar but only for integral types"]
```

The vector test macros create three separate tests for host, device, and universal memory vectors. Each test is instantiated with various data types to ensure comprehensive coverage.

Sources: [testing/unittest/testframework.h:375-428]()

### Generic and Sized Tests

```mermaid
graph TD
    A["DECLARE_GENERIC_UNITTEST(TEST)"] --> B["Runs TEST for multiple data types"]
    
    C["DECLARE_SIZED_UNITTEST(TEST)"] --> D["Runs TEST for multiple array sizes"]
    
    E["DECLARE_VARIABLE_UNITTEST(TEST)"] --> F["Runs TEST for multiple types and sizes"]
    
    G["DECLARE_INTEGRAL_VARIABLE_UNITTEST(TEST)"] --> H["Like VARIABLE but only for integral types"]
```

These macros allow tests to be run with different data types, array sizes, or both, enabling thorough validation across various scenarios.

Sources: [testing/unittest/testframework.h:431-505]()

## Type Lists and Type Handling

The framework defines several type lists that group related data types for testing. This enables tests to be automatically run with appropriate sets of types.

| Type List | Description | Types |
|-----------|-------------|-------|
| ThirtyTwoBitTypes | 32-bit types | int, unsigned int, float |
| SixtyFourBitTypes | 64-bit types | long long, unsigned long long, double |
| IntegralTypes | All integral types | char, signed char, unsigned char, short, ... |
| FloatingPointTypes | Floating point types | float, double |
| NumericTypes | All numeric types including custom | int, float, ..., custom_numeric |

The framework also includes a custom numeric type (`custom_numeric`) for testing algorithms with non-trivial types.

Sources: [testing/unittest/testframework.h:23-277]()

## Template Test Classes

For more complex testing scenarios, the framework provides template classes that handle type iteration and test instantiation:

```mermaid
classDiagram
    class SimpleUnitTest~TestName, TypeList~ {
        +SimpleUnitTest()
        +SimpleUnitTest(const char* name)
        +void run()
    }
    
    class VariableUnitTest~TestName, TypeList~ {
        +VariableUnitTest()
        +VariableUnitTest(const char* name)
        +void run()
    }
    
    class VectorUnitTest~TestName, TypeList, Vector, Alloc~ {
        +VectorUnitTest()
        +VectorUnitTest(const char* name)
        +void run()
    }
```

- `SimpleUnitTest`: Runs a test for each type in a type list
- `VariableUnitTest`: Runs a test for each type in a type list with multiple sizes
- `VectorUnitTest`: Tests vector operations with different types and allocators

Sources: [testing/unittest/testframework.h:523-603]()

## Writing Tests

### Example: Creating a Simple Test

To create a basic unit test, use the `DECLARE_UNITTEST` macro:

```cpp
void test_my_algorithm() {
    int data[5] = {1, 2, 3, 4, 5};
    thrust::device_vector<int> d_data(data, data + 5);
    
    thrust::sort(d_data.begin(), d_data.end(), thrust::greater<int>());
    
    thrust::host_vector<int> h_result = d_data;
    ASSERT_EQUAL(h_result[0], 5);
    ASSERT_EQUAL(h_result[4], 1);
}
DECLARE_UNITTEST(test_my_algorithm);
```

This creates a test class named `test_my_algorithmUnitTest` and an instance that automatically registers with the test driver.

Sources: [testing/unittest/testframework.h:353-361]()

### Example: Testing Vector Operations

To test an algorithm across different vector types and data types:

```cpp
template <typename Vector>
void TestVectorSort() {
    Vector v(4);
    v[0] = 2;
    v[1] = 4;
    v[2] = 1;
    v[3] = 3;
    
    thrust::sort(v.begin(), v.end());
    
    ASSERT_EQUAL(v[0], 1);
    ASSERT_EQUAL(v[1], 2);
    ASSERT_EQUAL(v[2], 3);
    ASSERT_EQUAL(v[3], 4);
}
DECLARE_VECTOR_UNITTEST(TestVectorSort);
```

This creates three test functions (`TestVectorSortHost`, `TestVectorSortDevice`, and `TestVectorSortUniversal`) that test the sort algorithm on host, device, and universal vectors with various data types.

Sources: [testing/unittest/testframework.h:375-406]()

### Example: Testing with Multiple Types and Sizes

For tests that need to run with different data types and array sizes:

```cpp
template <typename T>
void TestSort(size_t n) {
    thrust::host_vector<T> h_data = unittest::random_integers<T>(n);
    thrust::device_vector<T> d_data = h_data;
    
    thrust::sort(h_data.begin(), h_data.end());
    thrust::sort(d_data.begin(), d_data.end());
    
    ASSERT_EQUAL(h_data, d_data);
}
DECLARE_VARIABLE_UNITTEST(TestSort);
```

This runs the test with multiple data types and array sizes defined by the `get_test_sizes()` function.

Sources: [testing/unittest/testframework.h:465-485]()

## Handling Special Cases

### Known Failures

The framework allows for marking tests as "known failures" in specific circumstances:

```cpp
if(condition_for_known_failure) {
    KNOWN_FAILURE;
}
```

This is useful when a test cannot pass due to hardware limitations or known bugs that are tracked elsewhere.

Sources: [testing/zip_iterator_reduce_by_key.cu:75-83]()

### Error Recovery Testing

The framework can be used to test error recovery mechanisms:

```cpp
void test_out_of_memory_recovery() {
    try {
        thrust::device_vector<non_trivial> x(1);
        // Attempt allocation that will fail
        thrust::device_vector<thrust::detail::uint32_t> y(0x00ffffffffffffff);
    }
    catch (...) { }
}
DECLARE_UNITTEST(test_out_of_memory_recovery);
```

This tests whether the library can properly handle and recover from out-of-memory errors.

Sources: [testing/out_of_memory_recovery.cu:23-33]()

## Test Execution Flow

```mermaid
sequenceDiagram
    participant Test as "Test Definition"
    participant Macro as "Test Macro"
    participant TestClass as "Test Class"
    participant Driver as "UnitTestDriver"
    participant Runner as "Test Runner"
    
    Test->>Macro: Define test function
    Macro->>TestClass: Create test class
    Macro->>TestClass: Create instance
    TestClass->>Driver: Auto-register with driver
    Runner->>Driver: Request test execution
    Driver->>TestClass: Call run() method
    TestClass->>Test: Execute test function
    Test-->>TestClass: Return test result
    TestClass-->>Driver: Report test status
    Driver-->>Runner: Return overall test results
```

This diagram illustrates the flow of test execution from definition to results reporting.

Sources: [testing/unittest/testframework.h:311-350]()

## Assertion Mechanism

While the provided files don't show the implementation of assertions, the framework includes assertion macros like `ASSERT_EQUAL` for validating test results. These macros likely throw exceptions or set error flags when assertions fail.

```mermaid
graph TD
    A["ASSERT_EQUAL(a, b)"] --> B["Compare a and b"]
    B -->|"Equal"| C["Continue test"]
    B -->|"Not equal"| D["Report failure"]
    D --> E["Include file/line info"]
    D --> F["May abort test"]
    
    G["Other assert macros"] --> H["ASSERT_LEQUAL, ASSERT_GEQUAL, etc."]
```

Sources: [testing/zip_iterator_reduce_by_key.cu:68-70]()

## Conclusion

The Thrust testing framework provides a robust and flexible system for testing the library's functionality across different memory spaces, data types, and array sizes. It offers a variety of macros and template classes to simplify test creation and execution, while supporting special cases like known failures and error recovery testing.

To write new tests for Thrust, developers should:

1. Identify the appropriate test macro for their needs
2. Implement the test function or template
3. Apply the macro to register the test
4. Run the tests using the UnitTestDriver

This framework ensures that Thrust algorithms and containers are thoroughly tested and robust across a wide range of scenarios.

---


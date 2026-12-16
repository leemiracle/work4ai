<!-- source: DeepWiki mcp.deepwiki.com · repo tensor-compiler/taco · page 8 Testing Infrastructure · fetched 2026-11-17 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/gtest/gtest-all.cc](test/gtest/gtest-all.cc)
- [test/test.cpp](test/test.cpp)
- [test/test.h](test/test.h)
- [test/test_tensors.cpp](test/test_tensors.cpp)
- [test/test_tensors.h](test/test_tensors.h)

</details>



This page documents TACO's testing infrastructure, which provides a framework for testing tensor operations, formats, and transformations. It covers the core test utilities, test tensor creation mechanisms, custom assertions, and testing patterns used throughout the codebase.

## Overview

TACO uses Google Test as its primary testing framework with additional custom utilities specifically designed for tensor algebra testing. The testing infrastructure consists of:

1. Core test utilities for assertion and directory management
2. Tensor data creation utilities for test cases
3. Custom assertions for tensor comparison
4. Predefined test tensors with various dimensions and sparsity patterns

```mermaid
graph TD
    GoogleTest["GoogleTest (gtest)"] --> TacoTest["TACO Test Infrastructure"]
    TacoTest --> TestUtils["Test Utilities (test.h/cpp)"]
    TacoTest --> TestTensors["Test Tensor Utilities (test_tensors.h/cpp)"]
    
    TestUtils --> Assertions["Custom Assertions"]
    TestUtils --> TestDirectory["Test Directory Management"]
    
    Assertions --> AssertArrayEq["ASSERT_ARRAY_EQ"]
    Assertions --> AssertVectorEq["ASSERT_VECTOR_EQ"] 
    Assertions --> AssertStorageEq["ASSERT_STORAGE_EQ"]
    Assertions --> AssertTensorEq["ASSERT_TENSOR_EQ"]
    Assertions --> AssertComponentsEquals["ASSERT_COMPONENTS_EQUALS"]
    Assertions --> AssertThrowsExceptionWithError["ASSERT_THROWS_EXCEPTION_WITH_ERROR"]
    Assertions --> AssertNotationEq["ASSERT_NOTATION_EQ"]
    
    TestTensors --> TensorDataClass["TensorData<T> Class"]
    TestTensors --> GenerateModeTypes["generateModeTypes()"]
    TestTensors --> GenerateModeOrderings["generateModeOrderings()"]
    TestTensors --> PredefinedTensors["Predefined Test Tensors"]
    TestTensors --> ReadTestTensor["readTestTensor()"]
```

Sources: [test/test.h](), [test/test_tensors.h](), [test/gtest/gtest-all.cc]()

## Core Test Utilities

### Test Directory Management

The test infrastructure includes functions to access test directories and data files:

```cpp
std::string testDirectory();      // Returns the test directory path
std::string testDataDirectory();  // Returns the test data directory path
```

These functions are used to locate test-related files, particularly when loading test data.

Sources: [test/test.h:35-37](), [test/test.cpp:41-47]()

### Custom Assertions

TACO extends Google Test with specialized assertions for tensor operations:

| Assertion | Purpose |
|-----------|---------|
| `ASSERT_ARRAY_EQ` | Compare arrays of values |
| `ASSERT_VECTOR_EQ` | Compare vectors of values |
| `ASSERT_STORAGE_EQ` | Compare tensor storage objects |
| `ASSERT_TENSOR_EQ` | Compare tensor objects |
| `ASSERT_COMPONENTS_EQUALS` | Verify tensor components (indices and values) |
| `ASSERT_THROWS_EXCEPTION_WITH_ERROR` | Test that code throws an exception with a specific error message |
| `ASSERT_NOTATION_EQ` | Compare index notation expressions for equality |

```mermaid
graph TD
    TestCode["Test Code"] -->|"uses"| TacoAssertions["TACO Custom Assertions"]
    TacoAssertions -->|"utilize"| GTestBase["Google Test Framework"]
    
    TacoAssertions --> AssertTensorEq["ASSERT_TENSOR_EQ"]
    AssertTensorEq -->|"calls"| EqualsFunction["equals(expected, actual)"]
    
    TacoAssertions --> AssertThrows["ASSERT_THROWS_EXCEPTION_WITH_ERROR"]
    AssertThrows -->|"catches"| TacoException["TacoException"]
    AssertThrows -->|"checks"| ErrorMessage["Error message content"]
```

Sources: [test/test.h:38-113](), [test/test.cpp:29-68]()

## Test Tensor Utilities

### TensorData Class

The `TensorData<T>` class is a key component for creating test tensors with predefined data:

```mermaid
classDiagram
    class TensorData {
        +vector~int~ dimensions
        +vector~pair~vector~int~,T~~ values
        +makeTensor(string name, ModeFormat modeType)
        +makeTensor(string name, Format format)
        +compare(Tensor<T> tensor)
    }
```

`TensorData<T>` stores:
- `dimensions`: The shape of the tensor
- `values`: The non-zero values and their indices

It provides methods to:
- Create a tensor with the stored data in a specified format
- Compare a tensor against the stored data

Example usage:
```cpp
// Create test data for a 3×3 matrix
TensorData<double> data = d33a_data();

// Create a tensor with this data
Tensor<double> tensor = data.makeTensor("A", Format({Dense, Dense}));
```

Sources: [test/test_tensors.h:21-86]()

### Predefined Test Tensors

The testing infrastructure includes numerous predefined test tensors of different dimensions:

| Tensor Functions | Description |
|------------------|-------------|
| `da`, `db` | 0-order tensors (scalars) |
| `d1a`, `d3a`, `d4a`, etc. | 1-order tensors (vectors) of various sizes |
| `d33a`, `d34a`, `d44a`, etc. | 2-order tensors (matrices) of various sizes |
| `d233a`, `d333a`, etc. | Higher-order tensors |

Each predefined tensor has:
1. A data function (e.g., `d33a_data()`) that returns `TensorData<double>`
2. A tensor creation function (e.g., `d33a(string, Format)`) that returns a `Tensor<double>`

Example test tensor data creation flow:

```mermaid
graph LR
    TensorDataFunctions["Data Functions (d33a_data(), etc.)"] -->|"creates"| TensorData["TensorData<double>"]
    TensorData -->|"creates via makeTensor()"| Tensor["Tensor<double>"]
    
    TensorHelperFunctions["Helper Functions (d33a(), etc.)"] -->|"calls"| TensorDataFunctions
    TensorHelperFunctions -->|"returns"| Tensor
```

Sources: [test/test_tensors.h:88-195](), [test/test_tensors.cpp:57-563]()

### Format Generation

For testing tensor formats, the testing infrastructure includes:

- `generateModeTypes()`: Generates combinations of dense and sparse mode formats
- `generateModeOrderings()`: Generates permutations of mode orders

These functions are useful for testing tensor operations across different storage formats.

Sources: [test/test_tensors.h:18-19](), [test/test_tensors.cpp:8-55]()

## Test Execution Flow

The following diagram illustrates how tests are typically executed in TACO:

```mermaid
sequenceDiagram
    participant TestCase as "Test Case"
    participant TestUtils as "Test Utilities"
    participant TensorOps as "Tensor Operations"
    participant Assertions as "Custom Assertions"

    TestCase->>TestUtils: Create test tensors (TensorData/predefined)
    TestUtils->>TestCase: Return initialized tensors
    TestCase->>TensorOps: Perform tensor operations
    TensorOps->>TestCase: Return result tensors
    TestCase->>Assertions: Verify results
    Assertions->>TestCase: Report success/failure
```

Sources: [test/test.h](), [test/test_tensors.h]()

## Writing Tests

When writing tests for TACO, the typical pattern is:

1. Create test tensors using `TensorData<T>` or predefined test tensors
2. Perform tensor operations
3. Verify results using TACO custom assertions

Example test pattern:
```cpp
TEST(TensorTest, SimpleAdd) {
  // Create test tensors
  Tensor<double> a = d33a("a", Format({Dense, Dense}));
  Tensor<double> b = d33b("b", Format({Dense, Dense}));
  
  // Define the computation
  Tensor<double> c("c", {3,3}, Format({Dense, Dense}));
  IndexVar i, j;
  c(i,j) = a(i,j) + b(i,j);
  
  // Perform the computation
  c.compile();
  c.assemble();
  c.compute();
  
  // Verify the result
  TensorData<double> expected = /* expected data */;
  ASSERT_TENSOR_EQ(expected.makeTensor("expected", c.getFormat()), c);
}
```

## Running Tests

Tests can be run using the TACO test executable, which supports Google Test filtering options:

```bash
# Run all tests
./taco-test

# Run tests matching a pattern (Google Test filter)
./taco-test --gtest_filter=*TensorTest*

# Run tests with a simple filter (custom shorthand)
./taco-test TensorTest
```

The custom shorthand filter is implemented in the main function in `test.cpp`, which translates a single argument into a `--gtest_filter=*argument*` pattern.

Sources: [test/test.cpp:9-22]()

## Reading Test Tensors from Files

The testing infrastructure also supports loading tensors from files:

```cpp
// Reads a tensor from a file in the test/data directory
TensorBase readTestTensor(std::string filename, Format format=Sparse);
```

This is useful for testing with larger tensors stored in external files.

Sources: [test/test_tensors.h:194](), [test/test_tensors.cpp:565-567]()
<!-- source: DeepWiki mcp.deepwiki.com · repo gridlab-d/gridlab-d · page 7 Testing and Validation · fetched 2026-11-22 -->

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assert/autotest/test_assert.glm](assert/autotest/test_assert.glm)
- [assert/complex_assert.cpp](assert/complex_assert.cpp)
- [assert/complex_assert.h](assert/complex_assert.h)
- [assert/double_assert.cpp](assert/double_assert.cpp)
- [assert/double_assert.h](assert/double_assert.h)
- [assert/enum_assert.cpp](assert/enum_assert.cpp)
- [assert/enum_assert.h](assert/enum_assert.h)
- [powerflow/autotest/test_capacitor_default_remote_sense_node.glm](powerflow/autotest/test_capacitor_default_remote_sense_node.glm)
- [python/gridspice/__init__.py](python/gridspice/__init__.py)
- [python/gridspice/element/__init__.py](python/gridspice/element/__init__.py)
- [python/gridspice/element/elementBase.py](python/gridspice/element/elementBase.py)
- [python/gridspice/element/powerflow/__init__.py](python/gridspice/element/powerflow/__init__.py)
- [validate.py](validate.py)
- [validate_dev.py](validate_dev.py)

</details>



This document describes the testing and validation framework in GridLAB-D, which is used to ensure model correctness and verify simulation results. The framework includes both automated testing tools and assertion mechanisms that can be embedded within simulation models.

## Overview

The GridLAB-D testing and validation framework consists of two main components:

1. **Validation Scripts** - Python scripts that automate the execution of test cases and validate their results
2. **Assertion Module** - A module that provides objects for validating simulation values during runtime

Together, these components enable both automated regression testing and in-simulation validation of model behavior.

Sources: [validate.py:1-344](), [assert/double_assert.cpp:1-335](), [assert/complex_assert.cpp:1-619]()

## Validation Framework Architecture

The validation framework is designed to automatically locate and run test files, then report on their success or failure. It works by searching for test files in designated directories and executing them with GridLAB-D.

```mermaid
flowchart TD
    subgraph "Validation System"
        VS["Validation Script"]
        AT["Autotest Directories"]
        TF["Test Files"]
        GLD["GridLAB-D Executable"]
        RES["Results Analysis"]
        REP["Report Generation"]
    end

    subgraph "Assert Module"
        AM["Assert Module"]
        DA["Double Assert"]
        CA["Complex Assert"]
        EA["Enum Assert"]
    end

    VS --> AT
    AT --> TF
    VS --> GLD
    TF --> GLD
    GLD --> RES
    RES --> REP
    
    GLD --> AM
    AM --> DA
    AM --> CA
    AM --> EA
```

Sources: [validate.py:41-338](), [assert/double_assert.cpp:16-19](), [assert/complex_assert.cpp:17-20](), [assert/enum_assert.cpp:17-19]()

## Validation Scripts

GridLAB-D includes Python scripts that automate the testing process. The primary script is `validate.py`, which:

1. Searches for directories named "autotest"
2. Locates test files within these directories (files starting with "test_" and ending with ".glm")
3. Executes each test file with GridLAB-D
4. Analyzes the results to determine success or failure
5. Generates a report of passing and failing tests

### Test File Naming Conventions

Test files follow specific naming conventions to indicate expected behavior:

| Pattern | Expected Behavior |
|---------|------------------|
| test_*.glm | Normal test, expected to converge |
| test_*_err*.glm or test_err_*.glm | Expected to fail to converge |
| test_*_exc*.glm or test_exc_*.glm | Expected to cause an exception |
| test_*_opt*.glm or test_opt_*.glm | Optional test, failures not counted |

Sources: [validate.py:25-30](), [validate.py:151-300]()

### Validation Process Flow

The validation script follows this process:

```mermaid
flowchart TD
    A["Start Validation"] --> B["Parse Command Line Arguments"]
    B --> C["Find Autotest Directories"]
    C --> D["Locate Test Files"]
    D --> E["For Each Test File"]
    E --> F["Create Test Directory"]
    F --> G["Copy Test File"]
    G --> H["Run GridLAB-D"]
    H --> I["Analyze Results"]
    I --> J["Check Naming Convention"]
    J --> K{"Test Passed?"}
    K -->|"Yes"| L["Record Success"]
    K -->|"No"| M["Record Failure"]
    L --> N["Next Test File"]
    M --> N
    N --> O{"More Files?"}
    O -->|"Yes"| E
    O -->|"No"| P["Generate Report"]
    P --> Q["Exit with Error Count"]
```

Sources: [validate.py:42-241](), [validate.py:312-337]()

### Command Line Options

The validation script supports several command line options:

| Option | Description |
|--------|-------------|
| --32 | Run 32-bit build of executable (Windows only) |
| -c, --clean | Remove test directories without running tests |
| -d, --debug | Use debug build of GridLAB-D |
| -h, --help | Display help message |
| -i=DIR, --idir=DIR | Set installation directory (Linux only) |
| -r, --recompile-dll | Force recompilation of DLLs |
| -s, --suppress-opt | Suppress output of failing optional tests |
| -v, --verbose | Display additional messages for passing tests |
| -T=N | Use N threads for testing |

Sources: [validate.py:11-38](), [validate.py:65-90]()

## Assert Module

The Assert module provides objects that can be embedded within GridLAB-D models to validate simulation results during runtime. These objects monitor specified properties and compare them against expected values, failing the simulation if the validation fails.

### Assert Types

The module includes several types of assertion objects:

| Assert Type | Description |
|-------------|-------------|
| double_assert | Validates double (floating point) values |
| complex_assert | Validates complex values (magnitude, angle, real, imaginary) |
| enum_assert | Validates enumeration values |

Sources: [assert/double_assert.cpp:1-6](), [assert/complex_assert.cpp:1-7](), [assert/enum_assert.cpp:1-6]()

### Assert Object Structure

```mermaid
classDiagram
    class gld_object {
        <<base class>>
    }
    
    class double_assert {
        +enum status
        +char1024 target
        +double value
        +enum once
        +double once_value
        +enum within_mode
        +double within
        +create()
        +init()
        +commit()
    }
    
    class complex_assert {
        +enum status
        +char1024 target
        +complex value
        +enum operation
        +enum once
        +complex once_value
        +double within
        +create()
        +init()
        +commit()
    }
    
    class enum_assert {
        +enum status
        +char1024 target
        +int32 value
        +create()
        +init()
        +commit()
    }
    
    gld_object <|-- double_assert
    gld_object <|-- complex_assert
    gld_object <|-- enum_assert
```

Sources: [assert/double_assert.h:15-40](), [assert/complex_assert.h:16-42](), [assert/enum_assert.h:15-33]()

### Double Assert

The `double_assert` object validates double-precision floating point values. It compares a target property against an expected value with a specified tolerance.

Key properties include:

| Property | Description |
|----------|-------------|
| status | ASSERT_TRUE, ASSERT_FALSE, or ASSERT_NONE |
| target | Property to validate |
| value | Expected value |
| within | Tolerance for comparison |
| within_mode | WITHIN_VALUE (absolute) or WITHIN_RATIO (relative) |
| once | Flag to perform assertion only once |

Sources: [assert/double_assert.cpp:35-62](), [assert/double_assert.cpp:139-167]()

### Complex Assert

The `complex_assert` object validates complex values. It can compare the real part, imaginary part, magnitude, or angle of a complex value.

Key properties include:

| Property | Description |
|----------|-------------|
| status | ASSERT_TRUE, ASSERT_FALSE, or ASSERT_NONE |
| target | Property to validate |
| value | Expected complex value |
| operation | FULL, REAL, IMAGINARY, MAGNITUDE, or ANGLE |
| within | Tolerance for comparison |
| once | Flag to perform assertion only once |

Sources: [assert/complex_assert.cpp:36-67](), [assert/complex_assert.cpp:127-225]()

### Enum Assert

The `enum_assert` object validates enumeration values. It compares a target enumeration property against an expected value.

Key properties include:

| Property | Description |
|----------|-------------|
| status | ASSERT_TRUE, ASSERT_FALSE, or ASSERT_NONE |
| target | Property to validate |
| value | Expected enumeration value |

Sources: [assert/enum_assert.cpp:35-52](), [assert/enum_assert.cpp:84-117]()

## Using Assertions in Models

Assertions can be embedded directly in GridLAB-D model files to validate simulation results. Here's an example of how to use assertions in a model:

```
object capacitor {
    phases ABC;
    name CAP1;
    parent load4;
    control VAR;
    // ... other properties ...
    
    object enum_assert {
        in '2000-01-01 00:00:02';
        target "switchA";
        value 1;
        status ASSERT_TRUE;
    };
}
```

This example validates that the `switchA` property of the capacitor object equals 1 at the specified time.

Sources: [powerflow/autotest/test_capacitor_default_remote_sense_node.glm:152-158](), [assert/autotest/test_assert.glm:41-75]()

### Assertion Behavior

When an assertion fails, it triggers an error that halts the simulation. The error message includes:

1. The name of the object being validated
2. The property being checked
3. The actual value
4. The expected value
5. The tolerance (for double and complex assertions)

For example:

```
ERROR: Assert failed on load4: switchA 0 did not match 1
```

Sources: [assert/double_assert.cpp:144-146](), [assert/complex_assert.cpp:138-148](), [assert/enum_assert.cpp:103-105]()

## Automated Testing Process

The automated testing process in GridLAB-D follows these steps:

1. **Test Discovery**: The validation script searches for test files in autotest directories
2. **Test Execution**: Each test file is copied to a temporary directory and executed
3. **Result Analysis**: The script analyzes the exit code and output of GridLAB-D
4. **Reporting**: A summary of passing and failing tests is generated

```mermaid
sequenceDiagram
    participant VS as "Validation Script"
    participant FS as "File System"
    participant GLD as "GridLAB-D"
    participant AM as "Assert Module"
    
    VS->>FS: Search for autotest directories
    FS-->>VS: Return directory list
    VS->>FS: Find test_*.glm files
    FS-->>VS: Return file list
    
    loop For each test file
        VS->>FS: Create test directory
        VS->>FS: Copy test file
        VS->>GLD: Execute test file
        
        alt Test contains assertions
            GLD->>AM: Initialize assertions
            GLD->>AM: Check assertions during simulation
            AM-->>GLD: Return assertion results
        end
        
        GLD-->>VS: Return exit code and output
        VS->>VS: Analyze results
    end
    
    VS->>VS: Generate report
```

Sources: [validate.py:134-304](), [validate.py:312-337]()

## Integration with CI/CD

The validation framework is designed to be integrated with continuous integration and continuous deployment (CI/CD) pipelines. The script returns a non-zero exit code if any non-optional tests fail, making it suitable for automated testing in CI/CD environments.

Key features for CI/CD integration:

1. **Exit Code**: The script returns the count of failing tests as its exit code
2. **Structured Output**: The script generates structured output that can be parsed by CI/CD tools
3. **Optional Tests**: Tests marked as optional do not affect the exit code, allowing for experimental features

Sources: [validate.py:326-337]()

## Best Practices for Testing

When creating tests for GridLAB-D, follow these best practices:

1. **Use Naming Conventions**: Follow the naming conventions to indicate expected behavior
2. **Include Assertions**: Embed assertions in models to validate specific behaviors
3. **Test Edge Cases**: Create tests for boundary conditions and edge cases
4. **Isolate Tests**: Each test should focus on a specific feature or behavior
5. **Document Tests**: Include comments explaining the purpose and expected behavior of each test

Sources: [powerflow/autotest/test_capacitor_default_remote_sense_node.glm:1-193](), [assert/autotest/test_assert.glm:1-401]()

## Conclusion

The testing and validation framework in GridLAB-D provides robust tools for ensuring model correctness and verifying simulation results. By combining automated testing scripts with in-simulation assertions, developers and users can have confidence in the accuracy and reliability of their models.

For more information about specific assertion types and their usage, see the [Assertion Framework](#7.1) page. For details on validation scripts and automated testing, see the [Validation Scripts](#7.2) page.

---


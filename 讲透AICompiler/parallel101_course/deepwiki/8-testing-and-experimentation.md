<!-- source: DeepWiki mcp.deepwiki.com · repo parallel101/course · page 8 Testing and Experimentation · fetched 2026-11-17 -->

# Testing and Experimentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/atomic/spin_barrier.hpp](slides/atomic/spin_barrier.hpp)
- [slides/bind/feat.cpp](slides/bind/feat.cpp)
- [slides/design/detected.md](slides/design/detected.md)
- [slides/test/main.cpp](slides/test/main.cpp)
- [slides/test/testv1.cpp](slides/test/testv1.cpp)
- [slides/test/testv2.cpp](slides/test/testv2.cpp)
- [slides/uncommon/CMakeLists.txt](slides/uncommon/CMakeLists.txt)
- [slides/uncommon/iso646.cpp](slides/uncommon/iso646.cpp)
- [slides/uncommon/noreturn.cpp](slides/uncommon/noreturn.cpp)
- [slides/uncommon/template_template.cpp](slides/uncommon/template_template.cpp)
- [slides/uncommon/va_args.cpp](slides/uncommon/va_args.cpp)
- [slides/uncommon/valarray.cpp](slides/uncommon/valarray.cpp)
- [slides/undef/CMakeLists.txt](slides/undef/CMakeLists.txt)
- [slides/undef/README.md](slides/undef/README.md)
- [slides/undef/classic_repro_clang.cpp](slides/undef/classic_repro_clang.cpp)
- [slides/undef/main.cpp](slides/undef/main.cpp)

</details>



This document provides an overview of the testing frameworks and experimentation tools available in the parallel computing course repository. It covers the expression node testing framework for building testable expressions and the utilities for detecting undefined behavior in C++ code.

For information about the MTTest framework specifically used for testing multithreaded code and atomic operations, see [Concurrency and Atomic Operations](#3) and [MTTest Framework](#3.1).

## Expression Node Testing Framework

The repository includes a powerful expression testing framework designed to help students build testable expressions with automatic verification and descriptive error reporting. This framework uses an expression tree model to represent and evaluate complex expressions.

```mermaid
classDiagram
    class NodeCommonBase {
        <<interface>>
    }
    
    class NodeBase~Derived~ {
        +Derived& self()
        +base_show()
        +operator+()
        +operator-()
        +operator*()
        +operator==()
        +operator!=()
        +Many other operators...
    }
    
    class ExpressionNode~T~ {
        -T m_value
        -string m_name
        +T result()
        +string name()
        +show()
    }
    
    class OperationNode~Comp, Ts~ {
        -Comp m_comp
        -tuple~Ts~ m_args
        -string m_name
        +result()
        +string name()
        +show()
    }
    
    NodeCommonBase <|-- NodeBase
    NodeBase <|-- ExpressionNode
    NodeBase <|-- OperationNode
    NodeBase .. NodeBase : CRTP Pattern
```

Sources: [slides/test/testv2.cpp:6-130](), [slides/test/testv1.cpp:6-102]()

### Expression Node Architecture

The framework is built around an expression tree architecture with the following key components:

```mermaid
flowchart TB
    subgraph "Expression Tree Components"
        A["NodeCommonBase"] --> B["NodeBase~Derived~"]
        B --> C["ExpressionNode~T~"]
        B --> D["OperationNode~Comp, Ts~"]
        E["expect object"] -- "Tests result of" --> B
    end
    
    subgraph "Test Creation"
        F["Ex() macro"] --> |"Creates"| C
        G["Ef() macro"] --> |"Creates function node"| C
        H["Operators (==, +, etc.)"] --> |"Create"| D
    end
    
    subgraph "Test Execution Flow"
        I["Test expression"] --> J["Evaluate result()"]
        J --> K["If false, show error"]
        K --> L["Print expression tree"]
        J --> M["If true, continue"]
    end
```

Sources: [slides/test/testv2.cpp:132-192](), [slides/test/testv1.cpp:132-167]()

### Usage Example

The framework provides a declarative way to write tests using natural C++ expression syntax. When an assertion fails, the framework prints detailed information about the expression and its evaluated values.

Key components for test creation:
- `Ex(value)` macro: Creates an expression node with a specific value
- `Ef(func)` macro: Creates a function expression node
- `expect` object: Tests if expressions evaluate to true

Operator overloading allows building complex expressions with automatic evaluation tracking.

Sources: [slides/test/testv2.cpp:193-199](), [slides/test/testv1.cpp:187-190]()

## Undefined Behavior Detection

The repository includes comprehensive materials on detecting and preventing undefined behavior in C++ code, which is crucial for writing robust parallel programs.

```mermaid
mindmap
    root["Undefined Behavior Categories"]
        "Pointer Issues"
            "Null pointer dereference"
            "End iterator dereference"
            "Null this pointer"
            "Misaligned pointers"
            "reinterpret_cast misuse"
        "Arithmetic Issues"
            "Signed integer overflow"
            "Division by zero"
            "Invalid bit shifts"
        "Lifecycle Issues"
            "Uninitialized variables"
            "Use after free"
            "Array bounds access"
            "Dangling pointers/references"
        "Function Issues"
            "Missing return statements"
            "Null function pointers"
        "Standard Library Issues"
            "Container iterator invalidation"
            "Reference invalidation"
            "Out of bounds access"
        "Concurrency Issues"
            "Data races"
            "Deadlocks"
            "Recursive mutex locking"
```

Sources: [slides/undef/README.md:1-37]()

### Detection Techniques

The repository provides several techniques for detecting undefined behavior:

1. **Standard Library Debug Mode**:
   - GCC: Define the `_GLIBCXX_DEBUG` macro
   - MSVC: Use Debug configuration

2. **Compiler Warnings and Errors**:
   - Use `-Werror=return-type` to catch missing return statements
   - Enable warnings with `-Wall -Wextra`

3. **Static Analysis Tools** (referenced throughout documentation)
   - Sanitizers (ASan, UBSan, TSan)
   - Static analysis tools

4. **Testing Frameworks**:
   - The expression node testing framework for validating behavior

Sources: [slides/undef/README.md:39-46](), [slides/undef/main.cpp:1-11](), [slides/uncommon/CMakeLists.txt:1-14]()

### Common Undefined Behavior Categories

The documentation covers several major categories of undefined behavior with examples and proper solutions:

#### Pointer and Memory Safety

The documentation describes common issues like null pointer dereferencing, accessing out-of-bounds memory, and using dangling pointers or references. It provides safe alternatives and best practices for each case.

```
// Unsafe code example - null pointer dereference
int *p = nullptr;
*p = 0;  // Undefined behavior

// Safe alternative
if (p != nullptr) {
    *p = 0;
}
```

Sources: [slides/undef/README.md:48-116]()

#### Arithmetic Operations

Explains how signed integer overflow, division by zero, and invalid bit shift operations lead to undefined behavior. Provides safe alternatives like using unsigned integers for wrapping behavior.

Sources: [slides/undef/README.md:212-257]()

#### Function-Related Issues

Covers missing return statements in non-void functions and calling null function pointers, with examples of compiler warnings and how to enforce stricter checking.

Sources: [slides/undef/README.md:291-358](), [slides/uncommon/noreturn.cpp:1-16]()

#### Object Lifecycle Issues

Details problems with uninitialized variables, accessing freed memory, and resource management mismatches (e.g., using `delete` with `malloc()`).

Sources: [slides/undef/README.md:362-510]()

#### Standard Library Usage

Explains container-specific issues like iterator invalidation, incorrect API usage, and thread safety concerns.

Sources: [slides/undef/README.md:512-601]()

#### Concurrency Issues

Covers data races, deadlocks, and other threading-related undefined behaviors.

Sources: [slides/undef/README.md:653-805]()

## Experimental Features and Compiler Support

The repository includes materials for experimenting with compiler feature support and uncommon language features.

### C++ Feature Testing

The codebase includes a comprehensive feature detection tool that helps students understand which C++ features are supported by their compiler.

```mermaid
flowchart TD
    A["Feature Testing Tool"] --> B["Core Language Features"]
    A --> C["Library Features"]
    A --> D["C++ Attributes"]
    
    B --> B1["C++11 Core Features"]
    B --> B2["C++14 Core Features"]
    B --> B3["C++17 Core Features"]
    B --> B4["C++20 Core Features"]
    B --> B5["C++23 Core Features"]
    
    C --> C1["C++14 Library Features"]
    C --> C2["C++17 Library Features"]
    C --> C3["C++20 Library Features"]
    C --> C4["C++23 Library Features"]
    
    D --> D1["Attributes (fallthrough, nodiscard, etc.)"]
```

This feature testing tool provides a comprehensive report of which C++ features are supported by the current compiler, helping students understand compatibility issues and compiler differences.

Sources: [slides/bind/feat.cpp:1-132]()

### Uncommon Language Features

The repository includes examples of uncommon C++ language features for experimentation:

1. **ISO/IEC 9899:1999 Alternative Tokens**: Using alternative tokens like `and` instead of `&&`
2. **Template Template Parameters**: Advanced template usage
3. **valarray**: Numeric vector operations

These examples help students experiment with less-known language features and understand their use cases.

Sources: [slides/uncommon/iso646.cpp:1-53](), [slides/uncommon/template_template.cpp:1-38](), [slides/uncommon/valarray.cpp:1-31]()

## Testing Best Practices

The repository provides several best practices for testing and experimentation:

1. **Enable Debug Mode**:
   ```cpp
   #define _GLIBCXX_DEBUG
   #include <vector>
   ```

2. **Use Appropriate Compiler Flags**:
   ```
   -Wall -Wextra -Werror=return-type
   ```

3. **Test Edge Cases**:
   - Test with empty containers
   - Test boundary conditions
   - Verify error handling

4. **Use Static Analysis Tools**:
   - Enable compiler warnings
   - Use sanitizers (ASan, UBSan, TSan)

5. **Document Expected Behavior**:
   - Clear documentation of function contracts
   - Specify preconditions and postconditions

Sources: [slides/undef/README.md:841-862](), [slides/uncommon/CMakeLists.txt:1-14]()

## Conclusion

The testing and experimentation components of the repository provide tools for students to validate code behavior, detect undefined behavior, and experiment with language features. These tools form an essential part of the learning process, allowing students to gain practical experience with parallel programming concepts and modern C++ features.

The expression node testing framework and undefined behavior detection tools complement each other, providing a comprehensive environment for safe, reliable programming experiments.

---


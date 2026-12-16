<!-- source: DeepWiki mcp.deepwiki.com · repo parallel101/course · page 2 Modern C++ Features · fetched 2026-11-17 -->

# Modern C++ Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02/.tpls/CMakeLists.txt](02/.tpls/CMakeLists.txt)
- [02/.tpls/run.sh](02/.tpls/run.sh)
- [02/03a/CMakeLists.txt](02/03a/CMakeLists.txt)
- [02/03a/d.cpp](02/03a/d.cpp)
- [02/03a/e.cpp](02/03a/e.cpp)
- [02/03a/f.cpp](02/03a/f.cpp)
- [02/03a/g.cpp](02/03a/g.cpp)
- [02/03a/miaoyong.cpp](02/03a/miaoyong.cpp)
- [02/03a/quanjiatong.cpp](02/03a/quanjiatong.cpp)
- [02/24/pseudo.cpp](02/24/pseudo.cpp)
- [02/25/CMakeLists.txt](02/25/CMakeLists.txt)
- [02/25/main.cpp](02/25/main.cpp)
- [02/25/run.sh](02/25/run.sh)
- [02/26/CMakeLists.txt](02/26/CMakeLists.txt)
- [02/26/main.cpp](02/26/main.cpp)
- [02/26/run.sh](02/26/run.sh)
- [02/slides.pptx](02/slides.pptx)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [slides/move/conclude.cpp](slides/move/conclude.cpp)
- [slides/move/main.cpp](slides/move/main.cpp)
- [slides/move/main_finally.cpp](slides/move/main_finally.cpp)
- [slides/move/main_manualres.cpp](slides/move/main_manualres.cpp)
- [slides/move/main_resource.cpp](slides/move/main_resource.cpp)
- [slides/move/main_respimpl.cpp](slides/move/main_respimpl.cpp)
- [slides/test/CMakeLists.txt](slides/test/CMakeLists.txt)
- [tools/cc-by-nc-sa.jpg](tools/cc-by-nc-sa.jpg)

</details>



This document provides an overview of modern C++ features demonstrated throughout the parallel programming course. It focuses primarily on language features introduced in C++11 and beyond that facilitate memory management, efficient data manipulation, and safer programming practices. These concepts form the foundation for the parallel programming techniques covered later in the course.

For information about concurrent programming patterns specifically, see [Concurrency and Atomic Operations](#3).

## Object Lifecycle Management

Modern C++ places strong emphasis on properly managing the lifecycle of objects from creation to destruction. This includes initialization, copying, moving, and resource management.

### Special Member Functions

C++ classes can define several special member functions that control how instances are created, copied, moved, and destroyed.

```mermaid
classDiagram
    class "C++ Class" {
        C() - Default Constructor
        C(C const&) - Copy Constructor
        C(C&&) - Move Constructor
        C& operator=(C const&) - Copy Assignment
        C& operator=(C&&) - Move Assignment
        ~C() - Destructor
    }
```

The complete set of special member functions is demonstrated in:

Sources: [02/03a/quanjiatong.cpp:1-10]()

When you don't declare these functions, the compiler will automatically generate them with default behavior—with some important exceptions. Understanding when these functions are generated or deleted by default is crucial for proper C++ programming.

### Modern Class Initialization

C++11 introduced in-class initializers, allowing member variables to be initialized directly at the point of declaration:

```mermaid
flowchart LR
    A["Class Declaration"] --> B["Member Declaration"]
    B --> C["Traditional Initialization<br>(Constructor Body)"]
    B --> D["Modern In-class Initialization<br>(C++11 and later)"]
    D --> E["int m_weight{0};<br>std::string m_name;"]
    C --> F["m_weight = 0;<br>m_name = std::string();"]
```

Sources: [02/03a/e.cpp:4-7](), [02/03a/f.cpp:4-12]()

The course frequently uses a `Pig` structure to demonstrate these concepts:

```cpp
struct Pig {
    std::string m_name;
    int m_weight{0};  // In-class initializer
};
```

### Uniform Initialization

C++11 introduced uniform initialization with curly braces `{}`. This provides a consistent syntax for initializing objects of any type and avoids the "most vexing parse" problem.

Sources: [02/03a/d.cpp:14-16](), [02/03a/miaoyong.cpp:8-9](), [02/03a/miaoyong.cpp:26-31]()

## Resource Management

### RAII Pattern (Resource Acquisition Is Initialization)

RAII is a central pattern in modern C++ where resource management is tied to object lifetime. Resources are acquired in constructors and released in destructors, ensuring proper cleanup even when exceptions occur.

```mermaid
sequenceDiagram
    participant Client
    participant RAIIObject
    participant Resource
    
    Client->>RAIIObject: Construct
    RAIIObject->>Resource: Acquire
    Note over RAIIObject,Resource: Resource owned by object
    Client->>RAIIObject: Use resource through object
    Note over Client,RAIIObject: When object goes out of scope
    RAIIObject->>Resource: Release automatically in destructor
```

The `IndentGuard` class exemplifies RAII by managing the indentation state:

Sources: [slides/move/main.cpp:7-21]()

### Smart Pointers

Smart pointers automate memory management by tying heap-allocated object lifetimes to the smart pointer's own lifecycle.

```mermaid
flowchart TD
    A["Smart Pointers in C++"]
    A --> B["std::unique_ptr"]
    A --> C["std::shared_ptr"]
    A --> D["std::weak_ptr"]
    
    B --> B1["Exclusive ownership"]
    B --> B2["No copying allowed"]
    B --> B3["Moved but not shared"]
    
    C --> C1["Shared ownership"]
    C --> C2["Reference counting"]
    C --> C3["Copying allowed"]
    
    D --> D1["Non-owning reference"]
    D --> D2["Prevents reference cycles"]
    D --> D3["Must be locked to use"]
```

When a class includes a `unique_ptr` member, it automatically disables copy operations since unique pointers cannot be copied:

Sources: [02/24/pseudo.cpp:1-12](), [slides/move/main_resource.cpp:27-38]()

## Move Semantics

Move semantics, introduced in C++11, allow for efficient transfer of resources between objects without unnecessary copying.

### Understanding Move Operations

```mermaid
sequenceDiagram
    participant Source
    participant Destination
    
    Note over Source: Has allocated resource (handle, memory, etc.)
    Source->>Destination: Move operation (std::move)
    Note over Source,Destination: Resource ownership transferred
    Note over Source: Now in valid but unspecified state
    Note over Destination: Now owns the resource
```

When implementing a move constructor or move assignment operator, it's crucial to:
1. Transfer ownership of resources
2. Leave the source object in a valid state
3. Ensure no resource leaks

Sources: [slides/move/main_manualres.cpp:15-17](), [02/03a/g.cpp:26-35]()

### Resource Handling and Empty State

When implementing move semantics for a class that manages resources, you must address the "empty state" after a move:

```cpp
Resource(Resource &&that) : p(that.p) {
    that.p = nullptr;  // Important: leave source in valid state
}
```

Sources: [slides/move/main_finally.cpp:18-20](), [slides/move/main_manualres.cpp:15-17]()

### The Rule of Five

Modern C++ codifies the "Rule of Five": If a class requires one of the copy/move/destructor functions to be manually implemented, it likely needs all five to be explicitly defined.

The complete implementation of all five special member functions:

Sources: [02/03a/g.cpp:15-37]()

## Design Patterns for Resource Management

### Resource Management Strategies

The course presents several patterns for effective resource management:

```mermaid
flowchart TD
    A["Resource Management Strategies"]
    
    A --> B["Rule of Zero"]
    B --> B1["Use standard containers"]
    B --> B2["Use smart pointers"]
    B --> B3["No custom resource handling"]
    
    A --> C["Rule of Five"]
    C --> C1["Define all special members"]
    C --> C2["Explicit handling of resources"]
    
    A --> D["Pimpl Pattern"]
    D --> D1["Hide implementation"]
    D --> D2["Reduce compilation dependencies"]
    
    A --> E["Delete Copy Operations"]
    E --> E1["=delete copy constructor and assignment"]
    E --> E2["Allow only move operations"]
```

### PImpl Idiom (Pointer to Implementation)

The course demonstrates the PImpl idiom, which hides implementation details and reduces compilation dependencies:

Sources: [slides/move/main_respimpl.cpp:1-9](), [slides/move/main_resource.cpp:7-48]()

### The Resource Conclusion Pattern

For classes that directly manage resources, a recommended pattern is:

Sources: [slides/move/conclude.cpp:4-18](), [slides/move/conclude.cpp:26-34]()

## Preventing Implicit Conversions

### The explicit Keyword

The `explicit` keyword prevents implicit conversions, requiring explicit constructor calls:

```cpp
explicit Pig(Pig const &other) = default;
```

Sources: [02/26/main.cpp:13]()

Comparing uses with and without `explicit`:

```
// Without explicit:
show(pig);           // Compiles - implicit conversion occurs

// With explicit:
show(pig);           // Compilation error - no implicit conversion
show(Pig{pig});      // Compiles - explicit conversion
```

Sources: [02/26/main.cpp:23-24](), [02/25/main.cpp:21-24]()

## Function Parameter Passing

### Pass by Value vs. Reference

Modern C++ provides guidelines for parameter passing:

```mermaid
flowchart LR
    A["Parameter Passing Strategies"]
    
    A --> B["Pass by Value"]
    B --> B1["For small, cheap-to-copy types"]
    B --> B2["When a copy is needed anyway"]
    
    A --> C["Pass by const Reference"]
    C --> C1["For large objects you won't modify"]
    C --> C2["Avoids unnecessary copying"]
    
    A --> D["Pass by rvalue Reference"]
    D --> D1["When you want to steal resources"]
    D --> D2["Used with std::move"]
```

The course demonstrates the benefit of passing large objects by const reference instead of by value:

Sources: [02/25/main.cpp:21-24]()

## Other Modern C++ Features

### Lambda Expressions

Anonymous functions that can capture variables from their surrounding scope:

```cpp
Finally cb = [] {
    puts("调用了 Finally 回调");
};
```

Sources: [slides/move/main_finally.cpp:56-58]()

### Auto Type Deduction

Automatic type deduction simplifies variable declarations:

```cpp
auto x = Resource();  // x is deduced to be of type Resource
```

Sources: [slides/move/main_finally.cpp:56](), [slides/move/main_manualres.cpp:33]()

### Class Template Argument Deduction (CTAD)

C++17 introduced CTAD, which allows the compiler to deduce template arguments from the constructor arguments:

```cpp
template <class Callback>
Finally(Callback) -> Finally<Callback>;
```

Sources: [slides/move/main_finally.cpp:52-53](), [02/03a/miaoyong.cpp:31]()

## Conclusion

Modern C++ offers powerful tools for managing resources, improving performance, and writing safer code. Understanding these features is essential for effective parallel programming, as they form the foundation for building thread-safe, efficient concurrent applications.

The most important principles to remember are:
1. Use RAII for all resource management
2. Leverage move semantics for performance optimization
3. Use smart pointers rather than raw pointers
4. Understand and implement special member functions correctly
5. Apply the Rule of Zero when possible, and the Rule of Five when necessary

These concepts will be built upon in later sections of the course that focus on concurrency and parallel programming.

---


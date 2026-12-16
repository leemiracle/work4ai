# Page: Course Overview

# Course Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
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
- [02/slides.pptx](02/slides.pptx)
- [07/07_stencil/03/rwimage.cpp](07/07_stencil/03/rwimage.cpp)
- [07/slides.pptx](07/slides.pptx)
- [08/10_stencil/01/CMakeLists.txt](08/10_stencil/01/CMakeLists.txt)
- [08/10_stencil/01/main.cu](08/10_stencil/01/main.cu)
- [08/10_stencil/01/original.jpg](08/10_stencil/01/original.jpg)
- [08/10_stencil/01/stb_image.cpp](08/10_stencil/01/stb_image.cpp)
- [08/10_stencil/01/stb_image.h](08/10_stencil/01/stb_image.h)
- [08/10_stencil/01/stb_image_write.cpp](08/10_stencil/01/stb_image_write.cpp)
- [08/10_stencil/01/stb_image_write.h](08/10_stencil/01/stb_image_write.h)
- [08/10_stencil/02/CMakeLists.txt](08/10_stencil/02/CMakeLists.txt)
- [08/10_stencil/02/main.cu](08/10_stencil/02/main.cu)
- [08/10_stencil/02/original.jpg](08/10_stencil/02/original.jpg)
- [08/10_stencil/03/main.cu](08/10_stencil/03/main.cu)
- [08/10_stencil/04/main.cu](08/10_stencil/04/main.cu)
- [08/slides.pptx](08/slides.pptx)
- [11/slides.pptx](11/slides.pptx)
- [11/template/CMakeLists.txt](11/template/CMakeLists.txt)
- [11/template/main.cpp](11/template/main.cpp)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [tools/cc-by-nc-sa.jpg](tools/cc-by-nc-sa.jpg)

</details>



This document introduces the parallel programming course repository, providing an overview of its educational purpose, organizational structure, and main technical components. The course focuses on teaching high-performance parallel computing and modern C++ programming concepts through a series of progressive lessons and hands-on code examples.

## Educational Purpose

The course repository serves as a comprehensive learning resource for students interested in mastering modern C++ and parallel programming techniques. The materials are designed to build proficiency in:

- Modern C++ language features and best practices
- Multithreaded and parallel programming concepts
- GPU programming using CUDA
- Memory optimization and performance tuning
- Real-world applications like physics simulations

The course is structured to progress from fundamental C++ concepts to advanced parallel programming techniques, with each lesson building upon previous knowledge.

Sources: [README.md:1-13](), [README.md:26-42]()

## Repository Structure

The repository follows a consistent organizational pattern that makes it easy to navigate and follow along with the course progression:

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["Course Repository"]
        Numbered["Numbered Lesson Directories<br>(01/, 02/, etc.)"]
        Slides["Slides Directory"]
        Tools["Tools Directory"]
        Homework["Homework Repositories<br>(Git Submodules)"]
        
        Root --> Numbered
        Root --> Slides
        Root --> Tools
        Root --> Homework
        
        Numbered --> Code["Code Examples"]
        Numbered --> BuildFiles["CMake Build Files"]
        Numbered --> RunScripts["Run Scripts (.sh)"]
        
        Code --> Exercises["Demonstration Code"]
        Code --> Projects["Sample Projects"]
    end
```

### Key Organizational Elements:

- **Numbered Directories**: Each lesson has a dedicated folder (01/, 02/, etc.) containing code examples and resources
- **Slides**: PowerPoint presentations for each lesson
- **Code Examples**: Practical implementations demonstrating concepts
- **Homework Assignments**: Separate Git submodules for hands-on practice
- **Build Files**: CMake configuration for cross-platform compatibility
- **Run Scripts**: Shell scripts to compile and execute examples

Sources: [README.md:15-24](), [.gitmodules:1-34]()

## Course Content Structure

The course content is organized into a progressive curriculum that spans multiple interconnected topics:

```mermaid
flowchart TD
    subgraph "Course Content Progression"
        Start["Course Introduction"] --> ModernCpp["Modern C++ Features"]
        ModernCpp --> ParallelProg["Parallel Programming"]
        ParallelProg --> GPUProg["GPU Programming"]
        GPUProg --> Performance["Performance Optimization"]
        Performance --> Applications["Application Development"]
        
        ModernCpp --- Memory["Memory Management"]
        ModernCpp --- Templates["Template Meta-programming"]
        ModernCpp --- Reflection["Static Reflection"]
        
        ParallelProg --- Threads["Multithreading"]
        ParallelProg --- Atomics["Atomic Operations"]
        ParallelProg --- Sync["Synchronization Primitives"]
        
        GPUProg --- CUDABasics["CUDA Fundamentals"]
        GPUProg --- Memory2["GPU Memory Models"]
        GPUProg --- Kernels["Kernel Programming"]
        
        Performance --- CacheMem["Cache Optimization"]
        Performance --- Bandwidth["Memory Bandwidth"]
        Performance --- Algorithms["Parallel Algorithms"]
        
        Applications --- Simulation["Physics Simulation"]
        Applications --- DataStructures["Spatial Data Structures"]
    end
```

The course is divided into two seasons, with the first season split between modern C++ fundamentals in the first half and parallel programming techniques in the second half.

Sources: [README.md:26-42]()

## Major Technical Components

The repository contains several key technical frameworks and components that form the core learning materials:

```mermaid
classDiagram
    class "MTTest Framework" {
        Thread testing framework
        Atomic operation testing
        Synchronization primitives
    }
    
    class "Modern C++ Examples" {
        Pig struct memory demos
        RAII patterns
        Move semantics
    }
    
    class "Reflection System" {
        Static reflection
        JSON serialization
        Metaprogramming
    }
    
    class "CUDA Components" {
        Smoke simulation
        Texture frameworks
        Stencil operations
    }
    
    class "Memory Tools" {
        Allocation tracking
        Leak detection
        malloc/new hooking
    }
    
    "MTTest Framework" --> "Atomic Operations"
    "Modern C++ Examples" --> "Memory Management"
    "Reflection System" --> "Serialization"
    "CUDA Components" --> "GPU Computing"
    "Memory Tools" --> "Performance Analysis"
```

### Key Framework Details:

1. **MTTest Framework**: A custom testing framework for multithreaded code, focusing on atomic operations and thread synchronization
2. **Pig Struct Examples**: A recurring example structure used throughout the course to demonstrate memory management concepts
3. **Reflection System**: A sophisticated static reflection implementation enabling introspection and serialization
4. **CUDA Components**: GPU programming examples including fluid simulation and texture handling
5. **Memory Tools**: Utilities for tracking memory allocation and detecting leaks

Sources: [02/03a/e.cpp:1-25](), [02/03a/d.cpp:1-20](), [08/10_stencil/01/main.cu:1-20]()

## Hardware and Software Requirements

To fully engage with the course materials, the following requirements are specified:

| Category | Requirements |
|----------|--------------|
| **Hardware** | 64-bit computer with at least 2 cores/4 threads |
|  | NVIDIA GPU for CUDA exercises |
| **Software** | Visual Studio 2019 (Windows users) |
|  | GCC 9+ (Linux users) |
|  | CMake 3.12+ |
|  | Git 2.x |
|  | CUDA Toolkit 10.0+ |

Sources: [README.md:45-58]()

## Development Environment

The course utilizes CMake for cross-platform build configuration, as seen in these example files:

```mermaid
graph LR
    subgraph "Development Toolchain"
        CMake["CMake Build System"] --> VSCode["VS Code / Visual Studio"]
        CMake --> GCC["GCC/Clang Compiler"]
        CMake --> CUDA["CUDA Toolkit"]
        CMake --> Building["Build Process"]
        Building --> Execution["Program Execution"]
    end
```

Simple example projects demonstrate the minimal CMake setup required for the exercises:

Sources: [11/template/CMakeLists.txt:1-16](), [02/03a/CMakeLists.txt:1-5](), [11/template/main.cpp:1-6]()

## Resources and References

The course provides additional learning resources to supplement the main materials:

- C++ documentation and language references
- Parallel programming guides
- Performance optimization manuals
- GitHub documentation for assignment submission

These resources help students deepen their understanding of the covered topics and provide additional context for advanced concepts.

Sources: [README.md:59-80]()

## Related Wiki Pages

For more detailed information on specific topics covered in the course, see:
- [Modern C++ Features](#2) - Overview of C++ features demonstrated in the course
- [Concurrency and Atomic Operations](#3) - Details on multithreading concepts
- [Static Reflection System](#4) - Information on the reflection implementation
- [CUDA Programming](#5) - GPU programming concepts and techniques

---

# Page: Modern C++ Features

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

# Page: Memory Management with the Pig Struct

# Memory Management with the Pig Struct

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
- [tools/cc-by-nc-sa.jpg](tools/cc-by-nc-sa.jpg)

</details>



## Overview

This document explains how the `Pig` struct is used throughout the course to demonstrate core memory management concepts in C++. The `Pig` struct serves as a pedagogical tool to illustrate the fundamentals of object construction, copying, moving, and destruction. For information about move semantics specifically, see [Move Semantics and RAII](#2.2).

## The Basic Pig Struct

The `Pig` struct starts with a simple implementation containing two member variables:

```cpp
struct Pig {
    std::string m_name;
    int m_weight{0};
};
```

This basic structure allows us to demonstrate initialization, default values, and member access.

Sources: [02/03a/d.cpp:4-7](), [02/03a/e.cpp:4-7]()

## Memory Management Lifecycle

The following diagram illustrates the lifecycle of a `Pig` object and the associated memory management operations:

```mermaid
flowchart TD
    subgraph "Pig Object Lifecycle"
        Creation["Creation"]
        Copy["Copy"]
        Move["Move"]
        Assignment["Assignment"]
        Destruction["Destruction"]
    end

    Creation --> |"Default constructor\nor\nParameterized constructor"| Object["Pig Object"]
    Object --> |"Copy constructor"| Copy
    Object --> |"Move constructor"| Move
    Object --> |"Copy assignment operator"| Assignment
    Object --> |"Move assignment operator"| Assignment
    Object --> |"Destructor"| Destruction
    
    subgraph "Special Member Functions"
        Constructor["Pig()"]
        CopyCtor["Pig(Pig const &)"]
        MoveCtor["Pig(Pig &&)"]
        CopyAssign["operator=(Pig const &)"]
        MoveAssign["operator=(Pig &&)"]
        Destructor["~Pig()"]
    end
```

Sources: [02/03a/g.cpp:8-37](), [02/03a/quanjiatong.cpp:1-10]()

## Object Construction

### Default Initialization

When a `Pig` object is created without explicit initialization values, the default member initializer for `m_weight` is used:

```mermaid
flowchart LR
    subgraph "Default Constructor"
        Create["Pig pig;"] --> DefaultInit["pig.m_name = \"\" \npig.m_weight = 0"]
    end
```

Sources: [02/03a/f.cpp:8-13](), [02/03a/g.cpp:12-14]()

### Parameterized Construction

The `Pig` struct can be constructed with specific values using direct initialization or aggregate initialization:

```mermaid
flowchart LR
    subgraph "Parameterized Construction"
        DirectInit["Pig pig(\"佩奇\", 80);"]
        AggrInit["Pig pig{\"佩奇\", 80};"]
        PartialInit["Pig pig{\"佩奇\"};"]
        
        DirectInit --> Object["pig.m_name = \"佩奇\"\npig.m_weight = 80"]
        AggrInit --> Object
        PartialInit --> PartObject["pig.m_name = \"佩奇\"\npig.m_weight = 0"]
    end
```

Sources: [02/03a/d.cpp:15](), [02/03a/e.cpp:15](), [02/03a/f.cpp:10-12]()

## Special Member Functions: The Rule of Five

The `Pig` struct demonstrates the "Rule of Five" - if you need to explicitly define any of the following, you should consider defining all five:

1. Destructor
2. Copy constructor
3. Copy assignment operator
4. Move constructor
5. Move assignment operator

```mermaid
classDiagram
    class Pig {
        +std::string m_name
        +int m_weight
        +Pig()
        +Pig(std::string name, int weight)
        +Pig(Pig const &other)
        +Pig &operator=(Pig const &other)
        +Pig(Pig &&other)
        +Pig &operator=(Pig &&other)
        +~Pig()
    }
```

Sources: [02/03a/g.cpp:4-38](), [02/03a/quanjiatong.cpp:1-10]()

### Copy Semantics

Copy semantics are demonstrated when a `Pig` object is copied, either through construction or assignment:

```mermaid
flowchart LR
    Original["Pig original\n{\"佩奇\", 80}"] --> |"Pig copy(original);"| Copy["Pig copy\n{\"佩奇\", 80}"]
    OtherPig["Pig other"] --> |"other = original;"| OtherCopy["Pig other\n{\"佩奇\", 80}"]
    
    subgraph "Memory Layout"
        OriginalMem["Memory for original:\n- m_name (points to \"佩奇\")\n- m_weight (80)"]
        CopyMem["Memory for copy:\n- m_name (points to new \"佩奇\")\n- m_weight (80)"]
    end
```

The copy constructor creates a new object with its own independent copies of the member variables:

```cpp
Pig(Pig const &other)
    : m_name(other.m_name)
    , m_weight(other.m_weight)
{
    std::cout << "拷贝了一只猪！" << std::endl;
}
```

Sources: [02/03a/g.cpp:15-18](), [02/25/main.cpp:13-18]()

### Move Semantics

Move semantics are used to efficiently transfer resources from a temporary object to another object:

```mermaid
flowchart LR
    Temp["Temporary Pig\n{\"佩奇\", 80}"] --> |"Pig pig(std::move(temp));"| Final["Pig pig\n{\"佩奇\", 80}"]
    TempMem["Before Move:\ntemp.m_name points to \"佩奇\"\ntemp.m_weight = 80"] --> |"std::move"| AfterMove["After Move:\ntemp.m_name is empty\ntemp.m_weight = 80\npig.m_name points to \"佩奇\"\npig.m_weight = 80"]
```

The move constructor transfers ownership of resources rather than copying them:

```cpp
Pig(Pig &&other)
    : m_name(std::move(other.m_name))
    , m_weight(std::move(other.m_weight))
{}
```

Sources: [02/03a/g.cpp:26-29]()

## Pass-by-Value vs Pass-by-Reference

The `Pig` struct is used to demonstrate the performance implications of passing objects by value versus by reference:

```mermaid
flowchart TD
    subgraph "Pass By Value"
        Original1["Pig pig"] --> |"Copy Constructor\nInvoked"| ShowByVal["void show(Pig pig)"]
    end
    
    subgraph "Pass By Reference"
        Original2["Pig pig"] --> |"No Copy Made"| ShowByRef["void show(Pig const &pig)"]
    end
```

When an object is passed by value, a copy is created:

```cpp
void show(Pig pig) {
    std::cout << "name: " << pig.m_name << std::endl;
    std::cout << "weight: " << pig.m_weight << std::endl;
}
```

When passed by reference, no copy is made:

```cpp
void show(Pig const &pig) {
    std::cout << "name: " << pig.m_name << std::endl;
    std::cout << "weight: " << pig.m_weight << std::endl;
}
```

Sources: [02/03a/e.cpp:9-12](), [02/25/main.cpp:21-24]()

## Explicit Constructors

The `explicit` keyword can be used to prevent implicit conversions:

```mermaid
flowchart LR
    subgraph "Without explicit"
        Pig1["Pig pig{\"佩奇\", 80}"] --> |"show(pig); // OK"| Show1["Function call with implicit copy"]
    end
    
    subgraph "With explicit"
        Pig2["Pig pig{\"佩奇\", 80}"] --> |"show(pig); // Error"| Error["Compilation Error"]
        Pig2 --> |"show(Pig{pig}); // OK"| Show2["Function call with explicit copy"]
    end
```

By making the copy constructor explicit, we can prevent accidental copying:

```cpp
explicit Pig(Pig const &other) = default;
```

Sources: [02/26/main.cpp:13](), [02/26/main.cpp:22-24]()

## Automatic Generation of Special Member Functions

The C++ compiler automatically generates special member functions under certain conditions. For the `Pig` struct:

| Special Member Function | Default Generated When |
|-------------------------|------------------------|
| Default constructor     | No user-declared constructors |
| Copy constructor        | No user-declared copy constructor or move operations |
| Copy assignment         | No user-declared copy assignment or move operations |
| Move constructor        | No user-declared copy operations, move operations, or destructor |
| Move assignment         | No user-declared copy operations, move operations, or destructor |
| Destructor              | Always, unless explicitly deleted |

When a class contains unique ownership resources (like `std::unique_ptr`), some special member functions are implicitly deleted:

```cpp
struct C {
    // When a class has a unique_ptr member:
    std::unique_ptr<D> m_pD;
    
    // Copy operations are implicitly deleted:
    // C(C const &) = delete;
    // C &operator=(C const &) = delete;
    
    // Move operations are still defaulted:
    // C(C &&) = default;
    // C &operator=(C &&) = default;
};
```

Sources: [02/24/pseudo.cpp:1-12]()

## In Practice: Pig in Memory

The following diagram illustrates the memory layout of a `Pig` object:

```mermaid
flowchart TB
    subgraph "Stack Memory"
        PigObj["Pig Object"]
        PigObj --> Name["m_name (pointer)"]
        PigObj --> Weight["m_weight: 80"]
    end
    
    subgraph "Heap Memory"
        StringData["\"佩奇\" string data"]
    end
    
    Name -->|"points to"| StringData
```

This representation demonstrates why proper memory management is essential - the string data is stored on the heap, which requires proper handling during copying, moving, and destruction.

Sources: [02/03a/e.cpp:4-7](), [02/03a/g.cpp:4-7]()

## Key Memory Management Lessons

The `Pig` struct reinforces several important memory management concepts:

1. **Resource Ownership**: Objects are responsible for managing their resources
2. **RAII Pattern**: Resource Acquisition Is Initialization - resources are acquired during construction and released during destruction
3. **Copy Semantics**: Deep copying creates independent copies of resources
4. **Move Semantics**: Efficiently transfers ownership of resources from temporary objects
5. **Rule of Three/Five**: Guidelines for implementing special member functions

Sources: [02/03a/g.cpp:4-38](), [02/03a/quanjiatong.cpp:1-10]()

## Summary

The `Pig` struct serves as an educational tool throughout the course to demonstrate core memory management concepts in C++. By progressively enhancing the struct from a simple data container to a fully-featured class with proper memory management semantics, students learn how to properly handle resources in C++ applications.

---

# Page: Move Semantics and RAII

# Move Semantics and RAII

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



This document provides a detailed explanation of Move Semantics and Resource Acquisition Is Initialization (RAII) as implemented in the course repository. These modern C++ idioms are essential for writing robust, leak-free, and efficient code, particularly when dealing with resource management.

## Purpose and Scope

Move Semantics and RAII are two of the most important concepts in modern C++ programming:

- **RAII (Resource Acquisition Is Initialization)**: A programming idiom where resource management is tied to object lifetime, ensuring resources are properly released.
- **Move Semantics**: A C++11 feature that allows efficient transfer of resources between objects without expensive deep copies.

This document explains these concepts using code examples from the repository and provides best practices for implementing them in your own code. For related information about memory management, see [Memory Management with the Pig Struct](#2.1).

## RAII: Resource Acquisition Is Initialization

RAII is a C++ programming technique where resource acquisition occurs during object construction and resource release occurs during object destruction. This ensures resources are properly managed even in the presence of exceptions.

```mermaid
graph TD
    subgraph "RAII Pattern"
        A["Constructor"] -->|"Acquires Resource"| B["Object Lifetime"]
        B -->|"Uses Resource"| C["Destructor"]
        C -->|"Releases Resource"| D["Resource Freed"]
    end
```

Sources: [slides/move/main.cpp](), [slides/move/main_resource.cpp](), [slides/move/main_manualres.cpp]()

### Example: IndentGuard Class

The `IndentGuard` class demonstrates RAII by managing code indentation levels:

```mermaid
flowchart TD
    A["IndentGuard Constructor"] -->|"Saves old indent<br>Increases indent"| B["Object exists in scope"]
    B --> C["IndentGuard Destructor"]
    C -->|"Restores old indent"| D["Indentation reverted"]
```

When the `IndentGuard` is created, it increases the indentation level. When it goes out of scope, the destructor automatically restores the previous indentation level:

```cpp
// Constructor acquires the resource (increases indentation)
IndentGuard(std::string &indent_) : indent(indent_) {
    oldIndent = indent;
    indent += "  ";
}

// Destructor releases the resource (restores indentation)
~IndentGuard() {
    indent = oldIndent;
}
```

This pattern is used in the `Codegen::codegen()` method to automatically manage indentation levels within code blocks.

Sources: [slides/move/main.cpp:7-21]()

### Example: Resource Management with Smart Pointers

The course demonstrates RAII using smart pointers to automatically manage memory resources:

```mermaid
graph TD
    subgraph "Resource RAII Management"
        A["Resource Constructor"] -->|"Creates shared_ptr<Self>"| B["Resource Object"]
        B --> C["Resource Destructor"]
        C -->|"Releases ref to Self<br>Last ref triggers cleanup"| D["Memory Freed"]
    end
```

The `Resource` class in `main_resource.cpp` uses `shared_ptr` to manage a memory allocation, ensuring it's properly freed when no longer needed:

```cpp
// Resource class using shared_ptr for RAII
struct Resource {
private:
    struct Self {
        void *p;
        
        Self() {
            puts("分配资源");
            p = malloc(1);
        }
        
        ~Self() {
            puts("释放资源");
            free(p);
        }
    };
    
    shared_ptr<Self> self;
    
public:
    Resource() {
        self = make_shared<Self>();
    }
};
```

Sources: [slides/move/main_resource.cpp:7-48]()

## Move Semantics

Move semantics allow efficient transfer of resources from one object to another without making expensive deep copies, particularly useful for objects that manage non-copyable resources.

### Understanding Move vs. Copy

```mermaid
graph TD
    subgraph "Copy Operation"
        A1["Source Object"] -->|"Duplicates resources"| B1["Destination Object"]
        A1 -->|"Still owns original"| C1["Source after operation"]
    end
    
    subgraph "Move Operation"
        A2["Source Object"] -->|"Transfers ownership"| B2["Destination Object"]
        A2 -->|"Left in valid but<br>unspecified state"| C2["Source after operation"]
    end
```

Sources: [slides/move/main_manualres.cpp](), [02/03a/g.cpp]()

### Manual Resource Move Semantics

The codebase demonstrates explicit implementation of move semantics for resource-owning classes:

```cpp
Resource(Resource &&that) : p(that.p) {
    that.p = nullptr;  // Important: Set source pointer to null
}

Resource(Resource const &) = delete;  // Prevent copying
```

Key points when implementing move semantics for resource-owning classes:

1. Take the source object as rvalue reference (`&&`)
2. Transfer ownership of resources
3. Leave the source in a valid state (typically null)
4. Often best to delete copy operations to prevent accidental copies

Sources: [slides/move/main_manualres.cpp:15-19]()

### The Finally Pattern with Move Semantics

The `Finally` class demonstrates a more complex implementation of move semantics:

```mermaid
flowchart TD
    A["Finally Created"] -->|"Stores cleanup function"| B["Finally Object with valid=true"]
    B -->|"moved-from"| C["Move Constructor/Assignment"]
    C -->|"Transfers callback<br>Sets source.valid=false"| D["New Finally Object"]
    B -->|"goes out of scope"| E["Destructor"]
    E -->|"if valid, calls cleanup"| F["Resource Cleanup"]
```

The class guarantees that a cleanup function is called when the object is destroyed, with proper move semantics to transfer responsibility:

```cpp
Finally(Finally &&that) noexcept 
    : func(std::move(that.func)), valid(that.valid) {
    that.valid = false; // Prevent double-cleanup
}

~Finally() {
    if (valid) {
        func();
    }
}
```

This allows finally objects to be returned from functions and moved between scopes while preserving cleanup semantics.

Sources: [slides/move/main_finally.cpp:8-49]()

## Implementation Guidelines

The codebase provides clear guidelines for implementing RAII and move semantics, which we can extract into best practices.

### Best Practices for Resource-Owning Classes

```mermaid
flowchart TD
    A["Resource-Owning Class?"] -->|"Yes"| B["Implement Robust Destructor"]
    B --> C["Delete Copy Constructor<br>Delete Copy Assignment"]
    C --> D["Decision: Support Moving?"]
    D -->|"Yes"| E["Implement Move Constructor<br>Implement Move Assignment"]
    D -->|"No"| F["Delete Move Constructor<br>Delete Move Assignment"]
    A -->|"No"| G["Use Compiler-Generated<br>Special Functions"]
```

For classes that directly own resources:

1. **Delete the copy operations**: `Class(const Class&) = delete; Class& operator=(const Class&) = delete;`
2. **Either implement or delete move operations**
3. **Always implement a proper destructor to free resources**

Alternatively, use smart pointers to manage resources and let the compiler generate special functions.

Sources: [slides/move/conclude.cpp:4-18]()

### Smart Pointer Alternatives

If a class needs to be copyable or movable but manages resources, use smart pointers:

```cpp
// For unique ownership semantics:
std::unique_ptr<Resource> p = std::make_unique<Resource>();

// For shared ownership semantics:
std::shared_ptr<Resource> q = std::make_shared<Resource>();
```

This allows you to avoid writing custom special member functions in many cases.

Sources: [slides/move/conclude.cpp:20-24](), [slides/move/main_resource.cpp:28-37]()

## Effect of Member Variables on Special Functions

When a class contains members with move-only semantics (like `unique_ptr`), it affects the compiler-generated special functions:

```mermaid
graph TD
    A["Class with unique_ptr member"] -->|"Compiler generates"| B["Deleted Copy Constructor<br>Deleted Copy Assignment"]
    A -->|"Compiler generates"| C["Default Move Constructor<br>Default Move Assignment"]
```

Example:

```cpp
struct C {
    std::unique_ptr<D> m_pD;
    
    // Compiler implicitly generates:
    // C(C const &) = delete;
    // C &operator=(C const &) = delete;
    
    // These remain defaulted:
    // C(C &&) = default;
    // C &operator=(C &&) = default;
};
```

This automatic behavior ensures that objects with move-only members cannot be accidentally copied.

Sources: [02/24/pseudo.cpp:1-12]()

## Non-Resource Classes

For classes that don't directly manage resources, you can use compiler-generated special functions:

```cpp
struct Student {
    std::string name;
    int age;
    std::vector<int> scores;
    std::shared_ptr<Resource> bigHouse;
    
    // All special member functions can be compiler-generated
};
```

Since all members already handle their own resources properly, letting the compiler generate the special functions is often the best approach.

Sources: [slides/move/conclude.cpp:26-34]()

## Implementation Examples

The repository includes various implementations of special member functions in the `Pig` struct examples:

| File | Features Demonstrated |
|------|----------------------|
| `02/03a/e.cpp` | Basic class with default copy semantics |
| `02/03a/f.cpp` | Class with explicit constructor and default copy semantics |
| `02/03a/g.cpp` | Complete implementation of all special functions |
| `02/25/main.cpp` | Copy constructor with logging |

The most complete example is in `g.cpp`, which implements all special member functions:

```cpp
// Default constructor
Pig() {}

// Copy constructor
Pig(Pig const &other)
    : m_name(other.m_name)
    , m_weight(other.m_weight)
{}

// Copy assignment
Pig &operator=(Pig const &other) {
    m_name = other.m_name;
    m_weight = other.m_weight;
    return *this;
}

// Move constructor
Pig(Pig &&other)
    : m_name(std::move(other.m_name))
    , m_weight(std::move(other.m_weight))
{}

// Move assignment
Pig &operator=(Pig &&other) {
    m_name = std::move(other.m_name);
    m_weight = std::move(other.m_weight);
    return *this;
}

// Destructor
~Pig() {}
```

Sources: [02/03a/g.cpp:8-37]()

## Summary

RAII and Move Semantics are fundamental concepts in modern C++ that help write efficient, leak-free code:

1. **RAII** ensures resources are properly managed by tying them to object lifetimes.
2. **Move Semantics** enables efficient transfer of resources between objects.

When implementing these concepts:
- Resource-owning classes should have proper destructors and generally deleted copy operations
- Consider using smart pointers to simplify resource management
- For move-only semantics, implement move operations or use `unique_ptr`
- For classes that don't directly own resources, use compiler-generated special functions

By following these patterns, you can create robust C++ code that efficiently manages resources without leaks.

---

# Page: Design Patterns and Best Practices

# Design Patterns and Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/design/detected.md](slides/design/detected.md)
- [slides/design/dtor.md](slides/design/dtor.md)
- [slides/design/error.md](slides/design/error.md)
- [slides/design/function.md](slides/design/function.md)
- [slides/design/function2.md](slides/design/function2.md)
- [slides/design/game.md](slides/design/game.md)
- [slides/design/newless.md](slides/design/newless.md)
- [slides/design/pmr.md](slides/design/pmr.md)
- [slides/design/signal.md](slides/design/signal.md)
- [slides/design/stltrick.md](slides/design/stltrick.md)
- [slides/design/warning.md](slides/design/warning.md)
- [slides/singleton/CMakeLists.txt](slides/singleton/CMakeLists.txt)
- [slides/singleton/debug.hpp](slides/singleton/debug.hpp)
- [slides/singleton/main.cpp](slides/singleton/main.cpp)
- [slides/test/testv1.cpp](slides/test/testv1.cpp)
- [slides/thread/CMakeLists.txt](slides/thread/CMakeLists.txt)
- [slides/thread/debug.hpp](slides/thread/debug.hpp)
- [slides/undef/CMakeLists.txt](slides/undef/CMakeLists.txt)
- [slides/undef/README.md](slides/undef/README.md)
- [slides/undef/classic_repro_clang.cpp](slides/undef/classic_repro_clang.cpp)
- [slides/undef/main.cpp](slides/undef/main.cpp)
- [slides/warnings/CMakeLists.txt](slides/warnings/CMakeLists.txt)
- [slides/warnings/README.md](slides/warnings/README.md)
- [slides/warnings/func.cpp](slides/warnings/func.cpp)
- [slides/warnings/func.h](slides/warnings/func.h)
- [slides/warnings/main.cpp](slides/warnings/main.cpp)

</details>



This page documents the various design patterns demonstrated in the repository and C++ best practices used throughout the codebase. For information about specific memory management techniques with the Pig struct, see [Memory Management with the Pig Struct](#2.1). For detailed implementation of move semantics, see [Move Semantics and RAII](#2.2).

## Purpose and Scope

This document covers the key design patterns, programming idioms, and best practices employed in the codebase to create maintainable, efficient, and safe C++ software. It focuses on:

- Modern C++ design patterns
- Memory management approaches
- Safe coding practices
- Recommended C++ idioms
- Compiler warning configuration
- Undefined behavior prevention techniques

## Modern Memory Management Practices

Modern C++ emphasizes safe, automatic memory management through smart pointers and containers, eliminating the need for manual memory allocation and deallocation.

### Replacement of Raw Pointers

The codebase follows the principle of "modern C++ from refusal of new starts":

```mermaid
flowchart LR
    rawptr["Raw Pointers\nnew/delete"] -->|"Replace with"| smartptr["Smart Pointers\nshared_ptr/unique_ptr"]
    manual["Manual Arrays\nnew[] / delete[]"] -->|"Replace with"| container["Container Classes\nvector/string/array"]
```

- Use `std::shared_ptr` for shared ownership
- Use `std::unique_ptr` for exclusive ownership
- Prefer `std::make_shared` and `std::make_unique` over direct `new`
- Use containers like `std::vector` instead of manual array allocation

Sources: [slides/design/newless.md:1-16](), [slides/design/newless.md:88-139]()

### Smart Pointer Usage Patterns

The codebase includes these smart pointer usage patterns:

| Scenario | Solution | Notes |
|----------|----------|-------|
| Dynamic memory buffer | `vector<char>` | Use `data()` for C-API compatibility |
| Single object allocation | `make_shared<T>()` | Recommended for most cases |
| Performance-critical object | `make_unique<T>()` | When single ownership is needed |
| Object arrays | `vector<T>` | Never use `shared_ptr<T[]>` |

Sources: [slides/design/newless.md:17-75]()

## Modern C++ Idioms

### Aggregate Initialization

The codebase uses modern aggregate initialization for cleaner code:

```mermaid
flowchart LR
    subgraph "C++98"
    oldctor["Constructor\nwith parameters"]
    end
    subgraph "C++11"
    brace["Brace initialization\n{}"]
    end
    subgraph "C++20"
    design["Designated initializers\n.name = value"]
    end
    oldctor --> brace --> design
```

Modern C++ prefers direct brace initialization for simple structures:

```cpp
// Preferred (C++11)
struct Student {
    string name;
    int age;
    int id = 9999;  // Default value
};
Student s{"John", 20};  // id uses default value

// Even better (C++20)
Student s{.name = "John", .id = 123, .age = 20};
```

Sources: [slides/design/stltrick.md:26-94]()

### Container Access Best Practices

The codebase promotes these container access patterns:

| Operation | Avoid | Prefer | Reason |
|-----------|-------|--------|--------|
| Map access | `map[key]` | `map.at(key)` | Throws exception for missing keys |
| Map insertion | `insert()` | `insert_or_assign()` | Clear intent for replacement |
| Vector removal | Direct `erase()` | `erase(remove(...))` | Erase-remove idiom |
| Output streams | `<< endl` | `<< '\n'` | Avoids redundant flush |
| Container iteration | Raw for-loop | Range-based for | Cleaner and safer |

Sources: [slides/design/stltrick.md:95-140](), [slides/design/stltrick.md:175-218](), [slides/design/stltrick.md:254-309]()

## Design Patterns Implementation

### Singleton Pattern

The Singleton pattern ensures a class has only one instance with a global point of access:

```mermaid
classDiagram
    class Singleton {
        -static Singleton instance
        -Singleton()
        +static getInstance() Singleton
        +operation()
    }
    
    class LazyInitSingleton {
        -LazyInitSingleton()
        +static getInstance() LazyInitSingleton
        +operation()
    }
    
    note for Singleton "Eager Initialization"
    note for LazyInitSingleton "Lazy Initialization"
```

The codebase implements two primary Singleton approaches:

1. Eager initialization with static instance member:
```cpp
struct Game {
    inline static Game instance;  // C++17 inline static
    void update() { /* ... */ }
};
// Usage: Game::instance.update();
```

2. Lazy initialization with function static:
```cpp
struct Game {
    static Game& getGame() {
        static Game game;  // Created on first call
        return game;
    }
};
// Usage: Game::getGame().update();
```

The implementation in `singleton/main.cpp` demonstrates the lazy initialization approach.

Sources: [slides/singleton/main.cpp:5-28](), [slides/design/game.md:13-123]()

### CRTP (Curiously Recurring Template Pattern)

CRTP enables compile-time polymorphism by having a derived class inherit from a template specialized with the derived class itself:

```mermaid
classDiagram
    class Base~T~ {
        +derived() T*
        +interfaceMethod()
    }
    class Derived {
        +implementationMethod()
    }
    Derived --|> Base~Derived~ : "inherits(self as template)"
    
    note for Base~T~ "Static cast to derived type"
    note for Derived "Provides implementation"
```

Implementation pattern:
```cpp
template <class Derived>
struct Base {
    void interfaceMethod() {
        // Cast to derived type and call its implementation
        static_cast<Derived*>(this)->implementationMethod();
    }
};

struct Derived : Base<Derived> {
    void implementationMethod() {
        // Specific implementation
    }
};
```

This pattern is used in the codebase for static polymorphism where virtual functions would introduce overhead, such as in the implementation of the Prototype pattern's `clone()` method and in the test framework.

Sources: [slides/design/game.md:482-546](), [slides/test/testv1.cpp:10-22]()

### Component Pattern

The Component pattern enables object composition with flexible configurations:

```mermaid
classDiagram
    class Component {
        <<interface>>
        +update(GameObject*)
        +~Component()
    }
    class GameObject {
        +vector~Component*~ components
        +add(Component*)
        +getComponent~T~() T*
        +update()
    }
    class MovableComponent {
        +position
        +velocity
        +update(GameObject*)
    }
    class LivingBeingComponent {
        +ageLeft
        +update(GameObject*)
    }
    GameObject o-- Component : contains
    MovableComponent --|> Component : implements
    LivingBeingComponent --|> Component : implements
```

The codebase implements this pattern to:
- Allow dynamic composition of game objects
- Support adding/removing components at runtime
- Enable component communication through the parent GameObject
- Provide type-safe component retrieval with `getComponent<T>()`

Sources: [slides/design/game.md:547-790]()

## Code Safety Practices

### Compiler Warning Configuration

The codebase uses extensive compiler warnings to catch potential issues early:

```mermaid
flowchart TB
    warnings["Compiler Warnings"] --> categories{"Warning Categories"}
    categories --> conversion["Conversion Issues\n-Wconversion\n-Wsign-conversion"]
    categories --> undef["Undefined Behavior\n-Wuninitialized\n-Wreturn-type"]
    categories --> memory["Memory Safety\n-Wdelete-non-virtual-dtor"]
    categories --> oop["OOP Best Practices\n-Wsuggest-override"]
    categories --> unused["Unused Code\n-Wunused"]
```

Key warning flags configured in the codebase:
- `-Wall -Wextra -Weffc++`: Core warning sets
- `-Werror=return-type`: Error on missing return statements
- `-Wconversion -Wsign-compare`: Catch potentially unsafe type conversions
- `-Wsuggest-override`: Ensure proper use of override keyword
- `-Wdelete-non-virtual-dtor`: Catch memory leaks from non-virtual destructors

Sources: [slides/warnings/CMakeLists.txt:8-95](), [slides/warnings/README.md:1-12]()

### Undefined Behavior Prevention

The codebase includes specific practices to prevent common undefined behaviors:

```mermaid
flowchart TB
    undef["Undefined Behavior Categories"] --> pointers["Pointer Issues"]
    undef --> memory["Memory Lifecycle"]
    undef --> arithmetic["Arithmetic Operations"]
    undef --> thread["Thread Safety"]
    
    pointers --> null["Null pointer dereference"]
    pointers --> align["Alignment issues"]
    pointers --> end["End iterator access"]
    
    memory --> uaf["Use-after-free"]
    memory --> uninit["Uninitialized variables"]
    memory --> allocation["Mismatched allocation/deallocation"]
    
    arithmetic --> overflow["Signed integer overflow"]
    arithmetic --> divzero["Division by zero"]
    arithmetic --> shift["Invalid shift operations"]
    
    thread --> race["Data races"]
    thread --> deadlock["Deadlocks"]
```

Key safety practices from the codebase:
- Performing null pointer checks before dereferencing
- Using properly aligned memory for objects
- Ensuring variables are initialized before use
- Matching allocation/deallocation methods (new/delete, new[]/delete[])
- Checking for integer overflow, division by zero, and invalid shifts
- Using appropriate mutex locking patterns to prevent deadlocks

A comprehensive catalog of undefined behaviors and their prevention techniques is documented in the codebase.

Sources: [slides/undef/README.md:46-840]()

## Error Handling Strategies

Modern error handling techniques in the codebase include:

```mermaid
flowchart LR
    error["Error Handling"] --> exceptions["Exceptions"]
    error --> optional["std::optional"]
    error --> errcode["Error codes"]
    
    exceptions --> trycatch["try/catch blocks"]
    optional --> nullable["Nullable return values"]
    errcode --> stderror["std::error_code"]
```

The codebase implements try-catch blocks for exception handling:

```cpp
try {
    // Operations that might throw
} catch (exception const &e) {
    cout << "Exception: " << e.what() << '\n';
} catch (...) {
    cout << "Unknown exception type\n";
}
```

Sources: [slides/design/error.md:1-11]()

## Lambda Function Best Practices

The codebase demonstrates effective use of lambda functions:

| Pattern | Description | Example Use Case |
|---------|-------------|------------------|
| Immediate invocation | `[&]{ /*code*/ }()` | Limiting return scope |
| Captured variables | `[i=0]() mutable {...}` | Tracking state |
| Reference capture | `[&value]() {...}` | Modifying outer variables |
| Code reuse | `auto process = [&]{...}` | Extracting repetitive operations |

Lambda functions are favored over function objects for concise, localized functionality.

Sources: [slides/design/stltrick.md:400-473]()

## Summary

The design patterns and best practices implemented in this codebase emphasize:

1. **Memory Safety**: Using smart pointers and containers to prevent memory leaks
2. **Modern C++ Features**: Utilizing C++11/14/17/20 features for cleaner, safer code
3. **Design Patterns**: Implementing established patterns like Singleton, CRTP, and Component
4. **Code Safety**: Catching potential issues early with compiler warnings and UB prevention
5. **Error Handling**: Using appropriate exception handling and return value techniques

By following these practices, the codebase achieves better maintainability, safety, and performance.

---

# Page: Concurrency and Atomic Operations

# Concurrency and Atomic Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [05/00_time/01/main.cpp](05/00_time/01/main.cpp)
- [05/00_time/03/CMakeLists.txt](05/00_time/03/CMakeLists.txt)
- [05/00_time/03/main.cpp](05/00_time/03/main.cpp)
- [05/00_time/03/run.sh](05/00_time/03/run.sh)
- [05/07_atomic/06/main.cpp](05/07_atomic/06/main.cpp)
- [05/07_atomic/07/main.cpp](05/07_atomic/07/main.cpp)
- [05/07_atomic/08/CMakeLists.txt](05/07_atomic/08/CMakeLists.txt)
- [05/07_atomic/08/main.cpp](05/07_atomic/08/main.cpp)
- [05/07_atomic/08/run.sh](05/07_atomic/08/run.sh)
- [05/07_atomic/09/pseudo.cpp](05/07_atomic/09/pseudo.cpp)
- [05/slides.pptx](05/slides.pptx)
- [slides/atomic/CMakeLists.txt](slides/atomic/CMakeLists.txt)
- [slides/atomic/armshell.sh](slides/atomic/armshell.sh)
- [slides/atomic/example.cpp](slides/atomic/example.cpp)
- [slides/atomic/fetch_add.cpp](slides/atomic/fetch_add.cpp)
- [slides/atomic/introduction.cpp](slides/atomic/introduction.cpp)
- [slides/atomic/main.cpp](slides/atomic/main.cpp)
- [slides/atomic/memory_order.cpp](slides/atomic/memory_order.cpp)
- [slides/atomic/mtpool.hpp](slides/atomic/mtpool.hpp)
- [slides/atomic/protect_other.cpp](slides/atomic/protect_other.cpp)
- [slides/atomic/run.sh](slides/atomic/run.sh)
- [slides/bench/main.cpp](slides/bench/main.cpp)

</details>



This page documents the concurrency and atomic operations concepts covered in the course, focusing on how modern C++ enables safe multithreaded programming. It explains atomic operations, memory ordering models, and synchronization techniques used throughout the codebase.

For details about the testing framework used to demonstrate these concepts, see [MTTest Framework](#3.1). For implementation of specific synchronization primitives, see [Thread Synchronization Primitives](#3.2).

## Fundamentals of Atomic Operations

Atomic operations are operations that complete in a single step relative to other threads. They are fundamental building blocks for creating thread-safe code without using locks. The C++ Standard Library provides atomic types through the `<atomic>` header.

```mermaid
graph TD
    A["Atomic Operations"] --> B["Atomicity"]
    A --> C["Memory Ordering"]
    B --> D["Indivisible Operations"]
    B --> E["No Race Conditions"]
    C --> F["seq_cst (Sequential Consistency)"]
    C --> G["acq_rel (Acquire-Release)"]
    C --> H["relaxed (Relaxed Ordering)"]
```

Without proper synchronization, threads accessing shared data can lead to race conditions, as demonstrated in the fetch_add example:

Sources:
- [slides/atomic/fetch_add.cpp:3-17]()
- [slides/atomic/introduction.cpp]()

## Memory Ordering Models

C++ provides several memory ordering models that define the constraints on memory operations:

### Sequential Consistency (seq_cst)

The strongest and most intuitive model where all operations appear to execute in program order across all threads. This is the default model but has the highest performance cost.

```cpp
// All memory operations are synchronized across threads
ready.store(1, std::memory_order_seq_cst);
while (ready.load(std::memory_order_seq_cst) == 0);
```

### Acquire-Release Semantics

A middle ground that establishes synchronizes-with relationships:
- `release`: All previous writes by the thread are visible to threads that acquire the same variable
- `acquire`: All subsequent reads will see writes released by other threads

```cpp
// Thread 1 releases (publishes) data
data = 42;
ready.store(1, std::memory_order_release);

// Thread 2 acquires and can see the released data
while (ready.load(std::memory_order_acquire) == 0);
result = data;  // Safe, guaranteed to see 42
```

### Relaxed Ordering

The weakest model providing only atomicity without ordering guarantees, offering best performance but requiring careful use:

```cpp
// No memory ordering guarantees, only atomicity
counter.fetch_add(1, std::memory_order_relaxed);
```

Sources:
- [slides/atomic/memory_order.cpp]()
- [slides/atomic/protect_other.cpp:25-118]()

## Thread Synchronization with Atomic Operations

The codebase demonstrates several thread synchronization techniques using atomic operations:

```mermaid
sequenceDiagram
    participant T1 as "Thread 1"
    participant Memory as "Memory"
    participant T2 as "Thread 2"
    
    T1->>Memory: data = 42 (non-atomic)
    T1->>Memory: flag.store(1, release)
    Note over Memory: Release creates happens-before relationship
    T2->>Memory: while (flag.load(acquire) == 0);
    Note over Memory: Acquire synchronizes-with release
    T2->>Memory: Read data (guaranteed to see 42)
```

Sources:
- [slides/atomic/main.cpp:48-133]()
- [slides/atomic/protect_other.cpp:64-82]()

## Barriers and Synchronization Points

Barriers ensure all threads reach a certain point before any can proceed further:

### Standard Library Barrier

C++20 introduced `std::barrier` for synchronizing multiple threads:

```mermaid
graph LR
    A["Thread 0"] -->|"arrive_and_wait()"| D["std::barrier"]
    B["Thread 1"] -->|"arrive_and_wait()"| D
    C["Thread 2"] -->|"arrive_and_wait()"| D
    D -->|"release when all arrive"| E["Threads continue"]
```

### Custom Spin Barrier Implementation

The course implements a custom spin barrier using atomic operations:

```mermaid
graph TD
    A["MySpinBarrier"] --> B["counter.fetch_sub(1)"]
    B -->|"returns 1"| C["Last thread"]
    B -->|"returns > 1"| D["Not last thread"]
    C --> E["Reset counter"]
    C --> F["Increment step (release)"]
    D --> G["Wait for step change (acquire)"]
    F --> H["All threads continue"]
    G --> H
```

Sources:
- [slides/atomic/main.cpp:21-46]()
- [slides/atomic/main.cpp:141-193]()

## Common Atomic Operations

### Atomic Read-Modify-Write Operations

These operations perform a read and a write as a single indivisible unit:

| Operation | Description | Example |
|-----------|-------------|---------|
| `fetch_add` | Atomically adds a value and returns old value | `counter.fetch_add(1)` |
| `fetch_sub` | Atomically subtracts a value and returns old value | `counter.fetch_sub(1)` |
| `exchange` | Atomically replaces value and returns old value | `counter.exchange(new_value)` |
| `compare_exchange_strong` | Atomically compares and conditionally exchanges | `counter.compare_exchange_strong(expected, desired)` |

Sources:
- [slides/atomic/fetch_add.cpp:19-49]()
- [05/07_atomic/07/main.cpp]()
- [05/07_atomic/08/main.cpp]()

### Race Condition Examples

The codebase demonstrates how race conditions occur and how to avoid them:

```mermaid
sequenceDiagram
    participant T1 as "Thread 1"
    participant Memory as "Memory"
    participant T2 as "Thread 2"
    
    Note over T1, T2: Race Condition
    T1->>Memory: Read data (0)
    T2->>Memory: Read data (0)
    T1->>Memory: Write data+1 (1)
    T2->>Memory: Write data+1 (1)
    Note over Memory: Expected: 2, Actual: 1
    
    Note over T1, T2: Atomic Solution
    T1->>Memory: data.fetch_add(1) → 0→1
    T2->>Memory: data.fetch_add(1) → 1→2
    Note over Memory: Expected: 2, Actual: 2
```

Sources:
- [slides/atomic/fetch_add.cpp:3-65]()

## MTTest Framework for Atomic Testing

The MTTest framework is used throughout the course to test multithreaded behavior:

```mermaid
graph TD
    A["MTTest::runTest<TestClass>"] --> B["Create MTTestPool"]
    B --> C["Launch test threads"]
    C --> D["Run TestClass::entry<N>() methods"]
    D --> E["Collect and display results"]
    
    F["TestClass"] --> G["entry<0>()"]
    F --> H["entry<1>()"]
    F --> I["entry<2>()"]
    F --> J["teardown()"]
```

The framework creates multiple threads that execute different entry points in the test class, allowing the demonstration of concurrency behaviors and race conditions.

Sources:
- [slides/atomic/mtpool.hpp:76-290]()
- [slides/atomic/main.cpp:237-246]()

## Practical Applications

### Thread-Safe Counters

Atomic variables can be used to create thread-safe counters for allocation and coordination:

```cpp
// Thread-safe allocation of indices in an array
int index = counter.fetch_add(1);
data[index] = value;
```

Sources:
- [05/07_atomic/06/main.cpp:10-30]()

### Protecting Non-Atomic Data

Atomic variables can protect access to non-atomic data through proper memory ordering:

```cpp
// Thread 1
data = 42;             // Non-atomic data
flag.store(1, release); // Atomic flag with release ordering

// Thread 2
while (!flag.load(acquire)); // Wait with acquire ordering
use(data);                   // Safe to access non-atomic data
```

Sources:
- [slides/atomic/protect_other.cpp:64-82]()

## Best Practices

1. **Use appropriate memory ordering**: Choose the weakest memory ordering that satisfies your requirements to maximize performance.

2. **Avoid common pitfalls**:
   - Don't use atomic variables like regular variables (`data = data + 1` vs. `data.fetch_add(1)`)
   - Remember that relaxed ordering doesn't provide any synchronization guarantees

3. **Test thoroughly**: Use the MTTest framework to verify concurrent behavior in different scenarios.

4. **Consider performance implications**: Stronger memory ordering models have higher performance costs.

Sources:
- [slides/atomic/fetch_add.cpp:51-65]()
- [slides/atomic/protect_other.cpp:1-22]()

## Conclusion

Understanding atomic operations and memory ordering is essential for writing correct and efficient concurrent code. The course provides comprehensive examples and a testing framework to explore these concepts in practice.

For lock-free data structures built on these concepts, see [Lock-free Data Structures](#3.3).

---

# Page: MTTest Framework

# MTTest Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/atomic/CMakeLists.txt](slides/atomic/CMakeLists.txt)
- [slides/atomic/armshell.sh](slides/atomic/armshell.sh)
- [slides/atomic/example.cpp](slides/atomic/example.cpp)
- [slides/atomic/fetch_add.cpp](slides/atomic/fetch_add.cpp)
- [slides/atomic/introduction.cpp](slides/atomic/introduction.cpp)
- [slides/atomic/main.cpp](slides/atomic/main.cpp)
- [slides/atomic/memory_order.cpp](slides/atomic/memory_order.cpp)
- [slides/atomic/mtpool.hpp](slides/atomic/mtpool.hpp)
- [slides/atomic/protect_other.cpp](slides/atomic/protect_other.cpp)
- [slides/atomic/run.sh](slides/atomic/run.sh)
- [slides/bench/main.cpp](slides/bench/main.cpp)

</details>



The MTTest Framework is a specialized testing infrastructure designed for multithreaded code testing with a focus on atomic operations and thread synchronization. It provides a controlled environment for exercising concurrent code patterns and visualizing the effects of different memory ordering models.

## Purpose and Scope

This document covers the MTTest Framework's architecture, usage, and key components for testing thread synchronization, atomic operations, and memory ordering. For information about general testing or performance benchmarking, see [Testing and Experimentation](#8).

Sources: [slides/atomic/mtpool.hpp:76-290](), [slides/atomic/main.cpp:237-245]()

## Framework Architecture

MTTest provides a structured way to create multithreaded test scenarios where different threads execute specific functions in parallel, with results collected and analyzed statistically.

```mermaid
classDiagram
    class "MTTest" {
        +static Result result
        +runTest()
        -setupThreadLocal()
        -onSetup()
        -onTeardown()
        -resetState()
        -numEntries()
        -testName()
    }
    
    class "MTTestImpl" {
        -TestClass m_testClass
        +setupThreadLocal()
        +onSetup()
        +onTeardown()
        +resetState()
        +numEntries()
        +testName()
    }
    
    class "MTTestPool" {
        -threads
        -barrier
        -repeats
        -testData
        -statistics
        +joinAll()
        +showStatistics()
        -testThread()
        -statisticThread()
    }
    
    class "SpinBarrier" {
        -m_top_waiting
        -m_num_waiting
        -m_sync_flip
        +arrive_and_wait()
    }
    
    class "MTIndex" {
    }
    
    "MTTest" <|-- "MTTestImpl"
    "MTTest" --> "MTTestPool" : creates
    "MTTestPool" --> "SpinBarrier" : uses
    "MTTestImpl" ..> "MTIndex" : uses
```

Sources: [slides/atomic/mtpool.hpp:76-290]()

## Core Components

### MTTest Base Class

The `MTTest` abstract base class provides the foundation for multithreaded testing:

- **Static Result Variable**: Stores test outcomes accessible from all threads
- **Virtual Methods**: Define test setup, execution, and teardown interfaces
- **Test Implementation**: Through templated `MTTestImpl` that wraps user test classes

```mermaid
flowchart TD
    A["User Test Class"] -->|"inherited by"| B["MTTestImpl&lt;TestClass&gt;"]
    B -->|"inherits from"| C["MTTest"]
    C -->|"creates"| D["MTTestPool"]
    D -->|"spawns"| E["Test Threads"]
    D -->|"spawns"| F["Statistics Thread"]
    E -->|"execute"| G["TestClass::entry() methods"]
    F -->|"collects"| H["Test Results"]
```

Sources: [slides/atomic/mtpool.hpp:76-194]()

### Thread Indexing

MTTest uses compile-time indices to differentiate between thread entry points:

- `MTIndex<N>`: Template parameter identifying specific thread functions
- `MTRangeIndex<Begin, End>`: Allows defining entry points for a range of thread indices
- Type-safe approach ensuring compile-time validation of thread indices

Sources: [slides/atomic/mtpool.hpp:63-74]()

### SpinBarrier Synchronization

The framework includes a lightweight spin barrier implementation for thread synchronization:

- Atomic counter to track arriving threads
- Memory barriers to ensure proper synchronization
- Optimized for test cases with atomic operations

Sources: [slides/atomic/mtpool.hpp:20-61]()

## Test Structure and Lifecycle

### Test Class Definition

A test class in MTTest follows this pattern:

1. Define member variables for test state
2. Implement `entry(MTIndex<N>)` methods for each thread
3. Optionally implement `setup()` and `teardown()` methods

```
Test Class Structure
┌───────────────────────────────┐
│ class TestExample {           │
│   // shared state             │
│   data members                │
│                               │
│   // thread-specific code     │
│   void entry(MTIndex<0>) { }  │
│   void entry(MTIndex<1>) { }  │
│   void entry(MTIndex<2>) { }  │
│                               │
│   // optional lifecycle hooks │
│   void setup() { }            │
│   void teardown() { }         │
│ }                             │
└───────────────────────────────┘
```

Sources: [slides/atomic/main.cpp:4-46](), [slides/atomic/main.cpp:168-193]()

### Test Execution Flow

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant Pool as "MTTestPool"
    participant Test as "Test Class"
    participant T0 as "Thread 0"
    participant T1 as "Thread 1"
    participant Stat as "Statistics Thread"
    
    Main->>Pool: runTest<TestClass>()
    Pool->>Test: new TestClass()
    Pool->>T0: create thread
    Pool->>T1: create thread
    Pool->>Stat: create thread
    
    Stat->>Test: onSetup()
    
    loop For each repetition
        T0->>Test: entry(MTIndex<0>)
        T1->>Test: entry(MTIndex<1>)
        
        T0->>Pool: barrier.arrive_and_wait()
        T1->>Pool: barrier.arrive_and_wait()
        Stat->>Pool: barrier.arrive_and_wait()
        
        Stat->>Test: onTeardown()
        Stat->>Pool: Record result
        Stat->>Test: resetState()
        
        T0->>Pool: barrier.arrive_and_wait()
        T1->>Pool: barrier.arrive_and_wait()
        Stat->>Pool: barrier.arrive_and_wait()
    end
    
    Pool->>Main: showStatistics()
```

Sources: [slides/atomic/mtpool.hpp:195-281](), [slides/atomic/mtpool.hpp:283-289]()

## Testing Types

### Thread Coordination Tests

MTTest supports various thread coordination mechanisms:

| Test Type | Description | Example |
|-----------|-------------|---------|
| No Barrier | Threads run without explicit synchronization | `TestNoBarrier` |
| Standard Barrier | Uses C++20 `std::barrier` | `TestStdBarrier` |
| Atomic Spin Barrier | Custom barrier using atomic operations | `TestSpinBarrier` |
| Sequential Consistency | Uses `memory_order_seq_cst` for synchronization | `TestAtomicSeqCst` |
| Relaxed Memory Ordering | Uses `memory_order_relaxed` | `TestAtomicRelaxed` |
| Acquire-Release Semantics | Uses `memory_order_acquire` and `memory_order_release` | `TestAtomicAcqRel` |

Sources: [slides/atomic/main.cpp:4-193]()

### Memory Ordering Tests

MTTest specializes in testing different memory ordering models:

```mermaid
flowchart TD
    subgraph "Memory Ordering Models"
        A["No Synchronization"]
        B["Relaxed Ordering"]
        C["Acquire-Release Semantics"]
        D["Sequential Consistency"]
    end
    
    subgraph "Test Implementation"
        E["TestRelaxed"]
        F["TestAcquireRelease"]
        G["TestSeqCst"]
    end
    
    B -->|"implemented by"| E
    C -->|"implemented by"| F
    D -->|"implemented by"| G
```

Sources: [slides/atomic/memory_order.cpp:3-92](), [slides/atomic/protect_other.cpp:25-118]()

## Usage Examples

### Basic Test Structure

```mermaid
flowchart TD
    A["Define Test Class with Entry Points"] -->|"For each thread"| B["Implement entry(MTIndex&lt;N&gt;)"]
    B --> C["Set MTTest::result in an entry or teardown"]
    C --> D["Call MTTest::runTest&lt;TestClass&gt;()"]
    D --> E["Analyze Test Results"]
```

The simplest test might look like:

```
struct SimpleTest {
    int data;
    
    void entry(MTIndex<0>) {
        data = 42;
    }
    
    void entry(MTIndex<1>) {
        MTTest::result = data;
    }
};

// Usage: MTTest::runTest<SimpleTest>();
```

Sources: [slides/atomic/example.cpp:4-22]()

### Thread Synchronization Examples

The framework provides multiple examples of thread synchronization methods:

1. **Atomic Counter**:
   - Uses an atomic counter incremented by multiple threads
   - Tests atomic fetch_add operations with different memory orderings

2. **Barriers**:
   - Standard `std::barrier` for synchronization points
   - Custom SpinBarrier implementation
   - Multiple barrier synchronization points in a single test

3. **Memory Ordering Patterns**:
   - Producer-consumer pattern
   - Flag-based synchronization
   - Different memory ordering combinations

Sources: [slides/atomic/main.cpp:48-193](), [slides/atomic/fetch_add.cpp:3-65]()

## Implementation Details

### Thread Management

MTTest creates one thread per test entry point plus a statistics thread:

- Threads are bound to specific CPU cores to ensure true parallelism
- A SpinBarrier synchronizes all threads at key points
- Test results are collected by the statistics thread

Sources: [slides/atomic/mtpool.hpp:195-281]()

### Results Collection

Results are displayed as a frequency distribution:

- Each possible outcome and its occurrence count
- Multiple test runs (default 100,000) to expose race conditions
- Statistics thread handles collection and reporting

Sources: [slides/atomic/mtpool.hpp:191-193](), [slides/atomic/mtpool.hpp:223-226]()

## Integration with Build System

The framework is integrated with CMake for easy building:

- Each test file becomes its own executable
- Standard C++20 support required
- Shell scripts for running on different architectures

Sources: [slides/atomic/CMakeLists.txt:1-16](), [slides/atomic/run.sh:1-101]()

---

# Page: Thread Synchronization Primitives

# Thread Synchronization Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/atomic/CMakeLists.txt](slides/atomic/CMakeLists.txt)
- [slides/atomic/armshell.sh](slides/atomic/armshell.sh)
- [slides/atomic/compare_and_swap.cpp](slides/atomic/compare_and_swap.cpp)
- [slides/atomic/concurrent_list.hpp](slides/atomic/concurrent_list.hpp)
- [slides/atomic/example.cpp](slides/atomic/example.cpp)
- [slides/atomic/fetch_add.cpp](slides/atomic/fetch_add.cpp)
- [slides/atomic/fetch_add_release.cpp](slides/atomic/fetch_add_release.cpp)
- [slides/atomic/introduction.cpp](slides/atomic/introduction.cpp)
- [slides/atomic/list_teardown_pop.cpp](slides/atomic/list_teardown_pop.cpp)
- [slides/atomic/list_teardown_pop_wait.cpp](slides/atomic/list_teardown_pop_wait.cpp)
- [slides/atomic/list_teardown_size.cpp](slides/atomic/list_teardown_size.cpp)
- [slides/atomic/main.cpp](slides/atomic/main.cpp)
- [slides/atomic/memory_order.cpp](slides/atomic/memory_order.cpp)
- [slides/atomic/mtpool.hpp](slides/atomic/mtpool.hpp)
- [slides/atomic/protect_other.cpp](slides/atomic/protect_other.cpp)
- [slides/atomic/run.sh](slides/atomic/run.sh)
- [slides/atomic/spin_barrier.cpp](slides/atomic/spin_barrier.cpp)
- [slides/atomic/spin_mutex.cpp](slides/atomic/spin_mutex.cpp)
- [slides/atomic/spin_mutex.hpp](slides/atomic/spin_mutex.hpp)
- [slides/atomic/spin_mutex_2.cpp](slides/atomic/spin_mutex_2.cpp)
- [slides/bench/main.cpp](slides/bench/main.cpp)
- [slides/thread/exam_counter.cpp](slides/thread/exam_counter.cpp)
- [slides/thread/exam_message_sync.cpp](slides/thread/exam_message_sync.cpp)
- [slides/thread/exam_msg_final_sync.cpp](slides/thread/exam_msg_final_sync.cpp)
- [slides/thread/exam_snake_getchar.cpp](slides/thread/exam_snake_getchar.cpp)
- [slides/thread/main.cpp](slides/thread/main.cpp)
- [slides/thread/mtqueue.hpp](slides/thread/mtqueue.hpp)

</details>



## Purpose and Scope

This document provides detailed information about thread synchronization primitives used in the parallel programming course repository. It covers various mechanisms for coordinating multiple threads, including barriers, mutexes, atomic variables, and message passing. For information about lock-free data structures built on these primitives, see [Lock-free Data Structures](#3.3).

## Introduction to Synchronization Primitives

Thread synchronization primitives are essential tools for coordinating the execution of multiple threads in a concurrent environment. They help prevent race conditions, ensure proper ordering of operations, and facilitate communication between threads.

The codebase implements and demonstrates several categories of synchronization primitives:

1. **Barrier Synchronization**: Mechanisms that make threads wait until a specified number of threads have reached a synchronization point
2. **Mutex-based Synchronization**: Tools that ensure exclusive access to shared resources
3. **Atomic Operations**: Operations that execute without interruption from other threads
4. **Message Passing**: Mechanisms for threads to communicate by passing data

### Synchronization Primitive Hierarchy

```mermaid
graph TD
    subgraph "Thread Synchronization Primitives"
        SP["Synchronization Primitives"]
        
        Barriers["Barriers"]
        Mutexes["Mutexes"]
        AtomicOps["Atomic Operations"]
        MsgPassing["Message Passing"]
        
        SP --> Barriers
        SP --> Mutexes
        SP --> AtomicOps
        SP --> MsgPassing
        
        StdBarrier["std::barrier"]
        SpinBarrier["SpinBarrier"]
        MySpinBarrier["MySpinBarrier"]
        
        StdMutex["std::mutex"]
        SpinMutex["SpinMutex"]
        
        AtomicVar["std::atomic<T>"]
        MemOrder["Memory Ordering"]
        CAS["Compare-and-Swap"]
        
        MtQueue["mt_queue<T>"]
        CondVar["std::condition_variable"]
        
        Barriers --> StdBarrier
        Barriers --> SpinBarrier
        Barriers --> MySpinBarrier
        
        Mutexes --> StdMutex
        Mutexes --> SpinMutex
        
        AtomicOps --> AtomicVar
        AtomicOps --> MemOrder
        AtomicOps --> CAS
        
        MsgPassing --> MtQueue
        MsgPassing --> CondVar
    end
```

Sources:
- [slides/atomic/main.cpp:21-193]()
- [slides/atomic/mtpool.hpp:20-61]()
- [slides/atomic/spin_mutex.cpp:40-133]()
- [slides/thread/mtqueue.hpp:8-106]()

## Barrier Synchronization

Barriers are synchronization primitives that prevent threads from proceeding past a certain point until a specified number of threads have reached that point. The codebase implements and demonstrates several barrier mechanisms.

### Barrier Implementations

#### 1. Standard Library Barrier (`std::barrier`)

The C++20 standard library includes a `std::barrier` class that provides barrier synchronization:

```mermaid
sequenceDiagram
    participant T1 as "Thread 1"
    participant T2 as "Thread 2"
    participant T3 as "Thread 3"
    participant B as "std::barrier<>(3)"
    
    Note over T1,T3: Each thread performs its work
    T1->>B: arrive_and_wait()
    Note over T1: Blocks
    T2->>B: arrive_and_wait()
    Note over T2: Blocks
    T3->>B: arrive_and_wait()
    Note over T3: Last to arrive
    B->>T1: Unblock
    B->>T2: Unblock
    B->>T3: Continue
    Note over T1,T3: All threads continue past barrier
```

Example usage from the codebase:

```cpp
struct TestStdBarrier {
    std::barrier<> b{3};
    int data0;
    int data1;

    void entry(MTIndex<0>) {
        data0 = 42;
        // barrier
        b.arrive_and_wait();
        // barrier
    }

    void entry(MTIndex<1>) {
        data1 = 24;
        // barrier
        b.arrive_and_wait();
        // barrier
    }

    void entry(MTIndex<2>) {
        // barrier
        b.arrive_and_wait();
        // barrier
        MTTest::result = data0 + data1;
    }
};
```

#### 2. Custom Spin Barrier (`SpinBarrier`)

The codebase includes a custom `SpinBarrier` implementation that uses atomic operations and spin-waiting:

```mermaid
classDiagram
    class SpinBarrier {
        +explicit SpinBarrier(size_t n)
        +bool arrive_and_wait()
        -uint32_t m_top_waiting
        -atomic<uint32_t> m_num_waiting
        -atomic<bool> m_sync_flip
    }
```

Implementation details:
- Uses atomic variables to track the number of threads that have arrived
- Uses a Boolean flip variable to detect when the barrier is released
- Implements an optimized spin-wait mechanism, with optional atomic wait support

Sources:
- [slides/atomic/mtpool.hpp:20-61]()
- [slides/atomic/main.cpp:21-46]()

#### 3. Custom Spin Barrier with Explicit Counter (`MySpinBarrier`)

Another custom implementation using explicit counting:

```mermaid
classDiagram
    class MySpinBarrier {
        +explicit MySpinBarrier(int workers_)
        +void arrive_and_wait()
        -atomic<int> counter
        -int workers
        -atomic<int> step
    }
```

Implementation details:
- Maintains a counter of threads that need to arrive
- Uses an atomic step variable to track barrier phases
- Implements notify/wait optimizations when available

Sources:
- [slides/atomic/main.cpp:141-166]()
- [slides/atomic/main.cpp:168-193]()

### Barrier Synchronization Patterns

The codebase demonstrates several common patterns for using barriers:

1. **Data Synchronization**: Ensuring computed values are available before they're used
2. **Multi-phase Coordination**: Using barriers for multi-stage computations
3. **Thread Rendezvous**: Coordinating the start of parallel operations

Barriers are most useful when you need multiple threads to synchronize at specific points during execution, especially when computations happen in phases.

Sources:
- [slides/atomic/main.cpp:168-235]()
- [slides/atomic/spin_barrier.cpp:21-46]()

## Mutex-Based Synchronization

Mutexes (mutual exclusion locks) ensure exclusive access to a shared resource, preventing race conditions. The codebase demonstrates both standard library mutexes and custom implementations.

### Mutex Implementations

#### 1. Standard Library Mutex (`std::mutex`)

The C++ standard library provides `std::mutex` for basic mutual exclusion:

```mermaid
sequenceDiagram
    participant T1 as "Thread 1"
    participant M as "std::mutex"
    participant T2 as "Thread 2"
    
    T1->>M: lock()
    Note over T1,M: Thread 1 acquires lock
    Note over T1: Critical section
    T2->>M: lock()
    Note over T2,M: Thread 2 blocks
    T1->>M: unlock()
    M->>T2: Lock acquired
    Note over T2: Critical section
    T2->>M: unlock()
```

Example usage:

```cpp
struct TestMutex {
    int data = 0;
    std::mutex mutex;

    void entry(MTIndex<0>) {
        mutex.lock();
        data += 1;
        mutex.unlock();
    }

    void entry(MTIndex<1>) {
        mutex.lock();
        data += 1;
        mutex.unlock();
    }
};
```

#### 2. Custom Spin Mutex (`SpinMutex`)

The codebase implements a custom `SpinMutex` using atomic operations:

```mermaid
classDiagram
    class SpinMutex {
        +bool try_lock()
        +void lock()
        +void unlock()
        -atomic<bool> flag
    }
```

Implementation details:
- Uses an atomic flag to indicate lock state
- Implements try_lock for non-blocking attempts
- Uses compare-and-exchange operations with proper memory ordering
- Implements optimized waiting with atomic wait/notify when available

The implementation demonstrates the importance of correct memory ordering:

```cpp
struct SpinMutex {
    bool try_lock() {
        bool old = false;
        if (flag.compare_exchange_strong(old, true, std::memory_order_acquire, std::memory_order_relaxed))
            // load barrier
            return true;
        return false;
    }

    void lock() {
        bool old;
        do {
            old = false;
        } while (!flag.compare_exchange_weak(old, true, std::memory_order_acquire, std::memory_order_relaxed));
        // load barrier
    }

    void unlock() {
        // store barrier
        flag.store(false, std::memory_order_release);
    }

    std::atomic<bool> flag{false};
};
```

The codebase also demonstrates an incorrect implementation with improper memory ordering that can lead to synchronization issues.

Sources:
- [slides/atomic/spin_mutex.cpp:88-111]()
- [slides/atomic/spin_mutex.hpp:5-43]()
- [slides/atomic/spin_mutex.cpp:19-85]()

### Mutex Usage Patterns

The codebase demonstrates key mutex usage patterns:

1. **Critical Section Protection**: Protecting shared data access
2. **Try-Lock Pattern**: Non-blocking lock attempts
3. **Lock/Unlock vs RAII**: Direct calls vs RAII lock guards

Mutexes are most appropriate when:
- Shared resource access needs exclusive access
- Critical sections are relatively short
- Contention is not extremely high

For high-contention scenarios, the codebase shows alternatives like atomic operations and lock-free data structures.

Sources:
- [slides/atomic/spin_mutex.cpp:19-133]()
- [slides/atomic/list_teardown_pop.cpp:23-49]()

## Atomic Operations for Synchronization

Atomic operations execute without interruption from other threads and can provide memory ordering guarantees. The codebase extensively uses atomic operations for various synchronization needs.

### Memory Ordering Semantics

The C++ memory model defines several memory ordering options that determine how memory operations are ordered relative to atomic operations:

```mermaid
graph TD
    subgraph "Memory Ordering Semantics"
        Relaxed["std::memory_order_relaxed<br>No ordering guarantees"]
        Acquire["std::memory_order_acquire<br>Synchronizes with release stores"]
        Release["std::memory_order_release<br>Makes prior writes visible to acquires"]
        AcqRel["std::memory_order_acq_rel<br>Both acquire and release semantics"]
        SeqCst["std::memory_order_seq_cst<br>Sequential consistency"]
        
        SeqCst --> AcqRel
        AcqRel --> Acquire
        AcqRel --> Release
        Acquire --> Relaxed
        Release --> Relaxed
    end
```

The course demonstrates the impact of different memory orderings:

```mermaid
sequenceDiagram
    participant T1 as "Thread 1"
    participant Mem as "Memory"
    participant T2 as "Thread 2"
    
    Note over T1: data = 42
    T1->>Mem: Write data (non-atomic)
    Note over T1: flag.store(1, release)
    T1->>Mem: Store to flag (release)
    Note over Mem: All prior writes visible
    T2->>Mem: Load flag (acquire)
    Note over T2: while (flag.load(acquire) == 0)
    T2->>Mem: Read data (non-atomic)
    Note over T2: Guaranteed to see data = 42
```

Sources:
- [slides/atomic/memory_order.cpp:37-91]()
- [slides/atomic/protect_other.cpp:25-82]()

### Atomic Operations

The codebase demonstrates key atomic operations:

1. **Load/Store Operations**: Basic atomic reads and writes
2. **Fetch-and-Modify Operations**: Atomic modifications (`fetch_add`, etc.)
3. **Compare-and-Exchange**: Atomic conditional updates

Example of atomic increment with different memory orderings:

```cpp
struct TestAtomicRelaxed {
    std::atomic<int> data = 0;

    void entry(MTIndex<0>) {
        data.fetch_add(1, std::memory_order::relaxed);
    }

    void entry(MTIndex<1>) {
        data.fetch_add(1, std::memory_order::relaxed);
    }
};
```

The codebase shows how to use atomic operations to protect non-atomic data:

```cpp
struct TestAcquireRelease {
    int data = 0;  // Non-atomic
    std::atomic_int ready{0};  // Atomic flag

    void entry(MTIndex<0>) {
        data = 42;
        // store barrier
        ready.store(1, std::memory_order::release);
    }

    void entry(MTIndex<1>) {
        while (ready.load(std::memory_order::acquire) == 0)
            ;
        // load barrier
        MTTest::result = data;  // Safe to read
    }
};
```

Sources:
- [slides/atomic/fetch_add.cpp:19-49]()
- [slides/atomic/memory_order.cpp:54-70]()
- [slides/atomic/fetch_add_release.cpp:58-74]()

### Compare-and-Swap (CAS) Operations

Compare-and-swap is a fundamental atomic operation used to build many lock-free algorithms. The codebase demonstrates its use in several synchronization primitives:

```cpp
// Example CAS usage in SpinMutex
bool try_lock() {
    bool old = false;
    if (flag.compare_exchange_strong(old, true, std::memory_order_acquire, std::memory_order_relaxed))
        return true;
    return false;
}

// Example of repeated CAS for atomic updates
auto old_data = data.load(std::memory_order_relaxed);
do {
    auto new_data = old_data * old_data;
} while (!data.compare_exchange_weak(old_data, new_data, std::memory_order_relaxed));
```

The codebase also implements lock-free data structures using CAS operations, such as the `ConcurrentList` class.

Sources:
- [slides/atomic/spin_mutex.cpp:88-110]()
- [slides/atomic/compare_and_swap.cpp:58-104]()
- [slides/atomic/concurrent_list.hpp:16-28]()

## Message Passing with Thread-Safe Queues

The codebase implements message passing through a thread-safe queue (`mt_queue<T>`) that uses condition variables for synchronization.

```mermaid
classDiagram
    class mt_queue~T~ {
        +mt_queue()
        +explicit mt_queue(size_t limit)
        +void push(T value)
        +bool try_push(T value)
        +bool try_push_for(T value, duration timeout)
        +bool try_push_until(T value, time_point timeout)
        +T pop()
        +optional~T~ try_pop()
        +optional~T~ try_pop_for(duration timeout)
        +optional~T~ try_pop_until(time_point timeout)
        -Deque m_queue
        -mutex m_mutex
        -condition_variable m_cv_empty
        -condition_variable m_cv_full
        -size_t m_limit
    }
```

### Key Features of the `mt_queue<T>` Implementation

1. **Thread-Safe Operations**: All queue operations are protected by a mutex
2. **Blocking and Non-Blocking Variants**: Both blocking (`push`/`pop`) and non-blocking (`try_*`) operations
3. **Timeout Support**: Operations that wait with a timeout
4. **Capacity Limits**: Optional maximum queue size
5. **Condition Variable Signaling**: Uses condition variables to notify waiting threads

Example usage pattern:

```mermaid
sequenceDiagram
    participant Producer
    participant Queue as "mt_queue<T>"
    participant Consumer
    
    Producer->>Queue: push(value)
    Note over Queue: Notify consumers
    Consumer->>Queue: pop()
    Note over Consumer: Was waiting
    Queue->>Consumer: Return value
    Consumer->>Queue: pop()
    Note over Consumer: Blocks
    Producer->>Queue: push(value)
    Note over Queue: Notify consumers
    Queue->>Consumer: Return value
```

The codebase demonstrates how to use `mt_queue<T>` for various communication patterns:

1. **Worker Thread Pools**: Distributing tasks among worker threads
2. **Producer-Consumer**: Classic producer-consumer pattern
3. **Broadcast Communication**: Sending the same message to multiple consumers
4. **Custom Message Types**: Using function objects, optionals, and variants for structured communication

Sources:
- [slides/thread/mtqueue.hpp:8-106]()
- [slides/thread/main.cpp:16-67]()
- [slides/thread/exam_message_sync.cpp:9-30]()
- [slides/thread/exam_counter.cpp:9-51]()

## Synchronization Primitive Selection Guide

The codebase demonstrates multiple synchronization primitives for different scenarios. This table summarizes when to use each approach:

| Synchronization Primitive | Best Use Cases | Example in Codebase |
|--------------------------|----------------|---------------------|
| `std::mutex` | Low contention, longer critical sections | [slides/atomic/spin_mutex.cpp:19-38]() |
| `SpinMutex` | High contention, very short critical sections | [slides/atomic/spin_mutex.cpp:88-133]() |
| `std::barrier` | Coordinating phases in parallel algorithms | [slides/atomic/main.cpp:21-46]() |
| Custom barriers | Performance-critical barrier synchronization | [slides/atomic/main.cpp:141-166]() |
| Atomic variables | Simple shared state, counters | [slides/atomic/fetch_add.cpp:35-49]() |
| Memory ordering | Protecting non-atomic data, enforcing ordering | [slides/atomic/memory_order.cpp:54-70]() |
| CAS operations | Lock-free data structures | [slides/atomic/concurrent_list.hpp:16-28]() |
| `mt_queue<T>` | Message passing, producer-consumer | [slides/thread/main.cpp:16-67]() |

Sources:
- [slides/atomic/main.cpp:237-246]()
- [slides/atomic/spin_mutex.cpp:135-141]()
- [slides/thread/main.cpp:42-74]()

## Common Pitfalls and Best Practices

The codebase demonstrates several common synchronization pitfalls and their solutions:

1. **Incorrect Memory Ordering**: The repository includes examples of both correct and incorrect memory ordering semantics, showing how improper ordering can lead to synchronization failures
   
2. **Missing Synchronization**: Examples demonstrate what happens when synchronization is omitted entirely
   
3. **Deadlocks**: Proper lock acquisition patterns to avoid deadlocks
   
4. **Lost Wakeups**: Proper condition variable usage patterns

Best practices demonstrated in the codebase:

1. **Minimal Critical Sections**: Keep critical sections as small as possible
   
2. **Appropriate Primitive Selection**: Use the right primitive for the synchronization need
   
3. **Proper Memory Ordering**: Use the minimal sufficient memory ordering for the task
   
4. **Careful Error Handling**: Consider all error paths in synchronization code

Sources:
- [slides/atomic/spin_mutex.cpp:40-85]() (Incorrect implementation)
- [slides/atomic/spin_mutex.cpp:88-133]() (Correct implementation)
- [slides/atomic/memory_order.cpp:3-35]() (Missing synchronization)
- [slides/atomic/protect_other.cpp:25-82]() (Memory ordering comparisons)

---

# Page: Lock-free Data Structures

# Lock-free Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/atomic/CMakeLists.txt](slides/atomic/CMakeLists.txt)
- [slides/atomic/armshell.sh](slides/atomic/armshell.sh)
- [slides/atomic/compare_and_swap.cpp](slides/atomic/compare_and_swap.cpp)
- [slides/atomic/concurrent_list.hpp](slides/atomic/concurrent_list.hpp)
- [slides/atomic/example.cpp](slides/atomic/example.cpp)
- [slides/atomic/fetch_add.cpp](slides/atomic/fetch_add.cpp)
- [slides/atomic/fetch_add_release.cpp](slides/atomic/fetch_add_release.cpp)
- [slides/atomic/introduction.cpp](slides/atomic/introduction.cpp)
- [slides/atomic/list_teardown_pop.cpp](slides/atomic/list_teardown_pop.cpp)
- [slides/atomic/list_teardown_pop_wait.cpp](slides/atomic/list_teardown_pop_wait.cpp)
- [slides/atomic/list_teardown_size.cpp](slides/atomic/list_teardown_size.cpp)
- [slides/atomic/main.cpp](slides/atomic/main.cpp)
- [slides/atomic/memory_order.cpp](slides/atomic/memory_order.cpp)
- [slides/atomic/mtpool.hpp](slides/atomic/mtpool.hpp)
- [slides/atomic/protect_other.cpp](slides/atomic/protect_other.cpp)
- [slides/atomic/run.sh](slides/atomic/run.sh)
- [slides/atomic/spin_barrier.cpp](slides/atomic/spin_barrier.cpp)
- [slides/atomic/spin_mutex.cpp](slides/atomic/spin_mutex.cpp)
- [slides/atomic/spin_mutex.hpp](slides/atomic/spin_mutex.hpp)
- [slides/atomic/spin_mutex_2.cpp](slides/atomic/spin_mutex_2.cpp)
- [slides/bench/main.cpp](slides/bench/main.cpp)

</details>



This page documents the implementation and usage of lock-free data structures in the course repository. Lock-free data structures allow multiple threads to access shared data concurrently without using traditional locks or mutexes. For information on basic atomic operations and memory models, see [Concurrency and Atomic Operations](#3). For details on the synchronization primitives used, see [Thread Synchronization Primitives](#3.2).

## Overview of Lock-free Programming

Lock-free programming uses atomic operations instead of traditional locks to ensure thread safety. This approach offers several advantages:

- Eliminates deadlocks and priority inversion problems
- Often provides better performance under high contention
- Ensures progress even when threads are preempted or delayed
- Reduces thread synchronization overhead

Lock-free algorithms rely on atomic operations like compare-and-exchange to make non-blocking updates to shared data structures.

```mermaid
flowchart LR
    subgraph "Lock-based vs Lock-free"
        LB["Lock-based\nAccess"]
        LF["Lock-free\nAccess"]
    end
    subgraph "Lock-based Threading"
        T1["Thread 1"] --> M["Mutex"]
        T2["Thread 2"] --> M
        M --> D1["Shared Data"]
    end
    subgraph "Lock-free Threading"
        T3["Thread 3"] --> A["Atomic\nOperations"]
        T4["Thread 4"] --> A
        A --> D2["Shared Data"]
    end
```

Sources: [slides/atomic/memory_order.cpp](), [slides/atomic/introduction.cpp]()

## Basic Atomic Operations Used in Lock-free Structures

### Compare-and-Exchange (CAS) Pattern

The compare-and-exchange pattern is the foundation of most lock-free algorithms:

```mermaid
flowchart TD
    Start["Start"] --> Load["Load current value"]
    Load --> Compute["Compute new value"]
    Compute --> CAS["Compare and Swap:\nTry to update atomically"]
    CAS --> Check{"Success?"}
    Check -->|"No (value changed)"| Load
    Check -->|"Yes"| Done["Operation Complete"]
```

In the codebase, this pattern is demonstrated in `compare_and_swap.cpp`:

```cpp
auto old_data = data.load(std::memory_order_relaxed);
again:
    auto new_data = old_data * old_data;
    if (!data.compare_exchange_strong(old_data, new_data, std::memory_order_relaxed))
        goto again;
```

Sources: [slides/atomic/compare_and_swap.cpp:58-80]()

### Atomic Fetch-and-Add

The atomic fetch-and-add operation is used for thread-safe counter increments:

```cpp
data.fetch_add(1, std::memory_order_relaxed);
```

This is safer than the non-atomic equivalent:

```cpp
data = data + 1;  // Not thread-safe!
```

Sources: [slides/atomic/fetch_add.cpp:35-49](), [slides/atomic/fetch_add.cpp:51-65]()

## Lock-free Linked List Implementation

The repository implements a lock-free singly-linked list in `concurrent_list.hpp`. This is a practical example of a lock-free data structure using atomic operations.

```mermaid
flowchart LR
    Head["std::atomic<Node*>\nhead"] --> N1["Node 1\nValue: T"]
    N1 --> N2["Node 2\nValue: T"]
    N2 --> N3["Node 3\nValue: T"]
    N3 --> null["nullptr"]
```

### Node Structure

The list is built using simple nodes:

```cpp
struct Node {
    Node *next;
    T value;
};
```

The list maintains an atomic head pointer:

```cpp
std::atomic<Node *> head{nullptr};
```

Sources: [slides/atomic/concurrent_list.hpp:4-15]()

### Push Operation

The `push_back` operation adds a new node at the beginning of the list using a compare-and-exchange loop:

```mermaid
flowchart TD
    Start["push_back(value)"] --> Create["Create new node"]
    Create --> SetValue["Set node value"]
    SetValue --> LoadHead["Load head pointer (relaxed)"]
    LoadHead --> SetNext["Set new_node->next = old_head"]
    SetNext --> CAS["CAS: Update head if unchanged (release)"]
    CAS --> Success{"Success?"}
    Success -->|"No"| SetNext
    Success -->|"Yes"| Notify["Notify waiters (optional)"]
    Notify --> End["End"]
```

Source implementation:

```cpp
void push_back(T value) {
    Node *new_node = new Node;
    new_node->value = std::move(value);

    Node *old_head = head.load(std::memory_order_relaxed);
    do
        new_node->next = old_head;
    while (!head.compare_exchange_weak(old_head, new_node, std::memory_order_release, std::memory_order_relaxed));
#if __cpp_lib_atomic_wait
    head.notify_one();
#endif
}
```

Sources: [slides/atomic/concurrent_list.hpp:16-28]()

### Pop Operation

The `pop_back` operation removes and returns the first node from the list, also using compare-and-exchange:

```mermaid
flowchart TD
    Start["pop_back()"] --> LoadHead["Load head pointer (consume)"]
    LoadHead --> Check{"Is head null?"}
    Check -->|"Yes"| Wait["Wait for non-empty list or return error"]
    Check -->|"No"| CAS["CAS: head = head->next (consume)"]
    CAS --> Success{"Success?"}
    Success -->|"No"| LoadHead
    Success -->|"Yes"| Extract["Extract value"]
    Extract --> DeleteNode["Delete old node"]
    DeleteNode --> Return["Return value"]
    Wait --> LoadHead
```

Two variants are implemented:

1. A non-waiting version that returns an error if the list is empty:

```cpp
bool pop_back_nowait(T &value) {
    Node *old_head = head.load(std::memory_order_consume);
    do {
        if (old_head == nullptr)
            return false;
    } while (!head.compare_exchange_weak(old_head, old_head->next, std::memory_order_consume, std::memory_order_consume));
    // load barrier
    value = std::move(old_head->value);
    delete old_head;
    return true;
}
```

2. A waiting version that blocks until an item is available:

```cpp
T pop_back() {
    Node *old_head = head.load(std::memory_order_consume);
    do {
        while (old_head == nullptr) {
#if __cpp_lib_atomic_wait
            int retries = 200;
            if (retries <= 0) {
                head.wait(nullptr, std::memory_order_relaxed);
                --retries;
            }
#endif
            old_head = head.load(std::memory_order_consume);
        }
    } while (!head.compare_exchange_weak(old_head, old_head->next, std::memory_order_consume, std::memory_order_consume));
    // load barrier
    T value = std::move(old_head->value);
    delete old_head;
    return value;
}
```

Sources: [slides/atomic/concurrent_list.hpp:30-60]()

## Memory Ordering and Visibility

Choosing the appropriate memory ordering is crucial for lock-free data structures. The repository demonstrates various orderings:

```mermaid
flowchart LR
    subgraph "Thread 1"
        W1["Update data\ndata = 42"]
        W2["Release flag\nflag.store(1, release)"]
    end
    subgraph "Thread 2"
        R1["Acquire flag\nflag.load(acquire)"]
        R2["Read data\nMTTest::result = data"]
    end
    W1 --> W2
    W2 -.->|"Synchronizes-with"| R1
    R1 --> R2
```

### Memory Ordering Examples

Various memory ordering combinations are tested:

1. **Relaxed ordering** - No synchronization between threads:

```cpp
// Thread 1
data = 42;
ready.store(1, std::memory_order::relaxed);

// Thread 2
while (ready.load(std::memory_order::relaxed) == 0);
MTTest::result = data;  // May read old value!
```

2. **Acquire-Release ordering** - Synchronizes memory operations:

```cpp
// Thread 1
data = 42;
// store barrier
ready.store(1, std::memory_order::release);

// Thread 2
while (ready.load(std::memory_order::acquire) == 0);
// load barrier
MTTest::result = data;  // Guaranteed to read 42
```

Sources: [slides/atomic/memory_order.cpp:37-91](), [slides/atomic/protect_other.cpp:25-63]()

## Practical Application: Lock-free Barrier

The repository implements a lock-free barrier in `MySpinBarrier` that uses atomic operations to synchronize threads:

```mermaid
flowchart TD
    Start["arrive_and_wait()"] --> LoadStep["Load current step value"]
    LoadStep --> DecrementCounter["Atomically decrement counter"]
    DecrementCounter --> Check{"Is counter zero?"}
    Check -->|"Yes"| Reset["Reset counter to workers"]
    Reset --> IncrementStep["Increment step (release)"]
    IncrementStep --> NotifyAll["Notify all waiting threads"]
    NotifyAll --> End["End"]
    Check -->|"No"| Wait["Wait until step changes (acquire)"]
    Wait --> End
```

Implementation:

```cpp
void arrive_and_wait() {
    int oldstep = step.load(std::memory_order_relaxed);
    int old_counter = counter.fetch_sub(1, std::memory_order_relaxed) - 1;
    if (old_counter == 0) {
        counter.store(workers, std::memory_order_relaxed);
        step.fetch_add(1, std::memory_order_release);
#if __cpp_lib_atomic_wait
        step.notify_all();
#endif
    } else {
        while (step.load(std::memory_order_acquire) == oldstep) {
#if __cpp_lib_atomic_wait
            step.wait(oldstep, std::memory_order_relaxed);
#endif
        }
    }
}
```

This barrier allows threads to rendezvous at specific points in execution without using traditional locks.

Sources: [slides/atomic/main.cpp:141-166]()

## Comparing Implementations

The repository includes multiple implementations of concurrent data structures to demonstrate the trade-offs:

| Implementation | Thread-Safety | Blocking | Advantages | Disadvantages |
|----------------|---------------|----------|------------|--------------|
| Naive List | No | No | Simple | Not thread-safe |
| Mutex-Based List | Yes | Yes | Easier to reason about | Potential for deadlocks, blocking |
| Lock-free List | Yes | No | Non-blocking, deadlock-free | Complex implementation |
| Lock-free with Wait | Yes | Yes (but efficient) | Efficient waiting | More complex |

Sources: [slides/atomic/list_teardown_pop.cpp:4-209](), [slides/atomic/list_teardown_size.cpp:4-104]()

## Common Pitfalls in Lock-free Programming

The repository demonstrates several common mistakes to avoid:

### Incorrect Atomic Update Pattern

```cpp
// INCORRECT: This is not an atomic read-modify-write
data = data + 1;  

// CORRECT: Atomic update
data.fetch_add(1, std::memory_order_relaxed);
```

Sources: [slides/atomic/fetch_add.cpp:51-65]()

### Insufficient Memory Ordering

```cpp
// INCORRECT: No memory ordering constraints
data = 42;
ready.store(1, std::memory_order_relaxed);  // Thread 1

while (ready.load(std::memory_order_relaxed) == 0);  // Thread 2
// Thread 2 may not see data = 42!
MTTest::result = data;

// CORRECT: Proper memory ordering
data = 42;
ready.store(1, std::memory_order_release);  // Thread 1

while (ready.load(std::memory_order_acquire) == 0);  // Thread 2
// Thread 2 is guaranteed to see data = 42
MTTest::result = data;
```

Sources: [slides/atomic/protect_other.cpp:25-82]()

### Improper Locking in Spin Mutex

```cpp
// INCORRECT: Wrong memory ordering in spin mutex
bool try_lock() {
    int old = 0;
    if (flag.compare_exchange_strong(old, 1, std::memory_order_relaxed, std::memory_order_relaxed))
        return true;  // No acquire semantics!
    return false;
}

// CORRECT: Proper memory ordering
bool try_lock() {
    bool old = false;
    if (flag.compare_exchange_strong(old, true, std::memory_order_acquire, std::memory_order_relaxed))
        // load barrier provided by acquire semantics
        return true;
    return false;
}
```

Sources: [slides/atomic/spin_mutex.cpp:40-111]()

## Testing Lock-free Data Structures

The repository uses the MTTest framework to test multithreaded code including lock-free data structures. The framework runs tests multiple times to expose race conditions and synchronization issues:

```cpp
MTTest::runTest<TestNaive>();
MTTest::runTest<TestMutex>();
MTTest::runTest<TestMyList>();
MTTest::runTest<TestConcurrentList>(1);
```

Each test contains thread entry points that interact with the data structure and are executed concurrently to validate thread safety.

Sources: [slides/atomic/list_teardown_pop.cpp:203-209](), [slides/atomic/mtpool.hpp:282-289]()

---

# Page: Static Reflection System

# Static Reflection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/neoreflect/CMakeLists.txt](slides/neoreflect/CMakeLists.txt)
- [slides/neoreflect/main.cpp](slides/neoreflect/main.cpp)
- [slides/neoreflect/offset.cpp](slides/neoreflect/offset.cpp)
- [slides/neoreflect/oldmain.cpp](slides/neoreflect/oldmain.cpp)
- [slides/neoreflect/reflect.hpp](slides/neoreflect/reflect.hpp)
- [slides/neoreflect/static_str.cpp](slides/neoreflect/static_str.cpp)
- [slides/reflect/CMakeLists.txt](slides/reflect/CMakeLists.txt)
- [slides/reflect/example_complex.cpp](slides/reflect/example_complex.cpp)
- [slides/reflect/example_jsoncpp.cpp](slides/reflect/example_jsoncpp.cpp)
- [slides/reflect/example_pybind.cpp](slides/reflect/example_pybind.cpp)
- [slides/reflect/foreachgen.py](slides/reflect/foreachgen.py)
- [slides/reflect/reflect.hpp](slides/reflect/reflect.hpp)
- [slides/reflect/reflect_json.hpp](slides/reflect/reflect_json.hpp)

</details>



## Purpose and Scope

The Static Reflection System is a compile-time reflection mechanism implemented in C++14 that enables introspection of class/struct members without requiring runtime type information (RTTI). It provides the ability to iterate over class members, access them by name, determine their types, and leverage this information for serialization purposes.

For information about JSON serialization built on top of this system, see [JSON Serialization](#4.2).

Sources: [slides/reflect/reflect.hpp:1-376]()

## Overview

The Static Reflection System allows developers to add reflection capabilities to any class or struct through simple macro declarations. Once enabled, the system provides compile-time introspection that can be used for serialization, validation, debugging, and other meta-programming tasks.

```mermaid
flowchart TD
    subgraph "Static Reflection System"
        direction TB
        ReflectMacros["Reflection Macros<br>REFLECT, REFLECT_TYPE, REFLECT_TYPE_TEMPLATED"]
        ReflectTrait["reflect::reflect_trait<T>"]
        ForEachMember["reflect::foreach_member()"]
        MemberAccess["Member Access Functions<br>get_member, try_get_member"]
        MemberDetection["Member Detection<br>has_member, is_member_kind"]
    end

    subgraph "Applications"
        direction TB
        JSONSerialization["JSON Serialization"]
        Validation["Validation"]
        Debugging["Debugging"]
        CustomMeta["Custom Metaprogramming"]
    end

    ReflectMacros --> ReflectTrait
    ReflectTrait --> ForEachMember
    ReflectTrait --> MemberAccess
    ReflectTrait --> MemberDetection

    ForEachMember --> JSONSerialization
    MemberAccess --> Validation
    MemberDetection --> Debugging
    ForEachMember --> CustomMeta
```

Sources: [slides/reflect/reflect.hpp:9-15](), [slides/reflect/reflect.hpp:112-115](), [slides/reflect/reflect.hpp:80-89](), [slides/reflect/reflect.hpp:94-103]()

## Core Components

### Registration Macros

The system provides three primary macros for registering types with the reflection system:

1. **REFLECT** - Used inside class/struct definition
2. **REFLECT_TYPE** - Used outside class/struct definition 
3. **REFLECT_TYPE_TEMPLATED** - Used for template classes outside their definition

```mermaid
classDiagram
    class "User Code" {
        +struct Student
        +name: string
        +age: int
        +REFLECT(name, age)
    }
    
    class "reflect::reflect_trait~Student~" {
        +has_member(): bool
        +foreach_member_ptr(Func)
    }
    
    class "reflect" {
        +foreach_member()
        +get_member()
        +has_member()
        +is_member_kind()
    }
    
    "User Code" --> "reflect::reflect_trait~Student~" : Generates
    "reflect::reflect_trait~Student~" --> "reflect" : Enables
```

Sources: [slides/reflect/reflect.hpp:80-103](), [slides/reflect/reflect.hpp:111-115](), [slides/reflect/example_complex.cpp:10-43]()

### Member Kind Detection

The system can detect different types of members through template specialization:

| Member Kind | Description |
|-------------|-------------|
| `member_variable` | Regular member variables |
| `member_function` | Member functions (including const, &, &&) |
| `static_variable` | Static class variables |
| `static_function` | Static class functions |

Sources: [slides/reflect/reflect.hpp:117-208]()

### Member Access Functions

The system provides several functions to access and query members:

| Function | Purpose |
|----------|---------|
| `foreach_member()` | Iterates over each member, applying a callback |
| `get_member()` | Gets a member by name and type |
| `try_get_member()` | Tries to get a member by name and type (returns nullptr on failure) |
| `has_member()` | Checks if a class has a specific member |
| `is_member_kind()` | Checks if a member is of a specific kind |

Sources: [slides/reflect/reflect.hpp:228-284]()

## Registration Process

The reflection system operates by registering types and their members during compilation using macros.

```mermaid
sequenceDiagram
    participant UserCode as "User Code"
    participant Macros as "Reflection Macros"
    participant Traits as "reflect_trait<T>"
    participant ReflectionAPI as "Reflection API"
    
    UserCode->>Macros: REFLECT(field1, field2, ...)
    Note over Macros: Processes member list
    Macros->>Traits: Generates specialized template
    Note over Traits: Implements foreach_member_ptr
    UserCode->>ReflectionAPI: foreach_member(obj, callback)
    ReflectionAPI->>Traits: Calls trait implementation
    Traits->>ReflectionAPI: Iterates and applies callback
    ReflectionAPI-->>UserCode: Returns result
```

**Example Registration:**

For in-class registration:
```cpp
struct Address {
    std::string country;
    std::string province;
    std::string city;
    
    REFLECT(country, province, city);
};
```

For external registration:
```cpp
struct Student {
    std::string name;
    int age;
};
REFLECT_TYPE(Student, name, age);
```

For templated classes:
```cpp
template <class T, class N>
struct Baby {
    N name;
    T hungry;
};
REFLECT_TYPE_TEMPLATED(((Baby<T, N>), class T, class N), name, hungry);
```

Sources: [slides/reflect/example_complex.cpp:10-43](), [slides/reflect/reflect.hpp:80-103]()

## Usage Patterns

### Basic Member Iteration

The most common usage pattern is to iterate over all members of an object:

```cpp
Student student = {...};
reflect::foreach_member(student, [](const char* name, auto& value) {
    std::cout << name << ": " << value << std::endl;
});
```

### Accessing Members by Name

Members can be accessed by name at runtime:

```cpp
Student student = {...};
auto& name = reflect::get_member<std::string>(student, "name");
auto* age = reflect::try_get_member<int>(student, "age");
```

### Member Type and Existence Checks

The system provides utilities to check member existence and types:

```cpp
bool has_name = reflect::has_member<Student>("name");
bool is_string = reflect::is_member_type<Student, std::string>("name");
```

Sources: [slides/reflect/example_complex.cpp:73-115](), [slides/reflect/reflect.hpp:244-273]()

## Implementation Details

### Preprocessor Magic

The system uses preprocessor metaprogramming to handle variadic arguments and generate code for different numbers of members. This is implemented through a series of macros:

1. `REFLECT__PP_FOREACH_N` macros (generated by `foreachgen.py`)
2. `REFLECT__PP_NARGS` to count variadic arguments
3. Helper macros for template expansion

Sources: [slides/reflect/reflect.hpp:12-53](), [slides/reflect/foreachgen.py:1-20]()

### Type Traits

The core of the system is the `reflect_trait` template specialization:

```cpp
template <class T>
struct reflect_trait {
    static constexpr bool has_member() {
        return reflect::_has_member_test<T>(0);
    }

    template <class Func>
    static constexpr void foreach_member_ptr(Func &&func) {
        T::template foreach_member_ptr<T>(func);
    }
};
```

The macros generate specializations of this trait for each reflected type.

Sources: [slides/reflect/reflect.hpp:55-75]()

## Integration with JSON Serialization

The reflection system integrates with JSON serialization through the `reflect_json` namespace, enabling automatic conversion between C++ objects and JSON:

```mermaid
flowchart LR
    subgraph "C++ Objects"
        CPPObj["C++ Object"]
    end
    
    subgraph "Reflection System"
        ForEach["reflect::foreach_member()"]
    end
    
    subgraph "JSON Serialization"
        ObjToJson["objToJson()"]
        JsonToObj["jsonToObj()"]
        Serialize["serialize()"]
        Deserialize["deserialize()"]
    end
    
    subgraph "JSON Objects"
        JsonValue["Json::Value"]
        JsonString["JSON String"]
    end
    
    CPPObj --> ForEach
    ForEach --> ObjToJson
    ObjToJson --> JsonValue
    JsonValue --> JsonToString["jsonToStr()"]
    JsonToString --> JsonString
    
    JsonString --> StrToJson["strToJson()"]
    StrToJson --> JsonValue
    JsonValue --> JsonToObj
    JsonToObj --> ForEach
    ForEach --> CPPObj
    
    CPPObj --> Serialize --> JsonString
    JsonString --> Deserialize --> CPPObj
```

The JSON serialization uses the reflection system to:
1. Iterate over object members
2. Convert each member to a JSON value 
3. Construct a complete JSON representation
4. Perform the reverse process for deserialization

Sources: [slides/reflect/reflect_json.hpp:1-123](), [slides/reflect/example_jsoncpp.cpp:1-63]()

## Special Cases and Extensions

### Container Support

The JSON serialization component adds special support for containers through template specializations:

- `std::vector<T>` - Converted to JSON arrays
- `std::map<K, V>` - Converted to JSON objects

Sources: [slides/reflect/reflect_json.hpp:72-111]()

### Custom Type Handling

Special traits can be added for custom types by specializing the `special_traits` template:

```cpp
template <class T>
struct special_traits {
    static constexpr bool value = false;
};
```

Sources: [slides/reflect/reflect_json.hpp:28-41]()

## CMake Integration

The reflection system can be easily integrated into CMake projects:

```cmake
add_executable(my_app main.cpp)
# For JSON serialization support:
target_link_libraries(my_app PRIVATE jsoncpp)
```

Sources: [slides/reflect/CMakeLists.txt:1-21]()

## Example Use Cases

### Basic Reflection

```cpp
struct Student {
    std::string name;
    int age;
    
    REFLECT(name, age);
};

Student student = {...};
reflect::foreach_member(student, [](const char* name, auto& value) {
    std::cout << name << ": " << value << std::endl;
});
```

### JSON Serialization

```cpp
struct Address {
    std::string country;
    std::string city;
    
    REFLECT(country, city);
};

struct Student {
    std::string name;
    int age;
    Address address;
    
    REFLECT(name, age, address);
};

Student student = {...};
std::string json = reflect_json::serialize(student);
Student deserialized = reflect_json::deserialize<Student>(json);
```

Sources: [slides/reflect/example_jsoncpp.cpp:1-63](), [slides/reflect/example_complex.cpp:1-118]()

## Limitations

1. **C++14 Requirement**: The system requires C++14 or later.
2. **Macro-Based Registration**: Reflection capabilities require explicit registration through macros.
3. **No Anonymous Structs**: Cannot reflect anonymous structs or unions.
4. **Limited Function Reflection**: While member functions can be reflected, calling them through reflection is more limited.

Sources: [slides/reflect/reflect.hpp:1-9](), [slides/reflect/CMakeLists.txt:3]()

---

# Page: REFLECT Macro and Implementation

# REFLECT Macro and Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/neoreflect/CMakeLists.txt](slides/neoreflect/CMakeLists.txt)
- [slides/neoreflect/main.cpp](slides/neoreflect/main.cpp)
- [slides/neoreflect/offset.cpp](slides/neoreflect/offset.cpp)
- [slides/neoreflect/oldmain.cpp](slides/neoreflect/oldmain.cpp)
- [slides/neoreflect/reflect.hpp](slides/neoreflect/reflect.hpp)
- [slides/neoreflect/static_str.cpp](slides/neoreflect/static_str.cpp)
- [slides/reflect/CMakeLists.txt](slides/reflect/CMakeLists.txt)
- [slides/reflect/example_complex.cpp](slides/reflect/example_complex.cpp)
- [slides/reflect/example_jsoncpp.cpp](slides/reflect/example_jsoncpp.cpp)
- [slides/reflect/example_pybind.cpp](slides/reflect/example_pybind.cpp)
- [slides/reflect/foreachgen.py](slides/reflect/foreachgen.py)
- [slides/reflect/reflect.hpp](slides/reflect/reflect.hpp)
- [slides/reflect/reflect_json.hpp](slides/reflect/reflect_json.hpp)

</details>



## Purpose and Scope

This document details the REFLECT macro and its implementation, which provides a static reflection system for C++14 enabling compile-time introspection of class members without requiring runtime type information (RTTI). The reflection system allows:

- Iteration over class members
- Access to members by name at runtime
- Type checking of members
- Distinguishing between member variables, member functions, and static members
- Building serialization systems (for JSON serialization, see [JSON Serialization](#4.2))

The implementation leverages template metaprogramming and preprocessor macros to provide reflection capabilities in a language that doesn't natively support them.

## System Overview

```mermaid
graph TD
    subgraph "Reflection Macros"
        REFLECT["REFLECT Macro"]
        REFLECT_TYPE["REFLECT_TYPE Macro"]
        REFLECT_TYPE_TEMPLATED["REFLECT_TYPE_TEMPLATED Macro"]
    end

    subgraph "Core Implementation"
        ReflectTrait["reflect_trait<T>"]
        MemberKind["member_kind enum"]
        GetMemberKind["get_member_kind<T>"]
        ForeachVisitor["_foreach_visitor"]
    end

    subgraph "Utility Functions"
        ForeachMember["foreach_member()"]
        GetMember["get_member()"]
        TryGetMember["try_get_member()"]
        HasMember["has_member()"]
    end

    REFLECT --> ReflectTrait
    REFLECT_TYPE --> ReflectTrait
    REFLECT_TYPE_TEMPLATED --> ReflectTrait
    
    ReflectTrait --> ForeachMember
    GetMemberKind --> ForeachVisitor
    ForeachVisitor --> ForeachMember
    
    ForeachMember --> GetMember
    ForeachMember --> TryGetMember
    ForeachMember --> HasMember
```

Sources: [slides/reflect/reflect.hpp:1-376]()

## Reflection Macros

The system provides three primary macros for adding reflection capabilities to classes:

### REFLECT Macro

Used within a class definition to reflect its members:

```mermaid
graph LR
    subgraph "Class Definition"
        ClassMembers["Class Members<br>(variables, functions)"]
        REFLECTMacro["REFLECT(member1, member2, ...)"]
        ForeachMemberPtr["foreach_member_ptr()"]
    end

    ClassMembers --> REFLECTMacro
    REFLECTMacro --> ForeachMemberPtr
    ForeachMemberPtr --> IntrospectionAPIs["Introspection APIs"]
```

Sources: [slides/reflect/reflect.hpp:111-115](), [slides/reflect/example_jsoncpp.cpp:24](), [slides/reflect/example_complex.cpp:26]()

### REFLECT_TYPE Macro

Used outside a class definition when the class cannot be modified:

```mermaid
graph LR
    subgraph "External Reflection"
        ExistingClass["Existing Class"]
        REFLECT_TYPE["REFLECT_TYPE(Class, member1, member2, ...)"]
        SpecializedTrait["reflect_trait<Class> Specialization"]
    end

    ExistingClass --> REFLECT_TYPE
    REFLECT_TYPE --> SpecializedTrait
    SpecializedTrait --> IntrospectionAPIs["Introspection APIs"]
```

Sources: [slides/reflect/reflect.hpp:80-89](), [slides/reflect/example_complex.cpp:35]()

### REFLECT_TYPE_TEMPLATED Macro

Used for template classes that cannot be modified:

```mermaid
graph LR
    subgraph "Template Class Reflection"
        TemplateClass["Template Class"]
        REFLECT_TYPE_TEMPLATED["REFLECT_TYPE_TEMPLATED(((Class<T,U>), class T, class U), member1, ...)"]
        TemplateSpecialization["reflect_trait<Class<T,U>> Specialization"]
    end

    TemplateClass --> REFLECT_TYPE_TEMPLATED
    REFLECT_TYPE_TEMPLATED --> TemplateSpecialization
    TemplateSpecialization --> IntrospectionAPIs["Introspection APIs"]
```

Sources: [slides/reflect/reflect.hpp:94-103](), [slides/reflect/example_complex.cpp:43]()

## Implementation Architecture

### Preprocessor Foundation

The reflection system relies on preprocessor macros to generate the boilerplate code:

```mermaid
graph TD
    subgraph "Preprocessor Helpers"
        ForeachMacros["REFLECT__PP_FOREACH_N Macros"]
        NargsMacro["REFLECT__PP_NARGS Macro"]
        ExpandMacro["REFLECT__PP_EXPAND Macro"]
        ConcatMacro["REFLECT__PP_CONCAT Macro"]
    end

    ForeachMacros --> FOREACH["REFLECT__PP_FOREACH"]
    NargsMacro --> FOREACH
    ExpandMacro --> FOREACH
    ConcatMacro --> FOREACH
    
    FOREACH --> REFLECTMacros["REFLECT, REFLECT_TYPE, REFLECT_TYPE_TEMPLATED"]
```

Sources: [slides/reflect/reflect.hpp:12-53](), [slides/reflect/foreachgen.py:1-20]()

The `REFLECT__PP_FOREACH_N` macros (generated by `foreachgen.py`) expand to apply a function to each argument in a variadic macro list. The `REFLECT__PP_NARGS` macro counts the number of arguments, allowing the system to select the appropriate `FOREACH` macro.

### reflect_trait Class

The `reflect_trait` template is the core of the reflection system:

```mermaid
classDiagram
    class "reflect_trait~T~" {
        +static constexpr bool has_member()
        +static constexpr void foreach_member_ptr(Func &&func)
    }
    
    class "REFLECT Macros" {
        Specialize reflect_trait
    }
    
    "REFLECT Macros" --> "reflect_trait~T~" : creates specialization
```

Sources: [slides/reflect/reflect.hpp:55-75]()

For reflected types, the macros specialize `reflect_trait` to expose member information. The `has_member()` method checks if a type has reflection capabilities, and `foreach_member_ptr()` iterates over member pointers.

### Member Kind Detection

The system can detect and categorize different kinds of class members:

```mermaid
classDiagram
    class "member_kind" {
        <<enum class>>
        member_variable
        member_function
        static_variable
        static_function
    }
    
    class "get_member_kind~T~" {
        <<struct template>>
        +static constexpr member_kind value
    }
    
    class "get_member_kind~T C::*~" {
        <<specialization>>
        +static constexpr member_kind value = member_kind::member_variable
    }
    
    class "get_member_kind~T *~" {
        <<specialization>>
        +static constexpr member_kind value = member_kind::static_variable
    }
    
    class "get_member_kind~T (C::*)(Ts...)~" {
        <<specialization>>
        +static constexpr member_kind value = member_kind::member_function
    }
    
    class "get_member_kind~T (*)(Ts...)~" {
        <<specialization>>
        +static constexpr member_kind value = member_kind::static_function
    }
```

Sources: [slides/reflect/reflect.hpp:117-209]()

### Visitor Implementation

The visitor pattern is employed to apply functions to reflected members:

```mermaid
classDiagram
    class "_foreach_visitor~T, Func~" {
        +T &&object
        +Func &&func
        +operator()(const char *name, U member)
    }
    
    class "foreach_member~T, Func~" {
        +constexpr void apply(T &&object, Func &&func)
    }
    
    "_foreach_visitor~T, Func~" <-- "foreach_member~T, Func~" : creates
```

Sources: [slides/reflect/reflect.hpp:211-232]()

## Usage Patterns

### Reflecting a Class

There are three main ways to add reflection to a class:

1. Using `REFLECT` macro inside the class:

```cpp
struct Address {
    std::string country;
    std::string province;
    std::string city;
    
    REFLECT(country, province, city);
};
```

2. Using `REFLECT_TYPE` for classes that can't be modified:

```cpp
struct Student2 {
    std::string name;
    int age;
    int sex;
};
REFLECT_TYPE(Student2, name, age, sex);
```

3. Using `REFLECT_TYPE_TEMPLATED` for template classes:

```cpp
template <class T, class N>
struct Baby {
    N name;
    T hungry;
};
REFLECT_TYPE_TEMPLATED(((Baby<T, N>), class T, class N), name, hungry);
```

Sources: [slides/reflect/example_jsoncpp.cpp:5-25](), [slides/reflect/example_complex.cpp:30-43]()

### Iterating Over Members

The `foreach_member` function allows iteration over members of a reflected object:

```cpp
Student stu = {...};
reflect::foreach_member(stu, [&](const char *key, auto &value) {
    std::cout << key << ": " << value << std::endl;
});
```

Sources: [slides/reflect/reflect.hpp:228-232](), [slides/reflect/example_complex.cpp:46-52]()

### Member Access and Queries

The system provides functions to check member existence and access members by name:

| Function | Purpose |
|----------|---------|
| `has_member<T>()` | Check if a type has reflection capabilities |
| `has_member<T>(name)` | Check if a specific member exists |
| `is_member_kind<T>(name, kind)` | Check the kind of a member |
| `is_member_type<T, MemberType>(name)` | Check if a member is of a specific type |
| `get_member<MemberType>(object, name)` | Get a member by name |
| `try_get_member<MemberType>(object, name)` | Try to get a member by name (returns nullptr if not found) |

Sources: [slides/reflect/reflect.hpp:239-306](), [slides/reflect/example_complex.cpp:99-107]()

## Applications

### JSON Serialization

The reflection system enables simple JSON serialization and deserialization of reflected objects:

```mermaid
graph TD
    ReflectedObject["Reflected Object"] --> ForeachMember["foreach_member()"]
    ForeachMember --> JsonValue["Json::Value"]
    JsonValue --> JsonString["JSON String"]
    
    JsonString --> ParseJson["Parse JSON"]
    ParseJson --> NewJsonValue["New Json::Value"]
    NewJsonValue --> DeserializeObject["Deserialize to Object"]
    DeserializeObject --> NewReflectedObject["New Reflected Object"]
```

Sources: [slides/reflect/reflect_json.hpp:10-123](), [slides/reflect/example_jsoncpp.cpp:36-54]()

### Python Bindings

The system can be used to automatically expose C++ classes to Python using pybind11:

```cpp
template <class T>
pybind11::class_<T> autodef(pybind11::module &m, const char *clsname) {
    pybind11::class_<Address> c(m, clsname);
    reflect::foreach_member_ptr<Address>([&] (const char *name, auto member) {
        c.def(name, member);
    });
    return c;
}
```

Sources: [slides/reflect/example_pybind.cpp:35-42]()

## Implementation Details

### Preprocessor Magic

The `REFLECT` macro expands to generate a `foreach_member_ptr` method:

```cpp
#define REFLECT(...) \
template <class This, class Func> \
static constexpr void foreach_member_ptr(Func &&func) { \
    REFLECT__PP_FOREACH(REFLECT__PER_MEMBER_PTR, __VA_ARGS__) \
}
```

Where `REFLECT__PER_MEMBER_PTR` expands to code that applies the visitor function to each member pointer:

```cpp
#define REFLECT__PER_MEMBER_PTR(x) \
    func(#x, &This::x);
```

Sources: [slides/reflect/reflect.hpp:108-115](), [slides/reflect/reflect.hpp:77-79]()

The `REFLECT_TYPE` and `REFLECT_TYPE_TEMPLATED` macros generate specializations of the `reflect_trait` template:

```cpp
#define REFLECT_TYPE(Type, ...) \
template <> \
struct reflect::reflect_trait<Type> { \
    using This = Type; \
    static constexpr bool has_member() { return true; }; \
    template <class Func> \
    static constexpr void foreach_member_ptr(Func &&func) { \
        REFLECT__PP_FOREACH(REFLECT__TYPE_PER_MEMBER_PTR, __VA_ARGS__) \
    } \
};
```

Sources: [slides/reflect/reflect.hpp:80-89](), [slides/reflect/reflect.hpp:94-103]()

## Best Practices and Limitations

### Best Practices

1. Choose the appropriate reflection macro based on your scenario:
   - Use `REFLECT` for your own classes
   - Use `REFLECT_TYPE` for existing classes you can't modify
   - Use `REFLECT_TYPE_TEMPLATED` for template classes

2. Be mindful of compile-time overhead when reflecting many members

### Limitations

1. Cannot reflect private or protected members
2. Limited support for complex member types (like function pointers with complex signatures)
3. No support for inheritance (base class members aren't automatically reflected)
4. May have compatibility issues with certain compiler optimizations

## Conclusion

The REFLECT macro and associated implementation provide a powerful static reflection system for C++14, enabling introspection capabilities that would otherwise require complex code or external tools. The system is particularly valuable for serialization, automatic binding generation, and generic programming patterns.

Sources: [slides/reflect/reflect.hpp:1-376]()

---

# Page: JSON Serialization

# JSON Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/neoreflect/CMakeLists.txt](slides/neoreflect/CMakeLists.txt)
- [slides/neoreflect/main.cpp](slides/neoreflect/main.cpp)
- [slides/neoreflect/offset.cpp](slides/neoreflect/offset.cpp)
- [slides/neoreflect/oldmain.cpp](slides/neoreflect/oldmain.cpp)
- [slides/neoreflect/reflect.hpp](slides/neoreflect/reflect.hpp)
- [slides/neoreflect/static_str.cpp](slides/neoreflect/static_str.cpp)
- [slides/reflect/CMakeLists.txt](slides/reflect/CMakeLists.txt)
- [slides/reflect/example_complex.cpp](slides/reflect/example_complex.cpp)
- [slides/reflect/example_jsoncpp.cpp](slides/reflect/example_jsoncpp.cpp)
- [slides/reflect/example_pybind.cpp](slides/reflect/example_pybind.cpp)
- [slides/reflect/foreachgen.py](slides/reflect/foreachgen.py)
- [slides/reflect/reflect.hpp](slides/reflect/reflect.hpp)
- [slides/reflect/reflect_json.hpp](slides/reflect/reflect_json.hpp)

</details>



This page documents the JSON serialization system implemented in the codebase. The system provides a convenient way to convert C++ objects to and from JSON format using static reflection. This implementation relies on the reflection system described in [REFLECT Macro and Implementation](#4.1) and uses the JsonCpp library for JSON parsing and generation.

## Overview

The JSON serialization system allows for automatic conversion between C++ objects and JSON representations without requiring manual mapping. It works with any class that has been properly instrumented with the reflection macros (`REFLECT`, `REFLECT_TYPE`, or `REFLECT_TYPE_TEMPLATED`).

Sources: [slides/reflect/reflect_json.hpp:1-123](), [slides/reflect/reflect.hpp:1-376]()

## Architecture

The JSON serialization system is built on top of the static reflection system and relies on the JsonCpp library. Here's the high-level architecture:

```mermaid
flowchart TB
    subgraph "C++ Object Space"
        CPPObject["C++ Object"]
        ReflectionSystem["Reflection System<br>(reflect namespace)"]
    end
    
    subgraph "JSON Serialization Layer"
        ObjToJson["objToJson"]
        JsonToObj["jsonToObj"]
        SerializeFunc["serialize"]
        DeserializeFunc["deserialize"]
        SpecialTraits["special_traits"]
    end
    
    subgraph "JSON Space"
        JsonValue["Json::Value"]
        JsonString["JSON String"]
    end
    
    CPPObject --> ReflectionSystem
    ReflectionSystem --> ObjToJson
    ObjToJson --> JsonValue
    JsonValue --> JsonToObj
    JsonToObj --> CPPObject
    
    JsonValue --> SerializeFunc
    SerializeFunc --> JsonString
    JsonString --> DeserializeFunc
    DeserializeFunc --> JsonValue
    
    SpecialTraits -.-> ObjToJson
    SpecialTraits -.-> JsonToObj
```

Sources: [slides/reflect/reflect_json.hpp:10-123]()

## Key Components

### Reflection-JSON Bridge

The system converts between C++ objects and JSON by leveraging the reflection capabilities to inspect object members.

```mermaid
classDiagram
    class reflect_trait {
        +foreach_member_ptr()
        +has_member()
    }
    
    class reflect_json {
        +objToJson()
        +jsonToObj()
        +serialize()
        +deserialize()
    }
    
    class special_traits~T~ {
        +value: bool
        +objToJson()
        +jsonToObj()
    }
    
    reflect_trait <-- reflect_json : uses
    special_traits <-- reflect_json : specializes for containers
```

The system provides specialized handling for:
- Basic types (strings, numbers, booleans)
- Reflected types (classes with `REFLECT` macro)
- Container types (vectors, maps)

Sources: [slides/reflect/reflect_json.hpp:10-69]()

### Core Serialization and Deserialization Functions

The system includes four primary functions:

1. `objToJson<T>(T const &object)` - Converts a C++ object to a `Json::Value`
2. `jsonToObj<T>(Json::Value const &root)` - Converts a `Json::Value` to a C++ object
3. `serialize<T>(T const &object)` - Serializes a C++ object to a JSON string
4. `deserialize<T>(std::string const &json)` - Deserializes a JSON string to a C++ object

The first two functions have three overloads each to handle:
- Basic types (no reflection, no special traits)
- Special types (containers with special traits)
- Reflected types (classes with reflection enabled)

Sources: [slides/reflect/reflect_json.hpp:33-69](), [slides/reflect/reflect_json.hpp:114-121]()

### Special Traits for Container Types

The system includes specialized handling for container types like `std::vector` and `std::map` through the `special_traits` template. This allows for recursive serialization and deserialization of container elements.

| Container Type | JSON Representation |
|----------------|---------------------|
| `std::vector<T>` | JSON array |
| `std::map<K, V>` | JSON object with keys as property names |

Sources: [slides/reflect/reflect_json.hpp:72-111]()

## Usage Examples

### Basic Serialization and Deserialization

To use the JSON serialization system, you need to:

1. Include the necessary headers:
   ```cpp
   #include "reflect.hpp"
   #include "reflect_json.hpp"
   ```

2. Define a class with reflection using the `REFLECT` macro:
   ```cpp
   struct Student {
       std::string name;
       int age;
       
       REFLECT(name, age);
   };
   ```

3. Serialize and deserialize:
   ```cpp
   Student stu = {.name = "John", .age = 20};
   std::string json = reflect_json::serialize(stu);
   Student stuDes = reflect_json::deserialize<Student>(json);
   ```

Sources: [slides/reflect/example_jsoncpp.cpp:1-63]()

### Working with Nested Objects

The system automatically handles nested objects as long as all involved classes have reflection enabled:

```cpp
struct Address {
    std::string country;
    std::string city;
    
    REFLECT(country, city);
};

struct Student {
    std::string name;
    int age;
    Address addr;
    
    REFLECT(name, age, addr);
};

// Serializing will include all nested objects
Student stu = {...};
std::string json = reflect_json::serialize(stu);
```

Sources: [slides/reflect/example_jsoncpp.cpp:5-33]()

### Serializing Collections

The system provides special handling for `std::vector` and `std::map`:

```cpp
// Serializing a vector
std::vector<int> vec = {1, 2, 3};
std::string json = reflect_json::serialize(vec);
// Result: [1,2,3]

// Deserializing a vector
auto vecDes = reflect_json::deserialize<std::vector<int>>(json);

// Serializing a map
std::map<std::string, int> map = {{"a", 1}, {"b", 2}};
json = reflect_json::serialize(map);
// Result: {"a":1,"b":2}
```

Sources: [slides/reflect/reflect_json.hpp:72-111](), [slides/reflect/example_jsoncpp.cpp:57-60]()

## Implementation Details

### Serialization Process

The serialization process follows these steps:

1. For basic types (like integers, floats, strings), convert directly to a `Json::Value`
2. For reflected types:
   - Create an empty `Json::Value` object
   - Use reflection to iterate through each member of the object
   - Recursively convert each member to JSON
   - Add each member to the JSON object with the member name as the key
3. For container types with special traits:
   - Convert to appropriate JSON structure (array for vectors, object for maps)
   - Recursively convert each element

Sources: [slides/reflect/reflect_json.hpp:33-50]()

### Deserialization Process

The deserialization process follows these steps:

1. For basic types, convert directly from `Json::Value`
2. For reflected types:
   - Create a default-constructed object of the target type
   - Use reflection to iterate through each member of the object
   - Recursively convert each JSON value to the appropriate C++ type
   - Assign the converted value to the corresponding member
3. For container types with special traits:
   - Create an empty container
   - Recursively convert each JSON element to the appropriate C++ type
   - Add each element to the container

Sources: [slides/reflect/reflect_json.hpp:52-69]()

## Extending the System

### Adding Support for Custom Types

To add support for a custom type that doesn't use the reflection system, you can specialize the `special_traits` template:

```cpp
namespace reflect_json {

template <>
struct special_traits<MyCustomType> {
    static constexpr bool value = true;

    static Json::Value objToJson(MyCustomType const &object) {
        // Custom conversion logic
    }

    static MyCustomType jsonToObj(Json::Value const &root) {
        // Custom conversion logic
    }
};

}
```

Sources: [slides/reflect/reflect_json.hpp:28-41](), [slides/reflect/reflect_json.hpp:72-111]()

### Integration with Reflection System

The JSON serialization system requires types to be properly instrumented with the reflection macros. There are three ways to add reflection to a type:

1. `REFLECT(member1, member2, ...)` - Inside the class definition
2. `REFLECT_TYPE(Type, member1, member2, ...)` - Outside the class definition
3. `REFLECT_TYPE_TEMPLATED(((Template<T>), class T), member1, member2, ...)` - For templates

Once a type has reflection enabled, it can be automatically serialized and deserialized without additional code.

Sources: [slides/reflect/reflect.hpp:111-115](), [slides/reflect/reflect.hpp:80-89](), [slides/reflect/reflect.hpp:94-103]()

## Dependencies

The JSON serialization system depends on:
- The reflection system (`reflect.hpp`)
- JsonCpp library (`json/json.h`)

These dependencies need to be properly included in your project for the serialization system to work.

Sources: [slides/reflect/CMakeLists.txt:1-20](), [slides/reflect/reflect_json.hpp:4-8]()

---

# Page: CUDA Programming

# CUDA Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [09/01_texture/08/CMakeLists.txt](09/01_texture/08/CMakeLists.txt)
- [09/01_texture/08/CudaArray.cuh](09/01_texture/08/CudaArray.cuh)
- [09/01_texture/08/CudaStream.cuh](09/01_texture/08/CudaStream.cuh)
- [09/01_texture/08/main.cu](09/01_texture/08/main.cu)
- [09/01_texture/08/writevdb.cpp](09/01_texture/08/writevdb.cpp)
- [09/01_texture/08/writevdb.h](09/01_texture/08/writevdb.h)
- [09/slides.pptx](09/slides.pptx)
- [slides/cudagemm/CMakeLists.txt](slides/cudagemm/CMakeLists.txt)
- [slides/cudagemm/cloth.cu](slides/cudagemm/cloth.cu)
- [slides/moderncuda/CMakeLists.txt](slides/moderncuda/CMakeLists.txt)
- [slides/moderncuda/README.md](slides/moderncuda/README.md)
- [slides/moderncuda/cudapp.cuh](slides/moderncuda/cudapp.cuh)
- [slides/moderncuda/debug.hpp](slides/moderncuda/debug.hpp)
- [slides/moderncuda/example/example.cu](slides/moderncuda/example/example.cu)
- [slides/moderncuda/example/kernel.cu](slides/moderncuda/example/kernel.cu)
- [slides/moderncuda/example/kernel.ptx](slides/moderncuda/example/kernel.ptx)
- [slides/moderncuda/main.cu](slides/moderncuda/main.cu)
- [slides/moderncuda/tinybench.cpp](slides/moderncuda/tinybench.cpp)
- [slides/moderncuda/tinybench.hpp](slides/moderncuda/tinybench.hpp)
- [slides/moderncuda/try_fix_amx.hpp](slides/moderncuda/try_fix_amx.hpp)
- [slides/uncommon/README.md](slides/uncommon/README.md)
- [tools/concat.sh](tools/concat.sh)

</details>



This document provides an overview of CUDA programming concepts and usage within the parallel computing course. CUDA (Compute Unified Device Architecture) is NVIDIA's parallel computing platform and API model that enables developers to use NVIDIA GPUs for general-purpose computing. The page covers CUDA fundamentals, setup procedures, memory management, kernel programming, and practical examples from the course codebase.

## Introduction to CUDA

CUDA enables developers to leverage GPUs for general-purpose parallel computing. In this course, CUDA is used to implement parallel algorithms with focus on modern C++ integration.

Key features of CUDA programming:
- Use of specialized hardware (GPUs) for data-parallel computation
- Programming model specifically designed for parallel processing
- Ability to achieve significant performance gains for suitable workloads

Sources: [slides/moderncuda/README.md:1-10]()

## CUDA Execution Model

CUDA code is organized into functions that execute either on the CPU (host) or GPU (device). Understanding the execution model is essential for effective CUDA programming.

### CUDA Function Types

CUDA defines three function type qualifiers that determine where the function executes:

| Function Type | Executed On | Called From | Qualifier |
|---------------|-------------|-------------|-----------|
| Host | CPU | CPU only | `__host__` |
| Device | GPU | GPU only | `__device__` |
| Global | GPU | CPU or GPU | `__global__` |

- `__host__` functions: Standard C++ functions executed on the CPU
- `__device__` functions: Execute on the GPU, callable only from GPU code
- `__global__` functions: Special functions (kernels) that execute on the GPU but are called from CPU code

Functions without qualifiers default to `__host__` only. Functions can also be declared with both `__host__ __device__` to generate code for both environments.

Sources: [slides/moderncuda/README.md:290-307](), [slides/moderncuda/example/example.cu:4-16]()

### GPU Thread Organization

```mermaid
flowchart TD
    subgraph "CUDA Program Execution Hierarchy"
        Grid["Grid"] --> B1["Block (0,0)"]
        Grid --> B2["Block (1,0)"]
        Grid --> B3["Block (0,1)"]
        Grid --> B4["Block (1,1)"]
        
        B1 --> T1["Thread (0,0)"]
        B1 --> T2["Thread (1,0)"]
        B1 --> T3["Thread (0,1)"]
        B1 --> T4["Thread (1,1)"]
        
        T1 --> K["Kernel Code Execution"]
    end
```

CUDA organizes parallel execution into a hierarchy:

1. **Grid**: The entire workload, consisting of multiple blocks
2. **Block**: A group of threads that can synchronize and share memory
3. **Thread**: The basic unit of execution

CUDA provides built-in variables to identify threads:
- `threadIdx.x`, `threadIdx.y`, `threadIdx.z`: Thread index within a block
- `blockIdx.x`, `blockIdx.y`, `blockIdx.z`: Block index within the grid
- `blockDim.x`, `blockDim.y`, `blockDim.z`: Block dimensions (number of threads)
- `gridDim.x`, `gridDim.y`, `gridDim.z`: Grid dimensions (number of blocks)

These variables are used to distribute work among threads, as seen in kernel functions throughout the codebase.

Sources: [slides/moderncuda/README.md:306-316](), [09/01_texture/08/main.cu:11-15]()

## CUDA Development Environment

### Hardware Requirements

CUDA requires NVIDIA GPU hardware for execution:
- Minimum: GTX 1060 or equivalent (older cards can work but with limited feature support)
- Recommended: Modern NVIDIA GPUs for better performance and feature support

### Software Setup

CUDA development requires:
1. NVIDIA GPU drivers
2. CUDA Toolkit (includes NVCC compiler)

The specific installation steps depend on your operating system, with examples provided in the course materials for Linux.

Sources: [slides/moderncuda/README.md:8-21]()

### CMake Configuration

The codebase uses CMake to configure CUDA projects. Key CMake settings include:

```cmake
# Set C++ and CUDA standard versions
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CUDA_STANDARD 20)

# Enable modern C++ features in CUDA
set(CMAKE_CUDA_FLAGS "${CMAKE_CUDA_FLAGS} --expt-relaxed-constexpr --expt-extended-lambda")

# Set target architecture
set(CMAKE_CUDA_ARCHITECTURES native)  # Automatically detect GPU architecture

# Enable CUDA in project
project(ProjectName LANGUAGES CXX CUDA)
```

Important CMake options:
- `CMAKE_CUDA_STANDARD`: Sets the CUDA C++ version
- `CMAKE_CUDA_ARCHITECTURES`: Sets target GPU architecture (varies by GPU generation)
- `--expt-relaxed-constexpr`: Allows `constexpr` functions to be used in device code
- `--expt-extended-lambda`: Enables lambda expressions with device qualifiers

Sources: [slides/moderncuda/CMakeLists.txt:1-31](), [slides/moderncuda/README.md:128-204]()

## CUDA Memory Model

CUDA has a complex memory hierarchy that developers must understand to optimize performance.

```mermaid
flowchart TD
    subgraph "CUDA Memory Hierarchy"
        CPU["CPU Memory"] <--> GM["Global Memory"]
        GM <--> L2["L2 Cache"]
        L2 <--> SM1["SM 1"]
        L2 <--> SM2["SM 2"]
        L2 <--> SM3["SM 3"]
        L2 <--> SMn["SM n"]
        
        SM1 --> Shared1["Shared Memory"]
        SM1 --> Reg1["Registers"]
        SM1 --> L11["L1 Cache"]
        
        subgraph "Special Memory Types"
            TM["Texture Memory"]
            CM["Constant Memory"]
        end
        
        GM <--> TM
        GM <--> CM
    end
```

### Memory Types

| Memory Type | Scope | Lifetime | Access Speed | Cache |
|-------------|-------|----------|--------------|-------|
| Global | All threads/blocks | Application | Slowest | Yes |
| Shared | All threads in block | Block | Fast | N/A |
| Registers | Thread only | Thread | Fastest | N/A |
| Texture | All threads/blocks | Application | Fast for 2D/3D access | Yes (specialized) |
| Constant | All threads/blocks | Application | Fast (read-only) | Yes |

### Memory Management in the Codebase

The course provides several wrapper classes to simplify CUDA memory management:

1. **CudaArray**: Base template class for managing 3D CUDA arrays
   ```cpp
   template <class T>
   struct CudaArray : DisableCopy {
       cudaArray *m_cuArray{};
       uint3 m_dim{};
       
       explicit CudaArray(uint3 const &_dim);
       void copyIn(T const *_data);
       void copyOut(T *_data);
       ~CudaArray();
   };
   ```

2. **CudaSurface**: Extends CudaArray with surface object functionality
   ```cpp
   template <class T>
   struct CudaSurface : CudaArray<T> {
       cudaSurfaceObject_t m_cuSuf{};
       
       explicit CudaSurface(uint3 const &_dim);
       CudaSurfaceAccessor<T> accessSurface() const;
       ~CudaSurface();
   };
   ```

3. **CudaTexture**: Extends CudaSurface with texture object functionality
   ```cpp
   template <class T>
   struct CudaTexture : CudaSurface<T> {
       cudaTextureObject_t m_cuTex{};
       
       explicit CudaTexture(uint3 const &_dim, Parameters const &_args = {});
       CudaTextureAccessor<T> accessTexture() const;
       ~CudaTexture();
   };
   ```

These classes provide RAII-compliant memory management, ensuring proper allocation and deallocation of CUDA resources.

Sources: [09/01_texture/08/CudaArray.cuh:12-141](), [slides/moderncuda/cudapp.cuh:48-113]()

## CUDA Kernel Programming

### Writing and Launching Kernels

Kernels are special functions that execute on the GPU and are declared with the `__global__` qualifier. They have void return type and are launched with a special syntax:

```cpp
// Kernel definition
__global__ void myKernel(int *data, int size) {
    int idx = blockIdx.x * blockDim.x + threadIdx.x;
    if (idx < size) {
        data[idx] *= 2;  // Double each element
    }
}

// Kernel launch
myKernel<<<numBlocks, threadsPerBlock>>>(d_data, dataSize);
```

The `<<<...>>>` syntax specifies the execution configuration:
- First parameter: Number of blocks (can be 1D, 2D, or 3D using dim3)
- Second parameter: Number of threads per block (can be 1D, 2D, or 3D using dim3)
- Optional third parameter: Shared memory size in bytes
- Optional fourth parameter: CUDA stream ID

Sources: [slides/moderncuda/main.cu:7-16](), [09/01_texture/08/main.cu:11-30]()

### Kernel Patterns in the Codebase

The repository contains several kernel patterns that demonstrate common CUDA programming techniques:

1. **Grid-Stride Pattern**: Process elements with thread indices larger than the grid size
   ```cpp
   __global__ void kernelFunction(float *data, int n) {
       int idx = blockIdx.x * blockDim.x + threadIdx.x;
       for (int i = idx; i < n; i += blockDim.x * gridDim.x) {
           // Process data[i]
       }
   }
   ```

2. **Per-Element Processing**: Each thread processes one array element
   ```cpp
   __global__ void kernelFunction(float *data, int n) {
       int idx = blockIdx.x * blockDim.x + threadIdx.x;
       if (idx < n) {
           // Process data[idx]
       }
   }
   ```

3. **Stencil Operations**: Access neighboring elements for computation
   ```cpp
   __global__ void stencilKernel(float *in, float *out, int n) {
       int idx = blockIdx.x * blockDim.x + threadIdx.x;
       if (idx > 0 && idx < n-1) {
           out[idx] = 0.25f * in[idx-1] + 0.5f * in[idx] + 0.25f * in[idx+1];
       }
   }
   ```

The course's fluid simulation code provides extensive examples of these patterns, particularly in the stencil operations for fluid dynamics calculations.

Sources: [09/01_texture/08/main.cu:44-61](), [09/01_texture/08/main.cu:111-124]()

## Advanced CUDA Features

### Texture Memory

Texture memory provides specialized caching for spatial data access patterns, making it ideal for applications like image processing and fluid simulation.

The codebase includes wrapper classes for texture memory:

```mermaid
classDiagram
    class DisableCopy {
        +DisableCopy()
    }
    class CudaArray~T~ {
        +cudaArray* m_cuArray
        +uint3 m_dim
        +CudaArray(uint3)
        +copyIn(T* data)
        +copyOut(T* data)
        +~CudaArray()
    }
    class CudaSurface~T~ {
        +cudaSurfaceObject_t m_cuSuf
        +CudaSurface(uint3)
        +accessSurface()
        +~CudaSurface()
    }
    class CudaTexture~T~ {
        +cudaTextureObject_t m_cuTex
        +CudaTexture(uint3, Parameters)
        +accessTexture()
        +~CudaTexture()
    }
    
    DisableCopy <|-- CudaArray
    CudaArray <|-- CudaSurface
    CudaSurface <|-- CudaTexture
```

The SmokeSim class in the codebase demonstrates how texture memory is used for fluid simulation:

```cpp
struct SmokeSim : DisableCopy {
    std::unique_ptr<CudaTexture<float4>> vel;      // Velocity field
    std::unique_ptr<CudaTexture<float>> clr;       // Color field
    std::unique_ptr<CudaTexture<float>> tmp;       // Temperature field
    // ...
};
```

Sources: [09/01_texture/08/CudaArray.cuh:93-141](), [09/01_texture/08/main.cu:231-267]()

### CUDA Streams

CUDA streams allow for concurrent execution of operations on the GPU. The codebase includes a CudaStream class that wraps CUDA stream functionality:

```cpp
struct CudaStream {
    // ...
    cudaStream_t get() const;
    void synchronize() const;
    CudaEvent event() const;
    void wait(CudaEvent const &event) const;
    // ...
};
```

Streams enable asynchronous operations and can improve performance by overlapping computation and data transfers.

Sources: [09/01_texture/08/CudaStream.cuh:10-105](), [slides/moderncuda/cudapp.cuh:468-548]()

### Error Handling

The course demonstrates robust error handling for CUDA operations using C++ exceptions and macros:

```cpp
#define CHECK_CUDA(expr) \
    do { \
        cudaError_t err = (expr); \
        if (err != cudaSuccess) [[unlikely]] { \
            ::cudapp::throwCudaError(err, __FILE__, __LINE__); \
        } \
    } while (0)
```

This macro checks the return value of CUDA API calls and throws an exception with detailed information if an error occurs.

Sources: [slides/moderncuda/cudapp.cuh:40-46](), [slides/cudagemm/cloth.cu:9-17]()

## Modern C++ Integration with CUDA

### C++20 Features in CUDA

The course shows how to use modern C++ with CUDA through compiler flags and proper configuration:

```cmake
set(CMAKE_CUDA_STANDARD 20)  # Use C++20 features in CUDA
set(CMAKE_CUDA_FLAGS "${CMAKE_CUDA_FLAGS} --expt-relaxed-constexpr --expt-extended-lambda")
```

Key C++20 features usable in CUDA (with appropriate flags):
- Constexpr functions in device code
- Lambda expressions with device annotations
- Template metaprogramming
- Some STL containers (if they meet device code constraints)

Sources: [slides/moderncuda/README.md:144-157](), [slides/moderncuda/CMakeLists.txt:3-6]()

### Lambda Expressions

The course demonstrates how to use lambda expressions in CUDA:

```cpp
auto device_lambda = [] __device__ (int i) {
    return i * 2;
};
```

The `__device__` qualifier ensures the lambda executes on the GPU. This requires the `--expt-extended-lambda` compiler flag.

Sources: [slides/moderncuda/README.md:173](), [slides/moderncuda/example/example.cu:21-23]()

### CUDA Limitations

While modern CUDA supports many C++ features, there are limitations:

- Not all STL containers work in device code
- Exceptions (`try`/`catch`/`throw`) aren't supported in device code
- Device code can't use I/O facilities like `std::cout`
- Dynamic polymorphism (virtual functions) may have performance implications

Sources: [slides/moderncuda/README.md:149-157]()

## Practical Example: Fluid Simulation

The course includes a fluid simulation implementation that demonstrates many CUDA programming concepts:

```mermaid
flowchart TD
    subgraph "SmokeSim Class Workflow"
        Init["Initialize Fields:\n- Velocity\n- Temperature\n- Color\n- Pressure"]
        Advect["advection()\nMove fields along velocity"]
        Project["projection()\nPressure solve for incompressibility"]
        Step["step()\nMain simulation loop"]
        
        Init --> Step
        Step --> Advect
        Step --> Project
        Advect --> Vel["vel, tmp, clr Textures"]
        Project --> Div["Divergence Calculation"]
        Div --> Solve["Poisson Equation Solver"]
        Solve --> SubG["Subgradient Calculation"]
    end
```

The SmokeSim class shows how CUDA is used for complex simulations:

1. **Memory Management**: Uses `CudaTexture` and `CudaSurface` for efficient data storage
2. **Kernel Organization**: Separates simulation into discrete steps (advection, projection)
3. **Algorithm Implementation**: Implements numerical methods using CUDA kernels

Key kernels include:
- `advect_kernel`: Moves fluid properties along the velocity field
- `divergence_kernel`: Computes the divergence of the velocity field
- `heatup_kernel`: Updates velocity based on temperature and color
- `subgradient_kernel`: Applies pressure gradient to enforce incompressibility

Sources: [09/01_texture/08/main.cu:231-362](), [09/01_texture/08/main.cu:11-30](), [09/01_texture/08/main.cu:63-81]()

## Conclusion

CUDA programming provides powerful tools for parallel computing on NVIDIA GPUs. The course demonstrates how to effectively use CUDA with modern C++ features, emphasizing:

1. Understanding the CUDA execution model (host/device functions, thread hierarchy)
2. Managing GPU memory efficiently with appropriate abstractions
3. Implementing parallel algorithms using CUDA kernels
4. Integrating modern C++ features with CUDA programming
5. Building complex applications like fluid simulations

For more information on specific CUDA applications, see:
- [CUDA Smoke Simulation](#5.2)
- [CUDA Texture and Surface Access](#5.3)
- [Stencil Operations with CUDA](#5.4)

Sources: [slides/moderncuda/README.md:1-10](), [09/01_texture/08/main.cu:231-324]()

---

# Page: Modern CUDA Development

# Modern CUDA Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/cudagemm/CMakeLists.txt](slides/cudagemm/CMakeLists.txt)
- [slides/cudagemm/cloth.cu](slides/cudagemm/cloth.cu)
- [slides/moderncuda/CMakeLists.txt](slides/moderncuda/CMakeLists.txt)
- [slides/moderncuda/README.md](slides/moderncuda/README.md)
- [slides/moderncuda/cudapp.cuh](slides/moderncuda/cudapp.cuh)
- [slides/moderncuda/debug.hpp](slides/moderncuda/debug.hpp)
- [slides/moderncuda/example/example.cu](slides/moderncuda/example/example.cu)
- [slides/moderncuda/example/kernel.cu](slides/moderncuda/example/kernel.cu)
- [slides/moderncuda/example/kernel.ptx](slides/moderncuda/example/kernel.ptx)
- [slides/moderncuda/main.cu](slides/moderncuda/main.cu)
- [slides/moderncuda/tinybench.cpp](slides/moderncuda/tinybench.cpp)
- [slides/moderncuda/tinybench.hpp](slides/moderncuda/tinybench.hpp)
- [slides/moderncuda/try_fix_amx.hpp](slides/moderncuda/try_fix_amx.hpp)
- [slides/uncommon/README.md](slides/uncommon/README.md)

</details>



## Purpose and Scope

This document describes modern CUDA development practices that integrate contemporary C++ features with NVIDIA's CUDA platform. It focuses on how to set up a development environment, understand the CUDA execution model, leverage C++20 features in CUDA code, and utilize utility wrappers for simpler, more maintainable GPU programming. For specific CUDA implementations like the Smoke Simulation, see [CUDA Smoke Simulation](#5.2). For information about texture and surface handling, see [CUDA Texture and Surface Access](#5.3).

## CUDA Development Environment Setup

Setting up a proper CUDA development environment requires both hardware and software components optimized for GPU programming.

### Hardware and Software Requirements

- **Hardware**: Minimum GTX 1060 or equivalent GPU recommended
- **Software**: Latest CUDA Toolkit (12.5 used in course materials) for C++20 support

```mermaid
flowchart TD
    subgraph "CUDA Development Setup"
        HW["Hardware Requirements"]
        SW["Software Requirements"]
        ENV["Environment Configuration"]
    end
    
    HW --> |"Minimum GTX 1060"| GPU["NVIDIA GPU"]
    SW --> |"CUDA 12.5+"| TOOLKIT["CUDA Toolkit"]
    SW --> |"g++-13"| COMPILER["C++ Compiler"]
    ENV --> PATH["PATH Environment"]
    ENV --> VARS["NVCC_CCBIN Variable"]
    
    PATH --> |"points to"| NVCC["nvcc Compiler"]
    VARS --> |"points to"| COMPILER
    TOOLKIT --> NVCC
```

Sources: [slides/moderncuda/README.md:8-101]()

### CMake Configuration for CUDA

Proper CMake configuration is crucial for modern CUDA development. Key settings include:

| CMake Option | Description | Example |
|--------------|-------------|---------|
| CMAKE_CUDA_COMPILER | Path to nvcc | /opt/cuda/bin/nvcc |
| CMAKE_CUDA_STANDARD | CUDA C++ version | 20 |
| CMAKE_CUDA_FLAGS | Compiler flags | --expt-relaxed-constexpr --expt-extended-lambda |
| CMAKE_CUDA_ARCHITECTURES | GPU architecture version | 86 for RTX 30xx series |
| CMAKE_CUDA_SEPARABLE_COMPILATION | Enables separate compilation | ON/OFF |

A typical CMake configuration would look like:

```mermaid
graph TD
    subgraph "CMake Workflow for CUDA Projects"
        A["Set Minimum CMake Version"]
        B["Configure C++/CUDA Standards"]
        C["Set CUDA Flags"]
        D["Set Architecture Version"]
        E["Project Declaration"]
        F["Add Source Files"]
        G["Link Libraries"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

Sources: [slides/moderncuda/CMakeLists.txt:1-31](), [slides/cudagemm/CMakeLists.txt:1-16]()

## CUDA Programming Model

CUDA combines host (CPU) code with device (GPU) code through a unified programming model. Understanding the different function types and execution hierarchy is essential.

### Function Types in CUDA

CUDA extends C++ with function qualifiers that determine where code executes:

```mermaid
classDiagram
    class "Function Types" {
        __host__
        __device__
        __global__
    }
    
    class "__host__ functions" {
        +Executed on CPU
        +Called from CPU only
        +Full C++ standard library
    }
    
    class "__device__ functions" {
        +Executed on GPU
        +Called from GPU only
        +Limited standard library
        +Constexpr functions available
    }
    
    class "__global__ functions" {
        +Executed on GPU
        +Called from CPU
        +Limited standard library
        +Acts as kernel entry point
    }
    
    "Function Types" --> "__host__ functions"
    "Function Types" --> "__device__ functions" 
    "Function Types" --> "__global__ functions"
```

Sources: [slides/moderncuda/README.md:284-307](), [slides/moderncuda/example/example.cu:4-25]()

### Execution Hierarchy

CUDA uses a hierarchical execution model to organize parallel computations:

```mermaid
flowchart TD
    subgraph "CUDA Execution Hierarchy"
        K["Kernel"] --> G["Grid"]
        G --> B["Blocks"]
        B --> T["Threads"]
    end
    
    subgraph "Launch Syntax"
        L1["kernel<<<gridDim, blockDim>>>()"]
        L2["cudaLaunchKernel()"]
        L3["cudaLaunchKernelEx()"]
    end
    
    K --> L1
    K --> L2
    K --> L3
    
    subgraph "Thread Identification"
        ID1["blockIdx"]
        ID2["threadIdx"]
        ID3["gridDim"]
        ID4["blockDim"]
    end
    
    T --> ID1
    T --> ID2
    G --> ID3
    B --> ID4
```

This hierarchy allows for:
- **Grid**: Collection of blocks, represents one kernel invocation
- **Block**: Collection of threads that can synchronize and share memory
- **Thread**: Individual execution unit, runs the kernel code

Sources: [slides/moderncuda/README.md:308-316](), [slides/moderncuda/main.cu:6-26]()

## Modern C++ Features in CUDA

CUDA C++ supports most modern C++ features when proper compiler flags are used.

### C++20 Support

Modern CUDA development embraces C++20 features:

```mermaid
graph TD
    subgraph "C++20 Features in CUDA"
        CONST["constexpr Support"]
        LAMBDA["Extended Lambda"]
        CONTAINERS["constexpr Containers"]
        VECTOR["std::vector in device code"]
        TUPLE["std::tuple in device code"]
        VARIANT["std::variant in device code"]
    end
    
    FLAGS["Compiler Flags"] --> |"--expt-relaxed-constexpr"| CONST
    FLAGS --> |"--expt-extended-lambda"| LAMBDA
    
    CONST --> |"enables"| CONTAINERS
    CONTAINERS --> VECTOR
    CONTAINERS --> TUPLE
    CONTAINERS --> VARIANT
```

Key enablers for modern C++ in CUDA:
- `--expt-relaxed-constexpr`: Makes `constexpr` functions usable in both host and device code
- `--expt-extended-lambda`: Allows lambdas to be decorated with `__device__` attribute

Sources: [slides/moderncuda/README.md:145-157](), [slides/moderncuda/README.md:168-174](), [slides/moderncuda/example/example.cu:12-25]()

### Host/Device Code Compatibility

Understanding what C++ features can be used in device code:

| Feature | Host Code | Device Code | Notes |
|---------|-----------|-------------|-------|
| Standard I/O | ✓ | Limited | `printf` works in device code |
| STL Containers | ✓ | Limited | `constexpr` containers work |
| Dynamic Memory | ✓ | ✓ | Via device `malloc` and `new` |
| Templates | ✓ | ✓ | Fully supported |
| Lambdas | ✓ | ✓ | With extended lambda flag |
| Exceptions | ✓ | ✗ | Not supported in device code |

Sources: [slides/moderncuda/README.md:145-157]()

## CUDA C++ Utility Wrappers

The codebase provides C++ utility wrappers around CUDA C APIs to improve safety and developer experience.

### Error Handling

Modern error handling with exceptions and error codes:

```mermaid
classDiagram
    class "cudapp" {
        +cudaErrorCategory()
        +makeCudaErrorCode()
        +throwCudaError()
        +CHECK_CUDA macro
    }
    
    class "std::error_code" {
        +category()
        +message()
        +value()
    }
    
    class "std::system_error" {
        +code()
        +what()
    }
    
    "cudapp" --> "std::error_code": creates
    "cudapp" --> "std::system_error": throws
```

Sources: [slides/moderncuda/cudapp.cuh:17-46]()

### Memory Management Wrappers

Resource management through C++ RAII patterns:

```mermaid
classDiagram
    class "CudaAllocator~T~" {
        +allocate()
        +deallocate()
        +construct()
        +destroy()
    }
    
    class "Arena Types" {
        +CudaHostArena
        +CudaDeviceArena
        +CudaManagedArena
        +CudaAsyncDeviceArena
        +CudaAsyncPoolDeviceArena
    }
    
    class "CudaVector~T~" {
        +Using std::vector with CudaAllocator
    }
    
    "CudaAllocator~T~" --> "Arena Types": inherits from
    "CudaVector~T~" --> "CudaAllocator~T~": uses
```

Sources: [slides/moderncuda/cudapp.cuh:48-76](), [slides/moderncuda/cudapp.cuh:404-471]()

### Resource Management

Safe CUDA resource handling with RAII-style wrappers:

```mermaid
classDiagram
    class "GenericResourcePtr~Ptr~" {
        +get()
        +operator Ptr()
        +operator bool()
    }
    
    class "CudaMemPool" {
        +Builder pattern
        +getDeviceMemPool()
        +getAttribute()
        +setAttribute()
        +trimTo()
    }
    
    class "CudaEvent" {
        +Builder pattern
        +join()
        +joinReady()
        +elapsedMillis()
    }
    
    class "CudaStream" {
        +Builder pattern
        +nullStream()
        +copy methods
        +record()
        +wait()
        +join()
        +joinAsync()
    }
    
    "CudaMemPool" --> "GenericResourcePtr~Ptr~": inherits
    "CudaEvent" --> "GenericResourcePtr~Ptr~": inherits
    "CudaStream" --> "GenericResourcePtr~Ptr~": inherits
```

This diagram shows the C++ wrapper classes that encapsulate CUDA resources, providing safe and easy management through RAII techniques.

Sources: [slides/moderncuda/cudapp.cuh:115-402]()

## Best Practices

### Performance Optimization

- Use the `CudaAllocator` for memory management to ensure proper release of resources
- Utilize streams for concurrent execution of kernels and asynchronous memory operations
- Select appropriate GPU architecture with `CMAKE_CUDA_ARCHITECTURES` for optimized performance
- Leverage events for precise timing and synchronization

### Development Workflow

- Use CMake for cross-platform build management
- Enable modern C++ features with appropriate compiler flags
- Maintain clear separation between host and device code
- Utilize RAII-style resource management through provided wrappers

Sources: [slides/moderncuda/README.md:239-249](), [slides/moderncuda/main.cu:12-32]()

## Benchmarking

The codebase includes a benchmarking utility for performance measurements:

```mermaid
classDiagram
    class "tinybench::State" {
        +iterations()
        +times()
        +set_max_time()
        +set_deviation_filter()
        +set_items_processed()
    }
    
    class "tinybench::Reporter" {
        +run_entry()
        +run_all()
        +report_state()
        +write_report()
    }
    
    class "Reporter Types" {
        +makeConsoleReporter()
        +makeCSVReporter()
        +makeSVGReporter()
        +makeNullReporter()
        +makeMultipleReporter()
    }
    
    class "BENCHMARK Macro" {
        +Define custom benchmarks
    }
    
    "tinybench::Reporter" --> "Reporter Types": creates
    "BENCHMARK Macro" --> "tinybench::State": uses
    "tinybench::Reporter" --> "tinybench::State": processes
```

The benchmarking system allows for precise measurement of CUDA kernel performance and memory operations.

Sources: [slides/moderncuda/tinybench.hpp:21-320](), [slides/moderncuda/tinybench.cpp:1-4]()

## CUDA Runtime and Driver APIs

CUDA provides two main API sets:

- **Runtime API**: Higher-level, easier to use, suitable for most applications
- **Driver API**: Lower-level, more control, required for advanced use cases

The course materials focus primarily on the Runtime API, accessed through `<cuda_runtime.h>`.

Sources: [slides/moderncuda/README.md:254-272]()

---

# Page: CUDA Smoke Simulation

# CUDA Smoke Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08/include/CudaAllocator.h](08/include/CudaAllocator.h)
- [09/01_texture/01/CMakeLists.txt](09/01_texture/01/CMakeLists.txt)
- [09/01_texture/01/CudaArray.cuh](09/01_texture/01/CudaArray.cuh)
- [09/01_texture/01/main.cu](09/01_texture/01/main.cu)
- [09/01_texture/01/writevdb.cpp](09/01_texture/01/writevdb.cpp)
- [09/01_texture/01/writevdb.h](09/01_texture/01/writevdb.h)
- [09/01_texture/08/CMakeLists.txt](09/01_texture/08/CMakeLists.txt)
- [09/01_texture/08/CudaArray.cuh](09/01_texture/08/CudaArray.cuh)
- [09/01_texture/08/CudaStream.cuh](09/01_texture/08/CudaStream.cuh)
- [09/01_texture/08/main.cu](09/01_texture/08/main.cu)
- [09/01_texture/08/writevdb.cpp](09/01_texture/08/writevdb.cpp)
- [09/01_texture/08/writevdb.h](09/01_texture/08/writevdb.h)
- [09/include/CudaAllocator.h](09/include/CudaAllocator.h)
- [09/include/helper_cuda.h](09/include/helper_cuda.h)
- [09/include/helper_math.h](09/include/helper_math.h)
- [09/include/helper_string.h](09/include/helper_string.h)
- [09/include/ticktock.h](09/include/ticktock.h)
- [09/include/wangsrng.h](09/include/wangsrng.h)
- [09/include/ycmcudahelp.h](09/include/ycmcudahelp.h)
- [09/slides.pptx](09/slides.pptx)
- [tools/concat.sh](tools/concat.sh)

</details>



This document provides a comprehensive overview of the CUDA-based smoke simulation system implemented in the course repository. The smoke simulation demonstrates advanced CUDA programming concepts including texture memory, surface memory, and parallel fluid dynamics computation. For information about other CUDA texture usage, see [CUDA Texture and Surface Access](#5.3), and for stencil operations, see [Stencil Operations with CUDA](#5.4).

## System Overview

The smoke simulation implements a grid-based fluid solver using the Stable Fluids approach introduced by Jos Stam. It uses a fixed Eulerian grid to simulate smoke as an incompressible fluid, tracking density, velocity, and temperature fields. The simulation leverages CUDA's parallel processing capabilities to efficiently compute fluid dynamics on the GPU.

```mermaid
graph TD
    subgraph "Simulation Architecture"
        SmokeSim["SmokeSim Class"]
        Advection["Advection Step"]
        Projection["Projection Step"]
        Output["Output Visualization"]
    end

    SmokeSim --> Advection
    SmokeSim --> Projection
    SmokeSim --> Output

    subgraph "Data Fields"
        VelocityField["Velocity Field (vel)"]
        DensityField["Density Field (clr)"]
        TemperatureField["Temperature Field (tmp)"]
        PressureField["Pressure Field (pre)"]
        DivergenceField["Divergence Field (div)"]
    end

    SmokeSim --- VelocityField
    SmokeSim --- DensityField
    SmokeSim --- TemperatureField
    SmokeSim --- PressureField
    SmokeSim --- DivergenceField

    subgraph "CUDA Memory Model"
        CudaTexture["CUDA Texture Objects"]
        CudaSurface["CUDA Surface Objects"]
        CudaArray["CUDA Arrays"]
    end

    VelocityField --- CudaTexture
    DensityField --- CudaTexture
    VelocityField --- CudaSurface
    DensityField --- CudaSurface
    CudaTexture --- CudaArray
    CudaSurface --- CudaArray
```

Sources: [09/01_texture/01/main.cu:94-149](), [09/01_texture/08/main.cu:231-354]()

## Core Components

The smoke simulation consists of these core components:

### SmokeSim Class

The `SmokeSim` class encapsulates the entire simulation, managing all data fields and simulation steps.

```mermaid
classDiagram
    class SmokeSim {
        +unsigned int n
        +CudaTexture vel
        +CudaTexture velNext
        +CudaTexture clr
        +CudaTexture clrNext
        +CudaTexture tmp
        +CudaTexture tmpNext
        +CudaSurface loc
        +CudaSurface div
        +CudaSurface pre
        +advection()
        +projection()
        +calc_loss()
    }
```

Sources: [09/01_texture/01/main.cu:94-149](), [09/01_texture/08/main.cu:231-354]()

### Data Fields and Memory Management

The simulation manages several 3D field grids representing different physical properties:

| Field | Description | Storage Type |
|-------|-------------|--------------|
| `vel` | Velocity field | CudaTexture<float4> |
| `clr` | Density/color field | CudaTexture<float> |
| `tmp` | Temperature field | CudaTexture<float> |
| `loc` | Location field for advection | CudaSurface<float4> |
| `div` | Divergence field | CudaSurface<float> |
| `pre` | Pressure field | CudaSurface<float> |
| `bound` | Boundary field | CudaSurface<char> |

All these fields are stored in CUDA memory using specialized data structures:

1. `CudaArray`: Base container for 3D data on the GPU
2. `CudaTexture`: Wrapper around CUDA texture objects for hardware-accelerated interpolated reading
3. `CudaSurface`: Wrapper around CUDA surface objects for random-access writing

Sources: [09/01_texture/01/main.cu:98-105](), [09/01_texture/08/main.cu:232-262](), [09/01_texture/01/CudaArray.cuh:22-215](), [09/01_texture/08/CudaArray.cuh:13-141]()

## Simulation Algorithm

The simulation follows the Stable Fluids algorithm with these main steps:

```mermaid
flowchart TD
    Start["Simulation Step"] --> Advection["Advection:\nMove quantities through velocity field"]
    Advection --> Diffusion["Diffusion:\nSimulate viscosity effects"]
    Diffusion --> External["External Forces:\nAdd forces (e.g., buoyancy)"]
    External --> Projection["Projection:\nEnforce incompressibility"]
    Projection --> End["End Step"]
```

Sources: [09/01_texture/01/main.cu:119-148](), [09/01_texture/08/main.cu:325-331]()

### Advection

Advection is the process of moving quantities (like density and temperature) through the fluid according to the velocity field. The implementation uses a semi-Lagrangian approach:

1. For each grid point, trace a particle backward through the velocity field
2. Sample the source quantities at the traced location
3. Assign the sampled values to the current grid point

The core advection kernel:

```mermaid
flowchart LR
    subgraph "advect_kernel"
        A[Read current velocity]
        B[Compute previous position]
        C[Write to location field]
    end
    
    subgraph "resample_kernel"
        D[Read location field]
        E[Sample source field at location]
        F[Write to destination field]
    end
    
    A --> B --> C --> D --> E --> F
```

Sources: [09/01_texture/01/main.cu:10-30](), [09/01_texture/08/main.cu:11-42](), [09/01_texture/01/main.cu:119-126](), [09/01_texture/08/main.cu:309-323]()

### Projection

Projection enforces the incompressibility of the fluid by solving the Poisson equation for pressure and then subtracting the pressure gradient from the velocity field:

1. Compute the divergence of the velocity field
2. Solve the pressure equation using an iterative method (Jacobi or RBGS)
3. Subtract the gradient of the pressure from the velocity field

```mermaid
flowchart TD
    subgraph "projection()"
        A["Calculate divergence"]
        B["Solve pressure equation"]
        C["Subtract pressure gradient"]
    end
    
    A --> B --> C
    
    subgraph "Pressure Solvers"
        J["Jacobi iteration (basic)"]
        R["Red-Black Gauss-Seidel (advanced)"]
        M["Multigrid method (advanced)"]
    end
    
    B --> J
    B --> R
    B --> M
```

Sources: [09/01_texture/01/main.cu:32-92](), [09/01_texture/01/main.cu:128-137](), [09/01_texture/08/main.cu:63-144](), [09/01_texture/08/main.cu:302-307]()

## CUDA Implementation Details

### CUDA Kernels

The simulation uses several CUDA kernels to implement the fluid dynamics:

| Kernel | Purpose |
|--------|---------|
| `advect_kernel` | Traces particles backward through velocity field |
| `resample_kernel` | Samples source field at traced locations |
| `divergence_kernel` | Computes the divergence of the velocity field |
| `jacobi_kernel` | Implements Jacobi iteration for pressure solve |
| `rbgs_kernel` | Implements Red-Black Gauss-Seidel method |
| `subgradient_kernel` | Subtracts pressure gradient from velocity |
| `decay_kernel` | Handles diffusion and density/temperature decay |
| `heatup_kernel` | Adds buoyancy forces based on temperature |

Sources: [09/01_texture/01/main.cu:10-92](), [09/01_texture/08/main.cu:11-229]()

### Texture and Surface Access

The simulation leverages CUDA's texture and surface memory for efficient data access:

```mermaid
flowchart LR
    subgraph "Memory Access Patterns"
        T["Texture Access\n(Interpolated Reading)"]
        S["Surface Access\n(Direct Writing)"]
    end
    
    subgraph "Hardware Benefits"
        I["Hardware Interpolation"]
        C["Cache Optimization"]
        B["Boundary Handling"]
    end
    
    T --> I
    T --> C
    T --> B
    S --> C
```

- Texture memory provides hardware-accelerated trilinear interpolation, which is crucial for the semi-Lagrangian advection
- Surface memory allows direct writing to 3D arrays
- Both provide optimized caching for 3D spatial locality
- Texture memory automatically handles boundary conditions

Sources: [09/01_texture/01/CudaArray.cuh:84-201](), [09/01_texture/08/CudaArray.cuh:52-141]()

### RBGS and Multigrid Methods

The advanced implementation uses more sophisticated numerical methods:

1. **Red-Black Gauss-Seidel (RBGS)**: A variant of the Gauss-Seidel method that updates grid points in a checkerboard pattern, allowing for parallelization
2. **Multigrid Method**: A hierarchical approach that solves the pressure equation on multiple resolution levels to accelerate convergence

```mermaid
flowchart TD
    subgraph "Multigrid V-Cycle"
        R["Restrict problem to coarser grid"]
        S["Solve on coarse grid"]
        P["Prolongate solution to finer grid"]
        C["Correct solution"]
    end
    
    Fine["Fine Grid Problem"] --> SmoothFine["Smooth (RBGS)"]
    SmoothFine --> R
    R --> CoarseA["Coarse Grid Problem"]
    CoarseA --> S
    S --> P
    P --> C
    C --> SmoothFine2["Smooth again (RBGS)"]
    SmoothFine2 --> Solution["Solution"]
```

Sources: [09/01_texture/08/main.cu:146-299]()

## Visualization and Output

The simulation outputs VDB files for visualization, which can be rendered with external tools:

```mermaid
flowchart LR
    Sim["Smoke Simulation"] --> VDB["VDB File Output"]
    VDB --> Render["External Rendering\n(e.g., Houdini, Blender)"]
```

The VDB file format is a sparse volume data format commonly used in visual effects for storing volumetric data.

Sources: [09/01_texture/01/main.cu:182-185](), [09/01_texture/01/writevdb.h:1-76](), [09/01_texture/08/writevdb.h:1-113]()

## Usage Example

The simulation is initialized with a density source in the center and an initial velocity field:

```mermaid
flowchart TD
    subgraph "Initialization"
        D["Set initial density field"]
        V["Set initial velocity field"]
    end
    
    subgraph "Simulation Loop"
        A["Advection Step"]
        P["Projection Step"]
        O["Output VDB file"]
    end
    
    D --> SimObject["Create SmokeSim object"]
    V --> SimObject
    SimObject --> SL["Simulation Loop"]
    SL --> A
    A --> P
    P --> O
    O --> SL
```

The main simulation loop iteratively calls the `advection()` and `projection()` methods and periodically outputs VDB files for visualization.

Sources: [09/01_texture/01/main.cu:151-191](), [09/01_texture/08/main.cu:356-456]()

## Conclusion

The CUDA Smoke Simulation demonstrates advanced GPU programming techniques for fluid dynamics simulation. It showcases the use of CUDA textures and surfaces for efficient memory access, parallel algorithms for solving PDEs, and integration with industry-standard visualization formats. The implementation offers both basic and advanced numerical methods, providing a comprehensive example of scientific computing with CUDA.

---

# Page: CUDA Texture and Surface Access

# CUDA Texture and Surface Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08/include/CudaAllocator.h](08/include/CudaAllocator.h)
- [09/01_texture/01/CMakeLists.txt](09/01_texture/01/CMakeLists.txt)
- [09/01_texture/01/CudaArray.cuh](09/01_texture/01/CudaArray.cuh)
- [09/01_texture/01/main.cu](09/01_texture/01/main.cu)
- [09/01_texture/01/writevdb.cpp](09/01_texture/01/writevdb.cpp)
- [09/01_texture/01/writevdb.h](09/01_texture/01/writevdb.h)
- [09/01_texture/08/CMakeLists.txt](09/01_texture/08/CMakeLists.txt)
- [09/01_texture/08/CudaArray.cuh](09/01_texture/08/CudaArray.cuh)
- [09/01_texture/08/CudaStream.cuh](09/01_texture/08/CudaStream.cuh)
- [09/01_texture/08/main.cu](09/01_texture/08/main.cu)
- [09/01_texture/08/writevdb.cpp](09/01_texture/08/writevdb.cpp)
- [09/01_texture/08/writevdb.h](09/01_texture/08/writevdb.h)
- [09/include/CudaAllocator.h](09/include/CudaAllocator.h)
- [09/include/helper_cuda.h](09/include/helper_cuda.h)
- [09/include/helper_math.h](09/include/helper_math.h)
- [09/include/helper_string.h](09/include/helper_string.h)
- [09/include/ticktock.h](09/include/ticktock.h)
- [09/include/wangsrng.h](09/include/wangsrng.h)
- [09/include/ycmcudahelp.h](09/include/ycmcudahelp.h)
- [09/slides.pptx](09/slides.pptx)
- [tools/concat.sh](tools/concat.sh)

</details>



## Purpose and Scope

This document explains how texture and surface objects are used in CUDA for efficient memory access patterns. CUDA textures provide optimized read-only access with hardware acceleration features, while surfaces allow both read and write operations to the same memory. Both are backed by CUDA arrays which are optimized for spatial locality, making them ideal for parallel operations like fluid simulations.

The implementation in this codebase provides C++ wrapper classes that simplify the use of CUDA texture and surface objects, and demonstrates their practical application in a 3D smoke simulation.

## Core Concepts

### CUDA Memory Access Hierarchy

```mermaid
flowchart TD
    subgraph "Memory Access Types"
        GlobalMem["Global Memory\n(General purpose)"]
        TextureMem["Texture Memory\n(Read-only, cached)"]
        SurfaceMem["Surface Memory\n(Read-write)"]
        SharedMem["Shared Memory\n(Per-block)"]
    end
    
    subgraph "Features"
        Interp["Hardware Interpolation"]
        BoundHandle["Boundary Handling"]
        Cache["Specialized Caching"]
        RW["Read/Write Access"]
    end
    
    TextureMem --> Interp
    TextureMem --> BoundHandle
    TextureMem --> Cache
    SurfaceMem --> BoundHandle
    SurfaceMem --> RW
    GlobalMem --> RW
    SharedMem --> RW
```

Sources: [09/01_texture/01/main.cu](). [09/01_texture/01/CudaArray.cuh]()

### Component Architecture

```mermaid
classDiagram
    class CudaArray~T~ {
        -cudaArray* m_cuArray
        -dim[3] array dimensions
        +copyIn(data)
        +copyOut(data)
    }
    
    class CudaSurface~T~ {
        -cudaSurfaceObject_t m_cuSuf
        -CudaArray m_cuarr
        +Accessor access()
    }
    
    class CudaTexture~T~ {
        -cudaTextureObject_t m_cuTex
        -CudaArray m_cuarr
        -BuildArgs parameters
        +Accessor access()
    }
    
    class CudaAST~T~ {
        +CudaArray arr
        +CudaSurface suf
        +CudaTexture tex
    }
    
    class Accessor {
        +read()
        +write()
        +sample()
    }
    
    CudaSurface~T~ --> CudaArray~T~ : wraps
    CudaTexture~T~ --> CudaArray~T~ : wraps
    CudaAST~T~ --> CudaArray~T~ : contains
    CudaAST~T~ --> CudaSurface~T~ : contains
    CudaAST~T~ --> CudaTexture~T~ : contains
    CudaSurface~T~ --> Accessor : provides
    CudaTexture~T~ --> Accessor : provides
```

Sources: [09/01_texture/01/CudaArray.cuh:84-215]()

## Implementation Details

### CudaArray Class

The `CudaArray` template class is a wrapper around a CUDA 3D array that handles allocation, data transfer, and deallocation automatically.

```mermaid
flowchart LR
    subgraph "CudaArray Implementation"
        Init["Initialization\ncudaMalloc3DArray"]
        Copy["Data Transfer\ncopyIn/copyOut"]
        Free["Deallocation\ncudaFreeArray"]
    end
    
    Host[/"Host Data"/] --> Copy
    Copy --> CUDAArray[("CUDA Array\n(Opaque Memory)")]
    Init --> CUDAArray
    CUDAArray --> Free
```

Key features:
- Template parameter `T` specifies the data type stored in the array
- Handles 3D dimensions with a `std::array<unsigned int, 3>` parameter
- Provides `copyIn` and `copyOut` methods for data transfer between host and device
- Automatically manages CUDA array memory lifecycle

Sources: [09/01_texture/01/CudaArray.cuh:23-82]()

### CudaTexture Class

The `CudaTexture` class wraps a CUDA texture object, providing read-only access with filtering and boundary handling.

```mermaid
flowchart TD
    Array[("CUDA Array")]
    ResDesc["cudaResourceDesc\n(Points to array)"]
    TexDesc["cudaTextureDesc\n(Access parameters)"]
    TexObj["cudaTextureObject_t"]
    Accessor["Texture Accessor\n(Device-side)"]
    
    Array --> ResDesc
    ResDesc --> TexObj
    TexDesc --> TexObj
    TexObj --> Accessor
    
    subgraph "Texture Parameters"
        AddressMode["addressMode\n(wrap/clamp/mirror/border)"]
        FilterMode["filterMode\n(point/linear)"]
        ReadMode["readMode\n(element/normalized)"]
        NormCoords["normalizedCoords\n(true/false)"]
    end
    
    AddressMode --> TexDesc
    FilterMode --> TexDesc
    ReadMode --> TexDesc
    NormCoords --> TexDesc
```

Key features:
- Provides hardware-accelerated filtering (linear, point)
- Supports various boundary handling modes (clamp, wrap, mirror, border)
- Option for normalized coordinates (0.0 to 1.0 across dimension)
- Device-side access via the `Accessor::sample` method
- Read-only access optimized for spatial locality

Sources: [09/01_texture/01/CudaArray.cuh:139-201]()

### CudaSurface Class

The `CudaSurface` class wraps a CUDA surface object, providing read-write access to a CUDA array.

```mermaid
flowchart TD
    Array[("CUDA Array")]
    ResDesc["cudaResourceDesc\n(Points to array)"]
    SurfObj["cudaSurfaceObject_t"]
    Accessor["Surface Accessor\n(Device-side)"]
    
    Array --> ResDesc
    ResDesc --> SurfObj
    SurfObj --> Accessor
    
    subgraph "Boundary Modes"
        Trap["cudaBoundaryModeTrap\n(Default)"]
        Clamp["cudaBoundaryModeClamp"]
        Zero["cudaBoundaryModeZero"]
    end
    
    Accessor --> Read["read<boundaryMode>()"]
    Accessor --> Write["write<boundaryMode>()"]
    
    Trap --> Read
    Clamp --> Read
    Zero --> Read
    Trap --> Write
    Clamp --> Write
    Zero --> Write
```

Key features:
- Allows both reading from and writing to the same memory
- Supports different boundary modes (trap, clamp, zero)
- Device-side access via the `Accessor::read` and `Accessor::write` methods
- No hardware filtering (unlike textures)

Sources: [09/01_texture/01/CudaArray.cuh:84-137]()

### CudaAST Class

The `CudaAST` class combines `CudaArray`, `CudaSurface`, and `CudaTexture` into a single wrapper for convenience.

Key features:
- Holds all three objects with the same underlying CUDA array
- Simplifies management of related objects
- Allows access to the same data through different interfaces

Sources: [09/01_texture/01/CudaArray.cuh:203-215]()

## Usage Patterns

### Texture Access for Sampling

Textures are primarily used for reading data with hardware-accelerated interpolation:

```
// Sample a float4 value with hardware interpolation
float4 vel = texVel.sample(x, y, z);

// Sample at a fractional location (automatic interpolation)
float4 clr = texClr.sample(loc.x, loc.y, loc.z);
```

The `sample` method performs hardware interpolation based on the texture's filter mode.

Sources: [09/01_texture/01/main.cu:16-28]()

### Surface Access for Reading and Writing

Surfaces are used for direct read and write operations:

```
// Read value with clamping boundary mode
float vxp = sufVel.read<cudaBoundaryModeClamp>(x + 1, y, z).x;

// Write value directly
sufClrNext.write(clr, x, y, z);
```

The template parameter on `read` specifies the boundary handling mode.

Sources: [09/01_texture/01/main.cu:38-45]()

## Example: Smoke Simulation

The smoke simulation demonstrates the use of textures and surfaces for fluid simulation:

```mermaid
flowchart TB
    subgraph "Smoke Simulation Pipeline"
        direction LR
        Init["Initialize Data\n(Velocity, Color)"]
        Advect["Advection\n(Move particles)"]
        Project["Projection\n(Enforce incompressibility)"]
        Render["Output Results"]
        
        Init --> Sim
        
        subgraph "Sim" ["Simulation Loop"]
            direction TB
            Advect --> Project
            Project --> Advect
        end
        
        Sim --> Render
    end
    
    subgraph "Advection Step"
        TexVel["Velocity Texture\n(Hardware interpolation)"]
        SufLoc["Location Surface\n(Read/Write)"]
        TexClr["Color Texture\n(Hardware interpolation)"]
        SufClr["Color Surface\n(Write results)"]
        
        TexVel -- "sample" --> SufLoc
        SufLoc -- "read" --> TexClr
        TexClr -- "sample" --> SufClr
    end
    
    subgraph "Projection Step"
        SufVel["Velocity Surface\n(Read/Write)"]
        SufDiv["Divergence Surface\n(Write)"]
        SufPre["Pressure Surface\n(Read/Write)"]
        
        SufVel -- "divergence_kernel" --> SufDiv
        SufDiv -- "jacobi_kernel" --> SufPre
        SufPre -- "subgradient_kernel" --> SufVel
    end
```

The simulation uses:

1. **Advection Step**:
   - `advect_kernel`: Uses velocity texture for sampling and location surface for writing
   - `resample_kernel`: Uses location surface for reading, color texture for sampling, and color/velocity surfaces for writing results

2. **Projection Step**:
   - `divergence_kernel`: Calculates velocity divergence
   - `jacobi_kernel`: Solves pressure equation iteratively
   - `subgradient_kernel`: Applies pressure gradient to velocity field

Sources: [09/01_texture/01/main.cu:10-148]()

## Data Structures

The `SmokeSim` struct encapsulates the simulation state, using `CudaAST` to manage the fields:

```cpp
struct SmokeSim {
    // ...
    unsigned int n;
    CudaAST<float4> loc;
    CudaAST<float4> vel;
    CudaAST<float4> velNext;
    CudaAST<float4> clr;
    CudaAST<float4> clrNext;
    CudaAST<float> div;
    CudaAST<float> pre;
    CudaAST<float> preNext;
    // ...
}
```

The key simulation methods:
- `advection()`: Moves particles through the velocity field using texture sampling
- `projection()`: Enforces incompressibility by solving the pressure equation
- `calc_loss()`: Calculates the divergence loss for debugging

Sources: [09/01_texture/01/main.cu:94-148]()

## Performance Considerations

Using textures and surfaces offers several performance advantages:

1. **Hardware Interpolation**: Textures provide efficient hardware-accelerated interpolation, avoiding manual interpolation code.

2. **Boundary Handling**: Automatic handling of boundaries (clamping, wrapping) simplifies kernels.

3. **Spatial Locality**: Texture caches are optimized for 2D/3D spatial access patterns common in simulations.

4. **Memory Bandwidth**: Reducing manual texture sampling code can decrease register usage and increase occupancy.

## Advanced Implementation (Version 8)

The more advanced implementation in `09/01_texture/08/CudaArray.cuh` introduces:

1. A simplified interface using `std::unique_ptr` instead of shared ownership
2. More focused classes with single responsibilities
3. Template methods for boundary modes
4. Support for advanced algorithms like multigrid solvers for the pressure equation

Sources: [09/01_texture/08/CudaArray.cuh:1-141](), [09/01_texture/08/main.cu:11-354]()

---

# Page: Stencil Operations with CUDA

# Stencil Operations with CUDA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [07/07_stencil/03/rwimage.cpp](07/07_stencil/03/rwimage.cpp)
- [08/10_stencil/01/CMakeLists.txt](08/10_stencil/01/CMakeLists.txt)
- [08/10_stencil/01/main.cu](08/10_stencil/01/main.cu)
- [08/10_stencil/01/original.jpg](08/10_stencil/01/original.jpg)
- [08/10_stencil/01/stb_image.cpp](08/10_stencil/01/stb_image.cpp)
- [08/10_stencil/01/stb_image.h](08/10_stencil/01/stb_image.h)
- [08/10_stencil/01/stb_image_write.cpp](08/10_stencil/01/stb_image_write.cpp)
- [08/10_stencil/01/stb_image_write.h](08/10_stencil/01/stb_image_write.h)
- [08/10_stencil/02/CMakeLists.txt](08/10_stencil/02/CMakeLists.txt)
- [08/10_stencil/02/main.cu](08/10_stencil/02/main.cu)
- [08/10_stencil/02/original.jpg](08/10_stencil/02/original.jpg)
- [08/10_stencil/03/main.cu](08/10_stencil/03/main.cu)
- [08/10_stencil/04/main.cu](08/10_stencil/04/main.cu)
- [08/include/CudaAllocator.h](08/include/CudaAllocator.h)
- [08/slides.pptx](08/slides.pptx)
- [09/01_texture/01/CMakeLists.txt](09/01_texture/01/CMakeLists.txt)
- [09/01_texture/01/CudaArray.cuh](09/01_texture/01/CudaArray.cuh)
- [09/01_texture/01/main.cu](09/01_texture/01/main.cu)
- [09/01_texture/01/writevdb.cpp](09/01_texture/01/writevdb.cpp)
- [09/01_texture/01/writevdb.h](09/01_texture/01/writevdb.h)
- [09/include/CudaAllocator.h](09/include/CudaAllocator.h)
- [09/include/helper_cuda.h](09/include/helper_cuda.h)
- [09/include/helper_math.h](09/include/helper_math.h)
- [09/include/helper_string.h](09/include/helper_string.h)
- [09/include/ticktock.h](09/include/ticktock.h)
- [09/include/wangsrng.h](09/include/wangsrng.h)
- [09/include/ycmcudahelp.h](09/include/ycmcudahelp.h)

</details>



This document provides a technical overview of stencil operations implemented using CUDA in the course repository. Stencil operations are computational patterns where each output element is calculated as a function of neighboring input elements in a fixed pattern. This page covers implementation techniques, memory optimization strategies, and practical applications of stencil operations in CUDA programming.

For information about texture and surface memory in CUDA, see [CUDA Texture and Surface Access](#5.3).

## What Are Stencil Operations?

Stencil operations define a pattern of neighboring elements that contribute to the calculation of each output element. These operations are commonly used in image processing, numerical simulations, and computational physics.

```mermaid
graph TD
    subgraph "Stencil Pattern Examples"
        subgraph "1D Stencil (1D Blur)"
            A1["Input[i-1]"] --> X1["Output[i]"]
            A2["Input[i]"] --> X1
            A3["Input[i+1]"] --> X1
        end
        
        subgraph "2D Stencil (Jacobi Method)"
            B1["Input[i-1,j]"] --> X2["Output[i,j]"]
            B2["Input[i+1,j]"] --> X2
            B3["Input[i,j-1]"] --> X2
            B4["Input[i,j+1]"] --> X2
        end
        
        subgraph "3D Stencil (Divergence Calculation)"
            C1["Input[i-1,j,k]"] --> X3["Output[i,j,k]"]
            C2["Input[i+1,j,k]"] --> X3
            C3["Input[i,j-1,k]"] --> X3
            C4["Input[i,j+1,k]"] --> X3
            C5["Input[i,j,k-1]"] --> X3
            C6["Input[i,j,k+1]"] --> X3
        end
    end
```

Sources: [08/10_stencil/01/main.cu:56-66](), [08/10_stencil/03/main.cu:56-68](), [09/01_texture/01/main.cu:32-46]()

## Basic Stencil Patterns in CUDA

### 1D Stencil: Directional Blur

A simple example is a 1D blur in the X direction, where each output pixel is the average of a fixed number of neighboring pixels:

```mermaid
graph LR
    subgraph "CUDA Thread Mapping"
        Thread["Thread(x,y)"] -- "Maps to" --> Pixel["Pixel(x,y)"]
    end
    
    subgraph "X-Direction Blur"
        P1["Input[y][x]"] --> O1["Output[y][x]"]
        P2["Input[y][x+1]"] --> O1
        P3["Input[y][x+2]"] --> O1
        P4["..."] --> O1
        P5["Input[y][x+nblur-1]"] --> O1
    end
```

The CUDA kernel for an X-direction blur:

[08/10_stencil/01/main.cu:56-66]()

Similarly, a Y-direction blur accesses elements along a column:

[08/10_stencil/02/main.cu:56-66]()

Sources: [08/10_stencil/01/main.cu:56-66](), [08/10_stencil/02/main.cu:56-66]()

### 2D Stencil: Jacobi Iteration

The Jacobi method is a classic iterative technique for solving partial differential equations, commonly used in fluid simulations and relaxation methods. Each output point is calculated as the average of its four neighbors.

```mermaid
graph TD
    subgraph "2D Jacobi Stencil"
        N["North: in[y-1][x]"] --> C["Center: out[y][x]"]
        S["South: in[y+1][x]"] --> C
        E["East: in[y][x+1]"] --> C
        W["West: in[y][x-1]"] --> C
    end
    
    subgraph "CUDA Implementation"
        TC["Thread(x,y)"] -- "Computes" --> FC["(N+S+E+W)/4"]
    end
```

Basic implementation:

[08/10_stencil/03/main.cu:56-68]()

Sources: [08/10_stencil/03/main.cu:56-68]()

### 3D Stencil: Fluid Simulation

The repository includes a sophisticated 3D stencil example as part of a smoke simulation. Operations include:

1. **Divergence calculation**: Computes the divergence of a velocity field
2. **Pressure solving**: Uses Jacobi iteration to solve the pressure equation
3. **Gradient subtraction**: Updates velocity by subtracting the pressure gradient

```mermaid
graph TD
    subgraph "Fluid Simulation Pipeline"
        Advect["Advection Phase"] --> Div["Divergence Calculation"]
        Div --> Pressure["Pressure Solving"]
        Pressure --> Gradient["Gradient Subtraction"]
        Gradient --> Advect
    end
    
    subgraph "3D Stencil for Divergence"
        D1["vx[i+1,j,k]-vx[i-1,j,k]"] --> D["div[i,j,k]"]
        D2["vy[i,j+1,k]-vy[i,j-1,k]"] --> D
        D3["vz[i,j,k+1]-vz[i,j,k-1]"] --> D
    end
```

Divergence calculation kernel:

[09/01_texture/01/main.cu:32-46]()

Pressure solving (Jacobi iteration) kernel:

[09/01_texture/01/main.cu:58-73]()

Pressure gradient subtraction kernel:

[09/01_texture/01/main.cu:75-92]()

Sources: [09/01_texture/01/main.cu:32-46](), [09/01_texture/01/main.cu:58-73](), [09/01_texture/01/main.cu:75-92]()

## Memory Access Optimization

### Global Memory Access Challenges

Stencil operations involve accessing neighboring elements, which can lead to inefficient memory access patterns and poor performance when using global memory directly.

Key challenges:
1. Multiple global memory reads per thread
2. Redundant reads of the same data by different threads
3. Potential for uncoalesced memory access

### Shared Memory Tiling

Shared memory tiling is a key optimization technique for stencil operations:

```mermaid
graph TD
    subgraph "Shared Memory Tiling Process"
        Load["1. Load Block+Halo to Shared Memory"] --> 
        Sync1["2. Synchronize Threads"] -->
        Compute["3. Compute Stencil Operations"] -->
        Sync2["4. Synchronize Threads"] -->
        Store["5. Store Results to Global Memory"]
    end
    
    subgraph "Block with Halo Regions"
        subgraph "Shared Memory Block"
            Halo["Halo Region"] 
            Core["Core Region"]
        end
    end
```

The repository implements an optimized Jacobi iteration using shared memory:

[08/10_stencil/04/main.cu:56-104]()

Key features of this implementation:
1. Loads block of data plus halo regions into shared memory
2. Performs multiple iterations within the kernel
3. Uses double-buffering technique to avoid additional synchronization points

Sources: [08/10_stencil/04/main.cu:56-104]()

### Texture and Surface Memory for Stencils

For 3D stencil operations, the repository uses texture and surface memory which provide:
1. Automatic spatial caching for better locality
2. Built-in boundary handling
3. Hardware interpolation (when needed)

```mermaid
graph TD
    subgraph "Memory Types in CUDA Stencils"
        Global["Global Memory"] -- "Basic Access" --> StencilOp["Stencil Operation"]
        Shared["Shared Memory"] -- "Tiled Access" --> StencilOp
        Texture["Texture Memory"] -- "Cached Spatial Access" --> StencilOp
        Surface["Surface Memory"] -- "Read/Write Access" --> StencilOp
    end
    
    subgraph "CudaAST Structure"
        CudaArray["CudaArray"] --> CudaSurface["CudaSurface"]
        CudaArray --> CudaTexture["CudaTexture"]
        CudaSurface -- "write()" --> Output["Output Data"]
        CudaTexture -- "sample()" --> Input["Input Data"]
    end
```

The smoke simulation uses a custom structure called `CudaAST` that combines array, surface, and texture functionality:

[09/01_texture/01/CudaArray.cuh:203-215]()

Stencil operations using surface objects:

[09/01_texture/01/main.cu:32-46]()

Sources: [09/01_texture/01/CudaArray.cuh:84-137](), [09/01_texture/01/CudaArray.cuh:139-201](), [09/01_texture/01/CudaArray.cuh:203-215](), [09/01_texture/01/main.cu:32-46]()

## Boundary Handling Techniques

### Explicit Boundary Checks

Simple stencil implementations use explicit boundary checks to handle the edges of the data domain:

[08/10_stencil/01/main.cu:63]()

[08/10_stencil/03/main.cu:62-65]()

Sources: [08/10_stencil/01/main.cu:63](), [08/10_stencil/03/main.cu:62-65]()

### CUDA Boundary Modes

CUDA's texture and surface memory supports built-in boundary handling modes:

```mermaid
graph LR
    subgraph "CUDA Boundary Modes"
        Clamp["cudaBoundaryModeClamp"] -- "Clamps to edge values" --> Edge
        Trap["cudaBoundaryModeTrap"] -- "Generates error on out-of-bounds" --> Edge
        Zero["cudaBoundaryModeZero"] -- "Returns zero for out-of-bounds" --> Edge
        Edge["Edge Handling"]
    end
```

The smoke simulation uses the clamp boundary mode for 3D stencil operations:

[09/01_texture/01/main.cu:38-43]()

[09/01_texture/01/CudaArray.cuh:123-126]()

Sources: [09/01_texture/01/main.cu:38-43](), [09/01_texture/01/CudaArray.cuh:123-126]()

## Thread Organization and Kernel Launch Configuration

Stencil operations require careful thread and block organization to efficiently map computation to the data domain:

```mermaid
graph TD
    subgraph "CUDA Thread Hierarchy for Stencils"
        Grid["Grid"] --> BlockX["Block(0,0)"]
        Grid --> BlockY["Block(1,0)"]
        Grid --> BlockZ["Block(0,1)"]
        Grid --> More["..."]
        
        BlockX --> Thread1["Thread(0,0)"]
        BlockX --> Thread2["Thread(1,0)"]
        BlockX --> Thread3["Thread(0,1)"]
        BlockX --> MoreThreads["..."]
    end
    
    subgraph "Mapping to Data Domain"
        BlockX -- "Maps to" --> DataRegion["Data Region"]
        Thread1 -- "Computes" --> Pixel["Single Output Element"]
    end
```

Common patterns in the repository:
1. **Simple 2D stencils**: Use 2D grid of 2D blocks
   ```
   <<<dim3((nx + 31) / 32, (ny + 31) / 32, 1), dim3(32, 32, 1)>>>
   ```

2. **3D stencils**: Use 3D grid of 3D blocks
   ```
   <<<dim3((n + 7) / 8, (n + 7) / 8, (n + 7) / 8), dim3(8, 8, 8)>>>
   ```

3. **Tiled stencils**: Adjust grid size to account for overlapping regions
   ```
   <<<dim3((nx + chunkSize - 1) / chunkSize, (ny + chunkSize - 1) / chunkSize, 1), dim3(blockSize, blockSize, 1)>>>
   ```

Sources: [08/10_stencil/01/main.cu:76-77](), [09/01_texture/01/main.cu:129-130](), [08/10_stencil/04/main.cu:110-112]()

## Case Study: Fluid Simulation

The repository includes a complete 3D smoke simulation that demonstrates advanced stencil operations.

```mermaid
graph TD
    subgraph "SmokeSim Class Structure"
        Init["Initialization"] --> Advection["advection()"]
        Advection --> Projection["projection()"]
        Projection --> Iter["Next Iteration"]
        Iter --> Advection
    end
    
    subgraph "projection() Method"
        Div["divergence_kernel"] --> Jacobi["jacobi_kernel (iterative)"]
        Jacobi --> Subgrad["subgradient_kernel"]
    end
    
    subgraph "advection() Method"
        Advect["advect_kernel"] --> ResampleClr["resample_kernel (color)"]
        ResampleClr --> ResampleVel["resample_kernel (velocity)"]
    end
```

The `SmokeSim` class encapsulates the simulation:

[09/01_texture/01/main.cu:94-149]()

Key components:
1. **Data structures**: 3D arrays for velocity, color, pressure, and divergence
2. **Advection phase**: Move quantities through the velocity field
3. **Projection phase**: Ensure the velocity field is divergence-free

Sources: [09/01_texture/01/main.cu:94-149](), [09/01_texture/01/main.cu:151-191]()

## Performance Considerations

1. **Memory access optimization**:
   - Use shared memory for frequently accessed data
   - Leverage texture memory for 3D operations
   - Organize data for coalesced memory access

2. **Computational optimization**:
   - Perform multiple iterations within a single kernel
   - Balance thread occupancy and shared memory usage
   - Use template parameters to allow compiler optimizations

3. **Boundary handling**:
   - Use hardware boundary modes when possible
   - Minimize branch divergence in boundary checks

4. **Thread organization**:
   - Choose appropriate block sizes (typically multiples of 32)
   - Adapt grid dimensions to the problem size
   - Consider overlapping for tiled implementations

Sources: [08/10_stencil/04/main.cu:56-104](), [09/01_texture/01/main.cu:58-73](), [09/01_texture/01/main.cu:119-137]()

## Conclusion

Stencil operations are a fundamental pattern in parallel computing, well-suited for GPU implementation. The repository demonstrates a range of stencil techniques from simple 1D and 2D examples to complex 3D fluid simulations. Key features include memory optimization with shared and texture memory, efficient boundary handling, and careful thread organization.

For practical applications, the principles demonstrated here can be applied to image processing, differential equation solvers, and physical simulations.

---

# Page: Performance and Benchmarking

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10/03/.vim_localrc](10/03/.vim_localrc)
- [10/03/00.cpp](10/03/00.cpp)
- [10/03/00z.cpp](10/03/00z.cpp)
- [10/03/01.cpp](10/03/01.cpp)
- [10/03/CMakeLists.txt](10/03/CMakeLists.txt)
- [10/03/bate.h](10/03/bate.h)
- [10/04/00.cpp](10/04/00.cpp)
- [10/04/01.cpp](10/04/01.cpp)
- [10/04/02.cpp](10/04/02.cpp)
- [10/04/03.cpp](10/04/03.cpp)
- [10/04/04.cpp](10/04/04.cpp)
- [10/04/05.cpp](10/04/05.cpp)
- [10/04/06.cpp](10/04/06.cpp)
- [10/04/CMakeLists.txt](10/04/CMakeLists.txt)
- [10/04/bate.h](10/04/bate.h)
- [10/06/07.cpp](10/06/07.cpp)
- [10/06/CMakeLists.txt](10/06/CMakeLists.txt)
- [10/07/00.cpp](10/07/00.cpp)
- [10/07/01.cpp](10/07/01.cpp)
- [10/07/CMakeLists.txt](10/07/CMakeLists.txt)
- [10/slides.pptx](10/slides.pptx)
- [slides/bench/BM_latency.csv](slides/bench/BM_latency.csv)
- [slides/bench/BM_struct.csv](slides/bench/BM_struct.csv)
- [slides/bench/CMakeLists.txt](slides/bench/CMakeLists.txt)
- [slides/bench/chart.py](slides/bench/chart.py)
- [slides/bench/test.cpp](slides/bench/test.cpp)
- [slides/muduotest/CMakeLists.txt](slides/muduotest/CMakeLists.txt)
- [slides/muduotest/align.cpp](slides/muduotest/align.cpp)
- [slides/muduotest/main.cpp](slides/muduotest/main.cpp)
- [slides/muduotest/muduo_div.cpp](slides/muduotest/muduo_div.cpp)
- [slides/muduotest/muduo_jd.cpp](slides/muduotest/muduo_jd.cpp)
- [slides/oldreflect/CMakeLists.txt](slides/oldreflect/CMakeLists.txt)
- [slides/oldreflect/main.cpp](slides/oldreflect/main.cpp)
- [slides/oldreflect/reflectver1.cpp](slides/oldreflect/reflectver1.cpp)

</details>



This page provides an overview of performance optimization techniques and benchmarking tools demonstrated throughout the course. It covers methods for measuring performance, analyzing memory access patterns, optimizing spatial data structures, and comparing algorithmic implementations.

## Benchmarking Framework and Methodology

The repository uses Google Benchmark for performance measurement, providing a consistent way to time code execution and compare performance across different implementations.

```cpp
BENCHMARK(BM_example)->Arg(0)->Arg(1)->MinTime(0.05);
```

Benchmarks are defined with specific parameters, including minimum running time, argument values, and iteration count. The framework handles measurements and statistical analysis automatically.

The primary benchmarking pattern involves:
1. Setting up test data
2. Running a function multiple times
3. Using the `benchmark::DoNotOptimize()` function to ensure computations aren't eliminated by the compiler
4. Analyzing and visualizing results

The repository includes a Python visualization script for generating charts from benchmark data:

```mermaid
flowchart LR
    A["Benchmark Code"] --> B["Google Benchmark"]
    B --> C["CSV Output"]
    C --> D["chart.py"]
    D --> E["Matplotlib Visualization"]
```

Sources:
- [slides/bench/test.cpp:38-51]()
- [slides/bench/test.cpp:85-100]()
- [slides/bench/CMakeLists.txt:1-22]()
- [slides/bench/chart.py:1-36]()

## Memory Alignment and Cache Effects

A key performance insight demonstrated in the course is that memory alignment itself has minimal impact on performance. Instead, crossing cache line boundaries is what causes significant performance degradation.

### Cache Line Boundary Effects

The benchmarks show that data access crossing cache lines (typically 64 bytes) is approximately 25% slower than aligned access, even when the memory address isn't aligned to the natural size of the data.

```mermaid
flowchart TD
    subgraph "Memory Layout"
        CL1["Cache Line 1 (64 bytes)"]
        CL2["Cache Line 2 (64 bytes)"]
    end
    
    subgraph "Access Patterns"
        A1["Aligned Access (Within single cache line)"] --> P1["Good Performance"]
        A2["Unaligned Access (Within single cache line)"] --> P1
        A3["Access Crossing Cache Line Boundary"] --> P2["~25% Performance Penalty"]
    end
```

The benchmark code demonstrates this through three experiments:
1. A large array test with unaligned access
2. A precision latency test that prevents instruction pipelining to isolate the effect
3. A struct access test showing that only specific alignments cause performance issues

The results from `BM_latency` benchmark clearly show ~25% higher CPU time for memory access that crosses cache line boundaries (offsets 57-63), while other unaligned accesses remain fast.

Sources:
- [slides/bench/test.cpp:3-46]()
- [slides/bench/test.cpp:47-100]()
- [slides/bench/test.cpp:100-133]()
- [slides/bench/BM_latency.csv:1-83]()
- [slides/bench/BM_struct.csv:1-83]()

## Spatial Data Structures for Performance

The course demonstrates optimized spatial data structures, particularly grid-based approaches that improve cache locality and performance for 2D data.

### Multi-level Grid Structure

The primary data structure introduced is a multi-level block-based grid that organizes 2D data for efficient access and memory utilization.

```mermaid
flowchart TD
    subgraph "Grid Structure"
        G["Grid"] --> B1["Block Level 1 (2048×2048)"]
        B1 --> B2["Block Level 2 (256×256)"]
        B2 --> D["Data (char values)"]
    end
    
    subgraph "Access Pattern"
        C1["Coordinates (x,y)"] --> M1["Bit Masking/Shifting"]
        M1 --> L1["Level 1 Index"]
        M1 --> L2["Level 2 Index"]
        M1 --> O["Offset Inside Block"]
        L1 --> BA["Block Access"]
        L2 --> BA
        BA --> DA["Data Access"]
        O --> DA
    end
```

Key optimizations in the grid implementation:
- Lazy allocation of blocks (only allocate what's used)
- Bit-shifting and masking for fast coordinate translation
- Cache-aligned blocks for optimal memory access
- Support for parallel access to different blocks

Sources:
- [10/03/00.cpp:5-51]()
- [10/04/00.cpp:5-51]()
- [10/03/01.cpp:5-183]()

### Thread-Safe Spatial Data Access

For parallel access, several synchronization mechanisms are demonstrated:

```mermaid
flowchart LR
    subgraph "Synchronization Methods"
        direction TB
        M1["Mutex"] --> B["Per-Block Locking"]
        M2["Spin Lock"] --> B
        A["Atomic Operations"] --> CT["Concurrent Traversal"]
    end
    
    subgraph "Operations"
        W["Write"] --> CL["Check-Lock-Initialize Pattern"]
        R["Read"] --> NL["No Locking (Read-Only)"]
        T["Traversal"] --> OMP["OpenMP Parallel For"]
    end
```

The implementations balance thread safety with performance by:
1. Using fine-grained locking (one lock per block)
2. Implementing a check-then-lock pattern to avoid locking for read-only or already-initialized blocks
3. Using specialized locks (TBB spin locks) for shorter critical sections
4. Employing atomic operations for counters in traversal operations

Sources:
- [10/04/03.cpp:7-58]()
- [10/04/04.cpp:7-58]()
- [10/04/05.cpp:7-78]()

## Algorithm Implementation Benchmarking

The course examines how different algorithm implementations affect performance, with several case studies demonstrating measurement and analysis.

### Case Study: Division vs. Comparison vs. Lookup

This example compares three methods for determining if a month is in the first quarter:
1. Division: `(14 - month) / 12`
2. Conditional: `(month < 3) ? 1 : 0`
3. Lookup table: `lut[month]`

The benchmarks demonstrate that for simple calculations, a well-designed lookup table can outperform both division and conditional logic.

Sources:
- [slides/muduotest/muduo_div.cpp:1-48]()

### Case Study: Date Calculation Optimization

This example compares two methods for Julian day calculation:
1. Traditional algorithm with multiple arithmetic operations
2. Modern approach using C++ date library and time_point conversions

The benchmarks show how modern, library-based implementations can sometimes outperform hand-optimized algorithms while providing better readability and maintainability.

Sources:
- [slides/muduotest/muduo_jd.cpp:1-118]()
- [slides/muduotest/main.cpp:1-108]()

### Float Precision vs. Performance Trade-offs

The course also examines precision-performance trade-offs, using BFloat16 (brain floating-point) as an example of how reduced precision can significantly improve performance with minimal quality impact for certain applications.

```mermaid
flowchart TD
    subgraph "Float Precision Comparison"
        F32["float (32-bit)"] --> |"Full Precision"| P1["Baseline Performance"]
        BF16["BFloat16 (16-bit)"] --> |"Reduced Precision"| P2["Improved Performance<br>Reduced Memory Usage"]
    end
    
    subgraph "Implementation"
        C1["Convert to BFloat16"] --> S1["Store 16-bit Values"]
        S1 --> C2["Convert back to float for computation"]
        C2 --> R["Reduced Memory Bandwidth"]
    end
```

Sources:
- [10/06/07.cpp:1-63]()

## Visualizing Benchmark Results

The benchmark framework generates CSV files that can be visualized using the included Python script. The visualization helps identify patterns, outliers, and performance cliffs in the data.

```mermaid
flowchart LR
    BM["Benchmark"] --> CSV["CSV File"]
    CSV --> PY["chart.py"]
    PY --> |"matplotlib"| BAR["Bar Chart"]
    BAR --> AN["Analysis"]
    
    subgraph "Example: Cache Line Analysis"
        CPP["test.cpp Benchmark"] --> L["BM_latency.csv"]
        L --> PLOT["Plot with Colored Bars"]
        PLOT --> OBS["Observe 25% Slowdown<br>at Cache Line Boundaries"]
    end
```

The visualization clearly shows performance cliffs at cache line boundaries (offsets 57-63), helping to identify the exact conditions under which performance degrades.

Sources:
- [slides/bench/chart.py:1-36]()
- [slides/bench/BM_latency.csv:1-83]()
- [slides/bench/BM_struct.csv:1-83]()

## Best Practices for Performance Optimization

Based on the benchmarks and examples, the course derives several key principles for performance optimization:

1. **Measure First**: Always measure performance before and after optimization to verify improvements.
2. **Understand Hardware**: Cache lines, memory hierarchy, and CPU features significantly impact performance.
3. **Data Locality**: Organize data to maximize spatial and temporal locality.
4. **Avoid Premature Optimization**: Focus on bottlenecks identified through measurement.
5. **Consider Cache Effects**: Cache line boundaries often matter more than alignment of individual data items.
6. **Balance Thread Synchronization**: Use the lightest synchronization mechanism that ensures correctness.
7. **Algorithmic Improvements**: An improved algorithm often yields better performance than micro-optimizations.

Sources:
- [slides/bench/test.cpp:133-141]()
- [10/04/05.cpp:7-78]()
- [slides/muduotest/muduo_div.cpp:1-48]()

## Related Pages

For information about memory tracking and analysis tools, see [Memory Tracking and Analysis](#7).

For details on memory alignment and cache effects on specific data structures, see [Memory Alignment and Cache Effects](#6.1).

For information about spatial data structures used in the course, see [Spatial Data Structures](#6.2).

---

# Page: Memory Alignment and Cache Effects

# Memory Alignment and Cache Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/bench/BM_latency.csv](slides/bench/BM_latency.csv)
- [slides/bench/BM_struct.csv](slides/bench/BM_struct.csv)
- [slides/bench/CMakeLists.txt](slides/bench/CMakeLists.txt)
- [slides/bench/chart.py](slides/bench/chart.py)
- [slides/bench/test.cpp](slides/bench/test.cpp)
- [slides/muduotest/CMakeLists.txt](slides/muduotest/CMakeLists.txt)
- [slides/muduotest/align.cpp](slides/muduotest/align.cpp)
- [slides/muduotest/main.cpp](slides/muduotest/main.cpp)
- [slides/muduotest/muduo_div.cpp](slides/muduotest/muduo_div.cpp)
- [slides/muduotest/muduo_jd.cpp](slides/muduotest/muduo_jd.cpp)
- [slides/oldreflect/CMakeLists.txt](slides/oldreflect/CMakeLists.txt)
- [slides/oldreflect/main.cpp](slides/oldreflect/main.cpp)
- [slides/oldreflect/reflectver1.cpp](slides/oldreflect/reflectver1.cpp)

</details>



## Purpose

This document explains the relationship between memory alignment and CPU cache effects in C++ programs, examining the true causes of performance variation in memory access patterns. It clarifies misconceptions about memory alignment and demonstrates how cache line boundaries, rather than alignment itself, are the primary factor affecting performance.

## Memory Access and Cache Organization

Modern CPUs access memory through a hierarchy of caches to bridge the speed gap between the processor and main memory. The smallest unit of memory transfer between cache levels is the cache line, typically 64 bytes on modern architectures.

```mermaid
graph TD
    subgraph "CPU Memory Hierarchy"
        CPU["CPU"]
        L1["L1 Cache (32-64KB)"]
        L2["L2 Cache (256KB-1MB)"]
        L3["L3 Cache (4-50MB)"]
        RAM["Main Memory (GB)"]
    end
    
    CPU --> L1
    L1 --> L2
    L2 --> L3
    L3 --> RAM
    
    subgraph "Cache Line (64 bytes)"
        B0["Byte 0"] --- B1["..."] --- B63["Byte 63"]
    end
```

When data is requested, the CPU checks if the memory address is in the cache. If it's not (cache miss), the entire cache line containing that address is fetched from memory or a higher cache level, which is significantly slower than a cache hit.

Sources:
- [slides/bench/test.cpp:6-10]()
- [slides/bench/test.cpp:17-19]()

## Alignment vs. Cache Line Crossing

A common misconception is that memory alignment itself (where addresses are multiples of the data size) directly improves performance. While alignment is important for certain operations, the benchmark results demonstrate that the real performance issue is cache line crossing - when a memory access spans two cache lines.

```mermaid
graph LR
    subgraph "Cache Line 1 (Bytes 0-63)"
        B0["Byte 0"] --- B55["..."] --- B56["Byte 56"] --- B57["Byte 57"] --- B63["Byte 63"]
    end
    
    subgraph "Cache Line 2 (Bytes 64-127)"
        B64["Byte 64"] --- B65["Byte 65"] --- B127["..."]
    end
    
    A1["Aligned Access<br>Within Cache Line"] --> B0
    A2["Unaligned Access<br>Within Cache Line"] --> B55
    A3["Access Crossing<br>Cache Line Boundary"] -.-> B57
    A3 -.-> B64
```

Critical findings:
- Aligned and unaligned accesses within a single cache line have similar performance
- Only accesses that cross cache line boundaries experience significant performance degradation
- Alignment only matters indirectly - it can prevent cache line crossing in regular access patterns

Sources:
- [slides/bench/test.cpp:3-11]()
- [slides/bench/test.cpp:73-83]()

## Benchmark Methodology

To isolate and measure the effects of cache line crossing versus alignment, several benchmarks were designed:

### 1. Pointer Chasing Latency Test

This test measures memory access latency with a dependent load pattern that prevents CPU instruction-level parallelism from hiding the true memory access costs:

```mermaid
graph TD
    subgraph "Pointer Chasing Pattern"
        P1["pointer = *pointer"]
        P2["pointer = *pointer"]
        P3["pointer = *pointer"]
    end
    
    P1 --> P2 --> P3
    
    subgraph "Implementation"
        C["rax = *(uintptr_t *)rax"]
    end
```

The test places a self-referential pointer at different offsets from a 64-byte aligned boundary and measures access time.

### 2. Struct Access Test

This test measures the performance of accessing an 8-byte aligned struct with two 4-byte fields placed at different offsets:

```mermaid
graph LR
    subgraph "struct A { uint32_t a; uint32_t b; }"
        F1["Field a (4 bytes)"]
        F2["Field b (4 bytes)"]
        F1 --- F2
    end
```

### 3. Big Array Access Test

This test measures performance when iterating through a large (30MB) array with different alignment offsets.

Sources:
- [slides/bench/test.cpp:38-51]()
- [slides/bench/test.cpp:84-99]()
- [slides/bench/test.cpp:108-132]()

## Benchmark Results

The results clearly demonstrate that cache line crossing, not alignment itself, is the primary factor affecting performance:

### Pointer Chasing Latency Test

| Offset Range | Access Time | Notes |
|--------------|-------------|-------|
| 0-56, 64-80  | ~79.5ns     | Within cache line |
| 57-63        | ~99.3ns     | Crosses cache line boundary |

Performance penalty: ~25% when crossing cache lines

### Struct Access Test

| Offset Range | Access Time | Notes |
|--------------|-------------|-------|
| 0-56, 60, 64-80 | ~198.5ns | No cache line crossing |
| 57-59, 61-63    | ~218.3ns | Struct fields cross cache line |

Performance penalty: ~10% when crossing cache lines

```mermaid
graph TD
    subgraph "Performance Impact at Different Memory Offsets"
        Normal["Within Cache Line<br>Offsets 0-56, 64+"]
        Crossing["Cache Line Crossing<br>Offsets 57-63"]
        
        Normal --> Normal_Time["Fast Access Time"]
        Crossing --> Crossing_Time["25% Slower Access Time"]
    end
    
    CL_BOUND["Cache Line Boundary (64 bytes)"]
    
    Crossing -.- CL_BOUND
```

The benchmarks revealed that:
1. Unaligned access within a cache line has minimal performance impact (<1%)
2. Access that crosses cache line boundaries is substantially slower (10-25%)
3. Only specific offset ranges that cause cache line crossing experience degraded performance

Sources:
- [slides/bench/BM_latency.csv]()
- [slides/bench/BM_struct.csv]()
- [slides/bench/test.cpp:35-37]()

## Practical Implications

These findings have important implications for programming and data structure design:

1. **Data Structure Layout**: Focus on preventing cache line crossing rather than strict alignment of every field.

2. **Memory Allocation**: When performance is critical, consider aligning frequently accessed data structures to cache line boundaries (64 bytes).

3. **Hot Fields**: Group frequently accessed fields together within the same cache line.

4. **False Sharing**: Be aware that different threads accessing data in the same cache line can cause performance issues due to cache coherence protocols.

5. **Benchmarking Accuracy**: When testing memory access performance, carefully control for cache line crossing to avoid misinterpreting results.

```mermaid
graph TD
    subgraph "Cache-Optimized Data Design"
        Design["Design Principles"]
        Design --> Grouping["Group related fields together"]
        Design --> Sizing["Size structures to avoid<br>cache line crossing"]
        Design --> CacheAlign["Align critical structures<br>to cache line boundaries"]
        Design --> Padding["Use padding when necessary<br>to prevent crossing"]
    end
```

Sources:
- [slides/bench/test.cpp:102-106]()
- [slides/bench/test.cpp:134-141]()

## Common Pitfalls in Alignment Testing

Testing alignment effects requires careful methodology to isolate variables. Common pitfalls include:

1. **Large Data Sets**: Using data sets that don't fit in L1/L2 cache introduces memory bandwidth limitations that can mask alignment effects.

2. **Instruction-Level Parallelism**: Modern CPUs can hide memory latency through parallel execution, making effects less visible in naive benchmarks.

3. **Compiler Optimizations**: Optimizations can transform code in ways that eliminate the access patterns being tested.

4. **CPU Frequency Scaling**: Variable CPU frequencies can add noise to measurements.

The benchmarks in this document avoided these issues through techniques like pointer chasing (to prevent parallelism), controlled data sizes, and careful offset selection.

Sources:
- [slides/bench/test.cpp:12-32]()
- [slides/bench/test.cpp:53-69]()

## Conclusion

Memory alignment itself has little direct impact on performance. The significant performance penalty occurs specifically when memory access crosses cache line boundaries. When designing high-performance data structures, preventing cache line crossing should be prioritized over strict alignment of every field.

---

# Page: Spatial Data Structures

# Spatial Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10/03/.vim_localrc](10/03/.vim_localrc)
- [10/03/00.cpp](10/03/00.cpp)
- [10/03/00z.cpp](10/03/00z.cpp)
- [10/03/01.cpp](10/03/01.cpp)
- [10/03/CMakeLists.txt](10/03/CMakeLists.txt)
- [10/03/bate.h](10/03/bate.h)
- [10/04/00.cpp](10/04/00.cpp)
- [10/04/01.cpp](10/04/01.cpp)
- [10/04/02.cpp](10/04/02.cpp)
- [10/04/03.cpp](10/04/03.cpp)
- [10/04/04.cpp](10/04/04.cpp)
- [10/04/05.cpp](10/04/05.cpp)
- [10/04/06.cpp](10/04/06.cpp)
- [10/04/CMakeLists.txt](10/04/CMakeLists.txt)
- [10/04/bate.h](10/04/bate.h)
- [10/06/07.cpp](10/06/07.cpp)
- [10/06/CMakeLists.txt](10/06/CMakeLists.txt)
- [10/07/00.cpp](10/07/00.cpp)
- [10/07/01.cpp](10/07/01.cpp)
- [10/07/CMakeLists.txt](10/07/CMakeLists.txt)
- [10/slides.pptx](10/slides.pptx)

</details>



This document provides a detailed overview of spatial data structures implemented in the codebase, focusing on grid-based partitioning techniques for efficient spatial data organization. These structures are essential for applications requiring efficient spatial queries, such as particle simulations, nearest neighbor searches, and collision detection.

## Overview of Spatial Data Structures

Spatial data structures organize data in space to optimize specific operations like point queries, range searches, and spatial traversal. The codebase implements several variants of grid-based spatial partitioning with considerations for parallelism and memory efficiency.

```mermaid
graph TD
    subgraph "Types of Spatial Data Structures"
        SDS["Spatial Data Structures"]
        Grid["Grid-Based"]
        Tree["Tree-Based"]
        Hash["Hash-Based"]
        
        SDS --> Grid
        SDS --> Tree
        SDS --> Hash
        
        Grid --> UniformGrid["Uniform Grid"]
        Grid --> HierarchicalGrid["Hierarchical Grid"]
        
        Tree --> QuadTree["Quad/Octree"]
        Tree --> KDTree["KD-Tree"]
        
        Hash --> SpatialHash["Spatial Hashing"]
        
        HierarchicalGrid --> BlockGrid["Block-Based Grid"]
        
        BlockGrid --> CodeImpl["Grid Implementation<br>in This Codebase"]
    end
```

Sources: [10/03/00.cpp](), [10/03/01.cpp](), [10/04/00.cpp]()

## Basic Grid Implementation

The foundation of the spatial data structures in this codebase is a hierarchical block-based grid system. This approach divides space into a grid of blocks, with each block containing a fixed-size array of elements.

### Grid Structure

The basic grid implementation uses a two-level hierarchy:

```mermaid
graph TD
    subgraph "Grid Structure"
        Grid["Grid"]
        TopLevel["Top Level Array [B1][B1]"]
        Blocks["Block Array [B][B]"]
        
        Grid --> TopLevel
        TopLevel -- "std::unique_ptr<Block>" --> Blocks
        
        subgraph "Constants"
            Const1["B = 2^Bshift (256)"]
            Const2["B1 = 2^B1shift (2048)"]
            Const3["Bmask = B-1"]
            Const4["B1mask = B1-1"]
        end
    end
```

Sources: [10/03/00.cpp:5-18](), [10/04/00.cpp:5-18]()

### Coordinate Mapping

The grid uses bit shifting and masking for efficient coordinate mapping:

```mermaid
graph LR
    subgraph "Coordinate Mapping"
        GlobalCoord["Global Coordinate (x,y)"]
        BlockCoord["Block Coordinate<br>((x>>Bshift)&B1mask, (y>>Bshift)&B1mask)"]
        LocalCoord["Local Coordinate<br>(x&Bmask, y&Bmask)"]
        
        GlobalCoord -- "For block lookup" --> BlockCoord
        GlobalCoord -- "For element lookup" --> LocalCoord
    end
```

This bit manipulation technique efficiently converts global coordinates to block indices and local coordinates within blocks:

```cpp
// Block lookup: (x >> Bshift) & B1mask, (y >> Bshift) & B1mask
// Local coordinate: x & Bmask, y & Bmask
```

Sources: [10/03/00.cpp:20-32](), [10/04/00.cpp:20-32]()

### Basic Operations

The grid implements these core operations:

| Operation | Description | Implementation |
|-----------|-------------|----------------|
| `read(x, y)` | Read value at coordinates | Finds block, then element |
| `write(x, y, value)` | Write value at coordinates | Creates block if needed, then writes element |
| `foreach(func)` | Apply function to all non-empty elements | Iterates through blocks and their elements |

Sources: [10/03/00.cpp:20-50](), [10/04/00.cpp:20-50]()

## Advanced Grid Implementations

The codebase includes more sophisticated grid implementations with configurable block types and hierarchy.

### Template-Based Grid Components

The advanced implementation uses C++ templates to create a flexible composition of different block types:

```mermaid
graph TD
    subgraph "Template-Based Grid Components"
        RootGrid["RootGrid<T, Layout>"]
        HashBlock["HashBlock<Node>"]
        PointerBlock["PointerBlock<Bshift, Node>"]
        DenseBlock["DenseBlock<Bshift, Node>"]
        PlaceData["PlaceData<T>"]
        
        RootGrid --> HashBlock
        HashBlock --> PointerBlock
        PointerBlock --> DenseBlock
        DenseBlock --> PlaceData
    end

    subgraph "Sample Configuration"
        Config["using Grid = RootGrid<char, \nHashBlock<PointerBlock<11, \nDenseBlock<8, PlaceData<char>>>>>"]
    end
```

Sources: [10/03/01.cpp:6-180](), [10/04/06.cpp:12-222]()

### Block Types

The codebase implements several block types, each with different storage characteristics:

1. **DenseBlock**: A dense 2D array of elements with fixed size
   ```cpp
   Node m_data[B][B];
   ```

2. **PointerBlock**: A 2D array of pointers to other blocks
   ```cpp
   std::unique_ptr<Node> m_data[B][B];
   ```

3. **HashBlock**: A hash map for sparse storage
   ```cpp
   std::unordered_map<std::tuple<int, int>, Node, MyHash> m_data;
   ```

4. **PlaceData**: A leaf node that stores the actual data
   ```cpp
   T m_value;
   ```

Sources: [10/03/01.cpp:6-125](), [10/04/06.cpp:12-144]()

### Recursive Coordinate Mapping

The template-based implementation uses recursion to traverse the hierarchy:

```cpp
// Reading value through hierarchy
template <class Node>
static T _read(Node const &node, int x, int y) {
    if constexpr (node.isPlace) {
        return node.read();
    } else {
        auto const *child = node.fetch(x >> node.bitShift, y >> node.bitShift);
        if (!child)
            return T{};
        return _read(*child, x, y);
    }
}
```

Sources: [10/03/01.cpp:131-145](), [10/04/06.cpp:150-164]()

## Parallel Computing Considerations

The codebase includes several implementations that address parallel computing concerns.

### Thread Safety

Thread-safe implementations use mutexes or spinlocks to protect concurrent block creation:

```mermaid
graph TD
    subgraph "Thread-Safe Block Access"
        Thread1["Thread 1"]
        Thread2["Thread 2"]
        Block["Block (x,y)"]
        Mutex["Mutex (x,y)"]
        
        Thread1 -- "Attempts write" --> Block
        Thread2 -- "Attempts write" --> Block
        
        Thread1 -- "Locks" --> Mutex
        Thread2 -- "Waits for lock" --> Mutex
        
        Mutex -- "Guards" --> Block
    end
```

Sources: [10/04/02.cpp:20-38](), [10/04/03.cpp:20-38](), [10/04/04.cpp:21-39](), [10/04/05.cpp:21-58]()

The grid uses an array of mutexes/spinlocks that mirrors the structure of the block array:

```cpp
// Mutex array matching block array
tbb::spin_mutex m_mtx[B1][B1];
std::unique_ptr<Block> m_data[B1][B1];
```

Sources: [10/04/03.cpp:20-21](), [10/04/04.cpp:21-22](), [10/04/05.cpp:21-22]()

### Write Accessor Pattern

Some implementations use a write accessor pattern to improve performance with cached block lookups:

```cpp
struct WriteAccessor {
    Grid &that;
    std::map<std::tuple<int, int>, Block *> m_cached;
    
    void write(int x, int y, char value) {
        // Use cached block or fetch and cache it
        // ...
    }
};
```

Sources: [10/04/05.cpp:31-58](), [10/04/06.cpp:166-202]()

### Parallel Traversal

The foreach operation is parallelized using OpenMP:

```cpp
template <class Func>
void foreach(Func const &func) {
    #pragma omp parallel for collapse(2)
    for (int x1 = 0; x1 < B1; x1++) {
        for (int y1 = 0; y1 < B1; y1++) {
            // Process block if it exists
        }
    }
}
```

Sources: [10/04/01.cpp:36-51](), [10/04/02.cpp:42-57](), [10/04/03.cpp:42-57](), [10/04/04.cpp:43-58](), [10/04/05.cpp:60-76](), [10/04/06.cpp:66-75]()

## Memory Efficiency

The grid implementations use several techniques to optimize memory usage.

### Sparse Storage

Blocks are allocated only when needed, making the structure memory-efficient for sparse data:

```cpp
void write(int x, int y, char value) {
    auto &block = m_data[(x >> Bshift) & B1mask][(y >> Bshift) & B1mask];
    if (!block)
        block = std::make_unique<Block>();  // Lazy allocation
    block->m_block[x & Bmask][y & Bmask] = value;
}
```

Sources: [10/03/00.cpp:27-32](), [10/04/00.cpp:27-32]()

### Garbage Collection

Some implementations include garbage collection to free empty blocks:

```cpp
void gc() {
    for (int x1 = 0; x1 < B1; x1++) {
        for (int y1 = 0; y1 < B1; y1++) {
            // Check if block is empty and free it if so
        }
    }
}
```

Sources: [10/03/00z.cpp:52-70]()

### Memory Mapping

For very large grids, the codebase demonstrates memory mapping techniques to handle sizes that exceed physical memory:

```cpp
float *arr = (float *)mmap(0, size,
                         PROT_READ | PROT_WRITE,
                         MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE,
                         -1, 0);
```

Sources: [10/07/01.cpp:9-17]()

## Applications

The spatial data structures in this codebase are used for various applications:

1. **Particle Tracing**: Tracking positions of particles through space
2. **Field Computations**: Computing field values at points using stencil operations
3. **Sparse Data Management**: Efficiently storing and accessing sparse spatial data

Example of particle tracing using a grid:

```cpp
float px = -100.f, py = 100.f;
float vx = 0.2f, vy = -0.6f;

for (int step = 0; step < N; step++) {
    int x = (int)std::floor(px + vx * step);
    int y = (int)std::floor(py + vy * step);
    a->write(x, y, 1);  // Mark grid cell as visited
}
```

Sources: [10/03/00.cpp:58-67](), [10/04/00.cpp:58-67](), [10/04/01.cpp:62-67]()

## Performance Considerations

For optimal performance with spatial data structures, consider:

1. **Block Size**: Adjust `Bshift` (default 8, resulting in 256×256 blocks) based on data locality
2. **Grid Size**: Adjust `B1shift` (default 11, resulting in 2048×2048 grid) based on expected data range
3. **Mutex Type**: Choose between `std::mutex` and `tbb::spin_mutex` depending on contention patterns
4. **Block Type**: Choose appropriate block types (dense, pointer, hash) based on data distribution

Sources: [10/03/00.cpp:6-12](), [10/04/00.cpp:6-12](), [10/04/03.cpp:20](), [10/04/04.cpp:21](), [10/03/01.cpp:182](), [10/04/06.cpp:224]()

## Integration with Other Systems

The spatial data structures can be integrated with other systems in the codebase:

1. **Parallel Computing**: Uses OpenMP and TBB for parallelism (see [Concurrency and Atomic Operations](#3))
2. **CUDA Programming**: Can be adapted for GPU computation (see [CUDA Programming](#5))
3. **Memory Tracking**: Can use memory allocation tracking (see [Memory Tracking and Analysis](#7))

---

# Page: Memory Tracking and Analysis

# Memory Tracking and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/mallochook/CMakeLists.txt](slides/mallochook/CMakeLists.txt)
- [slides/mallochook/alloc_action.hpp](slides/mallochook/alloc_action.hpp)
- [slides/mallochook/check.cpp](slides/mallochook/check.cpp)
- [slides/mallochook/hook.cpp](slides/mallochook/hook.cpp)
- [slides/mallochook/main.cpp](slides/mallochook/main.cpp)
- [slides/mallochook/plot.cpp](slides/mallochook/plot.cpp)

</details>



## Purpose and Scope

The Memory Tracking and Analysis system provides tools for monitoring, visualizing, and debugging memory allocations in C++ applications. It enables developers to track memory usage patterns, detect memory leaks, and analyze allocation behavior across different data structures. The system works by hooking into the standard memory allocation functions and recording detailed information about each allocation and deallocation event.

This page documents the memory tracking framework implementation, its components, and how they work together to provide insights into memory behavior. For information about specific memory optimization techniques, see [Memory Alignment and Cache Effects](#6.1).

Sources: [slides/mallochook/CMakeLists.txt:1-23](), [slides/mallochook/hook.cpp:1-442]()

## System Architecture

The memory tracking system consists of three main components:

1. **Memory Hooking Library** - Intercepts memory allocation/deallocation calls
2. **Memory Visualization Tool** - Generates visual representations of memory usage over time
3. **Memory Leak Detection** - Identifies and reports memory leaks and usage errors

```mermaid
flowchart TB
    subgraph "Application"
        AppCode["Application Code"]
    end

    subgraph "Memory Tracking System"
        MallocHook["Memory Hooking Library\n(mallochook)"]
        MemViz["Memory Visualization\n(plot_alloc_actions)"]
        LeakCheck["Memory Leak Detection\n(leakcheck)"]
    end

    AppCode -- "malloc/free\nnew/delete" --> MallocHook
    MallocHook -- "Records\nAllocActions" --> MemViz
    MallocHook -- "Alternative\nImplementation" --> LeakCheck
    
    subgraph "Output"
        SVG["SVG/HTML Visualization"]
        ErrorReports["Leak & Error Reports"]
    end
    
    MemViz --> SVG
    LeakCheck --> ErrorReports
```

Each component serves a specific role in the system:
- The Memory Hooking Library overrides standard memory functions to track allocations
- The Visualization Tool converts allocation data into timeline-based graphics
- The Leak Detection component identifies memory errors and leaks

Sources: [slides/mallochook/CMakeLists.txt:13-15](), [slides/mallochook/hook.cpp:13-14](), [slides/mallochook/check.cpp:36-52](), [slides/mallochook/plot.cpp:226-316]()

## Memory Allocation Tracking

### Core Data Structures

The system captures memory operations using the following data structures:

```mermaid
classDiagram
    class "AllocOp" {
        <<enum>>
        New
        Delete
        NewArray
        DeleteArray
        Malloc
        Free
    }
    
    class "AllocAction" {
        AllocOp op
        uint32_t tid
        void* ptr
        size_t size
        size_t align
        void* caller
        uint64_t time
    }
    
    class "GlobalData" {
        bool enable
        std::deque<AllocAction> actions
        std::mutex lock
        on(AllocOp, void*, size_t, size_t, void*)
    }
    
    AllocAction --> AllocOp
    GlobalData --> AllocAction: records
```

The system records each memory operation with:
- The operation type (allocation or deallocation)
- Thread ID
- Memory address
- Size
- Alignment requirements
- Caller address (for stack trace)
- Timestamp

Sources: [slides/mallochook/alloc_action.hpp:1-53](), [slides/mallochook/hook.cpp:16-31]()

### Memory Function Hooking

The system intercepts memory operations by overriding standard C and C++ memory functions:

| C Functions | C++ Operators | Aligned Memory |
|-------------|---------------|----------------|
| malloc      | operator new  | aligned_alloc  |
| free        | operator delete | posix_memalign |
| calloc      | operator new[] | memalign      |
| realloc     | operator delete[] | valloc     |
| reallocarray |              |                |

For each operation, the system:
1. Temporarily disables tracking to prevent recursive tracking
2. Calls the original allocation function
3. Records the allocation event with metadata
4. Returns the result to the caller

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Hook as "Memory Hook"
    participant Libc as "Original libc/C++ function"
    participant Tracker as "GlobalData tracker"
    
    App->>Hook: "malloc(size)"
    Hook->>Hook: "EnableGuard (prevents recursion)"
    Hook->>Libc: "REAL_LIBC(malloc)(size)"
    Libc-->>Hook: "Return pointer"
    Hook->>Tracker: "global.on(AllocOp::Malloc, ptr, size...)"
    Tracker->>Tracker: "Record allocation"
    Hook-->>App: "Return pointer"
```

Sources: [slides/mallochook/hook.cpp:117-441]()

## Memory Usage Visualization

### Data Collection and Processing

The memory hooking system collects allocation events during program execution and generates a visualization when the program terminates. The visualization process:

1. Collects `AllocAction` records in a deque during execution
2. At program exit, processes the records to build a timeline of memory blocks
3. Calculates the time range and visual dimensions
4. Generates an SVG/HTML visualization

```mermaid
flowchart LR
    subgraph "Runtime Collection"
        Memory["Memory Operations"] --> Actions["AllocAction Records"]
    end
    
    subgraph "Visualization Processing"
        Actions --> LifeBlocks["LifeBlock Creation"]
        LifeBlocks --> SVGGeneration["SVG/HTML Generation"]
    end
    
    SVGGeneration --> Output["Interactive Visualization"]
```

The `LifeBlock` structure used for visualization represents the complete lifecycle of a memory block:

```mermaid
classDiagram
    class "LifeBlock" {
        AllocOp start_op
        AllocOp end_op
        uint32_t start_tid
        uint32_t end_tid
        size_t size
        void* start_caller
        void* end_caller
        uint64_t start_time
        uint64_t end_time
    }
```

Sources: [slides/mallochook/plot.cpp:15-25](), [slides/mallochook/plot.cpp:226-269]()

### Visual Representation

The visualization presents memory blocks as rectangles on a timeline, where:

- X-axis represents time
- Y-axis stacks memory blocks
- Block width corresponds to lifetime (allocation to deallocation)
- Block height corresponds to memory size
- Block colors indicate the allocation site

The generated visualization is an interactive HTML/SVG document that allows panning and zooming to explore memory patterns in detail.

```mermaid
flowchart TB
    subgraph "Visualization Process"
        direction LR
        A[Calculate Block Dimensions] --> B[Generate SVG Elements]
        B --> C[Add Interactive Features]
    end
    
    subgraph "Memory Block Layout"
        direction TB
        T[Time] --> |X-axis| Layout
        S[Size] --> |Height| Layout
        Layout[Memory Block Visualization]
    end
```

Sources: [slides/mallochook/plot.cpp:270-316](), [slides/mallochook/plot.cpp:56-224]()

## Memory Leak Detection

The memory leak detection system provides an alternative implementation that focuses on finding common memory errors:

### Detected Issues

1. **Memory Leaks** - Memory that is allocated but never freed
2. **Double Allocations** - Attempting to allocate memory at an already allocated address
3. **Invalid Frees** - Attempting to free memory that wasn't allocated
4. **Mismatched Allocation/Deallocation** - Using incorrect function pairs (e.g., `new`/`free`)
5. **Size/Alignment Errors** - Specifying incorrect size or alignment during deallocation

```mermaid
flowchart TD
    subgraph "Allocation Tracking"
        direction LR
        Allocate["Allocation Operation"] --> Record["Record in allocated map"]
        Deallocate["Deallocation Operation"] --> Check["Check against allocated map"]
    end
    
    subgraph "Error Detection"
        direction TB
        Check --> Leak["Memory Leak"]
        Check --> Double["Double Allocation"]
        Check --> Invalid["Invalid Free"]
        Check --> Mismatch["Mismatched Alloc/Dealloc"]
        Check --> SizeAlign["Size/Alignment Error"]
    end
    
    Record --> SymbolLookup["addr2sym()"]
    Check --> SymbolLookup
    SymbolLookup --> ErrorReport["Human-readable Error Reports"]
```

The system uses stack trace information to provide human-readable error reports that include the function names of the code that caused the error, making it easier to pinpoint the source of memory issues.

Sources: [slides/mallochook/check.cpp:14-35](), [slides/mallochook/check.cpp:36-90]()

## Usage Example

The memory tracking system can be used to analyze different container allocation patterns as demonstrated in the example application:

```mermaid
gantt
    title "Memory Allocation Patterns of Containers"
    dateFormat X
    axisFormat %s
    
    section "std::vector"
    Initial allocation       :a1, 0, 10
    Growth (doubling)        :a2, 10, 20
    Growth (doubling)        :a3, 30, 40
    
    section "std::deque"
    Block allocations        :b1, 50, 55
    Block allocations        :b2, 60, 65
    
    section "std::list"
    Node allocations         :c1, 70, 100
    
    section "std::set"
    Tree node allocations    :d1, 110, 140
```

The example application demonstrates the unique allocation patterns of different container types:
- `std::vector` shows exponential growth with reallocation
- `std::deque` shows block-based allocations
- `std::list` and associative containers show per-node allocations

Sources: [slides/mallochook/main.cpp:1-71]()

## Implementation Details

### Platform Support

The system includes platform-specific code to ensure compatibility with different operating systems:

| Feature | Unix | Windows |
|---------|------|---------|
| Thread ID | `gettid()` | `GetCurrentThreadId()` |
| Libc functions | Direct libc access | Heap API wrappers |
| Aligned memory | Supported | Limited support |
| Page size | `sysconf(_SC_PAGESIZE)` | `GetSystemInfo()` |

### Preventing Recursion

To prevent infinite recursion when the tracking system itself allocates memory, an `EnableGuard` class is used:

```mermaid
sequenceDiagram
    participant Hook as "Memory Hook Function"
    participant Guard as "EnableGuard"
    participant Global as "GlobalData"
    participant Libc as "Original libc function"
    
    Hook->>Guard: "Create EnableGuard"
    Guard->>Global: "Disable tracking"
    Hook->>Libc: "Call original function"
    Hook->>Guard: "Check if was_enable"
    alt was enabled
        Hook->>Global: "Record operation"
    end
    Guard->>Global: "Restore previous state"
```

This guard pattern temporarily disables tracking during the hook's execution, preventing the hook from tracking its own memory operations.

Sources: [slides/mallochook/hook.cpp:53-68](), [slides/mallochook/check.cpp:92-107]()

## Building and Integration

The Memory Tracking system is built as shared libraries that can be integrated into applications:

1. `mallochook` - For memory tracking and visualization
2. `leakcheck` - For memory leak detection

An application can be linked against one of these libraries to enable memory tracking. The system uses dynamic symbol interposition to replace standard memory functions at runtime.

```mermaid
flowchart LR
    subgraph "Build System"
        CMake["CMakeLists.txt"]
        HookLib["libmallochook.so"]
        LeakLib["libleakcheck.so"]
        App["Application"]
    end
    
    CMake --> HookLib
    CMake --> LeakLib
    CMake --> App
    HookLib --> |link| App
    LeakLib --> |alternative link| App
```

Sources: [slides/mallochook/CMakeLists.txt:1-23]()

## Limitations and Considerations

- **Performance Impact**: The tracking system adds overhead to every memory operation
- **Visualization Size**: For applications with many allocations, the visualization can become very large
- **Platform Specifics**: Some features are platform-dependent
- **Thread Safety**: The system uses mutexes to ensure thread-safe operation
- **Memory Overhead**: The system itself uses memory to track allocations

The system is primarily designed as a debugging and analysis tool, not for production environments where performance is critical.

Sources: [slides/mallochook/hook.cpp:16-31](), [slides/mallochook/plot.cpp:226-269]()

---

# Page: malloc/new Hooking

# malloc/new Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/mallochook/CMakeLists.txt](slides/mallochook/CMakeLists.txt)
- [slides/mallochook/alloc_action.hpp](slides/mallochook/alloc_action.hpp)
- [slides/mallochook/check.cpp](slides/mallochook/check.cpp)
- [slides/mallochook/hook.cpp](slides/mallochook/hook.cpp)
- [slides/mallochook/main.cpp](slides/mallochook/main.cpp)
- [slides/mallochook/plot.cpp](slides/mallochook/plot.cpp)

</details>



## Purpose and Scope

This document details the memory allocation hooking system implemented in the course repository. This system allows for intercepting C and C++ memory allocation and deallocation functions (such as `malloc`, `free`, `new`, and `delete`) to track memory usage, visualize allocation patterns, and detect memory leaks. For memory leak detection specifically, see [Memory Leak Detection](#7.2).

## System Overview

The malloc/new hooking system replaces standard memory allocation functions with custom implementations that perform the original memory operations while also recording metadata about each operation. This enables analysis of memory usage patterns without modifying application code.

```mermaid
flowchart TD
    subgraph "Application Code"
        AppMemOps["Memory Operations"]
    end

    subgraph "Hooking Layer"
        MemHooks["Function Hooks"]
        Tracking["Allocation Tracking"]
        Guard["Recursive Guard"]
    end

    subgraph "Original Functions"
        LibcFuncs["Libc Memory Functions"]
    end

    subgraph "Analysis Tools"
        Visualization["Memory Visualization"]
        LeakDetection["Leak Detection"]
    end

    AppMemOps -->|"malloc/new/etc."| MemHooks
    MemHooks -->|"Record operation"| Tracking
    MemHooks -->|"Call original function"| LibcFuncs
    Tracking --> Visualization
    Tracking --> LeakDetection
    Guard -->|"Prevents recursive tracking"| MemHooks
```

Sources: [slides/mallochook/hook.cpp:1-442](), [slides/mallochook/alloc_action.hpp:1-53]()

## Core Components

### AllocAction Structure

The `AllocAction` structure records detailed information about each memory operation:

```mermaid
classDiagram
    class AllocAction {
        AllocOp op
        uint32_t tid
        void* ptr
        size_t size
        size_t align
        void* caller
        uint64_t time
    }
    
    class AllocOp {
        <<enumeration>>
        New
        Delete
        NewArray
        DeleteArray
        Malloc
        Free
    }
    
    AllocAction --> AllocOp
```

Sources: [slides/mallochook/alloc_action.hpp:1-53]()

### Memory Operation Tracking

The system maintains a global data structure that records all memory operations through a thread-safe mechanism:

```mermaid
flowchart TD
    subgraph "GlobalData"
        Enable["bool enable"]
        ActionQueue["std::deque<AllocAction>"]
        Mutex["std::mutex lock"]
        On["on() method"]
    end
    
    subgraph "EnableGuard"
        WasEnable["bool was_enable"]
        Constructor["Constructor: Disable tracking"]
        Destructor["Destructor: Restore state"]
    end
    
    On -->|"Records"| ActionQueue
    Constructor -->|"Temporarily disables"| Enable
    Destructor -->|"Restores"| Enable
```

Sources: [slides/mallochook/hook.cpp:16-70]()

## Function Hooking Implementation

The system overrides both C memory functions and C++ memory operators. The hooking mechanism varies by platform:

### C Function Hooking

On GNU/Linux systems, the system uses `__libc_*` functions to access the original implementations:

```mermaid
flowchart LR
    subgraph "Application"
        MallocCall["malloc() call"]
    end
    
    subgraph "Hook Implementation"
        HookedMalloc["Overridden malloc()"]
        Guard["EnableGuard"]
        Record["Record operation"]
    end
    
    subgraph "Libc"
        LibcMalloc["__libc_malloc()"]
    end
    
    MallocCall --> HookedMalloc
    HookedMalloc --> Guard
    HookedMalloc --> LibcMalloc
    HookedMalloc -->|"If not recursive"| Record
```

Sources: [slides/mallochook/hook.cpp:72-116](), [slides/mallochook/hook.cpp:117-232]()

### C++ Operator Hooking

The system also overrides C++ memory operators like `new` and `delete`:

```mermaid
flowchart LR
    subgraph "Application"
        NewCall["new expression"]
    end
    
    subgraph "Hook Implementation"
        OperatorNew["operator new()"]
        Guard["EnableGuard"]
        Record["Record operation"]
    end
    
    subgraph "Libc"
        LibcMalloc["__libc_malloc()"]
    end
    
    NewCall --> OperatorNew
    OperatorNew --> Guard
    OperatorNew --> LibcMalloc
    OperatorNew -->|"If not recursive"| Record
    OperatorNew -->|"If allocation failed"| ThrowBadAlloc["throw std::bad_alloc()"]
```

Sources: [slides/mallochook/hook.cpp:234-312](), [slides/mallochook/hook.cpp:314-332](), [slides/mallochook/hook.cpp:334-441]()

## Platform Support and Conditional Compilation

The hooking system handles platform differences through conditional compilation:

| Platform | Hook Method | Memory Alignment Support |
|----------|-------------|--------------------------|
| GNU/Linux | `__libc_*` functions | Full support |
| Windows | `HeapAlloc`/`HeapFree` | Limited support |
| Others | Direct calls | Not supported |

Sources: [slides/mallochook/hook.cpp:72-115](), [slides/mallochook/hook.cpp:334-441]()

## Memory Visualization

The system includes a visualization component that creates an SVG/HTML representation of memory allocations over time:

```mermaid
flowchart TD
    ActionQueue["std::deque<AllocAction>"] -->|"Convert to"| LifeBlocks["LifeBlock records"]
    LifeBlocks -->|"Generate SVG"| SvgWriter
    SvgWriter -->|"Output"| MallocHTML["malloc.html"]
    
    subgraph "LifeBlock"
        StartOp["AllocOp start_op"]
        EndOp["AllocOp end_op"]
        StartTid["uint32_t start_tid"]
        EndTid["uint32_t end_tid"]
        Size["size_t size"]
        StartCaller["void* start_caller"]
        EndCaller["void* end_caller"]
        StartTime["uint64_t start_time"]
        EndTime["uint64_t end_time"]
    end
```

The visualization plots each memory block's lifetime, with its size represented by the height and its allocation/deallocation points identified by colors derived from the calling locations.

Sources: [slides/mallochook/plot.cpp:1-334](), [slides/mallochook/hook.cpp:16-30]()

## Usage Example

The system is demonstrated with various container types to show their memory allocation patterns:

```mermaid
flowchart TD
    subgraph "Standard Containers"
        Vector["std::vector"]
        Deque["std::deque"]
        List["std::list"]
        Set["std::set"]
        UnorderedSet["std::unordered_set"]
    end
    
    subgraph "Third-party Containers"
        RobinSet["tsl::robin_set"]
        FlatHashSet["absl::flat_hash_set"]
        NodeHashSet["absl::node_hash_set"]
    end
    
    Application -->|"Uses"| Vector & Deque & List & Set & UnorderedSet & RobinSet & FlatHashSet & NodeHashSet
    Vector & Deque & List & Set & UnorderedSet & RobinSet & FlatHashSet & NodeHashSet -->|"Memory operations"| HookingSystem["Hooking System"]
    HookingSystem -->|"Generates"| Visualization["Visualization"]
```

Sources: [slides/mallochook/main.cpp:1-71]()

## Integration

The hooking system is built as a shared library that can be preloaded or linked directly with the target application:

```mermaid
flowchart TD
    Source["hook.cpp, plot.cpp"] -->|"Compile"| MallocHook["libmallochook.so"]
    CheckSource["check.cpp"] -->|"Compile"| LeakCheck["libleakcheck.so"]
    
    Application -->|"Link with -lmallochook"| MallocHook
    Application -->|"Link with -lleakcheck"| LeakCheck
    
    MallocHook -->|"Enables"| Visualization["Memory visualization"]
    LeakCheck -->|"Enables"| LeakDetection["Memory leak detection"]
```

Sources: [slides/mallochook/CMakeLists.txt:1-23]()

## Technical Details

### Recursive Allocation Prevention

The `EnableGuard` class prevents recursive tracking when the hooking functions themselves allocate memory:

```cpp
EnableGuard ena;  // Disables tracking
void *ptr = REAL_LIBC(malloc)(size);  // Calls original function
if (ena) {  // If tracking was enabled before
    global.on(AllocOp::Malloc, ptr, size, kNone, __builtin_return_address(0));
}
```

This guard pattern is used consistently throughout all hooked functions to prevent infinite recursion.

Sources: [slides/mallochook/hook.cpp:53-68](), [slides/mallochook/hook.cpp:117-125]()

### Cross-Platform Implementation

The system handles cross-platform differences through preprocessor macros and conditional compilation:

```cpp
#if __GNUC__
extern "C" void *__libc_malloc(size_t size) noexcept;
// Other __libc_ function declarations
#define REAL_LIBC(name) __libc_##name
#define MAY_OVERRIDE_MALLOC 1
#define MAY_SUPPORT_MEMALIGN 1
#elif _MSC_VER
// Windows implementation using HeapAlloc
#define REAL_LIBC(name) msvc_##name
#define MAY_OVERRIDE_MALLOC 1
#define MAY_SUPPORT_MEMALIGN 0
#else
#define REAL_LIBC(name) name
#define MAY_OVERRIDE_MALLOC 0
#define MAY_SUPPORT_MEMALIGN 0
#endif
```

Sources: [slides/mallochook/hook.cpp:72-115]()

### C++17 Aligned Memory Operations

The system includes support for C++17's aligned allocation functions when the compiler supports them:

```cpp
#if (__cplusplus > 201402L || defined(__cpp_aligned_new))
#if MAY_SUPPORT_MEMALIGN
// Implementations of aligned allocation operators
#endif
#endif
```

Sources: [slides/mallochook/hook.cpp:334-441]()

## Conclusion

The malloc/new hooking system provides a powerful mechanism for tracking memory allocations in C and C++ programs without modifying application code. It supports detailed visualization of memory usage patterns and can be extended to detect memory leaks and other memory-related issues. The system is implemented with careful attention to platform differences and is designed to minimize overhead and avoid recursive tracking issues.

---

# Page: Memory Leak Detection

# Memory Leak Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/mallochook/CMakeLists.txt](slides/mallochook/CMakeLists.txt)
- [slides/mallochook/alloc_action.hpp](slides/mallochook/alloc_action.hpp)
- [slides/mallochook/check.cpp](slides/mallochook/check.cpp)
- [slides/mallochook/hook.cpp](slides/mallochook/hook.cpp)
- [slides/mallochook/main.cpp](slides/mallochook/main.cpp)
- [slides/mallochook/plot.cpp](slides/mallochook/plot.cpp)

</details>



## Purpose and Scope

This document describes the memory leak detection system implemented in the codebase. The system provides tools for tracking memory allocations, identifying memory leaks, and visualizing memory usage patterns over time. This system works by hooking into standard C/C++ memory allocation functions (`malloc`, `new`, etc.) and tracking all memory operations.

For information about the memory allocation hooking mechanism itself, see [malloc/new Hooking](#7.1).

Sources: [slides/mallochook/CMakeLists.txt:1-23](), [slides/mallochook/check.cpp:1-294]()

## System Overview

The memory leak detection system consists of two primary components:

1. **Memory Leak Detection Library** (`leakcheck`) - Tracks allocations and reports leaks at program termination
2. **Memory Visualization Component** - Creates visual representations of memory allocation patterns over time

```mermaid
flowchart TB
    subgraph "Memory Tracking System"
        Hook["Memory Allocation Hooks"]
        AllocTracker["AllocAction Tracker"]
        LeakDetector["Leak Detection (GlobalData)"]
        Visualizer["Memory Visualizer (plot_alloc_actions)"]
    end

    subgraph "Standard Memory Functions"
        MallocFree["malloc/free"]
        NewDelete["operator new/delete"]
        AlignedAlloc["aligned_alloc"]
    end

    subgraph "Program"
        AppCode["Application Code"]
    end

    AppCode --> MallocFree
    AppCode --> NewDelete
    AppCode --> AlignedAlloc
    
    MallocFree --> Hook
    NewDelete --> Hook
    AlignedAlloc --> Hook
    
    Hook --> AllocTracker
    AllocTracker --> LeakDetector
    AllocTracker --> Visualizer
```

Sources: [slides/mallochook/CMakeLists.txt:1-23](), [slides/mallochook/hook.cpp:1-442](), [slides/mallochook/check.cpp:1-294]()

## Memory Leak Detection Implementation

The leak detection system is primarily implemented in `check.cpp`. It uses a global data structure to track all memory allocations and deallocations, reporting any unfreed memory when the program terminates.

### Core Components

```mermaid
classDiagram
    class AllocAction {
        +AllocOp op
        +uint32_t tid
        +void* ptr
        +size_t size
        +size_t align
        +void* caller
        +uint64_t time
    }
    
    class GlobalData {
        +std::map~void*, AllocAction~ allocated
        +bool enable
        +std::mutex lock
        +on(AllocOp, void*, size_t, size_t, void*)
    }
    
    class EnableGuard {
        +bool was_enable
        +operator bool()
    }
    
    AllocAction --* GlobalData : tracked in
    GlobalData --> EnableGuard : uses
```

Sources: [slides/mallochook/check.cpp:11-107](), [slides/mallochook/alloc_action.hpp:1-53]()

### Detection Process

1. **Initialization**: When the program starts, the `GlobalData` object is created, which will track all memory allocations.
2. **Memory Operation Interception**: All memory allocation functions (`new`, `malloc`, etc.) and deallocation functions (`delete`, `free`, etc.) are overridden.
3. **Tracking**: For each allocation, details are recorded in the `allocated` map. For each deallocation, the corresponding entry is removed from the map.
4. **Leak Reporting**: When the program terminates, the destructor of `GlobalData` reports any memory blocks still in the `allocated` map as leaks.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Op as "Memory Operators"
    participant Global as "GlobalData"
    
    App->>Op: operator new(size)
    Op->>Op: EnableGuard ena
    Op->>Op: ptr = malloc(size)
    Op->>Global: on(AllocOp::New, ptr, size, align, caller)
    Global->>Global: allocated[ptr] = action
    Op->>App: return ptr
    
    App->>Op: operator delete(ptr)
    Op->>Op: EnableGuard ena
    Op->>Global: on(AllocOp::Delete, ptr, size, align, caller)
    Global->>Global: allocated.erase(ptr)
    Op->>Op: free(ptr)
    
    App->>App: Program Exit
    Global->>App: Report any remaining allocated memory as leaks
```

Sources: [slides/mallochook/check.cpp:36-90](), [slides/mallochook/check.cpp:111-293]()

### Key Features of Leak Detection

1. **Comprehensive Interception**: Intercepts all standard memory allocation and deallocation functions:
   - `malloc`, `free`, `calloc`, `realloc`
   - `operator new`, `operator delete` (including array versions and nothrow versions)
   - Aligned allocation functions

2. **Detailed Information**: For each leaked memory block, the system reports:
   - Memory address
   - Size of the allocation
   - Caller function (with symbol demangling)

3. **Error Detection**: Beyond just memory leaks, the system also detects:
   - Double allocations (allocating the same address twice)
   - Freeing non-allocated memory
   - Mismatch between allocation and deallocation methods (e.g., using `free` for memory allocated with `new`)
   - Mismatches in size or alignment specifications

Sources: [slides/mallochook/check.cpp:46-87]()

## Memory Visualization

In addition to detecting leaks, the system can visualize memory allocations over time, creating an HTML/SVG representation of memory usage patterns.

### Visualization Process

```mermaid
flowchart LR
    subgraph "Data Collection"
        Actions["AllocAction Deque"]
        LifeBlocks["LifeBlock Tracking"]
    end
    
    subgraph "Visualization"
        SVG["SvgWriter"]
        HTML["Interactive HTML"]
    end
    
    Actions --> LifeBlocks
    LifeBlocks --> SVG
    SVG --> HTML
```

Sources: [slides/mallochook/plot.cpp:15-25](), [slides/mallochook/plot.cpp:226-333]()

### Key Features of Visualization

1. **Timeline Visualization**: Memory blocks are displayed as rectangles, with:
   - X-axis representing time
   - Y-axis stacking memory blocks
   - Width representing the lifetime of the block
   - Height based on the square root of the allocation size

2. **Color Coding**: Different colors represent different allocation sites (callers).

3. **Interactive Display**: The visualization is generated as an interactive HTML file:
   - Zoom in/out with mouse wheel
   - Pan by dragging
   - Double-click to reset view

Sources: [slides/mallochook/plot.cpp:56-223](), [slides/mallochook/plot.cpp:292-315]()

## Usage Example

The system includes a demonstration program (`main.cpp`) that shows various memory allocation patterns from different C++ container classes. When run with the leak detection or visualization enabled, it provides insights into how these containers allocate and manage memory.

```mermaid
flowchart LR
    subgraph "Demo Program"
        Vector["std::vector"]
        Deque["std::deque"]  
        List["std::list"]
        Set["std::set"]
        UnorderedSet["std::unordered_set"]
        RobinSet["tsl::robin_set"]
        FlatHashSet["absl::flat_hash_set"]
        NodeHashSet["absl::node_hash_set"]
    end
    
    subgraph "Memory Tracking"
        MallocHook["mallochook library"]
        LeakCheck["leakcheck library"]
    end
    
    Vector --> MallocHook
    Deque --> MallocHook
    List --> MallocHook
    Set --> MallocHook
    UnorderedSet --> MallocHook
    RobinSet --> MallocHook
    FlatHashSet --> MallocHook
    NodeHashSet --> MallocHook
    
    MallocHook --> LeakCheck: can use alternatively
```

Sources: [slides/mallochook/main.cpp:1-71](), [slides/mallochook/CMakeLists.txt:13-16]()

## Integration into Projects

The memory leak detection system is designed to be easily integrated into existing projects. The two main libraries, `mallochook` (for visualization) and `leakcheck` (for leak detection), can be loaded separately depending on the desired functionality.

### Build System Integration

The system is built using CMake, with:
- `mallochook` shared library: visualization components
- `leakcheck` shared library: leak detection components

To use in a project, you would link against one of these libraries:

| Library | Purpose | Key Features |
|---------|---------|--------------|
| `mallochook` | Memory visualization | Tracks allocations and creates visual representation |
| `leakcheck` | Memory leak detection | Reports memory leaks and allocation errors |

Sources: [slides/mallochook/CMakeLists.txt:13-16]()

## Limitations and Considerations

1. **Runtime Overhead**: Tracking all memory operations adds performance overhead.

2. **Exit-only Detection**: Leaks are only detected when the program exits normally. Crashes or forced termination may prevent leak detection.

3. **System Memory Functions**: The system intercepts standard C/C++ memory functions but may not track custom allocators or platform-specific allocations.

4. **Threading Considerations**: While the system is thread-safe (using mutexes to protect shared data), it may introduce contention in highly threaded applications.

Sources: [slides/mallochook/check.cpp:36-52](), [slides/mallochook/hook.cpp:16-52]()

---

# Page: Testing and Experimentation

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

# Page: Expression Node Testing

# Expression Node Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/atomic/spin_barrier.hpp](slides/atomic/spin_barrier.hpp)
- [slides/bind/feat.cpp](slides/bind/feat.cpp)
- [slides/test/main.cpp](slides/test/main.cpp)
- [slides/test/testv2.cpp](slides/test/testv2.cpp)
- [slides/uncommon/CMakeLists.txt](slides/uncommon/CMakeLists.txt)
- [slides/uncommon/iso646.cpp](slides/uncommon/iso646.cpp)
- [slides/uncommon/noreturn.cpp](slides/uncommon/noreturn.cpp)
- [slides/uncommon/template_template.cpp](slides/uncommon/template_template.cpp)
- [slides/uncommon/va_args.cpp](slides/uncommon/va_args.cpp)
- [slides/uncommon/valarray.cpp](slides/uncommon/valarray.cpp)

</details>



## Purpose and Scope

The Expression Node Testing system is a template-based testing framework that enables expressive, self-documenting test assertions with detailed diagnostics. This framework allows developers to write test assertions that look like natural expressions while capturing the full expression tree for comprehensive error reporting when tests fail.

Unlike traditional testing frameworks that only report which assertion failed, this system provides a complete breakdown of intermediate evaluation results, making test failures easier to diagnose.

Sources: [slides/test/testv2.cpp:1-199]()

## Architecture Overview

The Expression Node Testing framework employs a template metaprogramming approach using the Curiously Recurring Template Pattern (CRTP) to build expression trees. These trees can be evaluated, inspected, and reported when assertions fail.

```mermaid
flowchart TD
    subgraph "Expression Tree Construction"
        Test["Test Code"] -->|Creates| Expr["Expression Nodes"]
        Expr -->|Combined with operators| OpTree["Operation Trees"]
        OpTree -->|Evaluated by| Expect["expect object"]
    end
    
    subgraph "Test Evaluation Flow"
        Expect -->|"Evaluates"| Result["Result (boolean)"]
        Result -->|"If false"| Error["Detailed Error Message"]
        Result -->|"If true"| Continue["Continue Testing"]
    end

    subgraph "Expression Composition"
        Simple["Simple Values"] -->|"Ex() macro"| Expr
        Functions["Function Calls"] -->|"Ef() macro"| Expr
    end
```

Sources: [slides/test/testv2.cpp:171-186](), [slides/test/testv2.cpp:188-191]()

## Core Components

The framework consists of several key components that work together to enable expression-based testing:

### Class Hierarchy

```mermaid
classDiagram
    class "NodeCommonBase" {
        <<struct>>
    }
    
    class "NodeBase~Derived~" {
        -self() : Derived&
        +operator==(), !=(), +(), etc.
        +base_show()
    }
    
    class "ExpressionNode~T~" {
        -m_value : T
        -m_name : string
        +result() : T
        +name() : string
        +show()
    }
    
    class "OperationNode~Comp, Ts...~" {
        -m_comp : Comp
        -m_args : tuple~Ts...~
        -m_name : string
        +result()
        +name() : string
        +show()
    }
    
    NodeCommonBase <|-- NodeBase
    NodeBase <|-- ExpressionNode
    NodeBase <|-- OperationNode
```

Sources: [slides/test/testv2.cpp:5-103](), [slides/test/testv2.cpp:105-136](), [slides/test/testv2.cpp:138-169]()

### Key Classes and Functions

1. **NodeCommonBase**: A marker interface used to identify objects that participate in the expression tree.

2. **NodeBase\<Derived\>**: A base class that implements CRTP and provides operator overloading for building expression trees.

3. **ExpressionNode\<T\>**: Represents a leaf node in the expression tree, typically containing a value or variable reference.

4. **OperationNode\<Comp, Ts...\>**: Represents an operation in the expression tree, combining multiple nodes with an operation.

5. **makeExpressionNode() and makeOperationNode()**: Factory functions for creating expression nodes.

6. **expect object**: The entry point for test assertions that evaluates expressions and reports failures.

Sources: [slides/test/testv2.cpp:105-136](), [slides/test/testv2.cpp:138-169](), [slides/test/testv2.cpp:171-186]()

## Expression Construction and Evaluation

### Expression Node Creation

The framework provides two key macros for creating expression nodes:

1. **Ex(value)**: Creates an ExpressionNode representing a value, using the stringified argument as the node name.
   ```cpp
   Ex(square)  // Creates an ExpressionNode with value=square and name="square"
   ```

2. **Ef(func)**: Creates an ExpressionNode representing a function, which can be called with arguments.
   ```cpp
   Ef(square)  // Creates a callable ExpressionNode that will invoke the square function
   ```

Sources: [slides/test/testv2.cpp:188-191]()

### Building Expression Trees

Expression nodes can be combined using standard C++ operators, which are overloaded to create operation nodes:

```
Ex(value1) + Ex(value2)   // Creates an addition operation node
Ex(func)(arg)             // Creates a function call operation node
Ex(value1) == Ex(value2)  // Creates an equality comparison operation node
```

Each operation creates a new node that captures both operands and the operation itself.

Sources: [slides/test/testv2.cpp:24-90]()

### Test Assertion Flow

```mermaid
sequenceDiagram
    participant Test as "Test Code"
    participant Expr as "Expression Tree"
    participant Expect as "expect object"
    participant Console as "Console Output"
    
    Test->>Expr: Constructs expression tree
    Test->>Expect: expect, expression
    Expect->>Expr: Evaluates expression
    
    alt Expression is true
        Expect-->>Test: Continue execution
    else Expression is false
        Expect->>Expr: Call show()
        Expr->>Console: Output expression name
        Expr->>Console: Output expression result
        Expr->>Console: Output sub-expressions
        Expect-->>Test: Abort execution
    end
```

Sources: [slides/test/testv2.cpp:171-186](), [slides/test/testv2.cpp:92-102]()

## Usage Examples

The Expression Node Testing framework is used by writing test assertions with the `expect` object:

```cpp
// Test that the square function returns 4 when given 2
expect, Ex(square)(2) == 4;

// Test that a complex expression evaluates to true
expect, Ex(a) + Ex(b) > Ex(c) * Ex(d);

// Test function calls with multiple arguments
expect, Ef(max)(Ex(a), Ex(b)) >= Ex(a);
```

When an assertion fails, the framework outputs detailed diagnostic information:

```
expect failed: square(2) == 4
    square(2) = 4
    square = <function-address>
    2 = 2
    4 = 4
```

Notice in this example how the framework prints out all intermediate values that contribute to the expression, making it easy to identify where a test fails.

Sources: [slides/test/testv2.cpp:193-199]()

## Technical Details

### CRTP Implementation

The framework uses CRTP to enable static polymorphism, allowing compile-time resolution of virtual-like method calls without the runtime overhead:

```cpp
template <class Derived>
struct NodeBase {
    private:
    Derived const &self() const {
        return static_cast<Derived const &>(*this);
    }
    // ...
}
```

This pattern allows the base class to call methods defined in the derived class.

Sources: [slides/test/testv2.cpp:10-22]()

### Expression Evaluation

Expression evaluation is performed by calling the `result()` method on the root node of the expression tree. For `OperationNode`, this recursively evaluates all child nodes and applies the operation:

```cpp
auto result() {
    return std::apply([&] (Ts ...args) {
        return m_comp(args.result()...);
    }, m_args);
}
```

Sources: [slides/test/testv2.cpp:114-118]()

### Error Reporting

When an assertion fails, the `show()` method is called on the root node, which outputs the node's name and result, then recursively calls `show()` on all child nodes:

```cpp
void show() {
    this->base_show();
    std::apply([] (Ts ...args) {
        int _[]{((void)args.show(), 0)...};
        (void)_;
    }, m_args);
}
```

This produces a detailed breakdown of the entire expression tree.

Sources: [slides/test/testv2.cpp:124-130](), [slides/test/testv2.cpp:92-102]()

## Integration and Extension

The Expression Node Testing framework is designed to be lightweight and header-only, making it easy to integrate into existing projects. It can be extended by:

1. Adding new operator overloads for additional C++ operators
2. Creating custom expression node types for domain-specific testing
3. Customizing the output format for specific needs

Its template-based design allows for type-safe assertions while still providing rich diagnostic information.

Sources: [slides/test/testv2.cpp:1-199]()

## Comparison with Other Testing Frameworks

Unlike traditional assertion frameworks that typically use macros like `ASSERT_EQ` or `EXPECT_TRUE`, the Expression Node Testing framework allows for more natural expression syntax while providing equally detailed diagnostics.

| Feature | Expression Node Testing | Traditional Frameworks |
|---------|-------------------------|------------------------|
| Assertion Syntax | `expect, Ex(a) == Ex(b)` | `ASSERT_EQ(a, b)` |
| Type Safety | Compile-time checked | Often runtime checked |
| Expression Complexity | Supports arbitrary nestings | Limited by macro implementation |
| Diagnostics | Full expression tree analysis | Usually just expected vs. actual values |
| Performance | Minimal runtime overhead | Various, often higher overhead |

Sources: [slides/test/testv2.cpp:171-186](), [slides/test/testv2.cpp:188-199]()

## Conclusion

The Expression Node Testing framework provides a powerful, expressive way to write test assertions with rich diagnostic capabilities. By combining template metaprogramming, operator overloading, and CRTP, it enables a natural testing syntax while capturing enough information to provide detailed reports when tests fail.

This framework is particularly useful for testing complex expressions where intermediate results are important for diagnosing failures, making it an valuable tool for developing robust, well-tested code.

Sources: [slides/test/testv2.cpp:1-199]()

---

# Page: Undefined Behavior Detection

# Undefined Behavior Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/design/detected.md](slides/design/detected.md)
- [slides/test/testv1.cpp](slides/test/testv1.cpp)
- [slides/undef/CMakeLists.txt](slides/undef/CMakeLists.txt)
- [slides/undef/README.md](slides/undef/README.md)
- [slides/undef/classic_repro_clang.cpp](slides/undef/classic_repro_clang.cpp)
- [slides/undef/main.cpp](slides/undef/main.cpp)

</details>



Undefined behavior (UB) represents a crucial concept in C++ programming where certain operations yield unpredictable results according to the language specification. This page documents techniques and tools to detect undefined behavior in C++ code, which is essential for writing robust, portable, and maintainable software. Proper detection of undefined behavior helps prevent silent failures, security vulnerabilities, and unexpected optimizations.

## Introduction to Undefined Behavior

Undefined behavior occurs when a program executes code whose behavior is not specified by the C++ standard. The compiler is free to handle such code in any way, including:

- Producing unexpected results
- Crashing the program
- Optimizing away checks that would otherwise catch errors
- Behaving normally in debug builds but failing in release builds

```mermaid
flowchart TD
    A["Program with Undefined Behavior"]
    B["Expected Behavior"]
    C["Program Crash"]
    D["Silent Data Corruption"]
    E["Security Vulnerability"]
    F["'Working' Code with Surprising Optimization"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
```

Sources: [slides/undef/README.md:46-101]()

## Categories of Undefined Behavior

Undefined behavior in C++ can be grouped into several major categories:

```mermaid
mindmap
    root["Undefined Behavior Categories"]
        ("Null Pointer Issues")
            ("Dereferencing null pointers")
            ("Dereferencing end iterators")
            ("Null this pointer")
        ("Pointer Aliasing")
            ("Incompatible reinterpret_cast")
            ("Accessing inactive union members")
            ("Unaligned pointer access")
        ("Arithmetic Operations")
            ("Signed integer overflow")
            ("Division by zero")
            ("Invalid shift operations")
        ("Function-Related")
            ("Missing return statement")
            ("Calling null function pointers")
        ("Lifecycle Issues")
            ("Using uninitialized variables")
            ("Out-of-bounds pointer arithmetic")
            ("Use-after-free/double-free")
            ("Mismatched allocation/deallocation")
        ("Library Function Issues")
            ("API contract violations")
            ("Iterator invalidation")
        ("Multithreading")
            ("Data races")
            ("Deadlocks")
```

Sources: [slides/undef/README.md:47-636]()

### Null Pointer Issues

Dereferencing null pointers or end iterators leads to undefined behavior:

```cpp
int *p = nullptr;
*p;          // UB: Dereferencing null pointer
std::vector<int> v;
*v.end();    // UB: Dereferencing end iterator
```

Sources: [slides/undef/README.md:48-114]()

### Pointer Aliasing Issues

Accessing memory through incompatible pointer types creates undefined behavior:

```cpp
int i;
float f = *(float *)&i;  // UB: Type punning through reinterpret_cast
```

Sources: [slides/undef/README.md:116-185]()

### Arithmetic Operations

Signed integer overflow, division by zero, and invalid shift operations:

```cpp
int i = INT_MAX;
i + 1;       // UB: Signed integer overflow
int j = 0;
i / j;       // UB: Division by zero
```

Sources: [slides/undef/README.md:211-256]()

### Function Issues

Missing return statements or calling null function pointers:

```cpp
int func() {
    // UB: No return statement in non-void function
}
```

Sources: [slides/undef/README.md:290-358]()

### Lifecycle Issues

Using uninitialized variables, accessing freed memory, or pointer misuse:

```cpp
int i;
std::cout << i;  // UB: Reading uninitialized variable
```

Sources: [slides/undef/README.md:360-510]()

## Detection Mechanisms

```mermaid
graph TD
    subgraph "Undefined Behavior Detection"
        A["Static Analysis"]
        B["Dynamic Analysis"]
        C["STL Debug Mode"]
        D["Compiler Warnings"]
    end
    
    A --> A1["Compiler Flags"]
    A --> A2["Static Analyzers"]
    
    B --> B1["Sanitizers"]
    B --> B2["Valgrind"]
    
    C --> C1["_GLIBCXX_DEBUG"]
    C --> C2["MSVC Debug Mode"]
    
    D --> D1["-Werror=return-type"]
    D --> D2["-Wall -Wextra"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style A1 fill:none
    style A2 fill:none
    style B1 fill:none
    style B2 fill:none
    style C1 fill:none
    style C2 fill:none
    style D1 fill:none
    style D2 fill:none
```

Sources: [slides/undef/main.cpp:1-2](), [slides/undef/README.md:39-45](), [slides/undef/CMakeLists.txt:10]()

### Standard Library Debug Mode

Many standard library implementations provide debug modes that can detect certain types of undefined behavior:

| Library Implementation | How to Enable Debug Mode | What It Detects |
|------------------------|--------------------------|--------------------|
| GCC libstdc++ | Define `_GLIBCXX_DEBUG` | Container bounds checking, iterator invalidation |
| MSVC STL | Use Debug configuration | Iterator validation, pointer checks |

Example of enabling the debug mode in a source file:

```cpp
#define _GLIBCXX_DEBUG
#include <vector>
```

Sources: [slides/undef/main.cpp:1-2](), [slides/undef/README.md:39-45]()

### Compiler Warnings and Flags

Compiler warnings can catch certain types of undefined behavior:

| Compiler Flag | What It Detects |
|---------------|-----------------|
| `-Werror=return-type` | Missing return statements in non-void functions |
| `-Wall -Wextra` | Many common programming errors |

Example CMake configuration:

```cmake
target_compile_options(main PRIVATE -Wall -Wextra -Werror=return-type)
```

Sources: [slides/undef/CMakeLists.txt:10]()

### Memory and Thread Sanitizers

Modern compilers include built-in sanitizers that can detect various kinds of undefined behavior:

| Sanitizer | What It Detects | Compiler Support |
|-----------|-----------------|------------------|
| AddressSanitizer (ASan) | Memory errors (use-after-free, buffer overflows) | GCC, Clang |
| UndefinedBehaviorSanitizer (UBSan) | Various undefined behaviors (integer overflow, null dereferences) | GCC, Clang |
| ThreadSanitizer (TSan) | Data races | GCC, Clang |
| MemorySanitizer (MSan) | Uninitialized memory reads | Clang |

Sources: [slides/undef/README.md:840-862]()

## Case Studies of Undefined Behavior Detection

### Case Study 1: Compiler Optimization and Null Function Pointers

A classic example of how undefined behavior can lead to surprising optimizations:

```cpp
static void func() {
    printf("func called\n");
}

typedef void (*func_t)();
static func_t fp = nullptr;

// This function declaration affects optimization
extern void set_fp();

int main() {
    fp();  // UB: Calling null function pointer
    return 0;
}
```

In this example, the compiler might optimize the null function pointer call directly to `func()` in release builds, hiding the undefined behavior.

Sources: [slides/undef/classic_repro_clang.cpp:1-18]()

### Case Study 2: Shift Operator Undefined Behavior

```cpp
constexpr auto func() {
    return -2 >> 1;  // UB: Right-shifting negative value
}
```

Right-shifting negative values is undefined in C++, but many compilers implement it as arithmetic shift.

Sources: [slides/undef/main.cpp:4-6]()

## Best Practices for Avoiding Undefined Behavior

```mermaid
graph TD
    A["Best Practices"]
    
    A --> B["Memory Management"]
    A --> C["Safe Pointer Usage"]
    A --> D["Initialization"]
    A --> E["Thread Safety"]
    
    B --> B1["Use smart pointers"]
    B --> B2["Use containers like vector/array"]
    
    C --> C1["Check for nullptr before dereferencing"]
    C --> C2["Use at() instead of operator[]"]
    
    D --> D1["Always initialize variables"]
    D --> D2["Use auto-idiom when possible"]
    
    E --> E1["Use mutex/locks for shared data"]
    E --> E2["Avoid data races with atomic operations"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style B1 fill:none
    style B2 fill:none
    style C1 fill:none
    style C2 fill:none
    style D1 fill:none
    style D2 fill:none
    style E1 fill:none
    style E2 fill:none
```

Sources: [slides/undef/README.md:842-862]()

### Memory Management

- Use smart pointers (`unique_ptr`, `shared_ptr`) instead of raw pointers
- Use containers like `std::vector` for managing dynamic arrays
- Ensure proper allocation/deallocation matching (`new`/`delete`, `new[]`/`delete[]`, `malloc`/`free`)

### Safe Pointer and Container Access

- Check for null before dereferencing pointers
- Use bounds-checking methods like `at()` instead of `operator[]`
- Be aware of iterator invalidation rules

### Proper Initialization

- Always initialize variables before use
- Use constructor initialization lists
- Consider using the "auto-idiom" for variables

### Thread Safety

- Use appropriate synchronization primitives (mutex, atomic)
- Avoid data races by ensuring proper happens-before relationships
- Be careful with lock ordering to prevent deadlocks

Sources: [slides/undef/README.md:637-805]()

## Enabling Debug Tools in Build Systems

### CMake Configuration

```cmake
# Debug mode
cmake -B build -DCMAKE_BUILD_TYPE=Debug

# Release mode
cmake -B build -DCMAKE_BUILD_TYPE=Release
```

For MSVC:
```
cmake --build build --config Debug
```

Sources: [slides/undef/README.md:854-862]()

## Summary

Undefined behavior in C++ is a significant source of bugs and security vulnerabilities. By using the detection tools and following best practices outlined in this document, developers can significantly reduce the risk of undefined behavior in their code:

1. Enable compiler warnings and treat them as errors
2. Use standard library debug modes
3. Deploy sanitizers for runtime detection
4. Follow safe coding practices, especially for memory management and multithreading
5. Build in Debug mode during development to catch issues early

Sources: [slides/undef/README.md:842-862]()
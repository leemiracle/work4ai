<!-- source: DeepWiki mcp.deepwiki.com · repo parallel101/course · page 1 Course Overview · fetched 2026-11-17 -->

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


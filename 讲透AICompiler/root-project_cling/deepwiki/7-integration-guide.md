<!-- source: DeepWiki mcp.deepwiki.com · repo root-project/cling · page 7 Integration Guide · fetched 2026-11-17 -->

# Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/Interpreter/CIFactory.h](include/cling/Interpreter/CIFactory.h)
- [include/cling/Interpreter/DynamicLibraryManager.h](include/cling/Interpreter/DynamicLibraryManager.h)
- [include/cling/Interpreter/Interpreter.h](include/cling/Interpreter/Interpreter.h)
- [include/cling/MetaProcessor/MetaProcessor.h](include/cling/MetaProcessor/MetaProcessor.h)
- [include/cling/Utils/Platform.h](include/cling/Utils/Platform.h)
- [lib/Interpreter/CIFactory.cpp](lib/Interpreter/CIFactory.cpp)
- [lib/Interpreter/DynamicLibraryManager.cpp](lib/Interpreter/DynamicLibraryManager.cpp)
- [lib/Interpreter/DynamicLibraryManagerSymbol.cpp](lib/Interpreter/DynamicLibraryManagerSymbol.cpp)
- [lib/Interpreter/IncrementalParser.cpp](lib/Interpreter/IncrementalParser.cpp)
- [lib/Interpreter/IncrementalParser.h](lib/Interpreter/IncrementalParser.h)
- [lib/Interpreter/Interpreter.cpp](lib/Interpreter/Interpreter.cpp)
- [lib/MetaProcessor/MetaParser.cpp](lib/MetaProcessor/MetaParser.cpp)
- [lib/MetaProcessor/MetaProcessor.cpp](lib/MetaProcessor/MetaProcessor.cpp)
- [lib/MetaProcessor/MetaSema.cpp](lib/MetaProcessor/MetaSema.cpp)
- [lib/UserInterface/UserInterface.cpp](lib/UserInterface/UserInterface.cpp)
- [lib/Utils/PlatformPosix.cpp](lib/Utils/PlatformPosix.cpp)
- [lib/Utils/PlatformWin.cpp](lib/Utils/PlatformWin.cpp)
- [tools/driver/cling.cpp](tools/driver/cling.cpp)

</details>



This document provides comprehensive guidance for developers who want to integrate the Cling C++ interpreter into their own applications. It covers build configuration, interface components, extension mechanisms, and common integration patterns. For information about extending Cling with plugins, see [Extension System](#5.1).

## 1. Building Cling as a Library

Cling can be built as a standalone shared or static library called `libcling` which can then be linked into your application. The library includes the core interpreter, metaprocessor, and utility components bundled together.

### 1.1 Build Configuration

To build `libcling` as a shared library:

```bash
cmake -DLIBCLING_BUILD_STATIC=OFF /path/to/cling/source
make libcling
```

To build as both static and shared libraries:

```bash
cmake -DLIBCLING_BUILD_STATIC=ON /path/to/cling/source
make libcling
```

The CMake system will produce a library named `libcling.so` on Linux, `libcling.dylib` on macOS, or `libcling.dll` on Windows.

Sources:
[tools/libcling/CMakeLists.txt:67-89]()

### 1.2 Required Dependencies

Cling depends on the following libraries which must be available when linking your application:

| Component | Description | Required by |
| --------- | ----------- | ----------- |
| LLVM Core | Core LLVM infrastructure | JIT compilation, optimization |
| Clang Frontend | C++ parsing infrastructure | Source code interpretation |
| libdl | Dynamic loading library | Library loading on Unix platforms |

Sources:
[tools/libcling/CMakeLists.txt:13-47]()
[lib/Interpreter/CMakeLists.txt:8-46]()

## 2. Integration Architecture

When integrating Cling, it's important to understand how the components fit together in the embedding application:

```mermaid
graph TD
    subgraph "Host Application"
        App["Application Code"]
        App --> |creates| Interp["cling::Interpreter"]
        App --> |optional| UI["cling::UserInterface"]
        App --> |optional| Callbacks["Custom InterpreterCallbacks"]
    end

    subgraph "Cling Library Components"
        Interp --> |uses| MetaProc["cling::MetaProcessor"]
        Interp --> |manages| DynLib["cling::DynamicLibraryManager"]
        Interp --> |uses| IncrParser["cling::IncrementalParser"]
        Interp --> |uses| IncrExec["cling::IncrementalExecutor"]
        IncrParser --> |uses| Transaction["cling::Transaction"]
        
        UI --> |operates on| MetaProc
        Callbacks --> |extends| Interp
    end

    subgraph "Clang/LLVM Infrastructure"
        Interp --> |creates| CI["clang::CompilerInstance"]
        IncrExec --> |runs| JIT["llvm::orc::JIT"]
    end

    style Interp fill:#ddd,stroke:#000
    style UI fill:#ddd,stroke:#000
    style Callbacks fill:#ddd,stroke:#000
    style MetaProc fill:#ddd,stroke:#000
```

Sources:
[lib/Interpreter/Interpreter.cpp]()
[lib/UserInterface/CMakeLists.txt:28-49]()

## 3. Basic Integration Steps

### 3.1 Including Headers

The primary headers needed for integration are:

```cpp
#include "cling/Interpreter/Interpreter.h"
#include "cling/Utils/Casting.h"

// If you need interactive features:
#include "cling/UserInterface/UserInterface.h"

// If you need callbacks:
#include "cling/Interpreter/InterpreterCallbacks.h"
```

### 3.2 Creating an Interpreter Instance

```cpp
// Create argc/argv with cling-specific options
int argc = 3;
const char* argv[] = {"my-app", "-std=c++17", "-I/path/to/includes"};

// Create interpreter instance
cling::Interpreter interpreter(argc, argv);

// Process C++ code
interpreter.process("#include <iostream>");
interpreter.process("std::cout << \"Hello from Cling!\" << std::endl;");
```

### 3.3 Working with Results

```cpp
// Execute code that returns a value
cling::Value result;
interpreter.process("40 + 2", &result);

// Access the result 
if (result.isValid()) {
    int value = cling::Value::castTo<int>(result);
    // Use value...
}
```

## 4. Extending Cling with Callbacks

One of the most powerful integration mechanisms is the `InterpreterCallbacks` system, which allows you to customize interpreter behavior.

```mermaid
classDiagram
    class InterpreterCallbacks {
        +Interpreter* m_Interpreter
        +bool m_IsRuntime
        +LookupObject(LookupResult&, Scope*) bool
        +TransactionCommitted(const Transaction&) void
        +LibraryLoaded(const void*, StringRef) void
        +SetIsRuntime(bool val) void
    }
    
    class CustomCallbacks {
        +HandleSpecialCase() bool
    }
    
    class MultiplexInterpreterCallbacks {
        +vector~unique_ptr~InterpreterCallbacks~~ m_Callbacks
        +addCallback(unique_ptr~InterpreterCallbacks~) void
    }
    
    InterpreterCallbacks <|-- CustomCallbacks
    InterpreterCallbacks <|-- MultiplexInterpreterCallbacks
    MultiplexInterpreterCallbacks o-- InterpreterCallbacks : contains
    
```

Sources:
[include/cling/Interpreter/InterpreterCallbacks.h:43-218]()
[lib/Interpreter/MultiplexInterpreterCallbacks.h:18-182]()

### 4.1 Creating Custom Callbacks

To implement custom interpreter behaviors, create a derived class of `InterpreterCallbacks`:

```cpp
class MyCallbacks : public cling::InterpreterCallbacks {
public:
    MyCallbacks(cling::Interpreter* interp) 
        : InterpreterCallbacks(interp, true, true) {}
        
    // Override callback methods
    bool LookupObject(clang::LookupResult& R, clang::Scope* S) override {
        // Custom symbol resolution logic
        return false; // Return true if handled
    }
    
    void TransactionCommitted(const cling::Transaction& T) override {
        // Do something after code is committed
    }
};
```

### 4.2 Registering Callbacks

Register your callbacks with the interpreter:

```cpp
// Create interpreter
cling::Interpreter interpreter(argc, argv);

// Create and register callbacks
std::unique_ptr<MyCallbacks> callbacks(new MyCallbacks(&interpreter));
interpreter.setCallbacks(std::move(callbacks));
```

### 4.3 Using Multiple Callbacks

For complex integration scenarios, use the `MultiplexInterpreterCallbacks` to combine multiple callback objects:

```cpp
// Create interpreter
cling::Interpreter interpreter(argc, argv);

// Create multiplexer
auto multiplexer = std::make_unique<cling::MultiplexInterpreterCallbacks>(&interpreter);

// Add specific callbacks
multiplexer->addCallback(std::make_unique<CallbacksTypeA>(&interpreter));
multiplexer->addCallback(std::make_unique<CallbacksTypeB>(&interpreter));

// Set multiplexer as the callbacks handler
interpreter.setCallbacks(std::move(multiplexer));
```

Sources:
[lib/Interpreter/MultiplexInterpreterCallbacks.h:23-27]()
[lib/Interpreter/InterpreterCallbacks.cpp:262-311]()

## 5. Thread Safety Considerations

When embedding Cling in a multi-threaded application, proper synchronization is essential. The `InterpreterCallbacks` interface provides methods for thread safety:

```cpp
class ThreadSafeCallbacks : public cling::InterpreterCallbacks {
private:
    std::mutex m_Mutex;
    
public:
    ThreadSafeCallbacks(cling::Interpreter* interp) 
        : InterpreterCallbacks(interp) {}
        
    void* EnteringUserCode() override {
        m_Mutex.unlock();
        return nullptr;
    }
    
    void ReturnedFromUserCode(void*) override {
        m_Mutex.lock();
    }
    
    void* LockCompilationDuringUserCodeExecution() override {
        m_Mutex.lock();
        return nullptr;
    }
    
    void UnlockCompilationDuringUserCodeExecution(void*) override {
        m_Mutex.unlock();
    }
};
```

Sources:
[include/cling/Interpreter/InterpreterCallbacks.h:166-212]()

## 6. Common Integration Patterns

### 6.1 Simple Embedding

For basic integration with minimal customization:

```mermaid
flowchart TD
    A["Initialize Application"] --> B["Create Interpreter"]
    B --> C["Process Startup Scripts"]
    C --> D["Execute User Code"]
    D --> E["Process Results"]
    E --> |"More code?"| D
    E --> |"Done"| F["Cleanup"]
```

### 6.2 Interactive Application

For integrating with a REPL-like interface:

```mermaid
flowchart TD
    A["Initialize Application"] --> B["Create Interpreter"]
    B --> C["Create UserInterface"]
    C --> D["Run Input Loop"]
    D --> E["Get User Input"]
    E --> F["Process Input"]
    F --> |"Valid Input"| G["Execute Code"]
    F --> |"Invalid Input"| E
    G --> |"Continue"| E
    G --> |"Exit Command"| H["Cleanup"]
```

### 6.3 Custom Symbol Resolution

For applications that need to expose internal objects to the interpreter:

```mermaid
flowchart TD
    A["Initialize Application"] --> B["Create Custom Callbacks"]
    B --> C["Create Interpreter"]
    C --> D["Register Callbacks"]
    D --> E["Execute Code with References to App Objects"]
    E --> F["Callback.LookupObject resolves symbols"]
    F --> G["Process continues with resolved symbols"]
```

Sources:
[lib/Interpreter/InterpreterCallbacks.cpp:409-511]()

## 7. Advanced Usage Examples

### 7.1 Exposing Application Objects

To expose application objects to be used in interpreted code:

```cpp
// In your application
MyClass* appObject = new MyClass();

// Register the pointer with the interpreter
interpreter.process("MyClass* obj;");
interpreter.getRuntime().setValueNoAlloc("obj", appObject);

// Now interpreted code can use 'obj'
interpreter.process("obj->someMethod();");
```

### 7.2 Custom Lookup Callbacks

To resolve symbols that would normally be undefined:

```cpp
class MyResolver : public cling::InterpreterCallbacks {
public:
    MyResolver(cling::Interpreter* interp) : InterpreterCallbacks(interp) {}
    
    bool LookupObject(clang::LookupResult& R, clang::Scope* S) override {
        // Get the identifier being looked up
        clang::DeclarationName Name = R.getLookupName();
        
        // Check if it's a symbol we want to handle
        if (Name.isIdentifier()) {
            std::string NameStr = Name.getAsIdentifierInfo()->getName().str();
            
            if (NameStr == "AppObject") {
                // Find the proper declaration for AppObject
                // Add it to the lookup result
                // Return true to indicate we handled it
                return true;
            }
        }
        
        // Not handled by us
        return false;
    }
};
```

Sources:
[lib/Interpreter/InterpreterCallbacks.cpp:334-347]()

## 8. Common Issues and Troubleshooting

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Symbol resolution failures | Missing include paths | Add include directories via interpreter arguments |
| Linker errors | Missing library dependencies | Ensure all required libraries are linked |
| Memory leaks | Improper cleanup of interpreter-created objects | Use RAII patterns or manual cleanup |
| Thread deadlocks | Improper synchronization | Implement proper thread-safety callbacks |

Sources:
[lib/Interpreter/CMakeLists.txt:116-242]()

---

By following this integration guide, you should be able to successfully embed the Cling C++ interpreter into your application, customize its behavior through callbacks, and safely interact with interpreted code. For more information about specific API details, refer to the header files in the Cling source code.
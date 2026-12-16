<!-- source: DeepWiki mcp.deepwiki.com · repo halide/Halide · page 8 Execution Models · fetched 2026-11-17 -->

# Execution Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Generator.cpp](src/Generator.cpp)
- [src/Generator.h](src/Generator.h)
- [src/JITModule.cpp](src/JITModule.cpp)
- [src/JITModule.h](src/JITModule.h)
- [src/LLVM_Headers.h](src/LLVM_Headers.h)
- [src/LLVM_Output.cpp](src/LLVM_Output.cpp)
- [src/LLVM_Output.h](src/LLVM_Output.h)
- [src/Module.cpp](src/Module.cpp)
- [src/Module.h](src/Module.h)
- [test/generator/metadata_tester_aottest.cpp](test/generator/metadata_tester_aottest.cpp)
- [test/generator/metadata_tester_generator.cpp](test/generator/metadata_tester_generator.cpp)
- [test/generator/stubtest_aottest.cpp](test/generator/stubtest_aottest.cpp)
- [test/generator/stubtest_generator.cpp](test/generator/stubtest_generator.cpp)
- [test/generator/stubtest_jittest.cpp](test/generator/stubtest_jittest.cpp)
- [test/generator/stubuser_aottest.cpp](test/generator/stubuser_aottest.cpp)
- [test/generator/stubuser_generator.cpp](test/generator/stubuser_generator.cpp)

</details>



## Purpose and Scope

This page describes Halide's two primary execution models: **Just-In-Time (JIT)** compilation and **Ahead-Of-Time (AOT)** compilation. JIT compilation compiles and executes Halide code within the same process, while AOT compilation produces standalone artifacts (object files, static libraries, headers) for integration into external build systems.

For details on the JIT infrastructure itself, see [JIT Compilation System](#8.1). For details on AOT output generation and packaging, see [AOT Compilation and Packaging](#8.2). For information on how Generators work with both models, see [Generator Framework](#3.3).

---

## Execution Model Comparison

Halide provides two distinct paths from pipeline definition to execution, each optimized for different use cases.

### JIT Compilation Model

In JIT mode, Halide code is compiled to machine code at runtime and executed immediately within the same process. The compilation happens through LLVM's ORC JIT infrastructure, which dynamically links the generated code with the Halide runtime and any dependencies.

**Key characteristics:**
- Compilation happens at runtime via `realize()` or callable interfaces
- No separate build step required
- Immediate execution in the same process
- Runtime overhead from compilation (first call only)
- Uses `llvm::orc::LLJIT` for dynamic compilation [src/JITModule.cpp:189]
- Enables runtime parameter tuning and experimentation

### AOT Compilation Model

In AOT mode, Halide generates standalone compilation artifacts that can be linked into other applications. The compilation happens as part of the build process, producing C-compatible interfaces.

**Key characteristics:**
- Compilation happens at build time
- Produces object files, static libraries, and C headers
- Zero runtime compilation overhead
- Suitable for deployment and production use
- Integrates with standard build systems (Make, CMake, Bazel)
- Outputs controlled via `OutputFileType` enum [src/Module.h:26-48]

---

## Compilation Flow Comparison

The following diagram illustrates how the same Generator can be used in both JIT and AOT workflows:

```mermaid
graph TD
    GEN["Generator::generate()"]
    
    subgraph "JIT Path"
        JIT_API["JIT API Entry Points"]
        REALIZE["buffer.realize()"]
        CALLABLE["create_callable_from_generator()"]
        STUB_JIT["GeneratorStub::generate()"]
        
        JIT_API --> REALIZE
        JIT_API --> CALLABLE
        JIT_API --> STUB_JIT
        
        REALIZE --> JIT_COMPILE["Pipeline::compile_jit()"]
        CALLABLE --> JIT_COMPILE
        STUB_JIT --> JIT_COMPILE
        
        JIT_COMPILE --> JITMOD["JITModule::compile_module()"]
        JITMOD --> LLJIT["llvm::orc::LLJIT"]
        LLJIT --> CTORS["Run Constructors"]
        CTORS --> EXEC_JIT["Execute: main_function()"]
    end
    
    subgraph "AOT Path"
        AOT_API["AOT API Entry Points"]
        GEN_MAIN["generate_filter_main()"]
        ADD_LIB["add_halide_library (CMake)"]
        PIPE_COMPILE["Pipeline::compile_to_*()"]
        
        AOT_API --> GEN_MAIN
        AOT_API --> ADD_LIB
        AOT_API --> PIPE_COMPILE
        
        GEN_MAIN --> MOD_COMPILE["Module::compile()"]
        ADD_LIB --> MOD_COMPILE
        PIPE_COMPILE --> MOD_COMPILE
        
        MOD_COMPILE --> LLVM_MOD["compile_module_to_llvm_module()"]
        LLVM_MOD --> OUTPUTS["Output Generation"]
        
        OUTPUTS --> OBJ["Object Files (.o/.obj)"]
        OUTPUTS --> LIB["Static Library (.a/.lib)"]
        OUTPUTS --> HDR["C Header (.h)"]
        OUTPUTS --> SRC["C++ Source (.cpp)"]
        
        OBJ --> LINK["Link with Application"]
        LIB --> LINK
        HDR --> INCLUDE["#include in App Code"]
        SRC --> COMPILE_SEP["Compile Separately"]
        
        INCLUDE --> APP_CODE["Application Code"]
        COMPILE_SEP --> LINK
        LINK --> APP_EXE["Application Executable"]
        APP_EXE --> EXEC_AOT["Execute"]
    end
    
    GEN --> JIT_API
    GEN --> AOT_API
```

**Sources:** [src/Generator.h:1-260](), [src/JITModule.cpp:285-296](), [src/Module.cpp:562-583](), [src/Generator.cpp:649-857]()

---

## Generator Framework Integration

The `Generator` class provides a unified interface for defining pipelines that can be compiled via either JIT or AOT:

### Generator Structure

```mermaid
graph TB
    subgraph "Generator Definition"
        GCLASS["class MyGenerator : public Generator&lt;MyGenerator&gt;"]
        INPUTS["Input&lt;T&gt; declarations"]
        OUTPUTS["Output&lt;T&gt; declarations"]
        PARAMS["GeneratorParam&lt;T&gt; declarations"]
        GEN_METHOD["void generate()"]
        SCHED_METHOD["void schedule()"]
        
        GCLASS --> INPUTS
        GCLASS --> OUTPUTS
        GCLASS --> PARAMS
        GCLASS --> GEN_METHOD
        GCLASS --> SCHED_METHOD
    end
    
    subgraph "JIT Usage"
        STUB_H["MyGenerator.stub.h"]
        STUB_GEN["Stub::generate(context, inputs, params)"]
        STUB_OUT["Outputs struct with Funcs"]
        STUB_REALIZE["outputs.realize()"]
        
        STUB_H --> STUB_GEN
        STUB_GEN --> STUB_OUT
        STUB_OUT --> STUB_REALIZE
    end
    
    subgraph "AOT Usage"
        REG["HALIDE_REGISTER_GENERATOR"]
        GENGEN["gengen command-line tool"]
        CMAKE["add_halide_library()"]
        FILES["Generated artifacts"]
        
        REG --> GENGEN
        REG --> CMAKE
        GENGEN --> FILES
        CMAKE --> FILES
    end
    
    GCLASS -.generates.-> STUB_H
    GCLASS -.registers.-> REG
```

**Sources:** [src/Generator.h:5-259](), [src/Generator.cpp:126-288]()

### JIT Generator Usage Example

From the test code, JIT usage through stubs looks like:

```cpp
// Generated stub provides type-safe interface
StubTest::GeneratorParams gp;
auto gen = StubTest::generate(
    context,
    {
        buffer_input,      // typed_buffer_input
        buffer_input,      // untyped_buffer_input
        {buffer_input, buffer_input},
        Func(simple_input),
        {Func(array_input[0]), Func(array_input[1])},
        1.25f,            // float_arg
        int_args_expr     // int_arg array
    },
    gp);

// Execute via realize()
Realization output = gen.simple_output.realize({kSize, kSize, 3});
```

**Sources:** [test/generator/stubtest_jittest.cpp:48-116]()

### AOT Generator Usage Example

AOT compilation produces C-compatible interfaces:

```cpp
// Generated header provides C interface
#include "stubtest.h"

// Call compiled function directly
stubtest(
    buffer_input,
    buffer_input,
    array_buffer_input0, array_buffer_input1,
    simple_input,
    array_input0, array_input1,
    1.25f,
    33, 66,
    simple_output,
    tuple_output0, tuple_output1,
    // ... outputs ...
);
```

**Sources:** [test/generator/stubtest_aottest.cpp:47-103]()

---

## Output File Types

AOT compilation can produce multiple output types, controlled by the `OutputFileType` enum:

| Output Type | Extension | Multi-target | Purpose |
|------------|-----------|--------------|---------|
| `object` | `.o` / `.obj` | Yes | Linkable object file |
| `static_library` | `.a` / `.lib` | No | Archive of object files |
| `c_header` | `.h` | No | C function declarations |
| `c_source` | `.halide_generated.cpp` | No | Standalone C++ source |
| `assembly` | `.s` | Yes | Human-readable assembly |
| `bitcode` | `.bc` | Yes | LLVM IR bitcode |
| `llvm_assembly` | `.ll` | Yes | LLVM IR assembly |
| `cpp_stub` | `.stub.h` | No | C++ Generator stub |
| `registration` | `.registration.cpp` | No | Auto-registration code |
| `schedule` | `.schedule.h` | No | Auto-schedule results |
| `stmt` | `.stmt` | Yes | Halide IR dump |
| `python_extension` | `.py.cpp` | No | Python binding code |
| `pytorch_wrapper` | `.pytorch.h` | No | PyTorch integration |

**Sources:** [src/Module.h:26-48](), [src/Module.cpp:30-58]()

### Multi-target Outputs

Outputs marked as "multi-target" generate separate files for each sub-target when using `compile_multitarget()`. Non-multi outputs are shared across all targets.

```mermaid
graph LR
    subgraph "Input"
        PIPELINE["Pipeline"]
        TARGETS["Targets: x86-64, arm-64, wasm"]
    end
    
    subgraph "Multi-target Outputs"
        OBJ_X86["filter-x86-64.o"]
        OBJ_ARM["filter-arm-64.o"]
        OBJ_WASM["filter-wasm.o"]
    end
    
    subgraph "Single Outputs"
        HEADER["filter.h"]
        LIB["filter.a (contains all .o files)"]
    end
    
    PIPELINE --> OBJ_X86
    PIPELINE --> OBJ_ARM
    PIPELINE --> OBJ_WASM
    PIPELINE --> HEADER
    
    OBJ_X86 --> LIB
    OBJ_ARM --> LIB
    OBJ_WASM --> LIB
    
    TARGETS -.specifies.-> OBJ_X86
    TARGETS -.specifies.-> OBJ_ARM
    TARGETS -.specifies.-> OBJ_WASM
```

**Sources:** [src/Module.h:61-78](), [src/Module.h:245-250]()

---

## Compilation Pipeline Internals

Both JIT and AOT share the same lowering pipeline but diverge at code generation:

```mermaid
graph TD
    FUNC["Func Definition"]
    SCHEDULE["Apply Schedule"]
    LOWER["lower() - IR Lowering Pipeline"]
    MODULE["Module with LoweredFunc"]
    
    FUNC --> SCHEDULE
    SCHEDULE --> LOWER
    LOWER --> MODULE
    
    MODULE --> BRANCH{Execution Model}
    
    subgraph "JIT Branch"
        JIT_LLVM["compile_module_to_llvm_module()"]
        JIT_CTX["Create JITModule with context"]
        JIT_ADDMOD["LLJIT::addIRModule()"]
        JIT_SYM["Symbol Resolution"]
        JIT_LINK["Link Dependencies"]
        
        BRANCH -->|JIT| JIT_LLVM
        JIT_LLVM --> JIT_CTX
        JIT_CTX --> JIT_ADDMOD
        JIT_ADDMOD --> JIT_SYM
        JIT_SYM --> JIT_LINK
    end
    
    subgraph "AOT Branch"
        AOT_LLVM["compile_module_to_llvm_module()"]
        AOT_RESOLVE["resolve_submodules()"]
        AOT_EMIT["emit_file()"]
        AOT_OBJ["Object Code"]
        AOT_ARCHIVE["create_static_library()"]
        
        BRANCH -->|AOT| AOT_LLVM
        AOT_LLVM --> AOT_RESOLVE
        AOT_RESOLVE --> AOT_EMIT
        AOT_EMIT --> AOT_OBJ
        AOT_OBJ --> AOT_ARCHIVE
    end
```

**Sources:** [src/JITModule.cpp:298-453](), [src/Module.cpp:562-650](), [src/LLVM_Output.cpp:441-459]()

### Key Compilation Functions

| Function | File | Purpose |
|----------|------|---------|
| `JITModule::compile_module()` | [src/JITModule.cpp:298-453]() | Compile LLVM module for JIT execution |
| `Module::compile()` | [src/Module.cpp:562-650]() | Compile module to AOT outputs |
| `compile_module_to_llvm_module()` | [src/LLVM_Output.cpp:441-443]() | Generate LLVM IR from Halide Module |
| `compile_llvm_module_to_object()` | [src/LLVM_Output.cpp:445-447]() | Generate object file from LLVM IR |
| `create_static_library()` | [src/LLVM_Output.h:54-55]() | Package objects into `.a`/`.lib` archive |

---

## Runtime Linking and Dependencies

### JIT Runtime Linking

JIT modules maintain a dependency chain and resolve symbols dynamically:

```mermaid
graph TB
    subgraph "JIT Module Dependencies"
        USERMOD["User JITModule"]
        DEP1["Dependency Module 1"]
        DEP2["Dependency Module 2"]
        SHARED["JITSharedRuntime"]
        
        USERMOD -->|"add_dependency()"| DEP1
        USERMOD -->|"add_dependency()"| DEP2
        DEP1 -->|"auto-added"| SHARED
        DEP2 -->|"auto-added"| SHARED
    end
    
    subgraph "Symbol Resolution"
        SYMLOOKUP["HalideJITMemoryManager::getSymbolAddress()"]
        EXPORTS1["dep1.exports()"]
        EXPORTS2["dep2.exports()"]
        DLSYM["SectionMemoryManager::getSymbolAddress()"]
        
        SYMLOOKUP --> EXPORTS1
        SYMLOOKUP --> EXPORTS2
        SYMLOOKUP --> DLSYM
    end
    
    USERMOD -.resolve.-> SYMLOOKUP
```

**Sources:** [src/JITModule.cpp:230-271](), [src/JITModule.cpp:403-420](), [src/JITModule.cpp:538-542]()

### AOT Runtime Linking

AOT-compiled code links against the Halide runtime library at application link time:

```mermaid
graph LR
    subgraph "AOT Artifacts"
        FILTER_H["filter.h"]
        FILTER_A["filter.a"]
        RUNTIME_A["libHalideRuntime.a"]
    end
    
    subgraph "User Application"
        APP_CPP["app.cpp"]
        APP_O["app.o"]
    end
    
    FILTER_H -.#include.-> APP_CPP
    APP_CPP --> COMPILE["Compile"]
    COMPILE --> APP_O
    
    APP_O --> LINKER["Linker"]
    FILTER_A --> LINKER
    RUNTIME_A --> LINKER
    
    LINKER --> EXE["Executable"]
```

**Sources:** [src/Module.cpp:626-649](), [src/Module.h:229-232]()

---

## Use Cases and Trade-offs

### When to Use JIT

**Advantages:**
- Rapid prototyping and development
- Runtime parameter tuning
- Interactive applications (e.g., image processing tools)
- Auto-tuning and auto-scheduling experiments
- Python bindings and dynamic languages

**Disadvantages:**
- First-call compilation overhead
- Larger memory footprint (includes LLVM)
- Not suitable for embedded/constrained environments
- Platform must support JIT compilation

**Typical usage pattern:**

```cpp
// Development/prototyping
Func my_pipeline = create_pipeline(params);
Buffer<float> output = my_pipeline.realize({1024, 1024});
```

**Sources:** [src/JITModule.cpp:285-296](), [test/generator/stubtest_jittest.cpp:48-145]()

### When to Use AOT

**Advantages:**
- Zero runtime compilation overhead
- Smaller deployment size (no LLVM required)
- Predictable performance characteristics
- Cross-compilation support
- Integration with standard build systems
- Suitable for production deployment

**Disadvantages:**
- Requires separate build step
- Less flexible at runtime
- Harder to experiment with scheduling

**Typical usage pattern:**

```bash
# Build time
./generator -g my_filter -o build/ target=host

# Runtime (C++)
#include "my_filter.h"
my_filter(input.data(), output.data());
```

**Sources:** [src/Module.cpp:562-650](), [src/Generator.cpp:649-857](), [test/generator/stubtest_aottest.cpp:47-103]()

---

## Command-Line AOT Compilation

The `generate_filter_main()` function provides a command-line interface for AOT compilation:

```bash
# Basic usage
./my_generator -g generator_name -f function_name -o output_dir \
  -e object,static_library,c_header target=host-avx2

# Multiple targets
./my_generator -g my_filter -o build/ \
  target=host-avx2,host-arm-64

# With generator params
./my_generator -g my_filter -o build/ \
  target=host tile_size=8 vectorize=true
```

**Command-line flags:**

| Flag | Description |
|------|-------------|
| `-g` | Generator name (from `HALIDE_REGISTER_GENERATOR`) |
| `-f` | Output function name |
| `-o` | Output directory |
| `-e` | Comma-separated list of output types |
| `-n` | Base name for output files |
| `-r` | Generate standalone runtime |

**Sources:** [src/Generator.cpp:649-857]()

---

## Summary

Halide's dual execution model provides flexibility for different use cases:

- **JIT compilation** (`JITModule`, `realize()`) for interactive development and experimentation
- **AOT compilation** (`Module::compile()`, `generate_filter_main()`) for production deployment

Both models share the same Generator framework and lowering pipeline, diverging only at the final code generation and linking stages. The choice between JIT and AOT depends on deployment requirements, performance needs, and development workflow preferences.

---


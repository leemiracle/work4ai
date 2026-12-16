<!-- source: DeepWiki mcp.deepwiki.com · repo halide/Halide · page 3 Frontend API · fetched 2026-11-17 -->

# Frontend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AllocationBoundsInference.cpp](src/AllocationBoundsInference.cpp)
- [src/Bounds.cpp](src/Bounds.cpp)
- [src/Bounds.h](src/Bounds.h)
- [src/BoundsInference.cpp](src/BoundsInference.cpp)
- [src/Func.cpp](src/Func.cpp)
- [src/Func.h](src/Func.h)
- [src/Function.cpp](src/Function.cpp)
- [src/Function.h](src/Function.h)
- [src/Generator.cpp](src/Generator.cpp)
- [src/Generator.h](src/Generator.h)
- [src/Module.cpp](src/Module.cpp)
- [src/Module.h](src/Module.h)
- [src/Pipeline.cpp](src/Pipeline.cpp)
- [src/Pipeline.h](src/Pipeline.h)
- [src/Schedule.cpp](src/Schedule.cpp)
- [src/Schedule.h](src/Schedule.h)
- [src/ScheduleFunctions.cpp](src/ScheduleFunctions.cpp)
- [src/StorageFlattening.cpp](src/StorageFlattening.cpp)
- [src/WrapCalls.cpp](src/WrapCalls.cpp)
- [src/WrapCalls.h](src/WrapCalls.h)
- [test/correctness/bounds_query_respects_specialize_fail.cpp](test/correctness/bounds_query_respects_specialize_fail.cpp)
- [test/generator/metadata_tester_aottest.cpp](test/generator/metadata_tester_aottest.cpp)
- [test/generator/metadata_tester_generator.cpp](test/generator/metadata_tester_generator.cpp)
- [test/generator/stubtest_aottest.cpp](test/generator/stubtest_aottest.cpp)
- [test/generator/stubtest_generator.cpp](test/generator/stubtest_generator.cpp)
- [test/generator/stubtest_jittest.cpp](test/generator/stubtest_jittest.cpp)
- [test/generator/stubuser_aottest.cpp](test/generator/stubuser_aottest.cpp)
- [test/generator/stubuser_generator.cpp](test/generator/stubuser_generator.cpp)

</details>



The Frontend API is the primary user-facing programming interface for Halide. It provides abstractions that allow users to define computations (algorithms) separately from how they execute (schedules). This document covers the core components and usage patterns of Halide's Frontend API. For information about the internal IR representation, see [IR and Optimization](#4), and for details about code generation, see [Code Generation](#5).

## Core Components of the Frontend API

The Frontend API consists of several key classes that work together to define, schedule, and execute Halide programs:

```mermaid
classDiagram
    class Func {
        +Function func
        +operator()
        +define()
        +realize()
        +compute_root()
        +store_root()
        +parallel()
        +vectorize()
        +unroll()
    }
    
    class Function {
        -contents: FunctionContents
        +name()
        +args()
        +values()
        +update_args()
        +update_values()
        +has_update_definition()
    }
    
    class Schedule {
        -contents: ScheduleContents
        +storage_dims()
        +compute_dims()
        +splits()
        +storage_level()
        +compute_level()
    }
    
    class Stage {
        -function: Function
        -stage_index: int
        +split()
        +fuse()
        +reorder()
        +vectorize()
        +unroll()
        +parallel()
    }
    
    class Pipeline {
        -outputs: vector~Function~
        +realize()
        +compile_to_module()
        +compile_to_file()
        +jit_compile()
    }
    
    class Generator {
        +inputs: vector~GeneratorInput~
        +outputs: vector~GeneratorOutput~
        +generate()
        +schedule()
    }
    
    Func "1" *-- "1" Function
    Function "1" *-- "1" Schedule
    Function "1" *-- "1..*" Stage
    Func --> Pipeline: used in
    Pipeline --> Buffer: produces
    Generator --> Pipeline: creates
    Generator --> Func: creates
```

Sources: [src/Func.h:699-766](src/Func.h:699-766), [src/Func.h:70-482](src/Func.h:70-482), [src/Function.h:39-94](src/Function.h:39-94), [src/Schedule.h:152-361](src/Schedule.h:152-361), [src/Pipeline.h:105-148](src/Pipeline.h:105-148), [src/Generator.h:105-148](src/Generator.h:105-148)

### Func and Function

`Func` is the primary user-facing class representing a Halide function. It wraps an internal `Function` object which holds the actual definition and implementation details.

Key capabilities of `Func`:
- Defining computations via the `operator()` overload
- Realizing (computing) results into output buffers
- Applying scheduling directives to control execution

```mermaid
flowchart TD
    A["User creates Func"] --> B["Define computation using operator()"]
    B --> C["Apply scheduling directives\n(compute_root, vectorize, etc.)"]
    C --> D{"Compile and run"}
    D --> E["realize(): Run immediately\nvia JIT compilation"]
    D --> F["compile_to_*(): Generate code\nfor ahead-of-time compilation"]
```

Sources: [src/Func.h:699-766](src/Func.h:699-766), [src/Func.cpp:65-89](src/Func.cpp:65-89), [src/Func.cpp:108-233](src/Func.cpp:108-233)

#### Definition and Updates

A `Func` can be defined in several ways:
- Pure definition: `f(x, y) = x + y`
- Update definition: `f(r.x, r.y) += 1` (using reduction domains)
- Multiple outputs (tuple): `f(x, y) = Tuple(x, y, x+y)`

The initial definition of a function must be pure (no self-references, no reduction variables). Update definitions can use reduction variables and reference the function itself.

Sources: [src/Func.cpp:108-156](src/Func.cpp:108-156), [src/Func.h:519-575](src/Func.h:519-575)

### FuncRef and Call Syntax

`FuncRef` represents a reference to a specific point in a `Func` and serves as both:
- A call to the function (when used as an expression)
- A way to define or update the function (when used on the left of an assignment)

```cpp
// Define the function
f(x, y) = x + y;  // Returns FuncRef, used for definition

// Call the function in another definition
g(x, y) = f(x, y) * 2;  // FuncRef converted to Expr
```

Sources: [src/Func.h:489-594](src/Func.h:489-594), [src/Func.cpp:249-320](src/Func.cpp:249-320)

### Scheduling and Stage

Every `Func` has an associated `Schedule` that controls how it's computed. The schedule is manipulated through methods on the `Func` or `Stage` class.

A `Stage` represents either the initial definition of a function or one of its updates. Each stage has its own schedule that can be individually controlled.

Key scheduling operations:
- Controlling loop order: `reorder`, `split`, `fuse`, `tile`
- Parallel execution: `parallel`, `vectorize`, `unroll`
- Storage and compute placement: `compute_at`, `store_at`, `compute_root`, `compute_inline`

```mermaid
flowchart TD
    subgraph Scheduling Transformations
        A["Original loops:\nfor y:\n  for x:"] --> B["split(x, xo, xi, 8):\nfor y:\n  for xo:\n    for xi:"]
        B --> C["reorder(y, xo, xi):\nfor y:\n  for xo:\n    for xi:"]
        C --> D["vectorize(xi):\nfor y:\n  for xo:\n    vectorized xi:"]
        D --> E["parallel(y):\nparallel for y:\n  for xo:\n    vectorized xi:"]
    end
```

Sources: [src/Func.h:343-476](src/Func.h:343-476), [src/Schedule.h:32-150](src/Schedule.h:32-150), [src/Schedule.cpp:56-113](src/Schedule.cpp:56-113)

### Pipeline

A `Pipeline` represents a group of functions that form a complete imaging pipeline. It's created from one or more output `Func`s and provides methods for:
- Realizing (computing) the results
- Compiling to various targets (object files, libraries, etc.)
- JIT compilation and execution

```mermaid
flowchart TD
    A["Create Pipeline\nfrom output Func(s)"] --> B{"Compilation Mode"}
    B --> C["JIT Compilation\npipeline.realize()"]
    B --> D["AOT Compilation\npipeline.compile_to_*()"]
    C --> E["Result in memory"]
    D --> F["Static library\nObject file\nASM code\nC/C++ code"]
```

Sources: [src/Pipeline.h:105-148](src/Pipeline.h:105-148), [src/Pipeline.cpp:194-207](src/Pipeline.cpp:194-207), [src/Pipeline.cpp:290-344](src/Pipeline.cpp:290-344)

### Generator

The `Generator` system provides a structured way to create reusable Halide components. It offers:
- Clear separation of algorithm definition (`generate()`) from scheduling (`schedule()`)
- Typed inputs and outputs
- Support for compile-time parameters
- Simplified AOT compilation

```mermaid
classDiagram
    class Generator {
        +GeneratorParam<T> params
        +Input<Func> input_funcs
        +Input<Buffer<T>> input_buffers
        +Input<T> input_scalars
        +Output<Func> output_funcs
        +generate()
        +schedule()
    }

    class Example_Generator {
        +GeneratorParam<int> tile_size
        +Input<Buffer<uint8_t>> input
        +Output<Func> output
        +generate()
        +schedule()
    }

    Generator <|-- Example_Generator
```

A typical Generator defines:
1. Input/output parameters and buffers
2. A `generate()` method that defines the algorithm
3. A `schedule()` method that optimizes the computation

Sources: [src/Generator.h:4-258](src/Generator.h:4-258), [src/Generator.cpp:19-31](src/Generator.cpp:19-31), [test/generator/stubtest_generator.cpp:21-89](test/generator/stubtest_generator.cpp:21-89)

## Frontend API Workflow

The typical workflow when using Halide's Frontend API follows these steps:

```mermaid
flowchart TD
    A["1. Define Variables\nVar x, y;"] --> B["2. Define Algorithm\nFunc f;\nf(x, y) = expression;"]
    B --> C["3. Apply Schedule\nf.vectorize(x, 8).parallel(y);"]
    C --> D{"4. Compile and Run"}
    D --> E["JIT: f.realize(width, height);"]
    D --> F["AOT: f.compile_to_static_library(...);"]
```

Sources: [src/Func.h:699-766](src/Func.h:699-766), [src/Pipeline.h:290-395](src/Pipeline.h:290-395)

### 1. Algorithm Definition

Start by defining the variables and functions that represent your computation:

```cpp
// Pure definition
Var x, y;
Func f;
f(x, y) = x + y;

// Update definition (reduction)
RDom r(0, 100, 0, 100);
f(r.x, r.y) += 1;

// Multi-output function
Func g;
g(x, y) = Tuple(x, y, x*y);
```

Sources: [src/Func.h:519-575](src/Func.h:519-575), [src/Func.cpp:108-156](src/Func.cpp:108-156)

### 2. Scheduling

After defining your algorithm, specify how it should be executed:

```cpp
// Execution strategy
f.vectorize(x, 8)      // Vectorize the x dimension with vector width 8
 .parallel(y)          // Parallelize across the y dimension
 .compute_root();      // Compute the entire function before its consumers

// For multi-stage functions, schedule each stage
f.update().unroll(r.x, 2);
```

Sources: [src/Func.h:343-476](src/Func.h:343-476), [src/ScheduleFunctions.cpp:172-455](src/ScheduleFunctions.cpp:172-455)

### 3. Compilation and Execution

Finally, compile and run your Halide program:

```cpp
// JIT compilation and immediate execution
Buffer<int> result = f.realize({width, height});

// Ahead-of-time (AOT) compilation
f.compile_to_static_library("my_function", {input}, "my_func");
```

Sources: [src/Pipeline.cpp:290-344](src/Pipeline.cpp:290-344), [src/Module.cpp:1-58](src/Module.cpp:1-58)

## Advanced Features

### Generator System

For more complex applications, the Generator system provides a structured way to create reusable Halide components:

```cpp
class MyGenerator : public Generator<MyGenerator> {
public:
    // Parameters that affect code generation
    GeneratorParam<int> tile_size{"tile_size", 32};
    
    // Input and output definitions
    Input<Buffer<uint8_t>> input{"input", 3};
    Output<Func> output{"output", 3};
    
    void generate() {
        // Define the algorithm
        Var x, y, c;
        output(x, y, c) = input(x, y, c) * 2;
    }
    
    void schedule() {
        // Optimize the computation
        output.vectorize(x, 8).parallel(y);
    }
};
```

Generators support:
- JIT and AOT compilation
- Multiple inputs and outputs
- Typed parameters with ranges
- Creating C++ stub files for easy integration

Sources: [src/Generator.h:10-258](src/Generator.h:10-258), [test/generator/stubtest_generator.cpp:21-89](test/generator/stubtest_generator.cpp:21-89), [test/generator/stubuser_generator.cpp:23-67](test/generator/stubuser_generator.cpp:23-67)

### Function Composition and Reuse

Halide encourages function composition and reuse:

```cpp
// Define reusable components
Func gradient(Var x, Var y) {
    Func g;
    g(x, y) = x + y;
    return g;
}

// Use in larger algorithm
Func composite() {
    Var x, y;
    Func input = gradient(x, y);
    Func output;
    output(x, y) = input(x, y) * 2;
    return output;
}
```

Sources: [test/generator/stubuser_generator.cpp:38-67](test/generator/stubuser_generator.cpp:38-67), [test/generator/stubtest_jittest.cpp:26-97](test/generator/stubtest_jittest.cpp:26-97)

## Frontend API Best Practices

1. **Separate algorithm from schedule**: Define your algorithm clearly first, then focus on optimization.

2. **Composition over complexity**: Build complex pipelines by composing simple functions.

3. **Use Generators for reusable components**: The Generator system makes it easier to create and maintain reusable Halide components.

4. **Test with JIT, deploy with AOT**: Use JIT compilation for rapid development and testing, but AOT compilation for deployment.

5. **Profile-guided optimization**: Use Halide's tracing and profiling capabilities to identify and optimize bottlenecks.

Sources: [src/Func.h:4-7](src/Func.h:4-7), [src/Generator.h:4-58](src/Generator.h:4-58), [src/Pipeline.h:4-9](src/Pipeline.h:4-9)

---


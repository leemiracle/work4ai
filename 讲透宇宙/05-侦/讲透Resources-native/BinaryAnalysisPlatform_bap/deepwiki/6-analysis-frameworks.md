<!-- source: DeepWiki mcp.deepwiki.com · repo BinaryAnalysisPlatform/bap · page 6 Analysis Frameworks · fetched 2026-11-16 -->

# Analysis Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/bap_primus/bap_primus.mli](lib/bap_primus/bap_primus.mli)
- [lib/bap_primus/bap_primus_generator.ml](lib/bap_primus/bap_primus_generator.ml)
- [lib/bap_primus/bap_primus_interpreter.ml](lib/bap_primus/bap_primus_interpreter.ml)
- [lib/bap_primus/bap_primus_interpreter.mli](lib/bap_primus/bap_primus_interpreter.mli)
- [lib/bap_primus/bap_primus_lisp.ml](lib/bap_primus/bap_primus_lisp.ml)
- [lib/bap_primus/bap_primus_lisp.mli](lib/bap_primus/bap_primus_lisp.mli)
- [lib/bap_primus/bap_primus_lisp_context.ml](lib/bap_primus/bap_primus_lisp_context.ml)
- [lib/bap_primus/bap_primus_lisp_parse.ml](lib/bap_primus/bap_primus_lisp_parse.ml)
- [lib/bap_primus/bap_primus_lisp_program.ml](lib/bap_primus/bap_primus_lisp_program.ml)
- [lib/bap_primus/bap_primus_lisp_program.mli](lib/bap_primus/bap_primus_lisp_program.mli)
- [lib/bap_primus/bap_primus_lisp_semantics.ml](lib/bap_primus/bap_primus_lisp_semantics.ml)
- [lib/bap_primus/bap_primus_lisp_semantics.mli](lib/bap_primus/bap_primus_lisp_semantics.mli)
- [lib/bap_primus/bap_primus_memory.ml](lib/bap_primus/bap_primus_memory.ml)
- [lib/bap_primus/bap_primus_memory.mli](lib/bap_primus/bap_primus_memory.mli)
- [lib/bap_primus/bap_primus_random.ml](lib/bap_primus/bap_primus_random.ml)
- [plugins/primus_lisp/primus_lisp_main.ml](plugins/primus_lisp/primus_lisp_main.ml)
- [plugins/primus_lisp/primus_lisp_primitives.ml](plugins/primus_lisp/primus_lisp_primitives.ml)
- [plugins/primus_loader/primus_loader_basic.ml](plugins/primus_loader/primus_loader_basic.ml)
- [plugins/primus_symbolic_executor/primus_symbolic_executor_main.ml](plugins/primus_symbolic_executor/primus_symbolic_executor_main.ml)

</details>



This document covers BAP's analysis frameworks - the modular systems that enable program analysis, microexecution, and symbolic analysis. These frameworks provide the foundation for implementing concrete and symbolic execution, static analysis, dynamic analysis, and custom program transformations.

For information about the binary processing pipeline that feeds these frameworks, see [Binary Processing Pipeline](#4). For details about specific plugin implementations that use these frameworks, see [Core Plugins](#8.2).

## Overview

BAP provides several interconnected analysis frameworks that work together to enable sophisticated program analysis:

### Framework Architecture

```mermaid
graph TB
    subgraph "Core Analysis Frameworks"
        PRIMUS["Primus Microexecution<br/>(bap_primus.mli)"]
        LISP["Primus Lisp<br/>(bap_primus_lisp.ml)"]
        SYMBOLIC["Symbolic Executor<br/>(primus_symbolic_executor)"]
        SEMANTICS["Semantic Framework<br/>(bap_primus_lisp_semantics.ml)"]
    end
    
    subgraph "Supporting Frameworks"
        MEMORY["Memory Framework<br/>(bap_primus_memory.ml)"]
        GENERATOR["Value Generator<br/>(bap_primus_generator.ml)"]
        INTERPRETER["IR Interpreter<br/>(bap_primus_interpreter.ml)"]
        LOADER["Program Loader<br/>(primus_loader_basic.ml)"]
    end
    
    subgraph "Analysis Components"
        OBSERVATIONS["Observation System"]
        COMPONENTS["Machine Components"]
        SYSTEMS["Analysis Systems"]
        PRIMITIVES["Lisp Primitives<br/>(primus_lisp_primitives.ml)"]
    end
    
    PRIMUS --> MEMORY
    PRIMUS --> INTERPRETER
    PRIMUS --> OBSERVATIONS
    LISP --> PRIMUS
    LISP --> SEMANTICS
    LISP --> PRIMITIVES
    SYMBOLIC --> PRIMUS
    SYMBOLIC --> MEMORY
    LOADER --> MEMORY
    COMPONENTS --> PRIMUS
    SYSTEMS --> COMPONENTS
```

**Sources:** [lib/bap_primus/bap_primus.mli:1-1000](), [lib/bap_primus/bap_primus_lisp.ml:1-100](), [plugins/primus_symbolic_executor/primus_symbolic_executor_main.ml:1-50]()

## Primus Microexecution Framework

The Primus framework is BAP's core microexecution engine that implements observable non-deterministic computation. It serves as the foundation for concrete execution, symbolic execution, and hybrid analysis techniques.

### Core Components

```mermaid
graph TB
    subgraph "Primus Machine"
        MACHINE["Machine.Make<br/>Monad Transformer"]
        STATE["Machine State<br/>(Local & Global)"]
        OBSERVATIONS["Observation System"]
        SCHEDULER["Non-deterministic<br/>Scheduler"]
    end
    
    subgraph "Core Libraries"
        ENV["Environment<br/>(bap_primus_env)"]
        MEMORY["Memory<br/>(bap_primus_memory)"]
        LINKER["Linker<br/>(bap_primus_linker)"]
        INTERPRETER["Interpreter<br/>(bap_primus_interpreter)"]
        LISP_LIB["Lisp Library<br/>(bap_primus_lisp)"]
    end
    
    subgraph "Analysis Systems"
        COMPONENTS["Components<br/>(register_generic)"]
        SYSTEMS["System Definitions<br/>(.asd files)"]
        LEGACY["Legacy Main<br/>(add_component)"]
    end
    
    MACHINE --> STATE
    MACHINE --> OBSERVATIONS
    MACHINE --> SCHEDULER
    
    MACHINE --> ENV
    MACHINE --> MEMORY
    MACHINE --> LINKER
    MACHINE --> INTERPRETER
    MACHINE --> LISP_LIB
    
    COMPONENTS --> MACHINE
    SYSTEMS --> COMPONENTS
    LEGACY --> COMPONENTS
```

**Sources:** [lib/bap_primus/bap_primus.mli:14-145](), [lib/bap_primus/bap_primus_interpreter.ml:329-446]()

### Machine Architecture

The Primus Machine implements a monad transformer that wraps computations in an arbitrary base monad. Key features include:

- **Non-deterministic Execution**: The machine can `fork` to create multiple execution paths and `switch` between them
- **Observable Computation**: Extension points called observations allow components to monitor and react to execution events
- **State Management**: Both local state (per machine fork) and global state (shared across forks)
- **Component System**: Modular components that extend machine behavior through observation subscriptions

```mermaid
graph LR
    subgraph "Machine Operations"
        FORK["fork()<br/>Create machine clone"]
        SWITCH["switch(id)<br/>Change active machine"]
        OBSERVE["observe(obs, handler)<br/>Subscribe to events"]
        STATE_OPS["get/put/update<br/>State operations"]
    end
    
    subgraph "Observation Points"
        SYSTEM_OBS["System Events<br/>(init, start, fini)"]
        INTERP_OBS["Interpreter Events<br/>(enter_term, leave_term)"]
        MEMORY_OBS["Memory Events<br/>(loading, loaded, storing)"]
        ENV_OBS["Environment Events<br/>(reading, written)"]
    end
    
    FORK --> STATE_OPS
    SWITCH --> STATE_OPS
    OBSERVE --> SYSTEM_OBS
    OBSERVE --> INTERP_OBS
    OBSERVE --> MEMORY_OBS
    OBSERVE --> ENV_OBS
```

**Sources:** [lib/bap_primus/bap_primus.mli:66-87](), [lib/bap_primus/bap_primus.mli:354-653]()

## Primus Lisp Framework

Primus Lisp provides a domain-specific language for implementing analyses, defining instruction semantics, and extending the Primus machine with custom behavior.

### Lisp Architecture

```mermaid
graph TB
    subgraph "Lisp Core"
        PARSER["Parser<br/>(primus_lisp_parse.ml)"]
        PROGRAM["Program AST<br/>(bap_primus_lisp_program.ml)"]
        INTERPRETER["Lisp Interpreter<br/>(bap_primus_lisp.ml)"]
        CONTEXT["Context System<br/>(bap_primus_lisp_context.ml)"]
    end
    
    subgraph "Language Features"
        PRIMITIVES["Primitives<br/>(primus_lisp_primitives.ml)"]
        SEMANTICS["Semantics<br/>(bap_primus_lisp_semantics.ml)"]
        TYPES["Type System<br/>(bap_primus_lisp_type.ml)"]
        ATTRIBUTES["Attributes<br/>(bap_primus_lisp_attribute.ml)"]
    end
    
    subgraph "Integration"
        SIGNALS["Signal System<br/>(observation mapping)"]
        CLOSURES["Closure System<br/>(external calls)"]
        LOADER["Library Loader<br/>(primus_lisp_main.ml)"]
    end
    
    PARSER --> PROGRAM
    PROGRAM --> INTERPRETER
    INTERPRETER --> CONTEXT
    
    INTERPRETER --> PRIMITIVES
    INTERPRETER --> SEMANTICS
    INTERPRETER --> TYPES
    INTERPRETER --> ATTRIBUTES
    
    INTERPRETER --> SIGNALS
    INTERPRETER --> CLOSURES
    LOADER --> INTERPRETER
```

**Sources:** [lib/bap_primus/bap_primus_lisp.ml:1-100](), [plugins/primus_lisp/primus_lisp_main.ml:1-200](), [lib/bap_primus/bap_primus_lisp_parse.ml:1-100]()

### Lisp Language Features

Primus Lisp supports several key language constructs for analysis implementation:

- **Functions and Methods**: Callable definitions with parameter binding
- **Primitives**: Built-in functions implemented in OCaml
- **Signals**: Event handlers that respond to machine observations
- **Attributes**: Metadata annotations for controlling behavior
- **Context System**: Feature-based conditional compilation

```mermaid
graph LR
    subgraph "Lisp Definitions"
        DEFUN["(defun name args body)<br/>Function definition"]
        DEFMETHOD["(defmethod name args body)<br/>Signal handler"]
        DEFPRIMITIVE["Primitive registration<br/>(OCaml closures)"]
    end
    
    subgraph "Execution Context"
        BINDINGS["Variable bindings<br/>(let expressions)"]
        EVALUATION["Expression evaluation<br/>(arithmetic, logic)"]
        EFFECTS["Side effects<br/>(memory, environment)"]
    end
    
    subgraph "Machine Integration"
        OBSERVATIONS["Primus observations<br/>(mapped to signals)"]
        PRIMITIVES_CALL["Primitive calls<br/>(OCaml execution)"]
        STATE_ACCESS["Machine state<br/>(read/write access)"]
    end
    
    DEFUN --> BINDINGS
    DEFMETHOD --> OBSERVATIONS
    DEFPRIMITIVE --> PRIMITIVES_CALL
    
    BINDINGS --> EVALUATION
    EVALUATION --> EFFECTS
    EFFECTS --> STATE_ACCESS
```

**Sources:** [lib/bap_primus/bap_primus_lisp.ml:291-446](), [plugins/primus_lisp/primus_lisp_primitives.ml:1-100]()

## Symbolic Execution Framework

The symbolic execution framework extends Primus with constraint solving capabilities using SMT solvers to explore multiple execution paths systematically.

### Symbolic Executor Components

```mermaid
graph TB
    subgraph "Symbolic Engine"
        EXECUTOR["Symbolic Executor<br/>(primus_symbolic_executor_main.ml)"]
        SMT["SMT Interface<br/>(Z3 integration)"]
        CONTEXT["Symbolic Context<br/>(formula management)"]
        SCHEDULER["Path Scheduler<br/>(exploration strategy)"]
    end
    
    subgraph "Value Representation"
        SYMBOLIC_VALUES["Symbolic Values<br/>(SMT expressions)"]
        CONCRETE_VALUES["Concrete Values<br/>(word values)"]
        INPUT_SYSTEM["Input System<br/>(symbolic inputs)"]
        MODEL["SMT Models<br/>(satisfying assignments)"]
    end
    
    subgraph "Path Management"
        PATH_CONDITIONS["Path Conditions<br/>(constraint accumulation)"]
        BRANCH_POINTS["Branch Points<br/>(fork decisions)"]
        CUTOFF["Cutoff Mechanism<br/>(loop bounds)"]
        TIMEOUTS["Solver Timeouts<br/>(resource limits)"]
    end
    
    EXECUTOR --> SMT
    EXECUTOR --> CONTEXT
    EXECUTOR --> SCHEDULER
    
    SMT --> SYMBOLIC_VALUES
    SMT --> MODEL
    CONTEXT --> PATH_CONDITIONS
    CONTEXT --> BRANCH_POINTS
    
    SCHEDULER --> CUTOFF
    SCHEDULER --> TIMEOUTS
    INPUT_SYSTEM --> SYMBOLIC_VALUES
```

**Sources:** [plugins/primus_symbolic_executor/primus_symbolic_executor_main.ml:1-500]()

### SMT Integration

The symbolic executor integrates with Z3 to provide constraint solving capabilities:

```mermaid
graph LR
    subgraph "SMT Operations"
        FORMULA["Formula Construction<br/>(binop, unop, extract)"]
        SOLVER["Z3 Solver Interface<br/>(check satisfiability)"]
        MODEL_GEN["Model Generation<br/>(concrete value assignment)"]
    end
    
    subgraph "Expression Types"
        BITVECTOR["Bitvector Expressions<br/>(word operations)"]
        BOOLEAN["Boolean Expressions<br/>(comparisons)"]
        CONDITIONAL["Conditional Expressions<br/>(ite constructs)"]
    end
    
    subgraph "Solving Process"
        ASSERTIONS["Assertion Collection<br/>(path constraints)"]
        SATISFIABILITY["Satisfiability Check<br/>(SAT/UNSAT/UNKNOWN)"]
        CONCRETE_MODEL["Concrete Model<br/>(input value assignment)"]
    end
    
    FORMULA --> BITVECTOR
    FORMULA --> BOOLEAN
    FORMULA --> CONDITIONAL
    
    SOLVER --> ASSERTIONS
    ASSERTIONS --> SATISFIABILITY
    SATISFIABILITY --> CONCRETE_MODEL
    
    MODEL_GEN --> CONCRETE_MODEL
```

**Sources:** [plugins/primus_symbolic_executor/primus_symbolic_executor_main.ml:158-360]()

## Supporting Frameworks

Several specialized frameworks provide essential services to the analysis frameworks:

### Memory Framework

The memory framework provides abstract memory models with configurable properties:

- **Memory Descriptors**: Different memory banks with distinct address/data sizes
- **Dynamic Regions**: Regions allocated at runtime with generators
- **Static Regions**: Memory regions mapped from binary images
- **Permission System**: Read/write/execute permission enforcement

```mermaid
graph TB
    subgraph "Memory Model"
        DESCRIPTOR["Memory.Descriptor.t<br/>(bank identification)"]
        REGION["Memory Regions<br/>(Dynamic/Static)"]
        PERMISSIONS["Permission System<br/>(readonly/executable)"]
        GENERATOR["Value Generators<br/>(initialization)"]
    end
    
    subgraph "Operations"
        LOAD_STORE["load/store<br/>(word operations)"]
        GET_SET["get/set<br/>(value operations)"]
        ALLOCATE["allocate/add_region<br/>(region management)"]
        MAP["map/add_text/add_data<br/>(binary mapping)"]
    end
    
    subgraph "State Management"
        VALUES["Concrete Values<br/>(addr -> value map)"]
        LAYERS["Memory Layers<br/>(region stack)"]
        CURRENT["Current Bank<br/>(active descriptor)"]
    end
    
    DESCRIPTOR --> REGION
    REGION --> PERMISSIONS
    REGION --> GENERATOR
    
    LOAD_STORE --> VALUES
    GET_SET --> VALUES
    ALLOCATE --> LAYERS
    MAP --> LAYERS
    
    VALUES --> CURRENT
    LAYERS --> CURRENT
```

**Sources:** [lib/bap_primus/bap_primus_memory.ml:1-200](), [lib/bap_primus/bap_primus_memory.mli:1-65]()

### Generator Framework

The generator framework provides configurable value generation for uninitialized memory and symbolic inputs:

```mermaid
graph LR
    subgraph "Generator Types"
        STATIC["Static Generator<br/>(constant values)"]
        RANDOM["Random Generator<br/>(LCG/MCG)"]
        SEEDED["Seeded Generator<br/>(deterministic)"]
        UNIFORM["Uniform Generator<br/>(bounded range)"]
    end
    
    subgraph "Random Algorithms"
        LCG["Linear Congruential<br/>(primus_random.ml)"]
        MCG["Multiplicative Congruential<br/>(MCG implementation)"]
        ITERATORS["Iterator Interface<br/>(infinite sequences)"]
    end
    
    subgraph "Integration"
        MEMORY_GEN["Memory Initialization<br/>(region generators)"]
        SYMBOLIC_GEN["Symbolic Input<br/>(constraint variables)"]
        LOADER_GEN["Program Loading<br/>(environment setup)"]
    end
    
    STATIC --> MEMORY_GEN
    RANDOM --> LCG
    RANDOM --> MCG
    SEEDED --> ITERATORS
    UNIFORM --> ITERATORS
    
    LCG --> SYMBOLIC_GEN
    MCG --> SYMBOLIC_GEN
    ITERATORS --> LOADER_GEN
```

**Sources:** [lib/bap_primus/bap_primus_generator.ml:1-150](), [lib/bap_primus/bap_primus_random.ml:1-100](), [plugins/primus_loader/primus_loader_basic.ml:80-150]()

## Framework Integration

The analysis frameworks integrate through several key mechanisms:

### Component Registration

```mermaid
graph TB
    subgraph "Component Types"
        GENERIC["Generic Components<br/>(Components.register_generic)"]
        ANALYSIS["Analysis Components<br/>(Components.register)"]
        LEGACY["Legacy Components<br/>(Machine.add_component)"]
    end
    
    subgraph "System Composition"
        SYSTEMS["System Definitions<br/>(System.define)"]
        DEPENDENCIES["System Dependencies<br/>(depends_on)"]
        ASD_FILES["ASD Files<br/>(.asd system descriptions)"]
    end
    
    subgraph "Execution"
        SYSTEM_RUN["System.run<br/>(execute system)"]
        JOBS_QUEUE["Jobs.enqueue<br/>(batch execution)"]
        PLUGIN_RUN["Plugin Integration<br/>(run plugin)"]
    end
    
    GENERIC --> SYSTEMS
    ANALYSIS --> SYSTEMS
    LEGACY --> SYSTEMS
    
    SYSTEMS --> DEPENDENCIES
    DEPENDENCIES --> ASD_FILES
    
    SYSTEMS --> SYSTEM_RUN
    SYSTEM_RUN --> JOBS_QUEUE
    JOBS_QUEUE --> PLUGIN_RUN
```

**Sources:** [lib/bap_primus/bap_primus.mli:739-854](), [plugins/primus_lisp/primus_lisp_main.ml:157-164]()

### Observation Flow

The observation system enables loose coupling between framework components:

```mermaid
graph LR
    subgraph "Observation Sources"
        INTERPRETER_OBS["Interpreter<br/>(term entry/exit)"]
        MEMORY_OBS["Memory<br/>(load/store events)"]
        SYSTEM_OBS["System<br/>(init/start/fini)"]
        LISP_OBS["Lisp<br/>(primitive calls)"]
    end
    
    subgraph "Observation Processing"
        SUBSCRIBERS["Observation.observe<br/>(callback registration)"]
        SIGNALS["Lisp Signals<br/>(signal handlers)"]
        COMPONENTS["Component Handlers<br/>(machine callbacks)"]
    end
    
    subgraph "Analysis Effects"
        STATE_UPDATES["State Updates<br/>(analysis state)"]
        CONTROL_FLOW["Control Flow<br/>(execution decisions)"]
        OUTPUT["Analysis Output<br/>(results/traces)"]
    end
    
    INTERPRETER_OBS --> SUBSCRIBERS
    MEMORY_OBS --> SUBSCRIBERS
    SYSTEM_OBS --> SUBSCRIBERS
    LISP_OBS --> SIGNALS
    
    SUBSCRIBERS --> COMPONENTS
    SIGNALS --> COMPONENTS
    
    COMPONENTS --> STATE_UPDATES
    COMPONENTS --> CONTROL_FLOW
    COMPONENTS --> OUTPUT
```

**Sources:** [lib/bap_primus/bap_primus_interpreter.ml:31-184](), [plugins/primus_lisp/primus_lisp_main.ml:65-145]()

---


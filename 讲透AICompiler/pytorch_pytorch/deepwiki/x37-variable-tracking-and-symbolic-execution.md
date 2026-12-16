<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Variable Tracking and Symbolic Execution · fetched 2026-11-17 -->

# Variable Tracking and Symbolic Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/dynamo/test_dicts.py](test/dynamo/test_dicts.py)
- [test/dynamo/test_functions.py](test/dynamo/test_functions.py)
- [test/dynamo/test_generator.py](test/dynamo/test_generator.py)
- [test/dynamo/test_misc.py](test/dynamo/test_misc.py)
- [test/dynamo/test_repros.py](test/dynamo/test_repros.py)
- [test/dynamo/test_sequence_ops.py](test/dynamo/test_sequence_ops.py)
- [test/dynamo/test_sets.py](test/dynamo/test_sets.py)
- [torch/_dynamo/graph_break_registry.json](torch/_dynamo/graph_break_registry.json)
- [torch/_dynamo/side_effects.py](torch/_dynamo/side_effects.py)
- [torch/_dynamo/symbolic_convert.py](torch/_dynamo/symbolic_convert.py)
- [torch/_dynamo/trace_rules.py](torch/_dynamo/trace_rules.py)
- [torch/_dynamo/utils.py](torch/_dynamo/utils.py)
- [torch/_dynamo/variables/__init__.py](torch/_dynamo/variables/__init__.py)
- [torch/_dynamo/variables/base.py](torch/_dynamo/variables/base.py)
- [torch/_dynamo/variables/builder.py](torch/_dynamo/variables/builder.py)
- [torch/_dynamo/variables/builtin.py](torch/_dynamo/variables/builtin.py)
- [torch/_dynamo/variables/constant.py](torch/_dynamo/variables/constant.py)
- [torch/_dynamo/variables/dicts.py](torch/_dynamo/variables/dicts.py)
- [torch/_dynamo/variables/functions.py](torch/_dynamo/variables/functions.py)
- [torch/_dynamo/variables/iter.py](torch/_dynamo/variables/iter.py)
- [torch/_dynamo/variables/lists.py](torch/_dynamo/variables/lists.py)
- [torch/_dynamo/variables/misc.py](torch/_dynamo/variables/misc.py)
- [torch/_dynamo/variables/nn_module.py](torch/_dynamo/variables/nn_module.py)
- [torch/_dynamo/variables/object_protocol.py](torch/_dynamo/variables/object_protocol.py)
- [torch/_dynamo/variables/sets.py](torch/_dynamo/variables/sets.py)
- [torch/_dynamo/variables/tensor.py](torch/_dynamo/variables/tensor.py)
- [torch/_dynamo/variables/torch.py](torch/_dynamo/variables/torch.py)
- [torch/_dynamo/variables/user_defined.py](torch/_dynamo/variables/user_defined.py)

</details>



## Purpose and Scope

Variable tracking and symbolic execution form the core of TorchDynamo's bytecode interpretation system. When Dynamo intercepts Python frame evaluation via `set_eval_frame` (see [2.2.1 Frame Evaluation and Bytecode Analysis]()), the `InstructionTranslator` (defined in `torch/_dynamo/symbolic_convert.py`) performs **symbolic execution** by:

1. Maintaining a symbolic stack of `VariableTracker` instances (defined in `torch/_dynamo/variables/base.py`) that mirror Python's execution stack [torch/_dynamo/symbolic_convert.py:48-50]().
2. Converting each Python bytecode instruction into operations on `VariableTracker` objects [torch/_dynamo/symbolic_convert.py:4-6]().
3. Recording operations into FX graph nodes when appropriate via the `OutputGraph` [torch/_dynamo/symbolic_convert.py:117-122]().
4. Installing guards to track assumptions about runtime values (e.g., tensor shapes, object identities, or C slot safety) to ensure graph validity [torch/_dynamo/symbolic_convert.py:116-116]().

**Symbolic execution** means that instead of executing Python bytecode with actual runtime values, Dynamo executes it with symbolic `VariableTracker` subclasses (`TensorVariable`, `ConstDictVariable`, `UserDefinedObjectVariable`, etc.) that abstractly represent values. When an operation like `BINARY_ADD` occurs, Dynamo invokes symbolic methods on these trackers, emitting FX nodes rather than running native arithmetic [torch/_dynamo/symbolic_convert.py:39-41]().

This page covers the `VariableTracker` hierarchy, the `VariableBuilder` ingestion mechanism, object protocol emulation, side effects tracking, and the inner workings of `InstructionTranslator`.

Sources: [torch/_dynamo/symbolic_convert.py:4-50](), [torch/_dynamo/variables/base.py:1-14]()

---

## Architecture Overview

The system bridges the gap between the Python runtime and the FX Graph IR by wrapping Python objects in specialized trackers that implement Python's object protocols and record operations into the graph.

Diagram: Natural Language to Code Entity Architecture Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PythonRuntime["Python Runtime & Frame Stack"]
        VariableTracking["Variable Tracking Subsystem"]
        CompilationOutput["FX Graph & Guard System"]
    end
    
    subgraph "CodeEntitySpace"
        subgraph "torch/_dynamo/symbolic_convert.py"
            IT["InstructionTranslator"]
        end
        subgraph "torch/_dynamo/variables/builder.py"
            VB["VariableBuilder"]
        end
        subgraph "torch/_dynamo/variables/base.py"
            VT["VariableTracker"]
        end
        subgraph "torch/_dynamo/guards.py"
            GB["install_guard"]
        end
        subgraph "torch/_dynamo/output_graph.py"
            OG["OutputGraph"]
        end
    end
    
    PythonRuntime --> VB
    VariableTracking --> VT
    CompilationOutput --> OG
    VB --> VT
    VT --> OG
    VT --> GB
```

Sources: [torch/_dynamo/variables/builder.py:1-18](), [torch/_dynamo/variables/base.py:108-120](), [torch/_dynamo/symbolic_convert.py:9-23]()

---

## Symbolic Execution and InstructionTranslator

The `InstructionTranslator` class ([torch/_dynamo/symbolic_convert.py:10-10]()) implements the core bytecode interpreter loop. It inherits from `InstructionTranslatorBase` and manages the symbolic state of a Python frame.

### Translator State Components

- **`stack`**: A Python list of `VariableTracker` instances mirroring Python's value stack [torch/_dynamo/symbolic_convert.py:48-49]().
- **`symbolic_locals`**: A mapping from local variable names to `VariableTracker` instances [torch/_dynamo/symbolic_convert.py:121-121]().
- **`output`**: An `OutputGraph` instance that accumulates FX graph nodes, graph break reasons, and guards [torch/_dynamo/symbolic_convert.py:120-120]().
- **`instruction_pointer`**: Tracks execution progress through the bytecode array.

Diagram: InstructionTranslator Execution Flow and Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        BytecodeInterp["Bytecode Instruction Interpretation"]
        StackSimulation["Operand Stack & Locals Management"]
        NodeRecording["FX Node Recording"]
    end
    
    subgraph "CodeEntitySpace"
        subgraph "torch/_dynamo/symbolic_convert.py"
            IT["InstructionTranslator"]
            ITB["InstructionTranslatorBase"]
        end
        subgraph "torch/_dynamo/output_graph.py"
            OG["OutputGraph"]
        end
        subgraph "torch/_dynamo/variables/base.py"
            VT["VariableTracker"]
        end
    end
    
    BytecodeInterp --> IT
    IT -->|inherits| ITB
    StackSimulation -->|manages stack| VT
    NodeRecording -->|adds nodes| OG
```

Sources: [torch/_dynamo/symbolic_convert.py:9-23](), [torch/_dynamo/variables/base.py:118-119]()

---

## VariableTracker Hierarchy and Object Protocol Emulation

The `VariableTracker` base class ([torch/_dynamo/variables/base.py:118-119]()) defines the abstract interface for all symbolic values. Trackers implement methods corresponding to Python's object and number protocols, enabling natural syntax (`+`, `[]`, `in`, `getattr`) during tracing.

### Key Capabilities and Protocol Methods

| Method | Role | Cited Source |
| :--- | :--- | :--- |
| `call_function` | Simulate calling the variable as a callable. | [torch/_dynamo/variables/base.py:118-119]() |
| `call_method` | Simulate invoking a method (e.g. tensor `.view()`). | [torch/_dynamo/variables/tensor.py:144-151]() |
| `as_python_constant` | Attempt constant folding to a literal Python value. | [torch/_dynamo/variables/constant.py:45]() |
| `reconstruct` | Emit bytecode to rebuild the object on graph breaks. | [torch/_dynamo/variables/base.py:118-119]() |

### Subclass Specializations

- **`TensorVariable`**: Represents `torch.Tensor` objects, maintaining metadata (dtype, device, shape) and emitting ATen/FX operator nodes [torch/_dynamo/variables/tensor.py:4-16]().
- **`UserDefinedObjectVariable` & `UserDefinedClassVariable`**: Handle custom Python classes and instances [torch/_dynamo/variables/user_defined.py:5-8](). They emulate object protocols (such as `__getattr__`, custom `__hash__`, and MRO lookups) while guarding against untraceable C extension slots (raising `GB2861` graph breaks when encountering opaque C hash functions without explicit registration via `allow_c_slot` [torch/_dynamo/graph_break_registry.json:77-86]()).
- **`ConstantVariable`**: Represents immutable scalars and literals [torch/_dynamo/variables/constant.py:91-92]().
- **`NNModuleVariable`**: Tracks `torch.nn.Module` hierarchies and parameters [torch/_dynamo/variables/nn_module.py:199-199]().

Sources: [torch/_dynamo/variables/base.py:118-119](), [torch/_dynamo/variables/tensor.py:4-16](), [torch/_dynamo/variables/user_defined.py:1-22](), [torch/_dynamo/graph_break_registry.json:77-86]()

---

## VariableBuilder and Object Ingestion

`VariableBuilder` ([torch/_dynamo/variables/builder.py:52-52]()) inspects live Python objects and converts them into appropriate `VariableTracker` instances during tracing.

### Ingestion Mechanics

When ingesting an object (e.g., function arguments or global references):
1. **Source Association**: Assigns a `Source` object (`LocalSource`, `GlobalSource`, `AttrSource`) to record how the runtime object can be re-accessed [torch/_dynamo/variables/builder.py:132-169]().
2. **Guard Installation**: Invokes `install_guard` to bind runtime assertions (type checks, id checks, shape guards) to the `TracingContext` [torch/_dynamo/variables/builder.py:123-123]().
3. **Type Dispatch**: Instantiates the matching `VariableTracker` subclass (e.g., `TensorVariable` for tensors, `ListVariable` for lists, `UserDefinedObjectVariable` for custom instances).

Sources: [torch/_dynamo/variables/builder.py:8-17](), [torch/_dynamo/variables/builder.py:123-169]()

---

## Side Effects and Mutation Tracking

Mutable Python objects (such as lists, dicts, or user-defined objects with mutated attributes) require special tracking to ensure correctness across graph breaks and re-execution.

- The **`SideEffects`** manager ([torch/_dynamo/side_effects.py]()) records mutation operations such as `AttributeMutationNew`, `AttributeMutationExisting`, and `ValueMutationNew` [torch/_dynamo/variables/builder.py:208-212]().
- When a tracked collection (like a `ListVariable`) is mutated via methods like `.append()` or `__setitem__`, the mutation is logged in `SideEffects`.
- If a graph break occurs, Dynamo uses these records during bytecode generation to replay mutations, ensuring the resumed Python frame sees the correct mutated state [torch/_dynamo/variables/base.py:125-131]().

Sources: [torch/_dynamo/variables/builder.py:208-212](), [torch/_dynamo/variables/base.py:125-131]()

---

## Summary of Key Classes

| Class Name | File Location | Primary Role |
| :--- | :--- | :--- |
| `InstructionTranslator` | `torch/_dynamo/symbolic_convert.py` | Main bytecode evaluation and symbolic execution loop. |
| `VariableTracker` | `torch/_dynamo/variables/base.py` | Abstract base class for all symbolic trackers. |
| `VariableBuilder` | `torch/_dynamo/variables/builder.py` | Ingests live Python objects into `VariableTracker` trees. |
| `TensorVariable` | `torch/_dynamo/variables/tensor.py` | Tracks `torch.Tensor` instances and generates FX nodes. |
| `UserDefinedObjectVariable` | `torch/_dynamo/variables/user_defined.py` | Tracks custom Python class instances and object protocols. |
| `SideEffects` | `torch/_dynamo/side_effects.py` | Records state mutations for graph breaks and resumption. |

Sources: [torch/_dynamo/symbolic_convert.py:1-23](), [torch/_dynamo/variables/base.py:1-14](), [torch/_dynamo/variables/builder.py:1-18](), [torch/_dynamo/variables/tensor.py:1-16](), [torch/_dynamo/variables/user_defined.py:1-22]()

---


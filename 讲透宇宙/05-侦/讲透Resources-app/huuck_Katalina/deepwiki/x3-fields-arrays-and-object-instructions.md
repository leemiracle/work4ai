<!-- source: DeepWiki mcp.deepwiki.com · repo huuck/Katalina · extra page Fields, Arrays and Object Instructions · fetched 2026-11-16 -->

# Fields, Arrays and Object Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instructions.py](instructions.py)
- [vm.py](vm.py)

</details>



## Purpose and Scope

This page details the implementation and execution semantics of Dalvik bytecode instructions related to field access (`sget`, `sput`, `iget`, `iput`), array manipulation (`new-array`, `array-length`, `aget`, `aput`), object instantiation (`new-instance`), and type checking (`check-cast`, `instance-of`) within Katalina. It describes how these instructions interact with the execution context and the emulator's `Memory` subsystem.

Sources: `[vm.py:33-36]`, `[instructions.py:20-101]()`

---

## Field Instructions (`SGet`, `SPut`, `IOp`)

Dalvik bytecode separates field operations into static field accesses (`sget`, `sput` family) and instance field accesses (`iget`, `iput` family). 

During execution, field instructions receive the current `Memory` reference and the method register array `v` via `execute(memory, v)` `[instructions.py:94-100]()`.
- **Static Fields (`SGet`/`SPut`)**: Interact with static field storage associated with class definitions in the loaded DEX structure `[vm.py:23-26]()`.
- **Instance Fields (`IGet`/`IPut`)**: Read or write fields belonging to specific heap-allocated object instances managed by the `Memory` manager `[vm.py:36-36]()`.

Sources: `[vm.py:23-36]`, `[instructions.py:94-100]()`

---

## Array and Object Instructions

Object and array instructions manage heap allocation and element access:
- **`NewInstance`**: Instantiates a new Java object in the emulator's heap based on a given type index from the DEX `type_ids` table, allocating reference identifiers stored in registers `[instructions.py:94-100]()`.
- **`ArrayOp` (`NewArray`, `ArrayLength`, `AGet`, `APut`)**: Handle array creation with specified dimensions, query array lengths, and read or write typed elements at indexed offsets into register storage.

```mermaid
graph TD
    A["Instruction"] --> B["NewInstance"]
    A --> C["ArrayOp"]
    B --> D["Memory.allocate_object"]
    C --> E["Memory.allocate_array"]
    C --> F["Memory.array_get_put"]
    
    sub_text1["Code Entities"]
    style sub_text1 fill:none,stroke:none
```
*Diagram 1: Object and Array Instruction Flow to Memory*

Sources: `[instructions.py:20-101]`, `[vm.py:36-36]()`

---

## Type Checking Instructions (`CheckCast`, `InstanceOf`)

Type verification and casting instructions ensure runtime safety:
- **`CheckCast`**: Validates whether the object reference stored in a register can be cast to a specified type index. If the type check fails, a ClassCastException mechanism is triggered.
- **`InstanceOf`**: Evaluates whether an object reference is an instance of a target type, placing `1` (true) or `0` (false) into the destination register.

Both instruction types query type metadata resolved from the DEX file headers and type identifier tables during their `execute` phase.

Sources: `[instructions.py:20-101]`, `[vm.py:23-23]()`

---

## Memory Subsystem Interaction

The `Memory` instance initialized in `VM.__init__` acts as the central repository for static fields, object instances, and arrays `[vm.py:33-36]`.

```mermaid
graph TD
    VM["VM"] -->|passes memory and registers| INS["Instruction.execute"]
    INS -->|reads/writes fields & heaps| MEM["Memory"]
    MEM -->|accesses DEX metadata| DEX["Dex"]
    
    sub_text2["Code Entities"]
    style sub_text2 fill:none,stroke:none
```
*Diagram 2: VM, Instruction, and Memory Architecture Mapping*

Sources: `[vm.py:20-38]`, `[instructions.py:94-100]()`

---


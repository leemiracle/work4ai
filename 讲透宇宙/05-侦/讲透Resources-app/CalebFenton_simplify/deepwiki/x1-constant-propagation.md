<!-- source: DeepWiki mcp.deepwiki.com · repo CalebFenton/simplify · extra page Constant Propagation · fetched 2026-11-16 -->

# Constant Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simplify/src/main/java/org/cf/simplify/ConstantBuilder.java](simplify/src/main/java/org/cf/simplify/ConstantBuilder.java)
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java](simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java)
- [simplify/src/main/java/org/cf/simplify/Optimizer.java](simplify/src/main/java/org/cf/simplify/Optimizer.java)
- [simplify/src/main/java/org/cf/simplify/strategy/ConstantPropagationStrategy.java](simplify/src/main/java/org/cf/simplify/strategy/ConstantPropagationStrategy.java)
- [simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java](simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java)
- [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java](simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java)
- [simplify/src/test/java/org/cf/simplify/ConstantBuilderTest.java](simplify/src/test/java/org/cf/simplify/ConstantBuilderTest.java)
- [simplify/src/test/java/org/cf/simplify/ExecutionGraphManipulatorTest.java](simplify/src/test/java/org/cf/simplify/ExecutionGraphManipulatorTest.java)
- [simplify/src/test/java/org/cf/simplify/LauncherTest.java](simplify/src/test/java/org/cf/simplify/LauncherTest.java)
- [simplify/src/test/java/org/cf/simplify/MainTest.java](simplify/src/test/java/org/cf/simplify/MainTest.java)
- [simplify/src/test/java/org/cf/simplify/strategy/ConstantPropagationStrategyTest.java](simplify/src/test/java/org/cf/simplify/strategy/ConstantPropagationStrategyTest.java)
- [simplify/src/test/java/org/cf/simplify/strategy/DeadRemovalStrategyTest.java](simplify/src/test/java/org/cf/simplify/strategy/DeadRemovalStrategyTest.java)
- [simplify/src/test/java/org/cf/simplify/strategy/PeepholeStrategyTest.java](simplify/src/test/java/org/cf/simplify/strategy/PeepholeStrategyTest.java)
- [simplify/src/test/java/org/cf/simplify/strategy/UnreflectionStrategyTest.java](simplify/src/test/java/org/cf/simplify/strategy/UnreflectionStrategyTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/IfOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/IfOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/SwitchPayloadOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/SwitchPayloadOpTest.java)

</details>



Constant Propagation is an optimization strategy in the Simplify project that identifies variables with known constant values at compile time and replaces operations that compute or reference these variables with direct constant assignments. This reduces the number of operations, simplifies code flow, and enables further optimizations.

This document explains how the Constant Propagation strategy works, its implementation details, and how it fits into Simplify's optimization pipeline. For information about other related optimization strategies such as Dead Code Removal, see [Optimization Strategies](#3.2).

## Overview of Constant Propagation in Simplify

Constant Propagation optimizes code by replacing computations with their results when those results can be determined at compile time. It's one of several optimization strategies that Simplify applies iteratively until no more changes can be made.

```mermaid
graph TD
    subgraph "Optimization Process"
        A["Optimizer"] -->|applies| CP["ConstantPropagationStrategy"]
        A -->|applies| DR["DeadRemovalStrategy"]
        A -->|applies| PS["PeepholeStrategy"]
        A -->|applies other| UR["UnreflectionStrategy"]
        
        CP -->|uses| CB["ConstantBuilder"]
        CB -->|creates| CI["Constant Instructions"]
        
        CP -->|manipulates| EGM["ExecutionGraphManipulator"]
        EGM -->|analyzes| EG["ExecutionGraph"]
    end
```

Sources: [simplify/src/main/java/org/cf/simplify/Optimizer.java:43-49]()

## How Constant Propagation Works

The strategy operates by:

1. Identifying instructions where registers hold constant values
2. Creating appropriate constant-loading instructions for those values
3. Replacing the original instructions with the new constant instructions

```mermaid
sequenceDiagram
    participant CPS as "ConstantPropagationStrategy"
    participant EGM as "ExecutionGraphManipulator"
    participant CB as "ConstantBuilder"
    
    CPS->>EGM: getAddresses()
    EGM-->>CPS: addresses[]
    
    loop For each address
        CPS->>CPS: canConstantizeAddress(address)
        CPS->>EGM: wasAddressReached(address)
        EGM-->>CPS: boolean
        CPS->>EGM: getOp(address)
        EGM-->>CPS: Op
        CPS->>CB: canConstantizeOp(op)
        CB-->>CPS: boolean
        
        CPS->>EGM: getInstruction(address)
        EGM-->>CPS: instruction
        CPS->>EGM: getRegisterConsensus(address, register)
        EGM-->>CPS: HeapItem(value, type)
        
        CPS->>CB: canConstantizeType(type)
        CB-->>CPS: boolean
    end
    
    loop For each valid address
        CPS->>CB: buildConstant(address, manipulator)
        CB-->>CPS: constInstruction
        CPS->>EGM: replaceInstruction(address, constInstruction)
    end
```

Sources: 
- [simplify/src/main/java/org/cf/simplify/strategy/ConstantPropagationStrategy.java:46-64]()
- [simplify/src/main/java/org/cf/simplify/strategy/ConstantPropagationStrategy.java:76-102]()

## Implementation Components

### ConstantPropagationStrategy

The `ConstantPropagationStrategy` class is responsible for identifying opportunities for constant propagation and applying the optimization:

```mermaid
classDiagram
    class OptimizationStrategy {
        <<interface>>
        +Map<String, Integer> getOptimizationCounts()
        +boolean perform()
    }
    
    class ConstantPropagationStrategy {
        -ExecutionGraphManipulator manipulator
        -ConstantBuilder constantBuilder
        -int constantCount
        -boolean madeChanges
        +boolean perform()
        -boolean canConstantizeAddress(int address)
        -List<Integer> getValidAddresses()
    }
    
    OptimizationStrategy <|-- ConstantPropagationStrategy
```

The strategy evaluates each instruction in the execution graph to determine if it can be replaced with a constant. The key method `canConstantizeAddress()` checks if:

1. The address was reached during execution
2. The operation type can be constantized
3. The register has a consensus value (same value in all execution paths)
4. The value type can be represented as a constant

Sources: [simplify/src/main/java/org/cf/simplify/strategy/ConstantPropagationStrategy.java:20-110]()

### ConstantBuilder

The `ConstantBuilder` class creates appropriate constant-loading instructions based on the type and value of the constant:

```mermaid
graph TD
    subgraph "ConstantBuilder"
        A["buildConstant(address, manipulator)"] -->|extracts value and type| B["buildConstant(value, type, register, dexBuilder)"]
        B -->|dispatches based on type| C{Type?}
        
        C -->|"I"| D["buildConstant(int)"]
        C -->|"Z"| E["buildConstant(boolean)"]
        C -->|"F"| F["buildConstant(float)"]
        C -->|"J"| G["buildConstant(long)"]
        C -->|"D"| H["buildConstant(double)"]
        C -->|"Ljava/lang/String;"| I["createStringConstant"]
        C -->|"Ljava/lang/Class;"| J["createClassConstant"]
    end
```

The builder selects the most efficient constant instruction for each value type:
- Small integers (≤15) use `CONST_4` (1-byte instructions)
- Larger integers use `CONST_16` or `CONST` (multi-byte instructions)
- Floating point values with specific bit patterns may use `CONST_HIGH16`
- Reference types like strings and classes use specialized instructions (`CONST_STRING`, `CONST_CLASS`)

Sources: [simplify/src/main/java/org/cf/simplify/ConstantBuilder.java:32-218]()

## Examples of Constant Propagation

Let's examine several scenarios where Constant Propagation is applied:

### Basic Arithmetic Operations

```
# Before optimization
const/4 v0, 0x3      # v0 = 3
add-int/2addr v0, v0 # v0 = v0 + v0 (3 + 3 = 6)

# After constant propagation
const/4 v0, 0x6      # v0 = 6
```

### Array Access with Known Indices

```
# Before optimization 
const/4 v0, 0x1              # v0 = 1 (index)
new-array v1, v0, [I         # v1 = new int[1]
fill-array-data v1, :array   # Fill array with data
aget v2, v1, v0              # v2 = v1[1] (which is 7)

# After constant propagation
const/4 v2, 0x7              # v2 = 7

:array
.array-data 4
    0x7  # 7
.end array-data
```

### Static Field Access

```
# Before optimization
sget v0, Ljava/lang/Integer;->MAX_VALUE:I  # v0 = Integer.MAX_VALUE

# After constant propagation
const v0, 0x7fffffff  # v0 = 2147483647
```

Sources:
- [simplify/src/test/java/org/cf/simplify/strategy/ConstantPropagationStrategyTest.java:86-157]()
- [simplify/src/test/java/org/cf/simplify/strategy/PeepholeStrategyTest.java:57-107]()

## Integration with Optimization Pipeline

Constant Propagation is one of several complementary strategies in the Simplify optimizer:

| Strategy | Purpose | Interaction with Constant Propagation |
|----------|---------|--------------------------------------|
| ConstantPropagationStrategy | Replace operations with their constant results | Enables Dead Removal by making code paths constant |
| DeadRemovalStrategy | Remove unused code and operations | Removes code made unreachable by Constant Propagation |
| PeepholeStrategy | Apply small, localized optimizations | Applies additional optimizations to constants |
| UnreflectionStrategy | Replace reflection with direct calls | May create new constant opportunities |

The optimizer applies these strategies iteratively until no more changes are detected:

```mermaid
flowchart LR
    Start --> Loop
    
    subgraph Loop["Optimization Loop"]
        direction TB
        A["Apply ConstantPropagation"] --> B["Apply DeadRemoval"]
        B --> C["Apply PeepholeStrategy"]
        C --> D["Apply UnreflectionStrategy"]
        D --> E{Changes?}
        E -->|Yes| A
        E -->|No| Exit
    end
    
    Loop --> End
```

Sources: [simplify/src/main/java/org/cf/simplify/Optimizer.java:100-117]()

## Limitations and Edge Cases

### Unknown Values

Constant propagation cannot be applied when the value of a register is unknown or may vary at compile time:

```
# Cannot be optimized due to unknown input
if-eqz p0, :label_a
const/4 v0, 0x1
goto :label_b
:label_a
const/4 v0, 0x2
:label_b
add-int/2addr v0, v0  # v0 could be 1 or 2, not constant
```

### Side Effects

Operations with side effects cannot be fully optimized even if their results are constant:

```
# Has side effect of reading system time, cannot be removed
invoke-static {}, Ljava/lang/System;->currentTimeMillis()J
move-result-wide v0
```

### Register Constraints

Different constant types have different instruction formats and register constraints:

```
# 4-bit literals can only use registers v0-v15
const/4 v15, 0x7    # OK
const/4 v16, 0x7    # Not valid, requires const/16 instead

# Wide constants (long/double) require consecutive registers
const-wide v2, 0x1234567890L  # Uses v2 and v3
```

Sources:
- [simplify/src/test/java/org/cf/simplify/strategy/ConstantPropagationStrategyTest.java:186-244]()
- [simplify/src/test/java/org/cf/smalivm/opcode/IfOpTest.java:295-304]()

## Conclusion

Constant Propagation is a foundational optimization in the Simplify project that identifies and replaces computations with their constant results. By working in concert with other optimization strategies, it significantly reduces code size and complexity, which is particularly valuable when dealing with obfuscated Android applications.

The strategy leverages SmaliVM's ability to simulate execution and track register values, making it possible to determine constant values even across complex code paths. This enables optimizations that would be difficult or impossible with static analysis alone.

Sources:
- [simplify/src/main/java/org/cf/simplify/strategy/ConstantPropagationStrategy.java]()
- [simplify/src/main/java/org/cf/simplify/ConstantBuilder.java]()
- [simplify/src/main/java/org/cf/simplify/Optimizer.java]()

---


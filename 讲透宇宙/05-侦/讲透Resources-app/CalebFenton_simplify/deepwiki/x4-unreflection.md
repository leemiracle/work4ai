<!-- source: DeepWiki mcp.deepwiki.com · repo CalebFenton/simplify · extra page Unreflection · fetched 2026-11-16 -->

# Unreflection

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



## Purpose and Overview

Unreflection is an optimization strategy in the Simplify framework that transforms Java reflection API calls into direct method invocations and field accesses. Java reflection enables runtime inspection and manipulation of classes, methods, and fields, but introduces performance overhead and makes code more difficult to analyze. The unreflection process reverses this, replacing reflection calls with their direct equivalents.

This strategy specifically targets two primary reflection operations:
- `Method.invoke(Object, Object[])` - Converting these to direct method calls
- `Field.get(Object)` - Converting these to direct field access operations

By performing these transformations, the Unreflection strategy:
- Improves runtime performance by eliminating reflection overhead
- Enhances code readability by removing reflection indirection
- Enables additional optimizations that can operate on direct calls
- Assists in deobfuscation by revealing the actual methods and fields being accessed

Sources:
- [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java:36-56]()
- [simplify/src/main/java/org/cf/simplify/Optimizer.java:52-62]()

## Unreflection in the Optimization Pipeline

The Unreflection strategy is part of Simplify's optimization framework. Unlike other optimization strategies that can operate multiple times on the same code, Unreflection is classified as a "reexecute strategy." This means that after applying unreflection transformations, the method must be re-executed to ensure semantic correctness, particularly for operations that depend on previously reflective calls.

**Unreflection in the Optimizer Pipeline**
```mermaid
flowchart TD
    A["Input DEX/APK"] --> B["SmaliVM"]
    B --> C["ExecutionGraph"]
    C --> D["Optimizer"]
    
    subgraph "Optimization Strategies"
        E["Reoptimize Strategies"] --- F["DeadRemovalStrategy"]
        E --- G["ConstantPropagationStrategy"]
        E --- H["PeepholeStrategy"]
        I["Reexecute Strategies"] --- J["UnreflectionStrategy"]
    end
    
    D --> E
    D --> I
    J --> K["Re-execute Method"]
    
    F --> L["Optimized DEX"]
    G --> L
    H --> L
    K --> L
```

Sources:
- [simplify/src/main/java/org/cf/simplify/Optimizer.java:44-62]()
- [simplify/src/main/java/org/cf/simplify/Optimizer.java:100-118]()

## Method Unreflection

Method unreflection transforms `Method.invoke(Object, Object[])` calls into direct method invocations. This is one of the most complex transformations in the Simplify framework due to the need to handle parameter extraction, register allocation, and various method types.

### Method Unreflection Process

**Method Unreflection Transformation**
```mermaid
flowchart TD
    A["Method.invoke(targetObj, paramArray)"] --> B["Extract Method Information"]
    B --> C{"Method Type?"}
    C -->|"Static"| D["INVOKE_STATIC"]
    C -->|"Private/Constructor"| E["INVOKE_DIRECT"]
    C -->|"Virtual"| F["INVOKE_VIRTUAL"]
    C -->|"Interface"| G["INVOKE_INTERFACE"]
    
    D & E & F & G --> H["Extract Parameters from Array"]
    H --> I["Build Direct Method Call"]
    I --> J["Replace Original Instructions"]
```

1. **Detection**: The strategy identifies `Method.invoke()` calls by matching method signatures
2. **Extraction**: It extracts the Method object, target instance, and parameter array
3. **Analysis**: It determines method characteristics (static, private, interface, etc.)
4. **Parameter Unpacking**: It extracts each parameter from the Object[] array and applies necessary type checks
5. **Instruction Generation**: It creates appropriate invoke instructions based on method type
6. **Replacement**: It replaces the reflection code with direct method invocation

### Parameter Handling

One of the most challenging aspects of method unreflection is correctly extracting parameters from the Object array and placing them in the right registers. The strategy:

1. Allocates registers for parameters
2. Creates instructions to extract each parameter from the array
3. Adds type checking instructions (CHECK_CAST) as needed
4. Uses range instructions (INVOKE_*/RANGE) for methods with many parameters

### Register Management

Method unreflection often requires careful register management:
- The strategy checks for available registers
- It may add registers to the method implementation if needed
- For methods with many parameters, it ensures registers are contiguous for range instructions

Sources:
- [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java:134-255]()
- [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java:299-321]()
- [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java:497-520]()

## Field Unreflection

Field unreflection transforms `Field.get(Object)` calls into direct field access operations. This transformation is generally simpler than method unreflection but still requires careful type handling.

**Field Unreflection Transformation**
```mermaid
flowchart TD
    A["Field.get(targetObj)"] --> B["Extract Field Information"]
    B --> C{"Field Type?"}
    C -->|"Static"| D["SGET Variants"]
    C -->|"Instance"| E["IGET Variants"]
    
    D & E --> F{"Primitive Type?"}
    F -->|"boolean"| G["*GET_BOOLEAN"]
    F -->|"byte"| H["*GET_BYTE"]
    F -->|"char"| I["*GET_CHAR"]
    F -->|"short"| J["*GET_SHORT"]
    F -->|"int"| K["*GET"]
    F -->|"long/double"| L["*GET_WIDE"]
    F -->|"Object"| M["*GET_OBJECT"]
    
    G & H & I & J & K & L & M --> N["Replace Original Instructions"]
```

### Field Unreflection Process

1. **Detection**: The strategy identifies `Field.get()` calls
2. **Extraction**: It extracts the Field object and target instance
3. **Analysis**: It determines field characteristics (static or instance, type)
4. **Opcode Selection**: It selects the appropriate GET opcode based on field type
5. **Replacement**: It replaces the reflection code with direct field access

### Type Handling

Field unreflection requires selecting the appropriate opcode based on the field's type:
- For primitive types, it uses type-specific opcodes (SGET_BOOLEAN, IGET_BYTE, etc.)
- For object types, it uses SGET_OBJECT or IGET_OBJECT
- For wide types (long, double), it uses SGET_WIDE or IGET_WIDE

Sources:
- [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java:58-99]()
- [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java:257-297]()
- [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java:346-401]()
- [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java:475-494]()

## Unreflection Implementation Details

The `UnreflectionStrategy` class implements the `OptimizationStrategy` interface and is responsible for all unreflection operations in the Simplify framework.

**Key Components and Interactions**
```mermaid
classDiagram
    class OptimizationStrategy {
        <<interface>>
        +perform() boolean
        +getOptimizationCounts() Map~String,Integer~
    }
    
    class UnreflectionStrategy {
        -ExecutionGraphManipulator manipulator
        -int unreflectedMethodCount
        -int unreflectedFieldCount
        +boolean perform()
        -replaceMethodInvoke()
        -replaceFieldGet()
        -buildMethodInvokeReplacement() List~BuilderInstruction~
        -buildFieldGetReplacement() BuilderInstruction
        -canReplaceMethodInvoke() boolean
        -canReplaceFieldGet() boolean
    }
    
    class ExecutionGraphManipulator {
        +replaceInstruction()
        +removeInstruction()
        +getRegisterConsensusValue()
        +getDexBuilder()
    }
    
    class ConstantBuilder {
        +buildConstant()
    }
    
    OptimizationStrategy <|-- UnreflectionStrategy
    UnreflectionStrategy --> ExecutionGraphManipulator
    UnreflectionStrategy --> ConstantBuilder
```

### Key Methods

- `perform()`: Entry point that orchestrates the unreflection process
- `canReplaceMethodInvoke()`: Determines if a Method.invoke() call can be unreflected
- `canReplaceFieldGet()`: Determines if a Field.get() call can be unreflected
- `buildMethodInvokeReplacement()`: Builds replacement instructions for method invocation
- `buildFieldGetReplacement()`: Builds replacement instructions for field access
- `replaceMethodInvoke()`: Handles the process of replacing method invocation calls
- `replaceFieldGet()`: Handles the process of replacing field access calls

### Constants and Signatures

The strategy identifies reflection calls by looking for specific method signatures:
- `METHOD_INVOKE_SIGNATURE`: "Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;"
- `FIELD_GET_SIGNATURE`: "Ljava/lang/reflect/Field;->get(Ljava/lang/Object;)Ljava/lang/Object;"

### Integration with ExecutionGraphManipulator

The UnreflectionStrategy uses the ExecutionGraphManipulator to:
- Examine the current state of the execution graph
- Identify reflection calls
- Build replacement instructions
- Replace the original instructions with direct access instructions

Sources:
- [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java:36-56]()
- [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java:112-132]()
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:183-199]()

## Limitations and Edge Cases

While the Unreflection strategy is powerful, it has several limitations:

1. **Unknown Method/Field Objects**: If the Method or Field object is not known at optimization time (e.g., it's an UnknownValue), the reflection call cannot be unreflected.

2. **Access Restrictions**: Unreflection respects access modifiers. If a method or field is not accessible from the current context, unreflection might not be applied.

3. **Complex Parameter Handling**: Methods with complex parameter types or large numbers of parameters may require special handling or might not be fully optimized.

4. **Move-Result Requirements**: For field access, the unreflection process requires detecting the move-result instruction that captures the field value.

5. **Register Constraints**: In some cases, register constraints might limit the ability to fully unreflect a method call, especially for methods with many parameters.

Sources:
- [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java:299-332]()
- [simplify/src/test/java/org/cf/simplify/strategy/UnreflectionStrategyTest.java:177-176]()

## Usage and Examples

The Unreflection strategy is automatically applied as part of the Simplify optimization process. It doesn't require explicit configuration, though it can be disabled if needed.

### Example: Method Unreflection

Before unreflection:
```smali
# Get method object
invoke-virtual {v0, v1}, Ljava/lang/Class;->getDeclaredMethod(Ljava/lang/String;[Ljava/lang/Class;)Ljava/lang/reflect/Method;
move-result-object v0

# Invoke method via reflection
invoke-virtual {v0, v1, v2}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;
move-result-object v0
```

After unreflection:
```smali
# Get method object
invoke-virtual {v0, v1}, Ljava/lang/Class;->getDeclaredMethod(Ljava/lang/String;[Ljava/lang/Class;)Ljava/lang/reflect/Method;
move-result-object v0

# Direct method call (replacing reflection)
invoke-virtual {v1, v3, v4}, Lcom/example/SomeClass;->someMethod(ILjava/lang/String;)Ljava/lang/Object;
move-result-object v0
```

### Example: Field Unreflection

Before unreflection:
```smali
# Get field object
invoke-virtual {v0, v1}, Ljava/lang/Class;->getDeclaredField(Ljava/lang/String;)Ljava/lang/reflect/Field;
move-result-object v0

# Get field value via reflection
invoke-virtual {v0, v1}, Ljava/lang/reflect/Field;->get(Ljava/lang/Object;)Ljava/lang/Object;
move-result-object v0
```

After unreflection:
```smali
# Get field object
invoke-virtual {v0, v1}, Ljava/lang/Class;->getDeclaredField(Ljava/lang/String;)Ljava/lang/reflect/Field;
move-result-object v0

# Direct field access (replacing reflection)
iget-object v0, v1, Lcom/example/SomeClass;->someField:Ljava/lang/Object;
```

Sources:
- [simplify/src/test/java/org/cf/simplify/strategy/UnreflectionStrategyTest.java:84-106]()
- [simplify/src/test/java/org/cf/simplify/strategy/UnreflectionStrategyTest.java:277-332]()

## Summary

The Unreflection strategy is a powerful optimization in the Simplify framework that transforms Java reflection calls into direct method and field access operations. This transformation not only improves runtime performance but also enhances code readability and enables further optimizations. By carefully analyzing reflection patterns and generating appropriate direct access instructions, the UnreflectionStrategy effectively reverses the reflection process, resulting in cleaner, more efficient code.

Sources:
- [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java]()
- [simplify/src/main/java/org/cf/simplify/Optimizer.java:52-62]()

---


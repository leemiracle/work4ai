<!-- source: DeepWiki mcp.deepwiki.com · repo CalebFenton/simplify · page 2 SmaliVM Core · fetched 2026-11-16 -->

# SmaliVM Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demoapp/src/main/java/org/cf/demoapp/Main.java](demoapp/src/main/java/org/cf/demoapp/Main.java)
- [smalivm/src/main/java/org/cf/smalivm/MethodExecutor.java](smalivm/src/main/java/org/cf/smalivm/MethodExecutor.java)
- [smalivm/src/main/java/org/cf/smalivm/MethodReflector.java](smalivm/src/main/java/org/cf/smalivm/MethodReflector.java)
- [smalivm/src/main/java/org/cf/smalivm/NodeExecutor.java](smalivm/src/main/java/org/cf/smalivm/NodeExecutor.java)
- [smalivm/src/main/java/org/cf/smalivm/VirtualMachine.java](smalivm/src/main/java/org/cf/smalivm/VirtualMachine.java)
- [smalivm/src/main/java/org/cf/smalivm/context/BaseState.java](smalivm/src/main/java/org/cf/smalivm/context/BaseState.java)
- [smalivm/src/main/java/org/cf/smalivm/context/ClassState.java](smalivm/src/main/java/org/cf/smalivm/context/ClassState.java)
- [smalivm/src/main/java/org/cf/smalivm/context/ExecutionContext.java](smalivm/src/main/java/org/cf/smalivm/context/ExecutionContext.java)
- [smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java](smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java)
- [smalivm/src/main/java/org/cf/smalivm/context/Heap.java](smalivm/src/main/java/org/cf/smalivm/context/Heap.java)
- [smalivm/src/main/java/org/cf/smalivm/context/MethodState.java](smalivm/src/main/java/org/cf/smalivm/context/MethodState.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java)
- [smalivm/src/test/java/org/cf/smalivm/VMTester.java](smalivm/src/test/java/org/cf/smalivm/VMTester.java)

</details>



SmaliVM is the virtual machine component at the heart of the Simplify project that executes Dalvik bytecode for Android applications. Unlike the Android Runtime (ART) or Dalvik VM, SmaliVM doesn't require a complete Android environment, making it ideal for static analysis, optimization, and deobfuscation of Android applications. This page covers the core architecture and components of SmaliVM, how methods are executed, and how state is managed during execution.

For information about how SmaliVM is used for optimization, see [Simplify Optimizer](#3). For details on the execution model and state management, see [Execution Model](#2.1) and [State Management](#2.2).

## Architecture Overview

SmaliVM uses a graph-based execution model that tracks all possible execution paths for a method. It creates a sandboxed environment for executing Dalvik bytecode safely by simulating method execution rather than actually running potentially dangerous code.

```mermaid
graph TD
    subgraph "SmaliVM Core"
        VM["VirtualMachine"] --> EG["ExecutionGraph"]
        VM --> CM["ClassManager"]
        VM --> MEF["MethodExecutorFactory"]
        
        MEF --> ME["MethodExecutor"]
        ME --> NE["NodeExecutor"]
        
        EG --> EN["ExecutionNode"]
        EN --> OP["Op"]
        
        subgraph "Context & State"
            EC["ExecutionContext"]
            MS["MethodState"]
            CS["ClassState"]
            HP["Heap"]
            HI["HeapItem"]
            
            EC --> MS
            EC --> CS
            EC --> HP
            MS --> HI
            CS --> HI
            HP --> HI
        end
        
        VM --> EC
        ME --> EC
        NE --> EN
    end
    
    subgraph "Configuration"
        CF["Configuration"]
        SC["safe_classes.cfg"]
        SM["safe_methods.cfg"]
        IC["immutable_classes.cfg"]
        
        CF --> SC
        CF --> SM
        CF --> IC
    end
    
    VM --> CF
```

Sources: [smalivm/src/main/java/org/cf/smalivm/VirtualMachine.java:17-41](), [smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java:24-67](), [smalivm/src/main/java/org/cf/smalivm/MethodExecutor.java:15-31]()

## Execution Process

The execution process in SmaliVM involves building an ExecutionGraph that represents all possible execution paths for a method, and then traversing this graph to simulate the behavior of the method.

```mermaid
sequenceDiagram
    participant Client
    participant VM as "VirtualMachine"
    participant MEF as "MethodExecutorFactory"
    participant ME as "MethodExecutor"
    participant NE as "NodeExecutor"
    participant EG as "ExecutionGraph"
    participant EN as "ExecutionNode"
    participant Op as "Op (Instructions)"
    participant EC as "ExecutionContext"
    
    Client->>VM: execute(methodSignature)
    VM->>VM: spawnRootContext(method)
    VM->>EG: new ExecutionGraph(vm, method)
    VM->>MEF: build(context, callerContext)
    MEF->>ME: new MethodExecutor(...)
    VM->>ME: execute()
    
    loop Until stack is empty
        ME->>ME: getCurrentNode()
        ME->>NE: execute(node)
        NE->>EN: execute()
        EN->>Op: execute(node, context)
        Op->>EC: update state
        EN->>EN: setChildLocations()
        NE->>EN: spawnChildren()
        NE->>NE: spawnExceptionChildren()
        ME->>ME: stack.addAll(node.getChildren())
    end
    
    VM->>VM: collapseMultiverse(method, graph, callerContext, params)
    VM-->>Client: return executionGraph
```

Sources: [smalivm/src/main/java/org/cf/smalivm/VirtualMachine.java:43-87](), [smalivm/src/main/java/org/cf/smalivm/MethodExecutor.java:36-46](), [smalivm/src/main/java/org/cf/smalivm/NodeExecutor.java:71-108]()

## Key Components

### VirtualMachine

The `VirtualMachine` class is the central component of SmaliVM. It manages class loading, method execution, and context creation. It serves as the entry point for executing methods and analyzing their behavior.

Key responsibilities:
- Creating execution contexts for methods
- Managing the execution of methods via MethodExecutor
- Maintaining the ClassManager for loading and accessing classes
- Providing access to configuration settings for safety and optimization
- Collapsing the "multiverse" of execution paths after method execution

```java
// Execute a method by signature
ExecutionGraph graph = vm.execute("Lcom/example/MyClass;->myMethod()V");

// Execute with specific parameters
ExecutionContext context = vm.spawnRootContext(methodSignature);
MethodState state = context.getMethodState();
state.assignParameter(paramRegister, value, type);
ExecutionGraph graph = vm.execute(context);
```

Sources: [smalivm/src/main/java/org/cf/smalivm/VirtualMachine.java:17-41](), [smalivm/src/main/java/org/cf/smalivm/VirtualMachine.java:43-87](), [demoapp/src/main/java/org/cf/demoapp/Main.java:38-74]()

### ExecutionGraph

The `ExecutionGraph` represents all possible execution paths for a method. It contains nodes for each instruction in the method and tracks their state changes. This graph-based approach allows SmaliVM to analyze all possible execution paths, including branches due to conditionals, loops, and exception handling.

Key features:
- Maintains a collection of ExecutionNodes for each instruction address
- Tracks the state of registers and class fields at each execution point
- Provides methods to analyze execution paths and determine consensus values
- Supports querying for consensus values across multiple execution paths
- Identifies terminating addresses (return points) in the execution

```java
// Get consensus return value from all execution paths
HeapItem consensus = graph.getTerminatingRegisterConsensus(MethodState.ReturnRegister);

// Check if an address was reached during execution
boolean wasReached = graph.wasAddressReached(address);

// Get field value across all execution paths
HeapItem fieldConsensus = graph.getTerminatingFieldConsensus(virtualField);
```

Sources: [smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java:24-67](), [smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java:186-467](), [smalivm/src/main/java/org/cf/smalivm/VMTester.java:254-255]()

### MethodExecutor and NodeExecutor

The `MethodExecutor` orchestrates the execution of a method by maintaining a stack of `ExecutionNode` instances to be processed. Each node represents a specific instruction at a specific execution state. The `NodeExecutor` is responsible for executing individual nodes and managing node transitions based on execution outcomes.

Key responsibilities:
- MethodExecutor maintains a stack of nodes to be executed
- NodeExecutor executes individual instructions (Ops)
- Handles exception propagation during execution
- Manages branching and child node creation

```java
// MethodExecutor execution loop
while (!isFinished()) {
    step();
}

// NodeExecutor execution process
node.execute();
spawnChildren(graph, node);
spawnExceptionChildren(graph, node, exceptionResolver);
```

Sources: [smalivm/src/main/java/org/cf/smalivm/MethodExecutor.java:15-31](), [smalivm/src/main/java/org/cf/smalivm/MethodExecutor.java:36-46](), [smalivm/src/main/java/org/cf/smalivm/NodeExecutor.java:71-108]()

### Context and State Management

SmaliVM uses a hierarchical state model to track the execution state at different levels:

```mermaid
classDiagram
    ExecutionContext --> MethodState
    ExecutionContext --> ClassState
    ExecutionContext --> Heap
    BaseState <|-- MethodState
    BaseState <|-- ClassState
    MethodState --> HeapItem
    ClassState --> HeapItem
    Heap --> HeapItem
    
    class ExecutionContext {
        +VirtualMachine vm
        +VirtualMethod method
        +Map~VirtualType, ClassStatus~ classToStatus
        +Heap heap
        +MethodState mState
        +ExecutionContext parent
        +getMethodState()
        +peekClassState(VirtualType)
        +staticallyInitializeClassIfNecessary(VirtualType)
        +spawnChild()
    }
    
    class BaseState {
        +int registerCount
        +TIntSet registersAssigned
        +TIntSet registersRead
        +ExecutionContext context
        +assignRegister()
        +peekRegister()
        +pokeRegister()
        +readRegister()
    }
    
    class MethodState {
        +int parameterCount
        +int parameterSize
        +TIntSet mutableParameters
        +assignParameter()
        +assignResultRegister()
        +assignReturnRegister()
        +getParameterStart()
    }
    
    class ClassState {
        +VirtualType virtualClass
        +assignField()
        +peekField()
        +pokeField()
        +updateIdentities()
    }
    
    class Heap {
        +Map~String, HeapItem~ keyToHeapItem
        +Cloner cloner
        +Heap parent
        +get(String)
        +set(String, HeapItem)
        +update(String, HeapItem)
    }
    
    class HeapItem {
        +Object value
        +String type
        +isUnknown()
        +isPrimitive()
        +valueIdentity()
    }
```

Sources: [smalivm/src/main/java/org/cf/smalivm/context/ExecutionContext.java:22-70](), [smalivm/src/main/java/org/cf/smalivm/context/MethodState.java:14-55](), [smalivm/src/main/java/org/cf/smalivm/context/ClassState.java:10-46](), [smalivm/src/main/java/org/cf/smalivm/context/Heap.java:13-45](), [smalivm/src/main/java/org/cf/smalivm/context/BaseState.java:9-39]()

The state management system allows SmaliVM to:
1. Track method local variables and parameters (`MethodState`)
2. Manage class static and instance fields (`ClassState`)
3. Maintain object references and values in the virtual heap (`Heap`)
4. Preserve parent-child relationships between execution contexts

Each context has its own state, but can access parent state when needed. This allows for efficient state propagation and cloning only when necessary.

## Method Invocation Process

Method invocation is one of the most complex operations in SmaliVM. The `InvokeOp` class handles the execution of method calls, including different invocation types (virtual, static, direct, etc.), parameter passing, and result handling.

```mermaid
flowchart TD
    start["InvokeOp.execute()"] --> m_check{"Is it Object.<init>()V\nor Array.clone()?"}
    m_check -->|"Yes"| special_case["Handle special case"]
    m_check -->|"No"| analyze["Analyze parameter types"]
    
    analyze --> resolve["Resolve target method\n(for virtual invokes)"]
    
    resolve --> safety_check{"Is method safe or\nemulatable?"}
    safety_check -->|"Yes"| args_known{"All arguments\nknown?"}
    safety_check -->|"No"| framework_check{"Is unsafe\nframework method?"}
    
    args_known -->|"Yes"| execute_non_local["Execute via reflection\nor emulation"]
    args_known -->|"No"| assume_unknown["Assume maximum\nambiguity"]
    
    framework_check -->|"Yes"| assume_unknown
    framework_check -->|"No"| has_impl{"Has\nimplementation?"}
    
    has_impl -->|"Yes"| execute_local["Execute locally\nvia ExecutionGraph"]
    has_impl -->|"No"| assume_unknown
    
    execute_local --> finishLocal["Update caller state\nwith execution results"]
    execute_non_local --> finishNonLocal["Update caller state\nwith emulation results"]
    
    finishLocal --> end
    finishNonLocal --> end
    assume_unknown --> end
    special_case --> end
```

Sources: [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java:52-144](), [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java:428-445](), [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java:475-522]()

SmaliVM provides three ways to handle method invocation:

1. **Local Execution**: For methods with available implementation, SmaliVM executes them by building a new ExecutionGraph.
2. **Reflection**: Safe methods (defined in `safe_methods.cfg`) can be executed using Java's reflection mechanism.
3. **Emulation**: Some methods, particularly Android framework methods, are emulated with custom implementations.

When a method cannot be safely executed or emulated, SmaliVM assumes maximum ambiguity, making return values and modified parameters unknown.

## Safety Mechanisms

SmaliVM implements several safety mechanisms to prevent the execution of potentially harmful code:

1. **Configuration Files**: 
   - `safe_classes.cfg`: Classes that can be safely executed via reflection
   - `safe_methods.cfg`: Methods that can be safely executed via reflection
   - `immutable_classes.cfg`: Classes whose instances cannot be modified

2. **Method Execution Control**:
   - Framework methods that are not explicitly marked as safe are not executed
   - Methods that would cause side effects outside the VM are not executed
   - Native methods without implementations are not executed

3. **State Isolation**:
   - Each execution context has isolated state
   - Changes to mutable objects are tracked and propagated only when necessary

```java
// Safety check before executing a method
if (vm.getConfiguration().isSafe(targetSignature) || MethodEmulator.canEmulate(targetSignature)) {
    // Execute via reflection or emulation
} else if (classManager.isFrameworkClass(targetMethod.getDefiningClass()) &&
        !classManager.isSafeFrameworkClass(targetMethod.getDefiningClass())) {
    // Don't execute unsafe framework methods
}
```

Sources: [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java:95-117](), [smalivm/src/main/java/org/cf/smalivm/MethodReflector.java:34-50]()

## Usage Example

The following example demonstrates how to use SmaliVM to execute a method and analyze its results:

```java
// Initialize the VM
VirtualMachineFactory vmFactory = new VirtualMachineFactory();
VirtualMachine vm = vmFactory.build("path/to/dex/files");

// Execute a method with a specific parameter
String methodSignature = "Lcom/example/MyClass;->calculate(I)I";
ExecutionContext context = vm.spawnRootContext(methodSignature);
MethodState mState = context.getMethodState();
mState.assignParameter(mState.getParameterStart() + 1, 42, "I");
ExecutionGraph graph = vm.execute(context);

// Get the return value
HeapItem result = graph.getTerminatingRegisterConsensus(MethodState.ReturnRegister);
System.out.println("Method returned: " + result);

// Execute with unknown parameters (explores all paths)
ExecutionGraph graph2 = vm.execute(methodSignature);
HeapItem result2 = graph2.getTerminatingRegisterConsensus(MethodState.ReturnRegister);
System.out.println("With unknown parameters, method returns: " + result2);
```

Sources: [demoapp/src/main/java/org/cf/demoapp/Main.java:18-23](), [demoapp/src/main/java/org/cf/demoapp/Main.java:38-51](), [demoapp/src/main/java/org/cf/demoapp/Main.java:53-64]()

## Integration with Simplify

SmaliVM is a core component of the Simplify project, providing the execution engine that powers code analysis and optimization. The execution graphs and state information generated by SmaliVM are used by Simplify's optimization strategies to perform transformations such as:

1. Constant propagation - replacing variables with their constant values
2. Dead code removal - eliminating unreachable or unused code
3. Unreflection - converting reflection calls to direct method calls
4. Peephole optimizations - applying small-scale code pattern optimizations

For more details on how Simplify uses SmaliVM for optimization, see [Simplify Optimizer](#3) and [Optimization Strategies](#3.2).

Sources: [smalivm/src/main/java/org/cf/smalivm/VirtualMachine.java:17-41](), [smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java:24-67]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo CalebFenton/simplify · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [LICENSE.COMMERCIAL](LICENSE.COMMERCIAL)
- [LICENSE.GPL](LICENSE.GPL)
- [README.md](README.md)
- [build.gradle](build.gradle)
- [demoapp/build.gradle](demoapp/build.gradle)
- [gradle.properties](gradle.properties)
- [ideas.txt](ideas.txt)
- [sdbg/build.gradle](sdbg/build.gradle)
- [sdbg/resources/Test.smali](sdbg/resources/Test.smali)
- [simplify/build.gradle](simplify/build.gradle)
- [smalivm/build.gradle](smalivm/build.gradle)
- [smalivm/src/main/java/org/cf/smalivm/MethodExecutorFactory.java](smalivm/src/main/java/org/cf/smalivm/MethodExecutorFactory.java)
- [smalivm/src/main/java/org/cf/smalivm/NonInteractiveMethodExecutor.java](smalivm/src/main/java/org/cf/smalivm/NonInteractiveMethodExecutor.java)

</details>



Simplify is a generic Android deobfuscator tool that optimizes and simplifies Dalvik bytecode to make it more human-readable. It works by virtually executing compiled Android applications without requiring a full Android environment, analyzing their behavior, and then applying optimization strategies to produce simplified, deobfuscated code.

## Purpose and Capabilities

Simplify's primary goal is to deobfuscate Android applications (DEX or APK files) by analyzing and simplifying their bytecode. Unlike most deobfuscators that target specific obfuscation techniques, Simplify takes a generic approach by executing the code in a virtual environment and optimizing based on actual behavior.

Key capabilities include:
- Virtual execution of Dalvik bytecode 
- Multiple optimization strategies (constant propagation, dead code removal, etc.)
- Handling of ambiguous values and execution paths
- Conversion of reflection calls to direct method calls
- Decryption of encrypted strings

For detailed installation and usage instructions, see [Getting Started](#1.2).

Sources: [README.md:5-107]()

## Project Components

The Simplify project consists of four main components:

1. **SmaliVM**: A virtual machine capable of executing Dalvik bytecode. It creates execution graphs that capture all possible execution paths through a method.

2. **Simplify**: The optimizer component that applies various strategies to the execution graphs produced by SmaliVM to simplify and deobfuscate code.

3. **DemoApp**: Examples and utilities demonstrating how to use SmaliVM programmatically.

4. **SDBG**: A debugger for stepping through and analyzing Smali code.

For more detailed information about the SmaliVM component, see [SmaliVM Core](#2).

Sources: [README.md:21-25](), [build.gradle:50-59]()

## System Architecture

### Core Components Diagram

```mermaid
flowchart TD
    subgraph "Simplify Project"
        simJar["simplify.jar"]
        launcher["Launcher"]
        smaliVM["SmaliVM"]
        optimizer["Optimizer"]
        
        simJar --> launcher
        launcher --> smaliVM
        launcher --> optimizer
        
        subgraph "SmaliVM Components"
            vm["VirtualMachine"]
            classManager["ClassManager"]
            execGraph["ExecutionGraph"]
            methodExec["MethodExecutor"]
            
            smaliVM --> vm
            vm --> classManager
            vm --> execGraph
            vm --> methodExec
        end
        
        subgraph "Optimizer Components"
            strategies["Optimization Strategies"]
            graphManip["ExecutionGraphManipulator"]
            
            optimizer --> strategies
            strategies --> graphManip
            graphManip --> execGraph
        end
        
        subgraph "Configuration"
            config["Configuration Files"]
            safeClasses["safe_classes.cfg"]
            safeMethods["safe_methods.cfg"]
            immutableClasses["immutable_classes.cfg"]
            
            config --> safeClasses
            config --> safeMethods
            config --> immutableClasses
            classManager --> config
        end
    end
    
    dex["Input: DEX/APK Files"] --> launcher
    optimizer --> optimizedDex["Output: Optimized DEX"]
```

Sources: [README.md:19-25](), [simplify/build.gradle:12-13](), [smalivm/build.gradle:11-34](), [smalivm/src/main/java/org/cf/smalivm/MethodExecutorFactory.java:8-91]()

### Execution and Optimization Flow

```mermaid
sequenceDiagram
    actor User
    participant Main as "Main class"
    participant Launcher as "Launcher"
    participant VM as "VirtualMachine"
    participant MethodExecutor as "MethodExecutor"
    participant ExecutionGraph as "ExecutionGraph"
    participant Optimizer as "Optimizer"
    
    User->>Main: java -jar simplify.jar input.apk [options]
    Main->>Launcher: run(args)
    Launcher->>Launcher: collectTargetMethods()
    
    loop For each target method
        Launcher->>VM: build
        VM->>ExecutionGraph: create
        Launcher->>VM: execute(method)
        VM->>MethodExecutor: create via factory
        MethodExecutor->>ExecutionGraph: build and traverse
        ExecutionGraph-->>MethodExecutor: execution results
        MethodExecutor-->>VM: execution completed
        VM-->>Launcher: return graph
        
        Launcher->>Optimizer: new Optimizer(graph, ...)
        Launcher->>Optimizer: simplify(maxPasses)
        
        loop For each optimization pass
            Optimizer->>Optimizer: applyConstantPropagation()
            Optimizer->>Optimizer: applyDeadCodeRemoval()
            Optimizer->>Optimizer: applyUnreflection()
            Optimizer->>Optimizer: applyPeepholeOptimizations()
        end
        
        Optimizer-->>Launcher: optimized method
    end
    
    Launcher->>Launcher: writeDexFile()
    Launcher-->>Main: status
    Main-->>User: Optimized DEX file
```

Sources: [README.md:106-146](), [smalivm/src/main/java/org/cf/smalivm/NonInteractiveMethodExecutor.java:15-113]()

## Key Concepts

### Virtual Execution

SmaliVM executes Dalvik bytecode by interpreting the instructions and maintaining a virtual state. This includes:

1. **ExecutionGraph**: Represents all possible execution paths through a method
2. **ExecutionNode**: A node in the graph representing a specific instruction
3. **ExecutionContext**: Maintains the state during execution (registers, heap, etc.)
4. **MethodExecutor**: Responsible for traversing the execution graph and executing instructions

Virtual execution allows Simplify to understand code behavior without actually running the app, making it useful for security analysis and deobfuscation.

Sources: [smalivm/src/main/java/org/cf/smalivm/MethodExecutorFactory.java:8-91](), [smalivm/src/main/java/org/cf/smalivm/NonInteractiveMethodExecutor.java:15-113]()

### Safety Mechanisms

SmaliVM includes safety mechanisms to prevent potentially harmful code execution:

- Configuration files define which classes and methods are safe to execute directly
- Methods deemed unsafe are emulated rather than executed
- Execution limits prevent infinite loops or excessive resource usage:
  - Maximum call depth
  - Maximum address visits
  - Maximum method visits
  - Maximum execution time

For more details on safety mechanisms, see [Safety Mechanisms](#2.3).

Sources: [smalivm/src/main/java/org/cf/smalivm/NonInteractiveMethodExecutor.java:25-33]()

## Optimization Strategies

Simplify employs several optimization strategies to simplify and deobfuscate code:

| Strategy | Description | Effect |
|----------|-------------|--------|
| Constant Propagation | Replaces ops with the constants they produce | Decrypts strings and simplifies arithmetic |
| Dead Code Removal | Removes code that has no effect on output | Eliminates unnecessary instructions |
| Unreflection | Converts reflection API calls to direct method calls | Makes code more readable and analyzable |
| Peephole Optimizations | Small-scale pattern-based optimizations | Various local improvements |

These strategies are applied repeatedly in passes until no further changes are possible, resulting in progressively simplified code.

For detailed information about optimization strategies, see [Optimization Strategies](#3.2).

Sources: [README.md:104-146]()

## Licensing

Simplify is available under a dual license:
- Commercial license for closed source projects
- GPL license for open source software

Users should choose the appropriate license based on their needs and follow its policies.

Sources: [README.md:227-232](), [LICENSE.COMMERCIAL:1-7](), [LICENSE.GPL:1-675]()

---


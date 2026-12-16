# Page: Overview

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

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [build.gradle](build.gradle)
- [demoapp/build.gradle](demoapp/build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [sdbg/build.gradle](sdbg/build.gradle)
- [sdbg/resources/Test.smali](sdbg/resources/Test.smali)
- [simplify/.gitignore](simplify/.gitignore)
- [simplify/build.gradle](simplify/build.gradle)
- [smalivm/build.gradle](smalivm/build.gradle)
- [smalivm/src/main/java/org/cf/smalivm/MethodExecutorFactory.java](smalivm/src/main/java/org/cf/smalivm/MethodExecutorFactory.java)
- [smalivm/src/main/java/org/cf/smalivm/NonInteractiveMethodExecutor.java](smalivm/src/main/java/org/cf/smalivm/NonInteractiveMethodExecutor.java)

</details>



This document describes the main modules of the Simplify project and how they are organized. It provides an overview of the project's organization, dependencies, and relationships between components. For information about how to use Simplify, see [Getting Started](#1.2).

## Project Overview

Simplify is organized as a Gradle multi-project build with four main modules that work together to provide Android application deobfuscation functionality:

```mermaid
graph TD
    subgraph "Simplify Project"
        A["Root Project"] --> B["smalivm"]
        A --> C["simplify"]
        A --> D["demoapp"]
        A --> E["sdbg"]
        
        C --> B
        D --> B
        E --> B
        
        B["smalivm"] --- BDesc["Core VM for executing<br>Dalvik bytecode"]
        C["simplify"] --- CDesc["Main optimization tool"]
        D["demoapp"] --- DDesc["Example application"]
        E["sdbg"] --- EDesc["Smali debugger"]
    end
```

Sources: [build.gradle](), [smalivm/build.gradle](), [simplify/build.gradle](), [demoapp/build.gradle](), [sdbg/build.gradle]()

## Module Details

### SmaliVM

The core of the project is the SmaliVM module, which provides a virtual machine for executing Dalvik bytecode without actually running it on a device. This enables analysis and optimization of Android applications.

**Key components:**
- Virtual machine for executing Dalvik bytecode
- Class manager for loading and managing classes
- Execution graph for representing method execution paths
- Method executor for executing methods

**Version:** 1.3.0

```mermaid
graph TD
    subgraph "SmaliVM Module"
        VM["VirtualMachine"] --> ClassMgr["ClassManager"]
        VM --> ExecGraph["ExecutionGraph"]
        VM --> MExecFactory["MethodExecutorFactory"]
        
        MExecFactory --> MExec["MethodExecutor"]
        MExecFactory --> NIMExec["NonInteractiveMethodExecutor"]
        
        ExecGraph --> ExecNode["ExecutionNode"]
        ExecNode --> Op["Op implementations"]
        
        ClassMgr --> VClass["VirtualClass"]
        VClass --> VMethod["VirtualMethod"]
        VClass --> VField["VirtualField"]
    end
```

Sources: [smalivm/build.gradle](), [smalivm/src/main/java/org/cf/smalivm/MethodExecutorFactory.java](), [smalivm/src/main/java/org/cf/smalivm/NonInteractiveMethodExecutor.java]()

### Simplify

The Simplify module is the main optimization tool that uses SmaliVM to analyze and optimize Android applications. It applies various optimization strategies to reduce code complexity and remove obfuscation.

**Key features:**
- Constant propagation
- Dead code removal
- Unreflection (converting reflection to direct calls)
- Peephole optimizations

**Main Class:** `org.cf.simplify.Main`

### DemoApp

A simple application that demonstrates the functionality of Simplify. It provides examples of how to use SmaliVM programmatically.

**Main Class:** `org.cf.demoapp.Main`
**Version:** 1.0.0

### SDBG

A Kotlin-based Smali debugger that allows interactive debugging of Smali bytecode. It uses SmaliVM to execute the code and provides a CLI interface for debugging.

**Main Class:** `org.cf.sdbg.Main`
**Version:** 0.1.0

## Dependencies

The project uses a variety of external libraries to support its functionality. Key dependencies are managed centrally in the root build.gradle file.

```mermaid
graph LR
    subgraph "Core Dependencies"
        A["smalivm"] --> B["dexlib2/smali/baksmali v2.4.0"]
        A --> C["Guava"]
        A --> D["Trove4J"]
        A --> E["SLF4J"]
        A --> F["commons-lang3"]
        A --> G["ASM"]
        A --> H["Android Framework Classes<br>(android-local.jar)"]
    end
    
    subgraph "Tool Dependencies"
        I["simplify"] --> A
        I --> J["Commons CLI"]
        I --> K["Logback"]
        
        L["sdbg"] --> A
        L --> M["Picocli"]
        L --> N["JLine3"]
        L --> O["Jansi"]
        
        P["demoapp"] --> A
    end
```

Sources: [build.gradle](), [smalivm/build.gradle](), [simplify/build.gradle](), [sdbg/build.gradle](), [demoapp/build.gradle]()

## Build System

Simplify uses Gradle as its build system, with a modular structure that allows each component to be built independently. The project includes:

- A root build.gradle file for common configurations
- Module-specific build.gradle files for module-specific configurations
- Gradle wrapper for consistent build environment

### Common Build Properties

| Property | Value | Description |
|----------|-------|-------------|
| Java Compatibility | 1.8 | Source and target compatibility |
| Group ID | org.cf | Maven group identifier |
| Test Framework | JUnit 5 | Used for all modules |
| Code Coverage | JaCoCo | Configured for CI |

Sources: [build.gradle](), [gradle/wrapper/gradle-wrapper.properties](), [gradle.properties]()

## Project Execution Flow

The following diagram illustrates how the different modules interact during execution:

```mermaid
sequenceDiagram
    participant User
    participant Simplify as "simplify Main"
    participant SmaliVM as "smalivm VirtualMachine"
    participant Optimizer as "Optimization Strategies"
    
    User->>Simplify: java -jar simplify.jar input.apk
    Simplify->>SmaliVM: build VirtualMachine
    Simplify->>Simplify: collectTargetMethods()
    
    loop For each target method
        Simplify->>SmaliVM: execute(method)
        SmaliVM-->>Simplify: ExecutionGraph
        Simplify->>Optimizer: apply optimizations
        Optimizer-->>Simplify: optimized method
    end
    
    Simplify->>Simplify: write output DEX/APK
    Simplify-->>User: Optimized application
```

Sources: [simplify/build.gradle](), [smalivm/src/main/java/org/cf/smalivm/MethodExecutorFactory.java]()

## Code Organization

The code is organized into packages that correspond to the logical components of the system:

### SmaliVM Package Structure

```mermaid
graph TD
    subgraph "org.cf.smalivm"
        A["org.cf.smalivm"] --> B["org.cf.smalivm.context"]
        A --> C["org.cf.smalivm.dex"]
        A --> D["org.cf.smalivm.exception"]
        A --> E["org.cf.smalivm.opcode"]
        A --> F["org.cf.smalivm.type"]
        A --> G["org.cf.smalivm.emulate"]
        
        B["context"] --- BDesc["Execution context & state"]
        C["dex"] --- CDesc["DEX file handling"]
        D["exception"] --- DDesc["VM exceptions"]
        E["opcode"] --- EDesc["Dalvik opcode implementation"]
        F["type"] --- FDesc["VM type system"]
        G["emulate"] --- GDesc["Java method emulation"]
    end
```

### Simplify Package Structure

```mermaid
graph TD
    subgraph "org.cf.simplify"
        A["org.cf.simplify"] --> B["org.cf.simplify.strategy"]
        A --> C["org.cf.simplify.exec"]
        A --> D["org.cf.simplify.utils"]
        
        B["strategy"] --- BDesc["Optimization strategies"]
        C["exec"] --- CDesc["Execution graph manipulation"]
        D["utils"] --- DDesc["Utility classes"]
    end
```

## Configuration Files

SmaliVM uses several configuration files to determine how to handle specific classes and methods:

| File | Purpose |
|------|---------|
| safe_classes.cfg | Classes safe to execute directly via JVM reflection |
| safe_methods.cfg | Methods safe to execute directly via JVM reflection |
| immutable_classes.cfg | Classes whose instances are considered immutable |
| unsafe_methods.cfg | Methods that should never be executed via reflection |

These configuration files help SmaliVM decide whether to execute code directly through reflection or emulate it in the sandbox.

## Build and Execution

The project includes Gradle wrapper scripts for building and running the application:

- `./gradlew build` - Build all modules
- `./gradlew :simplify:fatJar` - Build the Simplify fat JAR with all dependencies
- `./gradlew :sdbg:fatJar` - Build the SDBG debugger
- `java -jar simplify.jar input.apk` - Run Simplify on an input APK

Sources: [gradlew](), [gradlew.bat]()

## Conclusion

The Simplify project consists of four main modules: smalivm (the core virtual machine), simplify (the optimization tool), demoapp (an example application), and sdbg (a debugger). These modules work together to provide a comprehensive solution for Android application analysis and optimization. The project uses a modular architecture that separates concerns between bytecode execution (SmaliVM) and optimization strategies (Simplify).

For details about how to use the system, see [Getting Started](#1.2). For more information about the SmaliVM core, see [SmaliVM Core](#2).

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.COMMERCIAL](LICENSE.COMMERCIAL)
- [LICENSE.GPL](LICENSE.GPL)
- [README.md](README.md)
- [ideas.txt](ideas.txt)
- [simplify/src/main/java/org/cf/simplify/Launcher.java](simplify/src/main/java/org/cf/simplify/Launcher.java)
- [simplify/src/main/java/org/cf/simplify/Main.java](simplify/src/main/java/org/cf/simplify/Main.java)
- [simplify/src/main/java/org/cf/simplify/SimplifyOptions.java](simplify/src/main/java/org/cf/simplify/SimplifyOptions.java)
- [simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java](simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java)
- [smalivm/src/main/java/org/cf/smalivm/VirtualMachineFactory.java](smalivm/src/main/java/org/cf/smalivm/VirtualMachineFactory.java)
- [smalivm/src/main/java/org/cf/smalivm/dex/SmaliParser.java](smalivm/src/main/java/org/cf/smalivm/dex/SmaliParser.java)
- [smalivm/src/test/java/org/cf/smalivm/dex/SmaliParserTest.java](smalivm/src/test/java/org/cf/smalivm/dex/SmaliParserTest.java)

</details>



This document provides instructions for installing, configuring, and running Simplify, a generic Android deobfuscator tool. Simplify virtually executes Android apps to understand their behavior and optimizes the code to make it more human-readable while maintaining identical functionality. For details about the core architecture of the system, see [Overview](#1) and [Project Structure](#1.1).

## 1. System Requirements

To use Simplify, your system needs:

- Java Development Kit 8 (JDK 8) or higher
- Git (for cloning the repository)
- Sufficient memory for analyzing large applications (recommended minimum: 4GB)

Sources: [README.md:48-51]()

## 2. Installation

### 2.1 Cloning the Repository

Since the project contains submodules for Android frameworks, you need to clone with the `--recursive` flag:

```bash
git clone --recursive https://github.com/CalebFenton/simplify.git
```

Alternatively, if you've already cloned the repository without the `--recursive` flag, update the submodules with:

```bash
git submodule update --init --recursive
```

### 2.2 Building the Project

Build a standalone JAR file containing all dependencies:

```bash
./gradlew fatjar
```

The Simplify JAR will be generated in the `simplify/build/libs/` directory.

Sources: [README.md:52-71]()

## 3. Command-Line Interface

### 3.1 Basic Syntax

```
java -jar simplify.jar <input> [options]
```

Where `<input>` is the target DEX or APK file to deobfuscate, and `[options]` are the various command-line options described below.

Sources: [README.md:27-47](), [simplify/src/main/java/org/cf/simplify/Launcher.java:113-114]()

### 3.2 Command-Line Flow

The following diagram illustrates how commands are processed in Simplify:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "Main.java" as M
    participant "Launcher.java" as L
    participant "VirtualMachine" as VM
    participant "Optimizer" as O
    
    U->>M: "java -jar simplify.jar input.apk [options]"
    M->>L: "run(args)"
    Note over L: "Parse options"
    L->>VM: "build(inputPath, outputAPILevel, ...)"
    
    Note over L: "Collect target methods"
    
    loop For each method
        L->>VM: "execute(method)"
        VM-->>L: "Return execution graph"
        L->>O: "new Optimizer(graph, method, ...)"
        L->>O: "simplify(maxPasses)"
        O-->>L: "Return optimized code"
        Note over L: "Update method implementation"
    end
    
    L->>L: "Write output DEX/APK"
    L-->>M: "Return status"
    M-->>U: "Completion message"
```

Sources: [simplify/src/main/java/org/cf/simplify/Main.java:11-14](), [simplify/src/main/java/org/cf/simplify/Launcher.java:118-152]()

## 4. Input and Output

Simplify accepts three types of input files:

- DEX files: Dalvik Executable files containing compiled Android code
- APK files: Android Package files (which contain DEX files)
- Directories: Containing Smali files (disassembled Dalvik bytecode)

The type of input is automatically detected by examining the file's magic bytes or structure.

### 4.1 Input/Output Flow

```mermaid
flowchart TD
    A["Input File<br>(APK/DEX/Directory)"] --> B["Launcher.run()"]
    B --> C["VirtualMachine"]
    C --> D["Execute Methods"]
    D --> E["Generate Execution Graphs"]
    E --> F["Apply Optimizations"]
    F --> G["Write Output DEX"]
    
    subgraph "Input Types"
        H["APK (.apk)"]
        I["DEX (.dex)"]
        J["Directory (Smali files)"]
    end
    
    subgraph "Output Options"
        K["Output as new APK"]
        L["Output as new DEX"]
    end
    
    H --> A
    I --> A
    J --> A
    G --> K
    G --> L
```

Sources: [simplify/src/main/java/org/cf/simplify/SimplifyOptions.java:214-231](), [simplify/src/main/java/org/cf/simplify/Launcher.java:147-152]()

## 5. Common Command-Line Options

Simplify provides numerous options to control execution and optimization. Here are the most commonly used:

| Option | Description | Default Value |
|--------|-------------|---------------|
| `-o, --output <file>` | Output simplified input to the specified file | Input filename with "_simple" suffix |
| `-it, --include-types <pattern>` | Limit execution to classes/methods matching the regex pattern | None (all classes/methods included) |
| `-et, --exclude-types <pattern>` | Exclude classes/methods matching the regex pattern | None (no exclusions) |
| `-v, --verbose [LEVEL]` | Set verbosity level (0-3) | 0 |
| `-q, --quiet` | Suppress all output | false |
| `-h, --help` | Display help message | false |
| `--max-passes <N>` | Maximum optimization passes per method | 100 |
| `--max-execution-time <N>` | Maximum execution time per method (in seconds) | 300 |
| `--max-address-visits <N>` | Maximum visits to the same address | 10000 |
| `--max-call-depth <N>` | Maximum call depth for method execution | 50 |
| `--output-api-level <LEVEL>` | Set output DEX API compatibility level | 20 |

Sources: [README.md:27-47](), [simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java:116-203](), [simplify/src/main/java/org/cf/simplify/SimplifyOptions.java:17-35]()

## 6. Basic Usage Examples

### 6.1 Basic Deobfuscation

```bash
java -jar simplify.jar input.apk
```

This will deobfuscate all methods in the APK and output to "input_simple.apk".

### 6.2 Targeting Specific Classes

```bash
java -jar simplify.jar input.apk -it "com/example/obfuscated"
```

This will only deobfuscate methods in classes that match the pattern "com/example/obfuscated".

### 6.3 Excluding Specific Classes

```bash
java -jar simplify.jar input.apk -it "com/example" -et "com/example/ignore"
```

This will deobfuscate methods in classes matching "com/example" but exclude those matching "com/example/ignore".

### 6.4 Specifying Output File

```bash
java -jar simplify.jar input.apk -o deobfuscated.apk
```

This will output the deobfuscated APK to "deobfuscated.apk".

Sources: [README.md:71-77]()

## 7. System Architecture Overview

The following diagram shows how the main components interact during execution:

```mermaid
graph TD
    A["Main.java"] --> B["Launcher.java"]
    B --> C["VirtualMachineFactory"]
    C --> D["VirtualMachine"]
    D --> E["ClassManager"]
    D --> F["Method Execution"]
    F --> G["ExecutionGraph"]
    G --> H["Optimizer"]
    
    subgraph "Input Processing"
        B --> I["SimplifyOptions"]
        I --> J["Input/Output Files"]
        I --> K["Execution Parameters"]
    end
    
    subgraph "Execution"
        F --> L["Instruction Evaluation"]
        L --> M["State Tracking"]
        L --> N["Method Emulation"]
    end
    
    subgraph "Optimization"
        H --> O["Constant Propagation"]
        H --> P["Dead Code Removal"]
        H --> Q["Unreflection"]
        H --> R["Peephole Optimizations"]
    end
    
    H --> S["Output DEX/APK"]
```

Sources: [simplify/src/main/java/org/cf/simplify/Main.java:1-26](), [simplify/src/main/java/org/cf/simplify/Launcher.java:1-326](), [smalivm/src/main/java/org/cf/smalivm/VirtualMachineFactory.java:1-54]()

## 8. Troubleshooting

### 8.1 Common Issues

If Simplify fails to process an application, try these recommendations in order:

1. Use the `-it` option to target only a few methods or classes
2. Increase execution limits with `--max-address-visits`, `--max-call-depth`, and `--max-method-visits`
3. Enable verbose logging with `-v` or `-v 2` to identify the specific failure point
4. For JDK issues on Windows, ensure `JAVA_HOME` points to your JDK installation, not the JRE

### 8.2 Memory Limitations

For large applications, you may need to increase Java's heap size:

```bash
java -Xmx4g -jar simplify.jar input.apk
```

This allocates 4GB of heap memory to the Java process.

Sources: [README.md:79-91]()

## 9. License Information

Simplify is available under a dual license:

1. **Commercial License**: Suitable for closed-source projects
2. **GPL License**: For use in open-source software

Depending on your needs, you must choose one of them and follow its policies. Details are available in the [LICENSE.COMMERCIAL]() and [LICENSE.GPL]() files in the repository.

Sources: [README.md:227-231](), [LICENSE.COMMERCIAL:1-7](), [LICENSE.GPL:1-675]()

---

# Page: SmaliVM Core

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

# Page: Execution Model

# Execution Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demoapp/src/main/java/org/cf/demoapp/Main.java](demoapp/src/main/java/org/cf/demoapp/Main.java)
- [smalivm/src/main/java/org/cf/smalivm/MethodExecutor.java](smalivm/src/main/java/org/cf/smalivm/MethodExecutor.java)
- [smalivm/src/main/java/org/cf/smalivm/MethodReflector.java](smalivm/src/main/java/org/cf/smalivm/MethodReflector.java)
- [smalivm/src/main/java/org/cf/smalivm/NodeExecutor.java](smalivm/src/main/java/org/cf/smalivm/NodeExecutor.java)
- [smalivm/src/main/java/org/cf/smalivm/VirtualMachine.java](smalivm/src/main/java/org/cf/smalivm/VirtualMachine.java)
- [smalivm/src/main/java/org/cf/smalivm/context/ExecutionContext.java](smalivm/src/main/java/org/cf/smalivm/context/ExecutionContext.java)
- [smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java](smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java)
- [smalivm/src/main/java/org/cf/smalivm/context/ExecutionNode.java](smalivm/src/main/java/org/cf/smalivm/context/ExecutionNode.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/AGetOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/AGetOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/APutOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/APutOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/ArrayLengthOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/ArrayLengthOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/BinaryMathOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/BinaryMathOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/Op.java](smalivm/src/main/java/org/cf/smalivm/opcode/Op.java)
- [smalivm/src/test/java/org/cf/smalivm/VMTester.java](smalivm/src/test/java/org/cf/smalivm/VMTester.java)

</details>



## Purpose

This page explains how SmaliVM executes Dalvik bytecode, manages execution paths, and handles control flow. The execution model is designed to simulate the execution of Android applications within the SmaliVM virtual environment, enabling analysis and optimization without running code on an actual Android device.

For related topics, see:
- [SmaliVM Core](#2) for an overview of the entire SmaliVM component
- [State Management](#2.2) for details on how register, heap, and class state is tracked
- [Safety Mechanisms](#2.3) for information on how execution is sandboxed
- [Class Management](#2.4) for details on class loading and handling

## Core Execution Components

The SmaliVM execution model consists of several key components that work together to execute Dalvik bytecode in a controlled environment.

```mermaid
graph TD
    VM["VirtualMachine"] -->|spawns| ME["MethodExecutor"]
    VM -->|manages| CM["ClassManager"]
    VM -->|creates| EG["ExecutionGraph"]
    ME -->|uses| NE["NodeExecutor"]
    ME -->|traverses| EG
    EG -->|contains| EN["ExecutionNode"]
    EN -->|has| OP["Op"]
    EN -->|has| EC["ExecutionContext"]
    EC -->|contains| MS["MethodState"]
    EC -->|contains| CS["ClassState"]
    OP -->|implements| OPS["InvokeOp, AGetOp, etc."]
    NE -->|executes| EN
```

**Key components:**
- **VirtualMachine**: Orchestrates the execution process and maintains the execution environment
- **ExecutionGraph**: Represents all possible execution paths through a method
- **ExecutionNode**: Represents a specific instruction in a specific execution context
- **MethodExecutor**: Executes a method by traversing its execution graph
- **NodeExecutor**: Executes individual nodes in the graph
- **Op**: Represents a Dalvik bytecode operation (with subclasses for specific operations)
- **ExecutionContext**: Maintains the execution state, including method state and class state

Sources: [smalivm/src/main/java/org/cf/smalivm/VirtualMachine.java](), [smalivm/src/main/java/org/cf/smalivm/MethodExecutor.java](), [smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java](), [smalivm/src/main/java/org/cf/smalivm/context/ExecutionNode.java]()

## Execution Graph Construction

The ExecutionGraph is a crucial data structure that represents all possible execution paths through a method.

```mermaid
classDiagram
    class ExecutionGraph {
        -Map<MethodLocation, List<ExecutionNode>> locationToNodePile
        -TIntObjectMap<MethodLocation> addressToLocation
        -int[] terminatingAddresses
        +ExecutionGraph(VirtualMachine, VirtualMethod)
        +getNodePile(int address)
        +getTemplateNode(int address)
        +wasAddressReached(int address)
        +getConnectedTerminatingAddresses()
        +getRegisterConsensus(int[] addresses, int register)
    }
    class ExecutionNode {
        -Op op
        -ExecutionContext context
        -List<ExecutionNode> children
        -Set<Throwable> exceptions
        +execute()
        +spawnChild(Op childOp)
    }
    ExecutionGraph --> ExecutionNode : contains
```

When an ExecutionGraph is created:
1. It maps each instruction address to a MethodLocation
2. It creates a template ExecutionNode for each instruction
3. It identifies terminating addresses (return, throw)

During execution, the graph is populated with actual execution nodes for each path taken through the method.

Sources: [smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java:58-66](), [smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java:68-78]()

## Method Execution Process

The execution process follows these steps:

```mermaid
sequenceDiagram
    participant VM as VirtualMachine
    participant ME as MethodExecutor
    participant NE as NodeExecutor
    participant EG as ExecutionGraph
    participant EN as ExecutionNode
    participant OP as Op

    VM->>EG: create(method)
    VM->>ME: create(graph)
    ME->>NE: create(graph)
    ME->>EG: getRoot()
    EG->>ME: return rootNode
    ME->>ME: push rootNode to stack
    loop Until stack is empty
        ME->>ME: poll node from stack
        ME->>NE: execute(node)
        NE->>EN: execute()
        EN->>OP: execute(node, context)
        OP-->>EN: update context
        NE->>NE: spawnChildren(node)
        NE->>NE: spawnExceptionChildren(node)
        NE->>ME: return
        ME->>EN: getChildren()
        EN-->>ME: return children
        ME->>ME: add children to stack
    end
    ME-->>VM: return executionGraph
```

1. The VirtualMachine creates an ExecutionGraph for the method
2. The VirtualMachine creates a MethodExecutor with the graph
3. The MethodExecutor starts with the root node and maintains a stack of nodes to execute
4. For each node, the NodeExecutor:
   - Executes the node's operation
   - Spawns child nodes for normal execution paths
   - Spawns exception-handling nodes if exceptions may occur
5. Child nodes are added to the execution stack
6. Execution continues until the stack is empty
7. The final ExecutionGraph is returned, containing all execution paths

Sources: [smalivm/src/main/java/org/cf/smalivm/VirtualMachine.java:42-79](), [smalivm/src/main/java/org/cf/smalivm/MethodExecutor.java:36-46](), [smalivm/src/main/java/org/cf/smalivm/NodeExecutor.java:71-109]()

## Handling Multiple Execution Paths

SmaliVM's execution model is designed to explore all possible execution paths through a method. It handles branching instructions by creating multiple execution contexts that follow different paths.

```mermaid
graph TD
    subgraph "Branching Example"
        N1["Node: if-statement"]
        N2["Node: true branch"]
        N3["Node: false branch"]
        N4["Node: after if"]
        
        N1 -->|condition true| N2
        N1 -->|condition false| N3
        N2 --> N4
        N3 --> N4
    end
```

When a conditional operation is executed:
1. If the condition value is known, only the appropriate path is followed
2. If the condition is unknown (e.g., depends on external input), both paths are explored
3. Each path gets its own ExecutionNode with a child ExecutionContext
4. Child contexts inherit state from the parent context but can modify it independently
5. The ExecutionGraph maintains all execution nodes created in the process

Sources: [smalivm/src/main/java/org/cf/smalivm/context/ExecutionNode.java:155-161](), [smalivm/src/main/java/org/cf/smalivm/NodeExecutor.java:24-38]()

## Method Invocation

Method invocation is one of the most complex aspects of the execution model, handled primarily by the InvokeOp class.

```mermaid
flowchart TD
    subgraph "Method Invocation Process"
        Start["InvokeOp.execute()"]
        CheckMethod["Resolve target method"]
        Decision["How to execute?"]
        Local["Execute local method"]
        Reflect["Reflect method"]
        Emulate["Emulate method"]
        Unsafe["Assume maximum unknown"]
        Finish["Update caller state"]
        
        Start --> CheckMethod
        CheckMethod --> Decision
        Decision -->|Local implementation| Local
        Decision -->|Safe for reflection| Reflect
        Decision -->|Can emulate| Emulate
        Decision -->|Unsafe| Unsafe
        Local --> Finish
        Reflect --> Finish
        Emulate --> Finish
        Unsafe --> Finish
    end
```

When a method invocation is encountered, SmaliVM decides how to handle it:

1. **Local Method Execution**:
   - For methods defined in the application being analyzed
   - Creates a new ExecutionContext for the called method
   - Executes the method's code using the same execution model
   - Merges the results back into the caller context

2. **Reflection**:
   - For safe Java standard library methods
   - Uses Java reflection to directly execute the method
   - Returns the real result to the caller context

3. **Emulation**:
   - For methods that can't be directly executed but can be simulated
   - Uses custom implementations to emulate the method's behavior
   - Returns the emulated result to the caller context

4. **Unsafe Method Handling**:
   - For methods that can't be safely executed or emulated
   - Assumes maximum ambiguity (unknown values)
   - Ensures analysis can continue without executing unsafe code

Sources: [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java:53-137](), [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java:428-444](), [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java:475-522](), [smalivm/src/main/java/org/cf/smalivm/MethodReflector.java:34-62]()

## Exception Handling

SmaliVM handles exceptions that may occur during execution, both explicitly thrown and implicitly caused exceptions.

```mermaid
flowchart TD
    subgraph "Exception Handling Process"
        OpExec["Op execution"]
        CheckEx["May throw exception?"]
        FindHandler["Find exception handler"]
        Handler["Handle exception"]
        Continue["Continue normal execution"]
        Unhandled["Unhandled exception"]
        
        OpExec --> CheckEx
        CheckEx -->|No| Continue
        CheckEx -->|Yes| FindHandler
        FindHandler -->|Handler found| Handler
        FindHandler -->|No handler| Unhandled
        Handler --> Continue
    end
```

The exception handling process:

1. Each Op implementation can register potential exceptions it may throw
2. During execution, if an exception occurs or might occur:
   - The NodeExecutor looks for an exception handler at the appropriate address
   - If a handler is found, it creates a new execution path through that handler
   - The exception object is assigned to the exception register
3. Both normal execution paths and exception handlers can be explored in parallel
4. If an exception has no handler, it may be treated as an unhandled exception

Sources: [smalivm/src/main/java/org/cf/smalivm/NodeExecutor.java:40-69](), [smalivm/src/main/java/org/cf/smalivm/opcode/AGetOp.java:31-32](), [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java:475-496]()

## Result Collection and Consensus

After executing all possible paths through a method, SmaliVM collects the results to determine the final state of registers, fields, and classes.

```mermaid
graph TD
    subgraph "Result Collection"
        EG["ExecutionGraph"]
        TA["Terminating Addresses"]
        Paths["Multiple Execution Paths"]
        Consensus["Find Consensus Values"]
        Results["Final Results"]
        
        EG -->|identifies| TA
        TA -->|represent| Paths
        Paths -->|analyzed for| Consensus
        Consensus --> Results
    end
```

The result collection process:

1. The ExecutionGraph identifies all "terminating addresses" - points where execution ends (returns or unhandled exceptions)
2. For each register or field of interest, the graph examines the value across all terminating points
3. If all paths agree on the value (consensus), that value is returned
4. If different paths have different values, an UnknownValue is returned, indicating ambiguity
5. The calling code can query these consensus values to understand the method's behavior

This approach allows SmaliVM to handle complex control flow while still providing deterministic results when possible.

Sources: [smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java:399-444](), [smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java:529-548](), [smalivm/src/main/java/org/cf/demoapp/Main.java:50-63]()

## Simple Example Walkthrough

To illustrate the execution model, let's walk through a simplified example of executing a method with conditional logic.

```mermaid
flowchart LR
    subgraph "Method Code"
        direction TB
        A["0: if-eqz v0, :else"]
        B["2: const/4 v1, 0x1"]
        C["4: return v1"]
        D["6: const/4 v1, 0x2 (:else)"]
        E["8: return v1"]
        
        A -->|v0 == 0| D
        A -->|v0 != 0| B
        B --> C
        D --> E
    end

    subgraph "Execution with Unknown v0"
        direction TB
        N1["Node(@0): if-eqz v0, :else"]
        N2["Node(@2): const/4 v1, 0x1"]
        N3["Node(@4): return v1"]
        N4["Node(@6): const/4 v1, 0x2"]
        N5["Node(@8): return v1"]
        
        N1 -->|branch 1| N2
        N1 -->|branch 2| N4
        N2 --> N3
        N4 --> N5
    end
```

When executing this method with an unknown value in register v0:

1. The execution starts at address 0 with the if-eqz instruction
2. Since v0 is unknown, both branches must be explored
3. For branch 1 (v0 != 0):
   - Address 2: v1 is assigned the value 1
   - Address 4: The method returns v1 (1)
4. For branch 2 (v0 == 0):
   - Address 6: v1 is assigned the value 2
   - Address 8: The method returns v1 (2)
5. The terminating addresses are 4 and 8
6. When querying the consensus value of v1, there is no consensus (values 1 and 2)
7. The result is an UnknownValue, indicating the return value depends on the input

This example demonstrates how SmaliVM explores all possible execution paths and handles ambiguity when necessary.

Sources: [smalivm/src/main/java/org/cf/demoapp/Main.java:52-63]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smalivm/src/main/java/org/cf/smalivm/context/BaseState.java](smalivm/src/main/java/org/cf/smalivm/context/BaseState.java)
- [smalivm/src/main/java/org/cf/smalivm/context/ClassState.java](smalivm/src/main/java/org/cf/smalivm/context/ClassState.java)
- [smalivm/src/main/java/org/cf/smalivm/context/ExecutionNode.java](smalivm/src/main/java/org/cf/smalivm/context/ExecutionNode.java)
- [smalivm/src/main/java/org/cf/smalivm/context/Heap.java](smalivm/src/main/java/org/cf/smalivm/context/Heap.java)
- [smalivm/src/main/java/org/cf/smalivm/context/MethodState.java](smalivm/src/main/java/org/cf/smalivm/context/MethodState.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/AGetOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/AGetOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/APutOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/APutOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/ArrayLengthOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/ArrayLengthOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/BinaryMathOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/BinaryMathOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/Op.java](smalivm/src/main/java/org/cf/smalivm/opcode/Op.java)

</details>



This document details how SmaliVM tracks and manages execution state during method analysis, including register values, object heap, and class fields. The state management system is central to how SmaliVM emulates Android application execution without running actual Android code. For information about the overall execution model, see [Execution Model](#2.1).

## Overview of State Management

SmaliVM maintains state information at three primary levels: method state, class state, and the global heap. Together, these components create a complete picture of the virtual machine's state at any point during the execution of a program.

```mermaid
graph TD
    subgraph "SmaliVM State Management"
        ExecutionContext["ExecutionContext"] --> MethodState["MethodState"]
        ExecutionContext --> Heap["Heap"]
        ClassState["ClassState"] --> Heap
        MethodState --> |uses| Heap
        HeapItem["HeapItem (value + type)"]
        Heap --> |stores| HeapItem
        ExecutionNode["ExecutionNode"] --> |has| ExecutionContext
        Op["Op"] --> |executes against| MethodState
    end
```

Sources: [smalivm/src/main/java/org/cf/smalivm/context/MethodState.java](), [smalivm/src/main/java/org/cf/smalivm/context/BaseState.java](), [smalivm/src/main/java/org/cf/smalivm/context/ClassState.java](), [smalivm/src/main/java/org/cf/smalivm/context/Heap.java](), [smalivm/src/main/java/org/cf/smalivm/context/ExecutionNode.java]()

## State Hierarchy

SmaliVM uses a hierarchical approach to manage state. Each state type inherits from a common base and accesses the heap through an execution context.

```mermaid
classDiagram
    BaseState <|-- MethodState
    BaseState <|-- ClassState
    BaseState --> ExecutionContext : uses
    ExecutionContext --> Heap : has
    MethodState --> "0..1" MethodState : parent
    Heap --> "0..1" Heap : parent
    
    class BaseState {
        +registerCount: int
        +registersAssigned: TIntSet
        +registersRead: TIntSet
        +assignRegister(register, item, heapId)
        +readRegister(register, heapId)
        +peekRegister(register, heapId)
        +pokeRegister(register, item, heapId)
    }
    
    class MethodState {
        +static ResultRegister: int = -1
        +static ReturnRegister: int = -2
        +static ReturnAddressRegister: int = -3
        +static ThrowRegister: int = -4
        +static ExceptionRegister: int = -5
        +parameterCount: int
        +parameterSize: int
        +mutableParameters: TIntSet
        +assignParameter(parameterRegister, item)
        +peekParameter(parameterRegister)
    }
    
    class ClassState {
        +virtualClass: VirtualType
        +assignField(field, value)
        +peekField(field)
        +pokeField(field, item)
    }
    
    class Heap {
        +keyToHeapItem: Map<String, HeapItem>
        +get(key)
        +set(key, item)
        +update(key, item)
    }
```

Sources: [smalivm/src/main/java/org/cf/smalivm/context/BaseState.java](), [smalivm/src/main/java/org/cf/smalivm/context/MethodState.java:14-162](), [smalivm/src/main/java/org/cf/smalivm/context/ClassState.java:10-113](), [smalivm/src/main/java/org/cf/smalivm/context/Heap.java:13-217]()

## Method State

The `MethodState` class is the core component that tracks register values during method execution. It maintains the values of all registers used by a method, including parameters and local variables.

### Register Types

SmaliVM uses different register types to manage method execution:

| Register Constant | Value | Purpose |
|------------------|-------|---------|
| `ResultRegister` | -1 | Holds the result of the most recently executed instruction |
| `ReturnRegister` | -2 | Stores the return value of the method |
| `ReturnAddressRegister` | -3 | Used for pseudo instructions that need return addresses |
| `ThrowRegister` | -4 | Holds a thrown exception value |
| `ExceptionRegister` | -5 | Stores caught exception objects |

Sources: [smalivm/src/main/java/org/cf/smalivm/context/MethodState.java:16-20]()

### Register Management

`MethodState` provides several methods to access and manipulate registers:

- `assignRegister` - Sets the value of a register
- `peekRegister` - Reads a register value without marking it as read
- `readRegister` - Reads a register value and marks it as read
- `pokeRegister` - Sets a register value directly in the heap

Parameters are handled specially with dedicated methods:
- `assignParameter` - Sets a parameter register and tracks if it's mutable
- `peekParameter` - Reads a parameter, checking if it's mutable

```mermaid
flowchart LR
    subgraph "Register Operations"
        direction LR
        A["Method Code"] -->|"assignRegister(r, value)"| B["MethodState"]
        B -->|"registersAssigned.add(r)"| C["Mark Register r as Assigned"]
        B -->|"pokeRegister(r, item)"| D["Update Heap"]
        
        E["Method Code"] -->|"readRegister(r)"| F["MethodState"]
        F -->|"registersRead.add(r)"| G["Mark Register r as Read"]
        F -->|"peekRegister(r)"| H["Read from Heap"]
    end
```

Sources: [smalivm/src/main/java/org/cf/smalivm/context/MethodState.java:57-83](), [smalivm/src/main/java/org/cf/smalivm/context/MethodState.java:145-161](), [smalivm/src/main/java/org/cf/smalivm/context/MethodState.java:183-191](), [smalivm/src/main/java/org/cf/smalivm/context/BaseState.java:57-116]()

### Method State Lifecycle

When a method is executed, a `MethodState` is created with the initial register count and parameter information. As instructions are executed, the state is updated. Method states can have parent-child relationships, which allows for context propagation in the execution graph:

```mermaid
sequenceDiagram
    participant ExecutionNode
    participant MethodExecutor
    participant MethodState
    participant Heap
    
    ExecutionNode->>MethodState: readRegister(r1)
    MethodState->>Heap: get("method", r1)
    Heap-->>MethodState: HeapItem(value, type)
    
    ExecutionNode->>MethodState: readRegister(r2)
    MethodState->>Heap: get("method", r2)
    Heap-->>MethodState: HeapItem(value, type)
    
    ExecutionNode->>MethodState: assignRegister(r0, result)
    MethodState->>Heap: set("method", r0, HeapItem)
    
    ExecutionNode->>ExecutionNode: spawnChild(childOp)
    ExecutionNode->>MethodState: getChild(childContext)
    MethodState-->>ExecutionNode: childMethodState
```

Sources: [smalivm/src/main/java/org/cf/smalivm/context/ExecutionNode.java:155-161](), [smalivm/src/main/java/org/cf/smalivm/context/MethodState.java:41-47](), [smalivm/src/main/java/org/cf/smalivm/context/MethodState.java:251-255]()

## Class State

`ClassState` manages the state of class fields. It uses the same underlying heap mechanism as `MethodState` but maps fields to values instead of registers.

### Field Management

Class fields are identified by their `VirtualField` objects and are stored in the heap with a unique key derived from the field's name and class.

```mermaid
flowchart LR
    subgraph "Field Operations"
        A["Instance Methods"] -->|"assignField(field, value)"| B["ClassState"]
        B -->|"getHeapId(field)"| C["Generate Field Key"]
        B -->|"assignRegister(0, item, heapId)"| D["Update Heap"]
        
        E["Instance Methods"] -->|"peekField(field)"| F["ClassState"]
        F -->|"getHeapId(field)"| G["Generate Field Key"]
        F -->|"peekRegister(0, heapId)"| H["Read from Heap"]
    end
```

Sources: [smalivm/src/main/java/org/cf/smalivm/context/ClassState.java:26-37](), [smalivm/src/main/java/org/cf/smalivm/context/ClassState.java:78-88](), [smalivm/src/main/java/org/cf/smalivm/context/ClassState.java:110-112]()

## Heap Management

The `Heap` class is the central storage mechanism for both method registers and class fields. It maintains a key-value mapping where keys are constructed from a heap ID (like "method" or a field identifier) and a register number.

### Heap Object Storage

All values in SmaliVM are stored as `HeapItem` objects, which contain:
- The actual value (which could be a primitive, object, or unknown)
- The type information (e.g., "I" for int, "Ljava/lang/String;" for String)

```mermaid
classDiagram
    class HeapItem {
        -value: Object
        -type: String
        +getValue() Object
        +getType() String
        +isUnknown() boolean
        +valueIdentity(other) boolean
    }
    
    class Heap {
        -keyToHeapItem: Map<String, HeapItem>
        -parent: Heap
        +get(key) HeapItem
        +set(key, HeapItem)
        +update(key, HeapItem)
    }
    
    Heap --> "0..*" HeapItem : stores
    Heap --> "0..1" Heap : parent
```

Sources: [smalivm/src/main/java/org/cf/smalivm/context/Heap.java:17-24]()

### Parent-Child Relationship

Heaps, like method states, can have parent-child relationships. When a value is not found in the current heap, the parent heap is checked. This allows for efficient state propagation during execution:

```mermaid
flowchart TD
    subgraph "Heap Value Resolution"
        A["get(key)"] -->|"hasKey(key)?"| B{Has Key?}
        B -->|"Yes"| C["Return keyToHeapItem.get(key)"]
        B -->|"No"| D["Find ancestor with key"]
        D -->|"Not found"| E["Return null"]
        D -->|"Found"| F["Clone ancestor's item"]
        F -->|"Pull down related mappings"| G["Return cloned item"]
    end
```

Sources: [smalivm/src/main/java/org/cf/smalivm/context/Heap.java:45-84](), [smalivm/src/main/java/org/cf/smalivm/context/Heap.java:192-203]()

### Identity Preservation

The heap is responsible for maintaining object identity. When a mutable object is modified, all references to that object must be updated. The `update` method handles this:

```mermaid
flowchart LR
    subgraph "Identity Preservation"
        A["update(key, updatedItem)"] -->|"Get original item"| B["oldItem = get(key)"]
        B -->|"For each key in heap"| C["Loop through all keys"]
        C -->|"Check identity"| D{"oldItem.valueIdentity(currentItem)?"}
        D -->|"Yes"| E["set(currentKey, updatedItem)"]
        D -->|"No"| C
    end
```

Sources: [smalivm/src/main/java/org/cf/smalivm/context/Heap.java:147-160]()

## State Manipulation by Opcodes

Opcode implementations interact with the execution state through the `execute` method, which receives an `ExecutionNode` and `MethodState`. Opcodes typically:

1. Read input registers
2. Perform operations on the values
3. Write results to output registers
4. Handle any exceptions

Here's an example from `BinaryMathOp`:

```mermaid
sequenceDiagram
    participant Op as BinaryMathOp
    participant Node as ExecutionNode
    participant State as MethodState
    participant Heap
    
    Op->>State: readRegister(arg1Register)
    State->>Heap: get("method", arg1Register)
    Heap-->>State: lhsItem
    
    Op->>State: readRegister(arg2Register)
    State->>Heap: get("method", arg2Register)
    Heap-->>State: rhsItem
    
    Op->>Op: getResult(lhsItem.value, rhsItem.value)
    
    alt result is exception
        Op->>Node: setException(exception)
        Op->>Node: clearChildren()
    else result is value
        Op->>Node: clearExceptions()
        Op->>State: assignRegister(destRegister, result, type)
        State->>Heap: set("method", destRegister, HeapItem)
    end
```

Sources: [smalivm/src/main/java/org/cf/smalivm/opcode/BinaryMathOp.java:238-266](), [smalivm/src/main/java/org/cf/smalivm/opcode/AGetOp.java:47-86](), [smalivm/src/main/java/org/cf/smalivm/opcode/APutOp.java:111-156]()

## Common State Operations Examples

### Array Operations

Array operations demonstrate how state is managed during execution. For example, array get (`aget`) and array put (`aput`) operations:

| Operation | Description | State Effect |
|-----------|-------------|-------------|
| `aget` | Retrieves a value from an array | Reads array and index registers, assigns result register |
| `aput` | Stores a value in an array | Reads value, array, and index registers, updates array in place |
| `array-length` | Gets length of array | Reads array register, assigns length to result register |

Example of `aget` operation:

```mermaid
flowchart LR
    subgraph "aget Operation"
        A["aget r0, r1, r2"] -->|"Read array"| B["r1 = array reference"]
        A -->|"Read index"| C["r2 = index value"]
        
        B -->|"null?"| D{"Is array null?"}
        D -->|"Yes"| E["Throw NullPointerException"]
        
        D -->|"No"| F{"Is index valid?"}
        F -->|"No"| G["Throw ArrayIndexOutOfBoundsException"]
        
        F -->|"Yes"| H["Get array[index]"]
        H -->|"Assign result"| I["r0 = value"]
    end
```

Sources: [smalivm/src/main/java/org/cf/smalivm/opcode/AGetOp.java:47-86](), [smalivm/src/main/java/org/cf/smalivm/opcode/APutOp.java:111-156](), [smalivm/src/main/java/org/cf/smalivm/opcode/ArrayLengthOp.java:31-51]()

### Mathematical Operations

Binary math operations show how state is managed for register-to-register operations:

```mermaid
flowchart LR
    subgraph "Binary Math Operation"
        A["add-int r0, r1, r2"] -->|"Read operand 1"| B["r1 = first value"]
        A -->|"Read operand 2"| C["r2 = second value"]
        
        B --> D["Perform operation"]
        C --> D
        
        D -->|"Exception?"| E{"Division by zero?"}
        E -->|"Yes"| F["Throw ArithmeticException"]
        
        E -->|"No"| G["Assign result"]
        G -->|"Store result"| H["r0 = result value"]
    end
```

Sources: [smalivm/src/main/java/org/cf/smalivm/opcode/BinaryMathOp.java:238-266]()

## Exception Handling in State Management

When an operation throws an exception, the state management system:

1. Creates an exception object
2. Sets it in the execution node
3. Clears the node's children (since execution won't continue normally)
4. The exception becomes available to exception handlers

```mermaid
flowchart TD
    subgraph "Exception Handling"
        A["Op.execute()"] -->|"Exception condition"| B["Create exception object"]
        B -->|"node.setException(exception)"| C["Set exception in node"]
        C -->|"node.clearChildren()"| D["Clear normal execution path"]
        
        E["Exception handler"] -->|"node.getExceptions()"| F["Get exceptions from node"]
        F -->|"mState.assignExceptionRegister()"| G["Store exception in register"]
    end
```

Sources: [smalivm/src/main/java/org/cf/smalivm/opcode/APutOp.java:117-123](), [smalivm/src/main/java/org/cf/smalivm/context/MethodState.java:57-61](), [smalivm/src/main/java/org/cf/smalivm/context/ExecutionNode.java:146-149]()

## Conclusion

The state management system in SmaliVM enables accurate emulation of Dalvik bytecode by tracking registers, object heap, and class fields throughout execution. This allows for both deterministic execution and handling unknown values that arise during static analysis.

The design with parent-child relationships in both method states and heaps efficiently supports the execution graph model, where multiple execution paths may need to be analyzed simultaneously.

State management is a key component that enables SmaliVM to support the optimization strategies in Simplify, which rely on accurate tracking of values as they propagate through the code.

---

# Page: Safety Mechanisms

# Safety Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demoapp/src/main/java/org/cf/demoapp/java_io_PrintStream_println.java](demoapp/src/main/java/org/cf/demoapp/java_io_PrintStream_println.java)
- [smalivm/libs/android-local.jar](smalivm/libs/android-local.jar)
- [smalivm/src/main/java/org/cf/smalivm/configuration/Configuration.java](smalivm/src/main/java/org/cf/smalivm/configuration/Configuration.java)
- [smalivm/src/main/java/org/cf/smalivm/emulate/EmulatedMethod.java](smalivm/src/main/java/org/cf/smalivm/emulate/EmulatedMethod.java)
- [smalivm/src/main/java/org/cf/smalivm/emulate/MethodEmulator.java](smalivm/src/main/java/org/cf/smalivm/emulate/MethodEmulator.java)
- [smalivm/src/main/java/org/cf/smalivm/emulate/java_lang_Class_forName.java](smalivm/src/main/java/org/cf/smalivm/emulate/java_lang_Class_forName.java)
- [smalivm/src/main/java/org/cf/smalivm/emulate/java_lang_Object_getClass.java](smalivm/src/main/java/org/cf/smalivm/emulate/java_lang_Object_getClass.java)
- [smalivm/src/main/java/org/cf/smalivm/emulate/org_cf_simplify_Utils_breakpoint.java](smalivm/src/main/java/org/cf/smalivm/emulate/org_cf_simplify_Utils_breakpoint.java)
- [smalivm/src/main/resources/immutable_classes.cfg](smalivm/src/main/resources/immutable_classes.cfg)
- [smalivm/src/main/resources/safe_classes.cfg](smalivm/src/main/resources/safe_classes.cfg)
- [smalivm/src/main/resources/safe_framework_classes.cfg](smalivm/src/main/resources/safe_framework_classes.cfg)
- [smalivm/src/main/resources/safe_methods.cfg](smalivm/src/main/resources/safe_methods.cfg)
- [smalivm/src/main/resources/unsafe_methods.cfg](smalivm/src/main/resources/unsafe_methods.cfg)

</details>



This page describes the safety mechanisms implemented in SmaliVM to prevent unwanted side effects during execution of Dalvik bytecode. These mechanisms provide a secure sandbox environment that isolates potentially harmful code while allowing safe operations to execute efficiently through JVM reflection.

## Overview

SmaliVM needs to execute Android application code for analysis and optimization, but executing arbitrary code can lead to unwanted side effects like file system modifications, network activity, or database operations. The safety mechanisms determine which classes and methods can be directly executed via JVM reflection and which must be emulated in SmaliVM's sandbox.

```mermaid
flowchart TD
    A["Method Execution"] --> B{"Is Safe?"}
    B -->|"Yes"| C["Execute via JVM Reflection"]
    B -->|"No"| D["Emulate in SmaliVM Sandbox"]
    
    E["Configuration Files"] --> B
    
    subgraph "Safety Configuration"
        E --> F["safe_classes.cfg"]
        E --> G["safe_methods.cfg"] 
        E --> H["unsafe_methods.cfg"]
        E --> I["safe_framework_classes.cfg"]
        E --> J["immutable_classes.cfg"]
    end
    
    subgraph "Execution Methods"
        C --> K["Faster execution using\nJava reflection"]
        D --> L["MethodEmulator handles\nexecution in sandbox"]
    end
```

Sources: [smalivm/src/main/java/org/cf/smalivm/configuration/Configuration.java](), [smalivm/src/main/java/org/cf/smalivm/emulate/MethodEmulator.java]()

## Configuration Files

SmaliVM uses several configuration files to determine which classes and methods are safe to execute:

### Safe Classes Configuration

The `safe_classes.cfg` file contains a list of Java API classes that are safe to instantiate, load, and execute via reflection. These classes generally have no methods with side effects and can't escape the SmaliVM sandbox.

```
// Classes like basic data structures, math, string handling, etc.
Ljava/lang/String;
Ljava/lang/Integer;
Ljava/util/ArrayList;
Ljava/util/HashMap;
Ljava/lang/Math;
// ...and many more
```

Sources: [smalivm/src/main/resources/safe_classes.cfg]()

### Safe Framework Classes Configuration

The `safe_framework_classes.cfg` file lists Android framework classes that are safe to use but can't be reflected because they're not part of the JVM:

```
// Android-specific classes that are safe
Landroid/util/Base64;
Landroid/graphics/Paint$Style;
Landroid/text/TextUtils;
// ...and many more
```

Sources: [smalivm/src/main/resources/safe_framework_classes.cfg]()

### Safe Methods Configuration

The `safe_methods.cfg` file lists specific methods that are safe to execute even if they belong to classes that aren't fully whitelisted:

```
// Safe methods from Class, Object, System, etc.
Ljava/lang/Class;->getName()Ljava/lang/String;
Ljava/lang/Class;->getSuperclass()Ljava/lang/Class;
Ljava/lang/Object;->getClass()Ljava/lang/Class;
Ljava/lang/System;->currentTimeMillis()J
// ...and more
```

Sources: [smalivm/src/main/resources/safe_methods.cfg]()

### Unsafe Methods Configuration

The `unsafe_methods.cfg` file lists methods that are explicitly marked as unsafe, even if they belong to classes that are generally considered safe:

```
// Methods with side effects or unpredictable behavior
Ljava/lang/Math;->random()D
Ljava/util/concurrent/TimeUnit;->sleep(J)V
```

Sources: [smalivm/src/main/resources/unsafe_methods.cfg]()

### Immutable Classes Configuration

The `immutable_classes.cfg` file lists classes that don't have any changes in state, which helps with optimization:

```
// Classes that don't change state
Ljava/lang/String;
Ljava/lang/Integer;
// Primitives
B  // byte
I  // int
Z  // boolean
// ...and more
```

Sources: [smalivm/src/main/resources/immutable_classes.cfg]()

## Safety Decision Process

When SmaliVM needs to execute a method, it follows this decision process:

```mermaid
flowchart TB
    A["Method to Execute"] --> B{"Check Class in\nsafe_classes.cfg?"}
    B -->|"Yes"| C{"Check Method in\nunsafe_methods.cfg?"}
    B -->|"No"| D{"Check Method in\nsafe_methods.cfg?"}
    
    C -->|"Yes"| E["Emulate in Sandbox"]
    C -->|"No"| F["Execute via Reflection"]
    
    D -->|"Yes"| F
    D -->|"No"| E
    
    E --> G["Update Side Effect Level"]
    F --> H["Return Result"]
```

The `Configuration` class loads these configuration files and provides methods to check if a class or method is safe:

```java
// Simplified decision process in Configuration.java
public boolean isSafe(String typeSignature) {
    String[] parts = typeSignature.split("->");
    String className = parts[0];

    if (safeClasses.contains(className) && !isUnsafeMethod(typeSignature)) {
        return true;
    }

    if (parts.length > 1) {
        // It's a method name
        if (safeMethods.contains(typeSignature)) {
            return true;
        }
    }

    return false;
}
```

Sources: [smalivm/src/main/java/org/cf/smalivm/configuration/Configuration.java:64-80]()

## Method Emulation System

When a method is not safe to execute directly, SmaliVM emulates it using the `MethodEmulator` class:

```mermaid
classDiagram
    class EmulatedMethod {
        #Set~Throwable~ exceptions
        #SideEffect.Level level
        +getSideEffectLevel()
        +getExceptions()
    }
    
    class MethodStateMethod {
        +execute(VirtualMachine, Op, MethodState)
    }
    
    class ExecutionContextMethod {
        +execute(VirtualMachine, Op, ExecutionContext)
    }
    
    class UnknownValuesMethod {
        <<interface>>
    }
    
    class MethodEmulator {
        -Map emulatedMethods
        +emulate(Op)
        +getSideEffectLevel()
        +getExceptions()
        +static canEmulate(String)
    }
    
    EmulatedMethod <|-- MethodStateMethod
    EmulatedMethod <|-- ExecutionContextMethod
    MethodStateMethod <|-- java_io_PrintStream_println
    ExecutionContextMethod <|-- java_lang_Class_forName
    UnknownValuesMethod <|.. java_io_PrintStream_println
    UnknownValuesMethod <|.. java_lang_Object_getClass
    MethodEmulator o-- EmulatedMethod
```

The emulated method system has these components:

1. `EmulatedMethod`: Base class for all emulated methods
2. `MethodStateMethod`: For methods that only need access to method state
3. `ExecutionContextMethod`: For methods that need access to the full execution context
4. `UnknownValuesMethod`: Interface for methods that can handle unknown input values

Sources: [smalivm/src/main/java/org/cf/smalivm/emulate/MethodEmulator.java](), [smalivm/src/main/java/org/cf/smalivm/emulate/EmulatedMethod.java]()

### Side Effect Tracking

Emulated methods can report their side effect level to indicate how they might impact the state outside of the VM:

```java
// Example from a demo emulated method
public class java_io_PrintStream_println extends MethodStateMethod implements UnknownValuesMethod {
    public java_io_PrintStream_println() {
        super();
        // Writing bytes over any kind of IO affects state outside of the VM.
        // Set the side effect level so the optimizer knows not to remove this method call.
        level = SideEffect.Level.STRONG;
    }
    
    @Override
    protected void execute(VirtualMachine vm, Op op, MethodState mState) {
        // Implementation...
    }
}
```

These side effect levels help the optimizer know which method calls can be safely removed or modified during optimization.

Sources: [demoapp/src/main/java/org/cf/demoapp/java_io_PrintStream_println.java]()

## Example: Class.forName Implementation

The `Class.forName` method is a good example of how safety mechanisms work. In Java, this method dynamically loads a class by name, which could potentially lead to unwanted code execution.

In SmaliVM, this method is emulated with safety checks:

```java
// Simplified implementation
public void execute(VirtualMachine vm, Op op, ExecutionContext context) {
    MethodState mState = context.getMethodState();
    String binaryClassName = (String) mState.peekParameter(0).getValue();
    String className = ClassNameUtils.binaryToInternal(binaryClassName);

    Class<?> value;
    try {
        if (vm.getConfiguration().isSafe(className)) {
            // Safe to use real Java reflection
            value = Class.forName(binaryClassName);
        } else {
            // Load through SmaliVM's class loader
            ClassLoader classLoader = vm.getClassLoader();
            value = classLoader.loadClass(binaryClassName);
            
            // Initialize the class in SmaliVM's environment
            VirtualClass virtualClass = vm.getClassManager().getVirtualClass(className);
            if (!context.isClassInitialized(virtualClass)) {
                context.staticallyInitializeClassIfNecessary(virtualClass);
                level = context.getClassSideEffectLevel(virtualClass);
            }
        }
        mState.assignReturnRegister(value, RETURN_TYPE);
    } catch (ClassNotFoundException e) {
        // Handle exception
    }
}
```

This implementation:
1. Checks if the requested class is safe
2. If safe, uses real Java reflection
3. If not, loads the class with SmaliVM's class loader and handles initialization in the sandbox
4. Tracks side effect levels from the class initialization

Sources: [smalivm/src/main/java/org/cf/smalivm/emulate/java_lang_Class_forName.java]()

## Android-Local Framework Support

SmaliVM includes an `android-local.jar` that provides implementations of Android framework classes needed for analysis but not available in the JVM:

```mermaid
flowchart LR
    A["SmaliVM"] --> B["JVM Classes"]
    A --> C["android-local.jar"]
    
    subgraph "JVM Execution Environment"
        B
        C --> D["Base64 Implementation"]
        C --> E["Other Android Classes"]
    end
    
    A --> F["Emulated Methods"]
    
    F --> G["java_lang_Class_forName"]
    F --> H["java_lang_Object_getClass"]
    F --> I["org_cf_simplify_Utils_breakpoint"]
    F --> J["...other emulated methods"]
```

The `android-local.jar` contains implementations of selected Android framework classes like `android.util.Base64` to allow them to run in a JVM environment.

Sources: [smalivm/libs/android-local.jar](), [smalivm/src/main/resources/safe_classes.cfg:180-186]()

## Integration with the Optimizer

The safety mechanisms play a critical role in the Simplify optimizer (covered in [Optimization Strategies](#3.2)). The side effect levels inform the optimizer about which method calls can be safely removed, replaced, or modified.

For example:
- Methods with no side effects can be eliminated if their return values aren't used
- Methods with predictable results can be replaced with constants
- Methods with side effects must be preserved to maintain program behavior

## Conclusion

SmaliVM's safety mechanisms provide a secure sandbox for analyzing and executing Dalvik bytecode. By carefully controlling which code can be executed directly through reflection versus being emulated in a sandbox, SmaliVM enables sophisticated analysis and optimization while preventing unwanted side effects.

These mechanisms are crucial for tools like Simplify to properly analyze and optimize Android applications without actually running them in a full Android environment.

---

# Page: Class Management

# Class Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smalivm/src/main/java/org/cf/smalivm/ObjectInstantiator.java](smalivm/src/main/java/org/cf/smalivm/ObjectInstantiator.java)
- [smalivm/src/main/java/org/cf/smalivm/StaticFieldAccessor.java](smalivm/src/main/java/org/cf/smalivm/StaticFieldAccessor.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/NewInstanceOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/NewInstanceOp.java)
- [smalivm/src/main/java/org/cf/smalivm/type/ClassManager.java](smalivm/src/main/java/org/cf/smalivm/type/ClassManager.java)
- [smalivm/src/main/resources/framework_classes.cfg](smalivm/src/main/resources/framework_classes.cfg)
- [smalivm/src/test/java/org/cf/smalivm/context/ExecutionGrapherTest.java](smalivm/src/test/java/org/cf/smalivm/context/ExecutionGrapherTest.java)
- [smalivm/src/test/java/org/cf/util/ClassNameUtilsTest.java](smalivm/src/test/java/org/cf/util/ClassNameUtilsTest.java)

</details>



The SmaliVM Class Management system is responsible for loading, managing, and providing access to classes, methods, and fields during the execution of Dalvik bytecode. It provides the foundation for SmaliVM's ability to emulate Android applications without requiring a complete Android runtime environment.

This page focuses on how SmaliVM loads and manages classes, how different types are represented, and how the system provides access to class members. For information about safety mechanisms that determine when classes can be executed directly versus emulated, see [Safety Mechanisms](#2.3).

## Overview of Class Management

The `ClassManager` is the central component responsible for loading Smali files into Dexlib2 objects and making them available throughout SmaliVM. It maintains a collection of loaded classes and provides methods to access classes, methods, and fields.

```mermaid
graph TD
    A["ClassManager"] --> B["VirtualClass Management"]
    A --> C["Class Loading"]
    A --> D["Type Resolution"]
    A --> E["Framework Class Handling"]
    
    B --> B1["classNameToClass Map"]
    B --> B2["getVirtualClass()"]
    B --> B3["getMethod()"]
    
    C --> C1["SmaliFileFactory"]
    C --> C2["SmaliParser"]
    C --> C3["parseClass()"]
    
    D --> D1["getVirtualType()"]
    D --> D2["VirtualType Hierarchy"]
    
    E --> E1["Framework Detection"]
    E --> E2["Separate DexBuilder"]
    E --> E3["framework_classes.cfg"]
```

Sources: [smalivm/src/main/java/org/cf/smalivm/type/ClassManager.java:26-210]()

## Class Loading Process

Classes in SmaliVM are loaded lazily, meaning they are only parsed and initialized when needed. The process involves:

1. Discovering Smali files using SmaliFileFactory
2. Caching the Smali files based on class name
3. Parsing the Smali file into a BuilderClassDef when requested
4. Creating a VirtualClass from the BuilderClassDef

Different DexBuilders are used for framework and non-framework classes to prevent framework classes from being included in the output DEX file.

```mermaid
sequenceDiagram
    participant Client
    participant ClassManager as "ClassManager"
    participant SmaliFileFactory
    participant SmaliParser
    participant DexBuilder
    
    Client->>ClassManager: getVirtualClass("Lcom/example/Class;")
    ClassManager->>ClassManager: parseClassIfNecessary()
    
    alt Class is already loaded
        ClassManager-->>Client: Return cached VirtualClass
    else Class needs to be loaded
        ClassManager->>ClassManager: Get SmaliFile from cache
        ClassManager->>ClassManager: Determine if framework class
        
        alt Is framework class
            ClassManager->>DexBuilder: Use frameworkDexBuilder
        else Is non-framework class
            ClassManager->>DexBuilder: Use main dexBuilder
        end
        
        ClassManager->>SmaliParser: parse(smaliFile)
        SmaliParser-->>ClassManager: Return BuilderClassDef
        ClassManager->>ClassManager: Create VirtualClass
        ClassManager->>ClassManager: Cache VirtualClass
        ClassManager-->>Client: Return new VirtualClass
    end
```

Sources: [smalivm/src/main/java/org/cf/smalivm/type/ClassManager.java:179-208]()

## Type System

SmaliVM has a virtual type system that represents different kinds of types:

1. **VirtualClass** - Represents a class
2. **VirtualArray** - Represents an array type
3. **VirtualPrimitive** - Represents primitive types (int, boolean, etc.)

The `ClassManager` provides methods to get these types based on type signatures or references.

```mermaid
classDiagram
    VirtualType <|-- VirtualClass
    VirtualType <|-- VirtualArray
    VirtualType <|-- VirtualPrimitive
    
    ClassManager --> "many" VirtualType : manages
    
    class VirtualType {
        +getName() String
        +getClassManager() ClassManager
    }
    
    class VirtualClass {
        -BuilderClassDef classDef
        +getMethod(String) VirtualMethod
        +getField(String) VirtualField
    }
    
    class VirtualArray {
        -TypeReference typeReference
        +getElementType() VirtualType
    }
    
    class VirtualPrimitive {
        -TypeReference typeReference
    }
    
    class ClassManager {
        -HashMap~String, VirtualClass~ classNameToClass
        -Map~String, SmaliFile~ classNameToSmaliFile
        +getVirtualClass(String) VirtualClass
        +getVirtualType(String) VirtualType
        +getMethod(String) VirtualMethod
    }
```

Sources: [smalivm/src/main/java/org/cf/smalivm/type/ClassManager.java:129-158]()

## Framework and Non-Framework Classes

SmaliVM differentiates between framework classes (Android API classes) and non-framework classes (application-specific classes). This distinction is important for:

1. Using separate DexBuilders to avoid including framework classes in the output
2. Determining when to use reflection vs. emulation
3. Optimizing class loading and execution

The `SmaliFileFactory` is responsible for identifying framework classes using the configuration in `framework_classes.cfg`.

```mermaid
graph TD
    A["ClassManager"] -->|"uses"| B["SmaliFileFactory"]
    B -->|"reads"| C["framework_classes.cfg"]
    
    A -->|"provides"| D["getFrameworkClassNames()"]
    A -->|"provides"| E["getNonFrameworkClassNames()"]
    
    A -->|"maintains"| F["frameworkDexBuilder"]
    A -->|"maintains"| G["dexBuilder"]
    
    F -->|"interns"| H["Framework Classes"]
    G -->|"interns"| I["Non-Framework Classes"]
```

Sources: [smalivm/src/main/java/org/cf/smalivm/type/ClassManager.java:80-123](), [smalivm/src/main/resources/framework_classes.cfg:1-500]()

## Class Name Handling

SmaliVM uses several different formats for class names:

1. **Internal format** - Used by Dalvik (e.g., `Ljava/lang/String;`)
2. **Binary format** - Java class name format (e.g., `java.lang.String`)
3. **Source format** - Java source code format (e.g., `java.lang.String`)

The `ClassNameUtils` class provides utilities for converting between these formats.

```mermaid
graph LR
    A["Internal Format<br>(Ljava/lang/String;)"] -->|"internalToBinary()"| B["Binary Format<br>(java.lang.String)"]
    B -->|"binaryToInternal()"| A
    
    A -->|"internalToSource()"| C["Source Format<br>(java.lang.String)"]
    C -->|"sourceToInternal()"| A
    
    B -->|"binaryToSource()"| C
    C -->|"sourceToBinary()"| B
```

Sources: [smalivm/src/test/java/org/cf/util/ClassNameUtilsTest.java:1-244]()

## Accessing Static Fields

The `StaticFieldAccessor` component provides access to static fields of classes. It uses the safety configuration to determine whether to:

1. Access fields of safe classes directly using Java reflection
2. Access fields of unsafe classes through the SmaliVM emulation environment

```mermaid
graph TD
    A["StaticFieldAccessor"] -->|"uses"| B["VirtualMachine"]
    A -->|"accesses"| C["ClassState"]
    
    A -->|"provides"| D["getField()"]
    A -->|"provides"| E["putField()"]
    
    D -->|"if safe"| F["getSafeField()"]
    D -->|"if unsafe"| G["getLocalField()"]
    
    F -->|"uses"| H["Java Reflection"]
    G -->|"uses"| C
    
    E -->|"if safe"| I["Ignore or Log Warning"]
    E -->|"if unsafe"| J["assignField()"]
```

Sources: [smalivm/src/main/java/org/cf/smalivm/StaticFieldAccessor.java:1-79]()

## Object Instantiation

Creating new instances of classes is a key part of class management. The `NewInstanceOp` opcode implementation and `ObjectInstantiator` class handle this process.

For local classes, SmaliVM creates an `UninitializedInstance` object and triggers static initialization of the class. For safe framework classes, it can create actual Java objects.

```mermaid
graph TD
    A["NewInstanceOp"] -->|"creates"| B["UninitializedInstance"]
    A -->|"checks safety"| C["VirtualMachine.isSafe()"]
    
    C -->|"if safe"| D["No side effects"]
    C -->|"if unsafe"| E["Trigger static init"]
    
    F["ObjectInstantiator"] -->|"provides"| G["newInstance()"]
    
    G -->|"for enum"| H["newEnumInstance()"]
    G -->|"for class"| I["Use constructor"]
    
    I -->|"try"| J["Default constructor"]
    I -->|"fallback"| K["Other constructor"]
```

Sources: [smalivm/src/main/java/org/cf/smalivm/opcode/NewInstanceOp.java:1-56](), [smalivm/src/main/java/org/cf/smalivm/ObjectInstantiator.java:1-52]()

## Usage Patterns

The ClassManager provides several key services used throughout SmaliVM:

1. **Class access**: Getting virtual classes by name
2. **Method access**: Getting methods by signature or class/method combination
3. **Type resolution**: Converting type signatures to virtual types
4. **Framework detection**: Identifying if a class is a framework class

The following table shows common operations and their corresponding methods:

| Operation | Method | Description |
|-----------|--------|-------------|
| Get all class names | `getClassNames()` | Returns all loaded class names |
| Get framework classes | `getFrameworkClassNames()` | Returns names of framework classes |
| Get non-framework classes | `getNonFrameworkClassNames()` | Returns names of non-framework classes |
| Get a class | `getVirtualClass(String)` | Gets a virtual class by name |
| Get a method | `getMethod(String, String)` | Gets a method by class and method descriptor |
| Get a type | `getVirtualType(String)` | Gets a virtual type from a type signature |
| Check if framework class | `isFrameworkClass(VirtualType)` | Checks if a class is from the framework |
| Check if safe framework class | `isSafeFrameworkClass(VirtualType)` | Checks if a framework class is safe to execute |

Sources: [smalivm/src/main/java/org/cf/smalivm/type/ClassManager.java:63-167]()

## Integration with SmaliVM

The ClassManager is a core component of SmaliVM and is integrated with many other subsystems:

```mermaid
graph TD
    A["ClassManager"] --> B["VirtualMachine"]
    B --> C["ExecutionGraph"]
    B --> D["MethodExecutor"]
    
    A -->|"provides classes to"| D
    A -->|"provides types to"| E["OpFactory"]
    A -->|"provides methods to"| F["MethodReflector"]
    
    G["StaticFieldAccessor"] -->|"uses"| A
    H["NewInstanceOp"] -->|"uses"| A
    
    I["SmaliVM Core"] -->|"initializes"| A
    J["Config Files"] -->|"configures"| A
```

Sources: [smalivm/src/main/java/org/cf/smalivm/type/ClassManager.java:26-210](), [smalivm/src/main/java/org/cf/smalivm/StaticFieldAccessor.java:1-79](), [smalivm/src/main/java/org/cf/smalivm/opcode/NewInstanceOp.java:1-56]()

## Summary

The ClassManager is a central component of SmaliVM that provides critical services for loading and accessing classes, methods, and fields. It enables SmaliVM to execute Android applications without requiring a full Android runtime environment by providing virtualized access to the class system.

By distinguishing between framework and non-framework classes and implementing different handling strategies for each, the ClassManager helps optimize performance and ensures accurate emulation of Android applications.

---

# Page: Opcode Implementation

# Opcode Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demoapp/src/main/java/org/cf/demoapp/Main.java](demoapp/src/main/java/org/cf/demoapp/Main.java)
- [smalivm/src/main/java/org/cf/smalivm/MethodExecutor.java](smalivm/src/main/java/org/cf/smalivm/MethodExecutor.java)
- [smalivm/src/main/java/org/cf/smalivm/MethodReflector.java](smalivm/src/main/java/org/cf/smalivm/MethodReflector.java)
- [smalivm/src/main/java/org/cf/smalivm/NodeExecutor.java](smalivm/src/main/java/org/cf/smalivm/NodeExecutor.java)
- [smalivm/src/main/java/org/cf/smalivm/VirtualMachine.java](smalivm/src/main/java/org/cf/smalivm/VirtualMachine.java)
- [smalivm/src/main/java/org/cf/smalivm/context/ExecutionContext.java](smalivm/src/main/java/org/cf/smalivm/context/ExecutionContext.java)
- [smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java](smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/ConstOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/ConstOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/FillArrayDataOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/FillArrayDataOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/FilledNewArrayOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/FilledNewArrayOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/GotoOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/GotoOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/IfOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/IfOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/NewArrayOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/NewArrayOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/SGetOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/SGetOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/SPutOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/SPutOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/SwitchOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/SwitchOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/SwitchPayloadOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/SwitchPayloadOp.java)
- [smalivm/src/main/java/org/cf/util/Utils.java](smalivm/src/main/java/org/cf/util/Utils.java)
- [smalivm/src/test/java/org/cf/smalivm/VMTester.java](smalivm/src/test/java/org/cf/smalivm/VMTester.java)

</details>



This page documents how Dalvik virtual machine opcodes are implemented within SmaliVM, providing the foundation for executing and analyzing Android bytecode. For information about the overall execution model, see [Execution Model](#2.1), and for state management during execution, see [State Management](#2.2).

## Overview of Opcode Architecture

SmaliVM implements Dalvik bytecode operations through a hierarchy of opcode classes. Each opcode class handles a specific Dalvik instruction type, reading from and writing to the execution context and method state as needed.

```mermaid
classDiagram
    class Op {
        +execute(ExecutionNode, Context)
        +getName(): String
        +getAddress(): int
        +getSideEffectLevel(): SideEffect.Level
    }
    
    Op <|-- ExecutionContextOp
    Op <|-- MethodStateOp
    
    ExecutionContextOp <|-- InvokeOp
    ExecutionContextOp <|-- SGetOp
    ExecutionContextOp <|-- SPutOp
    
    MethodStateOp <|-- ConstOp
    MethodStateOp <|-- IfOp
    MethodStateOp <|-- NewArrayOp
    MethodStateOp <|-- GotoOp
    MethodStateOp <|-- SwitchOp
    MethodStateOp <|-- FilledNewArrayOp
    
    class ExecutionContextOp {
        +execute(ExecutionNode, ExecutionContext)
    }
    
    class MethodStateOp {
        +execute(ExecutionNode, MethodState)
    }
```

Sources:
- [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java:24-552]()
- [smalivm/src/main/java/org/cf/smalivm/opcode/IfOp.java:11-118]()
- [smalivm/src/main/java/org/cf/smalivm/opcode/NewArrayOp.java:12-81]()

## Opcode Categories

SmaliVM implements various categories of Dalvik opcodes:

| Category | Examples | Purpose |
|----------|----------|---------|
| Method Operations | InvokeOp | Invoke methods (static, virtual, etc.) |
| Field Operations | SGetOp, SPutOp | Get/set static fields |
| Control Flow | IfOp, GotoOp, SwitchOp | Control execution branching |
| Data Operations | ConstOp, NewArrayOp | Create and manipulate data |
| Array Operations | FilledNewArrayOp, FillArrayDataOp | Create and populate arrays |

Sources:
- [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java:24-552]()
- [smalivm/src/main/java/org/cf/smalivm/opcode/ConstOp.java:13-153]()
- [smalivm/src/main/java/org/cf/smalivm/opcode/GotoOp.java:7-27]()

## Opcode Execution Flow

When SmaliVM executes a method, it processes each opcode through a coordinated flow between several components:

```mermaid
sequenceDiagram
    participant VM as "VirtualMachine"
    participant ME as "MethodExecutor"
    participant NE as "NodeExecutor"
    participant Node as "ExecutionNode"
    participant Op as "Op (e.g., InvokeOp)"
    participant Context as "ExecutionContext"
    participant State as "MethodState"
    
    VM->>ME: execute()
    loop Until stack is empty
        ME->>NE: execute(node)
        NE->>Node: execute()
        Node->>Op: execute(node, context)
        Note over Op: Read inputs from registers/state
        Op->>Context: readState/fields
        Context->>State: readRegister(n)
        State-->>Op: HeapItem (value, type)
        Note over Op: Perform operation
        Note over Op: Update state
        Op->>State: assignRegister(dest, value, type)
        Note over Op: Handle control flow
        Op->>Node: setChildLocations(locations)
        Note over Op: Handle exceptions if needed
        Op->>Node: setException(exception)
        Node-->>NE: return
        NE->>NE: spawnChildren(graph, node)
        NE-->>ME: return
        ME->>ME: stack.addAll(node.getChildren())
    end
    ME-->>VM: return ExecutionGraph
```

Sources:
- [smalivm/src/main/java/org/cf/smalivm/VirtualMachine.java:56-87]()
- [smalivm/src/main/java/org/cf/smalivm/MethodExecutor.java:36-54]()
- [smalivm/src/main/java/org/cf/smalivm/NodeExecutor.java:71-109]()

## Opcode Creation

Opcodes are created by an `OpCreator` during the construction of the `ExecutionGraph`. For each instruction location in the method, the OpCreator instantiates the appropriate Op implementation based on the instruction type.

```mermaid
flowchart TD
    A["VirtualMachine.execute()"] --> B["new ExecutionGraph(vm, method)"]
    B --> C["buildAddressToLocation()"]
    B --> D["buildLocationToNodePile()"]
    D --> E["getOpCreator(vm, addressToLocation)"]
    E --> F["new OpCreator(vm, addressToLocation)"]
    D --> G["For each location"]
    G --> H["opCreator.create(location)"]
    H --> I["new ExecutionNode(op)"]
    I --> J["locationToNodePile.put(location, pile)"]
```

Sources:
- [smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java:58-99]()

## Key Opcode Implementations

### InvokeOp (Method Invocation)

`InvokeOp` is one of the most complex opcode implementations, handling method invocation in SmaliVM. It supports:

1. Local method execution within SmaliVM
2. Reflection of real Java methods
3. Emulation of specific methods

The execution flow of `InvokeOp` includes:

1. Analyzing parameter types
2. Resolving target method (for virtual invocations)
3. Attempting reflection or emulation for safe methods
4. Building a new execution context for the callee method
5. Executing the method locally if needed
6. Propagating return values and side effects back to caller

```mermaid
flowchart TD
    A["InvokeOp.execute()"] --> B{"Is Object.<init>?"}
    B -->|Yes| C["executeLocalObjectInit()"]
    B -->|No| D{"Is array.clone()?"}
    D -->|Yes| E["executeArrayClone()"]
    D -->|No| F["analyzeParameterTypes()"]
    F --> G{"Is virtual invoke?"}
    G -->|Yes| H["resolveTargetMethod()"]
    G -->|No| I["Use original method"]
    H --> J["Get target signature"]
    I --> J
    J --> K{"Is method safe/emulatable?"}
    K -->|Yes| L{"All arguments known?"}
    L -->|Yes| M["executeNonLocalMethod()"]
    L -->|No| N["assumeMaximumUnknown()"]
    K -->|No| O{"Is unsafe framework method?"}
    O -->|Yes| P["assumeMaximumUnknown()"]
    O -->|No| Q{"Has implementation?"}
    Q -->|No| R["assumeMaximumUnknown()"]
    Q -->|Yes| S["buildLocalCalleeContext()"]
    S --> T["executeLocalMethod()"]
```

Sources:
- [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java:52-137]()
- [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java:428-445]()
- [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java:475-522]()

### IfOp (Conditional Branching)

`IfOp` handles conditional branching in the bytecode:

1. Reads values from registers
2. Compares values based on condition type (equal, less than, etc.)
3. Sets appropriate child location based on comparison result
4. Handles ambiguous conditions (unknown values) by exploring all paths

```java
@Override
public void execute(ExecutionNode node, MethodState mState) {
    HeapItem lhsItem = mState.readRegister(register1);
    HeapItem rhsItem = compareToZero ? new HeapItem(0, "I") : mState.readRegister(register2);

    // Ambiguous predicate. Return to add both possible branches as children.
    if (lhsItem.isUnknown() || rhsItem.isUnknown()) {
        return;
    }

    // ... comparison logic ...
    
    int childIndex = isTrue(ifType, cmp) ? 1 : 0;
    node.setChildLocations(getChildren()[childIndex]);
}
```

Sources:
- [smalivm/src/main/java/org/cf/smalivm/opcode/IfOp.java:61-100]()

### ConstOp (Constants)

`ConstOp` loads constant values into registers:

1. Supports different types of constants (integer, string, class reference, etc.)
2. Creates the appropriate Java object based on constant type
3. Assigns the object to the destination register

Sources:
- [smalivm/src/main/java/org/cf/smalivm/opcode/ConstOp.java:53-64]()
- [smalivm/src/main/java/org/cf/smalivm/opcode/ConstOp.java:102-117]()

### NewArrayOp (Array Creation)

`NewArrayOp` creates new array instances:

1. Reads the length from a register
2. Creates an array of the specified type and length
3. Handles unknown values by creating an UnknownValue
4. Assigns the array to the destination register

Sources:
- [smalivm/src/main/java/org/cf/smalivm/opcode/NewArrayOp.java:32-45]()
- [smalivm/src/main/java/org/cf/smalivm/opcode/NewArrayOp.java:52-67]()

## Handling Special Cases

### Exception Handling

Opcodes can set exceptions during execution, which are handled by the NodeExecutor:

1. If an opcode encounters an exceptional condition, it can call `node.setException(exception)`
2. The NodeExecutor checks for exceptions and resolves the appropriate exception handler
3. If an exception handler exists, execution continues at that address
4. If no handler exists, an UnhandledVirtualException is thrown

Sources:
- [smalivm/src/main/java/org/cf/smalivm/NodeExecutor.java:40-69]()
- [smalivm/src/main/java/org/cf/smalivm/NodeExecutor.java:80-105]()

### Unknown Values and Ambiguous Execution

SmaliVM handles ambiguous situations by exploring multiple execution paths:

1. When a register contains an `UnknownValue`, operations that depend on it explore all possible outcomes
2. For example, `IfOp` will follow both true and false branches if the condition is unknown
3. The ExecutionGraph maintains all possible execution paths
4. When querying results, a "consensus" is determined across all paths

Sources:
- [smalivm/src/main/java/org/cf/smalivm/opcode/IfOp.java:66-69]()
- [smalivm/src/main/java/org/cf/smalivm/context/ExecutionGraph.java:399-443]()

### Side Effect Tracking

Opcodes declare their side effect level, which is used for optimization:

- `NONE` - No side effects
- `WEAK` - Modifies only local state
- `STRONG` - Has significant side effects (e.g., I/O, class loading)

This information is used to determine which optimizations are safe to apply.

Sources:
- [smalivm/src/main/java/org/cf/smalivm/opcode/SPutOp.java:60-63]()
- [smalivm/src/main/java/org/cf/smalivm/opcode/InvokeOp.java:147-150]()

## Testing Opcode Implementations

SmaliVM includes a testing framework to verify opcode behavior:

```mermaid
flowchart TD
    A["VMTester.test()"] --> B["execute(className, methodSignature, initialState)"]
    B --> C["VM.execute(context)"]
    C --> D["testState(graph, expectedState)"]
    D --> E["testRegisterState(graph, registers)"]
    D --> F["testClassState(graph, fields)"]
```

The testing framework allows:
1. Setting up initial register and field values
2. Executing a method with those values
3. Verifying the resulting register and field values
4. Testing correct visitation of instructions

Sources:
- [smalivm/src/test/java/org/cf/smalivm/VMTester.java:126-133]()
- [smalivm/src/test/java/org/cf/smalivm/VMTester.java:135-140]()
- [smalivm/src/test/java/org/cf/smalivm/VMTester.java:142-152]()

## Conclusion

SmaliVM's opcode implementation provides a flexible and comprehensive system for executing Dalvik bytecode without a real Android environment. This enables powerful analysis and optimization capabilities by:

1. Faithfully emulating instruction behavior
2. Tracking execution state across multiple paths
3. Handling ambiguous conditions and unknown values
4. Isolating potentially unsafe operations
5. Tracking side effects for optimization purposes

This system forms the backbone of Simplify's ability to analyze and deobfuscate Android applications.

---

# Page: Simplify Optimizer

# Simplify Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simplify/src/main/java/org/cf/simplify/ConstantBuilder.java](simplify/src/main/java/org/cf/simplify/ConstantBuilder.java)
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java](simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java)
- [simplify/src/main/java/org/cf/simplify/Launcher.java](simplify/src/main/java/org/cf/simplify/Launcher.java)
- [simplify/src/main/java/org/cf/simplify/Main.java](simplify/src/main/java/org/cf/simplify/Main.java)
- [simplify/src/main/java/org/cf/simplify/Optimizer.java](simplify/src/main/java/org/cf/simplify/Optimizer.java)
- [simplify/src/main/java/org/cf/simplify/SimplifyOptions.java](simplify/src/main/java/org/cf/simplify/SimplifyOptions.java)
- [simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java](simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java)
- [simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java](simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java)
- [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java](simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java)
- [smalivm/src/main/java/org/cf/smalivm/VirtualMachineFactory.java](smalivm/src/main/java/org/cf/smalivm/VirtualMachineFactory.java)
- [smalivm/src/main/java/org/cf/smalivm/dex/SmaliParser.java](smalivm/src/main/java/org/cf/smalivm/dex/SmaliParser.java)
- [smalivm/src/test/java/org/cf/smalivm/dex/SmaliParserTest.java](smalivm/src/test/java/org/cf/smalivm/dex/SmaliParserTest.java)

</details>



The Simplify Optimizer is the core component of the Simplify project responsible for transforming and optimizing Dalvik bytecode. It applies various optimization strategies to make Android applications more readable, efficient, and less obfuscated. This document covers the architecture, operation, and strategies employed by the optimizer.

For information about the execution model that powers these optimizations, see [SmaliVM Core](#2).

## Architecture Overview

The Simplify Optimizer works by manipulating execution graphs generated by SmaliVM. It applies a series of optimization strategies that transform the code while preserving its functionality.

### Optimizer Component Architecture

```mermaid
classDiagram
    class Optimizer {
        -ExecutionGraphManipulator manipulator
        -VirtualMethod method
        -List~OptimizationStrategy~ reoptimizeStrategies
        -List~OptimizationStrategy~ reexecuteStrategies
        -boolean madeAnyChanges
        -boolean shouldReexecute
        +simplify(maxPasses)
        +madeChanges()
        +shouldReexecute()
        +getOptimizationCounts()
    }
    
    class ExecutionGraphManipulator {
        -DexBuilder dexBuilder
        -MutableMethodImplementation implementation
        -VirtualMethod method
        -VirtualMachine vm
        +addInstruction()
        +removeInstruction()
        +replaceInstruction()
        +getInstruction()
        +getNodePile()
    }
    
    class OptimizationStrategy {
        <<interface>>
        +perform()
        +getOptimizationCounts()
    }
    
    class ConstantPropagationStrategy {
        +perform()
    }
    
    class DeadRemovalStrategy {
        -boolean removeWeak
        +perform()
    }
    
    class PeepholeStrategy {
        +perform()
    }
    
    class UnreflectionStrategy {
        +perform()
    }
    
    Optimizer --> ExecutionGraphManipulator : uses
    Optimizer --> OptimizationStrategy : applies
    OptimizationStrategy <|.. ConstantPropagationStrategy
    OptimizationStrategy <|.. DeadRemovalStrategy
    OptimizationStrategy <|.. PeepholeStrategy
    OptimizationStrategy <|.. UnreflectionStrategy
    OptimizationStrategy --> ExecutionGraphManipulator : manipulates
```

Sources: [simplify/src/main/java/org/cf/simplify/Optimizer.java:22-145](), [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:28-455]()

The Optimizer is constructed with an ExecutionGraph (created by SmaliVM), a VirtualMethod, a VirtualMachine, and a DexBuilder. It creates and applies a set of optimization strategies to transform the code, making multiple passes until no further optimizations can be made.

## Optimization Process

The optimization process is iterative, applying multiple strategies in sequence until the code stabilizes or reaches a maximum number of passes.

### Optimization Workflow

```mermaid
flowchart TD
    A["Launcher"] -->|"Creates and executes"| B["SmaliVM"]
    B -->|"Generates"| C["ExecutionGraph"]
    C -->|"Input to"| D["Optimizer"]
    D -->|"Creates"| E["ExecutionGraphManipulator"]
    D -->|"Applies"| F["Optimization Strategies"]
    
    subgraph "Optimization Passes"
        F -->|"Multiple passes"| G["Optimized Code"]
        G -->|"If changes made"| F
    end
    
    E <-->|"Used by"| F
    F -->|"No more changes or max passes reached"| H["Final Optimized Code"]
    H -->|"Writes to"| I["Output DEX"]
```

Sources: [simplify/src/main/java/org/cf/simplify/Launcher.java:218-233](), [simplify/src/main/java/org/cf/simplify/Optimizer.java:100-120]()

The optimization process is managed by the `simplify()` method in the Optimizer class, which:

1. Applies each optimization strategy in the `reoptimizeStrategies` list
2. Applies each strategy in the `reexecuteStrategies` list
3. Continues making passes until no changes are made or the maximum number of passes is reached
4. Updates optimization statistics

## Optimization Strategies

The Simplify Optimizer implements four primary optimization strategies:

### 1. Constant Propagation

Replaces variables with their known constant values, simplifying expressions and enabling further optimizations.

### 2. Dead Code Removal

Eliminates unreachable or unused code, including:
- Unused variables and assignments
- Unreachable conditional branches
- Empty methods
- No-op instructions

The DeadRemovalStrategy can be configured with the `removeWeak` option, which determines whether code with weak side effects should be removed.

### 3. Peephole Optimizations

Performs small, localized optimizations on code patterns:

```mermaid
flowchart TD
    A["PeepholeStrategy"] -->|"Performs"| B["Local optimizations"]
    
    subgraph "Peephole Optimizations"
        C["Class.forName() → const-class"]
        D["Remove redundant check-cast"]
        E["Replace String constructors"]
        F["Replace constant predicates"]
        G["Replace Object.getClass()"]
    end
    
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
```

Sources: [simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:35-392]()

Key peephole optimizations include:

1. **Class.forName replacement**: Converts `Class.forName("java.lang.String")` to direct `const-class` instructions
2. **Check-cast removal**: Removes redundant type checks
3. **String constructor inlining**: Replaces string construction with constants
4. **Constant predicate optimization**: Simplifies if-conditions with known results
5. **Object.getClass optimization**: Replaces with direct class references

### 4. Unreflection

Converts Java reflection API calls to direct method invocations and field accesses:

```mermaid
flowchart TD
    A["UnreflectionStrategy"] -->|"Converts reflection to"| B["Direct calls"]
    
    subgraph "Unreflection Targets"
        C["Method.invoke()"]
        D["Field.get()"]
    end
    
    B --> C
    B --> D
    
    C -->|"Becomes"| E["invoke-direct/virtual/static"]
    D -->|"Becomes"| F["iget/sget instructions"]
```

Sources: [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java:36-523]()

Unreflection makes code more readable by replacing complex reflection patterns with equivalent direct calls. This is particularly valuable for deobfuscating code that uses reflection to hide its functionality.

## Execution Graph Manipulation

All optimization strategies use the ExecutionGraphManipulator to modify the code's execution graph:

```mermaid
classDiagram
    class ExecutionGraphManipulator {
        +addInstruction(address, instruction)
        +removeInstruction(address)
        +replaceInstruction(address, instruction)
        +getInstruction(address)
        +getRegisterConsensus(address, register)
        +wasAddressReached(address)
    }
    
    class OptimizationStrategy {
        <<interface>>
        +perform()
    }
    
    OptimizationStrategy --> ExecutionGraphManipulator : uses
    
    note for ExecutionGraphManipulator "Extends ExecutionGraph\nand provides methods\nto modify it"
```

Sources: [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:28-455]()

The ExecutionGraphManipulator provides methods to:

1. Add new instructions to the execution graph
2. Remove instructions from the graph
3. Replace instructions with optimized versions
4. Query information about instructions and register values
5. Rebuild the graph and execution contexts after modifications

This component is crucial as it handles the complex task of maintaining execution state and context while transforming the code.

## Constant Building

The ConstantBuilder utility class supports optimization strategies by creating appropriate instructions for different constant types:

```mermaid
classDiagram
    class ConstantBuilder {
        +buildConstant(value, register)
        +buildConstant(value, type, register, dexBuilder)
    }
    
    class OptimizationStrategy {
        <<interface>>
    }
    
    OptimizationStrategy --> ConstantBuilder : uses
```

Sources: [simplify/src/main/java/org/cf/simplify/ConstantBuilder.java:32-218]()

The ConstantBuilder can create appropriate constant instructions for different value types, including:
- Integers (with various size optimizations)
- Floating point numbers
- Strings
- Class references
- Boolean values
- Other primitive types

## Configuration and Usage

The Simplify Optimizer can be configured through the SimplifyOptions class, which provides various settings to control the optimization process:

| Option | Description | Default |
|--------|-------------|---------|
| maxOptimizationPasses | Maximum number of optimization passes per method | 100 |
| removeWeak | Whether to remove code with weak side effects | true |
| includeFilter | Regex pattern to include specific classes/methods | null |
| excludeFilter | Regex pattern to exclude specific classes/methods | null |
| maxAddressVisits | Max times an address can be visited (prevents infinite loops) | 10000 |
| maxCallDepth | Maximum depth of method calls | 50 |
| maxMethodVisits | Maximum instructions executed per method | 1,000,000 |
| maxExecutionTime | Maximum execution time per method (seconds) | 300 |

Sources: [simplify/src/main/java/org/cf/simplify/SimplifyOptions.java:12-237](), [simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java:1-206]()

## Integration with Launcher

The Simplify Launcher coordinates the optimization process:

```mermaid
sequenceDiagram
    participant Launcher
    participant VM as VirtualMachine
    participant Optimizer
    participant EGM as ExecutionGraphManipulator
    
    Launcher->>VM: execute(method)
    VM-->>Launcher: executionGraph
    Launcher->>Optimizer: new Optimizer(executionGraph, method, vm, dexBuilder)
    Launcher->>Optimizer: simplify(maxOptimizationPasses)
    
    activate Optimizer
    Optimizer->>EGM: new ExecutionGraphManipulator(graph, method, vm, dexBuilder)
    
    loop Until no more changes or max passes reached
        Optimizer->>Optimizer: Apply reoptimizeStrategies
        Optimizer->>Optimizer: Apply reexecuteStrategies
    end
    
    Optimizer-->>Launcher: optimization results
    deactivate Optimizer
    
    Launcher->>VM: updateInstructionGraph(method)
```

Sources: [simplify/src/main/java/org/cf/simplify/Launcher.java:175-243]()

The Launcher:
1. Uses SmaliVM to execute methods and generate execution graphs
2. Creates an Optimizer for each method
3. Invokes the simplify() method with the configured maximum passes
4. Updates the VM's instruction graph with the optimized code
5. Repeats as needed for methods that require re-execution

## Summary

The Simplify Optimizer is a powerful component for transforming and optimizing Android DEX/APK code. By applying multiple optimization strategies through an execution graph manipulator, it can significantly improve code readability and efficiency while removing obfuscation techniques. The optimizer's ability to convert reflection to direct calls and propagate constants makes it particularly effective for deobfuscation tasks.

---

# Page: Execution Graph Manipulation

# Execution Graph Manipulation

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



## Purpose and Scope

This document explains the Execution Graph Manipulation system in Simplify, which is responsible for modifying method execution graphs during the optimization process. It serves as the critical link between the analysis capabilities of SmaliVM and the optimization strategies applied by Simplify. For information about the specific optimization strategies themselves, see [Optimization Strategies](#3.2).

The Execution Graph Manipulator provides a controlled interface for making structural changes to the execution graph while maintaining execution semantics and ensuring the resulting Dalvik bytecode remains valid.

## Execution Graph Manipulator Overview

The `ExecutionGraphManipulator` class extends the `ExecutionGraph` from SmaliVM and adds the ability to modify the graph structure while preserving execution state. This is one of the most crucial components of the Simplify system, as it enables all optimization transformations.

```mermaid
classDiagram
    class ExecutionGraph {
        +getNodePile(address)
        +getTemplateNode(address)
        +getAddresses()
        +wasAddressReached(address)
    }
    
    class ExecutionGraphManipulator {
        -DexBuilder dexBuilder
        -MutableMethodImplementation implementation
        -VirtualMethod method
        -VirtualMachine vm
        -Set~MethodLocation~ recreateLocations
        -List~MethodLocation~ reexecuteLocations
        -OpCreator opCreator
        +addInstruction(address, instruction)
        +removeInstruction(address)
        +replaceInstruction(address, instruction)
        +getAvailableRegisters(address)
        +getParentAddresses(address)
        -rebuildGraph()
        -recreateAndExecute()
    }
    
    ExecutionGraph <|-- ExecutionGraphManipulator
```

Sources: [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:28-455]()

## Core Components and Relationships

The Execution Graph Manipulation system interacts with multiple components to enable code optimization:

```mermaid
graph TD
    subgraph "Execution Graph Manipulation System"
        A["ExecutionGraphManipulator"] --> B["OpCreator"]
        A --> C["MutableMethodImplementation"]
        A --> D["DexBuilder"]
        
        E["OptimizationStrategy<br>Interface"] --> A
        F["ConstantBuilder"] --> A
    end
    
    subgraph "Optimization Strategies"
        G["ConstantPropagation<br>Strategy"] --> E
        H["DeadRemovalStrategy"] --> E
        I["UnreflectionStrategy"] --> E
        J["PeepholeStrategy"] --> E
    end
    
    subgraph "SmaliVM Core"
        K["ExecutionGraph"] --> A
        L["ExecutionNode"] --> K
        M["ExecutionContext"] --> L
        N["MethodState"] --> M
        O["Op"] --> L
    end
```

Sources: 
- [simplify/src/main/java/org/cf/simplify/Optimizer.java:29-62]()
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:30-45]()
- [simplify/src/main/java/org/cf/simplify/strategy/OptimizationStrategy.java]()

## Graph Structure and Representation

The execution graph is a complex structure that models all possible execution paths through a method. Understanding its components is crucial to successful manipulation:

```mermaid
graph TD
    A["ExecutionGraph"] -->|"contains"| B["NodePile (list of nodes at same address)"]
    B -->|"contains"| C["ExecutionNode"]
    C -->|"has"| D["Op (operation)"]
    C -->|"has"| E["ExecutionContext"]
    C -->|"points to"| F["Parent Node"]
    C -->|"has list of"| G["Child Nodes"]
    D -->|"has"| H["MethodLocation"]
    H -->|"has"| I["BuilderInstruction"]
    H -->|"has"| J["Labels (branch targets)"]
    E -->|"contains"| K["MethodState"]
    K -->|"tracks"| L["Register values"]
    
    M["addressToLocation Map"] -->|"maps"| H
    N["locationToNodePile Map"] -->|"maps"| B
```

Key concepts:
- **Address**: The bytecode offset of an instruction
- **MethodLocation**: Dexlib2 representation of an instruction location
- **NodePile**: Multiple execution nodes at the same address (representing different execution paths)
- **Op**: The operation to be performed (e.g., invoke, move, return)
- **ExecutionContext**: The state at a particular point in execution

Sources: 
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:30-45]()
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:209-267]()

## Manipulation Operations

The `ExecutionGraphManipulator` provides several key operations for modifying the execution graph:

### Adding Instructions

```mermaid
sequenceDiagram
    participant S as Strategy
    participant M as ExecutionGraphManipulator
    participant I as MutableMethodImplementation
    participant G as Graph State
    
    S->>M: addInstruction(address, instruction)
    M->>I: addInstruction(index, instruction)
    M->>M: rebuildGraph()
    M->>G: addToNodePile(newLocation)
    M->>M: recreateAndExecute()
```

When adding an instruction, the manipulator:
1. Adds the instruction to the method implementation
2. Updates address mappings
3. Creates new execution nodes for the instruction
4. Re-executes affected nodes to maintain execution state

Sources:
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:58-76]()
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:209-229]()

### Removing Instructions

```mermaid
sequenceDiagram
    participant S as Strategy
    participant M as ExecutionGraphManipulator
    participant I as MutableMethodImplementation
    participant G as Graph State
    
    S->>M: removeInstruction(address)
    M->>M: getLocation(address)
    M->>I: removeInstruction(index)
    M->>M: removeEmptyTryCatchBlocks()
    M->>M: rebuildGraph()
    M->>G: removeFromNodePile(location)
    M->>M: recreateAndExecute()
```

When removing an instruction, the manipulator:
1. Removes the instruction from the method implementation
2. Updates try-catch blocks if needed
3. Maintains parent-child relationships between execution nodes
4. Re-executes affected nodes to maintain execution state

Sources:
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:164-181]()
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:421-452]()

### Replacing Instructions

```mermaid
sequenceDiagram
    participant S as Strategy
    participant M as ExecutionGraphManipulator
    participant G as Graph State
    
    S->>M: replaceInstruction(address, newInstruction)
    M->>M: addInstruction(address, newInstruction)
    M->>M: removeInstruction(address + newInstruction.codeUnits)
    M->>G: rebuildGraph()
    M->>M: recreateAndExecute()
```

Replacing an instruction is implemented as:
1. Adding the new instruction at the address of the old one
2. Removing the old instruction
3. Rebuilding the graph and updating state

Sources:
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:183-198]()

### Managing Register State

A key aspect of the manipulator is tracking register usage to ensure transformations maintain correct program behavior. The `getAvailableRegisters` method is used by optimization strategies to find registers that can be safely used:

```mermaid
flowchart TD
    A["getAvailableRegisters(address)"] --> B{"Has child nodes?"}
    B -->|"No"| C["Return all registers"]
    B -->|"Yes"| D["Collect all children recursively"]
    D --> E["Check which registers are read/assigned"]
    E --> F["Return registers not read"]
```

Sources:
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:78-118]()

## Optimization Strategy Integration

The `ExecutionGraphManipulator` is the primary tool used by all optimization strategies. Here's how different strategies interact with it:

### Strategy Pattern Implementation

```mermaid
classDiagram
    class OptimizationStrategy {
        <<interface>>
        +boolean perform()
        +Map~String,Integer~ getOptimizationCounts()
    }
    
    class ConstantPropagationStrategy {
        -ExecutionGraphManipulator manipulator
        +boolean perform()
    }
    
    class DeadRemovalStrategy {
        -ExecutionGraphManipulator manipulator
        +boolean perform()
    }
    
    class PeepholeStrategy {
        -ExecutionGraphManipulator manipulator
        +boolean perform()
    }
    
    class UnreflectionStrategy {
        -ExecutionGraphManipulator manipulator
        +boolean perform()
    }
    
    OptimizationStrategy <|.. ConstantPropagationStrategy
    OptimizationStrategy <|.. DeadRemovalStrategy
    OptimizationStrategy <|.. PeepholeStrategy
    OptimizationStrategy <|.. UnreflectionStrategy
```

Sources:
- [simplify/src/main/java/org/cf/simplify/strategy/OptimizationStrategy.java]()
- [simplify/src/main/java/org/cf/simplify/Optimizer.java:29-62]()

### Optimization Process Flow

```mermaid
sequenceDiagram
    participant L as Launcher
    participant O as Optimizer
    participant S as Strategy
    participant M as ExecutionGraphManipulator
    
    L->>O: simplify(maxPasses)
    loop Until no more changes or maxPasses reached
        O->>S: perform()
        S->>M: getAddresses()
        S->>M: getNodePile(address)
        S->>M: getRegisterConsensus(address, register)
        S->>M: replaceInstruction(address, newInstruction)
        S->>O: Return true if changes made
    end
    O->>L: Return optimization results
```

Sources:
- [simplify/src/main/java/org/cf/simplify/Optimizer.java:100-117]()

## Graph Rebuilding and State Maintenance

One of the most critical aspects of the `ExecutionGraphManipulator` is maintaining execution state as the graph structure changes. This is handled through the `rebuildGraph` and `recreateAndExecute` methods:

```mermaid
flowchart TD
    A["rebuildGraph()"] --> B["Find added/removed<br>MethodLocations"]
    B --> C["Update addressToLocation<br>and locationToNodePile maps"]
    C --> D["recreateAndExecute()"]
    
    D --> E["Recreate Ops for changed locations"]
    E --> F["Re-execute nodes with<br>updated contexts"]
    F --> G["Clear location lists"]
```

The recreate and execute process ensures that after structural changes:
1. All affected operations are properly instantiated
2. Execution state is propagated through the modified graph
3. Register and heap values remain consistent

This is essential for optimization strategies to make valid transformations without breaking execution semantics.

Sources:
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:333-354]()
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:272-331]()

## Handling Special Cases

The `ExecutionGraphManipulator` must handle several special cases to ensure correct behavior:

### Try-Catch Blocks

```mermaid
flowchart TD
    A["removeEmptyTryCatchBlocks()"] --> B["Iterate through try blocks"]
    B --> C{"Is try block empty?"}
    C -->|"Yes"| D["Remove try block"]
    C -->|"No"| E["Keep try block"]
```

Empty try-catch blocks are removed to ensure the resulting DEX file is valid.

Sources:
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:357-405]()

### Special Operations

Special handling is required for operations like:
- `NewInstanceOp` and `InvokeOp` which have side effects
- Switch and array payload operations
- Branch operations that have targets (labels)

Each of these requires specific handling during manipulation to maintain correct behavior.

Sources:
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:286-307]()

## Example: Constant Propagation

To see how the `ExecutionGraphManipulator` is used in practice, here's how the `ConstantPropagationStrategy` uses it:

```mermaid
flowchart TD
    A["ConstantPropagationStrategy.perform()"] --> B["Get valid addresses"]
    B --> C["Filter addresses where constants<br>can be propagated"]
    C --> D["For each address"]
    D --> E["Build constant instruction"]
    E --> F["Replace or add instruction"]
    F --> G["Update optimization count"]
```

1. The strategy identifies addresses where constant values are known
2. It uses `ConstantBuilder` to create instructions that load those constants
3. It uses the manipulator to replace the original instructions with constant loads

Sources:
- [simplify/src/main/java/org/cf/simplify/strategy/ConstantPropagationStrategy.java:36-109]()

## Summary

The Execution Graph Manipulation system is the core mechanism that enables Simplify to transform Android bytecode. By providing a controlled way to modify the execution graph while maintaining execution semantics, it allows optimization strategies to perform powerful transformations like constant propagation, dead code removal, and reflection optimization.

The key to its effectiveness is the careful handling of execution state during graph modifications, ensuring that the resulting bytecode remains valid and semantically equivalent to the original.

---

# Page: Optimization Strategies

# Optimization Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simplify/src/main/java/org/cf/simplify/ConstantBuilder.java](simplify/src/main/java/org/cf/simplify/ConstantBuilder.java)
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java](simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java)
- [simplify/src/main/java/org/cf/simplify/Optimizer.java](simplify/src/main/java/org/cf/simplify/Optimizer.java)
- [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java](simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java)
- [simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java](simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java)
- [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java](simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java)

</details>



This document provides a comprehensive overview of the optimization strategies employed by Simplify to transform and optimize Android DEX/APK code. These strategies work together to identify and eliminate inefficiencies in the bytecode, producing more streamlined and readable output.

For details about how the execution graph is manipulated during optimization, see [Execution Graph Manipulation](#3.1). For specifics on individual optimization techniques, see the child pages: [Constant Propagation](#3.2.1), [Dead Code Removal](#3.2.2), [Unreflection](#3.2.3), and [Peephole Optimizations](#3.2.4).

## Optimization Architecture

Simplify's optimization system applies multiple strategies to an execution graph generated by SmaliVM. Each strategy implements the `OptimizationStrategy` interface and can transform the code in different ways. The system applies these strategies iteratively until no further changes can be made or a maximum number of passes is reached.

```mermaid
flowchart TD
    subgraph "Optimization Pipeline"
        A["Optimizer"] -->|applies| B["OptimizationStrategy interface"]
        B --> C["ExecutionGraphManipulator"]
        C -->|modifies| D["ExecutionGraph"]
        
        B --> E["ReoptimizeStrategies"]
        B --> F["ReexecuteStrategies"]
        
        E --> G["ConstantPropagationStrategy"]
        E --> H["DeadRemovalStrategy"]
        E --> I["PeepholeStrategy"]
        
        F --> J["UnreflectionStrategy"]
    end
```

Sources: [simplify/src/main/java/org/cf/simplify/Optimizer.java:34-57]()

The `Optimizer` class coordinates all optimization strategies and applies them in a specific order:

1. First, it applies "reoptimize" strategies that transform the code without changing semantics
2. Then, it may apply "reexecute" strategies that might alter semantics and require re-execution of the method

This process repeats until no more optimizations can be applied or the maximum number of iterations is reached.

### Strategy Types

The optimization framework distinguishes between two types of strategies:

| Strategy Type | Description | Examples |
|---------------|-------------|----------|
| ReoptimizeStrategies | Transformations that don't alter program semantics | DeadRemovalStrategy, ConstantPropagationStrategy, PeepholeStrategy |
| ReexecuteStrategies | Transformations that may alter execution state and require re-execution | UnreflectionStrategy |

Sources: [simplify/src/main/java/org/cf/simplify/Optimizer.java:44-57]()

## Strategy Implementation

Each optimization strategy implements the `OptimizationStrategy` interface, which requires:

1. A `perform()` method that applies the optimization and returns a boolean indicating if changes were made
2. A `getOptimizationCounts()` method that returns statistics about applied optimizations

```mermaid
classDiagram
    class OptimizationStrategy {
        <<interface>>
        +boolean perform()
        +Map~String,Integer~ getOptimizationCounts()
    }
    
    class DeadRemovalStrategy {
        -ExecutionGraphManipulator manipulator
        -SideEffect.Level sideEffectThreshold
        +boolean perform()
        +Map~String,Integer~ getOptimizationCounts()
        -List~Integer~ getDeadAddresses()
        -List~Integer~ getDeadAssignmentAddresses()
        -List~Integer~ getDeadResultAddresses()
        -List~Integer~ getUselessBranchAddresses()
        -List~Integer~ getNopAddresses()
    }
    
    class PeepholeStrategy {
        -ExecutionGraphManipulator manipulator
        +boolean perform()
        +Map~String,Integer~ getOptimizationCounts()
        -void peepClassForName()
        -void peepStringInit()
        -void peepConstantPredicate()
        -void peepCheckCast()
    }
    
    class UnreflectionStrategy {
        -ExecutionGraphManipulator manipulator
        +boolean perform()
        +Map~String,Integer~ getOptimizationCounts()
        -void replaceMethodInvoke()
        -void replaceFieldGet()
    }
    
    class ConstantPropagationStrategy {
        -ExecutionGraphManipulator manipulator
        +boolean perform()
        +Map~String,Integer~ getOptimizationCounts()
    }
    
    OptimizationStrategy <|.. DeadRemovalStrategy
    OptimizationStrategy <|.. PeepholeStrategy
    OptimizationStrategy <|.. UnreflectionStrategy
    OptimizationStrategy <|.. ConstantPropagationStrategy
```

Sources: [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:21-33](), [simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:35-50](), [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java:36-56]()

## Core Optimization Strategies

Simplify implements several core optimization strategies, each targeting different aspects of code improvement:

### Dead Code Removal Strategy

The `DeadRemovalStrategy` identifies and removes code that has no effect on program output. It targets several types of dead code:

1. **Unvisited Code**: Instructions that are never reached during execution
2. **Dead Assignments**: Registers assigned values but never used
3. **Dead Results**: Method return values that are never used
4. **Useless Branches**: Branches that always evaluate the same way
5. **NOPs**: No-operation instructions that do nothing

```mermaid
flowchart LR
    A["DeadRemovalStrategy.perform()"] --> B["Collect addresses to remove"]
    B --> C["getDeadAddresses()"]
    B --> D["getDeadAssignmentAddresses()"]
    B --> E["getDeadResultAddresses()"]
    B --> F["getUselessBranchAddresses()"]
    B --> G["getNopAddresses()"]
    C --> H["Add to removal set"]
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I["manipulator.removeInstructions()"]
```

Sources: [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:176-208]()

### Peephole Strategy

The `PeepholeStrategy` performs local pattern-based optimizations on small sections of code:

1. **Class.forName replacement**: Replaces reflective class loading with direct class constants
2. **String initialization optimization**: Optimizes string constructor patterns
3. **Constant predicate simplification**: Simplifies if statements with constant conditions
4. **CheckCast removal**: Removes unnecessary type casts
5. **Object reference optimization**: Optimizes references to the current instance

```mermaid
flowchart TD
    A["PeepholeStrategy.perform()"] --> B["peepClassForName()"]
    A --> C["peepStringInit()"]
    A --> D["peepConstantPredicate()"]
    A --> E["peepCheckCast()"]
    A --> F["peepUninitializedInstanceThisReference()"]
    
    B --> G["Find Class.forName() calls"]
    G --> H["Replace with const-class instructions"]
    
    C --> I["Find String initialization patterns"]
    I --> J["Replace with string constants"]
    
    D --> K["Find if statements with constant conditions"]
    K --> L["Replace with goto or nop"]
    
    E --> M["Find unnecessary type casts"]
    M --> N["Remove redundant check-cast instructions"]
    
    F --> O["Find Object.getClass() on this reference"]
    O --> P["Replace with const-class of current class"]
```

Sources: [simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:65-84]()

### Unreflection Strategy

The `UnreflectionStrategy` converts reflection-based code into direct equivalent code:

1. **Method.invoke replacement**: Converts reflective method calls to direct invoke instructions
2. **Field.get replacement**: Converts reflective field access to direct field access instructions

```mermaid
flowchart LR
    A["UnreflectionStrategy.perform()"] --> B["replaceMethodInvoke()"]
    A --> C["replaceFieldGet()"]
    
    B --> D["Find Method.invoke() calls"]
    D --> E["Extract method information"]
    E --> F["Generate direct method invoke instructions"]
    F --> G["Replace reflective call"]
    
    C --> H["Find Field.get() calls"]
    H --> I["Extract field information"]
    I --> J["Generate direct field access instructions"]
    J --> K["Replace reflective field access"]
```

Sources: [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java:112-132]()

## Execution Process

When Simplify optimizes a method, the `Optimizer` class manages the application of strategies:

```mermaid
sequenceDiagram
    participant Launcher
    participant Optimizer
    participant Strategy
    participant ExecutionGraphManipulator
    
    Launcher->>Optimizer: new Optimizer(graph, method, vm, dexBuilder, opts)
    Optimizer->>Optimizer: Initialize strategies
    Launcher->>Optimizer: simplify(maxPasses)
    
    loop Until no changes or maxPasses
        Optimizer->>Strategy: perform() for each reoptimize strategy
        Strategy->>ExecutionGraphManipulator: Identify optimization opportunities
        Strategy->>ExecutionGraphManipulator: Transform code
        ExecutionGraphManipulator-->>Strategy: Return if changes made
        Strategy-->>Optimizer: Return if changes made
        
        Optimizer->>Strategy: perform() for each reexecute strategy
        Strategy->>ExecutionGraphManipulator: Identify optimization opportunities
        Strategy->>ExecutionGraphManipulator: Transform code
        ExecutionGraphManipulator-->>Strategy: Return if changes made
        Strategy-->>Optimizer: Return if changes made
    end
    
    Optimizer->>Optimizer: updateOptimizationCounts()
    Optimizer-->>Launcher: Return
```

Sources: [simplify/src/main/java/org/cf/simplify/Optimizer.java:100-119]()

## Code Transformation Mechanism

All strategies rely on the `ExecutionGraphManipulator` to modify the bytecode:

```mermaid
flowchart TD
    A["Strategy.perform()"] --> B["Identify optimization targets"]
    B --> C["Determine replacement instructions"]
    C --> D["ExecutionGraphManipulator.replaceInstruction()"]
    D --> E["Add new instruction"]
    E --> F["Remove old instruction"]
    F --> G["Rebuild graph"]
    G --> H["Recreate affected Ops"]
    H --> I["Re-execute affected nodes"]
```

Sources: [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:182-207]()

The `ExecutionGraphManipulator` provides several methods for code transformation:

1. `addInstruction()`: Adds a new instruction at a specific location
2. `removeInstruction()`: Removes an instruction from a specific location
3. `replaceInstruction()`: Replaces an instruction with one or more new instructions
4. `getAvailableRegisters()`: Finds registers that can be used for new instructions

These methods handle the complexities of updating execution graphs, maintaining parent-child relationships between nodes, and ensuring correct execution contexts.

## Constant Generation

Many optimization strategies need to generate constant instructions to replace dynamic operations. The `ConstantBuilder` utility provides methods for creating constant instructions for various data types:

```mermaid
flowchart TD
    A["ConstantBuilder"] --> B["buildConstant(value, register)"]
    A --> C["buildConstant(value, type, register, dexBuilder)"]
    
    B --> D["Integer constants"]
    B --> E["Long constants"]
    B --> F["Float constants"]
    B --> G["Double constants"]
    B --> H["Boolean constants"]
    
    C --> I["String constants"]
    C --> J["Class constants"]
    C --> K["Primitive constants"]
```

Sources: [simplify/src/main/java/org/cf/simplify/ConstantBuilder.java:49-202]()

## Summary

Simplify's optimization strategies work together to transform Android bytecode into more efficient and readable code. Each strategy targets specific code patterns or inefficiencies:

1. `DeadRemovalStrategy` eliminates code that has no effect on program output
2. `PeepholeStrategy` applies local pattern-based optimizations
3. `UnreflectionStrategy` converts reflection to direct code
4. `ConstantPropagationStrategy` replaces computed values with their constant results

These strategies are applied iteratively until no further improvements can be made, resulting in optimized DEX code that is both smaller and more performant.

---

# Page: Constant Propagation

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

# Page: Dead Code Removal

# Dead Code Removal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java](simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java)

</details>



Dead Code Removal is a core optimization strategy within the Simplify Optimizer that identifies and eliminates unnecessary code patterns from Android DEX/APK files. This process reduces application size, improves execution speed, and makes deobfuscated code easier to understand by removing code that has no impact on program behavior.

For information about other optimization strategies like constant propagation and unreflection, see [Optimization Strategies](#3.2).

## Types of Dead Code

The Dead Code Removal strategy identifies and removes five distinct categories of unnecessary code:

| Type | Description |
|------|-------------|
| Unvisited Code | Instructions that are never reached during execution (unreachable code) |
| Dead Assignments | Register assignments where the assigned value is never subsequently used |
| Dead Results | Results from method invocations that are never used |
| Useless Branches | Branch instructions (like `goto`) that simply target the next instruction |
| NOPs | No-operation instructions that serve no purpose |

Sources: [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:164-173](), [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:176-208]()

## System Architecture

Dead Code Removal operates as a strategy within the Simplify Optimizer component, manipulating the execution graph based on analysis of code execution patterns.

```mermaid
graph TD
    subgraph "Simplify Optimization System"
        A["Optimizer"] -->|uses| B["OptimizationStrategy"]
        B -->|implemented by| C["DeadRemovalStrategy"]
        A -->|uses| D["ExecutionGraphManipulator"]
        C -->|uses| D
        D -->|modifies| E["ExecutionGraph"]
    end

    subgraph "DeadRemovalStrategy Components"
        C -->|identifies| F["Dead Code Categories"]
        F -->|1| G["Unvisited Code"]
        F -->|2| H["Dead Assignments"]
        F -->|3| I["Dead Results"]
        F -->|4| J["Useless Branches"]
        F -->|5| K["NOPs"]
    end
```

Sources: [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:21-34]()

## Implementation Flow

The Dead Code Removal process follows a systematic approach to identify and remove different types of dead code:

```mermaid
flowchart TD
    A["DeadRemovalStrategy.perform()"] -->|1| B["Get valid addresses"]
    A -->|2| C["Calculate exception handling addresses"]
    A -->|3| D["Get dead addresses by category"]
    D --> D1["getDeadAddresses()"]
    D --> D2["getDeadAssignmentAddresses()"]
    D --> D3["getDeadResultAddresses()"]
    D --> D4["getUselessBranchAddresses()"]
    D --> D5["getNopAddresses()"]
    A -->|4| E["Combine all addresses into removal set"]
    A -->|5| F["Remove instructions at identified addresses"]
    F -->|uses| G["manipulator.removeInstructions()"]
```

Sources: [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:176-208]()

## Dead Code Detection Algorithms

Each type of dead code is detected using specialized algorithms:

### Unvisited Code Detection

Code is considered unvisited (and thus removable) when:
- It was never reached during execution graph analysis
- It's not within an exception handler
- It's not a special case like certain NOPs used for alignment

Sources: [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:217-219](), [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:281-311]()

### Dead Assignment Detection

An assignment is considered dead when:
- The register it assigns to is never read after the assignment
- The operation doesn't have side effects above the configured threshold
- If it's a method invocation, it's not returning a value that's used

```mermaid
flowchart TD
    A["isDeadAssignment()"] -->|check| B["Was address reached?"]
    B --> |no| C["Return false"]
    B --> |yes| D["Get registers assigned"]
    D --> E["Check if registers empty"]
    E --> |yes| C
    E --> |no| F["Check operation side effects"]
    F --> |above threshold| C
    F --> |none/acceptable| G["Is register used later?"]
    G --> |yes| C
    G --> |no| H["Return true - Dead assignment"]
```

Sources: [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:313-354](), [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:89-161]()

### Dead Result Detection

A method invocation result is considered dead when:
- The method returns a value (not void)
- There's no `move-result` instruction after the invocation
- No registers assigned during the operation are used later

Sources: [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:356-400]()

### Useless Branch Detection

A branch is considered useless when:
- It's a `goto` instruction
- It branches to the next instruction (making it equivalent to no operation)

Sources: [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:423-437]()

### NOP Detection

NOP instructions are removed unless they serve a special purpose (like alignment for array payloads).

Sources: [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:406-417]()

## Safety Mechanisms

The Dead Code Removal strategy includes several safety mechanisms to prevent removing code that might have important side effects:

1. **Side Effect Threshold**: Operations with side effects above a configured threshold are preserved
2. **Exception Handling Protection**: Code within exception handlers is handled with additional care
3. **Special Case Recognition**: Certain patterns like constructor invocations and array payload alignments are preserved
4. **Register Usage Analysis**: Thorough analysis tracks register usage across all possible execution paths

```mermaid
graph TD
    A["Safety Check"] -->|checks| B["Side Effect Level"]
    A -->|checks| C["Exception Handler Status"]
    A -->|checks| D["Special Cases"]
    D --> D1["Constructor invocations"]
    D --> D2["Array payload alignments"]
    D --> D3["Final instruction preservation"]
    A -->|uses| E["Register usage tracking"]
    E -->|across| F["All execution paths"]
```

Sources: [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:241-279](), [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:419-421]()

## Register Analysis

A key part of the dead code removal process is determining whether registers are used after an operation. This requires:

1. Tracking which registers are assigned values
2. Following all possible execution paths
3. Checking if any path reads the register before it's reassigned

This is implemented in the recursive `isAnyRegisterUsed()` method that traverses the execution graph, checking for register usage.

Sources: [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:89-161]()

## Integration with Simplify Optimizer

The Dead Code Removal strategy implements the `OptimizationStrategy` interface, allowing it to be used within the Simplify Optimizer alongside other optimization strategies. This modular design follows the Strategy pattern, enabling different optimization approaches to be applied independently.

When run as part of the optimization process, the strategy:
1. Collects metrics on how many instructions of each type were removed
2. Returns whether any optimizations were performed (to indicate if another pass might be useful)

Sources: [simplify/src/main/java/org/cf/simplify/strategy/DeadRemovalStrategy.java:163-173]()

## Optimization Impact

The Dead Code Removal strategy can significantly reduce code size and improve readability by eliminating:
- Code added by obfuscators that's never reached
- Temporary values that aren't used
- Redundant logic and operations
- Artifacts from compilation or code generation

This is particularly valuable when deobfuscating Android applications as many obfuscation techniques add superfluous code specifically to make analysis more difficult.

---

# Page: Unreflection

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

# Page: Peephole Optimizations

# Peephole Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simplify/src/main/java/org/cf/simplify/ConstantBuilder.java](simplify/src/main/java/org/cf/simplify/ConstantBuilder.java)
- [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java](simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java)
- [simplify/src/main/java/org/cf/simplify/Optimizer.java](simplify/src/main/java/org/cf/simplify/Optimizer.java)
- [simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java](simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java)
- [simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java](simplify/src/main/java/org/cf/simplify/strategy/UnreflectionStrategy.java)

</details>



## Overview

Peephole optimizations are localized code transformations that replace inefficient instruction sequences with more efficient ones. In the Simplify framework, these optimizations focus on small "peepholes" or windows of instructions, identifying common inefficient patterns in Dalvik bytecode and replacing them with more streamlined alternatives. Unlike broader optimization strategies like [Constant Propagation](#3.2.1) or [Dead Code Removal](#3.2.2), peephole optimizations operate on small, self-contained instruction sequences.

Sources: [simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:35-391]()

## How Peephole Optimizations Work

Peephole optimizations work by:

1. Scanning the method's execution graph for specific instruction patterns
2. Determining if a pattern can be optimized (using "can" predicate methods)
3. Building replacement instructions that preserve functionality but are more efficient
4. Replacing the original instructions with the optimized versions

The `PeepholeStrategy` class contains the implementation of all supported peephole optimizations, working in concert with the `ExecutionGraphManipulator` to modify the method's instruction flow.

```mermaid
flowchart TD
    A["PeepholeStrategy.perform()"] -->|"1. Scan for patterns"| B["Get valid addresses"]
    B --> C{"Can optimize pattern?"}
    
    C -->|"Yes"| D["Build replacement instruction(s)"]
    D --> E["Replace original instruction(s)"]
    
    C -->|"No"| F["Try next address"]
    
    E --> G["Track optimization count"]
    
    subgraph "Key Pattern Detection Methods"
        H1["canPeepClassForName()"]
        H2["canPeepStringInit()"]
        H3["canPeepConstantPredicate()"]
        H4["canPeepCheckCast()"]
        H5["canPeepUninitializedInstanceThisReference()"]
    end
    
    C --- H1
    C --- H2
    C --- H3
    C --- H4
    C --- H5
```

Sources: [simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:64-83]()
[simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:168-246]()

## Supported Peephole Optimizations

The `PeepholeStrategy` implements five main types of peephole optimizations:

### 1. Class.forName() Optimization

This optimization replaces reflective `Class.forName(String)` calls with direct `const-class` instructions when the class name is known at optimization time.

```mermaid
flowchart LR
    A["Before:
    invoke-static {v1}, Ljava/lang/Class;->forName(Ljava/lang/String;)Ljava/lang/Class;
    move-result-object v0"] --> B["After:
    const-class v1, Lcom/example/SomeClass;"]
```

When the system detects a `Class.forName()` call with a constant string parameter, it replaces the reflection with a direct class reference, eliminating the overhead of reflection.

Sources: [simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:86-100]()
[simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:168-189]()
[simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:269-294]()

### 2. String Initialization Optimization

This optimization detects instances where a string is constructed using `new String()` followed by initialization, and replaces them with direct string constants.

```mermaid
flowchart LR
    A["Before:
    new-instance v0, Ljava/lang/String;
    invoke-direct {v0, v1}, Ljava/lang/String;-><init>(...)V"] --> B["After:
    const-string v0, \"actual string value\""]
```

Sources: [simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:191-211]()
[simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:368-390]()

### 3. Constant Predicate Optimization

This optimization identifies conditional branches (`if` statements) where the condition is always true or always false, replacing them with either:
- A `NOP` instruction (if the condition is false and execution would fall through)
- A direct `GOTO` instruction (if the condition is true and execution would branch)

```mermaid
flowchart LR
    A["Before:
    if-eqz v0, :label_1
    ...other code...
    :label_1"] --> B1["After (if always false):
    nop
    ...other code...
    :label_1"]
    
    A --> B2["After (if always true):
    goto :label_1"]
```

This simplifies execution paths and can enable further optimizations by removing unnecessary branch conditions.

Sources: [simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:315-366]()

### 4. Check Cast Optimization

This optimization removes unnecessary `check-cast` operations when the type being cast is already known to be of the correct type.

```mermaid
flowchart LR
    A["Before:
    check-cast v0, Ljava/lang/String;
    (when v0 is already known to be a String)"] --> B["After:
    (instruction removed)"]
```

Sources: [simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:125-166]()
[simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:253-267]()

### 5. Uninitialized Instance Reference Optimization

This optimization improves code that calls methods on uninitialized instances, particularly focusing on `Object.getClass()` calls. It replaces these calls with direct class references when the class type is known.

```mermaid
flowchart LR
    A["Before:
    invoke-virtual {v0}, Ljava/lang/Object;->getClass()Ljava/lang/Class;
    move-result-object v1"] --> B["After:
    const-class v1, Lcom/example/ActualClass;"]
```

Sources: [simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:102-123]()
[simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:213-246]()
[simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:296-313]()

## Integration in the Optimization Pipeline

Peephole optimizations are applied as part of Simplify's optimization pipeline, alongside other strategies like constant propagation and dead code removal.

```mermaid
flowchart TD
    A["Optimizer"] -->|"Runs multiple passes"| B["Optimization Pass"]
    
    B --> C1["DeadRemovalStrategy"]
    B --> C2["ConstantPropagationStrategy"]
    B --> C3["PeepholeStrategy"]
    B --> C4["UnreflectionStrategy"]
    
    C3 -->|"1. Scan"| D1["peepClassForName()"]
    C3 -->|"2. Scan"| D2["peepStringInit()"]
    C3 -->|"3. Scan"| D3["peepConstantPredicate()"]
    C3 -->|"4. Scan"| D4["peepCheckCast()"]
    C3 -->|"5. Scan"| D5["peepUninitializedInstanceThisReference()"]
    
    D1 --> E["Made changes?"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    
    E -->|"Yes"| F["Continue optimizing"]
    E -->|"No"| G["Optimization complete"]
```

The `Optimizer` class iteratively applies all optimization strategies until no more changes are made or a maximum number of passes is reached. `PeepholeStrategy` is included in the `reoptimizeStrategies` list, meaning it's applied in each optimization pass.

Sources: [simplify/src/main/java/org/cf/simplify/Optimizer.java:44-49]()
[simplify/src/main/java/org/cf/simplify/Optimizer.java:100-117]()

## Implementation Details

### Pattern Detection

The `PeepholeStrategy` uses several "can" methods to determine if an optimization can be applied:

| Method | Purpose |
|--------|---------|
| `canPeepClassForName()` | Detects if a `Class.forName()` call can be replaced |
| `canPeepStringInit()` | Detects if a string initialization can be simplified |
| `canPeepConstantPredicate()` | Detects if a branch condition has a constant outcome |
| `canPeepCheckCast()` | Detects if a type check is unnecessary |
| `canPeepUninitializedInstanceThisReference()` | Detects if an instance method call can be optimized |

These methods examine instruction patterns and execution context to determine if an optimization is applicable and safe.

Sources: [simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:168-246]()

### Instruction Replacement

Once a pattern is identified, the `PeepholeStrategy` builds replacement instructions and uses the `ExecutionGraphManipulator` to replace the original instructions. The process typically involves:

1. Building new instruction(s) using builder classes like `BuilderInstruction21c`
2. Calling `manipulator.replaceInstruction()` to perform the replacement
3. Handling any side effects (like removing associated `move-result` instructions)

Sources: [simplify/src/main/java/org/cf/simplify/ExecutionGraphManipulator.java:183-199]()
[simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:86-100]()

### Optimization Tracking

The `PeepholeStrategy` keeps track of how many optimizations it performs:

```java
private int peepCount;
private int constantIfCount;
```

These counts are reported back to the `Optimizer` through the `getOptimizationCounts()` method. The `Optimizer` aggregates these counts for all optimization strategies and can report them to the user.

Sources: [simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:49-52]()
[simplify/src/main/java/org/cf/simplify/strategy/PeepholeStrategy.java:55-62]()
[simplify/src/main/java/org/cf/simplify/Optimizer.java:122-144]()

## Benefits and Limitations

### Benefits

1. **Reduced Instruction Count**: Removes unnecessary instructions, resulting in smaller DEX files
2. **Improved Performance**: Eliminates reflection and unnecessary operations, making code faster
3. **Enhanced Readability**: Makes decompiled code more readable by removing obfuscation patterns
4. **Enables Further Optimizations**: Often exposes new optimization opportunities for other strategies

### Limitations

1. **Scope**: Only looks at small windows of instructions, missing larger optimization opportunities
2. **Context Dependency**: Some optimizations rely on accurate type information from previous execution
3. **Conservative Approach**: Only applies when the optimizations can be proven safe

## Relationship to Other Optimization Strategies

Peephole optimizations often work in concert with other optimization strategies:

1. **Constant Propagation**: Provides known values that enable peephole optimizations
2. **Dead Code Removal**: Cleans up code artifacts left after peephole optimizations
3. **Unreflection**: Has some overlap with the Class.forName() optimization, but focuses on other reflection patterns

For more comprehensive reflection optimization, see the [Unreflection](#3.2.3) page.

Sources: [simplify/src/main/java/org/cf/simplify/Optimizer.java:44-57]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.COMMERCIAL](LICENSE.COMMERCIAL)
- [LICENSE.GPL](LICENSE.GPL)
- [README.md](README.md)
- [ideas.txt](ideas.txt)
- [simplify/src/main/java/org/cf/simplify/Launcher.java](simplify/src/main/java/org/cf/simplify/Launcher.java)
- [simplify/src/main/java/org/cf/simplify/Main.java](simplify/src/main/java/org/cf/simplify/Main.java)
- [simplify/src/main/java/org/cf/simplify/SimplifyOptions.java](simplify/src/main/java/org/cf/simplify/SimplifyOptions.java)
- [simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java](simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java)
- [smalivm/src/main/java/org/cf/smalivm/VirtualMachineFactory.java](smalivm/src/main/java/org/cf/smalivm/VirtualMachineFactory.java)
- [smalivm/src/main/java/org/cf/smalivm/dex/SmaliParser.java](smalivm/src/main/java/org/cf/smalivm/dex/SmaliParser.java)
- [smalivm/src/test/java/org/cf/smalivm/dex/SmaliParserTest.java](smalivm/src/test/java/org/cf/smalivm/dex/SmaliParserTest.java)

</details>



This document provides a comprehensive guide to the Simplify command line interface, explaining how to use the tool to deobfuscate and optimize Android applications. The CLI is the primary means of interacting with Simplify, allowing users to specify input files, configure execution parameters, and control optimization behavior.

## Overview

Simplify's command line interface provides access to the tool's core functionality: virtually executing DEX/APK code and applying optimizations to make obfuscated code more readable. The interface is designed to support various input types (DEX files, APKs, or directories containing Smali files) and offers extensive configuration options to control execution behavior and optimization strategies.

```mermaid
flowchart TD
    A["User"] -->|"java -jar simplify.jar input.apk [options]"| B["Command Line Interface"]
    B --> C["Input Processing"]
    B --> D["Execution Configuration"]
    B --> E["Optimization Control"]
    B --> F["Output Options"]
    
    C --> G["DEX Files"]
    C --> H["APK Files"]
    C --> I["Directories"]
    
    D --> J["Method Filtering"]
    D --> K["Execution Limits"]
    
    E --> L["Optimization Passes"]
    E --> M["Side Effect Handling"]
    
    F --> N["Output File"]
    F --> O["API Level"]
```

Sources: [README.md:27-47](), [simplify/src/main/java/org/cf/simplify/Launcher.java:105-114]()

## Basic Usage

The simplest form of using Simplify is to provide an input file (DEX, APK, or directory of Smali files):

```
java -jar simplify.jar <input> [options]
```

Simplify will:
1. Parse the input
2. Execute targeted methods using SmaliVM
3. Apply optimization strategies
4. Output the optimized DEX file

By default, the optimized output is written to a file with "_simple" appended to the original filename.

Sources: [README.md:27-29](), [simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java:95-111]()

## Command Line Options

### Input and Output Options

| Option | Description | Default |
|--------|-------------|---------|
| `<input>` | Input DEX, APK, or directory containing Smali files (required) | - |
| `-o, --output <file>` | Output simplified input to specified file | Original filename with "_simple" suffix |
| `--output-api-level <LEVEL>` | Set output DEX API compatibility level | 15 |

Sources: [README.md:42-43](), [simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java:119-121](), [simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java:173-175]()

### Method Selection Options

| Option | Description | Example |
|--------|-------------|---------|
| `-it, --include-types <pattern>` | Limit execution to classes and methods matching the regex pattern | `";->targetMethod\("` |
| `-et, --exclude-types <pattern>` | Exclude classes and methods matching the regex pattern (applied after include-types) | `"com/android"` |
| `--include-support` | Attempt to execute and optimize classes in Android support library packages | `false` |

Sources: [README.md:36-37](), [simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java:124-130](), [simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java:151-154]()

### Execution Control Options

| Option | Description | Default |
|--------|-------------|---------|
| `--max-address-visits <N>` | Maximum times to visit the same address during execution (limits loops) | 10000 |
| `--max-call-depth <N>` | Maximum method call depth (limits recursion and long method chains) | 50 |
| `--max-execution-time <N>` | Maximum seconds to spend executing a method before giving up | 300 |
| `--max-method-visits <N>` | Maximum number of instructions to execute in a method | 1000000 |
| `-ie, --ignore-errors` | Continue execution and optimization when errors occur | `false` |

Sources: [README.md:37-40](), [simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java:132-149](), [simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java:179]()

### Optimization Options

| Option | Description | Default |
|--------|-------------|---------|
| `--max-passes <N>` | Maximum optimization passes to run on a method | 100 |
| `--remove-weak` | Remove code even if there are weak side effects | `true` |

Sources: [README.md:41-45](), [simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java:157-163]()

### Miscellaneous Options

| Option | Description |
|--------|-------------|
| `-h, --help` | Display help message |
| `-q, --quiet` | Suppress all output |
| `-v, --verbose [LEVEL]` | Set verbosity level (1-3) |

Sources: [README.md:44-46](), [simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java:177-200]()

## Command Processing Flow

The following diagram illustrates how Simplify processes command line arguments and executes its core functionality:

```mermaid
sequenceDiagram
    participant User
    participant Main as "Main"
    participant Launcher as "Launcher"
    participant Options as "SimplifyOptions"
    participant Parser as "SimplifyOptionsParser"
    participant VM as "VirtualMachine"
    participant Optimizer as "Optimizer"
    
    User->>Main: java -jar simplify.jar input.apk [options]
    Main->>Launcher: setupLauncher()
    Main->>Launcher: run(args)
    Launcher->>Parser: getOptions(args)
    Parser->>Options: parse command line options
    Parser-->>Launcher: return SimplifyOptions
    Launcher->>Launcher: setLogLevel(opts)
    Launcher->>VM: build VM with options
    Launcher->>Launcher: collectTargetClassNameToMethods()
    
    loop For each class
        Launcher->>Launcher: executeMethods()
        loop For each method
            Launcher->>VM: execute(method)
            VM-->>Launcher: return ExecutionGraph
            Launcher->>Optimizer: new Optimizer(graph, ...)
            Launcher->>Optimizer: simplify(maxPasses)
            Optimizer-->>Launcher: return optimization results
        end
    end
    
    Launcher->>Launcher: writeDexFile()
    Launcher-->>Main: return
    Main-->>User: Display completion statistics
```

Sources: [simplify/src/main/java/org/cf/simplify/Main.java:11-14](), [simplify/src/main/java/org/cf/simplify/Launcher.java:118-153](), [simplify/src/main/java/org/cf/simplify/Launcher.java:176-244]()

## CLI Implementation Architecture

The following diagram shows the key components involved in the command line interface and how they interact:

```mermaid
classDiagram
    class Main {
        +main(String[] args)
        -setupLauncher()
    }
    
    class Launcher {
        -VirtualMachineFactory vmFactory
        -SimplifyOptions opts
        +run(String[] args)
        -executeMethods()
        -collectTargetClassNameToMethods()
    }
    
    class SimplifyOptionsParser {
        +parse(String[] args)
        +getOptions()
        -buildOptions()
        -getSimplifyOptions()
    }
    
    class SimplifyOptions {
        -File inFile
        -File outFile
        -Pattern includeFilter
        -Pattern excludeFilter
        -int maxAddressVisits
        -int maxCallDepth
        -int maxExecutionTime
        -int maxMethodVisits
        -int maxOptimizationPasses
        -boolean removeWeak
        +getters/setters
    }
    
    class VirtualMachineFactory {
        +build(File inputPath, int outputAPILevel, int maxAddressVisits, int maxCallDepth, int maxMethodVisits, int maxExecutionTime)
    }
    
    class VirtualMachine {
        +execute(VirtualMethod method)
        +updateInstructionGraph(VirtualMethod method)
    }
    
    class Optimizer {
        +simplify(int maxPasses)
        +madeChanges()
        +shouldReexecute()
        +getOptimizationCounts()
    }
    
    Main --> Launcher : creates
    Launcher --> SimplifyOptionsParser : uses
    SimplifyOptionsParser --> SimplifyOptions : creates
    Launcher --> VirtualMachineFactory : uses
    VirtualMachineFactory --> VirtualMachine : creates
    Launcher --> VirtualMachine : uses
    Launcher --> Optimizer : creates
```

Sources: [simplify/src/main/java/org/cf/simplify/Main.java:1-26](), [simplify/src/main/java/org/cf/simplify/Launcher.java:1-326](), [simplify/src/main/java/org/cf/simplify/SimplifyOptionsParser.java:1-206](), [simplify/src/main/java/org/cf/simplify/SimplifyOptions.java:1-238](), [smalivm/src/main/java/org/cf/smalivm/VirtualMachineFactory.java:1-54]()

## Common Usage Examples

### 1. Basic Deobfuscation

```
java -jar simplify.jar input.apk
```

This command will process all methods in the APK and output the results to input_simple.apk.

### 2. Targeting Specific Methods

```
java -jar simplify.jar input.apk -it "org/example/Target" -et "MainActivity"
```

This processes only methods containing "org/example/Target" in their signature while excluding those containing "MainActivity".

### 3. Managing Execution Resources

```
java -jar simplify.jar input.apk --max-address-visits 20000 --max-call-depth 100 --max-execution-time 600
```

This increases execution limits for processing more complex code with deeper call hierarchies or longer loops.

### 4. Verbose Output for Debugging

```
java -jar simplify.jar input.apk -v 2
```

This enables debug-level logging, showing detailed information about execution and optimization steps.

Sources: [README.md:73-74](), [simplify/src/main/java/org/cf/simplify/Launcher.java:118-153]()

## Runtime Statistics

During execution, Simplify displays progress information and, upon completion, provides summary statistics including:

- Total classes processed
- Total methods processed
- Number of successfully optimized methods
- Number of failed methods
- Total execution time

```mermaid
flowchart LR
    A["Command\nExecution"] --> B["Progress\nReporting"]
    B --> C["Class Processing\n[current/total]"]
    B --> D["Method Processing\n(current/total)"]
    A --> E["Final Statistics\nReporting"]
    E --> F["Optimization\nCounts"]
    E --> G["Runtime\nStats"]
    G --> H["Total Classes"]
    G --> I["Total Methods"]
    G --> J["Optimized Methods"]
    G --> K["Failed Methods"]
    G --> L["Execution Time"]
```

Sources: [simplify/src/main/java/org/cf/simplify/Launcher.java:134-145](), [simplify/src/main/java/org/cf/simplify/Launcher.java:246-324]()

## Troubleshooting

If Simplify fails during execution, try the following approaches:

1. **Use method filtering**: Target specific methods using the `-it` option to narrow down the scope.
2. **Increase execution limits**: Use `--max-address-visits`, `--max-call-depth`, and `--max-method-visits` to increase execution thresholds.
3. **Enable verbose logging**: Use `-v` or `-v 2` to get more detailed information about failures.
4. **Use ignore errors mode**: Add the `-ie` option to continue processing even when errors occur with individual methods.

If processing a large application, consider increasing JVM memory by using the `-Xmx` option:

```
java -Xmx4g -jar simplify.jar large-app.apk
```

Sources: [README.md:79-86](), [simplify/src/main/java/org/cf/simplify/Launcher.java:195-207](), [simplify/src/main/java/org/cf/simplify/Launcher.java:221-233]()

## Input Types

Simplify supports three main input types, which are automatically detected based on file magic numbers or directory status:

1. **DEX files**: Direct Dalvik Executable files
2. **APK files**: Android application packages (ZIP files containing classes.dex)
3. **Directories**: Containing Smali files (text representation of DEX)

For ZIP/APK inputs, Simplify extracts and processes the DEX file, then updates the archive with the optimized DEX.

Sources: [simplify/src/main/java/org/cf/simplify/SimplifyOptions.java:214-231](), [simplify/src/main/java/org/cf/simplify/Launcher.java:149-152](), [smalivm/src/main/java/org/cf/smalivm/dex/SmaliParser.java:34-53]()

---

# Page: Debugging with SDBG

# Debugging with SDBG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdbg/src/main/java/org/cf/sdbg/Main.kt](sdbg/src/main/java/org/cf/sdbg/Main.kt)
- [sdbg/src/main/java/org/cf/sdbg/command/BreakCommand.kt](sdbg/src/main/java/org/cf/sdbg/command/BreakCommand.kt)
- [sdbg/src/main/java/org/cf/sdbg/command/ClearScreenCommand.kt](sdbg/src/main/java/org/cf/sdbg/command/ClearScreenCommand.kt)
- [sdbg/src/main/java/org/cf/sdbg/command/CliCommands.kt](sdbg/src/main/java/org/cf/sdbg/command/CliCommands.kt)
- [sdbg/src/main/java/org/cf/sdbg/command/ContinueCommand.kt](sdbg/src/main/java/org/cf/sdbg/command/ContinueCommand.kt)
- [sdbg/src/main/java/org/cf/sdbg/command/DebuggerCommand.kt](sdbg/src/main/java/org/cf/sdbg/command/DebuggerCommand.kt)
- [sdbg/src/main/java/org/cf/sdbg/command/InfoCommand.kt](sdbg/src/main/java/org/cf/sdbg/command/InfoCommand.kt)
- [sdbg/src/main/java/org/cf/sdbg/command/ListCommand.kt](sdbg/src/main/java/org/cf/sdbg/command/ListCommand.kt)
- [sdbg/src/main/java/org/cf/sdbg/command/NextCommand.kt](sdbg/src/main/java/org/cf/sdbg/command/NextCommand.kt)
- [sdbg/src/main/java/org/cf/sdbg/command/PrintCommand.kt](sdbg/src/main/java/org/cf/sdbg/command/PrintCommand.kt)
- [sdbg/src/main/java/org/cf/sdbg/command/StepCommand.kt](sdbg/src/main/java/org/cf/sdbg/command/StepCommand.kt)
- [sdbg/src/main/java/org/cf/sdbg/command/WhereCommand.kt](sdbg/src/main/java/org/cf/sdbg/command/WhereCommand.kt)

</details>



SDBG (Smali DeBuGger) is a component of the Simplify project that provides an interactive debugging interface for Smali bytecode. This document describes how to use SDBG to step through, analyze, and debug Smali code programmatically.

## Overview

SDBG offers a command-line interface for debugging Smali bytecode in Android applications. It integrates with SmaliVM to execute bytecode instructions and enables developers to:

- Step through code execution line by line
- Set and manage breakpoints
- Inspect register values and method states
- View source code for classes and methods
- Track execution flow through complex logic

```mermaid
graph TD
    subgraph "SDBG Components"
        A["Main SDBG Interface"]
        B["Command Processor"]
        C["Debug Commands"]
        D["Command Line Interface"]
    end
    
    subgraph "SmaliVM Integration"
        E["SmaliVM Debugger"]
        F["Virtual Machine"]
        G["Execution Graph"]
        H["Method Execution"]
    end
    
    A --> B
    B --> C
    C --> E
    D --> A
    E --> F
    F --> G
    F --> H
```

**SDBG Architecture Overview**

Sources: [sdbg/src/main/java/org/cf/sdbg/Main.kt](), [sdbg/src/main/java/org/cf/sdbg/command/DebuggerCommand.kt]()

## Starting SDBG

SDBG is launched from the command line. The main entry point handles initialization and starts the interactive console loop.

```mermaid
sequenceDiagram
    participant User
    participant Main
    participant CliCommands
    participant Debugger
    participant SmaliVM
    
    User->>Main: Launch SDBG
    Main->>Main: systemInstall()
    Main->>Main: initialize()
    Main->>Main: startConsoleLoop()
    Main->>CliCommands: Create commands
    Main->>User: Display SDBG prompt
    User->>Main: Enter command
    Main->>CliCommands: Execute command
    CliCommands->>Debugger: Execute debug action
    Debugger->>SmaliVM: Interact with VM
    SmaliVM-->>Debugger: Return results
    Debugger-->>CliCommands: Update state
    CliCommands-->>Main: Display output
    Main-->>User: Show results
```

**SDBG Startup and Command Execution Flow**

Sources: [sdbg/src/main/java/org/cf/sdbg/Main.kt:22-98](), [sdbg/src/main/java/org/cf/sdbg/command/CliCommands.kt:9-39]()

## Command Reference

SDBG provides a comprehensive set of commands for debugging Smali code. Each command has a long form and usually a short alias.

### Navigation Commands

| Command | Alias | Description |
|---------|-------|-------------|
| `step` | `s` | Step to next line of code, including stepping into methods |
| `next` | `n` | Execute next line of code without entering methods |
| `continue` | `c` | Continue executing until next breakpoint |
| `where` | `w` | Show current instruction index and which function you are in |

Sources: [sdbg/src/main/java/org/cf/sdbg/command/StepCommand.kt](), [sdbg/src/main/java/org/cf/sdbg/command/NextCommand.kt](), [sdbg/src/main/java/org/cf/sdbg/command/ContinueCommand.kt](), [sdbg/src/main/java/org/cf/sdbg/command/WhereCommand.kt]()

### Inspection Commands

| Command | Alias | Description |
|---------|-------|-------------|
| `list` | `l` | List source code for classes, methods, or line ranges |
| `info` | `i` | Show information about registers or breakpoints |
| `print` | `p` | Display values stored in registers or fields |

Sources: [sdbg/src/main/java/org/cf/sdbg/command/ListCommand.kt](), [sdbg/src/main/java/org/cf/sdbg/command/InfoCommand.kt](), [sdbg/src/main/java/org/cf/sdbg/command/PrintCommand.kt]()

### Breakpoint Commands

| Command | Alias | Description |
|---------|-------|-------------|
| `break` | `b` | Set a breakpoint at a specific method or instruction index |

Sources: [sdbg/src/main/java/org/cf/sdbg/command/BreakCommand.kt]()

### Utility Commands

| Command | Alias | Description |
|---------|-------|-------------|
| `clear` | `cls` | Clear the terminal screen |
| `help` | | Display help information about available commands |

Sources: [sdbg/src/main/java/org/cf/sdbg/command/ClearScreenCommand.kt](), [sdbg/src/main/java/org/cf/sdbg/command/CliCommands.kt:9-39]()

## Command Details

### Navigating Code

#### Step Command

The `step` command executes the current instruction and moves to the next one. If the current instruction is a method invocation, it will step into that method.

```
(sdbg) step
```

Output shows the current instruction index and the operation being executed:

```
10:>	invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
```

Sources: [sdbg/src/main/java/org/cf/sdbg/command/StepCommand.kt:7-23]()

#### Next Command

The `next` command is similar to `step` but does not enter methods that are called. It executes the method call and then proceeds to the next instruction in the current method.

```
(sdbg) next
```

Sources: [sdbg/src/main/java/org/cf/sdbg/command/NextCommand.kt:7-24]()

#### Continue Command

The `continue` command resumes execution until a breakpoint is encountered or the program terminates. You can optionally specify a number to skip that many breakpoints.

```
(sdbg) continue
(sdbg) continue 2  # Skip the next 2 breakpoints
```

Sources: [sdbg/src/main/java/org/cf/sdbg/command/ContinueCommand.kt:6-28]()

#### Where Command

The `where` command displays the current execution position, showing the instruction index and the method signature.

```
(sdbg) where
```

Example output:
```
#15 in Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V
```

Sources: [sdbg/src/main/java/org/cf/sdbg/command/WhereCommand.kt:6-15]()

### Examining Code and State

#### List Command

The `list` command displays source code of classes or methods. It supports various target formats:

```
(sdbg) list                         # List current method
(sdbg) list 10                      # List line 10 of current method
(sdbg) list 10,20                   # List lines 10-20 of current method
(sdbg) list Lcom/example/MyClass;   # List entire class
(sdbg) list Lcom/example/MyClass;->myMethod()V  # List specific method
```

Sources: [sdbg/src/main/java/org/cf/sdbg/command/ListCommand.kt:15-135]()

#### Info Command

The `info` command displays information about the current state of execution:

```
(sdbg) info registers   # Show all register values
(sdbg) info break       # Show all breakpoints
```

Sources: [sdbg/src/main/java/org/cf/sdbg/command/InfoCommand.kt:12-63]()

#### Print Command

The `print` command displays the value of a specific register or field:

```
(sdbg) print v0                # Print local register v0
(sdbg) print p1                # Print parameter register p1
(sdbg) print Lmy/Class;->field # Print static field
```

Sources: [sdbg/src/main/java/org/cf/sdbg/command/PrintCommand.kt:13-77]()

### Managing Breakpoints

#### Break Command

The `break` command sets a breakpoint at a specified location:

```
(sdbg) break                   # Set breakpoint at current position
(sdbg) break 15                # Set breakpoint at instruction index 15
(sdbg) break +5                # Set breakpoint 5 instructions ahead
(sdbg) break -2                # Set breakpoint 2 instructions behind
(sdbg) break Lcom/example/MyClass;->myMethod()V  # Break at method entry
```

Sources: [sdbg/src/main/java/org/cf/sdbg/command/BreakCommand.kt:12-75]()

## Debugging Workflow

```mermaid
flowchart TD
    A["Start SDBG"]
    B["Set initial breakpoints"]
    C["Run to breakpoint"]
    D["Examine current state"]
    E["Step through code"]
    F["Inspect variables"]
    G["Continue execution"]
    H["End debugging session"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G -->|Hit breakpoint| D
    G -->|Execution complete| H
    E -->|Continue stepping| E
```

**Typical SDBG Debugging Workflow**

Sources: [sdbg/src/main/java/org/cf/sdbg/Main.kt:58-84]()

### Example Debugging Session

A typical debugging session might look like:

1. Start SDBG with your target APK:
   ```
   java -jar simplify.jar -d my_app.apk
   ```

2. Set breakpoints on methods of interest:
   ```
   (sdbg) break Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V
   ```

3. Continue execution until the breakpoint is hit:
   ```
   (sdbg) continue
   ```

4. View the current method code:
   ```
   (sdbg) list
   ```

5. Step through the method examining state:
   ```
   (sdbg) step
   (sdbg) info registers
   (sdbg) print v1
   ```

6. Continue to next breakpoint or to completion:
   ```
   (sdbg) continue
   ```

## Command Structure and Implementation

The SDBG command structure is built on top of Picocli and JLine3 libraries for command parsing and terminal handling.

```mermaid
classDiagram
    class CliCommands {
        +subcommands
        +setReader()
        +run()
    }
    
    class DebuggerCommand {
        #debugger: Debugger
        +run()
    }
    
    class StepCommand {
        +run()
    }
    
    class NextCommand {
        +run()
    }
    
    class ListCommand {
        +run()
        -parseTarget()
        -printMethod()
        -printClass()
    }
    
    class BreakCommand {
        +run()
        -parseTarget()
    }
    
    class InfoCommand {
        +run()
        -parseTarget()
        -printRegisterInfo()
        -printBreakInfo()
    }
    
    class PrintCommand {
        +run()
        -parseTarget()
    }
    
    DebuggerCommand <|-- StepCommand
    DebuggerCommand <|-- NextCommand
    DebuggerCommand <|-- ListCommand
    DebuggerCommand <|-- BreakCommand
    DebuggerCommand <|-- InfoCommand
    DebuggerCommand <|-- PrintCommand
    DebuggerCommand <|-- WhereCommand
    DebuggerCommand <|-- ContinueCommand
    
    CliCommands --> StepCommand
    CliCommands --> NextCommand
    CliCommands --> ListCommand
    CliCommands --> BreakCommand
    CliCommands --> InfoCommand
    CliCommands --> PrintCommand
    CliCommands --> WhereCommand
    CliCommands --> ContinueCommand
```

**SDBG Command Class Hierarchy**

Sources: [sdbg/src/main/java/org/cf/sdbg/command/CliCommands.kt:9-39](), [sdbg/src/main/java/org/cf/sdbg/command/DebuggerCommand.kt:1-14]()

## Integration with SmaliVM

SDBG integrates with SmaliVM to execute Smali code in a controlled environment. The integration allows SDBG to:

1. Access the execution graph of methods
2. Step through instructions
3. Inspect register values and object state
4. Track method calls and returns

```mermaid
flowchart LR
    subgraph "SDBG"
        A["Main"]
        B["CliCommands"]
        C["DebuggerCommand"]
    end
    
    subgraph "SmaliVM"
        D["Debugger"]
        E["VirtualMachine"]
        F["ExecutionGraph"]
        G["ClassManager"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
```

**SDBG to SmaliVM Integration**

Sources: [sdbg/src/main/java/org/cf/sdbg/command/DebuggerCommand.kt:7](), [sdbg/src/main/java/org/cf/sdbg/Main.kt:22]()

## Target Resolution Logic

Many SDBG commands take targets that can be specified in different formats (class names, method signatures, register names, etc.). Commands have specialized parsing logic to handle these formats.

### Register Names

- `v0`, `v1`, ...: Local variables
- `p0`, `p1`, ...: Method parameters

### Class and Method References

- `Lcom/example/MyClass;`: Class descriptor
- `Lcom/example/MyClass;->myMethod()V`: Method signature
- `myMethod()V`: Method descriptor (uses current class)

Sources: [sdbg/src/main/java/org/cf/sdbg/command/ListCommand.kt:31-53](), [sdbg/src/main/java/org/cf/sdbg/command/PrintCommand.kt:24-52](), [sdbg/src/main/java/org/cf/sdbg/command/BreakCommand.kt:21-39]()

## Tips for Effective Debugging

1. **Set strategic breakpoints** - Place breakpoints at key decision points or method entries
2. **Use list to get context** - The `list` command helps understand the current code context
3. **Inspect registers frequently** - Use `info registers` and `print` to track variable values
4. **Step through complex logic** - Use `step` to follow precise execution paths
5. **Skip over library methods** - Use `next` to avoid stepping into framework code
6. **Use continue with a count** - `continue 5` is helpful for skipping loop iterations

## Conclusion

SDBG provides a powerful way to debug Smali bytecode interactively. Its command-line interface offers a familiar debugging experience similar to GDB or other debuggers, but specialized for Android bytecode analysis. By integrating with SmaliVM, SDBG enables detailed inspection and stepping through Dalvik bytecode without requiring a physical device or emulator.

For more information on the SmaliVM core that powers SDBG's execution capabilities, see [SmaliVM Core](#2).

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smalivm/src/main/java/org/cf/smalivm/opcode/CmpOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/CmpOp.java)
- [smalivm/src/main/java/org/cf/smalivm/opcode/UnaryMathOp.java](smalivm/src/main/java/org/cf/smalivm/opcode/UnaryMathOp.java)
- [smalivm/src/test/java/org/cf/smalivm/TestSideEffects.java](smalivm/src/test/java/org/cf/smalivm/TestSideEffects.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/AGetOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/AGetOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/ArrayLengthOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/ArrayLengthOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/BinaryMathOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/BinaryMathOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/CheckCastOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/CheckCastOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/ConstOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/ConstOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/NewArrayOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/NewArrayOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/SGetOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/SGetOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/UnaryMathOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/UnaryMathOpTest.java)
- [smalivm/src/test/resources/smali/ops/invoke_direct_test.smali](smalivm/src/test/resources/smali/ops/invoke_direct_test.smali)
- [smalivm/src/test/resources/smali/ops/invoke_static_test.smali](smalivm/src/test/resources/smali/ops/invoke_static_test.smali)

</details>



## Purpose and Scope

The Testing Framework in Simplify provides a structured approach for verifying the correctness of SmaliVM's execution of Dalvik bytecode operations. This framework enables developers to test how the virtual machine handles various bytecode instructions, manages state, processes exceptions, and evaluates side effects. This document explains the core components, design patterns, and utilities that make up the testing infrastructure.

This page focuses specifically on the testing mechanisms for SmaliVM. For information about SmaliVM's core functionality, refer to [SmaliVM Core](#2).

## Core Testing Components

The testing system is built around several key components that work together to facilitate comprehensive testing of the virtual machine.

```mermaid
graph TD
    subgraph "Testing Framework Core"
        VMTester["VMTester"]
        VMState["VMState"]
        ExecutionGraph["ExecutionGraph"]
    end
    
    subgraph "Test Categories"
        OpcodeTests["Opcode Tests"]
        SideEffectTests["Side Effect Tests"]
        ExceptionTests["Exception Tests"]
    end
    
    subgraph "Test Resources"
        SmaliFiles["Smali Test Files"]
    end
    
    VMTester --> |"spawns"| VirtualMachine["VirtualMachine"]
    VMTester --> |"uses"| VMState
    VMTester --> |"analyzes"| ExecutionGraph
    
    OpcodeTests --> |"use"| VMTester
    SideEffectTests --> |"use"| VMTester
    ExceptionTests --> |"use"| VMTester
    
    VMTester --> |"executes methods in"| SmaliFiles
```

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:1-557](), [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java:1-342](), [smalivm/src/test/java/org/cf/smalivm/TestSideEffects.java:1-136]()

### VMTester

The `VMTester` class is the central utility for testing SmaliVM. It provides methods to:

1. Create virtual machine instances for testing
2. Execute specific methods in the virtual environment
3. Compare execution results against expected states
4. Verify execution paths and register values

Key methods include:

| Method | Description |
|--------|-------------|
| `spawnVM()` | Creates a new virtual machine instance configured for testing |
| `execute(className, methodName)` | Executes the specified method and returns an execution graph |
| `test(className, methodName, initialState, expectedState)` | Tests method execution against expected VM state |
| `testVisitation(graph, expectedAddresses)` | Verifies that execution visited the expected instruction addresses |
| `testState(graph, expectedState)` | Verifies VM state after execution against expectations |

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:9-10](), [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java:10-11]()

### VMState

The `VMState` class represents the state of the virtual machine at a point in time, capturing:

- Register values and types
- Field values and types

It's used to:
- Set up the initial state before execution
- Define expected state after execution
- Compare actual results against expectations

```mermaid
classDiagram
    class VMState {
        +setRegisters(register, value, type)
        +setFields(className, fieldDescriptor, value)
        +compareWith(otherState)
    }
    
    class HeapItem {
        -value: Object
        -type: String
        +getValue()
        +getType()
        +isUnknown()
    }
    
    VMState --> "many" HeapItem: contains
```

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:7-8](), [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:31-33]()

### ExecutionGraph

The `ExecutionGraph` represents the execution path(s) of a method, containing nodes for each instruction and tracking state changes:

- Captures all possible execution paths
- Records register values at each instruction
- Tracks exceptions thrown during execution
- Provides methods to analyze execution results

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:11](), [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:42-44]()

## Test Structure and Design Patterns

Tests in the Simplify framework follow consistent patterns to ensure thorough verification of VM behavior.

```mermaid
flowchart TD
    A["Setup Initial VMState"] --> B["Set initial registers/fields"]
    B --> C["Define Expected VMState"]
    C --> D["Set expected registers/fields"]
    D --> E["Execute Method with VMTester"]
    E --> F["Verify Results"]
    F --> G["Success: Continues to next test"]
    F --> H["Failure: Test error with explanation"]
```

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:36-45](), [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java:36-44]()

### Typical Test Structure

Most tests follow this structure:

```java
// 1. Set up initial state
VMState initial = new VMState();
initial.setRegisters(0, someValue, "SomeType");

// 2. Define expected state
VMState expected = new VMState();
expected.setRegisters(0, expectedValue, "SomeType");

// 3. Run the test
VMTester.test(className, "methodName()V", initial, expected);
```

This pattern enables clear verification of how register values and types change during method execution.

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/AGetOpTest.java:37-42](), [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java:69-75]()

## Testing VM Execution

The framework provides robust mechanisms for testing various aspects of VM execution.

### Testing Method Execution and Register Values

To test how a method affects register values:

```java
// Example: Testing integer addition
initial.setRegisters(0, -3, "I", 1, 7, "I");
expected.setRegisters(0, 4, "I"); // -3 + 7 = 4

VMTester.test(CLASS_NAME, "addInt()V", initial, expected);
```

This verifies that after executing `addInt()`, register 0 contains the value 4 of type `I` (integer).

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/BinaryMathOpTest.java:252-257]()

### Testing Field Access and Modification

To test field operations:

```java
// Example: Testing static field access
initial.setFields(CLASS_NAME, "myInt:I", 0x42);
expected.setRegisters(0, 0x42, "I");

VMTester.test(CLASS_NAME, "getStaticInt()V", initial, expected);
```

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/SGetOpTest.java:114-119]()

### Testing Execution Paths

To verify that execution follows expected paths:

```java
// Execute method
ExecutionGraph graph = VMTester.execute(CLASS_NAME, methodName, initial);

// Verify which instruction addresses were visited
int[] expectedAddresses = new int[] { 0, 2, 5 };
VMTester.testVisitation(graph, expectedAddresses);
```

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:289-290]()

## Testing Exceptions

The framework supports thorough testing of exception handling in the VM.

```mermaid
flowchart TD
    A["Setup VMState with inputs\nthat will cause exception"] --> B["Execute method"]
    B --> C["Verify exception type\nand message"]
    B --> D["Verify execution path\ndidn't continue past exception"]
    B --> E["Verify registers were\nnot modified"]
```

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java:29-40](), [smalivm/src/test/java/org/cf/smalivm/opcode/ArrayLengthOpTest.java:77-89]()

### Exception Testing Pattern

A common pattern for exception testing:

```java
// Execute method expected to throw exception
ExecutionGraph graph = VMTester.execute(CLASS_NAME, methodDescriptor, initial);

// Verify exception type and value in register 0
HeapItem item = graph.getTerminatingRegisterConsensus(0);
assertEquals(exceptionClass, item.getValue().getClass());
assertEquals(ClassNameUtils.toInternal(exceptionClass), item.getType());

// Verify execution didn't continue past the exception
assertFalse(graph.wasAddressReached(nextInstructionAddress));

// Verify no registers were modified
MethodState mState = graph.getNodePile(0).get(0).getContext().getMethodState();
assertEquals(0, mState.getRegistersAssigned().length);
```

This pattern ensures that exceptions are properly generated, contain the expected message, and don't allow execution to continue improperly.

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java:284-285](), [smalivm/src/test/java/org/cf/smalivm/opcode/CheckCastOpTest.java:62-66]()

## Testing Side Effects

The framework provides mechanisms to test method side effects - modifications that persist outside the method's scope.

```mermaid
graph TD
    A["Execute method"] --> B["Analyze ExecutionGraph"]
    B --> C["Check side effect level"]
    C --> D["None: No persistent changes"]
    C --> E["Weak: Changes to class fields"]
    C --> F["Strong: External system changes\n(IO, network, etc)"]
```

Sources: [smalivm/src/test/java/org/cf/smalivm/TestSideEffects.java:24-29]()

### Side Effect Testing

Side effects are tested by executing a method and checking its impact:

```java
String methodName = "invokeWhitelistedMethods()V";
ExecutionGraph graph = vm.execute(CLASS_NAME, methodName);

assertEquals(SideEffect.Level.NONE, graph.getHighestSideEffectLevel());
```

Side effects are categorized into different levels:
- `NONE`: Method has no persistent side effects
- `WEAK`: Method modifies class member fields
- `STRONG`: Method affects external systems (files, networks, etc.)

Sources: [smalivm/src/test/java/org/cf/smalivm/TestSideEffects.java:63-69](), [smalivm/src/test/java/org/cf/smalivm/TestSideEffects.java:72-77](), [smalivm/src/test/java/org/cf/smalivm/TestSideEffects.java:55-61]()

## Test Resources

The framework relies on Smali test files that contain bytecode for testing different VM operations.

### Smali Test Files

These files contain Dalvik bytecode assembly that test methods manipulate and execute:

- `invoke_static_test.smali`: Methods for testing static method invocation
- `invoke_direct_test.smali`: Methods for testing direct method invocation
- Many other files for specific operation testing

These files define the methods that tests execute and provide the actual bytecode instructions to test.

Sources: [smalivm/src/test/resources/smali/ops/invoke_static_test.smali:1-342](), [smalivm/src/test/resources/smali/ops/invoke_direct_test.smali:1-27]()

## Writing New Tests

To write new tests for SmaliVM operations, follow these steps:

1. Create a Smali file with the method(s) you want to test
2. Create a Java test class that uses VMTester
3. Set up initial state with expected inputs
4. Define expected state after execution 
5. Use VMTester to execute the method and verify results

```mermaid
flowchart LR
    A["Create Smali\nTest File"] --> B["Define method in\nSmali bytecode"]
    B --> C["Create Java\nTest Class"]
    C --> D["Setup VMState with\ninputs and expectations"]
    D --> E["Use VMTester to\nrun and verify"]
```

For testing a new opcode or feature, follow the pattern demonstrated in existing test classes like `InvokeOpTest`, `APutOpTest`, etc.

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:24-58](), [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java:69-75]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [build.gradle](build.gradle)
- [demoapp/build.gradle](demoapp/build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [sdbg/build.gradle](sdbg/build.gradle)
- [sdbg/resources/Test.smali](sdbg/resources/Test.smali)
- [simplify/.gitignore](simplify/.gitignore)
- [simplify/build.gradle](simplify/build.gradle)
- [smalivm/build.gradle](smalivm/build.gradle)
- [smalivm/src/main/java/org/cf/smalivm/MethodExecutorFactory.java](smalivm/src/main/java/org/cf/smalivm/MethodExecutorFactory.java)
- [smalivm/src/main/java/org/cf/smalivm/NonInteractiveMethodExecutor.java](smalivm/src/main/java/org/cf/smalivm/NonInteractiveMethodExecutor.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/AGetOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/AGetOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/ArrayLengthOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/ArrayLengthOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/BinaryMathOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/BinaryMathOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/CheckCastOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/CheckCastOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/ConstOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/ConstOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/NewArrayOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/NewArrayOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/SGetOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/SGetOpTest.java)
- [smalivm/src/test/java/org/cf/smalivm/opcode/UnaryMathOpTest.java](smalivm/src/test/java/org/cf/smalivm/opcode/UnaryMathOpTest.java)
- [smalivm/src/test/resources/smali/ops/invoke_direct_test.smali](smalivm/src/test/resources/smali/ops/invoke_direct_test.smali)
- [smalivm/src/test/resources/smali/ops/invoke_static_test.smali](smalivm/src/test/resources/smali/ops/invoke_static_test.smali)

</details>



This guide provides information for developers who want to contribute to the Simplify project. It covers the development environment setup, build process, testing framework, and common development workflows. For information about using Simplify as a tool, see the [Command Line Interface](#4).

## Development Environment Setup

### Prerequisites

To develop Simplify, you need:

- Java JDK 8 or higher
- Git
- Gradle (optional, as the project includes Gradle wrapper)

### Project Structure

Simplify is a multi-module Gradle project:

```
simplify/
├── smalivm/          # Core VM for executing Dalvik bytecode
├── simplify/         # Optimization engine and CLI tool
├── demoapp/          # Example app for demonstration purposes
└── sdbg/             # Smali debugger for interactive debugging
```

## Building from Source

### Clone the Repository

```bash
git clone https://github.com/CalebFenton/simplify.git
cd simplify
```

### Building with Gradle

The project uses Gradle for building. You can use the included Gradle wrapper to build the project:

```bash
# Build all modules
./gradlew build

# Build a specific module
./gradlew :smalivm:build
```

### Creating Distribution Artifacts

To create executable JARs:

```bash
# Create FAT JARs for all modules
./gradlew fatJar
```

This will create executable JARs in the respective `build/libs` directories and symlinks in the same directory.

Sources: [simplify/build.gradle:36-48](), [smalivm/build.gradle:36-39](), [gradlew:1-184]()

## Development Workflow

### Architecture Overview

```mermaid
flowchart TB
    subgraph "Development Process"
        A["Write/Modify Code"] --> B["Build with Gradle"]
        B --> C["Run Tests"]
        C --> D["Create Pull Request"]
    end
```

### Modules and Responsibilities

```mermaid
graph LR
    A["smalivm"] --> B["simplify"]
    A --> D["sdbg"]
    C["demoapp"] --> A

    subgraph "Module Responsibilities"
        A["smalivm: Virtual Machine\nExecutes Dalvik bytecode"]
        B["simplify: Optimizer\nApplies optimization strategies"]
        C["demoapp: Examples\nDemonstrates use cases"]
        D["sdbg: Debugger\nInteractive debugging"]
    end
```

Sources: [build.gradle:19-104](), [smalivm/build.gradle:1-77](), [simplify/build.gradle:1-74]()

## Testing

Simplify uses JUnit 5 for unit testing. The testing framework is configured in the project's build files.

### Running Tests

```bash
# Run all tests
./gradlew test

# Run tests for a specific module
./gradlew :smalivm:test
```

### Test Coverage

The project uses JaCoCo for test coverage reporting:

```bash
# Generate coverage reports
./gradlew jacocoRootReport
```

This will generate coverage reports in `build/reports/jacoco/jacocoRootReport/`.

Sources: [build.gradle:106-128](), [.travis.yml:31-34]()

## Code Organization

### SmaliVM Module

The SmaliVM module provides the virtual machine for executing Dalvik bytecode. It's the core of the system, allowing analysis without actual execution on an Android device.

```mermaid
graph TD
    subgraph "SmaliVM Structure"
        A["VirtualMachine"] --> B["ClassManager"]
        A --> C["MethodExecutor"]
        C --> D["ExecutionGraph"]
        D --> E["ExecutionNode"]
        E --> F["Op Implementations"]
        F --> G["InvokeOp/AGetOp/etc."]
        B --> H["VirtualClass"]
        H --> I["VirtualMethod"]
        H --> J["VirtualField"]
    end
```

Key classes:
- `VirtualMachine`: Main entry point for executing methods
- `MethodExecutor`: Handles the execution of methods, traversing the `ExecutionGraph`
- `MethodExecutorFactory`: Creates method executors with various configurations
- `ExecutionGraph`: Represents all possible execution paths for a method
- `ClassManager`: Manages class loading and access

Sources: [smalivm/src/main/java/org/cf/smalivm/MethodExecutorFactory.java:1-91](), [smalivm/src/main/java/org/cf/smalivm/NonInteractiveMethodExecutor.java:1-114]()

### Simplify Module

The Simplify module contains optimization strategies that operate on the execution graphs produced by SmaliVM.

```mermaid
graph LR
    A["Launcher"] --> B["VirtualMachine"]
    A --> C["Optimizer"]
    B -- "executes method" --> D["ExecutionGraph"]
    C -- "optimizes" --> D
    C --> E["Optimization Strategies"]
    E --> F["ConstantPropagation"]
    E --> G["DeadRemoval"]
    E --> H["Unreflection"]
    E --> I["Peephole"]
```

Sources: [simplify/build.gradle:1-74]()

## Advanced Development

### Execution Model

The SmaliVM executes Dalvik bytecode using a custom implementation of each opcode. The tests provide good examples of how operations work.

```mermaid
flowchart TD
    A["MethodExecutor"] -->|"execute()"| B["ExecutionGraph"]
    B --> C["ExecutionNode"]
    C --> D["Op"]
    D -->|"execute()"| E["ExecutionContext"]
    E --> F["MethodState"]
    E --> G["ClassState"]
    F --> H["HeapItem"]
```

Testing opcode implementations:
- Tests in `smalivm/src/test/java/org/cf/smalivm/opcode/` provide examples of how each opcode should behave
- Test resources in `smalivm/src/test/resources/smali/ops/` contain Smali code for testing

Sources: [smalivm/src/test/java/org/cf/smalivm/opcode/InvokeOpTest.java:1-556](), [smalivm/src/test/java/org/cf/smalivm/opcode/APutOpTest.java:1-341]()

### Extending the Project

To add new functionality to Simplify:

1. For new opcodes: Add implementation to `smalivm/src/main/java/org/cf/smalivm/opcode/`
2. For new optimization strategies: Add to `simplify/src/main/java/org/cf/simplify/strategy/`
3. Add corresponding tests

## Reference Framework Updates

The SmaliVM module includes Android reference frameworks for execution. To update them:

```bash
./gradlew :smalivm:updateReferenceFramework -PsmaliPath=android-XX
```

where `XX` is the API level.

Sources: [smalivm/build.gradle:41-48]()

## Continuous Integration

The project uses Travis CI for continuous integration. The configuration is in `.travis.yml`.

Key aspects:
- Builds on Oracle JDK 8
- Runs all tests
- Generates coverage reports and submits to Coveralls
- Has Coverity Scan integration

Sources: [.travis.yml:1-51]()

## Project Configuration

### Dependency Management

Dependencies are managed in the root `build.gradle` file. Key dependencies include:

| Dependency | Description |
|------------|-------------|
| dexlib2    | Core library for working with DEX files |
| commons-lang3 | Apache Commons utilities |
| guava      | Google core libraries |
| junit      | Testing framework |
| mockito    | Mocking framework for tests |

Sources: [build.gradle:32-47]()

### Environment Options

Several Gradle properties can be configured:

```properties
org.gradle.daemon=true
org.gradle.parallel=true
org.gradle.caching=true
```

These options improve build performance.

Sources: [gradle.properties:1-3]()

## Building Distribution Artifacts

To build distribution artifacts for release:

```bash
# Build fat JAR
./gradlew :simplify:fatJar

# Build optimized JAR with ProGuard
./gradlew :simplify:proguard
```

This creates a standalone JAR in `simplify/build/libs/` that includes all dependencies.

Sources: [simplify/build.gradle:36-74]()

## Debugging

For debugging Smali code:

1. Use the SDBG module: `./gradlew :sdbg:run`
2. For VM-level debugging, use the interactive mode of `MethodExecutor`:

```java
MethodExecutorFactory factory = new MethodExecutorFactory(vm)
    .setInteractive();
MethodExecutor executor = factory.build(method);
```

Sources: [smalivm/src/main/java/org/cf/smalivm/MethodExecutorFactory.java:40-43](), [sdbg/build.gradle:1-48]()

## Common Issues and Solutions

### Memory Considerations

Analyzing large applications may require significant memory. Configure JVM options:

```bash
export GRADLE_OPTS="-Xmx6g -Xms128m"
```

Sources: [.travis.yml:9-10]()

### Execution Limits

To avoid infinite loops or excessive resource usage, the VM has configurable limits:

- Max call depth
- Max method visits
- Max address visits
- Max execution time

These can be adjusted via `MethodExecutorFactory`.

Sources: [smalivm/src/main/java/org/cf/smalivm/MethodExecutorFactory.java:10-13](), [smalivm/src/main/java/org/cf/smalivm/NonInteractiveMethodExecutor.java:19-23]()
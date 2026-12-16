<!-- source: DeepWiki mcp.deepwiki.com · repo KeenSecurityLab/BinAbsInspector · page 4 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [src/main/java/com/bai/solver/PcodeVisitor.java](src/main/java/com/bai/solver/PcodeVisitor.java)
- [src/main/java/com/bai/util/Architecture.java](src/main/java/com/bai/util/Architecture.java)
- [src/main/java/com/bai/util/Config.java](src/main/java/com/bai/util/Config.java)

</details>



This guide provides information for developers who want to extend or contribute to BinAbsInspector. It covers the development environment setup, extension points for adding new capabilities, and testing procedures. For user-oriented documentation, see [User Guide](#3), and for technical details about the underlying systems, see [Technical Details](#5).

## Development Environment Setup

### Prerequisites

Before developing BinAbsInspector, you'll need to install:

- JDK 11 or higher
- Ghidra (tested with versions 9.2.x through 10.4)
- Z3 Theorem Prover (version 4.8.15 recommended)
- Gradle 7.x (for building)

### Building from Source

1. Clone the repository
2. Configure the Z3 library correctly (see installation instructions in the README)
3. Build the extension using:

```bash
gradle buildExtension
```

The extension will be generated at `dist/${GhidraVersion}_${date}_BinAbsInspector.zip`.

Sources: [README.md:17-23](), [Dockerfile:55-56]()

## Architecture Overview

BinAbsInspector is built on Ghidra and consists of several major components that can be extended:

```mermaid
flowchart TB
    subgraph "Extension Points"
        direction TB
        EP1["Vulnerability Checkers"]
        EP2["Function Models"]
        EP3["Region Models"]
        EP4["Architecture Support"]
    end
    
    subgraph "Core Components"
        direction TB
        CC1["AbstractInterpretation Engine"]
        CC2["PcodeVisitor"]
        CC3["Context Management"]
        CC4["Constraint Solver"]
    end
    
    EP1 --> CC1
    EP2 --> CC1
    EP3 --> CC1
    EP4 --> CC1
    CC1 --> CC2
    CC2 --> CC3
    CC2 --> CC4
```

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:44-96](), [README.md:83-100]()

## Adding Checkers

Checkers detect specific vulnerability patterns in the analyzed binary. Each checker implements detection logic for a specific Common Weakness Enumeration (CWE).

### Checker Architecture

```mermaid
classDiagram
    class CheckerManager {
        +loadAllCheckers(Config)
        +hasChecker(String)
        +registerChecker(String, Checker)
        +runAllCheckers()
    }
    
    class Checker {
        <<interface>>
        +check(Context)
        +getCheckerName()
        +getCWEId()
    }
    
    class MemoryCorruption {
        +checkNullPointerDereference()
        +checkOutOfBound()
        +checkUseAfterFree()
    }
    
    class IntegerOverflowUnderflow {
        +checkTaint()
    }
    
    CheckerManager --> Checker : manages
    Checker <|-- MemoryCorruption : implements
    Checker <|-- IntegerOverflowUnderflow : implements
```

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:525-536](), [README.md:66-81]()

### Creating a New Checker

To create a new checker:

1. Create a new class in the `com.bai.checkers` package that implements the `Checker` interface
2. Implement the required methods:
   - `check(Context)`: The main checking logic
   - `getCheckerName()`: Returns the name of the checker
   - `getCWEId()`: Returns the CWE ID this checker targets

Example skeleton for a new checker:

```java
package com.bai.checkers;

import com.bai.env.Context;

public class MyNewChecker implements Checker {
    
    @Override
    public boolean check(Context context) {
        // Your vulnerability detection logic here
        return true; // Return true if checking was successful
    }
    
    @Override
    public String getCheckerName() {
        return "MyNewVulnerability";
    }
    
    @Override
    public String getCWEId() {
        return "CWE-XXX"; // Replace with actual CWE ID
    }
}
```

### Registering a New Checker

To register your new checker with the system:

1. Modify the `CheckerManager` class to add your checker:
   ```java
   CheckerManager.registerChecker("CWE-XXX", new MyNewChecker());
   ```

2. Add your checker to the command-line options in `Config.java` to make it available for users

Sources: [src/main/java/com/bai/util/Config.java:93-105]()

## Adding Function Models

Function models simulate the behavior of external functions and standard library functions without analyzing their implementation.

### Function Model Architecture

```mermaid
classDiagram
    class FunctionModelManager {
        +getExternalFunction(String)
        +getStdModel(String)
        +isFunctionAddressMapped(Address)
        +isStd(Function)
    }
    
    class ExternalFunctionBase {
        +defineDefaultSignature(Function)
        +invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function)
    }
    
    class VarArgsFunctionBase {
        +processVarArgsSignature(PcodeOp, AbsEnv, Function)
    }
    
    class CppStdModelBase {
        +defineDefaultSignature(Function)
        +invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function)
    }
    
    FunctionModelManager --> ExternalFunctionBase : manages
    FunctionModelManager --> CppStdModelBase : manages
    ExternalFunctionBase <|-- VarArgsFunctionBase : extends
```

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:412-471]()

### Creating a New Function Model

To create a new function model for an external function:

1. Create a new class in the `com.bai.env.funcs.externalfuncs` package that extends `ExternalFunctionBase`
2. Implement the required methods:
   - `defineDefaultSignature(Function)`: Define parameter types and return type
   - `invoke(PcodeOp, AbsEnv, AbsEnv, Context, Function)`: Implement the function's behavior

Example skeleton for a new function model:

```java
package com.bai.env.funcs.externalfuncs;

import com.bai.env.AbsEnv;
import com.bai.env.Context;
import ghidra.program.model.listing.Function;
import ghidra.program.model.pcode.PcodeOp;

public class MyNewFunction extends ExternalFunctionBase {
    
    @Override
    public void defineDefaultSignature(Function function) {
        // Define parameter types and return type
    }
    
    @Override
    public void invoke(PcodeOp pcode, AbsEnv inOutEnv, AbsEnv tmpEnv, Context context, Function function) {
        // Implement function behavior in terms of abstract values
    }
}
```

### Registering a New Function Model

To register your new function model:

1. Add your function model to the `FunctionModelManager`:
   ```java
   FunctionModelManager.registerExternalFunction("functionName", new MyNewFunction());
   ```

2. To handle functions with different names but similar behavior, you can use the external mapping configuration file specified by `-externalMap` option

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:435-451]()

## Architecture Support

BinAbsInspector supports different architectures (x86, x64, ARMv7, AArch64). The architecture-specific behavior is encapsulated in the `Architecture` class.

```mermaid
classDiagram
    class Architecture {
        -String processor
        -boolean isLittleEndian
        -int wordBits
        -int defaultPointerSize
        -int pcIndex
        -int[] flagIndexes
        -int spIndex
        +isX86()
        +isArm32()
        +isAArch64()
        +getPcKSet(Address)
        +isCalleeSavedRegister(ALoc)
    }
    
    class ALoc {
        +getRegion()
        +getBegin()
        +getLen()
        +isPC()
        +isSP()
    }
    
    Architecture -- ALoc : uses
```

To add support for a new architecture:

1. Modify the `Architecture` class to add constants and logic for the new architecture
2. Implement architecture-specific methods like register handling and memory mapping

Sources: [src/main/java/com/bai/util/Architecture.java:13-253]()

## Testing

BinAbsInspector includes a testing framework for verifying new functionality.

### Test Types

1. **Unit Tests**: Test individual components in isolation
2. **Integration Tests**: Test interactions between components
3. **CWE Test Cases**: Test detection of specific vulnerabilities

### Creating Tests

1. Create test binaries with known vulnerabilities
2. Write test cases that run BinAbsInspector on these binaries
3. Verify that the expected vulnerabilities are detected

### Running Tests

Run the tests using Gradle:

```bash
gradle test
```

## Debugging

For debugging your extensions:

1. Enable debug mode with the `-debug` flag, which provides detailed logs
2. Use the Ghidra GUI for interactive debugging and visualization
3. Set breakpoints at key points in the analysis flow

### Common Issues

1. **Z3 Solver Timeout**: Increase the Z3 timeout with `-Z3Timeout <milliseconds>`
2. **Memory Consumption**: Adjust the K parameter with `-K <kElement>` to control abstract domain precision vs. memory usage
3. **Context Switching Issues**: Check the call string length with `-callStringK <callStringMaxLen>`

Sources: [src/main/java/com/bai/util/Config.java:94-98](), [src/main/java/com/bai/util/Config.java:177-182]()

## Configuration Parameters

The analyzer behavior can be controlled through various configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| K | KSet size limit | 50 |
| callStringK | Call string maximum length | 3 |
| Z3Timeout | Z3 timeout (milliseconds) | 1000 |
| timeout | Analysis timeout (seconds) | -1 (unlimited) |
| preserveCalleeSavedReg | Preserve callee-saved registers | false |

Sources: [src/main/java/com/bai/util/Config.java:116-126](), [README.md:35-48]()

## Development Workflow

```mermaid
flowchart LR
    A["Identify Extension Point"] --> B["Implement Class"]
    B --> C["Register Component"]
    C --> D["Write Tests"]
    D --> E["Debug & Refine"]
    E --> F["Submit Pull Request"]
```

When developing for BinAbsInspector:

1. Identify the extension point you want to target (checker, function model, etc.)
2. Implement the necessary classes following the architecture
3. Register your components with the appropriate manager
4. Test your changes with both targeted test cases and existing tests
5. Submit a pull request with your changes

## Docker Development Environment

A Docker environment is provided for easier development:

```bash
docker build . -t bai
docker run -v $(pwd):/data/workspace bai "@@<script parameters>" -import <file>
```

This creates a consistent development environment with all dependencies installed.

Sources: [Dockerfile:1-64](), [README.md:57-64]()

---


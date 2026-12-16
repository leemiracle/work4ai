<!-- source: DeepWiki mcp.deepwiki.com · repo CalebFenton/simplify · page 7 Development Guide · fetched 2026-11-16 -->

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
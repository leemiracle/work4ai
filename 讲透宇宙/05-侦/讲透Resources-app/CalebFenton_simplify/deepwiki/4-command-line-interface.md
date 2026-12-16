<!-- source: DeepWiki mcp.deepwiki.com · repo CalebFenton/simplify · page 4 Command Line Interface · fetched 2026-11-16 -->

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


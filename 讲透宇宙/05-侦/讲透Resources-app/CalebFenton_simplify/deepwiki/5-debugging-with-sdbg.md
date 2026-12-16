<!-- source: DeepWiki mcp.deepwiki.com · repo CalebFenton/simplify · page 5 Debugging with SDBG · fetched 2026-11-16 -->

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


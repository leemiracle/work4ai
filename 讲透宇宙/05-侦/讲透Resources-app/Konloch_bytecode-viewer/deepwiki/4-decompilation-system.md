<!-- source: DeepWiki mcp.deepwiki.com · repo Konloch/bytecode-viewer · page 4 Decompilation System · fetched 2026-11-16 -->

# Decompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java](src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java](src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/BytecodeDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/BytecodeDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/CFRDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/CFRDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JADXDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JADXDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JDGUIDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JDGUIDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/SmaliDisassembler.java](src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/SmaliDisassembler.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java](src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java)
- [src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java](src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java)

</details>



The Decompilation System of Bytecode Viewer (BCV) provides the core functionality for translating Java bytecode back into readable source code or disassembled formats. This page documents the architecture, components, and workflow of BCV's decompilation system. For information about specific decompilers and their configuration options, see [Supported Decompilers](#4.1).

## Purpose and Scope

The decompilation system serves as an abstraction layer that integrates multiple third-party decompilers and disassemblers into a unified interface. It provides:

1. A common API for invoking different decompilers
2. Management of temporary files required for decompilation
3. Integration with the UI for displaying decompiled code
4. Command-line interface for batch decompilation
5. Error handling and reporting

## Architecture Overview

### Decompilation System Architecture

```mermaid
classDiagram
    class AbstractDecompiler {
        <<abstract>>
        #String decompilerName
        #String decompilerNameProgrammatic
        +AbstractDecompiler(String decompilerName, String decompilerNameProgrammatic)
        +String getDecompilerName()
        +String getDecompilerNameProgrammatic()
        +String decompileClassNode(ClassNode, byte[]) String
        +void decompileToZip(String sourceJar, String zipName)
        #void decompileToZipFallBack(String sourceJar, String zipName)
    }
    
    class Decompiler {
        <<enum>>
        NONE
        PROCYON_DECOMPILER
        CFR_DECOMPILER
        FERNFLOWER_DECOMPILER
        BYTECODE_DISASSEMBLER
        HEXCODE_VIEWER
        SMALI_DISASSEMBLER
        KRAKATAU_DECOMPILER
        KRAKATAU_DISASSEMBLER
        JD_DECOMPILER
        JADX_DECOMPILER
        ASM_DISASSEMBLER
        ASMIFIER_CODE_GEN
        JAVAP_DISASSEMBLER
        -AbstractDecompiler decompiler
        +AbstractDecompiler getDecompiler()
        +String getDecompilerName()
        +String getDecompilerNameProgrammatic()
    }
    
    class ProcyonDecompiler {
        +ProcyonDecompiler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
        +DecompilerSettings getDecompilerSettings()
    }
    
    class FernFlowerDecompiler {
        +FernFlowerDecompiler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
        -String[] generateMainMethod(String, String)
    }
    
    class CFRDecompiler {
        +CFRDecompiler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
        +Options generateOptions()
    }
    
    class JDGUIDecompiler {
        +JDGUIDecompiler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
    }
    
    class JADXDecompiler {
        +JADXDecompiler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
    }
    
    class KrakatauDecompiler {
        +KrakatauDecompiler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
    }
    
    class KrakatauDisassembler {
        +KrakatauDisassembler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
    }
    
    class SmaliDisassembler {
        +SmaliDisassembler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
    }
    
    class BytecodeDisassembler {
        +BytecodeDisassembler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
    }
    
    class JavapDisassembler {
        +JavapDisassembler()
        +String decompileClassNode(ClassNode, byte[])
        +void decompileToZip(String, String)
    }
    
    class DecompilerSelectionPane {
        -int paneID
        -JMenu menu
        -ButtonGroup group
        -List~DecompilerViewComponent~ components
        +DecompilerSelectionPane(int paneID)
        +void setDefault()
        +Decompiler getSelectedDecompiler()
        +void setSelectedDecompiler(Decompiler)
        +boolean isPaneEditable()
    }
    
    Decompiler --> AbstractDecompiler : references
    AbstractDecompiler <|-- ProcyonDecompiler : implements
    AbstractDecompiler <|-- FernFlowerDecompiler : implements
    AbstractDecompiler <|-- CFRDecompiler : implements
    AbstractDecompiler <|-- JDGUIDecompiler : implements
    AbstractDecompiler <|-- JADXDecompiler : implements
    AbstractDecompiler <|-- KrakatauDecompiler : implements
    AbstractDecompiler <|-- KrakatauDisassembler : implements
    AbstractDecompiler <|-- SmaliDisassembler : implements
    AbstractDecompiler <|-- BytecodeDisassembler : implements
    AbstractDecompiler <|-- JavapDisassembler : implements
    DecompilerSelectionPane --> Decompiler : uses
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java]()

### Decompilation Process Flow

```mermaid
flowchart TD
    subgraph "UI Selection"
        A["User selects decompiler via DecompilerSelectionPane"]
        B["DecompilerSelectionPane.getSelectedDecompiler()"]
        C["Decompiler enum instance"]
    end
    
    subgraph "Core Decompilation"
        D["Get AbstractDecompiler implementation via Decompiler.getDecompiler()"]
        E["Call decompileClassNode(ClassNode, byte[])"]
        F["Create temporary files"]
        G["Process class with decompiler-specific logic"]
        H["Read decompilation result"]
        I["Clean up temporary files"]
    end
    
    subgraph "Result Handling"
        J["Return decompiled source code"]
        K["Display in BytecodeViewPanel"]
        L["Handle any errors"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    E -- "Error" --> L
    L --> K
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java:64-124](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java:64-200]()

## Decompiler Interface

The decompilation system is built around two key components:

1. **AbstractDecompiler**: An abstract class that defines the interface for all decompilers
2. **Decompiler**: An enum that contains all supported decompilers and provides access to them

### AbstractDecompiler

`AbstractDecompiler` is the abstract base class that all decompiler implementations extend. It defines the common interface for decompilation operations:

```java
public abstract class AbstractDecompiler {
    // Decompiles a single class node and returns the source code
    public abstract String decompileClassNode(ClassNode cn, byte[] bytes);
    
    // Decompiles a JAR file to a ZIP file containing decompiled sources
    public abstract void decompileToZip(String sourceJar, String zipName);
}
```

Each implementation of `AbstractDecompiler` provides specific logic for its decompiler, handling temporary files, executing the decompiler, and capturing the output.

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java:55-57](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java:53-59]()

### Decompiler Enum

The `Decompiler` enum defines all the decompilers and disassemblers available in the system:

```java
public enum Decompiler {
    NONE(null),
    PROCYON_DECOMPILER(new ProcyonDecompiler()),
    CFR_DECOMPILER(new CFRDecompiler()),
    FERNFLOWER_DECOMPILER(new FernFlowerDecompiler()),
    BYTECODE_DISASSEMBLER(new BytecodeDisassembler()),
    HEXCODE_VIEWER(null),
    SMALI_DISASSEMBLER(new SmaliDisassembler()),
    KRAKATAU_DECOMPILER(new KrakatauDecompiler()),
    KRAKATAU_DISASSEMBLER(new KrakatauDisassembler()),
    JD_DECOMPILER(new JDGUIDecompiler()),
    JADX_DECOMPILER(new JADXDecompiler()),
    ASM_DISASSEMBLER(new ASMDisassembler()),
    ASMIFIER_CODE_GEN(new ASMifierGenerator()),
    JAVAP_DISASSEMBLER(new JavapDisassembler());

    // Get the AbstractDecompiler implementation
    public AbstractDecompiler getDecompiler() {
        return decompiler;
    }
}
```

Each enum value holds a reference to its corresponding `AbstractDecompiler` implementation (except for `NONE` and `HEXCODE_VIEWER`).

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/Decompiler.java:29-80]()

## Common Decompilation Pattern

Most decompiler implementations follow a similar pattern for the decompilation process:

1. Create temporary files for input and output
2. Write the bytecode to the input file
3. Execute the decompiler (either in-process or as an external process)
4. Read the decompiled source from the output file
5. Clean up temporary files
6. Handle any errors and return the result

This pattern can be seen in the implementation of `decompileClassNode` in various decompiler classes, such as `ProcyonDecompiler` and `FernFlowerDecompiler`.

### Example: ProcyonDecompiler Implementation

```mermaid
flowchart TD
    A["decompileClassNode() called"] --> B["Create temporary class file"]
    B --> C["Write bytecode to temporary file"]
    C --> D["Initialize Procyon decompiler"]
    D --> E["Configure decompilation settings"]
    E --> F["Decompile the class"]
    F --> G["Read and return decompiled source"]
    F -- "Error" --> H["Return error message"]
    G --> I["Cleanup temporary files"]
    H --> I
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java:64-124]()

### Example: FernFlowerDecompiler Implementation

```mermaid
flowchart TD
    A["decompileClassNode() called"] --> B["Create temporary class file"]
    B --> C["Write bytecode to temporary file"]
    C --> D["Handle inner classes (if enabled)"]
    D --> E["Execute FernFlower decompiler"]
    E --> F["Read output Java file"]
    F --> G["Return decompiled source"]
    E -- "Error" --> H["Return error message"]
    G --> I["Cleanup temporary files"]
    H --> I
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java:64-200]()

## External Process Decompilers

Some decompilers require execution as external processes, particularly those requiring Python or Java tools:

### Java Tool-based Decompilers

`JavapDisassembler` uses Java's built-in `javap` tool for disassembling bytecode:

```mermaid
flowchart TD
    A["JavapDisassembler.decompileClassNode() called"] --> B["Check if Java tools path is set"]
    B -- "Not set" --> C["Return error message"]
    B -- "Set" --> D["Create temporary class file"]
    D --> E["Load Java tools via URLClassLoader"]
    E --> F["Use reflection to invoke javap"]
    F --> G["Return disassembled output"]
    F -- "Error" --> H["Return error message"]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/JavapDisassembler.java:61-142]()

### Python-based Decompilers

`KrakatauDecompiler` and `KrakatauDisassembler` require Python 2.7:

```mermaid
flowchart TD
    A["KrakatauDecompiler.decompileClassNode() called"] --> B["Check if Python 2 is set"]
    B -- "Not set" --> C["Return error message"]
    B -- "Set" --> D["Check if JRE RT path is set"]
    D -- "Not set" --> E["Show dialog to set RT path"]
    D -- "Set" --> F["Create temporary jar file"]
    F --> G["Execute Python process with Krakatau script"]
    G --> H["Wait for process to complete"]
    H --> I["Read decompiled output file"]
    I --> J["Return decompiled source"]
    G -- "Error" --> K["Return error message"]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDecompiler.java:54-161](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/KrakatauDisassembler.java:47-125]()

## External Resource Management

The decompilation system relies on various external resources, such as Java tools, Python interpreters, and RT libraries. These resources are managed by the `ExternalResources` class:

```mermaid
classDiagram
    class ExternalResources {
        -static ExternalResources SINGLETON
        +static ExternalResources getSingleton()
        +String getJavaCommand(boolean blockTillSelected)
        +boolean hasJavaToolsSet()
        +String getJavaTools(boolean blockTillSelected)
        +boolean hasSetPython2Command()
        +String getPython2Command(boolean blockTillSelected)
        +boolean hasSetPython3Command()
        +String getPython3Command(boolean blockTillSelected)
        +void rtCheck()
        +void selectPython2()
        +void selectPython3()
        +void selectJava()
        +void selectJavac()
        +void selectJRERTLibrary()
        +void selectJavaTools()
        +String findLibrary(String nameContains)
    }
    
    class Configuration {
        +static String python2
        +static boolean python2Extra
        +static String python3
        +static boolean python3Extra
        +static String rt
        +static String library
        +static String java
        +static String javac
        +static String javaTools
    }
    
    ExternalResources --> Configuration : uses
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/resources/ExternalResources.java:42-378](), [src/main/java/the/bytecode/club/bytecodeviewer/Configuration.java:37-155]()

The `ExternalResources` class provides methods for:

1. Auto-detecting Java, Python, and other required tools
2. Checking if the necessary resources are set
3. Prompting the user to select resources when needed
4. Finding and managing libraries and dependencies

These capabilities ensure that external decompilers (like Krakatau) have the necessary resources to function properly.

## User Interface Integration

The decompilation system integrates with the Bytecode Viewer UI through components like `DecompilerSelectionPane` and `DecompilerViewComponent`:

### DecompilerSelectionPane

This component manages the selection of decompilers in the UI:

```mermaid
classDiagram
    class DecompilerSelectionPane {
        -int paneID
        -JMenu menu
        -ButtonGroup group
        -List~DecompilerViewComponent~ components
        +DecompilerSelectionPane(int paneID)
        +void setDefault()
        +void buildMenu()
        +Decompiler getSelectedDecompiler()
        +void setSelectedDecompiler(Decompiler)
        +boolean isPaneEditable()
        +void setPaneEditable(boolean)
    }
    
    class DecompilerViewComponent {
        -String name
        -JMenu menu
        -DecompilerComponentType type
        -Decompiler[] decompilers
        -JRadioButtonMenuItem java
        -JRadioButtonMenuItem bytecode
        -JCheckBoxMenuItem editable
        +DecompilerViewComponent(String, DecompilerComponentType, Decompiler...)
        +void addToGroup(ButtonGroup)
    }
    
    DecompilerSelectionPane --> DecompilerViewComponent : contains
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/resourceviewer/DecompilerSelectionPane.java:42-219](), [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java:35-123]()

The `DecompilerSelectionPane` creates a menu of decompiler options and manages the selection state. When a decompiler is selected, it provides methods to:

1. Get the selected decompiler (`getSelectedDecompiler()`)
2. Determine if the pane is editable (`isPaneEditable()`)
3. Set the default decompiler for each pane (`setDefault()`)

### Decompiler Categories

Bytecode Viewer organizes its decompilers into several categories:

| Category | Decompilers |
|----------|------------|
| Java Decompilers | Procyon, CFR, FernFlower, Krakatau, JD-GUI, JADX |
| Bytecode Disassemblers | Bytecode Disassembler, Smali, Krakatau Disassembler, Javap |
| Code Generators | ASMifier |
| Other Viewers | Hexcode Viewer |

Each category has different capabilities and UI representations, as seen in the `DecompilerViewComponent.DecompilerComponentType` enum:

```java
public enum DecompilerComponentType {
    JAVA,
    JAVA_NON_EDITABLE,
    BYTECODE,
    BYTECODE_NON_EDITABLE,
    JAVA_AND_BYTECODE,
    JAVA_AND_BYTECODE_NON_EDITABLE;
}
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/gui/components/DecompilerViewComponent.java:114-122]()

## Command Line Interface

The decompilation system is also accessible through Bytecode Viewer's command-line interface, which allows for batch decompilation of files:

```mermaid
flowchart TD
    A["parseCommandLine() called"] --> B["Check for CLI commands"]
    B -- "Has commands" --> C["Process commands"]
    C --> D["Has decompile command?"]
    D -- "Yes" --> E["Execute decompilation"]
    D -- "No" --> F["Process other commands"]
    E --> G["Call decompileClassNode() or decompileToZip()"]
    G --> H["Save output to specified file"]
    H --> I["Exit application"]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:97-207](), [src/main/java/the/bytecode/club/bytecodeviewer/cli/CommandLineInput.java:209-505]()

The CLI provides options for:

1. Selecting the decompiler to use (`-decompiler`)
2. Specifying the input file (`-i`)
3. Specifying the output file (`-o`)
4. Selecting the target class to decompile (`-t`)
5. Getting a list of available decompilers (`-list`)

Example usage:
```
java -jar bytecodeviewer.jar -decompiler fernflower -i input.jar -o output.java -t com.example.MyClass
```

## Error Handling

The decompilation system has a robust error handling mechanism:

1. Each decompiler implementation catches exceptions during decompilation
2. Errors are formatted into informative messages including stack traces
3. Error messages are returned as strings that replace the decompiled code
4. Simulated errors can be enabled for testing via `Constants.DEV_FLAG_DECOMPILERS_SIMULATED_ERRORS`

Example error message format:
```
[Decompiler Name] ERROR! Please send the stacktrace to konloch@gmail.com

Suggested Fix: Click refresh class, if that doesn't work try another decompiler.

[Stack Trace]
```

Sources: [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/ProcyonDecompiler.java:122-123](), [src/main/java/the/bytecode/club/bytecodeviewer/decompilers/impl/FernFlowerDecompiler.java:198-199]()

## Summary

The Decompilation System in Bytecode Viewer provides a unified framework for integrating multiple decompilers and disassemblers. By abstracting the common functionality while allowing for decompiler-specific implementations, it enables users to easily switch between different decompilation approaches for analyzing Java bytecode.

The system's architecture achieves a balance between flexibility and consistency, making it possible to add new decompilers with minimal changes to the codebase. The integration with both the UI and CLI provides multiple ways to access the decompilation functionality, catering to different usage scenarios.

---


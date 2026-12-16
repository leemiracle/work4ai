<!-- source: DeepWiki mcp.deepwiki.com · repo JesusFreke/smali · page 5 Command-line Usage · fetched 2026-11-16 -->

# Command-line Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [baksmali/src/main/java/org/jf/baksmali/Adaptors/MethodDefinition.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/MethodDefinition.java)
- [baksmali/src/main/java/org/jf/baksmali/AnalysisArguments.java](baksmali/src/main/java/org/jf/baksmali/AnalysisArguments.java)
- [baksmali/src/main/java/org/jf/baksmali/BaksmaliOptions.java](baksmali/src/main/java/org/jf/baksmali/BaksmaliOptions.java)
- [baksmali/src/main/java/org/jf/baksmali/DexInputCommand.java](baksmali/src/main/java/org/jf/baksmali/DexInputCommand.java)
- [baksmali/src/main/java/org/jf/baksmali/DisassembleCommand.java](baksmali/src/main/java/org/jf/baksmali/DisassembleCommand.java)
- [baksmali/src/main/java/org/jf/baksmali/DumpCommand.java](baksmali/src/main/java/org/jf/baksmali/DumpCommand.java)
- [baksmali/src/main/java/org/jf/baksmali/ListClassesCommand.java](baksmali/src/main/java/org/jf/baksmali/ListClassesCommand.java)
- [baksmali/src/main/java/org/jf/baksmali/ListFieldOffsetsCommand.java](baksmali/src/main/java/org/jf/baksmali/ListFieldOffsetsCommand.java)
- [baksmali/src/main/java/org/jf/baksmali/ListReferencesCommand.java](baksmali/src/main/java/org/jf/baksmali/ListReferencesCommand.java)
- [baksmali/src/main/java/org/jf/baksmali/ListVtablesCommand.java](baksmali/src/main/java/org/jf/baksmali/ListVtablesCommand.java)
- [dexlib2/src/test/java/org/jf/dexlib2/analysis/CustomMethodInlineTableTest.java](dexlib2/src/test/java/org/jf/dexlib2/analysis/CustomMethodInlineTableTest.java)
- [util/src/test/java/org/jf/util/PathUtilTest.java](util/src/test/java/org/jf/util/PathUtilTest.java)

</details>



This page documents the command-line interface for the Smali and Baksmali tools, which enable working with Android's DEX (Dalvik Executable) files. Smali is an assembler that converts human-readable Smali syntax into DEX bytecode, while Baksmali is a disassembler that converts DEX bytecode into human-readable Smali syntax. For information about the Smali language syntax itself, refer to other sections of this documentation.

## Command Structure Overview

The tools follow a command-based interface structure where each type of operation is organized as a distinct command with its own set of options.

```mermaid
flowchart TD
    subgraph "Command Structure"
        main["Main Command Entry Point"]
        main --> disassemble["disassemble (dis, d)"]
        main --> classes["classes (class, c)"]
        main --> dump["dump (du)"]
        main --> fieldOffsets["fieldoffsets (fo)"]
        main --> vtables["vtables (vtable, v)"]
        main --> references["Reference Commands"]
        references --> strings["strings"]
        references --> methods["methods"]
        references --> fields["fields"]
        references --> types["types"]
    end
    
    subgraph "Common Arguments"
        input["Input File"]
        api["API Level (-a, --api)"]
    end
    
    main --- input
    main --- api
```

Sources: [baksmali/src/main/java/org/jf/baksmali/DexInputCommand.java:54-174](), [baksmali/src/main/java/org/jf/baksmali/DisassembleCommand.java:54-296](), [baksmali/src/main/java/org/jf/baksmali/ListClassesCommand.java:44-79](), [baksmali/src/main/java/org/jf/baksmali/ListVtablesCommand.java:50-157](), [baksmali/src/main/java/org/jf/baksmali/DumpCommand.java:46-108](), [baksmali/src/main/java/org/jf/baksmali/ListFieldOffsetsCommand.java:49-123](), [baksmali/src/main/java/org/jf/baksmali/ListReferencesCommand.java:42-76]()

## Input File Specification

All commands require an input file, which can be a DEX, APK, OAT, or ODEX file. The tools support working with multi-dex containers like APK files by allowing you to specify a particular entry.

```mermaid
flowchart LR
    subgraph "Input Types"
        dex[".dex file"]
        apk[".apk file"]
        oat[".oat file"]
        odex[".odex file"]
    end
    
    subgraph "Input Handling" 
        dexFileFactory["DexFileFactory"]
        multiDexContainer["MultiDexContainer"]
        dexBackedDexFile["DexBackedDexFile"]
    end
    
    dex --> dexFileFactory
    apk --> dexFileFactory
    oat --> dexFileFactory
    odex --> dexFileFactory
    
    dexFileFactory --> multiDexContainer
    multiDexContainer --> dexBackedDexFile
    
    subgraph "Command Processing"
        command["Command Implementation"]
        dexBackedDexFile --> command
    end
```

Sources: [baksmali/src/main/java/org/jf/baksmali/DexInputCommand.java:76-174]()

For multi-dex files, you can specify the specific entry to use with a path-like syntax:

```
app.apk/classes2.dex
```

For OAT files, which can contain multiple entries with complex names, you can use both full and partial entry names:

```
framework.oat/classes.dex
framework.oat/"/system/framework/framework.jar:classes2.dex"
```

Quoting an entry name forces an exact match, while unquoted names will match any entry containing that substring.

Sources: [baksmali/src/main/java/org/jf/baksmali/DexInputCommand.java:82-109]()

## Disassembling with Baksmali

The primary command for Baksmali is `disassemble` (with aliases `dis` and `d`), which converts DEX bytecode into readable Smali syntax.

### Basic Usage

```
baksmali disassemble [options] <dex-file>
```

### Main Options

| Option | Description |
|--------|-------------|
| `-o`, `--output <dir>` | Output directory (default: "out") |
| `-a`, `--api <api>` | Specify the Android API level |
| `-j`, `--jobs <n>` | Number of threads to use (default: available cores) |
| `--classes <classes>` | Comma-separated list of classes to disassemble |
| `--debug-info`, `--di <boolean>` | Include debug info in output (default: true) |

Sources: [baksmali/src/main/java/org/jf/baksmali/DisassembleCommand.java:54-138]()

### Formatting Options

| Option | Description |
|--------|-------------|
| `--code-offsets`, `--offsets`, `--off` | Add code offset comments |
| `-l`, `--use-locals` | Use .locals instead of .registers directive |
| `--accessor-comments`, `--ac <boolean>` | Generate helper comments for synthetic accessors (default: true) |
| `--normalize-virtual-methods`, `--norm`, `--nvm` | Normalize virtual method references |
| `--parameter-registers`, `--preg`, `--pr <boolean>` | Use pNN syntax for method parameter registers (default: true) |
| `--sequential-labels`, `--seq`, `--sl` | Create sequential label names instead of address-based |
| `--implicit-references`, `--implicit`, `--ir` | Use implicit method and field references for current class |

Sources: [baksmali/src/main/java/org/jf/baksmali/DisassembleCommand.java:72-134]()

### Register Information

The `-r`, `--register-info` option outputs comments about register types in the disassembled code. It accepts a comma-separated list of one or more of these values:

| Value | Description |
|-------|-------------|
| `ALL` | All pre and post register information |
| `ALLPRE` | Pre-instruction register information |
| `ALLPOST` | Post-instruction register information |
| `ARGS` | Register information for method arguments |
| `DEST` | Register information for destination registers |
| `MERGE` | Register information at merge points |
| `FULLMERGE` | Full register information at merge points |

Sources: [baksmali/src/main/java/org/jf/baksmali/DisassembleCommand.java:119-124](), [baksmali/src/main/java/org/jf/baksmali/BaksmaliOptions.java:64-71]()

### Resource Resolution

The `--resolve-resources`, `--rr` option attempts to find any resource ID references in the bytecode and add comments with the resource names. It requires two parameters:

```
--resolve-resources <resource-prefix> <public.xml-file>
```

Example:
```
--resolve-resources android.R framework/res/values/public.xml
```

This option can be specified multiple times for different resource packages.

Sources: [baksmali/src/main/java/org/jf/baksmali/DisassembleCommand.java:77-84](), [baksmali/src/main/java/org/jf/baksmali/BaksmaliOptions.java:79-111]()

### Class Path Options

These options control how Baksmali resolves classes for analysis:

| Option | Description |
|--------|-------------|
| `-b`, `--bootclasspath`, `--bcp <classpath>` | Colon-separated list of bootclasspath files |
| `-c`, `--classpath`, `--cp <classpath>` | Colon-separated list of additional classpath files |
| `-d`, `--classpath-dir`, `--cpd`, `--dir <dir>` | Directory to search for classpath files |

Sources: [baksmali/src/main/java/org/jf/baksmali/AnalysisArguments.java:54-75]()

## Utility Commands

Baksmali includes several utility commands for inspecting DEX files:

### Listing Classes

```
baksmali classes [options] <dex-file>
```

Outputs a list of all classes in the DEX file.

Sources: [baksmali/src/main/java/org/jf/baksmali/ListClassesCommand.java:44-79]()

### Listing Virtual Method Tables

```
baksmali vtables [options] <dex-file>
```

Lists the virtual method tables for classes in a DEX file.

Options:
- `--classes <classes>` - Comma-separated list of classes to show vtables for
- `--override-oat-version <version>` - Uses a classpath for the given OAT version

Sources: [baksmali/src/main/java/org/jf/baksmali/ListVtablesCommand.java:50-157]()

### Listing Field Offsets

```
baksmali fieldoffsets [options] <dex-file>
```

Lists the instance field offsets for classes in a DEX file.

Sources: [baksmali/src/main/java/org/jf/baksmali/ListFieldOffsetsCommand.java:49-123]()

### Dumping DEX Files

```
baksmali dump [options] <dex-file>
```

Prints an annotated hex dump of the given DEX file, showing the file structure and contents.

Sources: [baksmali/src/main/java/org/jf/baksmali/DumpCommand.java:46-108]()

## Workflow Diagram

```mermaid
flowchart LR
    subgraph "Input Files"
        apk["APK File"]
        dex["DEX File"]
        odex["ODEX File"]
        oat["OAT File"]
    end
    
    subgraph "Processing"
        disassemble["baksmali disassemble"]
        assemble["smali assemble"]
    end
    
    subgraph "Output/Analysis"
        smaliFiles["Smali Files (.smali)"]
        newDex["New DEX File"]
        utilities["Utility Commands"]
    end
    
    apk --> disassemble
    dex --> disassemble
    odex --> disassemble
    oat --> disassemble
    
    disassemble --> smaliFiles
    smaliFiles --> assemble
    assemble --> newDex
    
    dex --> utilities
    utilities --> report["Analysis Report"]
```

Sources: [baksmali/src/main/java/org/jf/baksmali/DisassembleCommand.java:145-185](), [baksmali/src/main/java/org/jf/baksmali/DexInputCommand.java:111-173]()

## Code Structure Relationships

```mermaid
classDiagram
    class DexInputCommand {
        +inputList
        +apiLevel
        +loadDexFile()
    }
    
    class DisassembleCommand {
        +debugInfo
        +codeOffsets
        +jobs
        +localsDirective
        +outputDir
        +registerInfoTypes
        +run()
        +getOptions()
    }
    
    class BaksmaliOptions {
        +apiLevel
        +debugInfo
        +codeOffsets
        +registerInfo
        +parameterRegisters
        +localsDirective
        +sequentialLabels
        +resourceIds
    }
    
    class MethodDefinition {
        +classDef
        +method
        +methodImpl
        +writeTo()
    }
    
    DexInputCommand <|-- DisassembleCommand
    DexInputCommand <|-- ListClassesCommand
    DexInputCommand <|-- ListVtablesCommand
    DexInputCommand <|-- DumpCommand
    DexInputCommand <|-- ListFieldOffsetsCommand
    DexInputCommand <|-- ListReferencesCommand
    
    DisassembleCommand --> BaksmaliOptions : creates
    BaksmaliOptions --> MethodDefinition : configures
```

Sources: [baksmali/src/main/java/org/jf/baksmali/DexInputCommand.java:54-56](), [baksmali/src/main/java/org/jf/baksmali/DisassembleCommand.java:58-59](), [baksmali/src/main/java/org/jf/baksmali/BaksmaliOptions.java:50-53](), [baksmali/src/main/java/org/jf/baksmali/Adaptors/MethodDefinition.java:61-65]()

## Advanced Use Cases

### Working with ODEX/OAT Files

When working with ODEX or OAT files, you may need to specify additional options:

```
baksmali disassemble --bootclasspath /path/to/boot.oat --allow-odex-opcodes system.odex
```

If the file contains optimized opcodes, Baksmali will attempt to deodex them if possible.

Sources: [baksmali/src/main/java/org/jf/baksmali/DisassembleCommand.java:136-139](), [baksmali/src/main/java/org/jf/baksmali/DisassembleCommand.java:164-169]()

### Register Information Output

When using the `--register-info` option, comments are added before and/or after each instruction showing the register types:

```
# v0=(this:Lcom/example/MyClass;)
# v1=(Ljava/lang/String;)
invoke-virtual {v0, v1}, Lcom/example/MyClass;->processString(Ljava/lang/String;)V
# v0=(this:Lcom/example/MyClass;)
```

This can be particularly useful for debugging and understanding the code flow.

Sources: [baksmali/src/main/java/org/jf/baksmali/DisassembleCommand.java:258-284](), [baksmali/src/main/java/org/jf/baksmali/Adaptors/MethodDefinition.java:502-510]()

## Example Commands

Here are some common usage examples:

1. Disassemble a DEX file to the default "out" directory:
   ```
   baksmali disassemble classes.dex
   ```

2. Disassemble a specific class from an APK file:
   ```
   baksmali disassemble --classes com.example.MyClass app.apk
   ```

3. Disassemble with full register information and code offsets:
   ```
   baksmali disassemble --register-info ALL --code-offsets classes.dex
   ```

4. List all classes in a DEX file:
   ```
   baksmali classes classes.dex
   ```

5. Dump the annotated hex content of a DEX file:
   ```
   baksmali dump classes.dex
   ```

6. Disassemble with resource resolution:
   ```
   baksmali disassemble --resolve-resources android.R framework/res/values/public.xml app.apk
   ```

Sources: [baksmali/src/main/java/org/jf/baksmali/DisassembleCommand.java:145-185]()

## Command-line Options Summary Table

The following table summarizes the most commonly used options across commands:

| Option | Commands | Description |
|--------|----------|-------------|
| `-h`, `--help` | All | Show usage information |
| `-a`, `--api <api>` | All | Specify Android API level |
| `-o`, `--output <dir>` | disassemble | Output directory |
| `-j`, `--jobs <n>` | disassemble | Number of parallel threads |
| `--debug-info <boolean>` | disassemble | Include debug information |
| `--code-offsets` | disassemble | Show code offsets |
| `-r`, `--register-info` | disassemble | Show register information |
| `--classes <classes>` | disassemble, vtables | Specify classes to process |
| `--bootclasspath <path>` | disassemble, vtables, fieldoffsets | Set bootclasspath |
| `--classpath <path>` | disassemble, vtables, fieldoffsets | Add to classpath |

Sources: [baksmali/src/main/java/org/jf/baksmali/DisassembleCommand.java:60-135](), [baksmali/src/main/java/org/jf/baksmali/DexInputCommand.java:56-60](), [baksmali/src/main/java/org/jf/baksmali/AnalysisArguments.java:54-75]()

---


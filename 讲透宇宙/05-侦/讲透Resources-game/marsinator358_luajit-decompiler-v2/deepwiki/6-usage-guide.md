<!-- source: DeepWiki mcp.deepwiki.com · repo marsinator358/luajit-decompiler-v2 · page 6 Usage Guide · fetched 2026-11-16 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.cpp](main.cpp)

</details>



This guide provides comprehensive instructions for using the LuaJIT Decompiler v2, a tool designed to convert LuaJIT bytecode files back into readable Lua source code. For information about the internal decompilation pipeline, see [Decompilation Pipeline](#2).

## 1. Installation and Setup

The LuaJIT Decompiler v2 is a standalone executable that requires no installation process.

1. Download the latest release from the project's GitHub repository
2. Place the executable in any location on your system
3. No additional dependencies are required

Sources: [README.md:9-11]()

## 2. Basic Usage

There are two primary ways to use the decompiler:

### 2.1 GUI Mode (Drag and Drop)

The simplest way to use the decompiler is through the drag-and-drop interface:

1. Locate your LuaJIT bytecode file(s) or folder in your file explorer
2. Drag and drop the file or folder onto the `luajit-decompiler-v2.exe` executable
3. If no file is provided, a file selection dialog will appear
4. Decompiled Lua files will be created in the `output` folder located in the same directory as the executable

### 2.2 Command Line Mode

For more control over the decompilation process, you can use the command line interface:

```
luajit-decompiler-v2.exe INPUT_PATH [options]
```

Where `INPUT_PATH` can be either:
- A single LuaJIT bytecode file
- A directory containing LuaJIT bytecode files (will be processed recursively)

Sources: [README.md:9-13](), [main.cpp:248-261]()

## 3. Command Line Options

The decompiler supports several command line options to customize its behavior:

| Option | Short | Long | Description |
|--------|-------|------|-------------|
| Help | `-h`, `-?` | `--help` | Display usage information |
| Output Path | `-o` | `--output` | Specify custom output directory |
| Extension Filter | `-e` | `--extension` | Only process files with specified extension |
| Silent Assertions | `-s` | `--silent_assertions` | Skip error dialogs and auto-skip failed files |
| Force Overwrite | `-f` | `--force_overwrite` | Always overwrite existing files |
| Ignore Debug Info | `-i` | `--ignore_debug_info` | Ignore debug information in bytecode |
| Minimize Diffs | `-m` | `--minimize_diffs` | Optimize output formatting to help minimize diffs |
| Unrestricted ASCII | `-u` | `--unrestricted_ascii` | Disable default UTF-8 encoding restrictions |

Sources: [main.cpp:175-207](), [main.cpp:248-261]()

## 4. Decompilation Workflow

The following diagram illustrates the basic workflow when using the decompiler:

```mermaid
flowchart TD
    subgraph "Input Methods"
        A1["Command Line Usage"] --> B
        A2["Drag and Drop"] --> B
        A3["File Dialog"] --> B
    end
    
    B["Input Processing"] --> C
    
    subgraph "Input Types"
        C["Determine Input Type"] --> D1["Single File"]
        C --> D2["Directory"]
        
        D2 --> E["Find Files Recursively"]
        E --> F["Filter by Extension"]
    end
    
    D1 --> G
    F --> G["Decompile Files"]
    
    G --> H["Output .lua Files"]
    
    subgraph "Error Handling"
        G --> ERR["Error Detection"]
        ERR --> E1["Cancel"]
        ERR --> E2["Retry"]
        ERR --> E3["Continue/Skip"]
    end
```

Sources: [main.cpp:46-64](), [main.cpp:66-120](), [main.cpp:225-373]()

## 5. Example Usage Scenarios

### 5.1 Decompiling a Single File

To decompile a single bytecode file:

```
luajit-decompiler-v2.exe path/to/bytecode_file
```

The decompiled Lua file will be written to `./output/bytecode_file.lua`.

### 5.2 Decompiling Multiple Files

To decompile all bytecode files in a directory and its subdirectories:

```
luajit-decompiler-v2.exe path/to/directory
```

The decompiled files will maintain the same directory structure in the output folder.

### 5.3 Filtering by Extension

To decompile only files with a specific extension:

```
luajit-decompiler-v2.exe path/to/directory -e .ljbc
```

### 5.4 Using a Custom Output Directory

To specify a custom output directory:

```
luajit-decompiler-v2.exe path/to/directory -o path/to/output
```

Sources: [main.cpp:122-214](), [main.cpp:248-261]()

## 6. Decompilation Process

When you run the decompiler, it performs the following operations on each file:

```mermaid
sequenceDiagram
    participant U as "User"
    participant DC as "Decompiler"
    participant BC as "Bytecode Parser"
    participant AST as "AST Builder"
    participant LG as "Lua Generator"
    participant FS as "File System"
    
    U->>DC: Provide input path and options
    DC->>FS: Read input file(s)
    DC->>BC: Process bytecode
    Note over BC: Parse header, prototypes, instructions
    BC-->>DC: Bytecode data structure
    
    DC->>AST: Build AST
    Note over AST: Create syntax tree, optimize structure
    AST-->>DC: Abstract syntax tree
    
    DC->>LG: Generate Lua code
    Note over LG: Format and write source code
    LG->>FS: Write output .lua file
    
    DC-->>U: Report success/failure
```

Sources: [main.cpp:76-87](), [main.cpp:66-120]()

## 7. Internal Command-Line Argument Handling

The following diagram illustrates how the decompiler processes command-line arguments:

```mermaid
flowchart TD
    CmdArgs["Command-Line Arguments"] --> Parse["parse_arguments()"]
    
    Parse --> InputCheck["Check Input Path"]
    InputCheck --> |"Valid"| PathType["Determine Path Type"]
    InputCheck --> |"Invalid"| Fail["Fail with Error"]
    
    PathType --> |"Directory"| RecursiveFind["find_files_recursively()"]
    PathType --> |"File"| SingleFile["Process Single File"]
    
    RecursiveFind --> FileList["List of Files to Process"]
    SingleFile --> FileList
    
    FileList --> Decompile["decompile_files_recursively()"]
    Decompile --> Output["Write Output Files"]
    
    subgraph "Argument Processing"
        ArgHelp["--help / -h / -?"]
        ArgOutput["--output / -o"]
        ArgExt["--extension / -e"]
        ArgSilent["--silent_assertions / -s"]
        ArgForce["--force_overwrite / -f"]
        ArgIgnore["--ignore_debug_info / -i"]
        ArgMin["--minimize_diffs / -m"]
        ArgAscii["--unrestricted_ascii / -u"]
    end
    
    Parse --> Argument["Check Each Argument"]
    Argument --> ArgHelp
    Argument --> ArgOutput
    Argument --> ArgExt
    Argument --> ArgSilent
    Argument --> ArgForce
    Argument --> ArgIgnore
    Argument --> ArgMin
    Argument --> ArgAscii
```

Sources: [main.cpp:122-214](), [main.cpp:225-373]()

## 8. Error Handling

The decompiler provides different error handling approaches depending on the execution mode and options:

1. **GUI Mode (Default)**: When an error occurs, a dialog box appears with options to:
   - Cancel: Abort the entire decompilation process
   - Retry: Try to decompile the current file again
   - Continue: Skip the current file and continue with the next

2. **Silent Mode** (with `-s` option): Errors are printed to the console without dialog boxes, and problematic files are automatically skipped.

3. **Command Line Mode**: Errors are printed to the console and the decompiler proceeds according to the option selected.

Sources: [main.cpp:88-112]()

## 9. Advanced Usage

### 9.1 Working with Stripped Bytecode

By default, the decompiler attempts to use debug information present in bytecode files to recover local variable names and line numbers. When working with stripped bytecode (bytecode with debug information removed), use the `-i` option:

```
luajit-decompiler-v2.exe stripped_bytecode.bin -i
```

This instructs the decompiler to ignore missing debug information and generate placeholder variable names.

### 9.2 Minimizing Diffs

When comparing decompiled code with original sources, the `-m` option helps produce output that's more likely to match the original formatting:

```
luajit-decompiler-v2.exe bytecode.bin -m
```

### 9.3 Working with Non-ASCII Text

For bytecode containing non-standard characters, the `-u` option disables default UTF-8 encoding restrictions:

```
luajit-decompiler-v2.exe international_bytecode.bin -u
```

Sources: [main.cpp:175-207](), [main.cpp:248-261]()

## 10. Troubleshooting

### Common Error Cases

1. **Invalid Bytecode**: If the input file is not valid LuaJIT bytecode, the decompiler will report an error.
2. **File Access Issues**: Ensure you have read access to the input files and write access to the output directory.
3. **Missing Directories**: The decompiler creates output directories as needed, but parent directories must exist.

### Addressing Decompilation Failures

If a file fails to decompile:

1. Try using the `-i` option to ignore debug information
2. Check that the file is valid LuaJIT bytecode
3. Run with the `-s` option to automatically skip problematic files in batch operations

Sources: [main.cpp:88-112](), [main.cpp:175-207]()

---


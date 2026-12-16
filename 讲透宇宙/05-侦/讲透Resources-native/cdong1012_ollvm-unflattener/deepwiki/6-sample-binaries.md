<!-- source: DeepWiki mcp.deepwiki.com · repo cdong1012/ollvm-unflattener · page 6 Sample Binaries · fetched 2026-11-16 -->

# Sample Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/linux/deob_CFF.bin](samples/linux/deob_CFF.bin)
- [samples/linux/deob_CFF_full.bin](samples/linux/deob_CFF_full.bin)
- [samples/linux64/deob_CFF_full_linux64.bin](samples/linux64/deob_CFF_full_linux64.bin)
- [samples/win/deob_CFF_win.bin](samples/win/deob_CFF_win.bin)
- [samples/win/deob_CFF_win_full.bin](samples/win/deob_CFF_win_full.bin)
- [samples/win64/deob_CFF_win64.bin](samples/win64/deob_CFF_win64.bin)
- [samples/win64/deob_CFF_win64_full.bin](samples/win64/deob_CFF_win64_full.bin)

</details>



## Purpose and Scope

This page documents the sample binaries provided in the OLLVM-unflattener repository for testing and demonstration purposes. These binaries serve as practical examples of control flow flattened executables and their deobfuscated counterparts, allowing users to understand how the deobfuscation process works and to verify the tool's functionality. For details on how to use the unflattener tool with these samples, see [Basic Usage](#1.2).

Sources: `samples/linux64/deob_CFF_full_linux64.bin`, `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`, `samples/linux/deob_CFF.bin`, `samples/linux/deob_CFF_full.bin`

## Sample Binary Organization

The sample binaries are organized by platform and obfuscation state:

```mermaid
flowchart TD
    samples["samples/"]
    linux["linux/"]
    linux64["linux64/"]
    win64["win64/"]
    
    deob_linux["deob_CFF.bin - Basic deobfuscated Linux binary"]
    deob_linux_full["deob_CFF_full.bin - Fully deobfuscated Linux binary"]
    
    deob_linux64["deob_CFF_full_linux64.bin - Fully deobfuscated Linux 64-bit binary"]
    
    deob_win64["deob_CFF_win64.bin - Basic deobfuscated Windows 64-bit binary"]
    deob_win64_full["deob_CFF_win64_full.bin - Fully deobfuscated Windows 64-bit binary"]
    
    samples --> linux
    samples --> linux64
    samples --> win64
    
    linux --> deob_linux
    linux --> deob_linux_full
    
    linux64 --> deob_linux64
    
    win64 --> deob_win64
    win64 --> deob_win64_full
```

Sources: `samples/linux64/deob_CFF_full_linux64.bin`, `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`, `samples/linux/deob_CFF.bin`, `samples/linux/deob_CFF_full.bin`

## Sample Binary Naming Convention

The naming convention of the sample binaries follows a consistent pattern that indicates the state of the binary and its target platform:

| Prefix | Middle   | Suffix          | Description                                           |
|--------|----------|-----------------|-------------------------------------------------------|
| deob_  | CFF      | .bin            | Basic deobfuscated Control Flow Flattened binary      |
| deob_  | CFF_full | .bin            | Fully deobfuscated Control Flow Flattened binary      |
| deob_  | CFF      | _win64.bin      | Basic deobfuscated Windows 64-bit binary              |
| deob_  | CFF_full | _win64.bin      | Fully deobfuscated Windows 64-bit binary              |
| deob_  | CFF_full | _linux64.bin    | Fully deobfuscated Linux 64-bit binary                |

Sources: `samples/linux64/deob_CFF_full_linux64.bin`, `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`, `samples/linux/deob_CFF.bin`, `samples/linux/deob_CFF_full.bin`

## Binary Transformation Process

The samples represent different stages in the deobfuscation process, as illustrated below:

```mermaid
flowchart LR
    original["Original Binary"]
    obfuscated["Obfuscated Binary\n(OLLVM CFF)"]
    basic_deob["Basic Deobfuscated Binary\n(deob_CFF.bin)"]
    full_deob["Fully Deobfuscated Binary\n(deob_CFF_full.bin)"]
    
    original -->|"OLLVM Compilation"| obfuscated
    obfuscated -->|"Basic Unflattening"| basic_deob
    obfuscated -->|"Full Unflattening\n(with recursive calls)"| full_deob
```

Sources: `samples/linux/deob_CFF.bin`, `samples/linux/deob_CFF_full.bin`, `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`

## Windows Sample Binaries

The Windows samples are 64-bit PE (Portable Executable) files and include:

### deob_CFF_win64.bin

A basic deobfuscated Windows 64-bit binary. This sample demonstrates the result of applying the unflattener to a single function.

Key features:
- Contains a `target_function` with various operations and control flows
- Includes file I/O operations for demonstration
- Contains mutex handling for synchronization
- Includes timestamp logging functionality

### deob_CFF_win64_full.bin

A fully deobfuscated Windows 64-bit binary, processed with recursive unflattening to handle all obfuscated functions, including those reached through function calls.

The binary contains functions that perform:
- File creation and reading operations
- Mutex management
- Factorial calculation
- Timestamp generation and logging
- Backup file creation

Sources: `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`

```mermaid
flowchart TD
    subgraph "deob_CFF_win64_full.bin"
        main["main()"]
        target["target_function()"]
        file_ops["File Operations"]
        sync["Synchronization Operations"]
        math["Mathematical Functions"]
        
        main --> target
        target --> file_ops
        target --> sync
        target --> math
    end
```

Sources: `samples/win64/deob_CFF_win64_full.bin`

## Linux Sample Binaries

The Linux samples are ELF (Executable and Linkable Format) files and include:

### deob_CFF.bin

A basic deobfuscated Linux binary showing the result of applying the unflattener to a single function.

Key features:
- Simple target function with arithmetic operations
- Basic control flow structures (if/else, loops)
- Console output using printf

### deob_CFF_full.bin

A fully deobfuscated Linux binary processed with recursive unflattening to handle all obfuscated functions throughout the program.

This sample contains more complex functionality than the basic sample:
- Multiple target functions
- More complex control flow structures
- Memory operations using memcpy

### deob_CFF_full_linux64.bin

A fully deobfuscated Linux 64-bit binary, similar to deob_CFF_full.bin but compiled for 64-bit architecture.

Sources: `samples/linux/deob_CFF.bin`, `samples/linux/deob_CFF_full.bin`, `samples/linux64/deob_CFF_full_linux64.bin`

```mermaid
flowchart TD
    subgraph "deob_CFF.bin/deob_CFF_full.bin"
        main["main()"]
        target["target_function()"]
        arithmetic["Arithmetic Operations"]
        control_flow["Control Flow Structures"]
        
        main --> target
        target --> arithmetic
        target --> control_flow
    end
```

Sources: `samples/linux/deob_CFF.bin`, `samples/linux/deob_CFF_full.bin`

## Examining Sample Binaries

The sample binaries can be examined and analyzed using standard binary analysis tools:

### For Linux Binaries:
- `objdump -d <binary>` - Disassemble the binary
- `readelf -a <binary>` - Show ELF header information
- `strings <binary>` - Extract readable strings

### For Windows Binaries:
- `dumpbin /all <binary>` (Windows SDK)
- PE-Explorer or PE-Bear for GUI-based analysis
- `strings <binary>` or equivalent for extracting readable strings

### Sample Output Examination

Each binary produces different output when executed. The Linux binaries print arithmetic results and loop information, while Windows binaries output information about file operations, mutex acquisition, and timestamp data.

Example strings from the Windows binaries include:

| Binary | Example Strings |
|--------|----------------|
| deob_CFF_win64_full.bin | "Starting target_function", "This is a test file for OLLVM", "Created test file successfully" |
| deob_CFF_win64.bin | "Starting program...", "Calling target_function with value: %d", "Program execution completed." |

Example strings from the Linux binaries include:

| Binary | Example Strings |
|--------|----------------|
| deob_CFF.bin | "Target function argument is too large", "i = %d", "n = %d" |
| deob_CFF_full.bin | Similar to deob_CFF.bin but with additional function outputs |

Sources: `samples/linux/deob_CFF.bin`, `samples/win64/deob_CFF_win64_full.bin`

## Memory Layout and Function Structure

The sample binaries demonstrate the transformation from flattened to unflattened control flow structures. This transformation is evident in the memory layout and function structures.

```mermaid
flowchart TD
    subgraph "Flattened Control Flow (Original)"
        dispatcher["Dispatcher Block"]
        bb1["Basic Block 1"]
        bb2["Basic Block 2"]
        bb3["Basic Block 3"]
        bb4["Basic Block 4"]
        
        dispatcher -->|"state=1"| bb1
        dispatcher -->|"state=2"| bb2
        dispatcher -->|"state=3"| bb3
        dispatcher -->|"state=4"| bb4
        
        bb1 -->|"Update state variable"| dispatcher
        bb2 -->|"Update state variable"| dispatcher
        bb3 -->|"Update state variable"| dispatcher
        bb4 -->|"Update state variable"| dispatcher
    end
    
    subgraph "Unflattened Control Flow (Deobfuscated)"
        entry["Entry Block"]
        block1["Basic Block 1"]
        block2["Basic Block 2"]
        block3["Basic Block 3"]
        block4["Basic Block 4"]
        exit["Exit Block"]
        
        entry --> block1
        block1 --> block2
        block2 -->|"condition=true"| block3
        block2 -->|"condition=false"| block4
        block3 --> exit
        block4 --> exit
    end
```

Sources: `samples/linux/deob_CFF.bin`, `samples/linux/deob_CFF_full.bin`, `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`

## Using the Sample Binaries

These sample binaries serve multiple purposes:

1. **Demonstration** - They demonstrate the effectiveness of the OLLVM-unflattener tool
2. **Testing** - They can be used to test the unflattener on known obfuscated binaries
3. **Learning** - They allow users to study the differences between obfuscated and deobfuscated code
4. **Validation** - They can serve as references to validate the correctness of deobfuscation results

To effectively use these samples:

1. Examine the binaries using tools like objdump, readelf, or PE viewers
2. Run the binaries to observe their behavior
3. Compare the deobfuscated binaries with the original obfuscated versions
4. Use the unflattener tool on the obfuscated binaries and compare the results with the provided deobfuscated samples

Sources: `samples/linux64/deob_CFF_full_linux64.bin`, `samples/win64/deob_CFF_win64.bin`, `samples/win64/deob_CFF_win64_full.bin`, `samples/linux/deob_CFF.bin`, `samples/linux/deob_CFF_full.bin`

## Function Type Examples in Samples

The sample binaries contain various function types that demonstrate different aspects of control flow flattening and deobfuscation:

```mermaid
flowchart LR
    subgraph "Function Types in Samples"
        direction TB
        main["Main Functions"]
        arithmetic["Arithmetic Functions"]
        io["I/O Functions"]
        control["Control Flow Functions"]
        utility["Utility Functions"]
        
        main --- arithmetic
        main --- io
        main --- control
        main --- utility
        
        arithmetic -->|"Examples"| math["- Factorial calculation\n- Addition/Multiplication\n- Bit manipulation"]
        io -->|"Examples"| file_ops["- File creation\n- File reading\n- Console output"]
        control -->|"Examples"| flow["- Conditional branches\n- Loops\n- Switch statements"]
        utility -->|"Examples"| utils["- Memory operations\n- Synchronization\n- Timestamp generation"]
    end
```

Sources: `samples/linux/deob_CFF.bin`, `samples/win64/deob_CFF_win64_full.bin`

---


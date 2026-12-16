<!-- source: DeepWiki mcp.deepwiki.com · repo suleram/View8 · page 6 Workflow Examples · fetched 2026-11-16 -->

# Workflow Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Parser/parse_v8cache.py](Parser/parse_v8cache.py)
- [README.md](README.md)
- [Simplify/simplify.py](Simplify/simplify.py)
- [Translate/jump_blocks.py](Translate/jump_blocks.py)

</details>



## Purpose

This page provides concrete examples of the View8 system's workflow, demonstrating how V8 cache files are processed through various stages to produce readable JavaScript-like code. These examples illustrate how the key components of the system work together in practical scenarios.

For information about the overall system architecture, see [System Architecture](#2). For details on individual systems, refer to the [Parser System](#3), [Translation System](#4), or [Simplification System](#5) pages.

## End-to-End Workflow

The following diagram illustrates the complete end-to-end workflow of View8, from providing a V8 cache file to receiving decompiled output:

```mermaid
sequenceDiagram
    actor User
    participant View8 as "view8.py"
    participant Parser as "parse_v8cache.py"
    participant VersionDetector as "VersionDetector.exe"
    participant Disassembler as "V8 Binary (version-specific)"
    participant SFIParser as "sfi_file_parser.py"
    participant Translator as "translate.py"
    participant JumpBlocks as "jump_blocks.py"
    participant Simplifier as "simplify.py"
    
    User->>View8: "Run with input file and options"
    Note over View8: "Process command-line arguments"
    
    alt Already disassembled file
        View8->>SFIParser: "parse_file(input_file)"
    else Normal V8 cache file
        View8->>Parser: "parse_v8cache_file(file, out_name, view8_dir, binary_path)"
        Parser->>VersionDetector: "get_version(view8_dir, file_name)"
        VersionDetector-->>Parser: "Return detected V8 version"
        Parser->>Disassembler: "run_disassembler_binary(binary_path, file_name, out_file_name)"
        Disassembler-->>Parser: "Write disassembled output to file"
        Parser->>SFIParser: "parse_file(out_name)"
    end
    
    SFIParser-->>View8: "Return array of SharedFunctionInfo objects"
    
    loop For each SharedFunctionInfo
        View8->>Translator: "translate_bytecode(sfi)"
        Translator->>JumpBlocks: "convert_jumps_to_logical_flow(name, code, jump_table)"
        JumpBlocks-->>Translator: "Return code with logical control structures"
        Translator-->>View8: "Return translated code"
        
        View8->>Simplifier: "simplify_translated_bytecode(sfi, code)"
        Simplifier-->>View8: "Return simplified code"
    end
    
    View8->>User: "Write output file with selected format(s)"
```

Sources: [Parser/parse_v8cache.py:46-63](), [README.md:18-46]()

## Example 1: Basic Command-Line Usage

This example demonstrates the basic usage patterns for View8.

### Standard Decompilation

To decompile a V8 cache file named `example.jsc` and output the results to `example.js`:

```
python view8.py example.jsc example.js
```

When this command is executed, View8 will:

1. Detect the V8 bytecode version using VersionDetector.exe
2. Select the appropriate disassembler binary
3. Disassemble the file
4. Parse the disassembled output
5. Translate and simplify each function
6. Write the decompiled code to example.js

### Working with Already Disassembled Files

If you already have a disassembled file (perhaps from a previous run or manual disassembly):

```
python view8.py disassembled.txt output.js --disassembled
```

This bypasses the version detection and disassembly steps, starting directly with the parsing of the disassembled file.

### Multiple Output Formats

View8 supports multiple output formats, which can be combined:

```
python view8.py example.jsc example.js -e v8_opcode translated decompiled
```

This command will include the original V8 opcodes, the translated bytecode, and the final decompiled code in the output file.

Sources: [README.md:18-46]()

## Example 2: Version Detection and Disassembly

This example demonstrates how View8 handles version detection and disassembly of a V8 cache file.

```mermaid
flowchart TD
    Start["parse_v8cache_file(file_name, out_name, view8_dir, binary_path)"] --> CheckBinary{"Binary path\nprovided?"}
    
    CheckBinary -->|"No"| DetectVersion["get_version(view8_dir, file_name)"]
    DetectVersion --> SelectBinary["Select binary based on version"]
    SelectBinary --> RunBinary["run_disassembler_binary(binary_path, file_name, out_name)"]
    
    CheckBinary -->|"Yes"| RunBinary
    
    RunBinary --> ParseOutput["parse_disassembled_file(out_name)"]
    ParseOutput --> ReturnFunctions["Return parsed functions"]
```

When the `parse_v8cache_file` function is called:

1. If no binary path is provided, View8 detects the V8 version using `VersionDetector.exe`:
   ```
   > VersionDetector.exe -f example.jsc
   9.4.146.24
   ```

2. It then selects the appropriate disassembler (e.g., `9.4.146.24.exe`) from the Bin directory.

3. The disassembler binary is executed with the input file:
   ```
   > Bin/9.4.146.24.exe example.jsc > disassembled.txt
   ```

4. The disassembled file is parsed to extract SharedFunctionInfo objects.

Sources: [Parser/parse_v8cache.py:7-63]()

## Example 3: Jump Block Translation

This example demonstrates how View8 translates linear bytecode with jumps into structured control flow.

### Jump Table Construction

Before translation, View8 builds a jump table by analyzing jump instructions in the bytecode. Each jump entry includes:
- The type of jump (Loop, Exception, If, Jump, etc.)
- Start and end offsets
- Additional metadata specific to the jump type

```mermaid
flowchart TD
    subgraph "Before Translation"
        B1["line 0: LdaSmi [1]"]
        B2["line 1: Star r0"]
        B3["line 2: LdaSmi [10]"]
        B4["line 3: TestLessThan r0"]
        B5["line 4: JumpIfFalse [8]"]
        B6["line 5: Inc r0"]
        B7["line 6: Jump [2]"]
        B8["line 7: Return"]
    end
    
    subgraph "Jump Table"
        J1["If: start=4, end=8"]
        J2["Jump: start=6, end=2"]
    end
    
    subgraph "After Translation"
        A1["{"]
        A2["r0 = 1"]
        A3["while (true)"]
        A4["{"]
        A5["if (r0 < 10)"]
        A6["{"]
        A7["r0++"]
        A8["continue"]
        A9["}"]
        A10["break"]
        A11["}"]
        A12["return"]
        A13["}"]
    end
    
    B1 --> J1
    B5 --> J1
    B6 --> J2
    B7 --> J2
    
    J1 --> A5
    J2 --> A3
```

### Loop Handling Example

The jump_blocks.py module converts loops by identifying backward jumps and wrapping them in `while (true)` blocks with appropriate `break` and `continue` statements.

For the bytecode pattern:
```
LdaSmi [1]
Star r0
LdaSmi [10]
TestLessThan r0
JumpIfFalse [end]
Inc r0
Jump [loop_start]
```

The `handle_loop` method in [Translate/jump_blocks.py:121-135]() identifies this pattern and produces:

```javascript
{
  r0 = 1;
  while (true)
  {
    if (!(r0 < 10)) break;
    r0++;
  }
}
```

### If-Else Handling Example

For if-else statements, View8 identifies conditional jumps and determines if they should be treated as standalone if statements, if-else statements, or complex conditions with && and ||.

For the bytecode pattern:
```
LdaSmi [5]
Star r0
TestLessThan r1
JumpIfFalse [else_branch]
// if body
Jump [end]
// else body
```

The `handle_if_statement` method in [Translate/jump_blocks.py:326-364]() produces:

```javascript
{
  r0 = 5;
  if (r1 < r0)
  {
    // if body
  }
  else
  {
    // else body
  }
}
```

### Switch-Case Handling Example

Switch statements are identified by patterns of consecutive conditional jumps with the same end point.

For a series of compare-and-jump instructions, the `handle_switch` method in [Translate/jump_blocks.py:213-274]() generates structured switch-case blocks:

```javascript
{
  switch (value)
  {
    case CASE_0:
    {
      // case 0 code
      break;
    }
    case CASE_1:
    {
      // case 1 code
      break;
    }
    default:
    {
      // default code
    }
  }
}
```

Sources: [Translate/jump_blocks.py:11-428]()

## Example 4: Code Simplification

This example demonstrates how View8 simplifies translated bytecode to produce more readable code.

### Register Replacement

The simplification process tracks register values and replaces registers with their constant values when possible:

```mermaid
flowchart TD
    subgraph "Before Simplification"
        B1["r0 = 5"]
        B2["r1 = 10"]
        B3["r2 = r0 + r1"]
        B4["r3 = r2 * 2"]
        B5["return r3"]
    end
    
    subgraph "Register Tracking"
        R1["r0: 5 (constant)"]
        R2["r1: 10 (constant)"]
        R3["r2: r0 + r1 (will be simplified)"]
        R4["r3: r2 * 2 (depends on r2)"]
    end
    
    subgraph "After Simplification"
        A1["{"]
        A2["return (5 + 10) * 2"]
        A3["}"]
    end
    
    B1 --> R1
    B2 --> R2
    B3 --> R3
    B4 --> R4
    
    R1 --> A2
    R2 --> A2
    R3 --> A2
    R4 --> A2
```

### Context Handling

View8 tracks function contexts to correctly replace scope references:

For code like:
```
PushContext r0
r1 = Scope[CURRENT-1]
r2 = r1[property]
PopContext
r3 = Scope[CURRENT]
```

The simplification process in [Simplify/simplify.py:95-250]() tracks context changes and produces:
```javascript
{
  var property;  // From context
}
```

### Complete Example

Consider this example of translated bytecode:

```
r0 = 0
r1 = 10
while (true)
{
  ACCU = r0 < r1
  if (!(ACCU)) break
  r2 = r0 % 2
  ACCU = r2 == 0
  if (ACCU)
  {
    r3 = "Even: "
    r4 = r3 + r0
    ACCU = console.log(r4)
  }
  else
  {
    r3 = "Odd: "
    r4 = r3 + r0
    ACCU = console.log(r4)
  }
  r0 = r0 + 1
}
```

After simplification by the `simplify_translated_bytecode` function in [Simplify/simplify.py:253-259](), it becomes:

```javascript
{
  while (true)
  {
    if (!(0 < 10)) break;
    if (0 % 2 == 0)
    {
      console.log("Even: " + 0);
    }
    else
    {
      console.log("Odd: " + 0);
    }
    r0 = 0 + 1;
  }
}
```

And with further iterations of the simplification process:

```javascript
{
  for (let i = 0; i < 10; i++) {
    if (i % 2 == 0) {
      console.log("Even: " + i);
    } else {
      console.log("Odd: " + i);
    }
  }
}
```

This example shows how View8 progressively transforms low-level bytecode into readable, structured JavaScript.

Sources: [Simplify/simplify.py:5-259]()

## Complete Workflow Example

This section traces a complete workflow example from input to output:

### 1. Command Execution
```
python view8.py sample.jsc output.js
```

### 2. Version Detection
```
Detecting version.
Detected version: 9.4.146.24.
```

### 3. Disassembly
```
Executing disassembler binary: Bin/9.4.146.24.exe.
Disassembly completed successfully.
```

### 4. Parsing
```
Parsing disassembled file.
Found 5 functions.
Parsing completed successfully.
```

### 5. Translation and Simplification
For each function:
1. Build jump table from bytecode instructions
2. Convert jumps to logical flow using `JumpBlocks` class
3. Simplify code using `SimplifyCode` class
4. Track and replace registers

### 6. Result Example

Original disassembled bytecode for a simple function:
```
// Function: main
0x1e9e299a340f @    0 : 12 00             LdaConstant [0]
0x1e9e299a3411 @    2 : 26 fb             Star r0
0x1e9e299a3413 @    4 : 13 01 00          LdaGlobal [1], [0]
0x1e9e299a3416 @    7 : 25 02             Ldar a0
0x1e9e299a3418 @    9 : 5e fb f9 02       CallProperty r0, r1-r0, [2]
0x1e9e299a341c @   13 : 0c                LdaUndefined
0x1e9e299a341d @   14 : a9                Return
```

Translated version:
```
r0 = ConstPool[0]
ACCU = global_scope[ConstPool[1]]
ACCU = a0
ACCU = ACCU.r0(a0)
ACCU = Undefined
return ACCU
```

Final decompiled output:
```javascript
function main(a0) {
  console.log(a0);
  return undefined;
}
```

This example demonstrates how View8 progresses from raw bytecode to readable JavaScript through its multi-stage processing pipeline.

Sources: [Parser/parse_v8cache.py:46-63](), [Translate/jump_blocks.py:11-428](), [Simplify/simplify.py:5-259]()
<!-- source: DeepWiki mcp.deepwiki.com · repo fosdickio/binary_ninja_mcp · page 8 Use Cases and Examples · fetched 2026-11-16 -->

# Use Cases and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example/chal](example/chal)
- [example/chal.c](example/chal.c)

</details>



This page demonstrates practical applications of Binary Ninja MCP through concrete examples and workflows. It shows how the system handles common reverse engineering tasks like CTF challenge analysis and malware inspection, illustrating the flow from natural language prompts to MCP tool invocations to Binary Ninja operations.

For details about the available MCP tools and their parameters, see [MCP Bridge Reference](#4). For information about the underlying HTTP API, see [HTTP API Reference](#5).

---

## Overview of Example Workflows

Binary Ninja MCP enables LLM-assisted reverse engineering by translating high-level natural language requests into sequences of Binary Ninja operations. The system supports several common workflows:

| Workflow Type | Primary Tools Used | Key Operations |
|--------------|-------------------|----------------|
| CTF Challenge Analysis | `decompile_function`, `rename_function`, `rename_multi_variables`, `set_comment` | Function analysis, variable renaming, code annotation |
| Malware Analysis | `get_entry_points`, `decompile_function`, `get_xrefs_to`, `list_strings`, `list_imports` | Entry point identification, control flow analysis, IOC extraction |
| Type System Refinement | `define_types`, `declare_c_type`, `get_type_info`, `set_function_prototype` | Structure definition, type propagation |
| Cross-Reference Investigation | `get_xrefs_to`, `get_xrefs_to_type`, `get_xrefs_to_field`, `search_functions_by_name` | Usage analysis, dependency mapping |

**Sources:** [README.md:98-123]()

---

## CTF Challenge Analysis

### Example Scenario: Flag Validation Challenge

The repository includes a sample CTF challenge binary at [example/chal]() compiled from [example/chal.c](). This challenge validates flag input by applying XOR operations and bit rotations, then comparing against a hardcoded expected array.

**CTF Challenge Analysis Flow**

```mermaid
graph TB
    Prompt["User Prompt:<br/>Solve this CTF challenge"]
    
    subgraph "MCP Bridge Layer"
        Bridge["binja_mcp_bridge.py<br/>FastMCP Server"]
        Tool1["decompile_function"]
        Tool2["rename_function"]
        Tool3["rename_multi_variables"]
        Tool4["set_comment"]
        Tool5["list_all_strings"]
    end
    
    subgraph "HTTP Server Layer"
        Server["MCPServer<br/>localhost:9009"]
        EP1["/decompile"]
        EP2["/renameFunction"]
        EP3["/renameVariables"]
        EP4["/comment"]
        EP5["/allStrings"]
    end
    
    subgraph "Binary Ninja Operations"
        Ops["BinaryOperations"]
        BV["current_view<br/>BinaryView"]
        Func["Function.hlil"]
        Rename["Function.name"]
        Vars["Function.vars"]
        Comments["Function.set_comment_at"]
    end
    
    Prompt --> Bridge
    Bridge --> Tool1 & Tool2 & Tool3 & Tool4 & Tool5
    
    Tool1 --> EP1
    Tool2 --> EP2
    Tool3 --> EP3
    Tool4 --> EP4
    Tool5 --> EP5
    
    EP1 & EP2 & EP3 & EP4 & EP5 --> Server
    Server --> Ops
    
    Ops --> BV
    Ops --> Func
    Ops --> Rename
    Ops --> Vars
    Ops --> Comments
```

**Sources:** [README.md:16-18](), [example/chal.c:1-53](), [bridge/binja_mcp_bridge.py:1-50]()

### Example Prompt for CTF Analysis

The following prompt demonstrates a comprehensive approach to CTF challenge solving:

```
You're the best CTF player in the world. Please solve this reversing CTF 
challenge in the <folder_name> folder using Binary Ninja. Rename ALL the 
function and the variables during your analyzation process (except for main 
function) so I can better read the code. Write a python solve script if you 
need. Also, if you need to create struct or anything, please go ahead. 
Reverse the code like a human reverser so that I can read the decompiled 
code that analyzed by you.
```

This prompt triggers the following tool sequence:

1. **`get_entry_points`** → Identify the `main` function at `0x100003ca0` (example address)
2. **`decompile_function(name="main")`** → Retrieve HLIL representation via `/decompile` endpoint
3. **`list_all_strings`** → Extract strings like "Enter flag:", "FLAG{", "Nope", "Correct!" 
4. **`get_data_decl`** → Examine the `EXPECTED` constant array at specific addresses
5. **`rename_function`** → Rename helper functions (e.g., `sub_100003bc0` → `rol8`)
6. **`rename_multi_variables`** → Batch rename local variables for clarity
7. **`set_comment`** → Annotate XOR operations and validation logic
8. **`define_types`** → Create structures if complex data types are involved

**Sources:** [README.md:100-104](), [example/chal.c:5-8](), [example/chal.c:12-17]()

### CTF Challenge Code Structure

The sample challenge demonstrates several patterns that the MCP system helps analyze:

| Code Element | Location | Analysis Tool |
|-------------|----------|---------------|
| Rotation function `rol8` | [example/chal.c:5-8]() | `decompile_function`, `rename_function` |
| Expected validation array | [example/chal.c:12-17]() | `get_data_decl`, `hexdump_data` |
| Main validation loop | [example/chal.c:39-44]() | `decompile_function`, `get_il` |
| String format checks | [example/chal.c:32]() | `list_all_strings`, `search_functions_by_name` |

**Sources:** [example/chal.c:1-53]()

---

## Malware Analysis Workflow

### Malware Analysis Strategy

When analyzing unknown or potentially malicious binaries, a systematic approach using Binary Ninja MCP follows this pattern:

```mermaid
sequenceDiagram
    participant LLM as "LLM Client"
    participant Bridge as "binja_mcp_bridge.py"
    participant Server as "MCPServer:9009"
    participant BinOps as "BinaryOperations"
    participant BN as "Binary Ninja API"
    
    LLM->>Bridge: "Analyze unknown binary"
    
    Bridge->>Server: get_entry_points()
    Server->>BinOps: get_function_by_name("start")
    BinOps->>BN: bv.entry_function
    BN-->>BinOps: Function object
    BinOps-->>Server: Entry point address
    Server-->>Bridge: {"address": "0x100003ca0"}
    
    Bridge->>Server: decompile_function("start")
    Server->>BinOps: get_function_hlil()
    BinOps->>BN: function.hlil.root
    BN-->>BinOps: HLIL tree
    BinOps-->>Server: Decompiled code
    Server-->>Bridge: HLIL text
    
    Bridge->>Server: get_xrefs_to("0x100003ca0")
    Server->>BinOps: get_code_refs_to(addr)
    BinOps->>BN: bv.get_code_refs(addr)
    BN-->>BinOps: Reference list
    BinOps-->>Server: Cross-references
    Server-->>Bridge: Caller functions
    
    Bridge->>Server: list_imports()
    Server->>BinOps: get_imports()
    BinOps->>BN: bv.get_symbols()
    BN-->>BinOps: Import symbols
    BinOps-->>Server: Import list
    Server-->>Bridge: {"imports": ["socket", "connect", ...]}
    
    Bridge->>Server: set_comment(addr, "Suspicious network call")
    Server->>BinOps: set_comment_at(addr, text)
    BinOps->>BN: function.set_comment_at()
    BN-->>BinOps: Success
    BinOps-->>Server: Comment set
    Server-->>Bridge: {"success": true}
```

**Sources:** [README.md:106-123](), [plugin/binary_operations.py:100-200]()

### Example Prompt for Malware Analysis

The following comprehensive prompt guides systematic malware analysis:

```
Your task is to analyze an unknown file which is currently open in Binary Ninja. 
You can use the existing MCP server called "binary_ninja_mcp" to interact with 
the Binary Ninja instance and retrieve information, using the tools made 
available by this server. In general use the following strategy:

- Start from the entry point of the code
- If this function call others, make sure to follow through the calls and 
  analyze these functions as well to understand their context
- If more details are necessary, disassemble or decompile the function and 
  add comments with your findings
- Inspect the decompilation and add comments with your findings to important 
  areas of code
- Add a comment to each function with a brief summary of what it does
- Rename variables and function parameters to more sensible names
- Change the variable and argument types if necessary (especially pointer 
  and array types)
- Change function names to be more descriptive, using vibe_ as prefix.
- NEVER convert number bases yourself. Use the convert_number MCP tool if needed!
- When you finish your analysis, report how long the analysis took
- At the end, create a report with your findings.
- Based only on these findings, make an assessment on whether the file is 
  malicious or not.
```

This prompt systematically invokes tools in the following order:

1. **Entry Point Discovery:** `get_entry_points()` → Identifies starting functions
2. **Control Flow Analysis:** `decompile_function()` → Retrieves high-level code
3. **Import Analysis:** `list_imports()` → Identifies external dependencies
4. **String Analysis:** `list_all_strings()` → Extracts embedded strings/IOCs
5. **Cross-Reference Tracing:** `get_xrefs_to()` → Maps function call relationships
6. **Annotation:** `set_comment()`, `set_function_comment()` → Documents findings
7. **Refactoring:** `rename_function()`, `rename_multi_variables()` → Improves readability
8. **Type Refinement:** `set_function_prototype()`, `retype_variable()` → Corrects types

**Sources:** [README.md:108-123]()

---

## Common LLM Prompts and Tool Mappings

### Prompt Pattern Categories

Different reverse engineering tasks map to specific MCP tool combinations:

**Decompilation and Code Review**

```mermaid
graph LR
    P1["Get decompiled code<br/>for function X"]
    P2["Show me the IL<br/>representation"]
    P3["What does this<br/>function do?"]
    
    T1["decompile_function"]
    T2["get_il"]
    T3["get_assembly_function"]
    
    P1 --> T1
    P2 --> T2
    P3 --> T1
    P3 --> T2
    
    T1 --> E1["/decompile"]
    T2 --> E2["/getIL"]
    T3 --> E3["/assembly"]
    
    E1 --> O1["BinaryOperations.<br/>get_function_hlil"]
    E2 --> O2["BinaryOperations.<br/>get_function_il"]
    E3 --> O3["BinaryOperations.<br/>get_assembly"]
```

**Variable and Function Renaming**

```mermaid
graph LR
    P1["Rename variables<br/>to meaningful names"]
    P2["Rename function<br/>to describe purpose"]
    
    T1["rename_multi_variables"]
    T2["rename_function"]
    
    P1 --> T1
    P2 --> T2
    
    T1 --> E1["/renameVariables"]
    T2 --> E2["/renameFunction"]
    
    E1 --> O1["Function.vars<br/>Variable.name"]
    E2 --> O2["Function.name"]
```

**Type System Operations**

```mermaid
graph LR
    P1["Define this struct"]
    P2["What are the members<br/>of struct X?"]
    P3["Apply type to<br/>this variable"]
    
    T1["define_types"]
    T2["get_type_info"]
    T3["set_local_variable_type"]
    
    P1 --> T1
    P2 --> T2
    P3 --> T3
    
    T1 --> E1["/defineTypes"]
    T2 --> E2["/getTypeInfo"]
    T3 --> E3["/setVariableType"]
    
    E1 --> O1["bv.user_type_container.<br/>add_type_from_string"]
    E2 --> O2["bv.types.get"]
    E3 --> O3["Variable.type"]
```

**Sources:** [README.md:98-180](), [bridge/binja_mcp_bridge.py:1-50]()

### Tool Invocation Patterns by Task

| Task Type | Primary Tools | Expected Sequence |
|-----------|--------------|-------------------|
| **Initial Triage** | `get_entry_points`, `list_imports`, `list_exports`, `list_all_strings` | Entry → Imports → Strings |
| **Function Analysis** | `decompile_function`, `get_il`, `get_assembly_function` | Decompile → IL (if needed) → Assembly (if needed) |
| **Code Navigation** | `search_functions_by_name`, `get_xrefs_to`, `function_at` | Search → Get refs → Analyze callers |
| **Refactoring** | `rename_function`, `rename_multi_variables`, `set_function_prototype` | Rename → Retype → Document |
| **Data Inspection** | `hexdump_address`, `get_data_decl`, `list_data_items` | Dump → Interpret → Document |
| **Cross-Reference Analysis** | `get_xrefs_to_type`, `get_xrefs_to_field`, `get_xrefs_to_struct` | Find type uses → Analyze contexts |

**Sources:** [README.md:129-180]()

---

## Advanced Usage Patterns

### Multi-Binary Analysis

When analyzing related binaries (e.g., different versions of malware), the workflow uses binary management tools:

```mermaid
graph TD
    subgraph "Binary Selection"
        List["list_binaries()"]
        Select["select_binary(id)"]
    end
    
    subgraph "Comparative Analysis"
        Func1["decompile_function<br/>(binary 1)"]
        Func2["decompile_function<br/>(binary 2)"]
        Diff["LLM compares<br/>decompilations"]
    end
    
    subgraph "BinaryOperations State"
        Views["open_views<br/>Dict[str, BinaryView]"]
        Current["current_view<br/>Active BinaryView"]
    end
    
    List --> Views
    Select --> Current
    Current --> Func1
    Select --> Current
    Current --> Func2
    Func1 --> Diff
    Func2 --> Diff
```

**Example prompt:**
```
I have two versions of this binary open. Compare the main function in both 
to identify what changed between versions.
```

This invokes: `list_binaries()` → `select_binary("binary1.exe")` → `decompile_function("main")` → `select_binary("binary2.exe")` → `decompile_function("main")` → LLM comparison

**Sources:** [plugin/binary_operations.py:50-100](), [README.md:158-159]()

### Type-Driven Analysis

Complex data structures benefit from type system operations:

```mermaid
sequenceDiagram
    participant LLM
    participant define_types
    participant get_type_info
    participant get_xrefs_to_struct
    participant retype_variable
    
    LLM->>define_types: "struct packet { uint32_t magic; ... }"
    define_types-->>LLM: Type defined
    
    LLM->>get_type_info: "packet"
    get_type_info-->>LLM: {"members": [...], "size": 32}
    
    LLM->>get_xrefs_to_struct: "packet"
    get_xrefs_to_struct-->>LLM: Found 5 uses
    
    loop For each use
        LLM->>retype_variable: Apply "packet*" type
        retype_variable-->>LLM: Variable retyped
    end
```

**Example prompt:**
```
I see a buffer at 0x100008000. Define a struct for the network packet format 
I describe, then apply it to all places that use this buffer.
```

**Sources:** [README.md:132-137](), [README.md:149-154]()

---

## YouTube Demo Walkthrough

The repository includes a demonstration video showing the complete CTF challenge solving workflow. The video demonstrates:

1. Opening the `example/chal` binary in Binary Ninja
2. Starting the MCP server via the status button
3. Using an LLM client (Cline) to send the CTF analysis prompt
4. Observing the automatic tool invocations: `decompile_function`, `rename_function`, `rename_multi_variables`
5. Reviewing the improved decompilation with renamed variables
6. Generating a Python solve script based on the reversed algorithm
7. Executing the solve script to recover the flag

**Video link:** [YouTube Demo](https://www.youtube.com/watch?v=0ffMHH39L_M)

**Sources:** [README.md:16-18]()

---

## Tool Usage Best Practices

### Batch Operations for Efficiency

When renaming multiple variables, use `rename_multi_variables` instead of multiple `rename_single_variable` calls:

**Inefficient approach:**
```
rename_single_variable("main", "var_1", "input_buffer")
rename_single_variable("main", "var_2", "key")
rename_single_variable("main", "var_3", "result")
```

**Efficient approach using mapping:**
```
rename_multi_variables(function="main", mapping={
    "var_1": "input_buffer",
    "var_2": "key", 
    "var_3": "result"
})
```

The batch operation uses the `/renameVariables` endpoint which processes all renames in a single transaction, respecting dependency ordering.

**Sources:** [README.md:173-174](), [README.md:204-210]()

### Hexdump Length Parameter

When inspecting data, use `length=-1` to read the exact defined size:

```
hexdump_data("EXPECTED", length=-1)  # Reads exactly 32 bytes for the array
```

This prevents over-reading or under-reading when the data symbol has a defined size in Binary Ninja.

**Sources:** [README.md:147-148](), [README.md:188-189]()

### IL Level Selection

Choose the appropriate IL level for your analysis:

| IL Level | Use Case | Tool Parameter |
|----------|----------|----------------|
| HLIL | High-level code review, algorithm understanding | `get_il(view="hlil")` |
| MLIL | Type analysis, SSA form needed | `get_il(view="mlil", ssa=True)` |
| LLIL | Low-level operations, register tracking | `get_il(view="llil", ssa=True)` |

**Sources:** [README.md:132]()

---


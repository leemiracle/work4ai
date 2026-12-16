<!-- source: DeepWiki mcp.deepwiki.com · repo google/binexport · page 5 Tools · fetched 2026-11-16 -->

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binexport2.proto](binexport2.proto)
- [comment.h](comment.h)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/binexport2dump.cc](tools/binexport2dump.cc)
- [tools/bxp_dummy.cc](tools/bxp_dummy.cc)
- [tools/bxp_main.cc](tools/bxp_main.cc)
- [tools/command_util.cc](tools/command_util.cc)
- [tools/command_util.h](tools/command_util.h)
- [util/process.cc](util/process.cc)
- [util/process.h](util/process.h)

</details>



This page documents the command-line tools included with BinExport. These utilities allow users to work with BinExport files from the command line, primarily for examining and analyzing the exported disassembly data.

BinExport provides a small set of specialized command-line tools, with `binexport2dump` being the primary utility for examining BinExport files. For information about the BinExport format itself, see [BinExport Format](#3.3).

## Tool Architecture

BinExport implements a command-line framework similar to Git, with a main `bxp` launcher that can invoke subcommands. This modular architecture makes it easy to add new tools over time.

```mermaid
flowchart TD
    subgraph "Command Structure"
        user(["User"])
        bxp["bxp launcher\n(main entry point)"]
        subcommands["Subcommands\n(e.g., 'bxp-dump')"]
        output["Command Output"]
    end

    user -- "invokes" --> bxp
    bxp -- "finds and executes" --> subcommands
    subcommands -- "produces" --> output
```

Sources: [tools/bxp_main.cc](), [tools/command_util.cc]()

### Command Utilities

The BinExport command tools are built on a shared utility library that handles common tasks such as argument parsing, error reporting, and version information.

```mermaid
classDiagram
    class CommandUtility {
        +InstallFlagsUsageConfig()
        +ParseSubCommandLine()
        +InvokeMainAndReportErrors()
        +ProgramLaunchCommand()
    }

    class BxpMain {
        +FindSubCommand()
        +ValidateCommand()
    }

    class Tool {
        +ProcessFiles()
        +DisplayResults()
    }

    CommandUtility <-- BxpMain : uses
    CommandUtility <-- Tool : uses
```

Sources: [tools/command_util.h:15-55](), [tools/command_util.cc:15-87]()

## binexport2dump

The main tool in BinExport is `binexport2dump`, which loads and displays the contents of BinExport files in a human-readable format. This is particularly useful for debugging, verification, and understanding the structure of exported disassembly.

### Purpose and Usage

`binexport2dump` reads a BinExport protocol buffer file and displays:
- Meta information about the binary (name, architecture, timestamp)
- Functions and their entry points
- Basic blocks
- Disassembled instructions with their operands

Basic usage:
```
binexport2dump PATH/TO/FILE.BinExport
```

Or using the bxp launcher (if configured):
```
bxp dump PATH/TO/FILE.BinExport
```

Sources: [tools/binexport2dump.cc:15-16]()

### Internal Operation

When `binexport2dump` processes a BinExport file, it performs several steps to transform the compact protocol buffer representation into human-readable disassembly:

```mermaid
flowchart TD
    input[".BinExport File"] --> load["Load Protocol Buffer"]
    load --> meta["Display Meta Information\n(executable name, architecture, etc.)"]
    load --> functions["Process Call Graph\n(functions, names, types)"]
    load --> flowgraph["Process Flow Graphs\n(basic blocks, instructions)"]
    
    functions --> render["Render Disassembly"]
    flowgraph --> render
    
    subgraph "Expression Rendering"
        expr["RenderExpression()\nRecursively renders operand expressions"]
    end
    
    render --> expr
    expr --> output["Human-readable Disassembly"]
```

The key operation is the `DumpBinExport2` function which walks the loaded protocol buffer and reconstructs the disassembly, including:

1. Displaying meta information
2. Reconstructing function names and entry points
3. Processing basic blocks
4. Rendering instructions with their operands

Sources: [tools/binexport2dump.cc:148-284]()

### Expression Rendering

One of the most complex aspects of `binexport2dump` is the rendering of instruction operands. The BinExport format stores operands as expression trees to handle complex addressing modes. The `RenderExpression` function recursively traverses these trees to produce readable assembly syntax.

```mermaid
flowchart TD
    operand["Instruction Operand"] --> root["Root Expression"]
    
    root --> |"Type?"| op["OPERATOR"]
    root --> |"Type?"| reg["REGISTER"]
    root --> |"Type?"| imm["IMMEDIATE_INT"]
    root --> |"Type?"| deref["DEREFERENCE"]
    root --> |"Type?"| size["SIZE_PREFIX"]
    
    op --> |"Has children"| children["Process Children"]
    children --> layout["Apply Operator Syntax"]
    
    deref --> |"Render as"| brackets["[...]"]
    
    imm --> |"Render as"| number["Decimal/Hex Number"]
    
    reg --> |"Render as"| regname["Register Name"]
    
    size --> |"Render as"| prefix["Size Prefix + Child"]
```

Sources: [tools/binexport2dump.cc:42-146]()

## The BXP Command Launcher

The `bxp` command is the main entry point for BinExport command-line tools. It follows a pattern similar to Git where subcommands are implemented as separate executables with a common prefix.

### Subcommand Discovery

The `bxp` launcher searches for executables with the prefix `bxp-` in the same directory as the launcher itself. When a user invokes `bxp subcommand`, the launcher looks for an executable named `bxp-subcommand` and runs it with the provided arguments.

```mermaid
flowchart TD
    user["User Input"] --> bxp["bxp Main"]
    bxp --> find["Find Subcommand"]
    find --> validate["Validate Command"]
    validate --> |"Found"| execute["Execute Subcommand"]
    validate --> |"Not Found"| error["Error: Not a binexport command"]
    execute --> subcommand["bxp-{command} Process"]
```

Sources: [tools/bxp_main.cc:66-83]()

### Launcher Implementation

The launcher uses a simple process:

1. Parse command line to find the subcommand name
2. Validate that the subcommand exists
3. Set up environment to inform the subcommand about how it was invoked
4. Spawn the subcommand process and wait for completion

This design allows for a clean separation between the launcher and the individual tools.

Sources: [tools/bxp_main.cc:84-112]()

## Tool Command-line Processing

All BinExport tools use a consistent approach to command-line processing:

1. Initialize logging
2. Install flags usage configuration
3. Parse command-line arguments
4. Validate required arguments
5. Process the input file(s)
6. Return a status to indicate success or failure

The `InvokeMainAndReportErrors` function handles standard error reporting across all tools.

Sources: [tools/binexport2dump.cc:286-311](), [tools/command_util.cc:77-85]()

## BinExport Protocol Buffer Interaction

All tools in BinExport interact with the BinExport protocol buffer format defined in `binexport2.proto`. This format stores disassembled instructions, basic blocks, flow graphs, and other binary analysis data in a compact, cross-platform representation.

The following table summarizes the key protocol buffer message types that tools interact with:

| Message Type | Description | Key Fields |
|--------------|-------------|------------|
| `BinExport2` | Top-level container | meta_information, expression, operand, instruction, basic_block, flow_graph, call_graph |
| `BinExport2::Meta` | Binary metadata | executable_name, architecture_name, timestamp |
| `BinExport2::CallGraph` | Function call graph | vertex, edge |
| `BinExport2::Expression` | Instruction operand expressions | type, symbol, immediate, parent_index |
| `BinExport2::Instruction` | Disassembled instruction | address, mnemonic_index, operand_index, raw_bytes |
| `BinExport2::FlowGraph` | Control flow graphs | basic_block_index, edge |

Sources: [binexport2.proto:60-413]()

## Future Extensions

The BinExport tools architecture is designed to be extensible. New tools can be added as subcommands by:

1. Creating a new executable with the `bxp-` prefix
2. Implementing command-line processing using the command utility library
3. Using the BinExport protocol buffer libraries to interact with BinExport files

The modular design allows for the addition of specialized tools for specific analysis tasks without modifying the core codebase.

Sources: [tools/CMakeLists.txt:15-66]()

---


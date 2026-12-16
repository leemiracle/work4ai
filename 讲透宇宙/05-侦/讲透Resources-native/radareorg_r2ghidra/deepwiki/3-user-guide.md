<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ghidra · page 3 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core_ghidra.cpp](src/core_ghidra.cpp)
- [test/db/extras/anal_ghidra](test/db/extras/anal_ghidra)
- [test/db/extras/ghidra](test/db/extras/ghidra)
- [test/db/extras/r2ghidra](test/db/extras/r2ghidra)

</details>



This guide provides practical information for using r2ghidra's decompilation and analysis features. It covers the command-line interface, output formats, configuration options, and common workflows for reverse engineering tasks.

For installation procedures, see [Installation and Setup](#2). For architectural details about how r2ghidra integrates with radare2 and Ghidra, see [Architecture and Design](#4).

## Overview

r2ghidra provides the `pdg` family of commands for decompiling binary code into C-like pseudocode. These commands integrate with radare2's analysis framework to leverage function information, symbols, types, and comments from your analysis session.

The typical workflow involves:
1. Loading a binary in radare2
2. Running initial analysis (`aaa`)
3. Navigating to a function
4. Using `pdg` commands to view decompiled output
5. Optionally configuring output formatting or type information

## Command Structure

All r2ghidra commands follow the `pdg` prefix pattern, where additional characters modify the behavior:

```mermaid
graph LR
    User["User Input"] --> CMD["pdg Command"]
    CMD --> Dispatcher["r2ghidra_core_cmd"]
    Dispatcher --> Routes["Command Router"]
    
    Routes --> pdg["pdg<br/>Basic Decompile"]
    Routes --> pdga["pdga<br/>Assembly View"]
    Routes --> pdgj["pdgj<br/>JSON Output"]
    Routes --> pdgx["pdgx<br/>XML Output"]
    Routes --> pdgo["pdgo<br/>Offset View"]
    Routes --> pdgsd["pdgsd<br/>P-code Disasm"]
    Routes --> pdgs["pdgs/pdgL<br/>List Languages"]
    Routes --> pdgss["pdgss<br/>Show Auto Lang"]
    Routes --> pdgp["pdgp<br/>Enable Plugin"]
    Routes --> pdgstar["pdg*<br/>As Comments"]
    Routes --> pdgd["pdgd<br/>Debug XML"]
    
    pdg --> Decompile["Decompile()"]
    pdga --> Decompile
    pdgj --> Decompile
    pdgx --> Decompile
    pdgo --> Decompile
    pdgstar --> Decompile
    pdgd --> Decompile
    
    pdgsd --> Disassemble["Disassemble()"]
    pdgs --> ListSleighLangs["ListSleighLangs()"]
    pdgss --> PrintAutoSleighLang["PrintAutoSleighLang()"]
    pdgp --> EnablePlugin["EnablePlugin()"]
```

Sources: [src/core_ghidra.cpp:583-627](), [src/core_ghidra.cpp:107-130]()

## Basic Decompilation Commands

### Standard Output Modes

| Command | Purpose | Example Use Case |
|---------|---------|------------------|
| `pdg` | Plain decompiled code | Reading function logic |
| `pdgo` | Code with offset annotations | Correlating decompiled code to assembly addresses |
| `pdga` | Side-by-side assembly and code | Understanding how C maps to assembly |
| `pdg*` | Code as r2 comment commands | Annotating disassembly with decompiled statements |

**Example: Basic decompilation**

```
[0x08048540]> s main
[0x08048540]> af
[0x08048540]> pdg

uint main(void)

{
    uchar auStack_7c [120];
    
    sym.imp.printf("IOLI Crackme Level 0x05\n");
    sym.imp.printf("Password: ");
    sym.imp.scanf(0x80486b2,auStack_7c);
    sym.check(auStack_7c);
    return 0;
}
```

Sources: [test/db/extras/r2ghidra:1-25](), [src/core_ghidra.cpp:162-261]()

### Output with Offsets

The `pdgo` command displays address offsets alongside decompiled code, useful for correlating pseudocode with assembly instructions:

```
[0x08048540]> pdgo

                  |
    0x08048540    |uint main(void)
                  |
                  |{
                  |    uchar auStack_7c [120];
                  |    
    0x08048566    |    sym.imp.printf("IOLI Crackme Level 0x05\n");
    0x08048572    |    sym.imp.printf("Password: ");
    0x08048585    |    sym.imp.scanf(0x80486b2,auStack_7c);
    0x08048590    |    sym.check(auStack_7c);
    0x0804859b    |    return 0;
                  |}
```

Sources: [test/db/extras/r2ghidra:27-67](), [src/core_ghidra.cpp:310-327]()

### Side-by-Side Assembly View

The `pdga` command displays assembly instructions alongside decompiled code in two columns:

```
[0x08048540]> pdga

                                                |
    0x08048540 push ebp                         |uint main(void)
                                                |
                                                |{
                                                |    uchar auStack_7c [120];
                                                |    
    0x08048566 call sym.imp.printf              |    sym.imp.printf("IOLI Crackme Level 0x05\n");
    0x08048572 call sym.imp.printf              |    sym.imp.printf("Password: ");
    0x08048585 call sym.imp.scanf               |    sym.imp.scanf(0x80486b2,auStack_7c);
    0x08048590 call sym.check                   |    sym.check(auStack_7c);
    0x0804859b ret                              |    return 0;
                                                |}
```

Sources: [test/db/extras/r2ghidra:27-67](), [src/core_ghidra.cpp:297-309]()

## Structured Data Output

### JSON Format

The `pdgj` command outputs decompiled code with detailed annotations in JSON format, suitable for programmatic processing:

```json
{
  "code": "\nulong main(uint param_1,ulong param_2)\n\n{ ... }",
  "annotations": [
    {
      "start": 7,
      "end": 11,
      "type": "function_name",
      "name": "main",
      "offset": 4198782
    },
    {
      "start": 17,
      "end": 24,
      "type": "function_parameter",
      "name": "param_1"
    }
  ]
}
```

Annotation types include:
- `function_name` - Function identifiers with addresses
- `function_parameter` - Function parameters
- `local_variable` - Local variables
- `global_variable` - Global variable references
- `constant_variable` - Constant values
- `offset` - Instruction addresses
- `syntax_highlight` - Syntax highlighting hints (datatype, keyword, etc.)

Sources: [test/db/extras/r2ghidra:295-720](), [src/core_ghidra.cpp:354-364]()

### XML Format

The `pdgx` command outputs raw XML containing both the function structure and formatted code:

```xml
<result>
  <function name="main" size="92">
    <localdb main="stack" lock="false">
      <symbollist>
        <mapsym>
          <symbol name="auStack_7c" typeref="..."/>
        </mapsym>
      </symbollist>
    </localdb>
    <ast>
      <!-- P-code operations -->
    </ast>
  </function>
  <code>
    <!-- Formatted XML with syntax markup -->
  </code>
</result>
```

Sources: [test/db/extras/r2ghidra:1728-2232](), [src/core_ghidra.cpp:225-234](), [src/core_ghidra.cpp:365-375]()

### Debug XML Output

The `pdgd` command outputs detailed internal state for debugging decompilation issues:

```
[0x08048540]> pdgd
```

This includes the complete Ghidra architecture state, database contents, and context information.

Sources: [src/core_ghidra.cpp:252-260](), [src/core_ghidra.cpp:586-587]()

## Sleigh Language Management

### Listing Available Languages

The `pdgs` or `pdgL` command lists all available Sleigh processor specifications:

```
[0x00000000]> pdgs
6502:LE:16:default
ARM:BE:32:v7
ARM:LE:32:v8
MIPS:BE:32:default
MIPS:LE:64:default
PowerPC:BE:32:default
x86:LE:16:Real Mode
x86:LE:32:default
x86:LE:64:default
...
```

The format is `PROCESSOR:ENDIAN:BITS:VARIANT`.

Sources: [src/core_ghidra.cpp:539-559](), [test/db/extras/ghidra:2266-2394]()

### Auto-Detected Language

The `pdgss` command shows which Sleigh language was automatically selected based on radare2's architecture settings:

```
[0x00000000]> pdgss
x86:LE:32:default:gcc
```

Sources: [src/core_ghidra.cpp:561-573](), [test/db/extras/r2ghidra:1-25]()

### Manually Setting Language

Use the `r2ghidra.lang` configuration variable to override automatic detection:

```
[0x00000000]> e r2ghidra.lang=ARM:LE:32:v8
```

Sources: [src/core_ghidra.cpp:63]()

## P-code Disassembly

The `pdgsd N` command disassembles N instructions and displays the corresponding P-code operations:

```
[0x08048540]> pdgsd 3
0x08048540: PUSH EBP
    (unique,0x20b00,4) = COPY EBP
    ESP = INT_SUB ESP, 0x4
0x08048541: MOV EBP,ESP
    EBP = COPY ESP
0x08048543: SUB ESP,0x88
    CF = INT_LESS ESP, 0x88
    OF = INT_SBORROW ESP, 0x88
    ESP = INT_SUB ESP, 0x88
    ...
```

P-code is Ghidra's intermediate representation showing low-level operations on registers and memory. This is useful for understanding instruction semantics.

Sources: [src/core_ghidra.cpp:496-525](), [test/db/extras/ghidra:2396-2500]()

## Configuration Variables

```mermaid
graph TB
    subgraph "Display Options"
        cmt_cpp["r2ghidra.cmt.cpp<br/>C++ vs C comment style"]
        cmt_indent["r2ghidra.cmt.indent<br/>Comment indentation"]
        indent["r2ghidra.indent<br/>Code indent size"]
        linelen["r2ghidra.linelen<br/>Max line length"]
        casts["r2ghidra.casts<br/>Show/hide type casts"]
    end
    
    subgraph "Analysis Behavior"
        vars["r2ghidra.vars<br/>Use r2 variable analysis"]
        rawptr["r2ghidra.rawptr<br/>Raw addresses vs symbols"]
        maximplref["r2ghidra.maximplref<br/>Implicit reference threshold"]
        roprop["r2ghidra.roprop<br/>Read-only constant propagation"]
    end
    
    subgraph "Advanced Options"
        sleighhome["r2ghidra.sleighhome<br/>Sleigh spec directory"]
        lang["r2ghidra.lang<br/>Override language"]
        verbose["r2ghidra.verbose<br/>Show warnings"]
        fixups["r2ghidra.fixups<br/>Apply P-code fixups"]
        timeout["r2ghidra.timeout<br/>Decompilation timeout"]
    end
    
    Config["Configuration System"] --> Display
    Config --> Analysis
    Config --> Advanced
    
    Display --> cmt_cpp
    Display --> cmt_indent
    Display --> indent
    Display --> linelen
    Display --> casts
    
    Analysis --> vars
    Analysis --> rawptr
    Analysis --> maximplref
    Analysis --> roprop
    
    Advanced --> sleighhome
    Advanced --> lang
    Advanced --> verbose
    Advanced --> fixups
    Advanced --> timeout
```

### Display Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `r2ghidra.cmt.cpp` | `true` | Use C++ style comments (`//`) instead of C style (`/* */`) |
| `r2ghidra.cmt.indent` | `4` | Number of spaces to indent comments |
| `r2ghidra.indent` | `4` | Number of spaces per indentation level |
| `r2ghidra.linelen` | `120` | Maximum characters per line before wrapping |
| `r2ghidra.casts` | `false` | Show explicit type casts in output |

Sources: [src/core_ghidra.cpp:65-76](), [src/core_ghidra.cpp:142-160]()

### Analysis Behavior

| Variable | Default | Description |
|----------|---------|-------------|
| `r2ghidra.vars` | `false` | Honor local variable/argument analysis from radare2 (experimental) |
| `r2ghidra.rawptr` | `true` | Show unknown global variables as raw addresses (e.g., `*0x804c034`) instead of symbol names |
| `r2ghidra.maximplref` | `2` | Maximum references to an expression before creating an explicit variable |
| `r2ghidra.roprop` | `0` | Read-only constant propagation level (0-4, higher = more aggressive) |

**Example: Raw pointer behavior**

```
[0x08049140]> e r2ghidra.rawptr=true
[0x08049140]> pdg
uint sym.get_global_array_entry(void)
{
    return *0x804c034;  // Raw address
}

[0x08049140]> e r2ghidra.rawptr=false
[0x08049140]> pdg
uint sym.get_global_array_entry(void)
{
    return uRam0804c034;  // Symbolic name
}
```

Sources: [src/core_ghidra.cpp:64](), [src/core_ghidra.cpp:74](), [test/db/extras/r2ghidra:233-261]()

### Advanced Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `r2ghidra.sleighhome` | (auto) | Path to Sleigh processor specification directory |
| `r2ghidra.lang` | (auto) | Override automatic Sleigh language detection (e.g., `x86:LE:32:default`) |
| `r2ghidra.verbose` | `false` | Display verbose warning messages during decompilation |
| `r2ghidra.fixups` | `false` | Apply P-code fixups for shared return jump patterns |
| `r2ghidra.timeout` | `0` | Decompilation timeout in milliseconds (UNIX only, 0=disabled) |

Sources: [src/core_ghidra.cpp:62-79]()

## Integration with radare2 Analysis

### Using radare2 Comments

r2ghidra automatically incorporates radare2 comments into decompiled output:

```
[0x08048540]> CCu base64:bWFpbiBzdGFydHMgaGVyZQ== @ 0x08048540
[0x08048540]> CCu base64:cHJpbnRmIGNhbGwgaGVyZQ== @ 0x08048566
[0x08048540]> pdg

uint main(void)
{
    uchar auStack_7c [120];
    
    //main starts here
    //printf call here
    sym.imp.printf("IOLI Crackme Level 0x05\n");
    ...
}
```

Sources: [test/db/extras/ghidra:2502-2533](), [src/core_ghidra.cpp:208-212]()

### Type Information

Use radare2's type commands to improve decompilation output:

```
[0x00000000]> to types.h           # Load type definitions
[0x00000000]> afvt arg1 MyStruct * # Set argument type
[0x00000000]> pdg                  # Decompile with type info
```

Sources: [test/db/extras/r2ghidra:1304-1380](), [test/db/extras/r2ghidra:1382-1470]()

## Common Workflows

### Basic Reverse Engineering Session

```mermaid
sequenceDiagram
    participant User
    participant r2["radare2"]
    participant r2g["r2ghidra"]
    participant Output
    
    User->>r2: Open binary
    User->>r2: aaa (analyze all)
    r2->>r2: Detect functions, symbols
    
    User->>r2: s main (seek to function)
    User->>r2: af (analyze function)
    
    User->>r2g: pdg (decompile)
    r2g->>r2: Query function info
    r2g->>r2: Query symbols
    r2g->>r2: Query types
    r2->>r2g: Function data
    r2g->>r2g: Run Ghidra decompiler
    r2g->>Output: Display C code
    
    User->>r2: Define types/comments
    User->>r2g: pdg (re-decompile)
    r2g->>Output: Display improved code
```

### Comparing Decompilation with Assembly

```bash
# Load binary and analyze
$ r2 binary
[0x00000000]> aaa

# Navigate to function
[0x00000000]> s sym.interesting_function
[0x08048540]> af

# View side-by-side
[0x08048540]> pdga

# View with offsets for correlation
[0x08048540]> pdgo

# Export as JSON for external tools
[0x08048540]> pdgj > output.json
```

### Architecture-Specific Analysis

```bash
# Check detected architecture
[0x00000000]> pdgss
ARM:LE:32:v7

# List available ARM variants
[0x00000000]> pdgs | grep ARM
ARM:BE:32:Cortex
ARM:BE:32:v7
ARM:LE:32:v8
...

# Override if needed
[0x00000000]> e r2ghidra.lang=ARM:LE:32:v8
[0x00000000]> pdg
```

Sources: [test/db/extras/r2ghidra:69-100](), [test/db/extras/r2ghidra:102-161]()

### Exporting Decompiled Code as Comments

The `pdg*` command generates radare2 comment commands that can be used to annotate the disassembly:

```
[0x08048540]> pdg*
CCu base64:c3ltLmltcC5zY2FuZigweDgwNDg2YjIsYXVTdGFja183Yyk= @ 0x8048585
CCu base64:bWFpbg== @ 0x8048540
CCu base64:cmV0dXJuIDA= @ 0x804859b
CCu base64:c3ltLmltcC5wcmludGYoIlBhc3N3b3JkOiAiKQ== @ 0x8048572
...
```

These commands can be executed to permanently add decompiled statements as comments at their corresponding assembly addresses.

Sources: [test/db/extras/r2ghidra:1728-1764](), [src/core_ghidra.cpp:343-353]()

### Enabling Sleigh-based Analysis Plugin

The `pdgp` command switches radare2 to use r2ghidra's Sleigh-based instruction analysis:

```
[0x00000000]> pdgp
[0x00000000]> e asm.arch
r2ghidra
[0x00000000]> e anal.arch  
r2ghidra
```

This enables r2ghidra to provide instruction analysis, ESIL generation, and register profiles based on Sleigh specifications.

Sources: [src/core_ghidra.cpp:575-581](), [test/db/extras/anal_ghidra:1-170]()

## Troubleshooting

### Verbose Mode

Enable verbose mode to see warning messages:

```
[0x00000000]> e r2ghidra.verbose=true
[0x00000000]> pdg
```

Warnings are displayed as comments in the decompiled output when issues are encountered.

Sources: [src/core_ghidra.cpp:75](), [src/core_ghidra.cpp:208-212]()

### Debug XML Output

If decompilation produces unexpected results, use `pdgd` to examine the internal state:

```
[0x00000000]> pdgd > debug.xml
```

This outputs detailed information about the decompiler's view of the function, including symbol tables, P-code operations, and data flow analysis.

Sources: [src/core_ghidra.cpp:252-260]()

### Timeout Protection

For functions that take too long to decompile (UNIX systems only):

```
[0x00000000]> e r2ghidra.timeout=5000  # 5 second timeout
[0x00000000]> pdg
```

The decompilation will run in a separate process and be killed if it exceeds the timeout.

Sources: [src/core_ghidra.cpp:79](), [src/core_ghidra.cpp:630-684]()

---


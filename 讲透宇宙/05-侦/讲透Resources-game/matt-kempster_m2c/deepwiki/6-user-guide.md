<!-- source: DeepWiki mcp.deepwiki.com · repo matt-kempster/m2c · page 6 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [m2c/if_statements.py](m2c/if_statements.py)
- [m2c/main.py](m2c/main.py)
- [m2c/options.py](m2c/options.py)
- [run_tests.py](run_tests.py)
- [website.py](website.py)

</details>



This guide provides practical information for using m2c to decompile assembly code. It covers the basic workflows, input/output formats, and common usage patterns. For detailed information on specific topics, see the child pages: [Command-Line Interface](#6.1), [Web Interface](#6.2), [Configuration Options](#6.3), [Project Integration](#6.4), and [Union Field Overrides](#6.5).

For information about m2c's internal architecture and how the decompilation process works, see [Core Architecture](#3). For information about adding tests or contributing code, see [Developer Guide](#7).

## Basic Workflow

m2c translates assembly code into C code through a command-line interface or web interface. The basic workflow involves providing assembly files and optional context files, then receiving decompiled C code as output.

### High-Level Decompilation Flow

```mermaid
graph LR
    subgraph "Input Files"
        ASM["Assembly Files<br/>.s files<br/>(Required)"]
        CTX["Context Files<br/>.c/.h files<br/>(Optional)"]
    end
    
    subgraph "m2c Invocation"
        CLI["m2c.py<br/>Command Line"]
        WEB["website.py<br/>Web Interface"]
    end
    
    subgraph "Configuration"
        TARGET["--target<br/>mips-ido-c, arm-gcc-c, etc."]
        FUNC["--function<br/>Specific function name"]
        FLAGS["Other Options<br/>--context, --globals, etc."]
    end
    
    subgraph "Output"
        CCODE["C Source Code<br/>stdout"]
        SVG["Flow Graph SVG<br/>--visualize"]
        GLOBALS["Global Declarations<br/>--globals=all"]
    end
    
    ASM --> CLI
    ASM --> WEB
    CTX --> CLI
    CTX --> WEB
    
    TARGET --> CLI
    FUNC --> CLI
    FLAGS --> CLI
    
    CLI --> CCODE
    CLI --> SVG
    CLI --> GLOBALS
    
    WEB --> CCODE
```

**Sources:** [README.md:1-93](), [m2c/main.py:74-253]()

### Input File Relationships

```mermaid
graph TD
    subgraph "Assembly Files"
        TEXT[".text section<br/>Function code"]
        DATA[".data section<br/>Initialized globals"]
        RODATA[".rodata section<br/>Read-only data"]
        BSS[".bss section<br/>Uninitialized globals"]
    end
    
    subgraph "Context Files"
        TYPES["Type Definitions<br/>struct, union, typedef"]
        PROTOS["Function Prototypes<br/>Return types & arguments"]
        GLOBALS_CTX["Global Variables<br/>Type & name info"]
        STACK["Stack Structures<br/>_m2c_stack_FUNCNAME"]
    end
    
    subgraph "m2c Processing"
        PARSER["parse_file()<br/>asm_file.py"]
        TYPEMAP["build_typemap()<br/>c_types.py"]
    end
    
    TEXT --> PARSER
    DATA --> PARSER
    RODATA --> PARSER
    BSS --> PARSER
    
    TYPES --> TYPEMAP
    PROTOS --> TYPEMAP
    GLOBALS_CTX --> TYPEMAP
    STACK --> TYPEMAP
    
    PARSER --> OUTPUT["Decompiled C Code"]
    TYPEMAP --> OUTPUT
```

**Sources:** [README.md:16-93](), [m2c/main.py:88-106]()

## Input Requirements

### Assembly Format

m2c expects assembly in GNU `as` format, typically produced by disassemblers like `spimdisasm`. Assembly files must contain function labels marked with directives like `glabel`, `.global`, or architecture-specific markers.

| Directive | Usage | Example |
|-----------|-------|---------|
| `glabel` | MIPS function label | `glabel my_function` |
| `.global` | Generic global symbol | `.global my_function` |
| `thumb_func` / `ARM_FUNC` | ARM function markers | `thumb_func my_function` |

Multiple assembly files can be provided in a single invocation. By default, m2c decompiles all functions found in the `.text` sections of the input files.

**Sources:** [README.md:11-12](), [website.py:20-27]()

### Context Files

Context files are preprocessed C source or header files that provide type information to m2c. They are specified with the `--context` flag and can dramatically improve decompilation quality by providing:

- Struct and union definitions
- Function prototypes with argument types
- Global variable types
- Stack variable layouts (via `struct _m2c_stack_<function_name>`)

Context files are parsed and cached. The cache file for `foo/bar.c` is stored at `foo/bar.m2c` and automatically regenerates when the source changes.

```mermaid
graph LR
    CTX["context.c"]
    CACHE["context.c.m2c"]
    PYCPARSER["pycparser"]
    TYPEMAP["TypeMap"]
    
    CTX -->|"First run"| PYCPARSER
    PYCPARSER --> TYPEMAP
    PYCPARSER --> CACHE
    
    CTX -->|"Subsequent runs"| CACHE
    CACHE -->|"If unchanged"| TYPEMAP
    
    CTX -->|"If modified"| PYCPARSER
```

**Sources:** [README.md:24-25](), [m2c/main.py:102]()

## Output Modes

m2c provides several output modes controlled by command-line flags:

### Normal Decompilation

The default mode outputs decompiled C code to stdout. Use `-f` / `--function` to limit output to specific functions by name or index.

```bash
python3 m2c.py assembly.s --context types.c -f my_function
```

### Visualization

The `--visualize` flag generates SVG flow graphs instead of C code. Two visualization types are available:

| Flag | Output |
|------|--------|
| `--visualize=c` | Flow graph with C-like pseudo-code |
| `--visualize=asm` | Flow graph with assembly instructions |

**Sources:** [README.md:248-259](), [m2c/main.py:206-211]()

### Global Declarations

The `--globals` option controls which global variable declarations and initializers are emitted:

| Value | Behavior |
|-------|----------|
| `used` (default) | Emit declarations for symbols referenced by decompiled functions |
| `all` | Emit declarations for all symbols in `.data`, `.rodata`, `.bss` |
| `none` | Do not emit any global declarations |

When `.data` or `.rodata` sections are provided, m2c generates initializers for variables with known types. This is particularly useful for converting data files without decompiling functions.

**Sources:** [README.md:56-70](), [m2c/main.py:324-333]()

## Common Workflows

### Single Function Decompilation

The most basic workflow decompiles a single function from an assembly file:

```bash
# Decompile the 'test' function
python3 m2c.py input.s -f test

# Decompile with context for better type information
python3 m2c.py input.s --context types.c -f test
```

**Sources:** [README.md:16-22]()

### Multiple Functions with Cross-Function Inference

Decompiling multiple functions together enables limited cross-function type inference:

```bash
# Decompile all functions in the file
python3 m2c.py input.s --context types.c

# Decompile specific functions with inference between them
python3 m2c.py input.s -f func_a -f func_b
```

**Sources:** [README.md:49-54]()

### Data Section Conversion

Convert data/rodata sections to C initializers without decompiling functions:

```bash
# Extract just the data initializers
python3 m2c.py data.s --globals=all

# With context to provide types
python3 m2c.py data.s rodata.s --context types.c --globals=all
```

**Sources:** [README.md:56-70]()

### Multi-Pass Type Refinement

The `--passes` flag controls how many decompilation passes are performed. Each pass may improve type resolution:

```bash
# Run 3 passes for better type inference
python3 m2c.py input.s --context types.c --passes 3
```

Multiple passes are particularly useful when decompiling many interdependent functions.

**Sources:** [m2c/main.py:512-520](), [m2c/main.py:167-190]()

## Target Architecture and Compiler

The `--target` flag specifies the platform, compiler, and language as a triple in the format `platform-compiler-language`:

```mermaid
graph TD
    TARGET["--target FLAG"]
    
    PLATFORM["Platform"]
    COMPILER["Compiler"]
    LANG["Language"]
    
    TARGET --> PLATFORM
    TARGET --> COMPILER
    TARGET --> LANG
    
    PLATFORM --> MIPS["mips, mipsel, mipsee"]
    PLATFORM --> PPC["ppc"]
    PLATFORM --> ARM["arm"]
    
    COMPILER --> IDO["ido"]
    COMPILER --> GCC["gcc"]
    COMPILER --> MWCC["mwcc"]
    
    LANG --> C["c"]
    LANG --> CPP["c++"]
    
    EXAMPLES["Examples:<br/>mips-ido-c<br/>arm-gcc-c<br/>ppc-mwcc-c++"]
```

**Common target strings:**

| Target String | Description |
|--------------|-------------|
| `mips-ido-c` | MIPS with IDO compiler (default) |
| `mips-gcc-c` | MIPS with GCC |
| `mipsel-gcc-c` | MIPS little-endian with GCC |
| `arm-gcc-c` | ARM with GCC (e.g., agbcc) |
| `ppc-mwcc-c++` | PowerPC with CodeWarrior (C++) |

The target affects compiler-specific heuristics, ABI conventions, and language features like C++ name demangling.

**Sources:** [README.md:26-47](), [m2c/options.py:88-131](), [m2c/main.py:500-510]()

## Stack Variable Customization

By default, m2c infers stack variable types and names them based on their stack offset (e.g., `sp10`, `sp14`). You can override this by providing a custom stack struct in the context.

### Workflow

1. Run m2c with `--stack-structs` to generate the inferred stack layout
2. Edit the generated `struct _m2c_stack_<function_name>` to add custom types and names
3. Add the modified struct to your context file
4. Re-run m2c with the context file

```mermaid
graph LR
    INITIAL["Run m2c<br/>--stack-structs"]
    TEMPLATE["struct _m2c_stack_test {<br/>  char pad0[0x20];<br/>  s32 sp20;<br/>  s32 sp24;<br/>};"]
    CUSTOM["struct _m2c_stack_test {<br/>  char pad0[0x20];<br/>  Vec3 position;<br/>  s32 health;<br/>};"]
    FINAL["Run m2c<br/>--context custom.c"]
    
    INITIAL --> TEMPLATE
    TEMPLATE -->|"Manual Edit"| CUSTOM
    CUSTOM --> FINAL
```

The stack struct size must exactly match the detected frame size, or m2c will return an error.

**Sources:** [README.md:86-213]()

## Struct Field Inference

m2c can infer unknown struct fields from the decompiled code. This feature is enabled by default and controlled by `--no-unk-inference`.

### Unknown Field Markers

In context structs, the following fields are treated as "unknown" and can be inferred:

- `char` arrays with names starting with `unk_`: `char unk_10[4];`
- Fields with types starting with `UNK_` or `M2C_UNK`: `UNK_TYPE4 foo;`

When m2c decompiles code that accesses these fields, it will attempt to infer the actual field type and emit an updated struct definition in the output.

**Limitations:** Field inference only works on structs without bitfields or unnamed union fields.

**Sources:** [README.md:72-84]()

## Debugging and Troubleshooting

Several flags help diagnose poor decompilation results:

| Flag | Purpose |
|------|---------|
| `--debug` | Print debug info inline with code |
| `--visualize` | Generate SVG flow graph |
| `--gotos-only` | Disable loop/if detection, use only gotos |
| `--no-andor` | Disable `&&`/`||` detection |
| `--no-switches` | Disable irregular switch detection |
| `--print-assembly` | Include original assembly in output |

For complex control flow issues, use `--visualize` to see the flow graph structure. For difficult-to-read output, try `--gotos-only` for a simpler 1-to-1 translation.

**Sources:** [README.md:236-247](), [m2c/main.py:344-389]()

## Formatting Options

m2c provides extensive formatting options to match project coding styles. These are detailed in [Configuration Options](#6.3). Common options include:

- `--allman` / `--knr`: Brace style
- `--pointer-style`: Pointer asterisk placement (left vs right)
- `--comment-style`: Comment format (multiline, oneline, none)
- `--zfill-constants`: Zero-pad hex constants

**Sources:** [README.md:214-233](), [m2c/main.py:391-497]()

## Integration Patterns

### Standalone Decompilation

Use m2c directly on individual assembly files during reverse engineering:

```bash
python3 m2c.py function.s --context project_types.c -f target_function
```

### Project Integration

For decompilation projects, m2c can process entire directory structures. See [Project Integration](#6.4) for details on integrating with projects like Zelda OoT/MM or Paper Mario.

### Python Package Usage

When installed as a Python package, m2c provides a standalone `m2c` command:

```bash
# Install from git
pip install git+https://github.com/matt-kempster/m2c.git

# Use the command
m2c [options] input.s
```

**Sources:** [README.md:397-422]()

## Web Interface

m2c provides a CGI-based web interface accessible at https://simonsoftware.se/other/m2c.html. The web interface offers:

- Text areas for assembly and context input
- Dropdown menus for target selection and function filtering
- Checkboxes for common options
- Visual flow graph generation
- Dark mode support

The web interface uses the same core decompilation engine as the CLI but with a simplified option set. See [Web Interface](#6.2) for details.

**Sources:** [README.md:14](), [website.py:1-413]()

## Cache Management

Context file parsing is cached to improve performance on subsequent runs. Cache behavior:

- Cache files use the `.m2c` extension (e.g., `context.c.m2c`)
- Caches automatically regenerate when source files change
- Use `--no-cache` to disable caching (e.g., in untrusted environments)
- Cache files can be safely added to `.gitignore`

**Sources:** [README.md:24-25](), [m2c/main.py:280-287]()

## Return Type Handling

m2c infers function return types from the decompiled code. Use `--void` to force a function to return `void`, or provide a function prototype in the context file for accurate return type specification.

**Sources:** [m2c/main.py:528-532](), [m2c/if_statements.py:1441-1444]()

---


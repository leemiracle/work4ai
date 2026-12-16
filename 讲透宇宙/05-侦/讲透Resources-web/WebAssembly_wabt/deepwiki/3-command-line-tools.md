<!-- source: DeepWiki mcp.deepwiki.com · repo WebAssembly/wabt · page 3 Command-Line Tools · fetched 2026-11-16 -->

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/c-writer.cc](src/c-writer.cc)
- [src/decompiler.cc](src/decompiler.cc)
- [src/emscripten-helpers.cc](src/emscripten-helpers.cc)
- [src/ir-util.cc](src/ir-util.cc)
- [src/prebuilt/wasm2c_source_declarations.cc](src/prebuilt/wasm2c_source_declarations.cc)
- [src/template/wasm2c.declarations.c](src/template/wasm2c.declarations.c)
- [src/tools/wasm-decompile.cc](src/tools/wasm-decompile.cc)
- [src/tools/wasm-interp.cc](src/tools/wasm-interp.cc)
- [src/tools/wasm-validate.cc](src/tools/wasm-validate.cc)
- [src/tools/wasm2c.cc](src/tools/wasm2c.cc)
- [src/tools/wasm2wat.cc](src/tools/wasm2wat.cc)
- [src/tools/wast2json.cc](src/tools/wast2json.cc)
- [src/tools/wat-desugar.cc](src/tools/wat-desugar.cc)
- [src/tools/wat2wasm.cc](src/tools/wat2wasm.cc)
- [test/decompile/basic.txt](test/decompile/basic.txt)
- [test/decompile/code-metadata.txt](test/decompile/code-metadata.txt)
- [test/decompile/loadstore.txt](test/decompile/loadstore.txt)
- [test/decompile/names.txt](test/decompile/names.txt)
- [test/decompile/precedence.txt](test/decompile/precedence.txt)
- [test/decompile/stack-flush.txt](test/decompile/stack-flush.txt)
- [test/regress/regress-1922.txt](test/regress/regress-1922.txt)
- [test/regress/regress-1924.txt](test/regress/regress-1924.txt)
- [test/run-spec-wasm2c.py](test/run-spec-wasm2c.py)
- [test/spec-wasm2c-prefix.c](test/spec-wasm2c-prefix.c)
- [test/wasm2c/add.txt](test/wasm2c/add.txt)
- [test/wasm2c/check-imports.txt](test/wasm2c/check-imports.txt)
- [test/wasm2c/export-names.txt](test/wasm2c/export-names.txt)
- [test/wasm2c/hello.txt](test/wasm2c/hello.txt)
- [test/wasm2c/minimal.txt](test/wasm2c/minimal.txt)
- [test/wasm2c/tail-calls.txt](test/wasm2c/tail-calls.txt)
- [wasm2c/README.md](wasm2c/README.md)
- [wasm2c/examples/fac/fac.c](wasm2c/examples/fac/fac.c)
- [wasm2c/examples/fac/fac.h](wasm2c/examples/fac/fac.h)
- [wasm2c/examples/fac/main.c](wasm2c/examples/fac/main.c)
- [wasm2c/examples/rot13/main.c](wasm2c/examples/rot13/main.c)
- [wasm2c/wasm-rt-impl.c](wasm2c/wasm-rt-impl.c)
- [wasm2c/wasm-rt-impl.h](wasm2c/wasm-rt-impl.h)
- [wasm2c/wasm-rt.h](wasm2c/wasm-rt.h)

</details>



This page provides an overview of the command-line tools available in the WebAssembly Binary Toolkit (WABT). These tools enable developers to convert between WebAssembly's text and binary formats, analyze WebAssembly files, execute WebAssembly code directly, and transform WebAssembly into other formats like C source code.

For information about the core architecture that these tools are built on, see [Core System Architecture](#2).

## Tool Categories

WABT provides several categories of command-line tools to work with WebAssembly files.

```mermaid
graph TD
    subgraph "Format Conversion"
        wat2wasm["wat2wasm (Text → Binary)"]
        wasm2wat["wasm2wat (Binary → Text)"]
        wast2json["wast2json (Test Format → JSON)"]
    end
    
    subgraph "Analysis Tools"
        wasm_objdump["wasm-objdump (Disassembler)"]
        wasm_validate["wasm-validate (Validator)"]
        wasm_stats["wasm-stats (Statistics)"]
    end
    
    subgraph "Execution"
        wasm_interp["wasm-interp (Interpreter)"]
        spectest_interp["spectest-interp (Test Runner)"]
    end
    
    subgraph "Transformation"
        wasm2c["wasm2c (Binary → C)"]
        wat_desugar["wat-desugar (Format Text)"]
        wasm_decompile["wasm-decompile (Binary → C-like)"]
        wasm_strip["wasm-strip (Remove Sections)"]
    end
    
    WABT[("WABT Core Library")] --> "Format Conversion"
    WABT --> "Analysis Tools"
    WABT --> "Execution"
    WABT --> "Transformation"
```

Sources: [test/run-spec-wasm2c.py:429-452]()

## Format Conversion Tools

These tools convert between WebAssembly's various formats.

```mermaid
graph LR
    wat[".wat (Text Format)"] -- wat2wasm --> wasm[".wasm (Binary Format)"]
    wasm -- wasm2wat --> wat
    wast[".wast (Test Format)"] -- wast2json --> json["JSON + .wasm modules"]
```

### wat2wasm

Converts WebAssembly text format to the binary format.

**Key Options:**
- `-o, --output`: Output filename
- `-v, --verbose`: Enable verbose output
- `--debug-names`: Generate debug names
- `--generate-names`: Generate names for function locals/labels
- `--fold-exprs`: Fold constant expressions

**Example:**
```bash
# Convert text file test.wat to binary file test.wasm
wat2wasm test.wat -o test.wasm

# Generate debug names and output verbose information
wat2wasm test.wat -o test.wasm --debug-names -v
```

Sources: [src/tools/wat2wasm.cc]()

### wasm2wat

Converts WebAssembly binary format to the text format.

**Key Options:**
- `-o, --output`: Output filename
- `-v, --verbose`: Enable verbose output
- `--fold-exprs`: Fold constant expressions
- `--inline-exports`: Inline exports
- `--inline-imports`: Inline imports

**Example:**
```bash
# Convert binary file test.wasm to text file test.wat
wasm2wat test.wasm -o test.wat

# Use verbose output and fold expressions
wasm2wat test.wasm -o test.wat -v --fold-exprs
```

### wast2json

Converts the WebAssembly test format (.wast) to JSON and creates separate binary modules.

**Key Options:**
- `-o, --output`: Output JSON filename
- `-v, --verbose`: Enable verbose output

**Example:**
```bash
# Convert test format file test.wast to JSON and extract modules
wast2json test.wast -o test.json
```

Sources: [src/tools/wast2json.cc]()

## Execution Tools

### wasm-interp

A standalone interpreter for WebAssembly modules that can execute functions directly from the command line.

**Key Options:**
- `-v, --verbose`: Increase verbosity
- `-V, --value-stack-size`: Set value stack size
- `-C, --call-stack-size`: Set call stack size 
- `-t, --trace`: Trace execution
- `-r, --run-export`: Run an exported function
- `-a, --argument`: Add argument to exported function (format: "type:value")
- `--wasi`: Enable WASI support
- `--run-all-exports`: Run all exported functions

**Example:**
```bash
# Parse and type-check a binary file
wasm-interp test.wasm

# Run an exported function with arguments
wasm-interp test.wasm -r "add" -a "i32:5" -a "i32:3"

# Run with execution tracing
wasm-interp test.wasm --run-all-exports --trace
```

Sources: [src/tools/wasm-interp.cc:76-96]()

```mermaid
flowchart TD
    A[".wasm Binary"] --> B["Parse Module"]
    B --> C["Validate Module"]
    C --> D["Instantiate Module"]
    D --> E{"Run Function?"}
    E -- "Yes (--run-export)" --> F["Run Specific Export"]
    E -- "Yes (--run-all-exports)" --> G["Run All Exports"]
    E -- "No" --> H["Type-check Only"]
    F --> I["Display Results"]
    G --> I
    
    subgraph "wasm-interp workflow"
    A --> I
    end
```

Sources: [src/tools/wasm-interp.cc:213-279]()

### spectest-interp

A specialized interpreter for running the official WebAssembly specification tests.

## Analysis Tools

### wasm-objdump

Disassembles and inspects WebAssembly binaries, similar to traditional objdump tools.

**Key Options:**
- `-h, --headers`: Show section headers
- `-x, --details`: Show section details
- `-d, --disassemble`: Disassemble code section
- `-s, --full-contents`: Show raw section contents

**Example:**
```bash
# Show all information about a module
wasm-objdump -x test.wasm

# Disassemble the code section
wasm-objdump -d test.wasm
```

### wasm-validate

Validates that a WebAssembly binary conforms to the WebAssembly specification.

**Example:**
```bash
# Validate a WebAssembly binary
wasm-validate test.wasm
```

### wasm-stats

Generates statistics and metrics about a WebAssembly binary.

## Transformation Tools

### wasm2c

Converts a WebAssembly binary into C source and header files that can be compiled with a standard C compiler.

**Key Options:**
- `-o, --output`: Output C filename (header is derived from this)
- `--enable-exceptions`: Enable exception handling
- `--enable-simd`: Enable SIMD support
- `--enable-threads`: Enable threads support
- `--no-debug-names`: Don't include debug names

**Example:**
```bash
# Convert test.wasm to test.c and test.h
wasm2c test.wasm -o test.c
```

**Integration Process:**

```mermaid
flowchart TD
    A[".wasm Binary"] -- "wasm2c" --> B["Generated C Code (.c, .h)"]
    B -- "C Compiler" --> C["Object Files (.o)"]
    D["Runtime Library wasm-rt-impl.c"] -- "C Compiler" --> E["Runtime Object"]
    F["Main Application"] -- "C Compiler" --> G["Application Object"]
    C --> H["Linker"]
    E --> H
    G --> H
    H --> I["Executable"]
    
    subgraph "wasm2c Compilation Process"
    A --> I
    end
```

After generating the C files, they need to be integrated into a C application:

1. Include the generated header (`test.h`)
2. Initialize the WebAssembly runtime with `wasm_rt_init()`
3. Create a module instance and call `wasm2c_<module>_instantiate()`
4. Call exported functions with the prefix `w2c_<module>_<function>` 
5. Clean up with `wasm2c_<module>_free()` and `wasm_rt_free()`

Sources: [wasm2c/README.md:16-106](), [wasm2c/wasm-rt.h:538-545](), [test/wasm2c/hello.txt](), [wasm2c/examples/fac/main.c]()

### wasm-decompile

Converts WebAssembly binary format into a higher-level C-like representation that's more readable than raw WebAssembly text.

**Key Options:**
- `-o, --output`: Output filename
- `--generate-names`: Generate names for locals

**Example:**
```bash
# Decompile a WebAssembly binary to C-like code
wasm-decompile test.wasm -o test.dcmp
```

Sources: [src/decompiler.cc]()

### wat-desugar

Parses a WebAssembly text file and outputs a canonicalized version.

**Example:**
```bash
# Desugar WebAssembly text format
wat-desugar test.wat -o test.desugared.wat
```

### wasm-strip

Removes custom sections from a WebAssembly binary to reduce its size.

**Example:**
```bash
# Strip debug sections from a WebAssembly binary
wasm-strip test.wasm -o test.stripped.wasm
```

## Common Patterns

Most WABT tools follow these common patterns:

1. **Input/Output**: 
   - Input file is specified as a positional argument
   - Output is specified with `-o` or `--output`

2. **Verbosity Control**:
   - `-v` or `--verbose` increases output verbosity
   
3. **Feature Flags**:
   - Most tools support enabling or disabling specific WebAssembly features with flags like `--enable-feature` or `--disable-feature`

4. **Error Reporting**:
   - All tools provide clear error messages with line/column information when applicable

Sources: [src/tools/wasm2c.cc:40-46](), [src/tools/wasm-interp.cc:56-75](), [test/run-spec-wasm2c.py:508-560]()

## Tool Compatibility

The table below shows the WebAssembly features supported by each tool:

| Tool | Exceptions | SIMD | Threads | Reference Types | Tail Calls | Memory64 |
|------|------------|------|---------|----------------|------------|----------|
| wat2wasm | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| wasm2wat | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| wasm-interp | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| wasm2c | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| wasm-decompile | ✓ | ✓ | ○ | ✓ | ○ | ○ |

✓ - Fully supported  
○ - Partially supported

Sources: [test/wasm2c/tail-calls.txt:1-4](), [test/run-spec-wasm2c.py:548-556]()

---


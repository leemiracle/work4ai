<!-- source: DeepWiki mcp.deepwiki.com · repo wwwg/wasmdec · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [src/wasmdec.cc](src/wasmdec.cc)
- [test/disasm/switch.c](test/disasm/switch.c)

</details>



This document guides you through installing wasmdec and performing your first WebAssembly to C decompilation. It covers the essential steps to get the tool running and demonstrates basic usage patterns with command-line examples.

For detailed information about wasmdec's internal architecture, see [Architecture](#3). For comprehensive CLI reference, see [Command Line Interface](#5.1). For web browser usage, see [JavaScript/WebAssembly Interface](#5.2).

## Installation

### Quick Installation with Release Packages

The fastest way to get started is using pre-built release packages:

1. Download the appropriate tarball for your operating system from the releases page
2. Extract the package and run the installation script as root:
   ```bash
   sudo ./install.sh
   ```

The installation script uses platform-specific paths defined in the [Makefile:58-63]():
- Linux: installs to `/usr/bin/wasmdec`
- macOS: installs to `/usr/local/bin/wasmdec`

### Manual Installation from Source

For development or custom builds, you can compile wasmdec manually:

```bash
git clone https://github.com/wwwg/wasmdec.git --recursive
cd wasmdec
sudo make all
```

The recursive clone is essential as wasmdec depends on the binaryen submodule for WebAssembly parsing capabilities.

**Installation Workflow**
```mermaid
flowchart TD
    START["Start Installation"]
    CHOICE{"Installation Method?"}
    
    RELEASE["Download Release Package"]
    EXTRACT["Extract Tarball"]
    INSTALL_SCRIPT["Run sudo ./install.sh"]
    
    CLONE["git clone --recursive"]
    BUILD_DEPS["make binaryen"]
    INSTALL_DEPS["make installBinaryen"]
    BUILD_MAIN["make default"]
    INSTALL_MAIN["make install"]
    
    VERIFY["Verify: wasmdec --version"]
    DONE["Ready to Use"]
    
    START --> CHOICE
    CHOICE -->|"Release Package"| RELEASE
    CHOICE -->|"From Source"| CLONE
    
    RELEASE --> EXTRACT
    EXTRACT --> INSTALL_SCRIPT
    INSTALL_SCRIPT --> VERIFY
    
    CLONE --> BUILD_DEPS
    BUILD_DEPS --> INSTALL_DEPS
    INSTALL_DEPS --> BUILD_MAIN
    BUILD_MAIN --> INSTALL_MAIN
    INSTALL_MAIN --> VERIFY
    
    VERIFY --> DONE
```

Sources: [Makefile:66-70](), [README.md:48-62]()

## Basic Usage

Once installed, wasmdec follows a simple command pattern:

```bash
wasmdec -o output.c input.wasm
```

The core workflow involves three key components from the codebase:

1. **File Reading**: The `readFile()` function [src/wasmdec.cc:22-34]() loads input files into memory
2. **Format Detection**: `getDisasmMode()` [src/wasmdec.cc:54-66]() determines the input format based on file extension
3. **Decompilation**: Either `Decompiler` for single files or `MultiDecompiler` for multiple files [src/wasmdec.cc:113-139]()

**Basic Usage Flow**
```mermaid
flowchart LR
    INPUT["Input File<br/>.wasm/.wast/.js"]
    CMD["wasmdec Command"]
    DETECT["getDisasmMode()"]
    CONFIG["DisasmConfig"]
    DECOMP["Decompiler/MultiDecompiler"]
    OUTPUT["Output C File"]
    
    INPUT --> CMD
    CMD --> DETECT
    DETECT --> CONFIG
    CONFIG --> DECOMP
    DECOMP --> OUTPUT
    
    DETECT -.-> WASM["DisasmMode::Wasm"]
    DETECT -.-> WAST["DisasmMode::Wast"] 
    DETECT -.-> ASMJS["DisasmMode::AsmJs"]
```

Sources: [src/wasmdec.cc:140-226](), [src/wasmdec.cc:54-66]()

## Command Line Options

The CLI uses the `cxxopts` library for argument parsing [src/wasmdec.cc:10]() and supports these primary options:

| Option | Long Form | Description | Default |
|--------|-----------|-------------|---------|
| `-o` | `--output` | Specify output C file | `out.c` |
| `-d` | `--debug` | Enable debug output | disabled |
| `-e` | `--extra` | Include extra function information | disabled |
| `-m` | `--memdump` | Dump memory instead of decompiling | disabled |
| `-v` | `--version` | Print version information | - |
| `-h` | `--help` | Display usage help | - |

### Option Processing

The main function [src/wasmdec.cc:140-226]() processes these options through several helper functions:

- `enableDebugging()` [src/wasmdec.cc:71-73]() sets the global `debugging` flag
- `enableExtra()` [src/wasmdec.cc:74-76]() enables extra output mode
- `enableMemdump()` [src/wasmdec.cc:77-79]() switches to memory dumping mode

**Command Line Processing Flow**
```mermaid
flowchart TD
    ARGS["Command Line Arguments"]
    PARSE["cxxopts::Options.parse()"]
    VERSION{"--version?"}
    HELP{"--help?"}
    
    FLAGS["Process Flags<br/>enableDebugging()<br/>enableExtra()<br/>enableMemdump()"]
    
    INPUTS["Parse Input Files<br/>positional arguments"]
    SINGLE{"Single File?"}
    
    MULTI_DECOMP["multiDecompile()"]
    SINGLE_DECOMP["decompile(Decompiler*)"]
    MEMDUMP_FLOW["performMemdump()"]
    
    MEMDUMP{"--memdump?"}
    
    ARGS --> PARSE
    PARSE --> VERSION
    VERSION -->|"Yes"| HELP
    VERSION -->|"No"| HELP
    HELP -->|"Yes"| FLAGS
    HELP -->|"No"| FLAGS
    
    FLAGS --> INPUTS
    INPUTS --> MEMDUMP
    MEMDUMP -->|"Yes"| MEMDUMP_FLOW
    MEMDUMP -->|"No"| SINGLE
    
    SINGLE -->|"Yes"| SINGLE_DECOMP
    SINGLE -->|"No"| MULTI_DECOMP
```

Sources: [src/wasmdec.cc:141-155](), [src/wasmdec.cc:169-179](), [src/wasmdec.cc:180-200]()

## Supported File Formats

The `getDisasmMode()` function [src/wasmdec.cc:54-66]() automatically detects input format based on file extensions:

- **`.wasm`**: Binary WebAssembly format (`DisasmMode::Wasm`)
- **`.wast`**: WebAssembly text format (`DisasmMode::Wast`) 
- **`.js`**: Asm.js format (`DisasmMode::AsmJs`)

Each format is processed through the same decompilation pipeline but with different parsing front-ends provided by the binaryen library.

## Simple Example

Here's a complete example showing the transformation from WebAssembly to C:

**Input WebAssembly** (example.wast):
```wasm
(module
    (func $addTwo (param i32 i32) (result i32)
        (return
            (i32.add (get_local 0) (get_local 1))
        )
    )
    (export "addTwo" $addTwo)
)
```

**Command**:
```bash
wasmdec -o example.c example.wast
```

**Generated C Output**:
```c
int fn_addTwo(int arg0, int arg1) {
    return arg0 + arg1;
}
```

The decompiler generates a complete C file with necessary includes and type definitions, as shown in the test output [test/disasm/switch.c:1-26]().

Sources: [README.md:8-24](), [test/disasm/switch.c:1-26]()

## Multi-File Processing

For projects with multiple WebAssembly modules, wasmdec supports batch processing:

```bash
wasmdec -o combined.c module1.wasm module2.wasm module3.wasm
```

When multiple input files are detected [src/wasmdec.cc:190-195](), the system uses `MultiDecompiler` [src/wasmdec.cc:126-139]() which:

1. Processes each module independently
2. Prefixes function names by module to avoid conflicts
3. Combines output into a single C file

## Next Steps

Now that you have wasmdec installed and understand basic usage:

- Explore advanced CLI options in [Command Line Interface](#5.1)
- Learn about the web interface in [JavaScript/WebAssembly Interface](#5.2)
- Understand the internal architecture in [Architecture](#3)
- See practical examples in [Examples and Test Cases](#8)
- Review the decompilation engine details in [Core Decompilation Engine](#4)

Sources: [src/wasmdec.cc](), [Makefile](), [README.md]()

---


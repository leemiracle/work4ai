<!-- source: DeepWiki mcp.deepwiki.com · repo matt-kempster/m2c · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [README.md](README.md)
- [m2c/if_statements.py](m2c/if_statements.py)
- [m2c/main.py](m2c/main.py)
- [m2c/options.py](m2c/options.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [website.py](website.py)

</details>



This page provides installation instructions and basic usage examples to get you started with m2c. For an overview of m2c's purpose and architecture, see [Overview](#1). For detailed command-line options and advanced features, see [User Guide](#6).

## Purpose and Scope

This document covers:
- Installing m2c and its dependencies
- Running m2c from the command line or web interface
- Understanding target triples (architecture-compiler-language combinations)
- Basic workflow for decompiling assembly files
- Using context files to improve output quality

## Installation

### Dependencies

m2c requires Python 3.8 or later. The core dependencies are minimal:

| Package | Purpose | Required |
|---------|---------|----------|
| `python` | Python interpreter | Yes (≥3.8) |
| `graphviz` | Control flow visualization | Optional |
| `pycparser` | Parsing C context files | Bundled as `m2c_pycparser` |

**Sources:** [pyproject.toml:18-20](), [README.md:288-295]()

### Installation Methods

#### Method 1: Direct Usage (Recommended for Quick Start)

Clone the repository and run directly:

```bash
git clone https://github.com/matt-kempster/m2c.git
cd m2c
python3 m2c.py --help
```

**Sources:** [README.md:1-23]()

#### Method 2: Install as Python Package

Using Poetry:

```bash
pip install poetry
poetry install
poetry run m2c --help
```

Or add to your project's `pyproject.toml`:

```toml
[tool.poetry.dependencies]
m2c = {git="https://github.com/matt-kempster/m2c.git"}
```

This provides the `m2c` command entrypoint directly.

**Sources:** [README.md:397-422](), [pyproject.toml:15-16]()

#### Method 3: Development Setup

For contributors, install with development dependencies:

```bash
pip install pre-commit black mypy coverage
poetry install --with=dev
pre-commit install
```

This enables code formatting, type checking, and testing.

**Sources:** [README.md:287-295](), [.github/workflows/python-app.yml:1-34]()

### Optional: Graphviz for Visualization

To generate control flow graph visualizations, install graphviz:

```bash
# Install Python package
pip install graphviz

# Install system graphviz (platform-specific)
# Ubuntu/Debian:
sudo apt install graphviz

# macOS:
brew install graphviz

# Windows: Download from https://graphviz.org/download/
```

**Sources:** [README.md:301]()

## Basic Usage

### Command Syntax

```mermaid
graph LR
    Input["Assembly Files<br/>(*.s, *.asm)"]
    Context["Context Files<br/>(*.c, *.h)"]
    M2C["m2c.py / m2c command"]
    Output["C Code<br/>(stdout)"]
    
    Input --> M2C
    Context -.optional.-> M2C
    M2C --> Output
    
    Target["--target FLAG<br/>(architecture-compiler-language)"]
    Function["--function FLAG<br/>(specific function)"]
    Globals["--globals FLAG<br/>(global declarations)"]
    
    Target -.-> M2C
    Function -.-> M2C
    Globals -.-> M2C
```

**Basic command syntax:**

```bash
python3 m2c.py [options] [-t <target>] [--context <context>] [-f <function>] <asmfile>...
```

Or if installed as a package:

```bash
m2c [options] [-t <target>] [--context <context>] [-f <function>] <asmfile>...
```

**Sources:** [README.md:16-22](), [m2c/main.py:257-259]()

### Simple Example

Given an assembly file `function.s`:

```bash
# Decompile with default settings (MIPS IDO)
python3 m2c.py function.s

# Decompile with specific target
python3 m2c.py --target mips-gcc-c function.s

# Decompile specific function only
python3 m2c.py -f my_function function.s

# Decompile with context file for type information
python3 m2c.py --context types.c function.s

# Multiple files with context
python3 m2c.py --context ctx.c text.s data.s
```

**Sources:** [README.md:16-22]()

## Target Specification

### Target Triple Format

m2c uses a "target triple" to specify the platform, compiler, and language:

```
<platform>-<compiler>-<language>
```

```mermaid
graph TD
    Triple["Target Triple<br/>e.g., mips-ido-c"]
    
    Platform["Platform<br/>(mips, mipsel, mipsee, ppc, arm)"]
    Compiler["Compiler<br/>(ido, gcc, mwcc)"]
    Language["Language<br/>(c, c++)"]
    
    Triple --> Platform
    Triple --> Compiler
    Triple --> Language
    
    Platform --> Arch["Architecture<br/>(MIPS, PPC, ARM)"]
    Platform --> Endian["Endianness<br/>(Big/Little)"]
```

**Sources:** [README.md:26-48](), [m2c/options.py:36-132]()

### Supported Targets

| Platform | Description | Default Compiler | Endianness |
|----------|-------------|------------------|------------|
| `mips` | MIPS O32 ABI | `ido` | Big |
| `mipsel` | MIPS O32 ABI | `ido` | Little |
| `mipsee` | MIPS EABI64 | `gcc` | Little |
| `ppc` | PowerPC | `mwcc` | Big |
| `arm` | ARM | `gcc` | Little |

| Compiler | Description | Default Language |
|----------|-------------|------------------|
| `ido` | SGI Integrated Development Option | `c` |
| `gcc` | GNU C Compiler | `c` |
| `mwcc` | MetroWerks CodeWarrior | `c++` |

**Shorthand targets:**
- `mips` → `mips-ido-c`
- `ppc` → `ppc-mwcc-c++`
- `arm` → `arm-gcc-c`

**Sources:** [README.md:35-48](), [m2c/options.py:88-131]()

### Examples

```bash
# MIPS with IDO compiler (default)
python3 m2c.py --target mips-ido-c file.s

# ARM with GCC
python3 m2c.py --target arm-gcc-c file.s

# PowerPC with CodeWarrior C++
python3 m2c.py --target ppc-mwcc-c++ file.s

# MIPS little-endian with GCC
python3 m2c.py --target mipsel-gcc-c file.s
```

**Sources:** [m2c/main.py:74-86](), [README.md:32-34]()

## Context Files

Context files are preprocessed C/header files that provide type information to improve decompilation quality.

```mermaid
graph LR
    Headers["C Headers<br/>(structs, typedefs, prototypes)"]
    Preprocess["C Preprocessor<br/>(gcc -E)"]
    Context["Context File<br/>(*.c)"]
    Parser["pycparser<br/>build_typemap()"]
    TypeMap["TypeMap<br/>(struct definitions,<br/>function signatures)"]
    M2C["m2c Decompiler"]
    Cache["Cache File<br/>(*.c.m2c)"]
    
    Headers --> Preprocess
    Preprocess --> Context
    Context --> Parser
    Parser --> TypeMap
    Parser --> Cache
    Cache -.reuse.-> TypeMap
    TypeMap --> M2C
    
    ASM["Assembly<br/>(*.s)"]
    ASM --> M2C
    M2C --> Output["Improved C Code<br/>(with correct types)"]
```

### Creating Context Files

Context files must be preprocessed (macros expanded, `#include` directives resolved):

```bash
# Preprocess a single header
gcc -E -dD header.h -o context.c

# Combine multiple headers
cat > ctx_includes.c << EOF
#include "types.h"
#include "functions.h"
#include "structs.h"
EOF
gcc -E -dD ctx_includes.c -o context.c

# Use with m2c
python3 m2c.py --context context.c function.s
```

**Sources:** [README.md:23-24](), [README.md:270-278]()

### Context File Caching

Context files are automatically cached to speed up subsequent runs:

```bash
# First run: parses context.c, creates context.c.m2c cache
python3 m2c.py --context context.c function.s

# Second run: reuses context.c.m2c cache (faster)
python3 m2c.py --context context.c function.s

# Disable caching (e.g., for untrusted environments)
python3 m2c.py --no-cache --context context.c function.s
```

The cache file `foo/bar.c.m2c` is automatically regenerated when `foo/bar.c` changes. These `.m2c` files can be added to `.gitignore`.

**Sources:** [README.md:24](), [m2c/main.py:280-287]()

## Web Interface

m2c provides a CGI-based web interface for quick experimentation:

```mermaid
graph TD
    Browser["Web Browser"]
    CGI["website.py<br/>(CGI Script)"]
    M2C["m2c.py"]
    
    Browser -->|"POST assembly"| CGI
    CGI -->|"subprocess.run()"| M2C
    M2C -->|"stdout"| CGI
    CGI -->|"HTML response"| Browser
    
    Form["HTML Form<br/>(assembly textarea,<br/>context textarea,<br/>options checkboxes)"]
    Browser --> Form
```

The web interface is available at: [https://simonsoftware.se/other/m2c.html](https://simonsoftware.se/other/m2c.html)

Or run locally:

```bash
# The website.py script uses CGI
# Requires a web server configured to run Python CGI scripts
```

**Key features:**
- Paste assembly directly into textarea
- Optional context textarea
- Interactive option checkboxes (target, flags, formatting)
- Visualize control flow graphs
- Function selector dropdown

**Sources:** [README.md:14](), [website.py:1-412]()

## Basic Workflow

### Typical Decompilation Flow

```mermaid
flowchart TD
    Start["Start: Have Assembly File"]
    
    HasContext{"Have struct/type<br/>definitions?"}
    CreateCtx["Create Context File<br/>(preprocess headers)"]
    NoCtx["Skip context"]
    
    Run1["Run m2c:<br/>python3 m2c.py --context ctx.c file.s"]
    Run2["Run m2c:<br/>python3 m2c.py file.s"]
    
    Review["Review Output"]
    
    NeedsWork{"Output quality<br/>acceptable?"}
    
    ImproveCtx["Improve Context:<br/>- Add missing structs<br/>- Fix types<br/>- Add function prototypes"]
    
    UseStackStruct["Use --stack-structs<br/>to get stack layout"]
    
    RefineStack["Refine Stack:<br/>Create _m2c_stack_FUNCNAME<br/>struct in context"]
    
    Done["Done: Matching C code"]
    
    Start --> HasContext
    HasContext -->|Yes| CreateCtx
    HasContext -->|No| NoCtx
    CreateCtx --> Run1
    NoCtx --> Run2
    Run1 --> Review
    Run2 --> Review
    
    Review --> NeedsWork
    NeedsWork -->|No| Done
    NeedsWork -->|Yes| ImproveCtx
    ImproveCtx --> UseStackStruct
    UseStackStruct --> RefineStack
    RefineStack --> Run1
```

**Sources:** [README.md:16-93](), [m2c/main.py:74-253]()

### Step-by-Step Example

**Step 1: Initial decompilation**

```bash
# Decompile without context
python3 m2c.py tests/end_to_end/simple/irix-o2.s
```

Output will have generic types (`s32`, `void *`, etc.).

**Step 2: Add context for better types**

Create `context.c`:
```c
typedef struct {
    int x;
    int y;
    int z;
} Vec3;

int process_vector(Vec3 *vec);
```

Decompile with context:
```bash
python3 m2c.py --context context.c tests/end_to_end/simple/irix-o2.s
```

Output now uses `Vec3` type.

**Step 3: Refine stack variables**

```bash
# Get stack struct template
python3 m2c.py --stack-structs -f my_func file.s > stack.txt

# Edit the struct _m2c_stack_my_func in stack.txt
# Add to context.c, then re-run
python3 m2c.py --context context.c file.s
```

**Sources:** [README.md:88-212]()

## Common Options

### Function Selection

```bash
# Decompile all functions (default)
python3 m2c.py file.s

# Decompile specific function by name
python3 m2c.py -f my_function file.s

# Decompile by index
python3 m2c.py -f 0 file.s

# Multiple functions
python3 m2c.py -f func1 -f func2 file.s
```

**Sources:** [README.md:49-54](), [m2c/main.py:314-322]()

### Global Declarations

```bash
# Emit globals used by decompiled functions (default)
python3 m2c.py --globals=used file.s

# Emit all globals with data/rodata/bss entries
python3 m2c.py --globals=all file.s

# Emit no globals
python3 m2c.py --globals=none file.s
```

**Sources:** [README.md:56-71](), [m2c/main.py:324-333]()

### Debugging Options

```bash
# Show debug info inline
python3 m2c.py --debug file.s

# Visualize control flow graph
python3 m2c.py --visualize -f my_func file.s > graph.svg

# Use gotos for everything (no if/while/switch detection)
python3 m2c.py --gotos-only file.s

# Disable complex conditionals (&&/||)
python3 m2c.py --no-andor file.s
```

**Sources:** [README.md:236-259](), [m2c/main.py:344-383]()

## Entry Points

### Command-Line Entry Point

The main entry point is [m2c/main.py:712-724]():

```
main() → parse_flags() → run()
```

- `main()`: Sets recursion limit, parses arguments, optionally disables GC
- `parse_flags()`: Uses `argparse` to parse command-line arguments into `Options`
- `run()`: Orchestrates the decompilation pipeline

**Sources:** [m2c/main.py:712-724]()

### Web Interface Entry Point

The web interface entry point is [website.py:29-164]():

```
CGI request → parse form fields → build m2c command → subprocess.run() → return HTML
```

The script:
1. Parses CGI form data using `cgi.FieldStorage()`
2. Builds command-line arguments for `m2c.py`
3. Runs `m2c.py` as subprocess with assembly as stdin
4. Returns output as HTML or SVG

**Sources:** [website.py:29-164]()

## Next Steps

After getting m2c running:

- **For detailed command-line options:** See [Command-Line Interface](#6.1)
- **For configuration options:** See [Configuration Options](#6.3)
- **For project integration:** See [Project Integration](#6.4)
- **For understanding the decompilation process:** See [Decompilation Pipeline](#3.1)
- **For contributing:** See [Developer Guide](#7)

---

**Key Files Referenced:**
- [README.md:1-423]() - Main documentation
- [m2c/main.py:1-725]() - Main entry point and orchestration
- [m2c/options.py:1-303]() - Target and options parsing
- [website.py:1-412]() - Web interface
- [pyproject.toml:1-34]() - Python package configuration
- [.github/workflows/python-app.yml:1-34]() - CI/CD configuration

---


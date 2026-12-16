<!-- source: DeepWiki mcp.deepwiki.com · repo DenuvoSoftwareSolutions/SiMBA · page 1 SiMBA Overview · fetched 2026-11-16 -->

# SiMBA Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the SiMBA (Simplification of Mixed Boolean-Arithmetic expressions) system, explaining its core purpose, main capabilities, and architecture. SiMBA is a research tool for simplifying linear mixed Boolean-arithmetic expressions using a fully algebraic approach.

For detailed information about specific components, see [Core Components](#2). For usage examples and test data, see [Data and Examples](#3). For academic background and research materials, see [Research and Documentation](#4).

## What is SiMBA

SiMBA is a Python-based tool designed to simplify linear mixed Boolean-arithmetic expressions (MBAs). Unlike previous approaches that transform expressions to 1-bit space, SiMBA leverages the insight that linear MBAs are fully determined by their values on the set of zeros and ones without requiring bit-space transformation.

### Mixed Boolean-Arithmetic Expressions

Mixed Boolean-Arithmetic expressions combine:
- **Boolean operations**: bitwise AND (`&`), OR (`|`), XOR (`^`), NOT (`~`)
- **Arithmetic operations**: addition (`+`), subtraction (`-`), multiplication (`*`)
- **Variables and constants**: with configurable bit-width (default 64 bits)

The goal is to transform complex expressions into simpler equivalent forms, which is crucial for:
- Code deobfuscation
- Reverse engineering 
- Security analysis
- Expression optimization

Sources: [README.md:1-21]()

## System Architecture

### Main Components Overview

SiMBA consists of three primary executable components that work together:

```mermaid
graph TB
    subgraph "SiMBA Core System"
        SIMPLIFY["simplify.py<br/>Single Expression Processor"]
        DATASET["simplify_dataset.py<br/>Batch Dataset Processor"] 
        CHECKER["check_linear_mba.py<br/>Linear MBA Validator"]
    end
    
    subgraph "Supporting Infrastructure"
        Z3["Z3 SMT Solver<br/>Verification Engine"]
        DATA["Test Datasets<br/>e1_2vars.txt, e2_3vars.txt, etc."]
        EXAMPLES["example-expressions.txt<br/>Sample Expression Pairs"]
        BITWISE["bitwise_list_3vars.txt<br/>Lookup Tables"]
    end
    
    subgraph "Research Materials"
        PAPER["paper.pdf<br/>Academic Paper"]
        SLIDES["slides.pdf, video.mp4<br/>Presentations"]
    end
    
    SIMPLIFY --> Z3
    DATASET --> Z3
    DATASET --> CHECKER
    DATASET --> DATA
    DATASET --> EXAMPLES
    SIMPLIFY --> BITWISE
    
    style SIMPLIFY fill:#f9f9f9
    style DATASET fill:#f9f9f9
    style CHECKER fill:#f9f9f9
```

**Component Interaction Flow**

Sources: [README.md:25-30]()

### Core Processing Pipeline

```mermaid
flowchart TD
    INPUT["Expression Input<br/>Command Line or File"]
    
    subgraph "Processing Steps"
        PARSE["Expression Parser<br/>Variable Extraction"]
        LINEAR{"Linear MBA Check<br/>check_linear_mba.py<br/>-l option"}
        SIMPLIFY["Simplification Engine<br/>Simplifier Class"]
        VERIFY{"Z3 Verification<br/>-z option"}
    end
    
    subgraph "Output Generation"
        RESULT["Simplified Expression"]
        STATS["Statistics Report"]
        ERROR["Error Messages"]
    end
    
    INPUT --> PARSE
    PARSE --> LINEAR
    LINEAR -->|"Valid"| SIMPLIFY
    LINEAR -->|"Invalid"| ERROR
    SIMPLIFY --> VERIFY
    VERIFY -->|"Verified"| RESULT
    VERIFY -->|"Failed"| ERROR
    SIMPLIFY -->|"No Verification"| RESULT
    RESULT --> STATS
    
    style SIMPLIFY fill:#f9f9f9
    style LINEAR fill:#f9f9f9
    style VERIFY fill:#f9f9f9
```

**Processing Pipeline with Code Entities**

Sources: [README.md:51-67]()

## Main Capabilities

### Expression Processing Modes

| Mode | Script | Purpose | Key Options |
|------|--------|---------|-------------|
| Single Expression | `simplify.py` | Process individual expressions from command line | `-l` (linearity check), `-z` (Z3 verify), `-b` (bit width) |
| Batch Processing | `simplify_dataset.py` | Process expression pairs from files | `-f` (file), `-r` (max count), `-v` (verbose), `-e` (encode) |
| Linearity Validation | `check_linear_mba.py` | Check if expressions are linear MBAs | Command line arguments only |

Sources: [README.md:25-30](), [README.md:169-180]()

### Supported Operators and Precedence

SiMBA supports Python operator precedence:

| Precedence | Operators | Description |
|------------|-----------|-------------|
| Highest | `~`, `-` | Bitwise negation, unary minus |
| | `*` | Multiplication |
| | `+`, `-` | Addition, subtraction |
| | `&` | Bitwise AND |
| | `^` | Bitwise XOR |
| Lowest | `|` | Bitwise OR |

**Variable Naming Rules:**
- Must start with a letter
- Can contain letters, numbers, underscores
- Examples: `x`, `var0`, `v_1`, `X0`, `var1a`

Sources: [README.md:182-204]()

## Usage Patterns

### Single Expression Simplification

```bash
# Basic simplification
python3 src/simplify.py "x+x"

# With linearity check
python3 src/simplify.py "x*x" -l

# With Z3 verification
python3 src/simplify.py "x+x" -z

# Custom bit width
python3 src/simplify.py "-x" -b 32
```

### Batch Dataset Processing

```bash
# Process file with statistics
python3 src/simplify_dataset.py -f path_to_file

# Verbose output with verification
python3 src/simplify_dataset.py -f some_file.txt -v -z

# Limited number of expressions
python3 src/simplify_dataset.py -f some_file.txt -r 100

# With affine encoding
python3 src/simplify_dataset.py -f some_file.txt -e
```

Sources: [README.md:34-78](), [README.md:79-152]()

### File Format Requirements

Expression files must contain pairs separated by commas:

```
(x&y)+(x|y), x+y
(x|y)-(~x&y)-(x&~y), x&y
-(a|~b)+(~b)+(a&~b)+b, a^b
```

Each line contains:
1. **Complex expression** (left side): Original MBA to be simplified
2. **Simple expression** (right side): Expected simplified form for verification

Sources: [README.md:85-93]()

## Dependencies and Requirements

### Required Dependencies

- **Python 3**: Core runtime environment
- **Z3 SMT Solver**: Required for verification features
  - Used by `simplify_dataset.py` for expression equivalence verification
  - Used by `simplify.py` when `-z` option is enabled
  - Installation: `sudo apt-get install python3-z3` or from GitHub repository

### Optional Features

| Feature | Dependency | Usage |
|---------|------------|-------|
| Expression verification | Z3 | `-z` option in simplify.py |
| Dataset verification | Z3 | Default behavior in simplify_dataset.py |
| Linearity checking | Built-in | `-l` option |
| Custom bit widths | Built-in | `-b` option |

Sources: [README.md:205-213]()

## Research Foundation

SiMBA is based on academic research presented at the CheckMATE 2022 workshop. The system implements algorithms described in the paper "Efficient deobfuscation of linear mixed Boolean-arithmetic expressions" by Reichenwallner and Meerwald-Stadler.

**Key Research Contributions:**
- Algebraic approach without 1-bit-space transformation
- Efficient truth table-based simplification
- Verification using SMT solving
- Comprehensive evaluation datasets

**Available Materials:**
- [Academic paper](paper/paper.pdf)
- [Presentation slides](slides/slides.pdf) 
- [Video recording](slides/video.mp4)

Sources: [README.md:5-21]()

## Getting Started

To begin using SiMBA:

1. **Install Dependencies**: Ensure Python 3 and Z3 are available
2. **Try Single Expressions**: Start with `python3 src/simplify.py "x+x"`
3. **Test with Examples**: Use `python3 src/simplify_dataset.py -f example-expressions.txt -v`
4. **Explore Datasets**: Process evaluation data from `data/` directory
5. **Enable Verification**: Add `-z` flag for Z3-based verification

For detailed component documentation, see [Linear MBA Validation](#2.1), [Simplification Engine](#2.2), and [Dataset Processing](#2.3).

Sources: [README.md:32-152]()

---


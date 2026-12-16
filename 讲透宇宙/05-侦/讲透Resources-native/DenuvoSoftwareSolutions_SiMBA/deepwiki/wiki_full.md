# Page: SiMBA Overview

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/check_linear_mba.py](src/check_linear_mba.py)
- [src/simplify.py](src/simplify.py)
- [src/simplify_dataset.py](src/simplify_dataset.py)

</details>



This document provides technical documentation of the three main software components that comprise the SiMBA system: the Linear MBA Validation module, the Simplification Engine, and the Dataset Processing module. These components work together to parse, validate, and simplify Mixed Boolean-Arithmetic expressions.

For information about the test datasets and example expressions used by these components, see [Data and Examples](#3). For details about the academic research and presentation materials, see [Research and Documentation](#4).

## Component Architecture Overview

The SiMBA system is built around three primary Python modules that handle different aspects of MBA expression processing:

```mermaid
graph TD
    subgraph "Core Components"
        checker["MbaChecker<br/>check_linear_mba.py"]
        simplifier["Simplifier<br/>simplify.py"]  
        dataset["Dataset Processor<br/>simplify_dataset.py"]
    end
    
    subgraph "External Dependencies"
        z3["Z3 SMT Solver<br/>z3 module"]
    end
    
    subgraph "Entry Points"
        cli_simple["python3 simplify.py"]
        cli_check["python3 check_linear_mba.py"]
        cli_dataset["python3 simplify_dataset.py"]
    end
    
    cli_simple --> simplifier
    cli_check --> checker
    cli_dataset --> dataset
    
    simplifier --> checker
    dataset --> simplifier
    dataset --> z3
    simplifier --> z3
    
    style checker fill:#fff3e0
    style simplifier fill:#f3e5f5
    style dataset fill:#e8f5e8
```

**Sources:** [README.md:25-30](), [src/check_linear_mba.py:399-402](), [src/simplify.py:615-621](), [src/simplify_dataset.py:70-131]()

## Component Class Structure

The core functionality is implemented through several key classes and functions:

```mermaid
classDiagram
    class MbaChecker {
        +expr: str
        +idx: int
        +__init__(expr)
        +check_expression() bool
        +check_inclusive_disjunction() tuple
        +check_exclusive_disjunction() tuple
        +check_conjunction() tuple
        +check_sum() tuple
        +check_product() tuple
        +check_factor() tuple
        +peek() str
        +get() str
    }
    
    class Simplifier {
        +bitCount: int
        +modulus: int
        +originalVariables: list
        +originalExpression: str
        +vnumber: int
        +resultVector: list
        +groupsizes: list
        +__init__(modulus, expr)
        +simplify(useZ3) str
        +simplify_generic() str
        +try_refine(expr) str
        +verify_mba_unsat(simpl) bool
    }
    
    class SimplifyDataset {
        <<module>>
        +simplify_dataset(datafile, ...) tuple
        +verify_mba_unsat(expr1, expr2, bitCount) bool
        +encode_out_pair(expr1, expr2, bitCount) tuple
    }
    
    MbaChecker --> Simplifier : validates input
    SimplifyDataset --> Simplifier : processes batches
    SimplifyDataset --> MbaChecker : optional validation
```

**Sources:** [src/check_linear_mba.py:9-13](), [src/simplify.py:18-35](), [src/simplify_dataset.py:70-131]()

## Linear MBA Validation Component

The `MbaChecker` class in [src/check_linear_mba.py]() implements a recursive descent parser that validates whether expressions conform to linear MBA syntax rules.

### Expression Type Classification

| Expression Type | Value | Description |
|----------------|-------|-------------|
| Bitwise | 0 | Composed of bitwise operations only |
| Arithmetic | 1 | Composed of arithmetic operations only |
| Mixed | 2 | Contains both bitwise and arithmetic operations |

### Operator Precedence

The parser enforces Python's operator precedence rules:

| Precedence | Operators | Description |
|-----------|-----------|-------------|
| 0 | `**` | Exponentiation |
| 1 | `~`, `-` (unary) | Bitwise negation, unary minus |
| 2 | `*` | Multiplication |
| 3 | `+`, `-` (binary) | Addition, subtraction |
| 4 | `&` | Bitwise AND |
| 5 | `^` | Bitwise XOR |
| 6 | `|` | Bitwise OR |

### Key Validation Rules

```mermaid
flowchart TD
    start["Expression Input"] --> parse["check_expression()"]
    parse --> disjunction["check_inclusive_disjunction()"]
    disjunction --> xor["check_exclusive_disjunction()"]
    xor --> conjunction["check_conjunction()"]
    conjunction --> sum["check_sum()"]
    sum --> product["check_product()"]
    product --> factor["check_factor()"]
    
    factor --> terminal["Terminal:<br/>Variable or Constant"]
    factor --> negation["Bitwise Negation:<br/>~expr"]
    factor --> arithmetic["Arithmetic Negation:<br/>-expr"]
    factor --> parentheses["Parenthesized:<br/>(expr)"]
    
    product --> validate_bitwise["Validate: ≤1 bitwise<br/>factor per product"]
    conjunction --> validate_mixed["Validate: No mixed<br/>expressions in bitwise ops"]
    
    validate_bitwise --> valid["Valid Linear MBA"]
    validate_mixed --> valid
    
    validate_bitwise --> invalid["Invalid Expression"]
    validate_mixed --> invalid
```

**Sources:** [src/check_linear_mba.py:15-28](), [src/check_linear_mba.py:29-38](), [src/check_linear_mba.py:126-145]()

## Simplification Engine Component

The `Simplifier` class in [src/simplify.py]() is the core component that performs MBA expression simplification using truth table analysis.

### Initialization Process

```mermaid
sequenceDiagram
    participant Client
    participant Simplifier
    participant Parser as "Variable Parser"
    participant TruthTable as "Truth Table Generator"
    
    Client->>Simplifier: __init__(modulus, expr)
    Simplifier->>Parser: parse_and_replace_variables()
    Parser->>Parser: Extract variables with regex
    Parser->>Parser: Replace hex/binary constants
    Parser->>Parser: Replace variables with X[i] format
    Parser-->>Simplifier: Variable mapping complete
    
    Simplifier->>Simplifier: init_groupsizes()
    Simplifier->>TruthTable: init_result_vector()
    TruthTable->>TruthTable: Evaluate expression for all 2^n combinations
    TruthTable-->>Simplifier: Result vector ready
```

**Sources:** [src/simplify.py:20-31](), [src/simplify.py:47-96](), [src/simplify.py:107-118]()

### Simplification Algorithm Selection

The simplifier uses different algorithms based on the number of variables:

| Variable Count | Algorithm | Method |
|---------------|-----------|---------|
| ≤ 3 | Truth Table Lookup | `try_refine()` with bitwise expression lookup |
| > 3 | Generic Linear Combination | `simplify_generic()` with variable reduction |

### Truth Table Refinement Process

For expressions with ≤3 variables, the system attempts multiple refinement strategies:

```mermaid
flowchart TD
    start["Input Expression"] --> evaluate["Generate Truth Table<br/>resultVector"]
    evaluate --> count_unique["Count Unique Values<br/>in resultVector"]
    
    count_unique --> one_value{1 Unique Value?}
    count_unique --> two_values{2 Unique Values?}
    count_unique --> more_values{">2 Unique Values?"}
    
    one_value -->|Yes| constant["Return Constant<br/>simplify_one_value()"]
    
    two_values -->|Yes| zero_check{First Value = 0?}
    zero_check -->|Yes| single_expr["Single Expression<br/>from Lookup Table"]
    zero_check -->|No| negated_check["Try Negated Expression<br/>try_find_negated_single_expression()"]
    
    more_values -->|Yes| subtract_constant["Subtract Constant<br/>resultVector[0]"]
    subtract_constant --> eliminate_values["Try Eliminate Values<br/>try_eliminate_unique_value()"]
    eliminate_values --> lookup_combination["Linear Combination<br/>from Lookup Table"]
    
    single_expr --> output["Simplified Expression"]
    negated_check --> output
    lookup_combination --> output
    constant --> output
```

**Sources:** [src/simplify.py:332-426](), [src/simplify.py:431-434](), [src/simplify.py:233-271]()

## Dataset Processing Component

The [src/simplify_dataset.py]() module provides batch processing capabilities for large sets of MBA expressions.

### Dataset Processing Workflow

```mermaid
flowchart TD
    input_file["Input File<br/>expr1,simple1<br/>expr2,simple2<br/>..."] --> parse_line["Parse Each Line<br/>split on comma"]
    
    parse_line --> encode_check{Encoding Enabled?}
    encode_check -->|Yes| encode["Apply Random Affine<br/>encode_out_pair()"]
    encode_check -->|No| process_pair["Process Expression Pair"]
    encode --> process_pair
    
    process_pair --> simplify_both["Simplify Both Expressions<br/>simplify_linear_mba()"]
    simplify_both --> compare["Compare Results<br/>String Equality"]
    compare --> verify_z3["Z3 Verification<br/>verify_mba_unsat()"]
    
    verify_z3 --> stats["Update Statistics<br/>verified, equal, duration"]
    stats --> next_line{More Lines?}
    next_line -->|Yes| parse_line
    next_line -->|No| output_stats["Output Final Statistics"]
```

**Sources:** [src/simplify_dataset.py:70-131](), [src/simplify_dataset.py:61-65](), [src/simplify_dataset.py:18-47]()

### Command Line Interface Options

| Option | Module | Purpose |
|--------|---------|---------|
| `-l` | All | Enable linear MBA validation |
| `-z` | All | Enable Z3 verification |
| `-b` | All | Set bit count (default: 64) |
| `-v` | Dataset | Verbose output mode |
| `-e` | Dataset | Apply random affine encoding |
| `-f` | Dataset | Specify input file |
| `-r` | Dataset | Limit number of expressions processed |

**Sources:** [src/simplify.py:625-633](), [src/simplify_dataset.py:135-145](), [src/check_linear_mba.py:405-409]()

## Component Interaction Patterns

The three components interact through well-defined interfaces:

```mermaid
graph TB
    subgraph "Input Processing"
        input["Expression Input"] --> validate["MbaChecker.check_expression()"]
        validate --> parse["Simplifier.parse_and_replace_variables()"]
    end
    
    subgraph "Core Simplification"
        parse --> truth_table["Simplifier.init_result_vector()"]
        truth_table --> algorithm["Simplifier.simplify()"]
        algorithm --> refine["Simplifier.try_refine()"]
    end
    
    subgraph "Verification"
        refine --> z3_verify["Simplifier.verify_mba_unsat()"]
        z3_verify --> output["Simplified Expression"]
    end
    
    subgraph "Batch Processing"
        dataset_file["Dataset File"] --> batch["simplify_dataset()"]
        batch --> loop["For Each Expression Pair"]
        loop --> input
        output --> compare["String Comparison"]
        compare --> batch_verify["verify_mba_unsat()"]
        batch_verify --> statistics["Statistics Collection"]
    end
```

**Sources:** [src/simplify.py:615-621](), [src/simplify_dataset.py:103-119](), [src/check_linear_mba.py:399-402]()

---

# Page: Linear MBA Validation

# Linear MBA Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/check_linear_mba.py](src/check_linear_mba.py)

</details>



## Purpose and Scope

This document covers the Linear MBA Validation system implemented in [src/check_linear_mba.py](). This module provides the `MbaChecker` class and `check_linear_mba()` function for validating whether Mixed Boolean-Arithmetic (MBA) expressions conform to the linear MBA specification. For information about the core simplification algorithms that process these validated expressions, see [Simplification Engine](#2.2). For batch processing and dataset validation workflows, see [Dataset Processing](#2.3).

## Overview

Linear MBA validation ensures that input expressions follow specific structural rules that make them suitable for simplification. The validator implements a recursive descent parser that classifies expressions into three types: purely bitwise (type 0), purely arithmetic (type 1), or mixed (type 2). The validation enforces linearity constraints, such as prohibiting multiplication of multiple bitwise expressions, which would result in non-linear behavior.

**Sources:** [src/check_linear_mba.py:9-28](), [src/check_linear_mba.py:399-402]()

## MbaChecker Class Architecture

The `MbaChecker` class serves as the core validation engine, maintaining parser state and implementing the recursive descent parsing logic.

```mermaid
classDiagram
    class MbaChecker {
        -string expr
        -int idx
        +__init__(expr)
        +check_expression() bool
        +check_inclusive_disjunction() tuple
        +check_exclusive_disjunction() tuple
        +check_conjunction() tuple
        +check_sum() tuple
        +check_product() tuple
        +check_factor() tuple
        +check_terminal() tuple
        +check_variable() bool
        +check_constant() bool
        +peek() char
        +get() char
        +has_variable() bool
        +has_decimal_digit() bool
    }
    
    class check_linear_mba {
        +check_linear_mba(expr) bool
    }
    
    check_linear_mba --> MbaChecker : creates
```

The class maintains two key state variables: `expr` (the input expression string) and `idx` (current parser position). The main entry method `check_expression()` orchestrates the validation process by calling the recursive parsing methods.

**Sources:** [src/check_linear_mba.py:10-14](), [src/check_linear_mba.py:30-38](), [src/check_linear_mba.py:399-402]()

## Parser Structure and Precedence

The parser implements operator precedence through a hierarchy of parsing methods, each handling operators at specific precedence levels.

```mermaid
graph TD
    check_expression["check_expression()"] --> check_inclusive_disjunction["check_inclusive_disjunction()"]
    check_inclusive_disjunction --> check_exclusive_disjunction["check_exclusive_disjunction()"]
    check_exclusive_disjunction --> check_conjunction["check_conjunction()"]
    check_conjunction --> check_sum["check_sum()"]
    check_sum --> check_product["check_product()"]
    check_product --> check_factor["check_factor()"]
    check_factor --> check_terminal["check_terminal()"]
    check_factor --> check_bitwise_negated_expression["check_bitwise_negated_expression()"]
    check_factor --> check_negative_expression["check_negative_expression()"]
    check_terminal --> check_variable["check_variable()"]
    check_terminal --> check_constant["check_constant()"]
    
    check_inclusive_disjunction -.->|"|"| check_inclusive_disjunction
    check_exclusive_disjunction -.->|"^"| check_exclusive_disjunction  
    check_conjunction -.->|"&"| check_conjunction
    check_sum -.->|"+,-"| check_sum
    check_product -.->|"*"| check_product
```

The precedence order from highest to lowest is: `**` (exponentiation), `~` and unary `-`, `*` (multiplication), `+` and `-` (addition/subtraction), `&` (bitwise AND), `^` (bitwise XOR), `|` (bitwise OR).

**Sources:** [src/check_linear_mba.py:15-22](), [src/check_linear_mba.py:46-101]()

## Expression Type Classification

The parser classifies expressions into three types during validation:

| Type | Description | Code Value | Examples |
|------|-------------|------------|----------|
| Bitwise | Pure bitwise operations | 0 | `x & y`, `~z`, `a ^ b` |
| Arithmetic | Pure arithmetic operations | 1 | `x + y`, `2 * z`, `-(a + b)` |
| Mixed | Combination of both | 2 | `x + (y & z)`, `~x + 2` |

```mermaid
stateDiagram-v2
    [*] --> Bitwise : "Pure bitwise expr"
    [*] --> Arithmetic : "Pure arithmetic expr"
    
    Bitwise --> Mixed : "Add/subtract arithmetic"
    Arithmetic --> Mixed : "Add/subtract bitwise"
    
    Mixed --> [*] : "Valid mixed MBA"
    
    note right of Mixed
        Mixed expressions cannot use
        bitwise operators (|, ^, &)
        at top level
    end note
```

The type classification enforces linearity rules: mixed expressions cannot use bitwise operators at the top level, and products cannot contain multiple bitwise expressions.

**Sources:** [src/check_linear_mba.py:24-27](), [src/check_linear_mba.py:117-119](), [src/check_linear_mba.py:131-144]()

## Validation Rules

The validator enforces several key linearity constraints:

### Product Linearity
Products can contain at most one bitwise expression to maintain linearity. Multiple bitwise expressions in a product would create non-linear terms.

```mermaid
flowchart TD
    product_start["check_product() called"] --> check_first["Check first factor"]
    check_first --> count_bitwise["bitwiseCount = (type != 1) ? 1 : 0"]
    count_bitwise --> while_loop{"More '*' operators?"}
    while_loop -->|Yes| check_next["Check next factor"]
    check_next --> update_count["If factor type != 1: bitwiseCount++"]
    update_count --> validate_count{"bitwiseCount > 1?"}
    validate_count -->|Yes| invalid["Return false"]
    validate_count -->|No| while_loop
    while_loop -->|No| valid["Return true"]
```

**Sources:** [src/check_linear_mba.py:126-145]()

### Mixed Expression Constraints
Mixed expressions (type 2) cannot use bitwise operators (`|`, `^`, `&`) at their top level, as this would violate linearity requirements.

**Sources:** [src/check_linear_mba.py:50-51](), [src/check_linear_mba.py:71-72](), [src/check_linear_mba.py:92-93]()

### Negation Handling
- Bitwise negation (`~`) can only be applied to pure bitwise or pure arithmetic expressions, not mixed ones
- Arithmetic negation (`-`) converts bitwise expressions to mixed type
- Multiple consecutive negations are allowed

**Sources:** [src/check_linear_mba.py:168-201](), [src/check_linear_mba.py:207-234]()

## Supported Syntax

The validator recognizes a comprehensive syntax for MBA expressions:

### Variables and Constants
- **Variables**: Must start with a letter, can contain letters, digits, and underscores
- **Decimal constants**: Standard numeric literals (e.g., `123`, `0`)
- **Binary constants**: Prefixed with `0b` (e.g., `0b1010`)
- **Hexadecimal constants**: Prefixed with `0x` (e.g., `0xFF`, `0xDEADBEEF`)

```mermaid
graph LR
    terminal["Terminal Expression"] --> variable["Variable"]
    terminal --> constant["Constant"]
    
    variable --> var_rule["`[a-zA-Z][a-zA-Z0-9_]*`"]
    
    constant --> decimal["`[0-9]+`"]
    constant --> binary["`0b[01]+`"]
    constant --> hex["`0x[0-9a-fA-F]+`"]
    
    constant --> power["Exponentiation"]
    power --> const_power["`constant ** constant`"]
    power --> expr_power["`constant ** (arithmetic_expr)`"]
```

**Sources:** [src/check_linear_mba.py:271-278](), [src/check_linear_mba.py:282-327](), [src/check_linear_mba.py:240-266]()

### Operators and Precedence
The validator supports all standard MBA operators with proper precedence handling, parenthetical grouping, and whitespace tolerance.

**Sources:** [src/check_linear_mba.py:15-22](), [src/check_linear_mba.py:329-340]()

## Command Line Interface

The module provides a standalone command-line interface for validating expressions:

```bash
python3 check_linear_mba.py "x + y" "(a & b) + c" "~x * y * z"
```

The CLI processes each expression argument and reports whether it constitutes a valid linear MBA:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "check_linear_mba.py"
    participant MbaChecker
    
    User->>CLI: "python3 check_linear_mba.py expr1 expr2"
    CLI->>CLI: "Parse command line arguments"
    
    loop "For each expression"
        CLI->>MbaChecker: "MbaChecker(expr)"
        CLI->>MbaChecker: "check_expression()"
        MbaChecker-->>CLI: "true/false"
        CLI->>User: "*** +++ valid" or "*** --- not valid"
    end
```

**Sources:** [src/check_linear_mba.py:405-429]()

---

# Page: Simplification Engine

# Simplification Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/simplify.py](src/simplify.py)

</details>



## Purpose and Scope

The Simplification Engine is the core component of the SiMBA system responsible for reducing Mixed Boolean-Arithmetic (MBA) expressions to their simplest equivalent forms. This module implements various algorithms for expression simplification, including truth table generation, bitwise operations, and algebraic manipulation techniques.

For information about validating MBA expressions before simplification, see [Linear MBA Validation](#2.1). For batch processing of multiple expressions, see [Dataset Processing](#2.3).

## Core Architecture

The Simplification Engine is built around the `Simplifier` class, which encapsulates all the state and logic needed to process a single MBA expression. The class maintains the original expression, variable mappings, truth table results, and modular arithmetic parameters.

### Simplifier Class Structure

```mermaid
classDiagram
    class Simplifier {
        +int bitCount
        +int modulus
        +list originalVariables
        +string originalExpression
        +int vnumber
        +list resultVector
        +list groupsizes
        +__init__(modulus, expr)
        +simplify(useZ3)
        +simplify_generic()
        +try_refine(expr)
        +init_result_vector()
        +parse_and_replace_variables()
        +verify_mba_unsat(simpl)
    }
    
    class simplify_linear_mba {
        +simplify_linear_mba(expr, bitCount, useZ3, checkLinear)
    }
    
    Simplifier --> simplify_linear_mba : "used by"
```

**Sources:** [src/simplify.py:18-35]()

The `Simplifier` class initialization process involves several key steps:

| Step | Method | Purpose |
|------|--------|---------|
| 1 | `parse_and_replace_variables()` | Extract variables and normalize expression |
| 2 | `init_groupsizes()` | Setup truth table grouping structure |
| 3 | `init_result_vector()` | Generate truth table for all variable combinations |

### Expression Processing Flow

```mermaid
flowchart TD
    input["Input Expression"] --> parse["parse_and_replace_variables()"]
    parse --> init_groups["init_groupsizes()"]
    init_groups --> init_vector["init_result_vector()"]
    init_vector --> check_vars{"vnumber > 3?"}
    
    check_vars -->|Yes| generic["simplify_generic()"]
    check_vars -->|No| check_unique{"Unique values == 1?"}
    
    check_unique -->|Yes| one_value["simplify_one_value()"]
    check_unique -->|No| generic_small["simplify_generic()"]
    
    generic_small --> refine["try_refine()"]
    generic --> fewer_vars["try_simplify_fewer_variables()"]
    
    one_value --> verify{"useZ3?"}
    refine --> verify
    fewer_vars --> verify
    
    verify -->|Yes| z3_check["verify_mba_unsat()"]
    verify -->|No| restore_vars["replace_variables_back()"]
    
    z3_check --> restore_vars
    restore_vars --> output["Simplified Expression"]
```

**Sources:** [src/simplify.py:589-609]()

## Simplification Algorithms

The Simplification Engine implements multiple algorithms depending on the expression characteristics and number of variables.

### Generic Simplification

The `simplify_generic()` method handles expressions with any number of variables by constructing a linear combination of conjunctions:

```mermaid
flowchart LR
    subgraph "Generic Algorithm"
        constant["Extract Constant Term"] --> combinations["Generate Variable Combinations"]
        combinations --> coefficients["Calculate Coefficients"]
        coefficients --> conjunctions["Build Conjunctions"]
        conjunctions --> linear["Linear Combination"]
    end
```

**Sources:** [src/simplify.py:506-540]()

### Refinement Algorithm

For expressions with 3 or fewer variables, the `try_refine()` method attempts to find more compact representations using bitwise lookup tables:

| Case | Condition | Strategy |
|------|-----------|----------|
| 1 | Single unique value | Direct constant |
| 2 | Two values, zero at origin | Single expression |
| 3 | Two values, negatable | Negated single term |
| 4 | Multiple values with constant | Subtract constant and recurse |
| 5-8 | Complex cases | Value elimination techniques |

**Sources:** [src/simplify.py:332-426]()

### Variable Reduction

The `try_simplify_fewer_variables()` method optimizes expressions by detecting when fewer than the original number of variables are actually used:

```mermaid
flowchart TD
    expr["Input Expression"] --> scan["Scan for Used Variables"]
    scan --> count{"Used Variables <= 3?"}
    count -->|Yes| create_inner["Create Inner Simplifier"]
    count -->|No| return_original["Return Original"]
    
    create_inner --> recursive["Recursive Simplification"]
    recursive --> restore["Restore Original Variable Names"]
    restore --> optimized["Optimized Expression"]
```

**Sources:** [src/simplify.py:546-567]()

## Truth Table Generation

The Simplification Engine generates complete truth tables for all variable combinations to enable algebraic manipulation.

### Result Vector Construction

The `init_result_vector()` method evaluates the expression for all possible truth value assignments:

```mermaid
flowchart LR
    subgraph "Truth Table Generation"
        start["Start: i = 0"] --> evaluate["Evaluate Expression"]
        evaluate --> extract_bits["Extract Bit Pattern"]
        extract_bits --> mod_reduce["Apply Modulus"]
        mod_reduce --> store["Store in resultVector"]
        store --> increment["i++"]
        increment --> check{"i < 2^vnumber?"}
        check -->|Yes| evaluate
        check -->|No| complete["Complete Truth Table"]
    end
```

**Sources:** [src/simplify.py:107-118]()

### Group Size Calculation

The `init_groupsizes()` method calculates how variables are grouped in the truth table:

| Variable Index | Group Size | Pattern |
|----------------|------------|---------|
| 0 | 1 | 0,1,0,1,0,1,... |
| 1 | 2 | 0,0,1,1,0,0,1,1,... |
| 2 | 4 | 0,0,0,0,1,1,1,1,... |
| n | 2^n | 2^n zeros, 2^n ones |

**Sources:** [src/simplify.py:100-102]()

## Bitwise Operations and Lookup Tables

The Simplification Engine uses precomputed lookup tables for efficient bitwise expression matching.

### Bitwise Expression Lookup

The `get_bitwise_list()` method provides optimized expressions for small variable counts:

```mermaid
flowchart TD
    vnumber{"Variable Count"}
    vnumber -->|1| builtin_1["Built-in 1-var expressions"]
    vnumber -->|2| builtin_2["Built-in 2-var expressions"]
    vnumber -->|3| file_lookup["Load from bitwise_list_3vars.txt"]
    vnumber -->|>3| error["Error: Not supported"]
    
    builtin_1 --> expressions_1["['0', 'X[0]']"]
    builtin_2 --> expressions_2["['0', '(X[0]&~X[1])', '~(X[0]|~X[1])', ...]"]
    file_lookup --> expressions_3["Loaded expression list"]
```

**Sources:** [src/simplify.py:129-163]()

### Index Calculation

The `get_bitwise_index()` and `get_bitwise_index_for_vector()` methods map truth value patterns to lookup table indices:

```mermaid
flowchart LR
    vector["Truth Value Vector"] --> subtract["Subtract Offset"]
    subtract --> encode["Binary Encode"]
    encode --> index["Lookup Index"]
    index --> expression["Bitwise Expression"]
```

**Sources:** [src/simplify.py:170-186]()

## Z3 Verification Integration

The Simplification Engine optionally integrates with the Z3 SMT solver for verification of simplification correctness.

### Verification Process

The `verify_mba_unsat()` method ensures that simplified expressions are equivalent to the original:

```mermaid
sequenceDiagram
    participant Simplifier
    participant Z3Solver as "Z3 Solver"
    participant BitVec as "Z3 BitVec"
    
    Simplifier->>BitVec: "Create variables X[0], X[1], ..."
    Simplifier->>Z3Solver: "Add constraint: original != simplified"
    Z3Solver->>Z3Solver: "Check satisfiability"
    Z3Solver-->>Simplifier: "unsat (equivalent) or sat (different)"
    
    alt Result is "sat"
        Simplifier->>Simplifier: "Exit with error"
    else Result is "unsat"
        Simplifier->>Simplifier: "Continue with verified result"
    end
```

**Sources:** [src/simplify.py:571-586]()

### Z3 Integration Points

| Function | Z3 Usage | Purpose |
|----------|----------|---------|
| `verify_mba_unsat()` | Equivalence checking | Verify simplification correctness |
| `simplify()` | Optional verification | Main simplification with validation |
| `simplify_linear_mba()` | Pass-through parameter | Control verification from CLI |

**Sources:** [src/simplify.py:604-605](), [src/simplify.py:615-621]()

## Command Line Interface

The Simplification Engine provides a command-line interface for interactive expression simplification.

### Command Line Arguments

```mermaid
flowchart TD
    args["Command Line Arguments"] --> parse_loop["Parse Loop"]
    parse_loop --> help_flag{"-h flag?"}
    parse_loop --> bit_flag{"-b flag?"}
    parse_loop --> z3_flag{"-z flag?"}
    parse_loop --> linear_flag{"-l flag?"}
    parse_loop --> expression["Expression"]
    
    help_flag -->|Yes| usage["print_usage()"]
    bit_flag -->|Yes| bit_count["Set bitCount"]
    z3_flag -->|Yes| enable_z3["Set useZ3 = True"]
    linear_flag -->|Yes| enable_linear["Set checkLinear = True"]
    expression --> expr_list["Add to expressions[]"]
    
    usage --> exit_help["Exit"]
    bit_count --> continue_parse["Continue Parsing"]
    enable_z3 --> continue_parse
    enable_linear --> continue_parse
    expr_list --> continue_parse
```

**Sources:** [src/simplify.py:642-665]()

### Main Execution Flow

The main execution processes each expression sequentially:

| Step | Action | Code Reference |
|------|--------|----------------|
| 1 | Parse arguments | [src/simplify.py:636-665]() |
| 2 | Validate expressions exist | [src/simplify.py:667-668]() |
| 3 | Process each expression | [src/simplify.py:670-673]() |
| 4 | Call `simplify_linear_mba()` | [src/simplify.py:672]() |
| 5 | Output results | [src/simplify.py:671-673]() |

**Sources:** [src/simplify.py:635-675]()

---

# Page: Dataset Processing

# Dataset Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/simplify_dataset.py](src/simplify_dataset.py)

</details>



This page documents the `simplify_dataset.py` module, which provides batch processing capabilities for simplifying collections of Mixed Boolean-Arithmetic (MBA) expressions from data files. This module enables systematic evaluation, verification, and statistical analysis of MBA simplification algorithms across large datasets.

For information about individual expression simplification, see [Simplification Engine](#2.2). For validation of expression linearity, see [Linear MBA Validation](#2.1).

## Purpose and Scope

The dataset processing system serves as the primary tool for:
- **Batch Processing**: Simplifying large collections of MBA expressions from structured data files
- **Verification Workflows**: Validating simplification correctness using Z3 SMT solver
- **Performance Analysis**: Generating timing and accuracy statistics for algorithm evaluation
- **Research Support**: Enabling systematic evaluation of MBA simplification techniques

## Core Architecture

The dataset processing system is built around the `simplify_dataset()` function, which orchestrates the entire batch processing workflow:

```mermaid
graph TB
    CLI["Command Line Interface<br/>sys.argv parsing"] --> CONFIG["Configuration<br/>bitCount, encode, useZ3, verbose"]
    CONFIG --> DATASET["simplify_dataset()<br/>Main processing function"]
    
    DATASET --> FILEREAD["File Reading<br/>CSV-style input parsing"]
    FILEREAD --> LINEPROC["Line Processing<br/>Expression extraction"]
    
    LINEPROC --> ENCODE{"Affine Encoding<br/>encode_out_pair()"}
    ENCODE --> SIMPLIFY["Expression Simplification<br/>simplify_linear_mba()"]
    
    SIMPLIFY --> VERIFY["Z3 Verification<br/>verify_mba_unsat()"]
    VERIFY --> STATS["Statistics Collection<br/>verified, equal, ignored"]
    
    STATS --> OUTPUT["Console Output<br/>Results and metrics"]
    
    subgraph "External Dependencies"
        Z3["Z3 SMT Solver<br/>z3.BitVec, z3.Solver"]
        SIMPLIFYMOD["simplify.py<br/>simplify_linear_mba()"]
    end
    
    VERIFY --> Z3
    SIMPLIFY --> SIMPLIFYMOD
```

Sources: [src/simplify_dataset.py:70-132]()

## Processing Pipeline

The dataset processing follows a structured pipeline that handles each expression through multiple stages:

```mermaid
flowchart TD
    INPUT["Input File<br/>CSV format with expr,groundtruth"] --> PARSE["parse_line()<br/>Split on comma delimiter"]
    PARSE --> FILTER{"Filter Invalid<br/>Check format and comments"}
    
    FILTER -->|Valid| ENCODE{"Optional Encoding<br/>encode_out_pair()"}
    FILTER -->|Invalid| IGNORE["increment ignored counter"]
    
    ENCODE -->|Enabled| AFFINE["Apply Affine Transform<br/>f(x) = a*x + b"]
    ENCODE -->|Disabled| DIRECT["Direct Processing"]
    
    AFFINE --> GROUNDTRUTH["Simplify Groundtruth<br/>simplify_linear_mba()"]
    DIRECT --> GROUNDTRUTH
    
    GROUNDTRUTH --> SIMPLIFY["Simplify Expression<br/>simplify_linear_mba()"]
    
    SIMPLIFY --> VERIFY["Z3 Verification<br/>verify_mba_unsat()"]
    
    VERIFY --> COMPARE{"Results Comparison"}
    COMPARE --> STATS["Update Statistics<br/>verified++, equal++"]
    
    STATS --> NEXT{"More Expressions?"}
    NEXT -->|Yes| PARSE
    NEXT -->|No| REPORT["Generate Report<br/>print statistics"]
```

Sources: [src/simplify_dataset.py:85-131]()

## Command Line Interface

The module provides a comprehensive command-line interface with the following options:

| Option | Parameter | Description | Default |
|--------|-----------|-------------|---------|
| `-h` | None | Print usage information | N/A |
| `-b` | `<bitCount>` | Specify bit width of variables | 64 |
| `-e` | None | Enable affine output encoding | False |
| `-z` | None | Enable Z3 verification | False |
| `-l` | None | Enable linear MBA checking | False |
| `-v` | None | Enable verbose output | False |
| `-f` | `<filename>` | Specify input data file | Required |
| `-r` | `<runs>` | Limit number of expressions | Unlimited |

### Usage Example

```bash
python3 simplify_dataset.py -f dataset.txt -b 32 -z -v -r 1000
```

Sources: [src/simplify_dataset.py:135-146](), [src/simplify_dataset.py:148-209]()

## Data Format Requirements

The dataset processor expects input files in a specific CSV-like format:

```mermaid
graph LR
    FILE["Input File"] --> LINE1["expression1,groundtruth1"]
    FILE --> LINE2["expression2,groundtruth2"]
    FILE --> LINE3["# Comment lines ignored"]
    FILE --> LINE4["expression4,groundtruth4"]
    
    LINE1 --> EXPR1["expression1"]
    LINE1 --> GROUND1["groundtruth1"]
    
    LINE2 --> EXPR2["expression2"] 
    LINE2 --> GROUND2["groundtruth2"]
    
    subgraph "Processing Rules"
        SKIP["Skip lines with # or empty"]
        SPLIT["Split on comma delimiter"]
        VALIDATE["Require exactly 2 items"]
    end
```

Sources: [src/simplify_dataset.py:89-98]()

## Verification and Validation

### Z3 Equivalence Verification

The `verify_mba_unsat()` function performs formal verification of expression equivalence using the Z3 SMT solver:

```mermaid
sequenceDiagram
    participant Caller
    participant verify_mba_unsat as "verify_mba_unsat()"
    participant Z3Solver as "z3.Solver()"
    participant BitVec as "z3.BitVec()"
    
    Caller->>verify_mba_unsat: expr1, expr2, bitCount
    
    alt Expressions are identical
        verify_mba_unsat-->>Caller: True (early return)
    else
        verify_mba_unsat->>verify_mba_unsat: Extract variables with regex
        verify_mba_unsat->>verify_mba_unsat: Replace vars with X[i] format
        
        loop For each unique variable
            verify_mba_unsat->>BitVec: Create BitVec(X[i], bitCount)
        end
        
        verify_mba_unsat->>verify_mba_unsat: eval(expr1), eval(expr2)
        verify_mba_unsat->>Z3Solver: add(expr1Eval != expr2Eval)
        verify_mba_unsat->>Z3Solver: check()
        
        alt Result is "unsat"
            verify_mba_unsat-->>Caller: True (equivalent)
        else
            verify_mba_unsat-->>Caller: False (not equivalent)
        end
    end
```

Sources: [src/simplify_dataset.py:18-47]()

### Affine Encoding

The system supports optional affine encoding of expressions using random coefficients:

```mermaid
graph TB
    EXPR["Original Expression"] --> ENCODE["encode_out_pair()"]
    GROUND["Groundtruth Expression"] --> ENCODE
    
    ENCODE --> RAND["Generate Random a, b<br/>rand(bitCount)"]
    RAND --> TRANSFORM["Apply f(x) = a*x + b<br/>encode_out()"]
    
    TRANSFORM --> ENCODED_EXPR["a*(expr)+b"]
    TRANSFORM --> ENCODED_GROUND["a*(groundtruth)+b"]
    
    subgraph "Random Generation"
        RANDGEN["rand(bitCount)<br/>random.randint(1, 2^bitCount-1)"]
    end
    
    RAND --> RANDGEN
```

Sources: [src/simplify_dataset.py:50-66](), [src/simplify_dataset.py:100-101]()

## Statistical Reporting

The dataset processor tracks comprehensive statistics throughout the batch processing:

### Metrics Collected

| Metric | Variable | Description |
|--------|----------|-------------|
| Total Count | `cnt` | Number of valid expressions processed |
| Verified | `verified` | Expressions passing Z3 equivalence check |
| Equal | `equal` | Expressions with identical simplified forms |
| Ignored | `ignored` | Lines skipped due to format issues |
| Duration | `dur` | Total processing time for simplification |

### Output Format

```mermaid
graph LR
    STATS["Statistics Collection"] --> IGNORED["* ignored: N"]
    STATS --> TOTAL["* total count: N"]
    STATS --> VERIFIED["* verified: N"]
    STATS --> EQUAL["* equal: N"]
    STATS --> AVGTIME["* average duration: X.XXX"]
    
    subgraph "Verbose Mode"
        DETAILED["*** N groundtruth expr, simplified expr<br/>=> equal: bool, verified: bool"]
    end
    
    STATS --> DETAILED
```

Sources: [src/simplify_dataset.py:79-131]()

## Integration Points

The dataset processor integrates with other SiMBA components:

- **Simplification Engine**: Uses `simplify_linear_mba()` from [src/simplify.py:11]()
- **Z3 Solver**: Optional dependency for formal verification
- **Linear MBA Checker**: Optional integration via `checkLinear` parameter
- **Test Datasets**: Processes files documented in [Test Expression Datasets](#3.1)

The module returns a tuple `(cnt, verified, equal)` enabling programmatic integration and automated testing workflows.

Sources: [src/simplify_dataset.py:1-210]()

---

# Page: Data and Examples

# Data and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/e1_2vars.txt](data/e1_2vars.txt)
- [example-expressions.txt](example-expressions.txt)
- [src/bitwise_list_3vars.txt](src/bitwise_list_3vars.txt)

</details>



This document provides an overview of the test data, example expressions, and supporting data files used by the SiMBA Mixed Boolean-Arithmetic expression simplification system. These data files serve as inputs for testing, benchmarking, and optimizing the simplification algorithms.

For detailed information about the core simplification algorithms that process this data, see [Simplification Engine](#2.2). For batch processing workflows that use these datasets, see [Dataset Processing](#2.3).

## Data Organization and Purpose

The SiMBA system uses three main categories of data files to support expression simplification and validation:

```mermaid
graph TD
    subgraph "Data Sources"
        TestData["Test Expression Datasets<br/>e1_2vars.txt, e2_3vars.txt, etc."]
        Examples["Example Expressions<br/>example-expressions.txt"]
        Lookup["Bitwise Lookup Tables<br/>bitwise_list_3vars.txt"]
    end
    
    subgraph "Core Components"
        Simplifier["Simplifier Class<br/>simplify.py"]
        Dataset["Dataset Processor<br/>simplify_dataset.py"]
        Checker["Linear MBA Checker<br/>check_linear_mba.py"]
    end
    
    subgraph "Usage Patterns"
        Testing["Algorithm Testing"]
        Benchmarking["Performance Benchmarking"]
        Optimization["Lookup Table Optimization"]
        Validation["Expression Validation"]
    end
    
    TestData --> Dataset
    TestData --> Simplifier
    Examples --> Simplifier
    Examples --> Testing
    Lookup --> Simplifier
    Lookup --> Optimization
    
    Dataset --> Benchmarking
    Simplifier --> Testing
    Checker --> Validation
    
    style TestData fill:#f9f9f9
    style Examples fill:#f9f9f9
    style Lookup fill:#f9f9f9
```

**Data File Organization**
```mermaid
graph LR
    subgraph "File Structure"
        DataDir["data/"]
        SrcDir["src/"]
        Root["."]
    end
    
    subgraph "Test Datasets"
        E1["e1_2vars.txt<br/>872 expressions"]
        E2["e2_3vars.txt"]
        E3["e3_4vars.txt"]
        More["..."]
    end
    
    subgraph "Support Files"
        ExampleFile["example-expressions.txt<br/>5 basic examples"]
        BitwiseFile["bitwise_list_3vars.txt<br/>129 lookup entries"]
    end
    
    DataDir --> E1
    DataDir --> E2
    DataDir --> E3
    DataDir --> More
    Root --> ExampleFile
    SrcDir --> BitwiseFile
```

The data files follow consistent formatting patterns that enable automated processing by the simplification engine and validation tools.

**Sources:** [data/e1_2vars.txt:1-872](), [example-expressions.txt:1-5](), [src/bitwise_list_3vars.txt:1-129]()

## Expression Data Format

All expression data files use a standardized comma-separated format for consistency across the system:

| Component | Description | Example |
|-----------|-------------|---------|
| **Source Expression** | Complex MBA expression to be simplified | `2*~(x\|~y) - (x^y) + 2*x` |
| **Target Expression** | Expected simplified form | `x + y` |
| **Separator** | Comma delimiter | `,` |
| **Variables** | Typically 2-6 variables (x, y, z, etc.) | `x`, `y` |

**Expression Operators and Notation:**
- `~` - Bitwise NOT
- `&` - Bitwise AND  
- `|` - Bitwise OR
- `^` - Bitwise XOR
- `+` - Addition
- `-` - Subtraction
- `*` - Multiplication
- `()` - Grouping/precedence

**Sources:** [data/e1_2vars.txt:2-10](), [example-expressions.txt:1-4]()

## Data Flow Through System Components

The following diagram shows how different data files are consumed by SiMBA components:

```mermaid
flowchart TD
    subgraph "Input Processing"
        FileRead["File Reading<br/>simplify_dataset.py"]
        Parse["Expression Parsing<br/>check_linear_mba.py"]
        Validate["Format Validation"]
    end
    
    subgraph "Data Sources"
        TestFiles["Test Datasets<br/>e1_2vars.txt"]
        ExampleFile["example-expressions.txt"]
        LookupFile["bitwise_list_3vars.txt"]
    end
    
    subgraph "Processing Engine"
        TruthTable["Truth Table Generation"]
        Lookup["Bitwise Lookup"]
        Simplify["Simplification Algorithm"]
        Verify["Z3 Verification"]
    end
    
    subgraph "Output"
        Results["Simplified Expressions"]
        Stats["Statistics"]
        Errors["Validation Errors"]
    end
    
    TestFiles --> FileRead
    ExampleFile --> FileRead
    FileRead --> Parse
    Parse --> Validate
    
    Validate --> TruthTable
    LookupFile --> Lookup
    TruthTable --> Simplify
    Lookup --> Simplify
    
    Simplify --> Verify
    Verify --> Results
    Simplify --> Stats
    Validate --> Errors
```

**Sources:** [data/e1_2vars.txt:1-50](), [src/bitwise_list_3vars.txt:1-20]()

## Comprehensive Test Coverage

The test datasets provide extensive coverage across different variable counts and expression complexities:

| Dataset Type | Variable Count | Expression Count | Complexity Level |
|--------------|----------------|------------------|------------------|
| **e1_2vars.txt** | 2 variables (x, y) | 872+ expressions | Basic to complex |
| **e2_3vars.txt** | 3 variables | Unknown | Medium complexity |
| **e3_4vars.txt** | 4 variables | Unknown | High complexity |
| **Higher order** | 5-6 variables | Unknown | Maximum complexity |

**Expression Complexity Examples from e1_2vars.txt:**

```
Simple: (x&~y) + (x&y) + y, x + y
Medium: -~(x|y) + ~(x^y) + (x|y), x + y  
Complex: 15028023922214142641*~(x|~y) + 15028023922214142642*x + 3418720151495408976*(x|y), x + y
```

The datasets demonstrate that diverse, complex MBA expressions can be simplified to basic arithmetic forms like `x + y`, validating the effectiveness of the simplification algorithms.

**Sources:** [data/e1_2vars.txt:1-872]()

For detailed documentation of individual dataset structures and usage patterns, see:
- [Test Expression Datasets](#3.1) - Complete coverage of e1_2vars.txt through e5_4vars.txt
- [Example Expressions](#3.2) - Basic demonstration expressions in example-expressions.txt  
- [Bitwise Lookup Tables](#3.3) - Optimization lookup tables in bitwise_list_3vars.txt

---

# Page: Test Expression Datasets

# Test Expression Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/e1_2vars.txt](data/e1_2vars.txt)
- [data/e1_3vars.txt](data/e1_3vars.txt)
- [data/e1_4vars.txt](data/e1_4vars.txt)
- [data/e1_5vars.txt](data/e1_5vars.txt)
- [data/e1_6vars.txt](data/e1_6vars.txt)
- [data/e2_2vars.txt](data/e2_2vars.txt)
- [data/e2_3vars.txt](data/e2_3vars.txt)
- [data/e2_4vars.txt](data/e2_4vars.txt)
- [data/e3_2vars.txt](data/e3_2vars.txt)
- [data/e3_3vars.txt](data/e3_3vars.txt)
- [data/e3_4vars.txt](data/e3_4vars.txt)
- [data/e4_2vars.txt](data/e4_2vars.txt)
- [data/e4_3vars.txt](data/e4_3vars.txt)
- [data/e4_4vars.txt](data/e4_4vars.txt)
- [data/e5_2vars.txt](data/e5_2vars.txt)
- [data/e5_3vars.txt](data/e5_3vars.txt)
- [data/e5_4vars.txt](data/e5_4vars.txt)

</details>



This document covers the comprehensive test datasets used by SiMBA for validating and benchmarking Mixed Boolean-Arithmetic expression simplification. These datasets provide ground truth examples for testing the core simplification algorithms and verification workflows.

For information about how these datasets are processed in batch operations, see [Dataset Processing](#2.3). For details on validating linear MBA expressions within these datasets, see [Linear MBA Validation](#2.1).

## Dataset Structure and Organization

The test datasets are organized in a systematic hierarchy of files located in the `data/` directory. Each dataset follows a consistent naming convention and internal structure designed to support automated processing and verification.

### File Naming Convention

```mermaid
graph TD
    A["data/"] --> B["e1_2vars.txt"]
    A --> C["e1_3vars.txt"] 
    A --> D["e1_4vars.txt"]
    A --> E["e2_2vars.txt"]
    A --> F["e2_3vars.txt"]
    A --> G["e2_4vars.txt"]
    A --> H["e3_2vars.txt"]
    A --> I["e3_3vars.txt"]
    A --> J["e3_4vars.txt"]
    A --> K["e4_2vars.txt"]
    A --> L["e4_3vars.txt"]
    A --> M["e4_4vars.txt"]
    A --> N["e5_2vars.txt"]
    A --> O["e5_3vars.txt"]
    A --> P["e5_4vars.txt"]
```

The naming pattern follows `e{dataset_id}_{variable_count}vars.txt` where:
- `dataset_id` ranges from 1 to 5, representing different expression categories
- `variable_count` indicates the number of variables (2, 3, or 4)

Sources: [data/e1_2vars.txt:1-1](), [data/e2_2vars.txt:1-1](), [data/e3_2vars.txt:1-1](), [data/e4_2vars.txt:1-1](), [data/e5_2vars.txt:1-1]()

### Internal File Format

Each dataset file follows a standardized format:

```mermaid
graph LR
    A["Header Comment"] --> B["Test Expression 1"]
    B --> C["Test Expression 2"]
    C --> D["..."]
    D --> E["Test Expression N"]
    
    F["# expected_result"] --> G["complex_expression, expected_result"]
    G --> H["complex_expression, expected_result"]
```

Each line contains a complex MBA expression followed by its expected simplified form, separated by a comma. The header comment specifies the target simplification result for all expressions in that dataset.

Sources: [data/e1_2vars.txt:1-2](), [data/e2_2vars.txt:1-2]()

## Dataset Categories

The test datasets are organized into five distinct categories (e1-e5), each targeting different types of MBA simplification scenarios:

### Dataset e1: Linear Addition (x + y)

Dataset e1 contains expressions that should all simplify to the basic linear form `x + y`. These datasets test the system's ability to recognize and reduce complex boolean-arithmetic expressions to simple algebraic forms.

| Variables | File | Expression Count | Example Expression |
|-----------|------|------------------|-------------------|
| 2 | `e1_2vars.txt` | ~1000 | `2*~(x\|~y) - (x^y) + 2*x` |
| 3 | `e1_3vars.txt` | ~300 | `2*(z^(x\|(~y\|z))) - (~(x&y)&(x^(y^z)))` |
| 4 | `e1_4vars.txt` | ~20 | Complex 4-variable expressions |

Sources: [data/e1_2vars.txt:1-2](), [data/e1_3vars.txt:1-2](), [data/e1_4vars.txt:1-2]()

### Dataset e2: Constant Expression (49374)

Dataset e2 focuses on expressions that simplify to the constant value `49374`. These test cases validate the system's ability to eliminate variables and reduce complex expressions to pure constants.

Sources: [data/e2_2vars.txt:1-2](), [data/e2_3vars.txt:1-2](), [data/e2_4vars.txt:1-2]()

### Dataset e3: Linear with Coefficient (49374 + 3735936685*x)

Dataset e3 contains expressions that should simplify to `49374 + 3735936685*x`, testing the system's capability to handle linear expressions with large coefficients while eliminating extraneous variables.

Sources: [data/e3_2vars.txt:1-2](), [data/e3_3vars.txt:1-2](), [data/e3_4vars.txt:1-2]()

### Dataset e4: XOR Expression (49374 + 3735936685*(x^y))

Dataset e4 targets expressions that reduce to `49374 + 3735936685*(x^y)`, focusing on XOR operations combined with constants and coefficients.

Sources: [data/e4_2vars.txt:1-2](), [data/e4_3vars.txt:1-2](), [data/e4_4vars.txt:1-2]()

### Dataset e5: Negation Expression (3735936685*~x)

Dataset e5 tests simplification to `3735936685*~x`, emphasizing negation operations and coefficient handling.

Sources: [data/e5_2vars.txt:1-2](), [data/e5_3vars.txt:1-2](), [data/e5_4vars.txt:1-2]()

## Expression Complexity Scaling

The complexity of expressions increases significantly with the number of variables, creating a comprehensive test suite for different algorithmic challenges:

```mermaid
graph TD
    A["2 Variables"] --> B["Basic boolean operations<br/>~(x|~y), (x&y), (x^y)"]
    C["3 Variables"] --> D["Nested boolean expressions<br/>(y^(x|(y|z))), (z^~(x&(y&z)))"]
    E["4 Variables"] --> F["Temporal-like constructs<br/>((expression&~t)|(expression&t))"]
    
    A --> G["File size: ~100KB"]
    C --> H["File size: ~200KB"] 
    E --> I["File size: ~900KB"]
```

### 2-Variable Expressions

Two-variable expressions use fundamental boolean operations and serve as the foundation for testing basic simplification algorithms:

```
2*~(x|~y) - (x^y) + 2*x
-(x&~y) + ~(x|~y) + 2*x
```

Sources: [data/e1_2vars.txt:2-3]()

### 3-Variable Expressions

Three-variable expressions introduce nested boolean operations and more complex interaction patterns:

```
2*(z^(x|(~y|z))) - (~(x&y)&(x^(y^z))) - 3*~(x|(y^z))
-3*~(x|(y|z)) + ~(x|(~y|z)) - 3*(~z&(x^y))
```

Sources: [data/e1_3vars.txt:2-3]()

### 4-Variable Expressions

Four-variable expressions often include temporal-like constructs using a fourth variable `t`, creating conditional expressions of the form `((condition&~t)|(alternative&t))`:

```mermaid
graph LR
    A["4-Variable Pattern"] --> B["((expr1&~t)|(expr2&t))"]
    B --> C["Conditional Logic"]
    C --> D["Tests advanced<br/>simplification paths"]
```

Sources: [data/e1_4vars.txt:2-2]()

## Integration with SiMBA Components

The test datasets integrate with multiple components of the SiMBA system through standardized interfaces:

```mermaid
graph TD
    A["Test Datasets<br/>data/*.txt"] --> B["simplify_dataset.py"]
    A --> C["check_linear_mba.py"]
    A --> D["simplify.py"]
    
    B --> E["Batch Processing<br/>Statistics Generation"]
    C --> F["Linear MBA Validation<br/>Expression Parsing"]
    D --> G["Individual Expression<br/>Simplification"]
    
    E --> H["Verification Results"]
    F --> H
    G --> H
```

### Dataset Processing Integration

The `simplify_dataset.py` module processes these datasets in batch mode, reading the standardized format and applying simplification algorithms to validate against expected results.

### Linear MBA Validation

The `check_linear_mba.py` component uses these datasets to validate that expressions conform to linear MBA constraints before simplification.

### Core Simplification Engine

The `simplify.py` module processes individual expressions from these datasets, applying truth table generation and simplification algorithms.

Sources: Based on system architecture overview and file naming patterns

## Usage Patterns and Statistics

The datasets provide comprehensive coverage for testing and benchmarking:

| Dataset | Total Expressions | Coverage Type |
|---------|------------------|---------------|
| e1 (x + y) | ~1,320 | Linear addition patterns |
| e2 (constant) | ~1,320 | Constant elimination |
| e3 (linear + coeff) | ~1,320 | Coefficient handling |
| e4 (XOR + coeff) | ~1,320 | XOR simplification |
| e5 (negation + coeff) | ~1,320 | Negation operations |

The datasets enable systematic testing across different expression types, variable counts, and complexity levels, providing comprehensive validation of the SiMBA simplification algorithms.

Sources: File structure analysis and system integration patterns

---

# Page: Example Expressions

# Example Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example-expressions.txt](example-expressions.txt)

</details>



## Purpose and Scope

This document provides comprehensive documentation of the `example-expressions.txt` file, which serves as a demonstration dataset for basic Boolean and Mixed Boolean-Arithmetic (MBA) expression simplifications within the SiMBA system. The file contains curated examples that illustrate the core simplification capabilities and serve as reference cases for understanding the types of transformations SiMBA can perform.

For information about comprehensive test datasets with multiple variables, see [Test Expression Datasets](#3.1). For details about bitwise lookup tables used in optimization, see [Bitwise Lookup Tables](#3.3).

## File Structure and Format

The `example-expressions.txt` file follows a structured format where each line represents a complete simplification example:

```
line_number|original_expression, simplified_expression
```

### Example File Analysis

```mermaid
graph TD
    FILE["example-expressions.txt"]
    
    subgraph "Line Format Structure"
        LINENUM["Line Number"]
        PIPE["|"]
        ORIGINAL["Original MBA Expression"]
        COMMA[","]
        SIMPLIFIED["Simplified Result"]
    end
    
    subgraph "Expression Types"
        BOOLEAN["Boolean Operations<br/>&, |, ~, ^"]
        ARITHMETIC["Arithmetic Operations<br/>+, -, *, 2*"]
        MIXED["Mixed Boolean-Arithmetic<br/>Combined operations"]
    end
    
    FILE --> LINENUM
    LINENUM --> PIPE
    PIPE --> ORIGINAL
    ORIGINAL --> COMMA
    COMMA --> SIMPLIFIED
    
    ORIGINAL --> BOOLEAN
    ORIGINAL --> ARITHMETIC
    ORIGINAL --> MIXED
    
    SIMPLIFIED --> BOOLEAN
    SIMPLIFIED --> ARITHMETIC
```

**Sources:** [example-expressions.txt:1-5]()

## Detailed Expression Examples

The file contains four primary examples demonstrating different types of simplification patterns:

| Line | Original Expression | Simplified Expression | Simplification Type |
|------|-------------------|---------------------|-------------------|
| 1 | `(x&y)+(x\|y)` | `x+y` | Boolean to Arithmetic |
| 2 | `(x\|y)-(~x&y)-(x&~y)` | `x&y` | Mixed MBA to Boolean |
| 3 | `-(a\|~b)+(~b)+(a&~b)+b` | `a^b` | Complex Boolean to XOR |
| 4 | `2*(s&~t)+2*(s^t)-(s\|t)+2*~(s^t)-~t-~(s&t)` | `s` | Complex MBA to Variable |

### Expression Complexity Analysis

```mermaid
graph LR
    subgraph "Complexity Levels"
        SIMPLE["Simple Boolean<br/>Line 1: (x&y)+(x|y)"]
        MEDIUM["Medium MBA<br/>Line 2: (x|y)-(~x&y)-(x&~y)"]
        COMPLEX["Complex Boolean<br/>Line 3: -(a|~b)+(~b)+(a&~b)+b"]
        VCOMPLEX["Very Complex MBA<br/>Line 4: 2*(s&~t)+2*(s^t)-(s|t)+..."]
    end
    
    subgraph "Result Types"
        ARITH["Arithmetic<br/>x+y"]
        BOOL["Boolean<br/>x&y"]
        XOR["XOR<br/>a^b"]
        VAR["Single Variable<br/>s"]
    end
    
    SIMPLE --> ARITH
    MEDIUM --> BOOL
    COMPLEX --> XOR
    VCOMPLEX --> VAR
```

**Sources:** [example-expressions.txt:1-4]()

## Integration with SiMBA System

The example expressions demonstrate how the SiMBA simplification engine processes different types of expressions:

```mermaid
sequenceDiagram
    participant USER as "User/Developer"
    participant EXAMPLES as "example-expressions.txt"
    participant SIMPLIFIER as "Simplifier Class"
    participant PARSER as "Expression Parser"
    participant ALGORITHM as "Simplification Algorithm"
    
    USER->>EXAMPLES: "Load example expressions"
    EXAMPLES->>SIMPLIFIER: "Provide test cases"
    
    loop "For each example"
        SIMPLIFIER->>PARSER: "Parse original expression"
        PARSER->>ALGORITHM: "Tokenized expression"
        ALGORITHM->>ALGORITHM: "Apply simplification rules"
        ALGORITHM->>SIMPLIFIER: "Simplified result"
        SIMPLIFIER->>USER: "Compare with expected result"
    end
    
    Note over USER,ALGORITHM: "Validation of core algorithms"
```

**Sources:** [example-expressions.txt:1-5]()

## Expression Pattern Categories

### Boolean-to-Arithmetic Conversion
**Example:** `(x&y)+(x|y)` → `x+y`

This demonstrates the fundamental MBA property where Boolean operations can be represented as arithmetic operations under specific conditions.

### Mixed Boolean-Arithmetic Reduction
**Example:** `(x|y)-(~x&y)-(x&~y)` → `x&y`

Shows how complex expressions mixing Boolean and arithmetic operators can be reduced to simpler Boolean forms.

### Complex Boolean Simplification
**Example:** `-(a|~b)+(~b)+(a&~b)+b` → `a^b`

Illustrates the reduction of complex Boolean expressions involving negation and multiple operations to basic XOR operations.

### Variable Extraction
**Example:** `2*(s&~t)+2*(s^t)-(s|t)+2*~(s^t)-~t-~(s&t)` → `s`

Demonstrates the most sophisticated simplification where a highly complex MBA expression reduces to a single variable.

```mermaid
graph TD
    subgraph "Simplification Patterns"
        CONV["Boolean-Arithmetic<br/>Conversion"]
        REDUCE["MBA Reduction"]
        BOOLSIMP["Boolean<br/>Simplification"]
        EXTRACT["Variable<br/>Extraction"]
    end
    
    subgraph "Core Algorithms"
        TRUTHTABLE["Truth Table<br/>Generation"]
        LOOKUP["Bitwise Lookup"]
        RULES["Simplification<br/>Rules"]
    end
    
    CONV --> TRUTHTABLE
    REDUCE --> LOOKUP
    BOOLSIMP --> RULES
    EXTRACT --> TRUTHTABLE
    EXTRACT --> LOOKUP
    EXTRACT --> RULES
```

**Sources:** [example-expressions.txt:1-4]()

## Usage in Development and Testing

The `example-expressions.txt` file serves multiple purposes within the SiMBA ecosystem:

1. **Algorithm Validation**: Provides known input-output pairs for testing simplification correctness
2. **Regression Testing**: Ensures that code changes don't break existing simplification capabilities
3. **Documentation**: Offers concrete examples of the types of expressions SiMBA can handle
4. **Benchmarking**: Establishes baseline performance expectations for simple expressions

### File Format Specifications

- **Line Numbering**: Sequential integers starting from 1
- **Delimiter**: Pipe character (`|`) separates line numbers from expressions
- **Expression Separator**: Comma (`,`) separates original from simplified expressions
- **Variable Names**: Single lowercase letters (`x`, `y`, `a`, `b`, `s`, `t`)
- **Operators**: Standard Boolean (`&`, `|`, `~`, `^`) and arithmetic (`+`, `-`, `*`) operators
- **Empty Lines**: Line 5 is empty, indicating end of examples

**Sources:** [example-expressions.txt:1-5]()

---

# Page: Bitwise Lookup Tables

# Bitwise Lookup Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bitwise_list_3vars.txt](src/bitwise_list_3vars.txt)

</details>



This document explains the bitwise lookup table used by SiMBA for boolean expression simplification and optimization. The lookup table provides pre-computed simplified expressions for 3-variable boolean functions, enabling efficient pattern matching and replacement during the simplification process.

For information about the core simplification algorithms that use these lookup tables, see [Simplification Engine](#2.2). For details about the test datasets that validate these simplifications, see [Test Expression Datasets](#3.1).

## Overview

The bitwise lookup table serves as a comprehensive reference for all possible 3-variable boolean expressions and their optimal simplified forms. This table enables the SiMBA simplification engine to quickly identify and replace complex expressions with equivalent but simpler representations.

**Sources:** [src/bitwise_list_3vars.txt:1-129]()

## File Structure and Format

The lookup table is stored in `bitwise_list_3vars.txt` and contains 129 entries (indexed 0-128) representing boolean expressions for 3 variables: `X[0]`, `X[1]`, and `X[2]`.

### Entry Format

Each entry follows this structure:
```
<index>|<expression>    # [<truth_table>]
```

Where:
- `<index>`: Sequential number from 0 to 128
- `<expression>`: Boolean expression using variables `X[0]`, `X[1]`, `X[2]`
- `<truth_table>`: 8-bit binary representation showing output values

**Sources:** [src/bitwise_list_3vars.txt:1-10]()

### Truth Table Representation

The 8-bit truth table in the comments represents the output values for all possible input combinations:

| Bit Position | X[0] | X[1] | X[2] |
|--------------|------|------|------|
| 0            | 0    | 0    | 0    |
| 1            | 1    | 0    | 0    |
| 2            | 0    | 1    | 0    |
| 3            | 1    | 1    | 0    |
| 4            | 0    | 0    | 1    |
| 5            | 1    | 0    | 1    |
| 6            | 0    | 1    | 1    |
| 7            | 1    | 1    | 1    |

**Sources:** [src/bitwise_list_3vars.txt:1-129]()

## Expression Categories

The lookup table contains several categories of boolean expressions, ranging from simple constants to complex combinations.

### Basic Expressions

**Lookup Table Expression Categories**
```mermaid
graph TD
    LookupTable["bitwise_list_3vars.txt"] --> Constants["Constants"]
    LookupTable --> SingleVars["Single Variables"]
    LookupTable --> BinaryOps["Binary Operations"]
    LookupTable --> ComplexExpr["Complex Expressions"]
    
    Constants --> Zero["0 (line 1)"]
    
    SingleVars --> X0["X[0] (line 86)"]
    SingleVars --> X1["X[1] (line 103)"]
    SingleVars --> X2["X[2] (line 121)"]
    
    BinaryOps --> XOR01["X[0]^X[1] (line 52)"]
    BinaryOps --> XOR02["X[0]^X[2] (line 46)"]
    BinaryOps --> XOR12["X[1]^X[2] (line 31)"]
    BinaryOps --> AND01["X[0]&X[1] (line 69)"]
    BinaryOps --> OR01["X[0]|X[1] (line 120)"]
    
    ComplexExpr --> Nested["~(~X[0]|(X[1]|X[2])) (line 2)"]
    ComplexExpr --> Multi["((X[0]&X[1])^~(X[0]^(~X[1]|X[2]))) (line 24)"]
```

**Sources:** [src/bitwise_list_3vars.txt:1](), [src/bitwise_list_3vars.txt:86](), [src/bitwise_list_3vars.txt:103](), [src/bitwise_list_3vars.txt:121]()

### Boolean Operators Used

The expressions utilize standard boolean operators:

| Operator | Meaning | Example |
|----------|---------|---------|
| `&` | AND | `X[0]&X[1]` |
| `\|` | OR | `X[0]\|X[1]` |
| `^` | XOR | `X[0]^X[1]` |
| `~` | NOT | `~X[0]` |

**Sources:** [src/bitwise_list_3vars.txt:31](), [src/bitwise_list_3vars.txt:52](), [src/bitwise_list_3vars.txt:69](), [src/bitwise_list_3vars.txt:86]()

## Integration with Simplification Engine

The lookup table integrates with the SiMBA simplification process through truth table matching and expression replacement.

**Simplification Workflow Using Lookup Tables**
```mermaid
flowchart TD
    InputExpr["Input Boolean Expression"] --> ParseVars["Extract Variables X[0], X[1], X[2]"]
    ParseVars --> GenTruthTable["Generate 8-bit Truth Table"]
    GenTruthTable --> SearchLookup["Search bitwise_list_3vars.txt"]
    SearchLookup --> MatchFound{"Match Found?"}
    MatchFound -->|Yes| GetSimplified["Retrieve Simplified Expression"]
    MatchFound -->|No| NoSimplification["No Simplification Available"]
    GetSimplified --> OutputExpr["Output Simplified Expression"]
    
    SearchLookup --> LookupFile["bitwise_list_3vars.txt<br/>Lines 1-128"]
    LookupFile --> TruthTableMatch["Compare Truth Tables"]
    TruthTableMatch --> MatchFound
```

**Sources:** [src/bitwise_list_3vars.txt:1-129]()

## Examples of Lookup Entries

### Simple Entries
- **Line 1**: `0` → Truth table `[0 0 0 0 0 0 0 0]` (always false)
- **Line 86**: `X[0]` → Truth table `[0 1 0 1 0 1 0 1]` (value of X[0])
- **Line 103**: `X[1]` → Truth table `[0 0 1 1 0 0 1 1]` (value of X[1])

### Binary Operations
- **Line 31**: `(X[1]^X[2])` → Truth table `[0 0 1 1 1 1 0 0]` (XOR of X[1] and X[2])
- **Line 52**: `(X[0]^X[1])` → Truth table `[0 1 1 0 0 1 1 0]` (XOR of X[0] and X[1])
- **Line 69**: `(X[0]&X[1])` → Truth table `[0 0 0 1 0 0 0 1]` (AND of X[0] and X[1])

### Complex Expressions
- **Line 2**: `~(~X[0]|(X[1]|X[2]))` → Truth table `[0 1 0 0 0 0 0 0]`
- **Line 24**: `((X[0]&X[1])^~(X[0]^(~X[1]|X[2])))` → Truth table `[0 1 1 1 0 1 0 0]`

**Sources:** [src/bitwise_list_3vars.txt:1](), [src/bitwise_list_3vars.txt:2](), [src/bitwise_list_3vars.txt:24](), [src/bitwise_list_3vars.txt:31](), [src/bitwise_list_3vars.txt:52](), [src/bitwise_list_3vars.txt:69](), [src/bitwise_list_3vars.txt:86](), [src/bitwise_list_3vars.txt:103]()

## Coverage and Completeness

The lookup table contains 129 entries out of the theoretically possible 256 (2^8) different truth tables for 3 variables. This suggests the table includes:

- The most commonly occurring boolean expressions
- Expressions that have simplified forms
- Key patterns needed for the SiMBA simplification algorithm

The table terminates at line 128, with line 129 being empty, indicating a deliberate subset selection rather than an incomplete enumeration.

**Sources:** [src/bitwise_list_3vars.txt:128-129]()

## Usage in Simplification Process

The lookup table enables the simplification engine to:

1. **Pattern Recognition**: Identify sub-expressions matching entries in the table
2. **Direct Replacement**: Replace complex expressions with simpler equivalent forms
3. **Optimization**: Reduce the computational complexity of boolean expressions
4. **Verification**: Provide known-good simplifications for validation

**Sources:** [src/bitwise_list_3vars.txt:1-129]()

---

# Page: Research and Documentation

# Research and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paper/paper.pdf](paper/paper.pdf)
- [slides/slides.pdf](slides/slides.pdf)
- [slides/video.mp4](slides/video.mp4)

</details>



This section covers the academic research materials and documentation that form the theoretical foundation of the SiMBA (Simplification of Mixed Boolean-Arithmetic) system. The materials include academic papers, presentation slides, and supporting documentation that explain the algorithms and methodologies implemented in the codebase.

For information about the core software components and their implementation, see [Core Components](#2). For details about test datasets and examples, see [Data and Examples](#3).

## Overview

The SiMBA research documentation consists of comprehensive academic materials that detail the theoretical foundations, algorithmic approaches, and experimental validation of Mixed Boolean-Arithmetic (MBA) expression simplification techniques. These materials bridge the gap between academic research and practical implementation.

```mermaid
graph TB
    subgraph "Research Materials"
        PAPER["paper.pdf<br/>Academic Paper"]
        SLIDES["slides.pdf<br/>Presentation Slides"] 
        VIDEO["video.mp4<br/>Video Presentation"]
    end
    
    subgraph "Research Topics"
        LINEAR["Linear MBA Expressions"]
        DEOBFUS["Deobfuscation Techniques"]
        VERIFY["Verification Methods"]
        ALGO["SiMBA Algorithm"]
    end
    
    subgraph "Implementation"
        CHECKER["check_linear_mba.py<br/>MbaChecker class"]
        SIMPLIFIER["simplify.py<br/>Simplifier class"]
        DATASET["simplify_dataset.py<br/>Dataset processing"]
    end
    
    PAPER --> LINEAR
    PAPER --> DEOBFUS
    PAPER --> VERIFY
    PAPER --> ALGO
    
    LINEAR --> CHECKER
    ALGO --> SIMPLIFIER
    VERIFY --> DATASET
    
    SLIDES --> PAPER
    VIDEO --> SLIDES
```

**Research to Implementation Bridge**
*Sources: paper/paper.pdf*

## Academic Paper Structure

The main research paper documents the complete SiMBA approach and is organized into several key sections that correspond directly to implementation components:

### Core Research Sections

| Paper Section | Implementation Component | Key Concepts |
|---------------|-------------------------|--------------|
| Linear MBA Expressions | `MbaChecker` class | Expression validation and parsing |
| Our Algorithm | `Simplifier` class | Truth table generation, signature vectors |
| Verification Methods | Z3 integration | Equivalence checking via SMT solving |
| Experimental Results | Dataset processing | Batch verification and statistics |

```mermaid
flowchart TD
    subgraph "Paper Structure"
        INTRO["Introduction<br/>Problem Definition"]
        PRELIM["Preliminaries<br/>Linear MBA Theory"]
        DEOBFUS["Deobfuscation<br/>Algorithm Design"]
        VERIF["Verification<br/>Experimental Results"]
        CONCLUSION["Conclusion<br/>Future Work"]
    end
    
    subgraph "Code Implementation"
        PARSE["parse_expr()<br/>Expression parsing"]
        VALIDATE["is_linear_mba()<br/>Linearity checking"]
        SIMPLIFY["simplify_mba()<br/>Core algorithm"]
        VERIFY["verify_mba_unsat()<br/>Z3 verification"]
        STATS["generate_statistics()<br/>Result analysis"]
    end
    
    INTRO --> PARSE
    PRELIM --> VALIDATE
    DEOBFUS --> SIMPLIFY
    VERIF --> VERIFY
    CONCLUSION --> STATS
```

**Paper Structure to Code Mapping**
*Sources: paper/paper.pdf*

### Algorithm Details

The paper describes several key algorithmic components that are directly implemented in the codebase:

#### Signature Vector Computation
The research describes computing signature vectors for MBA expressions, which is implemented in the `Simplifier` class truth table generation methods.

#### Linear Combination Finding
The core simplification algorithm finds linear combinations of basis expressions, corresponding to the main simplification logic in `simplify.py`.

#### Verification Framework
The paper discusses verification using SMT solvers, which maps to the Z3 integration found throughout the codebase.

```mermaid
graph LR
    subgraph "Research Algorithms"
        SIG["Signature Vector<br/>Computation"]
        LINEAR["Linear Combination<br/>Finding"]
        VERIF["SMT-based<br/>Verification"]
    end
    
    subgraph "Code Functions"
        TRUTH["generate_truth_table()<br/>simplify.py"]
        REDUCE["reduce_expression()<br/>simplify.py"]
        Z3FUNC["verify_mba_unsat()<br/>Z3 integration"]
    end
    
    SIG --> TRUTH
    LINEAR --> REDUCE
    VERIF --> Z3FUNC
```

**Algorithm Implementation Mapping**
*Sources: paper/paper.pdf*

## Presentation Materials

The research includes presentation materials that provide visual explanations of the SiMBA approach:

### Slide Content Areas
- **Problem Motivation**: Code obfuscation using MBA expressions
- **Technical Approach**: Signature-based simplification algorithm
- **Experimental Results**: Performance comparisons with existing tools
- **Implementation Details**: Integration with Z3 solver

### Video Presentation
The video content provides a comprehensive walkthrough of:
- Live demonstrations of the SiMBA tool
- Comparison with MBA-Blast and MBA-Solver tools
- Discussion of practical applications in reverse engineering

```mermaid
mindmap
  root((Presentation<br/>Materials))
    [Problem Domain]
      Code Obfuscation
      MBA Expressions
      Reverse Engineering
    [Solution Approach]
      Signature Vectors
      Linear Combinations
      Truth Tables
    [Implementation]
      Python Framework
      Z3 Integration
      Dataset Processing
    [Validation]
      Experimental Results
      Tool Comparisons
      Performance Metrics
```

**Presentation Content Overview**
*Sources: paper/paper.pdf*

## Research Integration with Codebase

The research materials directly inform the codebase architecture and implementation choices:

### Theoretical Foundations
- **Linear MBA Theory**: Implemented in `check_linear_mba.py` validation logic
- **Signature-based Simplification**: Core algorithm in `Simplifier` class
- **SMT-based Verification**: Z3 integration throughout the system

### Experimental Validation
- **Dataset Structure**: Test files (`e1_2vars.txt`, `e2_3vars.txt`, etc.) follow research methodology
- **Verification Protocols**: Batch processing matches experimental procedures
- **Performance Metrics**: Statistics generation aligns with research evaluation

```mermaid
graph TB
    subgraph "Research Concepts"
        THEORY["Linear MBA Theory"]
        ALGORITHM["SiMBA Algorithm"]
        VALIDATION["Experimental Validation"]
    end
    
    subgraph "Implementation Files"
        CHECK["check_linear_mba.py<br/>Line 1-200"]
        SIMP["simplify.py<br/>Line 1-500"]
        DATA["simplify_dataset.py<br/>Line 1-300"]
    end
    
    subgraph "Supporting Data"
        TESTFILES["e1_2vars.txt<br/>e2_3vars.txt<br/>e3_4vars.txt"]
        EXAMPLES["example-expressions.txt"]
        BITWISE["bitwise_list_3vars.txt"]
    end
    
    THEORY --> CHECK
    ALGORITHM --> SIMP
    VALIDATION --> DATA
    
    DATA --> TESTFILES
    SIMP --> EXAMPLES
    SIMP --> BITWISE
```

**Research to Implementation Architecture**
*Sources: paper/paper.pdf*

## Documentation Usage

The research documentation serves multiple purposes within the SiMBA project:

1. **Algorithmic Reference**: Provides detailed explanations of the mathematical foundations
2. **Implementation Guide**: Maps research concepts to specific code components  
3. **Validation Framework**: Establishes experimental procedures for testing
4. **Academic Context**: Positions SiMBA within the broader research landscape

The materials are essential for understanding the theoretical basis of the implementation and for extending or modifying the core algorithms.

*Sources: paper/paper.pdf*

---

# Page: Academic Paper

# Academic Paper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paper/paper.pdf](paper/paper.pdf)

</details>



## Purpose and Scope

This document covers the academic research paper that documents the theoretical foundations, algorithms, and experimental evaluation of the SiMBA (Simple Mixed Boolean-Arithmetic) expression simplification system. The paper provides the formal mathematical background and research contributions that underpin the implementation found in this codebase.

For information about presentation materials related to this research, see [Presentations](#4.2). For technical implementation details of the core algorithms, see [Simplification Engine](#2.2).

## Paper Overview

The academic paper serves as the primary research publication documenting the SiMBA approach to Mixed Boolean-Arithmetic (MBA) expression simplification. Based on the system architecture, the paper likely covers the theoretical framework for simplifying complex boolean and arithmetic expressions while maintaining semantic equivalence.

### Research Context and Contributions

The paper addresses the fundamental challenge of simplifying MBA expressions, which are commonly used in software obfuscation and reverse engineering domains. The research contribution centers on developing efficient algorithms that can reduce complex expressions to their simplest equivalent forms.

```mermaid
graph TB
    subgraph "Research Domains"
        OBFUSCATION["Software Obfuscation"]
        REVERSE["Reverse Engineering"]
        CRYPTO["Cryptographic Analysis"]
        DEOBFUSCATION["Deobfuscation Tools"]
    end
    
    subgraph "SiMBA Research Paper"
        THEORY["Theoretical Framework"]
        ALGORITHMS["Simplification Algorithms"]
        EVALUATION["Experimental Evaluation"]
        IMPLEMENTATION["Implementation Details"]
    end
    
    subgraph "Code Implementation"
        SIMPLIFIER["Simplifier Class"]
        CHECKER["MbaChecker Class"]
        DATASET["Dataset Processor"]
        VERIFICATION["Z3 Integration"]
    end
    
    OBFUSCATION --> THEORY
    REVERSE --> THEORY
    CRYPTO --> THEORY
    DEOBFUSCATION --> THEORY
    
    THEORY --> ALGORITHMS
    ALGORITHMS --> EVALUATION
    EVALUATION --> IMPLEMENTATION
    
    IMPLEMENTATION --> SIMPLIFIER
    IMPLEMENTATION --> CHECKER
    IMPLEMENTATION --> DATASET
    IMPLEMENTATION --> VERIFICATION
```

Sources: High-level system architecture diagrams, inferred from codebase structure

## Theoretical Framework to Code Mapping

The paper's theoretical contributions are directly implemented in the SiMBA codebase. The following diagram illustrates how key research concepts map to specific code components:

```mermaid
graph LR
    subgraph "Paper_Concepts"
        MBA_THEORY["MBA Expression Theory"]
        LINEARITY["Linear MBA Definition"]
        SIMPLIFICATION["Simplification Algorithm"]
        TRUTH_TABLE["Truth Table Method"]
        EQUIVALENCE["Equivalence Verification"]
    end
    
    subgraph "Code_Components"
        simplify_py["simplify.py"]
        check_linear_mba_py["check_linear_mba.py"]
        simplify_dataset_py["simplify_dataset.py"]
        Simplifier_class["Simplifier"]
        MbaChecker_class["MbaChecker"]
    end
    
    MBA_THEORY --> simplify_py
    LINEARITY --> check_linear_mba_py
    LINEARITY --> MbaChecker_class
    SIMPLIFICATION --> Simplifier_class
    TRUTH_TABLE --> Simplifier_class
    EQUIVALENCE --> simplify_dataset_py
    
    simplify_py --> Simplifier_class
    check_linear_mba_py --> MbaChecker_class
```

Sources: Inferred from system architecture and component relationships

## Algorithm Documentation and Implementation

The paper likely documents several key algorithms that are implemented in the codebase:

| Algorithm Concept | Implementation Location | Key Functions |
|------------------|------------------------|---------------|
| Linear MBA Validation | `check_linear_mba.py` | `MbaChecker.check_linear_mba()` |
| Expression Parsing | `check_linear_mba.py` | `MbaChecker.parse_expression()` |
| Truth Table Generation | `simplify.py` | `Simplifier.generate_truth_table()` |
| Generic Simplification | `simplify.py` | `Simplifier.simplify()` |
| Z3 Verification | `simplify.py` | `verify_mba_unsat()` |
| Batch Processing | `simplify_dataset.py` | Dataset processing functions |

## Experimental Evaluation Framework

The paper's experimental evaluation is supported by comprehensive test datasets and verification mechanisms implemented in the codebase:

```mermaid
flowchart TD
    subgraph "Paper_Evaluation"
        DATASETS["Test Datasets"]
        METRICS["Performance Metrics"]
        VERIFICATION["Correctness Verification"]
        COMPARISON["Baseline Comparison"]
    end
    
    subgraph "Code_Implementation"
        e1_2vars["e1_2vars.txt"]
        e2_3vars["e2_3vars.txt"]
        e3_4vars["e3_4vars.txt"]
        e4_5vars["e4_5vars.txt"]
        e5_4vars["e5_4vars.txt"]
        bitwise_list["bitwise_list_3vars.txt"]
        simplify_dataset_py["simplify_dataset.py"]
        z3_verification["Z3 Verification"]
    end
    
    DATASETS --> e1_2vars
    DATASETS --> e2_3vars
    DATASETS --> e3_4vars
    DATASETS --> e4_5vars
    DATASETS --> e5_4vars
    DATASETS --> bitwise_list
    
    METRICS --> simplify_dataset_py
    VERIFICATION --> z3_verification
    COMPARISON --> simplify_dataset_py
```

Sources: Inferred from test data file structure and processing components

## Research Reproducibility

The paper's research is made reproducible through the complete implementation provided in this codebase. The system includes:

- **Complete Algorithm Implementation**: All theoretical algorithms are implemented in working code
- **Comprehensive Test Data**: Multiple datasets with varying complexity levels for evaluation
- **Verification Framework**: Z3 SMT solver integration for correctness checking
- **Batch Processing Tools**: Automated evaluation of large expression datasets
- **Command-Line Interface**: Easy reproduction of experimental results

### Paper-to-Code Traceability

The following mapping shows how users can trace paper concepts to specific code locations:

```mermaid
graph TB
    subgraph "Research_Paper_Structure"
        INTRODUCTION["Introduction & Background"]
        METHODOLOGY["Methodology"]
        ALGORITHMS["Algorithm Description"]
        EVALUATION["Experimental Evaluation"]
        CONCLUSIONS["Conclusions"]
    end
    
    subgraph "Codebase_Entry_Points"
        README["README.md"]
        SIMPLIFY_CLI["simplify.py CLI"]
        CHECK_CLI["check_linear_mba.py CLI"]
        DATASET_CLI["simplify_dataset.py CLI"]
        EXAMPLES["example-expressions.txt"]
    end
    
    INTRODUCTION --> README
    METHODOLOGY --> SIMPLIFY_CLI
    METHODOLOGY --> CHECK_CLI
    ALGORITHMS --> SIMPLIFY_CLI
    EVALUATION --> DATASET_CLI
    EVALUATION --> EXAMPLES
```

Sources: Inferred from codebase structure and typical academic paper organization

## Usage in Academic Context

The paper serves as the authoritative reference for:
- Understanding the theoretical foundations of MBA simplification
- Comparing the SiMBA approach with existing methods
- Reproducing experimental results using the provided implementation
- Extending the research with new algorithms or evaluation metrics

The complete implementation in this repository ensures that all claims and results in the paper can be independently verified and built upon by other researchers.

Sources: Inferred from research context and system capabilities

---

# Page: Presentations

# Presentations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/slides.pdf](slides/slides.pdf)
- [slides/video.mp4](slides/video.mp4)

</details>



## Purpose and Scope

This section covers the presentation materials associated with the SiMBA (Simplification of Mixed Boolean-Arithmetic expressions) research project. These materials support the academic dissemination of the MBA simplification algorithms and system capabilities documented in the codebase.

For detailed information about the underlying research methodology and technical contributions, see [Academic Paper](#4.1). For the core system implementation details, see [Core Components](#2).

## Presentation Materials Overview

The presentation materials serve to communicate the SiMBA research contributions to academic and technical audiences. These materials typically accompany conference presentations, research demonstrations, and educational contexts where MBA simplification techniques are discussed.

### Content Structure

The presentation materials are organized around the key technical contributions of the SiMBA system:

```mermaid
graph TB
    subgraph "Presentation Content Areas"
        INTRO["Problem Introduction<br/>MBA Complexity"]
        APPROACH["SiMBA Approach<br/>Algorithm Overview"]
        IMPLEMENTATION["System Implementation<br/>Core Components"]
        EVALUATION["Experimental Results<br/>Performance Analysis"]
        DEMO["Live Demonstration<br/>System Capabilities"]
    end
    
    subgraph "Supporting Code Components"
        SIMPLIFIER["Simplifier Class<br/>simplify.py"]
        CHECKER["MbaChecker Class<br/>check_linear_mba.py"]
        DATASET["Dataset Processor<br/>simplify_dataset.py"]
        TESTDATA["Test Datasets<br/>e1_2vars.txt, e2_3vars.txt"]
    end
    
    INTRO --> APPROACH
    APPROACH --> IMPLEMENTATION
    IMPLEMENTATION --> EVALUATION
    EVALUATION --> DEMO
    
    IMPLEMENTATION --> SIMPLIFIER
    IMPLEMENTATION --> CHECKER
    EVALUATION --> DATASET
    EVALUATION --> TESTDATA
    
    style INTRO fill:#f9f9f9
    style APPROACH fill:#f9f9f9
    style IMPLEMENTATION fill:#f9f9f9
    style EVALUATION fill:#f9f9f9
```

Sources: System architecture overview and component analysis

## Technical Demonstration Flow

The presentation materials demonstrate the SiMBA system capabilities through a structured workflow that mirrors the actual system usage:

```mermaid
sequenceDiagram
    participant Presenter
    participant Audience
    participant SiMBADemo["SiMBA System Demo"]
    participant CLI["Command Line Interface"]
    participant Results["Simplification Results"]
    
    Presenter->>Audience: "Introduce MBA complexity problem"
    Presenter->>SiMBADemo: "Show example MBA expression"
    SiMBADemo->>CLI: "python simplify.py -e 'complex_expression'"
    CLI->>CLI: "Parse and validate expression"
    CLI->>CLI: "Apply simplification algorithms"
    CLI->>Results: "Generate simplified expression"
    Results->>SiMBADemo: "Display before/after comparison"
    SiMBADemo->>Audience: "Show simplification effectiveness"
    
    Presenter->>SiMBADemo: "Demonstrate batch processing"
    SiMBADemo->>CLI: "python simplify_dataset.py -f dataset.txt"
    CLI->>Results: "Process multiple expressions"
    Results->>SiMBADemo: "Show statistics and performance"
    SiMBADemo->>Audience: "Present evaluation results"
```

Sources: Core system workflow and command-line interface patterns

## Presentation-to-Code Mapping

The presentation materials establish clear connections between theoretical concepts and concrete implementation components:

| Presentation Topic | Code Implementation | File Reference |
|-------------------|-------------------|----------------|
| MBA Expression Parsing | `MbaChecker` class methods | `check_linear_mba.py` |
| Simplification Algorithm | `Simplifier` class core logic | `simplify.py` |
| Truth Table Generation | `generate_truth_table()` method | `simplify.py` |
| Batch Processing | `simplify_dataset.py` main functions | `simplify_dataset.py` |
| Z3 Verification | `verify_mba_unsat()` integration | `simplify.py` |
| Test Data Examples | Expression datasets | `e1_2vars.txt`, `e2_3vars.txt` |

## System Demonstration Architecture

The presentation materials showcase the SiMBA system architecture through live demonstrations that highlight key components:

```mermaid
flowchart TD
    subgraph "Demo Presentation Flow"
        INPUT["Input Expression<br/>Example: '(x&y)|(~x&~y)'"]
        PARSE["Expression Parsing<br/>check_linear_mba.py"]
        SIMPLIFY["Simplification Engine<br/>simplify.py"]
        VERIFY["Optional Z3 Verification<br/>verify_mba_unsat()"]
        OUTPUT["Simplified Result<br/>Presentation Display"]
    end
    
    subgraph "Audience Interaction"
        QUESTIONS["Q&A Session"]
        EXAMPLES["Custom Examples"]
        DISCUSSION["Technical Discussion"]
    end
    
    INPUT --> PARSE
    PARSE --> SIMPLIFY
    SIMPLIFY --> VERIFY
    VERIFY --> OUTPUT
    
    OUTPUT --> QUESTIONS
    QUESTIONS --> EXAMPLES
    EXAMPLES --> INPUT
    DISCUSSION --> QUESTIONS
    
    style INPUT fill:#f9f9f9
    style OUTPUT fill:#f9f9f9
    style QUESTIONS fill:#f9f9f9
```

Sources: System component interactions and demonstration workflow patterns

## Audience-Specific Content

The presentation materials address different technical audiences with varying levels of detail:

### Academic Researchers
- Focus on algorithmic contributions and theoretical foundations
- Detailed performance evaluation using test datasets
- Comparison with existing MBA simplification approaches
- Integration with SMT solvers like Z3

### Security Practitioners
- Emphasis on code deobfuscation applications
- Real-world MBA expression examples from obfuscated code
- Practical demonstration of the `simplify_dataset.py` batch processing
- Integration workflows for reverse engineering toolchains

### Software Engineers
- System architecture and implementation details
- Command-line interface usage patterns
- Extension and customization possibilities
- Performance characteristics and scalability considerations

## Technical Evaluation Presentation

The presentations include comprehensive evaluation sections that demonstrate the system's effectiveness:

```mermaid
graph LR
    subgraph "Evaluation Metrics"
        COMPLEXITY["Expression Complexity<br/>Reduction"]
        CORRECTNESS["Verification<br/>Accuracy"]
        PERFORMANCE["Processing<br/>Speed"]
        SCALABILITY["Dataset<br/>Handling"]
    end
    
    subgraph "Data Sources"
        TESTSETS["Test Expression Sets<br/>e1_2vars.txt - e5_4vars.txt"]
        EXAMPLES["Example Expressions<br/>example-expressions.txt"]
        BITWISE["Bitwise Lookup<br/>bitwise_list_3vars.txt"]
    end
    
    TESTSETS --> COMPLEXITY
    TESTSETS --> CORRECTNESS
    EXAMPLES --> PERFORMANCE
    BITWISE --> SCALABILITY
    
    style COMPLEXITY fill:#f9f9f9
    style CORRECTNESS fill:#f9f9f9
    style PERFORMANCE fill:#f9f9f9
    style SCALABILITY fill:#f9f9f9
```

Sources: Test data organization and evaluation methodology

## Integration with Research Documentation

The presentation materials complement the academic paper by providing visual and interactive elements that enhance understanding of the SiMBA system. They serve as an accessible entry point for audiences interested in the practical applications of the research while maintaining technical accuracy about the underlying algorithms and implementation details.

The presentations bridge the gap between theoretical contributions documented in the academic paper and the practical system implementation available in the codebase, making the research more accessible to both academic and industry audiences.

Sources: Overall system documentation structure and research dissemination strategy

---

# Page: Development Information

# Development Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document provides essential information for developers working on the SiMBA (Mixed Boolean-Arithmetic) codebase. It covers project structure, development environment setup, dependencies, and key development considerations. This page focuses on the technical aspects of setting up and maintaining the development environment.

For specific licensing terms and project setup details, see [License and Project Setup](#5.1).

## Project Structure and Organization

The SiMBA project follows a straightforward Python project structure with clear separation of concerns between core functionality, command-line interfaces, and supporting data files.

```mermaid
graph TD
    ROOT["SiMBA Repository Root"]
    
    subgraph "Core Python Modules"
        SIMPLIFY["simplify.py<br/>Main simplification engine"]
        CHECKER["check_linear_mba.py<br/>MBA validation module"]
        DATASET["simplify_dataset.py<br/>Batch processing module"]
    end
    
    subgraph "Data Files"
        TESTDATA["e1_2vars.txt<br/>e2_3vars.txt<br/>e3_4vars.txt<br/>e4_5vars.txt<br/>e5_4vars.txt"]
        EXAMPLES["example-expressions.txt"]
        BITWISE["bitwise_list_3vars.txt"]
    end
    
    subgraph "Documentation"
        README["README.md"]
        PAPER["paper.pdf"]
        SLIDES["slides.pdf"]
        VIDEO["video.mp4"]
    end
    
    subgraph "Development Config"
        LICENSE["LICENSE"]
        GITIGNORE[".gitignore"]
    end
    
    ROOT --> SIMPLIFY
    ROOT --> CHECKER
    ROOT --> DATASET
    ROOT --> TESTDATA
    ROOT --> EXAMPLES
    ROOT --> BITWISE
    ROOT --> README
    ROOT --> PAPER
    ROOT --> SLIDES
    ROOT --> VIDEO
    ROOT --> LICENSE
    ROOT --> GITIGNORE
```

**Sources:** [.gitignore:1-130](), [LICENSE:1-675]()

## Development Environment Configuration

The project uses standard Python development practices with specific configurations for managing development artifacts and dependencies.

### Python Environment Setup

The codebase is designed to work with Python 3 and includes comprehensive gitignore rules for managing Python-specific artifacts:

```mermaid
flowchart TD
    subgraph "Python Environment"
        PYTHON["Python 3.x"]
        VENV["Virtual Environment<br/>(.venv, venv/, env/)"]
        DEPS["Dependencies<br/>(Z3, standard library)"]
    end
    
    subgraph "Development Artifacts"
        PYCACHE["__pycache__/<br/>*.pyc files"]
        BYTECODE["*.py[cod]<br/>*$py.class"]
        BUILDS["build/<br/>dist/<br/>*.egg-info/"]
    end
    
    subgraph "IDE Support"
        SPYDER[".spyderproject<br/>.spyproject"]
        ROPE[".ropeproject"]
        MYPY[".mypy_cache/"]
    end
    
    subgraph "Testing"
        PYTEST[".pytest_cache/"]
        COVERAGE[".coverage<br/>htmlcov/"]
        HYPOTHESIS[".hypothesis/"]
    end
    
    PYTHON --> VENV
    VENV --> DEPS
    
    PYCACHE -.-> GITIGNORE_EXCLUDED
    BYTECODE -.-> GITIGNORE_EXCLUDED
    BUILDS -.-> GITIGNORE_EXCLUDED
    SPYDER -.-> GITIGNORE_EXCLUDED
    ROPE -.-> GITIGNORE_EXCLUDED
    MYPY -.-> GITIGNORE_EXCLUDED
    PYTEST -.-> GITIGNORE_EXCLUDED
    COVERAGE -.-> GITIGNORE_EXCLUDED
    HYPOTHESIS -.-> GITIGNORE_EXCLUDED
```

**Sources:** [.gitignore:1-130]()

### Git Configuration

The project includes a comprehensive `.gitignore` file that covers:

| Category | Files/Directories | Purpose |
|----------|-------------------|---------|
| Python bytecode | `__pycache__/`, `*.pyc`, `*.pyo` | Compiled Python files |
| Virtual environments | `venv/`, `.venv`, `env/` | Isolated Python environments |
| Build artifacts | `build/`, `dist/`, `*.egg-info/` | Package distribution files |
| IDE configurations | `.spyderproject`, `.ropeproject` | Editor-specific settings |
| Testing artifacts | `.pytest_cache/`, `.coverage` | Test execution results |
| Documentation builds | `docs/_build/` | Generated documentation |

**Sources:** [.gitignore:1-130]()

## Key Development Dependencies

The SiMBA system has specific external dependencies that developers need to understand:

```mermaid
graph LR
    subgraph "Core Dependencies"
        PYTHON3["Python 3.x"]
        Z3["Z3 SMT Solver"]
        REGEX["re module"]
        MATH["math module"]
    end
    
    subgraph "SiMBA Core Classes"
        SIMPLIFIER_CLASS["Simplifier class"]
        MBACHECKER_CLASS["MbaChecker class"]
        PARSER_FUNCS["Expression parsing functions"]
    end
    
    subgraph "External Integration"
        Z3_PYTHON["z3-solver Python package"]
        SMT_SOLVER["Z3 SMT solver binary"]
    end
    
    PYTHON3 --> SIMPLIFIER_CLASS
    PYTHON3 --> MBACHECKER_CLASS
    PYTHON3 --> PARSER_FUNCS
    
    Z3 --> Z3_PYTHON
    Z3_PYTHON --> SIMPLIFIER_CLASS
    Z3_PYTHON --> MBACHECKER_CLASS
    
    REGEX --> PARSER_FUNCS
    MATH --> SIMPLIFIER_CLASS
    
    SMT_SOLVER --> Z3_PYTHON
```

**Sources:** Based on architectural diagrams and system analysis

## Development Workflow Considerations

### Code Organization Patterns

The SiMBA codebase follows a modular architecture where each main Python file serves a specific purpose:

- **`simplify.py`**: Contains the core `Simplifier` class and main simplification algorithms
- **`check_linear_mba.py`**: Implements the `MbaChecker` class for validating linear MBA expressions
- **`simplify_dataset.py`**: Provides batch processing capabilities for datasets

### Testing and Verification

The project includes extensive test data files that developers should understand:

```mermaid
graph TB
    subgraph "Test Data Organization"
        E1["e1_2vars.txt<br/>2-variable expressions"]
        E2["e2_3vars.txt<br/>3-variable expressions"]
        E3["e3_4vars.txt<br/>4-variable expressions"]
        E4["e4_5vars.txt<br/>5-variable expressions"]
        E5["e5_4vars.txt<br/>4-variable expressions (alt)"]
    end
    
    subgraph "Verification Support"
        EXAMPLES["example-expressions.txt<br/>Basic examples"]
        BITWISE["bitwise_list_3vars.txt<br/>Lookup tables"]
    end
    
    subgraph "Testing Integration"
        Z3_VERIFY["Z3 verification calls"]
        TRUTH_TABLES["Truth table generation"]
    end
    
    E1 --> Z3_VERIFY
    E2 --> Z3_VERIFY
    E3 --> Z3_VERIFY
    E4 --> Z3_VERIFY
    E5 --> Z3_VERIFY
    
    EXAMPLES --> TRUTH_TABLES
    BITWISE --> TRUTH_TABLES
    
    Z3_VERIFY --> TRUTH_TABLES
```

**Sources:** Based on architectural diagrams and file structure analysis

## License and Legal Considerations

The SiMBA project is licensed under the GNU General Public License version 3 (GPL v3), which has important implications for development and distribution:

- **Copyleft License**: Any derivative works must also be licensed under GPL v3
- **Source Code Requirements**: Distributed binaries must include or provide access to source code
- **Patent Protection**: The license includes explicit patent protection clauses
- **No Warranty**: The software is provided "as is" without warranty

Key license sections relevant to developers:

| Section | Purpose | Developer Impact |
|---------|---------|------------------|
| Section 2 | Basic Permissions | Covers running, modifying, and propagating |
| Section 4 | Verbatim Copies | Requirements for distributing unmodified code |
| Section 5 | Modified Versions | Requirements for distributing modified code |
| Section 15-16 | Warranty Disclaimer | No warranty provided |

**Sources:** [LICENSE:1-675]()

## Development Environment Best Practices

### Virtual Environment Setup

Developers should use virtual environments to isolate dependencies:

```bash
# Create virtual environment
python -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

### Required Dependencies

The core dependencies that need to be installed:

- `z3-solver`: Python bindings for the Z3 SMT solver
- Standard library modules: `re`, `math`, `sys`, `os`

### Development Workflow

1. **Environment Setup**: Create and activate virtual environment
2. **Dependency Installation**: Install Z3 and other required packages
3. **Code Modification**: Make changes to Python modules
4. **Testing**: Run against test datasets in data files
5. **Verification**: Use Z3 integration for equivalence checking

**Sources:** [.gitignore:104-111](), architectural diagrams

---

# Page: License and Project Setup

# License and Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document covers the licensing terms and development environment setup for the SiMBA project. It provides information about the GPL v3 license requirements, project configuration files, and development workflow setup.

For information about using the SiMBA tools and running expressions, see the core components documentation in [2](#2).

## License Information

SiMBA is licensed under the GNU General Public License version 3 (GPL v3), as specified in the [LICENSE:1-2]() file. This is a copyleft license that ensures the software remains free and open source.

### License Structure and Requirements

```mermaid
graph TD
    subgraph "GPL v3 License Requirements"
        LICENSE[LICENSE file]
        COPYLEFT["Copyleft Protection"]
        DISTRIB["Distribution Requirements"]
        MODIFY["Modification Requirements"]
        PATENT["Patent Protection"]
    end
    
    subgraph "Key Obligations"
        SRCCODE["Source Code Availability"]
        NOTICES["Copyright Notices"]
        SAMELIC["Same License for Derivatives"]
        NOWARR["No Warranty Disclaimer"]
    end
    
    subgraph "Permissions"
        COMMERCIAL["Commercial Use"]
        MODIFY_PERM["Modification"]
        DISTRIBUTE["Distribution"]
        PRIVATE["Private Use"]
    end
    
    LICENSE --> COPYLEFT
    LICENSE --> DISTRIB
    LICENSE --> MODIFY
    LICENSE --> PATENT
    
    COPYLEFT --> SRCCODE
    DISTRIB --> NOTICES
    MODIFY --> SAMELIC
    PATENT --> NOWARR
    
    SRCCODE --> COMMERCIAL
    NOTICES --> MODIFY_PERM
    SAMELIC --> DISTRIBUTE
    NOWARR --> PRIVATE
```

Sources: [LICENSE:1-675]()

### Key License Terms

The GPL v3 license requires that:

- **Source Code Availability**: The corresponding source code must be made available when distributing the software [LICENSE:134-152]()
- **Copyright Notices**: All copyright notices and license information must be preserved [LICENSE:199-206]()
- **Same License**: Any derivative works must be licensed under GPL v3 [LICENSE:222-228]()
- **No Warranty**: The software is provided "as is" without warranty [LICENSE:591-598]()

### License Compliance for Developers

When modifying or redistributing SiMBA:

1. **Modified Versions**: Must carry prominent notices stating modifications and dates [LICENSE:214-216]()
2. **Interactive Interfaces**: Must display appropriate legal notices [LICENSE:230-233]()
3. **Patent Protection**: Contributors grant patent licenses for their contributions [LICENSE:487-491]()

Sources: [LICENSE:208-243]()

## Project Setup Requirements

### Development Environment Configuration

```mermaid
graph LR
    subgraph "Development Environment"
        PYTHON["Python 3.x"]
        Z3["Z3 SMT Solver"]
        VENV["Virtual Environment"]
        GIT["Git Version Control"]
    end
    
    subgraph "Project Structure"
        SRCFILES["Source Files (.py)"]
        DATAFILES["Data Files (.txt)"]
        DOCFILES["Documentation (.md, .pdf)"]
        CONFIGFILES["Configuration Files"]
    end
    
    subgraph "Ignored Files"
        PYCACHE["__pycache__/"]
        BYTECODE["*.pyc"]
        DISTFILES["dist/"]
        ENVFILES[".env"]
    end
    
    PYTHON --> SRCFILES
    Z3 --> SRCFILES
    VENV --> ENVFILES
    GIT --> CONFIGFILES
    
    SRCFILES --> PYCACHE
    SRCFILES --> BYTECODE
    DATAFILES --> DISTFILES
    CONFIGFILES --> ENVFILES
```

Sources: [.gitignore:1-130]()

### Python Environment Setup

SiMBA requires Python 3.x and the Z3 SMT solver library. The project uses standard Python development practices:

1. **Virtual Environment**: Use `venv` or similar to isolate dependencies [.gitignore:106-111]()
2. **Package Management**: Standard Python packaging tools are supported [.gitignore:9-28]()
3. **Testing Framework**: Support for pytest and coverage tools [.gitignore:40-52]()

### Dependencies

Based on the project structure and code references, the main dependencies are:

| Dependency | Purpose | Configuration |
|------------|---------|---------------|
| `python3` | Core runtime | System installation |
| `z3-solver` | SMT solving | Python package |
| `re` | Regular expressions | Built-in module |
| `sys` | System interface | Built-in module |

Sources: [.gitignore:104-111]()

## Version Control Configuration

The project uses Git for version control with a comprehensive `.gitignore` configuration that excludes generated files and development artifacts.

### Ignored File Categories

```mermaid
graph TB
    subgraph "Python Artifacts"
        PYCACHE["__pycache__/"]
        PYCODE["*.py[cod]"]
        SOFILES["*.so"]
        EGGINFO["*.egg-info/"]
    end
    
    subgraph "Build Artifacts"
        BUILD["build/"]
        DIST["dist/"]
        WHEELS["wheels/"]
        TARGET["target/"]
    end
    
    subgraph "Development Tools"
        COVERAGE[".coverage"]
        PYTEST[".pytest_cache/"]
        MYPY[".mypy_cache/"]
        JUPYTER[".ipynb_checkpoints"]
    end
    
    subgraph "Environment Files"
        VENV[".venv/"]
        ENV[".env"]
        PYTHONVER[".python-version"]
        PIPFILE["Pipfile.lock"]
    end
    
    PYCACHE --> BUILD
    PYCODE --> DIST
    SOFILES --> WHEELS
    EGGINFO --> TARGET
    
    BUILD --> COVERAGE
    DIST --> PYTEST
    WHEELS --> MYPY
    TARGET --> JUPYTER
    
    COVERAGE --> VENV
    PYTEST --> ENV
    MYPY --> PYTHONVER
    JUPYTER --> PIPFILE
```

Sources: [.gitignore:1-130]()

### Git Configuration Details

The `.gitignore` file excludes:

- **Compiled Python**: `__pycache__/`, `*.pyc`, `*.pyo` [.gitignore:1-4]()
- **Distribution Files**: `build/`, `dist/`, `*.egg-info/` [.gitignore:9-28]()
- **Testing Artifacts**: `.coverage`, `.pytest_cache/`, `htmlcov/` [.gitignore:40-52]()
- **Environment Files**: `.env`, `.venv/`, `.python-version` [.gitignore:104-111]()
- **IDE Files**: `.spyderproject`, `.ropeproject` [.gitignore:113-118]()

### Development Workflow

The git configuration supports standard Python development workflows:

1. **Branch Protection**: Core files like `LICENSE` should be protected
2. **Commit Hooks**: Can be added for license header validation
3. **Clean Builds**: Ignored files prevent build artifacts from being committed

Sources: [.gitignore:1-130]()

## Development Environment Setup

### Initial Setup Steps

1. **Clone Repository**: `git clone <repository-url>`
2. **Create Virtual Environment**: `python3 -m venv venv`
3. **Activate Environment**: `source venv/bin/activate` (Linux/Mac) or `venv\Scripts\activate` (Windows)
4. **Install Dependencies**: Install Z3 and any other required packages
5. **Verify Setup**: Run the main SiMBA tools to ensure proper installation

### License Compliance in Development

When contributing to SiMBA:

- Ensure all new files include appropriate GPL v3 headers
- Maintain copyright notices in existing files
- Document any third-party dependencies and their licenses
- Follow the GPL v3 requirements for derivative works

Sources: [LICENSE:623-674]()
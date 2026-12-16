<!-- source: DeepWiki mcp.deepwiki.com · repo DenuvoSoftwareSolutions/SiMBA · page 2 Core Components · fetched 2026-11-16 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo DenuvoSoftwareSolutions/SiMBA · page 3 Data and Examples · fetched 2026-11-16 -->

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


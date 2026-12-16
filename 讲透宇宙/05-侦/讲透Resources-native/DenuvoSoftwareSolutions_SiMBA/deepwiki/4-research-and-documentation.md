<!-- source: DeepWiki mcp.deepwiki.com · repo DenuvoSoftwareSolutions/SiMBA · page 4 Research and Documentation · fetched 2026-11-16 -->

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


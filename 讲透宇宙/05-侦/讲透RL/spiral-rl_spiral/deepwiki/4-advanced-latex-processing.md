<!-- source: DeepWiki mcp.deepwiki.com · repo spiral-rl/spiral · page 4 Advanced LaTeX Processing · fetched 2026-12-07 -->

# Advanced LaTeX Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4](evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/description.txt](evals/benchmarks/math-evaluation-harness/latex2sympy/description.txt)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py](evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/sandbox/linalg_equations.py](evals/benchmarks/math-evaluation-harness/latex2sympy/sandbox/linalg_equations.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical deep-dive into the LaTeX to SymPy conversion system implementation within the SPIRAL evaluation framework. The system serves as a critical component for mathematical expression evaluation, enabling the conversion of LaTeX mathematical notation into executable SymPy symbolic expressions.

For basic usage and system overview, see [LaTeX Processing System](#3.1.1). For testing methodologies and validation procedures, see [LaTeX System Testing](#3.1.2).

## Core Architecture Overview

The advanced LaTeX processing system is built around a sophisticated parser-converter architecture that transforms LaTeX mathematical expressions into SymPy symbolic representations through multiple processing stages.

### System Component Architecture

```mermaid
graph TB
    subgraph "Input Processing Layer"
        LaTeX["LaTeX Input String"]
        Preprocessor["latex2sympy() Preprocessor"]
        LaTeX --> Preprocessor
    end
    
    subgraph "ANTLR Parsing Layer"
        PSLexer["PSLexer Token Generator"]
        PSParser["PSParser AST Builder"]
        Grammar["PS.g4 Grammar Rules"]
        
        Preprocessor --> PSLexer
        PSLexer --> PSParser
        Grammar --> PSLexer
        Grammar --> PSParser
    end
    
    subgraph "AST Conversion Layer"
        RelationConverter["convert_relation()"]
        ExprConverter["convert_expr()"]
        MatrixConverter["convert_matrix()"]
        FuncConverter["convert_func()"]
        
        PSParser --> RelationConverter
        RelationConverter --> ExprConverter
        ExprConverter --> MatrixConverter
        ExprConverter --> FuncConverter
    end
    
    subgraph "SymPy Output Layer"
        SymPyExpr["SymPy Expression Objects"]
        VarianceManager["Global Variance Storage"]
        
        MatrixConverter --> SymPyExpr
        FuncConverter --> SymPyExpr
        SymPyExpr --> VarianceManager
    end
    
    subgraph "Error Handling"
        MathErrorListener["MathErrorListener"]
        PSParser --> MathErrorListener
    end
```

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:44-123]()

### Core Processing Pipeline

The conversion process follows a well-defined pipeline that handles preprocessing, parsing, and conversion phases:

```mermaid
flowchart TD
    Start["LaTeX String Input"] --> Preprocess["Preprocessing Stage"]
    
    subgraph "Preprocessing Operations"
        Preprocess --> FracNorm["Normalize Fraction Types"]
        FracNorm --> MatrixNorm["Normalize Matrix Notation"]
        MatrixNorm --> SymbolClean["Clean Special Symbols"]
        SymbolClean --> WhitespaceClean["Remove Whitespace/Formatting"]
    end
    
    WhitespaceClean --> Tokenize["ANTLR Tokenization"]
    Tokenize --> Parse["AST Generation"]
    Parse --> Convert["AST to SymPy Conversion"]
    
    subgraph "Conversion Dispatch"
        Convert --> RelationCheck{"Relation or Expression?"}
        RelationCheck -->|"Relation"| RelationConvert["convert_relation()"]
        RelationCheck -->|"Expression"| ExprConvert["convert_expr()"]
        RelationConvert --> SymPyOut["SymPy Expression"]
        ExprConvert --> SymPyOut
    end
    
    subgraph "Error Handling"
        Parse --> ErrorCheck{"Parse Error?"}
        ErrorCheck -->|"Yes"| ErrorHandler["MathErrorListener"]
        ErrorHandler --> Exception["Raise Exception"]
        ErrorCheck -->|"No"| Convert
    end
```

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:44-87](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:152-206]()

## ANTLR Grammar System

The LaTeX parsing system relies on a comprehensive ANTLR4 grammar that defines the syntax rules for mathematical expressions.

### Grammar Structure and Key Components

| Grammar Component | Purpose | Key Rules |
|-------------------|---------|-----------|
| `math` | Root parsing rule | `relation \| relation_list` |
| `relation` | Handles equations/inequalities | `IN \| ASSIGNMENT \| EQUAL \| LT \| LTE \| GT \| GTE \| UNEQUAL` |
| `expr` | Expression parsing | `additive` |
| `additive` | Addition/subtraction | `additive (ADD \| SUB) additive \| mp` |
| `mp` | Multiplication/division | `mp (MUL \| CMD_TIMES \| CMD_CDOT \| DIV \| CMD_DIV) mp` |
| `func` | Function calls | Complex function parsing with arguments |
| `matrix` | Matrix notation | `CMD_MATRIX_START ... CMD_MATRIX_END` |

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4:351-397]()

### Token Classification System

The grammar defines extensive token categories for mathematical notation:

```mermaid
graph TB
    subgraph "Arithmetic Tokens"
        ADD_TOKEN["ADD: '+'"]
        SUB_TOKEN["SUB: '-'"]
        MUL_TOKEN["MUL: '*'"]
        DIV_TOKEN["DIV: '/' | '\\over'"]
    end
    
    subgraph "Function Tokens"
        FUNC_SIN["FUNC_SIN: '\\sin'"]
        FUNC_COS["FUNC_COS: '\\cos'"]
        FUNC_LOG["FUNC_LOG: '\\log'"]
        FUNC_INT["FUNC_INT: '\\int'"]
        FUNC_LIM["FUNC_LIM: '\\lim'"]
    end
    
    subgraph "Matrix Tokens"
        CMD_MATRIX_START["CMD_MATRIX_START"]
        CMD_MATRIX_END["CMD_MATRIX_END"]
        MATRIX_DEL_COL["MATRIX_DEL_COL: '&'"]
        MATRIX_DEL_ROW["MATRIX_DEL_ROW: '\\\\'"]
    end
    
    subgraph "Symbol Tokens"
        GREEK_CMD["GREEK_CMD: Greek Letters"]
        OTHER_SYMBOL_CMD["OTHER_SYMBOL_CMD: Special Symbols"]
        LETTER_NO_E["LETTER_NO_E: [a-df-zA-DF-Z]"]
        NUMBER["NUMBER: Numeric Literals"]
    end
    
    subgraph "Grouping Tokens"
        L_PAREN["L_PAREN: '('"]
        R_PAREN["R_PAREN: ')'"]
        L_BRACE["L_BRACE: '{'"]
        R_BRACE["R_BRACE: '}'"]
    end
```

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4:10-48](), [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4:52-125]()

## LaTeX to SymPy Conversion Engine

The conversion engine transforms parsed AST nodes into SymPy symbolic expressions through specialized converter functions.

### Expression Conversion Architecture

```mermaid
graph TD
    subgraph "Primary Converters"
        convert_relation["convert_relation()"]
        convert_expr["convert_expr()"]
        convert_add["convert_add()"]
        convert_mp["convert_mp()"]
        convert_unary["convert_unary()"]
        convert_postfix["convert_postfix()"]
        convert_exp["convert_exp()"]
        convert_comp["convert_comp()"]
        convert_atom["convert_atom()"]
    end
    
    subgraph "Specialized Converters"
        convert_func["convert_func()"]
        convert_matrix["convert_matrix()"]
        convert_frac["convert_frac()"]
        convert_binom["convert_binom()"]
    end
    
    subgraph "Utility Functions"
        add_flat["add_flat()"]
        mul_flat["mul_flat()"]
        mat_add_flat["mat_add_flat()"]
        mat_mul_flat["mat_mul_flat()"]
    end
    
    convert_relation --> convert_expr
    convert_expr --> convert_add
    convert_add --> convert_mp
    convert_mp --> convert_unary
    convert_unary --> convert_postfix
    convert_postfix --> convert_exp
    convert_exp --> convert_comp
    convert_comp --> convert_atom
    
    convert_comp --> convert_func
    convert_comp --> convert_matrix
    convert_comp --> convert_frac
    convert_comp --> convert_binom
    
    convert_add --> add_flat
    convert_add --> mat_add_flat
    convert_mp --> mul_flat
    convert_mp --> mat_mul_flat
```

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:152-206](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:207-283]()

### Function Conversion System

The system handles complex function parsing with support for single and multi-argument functions:

| Function Category | Examples | Conversion Logic |
|------------------|----------|------------------|
| Trigonometric | `\sin`, `\cos`, `\tan` | `getattr(sympy.functions, name)(arg)` |
| Inverse Trigonometric | `\arcsin`, `\arccos` | Name normalization to `a + name[3:]` |
| Hyperbolic | `\sinh`, `\cosh`, `\tanh` | Direct SymPy function mapping |
| Logarithmic | `\log`, `\ln` | Base handling with subscripts |
| Calculus | `\int`, `\sum`, `\prod`, `\lim` | Specialized handlers |
| Matrix Operations | `\det`, `\operatorname{rank}` | Matrix method invocation |

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:846-1024]()

## Advanced Features Implementation

### Matrix Operations and Linear Algebra

The system provides comprehensive matrix operation support through specialized conversion logic:

```mermaid
graph TB
    subgraph "Matrix Construction"
        MatrixInput["LaTeX Matrix Input"]
        MatrixParser["Matrix Row/Column Parser"]
        MatrixBuilder["SymPy Matrix Builder"]
        
        MatrixInput --> MatrixParser
        MatrixParser --> MatrixBuilder
    end
    
    subgraph "Elementary Transformations"
        TransformParser["Elementary Transform Parser"]
        TransformScale["transform_scale()"]
        TransformSwap["transform_swap()"]
        TransformAssign["transform_assignment()"]
        
        MatrixBuilder --> TransformParser
        TransformParser --> TransformScale
        TransformParser --> TransformSwap
        TransformParser --> TransformAssign
    end
    
    subgraph "Matrix Operations"
        Determinant["Determinant Calculation"]
        Transpose["Transpose Operation"]
        Inverse["Matrix Inverse"]
        ElementaryOps["Elementary Row/Col Operations"]
        
        TransformScale --> ElementaryOps
        TransformSwap --> ElementaryOps
        TransformAssign --> ElementaryOps
        MatrixBuilder --> Determinant
        MatrixBuilder --> Transpose
        MatrixBuilder --> Inverse
    end
    
    subgraph "Advanced Matrix Functions"
        Eigenvalues["Eigenvalue Computation"]
        Eigenvectors["Eigenvector Computation"]
        SVD["Singular Value Decomposition"]
        RREF["Reduced Row Echelon Form"]
        
        ElementaryOps --> Eigenvalues
        ElementaryOps --> Eigenvectors
        ElementaryOps --> SVD
        ElementaryOps --> RREF
    end
```

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:213-283](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:285-314]()

### Calculus Operations

The system handles complex calculus operations including derivatives, integrals, limits, and series:

| Operation | LaTeX Syntax | Implementation |
|-----------|-------------|----------------|
| Derivatives | `\frac{d}{dx}`, `\frac{\partial}{\partial x}` | `sympy.Derivative()` with variable detection |
| Integrals | `\int f(x) dx`, `\int_a^b f(x) dx` | `sympy.Integral()` with bounds |
| Limits | `\lim_{x \to a} f(x)` | `sympy.Limit()` with direction |
| Summations | `\sum_{i=1}^n f(i)` | `sympy.Sum()` with iteration bounds |
| Products | `\prod_{i=1}^n f(i)` | `sympy.Product()` with iteration bounds |

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:777-838](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:1033-1071]()

### Variable and Expression Management

The system maintains global state for variable assignments and expression evaluation:

```mermaid
graph LR
    subgraph "Variable Management"
        VarInput["Variable Assignment Input"]
        VarParser["Assignment Parser"]
        VarStorage["Global variances Dict"]
        VarAccess["var Dict Access"]
        
        VarInput --> VarParser
        VarParser --> VarStorage
        VarStorage --> VarAccess
    end
    
    subgraph "Expression Evaluation"
        ExprInput["Expression with Variables"]
        VarSubstitution["Variable Substitution"]
        SymPyEval["SymPy Evaluation"]
        Result["Final Result"]
        
        ExprInput --> VarSubstitution
        VarAccess --> VarSubstitution
        VarSubstitution --> SymPyEval
        SymPyEval --> Result
    end
    
    subgraph "Special Values"
        VariableValues["VARIABLE_VALUES Dict"]
        PercentHandling["Percentage Conversion"]
        ConstantValues["Mathematical Constants"]
        
        VariableValues --> VarSubstitution
        PercentHandling --> VarSubstitution
        ConstantValues --> VarSubstitution
    end
```

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:24-42](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:82-86]()

## Error Handling and Debugging

### Error Listener System

The system implements a comprehensive error handling mechanism through the `MathErrorListener` class:

```mermaid
graph TD
    subgraph "Error Detection"
        LexerError["Lexer Token Errors"]
        ParserError["Parser Syntax Errors"]
        ConversionError["Conversion Logic Errors"]
    end
    
    subgraph "Error Classification"
        MissingToken["Missing Token Errors"]
        NoViableAlternative["No Viable Alternative"]
        MismatchedToken["Mismatched Token"]
        UnknownError["Unknown Syntax Error"]
    end
    
    subgraph "Error Reporting"
        ErrorFormatter["Error Message Formatter"]
        SourceMarker["Source Position Marker"]
        ExceptionRaiser["Exception with Context"]
    end
    
    LexerError --> MissingToken
    ParserError --> NoViableAlternative
    ParserError --> MismatchedToken
    ConversionError --> UnknownError
    
    MissingToken --> ErrorFormatter
    NoViableAlternative --> ErrorFormatter
    MismatchedToken --> ErrorFormatter
    UnknownError --> ErrorFormatter
    
    ErrorFormatter --> SourceMarker
    SourceMarker --> ExceptionRaiser
```

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:126-149]()

### Debugging and Diagnostics

The system provides debugging capabilities through variable inspection and expression tracing:

| Debug Feature | Function | Purpose |
|---------------|----------|---------|
| Variable State | `variances` global dict | Track variable assignments |
| Variable Access | `var` global dict | String-based variable lookup |
| Expression Tracing | `latex2latex()` | Full conversion with simplification |
| Raw Conversion | `latex2sympy()` | Conversion without simplification |

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:1185-1196]()

## Performance Considerations

### Optimization Strategies

The system implements several performance optimizations for handling complex mathematical expressions:

1. **Lazy Evaluation**: Uses `evaluate=False` parameters to defer symbolic computation
2. **Flat Operations**: Implements `add_flat()` and `mul_flat()` for efficient expression trees
3. **Matrix Specialization**: Separate handling for matrix operations to avoid overhead
4. **Caching**: Global variable storage to avoid repeated parsing

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:316-366](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:353-395]()

### Memory Management

The system manages memory through careful handling of SymPy expression objects and global state cleanup mechanisms implemented in the `set_variances()` function for state reset.

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:35-42]()
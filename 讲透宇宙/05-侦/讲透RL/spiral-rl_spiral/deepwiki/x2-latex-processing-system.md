<!-- source: DeepWiki mcp.deepwiki.com · repo spiral-rl/spiral · extra page LaTeX Processing System · fetched 2026-12-07 -->

# LaTeX Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4](evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/README.md](evals/benchmarks/math-evaluation-harness/latex2sympy/README.md)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PS.interp](evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PS.interp)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PS.tokens](evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PS.tokens)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PSLexer.interp](evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PSLexer.interp)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PSLexer.tokens](evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PSLexer.tokens)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py](evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/sandbox/linalg_span.py](evals/benchmarks/math-evaluation-harness/latex2sympy/sandbox/linalg_span.py)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/sandbox/matrix.py](evals/benchmarks/math-evaluation-harness/latex2sympy/sandbox/matrix.py)

</details>



## Purpose and Scope

The LaTeX Processing System provides comprehensive parsing and conversion of LaTeX mathematical expressions into SymPy symbolic mathematics objects. This system enables the mathematical evaluation framework to process LaTeX-formatted mathematical content from various datasets and convert them into computable symbolic representations.

For information about testing this system, see [LaTeX System Testing](#3.1.2). For details about the broader mathematical evaluation pipeline that uses this system, see [Math Evaluation Pipeline](#3.1.4).

## System Architecture

The LaTeX processing system is built on a multi-stage pipeline that transforms raw LaTeX strings into SymPy mathematical objects through lexical analysis, parsing, and semantic conversion.

```mermaid
graph TD
    Input["LaTeX Input String"] --> Preprocessor["LaTeX Preprocessor"]
    Preprocessor --> Lexer["PSLexer (ANTLR Generated)"]
    Lexer --> Tokens["Token Stream"]
    Tokens --> Parser["PSParser (ANTLR Generated)"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> Converter["latex2sympy Converter"]
    Converter --> SymPy["SymPy Expression"]
    
    Grammar["PS.g4 Grammar"] --> ANTLR["ANTLR Generator"]
    ANTLR --> Lexer
    ANTLR --> Parser
    
    ErrorListener["MathErrorListener"] --> Lexer
    ErrorListener --> Parser
```

**System Architecture: LaTeX to SymPy Conversion Pipeline**

The system consists of several key components working together to provide robust LaTeX processing capabilities.

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:1-124](), [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4:1-50]()

## Parser Generation System

The core parsing infrastructure uses ANTLR (ANother Tool for Language Recognition) to generate lexical analyzers and parsers from a formal grammar specification.

```mermaid
graph LR
    PSG4["PS.g4<br/>Grammar Definition"] --> ANTLR["ANTLR 4<br/>Parser Generator"]
    ANTLR --> PSLexer["PSLexer.py<br/>Token Recognition"]
    ANTLR --> PSParser["PSParser.py<br/>Syntax Analysis"] 
    ANTLR --> Tokens["PS.tokens<br/>Token Definitions"]
    ANTLR --> Interp["PS.interp<br/>Parser Tables"]
    
    PSLexer --> Runtime["ANTLR Python Runtime"]
    PSParser --> Runtime
    Runtime --> latex2sympy["latex2sympy2.py<br/>Semantic Actions"]
```

**Parser Generation: From Grammar to Working Parser**

The grammar file `PS.g4` defines the complete syntax for supported LaTeX constructs, which ANTLR processes to generate efficient lexer and parser implementations.

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4:1-620](), [evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PSLexer.interp:1-197]()

## Core Conversion Pipeline

The `latex2sympy` function orchestrates the conversion process through several distinct phases:

| Phase | Component | Purpose |
|-------|-----------|---------|
| Preprocessing | `latex2sympy()` lines 44-86 | Normalize LaTeX input, handle variants |
| Lexical Analysis | `PSLexer` | Convert input to token stream |
| Parsing | `PSParser` | Build abstract syntax tree |
| Semantic Conversion | Converter functions | Transform AST to SymPy objects |
| Post-processing | Variable substitution | Apply variable values |

```mermaid
graph TD
    Start["latex2sympy(sympy_str, variable_values)"] --> Preprocess["LaTeX Preprocessing"]
    Preprocess --> Stream["InputStream(sympy)"]
    Stream --> Lexer["PSLexer(stream)"]
    Lexer --> Tokens["CommonTokenStream(lex)"]
    Tokens --> Parser["PSParser(tokens)"]
    Parser --> MathAST["parser.math()"]
    
    MathAST --> CheckList{"math.relation_list()"}
    CheckList -->|Yes| ListConvert["Convert relation list"]
    CheckList -->|No| SingleConvert["Convert single relation"]
    
    ListConvert --> Result["List of SymPy expressions"]
    SingleConvert --> Result
    
    ErrorListener["MathErrorListener"] --> Lexer
    ErrorListener --> Parser
```

**Conversion Pipeline: From LaTeX String to SymPy Objects**

The conversion process handles both single expressions and lists of mathematical relations, with comprehensive error reporting through the `MathErrorListener` class.

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:44-124](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:126-149]()

## Supported LaTeX Constructs

The system supports a comprehensive range of LaTeX mathematical notation through dedicated conversion functions:

### Basic Operations and Symbols

```mermaid
graph LR
    Arithmetic["Arithmetic<br/>+, -, *, /, ^"] --> BasicOps["convert_add()<br/>convert_mp()"]
    Functions["Functions<br/>sin, cos, log, etc."] --> FuncOps["convert_func()"]
    Symbols["Symbols<br/>Greek letters, variables"] --> AtomOps["convert_atom()"]
    Fractions["Fractions<br/>\\frac{a}{b}"] --> FracOps["convert_frac()"]
    
    BasicOps --> SymPy["SymPy.Add<br/>SymPy.Mul<br/>SymPy.Pow"]
    FuncOps --> SymPy
    AtomOps --> SymPy
    FracOps --> SymPy
```

**Basic LaTeX Constructs: Conversion Mapping**

### Advanced Mathematical Structures

| LaTeX Construct | Grammar Rule | Converter Function | SymPy Output |
|----------------|--------------|-------------------|--------------|
| `\frac{a}{b}` | `frac` | `convert_frac()` | `Mul(a, Pow(b, -1))` |
| `\binom{n}{k}` | `binom` | `convert_binom()` | `binomial(n, k)` |
| `\sqrt[n]{x}` | `func` | `convert_func()` | `Pow(x, Rational(1, n))` |
| `\int f dx` | `func` | `convert_func()` | `Integral(f, x)` |
| `\sum_{i=1}^n` | `func` | `convert_func()` | `Sum(expr, (i, 1, n))` |
| `\lim_{x \to a}` | `func` | `convert_func()` | `Limit(expr, x, a)` |

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:542-620](), [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4:542-620]()

## Matrix Processing System

The system provides sophisticated support for matrix operations and transformations:

```mermaid
graph TD
    MatrixInput["Matrix LaTeX Input"] --> MatrixType{"Matrix Type"}
    MatrixType -->|matrix| BasicMatrix["\\begin{matrix}...\\end{matrix}"]
    MatrixType -->|pmatrix| ParenMatrix["\\begin{pmatrix}...\\end{pmatrix}"]
    MatrixType -->|bmatrix| BracketMatrix["\\begin{bmatrix}...\\end{bmatrix}"]
    MatrixType -->|vmatrix| DetMatrix["\\begin{vmatrix}...\\end{vmatrix}"]
    
    BasicMatrix --> Converter["convert_matrix()"]
    ParenMatrix --> Converter
    BracketMatrix --> Converter
    DetMatrix --> DetConverter["convert_det()"]
    
    Converter --> Transform{"Matrix Transformations?"}
    Transform -->|Yes| ElemTransform["convert_elementary_transform()"]
    Transform -->|No| SymPyMatrix["SymPy.Matrix"]
    
    ElemTransform --> Operations["Row/Column Operations<br/>Scale, Swap, Add"]
    Operations --> SymPyMatrix
    
    DetConverter --> SymPyDet["SymPy Determinant"]
```

**Matrix Processing: LaTeX Matrix Types and Transformations**

### Elementary Matrix Operations

The system supports matrix elementary transformations using the `\xrightarrow` notation:

| Operation | LaTeX Syntax | Function | Description |
|-----------|-------------|----------|-------------|
| Row scaling | `\xrightarrow{kr_i}` | `elementary_row_op("n->kn")` | Multiply row i by scalar k |
| Row swap | `\xrightarrow{r_i \leftrightarrow r_j}` | `elementary_row_op("n<->m")` | Swap rows i and j |
| Row addition | `\xrightarrow{r_i + kr_j}` | `elementary_row_op("n->n+km")` | Add k times row j to row i |

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:213-282](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:285-313]()

## Variable Management and Assignment

The system includes sophisticated variable handling for mathematical expressions:

```mermaid
graph LR
    GlobalVars["Global Variables<br/>variances = {}<br/>var = {}"] --> VarOps["Variable Operations"]
    
    VarOps --> Assignment["Assignment<br/>x = value"]
    VarOps --> Substitution["Substitution<br/>expr.subs(var, val)"]
    VarOps --> Solving["Equation Solving<br/>sympy.solve()"]
    
    Assignment --> UpdateGlobal["Update variances dict"]
    Substitution --> ApplyValues["Apply VARIABLE_VALUES"]
    Solving --> MultiSolutions["Generate solution list"]
    
    UpdateGlobal --> SymPyExpr["SymPy Expression"]
    ApplyValues --> SymPyExpr
    MultiSolutions --> SymPyExpr
```

**Variable Management: Assignment and Substitution System**

The variable system supports:
- Global variable storage in `variances` dictionary
- Automatic equation solving for assignments
- Matrix symbol definitions with dimension specification
- Variable substitution in expressions

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:24-42](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:152-206]()

## Error Handling and Diagnostics

The system provides comprehensive error reporting through the `MathErrorListener` class:

```mermaid
graph TD
    ParseError["Parsing Error"] --> ErrorType{"Error Type"}
    ErrorType -->|missing| MissingToken["Missing Token Error"]
    ErrorType -->|no viable| NoViable["No Viable Alternative"]
    ErrorType -->|mismatched| Mismatched["Mismatched Input"]
    ErrorType -->|other| GenericError["Generic Syntax Error"]
    
    MissingToken --> FormatMsg["Format error message"]
    NoViable --> FormatMsg
    Mismatched --> ExpectedTokens["Extract expected tokens"]
    GenericError --> FormatMsg
    
    ExpectedTokens --> FormatMsg
    FormatMsg --> ErrorMarker["Generate position marker"]
    ErrorMarker --> Exception["Raise detailed exception"]
```

**Error Handling: Comprehensive Parse Error Reporting**

The error system provides:
- Precise error location with line and column information
- Context-aware error messages
- Expected token suggestions for syntax errors
- Source code highlighting at error position

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:126-149]()

## Function and Operator Support

The grammar defines extensive support for mathematical functions and operators:

| Category | LaTeX Commands | Grammar Rules |
|----------|----------------|---------------|
| Trigonometric | `\sin`, `\cos`, `\tan`, `\csc`, `\sec`, `\cot` | `func_normal_functions_single_arg` |
| Inverse Trig | `\arcsin`, `\arccos`, `\arctan` | `func_normal_functions_single_arg` |
| Hyperbolic | `\sinh`, `\cosh`, `\tanh` | `func_normal_functions_single_arg` |
| Logarithmic | `\log`, `\ln`, `\exp` | `func_normal_functions_single_arg` |
| Aggregation | `\max`, `\min`, `\gcd`, `\lcm` | `func_normal_functions_multi_arg` |
| Matrix Functions | `\det`, `rank`, `trace`, `nullspace` | `func_operator_names_single_arg` |

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4:554-578](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:618-750]()

## Usage Examples and Testing

The system includes comprehensive examples demonstrating various LaTeX constructs:

```mermaid
graph LR
    Examples["Usage Examples"] --> Basic["Basic Arithmetic<br/>sandbox/"]
    Examples --> Matrix["Matrix Operations<br/>matrix.py"]
    Examples --> LinAlg["Linear Algebra<br/>linalg_span.py"]
    
    Basic --> TestArith["x^3, fractions, derivatives"]
    Matrix --> TestMatrix["Matrix types, operations"]
    LinAlg --> TestVectors["Vector spaces, spans"]
    
    TestArith --> Validation["Result Validation"]
    TestMatrix --> Validation
    TestVectors --> Validation
```

**Testing Framework: Example Coverage and Validation**

The sandbox examples demonstrate:
- Basic arithmetic and algebraic expressions
- Matrix construction and elementary operations
- Vector operations and linear algebra constructs
- Integration with SymPy's computational capabilities

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/sandbox/matrix.py:1-51](), [evals/benchmarks/math-evaluation-harness/latex2sympy/sandbox/linalg_span.py:1-22]()

---


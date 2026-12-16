<!-- source: DeepWiki mcp.deepwiki.com · repo spiral-rl/spiral · extra page LaTeX System Testing · fetched 2026-12-07 -->

# LaTeX System Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/all_good_test.py](evals/benchmarks/math-evaluation-harness/latex2sympy/tests/all_good_test.py)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/atom_expr_test.py](evals/benchmarks/math-evaluation-harness/latex2sympy/tests/atom_expr_test.py)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/context.py](evals/benchmarks/math-evaluation-harness/latex2sympy/tests/context.py)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/variable_test.py](evals/benchmarks/math-evaluation-harness/latex2sympy/tests/variable_test.py)

</details>



This document covers the comprehensive testing framework for the LaTeX to SymPy conversion system within the mathematical evaluation harness. The testing infrastructure validates the accuracy and robustness of LaTeX mathematical expression parsing and conversion to SymPy symbolic representations.

For information about the LaTeX processing system implementation, see [LaTeX Processing System](#3.1.1). For details about the broader math evaluation pipeline, see [Math Evaluation Pipeline](#3.1.4).

## Test Framework Architecture

The LaTeX system testing is organized into specialized test modules that validate different aspects of the conversion process:

### Test File Structure

```mermaid
graph TB
    subgraph "Test Suite Organization"
        ALL_GOOD["all_good_test.py<br/>Comprehensive Expression Testing"]
        ATOM_EXPR["atom_expr_test.py<br/>Atomic Expression Testing"]
        VARIABLE["variable_test.py<br/>Variable System Testing"]
        CONTEXT["context.py<br/>Test Utilities & Helpers"]
    end
    
    subgraph "Test Execution Flow"
        PYTEST["pytest Framework"]
        PARAM["pytest_generate_tests()<br/>Parametrized Test Generation"]
        ASSERT["assert_equal()<br/>Assertion Helper"]
        COMPARE["compare()<br/>Comparison Logic"]
    end
    
    subgraph "Test Data Sources"
        GOOD_PAIRS["GOOD_PAIRS<br/>328 Test Cases"]
        SYMBOL_TESTS["Symbol Test Matrix<br/>Subscript/Superscript Combinations"]
        VARIABLE_TESTS["Variable Test Cases<br/>Hash-Based Variable Testing"]
    end
    
    ALL_GOOD --> PYTEST
    ATOM_EXPR --> PYTEST
    VARIABLE --> PYTEST
    
    CONTEXT --> ASSERT
    ASSERT --> COMPARE
    PYTEST --> PARAM
    PARAM --> GOOD_PAIRS
    PARAM --> SYMBOL_TESTS
    PARAM --> VARIABLE_TESTS
```

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/all_good_test.py:1-332](), [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/atom_expr_test.py:1-66](), [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/variable_test.py:1-190](), [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/context.py:1-98]()

## Test Case Categories

The testing framework validates multiple categories of LaTeX expressions through systematic test case organization:

### Comprehensive Expression Testing

The `TestAllGood` class in `all_good_test.py` contains 328 test cases covering:

| Category | Examples | Test Cases |
|----------|----------|------------|
| Basic Arithmetic | `"0"`, `"1"`, `"5-3"` | 6 cases |
| Fractions | `"\\frac{a}{b}"`, `"\\frac{7}{3}"` | 8 cases |
| Trigonometric | `"\\sin \\theta"`, `"\\cos^2(x)"` | 28 cases |
| Logarithmic | `"\\ln x"`, `"\\log_{2} x"` | 12 cases |
| Calculus | `"\\int x dx"`, `"\\lim_{x \\to 3} a"` | 35 cases |
| Symbols & Variables | `"x_0"`, `"h_\\theta"` | 18 cases |
| Matrices | `"\\begin{matrix}1&2\\\\3&4\\end{matrix}"` | 15 cases |
| Special Values | `"\\infty"`, `"\\pi"`, `"\\$1,000.00"` | 12 cases |

### Atomic Expression Testing

The `atom_expr_test.py` module validates symbol parsing with subscripts and superscripts:

```mermaid
graph TD
    subgraph "Symbol Base Types"
        LETTER["Letter Symbols<br/>x, y, z"]
        GREEK["Greek Letters<br/>\\lambda, \\alpha"]
        ACCENTED["Accented Letters<br/>\\overline{x}"]
    end
    
    subgraph "Subscript Variations"
        SUB_SIMPLE["Simple: _2, _i"]
        SUB_BRACED["Braced: _{23}, _{ij}"]
        SUB_COMPLEX["Complex: _{i,j}, _{x^2}"]
    end
    
    subgraph "Test Matrix Generation"
        PARAMETRIZE["@pytest.mark.parametrize<br/>Cartesian Product Testing"]
        COMBINATIONS["84 Test Combinations<br/>4 Symbol Types × 7 Subscript Types × 3 Expression Types"]
    end
    
    LETTER --> PARAMETRIZE
    GREEK --> PARAMETRIZE
    ACCENTED --> PARAMETRIZE
    SUB_SIMPLE --> PARAMETRIZE
    SUB_BRACED --> PARAMETRIZE
    SUB_COMPLEX --> PARAMETRIZE
    PARAMETRIZE --> COMBINATIONS
```

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/atom_expr_test.py:7-19](), [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/atom_expr_test.py:22-66]()

### Variable System Testing

The `variable_test.py` module validates the `\variable{}` LaTeX command functionality:

```mermaid
graph TB
    subgraph "Variable Test Categories"
        BASIC["Basic Variables<br/>\\variable{x}, \\variable{1}"]
        SUBSCRIPT["Subscripted Variables<br/>\\variable{x_y}, \\variable{x_1}"]
        COMPLEX["Complex Variables<br/>\\variable{x\\beta 10_{y\\alpha 20}}"]
        ERROR["Error Cases<br/>\\variable{x_}, \\variable{_x}"]
    end
    
    subgraph "Hash-Based Naming"
        MD5["hashlib.md5()<br/>Content-Based Hashing"]
        UNIQUE["Unique Symbol Names<br/>varname + hash"]
        COLLISION["Collision Prevention<br/>Same Content = Same Hash"]
    end
    
    subgraph "Integration Testing"
        EXPR["Expression Integration<br/>4\\cdot\\variable{x}"]
        FUNC["Function Integration<br/>\\floor(\\variable{x})"]
        MULTI["Multi-Argument Functions<br/>\\gcd(\\variable{x}, \\variable{y})"]
    end
    
    BASIC --> MD5
    SUBSCRIPT --> MD5
    COMPLEX --> MD5
    MD5 --> UNIQUE
    UNIQUE --> COLLISION
    
    BASIC --> EXPR
    SUBSCRIPT --> FUNC
    COMPLEX --> MULTI
```

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/variable_test.py:13-43](), [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/variable_test.py:67-124](), [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/variable_test.py:144-190]()

## Test Utilities and Helpers

The `context.py` module provides essential testing infrastructure:

### Core Testing Functions

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `assert_equal()` | Main assertion helper | Calls `process_sympy()` and `compare()` |
| `compare()` | Expression comparison logic | Handles symbolic vs literal comparison |
| `process_sympy()` | LaTeX to SymPy conversion | Imported from `latex2sympy.latex2sympy2` |

### Expression Comparison Logic

```mermaid
graph TD
    subgraph "Comparison Strategy"
        SYMBOLIC["Symbolic Comparison<br/>symbolically=True"]
        LITERAL["Literal Comparison<br/>symbolically=False"]
        DECISION["comparison_type"]
    end
    
    subgraph "Symbolic Path"
        SIMPLIFY["simplify(actual - expected) == 0"]
        SYM_PASS["Symbolic Match"]
        SYM_FAIL["Symbolic Mismatch"]
    end
    
    subgraph "Literal Path"
        SREPR["srepr() Tree Comparison"]
        TREE_MATCH["Tree Match"]
        NUMERIC["Numeric Fallback"]
        NUM_MATCH["Numeric Match"]
        LIT_FAIL["Literal Mismatch"]
    end
    
    DECISION --> SYMBOLIC
    DECISION --> LITERAL
    SYMBOLIC --> SIMPLIFY
    SIMPLIFY --> SYM_PASS
    SIMPLIFY --> SYM_FAIL
    
    LITERAL --> SREPR
    SREPR --> TREE_MATCH
    SREPR --> NUMERIC
    NUMERIC --> NUM_MATCH
    NUMERIC --> LIT_FAIL
```

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/context.py:67-98](), [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/context.py:4-5]()

## Comprehensive Test Coverage

The testing framework ensures comprehensive coverage across mathematical expression types:

### Expression Type Distribution

```mermaid
graph TB
    subgraph "Basic Operations (15%)"
        ARITHMETIC["Arithmetic<br/>Addition, Subtraction, Multiplication"]
        FRACTIONS["Fractions<br/>\\frac{a}{b}, Mixed Fractions"]
        POWERS["Powers<br/>x^2, x^{3+1}"]
    end
    
    subgraph "Functions (35%)"
        TRIG["Trigonometric<br/>sin, cos, tan, sec, csc"]
        INVERSE["Inverse Functions<br/>arcsin, sinh^{-1}"]
        LOG["Logarithmic<br/>ln, log, log_base"]
        SPECIAL["Special Functions<br/>gcd, lcm, floor, ceil"]
    end
    
    subgraph "Advanced (25%)"
        CALCULUS["Calculus<br/>∫, ∂/∂x, lim, Σ, ∏"]
        MATRICES["Matrices<br/>matrix, pmatrix, bmatrix"]
        RELATIONS["Relations<br/>=, ≠, <, ≤, >, ≥"]
    end
    
    subgraph "Specialized (25%)"
        SYMBOLS["Symbol Systems<br/>Subscripts, Superscripts"]
        VARIABLES["Variables<br/>\\variable{} Command"]
        FORMATTING["Formatting<br/>Currencies, Percentages"]
    end
```

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/all_good_test.py:44-328]()

## Parametrized Testing System

The testing framework uses pytest's parametrization for efficient test case management:

### Test Generation Mechanism

```python
def pytest_generate_tests(metafunc):
    metafunc.parametrize("s, eq", metafunc.cls.GOOD_PAIRS)
```

This function automatically generates individual test methods for each test case in the `GOOD_PAIRS` list, enabling:

- **Isolated Test Execution**: Each LaTeX expression is tested independently
- **Detailed Failure Reporting**: Failed cases are identified by specific LaTeX input
- **Parallel Test Execution**: Tests can run concurrently for faster execution
- **Selective Test Running**: Individual cases can be run using pytest filtering

### Test Case Structure

Each test case in `GOOD_PAIRS` follows the pattern:
```python
("latex_string", expected_sympy_expression)
```

For example:
- `("x^2", x**2)` - Basic power notation
- `("\\frac{a}{b}", a / b)` - Fraction notation  
- `("\\sin \\theta", sin(theta))` - Trigonometric function

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/all_good_test.py:38-40](), [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/all_good_test.py:330-332]()

The comprehensive testing framework ensures the LaTeX to SymPy conversion system maintains high accuracy across the full spectrum of mathematical expressions encountered in evaluation tasks.

---


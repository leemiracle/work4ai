<!-- source: DeepWiki mcp.deepwiki.com · repo bliutech/mbased · page 3 Solver and Optimization Passes · fetched 2026-11-16 -->

# Solver and Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [solver/__init__.py](solver/__init__.py)
- [solver/passes/template_pass.py](solver/passes/template_pass.py)

</details>



## 1. Overview and Purpose

The solver module (`solver/`) provides a pass-based transformation pipeline designed to simplify Mixed Boolean-Arithmetic (MBA) and logical Abstract Syntax Trees (ASTs). The core execution model relies on sequencing multiple optimization passes—each transforming an input `Expr` into a simplified `Expr`. 

The high-level architecture of the solver pipeline and its available passes are organized around dynamic module loading and visitor pattern interactions. For detailed explanations of specific components, refer to the child pages:
- For the `Solver` execution loop, error propagation, and pass configuration, see [Solver Pipeline](#3.1).
- For SymPy-based logic reduction, see [SymPy Simplification Pass](#3.2).
- For Z3-backed theorem proving and algebraic simplification, see [Z3 Simplification Pass](#3.3).
- For writing and registering new transformations, see [Writing a Custom Pass](#3.4).

```
+-----------------------------------------------------------------+
|                      Solver Architecture                        |
|                                                                 |
|  +------------------------+      +---------------------------+  |
|  | solver/__init__.py     | ---> | mbased.solver.passes.*    |  |
|  | class Solver           |      | def run_pass(ast: Expr)   |  |
|  +------------------------+      +---------------------------+  |
|               |                                  |              |
|               v                                  v              |
|  +------------------------+      +---------------------------+  |
|  | Dynamic Module Loading |      | AST Transformation Passes |  |
|  | import_module()        |      | (SymPy, Z3, Templates)    |  |
|  +------------------------+      +---------------------------+  |
+-----------------------------------------------------------------+
```

Sources: `solver/__init__.py:1-31`

---

## 2. Pass Pipeline Architecture

The solver module exposes a central `Solver` class located in `solver/__init__.py`. The class is initialized with a list of pass names (strings) and dynamically loads each corresponding module via Python's `importlib.import_module()`.

```python
class Solver:
    def __init__(self, passes: list[str]):
        self.passes: list[str] = passes

    def get_module(self, name: str):
        return import_module(f"mbased.solver.passes.{name}")

    def run(self, ast: Expr) -> Expr:
        for m in map(self.get_module, self.passes):
            try:
                ast = m.run_pass(ast)
            except Exception as e:
                print(f"Error in {m.__name__}: {e}", file=sys.stderr)
                raise e
        return ast
```

For a thorough breakdown of how passes are configured, instantiated, and executed, see [Solver Pipeline](#3.1).

Sources: `solver/__init__.py:15-30`

---

## 3. Available Optimization Passes

Passes conform to a standardized module-level function contract: `run_pass(ast: Expr) -> Expr`. They typically instantiate a specialized AST visitor to inspect and mutate the syntax tree.

```
+-------------------------------------------------------------------------+
|                         Pass Execution Flow                             |
|                                                                         |
|   Input AST ---> [ Solver.run() ] ---> import_module(passes[i])         |
|                                                 |                       |
|                                                 v                       |
|   Output AST <--- Return Mutated AST <--- m.run_pass(ast)               |
+-------------------------------------------------------------------------+
```

### Template and Custom Passes
The template pass framework (`solver/passes/template_pass.py`) defines the baseline structure required for implementing custom transformations using the `Visitor` interface:

```python
def run_pass(ast: Expr) -> Expr:
    v: TemplateVisitor = TemplateVisitor()
    ast.accept(v)
    return ast

class TemplateVisitor(Visitor):
    pass
```

For complete implementation guidelines on custom passes, see [Writing a Custom Pass](#3.4).

### Algebraic and Logical Simplification Passes
- **SymPy Pass**: Translates AST expressions into SymPy logic constructs using `SympyMappingVisitor` and `TranslateToSympy`, applies `sympy.logic.simplify_logic`, and parses the resulting string back through the Lexer/Parser frontend. See [SymPy Simplification Pass](#3.2).
- **Z3 Pass**: Maps expressions into Z3 expressions via `Z3MappingVisitor` and `TranslateToZ3`, applies `z3.simplify`, and normalizes output strings (including HTML-mode and Xor reformatting). See [Z3 Simplification Pass](#3.3).

Sources: `solver/__init__.py:1-31`, `solver/passes/template_pass.py:1-14`

---


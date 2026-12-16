<!-- source: DeepWiki mcp.deepwiki.com · repo hylang/hy · page 3 Core Language Features · fetched 2026-11-17 -->

# Core Language Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.rst](docs/cli.rst)
- [docs/interop.rst](docs/interop.rst)
- [docs/repl.rst](docs/repl.rst)
- [docs/semantics.rst](docs/semantics.rst)
- [docs/syntax.rst](docs/syntax.rst)
- [docs/tutorial.rst](docs/tutorial.rst)
- [docs/whyhy.rst](docs/whyhy.rst)
- [hy/pyops.hy](hy/pyops.hy)
- [hy/scoping.py](hy/scoping.py)
- [tests/native_tests/comprehensions.hy](tests/native_tests/comprehensions.hy)
- [tests/native_tests/decorators.hy](tests/native_tests/decorators.hy)
- [tests/native_tests/functions.hy](tests/native_tests/functions.hy)
- [tests/native_tests/keywords.hy](tests/native_tests/keywords.hy)
- [tests/native_tests/let.hy](tests/native_tests/let.hy)
- [tests/native_tests/nonlocal.hy](tests/native_tests/nonlocal.hy)
- [tests/native_tests/with.hy](tests/native_tests/with.hy)

</details>



This page provides an overview of Hy's fundamental language features and syntax. It covers the core constructs of the language including syntax elements, variables, control structures, functions, classes, and operators. For specialized language features like macros and metaprogramming, see [Macro System](#4).

## Syntax Fundamentals

Hy uses a Lisp-style syntax based on S-expressions where code is written as nested lists with parentheses. Unlike Python's indentation-based syntax, Hy uses parentheses to denote scope and structure.

```mermaid
graph TD
    subgraph "Hy Code Structure"
        Form["Form (Basic Unit)"]
        Form --> Expression["Expression (Parenthesized Form)<br>(f x y)"]
        Form --> Symbol["Symbol (Identifier)<br>x, counter, +"]
        Form --> Literal["Literal Value<br>42, \"text\", True"]
        Form --> Sequence["Sequence<br>[list], #{set}, {dict}"]
        
        Expression --> Head["Head (First Element)<br>Function or Macro"]
        Expression --> Args["Arguments (Remaining Elements)"]
    end
```

The basic unit of Hy syntax is the **form**. Forms include expressions (forms in parentheses), symbols (identifiers), literals (direct values), and sequences (lists, sets, dicts).

Sources: [docs/syntax.rst:9-41](docs/syntax.rst:9-41), [docs/tutorial.rst:68-81](docs/tutorial.rst:68-81)

### Literal Data Types

Hy provides literal syntax for all Python data types:

| Hy Syntax | Python Equivalent | Type |
|-----------|------------------|------|
| `1` | `1` | `int` |
| `1.2` | `1.2` | `float` |
| `4j` | `4j` | `complex` |
| `True` | `True` | `bool` |
| `None` | `None` | `NoneType` |
| `"hy"` | `'hy'` | `str` |
| `b"hy"` | `b'hy'` | `bytes` |
| `#(1 2 3)` | `(1, 2, 3)` | `tuple` |
| `[1 2 3]` | `[1, 2, 3]` | `list` |
| `#{1 2 3}` | `{1, 2, 3}` | `set` |
| `{1 2 3 4}` | `{1: 2, 3: 4}` | `dict` |

Sources: [docs/tutorial.rst:92-113](docs/tutorial.rst:92-113), [docs/syntax.rst:145-172](docs/syntax.rst:145-172)

### Code Execution Pipeline

The following diagram illustrates how Hy code is processed from source to execution:

```mermaid
flowchart LR
    HySource["Hy Source Code<br>(S-expressions)"] --> HyReader["HyReader<br>(Tokenize & Parse)"]
    HyReader --> Models["Hy Models<br>(Symbol, Expression, etc.)"]
    Models --> MacroSystem["Macro System<br>(Code Transformation)"]
    MacroSystem --> HyASTCompiler["HyASTCompiler<br>(Compilation)"]
    HyASTCompiler --> PythonAST["Python AST"]
    PythonAST --> PythonBytecode["Python Bytecode"]
    PythonBytecode --> Execution["Python Runtime"]
```

This pipeline shows how Hy transforms Lisp-like code into executable Python bytecode, enabling Lisp syntax with full Python compatibility.

Sources: [docs/tutorial.rst:58-66](docs/tutorial.rst:58-66)

## Variables and Bindings

### Assignment with `setv`

The primary way to assign values to variables is using `setv`:

```hy
(setv x 10)           ; Single assignment
(setv y "hello" 
      z [1 2 3])      ; Multiple assignments
```

Unlike Python's `=`, `setv` can assign multiple variables at once, and it returns `None`.

Sources: [docs/tutorial.rst:133-143](docs/tutorial.rst:133-143)

### Scoping Rules

Hy provides several scoping mechanisms that build on Python's scoping rules:

```mermaid
flowchart TD
    subgraph "Hy Scoping System"
        GlobalScope["ScopeGlobal<br>(Module Level)"]
        FunctionScope["ScopeFn<br>(Function/Class)"]
        LetScope["ScopeLet<br>(Lexical Binding)"]
        GeneratorScope["ScopeGen<br>(Comprehensions)"]
        
        GlobalScope --> FunctionScope
        FunctionScope --> LetScope
        FunctionScope --> GeneratorScope
        LetScope --> NestedLetScope["Nested Let Scope"]
    end
```

Variables in Hy follow Python's scoping rules with additional features like lexical scoping through `let`.

Sources: [hy/scoping.py:12-84](hy/scoping.py:12-84)

### Let Bindings

The `let` macro creates a lexically-scoped block with local variables:

```hy
(let [x 10 
      y 20]
  (print (+ x y)))  ; x and y only exist within this block
```

Let bindings are evaluated in sequence, so later bindings can refer to earlier ones:

```hy
(let [x 1
      y (+ x 1)]  ; y can use the value of x
  (print y))      ; Prints 2
```

Sources: [tests/native_tests/let.hy:4-24](tests/native_tests/let.hy:4-24), [tests/native_tests/let.hy:42-54](tests/native_tests/let.hy:42-54)

### Nonlocal and Global Variables

Like Python, Hy supports `nonlocal` and `global` declarations for accessing variables in outer scopes:

```hy
(defn outer []
  (setv x 10)
  (defn inner []
    (nonlocal x)    ; Access the outer scope's x
    (setv x 20))    ; Modify the outer x
  (inner)
  x)                ; Returns 20
```

Sources: [tests/native_tests/nonlocal.hy:4-33](tests/native_tests/nonlocal.hy:4-33), [hy/scoping.py:134-197](hy/scoping.py:134-197)

## Control Structures

### Conditionals

Hy provides several forms for conditional execution:

```hy
;; Basic if expression
(if condition
  then-form
  else-form)

;; Multi-branch conditional
(cond
  (> x 10) "x is greater than 10"
  (< x 0) "x is negative"
  True "x is between 0 and 10")

;; When (if without else)
(when condition
  form1
  form2
  ...)
```

Sources: [docs/tutorial.rst:150-185](docs/tutorial.rst:150-185)

### Loops

For iteration, Hy provides `while` and `for` loops:

```hy
;; While loop
(while condition
  form1
  form2
  ...)

;; For loop
(for [item collection]
  form1
  form2
  ...)

;; For with multiple iterators
(for [x [1 2 3]
      y "abc"]
  (print x y))
```

Both `for` and `while` can have an `else` clause that executes when the loop completes normally (not via `break`).

Sources: [docs/tutorial.rst:187-196](docs/tutorial.rst:187-196), [tests/native_tests/comprehensions.hy:373-389](tests/native_tests/comprehensions.hy:373-389)

### Comprehensions

Hy offers several comprehension forms for functional-style iteration:

| Form | Description | Python Equivalent |
|------|-------------|-------------------|
| `(lfor x coll expr)` | List comprehension | `[expr for x in coll]` |
| `(sfor x coll expr)` | Set comprehension | `{expr for x in coll}` |
| `(dfor x coll k v)` | Dict comprehension | `{k: v for x in coll}` |
| `(gfor x coll expr)` | Generator expression | `(expr for x in coll)` |

Comprehensions support filtering with `:if` and inline variable assignment with `:setv`:

```hy
(lfor x (range 10)
      :if (odd? x)
      :setv y (* x 2)
      [x y])
```

Sources: [tests/native_tests/comprehensions.hy:7-119](tests/native_tests/comprehensions.hy:7-119), [docs/tutorial.rst:197-202](docs/tutorial.rst:197-202)

## Functions and Classes

### Function Definition

Functions are defined using `defn` for named functions and `fn` for anonymous functions:

```hy
;; Named function
(defn add [a b]
  (+ a b))

;; Anonymous function
(setv subtract (fn [a b]
                 (- a b)))
```

Functions support various parameter types:

```hy
(defn complex-func [a b            ; Required positional
                   [c None]        ; Optional with default
                   [d 42]          ; Optional with default
                   #* args         ; Remainder as tuple
                   #** kwargs]     ; Keywords as dict
  [a b c d args kwargs])
```

Sources: [docs/tutorial.rst:207-215](docs/tutorial.rst:207-215), [tests/native_tests/functions.hy:9-74](tests/native_tests/functions.hy:9-74)

### Function Decorators

Functions can be decorated similar to Python:

```hy
(defn [decorator1 decorator2] function-name [args]
  body)
```

This is equivalent to `@decorator1 @decorator2` in Python.

Sources: [tests/native_tests/decorators.hy:5-62](tests/native_tests/decorators.hy:5-62)

### Return and Yield

Functions can return values explicitly with `return` or implicitly (the last form's value):

```hy
(defn explicit [x]
  (when (> x 10)
    (return "big"))  ; Early return
  "small")           ; Default return
```

Generator functions use `yield`:

```hy
(defn count-to [n]
  (for [i (range 1 (+ n 1))]
    (yield i)))
```

Sources: [tests/native_tests/functions.hy:213-270](tests/native_tests/functions.hy:213-270), [tests/native_tests/functions.hy:273-341](tests/native_tests/functions.hy:273-341)

### Classes

Classes are defined with `defclass`:

```hy
(defclass MyClass [ParentClass]
  (defn __init__ [self arg1 arg2]
    (setv self.attr1 arg1
          self.attr2 arg2))
  
  (defn method [self x]
    (+ self.attr1 self.attr2 x)))
```

Method and attribute access uses dot notation or the `.` macro:

```hy
(setv obj (MyClass 1 2))
(print obj.attr1)         ; 1
(print (.method obj 3))   ; 6
```

Sources: [docs/tutorial.rst:253-267](docs/tutorial.rst:253-267)

## Operators and Special Forms

### Python Operators

Hy includes all Python's operators, but with prefix notation:

| Hy | Python | Description |
|----|--------|-------------|
| `(+ a b c)` | `a + b + c` | Addition |
| `(- a b)` | `a - b` | Subtraction |
| `(* a b c)` | `a * b * c` | Multiplication |
| `(/ a b)` | `a / b` | Division |
| `(// a b)` | `a // b` | Floor division |
| `(% a b)` | `a % b` | Modulo |
| `(** a b)` | `a ** b` | Exponentiation |
| `(= a b c)` | `a == b == c` | Equality |
| `(!= a b)` | `a != b` | Inequality |
| `(< a b c)` | `a < b < c` | Less than |
| `(> a b c)` | `a > b > c` | Greater than |
| `(<= a b c)` | `a <= b <= c` | Less than or equal |
| `(>= a b c)` | `a >= b >= c` | Greater than or equal |
| `(and a b c)` | `a and b and c` | Logical AND |
| `(or a b c)` | `a or b or c` | Logical OR |
| `(not a)` | `not a` | Logical NOT |

Most operators support more than two arguments, going beyond Python's binary operations.

Sources: [hy/pyops.hy:1-38](hy/pyops.hy:1-38), [hy/pyops.hy:72-232](hy/pyops.hy:72-232)

### Collection Access

Hy provides `get` and `cut` for accessing elements in collections:

```hy
(setv my-list [10 20 30 40 50])
(get my-list 2)               ; 30
(cut my-list 1 4)             ; [20 30 40]
(cut my-list 1 None 2)        ; [20 40]
```

Sources: [hy/pyops.hy:233-288](hy/pyops.hy:233-288)

### Context Managers

The `with` form provides context management:

```hy
(with [f (open "file.txt" "r")]
  (print (.read f)))
```

Multiple context managers can be specified:

```hy
(with [f1 (open "file1.txt" "r")
       f2 (open "file2.txt" "w")]
  (setv content (.read f1))
  (.write f2 content))
```

Unlike Python, `with` returns the value of its last form, allowing it to be used in expressions:

```hy
(print (with [f (open "file.txt")]
         (.read f)))
```

Sources: [tests/native_tests/with.hy:7-123](tests/native_tests/with.hy:7-123), [docs/whyhy.rst:75-87](docs/whyhy.rst:75-87)

### Keywords

Keywords are symbols prefixed with a colon, like `:keyword`. They're primarily used for keyword arguments in function calls:

```hy
(defn greet [#** kwargs]
  kwargs)

(greet :name "Alice" :age 30)  ; Returns {"name" "Alice", "age" 30}
```

Keywords can also be used as functions to access dictionary items:

```hy
(setv person {:name "Bob" :age 25})
(:name person)  ; Returns "Bob"
(:age person)   ; Returns 25
```

Sources: [tests/native_tests/keywords.hy:10-85](tests/native_tests/keywords.hy:10-85), [docs/syntax.rst:283-319](docs/syntax.rst:283-319)

## Python Interoperability

One of Hy's strongest features is its seamless integration with Python.

### Importing Python Modules

You can import and use Python modules directly:

```hy
(import math)
(print (math.sqrt 16))  ; 4.0
```

The one-shot import syntax provides a shorthand:

```hy
(print (hy.I.math.sqrt 16))  ; 4.0
```

Sources: [docs/interop.rst:85-97](docs/interop.rst:85-97), [docs/tutorial.rst:277-285](docs/tutorial.rst:277-285)

### Using Hy from Python

Python can import Hy modules as well, as long as `hy` is imported first:

```python
import hy
import my_hy_module

result = my_hy_module.my_function(10)
```

Sources: [docs/interop.rst:98-126](docs/interop.rst:98-126)

## Semantics Notes

### Evaluation Order

Unlike Python, Hy doesn't guarantee a specific evaluation order for function arguments. For example, in `(f (g) (h))`, `(h)` might be evaluated before `(g)`.

Sources: [docs/semantics.rst:42-53](docs/semantics.rst:42-53)

### Implicit Names

Every Hy module implicitly imports the `hy` module, which provides necessary functions and macros for Hy's operation.

Sources: [docs/semantics.rst:12-37](docs/semantics.rst:12-37)

### REPL Environment

The Hy REPL provides special variables like `*1`, `*2`, and `*3` for accessing previous results, similar to Python's `_`.

Sources: [docs/repl.rst:40-46](docs/repl.rst:40-46)

---


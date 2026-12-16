# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/overview.png](.github/overview.png)
- [.github/paper.pdf](.github/paper.pdf)
- [README.md](README.md)
- [__init__.py](__init__.py)

</details>



MBASED (Mixed Boolean-Arithmetic Simplification Engine for Deobfuscation) is a specialized Python-based framework and Binary Ninja plugin designed to simplify complex Mixed Boolean-Arithmetic (MBA) expressions found within compiled C programs [README.md:1-4](). By transforming convoluted arithmetic and boolean constructs into clean, human-readable logic, MBASED assists reverse engineers in recovering original program semantics [README.md:1-4]().

## End-to-End Pipeline Architecture

The core of MBASED revolves around an end-to-end pipeline that translates raw binary intermediate representation instructions into an abstract syntax tree (AST), applies configurable optimization passes using symbolic engines like SymPy and Z3, and reconstructs the simplified expressions back into Binary Ninja's logging view [README.md:9](), [__init__.py:23-45]().

```mermaid
graph TD
        subgraph PipelineConcepts ["Pipeline Conceptual Space"]
            C1["MLIL Instruction Retrieval"]
            C2["Variable Normalization and Encoding"]
            C3["Lexical Tokenization"]
            C4["LL(1) Recursive Descent Parsing"]
            C5["Symbolic Pass-Based Solving"]
            C6["Inverse Dictionary Decoding"]
        end
        subgraph CodeEntities ["Code Entity Space"]
            E1["__init__.py: MBADeobfuscationInBackground.run()"]
            E2["utils/coding.py: DictionaryEncoder"]
            E3["parser/lex.py: Lexer.lex()"]
            E4["parser/parse.py: Parser.parse()"]
            E5["solver/__init__.py: Solver.run()"]
            E6["utils/coding.py: DictionaryDecoder.decode()"]
        end
        C1 --> E1
        C2 --> E2
        C3 --> E3
        C4 --> E4
        C5 --> E5
        C6 --> E6
```

Sources: [__init__.py:23-45](), [README.md:1-10]()

## Repository Layout

The MBASED repository is organized into distinct functional modules handling parsing, optimization, metrics, and plugin integration:

| Directory / Module | Role and Key Components |
|--------------------|-------------------------|
| `__init__.py` | Binary Ninja plugin entry point, background worker thread, and main pipeline orchestrator [__init__.py:1-60]() |
| `parser/` | Lexical analyzer (`lex.py`), LL(1) recursive descent parser (`parse.py`), AST structures (`ast.py`), and visitor design patterns (`visitor.py`) |
| `solver/` | Pass manager (`__init__.py`), SymPy optimization pass (`passes/sympy_pass.py`), and Z3 optimization pass (`passes/z3_pass.py`) |
| `utils/` | Variable dictionary coder (`utils/coding.py`) and AST complexity metrics (`utils/metrics.py`) |
| `experiments/` | Expression generation, instruction-substitution obfuscators, and evaluation harness (`run_experiment.py`) |
| `tests/` | Unit test suite covering the lexer, parser, encoder, and metrics |
| `examples/` | Sample C binaries (`fib.c`, `fact.c`) used for integration validation inside Binary Ninja |

Sources: [README.md:1-56](), [__init__.py:1-64]()

## Plugin Architecture Mapping

The interface between Binary Ninja's extension API and MBASED's internal pipeline is established via background task threads and command registrations.

```mermaid
graph TD
        subgraph BinaryNinjaAPI ["Binary Ninja API Space"]
            N1["binaryninja.plugin.PluginCommand"]
            N2["binaryninja.plugin.BackgroundTaskThread"]
            N3["binaryninja.binaryview.BinaryViewType"]
        end
        subgraph MBASEDPlugin ["MBASED Plugin Integration Space"]
            M1["__init__.py: mba_deobfuscation_in_background()"]
            M2["__init__.py: MBADeobfuscationInBackground"]
            M3["mbased.solver.Solver"]
        end
        N1 --> M1
        N2 --> M2
        N3 --> M3
```

Sources: [__init__.py:1-60]()

---

## Child Pages

For detailed technical specifications, implementation internals, and operational guides, refer to the following child pages:

- **1.1. Getting Started & Installation** — Covers installing MBASED as a Binary Ninja plugin, package metadata in `plugin.json`, Python dependencies (`sympy`, `z3-solver`, `matplotlib`), code formatting configurations (`pyproject.toml`, `ruff`), and licensing details.
- **1.2. Binary Ninja Plugin Integration** — Explains how `__init__.py` registers the `PluginCommand`, the execution flow of the `MBADeobfuscationInBackground` background thread, Medium Level IL (`MLIL_IF`) instruction scanning, and console logging of simplified deobfuscation results.

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/overview.png](.github/overview.png)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [plugin.json](plugin.json)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope
This section covers the practical setup of the MBASED (Mixed Boolean-Arithmetic Simplification Engine for Deobfuscation) framework [README.md:1](). It details the installation procedure as a Binary Ninja extension [README.md:18-23](), inspects the plugin manifest configuration (`plugin.json`) [plugin.json:1-36](), lists the underlying Python package dependencies (`requirements.txt`) [requirements.txt:1-4](), details the `pyproject.toml` code health and `ruff` settings [pyproject.toml:1-5](), and defines the project's open-source licensing structure [LICENSE:1-19]().

---

## 1. Binary Ninja Plugin Installation and Workflow

MBASED is integrated directly into Binary Ninja as a Python-based helper plugin [plugin.json:3-5](). Installation requires cloning the repository into the designated Binary Ninja plugins directory [README.md:18-23]().

```bash
git clone https://github.com/bliutech/mbased.git
```
[README.md:21-23]()

Once cloned into the plugin path accessed via Binary Ninja's `Plugins > Open Plugin Folder`, restarting the application loads the registered module [README.md:18-25](). End-users invoke the engine via the UI command `Plugins > MBASED: Simplify all MBA expressions`, which executes the deobfuscation pipeline and dumps translation logs and intermediate representation jump targets into the console [README.md:25]().

```mermaid
graph TD
    A["UserAction: OpenPluginFolder"] --> B["FileSys: BinaryNinjaPluginsDir"]
    B --> C["GitClone: mbasedRepo"]
    C --> D["BinaryNinja: Relaunch"]
    D --> E["PluginCommand: MBASED_SimplifyAllMBAExpressions"]
    E --> F["LogOutput: BinaryNinjaConsole"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Figure 1.1: End-to-end installation and plugin invocation sequence bridging UI actions to Binary Ninja subsystem execution.*

Sources: `README.md:18-26`

---

## 2. Plugin Metadata Specification (`plugin.json`)

The `plugin.json` configuration file declares metadata utilized by Binary Ninja's package management and loading subsystem [plugin.json:1-36](). It specifies the metadata format version (`2`), plugin name, category type (`helper`), and target platforms (`Windows`, `Linux`, `Darwin`) [plugin.json:2-20]().

| Field | Value / Scope | Description |
| :--- | :--- | :--- |
| `pluginmetadataversion` | `2` | Schema version indicator for Binary Ninja plugin loader [plugin.json:2]() |
| `name` | `MBASED: Mixed Boolean-Arithmetic (MBA) Deobfuscator` | Human-readable title displayed in the plugin registry [plugin.json:3]() |
| `type` | `["helper"]` | Classification of the plugin capability within Binary Ninja [plugin.json:4-6]() |
| `api` | `["python3"]` | Required scripting runtime environment [plugin.json:7-9]() |
| `platforms` | `["Windows", "Linux", "Darwin"]` | Supported host operating systems [plugin.json:16-20]() |
| `minimumbinaryninjaversion` | `0` | Lower bound of compatible Binary Ninja builds [plugin.json:35]() |

Sources: `plugin.json:1-36`

---

## 3. Package Dependencies and Requirements

The runtime dependencies required by MBASED for algebraic computation, constraint solving, and data management are declared in `requirements.txt` [requirements.txt:1-4]() and echoed within the plugin manifest's pip dependencies array [plugin.json:26-32]().

```mermaid
graph TD
    A["plugin.json:dependencies.pip"] --> B["z3-solver"]
    A --> C["sympy"]
    A --> D["typing_extensions"]
    E["requirements.txt"] --> B
    E --> C --> F["mpmath"]
    E --> D
    E --> B

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Figure 1.2: Dependency mapping connecting manifest declarations (`plugin.json`) and flat requirement files (`requirements.txt`) to downstream Python packages.*

The core packages comprise:
- `sympy`: Used by the SymPy simplification pass for symbolic math transformations and logical simplification [README.md:16](), [requirements.txt:2]().
- `z3-solver`: High-performance theorem prover used by the Z3 simplification pass [README.md:15](), [requirements.txt:4]().
- `mpmath`: Library for arbitrary-precision floating-point arithmetic [requirements.txt:1]().
- `typing_extensions`: Backported type hinting components for older Python runtimes [requirements.txt:3]().

Sources: `plugin.json:26-32`, `requirements.txt:1-5`, `README.md:11-17`

---

## 4. Code Quality and Ruff Configuration (`pyproject.toml`)

To maintain clean code formatting and strict type compliance across contributions, the project employs `ruff` configured via `pyproject.toml` [README.md:40-54](), [pyproject.toml:1-5]().

```toml
[tool.ruff]
target-version = "py313"

[tool.ruff.format]
docstring-code-format = true
```
[pyproject.toml:1-5]()

Developers can verify or auto-format code changes prior to opening pull requests by running:
```bash
# Format codebase
ruff format .

# Check formatting in CI/diff mode
ruff format --check --diff .
```
[README.md:41-51]()

Sources: `pyproject.toml:1-6`, `README.md:40-54`

---

## 5. Licensing

MBASED is licensed under the MIT License, granting free usage, modification, and distribution under the condition that copyright and permission notices are retained [plugin.json:12-15](), [LICENSE:1-19]().

Sources: `LICENSE:1-20`, `plugin.json:12-15`

---

# Page: Binary Ninja Plugin Integration

# Binary Ninja Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/overview.png](.github/overview.png)
- [README.md](README.md)
- [__init__.py](__init__.py)

</details>



## Purpose and Scope
This page details how the MBASED codebase integrates directly with Binary Ninja via `__init__.py`. It covers plugin registration (`PluginCommand`), asynchronous execution via background threads (`MBADeobfuscationInBackground`), intermediate language (`MLIL_IF`) instruction scanning, and the end-to-end orchestration of the encoding-parsing-solving-decoding pipeline with logging.

Sources: `[__init__.py:1-64]()`

---

## Plugin Command Registration and Initialization
MBASED registers itself as an interactive Binary Ninja plugin upon loading. The entry point checks for the presence of the Binary Ninja API, falling back gracefully to standard error output if imported outside of Binary Ninja (e.g., during unit testing or standalone execution) `[__init__.py:1-14](), [__init__.py:61-64]()`.

The main entry point function `mba_deobfuscation_in_background` accepts a `BinaryViewType` instance (`bv`) and instantiates the background worker `MBADeobfuscationInBackground` `[__init__.py:49-55]()`. This worker is registered into Binary Ninja's command subsystem using `PluginCommand.register` `[__init__.py:56-60]()`:

```python
PluginCommand.register(
    "MBASED: Simplify all MBA expressions.",
    "Simplifying booleans...",
    mba_deobfuscation_in_background,
)
```

### Natural Language Space to Code Entity Space Mapping
The diagram below illustrates how user-facing plugin concepts map directly to concrete Python classes and functions within `__init__.py`.

```mermaid
graph TD
  UserMenu["User Selects Menu Option"] --> Reg["PluginCommand.register"]
  Reg --> Fn["mba_deobfuscation_in_background(bv)"]
  Fn --> Thread["MBADeobfuscationInBackground(BackgroundTaskThread)"]
  Thread --> TaskRun["MBADeobfuscationInBackground.run()"]

  style UserMenu fill:#none,stroke:#000,stroke-width:1px
  style Reg fill:#none,stroke:#000,stroke-width:1px
  style Fn fill:#none,stroke:#000,stroke-width:1px
  style Thread fill:#none,stroke:#000,stroke-width:1px
  style TaskRun fill:#none,stroke:#000,stroke-width:1px
```

Sources: `[__init__.py:1-64]()`

---

## Background Task Thread (`MBADeobfuscationInBackground`)
To prevent blocking Binary Ninja's UI thread during computationally intensive symbolic analysis and solving, MBASED executes deobfuscation within a background thread. 

The `MBADeobfuscationInBackground` class inherits from Binary Ninja's `BackgroundTaskThread` `[__init__.py:15-22]()`:
* **`__init__(self, bv: BinaryViewType, msg: str)`**: Initializes the base `BackgroundTaskThread` with the status message `"Starting MBASED..."` and stores the `BinaryViewType` reference in `self.bv`.
* **`run(self)`**: The main execution loop invoked when the thread starts. It iterates through all instructions in `self.bv.mlil_instructions` `[__init__.py:23-25]()`.

Sources: `[__init__.py:15-25]()`

---

## MLIL_IF Scanning and Transformation Pipeline
Inside the `run()` method, the engine inspects Medium Level Intermediate Language (MLIL) instructions to locate conditional branches (`MediumLevelILOperation.MLIL_IF`) `[__init__.py:25-26]()`. For each conditional instruction, the pipeline executes the full encoding, parsing, simplification, decoding, and logging sequence.

### Pipeline Processing Steps
1. **Encoding**: Converts raw IL condition strings into normalized variable representations using `DictionaryEncoder` `[__init__.py:27-29]()`.
2. **Lexing**: Tokenizes the encoded string using `Lexer` `[__init__.py:30-32]()`.
3. **Parsing**: Constructs an Abstract Syntax Tree (`Expr`) using `Parser` `[__init__.py:33-35]()`.
4. **Solving**: Passes the AST through the `Solver` initialized with the `"sympy_pass"` optimization pass `[__init__.py:36-39]()`.
5. **Decoding**: Restores original variable names using `DictionaryDecoder` with the encoder's saved dictionary `[__init__.py:40-43]()`.
6. **Logging**: Emits an informational log message containing the instruction address and simplified expression, or logs an error if an exception occurs `[__init__.py:44-48]()`.

### Data Flow Diagram
The following diagram details the data transformation pipeline applied to each `MLIL_IF` instruction:

```mermaid
graph TD
  MLIL["MediumLevelILOperation.MLIL_IF"] --> Enc["DictionaryEncoder.encode"]
  Enc --> Lex["Lexer.lex"]
  Lex --> Parse["Parser.parse"]
  Parse --> Solve["Solver.run(ast)"]
  Solve --> Dec["DictionaryDecoder.decode"]
  Dec --> Log["BinaryNinja log_info"]

  style MLIL fill:#none,stroke:#000,stroke-width:1px
  style Enc fill:#none,stroke:#000,stroke-width:1px
  style Lex fill:#none,stroke:#000,stroke-width:1px
  style Parse fill:#none,stroke:#000,stroke-width:1px
  style Solve fill:#none,stroke:#000,stroke-width:1px
  style Dec fill:#none,stroke:#000,stroke-width:1px
  style Log fill:#none,stroke:#000,stroke-width:1px
```

Sources: `[__init__.py:23-48]()`

---

# Page: Parser Frontend

# Parser Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parser/ast.py](parser/ast.py)
- [parser/lex.py](parser/lex.py)
- [parser/parse.py](parser/parse.py)

</details>



## Purpose and Scope
The `parser/` package implements the frontend pipeline for processing boolean expressions within MBASED. It transforms raw string representations of boolean formulas into structured Abstract Syntax Trees (ASTs) via tokenization, LL(1) recursive descent parsing, and provides visitor interfaces for subsequent optimization passes.

As a parent page, this section provides a high-level architectural overview. For detailed technical specifications, refer to the following child pages:
- Lexer: [Lexer](#2.1) (`[parser/lex.py:1-37]()`)
- Grammar and Parser: [Grammar and Recursive Descent Parser](#2.2) (`[parser/parse.py:1-171]()`)
- AST Node Hierarchy: [AST Node Hierarchy](#2.3) (`[parser/ast.py:1-259]()`)
- Visitor Pattern: [Visitor Pattern](#2.4) (`[parser/visitor.py:1-100]()`)

Sources: `[parser/lex.py:1-37](), [parser/parse.py:1-171](), [parser/ast.py:1-259](), [parser/visitor.py:1-100]()`

---

## Architecture Overview
The parsing pipeline ingests string-based expressions and yields typed AST nodes that can be traversed and manipulated by downstream solver passes.

Diagram: Parser Pipeline and Code Entities
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language / String Space"]
        RawExpr["Raw Boolean String Expression"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        LexerComp["Lexer in parser/lex.py"] --> TokenStream["Token Stream with <EOF>"]
        TokenStream --> ParserComp["Parser in parser/parse.py"]
        ParserComp --> ASTComp["AST Node Classes in parser/ast.py"]
        ASTComp --> VisitorComp["Visitor Interfaces in parser/visitor.py"]
    end

    RawExpr --> LexerComp
```
Sources: `[parser/lex.py:1-37](), [parser/parse.py:1-171](), [parser/ast.py:1-259](), [parser/visitor.py:1-100]()`

---

## Lexical Analysis
Lexical analysis is performed by the `Lexer` class located in `[parser/lex.py:5-38]`. It scans input expression strings against regular expression definitions for terminals, whitespace, and end-of-file markers, raising exceptions on unexpected characters.

For detailed rules and tokenization logic, see [Lexer](#2.1).

Sources: `[parser/lex.py:5-37]()`

---

## Grammar and Recursive Descent Parser
The `Parser` class in `[parser/parse.py:24-172]` implements an LL(1) recursive descent parser. Left-recursion is eliminated through `ExprPrime` structures, handling operator precedence across `expr`, `expr_prime`, `term`, and `var` grammar rules.

For detailed grammar rules and error handling routines, see [Grammar and Recursive Descent Parser](#2.2).

Sources: `[parser/parse.py:24-171]()`

---

## Abstract Syntax Tree (AST) Hierarchy
The AST module in `[parser/ast.py:1-259]` establishes base interfaces (`Node`, `Expr`, `ExprPrime`, `Term`, `Var`) and concrete node implementations (`TermExpr`, `OrExpr`, `AndExpr`, `XorExpr`, `ParenTerm`, `NotTerm`, `VarVar`, `TrueConst`, `FalseConst`). Each node implements `__str__` formatting and visitor dispatch hooks.

For detailed class definitions and attributes, see [AST Node Hierarchy](#2.3).

Sources: `[parser/ast.py:1-259]()`

---

## Visitor Pattern Dispatch
AST traversal is decoupled from node implementations using visitor interfaces defined in `[parser/visitor.py:1-100]`. Four dispatch patterns (`Visitor`, `ParamVisitor`, `RetVisitor`, `RetParamVisitor`) correspond to `accept`, `acceptParam`, `acceptRet`, and `acceptParamRet` methods on AST nodes.

Diagram: Visitor Dispatch and Code Mapping
```mermaid
graph TD
    subgraph CodeSpace["Visitor Code Mapping"]
        ASTNodes["AST Nodes in parser/ast.py"] --> AcceptFuncs["accept / acceptParam / acceptRet / acceptParamRet"]
        AcceptFuncs --> VisitorInterfaces["Visitor, ParamVisitor, RetVisitor, RetParamVisitor in parser/visitor.py"]
        VisitorInterfaces --> ConcretePasses["Solver Passes & Translators"]
    end
```
Sources: `[parser/visitor.py:1-100](), [parser/ast.py:1-259]()`

For detailed interface definitions, see [Visitor Pattern](#2.4).

Sources: `[parser/visitor.py:1-100]()`

---

# Page: Lexer

# Lexer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parser/lex.py](parser/lex.py)
- [tests/test_lex.py](tests/test_lex.py)

</details>



### Purpose and Scope
This page details the regex-based tokenization frontend implemented in `parser/lex.py`. The `Lexer` class processes raw expression strings into discrete terminal tokens consumed by the recursive descent parser. This document covers regular expression pattern definitions, tokenization data flow, error handling mechanics, and verification via the unit test suite.

Sources: [parser/lex.py:1-37](), [tests/test_lex.py:1-37]()

---

### Lexer Architecture & Regular Expressions

The `Lexer` class defines three primary class attributes representing regular expression patterns for terminals, whitespace, and end-of-file markers [parser/lex.py:5-8]():

*   `terminals`: Matches boolean operators (`&`, `\|`, `^`, `!`), parentheses (`(`, `)`), boolean variable identifiers (`[A-Z]+`), and boolean constants (`t`, `f`) [parser/lex.py:6-6]().
*   `ws`: Matches whitespace characters including spaces, tabs, newlines, and carriage returns (`\s`, `\t`, `\n`, `\r`) [parser/lex.py:7-7]().
*   `eof`: Matches the end of the string (`\Z`) [parser/lex.py:8-8]().

#### Lexer Component Mapping
The diagram below maps the natural language conceptual components of the lexer frontend to their concrete code entities within `parser/lex.py`.

```mermaid
graph TD
    sub-natural-language["Natural Language Concepts"]
    sub-code-entities["Code Entities in parser/lex.py"]

    NL_Terminals["Terminal Symbols"] --> Code_Terminals["Lexer.terminals: r'\\&|\\||\\^|\\!|\\(|\\)|[A-Z]+|t|f'"]
    NL_Whitespace["Whitespace Filtering"] --> Code_WS["Lexer.ws: r'\\s|\\t|\\n|\\r'"]
    NL_EOF["End of File Marker"] --> Code_EOF["Lexer.eof: r'\\Z'"]
    NL_Tokenize["Tokenization Engine"] --> Code_Lex["Lexer.lex(prog: str)"]
    NL_Error["Lexical Error Handling"] --> Code_Error["Lexer.error(msg: str)"]

    sub-natural-language ~~~ sub-code-entities
```

Sources: [parser/lex.py:5-15]()

---

### Tokenization Data Flow & Algorithm

The core tokenization logic resides in `Lexer.lex(prog)` [parser/lex.py:20-37](). It compiles a unified regular expression combining terminals, whitespace, and the end-of-file marker, then scans the input string sequentially using `re.finditer()` [parser/lex.py:21-23]().

#### Tokenization Pipeline
The sequence below illustrates how an expression string traverses the `Lexer` state machine and validation checks.

```mermaid
graph TD
    Input["prog: str"] --> Compile["re.compile(terminals | ws | eof)"]
    Compile --> FindIter["p.finditer(prog)"]
    FindIter --> MatchLoop{"For each match m"}
    
    MatchLoop --> CheckContig{"m.start() == last?"}
    CheckContig -- No --> RaiseError["Lexer.error('Invalid character...')"]
    CheckContig -- Yes --> CheckWS{"re.match(ws, token)"}
    
    CheckWS -- Yes --> SkipWS["Discard Whitespace"]
    CheckWS -- No --> CheckEOF{"re.match(eof, token)"}
    
    CheckEOF -- Yes --> AppendEOF["self.tokens.append('<EOF>')"]
    CheckEOF -- No --> AppendToken["self.tokens.append(token)"]
    
    SkipWS --> UpdateLast["last = m.end()"]
    AppendEOF --> UpdateLast
    AppendToken --> UpdateLast
    
    UpdateLast --> MatchLoop
```

Sources: [parser/lex.py:20-37]()

---

### Error Handling

If the regex engine skips characters—meaning there is a gap between the end of the last matched token (`last`) and the start of the current match (`m.start()`)—the lexer immediately halts execution [parser/lex.py:26-29](). 

*   `Lexer.error(msg: str)`: Static method that raises a standard Python `Exception` containing the unexpected character and its exact character offsets [parser/lex.py:13-15]().
*   Offset tracking: Maintained via `m.start()` and `m.end()`, reporting invalid indices to assist debugging [parser/lex.py:23-29]().

Sources: [parser/lex.py:13-15](), [parser/lex.py:26-29]()

---

### Unit Testing & Verification

The lexer functionality is validated via unit tests in `tests/test_lex.py`. The test suite verifies proper token extraction for individual operators (`test_or`, `test_and`, `test_xor`, `test_not`) as well as complex composite expressions [tests/test_lex.py:5-37]().

For instance, testing the compound expression `(A & B) | !C & t ^ f` produces the exact token sequence including the explicit `<EOF>` token [tests/test_lex.py:30-37]():

```python
["(", "A", "&", "B", ")", "|", "!", "C", "&", "t", "^", "f", "<EOF>"]
```

Sources: [tests/test_lex.py:1-37]()

---

# Page: Grammar and Recursive Descent Parser

# Grammar and Recursive Descent Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parser/parse.py](parser/parse.py)
- [tests/test_parse.py](tests/test_parse.py)

</details>



## Purpose and Scope
This section details the `Parser` class implemented in `[parser/parse.py:24-171]()`. The parser consumes a sequence of string tokens produced by the lexer and constructs a boolean expression Abstract Syntax Tree (AST). It uses an LL(1) recursive descent parsing strategy with explicit left-recursion elimination to parse expressions involving logical OR (`|`), AND (`&`), XOR (`^`), NOT (`!`), parentheses, and constants (`t`, `f`).

Sources: `[parser/parse.py:24-171]()`

---

## Grammar Rules and Left-Recursion Elimination

The parser implements a modified grammar designed for LL(1) parsing, avoiding left-recursion by factoring binary operations into primary expressions and prime continuations. The formal grammar maps directly to the methods defined on the `Parser` class:

- **`expr() -> Expr`**: Parses a base term followed by an optional expression prime (`[parser/parse.py:71-92]()`).
- **`expr_prime() -> Optional[ExprPrime]`**: Handles right-associative or sequential binary operations (`|`, `&`, `^`) or resolves to epsilon (`None`) upon encountering closing parentheses or `<EOF>` (`[parser/parse.py:93-134]()`).
- **`term() -> Term`**: Parses unary operations (`!`), parenthesized sub-expressions, or variables/constants (`[parser/parse.py:135-155]()`).
- **`var() -> Var`**: Matches uppercase variable identifiers (`[A-Z]+`) or boolean constants `t` (true) and `f` (false) (`[parser/parse.py:156-171]()`).

### Diagram: Natural Language Space to Code Entity Space (Grammar Flow)
```mermaid
graph TD
    Start["Token Stream Input"] --> ParserParse["Parser.parse() at parser/parse.py:39"]
    ParserParse --> ExprMethod["Parser.expr() at parser/parse.py:71"]
    ExprMethod --> TermMethod["Parser.term() at parser/parse.py:135"]
    ExprMethod --> ExprPrimeMethod["Parser.expr_prime() at parser/parse.py:93"]
    TermMethod --> VarMethod["Parser.var() at parser/parse.py:156"]
    ExprPrimeMethod -->|Operator & Term| ExprPrimeMethod
    ExprPrimeMethod -->|Epsilon / EOF| ASTNode["AST Construction (TermExpr, OrExpr, etc.)"]
    
    subgraph "Natural Language Concepts"
        Start
        ASTNode
    end
    
    subgraph "Code Entity Space"
        ParserParse
        ExprMethod
        TermMethod
        ExprPrimeMethod
        VarMethod
    end
```
Sources: `[parser/parse.py:71-171]()`

---

## Token Consumption and Control Flow

The `Parser` maintains internal state via `self.pos` (the current index in the token array) and `self.next_token` (the lookahead token) (`[parser/parse.py:29-34]`, `[parser/parse.py:64-70]()`). 

Key navigation and consumption methods include:
- **`advance()`**: Increments `self.pos` and updates `self.next_token` to the next element in `self.tokens` (`[parser/parse.py:64-70]()`).
- **`eat(expected: str)`**: Asserts that `self.next_token` matches the `expected` string, then calls `self.advance()`. If a mismatch occurs, it invokes `Parser.error()` (`[parser/parse.py:56-63]()`).
- **`assert_end()`**: Validates that parsing concludes with the `<EOF>` token (`[parser/parse.py:52-55]()`).

### Diagram: Recursive Descent Call Graph
```mermaid
graph TD
    ParserParse["Parser.parse"] -->|Advances & calls| ParserExpr["Parser.expr"]
    ParserExpr -->|Calls| ParserTerm["Parser.term"]
    ParserExpr -->|Calls| ParserExprPrime["Parser.expr_prime"]
    ParserTerm -->|Parentheses case| ParserExpr
    ParserTerm -->|Not case| ParserTerm
    ParserTerm -->|Variable case| ParserVar["Parser.var"]
    ParserExprPrime -->|Matches '|', '&', '^'| ParserTerm
    ParserExprPrime -->|Recursive call| ParserExprPrime
```
Sources: `[parser/parse.py:39-70]`, `[tests/test_parse.py:7-64]()`

---

## Error Reporting

When encountering unexpected tokens or malformed structures, the parser raises an informative exception containing the failure context and stream position (`[parser/parse.py:35-38]()`).

- **`Parser.error(msg: str, pos: int)`**: Static method that formats and raises `Exception("Parse error: {msg} at position {pos}")` (`[parser/parse.py:35-38]()`).
- Triggered across `expr()`, `expr_prime()`, `term()`, `var()`, `eat()`, and `assert_end()` when lookahead tokens fall outside valid production rules (`[parser/parse.py:52-171]()`).

Sources: `[parser/parse.py:35-38]`, `[parser/parse.py:52-171]()`

---

# Page: AST Node Hierarchy

# AST Node Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parser/ast.py](parser/ast.py)

</details>



## Purpose and Scope
This page details the Abstract Syntax Tree (AST) node hierarchy implemented in `parser/ast.py`. It defines the interface classes (`Node`, `Expr`, `ExprPrime`, `Term`, `Var`) and concrete syntax tree nodes (`TermExpr`, `OrExpr`, `AndExpr`, `XorExpr`, `ParenTerm`, `NotTerm`, `VarVar`, `TrueConst`, `FalseConst`). It also covers their string serialization behavior via `__str__` and their visitor dispatch methods.

Sources: `[parser/ast.py:1-334]()`

---

## Base Interfaces and Inheritance Tree
The AST structure reflects the LL(1) grammar rules designed to eliminate left-recursion and establish operator precedence. The base classes act as typing interfaces (`Node`, `Expr`, `ExprPrime`, `Term`, and `Var`) from which all concrete nodes inherit.

```mermaid
classDiagram
    direction TB
    class Node ["Node"] {
        <<interface>>
    }
    class Expr ["Expr"] {
        <<interface>>
    }
    class ExprPrime ["ExprPrime"] {
        <<interface>>
    }
    class Term ["Term"] {
        <<interface>>
    }
    class Var ["Var"] {
        <<interface>>
    }

    Node <|-- Expr
    Node <|-- ExprPrime
    Node <|-- Term
    Term <|-- Var

    class TermExpr ["TermExpr"]
    class OrExpr ["OrExpr"]
    class AndExpr ["AndExpr"]
    class XorExpr ["XorExpr"]
    class ParenTerm ["ParenTerm"]
    class NotTerm ["NotTerm"]
    class VarVar ["VarVar"]
    class TrueConst ["TrueConst"]
    class FalseConst ["FalseConst"]

    Expr <|-- TermExpr
    ExprPrime <|-- OrExpr
    ExprPrime <|-- AndExpr
    ExprPrime <|-- XorExpr
    Term <|-- ParenTerm
    Term <|-- NotTerm
    Var <|-- VarVar
    Var <|-- TrueConst
    Var <|-- FalseConst
```
*Figure 1: AST Node Inheritance Hierarchy connecting logical syntax components to concrete classes in `parser/ast.py`.*

Sources: `[parser/ast.py:12-51]()`

---

## Expression and Operator Nodes
Concrete expression nodes represent the root expressions and chained operators parsed by the recursive descent parser.

* **`TermExpr`**: Represents a full expression starting with a `Term` followed by an optional `ExprPrime` tail `[parser/ast.py:56-66]`.
* **`OrExpr`**: Represents an alternation (`|`) chain element inheriting from `ExprPrime` `[parser/ast.py:94-105]`.
* **`AndExpr`**: Represents a conjunction (`&`) chain element inheriting from `ExprPrime` `[parser/ast.py:130-141]`.
* **`XorExpr`**: Represents an exclusive-or (`^`) chain element inheriting from `ExprPrime` `[parser/ast.py:166-177]`.

Each operator node holds a `first` attribute (a `Term`) and an optional `second` attribute (an `ExprPrime`), forming a linked structure for multi-operand operations.

Sources: `[parser/ast.py:56-200]()`

---

## Term and Variable Nodes
Terms handle nesting and prefix unary operations:

* **`ParenTerm`**: Wraps an inner `Expr` inside parentheses `[parser/ast.py:205-213]`.
* **`NotTerm`**: Wraps a target `Term` with a logical NOT (`!`) operation `[parser/ast.py:234-242]`.
* **`Var`**: Base interface for variables and constants `[parser/ast.py:47-51]`. Concrete implementations include `VarVar` (named variables), `TrueConst`, and `FalseConst` (boolean literals).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Parenthesized Expression"] -->|maps to| B["ParenTerm"]
        C["Negated Term"] -->|maps to| D["NotTerm"]
        E["Named Variable"] -->|maps to| F["VarVar"]
    end

    subgraph "Code Entity Space"
        B --> G["parser/ast.py:ParenTerm"]
        D --> H["parser/ast.py:NotTerm"]
        F --> I["parser/ast.py:VarVar"]
    end
```
*Figure 2: Mapping conceptual term types to concrete `mbased` AST classes.*

Sources: `[parser/ast.py:47-51]`, `[parser/ast.py:205-259]()`

---

## String Representation (`__str__`)
Every concrete AST node implements `__str__` to support round-trip serialization back to valid expression strings. This is heavily utilized during optimization passes like the SymPy and Z3 round-trips.

* `TermExpr.__str__`: Returns `f"{self.first} {self.second}"` if `self.second` is present; otherwise `str(self.first)` `[parser/ast.py:72-76]`.
* `OrExpr.__str__`: Formats as `f"| {self.first} {self.second}"` or `f"| {self.first}"` `[parser/ast.py:111-115]`.
* `AndExpr.__str__`: Formats as `f"& {self.first} {self.second}"` or `f"& {self.first}"` `[parser/ast.py:147-151]`.
* `XorExpr.__str__`: Formats as `f"^ {self.first} {self.second}"` or `f"^ {self.first}"` `[parser/ast.py:183-187]`.
* `ParenTerm.__str__`: Wraps the inner expression in parentheses: `f"({self.first})"` `[parser/ast.py:218-219]`.
* `NotTerm.__str__`: Prefixes with an exclamation mark: `f"!{self.first}"` `[parser/ast.py:247-248]`.

Sources: `[parser/ast.py:72-248]()`

---

## Visitor Dispatch Methods
All AST nodes implement the visitor pattern dispatch methods:
* `accept(self, v: Visitor)` `[parser/ast.py:78-80]()`
* `acceptParam(self, v: ParamVisitor[T], param: T)` `[parser/ast.py:81-83]()`
* `acceptRet(self, v: RetVisitor[R])` `[parser/ast.py:84-85]()`
* `acceptParamRet(self, v: RetParamVisitor[T, R], param: T)` `[parser/ast.py:86-88]()`

These methods delegate directly back to the corresponding visitor method (e.g., `v.visitTermExpr(self)`), enabling decoupled analysis and transformation passes across the AST.

Sources: `[parser/ast.py:78-89]()`

---

# Page: Visitor Pattern

# Visitor Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parser/ast.py](parser/ast.py)
- [parser/visitor.py](parser/visitor.py)

</details>



## Purpose and Scope

This page details the Visitor pattern implementation within the MBASED parser frontend. The visitor infrastructure decouples tree-traversal and analytical algorithms from the Abstract Syntax Tree (AST) node definitions. It defines four primary visitor variants (`Visitor`, `ParamVisitor`, `RetVisitor`, and `RetParamVisitor`) in `parser/visitor.py` [parser/visitor.py:1-187]() and pairs them with double-dispatch methods (`accept`, `acceptParam`, `acceptRet`, and `acceptParamRet`) implemented across all concrete AST classes in `parser/ast.py` [parser/ast.py:1-334]().

Sources: [parser/visitor.py:1-187](), [parser/ast.py:1-334]()

---

## Visitor Interfaces (`parser/visitor.py`)

The codebase defines four visitor base classes to accommodate different algorithmic requirements (such as state accumulation, value return, or parameter threading). Each visitor defines traversal hooks for every concrete AST node type (`TermExpr`, `OrExpr`, `AndExpr`, `XorExpr`, `ParenTerm`, `NotTerm`, `VarVar`, `TrueConst`, `FalseConst`).

### 1. `Visitor`
A standard traversal visitor that does not return values or accept parameters, returning `None`. Default implementations for container nodes (`TermExpr`, `OrExpr`, `AndExpr`, `XorExpr`, `ParenTerm`, `NotTerm`) automatically recurse into their child nodes by calling `.accept(self)` on them. Leaf nodes (`VarVar`, `TrueConst`, `FalseConst`) provide empty `pass` implementations.

Sources: [parser/visitor.py:21-60]()

### 2. `ParamVisitor[T]`
A parameterized visitor that accepts an extra context parameter of generic type `T` alongside the node during traversal. Like `Visitor`, container nodes forward the parameter recursively down the tree via `.accept(self, param)`, while leaf nodes are terminal.

Sources: [parser/visitor.py:62-102]()

### 3. `RetVisitor[R]`
A value-returning visitor utilizing `abc.abstractmethod` to enforce implementation of return methods for all node types, yielding a result of type `R`.

Sources: [parser/visitor.py:104-145]()

### 4. `RetParamVisitor[T, R]`
A combined visitor variant that accepts a parameter of type `T` and returns a value of type `R`, with all visit methods defined as abstract.

Sources: [parser/visitor.py:147-187]()

### Visitor Hierarchy Mapping

```mermaid
classDiagram
    direction TB
    class Visitor {
        +visitTermExpr(node: TermExpr) None
        +visitOrExpr(node: OrExpr) None
        +visitAndExpr(node: AndExpr) None
        +visitXorExpr(node: XorExpr) None
        +visitParenTerm(node: ParenTerm) None
        +visitNotTerm(node: NotTerm) None
        +visitVarVar(node: VarVar) None
        +visitTrueConst(node: TrueConst) None
        +visitFalseConst(node: FalseConst) None
    }
    class ParamVisitor~T~ {
        +visitTermExpr(node: TermExpr, param: T) None
        +visitOrExpr(node: OrExpr, param: T) None
        +visitAndExpr(node: AndExpr, param: T) None
        +visitXorExpr(node: XorExpr, param: T) None
        +visitParenTerm(node: ParenTerm, param: T) None
        +visitNotTerm(node: NotTerm, param: T) None
        +visitVarVar(node: VarVar, param: T) None
        +visitTrueConst(node: TrueConst, param: T) None
        +visitFalseConst(node: FalseConst, param: T) None
    }
    class RetVisitor~R~ {
        <<abstract>>
        +visitTermExpr(node: TermExpr) R
        +visitOrExpr(node: OrExpr) R
        +visitAndExpr(node: AndExpr) R
        +visitXorExpr(node: XorExpr) R
        +visitParenTerm(node: ParenTerm) R
        +visitNotTerm(node: NotTerm) R
        +visitVarVar(node: VarVar) R
        +visitTrueConst(node: TrueConst) R
        +visitFalseConst(node: FalseConst) R
    }
    class RetParamVisitor~T_R~ {
        <<abstract>>
        +visitTermExpr(node: TermExpr, param: T) R
        +visitOrExpr(node: OrExpr, param: T) R
        +visitAndExpr(node: AndExpr, param: T) R
        +visitXorExpr(node: XorExpr, param: T) R
        +visitParenTerm(node: ParenTerm, param: T) R
        +visitNotTerm(node: NotTerm, param: T) R
        +visitVarVar(node: VarVar, param: T) R
        +visitTrueConst(node: TrueConst, param: T) R
        +visitFalseConst(node: FalseConst, param: T) R
    }
```
Sources: [parser/visitor.py:1-187]()

---

## Dispatch Convention (`parser/ast.py`)

To invoke the correct visitor method based on the runtime type of an AST node without explicit type checking (`isinstance`), every node class implements four dispatch methods corresponding to the visitor variants.

| Dispatch Method | Target Visitor Interface | Return Type | Parameter Signature |
| :--- | :--- | :--- | :--- |
| `accept(v)` | `Visitor` | `None` | `v: Visitor` |
| `acceptParam(v, param)` | `ParamVisitor[T]` | `None` | `v: ParamVisitor[T], param: T` |
| `acceptRet(v)` | `RetVisitor[R]` | `R` | `v: RetVisitor[R]` |
| `acceptParamRet(v, param)` | `RetParamVisitor[T, R]` | `R` | `v: RetParamVisitor[T, R], param: T` |

### Concrete Implementation Example
In `TermExpr` [parser/ast.py:56-90](), the dispatch methods delegate execution back to the visitor instance by passing `self`:

```python
    def accept(self, v: Visitor) -> None:
        v.visitTermExpr(self)

    def acceptParam(self, v: ParamVisitor[T], param: T) -> None:
        v.visitTermExpr(self, param)

    def acceptRet(self, v: RetVisitor[R]) -> R:
        return v.visitTermExpr(self)

    def acceptParamRet(self, v: RetParamVisitor[T, R], param: T) -> R:
        return v.visitTermExpr(self, param)
```

Sources: [parser/ast.py:56-90]()

---

## Traversal and Data Flow Mechanics

The double-dispatch pattern initiates execution when a caller invokes an `accept*` method on an `Expr` or `Term` AST node. The node dispatches control to the visitor's corresponding `visit*` handler. For standard and parameterized visitors, the visitor implementation subsequently continues the recursive descent by calling `.accept*` on child nodes (`first` and `second`).

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant Node as "TermExpr"
    participant Vis as "Visitor"
    participant Child as "Term"

    Caller->>Node: accept(v)
    Note over Node, Vis: Double-dispatch phase
    Node->>Vis: visitTermExpr(self)
    Note over Vis: Default traversal execution
    Vis->>Child: accept(v)
    Child-->>Vis: visit child node
    Vis-->>Node: complete
    Node-->>Caller: return
```
Sources: [parser/ast.py:78-89](), [parser/visitor.py:26-30]()

---

# Page: Solver and Optimization Passes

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

# Page: Solver Pipeline

# Solver Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [solver/__init__.py](solver/__init__.py)
- [solver/verifier.py](solver/verifier.py)

</details>



The purpose of this section is to document the orchestration of AST transformation passes within the MBASED simplification engine. The solver infrastructure provides a modular pipeline to apply consecutive simplification passes to an Abstract Syntax Tree (`Expr`).

---

## Purpose and Scope

The solver module coordinates the execution of optimization and simplification strategies. Its primary component is the `Solver` class, which manages pass configurations, dynamically loads transformation modules, handles runtime errors during optimization, and provides hooks for future expression verification [solver/__init__.py:1-30](), [solver/verifier.py:1]().

Sources:
- `solver/__init__.py:1-30`
- `solver/verifier.py:1-2`

---

## The `Solver` Class and Pipeline Architecture

The `Solver` class is instantiated with a configuration list containing string identifiers of the passes to execute [solver/__init__.py:15-18](). 

```mermaid
graph TD
    A["Solver.__init__"] -->|"passes: list[str]"| B["Solver.run(ast: Expr)"]
    B --> C["Solver.get_module(name)"]
    C -->|"import_module"| D["mbased.solver.passes.*"]
    D --> E["m.run_pass(ast)"]
    E -->|"Transformed Expr"| B
    B -->|"Final Expr"| F[Output]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Control flow from natural language pipeline concept to code entities in `mbased.solver`.*

Sources:
- `solver/__init__.py:15-30`

---

## Dynamic Pass Loading

Rather than hardcoding dependencies, the `Solver` resolves and loads passes dynamically at runtime [solver/__init__.py:4-6](). 

The `get_module(name: str)` method appends the requested pass name to the package namespace (`mbased.solver.passes.{name}`) and invokes Python's standard `importlib.import_module` function [solver/__init__.py:19-21](). This decoupled architecture allows custom or third-party passes to be integrated into the pipeline simply by placing them in the `solver/passes/` package and passing their module names to the `Solver` constructor [solver/__init__.py:15-22]().

Sources:
- `solver/__init__.py:4-22`

---

## Pipeline Execution and Error Propagation

The core execution logic resides in `Solver.run(ast: Expr) -> Expr` [solver/__init__.py:23-30](). It processes the AST sequentially through each loaded pass module `m`:

1. It maps each pass name to its corresponding module via `map(self.get_module, self.passes)` [solver/__init__.py:24]().
2. For each module, it invokes the expected interface function `m.run_pass(ast)`, feeding the output AST into the next pass [solver/__init__.py:25-26]().
3. If an exception occurs during pass execution, it catches the error, prints diagnostic details to `sys.stderr`, and re-raises the exception to halt the pipeline [solver/__init__.py:25-29]().

```mermaid
sequenceDiagram
    participant U as User / Caller
    participant S as Solver
    participant M as Pass Module (m)

    U->>S: run(ast)
    loop For each pass name
        S->>S: get_module(name)
        S->>M: run_pass(ast)
        alt Success
            M-->>S: transformed ast
        else Exception
            M-->>S: raise Exception
            S->>S: Log to sys.stderr
            S-->>U: raise Exception
        end
    end
    S-->>U: final ast
```
*Figure 2: Sequence flow of `Solver.run` demonstrating error handling and AST propagation.*

Sources:
- `solver/__init__.py:23-30`

---

## The TODO Verifier

Verification of simplified boolean expressions is reserved for a future subsystem [solver/verifier.py:1](). The module `solver/verifier.py` currently exists as a placeholder containing a TODO comment [solver/verifier.py:1](), indicating where formal equivalence checking (e.g., via SMT solvers or truth table validation) between pre- and post-pass ASTs will be implemented.

Sources:
- `solver/verifier.py:1-2`

---

# Page: SymPy Simplification Pass

# SymPy Simplification Pass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [solver/passes/sympy_pass.py](solver/passes/sympy_pass.py)

</details>



## Purpose and Scope
This page details the implementation of the SymPy simplification pass within the MBASED optimization pipeline, located at `solver/passes/sympy_pass.py` [solver/passes/sympy_pass.py:1-149](). The pass translates an incoming Abstract Syntax Tree (AST) into SymPy boolean logic expressions, applies algebraic and logical simplification using SymPy's `sympy.simplify_logic`, and parses the resulting string back into a simplified AST via the project's Lexer and Parser components.

---

## Architecture and Data Flow

The SymPy simplification pass bridges the custom parser AST representation with SymPy's symbolic boolean algebra engine. 

```mermaid
graph TD
    A[""run_pass(ast: Expr)""] --> B[""SympyMappingVisitor""]
    B --> C[""TranslateToSympy""]
    C --> D[""sympy.simplify_logic""]
    D --> E[""String conversion & normalization""]
    E --> F[""Lexer.lex(simplifiedStr)""]
    F --> G[""Parser.parse(l.tokens)""]
    G --> H[""Return simplified Expr AST""]
    
    subclass A process
    subclass H process
```
*Figure 1: Data flow inside `solver/passes/sympy_pass.py`.*
Sources: `solver/passes/sympy_pass.py` [solver/passes/sympy_pass.py:23-41]()

---

## Key Classes and Functions

### `run_pass(ast: Expr) -> Expr`
The entry point for the SymPy simplification pass, defined at `solver/passes/sympy_pass.py` [solver/passes/sympy_pass.py:23-41](). It orchestrates the translation, simplification, and round-trip parsing process:
1. Instantiates `SympyMappingVisitor` to map all `VarVar` nodes into SymPy symbols [solver/passes/sympy_pass.py:24-26]().
2. Invokes `TranslateToSympy` using `acceptRet` to generate the equivalent SymPy expression [solver/passes/sympy_pass.py:28-30]().
3. Calls `sympy.simplify_logic` on the resulting `sympy.Basic` expression [solver/passes/sympy_pass.py:32]().
4. Normalizes SymPy's negation character (`~`) to the engine's expected format (`!`) [solver/passes/sympy_pass.py:33]().
5. Lexes and parses the resulting string back into an AST `Expr` object [solver/passes/sympy_pass.py:35-39]().

Sources: `solver/passes/sympy_pass.py` [solver/passes/sympy_pass.py:23-41]()

### `SympyMappingVisitor`
A visitor class inheriting from `Visitor` [mbased.parser.visitor.Visitor]() that traverses the AST to discover variables and map their names to `sympy.Symbol` instances.

- **Definition:** `solver/passes/sympy_pass.py` [solver/passes/sympy_pass.py:44-55]()
- **Behavior:** Overrides `visitVarVar` to populate `self.symbols` with unique `sympy.Symbol` instances keyed by variable names [solver/passes/sympy_pass.py:52-54]().

Sources: `solver/passes/sympy_pass.py` [solver/passes/sympy_pass.py:44-55]()

### `TranslateToSympy`
A visitor inheriting from `RetVisitor[sympy.Basic]` [mbased.parser.visitor.RetVisitor]() that translates the custom AST nodes directly into SymPy boolean algebra constructs (`Or`, `And`, `Xor`, `Not`, `sympy.true`, `sympy.false`).

- **Definition:** `solver/passes/sympy_pass.py` [solver/passes/sympy_pass.py:57-137]()
- **Key Methods:**
  - `visitTermExpr`, `visitOrExpr`, `visitAndExpr`, `visitXorExpr`: Evaluates first and second children recursively, constructing the appropriate binary logic operation in SymPy [solver/passes/sympy_pass.py:67-117]().
  - `visitParenTerm`: Unwraps parentheses by returning the inner expression's evaluated SymPy form [solver/passes/sympy_pass.py:119-120]().
  - `visitNotTerm`: Wraps the inner expression in `sympy.logic.boolalg.Not` [solver/passes/sympy_pass.py:123-124]().
  - `visitVarVar`: Fetches the corresponding `sympy.Symbol` from the symbol table [solver/passes/sympy_pass.py:127-128]().
  - `visitTrueConst` / `visitFalseConst`: Returns `sympy.true` or `sympy.false` [solver/passes/sympy_pass.py:130-136]().

Sources: `solver/passes/sympy_pass.py` [solver/passes/sympy_pass.py:57-137]()

---

## Round-Trip Lexer and Parser Integration

To return an AST conforming to the rest of the solver pipeline, `run_pass` serializes the simplified SymPy expression back to a string and parses it through the front-end components (`Lexer` and `Parser`).

```mermaid
graph LR
    A[""sympy.simplify_logic""] --> B[""str(simplifiedExpr)""]
    B --> C["replace('~', '!')"]
    C --> D[""Lexer.lex()""]
    D --> E[""Parser.parse()""]
    E --> F[""Expr AST""]
    
    subclass A process
    subclass F process
```
*Figure 2: Expression round-trip pipeline from SymPy output back to the AST.*
Sources: `solver/passes/sympy_pass.py` [solver/passes/sympy_pass.py:32-41]()

Sources: `solver/passes/sympy_pass.py` [solver/passes/sympy_pass.py:32-41]()

---

# Page: Z3 Simplification Pass

# Z3 Simplification Pass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [solver/passes/z3_pass.py](solver/passes/z3_pass.py)

</details>



The Z3 Simplification Pass leverages the Z3 Theorem Prover's internal simplification engine to optimize boolean Abstract Syntax Trees (ASTs). Implemented in `solver/passes/z3_pass.py:24-148]`, this pass converts an input `mbased` AST into Z3 expression references (`z3.ExprRef`), executes `z3.simplify()`, normalizes the resulting expression formatting (including HTML entity decoding and XOR re-formatting), and parses the text back into an optimized `mbased` AST.

Sources: `solver/passes/z3_pass.py:24-148]()`

---

## Pass Architecture and Pipeline Flow

The Z3 simplification workflow bridges the internal AST representation with Z3's solver expressions through a sequence of transformation steps. The diagram below illustrates how conceptual deobfuscation stages map to concrete code entities in `solver/passes/z3_pass.py`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input AST"] --> B["Symbol Collection"]
        B --> C["AST Translation"]
        C --> D["Z3 Theorem Prover Simplification"]
        D --> E["Output Normalization & Formatting"]
        E --> F["Lexing & Parsing Round-Trip"]
    end

    subgraph "Code Entity Space"
        A1["Expr AST Root"] --> B1["Z3MappingVisitor"]
        B1 --> C1["TranslateToZ3"]
        C1 --> D1["z3.simplify"]
        D1 --> E1["HTML Unescape & RegEx XOR Fixer"]
        E1 --> F1["Lexer & Parser"]
    end

    A ==> A1
    B ==> B1
    C ==> C1
    D ==> D1
    E ==> E1
    F ==> F1
```

Sources: `solver/passes/z3_pass.py:24-61]()`

---

## Pass Entry Point: `run_pass`

The module exposes a standard pass entry point function `run_pass(ast: Expr) -> Expr` conforming to the solver pass contract. It instantiates the mapping visitor, translates the AST, applies Z3 simplification, cleans up string representations, and re-parses the result.

```python
def run_pass(ast: Expr) -> Expr:
    v: Z3MappingVisitor = Z3MappingVisitor()
    ast.accept(v)

    t: TranslateToZ3 = TranslateToZ3(v.symbols)
    p: z3.ExprRef = ast.acceptRet(t)
    simplifiedExpr: z3.ExprRef = z3.simplify(p)
    ...
```

Sources: `solver/passes/z3_pass.py:24-61]()`

---

## Symbol Mapping: `Z3MappingVisitor`

Before translating expressions into Z3, variable declarations must be registered. The `Z3MappingVisitor` inherits from `Visitor` and traverses the AST to locate all `VarVar` nodes, binding each unique variable name to a `z3.Bool` variable instance stored in `self.symbols`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Vis["Traverse AST Variables"] --> Col["Extract Variable Names"]
        Col --> Z3Var["Instantiate z3.Bool Variables"]
    end

    subgraph "Code Entity Space"
        VisCode["Z3MappingVisitor.visitVarVar"] --> ColCode["node.name Lookup"]
        ColCode --> Z3VarCode["self.symbols[node.name] = z3.Bool(node.name)"]
    end

    Vis ==> VisCode
    Col ==> ColCode
    Z3Var ==> Z3VarCode
```

Sources: `solver/passes/z3_pass.py:64-71]()`

---

## AST Translation: `TranslateToZ3`

The `TranslateToZ3` class inherits from `RetVisitor[z3.ExprRef]` and recursively converts `mbased` AST nodes into native Z3 expression objects (`z3.ExprRef`). 

### Visitor Implementation Details

- **Binary Operations (`TermExpr`, `OrExpr`, `AndExpr`, `XorExpr`)**: Evaluates `first` and `second` sub-expressions recursively. If a second expression exists, it inspects its type to construct the corresponding Z3 operator (`z3.Or`, `z3.And`, or `z3.Xor`) [solver/passes/z3_pass.py:78-128]().
- **Unary Operations (`NotTerm`, `ParenTerm`)**: `NotTerm` wraps the inner expression in `z3.Not()`, while `ParenTerm` unwraps and delegates directly [solver/passes/z3_pass.py:130-136]().
- **Variables and Constants (`VarVar`, `TrueConst`, `FalseConst`)**: `VarVar` retrieves the pre-allocated `z3.Bool` from `self.symbols`, whereas constants map to `z3.BoolVal(True)` or `z3.BoolVal(False)` [solver/passes/z3_pass.py:138-148]().

Sources: `solver/passes/z3_pass.py:73-148]()`

---

## Output Normalization and Round-Trip Parsing

Because `z3.simplify()` returns a Z3 expression tree whose string representation may contain HTML entities (when `html_mode=True` is set) or non-standard XOR formatting, `run_pass` performs post-processing before returning a new `mbased` AST:

1. **HTML Unescaping & Operator Substitution**: Unescapes HTML entities and replaces Z3 Unicode symbols (such as logical OR `&#8744;` and logical AND `&#8743;`) with standard ASCII equivalents (`|`, `&`, `!`) [solver/passes/z3_pass.py:35-43]().
2. **XOR Re-Formatting**: Applies regular expression substitution to rewrite Z3's printed `Xor(A, B)` function calls into standard infix notation `A ^ B`, handling nested expressions iteratively [solver/passes/z3_pass.py:44-53]().
3. **Re-Lexing and Parsing**: Feeds the cleaned string through `Lexer` and `Parser` to produce a simplified `mbased` `Expr` AST [solver/passes/z3_pass.py:55-60]().

Sources: `solver/passes/z3_pass.py:32-61]()`

---

# Page: Writing a Custom Pass

# Writing Custo‎m Pass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/overview.png](.github/overview.png)
- [README.md](README.md)
- [solver/passes/example_pass.py](solver/passes/example_pass.py)
- [solver/passes/template_pass.py](solver/passes/template_pass.py)

</details>



## Purpose and Scope

This page covers the architecture, contracts, and implementation guidelines for writing custom simplification and analysis passes in MBASED. MBASED uses an optimization pass model akin to compiler frameworks like LLVM, where boolean expressions represented as Abstract Syntax Trees (`Expr`) are successively transformed, analyzed, or optimized [README.md:8-9](). 

---

## 1. The Pass Contract (`run_pass`)

To integrate a new pass into the MBASED solver infrastructure, the module must expose a primary entry point adhering to a strict function signature contract: `run_pass(ast: Expr) -> Expr` [README.md:9](). 

* **Input**: An `Expr` node representing the root of the parsed boolean expression AST [README.md:9]().
* **Output**: An `Expr` node representing the root of the transformed or analyzed AST [README.md:9](). It can mutate the existing tree in-place or return a newly constructed AST.

Sources: [README.md:8-9](), [solver/passes/template_pass.py:5-10]()

---

## 2. Reference Implementation Blueprints

Developers can use the provided reference files in the codebase as structural templates when designing new passes [README.md:9]().

### Template Pass (`template_pass.py`)
`solver/passes/template_pass.py` demonstrates the bare minimum structure required for a pass, instantiating a custom visitor subclassing `Visitor` and invoking it via `ast.accept(v)` [solver/passes/template_pass.py:5-14]().

```mermaid
graph TD
    A["run_pass(ast: Expr)"] --> B["TemplateVisitor()"]
    B --> C["ast.accept(v)"]
    C --> D["Return Modified ast"]

    subgraph "Code Entities"
        A
        B["TemplateVisitor"]
        C
        D
    end
```
Sources: [solver/passes/template_pass.py:5-14]()

### Example Pass (`example_pass.py`)
`solver/passes/example_pass.py` provides a concrete reference for performing both AST analysis and return-value traversal [solver/passes/example_pass.py:9-62](). It defines two visitors:
1. `SymbolSetBuilder`: Inherits from `Visitor` to collect unique variable symbols (`visitVar`) into a set [solver/passes/example_pass.py:25-32]().
2. `TranslationVisitor`: Inherits from `RetVisitor[str]` to serialize the AST back into a string format [solver/passes/example_pass.py:34-62]().

```mermaid
graph TD
    A["run_pass(ast: Expr)"] --> B["SymbolSetBuilder"]
    B --> C["ast.accept(v)"]
    A --> D["TranslationVisitor"]
    D --> E["ast.acceptRet(t)"]
    E --> F["Return String Representation"]

    subgraph "Code Entities"
        A
        B["SymbolSetBuilder"]
        D["TranslationVisitor"]
        C
        E
    end
```
Sources: [solver/passes/example_pass.py:9-62]()

---

## 3. Registering and Loading a New Pass

MBASED dynamically loads optimization passes from the `mbased.solver.passes` module namespace [README.md:9](). 

1. **Create the Pass File**: Place your new Python script containing the `run_pass(ast: Expr) -> Expr` function inside the `solver/passes/` directory [README.md:9]().
2. **Implement Visitors (Optional)**: Leverage the visitor patterns defined in `parser/visitor.py` (`Visitor`, `RetVisitor`, etc.) to traverse or transform node types (`AndExpr`, `OrExpr`, `Var`, etc.) [README.md:9]().
3. **Solver Integration**: The `Solver` class imports and executes passes dynamically [README.md:9](). Once placed in `solver/passes/`, configure the solver pipeline to include your pass module name.

Sources: [README.md:8-9](), [solver/passes/template_pass.py:1-14]()

---

## 4. Architecture Mapping: Natural Language to Code Entities

The following diagram bridges conceptual pass writing actions with their corresponding classes and functions in the codebase.

```mermaid
graph TB
    ConceptPass["Custom Pass Definition"] --> CodeRunPass["run_pass(ast: Expr) -> Expr"]
    ConceptTraversal["AST Tree Traversal"] --> CodeVisitor["Visitor / RetVisitor"]
    ConceptAnalysis["Symbol Extraction"] --> CodeSymBuilder["SymbolSetBuilder.visitVar"]
    ConceptSerialization["Expression Translation"] --> CodeTransVis["TranslationVisitor.visit*Expr"]

    subgraph "Natural Language Concepts"
        ConceptPass
        ConceptTraversal
        ConceptAnalysis
        ConceptSerialization
    end

    subgraph "Code Entity Space"
        CodeRunPass
        CodeVisitor
        CodeSymBuilder
        CodeTransVis
    end
```
Sources: [README.md:8-9](), [solver/passes/template_pass.py:5-14](), [solver/passes/example_pass.py:9-62]()

---

# Page: Encoding and Metrics Utilities

# Encoding and Metrics Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_coding.py](tests/test_coding.py)
- [utils/coding.py](utils/coding.py)
- [utils/metrics.py](utils/metrics.py)

</details>



The `utils/` directory provides essential utility components that bridge raw binary analysis data from Binary Ninja (such as Medium-Level Intermediate Language [MLIL] conditional statements) with the solver's expression parser, alongside mechanisms for quantifying boolean expression complexity. 

The encoding and decoding utilities convert complex, multi-variable MLIL conditional strings into clean boolean expressions using unique uppercase identifiers, allowing the simplification engine to process them cleanly before translating them back [utils/coding.py:7-202](). Meanwhile, the metrics utilities traverse abstract syntax tree (AST) nodes to count operators and variables, providing a concrete metric for measuring the effectiveness of obfuscation and simplification passes [utils/metrics.py:1-54]().

For deep technical details on expression translation and round-trip mapping, see [Dictionary Encoder/Decoder](#4.1). For details on AST complexity analysis using the visitor pattern, see [AST Metrics](#4.2).

```mermaid
graph TD
    MLILString[""MLIL If-String""] -->|Encodes via| DictEncoder[""DictionaryEncoder (utils/coding.py:81)""]
    DictEncoder -->|Uses| NameGen[""NameGenerator (utils/coding.py:7)""]
    DictEncoder -->|Produces| CleanExpr[""Clean Boolean AST String""]
    CleanExpr -->|Decodes via| DictDecoder[""DictionaryDecoder (utils/coding.py:146)""]
    DictDecoder -->|Restores| MLILString
```
*Sources: [utils/coding.py:7-146]()*

```mermaid
graph TD
    ASTNode[""Expression AST""] -->|Visited by| OpCount[""OpCounter (utils/metrics.py:7)""]
    ASTNode -->|Visited by| VarCount[""VarCounter (utils/metrics.py:43)""]
    OpCount -->|Counts| Ops[""OrExpr, AndExpr, XorExpr, NotTerm""]
    VarCount -->|Counts| Vars[""VarVar""]
```
*Sources: [utils/metrics.py:1-54]()*

Sources: [utils/coding.py:7-202](), [utils/metrics.py:1-54](), [tests/test_coding.py:1-79]()

---

# Page: Dictionary Encoder/Decoder

# Dictionary Encoder/Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_coding.py](tests/test_coding.py)
- [utils/coding.py](utils/coding.py)

</details>



## Purpose and Scope

The Dictionary Encoder/Decoder subsystem, implemented in `[utils/coding.py:1-203]`, provides the vital translation bridge between raw Medium-Level Intermediate Language (MLIL) conditional strings (or other control-flow statements) and the abstract boolean variable space required by the parser, solver, and optimization passes in `mbased`. 

Because solvers and logic simplification engines (such as SymPy and Z3) operate on clean boolean formulas rather than complex compiler IR expressions (e.g., `[ebp_1 + 0x14].b == 0`), the encoder replaces unique sub-expressions with uppercase alphabetical identifiers (`A`, `B`, `C`, etc.). The decoder subsequently maps the simplified boolean output back to the original MLIL representation using a stored dictionary mapping.

---

## Architecture and Data Flow

The pipeline transforms raw MLIL condition strings into clean logical representations for optimization, and then restores them. The following diagram illustrates the data flow through `DictionaryEncoder`, `NameGenerator`, and `DictionaryDecoder`:

```mermaid
graph TD
    subgraph "Natural Language Space"
        MLIL["MLIL If-String\n[utils/coding.py:102-140]()"]
    end

    subgraph "Encoding Phase"
        Encoder["DictionaryEncoder.encode()\n[utils/coding.py:102-140]()"]
        NameGen["NameGenerator.generate_name()\n[utils/coding.py:33-60]()"]
        UpperCase["NameGenerator.generate_unique_uppercase_string()\n[utils/coding.py:61-76]()"]
    end

    subgraph "Abstract Code Entity Space"
        EncodedStr["Abstract Boolean String\ne.g., ( A | ! A & ! B ) | ! C"]
        Dict["Generated Dictionary Keys\n[utils/coding.py:30-31]()"]
    end

    subgraph "Decoding Phase"
        Decoder["DictionaryDecoder.decode()\n[utils/coding.py:148-202]()"]
        Decoded["Original MLIL Condition\n[utils/coding.py:202-202]()"]
    end

    MLIL --> Encoder
    Encoder --> NameGen
    NameGen --> UpperCase
    NameGen --> Dict
    Encoder --> EncodedStr
    EncodedStr --> Decoder
    Dict --> Decoder
    Decoder --> Decoded
```
*Sources: [utils/coding.py:1-202](), [tests/test_coding.py:1-79]()*

---

## Component Breakdown

### NameGenerator

The `NameGenerator` class (`[utils/coding.py:7-79]`) is responsible for generating unique uppercase strings (`A`, `B`, `C`, ..., `Z`, `AA`, `AB`, ...) via `itertools.product` (`[utils/coding.py:61-76]()`) and maintaining a state dictionary (`self.generated_dictionary_keys`) mapping original conditional expressions to their generated symbolic names (`[utils/coding.py:30-31]()`).

When `generate_name(conditional: str)` is invoked (`[utils/coding.py:33-60]()`):
1. It normalizes inequality operators by substituting `!=` with `==` to treat negated conditions symmetrically (`[utils/coding.py:47]()`).
2. It checks if the condition already exists in `self.generated_dictionary_keys` (`[utils/coding.py:48]()`).
3. If new, it pulls the next unique uppercase string from `generate_unique_uppercase_string()` (`[utils/coding.py:50]()`).
4. If the original condition utilized an inequality (`!=`), it prefixes the assigned variable with a logical negation operator (`! `) (`[utils/coding.py:52-53]()`).

Sources: `[utils/coding.py:7-79]()`

---

### DictionaryEncoder

The `DictionaryEncoder` class (`[utils/coding.py:81-144]`) handles the parsing and tokenization of raw MLIL conditional strings. 

The `encode(mlil_if_string: str)` method performs the following operations:
1. Extracts the primary condition substring enclosed within the outer parentheses of the MLIL string by finding the first `(` and last `)` indices (`[utils/coding.py:117-120]()`).
2. Splits the condition using a regular expression that targets logical operators and grouping symbols: `r"(\|\||&&|!(?!\=)|\(|\)"` (`[utils/coding.py:122-123]()`).
3. Iterates through the split tokens, mapping `||` to `|`, `&&` to `&`, and delegating sub-expressions to an instance of `NameGenerator` (`[utils/coding.py:128-139]()`).
4. Joins the resulting encoded tokens into a single standardized string (`[utils/coding.py:140]()`).

Sources: `[utils/coding.py:81-144]()`

---

### DictionaryDecoder

The `DictionaryDecoder` class (`[utils/coding.py:146-203]`) accepts the symbol mapping generated during encoding and reverses the process on simplified abstract expressions.

The `decode(encoded_str: str)` method operates as follows:
1. Tokenizes the simplified string using `r"(\w+|\|\||&&|[!()&|])"` (`[utils/coding.py:173-174]()`).
2. Iterates through the token stream, mapping `|` back to `||` and `&` back to `&&` (`[utils/coding.py:179-185]()`).
3. Handles logical negation (`!`) tokens by looking up the corresponding key in the mapping dictionary and adjusting `==` back to `!=` where appropriate (`[utils/coding.py:186-193]()`).
4. Reconstructs and returns the fully qualified original conditional statement (`[utils/coding.py:195-202]()`).

Sources: `[utils/coding.py:146-202]()`

---

## Verification and Testing

The correctness of the encoding and decoding round-trip is verified through unit tests located in `[tests/test_coding.py:1-79]()`. The test suite validates complex nested MLIL conditions containing logical disjunctions, conjunctions, and comparison operators.

The following diagram maps test entities in the test suite to their corresponding implementation classes in `utils/coding.py`:

```mermaid
graph TD
    subgraph "Test Code Entity Space"
        TestEnc["TestDictionaryEncoder\n[tests/test_coding.py:8-35]()"]
        TestDec["TestDictionaryDecoder\n[tests/test_coding.py:37-79]()"]
    end

    subgraph "Implementation Code Entity Space"
        EncoderImpl["DictionaryEncoder\n[utils/coding.py:81-144]()"]
        DecoderImpl["DictionaryDecoder\n[utils/coding.py:146-202]()"]
        NameGenImpl["NameGenerator\n[utils/coding.py:7-79]()"]
    end

    TestEnc --> EncoderImpl
    TestDec --> DecoderImpl
    EncoderImpl --> NameGenImpl
    DecoderImpl --> EncoderImpl
```
*Sources: [tests/test_coding.py:1-79](), [utils/coding.py:7-202]()*

---

# Page: AST Metrics

# AST Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_metrics.py](tests/test_metrics.py)
- [utils/metrics.py](utils/metrics.py)

</details>



The purpose and scope of `utils/metrics.py` is to provide AST visitor implementations that quantify the complexity of boolean expressions. By counting operators and variables via `OpCounter` and `VarCounter`, the framework measures the effectiveness of obfuscation and simplification passes.

Sources: `[utils/metrics.py:1-54]()`, `[tests/test_metrics.py:1-17]()`

## OpCounter Implementation

The `OpCounter` class inherits from `Visitor` and traverses the Abstract Syntax Tree to count boolean operator nodes (`OrExpr`, `AndExpr`, `XorExpr`, and `NotTerm`) [utils/metrics.py:7-41]().

```python
class OpCounter(Visitor):
    def __init__(self) -> None:
        self._count: int = 0
    
    def getCount(self) -> int:
        return self._count
    
    @override
    def visitOrExpr(self, node: OrExpr) -> None:
        self._count += 1
        node.first.accept(self)
        if node.second:
            node.second.accept(self)
...
```

The visitor increments an internal counter (`self._count`) each time it encounters a binary or unary logical operator and recursively visits sub-expressions.

```mermaid
graph TD
    OpCounter["OpCounter"] -->|visits| OrExpr["OrExpr"]
    OpCounter -->|visits| AndExpr["AndExpr"]
    OpCounter -->|visits| XorExpr["XorExpr"]
    OpCounter -->|visits| NotTerm["NotTerm"]
    OrExpr -->|increments| Count["OpCounter._count"]
    AndExpr -->|increments| Count
    XorExpr -->|increments| Count
    NotTerm -->|increments| Count
```
*Figure 1: OpCounter bridging conceptual operator counting to `mbased.parser.visitor.Visitor` implementations.*

Sources: `[utils/metrics.py:7-42]()`, `[mbased/parser/visitor.py:1-10]()`

## VarCounter Implementation

The `VarCounter` class tracks the number of variable references (`VarVar`) present within an expression tree [utils/metrics.py:43-54](). 

```python
class VarCounter(Visitor):
    """Counts the number of boolean operators visited"""

    def __init__(self) -> None:
        self._count: int = 0

    def getCount(self) -> int:
        return self._count

    @override
    def visitVarVar(self, node: "VarVar") -> None:
        self._count += 1
```

By overriding `visitVarVar`, `VarCounter` isolates leaf variable occurrences during the traversal.

```mermaid
graph TD
    VarCounter["VarCounter"] -->|visits| VarVar["VarVar"]
    VarVar -->|increments| VarCount["VarCounter._count"]
```
*Figure 2: VarCounter bridging variable occurrence analysis to `mbased.parser.ast.VarVar` nodes.*

Sources: `[utils/metrics.py:43-54]()`, `[mbased/parser/ast.py:1-50]()`

## Quantifying Simplification and Obfuscation

Metrics collected by `OpCounter` and `VarCounter` allow the evaluation pipeline (`experiments/`) to score expressions before and after transformations. 

- **Obfuscation Effectiveness**: An increase in operator count (`OpCounter`) and unique variable references (`VarCounter`) indicates successful expansion or Mixed Boolean-Arithmetic (MBA) substitution.
- **Simplification Effectiveness**: A decrease in operator count confirms that optimization passes like `SymPy` or `Z3` successfully reduced logical redundancy.

Sources: `[utils/metrics.py:7-54]`, `[tests/test_metrics.py:8-17]()`

## Test Coverage

The behavior of `OpCounter` is verified in `tests/test_metrics.py` [tests/test_metrics.py:8-17]() where an expression string `!(A & !B | C)` is parsed into an AST and evaluated:

```python
class TestCount(TestCase):
    def test_counter(self) -> None:
        p: Parser = Parser()
        tree: Expr = p.parse(["!", "(", "A", "&", "!", "B", "|", "C", ")", "<EOF>"])
        counter: OpCounter = OpCounter()
        self.assertEqual(counter.getCount(), 0)

        tree.accept(counter)

        self.assertEqual(counter.getCount(), 4)
```

Sources: `[tests/test_metrics.py:1-17]()`, `[utils/metrics.py:7-42]()`

---

# Page: Experiments and Evaluation

# Experiments and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/experiment.py](experiments/experiment.py)
- [run_experiment.py](run_experiment.py)

</details>



The experiments and evaluation module provides a benchmarking harness designed to assess the effectiveness of `mbased` optimization passes against synthetically generated boolean expressions and mixed boolean-arithmetic (MBA) obfuscations. This harness measures operation and variable counts across different stages of the pipeline: original expressions, obfuscated expressions, and simplified expressions [experiments/experiment.py:27-97](). 

For full technical details on random expression synthesis and substitution rules, see [Expression Generation and MBA Obfuscation](#5.1). For details on pipeline execution metrics and command-line visualization, see [Running Experiments and Plotting](#5.2).

## 5.1. Expression Generation and MBA Obfuscation

The experimentation harness relies on automated synthesis of boolean expressions and subsequent transformation using mixed boolean-arithmetic (MBA) obfuscation rules inspired by Obfuscator-LLVM. Random expressions are generated with a scaling number of variables $n$, parsed into abstract syntax trees (ASTs), and then subjected to instruction substitution before being passed into the `mbased` solver pipeline [experiments/experiment.py:47-75]().

```mermaid
graph TD
    sub51[""BooleanGenerator Synth [experiments/experiment.py:47]()""] --> ast51[""Parser AST [experiments/experiment.py:60]()""]
    ast51 --> obf51[""MBAObfuscator [experiments/experiment.py:68]()""]
    obf51 --> solver51[""Solver Pipeline [experiments/experiment.py:75]()""]
```
*Figure 5.1: Expression Generation and Obfuscation Pipeline.*

For details, see [Expression Generation and MBA Obfuscation](#5.1).

Sources: `experiments/experiment.py:47-75`

## 5.2. Running Experiments and Plotting

The benchmarking framework is orchestrated via `run_experiment()` in `experiments/experiment.py`, which iterates variable counts from $2$ to $n$, collects metrics using `OpCounter` and `VarCounter` visitors, and aggregates tuples containing performance data [experiments/experiment.py:15-95](). The command-line interface in `run_experiment.py` consumes these results to render comparative bar charts and line plots using `matplotlib` [run_experiment.py:8-129]().

```mermaid
graph TD
    cli52[""CLI Arguments [run_experiment.py:102]()""] --> exp52[""run_experiment [experiments/experiment.py:27]()""]
    exp52 --> metrics52[""OpCounter & VarCounter [experiments/experiment.py:15]()""]
    metrics52 --> plot52[""generate_plot [run_experiment.py:8]()""]
    plot52 --> matplotlib52[""matplotlib.pyplot [run_experiment.py:46]()""]
```
*Figure 5.2: Experiment Execution and Plotting Architecture.*

For details, see [Running Experiments and Plotting](#5.2).

Sources: `experiments/experiment.py:15-95`, `run_experiment.py:8-130`

---

# Page: Expression Generation and MBA Obfuscation

# Expression Generation and MBA Obfuscation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/generator.py](experiments/generator.py)
- [experiments/obfuscator.py](experiments/obfuscator.py)

</details>



## Purpose and Scope
This section details the mechanisms for synthetic boolean expression generation and mixed-boolean arithmetic (MBA) instruction substitution within the MBASED framework. The utilities provided in `experiments/generator.py` and `experiments/obfuscator.py` enable automated testing, benchmarking, and validation of the solver pipeline by producing randomized boolean expressions and applying obfuscation rules adapted from the Obfuscator-LLVM project.

---

## 1. Random Boolean Expression Generation

The `BooleanGenerator` class, defined in `experiments/generator.py`, synthesizes randomized boolean expressions with configurable variable counts. This component acts as the foundational source of test expressions for evaluation harnesses.

### Initialization and Configuration
`BooleanGenerator` accepts an optional random seed to ensure deterministic expression generation across test runs `[experiments/generator.py:10-15]()`. It initializes an internal `random.Random` instance and defines the core binary boolean operator set:
* Disjunction (`|`)
* Conjunction (`&`)
* Exclusive-Or (`^`)

### Expression Synthesis Algorithm
The `generate_expr(n: int)` method constructs an AST-compatible string representation containing $n$ distinct variables `[experiments/generator.py:16-60]`:
1. **Name Generation**: Leverages `NameGenerator` from `mbased.utils.coding` to supply unique uppercase variable identifiers (`[experiments/generator.py:23]()`).
2. **Prefix Options**: Randomly decides whether to prepend an initial opening parenthesis or a logical negation (`!`) operator to the first term (`[experiments/generator.py:28-33]()`).
3. **Iterative Expansion**: Loops $n-1$ times to append operators, optional negations, random variables, and matching parentheses based on probabilistic coin flips (`[experiments/generator.py:35-54]()`).
4. **Parenthesis Balancing**: Automatically closes any remaining open parentheses at the termination of the loop before joining tokens into a single space-separated expression string (`[experiments/generator.py:55-59]`).

Sources: `[experiments/generator.py:1-65]()`

---

## 2. MBA Instruction Substitution Rules

The `MBAObfuscator` class implements an AST transformation visitor derived from `RetVisitor[Node]` (`[experiments/obfuscator.py:29]()`). It applies mixed-boolean arithmetic instruction-substitution rules inspired by the Obfuscator-LLVM project to increase expression complexity.

### Visitor Execution Flow
The `obfuscate(ast: Expr, n: int = 1)` method iteratively applies the visitor rules across the AST for $n$ passes (`[experiments/generator.py:30-40]()`):

```mermaid
graph TD
    sub51_start["Start Ast"] --> sub51_loop["Loop N Times"]
    sub51_loop --> sub51_accept["ast.acceptRet(self)"]
    sub51_accept --> sub51_check{"More Passes?"}
    sub51_check -->|Yes| sub51_loop
    sub51_check -->|No| sub51_end["Return Obfuscated AST"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Iterative MBA Obfuscation Pipeline.*

Sources: `[experiments/obfuscator.py:29-40]()`

### AST Transformation Rules
When visiting a `TermExpr`, the obfuscator inspects the secondary term node type and substitutes standard boolean operations with complex mixed-boolean arithmetic equivalents (`[experiments/obfuscator.py:43-64]()`):

| Original Operation | Obfuscated MBA Form | Code Implementation |
| :--- | :--- | :--- |
| Disjunction ($b \lor c$) | $(b \land c) \lor (b \oplus c)$ | `[experiments/obfuscator.py:47-52]()` |
| Conjunction ($b \land c$) | $(b \oplus \neg c) \land b$ | `[experiments/obfuscator.py:53-57]()` |
| Exclusive-Or ($a \oplus b$) | $(\neg a \land b) \lor (a \land \neg b)$ | `[experiments/obfuscator.py:58-63]()` |

All other node visitors (`OrExpr`, `AndExpr`, `XorExpr`, `ParenTerm`, `NotTerm`, `VarVar`, `TrueConst`, `FalseConst`) recursively traverse children to maintain AST structural integrity (`[experiments/obfuscator.py:65-102]()`).

Sources: `[experiments/obfuscator.py:1-102]()`

---

## 3. Code Entity Mapping

To bridge the conceptual pipeline of test generation and obfuscation with concrete implementation artifacts, the following diagram maps system-level concepts to their respective code modules and classes.

```mermaid
graph TD
    sub51_gen_concept["Random Expression Generation"] --> sub51_gen_class["BooleanGenerator in experiments/generator.py"]
    sub51_gen_class --> sub51_gen_meth["generate_expr()"]
    
    sub51_obf_concept["MBA Obfuscation Rules"] --> sub51_obf_class["MBAObfuscator in experiments/obfuscator.py"]
    sub51_obf_class --> sub51_obf_vis["visitTermExpr() / RetVisitor[Node]"]

    sub51_gen_meth --> sub51_ast["mbased.parser.ast.Expr"]
    sub51_obf_vis --> sub51_ast

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Conceptual to Code Entity Mapping for Generator and Obfuscator.*

Sources: `[experiments/generator.py:10-60]()`, `[experiments/obfuscator.py:29-102]()`

---

# Page: Running Experiments and Plotting

# Running Experiments and Plotting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/experiment.py](experiments/experiment.py)
- [run_experiment.py](run_experiment.py)

</details>



## Purpose and Scope
This page details the experimental evaluation harness implemented in `experiments/experiment.py` [experiments/experiment.py:1-97]() and the command-line execution and visualization interface in `run_experiment.py` [run_experiment.py:1-129](). These components allow developers to benchmark the deobfuscation and simplification engine against randomly generated boolean expressions subjected to Mixed Boolean-Arithmetic (MBA) obfuscation, collecting quantitative metrics on operation and variable counts and plotting them via `matplotlib`.

---

## 1. The `run_experiment` Pipeline and Metrics Tuple

The core experimental logic resides in `experiments/experiment.py`, which coordinates expression generation, parsing, obfuscation, solving, and metric evaluation across a scaling variable range $n$.

### Key Functions

*   `count_ops(ast: Expr) -> int`: Instantiates an `OpCounter` visitor, accepts it into the AST, and retrieves the total operation count [experiments/experiment.py:15-19]().
*   `count_vars(ast: Expr) -> int`: Instantiates a `VarCounter` visitor, accepts it into the AST, and retrieves the unique variable count [experiments/experiment.py:21-25]().
*   `run_experiment(passes: list[str], n: int = 100) -> list[...]`: Executes the pipeline for variable counts ranging from `2` to `n` [experiments/experiment.py:27-97]().

### Pipeline Execution Flow per Iteration ($i$)
1.  **Generation**: A random boolean expression is generated using `BooleanGenerator().generate_expr(i)` [experiments/experiment.py:47-54]().
2.  **Parsing**: The string is tokenized with `Lexer` and parsed into an AST (`orig_ast`) via `Parser` [experiments/experiment.py:56-60]().
3.  **Original Metrics**: Counts operations (`orig_op_count`) and variables (`orig_var_count`) [experiments/experiment.py:63-66]().
4.  **Obfuscation**: Applies MBA obfuscation rules via `MBAObfuscator().obfuscate(orig_ast)` to produce `obf_ast`, followed by metric collection (`obf_op_count`, `obf_var_count`) [experiments/experiment.py:68-73]().
5.  **Simplification**: Runs the configured solver passes via `Solver(passes).run(obf_ast)` to produce `simplified_ast`, followed by final metric collection (`simplified_op_count`, `simplified_var_count`) [experiments/experiment.py:75-80]().
6.  **Data Recording**: Appends a 10-element metrics tuple to the results list [experiments/experiment.py:82-95]().

### The Metrics Tuple Structure
`run_experiment` returns a list of tuples containing:
```python
(
    i,                     # Variable count n
    orig_ast,              # Original AST expression string/object
    orig_op_count,         # Original operation count
    orig_var_count,        # Original variable count
    obf_ast,               # Obfuscated AST expression string/object
    obf_op_count,          # Obfuscated operation count
    obf_var_count,         # Obfuscated variable count
    simplified_ast,        # Simplified AST expression string/object
    simplified_op_count,   # Simplified operation count
    simplified_var_count   # Simplified variable count
)
```
*[experiments/experiment.py:82-95]()*.

Sources: `[experiments/experiment.py:1-97]()`

---

## 2. CLI and Visualization with Matplotlib

The `run_experiment.py` script serves as the command-line interface for triggering experiments and rendering comparative graphs [run_experiment.py:1-129]().

### Command-Line Arguments
Parsed via `argparse` [run_experiment.py:102-116]():
*   `--plot`: A boolean flag that triggers `generate_plot(res)` upon experiment completion [run_experiment.py:105-107]().
*   `--npasses`: Specifies an integer limit for variable scaling in `run_experiment` [run_experiment.py:109-114]().

### Visualization Architecture (`generate_plot`)
When `--plot` is supplied, `generate_plot(res)` extracts metrics and constructs a $2 \times 2$ subplot layout using `matplotlib.pyplot` and `numpy` [run_experiment.py:8-98]():

```
+-----------------------------------+-----------------------------------+
| Ax1: Number Operations (Bar)      | Ax3: Number Operations (Line)     |
+-----------------------------------+-----------------------------------+
| Ax2: Number Variables (Bar)       | Ax4: Number Variables (Line)      |
+-----------------------------------+-----------------------------------+
```

*   **Bar Charts (`axes[0, 0]` and `axes[1, 0]`):** Grouped bar charts comparing `Obfuscated` vs `Simplified` counts across each test iteration ($N=i$) with bar labels and rotated x-ticks [run_experiment.py:46-74]().
*   **Line Plots (`axes[0, 1]` and `axes[1, 1]`):** Continuous trend lines displaying complexity changes across the experiment range [run_experiment.py:76-96]().

Sources: `[run_experiment.py:1-129]()`

---

## 3. End-to-End Experiment and Plotting Architecture

The following diagram maps the execution flow from CLI invocation through experiment runner stages to plotting output, highlighting key code entities.

```mermaid
graph TD
    CLI["run_experiment.py (__main__)"] -->|parses args| ArgParse["argparse.ArgumentParser"]
    ArgParse -->|"--npasses, default"| ExpRunner["experiments/experiment.py: run_experiment()"]
    
    subgraph ExperimentPipeline ["Experiment Pipeline"]
        ExpRunner -->|instantiates| BG["BooleanGenerator"]
        ExpRunner -->|tokenizes/parses| Parse["Lexer & Parser"]
        ExpRunner -->|measures orig| Met1["OpCounter & VarCounter"]
        ExpRunner -->|obfuscates| Obf["MBAObfuscator"]
        ExpRunner -->|measures obf| Met2["OpCounter & VarCounter"]
        ExpRunner -->|solves| Sol["Solver (passes)"]
        ExpRunner -->|measures simp| Met3["OpCounter & VarCounter"]
    end
    
    ExpRunner -->|returns tuple list| CLI
    CLI -->|"--plot flag"| Plotter["run_experiment.py: generate_plot()"]
    Plotter -->|renders 2x2 layout| Matplotlib["matplotlib.pyplot.subplots"]
    
    style CLI fill:#fff,stroke:#000,stroke-width:1px
    style ExpRunner fill:#fff,stroke:#000,stroke-width:1px
    style Plotter fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `[experiments/experiment.py:27-97](), [run_experiment.py:8-129]()`

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [tests/test_lex.py](tests/test_lex.py)

</details>



## Purpose and Scope
This page provides an overview of the development workflow for MBASED, covering testing strategies, continuous integration (CI) and code health enforcement, and sample binaries used to test deobfuscation within Binary Ninja. 

As a parent page, this section offers a high-level summary. For comprehensive details, refer to the following child pages:
- [Test Suite](#6.1) — Detailed coverage of `unittest`-based tests in `tests/` [tests/test_lex.py:1-37]() covering lexer, parser, coding, and metrics.
- [CI and Code Health](#6.2) — GitHub Actions workflow configuration in `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-27](), code formatting checks via `ruff`, and pull request guidelines.
- [Example Binaries](#6.3) — Overview of sample C programs (`examples/fib.c` and `examples/fact.c`) used for evaluating deobfuscation performance inside Binary Ninja.

```
+-------------------------------------------------------+
|               Development Workflow                    |
+-------------------------------------------------------+
  |                   |                   |
  v                   v                   v
+---------------+   +---------------+   +---------------+
|  Test Suite   |   |CI & Code Health|  |Example Binaries|
|  (tests/*)    |   |(.github/ci.yml)|  | (examples/*)  |
+---------------+   +---------------+   +---------------+
```

Sources: [.github/workflows/ci.yml:1-27](), [tests/test_lex.py:1-37]()

---

## 6.1 Test Suite
The MBASED test suite relies on Python's built-in `unittest` framework to validate core engine components, including lexing, parsing, coding utilities, and metric evaluations [tests/test_lex.py:1-37](). Tests are located in the `tests/` directory and ensure that boolean transformations, tokenization, and AST traversals remain stable across code changes.

For detailed instructions on running tests, assertions, and adding new test cases, see the child page [Test Suite](#6.1).

Sources: [tests/test_lex.py:1-37]()

---

## 6.2 CI and Code Health
Code quality and formatting are automatically enforced via GitHub Actions [.github/workflows/ci.yml:1-27](). The CI pipeline runs on push and pull request events for Python 3.13, installing dependencies and checking code formatting using `ruff` [.github/workflows/ci.yml:1-27](). Additionally, contributions follow the standard pull request template [.github/PULL_REQUEST_TEMPLATE.md:1-19]() to ensure clear summaries and test plans.

```
+-------------------------------------------------------------+
|                  GitHub Actions Workflow                    |
|                (.github/workflows/ci.yml)                   |
+-------------------------------------------------------------+
                              |
                              v
                   +---------------------+
                   |   lint (job)        |
                   |   - setup python    |
                   |   - install ruff    |
                   |   - ruff format     |
                   +---------------------+
```

For more information on linting rules and contribution guidelines, see [CI and Code Health](#6.2).

Sources: [.github/workflows/ci.yml:1-27](), [.github/PULL_REQUEST_TEMPLATE.md:1-19]()

---

## 6.3 Example Binaries
To validate real-world deobfuscation performance, MBASED includes sample C programs (`examples/fib.c` and `examples/fact.c`) compiled with mixed boolean-arithmetic obfuscations. These binaries serve as manual testing targets inside Binary Ninja, allowing the plugin background task to parse Medium-Level Intermediate Language (MLIL) instructions and apply simplification passes.

For information on compiling and testing against these binaries, see [Example Binaries](#6.3).

Sources: [tests/test_lex.py:1-37]()

---

# Page: Test Suite

# Test Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_coding.py](tests/test_coding.py)
- [tests/test_lex.py](tests/test_lex.py)
- [tests/test_metrics.py](tests/test_metrics.py)
- [tests/test_parse.py](tests/test_parse.py)
- [utils/coding.py](utils/coding.py)

</details>



## Purpose and Scope
The `tests/` directory houses the unit test suite for MBASED, built on Python's built-in `unittest` framework. This test suite verifies the correctness of the core compilation and deobfuscation pipeline components, including string tokenization (`parser/lex.py`), recursive descent parsing (`parser/parse.py`), variable encoding/decoding (`utils/coding.py`), and abstract syntax tree complexity measurement (`utils/metrics.py`). This page details the structure of each test module, data flows, and test execution procedures.

---

## Running the Test Suite
To run the full test suite across all modules, invoke Python's unittest discovery mechanism from the root repository directory:

```bash
python -m unittest discover -s tests
```

Individual test modules can also be executed directly:
```bash
python -m unittest tests/test_lex.py
python -m unittest tests/test_parse.py
python -m unittest tests/test_coding.py
python -m unittest tests/test_metrics.py
```

Sources: [tests/test_lex.py:1-37](), [tests/test_parse.py:1-64](), [tests/test_coding.py:1-79](), [tests/test_metrics.py:1-17]()

---

## Lexer Unit Tests
The `TestLexer` class inside `tests/test_lex.py` validates the tokenization behavior of the `Lexer` class. It submits various string expressions containing logical operators (`|`, `&`, `^`, `!`, parentheses, and literals) and asserts that the resulting token stream matches the expected list, always terminated by the `<EOF>` token.

```python
class TestLexer(unittest.TestCase):
    def test_or(self) -> None:
        prog = "A|B"
        l: Lexer = Lexer()
        l.lex(prog)
        self.assertEqual(l.getTokens(), ["A", "|", "B", "<EOF>"])
...
```

The test cases verify:
* Basic OR (`A|B`) [tests/test_lex.py:6-10]()
* Basic AND (`A & C`) [tests/test_lex.py:12-16]()
* Exclusive OR (`A ^ B`) [tests/test_lex.py:18-22]()
* Logical NOT (`! A`) [tests/test_lex.py:24-28]()
* Complex mixed expressions (`(A & B) | !C & t ^ f`) [tests/test_lex.py:30-37]()

```mermaid
graph TD
    sub5["TestLexer.test_lex"] -->|"(A & B) | !C & t ^ f"| l_class["Lexer.lex"]
    l_class --> tokens["getTokens()"]
    tokens -->|'["(", "A", "&", "B", ")", "|", "!", "C", "&", "t", "^", "f", "<EOF>"]'| assert["TestCase.assertEqual"]
    
    style sub5 fill:none,stroke:#000,stroke-width:2px
    style l_class fill:none,stroke:#000,stroke-width:2px
    style tokens fill:none,stroke:#000,stroke-width:2px
    style assert fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Lexer tokenization verification data flow.*

Sources: [tests/test_lex.py:1-37]()

---

## Parser Unit Tests
The `TestParse` class inside `tests/test_parse.py` tests the LL(1) recursive descent `Parser` [parser/parse.py](). It consumes token lists (typically generated by the lexer or hand-crafted) and evaluates the generated AST representation using its `__str__` method.

Key test methods include:
* `test_or()`: Evaluates `["A", "|", "B", "<EOF>"]` yielding `"A | B"` [tests/test_parse.py:8-15]().
* `test_and()`: Evaluates `["A", "&", "B", "<EOF>"]` yielding `"A & B"` [tests/test_parse.py:17-24]().
* `test_xor()`: Evaluates `["A", "^", "B", "<EOF>"]` yielding `"A ^ B"` [tests/test_parse.py:26-33]().
* `test_not()`: Evaluates `["!", "A", "<EOF>"]` yielding `"!A"` [tests/test_parse.py:35-42]().
* `test_parse()`: Evaluates deeply nested expressions with multiple operators and precedence rules [tests/test_parse.py:44-64]().

Sources: [tests/test_parse.py:1-64](), [parser/parse.py]()

---

## Coding and Dictionary Utilities Unit Tests
The `tests/test_coding.py` module defines two test classes (`TestDictionaryEncoder` and `TestDictionaryDecoder`) that ensure complex Machine Intermediate Language (MLIL) conditional strings can be encoded into normalized boolean expressions and decoded back accurately.

```python
class TestDictionaryEncoder(TestCase):
    def test_encode(self) -> None:
        test_cases_encoded: dict[str, str] = {
            "if (([ebp_1 + 0x14].b == 0 || [ebp_1 + 0x14].b != 0 && [ebp_1 + 0x14].c != 0) || ![ebp_1 + 0x14] == 0) then 387 @ 0x8040da8 else 388 @ 0x8040d8b": "( ( A | ! A & ! B ) | ! C )",
            ...
        }
...
```

* `TestDictionaryEncoder` [tests/test_coding.py:8-35]() instantiates `DictionaryEncoder` [utils/coding.py:81-144](), processes verbose conditional assembly statements containing memory offsets and branch targets, and compares them against expected uppercase boolean variables (`A`, `B`, `C`).
* `TestDictionaryDecoder` [tests/test_coding.py:37-79]() exercises both `DictionaryEncoder` and `DictionaryDecoder` [utils/coding.py:146-202]() in sequence to verify round-trip conversion integrity back to original MLIL statements.

```mermaid
graph TD
    mlil["MLIL If String"] -->|DictionaryEncoder.encode| encoded["Normalized Boolean String"]
    encoded -->|DictionaryDecoder.decode| decoded["Original MLIL String"]
    
    sub_enc["TestDictionaryEncoder.test_encode"] --> mlil
    sub_dec["TestDictionaryDecoder.test_decode"] --> decoded

    style mlil fill:none,stroke:#000,stroke-width:2px
    style encoded fill:none,stroke:#000,stroke-width:2px
    style decoded fill:none,stroke:#000,stroke-width:2px
    style sub_enc fill:none,stroke:#000,stroke-width:2px
    style sub_dec fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Dictionary encoding and decoding test workflow.*

Sources: [tests/test_coding.py:1-79](), [utils/coding.py:81-202]()

---

## Metrics Unit Tests
The `tests/test_metrics.py` file validates the AST metrics subsystem [utils/metrics.py](). Specifically, `TestCount` tests the `OpCounter` visitor class.

```python
class TestCount(TestCase):
    def test_counter(self) -> None:
        p: Parser = Parser()
        tree: Expr = p.parse(["!", "(", "A", "&", "!", "B", "|", "C", ")", "<EOF>"])
        counter: OpCounter = OpCounter()
        self.assertEqual(counter.getCount(), 0)

        tree.accept(counter)

        self.assertEqual(counter.getCount(), 4)
```

The test workflow ensures that:
1. An expression token list is parsed into an AST `Expr` object via `Parser.parse()` [tests/test_metrics.py:10-11]().
2. Initial operator count for a fresh `OpCounter` instance is `0` [tests/test_metrics.py:12-13]().
3. Invoking `tree.accept(counter)` traverses the AST nodes [tests/test_metrics.py:15]().
4. The final operator count accurately matches the number of operations present in the expression (`4`) [tests/test_metrics.py:17]().

Sources: [tests/test_metrics.py:1-17](), [utils/metrics.py]()

---

# Page: CI and Code Health

# CI and Code Health

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page outlines the continuous integration (CI) pipeline, automated formatting tools, and contribution guidelines implemented in the `mbased` codebase. It details the GitHub Actions workflow configuration, Ruff code formatting enforcement, and the pull request template designed to maintain code health.

---

## GitHub Actions CI Pipeline

The continuous integration pipeline for `mbased` is defined in `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-27](). It automatically verifies code formatting and linting compliance on all incoming contributions.

### Workflow Triggers and Jobs

The workflow, named `CI - Formatting Check`, is configured to trigger on pushes and pull requests targeting the `main` branch [.github/workflows/ci.yml:1-8](). 

It defines a single `lint` job running on an Ubuntu virtual environment (`ubuntu-latest`) using Python version `3.13` [.github/workflows/ci.yml:10-15]().

```mermaid
Title: "CI Workflow Execution Pipeline"
graph TD
    A["GitHub Event (push/pull_request)"] --> B["ci.yml (CI - Formatting Check)"]
    B --> C["setup-python@v4 (Python 3.13)"]
    C --> D["pip install ruff==0.16.7"]
    D --> E["ruff format --check --diff ."]
```

Sources: [.github/workflows/ci.yml:1-27]()

---

## Ruff Code Formatting and Linting

Code style and formatting are strictly regulated using **Ruff**. The project specifies version `0.16.7` within the CI installation step [.github/workflows/ci.yml:25-25]() and targets Python `3.13` configurations via `pyproject.toml` [pyproject.toml:1-5]().

### Configuration (`pyproject.toml`)

The Ruff configuration establishes the target Python environment and enables docstring code formatting:

```toml
[tool.ruff]
target-version = "py313"

[tool.ruff.format]
docstring-code-format = true
```

Sources: [pyproject.toml:1-5]()

### Execution in CI

During the CI run, the lint job checks code formatting without modifying files by executing the following command [.github/workflows/ci.yml:26-27]():

```bash
ruff format --check --diff .
```

Sources: [.github/workflows/ci.yml:26-27]()

---

## Pull Request Template

To maintain descriptive commit histories and ensure rigorous testing, the repository enforces a standardized pull request template located at `.github/PULL_REQUEST_TEMPLATE.md` [.github/PULL_REQUEST_TEMPLATE.md:1-19]().

### Template Structure

The template guides contributors to structure their PRs with specific components:

1. **Title Convention**: Prompts the developer to tag the PR title with the affected components and the change type (`feat`, `fix`, `refactor`) [.github/PULL_REQUEST_TEMPLATE.md:1-5]().
2. **Summary**: Requires linking related issues (`Closes #`) and enumerating changes along with any new dependencies [.github/PULL_REQUEST_TEMPLATE.md:7-13]().
3. **Test Plan**: Requires documentation of manual testing methods, terminal pastes, or screenshots [.github/PULL_REQUEST_TEMPLATE.md:14-19]().

```mermaid
Title: "Pull Request and Code Health Architecture"
graph TD
    A["Developer PR"] --> B["PULL_REQUEST_TEMPLATE.md"]
    B --> C["GitHub Actions ci.yml"]
    C --> D["pyproject.toml (ruff config)"]
    D --> E["Code Formatting Validation"]
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-19](), [.github/workflows/ci.yml:1-27](), [pyproject.toml:1-5]()

---

# Page: Example Binaries

# Example Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/overview.png](.github/overview.png)
- [README.md](README.md)
- [examples/fact.c](examples/fact.c)
- [examples/fib.c](examples/fib.c)

</details>



## Purpose and Scope

The `examples/` directory contains sample C programs—specifically `examples/fib.c` and `examples/fact.c`—that serve as predictable, lightweight testbeds for evaluating the MBASED plugin inside Binary Ninja [README.md:25-25](), [examples/fib.c:1-21](), [examples/fact.c:1-21](). These programs feature straightforward conditional structures (`if`, `else if`), boundary checks, and recursive arithmetic patterns that translate directly into Medium-Level Intermediate Language (MLIL) conditional statements (`MLIL_IF`). 

By compiling these source files into binaries and loading them into Binary Ninja, developers can test the end-to-end functionality of MBASED—from MLIL extraction and expression translation to parsing, solving, and console logging—without needing complex real-world binaries.

Sources: `README.md:25-25`, `examples/fib.c:1-21`, `examples/fact.c:1-21`

---

## Fibonacci Implementation (`examples/fib.c`)

The file `examples/fib.c` implements a recursive Fibonacci sequence calculator alongside a command-line interface `main` function [examples/fib.c:4-21](). 

### Control Flow and Conditionals
* **`fib(int n)`**: Computes the $n$-th Fibonacci number [examples/fib.c:4-11](). It contains two primary branching points:
  1. A negative input check: `if (n < 0)` returning `-1` [examples/fib.c:5-6]().
  2. Base cases for zero and one: `else if (n == 0 || n == 1)` returning `n` [examples/fib.c:7-9](). The logical disjunction (`||`) creates compound boolean expressions that exercise relational and logical operator handling in intermediate representations.
  3. The recursive step: `return fib(n - 1) + fib(n - 2);` [examples/fib.c:10]().
* **`main(int argc, char **argv)`**: Validates that exactly one argument is passed, converts the argument using `atoi(argv[1])`, passes it to `fib(n)`, and returns the result as the exit status [examples/fib.c:13-21]().

```mermaid
graph TD
    A["main argc argv"] -->|atoi conversion| B["fib int n"]
    B -->|Check n < 0| C["Return -1"]
    B -->|Check n == 0 or n == 1| D["Return n"]
    B -->|Recursive Step| E["fib n - 1 + fib n - 2"]
```
Sources: `examples/fib.c:4-21`

---

## Factorial Implementation (`examples/fact.c`)

The file `examples/fact.c` implements a recursive factorial calculator with an identical command-line argument structure to `fib.c` [examples/fact.c:4-21]().

### Structure and Operations
* **`fact(int n)`**: Computes $n!$ recursively [examples/fact.c:4-11]().
  1. Input validation: `if (n < 0)` returning `-1` [examples/fib.c:5-6](), [examples/fact.c:5-6]().
  2. Base case: `else if (n == 0)` returning `1` [examples/fact.c:7-9]().
  3. Recursive multiplication step: `return n * fact(n - 1);` [examples/fact.c:10]().
* **`main(int argc, char **argv)`**: Handles argument parsing and invokes `fact(n)` [examples/fact.c:13-21]().

```mermaid
graph TD
    F["main argc argv"] -->|atoi conversion| G["fact int n"]
    G -->|Check n < 0| H["Return -1"]
    G -->|Check n == 0| I["Return 1"]
    G -->|Recursive Step| J["n * fact n - 1"]
```
Sources: `examples/fact.c:4-21`

---

## Binary Ninja Testing Workflow

When these example binaries are compiled (e.g., via `gcc -O0 fib.c -o fib`) and opened inside Binary Ninja, they provide clear verification targets for the MBASED plugin execution flow [README.md:25-25](). 

### Execution and Deobfuscation Pipeline
1. **Loading**: The compiled binary is loaded into Binary Ninja's UI [README.md:25-25]().
2. **Execution**: The user invokes the plugin via `Plugins > MBASED: Simplify all MBA expressions` [README.md:25-25]().
3. **Scanning**: The background task scans the MLIL representation for conditional instructions (`MLIL_IF`), extracting the underlying expressions.
4. **Simplification & Logging**: MBASED processes these expressions through its lexer, parser, and solver passes, printing the simplified results and source addresses to the Binary Ninja console [README.md:25-25]().

```mermaid
graph TD
    K["examples/fib.c"] -->|Compiled Binary| L["Binary Ninja Workspace"]
    M["examples/fact.c"] -->|Compiled Binary| L
    L -->|MLIL_IF Extraction| N["MBADeobfuscationInBackground"]
    N -->|Lexer / Parser / Solver| O["Binary Ninja Console Logs"]
```
Sources: `README.md:25-25`, `examples/fib.c:1-21`, `examples/fact.c:1-21`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/overview.png](.github/overview.png)
- [README.md](README.md)
- [parser/ast.py](parser/ast.py)
- [solver/__init__.py](solver/__init__.py)
- [tests/test_coding.py](tests/test_coding.py)
- [utils/coding.py](utils/coding.py)

</details>



This page provides full technical definitions and code pointers for core terminology used throughout the MBASED codebase, bridging natural language concepts to their precise classes, functions, and module implementations.

## Core Codebase Terms & Definitions

### MBA (Mixed Boolean-Arithmetic)
Mixed Boolean-Arithmetic refers to expressions or obfuscation techniques that combine bitwise boolean operations (such as AND, OR, XOR, NOT) with integer arithmetic operations (such as addition and multiplication). MBASED focuses on simplifying these expressions [README.md:1-10]().

Sources: `README.md:1-10`()

### BNIL (Binary Ninja Intermediate Language)
The multi-level intermediate language stack provided by Binary Ninja, upon which MBASED operates to analyze machine code [README.md:9-10]().

Sources: `README.md:9-10`()

### MLIL (Medium-Level Intermediate Language)
A high-level representation within BNIL that features explicit control flow constructs and conditional statements. MBASED scans MLIL conditions (such as `MLIL_IF`) to extract obfuscated expressions [README.md:9-10](), `[utils/coding.py:102-140]()`.

Sources: `README.md:9-10`(), `utils/coding.py:102-140`()

### AST (Abstract Syntax Tree)
The hierarchical tree structure representing parsed boolean expressions. The AST root and interfaces are defined in `[parser/ast.py:12-52]()`, with concrete node implementations including `[parser/ast.py:56-90]()`, `[parser/ast.py:94-200]`, and `[parser/ast.py:205-259]()`.

Sources: `[parser/ast.py:12-52]()`, `[parser/ast.py:56-90]()`, `[parser/ast.py:94-200]()`, `[parser/ast.py:205-259]()`

### ExprPrime
An AST node interface and family of subclasses (`OrExpr`, `AndExpr`, `XorExpr`) used specifically to eliminate left-recursion in binary expression rules during parsing [parser/ast.py:31-36](), `[parser/ast.py:94-200]()`.

Sources: `[parser/ast.py:31-36]`, `[parser/ast.py:94-200]()`

### Pass
A modular transformation unit that takes an AST instance, simplifies or mutates it, and returns a modified AST. All passes conform to the `run_pass(ast: Expr) -> Expr` signature and are dynamically loaded by the `Solver` [README.md:8-10](), `[solver/__init__.py:15-30]()`.

Sources: `README.md:8-10`(), `[solver/__init__.py:15-30]()`

### Visitor Variants
A set of traversal patterns (`Visitor`, `ParamVisitor`, `RetVisitor`, `RetParamVisitor`) implementing the Visitor pattern via `accept`, `acceptParam`, `acceptRet`, and `acceptParamRet` dispatch methods on AST nodes [parser/ast.py:5-6](), `[parser/ast.py:78-89]()`.

Sources: `[parser/ast.py:5-6]()`, `[parser/ast.py:78-89]()`

### Encoder Dictionary
The mapping structure generated during expression preprocessing (`DictionaryEncoder` and `NameGenerator`) that converts complex MLIL condition strings into standardized single-uppercase-letter variables (`A`, `B`, `C`) for parsing and simplification, and supports reverse translation via `DictionaryDecoder` `[utils/coding.py:7-202]()`, `[tests/test_coding.py:22-35]()`.

Sources: `[utils/coding.py:7-202]()`, `[tests/test_coding.py:22-35]()`

### SMT (Satisfiability Modulo Theories)
Automated theorem proving technology utilized by the Z3 simplification pass to verify and simplify boolean logic constraints `[README.md:4-16]()`.

Sources: `[README.md:4-16]()`

### LL(1)
A top-down parsing strategy (Left-to-right, leftmost derivation, 1-token lookahead) utilized by the recursive descent parser in `[parser/parse.py]()` to parse tokenized boolean expressions without ambiguity [README.md:9-10]().

Sources: `README.md:9-10`(), `[parser/parse.py:]()`

---

## Term-to-Code Entity Mapping Diagrams

The following diagrams illustrate how abstract domain terms connect directly to classes and functions in the codebase.

### Diagram: AST Node and Visitor Architecture

```mermaid
graph TD
    Node["Node (Interface)"] --> Expr["Expr (Interface)"]
    Node --> Term["Term (Interface)"]
    Expr --> ExprPrime["ExprPrime (Interface)"]
    Expr --> TermExpr["TermExpr"]
    ExprPrime --> OrExpr["OrExpr"]
    ExprPrime --> AndExpr["AndExpr"]
    ExprPrime --> XorExpr["XorExpr"]
    Term --> Var["Var"]
    Term --> ParenTerm["ParenTerm"]
    Term --> NotTerm["NotTerm"]
    
    TermExpr -.->|"accept(v: Visitor)"| Visitor["Visitor"]
    OrExpr -.->|"acceptRet(v: RetVisitor)"| RetVisitor["RetVisitor"]
```
Sources: `[parser/ast.py:12-52]()`, `[parser/ast.py:56-90]()`, `[parser/ast.py:94-200]()`, `[parser/ast.py:205-259]()`

### Diagram: Pipeline Component Mapping

```mermaid
graph LR
    MLIL["MLIL_IF Condition"] -->|DictionaryEncoder| Encoder["DictionaryEncoder & NameGenerator"]
    Encoder -->|Encoded String| Lexer["Lexer (parser/lex.py)"]
    Lexer -->|Tokens| Parser["Parser (parser/parse.py)"]
    Parser -->|AST| Solver["Solver (solver/__init__.py)"]
    Solver -->|Pass Pipeline| Passes["SymPy/Z3 Passes (solver/passes/)"]
    Passes -->|Simplified AST| Decoder["DictionaryDecoder"]
    Decoder -->|Decoded Output| Console["Binary Ninja Log"]
```
Sources: `README.md:9-10()`, `[utils/coding.py:81-202]()`, `[solver/__init__.py:15-30]()`
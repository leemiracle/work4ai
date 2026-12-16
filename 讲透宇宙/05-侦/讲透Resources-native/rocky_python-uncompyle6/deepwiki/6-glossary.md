<!-- source: DeepWiki mcp.deepwiki.com · repo rocky/python-uncompyle6 · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [NEWS.md](NEWS.md)
- [PKG-INFO](PKG-INFO)
- [README.rst](README.rst)
- [admin-tools/make-dist-2.4-2.7.sh](admin-tools/make-dist-2.4-2.7.sh)
- [admin-tools/make-dist-3.0-3.2.sh](admin-tools/make-dist-3.0-3.2.sh)
- [admin-tools/make-dist-3.3-3.5.sh](admin-tools/make-dist-3.3-3.5.sh)
- [admin-tools/make-dist-newest.sh](admin-tools/make-dist-newest.sh)
- [admin-tools/pyenv-newest-versions](admin-tools/pyenv-newest-versions)
- [pyproject.toml](pyproject.toml)
- [pytest/test_disasm.py](pytest/test_disasm.py)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [test/Makefile](test/Makefile)
- [test/bytecode_2.4_run/00_docstring.pyc](test/bytecode_2.4_run/00_docstring.pyc)
- [test/bytecode_2.7_run/00_docstring.pyc](test/bytecode_2.7_run/00_docstring.pyc)
- [test/bytecode_3.7_run/00_docstring.pyc](test/bytecode_3.7_run/00_docstring.pyc)
- [test/simple_source/stmts/00_docstring.py](test/simple_source/stmts/00_docstring.py)
- [test/test_pyenvlib.py](test/test_pyenvlib.py)
- [test/test_pythonlib.py](test/test_pythonlib.py)
- [uncompyle6/__init__.py](uncompyle6/__init__.py)
- [uncompyle6/bin/pydisassemble.py](uncompyle6/bin/pydisassemble.py)
- [uncompyle6/bin/uncompile.py](uncompyle6/bin/uncompile.py)
- [uncompyle6/main.py](uncompyle6/main.py)
- [uncompyle6/parser.py](uncompyle6/parser.py)
- [uncompyle6/parsers/parse2.py](uncompyle6/parsers/parse2.py)
- [uncompyle6/parsers/parse25.py](uncompyle6/parsers/parse25.py)
- [uncompyle6/parsers/parse26.py](uncompyle6/parsers/parse26.py)
- [uncompyle6/parsers/parse27.py](uncompyle6/parsers/parse27.py)
- [uncompyle6/parsers/parse3.py](uncompyle6/parsers/parse3.py)
- [uncompyle6/parsers/parse30.py](uncompyle6/parsers/parse30.py)
- [uncompyle6/parsers/parse35.py](uncompyle6/parsers/parse35.py)
- [uncompyle6/parsers/parse36.py](uncompyle6/parsers/parse36.py)
- [uncompyle6/parsers/parse37.py](uncompyle6/parsers/parse37.py)
- [uncompyle6/parsers/parse37base.py](uncompyle6/parsers/parse37base.py)
- [uncompyle6/parsers/parse38.py](uncompyle6/parsers/parse38.py)
- [uncompyle6/parsers/reducecheck/tryexcept.py](uncompyle6/parsers/reducecheck/tryexcept.py)
- [uncompyle6/scanner.py](uncompyle6/scanner.py)
- [uncompyle6/scanners/scanner2.py](uncompyle6/scanners/scanner2.py)
- [uncompyle6/scanners/scanner25.py](uncompyle6/scanners/scanner25.py)
- [uncompyle6/scanners/scanner26.py](uncompyle6/scanners/scanner26.py)
- [uncompyle6/scanners/scanner27.py](uncompyle6/scanners/scanner27.py)
- [uncompyle6/scanners/scanner3.py](uncompyle6/scanners/scanner3.py)
- [uncompyle6/scanners/scanner31.py](uncompyle6/scanners/scanner31.py)
- [uncompyle6/scanners/scanner32.py](uncompyle6/scanners/scanner32.py)
- [uncompyle6/scanners/scanner33.py](uncompyle6/scanners/scanner33.py)
- [uncompyle6/scanners/scanner34.py](uncompyle6/scanners/scanner34.py)
- [uncompyle6/scanners/scanner35.py](uncompyle6/scanners/scanner35.py)
- [uncompyle6/scanners/scanner37.py](uncompyle6/scanners/scanner37.py)
- [uncompyle6/scanners/scanner37base.py](uncompyle6/scanners/scanner37base.py)
- [uncompyle6/scanners/scanner38.py](uncompyle6/scanners/scanner38.py)
- [uncompyle6/scanners/scanner39.py](uncompyle6/scanners/scanner39.py)
- [uncompyle6/semantics/consts.py](uncompyle6/semantics/consts.py)
- [uncompyle6/semantics/customize26_27.py](uncompyle6/semantics/customize26_27.py)
- [uncompyle6/semantics/customize3.py](uncompyle6/semantics/customize3.py)
- [uncompyle6/semantics/customize35.py](uncompyle6/semantics/customize35.py)
- [uncompyle6/semantics/customize36.py](uncompyle6/semantics/customize36.py)
- [uncompyle6/semantics/customize37.py](uncompyle6/semantics/customize37.py)
- [uncompyle6/semantics/customize38.py](uncompyle6/semantics/customize38.py)
- [uncompyle6/semantics/fragments.py](uncompyle6/semantics/fragments.py)
- [uncompyle6/semantics/helper.py](uncompyle6/semantics/helper.py)
- [uncompyle6/semantics/linemap.py](uncompyle6/semantics/linemap.py)
- [uncompyle6/semantics/pysource.py](uncompyle6/semantics/pysource.py)
- [uncompyle6/semantics/transform.py](uncompyle6/semantics/transform.py)
- [uncompyle6/verify.py](uncompyle6/verify.py)
- [uncompyle6/version.py](uncompyle6/version.py)

</details>



This page defines key terms, jargon, abbreviations, and domain concepts relevant to the `uncompyle6` codebase. It covers terminology from decompilation, Python bytecode, the grammar system, and important class/function names, providing context for an onboarding engineer.

## Decompilation Terminology

*   **Bytecode**: The intermediate representation of Python source code after it has been compiled by the Python interpreter. `uncompyle6` takes bytecode as input and attempts to reconstruct the original Python source code.
    *   **Code Object (`co`)**: A Python object that represents a compiled piece of Python code (e.g., a function, module, or lambda expression). It contains the bytecode instructions, constants, variable names, and other metadata. [uncompyle6/scanner.py:100-100]()
*   **Decompilation**: The process of converting machine-readable code (like bytecode) back into a higher-level programming language (like Python source code).
*   **Fragment Decompilation**: A specialized form of decompilation where only a portion or "fragment" of the bytecode is decompiled, often associated with a specific instruction offset. This is particularly useful for debugging and showing context around a particular point in execution. [README.rst:33-36]()
    *   **`FragmentsWalker`**: A subclass of `SourceWalker` specifically designed to generate source code fragments and index them by instruction offset. [uncompyle6/semantics/fragments.py:150-150]()
*   **Round-trip Verification**: A testing method where source code is compiled to bytecode, then decompiled back to source code, and finally the decompiled source is re-executed or re-parsed to ensure correctness and equivalence. [README.rst:66-71]()
*   **Strong Verification**: A verification method that compares the bytecode of the original and decompiled code objects to ensure they are identical or semantically equivalent.
*   **Weak/Syntax Verification**: A verification method that checks if the decompiled code is syntactically valid by attempting to parse it using `ast.parse`.

## Bytecode Concepts

*   **Opcode**: A single instruction in the Python bytecode. Each opcode performs a specific operation, such as loading a constant, storing a variable, or performing an arithmetic operation.
*   **Operand**: An argument to an opcode, providing additional data needed for the instruction (e.g., the value to load for `LOAD_CONST`, or the name of a variable for `STORE_NAME`).
*   **`COME_FROM`**: A pseudo-instruction injected by the `uncompyle6` scanner to mark points in the bytecode where control flow could have arrived from a jump instruction. These are crucial for reconstructing control flow structures like `if`/`else` and loops. [uncompyle6/scanners/scanner3.py:24-26]()
*   **`JUMP_BACK`**: An opcode indicating a backward jump in the bytecode, typically used in loops.
*   **`JUMP_FORWARD`**: An opcode indicating a forward jump in the bytecode, often used in `if`/`else` statements or `try`/`except` blocks.
*   **`JUMP_ABSOLUTE`**: An opcode indicating an unconditional jump to an absolute target address in the bytecode.
*   **`POP_JUMP_IF_FALSE` (`PJIF`) / `POP_JUMP_IF_TRUE` (`PJIT`)**: Opcodes that pop a value from the stack and jump if the value is false/true, respectively. These are common in conditional statements. [uncompyle6/scanners/scanner3.py:92-93]()
*   **`LOAD_CONST`**: An opcode that pushes a constant value onto the stack. `uncompyle6` further classifies these into types like lambdas, generator expressions, and comprehensions. [uncompyle6/scanners/scanner3.py:27-30]()
*   **`MAKE_FUNCTION`**: An opcode used to create a function object. The `uncompyle6` scanner appends parameter counts to this opcode to aid parsing. [uncompyle6/scanners/scanner3.py:31-31]()
*   **`BUILD_TUPLE`/`BUILD_LIST`/`BUILD_SET`/`BUILD_SLICE`**: Opcodes used to create tuple, list, set, or slice objects from values on the stack. The `uncompyle6` scanner appends parameter counts to these. [uncompyle6/scanners/scanner3.py:31-31]()

## Grammar System Terms

*   **Grammar**: A set of rules that define the syntax of a language. In `uncompyle6`, the grammar describes how bytecode tokens combine to form Python language constructs.
*   **Terminal Symbol**: The basic building blocks of the grammar, which in `uncompyle6` are the bytecode tokens (opcodes and their operands). [uncompyle6/semantics/pysource.py:20-22]()
*   **Nonterminal Symbol**: A symbol in the grammar that represents a syntactic category (e.g., `stmt` for statement, `expr` for expression). Nonterminals are defined by one or more grammar rules.
*   **Rule**: A definition in the grammar that specifies how a nonterminal symbol can be composed of other terminal or nonterminal symbols (e.g., `stmt ::= ifelsestmtr`). [uncompyle6/parsers/parse3.py:122-122]()
*   **`PythonParser`**: The base class for all Python version-specific parsers, responsible for building the Abstract Syntax Tree (AST) from bytecode tokens. It uses the `spark_parser` library. [uncompyle6/parser.py:47-47]()
*   **`SyntaxTree`**: The class used to represent nodes in the Abstract Syntax Tree (AST) generated by the parser. [uncompyle6/parsers/treenode.py]()
*   **`reducecheck`**: A module containing functions used to validate and refine grammar reductions, especially for complex control flow structures like `if`/`else` and `try`/`except`. [uncompyle6/parsers/parse3.py:34-45]()
*   **`add_unique_rule`**: A method in `PythonParser` to dynamically add grammar rules, ensuring that duplicate rules are not added. This is used for version-specific grammar customizations. [uncompyle6/parser.py:122-134]()
*   **`collect`**: A set of non-terminals in `PythonParser` that should be collected into a list during parsing, rather than forming nested structures. [uncompyle6/parser.py:56-81]()
*   **`singleton`**: A set of non-terminals in `PythonParser` where singleton reductions (a nonterminal reducing to a single child) are simplified. [uncompyle6/parser.py:109-111]()

## Key Classes and Functions

*   **`Scanner`**: The base class for bytecode scanners. Its primary role is to transform raw bytecode instructions into a stream of `Token` objects, enriching them with additional information like `COME_FROM` pseudo-instructions and parameter counts. [uncompyle6/scanner.py:100-100]()
    *   **`ingest(co, classname=None, code_objects={}, show_asm=None)`**: The main method of the `Scanner` class that processes a code object (`co`) and yields `Token` objects. [uncompyle6/scanners/scanner2.py:184-184]()
    *   **`Token`**: Represents a single bytecode instruction or a pseudo-instruction generated by the scanner. It holds the opcode name, its value (if any), offset, and other attributes. [uncompyle6/scanners/tok.py]()
*   **`SourceWalker`**: The base class for generating Python source code from the AST. It traverses the AST and uses a template engine and semantic actions to produce formatted output. [uncompyle6/semantics/pysource.py:155-158]()
    *   **`TABLE_DIRECT`**: A dictionary in `pysource.py` that maps nonterminal names directly to format strings and arguments for source code generation. [uncompyle6/semantics/consts.py:194-196]()
    *   **`TABLE_R`**: A dictionary in `pysource.py` that maps nonterminal names to format strings and arguments, where the key `K` is found as a child of the current node `N`. [uncompyle6/semantics/consts.py:180-182]()
    *   **Format Specifiers (`%c`, `%p`, `%C`, etc.)**: Special sequences used within the format strings in `TABLE_DIRECT` and `TABLE_R` to control how AST nodes and their children are processed and formatted during source code generation. [uncompyle6/semantics/pysource.py:81-125]()
        *   `%c`: Evaluate/traverse a node recursively. [uncompyle6/semantics/pysource.py:81-84]()
        *   `%p`: Like `%c` but sets operator precedence. [uncompyle6/semantics/pysource.py:86-89]()
        *   `%C`: Evaluate/traverse children recursively, separated by a given string. [uncompyle6/semantics/pysource.py:91-94]()
        *   `%|`: Insert current indentation level. [uncompyle6/semantics/pysource.py:111-111]()
        *   `%+`/`%-`: Increase/decrease indentation level. [uncompyle6/semantics/pysource.py:113-114]()
        *   `%x`: Copies range attributes from a source node to destination nodes. Used in `FragmentsWalker`. [uncompyle6/semantics/fragments.py:29-31]()
        *   `%r`: Associates location information recursively for the string that follows. Used in `FragmentsWalker`. [uncompyle6/semantics/fragments.py:38-41]()
        *   `%b`: Associates text from a specified index to the current position. Used in `FragmentsWalker`. [uncompyle6/semantics/fragments.py:51-54]()
*   **`ParserError`**: An exception raised by the parser when it encounters an unparseable sequence of tokens. [uncompyle6/parser.py:30-30]()
*   **`PRECEDENCE`**: A dictionary defining the operator precedence for various Python operations, used by `SourceWalker` to determine when parentheses are needed in the generated source code. [uncompyle6/semantics/consts.py:54-128]()
*   **`customize_for_version`**: A function that applies version-specific customizations to the grammar and semantic actions. [uncompyle6/semantics/customize.py]()

## Architecture Overview

The `uncompyle6` decompilation process follows a pipeline:

1.  **Scanning**: Bytecode is converted into a stream of enriched `Token` objects by a `Scanner` instance (e.g., `Scanner3` for Python 3.x bytecode). This step also injects `COME_FROM` pseudo-instructions.
2.  **Parsing**: The `Token` stream is fed to a `PythonParser` (e.g., `Python3Parser` for Python 3.x bytecode), which uses grammar rules to build an Abstract Syntax Tree (`SyntaxTree`).
3.  **Tree Transformation**: The AST is optimized and refined by `TreeTransform` to reconstruct higher-level Python constructs (e.g., `assert` statements, `elif` blocks).
4.  **Source Code Generation**: A `SourceWalker` (or `FragmentsWalker`) traverses the transformed AST, applying semantic actions and formatting rules to generate the final Python source code.

### `uncompyle6` Decompilation Pipeline

```mermaid
graph TD
    A[Bytecode .pyc/.pyo] --> B{Scanner (e.g., Scanner3)};
    B -- Token Stream (with COME_FROM) --> C{Parser (e.g., Python3Parser)};
    C -- Abstract Syntax Tree (AST) --> D{Tree Transformer};
    D -- Transformed AST --> E{Source Walker (e.g., SourceWalker, FragmentsWalker)};
    E --> F[Python Source Code];

    subgraph Scanner Details
        B_sub1[Code Object (co)] --> B_sub2[Scanner.ingest()];
        B_sub2 --> B_sub3[Token Objects];
        B_sub3 -- Enriched with COME_FROM --> B;
    end

    subgraph Parser Details
        C_sub1[Token Stream] --> C_sub2[PythonParser.parse()];
        C_sub2 -- Applies Grammar Rules --> C_sub3[SyntaxTree];
        C_sub3 --> C;
    end

    subgraph Source Generation Details
        E_sub1[Transformed AST] --> E_sub2[SourceWalker.traverse()];
        E_sub2 -- Uses TABLE_DIRECT, TABLE_R, Precedence --> E_sub3[Formatted Source Code];
        E_sub3 --> E;
    end
```
Sources: [uncompyle6/scanner.py:100-100](), [uncompyle6/scanners/scanner3.py:24-26](), [uncompyle6/scanners/scanner3.py:27-30](), [uncompyle6/scanners/scanner3.py:31-31](), [uncompyle6/parser.py:47-47](), [uncompyle6/parsers/parse3.py:122-122](), [uncompyle6/semantics/pysource.py:20-22](), [uncompyle6/semantics/pysource.py:81-125](), [uncompyle6/semantics/pysource.py:155-158](), [uncompyle6/semantics/consts.py:180-182](), [uncompyle6/semantics/consts.py:194-196]()

### `SourceWalker` Semantic Action Mechanism

The `SourceWalker` uses a table-driven approach for semantic actions, primarily through `TABLE_DIRECT` and `TABLE_R`.

```mermaid
graph TD
    A[AST Node N] --> B{Check for n_N method};
    B -- No method --> C{Determine Rule Type};
    C -- N is key in TABLE_DIRECT --> D[Apply TABLE_DIRECT[N] rule];
    C -- K is child of N, K is key in TABLE_R --> E[Apply TABLE_R[K] rule];
    D -- Format String & Args --> F[Template Engine];
    E -- Format String & Args --> F;
    F --> G[Generated Source Code Fragment];

    subgraph Template Engine Details
        F_sub1[Format String] --> F_sub2{Process Specifiers};
        F_sub2 -- %c (node index) --> F_sub3[Recursively traverse node];
        F_sub2 -- %p (node index, precedence) --> F_sub4[Recursively traverse node with precedence];
        F_sub2 -- %C (start, end, separator) --> F_sub5[Traverse children with separator];
        F_sub2 -- %| (indent) --> F_sub6[Insert indentation];
        F_sub2 -- %{EXPR} (Python expression) --> F_sub7[Evaluate expression];
        F_sub2 -- %x (src, dest) --> F_sub8[Copy range attributes];
        F_sub2 -- %r (string) --> F_sub9[Associate location info];
        F_sub2 -- %b (index) --> F_sub10[Associate text from index];
    end
```
Sources: [uncompyle6/semantics/pysource.py:29-78](), [uncompyle6/semantics/pysource.py:81-125](), [uncompyle6/semantics/fragments.py:29-54]()
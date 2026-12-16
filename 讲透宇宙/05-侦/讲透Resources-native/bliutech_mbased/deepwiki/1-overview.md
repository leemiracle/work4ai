<!-- source: DeepWiki mcp.deepwiki.com · repo bliutech/mbased · page 1 Overview · fetched 2026-11-16 -->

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


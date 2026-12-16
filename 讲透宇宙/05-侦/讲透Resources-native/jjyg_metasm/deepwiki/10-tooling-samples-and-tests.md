<!-- source: DeepWiki mcp.deepwiki.com · repo jjyg/metasm · page 10 Tooling, Samples and Tests · fetched 2026-11-16 -->

# Tooling, Samples and Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUGS](BUGS)
- [INSTALL](INSTALL)
- [TODO](TODO)
- [samples/bindiff.rb](samples/bindiff.rb)
- [tests/all.rb](tests/all.rb)
- [tests/expression.rb](tests/expression.rb)

</details>



This page provides a high-level overview of the testing infrastructure, standalone utility scripts, IDA Pro integration, binary diffing capabilities, and interactive sample programs provided by Metasm under the `tests/`, `misc/`, and `samples/` directories. These components allow developers to validate core functionality, inspect binaries, bridge external debuggers and decompilers, and rapidly prototype assembly or analysis tasks.

---

## 10.1. Test Suite

The Metasm test suite is structured around automated unit tests located in the `tests/` directory, managed via a central runner script `tests/all.rb`. The test runner automatically requires and executes all test files matching `tests/*.rb` [tests/all.rb:7-9] covering disparate architectural backends, parsing logic, and core data structures.

Individual test files validate specific subsystems, such as symbolic expression manipulation [tests/expression.rb:10-57], architecture-specific code generation, serialization, and preprocessor parsing. 

For details and per-area test documentation, see [Test Suite](#10.1).

**Diagram: Test Suite Execution Flow**
```mermaid
graph TD
  A["tests/all.rb"] --> B["tests/expression.rb"]
  A --> C["tests/encodeddata.rb"]
  A --> D["tests/ia32.rb"]
  A --> E["tests/x86_64.rb"]
  A --> F["tests/dasm.rb"]
```
Sources: [tests/all.rb:7-8](), [tests/expression.rb:10-57]()

---

## 10.2. Utility Scripts (`misc/`)

The `misc/` directory houses a collection of standalone utility and diagnostic scripts designed for daily reverse engineering and development tasks. These scripts leverage Metasm's core disassembly, parsing, and data manipulation primitives to implement specialized tools without requiring full GUI environments.

Available tools include hex dump and diff utilities (`hexdump`, `hexdiff`), object file comparison (`objdiff`), pattern scanners (`objscan`), source linters (`lint`), bottleneck profiling, binary format parsers (`pdfparse`, `unpickle`, `tcp_proxy_hex`), OpenRISC parsing modules, and documentation generators (`txt2html`).

For details, see [Utility Scripts (misc/)](#10.2).

Sources: `TODO` [TODO:1-112]()

---

## 10.3. IDA Integration and Binary Diffing

Metasm provides interoperability bridges with external tools like IDA Pro and implements structural comparison algorithms. The `samples/ida/` directory contains client-server bridge scripts (`idaclient.rb` and `idaremote.py`) that permit remote scripting and database synchronization between Metasm and IDA Pro instances.

Additionally, tools such as `samples/bindiff.rb` implement structural binary diffing algorithms [samples/bindiff.rb:8-13]. `BinDiffWidget` [samples/bindiff.rb:21-257] builds control flow graph metrics and compares function statistics across two disassembled binaries [samples/bindiff.rb:194-232].

For details, see [IDA Integration and Binary Diffing](#10.3).

**Diagram: Binary Diffing Widget Architecture**
```mermaid
graph TD
  subgraph "BinDiff Subsystem"
    A["samples/bindiff.rb: BinDiffWidget"] --> B["create_funcs"]
    B --> C["create_funcs_stats"]
    C --> D["eliminate_one_loop"]
  end
```
Sources: [samples/bindiff.rb:8-257]()

---

## 10.4. Shell and Interactive Samples

For rapid prototyping, interactive debugging, and experimentation, Metasm includes various shell entrypoints and sample scripts. These include the interactive `metasm-shell`, disassembler navigation utilities (`dasmnavig`), compilation pipeline steps, and Portable Executable manipulation samples (`pe-*`).

These entrypoints expose the underlying assembly, compilation, and emulation pipelines directly to the developer via command-line loops or minimal script wrappers.

For details, see [Shell and Interactive Samples](#10.4).

Sources: `INSTALL` [INSTALL:57-61]()

---


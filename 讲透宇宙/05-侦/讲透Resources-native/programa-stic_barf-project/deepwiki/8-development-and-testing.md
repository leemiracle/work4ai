<!-- source: DeepWiki mcp.deepwiki.com · repo programa-stic/barf-project · page 8 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [barf/tools/replay/__init__.py](barf/tools/replay/__init__.py)
- [setup.py](setup.py)
- [tests/analysis/codeanalyzer/test_codeanalyzer.py](tests/analysis/codeanalyzer/test_codeanalyzer.py)
- [tests/core/reil/emulator/__init__.py](tests/core/reil/emulator/__init__.py)
- [tests/core/reil/emulator/test_emulator.py](tests/core/reil/emulator/test_emulator.py)
- [tests/core/reil/emulator/test_memory.py](tests/core/reil/emulator/test_memory.py)
- [tests/core/reil/emulator/test_tainter.py](tests/core/reil/emulator/test_tainter.py)

</details>



This page covers how to set up BARF for development, the continuous integration pipeline, the structure of the test suite, and the role of PyAsmJIT in validating translator correctness. For information about the BARF class API and its public interface, see [BARF Class API](#2). For information about the CLI tools, see [Command-Line Tools](#7).

---

## Installing from Source

BARF is distributed as a standard Python package managed via `setup.py`. The package supports Python 2.7 and 3.6.

### Core Dependencies

These packages are declared in `install_requires` in [setup.py:15-24]() and are installed automatically:

| Package | Purpose |
|---|---|
| `capstone >= 3.0.5rc2` | Disassembly (x86, ARM) |
| `future` | Python 2/3 compatibility layer |
| `networkx` | Graph structures for CFG/CG |
| `pefile` | PE binary loading |
| `pydot` | Graph rendering output |
| `pyelftools` | ELF binary loading |
| `pygments` | Source highlighting |
| `pyparsing` | Grammar-based parsing (REIL, x86, ARM) |

### Optional Dependencies

These must be installed separately; absence of optional deps causes exceptions only when related functionality is invoked.

| Package | Purpose | Install |
|---|---|---|
| `z3-solver` | SMT solving (Z3 backend) | `pip install z3-solver` |
| `cvc4` | SMT solving (CVC4 backend) | Manual build |
| `pyasmjit` | JIT execution for translator testing | `pip install pyasmjit` |
| `graphviz` | CFG/CG rendering to PDF/PNG | `sudo apt-get install graphviz` |
| `nasm` | Assembler used by PyAsmJIT tests | `sudo apt-get install nasm` |

### Installation Commands

```bash
# System-wide install
sudo python setup.py install

# User-local install
python setup.py install --user
```

Sources: [setup.py:1-51](), [README.md:44-66]()

---

## Travis CI Pipeline

The CI configuration is defined in [.travis.yml:1-40](). The pipeline runs on every push to the `master` branch.

**CI Pipeline Overview**

```mermaid
flowchart TD
    push["Push to master"]
    matrix["Build Matrix\n(Python 2.7 + Python 3.6)"]
    install["apt-get install nasm\npip install pyasmjit\npip install z3-solver\npip install nose\npip install coverage\npip install ."]
    before["before_script:\nDownload cc-test-reporter\n./cc-test-reporter before-build"]
    script["script:\nnosetests --cover-erase\n--with-coverage\n--cover-package=barf\n--cover-tests"]
    after["after_script:\n./cc-test-reporter after-build"]
    success["after_success:\ncoverage xml"]

    push --> matrix
    matrix --> install
    install --> before
    before --> script
    script --> after
    script --> success
```

### Key CI Settings

| Setting | Value |
|---|---|
| OS | Linux |
| Python versions | `2.7`, `3.6` |
| Branches tested | `master` only |
| `sudo` | required (for `apt-get`) |
| Test runner | `nosetests` |
| Coverage tool | `coverage` (via `nose` plugin) |
| Coverage reporter | Code Climate (`cc-test-reporter`) |

The `nosetests` invocation ([.travis.yml:33]()) uses `--cover-package=barf` to restrict coverage measurement to the `barf` package itself, excluding test code from coverage accounting.

Sources: [.travis.yml:1-40]()

---

## Test Suite Organization

Tests are located in the `tests/` directory and mirror the structure of the main `barf/` package. `nosetests` discovers them automatically via standard Python `unittest` conventions.

**Test Directory to Package Mapping**

```mermaid
graph LR
    tests["tests/"]
    analysis["tests/analysis/"]
    codeanalyzer_t["tests/analysis/codeanalyzer/\ntest_codeanalyzer.py"]
    core["tests/core/"]
    reil["tests/core/reil/"]
    emulator_t["tests/core/reil/emulator/\ntest_emulator.py\ntest_tainter.py\ntest_memory.py"]

    barf["barf/"]
    barf_analysis["barf/analysis/\ncodeanalyzer.py"]
    barf_core["barf/core/"]
    barf_reil["barf/core/reil/"]
    barf_emulator["barf/core/reil/emulator/\nemulator.py\ncpu.py\nmemory.py\ntainter.py"]

    tests --> analysis
    tests --> core
    analysis --> codeanalyzer_t
    core --> reil
    reil --> emulator_t

    barf --> barf_analysis
    barf --> barf_core
    barf_core --> barf_reil
    barf_reil --> barf_emulator

    codeanalyzer_t -. "tests" .-> barf_analysis
    emulator_t -. "tests" .-> barf_emulator
```

### Test Modules

| Test File | Class | What It Tests |
|---|---|---|
| `tests/core/reil/emulator/test_emulator.py` | `ReilEmulatorTests` | `ReilEmulator.execute()`, `execute_lite()`, loop execution, error handling |
| `tests/core/reil/emulator/test_tainter.py` | `ReilEmulatorTaintTests` | `ReilEmulatorTainter` register/memory taint propagation |
| `tests/core/reil/emulator/test_memory.py` | `ReilMemoryTests` | `ReilMemory` and `ReilMemoryEx` read/write, `read_inverse()` |
| `tests/analysis/codeanalyzer/test_codeanalyzer.py` | `CodeAnalyzerTests` | `CodeAnalyzer` SMT constraint generation and checking |

### Test Setup Pattern

Each test module follows a common `setUp()` pattern: construct architecture information, instantiate the component under test, and wire together any dependencies. For example, `ReilEmulatorTests.setUp()` in [tests/core/reil/emulator/test_emulator.py:43-51]() creates an `X86ArchitectureInformation`, an `X86Parser`, an `X86Translator`, and a `ReilEmulator`. `CodeAnalyzerTests.setUp()` in [tests/analysis/codeanalyzer/test_codeanalyzer.py:41-54]() additionally constructs an `SmtSolver`, `SmtTranslator`, and `CodeAnalyzer`.

Sources: [tests/core/reil/emulator/test_emulator.py:1-263](), [tests/core/reil/emulator/test_tainter.py:1-164](), [tests/core/reil/emulator/test_memory.py:1-110](), [tests/analysis/codeanalyzer/test_codeanalyzer.py:1-158]()

---

## PyAsmJIT and Translator Validation

PyAsmJIT is a separate package (`pip install pyasmjit`) that provides JIT compilation and native execution of x86_64 and ARM assembly fragments. Its primary role in BARF is to validate that the REIL instruction translators produce semantically correct output.

### Validation Approach

The validation methodology compares two execution paths for the same assembly instruction:

**Translator Validation via PyAsmJIT**

```mermaid
flowchart LR
    asm["Assembly Instruction\n(e.g., add eax, ebx)"]

    subgraph "Native Path"
        pyasmjit["PyAsmJIT\nJIT compile + execute\non real CPU"]
        native_ctx["Native CPU Context\n(register values)"]
        pyasmjit --> native_ctx
    end

    subgraph "REIL Path"
        translator["X86Translator / ArmTranslator\n.translate(instr)"]
        reil_seq["REIL Instruction Sequence"]
        reil_emu["ReilEmulator\n.execute_lite(reil_instrs)"]
        reil_ctx["REIL Emulated Context\n(register values)"]
        translator --> reil_seq
        reil_seq --> reil_emu
        reil_emu --> reil_ctx
    end

    asm --> pyasmjit
    asm --> translator

    native_ctx --> compare["Compare\nContexts"]
    reil_ctx --> compare
    compare --> result["Pass / Fail"]
```

1. The assembly fragment is assembled and executed natively using PyAsmJIT. The resulting CPU register state is captured.
2. The same fragment is passed through `X86Translator.translate()` or `ArmTranslator.translate()` to produce a REIL sequence.
3. That REIL sequence is executed in `ReilEmulator.execute_lite()`.
4. Both final register contexts are compared. A discrepancy indicates a bug in the translator.

This approach allows every supported instruction's translation to be verified against actual hardware behavior without manual inspection of the REIL output.

> **Note:** PyAsmJIT requires `nasm` to be installed (the assembler is invoked internally). The Travis CI pipeline installs both: `sudo apt-get install nasm` and `pip install pyasmjit` ([.travis.yml:20-21]()).

Sources: [README.md:314-328](), [.travis.yml:20-21]()

---

## Dependency Installation Summary

The following diagram shows all direct dependencies by category and how they relate to optional vs. required installation paths:

```mermaid
graph TD
    barf["barf package"]

    subgraph "Required (setup.py install_requires)"
        capstone["capstone"]
        future["future"]
        networkx["networkx"]
        pefile["pefile"]
        pydot["pydot"]
        pyelftools["pyelftools"]
        pygments["pygments"]
        pyparsing["pyparsing"]
    end

    subgraph "Optional (manual install)"
        z3["z3-solver\n(SMT solving)"]
        cvc4["cvc4\n(SMT solving)"]
        pyasmjit["pyasmjit\n(translator testing)"]
        graphviz["graphviz\n(CFG/CG rendering)"]
        nasm["nasm\n(PyAsmJIT dependency)"]
    end

    barf --> capstone
    barf --> future
    barf --> networkx
    barf --> pefile
    barf --> pydot
    barf --> pyelftools
    barf --> pygments
    barf --> pyparsing

    barf -.-> z3
    barf -.-> cvc4
    barf -.-> pyasmjit
    barf -.-> graphviz
    pyasmjit -.-> nasm
```

Sources: [setup.py:15-24](), [README.md:44-66](), [.travis.yml:19-25]()
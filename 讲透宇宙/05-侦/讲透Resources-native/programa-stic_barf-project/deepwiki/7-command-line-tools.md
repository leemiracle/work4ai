<!-- source: DeepWiki mcp.deepwiki.com · repo programa-stic/barf-project · page 7 Command-Line Tools · fetched 2026-11-16 -->

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [barf/analysis/gadgets/__init__.py](barf/analysis/gadgets/__init__.py)
- [barf/analysis/gadgets/classifier.py](barf/analysis/gadgets/classifier.py)
- [barf/analysis/gadgets/finder.py](barf/analysis/gadgets/finder.py)
- [barf/analysis/gadgets/gadget.py](barf/analysis/gadgets/gadget.py)
- [barf/analysis/gadgets/verifier.py](barf/analysis/gadgets/verifier.py)
- [barf/analysis/graphs/basicblock.py](barf/analysis/graphs/basicblock.py)
- [barf/analysis/graphs/callgraph.py](barf/analysis/graphs/callgraph.py)
- [barf/analysis/graphs/controlflowgraph.py](barf/analysis/graphs/controlflowgraph.py)
- [barf/arch/arch.py](barf/arch/arch.py)
- [barf/tools/cfg/cfg.py](barf/tools/cfg/cfg.py)
- [barf/tools/gadgets/gadgets.py](barf/tools/gadgets/gadgets.py)
- [barf/tools/replay/__init__.py](barf/tools/replay/__init__.py)
- [examples/misc/check_paths.x86.py](examples/misc/check_paths.x86.py)
- [setup.py](setup.py)
- [tests/analysis/gadgets/__init__.py](tests/analysis/gadgets/__init__.py)
- [tests/analysis/gadgets/test_gadget_arm.py](tests/analysis/gadgets/test_gadget_arm.py)
- [tests/analysis/gadgets/test_gadget_x86.py](tests/analysis/gadgets/test_gadget_x86.py)
- [tests/analysis/graphs/test_basicblock.py](tests/analysis/graphs/test_basicblock.py)

</details>



This page describes the four command-line tools bundled with the BARF project, their installation mechanism, and the common patterns they share. Each tool is a standalone script that builds on the BARF Python API to expose a specific analysis capability without requiring users to write code.

For details on the underlying systems these tools invoke, see:
- CFG and call graph analysis: [Control Flow and Call Graph Analysis](#5.1)
- Gadget analysis: [Gadget Analysis](#5.3)
- Native code emulation: [Native Code Emulator](#6.2)

---

## Installation

All four tools are registered as `console_scripts` entry points in [setup.py:41-48](). After running `pip install` or `python setup.py install`, the following commands become available on `$PATH`:

| Command | Entry Point |
|---|---|
| `BARFcfg` | `barf.tools.cfg.cfg:main` |
| `BARFcg` | `barf.tools.cg.cg:main` |
| `BARFgadgets` | `barf.tools.gadgets.gadgets:main` |
| `BARFreplay` | `barf.tools.replay.replay:main` |

**Tool-to-source mapping diagram:**

```mermaid
graph LR
  BARFcfg["BARFcfg"]-->cfg_main["barf/tools/cfg/cfg.py :: main()"]
  BARFcg["BARFcg"]-->cg_main["barf/tools/cg/cg.py :: main()"]
  BARFgadgets["BARFgadgets"]-->gadgets_main["barf/tools/gadgets/gadgets.py :: main()"]
  BARFreplay["BARFreplay"]-->replay_main["barf/tools/replay/replay.py :: main()"]
```

Sources: [setup.py:41-48]()

---

## Shared Structure

Each tool follows the same structural pattern:

**Execution flow diagram:**

```mermaid
flowchart TD
  A["argparse / init_parser()"] --> B["Open binary via BARF(filename)"]
  B --> C["Load symbols"]
  C --> D["Run analysis"]
  D --> E["Write output files or stdout"]
```

All tools use `argparse` for argument parsing (typically via an `init_parser()` function), instantiate the `BARF` class to open the target binary, and write results to disk or stdout.

Sources: [barf/tools/cfg/cfg.py:84-151](), [barf/tools/gadgets/gadgets.py:1-100]()

---

## BARFcfg

`BARFcfg` recovers the control-flow graph (CFG) of one or more functions in a binary and writes the results to files. The entry point is `main()` in [barf/tools/cfg/cfg.py:154-214]().

### Arguments

| Argument | Default | Description |
|---|---|---|
| `filename` | *(required)* | Path to the binary |
| `-s / --symbol-file` | — | Load symbol names from a file |
| `-f / --format` | `dot` | Output format: `txt`, `pdf`, `png`, `dot`, `svg` |
| `-t / --time` | off | Print wall-clock process time |
| `-d / --output-dir` | `.` | Directory for output files |
| `-b / --brief` | off | Omit per-instruction listing in `txt` output |
| `--show-reil` | off | Include REIL translation in output |
| `--immediate-format` | `hex` | Display immediates as `hex` or `dec` |
| `-a / --recover-all` | on | Recover all functions (default if neither `-a` nor `-r` is given) |
| `-r / --recover` | — | Comma-separated hex addresses of specific functions |

`-a` and `-r` are mutually exclusive.

### Output

For graphical formats (`pdf`, `png`, `dot`, `svg`), the tool calls `save_cfg_graph()` [barf/tools/cfg/cfg.py:41-46](), which delegates to `cfg.save()` on the `ControlFlowGraph` object. One file is written per recovered function.

For text format, the tool calls `save_cfg_text()` [barf/tools/cfg/cfg.py:49-68](), which writes a `.txt` file per function listing each basic block address range, its branch targets, and optionally its instructions and REIL translations.

### Internal call flow

```mermaid
flowchart TD
  main["main()"] --> parser["init_parser()"]
  main --> barf_open["BARF(filename)"]
  main --> sym["load_symbols() / load_symbols_from_file()"]
  main --> recover["recover_cfg_all() or recover_cfg_some()"]
  recover --> save["save_cfgs()"]
  save --> graph["save_cfg_graph() → cfg.save()"]
  save --> text["save_cfg_text()"]
```

Sources: [barf/tools/cfg/cfg.py:41-214]()

---

## BARFcg

`BARFcg` recovers the call graph of a binary. Its entry point is `main()` in `barf/tools/cg/cg.py`.

### Arguments

| Argument | Default | Description |
|---|---|---|
| `filename` | *(required)* | Path to the binary |
| `-s / --symbol-file` | — | Load symbol names from a file |
| `-f / --format` | — | Output format: `pdf`, `png`, `dot` |
| `-t / --time` | off | Print wall-clock process time |
| `-a / --recover-all` | — | Recover all functions |
| `-r / --recover` | — | Comma-separated hex addresses |

Note: `BARFcg` does not support the `txt` or `svg` formats that `BARFcfg` supports.

### Output

One graph file is produced representing the entire program's call graph. The `CallGraph` class (`barf/analysis/graphs/callgraph.py`) builds and renders the graph via its `save()` method.

Sources: [README.md:289-312](), [barf/analysis/graphs/callgraph.py:61-64]()

---

## BARFgadgets

`BARFgadgets` searches for ROP gadgets in a binary and optionally classifies and verifies them. The entry point is `main()` in [barf/tools/gadgets/gadgets.py]().

### Arguments

| Argument | Default | Description |
|---|---|---|
| `filename` | *(required)* | Path to the binary |
| `--bdepth BDEPTH` | 20 | Maximum gadget depth in bytes |
| `--idepth IDEPTH` | 2 | Maximum gadget depth in instructions |
| `-u / --unique` | off | Remove duplicate gadgets across all steps |
| `-c / --classify` | off | Run gadget classification (emulation-based) |
| `-v / --verify` | off | Run gadget verification (implies `-c`; SMT-based) |
| `-o / --output` | stdout | Save output to a file |
| `-t / --time` | off | Print time for each processing step |
| `--sort {addr,depth}` | `addr` | Sort output by address or instruction count |
| `--color` | off | Emit ANSI color codes in terminal output |
| `--show-binary` | off | Print raw bytes alongside each gadget |
| `--show-classification` | off | Print semantic classification for each gadget |
| `--show-invalid` | off | Include gadgets that failed verification |
| `--summary SUMMARY` | — | Write a summary report to a file |
| `-r {8,16,32,64}` | — | Filter verified gadgets by register operand size |

### Processing pipeline

```mermaid
flowchart LR
  binary["Binary file"] --> find["GadgetFinder.find()"]
  find --> raw["RawGadget list"]
  raw -->|"-u"| dedup["filter_duplicates()"]
  raw --> classify["GadgetClassifier.classify()"]
  classify --> typed["TypedGadget list"]
  typed --> verify["GadgetVerifier.verify()"]
  verify --> output["print_gadgets_raw() / print_gadgets_typed()"]
```

- **Find**: `GadgetFinder` (`barf/analysis/gadgets/finder.py`) scans the binary for `ret`-, `jmp`-, and `call`-ended sequences.
- **Classify**: `GadgetClassifier` (`barf/analysis/gadgets/classifier.py`) uses the REIL emulator to determine gadget semantics.
- **Verify**: `GadgetVerifier` (`barf/analysis/gadgets/verifier.py`) uses an SMT solver to confirm each classification.

### Output formatting

Two print helpers exist in [barf/tools/gadgets/gadgets.py]():

| Function | Used when |
|---|---|
| `print_gadgets_raw()` | `-u` only (no classification) |
| `print_gadgets_typed()` | `-c` or `-v` |

`print_gadgets_raw()` accepts a `sort_mode` of `addr` or `depth` and dispatches to `sort_gadgets_by_address()` or `sort_gadgets_by_depth()`. `print_gadgets_typed()` groups gadgets by `GadgetType` using `sort_gadgets_by_type()`.

Sources: [barf/tools/gadgets/gadgets.py:41-200](), [README.md:198-250]()

---

## BARFreplay

`BARFreplay` replays recorded x86 execution traces through the BARF emulator. The entry point is `main()` in `barf/tools/replay/replay.py`. The tool was added in v0.6.0 along with the `x86.trace` module.

It uses the `Emulator` class (see [Native Code Emulator](#6.2)) and the `AsmReplayAnalyzer` class defined in the replay module to feed a pre-recorded sequence of instruction contexts into the REIL emulator and observe the results.

Sources: [CHANGELOG.md:26-27](), [barf/tools/replay/__init__.py](), [setup.py:47]()

---

## Dependency Map

The following diagram shows which BARF library components each tool depends on:

```mermaid
graph TD
  BARFcfg["BARFcfg"] --> BARF_class["BARF (barf/barf.py)"]
  BARFcg["BARFcg"] --> BARF_class
  BARFgadgets["BARFgadgets"] --> BARF_class
  BARFreplay["BARFreplay"] --> Emulator_class["Emulator (barf/arch/emulator.py)"]

  BARF_class --> CFGRecoverer["CFGRecoverer"]
  BARF_class --> CallGraph["CallGraph"]
  BARF_class --> GadgetFinder["GadgetFinder"]
  BARF_class --> GadgetClassifier["GadgetClassifier"]
  BARF_class --> GadgetVerifier["GadgetVerifier"]

  BARFcfg --> ControlFlowGraph["ControlFlowGraph.save()"]
  BARFcg --> CallGraph_save["CallGraph.save()"]
  BARFgadgets --> print_gadgets_raw["print_gadgets_raw()"]
  BARFgadgets --> print_gadgets_typed["print_gadgets_typed()"]
```

Sources: [setup.py:41-48](), [barf/tools/cfg/cfg.py:33-38](), [barf/tools/gadgets/gadgets.py:37-38]()

---


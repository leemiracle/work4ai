<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/yosys · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG](CHANGELOG)
- [COPYING](COPYING)
- [Makefile](Makefile)
- [README.md](README.md)
- [backends/aiger/xaiger.cc](backends/aiger/xaiger.cc)
- [backends/btor/btor.cc](backends/btor/btor.cc)
- [backends/btor/test_cells.sh](backends/btor/test_cells.sh)
- [backends/cxxrtl/cxxrtl_backend.cc](backends/cxxrtl/cxxrtl_backend.cc)
- [backends/cxxrtl/runtime/README.txt](backends/cxxrtl/runtime/README.txt)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.cc](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.cc)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.h](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.h)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.cc](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.cc)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.h](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.h)
- [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h](backends/cxxrtl/runtime/cxxrtl/cxxrtl.h)
- [backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h](backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h)
- [backends/cxxrtl/runtime/cxxrtl/cxxrtl_vcd.h](backends/cxxrtl/runtime/cxxrtl/cxxrtl_vcd.h)
- [backends/smt2/Makefile.inc](backends/smt2/Makefile.inc)
- [backends/smt2/smt2.cc](backends/smt2/smt2.cc)
- [backends/smt2/smtbmc.py](backends/smt2/smtbmc.py)
- [backends/smt2/smtbmc_incremental.py](backends/smt2/smtbmc_incremental.py)
- [backends/smt2/smtio.py](backends/smt2/smtio.py)
- [backends/smt2/witness.py](backends/smt2/witness.py)
- [backends/smt2/ywio.py](backends/smt2/ywio.py)
- [backends/smv/smv.cc](backends/smv/smv.cc)
- [backends/smv/test_cells.sh](backends/smv/test_cells.sh)
- [backends/verilog/verilog_backend.cc](backends/verilog/verilog_backend.cc)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/getting_started/installation.rst](docs/source/getting_started/installation.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/requirements.txt](docs/source/requirements.txt)
- [examples/smtbmc/.gitignore](examples/smtbmc/.gitignore)
- [examples/smtbmc/Makefile](examples/smtbmc/Makefile)
- [examples/smtbmc/demo1.v](examples/smtbmc/demo1.v)
- [examples/smtbmc/demo2.v](examples/smtbmc/demo2.v)
- [examples/smtbmc/demo6.v](examples/smtbmc/demo6.v)
- [examples/smtbmc/demo7.v](examples/smtbmc/demo7.v)
- [examples/smtbmc/demo8.v](examples/smtbmc/demo8.v)
- [frontends/aiger/Makefile.inc](frontends/aiger/Makefile.inc)
- [frontends/aiger/aigerparse.cc](frontends/aiger/aigerparse.cc)
- [frontends/aiger/aigerparse.h](frontends/aiger/aigerparse.h)
- [frontends/ast/ast.cc](frontends/ast/ast.cc)
- [frontends/ast/ast.h](frontends/ast/ast.h)
- [frontends/ast/genrtlil.cc](frontends/ast/genrtlil.cc)
- [frontends/ast/simplify.cc](frontends/ast/simplify.cc)
- [frontends/verilog/const2ast.cc](frontends/verilog/const2ast.cc)
- [frontends/verilog/preproc.cc](frontends/verilog/preproc.cc)
- [frontends/verilog/preproc.h](frontends/verilog/preproc.h)
- [frontends/verilog/verilog_frontend.cc](frontends/verilog/verilog_frontend.cc)
- [frontends/verilog/verilog_frontend.h](frontends/verilog/verilog_frontend.h)
- [frontends/verilog/verilog_lexer.l](frontends/verilog/verilog_lexer.l)
- [frontends/verilog/verilog_parser.y](frontends/verilog/verilog_parser.y)
- [kernel/celledges.cc](kernel/celledges.cc)
- [kernel/celledges.h](kernel/celledges.h)
- [kernel/celltypes.h](kernel/celltypes.h)
- [kernel/consteval.h](kernel/consteval.h)
- [kernel/constids.inc](kernel/constids.inc)
- [kernel/driver.cc](kernel/driver.cc)
- [kernel/fmt.cc](kernel/fmt.cc)
- [kernel/fmt.h](kernel/fmt.h)
- [kernel/json.cc](kernel/json.cc)
- [kernel/json.h](kernel/json.h)
- [kernel/log.cc](kernel/log.cc)
- [kernel/log.h](kernel/log.h)
- [kernel/modtools.h](kernel/modtools.h)
- [kernel/newcelltypes.h](kernel/newcelltypes.h)
- [kernel/register.cc](kernel/register.cc)
- [kernel/register.h](kernel/register.h)
- [kernel/rtlil.cc](kernel/rtlil.cc)
- [kernel/rtlil.h](kernel/rtlil.h)
- [kernel/satgen.cc](kernel/satgen.cc)
- [kernel/satgen.h](kernel/satgen.h)
- [kernel/timinginfo.h](kernel/timinginfo.h)
- [kernel/yosys.cc](kernel/yosys.cc)
- [kernel/yosys.h](kernel/yosys.h)
- [passes/cmds/design.cc](passes/cmds/design.cc)
- [passes/cmds/logger.cc](passes/cmds/logger.cc)
- [passes/cmds/portarcs.cc](passes/cmds/portarcs.cc)
- [passes/cmds/select.cc](passes/cmds/select.cc)
- [passes/cmds/sta.cc](passes/cmds/sta.cc)
- [passes/cmds/write_file.cc](passes/cmds/write_file.cc)
- [passes/hierarchy/hierarchy.cc](passes/hierarchy/hierarchy.cc)
- [passes/memory/memory_share.cc](passes/memory/memory_share.cc)
- [passes/opt/opt_expr.cc](passes/opt/opt_expr.cc)
- [passes/opt/pmux2shiftx.cc](passes/opt/pmux2shiftx.cc)
- [passes/opt/share.cc](passes/opt/share.cc)
- [passes/opt/wreduce.cc](passes/opt/wreduce.cc)
- [passes/sat/eval.cc](passes/sat/eval.cc)
- [passes/sat/freduce.cc](passes/sat/freduce.cc)
- [passes/sat/sat.cc](passes/sat/sat.cc)
- [passes/techmap/abc.cc](passes/techmap/abc.cc)
- [passes/techmap/abc9.cc](passes/techmap/abc9.cc)
- [passes/techmap/abc9_exe.cc](passes/techmap/abc9_exe.cc)
- [passes/techmap/abc9_ops.cc](passes/techmap/abc9_ops.cc)
- [passes/techmap/abc_new.cc](passes/techmap/abc_new.cc)
- [passes/techmap/liberty_cache.h](passes/techmap/liberty_cache.h)
- [passes/techmap/simplemap.cc](passes/techmap/simplemap.cc)
- [passes/techmap/simplemap.h](passes/techmap/simplemap.h)
- [passes/techmap/techmap.cc](passes/techmap/techmap.cc)
- [passes/tests/test_cell.cc](passes/tests/test_cell.cc)
- [techlibs/common/.gitignore](techlibs/common/.gitignore)
- [techlibs/common/cellhelp.py](techlibs/common/cellhelp.py)
- [techlibs/common/gen_fine_ffs.py](techlibs/common/gen_fine_ffs.py)
- [techlibs/common/simcells.v](techlibs/common/simcells.v)
- [techlibs/common/simlib.v](techlibs/common/simlib.v)
- [techlibs/common/techmap.v](techlibs/common/techmap.v)
- [techlibs/xilinx/abc9_model.v](techlibs/xilinx/abc9_model.v)
- [techlibs/xilinx/cells_sim.v](techlibs/xilinx/cells_sim.v)
- [techlibs/xilinx/cells_xtra.py](techlibs/xilinx/cells_xtra.py)
- [techlibs/xilinx/cells_xtra.v](techlibs/xilinx/cells_xtra.v)
- [tests/arch/xilinx/bug1480.ys](tests/arch/xilinx/bug1480.ys)
- [tests/cxxrtl/.gitignore](tests/cxxrtl/.gitignore)
- [tests/cxxrtl/test_value.cc](tests/cxxrtl/test_value.cc)
- [tests/cxxrtl/test_value_fuzz.cc](tests/cxxrtl/test_value_fuzz.cc)
- [tests/fmt/always_comb.v](tests/fmt/always_comb.v)
- [tests/fmt/always_comb_tb.cc](tests/fmt/always_comb_tb.cc)
- [tests/fmt/always_comb_tb.v](tests/fmt/always_comb_tb.v)
- [tests/fmt/always_full.v](tests/fmt/always_full.v)
- [tests/fmt/always_full_tb.cc](tests/fmt/always_full_tb.cc)
- [tests/fmt/always_full_tb.v](tests/fmt/always_full_tb.v)
- [tests/fmt/display_lm.v](tests/fmt/display_lm.v)
- [tests/fmt/display_lm_tb.cc](tests/fmt/display_lm_tb.cc)
- [tests/opt/opt_expr_cmp.v](tests/opt/opt_expr_cmp.v)
- [tests/opt/opt_expr_cmp.ys](tests/opt/opt_expr_cmp.ys)
- [tests/simple_abc9/abc9.v](tests/simple_abc9/abc9.v)
- [tests/techmap/xaiger2-5169.ys](tests/techmap/xaiger2-5169.ys)
- [tests/unit/kernel/modindexTest.cc](tests/unit/kernel/modindexTest.cc)
- [tests/various/pmux2shiftx.v](tests/various/pmux2shiftx.v)
- [tests/various/pmux2shiftx.ys](tests/various/pmux2shiftx.ys)
- [tests/various/sta.ys](tests/various/sta.ys)
- [tests/verilog/macro_arg_tromp.sv](tests/verilog/macro_arg_tromp.sv)
- [tests/verilog/macro_arg_tromp.ys](tests/verilog/macro_arg_tromp.ys)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the Yosys Open Synthesis Suite. It is intended to help onboarding engineers navigate the relationships between hardware description concepts and their C++ implementations.

## Core RTLIL Concepts

The Register Transfer Level Intermediate Language (RTLIL) is the primary data structure used to represent a design.

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Design** | The top-level container for a synthesis project, holding all modules and global state. | [kernel/rtlil.h:107-107]() |
| **Module** | Represents a hardware module (like a Verilog `module`). Contains wires, cells, and processes. | [kernel/rtlil.h:108-108]() |
| **Wire** | Represents a physical connection or bus within a module. | [kernel/rtlil.h:109-109]() |
| **Cell** | An instance of another module or a technology primitive (e.g., `$and`, `$dff`). | [kernel/rtlil.h:111-111]() |
| **SigSpec** | A "Signal Specification." A collection of bits from one or more wires or constants. | [kernel/rtlil.h:116-116]() |
| **IdString** | A unique, internalized string identifier used for names of wires, cells, and modules to allow fast comparisons. | [kernel/rtlil.h:129-130]() |

**Sources:** [kernel/rtlil.h:102-130]()

### Natural Language to RTLIL Entity Mapping

This diagram maps common hardware design terms to the specific C++ classes that represent them in the Yosys kernel.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL_Design["The Design"]
        NL_Module["Component / Module"]
        NL_Net["Net / Signal / Bus"]
        NL_Instance["Instance / Gate"]
        NL_Name["Name / Identifier"]
    end

    subgraph "Code Entity Space (RTLIL)"
        CE_Design["RTLIL::Design"]
        CE_Module["RTLIL::Module"]
        CE_Wire["RTLIL::Wire"]
        CE_Cell["RTLIL::Cell"]
        CE_IdString["RTLIL::IdString"]
        CE_SigSpec["RTLIL::SigSpec"]
    end

    NL_Design --> CE_Design
    NL_Module --> CE_Module
    NL_Net --> CE_Wire
    NL_Net --> CE_SigSpec
    NL_Instance --> CE_Cell
    NL_Name --> CE_IdString
```
**Sources:** [kernel/rtlil.h:102-130](), [kernel/rtlil.cc:39-46]()

---

## Synthesis & Optimization Jargon

### ABC / ABC9
**ABC** is an external tool for logic synthesis and verification developed by Berkeley. Yosys integrates it for technology mapping and gate-level optimizations. **ABC9** refers to the newer integration flow that supports sequential synthesis and better timing models.
*   **Implementation:** Handled via the `abc` and `abc9` passes.
*   **Sources:** [passes/techmap/abc.cc:1-25](), [passes/techmap/abc9.cc:36-38]()

### Techmap
The process of mapping abstract RTLIL cells (like `$add`) to specific technology primitives (like a Xilinx `CARRY4`).
*   **Implementation:** The `techmap` pass uses Verilog files as "map files" to define these transformations.
*   **Sources:** [passes/techmap/techmap.cc:1-30]()

### Autoidx
A global counter used to generate unique internal names for cells and wires (e.g., `$abc$1`).
*   **Implementation:** `Autoidx` class in the kernel.
*   **Sources:** [kernel/yosys.h:376-382](), [kernel/yosys.cc:84-84]()

### ConstEval
A utility used to evaluate the constant value of a signal specification within the context of a specific module.
*   **Implementation:** `ConstEval` (or `ConstEvalAig` in specific frontends).
*   **Sources:** [frontends/aiger/aigerparse.cc:69-76]()

---

## Data Flow & Execution

The following diagram illustrates the lifecycle of a design as it moves from source code through the Yosys frontend and into the kernel.

```mermaid
graph LR
    subgraph "Frontend Space"
        Verilog["Verilog Source"]
        Lexer["VerilogLexer (Flex)"]
        Parser["frontend_verilog_yy::parser (Bison)"]
        AST["AST::AstNode"]
    end

    subgraph "Kernel Space"
        RTLIL_Gen["AST::genRTLIL"]
        Design["RTLIL::Design"]
        Passes["Pass Management"]
    end

    Verilog --> Lexer
    Lexer --> Parser
    Parser --> AST
    AST --> RTLIL_Gen
    RTLIL_Gen --> Design
    Design --> Passes
```
**Sources:** [frontends/verilog/verilog_parser.y:36-46](), [frontends/ast/ast.h:30-50](), [frontends/ast/genrtlil.cc:46-70](), [kernel/yosys.cc:263-265]()

### Key Execution Entities

| Symbol | Role | Code Pointer |
|:---|:---|:---|
| `Pass` | Base class for all Yosys commands. Overrides `execute()` to modify the `Design`. | [kernel/register.h:55-55]() |
| `SigMap` | A utility to handle signal aliasing. It tracks which bits are connected together and provides a "canonical" `SigBit` for any given bit. | [kernel/sigtools.h:32-35]() |
| `AstNode` | The intermediate representation used by frontends (like Verilog) before converting to RTLIL. | [frontends/ast/ast.h:126-126]() |
| `ScriptPass` | A specialized `Pass` that executes a sequence of other passes (e.g., `synth_xilinx`). | [kernel/register.h:119-119]() |

**Sources:** [kernel/register.h:55-119](), [frontends/ast/ast.h:126-130]()

---

## Abbreviations & Short-hands

*   **AIG:** And-Inverter Graph. A directed acyclic graph used to represent combinational logic using only AND gates and inverters. Used heavily in ABC integration. [backends/aiger/xaiger.cc:55-59]()
*   **LHS / RHS:** Left-Hand Side / Right-Hand Side. Usually refers to the targets and sources of an assignment in Verilog or AST. [frontends/verilog/verilog_parser.y:101-110]()
*   **FF:** Flip-Flop. [kernel/rtlil.h:51-51]()
*   **LUT:** Look-Up Table. The primary logic element in FPGAs. [passes/techmap/abc9.cc:129-131]()
*   **XAIGER:** An extended AIGER format used to pass timing and box information between Yosys and ABC9. [backends/aiger/xaiger.cc:41-41]()

**Sources:** [backends/aiger/xaiger.cc:1-60](), [frontends/verilog/verilog_parser.y:100-110]()
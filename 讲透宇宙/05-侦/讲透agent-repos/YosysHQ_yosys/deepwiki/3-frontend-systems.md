<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/yosys · page 3 Frontend Systems · fetched 2026-11-19 -->

# Frontend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontends/ast/ast.cc](frontends/ast/ast.cc)
- [frontends/ast/ast.h](frontends/ast/ast.h)
- [frontends/ast/genrtlil.cc](frontends/ast/genrtlil.cc)
- [frontends/ast/simplify.cc](frontends/ast/simplify.cc)
- [frontends/verific/Makefile.inc](frontends/verific/Makefile.inc)
- [frontends/verific/verific.cc](frontends/verific/verific.cc)
- [frontends/verific/verific.h](frontends/verific/verific.h)
- [frontends/verific/verificsva.cc](frontends/verific/verificsva.cc)
- [frontends/verilog/const2ast.cc](frontends/verilog/const2ast.cc)
- [frontends/verilog/preproc.cc](frontends/verilog/preproc.cc)
- [frontends/verilog/preproc.h](frontends/verilog/preproc.h)
- [frontends/verilog/verilog_frontend.cc](frontends/verilog/verilog_frontend.cc)
- [frontends/verilog/verilog_frontend.h](frontends/verilog/verilog_frontend.h)
- [frontends/verilog/verilog_lexer.l](frontends/verilog/verilog_lexer.l)
- [frontends/verilog/verilog_parser.y](frontends/verilog/verilog_parser.y)
- [passes/cmds/write_file.cc](passes/cmds/write_file.cc)
- [passes/hierarchy/hierarchy.cc](passes/hierarchy/hierarchy.cc)
- [tests/opt/opt_merge_properties.ys](tests/opt/opt_merge_properties.ys)
- [tests/sva/nested_clk_else.sv](tests/sva/nested_clk_else.sv)
- [tests/sva/sva_range.sv](tests/sva/sva_range.sv)
- [tests/verific/sva_continue_on_err.ys](tests/verific/sva_continue_on_err.ys)
- [tests/verific/sva_continue_on_err_explosion.ys](tests/verific/sva_continue_on_err_explosion.ys)
- [tests/verific/sva_no_continue_on_err.ys](tests/verific/sva_no_continue_on_err.ys)
- [tests/verilog/macro_arg_tromp.sv](tests/verilog/macro_arg_tromp.sv)
- [tests/verilog/macro_arg_tromp.ys](tests/verilog/macro_arg_tromp.ys)

</details>



The frontend systems in Yosys are responsible for parsing input Hardware Description Language (HDL) files and converting them into Yosys's internal Register Transfer Level Intermediate Language (RTLIL) representation. This document covers the core components of the frontend architecture, how various language frontends work, and how they interact with the rest of Yosys.

For information about Yosys's internal RTLIL representation, see [RTLIL Representation](#2.1).

## Frontend Architecture Overview

Yosys uses a modular frontend architecture that can be extended to support different hardware description languages. The primary frontends include:

1. **Verilog/SystemVerilog Frontend** — Native parser for Verilog and limited SystemVerilog. For details, see [Verilog Frontend](#3.1).
2. **Verific Integration** — Commercial parser integration for full SystemVerilog and VHDL support. For details, see [Verific Integration](#3.2).
3. **Other Frontends** — Support for formats like BLIF, JSON, Liberty, and RTLIL. For details, see [Other Frontends](#3.3).

### Frontend Processing Flow

```mermaid
flowchart TB
    hdl["HDL Source Files"]
    rtlil["RTLIL Representation"]
    
    subgraph frontend_systems["Frontend Systems"]
        direction TB
        subgraph parsers["Language Parsers"]
            verilog["Verilog Parser\n(verilog_parser.y)"]
            verific["Verific Parser\n(verific.cc)"]
        end
        
        subgraph ast_processing["AST Processing"]
            ast["AST (ast.h)"]
            simplify["AST Simplification\n(simplify.cc)"]
            genrtlil["AST to RTLIL Conversion\n(genrtlil.cc)"]
        end
    end
    
    hdl --> parsers
    parsers --> ast
    ast --> simplify
    simplify --> genrtlil
    genrtlil --> rtlil
```
Sources: [frontends/ast/ast.h:20-25](), [frontends/verilog/verilog_frontend.cc:20-25](), [frontends/ast/genrtlil.cc:20-25]()

## Frontend Libraries

### AST Frontend Library

The Abstract Syntax Tree (AST) frontend library provides the foundation for representing parsed HDL code before conversion to RTLIL. It is not a frontend itself but serves as a shared infrastructure for language-specific frontends.

```mermaid
classDiagram
    class AstNode {
        +AstNodeType type
        +vector~unique_ptr~AstNode~~ children
        +map~IdString, unique_ptr~AstNode~~ attributes
        +string str
        +vector~State~ bits
        +bool is_signed
        +bool is_reg
        +bool range_valid
        +simplify(bool, int, int, bool) bool
    }
    
    class AstNodeType {
        <<enumeration>>
        AST_MODULE
        AST_WIRE
        AST_CELL
        AST_ASSIGN
        AST_PARAMETER
        AST_CONSTANT
        AST_FUNCTION
        AST_ALWAYS
        AST_BLOCK
    }
    
    AstNode --> AstNodeType : type
    AstNode --> "0..*" AstNode : children
```

The AST represents the design hierarchy with nodes for modules, wires, and behavioral constructs. Each `AstNode` tracks its source location via `location` [frontends/ast/ast.h:224-224]().

Key AST processing functions include:
- `AstNode::simplify()`: Performs constant folding, structure normalization, and unrolls loops [frontends/ast/simplify.cc:263-263]().
- `genRTLIL()`: Converts the simplified AST into RTLIL modules and cells [frontends/ast/genrtlil.cc:20-27]().

Sources: [frontends/ast/ast.h:35-45](), [frontends/ast/ast.cc:204-240](), [frontends/ast/simplify.cc:43-45]()

## Language-Specific Frontends

### Verilog Frontend
The native Verilog frontend implements a pipeline starting with a custom preprocessor (`preproc.cc`) that handles `` `define ``, `` `include ``, and conditional compilation [frontends/verilog/preproc.cc:29-32](). The lexer (`verilog_lexer.l`) and Bison-based parser (`verilog_parser.y`) then construct the AST. For details, see [Verilog Frontend](#3.1).

Sources: [frontends/verilog/verilog_lexer.l:29-32](), [frontends/verilog/verilog_parser.y:29-33](), [frontends/verilog/verilog_frontend.cc:42-46]()

### Verific Integration
Yosys integrates with the commercial Verific library to support advanced SystemVerilog and VHDL. The `VerificImporter` class [frontends/verific/verific.h:67-67]() maps Verific netlists to RTLIL. It also includes specialized SVA (SystemVerilog Assertions) support by constructing non-deterministic FSMs (`SvaNFsmNode`) and converting them to deterministic logic [frontends/verific/verificsva.cc:87-103](). For details, see [Verific Integration](#3.2).

Sources: [frontends/verific/verific.cc:99-102](), [frontends/verific/verific.cc:222-222](), [frontends/verific/verificsva.cc:123-140]()

## AST Processing

### AST Simplification
Simplification is a multi-stage process governed by `AstNode::simplify`. It handles:
- **Constant Folding**: Evaluating expressions during parsing.
- **Loop Unrolling**: Expanding `for` and `generate` loops [frontends/ast/simplify.cc:261-262]().
- **Hierarchy Flags**: Propagating `in_lvalue` and `in_param` status through the tree [frontends/ast/simplify.cc:65-141]().

Sources: [frontends/ast/simplify.cc:902-1037]()

### AST to RTLIL Conversion
The conversion logic in `genrtlil.cc` translates abstract constructs into concrete RTLIL objects. For example:
- `uniop2rtlil` and `binop2rtlil` create `RTLIL::Cell` objects for operators like `$add` or `$not` [frontends/ast/genrtlil.cc:46-133]().
- `mux2rtlil` generates `$mux` or `$ternary` cells [frontends/ast/genrtlil.cc:136-164]().

Sources: [frontends/ast/genrtlil.cc:310-350]()

## Supported Language Features

| Feature | Verilog Frontend | Verific Integration |
|---------|------------------|---------------------|
| Verilog-2005 | Full support | Full support |
| SystemVerilog | Limited (subset) | Full support |
| VHDL | Not supported | Full support |
| SVA | Limited (formal) | Advanced (FSM-based) |

Sources: [frontends/verilog/verilog_frontend.cc:82-87](), [frontends/verific/verific.cc:115-116](), [frontends/verific/verificsva.cc:21-47]()

## Key Classes and Their Roles

| Class/Struct | File | Role |
|--------------|------|------|
| `AstNode` | `frontends/ast/ast.h` | Base unit of the Abstract Syntax Tree. |
| `VerilogLexer` | `frontends/verilog/verilog_lexer.l` | Tokenizes Verilog source for the parser. |
| `VerificImporter` | `frontends/verific/verific.cc` | Main engine for importing Verific Netlists. |
| `SvaFsm` | `frontends/verific/verificsva.cc` | Manages SVA-to-logic conversion via FSMs. |
| `VerilogFrontend` | `frontends/verilog/verilog_frontend.cc` | Command-line interface for `read_verilog`. |

Sources: [frontends/ast/ast.h:174-175](), [frontends/verific/verific.h:67-67](), [frontends/verific/verificsva.cc:123-123](), [frontends/verilog/verilog_frontend.cc:74-74]()

---


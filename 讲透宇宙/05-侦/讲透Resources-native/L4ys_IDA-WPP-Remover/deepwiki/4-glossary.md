<!-- source: DeepWiki mcp.deepwiki.com · repo L4ys/IDA-WPP-Remover · page 4 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida-plugin.json](ida-plugin.json)
- [wpp_remover.py](wpp_remover.py)

</details>



## Purpose and Scope
This page provides comprehensive technical definitions for the terminology, IDA Pro SDK classes, Hex-Rays microcode components, and configuration keys used throughout the `IDA-WPP-Remover` codebase. Each entry details the conceptual role of the entity and links directly to its implementation or reference within the project files.

---

## Core Technical Terms and Code Entities

### WPP (Windows Software Trace Preprocessor)
A tracing mechanism built into the Windows Driver Framework (WDF) and user-mode applications that generates heavy binary logging calls. In decompiled pseudocode, these manifest as verbose function calls cluttering the analysis window.
- **Sources:** [README.md:1-5]()

### WPP_SF_*
A naming convention prefix used by WPP trace functions (e.g., `WPP_SF_d`, `WPP_SF_qdd`). The plugin inspects function names starting with this prefix to identify trace generation sites during microcode optimization.
- **Sources:** [wpp_remover.py:19-20]()

### microcode
The intermediate representation (IR) utilized by the Hex-Rays decompiler engine. Microcode breaks down complex assembly instructions into simpler operations (`mop_t`, `minsn_t`), allowing programmatic analysis and transformation before final pseudocode emission.
- **Sources:** [README.md:37-39](), [wpp_remover.py:7-11]()

### optblock_t
An IDA Hex-Rays SDK base class (`ida_hexrays.optblock_t`) subclassed by the plugin to implement custom microcode optimization passes at the basic block level. Its `func(self, blk)` method is invoked by the decompiler engine for every basic block.
- **Sources:** [wpp_remover.py:7-11]()

### m_call
A microcode instruction opcode (`ida_hexrays.m_call`) representing a function call operation within a basic block. The plugin filters for this opcode to locate invocation instructions.
- **Sources:** [wpp_remover.py:18-18]()

### mop_v
A microcode operand type (`ida_hexrays.mop_v`) indicating that an operand references an offset or global address (such as a target function address). Combined with `m_call`, it allows the plugin to resolve the callee symbol name via `ida_name.get_name()`.
- **Sources:** [wpp_remover.py:18-19]()

### m_nop / make_nop
A method on basic blocks (`blk.make_nop(ins)`) that replaces a given microcode instruction with a no-operation instruction (`m_nop`), effectively eradicating the WPP tracing call from the decompiler's pipeline.
- **Sources:** [README.md:37-39](), [wpp_remover.py:21-21]()

### mblock_t
The data structure representing a basic block of microcode instructions (`ida_hexrays.mblock_t`), containing the instruction list head (`blk.head`) and iterator pointers.
- **Sources:** [wpp_remover.py:8-23]()

### UI_Hooks
An IDA kernel window hook class (`ida_kernwin.UI_Hooks`) subclassed as `HexraysPopupHook` to intercept user interface events, specifically populating context menus inside pseudocode windows.
- **Sources:** [wpp_remover.py:27-35]()

### BWN_PSEUDOCODE
A widget type constant (`ida_kernwin.BWN_PSEUDOCODE`) used to verify that the active window is a Hex-Rays pseudocode view before attaching context menu actions or refreshing views.
- **Sources:** [wpp_remover.py:33-33](), [wpp_remover.py:79-80]()

### PLUGIN_ENTRY
The module-level function required by IDA Pro's plugin loading architecture. It instantiates and returns the main plugin controller class `wpp_remover_plugin_t`.
- **Sources:** [wpp_remover.py:133-134]()

### f_PE
An IDA file type constant (`ida_ida.f_PE`) representing Windows Portable Executable binaries. The plugin verifies this file type during initialization to ensure it only activates for Windows binaries.
- **Sources:** [wpp_remover.py:105-105]()

### hcli
Hex-Rays Command Line Interface tool recommended for managing and installing IDA plugins via package management commands (`hcli plugin install wpp-remover`).
- **Sources:** [README.md:14-18]()

### IDAMetadataDescriptorVersion
A required integer key in the `ida-plugin.json` manifest file specifying the version of the IDA plugin metadata descriptor schema.
- **Sources:** [ida-plugin.json:1-2]()

---

## Architectural Mapping Diagrams

### Diagram 1: Natural Language Space to Code Entity Space - Lifecycle & UI

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        EntryPoint["Plugin Entry Point"]
        PEValidation["Windows PE Validation"]
        UIHook["Context Menu Hook"]
        ToggleHandler["Toggle Action Handler"]
    end

    subgraph CodeSpace["Code Entity Space"]
        PE["PLUGIN_ENTRY() -> wpp_remover_plugin_t"]
        WINF["wpp_remover_plugin_t.is_windows_file() -> ida_ida.f_PE"]
        HOOK["HexraysPopupHook -> finish_populating_widget_popup()"]
        ACT["wpp_remover_plugin_t.toggle_handler() -> ToggleActionHandler"]
    end

    EntryPoint --> PE
    PEValidation --> WINF
    UIHook --> HOOK
    ToggleHandler --> ACT
```
**Sources:** [wpp_remover.py:103-106](), [wpp_remover.py:32-35](), [wpp_remover.py:66-89](), [wpp_remover.py:133-134]()

### Diagram 2: Natural Language Space to Code Entity Space - Microcode Pass

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        OptimizerPass["Microcode Optimizer Pass"]
        BlockTraversal["Basic Block Traversal"]
        CallDetection["WPP Call Detection"]
        InstructionRemoval["NOP Replacement"]
    end

    subgraph CodeSpace["Code Entity Space"]
        OPT["wpp_remover_optimizer_t(ida_hexrays.optblock_t)"]
        BLK["wpp_remover_optimizer_t.func(blk)"]
        DET["ins.opcode == ida_hexrays.m_call AND ins.l.t == ida_hexrays.mop_v"]
        NAM["ida_name.get_name(ins.l.g).startswith('WPP_SF_')"]
        NOP["blk.make_nop(ins)"]
    end

    OptimizerPass --> OPT
    BlockTraversal --> BLK
    CallDetection --> DET
    CallDetection --> NAM
    InstructionRemoval --> NOP
```
**Sources:** [wpp_remover.py:7-25]()
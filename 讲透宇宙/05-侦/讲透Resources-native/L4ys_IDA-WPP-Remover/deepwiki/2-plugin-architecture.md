<!-- source: DeepWiki mcp.deepwiki.com · repo L4ys/IDA-WPP-Remover · page 2 Plugin Architecture · fetched 2026-11-16 -->

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wpp_remover.py](wpp_remover.py)

</details>



The architecture of `IDA-WPP-Remover` is organized around three modular components defined in `wpp_remover.py`: the plugin lifecycle manager (`wpp_remover_plugin_t`), the Hex-Rays microcode optimizer (`wpp_remover_optimizer_t`), and the user interface integration layer (`HexraysPopupHook` and associated action handlers). Together, these components hook into IDA Pro's plugin system and the Hex-Rays decompiler pipeline to identify and strip Windows Software Trace Preprocessor (`WPP_SF_*`) logging calls from decompiled pseudocode.

```mermaid
graph TD
    A["PLUGIN_ENTRY"] --> B["wpp_remover_plugin_t"]
    B --> C["wpp_remover_optimizer_t"]
    B --> D["HexraysPopupHook"]
    D --> E["ToggleActionHandler"]

    subgraph "Core Components"
        B
        C
        D
        E
    end
```
Sources: [wpp_remover.py:7-134]()

---

## 2.1. Plugin Lifecycle (`wpp_remover_plugin_t`)

The plugin lifecycle is managed by `wpp_remover_plugin_t`, which inherits from `ida_idaapi.plugin_t` [wpp_remover.py:38-39](). It acts as the entry point coordinator for the module, handling environment validation (ensuring target binaries are Windows PE files), initializing the Hex-Rays decompiler API, managing the installation state of the microcode optimizer, and registering UI hooks and context menu actions.

For complete technical details on initialization checks, platform validation, and teardown procedures, see [Plugin Lifecycle (wpp_remover_plugin_t)](#2.1).

Sources: [wpp_remover.py:38-134]()

---

## 2.2. Microcode Optimizer (`wpp_remover_optimizer_t`)

The microcode optimizer is implemented via `wpp_remover_optimizer_t`, which extends `ida_hexrays.optblock_t` [wpp_remover.py:7-11](). It hooks into the Hex-Rays optimization pipeline at the basic block level (`optblock_t.func`). During code traversal, it inspects block instructions for `m_call` opcodes with operand types matching `mop_v` that resolve to symbol names starting with `WPP_SF_` [wpp_remover.py:17-20](). When matched, these instructions are neutralized using `blk.make_nop(ins)` [wpp_remover.py:21]().

For detailed mechanics on block traversal, instruction opcode matching, and microcode return semantics, see [Microcode Optimizer (wpp_remover_optimizer_t)](#2.2).

Sources: [wpp_remover.py:7-25]()

---

## 2.3. UI Integration and Toggle Action

User interaction is handled through UI extension hooks and registered actions. `HexraysPopupHook` inherits from `ida_kernwin.UI_Hooks` [wpp_remover.py:27-29]() to intercept context menu population events specifically within the pseudocode view (`BWN_PSEUDOCODE`) [wpp_remover.py:32-33](). It dynamically attaches the `"wpp_remover:toggle"` action [wpp_remover.py:34](), which is backed by `ToggleActionHandler` [wpp_remover.py:67-89]() to enable or disable the optimizer at runtime and force an immediate refresh of the decompiler view [wpp_remover.py:72-83]().

For details on hook installation, action registration structures, and view refreshing, see [UI Integration and Toggle Action](#2.3).

Sources: [wpp_remover.py:27-90]()

---


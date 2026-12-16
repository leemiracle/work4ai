<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/lucid · page 5 Utility Layer · fetched 2026-11-16 -->

# Utility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/util/__init__.py](plugins/lucid/util/__init__.py)

</details>



The utility layer (`plugins/lucid/util/`) serves as the foundational integration bridge within Lucid, connecting low-level IDA Pro SDK APIs, Hex-Rays decompiler internals, and higher-level Python abstractions [plugins/lucid/util/__init__.py:1-1](). It encapsulates boilerplate operations, SDK version compatibility checks, text manipulation routines, and runtime reflection helpers used across the core plugin and user interface layers.

As a parent page, this document provides a high-level overview of the utility subsystems. For comprehensive technical breakdowns, refer to the child pages:
- [Hex-Rays Utilities](#5.1)
- [IDA and Python Helpers](#5.2)

---

## 5.1 Hex-Rays Utilities

The Hex-Rays utility module abstracts direct interaction with the Hex-Rays decompiler engine. It provides reliable mechanisms for extracting microcode (`mba_t`), inspecting and iterating through optimization and maturity levels (`MMAT_*`), querying active decompiler widget instances (`vdui_t`), and mapping abstract syntax tree (`ctree`) nodes back to disassembly effective addresses (`ea`) and text coordinates.

For details on microcode maturity reflection, widget enumeration, and ctree coordinate mapping, see [Hex-Rays Utilities](#5.1).

```mermaid
graph TD
    NaturalLanguageSpace["Hex-Rays Microcode & Ctree Engine"] --> CodeEntitySpace["plugins/lucid/util/"]
    
    subgraph CodeEntitySpace
        A["get_microcode"] --> B["mba_t"]
        C["get_all_vdui"] --> D["vdui_t"]
        E["ctree_mapping"] --> F["citem_t"]
    end
    
    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```

Sources: [plugins/lucid/util/__init__.py:1-1]()

---

## 5.2 IDA and Python Helpers

The IDA and Python helper module bridges native SDK callbacks with Python runtime paradigms. It manages feature availability gates (such as confirming Hex-Rays presence), processes IDA's colored text markup tags (`tag_text`), simplifies custom action registration via context wrappers (`IDACtxEntry`), manages UI event hooks (`UIHooks`), and implements hot-reload machinery for seamless development cycles (`reload_package`).

For details on action handling, UI hook management, and dynamic package reloading, see [IDA and Python Helpers](#5.2).

```mermaid
graph TD
    NaturalLanguageSpace["IDA Pro SDK & Python Runtime"] --> CodeEntitySpace["plugins/lucid/util/"]
    
    subgraph CodeEntitySpace
        G["hexrays_available"] --> H["DecompilerCheck"]
        I["tag_text"] --> J["MarkupParser"]
        K["IDACtxEntry"] --> L["ActionHandler"]
        M["reload_package"] --> N["HotReload"]
    end
    
    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```

Sources: [plugins/lucid/util/__init__.py:1-1]()

---


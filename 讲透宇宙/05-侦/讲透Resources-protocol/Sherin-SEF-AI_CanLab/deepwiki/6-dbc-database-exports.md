<!-- source: DeepWiki mcp.deepwiki.com · repo Sherin-SEF-AI/CanLab · page 6 DBC Database & Exports · fetched 2026-11-16 -->

# DBC Database & Exports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/dbc_manager.py](canlab/core/dbc_manager.py)
- [canlab/core/lua_exporter.py](canlab/core/lua_exporter.py)
- [canlab/tabs/auto_re_tab.py](canlab/tabs/auto_re_tab.py)
- [canlab/tabs/dbc_builder_tab.py](canlab/tabs/dbc_builder_tab.py)
- [canlab/tabs/injection_tab.py](canlab/tabs/injection_tab.py)
- [canlab/tabs/plot_tab.py](canlab/tabs/plot_tab.py)
- [canlab/tabs/timeline_tab.py](canlab/tabs/timeline_tab.py)

</details>



This page provides a high-level overview of signal database management, bit-level coordinate mapping, and output generation within CanLab. The signal database subsystem bridges raw CAN frame payloads to semantic, engineering-unit signals using database definitions (primarily `.dbc` format via `cantools`). 

For deep technical details, see the child pages:
- [DBC Manager, Bit Coordinates & Builder Tab](#6.1)
- [Export & Interchange Formats](#6.2)

---

## 1. DBC Database Architecture & cantools Integration

CanLab manages signal decoding and encoding via a centralized database wrapper [canlab/core/dbc_manager.py:1-15](). All encode and decode operations pass through canonical signal dictionaries normalized by `norm_signal` and compiled into runtime databases via `signals_to_dbc_string` and `cantools.database.load_string` [canlab/core/dbc_manager.py:4-7](). 

This design guarantees that any signals defined or modified within the application can be serialized back to disk without format degradation or version incompatibilities in the underlying libraries.

### Diagram: DBC Pipeline Architecture
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Raw Signal Definitions"]
        B["Decoded Engineering Values"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C["norm_signal() in dbc_manager.py"]
        D["signals_to_dbc_string()"]
        E["cantools.database.load_string()"]
        F["decode_frame() / encode_frame()"]
    end

    A --> C
    C --> D
    D --> E
    E --> F
    F --> B

    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```

Sources: [canlab/core/dbc_manager.py:1-74]()

---

## 2. DBC Builder Tab & Bit-Level Authoring

The graphical interface for signal management is centralized in `DBCBuilderTab` [canlab/tabs/dbc_builder_tab.py:23-28](). It provides a split-view workspace containing a searchable signal list, a signal metadata editor grid, and interactive undo/redo capabilities [canlab/tabs/dbc_builder_tab.py:36-171]().

Users can author new signals, adjust bit coordinates (supporting both little-endian LSB and Motorola/big-endian sawtooth conventions), define value tables/enums, and trigger automated drafting or cross-referencing against open-source repositories like `commaai/opendbc` [canlab/tabs/dbc_builder_tab.py:84-96]().

### Diagram: Builder UI & State Flow
```mermaid
graph LR
    subgraph CodeEntitySpace["Code Entity Space"]
        UI["DBCBuilderTab"]
        State["get_state() / dbc_updated"]
        Mgr["dbc_manager.py"]
    end

    UI -->|"Edits / Undo / Redo"| State
    State -->|"Emits Signal"| Mgr
    Mgr -->|"Refreshes List"| UI

    style UI fill:#none,stroke:#333,stroke-width:2px
    style State fill:#none,stroke:#333,stroke-width:2px
    style Mgr fill:#none,stroke:#333,stroke-width:2px
```

Sources: [canlab/tabs/dbc_builder_tab.py:23-125](), [canlab/core/dbc_manager.py:1-15]()

---

## 3. Export & Interchange Formats

Beyond native DBC files, CanLab supports importing and exporting a wide variety of industry-standard interchange formats and target-specific script generators [canlab/tabs/dbc_builder_tab.py:94-123](). 

Key supported exporters include:
- **Wireshark Lua Dissectors**: Generated via `signals_to_lua_dissector()` to parse custom CAN payloads and extract signals using performant, load-time field registrations compatible with Lua 5.1 through 5.4 [canlab/core/lua_exporter.py:1-85]().
- **AUTOSAR ARXML**: Import and export of AUTOSAR 4.x system templates.
- **Vector CANdb++**: Export with extended `BA_` attribute blocks.
- **openpilot DBC**: Strict formatting tailored for comma.ai tooling.

Sources: [canlab/tabs/dbc_builder_tab.py:94-123](), [canlab/core/lua_exporter.py:1-85]()

---

## Child Pages

- [DBC Manager, Bit Coordinates & Builder Tab](#6.1)
- [Export & Interchange Formats](#6.2)

---


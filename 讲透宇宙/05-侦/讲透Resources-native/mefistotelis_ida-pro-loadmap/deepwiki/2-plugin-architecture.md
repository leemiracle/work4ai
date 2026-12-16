<!-- source: DeepWiki mcp.deepwiki.com · repo mefistotelis/ida-pro-loadmap · page 2 Plugin Architecture · fetched 2026-11-16 -->

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/LoadMap.cpp](src/LoadMap.cpp)

</details>



## Purpose and Scope
This page provides a high-level overview of the LoadMap plugin architecture within the IDA Pro environment. It describes how the plugin interfaces with the IDA SDK lifecycle, processes map files to compute linear addresses, applies parsed symbols to the IDA database, and manages persistent user configurations. 

For deep technical details, refer to the child sections:
- [Plugin Lifecycle and IDA Integration](#2.1)
- [Symbol Application Loop](#2.2)
- [Configuration and Options Dialog](#2.3)

Sources: `src/LoadMap.cpp:1-188`

---

## 2.1 Plugin Lifecycle and IDA Integration
The plugin is structured around the standard IDA Pro `PLUGIN` descriptor interface. Upon loading, the initialization routine checks database compatibility, registers menu integrations or hotkeys, and prepares the workspace. During execution, it prompts the user for a map file, coordinates with the parsing subsystem, and utilizes IDA SDK window utilities (such as wait boxes) to report progress.

```mermaid
title "Plugin Lifecycle and IDA SDK Integration Flow"
graph TD
    Load["IDA Pro Startup"] --> Init["PLUGIN::init() src/LoadMap.cpp"]
    Init --> Register["Register Hotkey / Menu Item"]
    Register --> UserAction["User Invokes Plugin"]
    UserAction --> Run["PLUGIN::run() src/LoadMap.cpp"]
    Run --> Term["PLUGIN::term() src/LoadMap.cpp"]
```

Sources: `src/LoadMap.cpp:1-188`

For details, see [Plugin Lifecycle and IDA Integration](#2.1).

---

## 2.2 Symbol Application Loop
Once a map file is loaded and parsed, the plugin iterates through the parsed entries line by line. It tracks segment state transitions, computes linear addresses using IDA segment APIs, and resolves conflicts according to user-defined options. Symbol names and comments are injected into the database via SDK functions, handling vendor-specific formats like DeDe prefixes where applicable.

```mermaid
title "Symbol Application and Address Computation"
graph TD
    LineParsed["MapFile::MAPSymbol parsed line"] --> Calc["linearAddressToSymbolAddr() src/LoadMap.cpp"]
    Calc --> GetSeg["get_segm_num() / getnseg()"]
    GetSeg --> CheckOpts["Check g_options.bNameApply"]
    CheckOpts -->|Name| SetName["set_name()"]
    CheckOpts -->|Comment| SetCmt["set_cmt()"]
    SetName --> DB["IDA Database"]
    SetCmt --> DB
```

Sources: `src/LoadMap.cpp:55-92`

For details, see [Symbol Application Loop](#2.2).

---

## 2.3 Configuration and Options Dialog
User preferences are encapsulated within the `PLUGIN_OPTIONS` structure (`g_options`), which controls whether symbols apply to names or comments, whether existing entries are replaced, and if verbose logging is enabled. The options are exposed via an interactive dialog constructed using `ask_form()`, and persisted to disk via `write_config_file()` utilizing the `cfgopt_t` options table (`g_optsinfo`).

```mermaid
title "Configuration Management and Options Flow"
graph TD
    GlobalOpts["PLUGIN_OPTIONS g_options src/LoadMap.cpp"] --> OptInfo["cfgopt_t g_optsinfo[]"]
    OptInfo --> Dialog["showOptionsDlg() using ask_form()"]
    Dialog -->|User Input| GlobalOpts
    GlobalOpts --> FileWrite["write_config_file()"]
    GlobalOpts --> VerboseCheck["showMsg() using vmsg()"]
```

Sources: `src/LoadMap.cpp:54-185`

For details, see [Configuration and Options Dialog](#2.3).

---


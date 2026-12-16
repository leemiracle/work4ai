<!-- source: DeepWiki mcp.deepwiki.com · repo secrary/Andromeda · page 2 CLI and Interactive REPL · fetched 2026-11-16 -->

# CLI and Interactive REPL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Andromeda/Andromeda.cpp](Andromeda/Andromeda.cpp)

</details>



## Purpose and Scope
This section provides an overview of the command-line interface (CLI) and interactive Read-Eval-Print Loop (REPL) for Andromeda, centered around the application entry point in `Andromeda/Andromeda.cpp`. The REPL provides an interactive shell for querying Android APK contents, inspecting manifests, analyzing DEX bytecode, and reviewing security attributes. 

This is a parent page. For detailed command definitions, see [Command Reference](#2.1). For terminal UX details, history, and color output helpers, see [Terminal UX: linenoise and Color Output](#2.2).

Sources: `Andromeda/Andromeda.cpp:1-120`

---

## Entry Point and Initialization
The executable starts in `main` within `Andromeda/Andromeda.cpp`. The application clears the screen using `utils::clrscr()`, prints the banner, and checks for command-line arguments. If fewer than two arguments are supplied, it prints usage information and exits.

```
+-------------------------------------------------------------+
| Andromeda Entry Point & Initialization                      |
+-------------------------------------------------------------+
| main(argc, argv)                                            |
|   ├── utils::clrscr()                                       |
|   ├── color_printf(...)                                     |
|   ├── Argument Validation (argc < 2 -> usage())             |
|   ├── setbuf(stdout, nullptr) [Disable stdout buffering]    |
|   └── fs::absolute(argv[1]) [Validate target APK path]      |
+-------------------------------------------------------------+
```
Sources: `Andromeda/Andromeda.cpp:101-120`

Standard output buffering is explicitly disabled via `setbuf(stdout, nullptr)` to ensure prompt responsiveness during interactive sessions [Andromeda/Andromeda.cpp:111-112].

Sources: `Andromeda/Andromeda.cpp:101-120`

---

## Interactive REPL and Command Dispatch
Once the target APK file path is validated, Andromeda establishes a tab-completion callback using the `linenoise` library [Andromeda/Andromeda.cpp:121-208]. The completion logic inspects the leading characters of the current edit buffer to suggest matching commands and aliases (e.g., `e` maps to `ep`, `entry_points`, `epe`, `entry_points_extended`, `exit`) [Andromeda/Andromeda.cpp:122-208].

```mermaid
graph TD
    A["User Input Buffer"] --> B{"First Character?"}
    B -->|"e"| C["linenoise::emplace_back(ep / entry_points / epe / exit)"]
    B -->|"a"| D["linenoise::emplace_back(activities)"]
    B -->|"d"| E["linenoise::emplace_back(dis / disassemble / dump_libs)"]
    B -->|"c"| F["linenoise::emplace_back(class / certificate / cls / clr)"]
    B -->|"m"| G["linenoise::emplace_back(manifest / methods)"]
    B -->|"s"| H["linenoise::emplace_back(strings / services / str)"]
    B -->|"l"| I["linenoise::emplace_back(libs / libs_hash / language)"]
```
*Figure 1: REPL Tab-Completion Mapping Flow.*

Sources: `Andromeda/Andromeda.cpp:121-208`

---

## Sub-Topics and Child Pages

- **Command Reference**: For a comprehensive list of all REPL commands and aliases (`ep`, `epe`, `activities`, `services`, `receivers`, `manifest`, `perms`, `classes`, `methods`, `dis`, `certificate`, `libs`, `strings`, `lang`, `clr`) and the underlying `andromeda::apk` methods they invoke, see [Command Reference](#2.1).
- **Terminal UX: linenoise and Color Output**: For details on the tab-completion callback implementation, command history management, unbuffered output handling, and `color::color_printf` wrappers, see [Terminal UX: linenoise and Color Output](#2.2).

Sources: `Andromeda/Andromeda.cpp:1-208`

---


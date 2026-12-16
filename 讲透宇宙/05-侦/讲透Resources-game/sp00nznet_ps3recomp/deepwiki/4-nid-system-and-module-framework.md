<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/ps3recomp · page 4 NID System and Module Framework · fetched 2026-11-16 -->

# NID System and Module Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/NID_SYSTEM.md](docs/NID_SYSTEM.md)
- [docs/PLATFORM_ABSTRACTION.md](docs/PLATFORM_ABSTRACTION.md)
- [docs/RUNTIME.md](docs/RUNTIME.md)
- [docs/SYSCALLS.md](docs/SYSCALLS.md)
- [include/ps3emu/nid.h](include/ps3emu/nid.h)

</details>



The PS3 uses a compact symbolic linking system based on **NIDs (Name IDentifiers)**. Instead of linking by string names, the PS3 OS and recompiled binaries resolve imports by matching a 32-bit hash (the NID) against a registry of exported functions provided by HLE modules.

### High-Level Resolution Flow

In `ps3recomp`, the recompiler replaces PPU import stubs with calls to a dispatcher. At runtime, this dispatcher uses the global module registry to find the corresponding C function implementation.

```mermaid
graph TD
    subgraph "Recompiled Code Space"
        A["Recompiled Function"] -- "Call Import Stub" --> B["nid_dispatch(NID)"]
    end

    subgraph "Module Framework (Code Entity Space)"
        B -- "Lookup" --> C["ps3_resolve_func_nid(nid)"]
        C -- "Iterate" --> D["g_ps3_module_registry"]
        D -- "Search" --> E["ps3_module: cellFs"]
        D -- "Search" --> F["ps3_module: cellPad"]
        E -- "Find NID" --> G["ps3_nid_table"]
        G -- "Match" --> H["ps3_nid_entry"]
    end

    subgraph "HLE Implementation Space"
        H -- "Function Pointer" --> I["cellFsOpen (HLE)"]
    end

    I -- "Return" --> A
```
**Sources:** [docs/NID_SYSTEM.md:130-160](), [include/ps3emu/nid.h:171-207]()

---

### NID Computation and Lookup
A **NID** is a 32-bit value derived from the first 4 bytes of a SHA-1 hash of a function name concatenated with a specific salt/suffix [docs/NID_SYSTEM.md:21-35](). 

*   **Algorithm**: `NID = SHA-1(name + suffix)[0..3]` interpreted as a little-endian `uint32_t` [include/ps3emu/nid.h:123-145]().
*   **Default Suffix**: `\x67\x59\x65\x99\x04\x25\x04\x90\x56\x64\x27\x49\x94\x89\x74\x1A` [include/ps3emu/nid.h:120-121]().
*   **Data Structures**: The `ps3_nid_table` holds `ps3_nid_entry` structures, which map a `uint32_t nid` to a human-readable `name` and a `void* handler` (the C function) [include/ps3emu/nid.h:171-181]().

For implementation details on the SHA-1 algorithm used and table search logic, see **[NID Computation and Lookup (#4.1)]**.

**Sources:** [docs/NID_SYSTEM.md:39-85](), [include/ps3emu/nid.h:114-207]()

---

### Module Registration Framework
The framework organizes HLE functions into logical units called `ps3_module`. These modules are registered in a global `g_ps3_module_registry` during runtime initialization [docs/NID_SYSTEM.md:162-181]().

*   **`ps3_module`**: Contains the module name, its loaded status, and tables for both exported functions and variables [docs/NID_SYSTEM.md:183-199]().
*   **Registration Macros**: Developers use macros like `DECLARE_PS3_MODULE` and `REGISTER_FUNC` to populate the NID tables without manual table management [docs/NID_SYSTEM.md:14-15]().
*   **Lifecycle**: Modules support `on_load` and `on_unload` callbacks to manage internal HLE state (e.g., initializing filesystem handles or graphics buffers) [docs/NID_SYSTEM.md:14-15]().

For details on the macro-based registration patterns and the module lifecycle, see **[Module Registration Framework (#4.2)]**.

```mermaid
classDiagram
    class g_ps3_module_registry {
        +ps3_module* modules[128]
        +uint32_t count
    }
    class ps3_module {
        +const char* name
        +bool loaded
        +ps3_nid_table func_table
        +ps3_nid_table var_table
        +on_load_fn on_load
    }
    class ps3_nid_table {
        +ps3_nid_entry* entries
        +uint32_t count
    }
    class ps3_nid_entry {
        +uint32_t nid
        +const char* name
        +void* handler
    }

    g_ps3_module_registry "1" *-- "many" ps3_module : contains
    ps3_module "1" *-- "2" ps3_nid_table : exports
    ps3_nid_table "1" *-- "many" ps3_nid_entry : contains
```
**Sources:** [docs/NID_SYSTEM.md:162-224](), [include/ps3emu/nid.h:171-199]()

---

### Integration with Recompiled Code
During the static recompilation phase, `tools/elf_parser.py` extracts the `(module, NID)` pairs from the original PS3 ELF import tables [docs/NID_SYSTEM.md:101-115](). 

When the recompiled application runs:
1.  The recompiled code calls `ps3_resolve_func_nid(nid)` [docs/NID_SYSTEM.md:165-175]().
2.  The runtime performs a linear scan across all `loaded` modules in the registry [docs/NID_SYSTEM.md:177-178]().
3.  If a match is found, the HLE function is executed.
4.  If no match is found, the system typically logs a warning and returns `CELL_ENOSYS` to the guest code [docs/NID_SYSTEM.md:124-125]().

**Sources:** [docs/NID_SYSTEM.md:117-126](), [docs/NID_SYSTEM.md:162-178]()

---


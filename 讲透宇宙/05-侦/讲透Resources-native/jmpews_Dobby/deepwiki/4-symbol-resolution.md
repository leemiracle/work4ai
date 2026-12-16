<!-- source: DeepWiki mcp.deepwiki.com · repo jmpews/Dobby · page 4 Symbol Resolution · fetched 2026-11-16 -->

# Symbol Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [builtin-plugin/SymbolResolver/CMakeLists.txt](builtin-plugin/SymbolResolver/CMakeLists.txt)
- [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc](builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc)
- [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc](builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc)
- [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver_priv.h](builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver_priv.h)
- [builtin-plugin/SymbolResolver/macho/macho_ctx.cc](builtin-plugin/SymbolResolver/macho/macho_ctx.cc)
- [builtin-plugin/SymbolResolver/macho/macho_ctx.h](builtin-plugin/SymbolResolver/macho/macho_ctx.h)
- [builtin-plugin/SymbolResolver/macho/shared-cache/dyld_cache_format.h](builtin-plugin/SymbolResolver/macho/shared-cache/dyld_cache_format.h)
- [tests/test_native.cpp](tests/test_native.cpp)

</details>



Symbol Resolution is a core subsystem within the Dobby framework that locates and resolves symbols (function addresses) across different executable formats. This system is essential for the hooking process as it allows Dobby to find target functions by name when direct addresses are not known.

## Purpose and Role

The Symbol Resolution system provides a unified API for resolving symbols across different executable formats and platforms. It's primarily used to:

1. Find the memory address of a function by its name
2. Support cross-platform symbol resolution (Mach-O, ELF, and PE formats)
3. Enable hooking of functions by name rather than hardcoded addresses

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:23-114](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238]()

## Architecture Overview

The Symbol Resolution system uses a platform-dependent approach to locate symbols in memory, with specialized implementations for each supported executable format.

```mermaid
graph TD
    A["DobbySymbolResolver API"] --> B{"Platform Detection"}
    B -->|Darwin| C["Mach-O Resolver"]
    B -->|Linux/Android| D["ELF Resolver"]
    B -->|Windows| E["PE Resolver"]
    
    C --> F["Shared Cache\nResolution"]
    C --> G["Mach-O File\nResolution"]
    
    D --> H["dlsym()\nResolution"]
    D --> I["ELF Internal\nResolution"]
    
    F --> J["Symbol Table\nIteration"]
    G --> J
    H --> J
    I --> J
    E --> J
    
    J --> K["Return Symbol\nAddress"]
```

Diagram: Symbol Resolution System Architecture

Sources: [builtin-plugin/SymbolResolver/CMakeLists.txt:11-46](), [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:23-114](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238]()

## Public API

The Symbol Resolution system exposes a single function that serves as the entry point for all symbol resolution requests:

```
void *DobbySymbolResolver(const char *image_name, const char *symbol_name_pattern);
```

Parameters:
- `image_name`: The name of the library/module to search in (can be NULL to search all)
- `symbol_name_pattern`: The name of the symbol to find

Return value:
- The memory address of the resolved symbol, or NULL if not found

Example usage:
```c
void *dlopen_addr = DobbySymbolResolver("dyld", "_dlopen");
if (dlopen_addr) {
    DobbyHook(dlopen_addr, my_dlopen_replacement, &original_dlopen);
}
```

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:23-114](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238](), [tests/test_native.cpp:39-48]()

## Platform-Specific Implementations

### Mach-O Symbol Resolution (Darwin)

The Mach-O symbol resolver is used on macOS and iOS platforms. It handles the unique aspects of Mach-O binaries, including shared cache optimization.

```mermaid
flowchart TD
    A["DobbySymbolResolver\n(image_name, symbol_name)"] --> B{"Process Modules"}
    B --> C{"Image Filter"}
    C -->|"Match"| D{"Check Shared Cache"}
    C -->|"No Match"| B
    
    D -->|"In Shared Cache"| E["shared_cache_get_symbol_table"]
    D -->|"Not in Shared Cache"| F["macho_ctx.symbol_resolve"]
    
    E --> G["macho_iterate_symbol_table"]
    F --> H{"Symbol Found?"}
    G --> H
    
    H -->|"Yes"| I["Return Address + Slide"]
    H -->|"No"| J{"More Modules?"}
    
    J -->|"Yes"| B
    J -->|"No"| K["Special Handling for dyld"]
    
    K --> L["Return Result/NULL"]
```

Diagram: Mach-O Symbol Resolution Process

Key components:
- **ProcessRuntime::getModuleMap()**: Gets list of loaded modules
- **shared_cache_ctx**: Handles optimization for libraries in the shared cache
- **macho_ctx**: Contains methods for symbol resolution within a Mach-O binary
- **Special dyld handling**: Specific code path for resolving symbols in the dyld library

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:23-114](), [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:178-201](), [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:384-419]()

### ELF Symbol Resolution (Linux/Android)

The ELF symbol resolver works on Linux and Android platforms, handling the ELF binary format.

```mermaid
flowchart TD
    A["DobbySymbolResolver\n(image_name, symbol_name)"] --> B["dlsym(RTLD_DEFAULT, symbol)"]
    
    B --> C{"Symbol Found?"}
    C -->|"Yes"| D["Return Symbol Address"]
    C -->|"No"| E["resolve_elf_internal_symbol"]
    
    E --> F{"Image Name\nProvided?"}
    F -->|"Yes"| G["Get Specific Module"]
    F -->|"No"| H["Iterate All Modules"]
    
    G --> I["Map Module File"]
    H --> I
    
    I --> J["elf_ctx_init"]
    J --> K["elf_ctx_iterate_symbol_table"]
    
    K --> L{"Symbol Found?"}
    L -->|"Yes"| M["Calculate Runtime Address"]
    L -->|"No"| N{"More Modules?"}
    
    M --> O["Return Symbol Address"]
    N -->|"Yes"| H
    N -->|"No"| P["Return NULL"]
```

Diagram: ELF Symbol Resolution Process

Key components:
- **dlsym()**: First attempt using standard dynamic linker functions
- **resolve_elf_internal_symbol()**: Internal fallback for symbols not exposed via dlsym
- **elf_ctx_t**: Structure for handling ELF format details
- **elf_ctx_iterate_symbol_table()**: Method for iterating through symbol tables

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:167-213](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:138-147]()

## Symbol Resolution Process in Detail

### Mach-O Symbol Resolution

The Mach-O symbol resolution process supports multiple resolution methods:

1. **Symbol Table Resolution**:
   - Searches in the symbol table (`nlist_t`) of the binary
   - Handles both direct symbol names and names with leading underscores

2. **Exported Symbol Resolution**:
   - Uses the export trie to find exported symbols
   - Handles different types of exports (regular, thread-local, absolute)

```
Symbol Table Resolution Approach:
1. Get symtab and strtab from the Mach-O header
2. Iterate through symbol table entries
3. Match symbol names (with and without leading underscore)
4. Apply slide adjustments for runtime address calculation
```

```
Exported Symbol Resolution Approach:
1. Find export trie information in the Mach-O header
2. Walk the trie structure to locate the symbol
3. Process export flags to determine the actual address
4. Apply adjustments based on symbol type
```

Sources: [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:178-201](), [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:334-383](), [builtin-plugin/SymbolResolver/macho/macho_ctx.cc:384-419]()

### Shared Cache Optimization

On iOS and macOS, many system libraries are stored in a shared cache for optimization. The symbol resolver has special handling for this case:

1. Initialize shared cache context once
2. Check if a module is contained in the shared cache
3. Get the symbol table specific to that module within the shared cache
4. Apply runtime slide adjustment to the resulting address

This optimization significantly improves the speed of symbol resolution for system libraries.

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:51-73]()

### ELF Symbol Resolution Details

ELF symbol resolution follows a tiered approach:

1. Try standard `dlsym()` first for speed and compatibility
2. If that fails, fall back to internal ELF parsing:
   - Map the library file from disk
   - Parse ELF headers and sections
   - Locate symbol and string tables
   - Iterate through symbols to find a match
   - Calculate runtime address based on module load address

The internal resolution is particularly useful for symbols that aren't exported via the standard dynamic linking mechanism.

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:167-213](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:138-147]()

## Data Structures

### Mach-O Context

The `macho_ctx_t` struct is central to Mach-O symbol resolution, containing all the necessary information about a Mach-O binary:

| Field | Purpose |
|-------|---------|
| `header` | Pointer to the Mach-O header |
| `slide` | ASLR slide value for runtime address calculation |
| `linkedit_base` | Base address of the LINKEDIT segment |
| `symtab` | Pointer to the symbol table |
| `strtab` | Pointer to the string table |
| `segments[]` | Array of segment commands |

Sources: [builtin-plugin/SymbolResolver/macho/macho_ctx.h:31-87]()

### ELF Context

The `elf_ctx_t` struct handles ELF format parsing:

| Field | Purpose |
|-------|---------|
| `header` | Pointer to the ELF header |
| `load_bias` | Load bias for address calculation |
| `sym_sh_` | Pointer to the symbol section header |
| `dynsym_sh_` | Pointer to the dynamic symbol section header |
| `symtab_` | Pointer to the symbol table |
| `strtab_` | Pointer to the string table |

Sources: [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:18-43]()

## Integration with Dobby Framework

The Symbol Resolution system integrates with the rest of the Dobby framework primarily through the hooking API. Functions like `DobbyHook` can accept either direct function addresses or can use `DobbySymbolResolver` to find addresses by name.

This allows for more flexible and maintainable code, as users can hook functions by name without needing to know their exact addresses, which can change between different versions of libraries or operating systems.

```
Typical Usage Flow:
1. Resolve symbol address using DobbySymbolResolver
2. Use the address with DobbyHook or DobbyInstrument
3. Hook or instrument the target function
```

Example from test code:
```c
auto sym_addr = DobbySymbolResolver("dyld", "_dlopen");
LOG("dlopen: %p", sym_addr);
install_hook_dlopen(sym_addr);
```

Sources: [tests/test_native.cpp:39-48]()

## Performance Considerations

The Symbol Resolution system is optimized for performance in several ways:

1. **Platform-specific optimizations**:
   - Darwin: Shared cache optimization for system libraries
   - Linux: Using `dlsym()` first before falling back to more expensive methods

2. **Caching mechanisms**:
   - The shared cache context is initialized only once

3. **Early termination**:
   - Returns as soon as a symbol is found rather than checking all possible locations

These optimizations are important because symbol resolution is often a performance-critical operation, especially when hooking multiple functions at startup.

Sources: [builtin-plugin/SymbolResolver/macho/dobby_symbol_resolver.cc:51-73](), [builtin-plugin/SymbolResolver/elf/dobby_symbol_resolver.cc:218-238]()

---


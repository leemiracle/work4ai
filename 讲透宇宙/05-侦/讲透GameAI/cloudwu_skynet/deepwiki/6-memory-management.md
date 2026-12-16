<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwu/skynet · page 6 Memory Management · fetched 2026-11-12 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rd/lua/lapi.c
- 3rd/lua/lfunc.c
- 3rd/lua/lgc.c
- 3rd/lua/lobject.h
- 3rd/lua/lstring.c
- 3rd/lua/lstring.h
- lualib-src/lua-memory.c
- lualib-src/lua-sharetable.c
- lualib/skynet/sharetable.lua
- service/cmemory.lua
- skynet-src/malloc_hook.c
- skynet-src/malloc_hook.h
- skynet-src/skynet.h
- skynet-src/skynet_malloc.h
- test/testsharetable.lua

</details>



Skynet's memory management system provides efficient control over memory allocation, tracking, and optimization. This page describes the core memory management components in Skynet, including the memory allocation hooks, memory tracking facilities, shared table mechanism, and integration with Lua's garbage collector.

For information about specific memory-related services, see [Debug and Development Tools](#7).

## Overview

Skynet's memory management consists of several interrelated components that work together to provide efficient memory usage with detailed tracking capabilities:

```mermaid
graph TD
    subgraph "Memory Management System"
        A["malloc_hook"] --> B["Memory Tracking"]
        A --> C["Memory Allocation"]
        D["sharetable"] --> E["Table Sharing"]
        F["Lua GC Integration"] --> G["Object Lifecycle"]
        
        C --> C1["skynet_malloc"]
        C --> C2["skynet_realloc"]
        C --> C3["skynet_free"]
        
        B --> B1["memory.total()"]
        B --> B2["memory.block()"]
        B --> B3["memory.info()"]
        
        E --> E1["sharetable.query()"]
        E --> E2["sharetable.update()"]
        
        G --> G1["luaC_checkGC()"]
        G --> G2["Garbage Collection"]
    end
```

Sources: [skynet-src/malloc_hook.c](), [lualib/skynet/sharetable.lua](), [3rd/lua/lgc.c](), [lualib-src/lua-memory.c]()

## Memory Allocation System

Skynet implements a custom memory allocation layer on top of jemalloc to provide detailed tracking and management capabilities. The system intercepts all memory allocations, allowing it to track memory usage per service.

```mermaid
sequenceDiagram
    participant App as "Skynet Service"
    participant Hook as "malloc_hook"
    participant JeMalloc as "jemalloc"
    
    App->>Hook: skynet_malloc(size)
    Hook->>JeMalloc: je_malloc(size + PREFIX_SIZE)
    JeMalloc-->>Hook: raw_pointer
    Hook->>Hook: fill_prefix(raw_pointer, size, PREFIX_SIZE)
    Hook-->>App: pointer to usable memory
    
    App->>Hook: skynet_free(pointer)
    Hook->>Hook: clean_prefix(pointer)
    Hook->>JeMalloc: je_free(raw_pointer)
```

The memory allocation hooks add a prefix to each allocated block that contains:
- Size of the allocation
- Handle of the service that allocated the memory
- Validation tags (in debug mode)

Sources: [skynet-src/malloc_hook.c:190-214](), [skynet-src/malloc_hook.h]()

### Core Memory Functions

Skynet provides the following memory management functions:

| Function | Description |
|----------|-------------|
| `skynet_malloc(size)` | Allocates memory of specified size |
| `skynet_realloc(ptr, size)` | Resizes a previously allocated memory block |
| `skynet_free(ptr)` | Frees a previously allocated memory block |
| `skynet_calloc(nmemb, size)` | Allocates and zero-initializes an array |
| `skynet_strdup(str)` | Duplicates a string in memory |
| `skynet_memalign(alignment, size)` | Allocates aligned memory |

Sources: [skynet-src/malloc_hook.c:190-262](), [skynet-src/skynet_malloc.h]()

### Memory Tracking

Skynet tracks memory usage by service handle, providing detailed information about memory allocation:

```mermaid
graph TD
    subgraph "Memory Tracking"
        A["Global Stats"] --> A1["_used_memory"]
        A --> A2["_memory_block"]
        
        B["Per-Service Stats"] --> B1["mem_stats[SLOT_SIZE]"]
        B1 --> B2["handle"]
        B1 --> B3["allocated"]
        
        C["Memory Reporting"] --> C1["malloc_used_memory()"]
        C --> C2["malloc_memory_block()"]
        C --> C3["dump_c_mem()"]
        C --> C4["memory.info()"]
    end
```

Memory tracking information is accessible through the Lua API:

```lua
local memory = require "skynet.memory"
print("Total memory:", memory.total())
print("Total blocks:", memory.block())
local info = memory.info()  -- Returns table of memory usage by service handle
memory.dump()  -- Prints memory usage by service to console
```

Sources: [skynet-src/malloc_hook.c:301-377](), [lualib-src/lua-memory.c]()

## Shared Tables

The sharetable system allows Lua tables to be shared between multiple services, significantly reducing memory usage when many services need access to the same data.

```mermaid
graph TD
    subgraph "Sharetable System"
        A["Service A"] --> B["sharetable service"]
        C["Service B"] --> B
        D["Service C"] --> B
        
        B --> E["matrix"]
        B --> F["files"]
        
        E --> G["Shared Table Data"]
        F --> H["Filename Mapping"]
        
        I["Operations"] --> I1["sharetable.loadtable()"]
        I --> I2["sharetable.query()"]
        I --> I3["sharetable.update()"]
    end
```

When a table is shared:
1. It's loaded into the sharetable service using `sharetable.loadtable()`, `sharetable.loadfile()`, or `sharetable.loadstring()`
2. Other services can access it using `sharetable.query()`
3. When the table is updated, services can call `sharetable.update()` to receive the updates

Tables are marked as shared and cannot be modified directly. When updates occur, references to the shared tables are replaced with references to the updated tables.

Sources: [lualib/skynet/sharetable.lua](), [lualib-src/lua-sharetable.c]()

### Sharing Process

```mermaid
sequenceDiagram
    participant S1 as "Service 1"
    participant ST as "sharetable service"
    participant S2 as "Service 2"
    
    S1->>ST: sharetable.loadtable("config", table)
    ST->>ST: store table in matrix
    
    S2->>ST: sharetable.query("config")
    ST-->>S2: return shared table clone
    
    S1->>ST: sharetable.loadtable("config", new_table)
    S2->>ST: sharetable.update("config")
    ST-->>S2: update references to new version
```

Using shared tables is particularly effective for:
- Configuration data accessed by multiple services
- Static game data (item properties, map data, etc.)
- Any read-only data needed by multiple services

Sources: [lualib/skynet/sharetable.lua:206-249](), [lualib-src/lua-sharetable.c:59-85]()

## Lua Garbage Collection Integration

Skynet integrates with Lua's garbage collector to manage memory for Lua objects. The Skynet framework uses a modified version of Lua that includes:

- String interning through `lstring.c`
- Shared string capabilities (`lua_sharestring`)
- Integration with the Skynet memory allocator through `skynet_lalloc`

```mermaid
graph TD
    subgraph "Lua GC Integration"
        A["Lua State"] --> B["Lua Objects"]
        B --> B1["Tables"]
        B --> B2["Strings"]
        B --> B3["Functions"]
        B --> B4["Userdata"]
        
        C["GC Operations"] --> C1["luaC_checkGC()"]
        C --> C2["luaC_fullgc()"]
        C --> C3["lua_gc()"]
        
        D["Memory Allocation"] --> D1["skynet_lalloc()"]
        D1 --> D2["raw_realloc/raw_free"]
    end
```

Lua garbage collection works automatically, but you can control it using `collectgarbage()` from Lua:
- `collectgarbage("collect")` - Force a complete garbage collection
- `collectgarbage("count")` - Return memory used by Lua in Kbytes
- `collectgarbage("step", size)` - Perform an incremental collection step

Sources: [3rd/lua/lgc.c](), [skynet-src/malloc_hook.c:334-342]()

### String Management

Lua strings in Skynet are managed to reduce memory usage through interning and sharing. There are two types of strings:

1. Short strings - Interned for deduplication
2. Long strings - Managed separately for efficiency

```mermaid
graph TD
    subgraph "String Management"
        A["String Creation"] --> A1["luaS_new()"]
        A --> A2["luaS_newlstr()"]
        
        B["String Table"] --> B1["stringtable strt"]
        B1 --> B2["hash array"]
        B1 --> B3["size"]
        B1 --> B4["nuse"]
        
        C["String Sharing"] --> C1["luaS_share()"]
        C --> C2["isshared()"]
    end
```

String sharing is particularly important in Skynet to reduce memory duplication across services. When a string is shared using `luaS_share()`, it's marked as shared and given a unique ID.

Sources: [3rd/lua/lstring.c](), [3rd/lua/lstring.h]()

## Memory Management Best Practices

To use Skynet's memory management system effectively:

1. **Use sharetable for shared data**
   - Load common data once and share it across services
   - Use `sharetable.update()` when data changes

2. **Monitor memory usage**
   - Use `memory.info()` to identify services using excessive memory
   - Check for memory leaks using `memory.dump()` before/after operations

3. **Control garbage collection**
   - Don't micromanage GC unless you have specific performance needs
   - For latency-sensitive services, consider scheduling GC during idle periods

4. **Use appropriate data structures**
   - Lua tables with sequential integer keys are more memory efficient
   - Avoid excessive table nesting which increases GC overhead

5. **Be aware of closure creation**
   - Creating many closures increases both memory usage and GC pressure
   - Consider using upvalues over creating new closures when appropriate

Sources: [skynet-src/malloc_hook.c](), [lualib/skynet/sharetable.lua](), [3rd/lua/lgc.c]()

## Memory Management API

### C API

| Function | Description |
|----------|-------------|
| `malloc_used_memory()` | Returns total memory used |
| `malloc_memory_block()` | Returns number of memory blocks allocated |
| `dump_c_mem()` | Dumps memory usage by service to console |
| `memory_info_dump()` | Dumps jemalloc information |
| `malloc_current_memory()` | Returns memory used by current service |

### Lua API

| Function | Description |
|----------|-------------|
| `memory.total()` | Returns total memory used |
| `memory.block()` | Returns number of memory blocks allocated |
| `memory.info()` | Returns table of memory usage by service handle |
| `memory.dump()` | Dumps memory usage by service to console |
| `memory.dumpinfo([options])` | Dumps jemalloc information |
| `memory.current()` | Returns memory used by current service |
| `sharetable.loadtable(name, table)` | Shares a table with specified name |
| `sharetable.query(name)` | Retrieves a shared table by name |
| `sharetable.update(name)` | Updates references to a shared table |

Sources: [skynet-src/malloc_hook.h](), [lualib-src/lua-memory.c](), [lualib/skynet/sharetable.lua]()

## Implementation Details

### Memory Tracking Implementation

Memory tracking is implemented by storing a prefix with each allocation that includes the service handle and allocation size. When allocating/freeing memory, these metrics are updated in a global tracking array:

```c
// Memory tracking structure
struct mem_cookie {
	size_t size;
	uint32_t handle;
	uint32_t cookie_size;
}

// Update tracking metrics on allocation
static void update_xmalloc_stat_alloc(uint32_t handle, size_t size) {
	ATOM_FADD(&_used_memory, size);  // Add to total memory count
	ATOM_FINC(&_memory_block);  // Increment block count
	ATOM_SIZET * allocated = get_allocated_field(handle);
	if(allocated) {
		ATOM_FADD(allocated, size);  // Add to service's allocation total
	}
}
```

Sources: [skynet-src/malloc_hook.c:18-33](), [skynet-src/malloc_hook.c:70-88]()

### Sharetable Implementation

The sharetable system uses a separate service to manage shared tables. When a table is shared, it's marked as shared and all its sub-tables are recursively marked as well. The core of the implementation includes:

1. A dedicated service for managing shared tables (`sharetable_service`)
2. Matrix storage for shared tables
3. Reference counting to track usage
4. Service for table cloning and updating

Sources: [lualib/skynet/sharetable.lua:7-183](), [lualib-src/lua-sharetable.c:11-57]()

## Conclusion

Skynet's memory management system provides comprehensive tools for efficient memory usage and tracking. By leveraging the sharetable system for shared data, monitoring memory usage through the memory API, and understanding how Lua's garbage collection integrates with Skynet, developers can create efficient and scalable Skynet applications.

The combination of custom memory allocation, detailed tracking, and optimized sharing mechanisms makes Skynet particularly well-suited for large-scale applications with many services that need to share data efficiently.

---


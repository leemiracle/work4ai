<!-- source: DeepWiki mcp.deepwiki.com · repo redis/redis · page 5 Scripting and Extensions · fetched 2026-11-19 -->

# Scripting and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/aof.c](src/aof.c)
- [src/db.c](src/db.c)
- [src/debug.c](src/debug.c)
- [src/eval.c](src/eval.c)
- [src/function_lua.c](src/function_lua.c)
- [src/functions.c](src/functions.c)
- [src/functions.h](src/functions.h)
- [src/module.c](src/module.c)
- [src/networking.c](src/networking.c)
- [src/object.c](src/object.c)
- [src/rdb.c](src/rdb.c)
- [src/redismodule.h](src/redismodule.h)
- [src/replication.c](src/replication.c)
- [src/script.c](src/script.c)
- [src/script.h](src/script.h)
- [src/script_lua.c](src/script_lua.c)
- [src/script_lua.h](src/script_lua.h)
- [src/server.c](src/server.c)
- [src/server.h](src/server.h)
- [tests/unit/functions.tcl](tests/unit/functions.tcl)
- [tests/unit/scripting.tcl](tests/unit/scripting.tcl)

</details>



## Purpose and Scope

This document provides an overview of Redis's extensibility mechanisms, which allow custom logic execution within the server. Redis provides three primary extension systems:

1.  **Lua Scripting and Redis Functions** — High-level scripting using the Lua engine for atomic operations and persistent server-side logic. For details, see [Lua Scripting and Redis Functions](#5.1).
2.  **Redis Module API** — A low-level C API for extending Redis with new commands, data types, and core capabilities. For details, see [Redis Module API](#5.2).
3.  **Bundled Modules** — Standard extensions included with Redis 8.x for specialized workloads like search, JSON, and time-series. For details, see [Bundled Modules](#5.3).

For details on how these systems integrate with the general command flow, see [Command Processing Pipeline](#2.5).

---

## Architecture Overview

Redis's scripting and extension systems provide multiple entry points into the core execution engine. The following diagram bridges the "Natural Language Space" of client requests to the "Code Entity Space" of internal execution structures.

### Execution Engine Dispatch
```mermaid
graph TB
    subgraph "Client Request Space"
        CLIENT["Client Command"]
    end
    
    subgraph "Code Entity Space: Dispatch"
        LOOKUP["lookupCommand [src/server.c]"]
        CALL["call [src/server.c]"]
    end
    
    subgraph "Code Entity Space: Engines"
        EVAL["evalGenericCommand [src/eval.c]"]
        FCALL["fcallCommand [src/functions.c]"]
        MODULE_EXEC["RedisModuleCommandProc [src/module.c]"]
    end
    
    subgraph "Internal State Space"
        SCRIPT_CTX["scriptRunCtx [src/script.h]"]
        LUA_STATE["lua_State [src/script_lua.h]"]
        MOD_CTX["RedisModuleCtx [src/redismodule.h]"]
    end
    
    CLIENT --> LOOKUP
    LOOKUP --> CALL
    
    CALL -->|EVAL/EVALSHA| EVAL
    CALL -->|FCALL| FCALL
    CALL -->|Custom Module Command| MODULE_EXEC
    
    EVAL --> SCRIPT_CTX
    FCALL --> SCRIPT_CTX
    SCRIPT_CTX --> LUA_STATE
    
    MODULE_EXEC --> MOD_CTX
```
Sources: [src/script.h:32-32](), [src/script_lua.h:15-15](), [src/redismodule.h:1952]()

---

## Lua Scripting and Redis Functions

Redis supports Lua 5.1 scripting to provide atomicity and performance by running logic close to the data. This is implemented via two primary interfaces:

*   **EVAL/EVALSHA**: Used for ephemeral scripts. Scripts are typically cached by their SHA1 hash to avoid re-parsing overhead [src/eval.c:47-56]().
*   **Redis Functions (Functions API)**: Provides a managed approach to scripting where functions are grouped into libraries. These are persistent, surviving server restarts and replication [src/functions.c:37-41]().

### Scripting Engine Architecture
The scripting engine uses a "fake client" to execute Redis commands from within Lua, bypassing networking overhead while maintaining ACL and command consistency [src/eval.c:60-65]().

| Component | Entity Name | Description |
|:---|:---|:---|
| **Interpreter** | `lua_State` | The global Lua VM instance [src/eval.c:60-60](). |
| **Execution Context** | `scriptRunCtx` | Tracks timeout, flags, and the calling client [src/script.h:32-32](). |
| **Internal Client** | `lctx.lua_client` | The "fake client" used by Lua scripts to call Redis commands [src/eval.c:61-61](). |

For details on EVAL, script caching, and the Function API, see [Lua Scripting and Redis Functions](#5.1).

Sources: [src/eval.c:47-56](), [src/eval.c:60-65](), [src/functions.c:37-41](), [src/script.h:32-32]()

---

## Redis Module API

The Redis Module system allows developers to extend Redis using C or other low-level languages. Modules are loaded as shared libraries (`.so` files) via the `loadmodule` directive in `redis.conf` [src/redismodule.h:1-1]().

### Module System Integration
```mermaid
graph TB
    subgraph "Module Lifecycle Space"
        LOAD["MODULE LOAD"]
        INIT["RedisModule_OnLoad"]
    end
    
    subgraph "Code Entity Space: API"
        RM_INIT["RedisModule_Init [src/redismodule.h]"]
        RM_CREATE_CMD["RedisModule_CreateCommand [src/redismodule.h]"]
        RM_OPEN_KEY["RedisModule_OpenKey [src/redismodule.h]"]
    end
    
    subgraph "Code Entity Space: Types"
        MOD_STR["RedisModuleString [src/redismodule.h]"]
        MOD_KEY["RedisModuleKey [src/redismodule.h]"]
        MOD_ID["RedisModuleStreamID [src/redismodule.h]"]
    end
    
    LOAD --> INIT
    INIT --> RM_INIT
    INIT --> RM_CREATE_CMD
    RM_OPEN_KEY --> MOD_KEY
    RM_CREATE_CMD --> MOD_STR
```
Sources: [src/redismodule.h:1-1](), [src/redismodule.h:12-12]()

Modules can register:
*   **Custom Commands**: Native C functions that appear as standard Redis commands [src/redismodule.h:1952]().
*   **Custom Data Types**: New structures with specialized RDB/AOF serialization logic [src/redismodule.h:84-92]().
*   **Key Metadata**: Modules can associate metadata with keys [src/redismodule.h:12-12]().
*   **Module Configurations**: Modules can register their own configuration parameters [src/redismodule.h:135-145]().
*   **ACL Categories**: Modules can add new ACL categories [src/acl.c:96-102]().

For details on the Module API and custom data types, see [Redis Module API](#5.2).

Sources: [src/redismodule.h:12-12](), [src/redismodule.h:84-92](), [src/redismodule.h:135-145](), [src/redismodule.h:1952](), [src/acl.c:96-102]()

---

## Bundled Modules

Redis 8.x includes a set of high-performance modules bundled with the source code for specialized data models.

### Bundled Extensions Overview

| Module | Purpose |
|:---|:---|
| **RediSearch** | Full-text search, secondary indexing, and vector similarity search. |
| **RedisJSON** | Native JSON data type support with JSONPath. |
| **RedisTimeSeries** | High-volume time-series data management. |
| **RedisBloom** | Probabilistic structures (Bloom, Cuckoo, Count-Min Sketch, Top-K). |

The build system for these modules is managed via a dedicated `tests/modules/Makefile` and a `modules.yaml` manifest. The workflow includes `make modules-update` and `make modules-build` to handle external dependencies and compilation.

For details on bundled modules and the build system, see [Bundled Modules](#5.3).

Sources: [tests/modules/Makefile:44-92]()

---

## Shared Infrastructure

Both Scripting and Modules rely on a shared set of internal utilities to ensure safety and performance:

*   **Access Control**: Both Lua scripts and Module commands are subject to the Redis ACL system [src/acl.c:1-1]().
*   **Shared Objects**: Both systems utilize the `shared` object structure for common replies (like `shared.ok`, `shared.err`).
*   **Persistence Integration**: Extensions integrate with RDB and AOF persistence. For instance, modules define callbacks for RDB saving [src/redismodule.h:1952](), and AOF loading uses a specific context.
*   **Client Abstraction**: Scripts and modules often use a `client` structure to interact with the core, allowing them to reuse the standard command processing pipeline [src/script.c:128-131]().

Sources: [src/acl.c:1-1](), [src/redismodule.h:1952](), [src/script.c:128-131]()

---


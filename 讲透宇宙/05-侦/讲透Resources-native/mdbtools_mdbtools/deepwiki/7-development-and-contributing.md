<!-- source: DeepWiki mcp.deepwiki.com · repo mdbtools/mdbtools · page 7 Development and Contributing · fetched 2026-11-16 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HACKING](HACKING)
- [include/mdbfakeglib.h](include/mdbfakeglib.h)
- [include/mdbprivate.h](include/mdbprivate.h)
- [src/libmdb/fakeglib.c](src/libmdb/fakeglib.c)
- [src/libmdb/rc4.c](src/libmdb/rc4.c)

</details>



This document provides an overview of MdbTools' internal architecture and development practices for developers who want to contribute to or extend the project. It covers the key internal systems, codebase organization, and architectural decisions that shape how MdbTools is structured.

For detailed development environment setup and coding standards, see [Development Environment Setup](#7.1). For deep dives into specific internal APIs and implementation details, see [Internal APIs and Implementation Details](#7.2).

## Development Architecture Overview

MdbTools is designed with a layered architecture that separates public APIs from internal implementation details. The system includes several key internal components that handle cross-platform compatibility, memory management, and low-level database operations.

### Internal Component Architecture

```mermaid
graph TD
    subgraph "Public APIs"
        LIBMDB_API["libmdb Public API<br/>mdbtools.h"]
        LIBMDBSQL_API["libmdbsql Public API<br/>mdbsqltools.h"]
        ODBC_API["ODBC Standard API<br/>SQL_* functions"]
    end
    
    subgraph "Internal Infrastructure"
        MDBPRIVATE["mdbprivate.h<br/>Internal APIs<br/>• mdbi_rc4()<br/>• mdbi_register_backend2()"]
        FAKEGLIB["mdbfakeglib<br/>GLib Compatibility<br/>• GString, GHashTable<br/>• GPtrArray, GList<br/>• GOption parsing"]
        BACKENDS["Backend System<br/>Database abstraction<br/>• Oracle, PostgreSQL<br/>• MySQL, SQLite"]
    end
    
    subgraph "Core Implementation"
        FILE_IO["File I/O Layer<br/>• Page reading/writing<br/>• Format detection<br/>• Encryption handling"]
        SCHEMA_MGT["Schema Management<br/>• Catalog parsing<br/>• Column definitions<br/>• Index structures"]
        DATA_ACCESS["Data Access<br/>• Row reading/writing<br/>• Type conversion<br/>• Search operations"]
    end
    
    subgraph "Platform Adaptation"
        ICONV_COMPAT["Character Encoding<br/>iconv integration<br/>• wcstombs_l fallback<br/>• UTF-8 conversion"]
        LOCALE_SUPPORT["Locale Support<br/>• Character sets<br/>• Code page mapping<br/>• Regional formats"]
    end
    
    %% API Dependencies
    LIBMDB_API --> MDBPRIVATE
    LIBMDBSQL_API --> LIBMDB_API
    ODBC_API --> LIBMDBSQL_API
    
    %% Internal Dependencies
    MDBPRIVATE --> FAKEGLIB
    FAKEGLIB --> ICONV_COMPAT
    FAKEGLIB --> LOCALE_SUPPORT
    
    %% Core Dependencies
    FILE_IO --> MDBPRIVATE
    SCHEMA_MGT --> FILE_IO
    DATA_ACCESS --> SCHEMA_MGT
    BACKENDS --> DATA_ACCESS
```

Sources: [include/mdbprivate.h:1-52](), [src/libmdb/fakeglib.c:1-617](), [include/mdbfakeglib.h:1-194]()

## Key Internal Systems

### GLib Compatibility Layer

MdbTools includes a comprehensive GLib compatibility layer implemented in `mdbfakeglib` that provides essential data structures and utilities when GLib is not available on the target system.

```mermaid
graph TB
    subgraph "GLib Compatibility Components"
        GSTRING["GString<br/>String manipulation<br/>• g_string_new()<br/>• g_string_append()<br/>• g_string_free()"]
        
        GHASH["GHashTable<br/>Key-value storage<br/>• g_hash_table_new()<br/>• g_hash_table_lookup()<br/>• g_hash_table_insert()"]
        
        GPTR["GPtrArray<br/>Dynamic arrays<br/>• g_ptr_array_new()<br/>• g_ptr_array_add()<br/>• g_ptr_array_sort()"]
        
        GLIST["GList<br/>Linked lists<br/>• g_list_append()<br/>• g_list_remove()<br/>• g_list_free()"]
        
        GOPTION["GOption<br/>Command-line parsing<br/>• g_option_context_new()<br/>• g_option_context_parse()"]
        
        GCONV["Character Conversion<br/>• g_locale_to_utf8()<br/>• g_utf8_strdown()<br/>• g_unichar_to_utf8()"]
    end
    
    subgraph "Implementation Strategy"
        SIMPLE_IMPL["Simple Implementations<br/>Linear search in arrays<br/>Standard library usage"]
        FALLBACK_CONV["Conversion Fallbacks<br/>wcstombs_l for locale<br/>Manual UTF-8 encoding"]
    end
    
    GHASH --> SIMPLE_IMPL
    GPTR --> SIMPLE_IMPL
    GCONV --> FALLBACK_CONV
```

The fake GLib implementation provides simplified versions of essential GLib data structures using standard C library functions. Hash tables are implemented as linear arrays, and character conversion uses either `iconv` when available or manual `wcstombs_l` fallbacks.

Sources: [src/libmdb/fakeglib.c:296-374](), [src/libmdb/fakeglib.c:376-420](), [src/libmdb/fakeglib.c:225-294]()

### Internal vs Public APIs

MdbTools maintains a clear separation between public APIs exposed to applications and internal APIs used within the library itself.

| API Level | Header File | Purpose | Example Functions |
|-----------|-------------|---------|-------------------|
| Public | `mdbtools.h` | Application interface | `mdb_open()`, `mdb_read_table()`, `mdb_fetch_row()` |
| Internal | `mdbprivate.h` | Library internals | `mdbi_rc4()`, `mdbi_register_backend2()` |
| GLib Compat | `mdbfakeglib.h` | Cross-platform utilities | `g_string_new()`, `g_hash_table_lookup()` |

Internal functions use the `mdbi_` prefix to distinguish them from public `mdb_` functions. This convention prevents namespace pollution and makes it clear which functions are part of the stable public API.

Sources: [include/mdbprivate.h:24-46](), [include/mdbfakeglib.h:109-193]()

### Encryption and Security

MdbTools includes RC4 encryption support for reading password-protected Access databases. The encryption functionality is encapsulated in internal APIs to avoid exposing cryptographic details to application developers.

```mermaid
graph LR
    ENCRYPTED_DATA["Encrypted MDB Data"] --> RC4_DECRYPT["mdbi_rc4()<br/>RC4 decryption<br/>• Key setup<br/>• Stream cipher<br/>• In-place operation"]
    RC4_DECRYPT --> PLAINTEXT_DATA["Decrypted Pages"]
    
    subgraph "RC4 Implementation"
        RC4_KEY["RC4_KEY structure<br/>• state[256]<br/>• x, y counters"]
        RC4_SET_KEY["RC4_set_key()<br/>Key scheduling"]
        RC4_CRYPT["RC4()<br/>Encryption/Decryption"]
    end
    
    RC4_DECRYPT --> RC4_KEY
    RC4_KEY --> RC4_SET_KEY
    RC4_SET_KEY --> RC4_CRYPT
```

The RC4 implementation uses a standard key scheduling algorithm and stream cipher approach. The `mdbi_rc4()` function provides a simple interface that handles both encryption and decryption using the same algorithm.

Sources: [src/libmdb/rc4.c:21-85](), [include/mdbprivate.h:33]()

## Codebase Organization

The MdbTools source code is organized into distinct directories based on functionality and target audience.

### Source Tree Structure

```mermaid
graph TD
    ROOT["mdbtools/"] --> SRC["src/"]
    ROOT --> INCLUDE["include/"]
    ROOT --> TESTS["tests/"]
    ROOT --> DOCS["doc/"]
    
    SRC --> LIBMDB["libmdb/<br/>Core MDB access<br/>• File I/O<br/>• Schema parsing<br/>• Data operations"]
    
    SRC --> LIBMDBSQL["libmdbsql/<br/>SQL engine<br/>• Parser (lex/yacc)<br/>• Query execution<br/>• Search arguments"]
    
    SRC --> ODBC["odbc/<br/>ODBC driver<br/>• SQL_* functions<br/>• Handle management<br/>• Unicode support"]
    
    SRC --> UTIL["util/<br/>Command-line tools<br/>• mdb-export<br/>• mdb-schema<br/>• mdb-tables"]
    
    INCLUDE --> PUBLIC_H["Public headers<br/>• mdbtools.h<br/>• mdbsqltools.h"]
    INCLUDE --> PRIVATE_H["Internal headers<br/>• mdbprivate.h<br/>• mdbfakeglib.h"]
    
    LIBMDB --> FAKEGLIB_C["fakeglib.c<br/>GLib compatibility"]
    LIBMDB --> RC4_C["rc4.c<br/>Encryption support"]
    LIBMDB --> CORE_FILES["Core implementation<br/>• catalog.c<br/>• data.c<br/>• file.c"]
```

Each directory serves a specific role in the overall architecture:

- `src/libmdb/`: Core database access functionality, including the GLib compatibility layer
- `src/libmdbsql/`: SQL parsing and query execution engine
- `src/odbc/`: ODBC driver implementation
- `src/util/`: Command-line utilities built on top of the libraries
- `include/`: Public and private header files defining APIs

Sources: [src/libmdb/fakeglib.c:1](), [src/libmdb/rc4.c:1](), [include/mdbprivate.h:1]()

## Development Workflow Overview

Contributing to MdbTools involves understanding both the public API design principles and the internal implementation patterns. The project follows these key architectural principles:

1. **Layered Architecture**: Public APIs provide stable interfaces while internal APIs can evolve
2. **Cross-Platform Compatibility**: The GLib compatibility layer ensures portability
3. **Minimal Dependencies**: Core functionality works with just standard C libraries
4. **Modular Design**: Libraries can be used independently based on application needs

The build system automatically detects available dependencies and configures the appropriate compatibility layers. When GLib is unavailable, the fake GLib implementation provides equivalent functionality using standard C library functions.

For detailed information about setting up a development environment and following coding standards, see [Development Environment Setup](#7.1). For specific implementation details and internal API documentation, see [Internal APIs and Implementation Details](#7.2).

Sources: [src/libmdb/fakeglib.c:21-44](), [include/mdbprivate.h:24-28](), [HACKING:1-6]()

---


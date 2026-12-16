<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/zvec · page 9 C API · fetched 2026-11-19 -->

# C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/binding/c/c_api.cc](src/binding/c/c_api.cc)
- [src/include/zvec/c_api.h](src/include/zvec/c_api.h)
- [tests/c/c_api_test.c](tests/c/c_api_test.c)
- [tests/db/iterator_test.cc](tests/db/iterator_test.cc)

</details>



The **C API** provides a C-compatible Foreign Function Interface (FFI) layer for the `zvec` engine [src/include/zvec/c_api.h:15-47](). It is designed to enable integration with various programming languages (such as Rust, Go, or Java) and to provide a stable binary interface (ABI) for applications that cannot link directly against the C++ codebase.

The C API follows the **Opaque Pointer Pattern**, where internal C++ objects like `Collection`, `Doc`, and `Schema` are exposed as pointers to incomplete struct types (e.g., `zvec_collection_t`) [src/include/zvec/c_api.h:388-388](). This ensures that the internal memory layout of C++ classes remains hidden from the caller, maintaining binary compatibility across versions.

Sources: [src/include/zvec/c_api.h:15-47](), [src/include/zvec/c_api.h:388-388]()

### System Architecture: C FFI Bridge

The following diagram illustrates how the C API acts as a thin wrapper over the core C++ subsystems, translating C-style calls and data structures into their C++ equivalents.

**Diagram: "C API Entity Mapping"**
```mermaid
graph TD
    subgraph "C_API_Layer [src/include/zvec/c_api.h]"
        zvec_collection_t["zvec_collection_t"]
        zvec_doc_t["zvec_doc_t"]
        zvec_collection_schema_t["zvec_collection_schema_t"]
        zvec_vector_query_t["zvec_vector_query_t"]
        zvec_index_params_t["zvec_index_params_t"]
        zvec_field_schema_t["zvec_field_schema_t"]
        zvec_log_config_t["zvec_log_config_t"]
        zvec_doc_iterator_t["zvec_doc_iterator_t"]
    end

    subgraph "CPP_Core_Layer [src/binding/c/c_api.cc]"
        Collection["zvec::Collection"]
        Doc["zvec::Doc"]
        CollectionSchema["zvec::CollectionSchema"]
        SearchQuery["zvec::SearchQuery"]
        IndexParams["zvec::IndexParams"]
        FieldSchema["zvec::FieldSchema"]
        LogConfig["zvec::LogConfig"]
        DocIterator["zvec::DocIterator"]
    end

    zvec_collection_t -->|wraps| Collection
    zvec_doc_t -->|wraps| Doc
    zvec_collection_schema_t -->|wraps| CollectionSchema
    zvec_vector_query_t -->|wraps| SearchQuery
    zvec_index_params_t -->|wraps| IndexParams
    zvec_field_schema_t -->|wraps| FieldSchema
    zvec_log_config_t -->|wraps| LogConfig
    zvec_doc_iterator_t -->|wraps| DocIterator
```
Sources: [src/include/zvec/c_api.h:388-388](), [src/include/zvec/c_api.h:601-601](), [src/binding/c/c_api.cc:34-40]()

### Key Components and Lifecycle

The C API manages the global lifecycle of the library and individual database objects through a set of initialization and destruction functions.

*   **Global Lifecycle**: The library requires explicit initialization via `zvec_initialize` and shutdown via `zvec_shutdown` to manage global resources like thread pools and logging [src/binding/c/c_api.cc:145-146]().
*   **Opaque Handles**: Most API functions operate on handles. For example, `zvec_collection_t` represents an open collection [src/include/zvec/c_api.h:388-388](), and `zvec_doc_t` represents a single document unit [src/include/zvec/c_api.h:601-601]().
*   **Error Handling**: Errors are managed via thread-local storage using `last_error_message` and `last_error_details` [src/binding/c/c_api.cc:149-151](). Users can retrieve detailed error messages using `zvec_get_last_error` [src/include/zvec/c_api.h:147-147]() or `zvec_get_last_error_details` [src/include/zvec/c_api.h:138-139](). The C API also provides macros like `ZVEC_CHECK_NOTNULL` and `ZVEC_TRY_RETURN_NULL` to simplify error propagation and exception handling from the underlying C++ layer [src/binding/c/c_api.cc:46-143]().
*   **Memory Management**: Every `create` function has a corresponding `destroy` or `free` function (e.g., `zvec_doc_create` and `zvec_doc_destroy`). The library provides `zvec_free` for memory allocated by the API that must be returned to the caller [src/include/zvec/c_api.h:258-258]().
*   **Iteration**: The API supports document iteration through `zvec_doc_iterator_t`, which wraps the C++ `DocIterator` to provide snapshot-isolated traversal of collection segments [tests/db/iterator_test.cc:75-75]().

**Diagram: "Document Ingestion Workflow"**
```mermaid
sequenceDiagram
    participant App as "C Application [tests/c/c_api_test.c]"
    participant C_API as "zvec_c_api [src/binding/c/c_api.cc]"
    participant CPP as "zvec::Collection [src/db/collection.h]"

    App->>C_API: "zvec_doc_create()"
    C_API->>CPP: "new zvec::Doc()"
    App->>C_API: "zvec_doc_add_field_by_value()"
    App->>C_API: "zvec_collection_insert()"
    C_API->>CPP: "Collection::insert()"
    CPP-->>C_API: "WriteResults"
    C_API-->>App: "ZVEC_OK"
```
Sources: [src/binding/c/c_api.cc:145-151](), [src/include/zvec/c_api.h:138-147](), [src/include/zvec/c_api.h:258-258](), [tests/db/iterator_test.cc:75-75]()

### Library Distribution

The C API is typically built as a **FAT shared library** (`libzvec_c_api.so` or `zvec_c_api.dll`). The build system uses visibility controls and linker scripts to ensure only designated C symbols are exposed.

| Feature | Description |
| :--- | :--- |
| **Visibility** | Symbols are controlled via `ZVEC_EXPORT` and `ZVEC_CALL` macros, ensuring correct visibility on Linux (GCC/Clang) and Windows (MSVC) [src/include/zvec/c_api.h:27-43](). |
| **Linkage** | Supports both static and dynamic linking via `ZVEC_BUILD_SHARED` and `ZVEC_USE_SHARED` macros [src/include/zvec/c_api.h:28-34](). |
| **Export Map** | Linker scripts define the exact global symbol list for the shared library. |
| **Platform** | Compatible with Linux, macOS, and Windows [src/include/zvec/c_api.h:27-43](). |
| **Version Info** | Provides semantic versioning (Major, Minor, Patch) and compatibility checks [src/include/zvec/c_api.h:54-98](). |
| **Testing** | Verified via comprehensive C test suites in `tests/c/c_api_test.c` covering versioning, error handling, and configuration [tests/c/c_api_test.c:92-153](). |

Sources: [src/include/zvec/c_api.h:27-43](), [tests/c/c_api_test.c:92-153]()

---

### Child Pages

- **[C API Reference](#9.1)**
  Detailed reference for all functions including global lifecycle (`zvec_initialize`), collection DDL/DML/DQL, document field manipulation (`zvec_doc_add_field_by_value`), and the error handling system. For details, see [C API Reference](#9.1).
- **[C API Examples and Integration](#9.2)**
  Practical guides on building the library and walking through example programs like `basic_example.c` and `index_example.c` for schema definition, HNSW/IVF index configuration, and batch document insertion. For details, see [C API Examples and Integration](#9.2).

---


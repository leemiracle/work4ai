<!-- source: DeepWiki mcp.deepwiki.com · repo duckdb/duckdb · page 4 Extension System · fetched 2026-11-19 -->

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/config/bundled_extensions.cmake](.github/config/bundled_extensions.cmake)
- [.github/config/extensions/avro.cmake](.github/config/extensions/avro.cmake)
- [.github/config/extensions/aws.cmake](.github/config/extensions/aws.cmake)
- [.github/config/extensions/azure.cmake](.github/config/extensions/azure.cmake)
- [.github/config/extensions/delta.cmake](.github/config/extensions/delta.cmake)
- [.github/config/extensions/ducklake.cmake](.github/config/extensions/ducklake.cmake)
- [.github/config/extensions/encodings.cmake](.github/config/extensions/encodings.cmake)
- [.github/config/extensions/excel.cmake](.github/config/extensions/excel.cmake)
- [.github/config/extensions/fts.cmake](.github/config/extensions/fts.cmake)
- [.github/config/extensions/httpfs.cmake](.github/config/extensions/httpfs.cmake)
- [.github/config/extensions/iceberg.cmake](.github/config/extensions/iceberg.cmake)
- [.github/config/extensions/mysql_scanner.cmake](.github/config/extensions/mysql_scanner.cmake)
- [.github/config/extensions/odbc_scanner.cmake](.github/config/extensions/odbc_scanner.cmake)
- [.github/config/extensions/postgres_scanner.cmake](.github/config/extensions/postgres_scanner.cmake)
- [.github/config/extensions/spatial.cmake](.github/config/extensions/spatial.cmake)
- [.github/config/extensions/sqlite_scanner.cmake](.github/config/extensions/sqlite_scanner.cmake)
- [.github/config/extensions/sqlsmith.cmake](.github/config/extensions/sqlsmith.cmake)
- [.github/config/extensions/unity_catalog.cmake](.github/config/extensions/unity_catalog.cmake)
- [.github/config/extensions/vss.cmake](.github/config/extensions/vss.cmake)
- [.github/config/in_tree_extensions.cmake](.github/config/in_tree_extensions.cmake)
- [.github/config/out_of_tree_extensions.cmake](.github/config/out_of_tree_extensions.cmake)
- [.github/patches/extensions/avro/0001-avro-c-skip-tp-for-clang-cl.patch](.github/patches/extensions/avro/0001-avro-c-skip-tp-for-clang-cl.patch)
- [.github/patches/extensions/aws/0004-environment-through-os-util.patch](.github/patches/extensions/aws/0004-environment-through-os-util.patch)
- [.github/patches/extensions/aws/0006-link-vcpkg-target-triplet-libs.patch](.github/patches/extensions/aws/0006-link-vcpkg-target-triplet-libs.patch)
- [extension/extension_config.cmake](extension/extension_config.cmake)
- [scripts/generate_extensions_function.py](scripts/generate_extensions_function.py)
- [src/function/built_in_functions.cpp](src/function/built_in_functions.cpp)
- [src/include/duckdb/function/function_set.hpp](src/include/duckdb/function/function_set.hpp)
- [src/include/duckdb/main/extension_entries.hpp](src/include/duckdb/main/extension_entries.hpp)
- [src/include/duckdb/main/os_util.hpp](src/include/duckdb/main/os_util.hpp)
- [src/main/os_util.cpp](src/main/os_util.cpp)
- [test/api/test_os_util.cpp](test/api/test_os_util.cpp)

</details>



## Purpose and Scope

DuckDB’s extension system provides a way to organize additional functionality as extensions. This page outlines how extension configuration and the generated function registry fit together; the child pages cover extension architecture, building, loading, function autoloading, and built-in extensions in detail. The repository includes configuration for out-of-tree extensions and a generated registry that maps functions to extension names. [.github/config/out_of_tree_extensions.cmake:1-23](), [src/include/duckdb/main/extension_entries.hpp:14-42]()

For details, see:
- [Extension Architecture](#4.1) — Extension types, ABI compatibility, lifecycle, and extension entrypoints.
- [Building and Statically Linking Extensions](#4.2) — Build configuration and static linking.
- [Extension Loading and Installation](#4.3) — Installation, loading, verification, and updates.
- [Function Registry and Autoloading](#4.4) — The generated function registry and autoloading.
- [Built-in Extensions](#4.5) — In-tree extensions and their registered functions.

Sources: [.github/config/out_of_tree_extensions.cmake:1-23](), [src/include/duckdb/main/extension_entries.hpp:14-42]()

---

## Extension Architecture Overview

The extension configuration and function registry provide two complementary views of the system: configuration identifies extensions included in a build, while the generated `extension_entries.hpp` associates registered function names with extension names and catalog types. For details on extension kinds and lifecycle, see [Extension Architecture](#4.1); for the registry and function resolution, see [Function Registry and Autoloading](#4.4). [.github/config/out_of_tree_extensions.cmake:18-22](), [src/include/duckdb/main/extension_entries.hpp:24-42]()

**Extension Configuration and Registry Entities**
```mermaid
graph TD
    Config["out_of_tree_extensions.cmake"] --> CoreConfig["core.cmake"]
    Config --> CloudConfig["cloud.cmake"]
    Config --> SearchConfig["search.cmake"]
    Config --> ScannerConfig["scanner.cmake"]
    Generator["generate_extensions_function.py"] --> Registry["extension_entries.hpp"]
    Registry --> FunctionEntry["ExtensionFunctionEntry"]
    FunctionEntry --> CatalogType["CatalogType"]
    FunctionEntry --> ExtensionName["extension"]
```
Sources: [.github/config/out_of_tree_extensions.cmake:18-22](), [scripts/generate_extensions_function.py:17-47](), [src/include/duckdb/main/extension_entries.hpp:24-42]()

### Core Management Components

The generated registry declares `ExtensionEntry`, `ExtensionFunctionEntry`, and `ExtensionFunctionOverloadEntry`. Function entries carry a name, an extension name, and a `CatalogType`; overload entries additionally carry a signature. The generator script identifies `extension_entries.hpp` as its output header and supports generating or validating the registry. For the roles of these structures in extension management and loading, see [Extension Architecture](#4.1) and [Function Registry and Autoloading](#4.4). [src/include/duckdb/main/extension_entries.hpp:24-40](), [scripts/generate_extensions_function.py:17-47]()

**Function Registry Entity Relationships**
```mermaid
graph LR
    Generator["generate_extensions_function.py"] -->|"writes or validates"| Header["extension_entries.hpp"]
    Header --> Entry["ExtensionFunctionEntry"]
    Header --> Overload["ExtensionFunctionOverloadEntry"]
    Entry -->|"name"| FunctionName["Function name"]
    Entry -->|"extension"| ExtensionName["Extension name"]
    Entry -->|"type"| CatalogType["CatalogType"]
    Overload -->|"signature"| Signature["Function signature"]
```
Sources: [scripts/generate_extensions_function.py:17-47](), [src/include/duckdb/main/extension_entries.hpp:24-40]()

---

## Building and Statically Linking Extensions

The out-of-tree extension configuration sets `DUCKDB_MAIN_EXTENSION_CONFIG_TYPE` to `OUT_OF_TREE` and includes configuration files for core, cloud, search, and scanner extensions. The repository’s `httpfs` example uses `duckdb_extension_load` with a Git repository and tag. For build configuration, static linking, and dependency management details, see [Building and Statically Linking Extensions](#4.2). [.github/config/out_of_tree_extensions.cmake:18-23](), [.github/config/extensions/httpfs.cmake:1-6]()

Sources: [.github/config/out_of_tree_extensions.cmake:18-23](), [.github/config/extensions/httpfs.cmake:1-6]()

---

## Extension Loading and Installation

Extension loading and installation are covered in detail on [Extension Loading and Installation](#4.3). The provided configuration files show that extensions such as `httpfs`, `iceberg`, and `ducklake` can be selected through CMake configuration using `duckdb_extension_load`; they do not, by themselves, document the runtime installation or verification process. [.github/config/extensions/httpfs.cmake:1-6](), [.github/config/extensions/iceberg.cmake:7-14](), [.github/config/extensions/ducklake.cmake:1-6]()

Sources: [.github/config/extensions/httpfs.cmake:1-6](), [.github/config/extensions/iceberg.cmake:7-14](), [.github/config/extensions/ducklake.cmake:1-6]()

---

## Function Registry and Autoloading

`extension_entries.hpp` is generated by `scripts/generate_extensions_function.py`. Its `EXTENSION_FUNCTIONS` array maps function names to extension names and catalog types; for example, `abs` is associated with `core_functions`, while `add_numbers_together` is associated with `demo_capi`. The registry’s role in resolving functions from unloaded extensions is explained in [Function Registry and Autoloading](#4.4). [src/include/duckdb/main/extension_entries.hpp:14-18](), [src/include/duckdb/main/extension_entries.hpp:42-47](), [src/include/duckdb/main/extension_entries.hpp:71-75]()

Sources: [src/include/duckdb/main/extension_entries.hpp:14-18](), [src/include/duckdb/main/extension_entries.hpp:42-47](), [src/include/duckdb/main/extension_entries.hpp:71-75]()

---

## Built-in Extensions

The generated function registry includes functions associated with extensions such as `core_functions`, `json`, `parquet`, and `demo_capi`. It records each function’s catalog type, providing a registry-level view of the functionality supplied by extensions. For an overview of in-tree extensions and how they register functions, see [Built-in Extensions](#4.5). [src/include/duckdb/main/extension_entries.hpp:42-75](), [src/include/duckdb/main/extension_entries.hpp:107-115]()

Sources: [src/include/duckdb/main/extension_entries.hpp:42-75](), [src/include/duckdb/main/extension_entries.hpp:107-115]()

---


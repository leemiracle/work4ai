<!-- source: DeepWiki mcp.deepwiki.com · repo WerWolv/ImHex · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex.hpp](lib/libimhex/include/hex.hpp)
- [lib/libimhex/include/hex/api/event_manager.hpp](lib/libimhex/include/hex/api/event_manager.hpp)
- [lib/libimhex/include/hex/helpers/types.hpp](lib/libimhex/include/hex/helpers/types.hpp)
- [lib/libimhex/include/hex/providers/provider.hpp](lib/libimhex/include/hex/providers/provider.hpp)
- [lib/libimhex/include/hex/ui/imgui_imhex_extensions.h](lib/libimhex/include/hex/ui/imgui_imhex_extensions.h)
- [lib/libimhex/source/api/content_registry.cpp](lib/libimhex/source/api/content_registry.cpp)
- [lib/libimhex/source/providers/provider.cpp](lib/libimhex/source/providers/provider.cpp)
- [lib/libimhex/source/ui/imgui_imhex_extensions.cpp](lib/libimhex/source/ui/imgui_imhex_extensions.cpp)
- [plugins/builtin/include/content/providers/disk_provider.hpp](plugins/builtin/include/content/providers/disk_provider.hpp)
- [plugins/builtin/include/content/providers/file_provider.hpp](plugins/builtin/include/content/providers/file_provider.hpp)
- [plugins/builtin/include/content/providers/gdb_provider.hpp](plugins/builtin/include/content/providers/gdb_provider.hpp)
- [plugins/builtin/include/content/providers/intel_hex_provider.hpp](plugins/builtin/include/content/providers/intel_hex_provider.hpp)
- [plugins/builtin/include/content/providers/memory_file_provider.hpp](plugins/builtin/include/content/providers/memory_file_provider.hpp)
- [plugins/builtin/include/content/providers/view_provider.hpp](plugins/builtin/include/content/providers/view_provider.hpp)
- [plugins/builtin/include/content/views/view_pattern_data.hpp](plugins/builtin/include/content/views/view_pattern_data.hpp)
- [plugins/builtin/include/content/views/view_pattern_editor.hpp](plugins/builtin/include/content/views/view_pattern_editor.hpp)
- [plugins/builtin/source/content/providers.cpp](plugins/builtin/source/content/providers.cpp)
- [plugins/builtin/source/content/providers/disk_provider.cpp](plugins/builtin/source/content/providers/disk_provider.cpp)
- [plugins/builtin/source/content/providers/file_provider.cpp](plugins/builtin/source/content/providers/file_provider.cpp)
- [plugins/builtin/source/content/providers/gdb_provider.cpp](plugins/builtin/source/content/providers/gdb_provider.cpp)
- [plugins/builtin/source/content/providers/intel_hex_provider.cpp](plugins/builtin/source/content/providers/intel_hex_provider.cpp)
- [plugins/builtin/source/content/providers/memory_file_provider.cpp](plugins/builtin/source/content/providers/memory_file_provider.cpp)
- [plugins/builtin/source/content/providers/motorola_srec_provider.cpp](plugins/builtin/source/content/providers/motorola_srec_provider.cpp)
- [plugins/builtin/source/content/providers/view_provider.cpp](plugins/builtin/source/content/providers/view_provider.cpp)
- [plugins/builtin/source/content/settings_entries.cpp](plugins/builtin/source/content/settings_entries.cpp)
- [plugins/builtin/source/content/views/view_pattern_data.cpp](plugins/builtin/source/content/views/view_pattern_data.cpp)
- [plugins/builtin/source/content/views/view_pattern_editor.cpp](plugins/builtin/source/content/views/view_pattern_editor.cpp)
- [plugins/builtin/source/content/views/view_settings.cpp](plugins/builtin/source/content/views/view_settings.cpp)
- [plugins/ui/include/ui/pattern_drawer.hpp](plugins/ui/include/ui/pattern_drawer.hpp)
- [plugins/ui/source/ui/pattern_drawer.cpp](plugins/ui/source/ui/pattern_drawer.cpp)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and technical jargon used throughout the ImHex project. It serves as a reference for onboarding engineers to understand the implementation details and data flow of core systems.

## Core Concepts

### Provider
A **Provider** is the fundamental abstraction for any data source that can be viewed or edited in the hex editor. It abstracts away whether the data comes from a physical file, a disk device, process memory, or a remote GDB server.

*   **Implementation**: Defined by the `hex::prv::Provider` base class [lib/libimhex/include/hex/providers/provider.hpp:13-15]().
*   **Key Functions**:
    *   `readRaw()`: Reads bytes from the source [lib/libimhex/source/providers/provider.cpp:59-67]().
    *   `writeRaw()`: Writes bytes to the source [lib/libimhex/source/providers/provider.cpp:69-79]().
    *   `save()`: Persists changes back to the underlying storage [plugins/builtin/source/content/providers/file_provider.cpp:77-105]().
*   **Concrete Examples**: `FileProvider` [plugins/builtin/source/content/providers/file_provider.cpp:35-53](), `DiskProvider` [plugins/builtin/include/content/providers/disk_provider.hpp:10-12](), and `GDBProvider` [plugins/builtin/source/content/providers/gdb_provider.hpp:1-15]().

Sources: [lib/libimhex/include/hex/providers/provider.hpp:13-15](), [lib/libimhex/source/providers/provider.cpp:59-79](), [plugins/builtin/source/content/providers/file_provider.cpp:35-53](), [plugins/builtin/include/content/providers/disk_provider.hpp:10-12](), [plugins/builtin/source/content/providers/gdb_provider.hpp:1-15]()

### Pattern Language (PL)
A C++-like domain-specific language used to parse and visualize binary structures. It allows users to define structs, unions, and logic that ImHex uses to automatically highlight and label data.

*   **Runtime**: Managed by `pl::PatternLanguage` [plugins/builtin/include/content/views/view_pattern_editor.hpp:98-98]().
*   **Evaluation**: The process of executing a pattern script against a `Provider` to generate a tree of `Pattern` objects.
*   **Pattern Object**: The in-memory representation of a parsed structure, such as `PatternStruct` or `PatternBitfield` [plugins/ui/source/ui/pattern_drawer.cpp:10-20]().

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:98-98](), [plugins/ui/source/ui/pattern_drawer.cpp:10-20]()

### Data Processor
A node-based visual programming environment for transforming data. It uses a pull-based model where nodes request data from their inputs.

*   **Node**: The building block of a processor workspace, defined by `hex::dp::Node` [lib/libimhex/CMakeLists.txt:23-23]().
*   **Registration**: Nodes are registered in categories via the `ContentRegistry` extension system [lib/libimhex/source/api/content_registry.cpp:7-7]().

Sources: [lib/libimhex/CMakeLists.txt:21-25](), [lib/libimhex/source/api/content_registry.cpp:7-7]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Overlay** | A mechanism to "layer" modifications or highlights over a Provider without modifying the original source. | [lib/libimhex/include/hex/providers/provider.hpp:20-25]() |
| **Data Inspector** | A view that interprets the bytes at the current cursor position as various primitive types (int, float, GUID, etc.). | [lib/libimhex/source/api/content_registry.cpp:6-6]() |
| **Virtual File** | Data generated by the Pattern Language (e.g., an extracted sub-file) that can be opened as if it were a real file. | [plugins/builtin/source/content/views/view_pattern_data.cpp:102-104]() |
| **Magic** | Refers to file signatures used to identify file types and automatically load appropriate patterns. | [plugins/builtin/source/content/views/view_pattern_editor.cpp:28-29]() |
| **Highlighting** | Visual markers in the hex view, either foreground (text color) or background. | [plugins/ui/source/ui/pattern_drawer.cpp:72-83]() |

Sources: [lib/libimhex/include/hex/providers/provider.hpp:20-25](), [lib/libimhex/source/api/content_registry.cpp:6-6](), [plugins/builtin/source/content/views/view_pattern_data.cpp:102-104](), [plugins/builtin/source/content/views/view_pattern_editor.cpp:28-29](), [plugins/ui/source/ui/pattern_drawer.cpp:72-83]()

---

## System Diagrams

### Pattern Language Execution Flow
The following diagram bridges the "Natural Language" concept of "Running a Pattern" to the specific code entities involved in the pipeline.

**Pattern Execution Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User writes code"] --> B["Clicks Execute"]
        B --> C["Data is highlighted"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        B1["ViewPatternEditor::drawContent"] -- "triggers" --> B2["pl::PatternLanguage::execute"]
        B2 -- "parses into" --> B3["pl::ptrn::Pattern tree"]
        B3 -- "consumed by" --> B4["ui::PatternDrawer::draw"]
        B4 -- "calls" --> B5["ImHexApi::HexEditor::setSelection"]
    end

    B --> B1
    C --- B5
```
Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:98-98](), [plugins/ui/source/ui/pattern_drawer.cpp:10-20](), [plugins/builtin/source/content/views/view_pattern_data.cpp:72-75]()

### Provider Abstraction Layer
This diagram shows how different data sources are unified under the `Provider` interface to be used by the UI components.

**Provider Data Flow**
```mermaid
graph LR
    subgraph "DataSources"
        DS1["Physical File"]
        DS2["Disk Device"]
        DS3["Remote Process"]
    end

    subgraph "CodeEntitySpace"
        DS1 --> P1["FileProvider"]
        DS2 --> P2["DiskProvider"]
        DS3 --> P3["GDBProvider"]
        
        P1 & P2 & P3 -- "inherits" --> BASE["hex::prv::Provider"]
        BASE -- "readRaw / writeRaw" --> UI["ViewHexEditor"]
    end
```
Sources: [plugins/builtin/source/content/providers/file_provider.cpp:35-53](), [lib/libimhex/include/hex/providers/provider.hpp:13-15](), [plugins/builtin/source/content/providers/disk_provider.cpp:57-63]()

---

## Domain Abbreviations

*   **AST**: Abstract Syntax Tree. Used by the Pattern Language compiler to represent code structure before execution [plugins/builtin/source/content/views/view_pattern_editor.cpp:21-23]().
*   **ROMFS**: Read-Only File System. A system used to embed assets (icons, localization files, splash colors) directly into the ImHex binary [plugins/builtin/source/content/views/view_pattern_editor.cpp:47-47]().
*   **DPI**: Dots Per Inch. Handled via scaling and style settings to resize elements across displays [lib/libimhex/source/ui/imgui_imhex_extensions.cpp:60-60]().
*   **GLFW**: Graphics Library Framework. The library used by ImHex to manage windows and input context.
*   **MCP**: Model Context Protocol. Used for AI tool and external context integration.

Sources: [plugins/builtin/source/content/views/view_pattern_editor.cpp:21-23](), [plugins/builtin/source/content/views/view_pattern_editor.cpp:47-47](), [lib/libimhex/source/ui/imgui_imhex_extensions.cpp:60-60]()